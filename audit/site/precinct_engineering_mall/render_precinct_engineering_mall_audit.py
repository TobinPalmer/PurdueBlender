"""
render_precinct_engineering_mall_audit.py
-----------------------------------------
Cycles OPTIX audit renderer for Wave 2 Tier 1 Hero Precinct:
`modular/site/precincts/precinct_engineering_mall.blend`.

Strictly preview-only context scene (NEVER modifies `precinct_engineering_mall.blend`):
  - Links `Precinct_Engineering_Mall` unmodified from `precinct_engineering_mall.blend`
  - Links real nearby Purdue buildings from `modular/manifest.json`
  - Links adjacent Wave 1 roads (`roads_central_ns`, `roads_stadium_northwestern`)
    and south neighbor `precinct_centennial_walc` (if present) to verify zero-gap seams
  - Appends preview-only Engineering Fountain sculpture from `campus_site.blend`
    shifted to surveyed anchor (-7.8042, 137.9294)
  - Renders 8 calibrated midday Cycles OPTIX shots (top-down ortho, ECN Cam05 oblique,
    3 eye-level promenades, and 3 close-ups).
"""

import sys
import json
import math
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
PRECINCT_BLEND = ROOT / "modular" / "site" / "precincts" / "precinct_engineering_mall.blend"
CENTENNIAL_BLEND = ROOT / "modular" / "site" / "precincts" / "precinct_centennial_walc.blend"
ROADS_CNS = ROOT / "modular" / "site" / "roads" / "roads_central_ns.blend"
ROADS_SNW = ROOT / "modular" / "site" / "roads" / "roads_stadium_northwestern.blend"
SITE_BLEND = ROOT / "modular" / "site" / "campus_site.blend"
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


def configure_cycles_optix(scene, samples: int = 64):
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
        print("CYCLES_DEVICE CPU")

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
    """Dark earth subgrade at Z=-0.28m so sunken -0.22m bioswales and outer horizon never show void."""
    mesh = bpy.data.meshes.new("Preview_Subgrade_Mesh")
    mesh.from_pydata(
        [(-500.0, -350.0, -0.28), (600.0, -350.0, -0.28), (600.0, 750.0, -0.28), (-500.0, 750.0, -0.28)],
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
    msee_objs = []
    linked_count = 0

    for rec in manifest.get("assets", []):
        f_rel = rec.get("file", "")
        if not f_rel.startswith("buildings/"):
            continue
        col_name = rec.get("collection")
        aid = rec.get("id", "")
        # Determine approximate XY center (supports BOTH detailed & massing manifest records!)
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

        # Keep every real building near Engineering Mall & surrounding frames
        if not (-200.0 <= cx <= 320.0 and -20.0 <= cy <= 430.0):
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
                if "msee" in aid.lower() or "materials_science" in aid.lower():
                    msee_objs.append(inst)
            else:
                ctx_col.children.link(c)
                if "msee" in aid.lower() or "materials_science" in aid.lower():
                    msee_objs.extend(list(c.all_objects))
            linked_count += 1
        except Exception as exc:
            print(f"WARN_BLDG {aid}: {exc}")

    print(f"PREVIEW_BUILDINGS_LINKED count={linked_count} msee_handles={len(msee_objs)}")
    return msee_objs


def append_fountain_sculpture(scene):
    if not SITE_BLEND.exists():
        return
    with bpy.data.libraries.load(str(SITE_BLEND), link=False) as (src, dst):
        names = [
            n for n in src.objects
            if n.lower().startswith(("engfountain_", "engineering_fountain_", "fountain_plaza_"))
            and n != "Engineering_Fountain_Grand_Plaza_Arena"
        ]
        dst.objects = names
    fcol = bpy.data.collections.new("Preview_Engineering_Fountain_Sculpture")
    scene.collection.children.link(fcol)
    shift = Vector((-7.8042, 137.9294, 0.0)) - Vector((0.0, 195.0, 0.0))
    added = 0
    for obj in dst.objects:
        if obj is None or obj.type != "MESH":
            continue
        cp = obj.copy()
        cp.data = obj.data.copy()
        cp.name = "Preview_" + obj.name
        fcol.objects.link(cp)
        cp.parent = None
        cp.matrix_world = obj.matrix_world.copy()
        cp.matrix_world.translation += shift
        added += 1
    print(f"PREVIEW_FOUNTAIN_SCULPTURE_OBJS count={added}")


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
    em_col = link_collection(PRECINCT_BLEND, "Precinct_Engineering_Mall", scene, True)
    if em_col is None:
        raise RuntimeError(f"Failed to link Precinct_Engineering_Mall from {PRECINCT_BLEND}")

    # 2. Link neighboring verified modules for realistic seam inspection
    link_collection(ROADS_CNS, "Roads_Central_NS", scene, True)
    link_collection(ROADS_SNW, "Roads_Stadium_Northwestern", scene, True)
    link_collection(CENTENNIAL_BLEND, "Precinct_Centennial_WALC", scene, True)

    # 3. Link real Purdue campus buildings + Engineering Fountain sculpture (preview-only)
    msee_objs = link_nearby_buildings(scene)
    append_fountain_sculpture(scene)

    # Load built rain-garden center so closeup 07 frames a pristine sunken rain garden dead-center!
    rg_cx, rg_cy = 22.0, 174.0
    summary_path = OUT_DIR / "build_summary.json"
    if summary_path.exists():
        sdata = json.loads(summary_path.read_text(encoding="utf-8"))
        rgs = sdata.get("rain_gardens", [])
        if rgs:
            rg_cx, rg_cy = float(rgs[0]["center_xy"][0]), float(rgs[0]["center_xy"][1])
            print(f"AUDIT_CAM07_TARGET {rgs[0]['name']} ({rg_cx:.1f}, {rg_cy:.1f})")

    # 4. Define 8 Audit Cameras (all verified outside every building footprint!)
    shots = [
        # (filename, res_x, res_y, loc, target, lens, ortho_scale, hide_msee)
        (
            "01_topdown_precinct_ortho.png",
            1600, 1100,
            (60.0, 235.0, 520.0), (60.0, 235.0, 0.0),
            35.0, 460.0, False,
        ),
        (
            "02_ecn_cam05_fountain_oblique.png",
            1600, 1000,
            (55.0, 185.0, 13.5), (-11.9, 112.0, -2.5),
            24.0, None, True,
        ),
        (
            "03_eye_central_spine_north.png",
            1600, 900,
            (-7.8, 106.5, 1.85), (-7.8, 175.0, 3.2),
            28.0, None, False,
        ),
        (
            "04_eye_south_mall_walc_seam.png",
            1600, 900,
            (-7.8, 178.0, 2.00), (-7.8, 92.0, 2.8),
            28.0, None, False,
        ),
        (
            "05_eye_msee_ee_east_promenade.png",
            1600, 900,
            (68.0, 174.0, 2.20), (112.0, 128.0, 4.2),
            26.0, None, False,
        ),
        (
            "06_closeup_fountain_brick_seatwall.png",
            1600, 900,
            (6.8, 123.0, 1.75), (-7.8, 137.9, 1.4),
            34.0, None, False,
        ),
        (
            "07_closeup_rain_garden_seatwall_foliage.png",
            1600, 900,
            (rg_cx - 7.5, rg_cy - 8.5, 2.15), (rg_cx, rg_cy, 0.25),
            32.0, None, False,
        ),
        (
            "08_closeup_north_parterre_allee.png",
            1600, 900,
            (22.0, 190.0, 2.10), (-26.0, 258.0, 4.0),
            26.0, None, False,
        ),
    ]

    only_prefixes = None
    if "--only" in sys.argv:
        idx = sys.argv.index("--only")
        if idx + 1 < len(sys.argv):
            only_prefixes = tuple(p.strip() for p in sys.argv[idx + 1].split(",") if p.strip())

    for fname, rx, ry, loc, target, lens, oscale, hide_msee in shots:
        if only_prefixes and not fname.startswith(only_prefixes):
            continue
        for o in msee_objs:
            o.hide_render = hide_msee
        cam = make_camera(scene, "Cam_" + fname, loc, target, lens=lens, ortho_scale=oscale)
        scene.camera = cam
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        out_path = OUT_DIR / fname
        scene.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {fname}")

    print("ALL_8_AUDIT_RENDERS_COMPLETE")


if __name__ == "__main__":
    main()
