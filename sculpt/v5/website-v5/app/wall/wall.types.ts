/** The parts of the sculpture that can regain colour. Ids match the `mask` attribute written in Blender. */
export type RegionName =
  | 'berry' | 'crown' | 'seed' | 'poppy' | 'poppyHeart' | 'shardBerry' | 'shardSeed'
  | 'straw' | 'rear' | 'band' | 'pixel' | 'pixelEye' | 'pixelBib'
  | 'glass' | 'felt' | 'seam' | 'night'

export interface MemoryRegion {
  /** Id in the mesh attribute `uv1.x * 16`. Ids from 14 up have no attribute, their meshes are entirely one region. */
  id: number
  /** Target colour, linear RGB. */
  color: [number, number, number]
  /** Surface roughness once the colour is back. Low values bring a soft highlight with them. */
  roughness: number
  /** 0 = colour leaves with the fast memory channel, 1 = it lingers with the slow one. */
  persistence: number
  /** How much memory is needed before the first pigment shows, 0…1. */
  threshold: number
  /** 0 switches a region off without removing it. */
  strength: number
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

export type WallQuality = 'high' | 'light'

export type DebugView =
  | 'final' | 'trail height' | 'trail memory' | 'trail raw' | 'light only' | 'masks'
  | 'state 0' | 'state 20' | 'state 40' | 'state 60' | 'state 80' | 'state 100'
