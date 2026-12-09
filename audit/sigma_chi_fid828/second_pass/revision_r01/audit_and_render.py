"""
Strict Zero-Defect Self-Audit & Cycles METAL GPU Render Harness for Sigma Chi (massing_sigma_chi_fid828).
Usage:
  blender --background --python audit/massing_sigma_chi_fid828/second_pass/revision_r01/audit_and_render.py -- --audit-only
  blender --background --python audit/massing_sigma_chi_fid828/second_pass/revision_r01/audit_and_render.py -- --render-all
"""
from __future__ import annotations
import sys, os, math, json, hashlib, argparse
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_sigma_chi_fid828"
ASSET_PATH = os.path.abspath(os.path.join("modular", "buildings", f"{ASSET_ID}.blend"))
REV_DIR = os.path.abspath(os.path.join("audit", ASSET_ID, "second_pass", "revision_r01"))
EXT_DIR = os.path.join(REV_DIR, "renders_exterior")
INT_DIR = os.path.join(REV_DIR, "renders_interior")

WORLD_RING = [
    (874.5032, -251.4737),
    (861.3872, -278.1862),
    (874.4370, -283.9963),
    (883.9357, -264.1866),
    (896.2358, -269.4694),
    (899.8546, -261.8155),
]
OX, OY = WORLD_RING[1]
THETA_V = math.atan2(WORLD_RING[0][1] - OY, WORLD_RING[0][0] - OX)
THETA_U = THETA_V - math.pi * 0.5
CU, SU = math.cos(THETA_U), math.sin(THETA_U)

def uv_to_world(u: float, v: float, z: float = 0.0) -> Vector:
    return Vector((OX + u * CU - v * SU, OY + u * SU + v * CU, z))

def world_to_uv(x: float, y: float) -> tuple[float, float]:
    rx, ry = x - OX, y - OY
    return (rx * CU + ry * SU, -rx * SU + ry * CU)

P_UV = [world_to_uv(x, y) for x, y in WORLD_RING]

def point_in_poly_2d(u: float, v: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if ((y1 > v) != (y2 > v)) and (u < (x2 - x1) * (v - y1) / (y2 - y1 + 1e-12) + x1):
            inside = not inside
    return inside

def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

# ------------------------------------------------------------------------------
# 2D SAT Convex Polygon Overlap Area (exact clipping for coplanar faces!)
# ------------------------------------------------------------------------------
def _clip_poly_2d(subject: list[tuple[float, float]], clip: list[tuple[float, float]]) -> list[tuple[float, float]]:
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
    def inter(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / den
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
                    out.append(inter(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(inter(s, e, a, b))
            s = e
    return out

def _poly_area_2d(pts: list[tuple[float, float]]) -> float:
    if len(pts) < 3:
        return 0.0
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return abs(a) * 0.5

def _ensure_ccw(pts: list[tuple[float, float]]) -> list[tuple[float, float]]:
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return list(reversed(pts)) if a < 0 else pts

def run_audit() -> dict:
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    digest = sha256_file(ASSET_PATH)
    sc = bpy.context.scene
    scenes = [s.name for s in bpy.data.scenes]
    colls = [c.name for c in bpy.data.collections]
    coll = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")

    all_objs = list(bpy.data.objects)
    coll_objs = set(coll.all_objects) if coll else set()
    stray_objs = [o.name for o in all_objs if o not in coll_objs]
    cameras = [o.name for o in all_objs if o.type == "CAMERA"]
    font_objs = [o.name for o in all_objs if o.type == "FONT"]
    fonts = [(f.name, f.filepath) for f in bpy.data.fonts]
    ext_libs = [l.filepath for l in bpy.data.libraries]
    packed_imgs = [im.name for im in bpy.data.images if im.packed_file is not None]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.source != "GENERATED"]

    lights = [o for o in all_objs if o.type == "LIGHT"]
    bad_lights = []
    for lo in lights:
        if lo.data.type != "AREA" or lo.visible_camera or lo.visible_glossy or lo.visible_transmission:
            bad_lights.append(lo.name)

    meshes = [o for o in all_objs if o.type == "MESH"]
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    tot_v = 0; tot_f = 0
    for o in meshes:
        tot_v += len(o.data.vertices)
        tot_f += len(o.data.polygons)
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))

    # 1. Check Int_* protrusions outside outer GIS polygon P_UV or above roof envelope!
    int_protrusions = []
    for o in meshes:
        if not o.name.startswith("Int_"):
            continue
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            u, v_c = world_to_uv(w.x, w.y)
            if not point_in_poly_2d(u, v_c, P_UV) or w.z < -0.005 or w.z > 14.35:
                int_protrusions.append((o.name, round(u, 3), round(v_c, 3), round(w.z, 3)))
                if len(int_protrusions) >= 20:
                    break

    # 2. SAT Coplanar Overlap Check (4mm & 6mm) — Diff-Material AND Cross-Object Same-Material!
    # Collect all non-degenerate faces grouped into spatial plane buckets by quantized normal + plane offset!
    faces_rec = []
    for oi, o in enumerate(meshes):
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "NONE" for m in o.data.materials]
        verts_w = [mw @ v.co for v in o.data.vertices]
        for poly in o.data.polygons:
            if poly.area < 5e-4:
                continue
            pts = [verts_w[vi] for vi in poly.vertices]
            n = (nm @ poly.normal).normalized()
            d = n.dot(pts[0])
            mn_f = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx_f = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            mname = mats[poly.material_index] if poly.material_index < len(mats) else "NONE"
            faces_rec.append((oi, o.name, mname, n, d, pts, mn_f, mx_f))

    # Spatial bucket by quantized normal (resolution 0.05) and d (bin 0.012m -> check adjacent bins)
    from collections import defaultdict
    buckets = defaultdict(list)
    for idx, rec in enumerate(faces_rec):
        n, d = rec[3], rec[4]
        kn = (int(round(n.x * 20)), int(round(n.y * 20)), int(round(n.z * 20)))
        kd = int(math.floor(d / 0.012))
        buckets[(kn, kd)].append(idx)

    diff_4 = []; diff_6 = []
    cross_same_4 = []; cross_same_6 = []
    checked_pairs = set()

    for (kn, kd), idxs in buckets.items():
        # Gather candidates from neighboring normal & d bins
        cand = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    kn2 = (kn[0] + dx, kn[1] + dy, kn[2] + dz)
                    for dd in (-1, 0, 1):
                        cand.extend(buckets.get((kn2, kd + dd), ()))
        for i in idxs:
            oi1, on1, m1, n1, d1, pts1, mn1, mx1 = faces_rec[i]
            # Build 2D basis on n1
            ref = Vector((0, 0, 1)) if abs(n1.z) < 0.9 else Vector((1, 0, 0))
            b1 = n1.cross(ref).normalized()
            b2 = n1.cross(b1).normalized()
            p1_2d = None
            for j in cand:
                if j <= i:
                    continue
                pair = (i, j)
                if pair in checked_pairs:
                    continue
                oi2, on2, m2, n2, d2, pts2, mn2, mx2 = faces_rec[j]
                same_mat = (m1 == m2)
                if same_mat and oi1 == oi2:
                    continue  # Intra-object same-material faces are skipped per spec (check diff-mat + cross-obj same-mat)
                if n1.dot(n2) < 0.996:
                    continue
                # Quick AABB reject (with 7mm pad)
                if (mx1.x + 0.007 < mn2.x or mx2.x + 0.007 < mn1.x or
                    mx1.y + 0.007 < mn2.y or mx2.y + 0.007 < mn1.y or
                    mx1.z + 0.007 < mn2.z or mx2.z + 0.007 < mn1.z):
                    continue
                # Distance between planes
                dist = abs(n1.dot(pts2[0] - pts1[0]))
                if dist > 0.0062:
                    continue
                checked_pairs.add(pair)
                if p1_2d is None:
                    p1_2d = _ensure_ccw([(p.dot(b1), p.dot(b2)) for p in pts1])
                p2_2d = _ensure_ccw([(p.dot(b1), p.dot(b2)) for p in pts2])
                inter = _clip_poly_2d(p1_2d, p2_2d)
                area = _poly_area_2d(inter)
                if area > 1e-4:
                    c_w = sum(pts1, Vector()) / len(pts1)
                    u_c, v_c = world_to_uv(c_w.x, c_w.y)
                    info = {
                        "obj1": on1, "mat1": m1, "obj2": on2, "mat2": m2,
                        "dist_mm": round(dist * 1000, 2), "area_m2": round(area, 4),
                        "uvz": [round(u_c, 3), round(v_c, 3), round(c_w.z, 3)],
                    }
                    if not same_mat:
                        diff_6.append(info)
                        if dist <= 0.0042:
                            diff_4.append(info)
                    else:
                        cross_same_6.append(info)
                        if dist <= 0.0042:
                            cross_same_4.append(info)

    # 3. Blocked Exterior Glazing Check (raycast inward from EVERY exterior glazing panel!)
    # Build BVH of all non-glass solid objects (Ext_Shell, Ext_Roof, Int_Structure, Int_Furnishings)
    solid_bm = bmesh.new()
    for o in meshes:
        if o.name == "Ext_Glass":
            continue
        tmp = bmesh.new()
        tmp.from_mesh(o.data)
        tmp.transform(o.matrix_world)
        vmap = [solid_bm.verts.new(v.co) for v in tmp.verts]
        for f in tmp.faces:
            try:
                solid_bm.faces.new([vmap[v.index] for v in f.verts])
            except ValueError:
                pass
        tmp.free()
    bvh = BVHTree.FromBMesh(solid_bm)
    solid_bm.free()

    glass_obj = bpy.data.objects.get("Ext_Glass")
    glazing_checked = 0
    blocked_glazing = []
    if glass_obj:
        mw = glass_obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        for poly in glass_obj.data.polygons:
            if poly.area < 0.08:
                continue  # skip thin glass rim edges
            c = mw @ poly.center
            n = (nm @ poly.normal).normalized()
            # Test if normal points INWARD (toward building interior)
            p_probe = c + n * 0.25
            u_p, v_p = world_to_uv(p_probe.x, p_probe.y)
            if not point_in_poly_2d(u_p, v_p, P_UV):
                continue  # outward-facing glass face; we check inward-facing face once per pane!
            glazing_checked += 1
            hit_loc, hit_n, hit_idx, hit_dist = bvh.ray_cast(c + n * 0.02, n, 0.35)
            if hit_loc is not None:
                u_c, v_c = world_to_uv(c.x, c.y)
                blocked_glazing.append({
                    "uvz": [round(u_c, 3), round(v_c, 3), round(c.z, 3)],
                    "hit_dist_m": round(hit_dist, 3),
                })

    report = {
        "asset_id": ASSET_ID,
        "asset_path": ASSET_PATH,
        "asset_sha256": digest,
        "scenes": scenes,
        "collections": colls,
        "root_location": list(root.location) if root else None,
        "bounds_min": [round(mn.x, 4), round(mn.y, 4), round(mn.z, 4)],
        "bounds_max": [round(mx.x, 4), round(mx.y, 4), round(mx.z, 4)],
        "size_m": [round(mx.x - mn.x, 3), round(mx.y - mn.y, 3), round(mx.z - mn.z, 3)],
        "counts": {
            "objects": len(all_objs),
            "meshes": len(meshes),
            "lights": len(lights),
            "cameras": len(cameras),
            "font_objects": len(font_objs),
            "fonts": len(fonts),
            "stray_objects": len(stray_objs),
            "bad_lights": len(bad_lights),
            "verts": tot_v,
            "faces": tot_f,
            "materials": len(bpy.data.materials),
            "packed_images": len(packed_imgs),
            "unpacked_images": len(unpacked_imgs),
            "external_libs": len(ext_libs),
        },
        "audit": {
            "diff_mat_sat_overlaps_4mm": len(diff_4),
            "diff_mat_sat_overlaps_6mm": len(diff_6),
            "cross_obj_same_mat_sat_overlaps_4mm": len(cross_same_4),
            "cross_obj_same_mat_sat_overlaps_6mm": len(cross_same_6),
            "int_protrusions": len(int_protrusions),
            "glazing_checked": glazing_checked,
            "blocked_glazing": len(blocked_glazing),
        },
        "samples": {
            "diff_6": diff_6[:15],
            "cross_same_6": cross_same_6[:15],
            "int_protrusions": int_protrusions[:15],
            "blocked_glazing": blocked_glazing[:15],
        },
    }
    print(json.dumps(report, indent=2))
    return report

# ------------------------------------------------------------------------------
# CYCLES METAL GPU NEUTRAL-DAYLIGHT EXTERIOR & INTERIOR RENDER SUITE (1280x800, 48 spp)
# ------------------------------------------------------------------------------
def setup_cycles_render(sc, samples=48, res_x=1280, res_y=800, is_interior=False):
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    use_gpu = False
    for d in prefs.devices:
        if d.type == "METAL":
            d.use = True
            use_gpu = True
        else:
            d.use = False
    sc.cycles.device = "GPU" if use_gpu else "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 8 if is_interior else 6
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0

    # Neutral daylight world
    w = bpy.data.worlds.new("AuditWorld")
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.72, 0.80, 0.90, 1.0)
    bg.inputs[1].default_value = 0.22 if is_interior else 0.16
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    # Neutral daylight sun (high 48 deg elevation from WSW to light Littleton St frontage & courtyard!)
    for o in list(bpy.data.objects):
        if o.name.startswith("AUD_"):
            bpy.data.objects.remove(o, do_unlink=True)
    sun_d = bpy.data.lights.new("AUD_Sun", "SUN")
    sun_d.energy = 3.2
    sun_d.angle = math.radians(1.5)
    sun_d.color = (1.0, 0.97, 0.92)
    sun = bpy.data.objects.new("AUD_Sun", sun_d)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(42.0), 0.0, math.radians(-118.0))
    return sun

def add_ground_plane(sc):
    cx, cy = 880.5, -267.2
    bpy.ops.mesh.primitive_plane_add(size=180.0, location=(cx, cy, -0.015))
    g = bpy.context.active_object
    g.name = "AUD_Ground"
    m = bpy.data.materials.new("AUD_Lawn")
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.14, 0.20, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    g.data.materials.append(m)

def make_cam(sc, loc: Vector, target: Vector, lens=32.0, ortho_scale: float | None = None):
    for o in list(bpy.data.objects):
        if o.name == "AUD_Cam":
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("AUD_Cam")
    cd.clip_start = 0.05
    cd.clip_end = 2000.0
    if ortho_scale is not None:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_scale
    else:
        cd.type = "PERSP"
        cd.lens = lens
    cam = bpy.data.objects.new("AUD_Cam", cd)
    sc.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    return cam

def render_exterior_suite(samples=48):
    os.makedirs(EXT_DIR, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = bpy.context.scene
    sun = setup_cycles_render(sc, samples=samples, res_x=1280, res_y=800, is_interior=False)
    add_ground_plane(sc)

    # Center of building in local (u, v): u=12.0, v=16.0, z=6.0
    c_bldg = uv_to_world(11.5, 16.5, 6.2)
    ext_views = [
        # 4 Principal Elevations (aligned with building faces: Front WNW, South SSW, East Courtyard ESE, North NNE)
        ("ext_01_front_west_elev",  uv_to_world(-40.0, 15.0, 7.2),  uv_to_world(4.0, 15.0, 6.2),   40.0, None, -115.0),
        ("ext_02_south_elev",       uv_to_world(12.0, -34.0, 7.2),  uv_to_world(12.0, 10.0, 6.2),  40.0, None, -40.0),
        ("ext_03_east_rear_elev",   uv_to_world(58.0, 16.0, 7.8),   uv_to_world(16.0, 16.0, 6.2),  40.0, None, 55.0),
        ("ext_04_north_elev",       uv_to_world(13.5, 66.0, 7.2),   uv_to_world(13.5, 22.0, 6.2),  40.0, None, 135.0),
        # 4 Hero Obliques
        ("ext_05_hero_sw_front",    uv_to_world(-24.0, -16.0, 11.0), uv_to_world(9.0, 15.0, 5.8),  32.0, None, -108.0),
        ("ext_06_hero_nw_front",    uv_to_world(-25.0, 48.0, 11.5), uv_to_world(10.0, 17.5, 5.8),  32.0, None, -125.0),
        ("ext_07_hero_se_courtyard", uv_to_world(42.0, -14.0, 12.5), uv_to_world(15.0, 17.5, 5.5), 32.0, None, 38.0),
        ("ext_08_hero_ne_rear",     uv_to_world(48.0, 52.0, 13.0),  uv_to_world(16.0, 22.0, 5.8),  32.0, None, 115.0),
        # Closeups: Main Entrance Portal & Greek Signage + Roof/Dormer/Cross-Gable Closeup + Top-Down Roof Ortho
        ("ext_09_portal_closeup",   uv_to_world(-11.5, 11.5, 3.2),  uv_to_world(-0.8, 14.88, 2.8), 38.0, None, -110.0),
        ("ext_10_roof_dormer_close", uv_to_world(-18.0, 24.0, 15.8), uv_to_world(4.0, 14.88, 10.6), 36.0, None, -115.0),
        ("ext_11_roof_top_ortho",   uv_to_world(13.5, 16.0, 62.0),  uv_to_world(13.5, 16.0, 6.0),  None, 46.0, -110.0),
    ]
    paths = []
    for name, loc, tgt, lens, ortho, sun_z in ext_views:
        sun.rotation_euler = (math.radians(44.0), 0.0, math.radians(sun_z))
        make_cam(sc, loc, tgt, lens=lens or 32.0, ortho_scale=ortho)
        fp = os.path.join(EXT_DIR, f"{name}.png")
        sc.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        paths.append(fp)
        print("RENDERED", fp)
    return paths

def _slice_scene_at_z(z_cut: float):
    """Non-destructively bisect all building meshes above z_cut (in-memory only, never saved!) for clean floorplan cutaways."""
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name.startswith("AUD_"):
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0), clear_outer=True)
        bm.transform(o.matrix_world.inverted())
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()

def render_interior_suite(samples=48):
    os.makedirs(INT_DIR, exist_ok=True)
    paths = []

    # A. 3 Clean Floor Cutaways (1F @ Z=3.45, 2F @ Z=6.75, 3F @ Z=9.35)
    for tag, z_cut, z_tgt in (("int_plan_01_floor1", 3.45, 1.4), ("int_plan_02_floor2", 6.75, 4.9), ("int_plan_03_floor3", 9.35, 8.0)):
        bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
        sc = bpy.context.scene
        setup_cycles_render(sc, samples=samples, res_x=1280, res_y=800, is_interior=True)
        _slice_scene_at_z(z_cut)
        make_cam(sc, uv_to_world(13.5, 16.0, 52.0), uv_to_world(13.5, 16.0, z_tgt), ortho_scale=44.0)
        fp = os.path.join(INT_DIR, f"{tag}.png")
        sc.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        paths.append(fp)
        print("RENDERED", fp)

    # B. 8 Interior Perspective Views (on untouched fresh reopen of saved .blend!)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = bpy.context.scene
    setup_cycles_render(sc, samples=samples, res_x=1280, res_y=800, is_interior=True)
    add_ground_plane(sc)

    int_views = [
        # 1. Grand Foyer & Main Oak Staircase
        ("int_01_grand_foyer_stair",  uv_to_world(1.50, 12.60, 2.15), uv_to_world(10.50, 16.60, 2.05), 22.0),
        # 2. Great Hall Fireplace & Chapter Trophies
        ("int_02_great_room_hearth",  uv_to_world(6.80, 2.10, 2.10),  uv_to_world(7.10, 11.30, 1.95),  22.0),
        # 3. Formal Chapter Dining Hall
        ("int_03_formal_dining",      uv_to_world(14.10, 23.40, 2.25), uv_to_world(18.60, 28.40, 1.55), 22.0),
        # 4. Commercial Chapter Kitchen (showing solid-wall range/hood, island, coolers, sink!)
        ("int_04_commercial_kitchen", uv_to_world(21.40, 24.40, 2.20), uv_to_world(25.80, 28.20, 1.60), 21.0),
        # 5. Chapter Library & Study Room
        ("int_05_chapter_library",    uv_to_world(1.40, 19.30, 2.15), uv_to_world(8.20, 25.40, 1.65),  22.0),
        # 6. Typical Brother's Study Bedroom (2F Suite 205)
        ("int_06_brother_bedroom",    uv_to_world(21.40, 27.30, 5.60), uv_to_world(25.40, 25.00, 4.95), 21.0),
        # 7. Upper Residential Corridor & Guarded Stair Gallery (2F)
        ("int_07_upper_corridor",     uv_to_world(7.22, 24.30, 5.65), uv_to_world(7.22, 13.80, 5.20),  22.0),
        # 8. Communal Tiled Bathroom & Showers (2F — shows vanity, recessed sinks, stalls & showers!)
        ("int_08_communal_bathroom",  uv_to_world(15.60, 23.60, 5.65), uv_to_world(18.80, 25.55, 5.10), 19.0),
    ]
    for name, loc, tgt, lens in int_views:
        make_cam(sc, loc, tgt, lens=lens)
        fp = os.path.join(INT_DIR, f"{name}.png")
        sc.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        paths.append(fp)
        print("RENDERED", fp)
    return paths

def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--render-ext", action="store_true")
    ap.add_argument("--render-int", action="store_true")
    ap.add_argument("--render-all", action="store_true")
    ap.add_argument("--samples", type=int, default=48)
    args = ap.parse_args(argv)

    rep = run_audit()
    os.makedirs(REV_DIR, exist_ok=True)
    with open(os.path.join(REV_DIR, "audit_report.json"), "w") as f:
        json.dump(rep, f, indent=2)

    if args.audit_only:
        return
    if args.render_ext or args.render_all:
        render_exterior_suite(args.samples)
    if args.render_int or args.render_all:
        render_interior_suite(args.samples)

if __name__ == "__main__":
    main()
