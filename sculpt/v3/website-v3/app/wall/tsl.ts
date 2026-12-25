import type { Node, TextureNode } from 'three/webgpu'
import { float } from 'three/tsl'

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
