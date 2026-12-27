// STARRY NIGHT, off for now. To bring it back: take the comments off this file, and off every place that a search for "STARRY NIGHT" finds.

// import type { Texture } from 'three/webgpu'
// import { cos, dot, exp, float, max, mix, normalize, sRGBTransferEOTF, sin, smoothstep, texture, vec2, vec3 } from 'three/tsl'
// import { nightUniforms } from './day'
// import { coverage, recall, regionById, stain } from './pigment'
// import type { PlasterSurface } from './plaster'
// import { pigmentRegions, wallConfig } from './wall.config'
// import type { Vec2Node, Vec3Node, Vec4Node } from './tsl'
//
// export interface NightTextures {
//   /** What every carved stroke was painted with, sRGB, and in alpha how much paint is there. */
//   colour: Texture
//   /**
//    * R, G  a place on a slow wave that runs along the carved strokes, as cosine and sine
//    * B     light the stars, the moon and the windows throw on the relief around them
//    */
//   strokes: Texture
// }
//
// /**
//  * The end of the day. All the way down the sun has shown the wall to the visitor. Now it is gone, and the painting
//  * begins to give light itself: first the blue rises out of the grooves, then one star after the other.
//  *
//  * Nothing moves. The strokes answer one after another, each at its own time, like embers.
//  */
// export function nightSurface(textures: NightTextures, wall: Vec2Node, s: PlasterSurface, under: Vec3Node, field: Vec4Node) {
//   const { top, height } = wallConfig.frame.night
//   const at = vec2(wall.x.add(15).div(30), wall.y.negate().sub(top).div(height))
//   const paint = texture(textures.colour, at).toVar()
//   const strokes = texture(textures.strokes, at).toVar()
//   // Paint a hundred years in the plaster: a little duller and chalkier than when it was fresh.
//   const fresh = sRGBTransferEOTF(paint.rgb).toVar()
//   const chalk = dot(fresh, vec3(0.2126, 0.7152, 0.0722))
//   const colour = mix(vec3(chalk), fresh, 0.8).mul(0.94).add(vec3(0.012, 0.013, 0.016)).toVar()
//   const u = nightUniforms
//
//   // Gold and ivory belong to the lights, everything else to the sky and the land.
//   const warm = smoothstep(0.02, 0.2, colour.r.sub(colour.b.mul(0.9))).mul(smoothstep(0.2, 0.5, colour.r)).toVar()
//   // The dark does not fall everywhere at once: it rises from the hills, and stars wake from left to right and back.
//   const uneven = sin(wall.x.mul(0.41).add(0.8)).mul(0.5).add(sin(wall.x.mul(1.13).add(2.1)).mul(0.3))
//   const low = wall.y.add(top + height).div(height)
//   const blue = smoothstep(0, 0.62, u.blue.mul(1.62).sub(low.mul(0.5)).sub(uneven.mul(0.05).add(0.05)))
//   const stars = smoothstep(0, 0.5, u.stars.mul(1.5).sub(uneven.mul(0.3).add(0.42)))
//
//   const region = regionById(pigmentRegions.night.id)
//   const fallen = mix(blue, stars, warm)
//   const amount = coverage(max(recall(field, region).mul(u.touch), fallen), region, s, paint.a).toVar()
//   const base = stain(under, colour, amount, s)
//
//   // A wave of light passes along the strokes. Narrow crests, long pauses.
//   const turn = u.clock.mul((Math.PI * 2) / wallConfig.night.period)
//   const wave = (speed: number, shift: number) => {
//     const c = strokes.x.mul(2).sub(1)
//     const n = strokes.y.mul(2).sub(1)
//     const a = turn.mul(speed).add(shift)
//     return c.mul(cos(a)).add(n.mul(sin(a))).mul(0.5).add(0.5)
//   }
//   const crest = wave(1, 0)
//   const second = wave(0.61, 2.4)
//   const travelling = crest.mul(crest).mul(crest).mul(second).mul(u.drift)
//
//   // Each light breathes at its own pace, by a few percent.
//   const breath = (rate: number, shift: number, across: number) => sin(u.clock.mul(rate).add(wall.x.mul(across)).add(shift))
//   const pulse = float(1).add(breath(0.43, 0, 1.7).mul(0.06)).add(breath(0.29, 1.3, 0.63).mul(0.05))
//
//   const facing = s.normal.z.mul(0.4).add(0.6)
//   const glow = colour.mul(warm).mul(amount).mul(stars).mul(pulse).mul(0.62).mul(facing)
//   const halo = vec3(1.0, 0.72, 0.36).mul(strokes.z).mul(strokes.z).mul(stars).mul(pulse).mul(0.95)
//   const along = mix(vec3(0.34, 0.5, 0.86), vec3(0.9, 0.86, 0.66), warm).mul(travelling).mul(s.relief.mul(0.4).add(0.8)).mul(blue).mul(0.3)
//   return {
//     base,
//     /** Light that arrives on the relief, to be multiplied by its colour. */
//     light: halo.add(along).mul(u.starlight).add(starSpill(wall, s.normal).mul(amount.oneMinus())),
//     /** Light the paint gives off itself. */
//     glow: glow.mul(u.starlight),
//   }
// }
//
// /** What the stars give back to the plaster above them: faint, warm, and raking upwards, so that only edges catch it. */
// export function starSpill(wall: Vec2Node, normal: Vec3Node) {
//   const { spill, spillReach } = wallConfig.night
//   // Strongest at the upper edge of the painting, and gone a little way into it.
//   const up = wall.y.add(wallConfig.frame.night.top)
//   const away = max(up.div(spillReach), up.div(-1.6))
//   const below = normalize(vec3(0, -0.9, 0.44))
//   const raking = dot(normal, below).div(0.44).sub(0.6).clamp(0, 2)
//   const pulse = sin(nightUniforms.clock.mul(0.31).add(wall.x.mul(0.37))).mul(0.08).add(1)
//   return vec3(1.0, 0.8, 0.5).mul(exp(away.negate())).mul(raking).mul(pulse).mul(nightUniforms.stars).mul(nightUniforms.starlight).mul(spill)
// }

export {}
