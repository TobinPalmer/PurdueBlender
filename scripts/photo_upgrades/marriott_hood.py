"""Marriott demonstration kitchen. Dimensions estimated from CSO photograph 05."""
from pathlib import Path
import hashlib
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert hashlib.sha256(src.read_bytes()).hexdigest() == (
    '64a8fb5cef2f6716560cd17b49c8dd84b91d5b07db90bc67738d105f5e2eabd5'
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
room = bpy.data.objects['MRRT_Interior_DemoAuditorium']
mesh = room.data
hood = mesh.polygons[195]
assert hood.material_index == 8 and abs(hood.area - 12.296) < .001
up = Vector((0, 0, 1))
frame = Matrix((hood.normal.cross(up), hood.normal, up)).transposed().to_4x4()
frame.translation = hood.center
# Retire the low centered black block and its short post.
old = {i for p in mesh.polygons[198:218] for i in p.vertices}
assert len(old) == 32 and all(p.material_index == 3 for p in mesh.polygons[198:218])
assert not any(i in old for p in mesh.polygons if not 198 <= p.index < 218 for i in p.vertices)
bm = bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index in old], context='VERTS')
bm.to_mesh(mesh)
bm.clear()
assert not mesh.validate()
steel, dark, screen, pale, chrome = range(5)


def mark(verts, slot):
    for v in verts:
        for face in v.link_faces:
            face.material_index = slot


def box(pos, size, slot, basis=frame):
    mat = basis @ Matrix.Translation(pos) @ Matrix.Diagonal((*size, 1))
    mark(bmesh.ops.create_cube(bm, size=1, matrix=mat)['verts'], slot)


def rod(a, b, radius, slot):
    a, b = Vector(a), Vector(b)
    d = b - a
    mat = frame @ Matrix.Translation((a+b)/2) @ d.to_track_quat('Z','Y').to_matrix().to_4x4()
    mark(bmesh.ops.create_cone(bm, segments=24, cap_ends=True, radius1=radius,
                               radius2=radius, depth=d.length, matrix=mat)['verts'], slot)


# Stepped steel skins leave the darker original surface visible at each joint.
for i in range(8):
    for z, h in [(-.188, .675), (.345, .372)]:
        box(((i-3.5)*1.45, .004, z), (1.44, .012, h), steel)
for sign in (-1, 1):
    box((sign*5.803, -1.05, .153), (.01, 2.09, .009), dark)
    box((sign*5.803, -1.05, -.49), (.01, 2.09, .009), dark)
    for y in (-2.04, -.06):
        box((sign*5.803, y, -.168), (.01, .01, .641), dark)

# The cameras flank the prep area. The lower lens points toward the worktop.
for x in (-4.87, 3.94):
    box((x, .036, .475), (.112, .067, .097), steel)
    rod((x, .066, .49), (x, .066, -.52), .023, chrome)
    rod((x, .066, -.55), (x, .066, -.49), .116, pale)
    rod((x, .066, -.581), (x, .066, -.548), .096, dark)
    rod((x, .066, -.62), (x, .066, -.579), .066, pale)
    mark(bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=.079,
                                   matrix=frame @ Matrix.Translation((x, .066, -.664)))['verts'], pale)
    rod((x, .099, -.702), (x, .132, -.745), .039, dark)
    rod((x, .130, -.743), (x, .137, -.752), .027, screen)

display = frame @ Matrix.Translation((1.15, .19, -.09)) @ Matrix.Rotation(-.29, 4, 'X')
for x in (.72, 1.58):
    box((x, .04, .451), (.094, .079, .084), steel)
    rod((x, .076, .451), (x, .139, .451), .019, chrome)
    rod((x, .139, .451), (x, .139, .045), .019, dark)
    box((x, .139, .045), (.108, .092, .11), dark)
box((0, 0, 0), (1.28, .068, .75), dark, display)
box((0, .036, 0), (1.222, .006, .692), screen, display)
bm.normal_update()
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
detail = bpy.data.meshes.new('MRRT_DemoHood')
bm.to_mesh(detail)
bm.free()
for i in (8, 3, 5, 6, 10):
    detail.materials.append(mesh.materials[i])
assert not detail.validate()
obj = bpy.data.objects.new(detail.name, detail)
room.users_collection[0].objects.link(obj)
bevel = obj.modifiers.new('Folded edges', 'BEVEL')
bevel.width = .001
bevel.segments = 2
bevel.limit_method = 'ANGLE'
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
