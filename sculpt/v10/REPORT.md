# Creative wall V10: a calm seal, and colour for the whale

Version 9 with two changes. `sculpt/v9` stays as it was, its master is only read.

| Part | What it is now |
| --- | --- |
| Seal | Sculpted again in the same place, size and pose, after photographs of harbour seal pups: rounded skull and full cheeks, a neck as thick as the head, dark eyes under a soft lid that both look down to the whale, a V-shaped nose, two whisker pads, a short closed mouth. Broad flippers with a different bend each, a belly that gives on the wood, hind flippers as a ridged pair. Plain plaster in every state. |
| Whale | Not one point has moved. It regains its blue under the visitor's hand, like Git and VS Code. |
| Everything else | The same to the last digit, also inside the mesh `dash`: branch, leaves, wren. |

## How it is made

| File in `scripts/` | |
| --- | --- |
| `seal10.py` | the seal |
| `parts10.py` | finds the seal inside `dash`. It is a closed body of its own there |
| `compose10.py` | takes it out of a copy of the version 9 master and puts the new one in |
| `docker10.py` | writes `marks_whale.json`: outlines of the blue, from the same numbers the whale was built from |
| `check10.py` | compares both masters point by point |
| `look10.py` | the seal in the finished scene, for quick looks |

The light model keeps `dash` from the light file of version 9 and exchanges only the seal in it, see `slim.py`.

## The colour of the whale

There is no new code for it. Logos and plants have their pigment in one picture, `fresco_pigment`, and the shader reads it at the place on the wall.
The whale is one more motif in that picture, so cursor, falloff, timing and the way back to plaster are those of Git and VS Code.

- Its colours are the entries `body`, `line`, `pupil`, `seam`, `rim`, `face` and `rib` of `INK` in `craft.py`. Jaw and the white of the eye stay bare plaster.
- It is not listed in `colouredMotifs`, so no colour wanders over it by itself: without a hand it is plain. To let it take part like the logos, add `{ name: 'docker', x: -7.4, y: -50.2, size: 3.3 }` in `wall.config.ts`.
- The narrow gaps between the rows of containers stay pale. The shader gives no pigment to places something else stands in front of, and it counts these gaps among them, as it does the fold of the VS Code logo.
- With reduced motion, and in the still image, it is softly blue like the other logos.

## Things to know when changing the seal

- Eyes and nostrils are wells that go straight in. A slanted wall breaks into dots at the rim.
- `LOOK` is the direction of both eyes, seen from the page.
- Shadows of the sun decide the expression. Judge it on the page, not in Blender.
