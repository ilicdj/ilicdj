import type { ShallowRef } from 'vue'
import type { WallEngine } from '~/wall/engine'
import type { ScrollState } from '~/wall/wall.types'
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
  const pageHeight = ref<number>()

  let engine: WallEngine | undefined
  const abort = new AbortController()
  const cleanup: (() => void)[] = []

  onMounted(async () => {
    const query = new URLSearchParams(location.search)
    const scroll: ScrollState = { y: scrollY, velocity: 0 }
    try {
      const { WallEngine } = await import('~/wall/engine')
      if (abort.signal.aborted || !canvas.value) return
      engine = await WallEngine.create({
        canvas: canvas.value,
        scroll,
        reducedMotion: matchMedia('(prefers-reduced-motion: reduce)').matches,
        forceWebGL: import.meta.dev && query.get('renderer') === 'webgl',
        signal: abort.signal,
        onProgress: (share) => { progress.value = share },
        onLayout: async (height, scrollTo) => {
          const moved = pageHeight.value !== undefined && height !== pageHeight.value
          pageHeight.value = height
          if (!moved) return
          await nextTick()
          $lenis.resize()
          $lenis.scrollTo(scrollTo, { immediate: true, force: true })
        },
      })
    }
    catch (error) {
      if (abort.signal.aborted) return
      console.error('The creative wall could not start, showing the still image instead.', error)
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
    running.start()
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
    ;(window as unknown as { __wall?: WallEngine }).__wall = running
    if (open) await toggle()
  }

  onBeforeUnmount(() => {
    abort.abort()
    cleanup.forEach(stop => stop())
    engine?.dispose()
    engine = undefined
  })

  return { status, progress, pageHeight }
}
