import { Group, Mesh, Scene, Vector4 } from 'three/webgpu'
import type { WebGPURenderer } from 'three/webgpu'
import { loadWallAssets } from './assets'
import type { WallAssets } from './assets'
import { WallCamera, WallTrack, measureViewport } from './camera'
import { reliefUniforms } from './deformation'
import { createWallMaterial } from './materials'
import { memoryUniforms } from './memory'
import { createNoiseTexture } from './noise'
import { PointerTracker } from './pointer'
import { AdaptiveResolution } from './quality'
import { backendName, createRenderer } from './renderer'
import { InteractionTrail } from './trail'
import type { Stroke } from './trail'
import { wallConfig } from './wall.config'
import type { ScrollState, Viewport, WallQuality } from './wall.types'

export interface EngineOptions {
  canvas: HTMLCanvasElement
  scroll: ScrollState
  reducedMotion: boolean
  forceWebGL?: boolean
  signal: AbortSignal
  onProgress: (share: number) => void
  /**
   * The page has to be this many CSS pixels high to show the whole wall. `scrollY` is where the
   * piece of wall that was in the middle of the view has moved to.
   */
  onLayout: (pageHeight: number, scrollY: number) => void
}

const clamp01 = (v: number) => Math.max(0, Math.min(1, v))

/** Owns everything that lives on the GPU. Knows nothing about Vue. */
export class WallEngine {
  readonly backend: string
  readonly trail: InteractionTrail
  readonly pointer: PointerTracker
  readonly resolution: AdaptiveResolution
  viewport: Viewport = { width: 1, height: 1, wallWidth: 1, wallHeight: 1, scale: 1 }

  private scene = new Scene()
  private wall = new Group()
  private camera = new WallCamera()
  private track: WallTrack
  private noise = createNoiseTexture()
  private stroke: Stroke = { fromX: 0, fromY: 0, toX: 0, toY: 0, radius: 1, strength: 0 }
  private glow = new Vector4(0, 0, 1, 1)
  private glowStrength = 0
  private eye = { x: 0, y: 0 }
  private lastScroll = Number.NaN
  private scrolledAt = 0
  private awakeUntil = 0
  private introStart = 0
  private introOver: boolean
  private strokeAlive = false
  /** Frames actually drawn, and what the last one cost. For the debug panel and for tests. */
  drawn = 0
  readonly cost = { calls: 0, triangles: 0 }

  static async create(options: EngineOptions) {
    const small = Math.min(screen.width, screen.height) < 700 || matchMedia('(hover: none)').matches
    const quality: WallQuality = small ? 'light' : 'high'
    const [renderer, assets] = await Promise.all([
      createRenderer(options.canvas, options.forceWebGL),
      loadWallAssets(quality, options.signal, options.onProgress),
    ])
    const engine = new WallEngine(options, renderer, assets, quality)
    await engine.prepare()
    if (options.signal.aborted) {
      engine.dispose()
      options.signal.throwIfAborted()
    }
    return engine
  }

  private constructor(private options: EngineOptions, readonly renderer: WebGPURenderer, private assets: WallAssets, quality: WallQuality) {
    this.backend = backendName(renderer)
    this.track = new WallTrack(assets.bounds)
    this.trail = new InteractionTrail(quality, this.noise)
    this.resolution = new AdaptiveResolution(quality, renderer)
    this.pointer = new PointerTracker(() => this.wake())
    this.introOver = options.reducedMotion
    // Without motion the wall is simply finished: fully raised, with its colours.
    this.force(options.reducedMotion ? 1 : -1)

    const materials = new Map<string, ReturnType<typeof createWallMaterial>>()
    for (const piece of assets.pieces) {
      const key = `${piece.surface} ${piece.atlas}`
      let material = materials.get(key)
      if (!material) {
        material = createWallMaterial({ surface: piece.surface, light: assets.light[piece.atlas]!, thin: piece.surface === 'tennis' || (piece.surface !== 'glass' && !['bare_wall', 'starry_night'].includes(piece.atlas)), trail: this.trail, noise: this.noise, tennisMask: assets.tennisMask, skin: assets.skin, night: assets.night })
        materials.set(key, material)
      }
      const mesh = new Mesh(piece.geometry, material)
      mesh.name = piece.name
      mesh.position.set(piece.x, piece.y, 0)
      mesh.updateMatrixWorld()
      mesh.matrixAutoUpdate = mesh.matrixWorldAutoUpdate = false
      this.wall.add(mesh)
    }
    this.scene.add(this.wall)
    this.scene.matrixWorldAutoUpdate = false
  }

  /** Compiles all shaders and uploads all textures while the page is still covered. */
  private async prepare() {
    this.resize()
    for (const { a, b } of Object.values(this.assets.light)) {
      this.renderer.initTexture(a)
      this.renderer.initTexture(b)
    }
    for (const t of [this.assets.skin.strokes, this.assets.skin.grain, this.assets.night]) this.renderer.initTexture(t)
    this.place(0)
    this.trail.update(this.renderer, 0, 0, 0, this.stroke, this.glow, 0)
    for (const mesh of this.wall.children) mesh.frustumCulled = false
    await this.renderer.compileAsync(this.scene, this.camera)
    this.renderer.render(this.scene, this.camera)
    for (const mesh of this.wall.children) mesh.frustumCulled = true
  }

  /** Begins the opening stroke. Called when the wall becomes visible. */
  start() {
    this.introStart = performance.now() + wallConfig.intro.delay * 1000
    this.wake()
  }

  resize() {
    const { canvas } = this.options
    const width = canvas.clientWidth || innerWidth
    const height = canvas.clientHeight || innerHeight
    if (width === this.viewport.width && height === this.viewport.height) return
    const middle = this.track.middle(this.options.scroll.y, this.viewport)
    const first = this.viewport.width === 1
    this.viewport = measureViewport(width, height)
    this.renderer.setPixelRatio(this.resolution.ratio)
    this.renderer.setSize(width, height, false)
    this.camera.setFrame(this.viewport)
    this.trail.resize(this.viewport)
    this.strokeAlive = false
    this.options.onLayout(this.track.pageHeight(this.viewport), first ? this.options.scroll.y : this.track.scrollTo(middle, this.viewport))
    this.wake()
  }

  /** Fixes relief and colour at a value from 0 to 1. −1 lets them follow the visitor again. */
  force(relief: number, memory = relief) {
    reliefUniforms.forced.value = relief
    memoryUniforms.forced.value = memory
    this.wake()
  }

  /** Keeps drawing until every colour has had time to fade completely. */
  wake() {
    this.awakeUntil = performance.now() + (wallConfig.geometry.fall + wallConfig.memory.fadeSlow * 2) * 1000
  }

  private place(scrollY: number) {
    const center = this.track.center(scrollY, this.viewport)
    this.camera.look(center.x, center.y, this.eye.x, this.eye.y)
    return center
  }

  /** One frame. `scroll` has already been updated by Lenis in the same tick. */
  update(now: number, delta: number) {
    const { scroll, reducedMotion } = this.options
    if (scroll.y !== this.lastScroll) {
      this.lastScroll = scroll.y
      this.scrolledAt = now
      this.wake()
    }
    if (now > this.awakeUntil) return this.resolution.pause()

    const center = this.place(scroll.y)
    if (!reducedMotion) {
      this.moveEye(delta)
      this.updateStroke(now, center)
      this.updateGlow(now, delta, center)
      this.trail.update(this.renderer, delta, center.x, center.y, this.stroke, this.glow, this.glowStrength)
    }
    this.renderer.info.reset()
    // A new resolution empties the canvas, so it is only changed right before drawing.
    if (this.renderer.getPixelRatio() !== this.resolution.ratio) this.renderer.setPixelRatio(this.resolution.ratio)
    this.renderer.render(this.scene, this.camera)
    this.cost.calls = this.renderer.info.render.drawCalls
    this.cost.triangles = this.renderer.info.render.triangles
    this.drawn++
    this.resolution.measure(delta)
  }

  private moveEye(delta: number) {
    const { parallax, parallaxEase } = wallConfig.camera
    const { width, height } = this.viewport
    const on = this.pointer.active && this.pointer.hover
    const k = 1 - Math.exp((-3 * delta) / parallaxEase)
    this.eye.x += ((on ? (this.pointer.x / width - 0.5) * 2 * parallax : 0) - this.eye.x) * k
    this.eye.y += ((on ? (0.5 - this.pointer.y / height) * 2 * parallax : 0) - this.eye.y) * k
  }

  /**
   * Turns the pointer into a stroke on the wall. The previous point is kept in wall units: when the
   * page scrolls under a resting pointer, the stroke runs along the wall just the same.
   */
  private updateStroke(now: number, center: { x: number, y: number }) {
    const { pointer, stroke, viewport } = this
    const { trail, scroll: s } = wallConfig
    const speed = Math.max(-1, Math.min(1, this.options.scroll.velocity / (viewport.height * s.fullVelocity)))
    let x: number
    let y: number
    let alive = pointer.active
    if (pointer.used) this.introOver = true
    if (alive) {
      x = center.x + (pointer.x - viewport.width / 2) / viewport.scale
      y = center.y - (pointer.y - viewport.height / 2) / viewport.scale
    }
    else {
      const t = this.introOver ? 2 : (now - this.introStart) / 1000 / wallConfig.intro.duration
      alive = this.introStart > 0 && t >= 0 && t <= 1 && this.options.scroll.y < viewport.height * 0.5
      if (t > 1) this.introOver = true
      ;[x, y] = alive ? introPoint(t) : [stroke.toX, stroke.toY]
      if (alive) this.wake()
    }
    // A new contact starts where it lands, without a line from the last one.
    stroke.fromX = this.strokeAlive ? stroke.toX : x
    stroke.fromY = this.strokeAlive ? stroke.toY : y
    stroke.toX = x
    // Scrolling draws the stroke a little further in the direction of travel.
    stroke.toY = y - speed * s.velocityStretch
    stroke.radius = (pointer.hover ? trail.radius : trail.radiusTouch) * (1 + Math.abs(speed) * s.velocityRadius)
    stroke.strength = alive ? 1 : 0
    this.strokeAlive = alive
  }

  private updateGlow(now: number, delta: number, center: { x: number, y: number }) {
    const { auto } = wallConfig
    const { wallWidth, wallHeight, height } = this.viewport
    const moving = !this.pointer.hover && now - this.scrolledAt < auto.linger * 1000
    this.glowStrength = clamp01(this.glowStrength + ((moving ? auto.strength : 0) - this.glowStrength) * (1 - Math.exp(-7 * delta)))
    // The first and last compositions never reach the middle of a tall view, so the area goes to meet them.
    const y = this.options.scroll.y
    const fromTop = clamp01(1 - y / (height * 0.6))
    const fromFoot = clamp01(1 - (this.track.pageHeight(this.viewport) - height - y) / (height * 0.6))
    const down = (auto.atTop - 0.5) * fromTop + (auto.atFoot - 0.5) * fromFoot
    this.glow.set(center.x, center.y - down * wallHeight, wallWidth * auto.width, wallHeight * auto.height)
  }

  dispose() {
    this.pointer.dispose()
    this.trail.dispose()
    this.noise.dispose()
    const seen = new Set((this.wall.children as Mesh[]).map(m => m.material))
    for (const m of seen) (m as { dispose: () => void }).dispose()
    this.scene.clear()
    this.assets.dispose()
    this.renderer.dispose()
  }
}

/** Point on the opening stroke, 0 ≤ t ≤ 1: a Catmull-Rom curve through the points in the config. */
function introPoint(t: number): [number, number] {
  const { path } = wallConfig.intro
  const eased = t * t * (3 - 2 * t) * (path.length - 1)
  const i = Math.min(Math.floor(eased), path.length - 2)
  const f = eased - i
  const p = (k: number) => path[Math.max(0, Math.min(path.length - 1, k))]!
  const at = (axis: 0 | 1) => {
    const [a, b, c, d] = [p(i - 1)[axis], p(i)[axis], p(i + 1)[axis], p(i + 2)[axis]]
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
  }
  return [at(0), at(1)]
}
