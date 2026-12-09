"""
Independent Second-Pass Review Audit & 10-Probe Cycles Renderer (@verifier-2)
Rank 125: Hi Vine (302 Vine St., massing_hi_vine_dbdf0c5) — review_r02
"""
import hashlib
import json
import math
import os
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_hi_vine_dbdf0c5"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
ASSET_PATH = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/review_r02")
RENDER_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDER_DIR, exist_ok=True)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / den
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = list(subject)
    for i in range(len(clip)):
        if not out:
            return []
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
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


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    return 0.5 * abs(
        sum(
            pts[i][0] * pts[(i + 1) % len(pts)][1]
            - pts[(i + 1) % len(pts)][0] * pts[i][1]
            for i in range(len(pts))
        )
    )


def ensure_ccw_2d(pts):
    s = sum(
        pts[i][0] * pts[(i + 1) % len(pts)][1]
        - pts[(i + 1) % len(pts)][0] * pts[i][1]
        for i in range(len(pts))
    )
    return pts if s >= 0 else list(reversed(pts))


def audit_polygon_sat(mesh_objs, max_dist=0.006, min_area=0.005):
    origin = Vector((503.5, -130.5, 0.0))
    groups = {}
    for oi_idx, obj in enumerate(mesh_objs):
        mw = obj.matrix_world
        me = obj.data
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "NONE" for m in me.materials]
        verts_w = [mw @ v.co for v in me.vertices]
        for pi, p in enumerate(me.polygons):
            if p.area < min_area:
                continue
            mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            if "Glass" in mat or "Glazing" in mat:
                continue
            n = (nm @ p.normal).normalized()
            pts = [verts_w[vi] for vi in p.vertices]
            c_w = sum(pts, Vector((0, 0, 0))) / len(pts)
            nk = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            d = n.dot(c_w - origin)
            up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
            ex = n.cross(up).normalized()
            ey = n.cross(ex).normalized()
            p2 = ensure_ccw_2d([((q - origin).dot(ex), (q - origin).dot(ey)) for q in pts])
            xs = [q[0] for q in p2]
            ys = [q[1] for q in p2]
            groups.setdefault(nk, []).append(
                (d, min(xs), max(xs), min(ys), max(ys), p2, mat, obj.name, c_w, n, oi_idx, pi)
            )

    diff_hits, same_hits = [], []
    diff_pairs, same_pairs = {}, {}
    for nk, items in groups.items():
        items.sort(key=lambda r: r[0])
        m = len(items)
        for i in range(m):
            di, xi0, xi1, yi0, yi1, p2i, mi, oi, ci, ni, idx_i, pi = items[i]
            for j in range(i + 1, m):
                dj, xj0, xj1, yj0, yj1, p2j, mj, oj, cj, nj, idx_j, pj = items[j]
                if dj - di > max_dist + 0.02:
                    break
                if xi1 <= xj0 + 1e-4 or xj1 <= xi0 + 1e-4 or yi1 <= yj0 + 1e-4 or yj1 <= yi0 + 1e-4:
                    continue
                if ni.dot(nj) < 0.998:
                    continue
                dist_real = max(abs((cj - ci).dot(ni)), abs((ci - cj).dot(nj)))
                if dist_real > max_dist:
                    continue
                inter = clip_poly_2d(p2i, p2j)
                if len(inter) >= 3:
                    a = poly_area_2d(inter)
                    if a >= min_area:
                        rec = {
                            "pair": sorted([mi, mj]),
                            "objs": [oi, oj],
                            "intra_obj": oi == oj,
                            "area_m2": round(a, 4),
                            "plane_delta_mm": round(dist_real * 1000.0, 2),
                            "sample_pt": [round(ci.x, 3), round(ci.y, 3), round(ci.z, 3)],
                            "normal": [round(ni.x, 2), round(ni.y, 2), round(ni.z, 2)],
                        }
                        if mi != mj:
                            diff_hits.append(rec)
                            pk = f"{rec['pair'][0]} <-> {rec['pair'][1]}"
                            diff_pairs[pk] = diff_pairs.get(pk, 0) + 1
                        else:
                            same_hits.append(rec)
                            pk = f"{mi} ({oi} <-> {oj})"
                            same_pairs[pk] = same_pairs.get(pk, 0) + 1
    return diff_hits, diff_pairs, same_hits, same_pairs


def audit_glazing(mesh_objs):
    verts_op, polys_op = [], []
    glass_faces = []
    for o in mesh_objs:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = o.data
        mats = [m.name if m else "" for m in me.materials]
        base = len(verts_op)
        wv = [mw @ v.co for v in me.vertices]
        verts_op.extend(wv)
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else ""
            if "Glass" in mname or "Glazing" in mname:
                if p.area >= 0.15:
                    c = sum((wv[vi] for vi in p.vertices), Vector((0, 0, 0))) / len(p.vertices)
                    n = (nm @ p.normal).normalized()
                    if abs(n.z) < 0.35:
                        glass_faces.append((o.name, mname, c, n))
            else:
                vs = list(p.vertices)
                for k in range(1, len(vs) - 1):
                    polys_op.append((base + vs[0], base + vs[k], base + vs[k + 1]))
    bvh = BVHTree.FromPolygons(verts_op, polys_op) if polys_op else None
    blocked = []
    for oname, mname, c, n in glass_faces:
        if not bvh:
            continue
        hp = bvh.ray_cast(c + n * 0.03, n, 0.42)
        hm = bvh.ray_cast(c - n * 0.03, -n, 0.42)
        if hp[0] is not None and hm[0] is not None:
            blocked.append({"obj": oname, "mat": mname, "center": [round(c.x, 2), round(c.y, 2), round(c.z, 2)]})
    return len(glass_faces), blocked


def inspect_materials():
    mat_info = {}
    for m in bpy.data.materials:
        if not m.node_tree:
            mat_info[m.name] = {"has_node_tree": False}
            continue
        node_types = sorted(set(n.bl_idname for n in m.node_tree.nodes))
        mat_info[m.name] = {
            "node_types": node_types,
            "has_bsdf_glass": "ShaderNodeBsdfGlass" in node_types,
        }
    return mat_info


def set_sky(scene, elev_deg=34.0, rot_deg=145.0, strength=0.16):
    w = scene.world
    if w is None:
        w = bpy.data.worlds.new("Verifier_HV_World")
        scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(elev_deg)
    sky.sun_rotation = math.radians(rot_deg)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def main():
    asset_sha = sha256_file(ASSET_PATH)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    scene = bpy.context.scene
    col = bpy.data.collections.get(COLLECTION_NAME)
    root = bpy.data.objects.get(ROOT_NAME)
    col_objs = list(col.all_objects) if col else []
    stray = [o.name for o in bpy.data.objects if o not in col_objs]
    cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [o.name for o in bpy.data.objects if o.type == "FONT"]
    mesh_objs = [o for o in col_objs if o.type == "MESH"]
    light_objs = [o for o in col_objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy or o.visible_transmission]
    unpacked = [img.name for img in bpy.data.images if not img.packed_file and img.name not in ("Render Result", "Viewer Node")]
    packed = sorted([img.name for img in bpy.data.images if img.packed_file])
    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    pts = [o.matrix_world @ Vector(c) for o in mesh_objs for c in o.bound_box]
    bmin = [round(min(p[i] for p in pts), 4) for i in range(3)]
    bmax = [round(max(p[i] for p in pts), 4) for i in range(3)]
    total_verts = sum(len(o.data.vertices) for o in mesh_objs)
    total_polys = sum(len(o.data.polygons) for o in mesh_objs)

    diff_hits, diff_pairs, same_hits, same_pairs = audit_polygon_sat(mesh_objs, max_dist=0.006, min_area=0.005)
    checked_gl, blocked_gl = audit_glazing(mesh_objs)
    mat_info = inspect_materials()
    glass_mats = {k: v for k, v in mat_info.items() if "Glass" in k or "Glazing" in k or v.get("has_bsdf_glass")}

    audit = {
        "building_id": ASSET_ID,
        "asset_path": f"modular/buildings/{ASSET_ID}.blend",
        "asset_sha256": asset_sha,
        "scene": scene.name,
        "expected_scene": SCENE_NAME,
        "collection": COLLECTION_NAME if col else None,
        "root_exists": root is not None,
        "root_location": [round(x, 4) for x in root.location] if root else None,
        "object_count": len(col_objs),
        "mesh_objects": len(mesh_objs),
        "mesh_names": sorted([o.name for o in mesh_objs]),
        "light_objects": len(light_objs),
        "total_vertices": total_verts,
        "total_polygons": total_polys,
        "stray_objects": stray,
        "cameras_in_saved_file": cameras,
        "fonts_in_saved_file": fonts,
        "bad_visible_lights": bad_lights,
        "unpacked_images": unpacked,
        "packed_images": packed,
        "external_libraries": ext_libs,
        "bounds_min": bmin,
        "bounds_max": bmax,
        "size_m": [round(bmax[i] - bmin[i], 4) for i in range(3)],
        "sat_threshold_mm": 6.0,
        "sat_min_area_m2": 0.005,
        "diff_mat_overlap_count": len(diff_hits),
        "diff_mat_overlap_pairs": diff_pairs,
        "diff_mat_samples": diff_hits[:20],
        "same_mat_overlap_count": len(same_hits),
        "same_mat_overlap_pairs": same_pairs,
        "same_mat_samples": same_hits[:20],
        "glazing_panes_checked": checked_gl,
        "blocked_glazing_count": len(blocked_gl),
        "blocked_glazing_samples": blocked_gl[:20],
        "glass_materials": glass_mats,
        "blender": bpy.app.version_string,
    }
    with open(os.path.join(OUT_DIR, "geometry_audit.json"), "w") as f:
        json.dump(audit, f, indent=2)
    print("HIVINE_R02_GEOMETRY_AUDIT:", json.dumps(audit, indent=2))

    # --- CYCLES SETUP ---
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 14
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = 840
    scene.render.resolution_y = 540
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = 0.0

    # Neutral ground plane (never saved!)
    me = bpy.data.meshes.new("_AuditGround")
    bm = bmesh.new()
    cx, cy, s = 503.5, -130.5, 220.0
    bm.faces.new([
        bm.verts.new((cx - s, cy - s, -0.02)),
        bm.verts.new((cx + s, cy - s, -0.02)),
        bm.verts.new((cx + s, cy + s, -0.02)),
        bm.verts.new((cx - s, cy + s, -0.02)),
    ])
    bm.to_mesh(me)
    bm.free()
    gm = bpy.data.materials.new("_AuditGroundMat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.28, 0.27, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.90
    me.materials.append(gm)
    gnd = bpy.data.objects.new("_AuditGround", me)
    scene.collection.objects.link(gnd)

    cam_data = bpy.data.cameras.new("_ProbeCam")
    cam_obj = bpy.data.objects.new("_ProbeCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # 3 Exterior close-up probes
    for lo in light_objs:
        lo.hide_render = True
    ext_probes = [
        ("probe_ext_01_sw_java_patio_signs",  (476.0, -180.0, 3.2), (489.5, -166.5, 6.0), 28.0, (34, 210, 0.16)),
        ("probe_ext_02_west_vine_signs_beds", (468.0, -112.0, 2.8), (483.5, -110.0, 3.6), 24.0, (34, 250, 0.16)),
        ("probe_ext_03_se_ramp_parapet_seal", (536.0, -158.0, 9.5), (512.0, -142.0, 4.5), 26.0, (34, 115, 0.16)),
    ]
    for name, loc, tgt, lens, sky in ext_probes:
        set_sky(scene, *sky)
        cam_data.lens = lens
        cam_obj.location = Vector(loc)
        cam_obj.rotation_euler = (Vector(tgt) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.abspath(os.path.join(RENDER_DIR, f"{name}.png"))
        bpy.ops.render.render(write_still=True)

    # 7 Interior probes (100% native lights — ZERO added lamps!)
    for lo in light_objs:
        lo.hide_render = False
    scene.cycles.samples = 16
    set_sky(scene, 32.0, 155.0, 0.16)
    int_probes = [
        ("probe_int_01_f1_bottle_shoppe",     (484.8, -109.5, 1.70), (492.5, -102.0, 1.40), 22.0),
        ("probe_int_02_f1_everbowl",          (484.8, -125.6, 1.70), (492.0, -118.5, 1.35), 22.0),
        ("probe_int_03_f1_hotbox_pizza",      (484.8, -159.0, 1.70), (495.0, -154.5, 1.35), 22.0),
        ("probe_int_04_f2_showcase_bath",     (489.1, -126.6, 5.65), (490.2, -123.0, 5.20), 20.0),
        ("probe_int_05_f2_showcase_bedroom",  (488.3, -126.6, 5.65), (485.8, -123.4, 5.15), 22.0),
        ("probe_int_06_f2_study_lounge",      (503.0, -159.0, 5.65), (506.8, -155.2, 5.25), 22.0),
        ("probe_int_07_f4_nonshowcase_apt",   (485.0, -132.2, 11.85),(487.8, -126.2, 11.35), 22.0),
    ]
    for name, loc, tgt, lens in int_probes:
        cam_data.lens = lens
        cam_obj.location = Vector(loc)
        cam_obj.rotation_euler = (Vector(tgt) - cam_obj.location).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.abspath(os.path.join(RENDER_DIR, f"{name}.png"))
        bpy.ops.render.render(write_still=True)

    print("VERIFIER_2_HIVINE_REVIEW_R02_COMPLETE")


if __name__ == "__main__":
    main()
