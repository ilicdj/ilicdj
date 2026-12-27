// node web.mjs <texture dir> <out dir> [name part]
// PNG masters -> AVIF 4:4:4, full size and @half. The channels are separate pictures, so chroma must not be thinned out.
import fs from 'node:fs'
import path from 'node:path'
import sharp from 'sharp'

const [dir, out, only = ''] = process.argv.slice(2)
// Normals need the most care: raking light multiplies every error.
const QUALITY = { fresco_form_1: 77, fresco_form_2: 77, fresco_form_night: 74, fresco_trowel: 48, fresco_grain: 58, fresco_accents: 78, fresco_pigment: 80, fresco_night_strokes: 60 }
const ONE_SIZE = ['fresco_grain']
// The finest grooves of the trowel are noise to the encoder, and the grain tile has them anyway.
const SCALE = { fresco_trowel: 0.75 }
fs.mkdirSync(out, { recursive: true })
let total = [0, 0]
await Promise.all(Object.entries(QUALITY).filter(([n]) => n.includes(only) && fs.existsSync(path.join(dir, n + '.png'))).map(async ([name, quality]) => {
  const src = path.join(dir, name + '.png')
  const { width, height } = await sharp(src).metadata()
  const alpha = name === 'fresco_pigment'
  const sizes = await Promise.all([1, 0.5].filter(k => k === 1 || !ONE_SIZE.includes(name)).map(async (k) => {
    const file = path.join(out, `${name}${k === 1 ? '' : '@half'}.avif`)
    let s = sharp(src)
    if (!alpha) s = s.removeAlpha()
    const to = k * (SCALE[name] ?? 1)
    if (to !== 1) s = s.resize(Math.round(width * to), Math.round(height * to), { kernel: 'lanczos3', fit: 'fill' })
    await s.avif({ quality, chromaSubsampling: '4:4:4', effort: 3 }).toFile(file)
    const size = fs.statSync(file).size
    total[k === 1 ? 0 : 1] += size
    return (size / 1e6).toFixed(2)
  }))
  console.log(name.padEnd(24), `${width}x${height}`.padEnd(12), sizes.join(' / '), 'MB')
}))
console.log('full', (total[0] / 1e6).toFixed(2), 'MB   half', (total[1] / 1e6).toFixed(2), 'MB')
