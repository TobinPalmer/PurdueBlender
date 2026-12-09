"""Independent second-pass review_r01 geometry audit & 8 Cycles probes for Harrison Street Parking Garage (PGH)."""
import hashlib
import json
import math
import os
import time
from collections import Counter, defaultdict

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_harrison_street_parking_garage_823c7d2"
BLEND_REL = f"modular/buildings/{ASSET_ID}.blend"
OUT_DIR = f"audit/{ASSET_ID}/second_pass/review_r01"
RENDER_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDER_DIR, exist_ok=True)

CX = -332.3828
CY = -704.9396
ANG_U = math.radians(-0.945)
UX, UY = math.cos(ANG_U), math.sin(ANG_U)
VX, VY = -UY, UX


def uvz(u, v, z):
    return Vector((CX + u * UX + v * VX, CY + u * UY + v * VY, z))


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

    # Spatial grid bucketing (cell = 1.5m)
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
        if m < 2 or m > 400:
            pass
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
                rec = {
                    "pair": [m1, m2],
                    "objs": [o1, o2],
                    "intra_obj": o1 == o2,
                    "area_m2": round(oa, 4),
                    "plane_delta_mm": round(delta * 1000.0, 2),
                    "pos": [round(0.5 * (c1.x + c2.x), 3), round(0.5 * (c1.y + c2.y), 3), round(0.5 * (c1.z + c2.z), 3)],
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
            # Test inward along -n up to 0.45m from centroid and 4 quarter points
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
                    "normal": [round(n.x, 2), round(n.y, 2), round(n.z, 2)],
                    "hits": hits,
                })

    return sat5_diff, sat5_same, sat6_diff, sat6_same, len(glass_polys), blocked


def add_review_ground(scene):
    mesh = bpy.data.meshes.new("V1_ReviewGround")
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
    obj = bpy.data.objects.new("V1_ReviewGround", mesh)
    scene.collection.objects.link(obj)
    mat = bpy.data.materials.new("V1_ReviewGroundMat")
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.18, 0.19, 0.17, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    obj.data.materials.append(mat)
    return obj


def set_cam(cam, eye_uvz, tgt_uvz, lens=28.0):
    eye = uvz(*eye_uvz)
    tgt = uvz(*tgt_uvz)
    cam.location = eye
    cam.rotation_euler = (tgt - eye).normalized().to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "PERSP"
    cam.data.lens = lens
    cam.data.clip_start = 0.05
    cam.data.clip_end = 500.0


def main():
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

    bad_lights = []
    for l in light_objs:
        if l.visible_camera or l.visible_glossy or l.visible_transmission:
            bad_lights.append({
                "name": l.name,
                "cam": l.visible_camera,
                "glossy": l.visible_glossy,
                "trans": l.visible_transmission,
            })

    packed_imgs, unpacked_imgs = [], []
    for img in bpy.data.images:
        if img.source == "GENERATED" or img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is not None:
            packed_imgs.append(img.name)
        else:
            unpacked_imgs.append(img.name)

    glass_mats = {}
    for mat in bpy.data.materials:
        if "glass" in mat.name.lower() and mat.use_nodes:
            ntypes = sorted(set(n.bl_idname for n in mat.node_tree.nodes))
            glass_mats[mat.name] = {
                "node_types": ntypes,
                "has_bsdf_glass": "ShaderNodeBsdfGlass" in ntypes,
            }

    bmin = Vector((1e9, 1e9, 1e9))
    bmax = Vector((-1e9, -1e9, -1e9))
    tot_v = 0
    tot_p = 0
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
        "sat_6mm_diff_samples": s6d[:10],
        "sat_6mm_same_samples": s6s[:10],
        "glazing_panes_checked": gcnt,
        "blocked_glazing_count": len(blocked),
        "blocked_glazing_samples": blocked[:10],
        "glass_materials": glass_mats,
        "blender": bpy.app.version_string,
    }
    with open(os.path.abspath(os.path.join(OUT_DIR, "inspection_report.json")), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"[V1-PGH] sha={sha[:12]} d5={len(s5d)} s5={len(s5s)} d6={len(s6d)} s6={len(s6s)} blk={len(blocked)}/{gcnt} badL={len(bad_lights)}", flush=True)

    # Setup strict neutral Cycles AgX exposure=0.0
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 36
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.use_light_tree = False
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 4
    scene.render.resolution_x = 1050
    scene.render.resolution_y = 700
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    world = bpy.data.worlds.new("V1_NeutralDay")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.16
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(170.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    add_review_ground(scene)
    cam_d = bpy.data.cameras.new("V1_Cam")
    cam_o = bpy.data.objects.new("V1_Cam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    ext_probes = [
        ("ext_p01_sw_monument_and_shrubs.png",   (-34.0, -56.0, 2.2), (-23.0, -41.5, 2.2), 34.0, 175.0),
        ("ext_p02_west_portal_and_signage.png",  (-42.0, -5.0, 2.4),  (-28.0, -3.5, 2.5),  32.0, 150.0),
        ("ext_p03_east_lyles_portal_check.png",  (40.0, 8.2, 2.0),    (28.5, 8.2, 2.2),    32.0, 255.0),
    ]
    for l in light_objs:
        l.hide_render = True
    for fname, eye, tgt, lens, srot in ext_probes:
        sky.sun_rotation = math.radians(srot)
        set_cam(cam_o, eye, tgt, lens)
        scene.render.filepath = os.path.abspath(os.path.join(RENDER_DIR, fname))
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"[V1-PGH] Rendered {fname} ({time.time()-t0:.1f}s)", flush=True)

    # Strict neutral exposure=0.0 native interior lighting
    for l in light_objs:
        l.hide_render = False
    bg.inputs["Strength"].default_value = 0.08
    sky.sun_rotation = math.radians(180.0)
    scene.view_settings.exposure = 0.0
    int_probes = [
        ("int_p01_l1_east_lobby_seam.png",       (26.9, 10.2, 1.65),   (26.9, 3.8, 1.50),   20.0),
        ("int_p02_l1_nw_lobby_ceiling_seam.png", (-22.6, 37.2, 1.65),  (-17.4, 38.2, 1.60), 20.0),
        ("int_p03_sw_stairwell_flight.png",      (-26.8, -40.2, 8.65), (-25.2, -35.8, 7.65),20.0),
        ("int_p04_l5_east_vestibule_entry.png",  (17.5, 13.0, 15.05),  (26.8, 7.2, 14.95),  24.0),
        ("int_p05_l1_ramp_south_transition.png", (-1.0, -34.0, 1.80),  (-1.0, -14.0, 0.80), 24.0),
    ]
    for fname, eye, tgt, lens in int_probes:
        set_cam(cam_o, eye, tgt, lens)
        scene.render.filepath = os.path.abspath(os.path.join(RENDER_DIR, fname))
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"[V1-PGH] Rendered {fname} ({time.time()-t0:.1f}s)", flush=True)

    print("PGH_R01_VERIFY_DONE", flush=True)


if __name__ == "__main__":
    main()
