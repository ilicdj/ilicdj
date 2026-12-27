# Creative wall V16: the beetle arrow

Version 15 with one new, small relief in the bare plaster under the 707 plaque: the arrow from JoJo's Bizarre Adventure. All older meshes are the same to the last digit in both models. The master of
version 15 is only read. In the same iteration the broken strawberry glass got a colour that never fades; that is one word in `wall.config.ts` and has nothing to do with the sculpture.

## Where it is

Its middle hangs at x -4.39, y -107.16 and it is 2.64 units wide, 85 % of the frame that was drawn for it: `PLACE` and `WIDTH` in `arrow16.py`. The point is 0.23 units from the foot of the glass. Nothing
stands further off the wall than 0.30 units.

## How it is made

| File in `scripts/` | |
| --- | --- |
| `outline16.py` | every line of the illustration, traced in its own pixels: outside, bevel, neck, beetle, ornament, collar, shaft |
| `arrow16.py` | the relief over these lines, which clay carries which colour, and the way onto the plaster |
| `look16.py` | the arrow alone in plain clay |
| `compose16.py` | sets it into a copy of the version 15 master: `arrow` for the website, `arrow_high` for the photographs |
| `lay16.py` | lays the new photograph into those of version 15. Only a frame around the arrow changes, the contact shadows of the glass stay |
| `outside16.mjs` | after `craft.py`: gives `fresco_form_2` its old values back everywhere outside the arrow |
| `colour16.py` | writes `fresco_arrow` and `fresco_arrow_form`, its colours and slopes seen from the front |

## Its colour

At rest it is plaster like the frogs. Its colours come under the hand like those of Git and the whale, with the same material and timing. They have a small picture of their own, `fresco_arrow`, 96 pixels
to the unit, because `fresco_pigment` has 24 and the ornament would be lost in it. For the same reason its slopes come from `fresco_arrow_form`, 160 to the unit instead of 64. Together 37 kB. The colours are
`INK` in `arrow16.py`. The faint pigment that the late afternoon brings out on the hat is held back here (`waits` in `pigment.ts`), so the arrow is plain until a hand comes. It is not listed in `colouredMotifs`, so no colour wanders over it by itself.

## Things to know when changing it

- The perspective of the illustration is kept, with the thickness of the blade it shows. The lines are not symmetrical, and should not be made so.
- The channels of the ornament are about two pixels wide in the light maps. Narrower ones are gone there.
- Sun comes along the arrow from its shaft. High forms would lay their shadow over the whole blade, so the beetle stays low.
