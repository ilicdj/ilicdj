"""Version 4: where every motif sits. x across (-15..15), y down from 0, scale, rotation. Tech, the pond, interests with the still life and the 707 bough, then the night."""
WALL_W = 30.0
PLACE = {
    'vue': (-6.8, -6.4, 1.20, 0), 'swallows': (8.6, -5.0, 1.12, 0), 'ts': (-5.3, -17.9, 1.04, 0), 'vscode': (9.6, -14.8, 1.04, 0),
    'companion': (5.5, -28.4, 1.06, 0), 'pinia': (-9.0, -32.6, 1.08, 0), 'dash': (-5.6, -47.2, 1.0, 0), 'icons': (9.2, -45.6, .94, 0),
    'people': (-8.5, -61.8, 1.0, 0), 'git': (5.6, -61.2, 1.06, 0), 'pond': (0, -74.6, 1.18, 0),
    'guitar': (-4.7, -88.0, 1.20, 33), 'tennis': (9.0, -91.6, 1.04, 0), 'still': (.2, -104.6, 1.24, 0), 'door': (-2.6, -118.7, 1.0, 0)}
ACCENTS = ('still', 'companion')
WATER = ('pond',)
FOOTER_Y, FOOTER_S = -130.0, 30.0 / 39.6
BANDS = 7; LATTICE = WALL_W / (2 ** 15 - 1)                     # Draco stores positions as whole steps of this size. Panels that end on a step share their border exactly.
TOP = -round(-(FOOTER_Y + 5 * FOOTER_S) / LATTICE / BANDS) * BANDS * LATTICE
