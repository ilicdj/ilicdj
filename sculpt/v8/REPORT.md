# Creative wall V8: the bench under the bough

Version 7 with three corrections: the forehead protector hangs from one end, the frogs have real legs, and a squirrel sits where a bird was taking off. `sculpt/v7` stays as it was.

Tree, plaster and the way one scene flows into the next come first. The references are there for a second look.

| Scene | What it is now |
| --- | --- |
| Guitar | Only neck and head, entering from the left edge at 33 degrees. The cut lies outside the wall. |
| Bough | One piece of wood. It grows out of the wall at the lower right, arches over the hat and runs on to the left above the whole bench. Kunai, sign, bird and squirrel are on it. |
| 707 | The original plaque, cut out of the old group with everything carved on it, at 78 %, on two cords from the left half of the bough. Old bough, birds and leaves are gone from below the bench. |
| Bird | On the outermost twig, looking out over the wall. Unchanged. |
| Squirrel | Sits on the rising part of the bough, hands at its chest, head to one side, and looks at the thing that hangs from the kunai. |
| Forehead protector | As if laid flat and picked up by the very end of one strap: strap, plate on edge and free strap hang in one line. The kunai comes from the upper right and goes through that end into the front of the bough. Nothing else touches the wood. |
| Frogs | A body in the round after the two grey references, both looking the same way, turned towards the open part of the bench and pressed into relief. Plain plaster in every state. Every leg has a shoulder or thigh, a bend and a wrist or heel; toes differ in length and lie flat on bench or back. |
| Glasses | One is whole: the mesh of version 6 at 58 %, flatter, against the wall and behind leaves. Of the other a ragged foot and pieces of its wall are left. |
| Git | A rabbit asleep where a bird was landing. |
| Hat, tennis balls, tech, night | Unchanged. |

## How it is made

| File in `scripts/` | |
| --- | --- |
| `layout7.py` | where things are; what is kept of version 6, and how: `keep_one_glass`, `cut_sign` |
| `scenes7.py` | the changed scenes. The bench is `still7`: `bough`, `animals`, `protector`, `kunai`, `cord`, `broken` |
| `frogs7.py` | the frogs, built from distances, and their way into the relief |
| `squirrel7.py` | the squirrel, built in the same way |
| `glass7.py` | the pattern of cracks. Glass and print are cut along the same cracks, so a berry can be split between two pieces that fit |
| `look7.py`, `look_scene7.py`, `look_master7.py` | frogs or squirrel alone in grey; the unfused scene through the page camera or from the side; the finished master from the side |
| `look_frogs7.py` | the frogs in grey from both reference angles, next to the references, with their outlines laid over each other |
| `build7.py`, `compose7.py`, `check7.py` | builds one scene; puts them into a copy of the version 6 master; measures what had to stay the same |

The commands are in `app/wall/README.md`. The master of version 6 is only read.

Two things to know when changing forms:

- The site takes shadows from the height seen from the front. A thin thing that hovers far off the wall gets a ragged edge, so such things stay low. The kunai is the exception on purpose: it really stands off the wall.
- Lines narrower than about 0.025 units are lost when the clay is fused. Finer bodies go in on their own, see `apart` in `build7.py`.

The mesh `door` is only the plaque now. It keeps its name and material, so nothing that looks for it has to change.
The cloth carries a muted blue in `fresco_pigment`. Berries on the pieces use the regions the old pieces had. No new region, material or interaction.
The old light atlases inside the master (`tech_and_interests_*`) still show version 6. The changed scenes point to a neutral spot in them; the website does not use them.
