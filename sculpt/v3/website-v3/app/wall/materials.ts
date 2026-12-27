import { Color, FrontSide, LinearSRGBColorSpace, MeshBasicNodeMaterial } from 'three/webgpu'
import type { DataTexture, Texture } from 'three/webgpu'
import { cameraPosition, dot, float, fract, max, mix, normalize, positionGeometry, positionWorld, pow, sRGBTransferOETF, screenCoordinate, sin, smoothstep, texture, uniform, uv, varying, vec2, vec3 } from 'three/tsl'
import { memoryRegions, wallConfig } from './wall.config'
import { createDeformation, reliefHeight } from './deformation'
import { bakedLight, lightingUniforms } from './lighting'
import { pigment, regionById, regionFromMask } from './memory'
import type { Region } from './memory'
import type { InteractionTrail } from './trail'
import type { FloatNode, Vec3Node } from './tsl'

export type Surface = 'plaster' | 'accents' | 'glass' | 'tennis'

export interface AtlasTextures { a: Texture, b: Texture }

export const surfaceUniforms = {
  plaster: uniform(new Color(wallConfig.plaster)),
  shadowTint: uniform(new Color(wallConfig.lighting.shadowTint)),
  mottling: uniform(wallConfig.lighting.mottling),
  gloss: uniform(wallConfig.lighting.gloss),
  /** Development only, see debug.ts. */
  view: uniform(0),
}

/** Direction towards the baked sun: from the upper left, in front of the wall. */
const SUN = [-1, 0.7, 1] as const

interface Options {
  surface: Surface
  light: AtlasTextures
  /** Whether the edges of this sculpture run out into the wall, see bakedLight. */
  thin: boolean
  trail: InteractionTrail
  noise: DataTexture
  tennisMask: Texture
}

export function createWallMaterial({ surface, light, thin, trail, noise, tennisMask }: Options) {
  const material = new MeshBasicNodeMaterial({ side: FrontSide })
  material.name = `wall ${surface}`
  // Colours come from the tables in memory.ts, not from the vertex colours in the file.
  material.vertexColors = false

  const shape = createDeformation(trail)
  material.positionNode = shape.position

  const memory = trail.sample(shape.wall).toVar()
  const h = reliefHeight(memory.r, shape.wall).toVar()
  // The sweeps around the tennis balls are the shallowest forms on the wall and need the widest rim.
  const rim = thin ? smoothstep(0.006, surface === 'tennis' ? 0.16 : 0.05, varying(positionGeometry.z)).oneMinus() : float(0)
  const baked = bakedLight(light.a, light.b, h, rim).toVar()

  // Bare plaster: one colour, with two sizes of very faint clouds so that it never looks printed.
  const clouds = texture(noise, shape.wall.div(46)).b.sub(0.5).mul(1.4).add(texture(noise, shape.wall.div(17)).a.sub(0.5).mul(0.8))
  const plaster = surfaceUniforms.plaster.mul(clouds.mul(surfaceUniforms.mottling).add(1))

  // Small coloured pieces and the balls are asked as a whole, the glass point by point.
  const place = surface === 'accents' ? shape.piece() : surface === 'tennis' ? shape.ball().toVar() : shape.wall
  const remembered = place === shape.wall ? memory : trail.sample(place).toVar()

  /** Lays one region's pigment over a colour, and collects the highlight that comes with it. */
  let gloss: FloatNode = float(0)
  const paint = (under: Vec3Node, region: Region, mask: FloatNode | number = 1) => {
    const amount = pigment(region, remembered, place, noise).mul(mask).toVar()
    const smoothness = region.settings.w.oneMinus()
    const toEye = normalize(cameraPosition.sub(positionWorld))
    const half = normalize(toEye.add(normalize(vec3(...SUN))))
    const shine = pow(max(dot(normalize(shape.normal), half), 0), mix(float(6), float(90), smoothness.mul(smoothness)))
    gloss = gloss.add(shine.mul(smoothness.mul(smoothness)).mul(amount))
    return mix(under, region.color, amount)
  }

  let base: Vec3Node = plaster
  if (surface === 'accents') base = paint(plaster, regionFromMask())
  if (surface === 'glass') base = paint(plaster, regionById(memoryRegions.glass.id))
  if (surface === 'tennis') {
    const mask = texture(tennisMask, uv(1)).rg.toVar()
    base = paint(paint(plaster, regionById(memoryRegions.felt.id), mask.r), regionById(memoryRegions.seam.id), mask.g)
  }

  // Pigment and plaster receive the same baked light. Shadows are a touch cooler than the wall.
  const tint = mix(surfaceUniforms.shadowTint, vec3(1), baked.clamp(0, 1))
  let color: Vec3Node = base.mul(baked).mul(tint).add(gloss.mul(surfaceUniforms.gloss).mul(baked)).clamp(0, 1)

  if (import.meta.dev) {
    const view = surfaceUniforms.view
    const show = (index: number, value: Vec3Node) => { color = mix(color, value, view.equal(index).toFloat()) }
    show(1, vec3(memory.r))
    show(2, vec3(memory.g, memory.b, 0))
    show(3, memory.rgb)
    show(4, vec3(baked.mul(0.55)))
    show(5, surface === 'accents' ? regionFromMask().color : surface === 'glass' ? vec3(0.3, 0.3, 0.6) : surface === 'tennis' ? vec3(texture(tennisMask, uv(1)).rg, 0) : vec3(0.02))
    for (let i = 0; i < 6; i++) show(6 + i, vec3(bakedLight(light.a, light.b, float(i / 5)).mul(0.55)))
  }

  // The renderer writes our values untouched (see renderer.ts), so the step to sRGB happens here,
  // with a trace of noise against banding in the long, soft gradients.
  const dither = fract(sin(dot(screenCoordinate.xy, vec2(12.9898, 78.233))).mul(43758.5453)).sub(0.5).div(255)
  material.colorNode = sRGBTransferOETF(color).add(dither)
  return material
}

/** The plaster colour as raw sRGB values, for the clear colour behind the wall. */
export function clearColor() {
  const c = new Color(wallConfig.plaster).convertLinearToSRGB()
  return new Color().setRGB(c.r, c.g, c.b, LinearSRGBColorSpace)
}

export { lightingUniforms }
