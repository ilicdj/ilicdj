# Creative wall V12: a nap, and a lifted chin

Version 11 with two animals exchanged. `sculpt/v11` stays as it was, its master is only read.

| Part | What it is now |
| --- | --- |
| Squirrel | Fast asleep on its back, head uphill, about 85 % as large as before and close to the wood. Both eyes closed, one paw on the chest, the other a little lower on the belly, legs in a loose bend, the tail along the bark with only its tip curled up. It is meant to be found on a second look; bough and plaque come first. |
| Seal | Body, flippers, place and the turn to the right as in version 11. The chin is lifted and free of the chest, the lids are higher and thinner, the corners of the mouth turn up a little. The muzzle points to the right; only the eyes go down to the place beside its right front flipper. |
| Everything else | The same to the last digit, also inside the meshes `dash` and `still`. |

## How it is made

| File in `scripts/` | |
| --- | --- |
| `squirrel12.py` | the squirrel. It borrows paws, feet and the way onto the bough from `squirrel11.py`. `shut()` makes a closed eye |
| `seal12.py` | the seal. `TARGET` is the point its eyes look at, `TURN`, `DOWN` and `LEAN` turn its head |
| `parts12.py`, `compose12.py`, `check12.py`, `look12.py` | as in version 11 |

`eyes11.py` of version 11 is used for both. Bands 3 and 8 of the wall show the two animals. The light model keeps `dash` and `still` from the light file of version 11 and exchanges only the animals in them, see `slim.py`.

## Things to know when changing them

- A seal looks sad when three things come together: a lowered chin, a heavy upper lid, and corners of the mouth that hang. Awake is a thin, higher lid; the eye itself keeps its size.
- The line of a closed eye is about one and a half points wide in the light maps. Much finer and it is gone there.
- An arm behind the head, a raised knee or a high tail turn a resting animal into one that poses.
