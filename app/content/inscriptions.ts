import { wallSections } from '../wall/wall.config'

/** The name of the site. Header, first heading and browser tab all take it from here. */
export const siteName = 'ILICDJ'

export type Face = 'incisa' | 'mano'

export interface InscriptionLine {
  /** What the line is to a reader and to a screen reader. */
  as: 'h1' | 'h2' | 'h3' | 'p'
  /** Incisa is cut into the plaster: names and headings. Mano is written on it: one short personal line. */
  face: Face
  text: string
  /** Type size: smallest and largest in CSS pixels, and in between a size on the wall in wall units. */
  size: [min: number, wall: number, max: number]
  /** Space between letters in em. Only for short words in capitals. */
  tracking?: number
  /** Text to be replaced. Nothing depends on this mark, it only helps to find what is still missing. */
  placeholder?: true
  /** Left out on upright phones, where the plaster around the motif is too narrow for it. The button of `more` stays. */
  wideOnly?: true
  /**
   * A longer text that is not on the wall. It puts a small button behind the line, which opens it.
   * Just the text, or with a title of its own. Otherwise the title is the heading of the block, or the line itself.
   * An empty line begins a new paragraph.
   */
  more?: string | { title: string, text: string }
}

/** Upper left corner and width in wall units: x from −15 to 15, y downwards from the top of the wall. */
export interface Place { x: number, y: number, width: number }

export interface Inscription {
  id: string
  /** The motif it stands beside. For people only. */
  beside: string
  lines: InscriptionLine[]
  wide: Place
  tall: Place
  /** Stands where night falls. In the still image, which shows evening and night at once, it needs the darkest ink. */
  night?: true
}

const label = (id: (typeof wallSections)[number]['id']) => wallSections.find(s => s.id === id)!.label

const HERO = [48, 2.08, 104] as [number, number, number]
const HEADING = [30, 1.06, 54] as [number, number, number]
const NOTE = [24, 0.62, 36] as [number, number, number]

/**
 * All words on the wall. Change `text` here and nowhere else: heading, screen readers and carving follow.
 * Every place was chosen on empty plaster, see sculpt/fresco/lettering/quiet.webp. Longer texts wrap inside `width`.
 */
export const inscriptions: Inscription[] = [
  {
    id: 'name', beside: 'Vue and the swallows',
    wide: { x: -2.35, y: 2.35, width: 6.3 }, tall: { x: -1.6, y: 7.5, width: 13 },
    lines: [
      // { as: 'h1', face: 'incisa', text: siteName, size: HERO, tracking: 0.045 },
      // { as: 'p', face: 'mano', text: 'Omage to my favorite technologies, interests, hobbies.', size: NOTE, placeholder: true, wideOnly: true,
      //   more: `
      //     This is where a longer description goes. It can be as long as you like, because it does not have to fit on the wall.

      //     An empty line begins a new paragraph.
      //   `,
      // },
    ],
  },
  {
    id: 'tech-title', beside: 'TypeScript and VS Code',
    wide: { x: 4.3, y: 18.7, width: 9.8 }, tall: { x: 4.6, y: 18.7, width: 9 },
    lines: [
      // { as: 'h2', face: 'incisa', text: label('tech'), size: HEADING },
      // { as: 'p', face: 'mano', text: 'A few words about the tools.', size: NOTE, placeholder: true, wideOnly: true },
    ],
  },
  {
    id: 'companions-note', beside: 'the palm, the pineapple and the terminal friends',
    wide: { x: -2.6, y: 34.9, width: 10 }, tall: { x: -2.9, y: 34.7, width: 16 },
    lines: [
      // { as: 'p', face: 'mano', text: 'A few words beside the palm.', size: NOTE, placeholder: true }
    ],
  },
  {
    id: 'project', beside: 'the icons and Git',
    wide: { x: 4.6, y: 53, width: 9.4 }, tall: { x: 4.1, y: 52.8, width: 9.8 },
    lines: [
      // { as: 'h2', face: 'incisa', text: 'Project title', size: [24, 0.94, 48], placeholder: true },
      // { as: 'p', face: 'mano', text: 'One line about the project.', size: NOTE, placeholder: true, wideOnly: true },
    ],
  },
  {
    id: 'pond-note', beside: 'the lotus pond',
    wide: { x: -12.6, y: 70.9, width: 11 }, tall: { x: -12.9, y: 68.1, width: 12.8 },
    lines: [
      // { as: 'p', face: 'mano', text: 'A quiet thought by the water.', size: NOTE, placeholder: true }
    ],
  },
  {
    id: 'interests-title', beside: 'the guitar and the tennis balls',
    wide: { x: 5, y: 82.9, width: 9 }, tall: { x: 3.4, y: 84.5, width: 10.4 },
    lines: [
      // { as: 'h2', face: 'incisa', text: label('interests'), size: HEADING },
      // { as: 'p', face: 'mano', text: 'A few words beside the guitar.', size: NOTE, placeholder: true, wideOnly: true },
    ],
  },
  {
    id: 'still-note', beside: 'the straw hat and the broken glass',
    wide: { x: -9.4, y: 98.7, width: 13 }, tall: { x: -12.4, y: 95.8, width: 16.6 },
    lines: [
      // { as: 'p', face: 'mano', text: 'A few words beside the hat.', size: NOTE, placeholder: true }
    ],
  },
  // STARRY NIGHT, off for now
  // {
  //   id: 'night-title', beside: '707 and The Starry Night', night: true,
  //   wide: { x: 5.2, y: 120.2, width: 8.8 }, tall: { x: 4.4, y: 117.1, width: 9.4 },
  //   lines: [
  //     // { as: 'h2', face: 'incisa', text: label('night'), size: HEADING },
  //     // { as: 'p', face: 'mano', text: 'A closing thought.', size: NOTE, placeholder: true },
  //   ],
  // },
]

const strings = ['Đorđe Ilić · Čačak', 'Čč Ćć Đđ Šš Žž', 'office flower film flag', 'AV WA VA To Ta 707 19:07', 'The Hours We Keep', 'A few quiet things.']

/**
 * Development only, `/?proof=letters`: test strings in both faces, one beside the other, and one line with a letter that
 * the atlas does not have („). That one has to stay ordinary text.
 */
export const proofInscriptions: Inscription[] = (['incisa', 'mano'] as const).map((face, i) => {
  const place = { x: i ? -3.6 : -12.8, y: 93.9, width: 9 }
  return {
    id: `proof-${face}`, beside: 'nothing', wide: place, tall: place,
    lines: [...strings, 'Not in the atlas: „'].map(text => ({ as: 'p', face, text, size: [14, 0.74, 60] })),
  }
})
