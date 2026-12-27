import { HalfFloatType, LinearFilter, NoColorSpace, NodeMaterial, QuadMesh, RenderTarget, Vector2, Vector4 } from 'three/webgpu'
import type { DataTexture, WebGPURenderer } from 'three/webgpu'
import { Fn, Loop, atan, cos, exp, float, floor, fract, length, log2, max, min, mix, mod, normalize, screenUV, sin, smoothstep, texture, uniform, vec2, vec4 } from 'three/tsl'
import { airUniforms, lightUniforms } from './day'
import type { HeightField } from './height'
import { sampleAt } from './tsl'
import type { FloatNode, Vec2Node, Vec3Node } from './tsl'
import { wallConfig } from './wall.config'
import type { ShadowMethod, Viewport, WallQuality } from './wall.types'

/**
 * Share of the sun that reaches point `wall` past everything standing between them. x: solid forms, y: glass.
 * `start`, 0…1, shifts all steps a little.
 */
export function sunVisibility(field: HeightField, wall: Vec2Node, sun: Vec3Node, steps: number, start: FloatNode = float(0.5)) {
  const { tallest, reach } = wallConfig.shadows
  const here = field.at(wall).toVar()
  const ground = max(here.x, here.y).add(0.012).toVar()
  const flat = length(sun.xy).toVar()
  const way = sun.xy.div(flat).toVar()
  const climb = sun.z.div(flat).toVar()
  const far = min(float(tallest).sub(ground).max(0.05).div(climb), reach).toVar()
  const blocked = vec2(-1, -1).toVar()
  Loop(steps, ({ i }: { i: FloatNode }) => {
    // Short steps where a shadow begins, long ones where it is soft anyway.
    const f = float(i).add(start).add(0.1).div(steps).toVar()
    const t = f.mul(f).mul(far).add(0.035).toVar()
    const stride = f.mul(far).mul(2 / steps).toVar()
    // The sun is a disc: the further its light has travelled past an edge, the wider the half-shadow. It is never
    // narrower than what the light climbs from one step to the next, or the steps would show.
    const wide = t.mul(lightUniforms.softness).add(0.02).add(stride.mul(climb).mul(0.85)).toVar()
    const level = log2(max(stride.mul(0.55), wide.mul(0.8)).mul(field.perUnit)).clamp(0, 6)
    const heights = field.at(wall.add(way.mul(t)), level)
    blocked.assign(max(blocked, heights.xy.sub(ground.add(t.mul(climb))).div(wide)))
  })
  return smoothstep(vec2(1), vec2(-1), blocked)
}

/**
 * Leaves of an unseen garden and the frame of an unseen window, far out of focus. Shares of light, 1 = clear.
 * The pattern is thrown along the direction of the sun, so it travels as the sun does.
 */
function throughTheWindow(wall: Vec2Node, sun: Vec3Node, noise: DataTexture) {
  const { distance } = wallConfig.environment
  const { wind, leaves, window, clouds, drift } = airUniforms
  const cast = wall.add(sun.xy.div(sun.z.max(0.2)).mul(distance)).toVar()
  // The wind comes in gusts and moves a branch back and forth, it does not carry the leaves away.
  const gust = sin(wind.mul(0.31)).mul(0.5).add(sin(wind.mul(0.127).add(2)).mul(0.5))
  const sway = vec2(sin(wind.mul(0.53).add(cast.y.mul(0.11))).mul(0.34).add(gust.mul(0.5)), cos(wind.mul(0.41).add(cast.x.mul(0.09))).mul(0.24)).toVar()
  const read = (p: Vec2Node, size: number, level: number) => sampleAt(texture(noise), p.div(size), level)
  const bough = smoothstep(0.42, 0.66, read(cast.add(sway.mul(1.6)).mul(vec2(1, 0.72)), 64, 1).b)
  const leaf = smoothstep(0.40, 0.70, read(cast.add(sway.mul(2.4)).add(vec2(13, 7)), 34, 1).r)
  const shade = bough.mul(leaf.mul(0.72).add(0.28))
  // Tall panes, leaning with the light.
  const lean = atan(sun.x, sun.y.add(1.2)).mul(0.5)
  const across = cast.x.mul(cos(lean)).sub(cast.y.mul(sin(lean))).div(11.5)
  const down = cast.x.mul(sin(lean)).add(cast.y.mul(cos(lean))).div(17)
  const bar = (p: FloatNode, width: number) => exp(fract(p).sub(0.5).div(width).pow(2).negate())
  const frame = max(bar(across, 0.075), bar(down, 0.045))
  const veil = smoothstep(0.35, 0.8, read(wall.add(vec2(drift.mul(0.42), drift.mul(0.06))), 210, 2).b)
  return float(1).sub(shade.mul(leaves)).mul(float(1).sub(frame.mul(window).mul(0.6))).mul(float(1).sub(veil.mul(clouds).mul(0.7)))
}

/**
 * Light and shadow of the visible wall, worked out in the plane of the wall instead of on the screen.
 *
 *   R  sun past solid forms     G  sun through leaves and window     B  sun past glass
 *
 * Its texels are pinned to the plaster: scrolling shifts the window by whole texels, so shadow edges can neither
 * crawl nor shimmer. It costs the same on every screen, and is only redrawn when light or view have moved.
 */
export class ShadowField {
  readonly node
  /** left, top, width, height in wall units. */
  readonly window = uniform(new Vector4(0, 0, 1, 1))
  readonly steps: number
  private target: RenderTarget
  private rough: RenderTarget
  private quad: QuadMesh
  private filter: QuadMesh
  private texel = uniform(new Vector2())
  private materials = new Map<ShadowMethod, NodeMaterial>()
  private perUnit: number
  private columns = 1
  private rows = 1
  private last = new Float32Array(6).fill(Number.NaN)
  method: ShadowMethod = 'height field'
  /** How often it was redrawn, for the debug panel. */
  drawn = 0

  constructor(quality: WallQuality, private field: HeightField, private noise: DataTexture) {
    this.perUnit = wallConfig.shadows.field[quality]
    this.steps = wallConfig.shadows.steps[quality]
    const target = () => {
      const t = new RenderTarget(1, 1, { type: HalfFloatType, depthBuffer: false, magFilter: LinearFilter, minFilter: LinearFilter })
      t.texture.generateMipmaps = false
      t.texture.colorSpace = NoColorSpace
      return t
    }
    this.rough = target()
    this.target = target()
    this.node = texture(this.target.texture)
    this.filter = new QuadMesh(this.average())
    this.quad = new QuadMesh(this.add('height field', wall => sunVisibility(field, wall, normalize(lightUniforms.direction), this.steps, this.offset(wall))))
  }

  /** Another way to find shadows can be registered under its own name. Development only, see compare.ts. */
  add(method: ShadowMethod, visibility: (wall: Vec2Node) => Vec2Node) {
    const material = new NodeMaterial()
    material.name = `shadows: ${method}`
    material.depthTest = material.depthWrite = false
    material.fragmentNode = Fn(() => {
      const wall = this.place().toVar()
      const open = visibility(wall).toVar()
      return vec4(open.x, throughTheWindow(wall, normalize(lightUniforms.direction), this.noise), open.y, 1)
    })()
    this.materials.set(method, material)
    return material
  }

  use(method: ShadowMethod) {
    this.method = method
    this.quad.material = this.materials.get(method)!
    this.last.fill(Number.NaN)
  }

  /**
   * Sixteen texels in a square take their steps at sixteen different places, always in the same order. A second small pass
   * averages exactly such a square, so the pattern cancels out and leaves shadows as smooth as with sixteen times the steps.
   */
  private offset(wall: Vec2Node) {
    const cell = floor(wall.mul(this.perUnit).add(0.25))
    const bit = (v: FloatNode, half: number) => mod(floor(v.div(half)), 2)
    const [x0, x1, y0, y1] = [bit(cell.x, 1), bit(cell.x, 2), bit(cell.y, 1), bit(cell.y, 2)]
    const twist = (a: FloatNode, b: FloatNode) => a.add(b).sub(a.mul(b).mul(2))
    return twist(x1, y1).mul(8).add(y1.mul(4)).add(twist(x0, y0).mul(2)).add(y0).add(0.5).div(16)
  }

  /** The mean of four by four texels: four lookups, each exactly between four texels. The result sits half a texel off, see `sample`. */
  private average() {
    const material = new NodeMaterial()
    material.name = 'shadows: filter'
    material.depthTest = material.depthWrite = false
    const at = (x: number, y: number) => sampleAt(texture(this.rough.texture), screenUV.add(this.texel.mul(vec2(x, y))))
    material.fragmentNode = at(-0.5, -0.5).add(at(1.5, -0.5)).add(at(-0.5, 1.5)).add(at(1.5, 1.5)).mul(0.25)
    return material
  }

  private place() {
    return vec2(this.window.x.add(screenUV.x.mul(this.window.z)), this.window.y.sub(screenUV.y.mul(this.window.w)))
  }

  resize(viewport: Viewport) {
    // Raised forms lean outwards at the edges of the view, never further than this.
    this.columns = Math.ceil((viewport.wallWidth + 1.2) * this.perUnit)
    this.rows = Math.ceil((viewport.wallHeight + 1.2) * this.perUnit)
    this.rough.setSize(this.columns, this.rows)
    this.target.setSize(this.columns, this.rows)
    this.texel.value.set(1 / this.columns, 1 / this.rows)
    this.last.fill(Number.NaN)
  }

  /** (x, y): the point of the wall in the middle of the view. Returns whether anything had to be drawn. */
  update(renderer: WebGPURenderer, x: number, y: number) {
    const cell = 1 / this.perUnit
    const left = Math.round((x - (this.columns * cell) / 2) / cell) * cell
    const top = Math.round((y + (this.rows * cell) / 2) / cell) * cell
    const d = lightUniforms.direction.value
    const { last } = this
    const same = Math.abs(last[0]! - left) < 1e-4 && Math.abs(last[1]! - top) < 1e-4
      && Math.abs(last[2]! - d.x) + Math.abs(last[3]! - d.y) < 4e-4
      && Math.abs(last[4]! - airUniforms.wind.value) < 0.05 && Math.abs(last[5]! - lightUniforms.softness.value) < 1e-4
    if (same) return false
    last[0] = left; last[1] = top; last[2] = d.x; last[3] = d.y; last[4] = airUniforms.wind.value; last[5] = lightUniforms.softness.value
    this.window.value.set(left, top, this.columns * cell, this.rows * cell)
    const before = renderer.getRenderTarget()
    renderer.setRenderTarget(this.rough)
    this.quad.render(renderer)
    renderer.setRenderTarget(this.target)
    this.filter.render(renderer)
    renderer.setRenderTarget(before)
    this.drawn++
    return true
  }

  /** Light at a point of the wall. */
  sample(wall: Vec2Node) {
    const uv = vec2(wall.x.sub(this.window.x).div(this.window.z), this.window.y.sub(wall.y).div(this.window.w))
    return sampleAt(this.node, uv.sub(this.texel.mul(0.5)))
  }

  dispose() {
    this.rough.dispose()
    this.target.dispose()
    ;(this.filter.material as NodeMaterial).dispose()
    for (const m of this.materials.values()) m.dispose()
  }
}

/** Both kinds of shadow together, as one share of sunlight. */
export function sunShare(field: Vec3Node) {
  const { shadow } = lightUniforms
  return mix(1, field.x, shadow).mul(mix(1, field.z, shadow.mul(wallConfig.shadows.glass)))
}

