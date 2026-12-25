import { Vector3, Vector4 } from 'three/webgpu'
import type { DataTexture } from 'three/webgpu'
import { attribute, int, mix, round, texture, uniform, uniformArray, varying } from 'three/tsl'
import { memoryRegions, wallConfig } from './wall.config'
import type { MemoryRegion } from './wall.types'
import type { Vec2Node, Vec3Node, Vec4Node } from './tsl'

const regions = Object.values(memoryRegions)
const table = <T>(empty: () => T, fill: (r: MemoryRegion) => T) => {
  const list = Array.from({ length: Math.max(...regions.map(r => r.id)) + 1 }, empty)
  for (const r of regions) list[r.id] = fill(r)
  return list
}

/** Two small tables on the GPU, indexed by region id. Write into `.array` to change a region while running. */
export const memoryTables = {
  colors: uniformArray(table(() => new Vector3(), r => new Vector3(...r.color)), 'vec3'),
  settings: uniformArray(table(() => new Vector4(), r => new Vector4(r.persistence, r.threshold, r.strength, r.roughness)), 'vec4'),
}

export const memoryUniforms = {
  enabled: uniform(1),
  /** ≥ 0 overrides the trail. */
  forced: uniform(-1),
  grain: uniform(wallConfig.memory.grain),
}

export interface Region { color: Vec3Node, settings: Vec4Node }

/** Region of the vertex, from the `mask` attribute. Looked up per vertex: it is constant inside a region. */
export function regionFromMask(): Region {
  const id = int(round(attribute('uv1', 'vec2').x.mul(16)))
  return {
    color: varying(memoryTables.colors.element(id)),
    settings: varying(memoryTables.settings.element(id)),
  }
}

export function regionById(id: number): Region {
  return {
    color: memoryTables.colors.element(int(id)),
    settings: memoryTables.settings.element(int(id)),
  }
}

/**
 * How much pigment has returned, 0…1. Each region blends the fast and the slow memory of the
 * trail, then the noise lets the colour seep in patch by patch instead of fading evenly.
 */
export function pigment(region: Region, trail: Vec4Node, wall: Vec2Node, noise: DataTexture) {
  const u = memoryUniforms
  const free = mix(trail.g, trail.b, region.settings.x)
  const memory = mix(free, u.forced, u.forced.greaterThanEqual(0).toFloat())
  const patch = texture(noise, wall.div(wallConfig.memory.grainScale * 8)).g
  const start = patch.mul(u.grain).add(region.settings.y)
  // One straight ramp. Curves on top of each other would make the colour snap in and drop out.
  return memory.mul(1.04).sub(start).div(start.oneMinus()).clamp(0, 1).mul(region.settings.z).mul(u.enabled)
}
