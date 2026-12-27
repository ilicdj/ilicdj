# Creative wall V14: the broken strawberry glass

Version 13 with one change: the intact tumbler at the left end of the bench is gone, and so are the old pieces beside it. What lies there now are the remains of exactly one glass. `sculpt/v13`
stays as it was, its master is only read. All 28 other meshes are the same to the last digit in both models; the hat, which shares a mesh with the fruit, is the same to the last digit in the master.

| Piece | What it is |
| --- | --- |
| `main` | the one to discover: the old lip in a smooth arc, under it a nearly whole strawberry with a small bite out of its lower edge. It leans against the foot |
| `upper`, `lower` | a break runs straight through a second strawberry. Both halves lie on the bench, a narrow gap between them, one turned a little |
| `foot` | the heavy bottom without its front corner. The wall is broken off all round but for one short jagged stretch at the back left |
| `plain`, `splinter` | clear glass from the far side. A leaf hangs over the first |
| `bitten` | the chip with the red that is missing from the main strawberry |
| `t1` `t2` `t3` `t5` | tiny chips. The last one has strayed |

## Proportions

Curve, facets, foot, thickness of the wall (.062), lip and print are those of the tumbler, in the size it had on the bench. The numbers come from `still4.py` and `still6.py` of version 6, not from
a tracing. `reference/tumbler-v13.blend` keeps the tumbler as it stood, glass and print; it is not part of any export (and not in Git, like all .blend files).

## How it is made

| File in `scripts/` | |
| --- | --- |
| `keep14.py` | puts the tumbler aside, and lists what is in the two meshes that change |
| `cracks14.py` | the unrolled glass with its print, and one set of cracks over it. Pieces are loops of cracks, so neighbours share every point of the edge between them. Run alone it draws the map |
| `glass14.py` | pieces with two faces, a thin broken edge and the old lip; the foot; how everything comes to rest; the way into the relief |
| `look14.py` | the pieces alone on a level floor, for form, thickness and contact |
| `side14.py` | the finished relief from the side |
| `compose14.py` | exchanges the glass in a copy of the version 13 master |
| `around14.py` | after `gbuffer.py`: gives every pixel away from the glass its old value back, so no render noise changes the rest of the wall |
| `check14.py` | compares two models mesh by mesh, and looks for print that does not lie on glass |

The chain: `compose14.py`, `gbuffer.py` for bands 8 and 9, `around14.py`, `craft.py` jobs `form_2` and `front`, `web.mjs`, `slim.py`, `check14.py`, `still.mjs`.

## Things to know when changing it

- Everything is laid out in a plain room with a level floor. `settle()` lets a piece come to rest on that side of its hull which carries its middle; the main piece is pushed back until it touches the
  foot. The room is then seen from 30 degrees above and pressed flat. Only this angle together with this flatness gives the slope of the bench, so change neither alone.
- `MAIN` decides whether the glass is found. Turned towards the sun its face is as bright as the bench and the lip disappears; turned a little away the face is a shade darker, and lip and right break
  catch the light. A lean of less than about 45 degrees shows the lip as a straight line instead of an arc.
- Broken edges have 1.25 added to the first number of the mask. The material reads there where glass is freshly broken, see `glass` in `wall.config.ts`.
- The light model is not thinned. It has the same pieces, cut along the same lines in fewer steps.
