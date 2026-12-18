"""Blender --python electrical_engineering_eaves.py -- SOURCE.blend OUTPUT.blend.

MSKTD hero photograph. Fit stepped brackets to the existing long facade and
its return. Retain the regular pitch except at the shared corner and the original three eave slabs.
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
    == "fe105a2a775f633491b3555b31261aca421c1ec14f8f62ad57eb187a53257b24"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
obj = bpy.data.objects["BHEE_Ext_Roof_MainU_eave_metal"]
mesh = obj.data
assert mesh.users == 1 and len(mesh.polygons) == 2772
up = Vector((0, 0, 1))
bm = bmesh.new()
cut = set()
# Depth relative to bracket center and elevation. The top touches the soffit.
profile = [
    (-0.295, 15.17),
    (0.367, 15.17),
    (0.367, 15.113),
    (0.322, 15.113),
    (0.322, 15.055),
    (0.229, 15.055),
    (0.229, 15.089),
    (-0.060, 14.982),
    (-0.060, 14.923),
    (-0.142, 14.923),
    (-0.142, 14.844),
    (-0.295, 14.844),
]
for i in [*range(18, 582, 6), *range(1962, 2424, 6)]:
    p = mesh.polygons[i]
    assert abs(p.center.z - 14.79) < 0.001
    ids = {j for face in mesh.polygons[i : i + 6] for j in face.vertices}
    assert len(ids) == 8 and not ids.intersection(cut)
    cut.update(ids)
    a, b, c = [mesh.vertices[j].co for j in p.vertices[:3]]
    outward = max((b - a, c - b), key=lambda v: v.length).normalized()
    axis = up.cross(outward)
    assert outward.x > 0.6
    center = p.center - up * p.center.z
    # Pull the two end brackets away from the intersecting corner.
    if i in (576, 2418):
        center += (mesh.polygons[i-6].center-p.center).normalized() * .21
    rings = []
    for offset in (-0.068, 0.068):
        ring = [
            bm.verts.new(center + axis * offset + outward * x + up * z)
            for x, z in profile
        ]
        bm.faces.new(ring)
        rings.append(ring)
    left, right = rings
    for k in range(len(profile)):
        bm.faces.new([left[k - 1], left[k], right[k], right[k - 1]])
assert len(cut) == 171 * 8
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.004, segments=2, affect="EDGES")
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
new = bpy.data.meshes.new("BHEE_ProfiledModillions")
bm.to_mesh(new)
bm.free()
assert not new.validate()
finish = bpy.data.materials.new("BHEE_WeatheredBronze")
finish.use_nodes = True
finish.diffuse_color = (0.175, 0.111, 0.061, 1)
shader = finish.node_tree.nodes.get("Principled BSDF")
shader.inputs["Base Color"].default_value = finish.diffuse_color
shader.inputs["Roughness"].default_value = 0.52
shader.inputs["Metallic"].default_value = 0.32
new.materials.append(finish)
brackets = bpy.data.objects.new(new.name, new)
obj.users_collection[0].objects.link(brackets)
bm = bmesh.new()
bm.from_mesh(mesh)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.verts[i] for i in cut], context="VERTS")
bm.to_mesh(mesh)
bm.free()
assert len(mesh.polygons) == 2772 - 171 * 6 and not mesh.validate()
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
