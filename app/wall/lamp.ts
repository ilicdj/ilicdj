import { FrontSide, MeshBasicNodeMaterial } from 'three/webgpu'
import { PI, cameraPosition, cos, cross, dot, exp, length, max, mix, normalize, positionGeometry, positionWorld, pow, sin, smoothstep, uniform, uv, varying, vec2, vec3 } from 'three/tsl'
import { lampUniforms, lightUniforms } from './day'
import { plasterUniforms } from './plaster'
import { sunShare } from './shadows'
import type { ShadowField } from './shadows'
import { shoulder, toScreen } from './tsl'
import type { FloatNode, Vec2Node, Vec3Node } from './tsl'
import { wallConfig } from './wall.config'

/** The two meshes of the lamp. They never get the plaster material: see SURFACES in assets.ts and the engine. */
export type LampPart = 'lamp shade' | 'lamp mount'
export const isLamp = (surface: string): surface is LampPart => surface.startsWith('lamp ')

const { lamp } = wallConfig
/** For still.mjs, which photographs the lamp by itself. */
export const lampPlace = lamp
const radius = lamp.diameter / 2

export const lampLook = {
  /** Light from inside the glass, and what of it lands on the plaster. */
  light: uniform(lamp.light),
  spill: uniform(lamp.spill),
  /** Daylight mirrored in the glass. */
  mirror: uniform(lamp.mirror),
}

/** Orange glass, linear: seen straight, and where one looks along it through much more of it. */
const AMBER = vec3(0.66, 0.205, 0.022)
const BURNT = vec3(0.47, 0.088, 0.004)
/** The same glass with light behind it, from the thinnest and brightest place to the deepest. */
const HONEY = vec3(1, 0.385, 0.04)
const TANGERINE = vec3(0.98, 0.235, 0.01)
const EMBER = vec3(0.72, 0.09, 0.001)

/** Whether light of the lamp can reach a stretch of wall between two heights. */
export const nearLamp = (top: number, foot: number) => foot < lamp.y + lamp.reach * radius && top > lamp.y - lamp.reach * radius

/** Distance from the axis of the lamp, 1 = its rim, and the way outwards. */
function fromAxis(wall: Vec2Node) {
  const away = wall.sub(vec2(lamp.x, lamp.y)).toVar()
  const far = length(away).max(1e-4).toVar()
  return { r: far.div(radius).toVar(), out: away.div(far).toVar() }
}

/** 0 on the plaster behind the lamp, 1 from a little outside its rim. The front views show that plaster, not the lamp. */
export const besideLamp = (wall: Vec2Node) => smoothstep(1.03, 1.06, fromAxis(wall).r)

/**
 * Light of the lamp on the plaster, to be multiplied by its colour, and how much a place belongs to the lamp rather than to the day.
 *
 * The underside of the shoulder is a glowing ring a little above the wall. Every point is lit from the nearest piece of it, so
 * the light rakes outwards over scratches and ridges and dies away as light from a ring does. It is worked out from the
 * place on the wall, so neither the page nor the joins between the panels matter to it.
 */
export function lampSpill(wall: Vec2Node, normal: Vec3Node, relief: FloatNode) {
  const { r, out } = fromAxis(wall)
  // How high the ring counts for how far its light goes, and how low the light comes in: from its lowest visible edge.
  const [ring, height, low] = [0.86, 0.54, 0.26]
  const aside = r.sub(ring).toVar()
  const towards = normalize(vec3(out.mul(aside.negate()), low)).toVar()
  const flat = pow(aside.mul(aside).div(height * height).add(1), -1.5)
    // The mount stands in the light of its own shade: a darker seam stays where it meets the wall.
    .mul(smoothstep(0.84, 1.04, r).mul(0.6).add(0.4)).mul(smoothstep(lamp.reach, lamp.reach * 0.55, r)).mul(lampLook.spill).mul(lampUniforms.glow).toVar()
  const raking = max(dot(normal, towards), 0).div(towards.z).min(2.4)
  // Through the opening: light that has gone from glass to glass, strongest close to it. A little of it is there by day as well.
  const deep = r.div(0.2).min(1)
  const inside = deep.mul(deep).mul(0.62).add(0.38).mul(normal.z).mul(smoothstep(0.42, 0.3, r))
  const uneven = relief.mul(0.22).add(1)
  const daylight = lightUniforms.sun.add(lightUniforms.sky).mul(vec3(0.23, 0.074, 0.008))
  const light = vec3(1, 0.44, 0.06).mul(flat).mul(raking).mul(uneven)
    .add(inside.mul(uneven).mul(vec3(0.95, 0.29, 0.02).mul(0.62).mul(lampLook.light).mul(lampUniforms.glow).add(daylight)))
  return { light: light.toVar() as Vec3Node, warmth: flat.mul(2.1).clamp(0, 1).toVar() as FloatNode }
}

/** What the glass mirrors, seen in direction `ray`: a tall window where the sun comes from, the room, and the plaster around it. */
function room(ray: Vec3Node, sun: Vec3Node) {
  const { sun: warm, sky } = lightUniforms
  const side = normalize(sun.xy)
  const window = vec3(side.mul(0.8), 0.6).toVar()
  const across = normalize(cross(vec3(0, 0, 1), window)).toVar()
  const along = cross(window, across)
  const ahead = dot(ray, window)
  const at = vec2(dot(ray, across), dot(ray, along)).div(ahead.max(0.08)).toVar()
  const edge = (v: FloatNode, half: number, soft: number) => smoothstep(half + soft, half - soft, v.abs())
  const pane = edge(at.x, 0.4, 0.19).mul(edge(at.y, 0.29, 0.13)).mul(smoothstep(0.02, 0.07, at.x.add(0.05).abs()).mul(0.34).add(0.66)).mul(smoothstep(0.1, 0.35, ahead))
  // Around the window lies the light it throws into the room, so its outline is never cut out.
  const glare = smoothstep(0.55, 1, ahead).pow(2).mul(0.1)
  const walls = plasterUniforms.color.mul(warm.mul(0.5).add(sky)).mul(0.62)
  const dim = sky.mul(dot(ray.xy, side).mul(0.22).add(0.34))
  return mix(walls, dim, smoothstep(-0.25, 0.35, ray.z)).add(warm.mul(1.15).add(sky.mul(0.4)).mul(pane.add(glare)).mul(8).mul(lampLook.mirror))
}

/**
 * VARMBLIXT, blown orange glass around a warm light. Its own material: smooth where everything else on the wall is rough.
 *
 * Both parts are one cross-section turned round an axis, see sculpt/v13/scripts/lamp13.py. The second uv set says where on it a
 * point lies and which way that faces. So the normal is exact in every pixel, and a reflection runs over the glass without steps.
 */
export function createLampMaterial(part: LampPart, shadows: ShadowField) {
  const material = new MeshBasicNodeMaterial({ side: FrontSide })
  material.name = `fresco ${part}`
  material.vertexColors = false

  const wall = varying(positionWorld.xy).toVar()
  const out = normalize(varying(positionGeometry.xy)).toVar()
  /** 0.25 outwards, 0.5 to the viewer, 0.75 to the axis. */
  const face = uv(1).y.toVar()
  const angle = face.mul(PI.mul(2)).sub(PI.div(2))
  const normal = vec3(out.mul(cos(angle)), sin(angle)).toVar()
  const { r } = fromAxis(wall)
  const eye = normalize(cameraPosition.sub(positionWorld)).toVar()
  const facing = dot(normal, eye).clamp(0, 1).toVar()
  const sun = normalize(lightUniforms.direction).toVar()
  const { glow } = lampUniforms

  // How far a point has gone down into the opening, and how far round the shoulder towards the wall.
  const down = smoothstep(0.54, 0.76, face).toVar()
  const behind = smoothstep(0.27, 0.12, face).toVar()

  // Daylight, by the same sun and through the same leaves as the plaster beside it.
  const shade = shadows.sample(wall.sub(out.mul(0.05))).toVar()
  const open = sunShare(shade)
  const slope = dot(normal, sun)
  const gain = (wrap: number) => { const g = max(slope.add(wrap).div(1 + wrap), 0).div(lightUniforms.reference.add(wrap).div(1 + wrap)); return g.div(max(g.sub(1), 0).mul(0.55).add(1)) }
  const lean = dot(normal, normalize(vec3(sun.xy, 0.9))).mul(0.3).add(0.8)
  const recess = down.mul(0.5).oneMinus().mul(behind.mul(0.55).oneMinus())

  let color: Vec3Node
  if (part === 'lamp shade') {
    // Opal glass takes light in and hands it on inside, so its shadows are soft and never black.
    const day = lightUniforms.sun.mul(gain(0.5)).mul(open.mul(0.52).add(0.48)).mul(shade.y).add(lightUniforms.sky.mul(lean)).mul(recess)
      // What has come in on the bright side arrives here through the glass: neither the opening nor the far side turn brown.
      .add(lightUniforms.sun.add(lightUniforms.sky).mul(max(down.mul(0.42), slope.oneMinus().mul(0.23))))
    // The more glass one looks through, the deeper its colour. In the opening light has passed through it several times,
    // and what is lit from behind the glass is richer, not browner.
    const thick = pow(facing.oneMinus(), 1.7).toVar()
    const body = mix(AMBER, BURNT, max(thick, max(down.mul(0.8), slope.mul(open).mul(1.4).oneMinus().clamp(0, 1).mul(0.62))))

    // Light from inside: fullest on the broad inner shoulder, calmer over the front, rich and dark round the outside.
    const away = face.sub(0.565)
    const bell = exp(away.div(mix(0.2, 0.1, smoothstep(-0.03, 0.03, away))).pow(2).negate())
    // Blown by mouth and lit by a ring of lamps: never quite the same all the way round.
    const turn = out.x.mul(1.9).add(out.y.mul(1.1))
    const uneven = sin(turn.add(0.6)).mul(0.045).add(sin(turn.mul(1.7).sub(out.y.mul(2.3)).add(2.1)).mul(0.03)).sub(out.y.mul(0.05)).add(1)
    const full = bell.mul(0.8).add(0.2).mul(uneven).toVar()
    const tone = full.sub(thick.mul(0.3)).toVar()
    const inner = mix(mix(EMBER, TANGERINE, smoothstep(0.05, 0.55, tone)), HONEY, smoothstep(0.5, 1, tone))

    // The wall of the glass itself, seen edge on: a breath of brighter orange just inside the outline.
    const skin = exp(facing.sub(0.2).div(0.1).pow(2).negate()).mul(down.oneMinus()).mul(0.14)

    const ray = normal.mul(dot(normal, eye).mul(2)).sub(eye)
    // Held back at the very edge, where real glass mirrors everything: the outline must stay orange, not turn into a white line.
    const mirror = pow(facing.oneMinus(), 5).mul(0.42).add(0.042).toVar()
    const shut = down.mul(0.85).oneMinus().mul(behind.mul(0.7).oneMinus())
    color = body.mul(day.add(day.mul(skin).mul(vec3(1, 1.5, 1)))).mul(mirror.oneMinus()).add(inner.mul(full).mul(glow).mul(lampLook.light)).add(room(ray, sun).mul(mirror).mul(shut).mul(open.mul(0.4).add(0.6)))
  }
  else {
    // Painted metal in the same orange, hardly ever seen: a thin lip behind the glass, and the foot in its shadow.
    const day = lightUniforms.sun.mul(gain(0.1)).mul(open).add(lightUniforms.sky.mul(lean).mul(0.6))
    const lip = smoothstep(0.86, 0.895, r).toVar()
    const base = mix(vec3(0.2, 0.062, 0.006), vec3(0.56, 0.235, 0.028), lip)
    const half = pow(max(dot(normal, normalize(eye.add(sun))), 0), 40).mul(0.5).mul(open)
    color = base.mul(day.mul(lip.mul(0.55).add(0.45)).add(vec3(1, 0.4, 0.06).mul(glow).mul(lampLook.light).mul(lip.mul(0.35).add(0.2)))).add(lightUniforms.sun.mul(half).mul(lip))
  }
  material.colorNode = toScreen(shoulder(color))
  return material
}
