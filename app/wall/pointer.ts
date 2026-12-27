/**
 * Where the visitor is touching the page, in CSS pixels. Only listens, never blocks: buttons,
 * links and native touch scrolling keep working.
 */
export class PointerTracker {
  x = 0
  y = 0
  active = false
  /** Where the last finger came down, until the wall has taken note of it. A short tap calls pigment back as well. */
  readonly tap = { x: 0, y: 0, until: 0 }
  /** False on devices that only have touch. */
  readonly hover: boolean
  /** Time of the last movement, from performance.now(). */
  movedAt = 0
  private stop = new AbortController()

  constructor(private onInput: () => void) {
    this.hover = matchMedia('(hover: hover) and (pointer: fine)').matches
    const options = { passive: true, signal: this.stop.signal } as const
    const mouse = (e: PointerEvent) => { if (e.pointerType !== 'touch') this.move(e.clientX, e.clientY) }
    addEventListener('pointermove', mouse, options)
    addEventListener('pointerdown', mouse, options)
    // Touch events go on during native scrolling, pointer events are cancelled by it.
    const touch = (e: TouchEvent) => { const t = e.touches[0]; if (t) this.move(t.clientX, t.clientY) }
    addEventListener('touchstart', (e: TouchEvent) => {
      const t = e.touches[0]
      if (!t) return
      this.tap.x = t.clientX
      this.tap.y = t.clientY
      this.tap.until = performance.now() + 700
      touch(e)
    }, options)
    addEventListener('touchmove', touch, options)
    addEventListener('touchend', () => this.release(), options)
    addEventListener('touchcancel', () => this.release(), options)
    // A pointer that has left the window must not go on touching whatever scrolls by.
    document.documentElement.addEventListener('pointerleave', (e) => { if (e.pointerType !== 'touch') this.release() }, options)
    addEventListener('blur', () => this.release(), options)
  }

  private move(x: number, y: number) {
    this.x = x
    this.y = y
    this.active = true
    this.movedAt = performance.now()
    this.onInput()
  }

  private release() {
    this.active = false
    this.movedAt = performance.now()
    this.onInput()
  }

  dispose() {
    this.stop.abort()
  }
}
