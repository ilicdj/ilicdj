# The creative wall

How the interactive wall on the homepage works, and where to change it.

## Start

```
npm run dev
```

Open http://localhost:3000. `npm run build` and `npm run preview` give the production version.

## Where things live

| File | Job |
| --- | --- |
| `app/wall/wall.config.ts` | **Every number and colour you would want to change** |
| `app/wall/engine.ts` | Owns the scene, runs one frame: scroll, pointer, trail, draw |
| `app/wall/trail.ts` | The texture that remembers where the wall was touched |
| `app/wall/deformation.ts` | Vertex shader: pushes the relief out of the wall |
| `app/wall/lighting.ts` | Mixes the six baked light states |
| `app/wall/skin.ts` | Trowel marks, sand and scratches of the plaster |
| `app/wall/memory.ts` | Which region gets which colour, and how fast |
| `app/wall/materials.ts` | Puts the parts above together into one material |
| `app/wall/camera.ts` | Framing per screen shape, scroll position to wall position |
| `app/wall/assets.ts` | Loads the model and the light textures |
| `app/wall/pointer.ts`, `quality.ts`, `renderer.ts`, `noise.ts`, `tsl.ts` | Small helpers |
| `app/wall/debug.ts` | Tuning panel, never part of a production build |
| `app/composables/useCreativeWall.ts` | Connects the engine to Vue, cleans up on leaving |
| `app/components/CreativeWall.vue` | Canvas, loading number, still image, section anchors |
| `app/plugins/lenis.client.ts` | The one Lenis instance |
| `app/utils/ticker.ts` | The one animation loop: Lenis first, then the wall |
| `app/router.options.ts` | Where links, back and forward scroll to |

`engine.ts` knows nothing about Vue, and no Three.js object is reactive.

## One frame

1. Lenis updates the scroll position.
2. The camera moves by the same number of pixels as the page, straight up and down. It never moves sideways.
3. The pointer draws a stroke into the trail texture. The texture is pinned to the wall, not to the screen, so raised parts travel with the page. Scrolling under a resting pointer draws a stroke too.
4. Vertex shader: `z = z * (rest + (1 - rest) * h)`, with `h` from the trail.
5. Fragment shader: the same `h` picks two of the six baked light states and mixes them. The surface of the plaster is multiplied onto that light. Colour is mixed in by its own, slower value and receives the same light.

When nothing has moved for a while, drawing stops completely until the next input.

### Trail texture

| Channel | Meaning |
| --- | --- |
| R | relief height |
| G | colour memory that fades quickly |
| B | colour memory that lingers |
| A | how fast the relief is moving |

### Light and masks

The light textures, the region ids and their encoding are described in `sculpt/v5/creative-wall-v5-shader-guide.md`. In short: `relief_lighting_A` holds 0, 20 and 40 %, `relief_lighting_B` holds 60, 80 and 100 %, both linear data.

## Change something

Open `/?debug=true` or press Shift + D in development, move the sliders, then copy the values into `wall.config.ts`.

| I want | Change |
| --- | --- |
| a larger or softer trail | `trail.radius`, `trail.softness`, `trail.organic` |
| the wall to rise or fall faster | `geometry.rise`, `geometry.fall` |
| colour to come later or stay longer | `memory.from`, `memory.fadeIn`, `memory.fadeSlow` |
| one colour to stay longer than others | `persistence` of that region (0 to 1) |
| another colour | `color` of that region in `memoryRegions` (linear RGB) |
| deeper shadows | `lighting.contrast` |
| lighter or darker lines on the resting wall | `lighting.restShade` (1 = none) |
| small pieces to colour as a whole, or point by point | `memory.wholePiece` (size in wall units, 0 = always point by point) |
| clearer or more visible glass | `lighting.glassClarity`, `lighting.glassEdge` |
| a livelier resting wall | `relief.ambient` |
| another plaster colour | `plaster`, and `--plaster` in `app/assets/css/main.css` |
| slower or quicker scrolling | `scroll.lerp` |
| a closer view on some screens | `camera.framing` (below 28 units the outer motifs are cut off) |
| a smoother or rougher wall | `skin.strokesRest`, `skin.strokesRaised`, `skin.grain` |
| the colours of the night | `starry_night_colour`, painted by `sculpt/v5/scripts/paint5.py` |
| other section links | `wallSections` |

Do not change `relief.rest` alone. The light was baked for that value.

The debug panel can also show the trail, the masks, the light alone or a single state, force the relief and the colour to a fixed value, and shows frame rate, draw calls and triangles. `/?renderer=webgl` forces the WebGL 2 fallback in development.

## Replace the model

1. Edit `sculpt/v5/creative-wall-v5-master.blend`. Keep the names of objects and materials, the `atlas` and `mask` UVs, and move objects in X and Y only.
2. Export a GLB with Draco compression (positions at 15 bits), custom properties and UVs. The wall panels only close without gaps at this setting, see section 2 of the shader guide.
3. `node sculpt/v5/scripts/web.mjs glb <your.glb> public/wall/creative-wall.glb` removes the textures the site does not use.
4. If shapes have changed, bake the light again: `light3.py`, then `pack3.py`, then `node sculpt/v5/scripts/web.mjs light <png folder> public/wall/light`.
5. `lite.py` makes the version for phones.
6. `skin5.py`, `grain5.py` and `night5.py` make the textures for the plaster and the painted night.

## Performance

- The model is split by composition, and only pieces in view are drawn.
- All light is baked: no lights, shadow maps or post-processing at run time.
- No geometry work on the CPU. The trail is one small texture.
- Phones load a model with 40 % of the triangles and textures at half size.
- If frames stay slow for a second, the resolution goes down a step, and comes back when there is room.
- Nothing is drawn while the wall is at rest or the tab is hidden.

## Without the effect

- `prefers-reduced-motion`: the finished wall, raised and in colour, with plain scrolling.
- No WebGPU: WebGL 2, same picture.
- Neither, or no JavaScript: `public/wall/still.webp`.

## Limits

- The baked light has one direction and cannot follow anything.
- Where the height changes across a shape, its shadow belongs to its own height, not to that of the neighbour casting it. With a soft trail this is hard to see.
- The still image is a picture of this wall. After changing the model or the colours, make a new one.
