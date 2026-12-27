import type { ShallowRef } from 'vue'
import { addTick } from '~/utils/ticker'

/** A section begins when its start has come this close to the upper edge, as a share of the view. */
const LEAD = 0.3

/**
 * Keeps the part of the address after the # in step with the scroll position. Everything that shows where the visitor is
 * only has to look at the route, no matter whether somebody clicked a link or scrolled there.
 *
 * `starts` are elements that lie where the sections begin, from top to bottom, with the name in `data-section`.
 * The address is replaced, so that scrolling does not fill the history.
 */
export function useSectionInAddress(starts: Readonly<ShallowRef<HTMLElement[] | null>>, ready: () => boolean) {
  const { $lenis } = useNuxtApp()
  const router = useRouter()

  onMounted(() => {
    // Where the address was last checked. As long as nobody has scrolled, it stays the way the visitor has opened it.
    let seen = $lenis.scroll
    // One change at a time. Asking the router again in the next frame would cancel the first one.
    let changing = false
    // After Lenis, so that a frame always has one position, also when the page has just changed its height.
    onBeforeUnmount(addTick(() => {
      if (changing || $lenis.scroll === seen || !ready() || !starts.value) return
      // On its way to a link the page passes other sections. The address already has the right one.
      if ($lenis.isScrolling === 'smooth' && $lenis.userData.toSection) return
      seen = $lenis.scroll
      const tops = starts.value.map(e => e.getBoundingClientRect().top)
      // On small screens the sections are so close together that it also has to be nearer than the one before.
      const reached = tops.findLastIndex((top, i) => top <= innerHeight * LEAD && (i === 0 || top < -tops[i - 1]!))
      const section = starts.value[reached]?.dataset.section
      const hash = section ? `#${section}` : ''
      const { hash: shown, query } = router.currentRoute.value
      if (hash === shown) return
      changing = true
      // `followed` tells router.options.ts that there is nothing to scroll to.
      void router.replace({ query, hash, state: { followed: true } }).finally(() => { changing = false })
    }, 5))
  })
}
