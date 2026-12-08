"""
Second-Pass Technical Gate Audit & Neutral-Daylight Cycles Render Suite
Rank 168: Willie M. Reed Animal Disease Diagnostic Laboratory (animal_disease_diagnostic_laboratory, revision_r01).
"""
import bpy
import bmesh
import hashlib
import json
import math
import os
import sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
ASSET_ABS = os.path.join(ROOT_DIR, "modular", "buildings", "animal_disease_diagnostic_laboratory.blend")
BASELINE_ABS = os.path.join(ROOT_DIR, "audit", "animal_disease_diagnostic_laboratory", "second_pass", "baseline", "baseline.blend")
REV_DIR = os.path.join(ROOT_DIR, "audit", "animal_disease_diagnostic_laboratory", "second_pass", "revision_r01")
EXT_DIR = os.path.join(REV_DIR, "renders_exterior")
INT_DIR = os.path.join(REV_DIR, "renders_interior")
os.makedirs(EXT_DIR, exist_ok=True)
os.makedirs(INT_DIR, exist_ok=True)

SCENE_NAME = "Scene"
COL_NAME = "Asset_animal_disease_diagnostic_laboratory"
ROOT_NAME = "AssetRoot_animal_disease_diagnostic_laboratory"

THETA = math.radians(-1.4589)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

def uv_to_local(u, v, z):
    return Vector((u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z))

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def poly_clip_2d(subject, clip_poly):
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
    for i in range(len(clip_poly)):
        a, b = clip_poly[i], clip_poly[(i + 1) % len(clip_poly)]
        inp = out; out = []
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

def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]; x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return abs(a) * 0.5

def run_audit():
    baseline_bounds = None
    if os.path.exists(BASELINE_ABS):
        bpy.ops.wm.open_mainfile(filepath=BASELINE_ABS)
        bcol = bpy.data.collections.get(COL_NAME)
        mn_b = Vector((1e9, 1e9, 1e9)); mx_b = Vector((-1e9, -1e9, -1e9))
        for ob in (bcol.objects if bcol else bpy.context.scene.objects):
            if ob.type == "MESH":
                mw = ob.matrix_world
                for v in ob.data.vertices:
                    wp = mw @ v.co
                    mn_b.x, mn_b.y, mn_b.z = min(mn_b.x, wp.x), min(mn_b.y, wp.y), min(mn_b.z, wp.z)
                    mx_b.x, mx_b.y, mx_b.z = max(mx_b.x, wp.x), max(mx_b.y, wp.y), max(mx_b.z, wp.z)
        baseline_bounds = {"x": [round(mn_b.x, 4), round(mx_b.x, 4)],
                           "y": [round(mn_b.y, 4), round(mx_b.y, 4)],
                           "z": [round(mn_b.z, 4), round(mx_b.z, 4)]}

    bpy.ops.wm.open_mainfile(filepath=ASSET_ABS)
    sc = bpy.context.scene
    all_cols = [c.name for c in bpy.data.collections]
    col = bpy.data.collections.get(COL_NAME)
    if col is None:
        raise RuntimeError(f"Missing collection {COL_NAME}")

    col_objs = list(col.objects)
    col_names = {o.name for o in col_objs}
    stray = [o.name for o in sc.objects if o.name not in col_names]
    meshes = [o for o in col_objs if o.type == "MESH"]
    lights = [o for o in col_objs if o.type == "LIGHT"]
    cameras = [o for o in sc.objects if o.type == "CAMERA"]
    fonts_objs = [o.name for o in sc.objects if o.type == "FONT"]
    empties = [o for o in col_objs if o.type == "EMPTY"]

    root = bpy.data.objects.get(ROOT_NAME)
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
    unpacked_images = [{"name": img.name, "filepath": img.filepath}
                       for img in bpy.data.images
                       if img.name not in ("Render Result", "Viewer Node") and img.packed_file is None and img.filepath]
    external_fonts = [ft.name for ft in bpy.data.fonts if ft.filepath and ft.filepath != "<builtin>"]
    external_libs = [lb.filepath for lb in bpy.data.libraries]

    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    total_verts = total_faces = 0
    tris_data = []; opaque_verts = []; opaque_polys = []; opaque_meta = []; glazing_polys = []

    for ob in meshes:
        me = ob.data; mw = ob.matrix_world
        total_verts += len(me.vertices); total_faces += len(me.polygons)
        for v in me.vertices:
            wp = mw @ v.co
            mn.x, mn.y, mn.z = min(mn.x, wp.x), min(mn.y, wp.y), min(mn.z, wp.z)
            mx.x, mx.y, mx.z = max(mx.x, wp.x), max(mx.y, wp.y), max(mx.z, wp.z)
        mats = [m.name if m else "<None>" for m in me.materials]

        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.faces.ensure_lookup_table()
        for f in bm.faces:
            area = f.calc_area()
            if area < 1e-4:
                continue
            mat_name = mats[f.material_index] if f.material_index < len(mats) else "<None>"
            n = f.normal
            if n.length < 1e-6:
                continue
            n = n.normalized()
            pts3 = [v.co.copy() for v in f.verts]
            c = (pts3[0] + pts3[1] + pts3[2]) / 3.0
            is_glass = ("glass" in mat_name.lower() or "glaz" in mat_name.lower())
            if is_glass:
                if abs(n.z) < 0.35 and area > 0.05:
                    glazing_polys.append((ob.name, mat_name, c, n, area))
            else:
                base_i = len(opaque_verts)
                opaque_verts.extend(pts3)
                opaque_polys.append((base_i, base_i + 1, base_i + 2))
                opaque_meta.append((ob.name, mat_name))
            nkey = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            d = n.dot(c)
            tris_data.append((nkey, d, n, mat_name, ob.name, pts3, c))
        bm.free()

    buckets = {}
    for td in tris_data:
        buckets.setdefault(td[0], []).append(td)

    overlaps_4mm = []; overlaps_6mm = []; same_mat_cross_4mm = []
    for nkey, items in buckets.items():
        if len(items) < 2:
            continue
        items.sort(key=lambda x: x[1])
        n_ref = items[0][2]
        ref = Vector((0, 0, 1)) if abs(n_ref.z) < 0.9 else Vector((1, 0, 0))
        t1 = n_ref.cross(ref).normalized(); t2 = n_ref.cross(t1).normalized()
        proj = []
        for it in items:
            p2 = [(p.dot(t1), p.dot(t2)) for p in it[5]]
            if (p2[1][0] - p2[0][0]) * (p2[2][1] - p2[0][1]) - (p2[1][1] - p2[0][1]) * (p2[2][0] - p2[0][0]) < 0:
                p2 = [p2[0], p2[2], p2[1]]
            xs = [q[0] for q in p2]; ys = [q[1] for q in p2]
            proj.append((p2, (min(xs), max(xs), min(ys), max(ys))))
        m = len(items)
        for i in range(m):
            _, di, ni, mi, obi, _, ci = items[i]
            p2i, bi = proj[i]
            for j in range(i + 1, m):
                _, dj, nj, mj, obj, _, cj = items[j]
                if abs(dj - di) > 0.020:
                    break
                if mi == mj and obi == obj:
                    continue
                if ni.dot(nj) < 0.995:
                    continue
                dist = abs(ni.dot(cj - ci))
                if dist > 0.006:
                    continue
                p2j, bj = proj[j]
                if bi[1] <= bj[0] + 1e-5 or bj[1] <= bi[0] + 1e-5 or bi[3] <= bj[2] + 1e-5 or bj[3] <= bi[2] + 1e-5:
                    continue
                if abs(ni.z) > 0.98 and ci.z <= 0.02 and cj.z <= 0.02:
                    continue
                clipped = poly_clip_2d(p2i, p2j)
                if len(clipped) < 3:
                    continue
                oa = poly_area_2d(clipped)
                if oa < 0.004:
                    continue
                rec = {"obj_a": obi, "mat_a": mi, "obj_b": obj, "mat_b": mj,
                       "dist_mm": round(dist * 1000.0, 2), "area_m2": round(oa, 4),
                       "pos_xyz": [round((ci.x + cj.x) * 0.5, 3), round((ci.y + cj.y) * 0.5, 3), round((ci.z + cj.z) * 0.5, 3)]}
                if mi == mj:
                    if dist <= 0.004:
                        same_mat_cross_4mm.append(rec)
                else:
                    overlaps_6mm.append(rec)
                    if dist <= 0.004:
                        overlaps_4mm.append(rec)

    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    ext_glazing_count = 0; blocked_glazing = []
    for obn, matn, c, n, area in glazing_polys:
        h_pos = bvh.ray_cast(c + n * 0.02, n, 20.0)
        h_neg = bvh.ray_cast(c - n * 0.02, -n, 20.0)
        in_hit = None
        if h_pos[0] is None and h_neg[0] is not None:
            in_hit = h_neg
        elif h_neg[0] is None and h_pos[0] is not None:
            in_hit = h_pos
        elif h_pos[0] is None and h_neg[0] is None:
            ext_glazing_count += 1; continue
        else:
            continue
        ext_glazing_count += 1
        hit_loc, hit_norm, hit_idx, hit_dist = in_hit
        if 0.015 < hit_dist < 0.25:
            hob, hmat = opaque_meta[hit_idx]
            hm_l = hmat.lower()
            if not any(k in hm_l for k in ("mullion", "frame", "shade", "blind", "aluminum", "metal", "steel", "bronze", "trim")):
                blocked_glazing.append({"glass_obj": obn, "glass_mat": matn, "hit_obj": hob, "hit_mat": hmat,
                                        "dist_m": round(hit_dist, 4), "pos_xyz": [round(c.x, 2), round(c.y, 2), round(c.z, 2)]})

    report = {
        "building_id": "animal_disease_diagnostic_laboratory",
        "revision": "revision_r01",
        "asset_path": "modular/buildings/animal_disease_diagnostic_laboratory.blend",
        "asset_sha256": sha256_file(ASSET_ABS),
        "scene_name": sc.name,
        "collections": all_cols,
        "collection_exact": all_cols == [COL_NAME],
        "root_name": root.name if root else None,
        "root_location": [round(x, 6) for x in root.location] if root else None,
        "object_count": len(col_objs),
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "empty_count": len(empties),
        "camera_count": len(cameras),
        "font_object_count": len(fonts_objs),
        "stray_objects": stray,
        "bad_visible_lights": bad_lights,
        "unpacked_images": unpacked_images,
        "external_fonts": external_fonts,
        "external_libs": external_libs,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "material_count": len(bpy.data.materials),
        "local_bounds_m": {"x": [round(mn.x, 4), round(mx.x, 4)],
                           "y": [round(mn.y, 4), round(mx.y, 4)],
                           "z": [round(mn.z, 4), round(mx.z, 4)],
                           "dx": round(mx.x - mn.x, 4), "dy": round(mx.y - mn.y, 4), "dz": round(mx.z - mn.z, 4)},
        "baseline_bounds_m": baseline_bounds,
        "sat_coplanar_4mm": len(overlaps_4mm),
        "sat_coplanar_6mm": len(overlaps_6mm),
        "same_mat_cross_obj_coplanar_4mm": len(same_mat_cross_4mm),
        "coplanar_samples": overlaps_6mm[:25],
        "same_mat_cross_samples": same_mat_cross_4mm[:25],
        "exterior_glazing_tris_checked": ext_glazing_count,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:25],
    }
    print(f"[AUDIT ADDL r01] SHA={report['asset_sha256'][:16]}... "
          f"objs={report['object_count']} cols={all_cols} stray={len(stray)} cams={len(cameras)} fonts={len(fonts_objs)} "
          f"bad_lights={len(bad_lights)} SAT4={len(overlaps_4mm)} SAT6={len(overlaps_6mm)} "
          f"SAME_MAT_CROSS4={len(same_mat_cross_4mm)} blocked_glazing={len(blocked_glazing)}/{ext_glazing_count}", flush=True)
    if overlaps_6mm:
        print("  COPLANAR SAMPLES:", json.dumps(overlaps_6mm[:15], indent=2), flush=True)
    if same_mat_cross_4mm:
        print("  SAME-MAT CROSS SAMPLES:", json.dumps(same_mat_cross_4mm[:15], indent=2), flush=True)
    if blocked_glazing:
        print("  BLOCKED GLAZING SAMPLES:", json.dumps(blocked_glazing[:15], indent=2), flush=True)
    return sc, report

def setup_cycles(sc):
    sc.render.engine = "CYCLES"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        enabled_gpu = False
        for d in prefs.devices:
            if d.type == "METAL":
                d.use = True; enabled_gpu = True
        sc.cycles.device = "GPU" if enabled_gpu else "CPU"
        print(f"  [CYCLES] device={sc.cycles.device} (METAL={enabled_gpu})", flush=True)
    except Exception as e:
        sc.cycles.device = "CPU"
        print(f"  [CYCLES] fallback CPU ({e})", flush=True)
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.samples = 48
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.045
    sc.cycles.sample_clamp_indirect = 8.0
    if hasattr(sc.cycles, "use_light_tree"):
        sc.cycles.use_light_tree = True
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 3
    sc.cycles.transparent_max_bounces = 4
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 800
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"

def setup_world(sc, sun_elev=36.0, sun_rot=145.0, strength=0.16, exposure=0.0):
    w = sc.world or bpy.data.worlds.new("ADDL_NeutralDaylight")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev)
    sky.sun_rotation = math.radians(sun_rot)
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    sc.view_settings.exposure = exposure
    sc.view_settings.gamma = 1.0

def add_slice_cutaway(z_cut):
    """Apply live boolean Z-cut box to all building meshes for clean floor cutaway plans."""
    box = bpy.data.objects.get("_cut_box")
    if box is None:
        me = bpy.data.meshes.new("_cut_box")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bm.to_mesh(me); bm.free()
        box = bpy.data.objects.new("_cut_box", me)
        bpy.context.scene.collection.objects.link(box)
        box.hide_render = True; box.hide_viewport = True
    box.scale = (140.0, 180.0, 40.0)
    box.location = (0.0, 0.0, z_cut + 20.0)
    col = bpy.data.collections.get(COL_NAME)
    for ob in col.objects:
        if ob.type == "MESH":
            mod = ob.modifiers.get("_cut") or ob.modifiers.new("_cut", "BOOLEAN")
            mod.operation = "DIFFERENCE"
            mod.solver = "FLOAT"
            mod.object = box

def clear_slice_cutaway():
    col = bpy.data.collections.get(COL_NAME)
    for ob in col.objects:
        if ob.type == "MESH":
            mod = ob.modifiers.get("_cut")
            if mod:
                ob.modifiers.remove(mod)

def render_all(sc, report, do_ext=True, do_int=True):
    setup_cycles(sc)
    cam_d = bpy.data.cameras.new("_audit_cam")
    cam_d.clip_start = 0.08; cam_d.clip_end = 450.0
    cam = bpy.data.objects.new("_audit_cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    me = bpy.data.meshes.new("_audit_ground")
    bm = bmesh.new(); s = 180.0
    bm.faces.new([bm.verts.new((-s, -s, -0.02)), bm.verts.new((s, -s, -0.02)),
                  bm.verts.new((s, s, -0.02)), bm.verts.new((-s, s, -0.02))])
    bm.to_mesh(me); bm.free()
    gm = bpy.data.materials.new("_audit_ground_mat"); gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.24, 0.25, 0.24, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    gnd = bpy.data.objects.new("_audit_ground", me); sc.collection.objects.link(gnd)

    def shoot(path, pos, tgt, lens=32.0, ortho_scale=None, elev=36.0, rot=145.0, strength=0.16, exp=0.0, top_down_landscape=False):
        setup_world(sc, sun_elev=elev, sun_rot=rot, strength=strength, exposure=exp)
        cam.location = Vector(pos)
        if top_down_landscape:
            # Straight-down ortho rotated -90 deg around Z so N-S (+Y) spans horizontally left-to-right across 1280px!
            cam.rotation_euler = (0.0, 0.0, math.radians(-90.0))
        else:
            q = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y")
            cam.rotation_euler = q.to_euler()
        if ortho_scale is not None:
            cam_d.type = "ORTHO"; cam_d.ortho_scale = ortho_scale
        else:
            cam_d.type = "PERSP"; cam_d.lens = lens
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print(f"  [RENDER] {os.path.basename(path)}", flush=True)

    # Note: In Blender 5.3 Sky Texture, sun_rotation 0=N(+Y), 90=E(+X), 180=S(-Y), 270=W(-X)
    ext_shots = [
        ("ext_01_west_elevation.png",       (-96.0,   2.0,  11.0), (  0.0,   2.0,  7.5), 40.0, None, 34.0, 235.0, False),
        ("ext_02_east_elevation.png",       ( 96.0,   2.0,  11.0), (  0.0,   2.0,  7.5), 40.0, None, 34.0, 125.0, False),
        ("ext_03_north_elevation.png",      (  0.0, 108.0,  11.0), (  0.0,  10.0,  7.5), 42.0, None, 34.0,  25.0, False),
        ("ext_04_south_elevation.png",      (  2.0,-105.0,  11.0), (  2.0, -10.0,  7.5), 42.0, None, 34.0, 195.0, False),
        ("ext_05_sw_hero_oblique.png",      (-64.0, -68.0,  18.0), ( -2.0,  -4.0,  7.0), 32.0, None, 34.0, 215.0, False),
        ("ext_06_nw_hero_oblique.png",      (-64.0,  68.0,  18.0), ( -2.0,   4.0,  7.0), 32.0, None, 34.0, 305.0, False),
        ("ext_07_se_hero_oblique.png",      ( 68.0, -68.0,  18.0), (  4.0, -10.0,  7.0), 32.0, None, 34.0, 145.0, False),
        ("ext_08_ne_hero_oblique.png",      ( 64.0,  72.0,  18.0), (  2.0,   8.0,  7.0), 32.0, None, 34.0,  55.0, False),
        ("ext_09_west_entrance_signage.png",(-35.5,   2.0,   3.6), (-19.5,   2.0,  3.8), 32.0, None, 32.0, 238.0, False),
        ("ext_10_east_loading_dock.png",    ( 38.0, -24.5,   3.8), ( 18.8, -24.0,  2.8), 30.0, None, 32.0, 122.0, False),
        ("ext_11_roof_ortho.png",           (  0.0,   2.0, 120.0), (  0.0,   2.0,  0.0), 50.0, 88.0, 42.0, 145.0, True),
    ]
    only_filter = None
    for a in sys.argv:
        if a.startswith("--only="):
            only_filter = set(a.split("=", 1)[1].split(","))
    ext_paths = []
    if do_ext:
        for fn, p, t, l, osc, el, rt, td in ext_shots:
            outp = os.path.join(EXT_DIR, fn)
            if only_filter is None or any(fn.startswith(k) for k in only_filter):
                shoot(outp, p, t, lens=l, ortho_scale=osc, elev=el, rot=rt, top_down_landscape=td)
            ext_paths.append(os.path.relpath(outp, ROOT_DIR))

    int_paths = []
    if do_int:
        # 4 Floor Cutaways (landscape top-down so full 78.5 m N-S building spans horizontally w/ ZERO cropping!)
        for fn, zc, zcam, osc in [
            ("plan_01_floor1_cutaway.png", 3.55, 92.0, 88.0),
            ("plan_02_floor2_cutaway.png", 7.55, 96.0, 88.0),
            ("plan_03_floor3_cutaway.png", 11.55, 100.0, 88.0),
            ("plan_04_penthouse_mech.png", 15.20, 95.0, 52.0),
        ]:
            outp = os.path.join(INT_DIR, fn)
            if only_filter is None or any(fn.startswith(k) for k in only_filter):
                add_slice_cutaway(zc)
                shoot(outp, (0.0, 2.0, zcam), (0.0, 2.0, zc - 2.0), ortho_scale=osc, elev=48.0, rot=140.0, strength=0.14, exp=0.15, top_down_landscape=True)
            int_paths.append(os.path.relpath(outp, ROOT_DIR))
        clear_slice_cutaway()

        # 12 Interior Hero Views covering every key diagnostic, pathology, public, office, ADA & mechanical room!
        int_shots = [
            ("int_01_1f_reception_lobby.png",      (-17.4,  2.8, 1.9), ( -7.8, -0.8, 1.6), 22.0, 0.25),
            ("int_02_1f_bacteriology_lab.png",     (  2.0, 35.8, 1.9), (  8.5, 22.0, 1.4), 24.0, 0.25),
            ("int_03_1f_necropsy_suite.png",       (  1.2, -16.8, 2.1), (  6.5, -31.5, 1.4), 24.0, 0.25),
            ("int_04_1f_receiving_dock_int.png",   ( 11.2, -30.2, 2.1), ( 16.5, -21.0, 1.5), 22.0, 0.25),
            ("int_05_2f_bsl3_containment.png",     ( 16.5, -34.0, 6.2), (  4.5, -19.5, 5.7), 24.0, 0.25),
            ("int_06_2f_histology_lab.png",        ( 11.8, 35.8, 6.2), (  4.8, 20.0, 5.6), 24.0, 0.25),
            ("int_07_3f_boardroom_conference.png", (-13.6, -7.2, 10.2), ( -8.0,  6.2, 9.9), 24.0, 0.25),
            ("int_08_3f_digital_pathology.png",    ( -4.0, 13.0, 10.2), (-11.2, 22.8, 9.6), 24.0, 0.25),
            ("int_09_1f_ada_restroom.png",         ( -3.4, 26.8, 1.8), (-12.5, 26.2, 1.3), 22.0, 0.30),
            ("int_10_north_stairwell.png",         (  2.3, 38.1, 2.1), (  9.4, 38.8, 3.3), 22.0, 0.30),
            ("int_11_4f_mech_hepa_penthouse.png",  ( -0.6, 16.5, 14.3), ( -0.6, -12.0, 14.0), 24.0, 0.35),
            ("int_12_2f_faculty_office.png",       ( -3.6, -21.0, 6.1), (-13.8, -22.8, 5.6), 24.0, 0.25),
        ]
        only_filter = None
        for a in sys.argv:
            if a.startswith("--only="):
                only_filter = set(a.split("=", 1)[1].split(","))
        for fn, pu, tu, lens, exp in int_shots:
            outp = os.path.join(INT_DIR, fn)
            if only_filter is None or any(fn.startswith(k) for k in only_filter):
                shoot(outp, uv_to_local(*pu), uv_to_local(*tu), lens=lens, elev=34.0, rot=135.0, strength=0.14, exp=exp)
            int_paths.append(os.path.relpath(outp, ROOT_DIR))

    report["renders_exterior"] = ext_paths
    report["renders_interior"] = int_paths
    meta_path = os.path.join(REV_DIR, "metadata.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"WROTE {meta_path}", flush=True)

if __name__ == "__main__":
    audit_only = "--audit-only" in sys.argv
    sc, rep = run_audit()
    if audit_only:
        with open(os.path.join(REV_DIR, "metadata.json"), "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=2)
    else:
        render_all(sc, rep)
