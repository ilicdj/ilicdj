import { AddEquation, CustomBlending, HalfFloatType, LinearFilter, LinearMipmapLinearFilter, MaxEquation, Mesh, NoColorSpace, NodeMaterial, OneFactor, OrthographicCamera, RGFormat, RenderTarget, Scene } from 'three/webgpu'
import type { BufferGeometry, Color, WebGPURenderer } from 'three/webgpu'
import { positionWorld, smoothstep, texture, vec2, vec4 } from 'three/tsl'
import { wallConfig } from './wall.config'
import type { WallPiece } from './assets'
import type { WallQuality } from './wall.types'
import { sampleAt } from './tsl'
import type { FloatNode, Vec2Node } from './tsl'

/**
 * How far every point of the wall stands out, as one picture seen from the front.
 *
 * Taken once from the very geometry that is drawn, so it needs no download and always fits:
 *   R  plaster, wood, straw …     G  glass, which lets light through
 * Each pixel keeps the highest value drawn there (max blending), so no depth buffer is needed. The WebGL side of three.js
 * cannot blend like that. There a depth buffer finds the highest point, and glass counts as solid.
 */
export class HeightField {
  readonly perUnit: number
  readonly node
  private target: RenderTarget

  constructor(quality: WallQuality, private blends: boolean) {
    const { width, height } = wallConfig.frame
    this.perUnit = wallConfig.shadows.height[quality]
    this.target = new RenderTarget(Math.round(width * this.perUnit), Math.round(height * this.perUnit), {
      type: HalfFloatType, format: RGFormat, depthBuffer: !blends, magFilter: LinearFilter, minFilter: LinearMipmapLinearFilter, generateMipmaps: true,
    })
    this.target.texture.colorSpace = NoColorSpace
    this.node = texture(this.target.texture)
  }

  capture(renderer: WebGPURenderer, pieces: WallPiece[], clear: Color) {
    const { width, height } = wallConfig.frame
    const scene = new Scene()
    const [solid, glass] = [false, true].map((clearGlass) => {
      const m = new NodeMaterial()
      m.name = clearGlass ? 'height of glass' : 'height'
      m.fragmentNode = clearGlass && this.blends ? vec4(0, positionWorld.z, 0, 1) : vec4(positionWorld.z, 0, 0, 1)
      if (!this.blends) return m
      m.depthTest = m.depthWrite = false
      m.transparent = true
      m.blending = CustomBlending
      m.blendEquation = MaxEquation
      m.blendEquationAlpha = AddEquation
      m.blendSrc = m.blendDst = m.blendSrcAlpha = m.blendDstAlpha = OneFactor
      return m
    }) as [NodeMaterial, NodeMaterial]
    for (const piece of pieces) {
      const mesh = new Mesh(piece.geometry as BufferGeometry, piece.surface === 'glass' ? glass : solid)
      mesh.position.set(piece.x, piece.y, 0)
      mesh.frustumCulled = false
      scene.add(mesh)
    }
    const camera = new OrthographicCamera(-width / 2, width / 2, 0, -height, 1, 20)
    camera.position.z = 10
    const before = renderer.getRenderTarget()
    renderer.setClearColor(0x000000, 0)
    renderer.setRenderTarget(this.target)
    renderer.render(scene, camera)
    renderer.setRenderTarget(before)
    renderer.setClearColor(clear, 1)
    solid.dispose()
    glass.dispose()
    scene.clear()
  }

  /** Heights at a point of the wall. Higher levels are averages over a wider area. */
  at(wall: Vec2Node, level: FloatNode | number = 0) {
    const { width, height } = wallConfig.frame
    const uv = vec2(wall.x.add(width / 2).div(width), wall.y.negate().div(height))
    return typeof level === 'number' ? sampleAt(this.node, uv, level) : (this.node.sample(uv) as typeof this.node).level(level)
  }

  /**
   * How far something else stands above a point at height `z`, 0…1. Reads a smaller level, so single texels leave no steps, and
   * answers early: the front views blur the edge of a form over a pixel or two, and those must not show on the wall behind it.
   */
  cover(wall: Vec2Node, z: FloatNode) {
    return smoothstep(0.03, 0.17, this.at(wall, 1.5).x.sub(z))
  }

  dispose() {
    this.target.dispose()
  }
}
