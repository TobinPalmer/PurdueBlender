"""
Independent Fresh-Open Auditor & 28-View Cycles CPU Renderer for
Rank 179: Kozuch Football Performance Complex (`massing_purdue_football_performance_complex_f106c29`).
"""
import argparse
import bpy
import bmesh
import hashlib
import json
import math
import os
import sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_purdue_football_performance_complex_f106c29"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
BLEND_PATH = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/r01")

SHIFT_X = 5.572502
THETA = 0.046834
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def W(u, v, z):
    return Vector((SHIFT_X + u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z))


def _clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        ex, ey = b[0] - a[0], b[1] - a[1]
        denom = dx * ey - dy * ex
        if abs(denom) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * ey - (a[1] - p1[1]) * ex) / denom
        return (p1[0] + t * dx, p1[1] + t * dy)

    out = list(subject)
    for i in range(len(clip)):
        if not out:
            return []
        a, b = clip[i], clip[(i + 1) % len(clip)]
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


def _poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)


def run_strict_sat(col, tol_plane=0.008, area_min=0.004):
    """Exact 2D Sutherland-Hodgman coplanar overlap auditor (dist <= 8mm, area >= 0.004 m2)."""
    faces_data = []
    for ob in col.all_objects:
        if ob.type != 'MESH' or any(k in ob.name for k in ("Foliage", "Glass")):
            continue
        mw = ob.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = ob.data
        verts_w = [mw @ v.co for v in me.vertices]
        mats = [m.name if m else "None" for m in me.materials]
        for p in me.polygons:
            if p.area < area_min:
                continue
            n = (nm @ p.normal).normalized()
            pts = [verts_w[vi] for vi in p.vertices]
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            xs = [v.x for v in pts]; ys = [v.y for v in pts]; zs = [v.z for v in pts]
            mname = mats[p.material_index] if p.material_index < len(mats) else "None"
            faces_data.append((ob.name, mname, n, c, pts, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))))

    cell = 2.0
    grid = {}
    for idx, fd in enumerate(faces_data):
        x0, x1, y0, y1, z0, z1 = fd[5]
        for gx in range(int(math.floor((x0 - 0.02) / cell)), int(math.floor((x1 + 0.02) / cell)) + 1):
            for gy in range(int(math.floor((y0 - 0.02) / cell)), int(math.floor((y1 + 0.02) / cell)) + 1):
                for gz in range(int(math.floor((z0 - 0.02) / cell)), int(math.floor((z1 + 0.02) / cell)) + 1):
                    grid.setdefault((gx, gy, gz), []).append(idx)

    seen = set()
    inter, intra = [], []
    for bucket in grid.values():
        if len(bucket) < 2:
            continue
        for i in range(len(bucket)):
            ia = bucket[i]
            oa, ma, na, ca, pa, ba = faces_data[ia]
            for j in range(i + 1, len(bucket)):
                ib = bucket[j]
                pair = (ia, ib) if ia < ib else (ib, ia)
                if pair in seen:
                    continue
                seen.add(pair)
                ob, mb, nb, cb, pb, bb = faces_data[ib]
                if (ba[1] + 0.01 < bb[0] or bb[1] + 0.01 < ba[0]
                        or ba[3] + 0.01 < bb[2] or bb[3] + 0.01 < ba[2]
                        or ba[5] + 0.01 < bb[4] or bb[5] + 0.01 < ba[4]):
                    continue
                if abs(na.dot(nb)) < 0.996:
                    continue
                dist = abs((cb - ca).dot(na))
                if dist > tol_plane:
                    continue
                if na.dot(nb) < -0.5 and dist > 0.001:
                    continue
                up = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
                u_ax = na.cross(up).normalized()
                v_ax = na.cross(u_ax).normalized()
                p2a = [((pt - ca).dot(u_ax), (pt - ca).dot(v_ax)) for pt in pa]
                p2b = [((pt - ca).dot(u_ax), (pt - ca).dot(v_ax)) for pt in pb]
                def ensure_ccw(p2):
                    s = sum(p2[k][0] * p2[(k + 1) % len(p2)][1] - p2[(k + 1) % len(p2)][0] * p2[k][1] for k in range(len(p2)))
                    return p2 if s >= 0 else list(reversed(p2))
                clipped = _clip_poly_2d(ensure_ccw(p2a), ensure_ccw(p2b))
                area = _poly_area_2d(clipped)
                if area >= area_min:
                    mid = 0.5 * (ca + cb)
                    lu = (mid.x - SHIFT_X) * COS_T + mid.y * SIN_T
                    lv = -(mid.x - SHIFT_X) * SIN_T + mid.y * COS_T
                    rec = {"obj_a": oa, "mat_a": ma, "obj_b": ob, "mat_b": mb,
                           "dist_mm": round(dist * 1000.0, 2), "area_m2": round(area, 4),
                           "local_uvz": [round(lu, 3), round(lv, 3), round(mid.z, 3)]}
                    (intra if oa == ob else inter).append(rec)
    return inter, intra


def run_glazing_check(col, probe_dist=0.14):
    """Verify 0 blocked exterior glazing panes along BOTH outward and inward normals."""
    bm_occ = bmesh.new()
    for ob in col.all_objects:
        if ob.type != 'MESH' or any(k in ob.name for k in ("Glass", "Foliage", "Signage")):
            continue
        mw = ob.matrix_world
        me = ob.data
        vs = [bm_occ.verts.new(mw @ v.co) for v in me.vertices]
        for p in me.polygons:
            try:
                bm_occ.faces.new([vs[vi] for vi in p.vertices])
            except ValueError:
                pass
    bvh = BVHTree.FromBMesh(bm_occ)
    bm_occ.free()

    total, blocked = 0, []
    for ob in col.all_objects:
        if ob.type != 'MESH' or "Glass_Ext" not in ob.name:
            continue
        mw, me = ob.matrix_world, ob.data
        nm = mw.to_3x3().inverted_safe().transposed()
        for pi, p in enumerate(me.polygons):
            total += 1
            c = mw @ p.center
            n = (nm @ p.normal).normalized()
            ho = bvh.ray_cast(c + n * 0.02, n, probe_dist)
            hi = bvh.ray_cast(c - n * 0.02, -n, probe_dist)
            if ho[0] is not None or hi[0] is not None:
                lu = (c.x - SHIFT_X) * COS_T + c.y * SIN_T
                lv = -(c.x - SHIFT_X) * SIN_T + c.y * COS_T
                blocked.append({"obj": ob.name, "poly": pi, "local_uvz": [round(lu, 3), round(lv, 3), round(c.z, 3)],
                                "out_hit_m": round(ho[3], 3) if ho[0] else None, "in_hit_m": round(hi[3], 3) if hi[0] else None})
    return total, blocked


def audit_blend():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sha256 = hashlib.sha256(open(BLEND_PATH, "rb").read()).hexdigest()
    scene = bpy.context.scene
    col = bpy.data.collections.get(COL_NAME)
    root = bpy.data.objects.get(ROOT_NAME)
    cameras = [o.name for o in bpy.data.objects if o.type == 'CAMERA']
    fonts = [o.name for o in bpy.data.objects if o.type == 'FONT']
    col_objs = set(col.all_objects) if col else set()
    strays = [o.name for o in bpy.data.objects if o not in col_objs]
    ext_libs = [l.filepath for l in bpy.data.libraries]
    packed_imgs = [i.name for i in bpy.data.images if i.name not in ("Render Result", "Viewer Node") and i.packed_file is not None]
    unpacked_imgs = [i.name for i in bpy.data.images if i.name not in ("Render Result", "Viewer Node") and i.packed_file is None]
    lights = [o for o in col_objs if o.type == 'LIGHT']
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission or o.visible_shadow]

    xs, ys, zs, verts_tot, faces_tot = [], [], [], 0, 0
    for o in col_objs:
        if o.type == 'MESH':
            verts_tot += len(o.data.vertices)
            faces_tot += len(o.data.polygons)
            mw = o.matrix_world
            for c in o.bound_box:
                p = mw @ Vector(c)
                xs.append(p.x); ys.append(p.y); zs.append(p.z)

    inter_sat, intra_sat = run_strict_sat(col)
    gl_total, gl_blocked = run_glazing_check(col)
    pass_all = (
        scene.name == SCENE_NAME and col is not None and root is not None and root.location.length < 1e-4
        and len(cameras) == 0 and len(fonts) == 0 and len(strays) == 0 and len(ext_libs) == 0
        and len(unpacked_imgs) == 0 and len(packed_imgs) >= 19
        and len(lights) >= 40 and len(bad_lights) == 0
        and len(inter_sat) == 0 and len(intra_sat) == 0 and len(gl_blocked) == 0
    )
    res = {
        "asset_id": ASSET_ID, "sha256": sha256, "scene_name": scene.name,
        "collection_ok": col is not None, "root_ok": root is not None and root.location.length < 1e-4,
        "local_coordinates": bool(scene.get("local_coordinates", False)),
        "placement_origin_xy_m": list(scene.get("placement_origin_xy_m", [])),
        "mesh_count": sum(1 for o in col_objs if o.type == 'MESH'),
        "verts": verts_tot, "faces": faces_tot, "materials": len(bpy.data.materials),
        "packed_images": len(packed_imgs), "unpacked_images": unpacked_imgs,
        "lights_count": len(lights), "bad_visible_lights": bad_lights,
        "cameras": cameras, "fonts": fonts, "strays": strays, "external_libs": ext_libs,
        "bbox_x": [round(min(xs), 3), round(max(xs), 3)],
        "bbox_y": [round(min(ys), 3), round(max(ys), 3)],
        "bbox_z": [round(min(zs), 3), round(max(zs), 3)],
        "sat_inter_count": len(inter_sat), "sat_intra_count": len(intra_sat),
        "sat_inter_sample": inter_sat[:20], "sat_intra_sample": intra_sat[:20],
        "glazing_ext_total": gl_total, "glazing_blocked_count": len(gl_blocked),
        "glazing_blocked_sample": gl_blocked[:20], "PASS_ALL": pass_all,
    }
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "fresh_open_check.json"), "w") as f:
        json.dump(res, f, indent=2)
    print(f"AUDIT: PASS_ALL={pass_all} | SAT inter={len(inter_sat)} intra={len(intra_sat)} | "
          f"Glazing blocked={len(gl_blocked)}/{gl_total} | Lights={len(lights)} (bad={len(bad_lights)}) | "
          f"Packed={len(packed_imgs)} | Strays={len(strays)} | "
          f"LocalX={res['bbox_x']} LocalY={res['bbox_y']} LocalZ={res['bbox_z']}")
    if inter_sat:
        print("  INTER SAT:", inter_sat[:10])
    if intra_sat:
        print("  INTRA SAT:", intra_sat[:10])
    if gl_blocked:
        print("  GLAZING BLOCKED:", gl_blocked[:10])
    return res


def setup_render_env(samples=24, width=960, height=640, sun_rot_deg=225.0):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Base Contrast'
    except Exception:
        pass
    scene.view_settings.exposure = 0.0

    w = bpy.data.worlds.new("Audit_Daylight")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky.sky_type = 'MULTIPLE_SCATTERING'
    except Exception:
        sky.sky_type = 'NISHITA'
    sky.sun_disc = True
    sky.sun_elevation = math.radians(32.0)
    sky.sun_rotation = math.radians(sun_rot_deg)
    bg.inputs["Strength"].default_value = 0.095
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = w

    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=4200.0)
    for v in bm.verts:
        v.co.z = -0.25
    me = bpy.data.meshes.new("Audit_Ground_Mesh")
    bm.to_mesh(me); bm.free()
    gm = bpy.data.materials.new("Audit_Ground_Mat")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.21, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    me.materials.append(gm)
    gob = bpy.data.objects.new("Audit_Ground", me)
    scene.collection.objects.link(gob)
    return gob


def make_camera(name, loc_uvz, tgt_uvz, lens=28.0, ortho_scale=None, topdown_north_up=False):
    cd = bpy.data.cameras.new(name + "_Data")
    if ortho_scale is not None:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho_scale
    else:
        cd.type = 'PERSP'; cd.lens = lens
    cd.clip_start = 0.10; cd.clip_end = 5000.0
    co = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(co)
    p0, p1 = W(*loc_uvz), W(*tgt_uvz)
    co.location = p0
    if topdown_north_up:
        co.rotation_euler = (0.0, 0.0, THETA)
    else:
        co.rotation_euler = (p1 - p0).normalized().to_track_quat('-Z', 'Y').to_euler()
    return co


def render_views(part="all", samples=24, width=960, height=640, only=None):
    only_set = set(only.split(",")) if only else None
    rdir = os.path.join(OUT_DIR, "renders")
    os.makedirs(rdir, exist_ok=True)

    if part in ("all", "ext"):
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        setup_render_env(samples=samples, width=width, height=height, sun_rot_deg=210.0)
        scene = bpy.context.scene
        ext_shots = [
            ("ext_01_west_hero_photo_match", (-112.0, 29.0, 3.2), (-84.0, 9.0, 6.2), 26.0, None),
            ("ext_02_nw_prow_motion_p_close", (-98.0, 36.0, 2.8), (-82.0, 20.0, 8.2), 28.0, None),
            ("ext_03_north_field_panorama", (-4.0, 125.0, 4.2), (-4.0, 21.0, 6.8), 26.0, None),
            ("ext_04_nw_oblique", (-145.0, 95.0, 36.0), (-15.0, 4.0, 6.5), 32.0, None),
            ("ext_05_ne_oblique", (145.0, 95.0, 36.0), (15.0, 4.0, 6.5), 32.0, None),
            ("ext_06_se_oblique", (145.0, -95.0, 36.0), (20.0, -4.0, 6.5), 32.0, None),
            ("ext_07_sw_oblique", (-145.0, -95.0, 36.0), (-15.0, -4.0, 6.5), 32.0, None),
            ("ext_08_north_elev", (-2.0, 212.0, 7.5), (-2.0, 22.0, 6.8), 32.0, None),
            ("ext_09_south_elev", (10.0, -175.0, 7.5), (10.0, -15.0, 6.5), 32.0, None),
            ("ext_10_west_elev", (-165.0, 8.0, 6.5), (-84.0, 8.0, 6.5), 34.0, None),
            ("ext_11_east_elev", (165.0, 0.0, 6.5), (82.0, 0.0, 6.5), 34.0, None),
            ("ext_12_roof_ortho", (0.0, 0.0, 160.0), (0.0, 0.0, 10.0), 35.0, 195.0),
        ]
        if only_set:
            ext_shots = [s for s in ext_shots if s[0] in only_set]
        for name, loc, tgt, lens, ortho in ext_shots:
            is_top = (ortho is not None)
            scene.render.resolution_x = 960 if is_top else width
            scene.render.resolution_y = 640
            cam = make_camera(name, loc, tgt, lens=lens, ortho_scale=ortho, topdown_north_up=is_top)
            scene.camera = cam
            scene.render.filepath = os.path.join(rdir, f"{name}.png")
            bpy.ops.render.render(write_still=True)
            bpy.data.objects.remove(cam, do_unlink=True)
        print(f"FINISHED EXTERIOR RENDERS ({len(ext_shots)} views)")

    if part in ("all", "int", "int_a", "int_b"):
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        setup_render_env(samples=samples, width=width, height=height, sun_rot_deg=210.0)
        scene = bpy.context.scene
        int_shots = [
            ("int_01_blake_lobby_photo_match", (-73.5, 14.5, 2.2), (-54.2, 8.2, 4.4), 19.0),
            ("int_02_blake_lobby_exhibits", (-60.0, 13.5, 2.1), (-72.0, 1.0, 1.8), 19.0),
            ("int_03_blake_atrium_stair", (-78.0, 12.0, 2.2), (-62.0, 18.5, 4.2), 19.0),
            ("int_04_hydrotherapy_photo_match", (-46.2, 2.2, 1.85), (-46.2, 15.8, 1.75), 18.0),
            ("int_05_athletic_training_bay", (-31.0, -2.5, 1.75), (-36.5, 12.0, 1.35), 20.0),
            ("int_06_player_locker_room", (-17.4, 15.8, 1.85), (-23.2, 8.8, 1.75), 18.0),
            ("int_07_l1_ada_restroom", (25.6, -2.7, 1.55), (29.8, 0.8, 1.15), 14.5),
            ("int_08_weight_room_racks", (40.0, 16.5, 2.20), (66.0, 4.0, 1.90), 19.0),
            ("int_09_weight_room_turf_banner", (68.0, 17.5, 2.40), (32.2, 8.5, 3.60), 19.0),
            ("int_10_l2_team_auditorium", (-48.5, 12.5, 6.80), (-29.2, 5.5, 6.40), 18.0),
            ("int_11_l2_player_lounge", (-24.5, 18.0, 6.35), (-6.5, 8.0, 5.85), 19.0),
            ("int_12_l2_position_meeting", (8.2, 1.2, 6.30), (14.0, 12.5, 6.00), 19.0),
            ("int_13_l3_head_coach_suite", (-51.5, 19.5, 10.40), (-36.0, 15.5, 10.10), 19.0),
            ("int_14_l3_recruiting_war_room", (-25.5, 19.5, 10.40), (-11.5, 11.4, 10.10), 19.0),
        ]
        if only_set:
            int_shots = [s for s in int_shots if s[0] in only_set]
        elif part == "int_a":
            int_shots = int_shots[:7]
        elif part == "int_b":
            int_shots = int_shots[7:]
        for name, loc, tgt, lens in int_shots:
            cam = make_camera(name, loc, tgt, lens=lens)
            scene.camera = cam
            scene.render.filepath = os.path.join(rdir, f"{name}.png")
            bpy.ops.render.render(write_still=True)
            bpy.data.objects.remove(cam, do_unlink=True)
        print(f"FINISHED INTERIOR RENDERS ({part}: {len(int_shots)} views)")

    if part in ("all", "plan"):
        def render_cutaway(name, z_bot, z_cut, center_uv, ortho_s, rx=1040, ry=620):
            bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
            g2 = setup_render_env(samples=samples, width=rx, height=ry)
            g2.hide_render = True
            sc = bpy.context.scene
            sc.view_settings.exposure = 0.15
            bg = sc.world.node_tree.nodes.get("Background")
            for l in list(sc.world.node_tree.links):
                if l.to_node == bg:
                    sc.world.node_tree.links.remove(l)
            bg.inputs["Color"].default_value = (0.16, 0.18, 0.20, 1.0)
            bg.inputs["Strength"].default_value = 0.90
            col = bpy.data.collections.get(COL_NAME)
            for o in list(col.all_objects):
                if o.type == 'LIGHT':
                    if o.location.z > z_cut + 1.5 or o.location.z < z_bot - 0.5:
                        o.hide_render = True
                    continue
                if o.type != 'MESH':
                    continue
                mw = o.matrix_world
                zs_o = [(mw @ Vector(c)).z for c in o.bound_box]
                if min(zs_o) >= z_cut or max(zs_o) <= z_bot:
                    o.hide_render = True
                    continue
                if max(zs_o) > z_cut or min(zs_o) < z_bot:
                    bm = bmesh.new()
                    bm.from_mesh(o.data)
                    bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
                    if max(zs_o) > z_cut:
                        bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
                                               plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
                    if min(zs_o) < z_bot:
                        bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
                                               plane_co=(0, 0, z_bot), plane_no=(0, 0, -1), clear_outer=True)
                    bmesh.ops.transform(bm, matrix=mw.inverted_safe(), verts=bm.verts)
                    bm.to_mesh(o.data); bm.free()
            cam = make_camera(name, (center_uv[0], center_uv[1], 110.0), (center_uv[0], center_uv[1], z_cut - 1.5),
                              ortho_scale=ortho_s, topdown_north_up=True)
            sc.camera = cam
            sc.render.filepath = os.path.join(rdir, f"{name}.png")
            bpy.ops.render.render(write_still=True)

        render_cutaway("plan_01_l1_training", 0.15, 3.85, (0.0, 0.0), 185.0)
        render_cutaway("plan_02_l2_strategy", 4.55, 7.95, (0.0, 0.0), 185.0)
        render_cutaway("plan_03_l3_exec", 8.65, 11.40, (0.0, 0.0), 185.0)
        print("FINISHED CUTAWAY FLOOR PLANS (3 views)")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--part", default="all", choices=["all", "ext", "int", "int_a", "int_b", "plan"])
    ap.add_argument("--only", default=None)
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--width", type=int, default=960)
    ap.add_argument("--height", type=int, default=640)
    args = ap.parse_args(argv)
    global OUT_DIR
    OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/{args.rev}")

    if args.audit_only or args.part == "all":
        audit_blend()
        if args.audit_only:
            return
    if args.render:
        render_views(part=args.part, samples=args.samples, width=args.width, height=args.height, only=args.only)


if __name__ == "__main__":
    main()
