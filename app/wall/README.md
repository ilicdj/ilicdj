# The Living Fresco

A wall of memories, carved in plaster and shown by light. The sculpture never moves. The page moves the sun, the visitor's
hand turns it a little, and what is looked at for a while regains its old pigment.

## Start

```
npm run dev -- --port 3002
```

`npm run build` and `npm run preview` give the production version.

## Art direction panel

Development only. Open `/?debug=true` or press **Shift + D**.

- *Time and environment*: stay at any hour and walk along the whole wall in that light.
- *View*: normals, occlusion, shadows, leaves and window, masks, pigment field, every texture layer, height field; other shadow methods for comparison.
- *Light*, *Plaster*, *Pigment*, *Night*: everything that can be tuned. *Copy settings* puts all values on the clipboard, for `wall.config.ts`.

`/?quality=light` shows the phone version, `/?renderer=webgl` the WebGL 2 fallback. In the console, `__wall` is the engine and `__fresco` holds all uniforms.

## Where things live

| File | Job |
| --- | --- |
| `app/wall/wall.config.ts` | **Every number and colour you would want to change**, and the hours of the day |
| `app/wall/day.ts` | Time of day, the visitor's hand on the sun, clouds |
| `app/wall/height.ts` | How far every point stands out, taken once from the model |
| `app/wall/shadows.ts` | Moving shadows, unseen leaves and window |
| `app/wall/plaster.ts` | Surface of the plaster at four scales |
| `app/wall/attention.ts` | Where the visitor has really looked |
| `app/wall/pigment.ts` | Which part regains which colour, and how it grows out of the grooves |
| `app/wall/night.ts` | The painted night that gives light itself |
| `app/wall/lamp.ts` | The orange glass lamp: its own glass, and its light on the plaster |
| `app/wall/lettering.ts` | Letters cut into the plaster, from the distance fields in `public/wall/type` |
| `app/content/inscriptions.ts` | **All words on the wall, and where they stand** |
| `app/components/WallNote.vue`, `InkSign.vue` | Longer texts that open from a line, and the sign that opens and closes them |
| `app/components/WallLoader.vue` | The groove that fills with pigment while the wall is loading |
| `app/composables/useCarvedLetters.ts` | Hands the browser's own type over to the renderer |
| `app/wall/materials.ts` | Puts the parts above together into one material |
| `app/wall/engine.ts` | Owns the scene, runs one frame |
| `app/wall/camera.ts` | Framing per screen shape, scroll position to place and hour |
| `app/wall/assets.ts` | Loads the model and the maps |
| `app/wall/debug.ts`, `compare.ts` | Panel and shadow comparison, never part of a production build |
| `app/composables/useCreativeWall.ts` | Connects the engine to Vue, cleans up on leaving |
| `sculpt/fresco/scripts/` | Makes the maps from the Blender master |

`engine.ts` knows nothing about Vue, and no Three.js object is reactive.

## While it loads

A groove in the bare plaster fills with pigment (`WallLoader.vue`). Four fifths of it are the download, counted in bytes against
`assets.sizes` in `wall.config.ts`; after making the maps or models again, bring those numbers up to date. They may be a little off.
The last fifth is unpacking and compiling. It is one slow CSS transition, because the page itself stands still meanwhile.
The groove appears after a third of a second, so a wall from the cache comes without it.

## The words on the wall

All texts are in **`app/content/inscriptions.ts`**, once each. Change `text` there; heading, screen readers and carving follow.
Lines still to be written carry `placeholder: true`. `wide` and `tall` say where a block stands, in wall units; longer texts wrap
inside `width`. `sculpt/fresco/lettering/quiet.webp` shows which plaster is empty.

### Longer texts

`more` on any line puts a small button behind it, which opens a patch of plaster with the longer text:

```ts
{ as: 'p', face: 'mano', text: 'A few words about the tools.', size: NOTE, more: `
  First paragraph.

  An empty line begins the next one.
` }
```

The title is the heading of the block. For another one write `more: { title: '…', text: '…' }`. Upright phones show the button
even where `wideOnly` leaves out the line. `sculpt/fresco/scripts/slab.mjs` makes the picture of the plaster.

### Faces

- **Fresco Incisa** is cut into the plaster: name and headings. **Fresco Mano** is written on it: one short personal line. Neither is for running text or navigation.
- The words are ordinary HTML, sent by the server. `useCarvedLetters.ts` reads where the browser has set them and has the same letters cut into the wall (`app/wall/lettering.ts`). In the frame in which these appear, the text itself becomes transparent. It can still be selected, copied and read out.
- They stay ordinary text without JavaScript, renderer, font or atlas, with system colours, below 22 device pixels, and in any line with a letter the atlas does not have. Both faces have 185 letters, all of Serbian Latin among them; „ is missing.
- The cut is a slope added to the normal of the plaster, so sun, shadows and hour are those of the wall. After sunset the letters turn pale. Around middle grey nothing is easy to read, so the change passes within a few pixels of scrolling: `lettering.turn`.
- `/?proof=letters` (development) shows test strings in both faces and one line the atlas cannot write.

## One frame

One clock (`app/utils/ticker.ts`), always in this order: Lenis, scroll position, camera, time of day, the hand on the sun,
attention and pigment, leaves and shadows, wall.

### Light

The sun is one direction for the whole wall. `dayKeys` holds ten moments, each tied to a distance down the wall, and smooth
curves run through them. The page ends with the wall, in evening light. (With The Starry Night it is 1.15 screens longer: at its foot the view stands still while night falls.)

A slope receives sun by its normal. Normals and occlusion come from front views of the high-resolution sculpture, in the
coordinates of the wall, so there are no tangents and no seams. Marks of the trowel, sand and pores are slopes too, not painted shadows.

### Shadows

The wall is a relief, so its height seen from the front says all there is about shadows. `HeightField` photographs the model once
on the graphics card. `ShadowField` walks from every point towards the sun and keeps how closely it passes what stands in the way:
edges are sharp where they touch and soft further off. Its texels are pinned to the wall, so nothing crawls when the page scrolls.

Compared on this wall (GTX 1650 Super, 1440 × 810, added time per frame):

| Method | Cost | Picture |
| --- | --- | --- |
| **Height field** | 0.4 ms | sharp at contact, soft with distance |
| Shadow map, 2048 | 1.0 ms | evenly soft, grey veil under raking light |
| Eight baked directions | 0.6 ms | double shadows between two directions, and 8 more channels to download |

### Pigment

`AttentionField` fills while the hand stays close and moves slowly. Past a threshold pigment appears, first in hollows and tool marks,
then in between; the most worn crests stay bare. It does not depend on the light, and the light does not trigger it.

`PigmentDrift` (drift.ts) adds soft patches to the same field that wander over the coloured motifs in view, with or without a hand.
Where the motifs are is listed in `colouredMotifs`. Reduced motion switches it off.

### The lamp

VARMBLIXT between guitar and tennis balls is the one smooth thing on the wall, and it has a material of its own: no plaster shader touches it.
Sun, room and shadows are those of the wall; what its glass mirrors is a window in the direction of the sun. Its light on the plaster
is worked out from the place on the wall, inside the material of the bare panels it reaches. Guitar and balls know nothing of it.

One number, `lampUniforms.glow`, turns up glass and wall light together. It follows from the place on the wall alone (`lamp.warms`), so
scrolling back, reloading and jumping there always find the same light. *Lamp* in the panel holds it at any strength, 0 = glass in daylight.

### The broken glass

`still_glass` is opaque and pale like the plaster; its heavy foot, the old lip and fresh breaks alone say what it is made of (`glass` in `wall.config.ts`, the part
for `glass` in `materials.ts`). Under the hand it turns a shade cooler, as glass. A clear version that bent what lay behind it was tried and discarded: too glassy.

Its strawberries never fade. `berry`, `seed` and `crown` carry `always: true` in `pigmentRegions`, and `recall()` in `pigment.ts` answers 1 for them at every hour,
with or without a hand. No other mesh uses these three; the straw hat, which shares a mesh with the print, has `straw` and `band`.

### The Starry Night is off for now

The painting is not on the wall, not loaded and not in the menu; its code is still here, commented out. Everything that belongs to it carries the words `STARRY NIGHT`:
search `app` and `sculpt/fresco/scripts` for them and take the comments off to bring it back. `night.ts` is commented out as a whole. In `assets.ts` one block has to go that leaves its three
meshes out, and `glow` in `materials.ts` becomes a `let` again. Then set `foot` in `wall.config.ts` to 133.79, and the same length in `CreativeWall.vue`, `WallInscriptions.vue` and `still.mjs`, and run `still.mjs`.

Models and pictures of the painting stay in `public/wall`. `foot` also says where the page stops: a smaller number leaves out more of the bare plaster under the bench.

### The free place on the bench

Between the broken glass and the straw hat the bench is bare, from about x −4 to 0, y −105 to −110. Two frogs sat there until version 15 and are gone from
master, models and maps. The place is meant for something else.

## Change something

| I want | Change |
| --- | --- |
| another mood at some hour | that entry in `dayKeys` |
| a stronger or calmer hand on the sun | `cursor.azimuth`, `cursor.elevation`, `cursor.response` |
| a rougher or smoother wall | `plaster.trowel`, `plaster.grain`, `plaster.coarse` |
| softer or lighter shadows | `light.softness`, `light.shadow` |
| more or less garden | `environment.leaves`, `environment.window`, `environment.clouds` |
| pigment that comes sooner, or stays | `pigment.threshold`, `pigment.emerge`, `pigment.fade` |
| more, slower or stronger colour that comes by itself | `drift.patches`, `drift.seconds`, `drift.strength` |
| another colour of hat, ribbon, berries, balls | `pigmentRegions` (linear RGB) |
| another colour of a logo, a plant or the whale | job `pigment` in `sculpt/fresco/scripts/craft.py` |
| a stronger or calmer lamp | `lamp.light` for the glass, `lamp.spill` for the plaster, `lamp.warms` for when it comes on |
| the strawberries to wait for the hand again, or another motif never to fade | `always` in `pigmentRegions` |
| a darker foot, brighter lip and breaks of the glass | `glass` in `wall.config.ts` |
| darker shadows of the glass | `shadows.glass` |
| another place, lean or gap of its pieces | `PLACE`, `MAIN`, `PAIR`, `TIP`, `REST` in `sculpt/v15/scripts/glass15.py`, the cracks themselves in `cracks15.py`; then make the maps again |
| another size or place of the lamp | `DIAMETER`, `CENTRE` in `sculpt/v13/scripts/lamp13.py` and `lamp` in `wall.config.ts`, then make the maps again |
| a longer nightfall | `night.dwell` |
| other section links | `wallSections` |

## Make the maps again

Needed only after changing the sculpture. The master of version 6 is only read by these steps.

```
# 1  the scenes that changed after version 6, and the new masters
blender -b --factory-startup -P sculpt/v8/scripts/build7.py -- <guitar | still | git> sculpt/fresco/build/v8
blender -b --factory-startup -P sculpt/v8/scripts/compose7.py -- sculpt/v6/creative-wall-v6-master.blend sculpt/fresco/build/v8 sculpt/v8/creative-wall-v8-master.blend
blender -b --factory-startup -P sculpt/v9/scripts/build9.py -- <vscode | dash> sculpt/fresco/build/v9
blender -b --factory-startup -P sculpt/v9/scripts/compose9.py -- sculpt/v8/creative-wall-v8-master.blend sculpt/fresco/build/v9 sculpt/v9/creative-wall-v9-master.blend
blender -b --factory-startup -P sculpt/v10/scripts/compose10.py -- sculpt/v9/creative-wall-v9-master.blend sculpt/v10/creative-wall-v10-master.blend
blender -b --factory-startup -P sculpt/v11/scripts/compose11.py -- sculpt/v10/creative-wall-v10-master.blend sculpt/v11/creative-wall-v11-master.blend
blender -b --factory-startup -P sculpt/v12/scripts/compose12.py -- sculpt/v11/creative-wall-v11-master.blend sculpt/v12/creative-wall-v12-master.blend
blender -b --factory-startup -P sculpt/v13/scripts/compose13.py -- sculpt/v12/creative-wall-v12-master.blend sculpt/v13/creative-wall-v13-master.blend
blender -b --factory-startup -P sculpt/v15/scripts/compose15.py -- sculpt/v13/creative-wall-v13-master.blend sculpt/fresco/build/v13 sculpt/v15/creative-wall-v15-master.blend
blender -b --factory-startup -P sculpt/v17/scripts/compose17.py -- sculpt/v15/creative-wall-v15-master.blend sculpt/v17/creative-wall-v17-master.blend
blender -b --factory-startup -P sculpt/v10/scripts/docker10.py -- sculpt/fresco/build/v15
# 2  photographs of the wall from the front. Two numbers at the end = only these bands of 12 units
blender -b --factory-startup -P sculpt/fresco/scripts/gbuffer.py -- sculpt/v15/creative-wall-v15-master.blend sculpt/fresco/build/v15 [first last]
NIGHT=1 PPU=96 blender … the same line again, for the sharper night
#    version 17 takes bands 8 and 9 anew, into a folder of their own, and lays the left half of the bench into those of version 15
blender -b --factory-startup -P sculpt/fresco/scripts/gbuffer.py -- sculpt/v17/creative-wall-v17-master.blend sculpt/fresco/build/v17/shot 8 9
blender -b --factory-startup -P sculpt/v17/scripts/lay17.py -- sculpt/fresco/build/v15 sculpt/fresco/build/v17/shot sculpt/fresco/build/v17
# 3  maps for the website
blender -b --factory-startup -P sculpt/fresco/scripts/craft.py -- sculpt/fresco/build/v17 sculpt/fresco/build/v17/tex <job>
node sculpt/v17/scripts/outside17.mjs sculpt/fresco/build/v15/tex sculpt/fresco/build/v17/tex        # after form_2 and front: outside the frame of lay17.py both keep their old values
blender -b --factory-startup -P sculpt/fresco/scripts/nightstrokes.py -- sculpt/fresco/build/v17 sculpt/fresco/build/v17/tex
node sculpt/fresco/scripts/web.mjs sculpt/fresco/build/v17/tex public/wall
# 4  both models, and the still image
blender -b --factory-startup -P sculpt/fresco/scripts/slim.py -- sculpt/v17/creative-wall-v17-master.blend <version 6 light.glb> public/wall <version 11 light.glb>
node sculpt/fresco/scripts/still.mjs
```

`sculpt/v17` takes the frogs off the bench and photographs the broken glass as a solid thing again, see `sculpt/v17/REPORT.md`. `check17.py` compares two models mesh by mesh.
(Version 16 was an arrow under the plaque, version 18 one more piece of the broken glass. Both were discarded and are in neither model.)

`sculpt/v15` holds the broken strawberry glass as it is now, see `sculpt/v15/REPORT.md`. Only bands 8 and 9 show it, and of the maps only `form_2` and `front`.
Band 9 of version 13 has to stay: the glass reads from it how uneven the bench is, see `bench()` in `glass15.py`.

`sculpt/v14` holds the glass before that, see `sculpt/v14/REPORT.md`; its `check14.py` compares two models mesh by mesh.

`sculpt/v13` holds the lamp, see `sculpt/v13/REPORT.md`. Only band 7 shows its shade; `check13.py` compares two models mesh by mesh.

`sculpt/v12` holds the squirrel and the seal as they are now, see `sculpt/v12/REPORT.md`. Only bands 3 and 8 show them; `check12.py` compares its master with the one of version 11.

`sculpt/v11` holds both animals before that, see `sculpt/v11/REPORT.md`. Version 12 builds on its scripts.

`sculpt/v10` holds the seal before that and the colour of the whale, see `sculpt/v10/REPORT.md`. Only band 3 shows them; `check10.py` compares its master with the one of version 9.

`sculpt/v9` holds the whole logo of VS Code and the branch with seal and whale, see `sculpt/v9/REPORT.md`; `check9.py` compares its master with the one of version 8.
Bands 1, 3 and 4 show them. All other photographs are those of version 8, together with `marks_still.json`.

`sculpt/v8` holds only what changed before that: where the scenes sit (`layout7.py`) and how they are made (`scenes7.py`, `frogs7.py`, `squirrel7.py`, `glass7.py`),
see `sculpt/v8/REPORT.md`. It builds on the scripts of `sculpt/v6`. The scene writes down by itself which outlines carry colour
(`marks_still.json`), and `craft.py` reads that. `check7.py` compares both masters.

`slim.py` writes both models. The full one takes every motif from the master. The light one keeps the thinned motifs of the
version 6 light file, except for the scenes listed in `NEW`, which it takes from the master and thins out again. Afterwards it
compares every mesh with the master. The version 6 light file is in Git: `git show bfdc796:public/wall/creative-wall-light.glb`.

If pieces of the glass leave the frame `frame.accents` in `wall.config.ts`, that and the job `front` in `craft.py` have to follow.

Jobs of `craft.py`: `form_1`, `form_2`, `form_night`, `trowel`, `grain`, `front`, `pigment`. The masters are not in Git (about 500 MB each).

## Without the effect

- `prefers-reduced-motion`: the light follows the page and nothing else. No idle movement, no hand on the sun, pigments softly there. Nothing is drawn while the page rests.
- No WebGPU: WebGL 2, same picture. Glass casts a full shadow there.
- Neither, or no JavaScript: `public/wall/still.webp`.
- Nobody touching anything: every second frame is enough. Hidden tab: none.

## Limits

- Shadows know the wall as seen from the front. What lies underneath a form is simply in its shade.
- On upright phones a view shows a quarter of the wall at once, so one hour has to do for several motifs.
- The still image is a picture of this wall. After changing model, light or colours, run `still.mjs`.
