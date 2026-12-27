<script setup lang="ts">
import type { NuxtError } from '#app'
import '~/assets/css/fresco.css'
import '~/assets/css/main.css'
import '~/assets/css/interruption.css'
import incisa from '~/assets/fonts/FrescoIncisa.woff2?url'
import { siteName } from '~/content/inscriptions'
import { failure, notFound } from '~/content/interruptions'

/**
 * Stands in for the whole app, not only for a page: app.vue is not there while this is shown. The unfinished corner belongs to
 * missing pages alone, every other error keeps its status and gets plain words. What has happened inside is never shown.
 */
const props = defineProps<{ error: NuxtError }>()
const status = computed(() => props.error.status || 500)
const missing = computed(() => status.value === 404)
const words = computed(() => missing.value ? notFound : failure)

useHead({
  title: () => `${words.value.title} · ${siteName}`,
  link: [{ rel: 'preload', href: incisa, as: 'font', type: 'font/woff2', crossorigin: '' }],
  htmlAttrs: { lang: 'en' },
  meta: [{ name: 'theme-color', content: '#d7cec4' }],
})

/**
 * Whoever arrives here from outside leaves by an ordinary link, which works without scripts and starts the wall afresh.
 * Within a visit the error is cleared and the wall comes back without loading everything again.
 */
const arrived = import.meta.server || useNuxtApp().isHydrating
const home = useRouter().resolve('/').href

function goHome(event: MouseEvent) {
  if (arrived || event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
  event.preventDefault()
  void clearError({ redirect: '/' })
}

// Within a visit nothing else tells a screen reader that the page is another one.
const title = useTemplateRef<HTMLHeadingElement>('title')
onMounted(() => { if (!arrived) title.value?.focus({ preventScroll: true }) })
</script>

<template>
  <!-- data-lenis-prevent: this page scrolls the way the browser does it, also when Lenis is still there from the wall. -->
  <main class="pause pause--corner" data-lenis-prevent>
    <p class="pause__name">{{ siteName }}</p>
    <div v-if="missing" class="pause__art" />
    <div class="pause__words" :class="{ 'pause__words--alone': !missing }">
      <p class="pause__code">{{ status }}</p>
      <h1 ref="title" class="pause__title" tabindex="-1">{{ words.title }}</h1>
      <p class="pause__line">{{ words.line }}</p>
      <p class="pause__ways">
        <!-- An empty address is the one that has just failed. -->
        <a v-if="!missing" class="pause__way" href=""><span>{{ failure.retry }}</span> <span aria-hidden="true">↻</span></a>
        <a class="pause__way" :href="home" @click="goHome"><span>{{ words.home }}</span> <span aria-hidden="true">→</span></a>
      </p>
    </div>
  </main>
</template>

<style>
.pause--corner {
  --slab: url('~/assets/stills/plaster-morning.webp');
  --art: url('~/assets/stills/unfinished-corner.webp');
}

/* Without a still above them the words stay in the middle of an upright screen. */
.pause__words--alone {
  margin-block: auto;
}
</style>
