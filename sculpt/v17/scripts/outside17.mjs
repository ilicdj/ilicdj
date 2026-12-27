// node outside17.mjs <texture dir of version 15> <texture dir of version 17>
// craft.py weighs its tool marks against the whole wall, so any change shifts single values far away from it. Outside the frame that lay17.py
// exchanged this gives both maps every value of version 15 back.
import fs from 'node:fs'
import path from 'node:path'
import sharp from 'sharp'

const [before, now] = process.argv.slice(2)
const [left, right, top, foot] = [-15, 2.4, 101.5, 112.5]
// What each picture shows: x and y of its first pixel on the wall, and the rows that belong to it.
const MAPS = { fresco_form_2: { x: -15, y: 69, rows: Infinity }, fresco_accents: { x: -10.05, y: 103.1, rows: 493 } }
await Promise.all(Object.entries(MAPS).map(async ([name, at]) => {
  const [old, own] = await Promise.all([before, now].map(d => sharp(path.join(d, `${name}.png`)).removeAlpha().raw().toBuffer({ resolveWithObject: true })))
  const { width, height, channels } = own.info
  if (width !== old.info.width || height !== old.info.height || channels !== old.info.channels) throw new Error(`${name}: sizes differ`)
  let back = 0
  let kept = 0
  for (let row = 0; row < height; row++) {
    const y = at.y + (row + 0.5) / 64
    for (let column = 0; column < width; column++) {
      const x = at.x + (column + 0.5) / 64
      const inside = row < at.rows && x > left && x < right && y > top && y < foot
      for (let i = (row * width + column) * channels, end = i + channels; i < end; i++) {
        if (own.data[i] === old.data[i]) continue
        if (inside) { kept++; continue }
        own.data[i] = old.data[i]
        back++
      }
    }
  }
  const file = path.join(now, `${name}.png`)
  await sharp(own.data, { raw: { width, height, channels } }).png().toFile(`${file}.tmp`)
  fs.renameSync(`${file}.tmp`, file)
  console.log(name, `${width}x${height}`, 'inside the frame:', kept, 'values new; elsewhere', back, 'put back')
}))
