"""Blender --python marriott_chairs.py -- SOURCE.blend OUTPUT.blend.

CSO Marriott 05 shows swept backs. Keep the existing desk and caster layout.
"""

import hashlib
import sys
from pathlib import Path
import bmesh
import bpy
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "8f5609bb30cf75ec4f6cf40a112d08e405552ef9f09ccb48c3d720a5467bcd76"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
mesh = bpy.data.objects["MRRT_Interior_DemoAuditorium"].data
assert mesh.materials[16].name.startswith("MRRT_Chair_Mesh")
bm = bmesh.new()
bm.from_mesh(mesh)
fronts = [
    f
    for f in bm.faces
    if f.material_index == 16
    and 0.159 < f.calc_area() < 0.16
    and 0.15 < f.normal.z < 0.16
]
assert len(fronts) == 40
bm.faces.ensure_lookup_table()
# Collect the paired six-sided side rails before changing face indices.
pairs = []
for f in fronts:
    rails = []
    for offset in (3, 25):
        sides = [bm.faces[f.index + offset + j] for j in range(6)]
        rail = {v for side in sides for v in side.verts}
        assert len(rail) == 12 and all(side.material_index == 3 for side in sides)
        rails.append(rail)
    pairs.append((f, rails))
for f, rails in pairs:
    vertices = {v for corner in f.verts for e in corner.link_edges for v in e.verts}
    assert len(vertices) == 8
    forward = Vector((f.normal.x, f.normal.y, 0)).normalized()
    axis = Vector((0, 0, 1)).cross(forward)

    # Build a closed swept section with twelve strips across the width.
    low = sorted(vertices, key=lambda v: v.co.z)[:4]
    high = vertices - set(low)
    bottom = sum((v.co for v in low), Vector()) / 4
    top = sum((v.co for v in high), Vector()) / 4
    for rail in rails:
        for v in rail:
            assert abs((v.co - bottom).dot(axis)) < 0.24
            if v.co.z > bottom.z + 0.19:
                v.co += forward * 0.05 - Vector((0, 0, 0.033))
            else:
                v.co += forward * 0.014
    rings = []
    for j in range(13):
        t = (j - 6) / 6
        a = bottom + axis * (0.215 * t) + forward * (0.014 * t * t)
        b = (
            top
            + axis * (0.2 * t)
            + forward * (0.05 * t * t)
            - Vector((0, 0, 0.033 * t**8))
        )
        rings.append(
            [
                bm.verts.new(pt + forward * offset)
                for pt, offset in ((a, -0.0125), (a, 0.0125), (b, 0.0125), (b, -0.0125))
            ]
        )
    faces = [bm.faces.new(rings[0]), bm.faces.new(rings[-1])]
    for a, b in zip(rings, rings[1:]):
        for i in range(4):
            faces.append(bm.faces.new((a[i - 1], a[i], b[i], b[i - 1])))
    for face in faces:
        face.material_index = 16
        face.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    for v in vertices:
        bm.verts.remove(v)
    verts = [v for ring in rings for v in ring]
    assert all(e.is_manifold for v in verts for e in v.link_edges)
    bm.normal_update()
    outline = {e for v in verts for e in v.link_edges if e.calc_face_angle(0) > 0.6}
    bmesh.ops.bevel(bm, geom=list(outline), offset=0.005, segments=2, affect="EDGES")
bm.normal_update()
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
