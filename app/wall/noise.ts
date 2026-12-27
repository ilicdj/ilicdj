import { DataTexture, LinearFilter, LinearMipmapLinearFilter, NoColorSpace, RepeatWrapping, RGBAFormat } from 'three/webgpu'

const SIZE = 256

/** Repeatable pseudo random numbers, so the wall looks the same on every visit. */
function random(seed: number) {
  let s = seed
  return () => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0
    return s / 4294967296
  }
}

/** Smooth noise that repeats after `cells` cells, summed over a few octaves, roughly 0…1. */
function cloud(cells: number, octaves: number, seed: number) {
  const out = new Float32Array(SIZE * SIZE)
  let weight = 1
  let total = 0
  for (let o = 0; o < octaves; o++, weight *= 0.5) {
    const n = cells << o
    const next = random(seed + o * 101)
    const lattice = Float32Array.from({ length: n * n }, next)
    const fade = (t: number) => t * t * t * (t * (t * 6 - 15) + 10)
    for (let y = 0; y < SIZE; y++) {
      const fy = (y / SIZE) * n
      const y0 = Math.floor(fy)
      const ty = fade(fy - y0)
      const row0 = (y0 % n) * n
      const row1 = ((y0 + 1) % n) * n
      for (let x = 0; x < SIZE; x++) {
        const fx = (x / SIZE) * n
        const x0 = Math.floor(fx)
        const tx = fade(fx - x0)
        const x1 = (x0 + 1) % n
        const a = lattice[row0 + (x0 % n)]! * (1 - tx) + lattice[row0 + x1]! * tx
        const b = lattice[row1 + (x0 % n)]! * (1 - tx) + lattice[row1 + x1]! * tx
        out[y * SIZE + x]! += weight * (a * (1 - ty) + b * ty)
      }
    }
    total += weight
  }
  let min = Infinity
  let max = -Infinity
  for (const v of out) {
    min = Math.min(min, v / total)
    max = Math.max(max, v / total)
  }
  return out.map(v => (v / total - min) / (max - min))
}

/** One small tile, used for everything irregular: R edge of the trail, G pigment, B and A plaster clouds. */
export function createNoiseTexture() {
  const channels = [cloud(4, 3, 11), cloud(8, 4, 23), cloud(4, 6, 37), cloud(24, 3, 53)]
  const data = new Uint8Array(SIZE * SIZE * 4)
  channels.forEach((channel, c) => channel.forEach((v, i) => {
    data[i * 4 + c] = Math.round(v * 255)
  }))
  const texture = new DataTexture(data, SIZE, SIZE, RGBAFormat)
  texture.wrapS = texture.wrapT = RepeatWrapping
  texture.magFilter = LinearFilter
  texture.minFilter = LinearMipmapLinearFilter
  texture.generateMipmaps = true
  texture.colorSpace = NoColorSpace
  texture.needsUpdate = true
  return texture
}
