/**
 * The one animation loop of the site. Lenis and the wall both run inside it, always in the
 * same order: first the scroll position is updated, then the wall is drawn with that position.
 */
export type TickCallback = (time: number, delta: number) => void

interface Entry { callback: TickCallback, order: number }

let entries: Entry[] = []
let request = 0
let last = 0

function frame(time: number) {
  request = requestAnimationFrame(frame)
  // After a pause (hidden tab, breakpoint) continue calmly instead of jumping.
  const delta = Math.min((time - last) / 1000, 0.1)
  last = time
  for (const entry of entries) entry.callback(time, delta)
}

/** Runs `callback` every frame. Lower `order` runs first. Returns a function that stops it. */
export function addTick(callback: TickCallback, order = 0): () => void {
  const entry = { callback, order }
  entries = [...entries, entry].sort((a, b) => a.order - b.order)
  if (!request) {
    last = performance.now()
    request = requestAnimationFrame(frame)
  }
  return () => {
    entries = entries.filter(e => e !== entry)
    if (!entries.length) {
      cancelAnimationFrame(request)
      request = 0
    }
  }
}
