"""
Independent Second-Pass Review Audit & 11-Probe Cycles Renderer (@verifier-1)
Rank 117: Sigma Kappa Sorority (massing_house_301840869_1b80ace) — review_r02
"""
import hashlib
import json
import math
import os
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_house_301840869_1b80ace"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
ASSET_PATH = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")
OUT_DIR = os.path.join("audit", ASSET_ID, "second_pass", "review_r02")
RENDER_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDER_DIR, exist_ok=True)

OX, OY = -508.848457, 162.412921
THETA_U = math.radians(1.421044)
COS_U, SIN_U = math.cos(THETA_U), math.sin(THETA_U)


def uv_to_world(u, v, z=0.0):
    return Vector((OX + u * COS_U - v * SIN_U, OY + u * SIN_U + v * COS_U, z))


def world_to_uv(p):
    rx, ry = p.x - OX, p.y - OY
    return (rx * COS_U + ry * SIN_U, -rx * SIN_U + ry * COS_U, p.z)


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
    """Exact polygon/quad-level 2D-clipped SAT (incl. intra-object diff-mat & same-mat)."""
    origin = Vector((OX, OY, 0.0))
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
            if abs(n.z) > 0.98 and abs(c_w.z) < 0.025:
                continue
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
                        u, v, z = world_to_uv(ci)
                        rec = {
                            "pair": sorted([mi, mj]),
                            "objs": [oi, oj],
                            "intra_obj": oi == oj,
                            "area_m2": round(a, 4),
                            "plane_delta_mm": round(dist_real * 1000.0, 2),
                            "uvz": [round(u, 2), round(v, 2), round(z, 2)],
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


def audit_glazing_obstruction(mesh_objs, check_dist=0.45):
    opaque_verts, opaque_tris, opaque_mats = [], [], []
    glass_polys = []
    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "NONE" for m in me.materials]
        v_offset = len(opaque_verts)
        verts_w = [mw @ v.co for v in me.vertices]
        has_opaque = False
        for p in me.polygons:
            mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            is_glass = ("Glass" in mat or "Glazing" in mat)
            if is_glass:
                n = (nm @ p.normal).normalized()
                if abs(n.z) < 0.35 and p.area >= 0.04:
                    pts = [verts_w[vi] for vi in p.vertices]
                    c = sum(pts, Vector((0, 0, 0))) / len(pts)
                    glass_polys.append((obj.name, mat, pts, c, n, p.area))
            else:
                has_opaque = True
        if has_opaque:
            opaque_verts.extend(verts_w)
            for p in me.polygons:
                mat = mats[p.material_index] if p.material_index < len(mats) else "NONE"
                if "Glass" in mat or "Glazing" in mat:
                    continue
                if any(k in mat for k in ("Muntin", "Sash", "Mullion", "Frame", "Trim", "Blind", "Curtain")):
                    continue
                vs = list(p.vertices)
                for k in range(1, len(vs) - 1):
                    opaque_tris.append((v_offset + vs[0], v_offset + vs[k], v_offset + vs[k + 1]))
                    opaque_mats.append(f"{obj.name}:{mat}")

    bvh = BVHTree.FromPolygons(opaque_verts, opaque_tris)
    blocked = []
    for oname, mat, pts, c, n, area in glass_polys:
        sample_pts = [c.lerp(pt, 0.45) for pt in pts[:4]]
        both_blocked = True
        hit_mat = None
        for sign in (1.0, -1.0):
            dir_v = n * sign
            hits = 0
            for sp in sample_pts:
                loc, hn, idx, dist = bvh.ray_cast(sp + dir_v * 0.015, dir_v, check_dist)
                if loc is not None:
                    hits += 1
                    hit_mat = opaque_mats[idx]
            if hits < len(sample_pts):
                both_blocked = False
                break
        if both_blocked:
            u, v, z = world_to_uv(c)
            blocked.append({
                "obj": oname,
                "mat": mat,
                "uvz": [round(u, 2), round(v, 2), round(z, 2)],
                "area": round(area, 3),
                "blocker": hit_mat,
            })
    return len(glass_polys), blocked


def inspect_materials():
    mat_info = {}
    for m in bpy.data.materials:
        if not m.node_tree:
            mat_info[m.name] = {"use_nodes": False}
            continue
        node_types = sorted(set(n.bl_idname for n in m.node_tree.nodes))
        mat_info[m.name] = {
            "node_types": node_types,
            "has_bsdf_glass": "ShaderNodeBsdfGlass" in node_types,
        }
    return mat_info


def point_camera(cam_obj, loc_uvz, tgt_uvz, lens=28.0):
    loc = uv_to_world(*loc_uvz)
    tgt = uv_to_world(*tgt_uvz)
    cam_obj.location = loc
    direction = (tgt - loc).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.type = "PERSP"
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.08
    cam_obj.data.clip_end = 500.0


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

    d5, dp5, s5, sp5 = audit_polygon_sat(mesh_objs, max_dist=0.005, min_area=0.005)
    d6, dp6, s6, sp6 = audit_polygon_sat(mesh_objs, max_dist=0.006, min_area=0.005)
    g_checked, g_blocked = audit_glazing_obstruction(mesh_objs, check_dist=0.45)
    mat_info = inspect_materials()
    glass_mats = {k: v for k, v in mat_info.items() if "Glass" in k or "Glaz" in k or v.get("has_bsdf_glass")}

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
        "sat_5mm_diff_count": len(d5),
        "sat_5mm_same_count": len(s5),
        "sat_6mm_diff_count": len(d6),
        "sat_6mm_diff_pairs": dp6,
        "sat_6mm_diff_samples": d6[:10],
        "sat_6mm_same_count": len(s6),
        "sat_6mm_same_pairs": sp6,
        "sat_6mm_same_samples": s6[:10],
        "glazing_panes_checked": g_checked,
        "blocked_glazing_count": len(g_blocked),
        "blocked_glazing_samples": g_blocked[:10],
        "glass_materials": glass_mats,
        "blender": bpy.app.version_string,
    }
    with open(os.path.join(OUT_DIR, "inspection_report.json"), "w", encoding="utf-8") as f:
        json.dump(audit, f, indent=2)
    print(f"[V1-SK] sha={asset_sha[:12]} d5={len(d5)} s5={len(s5)} d6={len(d6)} s6={len(s6)} blk={len(g_blocked)}/{g_checked}", flush=True)

    # --- CYCLES SETUP (840x540 @ 16 samples + denoising) ---
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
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
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("Verifier1_SK_World")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(120.0)
    bg.inputs["Strength"].default_value = 0.16
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=180.0, location=uv_to_world(14.0, 19.0, -0.01))
    gnd = bpy.context.active_object
    gnd_mat = bpy.data.materials.new("Verifier1_SK_Ground")
    gnd_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.15, 0.21, 0.11, 1.0)
    gnd_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
    gnd.data.materials.append(gnd_mat)

    cam_data = bpy.data.cameras.new("Verifier1_SK_Cam")
    cam_obj = bpy.data.objects.new("Verifier1_SK_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    ext_probes = [
        ("ext_p01_east_portico_chimney",    (42.0,  26.0, 3.4), (24.5, 22.5, 5.2), 30.0, 115.0),
        ("ext_p02_north_portico_dormers",   (26.0,  55.0, 4.4), (12.5, 34.0, 5.8), 30.0,  45.0),
        ("ext_p03_south_stair_shed_dormer", (34.0, -14.0, 4.2), (18.0,  5.0, 5.2), 30.0, 165.0),
        ("ext_p04_west_sundeck_rear",       (-6.0,   5.0, 4.8), (11.0, 18.0, 5.2), 28.0, 245.0),
    ]
    for name, loc, tgt, lens, sun_rot in ext_probes:
        sky.sun_rotation = math.radians(sun_rot)
        point_camera(cam_obj, loc, tgt, lens=lens)
        scene.render.filepath = os.path.abspath(os.path.join(RENDER_DIR, f"{name}.png"))
        bpy.ops.render.render(write_still=True)
        print(f"[V1-SK] Rendered {name}", flush=True)

    bg.inputs["Strength"].default_value = 0.14
    sky.sun_rotation = math.radians(125.0)
    int_probes = [
        ("int_p01_f1_house_director_suite",    (23.2, 12.8,  2.35), (20.2,  2.2,  1.95), 21.0),
        ("int_p02_f1_powder_room",             (15.2, 10.6,  2.30), (13.2, 13.6,  1.85), 20.0),
        ("int_p03_f2_main_stair_corridor",     (19.5, 23.2,  5.55), (15.5, 17.5,  5.10), 20.0),
        ("int_p04_f3_south_dormer_and_stair",  (23.0,  8.8,  8.55), (14.5,  2.6,  8.10), 21.0),
        ("int_p05_bsm_laundry",                (12.2, 22.8, -0.55), ( 7.2, 16.0, -1.05), 21.0),
        ("int_p06_bsm_center_rec_fitness",     (19.5, 22.0, -0.55), (18.0,  4.0, -0.95), 20.0),
        ("int_p07_f2_community_bath_mirror",   (11.15, 25.4, 5.50), (13.2, 28.8,  5.20), 20.0),
    ]
    for name, loc, tgt, lens in int_probes:
        gnd.hide_render = (loc[2] < 0.0)
        point_camera(cam_obj, loc, tgt, lens=lens)
        scene.render.filepath = os.path.abspath(os.path.join(RENDER_DIR, f"{name}.png"))
        bpy.ops.render.render(write_still=True)
        print(f"[V1-SK] Rendered {name}", flush=True)

    print("SK_R02_VERIFY_DONE", flush=True)


if __name__ == "__main__":
    main()
