"""Blender --python electrical_engineering_feeds.py -- SOURCE.blend OUTPUT.blend."""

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
    == "221a4315b179f82abe7cd500e284714f9b6a49d4ad21fd5b6301ac2531b0b9af"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
# MSKTD 2025 views 02 and 06. All routing and dimensions are estimates.
bench = bpy.data.objects["BHEE_Int_1F_LabFurn_int_bench"]
metal = bpy.data.objects["BHEE_Int_1F_LabFurn_dark_metal"].data.materials[0]
bm = bmesh.new()
up = Vector((0, 0, 1))
scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()


def cylinder(center, radius, height, material):
    verts = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        segments=12,
        radius1=radius,
        radius2=radius,
        depth=height,
        matrix=Matrix.Translation(center),
    )["verts"]
    for v in verts:
        for f in v.link_faces:
            f.material_index = material


def lead(points):
    rings = []
    for i, point in enumerate(points):
        tangent = points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]
        rot = tangent.to_track_quat("Z", "Y").to_matrix().to_4x4()
        rings.append(
            bmesh.ops.create_circle(
                bm, segments=8, radius=0.009, matrix=Matrix.Translation(point) @ rot
            )["verts"]
        )
    for a, b in zip(rings, rings[1:]):
        for k in range(8):
            bm.faces.new((a[k - 1], a[k], b[k], b[k - 1]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])


shelves = [
    p
    for p in bench.data.polygons
    if p.normal.z > 0.99 and abs(p.center.z - 4.93) < 0.001 and p.center.y > 5
]
assert len(shelves) == 3
for shelf in shelves:
    u = (
        bench.data.vertices[shelf.vertices[1]].co
        - bench.data.vertices[shelf.vertices[0]].co
    ).normalized()
    v = up.cross(u)
    # Mount to the underside of the ceiling beside the linear lighting.
    base = shelf.center + u * 0.08 + v * 0.42
    hit, top, _, _, obj, _ = scene.ray_cast(deps, base + up * 0.5, up)
    assert hit and "Ceil" in obj.name and "LED" not in obj.name, obj.name
    for i in (-1, 0, 1):
        socket = top + u * (0.15 * i)
        cylinder(socket - up * 0.035, 0.063, 0.07, 1)
        cylinder(socket - up * 0.11, 0.033, 0.08, 0)
        foot = shelf.center + u * (0.28 * i) + v * 0.14
        cylinder(foot + up * 0.036, 0.03, 0.072, 0)
        start = socket - up * 0.15
        end = foot + up * 0.072
        lead(
            [
                start.lerp(end, t) + (u * (0.05 * i) + v * 0.135) * (4 * t * (1 - t))
                for t in (j / 16 for j in range(17))
            ]
        )

bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
assert all(e.is_manifold for e in bm.edges)
mesh = bpy.data.meshes.new("BHEE_Int_LabPowerDrops")
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()
mesh.materials.append(metal)
mesh.materials.append(bench.data.materials[0])
bench.users_collection[0].objects.link(bpy.data.objects.new(mesh.name, mesh))

# Keep the shared classroom carpet intact. Limit the finer grey weave to
# the photographed blue teaming lounge.
lounge = bpy.data.objects["BHEE_Int_1F_GoldLounge_int_carpet"]
carpet = lounge.data.materials[0].copy()
lounge.data.materials[0] = carpet
carpet.name = "BHEE_Int_TeamingHeather"
nodes = carpet.node_tree.nodes
links = carpet.node_tree.links
noise = nodes["Noise Texture"]
ramp = nodes.new("ShaderNodeValToRGB")
for stop, value, color in zip(
    ramp.color_ramp.elements,
    (0.32, 0.68),
    ((0.088, 0.085, 0.093, 1), (0.37, 0.36, 0.38, 1)),
):
    stop.position = value
    stop.color = color
links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
links.new(ramp.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
carpet.diffuse_color = (0.22, 0.21, 0.23, 1)
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
