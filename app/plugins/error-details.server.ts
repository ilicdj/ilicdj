/**
 * An error page carries its error along for the browser, message and all. What has gone wrong inside is written to the log of
 * the server instead, and the page only says that something has. In development nothing is held back.
 */
export default defineNuxtPlugin((nuxtApp) => {
  const { error } = nuxtApp.payload
  if (import.meta.dev || !error || (error.status ?? 500) < 500) return
  console.error('[error page]', nuxtApp.ssrContext?.url, error.message)
  error.message = 'Server Error'
  delete error.data
})
