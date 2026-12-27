import { Vector3, Vector4 } from 'three/webgpu'
import { attribute, distance, dot, float, int, mix, modelWorldMatrix, positionGeometry, round, select, smoothstep, uniform, uniformArray, varying, vec2, vec3, vec4 } from 'three/tsl'
import { pigmentRegions, wallConfig } from './wall.config'
import type { PlasterSurface } from './plaster'
import type { PigmentRegion } from './wall.types'
import type { FloatNode, Vec2Node, Vec3Node, Vec4Node } from './tsl'

const regions = Object.values(pigmentRegions)
const table = <T>(empty: () => T, fill: (r: PigmentRegion) => T) => {
  const list = Array.from({ length: Math.max(...regions.map(r => r.id)) + 1 }, empty)
  for (const r of regions) list[r.id] = fill(r)
  return list
}

/** Two small tables on the GPU, indexed by region id. Write into `.array` to change a region while running. */
export const pigmentTables = {
  colors: uniformArray(table(() => new Vector3(), r => new Vector3(...r.color)), 'vec3'),
  settings: uniformArray(table(() => new Vector4(), r => new Vector4(r.persistence, r.density, r.roughness, r.always ? 1 : 0)), 'vec4'),
}

export const pigmentUniforms = {
  /** ≥ 0 overrides the visitor: debugging, reduced motion. */
  forced: uniform(-1),
  /** Traces that show by themselves at this hour. */
  trace: uniform(0),
  irregularity: uniform(wallConfig.pigment.irregularity),
  saturation: uniform(wallConfig.pigment.saturation),
  density: uniform(wallConfig.pigment.density),
}

export interface Region { color: Vec3Node, settings: Vec4Node }

/** Region of the vertex, from the `mask` attribute. Looked up per vertex: it is constant inside a region. */
export function regionFromMask(): Region {
  const id = int(round(attribute('uv1', 'vec2').x.mul(16)))
  return { color: varying(pigmentTables.colors.element(id)), settings: varying(pigmentTables.settings.element(id)) }
}

export function regionById(id: number): Region {
  return { color: pigmentTables.colors.element(int(id)), settings: pigmentTables.settings.element(int(id)) }
}

/** Middle of the coloured piece this vertex belongs to, see anchorPieces in assets.ts. Only on accents. */
export const pieceCentre = () => varying(modelWorldMatrix.mul(vec4(attribute('anchor', 'vec2'), 0, 1)).xy)

/** Middle of the tennis ball this point belongs to. The front ball wins where they overlap. */
export function ballCentre(wall: Vec2Node) {
  const local = varying(positionGeometry.xy)
  const [front, middle, back] = wallConfig.pigment.balls.map(b => ({ centre: vec2(b.x, b.y), radius: b.radius }))
  const inside = (b: typeof front) => distance(local, b!.centre).lessThan(b!.radius)
  return wall.sub(local).add(select(inside(front), front!.centre, select(inside(middle), middle!.centre, back!.centre)))
}

/** What the visitor's attention has called back at this place, or what wanders over it by itself, 0…1. */
export function recall(field: Vec4Node, region: Region) {
  const u = pigmentUniforms
  const free = mix(field.g, field.b, region.settings.x).max(field.a).max(u.trace)
  // Regions marked `always` need neither hand nor hour. It is a property of the region: nothing has to run or be remembered for it.
  return mix(free, u.forced, u.forced.greaterThanEqual(0).toFloat()).max(region.settings.w)
}

/**
 * How much of the surface is covered by pigment.
 *
 * Paint on an old fresco survives in hollows and tool marks and is rubbed off the crests. So every point has its own
 * moment at which it answers: grooves first, then the fragments grow together, crests last and never completely.
 */
export function coverage(memory: FloatNode, region: Region, s: PlasterSurface, density: FloatNode | number = 1) {
  const u = pigmentUniforms
  const sheltered = s.relief.negate().mul(0.32).add(s.sky.oneMinus().mul(0.45)).add(s.normal.z.oneMinus().mul(0.12))
  const late = float(0.46).add(s.clouds.sub(0.5).mul(0.9)).sub(sheltered).clamp(0.04, 0.92).mul(u.irregularity).toVar()
  const grown = smoothstep(late.sub(0.3), late.add(0.36), memory.mul(1.28))
  const worn = smoothstep(0.1, 0.75, s.relief).mul(0.38).mul(u.irregularity)
  return grown.mul(smoothstep(0, 0.12, memory)).mul(worn.oneMinus()).mul(region.settings.y).mul(density).mul(u.density).clamp(0, 1)
}

/** Lays pigment into the plaster. Mineral colours keep some of the lime they are bound in, and thin places stay pale. */
export function stain(under: Vec3Node, colour: Vec3Node, amount: FloatNode, s: PlasterSurface) {
  const u = pigmentUniforms
  const grey = dot(colour, vec3(0.2126, 0.7152, 0.0722))
  const pure = mix(vec3(grey), colour, u.saturation)
  const uneven = s.relief.mul(0.16).add(s.clouds.sub(0.5).mul(0.22)).add(1)
  return mix(under, pure.mul(uneven), amount)
}
