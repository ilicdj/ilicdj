<script setup lang="ts">
import { siteName } from '~/content/inscriptions'
import { wallSections } from '~/wall/wall.config'

const links = useTemplateRef<HTMLUListElement>('links')

// The section in the address, whether somebody clicked or scrolled there. The server never gets to see that part.
// Without one the visitor is at the top of the page, where the first section begins.
const route = useRoute()
const section = ref(0)
onMounted(() => {
  watch(() => route.hash, (hash) => { section.value = Math.max(wallSections.findIndex(s => hash === `#${s.id}`), 0) }, { immediate: true })
})

// The name in the bar waits until the large one on the wall has scrolled away. Without scripts it is simply always there.
const greeting = ref(false)
onMounted(() => {
  const title = document.querySelector('h1')
  if (!title) return
  const watcher = new IntersectionObserver(([entry]) => { greeting.value = entry!.isIntersecting }, { rootMargin: '-72px 0px 0px' })
  watcher.observe(title)
  onBeforeUnmount(() => watcher.disconnect())
})
</script>

<template>
  <main class="home">
    <header class="home__bar">
      <p class="home__name" :class="{ 'home__name--waiting': greeting }" aria-hidden="true">{{ siteName }}</p>
      <nav class="home__nav" aria-label="Wall" data-over-wall>
        <ul ref="links" class="home__links">
          <li v-for="({ id, label }, i) in wallSections" :key="id">
            <NuxtLink :to="{ hash: `#${id}` }" :aria-current-value="i === section ? 'location' : 'false'">{{ label }}</NuxtLink>
          </li>
        </ul>
        <!-- The other birds, <BirdChick /> and <BirdCrow />, beat faster: leave out `flaps` and `glides` for them. -->
        <LinkBird :list="links" :at="section" loves="#night" :flaps="4.6" glides><BirdSwallow /></LinkBird>
      </nav>
    </header>
    <CreativeWall />
  </main>
</template>

<style scoped>
.home__bar {
  position: fixed;
  z-index: 2;
  inset: 0 0 auto;
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  padding: var(--page-margin);
  /* Only the words catch the pointer, the wall gets everything in between. */
  pointer-events: none;
  /* Dark by day, light by night: see data-night in main.css. */
  color: var(--ink);
  transition: color 0.9s ease;
}

.home__name {
  margin: 0;
  font-family: var(--incisa);
  font-size: 1.375rem;
  font-weight: 400;
  font-synthesis: none;
  line-height: 1;
  letter-spacing: 0.045em;
  transition: opacity 0.5s ease;
}

.home__name--waiting {
  opacity: 0;
}

/* The bird finds its place from here. */
.home__nav {
  position: relative;
}

.home__links {
  display: flex;
  gap: clamp(1rem, 4.2vw, 1.75rem);
  margin: 0;
  padding: 0;
  list-style: none;
  font-size: 0.9375rem;
}

.home__links a {
  pointer-events: auto;
  color: inherit;
  text-decoration: none;
  text-underline-offset: 0.35em;
  text-decoration-thickness: 1px;
}

.home__links a:hover {
  text-decoration-line: underline;
}

.home__links a:focus-visible {
  outline: 1.5px solid currentcolor;
  outline-offset: 0.35em;
}

* {
  user-select: none;
}
</style>
