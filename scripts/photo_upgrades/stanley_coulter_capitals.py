"""Estimate the shallow relief between the south column necks and square caps.

The Purdue English photograph supports a carved transition. The repeat count
and ridge profile are interpretations of the small visible shadow pattern.
"""

import hashlib
import sys
from math import cos, sin, tau
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert hashlib.sha256(src.read_bytes()).hexdigest() == (
    "0292628b845063e47cd606f2835f8a9bedfda1d0ae355ab67bfdb2281d9328e3"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
portal = bpy.data.objects["SC_South_Main_Portico"]
mesh = portal.data
right = (mesh.vertices[1].co - mesh.vertices[0].co).normalized()
up = Vector((0, 0, 1))
back = up.cross(right)
origin = mesh.polygons[0].center.copy() + 0.150 * back
origin.z = 0
bm = bmesh.new()
# The inner return seats inside the existing taper. Each outer ridge widens
# before curling back under the lip. Heights are in the library coordinates.
profile = [
    (4.801, 0.198, 0, 0),
    (4.801, 0.217, 0, 0),
    (4.806, 0.219, 0.002, 0.32),
    (4.815, 0.221, 0.008, 0.47),
    (4.833, 0.225, 0.017, 0.62),
    (4.850, 0.232, 0.023, 0.79),
    (4.864, 0.239, 0.025, 0.91),
    (4.874, 0.245, 0.022, 0.95),
    (4.881, 0.249, 0.016, 0.87),
    (4.887, 0.253, 0.005, 0.64),
    (4.890, 0.254, 0, 0),
    (4.890, 0.228, 0, 0),
]
repeats = 16
samples = 20
for side in (-1, 1):
    center = origin + side * 1.78 * right
    rings = []
    for z, base, relief, spread in profile:
        ring = []
        for index in range(repeats * samples):
            angle = tau * index / (repeats * samples)
            distance = abs((index / samples + 0.5) % 1 - 0.5) * 2
            t = min(1, distance / spread) if spread else 1
            lobe = (0.5 + 0.5 * cos(t * tau / 2)) ** 0.65
            vein = 0.17 * max(0, 1 - 4 * t) ** 2
            radius = base + relief * (lobe + vein)
            radial = right * cos(angle) + back * sin(angle)
            ring.append(bm.verts.new(center + radius * radial + z * up))
        rings.append(ring)
    for j, row in enumerate(rings):
        prev = rings[j - 1]
        for i in range(len(row)):
            face = bm.faces.new((prev[i - 1], prev[i], row[i], row[i - 1]))
            face.smooth = j not in (0, 1, len(rings) - 1)
bm.normal_update()
assert bm.calc_volume(signed=True) > 0
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
assert min(f.calc_area() for f in bm.faces) > 1e-8
uv = bm.loops.layers.uv.new("UVMap")
for face in bm.faces:
    axis = right if abs(face.normal.dot(right)) < 0.8 else back
    vertical = up if abs(face.normal.z) < 0.8 else back
    for loop in face.loops:
        loop[uv].uv = (loop.vert.co.dot(axis), loop.vert.co.dot(vertical))
detail = bpy.data.meshes.new("SC_SouthCapitalRelief")
bm.to_mesh(detail)
bm.free()
assert not detail.validate()
detail.materials.append(mesh.materials[0])
portal.users_collection[0].objects.link(bpy.data.objects.new(detail.name, detail))
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
