import type { DataTexture } from 'three/webgpu'
import { float, mix, smoothstep, texture, uniform, vec2 } from 'three/tsl'
import { wallConfig } from './wall.config'
import type { SkinTextures } from './assets'
import type { Surface } from './materials'
import type { FloatNode, Vec2Node } from './tsl'

/** The picture of the trowel marks reaches from the top of the wall to the top of the night scene. */
const STROKES_HEIGHT = 130 - 5 * 30 / 39.6

export const skinUniforms = {
  rest: uniform(wallConfig.skin.strokesRest),
  raised: uniform(wallConfig.skin.strokesRaised),
  grain: uniform(wallConfig.skin.grain),
}

/**
 * The hand in the plaster, as a factor on the baked light: 1 is a perfectly smooth surface.
 *
 * The baked pictures hold about 30 points per wall unit, too few for sand and scratches. These come
 * from two extra textures that already contain light and shade under the same sun, so one lookup each
 * is enough and no normals are needed:
 *   strokes  the whole wall once:  R light on the trowel marks, G how coarse the plaster is there
 *   grain    a repeating tile:     R sand, pits and crumbs,     G lumps and long scratches
 *
 * They are read at the place on the wall, so the marks stay where they are while the relief rises.
 */
export function plasterSkin({ strokes, grain }: SkinTextures, wall: Vec2Node, h: FloatNode, baked: FloatNode, z: FloatNode, surface: Surface, noise: DataTexture) {
  const { strokesOnMotifs, grainOnMotifs, grainSize, lumpSize, on } = wallConfig.skin
  const u = skinUniforms
  const map = texture(strokes, vec2(wall.x.add(15).div(30), wall.y.negate().div(STROKES_HEIGHT))).toVar()
  // In full sunlight every mark shows, in deep shade hardly any.
  const sun = smoothstep(0.12, 0.85, baked)
  // At rest one skin covers everything, or flat patches would give the hidden shapes away. As a shape
  // rises it leaves the wall, and the marks of the wall are lost on it.
  const standing = smoothstep(0.05, 0.6, h)
  const above = surface === 'plaster' ? smoothstep(0.08, 0.4, z).mul(1 - strokesOnMotifs) : float({ tennis: 0.75, night: 0.8, accents: 1, glass: 1 }[surface])
  const marks = map.r.sub(0.5).mul(mix(u.rest, u.raised, h)).mul(above.mul(standing).oneMinus())
    // The night has strokes of its own: the trowel stops before its picture ends.
    .mul(smoothstep(-STROKES_HEIGHT, 1.6 - STROKES_HEIGHT, wall.y))
  // Two readings of the tile at sizes that never line up, and slow clouds, hide that it repeats.
  const sand = texture(grain, wall.div(grainSize)).r.sub(0.5)
  const lumps = texture(grain, wall.div(lumpSize).add(vec2(0.37, 0.61))).g.sub(0.5)
  const patch = texture(noise, wall.div(29)).b.mul(0.7).add(map.g.mul(0.75)).add(0.1)
  // Feathers, bark and leaves have a surface of their own: the higher a form stands, the less sand lies on it.
  const bare = surface === 'plaster' ? smoothstep(0.1, 0.5, z).mul(1 - grainOnMotifs) : float(1 - on[surface])
  const fine = sand.mul(patch).add(lumps.mul(0.6)).mul(u.grain).mul(bare.mul(standing).oneMinus())
  return marks.add(fine).mul(sun).add(1)
}
