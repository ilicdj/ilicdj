"""blender -b --factory-startup -P lamp_out.py -- <out.png> [pixels per unit] [samples]
Offline: the orange glass lamp from between guitar and tennis balls, switched off. Same cross-section (sculpt/v13/scripts/lamp13.py), seen
straight from the front as on the wall, in the cool light of a late afternoon. The wren sits on its rim and waits."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room import *
import lamp13
a_ = sys.argv[sys.argv.index('--') + 1:]; out = a_[0]; ppu = float(a_[1]) if len(a_) > 1 else 60; spp = int(a_[2]) if len(a_) > 2 else 64; t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True)
say = lambda *q: print('CHK', *q, '%.0fs' % (time.time() - t0), flush=True)
W_, H_ = 14., 10.6; LX, LY = .6, -.9; sc = bpy.context.scene

n, hollow = marks(W_, H_, 100, (LX - 7 - LX, 86.1)); nm = np.concatenate([.5 + .5 * np.clip(n, -.9, .9), np.ones((*n.shape[:2], 1), np.float32)], -1); nm[..., 2] = .5 + .5 * np.sqrt(np.clip(1 - (n ** 2).sum(-1), .05, 1))
wall = field('wall', np.full((60, 80), lamp13.WALL, np.float32), W_, H_); wall.data.materials.append(clay('plaster', normal=image('marks', nm)))


def node(t, kind, **k):
    q = t.nodes.new('ShaderNode' + kind)
    for a, v in k.items():
        if a.startswith('_'): setattr(q, a[1:], v)
        else: q.inputs[a.replace('_', ' ')].default_value = v
    return q


# Opal glass blown in amber: daylight goes in, wanders about and comes out again deeper in colour. Nothing in here gives light.
g = bpy.data.materials.new('glass'); g.use_nodes = True; t = g.node_tree; t.nodes.clear(); L = t.links.new
face = node(t, 'LayerWeight', Blend=.32); ramp = node(t, 'ValToRGB'); ramp.color_ramp.elements[0].color = (1., .345, .026, 1); ramp.color_ramp.elements[1].color = (.70, .135, .006, 1); ramp.color_ramp.elements[1].position = .85; L(face.outputs['Facing'], ramp.inputs[0])
body, through = node(t, 'BsdfDiffuse', Roughness=.1), node(t, 'BsdfTranslucent', Color=(1., .43, .030, 1)); mix = node(t, 'MixShader', Fac=.5); [L(ramp.outputs[0], q.inputs['Color']) for q in (body,)]; L(body.outputs[0], mix.inputs[1]); L(through.outputs[0], mix.inputs[2])
gloss = node(t, 'BsdfGlossy', Roughness=.13, Color=(1, 1, 1, 1)); fr = node(t, 'Fresnel', IOR=1.5); top = node(t, 'MixShader'); L(fr.outputs[0], top.inputs[0]); L(mix.outputs[0], top.inputs[1]); L(gloss.outputs[0], top.inputs[2]); L(top.outputs[0], node(t, 'OutputMaterial').inputs[0])
metal = clay('mount', (.50, .19, .022), .45); [bpy.data.materials.new(q) for q in ('lamp_shade', 'lamp_mount')]
for name, (v, f, uv) in lamp13.parts().items():
    ob = bpy.data.objects.new(name, to_mesh(name, v, f)); sc.collection.objects.link(ob); ob.location = (LX, LY, 0); ob.data.shade_smooth(); ob.data.materials.append(g if name == 'lamp_shade' else metal)
say('lamp')

# the wren: feathers settled, looking along the free half of the rim
R = lamp13.DIAMETER / 2; BX = .62; top_y = LY + math.sqrt(R * R - (BX + .0) ** 2); z = lamp13.WALL + lamp13.WIDEST[1] * lamp13.SCALE
B = Clay(); bird(B, (LX + BX, top_y - .02), .92, -1, z - .52, 2, 16, 4, tilt=4, tail=(150, 1.12, 14, 5, .100), head=(.60, 1.60), loose=1.0); wren = solid('wren', B, .013, 6); wren.data.materials.append(speckle(clay('stone')))
say('wren', *(np.round(q, 2) for q in (np.array(wren.bound_box).min(0), np.array(wren.bound_box).max(0))))

near_ = a_[3:4] == ['near']; way = studio(*LIGHT['lamp'], W_, H_, ppu, spp)
# the window that the glass mirrors, on the side the sun comes from. Only reflections see it
side = Vector((way.x, way.y, 0)).normalized(); mid = Vector((LX, LY, .8)); at_ = mid + (side * .8 + Vector((0, 0, .6))) * 16
for k, (dx, s) in enumerate(((-4.1, 7.6), (4.1, 7.6))):
    e = bpy.data.materials.new('window%d' % k); e.use_nodes = True; e.node_tree.nodes.clear(); q = node(e.node_tree, 'Emission', Color=(.93, .965, 1., 1), Strength=3.6); e.node_tree.links.new(q.outputs[0], node(e.node_tree, 'OutputMaterial').inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.object; o.scale = (s, 9.4, 1); quat = (mid - at_).to_track_quat('-Z', 'Y'); o.rotation_euler = quat.to_euler(); o.location = at_ + quat @ Vector((dx, 0, 0)); o.data.materials.append(e)
    o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = False
look(LX + BX - .2, top_y + .75, 3.2) if near_ else None; say('ready'); shoot(out); say('done')
