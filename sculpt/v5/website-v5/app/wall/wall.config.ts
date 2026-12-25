import type { MemoryRegion, RegionName } from './wall.types'

/**
 * Every artistic decision of the wall in one place.
 * Lengths are wall units: the wall is 30 units wide, a composition about 15 to 20.
 * Times are seconds. `rise`: until 90 % is reached. `fall` and `fade…`: until less than 5 % is left.
 */
export const wallConfig = {
  assets: {
    path: '/wall/',
    model: { high: 'creative-wall.glb', light: 'creative-wall-light.glb' },
    /** Must match the atlas names in the shader guide. */
    atlases: ['tech_and_interests_a', 'tech_and_interests_b', 'tech_and_interests_c', 'tech_and_interests_d', 'starry_night', 'bare_wall', 'coloured_parts'],
    tennisMask: 'tennis_masks.avif',
    /** Marks of the trowel over the whole wall, and a small tile of sand, pits and scratches. */
    strokes: 'plaster_strokes.avif',
    grain: 'plaster_grain.avif',
    /** Front view of the painted night: colour, and in alpha how much paint is there. */
    night: 'starry_night_colour.avif',
    still: 'still.webp',
    /** Step of the common grid the wall panels were exported on, see layout3.py. */
    lattice: 30 / 32767,
  },

  /** Height of the wall in wall units, from its top edge to the foot of the night scene. */
  height: 133.8,

  /** Plaster colour of the resting wall. The CSS variable --plaster has to be the same colour. */
  plaster: '#c6c5c2',

  /** The worked surface of the plaster. 0 = off, 1 = as made. */
  skin: {
    /** Trowel marks on the wall, at rest and where the relief is raised. */
    strokesRest: 0.95,
    strokesRaised: 1.1,
    /** Share of the trowel marks that also runs over the sculptures. */
    strokesOnMotifs: 0.12,
    /** The same for sand and scratches. */
    grainOnMotifs: 0.35,
    /** Sand, pits and scratches. */
    grain: 0.6,
    /** Size of the grain tile in wall units, and of its second, coarser reading. */
    grainSize: 9,
    lumpSize: 15.5,
    /** How much of the grain stays on the other surfaces once they are raised. */
    on: { night: 0.4, accents: 0.3, tennis: 0.35, glass: 0 },
  },

  relief: {
    /** Height that remains at rest. The lighting was baked for 0.03: change both or neither. */
    rest: 0.03,
    /** Multiplies the sculpted depth at full height. 1 = as modelled. */
    depth: 1,
    /** A breath of relief on the untouched wall, 0…1, so that it is quiet but not empty. */
    ambient: 0.035,
    /** Exponent on the way up. Above 1 the first touch is gentler. */
    response: 1,
    /** The night scene grows out of the plaster instead of starting at a line: upper edge, height of the transition, unevenness. */
    night: { top: -126.1, fade: 3.8, uneven: 2 },
  },

  trail: {
    /** Texels along the longer side of the visible wall. */
    resolution: { high: 320, light: 192 },
    /** Extra wall around the viewport that still remembers, as a share of the viewport. */
    margin: 0.18,
    radius: 3.7,
    /** Radius on touch screens. A fingertip covers more wall than a pointer does. */
    radiusTouch: 5.2,
    /** Share of the radius that fades out. 1 = no solid core. */
    softness: 0.78,
    /** How far the edge wanders, as a share of the radius. */
    organic: 0.42,
    /** Size of that wandering in wall units. */
    organicScale: 5.5,
  },

  geometry: { rise: 0.115, fall: 0.8 },

  memory: {
    /** Relief needed before colour starts to gather, and where it is complete. */
    from: 0.25,
    to: 0.8,
    /** How far colour stays behind the relief, on the way in and on the way out. */
    fadeIn: 0.28,
    fadeFast: 1.27,
    fadeSlow: 1.55,
    /** How unevenly the pigment returns, 0 = a flat fade. */
    grain: 0.14,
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
    calm: 0.014,
    /** The darkest a line may be on the resting wall. 1 = no shadows at all. */
    restShade: 0.87,
    /** Tint of the shadows, multiplied in where light is missing. */
    shadowTint: '#e9edf2',
    /** Visible cloudiness of the plaster itself. */
    mottling: 0.05,
    /** Highlight on glass and lenses once their colour is back. */
    gloss: 0.5,
    /** Clear glass: how dark its contours get, and how much light passes through instead of being shaded. */
    glassEdge: 0.62,
    glassClarity: 0.7,
  },

  camera: {
    fov: 22,
    /**
     * Wall units across the viewport, by aspect ratio. In between, values are interpolated.
     * The wall is 30 wide and always seen from its middle: scrolling never moves it sideways.
     */
    framing: [
      { aspect: 0.45, width: 28 },
      { aspect: 1.8, width: 28.6 },
    ],
    /** Sideways drift of the eye with the pointer, in wall units. The wall plane itself stays put. */
    parallax: 0.7,
    parallaxEase: 0.9,
  },

  scroll: {
    /** Lenis: share of the remaining distance covered per frame at 60 Hz. Lower = longer glide. */
    lerp: 0.1,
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
    linger: 0.35,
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
  berry: { id: 1, color: [0.560, 0.030, 0.034], roughness: 0.50, persistence: 0.45, threshold: 0.04, strength: 1 },
  crown: { id: 2, color: [0.090, 0.235, 0.060], roughness: 0.60, persistence: 0.35, threshold: 0.04, strength: 1 },
  seed: { id: 3, color: [0.860, 0.600, 0.230], roughness: 0.60, persistence: 0.45, threshold: 0.04, strength: 1 },
  poppy: { id: 4, color: [0.600, 0.022, 0.016], roughness: 0.62, persistence: 0.55, threshold: 0.03, strength: 1 },
  poppyHeart: { id: 5, color: [0.016, 0.018, 0.022], roughness: 0.70, persistence: 0.55, threshold: 0.03, strength: 1 },
  shardBerry: { id: 6, color: [0.560, 0.030, 0.034], roughness: 0.50, persistence: 0.7, threshold: 0.04, strength: 1 },
  shardSeed: { id: 7, color: [0.860, 0.600, 0.230], roughness: 0.60, persistence: 0.7, threshold: 0.04, strength: 1 },
  straw: { id: 8, color: [0.62, 0.40, 0.165], roughness: 0.85, persistence: 0.5, threshold: 0.03, strength: 1 },
  /** The far side of the print, seen through the glass. */
  rear: { id: 9, color: [0.600, 0.400, 0.385], roughness: 0.55, persistence: 0.4, threshold: 0.04, strength: 0.8 },
  band: { id: 10, color: [0.660, 0.560, 0.400], roughness: 0.88, persistence: 0.5, threshold: 0.03, strength: 1 },
  pixel: { id: 11, color: [0.065, 0.235, 0.215], roughness: 0.62, persistence: 0, threshold: 0.02, strength: 1 },
  pixelEye: { id: 12, color: [0.012, 0.020, 0.022], roughness: 0.35, persistence: 0, threshold: 0, strength: 1 },
  pixelBib: { id: 13, color: [0.80, 0.72, 0.56], roughness: 0.62, persistence: 0, threshold: 0.04, strength: 1 },
  glass: { id: 14, color: [0.55, 0.578, 0.57], roughness: 0.16, persistence: 0.45, threshold: 0, strength: 1 },
  felt: { id: 15, color: [0.52, 0.70, 0.06], roughness: 0.92, persistence: 0.3, threshold: 0.04, strength: 0.7 },
  seam: { id: 16, color: [0.70, 0.72, 0.62], roughness: 0.75, persistence: 0.3, threshold: 0.04, strength: 0.7 },
  /** The painted night. Its colours come from a picture, so the one given here is not used. */
  night: { id: 17, color: [0.1, 0.2, 0.5], roughness: 0.9, persistence: 0.65, threshold: 0.03, strength: 1 },
}

/** Places the page can link to: wall y of the middle of the view. */
export const wallSections = [
  { id: 'tech', label: 'Tech', y: -17.9 },
  { id: 'interests', label: 'Interests', y: -88 },
  { id: 'night', label: 'Night', y: -127 },
] as const
