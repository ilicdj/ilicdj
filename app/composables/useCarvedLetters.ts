import type { ShallowRef } from 'vue'
import type { WallEngine } from '~/wall/engine'
import type { CarvedLine } from '~/wall/lettering'
import type { WallLayout } from '~/wall/wall.types'

/** Below this size in device pixels a cut has no room to be seen. Such text stays ordinary text. */
const SMALLEST = 22

/**
 * Hands the words on the wall over to the renderer.
 *
 * The browser sets the type: size, line breaks, baselines. This only reads the result and has the same letters cut into the
 * plaster at the same places. Until they are ready the ordinary text is visible, and it becomes transparent in the very
 * frame in which the carved letters appear. It stays ordinary text for good when something is missing: a renderer, a font,
 * an atlas, a letter in the atlas, or when the visitor's system chooses the colours.
 *
 * Reads the layout only when it has changed, never while scrolling.
 */
export function useCarvedLetters(layer: Readonly<ShallowRef<HTMLElement | null>>, engine: () => WallEngine | undefined, layout: () => WallLayout | undefined) {
  let ready = false
  let stopped = false

  const lines = () => [...layer.value?.querySelectorAll<HTMLElement>('[data-face]') ?? []]
  const release = () => { for (const e of lines()) e.removeAttribute('data-carved') }

  /** Foot of the navigation that lies over the wall, in CSS pixels. */
  const bar = () => document.querySelector('[data-over-wall]')?.getBoundingClientRect().bottom ?? 0

  // The same for ordinary text as the shader does for carved letters: gone before it reaches the navigation.
  let leaving: IntersectionObserver | undefined
  function watchBar() {
    leaving?.disconnect()
    const foot = Math.round(bar() + 6)
    leaving = new IntersectionObserver((entries) => {
      for (const e of entries) e.target.toggleAttribute('data-leaving', e.intersectionRatio < 1 && e.boundingClientRect.top < foot)
    }, { rootMargin: `-${foot}px 0px 0px`, threshold: [0, 1] })
    for (const e of lines()) leaving.observe(e)
  }

  function carve() {
    const wall = engine()
    const root = layer.value
    if (!ready || !wall || !root) return
    const systemColours = matchMedia('(forced-colors: active)').matches
    const cut: { element: HTMLElement, rows: CarvedLine[] }[] = []
    if (!systemColours) {
      const origin = root.getBoundingClientRect()
      const { scale, wallWidth } = wall.viewport
      for (const element of lines()) {
        const size = Number.parseFloat(getComputedStyle(element).fontSize)
        if (!element.offsetParent || size * devicePixelRatio < SMALLEST) continue
        const face = element.dataset.face as CarvedLine['face']
        const tracking = Number(element.dataset.tracking ?? 0)
        const rows = readRows(element).map(({ text, box }): CarvedLine => ({
          face, text, tracking,
          size: size / scale,
          x: (box.left - origin.left) / scale - wallWidth / 2,
          // The box of a line of text runs from the ascender to the descender of its font.
          y: -(box.top + box.height * wall.letters!.baseline(face) - origin.top) / scale,
        }))
        // One missing letter, and the whole element stays as it is.
        if (rows.every(r => wall.letters!.knows(r.face, r.text))) cut.push({ element, rows })
      }
    }
    wall.letters!.set(cut.flatMap(c => c.rows))
    wall.letters!.bar = bar()
    const carved = new Set(cut.map(c => c.element))
    for (const e of lines()) e.toggleAttribute('data-carved', carved.has(e))
    wall.wake()
  }

  watch(engine, async (wall) => {
    if (!wall) return
    try {
      await Promise.all([
        wall.loadLetters(),
        ...['Fresco Incisa', 'Fresco Mano'].map(async (family) => {
          if (!(await document.fonts.load(`40px "${family}"`, 'ILIDJ Čđ')).length) throw new Error(`${family} is missing`)
        }),
        // The wall fades in for a while. The words change over when it is all there.
        new Promise(r => setTimeout(r, 1500)),
      ])
    }
    catch (error) {
      if (!stopped) console.warn('The words on the wall stay ordinary text.', error)
      return
    }
    if (stopped || engine() !== wall) return
    ready = true
    carve()
  }, { immediate: true, flush: 'post' })

  // Runs once the new layout is in the page and before it is painted.
  watch(layout, carve, { flush: 'post' })
  onUpdated(carve)

  onMounted(() => {
    const colours = matchMedia('(forced-colors: active)')
    const observer = new ResizeObserver(() => {
      watchBar()
      carve()
    })
    observer.observe(layer.value!)
    colours.addEventListener('change', carve)
    onBeforeUnmount(() => {
      stopped = true
      observer.disconnect()
      leaving?.disconnect()
      colours.removeEventListener('change', carve)
      release()
    })
  })
}

/** The rows of an element as the browser has broken them, each with its text and its box. */
function readRows(element: HTMLElement) {
  const node = element.firstChild
  const rows: { text: string, box: DOMRect }[] = []
  if (!(node instanceof Text)) return rows
  const range = document.createRange()
  const text = node.data
  let start = 0
  let top = Number.NaN
  const close = (end: number) => {
    const row = text.slice(start, end)
    const lead = row.length - row.trimStart().length
    if (!row.trim()) return
    range.setStart(node, start + lead)
    range.setEnd(node, start + lead + row.trim().length)
    rows.push({ text: row.trim(), box: range.getBoundingClientRect() })
  }
  for (let i = 0; i < text.length; i++) {
    if (/\s/.test(text[i]!)) continue
    range.setStart(node, i)
    range.setEnd(node, i + 1)
    const box = range.getBoundingClientRect()
    if (!(Math.abs(box.top - top) < box.height / 2)) {
      if (!Number.isNaN(top)) close(i)
      start = i
      top = box.top
    }
  }
  close(text.length)
  return rows
}
