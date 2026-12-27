/** The parts of the sculpture that can regain pigment. Ids match the `mask` attribute written in Blender. */
export type RegionName =
  | 'berry' | 'crown' | 'seed'
  | 'straw' | 'band' | 'pixel' | 'pixelEye' | 'pixelBib'
  | 'glass' | 'felt' | 'seam' | 'night' | 'wash'

/** A coloured motif: its middle on the wall, and half its size. */
export interface Motif { name: string, x: number, y: number, size: number }

export interface PigmentRegion {
  /** Its colour is simply there: at every hour, with or without a hand. */
  always?: true
  /** Id in the mesh attribute `uv1.x * 16`. Ids from 14 up have no attribute, their surfaces are entirely one region. */
  id: number
  /** Target colour, linear RGB. */
  color: [number, number, number]
  /** Surface roughness once the pigment is back. Low values bring a soft highlight with them. */
  roughness: number
  /** 0 = pigment leaves quickly, 1 = it lingers. */
  persistence: number
  /** How densely the pigment covers at its strongest, 0…1. */
  density: number
}

/** One moment of the day. Colours are linear and multiply the plaster. */
export interface DayKey {
  /** For people only: which hour this is meant to be. */
  hour: number
  /** Distance down the wall, in wall units, at which this moment is reached. Beyond the foot of the wall the night goes on. */
  at: number
  /** Where the sun stands in the plane of the wall, in degrees: 180 = left, 90 = above, 0 = right. */
  azimuth: number
  /** Angle between the light and the plane of the wall. Small angles rake across the surface. */
  elevation: number
  sun: [number, number, number]
  /** Light a bare flat wall receives from the sun, and from the room. Together about 1 at midday. */
  sunPower: number
  sky: [number, number, number]
  skyPower: number
  /** Size of the sun, as the tangent of its radius. Larger = softer shadows. */
  softness: number
  /** Share of the sunlight that unseen leaves and passing clouds may take away. */
  leaves: number
  clouds: number
  /** Speed of everything that moves by itself. 0 = the air stands still. */
  air: number
  /** Pigment that shows without being touched, 0…1. */
  pigment: number
}

/** Everything the page tells the wall. Plain numbers, never reactive: they change every frame. */
export interface ScrollState {
  /** Smoothed scroll position in CSS pixels. The only scroll value the wall uses. */
  y: number
  /** Pixels per second, signed. */
  velocity: number
}

export interface Viewport {
  /** Canvas size in CSS pixels. */
  width: number
  height: number
  /** Wall units visible on the plane z = 0. */
  wallWidth: number
  wallHeight: number
  /** CSS pixels per wall unit. */
  scale: number
}

/** What the page needs to know after a change of size, in CSS pixels. */
export interface WallLayout {
  pageHeight: number
  /** Part of the page that moves the wall. The rest belongs to nightfall. */
  wallHeight: number
  /** One wall unit. */
  unit: number
  /** Where the piece of wall that was in the middle of the view has moved to. */
  scrollY: number
}

export type WallQuality = 'high' | 'light'

export type ShadowMethod = 'height field' | 'shadow map' | 'eight directions' | 'none'

export const debugViews = [
  'final', 'raw geometry', 'surface normals', 'occlusion', 'directional shadows', 'leaves and window', 'light only',
  'material masks', 'pigment field', 'trowel layer', 'grain layer', 'height field',
] as const
export type DebugView = (typeof debugViews)[number]
