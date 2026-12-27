# Creative wall V13: the first light of the afternoon

Version 12 with one addition: the orange glass lamp VARMBLIXT (IKEA 804.991.99, Sabine Marcelis) between guitar and tennis balls. `sculpt/v12` stays as it was, its master is only read. All 28 older meshes are the same to the last digit in both models.

| Part | What it is |
| --- | --- |
| `lamp_shade` | the glass: rear edge, full shoulder, level crest, one unbroken curve into the opening and out again behind it |
| `lamp_mount` | collar, plate, the thin lip behind the glass, and a foot that goes 0.026 units into the plaster |

## Proportions

Real lamp 30 × 11 cm. Measured on IKEA's front view, level side view and view from behind; photographs were only looked at, none is in the project.

| | Real | Share of the diameter |
| --- | --- | --- |
| Depth with mount | 11 cm | 0.367 |
| Widest, 5.9 cm from the wall | 30 cm | 1 |
| Crest ring | 18.2 cm | 0.607 |
| Narrowest opening | 5.5 cm | 0.183 |
| Lip of the mount, 1.4 cm from the wall | 26.7 cm | 0.89 |

It hangs at x 0, y −91.4 and is 4.4 units wide: 301 px in a frame of 1896 × 738. 4.4, 4.8 and 5.2 were compared at the same place; the smallest leaves the most plaster around glass and shadow and does not outweigh the balls.

## How it is made

| File in `scripts/` | |
| --- | --- |
| `lamp13.py` | the cross-section in centimetres, turned round its axis. `DIAMETER` and `CENTRE` say how large and where; the same numbers stand in `lamp` in `wall.config.ts` |
| `look13.py` | the lamp in plain grey without its light: front, quarter, side, seat, hole |
| `compose13.py` | hangs it into the master of version 12, among the coloured parts: it darkens the plaster round it in the front views but is not in them |
| `check13.py` | compares two models mesh by mesh |

Only band 7 and `fresco_form_2` have to be made again. The light model gets the same cross-section in fewer steps, not a thinned mesh.

## Things to know when changing it

- The second uv set is no texture place: u is the way along the cross-section, v the direction that faces. The shader makes the normal from it, because the normals in the file are too coarse for glass.
- The plaster under the lamp lies between .035 and .068. Elsewhere on the wall `WALL` and `SINK` have to be looked up again.
- Bright orange light on pale plaster turns to cream if every channel is held back by itself. `shoulderOfHue` in `tsl.ts` keeps its colour.
