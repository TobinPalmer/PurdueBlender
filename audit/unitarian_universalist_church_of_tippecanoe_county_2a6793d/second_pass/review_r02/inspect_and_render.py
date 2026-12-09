"""Independent Second-Pass Visual & Technical Review (review_r02)
for Rank 158: Unitarian Universalist Church of Tippecanoe County
Asset ID: massing_unitarian_universalist_church_of_tippecanoe_county_2a6793d
"""
import hashlib
import json
import math
import os
import sys
import time
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_unitarian_universalist_church_of_tippecanoe_county_2a6793d"
EXPECTED_SHA256 = "d08f2b67f3fba615120daac0f43a034993e24d3caac8741f1e3d997331843173"

ASSET_ABS = os.path.abspath(os.path.join("modular", "buildings", f"{ASSET_ID}.blend"))
BASELINE_ABS = os.path.abspath(os.path.join("audit", ASSET_ID, "second_pass", "baseline", "baseline.blend"))
REV_DIR = os.path.abspath(os.path.join("audit", ASSET_ID, "second_pass", "review_r02"))
OUT_DIR = os.path.join(REV_DIR, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

# Local coordinate grids (orthogonal Meridian/Smiley grid & +41.57 deg diagonal wing grid)
OX, OY = 360.0464, 713.0101
THETA = math.radians(-0.75)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

OX2, OY2 = 396.4387, 722.1486
THETA2 = math.radians(41.57)
COS_2, SIN_2 = math.cos(THETA2), math.sin(THETA2)

CX, CY = 388.0, 734.0


def uvz(u, v, z):
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))


def pqz(p, q, z):
    return Vector((OX2 + p * COS_2 - q * SIN_2, OY2 + p * SIN_2 + q * COS_2, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def poly_clip_2d(subject, clip_poly):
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
    for i in range(len(clip_poly)):
        a, b = clip_poly[i], clip_poly[(i + 1) % len(clip_poly)]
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


def run_audit():
    actual_sha = sha256_file(ASSET_ABS)
    baseline_bounds = None
    if os.path.isfile(BASELINE_ABS):
        bpy.ops.wm.open_mainfile(filepath=BASELINE_ABS)
        mn_b = Vector((1e9, 1e9, 1e9))
        mx_b = Vector((-1e9, -1e9, -1e9))
        for ob in bpy.context.scene.objects:
            if ob.type == "MESH":
                mw = ob.matrix_world
                for v in ob.data.vertices:
                    wp = mw @ v.co
                    mn_b.x, mn_b.y, mn_b.z = min(mn_b.x, wp.x), min(mn_b.y, wp.y), min(mn_b.z, wp.z)
                    mx_b.x, mx_b.y, mx_b.z = max(mx_b.x, wp.x), max(mx_b.y, wp.y), max(mx_b.z, wp.z)
        baseline_bounds = {
            "file": "baseline.blend",
            "x": [round(mn_b.x, 4), round(mx_b.x, 4)],
            "y": [round(mn_b.y, 4), round(mx_b.y, 4)],
            "z": [round(mn_b.z, 4), round(mx_b.z, 4)],
        }

    bpy.ops.wm.open_mainfile(filepath=ASSET_ABS)
    sc = bpy.context.scene
    all_collections = [c.name for c in bpy.data.collections]
    col = bpy.data.collections.get(COL_NAME)
    if col is None:
        raise RuntimeError(f"Missing collection {COL_NAME}")

    col_objs = list(col.objects)
    col_names = {o.name for o in col_objs}
    stray = [o.name for o in sc.objects if o.name not in col_names]
    meshes = [o for o in col_objs if o.type == "MESH"]
    lights = [o for o in col_objs if o.type == "LIGHT"]
    cameras = [o for o in col_objs if o.type == "CAMERA"]
    empties = [o for o in col_objs if o.type == "EMPTY"]
    font_objs = [o.name for o in sc.objects if o.type == "FONT"]

    root = bpy.data.objects.get(ROOT_NAME)
    root_loc = [round(c, 6) for c in root.location] if root else None
    root_rot = [round(c, 6) for c in root.rotation_euler] if root else None
    root_scale = [round(c, 6) for c in root.scale] if root else None
    unparented = [o.name for o in col_objs if o != root and o.parent != root]

    bad_lights = [
        o.name for o in lights
        if o.visible_camera or o.visible_glossy or o.visible_transmission
    ]
    light_summary = {
        "count": len(lights),
        "types": sorted({o.data.type for o in lights}),
        "bad_visible_lights": bad_lights,
        "min_energy": round(min((o.data.energy for o in lights), default=0.0), 2),
        "max_energy": round(max((o.data.energy for o in lights), default=0.0), 2),
    }

    packed_images = []
    unpacked_images = []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is not None:
            packed_images.append({"name": img.name, "size": list(img.size)})
        elif img.filepath:
            unpacked_images.append({"name": img.name, "filepath": img.filepath})

    all_fonts = [ft.name for ft in bpy.data.fonts]
    external_fonts = [ft.name for ft in bpy.data.fonts if ft.filepath and ft.filepath != "<builtin>"]
    external_libs = [lb.filepath for lb in bpy.data.libraries]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_faces = 0
    mesh_info = []

    tris_data = []
    opaque_verts = []
    opaque_polys = []
    opaque_meta = []
    glazing_polys = []

    for ob in meshes:
        me = ob.data
        mw = ob.matrix_world
        nv, nf = len(me.vertices), len(me.polygons)
        total_verts += nv
        total_faces += nf
        om = Vector((1e9, 1e9, 1e9))
        ox = Vector((-1e9, -1e9, -1e9))
        for v in me.vertices:
            wp = mw @ v.co
            mn.x, mn.y, mn.z = min(mn.x, wp.x), min(mn.y, wp.y), min(mn.z, wp.z)
            mx.x, mx.y, mx.z = max(mx.x, wp.x), max(mx.y, wp.y), max(mx.z, wp.z)
            om.x, om.y, om.z = min(om.x, wp.x), min(om.y, wp.y), min(om.z, wp.z)
            ox.x, ox.y, ox.z = max(ox.x, wp.x), max(ox.y, wp.y), max(ox.z, wp.z)
        mats = [m.name if m else "<None>" for m in me.materials]
        mesh_info.append({
            "name": ob.name,
            "verts": nv,
            "faces": nf,
            "materials": len(mats),
            "bounds_z": [round(om.z, 3), round(ox.z, 3)],
        })

        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.faces.ensure_lookup_table()
        for f in bm.faces:
            area = f.calc_area()
            if area < 1e-4:
                continue
            mat_name = mats[f.material_index] if f.material_index < len(mats) else "<None>"
            n = f.normal
            if n.length < 1e-6:
                continue
            n = n.normalized()
            pts3 = [v.co.copy() for v in f.verts]
            c = (pts3[0] + pts3[1] + pts3[2]) / 3.0

            ml = mat_name.lower()
            is_glass = ("glass" in ml or "glaz" in ml or "window" in ml)
            if is_glass:
                if abs(n.z) < 0.35 and area > 0.05:
                    du = (c.x - OX) * COS_T + (c.y - OY) * SIN_T
                    dv = -(c.x - OX) * SIN_T + (c.y - OY) * COS_T
                    glazing_polys.append((ob.name, mat_name, c, n, area, du, dv))
            else:
                base_i = len(opaque_verts)
                opaque_verts.extend(pts3)
                opaque_polys.append((base_i, base_i + 1, base_i + 2))
                opaque_meta.append((ob.name, mat_name))

            nkey = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            rel_pts = [Vector((p.x - CX, p.y - CY, p.z)) for p in pts3]
            rel_c = (rel_pts[0] + rel_pts[1] + rel_pts[2]) / 3.0
            d = n.dot(rel_c)
            tris_data.append((nkey, d, n, mat_name, ob.name, rel_pts, c))
        bm.free()

    buckets = {}
    for td in tris_data:
        buckets.setdefault(td[0], []).append(td)

    diff_mat_overlaps_4mm = []
    diff_mat_overlaps_6mm = []
    cross_obj_same_mat_overlaps_4mm = []
    cross_obj_same_mat_overlaps_6mm = []

    for nkey, items in buckets.items():
        if len(items) < 2:
            continue
        items.sort(key=lambda x: x[1])
        n_ref = items[0][2]
        ref = Vector((0, 0, 1)) if abs(n_ref.z) < 0.9 else Vector((1, 0, 0))
        t1 = n_ref.cross(ref).normalized()
        t2 = n_ref.cross(t1).normalized()
        proj = []
        for it in items:
            p2 = [(p.dot(t1), p.dot(t2)) for p in it[5]]
            if (p2[1][0] - p2[0][0]) * (p2[2][1] - p2[0][1]) - (p2[1][1] - p2[0][1]) * (p2[2][0] - p2[0][0]) < 0:
                p2 = [p2[0], p2[2], p2[1]]
            xs = [q[0] for q in p2]
            ys = [q[1] for q in p2]
            proj.append((p2, (min(xs), max(xs), min(ys), max(ys))))
        m = len(items)
        for i in range(m):
            _, di, ni, mi, obi, _, ci = items[i]
            p2i, bi = proj[i]
            for j in range(i + 1, m):
                _, dj, nj, mj, obj, _, cj = items[j]
                if abs(dj - di) > 0.020:
                    break
                same_mat = (mi == mj)
                same_obj = (obi == obj)
                if same_mat and same_obj:
                    continue
                if ni.dot(nj) < 0.995:
                    continue
                dist = abs(ni.dot(cj - ci))
                if dist > 0.006:
                    continue
                p2j, bj = proj[j]
                if bi[1] <= bj[0] + 1e-5 or bj[1] <= bi[0] + 1e-5 or bi[3] <= bj[2] + 1e-5 or bj[3] <= bi[2] + 1e-5:
                    continue
                if abs(ni.z) > 0.98 and ci.z <= 0.02 and cj.z <= 0.02:
                    continue
                clipped = poly_clip_2d(p2i, p2j)
                if len(clipped) < 3:
                    continue
                oa = poly_area_2d(clipped)
                if oa < 0.004:
                    continue
                rec = {
                    "obj_a": obi, "mat_a": mi, "obj_b": obj, "mat_b": mj,
                    "dist_mm": round(dist * 1000.0, 2),
                    "area_m2": round(oa, 4),
                    "pos_xyz": [round((ci.x + cj.x) * 0.5, 3), round((ci.y + cj.y) * 0.5, 3), round((ci.z + cj.z) * 0.5, 3)],
                }
                if not same_mat:
                    diff_mat_overlaps_6mm.append(rec)
                    if dist <= 0.004:
                        diff_mat_overlaps_4mm.append(rec)
                else:
                    cross_obj_same_mat_overlaps_6mm.append(rec)
                    if dist <= 0.004:
                        cross_obj_same_mat_overlaps_4mm.append(rec)

    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    ext_glazing_count = 0
    blocked_glazing = []
    for obn, matn, c, n, area, du, dv in glazing_polys:
        h_pos = bvh.ray_cast(c + n * 0.02, n, 25.0)
        h_neg = bvh.ray_cast(c - n * 0.02, -n, 25.0)
        in_hit = None
        if h_pos[0] is None and h_neg[0] is not None:
            in_hit = h_neg
        elif h_neg[0] is None and h_pos[0] is not None:
            in_hit = h_pos
        elif h_pos[0] is None and h_neg[0] is None:
            ext_glazing_count += 1
            continue
        else:
            continue
        ext_glazing_count += 1
        hit_loc, hit_norm, hit_idx, hit_dist = in_hit
        if 0.015 < hit_dist < 0.25:
            hob, hmat = opaque_meta[hit_idx]
            hm_l = hmat.lower()
            if not any(k in hm_l for k in ("mullion", "frame", "shade", "blind", "aluminum", "metal", "steel", "bronze", "brass", "chalice", "lead")):
                blocked_glazing.append({
                    "glass_obj": obn, "glass_mat": matn,
                    "hit_obj": hob, "hit_mat": hmat,
                    "dist_m": round(hit_dist, 4),
                    "uvz": [round(du, 2), round(dv, 2), round(c.z, 2)],
                })

    report = {
        "building_id": ASSET_ID,
        "revision": "revision_r02",
        "asset_path": f"modular/buildings/{ASSET_ID}.blend",
        "asset_sha256": actual_sha,
        "expected_sha256": EXPECTED_SHA256,
        "sha256_match": actual_sha == EXPECTED_SHA256,
        "scene_name": sc.name,
        "scene_match": sc.name == SCENE_NAME,
        "collections": all_collections,
        "only_target_collection": all_collections == [COL_NAME],
        "collection_name": col.name,
        "root_name": root.name if root else None,
        "root_location": root_loc,
        "root_rotation": root_rot,
        "root_scale": root_scale,
        "unparented_objects": unparented,
        "object_count": len(col_objs),
        "mesh_count": len(meshes),
        "empty_count": len(empties),
        "camera_count": len(cameras),
        "font_objects": font_objs,
        "stray_objects": stray,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "material_count": len(bpy.data.materials),
        "lights": light_summary,
        "packed_images": packed_images,
        "unpacked_images": unpacked_images,
        "all_fonts": all_fonts,
        "external_fonts": external_fonts,
        "external_libs": external_libs,
        "world_bounds": {
            "x": [round(mn.x, 4), round(mx.x, 4)],
            "y": [round(mn.y, 4), round(mx.y, 4)],
            "z": [round(mn.z, 4), round(mx.z, 4)],
            "dx": round(mx.x - mn.x, 4),
            "dy": round(mx.y - mn.y, 4),
            "dz": round(mx.z - mn.z, 4),
        },
        "baseline_bounds": baseline_bounds,
        "non_ground_diff_mat_coplanar_4mm": len(diff_mat_overlaps_4mm),
        "non_ground_diff_mat_coplanar_6mm": len(diff_mat_overlaps_6mm),
        "diff_mat_coplanar_samples": diff_mat_overlaps_6mm[:25],
        "non_ground_cross_obj_same_mat_coplanar_4mm": len(cross_obj_same_mat_overlaps_4mm),
        "non_ground_cross_obj_same_mat_coplanar_6mm": len(cross_obj_same_mat_overlaps_6mm),
        "cross_obj_same_mat_coplanar_samples": cross_obj_same_mat_overlaps_6mm[:25],
        "exterior_glazing_tris_checked": ext_glazing_count,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:25],
        "meshes": mesh_info,
    }
    with open(os.path.join(REV_DIR, "inspection_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(
        f"[REVIEW r02 UUCTC] SHA_OK={report['sha256_match']} objs={report['object_count']} "
        f"stray={len(stray)} fonts={len(all_fonts)} bad_lights={len(bad_lights)} "
        f"SAT_diff(4/6)={len(diff_mat_overlaps_4mm)}/{len(diff_mat_overlaps_6mm)} "
        f"SAT_cross_same(4/6)={len(cross_obj_same_mat_overlaps_4mm)}/{len(cross_obj_same_mat_overlaps_6mm)} "
        f"blocked_glazing={len(blocked_glazing)}/{ext_glazing_count}",
        flush=True,
    )
    return sc


def setup_world(sc, sun_elev=35.0, sun_rot=225.0, strength=0.16, exposure=0.0):
    w = sc.world or bpy.data.worlds.new("Rev2_Sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev)
    sky.sun_rotation = math.radians(sun_rot)
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    sc.view_settings.exposure = exposure
    sc.view_settings.gamma = 1.0


def configure_cycles(sc, use_metal=True, samples=48, res_x=1280, res_y=800):
    sc.render.engine = "CYCLES"
    if use_metal:
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            prefs.compute_device_type = "METAL"
            prefs.get_devices()
            gpu_found = False
            for d in prefs.devices:
                if d.type == "METAL":
                    d.use = True
                    gpu_found = True
                else:
                    d.use = False
            sc.cycles.device = "GPU" if gpu_found else "CPU"
        except Exception as exc:
            print(f"[CYCLES] METAL init failed ({exc}), falling back to CPU", flush=True)
            sc.cycles.device = "CPU"
    else:
        sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    print(f"[CYCLES] device={sc.cycles.device} samples={samples} res={res_x}x{res_y}", flush=True)


def render_probes(sc):
    use_metal = "--cpu" not in sys.argv
    configure_cycles(sc, use_metal=use_metal, samples=48, res_x=1280, res_y=800)

    cam_d = bpy.data.cameras.new("_rev2_cam")
    cam_d.clip_start = 0.08
    cam_d.clip_end = 350.0
    cam = bpy.data.objects.new("_rev2_cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    me = bpy.data.meshes.new("_rev2_gnd")
    bm = bmesh.new()
    s = 220.0
    bm.faces.new([
        bm.verts.new(Vector((CX - s, CY - s, -0.015))),
        bm.verts.new(Vector((CX + s, CY - s, -0.015))),
        bm.verts.new(Vector((CX + s, CY + s, -0.015))),
        bm.verts.new(Vector((CX - s, CY + s, -0.015))),
    ])
    bm.to_mesh(me)
    bm.free()
    gm = bpy.data.materials.new("_rev2_gnd_mat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.24, 0.25, 0.22, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.93
    me.materials.append(gm)
    gnd = bpy.data.objects.new("_rev2_gnd", me)
    sc.collection.objects.link(gnd)

    def shoot(fname, pos_w, tgt_w, lens=26.0):
        t0 = time.time()
        cam.location = pos_w
        cam.rotation_euler = (tgt_w - pos_w).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        sc.render.filepath = os.path.join(OUT_DIR, fname)
        bpy.ops.render.render(write_still=True)
        print(f"[PROBE r02] {fname} done in {time.time() - t0:.1f}s", flush=True)

    # 4 Fresh Independent Exterior Probes verifying EXT-1 & EXT-2
    ext_probes = [
        ("ext_01_west_signage_chalice_closeup.png",  uvz(-10.8, 22.8, 2.6),  uvz(2.2,  31.2, 4.4), 25.0, 32.0, 235.0),
        ("ext_02_diagonal_roof_junction_caps.png",   uvz(25.2,   5.5, 11.5), uvz(37.2, 26.8, 5.2), 34.0, 38.0, 200.0),
        ("ext_03_se_parapet_v09_and_kitchen.png",    uvz(54.0,  -4.0, 12.5), uvz(37.5, 21.5, 4.2), 30.0, 36.0, 155.0),
        ("ext_04_nw_sanctuary_stair_window.png",     uvz(-14.0, 58.0,  7.0), uvz(12.0, 36.5, 4.3), 28.0, 34.0, 210.0),
    ]
    for fn, p, t, l, el, rot in ext_probes:
        setup_world(sc, sun_elev=el, sun_rot=rot, strength=0.16, exposure=0.0)
        shoot(fn, p, t, l)

    # 9 Fresh Independent Interior Probes verifying INT-1 through INT-6
    setup_world(sc, sun_elev=34.0, sun_rot=230.0, strength=0.16, exposure=0.0)
    int_probes = [
        ("int_01_sanctuary_cedar_v_chancel.png",         uvz(19.5, 33.5, 1.85), uvz(31.5, 37.8, 3.20), 22.0),
        ("int_02_narthex_north_stair_guardrail.png",     uvz(3.3,  31.6, 1.75), uvz(6.4,  41.2, 2.65), 20.0),
        ("int_03_foyer_gallery_nw_skylight.png",         uvz(9.8,  22.5, 1.68), uvz(2.9,  29.2, 2.25), 19.0),
        ("int_04_fellowship_sealed_bulkhead.png",        pqz(18.0, 12.0, 2.10), pqz(6.2,   6.5, 2.40), 20.0),
        ("int_05_kitchen_range_coolers_windows.png",     pqz(1.4,   7.5, 1.75), pqz(6.2,   1.8, 1.45), 19.0),
        ("int_06_ada_restroom_doors_and_sinks.png",      uvz(28.5, 25.0, 1.52), uvz(30.2, 29.8, 1.10), 19.0),
        ("int_07_room_101_103_piano_kitchenette.png",    uvz(1.4,   5.2, 1.65), uvz(5.8,  12.8, 1.35), 20.0),
        ("int_08_library_bookcases_meditation.png",      uvz(22.5, 25.0, 1.62), uvz(27.4, 29.5, 1.25), 19.0),
        ("int_09_re_classroom_102_detail.png",           uvz(10.3,  3.8, 1.65), uvz(15.3,  8.8, 1.30), 19.0),
    ]
    for fn, p, t, l in int_probes:
        shoot(fn, p, t, l)


if __name__ == "__main__":
    sc = run_audit()
    if "--audit-only" not in sys.argv:
        render_probes(sc)
        print("[REVIEW r02 UUCTC] All independent probes complete!", flush=True)
