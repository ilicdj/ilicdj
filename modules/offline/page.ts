import { readFile } from 'node:fs/promises'
import { extname, join } from 'node:path'
import { siteName } from '../../app/content/inscriptions'
import { offline } from '../../app/content/interruptions'

const types: Record<string, string> = { '.webp': 'image/webp', '.woff2': 'font/woff2' }

/** The complete offline document. It asks for nothing: whatever it needs is written into it. */
export async function offlinePage(app: string) {
  const inline = async (file: string) => `data:${types[extname(file)]};base64,${(await readFile(join(app, file))).toString('base64')}`
  const styles = await Promise.all(['fresco', 'main', 'interruption'].map(name => readFile(join(app, `assets/css/${name}.css`), 'utf8')))
  let css = `${styles.join('\n')}.pause--lamp{--slab:url('~/assets/stills/plaster-afternoon.webp');--art:url('~/assets/stills/lamp-out.webp')}`.replace(/\/\*[^]*?\*\//g, '').replace(/\s+/g, ' ')
  for (const [url, file] of [...css.matchAll(/url\('~\/([^']+)'\)/g)]) css = css.replace(url, `url(${await inline(file!)})`)

  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${offline.title} · ${siteName}</title>
<meta name="robots" content="noindex">
<meta name="theme-color" content="#cecbc5">
<style>${css}</style>
</head>
<body>
<main class="pause pause--lamp">
<p class="pause__name">${siteName}</p>
<div class="pause__art"></div>
<div class="pause__words">
<h1 class="pause__title">${offline.title}</h1>
<p class="pause__line">${offline.line}</p>
<p class="pause__ways"><a class="pause__way" href=""><span>${offline.retry}</span> <span aria-hidden="true">↻</span></a></p>
<p class="pause__note" role="status"></p>
</div>
</main>
<script>${script}</script>
</body>
</html>
`
}

/**
 * The link alone already leads to the same address, but it forgets what comes after the #. Reloading does not.
 * What the browser says about the connection is a hint and nothing more: nobody is sent anywhere because of it.
 */
const script = `
(function () {
  var note = document.querySelector('[role=status]')
  document.querySelector('.pause__way').addEventListener('click', function (event) {
    if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
    event.preventDefault()
    location.reload()
  })
  addEventListener('online', function () { note.textContent = ${JSON.stringify(offline.back)} })
  addEventListener('offline', function () { note.textContent = '' })
  var visit = performance.getEntriesByType('navigation')[0]
  if (visit && visit.type === 'reload') setTimeout(function () { note.textContent = ${JSON.stringify(offline.still)} }, 400)
})()
`
