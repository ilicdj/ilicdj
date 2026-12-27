# Creative wall V11: a lazy squirrel, and a seal that has noticed something

Version 10 with two animals exchanged. `sculpt/v10` stays as it was, its master is only read.

| Part | What it is now |
| --- | --- |
| Squirrel | Lies on its back along the rising bough, head uphill. One paw under its head with the elbow out, the other on its belly, one knee up, ankles crossed, the tail behind it as a plume. Half-open eyes and hardly a smile. |
| Seal | The body, flippers and place of version 10. The head is turned to the right and down, towards the open space beside its right front flipper, and throat and neck turn with it. Both eyes look at that same point. |
| Everything else | The same to the last digit, also inside the meshes `dash` and `still`. |

## How it is made

| File in `scripts/` | |
| --- | --- |
| `squirrel11.py` | the squirrel. It is laid out on level ground and then bent along the real bough, so hips and shoulders touch the bark everywhere |
| `seal11.py` | the seal. `TARGET` is the point it looks at, `TURN`, `DOWN` and `LEAN` turn its head |
| `eyes11.py` | eyes and soft lines for both, at any angle of the head |
| `parts11.py` | finds both animals inside their meshes |
| `compose11.py`, `check11.py` | puts both into a copy of the version 10 master; compares the masters point by point |
| `look11.py` | one animal in the finished scene, for quick looks |

The light model keeps `dash` and `still` from the light file of version 10 and exchanges only the animals in them, see `slim.py`. Bands 3 and 8 of the wall show them.

## Things to know when changing them

- An eye is an opening that goes straight in, seen from the page. `seen()` works out how narrow it becomes when the head turns. Whiskers on the far side of a turned head break up in the normal map, so there are none.
- The low evening sun at the squirrel draws every edge. A chin that stands forward becomes a bright grin.
- `compose11.py` begins a new mesh after taking an animal out. Otherwise the new points fill the gaps of the old ones, and the next version cannot find it any more.
