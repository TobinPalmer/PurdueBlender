"""Strictly post-save Cycles review renderer (26 views: 10 ext + 13 int + 3 floor cutaways) for Phi Kappa Tau."""
import os
import sys
import time
import bpy
from mathutils import Vector

REPO = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
ASSET_ID = "massing_phi_kappa_tau_139b9d7"
BLEND_PATH = os.path.join(REPO, "modular", "buildings", f"{ASSET_ID}.blend")
OUT_BASE = os.path.join(REPO, "audit", ASSET_ID, "second_pass")

VIEWS = [
    # 10 Exterior views
    ("ext_01_west_hero", (560.5, 93.45, 5.2), (588.0, 93.45, 5.4), 28, "ext"),
    ("ext_02_sw_chauncey", (567.0, 72.0, 5.2), (590.5, 91.5, 5.2), 28, "ext"),
    ("ext_03_nw_chauncey", (567.0, 115.0, 5.2), (590.5, 95.5, 5.2), 28, "ext"),
    ("ext_04_portico_closeup", (575.5, 93.45, 5.0), (586.5, 93.45, 6.2), 34, "ext"),
    ("ext_05_south_gable", (592.5, 60.0, 4.8), (592.5, 79.0, 5.2), 30, "ext"),
    ("ext_06_north_gable", (594.0, 126.5, 4.8), (594.0, 108.0, 5.2), 30, "ext"),
    ("ext_07_east_clapboard", (624.0, 95.0, 5.4), (600.5, 95.0, 5.6), 30, "ext"),
    ("ext_08_se_alley_lot", (616.0, 73.0, 4.6), (598.5, 89.5, 4.8), 28, "ext"),
    ("ext_09_aerial_sw", (558.5, 64.5, 27.5), (593.5, 93.5, 4.5), 30, "ext"),
    ("ext_10_aerial_ne", (625.0, 123.0, 27.0), (593.5, 93.5, 4.5), 30, "ext"),
    # 13 Interior views (reframed baths & laundry to clearly show toilets, showers, folding counter!)
    ("int_01_foyer_crest", (588.9, 93.45, 2.75), (594.1, 92.50, 2.75), 22, "int"),
    ("int_02_foyer_stairs", (589.1, 92.20, 2.70), (594.4, 95.80, 3.15), 22, "int"),
    ("int_03_parlor_fireplace", (589.3, 84.30, 2.65), (593.9, 86.55, 2.65), 22, "int"),
    ("int_04_parlor_piano", (589.4, 85.40, 2.65), (592.75, 89.60, 2.45), 24, "int"),
    ("int_05_dining_hall", (589.0, 97.60, 2.80), (592.0, 103.50, 2.40), 22, "int"),
    ("int_06_kitchen", (599.5, 98.20, 2.80), (595.5, 103.20, 2.45), 22, "int"),
    ("int_07_billiards_rec", (595.2, 85.65, 2.80), (597.4, 89.60, 2.40), 21, "int"),
    ("int_08_f1_ada_bath", (596.52, 93.10, 2.72), (598.75, 93.10, 2.15), 16, "int"),
    ("int_09_f2_study_lib", (589.0, 96.20, 5.85), (592.4, 91.60, 5.55), 22, "int"),
    ("int_10_f2_communal_bath", (596.55, 93.55, 5.82), (598.40, 91.35, 5.15), 16, "int"),
    ("int_11_f3_laundry", (595.95, 92.05, 8.85), (598.45, 92.65, 8.20), 16, "int"),
    ("int_12_f3_chapter_room", (593.5, 96.40, 8.70), (592.4, 90.50, 8.40), 20, "int"),
    ("int_13_f2_brother_suite", (588.9, 89.20, 5.80), (592.6, 84.80, 5.20), 21, "int"),
    # 3 Clean Orthographic Floor Cutaways (1F, 2F, 3F!)
    ("plan_01_level1", (594.3, 93.45, 28.0), (594.3, 93.45, 1.8), 35, "plan1"),
    ("plan_02_level2", (594.3, 93.45, 28.0), (594.3, 93.45, 4.8), 35, "plan2"),
    ("plan_03_level3", (594.3, 93.45, 28.0), (594.3, 93.45, 7.8), 35, "plan3"),
]


def parse_args():
    rev, batch = "r02", "all"
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
        for i, a in enumerate(args):
            if a == "--rev" and i + 1 < len(args):
                rev = args[i + 1]
            elif a == "--batch" and i + 1 < len(args):
                batch = args[i + 1]
    return rev, batch


def setup_world_and_sun(scene):
    w = bpy.data.worlds.new("PKT_Review_World")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'SINGLE_SCATTERING'
    sky.sun_disc = True
    sky.sun_elevation = 0.56
    sky.sun_rotation = 2.15
    sky.air_density = 1.0
    bg.inputs["Strength"].default_value = 0.42
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return sky


def add_temp_surround_ground(scene):
    """Temporary wide campus green ground plane for review renders ONLY (never saved into .blend!)."""
    bpy.ops.mesh.primitive_plane_add(size=240.0, location=(594.0, 93.5, -0.075))
    plane = bpy.context.active_object
    plane.name = "_TempReviewSurroundGround"
    mat = bpy.data.materials.new("_TempSurroundTurf")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.045, 0.105, 0.028, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.94
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.05
    plane.data.materials.append(mat)
    return plane


def apply_cutaway(mode):
    roof = bpy.data.objects.get("PKT_Exterior_Roof")
    f2 = bpy.data.objects.get("PKT_Int_F2_All")
    f3 = bpy.data.objects.get("PKT_Int_F3_All")
    for o in (roof, f2, f3):
        if o:
            o.hide_render = False
    if mode.startswith("plan"):
        if roof:
            roof.hide_render = True
        if mode == "plan1":
            if f2: f2.hide_render = True
            if f3: f3.hide_render = True
        elif mode == "plan2":
            if f3: f3.hide_render = True


def main():
    rev, batch = parse_args()
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    used_gpu = False
    for backend in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == backend]
            if devs:
                for d in prefs.devices:
                    d.use = (d.type == backend)
                scene.cycles.device = 'GPU'
                used_gpu = True
                print(f"Using Cycles GPU backend: {backend} ({len(devs)} dev)", flush=True)
                break
        except Exception:
            pass
    if not used_gpu:
        scene.cycles.device = 'CPU'
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transparent_max_bounces = 4
    scene.view_settings.view_transform = 'AgX'
    sky = setup_world_and_sun(scene)
    add_temp_surround_ground(scene)
    int_lights = [o for o in bpy.data.objects if o.type == 'LIGHT']

    cam_data = bpy.data.cameras.new("ReviewCam")
    cam_obj = bpy.data.objects.new("ReviewCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    out_dir = os.path.join(OUT_BASE, rev)
    os.makedirs(out_dir, exist_ok=True)

    if batch == "ext":
        todo = [v for v in VIEWS if v[4] == "ext"]
    elif batch == "int1":
        todo = [v for v in VIEWS if v[4] == "int"][:6]
    elif batch == "int2":
        todo = [v for v in VIEWS if v[4] == "int"][6:] + [v for v in VIEWS if v[4].startswith("plan")]
    else:
        todo = VIEWS

    for (name, pos, tgt, lens, mode) in todo:
        t0 = time.time()
        apply_cutaway(mode)
        if name in ("ext_06_north_gable", "ext_07_east_clapboard", "ext_08_se_alley_lot", "ext_10_aerial_ne"):
            sky.sun_rotation = 5.35
        else:
            sky.sun_rotation = 2.15
        cam_obj.location = Vector(pos)
        direction = Vector(tgt) - Vector(pos)
        cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        for l_obj in int_lights:
            l_obj.hide_render = (mode == "ext")
        scene.view_settings.exposure = -0.35 if mode == "ext" else 0.18
        if mode.startswith("plan"):
            cam_data.type = 'ORTHO'
            cam_data.ortho_scale = 34.0
            z_cut = {"plan1": 4.02, "plan2": 7.02, "plan3": 9.45}[mode]
            cam_data.clip_start = pos[2] - z_cut
            cam_data.clip_end = 50.0
            scene.render.resolution_x = 900
            scene.render.resolution_y = 1200
            scene.cycles.samples = 32
        else:
            cam_data.type = 'PERSP'
            cam_data.lens = lens
            cam_data.clip_start = 0.10
            cam_data.clip_end = 300.0
            scene.render.resolution_x = 1120
            scene.render.resolution_y = 700
            scene.cycles.samples = 32 if mode == "ext" else 40
        out_png = os.path.join(out_dir, f"{name}.png")
        scene.render.filepath = out_png
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {name}.png in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
