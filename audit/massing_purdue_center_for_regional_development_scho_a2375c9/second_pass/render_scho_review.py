"""Post-save Cycles GPU (OPTIX) review renderer for Rank 219 Schowe House / PCRD (10 ext + 12 int + 2 floorplan cutaways = 24 views)."""
from __future__ import annotations

import math
import os
import sys
import time
import bpy
from mathutils import Vector

REPO = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
ASSET_ID = "massing_purdue_center_for_regional_development_scho_a2375c9"
BLEND_PATH = os.path.join(REPO, "modular", "buildings", f"{ASSET_ID}.blend")
OUT_BASE = os.path.join(REPO, "audit", ASSET_ID, "second_pass")

THETA = math.radians(20.04)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uvw(u: float, v: float, z: float) -> tuple[float, float, float]:
    return (u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z)


def parse_args() -> tuple[str, set[str] | None]:
    rev = "r01"
    only = None
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1 :]
        for i, a in enumerate(args):
            if a == "--rev" and i + 1 < len(args):
                rev = args[i + 1]
            elif a == "--only" and i + 1 < len(args):
                only = {x.strip() for x in args[i + 1].split(",") if x.strip()}
    return rev, only


def setup_gpu_cycles(scene: bpy.types.Scene) -> None:
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA", "HIP"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            if any(d.type != "CPU" for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type != "CPU"
                scene.cycles.device = "GPU"
                print(f"Cycles GPU enabled: {backend}")
                break
        except Exception:
            continue
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 3
    scene.cycles.transparent_max_bounces = 8
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"


def setup_daylight_world(scene: bpy.types.Scene, sun_elev_deg: float = 34.0, sun_rot_deg: float = 148.0, strength: float = 0.36) -> None:
    world = bpy.data.worlds.new("SCHO_Render_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "SINGLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_rot_deg)
    sky.air_density = 1.15
    if hasattr(sky, "aerosol_density"):
        sky.aerosol_density = 1.15
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_temp_campus_surround(scene: bpy.types.Scene) -> bpy.types.Object:
    """Temporary wide campus green ground plane ONLY for exterior renders (never saved into .blend!)."""
    mesh = bpy.data.meshes.new("TEMP_Campus_Surround")
    s = 280.0
    z = -0.008
    mesh.from_pydata([(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)], [], [(0, 1, 2, 3)])
    mat = bpy.data.materials.new("TEMP_Campus_Grass")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.075, 0.145, 0.045, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.95
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.05
    mesh.materials.append(mat)
    obj = bpy.data.objects.new("TEMP_Campus_Surround", mesh)
    scene.collection.objects.link(obj)
    return obj


def aim_camera(cam: bpy.types.Object, loc_uvw: tuple[float, float, float], tgt_uvw: tuple[float, float, float], lens: float = 28.0) -> None:
    p_loc = Vector(uvw(*loc_uvw))
    p_tgt = Vector(uvw(*tgt_uvw))
    cam.location = p_loc
    cam.data.lens = lens
    cam.data.clip_start = 0.08
    cam.data.clip_end = 500.0
    cam.rotation_euler = (p_tgt - p_loc).to_track_quat("-Z", "Y").to_euler()


def main() -> None:
    rev, only = parse_args()
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    setup_gpu_cycles(scene)
    setup_daylight_world(scene)
    surround = add_temp_campus_surround(scene)

    cam_data = bpy.data.cameras.new("ReviewCam")
    cam = bpy.data.objects.new("ReviewCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    out_dir = os.path.join(OUT_BASE, rev)
    os.makedirs(out_dir, exist_ok=True)

    # Views defined cleanly in rotated architectural (u, v, z) space!
    # (name, loc_uvw, tgt_uvw, lens, mode, sun_rot, exposure, res, samples)
    views = [
        # --- 10 EXTERIOR VIEWS ---
        # --- 10 EXTERIOR VIEWS (rich balanced exposure -0.52, uncropped spruce in 01_ext!) ---
        ("01_ext_hero_ne_drive", (18.8, 25.2, 4.6), (1.8, 2.0, 4.3), 26.0, "ext", 215.0, -0.45, (1440, 900), 64),
        ("02_ext_hero_se_cherry", (19.5, -23.0, 4.4), (3.2, -4.5, 4.3), 27.0, "ext", 142.0, -0.58, (1440, 900), 64),
        ("03_ext_south_cherry", (3.2, -30.5, 4.0), (3.0, -6.5, 4.8), 27.0, "ext", 145.0, -0.58, (1440, 900), 56),
        ("04_ext_east_northwestern", (31.5, -2.5, 4.2), (8.5, -2.5, 4.8), 27.0, "ext", 118.0, -0.58, (1440, 900), 56),
        ("05_ext_north_west_wing", (-5.0, 24.5, 4.0), (-3.5, 4.0, 4.0), 28.0, "ext", 235.0, -0.45, (1440, 900), 56),
        ("06_ext_sw_oblique", (-17.5, -21.5, 4.4), (-2.0, -2.0, 4.2), 27.0, "ext", 155.0, -0.58, (1440, 900), 56),
        ("07_ext_aerial_se", (22.0, -22.0, 21.0), (1.0, -1.0, 3.5), 32.0, "ext", 142.0, -0.55, (1440, 900), 56),
        ("08_ext_aerial_nw", (-20.0, 23.0, 21.0), (1.0, -1.0, 3.5), 32.0, "ext", 220.0, -0.48, (1440, 900), 56),
        ("09_ext_closeup_entry_portal", (-0.5, 11.2, 2.3), (5.3, 5.5, 2.2), 34.0, "ext", 225.0, -0.42, (1280, 800), 56),
        ("10_ext_closeup_monument_sign", (16.4, 8.10, 1.35), (12.15, 8.10, 0.95), 42.0, "ext", 110.0, -0.48, (1280, 800), 56),

        # --- 12 INTERIOR VIEWS (wide 17-22mm architectural lenses, warm interior exposure +0.18) ---
        ("11_int_f1_foyer_reception", (6.2, 6.4, 1.65), (8.6, 3.4, 1.40), 22.0, "int", 145.0, 0.18, (1280, 800), 64),
        ("12_int_f1_stair_entry", (9.2, 6.3, 1.65), (6.0, 2.4, 1.50), 22.0, "int", 145.0, 0.18, (1280, 800), 64),
        ("13_int_f1_boardroom_hearth", (5.8, -3.4, 1.65), (1.4, -9.6, 1.35), 22.0, "int", 145.0, 0.18, (1280, 800), 72),
        ("14_int_f1_boardroom_screen", (4.8, -9.2, 1.65), (2.2, -3.0, 1.55), 22.0, "int", 145.0, 0.18, (1280, 800), 72),
        ("15_int_f1_directors_suite", (8.65, -6.75, 1.65), (9.55, -2.1, 1.42), 21.0, "int", 125.0, 0.18, (1280, 800), 64),
        ("16_int_f1_kitchenette_lounge", (4.9, 1.9, 1.65), (1.8, -1.8, 1.52), 20.0, "int", 145.0, 0.18, (1280, 800), 64),
        ("17_int_f1_west_research_lab", (-0.4, 7.6, 1.70), (-6.8, 3.4, 1.35), 20.0, "int", 155.0, 0.18, (1280, 800), 64),
        ("18_int_f1_restroom_ada", (-6.72, 2.58, 1.62), (-8.45, 0.45, 1.35), 16.5, "int", 145.0, 0.18, (1280, 800), 64),
        ("19_int_f2_heritage_gallery", (9.2, 6.4, 4.75), (7.6, 0.8, 4.65), 22.0, "int", 145.0, 0.18, (1280, 800), 64),
        ("20_int_f2_south_fellow_suite", (5.2, -2.6, 4.75), (3.1, -9.2, 4.55), 22.0, "int", 145.0, 0.18, (1280, 800), 64),
        ("21_int_f2_east_fellow_suite", (6.35, -2.55, 4.75), (9.6, -4.2, 4.55), 20.0, "int", 125.0, 0.18, (1280, 800), 64),
        ("22_int_f2_west_collab_room", (-0.5, 5.9, 4.75), (-5.2, 2.5, 4.55), 20.0, "int", 145.0, 0.18, (1280, 800), 64),

        # --- 2 ARCHITECTURAL FLOORPLAN CUTAWAY VIEWS ---
        ("23_cutaway_f1_plan", (1.2, -1.0, 31.0), (1.2, -1.0, 1.0), 30.0, "cut_f1", 145.0, -0.15, (1440, 1080), 48),
        ("24_cutaway_f2_plan", (1.2, -1.0, 31.0), (1.2, -1.0, 4.2), 30.0, "cut_f2", 145.0, -0.15, (1440, 1080), 48),
    ]

    ext_shell = bpy.data.objects.get("SCHO_Exterior_Shell")
    ext_trim = bpy.data.objects.get("SCHO_Exterior_Trim")
    ext_glass = bpy.data.objects.get("SCHO_Exterior_Glass")
    int_f1 = bpy.data.objects.get("SCHO_Interior_F1")
    int_f2 = bpy.data.objects.get("SCHO_Interior_F2")
    foliage = bpy.data.objects.get("SCHO_Site_Foliage")

    t_start = time.time()
    for name, loc, tgt, lens, mode, sun_rot, exp, (rw, rh), spp in views:
        if only and name not in only:
            continue
        t0 = time.time()
        # Reset visibilities
        for o in (ext_shell, ext_trim, ext_glass, int_f1, int_f2, foliage, surround):
            if o:
                o.hide_render = False
        if mode == "cut_f1":
            # Hide roof/upper exterior + F2 + foliage, and hide ceiling faces temporarily via camera clip_start!
            for o in (ext_shell, ext_trim, ext_glass, int_f2, foliage):
                if o:
                    o.hide_render = True
            cam.data.clip_start = 20.85  # Slices right below F1 ceiling (24.0 - 20.85 = z=3.15 m)!
        elif mode == "cut_f2":
            for o in (ext_shell, ext_trim, ext_glass, foliage):
                if o:
                    o.hide_render = True
            cam.data.clip_start = 18.28  # Slices right below F2 ceiling (24.0 - 18.28 = z=5.72 m)!
        else:
            cam.data.clip_start = 0.08
            if mode == "int":
                surround.hide_render = False  # Natural green lawn visible outside every window!

        # Update sun azimuth & exposure
        sky = next(n for n in scene.world.node_tree.nodes if n.type == "TEX_SKY")
        sky.sun_rotation = math.radians(sun_rot)
        scene.view_settings.exposure = exp
        scene.render.resolution_x = rw
        scene.render.resolution_y = rh
        scene.cycles.samples = spp
        aim_camera(cam, loc, tgt, lens)
        if mode == "cut_f1":
            cam.data.clip_start = 28.05  # Slices cleanly at z=2.95 m (below ALL F1 & South Bay ceilings!)
        elif mode == "cut_f2":
            cam.data.clip_start = 25.72  # Slices cleanly at z=5.28 m (below ALL 2F ceilings & doorway lintels -> open doors clearly visible!)

        out_png = os.path.join(out_dir, f"{name}.png")
        scene.render.filepath = out_png
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {name}.png in {time.time() - t0:.1f}s")

    print(f"All requested views rendered in {time.time() - t_start:.1f}s -> {out_dir}")


if __name__ == "__main__":
    main()
