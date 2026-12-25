import { Color, FrontSide, LinearSRGBColorSpace, MeshBasicNodeMaterial } from 'three/webgpu'
import type { DataTexture, Texture } from 'three/webgpu'
import { cameraPosition, dot, float, fract, max, mix, normalGeometry, normalize, positionGeometry, positionWorld, pow, sRGBTransferEOTF, sRGBTransferOETF, screenCoordinate, sin, smoothstep, texture, uniform, uv, varying, vec2, vec3 } from 'three/tsl'
import { memoryRegions, wallConfig } from './wall.config'
import { createDeformation, reliefHeight } from './deformation'
import { bakedLight, lightingUniforms } from './lighting'
import { pigment, regionById, regionFromMask } from './memory'
import type { Region } from './memory'
import type { SkinTextures } from './assets'
import { plasterSkin, skinUniforms } from './skin'
import type { InteractionTrail } from './trail'
import type { FloatNode, Vec3Node } from './tsl'

export type Surface = 'plaster' | 'accents' | 'glass' | 'tennis' | 'night'

export interface AtlasTextures { a: Texture, b: Texture }

export const surfaceUniforms = {
  plaster: uniform(new Color(wallConfig.plaster)),
  shadowTint: uniform(new Color(wallConfig.lighting.shadowTint)),
  mottling: uniform(wallConfig.lighting.mottling),
  gloss: uniform(wallConfig.lighting.gloss),
  glassEdge: uniform(wallConfig.lighting.glassEdge),
  glassClarity: uniform(wallConfig.lighting.glassClarity),
  /** Development only, see debug.ts. */
  view: uniform(0),
}

/** The part of the wall the painted night covers, see footer2.py and layout3.py: 39.6 × 10 at a scale of 30 / 39.6. */
const NIGHT = { top: -130 + 5 * 30 / 39.6, bottom: -130 - 5 * 30 / 39.6, halfWidth: 15 } as const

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
  skin: SkinTextures
  night: Texture
}

export function createWallMaterial({ surface, light, thin, trail, noise, tennisMask, skin, night }: Options) {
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
  const sunlit = bakedLight(light.a, light.b, h, rim)
  // The bake has a dark hairline along the upper edge of the night, where its panel meets the wall. The
  // surface is flat there, so the light of a flat wall takes over for the last few pixels.
  const baked = (surface === 'night' ? mix(sunlit, float(1), smoothstep(NIGHT.top - 0.14, NIGHT.top - 0.04, shape.wall.y)) : sunlit).toVar()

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
  /** Share of the light that goes through the surface, so that its own shading fades. Only glass. */
  let clear: FloatNode = float(0)
  if (surface === 'glass') {
    const region = regionById(memoryRegions.glass.id)
    const amount = pigment(region, remembered, place, noise).toVar()
    // Second uv set: height on the glass from 0 to 1, and 1 on its outer side, 0 inside.
    const spot = uv(1)
    const outer = spot.y
    // Clear glass shows itself where one looks along it: at the contours, the rim and the heavy base.
    // The glasses are sculpted at 46 % of their depth. Undone here, or their sides would seem to face the viewer.
    const facing = normalize(varying(normalGeometry).mul(vec3(1, 1, 0.46))).toVar()
    const along = smoothstep(0.25, 0.95, facing.z.abs().oneMinus())
    // Two soft upright reflections, a window on the left and its faint echo on the right.
    const streak = (at: number, width: number) => smoothstep(width, 0, facing.x.sub(at).abs())
    const shine = streak(-0.5, 0.16).mul(0.2).add(streak(0.62, 0.1).mul(0.09)).mul(outer).mul(smoothstep(0.14, 0.2, spot.x))
    const floor = smoothstep(0.018, 0, spot.x.sub(0.132).abs()).mul(outer)
    const base_ = smoothstep(0.132, 0.10, spot.x).mul(outer).mul(0.3)
    const lip = smoothstep(0.975, 0.995, spot.x)
    const dark = max(along.mul(outer.mul(0.5).add(0.5)), max(floor.mul(0.7), base_)).mul(lip.oneMinus()).mul(surfaceUniforms.glassEdge)
    const glass = region.color.mul(dark.oneMinus()).add(lip.mul(0.22)).add(shine)
    base = mix(paint(plaster, region), glass, amount)
    clear = amount.mul(surfaceUniforms.glassClarity)
  }
  if (surface === 'tennis') {
    const mask = texture(tennisMask, uv(1)).rg.toVar()
    base = paint(paint(plaster, regionById(memoryRegions.felt.id), mask.r), regionById(memoryRegions.seam.id), mask.g)
  }

  if (surface === 'night') {
    // Every sculpted stroke has its own paint, photographed from the front like everything else.
    const { bottom, top, halfWidth } = NIGHT
    const paint_ = texture(night, vec2(shape.wall.x.add(halfWidth).div(halfWidth * 2), float(top).sub(shape.wall.y).div(top - bottom))).toVar()
    const amount = pigment(regionById(memoryRegions.night.id), remembered, place, noise).mul(paint_.a)
    base = mix(plaster, sRGBTransferEOTF(paint_.rgb), amount)
  }

  // Pigment and plaster receive the same baked light. Shadows are a touch cooler than the wall.
  const worked = plasterSkin(skin, shape.wall, h, baked, varying(positionGeometry.z), surface, noise)
  const lit = mix(baked.mul(worked), float(1), clear).toVar()
  const tint = mix(surfaceUniforms.shadowTint, vec3(1), lit.clamp(0, 1))
  let color: Vec3Node = base.mul(lit).mul(tint).add(gloss.mul(surfaceUniforms.gloss).mul(lit)).clamp(0, 1)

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

export { lightingUniforms, skinUniforms }
