// node sculpt/fresco/scripts/slab.mjs
// A patch of the wall's own plaster for the page: grain and trowel marks, lit from the upper left, as a grey picture.
// 128 is the flat wall. The style sheet of WallNote.vue lays it over the colour of the hour.
import sharp from 'sharp'

const SIZE = 1200
/** Wall units along one side, and which piece of the trowel map. */
const UNITS = 20
const FROM = { x: 4, y: 30 }
const read = async (file, area, size) => {
  let s = sharp(`public/wall/${file}.avif`).removeAlpha()
  if (area) s = s.extract(area)
  return s.resize(size, size, { kernel: 'cubic' }).raw().toBuffer()
}
const grainSize = Math.round((SIZE / UNITS) * 8)
const grain = await read('fresco_grain', undefined, grainSize)
const perUnit = 900 / 30
const trowel = await read('fresco_trowel', { left: FROM.x * perUnit, top: FROM.y * perUnit, width: UNITS * perUnit, height: UNITS * perUnit }, SIZE)

// The normals are stored as signed square roots, see craft.py.
const unpack = (v) => { const s = v / 127.5 - 1; return s * Math.abs(s) }
const light = [-0.62, 0.42, 0.66]
const out = Buffer.alloc(SIZE * SIZE)
for (let y = 0; y < SIZE; y++) {
  for (let x = 0; x < SIZE; x++) {
    const g = ((y % grainSize) * grainSize + (x % grainSize)) * 3
    const t = (y * SIZE + x) * 3
    const nx = unpack(grain[g]) * 0.3 + unpack(trowel[t]) * 0.5
    const ny = unpack(grain[g + 1]) * 0.3 + unpack(trowel[t + 1]) * 0.5
    const hollow = (grain[g + 2] / 255 - 0.5) * 0.05 + (trowel[t + 2] / 255 - 0.5) * 0.07
    const lit = (nx * light[0] + ny * light[1] + light[2]) / Math.hypot(nx, ny, 1) / light[2]
    out[y * SIZE + x] = Math.max(0, Math.min(255, 128 * (1 + (lit - 1) * 0.6 + hollow)))
  }
}
const info = await sharp(out, { raw: { width: SIZE, height: SIZE, channels: 1 } }).webp({ quality: 62 }).toFile('public/wall/slab.webp')
console.log(info.size)
