# Creative wall V3: technical report

## Files

| File | What it is |
| --- | --- |
| `sculpt/v3/creative-wall-v3-master.blend` | Editable master with the high-resolution sculptures (14.8 million faces) |
| `app/assets/creative-wall-v3.glb` | The whole wall with normal and ORM maps |
| `app/assets/typescript-v3-benchmark.glb` | Benchmark 1, alone |
| `app/assets/still-life-v3-benchmark.glb` | Benchmark 2, alone (you called it `anime-v3-benchmark.glb`, see "Still life" below) |
| `sculpt/v3/lighting/` | Lossless lighting states |
| `sculpt/v3/creative-wall-v3-shader-guide.md` | How to read the masks and the lighting |
| `sculpt/v3/renders/` | Inspection and comparison renders |

Nothing from earlier versions was changed.

## Numbers

| | Reference | V1 | V2 | V3 |
| --- | --- | --- | --- | --- |
| Triangles | 938,953 | 2,129,435 | 1,461,601 | 1,496,499 |
| Vertices | 623,082 | 1,149,764 | 932,089 | 926,600 |
| Meshes | 18 | 27 | 27 | 28 |
| Materials | 6 | 1 | 6 | 9 |
| Images | 12 | 0 | 12 | 13 |
| File | 5.99 MB | 4.57 MB | 7.21 MB | 7.13 MB |

V3 textures: six atlases at 2048 x 2048, each with a normal map and an ORM map (R occlusion, G roughness, B metallic, always 0), plus one mask of 1000 x 907 for the tennis balls (R felt, G seam). All plaster materials are one look; there are several because each uses another atlas.

Colour targets and mask ids are listed in the shader guide, section 5.

## What is new in the sculpture

- **TypeScript scene**: rebuilt as one limb that grows, twists and thins out, with knots, folded leaves at different heights, two blossoms and a bird with a carved wing. The tile rests in the fork and is partly covered.
- **Still life**: new. A ledge, two tumblers with a wild strawberry runner, one of them broken with its pieces beside it, a straw hat with a braided cord, spectacles, a key tag with 707, and a strawberry plant that frames the scene.
- **Guitar**: new, from published Stratocaster dimensions: 25.5 inch scale, 21 frets at their calculated positions, three single coils with the bridge pickup slanted, six saddles, six tuners in line, a jack plate with an empty jack. No cable, no lettering.
- **Tennis**: racket gone. Three balls at different depths, continuous seams, 24 carved into the front one.
- **Companions**: the terminal character with a pixel cat beside it.
- One pineapple remains, the Pinia one.

## Checked against your list

| Requirement | Result |
| --- | --- |
| Racket removed, three balls instead | yes |
| 24 readable, also while the relief rises | yes, clearly from 20 % height (checked in the browser at 0, 20, 40 and 60 %). In the flat wall it disappears |
| Guitar cable removed, empty jack kept | yes |
| Six strings, three single coils, six tuners in line | yes |
| Fret spacing | computed: distance from the saddle line = 25.5 in / 2^(n/12) |
| Guitar body | 12.8 in wide, drawn from published dimensions. No photo was traced or saved |
| One pineapple only | yes |
| Terminal character kept | yes, with a companion beside it |
| Colour masks survive export and load in Three.js | yes, the website uses them |
| Six lighting states line up | yes. A 50 % state blended from 40 and 60 differs from a real one by 0.012 (RMS, 1.0 = flat wall) |
| Resting state | no flicker between surfaces seen in the browser |

`renders/compare_*.png` show V1, V2 and V3 in the same plaster and light. The Immersive Garden file is compared in numbers only: I did not make pictures of their sculpture.

## Still life and companions: my own designs

The tumblers, hat, spectacles and pixel cat are original objects on your themes, not copies of the props and characters you named. That is why the hat cord is indigo, the lenses are amber and the cat is teal. All of these colours are single values in `app/wall/wall.config.ts`.

## Weakest points, and what was done

**TypeScript scene**

1. The bird's wing was a set of separate shells with ragged edges. Recarved as one surface with feather rows.
2. The scene overlapped the Vue composition above it. Moved; the overlap is now zero.
3. The bark is still calm for a limb this thick, compared with the older branches further down. Not changed: more texture would compete with the tile.

**Still life**

1. The hat brim dipped up to 0.17 units below the wall and looked sliced. Tilted and lifted; it now clears the wall all round.
2. Five trowel sweeps read as swollen shapes. Three remain, less than half as high and wider.
3. The glass was inside out, so browsers showed its inner side. Turned, along with the pixel cat. The assembly now checks every coloured part.

## Remaining limits

- The older scenes (table, form, icons, Git, VS Code) were not resculpted. They are cleaner than in V2, but simpler than the two benchmarks.
- The edge of the guitar's fretboard is slightly wavy in extreme close-up.
- The third swallow comes close to the right end of the wall.
- Two very faint lines remain beside the tennis balls on the resting wall.
- The night scene starts along a mostly level line. Its edge now fades unevenly, but it is still the densest part of the wall.
- The glass is opaque, like alabaster. A transparent version was not made: with baked light and a flattening relief, whatever lies behind the glass would have no correct lighting.
- The wall does not include these earlier motifs: Deadmau5, Red Hot Chili Peppers, Joy Division, the Naruto headband and bird, and the ring. The bird and the sash on the ledge are my own designs.

## If you continue

1. Recarve the form and the table with the method used for the TypeScript scene.
2. Bring one or two accents into the tech half. At the moment most of the colour is in the lower half.
