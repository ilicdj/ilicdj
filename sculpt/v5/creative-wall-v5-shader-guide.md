# Creative wall V5: shader guide

What the exported files contain and how a shader has to read them. The website that uses them is described in `app/wall/README.md`.

## 1. Files

| File | Purpose |
| --- | --- |
| `app/assets/creative-wall-v5.glb` | The whole wall, fully raised. Draco geometry, WebP textures. |
| `sculpt/v5/lighting/relief_lighting_A_<atlas>.png` / `..._B_<atlas>.png` | Lossless lighting masters, 2048 x 2048. |
| `public/wall/light/*.avif` | The same data for the website, at 2048 and `@1024` (see section 7). |
| `public/wall/plaster_strokes.avif`, `plaster_grain.avif` | The worked surface of the plaster, see section 6. |
| `public/wall/starry_night_colour.avif` | The painted night, see section 5. |
| `public/wall/creative-wall.glb` | The V5 GLB without its textures: the website lights the wall with the baked states only. |
| `public/wall/creative-wall-light.glb` | About 690,000 triangles, for phones. Same names, coordinates and masks. |
| `sculpt/v5/creative-wall-v5-master.blend` | Editable master with the high-resolution sculpture. |

The GLB needs `DRACOLoader` and support for `EXT_texture_webp` (built into `GLTFLoader`).

## 2. Relief: baseline, direction, formula

- Wall plane: **XY**. Relief direction: **+Z**, towards the viewer. Baseline: **z = 0**.
- 1 wall unit = 1 glTF unit. The wall is 30 wide and hangs from y = 0 downwards.
- Every object has a **translation in X and Y only**. No rotation, no scale, no Z offset. Local z is therefore world height for every mesh in this file. Check this again if you ever re-export it.
- The GLB holds only the fully raised geometry. All six states come from this formula.

```
REST = 0.03                      // height that remains at rest
k    = REST + (1 - REST) * h     // h = 0 (rest) … 1 (fully raised)
position.z = position.z * k
normal     = normalize(vec3(k * normal.x, k * normal.y, normal.z))
```

It is one linear scale for all meshes. The depth order of any two surfaces therefore never changes, and nothing can cross at rest. The bare wall is one surface in seven panels (`wall_1` … `wall_7`). All their points sit on one lattice of 30 / 32767 units, the step Draco uses for them at 15 bits, so neighbouring panels decode to exactly the same border. Keep both numbers together when you re-export, or thin gaps open between the panels.

`h` may vary across the wall; use a smooth mask, because a hard edge would tear shapes apart. Evaluate `h` from the wall position (world XY), not per object, so that coloured parts stay attached to the plaster under them.

## 3. Texture coordinates

| Attribute | glTF | Three.js | Used for |
| --- | --- | --- | --- |
| `atlas` | `TEXCOORD_0` | `uv` | Normal, ORM **and the lighting states**, on every mesh including the coloured parts |
| `mask` | `TEXCOORD_1` | `uv1` | Region id and roughness on `accents`; mask texture on `tennis` |
| target colour | `COLOR_0` | `color` | Target colour (linear) on `accents` |

`uv` is a straight front projection of each scene into its atlas. The coloured parts use the same projection as the plaster around them, only in the `coloured_parts` atlas.

## 4. Lighting textures

Two RGB textures per atlas hold six grayscale states:

| Texture | R | G | B |
| --- | --- | --- | --- |
| `relief_lighting_A_<atlas>` | 0 % | 20 % | 40 % |
| `relief_lighting_B_<atlas>` | 60 % | 80 % | 100 % |

Atlas assignment by material:

| Material | `<atlas>` |
| --- | --- |
| `plaster_tech_and_interests_a` … `_d` | `tech_and_interests_a` … `_d` |
| `plaster_tennis` | `starry_night` (the tennis scene uses a free corner of that atlas) |
| `plaster_starry_night` | `starry_night` |
| `plaster_bare_wall` | `bare_wall` |
| `accents` and `glass_alabaster` | `coloured_parts`, an atlas of their own. The plaster atlases hold the light *behind* them: their shadows are there, they themselves are not |

### Encoding

- **Linear data.** Set `texture.colorSpace = NoColorSpace`. Never load it as sRGB.
- Value 1.0 = the light on a bare, flat wall. Shadows are below 1, faces turned to the light above 1.
- Stored as `sqrt(value / 1.6)`, which spends the 8 bits where the eye notices steps.

```
light = 1.6 * s * s        // s = stored channel value, 0…1
```

- **Decode first, then blend** the two neighbouring states:

```
x = h * 5;  i = min(floor(x), 4);  light = mix(L[i], L[i + 1], x - i)
```

- The same exposure and the same scale apply to all states and all atlases. Nothing is normalised per state, so they can be compared directly.
- Baked with a white diffuse material (albedo 0.8), one soft sun (angle 0.30 rad, from the upper left) and an even sky. No colour, no reflections, nothing that depends on the camera.
- The whole neighbourhood takes part, so shadows fall across scene borders and onto the wall.
- Triangles that never face the viewer share one neutral texel (the corner `u < 0.006`, `v > 0.994` in glTF coordinates). Under a perspective camera some of these flanks do become visible and would show as pale slivers. The website therefore recomputes `uv` for every vertex: it is a linear function of x and y, recovered per mesh from the other vertices (largest error 0.1 texel). See `projectAtlas` in `app/wall/assets.ts`.
- Where a sculpted sheet thins out into the wall, the bake has a dark hairline. Read a smaller mip level there (`z < 0.03`), as `bakedLight` in `app/wall/lighting.ts` does.

`flipY` must be `false`, as for all glTF textures.

## 5. Colour masks

Colour and lighting are independent: lighting follows `h`, colour follows your own interaction value.

### `accents` (`still_accents`, `companion_accents`)

`id = round(uv1.x * 16)`. `uv1.y` is the target roughness.

| id | Region | Linear target | Roughness |
| --- | --- | --- | --- |
| 1 | strawberry | 0.560, 0.030, 0.034 | 0.50 |
| 2 | strawberry cap | 0.090, 0.235, 0.060 | 0.60 |
| 3 | strawberry seed | 0.860, 0.600, 0.230 | 0.60 |
| 4 | poppies on the hat | 0.600, 0.022, 0.016 | 0.62 |
| 5 | hearts of the poppies | 0.016, 0.018, 0.022 | 0.70 |
| 6 | strawberry on the broken piece | 0.560, 0.030, 0.034 | 0.50 |
| 7 | seed on the broken piece | 0.860, 0.600, 0.230 | 0.60 |
| 8 | straw of the hat | 0.62, 0.40, 0.165 | 0.85 |
| 9 | strawberries on the far side, seen through the glass | 0.600, 0.400, 0.385 | 0.55 |
| 10 | linen band of the hat | 0.660, 0.560, 0.400 | 0.88 |
| 11 | pixel friend, body | 0.065, 0.235, 0.215 | 0.62 |
| 12 | pixel friend, eyes | 0.012, 0.020, 0.022 | 0.35 |
| 13 | pixel friend, muzzle and bib | 0.80, 0.72, 0.56 | 0.62 |

The id is constant within a region, so it does not blur between neighbours. The colours are also in `COLOR_0`; use that, or look the id up in your own table to change a colour without a new export. The same list is on each mesh as `userData.regions` (a JSON string).

Loaded without a custom shader, `accents` shows its target colours, because `GLTFLoader` turns on `vertexColors` when `COLOR_0` exists. For plaster, set `material.vertexColors = false`.

### `still_glass`

One material, `glass_alabaster`. Target in `userData.glass`: linear 0.70, 0.735, 0.735, roughness 0.16.

`uv1.x` is the height on the glass, 0 at the foot and 1 at the rim. `uv1.y` is 1 on the outer side, 0 inside, 0.5 on the rim and on the broken pieces (glTF counts it from the other end than Blender does). The website uses both to draw clear glass without refraction: dark contours, a solid base, a pale rim, and lighter shading (`app/wall/materials.ts`).

### `tennis`

A mask texture, because the felt and the seam share one surface. It sits in the emissive slot with an emissive factor of 0, so it stays invisible by default.

| Channel | Region | Linear target | Roughness |
| --- | --- | --- | --- |
| R | felt | 0.52, 0.70, 0.06 | 0.92 |
| G | seam | 0.70, 0.72, 0.62 | 0.75 |

Read it as `material.emissiveMap` with `uv1`. **`GLTFLoader` marks emissive maps as sRGB**: set `emissiveMap.colorSpace = NoColorSpace` and `needsUpdate = true` before using it as data.

### The painted night (`starry_night_*`)

`starry_night_colour` is a front view of the whole scene, 2401 x 607, **sRGB colour with alpha**. It has no UV set of its own; read it from the place on the wall:

```
u = (x + 15) / 30
v = (-126.212 - y) / 7.576        // 0 at the upper edge, counted downwards
```

Alpha is how much paint is there. Towards the upper edge the brush strokes stop one by one. `night5.py` repeats the sculpting of the scene stroke by stroke with a second random generator for the paint, so every sculpted stroke has a colour of its own. It checks that the relief stays identical (largest difference 0.000000).

## 6. The surface of the plaster

The light states hold about 26 to 100 points per wall unit, too few for sand and scratches. Two more textures (linear data) hold these. Both already contain light and shade under the same sun, 0.5 = flat, so they are simply added to a factor on the baked light:

```
light = baked * (1 + (strokes.r - 0.5) * a + (grain.r - 0.5) * b + (grain.g - 0.5) * c)
```

| Texture | Size | R | G | Read at |
| --- | --- | --- | --- | --- |
| `plaster_strokes` | 883 x 3713 | trowel marks | how coarse the plaster is there | `(x + 15) / 30`, `-y / 126.212` |
| `plaster_grain` | 1024 x 1024, repeats | sand, pits, crumbs | lumps, long scratches | `(x, y) / 9` and, for G, `(x, y) / 15.5` |

The large forms of the trowel marks are also in the geometry of `wall_1` … `wall_7`, so they gain depth and baked shadow when the wall rises.

## 7. Loading and compression

- The PNG masters are lossless: 14 files.
- The website uses **AVIF, 4:4:4, quality 90**. The three channels are separate pictures, so chroma subsampling (always on in lossy WebP) would mix the states.

Measured on `relief_lighting_B_starry_night`, the hardest atlas, as RMS error in light units:

| Encoding | Size | Error |
| --- | --- | --- |
| PNG master | 3.84 MB | 0 |
| **AVIF 4:4:4 q90** | 0.43 MB | 0.0107 |
| AVIF 4:4:4 q80 | 0.25 MB | 0.0143 |
| WebP q90 (4:2:0) | 0.29 MB | 0.0182 |
| WebP near-lossless | 1.87 MB | 0.0071 |

All 14 textures together: 2.98 MB at 2048, 1.36 MB at 1024.

Loading in Three.js: `colorSpace = NoColorSpace`, `flipY = false`, mip maps on. Decode the image without colour management (`createImageBitmap` with `colorSpaceConversion: 'none'` and `premultiplyAlpha: 'none'`).

## 8. Checks

- The deployed GLB was loaded in Three.js: 28 meshes, no invalid numbers, every object only moved in x and y, region ids constant within each region.
- Nothing in the lighting exceeds the storable range (0 % of texels above 1.6).
- Blending two neighbouring states against a real render at 50 % height:

| Scene | Error with six states | Error with only 0 % and 100 % |
| --- | --- | --- |
| Still life | 0.0111 | 0.0890 |
| 707 | 0.0108 | 0.0827 |
| Tennis | 0.0096 | 0.0777 |

  RMS in light units, 1 = flat wall. Six states are about eight times closer to the truth than two.
- 48 against 128 render samples: difference at most 0.0067, no bias.

## 9. Limits of this approximation

- One light direction. The baked light cannot follow a moving light.
- States are linear in between. Moving shadow edges cross-fade instead of sliding; section 8 has the measured error.
- Where `h` changes across a scene, a shadow is right for its own height, not for that of the neighbour casting it. With soft, wide masks this is hard to see.
- Baked lighting already contains the occlusion. Do not multiply it with `aoMap` again.
- The normal map was made for the raised state. Scale its X and Y by `k` too, so that fine detail calms down with the relief.
