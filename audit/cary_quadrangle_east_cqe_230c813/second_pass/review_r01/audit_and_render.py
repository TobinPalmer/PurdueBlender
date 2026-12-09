"""Independent second-pass geometry audit + Cycles inspection renderer for
Rank 73: Cary Quadrangle East (CQE, massing_cary_quadrangle_east_cqe_230c813) review_r01.
"""
import bpy
import bmesh
import os
import json
import math
import hashlib
from collections import defaultdict
from mathutils import Vector

ROOT = os.path.abspath(os.getcwd())
BLEND_PATH = os.path.join(ROOT, "modular", "buildings", "massing_cary_quadrangle_east_cqe_230c813.blend")
OUT_DIR = os.path.join(ROOT, "audit", "massing_cary_quadrangle_east_cqe_230c813", "second_pass", "review_r01")
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDERS_DIR, exist_ok=True)

CX, CY = -277.8764, 551.9038
THETA = math.radians(0.284508)
CT, ST = math.cos(THETA), math.sin(THETA)


def uvz(u, v, z):
    return Vector((CX + u * CT - v * ST, CY + u * ST + v * CT, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def poly_area_2d(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    a = 0.0
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return abs(a) * 0.5


def clip_poly_2d(subject, clip):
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
    # Ensure clip is CCW
    s = 0.0
    for i in range(len(clip)):
        x1, y1 = clip[i]
        x2, y2 = clip[(i + 1) % len(clip)]
        s += (x2 - x1) * (y2 + y1)
    if s > 0:
        clip = list(reversed(clip))

    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        inp = out
        out = []
        if not inp:
            break
        prev = inp[-1]
        prev_in = inside(prev, a, b)
        for cur in inp:
            cur_in = inside(cur, a, b)
            if cur_in:
                if not prev_in:
                    out.append(intersect(prev, cur, a, b))
                out.append(cur)
            elif prev_in:
                out.append(intersect(prev, cur, a, b))
            prev = cur
            prev_in = cur_in
    return out


def run_sat_coplanar_audit(mesh_objs, max_dist=0.005, min_area=0.005):
    origin = Vector((CX, CY, 0.0))
    nb = defaultdict(list)
    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        mats = [m.name if m else "<NONE>" for m in me.materials]
        for p in me.polygons:
            if p.area < min_area:
                continue
            pts = [mw @ me.vertices[vi].co - origin for vi in p.vertices]
            n = (mw.to_3x3() @ p.normal).normalized()
            if n.length < 0.5:
                continue
            d = n.dot(pts[0])
            nk = (round(n.x, 1), round(n.y, 1), round(n.z, 1))
            mat_name = mats[p.material_index] if 0 <= p.material_index < len(mats) else "<NONE>"
            nb[nk].append((d, obj.name, mat_name, n, pts))

    diff_visible = []
    diff_all = []
    same_visible = []
    for nk, items in nb.items():
        if len(items) < 2:
            continue
        items.sort(key=lambda r: r[0])
        n0 = items[0][3]
        ref = Vector((0.0, 0.0, 1.0)) if abs(n0.z) < 0.9 else Vector((1.0, 0.0, 0.0))
        u_ax = n0.cross(ref).normalized()
        v_ax = n0.cross(u_ax).normalized()
        proj = []
        for d, oname, mname, n, pts in items:
            p2 = [(pt.dot(u_ax), pt.dot(v_ax)) for pt in pts]
            xs = [q[0] for q in p2]
            ys = [q[1] for q in p2]
            ctr = sum(pts, Vector((0, 0, 0))) / len(pts) + origin
            proj.append((d, min(xs), max(xs), min(ys), max(ys), p2, oname, mname, n, pts[0], ctr))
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
                ov_area = poly_area_2d(clip_poly_2d(pa, pb))
                if ov_area >= min_area:
                    msg = (
                        f"{oa}[{ma}] vs {ob}[{mb}] area={ov_area:.4f}m2 "
                        f"dist={true_dist*1000:.2f}mm @ ({ca.x:.2f},{ca.y:.2f},{ca.z:.2f}) "
                        f"n=({na.x:.2f},{na.y:.2f},{na.z:.2f})"
                    )
                    is_buried_underside = (na.z < -0.99 and ca.z < -1.60)
                    if ma != mb:
                        diff_all.append(msg)
                        if not is_buried_underside:
                            diff_visible.append(msg)
                    elif oa != ob and not is_buried_underside:
                        same_visible.append(msg)
    return diff_visible, same_visible, diff_all


def run_audit():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sc = bpy.context.scene
    col_name = "Asset_massing_cary_quadrangle_east_cqe_230c813"
    col = bpy.data.collections.get(col_name)
    col_objs = list(col.all_objects) if col else []
    scene_objs = list(sc.objects)
    col_set = set(col_objs)
    stray = [o.name for o in scene_objs if o not in col_set]

    mesh_objs = [o for o in col_objs if o.type == "MESH"]
    light_objs = [o for o in col_objs if o.type == "LIGHT"]
    cam_objs = [o for o in scene_objs if o.type == "CAMERA"]
    empty_objs = [o for o in col_objs if o.type == "EMPTY"]

    bad_lights = []
    for lo in light_objs:
        if lo.visible_camera or lo.visible_glossy or lo.visible_transmission:
            bad_lights.append({
                "name": lo.name,
                "visible_camera": lo.visible_camera,
                "visible_glossy": lo.visible_glossy,
                "visible_transmission": lo.visible_transmission,
            })

    packed_imgs = []
    ext_imgs = []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is not None:
            packed_imgs.append(img.name)
        else:
            ext_imgs.append({"name": img.name, "filepath": img.filepath})

    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    total_verts = 0
    total_faces = 0
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    mesh_summary = []
    for mo in mesh_objs:
        me = mo.data
        total_verts += len(me.vertices)
        total_faces += len(me.polygons)
        mw = mo.matrix_world
        for v in me.vertices:
            w = mw @ v.co
            for k in range(3):
                if w[k] < mn[k]:
                    mn[k] = w[k]
                if w[k] > mx[k]:
                    mx[k] = w[k]
        mesh_summary.append({
            "name": mo.name,
            "verts": len(me.vertices),
            "faces": len(me.polygons),
            "materials": [m.name if m else None for m in me.materials],
        })

    diff_ov, same_ov, diff_all = run_sat_coplanar_audit(mesh_objs, max_dist=0.005, min_area=0.005)

    report = {
        "asset_path": "modular/buildings/massing_cary_quadrangle_east_cqe_230c813.blend",
        "asset_sha256": sha256_file(BLEND_PATH),
        "scene_name": sc.name,
        "collection_found": col is not None,
        "collection_name": col_name,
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
        "packed_images": sorted(packed_imgs),
        "external_images": ext_imgs,
        "external_libraries": ext_libs,
        "bbox_world_min": [round(x, 4) for x in mn],
        "bbox_world_max": [round(x, 4) for x in mx],
        "bbox_size": [round(mx[k] - mn[k], 4) for k in range(3)],
        "visible_true_2d_sat_diff_overlaps": len(diff_ov),
        "visible_true_2d_sat_same_overlaps": len(same_ov),
        "buried_underside_diff_overlaps": len(diff_all) - len(diff_ov),
        "diff_overlap_samples": diff_ov[:30],
        "same_overlap_samples": same_ov[:20],
        "mesh_summary": mesh_summary,
    }
    audit_path = os.path.join(OUT_DIR, "geometry_audit.json")
    with open(audit_path, "w") as f:
        json.dump(report, f, indent=2)
    print("AUDIT_WRITTEN:", audit_path)
    print(f"SAT_DIFF={len(diff_ov)} SAT_SAME={len(same_ov)} BAD_LIGHTS={len(bad_lights)} STRAY={len(stray)}")
    return report


def setup_scene(is_interior=False, samples=22, res_x=1080, res_y=700):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 5
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.image_settings.file_format = "PNG"

    w = bpy.data.worlds.new("Verifier2_World")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.16
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(135.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.world = w

    if not is_interior:
        bpy.ops.mesh.primitive_plane_add(size=420.0, location=(CX, CY, -0.02))
        gp = bpy.context.active_object
        gp.name = "Verifier2_GroundPlane"
        gm = bpy.data.materials.new("Verifier2_GroundMat")
        gm.use_nodes = True
        gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.30, 0.26, 1.0)
        gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
        gp.data.materials.append(gm)

    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    sc.view_settings.exposure = 0.12 if is_interior else 0.0


def render_cam(name, loc_uvz, tgt_uvz, lens=26.0, sun_rot_deg=None):
    sc = bpy.context.scene
    if sun_rot_deg is not None and sc.world and sc.world.use_nodes:
        for n in sc.world.node_tree.nodes:
            if n.type == "TEX_SKY":
                n.sun_rotation = math.radians(sun_rot_deg)
    cd = bpy.data.cameras.new(name + "_cam")
    cd.type = "PERSP"
    cd.lens = lens
    cd.clip_start = 0.08
    cd.clip_end = 600.0
    co = bpy.data.objects.new(name + "_cam", cd)
    sc.collection.objects.link(co)
    p = uvz(*loc_uvz)
    t = uvz(*tgt_uvz)
    co.location = p
    co.rotation_euler = (t - p).normalized().to_track_quat("-Z", "Y").to_euler()
    sc.camera = co
    out_path = os.path.join(RENDERS_DIR, name + ".png")
    sc.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", out_path)
    bpy.data.objects.remove(co, do_unlink=True)
    bpy.data.cameras.remove(cd)


def render_all():
    # Exterior independent inspection views
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    setup_scene(is_interior=False, samples=22, res_x=1080, res_y=700)
    ext_views = [
        ("ext_01_east_portal_closeup", (19.5, -2.5, 4.2), (6.5, 0.0, 6.2), 28.0, 125.0),
        ("ext_02_ne_oblique", (32.0, 56.0, 5.2), (2.0, 12.0, 7.2), 26.0, 145.0),
        ("ext_03_south_gable", (0.0, -68.0, 4.8), (0.0, -40.5, 8.6), 26.0, 165.0),
        ("ext_04_sw_courtyard", (-34.0, -54.0, 5.5), (-3.0, -10.0, 7.2), 26.0, 225.0),
        ("ext_05_west_portal_closeup", (-19.5, 2.5, 4.2), (-6.5, 0.0, 6.2), 28.0, 240.0),
        ("ext_06_aerial_west_roof", (-44.0, -18.0, 34.0), (0.0, 0.0, 10.5), 28.0, 225.0),
    ]
    for name, loc, tgt, lens, srot in ext_views:
        render_cam(name, loc, tgt, lens=lens, sun_rot_deg=srot)

    # Interior independent probes (100% native lighting only)
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    setup_scene(is_interior=True, samples=20, res_x=1000, res_y=640)
    int_views = [
        ("probe_01_bsm_laundry", (-4.2, -32.0, -0.05), (3.8, -17.0, -0.50), 21.0),
        ("probe_02_bsm_game_north", (3.5, 16.0, -0.05), (-1.5, 32.0, -0.45), 21.0),
        ("probe_03_f1_commons_east", (-4.8, -5.8, 3.00), (4.2, 1.8, 2.75), 21.0),
        ("probe_04_f1_north_stair", (3.2, 37.8, 3.00), (-2.5, 39.2, 3.30), 20.0),
        ("probe_05_f2_suite_sw", (-1.65, -7.65, 6.12), (-5.20, -11.40, 5.65), 20.0),
        ("probe_06_f2_bath_angle2", (5.0, 12.2, 6.12), (1.6, 14.3, 5.55), 20.0),
    ]
    for name, loc, tgt, lens in int_views:
        render_cam(name, loc, tgt, lens=lens)


if __name__ == "__main__":
    run_audit()
    render_all()
