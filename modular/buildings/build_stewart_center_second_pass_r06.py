"""Add Fowler ceiling diffusers to exact r05. Blender -b r05.blend -P script -- output.blend"""

import bpy, hashlib, math, sys
from pathlib import Path

source = Path(bpy.data.filepath)
assert (
    hashlib.sha256(source.read_bytes()).hexdigest()
    == "2279e9d3809fde25a1e8af4d95c8ee3516d65f57cff1d0a0bc7d6134b8996699"
)
out = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
assert out != source.resolve()
coll = bpy.data.collections["Asset_stewart_center"]
root = coll.objects["AssetRoot_stewart_center"]
assert root.matrix_world.is_identity
# Photo shows large grey concentric supply diffusers among smaller lights. Positions,
# diameter and profile estimated: only a portion of the ceiling is photographed.
mat = bpy.data.materials.new("STW6 Fowler diffuser grey metal")
mat.diffuse_color = (0.25, 0.26, 0.27, 1)
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.25, 0.26, 0.27, 1)
bsdf.inputs["Metallic"].default_value = 0.45
bsdf.inputs["Roughness"].default_value = 0.43
profile = [
    (0, 8.505),
    (0.12, 8.505),
    (0.19, 8.535),
    (0.27, 8.55),
    (0.34, 8.51),
    (0.41, 8.505),
    (0.47, 8.55),
    (0.53, 8.58),
]
verts, faces = [], []
n = 40
for x, y in [
    (-47.6, -43.8),
    (-47.6, -37.2),
    (-54.9, -43.8),
    (-54.9, -37.2),
    (-61.0, -43.8),
    (-61.0, -37.2),
]:
    start = len(verts)
    for radius, z in profile:
        for i in range(n):
            a = 2 * math.pi * i / n
            verts.append((x + radius * math.cos(a), y + radius * math.sin(a), z))
    for j in range(len(profile) - 1):
        for i in range(n):
            a = start + j * n + i
            b = start + j * n + (i + 1) % n
            faces.append((a, b, b + n, a + n))
mesh = bpy.data.meshes.new("Fowler diffuser concentric profiles")
mesh.from_pydata(verts, [], faces)
mesh.update()
mesh.materials.append(mat)
for face in mesh.polygons:
    face.use_smooth = True
ob = bpy.data.objects.new("STW6_Fowler_ceiling_diffusers", mesh)
coll.objects.link(ob)
ob.parent = root
root["second_pass_revision"] = "r06"
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
