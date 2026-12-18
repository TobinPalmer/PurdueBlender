"""BHEE green study room. MSKTD 2025 image 13 guides carpet and teaching board."""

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
    == "2e64dd8cd0003aeb4f93430201795f4a477b5900747d3343b441ea3332522c28"
)
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
prefix = "BHEE_Int_G_Lounge_"
floor = bpy.data.objects[prefix + "int_carpet"]
board = bpy.data.objects[prefix + "int_blackboard"]
panel = board.data.polygons[5]
origin = panel.center.copy()
normal = panel.normal.copy()
up = Vector((0, 0, 1))
across = up.cross(normal)
assert abs(panel.area - 3.8 * 1.35) < 0.0001 and normal.y > 0.77
# Keep the rest of the building on its existing carpet. The tile size and
# color range are estimates, with a mixture of solid and split modules.
mat = bpy.data.materials.new("BHEE_GreenRoom_Heather")
mat.use_nodes = True
mat.diffuse_color = (0.20, 0.215, 0.17, 1)
floor.data.materials[0] = mat
tree = mat.node_tree
shader = tree.nodes.get("Principled BSDF")
shader.inputs["Roughness"].default_value = 0.91


def node(kind, x, y):
    result = tree.nodes.new("ShaderNode" + kind)
    result.location = (x, y)
    return result


def connect(out, target):
    if isinstance(out, bpy.types.NodeSocket):
        tree.links.new(out, target)
    else:
        target.default_value = out


def scalar(op, a, b, x, y):
    n = node("Math", x, y)
    n.operation = op
    connect(a, n.inputs[0])
    connect(b, n.inputs[1])
    return n.outputs[0]


coord = node("TexCoord", -2600, 0).outputs["Object"]
axes = []
for i, axis in enumerate((across, normal)):
    dot = node("VectorMath", -2370, 300 - i * 340)
    dot.operation = "DOT_PRODUCT"
    connect(coord, dot.inputs[0])
    connect(axis / 0.52, dot.inputs[1])
    axes.append(dot.outputs["Value"])
uv = node("CombineXYZ", -2150, 300)
for i, a in enumerate(axes):
    connect(a, uv.inputs[i])
cell = node("VectorMath", -1950, 360)
cell.operation = "FLOOR"
connect(uv.outputs[0], cell.inputs[0])
random = node("TexWhiteNoise", -1750, 360)
connect(cell.outputs[0], random.inputs["Vector"])
channels = node("SeparateXYZ", -1540, 390)
connect(random.outputs["Color"], channels.inputs[0])
x, y = [scalar("FRACT", a, 0, -1780, -40 - i * 200) for i, a in enumerate(axes)]
flip = scalar("GREATER_THAN", channels.outputs[1], 0.5, -1350, 200)
delta = scalar("SUBTRACT", x, flip, -1150, 0)
fold = scalar("ABSOLUTE", delta, 0, -950, 0)
triangle = scalar("GREATER_THAN", y, fold, -750, 0)
split = scalar("GREATER_THAN", channels.outputs[2], 0.26, -1130, 380)
mask = scalar("MULTIPLY", triangle, split, -550, 150)
shade = scalar("MULTIPLY", channels.outputs[0], 0.56, -870, 440)
pattern = scalar("MULTIPLY_ADD", mask, 0.37, -320, 240)
connect(shade, pattern.node.inputs[2])
grain = node("TexNoise", -1200, -440)
connect(coord, grain.inputs["Vector"])
grain.inputs["Scale"].default_value = 104
grain.inputs["Detail"].default_value = 3
fuzz = scalar("SUBTRACT", grain.outputs[0], 0.5, -960, -440)
variation = scalar("MULTIPLY_ADD", fuzz, 1.05, -120, 140)
connect(pattern, variation.node.inputs[2])
ramp = node("ValToRGB", 100, 160)
connect(variation, ramp.inputs[0])
ramp.color_ramp.elements[0].color = (0.072, 0.078, 0.067, 1)
ramp.color_ramp.elements[1].color = (0.345, 0.36, 0.30, 1)
bump = node("Bump", 100, -280)
bump.inputs["Strength"].default_value = 0.20
bump.inputs["Distance"].default_value = 0.001
connect(grain.outputs[0], bump.inputs["Height"])
shader.location = (440, 100)
tree.nodes.get("Material Output").location = (800, 100)
connect(ramp.outputs[0], shader.inputs["Base Color"])
connect(bump.outputs[0], shader.inputs["Normal"])

# Two writing fields, narrow metal perimeter and a lipped marker tray.
bm = bmesh.new()


def rail(x, z, depth, w, h, d, slot=0):
    for vert in bmesh.ops.create_cube(bm, size=1)["verts"]:
        a, b, c = vert.co
        vert.co = (
            origin + across * (x + a * w) + normal * (depth + b * d) + up * (z + c * h)
        )
        for f in vert.link_faces:
            f.material_index = slot


for side in (-1, 1):
    rail(side * 1.891, 0, -0.018, 0.024, 1.35, 0.055)
    rail(0, side * 0.666, -0.018, 3.76, 0.021, 0.055)
rail(0, 0, 0.001, 0.012, 1.312, 0.008)
rail(0, -0.654, 0.049, 3.73, 0.012, 0.1)
rail(0, -0.643, 0.094, 3.73, 0.019, 0.009)
rail(-1.49, -0.632, 0.041, 0.145, 0.032, 0.056, 1)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.0018, segments=2, affect="EDGES")
bm.normal_update()
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
mesh = bpy.data.meshes.new("BHEE_GreenRoom_BoardTrim")
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()
for name in ("silver", "dark_metal"):
    mesh.materials.append(bpy.data.objects[prefix + name].data.materials[0])
board.users_collection[0].objects.link(bpy.data.objects.new(mesh.name, mesh))
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
