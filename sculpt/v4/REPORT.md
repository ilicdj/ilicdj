# Creative wall V4: report

## 1. The horizontal line while scrolling

**Confirmed cause:** thin gaps between the seven wall panels, exactly where you pointed.

- In the files the site served, all six joins had a gap: 0.00026 to 0.00028 units in the full model, 0.00063 to 0.00065 in the light one, plus small height steps (up to 0.002).
- The gap is 0.013 pixels wide at 1440 x 810. It shows only when a sample point of the screen falls into it: at 24 of 400 finely stepped scroll positions per join, about 6 %. That is why it came and went.
- The line travels with the sculpture, not with the screen. With a magenta background it ran across the full width. With the real background it showed as a thin bright line wherever a raised shape cast a shadow over a join (up to 34 of 255 brightness steps).
- Other causes were ruled out: in 1,004 live frames (slow, fast, both directions, with and without a moving pointer) every line sat on a join and none anywhere else. The join to the night scene was closed.

**Why the gaps existed:** Draco rounds positions to a grid, and each panel had its own grid.

**Fix:** all points of the bare wall now sit on one common grid before the export, in both models. Neighbouring panels decode to the same border. Nothing is hidden with blur or overlays.

**Proof, with the same scan before and after** (background in magenta):

| | V3 | V4 |
| --- | --- | --- |
| Joins that open, desktop model | 6 of 6 | 0 of 7 |
| Joins that open, phone model | 6 of 6 | 0 of 7 |
| Scroll positions with a line, per join | 6 % | 0 |
| Widest opening found | full width (1,425 px) | 0 px |
| Lines in live scrolling | 17 in 180 frames | 0 in 440 frames |

V4 was scanned at 200 fine steps per join, at rest and fully raised. The seventh join is the one to the night scene, where the sky now reaches a hair under the wall. The site also rounds the panel borders to the common grid once more when it loads them, which removes the last decimal of rounding error.

The scan cannot see tearing between the graphics card and your monitor. If you still notice a break in the picture that does not stick to the sculpture, that would be the next place to look.

## 2. Interaction

Measured on the live page at a fixed point on the wall:

| | V3 | V4 | Target |
| --- | --- | --- | --- |
| Relief reaches 90 % | 423 ms | 104 to 118 ms | 90 to 150 ms |
| Relief below 5 % after leaving | 2,478 ms | 797 to 882 ms | 700 to 950 ms |
| Colour reaches 90 % | 608 ms | 224 to 317 ms | 200 to 350 ms |
| Colour below 5 % after leaving | 879 ms, cut off | 1,104 to 1,375 ms | 1.1 to 1.5 s |
| A 60 ms touch | 45 % height, no colour | full height, with colour | nothing skipped |

- The chain "touch, hold, height, two memories, curves" is now one critically damped spring per point plus one short delay for colour. A fast sweep carries on by its own momentum, so nothing had to linger longer. The result is the same at 60, 75 and 144 Hz.
- There is one loop: Lenis, scroll position, camera, trail, one draw. The camera has no second smoothing. Three.js also keeps a small timer of its own running, but it draws nothing.
- During 675 frames of fast scrolling: no texture uploads, no shader compilation, no new GPU objects, 0.5 MB memory growth.
- A change of resolution now happens right before a frame is drawn, never after it.
- immersive-g.com could not be compared fairly: inside the test browser it ran at about 8 frames per second and stayed on its intro. The values follow the targets in your brief.

Frame times on a GTX 1650 Super, scrolling fast while moving the pointer (the screen runs at 75 Hz, so 13.3 ms is the best possible):

| | V3 | V4 |
| --- | --- | --- |
| Desktop, 1440 x 810 | 13.3 ms median, 13.8 ms worst | 13.3 ms median, 14.1 ms for 99 % of frames, 18.3 ms worst |
| Phone size, emulated | 13.3 ms median | 13.3 ms median, 14.3 ms worst |

Frame time did not improve, because it was already at the limit of the screen. What changed is the response.

## 3. What changed in the sculpture

| Area | Change |
| --- | --- |
| Still life | Sunglasses, sash with oval emblem, tail and luggage tag are gone, including their colour masks and shadows. The shelf runs through. |
| Hat | New: three-quarter view, round dome, wide wavy brim, a cloth band with thickness and one tuck, fine weave with a few long straws. |
| Glasses | New: straight sides (1.84 times as tall as wide), thin rim, heavy cut foot. One narrow garland near the top, the rest is clear. The second glass is broken and overlaps the first. |
| 707 | Your `V2-707-branch.glb`, placed below the glasses and relit. It replaces the lower lilies. |
| Technology | Table and form are gone. Twelve new Lucide symbols in two clusters, joined by branches that pass behind them. Your eight icons stay. |
| Palm | Now directly beside the pineapple, its trunk rising from behind it. The pond has pads, a bud and quiet water in its place. |
| Light behind coloured parts | The hat, glasses and cat have their own light picture (`coloured_parts`). Before, their light also lay on the plaster behind them and showed as a pale edge from the side. |
| Tennis | Three balls. The faint arcs in the wall around them are gone; they may have been the "hoop" you saw. No racket exists in any runtime file. |

**The hat and the glasses are my own designs.** I followed your notes on form, proportion and quality, but did not replicate Luffy's hat or the NANA glasses: the band is moss green and the print is a blossom garland with two small berries. I therefore made no side-by-side with the NANA picture. Colours are single values in `app/wall/wall.config.ts`.

## 4. Files

| | V3 | V4 |
| --- | --- | --- |
| Triangles, desktop | 1,496,499 | 1,667,744 |
| Triangles, phones | 631,777 | 686,650 |
| Vertices, desktop | 926,600 | 1,008,663 |
| Meshes | 28 | 28 |
| Website model, desktop | 5.48 MB | 6.02 MB |
| Website model, phones | 2.97 MB | 3.34 MB |
| Light textures, desktop | 2.77 MB | 2.98 MB |
| Light textures, phones | 1.24 MB | 1.36 MB |
| Full GLB with normal and ORM maps (`app/assets/`) | 7.13 MB | 7.56 MB |

- Master: `sculpt/v4/creative-wall-v4-master.blend`, scripts in `sculpt/v4/scripts/`
- Lighting masters: `sculpt/v4/lighting/`, shader guide: `sculpt/v4/creative-wall-v4-shader-guide.md`
- Pictures: `sculpt/v4/renders/`
- V3 is untouched in `sculpt/v3/`. The V3 website is kept in `sculpt/v3/website-v3/` (copy `app` and `public-wall` back to return to it).

## 5. Tests

Run in the built-in browser of the Claude app (WebGPU, GTX 1650 Super):

| Test | Result |
| --- | --- |
| Every panel join, desktop and phone model, at rest and raised | no opening |
| Slow and fast scrolling in both directions, resting and moving pointer | no lines |
| Rise and fall of relief and colour | within your targets |
| Still life at rest, half raised, fully in colour | no removed object at any stage |
| WebGL 2 fallback | same picture (mean difference 0.05 of 255), no lines |
| Phone size 375 x 812, emulated | light model, no sideways overflow |
| Production build | ready in 1.8 s locally, 9.3 MB of wall files, no failed requests, no debug code, links and back button work |
| Lint and type check | clean |

**Still to check on your devices:** real phones and touch, Safari and Firefox, other graphics cards, the reduced-motion setting of the system (not repeated for V4), and tearing on your own monitor.

Pictures: `renders/before_after_full_wall.png`, `renders/before/`, `renders/website/` with a 15 second clip, `scroll_clip.webm`.

## 6. Weak points

- The older scenes (Vue, VS Code, Git, pineapple, swallows) are simpler than the new ones.
- Clear glass is a painted effect. It does not show what stands behind it.
- The palm's outermost leaves touch the left edge on wide screens.
- On phones the still life is slightly wider than the screen.
