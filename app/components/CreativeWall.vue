<script setup lang="ts">
import { wallConfig, wallSections } from '~/wall/wall.config'

const canvas = useTemplateRef<HTMLCanvasElement>('canvas')
const { status, progress, layout, engine } = useCreativeWall(canvas)
const still = wallConfig.assets.path + wallConfig.assets.still

// Without JavaScript the finished wall is a picture behind the words. The words are text in any case.
useHead({
  noscript: [{ innerHTML: `<style>.wall__canvas,.loader,.inscription__more{display:none}.wall{min-height:calc(${wallConfig.frame.foot}*100vw/28.6)!important;background:url(${still}) top/100% auto no-repeat}.inscription--night .inscription__line{color:#0b0908!important}.home__bar{position:absolute!important}</style>` }],
})

/**
 * Section anchors sit at a share of the wall's height, so they fit every screen, and the still image too.
 * The page goes on below the wall while night falls; the last anchor is its very end. None lies above the page.
 */
const wallShare = computed(() => layout.value && status.value !== 'unavailable' ? layout.value.wallHeight / layout.value.pageHeight : 1)
const anchorTop = (y: number) => Number.isFinite(y) ? `max(0px, ${(-y / wallConfig.frame.foot) * wallShare.value * 100}% - 50lvh)` : 'calc(100% - 100lvh)'

/** Where a section comes into view. The night begins where the wall stops, long before the end of the page. */
const startTop = (y: number) => Number.isFinite(y) ? anchorTop(y) : `calc(${wallShare.value * 100}% - 100lvh)`
const starts = useTemplateRef<HTMLElement[]>('starts')
useSectionInAddress(starts, () => status.value !== 'loading')
</script>

<template>
  <div class="wall" :class="`wall--${status}`" :style="layout && status !== 'unavailable' ? { height: `${layout.pageHeight}px` } : undefined">
    <span v-for="section in wallSections" :id="section.id" :key="section.id" class="wall__anchor" :style="{ top: anchorTop(section.y) }" />
    <span v-for="section in wallSections" :key="section.id" ref="starts" :data-section="section.id" class="wall__anchor" :style="{ top: startTop(section.y) }" />
    <canvas v-show="status !== 'unavailable'" ref="canvas" class="wall__canvas" aria-hidden="true" />
    <img v-if="status === 'unavailable'" :src="still" class="wall__still" alt="">
    <WallInscriptions :engine="engine" :layout="status === 'unavailable' ? undefined : layout" />
    <Transition name="loader">
      <WallLoader v-if="status === 'loading'" :share="progress" />
    </Transition>
  </div>
</template>

<style scoped>
.wall {
  position: relative;
  /* Close to the final height, so that a reload further down keeps its place. */
  min-height: 441vw; /* STARRY NIGHT, off for now: calc(460vw + 115vh) */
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

/* The picture lies under the text layer, which has exactly its size. */
.wall__still {
  position: absolute;
  inset: 0 0 auto;
  display: block;
  width: 100%;
  height: auto;
}

.wall--unavailable {
  min-height: 0;
}

/* There the picture passes from evening to night, and only the darkest ink can be read on all of it. */
.wall--unavailable :deep(.inscription--night .inscription__line) {
  color: #0b0908;
}
</style>
