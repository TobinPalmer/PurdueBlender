import bpy, math, hashlib
from pathlib import Path
import sys
from mathutils import Vector

D = Path(__file__).resolve().parent


def l2w(u, v, z):
    return Vector(
        (
            -1100.333722 + u * 0.98443730 + v * 0.17573616,
            674.566003 - u * 0.17573616 + v * 0.98443730,
            z,
        )
    )


base, candidate = (Path(arg).resolve() for arg in sys.argv[sys.argv.index("--") + 1 :])
for name, path in (("base_asset", base), ("candidate_roof", candidate)):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    sc = bpy.context.scene
    if name == "candidate_roof":
        assert (
            abs(
                bpy.data.materials["TC_Roof_Shingle"]
                .node_tree.nodes["Mix"]
                .inputs[0]
                .default_value
                - 0.03
            )
            < 1e-5
        )
        assert "Asset_massing_house_301841328_39f169f" in bpy.data.collections
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 16
    sc.cycles.use_denoising = True
    sc.render.resolution_x = 800
    sc.render.resolution_y = 500
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"
    sc.view_settings.exposure = -0.15
    world = bpy.data.worlds.new("TempAuditSky")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(36)
    sky.sun_rotation = math.radians(142)
    bg.inputs["Strength"].default_value = 0.14
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=240, location=l2w(18, 12, -0.015))
    ground = bpy.context.object
    mat = bpy.data.materials.new("TempGround")
    mat.diffuse_color = (0.16, 0.24, 0.10, 1)
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
        0.16,
        0.24,
        0.10,
        1,
    )
    ground.data.materials.append(mat)
    cd = bpy.data.cameras.new("TempCamera")
    cam = bpy.data.objects.new("TempCamera", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.location = l2w(-20, 36, 9)
    cam.rotation_euler = (
        (l2w(14, 14, 6) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    cd.lens = 32
    cd.clip_start = 0.08
    cd.clip_end = 500
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = str(D / (name + "_nw.png"))
    bpy.ops.render.render(write_still=True)
    print(name, hashlib.sha256(path.read_bytes()).hexdigest())
