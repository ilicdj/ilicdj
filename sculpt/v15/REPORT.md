# Creative wall V15: the broken glass is glass

Version 14 with the same broken glass, now clear. Arrangement, place and print stay. `sculpt/v14` stays as it was; the master of version 13 is only read. All 28 other meshes are the same to the
last digit in both models, the hat is the same to the last digit in the master.

## Why it looked like a shell

The website never used the exported material. It knows meshes by the name of their material and gave this one the colour of the plaster, opaque; alpha, roughness and transmission in the file had no
effect. There was no geometry behind the pieces, but the plaster under them had been photographed with the glass as a solid block, and its print counted as a post that stands on the bench.

| Changed | Where |
| --- | --- |
| a material of its own: clear, bends what lies behind, dark thin edges, light on lip and breaks | `app/wall/glass.ts`, numbers in `glass` in `wall.config.ts` |
| light goes through: the bench is photographed without the glass, and only the places where it touches down stay dark | `CLEAR=1` in `gbuffer.py`, `contact15.py` |
| softer shadow of glass, and the print no longer throws one of its own | `shadows.glass`, `height.ts` |
| the exported file says glass as well, for other viewers: transmission 1, roughness .05 | `slim.py` |

## What changed in the shapes

| Piece | |
| --- | --- |
| `main` | the crack at its left runs on under the rim: 1.95 instead of 1.29 of the old lip are left, enough for it to curl round. It stands a little further left, so that the curved heel of the foot shows at its right |
| all lips | round, in ten steps instead of six flat ones. The mask knows the way over them, so the line of light keeps its place |
| `foot` | its one standing piece of wall is lower |
| `lower` | raised by 9 degrees at its far end. It lies on the chip `t3`, which is pushed under it until both touch |

## Scripts

`cracks15.py`, `glass15.py`, `compose15.py`, `look15.py` as in version 14. New: `contact15.py`. The commands are in `app/wall/README.md`.

## Things to know when changing it

- Clear glass on a bright bench is seen by its dark thin lines, not by its light ones. Without the darker lip and breaks it is gone at the size of the page.
- What is seen through the glass must go through `shoulder` once, not twice. Twice turned the warm bench green.
- Nothing else may be drawn in front of the glass without writing depth: the glass is blended after everything opaque.
- The order of its triangles is found once in `farFirst`. That is only right as long as nobody can look at the wall from the side.
