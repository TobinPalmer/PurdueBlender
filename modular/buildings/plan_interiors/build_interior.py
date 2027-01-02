"""blender -b asset.blend --python build_interior.py -- prims.json"""
import bpy, bmesh, json, sys, math, mathutils
from mathutils.geometry import tessellate_polygon

data = json.load(open(sys.argv[sys.argv.index('--') + 1]))
COL = {'wall': (0.78, 0.75, 0.68, 1), 'core': (0.45, 0.46, 0.48, 1), 'slab': (0.42, 0.40, 0.37, 1),
       'stair': (0.22, 0.24, 0.30, 1), 'rail': (0.30, 0.16, 0.08, 1), 'metal': (0.55, 0.57, 0.60, 1),
       'desk': (0.66, 0.48, 0.28, 1), 'chair': (0.05, 0.05, 0.06, 1), 'fixture': (0.92, 0.93, 0.94, 1),
       'partition': (0.30, 0.38, 0.42, 1), 'column': (0.72, 0.60, 0.38, 1), 'glass': (0.55, 0.75, 0.80, 0.35),
       'shelf': (0.24, 0.16, 0.10, 1), 'door': (0.40, 0.23, 0.12, 1), 'bench': (0.15, 0.17, 0.18, 1),
       'ramp': (0.50, 0.48, 0.45, 1), 'service': (0.35, 0.45, 0.35, 1)}

def material(k):
    name = 'PlanInt_' + k
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; m.diffuse_color = COL[k]
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = COL[k]; b.inputs['Roughness'].default_value = 0.7
    if k == 'glass':
        b.inputs['Alpha'].default_value = 0.35; m.surface_render_method = 'BLENDED'
    return m

coll = bpy.data.collections[data['collection']]
root = bpy.data.objects.get(data['root']) if data.get('root') else None
removed = 0
for o in list(bpy.data.objects):
    if any(o.name.startswith(p) for p in data['delete']) and not any(o.name.startswith(k) for k in data['keep']):
        bpy.data.objects.remove(o, do_unlink=True); removed += 1

groups = {}
def G(name, mat):
    return groups.setdefault((name, mat), ([], []))

def prism(name, mat, corners, z0, z1):
    V, F = G(name, mat); n = len(V); k = len(corners)
    V += [(x, y, z0) for x, y in corners] + [(x, y, z1) for x, y in corners]
    F.append([n + i for i in reversed(range(k))]); F.append([n + k + i for i in range(k)])
    for i in range(k):
        j = (i + 1) % k; F.append([n + i, n + j, n + k + j, n + k + i])

for b in data['boxes']:
    (ax, ay), (bx, by) = b['a'], b['b']; L = math.hypot(bx - ax, by - ay)
    nx, ny = -(by - ay) / L * b['t'] / 2, (bx - ax) / L * b['t'] / 2
    z0, z1 = sorted((b['z0'], b['z1']))
    if z1 - z0 < 0.005: continue
    prism(b['g'], b['mat'], [(ax - nx, ay - ny), (bx - nx, by - ny), (bx + nx, by + ny), (ax + nx, ay + ny)], z0, z1)

for p in data['polys']:
    rings = [p['outer']] + p['holes']
    pts = [v for r in rings for v in r]
    tris = tessellate_polygon([[mathutils.Vector((x, y, 0)) for x, y in r] for r in rings])
    V, F = G(p['g'], p['mat']); n = len(V); k = len(pts)
    V += [(x, y, p['z0']) for x, y in pts] + [(x, y, p['z1']) for x, y in pts]
    for t in tris:
        a, b_, c = [pts[i] for i in t]
        ccw = (b_[0] - a[0]) * (c[1] - a[1]) - (b_[1] - a[1]) * (c[0] - a[0]) > 0
        t = list(t) if ccw else list(t)[::-1]
        F.append([n + k + i for i in t]); F.append([n + i for i in t[::-1]])
    off = 0
    for r in rings:
        m = len(r)
        for i in range(m):
            j = (i + 1) % m
            F.append([n + off + i, n + off + j, n + k + off + j, n + k + off + i])
        off += m

for (name, mat), (V, F) in groups.items():
    me = bpy.data.meshes.new(f'{name}_{mat}'); me.from_pydata(V, [], F); me.validate(); me.update()
    me.materials.append(material(mat))
    o = bpy.data.objects.new(f'{name}_{mat}', me); coll.objects.link(o)
    if root: o.parent = root

for m in list(bpy.data.meshes):
    if m.users == 0: bpy.data.meshes.remove(m)
bpy.ops.wm.save_mainfile(compress=True)
print('removed', removed, 'added', len(groups), 'groups', len(data['boxes']), 'boxes')
