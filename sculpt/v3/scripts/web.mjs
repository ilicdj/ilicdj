// node web.mjs <command>   (run from anywhere)
//   glb  <in.glb> <out.glb> [mask.avif]   geometry only: every texture is dropped, names, uvs, colours and extras stay
//   test <lighting dir> <name...>          compare encodings of the lighting masters, error in light units
//   light <lighting dir> <out dir>         masters -> AVIF 4:4:4 at 2048 and 1024
import fs from 'node:fs'
import path from 'node:path'
import sharp from 'sharp'

const [cmd, ...args] = process.argv.slice(2)
const pad = (b, fill) => Buffer.concat([b, Buffer.alloc((4 - (b.length % 4)) % 4, fill)])

function readGlb(file) {
  const b = fs.readFileSync(file)
  const n = b.readUInt32LE(12)
  return { json: JSON.parse(b.subarray(20, 20 + n).toString()), bin: b.subarray(20 + n + 8) }
}

function stripTextures(input, output, maskOut) {
  const { json, bin } = readGlb(input)
  const view = i => { const v = json.bufferViews[i]; return bin.subarray(v.byteOffset ?? 0, (v.byteOffset ?? 0) + v.byteLength) }
  const tennis = json.materials.find(m => m.name === 'plaster_tennis')
  if (maskOut && tennis?.emissiveTexture) {
    const t = json.textures[tennis.emissiveTexture.index]
    const image = json.images[t.extensions?.EXT_texture_webp?.source ?? t.source]
    fs.writeFileSync(maskOut + '.src', view(image.bufferView))
  }
  json.materials = json.materials.map(m => ({ name: m.name, pbrMetallicRoughness: { metallicFactor: 0, roughnessFactor: 0.7 }, ...(m.extras ? { extras: m.extras } : {}) }))
  const images = new Set((json.images ?? []).map(i => i.bufferView))
  delete json.images; delete json.textures; delete json.samplers
  const map = new Map(); const views = []; const chunks = []; let offset = 0
  json.bufferViews.forEach((v, i) => {
    if (images.has(i)) return
    const data = pad(view(i), 0)
    map.set(i, views.length); views.push({ ...v, byteOffset: offset }); chunks.push(data); offset += data.length
  })
  json.bufferViews = views
  for (const a of json.accessors) if (a.bufferView !== undefined) a.bufferView = map.get(a.bufferView)
  for (const m of json.meshes) for (const p of m.primitives) { const d = p.extensions?.KHR_draco_mesh_compression; if (d) d.bufferView = map.get(d.bufferView) }
  const drop = l => l?.filter(e => e !== 'EXT_texture_webp')
  json.extensionsUsed = drop(json.extensionsUsed); json.extensionsRequired = drop(json.extensionsRequired)
  const body = Buffer.concat(chunks); json.buffers = [{ byteLength: body.length }]
  const head = pad(Buffer.from(JSON.stringify(json)), 0x20); const h = Buffer.alloc(20)
  h.write('glTF', 0); h.writeUInt32LE(2, 4); h.writeUInt32LE(20 + head.length + 8 + body.length, 8); h.writeUInt32LE(head.length, 12); h.write('JSON', 16)
  const bh = Buffer.alloc(8); bh.writeUInt32LE(body.length, 0); bh.write('BIN\0', 4)
  fs.writeFileSync(output, Buffer.concat([h, head, bh, body]))
  console.log(path.basename(output), (fs.statSync(output).size / 1e6).toFixed(2), 'MB')
}

const light = v => 1.6 * (v / 255) ** 2
async function error(master, encoded) {
  const raw = f => sharp(f).removeAlpha().raw().toBuffer()
  const [a, b] = await Promise.all([raw(master), raw(encoded)])
  let s = 0; const e = new Float32Array(a.length)
  for (let i = 0; i < a.length; i++) { e[i] = Math.abs(light(a[i]) - light(b[i])); s += e[i] ** 2 }
  e.sort(); return { rms: Math.sqrt(s / a.length).toFixed(4), p999: e[Math.floor(e.length * 0.999)].toFixed(3) }
}

if (cmd === 'glb') stripTextures(...args)
if (cmd === 'test') {
  const [dir, ...names] = args
  for (const n of names) {
    const f = path.join(dir, n + '.png'); console.log(n, 'png', (fs.statSync(f).size / 1e6).toFixed(2), 'MB')
    const src = () => sharp(f).removeAlpha()
    const variants = {
      'webp q90 (4:2:0)': () => src().webp({ quality: 90 }), 'webp near-lossless 60': () => src().webp({ nearLossless: true, quality: 60 }),
      'avif 4:4:4 q60': () => src().avif({ quality: 60, chromaSubsampling: '4:4:4', effort: 3 }), 'avif 4:4:4 q75': () => src().avif({ quality: 75, chromaSubsampling: '4:4:4', effort: 3 }),
    }
    await Promise.all(Object.entries(variants).map(async ([k, v]) => { const b = await v().toBuffer(); console.log('  ', k.padEnd(24), (b.length / 1e6).toFixed(2), 'MB', JSON.stringify(await error(f, b))) }))
  }
}
if (cmd === 'light') {
  const [dir, out, only = ''] = args; fs.mkdirSync(out, { recursive: true }); let total = [0, 0]
  for (const f of fs.readdirSync(dir).filter(f => /^relief_lighting_[AB]_.*\.png$/.test(f) && f.includes(only))) {
    const name = f.slice(0, -4)
    await Promise.all([2048, 1024].map(async (size, i) => {
      const file = path.join(out, `${name}${size === 2048 ? '' : '@1024'}.avif`)
      await sharp(path.join(dir, f)).removeAlpha().resize(size, size, { kernel: 'lanczos3' }).avif({ quality: +(process.env.Q ?? 90), chromaSubsampling: '4:4:4', effort: 4 }).toFile(file)
      total[i] += fs.statSync(file).size
    }))
  }
  console.log('2048:', (total[0] / 1e6).toFixed(2), 'MB   1024:', (total[1] / 1e6).toFixed(2), 'MB')
}
