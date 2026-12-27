import { defineNuxtPlugin, onNuxtReady, useRuntimeConfig } from '#imports'

/** Browsers without service workers, or with them switched off, simply go without the offline page. */
export default defineNuxtPlugin(() => {
  if (!('serviceWorker' in navigator)) return
  const { baseURL } = useRuntimeConfig().app
  onNuxtReady(async () => {
    try {
      await navigator.serviceWorker.register(`${baseURL}sw.js`, { scope: baseURL, updateViaCache: 'none' })
    }
    catch (error) {
      console.warn('No offline page:', error)
    }
  })
})
