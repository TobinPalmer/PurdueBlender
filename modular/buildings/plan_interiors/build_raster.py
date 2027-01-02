"""blender -b asset.blend --python build_raster.py -- prims.json out.blend"""
import bpy, json, sys, re
from mathutils.geometry import tessellate_polygon
from mathutils import Vector
src, out = sys.argv[sys.argv.index('--') + 1:]
D = json.load(open(src))
coll = next(c for c in bpy.data.collections if c.name.startswith('Asset_'))
root = next((o for o in bpy.data.objects if o.name.startswith('AssetRoot')), None)
gone = [o for o in bpy.data.objects if re.match(D['delete'], o.name)]
for o in gone: bpy.data.objects.remove(o, do_unlink=True)
COL = {'wall': (0.80, 0.77, 0.70, 1), 'core': (0.45, 0.46, 0.48, 1), 'slab': (0.45, 0.43, 0.40, 1), 'desk': (0.55, 0.38, 0.20, 1),
       'stair': (0.22, 0.24, 0.30, 1), 'rail': (0.30, 0.16, 0.08, 1), 'metal': (0.55, 0.57, 0.60, 1)}
G = {}
def mat(k):
    n = 'PlanInt_' + k; m = bpy.data.materials.get(n)
    if not m:
        m = bpy.data.materials.new(n); m.use_nodes = True; m.diffuse_color = COL[k]
        m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value = COL[k]
    return m
def prism(g, k, ring, z0, z1):
    V, F = G.setdefault((g, k), ([], [])); n = len(V); c = len(ring)
    V += [(x, y, z0) for x, y in ring] + [(x, y, z1) for x, y in ring]
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))
    idx = list(range(c)) if area > 0 else list(range(c))[::-1]
    for t in tessellate_polygon([[Vector((*ring[i], 0)) for i in idx]]):
        a, b, d = (idx[i] for i in t)
        s = (ring[b][0] - ring[a][0]) * (ring[d][1] - ring[a][1]) - (ring[b][1] - ring[a][1]) * (ring[d][0] - ring[a][0])
        if s < 0: b, d = d, b
        F.append([n + c + a, n + c + b, n + c + d]); F.append([n + a, n + d, n + b])
    for p, i in enumerate(idx):
        j = idx[(p + 1) % c]; F.append([n + i, n + j, n + c + j, n + c + i])
for b in D['boxes']:
    (ax, ay), (bx, by) = b['a'], b['b']; L = ((bx - ax) ** 2 + (by - ay) ** 2) ** .5
    if L == 0: continue
    nx, ny = -(by - ay) / L * b['t'] / 2, (bx - ax) / L * b['t'] / 2
    z0, z1 = sorted((b['z0'], b['z1']))
    prism(b['g'], b['mat'], [(ax - nx, ay - ny), (bx - nx, by - ny), (bx + nx, by + ny), (ax + nx, ay + ny)], z0, z1)
for p in D['polys']: prism(p['g'], p['mat'], [tuple(q) for q in p['outer']], p['z0'], p['z1'])
for (g, k), (V, F) in G.items():
    name = g if g.endswith(k) else f'{g}_{k}'
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old, do_unlink=True)
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); me.materials.append(mat(k))
    o = bpy.data.objects.new(name, me); coll.objects.link(o); o.parent = root
# stair openings through existing ground-floor slabs
cut = 0
for x0, y0, x1, y1 in D.get('cuts', []):
    for o in [o for o in coll.objects if re.match(r'KRAN_Int_Slabs', o.name)]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, 0))
        c = bpy.context.object; c.scale = (x1 - x0, y1 - y0, 0.3)
        md = o.modifiers.new('cut', 'BOOLEAN'); md.object = c; md.operation = 'DIFFERENCE'
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=md.name)
        bpy.data.objects.remove(c, do_unlink=True); cut += 1
for m in list(bpy.data.meshes):
    if m.users == 0: bpy.data.meshes.remove(m)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print('removed', len(gone), 'groups', len(G), 'boxes', len(D['boxes']), 'cuts', cut)
