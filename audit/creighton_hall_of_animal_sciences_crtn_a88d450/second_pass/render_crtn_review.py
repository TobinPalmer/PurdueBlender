"""
Independent-Grade Geometry Audit & Multi-Angle Cycles Review Renderer for CRTN
(Rank 143: Hobart and Russell Creighton Hall of Animal Sciences, massing_creighton_hall_of_animal_sciences_crtn_a88d450)
"""

import bpy
import bmesh
import math
import json
import sys
import hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_REL = Path("modular/buildings/massing_creighton_hall_of_animal_sciences_crtn_a88d450.blend")
SCENE_NAME = "Building_massing_creighton_hall_of_animal_sciences_crtn_a88d450"
COLL_NAME = "Asset_massing_creighton_hall_of_animal_sciences_crtn_a88d450"

CX, CY = -437.0085, -672.0729
THETA = math.radians(-0.9685)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

def W(u, v, z):
    return Vector((CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z))


# ============================================================================
# 1. EXACT CENTER-REFERENCED 2D-CLIPPED POLYGON SAT + BVH GLAZING AUDIT
# ============================================================================
def _clip_poly_2d(subject, clip):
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


def _poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        a += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
    return 0.5 * abs(a)


def _ensure_ccw(pts):
    a = 0.0
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        a += pts[i][0] * pts[j][1] - pts[j][0] * pts[i][1]
    return list(reversed(pts)) if a < 0.0 else pts


def run_geometry_audit():
    origin_ref = Vector((CX, CY, 0.0))
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    cam_objs = [o for o in bpy.data.objects if o.type == "CAMERA"]
    font_objs = [o for o in bpy.data.objects if o.type == "FONT"]
    light_objs = [o for o in bpy.data.objects if o.type == "LIGHT"]

    bad_lights = [
        o.name for o in light_objs
        if o.visible_camera or o.visible_glossy or o.visible_shadow or o.visible_transmission
    ]
    unpacked_imgs = [im.name for im in bpy.data.images if not im.packed_file and im.filepath]

    # Collect polygons in center-referenced coordinates (eliminates large-coord float drift!)
    polys = []
    min_pt = Vector((1e9, 1e9, 1e9))
    max_pt = Vector((-1e9, -1e9, -1e9))
    total_faces = 0

    for obj in mesh_objs:
        me = obj.data
        mw = obj.matrix_world
        mats = [m.name if m else "NONE" for m in me.materials]
        verts_w = [mw @ v.co for v in me.vertices]
        for vw in verts_w:
            min_pt.x = min(min_pt.x, vw.x); min_pt.y = min(min_pt.y, vw.y); min_pt.z = min(min_pt.z, vw.z)
            max_pt.x = max(max_pt.x, vw.x); max_pt.y = max(max_pt.y, vw.y); max_pt.z = max(max_pt.z, vw.z)
        verts_c = [vw - origin_ref for vw in verts_w]
        for p in me.polygons:
            total_faces += 1
            if p.area < 1e-4:
                continue
            pts = [verts_c[vi] for vi in p.vertices]
            n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
            nl = n.length
            if nl < 1e-8:
                continue
            n /= nl
            # Canonical normal sign
            canon = n.copy()
            if (canon.x < -1e-4) or (abs(canon.x) <= 1e-4 and canon.y < -1e-4) or (abs(canon.x) <= 1e-4 and abs(canon.y) <= 1e-4 and canon.z < 0.0):
                canon = -canon
            d = canon.dot(pts[0])
            mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            xs = [q.x for q in pts]; ys = [q.y for q in pts]; zs = [q.z for q in pts]
            polys.append((obj.name, mname, n, canon, d, pts, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)), p.area))

    # Bucket coplanar faces by quantized canonical normal + plane offset (tol = 6.2 mm)
    buckets = {}
    for idx, rec in enumerate(polys):
        _, _, _, canon, d, _, _, _ = rec
        nk = (round(canon.x * 20.0), round(canon.y * 20.0), round(canon.z * 20.0))
        dk = int(math.floor(d / 0.008))
        for off in (-1, 0, 1):
            buckets.setdefault((nk, dk + off), []).append(idx)

    seen_pairs = set()
    diff_hits = []
    same_hits = []
    for key, idxs in buckets.items():
        if len(idxs) < 2:
            continue
        for i in range(len(idxs)):
            a = idxs[i]
            oa, ma, na, ca, da, ptsa, bba, aa = polys[a]
            for j in range(i + 1, len(idxs)):
                b = idxs[j]
                pair = (a, b) if a < b else (b, a)
                if pair in seen_pairs:
                    continue
                ob, mb, nb, cb, db, ptsb, bbb, ab = polys[b]
                # Fast AABB + normal + plane distance filter
                if bba[1] < bbb[0] - 0.007 or bbb[1] < bba[0] - 0.007: continue
                if bba[3] < bbb[2] - 0.007 or bbb[3] < bba[2] - 0.007: continue
                if bba[5] < bbb[4] - 0.007 or bbb[5] < bba[4] - 0.007: continue
                if na.dot(nb) < 0.9985:
                    continue
                dist = abs(ca.dot(ptsb[0]) - da)
                if dist > 0.0062:
                    continue
                seen_pairs.add(pair)
                # Build orthonormal 2D basis on plane & exact Sutherland-Hodgman overlap area
                ref = Vector((0.0, 0.0, 1.0)) if abs(ca.z) < 0.9 else Vector((1.0, 0.0, 0.0))
                u_ax = ca.cross(ref).normalized()
                v_ax = ca.cross(u_ax).normalized()
                p2a = _ensure_ccw([(q.dot(u_ax), q.dot(v_ax)) for q in ptsa])
                p2b = _ensure_ccw([(q.dot(u_ax), q.dot(v_ax)) for q in ptsb])
                ov = _poly_area_2d(_clip_poly_2d(p2a, p2b))
                if ov > 0.0015:  # > 15 cm^2 real coplanar overlap
                    rec_hit = {
                        "obj_a": oa, "mat_a": ma, "obj_b": ob, "mat_b": mb,
                        "dist_mm": round(dist * 1000.0, 2), "area_m2": round(ov, 4),
                        "center_local": [round(sum(q.x for q in ptsa)/len(ptsa), 2),
                                         round(sum(q.y for q in ptsa)/len(ptsa), 2),
                                         round(sum(q.z for q in ptsa)/len(ptsa), 2)],
                    }
                    if ma != mb:
                        diff_hits.append(rec_hit)
                    else:
                        same_hits.append(rec_hit)

    # BVH Blocked Exterior Glazing Audit (0.32 m normal raycast against all opaque exterior/interior solids)
    opaque_verts = []
    opaque_polys = []
    ext_glass_faces = []
    for obj in mesh_objs:
        me = obj.data
        mw = obj.matrix_world
        mats = [m.name if m else "NONE" for m in me.materials]
        base = len(opaque_verts)
        vw = [mw @ v.co for v in me.vertices]
        opaque_verts.extend(vw)
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            if "Glass_Exterior" in mname or "Glass_Atrium" in mname:
                if p.area > 0.04:
                    c = sum((vw[vi] for vi in p.vertices), Vector()) / len(p.vertices)
                    n = (vw[p.vertices[1]] - vw[p.vertices[0]]).cross(vw[p.vertices[2]] - vw[p.vertices[0]]).normalized()
                    ext_glass_faces.append((c, n, mname))
            elif "Glass" not in mname:
                opaque_polys.append(tuple(base + vi for vi in p.vertices))

    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    blocked = 0
    blocked_samples = []
    for c, n, mn in ext_glass_faces:
        hit_p, _, _, d_p = bvh.ray_cast(c + n * 0.03, n, 0.29)
        hit_n, _, _, d_n = bvh.ray_cast(c - n * 0.03, -n, 0.29)
        if hit_p is not None and hit_n is not None:
            blocked += 1
            if len(blocked_samples) < 10:
                blocked_samples.append([round(c.x - CX, 2), round(c.y - CY, 2), round(c.z, 2), mn])

    asset_path = Path.cwd() / ASSET_REL
    sha256 = hashlib.sha256(asset_path.read_bytes()).hexdigest()
    report = {
        "asset": str(ASSET_REL),
        "sha256": sha256,
        "scene_ok": bpy.context.scene.name == SCENE_NAME,
        "collection_ok": COLL_NAME in bpy.data.collections,
        "mesh_count": len(mesh_objs),
        "total_faces": total_faces,
        "light_count": len(light_objs),
        "bad_lights": bad_lights,
        "cameras": len(cam_objs),
        "fonts": len(font_objs),
        "unpacked_images": unpacked_imgs,
        "bounds_world": {
            "x": [round(min_pt.x, 3), round(max_pt.x, 3)],
            "y": [round(min_pt.y, 3), round(max_pt.y, 3)],
            "z": [round(min_pt.z, 3), round(max_pt.z, 3)],
            "size_xyz": [round(max_pt.x - min_pt.x, 2), round(max_pt.y - min_pt.y, 2), round(max_pt.z - min_pt.z, 2)],
        },
        "sat_diff_mat_count": len(diff_hits),
        "sat_same_mat_count": len(same_hits),
        "sat_diff_samples": diff_hits[:12],
        "sat_same_samples": same_hits[:12],
        "ext_glass_faces": len(ext_glass_faces),
        "blocked_ext_glass": blocked,
        "blocked_samples": blocked_samples,
    }
    return report


# ============================================================================
# 2. CYCLES MULTI-ANGLE REVIEW RENDERER (EXTERIOR, 100% NATIVE INTERIOR, CUTAWAYS)
# ============================================================================
def setup_cycles(scene, samples=16, res_x=800, res_y=520):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 5
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    # Clean Nishita Daylight Sky (pure daylight for exterior; soft ambient daylight outside windows for interior!)
    world = bpy.data.worlds.new("CRTN_ReviewWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(142.0)  # NW/North-East crisp sunlit architecture!
    sky.air_density = 1.0
    bg.inputs["Strength"].default_value = 0.85
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return sky, bg


def add_ground_plane(scene):
    bm = bmesh.new()
    s = 220.0
    v0 = bm.verts.new(W(-s, -s, -0.015))
    v1 = bm.verts.new(W( s, -s, -0.015))
    v2 = bm.verts.new(W( s,  s, -0.015))
    v3 = bm.verts.new(W(-s,  s, -0.015))
    bm.faces.new((v0, v1, v2, v3))
    me = bpy.data.meshes.new("_ReviewGround")
    bm.to_mesh(me); bm.free()
    mat = bpy.data.materials.new("_ReviewGrass")
    mat.use_nodes = True
    bs = mat.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.14, 0.23, 0.11, 1.0)
    bs.inputs["Roughness"].default_value = 0.92
    me.materials.append(mat)
    ob = bpy.data.objects.new("_ReviewGround", me)
    scene.collection.objects.link(ob)
    return ob


def look_at(cam_obj, loc_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
    p0 = W(*loc_uvz)
    p1 = W(*tgt_uvz)
    cam_obj.location = p0
    direction = (p1 - p0).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens


def make_bisected_cutaway(z_cut):
    """Fast 0.05 s horizontal floor-plan cutaway via bmesh.ops.bisect_plane(clear_outer=True)!"""
    cut_objs = []
    for o in list(bpy.data.objects):
        if o.type != "MESH" or o.name.startswith("_"):
            continue
        o.hide_render = True
        me = o.data.copy()
        bm = bmesh.new()
        bm.from_mesh(me)
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(
            bm, geom=geom, plane_co=Vector((CX, CY, z_cut)),
            plane_no=Vector((0.0, 0.0, 1.0)), clear_outer=True, clear_inner=False
        )
        bm.to_mesh(me); bm.free()
        co = bpy.data.objects.new(f"_Cut_{o.name}", me)
        co.matrix_world = o.matrix_world.copy()
        bpy.context.scene.collection.objects.link(co)
        cut_objs.append(co)
    return cut_objs


def cleanup_cutaway(cut_objs):
    for co in cut_objs:
        me = co.data
        bpy.data.objects.remove(co, do_unlink=True)
        bpy.data.meshes.remove(me)
    for o in bpy.data.objects:
        if o.type == "MESH" and not o.name.startswith("_"):
            o.hide_render = False


VIEWS = [
    # --- 10 Exterior, Roof & Architectural Detail Views ---
    ("01_ext_nw_hero",          (-62.0,  58.0, 14.0), ( -6.0,   4.0,  7.0), 34.0, "ext", 215.0, 0.0),
    ("02_ext_ne_hero",          ( 66.0,  58.0, 14.0), (  4.0,   4.0,  7.5), 34.0, "ext", 130.0, 0.0),
    ("03_ext_north_facade_sign",(-10.0,  46.0,  8.5), ( -7.0,  16.0,  7.5), 36.0, "ext", 165.0, 0.0),
    ("04_ext_east_russell",     ( 78.0,  -4.0,  6.5), ( 43.0,  -4.0,  7.8), 32.0, "ext", 110.0, 0.0),
    ("05_ext_west_ahlers",      (-78.0,  -4.0,  6.5), (-43.0,  -3.0,  7.0), 32.0, "ext", 245.0, 0.0),
    ("06_ext_sw_south",         (-64.0, -56.0, 12.0), ( -6.0, -14.0,  7.5), 32.0, "ext", 315.0, 0.0),
    ("07_ext_se_south",         ( 66.0, -52.0, 12.0), ( 12.0, -14.0,  8.0), 32.0, "ext",  45.0, 0.0),
    ("08_ext_roof_aerial",      ( 48.0,  48.0, 48.0), (  0.0,  -2.0, 14.0), 34.0, "ext", 135.0, 0.0),
    ("09_ext_north_atrium_det", ( -6.0,  29.0,  3.5), ( -8.0,  15.5,  5.5), 30.0, "ext", 170.0, 0.0),
    ("10_ext_east_tower_det",   ( 60.0, -10.0,  7.5), ( 44.5,  -8.0,  7.5), 36.0, "ext", 105.0, 0.0),
    # --- 10 100%-Native-Lit Interior Views ---
    ("11_int_atrium_grand",     ( 12.0,  14.2,  2.2), ( -5.5,   4.5,  3.6), 22.0, "int", 160.0, 0.6),
    ("12_int_atrium_overlook",  (-12.0,   6.0,  7.0), (  5.0,  12.5,  3.5), 22.0, "int", 160.0, 0.6),
    ("13_int_classroom_1042",   (-30.5,   5.2,  1.9), (-40.5,   7.8,  1.8), 22.0, "int", 160.0, 0.7),
    ("14_int_auditorium_1018",  (-17.8,  -3.5,  2.3), (-40.5,  -8.5,  2.0), 22.0, "int", 160.0, 0.7),
    ("15_int_wet_lab_l2",       ( 14.4, -14.0,  6.9), ( 26.5,  -5.5,  6.2), 22.0, "int", 160.0, 0.6),
    ("16_int_fume_hoods_det",   ( 21.0,  -6.5,  6.7), ( 25.0,  -2.2,  6.4), 26.0, "int", 160.0, 0.6),
    ("17_int_boardroom_3040",   (  7.5,   3.5, 11.8), (-14.5,   6.6, 11.4), 22.0, "int", 160.0, 0.7),
    ("18_int_faculty_office",   ( 18.0,   3.0, 11.6), ( 20.5,   9.0, 11.1), 24.0, "int", 160.0, 0.7),
    ("19_int_restroom_ada",     (  0.6, -11.5,  1.7), (  3.8,  -2.0,  1.4), 22.0, "int", 160.0, 0.7),
    ("20_int_glazed_stairwell", ( 44.5, -13.2,  2.4), ( 43.4,  -3.0,  4.8), 22.0, "int", 110.0, 0.6),
    # --- 3 Horizontal Floor-Plan Cutaways ---
    ("21_cutaway_L1",           (  0.0,   0.0, 88.0), (  0.0,   0.0,  1.5), 35.0, "cut", 140.0, 0.0),
    ("22_cutaway_L2",           (  0.0,   0.0, 88.0), (  0.0,   0.0,  6.5), 35.0, "cut", 140.0, 0.0),
    ("23_cutaway_L3",           (  0.0,   0.0, 88.0), (  0.0,   0.0, 11.5), 35.0, "cut", 140.0, 0.0),
    # --- 8 Exact @verifier-3 review_r01 Probe Re-Checks (strict neutral AgX exposure=0.0!) ---
    ("ext_p01_north_atrium_sign_close",   ( -6.0,  32.0,  4.0), ( -6.0,  15.5,  6.2), 28.0, "ext", 165.0, 0.0),
    ("ext_p02_west_tower_entry_close",    (-66.0,   4.0,  3.5), (-45.0,  -3.5,  5.5), 28.0, "ext", 240.0, 0.0),
    ("ext_p03_south_connector_sunshades", ( -8.0, -40.0,  5.5), ( -5.0, -14.5,  6.5), 28.0, "ext", 325.0, 0.0),
    ("int_p01_atrium_stair_and_plaque",   (  5.5,  14.2,  1.8), (  9.5,   6.0,  2.6), 21.0, "int", 160.0, 0.0),
    ("int_p02_l1_restroom_stalls_reverse",(  3.2,  -3.5,  1.7), (  3.2, -13.5,  1.4), 21.0, "int", 160.0, 0.0),
    ("int_p03_l1_se_conf_and_admin",      ( 15.5,  -4.5,  1.8), ( 26.5, -10.5,  1.5), 22.0, "int", 140.0, 0.0),
    ("int_p04_l1_elevator_and_connector", ( -6.5,  -2.5,  1.8), ( -6.5, -15.5,  1.7), 22.0, "int", 160.0, 0.0),
    ("int_p05_l2_wet_lab_sink_close",     ( 23.0, -11.5,  6.7), ( 18.0,  -8.0,  6.1), 24.0, "int", 160.0, 0.0),
]
CUT_ZS = {"21_cutaway_L1": 3.20, "22_cutaway_L2": 8.10, "23_cutaway_L3": 13.00}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    skip_audit = "--skip-audit" in argv
    only_arg = None
    out_dir = Path("audit/massing_creighton_hall_of_animal_sciences_crtn_a88d450/second_pass/revision_r02/renders")
    for i, a in enumerate(argv):
        if a == "--only" and i + 1 < len(argv):
            only_arg = argv[i + 1]
        elif a == "--out" and i + 1 < len(argv):
            out_dir = Path(argv[i + 1])

    bpy.ops.wm.open_mainfile(filepath=str(Path.cwd() / ASSET_REL))
    scene = bpy.context.scene

    if not skip_audit:
        rep = run_geometry_audit()
        audit_path = Path.cwd() / out_dir.parent / "audit_report.json"
        audit_path.parent.mkdir(parents=True, exist_ok=True)
        audit_path.write_text(json.dumps(rep, indent=2), encoding="utf-8")
        print(f"[AUDIT] Faces={rep['total_faces']:,} | Lights={rep['light_count']} (bad={len(rep['bad_lights'])}) | "
              f"SAT diff={rep['sat_diff_mat_count']} same={rep['sat_same_mat_count']} | "
              f"BlockedGlass={rep['blocked_ext_glass']}/{rep['ext_glass_faces']} | "
              f"Bounds={rep['bounds_world']['size_xyz']} | Z={rep['bounds_world']['z']}")
        if rep["sat_diff_mat_count"] > 0:
            print("[AUDIT] DIFF-MAT SAT SAMPLES:", json.dumps(rep["sat_diff_samples"][:6], indent=2))
        if rep["sat_same_mat_count"] > 0:
            print("[AUDIT] SAME-MAT SAT SAMPLES:", json.dumps(rep["sat_same_samples"][:6], indent=2))
        if rep["blocked_ext_glass"] > 0:
            print("[AUDIT] BLOCKED GLASS SAMPLES:", rep["blocked_samples"])

    if only_arg == "NONE":
        return

    wanted = None if only_arg is None else set(s.strip() for s in only_arg.split(",") if s.strip())
    (Path.cwd() / out_dir).mkdir(parents=True, exist_ok=True)
    sky, bg = setup_cycles(scene, samples=16, res_x=800, res_y=520)
    add_ground_plane(scene)

    cam_data = bpy.data.cameras.new("_ReviewCam")
    cam_data.clip_start = 0.1
    cam_data.clip_end = 500.0
    cam_obj = bpy.data.objects.new("_ReviewCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    for vname, loc, tgt, lens, mode, sun_az, exp in VIEWS:
        if wanted is not None and vname not in wanted:
            continue
        sky.sun_rotation = math.radians(sun_az)
        bg.inputs["Strength"].default_value = 0.16 if mode != "int" else 0.12
        scene.view_settings.exposure = 0.0
        cut_objs = []
        if mode == "cut":
            cut_objs = make_bisected_cutaway(CUT_ZS[vname])
            look_at(cam_obj, loc, tgt, ortho_scale=106.0)
        else:
            look_at(cam_obj, loc, tgt, lens=lens)
        out_png = Path.cwd() / out_dir / f"{vname}.png"
        scene.render.filepath = str(out_png)
        bpy.ops.render.render(write_still=True)
        print(f"[RENDER] Saved {vname}.png")
        if cut_objs:
            cleanup_cutaway(cut_objs)


if __name__ == "__main__":
    main()
