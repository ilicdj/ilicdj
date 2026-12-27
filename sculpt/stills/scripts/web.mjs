// node sculpt/stills/scripts/web.mjs     after corner.py, lamp_out.py and bare.py have written their pictures to sculpt/fresco/build/stills
// Cuts both stills out for the page: the plaster around the motif gets exactly the colour of the page and then fades away, so no
// edge is left to see. The colours are those of --plaster in app/assets/css/interruption.css.
import fs from 'node:fs'
import sharp from 'sharp'

const FROM = 'sculpt/fresco/build/stills/'
const TO = 'app/assets/stills/'
const [WIDTH, HEIGHT] = [14, 10.6]

/** Middle and half axes of what stays, in wall units around the middle of the scene; corners of bare plaster to measure; colour of the page. */
const stills = [
  { from: 'corner', to: 'unfinished-corner', x: 0.2, y: 0.15, a: 5.7, b: 4.3, page: [215, 206, 196], width: 1400, quality: 74 },
  { from: 'lamp', to: 'lamp-out', x: -0.05, y: -0.5, a: 4.9, b: 4.75, page: [206, 203, 197], width: 960, quality: 66 },
]

for (const { from, to, x, y, a, b, page, width, quality } of stills) {
  const { data, info } = await sharp(`${FROM}${from}.png`).removeAlpha().toColourspace('srgb').raw({ depth: 'uchar' }).toBuffer({ resolveWithObject: true })
  const unit = info.width / WIDTH
  // The bare wall along the upper and lower edge of the picture.
  const sum = [0, 0, 0]
  let n = 0
  for (let r = 0; r < info.height; r += 3) {
    if (r > unit && r < info.height - unit * 0.6) continue
    for (let c = 0; c < info.width; c += 3) { for (let k = 0; k < 3; k++) sum[k] += data[(r * info.width + c) * 3 + k]; n++ }
  }
  const gain = page.map((want, k) => want / (sum[k] / n))
  const box = { left: Math.round((WIDTH / 2 + x - a) * unit), top: Math.round((HEIGHT / 2 - y - b) * unit), width: Math.round(2 * a * unit), height: Math.round(2 * b * unit) }
  const out = Buffer.alloc(box.width * box.height * 4)
  for (let r = 0; r < box.height; r++) {
    for (let c = 0; c < box.width; c++) {
      const i = ((r + box.top) * info.width + c + box.left) * 3
      const o = (r * box.width + c) * 4
      const far = (Math.abs(c / box.width * 2 - 1) ** 2.5 + Math.abs(r / box.height * 2 - 1) ** 2.5) ** (1 / 2.5)
      const t = Math.max(0, Math.min(1, (0.985 - far) / 0.225))
      for (let k = 0; k < 3; k++) out[o + k] = Math.min(255, Math.round(data[i + k] * gain[k]))
      out[o + 3] = Math.round(255 * t * t * (3 - 2 * t))
    }
  }
  const file = `${TO}${to}.webp`
  await sharp(out, { raw: { width: box.width, height: box.height, channels: 4 } }).resize(width).sharpen({ sigma: 0.5 }).webp({ quality, alphaQuality: 60, effort: 6, smartSubsample: true }).toFile(file)
  const { width: w, height: h } = await sharp(file).metadata()
  console.log(file, `${w}x${h}`, `${Math.round(fs.statSync(file).size / 1024)} kB`, 'gain', gain.map(g => g.toFixed(3)).join(' '))
}

// The bare plaster of the same light for the page around it. The one of the lamp travels inside the offline document and is smaller.
// `calm`: how much of the light and dark of the trowel marks is left. Words stand on it.
for (const { from, to, page, width, quality, calm } of [
  { from: 'corner-bare', to: 'plaster-morning', page: stills[0].page, width: 1280, quality: 62, calm: 0.8 },
  { from: 'lamp-bare', to: 'plaster-afternoon', page: stills[1].page, width: 860, quality: 46, calm: 0.9 },
]) {
  const picture = sharp(await sharp(`${FROM}${from}.png`).removeAlpha().toColourspace('srgb').png().toBuffer())
  const { channels } = await picture.stats()
  const file = `${TO}${to}.webp`
  await picture.resize(width).linear(page.map((want, k) => calm * want / channels[k].mean), page.map(want => (1 - calm) * want)).webp({ quality, effort: 6 }).toFile(file)
  console.log(file, `${Math.round(fs.statSync(file).size / 1024)} kB`)
}
