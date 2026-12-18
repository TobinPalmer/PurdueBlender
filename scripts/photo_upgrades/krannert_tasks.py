"""Blender --python krannert_tasks.py -- SOURCE.blend OUTPUT.blend.

Parrish Library, Purdue booth photograph and MEL layout. Keep the sixteen
existing rolling bases. Profiles and screen positions are visual estimates.
"""

import hashlib
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert (
    hashlib.sha256(src.read_bytes()).hexdigest()
    == "adba1ca3871c354358a6f6fdfdc8e2a888226f8fa96f73cd034be8cf9aef1d54"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
prefix = "KRAN_Int_2F_WindingTable_"
metal = bpy.data.objects[prefix + "dark_bronze"].data
chairs = bpy.data.objects[prefix + "dr_blue"]
assert chairs.matrix_world.is_identity and len(chairs.data.polygons) == 896
up = Vector((0, 0, 1))


def material(name, color):
    mat = bpy.data.materials.new("KRAN_Study_" + name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = 0.61
    return mat


ivory = material("Ivory", (0.76, 0.735, 0.69))
gray = material("Seat", (0.26, 0.25, 0.235))
fabric = material("Back", (0.385, 0.38, 0.36))
brushed = material("Aluminum", (0.54, 0.525, 0.49))
brushed.node_tree.nodes.get("Principled BSDF").inputs["Metallic"].default_value = 0.55
metal.materials.append(ivory)
metal.materials.append(brushed)
bm = bmesh.new()


def box(x, y, z, w, d, h, slot, radius):
    vs = bmesh.ops.create_cube(
        bm,
        size=1,
        matrix=frame @ Matrix.Translation((x, y, z)) @ Matrix.Diagonal((w, d, h, 1)),
    )["verts"]
    for v in vs:
        for f in v.link_faces:
            f.material_index = slot
    bmesh.ops.bevel(
        bm,
        geom=vs + list({e for v in vs for e in v.link_edges}),
        segments=3,
        offset=radius,
        material=slot,
        affect="EDGES",
    )


for group in range(8):
    start = group * 310
    light = metal.polygons[start + 35].center.copy()
    light.z = 0
    for side in (0, 1):
        base = start + 42 + side * 134
        stem = metal.polygons[base + 11]
        assert abs(stem.center.z - 5.04) < 0.001
        center = stem.center.copy()
        center.z = 0
        forward = (light - center).normalized()
        frame = Matrix((forward.cross(up), forward, up)).transposed().to_4x4()
        frame.translation = center
        # Keep the tire tread dark and the seat height fixed.
        for spoke in range(5):
            j = base + 12 + spoke * 16
            for p in metal.polygons[j : j + 6]:
                p.material_index = 2
        # Terminate the existing rear support in the new lower rail,
        # below the mesh insert. Preserve its lower attachment.
        post = {v for p in metal.polygons[base + 92 : base + 102] for v in p.vertices}
        assert len(post) == 16
        for i in post:
            v = metal.vertices[i]
            if v.co.z > 5.2:
                assert abs(v.co.z - 5.28) < 0.001
                v.co.z = 5.17
        for p in metal.polygons[base + 92 : base + 134]:
            p.material_index = 1
        box(0, -0.025, 5.059, 0.476, 0.458, 0.038, 0, 0.014)
        box(0, -0.023, 5.108, 0.473, 0.454, 0.060, 1, 0.028)

        # Tapered curved back with pale rails and a recessed textile insert.
        def point(x, z, d):
            t = (z - 5.14) / 0.4
            return frame @ Vector(
                (
                    x * (1 + 0.12 * t),
                    -0.217 - 0.065 * t + 0.045 * (x / 0.207) ** 2 + d,
                    z,
                )
            )

        def sweep(xs, z0, z1, depth, slot):
            rings = []
            for x in xs:
                rings.append(
                    [
                        bm.verts.new(point(x, z, d))
                        for z, d in [
                            (z0, -depth),
                            (z0, depth),
                            (z1, depth),
                            (z1, -depth),
                        ]
                    ]
                )
            for ring in [rings[0], rings[-1]]:
                bm.faces.new(ring).material_index = slot
            for a, b in zip(rings, rings[1:]):
                for j in range(4):
                    f = bm.faces.new([a[j - 1], a[j], b[j], b[j - 1]])
                    f.material_index = slot
                    f.smooth = j in (1, 3)

        xs = [-0.185 + 0.37 * j / 20 for j in range(21)]
        sweep(xs, 5.182, 5.509, 0.009, 2)
        sweep(xs, 5.138, 5.182, 0.021, 0)
        sweep(xs, 5.509, 5.54, 0.021, 0)
        for sign in (-1, 1):
            sweep([0.185 * sign, 0.207 * sign], 5.138, 5.54, 0.021, 0)
        if side == 0:
            # The center lamp interrupts the otherwise continuous divider.
            frame.translation = light
            for sign in (-1, 1):
                box(sign * 0.329, 0, 5.531, 0.57, 0.028, 0.302, 0, 0.01)
                for face in (-1, 1):
                    box(
                        sign * 0.287, face * 0.023, 5.456, 0.103, 0.018, 0.057, 3, 0.005
                    )
                    for dx in (-0.021, 0.021):
                        box(
                            sign * 0.287 + dx,
                            face * 0.033,
                            5.456,
                            0.022,
                            0.002,
                            0.026,
                            4,
                            0.0006,
                        )
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
assert all(f.calc_area() > 1e-10 for f in bm.faces)
data = bpy.data.meshes.new(prefix + "TaskSeating")
bm.to_mesh(data)
bm.free()
assert not data.validate()
for mat in (ivory, gray, fabric, brushed, metal.materials[0]):
    data.materials.append(mat)
chairs.data = data
chairs.name = data.name
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
