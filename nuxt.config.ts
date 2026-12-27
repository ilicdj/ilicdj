// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  compatibilityDate: '2025-07-15',
  devtools: { enabled: true },

  modules: [
    '@nuxt/eslint',
    '@nuxt/hints',
    '@nuxt/fonts',
    '@nuxt/image'
  ],

  hooks: {
    // The error page is part of every visit, its pictures are not: nobody should fetch them ahead of need.
    'build:manifest'(manifest) {
      for (const file of Object.values(manifest)) if (file.resourceType === 'image') file.prefetch = false
    }
  }
})