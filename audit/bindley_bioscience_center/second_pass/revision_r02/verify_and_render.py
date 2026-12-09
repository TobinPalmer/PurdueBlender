"""
Second-Pass Zero-Defect Technical Gate Audit & Neutral-Daylight Cycles Render Suite
for Rank 172: Bindley Bioscience Center (bindley_bioscience_center, revision_r02).
Enforces:
- 0 diff-material SAT overlaps (4mm & 6mm)
- 0 cross-object same-material SAT overlaps (4mm & 6mm)
- 0 same-object same-material SAT overlaps (4mm & 6mm across ALL meshes!)
- 0 interior vertices protruding outside exterior shell + roof envelope
- 0 blocked exterior glazing
- 0 stray objects, 0 cameras, 0 font objects, 0 bad visible lights, exact Scene & Collection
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
ASSET_ABS = os.path.join(ROOT_DIR, "modular", "buildings", "bindley_bioscience_center.blend")
BASELINE_ABS = os.path.join(ROOT_DIR, "audit", "bindley_bioscience_center", "second_pass", "baseline", "baseline.blend")
REV_DIR = os.path.join(ROOT_DIR, "audit", "bindley_bioscience_center", "second_pass", "revision_r02")
EXT_DIR = os.path.join(REV_DIR, "renders_exterior")
INT_DIR = os.path.join(REV_DIR, "renders_interior")
os.makedirs(EXT_DIR, exist_ok=True)
os.makedirs(INT_DIR, exist_ok=True)

SCENE_NAME = "Scene"
COL_NAME = "Asset_bindley_bioscience_center"
ROOT_NAME = "AssetRoot_bindley_bioscience_center"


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


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return abs(a) * 0.5


def run_audit():
    baseline_bounds = None
    if os.path.exists(BASELINE_ABS):
        bpy.ops.wm.open_mainfile(filepath=BASELINE_ABS)
        mn_b = Vector((1e9, 1e9, 1e9))
        mx_b = Vector((-1e9, -1e9, -1e9))
        for ob in bpy.data.objects:
            cols = [c.name for c in ob.users_collection]
            if "Preview_Rig_not_for_export" in cols:
                continue
            if ob.type == "MESH":
                mw = ob.matrix_world
                for v in ob.data.vertices:
                    wp = mw @ v.co
                    mn_b.x, mn_b.y, mn_b.z = min(mn_b.x, wp.x), min(mn_b.y, wp.y), min(mn_b.z, wp.z)
                    mx_b.x, mx_b.y, mx_b.z = max(mx_b.x, wp.x), max(mx_b.y, wp.y), max(mx_b.z, wp.z)
        baseline_bounds = {
            "x": [round(mn_b.x, 4), round(mx_b.x, 4)],
            "y": [round(mn_b.y, 4), round(mx_b.y, 4)],
            "z": [round(mn_b.z, 4), round(mx_b.z, 4)],
        }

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
    unpacked_images = [
        {"name": img.name, "filepath": img.filepath}
        for img in bpy.data.images
        if img.name not in ("Render Result", "Viewer Node") and img.packed_file is None and img.filepath
    ]
    external_fonts = [ft.name for ft in bpy.data.fonts if ft.filepath and ft.filepath != "<builtin>"]
    external_libs = [lb.filepath for lb in bpy.data.libraries]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts = total_faces = 0
    tris_data = []
    opaque_verts, opaque_polys, opaque_meta = [], [], []
    shell_verts, shell_polys = [], []
    glazing_polys = []

    for ob in meshes:
        me = ob.data
        mw = ob.matrix_world
        total_verts += len(me.vertices)
        total_faces += len(me.polygons)
        for v in me.vertices:
            wp = mw @ v.co
            mn.x, mn.y, mn.z = min(mn.x, wp.x), min(mn.y, wp.y), min(mn.z, wp.z)
            mx.x, mx.y, mx.z = max(mx.x, wp.x), max(mx.y, wp.y), max(mx.z, wp.z)
        mats = [m.name if m else "<None>" for m in me.materials]

        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.faces.ensure_lookup_table()
        is_ext_env = ob.name in ("BIND_ExteriorShell", "BIND_RoofAndPenthouse")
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

            if is_ext_env:
                bi = len(shell_verts)
                shell_verts.extend(pts3)
                shell_polys.append((bi, bi + 1, bi + 2))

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

    # Exact SAT 4mm & 6mm check: diff-material, cross-object same-material, AND same-object same-material!
    buckets = {}
    for td in tris_data:
        buckets.setdefault(td[0], []).append(td)

    diff_4mm, diff_6mm = [], []
    same_xobj_4mm, same_xobj_6mm = [], []
    same_sobj_4mm, same_sobj_6mm = [], []
    for nkey, items in buckets.items():
        if len(items) < 2:
            continue
        items.sort(key=lambda x: x[1])
        n_ref = items[0][2]
        ref = Vector((0, 0, 1)) if abs(n_ref.z) < 0.9 else Vector((1, 0, 0))
        t1 = n_ref.cross(ref).normalized()
        t2 = n_ref.cross(t1).normalized()
        proj = []
        for it in items:
            p2 = [(p.dot(t1), p.dot(t2)) for p in it[5]]
            if (p2[1][0] - p2[0][0]) * (p2[2][1] - p2[0][1]) - (p2[1][1] - p2[0][1]) * (p2[2][0] - p2[0][0]) < 0:
                p2 = [p2[0], p2[2], p2[1]]
            xs = [q[0] for q in p2]
            ys = [q[1] for q in p2]
            proj.append((p2, (min(xs), max(xs), min(ys), max(ys))))
        m = len(items)
        for i in range(m):
            _, di, ni, mi, obi, _, ci = items[i]
            p2i, bi = proj[i]
            for j in range(i + 1, m):
                _, dj, nj, mj, obj, _, cj = items[j]
                if abs(dj - di) > 0.020:
                    break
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
                rec = {
                    "obj_a": obi, "mat_a": mi, "obj_b": obj, "mat_b": mj,
                    "dist_mm": round(dist * 1000.0, 2),
                    "area_m2": round(oa, 4),
                    "pos_xyz": [round((ci.x + cj.x) * 0.5, 3), round((ci.y + cj.y) * 0.5, 3), round((ci.z + cj.z) * 0.5, 3)],
                }
                if mi != mj:
                    diff_6mm.append(rec)
                    if dist <= 0.004:
                        diff_4mm.append(rec)
                elif obi != obj:
                    same_xobj_6mm.append(rec)
                    if dist <= 0.004:
                        same_xobj_4mm.append(rec)
                else:
                    same_sobj_6mm.append(rec)
                    if dist <= 0.004:
                        same_sobj_4mm.append(rec)

    # Exact Interior-Containment Raycast Check (0 vertices of BIND_Interior* protruding outside exterior shell+roof!)
    env_bvh = BVHTree.FromPolygons(shell_verts, shell_polys)
    int_verts_checked = 0
    protrusions = []
    for ob in meshes:
        if not ob.name.startswith("BIND_Interior"):
            continue
        mw = ob.matrix_world
        for v in ob.data.vertices:
            wp = mw @ v.co
            int_verts_checked += 1
            if wp.z < 0.05:
                continue
            up = env_bvh.ray_cast(wp + Vector((0, 0, 0.01)), Vector((0, 0, 1)), 25.0)
            dn = env_bvh.ray_cast(wp + Vector((0, 0, -0.01)), Vector((0, 0, -1)), 25.0)
            if up[0] is None or dn[0] is None:
                protrusions.append({
                    "obj": ob.name,
                    "xyz": [round(wp.x, 3), round(wp.y, 3), round(wp.z, 3)],
                    "up_hit": up[0] is not None,
                    "down_hit": dn[0] is not None,
                })

    # Exact BVH exterior glazing clearance check
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    ext_glazing_count = 0
    blocked_glazing = []
    for obn, matn, c, n, area in glazing_polys:
        h_pos = bvh.ray_cast(c + n * 0.02, n, 20.0)
        h_neg = bvh.ray_cast(c - n * 0.02, -n, 20.0)
        in_hit = None
        if h_pos[0] is None and h_neg[0] is not None:
            in_hit = h_neg
        elif h_neg[0] is None and h_pos[0] is not None:
            in_hit = h_pos
        elif h_pos[0] is None and h_neg[0] is None:
            ext_glazing_count += 1
            continue
        else:
            continue
        ext_glazing_count += 1
        hit_loc, hit_norm, hit_idx, hit_dist = in_hit
        if 0.015 < hit_dist < 0.25:
            hob, hmat = opaque_meta[hit_idx]
            hm_l = hmat.lower()
            if not any(k in hm_l for k in ("mullion", "frame", "shade", "blind", "alum", "metal", "steel")):
                blocked_glazing.append({
                    "glass_obj": obn, "glass_mat": matn,
                    "hit_obj": hob, "hit_mat": hmat,
                    "dist_m": round(hit_dist, 4),
                    "pos_xyz": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                })

    report = {
        "building_id": "bindley_bioscience_center",
        "revision": "revision_r02",
        "asset_path": "modular/buildings/bindley_bioscience_center.blend",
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
        "local_bounds_m": {
            "x": [round(mn.x, 4), round(mx.x, 4)],
            "y": [round(mn.y, 4), round(mx.y, 4)],
            "z": [round(mn.z, 4), round(mx.z, 4)],
            "dx": round(mx.x - mn.x, 4),
            "dy": round(mx.y - mn.y, 4),
            "dz": round(mx.z - mn.z, 4),
        },
        "baseline_bounds_m": baseline_bounds,
        "sat_diff_mat_4mm": len(diff_4mm),
        "sat_diff_mat_6mm": len(diff_6mm),
        "sat_same_mat_xobj_4mm": len(same_xobj_4mm),
        "sat_same_mat_xobj_6mm": len(same_xobj_6mm),
        "sat_same_obj_same_mat_4mm": len(same_sobj_4mm),
        "sat_same_obj_same_mat_6mm": len(same_sobj_6mm),
        "interior_verts_checked": int_verts_checked,
        "interior_protrusions_count": len(protrusions),
        "coplanar_diff_samples": diff_6mm[:20],
        "coplanar_same_xobj_samples": same_xobj_6mm[:20],
        "coplanar_same_sobj_samples": same_sobj_6mm[:20],
        "interior_protrusion_samples": protrusions[:20],
        "exterior_glazing_tris_checked": ext_glazing_count,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:20],
    }
    print(f"[AUDIT BIND r02] SHA={report['asset_sha256'][:16]}... scene={sc.name} objs={report['object_count']} "
          f"stray={len(stray)} cams={len(cameras)} fonts={len(fonts_objs)} bad_lights={len(bad_lights)} "
          f"DIFF={len(diff_4mm)}/{len(diff_6mm)} XOBJ={len(same_xobj_4mm)}/{len(same_xobj_6mm)} "
          f"SOBJ={len(same_sobj_4mm)}/{len(same_sobj_6mm)} PROTRUSIONS={len(protrusions)} "
          f"BLOCKED_GLAZ={len(blocked_glazing)}/{ext_glazing_count}", flush=True)
    if diff_6mm:
        print("  DIFF_MAT:", json.dumps(diff_6mm[:10], indent=2), flush=True)
    if same_xobj_6mm:
        print("  SAME_XOBJ:", json.dumps(same_xobj_6mm[:10], indent=2), flush=True)
    if same_sobj_6mm:
        print("  SAME_SOBJ:", json.dumps(same_sobj_6mm[:12], indent=2), flush=True)
    if protrusions:
        print("  PROTRUSIONS:", json.dumps(protrusions[:10], indent=2), flush=True)
    if blocked_glazing:
        print("  BLOCKED GLAZING:", json.dumps(blocked_glazing[:10], indent=2), flush=True)
    return sc, report


def setup_cycles(sc):
    sc.render.engine = "CYCLES"
    use_gpu = False
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for dev in prefs.devices:
            if dev.type == "METAL":
                dev.use = True
                use_gpu = True
            else:
                dev.use = False
    except Exception:
        use_gpu = False
    sc.cycles.device = "GPU" if use_gpu else "CPU"
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.samples = 48
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.048
    sc.cycles.sample_clamp_indirect = 8.0
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 12
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 800
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    print(f"[RENDER] Cycles device={sc.cycles.device} (METAL={use_gpu}) samples=48 1280x800 OIDN", flush=True)


def setup_world(sc, sun_elev=36.0, sun_rot=140.0, strength=0.18, exposure=0.0):
    w = sc.world or bpy.data.worlds.new("BIND_NeutralDaylight")
    sc.world = w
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
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    sc.view_settings.exposure = exposure
    sc.view_settings.gamma = 1.0


def look_at(cam, loc, target, lens=28.0, ortho_scale=None):
    cam.location = Vector(loc)
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = "PERSP"
        cam.data.lens = lens


def make_cutaway_meshes(z_cut):
    col = bpy.data.collections[COL_NAME]
    orig_meshes = [o for o in col.objects if o.type == "MESH"]
    tmp_objs = []
    for o in orig_meshes:
        o.hide_render = True
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.transform(bm, matrix=o.matrix_world, verts=bm.verts)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
        me = bpy.data.meshes.new("_cut_" + o.name)
        bm.to_mesh(me)
        bm.free()
        for m in o.data.materials:
            me.materials.append(m)
        co = bpy.data.objects.new("_cut_" + o.name, me)
        bpy.context.scene.collection.objects.link(co)
        tmp_objs.append(co)
    return orig_meshes, tmp_objs


def cleanup_cutaway(orig_meshes, tmp_objs):
    for co in tmp_objs:
        me = co.data
        bpy.data.objects.remove(co, do_unlink=True)
        bpy.data.meshes.remove(me)
    for o in orig_meshes:
        o.hide_render = False


def render_all(sc, report, do_ext=True, do_int=True):
    setup_cycles(sc)
    cam_d = bpy.data.cameras.new("_audit_cam")
    cam_d.clip_start = 0.08
    cam_d.clip_end = 450.0
    cam = bpy.data.objects.new("_audit_cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    bpy.ops.mesh.primitive_plane_add(size=400.0, location=(0, 0, -0.01))
    gnd = bpy.context.active_object
    gm = bpy.data.materials.new("_tmp_ground")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.30, 0.27, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.90
    gnd.data.materials.append(gm)

    ext_paths, int_paths = [], []

    if do_ext:
        ext_shots = [
            ("ext_01_east_elevation.png",       (110, -2, 10),     (0, -2, 6.5),     None, 118.0, 36.0, 125.0),
            ("ext_02_west_elevation.png",       (-110, -2, 10),    (0, -2, 6.5),     None, 118.0, 36.0, -55.0),
            ("ext_03_north_elevation.png",      (2, 115, 10),      (2, 10, 6.5),     None, 60.0,  34.0, 210.0),
            ("ext_04_south_elevation.png",      (-3, -115, 10),    (-3, -30, 6.0),   None, 46.0,  36.0, 35.0),
            ("ext_05_ne_hero_oblique.png",      (66, 62, 22),      (4, 14, 5.5),     30.0, None,  34.0, 145.0),
            ("ext_06_se_hero_oblique.png",      (68, -68, 22),     (2, -16, 5.5),    30.0, None,  34.0, 115.0),
            ("ext_07_ne_tower_signage.png",     (36, 36, 5.0),     (15.5, 36.5, 5.0), 28.0, None, 32.0, 130.0),
            ("ext_08_drum_mcrf_louvers.png",    (38, -22, 5.2),    (12.5, -22.5, 5.2), 26.0, None, 32.0, 115.0),
            ("ext_09_west_dock_skybridge.png",  (-34, -8, 5.0),    (-12.0, -4.0, 4.6), 24.0, None, 34.0, -60.0),
            ("ext_10_south_se_blade_stair.png", (20, -70, 5.2),    (2.0, -47.0, 5.2), 28.0, None, 34.0, 50.0),
            ("ext_11_rooftop_ducts_stacks.png", (-24, -18, 22),    (2.0, -6.0, 11.2), 28.0, None, 38.0, 135.0),
            ("ext_12_roof_ortho.png",           (2, -2, 130),      (2, -2, 6.0),     None, 172.0, 44.0, 135.0),
        ]
        for fname, loc, tgt, lens, ortho, se, sr in ext_shots:
            setup_world(sc, sun_elev=se, sun_rot=sr, strength=0.18, exposure=0.0)
            look_at(cam, loc, tgt, lens=lens or 28.0, ortho_scale=ortho)
            outp = os.path.join(EXT_DIR, fname)
            sc.render.filepath = outp
            bpy.ops.render.render(write_still=True)
            ext_paths.append(os.path.relpath(outp, ROOT_DIR))

    if do_int:
        setup_world(sc, sun_elev=55.0, sun_rot=135.0, strength=0.16, exposure=0.25)
        for fname, zcut, loc, tgt, ortho in (
            ("int_01_cutaway_f1.png", 3.40, (2, -2, 115), (2, -2, 1.5), 172.0),
            ("int_02_cutaway_f2.png", 8.00, (2, -2, 115), (2, -2, 5.5), 172.0),
            ("int_03_cutaway_f3_mech.png", 12.60, (0, 6, 85), (0, 6, 11.0), 82.0),
        ):
            orig, tmps = make_cutaway_meshes(zcut)
            look_at(cam, loc, tgt, ortho_scale=ortho)
            outp = os.path.join(INT_DIR, fname)
            sc.render.filepath = outp
            bpy.ops.render.render(write_still=True)
            cleanup_cutaway(orig, tmps)
            int_paths.append(os.path.relpath(outp, ROOT_DIR))

        setup_world(sc, sun_elev=34.0, sun_rot=130.0, strength=0.16, exposure=0.35)
        int_shots = [
            ("int_04_ne_atrium_stair.png",       (8.2, 11.0, 2.2),    (13.0, 24.5, 3.0),   20.0),
            ("int_05_mcrf_stair_atrium.png",     (4.0, -41.5, 2.2),   (8.0, -33.0, 3.2),   20.0),
            ("int_06_open_wet_lab_1f.png",       (-13.8, 11.2, 2.1),  (-1.5, 22.0, 1.6),   20.0),
            ("int_07_core_imaging_suite.png",    (-11.2, 31.8, 2.0),  (-5.5, 39.2, 1.5),   20.0),
            ("int_08_ne_tower_conf_1f.png",      (11.9, 39.6, 2.0),   (14.0, 44.5, 1.6),   18.0),
            ("int_09_breakroom_kitchenette.png", (12.8, 0.2, 2.0),    (6.4, 2.4, 1.4),     19.0),
            ("int_10_2f_skybridge_portal.png",   (-9.0, 12.2, 6.6),   (-15.5, 15.2, 6.4),  19.0),
            ("int_11_2f_faculty_pi_office.png",  (-9.0, 39.9, 6.5),   (-9.0, 43.8, 6.0),   18.0),
            ("int_12_ada_restroom_vanity.png",   (4.6, -3.9, 1.9),    (3.2, -1.7, 1.4),    18.0),
            ("int_13_ada_restroom_stalls.png",   (5.2, -2.6, 1.9),    (2.3, -4.8, 1.3),    18.0),
            ("int_14_2f_elevator_lobby.png",     (-7.8, -6.4, 6.6),   (-2.8, -9.5, 6.2),   20.0),
            ("int_15_3f_mechanical_plant.png",   (7.2, 2.6, 11.5),    (-2.0, 16.0, 11.3),  20.0),
        ]
        for fname, loc, tgt, lens in int_shots:
            look_at(cam, loc, tgt, lens=lens)
            outp = os.path.join(INT_DIR, fname)
            sc.render.filepath = outp
            bpy.ops.render.render(write_still=True)
            int_paths.append(os.path.relpath(outp, ROOT_DIR))

    if not do_ext:
        ext_paths = sorted(
            os.path.relpath(os.path.join(EXT_DIR, fn), ROOT_DIR)
            for fn in os.listdir(EXT_DIR) if fn.endswith(".png")
        )
    if not do_int:
        int_paths = sorted(
            os.path.relpath(os.path.join(INT_DIR, fn), ROOT_DIR)
            for fn in os.listdir(INT_DIR) if fn.endswith(".png")
        )
    report["renders_exterior"] = ext_paths
    report["renders_interior"] = int_paths
    meta_path = os.path.join(REV_DIR, "metadata.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"[DONE] Saved {meta_path} ({len(ext_paths)} ext + {len(int_paths)} int renders)", flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    audit_only = "--audit-only" in argv
    sc, rep = run_audit()
    if audit_only:
        rep["renders_exterior"] = sorted(
            os.path.relpath(os.path.join(EXT_DIR, fn), ROOT_DIR)
            for fn in os.listdir(EXT_DIR) if fn.endswith(".png")
        )
        rep["renders_interior"] = sorted(
            os.path.relpath(os.path.join(INT_DIR, fn), ROOT_DIR)
            for fn in os.listdir(INT_DIR) if fn.endswith(".png")
        )
        with open(os.path.join(REV_DIR, "metadata.json"), "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=2)
    else:
        render_all(sc, rep, do_ext="--int-only" not in argv, do_int="--ext-only" not in argv)
