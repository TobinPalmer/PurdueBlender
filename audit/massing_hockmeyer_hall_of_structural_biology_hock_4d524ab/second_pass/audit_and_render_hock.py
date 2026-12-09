"""Strict Fresh-Open Geometry/SAT Audit & Cycles CPU Review Renderer for Rank 153: Hockmeyer Hall (HOCK)."""
import argparse
import hashlib
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

BUILDING_ID = "massing_hockmeyer_hall_of_structural_biology_hock_4d524ab"
BLEND_PATH = os.path.join("modular", "buildings", f"{BUILDING_ID}.blend")
BASE_DIR = os.path.join("audit", BUILDING_ID, "second_pass")

CX = -635.9855
CY = -687.8624
THETA = math.radians(7.40)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def w_pt(u: float, v: float, z: float) -> Vector:
    return Vector((CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z))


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


def run_strict_audit(rev_dir: str):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
    scene = bpy.context.scene
    coll = bpy.data.collections.get(f"Asset_{BUILDING_ID}")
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
    diff_hits = []
    same_hits = []
    DIST_TOL = 0.0062
    AREA_TOL = 0.005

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
                clipped = clip_poly_2d(p2a, p2b)
                area = poly_area_2d(clipped)
                if area >= AREA_TOL:
                    # Convert center back to local HOCK (u, v, z) for instant debugging!
                    dx, dy = fa[4].x - CX, fa[4].y - CY
                    lu = dx * COS_T + dy * SIN_T
                    lv = -dx * SIN_T + dy * COS_T
                    rec = {
                        "mat_a": fa[1], "mat_b": fb[1], "obj_a": fa[0], "obj_b": fb[0],
                        "local_uvz": [round(lu, 3), round(lv, 3), round(fa[4].z, 3)],
                        "plane_dist": round(pd, 5), "area_m2": round(area, 5),
                    }
                    if fa[1] != fb[1]:
                        diff_hits.append(rec)
                    else:
                        same_hits.append(rec)

    deps = bpy.context.evaluated_depsgraph_get()
    glass_checked = 0
    blocked_hits = []
    for ob in meshes:
        if ob.name != "HOCK_Ext_Glazing":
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
                if hit and hob and hob.name != "HOCK_Ext_Glazing":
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

    sha = hashlib.sha256(open(os.path.abspath(BLEND_PATH), "rb").read()).hexdigest()
    mn = [round(min(p[i] for p in all_pts), 4) for i in range(3)]
    mx = [round(max(p[i] for p in all_pts), 4) for i in range(3)]
    res = {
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
        "diff_samples": diff_hits[:20],
        "same_samples": same_hits[:20],
        "glass_faces_checked": glass_checked,
        "blocked_glass_count": len(blocked_hits),
        "blocked_samples": blocked_hits[:15],
    }
    os.makedirs(rev_dir, exist_ok=True)
    json.dump(res, open(os.path.join(rev_dir, "fresh_open_check.json"), "w"), indent=2)
    json.dump(res, open(os.path.join(rev_dir, "self_audit.json"), "w"), indent=2)
    print("SELF_AUDIT:", json.dumps({k: v for k, v in res.items() if "samples" not in k}))
    if diff_hits:
        print("DIFF_SAMPLES:", json.dumps(diff_hits[:15], indent=2))
    if same_hits:
        print("SAME_SAMPLES:", json.dumps(same_hits[:15], indent=2))
    if blocked_hits:
        print("BLOCKED_GLASS:", json.dumps(blocked_hits[:15], indent=2))
    return res


def setup_cycles(samples: int, res_x: int = 1280, res_y: int = 800, exposure: float = 0.0, sun_el: float = 36.0, sun_az: float = 212.0):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.025
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 8
    sc.cycles.transparent_max_bounces = 8
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = exposure

    world = bpy.data.worlds.new("AuditSky")
    sc.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_intensity = 0.40
    sky.sun_elevation = math.radians(sun_el)
    sky.sun_rotation = math.radians(sun_az)
    bg.inputs["Strength"].default_value = 0.14
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_ground_plane():
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=260.0)
    me = bpy.data.meshes.new("AuditGround")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("AuditGround", me)
    ob.location = (CX, CY, -0.19)
    bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new("AuditGroundMat")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.22, 0.09, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(m)


def render_cam(cam_obj, loc: Vector, tgt: Vector, out_path: str, lens: float = 28.0, ortho_scale: float = None):
    cam_obj.location = loc
    direction = (tgt - loc).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.08
    cam_obj.data.clip_end = 600.0
    bpy.context.scene.render.filepath = os.path.abspath(out_path)
    bpy.ops.render.render(write_still=True)


def render_exteriors(rev_dir: str, samples: int, only=None):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
    setup_cycles(samples, 1280, 800, exposure=-0.20, sun_el=36.0, sun_az=215.0)
    add_ground_plane()
    cd = bpy.data.cameras.new("CamExt")
    cam = bpy.data.objects.new("CamExt", cd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam

    out_dir = os.path.join(rev_dir, "renders_exterior")
    os.makedirs(out_dir, exist_ok=True)
    views = [
        ("ext_01_north_courtyard_hero.png",     w_pt(-11.0, 44.0, 4.5),   w_pt(4.0, 14.0, 8.0),    26.0),
        ("ext_02_nw_cantilever_prow.png",       w_pt(-46.0, 32.0, 5.5),   w_pt(-14.0, 8.0, 8.5),   28.0),
        ("ext_03_west_curved_jischke.png",      w_pt(-54.0, -8.0, 6.0),   w_pt(-12.0, -6.0, 9.0),  26.0),
        ("ext_04_sw_roundabout_hero.png",       w_pt(-42.0, -48.0, 6.0),  w_pt(-4.0, -14.0, 9.5),  26.0),
        ("ext_05_south_elevation.png",          w_pt(5.0, -66.0, 6.5),    w_pt(4.0, -24.0, 9.5),   28.0),
        ("ext_06_se_oblique_east.png",          w_pt(52.0, -44.0, 7.0),   w_pt(14.0, -10.0, 9.5),  26.0),
        ("ext_07_ne_harrison_nmr_wing.png",     w_pt(44.0, 48.0, 6.5),    w_pt(12.0, 16.0, 7.5),   28.0),
        ("ext_08_north_courtyard_closeup.png",  w_pt(-3.5, 24.5, 2.8),    w_pt(6.2, 16.5, 5.2),    22.0),
        ("ext_09_aerial_nw_oblique.png",        w_pt(-58.0, 48.0, 46.0),  w_pt(-2.0, 0.0, 7.0),    30.0),
        ("ext_10_aerial_roof_top.png",          w_pt(0.0, -8.0, 92.0),    w_pt(0.0, -2.0, 10.0),   32.0),
    ]
    for fn, loc, tgt, lens in views:
        if only and fn not in only:
            continue
        render_cam(cam, loc, tgt, os.path.join(out_dir, fn), lens=lens)


def render_interiors(rev_dir: str, samples: int, only=None, part: str = "all"):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
    setup_cycles(samples, 1280, 800, exposure=0.05, sun_el=34.0, sun_az=215.0)
    add_ground_plane()
    cd = bpy.data.cameras.new("CamInt")
    cam = bpy.data.objects.new("CamInt", cd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam

    out_dir = os.path.join(rev_dir, "renders_interior")
    os.makedirs(out_dir, exist_ok=True)
    views = [
        ("int_01_l1_north_atrium_lobby.png",       w_pt(0.8, 10.2, 2.0),    w_pt(0.2, 1.4, 2.5),     18.0),
        ("int_02_l1_nmr_800mhz_cryoem_suite.png",  w_pt(8.2, 16.2, 2.2),    w_pt(15.2, 24.8, 2.1),   19.0),
        ("int_03_l1_west_seminar_compbio.png",     w_pt(-11.2, -16.2, 2.0), w_pt(-3.5, -7.8, 1.5),   20.0),
        ("int_04_l1_se_xray_wet_lab.png",          w_pt(8.6, -28.0, 2.1),   w_pt(15.8, -16.0, 1.5),  20.0),
        ("int_05_l1_ada_restroom.png",             w_pt(-0.3, -25.8, 1.85), w_pt(4.6, -29.0, 1.35),  17.0),
        ("int_06_l1_central_spine_elevators.png",  w_pt(-0.6, -23.6, 2.0),  w_pt(3.4, -12.0, 1.65),  19.0),
        ("int_07_l2_atrium_overlook.png",          w_pt(-0.8, -0.3, 6.7),   w_pt(2.4, 8.6, 5.4),     19.0),
        ("int_08_l2_nw_prow_conference.png",       w_pt(-11.2, 17.5, 6.7),  w_pt(-15.2, 10.6, 6.2),  19.0),
        ("int_09_l2_curved_west_wet_lab.png",      w_pt(-11.4, -17.0, 6.8), w_pt(-4.8, -6.5, 6.2),   20.0),
        ("int_10_l2_se_faculty_office.png",        w_pt(11.8, -21.0, 6.7),  w_pt(17.6, -18.2, 6.2),  19.0),
        ("int_11_l3_nw_prow_boardroom.png",        w_pt(-11.2, 17.6, 11.7), w_pt(-15.2, 10.6, 11.2), 19.0),
        ("int_12_sw_glazed_stairwell.png",         w_pt(-8.6, -26.8, 7.6),  w_pt(-3.0, -21.2, 4.6),  18.0),
    ]
    if part in ("all", "int"):
        for fn, loc, tgt, lens in views:
            if only and fn not in only:
                continue
            render_cam(cam, loc, tgt, os.path.join(out_dir, fn), lens=lens)

    if part in ("all", "cut"):
        cutaways = [
            ("cutaway_l1.png", 3.60),
            ("cutaway_l2.png", 8.55),
            ("cutaway_l3.png", 13.50),
        ]
        for fn, z_cut in cutaways:
            if only and fn not in only:
                continue
            bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
            setup_cycles(max(10, samples - 4), 1200, 900, exposure=0.05, sun_el=68.0, sun_az=180.0)
            for ob in list(bpy.data.objects):
                if ob.type != "MESH":
                    continue
                bm = bmesh.new()
                bm.from_mesh(ob.data)
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                       plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0), clear_outer=True)
                bm.to_mesh(ob.data)
                bm.free()
            cd2 = bpy.data.cameras.new("CamCut")
            cam2 = bpy.data.objects.new("CamCut", cd2)
            bpy.context.scene.collection.objects.link(cam2)
            bpy.context.scene.camera = cam2
            render_cam(cam2, w_pt(0.0, 0.0, z_cut + 60.0), w_pt(0.0, 0.0, z_cut - 2.0),
                       os.path.join(out_dir, fn), ortho_scale=76.0)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--mode", choices=["audit", "ext", "int", "cut", "all"], default="all")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--only", default="")
    args = ap.parse_args(argv)
    rev_dir = os.path.join(BASE_DIR, args.rev)
    only = set(x.strip() for x in args.only.split(",") if x.strip()) if args.only else None

    if args.mode in ("audit", "all"):
        run_strict_audit(rev_dir)
    if args.mode in ("ext", "all"):
        render_exteriors(rev_dir, args.samples, only=only)
    if args.mode in ("int", "cut", "all"):
        render_interiors(rev_dir, args.samples, only=only, part=args.mode)


if __name__ == "__main__":
    main()
