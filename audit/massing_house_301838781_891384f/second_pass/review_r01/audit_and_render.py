"""Independent second-pass geometry audit + Cycles inspection renderer for
Rank 99: Pi Beta Phi — Indiana Delta Chapter House (massing_house_301838781_891384f) review_r01.
"""
import os
import json
import math
import hashlib
from collections import defaultdict
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.abspath(os.getcwd())
BID = "massing_house_301838781_891384f"
BLEND_PATH = os.path.join(ROOT, "modular", "buildings", f"{BID}.blend")
OUT_DIR = os.path.join(ROOT, "audit", BID, "second_pass", "review_r01")
REND_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(REND_DIR, exist_ok=True)
ASSET_COL = f"Asset_{BID}"

THETA = math.radians(0.865)
CT, ST = math.cos(THETA), math.sin(THETA)


def uvz(u, v, z):
    return Vector((u * CT - v * ST, u * ST + v * CT, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def poly_2d_clip_area(poly_a, poly_b):
    def ensure_ccw(poly):
        a2 = sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))
        return list(reversed(poly)) if a2 < 0 else poly

    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def isect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / den
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = ensure_ccw(poly_a)
    clip = ensure_ccw(poly_b)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp = out
        out = []
        if not inp:
            return 0.0
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(isect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(isect(s, e, a, b))
            s = e
    if len(out) < 3:
        return 0.0
    a2 = sum(out[i][0] * out[(i + 1) % len(out)][1] - out[(i + 1) % len(out)][0] * out[i][1] for i in range(len(out)))
    return abs(a2) * 0.5


def run_sat_audit(mesh_objs, max_dist=0.005, min_area=0.005):
    nb = defaultdict(list)
    for o in mesh_objs:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = o.data
        mats = [m.name if m else "NONE" for m in me.materials]
        verts_w = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            if p.area < min_area:
                continue
            n = (nm @ p.normal).normalized()
            c = mw @ p.center
            if n.z < -0.95 and c.z < -2.60:
                continue
            pts = [verts_w[vi] for vi in p.vertices]
            d = n.dot(pts[0])
            mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            nk = (round(n.x, 1), round(n.y, 1), round(n.z, 1))
            nb[nk].append((d, o.name, mname, n, pts, c))

    diff_pairs = []
    same_pairs = []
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
            xs = [q[0] for q in p2]; ys = [q[1] for q in p2]
            proj.append((d, min(xs), max(xs), min(ys), max(ys), p2, oname, mname, n, pts[0], c))
        for i in range(len(proj)):
            da, a0, a1, b0, b1, pa, oa, ma, na, pta, ca = proj[i]
            for j in range(i + 1, len(proj)):
                db, c0, c1, d0, d1, pb, ob, mb, nb_, ptb, cb = proj[j]
                if db - da > max_dist + 0.002:
                    break
                if c0 >= a1 - 1e-4 or a0 >= c1 - 1e-4 or d0 >= b1 - 1e-4 or b0 >= d1 - 1e-4:
                    continue
                if na.dot(nb_) < 0.998:
                    continue
                true_dist = abs((ptb - pta).dot(na))
                if true_dist > max_dist:
                    continue
                area = poly_2d_clip_area(pa, pb)
                if area >= min_area:
                    sig = (tuple(sorted([ma, mb])), round(ca.x, 2), round(ca.y, 2), round(ca.z, 2))
                    if sig in seen:
                        continue
                    seen.add(sig)
                    entry = f"{oa}[{ma}] vs {ob}[{mb}] area={area:.4f}m2 dist={true_dist*1000:.2f}mm @ ({ca.x:.2f},{ca.y:.2f},{ca.z:.2f}) n=({na.x:.2f},{na.y:.2f},{na.z:.2f})"
                    if ma != mb:
                        diff_pairs.append(entry)
                    elif oa != ob:
                        same_pairs.append(entry)
    return diff_pairs, same_pairs


def run_glazing_check(mesh_objs):
    verts, polys = [], []
    v_off = 0
    glass_faces = []
    for o in mesh_objs:
        mw = o.matrix_world
        me = o.data
        mats = [m.name if m else "" for m in me.materials]
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        for v in bm.verts:
            verts.append(v.co.copy())
        for f in bm.faces:
            mn = mats[f.material_index] if f.material_index < len(mats) else ""
            if mn == "PBP_Glass_Ext":
                c = sum((v.co for v in f.verts), Vector()) / len(f.verts)
                glass_faces.append((c, f.normal.normalized()))
            elif "Glass" not in mn:
                polys.append(tuple(v.index + v_off for v in f.verts))
        v_off = len(verts)
        bm.free()

    bvh = BVHTree.FromPolygons(verts, polys)
    blocked = []
    for c, n in glass_faces:
        to_in = Vector((-c.x, -2.0 - c.y, 0.0))
        rdir = n if n.dot(to_in) > 0 else -n
        h = bvh.ray_cast(c + rdir * 0.03, rdir, 0.35)
        if h[0] is not None:
            blocked.append({"pt": [round(x, 3) for x in c], "dist_m": round(h[3] + 0.03, 3)})
    return len(glass_faces), blocked


def run_audit():
    sha = sha256_file(BLEND_PATH)
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sc = bpy.context.scene
    col = bpy.data.collections.get(ASSET_COL)
    col_objs = list(col.all_objects) if col else []
    scene_objs = list(sc.objects)
    col_set = set(col_objs)
    stray = [o.name for o in scene_objs if o not in col_set]

    mesh_objs = [o for o in col_objs if o.type == "MESH"]
    light_objs = [o for o in col_objs if o.type == "LIGHT"]
    cam_objs = [o for o in scene_objs if o.type == "CAMERA"]
    empty_objs = [o for o in col_objs if o.type == "EMPTY"]
    bad_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy or o.visible_transmission]
    packed_imgs = sorted([img.name for img in bpy.data.images if img.packed_file is not None])
    ext_imgs = [img.name for img in bpy.data.images if img.packed_file is None and img.name not in ("Render Result", "Viewer Node")]
    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    mn = [1e9, 1e9, 1e9]; mx = [-1e9, -1e9, -1e9]
    total_verts = sum(len(o.data.vertices) for o in mesh_objs)
    total_faces = sum(len(o.data.polygons) for o in mesh_objs)
    for o in mesh_objs:
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            for k in range(3):
                mn[k] = min(mn[k], w[k]); mx[k] = max(mx[k], w[k])

    diff_ov, same_ov = run_sat_audit(mesh_objs)
    g_cnt, g_blk = run_glazing_check(mesh_objs)
    report = {
        "asset_path": f"modular/buildings/{BID}.blend",
        "asset_sha256": sha,
        "scene_name": sc.name,
        "collection_found": col is not None,
        "collection_name": ASSET_COL,
        "collection_objects": len(col_objs),
        "scene_objects": len(scene_objs),
        "stray_objects": stray,
        "mesh_objects": len(mesh_objs),
        "light_objects": len(light_objs),
        "empty_objects": [e.name for e in empty_objs],
        "camera_objects": len(cam_objs),
        "bad_lights": bad_lights,
        "materials_count": len(bpy.data.materials),
        "total_verts": total_verts,
        "total_faces": total_faces,
        "packed_images": packed_imgs,
        "external_images": ext_imgs,
        "external_libraries": ext_libs,
        "bbox_min": [round(x, 4) for x in mn],
        "bbox_max": [round(x, 4) for x in mx],
        "bbox_size": [round(mx[k] - mn[k], 4) for k in range(3)],
        "visible_true_2d_sat_diff_overlaps": len(diff_ov),
        "visible_true_2d_sat_same_overlaps": len(same_ov),
        "diff_overlap_samples": diff_ov[:20],
        "same_overlap_samples": same_ov[:20],
        "glazing_tris_checked": g_cnt,
        "blocked_glazing_count": len(g_blk),
        "blocked_glazing_samples": g_blk[:10],
    }
    with open(os.path.join(OUT_DIR, "geometry_audit.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("PBP_R01_AUDIT_DONE:", json.dumps(report, indent=2))
    return report


def render_suite():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 16
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 5
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 5
    sc.render.resolution_x = 840
    sc.render.resolution_y = 540
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    sc.view_settings.exposure = 0.0

    w = bpy.data.worlds.new("_PBP_R01_VSKY")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.16
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(145.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=180.0, location=(0.0, 0.0, -0.015))
    gp = bpy.context.active_object
    gm = bpy.data.materials.new("_PBP_R01_VG")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.18, 0.24, 0.14, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
    gp.data.materials.append(gm)

    cd = bpy.data.cameras.new("_PBP_R01_VCAM")
    cam = bpy.data.objects.new("_PBP_R01_VCAM", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def shoot(fname, loc_uv, tgt_uv, lens=28.0, sun_rot=145.0):
        sky.sun_rotation = math.radians(sun_rot)
        p, t = uvz(*loc_uv), uvz(*tgt_uv)
        cam.location = p
        cam.rotation_euler = (t - p).normalized().to_track_quat("-Z", "Y").to_euler()
        cam.data.type = "PERSP"
        cam.data.lens = lens
        cam.data.clip_start = 0.08
        cam.data.clip_end = 400.0
        sc.render.filepath = os.path.abspath(os.path.join(REND_DIR, fname))
        bpy.ops.render.render(write_still=True)

    # 4 Independent exterior inspection closeups
    shoot("ext_01_sw_monument_shrubs.png", (-15.5, -27.5, 1.4), (-9.8, -21.0, 0.7), 34.0, 140.0)
    shoot("ext_02_south_portico_close.png", (-6.0, -32.0, 3.0), (-2.0, -18.5, 4.5), 30.0, 148.0)
    shoot("ext_03_west_veranda_close.png", (-28.0, -6.0, 3.2), (-10.5, -4.5, 4.8), 28.0, 120.0)
    shoot("ext_04_se_courtyard_ne_close.png", (24.0, -24.0, 4.0), (5.0, 2.0, 4.5), 28.0, 215.0)

    # 6 Independent 100%-native interior probes (ZERO added lights!)
    gp.hide_render = True
    bg.inputs["Strength"].default_value = 0.08
    shoot("probe_01_f1_stair_library_hole.png", (3.2, -16.8, 1.95), (1.0, -10.5, 1.25), 21.0, 142.0)
    shoot("probe_02_f1_veranda_light_leak.png", (-8.5, -9.0, 1.75), (3.5, 1.5, 1.15), 22.0, 142.0)
    shoot("probe_03_f2_portico_lounge.png", (-2.0, -12.0, 5.50), (-2.0, -18.2, 5.00), 22.0, 142.0)
    shoot("probe_04_f2_bath_vanity_toilet.png", (6.5, 7.2, 5.55), (6.5, 12.2, 4.85), 20.0, 142.0)
    shoot("probe_05_f3_ne_stair_wing.png", (12.0, 8.0, 8.85), (11.5, 14.5, 8.20), 21.0, 142.0)
    shoot("probe_06_bsm_laundry_door_brick.png", (6.0, 3.5, -0.95), (10.5, 11.5, -1.25), 22.0, 142.0)
    print("PBP_R01_VERIF_DONE")


if __name__ == "__main__":
    run_audit()
    render_suite()
