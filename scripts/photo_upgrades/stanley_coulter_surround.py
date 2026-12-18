"""Blender --python stanley_coulter_surround.py -- SOURCE.blend OUTPUT.blend.

South entrance, Purdue English front photograph. Estimate the stepped
limestone returns and letter relief using the existing door as a datum.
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
    == "8824786aaa090f72410d896d915877868f3e05ded8bcdb95b8e5be941e85dce6"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
portico = bpy.data.objects["SC_South_Main_Portico"]
mesh = portico.data
right = (mesh.vertices[1].co - mesh.vertices[0].co).normalized()
up = Vector((0, 0, 1))
back = up.cross(right)
center = mesh.polygons[0].center.copy() - 0.045 * back
center.z = 0

# Restrict color changes to the entrance, leaving shared interior stone alone.
for index in (0, 1):
    original = mesh.materials[index]
    local = original.copy()
    local.name = original.name + "_SouthPortal"
    for stop in local.node_tree.nodes["Color Ramp"].color_ramp.elements:
        r, g, b, a = stop.color
        stop.color = (r * 0.98, g * 0.85, b * 0.79, a)
    for name in (
        "SC_South_Main_Portico",
        "SC_South_Arch",
        "SC_Portico_Masonry",
        "SC_Portico_Inscription",
    ):
        obj = bpy.data.objects[name]
        for slot in obj.material_slots:
            if slot.material == original:
                slot.material = local

# Lapped stone courses running from the original jamb face to the lintel.
bm = bmesh.new()
profile = [
    (2.185, -0.045),
    (2.185, -0.098),
    (2.24, -0.098),
    (2.24, -0.145),
    (2.33, -0.145),
    (2.33, -0.176),
    (2.378, -0.176),
    (2.378, -0.159),
    (2.475, -0.159),
    (2.495, -0.179),
    (2.55, -0.179),
    (2.55, -0.045),
]
for side in (-1, 1):
    rings = []
    for height in (1.15, 5.10):
        rings.append(
            [
                bm.verts.new(center + side * x * right + y * back + height * up)
                for x, y in profile
            ]
        )
        bm.faces.new(rings[-1])
    a, b = rings
    for j in range(len(profile)):
        bm.faces.new([a[j - 1], a[j], b[j], b[j - 1]])

# Continue the outer stone fillet across the inscription.
for z, w, h, depth in [(5.136, 5.10, 0.072, 0.054), (5.505, 5.10, 0.082, 0.054)]:
    for v in bmesh.ops.create_cube(bm, size=1)["verts"]:
        x, y, d = v.co
        v.co = (
            center
            + right * (w * x)
            + back * (-0.125 + (y - 0.5) * depth)
            + up * (z + d * h)
        )
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.003, segments=2, affect="EDGES")
assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
trim = bpy.data.meshes.new("SC_SouthPortalMoulding")
bm.to_mesh(trim)
bm.free()
assert not trim.validate()
trim.materials.append(mesh.materials[0])
portico.users_collection[0].objects.link(bpy.data.objects.new(trim.name, trim))
letters = bpy.data.objects["SC_Portico_Inscription"]
letters.scale.y *= 0.63
letters.scale.x *= 0.91
letters.data.extrude = 0.005
letters.location += back * 0.006 - up * 0.039
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
