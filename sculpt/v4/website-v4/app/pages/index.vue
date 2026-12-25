<script setup lang="ts">
import { wallSections } from '~/wall/wall.config'
</script>

<template>
  <main class="home">
    <header class="home__bar">
      <h1 class="home__name">ILIDJ</h1>
      <nav aria-label="Wall">
        <ul class="home__links">
          <li v-for="section in wallSections" :key="section.id">
            <NuxtLink :to="{ hash: `#${section.id}` }">{{ section.label }}</NuxtLink>
          </li>
        </ul>
      </nav>
    </header>
    <CreativeWall />
  </main>
</template>

<style scoped>
.home__bar {
  position: fixed;
  z-index: 1;
  inset: 0 0 auto;
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  padding: var(--page-margin);
  /* Only the words catch the pointer, the wall gets everything in between. */
  pointer-events: none;
}

.home__name {
  margin: 0;
  font-size: 1.0625rem;
  font-weight: 500;
  letter-spacing: 0.14em;
}

.home__links {
  display: flex;
  gap: 1.75rem;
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
</style>
