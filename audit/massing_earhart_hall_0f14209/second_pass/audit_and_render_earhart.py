"""Strict Fresh-Open Geometry/SAT Audit & Cycles CPU Review Renderer for Rank 165: Earhart Hall (ERHT)."""
import argparse
import hashlib
import json
import math
import os
import sys

import bpy
from mathutils import Vector

BUILDING_ID = "massing_earhart_hall_0f14209"
BLEND_PATH = os.path.join("modular", "buildings", f"{BUILDING_ID}.blend")
BASE_DIR = os.path.join("audit", BUILDING_ID, "second_pass")

CX = -954.5015
CY = -174.3745
THETA = math.radians(-0.103)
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
        if ob.name != "ERHT_Ext_Glazing":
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
                if hit and hob and hob.name != "ERHT_Ext_Glazing":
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
        "blocked_samples": blocked_hits[:20],
    }
    os.makedirs(rev_dir, exist_ok=True)
    out_json = os.path.join(rev_dir, "fresh_open_check.json")
    with open(out_json, "w") as f:
        json.dump(res, f, indent=2)
    print(json.dumps(res, indent=2))
    return res


def setup_render(scene, samples=32, rx=1280, ry=800):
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
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = rx
    scene.render.resolution_y = ry
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0


def set_sun(scene, elev_deg=36.0, az_deg=148.0, strength=0.18):
    w = scene.world
    if not w:
        w = bpy.data.worlds.new("RenderWorld")
        scene.world = w
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "SINGLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(elev_deg)
    sky.sun_rotation = math.radians(az_deg)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def render_cam(scene, out_path, loc_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
    cd = bpy.data.cameras.new("TempCam")
    cd.lens = lens
    cd.clip_start = 0.1
    cd.clip_end = 1000.0
    if ortho_scale is not None:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_scale
    co = bpy.data.objects.new("TempCam", cd)
    scene.collection.objects.link(co)
    p_loc = w_pt(*loc_uvz)
    p_tgt = w_pt(*tgt_uvz)
    co.location = p_loc
    co.rotation_euler = (p_tgt - p_loc).to_track_quat("-Z", "Y").to_euler()
    scene.camera = co
    scene.render.filepath = os.path.abspath(out_path)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co, do_unlink=True)
    bpy.data.cameras.remove(cd, do_unlink=True)
    print(f"  [RENDERED] {out_path}")


def render_exterior_set(rev_dir: str, samples=28, only_prefix=None):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
    scene = bpy.context.scene
    setup_render(scene, samples=samples, rx=1280, ry=800)
    out_dir = os.path.join(rev_dir, "renders_exterior")
    os.makedirs(out_dir, exist_ok=True)

    # Add temporary surrounding context ground apron (never saved to .blend!)
    bpy.ops.mesh.primitive_plane_add(size=420.0, location=w_pt(0, 0, -0.16))
    g = bpy.context.active_object
    gm = bpy.data.materials.new("TempContextGround"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.24, 0.25, 0.23, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    g.data.materials.append(gm)

    views = [
        ("ext_01_south_hero_elevation.png",       (  0.0,-124.0, 14.0), (  0.0, -14.0,  9.8), 32.0, None, 38, 150),
        ("ext_02_sw_oblique_courtyard_hero.png",  (-72.0, -82.0, 15.0), ( -4.0,  -8.0,  9.5), 30.0, None, 38, 138),
        ("ext_03_se_oblique_first_st_hero.png",   ( 74.0, -78.0, 13.0), (  6.0,  -8.0,  9.5), 30.0, None, 36, 215),
        ("ext_04_dining_entry_statue_closeup.png",(-17.8, -42.5,  2.6), (-15.4, -25.5,  2.8), 32.0, None, 36, 150),
        ("ext_05_se_colonnade_portico_closeup.png",( 26.0, -48.0,  3.2), (  8.0, -23.0,  4.2), 30.0, None, 36, 210),
        ("ext_06_west_macarthur_elevation.png",   (-128.0,  0.0, 14.5), (-36.0,   0.0, 10.5), 34.0, None, 36, 100),
        ("ext_07_east_earhartdr_elevation.png",   ( 128.0,  0.0, 14.5), ( 36.0,   0.0, 10.5), 34.0, None, 36, 255),
        ("ext_08_nw_oblique_service_wing.png",    (-76.0,  80.0, 16.0), ( -4.0,   8.0,  9.5), 30.0, None, 36,  45),
        ("ext_09_ne_oblique_loading_dock.png",    ( 72.0,  82.0, 16.0), (  4.0,  10.0,  8.5), 30.0, None, 36, 315),
        ("ext_10_north_loading_dock_closeup.png", (  2.0,  62.0,  6.5), (  0.0,  22.0,  4.0), 30.0, None, 38, 340),
        ("ext_11_aerial_sw_oblique.png",          (-78.0, -86.0, 64.0), (  0.0,  -2.0,  8.0), 34.0, None, 40, 145),
        ("ext_12_aerial_roof_top.png",            (  0.0,   0.0, 130.0), ( 0.0,   0.0,  0.0), 35.0, 132.0, 44, 155),
    ]
    for fn, loc, tgt, lens, ortho, elev, az in views:
        if only_prefix and not any(fn.startswith(p) for p in only_prefix):
            continue
        set_sun(scene, elev_deg=elev, az_deg=az, strength=0.18)
        render_cam(scene, os.path.join(out_dir, fn), loc, tgt, lens=lens, ortho_scale=ortho)


def render_interior_set(rev_dir: str, samples=32, only_prefix=None):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
    scene = bpy.context.scene
    setup_render(scene, samples=samples, rx=1280, ry=800)
    set_sun(scene, elev_deg=34.0, az_deg=155.0, strength=0.16)
    out_dir = os.path.join(rev_dir, "renders_interior")
    os.makedirs(out_dir, exist_ok=True)

    int_views = [
        ("int_01_f1_main_lobby_front_desk.png",     (-21.2, -17.6, 1.68), (-25.5,  -9.8, 1.48), 22.0),
        ("int_02_f1_dining_entry_onthego.png",      (-12.6, -16.8, 1.70), (-16.8, -23.5, 1.35), 22.0),
        ("int_03_f1_dining_mongolian_stations.png", ( -4.2, -12.6, 1.75), ( -9.2,  -4.6, 1.50), 21.0),
        ("int_04_f1_dining_italian_grill_salad.png",( -1.5, -13.2, 1.75), (  6.5,  -3.5, 1.50), 21.0),
        ("int_05_f1_dining_colonnade_seating.png",  (-10.5, -20.5, 1.65), (  8.5, -17.8, 1.25), 22.0),
        ("int_06_f2_grand_piano_lounge.png",        ( -6.8, -21.8, 4.95), (-14.5, -17.2, 4.45), 21.0),
        ("int_07_f2_study_hub_kitchenette.png",     (  6.8, -21.8, 4.95), ( 15.8, -14.8, 4.45), 21.0),
        ("int_08_f1_commercial_kitchen_dock.png",   (-14.5,   4.8, 1.85), (  6.0,  12.5, 1.35), 22.0),
        ("int_09_f1_itasca_rec_lounge.png",         ( 19.8, -17.2, 1.68), ( 26.2, -11.4, 1.20), 21.0),
        ("int_10_f5_standard_double_dorm_room.png", (-38.7, -16.5,11.68), (-41.8, -18.1,11.08), 19.0),
        ("int_11_f5_corridor_study_lounge.png",     (-36.9,   3.3,11.82), (-34.4,   9.6,11.42), 20.0),
        ("int_12_f5_community_restroom_showers.png",(-34.8,  -5.6,11.82), (-32.4, -12.0,11.20), 20.0),
        ("int_13_f5_west_stairwell_tower.png",      (-39.2, -23.0,12.55), (-41.2, -28.0,11.65), 18.0),
        ("int_14_f1_central_laundry_room.png",      ( 21.0,  -6.8, 1.68), ( 26.8,  -0.8, 1.15), 21.0),
    ]
    for fn, loc, tgt, lens in int_views:
        if only_prefix and not any(fn.startswith(p) for p in only_prefix):
            continue
        render_cam(scene, os.path.join(out_dir, fn), loc, tgt, lens=lens)


def render_cutaway_set(rev_dir: str, samples=22):
    out_dir = os.path.join(rev_dir, "renders_interior")
    os.makedirs(out_dir, exist_ok=True)
    cutaways = [
        ("cutaway_f1_commons_dining.png", 2.75, (0.0, -4.0, 72.0), (0.0, -2.0, 0.0), 96.0),
        ("cutaway_f2_overlook_lounge.png", 5.65, (0.0, -21.5, 62.0), (0.0, -21.5, 3.3), 88.0),
        ("cutaway_f5_residential_towers.png", 12.40, (0.0, 0.0, 84.0), (0.0, 0.0, 10.3), 102.0),
    ]
    for fn, z_cut, loc, tgt, osc in cutaways:
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
        sc = bpy.context.scene
        setup_render(sc, samples=samples, rx=1280, ry=920)
        set_sun(sc, elev_deg=58.0, az_deg=155.0, strength=0.22 if "f2" in fn else 0.30)
        import bmesh
        for ob in list(sc.objects):
            if ob.type != "MESH" or ob.name == "ERHT_Courtyard_Landscape":
                continue
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(CX, CY, z_cut), plane_no=(0, 0, 1), clear_outer=True)
            bm.to_mesh(ob.data)
            bm.free()
        render_cam(sc, os.path.join(out_dir, fn), loc, tgt, ortho_scale=osc)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--mode", choices=["all", "audit", "ext", "int", "cut"], default="all")
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--only", nargs="*", default=None)
    args = ap.parse_args(argv)
    rev_dir = os.path.join(BASE_DIR, args.rev)
    os.makedirs(rev_dir, exist_ok=True)
    if args.mode in ("all", "audit"):
        run_strict_audit(rev_dir)
    if args.mode in ("all", "ext"):
        render_exterior_set(rev_dir, samples=args.samples, only_prefix=args.only)
    if args.mode in ("all", "int"):
        render_interior_set(rev_dir, samples=args.samples, only_prefix=args.only)
    if args.mode in ("all", "cut"):
        render_cutaway_set(rev_dir, samples=max(18, args.samples - 2))


if __name__ == "__main__":
    main()
