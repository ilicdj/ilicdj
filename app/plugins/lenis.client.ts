import Lenis from 'lenis'
import 'lenis/dist/lenis.css'
import { addTick } from '~/utils/ticker'
import { wallConfig } from '~/wall/wall.config'

/**
 * The one Lenis instance of the site. It has no loop of its own: the shared ticker drives it,
 * before the wall is drawn. Touch screens keep their native scrolling, and visitors who prefer
 * reduced motion get plain scrolling.
 */
export default defineNuxtPlugin((nuxtApp) => {
  // Whoever arrives at an error page leaves it by loading the wall anew, see error.vue. Nothing there asks for $lenis.
  if (nuxtApp.payload.error) return { provide: { lenis: undefined as unknown as Lenis } }
  const { lerp, wheelMultiplier, touchMultiplier } = wallConfig.scroll
  const lenis = new Lenis({
    autoRaf: false,
    lerp,
    wheelMultiplier,
    touchMultiplier,
    smoothWheel: true,
    smoothKeyboard: true,
    syncTouch: false,
    respectReducedMotion: true,
    stopInertiaOnNavigate: true,
  })
  addTick(time => lenis.raf(time), 0)
  // The new page may be shorter or longer; measure once its content is in place.
  nuxtApp.hook('page:finish', () => lenis.resize())
  return { provide: { lenis } }
})
