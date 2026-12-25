import { HalfFloatType, LinearFilter, NodeMaterial, NoColorSpace, QuadMesh, RenderTarget, Vector2, Vector4 } from 'three/webgpu'
import type { DataTexture, WebGPURenderer } from 'three/webgpu'
import { Fn, clamp, exp, float, length, max, mix, screenUV, select, smoothstep, step, texture, uniform, vec2, vec4 } from 'three/tsl'
import { wallConfig } from './wall.config'
import type { Viewport, WallQuality } from './wall.types'
import { sampleAt } from './tsl'
import type { FloatNode, Vec2Node } from './tsl'

/** A stroke of the pointer between two frames, in wall units. */
export interface Stroke { fromX: number, fromY: number, toX: number, toY: number, radius: number, strength: number }

/**
 * The memory of where the wall has been touched.
 *
 * A small texture covers the visible piece of wall plus a margin. Every frame a shader reads the
 * previous texture and writes the next one ("ping-pong"):
 *
 *   R  height   how far the relief has risen
 *   G  memory   colour that fades quickly
 *   B  memory   colour that lingers a little
 *   A  speed    how fast R is moving, per second
 *
 * R and A together are a critically damped spring: stiff while the pointer pushes, soft when it
 * lets go. The leading edge answers at once, a fast sweep carries on by its own momentum, and the
 * release starts and ends gently. G and B follow R with one short delay each, nothing else.
 *
 * The texture is pinned to the wall, not to the screen. When the page scrolls, the window moves by
 * whole texels and the content is read with that offset. Raised parts therefore travel with the
 * sculpture, and nothing is blurred by resampling.
 */
export class InteractionTrail {
  private read: RenderTarget
  private write: RenderTarget
  private quad: QuadMesh
  private cell = 1
  private columns = 1
  private rows = 1
  private left = 0
  private top = 0
  private fresh = true

  /** Always points at the newest texture. Materials sample this node. */
  readonly node
  private previous
  /** left, top, width, height of the window in wall units. */
  readonly window = uniform(new Vector4(0, 0, 1, 1))
  private shift = uniform(new Vector2())
  private delta = uniform(0)
  private strokeA = uniform(new Vector2())
  private strokeB = uniform(new Vector2())
  private strokeRadius = uniform(1)
  private strokeStrength = uniform(0)
  private glow = uniform(new Vector4(0, 0, 1, 1))
  private glowStrength = uniform(0)

  /** Tunable while running, see debug.ts. */
  readonly settings = {
    softness: uniform(wallConfig.trail.softness),
    organic: uniform(wallConfig.trail.organic),
    rise: uniform(wallConfig.geometry.rise),
    fall: uniform(wallConfig.geometry.fall),
    fadeIn: uniform(wallConfig.memory.fadeIn),
    fadeFast: uniform(wallConfig.memory.fadeFast),
    fadeSlow: uniform(wallConfig.memory.fadeSlow),
  }

  constructor(private quality: WallQuality, noise: DataTexture) {
    const target = () => {
      const t = new RenderTarget(1, 1, { type: HalfFloatType, depthBuffer: false, magFilter: LinearFilter, minFilter: LinearFilter })
      t.texture.generateMipmaps = false
      t.texture.colorSpace = NoColorSpace
      return t
    }
    this.read = target()
    this.write = target()
    this.node = texture(this.read.texture)
    this.previous = texture(this.read.texture)

    const material = new NodeMaterial()
    material.name = 'interaction trail'
    material.depthTest = false
    material.depthWrite = false
    material.fragmentNode = this.buildShader(noise)
    this.quad = new QuadMesh(material)
  }

  private buildShader(noise: DataTexture) {
    const s = this.settings

    /** Share of the remaining way covered in this frame. After `seconds`, 95 % of the way is done. */
    const approach = (seconds: FloatNode) => float(1).sub(exp(this.delta.mul(-3).div(max(seconds, 0.001))))

    return Fn(() => {
      const uv = screenUV
      const wall = vec2(this.window.x.add(uv.x.mul(this.window.z)), this.window.y.sub(uv.y.mul(this.window.w)))

      // What this spot of the wall remembered one frame ago. New wall enters untouched.
      const before = uv.add(this.shift).toVar()
      const known = step(0, before.x).mul(step(before.x, 1)).mul(step(0, before.y)).mul(step(before.y, 1))
      const old = sampleAt(this.previous, before).mul(known).toVar()

      // Distance to the line the pointer has drawn since the last frame, so that fast strokes stay closed.
      const line = this.strokeB.sub(this.strokeA)
      const along = clamp(wall.sub(this.strokeA).dot(line).div(max(line.dot(line), 1e-5)), 0, 1)
      const distance = length(wall.sub(this.strokeA).sub(line.mul(along))).div(this.strokeRadius)

      // The edge wanders with a noise that belongs to the wall, like plaster giving way unevenly.
      const grain = sampleAt(texture(noise), wall.div(wallConfig.trail.organicScale * 4)).r
        .add(sampleAt(texture(noise), wall.div(wallConfig.trail.organicScale)).r.mul(0.45)).div(1.45).sub(0.5)
      const wander = grain.mul(2).mul(s.organic)
      const brush = smoothstep(float(1), float(1).sub(s.softness), distance.add(wander)).mul(this.strokeStrength)

      // The soft light in the middle of the view that stands in for the pointer on touch screens.
      const g = length(wall.sub(this.glow.xy).div(this.glow.zw))
      const glow = smoothstep(1, 0.25, g.add(wander)).mul(this.glowStrength)

      // The exact solution of a critically damped spring over one frame, so the frame rate does not
      // matter. 3.89 and 4.74 turn "90 % after rise" and "5 % after fall" into spring frequencies.
      const target = max(brush, glow).toVar()
      const omega = select(target.greaterThan(old.r), float(3.89).div(max(s.rise, 0.01)), float(4.74).div(max(s.fall, 0.01))).toVar()
      const offset = old.r.sub(target).toVar()
      const push = old.a.add(omega.mul(offset)).mul(this.delta).toVar()
      const damp = exp(omega.mul(this.delta).negate()).toVar()
      const free = target.add(offset.add(push).mul(damp)).toVar()
      const height = clamp(free, 0, 1).toVar()
      const speed = select(free.equal(height), old.a.sub(omega.mul(push)).mul(damp), float(0))
      const wanted = smoothstep(wallConfig.memory.from, wallConfig.memory.to, height).toVar()
      const fast = mix(old.g, wanted, approach(select(wanted.greaterThan(old.g), s.fadeIn, s.fadeFast)))
      const slow = mix(old.b, wanted, approach(select(wanted.greaterThan(old.b), s.fadeIn, s.fadeSlow)))
      return vec4(height, fast, slow, speed)
    })()
  }

  resize(viewport: Viewport) {
    const { margin, resolution } = wallConfig.trail
    const width = viewport.wallWidth * (1 + 2 * margin)
    const height = viewport.wallHeight * (1 + 2 * margin)
    this.cell = Math.max(width, height) / resolution[this.quality]
    this.columns = Math.ceil(width / this.cell) + 1
    this.rows = Math.ceil(height / this.cell) + 1
    this.read.setSize(this.columns, this.rows)
    this.write.setSize(this.columns, this.rows)
    this.fresh = true
  }

  /** Draws the next state. (x, y): the point of the wall in the middle of the view. */
  update(renderer: WebGPURenderer, delta: number, x: number, y: number, stroke: Stroke, glow: Vector4, glowStrength: number) {
    const width = this.columns * this.cell
    const height = this.rows * this.cell
    // Snapped to whole texels: see the note on the class.
    const left = Math.round((x - width / 2) / this.cell) * this.cell
    const top = Math.round((y + height / 2) / this.cell) * this.cell
    if (this.fresh) this.shift.value.set(2, 2) // nothing to remember
    else this.shift.value.set((left - this.left) / width, (this.top - top) / height)
    this.fresh = false
    this.left = left
    this.top = top
    this.window.value.set(left, top, width, height)
    this.delta.value = delta
    this.strokeA.value.set(stroke.fromX, stroke.fromY)
    this.strokeB.value.set(stroke.toX, stroke.toY)
    this.strokeRadius.value = stroke.radius
    this.strokeStrength.value = stroke.strength
    this.glow.value.copy(glow)
    this.glowStrength.value = glowStrength

    this.previous.value = this.read.texture
    const target = renderer.getRenderTarget()
    renderer.setRenderTarget(this.write)
    this.quad.render(renderer)
    renderer.setRenderTarget(target)
    ;[this.read, this.write] = [this.write, this.read]
    this.node.value = this.read.texture
  }

  /** The state at a point of the wall. Works in the vertex stage too, hence the explicit mip level. */
  sample(wall: Vec2Node) {
    const uv = vec2(wall.x.sub(this.window.x).div(this.window.z), this.window.y.sub(wall.y).div(this.window.w))
    return sampleAt(this.node, uv)
  }

  dispose() {
    this.read.dispose()
    this.write.dispose()
    ;(this.quad.material as NodeMaterial).dispose()
  }
}
