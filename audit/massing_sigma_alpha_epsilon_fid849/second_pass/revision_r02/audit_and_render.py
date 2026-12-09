"""
Strict Zero-Defect Self-Audit & Cycles METAL GPU Render Harness
for Sigma Alpha Epsilon Fraternity — Indiana Beta Chapter (massing_sigma_alpha_epsilon_fid849).

Checks ALL THREE triangulated SAT coplanar overlap categories at BOTH 4mm and 6mm:
  1. diff_mat_sat_overlaps (4mm & 6mm)
  2. cross_obj_same_mat_sat_overlaps (4mm & 6mm)
  3. same_obj_same_mat_sat_overlaps (4mm & 6mm)
Plus:
  - Interior vertex protrusion check (strictly inside P_UV & Z in [0.0, 9.85])
  - 3x3 inward AND outward raycast blocked exterior glazing check on every exterior window pane
  - 0 cameras, 0 font objects, 0 font datablocks, 0 stray/unparented objects, 0 unpacked images, 0 external libs, 0 visible lights

Usage:
  blender --background --python audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r01/audit_and_render.py -- --audit-only
  blender --background --python audit/massing_sigma_alpha_epsilon_fid849/second_pass/revision_r01/audit_and_render.py -- --render-all
"""
from __future__ import annotations
import sys, os, math, json, hashlib, argparse
from collections import defaultdict
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_sigma_alpha_epsilon_fid849"
ASSET_PATH = os.environ.get("SAE_ASSET") or os.path.abspath(os.path.join("modular", "buildings", f"{ASSET_ID}.blend"))
REV_DIR = os.environ.get("SAE_REV") or os.path.abspath(os.path.join("audit", ASSET_ID, "second_pass", "revision_r02"))
EXT_DIR = os.path.join(REV_DIR, "renders_exterior")
INT_DIR = os.path.join(REV_DIR, "renders_interior")

WORLD_RING = [
    (984.009338, 51.890934),
    (992.928589, 49.239552),
    (999.143616, 66.971291),
    (1004.175171, 65.587143),
    (1010.974548, 89.270668),
    (1014.176453, 88.348282),
    (1016.363525, 94.754707),
    (1000.468445, 99.252113),
    (998.396423, 93.188911),
    (991.763672, 94.919724),
    (989.804932, 88.283875),
    (992.320740, 87.591805),
    (991.399231, 84.617233),
    (996.773682, 83.003418),
    (994.586060, 76.368088),
    (992.070496, 77.174591),
]
OX, OY = WORLD_RING[0]
_dxv = WORLD_RING[15][0] - OX
_dyv = WORLD_RING[15][1] - OY
THETA_V = math.atan2(_dyv, _dxv)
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
        a = clip[i]; b = clip[(i + 1) % len(clip)]
        inp = out; out = []
        if not inp: break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b): out.append(inter(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(inter(s, e, a, b))
            s = e
    return out

def _poly_area_2d(pts: list[tuple[float, float]]) -> float:
    if len(pts) < 3: return 0.0
    return abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))) * 0.5

def _ensure_ccw(pts: list[tuple[float, float]]) -> list[tuple[float, float]]:
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return list(reversed(pts)) if a < 0 else pts

def run_audit() -> dict:
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    digest = sha256_file(ASSET_PATH)
    scenes = [s.name for s in bpy.data.scenes]
    colls = [c.name for c in bpy.data.collections]
    coll = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")

    all_objs = list(bpy.data.objects)
    coll_objs = set(coll.all_objects) if coll else set()
    stray_objs = [o.name for o in all_objs if o not in coll_objs]
    unparented = [o.name for o in all_objs if o != root and o.parent != root]
    cameras = [o.name for o in all_objs if o.type == "CAMERA"]
    font_objs = [o.name for o in all_objs if o.type == "FONT"]
    fonts = [(f.name, f.filepath) for f in bpy.data.fonts]
    ext_libs = [l.filepath for l in bpy.data.libraries]
    packed_imgs = [im.name for im in bpy.data.images if im.packed_file is not None]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.source != "GENERATED"]

    lights = [o for o in all_objs if o.type == "LIGHT"]
    bad_lights = [lo.name for lo in lights if lo.data.type not in ("AREA", "POINT") or lo.visible_camera or lo.visible_glossy or lo.visible_transmission]

    meshes = [o for o in all_objs if o.type == "MESH"]
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    tot_v = 0; tot_f = 0
    for o in meshes:
        tot_v += len(o.data.vertices); tot_f += len(o.data.polygons)
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))

    # 1. Interior Protrusion Check (strictly inside P_UV and Z in [0.0, 9.85])
    int_protrusions = []
    for o in meshes:
        if not o.name.startswith("Int_"):
            continue
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            u, vc = world_to_uv(w.x, w.y)
            if not point_in_poly_2d(u, vc, P_UV) or w.z < 0.0 or w.z > 9.85:
                int_protrusions.append((o.name, round(u, 3), round(vc, 3), round(w.z, 3)))
                if len(int_protrusions) >= 25:
                    break

    # 2. True Triangulated Same-Facing Tangent-Plane SAT Coplanar Overlap Check at BOTH 4mm & 6mm
    #    Checks ALL THREE categories: diff_mat, cross_obj_same_mat, AND same_obj_same_mat!
    tris_rec = []
    for oi, o in enumerate(meshes):
        mw = o.matrix_world
        mats = [m.name if m else "NONE" for m in o.data.materials]
        o.data.calc_loop_triangles()
        verts_w = [mw @ v.co for v in o.data.vertices]
        for lt in o.data.loop_triangles:
            pts = [verts_w[vi] for vi in lt.vertices]
            e1, e2 = pts[1] - pts[0], pts[2] - pts[0]
            cr = e1.cross(e2)
            area = 0.5 * cr.length
            if area < 5e-4:
                continue
            n = cr.normalized()
            d = n.dot(pts[0])
            mn_f = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx_f = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            mname = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
            tris_rec.append((oi, o.name, mname, lt.polygon_index, n, d, pts, mn_f, mx_f))

    buckets = defaultdict(list)
    for idx, rec in enumerate(tris_rec):
        n, d = rec[4], rec[5]
        kn = (int(round(n.x * 20)), int(round(n.y * 20)), int(round(n.z * 20)))
        kd = int(math.floor(d / 0.012))
        buckets[(kn, kd)].append(idx)

    diff_4, diff_6 = [], []
    cross_same_4, cross_same_6 = [], []
    same_obj_4, same_obj_6 = [], []
    checked = set()
    for (kn, kd), idxs in buckets.items():
        cand = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    kn2 = (kn[0] + dx, kn[1] + dy, kn[2] + dz)
                    for dd in (-1, 0, 1):
                        cand.extend(buckets.get((kn2, kd + dd), ()))
        for i in idxs:
            oi1, on1, m1, pi1, n1, d1, pts1, mn1, mx1 = tris_rec[i]
            ref = Vector((0, 0, 1)) if abs(n1.z) < 0.9 else Vector((1, 0, 0))
            b1 = n1.cross(ref).normalized(); b2 = n1.cross(b1).normalized()
            p1_2d = None
            for j in cand:
                if j <= i: continue
                pair = (i, j)
                if pair in checked: continue
                oi2, on2, m2, pi2, n2, d2, pts2, mn2, mx2 = tris_rec[j]
                # Skip two triangles from the exact same source polygon
                if oi1 == oi2 and pi1 == pi2:
                    continue
                if n1.dot(n2) < 0.996: continue
                if (mx1.x + 0.007 < mn2.x or mx2.x + 0.007 < mn1.x or
                    mx1.y + 0.007 < mn2.y or mx2.y + 0.007 < mn1.y or
                    mx1.z + 0.007 < mn2.z or mx2.z + 0.007 < mn1.z):
                    continue
                dist = abs(n1.dot(pts2[0] - pts1[0]))
                if dist > 0.0062: continue
                checked.add(pair)
                if p1_2d is None:
                    p1_2d = _ensure_ccw([(p.dot(b1), p.dot(b2)) for p in pts1])
                p2_2d = _ensure_ccw([(p.dot(b1), p.dot(b2)) for p in pts2])
                area = _poly_area_2d(_clip_poly_2d(p1_2d, p2_2d))
                if area > 1e-4:
                    cw = (pts1[0] + pts1[1] + pts1[2]) / 3.0
                    uc, vc = world_to_uv(cw.x, cw.y)
                    info = {"obj1": on1, "mat1": m1, "obj2": on2, "mat2": m2,
                            "dist_mm": round(dist * 1000, 2), "area_m2": round(area, 4),
                            "uvz": [round(uc, 3), round(vc, 3), round(cw.z, 3)]}
                    if m1 != m2:
                        diff_6.append(info)
                        if dist <= 0.0042: diff_4.append(info)
                    elif oi1 != oi2:
                        cross_same_6.append(info)
                        if dist <= 0.0042: cross_same_4.append(info)
                    else:
                        same_obj_6.append(info)
                        if dist <= 0.0042: same_obj_4.append(info)

    # 3. 3x3 Inward AND Outward Raycast Blocked Exterior Glazing Check
    solid_bm = bmesh.new()
    for o in meshes:
        if o.name == "Ext_Glass": continue
        tmp = bmesh.new(); tmp.from_mesh(o.data); tmp.transform(o.matrix_world)
        vmap = [solid_bm.verts.new(v.co) for v in tmp.verts]
        for f in tmp.faces:
            try: solid_bm.faces.new([vmap[v.index] for v in f.verts])
            except ValueError: pass
        tmp.free()
    bvh = BVHTree.FromBMesh(solid_bm); solid_bm.free()

    glass_obj = bpy.data.objects.get("Ext_Glass")
    glazing_checked = 0; blocked_glazing = []
    if glass_obj:
        mw = glass_obj.matrix_world; nm = mw.to_3x3().inverted_safe().transposed()
        verts_w = [mw @ v.co for v in glass_obj.data.vertices]
        for poly in glass_obj.data.polygons:
            if poly.area < 0.08: continue
            n = (nm @ poly.normal).normalized()
            if abs(n.z) > 0.5: continue  # skip top/bottom thin edges of glass box
            c = mw @ poly.center
            # Check inward vs outward side by testing point_in_poly_2d
            p_probe = c + n * 0.25
            up, vp = world_to_uv(p_probe.x, p_probe.y)
            direction_tag = "inward" if point_in_poly_2d(up, vp, P_UV) else "outward"
            # Build 3x3 grid across the quad pane (inset 18% from edges so frame/mullions don't false-hit!)
            pts = [verts_w[vi] for vi in poly.vertices]
            if len(pts) != 4: continue
            glazing_checked += 1
            blocked_rays = 0
            for tu in (0.25, 0.50, 0.75):
                for tv in (0.25, 0.50, 0.75):
                    p_grid = ((pts[0].lerp(pts[1], tu)).lerp(pts[3].lerp(pts[2], tu), tv))
                    # Raycast along normal n (0.04m..0.38m)
                    hit_loc, _, _, hit_dist = bvh.ray_cast(p_grid + n * 0.04, n, 0.34)
                    if hit_loc is not None:
                        blocked_rays += 1
            # Flag pane if >= 4 of 9 rays are blocked (allows thin center vertical mullion right at 0.50!)
            if blocked_rays >= 4:
                uc, vc = world_to_uv(c.x, c.y)
                blocked_glazing.append({"dir": direction_tag, "blocked_rays": blocked_rays,
                                        "uvz": [round(uc, 3), round(vc, 3), round(c.z, 3)]})

    report = {
        "asset_id": ASSET_ID, "asset_path": ASSET_PATH, "asset_sha256": digest,
        "scenes": scenes, "collections": colls,
        "root_location": list(root.location) if root else None,
        "bounds_min": [round(mn.x, 4), round(mn.y, 4), round(mn.z, 4)],
        "bounds_max": [round(mx.x, 4), round(mx.y, 4), round(mx.z, 4)],
        "size_m": [round(mx.x - mn.x, 3), round(mx.y - mn.y, 3), round(mx.z - mn.z, 3)],
        "counts": {
            "objects": len(all_objs), "meshes": len(meshes), "lights": len(lights),
            "cameras": len(cameras), "font_objects": len(font_objs), "fonts": len(fonts),
            "stray_objects": len(stray_objs), "unparented_objects": len(unparented),
            "bad_lights": len(bad_lights), "verts": tot_v, "faces": tot_f,
            "materials": len(bpy.data.materials), "packed_images": len(packed_imgs),
            "unpacked_images": len(unpacked_imgs), "external_libs": len(ext_libs),
        },
        "audit": {
            "diff_mat_sat_overlaps_4mm": len(diff_4),
            "diff_mat_sat_overlaps_6mm": len(diff_6),
            "cross_obj_same_mat_sat_overlaps_4mm": len(cross_same_4),
            "cross_obj_same_mat_sat_overlaps_6mm": len(cross_same_6),
            "same_obj_same_mat_sat_overlaps_4mm": len(same_obj_4),
            "same_obj_same_mat_sat_overlaps_6mm": len(same_obj_6),
            "int_protrusions": len(int_protrusions),
            "glazing_checked": glazing_checked,
            "blocked_glazing": len(blocked_glazing),
        },
        "samples": {
            "diff_6": diff_6[:15],
            "cross_same_6": cross_same_6[:15],
            "same_obj_6": same_obj_6[:15],
            "int_protrusions": int_protrusions[:15],
            "blocked_glazing": blocked_glazing[:15],
        },
    }
    print(json.dumps(report, indent=2))
    return report

def setup_cycles_render(sc, samples=48, res_x=1280, res_y=800, is_interior=False):
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    use_gpu = False
    for d in prefs.devices:
        if d.type == "METAL": d.use = True; use_gpu = True
        else: d.use = False
    sc.cycles.device = "GPU" if use_gpu else "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    sc.cycles.max_bounces = 8 if is_interior else 6
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = res_x; sc.render.resolution_y = res_y; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "None"; sc.view_settings.exposure = 0.0

    w = bpy.data.worlds.new("AuditWorld"); w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.72, 0.80, 0.90, 1.0)
    bg.inputs[1].default_value = 0.22 if is_interior else 0.18
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    for o in list(bpy.data.objects):
        if o.name.startswith("AUD_"): bpy.data.objects.remove(o, do_unlink=True)
    sun_d = bpy.data.lights.new("AUD_Sun", "SUN")
    sun_d.energy = 3.2; sun_d.angle = math.radians(1.5); sun_d.color = (1.0, 0.97, 0.92)
    sun = bpy.data.objects.new("AUD_Sun", sun_d)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(44.0), 0.0, math.radians(-110.0))
    return sun

def add_ground_plane(sc):
    c = uv_to_world(6.0, 25.0, -0.015)
    bpy.ops.mesh.primitive_plane_add(size=180.0, location=c)
    g = bpy.context.active_object; g.name = "AUD_Ground"
    m = bpy.data.materials.new("AUD_Lawn"); m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.14, 0.21, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    g.data.materials.append(m)

def make_cam(sc, loc: Vector, target: Vector, lens=32.0, ortho_scale: float | None = None, ortho_rot_z: float | None = None):
    for o in list(bpy.data.objects):
        if o.name == "AUD_Cam": bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("AUD_Cam"); cd.clip_start = 0.05; cd.clip_end = 2000.0
    if ortho_scale is not None:
        cd.type = "ORTHO"; cd.ortho_scale = ortho_scale
    else:
        cd.type = "PERSP"; cd.lens = lens
    cam = bpy.data.objects.new("AUD_Cam", cd)
    sc.collection.objects.link(cam)
    cam.location = loc
    if ortho_rot_z is not None:
        cam.rotation_euler = (0.0, 0.0, ortho_rot_z)
    else:
        cam.rotation_euler = (target - loc).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    return cam

def render_exterior_suite(samples=48, only_views: set[str] | None = None):
    os.makedirs(EXT_DIR, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = bpy.context.scene
    sun = setup_cycles_render(sc, samples=samples, res_x=1280, res_y=800, is_interior=False)
    add_ground_plane(sc)

    ext_views = [
        # 4 Principal Elevations
        ("ext_01_west_front_elev",   uv_to_world(-56.0, 25.0, 7.6),  uv_to_world(4.0, 25.0, 6.2),   36.0, None, -110.0),
        ("ext_02_south_elev",        uv_to_world(5.0, -38.0, 7.2),   uv_to_world(5.0, 12.0, 6.0),   36.0, None, -35.0),
        ("ext_03_east_bluff_elev",   uv_to_world(64.0, 26.0, 7.8),   uv_to_world(12.0, 26.0, 6.4),  36.0, None, 65.0),
        ("ext_04_north_elev",        uv_to_world(8.0, 92.0, 7.4),    uv_to_world(8.0, 44.0, 6.0),   36.0, None, 145.0),
        # 4 Hero Obliques
        ("ext_05_hero_sw_front",     uv_to_world(-34.0, -14.0, 13.5), uv_to_world(5.0, 23.0, 5.8),  30.0, None, -105.0),
        ("ext_06_hero_nw_front",     uv_to_world(-34.0, 64.0, 13.5),  uv_to_world(4.0, 29.0, 5.8),  30.0, None, -130.0),
        ("ext_07_hero_se_bluff",     uv_to_world(44.0, -14.0, 13.5),  uv_to_world(9.0, 25.0, 6.0),  30.0, None, 40.0),
        ("ext_08_hero_ne_bluff",     uv_to_world(46.0, 68.0, 13.5),   uv_to_world(10.0, 30.0, 6.0), 30.0, None, 115.0),
        # Closeups + Top-Down Roof Ortho
        ("ext_09_west_portal_close", uv_to_world(-11.0, 28.5, 3.2),   uv_to_world(1.8, 30.0, 2.8),  34.0, None, -105.0),
        ("ext_10_east_arcade_close", uv_to_world(31.5, 29.5, 6.8),    uv_to_world(14.5, 31.5, 6.2), 34.0, None, 60.0),
        ("ext_11_roof_top_ortho",    uv_to_world(6.0, 25.5, 76.0),    uv_to_world(6.0, 25.5, 6.0),  None, 56.0, -110.0),
    ]
    paths = []
    for name, loc, tgt, lens, ortho, sun_z in ext_views:
        if only_views and name not in only_views:
            continue
        sun.rotation_euler = (math.radians(44.0), 0.0, math.radians(sun_z))
        make_cam(sc, loc, tgt, lens=lens or 32.0, ortho_scale=ortho, ortho_rot_z=(THETA_U - math.pi * 0.5 if ortho else None))
        fp = os.path.join(EXT_DIR, f"{name}.png")
        sc.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        paths.append(fp)
        print("RENDERED", fp)
    return paths

def _slice_scene_at_z(z_cut: float):
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name.startswith("AUD_"): continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0), clear_outer=True)
        bm.transform(o.matrix_world.inverted()); bm.to_mesh(o.data); bm.free(); o.data.update()

def render_interior_suite(samples=48, only_views: set[str] | None = None):
    os.makedirs(INT_DIR, exist_ok=True)
    paths = []

    # A. 3 Clean Floor Cutaways (1F, 2F, 3F) rotated along building long axis so full 50.7m fits cleanly!
    for tag, z_cut, z_tgt in (("int_plan_01_floor1", 3.10, 1.4), ("int_plan_02_floor2", 6.25, 4.8), ("int_plan_03_floor3", 9.15, 7.8)):
        if only_views and tag not in only_views:
            continue
        bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
        sc = bpy.context.scene
        setup_cycles_render(sc, samples=samples, res_x=1280, res_y=800, is_interior=True)
        _slice_scene_at_z(z_cut)
        make_cam(sc, uv_to_world(6.0, 25.5, 70.0), uv_to_world(6.0, 25.5, z_tgt), ortho_scale=54.0, ortho_rot_z=THETA_U - math.pi * 0.5)
        fp = os.path.join(INT_DIR, f"{tag}.png")
        sc.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        paths.append(fp)
        print("RENDERED", fp)

    # B. 8 Interior Perspective Views (on untouched fresh reopen!)
    int_views = [
        ("int_01_grand_foyer_stair",  uv_to_world(3.75, 27.10, 2.05),   uv_to_world(6.80, 31.60, 1.85),  21.0),
        ("int_02_great_hall_hearth",  uv_to_world(13.60, 26.80, 2.10),  uv_to_world(8.90, 31.60, 1.65),  21.0),
        ("int_03_formal_dining",      uv_to_world(9.60, 44.80, 2.15),   uv_to_world(15.20, 48.20, 1.45), 21.0),
        ("int_04_commercial_kitchen", uv_to_world(2.40, 45.00, 2.15),   uv_to_world(6.20, 48.80, 1.55),  20.0),
        ("int_05_chapter_library",    uv_to_world(-4.40, 42.30, 2.10),  uv_to_world(2.40, 39.20, 1.50),  20.0),
        ("int_06_brother_bedroom_2f", uv_to_world(8.85, 23.60, 5.45),   uv_to_world(13.30, 20.60, 4.75), 21.0),
        ("int_07_communal_bath_2f",   uv_to_world(9.20, 47.45, 5.42),   uv_to_world(12.60, 46.85, 4.78), 18.0),
        ("int_08_upper_corridor_3f",  uv_to_world(7.15, 22.80, 8.45),   uv_to_world(7.15, 34.50, 8.05),  21.0),
        ("int_09_nw_west_bedroom_2f",  uv_to_world(-4.80, 37.40, 5.50), uv_to_world(-2.00, 42.60, 4.70), 18.0),
        ("int_10_nw_east_bedroom_2f",  uv_to_world(1.90, 37.40, 5.50),  uv_to_world(-0.40, 42.50, 4.70), 18.0),
        ("int_11_nw_study_2f",         uv_to_world(2.80, 34.10, 5.50),  uv_to_world(-1.50, 36.40, 4.90), 16.0),
        ("int_12_w5_bedroom_2f",       uv_to_world(3.60, 21.70, 5.50),  uv_to_world(0.70, 25.60, 4.60),  18.0),
        ("int_13_south_bedroom_3f",    uv_to_world(3.70, 5.60, 8.70),   uv_to_world(0.70, 10.20, 7.90),  18.0),
        ("int_14_laundry_2f",          uv_to_world(5.60, 49.20, 5.50),  uv_to_world(2.20, 45.40, 4.60),  18.0),
        ("int_15_restroom_1f",         uv_to_world(3.20, 22.95, 2.00), uv_to_world(0.70, 19.90, 1.00),  16.0),
        ("int_16_chapter_room_1f",     uv_to_world(1.40, 12.10, 2.05),  uv_to_world(5.40, 17.80, 1.45),  20.0),
        ("int_17_lounge_3f",           uv_to_world(8.85, 30.00, 8.60),  uv_to_world(12.20, 32.40, 7.80), 19.0),
        ("int_18_main_stair_landing_2f", uv_to_world(6.85, 27.60, 5.45), uv_to_world(4.40, 32.40, 5.10), 20.0),
    ]
    todo = [v for v in int_views if not only_views or v[0] in only_views]
    if todo:
        bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
        sc = bpy.context.scene
        setup_cycles_render(sc, samples=samples, res_x=1280, res_y=800, is_interior=True)
        add_ground_plane(sc)
        for name, loc, tgt, lens in todo:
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
    ap.add_argument("--views", type=str, default="")
    args = ap.parse_args(argv)
    only = set(v.strip() for v in args.views.split(",") if v.strip()) or None

    rep = run_audit()
    os.makedirs(REV_DIR, exist_ok=True)
    with open(os.path.join(REV_DIR, "audit_report.json"), "w") as f:
        json.dump(rep, f, indent=2)

    if args.audit_only:
        return
    if args.render_ext or args.render_all:
        render_exterior_suite(args.samples, only_views=only)
    if args.render_int or args.render_all:
        render_interior_suite(args.samples, only_views=only)

if __name__ == "__main__":
    main()
