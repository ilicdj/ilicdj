import { Group, Mesh, Scene } from 'three/webgpu'
import type { WebGPURenderer } from 'three/webgpu'
import { loadWallAssets } from './assets'
import type { WallAssets } from './assets'
import { AttentionField } from './attention'
import type { Stroke } from './attention'
import { WallCamera, WallTrack, measureViewport } from './camera'
import { Daylight, nightUniforms } from './day'
import { HeightField } from './height'
import { createLampMaterial, isLamp } from './lamp'
import { Letters, letterUniforms } from './lettering'
import { clearColor, createWallMaterial } from './materials'
import { createNoiseTexture } from './noise'
import { pigmentUniforms } from './pigment'
import { PointerTracker } from './pointer'
import { AdaptiveResolution } from './quality'
import { backendName, createRenderer } from './renderer'
import { ShadowField } from './shadows'
import { wallConfig } from './wall.config'
import type { ScrollState, Viewport, WallLayout, WallQuality } from './wall.types'

export interface EngineOptions {
  canvas: HTMLCanvasElement
  scroll: ScrollState
  reducedMotion: boolean
  forceWebGL?: boolean
  /** Development only: try the light version on a large screen, or the other way round. */
  quality?: WallQuality
  signal: AbortSignal
  onProgress: (share: number) => void
  onLayout: (layout: WallLayout) => void
  /** Called when the wall has become too dark for dark text, or bright enough again. */
  onDark: (dark: boolean) => void
}

/** Owns everything that lives on the GPU. Knows nothing about Vue. */
export class WallEngine {
  readonly backend: string
  readonly daylight = new Daylight()
  readonly attention: AttentionField
  readonly shadows: ShadowField
  readonly heights: HeightField
  readonly pointer: PointerTracker
  readonly resolution: AdaptiveResolution
  viewport: Viewport = { width: 1, height: 1, wallWidth: 1, wallHeight: 1, scale: 1 }

  /** Words on the wall, once `loadLetters` is done. */
  letters?: Letters

  readonly scene = new Scene()
  readonly camera = new WallCamera()
  private wall = new Group()
  private track: WallTrack
  private noise = createNoiseTexture()
  private stroke: Stroke = { fromX: 0, fromY: 0, toX: 0, toY: 0, radius: 1, strength: 0 }
  private strokeAlive = false
  private eye = { x: 0, y: 0 }
  private center = { x: 0, y: 0 }
  private lastScroll = Number.NaN
  private busyAt = 0
  private drawnAt = 0
  private dirty = true
  private dark = false
  /** Frames actually drawn, and what the last one cost. For the debug panel and for tests. */
  drawn = 0
  readonly cost = { calls: 0, triangles: 0 }

  static async create(options: EngineOptions) {
    const small = Math.min(screen.width, screen.height) < 700 || matchMedia('(hover: none)').matches
    const quality: WallQuality = options.quality ?? (small ? 'light' : 'high')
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

  private constructor(private options: EngineOptions, readonly renderer: WebGPURenderer, readonly assets: WallAssets, readonly quality: WallQuality) {
    this.backend = backendName(renderer)
    this.track = new WallTrack(assets.bounds)
    this.heights = new HeightField(quality, this.backend === 'WebGPU')
    this.shadows = new ShadowField(quality, this.heights, this.noise)
    this.attention = new AttentionField(quality, this.noise)
    this.resolution = new AdaptiveResolution(quality, renderer)
    this.pointer = new PointerTracker(() => this.wake())
    // Without motion nobody has to look for the pigments: they are simply there, a little faded.
    if (options.reducedMotion) {
      pigmentUniforms.forced.value = 0.78
      // Except the painted night. That still waits for the evening.
      nightUniforms.touch.value = 0
    }

    const materials = new Map<string, ReturnType<typeof createWallMaterial>>()
    for (const piece of assets.pieces) {
      const { surface } = piece
      const key = isLamp(surface) ? surface : `${surface} ${piece.forms} ${piece.nearLamp}` // STARRY NIGHT, off for now: ${piece.nearStars}
      let material = materials.get(key)
      if (!material) {
        material = isLamp(surface) ? createLampMaterial(surface, this.shadows) : createWallMaterial({
          surface, forms: piece.forms, /* STARRY NIGHT, off for now: nearStars: piece.nearStars, night: assets.night, */ nearLamp: piece.nearLamp, plaster: assets.plaster, wash: assets.wash,
          tennisMask: assets.tennisMask, attention: this.attention, shadows: this.shadows, heights: this.heights, noise: this.noise,
        })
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
    for (const t of this.assets.textures) this.renderer.initTexture(t)
    this.heights.capture(this.renderer, this.assets.pieces, clearColor())
    this.advance(0)
    for (const mesh of this.wall.children) mesh.frustumCulled = false
    await this.renderer.compileAsync(this.scene, this.camera)
    this.renderer.render(this.scene, this.camera)
    for (const mesh of this.wall.children) mesh.frustumCulled = true
  }

  /** Loads both faces and compiles their shader. The wall is already visible by then and goes on. */
  async loadLetters() {
    const letters = await Letters.load(this.options.signal)
    this.options.signal.throwIfAborted()
    const { assets } = this
    letters.addTo(this.scene, (face, font) => createWallMaterial({
      surface: 'plaster', forms: [0, 1], /* STARRY NIGHT, off for now: nearStars: true, night: assets.night, */ nearLamp: true, plaster: assets.plaster, wash: assets.wash, tennisMask: assets.tennisMask,
      attention: this.attention, shadows: this.shadows, heights: this.heights, noise: this.noise, letters: { face, font },
    }))
    for (const mesh of this.scene.children.filter(c => c.name.startsWith('letters'))) await this.renderer.compileAsync(mesh, this.camera, this.scene)
    this.letters = letters
  }

  resize() {
    const { canvas, onLayout, scroll } = this.options
    const width = canvas.clientWidth || innerWidth
    const height = canvas.clientHeight || innerHeight
    if (width === this.viewport.width && height === this.viewport.height) return
    const middle = this.track.middle(scroll.y, this.viewport)
    const first = this.viewport.width === 1
    this.viewport = measureViewport(width, height)
    this.renderer.setPixelRatio(this.resolution.ratio)
    this.renderer.setSize(width, height, false)
    this.camera.setFrame(this.viewport)
    this.attention.resize(this.viewport)
    this.shadows.resize(this.viewport)
    this.strokeAlive = false
    onLayout({
      pageHeight: this.track.pageHeight(this.viewport),
      wallHeight: this.track.wallHeight(this.viewport),
      unit: this.viewport.scale,
      scrollY: first ? scroll.y : this.track.scrollTo(middle, this.viewport),
    })
    this.wake()
  }

  /** Somebody or something has moved: draw every frame again. */
  wake() {
    this.dirty = true
    this.busyAt = performance.now()
  }

  /** Steps 2 to 7 of a frame, see `update`. */
  private advance(delta: number) {
    const { options, viewport, pointer, eye } = this
    const { scroll, reducedMotion } = options
    const { cursor, camera } = wallConfig
    const { x, y } = this.track.center(scroll.y, viewport, this.center)

    // The visitor's hand, −1…1 from the middle of the view.
    const present = pointer.active && !reducedMotion
    const handX = present ? (pointer.x / viewport.width - 0.5) * 2 : 0
    const handY = present ? (0.5 - pointer.y / viewport.height) * 2 : 0
    const k = 1 - Math.exp((-3 * delta) / camera.parallaxEase)
    const sway = present && pointer.hover ? camera.parallax : 0
    eye.x += (handX * sway - eye.x) * k
    eye.y += (handY * sway - eye.y) * k
    this.camera.look(x, y, eye.x, eye.y)

    this.daylight.update(this.track.time(scroll.y, viewport), handX, handY, present, pointer.hover ? 1 : cursor.touch, reducedMotion, delta)
    pigmentUniforms.trace.value = this.daylight.pigment

    const { turn, dusk, halo, calm } = wallConfig.lettering
    const share = ([from, to]: readonly [number, number]) => Math.max(0, Math.min(1, (from - this.daylight.wall) / (from - to)))
    letterUniforms.turn.value = share(turn)
    letterUniforms.dusk.value = share(dusk)
    this.letters?.clear(y + viewport.wallHeight / 2, viewport.scale)
    letterUniforms.halo.value = halo * (1 - 0.8 * share(calm))

    if (!reducedMotion) {
      this.updateStroke(delta, x, y)
      this.attention.wander(delta, y, viewport)
    }
    this.attention.update(this.renderer, delta, x, y, this.stroke)
    this.shadows.update(this.renderer, x, y)

    // Text changes sides where dark and light read equally well, with a little play so that it cannot flicker.
    const dark = this.daylight.wall < (this.dark ? 0.195 : 0.18)
    if (dark !== this.dark) options.onDark(this.dark = dark)
  }

  /**
   * One frame, always in the same order and on the one clock of the site:
   *   1  Lenis has moved the page (utils/ticker.ts)      5  the hand turns the sun
   *   2  its position is read                            6  attention and pigment
   *   3  camera                                          7  leaves, clouds, shadows
   *   4  time of day                                     8  the wall is drawn
   */
  update(now: number, delta: number) {
    if (document.hidden) return
    const { scroll, reducedMotion } = this.options
    if (scroll.y !== this.lastScroll) {
      this.lastScroll = scroll.y
      this.wake()
    }
    const { restAfter, restFrame } = wallConfig.quality
    const resting = now - this.busyAt > restAfter * 1000
    // With reduced motion nothing changes by itself, so nothing has to be drawn.
    if (resting && reducedMotion && !this.dirty) return this.resolution.pause()
    const since = (now - this.drawnAt) / 1000
    if (resting && since < restFrame) return
    this.drawnAt = now
    if (resting) this.dirty = false

    this.advance(resting ? Math.min(since, 0.1) : delta)
    this.renderer.info.reset()
    // A new resolution empties the canvas, so it is only changed right before drawing.
    if (this.renderer.getPixelRatio() !== this.resolution.ratio) this.renderer.setPixelRatio(this.resolution.ratio)
    this.renderer.render(this.scene, this.camera)
    this.cost.calls = this.renderer.info.render.drawCalls
    this.cost.triangles = this.renderer.info.render.triangles
    this.drawn++
    if (resting) this.resolution.pause()
    else this.resolution.measure(delta)
  }

  /**
   * Where the visitor is looking. The previous point is kept in wall units, so a page that scrolls under a resting hand
   * counts as movement too: what rushes past is not being looked at.
   */
  private updateStroke(delta: number, centerX: number, centerY: number) {
    const { pointer, stroke, viewport } = this
    const { radius, radiusTouch, haste } = wallConfig.pigment
    const tapped = !pointer.active && performance.now() < pointer.tap.until
    const alive = pointer.active || tapped
    if (alive) {
      const px = tapped ? pointer.tap.x : pointer.x
      const py = tapped ? pointer.tap.y : pointer.y
      stroke.fromX = stroke.toX
      stroke.fromY = stroke.toY
      stroke.toX = centerX + (px - viewport.width / 2) / viewport.scale
      stroke.toY = centerY - (py - viewport.height / 2) / viewport.scale
      if (!this.strokeAlive) {
        stroke.fromX = stroke.toX
        stroke.fromY = stroke.toY
      }
    }
    const speed = delta > 0 ? Math.hypot(stroke.toX - stroke.fromX, stroke.toY - stroke.fromY) / delta : 0
    const calm = 1 / (1 + (speed / haste) ** 2)
    // Strength follows with a short delay, or a hand that trembles would make the pigment tremble.
    const wanted = alive ? calm : 0
    stroke.strength += (wanted - stroke.strength) * (1 - Math.exp(-delta / 0.05))
    stroke.radius = pointer.hover ? radius : radiusTouch
    this.strokeAlive = alive
  }

  dispose() {
    this.letters?.dispose()
    this.pointer.dispose()
    this.attention.dispose()
    this.shadows.dispose()
    this.heights.dispose()
    this.noise.dispose()
    const seen = new Set((this.wall.children as Mesh[]).map(m => m.material))
    for (const m of seen) (m as { dispose: () => void }).dispose()
    this.scene.clear()
    this.assets.dispose()
    this.renderer.dispose()
  }
}
