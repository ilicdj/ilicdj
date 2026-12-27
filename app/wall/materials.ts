import { Color, FrontSide, LinearSRGBColorSpace, MeshBasicNodeMaterial } from 'three/webgpu'
import type { DataTexture, Texture } from 'three/webgpu'
import { cameraPosition, dot, float, max, mix, modelWorldMatrix, normalGeometry, normalize, positionGeometry, positionWorld, pow, sRGBTransferEOTF, smoothstep, texture, uniform, uv, varying, vec2, vec3, vec4 } from 'three/tsl'
import type { AttentionField } from './attention'
import { lightUniforms, nightUniforms } from './day'
import type { HeightField } from './height'
import { besideLamp, lampSpill } from './lamp'
import { cutInto, engrave, finish, inked } from './lettering'
import type { Face, FontFaceTexture } from './lettering'
// STARRY NIGHT, off for now
// import { nightSurface, starSpill } from './night'
// import type { NightTextures } from './night'
import { ballCentre, coverage, pieceCentre, recall, regionById, regionFromMask, stain } from './pigment'
import type { Region } from './pigment'
import { plasterColor, plasterSurface, plasterUniforms } from './plaster'
import type { PlasterTextures } from './plaster'
import { sunShare } from './shadows'
import type { ShadowField } from './shadows'
import { pigmentRegions, wallConfig } from './wall.config'
import { debugViews } from './wall.types'
import type { DebugView } from './wall.types'
import { shoulder, shoulderOfHue, toScreen } from './tsl'
import type { FloatNode, Vec3Node } from './tsl'

export type Surface = 'plaster' | 'accents' | 'glass' | 'tennis' // STARRY NIGHT, off for now: | 'night'

export const surfaceUniforms = {
  /** Development only, see debug.ts. */
  view: uniform(0),
  /** 1 = lit by the bare mesh, without any map. */
  bare: uniform(0),
}

interface Options {
  surface: Surface
  /** Which front views of the sculpture this mesh lies on. */
  forms: number[]
  // STARRY NIGHT, off for now
  // /** Whether light from the painted night reaches it. */
  // nearStars: boolean
  /** Whether light from the lamp reaches it. Only bare wall and the words on it: guitar and tennis balls keep their own light. */
  nearLamp?: boolean
  plaster: PlasterTextures
  /** Colours of logos and plants, seen from the front. Alpha = how much pigment is there. */
  wash: Texture
  // STARRY NIGHT, off for now
  // night: NightTextures
  tennisMask: Texture
  attention: AttentionField
  shadows: ShadowField
  heights: HeightField
  noise: DataTexture
  /** Set for words on the wall: the same plaster under the same light, with letters cut into it. */
  letters?: { face: Face, font: FontFaceTexture }
}

/**
 * Sunlight on a surface, where 1 is what the bare flat wall receives.
 *
 * Under a raking sun a slope that faces it gets three or four times the light of the flat wall. Plaster scatters part of
 * that inside itself, and an eye adapts to it; `restraint` holds the brightest slopes back without touching the rest.
 */
function sunlight(normal: Vec3Node, sun: Vec3Node) {
  const { wrap, reference, restraint } = lightUniforms
  const facing = dot(normal, sun)
  const soft = facing.mul(facing).add(wrap.mul(wrap)).sqrt().add(facing).mul(0.5)
  const gain = soft.div(reference).toVar()
  return gain.div(max(gain.sub(1), 0).mul(restraint).add(1))
}

/** Even light of the room: more of it from the side of the window, a little from the floor. */
function roomLight(normal: Vec3Node, sky: FloatNode, sun: Vec3Node) {
  const { side, bounce } = lightUniforms
  const window = normalize(vec3(sun.xy, 0.9))
  const open = pow(sky.max(0.02), plasterUniforms.occlusion)
  const lean = dot(normal, window).sub(window.z).mul(side).add(1)
  return lightUniforms.sky.mul(open).mul(lean).add(lightUniforms.sun.mul(open).mul(bounce).mul(normal.y.negate().mul(0.8).add(1)))
}

export function createWallMaterial(o: Options) {
  const { surface } = o
  const material = new MeshBasicNodeMaterial({ side: FrontSide })
  material.name = `fresco ${surface}`
  // Colours come from our own tables, not from the vertex colours in the file. The geometry is drawn exactly as sculpted.
  material.vertexColors = false

  const wall = varying(modelWorldMatrix.mul(vec4(positionGeometry, 1)).xy).toVar()
  const sun = normalize(lightUniforms.direction).toVar()
  const mesh = normalize(varying(normalGeometry)).toVar()
  // The eye looks a little behind raised forms, where the front views and the shadow field show the form itself.
  const over = surface === 'accents' || surface === 'glass' || o.letters ? float(0) : o.heights.cover(wall, positionWorld.z)
  const under = (o.nearLamp && !o.letters ? over.mul(besideLamp(wall)) : over).toVar()
  const s = plasterSurface(o.plaster, surface, o.forms, wall, under, o.noise)
  if (import.meta.dev) s.normal = mix(s.normal, mesh, surfaceUniforms.bare).toVar()

  const cut = o.letters && engrave(o.letters.face, o.letters.font)
  if (cut) cutInto(s, cut)

  // Colour
  const field = o.attention.sample(wall).toVar()
  const bare = plasterColor(s).toVar()
  let base: Vec3Node = bare
  // Worn crests are a little smoother than dusty hollows.
  let roughness: FloatNode = plasterUniforms.roughness.sub(s.relief.mul(0.07)).clamp(0.2, 1)
  let covered: FloatNode = float(0)
  /** Light that belongs to the painting itself: falling on it, and given off by it. */
  let own: Vec3Node = vec3(0)
  const glow: Vec3Node = vec3(0) // STARRY NIGHT, off for now: let
  /** Share of the light that goes through the surface, so that its own shading fades. Only glass. */
  let clear: FloatNode = float(0)

  const lay = (region: Region, memory: FloatNode, colour: Vec3Node = region.color, density: FloatNode | number = 1) => {
    const amount = coverage(memory, region, s, density).toVar()
    base = stain(base, colour, amount, s)
    roughness = mix(roughness, region.settings.z, amount)
    covered = max(covered, amount)
    return amount
  }

  if (cut) base = inked(bare, s, cut)
  else if (surface === 'plaster') {
    const { width, height } = wallConfig.frame
    const wash = texture(o.wash, vec2(wall.x.add(width / 2).div(width), wall.y.negate().div(height))).toVar()
    const { aged } = wallConfig.pigment
    const fresh = sRGBTransferEOTF(wash.rgb).toVar()
    const old = mix(vec3(dot(fresh, vec3(0.2126, 0.7152, 0.0722))), fresh, aged.saturation).mul(aged.brightness)
    // Pigment was laid on the forms, not on the wall behind them.
    const region = regionById(pigmentRegions.wash.id)
    lay(region, recall(field, region), old, wash.a.mul(under.oneMinus()))
  }
  // STARRY NIGHT, off for now
  // // Only the foot of the wall is near enough to the stars.
  // if (surface === 'plaster' && o.nearStars) own = starSpill(wall, s.normal).mul(s.sky)
  const lamp = o.nearLamp && lampSpill(wall, s.normal, s.relief)
  if (lamp) own = own.add(lamp.light)
  if (surface === 'accents') {
    const region = regionFromMask()
    lay(region, recall(o.attention.sample(pieceCentre()), region))
  }
  if (surface === 'tennis') {
    const mask = texture(o.tennisMask, uv(1)).rg.toVar()
    const ball = o.attention.sample(ballCentre(wall)).toVar()
    // Mostly the ball as a whole, a little the place itself.
    const near = mix(ball, field, 0.35)
    const [felt, seam] = [regionById(pigmentRegions.felt.id), regionById(pigmentRegions.seam.id)]
    lay(felt, recall(near, felt), felt.color, mask.r)
    lay(seam, recall(near, seam), seam.color, mask.g)
  }
  if (surface === 'glass') {
    const { tone, lip: onLip, glint: onBreak } = wallConfig.glass
    const region = regionById(pigmentRegions.glass.id)
    const amount = coverage(recall(field, region), region, { ...s, relief: float(0), clouds: float(0.5) }).toVar()
    // Second uv set: height on the glass from 0 to 1, and 1 on its outer side, 0 inside. Broken edges have 1.25 added to the
    // height, see FRESH in sculpt/v15/scripts/glass15.py.
    const mask = uv(1)
    const broken = smoothstep(1.1, 1.2, mask.x).toVar()
    const spot = vec2(mask.x.sub(broken.mul(1.25)), mask.y).toVar()
    const outer = spot.y
    // Clear glass shows itself where one looks along it: at the contours, the rim and the heavy base.
    // The pieces are pressed to 40 % of their depth. Undone here, or their sides would seem to face the viewer.
    const facing = normalize(mesh.mul(vec3(1, 1, 0.4))).toVar()
    const along = smoothstep(0.25, 0.95, facing.z.abs().oneMinus())
    // The window mirrored in the glass: a soft upright streak that wanders with the sun, and its echo on the other side.
    const streak = (at: FloatNode, width: number) => smoothstep(width, 0, facing.x.sub(at).abs())
    const mirrored = sun.x.mul(0.62)
    const shine = streak(mirrored, 0.17).mul(0.24).add(streak(mirrored.negate(), 0.1).mul(0.09)).mul(outer).mul(smoothstep(0.14, 0.2, spot.x)).mul(broken.oneMinus())
    const lip = smoothstep(0.975, 0.995, spot.x)
    // The heavy foot is nine times as thick as the wall. Looking into it, light has a long way to go: deepest where it broke.
    const thick = smoothstep(0.16, 0.115, spot.x)
    const deep = thick.mul(mix(outer.mul(0.55).add(0.12), float(1), broken)).toVar()
    // A fresh break is a row of tiny mirrors. Only where it faces the sun does it light up, and the thin wall more than the foot.
    const glint = broken.mul(smoothstep(0.15, 0.8, dot(facing, sun))).mul(thick.mul(0.7).oneMinus()).toVar()
    const dark = max(along.mul(outer.mul(0.5).add(0.5)).mul(broken.oneMinus()), deep.mul(0.6)).mul(lip.oneMinus()).mul(0.62)
    // What one sees through clear glass is the plaster behind it, a shade cooler and darker.
    const glass = bare.mul(region.color.mul(1.5)).mul(dark.oneMinus()).add(vec3(lip.mul(0.2).add(shine).add(glint.mul(onBreak))))
    // At rest it is pale like the plaster. Foot, lip and breaks alone say what it is made of.
    const pale = bare.mul(mix(vec3(1), vec3(...tone), deep)).mul(shine.mul(0.35).add(lip.mul(onLip)).add(glint.mul(onBreak)).add(1))
    base = mix(pale, glass, amount)
    clear = amount.mul(0.7)
    roughness = mix(float(0.42), region.settings.z, amount)
    covered = amount
  }
  // STARRY NIGHT, off for now
  // if (surface === 'night') {
  //   const night = nightSurface(o.night, wall, s, bare, field)
  //   base = night.base
  //   own = night.light
  //   glow = night.glow
  // }

  // Light. On a steep flank the shadow is looked up beside the form, not on top of it.
  const shade = o.shadows.sample(wall.add(mesh.xy.mul(0.05))).toVar()
  let open: FloatNode = sunShare(shade)
  if (surface !== 'accents' && surface !== 'glass' && !cut) {
    // Underneath an overhang the light comes in from the side: it is as bright there as a little further towards the sun,
    // unless the form reaches that far as well.
    const outside = wall.add(normalize(sun.xy).mul(0.34)).toVar()
    const shut = o.heights.cover(outside, positionWorld.z)
    open = mix(open, sunShare(o.shadows.sample(outside)).mul(mix(1, 0.1, shut)), under)
  }
  open = open.toVar()
  // Pores and grooves too fine for the shadow field lose the sun as well.
  const sheltered = mix(1, smoothstep(0.05, 0.85, s.sky), 0.55)
  const direct = sunlight(s.normal, sun).mul(open).mul(sheltered).mul(shade.y).toVar()
  const room = roomLight(s.normal, s.sky, sun)
  const light = lightUniforms.sun.mul(direct).add(room).toVar()
  const through = lightUniforms.sun.mul(open.mul(0.55).add(0.45)).add(lightUniforms.sky)
  const received = mix(light, through, clear).add(own)

  // Lime has hardly any shine, only a breath of it where one looks along the light. Glass has more.
  const toEye = normalize(cameraPosition.sub(positionWorld))
  const half = normalize(toEye.add(sun))
  const smooth = roughness.oneMinus()
  const tight = mix(float(5), float(110), smooth.mul(smooth))
  const sheen = pow(max(dot(s.normal, half), 0), tight).mul(mix(lightUniforms.sheen, nightUniforms.gloss, smooth.mul(smooth))).mul(open)
    // Ink in a cut is dull through and through.
    .mul(cut ? cut.ink.mul(0.9).oneMinus() : 1)

  const seen = base.mul(received).add(lightUniforms.sun.mul(sheen)).add(glow).toVar()
  // Beside the lamp the eye has settled on its colour, and the day looks a shade less blue there.
  let color: Vec3Node = lamp ? mix(shoulder(seen), shoulderOfHue(seen).mul(vec3(1, 0.96, 0.76)), lamp.warmth) : shoulder(seen)

  if (cut) {
    // The words lie in the plane of the wall and belong to it: drawn after it, without a depth of their own to fight over.
    const { colour, cover } = finish(color, s, cut, o.letters!.face, wall.y)
    color = colour
    material.opacityNode = cover
    material.transparent = true
    material.depthTest = material.depthWrite = false
  }

  if (import.meta.dev && !cut) {
    // Not select(): it branches, and what is first worked out inside one branch is missing in the other.
    const show = (name: DebugView, value: Vec3Node) => { color = mix(color, value, surfaceUniforms.view.equal(debugViews.indexOf(name)).toFloat()) }
    show('raw geometry', vec3(max(dot(mesh, normalize(vec3(-0.6, 0.45, 0.65))), 0).mul(0.8).add(0.08)))
    show('surface normals', s.normal.mul(0.5).add(0.5))
    show('occlusion', vec3(s.sky.mul(s.sky)))
    show('directional shadows', vec3(open))
    show('leaves and window', vec3(shade.y.sub(0.8).mul(5)))
    show('light only', shoulder(light.mul(0.55)))
    const washed = texture(o.wash, vec2(wall.x.add(15).div(30), wall.y.negate().div(wallConfig.frame.height)))
    show('material masks', surface === 'accents' ? regionFromMask().color : surface === 'glass' ? vec3(0.3, 0.3, 0.6) : surface === 'tennis' ? vec3(texture(o.tennisMask, uv(1)).rg, 0) /* STARRY NIGHT, off for now: : surface === 'night' ? vec3(texture(o.night.strokes, vec2(wall.x.add(15).div(30), wall.y.negate().sub(wallConfig.frame.night.top).div(wallConfig.frame.night.height))).rgb) */ : mix(vec3(0.02), sRGBTransferEOTF(washed.rgb), washed.a))
    show('pigment field', field.rgb)
    show('trowel layer', vec3(texture(o.plaster.trowel, vec2(wall.x.add(15).div(30), wall.y.negate().div(wallConfig.frame.trowelHeight))).rgb))
    show('grain layer', vec3(texture(o.plaster.grain, wall.mul(vec2(1, -1)).div(wallConfig.frame.grainSize)).rgb))
    show('height field', vec3(o.heights.at(wall).xy.div(wallConfig.shadows.tallest), 0))
  }

  material.colorNode = toScreen(color)
  return material
}

/** The plaster colour as raw sRGB values, for the clear colour behind the wall. */
export function clearColor() {
  const c = new Color(wallConfig.plaster.color).convertLinearToSRGB()
  return new Color().setRGB(c.r, c.g, c.b, LinearSRGBColorSpace)
}
