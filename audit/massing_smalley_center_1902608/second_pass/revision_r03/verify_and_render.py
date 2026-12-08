"""Second-pass revision_r03 technical verifier (including diff-mat AND cross-object same-mat SAT!)
& targeted Cycles verification renderer for Rank 162: John C. Smalley Center (massing_smalley_center_1902608).
"""
import bpy
import bmesh
import hashlib
import json
import math
import os
import sys
import time
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_smalley_center_1902608"
ASSET_REL = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")
ASSET_ABS = os.path.abspath(ASSET_REL)
BASELINE_BLEND = os.path.abspath(os.path.join("audit", ASSET_ID, "second_pass", "baseline", "baseline.blend"))
REV_DIR = os.path.abspath(os.path.join("audit", ASSET_ID, "second_pass", "revision_r03"))
EXT_DIR = os.path.join(REV_DIR, "renders_exterior")
INT_DIR = os.path.join(REV_DIR, "renders_interior")
os.makedirs(EXT_DIR, exist_ok=True)
os.makedirs(INT_DIR, exist_ok=True)

SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

OX, OY = -830.4545, -51.4028
THETA = math.radians(-1.572394)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uvz(u, v, z):
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))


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
    baseline_bounds = None
    if os.path.isfile(BASELINE_BLEND):
        bpy.ops.wm.open_mainfile(filepath=BASELINE_BLEND)
        mn_b = Vector((1e9, 1e9, 1e9))
        mx_b = Vector((-1e9, -1e9, -1e9))
        for ob in bpy.context.scene.objects:
            if ob.type == 'MESH':
                mw = ob.matrix_world
                for v in ob.data.vertices:
                    wp = mw @ v.co
                    mn_b.x, mn_b.y, mn_b.z = min(mn_b.x, wp.x), min(mn_b.y, wp.y), min(mn_b.z, wp.z)
                    mx_b.x, mx_b.y, mx_b.z = max(mx_b.x, wp.x), max(mx_b.y, wp.y), max(mx_b.z, wp.z)
        baseline_bounds = {
            "x": [round(mn_b.x, 4), round(mx_b.x, 4)],
            "y": [round(mn_b.y, 4), round(mx_b.y, 4)],
            "z": [round(mn_b.z, 4), round(mx_b.z, 4)],
        }

    bpy.ops.wm.open_mainfile(filepath=ASSET_ABS)
    sc = bpy.context.scene
    all_cols = [c.name for c in bpy.data.collections]
    col = bpy.data.collections.get(COL_NAME)
    if col is None:
        raise RuntimeError(f"Missing collection {COL_NAME}")

    col_objs = list(col.objects)
    col_names = {o.name for o in col_objs}
    stray = [o.name for o in sc.objects if o.name not in col_names]
    meshes = [o for o in col_objs if o.type == 'MESH']
    lights = [o for o in col_objs if o.type == 'LIGHT']
    cameras = [o for o in col_objs if o.type == 'CAMERA']
    empties = [o for o in col_objs if o.type == 'EMPTY']
    font_objects = [o.name for o in bpy.data.objects if o.type == 'FONT']

    root = bpy.data.objects.get(ROOT_NAME)
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
    images = [img.name for img in bpy.data.images if img.name not in ("Render Result", "Viewer Node")]
    external_fonts = [ft.name for ft in bpy.data.fonts if ft.filepath and ft.filepath != "<builtin>"]
    all_fonts = [ft.name for ft in bpy.data.fonts]
    external_libs = [lb.filepath for lb in bpy.data.libraries]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts, total_faces = 0, 0
    mesh_info = []
    tris_data = []
    opaque_verts, opaque_polys, opaque_meta = [], [], []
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
            "name": ob.name, "verts": nv, "faces": nf,
            "materials": len(mats), "bounds_z": [round(om.z, 3), round(ox.z, 3)],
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
            is_glass = ("glass" in mat_name.lower() or "glaz" in mat_name.lower() or "window" in mat_name.lower())
            if is_glass:
                if abs(n.z) < 0.35 and area > 0.05:
                    rx, ry = c.x - OX, c.y - OY
                    du = rx * COS_T + ry * SIN_T
                    dv = -rx * SIN_T + ry * COS_T
                    glazing_polys.append((ob.name, mat_name, c, n, area, du, dv))
            else:
                base_i = len(opaque_verts)
                opaque_verts.extend(pts3)
                opaque_polys.append((base_i, base_i + 1, base_i + 2))
                opaque_meta.append((ob.name, mat_name))

            nkey = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            rel_pts = [Vector((p.x - OX, p.y - OY, p.z)) for p in pts3]
            rel_c = (rel_pts[0] + rel_pts[1] + rel_pts[2]) / 3.0
            d = n.dot(rel_c)
            tris_data.append((nkey, d, n, mat_name, ob.name, rel_pts, c))
        bm.free()

    buckets = {}
    for td in tris_data:
        buckets.setdefault(td[0], []).append(td)

    diff_4mm, diff_6mm = [], []
    cross_same_4mm, cross_same_6mm = [], []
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
                if mi == mj and obi == obj:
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
                rx, ry = (ci.x + cj.x) * 0.5 - OX, (ci.y + cj.y) * 0.5 - OY
                rec = {
                    "obj_a": obi, "mat_a": mi, "obj_b": obj, "mat_b": mj,
                    "dist_mm": round(dist * 1000.0, 2), "area_m2": round(oa, 4),
                    "uvz": [round(rx * COS_T + ry * SIN_T, 3), round(-rx * SIN_T + ry * COS_T, 3), round((ci.z + cj.z) * 0.5, 3)],
                }
                if mi != mj:
                    diff_6mm.append(rec)
                    if dist <= 0.004:
                        diff_4mm.append(rec)
                else:
                    cross_same_6mm.append(rec)
                    if dist <= 0.004:
                        cross_same_4mm.append(rec)

    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    ext_glazing_count = 0
    blocked_glazing = []
    for obn, matn, c, n, area, du, dv in glazing_polys:
        h_pos = bvh.ray_cast(c + n * 0.02, n, 20.0)
        h_neg = bvh.ray_cast(c - n * 0.02, -n, 20.0)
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
            if not any(k in hm_l for k in ("mullion", "frame", "shade", "blind", "aluminum", "metal", "steel", "bronze")):
                blocked_glazing.append({
                    "glass_obj": obn, "glass_mat": matn, "hit_obj": hob, "hit_mat": hmat,
                    "dist_m": round(hit_dist, 4), "uvz": [round(du, 2), round(dv, 2), round(c.z, 2)],
                })

    report = {
        "building_id": ASSET_ID,
        "rank": 162,
        "building_name": "John C. Smalley Center for Housing and Food Services Administration (SMLY)",
        "revision": "revision_r03",
        "asset_path": ASSET_REL,
        "asset_sha256": sha256_file(ASSET_ABS),
        "scene_name": sc.name,
        "scene_match": sc.name == SCENE_NAME,
        "collections": all_cols,
        "only_target_collection": all_cols == [COL_NAME],
        "root_name": root.name if root else None,
        "object_count": len(col_objs),
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "bad_visible_lights": bad_lights,
        "camera_count": len(cameras),
        "empty_count": len(empties),
        "font_objects": font_objects,
        "stray_objects": stray,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "material_count": len(bpy.data.materials),
        "images": images,
        "external_fonts": external_fonts,
        "all_fonts": all_fonts,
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
        "sat_coplanar_4mm": len(diff_4mm),
        "sat_coplanar_6mm": len(diff_6mm),
        "cross_obj_same_mat_sat_4mm": len(cross_same_4mm),
        "cross_obj_same_mat_sat_6mm": len(cross_same_6mm),
        "coplanar_samples": (diff_6mm + cross_same_6mm)[:25],
        "exterior_glazing_tris_checked": ext_glazing_count,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:25],
        "meshes": mesh_info,
    }
    print(f"[AUDIT SMALLEY r03] SHA={report['asset_sha256'][:16]}... "
          f"cols={all_cols} objs={len(col_objs)} stray={len(stray)} cams={len(cameras)} "
          f"bad_lights={len(bad_lights)} imgs={len(images)} font_objs={len(font_objects)} "
          f"ext_fonts={len(external_fonts)} all_fonts={len(all_fonts)} "
          f"diffSAT4={len(diff_4mm)} diffSAT6={len(diff_6mm)} "
          f"crossSameSAT4={len(cross_same_4mm)} crossSameSAT6={len(cross_same_6mm)} "
          f"blocked_glazing={len(blocked_glazing)}/{ext_glazing_count}", flush=True)
    for r in (diff_6mm + cross_same_6mm)[:15]:
        print("  SAT:", r, flush=True)
    for r in blocked_glazing[:15]:
        print("  BLOCKED:", r, flush=True)
    return sc, report


def setup_world(sc, sun_elev=36.0, sun_rot=145.0, strength=0.16, exposure=0.0):
    w = sc.world or bpy.data.worlds.new("SM_AuditSky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev)
    sky.sun_rotation = math.radians(sun_rot)
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Base Contrast'
    sc.view_settings.exposure = exposure
    sc.view_settings.gamma = 1.0


def render_targeted(sc, report, skip_render=False):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 48
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    sc.cycles.use_light_tree = True
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 3
    sc.cycles.transparent_max_bounces = 5
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 800
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'

    cam_d = bpy.data.cameras.new("_audit_cam")
    cam_d.clip_start = 0.08
    cam_d.clip_end = 300.0
    cam = bpy.data.objects.new("_audit_cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    me = bpy.data.meshes.new("_audit_gnd")
    bm = bmesh.new()
    s = 120.0
    bm.faces.new([bm.verts.new(uvz(-s, -s, -0.015)), bm.verts.new(uvz(s + 44, -s, -0.015)),
                  bm.verts.new(uvz(s + 44, s + 30, -0.015)), bm.verts.new(uvz(-s, s + 30, -0.015))])
    bm.to_mesh(me); bm.free()
    gm = bpy.data.materials.new("_audit_gnd_mat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.26, 0.27, 0.25, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    gnd = bpy.data.objects.new("_audit_gnd", me)
    sc.collection.objects.link(gnd)

    ext_paths, int_paths = [], []

    def shoot(out_dir, fname, pos, tgt, lens=28.0):
        fp = os.path.join(out_dir, fname)
        if not skip_render:
            cam.data.lens = lens
            cam.location = uvz(*pos)
            cam.rotation_euler = (uvz(*tgt) - cam.location).to_track_quat('-Z', 'Y').to_euler()
            sc.render.filepath = fp
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"  rendered {fname} in {time.time() - t0:.1f}s", flush=True)
        return os.path.relpath(fp, os.getcwd())

    ext_shots = [
        ("ext_01_nw_hero.png",             (-20.0, 52.0, 12.5), (18.0, 13.0, 3.6), 32.0, 36.0, 145.0),
        ("ext_08_north_notch_closeup.png", (23.5,  36.0, 2.4),  (24.9, 23.4, 2.2), 32.0, 38.0, 145.0),
    ]
    for fn, p, t, l, el, rot in ext_shots:
        if not skip_render:
            setup_world(sc, sun_elev=el, sun_rot=rot, strength=0.16, exposure=0.0)
        ext_paths.append(shoot(EXT_DIR, fn, p, t, l))

    bpy.data.objects.remove(gnd, do_unlink=True)

    if not skip_render:
        setup_world(sc, sun_elev=36.0, sun_rot=155.0, strength=0.16, exposure=0.0)
    # Include BOTH main stairwell F1 & F2 views PLUS the exact review_r02 atrium angle (looking NW from F2 corridor)!
    int_shots = [
        ("int_06_main_stairwell_f1.png",        (22.40, 20.60, 1.75), (16.20, 22.80, 2.60), 21.0),
        ("int_07_main_stairwell_f2.png",        (22.60, 24.40, 5.45), (16.40, 21.80, 3.60), 21.0),
        ("int_07b_f2_landing_north_atrium.png", (23.20, 20.20, 5.45), (18.20, 24.80, 4.30), 21.0),
    ]
    for fn, p, t, l in int_shots:
        int_paths.append(shoot(INT_DIR, fn, p, t, l))

    report["renders_exterior"] = ext_paths
    report["renders_interior"] = int_paths
    meta_path = os.path.join(REV_DIR, "metadata.json")
    with open(meta_path, "w") as f:
        json.dump(report, f, indent=2)
    print(f"[DONE r03] Saved metadata to {meta_path}", flush=True)


if __name__ == "__main__":
    sc, rep = run_audit()
    if "--audit-only" not in sys.argv:
        render_targeted(sc, rep, skip_render=("--meta-only" in sys.argv))
