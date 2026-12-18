"""Rebuild the twelve first-floor teaching lab chairs from MSKTD photo 06."""
from pathlib import Path
from math import sin, cos, tau
import hashlib
import sys

import bmesh
import bpy
from mathutils import Vector, Matrix

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert hashlib.sha256(src.read_bytes()).hexdigest() == (
    '3f32b61dfab3af130ed3b02ca03c2d01b4231bc45cf210a23f80b6e28b2ec8e1'
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
prefix = 'BHEE_Int_1F_LabFurn_'
seat = bpy.data.objects[prefix + 'int_seat_dark']
metal = bpy.data.objects[prefix + 'dark_metal']
centers = [f.center.copy() for f in seat.data.polygons
           if f.normal.z > .99 and f.area > .15 and f.center.y > 4.5 and f.center.x < -21]
assert len(centers) == 12
bm = bmesh.new()
for obj, count in ((seat, 144), (metal, 720)):
    bm.from_mesh(obj.data)
    remove = [v for v in bm.verts if v.co.z < 4.47 and
              any((v.co.xy - c.xy).length < .35 for c in centers)]
    assert len(remove) == count, (obj.name, len(remove))
    bmesh.ops.delete(bm, geom=remove, context='VERTS')
    bm.to_mesh(obj.data)
    bm.clear()

up = Vector((0, 0, 1))


def part(m, slot, radius=None):
    if radius:
        vs = bmesh.ops.create_cone(bm, segments=12, cap_ends=True,
                                   radius1=radius, radius2=radius, depth=1, matrix=m)['verts']
    else:
        vs = bmesh.ops.create_cube(bm, size=1, matrix=m)['verts']
    if not radius:
        for v in vs:
            for face in v.link_faces:
                face.material_index = slot
        for v in vs:
            for face in v.link_faces:
                face.normal_update()
        edges = {e for v in vs for e in v.link_edges}
        bmesh.ops.bevel(bm, geom=list(edges) + list(vs), offset=.026 if m.col[0].length > .35 else .009,
                        segments=4, profile=.5, affect='EDGES')
        return
    for v in vs:
        for f in v.link_faces:
            f.material_index = slot


def rod(a, b, radius, slot=1):
    a, b = Vector(a), Vector(b)
    d = b - a
    part(frame @ Matrix.Translation((a+b)/2) @ d.to_track_quat('Z','Y').to_matrix().to_4x4()
         @ Matrix.Diagonal((1, 1, d.length, 1)), slot, radius)


def pad(x, y, z, w, d, h, slot=0, tilt=0):
    part(frame @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(tilt, 4, 'X')
         @ Matrix.Diagonal((w, d, h, 1)), slot)


for i, c in enumerate(centers):
    front = (centers[i ^ 1] - c).normalized()
    assert abs((centers[i ^ 1] - c).length - 1.8) < .001
    frame = Matrix((front.cross(up), front, up)).transposed().to_4x4()
    frame.translation = Vector((c.x, c.y, 3.5))
    pad(0, 0, .488, .456, .414, .064)
    pad(0, 0, .44, .246, .232, .04, 1)
    pad(0, -.219, .786, .417, .075, .363, tilt=.13)
    rod((0, -.08, .435), (0, -.245, .48), .022)
    rod((0, -.245, .48), (0, -.262, .77), .022)
    for sign in (-1, 1):
        x = sign * .243
        rod((0, -.032, .437), (x, -.032, .45), .014)
        rod((x, -.032, .45), (x, -.032, .683), .016)
        pad(x, -.012, .698, .065, .246, .033)
    rod((0, 0, .075), (0, 0, .315), .039)
    rod((0, 0, .31), (0, 0, .43), .024, 2)
    for j in range(5):
        a = tau * j / 5
        r = Vector((cos(a), sin(a), 0))
        t = up.cross(r)
        wheel = .29*r + .032*up
        rod(.122*up, .29*r + .077*up, .019)
        rod(wheel, wheel+.05*up, .013)
        for sign in (-1, 1):
            rod(wheel+sign*.009*t, wheel+sign*.027*t, .032, 0)
        rod(.202*up, .23*r + .202*up, .008)
    loops = []
    for j in range(48):
        a = tau*j/48
        r = Vector((cos(a), sin(a), 0))
        loops.append([bm.verts.new(frame @ ((.23+.009*cos(tau*k/8))*r +
                                            (.202+.009*sin(tau*k/8))*up)) for k in range(8)])
    for a, b in zip(loops, loops[1:]+loops[:1]):
        for k in range(8):
            face = bm.faces.new((a[k-1], b[k-1], b[k], a[k]))
            face.material_index = 1
            face.smooth = True

bm.normal_update()
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
mesh = bpy.data.meshes.new('BHEE adjustable lab chairs')
bm.to_mesh(mesh)
bm.free()
for obj in (seat, metal, bpy.data.objects[prefix+'silver']):
    mesh.materials.append(obj.data.materials[0])
assert not mesh.validate()
chairs = bpy.data.objects.new(mesh.name, mesh)
seat.users_collection[0].objects.link(chairs)
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
