import sys
import bpy, math
from mathutils import Vector
from pathlib import Path

asset, out = sys.argv[sys.argv.index("--") + 1 :]
D = Path(out).resolve()
D.mkdir(parents=True, exist_ok=True)


def l2w(u, v, z):
    return Vector(
        (
            -1100.333722 + u * 0.98443730 + v * 0.17573616,
            674.566003 - u * 0.17573616 + v * 0.98443730,
            z,
        )
    )


for mode in ["spec005", "spec010", "rough1", "bump0"]:
    bpy.ops.wm.open_mainfile(filepath=asset)
    sc = bpy.context.scene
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
    bg.inputs["Strength"].default_value = 0.005 if mode == "weak_sky" else 0.14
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
    if mode in ("spec005", "spec010", "rough1", "bump0"):
        nt = bpy.data.materials["TC_Roof_Shingle"].node_tree
        p = nt.nodes["Principled BSDF"]
        if mode == "spec005":
            p.inputs["Specular IOR Level"].default_value = 0.05
        if mode == "spec010":
            p.inputs["Specular IOR Level"].default_value = 0.10
        if mode == "rough1":
            p.inputs["Roughness"].default_value = 1.0
            nt.links.remove(p.inputs["Roughness"].links[0])
        if mode == "bump0":
            nt.nodes["Bump"].inputs["Strength"].default_value = 0
    if mode == "no_lights":
        for o in bpy.data.objects:
            if o.type == "LIGHT":
                o.hide_render = True
    if mode in ("diffuse", "emission"):
        nt = bpy.data.materials["TC_Roof_Shingle"].node_tree
        p = nt.nodes["Principled BSDF"]
        output = nt.nodes["Material Output"]
        color = p.inputs["Base Color"].links[0].from_socket
        node = nt.nodes.new(
            "ShaderNodeBsdfDiffuse" if mode == "diffuse" else "ShaderNodeEmission"
        )
        nt.links.new(color, node.inputs["Color"])
        nt.links.new(node.outputs[0], output.inputs["Surface"])
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = str(D / (mode + ".png"))
    bpy.ops.render.render(write_still=True)
    print("FINISHED", mode, flush=True)
