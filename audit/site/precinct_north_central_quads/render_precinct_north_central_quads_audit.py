"""
render_precinct_north_central_quads_audit.py
--------------------------------------------
Cycles OPTIX (`transparent_max_bounces = 24`) contextual audit renderer for Wave 3 Precinct #5:
`modular/site/precincts/precinct_north_central_quads.blend`.

Preview-only context scene (NEVER modifies `precinct_north_central_quads.blend`):
  - Links `Precinct_North_Central_Quads` unmodified
  - Links all real nearby Purdue detailed & massing buildings from `modular/manifest.json`
  - Links Wave 1 roads & parking (`roads_central_ns`, `roads_stadium_northwestern`,
    `roads_west_south`, `roads_parking_service`) + east neighbor `precinct_engineering_mall.blend`
    to verify exact `X = -160.0` seam continuity!
  - Renders 8 calibrated midday Cycles OPTIX shots (top-down ortho, 4 eye-level views, 3 close-ups).
"""

import sys
import json
import math
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
PRECINCT_BLEND = ROOT / "modular" / "site" / "precincts" / "precinct_north_central_quads.blend"
ENG_MALL_BLEND = ROOT / "modular" / "site" / "precincts" / "precinct_engineering_mall.blend"
ROADS_CNS = ROOT / "modular" / "site" / "roads" / "roads_central_ns.blend"
ROADS_SNW = ROOT / "modular" / "site" / "roads" / "roads_stadium_northwestern.blend"
ROADS_RWS = ROOT / "modular" / "site" / "roads" / "roads_west_south.blend"
ROADS_RPS = ROOT / "modular" / "site" / "roads" / "roads_parking_service.blend"
MANIFEST_PATH = ROOT / "modular" / "manifest.json"
OUT_DIR = Path(__file__).resolve().parent


def link_collection(path: Path, col_name: str, scene, add_to_scene: bool = True):
    if not path.exists():
        return None
    with bpy.data.libraries.load(str(path), link=True) as (src, dst):
        if col_name not in src.collections:
            return None
        dst.collections = [col_name]
    col = dst.collections[0]
    if col and add_to_scene:
        scene.collection.children.link(col)
    return col


def configure_cycles_optix(scene, samples: int = 56):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA", "NONE"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            gpu_used = False
            for d in prefs.devices:
                if backend != "NONE" and d.type in ("OPTIX", "CUDA"):
                    d.use = True
                    gpu_used = True
                else:
                    d.use = (backend == "NONE")
            if gpu_used:
                scene.cycles.device = "GPU"
                print(f"CYCLES_DEVICE backend={backend} (GPU)")
                break
        except Exception:
            continue
    else:
        scene.cycles.device = "CPU"

    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 24

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Base Contrast"
    scene.view_settings.exposure = 0.08
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False


def build_sky_world(scene):
    world = bpy.data.worlds.new("Purdue_Midday_Sky")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_size = math.radians(0.6)
    sky.sun_intensity = 1.0
    sky.sun_elevation = math.radians(42.0)
    sky.sun_rotation = math.radians(215.0)
    if hasattr(sky, "air_density"):
        sky.air_density = 1.0
    if hasattr(sky, "aerosol_density"):
        sky.aerosol_density = 0.85
    if hasattr(sky, "ozone_density"):
        sky.ozone_density = 1.2
    bg.inputs["Strength"].default_value = 0.16
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_subgrade_plane(scene):
    mesh = bpy.data.meshes.new("Preview_Subgrade_Mesh")
    mesh.from_pydata(
        [(-1100.0, -250.0, -0.28), (350.0, -250.0, -0.28), (350.0, 750.0, -0.28), (-1100.0, 750.0, -0.28)],
        [],
        [(0, 1, 2, 3)],
    )
    mat = bpy.data.materials.new("Preview_Subgrade_Mat")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.09, 0.14, 0.055, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.92
    mesh.materials.append(mat)
    obj = bpy.data.objects.new("Preview_Subgrade", mesh)
    scene.collection.objects.link(obj)


def link_nearby_buildings(scene):
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    ctx_col = bpy.data.collections.new("Preview_Context_Buildings")
    scene.collection.children.link(ctx_col)
    linked_count = 0

    for rec in manifest.get("assets", []):
        f_rel = rec.get("file", "")
        if not f_rel.startswith("buildings/"):
            continue
        col_name = rec.get("collection")
        aid = rec.get("id", "")
        origin = rec.get("placement_origin_xy_m")
        if origin:
            cx, cy = float(origin[0]), float(origin[1])
        else:
            bw = rec.get("bounds_world_m")
            if bw and len(bw) >= 2 and isinstance(bw[0], list):
                cx = 0.5 * (float(bw[0][0]) + float(bw[0][1]))
                cy = 0.5 * (float(bw[1][0]) + float(bw[1][1]))
            else:
                continue

        if not (-820.0 <= cx <= -60.0 and -20.0 <= cy <= 460.0):
            continue

        bpath = ROOT / "modular" / f_rel
        if not bpath.exists():
            continue
        try:
            with bpy.data.libraries.load(str(bpath), link=True) as (src, dst):
                if col_name not in src.collections:
                    continue
                dst.collections = [col_name]
            c = dst.collections[0]
            if c is None:
                continue
            if rec.get("kind") == "detailed":
                inst = bpy.data.objects.new(f"Preview_Bldg_{aid}", None)
                inst.instance_type = "COLLECTION"
                inst.instance_collection = c
                inst.location = (cx, cy, 0.0)
                ctx_col.objects.link(inst)
            else:
                ctx_col.children.link(c)
            linked_count += 1
        except Exception as exc:
            print(f"WARN_BLDG {aid}: {exc}")

    print(f"PREVIEW_BUILDINGS_LINKED count={linked_count}")


def make_camera(scene, name: str, loc, target, lens: float = 30.0, ortho_scale: float = None):
    cam_data = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam)
    cam.location = Vector(loc)
    direction = Vector(target) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_data.clip_start = 0.1
    cam_data.clip_end = 2500.0
    if ortho_scale is not None:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = ortho_scale
    else:
        cam_data.type = "PERSP"
        cam_data.lens = lens
    return cam


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    configure_cycles_optix(scene, samples=56)
    build_sky_world(scene)
    add_subgrade_plane(scene)

    # 1. Link our target precinct UNMODIFIED
    ncq_col = link_collection(PRECINCT_BLEND, "Precinct_North_Central_Quads", scene, True)
    if ncq_col is None:
        raise RuntimeError(f"Failed to link Precinct_North_Central_Quads from {PRECINCT_BLEND}")

    # 2. Link neighboring Wave 1 roads/parking + Engineering Mall east seam (X=-160)
    link_collection(ROADS_CNS, "Roads_Central_NS", scene, True)
    link_collection(ROADS_SNW, "Roads_Stadium_Northwestern", scene, True)
    link_collection(ROADS_RWS, "Roads_West_South", scene, True)
    link_collection(ROADS_RPS, "Roads_Parking_Service", scene, True)
    link_collection(ENG_MALL_BLEND, "Precinct_Engineering_Mall", scene, True)

    # 3. Link all real nearby Purdue campus buildings
    link_nearby_buildings(scene)

    # Auto-target rain garden closeup 07 at the first built sunken rain garden!
    rg_cx, rg_cy = -575.0, 234.0
    summary_path = OUT_DIR / "build_summary.json"
    if summary_path.exists():
        sdata = json.loads(summary_path.read_text(encoding="utf-8"))
        rgs = sdata.get("rain_gardens", [])
        if rgs:
            rg_cx, rg_cy = float(rgs[0]["center_xy"][0]), float(rgs[0]["center_xy"][1])
            print(f"AUDIT_CAM07_TARGET {rgs[0]['name']} ({rg_cx:.1f}, {rg_cy:.1f})")

    shots = [
        (
            "01_topdown_precinct_ortho.png",
            1600, 1000,
            (-425.0, 235.0, 620.0), (-425.0, 235.0, 0.0),
            35.0, 580.0,
        ),
        (
            "02_eye_heine_pharmacy_university_plaza.png",
            1600, 900,
            (-262.0, 214.0, 2.20), (-195.0, 258.0, 5.5),
            26.0, None,
        ),
        (
            "03_eye_wiley_dining_forecourt.png",
            1600, 900,
            (-632.0, 161.0, 2.15), (-560.0, 161.0, 3.2),
            26.0, None,
        ),
        (
            "04_eye_wiley_tarkington_quad.png",
            1600, 900,
            (-542.0, 218.0, 2.20), (-604.0, 276.0, 5.0),
            26.0, None,
        ),
        (
            "05_eye_stadium_russell_cultural_corridor.png",
            1600, 900,
            (-536.0, 186.0, 2.20), (-492.0, 128.0, 4.5),
            26.0, None,
        ),
        (
            "06_closeup_wiley_seatwall_bikeracks_lamp.png",
            1600, 900,
            (-614.0, 149.5, 1.80), (-594.0, 162.5, 1.5),
            32.0, None,
        ),
        (
            "07_closeup_rain_garden_seatwall_foliage.png",
            1600, 900,
            (rg_cx - 7.5, rg_cy - 8.5, 2.15), (rg_cx, rg_cy, 0.25),
            32.0, None,
        ),
        (
            "08_closeup_heine_brick_apron_mulch_grate.png",
            1600, 900,
            (-224.0, 198.0, 1.90), (-202.0, 224.0, 2.5),
            32.0, None,
        ),
    ]

    only_prefixes = None
    if "--only" in sys.argv:
        idx = sys.argv.index("--only")
        if idx + 1 < len(sys.argv):
            only_prefixes = tuple(p.strip() for p in sys.argv[idx + 1].split(",") if p.strip())

    for fname, rx, ry, loc, target, lens, oscale in shots:
        if only_prefixes and not fname.startswith(only_prefixes):
            continue
        cam = make_camera(scene, "Cam_" + fname, loc, target, lens=lens, ortho_scale=oscale)
        scene.camera = cam
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        scene.render.filepath = str(OUT_DIR / fname)
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {fname}")

    print("ALL_8_AUDIT_RENDERS_COMPLETE")


if __name__ == "__main__":
    main()
