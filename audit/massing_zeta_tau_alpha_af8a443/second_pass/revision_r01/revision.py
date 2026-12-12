import bpy, math, os, json
from mathutils import Vector, Matrix
from pathlib import Path
import hashlib
import sys

baseline, output, renders = (
    Path(arg).resolve() for arg in sys.argv[sys.argv.index("--") + 1 :]
)
if baseline == output:
    raise ValueError("Use a separate asset output path.")
with baseline.open("rb") as stream:
    if (
        hashlib.file_digest(stream, "sha256").hexdigest()
        != "1e9b54a032ac508e3e473e1757b6edce6ee8724b581c884d54e984572ed8a7af"
    ):
        raise ValueError("The baseline must be the frozen first-pass library.")
renders.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(baseline))
scene = bpy.context.scene
asset = bpy.data.collections["Asset_massing_zeta_tau_alpha_af8a443"]
ext = bpy.data.collections["ZTA_Exterior"]
trim = bpy.data.materials["ZTA | painted warm white trim"]
glass = bpy.data.materials["ZTA | reflective blue-gray glazing"]
dark = bpy.data.materials["ZTA | dark bronze metal"]


def box(name, loc, dims, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for c in list(o.users_collection):
        c.objects.unlink(o)
    ext.objects.link(o)
    o.data.materials.append(mat)
    return o


def render(tag):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.render.resolution_x = 900
    scene.render.resolution_y = 650
    scene.render.resolution_percentage = 100
    scene.world.color = (0.32, 0.32, 0.32)
    ld = bpy.data.lights.new("temporary review sun", "SUN")
    ld.energy = 2.2
    light = bpy.data.objects.new("temporary review sun", ld)
    scene.collection.objects.link(light)
    light.rotation_euler = (math.radians(28), math.radians(-25), math.radians(-28))
    cd = bpy.data.cameras.new("temporary review camera")
    cam = bpy.data.objects.new("temporary review camera", cd)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cd.type = "ORTHO"
    views = {
        "front": ((-0.74, 65, 8), (-0.74, 0, 5), 40),
        "detail": ((-0.74, 55, 7), (-0.74, 16, 6), 14),
        "front_left": ((-40, 48, 22), (-0.7, 0, 4), 49),
        "front_right": ((40, 48, 22), (-0.7, 0, 4), 49),
        "rear": ((-0.74, -65, 12), (-0.74, 0, 5), 43),
        "left": ((-62, 0, 14), (0, 0, 5), 46),
        "right": ((62, 0, 14), (0, 0, 5), 46),
        "roof": ((0, 0, 65), (0, 0, 0), 48),
    }
    for name, (pos, target, scale) in views.items():
        cam.location = pos
        cam.rotation_euler = (
            (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
        )
        cd.ortho_scale = scale
        scene.render.filepath = str(renders / f"{tag}_{name}.png")
        bpy.ops.render.render(write_still=True)
    scene.camera = None
    bpy.data.objects.remove(cam, do_unlink=True)
    bpy.data.objects.remove(light, do_unlink=True)


render("before")
for name in ["ZTA_Chapter_Name_Plaque", "ZTA_Pediment_Letters"]:
    obj = bpy.data.objects.get(name)
    if obj:
        bpy.data.objects.remove(obj, do_unlink=True)
center = -0.7390954
# Three independently applied letters, oriented to read left-to-right from +Y.
for i, (glyph, x) in enumerate(zip("ZTA", (center + 1.12, center, center - 1.12))):
    curve = bpy.data.curves.new("SecondPass_Pediment_" + glyph, "FONT")
    curve.body = glyph
    curve.size = 1.10
    curve.extrude = 0.014
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.materials.append(dark)
    ob = bpy.data.objects.new("SecondPass_Pediment_Letter_" + glyph, curve)
    ext.objects.link(ob)
    ob.location = (x, 19.29, 9.19)
    ob.rotation_euler = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))).to_euler()
# The three upper openings fall in the spaces between the four existing columns.
# Front wall has a slight slope in plan; keep each assembly just outside the wall.
for i, x in enumerate((center - 2.965, center, center + 2.965)):
    y = 15.352561 - (x + 3.421647) * (0.092335 / 16.69659)
    z = 5.28
    p = f"SecondPass_Front_Upper_{i + 1:02d}"
    box(p + "_Surround", (x, y + 0.10, z), (1.55, 0.13, 1.94), trim)
    box(p + "_Glass", (x, y + 0.19, z), (1.27, 0.055, 1.65), glass)
    box(p + "_Sill", (x, y + 0.22, z - 0.95), (1.62, 0.27, 0.10), trim)
    box(p + "_Sash_Meeting_Rail", (x, y + 0.235, z), (1.27, 0.05, 0.075), trim)
    for dz in (-0.56, -0.28, 0.28, 0.56):
        box(
            p + "_Sash_Rail_" + str(dz),
            (x, y + 0.235, z + dz),
            (1.27, 0.05, 0.035),
            trim,
        )
    for dx in (-0.32, 0.32):
        box(
            p + "_Sash_Stile_" + str(dx),
            (x + dx, y + 0.235, z),
            (0.035, 0.05, 1.65),
            trim,
        )
    for sign in (-1, 1):
        box(
            p + "_Shutter_" + str(sign),
            (x + sign * 0.94, y + 0.11, z),
            (0.29, 0.12, 1.75),
            trim,
        )
scene["second_pass_revision"] = (
    "r01: applied pediment letters and three front upper window assemblies; schematic interiors retained"
)
bpy.ops.wm.save_as_mainfile(filepath=str(output))
render("after")
