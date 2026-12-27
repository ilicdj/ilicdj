// node still.mjs [url] [out.webp]     needs the development server and Google Chrome
// Photographs the whole wall as one tall picture for visitors without WebGL or JavaScript. Every strip is taken at the hour
// that belongs to it, and neighbouring strips are blended, so the day passes in the still image as well.
import { spawn } from 'node:child_process'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import sharp from 'sharp'

const [url = 'http://localhost:3002/', out = 'public/wall/still.webp'] = process.argv.slice(2)
const [WIDTH, HEIGHT, PORT, STEP] = [1425, 700, 9444, 100]
const CHROME = process.env.CHROME ?? 'C:/Program Files/Google/Chrome/Application/chrome.exe'
const sleep = ms => new Promise(r => setTimeout(r, ms))
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'fresco-still-'))
const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`, '--no-first-run', '--enable-unsafe-webgpu', '--hide-scrollbars', 'about:blank'], { stdio: 'ignore' })
try {
  let tab
  for (let i = 0; i < 40 && !tab; i++) { await sleep(250); tab = await fetch(`http://127.0.0.1:${PORT}/json/new?about:blank`, { method: 'PUT' }).then(r => r.json()).catch(() => null) }
  const ws = new WebSocket(tab.webSocketDebuggerUrl)
  await new Promise((r) => { ws.onopen = r })
  let id = 0
  const waiting = new Map()
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id) { waiting.get(d.id)(d.result); waiting.delete(d.id) } }
  const send = (method, params = {}) => new Promise((r) => { waiting.set(++id, r); ws.send(JSON.stringify({ id, method, params })) })
  const run = async code => (await send('Runtime.evaluate', { expression: `(async()=>{${code}})()`, awaitPromise: true, returnByValue: true })).result.value
  await send('Emulation.setDeviceMetricsOverride', { width: WIDTH, height: HEIGHT, deviceScaleFactor: 1, mobile: false })
  await send('Page.navigate', { url })
  for (let i = 0; i < 200 && !(await run(`return !!document.querySelector('.wall--ready')`)); i++) await sleep(250)
  await sleep(1600)
  // Colours are there, a little faded, as for visitors who prefer less motion. Nothing moves, nothing but the wall is in the picture.
  const total = await run(`const f=__fresco,t=f.dayTuning;t.idle=t.leaves=t.window=t.clouds=0;t.lamp=1;f.pigmentUniforms.forced.value=.78;f.nightUniforms.touch.value=0;f.nightUniforms.drift.value=0;
    document.head.insertAdjacentHTML('beforeend','<style>.home__bar,nuxt-devtools-frame,[id*=devtools]{display:none!important}</style>');
    const v=__wall.viewport;return Math.round(126.2*v.scale)`) // `foot` in wall.config.ts. STARRY NIGHT, off for now: 133.8
  const picture = new Float32Array(WIDTH * total * 3)
  const weight = new Float32Array(total)
  const scale = await run('return __wall.viewport.scale')
  // `share`: how much a row counts, by its distance from the middle of the photograph.
  const strip = async (middle, share) => {
    const at = middle / scale
    // STARRY NIGHT, off for now
    // // Between the sign and the painting a whole evening has to pass.
    // const hour = at < 121 ? Math.max(7, at) : 121 + Math.min(1, (at - 121) / 5.2) * 23
    const hour = Math.max(7, Math.min(121, at))
    const scroll = Math.max(0, Math.min(total - HEIGHT, middle - HEIGHT / 2))
    await run(`__fresco.dayTuning.frozen=${hour};window.scrollTo(0,${scroll});__wall.wake();for(let i=0;i<200&&Math.abs(__wall.options.scroll.y-${scroll})>.3;i++)await new Promise(r=>setTimeout(r,16));await new Promise(r=>setTimeout(r,60))`)
    const { data } = await send('Page.captureScreenshot', { format: 'png' })
    const shot = await sharp(Buffer.from(data, 'base64')).removeAlpha().raw().toBuffer()
    for (let row = 0; row < HEIGHT; row++) {
      const y = row + Math.round(scroll)
      const w = y < total ? share(Math.abs(y - middle)) : 0
      if (w <= 0) continue
      weight[y] += w
      for (let x = 0; x < WIDTH * 3; x++) picture[y * WIDTH * 3 + x] += shot[row * WIDTH * 3 + x] * w
    }
  }
  for (let middle = 0; middle <= total + STEP / 2; middle += STEP) await strip(middle, d => 1 - d / STEP)
  // The lamp stands out so far that neighbouring strips see it from different sides: its outline would be doubled. One
  // photograph straight from the front takes its place.
  const [lamp, radius] = await run('return [-__fresco.lampPlace.y,__fresco.lampPlace.diameter/2]')
  await strip(lamp * scale, d => 80 * Math.max(0, Math.min(1, (2.1 - d / scale / radius) / 0.8)) ** 2)
  const pixels = Buffer.alloc(picture.length)
  for (let y = 0; y < total; y++) for (let x = 0; x < WIDTH * 3; x++) pixels[y * WIDTH * 3 + x] = Math.round(picture[y * WIDTH * 3 + x] / Math.max(weight[y], 1e-6))
  await sharp(pixels, { raw: { width: WIDTH, height: total, channels: 3 } }).webp({ quality: 76, effort: 5 }).toFile(out)
  console.log(out, `${WIDTH}x${total}`, (fs.statSync(out).size / 1e6).toFixed(2), 'MB')
  await send('Browser.close').catch(() => {})
}
finally {
  await Promise.race([new Promise(r => chrome.once('exit', r)), sleep(4000)])
  chrome.kill()
  // Windows lets go of the files a little later. A forgotten folder in the temp directory does no harm.
  try { fs.rmSync(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 300 }) }
  catch { console.warn('left behind:', profile) }
}
