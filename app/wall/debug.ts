import type { GUI } from 'lil-gui'
import { registerComparisons } from './compare'
import { airUniforms, dayTuning, lightUniforms, nightUniforms } from './day'
import type { WallEngine } from './engine'
import { lampLook } from './lamp'
import { letterUniforms } from './lettering'
import { surfaceUniforms } from './materials'
import { pigmentTables, pigmentUniforms } from './pigment'
import { plasterUniforms } from './plaster'
import { dayKeys, pigmentRegions, wallConfig } from './wall.config'
import { debugViews } from './wall.types'
import type { DebugView, ShadowMethod } from './wall.types'

const HOURS: Record<string, number> = {
  'follow the page': -1, '07:00 Vue, TypeScript': 7, '09:00 Pinia, companions': 30, '11:00 icons': 47, '13:00 lotus': 74.6,
  '16:00 guitar, tennis': 89.5, '18:30 hat, broken glass': 104.6, '19:07 the branch, 707': 118.5, /* STARRY NIGHT, off for now: 'dusk': 130, '22:00 Starry Night': 144, */
}

/** Art direction panel, development only: open the page with ?debug=true or press Shift + D. */
export async function createDebugPanel(engine: WallEngine): Promise<() => void> {
  const { GUI: Panel } = await import('lil-gui')
  const gui: GUI = new Panel({ title: `The Living Fresco · ${engine.backend} · ${engine.quality}`, width: 320 })
  registerComparisons(engine)
  // Everything here changes uniforms or plain numbers, so one listener is enough to redraw a resting wall.
  gui.onChange(() => engine.wake())
  const mutable = wallConfig as unknown as { pigment: Record<'radius' | 'radiusTouch' | 'haste', number>, camera: { parallax: number } }

  const stats = { hour: '', fps: '', calls: '', triangles: '', resolution: '', shadows: '' }
  const info = gui.addFolder('Now')
  for (const key of Object.keys(stats) as (keyof typeof stats)[]) info.add(stats, key).listen().disable()
  let [drawn, cast] = [engine.drawn, engine.shadows.drawn]
  const timer = setInterval(() => {
    const frames = engine.drawn - drawn
    const { hour } = engine.daylight
    stats.hour = `${Math.floor(hour)}:${String(Math.floor((hour % 1) * 60)).padStart(2, '0')}`
    stats.fps = `${frames * 2} (${engine.resolution.frameTime.toFixed(1)} ms)`
    stats.shadows = `${(engine.shadows.drawn - cast) * 2} per second`
    drawn = engine.drawn
    cast = engine.shadows.drawn
    stats.calls = String(engine.cost.calls)
    stats.triangles = engine.cost.triangles.toLocaleString('en')
    stats.resolution = `${engine.resolution.ratio.toFixed(2)} ×`
  }, 500)

  const view = { view: 'final' as DebugView, shadows: engine.shadows.method, 'plain mesh light': false }
  const show = gui.addFolder('View')
  show.add(view, 'view', [...debugViews]).onChange((v: DebugView) => { surfaceUniforms.view.value = debugViews.indexOf(v) })
  show.add(view, 'shadows', ['height field', 'shadow map', 'eight directions', 'none'] satisfies ShadowMethod[]).onChange((m: ShadowMethod) => engine.shadows.use(m))
  show.add(view, 'plain mesh light').onChange((on: boolean) => { surfaceUniforms.bare.value = on ? 1 : 0 })

  const time = { hour: 'follow the page', place: 0 }
  const day = gui.addFolder('Time and environment')
  const slider = { place: 0 }
  day.add(time, 'hour', Object.keys(HOURS)).name('time of day').onChange((h: string) => { dayTuning.frozen = HOURS[h]!; slider.place = Math.max(0, HOURS[h]!); place.updateDisplay() })
  const place = day.add(slider, 'place', dayKeys[0]!.at, dayKeys.at(-1)!.at, 0.1).name('… or freeze at').onChange((v: number) => { dayTuning.frozen = v })
  day.add({ release: () => { dayTuning.frozen = -1; time.hour = 'follow the page'; day.controllers.forEach(c => c.updateDisplay()); engine.wake() } }, 'release').name('follow the page again')
  day.add(dayTuning, 'leaves', 0, 5, 0.05).name('leaf shadows')
  day.add(dayTuning, 'window', 0, 5, 0.05).name('window frame')
  day.add(dayTuning, 'clouds', 0, 5, 0.05)
  day.add(dayTuning, 'speed', 0, 6, 0.05).name('speed of the air')
  day.add(dayTuning, 'idle', 0, 10, 0.1).name('idle sun (°)')

  const light = gui.addFolder('Light')
  light.add(dayTuning, 'azimuth', -180, 180, 1).name('turn sideways (°)')
  light.add(dayTuning, 'elevation', -20, 45, 0.5).name('raise (°)')
  light.add(dayTuning, 'exposure', 0.3, 2, 0.01)
  light.add(dayTuning, 'sun', 0, 2.5, 0.01).name('direct light')
  light.add(dayTuning, 'sky', 0, 2.5, 0.01).name('ambient light')
  light.add(dayTuning, 'warmth', -1, 1, 0.01)
  light.add(lightUniforms.shadow, 'value', 0, 1, 0.01).name('shadow strength')
  light.add(dayTuning, 'softness', 0.1, 4, 0.05).name('shadow softness')
  light.add(lightUniforms.restraint, 'value', 0, 1.5, 0.01).name('highlight restraint')
  light.add(lightUniforms.wrap, 'value', 0.01, 0.5, 0.01).name('soft terminator')
  light.add(lightUniforms.side, 'value', 0, 1, 0.01).name('window side')
  light.add(lightUniforms.bounce, 'value', 0, 0.3, 0.005).name('light from the floor')
  light.add(lightUniforms.sheen, 'value', 0, 0.4, 0.005).name('sheen')
  light.add(dayTuning, 'cursorAzimuth', 0, 60, 1).name('cursor sideways (°)')
  light.add(dayTuning, 'cursorElevation', 0, 25, 0.5).name('cursor up and down (°)')
  light.add(dayTuning, 'response', 0.05, 1, 0.01).name('cursor response (s)')
  light.add(dayTuning, 'release', 0.2, 5, 0.05).name('return (s)')
  light.add(mutable.camera, 'parallax', 0, 2, 0.05)

  const p = plasterUniforms
  const plaster = gui.addFolder('Plaster').close()
  plaster.addColor({ colour: `#${p.color.value.getHexString()}` }, 'colour').name('base colour').onChange((c: string) => { p.color.value.set(c) })
  plaster.add(p.form, 'value', 0, 2, 0.01).name('sculpted detail')
  plaster.add(p.detail, 'value', 0, 3, 0.01).name('all marks')
  plaster.add(p.trowel, 'value', 0, 3, 0.01).name('macro and medium')
  plaster.add(p.coarse, 'value', 0, 1.5, 0.01).name('coarse grain')
  plaster.add(p.grain, 'value', 0, 1.5, 0.01).name('fine grain')
  plaster.add(p.scale, 'value', 0.4, 3, 0.01).name('texture scale')
  plaster.add(p.roughness, 'value', 0.3, 1, 0.01).name('roughness')
  plaster.add(p.occlusion, 'value', 0, 3, 0.01).name('occlusion')
  plaster.add(p.tone, 'value', 0, 0.3, 0.005).name('tonal variation')

  const a = engine.attention.settings
  const pig = gui.addFolder('Pigment').close()
  const force = { pigment: 'follow the hand', amount: 1 }
  const apply = () => { pigmentUniforms.forced.value = { 'follow the hand': -1, 'none': 0, 'all': 1, 'fixed': force.amount }[force.pigment]! }
  pig.add(force, 'pigment', ['follow the hand', 'none', 'all', 'fixed']).onChange(apply)
  pig.add(force, 'amount', 0, 1, 0.01).onChange(apply)
  pig.add(a.threshold, 'value', 0.02, 1, 0.01).name('threshold (s)')
  pig.add(a.emerge, 'value', 0.05, 2, 0.01).name('restoration (s)')
  pig.add(a.fade, 'value', 0.1, 4, 0.01).name('disappearance (s)')
  pig.add(a.fadeSlow, 'value', 0.1, 6, 0.01).name('disappearance, lingering (s)')
  pig.add(pigmentUniforms.saturation, 'value', 0, 1.6, 0.01).name('saturation')
  pig.add(pigmentUniforms.density, 'value', 0, 1.2, 0.01).name('density')
  pig.add(pigmentUniforms.irregularity, 'value', 0, 1, 0.01).name('irregularity')
  pig.add(mutable.pigment, 'radius', 1, 9, 0.1).name('interaction radius')
  pig.add(mutable.pigment, 'haste', 2, 60, 1).name('haste (units/s)')
  const colours = pig.addFolder('Colours (linear)').close()
  for (const [name, region] of Object.entries(pigmentRegions)) {
    if (name === 'night' || name === 'wash') continue
    const c = pigmentTables.colors.array[region.id] as { x: number, y: number, z: number }
    colours.addColor({ [name]: [c.x, c.y, c.z] }, name).onChange((v: number[]) => { [c.x, c.y, c.z] = v as [number, number, number] })
  }

  const words = gui.addFolder('Words').close()
  words.add(letterUniforms.depth, 'value', 0, 3, 0.01).name('depth of the cut')
  words.add(letterUniforms.bevel, 'value', 0.004, 0.05, 0.001).name('width of its walls (em)')
  words.add(letterUniforms.ink, 'value', 0, 1, 0.01).name('ink')

  const lamp = gui.addFolder('Lamp').close()
  const followed = { page: true, glow: 1 }
  const turn = () => { dayTuning.lamp = followed.page ? -1 : followed.glow }
  lamp.add(followed, 'page').name('follow the page').onChange(turn)
  lamp.add(followed, 'glow', 0, 1, 0.01).name('… or stay at').onChange(turn)
  lamp.add(lampLook.light, 'value', 0, 1.5, 0.01).name('light in the glass')
  lamp.add(lampLook.spill, 'value', 0, 3, 0.01).name('light on the plaster')
  lamp.add(lampLook.mirror, 'value', 0, 3, 0.01).name('mirrored daylight')

  // STARRY NIGHT, off for now
  // const night = gui.addFolder('Night').close()
  // night.add(nightUniforms.starlight, 'value', 0, 3, 0.01).name('starlight')
  // night.add(nightUniforms.drift, 'value', 0, 3, 0.01).name('light along the strokes')

  /** Everything that differs from wall.config.ts, ready to be pasted there. */
  const collect = () => {
    const round = (v: unknown): unknown => typeof v === 'number' ? Number(v.toFixed(4)) : v
    const values = (o: object) => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, round(v)]))
    const uniforms = (o: object) => Object.fromEntries(Object.entries(o).map(([k, u]) => [k, (u as { value: unknown }).value]).filter(([, v]) => typeof v === 'number').map(([k, v]) => [k, round(v)]))
    const { direction: _d, reference: _r, sun: _s, sky: _y, softness: _o, ...constant } = lightUniforms
    return JSON.stringify({
      day: values(dayTuning), light: uniforms(constant), plaster: { color: `#${p.color.value.getHexString()}`, ...uniforms(p) },
      pigment: { ...uniforms(a), ...uniforms(pigmentUniforms), radius: mutable.pigment.radius, haste: mutable.pigment.haste },
      lettering: uniforms({ depth: letterUniforms.depth, bevel: letterUniforms.bevel, ink: letterUniforms.ink }),
      lamp: uniforms(lampLook),
      night: { starlight: nightUniforms.starlight.value, drift: nightUniforms.drift.value }, air: uniforms(airUniforms),
      colours: Object.fromEntries(Object.entries(pigmentRegions).map(([n, r]) => { const c = pigmentTables.colors.array[r.id] as { x: number, y: number, z: number }; return [n, [c.x, c.y, c.z].map(round)] })),
    }, null, 2)
  }
  const copy = gui.add({ async copy() {
    const text = collect()
    console.info(text)
    try { await navigator.clipboard.writeText(text); copy.name('copied') }
    catch { copy.name('see the console') }
    setTimeout(() => copy.name('copy settings'), 1500)
  } }, 'copy').name('copy settings')

  return () => {
    clearInterval(timer)
    gui.destroy()
  }
}
