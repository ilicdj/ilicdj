import { createHash } from 'node:crypto'
import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { addPlugin, createResolver, defineNuxtModule } from '@nuxt/kit'
import { offlinePage } from './page'

/**
 * The page for visits without a connection, and the small service worker that shows it. Production builds only.
 *
 * Both files are made during the build and lie beside the other public files: `offline.html`, which carries its styles, fonts
 * and picture inside it, and `sw.js`, which knows a fingerprint of that page. Changing anything about the page changes the
 * fingerprint, and that is how browsers notice that there is something new. No number has to be raised by hand.
 */
export default defineNuxtModule({
  meta: { name: 'offline' },
  async setup(_options, nuxt) {
    if (nuxt.options.dev) return
    const { resolve } = createResolver(import.meta.url)
    const [page, worker] = await Promise.all([offlinePage(nuxt.options.srcDir), readFile(resolve('./worker.js'), 'utf8')])
    const version = createHash('sha256').update(page).update(worker).digest('hex').slice(0, 12)

    const dir = resolve(nuxt.options.buildDir, 'offline')
    // Not earlier: `nuxt build` empties the build folder once all modules are set up, and the files would be gone.
    nuxt.hook('build:before', async () => {
      await mkdir(dir, { recursive: true })
      await Promise.all([
        writeFile(resolve(dir, 'offline.html'), page),
        writeFile(resolve(dir, 'sw.js'), worker.replace('__VERSION__', version)),
      ])
    })
    nuxt.hook('nitro:config', (config) => {
      config.publicAssets ||= []
      config.publicAssets.push({ dir, baseURL: '/', maxAge: 0 })
      config.routeRules ||= {}
      for (const file of ['/sw.js', '/offline.html']) config.routeRules[file] = { headers: { 'cache-control': 'no-cache' } }
    })
    addPlugin({ src: resolve('./register.client'), mode: 'client' })
  },
})
