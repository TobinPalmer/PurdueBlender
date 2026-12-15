"""Restore the west lights of the 303 Waldron model. Run on the reviewed base."""
import hashlib
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == (
    '0b2b763bc84e08ab7c7276864b1a5538262cd9d78a4b8ee1092f6c79dcc4d8c0'
)
objects = bpy.data.objects
wall = objects['House_301840872']
bm = bmesh.new()
bm.from_mesh(wall.data)
bm.faces.ensure_lookup_table()
# Retain the slight bend in the survey outline and the original stone base.
bays = [2.842, 6.842, 10.841, 14.841, 17.841, 21.840, 25.840]
for face, row in ((bm.faces[3], bays[:5]), (bm.faces[5], bays[5:])):
    start, end = sorted((v.co.copy() for v in face.verts if v.co.z < 1), key=lambda p: p.y)
    normal = face.normal.copy()
    mat = face.material_index
    assert normal.x < -.99 and mat == 0
    bmesh.ops.delete(bm, geom=[face], context='FACES')
    ys = [start.y, *(y+d for y in row for d in (-.671, .671)), end.y]
    zs = [.48, 1.039, 2.751, 4.429, 6.141, 7.2]
    def point(y, z):
        p = start.lerp(end, (y-start.y)/(end.y-start.y))
        p.z = z
        return bm.verts.new(p)
    grid = [[point(y,z) for z in zs] for y in ys]
    for i, (a,b) in enumerate(zip(grid,grid[1:])):
        for j in range(len(zs)-1):
            if i%2 and j in (1,3):
                continue
            f = bm.faces.new([a[j],a[j+1],b[j+1],b[j]])
            f.material_index = mat
            f.normal_update()
            assert f.normal.dot(normal) > .999
bm.to_mesh(wall.data)
bm.free()
wall.data.update()

# Preserve the collector's connection at the roof end. Offset the outlets only.
for suffix, dy in zip(('', '.001', '.002', '.003'), (.42, -1.14, 1.33, -.27)):
    shift = Vector((.01484*dy,dy,0))
    for name in ('Downpipe','Kickout','Collector'):
        o = objects[name+suffix]
        if o.data.users > 1:
            o.data = o.data.copy()
        local = o.matrix_world.to_3x3().inverted() @ shift
        for v in o.data.vertices:
            if (o.matrix_world @ v.co).x < -401:
                v.co += local
        o.data.update()

# Raise the formerly full-height shades. Keep valances fixed and stack
# the existing slats beneath each headrail. Leave other furniture untouched.
shade = objects['Photographic revision 76']
bm = bmesh.new()
bm.from_mesh(shade.data)
remaining = set(bm.verts)
panels = 0
while remaining:
    stack = [remaining.pop()]
    part = []
    while stack:
        v = stack.pop()
        part.append(v)
        for e in v.link_edges:
            w = e.other_vert(v)
            if w in remaining:
                remaining.remove(w)
                stack.append(w)
    coords = [shade.matrix_world @ v.co for v in part]
    center = sum(coords, Vector())/len(coords)
    height = max(p.z for p in coords)-min(p.z for p in coords)
    if center.x > -401.6 or .03 < height < 1:
        continue
    panels += int(height > 1)
    head = 6.153 if center.z > 3.5 else 2.763
    ratio = .30 if center.z > 3.5 else .22
    for v,p in zip(part,coords):
        p.z = head + (p.z-head)*ratio
        v.co = shade.matrix_world.inverted() @ p
assert panels == 14, panels
bm.to_mesh(shade.data)
bm.free()
shade.data.update()
# Four layered pictures had been centered in the masonry, with the
# silhouettes showing outdoors. Hang them on the inside piers between lights.
for o in objects:
    if not o.name.startswith(('Fitout Detail Side panel ', 'Fitout Detail Silhouette ')):
        continue
    for v in o.data.vertices:
        p = o.matrix_world @ v.co
        old, new = min(zip((15.60,19.43,23.80,27.12),(16.34,19.84,23.84,27.84)),
                       key=lambda pair: abs(p.y-pair[0]))
        depth = p.x - (-402.206 + .015*(old-15.60))
        p.y = new + .525*(p.y-old)
        p.z = 2.10 + .525*(p.z-2.10)
        p.x = -402.442 + .01493*(p.y+.157) + .046 + depth*.57
        v.co = o.matrix_world.inverted() @ p
    o.data.update()
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
