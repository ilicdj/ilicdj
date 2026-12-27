import { defineNuxtPlugin } from '#imports'

/** 404.html answers for any address. If it said which one it was made for, the browser would show that one instead. */
export default defineNuxtPlugin((nuxtApp) => {
  if (import.meta.prerender && nuxtApp.ssrContext?.error) delete nuxtApp.payload.path
})
