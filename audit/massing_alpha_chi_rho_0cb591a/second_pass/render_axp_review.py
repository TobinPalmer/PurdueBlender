"""
Reopen Verifier + Exact Sweep-Line SAT/Glazing Auditor + 25-View Cycles Review Renderer
Alpha Chi Rho Fraternity — Alpha Phi Chapter (massing_alpha_chi_rho_0cb591a, 27 N. Russell St.)
"""
import hashlib
import json
import math
import os
import sys
import bpy
from mathutils import Vector

ASSET_ID = "massing_alpha_chi_rho_0cb591a"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ASSET_PATH = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")

OX, OY = -490.0, -260.0
THETA = -0.006990
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

def uv_to_world(u, v, z):
    return (OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z)

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / den
        return (p1[0] + t * dx1, p1[1] + t * dy1)
    out = list(subject)
    for i in range(len(clip)):
        if not out:
            return []
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        inp = out
        out = []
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
    return 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))))

def ensure_ccw_2d(pts):
    s = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if s >= 0 else list(reversed(pts))

def audit_coplanar_sat(mesh_objs, max_dist=0.0065, min_area=0.005):
    """Exact sorted sweep-line Sutherland-Hodgman 2D-clipped SAT @ <= 6.5 mm (incl. intra-object pairs!)."""
    groups = {}
    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "NONE" for m in me.materials]
        verts_w = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            if p.area < min_area:
                continue
            mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            if "Glass" in mat or "Glazing" in mat:
                continue
            n = (nm @ p.normal).normalized()
            nk = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            pts = [verts_w[vi] for vi in p.vertices]
            c_w = sum(pts, Vector((0, 0, 0))) / len(pts)
            d = n.dot(c_w - Vector((OX, OY, 0.0)))
            up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
            ex = n.cross(up).normalized()
            ey = n.cross(ex).normalized()
            p2 = ensure_ccw_2d([((q - Vector((OX, OY, 0.0))).dot(ex), (q - Vector((OX, OY, 0.0))).dot(ey)) for q in pts])
            xs = [q[0] for q in p2]; ys = [q[1] for q in p2]
            groups.setdefault(nk, []).append((d, min(xs), max(xs), min(ys), max(ys), p2, mat, obj.name, c_w, n))

    diff_hits = []
    same_hits = []
    diff_pairs = {}
    same_pairs = {}
    for nk, items in groups.items():
        items.sort(key=lambda r: r[0])
        m = len(items)
        for i in range(m):
            di, xi0, xi1, yi0, yi1, p2i, mi, oi, ci, ni = items[i]
            for j in range(i + 1, m):
                dj, xj0, xj1, yj0, yj1, p2j, mj, oj, cj, nj = items[j]
                if dj - di > max_dist + 0.02:
                    break
                if xi1 <= xj0 + 1e-4 or xj1 <= xi0 + 1e-4 or yi1 <= yj0 + 1e-4 or yj1 <= yi0 + 1e-4:
                    continue
                if ni.dot(nj) < 0.998:
                    continue
                dist_real = max(abs((cj - ci).dot(ni)), abs((ci - cj).dot(nj)))
                if dist_real > max_dist:
                    continue
                inter = clip_poly_2d(p2i, p2j)
                if len(inter) >= 3:
                    a = poly_area_2d(inter)
                    if a >= min_area:
                        rec = {
                            "pair": sorted([mi, mj]),
                            "objs": [oi, oj],
                            "area_m2": round(a, 4),
                            "plane_delta_mm": round(dist_real * 1000.0, 2),
                            "sample_pt": [round(ci.x, 3), round(ci.y, 3), round(ci.z, 3)],
                            "normal": [round(ni.x, 2), round(ni.y, 2), round(ni.z, 2)],
                        }
                        if mi != mj:
                            diff_hits.append(rec)
                            pk = f"{rec['pair'][0]} <-> {rec['pair'][1]}"
                            diff_pairs[pk] = diff_pairs.get(pk, 0) + 1
                        else:
                            same_hits.append(rec)
                            pk = f"{mi} ({oi} <-> {oj})"
                            same_pairs[pk] = same_pairs.get(pk, 0) + 1
    return diff_hits, diff_pairs, same_hits, same_pairs

def audit_glazing(scene, mesh_objs):
    dg = bpy.context.evaluated_depsgraph_get()
    glass_objs = [o for o in mesh_objs if any(m and ("Glass" in m.name) for m in o.data.materials)]
    opaque_objs = [o for o in mesh_objs if o not in glass_objs]
    for go in glass_objs:
        go.hide_viewport = True
    dg.update()
    checked = 0
    blocked = []
    for go in glass_objs:
        mw = go.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = go.data
        for p in me.polygons:
            m = me.materials[p.material_index] if p.material_index < len(me.materials) else None
            if not m or "Glass" not in m.name or p.area < 0.18:
                continue
            c = mw @ p.center
            n = (nm @ p.normal).normalized()
            if abs(n.z) > 0.35:
                continue
            # Only exterior panes (skip interior bathroom glass shower doors!)
            u_loc = (c.x - OX) * COS_T + (c.y - OY) * SIN_T
            v_loc = -(c.x - OX) * SIN_T + (c.y - OY) * COS_T
            if -5.0 < u_loc < 2.0 and -1.8 < v_loc < 3.6 and c.z > 3.5:
                continue
            checked += 1
            hit_in, loc_in, _, _, obj_in, _ = scene.ray_cast(dg, c - n * 0.06, -n, distance=0.40)
            if hit_in and obj_in in opaque_objs:
                d_in = (loc_in - c).length
                if d_in < 0.36:
                    blocked.append({"center": [round(c.x, 2), round(c.y, 2), round(c.z, 2)], "hit_obj": obj_in.name, "dist": round(d_in, 3)})
    for go in glass_objs:
        go.hide_viewport = False
    dg.update()
    return checked, blocked

def setup_world_and_cycles(scene, samples=32, res_x=960, res_y=640):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("Audit_World")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(125.0)
    bg.inputs["Strength"].default_value = 0.16
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = 0.0
    return sky, bg

def point_camera(cam_obj, loc_uvz, tgt_uvz, lens=32.0, ortho_scale=None):
    loc = Vector(uv_to_world(*loc_uvz))
    tgt = Vector(uv_to_world(*tgt_uvz))
    cam_obj.location = loc
    direction = (tgt - loc).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens

def main():
    rev = "revision_r01"
    audit_only = False
    only_views = None
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--") + 1:]
        if args:
            rev = args[0]
        if "--audit-only" in args:
            audit_only = True
        if "--views" in args:
            only_views = set(args[args.index("--views") + 1].split(","))

    out_dir = os.path.abspath(f"audit/{ASSET_ID}/second_pass/{rev}")
    ext_dir = os.path.join(out_dir, "renders")
    int_dir = os.path.join(out_dir, "renders_interior")
    os.makedirs(ext_dir, exist_ok=True)
    os.makedirs(int_dir, exist_ok=True)

    asset_sha = sha256_file(ASSET_PATH)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    scene = bpy.context.scene
    col = bpy.data.collections.get(COLLECTION_NAME)
    col_objs = list(col.objects) if col else []
    stray = [o.name for o in bpy.data.objects if o not in col_objs]
    mesh_objs = [o for o in col_objs if o.type == "MESH"]
    light_objs = [o for o in col_objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy or o.visible_transmission]
    unpacked = [img.name for img in bpy.data.images if not img.packed_file]
    packed = sorted([img.name for img in bpy.data.images if img.packed_file])
    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    pts = [o.matrix_world @ Vector(c) for o in mesh_objs for c in o.bound_box]
    bmin = [round(min(p[i] for p in pts), 4) for i in range(3)]
    bmax = [round(max(p[i] for p in pts), 4) for i in range(3)]
    total_polys = sum(len(o.data.polygons) for o in mesh_objs)

    diff_hits, diff_pairs, same_hits, same_pairs = audit_coplanar_sat(mesh_objs)
    checked_gl, blocked_gl = audit_glazing(scene, mesh_objs)

    report = {
        "building_id": ASSET_ID,
        "revision": rev,
        "asset_path": f"modular/buildings/{ASSET_ID}.blend",
        "asset_sha256": asset_sha,
        "scene": scene.name,
        "collection": COLLECTION_NAME if col else None,
        "coordinate_frame": "campus_world_meters_identity",
        "object_count": len(col_objs),
        "mesh_objects": len(mesh_objs),
        "light_objects": len(light_objs),
        "total_polygons": total_polys,
        "stray_objects": stray,
        "bad_visible_lights": bad_lights,
        "unpacked_images": unpacked,
        "packed_images": packed,
        "external_libraries": ext_libs,
        "coplanar_overlap_count": len(diff_hits),
        "coplanar_overlap_pairs": diff_pairs,
        "same_mat_overlap_count": len(same_hits),
        "same_mat_overlap_pairs": same_pairs,
        "glazing_panes_checked": checked_gl,
        "blocked_glazing_count": len(blocked_gl),
        "bounds_min": bmin,
        "bounds_max": bmax,
        "size_m": [round(bmax[i] - bmin[i], 3) for i in range(3)],
        "blender": bpy.app.version_string,
    }
    with open(os.path.join(ext_dir, "inspection.json"), "w") as f:
        json.dump(report, f, indent=2)
    print("INSPECTION:", json.dumps(report, indent=2))
    if diff_hits:
        seen = {}
        for h in diff_hits:
            k = f"{h['pair'][0]} <-> {h['pair'][1]}"
            seen.setdefault(k, []).append(h)
        for k, hs in sorted(seen.items()):
            print(f"  DIFF_OVERLAP {k} ({len(hs)}): {hs[0]}")
    if same_hits:
        seen_s = {}
        for h in same_hits:
            k = f"{h['pair'][0]} ({h['objs'][0]} <-> {h['objs'][1]})"
            seen_s.setdefault(k, []).append(h)
        for k, hs in sorted(seen_s.items()):
            print(f"  SAME_OVERLAP {k} ({len(hs)}): {hs[0]}")
    if blocked_gl:
        for b in blocked_gl[:10]:
            print(f"  BLOCKED_GLAZING: {b}")
    if audit_only:
        return

    sky, bg = setup_world_and_cycles(scene, samples=32, res_x=960, res_y=640)
    # Add temporary ground plane for exterior renders (never saved!)
    bpy.ops.mesh.primitive_plane_add(size=180.0, location=(OX, OY, -0.01))
    gnd = bpy.context.active_object
    gnd_mat = bpy.data.materials.new("Audit_Ground")
    gnd_mat.use_nodes = True
    gnd_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.22, 0.09, 1.0)
    gnd_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
    gnd.data.materials.append(gnd_mat)

    cam_data = bpy.data.cameras.new("Audit_Cam")
    cam_obj = bpy.data.objects.new("Audit_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # --- 9 EXTERIOR VIEWS (1:1 matched to sv_01..sv_09 + Esri z20 roof ortho!) ---
    for lo in light_objs:
        lo.hide_render = not (0.6 <= lo.location.z <= 3.6)
    ext_views = [
        ("ext_01_east_front_match",    ( 36.0,  -3.0,  3.2), ( 4.0, -3.0, 5.2), 28.0, None, 122.0),
        ("ext_02_east_portico_close",  ( 26.5,   3.7,  3.0), (10.5,  3.7, 4.6), 32.0, None, 122.0),
        ("ext_03_ne_corner_match",     ( 29.0,  26.5,  3.6), ( 2.0,  1.5, 5.2), 30.0, None,  70.0),
        ("ext_04_north_first_st",      (  2.0,  29.5,  3.2), ( 1.0,  6.0, 5.0), 30.0, None,  35.0),
        ("ext_05_nw_brick_tower_match",(-29.0,  24.0,  3.6), (-8.0,  2.5, 5.5), 30.0, None, 315.0),
        ("ext_06_se_oblique_match",    ( 28.0, -31.0,  3.4), ( 4.0, -5.0, 5.2), 30.0, None, 150.0),
        ("ext_07_sw_courtyard_match",  (-16.0, -30.0,  3.4), (-3.0, -4.0, 5.2), 28.0, None, 215.0),
        ("ext_08_west_rear_tower",     (-36.0,   2.5,  5.0), (-8.0,  2.5, 5.8), 34.0, None, 265.0),
        ("ext_09_roof_aerial_ortho",   (  0.0,  -2.5, 65.0), ( 0.0, -2.5, 8.0), None, 44.0, 145.0),
        ("ext_10_portico_close_probe", ( 20.5,  -0.5,  4.0), (10.5,  4.2, 4.6), 30.0, None, 118.0),
        ("ext_11_north_detail_probe",  (  2.5,  21.5,  3.2), ( 2.5,  9.9, 3.8), 32.0, None,  35.0),
        ("ext_12_west_balconies_probe",(-21.5,  15.5,  6.2), (-11.0, 5.5, 6.2), 30.0, None, 315.0),
    ]
    for name, loc, tgt, lens, ortho, sun_rot in ext_views:
        if only_views is not None and name not in only_views:
            continue
        sky.sun_rotation = math.radians(sun_rot)
        point_camera(cam_obj, loc, tgt, lens=lens or 32.0, ortho_scale=ortho)
        if name == "ext_09_roof_aerial_ortho":
            cam_obj.rotation_euler = (0.0, 0.0, THETA)
        scene.render.filepath = os.path.abspath(os.path.join(ext_dir, f"{name}.png"))
        bpy.ops.render.render(write_still=True)

    # --- 12 EYE-LEVEL INTERIOR VIEWS (100% NATIVE ARCHITECTURAL LIGHTING ONLY!) ---
    for lo in light_objs:
        lo.hide_render = False
    gnd.hide_render = True
    bg.inputs["Strength"].default_value = 0.04
    scene.cycles.samples = 24

    int_views = [
        ("int_01_f1_grand_foyer",        ( 9.2, -1.2, 2.25), ( 3.2,  4.8, 2.00), 22.0),
        ("int_02_f1_formal_parlor",      ( 9.4,  8.8, 2.25), ( 6.0,  6.5, 1.95), 22.0),
        ("int_03_f1_dining_hall",        ( 9.2, -3.2, 2.25), ( 6.4, -15.5, 1.80), 22.0),
        ("int_04_f1_commercial_kitchen", ( 1.4,  2.2, 2.25), (-4.8,  5.6, 1.85), 22.0),
        ("int_05_f2_study_lounge",       ( 9.4, -1.2, 5.35), ( 6.4,  6.8, 4.95), 22.0),
        ("int_06_f2_community_bath",     ( 1.6, -1.3, 5.35), (-3.8,  2.4, 4.90), 20.0),
        ("int_07_f2_chapter_suite",      ( 4.6, -13.0, 5.35), ( 8.4, -15.2, 4.85), 22.0),
        ("int_08_f3_cold_air_dorm",      ( 6.6, -3.0, 8.45), ( 6.6, -15.5, 7.95), 22.0),
        ("int_09_f3_stair_landing",      ( 3.9,  0.4, 8.45), ( 3.9,  7.2, 8.15), 22.0),
        ("int_10_bsmt_billiards_rec",    ( 1.0,  0.2, -0.95), ( 8.2,  4.5, -1.45), 22.0),
        ("int_11_bsmt_chapter_hall",     ( 8.8, -4.0, -0.95), ( 6.5, -15.8, -1.25), 22.0),
        ("int_12_bsmt_laundry",          (-6.2,  5.8, -0.95), (-10.6, -1.5, -1.55), 22.0),
        ("int_13_f1_west_lounge_probe",  (-8.6, -4.2, 2.25), (-8.6,  6.5, 2.00), 22.0),
        ("int_14_f1_sw_study_probe",     ( 1.2, -0.8, 2.25), (-4.2, -4.2, 1.80), 22.0),
        ("int_15_f2_west_landing_probe", (-6.8,  3.8, 5.35), (-13.0, 3.8, 5.10), 22.0),
        ("int_16_f3_portico_lounge",     ( 9.2, -1.0, 8.45), ( 6.8,  6.8, 8.10), 22.0),
    ]
    for name, loc, tgt, lens in int_views:
        if only_views is not None and name not in only_views:
            continue
        cz = loc[2]
        z_lo = cz - 4.2 if "foyer" in name else cz - 2.2
        for lo in light_objs:
            lo.hide_render = not (z_lo <= lo.location.z <= cz + 2.2)
        point_camera(cam_obj, loc, tgt, lens=lens)
        scene.render.filepath = os.path.abspath(os.path.join(int_dir, f"{name}.png"))
        bpy.ops.render.render(write_still=True)

    # --- 4 ORTHOGRAPHIC FLOOR-PLAN CUTAWAYS (Basement, F1, F2, F3) ---
    plan_specs = [
        ("plan_00_basement", -2.45, -2.45 + 2.15),
        ("plan_01_f1",        0.65,  0.65 + 2.30),
        ("plan_02_f2",        3.75,  3.75 + 2.20),
        ("plan_03_f3",        6.85,  6.85 + 2.20),
    ]
    if any(only_views is None or p[0] in only_views for p in plan_specs):
        scene.cycles.samples = 16
        scene.render.resolution_x = 900
        scene.render.resolution_y = 900
        bg.inputs["Strength"].default_value = 0.0
        for name, z_fl, z_cut in plan_specs:
            if only_views is not None and name not in only_views:
                continue
            bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
            sc = bpy.context.scene
            setup_world_and_cycles(sc, samples=16, res_x=900, res_y=900)
            sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
            for o in list(sc.objects):
                if o.type == "LIGHT":
                    o.hide_render = not (z_fl - 0.5 <= o.location.z <= z_fl + 3.1)
                elif o.type == "MESH":
                    bpy.context.view_layer.objects.active = o
                    bpy.ops.object.mode_set(mode="EDIT")
                    bpy.ops.mesh.select_all(action="SELECT")
                    bpy.ops.mesh.bisect(plane_co=(OX, OY, z_cut), plane_no=(0, 0, 1), clear_outer=True)
                    bpy.ops.mesh.select_all(action="SELECT")
                    bpy.ops.mesh.bisect(plane_co=(OX, OY, z_fl - 0.12), plane_no=(0, 0, 1), clear_inner=True)
                    bpy.ops.object.mode_set(mode="OBJECT")
            cd = bpy.data.cameras.new("Plan_Cam")
            co = bpy.data.objects.new("Plan_Cam", cd)
            sc.collection.objects.link(co)
            sc.camera = co
            point_camera(co, (-1.0, -3.5, z_cut + 28.0), (-1.0, -3.5, z_fl), ortho_scale=34.0)
            co.rotation_euler = (0.0, 0.0, THETA)
            sc.render.filepath = os.path.abspath(os.path.join(int_dir, f"{name}.png"))
            bpy.ops.render.render(write_still=True)

    print("ALL AXP RENDERS COMPLETE:", rev)

if __name__ == "__main__":
    main()
