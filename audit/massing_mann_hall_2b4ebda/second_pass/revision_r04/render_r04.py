"""Fresh-open r03 comparisons. Temporary render objects are never saved."""

import bpy, math, sys, json, hashlib, importlib.util
from pathlib import Path
from mathutils import Vector

here = Path(__file__).resolve().parent
import bmesh


def setup_cycles_render(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 10
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.0
    scene.render.resolution_x = 850
    scene.render.resolution_y = 525
    scene.render.image_settings.file_format = "PNG"

    # Bright clear Indiana sun + sky (Nishita MULTIPLE_SCATTERING!)
    w = bpy.data.worlds.new("Mann_Render_World")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(142.0)  # sunlit SE/E/S hero sun!
    sky.air_density = 1.0
    if hasattr(sky, "aerosol_density"):
        sky.aerosol_density = 0.8
    bg.inputs["Strength"].default_value = 0.14
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = w

    # Subtle neutral campus ground plane for exterior reflections & shadow grounding
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=140.0)
    me = bpy.data.meshes.new("_RenderGround")
    bm.to_mesh(me)
    bm.free()
    gm = bpy.data.materials.new("_RenderGroundMat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
        0.28,
        0.30,
        0.25,
        1.0,
    )
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    go = bpy.data.objects.new("_RenderGround", me)
    go.location = (-763.0, -488.0, -0.015)
    scene.collection.objects.link(go)
    return sky


scene = bpy.context.scene
sky = setup_cycles_render(scene)
scene.cycles.samples = 10
cam = bpy.data.cameras.new("ComparisonCam")
obj = bpy.data.objects.new("ComparisonCam", cam)
scene.collection.objects.link(obj)
scene.camera = obj
shots = [
    ("ext_01_ne_hero_p01", (-714, -432, 9), (-761, -480, 6.2), 34, 125, -0.35, None),
    ("ext_02_west_nw_p02", (-814, -468, 6.5), (-769, -486, 7.2), 30, 225, -0.35, None),
    (
        "ext_07_east_courtyards",
        (-718, -494, 7.5),
        (-752, -488, 5.8),
        30,
        135,
        -0.30,
        None,
    ),
    ("ext_09_video_east", (-710, -475, 2.0), (-754, -487, 5.0), 35, 135, -0.30, None),
    ("ext_08_nadir_roof_ortho", (-763, -488, 85), (-763, -488, 0), 35, 145, -0.30, 112),
    (
        "int_00_f2_elevator_landing",
        (-760.83, -476.78, 6.12),
        (-759.82, -473.25, 5.82),
        17,
        142,
        0.35,
        None,
    ),
    (
        "int_02_nw_stair_p06",
        (-771.2, -469.5, 1.8),
        (-776.6, -466.5, 3.3),
        22,
        210,
        1.05,
        None,
    ),
    (
        "int_03_f2_bridge_p07",
        (-770.2, -480.8, 6.2),
        (-767.6, -468.5, 6.6),
        20,
        180,
        1.05,
        None,
    ),
    (
        "int_04_elev_cherry_pod_p08",
        (-762.2, -469.2, 1.72),
        (-765.8, -476.8, 1.9),
        22,
        140,
        1.25,
        None,
    ),
]
shots = [
    shot
    for shot in shots
    if shot[0]
    in (
        "ext_01_ne_hero_p01",
        "ext_02_west_nw_p02",
        "int_03_f2_bridge_p07",
        "int_04_elev_cherry_pod_p08",
    )
]
out = here / "renders"
out.mkdir(exist_ok=True)
metadata = []
for name, loc, target, lens, sun, exposure, ortho in shots:
    obj.location = loc
    obj.rotation_euler = (
        (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    )
    cam.type = "ORTHO" if ortho else "PERSP"
    cam.lens = lens
    if ortho:
        cam.ortho_scale = ortho
    cam.clip_start = 0.08
    cam.clip_end = 500
    sky.sun_rotation = math.radians(sun)
    scene.view_settings.exposure = exposure
    scene.render.resolution_y = 850 if ortho else 525
    scene.render.filepath = str(out / (name + ".png"))
    bpy.ops.render.render(write_still=True)
    metadata.append(
        dict(
            name=name,
            location=loc,
            target=target,
            lens_mm=lens,
            sun_degrees=sun,
            exposure=exposure,
            ortho_scale=ortho,
        )
    )
(here / "render_metadata.json").write_text(
    json.dumps(
        dict(
            asset_sha256=hashlib.sha256(
                Path(bpy.data.filepath).read_bytes()
            ).hexdigest(),
            samples=10,
            shots=metadata,
        ),
        indent=2,
    )
)
