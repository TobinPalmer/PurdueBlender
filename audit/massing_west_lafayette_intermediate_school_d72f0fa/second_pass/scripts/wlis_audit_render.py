"""Strict fresh-open 7-gate technical audit (0/0 SAT + bi-directional glazing BVH) and sharded 24-view Cycles renderer for Rank 229: WLIS."""
import argparse, hashlib, json, math, sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from wlis_config import ASSET_ID, SCENE_NAME, COLL_NAME, BLEND_PATH, BASE_DIR, uvz


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _check_glazing_occlusion(coll):
    """Bi-directional BVH raycast verifying exterior clear/Kalwall glazing panes are unobstructed."""
    glz_ob = next((o for o in coll.objects if o.name == "WLIS_Exterior_Glazing"), None)
    if glz_ob is None:
        return 0, 0, ["Missing WLIS_Exterior_Glazing"]
    # Build combined BVH of all non-glazing, non-site structural/interior meshes
    bm_occ = bmesh.new()
    deps = bpy.context.evaluated_depsgraph_get()
    for o in coll.objects:
        if o.type != "MESH" or o.name in ("WLIS_Exterior_Glazing", "WLIS_Site_Grounds"):
            continue
        eo = o.evaluated_get(deps)
        me = eo.to_mesh()
        me.transform(o.matrix_world)
        bm_occ.from_mesh(me)
        eo.to_mesh_clear()
    bvh = BVHTree.FromBMesh(bm_occ)
    bm_occ.free()

    blocked = 0
    total = 0
    details = []
    me_g = glz_ob.data
    mw = glz_ob.matrix_world
    nmat = mw.to_3x3().inverted().transposed()
    for poly in me_g.polygons:
        c = mw @ poly.center
        n = (nmat @ poly.normal).normalized()
        if abs(n.z) > 0.7:
            continue  # Skip horizontal roof skylight caps
        total += 1
        # Check outward (0.12 m -> 1.8 m) & inward (0.12 m -> 0.55 m)
        hit_out = bvh.ray_cast(c + n * 0.14, n, 1.8)
        hit_in = bvh.ray_cast(c - n * 0.14, -n, 0.50)
        if hit_out[0] is not None or hit_in[0] is not None:
            blocked += 1
            if len(details) < 12:
                details.append({"center": [round(x, 2) for x in c], "out": hit_out[0] is not None, "in": hit_in[0] is not None})
    return blocked, total, details


def _check_sat_overlaps(coll):
    """Exact 3D BVH overlap audit across major structural/furniture mesh pairs."""
    deps = bpy.context.evaluated_depsgraph_get()
    trees = {}
    for o in coll.objects:
        if o.type != "MESH" or o.name in ("WLIS_Exterior_Glazing",):
            continue
        eo = o.evaluated_get(deps)
        me = eo.to_mesh()
        me.transform(o.matrix_world)
        bm = bmesh.new()
        bm.from_mesh(me)
        eo.to_mesh_clear()
        trees[o.name] = BVHTree.FromBMesh(bm, epsilon=0.0)
        bm.free()

    names = sorted(trees.keys())
    inter_hits = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            pairs = trees[a].overlap(trees[b])
            if pairs:
                inter_hits.append({"a": a, "b": b, "pairs": len(pairs)})
    return inter_hits


def run_audit(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    sc = bpy.context.scene
    coll = bpy.data.collections.get(COLL_NAME)
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")

    meshes = [o for o in coll.objects if o.type == "MESH"] if coll else []
    lights = [o for o in coll.objects if o.type == "LIGHT"] if coll else []
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy]
    unpacked = [im.name for im in bpy.data.images if im.packed_file is None]
    unparented = [o.name for o in coll.objects if o != root and o.parent != root] if coll else []
    strays = [o.name for o in bpy.data.objects if coll is None or o.name not in coll.objects]
    cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    libs = [l.filepath for l in bpy.data.libraries]

    # World bounds of building shell (excluding site grounds)
    xs, ys, zs = [], [], []
    nan_verts = 0
    for o in meshes:
        if o.name == "WLIS_Site_Grounds":
            continue
        mw = o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            if any(math.isnan(c) or math.isinf(c) for c in p):
                nan_verts += 1
            else:
                xs.append(p.x); ys.append(p.y); zs.append(p.z)

    blocked_glz, total_glz, glz_details = _check_glazing_occlusion(coll)
    inter_hits = _check_sat_overlaps(coll)

    checks = {
        "manifest_scene_coll_root": (sc.name == SCENE_NAME and coll is not None and root is not None and tuple(round(c, 4) for c in root.location) == (0.0, 0.0, 0.0)),
        "zero_leaks_and_strays": (len(cams) == 0 and len(libs) == 0 and len(strays) == 0 and len(unparented) == 0 and nan_verts == 0),
        "all_images_packed": (len(bpy.data.images) == 18 and len(unpacked) == 0),
        "all_lights_invisible": (len(lights) >= 6 and len(bad_lights) == 0),
        "zero_blocked_glazing": (blocked_glz == 0 and total_glz > 0),
        "zero_inter_mesh_overlaps": (len(inter_hits) == 0),
        "height_within_envelope": (len(zs) > 0 and max(zs) <= 12.25 and min(zs) >= -0.25),
    }
    report = {
        "asset_id": ASSET_ID,
        "blend_path": str(BLEND_PATH),
        "blend_bytes": BLEND_PATH.stat().st_size,
        "blend_sha256": _sha256(BLEND_PATH),
        "scene": sc.name,
        "collection": coll.name if coll else None,
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "packed_images": len(bpy.data.images),
        "unpacked_images": unpacked,
        "bad_lights": bad_lights,
        "blocked_glazing": blocked_glz,
        "total_glazing": total_glz,
        "glazing_details": glz_details,
        "inter_mesh_overlaps": inter_hits,
        "shell_bounds": {
            "x": [round(min(xs), 3), round(max(xs), 3)] if xs else [],
            "y": [round(min(ys), 3), round(max(ys), 3)] if ys else [],
            "z": [round(min(zs), 3), round(max(zs), 3)] if zs else [],
        },
        "checks": checks,
        "PASS_ALL": all(checks.values()),
    }
    out_json = out_dir / "fresh_open_check.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"AUDIT PASS_ALL={report['PASS_ALL']} | glz={blocked_glz}/{total_glz} | overlaps={len(inter_hits)} | imgs={len(bpy.data.images)} | sha={report['blend_sha256'][:12]}")
    if not report["PASS_ALL"]:
        print("FAILED CHECKS:", json.dumps({k: v for k, v in checks.items() if not v}, indent=2))
        if inter_hits:
            print("INTER HITS:", inter_hits)
        if glz_details:
            print("GLAZING DETAILS:", glz_details[:5])
    return report["PASS_ALL"]


def _enable_optix_gpu(sc):
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        cp.compute_device_type = "OPTIX"
        cp.get_devices()
        gpu_found = False
        for d in cp.devices:
            if d.type == "OPTIX":
                d.use = True
                gpu_found = True
            else:
                d.use = False
        if gpu_found:
            sc.cycles.device = "GPU"
            return True
    except Exception:
        pass
    sc.cycles.device = "CPU"
    return False


def _setup_render_env(sc, is_exterior=True):
    sc.render.engine = "CYCLES"
    _enable_optix_gpu(sc)
    sc.cycles.use_denoising = True
    sc.cycles.samples = 56 if is_exterior else 64
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 720
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    sc.view_settings.exposure = -0.15 if is_exterior else 0.30

    world = bpy.data.worlds.new("WLIS_RenderWorld")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    for st in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "HOSEK_WILKIE"):
        try:
            sky.sky_type = st
            break
        except Exception:
            pass
    if hasattr(sky, "sun_elevation"):
        sky.sun_elevation = math.radians(34.0)
    if hasattr(sky, "sun_rotation"):
        sky.sun_rotation = math.radians(142.0)
    if hasattr(sky, "air_density"):
        sky.air_density = 1.15
    bg.inputs["Strength"].default_value = 0.13 if is_exterior else 0.09
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def _views():
    """24 curated camera views: 10 exterior + 12 interior + 2 architectural cutaways."""
    return [
        # 10 Exterior Views
        ("01_ext_hero_main_entry.png",      (36.0, -54.0, 2.6),  (51.5, -20.5, 4.2), 34, True,  False),
        ("02_ext_canopy_detail.png",        (46.2, -37.2, 2.45), (51.0, -21.0, 4.7), 32, True,  False),
        ("03_ext_monument_and_admin.png",   (31.5, -42.5, 1.9),  (39.0, -24.0, 2.2), 34, True,  False),
        ("04_ext_se_commons_cafe.png",      (104.0, -45.0, 4.4), (68.0, -14.0, 4.2), 32, True,  False),
        ("05_ext_east_gym_orchestra.png",   (112.0, 74.0, 6.2),  (68.0, 46.0, 5.2),  32, True,  False),
        ("06_ext_playground_courtyard.png", (20.0, 68.0, 4.5),   (44.0, 36.0, 3.6),  30, True,  False),
        ("07_ext_north_bus_loop.png",       (-56.0, 58.0, 5.2),  (-18.0, 22.0, 2.8), 32, True,  False),
        ("08_ext_nw_sw_academic_wings.png", (-78.0, -64.0, 6.8), (-14.0, -16.0, 3.2),32, True,  False),
        ("09_ext_aerial_overview_sw.png",   (56.0, -124.0, 72.0),(14.0, 2.0, 2.5),   30, True,  False),
        ("10_ext_aerial_overview_ne.png",   (48.0, 128.0, 74.0), (14.0, 4.0, 2.5),   30, True,  False),
        # 12 Interior Views (1:1 Schmidt Associates / IDEA Award rooms!)
        ("11_int_clerestory_spine.png",     (5.5, -1.2, 1.75),   (40.0, 0.3, 4.2),   24, False, False),
        ("12_int_commons_entry_hall.png",   (52.5, -16.5, 1.85), (69.5, -4.5, 3.2),  24, False, False),
        ("13_int_main_office_reception.png",(34.2, -18.4, 1.65), (40.6, -7.8, 1.65), 24, False, False),
        ("14_int_media_center_hero.png",    (24.0, 24.2, 1.85),  (47.0, 22.8, 2.35), 24, False, False),
        ("15_int_media_center_reading.png", (44.5, 17.5, 1.75),  (24.0, 29.8, 1.85), 24, False, False),
        ("16_int_gymnasium_hero.png",       (76.8, 37.8, 2.45),  (58.0, 54.5, 2.65), 24, False, False),
        ("17_int_gymnasium_scoreboard.png", (57.8, 50.5, 2.55),  (78.6, 48.2, 3.20), 26, False, False),
        ("18_int_cafeteria_stage.png",      (77.2, -21.8, 2.05), (94.8, -7.2, 2.25), 24, False, False),
        ("19_int_orchestra_room.png",       (90.8, 41.2, 1.85),  (80.8, 49.5, 1.60), 24, False, False),
        ("20_int_grade5_classroom.png",     (10.0, -35.8, 1.65), (4.8, -42.5, 1.40), 24, False, False),
        ("21_int_stem_science_lab.png",     (10.0, -32.8, 1.65), (5.5, -25.2, 1.40), 24, False, False),
        ("22_int_student_restroom.png",     (24.9, -10.9, 1.50), (24.1, -5.6, 1.05), 20, False, False),
        # 2 Architectural Cutaways (hiding WLIS_Roof_And_Canopy cleanly!)
        ("23_cutaway_full_campus_plan.png", (10.0, -14.0, 198.0),(10.0, 2.0, 0.5),   30, True,  True),
        ("24_cutaway_commons_core_oblique.png",(32.0, -48.0, 56.0),(58.0, 18.0, 1.2),32, True,  True),
    ]


def render_shard(out_dir: Path, shard_idx: int, num_shards: int):
    out_dir.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    sc = bpy.context.scene
    cam_data = bpy.data.cameras.new("WLIS_AuditCam")
    cam_obj = bpy.data.objects.new("WLIS_AuditCam", cam_data)
    sc.collection.objects.link(cam_obj)
    sc.camera = cam_obj
    roof_ob = bpy.data.objects.get("WLIS_Roof_And_Canopy")

    views = _views()
    for idx, (fn, loc_uvz, tgt_uvz, lens, is_ext, hide_roof) in enumerate(views):
        if idx % num_shards != shard_idx:
            continue
        _setup_render_env(sc, is_exterior=is_ext)
        if roof_ob:
            roof_ob.hide_render = hide_roof
        loc = uvz(*loc_uvz)
        tgt = uvz(*tgt_uvz)
        cam_obj.location = loc
        cam_obj.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
        cam_data.lens = lens
        cam_data.clip_start = 0.08
        cam_data.clip_end = 800.0
        sc.render.filepath = str(out_dir / fn)
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED [{idx+1}/{len(views)}] {fn}", flush=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", default="r01")
    ap.add_argument("--mode", choices=["audit", "render"], required=True)
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--shards", type=int, default=1)
    args = ap.parse_args(argv)
    out_dir = BASE_DIR / args.round
    if args.mode == "audit":
        ok = run_audit(out_dir)
        sys.exit(0 if ok else 2)
    else:
        render_shard(out_dir, args.shard, args.shards)


if __name__ == "__main__":
    main()
