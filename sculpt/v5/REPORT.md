# Creative wall V5

Feedback on V4 and what became of it. Measured values are from this computer (GTX 1650 Super, 75 Hz screen).

## Requested and done

| Request | Result |
| --- | --- |
| The page moves sideways while scrolling | The camera followed a zigzag path between -7.2 and +7.2 units to visit each motif: strongly in narrow windows, up to about 60 pixels on wide ones. The path is removed. The camera only moves up and down, and every screen shows the full width of the wall. |
| The wall is too smooth | 3,400 overlapping trowel strokes that flow round the motifs, hairline cracks, places where a flake came off, and a fine layer of sand, pits and scratches. The large forms are also in the geometry. Raised sculptures shed most of it, so their own detail stays clear. |
| The birds are copies of each other | All eight are new, each with its own pose: a singer (TypeScript), a curious wren (analytics), one just landing (Git), a pair under one wing (707), and three swallows, gliding, climbing and diving. |
| Glasses: strawberries only | No vine, no blossoms. Twelve strawberries of different sizes tumble round each glass, in a different arrangement on each. The second glass is still broken. |
| The hat should have red | The green band is gone. Linen band, four red poppies, a brim turned up on one side. |
| Remove the 24 from the tennis balls | Removed. The felt runs over the whole ball. |
| Colour for the Starry Night | Every sculpted brush stroke has its own colour. It returns under the pointer and fades like the other colours. |

The hat and the glasses are our own designs. They are not replicas of the two reference pictures.

## Files

| File | |
| --- | --- |
| `sculpt/v5/creative-wall-v5-master.blend` | editable master, about 495 MB |
| `app/assets/creative-wall-v5.glb` | full wall with normal and roughness maps |
| `sculpt/v5/creative-wall-v5-shader-guide.md` | textures, formulas, masks, colours |
| `sculpt/v5/scripts/` | `birds5.py`, `still5.py`, `skin5.py`, `grain5.py`, `night5.py`, `paint5.py`, `build5.py`, `assemble5.py` are new |
| `sculpt/v5/textures/`, `sculpt/v5/lighting/` | lossless masters |
| `sculpt/v4/website-v4/` | the complete V4 website files |

## Measured

| | Result |
| --- | --- |
| Sideways movement while scrolling, down and up, fast and slow | 0 pixels in 235 frames each at 1440 x 810, 846 x 889 and 375 x 812 |
| Panel joins, desktop and phone model, at rest and raised | no opening. One row first reported hits: red strawberries trip the magenta detector. Repeated without colour: 0 |
| Lines during live scrolling | 0 in 440 frames |
| Frame time, scrolling with a moving pointer | desktop: median 13.3 ms, worst 13.6 ms (619 frames). Phone size: median 13.3 ms, worst 13.5 ms (838 frames). 13.3 ms is the limit of this screen |
| Relief up to 90 % / back under 5 % | 118 ms / 791 to 797 ms |
| Colour up to 90 % / back under 5 % | 318 to 346 ms / 1.0 to 1.4 s |
| WebGPU against WebGL 2 | mean difference 0.08 of 255 |
| Paint and relief of the night | relief identical to V4, largest difference 0.000000 |

| Download | V4 | V5 |
| --- | --- | --- |
| Desktop | 9.0 MB | 10.8 MB (model 6.98, light 2.83, plaster 0.59, night 0.40) |
| Phone | 4.7 MB | 6.3 MB (model 4.02, light 1.29, plaster 0.59, night 0.40) |

One frame of 3.9 seconds appeared in a phone test directly after the join scan, which leaves a long queue of picture readbacks. It did not come back in two runs on a fresh page.

## Not tested

Real phones and touch, Safari, Firefox, other graphics cards.

## Known weak points

- On phones the whole width is visible now, so the motifs are small.
- The guitar's light picture lost 12 % of its sharpness, because the new birds need more room in the same texture.
- Vue, VS Code, the pineapple and the palm are unchanged since V4 and simpler than the new scenes.
- The clear glass is a painted effect without refraction.
