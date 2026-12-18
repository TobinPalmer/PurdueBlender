"""Adjust the west sign to the proportions in church photographs J and L."""
from pathlib import Path
import hashlib
import sys

import bpy
import bmesh
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert hashlib.sha256(src.read_bytes()).hexdigest() == (
    'd6f60cd1bdc3544bf0ab26150cc9eea7c416bf970d72267a336b808368ccf0df'
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
shell = bpy.data.objects['ULu_Exterior_Shell']
lower = bpy.data.objects['ULu_Sign_West_LUTHERAN.001']
basis = lower.matrix_world.copy()
inverse = basis.inverted()
# The left bay extends from -4.25 to 3.30 along the lettering axis.
for name, width, height, center in [('LUTHERAN', 4.55, .54, .01), ('UNIVERSITY', 3.24, .215, .454)]:
    obj = bpy.data.objects['ULu_Sign_West_' + name + '.001']
    mesh = obj.data
    assert mesh.users == 1
    local = inverse @ obj.matrix_world
    restore = local.inverted()
    points = [local @ v.co for v in mesh.vertices]
    x, y, _ = zip(*points)
    xmin, ymin = min(x), min(y)
    dx, dy = max(x) - xmin, max(y) - ymin
    for v, p in zip(mesh.vertices, points):
        p.x = .32 + width*((p.x-xmin)/dx-.5)
        p.y = center + height*((p.y-ymin)/dy-.5)
        v.co = restore @ p
    mesh.update()
    assert not mesh.validate()

# Retain the five existing sign elements and their depth. Vary their widths
# and top slopes to suggest the rising pipes and peaked church silhouette.
assert all(p.material_index == 6 for p in shell.data.polygons[569:599])
transform = inverse @ shell.matrix_world
restore = transform.inverted()
for j, (left, end, low, high) in enumerate([
    (-3.53, -3.431, .31, .35), (-3.305, -3.206, .42, .46),
    (-3.08, -2.981, .54, .58), (-2.947, -2.639, .65, .561),
    (-2.599, -2.245, .56, .32)
]):
    vertices = shell.data.vertices[852+j*8:860+j*8]
    for v in vertices:
        p = transform @ v.co
        assert -3.88 < p.x < -3.02 and -.22 < p.y < .58
        first = p.x < -3.81 + j*.18
        p.x = left if first else end
        p.y = (low if first else high) if p.y > 0 else -.26
        v.co = restore @ p
shell.data.update()
assert not shell.data.validate()

# Raised bronze cross against the wider white panel.
bm = bmesh.new()
for x, y, w, h in [(-2.49, .079, .041, .573), (-2.49, .254, .175, .042)]:
    for v in bmesh.ops.create_cube(bm, size=1)['verts']:
        a, b, c = v.co
        v.co = basis @ Vector((x+w*a, y+h*b, .021+c*.016+(.002 if w>.1 else 0)))
bm.normal_update()
assert all(e.is_manifold for e in bm.edges)
detail = bpy.data.meshes.new('ULu_WestEmblemCross')
bm.to_mesh(detail)
bm.free()
detail.materials.append(shell.data.materials[3])
assert not detail.validate()
shell.users_collection[0].objects.link(bpy.data.objects.new(detail.name, detail))
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
