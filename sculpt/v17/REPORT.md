# Creative wall V17: a free place on the bench

Version 15 without the two frogs. Between the broken glass and the straw hat the bench is bare, for something else to come. `sculpt/v15` stays as it was, its master is only read.
The frogs were a closed body of their own inside the mesh `still`, and the bench runs on unbroken under them. So nothing had to be mended.

In the same iteration the broken strawberry glass got its material of version 14 back: opaque and pale like the plaster. The clear one was too glassy. Its pieces lie as in version 15 and its strawberries stay red at every hour.
Because it is a solid thing again, it shades the bench again, and has a shading of its own in `fresco_accents`. That is why the photograph is taken with it (without `CLEAR=1`).

| File in `scripts/` | |
| --- | --- |
| `parts17.py` | finds the frogs in the mesh |
| `compose17.py` | takes them out of a copy of the version 15 master. Every other point stays to the last digit |
| `lay17.py` | lays the new photograph of the left half of the bench into bands 8 and 9 of version 15 |
| `outside17.mjs` | after `craft.py`: outside that frame both maps keep the values of version 15 |
| `check17.py` | compares two models mesh by mesh |
| `shots17.mjs` | the bench on the page: desktop, close, light model, phone, with and without a hand |

`slim.py` leaves the frogs out of the light model too, and `craft.py` no longer has a tool of its own for their place. `sculpt/v8/scripts/frogs7.py` has to stay: seal and squirrel are built with its `Body`.
