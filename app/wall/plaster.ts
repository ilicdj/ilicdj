import { Color } from 'three/webgpu'
import type { DataTexture, Texture } from 'three/webgpu'
import { abs, dot, float, max, mix, normalGeometry, normalize, positionGeometry, smoothstep, texture, uniform, uv, varying, vec2, vec3 } from 'three/tsl'
import { lightUniforms } from './day'
import { wallConfig } from './wall.config'
import type { Surface } from './materials'
import type { FloatNode, Vec2Node, Vec3Node } from './tsl'

const { plaster, frame } = wallConfig

export const plasterUniforms = {
  color: uniform(new Color(plaster.color)),
  form: uniform(plaster.form),
  /** Everything below at once. */
  detail: uniform(1),
  trowel: uniform(plaster.trowel),
  grain: uniform(plaster.grain),
  coarse: uniform(plaster.coarse),
  scale: uniform(plaster.scale),
  roughness: uniform(plaster.roughness),
  tone: uniform(plaster.tone),
  occlusion: uniform(plaster.occlusion),
}

export interface PlasterTextures {
  /** Normal and occlusion of the sculpture: upper wall, lower wall, night. */
  forms: Texture[]
  trowel: Texture
  grain: Texture
  accents: Texture
}

/** What the light meets at one point. */
export interface PlasterSurface {
  normal: Vec3Node
  /** Even light of the room that gets here, 1 = a bare flat wall. */
  sky: FloatNode
  /** −1 in hollows, pores and grooves … 1 on crests. */
  relief: FloatNode
  /** Slow clouds, 0…1. */
  clouds: FloatNode
}

/** The normals are stored as signed square roots, see craft.py. */
const unpack = (c: Vec2Node) => { const s = c.mul(2).sub(1); return s.mul(abs(s)) }

/** Reads one of the front views of the wall. `piece`: which of them this mesh lies on, or both at the seam. */
function formAt(forms: Texture[], piece: number[], wall: Vec2Node) {
  const read = (i: number) => {
    const { top, height } = frame.forms[i]!
    return texture(forms[i]!, vec2(wall.x.add(frame.width / 2).div(frame.width), wall.y.negate().sub(top).div(height)))
  }
  if (piece.length === 1) return read(piece[0]!)
  return mix(read(piece[0]!), read(piece[1]!), wall.y.lessThan(-frame.forms[piece[1]!]!.top).toFloat())
}

/** How much of the wall's own surface lies on each kind of thing: trowel, fine grain, coarse grain. */
const COVER: Record<Surface, [number, number, number]> = {
  plaster: [plaster.trowelOnMotifs, plaster.grainOnMotifs, 0.5],
  accents: [0, 0.4, 0.15],
  glass: [0, 0.05, 0.05],
  tennis: [0.1, 1.25, 0.3],
  // STARRY NIGHT, off for now
  // night: [0, 0.45, 0.35],
}

/**
 * The plaster at four scales. Broad swellings and the sculpture itself come from front views of the original clay; trowel
 * marks from a picture of the whole wall; sand and pores from a tile that is read twice, at sizes and angles that never
 * line up. All of them are slopes, not painted shadows: they show only as far as the light finds them.
 *
 * `under` is 1 where something else stands in front of this point when seen from the front. The front views show that
 * other thing there, so the mesh has to do.
 *
 * Everything is read at the place on the wall. The maps shrink with their mip levels, so on small screens the finest
 * marks melt away instead of flickering.
 */
export function plasterSurface(textures: PlasterTextures, surface: Surface, forms: number[], wall: Vec2Node, under: FloatNode, noise: DataTexture): PlasterSurface {
  const u = plasterUniforms
  const [trowelOn, grainOn, coarseOn] = COVER[surface]
  const mesh = normalize(varying(normalGeometry)).toVar()
  const height = varying(positionGeometry.z)

  let shape: Vec3Node = mesh
  let sky: FloatNode
  if (surface === 'accents' || surface === 'glass') {
    // Coloured pieces stand in front of the plaster, so the front views do not show them. They are finely modelled themselves.
    const { width, height: rows, perUnit } = frame.accentsPixels
    const [still, friend] = frame.accents
    const at = (r: { x: number, y: number, row: number }) => vec2(wall.x.sub(r.x).mul(perUnit).div(width), wall.y.negate().sub(r.y).mul(perUnit).add(r.row).div(rows))
    sky = texture(textures.accents, mix(at(friend), at(still), wall.y.lessThan(-60).toFloat())).r
  }
  else {
    const map = formAt(textures.forms, forms, wall).toVar()
    const tilt = unpack(map.xy).mul(u.form)
    const front = normalize(vec3(tilt, max(float(1).sub(dot(tilt, tilt)), 0.02).sqrt()))
    // Steep flanks are hidden from the front. There the mesh knows better.
    shape = mix(mesh, front, smoothstep(0.12, 0.42, mesh.z).mul(under.oneMinus()))
    sky = mix(map.z, 0.72, under)
  }

  // The higher a form stands, the more it is a surface of its own.
  const standing = surface === 'plaster' ? smoothstep(0.07, 0.4, height) : float(1)
  const share = (on: number) => mix(1, on, standing)

  const clouds = texture(noise, wall.div(29)).toVar()
  const wide = texture(noise, wall.div(83).add(vec2(0.31, 0.17))).toVar()
  // Some stretches were worked over again and again, others left rough.
  const rough = smoothstep(0.25, 0.8, clouds.b.mul(0.65).add(wide.a.mul(0.35))).mul(0.85).add(0.4).toVar()

  const tile = wall.mul(vec2(1, -1)).div(u.scale.mul(frame.grainSize))
  const fine = texture(textures.grain, tile.add(clouds.xy.mul(0.004))).toVar()
  // The second reading is turned by a quarter, its slopes are turned back.
  const second = texture(textures.grain, vec2(wall.y, wall.x).negate().div(u.scale.mul(frame.grainSize * 2.63)).add(vec2(0.37, 0.61))).toVar()
  const fineTilt = unpack(fine.xy)
  const coarse = unpack(second.xy)
  const coarseTilt = vec2(coarse.y, coarse.x.negate())

  let tilt: Vec2Node = fineTilt.mul(u.grain).mul(rough).mul(share(grainOn)).add(coarseTilt.mul(u.coarse).mul(rough.oneMinus().mul(0.5).add(0.75)).mul(share(coarseOn)))
  let hollow: FloatNode = fine.z.sub(0.5).mul(1.1).add(second.z.sub(0.5).mul(0.8))
  if (surface === 'plaster') {
    const marks = texture(textures.trowel, vec2(wall.x.add(frame.width / 2).div(frame.width), wall.y.negate().div(frame.trowelHeight))).toVar()
    // STARRY NIGHT, off for now
    // // The trowel stops before the painted night begins.
    // const stop = smoothstep(-frame.night.top, 2.2 - frame.night.top, wall.y)
    const amount = share(trowelOn).toVar() // .mul(stop)
    tilt = tilt.add(unpack(marks.xy).mul(u.trowel).mul(amount))
    hollow = hollow.add(marks.z.sub(0.5).mul(1.6).mul(amount))
  }
  return {
    normal: normalize(vec3(shape.xy.add(tilt.mul(u.detail).mul(lightUniforms.marks).mul(shape.z.max(0))), shape.z)).toVar(),
    sky: sky.toVar(),
    relief: hollow.clamp(-1, 1).toVar(),
    clouds: clouds.b.mul(0.6).add(wide.r.mul(0.4)).toVar(),
  }
}

/** Colour of the bare plaster: lime is never one white. Hollows keep a little dust, crests are worn pale. */
export function plasterColor(s: PlasterSurface) {
  const u = plasterUniforms
  const tone = s.clouds.sub(0.5).mul(0.9).add(s.relief.mul(0.55)).mul(u.tone)
  return u.color.mul(vec3(tone.mul(0.92).add(1), tone.add(1), tone.mul(1.14).add(1)))
}

/** Second uv set, for surfaces that have one. */
export const maskUv = () => uv(1)
