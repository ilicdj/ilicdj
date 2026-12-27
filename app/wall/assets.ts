import { Box3, BufferAttribute, ClampToEdgeWrapping, LinearFilter, LinearMipmapLinearFilter, Mesh, NoColorSpace, RepeatWrapping, Texture, Vector3 } from 'three/webgpu'
import type { BufferGeometry } from 'three/webgpu'
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { isLamp, nearLamp } from './lamp'
import type { LampPart } from './lamp'
import { wallConfig } from './wall.config'
import type { Surface } from './materials'
// STARRY NIGHT, off for now
// import type { NightTextures } from './night'
import type { PlasterTextures } from './plaster'
import type { WallQuality } from './wall.types'

export interface WallPiece {
  name: string
  geometry: BufferGeometry
  x: number
  y: number
  surface: Surface | LampPart
  /** Which front views of the sculpture cover this mesh: one, or two where it crosses their seam. */
  forms: number[]
  // STARRY NIGHT, off for now
  // /** Whether light from the painted night reaches it. */
  // nearStars: boolean
  /** Whether light from the lamp reaches it. */
  nearLamp: boolean
}

export interface WallAssets {
  pieces: WallPiece[]
  plaster: PlasterTextures
  // STARRY NIGHT, off for now
  // night: NightTextures
  wash: Texture
  tennisMask: Texture
  bounds: Box3
  /** Every image on the GPU, for uploads ahead of time and for the debug panel. */
  textures: Texture[]
  dispose: () => void
}

const SURFACES: Record<string, Surface | LampPart> = { lamp_shade: 'lamp shade', lamp_mount: 'lamp mount', accents: 'accents', glass_alabaster: 'glass', /* STARRY NIGHT, off for now: plaster_starry_night: 'night', */ plaster_tennis: 'tennis' }

/** The front views that lie behind a stretch of wall. The night has one of its own. */
function formsFor(surface: WallPiece['surface'], top: number, foot: number) {
  // STARRY NIGHT, off for now
  // if (surface === 'night') return [2]
  const [upper, lower] = wallConfig.frame.forms
  if (-foot <= lower!.top + 0.02) return [0]
  if (-top >= upper!.height - 0.02) return [1]
  return [0, 1]
}

/**
 * Gives every small coloured piece one point on the wall, its middle, stored on all its vertices.
 * Colour is looked up there, so a berry or a lens regains its colour as a whole instead of being
 * cut by the edge of the trail. Pieces larger than `limit` keep their own positions.
 */
function anchorPieces(geometry: BufferGeometry, limit: number) {
  const position = geometry.getAttribute('position')
  const index = geometry.index!
  const parent = Int32Array.from({ length: position.count }, (_, i) => i)
  const root = (i: number) => {
    while (parent[i] !== i) i = parent[i] = parent[parent[i]!]!
    return i
  }
  // Vertices split at sharp edges share a place but not an index: join them first.
  const places = new Map<string, number>()
  for (let i = 0; i < position.count; i++) {
    const place = `${Math.round(position.getX(i) * 500)} ${Math.round(position.getY(i) * 500)} ${Math.round(position.getZ(i) * 500)}`
    const other = places.get(place)
    if (other === undefined) places.set(place, i)
    else parent[root(i)] = root(other)
  }
  for (let i = 0; i < index.count; i += 3) {
    const a = root(index.getX(i))
    parent[root(index.getX(i + 1))] = a
    parent[root(index.getX(i + 2))] = a
  }
  const boxes = new Map<number, Box3>()
  const point = new Vector3()
  for (let i = 0; i < position.count; i++) {
    const r = root(i)
    if (!boxes.has(r)) boxes.set(r, new Box3())
    boxes.get(r)!.expandByPoint(point.fromBufferAttribute(position, i))
  }
  const anchors = new Float32Array(position.count * 2)
  for (let i = 0; i < position.count; i++) {
    const { min, max } = boxes.get(root(i))!
    const small = Math.max(max.x - min.x, max.y - min.y) <= limit
    anchors[i * 2] = small ? (min.x + max.x) / 2 : position.getX(i)
    anchors[i * 2 + 1] = small ? (min.y + max.y) / 2 : position.getY(i)
  }
  geometry.setAttribute('anchor', new BufferAttribute(anchors, 2))
}

/**
 * The bare wall comes in panels whose points all lie on one lattice. Decoding leaves rounding errors
 * in the last digit, which differ from panel to panel. Rounding to the lattice again gives both
 * sides of a join the very same numbers, so no light can shine through between them.
 */
function closeJoins(geometry: BufferGeometry, lattice: number) {
  const position = geometry.getAttribute('position')
  for (let i = 0; i < position.count; i++) {
    position.setY(i, Math.round(position.getY(i) / lattice) * lattice)
    position.setZ(i, Math.round(position.getZ(i) / lattice) * lattice)
  }
}

/** The body of a response, reporting the bytes that have arrived so far. */
async function receive(response: Response, onBytes: (bytes: number) => void) {
  if (!response.body) return response.blob()
  const reader = response.body.getReader()
  const chunks: BlobPart[] = []
  let bytes = 0
  for (let part = await reader.read(); !part.done; part = await reader.read()) {
    chunks.push(part.value)
    onBytes(bytes += part.value.length)
  }
  return new Blob(chunks, { type: response.headers.get('content-type') ?? '' })
}

/** Loads an image as plain numbers: no colour management, no flipping, decoded off the main thread. */
async function loadData(url: string, signal: AbortSignal, onBytes: (bytes: number) => void) {
  const response = await fetch(url, { signal })
  if (!response.ok) throw new Error(`${url}: ${response.status}`)
  const image = await createImageBitmap(await receive(response, onBytes), { colorSpaceConversion: 'none', imageOrientation: 'none', premultiplyAlpha: 'none' })
  const texture = new Texture(image)
  texture.colorSpace = NoColorSpace
  texture.flipY = false
  texture.wrapS = texture.wrapT = ClampToEdgeWrapping
  texture.magFilter = LinearFilter
  texture.minFilter = LinearMipmapLinearFilter
  texture.anisotropy = 4
  texture.needsUpdate = true
  return texture
}

/** `onProgress` gets the share of all bytes that has arrived. Unpacking the model comes after that. */
export async function loadWallAssets(quality: WallQuality, signal: AbortSignal, onProgress: (share: number) => void): Promise<WallAssets> {
  const { path, model, form, trowel, grain, accents, pigment, /* STARRY NIGHT, off for now: nightStrokes, nightColour, */ tennisMask, sizes } = wallConfig.assets
  const suffix = quality === 'light' ? '@half' : ''
  // Fetched together with the model. Otherwise the decoder would only be asked for once the model is there.
  const draco = new DRACOLoader().setDecoderPath(`${path}draco/`).preload()
  const files = [trowel, grain, accents, pigment, /* STARRY NIGHT, off for now: nightStrokes, nightColour, */ tennisMask, ...form]

  // Every file counts by its size, so progress moves as fast as the connection does.
  const size = (file: string) => ((sizes[quality] as Record<string, number>)[file] ?? 30) * 1000
  const total = [model[quality], ...files].reduce((sum, file) => sum + size(file), 0)
  let arrived = 0
  const count = (file: string) => {
    let before = 0
    return (bytes: number) => {
      const now = Math.min(bytes, size(file))
      arrived += now - before
      before = now
      onProgress(arrived / total)
    }
  }

  const textures: Texture[] = []
  const data = async (file: string) => {
    // Small or tiling pictures have one size only.
    const half = ![grain, tennisMask /* STARRY NIGHT, off for now: , nightColour */].includes(file as never) ? suffix : ''
    const counted = count(file)
    const t = await loadData(`${path}${file}${half}.avif`, signal, counted)
    counted(Infinity)
    t.name = file
    textures.push(t)
    return t
  }

  try {
    const modelCounted = count(model[quality])
    const [gltf, trowelMap, grainMap, accentsMap, wash, /* STARRY NIGHT, off for now: strokes, colour, */ mask, ...forms] = await Promise.all([
      new GLTFLoader().setDRACOLoader(draco).loadAsync(path + model[quality], e => modelCounted(e.loaded)),
      ...files.map(data),
    ]) as [Awaited<ReturnType<GLTFLoader['loadAsync']>>, ...Texture[]]
    modelCounted(Infinity)
    signal.throwIfAborted()
    grainMap!.wrapS = grainMap!.wrapT = RepeatWrapping

    const pieces: WallPiece[] = []
    const bounds = new Box3()
    gltf.scene.updateMatrixWorld(true)
    gltf.scene.traverse((o) => {
      if (!(o instanceof Mesh)) return
      const material = (Array.isArray(o.material) ? o.material[0] : o.material) as { name: string, dispose: () => void }
      const geometry = o.geometry as BufferGeometry
      // STARRY NIGHT, off for now: its three meshes are in the model, but not on the wall. Take this block out to bring them back.
      if (o.name.startsWith('starry_night_')) {
        geometry.dispose()
        material.dispose()
        return
      }
      if (o.name.startsWith('wall_')) closeJoins(geometry, wallConfig.assets.lattice)
      geometry.computeBoundingSphere()
      geometry.computeBoundingBox()
      // The camera may show the plaster from edge to edge, but nothing beyond it. Branches can reach further.
      if (/^(wall|starry_night)_/.test(o.name)) bounds.expandByObject(o)
      // The one uv set left in the file holds the region masks, see slim.py. Everything else is read at the place on the wall.
      const mask = geometry.getAttribute('uv')
      if (mask) {
        geometry.setAttribute('uv1', mask)
        geometry.deleteAttribute('uv')
      }
      // The lamp reads its normals from the cross-section, see lamp.ts.
      if (isLamp(SURFACES[material.name] ?? '')) geometry.deleteAttribute('normal')
      if (material.name === 'accents') anchorPieces(geometry, wallConfig.pigment.wholePiece)
      const surface = SURFACES[material.name] ?? 'plaster'
      const box = geometry.boundingBox!
      const [top, foot] = [o.position.y + box.max.y, o.position.y + box.min.y]
      pieces.push({ name: o.name, geometry, x: o.position.x, y: o.position.y, surface, forms: formsFor(surface, top, foot), /* STARRY NIGHT, off for now: nearStars: surface === 'plaster' && foot < 14 - wallConfig.frame.night.top, */ nearLamp: o.name.startsWith('wall_') && nearLamp(top, foot) })
      material.dispose()
    })
    bounds.min.y = Math.max(bounds.min.y, -wallConfig.frame.foot)

    return {
      pieces,
      plaster: { forms: forms as Texture[], trowel: trowelMap!, grain: grainMap!, accents: accentsMap! },
      // STARRY NIGHT, off for now
      // night: { colour: colour!, strokes: strokes! },
      wash: wash!,
      tennisMask: mask!,
      bounds,
      textures,
      dispose() {
        for (const p of pieces) p.geometry.dispose()
        for (const t of textures) {
          t.dispose()
          ;(t.image as ImageBitmap).close()
        }
      },
    }
  }
  catch (error) {
    for (const t of textures) t.dispose()
    throw error
  }
  finally {
    draco.dispose()
  }
}
