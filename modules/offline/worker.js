/*
 * Shows offline.html when a page of this site cannot be reached, and does nothing else. Every answer the server gives, also 404
 * and 500, is passed on untouched, and requests for anything but a page never come through here.
 * modules/offline/index.ts writes a fingerprint of the page into the name of the cache.
 */
const base = new URL(self.registration.scope).pathname
// Caches belong to the whole origin. The name says whose this one is, so that nobody else's is ever cleared away.
const OWN = `fresco-offline ${base} `
const CACHE = `${OWN}__VERSION__`
const PAGE = new URL('offline.html', self.registration.scope).href

self.addEventListener('install', (event) => {
  event.waitUntil((async () => {
    const found = await fetch(PAGE, { cache: 'reload' })
    if (!found.ok) throw new Error(`offline.html: ${found.status}`)
    // Made anew, because some hosts redirect offline.html to /offline, and browsers refuse a redirected answer to a navigation.
    const headers = new Headers({ 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store' })
    const policy = found.headers.get('content-security-policy')
    if (policy) headers.set('content-security-policy', policy)
    const page = new Response(await found.blob(), { status: 503, statusText: 'Service Unavailable', headers })
    await (await caches.open(CACHE)).put(PAGE, page)
    // No page depends on a certain version of this worker, so a new one need not wait.
    await self.skipWaiting()
  })())
})

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    for (const name of await caches.keys()) if (name.startsWith(OWN) && name !== CACHE) await caches.delete(name)
    // The browser asks the server while this worker is still waking up, so visits with a connection are not slowed down.
    await self.registration.navigationPreload?.enable()
  })())
})

/** Files, data and Nuxt's own folders, also when somebody opens one of them directly. */
const isFile = path => /^(?:api|_[^/]*)\//.test(path) || /\.(?!html$)[a-z0-9]+$/i.test(path)

self.addEventListener('fetch', (event) => {
  const { request } = event
  if (request.method !== 'GET' || request.mode !== 'navigate' || request.destination !== 'document') return
  if (isFile(new URL(request.url).pathname.slice(base.length))) return
  event.respondWith((async () => {
    try {
      return await event.preloadResponse || await fetch(request)
    }
    catch (error) {
      const page = await caches.match(PAGE, { cacheName: CACHE })
      if (page) return page
      throw error
    }
  })())
})
