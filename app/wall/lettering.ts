import { BufferAttribute, BufferGeometry, ClampToEdgeWrapping, Color, LinearFilter, Mesh, NoColorSpace, Texture } from 'three/webgpu'
import type { MeshBasicNodeMaterial, Scene } from 'three/webgpu'
import { attribute, fwidth, max, min, mix, normalize, smoothstep, texture, uniform, uv, varying, vec2, vec3 } from 'three/tsl'
import { wallConfig } from './wall.config'
import type { PlasterSurface } from './plaster'
import type { FloatNode, Vec2Node, Vec3Node } from './tsl'

export type Face = 'incisa' | 'mano'

/** One row of text on the wall. All lengths in wall units, y upwards. */
export interface CarvedLine {
  face: Face
  text: string
  /** Start of the baseline. */
  x: number
  y: number
  /** One em. */
  size: number
  tracking: number
}

/** The part of the msdf-atlas-gen file that is used here. Its rows count from the foot of the picture. */
interface FontData {
  atlas: { distanceRange: number, size: number, width: number, height: number, yOrigin: string }
  metrics: { ascender: number, descender: number }
  glyphs: { unicode: number, advance: number, planeBounds?: Box, atlasBounds?: Box }[]
  kerning: { unicode1: number, unicode2: number, advance: number }[]
}
interface Box { left: number, bottom: number, right: number, top: number }

const { lettering } = wallConfig

export const letterUniforms = {
  /** Slope of the cut. 0 = printed flat. */
  depth: uniform(lettering.depth),
  /** Width of its walls in em. */
  bevel: uniform(lettering.bevel),
  ink: uniform(lettering.ink),
  /** 0 = dark on a bright wall, 1 = pale on a dark one. In between the change runs through each row from left to right. */
  turn: uniform(0),
  /** How far the ink has darkened towards evening. */
  dusk: uniform(0),
  /** Shade beside pale letters. */
  halo: uniform(0),
  /** Height on the wall where letters have gone, and where they are whole: just below the navigation. */
  gone: uniform(1e3),
  whole: uniform(999),
}

/** Typed port of web/layout.mjs from the font package: one row, in em, y upwards, pair table applied once. */
class FontFace {
  private glyphs
  private pairs

  constructor(readonly data: FontData, readonly map: Texture) {
    if (data.atlas.yOrigin !== 'bottom') throw new Error('Expected an atlas that counts from the bottom')
    this.glyphs = new Map(data.glyphs.map(g => [g.unicode, g]))
    this.pairs = new Map(data.kerning.map(p => [p.unicode1 * 65536 + p.unicode2, p.advance]))
  }

  knows(text: string) {
    return [...text.normalize('NFC')].every(c => this.glyphs.has(c.codePointAt(0)!))
  }

  layout(text: string, tracking: number) {
    const { width, height } = this.data.atlas
    const quads: { x0: number, x1: number, y0: number, y1: number, u0: number, u1: number, v0: number, v1: number }[] = []
    let x = 0
    let before: number | undefined
    for (const char of text.normalize('NFC')) {
      const code = char.codePointAt(0)!
      const glyph = this.glyphs.get(code)
      if (!glyph) throw new RangeError(`Not in the atlas: ${char}`)
      if (before !== undefined) x += (this.pairs.get(before * 65536 + code) ?? 0) + tracking
      const { atlasBounds: a, planeBounds: p } = glyph
      // Pictures are uploaded with their first row on top, so v is turned over here, once.
      if (a && p) quads.push({ x0: x + p.left, x1: x + p.right, y0: p.bottom, y1: p.top, u0: a.left / width, u1: a.right / width, v0: 1 - a.bottom / height, v1: 1 - a.top / height })
      x += glyph.advance
      before = code
    }
    return { quads, advance: x }
  }
}

/** What the plaster shader needs to know about a letter at one point. */
export interface Engraving {
  /** Added to the normal of the plaster. */
  tilt: Vec2Node
  /** Share of ink, and share of the wall that is covered by this drawing at all. */
  ink: FloatNode
  cover: FloatNode
  /** 1 at the outline, 0 a sixteenth of an em away. */
  near: FloatNode
  /** 0 = on the wall, 1 = at the bottom of the cut. */
  depth: FloatNode
  /** Slope of the cut at this point. */
  steep: FloatNode
  /** Where along its row this point lies, 0…1. */
  along: FloatNode
  colour: Vec3Node
}

/**
 * Reads the distance field of a face and shapes the cut.
 *
 * R, G and B together give the sharp outline, A holds the true distance to it. A cut slopes down from the outline towards the
 * inside. So its left wall looks to the right and catches light that comes from the right, and the other way round. A little
 * of that slope lies outside the outline, on bare plaster: there the edge can shine without making the letter any paler.
 */
export function engrave(face: Face, font: FontFaceTexture): Engraving {
  const { distanceRange, size, width, height } = font.atlas
  const u = letterUniforms
  const at = uv()
  const field = texture(font.map, at).toVar()
  const middle = max(min(field.r, field.g), min(max(field.r, field.g), field.b))
  const perPixel = max(fwidth(at), vec2(1e-6)).toVar()
  const sharp = max(vec2(distanceRange).div(vec2(width, height)).dot(vec2(1).div(perPixel)).mul(0.5), 1)
  const outline = middle.sub(0.5).mul(sharp).add(0.5 + lettering.weight[face]).clamp(0, 1).toVar()

  const distance = field.a.sub(0.5).mul(distanceRange / size).toVar()
  /** One pixel of the screen in em. A wall thinner than that would only flicker. */
  const pixel = perPixel.x.mul(width).add(perPixel.y.mul(height)).mul(0.5 / size)
  const inner = max(u.bevel, pixel.mul(1.3)).min(0.05).toVar()
  const outer = max(u.bevel.mul(0.55), pixel).min(0.045).toVar()

  const step = 1.25
  const a = (x: number, y: number) => texture(font.map, at.add(vec2(x * step / width, y * step / height))).a
  // The picture runs downwards, the wall upwards.
  const inwards = vec2(a(1, 0).sub(a(-1, 0)), a(0, -1).sub(a(0, 1)))
  const way = inwards.div(max(inwards.length(), 1e-3))
  const t = distance.add(outer).div(inner.add(outer)).clamp(0, 1).toVar()
  const steep = t.mul(t.oneMinus()).mul(4).mul(u.depth).mul(lettering.share[face]).toVar()

  return {
    tilt: way.mul(steep),
    ink: outline,
    cover: max(outline, smoothstep(outer.negate(), outer.mul(-0.25), distance).mul(steep.min(1))),
    near: smoothstep(distanceRange / size * -0.48, 0, distance),
    depth: t.mul(outline),
    steep,
    along: varying(attribute('along', 'float')),
    colour: vec3(...new Color(lettering.colours[face]).toArray()),
  }
}

export interface FontFaceTexture { atlas: FontData['atlas'], map: Texture }

/** Whether a row has already changed from dark to pale at this point. */
function turned(e: Engraving) {
  const edge = letterUniforms.turn.mul(1.06).sub(0.03)
  return smoothstep(e.along.sub(0.03), e.along.add(0.03), edge)
}

/** The plaster inside a letter: tilted by the cut, and a little darker at its foot. */
export function cutInto(s: PlasterSurface, e: Engraving) {
  s.normal = normalize(vec3(s.normal.xy.mul(mix(1, 0.45, e.ink)).add(e.tilt), s.normal.z)).toVar()
  s.sky = s.sky.mul(mix(1, 0.86, e.depth)).toVar()
}

/** Ink in the plaster. Its density varies by a few percent, never enough to lose a stroke. */
export function inked(under: Vec3Node, s: PlasterSurface, e: Engraving) {
  const uneven = s.relief.mul(0.1).add(s.clouds.sub(0.5).mul(0.12)).add(1)
  // The brush reaches the bottom of a cut better than its walls. There a trace of plaster shows and takes the light.
  const colour = e.colour.mul(uneven).mul(mix(1, 0.04, letterUniforms.dusk))
  return mix(under, colour, e.ink.mul(letterUniforms.ink).mul(e.steep.min(1).mul(0.1).oneMinus()))
}

/** The finished letter: dark and lit like the wall by day, pale after dark. Returns its colour and what it covers. */
export function finish(lit: Vec3Node, s: PlasterSurface, e: Engraving, face: Face, height: FloatNode) {
  const night = turned(e).toVar()
  const pale = vec3(...new Color(lettering.pale[face]).toArray()).mul(s.clouds.mul(0.04).add(0.97))
  // Beside a pale letter lies a breath of shade instead of the lit edge of the cut.
  const dark = mix(vec3(0.006, 0.008, 0.013), pale, e.ink)
  return { colour: mix(lit, dark, night), cover: mix(e.cover, max(e.ink, e.near.mul(letterUniforms.halo)), night).mul(smoothstep(letterUniforms.gone, letterUniforms.whole, height)) }
}

/** Rows of text as one mesh per face. Geometry changes only when the layout does. */
export class Letters {
  private meshes = new Map<Face, Mesh>()
  /** Foot of the navigation in CSS pixels from the top of the view. */
  bar = 0

  private constructor(private faces: Record<Face, FontFace>) {}

  static async load(signal: AbortSignal) {
    const path = `${wallConfig.assets.path}type/`
    const [incisa, mano] = await Promise.all(['FrescoIncisa', 'FrescoMano'].map(async (name) => {
      const [data, image] = await Promise.all([
        fetch(`${path}${name}.json`, { signal }).then(ok).then(r => r.json() as Promise<FontData>),
        // Distances, not colours: nothing may convert them or multiply them by alpha on the way.
        fetch(`${path}${name}.png`, { signal }).then(ok).then(r => r.blob()).then(b => createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none', imageOrientation: 'none' })),
      ])
      const map = new Texture(image)
      map.name = name
      map.colorSpace = NoColorSpace
      map.flipY = map.premultiplyAlpha = map.generateMipmaps = false
      map.wrapS = map.wrapT = ClampToEdgeWrapping
      map.minFilter = map.magFilter = LinearFilter
      map.needsUpdate = true
      return new FontFace(data, map)
    }))
    return new Letters({ incisa: incisa!, mano: mano! })
  }

  /** One mesh for each face, to be drawn after the wall. `material` gets the atlas of the face. */
  addTo(scene: Scene, material: (face: Face, font: FontFaceTexture) => MeshBasicNodeMaterial) {
    for (const face of ['incisa', 'mano'] as const) {
      const { data, map } = this.faces[face]
      const mesh = new Mesh(empty(), material(face, { atlas: data.atlas, map }))
      mesh.name = `letters ${face}`
      mesh.renderOrder = 1
      mesh.frustumCulled = mesh.matrixAutoUpdate = mesh.matrixWorldAutoUpdate = false
      mesh.visible = false
      scene.add(mesh)
      this.meshes.set(face, mesh)
    }
  }

  knows(face: Face, text: string) {
    return this.faces[face].knows(text)
  }

  /** Where the baseline lies between the top and the foot of a line of ordinary text, 0…1. */
  baseline(face: Face) {
    const { ascender, descender } = this.faces[face].data.metrics
    return ascender / (ascender - descender)
  }

  advance(face: Face, text: string, tracking: number) {
    return this.faces[face].layout(text, tracking).advance
  }

  set(lines: CarvedLine[]) {
    for (const [face, mesh] of this.meshes) {
      const rows = lines.filter(l => l.face === face).map(l => ({ l, ...this.faces[face].layout(l.text, l.tracking) }))
      const count = rows.reduce((n, r) => n + r.quads.length, 0)
      const position = new Float32Array(count * 12)
      const normal = new Float32Array(count * 12)
      const map = new Float32Array(count * 8)
      const along = new Float32Array(count * 4)
      const index = new Uint16Array(count * 6)
      let q = 0
      for (const { l, quads, advance } of rows) {
        for (const g of quads) {
          const corners = [[g.x0, g.y0, g.u0, g.v0], [g.x1, g.y0, g.u1, g.v0], [g.x1, g.y1, g.u1, g.v1], [g.x0, g.y1, g.u0, g.v1]] as const
          corners.forEach(([x, y, u, v], c) => {
            const i = q * 4 + c
            position.set([l.x + x * l.size, l.y + y * l.size, 0], i * 3)
            normal[i * 3 + 2] = 1
            map.set([u, v], i * 2)
            along[i] = x / advance
          })
          index.set([0, 1, 2, 0, 2, 3].map(k => q * 4 + k), q * 6)
          q++
        }
      }
      mesh.geometry.dispose()
      mesh.geometry = empty()
      mesh.geometry.setAttribute('position', new BufferAttribute(position, 3))
      mesh.geometry.setAttribute('normal', new BufferAttribute(normal, 3))
      mesh.geometry.setAttribute('uv', new BufferAttribute(map, 2))
      mesh.geometry.setAttribute('along', new BufferAttribute(along, 1))
      mesh.geometry.setIndex(new BufferAttribute(index, 1))
      mesh.visible = count > 0
    }
  }

  /** Lets rows fade before they pass under the navigation. `top`: height on the wall of the upper edge of the view. */
  clear(top: number, scale: number) {
    letterUniforms.gone.value = top - (this.bar - 2) / scale
    letterUniforms.whole.value = top - (this.bar + 16) / scale
  }

  dispose() {
    for (const mesh of this.meshes.values()) {
      mesh.geometry.dispose()
      ;(mesh.material as MeshBasicNodeMaterial).dispose()
      mesh.removeFromParent()
    }
    for (const { map } of Object.values(this.faces)) {
      map.dispose()
      ;(map.image as ImageBitmap).close()
    }
  }
}

/** A quad of no size, so that the shader can be compiled before there is any text. */
function empty() {
  const g = new BufferGeometry()
  g.setAttribute('position', new BufferAttribute(new Float32Array(9), 3))
  g.setAttribute('normal', new BufferAttribute(new Float32Array(9), 3))
  g.setAttribute('uv', new BufferAttribute(new Float32Array(6), 2))
  g.setAttribute('along', new BufferAttribute(new Float32Array(3), 1))
  g.setIndex(new BufferAttribute(new Uint16Array(3), 1))
  return g
}

function ok(r: Response) {
  if (!r.ok) throw new Error(`${r.url}: ${r.status}`)
  return r
}

