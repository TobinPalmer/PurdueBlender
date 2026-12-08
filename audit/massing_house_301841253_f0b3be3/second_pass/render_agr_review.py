"""
Reopen, Exact-Polygon SAT Audit, Blocked-Glazing Check & Full Exterior/Interior Review Renderer
for Rank 83: Alpha Gamma Rho Fraternity — Purdue Delta Chapter (massing_house_301841253_f0b3be3).

Usage:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
      --python audit/massing_house_301841253_f0b3be3/second_pass/render_agr_review.py -- revision_r01 [--audit-only] [--views v1,v2] < /dev/null
"""

import hashlib
import json
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

ASSET_ID = "massing_house_301841253_f0b3be3"
ASSET_PATH = f"modular/buildings/{ASSET_ID}.blend"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
Z_BSMT, Z_F1, Z_F2, Z_F3 = -2.75, 0.50, 3.85, 7.05


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _poly_2d_clip_area(poly_a, poly_b):
    def _ccw(poly):
        a2 = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
        return list(reversed(poly)) if a2 < 0 else poly

    def _inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def _intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        denom = dx1 * dy2 - dy1 * dx2
        if abs(denom) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / denom
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = _ccw(poly_a)
    clip = _ccw(poly_b)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp = out
        out = []
        if not inp:
            return 0.0
        s = inp[-1]
        for e in inp:
            if _inside(e, a, b):
                if not _inside(s, a, b):
                    out.append(_intersect(s, e, a, b))
                out.append(e)
            elif _inside(s, a, b):
                out.append(_intersect(s, e, a, b))
            s = e
    if len(out) < 3:
        return 0.0
    a2 = sum(out[i][0] * out[(i + 1) % len(out)][1] - out[(i + 1) % len(out)][0] * out[i][1] for i in range(len(out)))
    return abs(a2) * 0.5


def run_coplanar_audit(mesh_objs, max_dist=0.005, min_area=0.005):
    """Exact sorted sweep-line Sutherland-Hodgman 2D polygon intersection audit (identical to @verifier-2's criteria!)."""
    from collections import defaultdict
    nb = defaultdict(list)
    for obj in mesh_objs:
        mw = obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = obj.data
        mats = [m.name if m else "NONE" for m in me.materials]
        verts_w = [mw @ v.co for v in me.vertices]
        for poly in me.polygons:
            if poly.area < min_area:
                continue
            n = (nm @ poly.normal).normalized()
            c = mw @ poly.center
            if n.z < -0.95 and c.z < -2.70:
                continue
            pts = [verts_w[vi] for vi in poly.vertices]
            d = n.dot(pts[0])
            mname = mats[poly.material_index] if poly.material_index < len(mats) else "NONE"
            nk = (round(n.x, 1), round(n.y, 1), round(n.z, 1))
            nb[nk].append((d, obj.name, mname, n, pts, c))

    diff_overlaps = []
    same_overlaps = []
    seen = set()
    for nk, items in nb.items():
        if len(items) < 2:
            continue
        items.sort(key=lambda r: r[0])
        n0 = items[0][3]
        ref = Vector((0, 0, 1)) if abs(n0.z) < 0.9 else Vector((1, 0, 0))
        u_ax = n0.cross(ref).normalized()
        v_ax = n0.cross(u_ax).normalized()
        proj = []
        for d, oname, mname, n, pts, c in items:
            p2 = [(pt.dot(u_ax), pt.dot(v_ax)) for pt in pts]
            xs = [q[0] for q in p2]
            ys = [q[1] for q in p2]
            proj.append((d, min(xs), max(xs), min(ys), max(ys), p2, oname, mname, n, pts[0], c))
        for i in range(len(proj)):
            da, a0, a1, b0, b1, pa, oa, ma, na, pta, ca = proj[i]
            for j in range(i + 1, len(proj)):
                db, c0, c1, d0, d1, pb, ob, mb, nb_, ptb, cb = proj[j]
                if db - da > max_dist + 0.001:
                    break
                if c0 >= a1 - 1e-4 or a0 >= c1 - 1e-4 or d0 >= b1 - 1e-4 or b0 >= d1 - 1e-4:
                    continue
                if na.dot(nb_) < 0.998:
                    continue
                true_dist = abs((ptb - pta).dot(na))
                if true_dist > max_dist:
                    continue
                area = _poly_2d_clip_area(pa, pb)
                if area >= min_area:
                    sig = (tuple(sorted([ma, mb])), round(ca.x, 2), round(ca.y, 2), round(ca.z, 2))
                    if sig in seen:
                        continue
                    seen.add(sig)
                    rec = {
                        "pair": sorted([ma, mb]),
                        "objs": [oa, ob],
                        "area_m2": round(area, 4),
                        "plane_delta_mm": round(true_dist * 1000.0, 2),
                        "sample_pt": [round(ca.x, 3), round(ca.y, 3), round(ca.z, 3)],
                        "normal": [round(na.x, 2), round(na.y, 2), round(na.z, 2)],
                    }
                    if ma != mb:
                        diff_overlaps.append(rec)
                    elif oa != ob:
                        same_overlaps.append(rec)
    return diff_overlaps, same_overlaps


def run_blocked_glazing_audit(scene, mesh_objs):
    """Raycast from each glazing pane center +/- normal to verify ZERO exterior windows are blocked by opaque brick/plaster!"""
    from mathutils.bvhtree import BVHTree
    # Build BVH of all non-glass opaque polygons
    verts = []
    polys = []
    v_off = 0
    for obj in mesh_objs:
        if "Glazing" in obj.name:
            continue
        mw = obj.matrix_world
        me = obj.data
        mats = [m.name if m else "" for m in me.materials]
        for v in me.vertices:
            verts.append(mw @ v.co)
        for p in me.polygons:
            mn = mats[p.material_index] if p.material_index < len(mats) else ""
            if "Glass" in mn:
                continue
            polys.append([vi + v_off for vi in p.vertices])
        v_off += len(me.vertices)
    bvh = BVHTree.FromPolygons(verts, polys)

    total_panes = 0
    blocked = []
    for obj in mesh_objs:
        if "Glazing" not in obj.name:
            continue
        mw = obj.matrix_world
        me = obj.data
        for p in me.polygons:
            if p.area < 0.08:
                continue
            total_panes += 1
            ctr = mw @ p.center
            n = (mw.to_3x3() @ p.normal).normalized()
            # Test clear upper-pane point (+0.28 m Z, +0.20 m tangent) to clear double-hung meeting rail & center door stile
            tang = n.cross(Vector((0, 0, 1)))
            if tang.length > 0.1:
                tang = tang.normalized()
            else:
                tang = Vector((1, 0, 0))
            pt_test = ctr + Vector((0, 0, 0.28)) + tang * 0.22
            hit_out = bvh.ray_cast(pt_test + n * 0.015, n, 0.20)
            hit_in = bvh.ray_cast(pt_test - n * 0.015, -n, 0.20)
            if hit_out[0] is not None or hit_in[0] is not None:
                blocked.append({
                    "center": [round(c, 3) for c in pt_test],
                    "out_dist": round(hit_out[3], 3) if hit_out[0] is not None else None,
                    "in_dist": round(hit_in[3], 3) if hit_in[0] is not None else None,
                })
    return total_panes, blocked


def setup_world_daylight(scene):
    world = bpy.data.worlds.new("Audit_Daylight")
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


def point_camera(cam_obj, loc, target, lens=32.0, ortho_scale=None):
    cam_obj.location = Vector(loc)
    direction = (Vector(target) - Vector(loc)).normalized()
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
    assert col is not None, f"Missing collection {COLLECTION_NAME}"

    all_objs = list(bpy.data.objects)
    col_objs = list(col.objects)
    stray_objs = [o.name for o in all_objs if o not in col_objs]
    mesh_objs = [o for o in col_objs if o.type == "MESH"]
    light_objs = [o for o in col_objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy or o.visible_transmission]
    unpacked_imgs = [img.name for img in bpy.data.images if not img.packed_file and img.filepath]
    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    overlaps, same_overlaps = run_coplanar_audit(mesh_objs)
    overlap_summary = {}
    for ov in overlaps:
        k = " <-> ".join(ov["pair"])
        overlap_summary[k] = overlap_summary.get(k, 0) + 1
    same_summary = {}
    for ov in same_overlaps:
        k = " <-> ".join(ov["pair"])
        same_summary[k] = same_summary.get(k, 0) + 1
    total_panes, blocked_panes = run_blocked_glazing_audit(scene, mesh_objs)

    pts = [o.matrix_world @ Vector(c) for o in mesh_objs for c in o.bound_box]
    bmin = [min(p[i] for p in pts) for i in range(3)]
    bmax = [max(p[i] for p in pts) for i in range(3)]

    inspection = {
        "building_id": ASSET_ID,
        "revision": rev,
        "asset_path": ASSET_PATH,
        "asset_sha256": asset_sha,
        "scene": scene.name,
        "collection": COLLECTION_NAME,
        "placement_origin_xy_m": list(scene.get("placement_origin_xy_m", [])),
        "coordinate_frame": scene.get("coordinate_frame", ""),
        "object_count": len(col_objs),
        "mesh_objects": len(mesh_objs),
        "light_objects": len(light_objs),
        "total_polygons": sum(len(o.data.polygons) for o in mesh_objs),
        "stray_objects": stray_objs,
        "bad_visible_lights": bad_lights,
        "unpacked_images": unpacked_imgs,
        "packed_images": [img.name for img in bpy.data.images if img.packed_file],
        "external_libraries": ext_libs,
        "coplanar_overlap_count": len(overlaps),
        "coplanar_overlap_pairs": overlap_summary,
        "same_mat_overlap_count": len(same_overlaps),
        "same_mat_overlap_pairs": same_summary,
        "glazing_panes_checked": total_panes,
        "blocked_glazing_count": len(blocked_panes),
        "bounds_min": [round(v, 4) for v in bmin],
        "bounds_max": [round(v, 4) for v in bmax],
        "size_m": [round(bmax[i] - bmin[i], 4) for i in range(3)],
        "blender": bpy.app.version_string,
    }
    with open(os.path.join(ext_dir, "inspection.json"), "w", encoding="utf-8") as f:
        json.dump(inspection, f, indent=2)
    print("INSPECTION:", json.dumps(inspection, indent=2))
    if audit_only:
        by_pair = {}
        for ov in overlaps:
            by_pair.setdefault(" <-> ".join(ov["pair"]), []).append(ov)
        for k, v in sorted(by_pair.items()):
            print(f"  DIFF_OVERLAP {k} ({len(v)}):", v[0])
        by_sp = {}
        for ov in same_overlaps:
            by_sp.setdefault(" <-> ".join(ov["pair"]), []).append(ov)
        for k, v in sorted(by_sp.items()):
            print(f"  SAME_OVERLAP {k} ({len(v)}):", v[0])
        for bp in blocked_panes[:5]:
            print("  BLOCKED_PANE:", bp)
        return

    # Cycles neutral daylight + OpenImageDenoise
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.05
    scene.cycles.samples = 24
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 4
    scene.render.resolution_x = 960
    scene.render.resolution_y = 640
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    sky, bg = setup_world_daylight(scene)

    # Neutral lawn ground plane for exterior shadows (temporary, NOT saved!)
    bpy.ops.mesh.primitive_plane_add(size=180, location=(0.0, 0.0, -0.02))
    gnd = bpy.context.active_object
    gnd_mat = bpy.data.materials.new("Temp_Ground")
    gnd_mat.use_nodes = True
    gnd_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.20, 0.08, 1.0)
    gnd_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
    gnd.data.materials.append(gnd_mat)

    cam_data = bpy.data.cameras.new("Audit_Cam")
    cam_obj = bpy.data.objects.new("Audit_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # --- EXTERIOR VIEWS (10 views matching April 2026 Street View + Esri Aerial!) ---
    for lo in light_objs:
        lo.hide_render = not (0.5 <= lo.location.z <= 3.6 and lo.location.x > -2.0)
    ext_views = [
        ("ext_01_east_front_match",   ( 33.0,  -1.5,  3.2), ( 2.0,  0.0,  5.6), 28.0, None, 122.0),
        ("ext_02_east_portico_close", ( 20.5,  -0.5,  2.5), ( 7.0,  0.2,  3.8), 32.0, None, 122.0),
        ("ext_03_ne_oblique_match",   ( 31.0,  26.0,  4.0), ( 0.0,  3.0,  5.6), 30.0, None,  75.0),
        ("ext_04_se_corner_match",    ( 28.0, -34.0,  3.8), ( 0.0, -4.0,  5.6), 30.0, None, 145.0),
        ("ext_05_south_6th_match",    ( -1.5, -39.0,  3.6), (-1.5, -8.0,  5.8), 30.0, None, 168.0),
        ("ext_06_sw_oblique_match",   (-32.0, -33.0,  4.2), (-3.0, -2.0,  5.8), 30.0, None, 225.0),
        ("ext_07_west_rear",          (-44.0,   1.5,  6.5), (-6.0,  1.5,  5.8), 36.0, None, 255.0),
        ("ext_08_nw_oblique",         (-34.0,  32.0,  6.5), (-4.0,  6.0,  6.0), 32.0, None, 305.0),
        ("ext_09_north_elevation",    ( -4.0,  44.0,  6.5), (-4.0,  8.0,  6.0), 36.0, None,  30.0),
        ("ext_10_roof_aerial_ortho",  ( -2.0,   0.5, 65.0), (-2.0,  0.5,  8.0), None, 62.0, 145.0),
    ]
    for name, loc, tgt, lens, ortho, sun_rot in ext_views:
        if only_views is not None and name not in only_views:
            continue
        sky.sun_rotation = math.radians(sun_rot)
        point_camera(cam_obj, loc, tgt, lens=lens or 32.0, ortho_scale=ortho)
        if name == "ext_10_roof_aerial_ortho":
            cam_obj.rotation_euler = (0.0, 0.0, 0.0)
        scene.render.filepath = os.path.abspath(os.path.join(ext_dir, f"{name}.png"))
        bpy.ops.render.render(write_still=True)

    # --- INTERIOR VIEWS (100% NATIVE ARCHITECTURAL LIGHTING ONLY!) ---
    for lo in light_objs:
        lo.hide_render = False
    gnd.hide_render = True
    bg.inputs["Strength"].default_value = 0.04
    scene.cycles.samples = 24

    int_views = [
        ("int_01_f1_grand_foyer",      ( 4.9, -3.5, 2.15), (-3.8,  2.2, 1.85), 22.0),
        ("int_02_f1_formal_parlor",    ( 4.2, -6.5, 2.15), (-4.2, -16.2, 1.75), 22.0),
        ("int_03_f1_dining_hall",      ( 4.4,  5.4, 2.15), (-2.2, 14.2, 1.65), 22.0),
        ("int_04_f1_commercial_kitchen",(-12.2, 10.4, 2.15), (-5.2, 13.8, 1.65), 22.0),
        ("int_05_f2_study_lounge",     ( 5.0, -3.5, 5.45), (-0.4,  2.6, 4.95), 22.0),
        ("int_06_f2_community_bath",   (-4.45, -7.25, 5.45), (-8.8, -5.8, 4.95), 20.0),
        ("int_07_f2_chapter_suite",    ( 0.35, -12.4, 5.35), ( 3.6, -15.0, 4.95), 22.0),
        ("int_08_f3_cold_air_dorm",    ( 2.3, -9.4, 8.65), ( 2.3,  6.5, 8.15), 22.0),
        ("int_09_bsmt_billiards_rec",  (-5.2,  3.2, -1.15), ( 2.6, -2.5, -1.75), 22.0),
        ("int_10_bsmt_chapter_hall",   ( 4.4, -7.2, -1.15), (-1.2, -16.4, -1.55), 22.0),
        ("int_11_f3_stair_landing",    (-2.3, -2.2, 8.65), (-2.3,  4.8, 8.35), 22.0),
        ("int_12_bsmt_laundry",        (-3.2, 10.2, -1.15), (-10.8, 15.8, -1.75), 22.0),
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
        ("plan_00_basement", Z_BSMT, Z_BSMT + 2.15),
        ("plan_01_f1",       Z_F1,   Z_F1   + 2.35),
        ("plan_02_f2",       Z_F2,   Z_F2   + 2.25),
        ("plan_03_f3",       Z_F3,   Z_F3   + 2.15),
    ]
    for o in mesh_objs:
        o.hide_render = True
    scene.render.resolution_x = 900
    scene.render.resolution_y = 900
    scene.cycles.samples = 24
    for pname, z_fl, z_cut in plan_specs:
        if only_views is not None and pname not in only_views:
            continue
        clones = []
        for o in mesh_objs:
            co = o.copy()
            co.data = o.data.copy()
            co.hide_render = False
            scene.collection.objects.link(co)
            bm = bmesh.new()
            bm.from_mesh(co.data)
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
            geom2 = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom2, plane_co=(0, 0, z_fl - 0.25), plane_no=(0, 0, -1), clear_outer=True)
            bm.to_mesh(co.data)
            bm.free()
            clones.append(co)
        for lo in light_objs:
            lo.hide_render = not (z_fl <= lo.location.z <= z_fl + 3.2)
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = 44.0
        cam_obj.location = Vector((-2.5, 0.5, z_cut + 20.0))
        cam_obj.rotation_euler = (0.0, 0.0, 0.0)
        scene.render.filepath = os.path.abspath(os.path.join(int_dir, f"{pname}.png"))
        bpy.ops.render.render(write_still=True)
        for co in clones:
            me = co.data
            bpy.data.objects.remove(co, do_unlink=True)
            bpy.data.meshes.remove(me)

    print("ALL AGR RENDERS COMPLETE:", rev)


if __name__ == "__main__":
    main()
