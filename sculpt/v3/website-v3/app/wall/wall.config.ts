import type { MemoryRegion, RegionName } from './wall.types'

/**
 * Every artistic decision of the wall in one place.
 * Lengths are wall units: the wall is 30 units wide, a composition about 15 to 20.
 * Times are seconds until an effect is about 95 % done.
 */
export const wallConfig = {
  assets: {
    path: '/wall/',
    model: { high: 'creative-wall.glb', light: 'creative-wall-light.glb' },
    /** Must match the atlas names in the shader guide. */
    atlases: ['tech_and_interests_a', 'tech_and_interests_b', 'tech_and_interests_c', 'tech_and_interests_d', 'starry_night', 'bare_wall'],
    tennisMask: 'tennis_masks.avif',
    still: 'still.webp',
  },

  /** Height of the wall in wall units, from its top edge to the foot of the night scene. */
  height: 133.8,

  /** Plaster colour of the resting wall. The CSS variable --plaster has to be the same colour. */
  plaster: '#c6c5c2',

  relief: {
    /** Height that remains at rest. The lighting was baked for 0.03: change both or neither. */
    rest: 0.03,
    /** Multiplies the sculpted depth at full height. 1 = as modelled. */
    depth: 1,
    /** A breath of relief on the untouched wall, 0…1, so that it is quiet but not empty. */
    ambient: 0.035,
    /** Exponent on the way up. Above 1 the first touch is gentler. */
    response: 1.15,
    /** The night scene grows out of the plaster instead of starting at a line: upper edge, height of the transition, unevenness. */
    night: { top: -126.1, fade: 3.8, uneven: 2 },
  },

  trail: {
    /** Texels along the longer side of the visible wall. */
    resolution: { high: 320, light: 192 },
    /** Extra wall around the viewport that still remembers, as a share of the viewport. */
    margin: 0.18,
    radius: 3.7,
    /** Radius on touch screens. */
    radiusTouch: 3.4,
    /** Share of the radius that fades out. 1 = no solid core. */
    softness: 0.78,
    /** How far the edge wanders, as a share of the radius. */
    organic: 0.42,
    /** Size of that wandering in wall units. */
    organicScale: 5.5,
    /** Seconds the wall keeps rising after a quick stroke has passed. */
    hold: 0.42,
  },

  geometry: { activation: 0.55, decay: 2.4 },

  memory: {
    /** Relief needed before colour starts to gather, and where it is complete. */
    from: 0.42,
    to: 0.92,
    activation: 0.75,
    decayFast: 2.8,
    decaySlow: 4.6,
    /** How unevenly the pigment returns, 0 = a flat fade. */
    grain: 0.68,
    grainScale: 1.1,
    /** Coloured pieces up to this size, in wall units, regain their colour as a whole. */
    wholePiece: 2.4,
    /**
     * The tennis balls are one mesh, so their outlines are listed here, front ball first: centre and
     * radius in wall units, measured from the middle of the scene. Same numbers as in play3.py × 1.04.
     */
    balls: [
      { x: -1.196, y: -0.78, radius: 1.664 },
      { x: 1.477, y: 0.166, radius: 1.658 },
      { x: -0.021, y: 1.997, radius: 1.39 },
    ],
  },

  lighting: {
    /** 1 = as baked. Lower values lift the shadows, higher ones deepen them. */
    contrast: 1.3,
    intensity: 1,
    /** Differences from flat light below this are smoothed away, see lighting.ts. */
    calm: 0.045,
    /** The darkest a line may be on the resting wall. 1 = no shadows at all. */
    restShade: 0.87,
    /** Tint of the shadows, multiplied in where light is missing. */
    shadowTint: '#e9edf2',
    /** Visible cloudiness of the plaster itself. */
    mottling: 0.022,
    /** Highlight on glass and lenses once their colour is back. */
    gloss: 0.5,
  },

  camera: {
    fov: 22,
    /** Wall units across the viewport, by aspect ratio. In between, values are interpolated. */
    framing: [
      { aspect: 0.45, width: 15.5 },
      { aspect: 0.8, width: 21 },
      { aspect: 1.35, width: 27 },
      { aspect: 1.8, width: 28.6 },
    ],
    /** Where a narrow viewport looks, from the top of the wall to its foot: [y, x]. */
    path: [
      [-5, -5.6], [-12, 6.5], [-18, -5.6], [-28.5, 5.2], [-34, -6], [-45, -5.6], [-51, 6], [-59.5, -7.2], [-64, 5.6],
      [-75, 0], [-87, -4.7], [-93, 7.2], [-105, 0], [-118, 6.4], [-128, 0],
    ] as [number, number][],
    /** Sideways drift of the eye with the pointer, in wall units. The wall plane itself stays put. */
    parallax: 0.7,
    parallaxEase: 0.9,
    /** Strip at the left and right end of the wall that is never shown. */
    inset: 0.35,
  },

  scroll: {
    /** Lenis: share of the remaining distance covered per frame at 60 Hz. Lower = longer glide. */
    lerp: 0.085,
    wheelMultiplier: 0.9,
    touchMultiplier: 1,
    /** Used for jumps to a section. */
    anchorDuration: 1.8,
    /** Speed in viewport heights per second that counts as full velocity. */
    fullVelocity: 2.5,
    /** Extra radius at full velocity, as a share. */
    velocityRadius: 0.12,
    /** Stroke length added in the direction of travel at full velocity, in wall units. */
    velocityStretch: 1.1,
  },

  /** Without a pointer (touch screens) the middle of the view wakes up as the page moves. */
  auto: {
    strength: 0.95,
    /** Size of the waking area, as a share of the view. */
    height: 0.3,
    width: 0.62,
    /** Seconds it stays after scrolling has stopped. */
    linger: 2.2,
    /** Where in the view it sits at the very top and at the foot of the page, 0 = upper edge. In between it is in the middle. */
    atTop: 0.2,
    atFoot: 0.84,
  },

  /** One stroke across the first composition after loading. Any input ends it. */
  intro: {
    delay: 0.5,
    duration: 3.2,
    path: [[-12.5, -8.6], [-8.5, -4.6], [-4.4, -7.8], [1.4, -9.6], [7.4, -5.6], [11.2, -3.2]] as [number, number][],
  },

  quality: {
    maxPixelRatio: { high: 1.75, light: 1.75 },
    minPixelRatio: 0.8,
    /** Frame time in ms above which resolution goes down, and below which it may return. */
    slowFrame: 20,
    fastFrame: 11,
  },
} as const

/** Colours the wall remembers. Change `color` here, no new export needed. */
export const memoryRegions: Record<RegionName, MemoryRegion> = {
  berry: { id: 1, color: [0.70, 0.20, 0.085], roughness: 0.55, persistence: 0.45, threshold: 0.05, strength: 1 },
  crown: { id: 2, color: [0.085, 0.175, 0.070], roughness: 0.60, persistence: 0.35, threshold: 0.12, strength: 1 },
  seed: { id: 3, color: [0.30, 0.030, 0.040], roughness: 0.60, persistence: 0.45, threshold: 0.15, strength: 1 },
  leaf: { id: 4, color: [0.115, 0.20, 0.085], roughness: 0.60, persistence: 0.35, threshold: 0.12, strength: 1 },
  blossom: { id: 5, color: [0.82, 0.76, 0.64], roughness: 0.65, persistence: 0.4, threshold: 0.1, strength: 1 },
  shardBerry: { id: 6, color: [0.70, 0.20, 0.085], roughness: 0.55, persistence: 0.7, threshold: 0.05, strength: 1 },
  shardSeed: { id: 7, color: [0.30, 0.030, 0.040], roughness: 0.60, persistence: 0.7, threshold: 0.15, strength: 1 },
  cord: { id: 8, color: [0.055, 0.085, 0.235], roughness: 0.85, persistence: 1, threshold: 0.15, strength: 1 },
  lens: { id: 9, color: [0.070, 0.030, 0.012], roughness: 0.18, persistence: 0.1, threshold: 0, strength: 1 },
  wire: { id: 10, color: [0.045, 0.036, 0.028], roughness: 0.38, persistence: 0.1, threshold: 0.08, strength: 1 },
  pixel: { id: 11, color: [0.065, 0.235, 0.215], roughness: 0.62, persistence: 0, threshold: 0.02, strength: 1 },
  pixelEye: { id: 12, color: [0.012, 0.020, 0.022], roughness: 0.35, persistence: 0, threshold: 0, strength: 1 },
  pixelBib: { id: 13, color: [0.80, 0.72, 0.56], roughness: 0.62, persistence: 0, threshold: 0.08, strength: 1 },
  glass: { id: 14, color: [0.66, 0.665, 0.70], roughness: 0.22, persistence: 0.45, threshold: 0, strength: 0.75 },
  felt: { id: 15, color: [0.52, 0.70, 0.06], roughness: 0.92, persistence: 0.3, threshold: 0.18, strength: 0.7 },
  seam: { id: 16, color: [0.70, 0.72, 0.62], roughness: 0.75, persistence: 0.3, threshold: 0.18, strength: 0.7 },
}

/** Places the page can link to: wall y of the middle of the view. */
export const wallSections = [
  { id: 'tech', label: 'Tech', y: -17.9 },
  { id: 'interests', label: 'Interests', y: -88 },
  { id: 'night', label: 'Night', y: -127 },
] as const
