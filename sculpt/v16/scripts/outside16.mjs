// node sculpt/v16/scripts/outside16.mjs <texture dir of version 15> <texture dir of version 16>
// craft.py weighs its tool marks against the whole wall, so one new relief shifts single values far away from it. Outside the frame of the arrow
// (FRAME in lay16.py) this gives fresco_form_2 every value of version 15 back.
import fs from 'node:fs'
import path from 'node:path'
import sharp from 'sharp'

const [before, now] = process.argv.slice(2).map(d => path.join(d, 'fresco_form_2.png'))
const [left, right, top, foot] = [-6.6, -2.2, 105.5, 108.7]
const [old, own] = await Promise.all([before, now].map(f => sharp(f).removeAlpha().raw().toBuffer({ resolveWithObject: true })))
const { width, height, channels } = own.info
let changed = 0
for (let row = 0; row < height; row++) {
  const y = 69 + (row + 0.5) / 64
  for (let column = 0; column < width; column++) {
    const x = (column + 0.5) / 64 - 15
    if (x > left && x < right && y > top && y < foot) continue
    for (let i = (row * width + column) * channels, end = i + channels; i < end; i++) {
      if (own.data[i] === old.data[i]) continue
      own.data[i] = old.data[i]
      changed++
    }
  }
}
await sharp(own.data, { raw: { width, height, channels } }).png().toFile(`${now}.tmp`)
fs.renameSync(`${now}.tmp`, now)
console.log('outside the arrow:', changed, 'values put back')
