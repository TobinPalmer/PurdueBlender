"""Potter 337 lab: wood shelving, flexible exhaust hose, branch duct and bench service drops.
Reference: audit/potter_engineering/second_pass/sources/study2016_potr_labs_interior_sheet.jpg (p.242, POTR 337).
Room extent from plan2016_third_registered_local.jpg. Sizes and exact placement are estimates.
Run: blender -b modular/buildings/potter_engineering.blend -P <this file>
"""
import bpy, bmesh, math
from mathutils import Vector

col = bpy.data.collections['Asset_potter_engineering']
M = bpy.data.materials
wood, metal, pale, dark = (M[n] for n in ('POTR_SP_Interior_Wood', 'POTR_SP_Interior_Metal_Grey',
    'POTR_r08_Lab_Service_Pale_Pipe', 'POTR_r08_Lab_Service_Dark_Metal'))
assert not any(o.name.startswith('POTR_r10_337_') for o in bpy.data.objects), 'already applied'

def obj(name, bm, mat):
    me = bpy.data.meshes.new('POTR_r10_337_' + name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); me.materials.append(mat)
    col.objects.link(bpy.data.objects.new(me.name, me))

def box(bm, a, b):
    r = bmesh.ops.create_cube(bm, size=1)
    for v in r['verts']:
        v.co = Vector([(a[i] + b[i]) / 2 + v.co[i] * (b[i] - a[i]) for i in range(3)])

def tube(bm, pts, radius, rib=0.0, seg=14, steps=24):
    P = [Vector(p) for p in pts]
    path = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for k in range(steps):
            t = k / steps
            path.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    path.append(P[-1])
    rings = []
    normal = None
    for i, p in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        normal = d.orthogonal().normalized() if normal is None else (normal - d * normal.dot(d)).normalized()
        side = d.cross(normal)
        r = radius + (rib if i % 2 else 0)
        rings.append([bm.verts.new(p + (normal * math.cos(a) + side * math.sin(a)) * r)
                      for a in (2 * math.pi * s / seg for s in range(seg))])
    for a, b in zip(rings, rings[1:]):
        for s in range(seg):
            bm.faces.new((a[s], a[(s + 1) % seg], b[(s + 1) % seg], b[s]))

# Tall open wood bookshelf on the west wall, south of the door.
bm = bmesh.new()
x0, x1, y0, y1, z = 21.52, 21.90, 29.4, 31.4, 9.1
for y in (y0, (y0 + y1) / 2 - 0.02, y1 - 0.04):
    box(bm, (x0, y, z), (x1, y + 0.04, z + 2.1))
for h in (0.08, 0.48, 0.88, 1.28, 1.68, 2.06):
    box(bm, (x0, y0, z + h), (x1, y1, z + h + 0.04))
box(bm, (x0, y0, z), (x0 + 0.02, y1, z + 2.1))
obj('Wood_Bookshelf', bm, wood)

# Corrugated flexible exhaust hose rising from beside the south bench.
bm = bmesh.new()
tube(bm, [(27.75, 28.1, 9.75), (27.25, 28.05, 9.25), (26.75, 28.2, 9.55), (26.85, 28.55, 10.45), (27.15, 28.9, 10.85), (27.15, 29.1, 11.12)], 0.11, rib=0.014)
obj('Flex_Exhaust_Hose', bm, metal)

# Rectangular branch duct the hose feeds, hung under the waffle slab.
bm = bmesh.new()
box(bm, (26.95, 28.9, 11.1), (27.35, 34.9, 11.36))
for y in (29.6, 31.4, 33.2, 34.7):
    box(bm, (26.93, y, 11.08), (27.37, y + 0.04, 11.38))
    for x in (26.96, 27.32):
        box(bm, (x, y + 0.01, 11.36), (x + 0.02, y + 0.03, 11.6))
obj('Branch_Duct', bm, metal)

# Thin service drops from the ceiling to the south bench.
bm = bmesh.new()
for x in (28.05, 29.95):
    tube(bm, [(x, 28.35, 9.98), (x, 28.35, 11.6)], 0.022, seg=8, steps=1)
obj('Bench_Service_Drops', bm, pale)

bpy.ops.wm.save_mainfile(compress=True)
print('APPLIED')
