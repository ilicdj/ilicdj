# Creative wall V6

Feedback on V5 and what became of it. Measured values are from this computer (GTX 1650 Super, 75 Hz screen).

## Requested and done

| Request | Result |
| --- | --- |
| The hat: no flowers, only one red stripe | All flowers and the linen band are gone. One plain red ribbon, nothing else. |
| Strawberries only in the upper area of the glasses | They sit between 71 and 94 % of the height, large and small by turns. Clear glass below. The pale strawberries of the far side are gone. The second glass is still broken, and its fallen piece keeps one strawberry. |
| Less texture on the wall | Trowel marks at 0.36 (V5: 0.95 at rest, 1.1 raised), sand at 0.2 (V5: 0.6). |

The hat and the glasses are our own designs. The hat has a creased crown and a brim turned up on one side.

## Also fixed

With less texture a faint horizontal line became visible where the bare wall meets the Starry Night. The bake had a dark hairline there. Its strength went from 3.2 to 0.2 of 255.

## Files

| File | |
| --- | --- |
| `sculpt/v6/creative-wall-v6-master.blend` | editable master, about 494 MB, kept on the computer only |
| `app/assets/creative-wall-v6.glb` | full wall with normal and roughness maps |
| `sculpt/v6/creative-wall-v6-shader-guide.md` | textures, formulas, masks, colours |
| `sculpt/v6/scripts/` | `still6.py`, `build6.py`, `assemble6.py` are new, `still4.py` has the flat ribbon |
| `sculpt/v5/website-v5/` | the complete V5 website files |

## Measured

| | Result |
| --- | --- |
| Sideways movement while scrolling | 0 pixels at 1440 x 810, 846 x 889 and 375 x 812, about 235 frames each |
| Panel joins at rest and raised | no opening at any of the seven |
| Frame time, scrolling with a moving pointer | desktop: median 13.3 ms, worst 13.6 ms. Phone size: median 13.3 ms, worst 13.4 ms. 13.3 ms is the limit of this screen |
| Download | desktop 10.7 MB (V5: 10.8), phone 6.3 MB |

## Not tested

Real phones and touch, Safari, Firefox, other graphics cards.
