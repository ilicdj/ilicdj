import type { GUI } from 'lil-gui'
import { reliefUniforms } from './deformation'
import type { WallEngine } from './engine'
import { lightingUniforms } from './lighting'
import { surfaceUniforms } from './materials'
import { skinUniforms } from './skin'
import { memoryTables, memoryUniforms } from './memory'
import { memoryRegions, wallConfig } from './wall.config'
import type { DebugView } from './wall.types'

const VIEWS: DebugView[] = ['final', 'trail height', 'trail memory', 'trail raw', 'light only', 'masks', 'state 0', 'state 20', 'state 40', 'state 60', 'state 80', 'state 100']

/** Tuning panel, development only: open the page with ?debug=true or press Shift + D. */
export async function createDebugPanel(engine: WallEngine): Promise<() => void> {
  const { GUI: Panel } = await import('lil-gui')
  const gui: GUI = new Panel({ title: `Creative wall · ${engine.backend}` })
  const wake = () => engine.wake()
  // Everything here changes uniforms, so one listener is enough to redraw a sleeping wall.
  gui.onChange(wake)

  const stats = { fps: '', calls: '', triangles: '', resolution: '' }
  const info = gui.addFolder('Performance')
  for (const key of ['fps', 'calls', 'triangles', 'resolution'] as const) info.add(stats, key).listen().disable()
  let drawn = engine.drawn
  const timer = setInterval(() => {
    const frames = engine.drawn - drawn
    drawn = engine.drawn
    stats.fps = frames ? `${frames * 2} (${engine.resolution.frameTime.toFixed(1)} ms)` : 'asleep'
    stats.calls = String(engine.cost.calls)
    stats.triangles = engine.cost.triangles.toLocaleString('en')
    stats.resolution = `${engine.resolution.ratio.toFixed(2)} ×`
  }, 500)

  const view = { view: 'final' as DebugView, relief: 'follow pointer', height: 1, colour: 'follow pointer', memory: 1 }
  const show = gui.addFolder('View')
  show.add(view, 'view', VIEWS).onChange((v: DebugView) => { surfaceUniforms.view.value = VIEWS.indexOf(v) })
  const force = () => {
    engine.force(
      { 'follow pointer': -1, 'resting': 0, 'raised': 1, 'fixed height': view.height }[view.relief]!,
      { 'follow pointer': -1, 'none': 0, 'all': 1, 'fixed': view.memory }[view.colour]!,
    )
  }
  show.add(view, 'relief', ['follow pointer', 'resting', 'raised', 'fixed height']).onChange(force)
  show.add(view, 'height', 0, 1, 0.01).onChange(force)
  show.add(view, 'colour', ['follow pointer', 'none', 'all', 'fixed']).onChange(force)
  show.add(view, 'memory', 0, 1, 0.01).onChange(force)
  show.add({ deformation: true }, 'deformation').onChange((on: boolean) => { reliefUniforms.enabled.value = on ? 1 : 0 })
  show.add({ colourRestoration: true }, 'colourRestoration').onChange((on: boolean) => { memoryUniforms.enabled.value = on ? 1 : 0 })

  const relief = gui.addFolder('Relief').close()
  relief.add(reliefUniforms.depth, 'value', 0, 1.5, 0.01).name('depth')
  relief.add(reliefUniforms.rest, 'value', 0, 0.2, 0.005).name('rest')
  relief.add(reliefUniforms.ambient, 'value', 0, 0.3, 0.005).name('ambient')
  relief.add(reliefUniforms.response, 'value', 0.5, 3, 0.05).name('response')

  const t = engine.trail.settings
  const mutable = wallConfig as unknown as { trail: { radius: number }, camera: { parallax: number } }
  const trail = gui.addFolder('Trail').close()
  trail.add(mutable.trail, 'radius', 1, 9, 0.1)
  trail.add(t.softness, 'value', 0.1, 1, 0.01).name('softness')
  trail.add(t.organic, 'value', 0, 1, 0.01).name('organic edge')
  trail.add(t.rise, 'value', 0.03, 1, 0.005).name('rise (s)')
  trail.add(t.fall, 'value', 0.2, 4, 0.05).name('fall (s)')
  trail.add(t.fadeIn, 'value', 0.03, 1.5, 0.01).name('colour in (s)')
  trail.add(t.fadeFast, 'value', 0.2, 5, 0.05).name('colour out, fast (s)')
  trail.add(t.fadeSlow, 'value', 0.2, 6, 0.05).name('colour out, slow (s)')

  const surface = gui.addFolder('Surface').close()
  surface.add(skinUniforms.rest, 'value', 0, 2, 0.01).name('trowel marks, resting')
  surface.add(skinUniforms.raised, 'value', 0, 2, 0.01).name('trowel marks, raised')
  surface.add(skinUniforms.grain, 'value', 0, 2, 0.01).name('sand and pits')
  surface.addColor({ plaster: `#${surfaceUniforms.plaster.value.getHexString()}` }, 'plaster').onChange((c: string) => { surfaceUniforms.plaster.value.set(c) })
  surface.add(lightingUniforms.contrast, 'value', 0.3, 2, 0.01).name('light contrast')
  surface.add(lightingUniforms.intensity, 'value', 0.5, 1.5, 0.01).name('light intensity')
  surface.add(surfaceUniforms.mottling, 'value', 0, 0.2, 0.002).name('plaster clouds')
  surface.add(surfaceUniforms.gloss, 'value', 0, 2, 0.05).name('gloss')
  surface.add(surfaceUniforms.glassEdge, 'value', 0, 1, 0.01).name('glass contours')
  surface.add(surfaceUniforms.glassClarity, 'value', 0, 1, 0.01).name('glass clarity')
  surface.add(memoryUniforms.grain, 'value', 0, 0.95, 0.01).name('pigment grain')
  surface.add(mutable.camera, 'parallax', 0, 3, 0.05)

  const colours = gui.addFolder('Colours (linear)').close()
  for (const [name, region] of Object.entries(memoryRegions)) {
    const c = memoryTables.colors.array[region.id] as { x: number, y: number, z: number }
    colours.addColor({ [name]: [c.x, c.y, c.z] }, name).onChange((v: number[]) => { [c.x, c.y, c.z] = v as [number, number, number] })
  }

  return () => {
    clearInterval(timer)
    gui.destroy()
  }
}
