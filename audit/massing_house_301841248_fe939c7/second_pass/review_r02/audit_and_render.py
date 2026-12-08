import os
import json
import math
import hashlib
import bpy
from collections import defaultdict
from mathutils import Vector

REPO_ROOT = os.path.abspath(os.getcwd())
BID = "massing_house_301841248_fe939c7"
BLEND_PATH = os.path.join(REPO_ROOT, "modular", "buildings", f"{BID}.blend")
OUT_DIR = os.path.abspath(os.path.join(REPO_ROOT, "audit", BID, "second_pass", "review_r02"))
REND_DIR = os.path.abspath(os.path.join(OUT_DIR, "renders"))
os.makedirs(REND_DIR, exist_ok=True)
ASSET_COL = f"Asset_{BID}"

ORIGIN_X = -297.468980
ORIGIN_Y = 242.126085
THETA_RAD = math.radians(-0.4124)
COS_T = math.cos(THETA_RAD)
SIN_T = math.sin(THETA_RAD)


def uvz(u, v, z):
    return Vector((ORIGIN_X + u * COS_T - v * SIN_T, ORIGIN_Y + u * SIN_T + v * COS_T, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def poly_2d_clip_area(poly_a, poly_b):
    def ensure_ccw(poly):
        a2 = 0.0
        n = len(poly)
        for i in range(n):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % n]
            a2 += x1 * y2 - x2 * y1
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
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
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
    a2 = 0.0
    for i in range(len(out)):
        x1, y1 = out[i]
        x2, y2 = out[(i + 1) % len(out)]
        a2 += x1 * y2 - x2 * y1
    return abs(a2) * 0.5


def run_geometry_audit():
    sha = sha256_file(BLEND_PATH)
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)

    col = bpy.data.collections.get(ASSET_COL)
    col_objs = list(col.all_objects) if col else []
    scene_objs = list(bpy.context.scene.objects)
    col_set = set(col_objs)
    stray = [o.name for o in scene_objs if o not in col_set]

    ext_imgs = [img.name for img in bpy.data.images if not img.packed_file and img.filepath]
    packed_imgs = sorted([img.name for img in bpy.data.images if img.packed_file])
    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    mesh_objs = [o for o in col_objs if o.type == 'MESH']
    light_objs = [o for o in col_objs if o.type == 'LIGHT']
    cam_objs = [o for o in col_objs if o.type == 'CAMERA']
    bad_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy or o.visible_transmission]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_faces = 0
    for o in mesh_objs:
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        for corner in o.bound_box:
            wc = o.matrix_world @ Vector(corner)
            mn.x = min(mn.x, wc.x); mn.y = min(mn.y, wc.y); mn.z = min(mn.z, wc.z)
            mx.x = max(mx.x, wc.x); mx.y = max(mx.y, wc.y); mx.z = max(mx.z, wc.z)
    size = mx - mn

    origin = Vector((ORIGIN_X, ORIGIN_Y, 0.0))
    nb = defaultdict(list)
    for o in mesh_objs:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = o.data
        mats = [m.name if m else "NONE" for m in me.materials]
        verts_c = [mw @ v.co - origin for v in me.vertices]
        for p in me.polygons:
            if p.area < 0.005:
                continue
            n = (nm @ p.normal).normalized()
            c = mw @ p.center
            if c.z <= 0.015 and n.z < -0.95:
                continue
            pts = [verts_c[vi] for vi in p.vertices]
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
                if db - da > 0.006:
                    break
                if c0 >= a1 - 1e-4 or a0 >= c1 - 1e-4 or d0 >= b1 - 1e-4 or b0 >= d1 - 1e-4:
                    continue
                if na.dot(nb_) < 0.998:
                    continue
                true_dist = abs((ptb - pta).dot(na))
                if true_dist > 0.005:
                    continue
                area = poly_2d_clip_area(pa, pb)
                if area >= 0.005:
                    sig = (tuple(sorted([ma, mb])), round(ca.x, 2), round(ca.y, 2), round(ca.z, 2))
                    if sig in seen:
                        continue
                    seen.add(sig)
                    entry = f"{oa}[{ma}] vs {ob}[{mb}] area={area:.4f}m2 dist={true_dist*1000:.2f}mm @ ({ca.x:.2f},{ca.y:.2f},{ca.z:.2f}) n=({na.x:.2f},{na.y:.2f},{na.z:.2f})"
                    if ma != mb:
                        diff_pairs.append(entry)
                    elif oa != ob:
                        same_pairs.append(entry)

    report = {
        "asset_path": f"modular/buildings/{BID}.blend",
        "asset_sha256": sha,
        "scene_name": bpy.context.scene.name,
        "collection_found": col is not None,
        "collection_name": ASSET_COL,
        "collection_objects": len(col_objs),
        "scene_objects": len(scene_objs),
        "stray_objects": stray,
        "mesh_objects": len(mesh_objs),
        "light_objects": len(light_objs),
        "camera_objects": len(cam_objs),
        "bad_lights": bad_lights,
        "materials_count": len(bpy.data.materials),
        "total_verts": total_verts,
        "total_faces": total_faces,
        "packed_images": packed_imgs,
        "external_images": ext_imgs,
        "external_libraries": ext_libs,
        "bbox_min": [round(mn.x, 4), round(mn.y, 4), round(mn.z, 4)],
        "bbox_max": [round(mx.x, 4), round(mx.y, 4), round(mx.z, 4)],
        "bbox_size": [round(size.x, 4), round(size.y, 4), round(size.z, 4)],
        "visible_true_2d_sat_diff_overlaps": len(diff_pairs),
        "visible_true_2d_sat_same_overlaps": len(same_pairs),
        "diff_overlap_samples": diff_pairs[:30],
        "same_overlap_samples": same_pairs[:15],
    }
    with open(os.path.join(OUT_DIR, "geometry_audit.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("AXD_R02_AUDIT_DONE:", json.dumps(report, indent=2))
    return report


def render_suite():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 16
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = 840
    sc.render.resolution_y = 540
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Base Contrast'
    sc.view_settings.exposure = 0.0

    w = bpy.data.worlds.new("_AXD_R02_VSKY")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.16
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = True
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(118.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=180.0, location=uvz(12.0, 14.0, -0.02))
    gp = bpy.context.active_object
    gm = bpy.data.materials.new("_AXD_R02_VG")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.31, 0.28, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gm)

    cam_d = bpy.data.cameras.new("_AXD_R02_VCAM")
    cam = bpy.data.objects.new("_AXD_R02_VCAM", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    def shoot(fname, loc_uv, tgt_uv, lens=32.0, sun_azim=118.0, ortho_scale=None, north_up=False):
        sky.sun_rotation = math.radians(sun_azim)
        p = uvz(*loc_uv)
        t = uvz(*tgt_uv)
        cam.location = p
        if north_up:
            cam.rotation_euler = (0.0, 0.0, 0.0)
        else:
            cam.rotation_euler = (t - p).normalized().to_track_quat('-Z', 'Y').to_euler()
        if ortho_scale is not None:
            cam.data.type = 'ORTHO'
            cam.data.ortho_scale = ortho_scale
        else:
            cam.data.type = 'PERSP'
            cam.data.lens = lens
        cam.data.clip_start = 0.08
        cam.data.clip_end = 500.0
        sc.render.filepath = os.path.abspath(os.path.join(REND_DIR, fname))
        bpy.ops.render.render(write_still=True)

    # 5 Independent exterior verification views targeting EXT-1 & EXT-2
    shoot("ext_01_east_front.png", (52.0, 14.2, 3.2), (21.0, 14.2, 5.4), 34.0, sun_azim=118.0)
    shoot("ext_02_entry_closeup.png", (37.5, 13.8, 3.2), (22.5, 14.8, 5.0), 40.0, sun_azim=118.0)
    shoot("ext_03_south_oblique.png", (30.0, -24.0, 3.5), (10.5, 4.5, 5.2), 30.0, sun_azim=145.0)
    shoot("ext_04_west_rear.png", (-25.0, 32.0, 3.4), (4.0, 14.0, 5.2), 34.0, sun_azim=295.0)
    shoot("ext_05_roof_ortho.png", (11.8, 13.8, 62.0), (11.8, 13.8, 5.0), ortho_scale=34.0, sun_azim=118.0, north_up=True)

    # 5 Independent 100%-native interior verification probes targeting INT-1 & INT-2
    bg.inputs["Strength"].default_value = 0.06
    shoot("probe_01_foyer.png", (22.6, 11.4, 2.05), (16.4, 13.6, 1.95), 22.0)
    shoot("probe_02_kitchen.png", (1.8, 5.6, 2.10), (8.8, 8.8, 1.75), 22.0)
    shoot("probe_03_f2_lounge.png", (12.8, 11.5, 5.45), (18.2, 16.5, 5.10), 21.0)
    shoot("probe_04_f2_bath.png", (9.8, 8.5, 5.45), (6.2, 9.2, 5.10), 20.0)
    shoot("probe_05_f3_dorm.png", (15.3, 8.9, 8.55), (15.3, 2.2, 8.25), 22.0)
    print("AXD_R02_VERIF_DONE")


if __name__ == "__main__":
    run_geometry_audit()
    render_suite()
