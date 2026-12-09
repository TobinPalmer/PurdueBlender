"""
Strict Fresh-Open Geometry/SAT Audit & Post-Save Cycles CPU Review Renderer
for Rank 169: Eleanor B. Shreve Residence Hall (SHRV, massing_shreve_hall_06d270a).
"""
import argparse
import hashlib
import json
import math
import os
import sys
from pathlib import Path
import bpy
from mathutils import Vector

REPO_ROOT = Path(__file__).resolve().parents[4]
os.chdir(str(REPO_ROOT))
SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from shreve_config import ASSET_ID, ASSET_REL, SCENE_NAME, COLL_NAME, CX, CY, THETA, COS_T, SIN_T, W

BASE_DIR = REPO_ROOT / "audit" / ASSET_ID / "second_pass"
BLEND_PATH = REPO_ROOT / ASSET_REL


def poly_area_2d(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    return 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)))


def clip_poly_2d(subj, clip):
    if len(subj) < 3 or len(clip) < 3:
        return []
    c2 = sum(clip[i][0] * clip[(i + 1) % len(clip)][1] - clip[(i + 1) % len(clip)][0] * clip[i][1] for i in range(len(clip)))
    if c2 < 0:
        clip = list(reversed(clip))
    out = list(subj)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        ex, ey = b[0] - a[0], b[1] - a[1]
        inp = out
        out = []
        if not inp:
            break
        s = inp[-1]
        s_in = (ex * (s[1] - a[1]) - ey * (s[0] - a[0])) >= -1e-9
        for e in inp:
            e_in = (ex * (e[1] - a[1]) - ey * (e[0] - a[0])) >= -1e-9
            if e_in:
                if not s_in:
                    ds = ex * (s[1] - a[1]) - ey * (s[0] - a[0])
                    de = ex * (e[1] - a[1]) - ey * (e[0] - a[0])
                    t = ds / (ds - de + 1e-18)
                    out.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
                out.append(e)
            elif s_in:
                ds = ex * (s[1] - a[1]) - ey * (s[0] - a[0])
                de = ex * (e[1] - a[1]) - ey * (e[0] - a[0])
                t = ds / (ds - de + 1e-18)
                out.append((s[0] + t * (e[0] - s[0]), s[1] + t * (e[1] - s[1])))
            s, s_in = e, e_in
    return out


def run_strict_audit(rev_dir: Path):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH.resolve()))
    scene = bpy.context.scene
    coll = bpy.data.collections.get(COLL_NAME)
    coll_objs = list(coll.all_objects) if coll else []
    coll_set = set(coll_objs)
    leaked = [o.name for o in scene.objects if o not in coll_set]
    cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [o.name for o in bpy.data.objects if o.type == "FONT"]
    lights = [o for o in coll_objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if (o.visible_camera or o.visible_glossy or o.visible_transmission)]
    meshes = [o for o in coll_objs if o.type == "MESH"]

    faces_data = []
    all_pts = []
    for ob in meshes:
        mw = ob.matrix_world
        me = ob.data
        verts_w = [mw @ v.co for v in me.vertices]
        all_pts.extend(verts_w)
        mats = [m.name if m else "NONE" for m in me.materials]
        for poly in me.polygons:
            if poly.area < 0.004:
                continue
            pts = [verts_w[vi] for vi in poly.vertices]
            n = (mw.to_3x3() @ poly.normal).normalized()
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            d = n.dot(c)
            mn = (min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))
            mx = (max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))
            mname = mats[poly.material_index] if poly.material_index < len(mats) else "NONE"
            faces_data.append((ob.name, mname, n, d, c, pts, mn, mx, poly.area))

    cell = 2.0
    bins = {}
    for idx, f in enumerate(faces_data):
        mn, mx = f[6], f[7]
        for bx in range(int(math.floor(mn[0] / cell)), int(math.floor(mx[0] / cell)) + 1):
            for by in range(int(math.floor(mn[1] / cell)), int(math.floor(mx[1] / cell)) + 1):
                for bz in range(int(math.floor(mn[2] / cell)), int(math.floor(mx[2] / cell)) + 1):
                    bins.setdefault((bx, by, bz), []).append(idx)

    seen_pairs = set()
    diff_hits, same_hits = [], []
    DIST_TOL, AREA_TOL = 0.0062, 0.005

    for bucket in bins.values():
        nb = len(bucket)
        if nb < 2:
            continue
        for i in range(nb):
            ia = bucket[i]
            fa = faces_data[ia]
            for j in range(i + 1, nb):
                ib = bucket[j]
                pair = (ia, ib) if ia < ib else (ib, ia)
                if pair in seen_pairs:
                    continue
                seen_pairs.add(pair)
                fb = faces_data[ib]
                if (fa[7][0] < fb[6][0] - DIST_TOL or fb[7][0] < fa[6][0] - DIST_TOL or
                    fa[7][1] < fb[6][1] - DIST_TOL or fb[7][1] < fa[6][1] - DIST_TOL or
                    fa[7][2] < fb[6][2] - DIST_TOL or fb[7][2] < fa[6][2] - DIST_TOL):
                    continue
                if fa[2].dot(fb[2]) < 0.996:
                    continue
                pd = abs(fa[2].dot(fb[4] - fa[4]))
                if pd > DIST_TOL:
                    continue
                n = fa[2]
                ref = Vector((1, 0, 0)) if abs(n.x) < 0.9 else Vector((0, 1, 0))
                ex = n.cross(ref).normalized()
                ey = n.cross(ex).normalized()
                p2a = [((p - fa[4]).dot(ex), (p - fa[4]).dot(ey)) for p in fa[5]]
                p2b = [((p - fa[4]).dot(ex), (p - fa[4]).dot(ey)) for p in fb[5]]
                area = poly_area_2d(clip_poly_2d(p2a, p2b))
                if area >= AREA_TOL:
                    dx, dy = fa[4].x - CX, fa[4].y - CY
                    lu = dx * COS_T + dy * SIN_T
                    lv = -dx * SIN_T + dy * COS_T
                    rec = {
                        "mat_a": fa[1], "mat_b": fb[1], "obj_a": fa[0], "obj_b": fb[0],
                        "local_uvz": [round(lu, 3), round(lv, 3), round(fa[4].z, 3)],
                        "plane_dist": round(pd, 5), "area_m2": round(area, 5),
                    }
                    (diff_hits if fa[1] != fb[1] else same_hits).append(rec)

    deps = bpy.context.evaluated_depsgraph_get()
    glass_checked, blocked_hits = 0, []
    for ob in meshes:
        if ob.name != "SHRV_Ext_Glazing":
            continue
        mw = ob.matrix_world
        me = ob.data
        verts_w = [mw @ v.co for v in me.vertices]
        mats = [m.name if m else "NONE" for m in me.materials]
        for poly in me.polygons:
            mname_g = mats[poly.material_index] if poly.material_index < len(mats) else "NONE"
            if "Glass" not in mname_g or poly.area < 0.05:
                continue
            glass_checked += 1
            pts = [verts_w[vi] for vi in poly.vertices]
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            n = (mw.to_3x3() @ poly.normal).normalized()
            for sgn in (1.0, -1.0):
                hit, loc, hn, fi, hob, _ = scene.ray_cast(deps, c + n * (0.04 * sgn), n * sgn, distance=0.40)
                if hit and hob and hob.name != "SHRV_Ext_Glazing":
                    mname = hob.data.materials[hob.data.polygons[fi].material_index].name if hob.data.materials else "NONE"
                    if "Glass" not in mname:
                        dx, dy = c.x - CX, c.y - CY
                        lu = dx * COS_T + dy * SIN_T
                        lv = -dx * SIN_T + dy * COS_T
                        blocked_hits.append({
                            "local_uvz": [round(lu, 3), round(lv, 3), round(c.z, 3)],
                            "hit_obj": hob.name, "hit_mat": mname, "dist": round((loc - c).length, 3),
                        })
                        break

    sha = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    mn = [round(min(p[i] for p in all_pts), 4) for i in range(3)]
    mx = [round(max(p[i] for p in all_pts), 4) for i in range(3)]
    pass_all = (
        scene.name == SCENE_NAME and coll is not None and len(leaked) == 0
        and len(cameras) == 0 and len(fonts) == 0 and len(bad_lights) == 0
        and sum(1 for im in bpy.data.images if im.packed_file is None) == 0
        and len(bpy.data.libraries) == 0
        and len(diff_hits) == 0 and len(same_hits) == 0
        and len(blocked_hits) == 0 and glass_checked > 500
    )
    from collections import Counter
    diff_grp = Counter((r["obj_a"], r["mat_a"], r["obj_b"], r["mat_b"]) for r in diff_hits)
    same_grp = Counter((r["obj_a"], r["mat_a"], r["obj_b"], r["mat_b"]) for r in same_hits)
    res = {
        "PASS_ALL": pass_all,
        "sha256": sha,
        "scene": scene.name,
        "collection": coll.name if coll else None,
        "objects_in_collection": len(coll_objs),
        "lights": len(lights),
        "bad_visible_lights": bad_lights,
        "leaked_objects": leaked,
        "cameras": cameras,
        "fonts": fonts,
        "packed_images": sum(1 for im in bpy.data.images if im.packed_file is not None),
        "unpacked_images": sum(1 for im in bpy.data.images if im.packed_file is None),
        "external_libs": len(bpy.data.libraries),
        "bounds_world_min": mn,
        "bounds_world_max": mx,
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "total_faces": len(faces_data),
        "diff_mat_coplanar_overlaps": len(diff_hits),
        "same_mat_coplanar_overlaps": len(same_hits),
        "diff_top_groups": [[list(k), v] for k, v in diff_grp.most_common(12)],
        "same_top_groups": [[list(k), v] for k, v in same_grp.most_common(12)],
        "diff_samples": diff_hits[:20],
        "same_samples": same_hits[:20],
        "glass_faces_checked": glass_checked,
        "blocked_glass_count": len(blocked_hits),
        "blocked_samples": blocked_hits[:20],
    }
    rev_dir.mkdir(parents=True, exist_ok=True)
    (rev_dir / "fresh_open_check.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))
    return res


def _setup_world_and_render(scene, samples=32, rx=1280, ry=800, sun_el=38.0, sun_az=215.0, exposure=-0.35):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transparent_max_bounces = 8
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

    # Vast 12000 m neutral ground catch plane strictly outside building site (eliminates horizon strip even in high aerials!)
    bpy.ops.mesh.primitive_plane_add(size=12000.0, location=(CX, CY, -0.08))
    gp = bpy.context.active_object
    gm = bpy.data.materials.new("AuditGround")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.58, 0.56, 0.52, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gm)


def _render_cam(scene, cam_ob, eye_uvz, tgt_uvz, lens, out_path, ortho_scale=None):
    cam_ob.location = W(*eye_uvz)
    direction = W(*tgt_uvz) - W(*eye_uvz)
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
    _setup_world_and_render(scene, samples=samples, sun_el=36.0, sun_az=35.0, exposure=-0.35)
    cam_d = bpy.data.cameras.new("AuditCam")
    cam_o = bpy.data.objects.new("AuditCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    out_dir = rev_dir / "renders_exterior"
    out_dir.mkdir(parents=True, exist_ok=True)
    shots = [
        ("01_ext_north_hero_elevation.png", (0.0, 128.0, 13.5), (0.0, 10.0, 10.5), 34.0),
        ("02_ext_nw_oblique_3rd_macarthur.png", (-78.0, 84.0, 15.5), (-4.0, 4.0, 9.5), 32.0),
        ("03_ext_ne_oblique_3rd_earhartdr.png", (78.0, 84.0, 15.5), (4.0, 4.0, 9.5), 32.0),
        ("04_ext_north_ursc_colonnade_closeup.png", (6.0, 50.0, 3.8), (0.0, 24.0, 3.2), 34.0),
        ("05_ext_ne_portico_and_signage_closeup.png", (28.0, 52.0, 4.2), (27.5, 28.0, 3.2), 34.0),
        ("06_ext_nw_portico_and_tower_closeup.png", (-24.0, 52.0, 4.2), (-29.0, 28.0, 3.6), 34.0),
        ("07_ext_west_macarthur_facade.png", (-134.0, 0.0, 12.0), (-40.0, 0.0, 10.5), 35.0),
        ("08_ext_east_earhartdr_facade.png", (134.0, 0.0, 12.0), (40.0, 0.0, 10.5), 35.0),
        ("09_ext_south_service_court_elevation.png", (0.0, -124.0, 13.5), (0.0, -10.0, 9.5), 34.0),
        ("10_ext_sw_oblique_aerial.png", (-78.0, -88.0, 36.0), (-4.0, -4.0, 8.5), 32.0),
        ("11_ext_aerial_north_iso.png", (-64.0, 86.0, 58.0), (0.0, 0.0, 8.0), 34.0),
        ("12_ext_aerial_top_plan.png", (0.0, -0.5, 178.0), (0.0, 0.0, 8.0), 40.0),
    ]
    for idx, (fn, eye, tgt, lens) in enumerate(shots):
        if shard and (idx % shard[1]) != shard[0]:
            continue
        _render_cam(scene, cam_o, eye, tgt, lens, out_dir / fn)


def _apply_z_cutaway(z_cut: float):
    """Clip all meshes cleanly at Z <= z_cut using temporary boolean-free bisect in RAM (never saved!)."""
    import bmesh
    for ob in list(bpy.data.objects):
        if ob.type != "MESH" or ob.name == "Plane":
            continue
        me = ob.data
        bm = bmesh.new()
        bm.from_mesh(me)
        # Transform to world Z check
        bmesh.ops.bisect_plane(
            bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
            plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0),
            clear_outer=True, clear_inner=False,
        )
        bm.to_mesh(me)
        bm.free()
        me.update()


def render_interior(rev_dir: Path, samples=28, shard=None):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH.resolve()))
    scene = bpy.context.scene
    _setup_world_and_render(scene, samples=samples, sun_el=42.0, sun_az=40.0, exposure=0.0)
    cam_d = bpy.data.cameras.new("IntCam")
    cam_o = bpy.data.objects.new("IntCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    out_dir = rev_dir / "renders_interior"
    out_dir.mkdir(parents=True, exist_ok=True)
    # 11 Walkable Eye-Level Interior Shots
    int_shots = [
        ("01_int_f1_main_lobby_front_desk.png", (-6.2, 11.4, 2.05), (1.2, 5.2, 1.45), 24.0),
        ("02_int_f1_ursc_study_hall_colonnade.png", (-14.2, 23.0, 1.65), (8.0, 21.8, 1.15), 22.0),
        ("03_int_f1_ursc_it_computer_lab.png", (7.8, 21.8, 1.65), (-2.2, 16.4, 1.10), 24.0),
        ("04_int_f1_grand_piano_lounge.png", (7.0, 1.2, 2.10), (-2.5, -6.5, 1.35), 24.0),
        ("05_int_f1_sw_rec_room_billiards.png", (-21.0, -15.4, 2.20), (-26.5, -7.2, 1.25), 22.0),
        ("06_int_f1_sw_community_kitchenette.png", (-18.4, -12.8, 2.10), (-14.2, -3.5, 1.45), 22.0),
        ("07_int_f1_se_central_laundry.png", (19.6, -12.6, 2.15), (11.2, -6.4, 1.40), 22.0),
        ("08_int_f2_ursc_overlook_study_rooms.png", (-13.8, 21.6, 4.75), (4.5, 17.8, 4.30), 22.0),
        ("09_int_f2_conference_room_a.png", (-24.5, 11.2, 4.95), (-18.0, 0.5, 4.35), 22.0),
        ("10_int_f5_standard_double_dorm_room.png", (-38.2, -8.5, 11.65), (-42.2, -8.4, 11.10), 21.0),
        ("11_int_f5_tiled_community_restroom.png", (-35.3, 4.1, 11.72), (-32.6, 8.4, 11.10), 17.5),
    ]
    for idx, (fn, eye, tgt, lens) in enumerate(int_shots):
        if shard and (idx % shard[1]) != shard[0]:
            continue
        _render_cam(scene, cam_o, eye, tgt, lens, out_dir / fn)

    # 3 Clean Orthographic Architectural Cutaways (F1, F2, F5) — fresh open each time in RAM!
    cutaways = [
        ("12_cutaway_f1_commons_and_towers.png", 2.75, (0.0, 0.0, 68.0), (0.0, 0.0, 1.0), 96.0),
        ("13_cutaway_f2_ursc_and_conference.png", 5.55, (0.0, 2.0, 68.0), (0.0, 2.0, 4.0), 96.0),
        ("14_cutaway_f5_residential_towers.png", 12.40, (0.0, 0.0, 82.0), (0.0, 0.0, 11.0), 96.0),
    ]
    for cidx, (fn, zc, eye, tgt, ortho_s) in enumerate(cutaways):
        idx = len(int_shots) + cidx
        if shard and (idx % shard[1]) != shard[0]:
            continue
        bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH.resolve()))
        scene = bpy.context.scene
        _setup_world_and_render(scene, samples=max(22, samples - 6), sun_el=52.0, sun_az=35.0, exposure=-0.35)
        _apply_z_cutaway(zc)
        cam_d = bpy.data.cameras.new("CutCam")
        cam_o = bpy.data.objects.new("CutCam", cam_d)
        scene.collection.objects.link(cam_o)
        scene.camera = cam_o
        _render_cam(scene, cam_o, eye, tgt, 35.0, out_dir / fn, ortho_scale=ortho_s)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--mode", choices=["audit", "ext", "int", "all"], default="all")
    ap.add_argument("--samples", type=int, default=28)
    ap.add_argument("--shard", default=None, help="e.g. 0/2")
    args = ap.parse_args(argv)
    shard = tuple(int(x) for x in args.shard.split("/")) if args.shard else None
    rev_dir = BASE_DIR / args.rev
    if args.mode in ("audit", "all"):
        run_strict_audit(rev_dir)
    if args.mode in ("ext", "all"):
        render_exterior(rev_dir, samples=args.samples, shard=shard)
    if args.mode in ("int", "all"):
        render_interior(rev_dir, samples=args.samples, shard=shard)


if __name__ == "__main__":
    main()
