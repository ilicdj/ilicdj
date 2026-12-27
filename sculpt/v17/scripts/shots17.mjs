// node shots17.mjs <url> <out dir> [names, comma separated]     needs the development server and Google Chrome
// The bench on the page: the same views before and after a change, with wind, clouds and idle movement held still so that only the sculpture can differ.
import { spawn } from 'node:child_process'
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import sharp from 'sharp'

const [url, out, only = ''] = process.argv.slice(2)
const PORT = Number(process.env.PORT ?? 9451), CHROME = process.env.CHROME ?? 'C:/Program Files/Google/Chrome/Application/chrome.exe'
const PLACE = [-8.6, 1.4, -110.4, -104.4]                       // glass and free place: left, right, foot, top on the wall
const VIEWS = [
  { name: 'desktop', w: 1440, h: 810, k: 1, q: 'high', y: -104.5 },
  { name: 'close', w: 1896, h: 900, k: 2, q: 'high', y: -106.5, clip: PLACE },
  { name: 'light', w: 1896, h: 900, k: 2, q: 'light', y: -106.5, clip: PLACE },
  { name: 'phone', w: 390, h: 844, k: 2, q: 'light', y: -104.5 },
  { name: 'hover', w: 1896, h: 900, k: 2, q: 'high', y: -106.5, clip: PLACE, hand: true },
].filter(v => !only || only.split(',').includes(v.name))
const sleep = ms => new Promise(r => setTimeout(r, ms))
fs.mkdirSync(out, { recursive: true })
const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'fresco-shots-'))
const chrome = spawn(CHROME, ['--headless=new', `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`, '--no-first-run', '--enable-unsafe-webgpu', '--hide-scrollbars', 'about:blank'], { stdio: 'ignore' })
try {
  let tab
  for (let i = 0; i < 60 && !tab; i++) { await sleep(250); tab = await fetch(`http://127.0.0.1:${PORT}/json/new?about:blank`, { method: 'PUT' }).then(r => r.json()).catch(() => null) }
  const ws = new WebSocket(tab.webSocketDebuggerUrl)
  await new Promise((r) => { ws.onopen = r })
  let id = 0
  const waiting = new Map()
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id) { waiting.get(d.id)(d); waiting.delete(d.id) } else if (d.method === 'Runtime.exceptionThrown' || (d.method === 'Runtime.consoleAPICalled' && d.params.type === 'error')) console.log('PAGE', JSON.stringify(d.params.exceptionDetails?.exception?.description ?? d.params.args?.map(a => a.value ?? a.description)).slice(0, 300)) }
  const send = (method, params = {}) => new Promise((r) => { waiting.set(++id, d => r(d.result ?? {})); ws.send(JSON.stringify({ id, method, params })) })
  const run = async code => (await send('Runtime.evaluate', { expression: `(async()=>{${code}})()`, awaitPromise: true, returnByValue: true })).result?.value
  await send('Runtime.enable')
  const shoot = async (name, clip, k) => { const { data } = await send('Page.captureScreenshot', { format: 'png' }); let s = sharp(Buffer.from(data, 'base64')); if (clip) s = s.extract(Object.fromEntries(Object.entries(clip).map(([q, n]) => [q, Math.round(n * k)]))); await s.png().toFile(path.join(out, name + '.png')); console.log('shot', name) }
  let last = ''
  for (const v of VIEWS) {
    await send('Emulation.setDeviceMetricsOverride', { width: v.w, height: v.h, deviceScaleFactor: v.k, mobile: v.w < 500 })
    await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: 5, y: 5 })
    if (last !== v.q) {
      last = v.q
      await send('Page.navigate', { url: `${url}?quality=${v.q}` })
      for (let i = 0; i < 240 && !(await run(`return !!document.querySelector('.wall--ready')&&!!window.__wall`)); i++) await sleep(250)
      await run(`const t=__fresco.dayTuning;t.idle=t.leaves=t.window=t.clouds=0;document.head.insertAdjacentHTML('beforeend','<style>nuxt-devtools-frame,[id*=devtools]{display:none!important}</style>')`)
    }
    await sleep(600)
    const V = await run(`const v=__wall.viewport;const y=(${-v.y}-v.wallHeight/2)*v.scale;window.scrollTo(0,y);__wall.wake?.();for(let i=0;i<300&&Math.abs(__wall.options.scroll.y-y)>.3;i++)await new Promise(r=>setTimeout(r,16));await new Promise(r=>setTimeout(r,1500));return{s:v.scale,w:v.width,h:v.height,y:window.scrollY}`)
    const sx = x => V.w / 2 + x * V.s, sy = y => V.h / 2 + (v.y - y) * V.s, clip = v.clip && { left: Math.round(sx(v.clip[0])), top: Math.round(sy(v.clip[3])), width: Math.round((v.clip[1] - v.clip[0]) * V.s), height: Math.round((v.clip[3] - v.clip[2]) * V.s) }
    if (!v.hand) { await shoot(v.name, clip, v.k); continue }
    await shoot('hover_1_rest', clip, v.k)
    for (let i = 0; i < 150; i++) { const a = i / 150 * Math.PI * 6; await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: sx(-5.2 + 2.2 * Math.cos(a)), y: sy(-108.3 + 1.0 * Math.sin(a * .7)) }); await sleep(30) }
    await shoot('hover_2_hand', clip, v.k)
    await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x: 3, y: 3 }); await run(`document.documentElement.dispatchEvent(new PointerEvent('pointerleave'))`); await sleep(9000); await shoot('hover_3_after', clip, v.k)
  }
  await send('Browser.close').catch(() => {})
}
finally {
  await Promise.race([new Promise(r => chrome.once('exit', r)), sleep(4000)]); chrome.kill()
  try { fs.rmSync(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 300 }) }
  catch { console.warn('left behind:', profile) }
}
