import { PerspectiveCamera } from 'three/webgpu'
import type { Box3 } from 'three/webgpu'
import { /* STARRY NIGHT, off for now: dayKeys, */ wallConfig } from './wall.config'
import type { Viewport } from './wall.types'

const lerp = (a: number, b: number, t: number) => a + (b - a) * t

/** Reads a value from a list of [position, value] pairs, sorted by rising position. */
function between(list: readonly (readonly [number, number])[], at: number) {
  if (at <= list[0]![0]) return list[0]![1]
  for (let i = 1; i < list.length; i++) {
    const [p0, v0] = list[i - 1]!
    const [p1, v1] = list[i]!
    if (at <= p1) return lerp(v0, v1, (at - p0) / (p1 - p0))
  }
  return list.at(-1)![1]
}

export function measureViewport(width: number, height: number): Viewport {
  const wallWidth = between(wallConfig.camera.framing.map(f => [f.aspect, f.width] as const), width / height)
  const scale = width / wallWidth
  return { width, height, wallWidth, wallHeight: height / scale, scale }
}

/**
 * Looks straight at the wall. One CSS pixel of scrolling moves the wall plane by exactly one CSS
 * pixel, so page content and sculpture stay together.
 *
 * For depth the eye drifts a little with the pointer. The frustum is skewed against that drift
 * (an off-axis projection), so that the plane z = 0 does not move at all; only relief shifts.
 */
export class WallCamera extends PerspectiveCamera {
  private frame = { width: 28, height: 16, distance: 40 }
  private eye = { x: 0, y: 0 }

  setFrame(viewport: Viewport) {
    const distance = viewport.wallHeight / 2 / Math.tan((wallConfig.camera.fov * Math.PI) / 360)
    this.frame = { width: viewport.wallWidth, height: viewport.wallHeight, distance }
    // The relief is less than 3 units deep: a tight range gives the resting wall all the depth precision.
    this.near = distance - 5
    this.far = distance + 2
  }

  /** (x, y): the point of the wall in the middle of the view. */
  look(x: number, y: number, eyeX: number, eyeY: number) {
    this.eye = { x: eyeX, y: eyeY }
    this.position.set(x + eyeX, y + eyeY, this.frame.distance)
    this.updateProjectionMatrix()
    this.updateMatrixWorld()
  }

  override updateProjectionMatrix() {
    if (!this.frame) return super.updateProjectionMatrix() // called once by the parent constructor
    const { width, height, distance } = this.frame
    const n = this.near / distance
    this.projectionMatrix.makePerspective(
      (-width / 2 - this.eye.x) * n, (width / 2 - this.eye.x) * n,
      (height / 2 - this.eye.y) * n, (-height / 2 - this.eye.y) * n,
      this.near, this.far, this.coordinateSystem,
    )
    this.projectionMatrixInverse.copy(this.projectionMatrix).invert()
  }
}

const ease = (t: number) => { const u = Math.max(0, Math.min(1, t)); return u * u }

/**
 * Turns the scroll position into a place on the wall and a time of day.
 *
 * The page is longer than the wall: once its foot is reached, the view stands still and the last stretch of scrolling
 * lets night fall. Everything is measured on the wall itself, so the hours belong to the motifs on every screen.
 */
export class WallTrack {
  constructor(private bounds: Box3) {}

  /** Part of the page in CSS pixels that moves the wall. */
  wallHeight(viewport: Viewport) {
    return Math.round((this.bounds.max.y - this.bounds.min.y) * viewport.scale)
  }

  /** Whole page: the wall, then nightfall. */
  pageHeight(viewport: Viewport) {
    return this.wallHeight(viewport) // STARRY NIGHT, off for now: + Math.round(viewport.height * wallConfig.night.dwell)
  }

  /** Height of the wall in the middle of the view. */
  middle(scrollY: number, viewport: Viewport) {
    return this.bounds.max.y - viewport.wallHeight / 2 - scrollY / viewport.scale
  }

  /** The reverse of `middle`, kept within the page. During nightfall the hour is kept instead. */
  scrollTo(wallY: number, viewport: Viewport) {
    const top = (this.bounds.max.y - viewport.wallHeight / 2 - wallY) * viewport.scale
    return Math.max(0, Math.min(this.pageHeight(viewport) - viewport.height, top))
  }

  /** The view only ever moves up and down. Every screen is framed so that the whole width fits, see `framing`. */
  center(scrollY: number, viewport: Viewport, out: { x: number, y: number }) {
    const half = viewport.wallHeight / 2
    const y = this.middle(scrollY, viewport)
    out.x = (this.bounds.max.x + this.bounds.min.x) / 2
    out.y = Math.max(this.bounds.min.y + half, Math.min(this.bounds.max.y - half, y))
    return out
  }

  /**
   * Distance down the wall that sets the hour. It is the middle of the view, except on tall screens: there the first and
   * the last motifs never reach the middle, so the place of interest goes to meet them.
   */
  time(scrollY: number, viewport: Viewport) {
    // STARRY NIGHT, off for now
    // const { dwell } = wallConfig.night
    const length = this.bounds.max.y - this.bounds.min.y
    const half = viewport.wallHeight / 2
    const end = Math.max(1, this.wallHeight(viewport) - viewport.height)
    const y = Math.max(0, Math.min(end, scrollY))
    const meet = viewport.height * 1.2
    const at = half + y / viewport.scale
      - Math.max(0, half - 8) * ease(1 - y / meet)
      + Math.max(0, half - 5) * ease(1 - (end - y) / meet)
    const foot = length - Math.min(5, half)
    // STARRY NIGHT, off for now
    // const night = Math.max(0, Math.min(1, (scrollY - end) / (viewport.height * dwell)))
    // return Math.min(at, foot) + (NIGHT_AT - foot) * night
    return Math.min(at, foot)
  }
}

// STARRY NIGHT, off for now
// /** The last hour of the day, see dayKeys. */
// const NIGHT_AT = dayKeys.at(-1)!.at
