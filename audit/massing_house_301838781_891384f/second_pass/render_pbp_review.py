"""
Strict Reopened Hygiene, Exact 2D-Clipped SAT (diff & same mat!), BVH Blocked-Glazing
Audit & 26-View Cycles Review Renderer for Pi Beta Phi (massing_house_301838781_891384f).
Usage:
  blender --background --threads 2 --python audit/massing_house_301838781_891384f/second_pass/render_pbp_review.py -- --rev revision_r01 [--audit-only] [--skip-audit] [--samples 24] [--only v1,v2,...]
"""

import os
import sys
import json
import math
import hashlib
from collections import defaultdict
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_house_301838781_891384f"
ASSET_REL = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
BASE_DIR = os.path.join("audit", ASSET_ID, "second_pass")
THETA = math.radians(0.865)
CT, ST = math.cos(THETA), math.sin(THETA)


def uvz_to_local(u, v, z):
    return Vector((u * CT - v * ST, u * ST + v * CT, z))


def local_to_uvz(p):
    return (p.x * CT + p.y * ST, -p.x * ST + p.y * CT, p.z)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    rev, samples, audit_only, skip_audit, only = "revision_r01", 24, False, False, None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--rev" and i + 1 < len(argv):
            rev = argv[i + 1]; i += 2
        elif a == "--samples" and i + 1 < len(argv):
            samples = int(argv[i + 1]); i += 2
        elif a == "--audit-only":
            audit_only = True; i += 1
        elif a == "--skip-audit":
            skip_audit = True; i += 1
        elif a == "--only" and i + 1 < len(argv):
            only = set(x.strip() for x in argv[i + 1].split(",") if x.strip()); i += 2
        else:
            i += 1
    return rev, samples, audit_only, skip_audit, only


def poly_clip_2d(subj, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-10

    def intersect(p1, p2, a, b):
        dc = (a[0] - b[0], a[1] - b[1])
        dp = (p1[0] - p2[0], p1[1] - p2[1])
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        denom = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(denom) < 1e-12:
            return p1
        return ((n1 * dp[0] - n2 * dc[0]) / denom, (n1 * dp[1] - n2 * dc[1]) / denom)

    out = list(subj)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp = out
        out = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(intersect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(intersect(s, e, a, b))
            s = e
    return out


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return abs(a) * 0.5


def run_reopen_audit(col, asset_abs):
    objs = list(col.all_objects)
    meshes = [o for o in objs if o.type == 'MESH']
    lights = [o for o in objs if o.type == 'LIGHT']
    cameras = [o for o in bpy.data.objects if o.type == 'CAMERA']
    leaked = [o.name for o in bpy.data.objects if o not in objs]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
    packed_images = sorted([im.name for im in bpy.data.images if im.packed_file is not None])
    external_images = [im.name for im in bpy.data.images if im.packed_file is None and im.source == 'FILE']
    external_fonts = [fn.name for fn in bpy.data.fonts if fn.packed_file is None and fn.filepath not in ("", "<builtin>")]
    external_libs = [lb.filepath for lb in bpy.data.libraries]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts, total_faces = 0, 0
    tris_data = []
    opaque_verts, opaque_polys, ext_glass_tris = [], [], []
    v_off = 0

    for ob in meshes:
        me = ob.data
        mw = ob.matrix_world
        total_verts += len(me.vertices)
        total_faces += len(me.polygons)
        for v in me.vertices:
            wp = mw @ v.co
            mn.x, mn.y, mn.z = min(mn.x, wp.x), min(mn.y, wp.y), min(mn.z, wp.z)
            mx.x, mx.y, mx.z = max(mx.x, wp.x), max(mx.y, wp.y), max(mx.z, wp.z)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        # Collect EXACT native polygon/quad faces for strict polygon-level 2D-clipped SAT (matches verifier-2!)
        for f in bm.faces:
            mname = me.materials[f.material_index].name if f.material_index < len(me.materials) and me.materials[f.material_index] else ""
            pts = [v.co.copy() for v in f.verts]
            nrm = f.normal.normalized()
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            if f.calc_area() >= 1e-4:
                tris_data.append((round(nrm.dot(c), 4), nrm, mname, ob.name, pts, c))
        # Triangulate for exact BVH blocked-glazing raycast
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        has_op = False
        for f in bm.faces:
            mname = me.materials[f.material_index].name if f.material_index < len(me.materials) and me.materials[f.material_index] else ""
            pts = [v.co.copy() for v in f.verts]
            nrm = f.normal.normalized()
            c = (pts[0] + pts[1] + pts[2]) / 3.0
            if mname == "PBP_Glass_Ext":
                ext_glass_tris.append((ob.name, c, nrm))
            elif "Glass" not in mname:
                has_op = True
        if has_op:
            for v in bm.verts:
                opaque_verts.append(v.co.copy())
            for f in bm.faces:
                mname = me.materials[f.material_index].name if f.material_index < len(me.materials) and me.materials[f.material_index] else ""
                if "Glass" not in mname:
                    opaque_polys.append(tuple(v.index + v_off for v in f.verts))
            v_off = len(opaque_verts)
        bm.free()

    # Exact 2D-Clipped SAT Coplanar Overlap Check (BOTH diff-material AND same-material, <= 5.2 mm, area >= 0.004 m2!)
    buckets = defaultdict(list)
    for idx, (_, nrm, *_) in enumerate(tris_data):
        buckets[(int(round(nrm.x * 20)), int(round(nrm.y * 20)), int(round(nrm.z * 20)))].append(idx)

    proj = {}
    diff_overlaps, same_overlaps = [], []
    for k, idxs in buckets.items():
        if len(idxs) < 2:
            continue
        n = tris_data[idxs[0]][1]
        u_ax = Vector((1, 0, 0)) if abs(n.x) < 0.9 else Vector((0, 1, 0))
        t1 = n.cross(u_ax).normalized()
        t2 = n.cross(t1).normalized()
        for i in idxs:
            p2 = [(p.dot(t1), p.dot(t2)) for p in tris_data[i][4]]
            xs, ys = [p[0] for p in p2], [p[1] for p in p2]
            proj[i] = (p2, min(xs), max(xs), min(ys), max(ys))
        idxs.sort(key=lambda i: tris_data[i][0])
        for ii in range(len(idxs)):
            ia = idxs[ii]
            da, na, ma, oa, ptsa, ca = tris_data[ia]
            p2a, xa0, xa1, ya0, ya1 = proj[ia]
            for jj in range(ii + 1, len(idxs)):
                ib = idxs[jj]
                db, nb, mb, ob, ptsb, cb = tris_data[ib]
                if db - da > 0.015:
                    break
                if na.dot(nb) < 0.995:
                    continue
                td = abs(na.dot(cb - ca))
                if td > 0.0060:
                    continue
                p2b, xb0, xb1, yb0, yb1 = proj[ib]
                if xa1 < xb0 + 1e-4 or xb1 < xa0 + 1e-4 or ya1 < yb0 + 1e-4 or yb1 < ya0 + 1e-4:
                    continue
                area = poly_area_2d(poly_clip_2d(p2a, p2b))
                if area >= 0.003:
                    u, v, z = local_to_uvz(ca)
                    rec = {
                        "obj_a": oa, "mat_a": ma, "obj_b": ob, "mat_b": mb,
                        "dist_mm": round(td * 1000.0, 2), "area_m2": round(area, 4),
                        "uvz": [round(u, 3), round(v, 3), round(z, 3)],
                        "normal": [round(na.x, 2), round(na.y, 2), round(na.z, 2)],
                    }
                    if ma != mb:
                        diff_overlaps.append(rec)
                    else:
                        same_overlaps.append(rec)

    # Exact BVH Blocked-Exterior-Glazing Check (zero opaque geometry within 0.03..0.38m behind exterior glass!)
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    blocked_glazing = []
    for oname, center, nrm in ext_glass_tris:
        # Cast ray inward toward building interior center (0, -2)
        to_in = Vector((-center.x, -2.0 - center.y, 0.0))
        rdir = nrm if nrm.dot(to_in) > 0 else -nrm
        loc, hn, idx, dist = bvh.ray_cast(center + rdir * 0.03, rdir, 0.35)
        if loc is not None:
            u, v, z = local_to_uvz(center)
            blocked_glazing.append({"uvz": [round(u, 2), round(v, 2), round(z, 2)], "dist_m": round(dist + 0.03, 3)})

    summary = {
        "asset_path": ASSET_REL,
        "sha256": sha256_file(asset_abs),
        "scene_name": bpy.context.scene.name,
        "collection_name": col.name,
        "root_name": ROOT_NAME,
        "object_count": len(objs),
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "camera_count": len(cameras),
        "total_verts": total_verts,
        "total_faces": total_faces,
        "leaked_objects": leaked,
        "bad_visible_lights": bad_lights,
        "packed_images": packed_images,
        "external_images": external_images,
        "external_fonts": external_fonts,
        "external_libs": external_libs,
        "local_bounds": {
            "x": [round(mn.x, 4), round(mx.x, 4)],
            "y": [round(mn.y, 4), round(mx.y, 4)],
            "z": [round(mn.z, 4), round(mx.z, 4)],
        },
        "sat_diff_material_overlaps": len(diff_overlaps),
        "sat_same_material_overlaps": len(same_overlaps),
        "diff_overlap_samples": diff_overlaps[:25],
        "same_overlap_samples": same_overlaps[:25],
        "exterior_glazing_tris_checked": len(ext_glass_tris),
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:25],
    }
    return summary, diff_overlaps, same_overlaps


def set_nishita_world(sc, sun_elev_deg=36.0, sun_rot_deg=155.0, strength=0.16, exposure=0.0):
    if sc.world is None:
        sc.world = bpy.data.worlds.new("PBP_ReviewWorld")
    w = sc.world
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_rot_deg)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.exposure = exposure


def setup_cycles(sc, samples=24, res_x=960, res_y=640):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.045
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'


def add_temp_ground(sc):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=90.0)
    me = bpy.data.meshes.new("_tmp_ground")
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("_tmp_ground", me)
    ob.location = (0.0, 0.0, -0.015)
    m = bpy.data.materials.new("_tmp_grass")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.21, 0.09, 1.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
    me.materials.append(m)
    sc.collection.objects.link(ob)
    return ob


def render_view(sc, cam, fp, pos_uvz, tgt_uvz, lens=32.0, ortho_scale=None):
    p = uvz_to_local(*pos_uvz)
    t = uvz_to_local(*tgt_uvz)
    cam.location = p
    cam.rotation_euler = (t - p).normalized().to_track_quat('-Z', 'Y').to_euler()
    if ortho_scale is not None:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = 'PERSP'
        cam.data.lens = lens
    sc.render.filepath = fp
    bpy.ops.render.render(write_still=True)


def main():
    rev, samples, audit_only, skip_audit, only = parse_args()
    asset_abs = os.path.abspath(ASSET_REL)
    rev_dir = os.path.abspath(os.path.join(BASE_DIR, rev))
    ext_dir = os.path.join(rev_dir, "renders_exterior")
    int_dir = os.path.join(rev_dir, "renders_interior")
    os.makedirs(ext_dir, exist_ok=True)
    os.makedirs(int_dir, exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=asset_abs)
    sc = bpy.context.scene
    col = bpy.data.collections.get(COL_NAME)
    if col is None:
        raise RuntimeError(f"Missing required collection {COL_NAME}")

    if not skip_audit:
        summary, diff_ov, same_ov = run_reopen_audit(col, asset_abs)
        with open(os.path.join(rev_dir, "reopen_verification.json"), "w") as f:
            json.dump(summary, f, indent=2)
        print(f"[PBP AUDIT] Objs={summary['object_count']} Meshes={summary['mesh_count']} Lights={summary['light_count']} "
              f"Verts={summary['total_verts']} Faces={summary['total_faces']} "
              f"BadLights={len(summary['bad_visible_lights'])} ExtImgs={len(summary['external_images'])} "
              f"SAT_Diff={summary['sat_diff_material_overlaps']} SAT_Same={summary['sat_same_material_overlaps']} "
              f"BlockedGlass={summary['blocked_glazing_count']}/{summary['exterior_glazing_tris_checked']}")
        for tag, lst in (("DIFF_SAT", diff_ov), ("SAME_SAT", same_ov)):
            grp = defaultdict(list)
            for ov in lst:
                grp[(ov["obj_a"], ov["mat_a"], ov["obj_b"], ov["mat_b"])].append(ov)
            for k, items in sorted(grp.items(), key=lambda kv: -len(kv[1]))[:15]:
                print(f"  {tag} [{len(items):3d}x] {k[0]}.{k[1]} <-> {k[2]}.{k[3]} | d={items[0]['dist_mm']}mm uvz={items[0]['uvz']} n={items[0]['normal']}")
        for bg in summary["blocked_glazing_samples"][:10]:
            print("  BLOCKED_GLASS:", bg)
    if audit_only:
        return

    setup_cycles(sc, samples=samples, res_x=960, res_y=640)
    cam_d = bpy.data.cameras.new("_tmp_cam")
    cam_d.clip_start = 0.08
    cam_d.clip_end = 250.0
    cam = bpy.data.objects.new("_tmp_cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    # 1. EXTERIOR RENDERS (Neutral Physical Daylight: MULTIPLE_SCATTERING, bg=0.16, AgX exposure=0.0!)
    gnd = add_temp_ground(sc)
    ext_views = [
        ("ext_01_south_front_state_st",    (-2.0, -44.0, 5.2), (-2.0, -18.0, 5.6), 34.0, 38.0, 145.0),
        ("ext_02_sw_hero_portico_matched", (-28.0, -37.0, 4.2), (-3.5, -14.0, 5.5), 32.0, 36.0, 138.0),
        ("ext_03_south_portico_closeup",   (-8.5, -28.5, 2.2), (-2.3, -18.2, 3.8), 28.0, 35.0, 142.0),
        ("ext_04_se_oblique_courtyard",    (26.0, -34.0, 5.5), (3.0, -6.0, 5.5),   32.0, 38.0, 215.0),
        ("ext_05_west_russell_veranda",    (-36.0, -4.5, 4.8), (-10.8, -4.5, 5.4), 32.0, 35.0, 118.0),
        ("ext_06_nw_oblique_sunroom",      (-29.0, 31.0, 5.0), (-2.0, 10.0, 5.2),  32.0, 36.0, 62.0),
        ("ext_07_north_rear_sunroom",      (2.0, 39.0, 5.0),   (2.0, 13.8, 5.2),   32.0, 38.0, 30.0),
        ("ext_08_east_facade_parking",     (40.0, 4.0, 5.5),   (15.8, 5.0, 5.5),   34.0, 36.0, 250.0),
        ("ext_09_sw_monument_sign_close",  (-14.2, -25.6, 1.3),(-10.2, -21.4, 0.7),40.0, 38.0, 135.0),
        ("ext_10_roof_aerial_ortho",       (2.0, -2.0, 56.0),  (2.0, -2.0, 11.5),  None, 48.0, 148.0),
    ]
    for vn, pos, tgt, lens, elev, srot in ext_views:
        if only and vn not in only:
            continue
        set_nishita_world(sc, sun_elev_deg=elev, sun_rot_deg=srot, strength=0.16, exposure=0.0)
        if lens is None:
            render_view(sc, cam, os.path.join(ext_dir, f"{vn}.png"), pos, tgt, ortho_scale=58.0)
        else:
            render_view(sc, cam, os.path.join(ext_dir, f"{vn}.png"), pos, tgt, lens=lens)
    bpy.data.objects.remove(gnd, do_unlink=True)

    # 2. INTERIOR EYE-LEVEL RENDERS (100% Native Illumination — Zero Added Review Lights!)
    set_nishita_world(sc, sun_elev_deg=36.0, sun_rot_deg=142.0, strength=0.14, exposure=0.0)
    int_views = [
        ("int_01_f1_grand_foyer_stair",    (-3.20, -17.10, 2.05), (-0.80, -10.80, 1.85), 21.0),
        ("int_02_f1_formal_parlor_piano",  (-5.20, -17.10, 2.00), (-8.50, -12.60, 1.65), 22.0),
        ("int_03_f1_library_alcove",       (0.80, -16.80, 2.00),  (4.40, -12.40, 1.65),  22.0),
        ("int_04_f1_veranda_lounge",       (-9.60, -9.80, 2.00),  (-2.80, -3.50, 1.65),  21.0),
        ("int_05_f1_dining_sunroom",       (-9.20, 2.00, 2.05),   (-1.20, 14.50, 1.65),  21.0),
        ("int_06_f1_commercial_kitchen",   (4.50, 12.60, 2.05),   (11.50, 7.60, 1.45),   21.0),
        ("int_07_f1_director_suite",       (8.60, 1.50, 2.00),    (13.80, 5.60, 1.50),   22.0),
        ("int_08_f2_sister_suite",         (-5.20, -17.00, 5.60), (-8.50, -13.20, 5.10), 22.0),
        ("int_09_f2_community_bathroom",   (6.70, 7.65, 5.65),    (6.35, 11.75, 5.00),   20.0),
        ("int_10_f3_cold_dorm",            (-4.20, -16.80, 8.85), (-6.00, -3.50, 8.20),  20.0),
        ("int_11_bsm_chapter_hall",        (3.80, -12.20, -1.00), (-3.50, -16.80, -1.40),21.0),
        ("int_12_bsm_laundry_study",       (4.40, 2.20, -0.95),   (12.20, 7.50, -1.45),  21.0),
        # Independent verifier-2 review_r01 probe verification views:
        ("int_13_probe_f2_portico_lounge", (-2.28, -11.90, 5.60), (-2.28, -17.60, 5.20), 22.0),
        ("int_14_probe_f3_ne_suite",       (11.90, 8.10, 8.85),   (14.50, 14.50, 8.40),  21.0),
        ("int_15_probe_bsm_laundry_door",  (7.20, 4.20, -1.00),   (10.50, 10.50, -1.35), 22.0),
    ]
    for vn, pos, tgt, lens in int_views:
        if only and vn not in only:
            continue
        render_view(sc, cam, os.path.join(int_dir, f"{vn}.png"), pos, tgt, lens=lens)

    # 3. ORTHOGRAPHIC FLOOR-PLAN CUTAWAYS (Basement, F1, F2, F3!)
    set_nishita_world(sc, sun_elev_deg=55.0, sun_rot_deg=135.0, strength=0.20, exposure=0.0)
    for cname, z_cut in (("cutaway_bsm", -0.25), ("cutaway_f1", 3.30), ("cutaway_f2", 6.55), ("cutaway_f3", 9.55)):
        if only and cname not in only:
            continue
        cam.location = uvz_to_local(2.2, -1.0, z_cut + 20.0)
        cam.rotation_euler = (0.0, 0.0, THETA)
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = 56.0
        cam.data.clip_start = 20.0
        sc.render.filepath = os.path.join(int_dir, f"{cname}.png")
        bpy.ops.render.render(write_still=True)
    cam.data.clip_start = 0.08
    print(f"[PBP RENDER] Complete in {rev_dir}")


if __name__ == "__main__":
    main()
