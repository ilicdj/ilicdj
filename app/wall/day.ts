import { Color, Vector3 } from 'three/webgpu'
import { uniform } from 'three/tsl'
import { dayKeys, wallConfig } from './wall.config'
import type { DayKey } from './wall.types'

const RAD = Math.PI / 180
const { light } = wallConfig

/** The light of the moment. Shared by all materials and by the shadow field. */
export const lightUniforms = {
  /** Direction towards the sun, unit length: x right, y up, z out of the wall. */
  direction: uniform(new Vector3(0, 0.8, 0.6)),
  /** Light on a flat wall is measured against this, so that a lower sun rakes more without getting darker. */
  reference: uniform(0.5),
  sun: uniform(new Vector3(1, 1, 1)),
  sky: uniform(new Vector3(1, 1, 1)),
  /** Tangent of the sun's radius. */
  softness: uniform(0.07),
  shadow: uniform(light.shadow),
  restraint: uniform(light.restraint),
  wrap: uniform(light.wrap),
  side: uniform(light.side),
  bounce: uniform(light.bounce),
  sheen: uniform(light.sheen),
  /** Strength of all marks in the plaster at this height of the sun, 1 at mid-morning. */
  marks: uniform(1),
}

/** The unseen garden. Written by the environment, read by the shadow field. */
export const airUniforms = {
  leaves: uniform(0),
  window: uniform(0),
  clouds: uniform(0),
  /** Clocks that run at the speed of the air. They stand still when it does. */
  wind: uniform(0),
  drift: uniform(0),
}

/** How far the painted night has come, 0…1: its blue, and its lights. */
export const nightUniforms = {
  blue: uniform(0),
  stars: uniform(0),
  clock: uniform(0),
  /** Whether a hand can wake the painting before its time. */
  touch: uniform(1),
  starlight: uniform(wallConfig.night.starlight),
  drift: uniform(wallConfig.night.drift),
  gloss: uniform(wallConfig.night.gloss),
}

/** How far the lamp beside the guitar has been turned up, 0…1. The same number lights its glass and the plaster around it. */
export const lampUniforms = { glow: uniform(0) }

/** Tunable while running, see debug.ts. */
export const dayTuning = {
  exposure: light.exposure as number,
  sun: light.sun as number,
  sky: light.sky as number,
  warmth: light.warmth as number,
  softness: light.softness as number,
  /** Turns the whole light, in degrees. */
  azimuth: 0,
  elevation: 0,
  leaves: wallConfig.environment.leaves as number,
  window: wallConfig.environment.window as number,
  clouds: wallConfig.environment.clouds as number,
  speed: wallConfig.environment.speed as number,
  idle: wallConfig.environment.idle as number,
  cursorAzimuth: wallConfig.cursor.azimuth as number,
  cursorElevation: wallConfig.cursor.elevation as number,
  response: wallConfig.cursor.response as number,
  release: wallConfig.cursor.release as number,
  /** Distance down the wall to stay at, or −1 to follow the page. */
  frozen: -1,
  /** The lamp: 0…1, or −1 to follow the page. */
  lamp: -1,
}

type Channel = 'hour' | 'azimuth' | 'elevation' | 'sunPower' | 'skyPower' | 'softness' | 'leaves' | 'clouds' | 'air' | 'pigment' | 'r' | 'g' | 'b' | 'sr' | 'sg' | 'sb'
const CHANNELS: Channel[] = ['hour', 'azimuth', 'elevation', 'sunPower', 'skyPower', 'softness', 'leaves', 'clouds', 'air', 'pigment', 'r', 'g', 'b', 'sr', 'sg', 'sb']

/** Smooth curves through the keys that never overshoot them (Fritsch–Carlson). */
class Curves {
  private x: number[]
  private values: number[][]
  private slopes: number[][]

  constructor(keys: DayKey[]) {
    this.x = keys.map(k => k.at)
    const flat = keys.map((k): Record<Channel, number> => ({ ...k, r: k.sun[0], g: k.sun[1], b: k.sun[2], sr: k.sky[0], sg: k.sky[1], sb: k.sky[2] }))
    this.values = CHANNELS.map(c => flat.map(k => k[c]))
    this.slopes = this.values.map((v) => {
      const n = v.length
      const d = Array.from({ length: n - 1 }, (_, i) => (v[i + 1]! - v[i]!) / (this.x[i + 1]! - this.x[i]!))
      return v.map((_, i) => {
        if (i === 0 || i === n - 1) return 0
        const [a, b] = [d[i - 1]!, d[i]!]
        if (a * b <= 0) return 0
        const [h0, h1] = [this.x[i]! - this.x[i - 1]!, this.x[i + 1]! - this.x[i]!]
        const [w0, w1] = [2 * h1 + h0, h1 + 2 * h0]
        return (w0 + w1) / (w0 / a + w1 / b)
      })
    })
  }

  /** Writes all channels at `at` into `out`. No objects are made: this runs every frame. */
  read(at: number, out: Record<Channel, number>) {
    const { x } = this
    const last = x.length - 1
    const p = Math.max(x[0]!, Math.min(x[last]!, at))
    let i = 0
    while (i < last - 1 && p > x[i + 1]!) i++
    const h = x[i + 1]! - x[i]!
    const t = (p - x[i]!) / h
    const t2 = t * t
    const t3 = t2 * t
    for (let c = 0; c < CHANNELS.length; c++) {
      const v = this.values[c]!
      const m = this.slopes[c]!
      out[CHANNELS[c]!] = (2 * t3 - 3 * t2 + 1) * v[i]! + (t3 - 2 * t2 + t) * h * m[i]! + (3 * t2 - 2 * t3) * v[i + 1]! + (t3 - t2) * h * m[i + 1]!
    }
  }
}

/** A value with weight: follows its target without ever swinging past it (critically damped). */
class Damped {
  value = 0
  private speed = 0
  step(target: number, seconds: number, delta: number) {
    const omega = 4.74 / Math.max(seconds, 0.01)
    const offset = this.value - target
    const push = (this.speed + omega * offset) * delta
    const damp = Math.exp(-omega * delta)
    this.value = target + (offset + push) * damp
    this.speed = (this.speed - omega * push) * damp
  }
}

const step = (a: number, b: number, x: number) => {
  const t = Math.max(0, Math.min(1, (x - a) / (b - a)))
  return t * t * (3 - 2 * t)
}

/**
 * The passage of time, and the visitor's hand on the sun.
 * Everything is worked out on the CPU once per frame and handed to the GPU as a few uniforms.
 */
export class Daylight {
  /** The hour as a number, for the debug panel. */
  hour = 7
  /** Brightness of the bare wall, 0…1 linear. The page chooses the colour of its text by it. */
  wall = 0.6
  /** Pigment that shows by itself. */
  pigment = 0
  /** Colour of the bare wall in this light, linear, and where the sun stands. For things on the page made of the same plaster. */
  get bare(): [number, number, number] {
    const { sun, sky } = lightUniforms
    const { r, g, b } = this.plaster
    return [r * (sun.value.x + sky.value.x), g * (sun.value.y + sky.value.y), b * (sun.value.z + sky.value.z)]
  }

  get fromLeft() {
    return lightUniforms.direction.value.x < 0
  }

  /** Speed of the air right now. */
  air = 1
  private curves = new Curves(dayKeys)
  private now = Object.fromEntries(CHANNELS.map(c => [c, 0])) as Record<Channel, number>
  private x = new Damped()
  private y = new Damped()
  private clock = 0
  private plaster = new Color(wallConfig.plaster.color)

  /**
   * `at`: distance down the wall. `handX`, `handY`: −1…1 from the middle of the view, or 0 without a hand.
   * `present`: whether there is a hand. `still`: no movement of its own, for reduced motion.
   */
  update(at: number, handX: number, handY: number, present: boolean, reach: number, still: boolean, delta: number) {
    const t = dayTuning
    const n = this.now
    const place = t.frozen >= 0 ? t.frozen : at
    this.curves.read(place, n)
    this.hour = n.hour
    this.air = n.air
    this.pigment = n.pigment

    const time = still ? 0 : delta * t.speed * n.air
    this.clock += time
    airUniforms.wind.value += time
    airUniforms.drift.value += time
    if (!still) nightUniforms.clock.value += delta

    const seconds = present ? t.response : t.release
    this.x.step(present ? handX * reach : 0, seconds, delta)
    this.y.step(present ? handY * reach : 0, seconds, delta)

    // Two slow swings whose periods never line up.
    const c = this.clock
    const idle = still ? 0 : t.idle * Math.min(1, n.air * 1.4)
    const swayA = (Math.sin(c * 0.171) * 0.62 + Math.sin(c * 0.103 + 1.9) * 0.38) * idle
    const swayE = Math.sin(c * 0.127 + 0.7) * idle * 0.28

    const base = Math.max(8, Math.min(80, n.elevation + t.elevation))
    const azimuth = (Math.max(-4, Math.min(184, n.azimuth + t.azimuth - this.x.value * t.cursorAzimuth)) + swayA) * RAD
    const elevation = Math.max(8.5, Math.min(80, base + this.y.value * t.cursorElevation + swayE)) * RAD
    const u = lightUniforms
    u.direction.value.set(Math.cos(azimuth) * Math.cos(elevation), Math.sin(azimuth) * Math.cos(elevation), Math.sin(elevation))
    const steady = wallConfig.cursor.steady
    u.reference.value = Math.sin(base * RAD) * (1 - steady) + Math.sin(elevation) * steady

    u.marks.value = Math.min(1, u.direction.value.z / 0.44) ** wallConfig.plaster.calm

    // A cloud is a slow, rare thing: only the crests of the wave dim the sun.
    const cloud = still ? 0 : step(0.25, 0.95, Math.sin(c * 0.083 + 0.4) * 0.6 + Math.sin(c * 0.0497 + 2.2) * 0.5)
    const warm = t.warmth
    const power = n.sunPower * t.sun * t.exposure * (1 - cloud * n.clouds * t.clouds * 0.8)
    const fill = n.skyPower * t.sky * t.exposure
    u.sun.value.set(n.r * (1 + 0.18 * warm), n.g, n.b * (1 - 0.3 * warm)).multiplyScalar(power)
    u.sky.value.set(n.sr * (1 + 0.1 * warm), n.sg, n.sb * (1 - 0.15 * warm)).multiplyScalar(fill)
    u.softness.value = n.softness * t.softness
    airUniforms.leaves.value = n.leaves * t.leaves
    airUniforms.window.value = n.leaves * 0.7 * t.window
    airUniforms.clouds.value = n.clouds * t.clouds

    // STARRY NIGHT, off for now
    // const { blue, stars } = wallConfig.night
    // nightUniforms.blue.value = step(blue[0], blue[1], place)
    // nightUniforms.stars.value = step(stars[0], stars[1], place)
    // Straight from the place, without any memory: scrolling back, reloading or jumping here always finds the same light.
    const [first, full] = wallConfig.lamp.warms
    lampUniforms.glow.value = t.lamp >= 0 ? t.lamp : step(first, full, place)
    this.wall = this.plaster.g * (n.g * power + n.sg * fill)
  }
}
