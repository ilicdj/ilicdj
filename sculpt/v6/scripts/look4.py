"""-- <master.blend> <out dir> <shot> [shot ...]   Inspection photographs of the exported geometry. Same light and exposure for every version."""
import sys, os, math, time
sys.dont_write_bytecode = True
import bpy
from mathutils import Vector
a_ = sys.argv[sys.argv.index('--') + 1:]; master, OUT = a_[:2]; os.makedirs(OUT, exist_ok=True); t0 = time.time()
# name: x, y, width, height, turn, rise, light, mode
S = {
 'ts_1_clay_front': (-5.9, -17.4, 19.4, 13.6, 0, 0, 'soft', 'clay'), 'ts_2_grazing_left': (-5.9, -17.4, 19.4, 13.6, 0, 0, 'left', 'clay'), 'ts_3_grazing_right': (-5.9, -17.4, 19.4, 13.6, 0, 0, 'right', 'clay'), 'ts_4_oblique': (-5.6, -17.6, 17.5, 12.2, 38, 12, 'soft', 'tex'),
 'ts_5_branch': (-9.6, -20.6, 7.6, 5.3, 0, 0, 'soft', 'tex'), 'ts_6_bird': (-9.6, -17.3, 5.6, 4.0, 0, 0, 'soft', 'tex'), 'ts_7_botanical': (-.9, -16.0, 7.4, 5.2, 0, 0, 'soft', 'tex'), 'ts_8_website': (0, -17.4, 30, 16.9, 0, 0, 'soft', 'tex'), 'ts_9_textured': (-5.9, -17.4, 19.4, 13.6, 0, 0, 'soft', 'tex'),
 'still_1_clay_front': (.2, -105.2, 26.6, 17.6, 0, 0, 'soft', 'clay'), 'still_2_plaster': (.2, -105.2, 26.6, 17.6, 0, 0, 'soft', 'tex'), 'still_3_colour': (.2, -105.2, 26.6, 17.6, 0, 0, 'soft', 'col'), 'still_4_oblique': (.4, -105.8, 24, 15.8, -36, 12, 'soft', 'col'),
 'still_5_glasses': (-3.6, -106.6, 9.6, 8.4, 0, 0, 'soft', 'col'), 'still_6_artwork': (-5.0, -106.6, 4.0, 5.0, 0, 0, 'soft', 'col'), 'still_7_broken': (-.6, -108.0, 7.4, 6.2, 0, 0, 'soft', 'col'), 'still_8_spectacles': (6.0, -106.4, 5.4, 3.8, 10, 14, 'soft', 'col'), 'still_9_hat_and_cord': (4.6, -104.8, 10.2, 8.4, 0, 0, 'soft', 'col'),
 'still_10_tag_707': (-8.6, -104.9, 3.8, 5.0, 0, 0, 'soft', 'tex'), 'still_11_website': (0, -105.2, 30, 16.9, 0, 0, 'soft', 'col'), 'still_12_website_plaster': (0, -105.2, 30, 16.9, 0, 0, 'soft', 'tex'), 'still_13_clasp': (5.4, -110.6, 4.6, 3.6, 0, 0, 'soft', 'tex'),
 'companion_1_plaster': (5.5, -28.4, 19.4, 13.6, 0, 0, 'soft', 'tex'), 'companion_2_colour': (5.5, -28.4, 19.4, 13.6, 0, 0, 'soft', 'col'), 'companion_3_close': (4.0, -28.2, 9.6, 7.0, 0, 0, 'soft', 'col'),
 'tennis_1_full': (9.0, -91.6, 9.4, 8.0, 0, 0, 'soft', 'tex'), 'tennis_2_main_ball': (7.8, -92.4, 4.0, 3.8, 0, 0, 'soft', 'tex'), 'tennis_3_number': (7.75, -92.4, 2.0, 1.5, 0, 0, 'soft', 'tex'), 'tennis_4_seam': (10.9, -91.0, 2.7, 2.2, 0, 0, 'soft', 'tex'), 'tennis_5_oblique': (9.0, -91.6, 8.6, 6.8, 42, 10, 'soft', 'tex'), 'tennis_6_website': (0, -91.0, 30, 16.9, 0, 0, 'soft', 'tex'), 'tennis_7_colour': (9.0, -91.6, 9.4, 8.0, 0, 0, 'soft', 'col'),
 'guitar_1_full': (-4.7, -88.4, 19.6, 15.0, 0, 0, 'soft', 'tex'), 'guitar_2_pickguard': (-8.1, -90.5, 5.6, 4.6, 0, 0, 'soft', 'tex'), 'guitar_3_bridge_jack': (-9.6, -91.8, 4.0, 3.4, 0, 0, 'soft', 'tex'), 'guitar_4_fingerboard': (-3.3, -87.1, 6.0, 4.2, 0, 0, 'left', 'tex'), 'guitar_5_headstock': (1.9, -83.8, 4.4, 3.4, 0, 0, 'soft', 'tex'), 'guitar_6_oblique': (-4.9, -88.4, 17.0, 13.0, -34, 12, 'soft', 'tex'), 'guitar_7_clay': (-4.7, -88.4, 19.6, 15.0, 0, 0, 'soft', 'clay'),
 'wall_1_plaster': (0, -66.7, 31, 136, 0, 0, 'soft', 'tex'), 'wall_2_colour': (0, -66.7, 31, 136, 0, 0, 'soft', 'col'),
 'v4_1_analytics': (-5.6, -47.2, 20.0, 17.6, 0, 0, 'soft', 'tex'), 'v4_2_people': (-8.4, -61.8, 15.0, 14.4, 0, 0, 'soft', 'tex'), 'v4_3_palm_and_pineapple': (-8.8, -32.6, 14.6, 13.6, 0, 0, 'soft', 'tex'), 'v4_4_pond': (0, -74.6, 29.6, 16.4, 0, 0, 'soft', 'tex'),
 'v4_5_still_life_plaster': (.2, -104.6, 27.4, 17.4, 0, 0, 'soft', 'tex'), 'v4_6_still_life_colour': (.2, -104.6, 27.4, 17.4, 0, 0, 'soft', 'col'), 'v4_7_hat': (5.2, -106.9, 11.6, 8.2, 0, 0, 'soft', 'col'), 'v4_8_glasses': (-4.6, -106.9, 8.4, 7.4, 0, 0, 'soft', 'col'),
 'v4_9_birds_707': (-2.7, -118.4, 19.0, 11.8, 0, 0, 'soft', 'tex'), 'v4_10_tennis': (9.0, -91.5, 9.6, 8.0, 0, 0, 'soft', 'col'), 'v4_11_tech_section': (0, -48.5, 30.0, 47.0, 0, 0, 'soft', 'tex'), 'v4_12_oblique_still_life': (.2, -104.6, 25.0, 17.0, 34, 10, 'soft', 'col'),
 'v2_ts': (-5.9, -17.4, 19.4, 13.6, 0, 0, 'soft', 'tex'), 'v2_companion': (5.5, -28.4, 19.4, 13.6, 0, 0, 'soft', 'tex'), 'v2_interests': (0, -101, 30, 40, 0, 0, 'soft', 'tex'), 'v3_interests': (0, -101, 30, 40, 0, 0, 'soft', 'tex'), 'v2_guitar': (-6.2, -88.0, 19.6, 15.0, 0, 0, 'soft', 'tex'),
}
bpy.ops.wm.open_mainfile(filepath=master); sc = bpy.context.scene; low = []
for c in bpy.data.collections:
    if 'exported)' in c.name and 'not exported' not in c.name: low += list(c.objects); c.hide_render = False
    else: c.hide_render = True
P0 = (.60, .61, .625)
def flat(n, col, r): m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = r; return m
clay, orig = flat('look_clay', P0, .7), {o.name: o.data.materials[0] for o in low}; mono = flat('look_mono', P0, .62); acc = [o for o in low if o.name.endswith(('_accents', '_glass'))]
if 'accents' in bpy.data.materials:                                         # colour view: roughness from the mesh, as the shader guide describes
    m = bpy.data.materials['accents']; nt = m.node_tree; u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'mask'; q = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(u.outputs[0], q.inputs[0]); iv = nt.nodes.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; nt.links.new(q.outputs[1], iv.inputs[1]); nt.links.new(iv.outputs[0], nt.nodes['Principled BSDF'].inputs['Roughness'])      # glTF turns V over
ten = orig.get('tennis') if 'plaster_tennis' in bpy.data.materials else None
if ten: ten.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0
def tennis_colour(m):
    m = m.copy(); nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.name.startswith('tennis_masks')); s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t.outputs[0], s.inputs[0]); prev = None
    for k, c in ((0, (.52, .70, .06)), (1, (.70, .72, .62))):
        x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; ci = [q for q in x.inputs if q.type == 'RGBA']; ci[0].default_value = (*P0, 1); ci[1].default_value = (*c, 1); nt.links.new(s.outputs[k], x.inputs[0])
        if prev: nt.links.new(prev, ci[0])
        prev = [q for q in x.outputs if q.type == 'RGBA'][0]
    nt.links.new(prev, b.inputs['Base Color']); return m
tc = tennis_colour(ten) if ten else None
c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); c.clip_end = 600; c.sensor_width = 36; sc.camera = co
L = bpy.data.lights.new('k', 'SUN'); lt = bpy.data.objects.new('k', L); sc.collection.objects.link(lt); wd = bpy.data.worlds.new('w'); wd.use_nodes = True; sc.world = wd; bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value = (.93, .96, 1, 1)
LIGHT = {'soft': ((1, 1.05, -.75), 3.1, .14, .42), 'left': ((1, .22, -.18), 4.6, .05, .16), 'right': ((-1, .22, -.18), 4.6, .05, .16)}
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for q in pr.devices: q.use = q.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = 56; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.render.use_persistent_data = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .1
im = sc.render.image_settings
try: im.media_type = 'IMAGE'
except Exception: pass
im.file_format = 'PNG'; im.color_mode = 'RGB'; sc.render.resolution_percentage = 100
for s in a_[2:]:
    x, y, w, h, az, el, li, mode = S[s]; big = h > 60
    for o in low: o.data.materials[0] = clay if mode == 'clay' else (orig[o.name] if mode == 'col' else mono if o in acc else orig[o.name])
    if tc: bpy.data.objects['tennis'].data.materials[0] = clay if mode == 'clay' else tc if mode == 'col' else ten
    d, L.energy, L.angle, bg.inputs[1].default_value = LIGHT[li]; lt.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); W = 900 if big else 1500; sc.render.resolution_x, sc.render.resolution_y = W, int(W * h / w); D = 300 if big else max(3.2 * w, 30); a, e = math.radians(az), math.radians(el)
    co.location = (x + D * math.sin(a) * math.cos(e), -D * math.cos(a) * math.cos(e), y + D * math.sin(e)); co.rotation_euler = (Vector((x, -.4, y)) - co.location).to_track_quat('-Z', 'Y').to_euler(); c.lens = 36 * D / (w if w >= h else w); c.sensor_fit = 'HORIZONTAL'; sc.render.filepath = os.path.join(OUT, s + '.png'); bpy.ops.render.render(write_still=True)
print('CHK look %d shots %.0fs' % (len(a_) - 2, time.time() - t0))
