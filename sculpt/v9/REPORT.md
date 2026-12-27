# Creative wall V9: the whole logo, a seal and a whale

Version 8 with two local changes. `sculpt/v8` stays as it was, its master is only read.

| Scene | What it is now |
| --- | --- |
| VS Code | The lower left arm is back. It had been there since version 2, but the rear ribbon sloped into the wall behind the crossing. It now runs on at an even height, passes behind the front ribbon with a small crease and ends in the tip of the logo. The other two pieces, branch and leaves are unchanged. |
| Branch (`dash`) | Dashboard, chart, pie, sliders and filter are gone. A seal rests on the bend and looks down at a whale that carries nine containers. Branch, leaves, wren and the refresh sign are the same. |
| Icons (`icons`) | Unchanged to the last digit, like the other 40 objects of the master. |

## How it is made

| File in `scripts/` | |
| --- | --- |
| `scenes9.py` | both scenes. They still call the code of version 6; only the rear ribbon is replaced and the five signs are left out |
| `seal9.py` | the seal, built from distances like frogs and squirrel. Head, eyes, brows, muzzle and whiskers follow the seal in the official Podman artwork |
| `whale9.py` | the whale. Outline, eye, smile and boxes are measured in the supplied picture; `COLUMNS`, `ROWS` and `STACK` place the containers |
| `layout9.py` | where the scenes are, and which places of the bare wall forget the old signs |
| `build9.py`, `compose9.py`, `check9.py` | builds one scene; puts both into a copy of the version 8 master; measures what had to stay the same |
| `look9.py` | a scene before it is fused, from the front, for quick looks |

The commands are in `app/wall/README.md`.

Things to know when changing forms:

- Only depth is dark in plaster. Pupils and nostrils are therefore wells, not hollows, and the nose has a groove round it.
- Raised lines need soft flanks. A steep whisker breaks into dots in the normal map.
- Seal and whale are plain plaster in every state, like the other animals. Nothing in `fresco_pigment` belongs to them.
- The new arm is low, so `craft.py` asks less height of it before it gets its blue.
- `CALM` in `craft.py` quiets the trowel where signs have gone. Its strokes run straight and would look like their outlines there.
- `sculpt/fresco/lettering/quiet.webp` is older than this version: below the branch there is a whale now, and the plaster above the wren is free.
