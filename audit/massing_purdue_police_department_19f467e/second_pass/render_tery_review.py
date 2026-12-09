"""Strict fresh-open verifier & 24-view Cycles CPU renderer for
R159 Purdue Police Department / Oliver Perkins Terry House (TERY).

Usage:
  blender.exe -b --factory-startup -t 4 -P audit/massing_purdue_police_department_19f467e/second_pass/render_tery_review.py -- --rev r01 --audit-only
  blender.exe -b --factory-startup -t 4 -P audit/massing_purdue_police_department_19f467e/second_pass/render_tery_review.py -- --rev r01 --shard 0/4
"""

import argparse
import hashlib
import json
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..", "..")
)
ASSET_ID = "massing_purdue_police_department_19f467e"
BLEND_PATH = os.path.join(REPO_ROOT, "modular", "buildings", f"{ASSET_ID}.blend")
SCRIPTS_DIR = os.path.join(REPO_ROOT, "audit", ASSET_ID, "second_pass", "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from tery_core import TeryFrame


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Strict <= 6.0 mm Same-Facing 2D-Clipped SAT + Blocked Glazing Audit
# ---------------------------------------------------------------------------
def _clip_poly_2d(subject, clip_poly):
    """Sutherland-Hodgman 2D convex polygon clipping."""
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        denom = dx1 * dy2 - dy1 * dx2
        if abs(denom) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / denom
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = list(subject)
    n = len(clip_poly)
    for i in range(n):
        a = clip_poly[i]
        b = clip_poly[(i + 1) % n]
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


def _poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return 0.5 * abs(a)


def _ensure_ccw_2d(pts):
    a = 0.0
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return pts if a >= 0 else list(reversed(pts))


def run_strict_audit(out_dir):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sha = file_sha256(BLEND_PATH)
    blend_mtime = os.path.getmtime(BLEND_PATH)

    scene_names = [s.name for s in bpy.data.scenes]
    col_names = [c.name for c in bpy.data.collections]
    expected_scene = f"Building_{ASSET_ID}"
    expected_col = f"Asset_{ASSET_ID}"
    expected_root = f"AssetRoot_{ASSET_ID}"

    cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    libs = [l.filepath for l in bpy.data.libraries]
    fonts = [f.name for f in bpy.data.fonts]
    images = list(bpy.data.images)
    unpacked_images = [i.name for i in images if i.packed_file is None]

    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    bad_lights = [
        o.name for o in lights
        if (o.visible_camera or o.visible_glossy or o.visible_transmission or o.visible_volume_scatter)
    ]

    # Collect world-space polygons for strict SAT & bounds
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    total_verts = 0
    total_polys = 0
    min_pt = Vector((1e9, 1e9, 1e9))
    max_pt = Vector((-1e9, -1e9, -1e9))

    polys = []  # (obj_name, poly_idx, normal, d_plane, verts_w, bmin, bmax, is_glass)
    opaque_verts = []
    opaque_faces = []

    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        total_verts += len(me.vertices)
        total_polys += len(me.polygons)
        is_glass_obj = "Glazing" in obj.name
        wverts = [mw @ v.co for v in me.vertices]
        for wv in wverts:
            for k in range(3):
                if wv[k] < min_pt[k]:
                    min_pt[k] = wv[k]
                if wv[k] > max_pt[k]:
                    max_pt[k] = wv[k]
        if not is_glass_obj:
            v_off = len(opaque_verts)
            opaque_verts.extend(wverts)
            for p in me.polygons:
                vs = list(p.vertices)
                for i in range(1, len(vs) - 1):
                    opaque_faces.append((v_off + vs[0], v_off + vs[i], v_off + vs[i + 1]))
        for pidx, p in enumerate(me.polygons):
            pverts = [wverts[vi] for vi in p.vertices]
            if len(pverts) < 3 or p.area < 1e-5:
                continue
            nrm = (mw.to_3x3() @ p.normal).normalized()
            d_val = nrm.dot(pverts[0])
            bmin = Vector((min(v.x for v in pverts), min(v.y for v in pverts), min(v.z for v in pverts)))
            bmax = Vector((max(v.x for v in pverts), max(v.y for v in pverts), max(v.z for v in pverts)))
            polys.append((obj.name, pidx, nrm, d_val, pverts, bmin, bmax, is_glass_obj))

    # Spatial hash by quantized normal + plane offset + 1.0 m grid cells for fast exact SAT
    eps_dist = 0.006  # Strict 6.0 mm threshold
    buckets = {}
    for idx, item in enumerate(polys):
        nrm, d_val = item[2], item[3]
        # Quantize normal into 0.05-rad buckets & plane d into 6 mm bins (check neighbor bins too)
        kn = (round(nrm.x * 20), round(nrm.y * 20), round(nrm.z * 20))
        kd = int(math.floor(d_val / eps_dist))
        key = (kn, kd)
        buckets.setdefault(key, []).append(idx)

    sat_inter = []
    sat_intra = []
    checked = set()

    for (kn, kd), idxs in buckets.items():
        # Compare within same bucket and +1 plane bin for strict boundary completeness
        cand_list = list(idxs) + buckets.get((kn, kd + 1), [])
        for a_pos, ia in enumerate(idxs):
            oa, pa_i, na, da, va, bmina, bmaxa, ga = polys[ia]
            for ib in cand_list:
                if ib <= ia:
                    continue
                pair = (ia, ib)
                if pair in checked:
                    continue
                checked.add(pair)
                ob, pb_i, nb, db, vb, bminb, bmaxb, gb = polys[ib]
                if na.dot(nb) < 0.992:
                    continue
                if abs(da - db) > eps_dist:
                    continue
                # Fast AABB overlap test (with 6 mm pad)
                if (bmaxa.x + eps_dist < bminb.x or bmaxb.x + eps_dist < bmina.x or
                        bmaxa.y + eps_dist < bminb.y or bmaxb.y + eps_dist < bmina.y or
                        bmaxa.z + eps_dist < bminb.z or bmaxb.z + eps_dist < bmina.z):
                    continue
                # Project onto local 2D plane basis of na
                ref = Vector((0.0, 0.0, 1.0)) if abs(na.z) < 0.9 else Vector((1.0, 0.0, 0.0))
                b1 = na.cross(ref).normalized()
                b2 = na.cross(b1).normalized()
                p2a = _ensure_ccw_2d([(v.dot(b1), v.dot(b2)) for v in va])
                p2b = _ensure_ccw_2d([(v.dot(b1), v.dot(b2)) for v in vb])
                clipped = _clip_poly_2d(p2a, p2b)
                area = _poly_area_2d(clipped)
                if area >= 0.0001:  # >= 1 cm^2 coplanar overlap
                    rec = {
                        "obj_a": oa, "poly_a": pa_i,
                        "obj_b": ob, "poly_b": pb_i,
                        "dist_mm": round(abs(da - db) * 1000.0, 3),
                        "area_m2": round(area, 5),
                        "center": [round(sum(v[k] for v in va) / len(va), 3) for k in range(3)],
                    }
                    if oa == ob:
                        sat_intra.append(rec)
                    else:
                        sat_inter.append(rec)

    # Strict BVH Blocked Exterior Glazing check
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_faces)
    ext_glass_total = 0
    blocked_glass = []
    for oa, pa_i, na, da, va, bmina, bmaxa, is_g in polys:
        if oa != "TERY_Exterior_Glazing":
            continue
        ext_glass_total += 1
        ctr = sum(va, Vector((0, 0, 0))) / len(va)
        for sign in (+1.0, -1.0):
            orig = ctr + na * (sign * 0.015)
            hit_loc, hit_nrm, hit_idx, hit_dist = bvh.ray_cast(orig, na * sign, 0.35)
            if hit_loc is not None:
                blocked_glass.append({
                    "poly": pa_i,
                    "side": "+N" if sign > 0 else "-N",
                    "dist_m": round(hit_dist, 4),
                    "center": [round(ctr.x, 3), round(ctr.y, 3), round(ctr.z, 3)],
                })
                break

    checks = {
        "scene_match": expected_scene in scene_names,
        "collection_match": expected_col in col_names,
        "root_match": expected_root in bpy.data.objects,
        "zero_cameras": len(cameras) == 0,
        "zero_external_libs": len(libs) == 0,
        "zero_fonts": len(fonts) == 0,
        "all_images_packed": len(images) >= 20 and len(unpacked_images) == 0,
        "zero_bad_visible_lights": len(bad_lights) == 0,
        "zero_sat_inter": len(sat_inter) == 0,
        "zero_sat_intra": len(sat_intra) == 0,
        "zero_blocked_glazing": len(blocked_glass) == 0,
    }
    report = {
        "asset_id": ASSET_ID,
        "blend_path": BLEND_PATH,
        "sha256": sha,
        "blend_mtime": blend_mtime,
        "PASS_ALL": all(checks.values()),
        "checks": checks,
        "counts": {
            "meshes": len(mesh_objs),
            "verts": total_verts,
            "polys": total_polys,
            "lights": len(lights),
            "bad_visible_lights": len(bad_lights),
            "images_total": len(images),
            "images_packed": len(images) - len(unpacked_images),
            "ext_glass_panes": ext_glass_total,
            "blocked_glazing": len(blocked_glass),
            "sat_inter_count": len(sat_inter),
            "sat_intra_count": len(sat_intra),
        },
        "bounds_world": {
            "x": [round(min_pt.x, 4), round(max_pt.x, 4)],
            "y": [round(min_pt.y, 4), round(max_pt.y, 4)],
            "z": [round(min_pt.z, 4), round(max_pt.z, 4)],
        },
        "sat_inter_samples": sat_inter[:15],
        "sat_intra_samples": sat_intra[:15],
        "blocked_glazing_samples": blocked_glass[:15],
        "bad_lights": bad_lights,
        "unpacked_images": unpacked_images,
    }
    os.makedirs(out_dir, exist_ok=True)
    out_json = os.path.join(out_dir, "fresh_open_check.json")
    with open(out_json, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print(f"[AUDIT] PASS_ALL={report['PASS_ALL']} | SHA={sha[:12]} | "
          f"SAT={len(sat_inter)}/{len(sat_intra)} | "
          f"BlockedGlass={len(blocked_glass)}/{ext_glass_total} | "
          f"BadLights={len(bad_lights)}/{len(lights)} | "
          f"PackedImg={len(images)-len(unpacked_images)}/{len(images)}")
    return report


# ---------------------------------------------------------------------------
# 24-View Cycles CPU Review Renderer
# ---------------------------------------------------------------------------
def setup_audit_environment(scene, fr):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    scene.cycles.samples = 48
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0

    # Crisp daylight Nishita physical sky (warm afternoon SE sun highlighting East facade!)
    world = bpy.data.worlds.new("Audit_Sky")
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
    sky.sun_rotation = math.radians(122.0)  # Raking warm SE sun across East & South facades
    sky.air_density = 1.0
    sky.aerosol_density = 0.9 if hasattr(sky, "aerosol_density") else 0.9
    if hasattr(sky, "dust_density"):
        sky.dust_density = 0.9
    bg.inputs["Strength"].default_value = 0.085
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Large temporary campus lawn + Jischke Dr. context ground plane (strictly audit-only!)
    mat_g = bpy.data.materials.new("Audit_Lawn")
    mat_g.use_nodes = True
    nt_g = mat_g.node_tree
    bsdf = nt_g.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.055, 0.135, 0.032, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    bm = bmesh.new()
    s = 4500.0
    # 4 outer lawn quads leaving a clean cutout over the central basement/stairwell pit (u=-7..5, v=-4..3.5)!
    for (u0, u1, v0, v1) in [
        (-s, +s, 3.6, +s),
        (-s, +s, -s, -4.1),
        (-s, -7.1, -4.1, 3.6),
        (5.2, +s, -4.1, 3.6),
    ]:
        vs = [
            bm.verts.new(fr.uv_to_world(u0, v0, -0.075)),
            bm.verts.new(fr.uv_to_world(u1, v0, -0.075)),
            bm.verts.new(fr.uv_to_world(u1, v1, -0.075)),
            bm.verts.new(fr.uv_to_world(u0, v1, -0.075)),
        ]
        bm.faces.new(vs)
    me = bpy.data.meshes.new("Audit_Ground")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat_g)
    g_obj = bpy.data.objects.new("Audit_Ground", me)
    scene.collection.objects.link(g_obj)

    # S. Martin Jischke Dr. roadway context East of sidewalk (audit-only visual grounding)
    mat_rd = bpy.data.materials.new("Audit_Road")
    mat_rd.use_nodes = True
    mat_rd.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.065, 0.068, 0.074, 1.0)
    mat_rd.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.90
    bm_r = bmesh.new()
    rpts = [
        fr.uv_to_world(fr.u_e + 11.5, -240.0, -0.06),
        fr.uv_to_world(fr.u_e + 22.0, -240.0, -0.06),
        fr.uv_to_world(fr.u_e + 22.0, +240.0, -0.06),
        fr.uv_to_world(fr.u_e + 11.5, +240.0, -0.06),
    ]
    bm_r.faces.new([bm_r.verts.new(p) for p in rpts])
    me_r = bpy.data.meshes.new("Audit_Road_Jischke")
    bm_r.to_mesh(me_r)
    bm_r.free()
    me_r.materials.append(mat_rd)
    r_obj = bpy.data.objects.new("Audit_Road_Jischke", me_r)
    scene.collection.objects.link(r_obj)

    return g_obj, r_obj


def make_camera(scene, name="Audit_Cam"):
    cdata = bpy.data.cameras.new(name)
    cobj = bpy.data.objects.new(name, cdata)
    scene.collection.objects.link(cobj)
    scene.camera = cobj
    return cobj


def point_camera(cam, eye_w, target_w, lens=28.0, ortho_scale=None):
    cam.location = eye_w
    direction = (target_w - eye_w).normalized()
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = "PERSP"
        cam.data.lens = lens
    cam.data.clip_start = 0.05
    cam.data.clip_end = 6000.0


def build_view_specs(fr):
    u_e, u_w, v_n, v_s = fr.u_e, fr.u_w, fr.v_n, fr.v_s
    return [
        # --- 10 EXTERIOR VIEWS ---
        ("ext_01_east_hero_photo_match", "ext", (u_e + 24.0, 21.0, 2.2), (u_e - 1.0, -1.5, 2.0), 32.0, 1280, 720, 0.0),
        ("ext_02_ne_oblique_hero", "ext", (u_e + 29.0, v_n + 22.0, 9.5), (0.0, 2.0, 2.0), 28.0, 1280, 720, 0.0),
        ("ext_03_se_plaza_hero", "ext", (u_e + 24.0, v_s - 25.0, 8.5), (2.0, -10.0, 1.9), 28.0, 1280, 720, 0.0),
        ("ext_04_sw_sallyport_oblique", "ext", (u_w - 25.0, v_s - 22.0, 7.5), (-4.0, -14.0, 1.9), 28.0, 1280, 720, 0.0),
        ("ext_05_east_elevation_full", "ext", (u_e + 58.0, 0.0, 3.2), (u_e, 0.0, 2.1), 28.0, 1280, 720, 0.0),
        ("ext_06_west_elevation_patrol", "ext", (u_w - 58.0, 3.0, 3.4), (u_w, 3.0, 2.1), 28.0, 1280, 720, 0.0),
        ("ext_07_north_elevation_full", "ext", (-4.0, v_n + 38.0, 3.0), (-4.0, v_n, 2.1), 28.0, 1280, 720, 0.0),
        ("ext_08_east_canopy_closeup", "ext", (u_e + 12.2, 6.2, 2.0), (u_e + 2.2, -0.5, 2.0), 30.0, 1280, 720, 0.0),
        ("ext_09_south_monument_bluelight", "ext", (-1.5, v_s - 14.5, 1.9), (0.2, v_s - 2.0, 1.5), 28.0, 1280, 720, 0.0),
        ("ext_10_aerial_roof_hvac", "ext", (u_e + 36.0, -34.0, 44.0), (0.0, 0.0, 2.5), 32.0, 1280, 720, 0.0),

        # --- 13 INTERIOR VIEWS ---
        ("int_01_public_lobby_desk", "int", (14.3, -9.3, 1.62), (8.4, -0.6, 1.38), 18.0, 1280, 720, 0.65),
        ("int_02_dispatch_911_center", "int", (0.2, -5.0, 1.78), (-3.0, -11.6, 1.32), 20.0, 1280, 720, 0.70),
        ("int_03_eoc_briefing_room", "int", (14.1, 3.9, 1.68), (8.2, 11.2, 1.38), 20.0, 1280, 720, 0.60),
        ("int_04_chief_executive_office", "int", (14.1, 20.0, 1.62), (8.6, 22.8, 1.28), 19.0, 1280, 720, 0.60),
        ("int_05_detectives_suite_158", "int", (1.4, 28.4, 1.68), (-4.2, 20.4, 1.22), 20.0, 1280, 720, 0.65),
        ("int_06_patrol_squad_lockers", "int", (-14.2, 0.8, 1.70), (-8.4, 8.8, 1.28), 20.0, 1280, 720, 0.65),
        ("int_07_records_vault_evidence", "int", (1.6, 4.2, 1.68), (-3.4, 10.6, 1.25), 20.0, 1280, 720, 0.75),
        ("int_08_officer_break_room", "int", (-14.2, 27.6, 1.68), (-10.2, 16.2, 1.24), 20.0, 1280, 720, 0.60),
        ("int_09_ada_restroom_stalls", "int", (14.6, -19.8, 1.54), (10.2, -22.2, 1.02), 16.0, 1280, 720, 0.60),
        ("int_10_main_corridor_aed", "int", (3.3, -1.8, 1.60), (4.2, 5.2, 1.48), 21.0, 1280, 720, 0.65),
        ("int_11_basement_stairwell", "int", (-3.6, -0.6, 1.28), (-5.2, 2.2, -1.35), 19.0, 1280, 720, 0.25),
        ("int_12_basement_mech_ups", "int", (-3.2, -1.8, -1.35), (1.8, 0.2, -1.55), 20.0, 1280, 720, 0.45),
        ("int_13_interrogation_room", "int", (-1.8, 15.5, 1.60), (-4.4, 18.2, 1.38), 18.0, 1280, 720, 0.75),

        # --- 2 ORTHOGRAPHIC CUTAWAY FLOORPLANS ---
        ("plan_00_basement_mech", "plan_b1", (-0.8, -0.3, 4.0), (-0.8, -0.3, -2.0), 14.5, 1200, 1200, 0.70),
        ("plan_01_f1_main", "plan_f1", (0.0, 0.0, 32.0), (0.0, 0.0, 1.0), 66.0, 1200, 1200, 0.55),
    ]


def render_views(out_dir, shard=None):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    fr = TeryFrame()
    g_obj, r_obj = setup_audit_environment(scene, fr)
    cam = make_camera(scene)

    views = build_view_specs(fr)
    if shard is not None:
        s_idx, s_tot = shard
        views = [v for i, v in enumerate(views) if (i % s_tot) == s_idx]

    os.makedirs(out_dir, exist_ok=True)
    obj_roof = bpy.data.objects.get("TERY_Roof_HVAC")
    obj_ceil = bpy.data.objects.get("TERY_Interior_Ceilings_Lights")
    obj_ext = bpy.data.objects.get("TERY_Exterior_Masonry")
    obj_liner = bpy.data.objects.get("TERY_Interior_Wall_Liners")
    obj_site = bpy.data.objects.get("TERY_Site_Canopy_Landscaping")
    obj_wall = bpy.data.objects.get("TERY_Interior_Partitions_Floors")
    obj_furn = bpy.data.objects.get("TERY_Interior_Furniture_Props")
    obj_glass = bpy.data.objects.get("TERY_Exterior_Glazing")
    obj_iglass = bpy.data.objects.get("TERY_Interior_Glazing")

    all_toggle = [obj_roof, obj_ceil, obj_ext, obj_liner, obj_site, obj_wall, obj_furn, obj_glass, obj_iglass, g_obj, r_obj]

    for vname, vtype, eye_uv, tgt_uv, lens_or_scale, rw, rh, exp in views:
        # Reset full visibility before each view
        for o in all_toggle:
            if o is not None:
                o.hide_render = False
        scene.render.resolution_x = rw
        scene.render.resolution_y = rh
        scene.view_settings.exposure = exp

        if vtype == "plan_f1":
            if obj_roof:
                obj_roof.hide_render = True
            if obj_ceil:
                obj_ceil.hide_render = True
            scene.cycles.samples = 36
            point_camera(cam, fr.uv_to_world(*eye_uv), fr.uv_to_world(*tgt_uv), ortho_scale=lens_or_scale)
        elif vtype == "plan_b1":
            for o in (obj_roof, obj_ceil, obj_ext, obj_liner, obj_site, obj_wall, obj_furn, obj_glass, obj_iglass, g_obj, r_obj):
                if o is not None:
                    o.hide_render = True
            scene.cycles.samples = 36
            point_camera(cam, fr.uv_to_world(*eye_uv), fr.uv_to_world(*tgt_uv), ortho_scale=lens_or_scale)
        else:
            scene.cycles.samples = 28 if vtype == "ext" else 36
            point_camera(cam, fr.uv_to_world(*eye_uv), fr.uv_to_world(*tgt_uv), lens=lens_or_scale)

        out_png = os.path.join(out_dir, f"{vname}.png")
        scene.render.filepath = out_png
        bpy.ops.render.render(write_still=True)
        print(f"[RENDER] Saved {out_png}")


def main():
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--shard", default=None)
    args = ap.parse_args(argv)

    out_dir = os.path.join(REPO_ROOT, "audit", ASSET_ID, "second_pass", args.rev)
    if args.audit_only:
        run_strict_audit(out_dir)
        return
    shard_tuple = None
    if args.shard:
        a, b = args.shard.split("/")
        shard_tuple = (int(a), int(b))
    render_views(out_dir, shard=shard_tuple)


if __name__ == "__main__":
    main()
