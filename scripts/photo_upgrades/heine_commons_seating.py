"""Heine Pharmacy student commons, from research photo dc_interior_05.jpg:
turn the left lounge chair toward the other seat and set the side table back toward the wall."""
import bpy, bmesh, math
from mathutils import Matrix, Vector

root = bpy.data.objects['AssetRoot_heine_pharmacy']
obj = bpy.data.objects['RHPH_Floors2_3_CommonsAndClassrooms']
assert not obj.get('heine_commons_seating'), 'already applied'
M = root.matrix_world.inverted() @ obj.matrix_world

bm = bmesh.new(); bm.from_mesh(obj.data); seen = set(); chair, table = [], []
for v0 in bm.verts:
    if v0 in seen: continue
    stack = [v0]; seen.add(v0); part = []
    while stack:
        a = stack.pop(); part.append(a)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b not in seen: seen.add(b); stack.append(b)
    P = [M @ v.co for v in part]
    lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]
    if not (lo[0] > -7.4 and hi[0] < -5.2 and lo[1] > 0 and hi[1] < 1.44 and lo[2] > 3.7 and hi[2] < 5.0 and part[0].link_faces):
        continue
    mat = obj.data.materials[part[0].link_faces[0].material_index].name
    cx = (lo[0] + hi[0]) / 2
    if mat in ('RHPH_Teal_Chair', 'RHPH_Commons_Charcoal') and cx < -5.75: chair += part
    elif mat == 'RHPH_Light_Oak': (chair if cx < -5.97 else table).extend(part)
    elif mat == 'RHPH_White_Furniture' and hi[0] - lo[0] < .7: table += part
assert chair and table
print('chair verts', len(chair), 'table verts', len(table))

P = [M @ v.co for v in chair]
pivot = Vector(((min(p.x for p in P) + max(p.x for p in P)) / 2, (min(p.y for p in P) + max(p.y for p in P)) / 2, 0))
turn = Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(38), 4, 'Z') @ Matrix.Translation(-pivot)
back = Matrix.Translation((0, .40, 0))
for verts, T in ((chair, turn), (table, back)):
    L = M.inverted() @ T @ M
    for v in verts: v.co = L @ v.co
bm.to_mesh(obj.data); bm.free(); obj.data.update()
obj['heine_commons_seating'] = 1

# Keep any seat / interaction markers with the chair and table.
for o in bpy.data.objects:
    if o.type == 'EMPTY' and o != root:
        p = root.matrix_world.inverted() @ o.matrix_world.translation
        if -6.85 < p.x < -5.2 and 0 < p.y < 1.4 and 3.6 < p.z < 5.0:
            print('marker near seating', o.name, [round(c, 2) for c in p])
