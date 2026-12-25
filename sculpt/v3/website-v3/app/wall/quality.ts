import type { WebGPURenderer } from 'three/webgpu'
import { wallConfig } from './wall.config'
import type { WallQuality } from './wall.types'

/**
 * Lowers the resolution when frames stay slow and raises it again when there is room.
 * Judges the median of a second of frames, so that a single hiccup changes nothing.
 */
export class AdaptiveResolution {
  ratio: number
  /** Median frame time in ms of the last full window, 0 while unknown. */
  frameTime = 0
  private frames: number[] = []
  private readonly best: number
  /** After stepping down twice from the same level we stop trying it again. */
  private ceiling: number

  constructor(quality: WallQuality, private renderer: WebGPURenderer) {
    this.best = Math.min(devicePixelRatio || 1, wallConfig.quality.maxPixelRatio[quality])
    this.ratio = this.ceiling = this.best
  }

  /** Returns true when the ratio has changed. */
  measure(delta: number) {
    this.frames.push(delta * 1000)
    if (this.frames.length < 60) return false
    this.frameTime = this.frames.sort((a, b) => a - b)[30]!
    this.frames = []
    const { slowFrame, fastFrame, minPixelRatio } = wallConfig.quality
    if (this.frameTime > slowFrame && this.ratio > minPixelRatio) {
      this.ceiling = this.ratio * 0.95
      this.ratio = Math.max(minPixelRatio, this.ratio * 0.82)
      return true
    }
    if (this.frameTime < fastFrame && this.ratio < this.ceiling) {
      this.ratio = Math.min(this.ceiling, this.ratio * 1.1)
      return true
    }
    return false
  }

  /** Forget half-finished measurements when the wall goes to sleep. */
  pause() {
    this.frames = []
  }
}
