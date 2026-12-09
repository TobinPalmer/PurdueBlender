"""Independent verifier-3 audit & 8-probe Cycles renderer for Rank 127: Phi Gamma Delta FIJI (massing_house_301837281_58ead22) review_r02.
NEVER modifies the saved .blend; only reopens, audits geometry/materials/lights/SAT/glazing, and renders independent Cycles probes.
"""
import bpy
import bmesh
import hashlib
import json
import math
import os
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_house_301837281_58ead22"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
ASSET_PATH = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/review_r02")
RENDER_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDER_DIR, exist_ok=True)

OX, OY = -442.7198, 397.6231
THETA = math.radians(0.6431)
U_VEC = Vector((math.cos(THETA), math.sin(THETA), 0.0))
V_VEC = Vector((-math.sin(THETA), math.cos(THETA), 0.0))
ORIGIN = Vector((OX, OY, 0.0))


def uvz(u, v, z):
    return ORIGIN + U_VEC * u + V_VEC * v + Vector((0.0, 0.0, z))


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
    return 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))))


def ensure_ccw_2d(pts):
    s = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if s >= 0 else list(reversed(pts))


def audit_polygon_sat(mesh_objs, max_dist=0.006, min_area=0.004):
    """Exact polygon/quad-level shared-basis 2D-clipped SAT at <= 6.0 mm (diff + same, incl. intra-object, NO cap)."""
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
            d = n.dot(c_w - ORIGIN)
            up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
            ex = n.cross(up).normalized()
            ey = n.cross(ex).normalized()
            p2 = ensure_ccw_2d([((q - ORIGIN).dot(ex), (q - ORIGIN).dot(ey)) for q in pts])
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


def audit_glazing(mesh_objs, ray_dist=0.45):
    verts_op, polys_op = [], []
    glass_faces = []
    for o in mesh_objs:
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = o.data
        mats = [m.name if m else "" for m in me.materials]
        base = len(verts_op)
        wv = [mw @ v.co for v in me.vertices]
        is_mullion = any(k in o.name for k in ("Mullion", "Muntin", "Frame", "Sash"))
        if not is_mullion:
            verts_op.extend(wv)
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else ""
            if "Glass" in mname or "Glazing" in mname:
                if p.area >= 0.08:
                    pts = [wv[vi] for vi in p.vertices]
                    c = sum(pts, Vector((0, 0, 0))) / len(pts)
                    n = (nm @ p.normal).normalized()
                    if abs(n.z) < 0.35:
                        glass_faces.append((o.name, mname, pts, c, n))
            elif not is_mullion and "Frame" not in mname and "Muntin" not in mname:
                vs = list(p.vertices)
                for k in range(1, len(vs) - 1):
                    polys_op.append((base + vs[0], base + vs[k], base + vs[k + 1]))
    bvh = BVHTree.FromPolygons(verts_op, polys_op) if polys_op else None
    blocked = []
    for oname, mname, pts, c, n in glass_faces:
        if not bvh:
            continue
        samples = [c] + [c.lerp(pts[k], 0.45) for k in range(min(4, len(pts)))]
        hf = sum(1 for sp in samples if bvh.ray_cast(sp + n * 0.03, n, ray_dist)[0] is not None)
        hb = sum(1 for sp in samples if bvh.ray_cast(sp - n * 0.03, -n, ray_dist)[0] is not None)
        if hf >= 4 and hb >= 4:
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


def point_camera(cam_obj, loc_uvz, tgt_uvz, lens=28.0):
    loc = uvz(*loc_uvz)
    tgt = uvz(*tgt_uvz)
    cam_obj.location = loc
    direction = (tgt - loc).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.type = "PERSP"
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.06
    cam_obj.data.clip_end = 400.0


def main():
    asset_sha = sha256_file(ASSET_PATH)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    scene = bpy.context.scene
    col = bpy.data.collections.get(COLLECTION_NAME)
    col_objs = list(col.all_objects) if col else []
    stray = [o.name for o in bpy.data.objects if o not in col_objs]
    cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [o.name for o in bpy.data.objects if o.type == "FONT"]
    mesh_objs = [o for o in col_objs if o.type == "MESH"]
    light_objs = [o for o in col_objs if o.type == "LIGHT"]
    root_obj = bpy.data.objects.get(ROOT_NAME)
    bad_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy or o.visible_transmission]
    unpacked = [img.name for img in bpy.data.images if not img.packed_file and img.name not in ("Render Result", "Viewer Node")]
    packed = sorted([img.name for img in bpy.data.images if img.packed_file])
    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    pts = [o.matrix_world @ Vector(c) for o in mesh_objs for c in o.bound_box]
    bmin = [round(min(p[i] for p in pts), 4) for i in range(3)]
    bmax = [round(max(p[i] for p in pts), 4) for i in range(3)]
    total_verts = sum(len(o.data.vertices) for o in mesh_objs)
    total_polys = sum(len(o.data.polygons) for o in mesh_objs)

    diff_hits, diff_pairs, same_hits, same_pairs = audit_polygon_sat(mesh_objs, max_dist=0.006, min_area=0.004)
    same_hits_005 = [h for h in same_hits if h["area_m2"] >= 0.005]
    checked_gl, blocked_gl = audit_glazing(mesh_objs, ray_dist=0.45)
    mat_info = inspect_materials()
    glass_mats = {k: v for k, v in mat_info.items() if "Glass" in k or "Glazing" in k or v.get("has_bsdf_glass")}

    audit = {
        "building_id": ASSET_ID,
        "asset_path": f"modular/buildings/{ASSET_ID}.blend",
        "asset_sha256": asset_sha,
        "scene": scene.name,
        "expected_scene": SCENE_NAME,
        "collection": COLLECTION_NAME if col else None,
        "root_exists": root_obj is not None,
        "root_location": [round(v, 4) for v in root_obj.location] if root_obj else None,
        "object_count": len(col_objs),
        "mesh_objects": len(mesh_objs),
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
        "sat_min_area_m2": 0.004,
        "diff_mat_overlap_count": len(diff_hits),
        "diff_mat_overlap_pairs": diff_pairs,
        "same_mat_overlap_count_004": len(same_hits),
        "same_mat_overlap_count_005": len(same_hits_005),
        "same_mat_overlap_pairs": same_pairs,
        "same_mat_samples": same_hits[:10],
        "glazing_panes_checked": checked_gl,
        "blocked_glazing_count": len(blocked_gl),
        "blocked_glazing_samples": blocked_gl[:10],
        "glass_materials": glass_mats,
        "blender": bpy.app.version_string,
    }
    with open(os.path.join(OUT_DIR, "inspection_report.json"), "w") as f:
        json.dump(audit, f, indent=2)
    print(
        f"[FIJI_R02_AUDIT] SHA={asset_sha[:12]} objs={len(col_objs)} polys={total_polys} "
        f"diff6={len(diff_hits)} same6_005={len(same_hits_005)} same6_004={len(same_hits)} "
        f"blk={len(blocked_gl)}/{checked_gl}"
    )

    # --- CYCLES SETUP (840x540 @ 14 ext / 16 int samples + OIDN, AgX exposure=0.0) ---
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.use_denoising = True
    if hasattr(scene.cycles, "use_light_tree"):
        scene.cycles.use_light_tree = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = 840
    scene.render.resolution_y = 540
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("Verifier3_FIJI_World")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(235.0)
    bg.inputs["Strength"].default_value = 0.16
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Outer lawn strictly outside footprint
    me = bpy.data.meshes.new("_VerifGround")
    bm = bmesh.new()
    s = 140.0
    u0, u1, v0, v1 = -0.2, 25.4, -13.2, 25.9
    for xa, xb, ya, yb in [(-s, u0, -s, s), (u1, s, -s, s), (u0, u1, -s, v0), (u0, u1, v1, s)]:
        bm.faces.new([
            bm.verts.new(uvz(xa, ya, -0.09)), bm.verts.new(uvz(xb, ya, -0.09)),
            bm.verts.new(uvz(xb, yb, -0.09)), bm.verts.new(uvz(xa, yb, -0.09)),
        ])
    bm.to_mesh(me); bm.free()
    gm = bpy.data.materials.new("_VerifGroundMat")
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.19, 0.09, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    gnd = bpy.data.objects.new("_VerifGround", me)
    scene.collection.objects.link(gnd)

    cam_data = bpy.data.cameras.new("Verifier3_FIJI_Cam")
    cam_obj = bpy.data.objects.new("Verifier3_FIJI_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # 3 Independent Exterior Probes
    scene.cycles.samples = 14
    ext_probes = [
        ("ext_p01_west_portal_shield_close",  (-12.0,  11.5,  3.0), ( 0.0, 12.7,  4.2), 30.0, 250.0),
        ("ext_p02_south_portal_addition",     ( 11.5, -24.5,  2.8), (11.5,-12.5,  3.8), 28.0, 195.0),
        ("ext_p03_east_lightwell_ne_wing",    ( 40.0,   6.0,  5.5), (16.0,  8.0,  5.0), 28.0,  95.0),
    ]
    for name, loc, tgt, lens, sun_rot in ext_probes:
        sky.sun_rotation = math.radians(sun_rot)
        point_camera(cam_obj, loc, tgt, lens=lens)
        scene.render.filepath = os.path.abspath(os.path.join(RENDER_DIR, f"{name}.png"))
        bpy.ops.render.render(write_still=True)
        print(f"[PROBE] {name}.png")

    # 5 Independent Interior Probes (100% Native Illumination — ZERO Added Lights!)
    gnd.hide_render = True
    bg.inputs["Strength"].default_value = 0.08
    scene.cycles.samples = 16
    int_probes = [
        ("int_p01_f1_brotherhood_ada_doors",  (  6.2,  -9.6,  1.65), (14.8,  -2.2,  1.50), 22.0, 215.0),
        ("int_p02_f1_library_ne_guardrail",   ( 16.2,  16.8,  1.65), (21.5,  22.6,  1.50), 22.0, 120.0),
        ("int_p03_f2_corridor_north_ne_wall", (  7.5,  20.2,  5.20), (19.0,  20.2,  5.10), 22.0,  45.0),
        ("int_p04_bsmt_nw_mech_boilers",      (  1.5,  21.2, -1.50), ( 7.5,  23.8, -1.70), 20.0,  45.0),
        ("int_p05_bsmt_archive_and_hall",     ( 13.8,   4.0, -1.50), (19.6,   7.2, -1.70), 20.0,  45.0),
    ]
    for name, loc, tgt, lens, sun_rot in int_probes:
        sky.sun_rotation = math.radians(sun_rot)
        point_camera(cam_obj, loc, tgt, lens=lens)
        scene.render.filepath = os.path.abspath(os.path.join(RENDER_DIR, f"{name}.png"))
        bpy.ops.render.render(write_still=True)
        print(f"[PROBE] {name}.png")

    print("VERIFIER_3_FIJI_REVIEW_R02_COMPLETE")


if __name__ == "__main__":
    main()
