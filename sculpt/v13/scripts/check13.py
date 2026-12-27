"""blender -b --factory-startup -P check13.py -- <old.glb> <new.glb>     every mesh that was there before must have the very same points, faces, masks, place and surface"""
import bpy, sys, os, numpy as np
def take(f):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(f)); out = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); t = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', t); u = [np.empty(len(me.loops) * 2, np.float32) for _ in me.uv_layers]; [l.data.foreach_get('uv', a) for l, a in zip(me.uv_layers, u)]
        out[o.name] = (v, t, u, tuple(o.location), [m.name for m in me.materials])
    return out
A, B = (take(f) for f in sys.argv[sys.argv.index('--') + 1:][:2])
same = lambda a, b: a[0].shape == b[0].shape and np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1]) and len(a[2]) == len(b[2]) and all(map(np.array_equal, a[2], b[2])) and a[3:] == b[3:]
print('CHK identical: %d of %d' % (sum(n in B and same(A[n], B[n]) for n in A), len(A)), '| different:', [n for n in A if n not in B or not same(A[n], B[n])] or 'none', '| new:', {n: (len(B[n][0]) // 3, len(B[n][1]) // 3, [round(q, 2) for q in B[n][3]], B[n][4], [(u.reshape(-1, 2).min(0).round(3).tolist(), u.reshape(-1, 2).max(0).round(3).tolist()) for u in B[n][2]]) for n in B if n not in A})
