"""Strict fresh-open technical audit (0/0 SAT, 0 blocked glass) & sharded Cycles CPU renderer for R189 PVAB."""
import argparse
import hashlib
import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
import bpy
from mathutils import Vector

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from pvab_config import ASSET_ID, SCENE_NAME, COLL_NAME, BLEND_PATH, BASE_DIR, CX, CY, W


def _poly_2d_overlap(a_pts, b_pts, eps=1e-4):
    def axes(pts):
        n = len(pts)
        for i in range(n):
            p1, p2 = pts[i], pts[(i + 1) % n]
            e = (p2[0] - p1[0], p2[1] - p1[1])
            l = math.hypot(e[0], e[1])
            if l > 1e-8:
                yield (-e[1] / l, e[0] / l)
    for ax, ay in list(axes(a_pts)) + list(axes(b_pts)):
        pa = [p[0] * ax + p[1] * ay for p in a_pts]
        pb = [p[0] * ax + p[1] * ay for p in b_pts]
        if max(pa) <= min(pb) + eps or max(pb) <= min(pa) + eps:
            return False
    return True


def _proj_2d(pts3, n):
    ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
    if az >= ax and az >= ay:
        return [(p.x, p.y) for p in pts3]
    if ax >= ay:
        return [(p.y, p.z) for p in pts3]
    return [(p.x, p.z) for p in pts3]


def _bbox_overlap_2d(a, b, eps=1e-4):
    return not (a[2] <= b[0] + eps or b[2] <= a[0] + eps or a[3] <= b[1] + eps or b[3] <= a[1] + eps)


def run_strict_audit(rev_dir: Path):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH.resolve()))
    sha = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    scene = bpy.context.scene
    coll = bpy.data.collections.get(COLL_NAME)
    assert coll is not None, f"Missing collection {COLL_NAME}"

    all_objs = list(scene.objects)
    coll_objs = list(coll.objects)
    leaked = [o.name for o in all_objs if o not in coll_objs]
    cameras = [o.name for o in all_objs if o.type == "CAMERA"]
    fonts = [o.name for o in all_objs if o.type == "FONT"]
    lights = [o for o in coll_objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if (o.visible_camera or o.visible_glossy or o.visible_transmission)]
    meshes = [o for o in coll_objs if o.type == "MESH"]

    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    faces_data = []
    glass_faces = []
    ref = Vector((CX, CY, 0.0))
    for ob in meshes:
        mw = ob.matrix_world
        me = ob.data
        verts_w = [mw @ v.co for v in me.vertices]
        for vw in verts_w:
            for i in range(3):
                if vw[i] < mn[i]:
                    mn[i] = vw[i]
                if vw[i] > mx[i]:
                    mx[i] = vw[i]
        mats = me.materials
        for p in me.polygons:
            if p.area < 1e-6:
                continue
            pts = [verts_w[vi] for vi in p.vertices]
            n = (mw.to_3x3() @ p.normal).normalized()
            if n.length < 0.5:
                continue
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            d = n.dot(c - ref)
            if (n.x < -1e-4) or (abs(n.x) <= 1e-4 and n.y < -1e-4) or (abs(n.x) <= 1e-4 and abs(n.y) <= 1e-4 and n.z < 0):
                nc, dc = -n, -d
            else:
                nc, dc = n, d
            mname = mats[p.material_index].name if (0 <= p.material_index < len(mats) and mats[p.material_index]) else "NONE"
            p2 = _proj_2d(pts, nc)
            xs2, ys2 = [q[0] for q in p2], [q[1] for q in p2]
            bb2 = (min(xs2), min(ys2), max(xs2), max(ys2))
            rec = (ob.name, mname, nc, dc, p2, bb2, c, n, p.area)
            faces_data.append(rec)
            if "Glass_Arch" in mname:
                glass_faces.append(rec)

    buckets = defaultdict(list)
    for idx, rec in enumerate(faces_data):
        _, _, nc, dc, _, _, _, _, _ = rec
        key = (round(nc.x, 2), round(nc.y, 2), round(nc.z, 2), round(dc / 0.015))
        buckets[key].append(idx)

    diff_hits, same_hits = [], []
    diff_grp, same_grp = Counter(), Counter()
    for (kx, ky, kz, kd), idxs in buckets.items():
        cand = []
        for dk in (-1, 0, 1):
            cand.extend(buckets.get((kx, ky, kz, kd + dk), []))
        for i in idxs:
            ob_a, m_a, nc_a, dc_a, p2_a, bb_a, ca, na, _ = faces_data[i]
            for j in cand:
                if j <= i:
                    continue
                ob_b, m_b, nc_b, dc_b, p2_b, bb_b, cb, nb, _ = faces_data[j]
                if abs(nc_a.dot(nc_b)) < 0.9995:
                    continue
                if abs(na.dot(cb - ca)) > 0.005 or abs(nb.dot(ca - cb)) > 0.005:
                    continue
                if not _bbox_overlap_2d(bb_a, bb_b, eps=2e-3):
                    continue
                if _poly_2d_overlap(p2_a, p2_b, eps=2e-3):
                    if m_a == m_b:
                        if na.dot(nb) > 0.9:
                            same_hits.append([ob_a, ob_b, m_a, [round(ca.x, 2), round(ca.y, 2), round(ca.z, 2)]])
                            same_grp[(ob_a, ob_b, m_a)] += 1
                    else:
                        if na.dot(nb) > 0.9:
                            diff_hits.append([ob_a, ob_b, m_a, m_b, [round(ca.x, 2), round(ca.y, 2), round(ca.z, 2)]])
                            diff_grp[(m_a, m_b)] += 1

    # Raycast exterior glass check (0 blocked exterior glazing!)
    deps = bpy.context.evaluated_depsgraph_get()
    blocked_hits = []
    for ob_n, mn_g, _, _, _, _, cg, ng, area in glass_faces:
        if area < 0.08:
            continue
        for sign in (1.0, -1.0):
            orig = cg + ng * (0.04 * sign)
            hit, loc, _, _, hit_ob, _ = scene.ray_cast(deps, orig, ng * sign, distance=0.22)
            if hit and hit_ob and hit_ob.name != ob_n:
                blocked_hits.append([ob_n, hit_ob.name, sign, [round(cg.x, 2), round(cg.y, 2), round(cg.z, 2)]])
                break

    unpacked = sum(1 for im in bpy.data.images if im.packed_file is None)
    pass_all = (
        scene.name == SCENE_NAME
        and len(leaked) == 0
        and len(cameras) == 0
        and len(fonts) == 0
        and len(bad_lights) == 0
        and unpacked == 0
        and len(bpy.data.libraries) == 0
        and len(diff_hits) == 0
        and len(same_hits) == 0
        and len(blocked_hits) == 0
    )
    res = {
        "PASS_ALL": pass_all,
        "asset_id": ASSET_ID,
        "sha256": sha,
        "bytes": BLEND_PATH.stat().st_size,
        "scene": scene.name,
        "collection": COLL_NAME,
        "objects": len(coll_objs),
        "meshes": len(meshes),
        "total_faces": len(faces_data),
        "lights_total": len(lights),
        "lights_bad": len(bad_lights),
        "packed_images": sum(1 for im in bpy.data.images if im.packed_file is not None),
        "unpacked_images": unpacked,
        "external_libs": len(bpy.data.libraries),
        "leaked_objects": leaked,
        "cameras": cameras,
        "fonts": fonts,
        "bounds_world_min": [round(v, 4) for v in mn],
        "bounds_world_max": [round(v, 4) for v in mx],
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "diff_mat_coplanar_overlaps": len(diff_hits),
        "same_mat_coplanar_overlaps": len(same_hits),
        "diff_top_groups": [[list(k), v] for k, v in diff_grp.most_common(10)],
        "same_top_groups": [[list(k), v] for k, v in same_grp.most_common(10)],
        "diff_samples": diff_hits[:12],
        "same_samples": same_hits[:12],
        "glass_faces_checked": len(glass_faces),
        "blocked_glass_count": len(blocked_hits),
        "blocked_samples": blocked_hits[:12],
    }
    rev_dir.mkdir(parents=True, exist_ok=True)
    (rev_dir / "fresh_open_check.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))
    return res


def _setup_world_and_render(scene, samples=22, rx=1280, ry=800, sun_el=38.0, sun_az=210.0, exposure=-0.35):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.045
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 1
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = rx
    scene.render.resolution_y = ry
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Base Contrast"
    except Exception:
        pass

    world = bpy.data.worlds.new("AuditSky")
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    for st in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "NISHITA"):
        try:
            sky.sky_type = st
            break
        except TypeError:
            continue
    sky.sun_elevation = math.radians(sun_el)
    sky.sun_rotation = math.radians(sun_az)
    if hasattr(sky, "air_density"):
        sky.air_density = 1.0
    if hasattr(sky, "aerosol_density"):
        sky.aerosol_density = 0.8
    bg.inputs["Strength"].default_value = 0.085
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = world
    scene.view_settings.exposure = exposure

    # Seamless 12,000m neutral ground catch plane strictly beneath site (eliminates horizon bands!)
    bpy.ops.mesh.primitive_plane_add(size=12000.0, location=(CX, CY, -0.06))
    gp = bpy.context.active_object
    gm = bpy.data.materials.new("AuditGround")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.48, 0.50, 0.44, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gm)


def _render_cam(scene, cam_ob, eye, tgt, lens, out_path, world_coords=False, ortho_scale=None, up_world_y=False):
    p_eye = Vector(eye) if world_coords else W(*eye)
    p_tgt = Vector(tgt) if world_coords else W(*tgt)
    cam_ob.location = p_eye
    direction = p_tgt - p_eye
    if up_world_y:
        cam_ob.rotation_euler = (0.0, 0.0, 0.0)
    else:
        cam_ob.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_ob.data.type = "ORTHO"
        cam_ob.data.ortho_scale = ortho_scale
    else:
        cam_ob.data.type = "PERSP"
        cam_ob.data.lens = lens
    cam_ob.data.clip_start = 0.1
    cam_ob.data.clip_end = 15000.0
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)


def render_exterior(rev_dir: Path, samples=28, shard=None):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH.resolve()))
    scene = bpy.context.scene
    _setup_world_and_render(scene, samples=samples, sun_el=36.0, sun_az=45.0, exposure=-0.35)
    cam_o = bpy.data.objects.new("AuditCam", bpy.data.cameras.new("AuditCam"))
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    out_dir = rev_dir / "renders_exterior"
    out_dir.mkdir(parents=True, exist_ok=True)
    # (filename, eye_uvz, tgt_uvz, lens, world_coords, ortho_scale, up_world_y)
    shots = [
        ("01_ext_north_courtyard_entry_photo_match.png", (30.0, 22.8, 2.0), (16.5, 22.4, 2.0), 32.0, False, None, False),
        ("02_ext_north_oblique_office_and_dock.png", (42.0, 52.0, 6.2), (14.0, 18.0, 2.8), 32.0, False, None, False),
        ("03_ext_nw_brick_slot_windows_facade.png", (6.5, 58.0, 2.6), (7.5, 31.0, 2.2), 34.0, False, None, False),
        ("04_ext_ne_covered_4bay_loading_dock.png", (66.0, 4.0, 4.2), (31.0, 0.0, 2.8), 34.0, False, None, False),
        ("05_ext_ne_drivein_bay_closeup.png", (47.5, 13.0, 2.6), (30.0, 9.2, 2.2), 32.0, False, None, False),
        ("06_ext_east_corner_service_yard.png", (62.0, -40.0, 7.5), (16.0, -4.0, 3.0), 32.0, False, None, False),
        ("07_ext_se_service_facade_full.png", (0.0, -82.0, 6.0), (0.0, -14.0, 3.2), 32.0, False, None, False),
        ("08_ext_sw_raised_loading_dock.png", (-66.0, 12.0, 4.8), (-34.5, 0.0, 2.6), 34.0, False, None, False),
        ("09_ext_west_office_warehouse_junction.png", (-34.0, 48.0, 4.2), (-6.0, 20.0, 2.6), 32.0, False, None, False),
        ("10_ext_aerial_north_iso.png", (32.0, 72.0, 38.0), (2.0, 6.0, 2.5), 32.0, False, None, False),
        ("11_ext_aerial_south_iso.png", (-24.0, -74.0, 38.0), (0.0, 0.0, 2.5), 32.0, False, None, False),
        ("12_ext_aerial_top_plan.png", (CX, CY, 118.0), (CX, CY, 0.0), 35.0, True, 138.0, True),
    ]
    for idx, (fn, eye, tgt, lens, wc, osc, upy) in enumerate(shots):
        if shard and (idx % shard[1]) != shard[0]:
            continue
        _render_cam(scene, cam_o, eye, tgt, lens, out_dir / fn, world_coords=wc, ortho_scale=osc, up_world_y=upy)


def _apply_z_cutaway(z_cut: float):
    import bmesh
    for ob in list(bpy.data.objects):
        if ob.type != "MESH" or ob.name == "Plane":
            continue
        me = ob.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.bisect_plane(
            bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
            plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0),
            clear_outer=True, clear_inner=False,
        )
        bm.to_mesh(me)
        bm.free()
        me.update()


def render_interior(rev_dir: Path, samples=28, shard=None, only=None):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH.resolve()))
    scene = bpy.context.scene
    _setup_world_and_render(scene, samples=samples, sun_el=42.0, sun_az=45.0, exposure=0.0)
    cam_o = bpy.data.objects.new("IntCam", bpy.data.cameras.new("IntCam"))
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    out_dir = rev_dir / "renders_interior"
    out_dir.mkdir(parents=True, exist_ok=True)
    int_shots = [
        ("01_int_admin_reception_lobby.png", (15.40, 20.80, 1.65), (10.20, 19.00, 1.35), 22.0),
        ("02_int_lobby_toward_storefront_entry.png", (11.80, 18.20, 1.65), (16.40, 20.50, 1.45), 22.0),
        ("03_int_directors_office_suite.png", (12.80, 25.10, 1.65), (11.50, 29.20, 1.25), 20.0),
        ("04_int_housing_leasing_office.png", (5.20, 25.10, 1.65), (6.80, 29.20, 1.25), 20.0),
        ("05_int_staff_conference_room.png", (8.80, 21.30, 1.65), (3.40, 18.60, 1.25), 20.0),
        ("06_int_staff_breakroom_kitchenette.png", (-2.60, 20.90, 1.65), (1.50, 18.50, 1.25), 20.0),
        ("07_int_ada_tiled_restroom.png", (14.70, 26.60, 1.58), (16.90, 29.80, 1.08), 16.5),
        ("08_int_work_order_dispatch_and_mail.png", (14.20, 9.80, 1.75), (5.20, 12.20, 1.45), 22.0),
        ("09_int_warehouse_central_aisle_forklift.png", (14.50, 0.60, 2.25), (-8.00, -0.40, 1.40), 22.0),
        ("10_int_plumbing_electrical_paint_shops.png", (-4.50, 11.40, 1.85), (-22.00, 13.60, 1.30), 22.0),
        ("11_int_fleet_garage_van_and_mower.png", (16.60, 7.60, 2.15), (24.20, 11.50, 1.25), 22.0),
        ("12_int_ne_interior_loading_dock_staging.png", (15.50, -9.80, 2.40), (28.50, -2.50, 2.20), 22.0),
    ]
    for idx, (fn, eye, tgt, lens) in enumerate(int_shots):
        if only and not any(k in fn for k in only):
            continue
        if shard and (idx % shard[1]) != shard[0]:
            continue
        _render_cam(scene, cam_o, eye, tgt, lens, out_dir / fn)

    cutaways = [
        ("13_cutaway_full_facility_plan.png", 2.60, (0.0, 4.0, 90.0), (0.0, 4.0, 0.0), 128.0),
        ("14_cutaway_office_wing_detail.png", 2.55, (7.4, 24.0, 42.0), (7.4, 24.0, 0.0), 42.0),
    ]
    for cidx, (fn, zc, eye, tgt, osc) in enumerate(cutaways):
        idx = len(int_shots) + cidx
        if only and not any(k in fn for k in only):
            continue
        if shard and (idx % shard[1]) != shard[0]:
            continue
        bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH.resolve()))
        scene = bpy.context.scene
        _setup_world_and_render(scene, samples=max(22, samples - 6), sun_el=52.0, sun_az=40.0, exposure=-0.35)
        _apply_z_cutaway(zc)
        cam_c = bpy.data.objects.new("CutCam", bpy.data.cameras.new("CutCam"))
        scene.collection.objects.link(cam_c)
        scene.camera = cam_c
        _render_cam(scene, cam_c, eye, tgt, 35.0, out_dir / fn, ortho_scale=osc)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--mode", choices=["audit", "ext", "int", "all"], default="all")
    ap.add_argument("--samples", type=int, default=28)
    ap.add_argument("--shard", default=None)
    ap.add_argument("--only", default=None)
    args = ap.parse_args(argv)
    shard = tuple(int(x) for x in args.shard.split("/")) if args.shard else None
    only = [s.strip() for s in args.only.split(",") if s.strip()] if args.only else None
    rev_dir = BASE_DIR / args.rev
    if args.mode in ("audit", "all"):
        run_strict_audit(rev_dir)
    if args.mode in ("ext", "all"):
        render_exterior(rev_dir, samples=args.samples, shard=shard)
    if args.mode in ("int", "all"):
        render_interior(rev_dir, samples=args.samples, shard=shard, only=only)


if __name__ == "__main__":
    main()
