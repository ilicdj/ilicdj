# creative-wall-v2: technical report

| | v2 | previous wall | example.glb |
|---|---|---|---|
| Triangles | 1,461,601 | 2,129,435 | 938,953 |
| Vertices (as loaded) | 932,089 | | |
| Objects | 27 | 27 | 18 |
| Materials | 6 | 1 | 6 |
| Textures in the GLB | 12 × 2048² WebP | 0 | 12 × 2048² WebP |
| UV coordinates | yes | no | yes |
| File size | 7.21 MB | 4.57 MB | 5.99 MB |

The high-resolution sculptures in the master file have 14.8 M faces.

## Files
- `app/assets/creative-wall-v2.glb`: optimized export (Draco, WebP)
- `sculpt/v2/creative-wall-v2-master.blend`: collections 01–03 are what is exported, 04 holds the high-resolution sculptures (hidden in the viewport)
- `sculpt/v2/textures/`: all maps as PNG
- `sculpt/v2/renders/`: overview, before/after pairs, inspection views
- `sculpt/v2/scripts/`: everything needed to rebuild a motif

## Texture channels
Six atlases: `tech_and_interests_a` to `_d`, `starry_night`, `bare_wall`.

| Map | Channels | In the GLB |
|---|---|---|
| `_normal` | tangent-space normal, +Y up | yes, normalTexture |
| `_orm` | R occlusion, G roughness (0.65–0.80), B metallic (0) | yes, occlusion + metallicRoughness |
| `_height_cavity_ao` | R height (0–2.5 units), G cavity (0.5 = flat), B unsoftened occlusion | no, optional |
| `_lightstudies` | R lit from the left, G from the right, B from above | no, optional (not for the bare wall) |

All maps are non-colour data. Base colour is a flat neutral grey factor (0.60, 0.61, 0.625); no light is baked into it.
UVs are front projections, about 67 px per wall unit on motifs, 101 on Starry Night, 27 on the bare wall. Faces the front camera cannot see share one neutral texel, so they rely on geometry only.

## What the reference does (measured)
Its packed textures are not normal maps: `packed_01` RGB and `packed_02` RG are near-identical greyscale views of the sculpture under different light, `packed_02` B is a low-contrast cavity channel. `_lightstudies` offers the same kind of data for this wall.

## Main sculptural changes
- Branches rebuilt: varying sections, splitting and closing strands, knots, collars at forks, ends that sink into the wall
- Leaves in five structures (open, folded, turned, curled, bud), some barely emerging
- Birds with feathers laid individually over a body mass
- Two straight drinking glasses with a strawberry plant in relief, one broken, with shards
- Straw hat with a coiled braid that follows the crown and brim
- Lotus, cupped pads, tapering water strokes instead of rings
- Starry Night laid down stroke by stroke, fading into calm wall
- Pressed-leaf stamps, crumbs and halos removed from the bare wall

## Checks on the exported file
Loaded fresh: no invalid geometry, no non-finite values, same triangle count and bounds as the master. Neighbouring wall bands and footer parts share edge points. Viewed with and without textures, under soft, left and right light, and obliquely.
Not checked: loading in a browser or three.js, and frame rate.

## Acceptance questions, honestly
Met: 1, 2, 3, 4, 5, 6, 9, 10, 12, 13, 14, 15, 16.
Partly: 7 (companions and pineapple are still smooth), 8 (slab faces share a similar paddled texture), 11 (guitar and racket are objects on a wall more than scenes).
Not fully: 17. The reference still has richer secondary modelling, especially in fur, bark and overlapping layers.

## Remaining limitations
- Palm leaflets merge near the stem
- Small lettering reads close up, but is faint at website distance
- The 24 on the racket loses contrast against the strings at website distance
- Faint contact edges remain round a few forms (palm, hat branch)
- All 1.46 M triangles are drawn if the whole wall is on screen; motifs are separate objects so step 2 can skip hidden ones

## Missing from the original brief
Ring, leaf headband and the music scene (which held the deadmau5, Red Hot Chili Peppers and Joy Division references) were removed at your request in iterations 2 and 3. Everything else in the brief is represented.

## Own designs, not replicas
Glasses, straw hat, pineapple, the terminal's friend, birds and the 707 sign. No geometry or texture from example.glb is used.
