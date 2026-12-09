"""Independent verifier geometry, portability, exact 2D-clipped coplanar overlap, 4-quadrant glazing, and 100%-native interior renderer for Phi Delta Theta (PDT r02)."""
import os
import json
import math
import hashlib
from collections import defaultdict, Counter
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BUILDING_ID = "massing_phi_delta_theta_258cddd"
ASSET_PATH = os.path.abspath(f"modular/buildings/{BUILDING_ID}.blend")
OUT_DIR = os.path.abspath(f"audit/{BUILDING_ID}/second_pass/review_r02/renders")
OUT_JSON = os.path.abspath(f"audit/{BUILDING_ID}/second_pass/review_r02/geometry_inspection.json")
EXPECTED_COL = f"Asset_{BUILDING_ID}"

OX = 90.20
OY = -403.00
ANG_RAD = math.radians(0.80)
CA = math.cos(ANG_RAD)
SA = math.sin(ANG_RAD)


def to_world(u, v, z):
    return Vector((OX + u * CA - v * SA, OY + u * SA + v * CA, z))


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def get_world_bbox(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        if o.type not in {"MESH", "CURVE", "FONT"}:
            continue
        oe = o.evaluated_get(dg)
        for c in oe.bound_box:
            w = oe.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    return mn, mx


def poly_area_2d(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    s = 0.0
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return abs(s) * 0.5


def clip_convex_2d(subj, clip):
    area = sum(clip[i][0] * clip[(i + 1) % len(clip)][1] - clip[(i + 1) % len(clip)][0] * clip[i][1] for i in range(len(clip)))
    if area < 0:
        clip = list(reversed(clip))
    out = list(subj)
    for i in range(len(clip)):
        if not out:
            return []
        ax, ay = clip[i]
        bx, by = clip[(i + 1) % len(clip)]
        ex, ey = bx - ax, by - ay
        def inside(p):
            return ex * (p[1] - ay) - ey * (p[0] - ax) >= -1e-7
        def intersect(p1, p2):
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            denom = ex * dy - ey * dx
            if abs(denom) < 1e-12:
                return p1
            t = (ex * (ay - p1[1]) - ey * (ax - p1[0])) / denom
            return (p1[0] + t * dx, p1[1] + t * dy)
        inp = out
        out = []
        s = inp[-1]
        for e in inp:
            if inside(e):
                if not inside(s):
                    out.append(intersect(s, e))
                out.append(e)
            elif inside(s):
                out.append(intersect(s, e))
            s = e
    return out


def run_geometry_inspection():
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    digest = sha256(ASSET_PATH)

    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    col = bpy.data.collections.get(EXPECTED_COL)
    objs = list(col.all_objects) if col else []
    leaked = [o.name for o in bpy.data.objects if o not in objs]
    mn, mx = get_world_bbox(objs)

    total_verts = 0
    total_faces = 0
    mesh_count = 0
    light_count = 0
    visible_lights = []
    other_types = []
    for o in objs:
        if o.type == "LIGHT":
            light_count += 1
            if getattr(o, "visible_camera", True) or getattr(o, "visible_glossy", True) or getattr(o, "visible_transmission", True):
                visible_lights.append({
                    "name": o.name,
                    "visible_camera": getattr(o, "visible_camera", None),
                    "visible_glossy": getattr(o, "visible_glossy", None),
                    "visible_transmission": getattr(o, "visible_transmission", None),
                })
        elif o.type == "MESH":
            mesh_count += 1
            total_verts += len(o.data.vertices)
            total_faces += len(o.data.polygons)
        elif o.type == "EMPTY":
            pass
        else:
            other_types.append(f"{o.name}:{o.type}")

    packed_images = sorted([img.name for img in bpy.data.images if img.packed_file is not None])
    unpacked_images = [
        {"name": img.name, "filepath": img.filepath}
        for img in bpy.data.images if img.source == "FILE" and img.packed_file is None
    ]
    libraries = [lib.filepath for lib in bpy.data.libraries]

    faces_info = []
    glass_checks = []
    bm_solid = bmesh.new()
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = o.data
        mats = [m.name if m else "NONE" for m in me.materials]
        verts_w = [mw @ v.co for v in me.vertices]
        for poly in me.polygons:
            mname = mats[poly.material_index] if poly.material_index < len(mats) else "NONE"
            pts = [verts_w[vi] for vi in poly.vertices]
            n = (nm @ poly.normal).normalized()
            c = mw @ poly.center
            d = n.dot(c)
            xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
            faces_info.append((mname, o.name, n, d, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)), c, poly.area, pts))
            if ("glass" in mname.lower() or "glaz" in mname.lower()) and poly.area > 0.08 and abs(n.z) < 0.35:
                glass_checks.append((o.name, mname, c, n, poly.area, pts))
            elif "glass" not in mname.lower() and "glaz" not in mname.lower():
                bvs = [bm_solid.verts.new(p) for p in pts]
                try:
                    bm_solid.faces.new(bvs)
                except ValueError:
                    pass

    buckets = defaultdict(list)
    for idx, (mname, oname, n, d, bb, c, area, pts) in enumerate(faces_info):
        if area < 0.005:
            continue
        qn = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
        qd = round(d / 0.006)
        buckets[(qn, qd)].append(idx)

    overlaps = Counter()
    overlap_samples = []
    checked = set()
    for (qn, qd), idxs in buckets.items():
        cand = idxs + buckets.get((qn, qd + 1), [])
        for i in range(len(idxs)):
            a = idxs[i]
            ma, oa, na, da, bba, ca, aa, ptsa = faces_info[a]
            for j in range(i + 1, len(cand)):
                b = cand[j]
                if a == b:
                    continue
                pair = (a, b) if a < b else (b, a)
                if pair in checked:
                    continue
                checked.add(pair)
                mb, obn, nb, db, bbb, cb, ab, ptsb = faces_info[b]
                if ma == mb:
                    continue
                if na.dot(nb) < 0.995:
                    continue
                if abs(da - db) > 0.004:
                    continue
                if (min(bba[1], bbb[1]) < max(bba[0], bbb[0]) - 0.005 or
                    min(bba[3], bbb[3]) < max(bba[2], bbb[2]) - 0.005 or
                    min(bba[5], bbb[5]) < max(bba[4], bbb[4]) - 0.005):
                    continue
                ref = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
                t1 = na.cross(ref).normalized()
                t2 = na.cross(t1).normalized()
                p2a = [(p.dot(t1), p.dot(t2)) for p in ptsa]
                p2b = [(p.dot(t1), p.dot(t2)) for p in ptsb]
                inter = clip_convex_2d(p2a, p2b)
                iarea = poly_area_2d(inter)
                if iarea > 0.0005:
                    key = tuple(sorted([f"{oa}:{ma}", f"{obn}:{mb}"]))
                    overlaps[f"{key[0]} vs {key[1]}"] += 1
                    if len(overlap_samples) < 25:
                        overlap_samples.append({
                            "a": f"{oa}:{ma}", "b": f"{obn}:{mb}",
                            "plane_dist": round(abs(da - db), 5),
                            "overlap_area_m2": round(iarea, 5),
                            "center_a": [round(v, 3) for v in ca],
                        })

    bvh = BVHTree.FromBMesh(bm_solid)
    bm_solid.free()
    blocked_glass = []
    for oname, mname, c, n, area, pts in glass_checks:
        ref = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
        t1 = n.cross(ref).normalized()
        t2 = n.cross(t1).normalized()
        u_vals = [(p - c).dot(t1) for p in pts]
        v_vals = [(p - c).dot(t2) for p in pts]
        hu = 0.5 * (max(u_vals) - min(u_vals))
        hv = 0.5 * (max(v_vals) - min(v_vals))
        blocked_quads = 0
        for su in (-0.28, 0.28):
            for sv in (-0.28, 0.28):
                sp = c + t1 * (su * hu) + t2 * (sv * hv)
                hit_p = bvh.ray_cast(sp + n * 0.03, n, 0.35)
                hit_m = bvh.ray_cast(sp - n * 0.03, -n, 0.35)
                if hit_p[0] is not None and hit_m[0] is not None:
                    blocked_quads += 1
        if blocked_quads >= 3:
            blocked_glass.append({
                "obj": oname, "mat": mname,
                "center": [round(v, 3) for v in c],
                "area": round(area, 3), "blocked_quads": blocked_quads,
            })

    report = {
        "asset_path": ASSET_PATH,
        "asset_sha256": digest,
        "expected_collection": EXPECTED_COL,
        "collection_found": col is not None,
        "object_count": len(objs),
        "mesh_count": mesh_count,
        "light_count": light_count,
        "other_types": other_types,
        "visible_lights": visible_lights,
        "leaked_objects": leaked,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "bounds_min": [round(v, 4) for v in mn],
        "bounds_max": [round(v, 4) for v in mx],
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "packed_images": packed_images,
        "unpacked_external_images": unpacked_images,
        "external_libraries": libraries,
        "true_2d_diff_mat_coplanar_total": sum(overlaps.values()),
        "true_2d_diff_mat_coplanar_top": dict(overlaps.most_common(25)),
        "true_2d_diff_mat_samples": overlap_samples,
        "glazing_checked": len(glass_checks),
        "blocked_glazing_count": len(blocked_glass),
        "blocked_glazing_sample": blocked_glass[:20],
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("PDT r02 SHA256:", digest)
    print("Collection:", col is not None, "Objects:", len(objs), "Meshes:", mesh_count, "Lights:", light_count, "VisLights:", len(visible_lights), "Leaked:", len(leaked))
    print("Bounds:", report["bounds_min"], "..", report["bounds_max"], "Size:", report["size_m"])
    print("Packed imgs:", packed_images, "Unpacked:", len(unpacked_images))
    print("True 2D Diff-mat coplanar:", report["true_2d_diff_mat_coplanar_total"])
    print("Glazing checked:", len(glass_checks), "Blocked:", len(blocked_glass), flush=True)


def setup_scene(rx, ry, samples, interior=False, sun_elev=42.0, sun_rot=155.0):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 5
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.cycles.use_light_tree = False
    sc.cycles.sample_clamp_indirect = 4.0
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.45 if interior else 0.0

    w = bpy.data.worlds.new("VER_PDT_W")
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
    bg.inputs["Strength"].default_value = 0.16
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.world = w

    for o in list(bpy.data.objects):
        if o.name.startswith("VER_"):
            bpy.data.objects.remove(o, do_unlink=True)

    if not interior:
        bpy.ops.mesh.primitive_plane_add(size=180.0, location=to_world(0.0, 0.0, -0.02))
        g = bpy.context.active_object; g.name = "VER_Ground"
        gm = bpy.data.materials.new("VER_GM"); gm.use_nodes = True
        bsdf = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.14, 0.16, 0.12, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.92
        g.data.materials.append(gm)
    return sc


def render_cam(sc, fn, eye_uvz, tgt_uvz, lens=32.0, ortho=None):
    for o in list(bpy.data.objects):
        if o.name.startswith("VER_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("VER_Cam")
    cd.lens = lens; cd.clip_start = 0.08; cd.clip_end = 500.0
    if ortho:
        cd.type = "ORTHO"; cd.ortho_scale = ortho
    c = bpy.data.objects.new("VER_Cam", cd)
    sc.collection.objects.link(c)
    c.location = to_world(*eye_uvz)
    tgt = to_world(*tgt_uvz)
    c.rotation_euler = (tgt - c.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c
    sc.render.filepath = os.path.join(OUT_DIR, fn)
    bpy.ops.render.render(write_still=True)
    print("Rendered:", fn, flush=True)


def run_renders():
    os.makedirs(OUT_DIR, exist_ok=True)

    # 1. Exterior independent neutral-daylight views
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(840, 560, 14, interior=False, sun_elev=44.0, sun_rot=155.0)
    render_cam(sc, "ext_match_V1_north.png", (24.0, 42.0, 3.2), (2.5, 4.5, 6.4), lens=36.0)
    render_cam(sc, "ext_portico_closeup.png", (13.5, 24.5, 3.6), (10.3, 8.2, 6.8), lens=34.0)
    render_cam(sc, "ext_west_tower.png", (-16.0, 29.0, 3.4), (-11.0, 3.0, 5.8), lens=35.0)
    render_cam(sc, "ext_east_marsteller.png", (42.0, 2.0, 4.5), (16.0, 1.0, 6.2), lens=36.0)
    sc = setup_scene(840, 560, 14, interior=False, sun_elev=42.0, sun_rot=25.0)
    render_cam(sc, "ext_south_rear.png", (-5.0, -38.0, 8.0), (0.0, -7.0, 5.5), lens=32.0)
    sc = setup_scene(840, 560, 14, interior=False, sun_elev=55.0, sun_rot=35.0)
    render_cam(sc, "ext_roof_ortho.png", (-1.0, -2.5, 58.0), (-1.0, -2.5, 6.0), ortho=52.0)

    # 2. Interior independent 100%-native views covering all r01 findings
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(800, 540, 14, interior=True, sun_elev=36.0, sun_rot=155.0)
    int_shots = [
        ("int_f1_foyer_armstrong.png", (8.8, 5.8, 2.15), (13.8, 3.8, 1.90), 24.0),
        ("int_f1_grand_stair.png", (10.3, 1.8, 2.15), (10.3, -5.2, 2.55), 24.0),
        ("int_f1_great_room.png", (15.0, 5.5, 2.15), (19.2, -0.6, 1.80), 24.0),
        ("int_f1_commercial_kitchen.png", (-1.5, 1.6, 1.85), (-9.2, -0.5, 1.40), 24.0),
        ("int_f1_chapter_room.png", (-20.2, 0.25, 1.85), (-10.4, 0.30, 1.75), 24.0),
        ("int_f2_marble_bath.png", (3.58, -4.74, 5.48), (2.35, -3.10, 5.05), 20.0),
        ("int_f2_corridor_stair.png", (14.8, -0.55, 5.52), (8.2, -2.10, 5.15), 22.0),
        ("int_f2_student_suite.png", (15.8, 1.1, 5.45), (18.8, 5.4, 5.05), 21.0),
    ]
    for fn, eye, tgt, lens in int_shots:
        render_cam(sc, fn, eye, tgt, lens=lens)


if __name__ == "__main__":
    run_geometry_inspection()
    run_renders()
