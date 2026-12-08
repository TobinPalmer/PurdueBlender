"""
Independent Second-Pass Review Audit, Floor-Plan Cutaways & 8-Probe Cycles Renderer (@verifier-2)
Rank 129: Frances M. Shealy Residence Hall (SHLY, massing_shealy_frances_m_residence_hall_a210e50) — review_r01
"""
import hashlib
import json
import math
import os
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_shealy_frances_m_residence_hall_a210e50"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
ASSET_PATH = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/review_r01")
RENDER_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDER_DIR, exist_ok=True)

OX, OY, THETA = -595.416, -134.392, 0.0050904
CT, ST = math.cos(THETA), math.sin(THETA)
IS2 = 1.0 / math.sqrt(2.0)
U_C, V_RIDGE = 5.4025, -6.661


def uv_w(u, v, z):
    return Vector((OX + u * CT - v * ST, OY + u * ST + v * CT, z))


def wing_w(side, s, t, z):
    u = side * (U_C + (s + t) * IS2)
    v = V_RIDGE + (-s + t) * IS2
    return uv_w(u, v, z)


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
                if p.area >= 0.08:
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
        hp = bvh.ray_cast(c + n * 0.03, n, 0.32)
        hm = bvh.ray_cast(c - n * 0.03, -n, 0.32)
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


def point_camera(cam_obj, loc, tgt, lens=28.0):
    cam_obj.location = loc
    direction = (tgt - loc).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.type = "PERSP"
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.08
    cam_obj.data.clip_end = 500.0


def render_cutaway(scene, cam_obj, mesh_objs, name, z_cut, z_bot):
    """Temporary BMesh-clipped floor-plan cutaway (never saved!)."""
    clones = []
    for o in mesh_objs:
        o.hide_render = True
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        # Keep only geometry between z_bot and z_cut
        bmesh.ops.bisect_plane(
            bm,
            geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
            plane_co=(OX, OY, z_cut),
            plane_no=(0, 0, 1),
            clear_outer=True,
        )
        bmesh.ops.bisect_plane(
            bm,
            geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
            plane_co=(OX, OY, z_bot),
            plane_no=(0, 0, 1),
            clear_inner=True,
        )
        me = bpy.data.meshes.new(f"_Cut_{name}_{o.name}")
        bm.to_mesh(me)
        bm.free()
        for m in o.data.materials:
            me.materials.append(m)
        co = bpy.data.objects.new(f"_Cut_{name}_{o.name}", me)
        scene.collection.objects.link(co)
        clones.append(co)

    cam_obj.data.type = "ORTHO"
    cam_obj.data.ortho_scale = 74.0
    cam_obj.location = uv_w(0.0, -16.5, z_cut + 28.0)
    cam_obj.rotation_euler = (0.0, 0.0, THETA)
    scene.view_settings.exposure = 0.25
    scene.render.filepath = os.path.abspath(os.path.join(RENDER_DIR, f"{name}.png"))
    bpy.ops.render.render(write_still=True)

    for co in clones:
        me = co.data
        bpy.data.objects.remove(co, do_unlink=True)
        bpy.data.meshes.remove(me)
    for o in mesh_objs:
        o.hide_render = False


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
    print("SHLY_R01_GEOMETRY_AUDIT:", json.dumps(audit, indent=2))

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

    world = bpy.data.worlds.new("Verifier_SHLY_World")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(35.0)
    bg.inputs["Strength"].default_value = 0.14
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_plane_add(size=240.0, location=(OX, OY - 15.0, -0.02))
    gnd = bpy.context.active_object
    gnd_mat = bpy.data.materials.new("Verifier_SHLY_Ground")
    gnd_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.18, 0.28, 0.11, 1.0)
    gnd_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gnd.data.materials.append(gnd_mat)

    cam_data = bpy.data.cameras.new("Verifier_SHLY_Cam")
    cam_obj = bpy.data.objects.new("Verifier_SHLY_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # 3 Independent Exterior Detail Probes (South roof poke-through, North portal/oriel, East wing crenellated bay)
    ext_probes = [
        ("probe_ext_01_south_gable_roof_valley",  uv_w( 0.0, -30.0, 15.5), uv_w(0.0, -11.0, 12.2), 34.0, 145.0),
        ("probe_ext_02_north_oriel_gable_close",  uv_w(-8.0,  18.0, 10.5), uv_w(0.0,   0.0, 11.0), 32.0,  35.0),
        ("probe_ext_03_nw_wing_gables_close",     wing_w(-1, 15.0, 22.0, 10.0), wing_w(-1, 15.0, 5.5, 9.5), 32.0, 45.0),
    ]
    for name, loc, tgt, lens, sun_rot in ext_probes:
        sky.sun_rotation = math.radians(sun_rot)
        scene.view_settings.exposure = 0.0
        point_camera(cam_obj, loc, tgt, lens=lens)
        scene.render.filepath = os.path.abspath(os.path.join(RENDER_DIR, f"{name}.png"))
        bpy.ops.render.render(write_still=True)

    # 4 Independent Unposed Interior Probes (100% Native Illumination)
    gnd.hide_render = True
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.48, 0.58, 0.72, 1.0)
    bg.inputs["Strength"].default_value = 0.35
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    int_probes = [
        ("probe_int_01_f2_west_corridor_unposed", wing_w(-1, 6.0, 0.0, 6.4),   wing_w(-1, 22.0, 0.0, 6.3), 22.0, 0.35),
        ("probe_int_02_f2_east_stair_landing",    wing_w( 1, 20.5, -1.0, 6.4), wing_w( 1, 25.0, -4.0, 6.2), 22.0, 0.35),
        ("probe_int_03_f3_west_wing_corridor",    wing_w(-1, 10.0, 0.0, 9.5),  wing_w(-1, 24.0, 0.0, 9.4), 22.0, 0.35),
        ("probe_int_04_f4_attic_wing_interior",   wing_w(-1, 6.0, 0.0, 12.4),  wing_w(-1, 18.0, 0.0, 12.2), 22.0, 0.40),
    ]
    for name, loc, tgt, lens, exp in int_probes:
        scene.view_settings.exposure = exp
        point_camera(cam_obj, loc, tgt, lens=lens)
        scene.render.filepath = os.path.abspath(os.path.join(RENDER_DIR, f"{name}.png"))
        bpy.ops.render.render(write_still=True)

    # 3 Independent Floor-Plan Cutaways (Basement, F01, F02)
    scene.render.resolution_x = 840
    scene.render.resolution_y = 640
    bg.inputs["Color"].default_value = (0.04, 0.05, 0.07, 1.0)
    bg.inputs["Strength"].default_value = 0.15
    render_cutaway(scene, cam_obj, mesh_objs, "plan_00_basement", -0.20, -2.60)
    render_cutaway(scene, cam_obj, mesh_objs, "plan_01_f1_public", 3.90, 1.05)
    render_cutaway(scene, cam_obj, mesh_objs, "plan_02_f2_residential", 7.10, 4.70)

    print("VERIFIER_2_SHLY_REVIEW_R01_COMPLETE")


if __name__ == "__main__":
    main()
