import { LinearSRGBColorSpace, NoToneMapping, WebGPURenderer } from 'three/webgpu'
import { clearColor } from './materials'

/**
 * WebGPU where the browser has it, otherwise the same shaders on WebGL 2.
 *
 * `outputColorSpace` is linear on purpose: otherwise three.js renders into an extra half-float
 * buffer and converts it with a second full-screen pass. Our materials write sRGB themselves,
 * straight into the canvas.
 */
export async function createRenderer(canvas: HTMLCanvasElement, forceWebGL = false) {
  const renderer = new WebGPURenderer({ canvas, antialias: true, alpha: false, powerPreference: 'high-performance', forceWebGL })
  renderer.toneMapping = NoToneMapping
  renderer.outputColorSpace = LinearSRGBColorSpace
  renderer.setClearColor(clearColor(), 1)
  await renderer.init()
  return renderer
}

export function backendName(renderer: WebGPURenderer) {
  return (renderer.backend as { isWebGPUBackend?: boolean }).isWebGPUBackend ? 'WebGPU' : 'WebGL 2'
}
