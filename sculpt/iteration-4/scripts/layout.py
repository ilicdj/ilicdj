"""Where every motif sits: x across (-15..15), y down from 0, scale, rotation.
Tech from the top to the pond, interests from the pond to the night sky. Nothing repeats, nothing lines up."""
WALL_W = 30.0
TECH = {
    'vue': (-6.8, -5.8, 1.22, 0), 'swallows': (9.2, -4.8, 1.15, 0),
    'ts_bough': (-6.0, -16.0, 1.06, 0), 'vscode': (9.8, -13.6, 1.02, 0),
    'companion': (7.1, -25.4, 1.06, 0), 'pinia': (-9.4, -27.8, 1.18, 0),
    'table_bough': (-5.7, -42.8, 1.04, 0), 'icons': (9.0, -44.4, .98, 0),
    'form': (-8.6, -57.0, 1.08, 3), 'git': (7.2, -58.6, 1.06, 0),
    'pond': (0, -72.0, 1.20, 0)}
INTERESTS = {
    'guitar': (-6.4, -85.4, 1.14, -4), 'glasses': (9.0, -87.4, 1.06, 0),
    'door': (5.4, -100.6, .95, 0), 'tennis': (-9.6, -102.6, .98, -8),
    'hat': (-5.9, -115.4, 1.06, 0), 'lilies': (9.2, -115.6, 1.10, 0)}
PLACE = {**TECH, **INTERESTS}
QUIET = ('vue', 'vscode', 'form', 'icons', 'glasses', 'tennis', 'guitar')          # no pressed leaves behind these
WATER = ('pond', 'lilies')
FOOTER_Y, FOOTER_S = -127.2, 30.0 / 39.6
WALL_H = -FOOTER_Y + 5 * FOOTER_S
