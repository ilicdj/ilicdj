import { Vector4 } from 'three/webgpu'
import { colouredMotifs, wallConfig } from './wall.config'
import type { Motif, Viewport } from './wall.types'

/** One patch of colour on its way across a motif. */
interface Visit { motif: Motif, age: number, seconds: number, angle: number, bend: number, leaving: number }

/** Seconds in which a patch fades once its motif has scrolled away. */
const LEAVE = 1.4

const smooth = (from: number, to: number, x: number) => {
  const t = Math.max(0, Math.min(1, (x - from) / (to - from)))
  return t * t * (3 - 2 * t)
}

/**
 * Colour that comes and goes by itself, whether or not there is a hand.
 *
 * A few soft patches wander over the motifs in view. Each crosses its motif on a curve, swells and sinks again, and moves
 * on to the one that has waited longest. They have a channel of their own in the attention field, because the hand's has a
 * threshold and would switch them on and off. They live on the wall and not on the screen: scrolling neither drags nor hurries them.
 */
export class PigmentDrift {
  /** x, y, radius, strength of every patch in wall units. Read by the shader of the attention field. */
  readonly patches = Array.from({ length: wallConfig.drift.patches }, () => new Vector4(0, 0, 1, 0))
  private visits: (Visit | undefined)[] = this.patches.map(() => undefined)
  /** When each motif was last left. */
  private left = new Map<Motif, number>()
  private clock = 0
  private nextAt = 0

  /** `y`: height of the wall in the middle of the view. */
  update(delta: number, y: number, viewport: Viewport) {
    const { seconds, gap, rest, reach, strength } = wallConfig.drift
    this.clock += delta
    const half = viewport.wallHeight / 2
    const visible = (m: Motif) => Math.abs(m.y - y) < half + m.size * 0.3

    for (const [i, patch] of this.patches.entries()) {
      let visit = this.visits[i]
      if (!visit && this.clock >= this.nextAt) {
        visit = this.visits[i] = this.choose(visible, rest, seconds)
        if (visit) this.nextAt = this.clock + gap
      }
      if (!visit) {
        patch.w = 0
        continue
      }
      visit.age += delta
      // A motif that has scrolled away lets its patch go, so that the next one does not have to wait.
      if (!visible(visit.motif)) visit.leaving += delta
      const t = visit.age / visit.seconds
      const { motif, angle, bend } = visit
      const along = -Math.cos(Math.PI * Math.min(t, 1)) * motif.size * 0.55
      const across = Math.sin(2 * Math.PI * t) * motif.size * 0.3 * bend
      patch.x = motif.x + Math.cos(angle) * along - Math.sin(angle) * across
      patch.y = motif.y + Math.sin(angle) * along + Math.cos(angle) * across
      patch.z = motif.size * reach * (0.8 + 0.2 * Math.sin(Math.PI * t))
      // One breath without a plateau, and a little longer on the way out than on the way in.
      patch.w = strength * Math.sin(Math.PI * Math.min(t, 1) ** 0.8) * smooth(LEAVE, 0, visit.leaving)
      if (t >= 1 || visit.leaving > LEAVE) {
        this.left.set(motif, this.clock)
        this.visits[i] = undefined
      }
    }
  }

  /** The motif in view that has waited longest. New ones come first. */
  private choose(visible: (m: Motif) => boolean, rest: number, seconds: number): Visit | undefined {
    const since = (m: Motif) => this.left.get(m) ?? -Infinity
    const free = colouredMotifs.filter(m => visible(m) && this.clock - since(m) >= rest && !this.visits.some(v => v?.motif === m))
    if (!free.length) return
    const oldest = Math.min(...free.map(since))
    const waiting = free.filter(m => since(m) === oldest)
    return {
      motif: waiting[Math.floor(Math.random() * waiting.length)]!,
      age: 0,
      seconds: seconds * (0.85 + Math.random() * 0.3),
      angle: Math.random() * Math.PI * 2,
      bend: Math.random() < 0.5 ? -1 : 1,
      leaving: 0,
    }
  }
}
