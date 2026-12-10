"""Strict fresh-open 8-gate technical audit (ALL-mesh BVH incl. glazing, manifest neighbor collision check & visible_transmission) + OPTIX GPU 24-view renderer w/ render-only campus context for Rank 229: WLIS r02."""
import argparse, hashlib, json, math, sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from wlis_config import ASSET_ID, SCENE_NAME, COLL_NAME, ROOT_DIR, BLEND_PATH, BASE_DIR, MeshBuilder, uvz


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _check_glazing_occlusion(coll):
    glz_ob = next((o for o in coll.objects if o.name == "WLIS_Exterior_Glazing"), None)
    if glz_ob is None:
        return 0, 0, ["Missing WLIS_Exterior_Glazing"]
    bm_occ = bmesh.new()
    deps = bpy.context.evaluated_depsgraph_get()
    for o in coll.objects:
        if o.type != "MESH" or o.name in ("WLIS_Exterior_Glazing", "WLIS_Site_Courtyard"):
            continue
        eo = o.evaluated_get(deps)
        me = eo.to_mesh()
        me.transform(o.matrix_world)
        bm_occ.from_mesh(me)
        eo.to_mesh_clear()
    bvh = BVHTree.FromBMesh(bm_occ)
    bm_occ.free()

    blocked, total, details = 0, 0, []
    me_g = glz_ob.data
    mw = glz_ob.matrix_world
    nmat = mw.to_3x3().inverted().transposed()
    for poly in me_g.polygons:
        c = mw @ poly.center
        n = (nmat @ poly.normal).normalized()
        if abs(n.z) > 0.7:
            continue
        total += 1
        hit_out = bvh.ray_cast(c + n * 0.14, n, 1.8)
        hit_in = bvh.ray_cast(c - n * 0.14, -n, 0.50)
        if hit_out[0] is not None or hit_in[0] is not None:
            blocked += 1
            if len(details) < 12:
                details.append({"center": [round(x, 2) for x in c], "out": hit_out[0] is not None, "in": hit_in[0] is not None})
    return blocked, total, details


def _check_sat_overlaps(coll):
    """Exact 3D BVH overlap audit across ALL meshes INCLUDING WLIS_Exterior_Glazing!"""
    deps = bpy.context.evaluated_depsgraph_get()
    trees = {}
    for o in coll.objects:
        if o.type != "MESH":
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


def _check_manifest_collisions(ax0, ax1, ay0, ay1):
    """Verify 0 collisions against ALL neighboring assets in modular/manifest.json."""
    mp = ROOT_DIR / "modular" / "manifest.json"
    if not mp.exists():
        return []
    m = json.loads(mp.read_text(encoding="utf-8"))
    hits = []
    for a in m.get("assets", []):
        if a.get("id") == ASSET_ID or a.get("kind") in ("site", "terrain", "ground") or a.get("id") == "campus_site":
            continue
        b = a.get("bounds_world_m") or a.get("bounds")
        if not b:
            continue
        if isinstance(b, dict) and "min" in b:
            bx0, bx1, by0, by1 = b["min"][0], b["max"][0], b["min"][1], b["max"][1]
        elif isinstance(b, list) and len(b) >= 2:
            bx0, bx1 = b[0][0], b[0][1]
            by0, by1 = b[1][0], b[1][1]
        else:
            continue
        if ax1 > bx0 and ax0 < bx1 and ay1 > by0 and ay0 < by1:
            hits.append(a["id"])
    return hits


def run_audit(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    sc = bpy.context.scene
    coll = bpy.data.collections.get(COLL_NAME)
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")

    meshes = [o for o in coll.objects if o.type == "MESH"] if coll else []
    lights = [o for o in coll.objects if o.type == "LIGHT"] if coll else []
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
    unpacked = [im.name for im in bpy.data.images if im.packed_file is None]
    unparented = [o.name for o in coll.objects if o != root and o.parent != root] if coll else []
    strays = [o.name for o in bpy.data.objects if coll is None or o.name not in coll.objects]
    cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    libs = [l.filepath for l in bpy.data.libraries]

    xs, ys, zs = [], [], []
    nan_verts = 0
    for o in meshes:
        mw = o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            if any(math.isnan(c) or math.isinf(c) for c in p):
                nan_verts += 1
            else:
                xs.append(p.x); ys.append(p.y); zs.append(p.z)

    ax0, ax1 = (min(xs), max(xs)) if xs else (0.0, 0.0)
    ay0, ay1 = (min(ys), max(ys)) if ys else (0.0, 0.0)
    az0, az1 = (min(zs), max(zs)) if zs else (0.0, 0.0)
    neighbor_hits = _check_manifest_collisions(ax0, ax1, ay0, ay1)
    blocked_glz, total_glz, glz_details = _check_glazing_occlusion(coll)
    inter_hits = _check_sat_overlaps(coll)

    checks = {
        "manifest_scene_coll_root": (sc.name == SCENE_NAME and coll is not None and root is not None and tuple(round(c, 4) for c in root.location) == (0.0, 0.0, 0.0)),
        "zero_leaks_and_strays": (len(cams) == 0 and len(libs) == 0 and len(strays) == 0 and len(unparented) == 0 and nan_verts == 0),
        "all_images_packed": (len(bpy.data.images) == 21 and len(unpacked) == 0),
        "all_lights_invisible": (len(lights) >= 6 and len(bad_lights) == 0),
        "zero_blocked_glazing": (blocked_glz == 0 and total_glz > 0),
        "zero_inter_mesh_overlaps": (len(inter_hits) == 0),
        "no_footprint_regression": (ax0 >= 25.5 and ax1 <= 197.0 and ay0 >= 1855.5 and ay1 <= 2021.5 and len(neighbor_hits) == 0),
        "height_within_envelope": (az1 <= 12.25 and az0 >= -0.25),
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
        "manifest_neighbor_collisions": neighbor_hits,
        "all_bounds_world_m": {
            "x": [round(ax0, 3), round(ax1, 3)],
            "y": [round(ay0, 3), round(ay1, 3)],
            "z": [round(az0, 3), round(az1, 3)],
        },
        "checks": checks,
        "PASS_ALL": all(checks.values()),
    }
    (out_dir / "fresh_open_check.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"AUDIT PASS_ALL={report['PASS_ALL']} | glz={blocked_glz}/{total_glz} | overlaps={len(inter_hits)} | nbr={len(neighbor_hits)} | imgs={len(bpy.data.images)} | bounds=({ax0:.1f}..{ax1:.1f}, {ay0:.1f}..{ay1:.1f}) | sha={report['blend_sha256'][:12]}")
    if not report["PASS_ALL"]:
        print("FAILED:", json.dumps({k: v for k, v in checks.items() if not v}, indent=2))
        if inter_hits:
            print("INTER HITS:", inter_hits)
        if glz_details:
            print("GLZ:", glz_details[:5])
        if neighbor_hits:
            print("NEIGHBOR HITS:", neighbor_hits[:8])
    return report["PASS_ALL"]


def _add_lush_tree(mb, cu, cv, scale=1.0, seed=0):
    """Lush organic multi-branch deciduous tree with 7 forked limbs & 360 dense tightly-clustered small foliage fronds (ZERO icosphere blobs or sparse flat cards)."""
    h_trunk = 2.4 * scale
    mb.cyl_uvz(cu, cv, 0.0, h_trunk, 0.20 * scale, "bark", segs=8, r_top=0.12 * scale, smooth=True)
    for i in range(7):
        ang = math.radians(i * (360.0 / 7.0) + (seed * 37) % 52)
        ca, sa = math.cos(ang), math.sin(ang)
        p0 = (cu + ca * 0.05, cv + sa * 0.05, h_trunk * 0.80)
        p1 = (cu + ca * 1.15 * scale, cv + sa * 1.15 * scale, (3.45 + (i % 3) * 0.28) * scale)
        mb.cyl_axis_uvz(p0, p1, 0.062 * scale, "bark", segs=6)
        for sgn in (-1.0, 1.0):
            a2 = ang + math.radians(sgn * 34.0)
            p2 = (p1[0] + math.cos(a2) * 0.72 * scale, p1[1] + math.sin(a2) * 0.72 * scale, p1[2] + (0.62 + 0.14 * sgn) * scale)
            mb.cyl_axis_uvz(p1, p2, 0.032 * scale, "bark", segs=5)
            for k in range(22):
                la = a2 + math.radians(k * 137.5 + seed * 17 + i * 29)
                cl, sl = math.cos(la), math.sin(la)
                t_a = 0.25 + (k % 6) * 0.15
                rad_o = (0.10 + (k % 5) * 0.12) * scale
                cx = p1[0] * (1.0 - t_a) + p2[0] * t_a + cl * rad_o
                cy = p1[1] * (1.0 - t_a) + p2[1] * t_a + sl * rad_o
                cz = p1[2] * (1.0 - t_a) + p2[2] * t_a + ((k % 7) - 3) * 0.10 * scale
                rl = (0.18 + (k % 3) * 0.04) * scale
                lm = "leaf_a" if (i + k) % 2 == 0 else "leaf_b"
                pa = (cx - cl * rl, cy - sl * rl, cz - 0.07 * scale)
                pb = (cx - sl * rl * 0.65, cy + cl * rl * 0.65, cz + 0.07 * scale)
                pc = (cx + cl * rl, cy + sl * rl, cz + 0.09 * scale)
                pd = (cx + sl * rl * 0.65, cy - cl * rl * 0.65, cz - 0.04 * scale)
                mb.quad_uvz(pa, pb, pc, pd, lm)
                mb.quad_uvz(pd, pc, pb, pa, lm)
    for k in range(56):
        a = math.radians(k * 137.5 + seed * 19)
        rad = (0.15 + (k % 7) * 0.19) * scale
        cx = cu + math.cos(a) * rad
        cy = cv + math.sin(a) * rad
        cz = (3.95 + (k % 8) * 0.18) * scale
        ca, sa = math.cos(a), math.sin(a)
        rl = (0.19 + (k % 2) * 0.04) * scale
        lm = "leaf_b" if k % 2 == 0 else "leaf_a"
        pa = (cx - ca * rl, cy - sa * rl, cz - 0.07 * scale)
        pb = (cx - sa * rl * 0.65, cy + ca * rl * 0.65, cz + 0.08 * scale)
        pc = (cx + ca * rl, cy + sa * rl, cz + 0.08 * scale)
        pd = (cx + sa * rl * 0.65, cy - ca * rl * 0.65, cz - 0.05 * scale)
        mb.quad_uvz(pa, pb, pc, pd, lm)
        mb.quad_uvz(pd, pc, pb, pa, lm)


def _make_render_grass():
    m = bpy.data.materials.new("WLIS_RenderOnly_Grass")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.94
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.4
    ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (0.090, 0.180, 0.044, 1.0)
    mix.inputs["B"].default_value = (0.052, 0.122, 0.026, 1.0)
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    nt.links.new(ns.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _add_render_only_context(sc):
    """Temporary render-only surrounding lawn, visitor parking, centered concrete flagpole island & trees (NEVER saved to .blend!)."""
    mat_map = {
        "grass": bpy.data.materials.get("WLIS_Grass") or _make_render_grass(),
        "asphalt": bpy.data.materials.get("WLIS_Asphalt"),
        "concrete": bpy.data.materials.get("WLIS_Concrete"),
        "mulch": bpy.data.materials.get("WLIS_Mulch"),
        "white_paint": bpy.data.materials.get("WLIS_White_Paint"),
        "alum_frame": bpy.data.materials.get("WLIS_Alum_Frame"),
        "dark_metal": bpy.data.materials.get("WLIS_Dark_Metal"),
        "book_gold": bpy.data.materials.get("WLIS_Book_Gold"),
        "tex_us_flag": bpy.data.materials.get("WLIS_Tex_USFlag"),
        "bark": bpy.data.materials.get("WLIS_Bark"),
        "leaf_a": bpy.data.materials.get("WLIS_Leaf_A"),
        "leaf_b": bpy.data.materials.get("WLIS_Leaf_B"),
    }
    mb = MeshBuilder("WLIS_RenderOnly_Context", mat_map)
    # Continuous surrounding campus lawn cleanly beneath permanent courtyard & building slabs
    mb.box_uvz(-105.0, 122.0, -100.0, 102.0, -0.24, -0.048, "grass")
    # Curved SW visitor drop-off lane & parking lot (1:1 schmidt_exterior_main_entry.jpg!)
    mb.box_uvz(12.0, 96.0, -58.0, -29.05, -0.042, -0.008, "asphalt")
    # Crisp white crosswalk leading directly from centered flagpole concrete pedestrian island to Main Entry!
    for idx in range(7):
        su = 47.2 + idx * 1.02
        mb.box_uvz(su, su + 0.50, -34.2, -29.4, -0.006, 0.004, "white_paint")
    # Centered Concrete Pedestrian Flagpole Island leading straight to the crosswalk (1:1 schmidt_exterior_main_entry.jpg!)
    mb.box_uvz(47.0, 53.6, -48.5, -34.4, -0.006, 0.14, "concrete")
    # Centered Tapered Aluminum Flagpole + Correctly Oriented US Flag (blue star canton on LEFT flagpole hoist!)
    mb.cyl_uvz(50.3, -38.8, 0.14, 9.20, 0.09, "alum_frame", segs=12, r_top=0.045, smooth=True)
    mb.sphere_uvz(50.3, -38.8, 9.32, 0.11, 0.11, 0.11, "book_gold", subdivs=2)
    # Front face (-v) & Back face (+v): hoist is at u = 50.42 (LEFT edge!), fly edge is at u = 52.85 (RIGHT edge!)
    mb.sign_uvz((50.42, -38.80, 7.65), (52.85, -38.80, 7.65), (52.85, -38.80, 8.98), (50.42, -38.80, 8.98), "tex_us_flag", flip_u=False)
    mb.sign_uvz((52.85, -38.82, 7.65), (50.42, -38.82, 7.65), (50.42, -38.82, 8.98), (52.85, -38.82, 8.98), "tex_us_flag", flip_u=True)
    # Parking stall stripes & light poles flanking visitor lot (ZERO drive-aisle monument sign!)
    for row_v0, row_v1 in ((-45.5, -40.2), (-56.5, -51.2)):
        for k in range(16):
            pu = 16.0 + k * 3.1
            if 45.0 <= pu <= 55.6:
                continue
            mb.box_uvz(pu, pu + 0.12, row_v0, row_v1, -0.006, 0.003, "white_paint")
    for lu, lv in ((22.0, -49.0), (31.0, -52.5), (64.0, -49.0), (82.0, -49.0), (-45.0, 42.0)):
        mb.cyl_uvz(lu, lv, 0.0, 0.65, 0.22, "concrete", segs=8)
        mb.cyl_uvz(lu, lv, 0.66, 6.4, 0.085, "dark_metal", segs=8, r_top=0.055)
        mb.box_uvz(lu - 0.55, lu + 0.55, lv - 0.16, lv + 0.16, 6.41, 6.54, "dark_metal")
    # Clean North Bus Drop-Off Loop & East service drive (no crude boxy yellow buses!)
    mb.box_uvz(-72.0, -16.5, 16.5, 68.0, -0.042, -0.008, "asphalt")
    mb.box_uvz(-62.0, -28.0, 28.0, 56.0, -0.006, 0.12, "grass")
    mb.box_uvz(-76.0, -14.0, 12.15, 16.4, -0.038, 0.004, "concrete")
    mb.box_uvz(-16.4, -12.55, 16.45, 72.0, -0.038, 0.004, "concrete")
    mb.box_uvz(101.5, 110.0, -58.0, 66.0, -0.042, -0.008, "asphalt")
    # Lush Organic Deciduous Trees in campus lawn & curbed parking-lot mulch islands!
    for tu, tv, sc_t, sd in (
        (16.0, -34.0, 1.15, 1), (26.0, -52.0, 1.25, 2), (66.0, -36.0, 1.15, 3), (84.0, -38.0, 1.20, 4),
        (-25.0, -24.0, 1.25, 5), (-52.0, -24.0, 1.20, 6), (-24.0, -58.0, 1.15, 7), (22.0, -64.0, 1.25, 8),
        (-48.0, 40.0, 1.30, 9), (-36.0, 46.0, 1.15, 10), (26.0, 82.0, 1.25, 11), (58.0, 74.0, 1.30, 12),
        (86.0, 70.0, 1.20, 13), (112.0, 20.0, 1.25, 14), (112.0, -18.0, 1.20, 15),
    ):
        if 12.0 <= tu <= 96.0 and -58.0 <= tv <= -29.05:
            mb.box_uvz(tu - 1.35, tu + 1.35, tv - 1.35, tv + 1.35, -0.006, 0.14, "concrete")
            mb.box_uvz(tu - 1.15, tu + 1.15, tv - 1.15, tv + 1.15, 0.145, 0.20, "mulch")
        _add_lush_tree(mb, tu, tv, scale=sc_t, seed=sd)
    return mb.finalize(sc.collection)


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
    return [
        # 10 Exterior Views (1:1 Schmidt Associates / Esri z20 aerial!)
        ("01_ext_hero_main_entry.png",      (42.0, -56.0, 2.5),  (51.5, -20.5, 4.4), 32, True,  False),
        ("02_ext_canopy_detail.png",        (46.8, -37.2, 2.45), (50.8, -22.0, 4.8), 32, True,  False),
        ("03_ext_admin_and_entry.png",      (30.5, -42.5, 2.1),  (42.0, -21.0, 2.8), 32, True,  False),
        ("04_ext_se_commons_cafe.png",      (104.0, -45.0, 4.4), (68.0, -14.0, 4.2), 32, True,  False),
        ("05_ext_east_gym_orchestra.png",   (112.0, 74.0, 6.2),  (68.0, 46.0, 5.2),  32, True,  False),
        ("06_ext_playground_courtyard.png", (20.0, 68.0, 4.5),   (44.0, 36.0, 3.6),  30, True,  False),
        ("07_ext_north_bus_loop.png",       (-56.0, 58.0, 5.2),  (-18.0, 22.0, 2.8), 32, True,  False),
        ("08_ext_nw_sw_academic_wings.png", (-78.0, -64.0, 6.8), (-14.0, -16.0, 3.2),32, True,  False),
        ("09_ext_aerial_overview_sw.png",   (56.0, -124.0, 72.0),(14.0, 2.0, 2.5),   30, True,  False),
        ("10_ext_aerial_overview_ne.png",   (48.0, 128.0, 74.0), (14.0, 4.0, 2.5),   30, True,  False),
        # 12 Interior Views (1:1 Schmidt Associates / KJG IDEA Award rooms!)
        ("11_int_clerestory_spine.png",     (5.5, -1.0, 1.75),   (40.0, 0.3, 4.0),   24, False, False),
        ("12_int_commons_entry_hall.png",   (52.8, -16.5, 1.85), (68.5, -3.5, 2.6),  24, False, False),
        ("13_int_main_office_reception.png",(34.2, -18.4, 1.65), (40.6, -7.8, 1.65), 24, False, False),
        ("14_int_media_center_hero.png",    (24.0, 24.2, 1.85),  (47.0, 22.8, 2.35), 24, False, False),
        ("15_int_media_center_reading.png", (44.5, 17.5, 1.75),  (24.0, 29.8, 1.85), 24, False, False),
        ("16_int_gymnasium_hero.png",       (75.5, 39.0, 2.35),  (50.0, 51.0, 3.40), 24, False, False),
        ("17_int_gymnasium_scoreboard.png", (57.8, 50.5, 2.55),  (78.6, 48.2, 3.20), 26, False, False),
        ("18_int_cafeteria_stage.png",      (77.2, -21.8, 2.05), (94.8, -7.2, 2.25), 24, False, False),
        ("19_int_orchestra_room.png",       (90.8, 41.2, 1.85),  (80.8, 49.5, 1.60), 24, False, False),
        ("20_int_grade5_classroom.png",     (10.0, -35.8, 1.65), (4.8, -42.5, 1.40), 24, False, False),
        ("21_int_stem_science_lab.png",     (10.0, -32.8, 1.65), (5.5, -25.2, 1.40), 24, False, False),
        ("22_int_student_restroom.png",     (24.8, -11.0, 1.50), (24.1, -5.6, 1.05), 20, False, False),
        # 2 Architectural Cutaways
        ("23_cutaway_full_campus_plan.png", (10.0, -14.0, 198.0),(10.0, 2.0, 0.5),   30, True,  True),
        ("24_cutaway_commons_core_oblique.png",(32.0, -48.0, 56.0),(58.0, 18.0, 1.2),32, True,  True),
    ]


def render_shard(out_dir: Path, shard_idx: int, num_shards: int):
    out_dir.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    sc = bpy.context.scene
    _add_render_only_context(sc)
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
        loc, tgt = uvz(*loc_uvz), uvz(*tgt_uvz)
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
    ap.add_argument("--round", default="r02")
    ap.add_argument("--mode", choices=["audit", "render"], required=True)
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--shards", type=int, default=1)
    args = ap.parse_args(argv)
    out_dir = BASE_DIR / args.round
    if args.mode == "audit":
        sys.exit(0 if run_audit(out_dir) else 2)
    else:
        render_shard(out_dir, args.shard, args.shards)


if __name__ == "__main__":
    main()
