LIVING FRESCO    /    Lettering study 01    /    v0.91

Open Fresco-Studio.html locally in a current browser. Type a line, move the light and adjust the pigment. The two large samples use the atlas distances and simulated lighting. The smaller samples use the web fonts. No server, tracking or internet access is needed. The standalone tester embeds its own assets and is intended for review only. Its controls permit low contrast for studying the edges.

Give Claude this folder and Claude-Fresco.txt for implementation. The pack contains no portfolio source, GLBs, dependencies or changes to the portfolio branches.

fonts/     TrueType for installation and WOFF2 for websites. One regular weight per family. Mano has the slant built in.
atlas/     Four-channel MTSDF PNGs with corresponding native msdf-atlas-gen JSON. No premultiplication. Each glyph's metrics are in em, each texture rectangle in pixels. Coordinates start at bottom left.
web/       Two @font-face declarations and a dependency-free ES module for Latin glyph layout. No renderer dependency. Example in a module
           import {makeLayout} from './web/layout.mjs'
           const line = makeLayout(metadata)('Đorđe Ilić')
           console.log(line.quads, line.advance)
source/    Editable vector construction, spacing, atlas generation and proof tools.
Fresco-Proof.svg    Outlined sample for inspection independent of font installation.

These are original digital letterforms designed for this portfolio. The upright and broad-pen faces share underlying components. Mano is a pen-inspired design built with curves, not a scan of anyone’s handwriting. Neither face is a conversion of a third-party font.

Coverage
185 encoded characters per family. Printable ASCII, Serbian Latin, a selection of accented Latin, typographic punctuation, figures, operators and symbols. See source/charset.txt for the exact code points. NFC is required for the atlas. No Cyrillic, combining-mark positioning, complex shaping, variable axes, alternate weights, ligature substitution or manual pixel hinting. These are first-release display designs. Review on actual devices and against final copy before launch.

The source uses explicit paths and pen components in 1000 units per em. The flat capitals are 700 units tall. The lowercase body is approximately 492 units tall. The generated pair spacing combines optical adjustments with measured contour clearance. Both GPOS and legacy kern are included for compatibility. Choose one for layout. web/layout.mjs uses the JSON table only.

Rebuild only if editing the letters
Use Python 3.12 with the listed dependencies. From this directory run
  python -m pip install -r source/requirements.txt
  python source/build.py
  python source/atlas.py /path/to/msdf-atlas-gen
  python source/verify.py
  python source/proof.py
  python source/specimen.py

The atlas build used msdf-atlas-gen 1.3.0 with msdfgen 1.10.0. The separate generator executable is not included. You can use the supplied files directly. Keep each atlas and its metrics paired on rebuild. The CSS and the demo use independent family names with normal style and 400 weight. Rendering in the tester is a local Canvas 2D reference, not a Three.js implementation.
