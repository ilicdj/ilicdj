import { attribute, distance, float, mix, modelWorldMatrix, normalGeometry, normalize, positionGeometry, pow, select, sin, smoothstep, uniform, varying, vec2, vec3, vec4 } from 'three/tsl'
import { wallConfig } from './wall.config'
import type { InteractionTrail } from './trail'
import type { FloatNode, Vec2Node } from './tsl'

/** Uniforms shared by all wall materials. `forced` ≥ 0 overrides the trail (debugging, reduced motion). */
export const reliefUniforms = {
  rest: uniform(wallConfig.relief.rest),
  depth: uniform(wallConfig.relief.depth),
  ambient: uniform(wallConfig.relief.ambient),
  response: uniform(wallConfig.relief.response),
  forced: uniform(-1),
  enabled: uniform(1),
}

/**
 * Trail value → relief height h, 0 at rest and 1 fully raised. Used for the shape and for its
 * light, so both always agree. `wall` is the place on the wall.
 */
export function reliefHeight(trailHeight: FloatNode, wall: Vec2Node) {
  const u = reliefUniforms
  const free = u.ambient.add(pow(trailHeight.clamp(0, 1), u.response).mul(u.ambient.oneMinus()))
  const height = mix(free, u.forced, u.forced.greaterThanEqual(0).toFloat())
  const { top, fade, uneven } = wallConfig.relief.night
  // Three slow waves are uneven enough for an edge this soft, and cheaper than a texture.
  const x = wall.x
  const wave = sin(x.mul(0.53)).add(sin(x.mul(1.27).add(1.7)).mul(0.6)).add(sin(x.mul(2.9).add(0.4)).mul(0.3)).mul(uneven * 0.5)
  const depth = float(top).sub(wall.y).add(wave)
  const night = select(wall.y.greaterThan(top), float(1), smoothstep(-uneven, fade, depth))
  return height.mul(night).clamp(0, 1)
}

/**
 * Raises the sculpture out of the wall.
 *
 * The file holds the finished relief. The wall is the plane z = 0, relief points to +z, and all
 * objects are only moved sideways, so local z is the height above the wall. The rule is the one
 * the lighting was baked with:   z' = z · k,   k = rest + (1 − rest) · h
 *
 * h is read at the vertex's place ON THE WALL (x, y), which does not move while the relief rises.
 * Reading it at the projected position of the raised vertex would feed the result back into its
 * own input and make the shapes swim.
 */
export function createDeformation(trail: InteractionTrail) {
  const wall = modelWorldMatrix.mul(vec4(positionGeometry, 1)).xy
  const h = reliefHeight(trail.sample(wall).r, wall)
  const u = reliefUniforms
  const k = mix(1, u.rest.add(u.rest.oneMinus().mul(h)), u.enabled).mul(u.depth)
  return {
    position: vec3(positionGeometry.xy, positionGeometry.z.mul(k)),
    /** Place on the wall, for the fragment stage. */
    wall: varying(wall),
    /** Middle of the coloured piece this vertex belongs to, see anchorPieces in assets.ts. Only on accents. */
    piece: () => varying(modelWorldMatrix.mul(vec4(attribute('anchor', 'vec2'), 0, 1)).xy),
    /** Middle of the tennis ball this point belongs to. The front ball wins where they overlap. */
    ball: () => {
      const local = varying(positionGeometry.xy)
      const [front, middle, back] = wallConfig.memory.balls.map(b => ({ centre: vec2(b.x, b.y), radius: b.radius }))
      const inside = (b: typeof front) => distance(local, b!.centre).lessThan(b!.radius)
      const centre = select(inside(front), front!.centre, select(inside(middle), middle!.centre, back!.centre))
      return varying(wall).sub(local).add(centre)
    },
    /** Surface direction of the flattened relief. */
    normal: varying(normalize(vec3(normalGeometry.xy.mul(k), normalGeometry.z))),
  }
}
