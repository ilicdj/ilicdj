"""Version 3: where every motif sits. x across (-15..15), y down from 0, scale, rotation. Tech, the pond, interests with the still life at their centre, then the night."""
WALL_W = 30.0
PLACE = {
    'vue': (-6.8, -6.4, 1.20, 0), 'swallows': (8.6, -5.0, 1.12, 0), 'ts': (-5.3, -17.9, 1.04, 0), 'vscode': (9.6, -14.8, 1.04, 0),
    'companion': (5.5, -28.4, 1.06, 0), 'pinia': (-9.6, -30.6, 1.16, 0), 'table': (-5.7, -45.0, 1.04, 0), 'icons': (9.2, -45.6, .94, 0),
    'form': (-9.0, -59.4, 1.06, 3), 'git': (5.6, -61.2, 1.06, 0), 'pond': (0, -74.6, 1.18, 0),
    'guitar': (-4.7, -88.0, 1.20, 33), 'tennis': (9.0, -91.6, 1.04, 0), 'still': (.2, -105.2, 1.24, 0), 'lilies': (7.6, -119.2, 1.20, 0)}
ACCENTS = ('still', 'companion')
WATER = ('pond', 'lilies')
FOOTER_Y, FOOTER_S = -130.0, 30.0 / 39.6
TOP = FOOTER_Y + 5 * FOOTER_S; BANDS = 7
