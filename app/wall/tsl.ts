import type { Node, TextureNode } from 'three/webgpu'
import { dot, exp, float, fract, max, sRGBTransferOETF, screenCoordinate, sin, vec2, vec3 } from 'three/tsl'

/**
 * Three.js types every shader expression simply as `Node`. These names only say what is inside,
 * so that function signatures stay readable.
 */
export type FloatNode = Node
export type Vec2Node = Node
export type Vec3Node = Node
export type Vec4Node = Node

/**
 * Reads a texture at `uv` from one fixed mip level, 0 being full size. The explicit level is what makes it work in the
 * vertex stage, where the GPU cannot choose one itself.
 */
export function sampleAt(texture: TextureNode, uv: Vec2Node, level = 0): Vec4Node {
  return (texture.sample(uv) as TextureNode).level(float(level)) as Vec4Node
}

/** Bright light runs out softly towards white instead of being cut off. Leaves everything below 0.62 as it is. */
export const shoulder = (c: Vec3Node) => {
  const knee = 0.62
  const over = max(c.sub(knee), 0)
  return c.min(knee).add(exp(over.div(knee - 1)).oneMinus().mul(1 - knee))
}

/**
 * The same, but all three channels are held back together. Coloured light keeps its colour that way, where the other one would
 * let an orange glow on bright plaster turn into cream.
 */
export const shoulderOfHue = (c: Vec3Node) => {
  const most = max(c.x, max(c.y, c.z)).max(1e-3).toVar()
  return c.mul((shoulder(vec3(most)) as Vec3Node).x.div(most))
}

/**
 * The renderer writes our values untouched (see renderer.ts), so the one step to sRGB happens here, at the end of every
 * material, with a trace of noise against banding in the long, soft gradients.
 */
export function toScreen(color: Vec3Node) {
  const dither = fract(sin(dot(screenCoordinate.xy, vec2(12.9898, 78.233))).mul(43758.5453)).sub(0.5).div(200)
  return sRGBTransferOETF(color.clamp(0, 1)).add(dither)
}
