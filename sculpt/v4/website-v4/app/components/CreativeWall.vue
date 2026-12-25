<script setup lang="ts">
import { wallConfig, wallSections } from '~/wall/wall.config'

const canvas = useTemplateRef<HTMLCanvasElement>('canvas')
const { status, progress, pageHeight } = useCreativeWall(canvas)
const still = wallConfig.assets.path + wallConfig.assets.still

// Without JavaScript the finished wall is shown as one tall picture.
useHead({
  noscript: [{ tagPosition: 'bodyClose', innerHTML: `<style>.wall{display:none}</style><img src="${still}" alt="" style="display:block;width:100%">` }],
})

/** Section anchors sit at a share of the wall's height, so they fit every screen, and the still image too. */
const anchorTop = (y: number) => `calc(${(-y / wallConfig.height) * 100}% - 50lvh)`
</script>

<template>
  <div class="wall" :class="`wall--${status}`" :style="pageHeight && status !== 'unavailable' ? { height: `${pageHeight}px` } : undefined">
    <span v-for="section in wallSections" :id="section.id" :key="section.id" class="wall__anchor" :style="{ top: anchorTop(section.y) }" />
    <canvas v-show="status !== 'unavailable'" ref="canvas" class="wall__canvas" aria-hidden="true" />
    <img v-if="status === 'unavailable'" :src="still" class="wall__still" alt="">
    <Transition name="wall-progress">
      <p v-if="status === 'loading'" class="wall__progress" role="status">
        <span class="visually-hidden">Loading</span>
        {{ Math.round(progress * 100) }}
      </p>
    </Transition>
  </div>
</template>

<style scoped>
.wall {
  position: relative;
  /* Close to the final height, so that a reload further down keeps its place. */
  min-height: 460vw;
}

.wall[style] {
  min-height: 0;
}

.wall__anchor {
  position: absolute;
  left: 0;
}

.wall__canvas {
  position: fixed;
  inset: 0;
  width: 100%;
  /* The largest viewport: a collapsing address bar on phones must not resize the wall. */
  height: 100lvh;
  opacity: 0;
  transition: opacity 1.4s ease;
}

.wall--ready .wall__canvas {
  opacity: 1;
}

.wall__still {
  display: block;
  width: 100%;
  height: auto;
}

.wall__progress {
  position: fixed;
  left: var(--page-margin);
  bottom: var(--page-margin);
  margin: 0;
  font-size: 0.8125rem;
  font-variant-numeric: tabular-nums;
  color: var(--ink-soft);
}

.wall-progress-leave-active {
  transition: opacity 0.6s ease;
}

.wall-progress-leave-to {
  opacity: 0;
}
</style>
