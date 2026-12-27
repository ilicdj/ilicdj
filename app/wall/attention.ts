import { HalfFloatType, LinearFilter, NoColorSpace, NodeMaterial, QuadMesh, RenderTarget, Vector2, Vector4 } from 'three/webgpu'
import type { DataTexture, WebGPURenderer } from 'three/webgpu'
import { Fn, clamp, exp, float, int, length, max, mix, screenUV, select, smoothstep, step, texture, uniform, uniformArray, vec2, vec4 } from 'three/tsl'
import { PigmentDrift } from './drift'
import { wallConfig } from './wall.config'
import type { Viewport, WallQuality } from './wall.types'
import { sampleAt } from './tsl'
import type { FloatNode, Vec2Node } from './tsl'

/** The path of the hand between two frames, in wall units. `strength` falls with its speed. */
export interface Stroke { fromX: number, fromY: number, toX: number, toY: number, radius: number, strength: number }

/**
 * Where the visitor has really looked, as opposed to merely passed by.
 *
 * A small texture covers the visible piece of wall plus a margin. Every frame a shader reads the previous texture and
 * writes the next one:
 *
 *   R  attention   fills while the hand stays close, empties when it leaves. Nothing happens below a threshold.
 *   G  pigment     follows attention: comes in quickly, fades more slowly
 *   B  pigment     the same, but lingers
 *   A  drift       colour that wanders by itself. Has no threshold and no memory: it swells and sinks only as drift.ts says
 *
 * It has nothing to do with light. The texture is pinned to the wall: when the page scrolls, the window moves by whole
 * texels and the content is read with that offset, so pigment stays on its motif and is never blurred by resampling.
 */
export class AttentionField {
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

  private drift = new PigmentDrift()
  private patches = uniformArray(this.drift.patches, 'vec4')
  private flow = uniform(new Vector2())

  /** Tunable while running, see debug.ts. */
  readonly settings = {
    threshold: uniform(wallConfig.pigment.threshold),
    emerge: uniform(wallConfig.pigment.emerge),
    fade: uniform(wallConfig.pigment.fade),
    fadeSlow: uniform(wallConfig.pigment.fadeSlow),
    softness: uniform(wallConfig.pigment.softness),
    organic: uniform(wallConfig.pigment.organic),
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
    material.name = 'attention'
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

      // What this spot remembered one frame ago. New wall enters untouched.
      const before = uv.add(this.shift).toVar()
      const known = step(0, before.x).mul(step(before.x, 1)).mul(step(0, before.y)).mul(step(before.y, 1))
      const old = sampleAt(this.previous, before).mul(known).toVar()

      // Distance to the line the hand has drawn since the last frame.
      const line = this.strokeB.sub(this.strokeA)
      const along = clamp(wall.sub(this.strokeA).dot(line).div(max(line.dot(line), 1e-5)), 0, 1)
      const distance = length(wall.sub(this.strokeA).sub(line.mul(along))).div(this.strokeRadius)

      // The edge wanders with a noise that belongs to the wall: there is no circle.
      const { organicScale } = wallConfig.pigment
      const grain = sampleAt(texture(noise), wall.div(organicScale * 4)).r
        .add(sampleAt(texture(noise), wall.div(organicScale)).r.mul(0.45)).div(1.45).sub(0.5)
      const near = smoothstep(float(1), float(1).sub(s.softness), distance.add(grain.mul(2).mul(s.organic))).mul(this.strokeStrength).toVar()

      // Colour that wanders by itself, see drift.ts. The noise moves under it, so its outline flows.
      const flowing = sampleAt(texture(noise), wall.add(this.flow).div(organicScale * 4)).r
        .add(sampleAt(texture(noise), wall.sub(this.flow).div(organicScale)).r.mul(0.45)).div(1.45).sub(0.5).mul(2).mul(s.organic).toVar()
      let drifting: FloatNode = float(0)
      for (let i = 0; i < wallConfig.drift.patches; i++) {
        const patch = this.patches.element(int(i))
        drifting = max(drifting, smoothstep(float(1), float(1).sub(s.softness), length(wall.sub(patch.xy)).div(patch.z).add(flowing)).mul(patch.w))
      }

      // Attention fills in twice the threshold, and pigment starts at half. Far from the hand it leaks away as fast as it
      // comes in, so the longer one stays, the further it spreads.
      const attention = clamp(old.r.mul(exp(this.delta.mul(-3.4).mul(near.oneMinus()))).add(near.mul(this.delta).div(max(s.threshold.mul(2), 0.01))), 0, 1).toVar()
      const wanted = smoothstep(0.5, 1, attention).mul(smoothstep(0.04, 0.62, near).mul(0.75).add(0.25)).toVar()

      const fast = mix(old.g, wanted, approach(select(wanted.greaterThan(old.g), s.emerge, s.fade)))
      const slow = mix(old.b, wanted, approach(select(wanted.greaterThan(old.b), s.emerge, s.fadeSlow)))
      return vec4(attention, fast, slow, drifting)
    })()
  }

  resize(viewport: Viewport) {
    const { margin, resolution } = wallConfig.pigment
    const width = viewport.wallWidth * (1 + 2 * margin)
    const height = viewport.wallHeight * (1 + 2 * margin)
    this.cell = Math.max(width, height) / resolution[this.quality]
    this.columns = Math.ceil(width / this.cell) + 1
    this.rows = Math.ceil(height / this.cell) + 1
    this.read.setSize(this.columns, this.rows)
    this.write.setSize(this.columns, this.rows)
    this.fresh = true
  }

  /** Moves the colour that wanders by itself. `y`: height of the wall in the middle of the view. */
  wander(delta: number, y: number, viewport: Viewport) {
    this.drift.update(delta, y, viewport)
    const { flow } = wallConfig.drift
    this.flow.value.x += flow * delta
    this.flow.value.y += flow * 0.6 * delta
  }

  /** Draws the next state. (x, y): the point of the wall in the middle of the view. */
  update(renderer: WebGPURenderer, delta: number, x: number, y: number, stroke: Stroke) {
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

    this.previous.value = this.read.texture
    const target = renderer.getRenderTarget()
    renderer.setRenderTarget(this.write)
    this.quad.render(renderer)
    renderer.setRenderTarget(target)
    ;[this.read, this.write] = [this.write, this.read]
    this.node.value = this.read.texture
  }

  /** The state at a point of the wall. */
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
