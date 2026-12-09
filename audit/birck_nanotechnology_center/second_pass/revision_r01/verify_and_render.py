"""
Second-Pass Technical Gate Audit & Neutral-Daylight Cycles Render Suite
for Rank 166: Birck Nanotechnology Center (birck_nanotechnology_center, revision_r01).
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
ASSET_ABS = os.path.join(ROOT_DIR, "modular", "buildings", "birck_nanotechnology_center.blend")
BASELINE_ABS = os.path.join(ROOT_DIR, "audit", "birck_nanotechnology_center", "second_pass", "baseline", "baseline.blend")
REV_DIR = os.path.join(ROOT_DIR, "audit", "birck_nanotechnology_center", "second_pass", "revision_r01")
EXT_DIR = os.path.join(REV_DIR, "renders_exterior")
INT_DIR = os.path.join(REV_DIR, "renders_interior")
os.makedirs(EXT_DIR, exist_ok=True)
os.makedirs(INT_DIR, exist_ok=True)

SCENE_NAME = "Scene"
COL_NAME = "Asset_birck_nanotechnology_center"
ROOT_NAME = "AssetRoot_birck_nanotechnology_center"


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
    # Measure baseline bounds (strictly excluding Preview_Set!)
    baseline_bounds = None
    if os.path.exists(BASELINE_ABS):
        bpy.ops.wm.open_mainfile(filepath=BASELINE_ABS)
        bcol = bpy.data.collections.get(COL_NAME)
        mn_b = Vector((1e9, 1e9, 1e9))
        mx_b = Vector((-1e9, -1e9, -1e9))
        for ob in (bcol.objects if bcol else bpy.context.scene.objects):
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

    # Reopen saved second-pass .blend cleanly!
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
    bad_lights = [
        o.name for o in lights
        if o.visible_camera or o.visible_glossy or o.visible_transmission
    ]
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
    opaque_verts = []
    opaque_polys = []
    opaque_meta = []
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

    # Exact SAT 4mm & 6mm same-facing different-material coplanar check
    buckets = {}
    for td in tris_data:
        buckets.setdefault(td[0], []).append(td)

    overlaps_4mm = []
    overlaps_6mm = []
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
                if mi == mj:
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
                rec = {
                    "obj_a": obi, "mat_a": mi, "obj_b": obj, "mat_b": mj,
                    "dist_mm": round(dist * 1000.0, 2),
                    "area_m2": round(oa, 4),
                    "pos_xyz": [round((ci.x + cj.x) * 0.5, 3), round((ci.y + cj.y) * 0.5, 3), round((ci.z + cj.z) * 0.5, 3)],
                }
                overlaps_6mm.append(rec)
                if dist <= 0.004:
                    overlaps_4mm.append(rec)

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
            if not any(k in hm_l for k in ("mullion", "frame", "shade", "blind", "aluminum", "metal", "steel")):
                blocked_glazing.append({
                    "glass_obj": obn, "glass_mat": matn,
                    "hit_obj": hob, "hit_mat": hmat,
                    "dist_m": round(hit_dist, 4),
                    "pos_xyz": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                })

    report = {
        "building_id": "birck_nanotechnology_center",
        "revision": "revision_r01",
        "asset_path": "modular/buildings/birck_nanotechnology_center.blend",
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
        "sat_coplanar_4mm": len(overlaps_4mm),
        "sat_coplanar_6mm": len(overlaps_6mm),
        "coplanar_samples": overlaps_6mm[:25],
        "exterior_glazing_tris_checked": ext_glazing_count,
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:25],
    }
    print(f"[AUDIT BRK r01] SHA={report['asset_sha256'][:16]}... "
          f"objs={report['object_count']} cols={all_cols} stray={len(stray)} cams={len(cameras)} fonts={len(fonts_objs)} "
          f"bad_lights={len(bad_lights)} SAT4={len(overlaps_4mm)} SAT6={len(overlaps_6mm)} "
          f"blocked_glazing={len(blocked_glazing)}/{ext_glazing_count}", flush=True)
    if overlaps_6mm:
        print("  COPLANAR SAMPLES:", json.dumps(overlaps_6mm[:10], indent=2), flush=True)
    if blocked_glazing:
        print("  BLOCKED GLAZING SAMPLES:", json.dumps(blocked_glazing[:10], indent=2), flush=True)
    return sc, report


def setup_cycles(sc):
    sc.render.engine = "CYCLES"
    # Reliable fast CPU + OpenImageDenoise (avoids macOS headless Metal shader-cache lockups)
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.samples = 48
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.048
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
    print(f"[RENDER] Cycles device={sc.cycles.device} samples={sc.cycles.samples} 1280x800 OIDN (bounces=4)", flush=True)


def setup_world(sc, sun_elev=36.0, sun_rot=145.0, strength=0.16, exposure=0.0):
    w = sc.world or bpy.data.worlds.new("BRK_NeutralDaylight")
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


def render_all(sc, report, do_ext=True, do_int=True, resume=False):
    setup_cycles(sc)

    cam_d = bpy.data.cameras.new("_audit_cam")
    cam_d.clip_start = 0.08
    cam_d.clip_end = 450.0
    cam = bpy.data.objects.new("_audit_cam", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam

    # Neutral matte ground plane strictly for exterior preview renders (never saved!)
    me = bpy.data.meshes.new("_audit_ground")
    bm = bmesh.new()
    s = 220.0
    bm.faces.new([
        bm.verts.new((-s, -s, -0.02)), bm.verts.new((s, -s, -0.02)),
        bm.verts.new((s, s, -0.02)), bm.verts.new((-s, s, -0.02)),
    ])
    bm.to_mesh(me)
    bm.free()
    gm = bpy.data.materials.new("_audit_ground_mat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.24, 0.25, 0.24, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    gnd = bpy.data.objects.new("_audit_ground", me)
    sc.collection.objects.link(gnd)

    def shoot(path, pos, tgt, lens=32.0, ortho_scale=None, elev=36.0, rot=145.0, strength=0.16, exp=0.0):
        if resume and os.path.exists(path) and os.path.getsize(path) > 10000:
            print(f"  [SKIP] {os.path.basename(path)} exists", flush=True)
            return
        setup_world(sc, sun_elev=elev, sun_rot=rot, strength=strength, exposure=exp)
        cam.location = Vector(pos)
        cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat("-Z", "Y").to_euler()
        if ortho_scale is not None:
            cam_d.type = "ORTHO"
            cam_d.ortho_scale = ortho_scale
        else:
            cam_d.type = "PERSP"
            cam_d.lens = lens
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)

    ext_paths = []
    ext_shots = [
        # (filename, pos, tgt, lens, ortho, sun_elev, sun_rot)
        ("ext_01_north_elevation.png",       (  0.0,  140.0, 14.0), ( 0.0,  20.0,  7.5), 42.0, None, 34.0,  25.0),
        ("ext_02_nw_hero_oblique.png",       (-68.0,  110.0, 15.0), (-2.0,  16.0,  7.0), 34.0, None, 34.0,  40.0),
        ("ext_03_ne_hero_oblique.png",       ( 68.0,  110.0, 15.0), ( 2.0,  16.0,  7.0), 34.0, None, 34.0, 325.0),
        ("ext_04_north_entrance_closeup.png",( 15.0,   76.0,  5.2), ( 0.0,  46.0,  5.8), 32.0, None, 32.0,  35.0),
        ("ext_05_east_elevation.png",        (145.0,    0.0, 16.0), (20.0,   0.0,  7.5), 42.0, None, 36.0, 290.0),
        ("ext_06_west_elevation.png",        (-145.0,   0.0, 16.0), (-20.0,  0.0,  7.5), 42.0, None, 36.0,  70.0),
        ("ext_07_south_elevation.png",       (  0.0, -140.0, 16.0), ( 0.0, -20.0,  7.5), 42.0, None, 36.0, 155.0),
        ("ext_08_se_oblique.png",            ( 95.0,  -95.0, 24.0), ( 2.0,  -5.0,  7.5), 34.0, None, 36.0, 220.0),
        ("ext_09_sw_oblique.png",            (-95.0,  -95.0, 24.0), (-2.0,  -5.0,  7.5), 34.0, None, 36.0, 135.0),
        ("ext_10_roof_ortho.png",            (  0.0,    0.0, 160.0),( 0.0,   0.0,  0.0), 50.0, 172.0, 42.0, 145.0),
    ]
    if do_ext:
        for fn, p, t, l, osc, el, rt in ext_shots:
            outp = os.path.join(EXT_DIR, fn)
            shoot(outp, p, t, lens=l, ortho_scale=osc, elev=el, rot=rt)
            ext_paths.append(os.path.relpath(outp, ROOT_DIR))
            print(f"  [EXT] {fn} done", flush=True)
    else:
        ext_paths = [os.path.relpath(os.path.join(EXT_DIR, s[0]), ROOT_DIR) for s in ext_shots]

    # Remove ground plane for clean interior cutaways & eye-level views
    bpy.data.objects.remove(gnd, do_unlink=True)

    # Helper to toggle object visibility for F1, F2, F3 floor cutaways
    def set_hidden(names, hidden=True):
        for nm in names:
            o = bpy.data.objects.get(nm)
            if o:
                o.hide_render = hidden

    roof_objs = ["Ext_Roof_Membrane", "Ext_Roof_Parapet_Skylight", "Ext_Roof_Mechanical_Plant"]
    f3_objs   = ["Int_Slabs_F3", "Int_Walls_F3", "Int_Glazing_F3", "Int_Cleanroom_AHU_Plant_F3", "Int_Labs_F3", "Int_Furniture_F3"]
    f2_objs   = ["Int_Slabs_F2", "Int_Walls_F2", "Int_Glazing_F2", "Int_Labs_F2", "Int_Furniture_F2"]
    ext_shell = ["Ext_Walls_Envelope", "Ext_Copper_Prow", "Ext_Signage_Mesh", "Ext_CurtainWall_Glazing",
                 "Ext_CurtainWall_Mullions", "Ext_Solar_Louvers", "Ext_Entry_Vestibules"]

    int_paths = []
    if do_int:
        # --- FLOOR CUTAWAYS (F1, F2, F3) ---
        # F1 Cutaway (hide roof, F3, F2, and upper shell so entire F1 plan is crystal clear!)
        set_hidden(roof_objs + f3_objs + f2_objs + ext_shell, True)
        p = os.path.join(INT_DIR, "int_01_cutaway_f1.png")
        shoot(p, (58.0, 72.0, 74.0), (-2.0, -4.0, 1.5), lens=32.0, elev=42.0, rot=145.0, strength=0.14)
        int_paths.append(os.path.relpath(p, ROOT_DIR))
        print("  [INT] int_01_cutaway_f1.png done", flush=True)

        # F2 Cutaway (show F2, hide roof, F3, outer shell)
        set_hidden(f2_objs, False)
        p = os.path.join(INT_DIR, "int_02_cutaway_f2.png")
        shoot(p, (58.0, 72.0, 78.0), (-2.0, -4.0, 5.5), lens=32.0, elev=42.0, rot=145.0, strength=0.14)
        int_paths.append(os.path.relpath(p, ROOT_DIR))
        print("  [INT] int_02_cutaway_f2.png done", flush=True)

        # F3 Cutaway (show F3, hide roof & outer shell)
        set_hidden(f3_objs, False)
        p = os.path.join(INT_DIR, "int_03_cutaway_f3.png")
        shoot(p, (58.0, 72.0, 82.0), (-2.0, -4.0, 9.5), lens=32.0, elev=42.0, rot=145.0, strength=0.14)
        int_paths.append(os.path.relpath(p, ROOT_DIR))
        print("  [INT] int_03_cutaway_f3.png done", flush=True)

        # Restore ALL geometry for authentic eye-level architectural interiors!
        set_hidden(roof_objs + f3_objs + f2_objs + ext_shell, False)

        # 48 samples with OIDN for crisp interior GI
        sc.cycles.samples = 48

        int_shots = [
            # 4. Soaring 3-story North Glass Atrium (looking south-west from NE lobby toward monumental stair, skybridges & skylight!)
            ("int_04_atrium_hero.png",                ( 11.5, 41.5,  1.85), ( -3.5, 22.0,  5.20), 20.0),
            # 5. F2 Atrium Skybridge looking north-west across curved glass curtain wall & soaring space
            ("int_05_atrium_bridge_view.png",         ( 11.5, 38.5,  6.20), ( -9.0, 35.0,  5.40), 21.0),
            # 6. F1 Cleanroom Viewing Corridor looking into BOTH White Cleanroom AND Glowing Amber Photolithography Bay!
            ("int_06_cleanroom_viewing_gallery.png",  ( -9.5, 10.5,  1.75), (  3.5, -6.0,  1.80), 21.0),
            # 7. Inside Iconic Amber/Yellow Photolithography Cleanroom Bay
            ("int_07_photolithography_yellow_bay.png",(  0.2,  3.8,  1.75), ( 13.5, -16.0, 1.65), 22.0),
            # 8. Inside White-Light ISO Class 3/4 Scifres Cleanroom Bay (laminar hoods, benches & bio-nano glove box)
            ("int_08_cleanroom_white_bay.png",        ( -4.5,  3.8,  1.75), (-22.0, -14.0, 1.55), 22.0),
            # 9. Inside 160-Seat Tiered Seminar Auditorium (BRK 1001)
            ("int_09_auditorium_brk1001.png",         ( 26.2, -18.5, 2.95), ( 34.7, -36.5, 1.85), 21.0),
            # 10. Inside F1 East Optics & Bio-Nano Research Lab (laser table, epoxy benches, fume hoods, exterior windows!)
            ("int_10_optics_research_lab.png",        ( 28.0,  -1.5, 1.75), ( 43.0, -9.5,  1.45), 22.0),
            # 11. Inside NE Conference Room (walnut table, chairs, splayed exterior ribbon glazing!)
            ("int_11_conference_office_suite.png",    ( 26.8,  32.8, 1.70), ( 32.5, 38.5,  1.45), 22.0),
            # 12. Inside F1 ADA Multi-Stall Restroom (slate partitions, porcelain fixtures, vanity & mirror)
            ("int_12_ada_restroom.png",               ( 20.8,  23.2, 1.65), ( 20.4, 30.8,  1.35), 20.0),
            # 13. Inside F3 Cleanroom Air-Filtration Mechanical AHU Plant
            ("int_13_f3_ahu_mechanical_gallery.png",  (-26.0,   2.8, 10.45),( 10.0, -10.5, 10.25), 21.0),
        ]
        for fn, p, t, l in int_shots:
            outp = os.path.join(INT_DIR, fn)
            shoot(outp, p, t, lens=l, elev=36.0, rot=40.0, strength=0.16, exp=0.0)
            int_paths.append(os.path.relpath(outp, ROOT_DIR))
            print(f"  [INT] {fn} done", flush=True)
    else:
        int_paths = sorted(os.path.relpath(os.path.join(INT_DIR, fn), ROOT_DIR) for fn in os.listdir(INT_DIR) if fn.endswith(".png"))

    report["renders_exterior"] = ext_paths
    report["renders_interior"] = int_paths
    meta_path = os.path.join(REV_DIR, "metadata.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"[DONE BRK r01] Wrote {meta_path} ({len(ext_paths)} ext + {len(int_paths)} int renders)", flush=True)


if __name__ == "__main__":
    sc, rep = run_audit()
    if "--audit-only" in sys.argv:
        meta_path = os.path.join(REV_DIR, "metadata.json")
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=2)
    else:
        do_ext = "--int-only" not in sys.argv
        do_int = "--ext-only" not in sys.argv
        resume = "--resume" in sys.argv
        render_all(sc, rep, do_ext=do_ext, do_int=do_int, resume=resume)
