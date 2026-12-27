import type { DayKey, Motif, PigmentRegion, RegionName } from './wall.types'

/**
 * Every artistic decision of The Living Fresco in one place.
 * Lengths are wall units: the wall is 30 units wide, a composition about 15 to 20.
 * Angles are degrees. Times are seconds, until about 95 % of a change is done.
 */
export const wallConfig = {
  assets: {
    path: '/wall/',
    model: { high: 'creative-wall.glb', light: 'creative-wall-light.glb' },
    /** Front views of the sculpture, made by sculpt/fresco/scripts. The light versions end in @half. */
    form: ['fresco_form_1', 'fresco_form_2' /* STARRY NIGHT, off for now: , 'fresco_form_night' */],
    trowel: 'fresco_trowel',
    grain: 'fresco_grain',
    accents: 'fresco_accents',
    pigment: 'fresco_pigment',
    // STARRY NIGHT, off for now
    // nightStrokes: 'fresco_night_strokes',
    // nightColour: 'starry_night_colour',
    tennisMask: 'tennis_masks',
    still: 'still.webp',
    /** What has to be downloaded, in kB and rounded down. Only paces the loader, so it need not be exact. Files not listed are small. */
    sizes: {
      high: { 'creative-wall.glb': 4000, 'fresco_form_1': 1600, 'fresco_form_2': 760, 'fresco_form_night': 920, 'fresco_trowel': 1230, 'fresco_grain': 800, 'fresco_night_strokes': 430, 'starry_night_colour': 400 },
      light: { 'creative-wall-light.glb': 2700, 'fresco_form_1': 580, 'fresco_form_2': 290, 'fresco_form_night': 330, 'fresco_trowel': 210, 'fresco_grain': 800, 'fresco_night_strokes': 150, 'starry_night_colour': 400 },
    },
    /** Step of the common grid the wall panels were exported on, see layout3.py. */
    lattice: 30 / 32767,
  },

  /** Where the front views lie on the wall, measured downwards from its top edge. Must match craft.py. */
  frame: {
    width: 30,
    height: 133.8,
    /**
     * Where the page stops. STARRY NIGHT, off for now: the wall ends with the plaster above the painting. With it: 133.79. A smaller number ends the page sooner.
     * The same number stands in the style sheets of CreativeWall.vue and WallInscriptions.vue, and in still.mjs.
     */
    foot: 126.2,
    forms: [{ top: 0, height: 69 }, { top: 69, height: 57.5 }, { top: 126, height: 749 / 96 }],
    trowelHeight: 126.5,
    grainSize: 8,
    /** Two pictures in one texture: left, top, width and height on the wall, and the first row in pixels. */
    accents: [{ x: -10.05, y: 103.1, w: 20.5, h: 7.7, row: 0 }, { x: 0.6, y: 26.4, w: 3.6, h: 4, row: 497 }],
    accentsPixels: { width: 1312, height: 753, perUnit: 64 },
    /** The painted night: upper edge and height. */
    night: { top: 126.212, height: 7.576 },
  },

  plaster: {
    /** Lime plaster under neutral light. The CSS variable --plaster is this colour in the morning. */
    color: '#d8d1c7',
    /** Trowel marks, scraping and broad swellings. */
    trowel: 0.88,
    /** Share of the trowel marks that also runs over the sculptures. */
    trowelOnMotifs: 0.1,
    /** Sand, pores and scratches, and a second, coarser reading of the same tile. */
    grain: 0.34,
    coarse: 0.3,
    /** Share of the grain that lies on the sculptures. */
    grainOnMotifs: 0.42,
    /** Strength of the sculpture's own fine relief: feathers, bark, veins, strokes. */
    form: 1.12,
    /** Multiplies the size of the grain tile. */
    scale: 1,
    roughness: 0.86,
    /** Under a very low sun every mark of the trowel would shout. 0 = let it, 1 = keep them as calm as at noon. */
    calm: 0.55,
    /** How visibly worn places and hollows differ in tone. */
    tone: 0.075,
    /** How deep recesses get under the even light of the room. */
    occlusion: 1.25,
  },

  light: {
    /** Lifts or lowers everything. */
    exposure: 1.1,
    sun: 1,
    sky: 1,
    /** −1 cooler … 1 warmer than the hour suggests. */
    warmth: 0,
    /** How much of the sun a cast shadow takes away. */
    shadow: 0.9,
    /** Multiplies the softness of the hour. */
    softness: 1.35,
    /** Slopes that face a raking sun receive several times the light of the flat wall. Higher = held back more. */
    restraint: 0.36,
    /** Softens the line where a form turns away from the sun. */
    wrap: 0.1,
    /** Even light comes more from the side of the window. */
    side: 0.34,
    /** Light the floor throws back from below. */
    bounce: 0.055,
    /** Broad sheen at grazing angles. */
    sheen: 0.05,
  },

  /** The visitor's hand on the sun. */
  cursor: {
    /** Degrees at the edges of the view. */
    azimuth: 26,
    elevation: 9,
    /** Following the hand, and finding back to the hour once it has left. */
    response: 0.24,
    release: 2,
    /** Share of a change in elevation that is evened out, so that the wall does not flicker in brightness. */
    steady: 0.8,
    /** Touch screens: a finger scrolls as well, so it moves the light less. */
    touch: 0.6,
  },

  /** What is never seen: a window, a garden, weather. All shares of the direct light only. */
  environment: {
    leaves: 1,
    window: 1,
    clouds: 1,
    /** Multiplies the speed of leaves, clouds and the idle sun. */
    speed: 1,
    /** Degrees the sun wanders by itself. */
    idle: 2.4,
    /** Distance of the leaves from the wall. The further, the more their shadow travels with the sun. */
    distance: 2.6,
  },

  shadows: {
    /** Texels per wall unit of the height field, of the shadow field, and steps towards the sun. */
    height: { high: 36, light: 20 },
    field: { high: 44, light: 22 },
    steps: { high: 22, light: 12 },
    /** The tallest form on the wall, and the longest shadow that is followed. */
    tallest: 2.72,
    reach: 10,
    /** Glass lets most of the light through. */
    glass: 0.42,
  },

  pigment: {
    /** Time a place has to be looked at before anything happens. */
    threshold: 0.04,
    emerge: 0.25,
    fade: 0.95,
    /** The same for regions that linger. */
    fadeSlow: 1.7,
    radius: 3.5,
    radiusTouch: 4.6,
    /** Share of the radius that fades out, and how far the edge wanders. */
    softness: 0.9,
    organic: 0.5,
    organicScale: 5.5,
    /** Wall units per second at which a passing hand counts half. */
    haste: 17,
    /** 0 = an even wash, 1 = pigment gathers in hollows and tool marks first. */
    irregularity: 0.78,
    saturation: 1,
    density: 1,
    /** What a century does to the colours of logos and plants: share of their colour and of their brightness that is left. */
    aged: { saturation: 0.82, brightness: 0.9 },
    /** Coloured pieces up to this size regain their pigment as a whole. */
    wholePiece: 1.3,
    /** Texels along the longer side of the visible wall. */
    resolution: { high: 256, light: 160 },
    margin: 0.18,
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

  /** Colour that wanders over the motifs in view by itself, see drift.ts. */
  drift: {
    /** How many motifs may show colour at the same time. 0 = only the hand brings colour. */
    patches: 2,
    /** Time a patch takes to cross its motif, coming and going included. */
    seconds: 6.5,
    /** Shortest time between two patches setting out, and how long a motif rests before its next turn. */
    gap: 2.4,
    rest: 9,
    /** Radius of a patch in half sizes of its motif, and how far the colour comes at most, 1 = all of it. */
    reach: 1.3,
    strength: 0.62,
    /** How fast the outline of the patches flows, in wall units per second. */
    flow: 0.35,
  },

  /**
   * The orange glass lamp between guitar and tennis balls, IKEA VARMBLIXT. Place and size are those of its mesh:
   * change them in sculpt/v13/scripts/lamp13.py as well, and make the model again.
   */
  lamp: {
    x: 0,
    y: -91.4,
    diameter: 4.4,
    /** Distances (see DayKey.at) between which it is turned up: at its first glimpse, and shortly before it reaches the middle. */
    warms: [84.2, 90.6],
    /** Light from inside the glass, light on the plaster, and daylight mirrored in the glass. */
    light: 0.62,
    spill: 0.46,
    mirror: 1,
    /** How far its light goes on the plaster, in radii of the lamp from its middle. Half of it is gone long before. */
    reach: 2.7,
  },

  /** The broken strawberry glass on the bench, while it has no colour. Its shape is made in sculpt/v15/scripts. */
  glass: {
    /** What is left of the light in the thickest part of its foot: red, green, blue. */
    tone: [0.72, 0.755, 0.735],
    /** Light on the old lip, and on fresh breaks that face the sun. */
    lip: 0.24,
    glint: 0.3,
  },

  /** Words cut into the wall. What they say and where they stand is in app/content/inscriptions.ts. */
  lettering: {
    /** Slope of the walls of a cut, 1 = 45 degrees, and their width in em. */
    depth: 1.5,
    bevel: 0.026,
    /** Incisa is cut, Mano is written: its pen has hardly left a groove. */
    share: { incisa: 1, mano: 0.34 },
    /** Umber in the cuts, iron oxide from the pen. Dark enough to be read in any shadow of the day. */
    colours: { incisa: '#1f1b17', mano: '#5f160a' },
    ink: 0.97,
    /** Thin pen strokes gain this share of a pixel on each side, or a coarse screen would wash them out. */
    weight: { incisa: 0.06, mano: 0.27 },
    /** After sunset the same letters are pale and give a little light of their own. */
    pale: { incisa: '#fffcf4', mano: '#fff9ea' },
    /**
     * Brightness of the wall between which they change. Around this shade of grey neither dark nor pale letters are easy to
     * read, so they must not linger: the ink has become almost black by then (`dusk`), the change runs through each row
     * within a few pixels of scrolling, and pale letters shade the plaster right beside them (`halo`). As the night grows
     * darker they need that less and less, until almost nothing of it is left at the second brightness of `calm`.
     */
    turn: [0.189, 0.183],
    dusk: [0.4, 0.22],
    halo: 0.5,
    calm: [0.176, 0.15],
  },

  night: {
    /** Page added below the wall, in view heights. The wall stands still there while night falls. */
    dwell: 1.15,
    /** Distances (see DayKey.at) between which the painting wakes: blue first, then the stars. */
    blue: [126.5, 139],
    stars: [131, 143.4],
    /** Light the stars give to the strokes around them, and light that wanders along the strokes. */
    starlight: 1,
    drift: 1,
    /** Light that climbs from the painting up the wall, and how far it reaches. */
    spill: 0.17,
    spillReach: 3.4,
    /** Seconds for one wave to pass. */
    period: 17,
    /** Glass and lenses: their highlight. */
    gloss: 0.5,
  },

  camera: {
    fov: 22,
    /** Wall units across the viewport, by aspect ratio. In between, values are interpolated. */
    framing: [
      { aspect: 0.45, width: 28 },
      { aspect: 1.8, width: 28.6 },
    ],
    /** Sideways drift of the eye with the pointer, in wall units. The wall plane itself stays put. */
    parallax: 0.32,
    parallaxEase: 1.1,
  },

  scroll: {
    /** Lenis: share of the remaining distance covered per frame at 60 Hz. Lower = longer glide. */
    lerp: 0.1,
    wheelMultiplier: 0.9,
    touchMultiplier: 1,
    /** Used for jumps to a section. */
    anchorDuration: 1.8,
  },

  quality: {
    maxPixelRatio: { high: 1.75, light: 1.75 },
    minPixelRatio: 0.8,
    /** Frame time in ms above which resolution goes down, and below which it may return. */
    slowFrame: 20,
    fastFrame: 11,
    /** With nobody touching anything the light moves so slowly that half the frames are enough. */
    restAfter: 4,
    restFrame: 0.03,
  },
} as const

/**
 * One day, hung on the places where the motifs are. Values in between follow a smooth curve that never overshoots.
 * The sun wanders from the left over the top of the wall to the right, and the moon stands where it is painted.
 */
export const dayKeys: DayKey[] = [
  // Vue, birds, TypeScript: cool and delicate
  { hour: 7, at: 7, azimuth: 158, elevation: 23, sun: [1.05, 0.935, 0.8], sunPower: 0.52, sky: [0.84, 0.93, 1.09], skyPower: 0.41, softness: 0.075, leaves: 0.05, clouds: 0.04, air: 0.8, pigment: 0 },
  // Pinia, the palm, the terminal friends: fresh
  { hour: 9, at: 30, azimuth: 143, elevation: 26, sun: [1.02, 0.955, 0.87], sunPower: 0.6, sky: [0.91, 0.965, 1.04], skyPower: 0.4, softness: 0.07, leaves: 0.07, clouds: 0.04, air: 1, pigment: 0 },
  // Seal, whale and icons: clear, neutral
  { hour: 11, at: 47, azimuth: 120, elevation: 31, sun: [1.01, 0.98, 0.94], sunPower: 0.58, sky: [0.95, 0.98, 1.02], skyPower: 0.45, softness: 0.075, leaves: 0.04, clouds: 0.04, air: 0.9, pigment: 0 },
  // The pond: broad and diffuse
  { hour: 13, at: 74.6, azimuth: 97, elevation: 34, sun: [1.01, 0.985, 0.94], sunPower: 0.55, sky: [0.975, 0.985, 1.0], skyPower: 0.52, softness: 0.13, leaves: 0.075, clouds: 0.07, air: 1, pigment: 0 },
  // Guitar and tennis: warm and longer
  { hour: 16, at: 89.5, azimuth: 60, elevation: 25, sun: [1.08, 0.93, 0.71], sunPower: 0.66, sky: [0.86, 0.92, 1.03], skyPower: 0.34, softness: 0.075, leaves: 0.06, clouds: 0.04, air: 0.8, pigment: 0 },
  // Straw hat and the broken glass: honey
  { hour: 18.5, at: 104.6, azimuth: 38, elevation: 19.5, sun: [1.15, 0.86, 0.5], sunPower: 0.72, sky: [0.74, 0.78, 0.93], skyPower: 0.29, softness: 0.07, leaves: 0.055, clouds: 0.02, air: 0.55, pigment: 0.16 },
  // The branch and 707. The curve runs level here: for a moment nothing moves
  { hour: 19.12, at: 116.6, azimuth: 25, elevation: 15, sun: [1.17, 0.775, 0.42], sunPower: 0.54, sky: [0.57, 0.68, 0.9], skyPower: 0.3, softness: 0.06, leaves: 0.02, clouds: 0, air: 0.06, pigment: 0.05 },
  { hour: 19.12, at: 120.4, azimuth: 23.5, elevation: 14.5, sun: [1.17, 0.75, 0.4], sunPower: 0.48, sky: [0.53, 0.65, 0.9], skyPower: 0.3, softness: 0.06, leaves: 0.015, clouds: 0, air: 0.06, pigment: 0 },
  // The sun has gone, the room is blue
  { hour: 20.2, at: 130, azimuth: 26, elevation: 16, sun: [1.0, 0.62, 0.5], sunPower: 0.1, sky: [0.4, 0.53, 0.86], skyPower: 0.32, softness: 0.12, leaves: 0, clouds: 0, air: 0.1, pigment: 0 },
  // Moonlight from where the moon is painted
  { hour: 22, at: 144, azimuth: 52, elevation: 27, sun: [0.6, 0.78, 1.06], sunPower: 0.165, sky: [0.22, 0.35, 0.7], skyPower: 0.1, softness: 0.09, leaves: 0, clouds: 0, air: 0.35, pigment: 0 },
]

/** Mineral pigments of the coloured pieces. The logos and plants have theirs in the picture `fresco_pigment`. */
export const pigmentRegions: Record<RegionName, PigmentRegion> = {
  /** The strawberries on the broken glass: `crown`, `berry` and `seed`. They never fade. The glass itself is pale like the plaster until a hand comes. */
  crown: { id: 2, color: [0.105, 0.23, 0.07], roughness: 0.6, persistence: 0.35, density: 0.95, always: true },
  berry: { id: 6, color: [0.46, 0.034, 0.034], roughness: 0.5, persistence: 0.45, density: 0.96, always: true },
  seed: { id: 7, color: [0.8, 0.57, 0.24], roughness: 0.6, persistence: 0.45, density: 0.95, always: true },
  straw: { id: 8, color: [0.59, 0.405, 0.195], roughness: 0.85, persistence: 0.5, density: 0.93 },
  /** The one plain ribbon round the hat. */
  band: { id: 10, color: [0.345, 0.012, 0.024], roughness: 0.78, persistence: 0.5, density: 0.97 },
  pixel: { id: 11, color: [0.095, 0.2, 0.188], roughness: 0.62, persistence: 0.2, density: 0.92 },
  pixelEye: { id: 12, color: [0.02, 0.026, 0.028], roughness: 0.35, persistence: 0.2, density: 0.95 },
  pixelBib: { id: 13, color: [0.72, 0.64, 0.49], roughness: 0.62, persistence: 0.2, density: 0.9 },
  glass: { id: 14, color: [0.55, 0.578, 0.57], roughness: 0.16, persistence: 0.45, density: 1 },
  felt: { id: 15, color: [0.445, 0.485, 0.15], roughness: 0.92, persistence: 0.3, density: 0.9 },
  seam: { id: 16, color: [0.7, 0.69, 0.6], roughness: 0.75, persistence: 0.3, density: 0.85 },
  /** The painted night. Its colours come from a picture, so the one given here is not used. */
  night: { id: 17, color: [0.1, 0.2, 0.5], roughness: 0.9, persistence: 0.8, density: 0.94 },
  /** Logos, pineapple, palm and the terminal. Colours from a picture as well. */
  wash: { id: 18, color: [0.3, 0.3, 0.3], roughness: 0.86, persistence: 0.25, density: 0.9 },
}

/** Where colour wanders by itself. The painted night is missing on purpose: it waits for the evening. So is the broken glass, whose strawberries never fade. */
export const colouredMotifs: Motif[] = [
  { name: 'vue', x: -7.2, y: -5.6, size: 3.3 },
  { name: 'vscode', x: 10.1, y: -14.7, size: 2.7 },
  { name: 'typescript', x: -3.8, y: -17.4, size: 2.3 },
  { name: 'terminal', x: 6, y: -27.6, size: 2.6 },
  { name: 'pixel', x: 2.4, y: -28.4, size: 1.9 },
  { name: 'palm', x: -11.4, y: -30, size: 3.4 },
  { name: 'pineapple', x: -6.2, y: -33, size: 3.6 },
  { name: 'git', x: 5.7, y: -61.2, size: 2.6 },
  { name: 'tennis', x: 9.1, y: -91.1, size: 3 },
  { name: 'hat', x: 5.4, y: -107.3, size: 4.4 },
]

/**
 * Places the page can link to: wall y of the middle of the view, as far as the page reaches. Tech begins with the Vue logo
 * at the very top, the night is the very end of the page.
 */
export const wallSections = [
  { id: 'tech', label: 'Tech', y: 0 },
  { id: 'interests', label: 'Interests', y: -88 },
  // STARRY NIGHT, off for now
  // { id: 'night', label: 'Night', y: -Infinity },
] as const
