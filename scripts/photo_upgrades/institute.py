"""Waldron Street approach and assembly room troffers. Run on the reviewed base."""
import hashlib
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == 'a5b34af5a56a83234a45c3be3e2f6a15293b9058f6621cbc96976a6b415174aa'
asset = next(c for c in bpy.context.scene.collection.children if c.name.startswith('Asset_'))
angle = math.radians(1.4183)
rotation = Matrix.Rotation(angle, 3, 'Z')


def place(name, data, x, y, z):
    obj = bpy.data.objects.new(name, data)
    asset.objects.link(obj)
    obj.location = Vector((-328.4901, -290.2452, 0)) + rotation @ Vector((x, y, z))
    obj.rotation_euler.z = angle
    return obj


def finish(name, bm, materials):
    data = bpy.data.meshes.new(name)
    bm.to_mesh(data)
    bm.free()
    for mat in materials:
        data.materials.append(bpy.data.materials[mat])
    return data


# The existing luminous rectangles are batched with the office fixtures.
# Seat a shared metal return and twin lens dividers under each assembly lens.
bm = bmesh.new()
for x in (-.267, -.088, .088, .267):
    verts = bmesh.ops.create_cube(bm, size=1)['verts']
    for v in verts:
        v.co = (x + .012*v.co.x, 1.09*v.co.y, .019*v.co.z)
for y in (-.54, .54):
    verts = bmesh.ops.create_cube(bm, size=1)['verts']
    for v in verts:
        v.co = (.546*v.co.x, y + .012*v.co.y, .019*v.co.z)
trim = finish('Institute • recessed troffer trim', bm, ['Satin aluminum'])
light = bpy.data.lights.new('Institute • assembly fluorescent bank', 'AREA')
light.shape = 'RECTANGLE'
light.size, light.size_y = .51, 1.05
light.energy = 19
light.color = (1, .91, .79)
for side, x in [('west', 2.74), ('east', 5.79)]:
    for row in range(5):
        y = 1.22 + row*3.05
        name = f'Institute • assembly {side} {row+1}'
        for obj in (place(name+' lens frame', trim, x, y, 2.895),
                    place(name+' light', light, x, y, 2.878)):
            obj['fixture_group'] = 'institute/assembly/'+side
            obj['fixture_row'] = row+1

# Low clipped hedge flanking the landing. Keep both paths and the plaque clear.
rng = random.Random(58)
for name, x, start, end, height in [
        ('south return', -11.16, 1.1, 5.18, .69),
        ('west border', -10.48, -13.8, 1.48, .77),
        ('north border', -10.21, 9.72, 15.91, .78)]:
    bm = bmesh.new()
    for j in range(round((end-start)*4)+1):
        for dx in [-.18, .18]:
            y = start + j*.25 + rng.uniform(-.06, .06)
            h = height + rng.uniform(-.06, .06)
            part = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)['verts']
            for v in part:
                v.co = (dx + .361*v.co.x, y-start + .382*v.co.y, h*(.46+.55*v.co.z))
            for face in sorted({f for v in part for f in v.link_faces}, key=lambda f: tuple(f.calc_center_median())):
                face.normal_update()
                face.material_index = rng.choice([0, 1, 1, 2] if face.normal.z>.25 else [0, 0, 1])
    place('Waldron • '+name, finish(name, bm, ['Juniper','Pine green','Leaf green']), x, start, 0)

bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()), compress=True)
