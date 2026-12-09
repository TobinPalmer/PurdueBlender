"""
Complete r02 Fresh-Open Audit + Cycles Review Suite for Harrison Street Parking Garage (PGH).
- Strict fresh-open check -> audit/massing_harrison_street_parking_garage_823c7d2/second_pass/r02/fresh_open_check.json
- 12 Exterior views -> r02/renders/
- 10 Interior views (strict neutral AgX exposure=0.0) -> r02/renders_interior/
- 4 BMesh-sliced floor-plan cutaways -> r02/renders_interior/
- 8 High-res verification probes (matching review_r01) -> r02/probes/
"""
import hashlib
import json
import math
import os
import sys
import time
from collections import Counter, defaultdict

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_harrison_street_parking_garage_823c7d2"
BLEND_REL = f"modular/buildings/{ASSET_ID}.blend"
OUT_ROOT = f"audit/{ASSET_ID}/second_pass/r02"
EXT_DIR = os.path.join(OUT_ROOT, "renders")
INT_DIR = os.path.join(OUT_ROOT, "renders_interior")
PROBE_DIR = os.path.join(OUT_ROOT, "probes")

CX = -332.3828
CY = -704.9396
ANG_U = math.radians(-0.945)
UX, UY = math.cos(ANG_U), math.sin(ANG_U)
VX, VY = -UY, UX


def uvz(u, v, z):
    return Vector((CX + u * UX + v * VX, CY + u * UY + v * VY, z))


def world_to_uvz(p):
    dx, dy = p.x - CX, p.y - CY
    return [round(dx * UX + dy * UY, 3), round(dx * VX + dy * VY, 3), round(p.z, 3)]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dc = (a[0] - b[0], a[1] - b[1])
        dp = (p1[0] - p2[0], p1[1] - p2[1])
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        denom = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(denom) < 1e-12:
            return p1
        return ((n1 * dp[0] - n2 * dc[0]) / denom, (n1 * dp[1] - n2 * dc[1]) / denom)

    out = list(subject)
    if not out:
        return []
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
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
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)


def ensure_ccw(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return list(reversed(pts)) if a < 0.0 else pts


def run_sat_and_glazing(mesh_objs):
    polys = []
    glass_polys = []
    bvh_verts = []
    bvh_tris = []

    for obj in mesh_objs:
        me = obj.data
        mw = obj.matrix_world
        nmat = mw.to_3x3().inverted_safe().transposed()
        wverts = [mw @ v.co for v in me.vertices]
        mats = me.materials

        base_v = len(bvh_verts)
        bvh_verts.extend(wverts)

        for p in me.polygons:
            if p.area < 0.002:
                continue
            mat_name = mats[p.material_index].name if (mats and p.material_index < len(mats) and mats[p.material_index]) else "NONE"
            is_glass = "glass" in mat_name.lower()
            vidx = list(p.vertices)
            if not is_glass:
                for k in range(1, len(vidx) - 1):
                    bvh_tris.append((base_v + vidx[0], base_v + vidx[k], base_v + vidx[k + 1]))

            pts = [wverts[i] for i in vidx]
            n = (nmat @ p.normal).normalized()
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            d = n.dot(c)
            xs = [v.x for v in pts]
            ys = [v.y for v in pts]
            zs = [v.z for v in pts]
            entry = (
                obj.name,
                mat_name,
                n,
                d,
                pts,
                (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)),
                p.area,
                c,
            )
            polys.append(entry)
            if is_glass:
                glass_polys.append(entry)

    cell = 1.5
    grid = defaultdict(list)
    for idx, entry in enumerate(polys):
        x0, x1, y0, y1, z0, z1 = entry[5]
        for ix in range(int(math.floor(x0 / cell)), int(math.floor(x1 / cell)) + 1):
            for iy in range(int(math.floor(y0 / cell)), int(math.floor(y1 / cell)) + 1):
                for iz in range(int(math.floor(z0 / cell)), int(math.floor(z1 / cell)) + 1):
                    grid[(ix, iy, iz)].append(idx)

    seen = set()
    sat5_diff, sat5_same = [], []
    sat6_diff, sat6_same = [], []
    for bucket in grid.values():
        m = len(bucket)
        for a_i in range(m):
            i = bucket[a_i]
            o1, m1, n1, d1, pts1, bb1, area1, c1 = polys[i]
            for b_i in range(a_i + 1, m):
                j = bucket[b_i]
                pair = (i, j) if i < j else (j, i)
                if pair in seen:
                    continue
                seen.add(pair)
                o2, m2, n2, d2, pts2, bb2, area2, c2 = polys[j]
                if n1.dot(n2) < 0.996:
                    continue
                delta = abs(n1.dot(c2) - d1)
                if delta > 0.006:
                    continue
                if (bb1[1] < bb2[0] - 0.007 or bb2[1] < bb1[0] - 0.007 or
                    bb1[3] < bb2[2] - 0.007 or bb2[3] < bb1[2] - 0.007 or
                    bb1[5] < bb2[4] - 0.007 or bb2[5] < bb1[4] - 0.007):
                    continue
                ref = Vector((0, 0, 1)) if abs(n1.z) < 0.9 else Vector((1, 0, 0))
                u = n1.cross(ref).normalized()
                v = n1.cross(u).normalized()
                p1_2d = ensure_ccw([(pt.dot(u), pt.dot(v)) for pt in pts1])
                p2_2d = ensure_ccw([(pt.dot(u), pt.dot(v)) for pt in pts2])
                inter = clip_poly_2d(p1_2d, p2_2d)
                oa = poly_area_2d(inter)
                if oa < 0.005:
                    continue
                mid = 0.5 * (c1 + c2)
                rec = {
                    "pair": [m1, m2],
                    "objs": [o1, o2],
                    "intra_obj": o1 == o2,
                    "area_m2": round(oa, 4),
                    "plane_delta_mm": round(delta * 1000.0, 2),
                    "pos": [round(mid.x, 3), round(mid.y, 3), round(mid.z, 3)],
                    "uvz": world_to_uvz(mid),
                }
                if m1 != m2:
                    sat6_diff.append(rec)
                    if delta <= 0.005:
                        sat5_diff.append(rec)
                else:
                    sat6_same.append(rec)
                    if delta <= 0.005:
                        sat5_same.append(rec)

    bvh = BVHTree.FromPolygons(bvh_verts, bvh_tris) if bvh_tris else None
    blocked = []
    if bvh:
        for obj_name, mat_name, n, d, pts, bb, area, c in glass_polys:
            test_pts = [c] + [c.lerp(pt, 0.45) for pt in pts[:4]]
            hits = 0
            for tp in test_pts:
                loc, norm, fidx, dist = bvh.ray_cast(tp - n * 0.02, -n, 0.43)
                if loc is not None and dist is not None and 0.01 < dist < 0.43:
                    hits += 1
            if hits >= 3:
                blocked.append({
                    "obj": obj_name,
                    "mat": mat_name,
                    "pos": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                    "uvz": world_to_uvz(c),
                    "normal": [round(n.x, 2), round(n.y, 2), round(n.z, 2)],
                    "hits": hits,
                })

    return sat5_diff, sat5_same, sat6_diff, sat6_same, len(glass_polys), blocked


def run_fresh_open_audit():
    blend_abs = os.path.abspath(BLEND_REL)
    sha = sha256_file(blend_abs)
    bpy.ops.wm.open_mainfile(filepath=blend_abs)
    scene = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    col_objs = set(col.all_objects) if col else set()
    all_objs = list(bpy.data.objects)
    stray = [o.name for o in all_objs if o not in col_objs]
    cams = [o.name for o in all_objs if o.type == "CAMERA"]
    fonts = [f.name for f in bpy.data.fonts if f.filepath and f.filepath != "<builtin>"]
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")

    mesh_objs = [o for o in col_objs if o.type == "MESH"]
    light_objs = [o for o in col_objs if o.type == "LIGHT"]

    bad_lights = [
        {"name": l.name, "cam": l.visible_camera, "glossy": l.visible_glossy, "trans": l.visible_transmission}
        for l in light_objs if (l.visible_camera or l.visible_glossy or l.visible_transmission)
    ]

    packed_imgs, unpacked_imgs = [], []
    for img in bpy.data.images:
        if img.source == "GENERATED" or img.name in ("Render Result", "Viewer Node"):
            continue
        (packed_imgs if img.packed_file is not None else unpacked_imgs).append(img.name)

    glass_mats = {}
    for mat in bpy.data.materials:
        if "glass" in mat.name.lower() and mat.use_nodes:
            ntypes = sorted(set(n.bl_idname for n in mat.node_tree.nodes))
            glass_mats[mat.name] = {
                "node_types": ntypes,
                "has_bsdf_glass": "ShaderNodeBsdfGlass" in ntypes,
                "has_light_path_bypass": "ShaderNodeLightPath" in ntypes,
            }

    bmin = Vector((1e9, 1e9, 1e9))
    bmax = Vector((-1e9, -1e9, -1e9))
    tot_v = tot_p = 0
    for o in mesh_objs:
        tot_v += len(o.data.vertices)
        tot_p += len(o.data.polygons)
        for corner in o.bound_box:
            wc = o.matrix_world @ Vector(corner)
            bmin.x = min(bmin.x, wc.x); bmin.y = min(bmin.y, wc.y); bmin.z = min(bmin.z, wc.z)
            bmax.x = max(bmax.x, wc.x); bmax.y = max(bmax.y, wc.y); bmax.z = max(bmax.z, wc.z)

    s5d, s5s, s6d, s6s, gcnt, blocked = run_sat_and_glazing(mesh_objs)

    report = {
        "building_id": ASSET_ID,
        "revision": "r02",
        "asset_path": BLEND_REL,
        "asset_sha256": sha,
        "scene": scene.name,
        "expected_scene": f"Building_{ASSET_ID}",
        "collection": col.name if col else None,
        "root_exists": root is not None,
        "root_location": [round(x, 4) for x in root.location] if root else None,
        "object_count": len(col_objs),
        "mesh_objects": len(mesh_objs),
        "light_objects": len(light_objs),
        "total_vertices": tot_v,
        "total_polygons": tot_p,
        "stray_objects": stray,
        "cameras_in_saved_file": cams,
        "fonts_in_saved_file": fonts,
        "bad_visible_lights": bad_lights,
        "packed_images": sorted(packed_imgs),
        "unpacked_images": sorted(unpacked_imgs),
        "external_libraries": [lib.filepath for lib in bpy.data.libraries],
        "bounds_min": [round(bmin.x, 4), round(bmin.y, 4), round(bmin.z, 4)],
        "bounds_max": [round(bmax.x, 4), round(bmax.y, 4), round(bmax.z, 4)],
        "size_m": [round(bmax.x - bmin.x, 4), round(bmax.y - bmin.y, 4), round(bmax.z - bmin.z, 4)],
        "sat_5mm_diff_count": len(s5d),
        "sat_5mm_same_count": len(s5s),
        "sat_6mm_diff_count": len(s6d),
        "sat_6mm_same_count": len(s6s),
        "sat_6mm_diff_samples": s6d[:15],
        "sat_6mm_same_samples": s6s[:15],
        "glazing_panes_checked": gcnt,
        "blocked_glazing_count": len(blocked),
        "blocked_glazing_samples": blocked[:15],
        "glass_materials": glass_mats,
        "blender": bpy.app.version_string,
    }
    os.makedirs(os.path.abspath(OUT_ROOT), exist_ok=True)
    out_json = os.path.abspath(os.path.join(OUT_ROOT, "fresh_open_check.json"))
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"[R02 AUDIT] sha={sha} d5={len(s5d)} s5={len(s5s)} d6={len(s6d)} s6={len(s6s)} blk={len(blocked)}/{gcnt} badL={len(bad_lights)} packed={len(packed_imgs)} unpacked={len(unpacked_imgs)}", flush=True)
    if s6d:
        print("  DIFF_SAMPLES:", s6d[:6], flush=True)
    if s6s:
        print("  SAME_SAMPLES:", s6s[:6], flush=True)
    if blocked:
        print("  BLOCKED_SAMPLES:", blocked[:6], flush=True)
    return report


def setup_world_and_cycles(scene, exposure=0.0, samples=24, res=(960, 640), bg_strength=0.16, sun_rot_deg=210.0, sun_elev_deg=36.0):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.035
    scene.cycles.use_light_tree = False
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 6

    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = exposure
    scene.view_settings.gamma = 1.0

    world = bpy.data.worlds.new("PGH_R02_World")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = bg_strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_rot_deg)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return bg, sky


def add_review_ground(scene):
    mesh = bpy.data.meshes.new("ReviewGround")
    rects = [
        (-220.0, -28.60, -220.0, 220.0),
        ( 29.05,  220.0, -220.0, 220.0),
        (-28.60,  29.05, -220.0, -41.90),
        (-28.60,  29.05,   42.00, 220.0),
        ( 25.95,  29.05,  -41.90,  -3.90),
        ( 25.95,  29.05,   12.45,  42.00),
    ]
    verts, faces = [], []
    for u0, u1, v0, v1 in rects:
        b = len(verts)
        verts.extend([uvz(u0, v0, -0.02), uvz(u1, v0, -0.02), uvz(u1, v1, -0.02), uvz(u0, v1, -0.02)])
        faces.append((b, b + 1, b + 2, b + 3))
    b = len(verts)
    verts.extend([uvz(-28.60, 33.75, -0.02), uvz(-20.30, 42.00, -0.02), uvz(-28.60, 42.00, -0.02)])
    faces.append((b, b + 1, b + 2))
    mesh.from_pydata(verts, [], faces)
    g_obj = bpy.data.objects.new("ReviewGround", mesh)
    scene.collection.objects.link(g_obj)
    mat = bpy.data.materials.new("ReviewGroundMat")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.17, 0.17, 0.16, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    g_obj.data.materials.append(mat)
    return g_obj


def set_camera_lookat(cam_obj, eye_uvz, target_uvz, lens=28.0, ortho_scale=None, clip_start=0.05, clip_end=600.0):
    eye = uvz(*eye_uvz)
    tgt = uvz(*target_uvz)
    cam_obj.location = eye
    direction = (tgt - eye).normalized()
    if abs(direction.z) > 0.999:
        cam_obj.rotation_euler = (0.0, 0.0, ANG_U)
    else:
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = clip_start
    cam_obj.data.clip_end = clip_end


def render_cutaway_plan(blend_abs, out_path, z_min, z_max):
    bpy.ops.wm.open_mainfile(filepath=blend_abs)
    scene = bpy.context.scene
    setup_world_and_cycles(scene, exposure=0.10, samples=20, res=(820, 960), bg_strength=0.18, sun_rot_deg=210.0)
    for obj in list(bpy.data.objects):
        if obj.type != "MESH":
            continue
        mw = obj.matrix_world
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
        if z_max is not None:
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_max), plane_no=(0, 0, 1), clear_outer=True)
        if z_min is not None:
            geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_min), plane_no=(0, 0, -1), clear_outer=True)
        bmesh.ops.transform(bm, matrix=mw.inverted(), verts=bm.verts)
        bm.to_mesh(obj.data)
        bm.free()
    cam_d = bpy.data.cameras.new("PlanCam")
    cam_o = bpy.data.objects.new("PlanCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    set_camera_lookat(cam_o, (-0.5, 0.0, 90.0), (-0.5, 0.0, 0.0), ortho_scale=96.0)
    scene.render.filepath = os.path.abspath(out_path)
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"[PLAN] {os.path.basename(out_path)} in {time.time()-t0:.1f}s", flush=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    mode = argv[0] if argv else "all"

    blend_abs = os.path.abspath(BLEND_REL)
    os.makedirs(os.path.abspath(EXT_DIR), exist_ok=True)
    os.makedirs(os.path.abspath(INT_DIR), exist_ok=True)
    os.makedirs(os.path.abspath(PROBE_DIR), exist_ok=True)

    if mode in ("all", "audit"):
        run_fresh_open_audit()
        if mode == "audit":
            return

    ext_views = [
        ("ext_01_sw_hero_harrison_clinic.png",  (-54.0, -72.0, 3.2),  (-14.0, -24.0, 8.2), 28.0, None, 165.0),
        ("ext_02_south_harrison_facade.png",    (-1.5, -80.0, 3.2),   (-1.5, -41.0, 7.6),  32.0, None, 195.0),
        ("ext_03_se_lyles_porter_oblique.png",  (56.0, -70.0, 3.4),   (16.0, -18.0, 8.8),  28.0, None, 225.0),
        ("ext_04_west_clinic_entry_portal.png", (-56.0, -8.0, 2.8),   (-28.0, -3.5, 6.2),  30.0, None, 145.0),
        ("ext_05_nw_chamfer_tower_hero.png",    (-48.0, 62.0, 3.4),   (-22.0, 36.0, 9.6),  26.0, None, 115.0),
        ("ext_06_north_clinic_4lane_portal.png",(-1.0, 72.0, 3.2),    (-1.0, 41.5, 6.4),   28.0, None, 40.0),
        ("ext_07_ne_corner_east_facade.png",    (56.0, 64.0, 3.6),    (22.0, 22.0, 8.4),   28.0, None, 305.0),
        ("ext_08_east_lyles_core_close.png",    (56.0, 4.0, 3.2),     (27.0, 4.0, 9.2),    30.0, None, 260.0),
        ("ext_09_sw_aerial_oblique.png",        (-78.0, -88.0, 36.0), (-2.0, -2.0, 7.0),   32.0, None, 160.0),
        ("ext_10_ne_aerial_oblique.png",        (78.0, 88.0, 36.0),   (-2.0, 2.0, 7.0),    32.0, None, 320.0),
        ("ext_11_roof_deck_ramp_oblique.png",   (-16.0, -36.0, 15.8), (6.0, 14.0, 13.8),   24.0, None, 175.0),
        ("ext_12_roof_aerial_ortho.png",        (-0.5, 0.0, 120.0),   (-0.5, 0.0, 0.0),    35.0, 96.0, 195.0),
    ]

    int_views = [
        ("int_01_l1_west_entry_gates.png",          (-16.5, -14.5, 1.85), (-27.8, -3.5, 1.55),  22.0),
        ("int_02_l1_ev_charging_clinical.png",      (13.5, -28.5, 1.75),  (24.5, -17.5, 1.40),  22.0),
        ("int_03_l1_east_lyles_elevator_lobby.png", (27.1, 10.6, 1.65),   (26.9, 3.9, 1.45),    19.0),
        ("int_04_l1_nw_chamfer_lobby_stair.png",    (-22.2, 37.8, 1.65),  (-17.4, 38.2, 1.45),  19.0),
        ("int_05_b1_subterranean_deck.png",         (12.0, -36.0, -1.65), (21.5, -18.0, -1.85), 21.0),
        ("int_06_l2_center_sloped_ramp.png",        (-1.2, -33.0, 5.20),  (-1.2, 14.0, 2.40),   22.0),
        ("int_07_l3_west_drive_aisle.png",          (-18.8, -26.0, 8.45), (-21.0, 16.0, 8.20),  22.0),
        ("int_08_sw_glazed_stairwell.png",          (-26.8, -40.2, 8.70), (-25.2, -35.8, 7.60), 19.0),
        ("int_09_l4_north_cross_aisle.png",         (-12.5, 34.0, 11.75), (8.0, 22.0, 11.40),   22.0),
        ("int_10_l5_roof_elevator_vestibule.png",   (14.5, 15.5, 15.10),  (26.5, 6.5, 15.00),   24.0),
    ]

    ext_probes = [
        ("ext_p01_sw_monument_and_shrubs.png",   (-34.0, -56.0, 2.2), (-23.0, -41.5, 2.2), 34.0, 175.0),
        ("ext_p02_west_portal_and_signage.png",  (-42.0, -5.0, 2.4),  (-28.0, -3.5, 2.5),  32.0, 150.0),
        ("ext_p03_east_lyles_portal_check.png",  (40.0, 8.2, 2.0),    (28.5, 8.2, 2.2),    32.0, 255.0),
    ]

    int_probes = [
        ("int_p01_l1_east_lobby_seam.png",       (26.9, 10.2, 1.65),   (26.9, 3.8, 1.50),   20.0),
        ("int_p02_l1_nw_lobby_ceiling_seam.png", (-22.6, 37.2, 1.65),  (-17.4, 38.2, 1.60), 20.0),
        ("int_p03_sw_stairwell_flight.png",      (-26.8, -40.2, 8.65), (-25.2, -35.8, 7.65),20.0),
        ("int_p04_l5_east_vestibule_entry.png",  (17.5, 13.0, 15.05),  (26.8, 7.2, 14.95),  24.0),
        ("int_p05_l1_ramp_south_transition.png", (-1.0, -34.0, 1.80),  (-1.0, -14.0, 0.80), 24.0),
    ]

    plan_views = [
        ("plan_00_b1_cutaway.png", -3.60, -0.45),
        ("plan_01_l1_cutaway.png", -0.25,  3.10),
        ("plan_02_l3_cutaway.png",  6.65,  9.70),
        ("plan_03_l5_roof_plan.png", 10.00, 20.50),
    ]

    if mode in ("all", "probes"):
        bpy.ops.wm.open_mainfile(filepath=blend_abs)
        scene = bpy.context.scene
        bg, sky = setup_world_and_cycles(scene, exposure=0.0, samples=28, res=(960, 640), bg_strength=0.16, sun_rot_deg=175.0)
        add_review_ground(scene)
        cam_d = bpy.data.cameras.new("ProbeCam"); cam_o = bpy.data.objects.new("ProbeCam", cam_d)
        scene.collection.objects.link(cam_o); scene.camera = cam_o
        for obj in bpy.data.objects:
            if obj.type == "LIGHT":
                obj.hide_render = True
        for fname, eye, tgt, lens, srot in ext_probes:
            sky.sun_rotation = math.radians(srot)
            set_camera_lookat(cam_o, eye, tgt, lens=lens)
            scene.render.filepath = os.path.abspath(os.path.join(PROBE_DIR, fname))
            t0 = time.time(); bpy.ops.render.render(write_still=True)
            print(f"[PROBE-EXT] {fname} in {time.time()-t0:.1f}s", flush=True)
        for obj in bpy.data.objects:
            if obj.type == "LIGHT":
                obj.hide_render = False
        bg.inputs["Strength"].default_value = 0.08
        sky.sun_rotation = math.radians(180.0)
        scene.view_settings.exposure = 0.0
        for fname, eye, tgt, lens in int_probes:
            set_camera_lookat(cam_o, eye, tgt, lens=lens)
            scene.render.filepath = os.path.abspath(os.path.join(PROBE_DIR, fname))
            t0 = time.time(); bpy.ops.render.render(write_still=True)
            print(f"[PROBE-INT] {fname} in {time.time()-t0:.1f}s", flush=True)

    if mode in ("all", "ext"):
        bpy.ops.wm.open_mainfile(filepath=blend_abs)
        scene = bpy.context.scene
        bg, sky = setup_world_and_cycles(scene, exposure=0.0, samples=22, res=(900, 600), bg_strength=0.16, sun_rot_deg=195.0)
        add_review_ground(scene)
        for obj in bpy.data.objects:
            if obj.type == "LIGHT":
                obj.hide_render = True
        cam_d = bpy.data.cameras.new("ExtCam"); cam_o = bpy.data.objects.new("ExtCam", cam_d)
        scene.collection.objects.link(cam_o); scene.camera = cam_o
        for fname, eye, tgt, lens, oscale, srot in ext_views:
            sky.sun_rotation = math.radians(srot)
            scene.render.resolution_x, scene.render.resolution_y = (820, 960) if oscale is not None else (900, 600)
            set_camera_lookat(cam_o, eye, tgt, lens=lens, ortho_scale=oscale)
            scene.render.filepath = os.path.abspath(os.path.join(EXT_DIR, fname))
            t0 = time.time(); bpy.ops.render.render(write_still=True)
            print(f"[EXT] {fname} in {time.time()-t0:.1f}s", flush=True)

    if mode in ("all", "int"):
        bpy.ops.wm.open_mainfile(filepath=blend_abs)
        scene = bpy.context.scene
        bg, sky = setup_world_and_cycles(scene, exposure=0.0, samples=24, res=(900, 600), bg_strength=0.08, sun_rot_deg=180.0)
        add_review_ground(scene)
        cam_d = bpy.data.cameras.new("IntCam"); cam_o = bpy.data.objects.new("IntCam", cam_d)
        scene.collection.objects.link(cam_o); scene.camera = cam_o
        for fname, eye, tgt, lens in int_views:
            set_camera_lookat(cam_o, eye, tgt, lens=lens)
            scene.render.filepath = os.path.abspath(os.path.join(INT_DIR, fname))
            t0 = time.time(); bpy.ops.render.render(write_still=True)
            print(f"[INT] {fname} in {time.time()-t0:.1f}s", flush=True)

    if mode in ("all", "plans", "plans_p04"):
        for fname, z0, z1 in plan_views:
            render_cutaway_plan(blend_abs, os.path.join(INT_DIR, fname), z0, z1)

    if mode == "plans_p04":
        bpy.ops.wm.open_mainfile(filepath=blend_abs)
        scene = bpy.context.scene
        bg, sky = setup_world_and_cycles(scene, exposure=0.0, samples=28, res=(960, 640), bg_strength=0.08, sun_rot_deg=180.0)
        add_review_ground(scene)
        cam_d = bpy.data.cameras.new("ProbeCam"); cam_o = bpy.data.objects.new("ProbeCam", cam_d)
        scene.collection.objects.link(cam_o); scene.camera = cam_o
        fname, eye, tgt, lens = int_probes[3]
        set_camera_lookat(cam_o, eye, tgt, lens=lens)
        scene.render.filepath = os.path.abspath(os.path.join(PROBE_DIR, fname))
        t0 = time.time(); bpy.ops.render.render(write_still=True)
        print(f"[PROBE-INT] {fname} in {time.time()-t0:.1f}s", flush=True)

    print("PGH_R02_DONE", flush=True)


if __name__ == "__main__":
    main()
