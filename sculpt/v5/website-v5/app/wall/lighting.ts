import type { Texture } from 'three/webgpu'
import { abs, dot, float, max, mix, pow, smoothstep, texture, uniform, uv, vec3 } from 'three/tsl'
import { wallConfig } from './wall.config'
import { sampleAt } from './tsl'
import type { FloatNode, Vec3Node } from './tsl'

export const lightingUniforms = {
  contrast: uniform(wallConfig.lighting.contrast),
  intensity: uniform(wallConfig.lighting.intensity),
  calm: uniform(wallConfig.lighting.calm),
  restShade: uniform(wallConfig.lighting.restShade),
}

/**
 * Light on the surface at relief height h. 1 = the light on a bare, flat wall.
 *
 * Six renders of the wall (0, 20, 40, 60, 80, 100 % height) sit in the channels of two textures:
 *   A.rgb = 0, 20, 40 %     B.rgb = 60, 80, 100 %
 * They are stored as sqrt(light / 1.6), so they are squared first and mixed afterwards.
 *
 * With x = h · 5 the weight of state i is max(0, 1 − |x − i|): the two neighbours share the
 * weight, the other four get none. No branches, and no visible step between states.
 *
 * `rim` is 1 where a sculpted sheet thins out into the wall. The bake has a dark hairline there, so
 * the light is read from a smaller mip level: shadows stay, a line one texel wide disappears.
 */
export function bakedLight(a: Texture, b: Texture, h: FloatNode, rim: FloatNode = float(0)) {
  const x = max(0, h).mul(5)
  const decode = (t: Texture) => {
    const sharp = texture(t, uv()).rgb
    const s = mix(sharp, sampleAt(texture(t), uv(), 3).rgb, rim)
    return s.mul(s).mul(1.6)
  }
  const weight = (states: Vec3Node) => max(vec3(0), vec3(1).sub(abs(vec3(x).sub(states))))
  const raw = dot(decode(a), weight(vec3(0, 1, 2))).add(dot(decode(b), weight(vec3(3, 4, 5)))).toVar()
  // One step of the 8-bit textures is about 1 % of light. On the bare wall such steps would show as
  // faint patches, so anything this close to "flat" is eased towards exactly flat.
  const relief = raw.sub(1)
  const calm = relief.mul(smoothstep(0, lightingUniforms.calm, abs(relief))).add(1)
  // Narrow gaps between feathers or strings stay dark even when flat. At rest they would look drawn
  // with a pen, so their depth is only let in as the relief rises.
  const light = max(calm, mix(lightingUniforms.restShade, 0, smoothstep(0.02, 0.3, h)))
  return pow(max(light, 1e-3), lightingUniforms.contrast).mul(lightingUniforms.intensity)
}
