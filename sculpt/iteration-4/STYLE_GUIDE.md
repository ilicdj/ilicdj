# Creative wall: style guide (iteration 4)

Learned by measuring `app/assets/example.glb`. It describes the language of that wall; every form in ours is our own.

## What makes the reference work

- **Emptiness.** Only 19% of its wall rises above 0.3 units. Iteration 2 had 41%; iteration 3 has 20%.
- **Wood carries the scenes.** Limbs are thick, knotted and forking, with bark, and end in small leaf groups.
- **Heavy next to delicate.** One big calm mass, then thin twigs and leaves pressed almost flat.
- **The wall is worked, not flat.** Spatula strokes, crumbs and leaves pressed almost flat surround each motif and fade into calm plaster.

## Rules

1. Every motif appears once. No tiles, no repeats, no rows.
2. A motif stands alone, or sits on or hangs from something real. Nothing is placed behind it as filling.
3. Neighbours differ in size, height and angle.
4. Logos stay simple and accurate in outline. No garnish.
5. Boughs grow in from the wall's edge, sink into the plaster at the root and never cross a hero.
6. Few, large, readable elements on the table and form.
7. Order: tech from the top, the lily pond as the divide, interests below it, *Starry Night* as the footer.
8. Wall carving never goes below z = 0, so motifs always meet it.

## Files

- `scripts/layout.py`: position, scale and rotation of every motif. Recompose here, no resculpting needed.
- `scripts/pieces.py`: the motifs. `trees.py`: limbs, twigs, leaves. `heroes.py`: guitar, racket, glasses.
- One piece: `blender --background --factory-startup --python scripts/build_piece.py -- <piece> <outdir>`
- Birds, lotus, pads, water: `scripts/nature.py`.
- Bare wall carving: `scripts/carve.py -- <outdir>`. Run it after every layout change, before assembling.
- Footer: `scripts/build_footer.py -- <outdir>`
- Whole wall and GLB: `scripts/assemble.py -- <outdir> <project dir>`
- `iteration-1/` to `iteration-3/` keep the earlier walls.
