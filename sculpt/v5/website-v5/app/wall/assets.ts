import { Box3, BufferAttribute, ClampToEdgeWrapping, LinearFilter, LinearMipmapLinearFilter, Matrix3, Mesh, NoColorSpace, RepeatWrapping, Texture, Vector3 } from 'three/webgpu'
import type { BufferGeometry } from 'three/webgpu'
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { wallConfig } from './wall.config'
import type { AtlasTextures, Surface } from './materials'
import type { WallQuality } from './wall.types'

export interface WallPiece { name: string, geometry: BufferGeometry, x: number, y: number, surface: Surface, atlas: string }

/** Whole-wall trowel marks and the repeating grain. */
export interface SkinTextures { strokes: Texture, grain: Texture }

export interface WallAssets {
  pieces: WallPiece[]
  light: Record<string, AtlasTextures>
  tennisMask: Texture
  skin: SkinTextures
  night: Texture
  bounds: Box3
  dispose: () => void
}

/**
 * Which material and lighting atlas a mesh uses. The rules come from the shader guide, section 4.
 * Coloured parts have an atlas of their own. The light is photographed from the front, and what lies
 * behind them comes into view when one looks at them from a slight angle.
 */
function describe(material: string): { surface: Surface, atlas: string } {
  if (material === 'accents') return { surface: 'accents', atlas: 'coloured_parts' }
  if (material === 'glass_alabaster') return { surface: 'glass', atlas: 'coloured_parts' }
  if (material === 'plaster_starry_night') return { surface: 'night', atlas: 'starry_night' }
  if (material === 'plaster_tennis') return { surface: 'tennis', atlas: 'starry_night' }
  return { surface: 'plaster', atlas: material.replace('plaster_', '') }
}

/**
 * Recomputes the atlas coordinates from the vertex positions.
 *
 * Every scene was photographed straight from the front, so its atlas coordinate is a plain linear
 * function of (x, y). In the file, side faces that the Blender camera could not see all point to
 * one neutral pixel, which would show as jagged slivers along raised edges. We recover the linear
 * function from the faces that were seen and apply it to every vertex: each side face then takes
 * the light of the edge it belongs to.
 */
function projectAtlas(geometry: BufferGeometry) {
  const position = geometry.getAttribute('position')
  const uv = geometry.getAttribute('uv')
  // The neutral pixel lies in the bottom left corner of the atlas; glTF counts v from the top.
  const seen = (i: number) => uv.getX(i) > 0.006 || uv.getY(i) < 0.994
  // Least squares for u and v: three unknowns each, in x, y and 1.
  const step = Math.max(1, Math.floor(position.count / 4000))
  const m = new Matrix3().set(0, 0, 0, 0, 0, 0, 0, 0, 0)
  const e = m.elements
  const u = new Vector3()
  const v = new Vector3()
  for (let i = 0; i < position.count; i += step) {
    if (!seen(i)) continue
    const row = [position.getX(i), position.getY(i), 1] as const
    for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) e[c * 3 + r]! += row[r]! * row[c]!
    u.add(new Vector3(...row).multiplyScalar(uv.getX(i)))
    v.add(new Vector3(...row).multiplyScalar(uv.getY(i)))
  }
  m.invert()
  u.applyMatrix3(m)
  v.applyMatrix3(m)
  const out = new Float32Array(position.count * 2)
  for (let i = 0; i < position.count; i++) {
    const x = position.getX(i)
    const y = position.getY(i)
    out[i * 2] = u.x * x + u.y * y + u.z
    out[i * 2 + 1] = v.x * x + v.y * y + v.z
  }
  geometry.setAttribute('uv', new BufferAttribute(out, 2))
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

/** Loads an image as plain numbers: no colour management, no flipping, decoded off the main thread. */
async function loadData(url: string, signal: AbortSignal) {
  const response = await fetch(url, { signal })
  if (!response.ok) throw new Error(`${url}: ${response.status}`)
  const image = await createImageBitmap(await response.blob(), { colorSpaceConversion: 'none', imageOrientation: 'none', premultiplyAlpha: 'none' })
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

export async function loadWallAssets(quality: WallQuality, signal: AbortSignal, onProgress: (share: number) => void): Promise<WallAssets> {
  const { path, model, atlases, tennisMask, strokes, grain, night } = wallConfig.assets
  const suffix = quality === 'light' ? '@1024' : ''
  const draco = new DRACOLoader().setDecoderPath(`${path}draco/`)
  const steps = atlases.length * 2 + 5
  let done = 0
  const step = <T>(value: T) => {
    onProgress(++done / steps)
    return value
  }

  const textures: Texture[] = []
  const data = (file: string) => loadData(path + file, signal).then((t) => {
    textures.push(t)
    return step(t)
  })

  try {
    const [gltf, mask, strokesMap, grainMap, nightMap, ...pairs] = await Promise.all([
      new GLTFLoader().setDRACOLoader(draco).loadAsync(path + model[quality]).then(step),
      data(tennisMask),
      data(strokes),
      data(grain),
      data(night),
      ...atlases.map(async (atlas) => {
        const [a, b] = await Promise.all(['A', 'B'].map(s => data(`light/relief_lighting_${s}_${atlas}${suffix}.avif`)))
        return [atlas, { a: a!, b: b! }] as const
      }),
    ])
    signal.throwIfAborted()
    grainMap.wrapS = grainMap.wrapT = RepeatWrapping

    const pieces: WallPiece[] = []
    const bounds = new Box3()
    gltf.scene.updateMatrixWorld(true)
    gltf.scene.traverse((o) => {
      if (!(o instanceof Mesh)) return
      const material = (Array.isArray(o.material) ? o.material[0] : o.material) as { name: string, dispose: () => void }
      const geometry = o.geometry as BufferGeometry
      // The file holds the raised sculpture, so its bounds enclose every flatter state as well: safe for culling.
      if (o.name.startsWith('wall_')) closeJoins(geometry, wallConfig.assets.lattice)
      geometry.computeBoundingSphere()
      geometry.computeBoundingBox()
      // The camera may show the plaster from edge to edge, but nothing beyond it. Branches can reach further.
      if (/^(wall|starry_night)_/.test(o.name)) bounds.expandByObject(o)
      geometry.deleteAttribute('color')
      projectAtlas(geometry)
      if (material.name === 'accents') anchorPieces(geometry, wallConfig.memory.wholePiece)
      pieces.push({ name: o.name, geometry, x: o.position.x, y: o.position.y, ...describe(material.name) })
      material.dispose()
    })

    return {
      pieces,
      light: Object.fromEntries(pairs),
      tennisMask: mask,
      skin: { strokes: strokesMap, grain: grainMap },
      night: nightMap,
      bounds,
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
