import { FloatType, LinearSRGBColorSpace, Mesh, NearestFilter, NodeMaterial, OrthographicCamera, RenderTarget, Scene, Vector3 } from 'three/webgpu'
import type { WebGPURenderer } from 'three/webgpu'
import { Fn, Loop, atan, cos, float, floor, fract, length, mix, normalize, positionWorld, sin, texture, uniform, vec2, vec3, vec4 } from 'three/tsl'
import { lightUniforms } from './day'
import type { WallEngine } from './engine'
import { sunVisibility } from './shadows'
import { sampleAt } from './tsl'
import type { FloatNode, Vec2Node, Vec3Node } from './tsl'

/**
 * Development only: other ways to find the shadows, side by side with the one that is used.
 * They write into the same field and run through the same material, so only the shadows differ.
 */
export function registerComparisons(engine: WallEngine) {
  const { shadows, heights } = engine
  const sun = normalize(lightUniforms.direction)

  shadows.add('none', () => vec2(1, 1))

  // Option B: light baked for eight directions, 45 degrees apart, and faded from one to the next.
  // Working them out here instead of baking them gives the very picture such textures would give.
  shadows.add('eight directions', (wall) => {
    const step = Math.PI / 4
    const turn = atan(sun.y, sun.x).div(step)
    const flat = length(sun.xy)
    const towards = (k: FloatNode) => vec3(cos(k.mul(step)).mul(flat), sin(k.mul(step)).mul(flat), sun.z) as Vec3Node
    return mix(sunVisibility(heights, wall, towards(floor(turn)), shadows.steps), sunVisibility(heights, wall, towards(floor(turn).add(1)), shadows.steps), fract(turn)) as Vec2Node
  })

  // Option A: the usual shadow map of a directional light, with soft edges from sixteen samples.
  const map = new SunMap(engine)
  shadows.add('shadow map', wall => map.visibility(wall))
  const update = shadows.update.bind(shadows)
  shadows.update = (renderer, x, y) => {
    if (shadows.method === 'shadow map') map.draw(renderer, x, y)
    return update(renderer, x, y)
  }
}

class SunMap {
  private target = new RenderTarget(2048, 2048, { type: FloatType, magFilter: NearestFilter, minFilter: NearestFilter })
  private camera = new OrthographicCamera(-1, 1, 1, -1, 0.1, 80)
  private scene = new Scene()
  private right = uniform(new Vector3())
  private up = uniform(new Vector3())
  private eye = uniform(new Vector3())
  private size = uniform(20)
  private back = new Vector3()

  constructor(private engine: WallEngine) {
    const material = new NodeMaterial()
    this.target.texture.colorSpace = LinearSRGBColorSpace
    material.fragmentNode = vec4(positionWorld.sub(this.eye).dot(lightUniforms.direction).negate(), 0, 0, 1)
    for (const mesh of engine.scene.children[0]!.children as Mesh[]) {
      const copy = new Mesh(mesh.geometry, material)
      copy.position.copy(mesh.position)
      this.scene.add(copy)
    }
  }

  draw(renderer: WebGPURenderer, x: number, y: number) {
    const { wallWidth, wallHeight } = this.engine.viewport
    const d = lightUniforms.direction.value
    const half = Math.hypot(wallWidth, wallHeight) / 2 + 3
    this.size.value = half
    this.camera.left = this.camera.bottom = -half
    this.camera.right = this.camera.top = half
    this.camera.position.set(x + d.x * 40, y + d.y * 40, d.z * 40)
    this.camera.lookAt(x, y, 0)
    this.camera.updateProjectionMatrix()
    this.camera.updateMatrixWorld()
    this.camera.matrixWorld.extractBasis(this.right.value, this.up.value, this.back)
    this.eye.value.copy(this.camera.position)
    const before = renderer.getRenderTarget()
    renderer.setRenderTarget(this.target)
    renderer.render(this.scene, this.camera)
    renderer.setRenderTarget(before)
  }

  visibility(wall: Vec2Node) {
    return Fn(() => {
      const h = this.engine.heights.at(wall)
      const p = vec3(wall, h.x.max(h.y)).sub(this.eye).toVar()
      const at = vec2(p.dot(this.right), p.dot(this.up).negate()).div(this.size).mul(0.5).add(0.5).toVar()
      const depth = p.dot(lightUniforms.direction).negate().sub(0.05)
      const open = float(0).toVar()
      Loop(16, ({ i }: { i: FloatNode }) => {
        const a = float(i).mul(2.39996)
        const r = float(i).add(0.5).div(16).sqrt().mul(lightUniforms.softness).mul(0.06)
        open.addAssign(sampleAt(texture(this.target.texture), at.add(vec2(cos(a), sin(a)).mul(r))).x.greaterThan(depth).toFloat())
      })
      return vec2(open.div(16), 1)
    })() as Vec2Node
  }
}
