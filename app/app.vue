<script setup lang="ts">
import '~/assets/css/fresco.css'
import '~/assets/css/main.css'
import incisa from '~/assets/fonts/FrescoIncisa.woff2?url'
import { siteName } from '~/content/inscriptions'

useHead({
  title: siteName,
  // The first heading needs it at once.
  link: [{ rel: 'preload', href: incisa, as: 'font', type: 'font/woff2', crossorigin: '' }],
  htmlAttrs: { lang: 'en' },
  meta: [{ name: 'theme-color', content: '#cbc9c4' }],
})
</script>

<template>
  <NuxtPage />
</template>
