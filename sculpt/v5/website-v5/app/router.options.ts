import type { RouterConfig } from '@nuxt/schema'
import { START_LOCATION } from 'vue-router'
import { wallConfig } from '~/wall/wall.config'

/**
 * The one rule for where a navigation ends up: clicks on section links, back and forward, and
 * direct visits to an address with a hash all come through here. Lenis does the moving.
 */
export default {
  async scrollBehavior(to, from, saved) {
    const { $lenis } = useNuxtApp()
    if (saved) return saved
    if (to.path !== from.path) await nextTick()
    const target = to.hash ? document.getElementById(to.hash.slice(1)) : null
    if (target) {
      $lenis.resize()
      $lenis.scrollTo(target, {
        // Arriving from outside should not begin with a long ride down the wall.
        immediate: from === START_LOCATION || to.path !== from.path,
        duration: wallConfig.scroll.anchorDuration,
        easing: t => 1 - (1 - t) ** 4,
      })
      return false
    }
    return { top: 0 }
  },
} satisfies RouterConfig
