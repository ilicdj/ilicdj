import type { ShallowRef } from 'vue'
import type { WallEngine } from '~/wall/engine'
import type { ScrollState, WallLayout } from '~/wall/wall.types'
import { addTick } from '~/utils/ticker'

export type WallStatus = 'loading' | 'ready' | 'unavailable'

/**
 * Connects the wall engine to a component: loads it in the browser only, feeds it the smoothed
 * scroll position, and removes everything when the component goes away.
 *
 * Only values that change rarely are refs. Scroll, pointer and Three.js objects stay outside
 * Vue's reactivity on purpose.
 */
export function useCreativeWall(canvas: Readonly<ShallowRef<HTMLCanvasElement | null>>) {
  const { $lenis } = useNuxtApp()
  const status = ref<WallStatus>('loading')
  const progress = ref(0)
  const layout = shallowRef<WallLayout>()
  /** The running wall, once it can be seen. */
  const shown = shallowRef<WallEngine>()

  let engine: WallEngine | undefined
  const abort = new AbortController()
  const cleanup: (() => void)[] = []

  let dark = false
  /** The page reads this attribute in main.css and turns its text light. Not before the wall is there: until then the page is bright. */
  const showNight = () => { document.documentElement.toggleAttribute('data-night', dark && status.value === 'ready') }

  onMounted(async () => {
    const query = new URLSearchParams(location.search)
    const scroll: ScrollState = { y: scrollY, velocity: 0 }
    try {
      const { WallEngine } = await import('~/wall/engine')
      if (abort.signal.aborted || !canvas.value) return
      const asked = import.meta.dev ? query.get('quality') : null
      engine = await WallEngine.create({
        canvas: canvas.value,
        scroll,
        reducedMotion: matchMedia('(prefers-reduced-motion: reduce)').matches,
        forceWebGL: import.meta.dev && query.get('renderer') === 'webgl',
        quality: asked === 'light' || asked === 'high' ? asked : undefined,
        signal: abort.signal,
        // In whole percent, or every packet that arrives would render the component again.
        onProgress: (share) => { progress.value = Math.floor(share * 100) / 100 },
        onLayout: async (next) => {
          const moved = layout.value !== undefined && next.pageHeight !== layout.value.pageHeight
          layout.value = next
          if (!moved) return
          await nextTick()
          $lenis.resize()
          $lenis.scrollTo(next.scrollY, { immediate: true, force: true })
        },
        onDark: (next) => {
          dark = next
          showNight()
        },
      })
    }
    catch (error) {
      if (abort.signal.aborted) return
      console.error('The Living Fresco could not start, showing the still image instead.', error)
      status.value = 'unavailable'
      return
    }

    const running = engine
    await nextTick()
    $lenis.resize()

    // Runs right after Lenis in the same frame, so page and wall always use the same position.
    cleanup.push(addTick((time, delta) => {
      scroll.velocity = delta > 0 ? ($lenis.scroll - scroll.y) / delta : 0
      scroll.y = $lenis.scroll
      running.update(time, delta)
    }, 10))

    const observer = new ResizeObserver(() => running.resize())
    observer.observe(canvas.value!)
    cleanup.push(() => observer.disconnect())

    if (import.meta.dev) await enableDebugging(running, query.get('debug') === 'true')
    if (abort.signal.aborted) return
    status.value = 'ready'
    showNight()
    shown.value = markRaw(running)
  })

  async function enableDebugging(running: WallEngine, open: boolean) {
    let close: (() => void) | undefined
    const toggle = async () => {
      if (close) {
        close()
        close = undefined
      }
      else {
        const { createDebugPanel } = await import('~/wall/debug')
        close = await createDebugPanel(running)
      }
    }
    const onKey = (e: KeyboardEvent) => { if (e.shiftKey && e.code === 'KeyD') void toggle() }
    addEventListener('keydown', onKey)
    cleanup.push(() => removeEventListener('keydown', onKey), () => close?.())
    // For the console and for tests: the engine, and every number that can be tuned.
    const [materials, day, plaster, pigment, lettering, lamp] = await Promise.all([import('~/wall/materials'), import('~/wall/day'), import('~/wall/plaster'), import('~/wall/pigment'), import('~/wall/lettering'), import('~/wall/lamp')])
    Object.assign(window, { __wall: running, __fresco: { ...materials, ...day, ...plaster, ...pigment, ...lettering, ...lamp } })
    if (open) await toggle()
  }

  onBeforeUnmount(() => {
    abort.abort()
    cleanup.forEach(stop => stop())
    document.documentElement.removeAttribute('data-night')
    shown.value = undefined
    engine?.dispose()
    engine = undefined
  })

  return { status, progress, layout, engine: shown }
}
