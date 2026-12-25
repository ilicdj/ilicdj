import { PerspectiveCamera } from 'three/webgpu'
import type { Box3 } from 'three/webgpu'
import { wallConfig } from './wall.config'
import type { Viewport } from './wall.types'

const lerp = (a: number, b: number, t: number) => a + (b - a) * t
const ease = (t: number) => t * t * (3 - 2 * t)

/** Reads a value from a list of [position, value] pairs, sorted by rising position. */
function between(list: readonly (readonly [number, number])[], at: number, shape = (t: number) => t) {
  if (at <= list[0]![0]) return list[0]![1]
  for (let i = 1; i < list.length; i++) {
    const [p0, v0] = list[i - 1]!
    const [p1, v1] = list[i]!
    if (at <= p1) return lerp(v0, v1, shape((at - p0) / (p1 - p0)))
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

/** Turns the scroll position into a place on the wall. */
export class WallTrack {
  constructor(private bounds: Box3) {}

  /** Page height in CSS pixels that shows the wall from its top edge to its foot. */
  pageHeight(viewport: Viewport) {
    return Math.round((this.bounds.max.y - this.bounds.min.y) * viewport.scale)
  }

  /** Height of the wall in the middle of the view. */
  middle(scrollY: number, viewport: Viewport) {
    return this.bounds.max.y - viewport.wallHeight / 2 - scrollY / viewport.scale
  }

  /** The reverse of `middle`, kept within the page. */
  scrollTo(wallY: number, viewport: Viewport) {
    const top = (this.bounds.max.y - viewport.wallHeight / 2 - wallY) * viewport.scale
    return Math.max(0, Math.min(this.pageHeight(viewport) - viewport.height, top))
  }

  center(scrollY: number, viewport: Viewport) {
    const half = viewport.wallHeight / 2
    const y = this.middle(scrollY, viewport)
    return { x: this.sideways(y, viewport), y: Math.max(this.bounds.min.y + half, Math.min(this.bounds.max.y - half, y)) }
  }

  /** Narrow screens cannot show the whole width, so the view wanders from composition to composition. */
  private sideways(y: number, viewport: Viewport) {
    const room = Math.max(0, (this.bounds.max.x - this.bounds.min.x - viewport.wallWidth) / 2 - wallConfig.camera.inset)
    const middle = (this.bounds.max.x + this.bounds.min.x) / 2
    const wanted = between(wallConfig.camera.path.map(([py, px]) => [-py, px] as const), -y, ease)
    return Math.max(middle - room, Math.min(middle + room, wanted))
  }
}
