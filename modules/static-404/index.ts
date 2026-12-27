import { addPlugin, addServerHandler, createResolver, defineNuxtModule } from '@nuxt/kit'

/**
 * `nuxt generate` only. Nuxt writes 404.html as an empty shell that shows nothing without JavaScript. Here the file is the
 * real page: app/error.vue, rendered on the server. Static hosts send it with status 404 for every address without a file.
 */
export default defineNuxtModule({
  meta: { name: 'static-404' },
  setup(_options, nuxt) {
    if (nuxt.options.dev || !nuxt.options.nitro.static) return
    const { resolve } = createResolver(import.meta.url)
    addServerHandler({ route: '/404.html', handler: resolve('./handler') })
    addPlugin({ src: resolve('./address.server'), mode: 'server' })
    nuxt.hook('nitro:init', (nitro) => {
      nitro.hooks.hook('prerender:generate', (route) => {
        if (route.route !== '/404.html' || route.error?.statusCode !== 404) return
        // Nitro does not write pages with an error status. For this one the status is the point.
        delete route.error
        // Everything the page needs is in it. It must not ask for a data file of its own, there is none.
        route.contents = route.contents?.replace(/<link [^>]*_payload\.json[^>]*>/g, '').replace(/ data-src="[^"]*_payload\.json[^"]*"/, '')
      })
    })
  },
})
