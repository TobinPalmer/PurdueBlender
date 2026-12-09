import argparse, hashlib, json, math, os, sys
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BID = "massing_house_1089876362_14ecd2c"
ROOT_DIR = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
BLEND_PATH = os.path.join(ROOT_DIR, "modular", "buildings", f"{BID}.blend")
SRC_DIR = os.path.join(ROOT_DIR, "audit", BID, "second_pass", "sources")

with open(os.path.join(SRC_DIR, "kdr_fid801_frame.json")) as _f:
    _G = json.load(_f)
CX, CY = _G["cx"], _G["cy"]
UX, UY = _G["ux"], _G["uy"]
VX, VY = _G["vx"], _G["vy"]
RING_XY = _G["ring_xy"]

def uvz_to_world(u, v, z):
    return Vector((CX + u * UX + v * VX, CY + u * UY + v * VY, z))

def world_to_uv(x, y):
    dx, dy = x - CX, y - CY
    return (dx * UX + dy * UY, dx * VX + dy * VY)

def _poly_clip_2d(subj, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
    def isect(p1, p2, a, b):
        dc = (a[0] - b[0], a[1] - b[1])
        dp = (p1[0] - p2[0], p1[1] - p2[1])
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        denom = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(denom) < 1e-12:
            return p2
        return ((n1 * dp[0] - n2 * dc[0]) / denom, (n1 * dp[1] - n2 * dc[1]) / denom)
    out = list(subj)
    for i in range(len(clip)):
        if not out:
            return []
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp = out
        out = []
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(isect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(isect(s, e, a, b))
            s = e
    return out

def _poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return abs(a) * 0.5

def run_audit(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)

    h = hashlib.sha256()
    with open(BLEND_PATH, "rb") as f:
        while True:
            b = f.read(65536)
            if not b: break
            h.update(b)
    sha = h.hexdigest()

    scn = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{BID}")
    col_objs = set(col.objects) if col else set()
    all_objs = set(bpy.data.objects)
    leaked = [o.name for o in all_objs - col_objs]
    cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [o.name for o in bpy.data.objects if o.type == "FONT"]
    lights = [o for o in col_objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if (o.visible_camera or o.visible_glossy or o.visible_transmission)]
    packed = sum(1 for im in bpy.data.images if im.packed_file is not None)
    unpacked = [im.name for im in bpy.data.images if im.packed_file is None and im.source == "FILE"]
    ext_libs = len(bpy.data.libraries)

    # Bounds & GIS 20-vertex check
    wmin = [1e9, 1e9, 1e9]; wmax = [-1e9, -1e9, -1e9]
    base_pts_xy = []
    meshes = [o for o in col_objs if o.type == "MESH"]
    total_verts = 0; total_faces = 0
    for o in meshes:
        mw = o.matrix_world
        me = o.data
        total_verts += len(me.vertices); total_faces += len(me.polygons)
        for v in me.vertices:
            p = mw @ v.co
            for k in range(3):
                if p[k] < wmin[k]: wmin[k] = p[k]
                if p[k] > wmax[k]: wmax[k] = p[k]
            if -0.05 <= p.z <= 0.15:
                base_pts_xy.append((p.x, p.y))

    gis_errs = []
    for gx, gy in RING_XY:
        d = min(math.hypot(gx - bx, gy - by) for bx, by in base_pts_xy) if base_pts_xy else 999.0
        gis_errs.append(d)
    max_gis_err = max(gis_errs) if gis_errs else 999.0

    # Strict 2D-clipped SAT coplanar overlap checker across all meshes
    faces_data = []
    for o in meshes:
        mw = o.matrix_world
        me = o.data
        mats = [m.name if m else "NONE" for m in me.materials]
        for poly in me.polygons:
            if poly.area < 1e-4:
                continue
            pts = [mw @ me.vertices[vi].co for vi in poly.vertices]
            n = (mw.to_3x3() @ poly.normal).normalized()
            c = mw @ poly.center
            mname = mats[poly.material_index] if poly.material_index < len(mats) else "NONE"
            # Canonical plane key (normal rounded to 2 dec, d rounded to 2mm)
            cn = n if (n.x > 1e-3 or (abs(n.x) <= 1e-3 and n.y > 1e-3) or (abs(n.x) <= 1e-3 and abs(n.y) <= 1e-3 and n.z > 0)) else -n
            d = cn.dot(c)
            bmin = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            bmax = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            faces_data.append((o.name, mname, cn, d, pts, bmin, bmax, c, n))

    buckets = {}
    for idx, fd in enumerate(faces_data):
        cn, d = fd[2], fd[3]
        key = (round(cn.x, 2), round(cn.y, 2), round(cn.z, 2), round(d * 200.0))
        buckets.setdefault(key, []).append(idx)

    diff_ov = []; same_ov = []
    for key, idxs in buckets.items():
        if len(idxs) < 2:
            continue
        cn = faces_data[idxs[0]][2]
        ref = Vector((0, 0, 1)) if abs(cn.z) < 0.9 else Vector((1, 0, 0))
        ax1 = cn.cross(ref).normalized()
        ax2 = cn.cross(ax1).normalized()
        proj = {}
        for i in idxs:
            pts2 = [(p.dot(ax1), p.dot(ax2)) for p in faces_data[i][4]]
            ar = 0.0
            for k in range(len(pts2)):
                x1, y1 = pts2[k]; x2, y2 = pts2[(k + 1) % len(pts2)]
                ar += x1 * y2 - x2 * y1
            if ar < 0:
                pts2 = list(reversed(pts2))
            proj[i] = pts2
        for a_i in range(len(idxs)):
            i = idxs[a_i]
            o1, m1, cn1, d1, _, mn1, mx1, c1, n1 = faces_data[i]
            for b_i in range(a_i + 1, len(idxs)):
                j = idxs[b_i]
                o2, m2, cn2, d2, _, mn2, mx2, c2, n2 = faces_data[j]
                if n1.dot(n2) < 0.95:
                    continue
                if abs(d1 - d2) > 0.0025:
                    continue
                if (mx1.x < mn2.x - 1e-4 or mx2.x < mn1.x - 1e-4 or
                    mx1.y < mn2.y - 1e-4 or mx2.y < mn1.y - 1e-4 or
                    mx1.z < mn2.z - 1e-4 or mx2.z < mn1.z - 1e-4):
                    continue
                inter = _poly_clip_2d(proj[i], proj[j])
                area = _poly_area_2d(inter)
                if area > 0.002:
                    uvc = world_to_uv(c1.x, c1.y)
                    uvc2 = world_to_uv(c2.x, c2.y)
                    rec = f"{o1}[{m1}] vs {o2}[{m2}] area={area:.4f} n=({cn1.x:.2f},{cn1.y:.2f},{cn1.z:.2f}) uv1=({uvc[0]:.2f},{uvc[1]:.2f},{c1.z:.2f}) uv2=({uvc2[0]:.2f},{uvc2[1]:.2f},{c2.z:.2f})"
                    if m1 != m2:
                        diff_ov.append(rec)
                    else:
                        same_ov.append(rec)

    # Strict Blocked Exterior Glazing Check via BVH raycast!
    bm_solid = bmesh.new()
    glass_faces = []
    for o in meshes:
        mw = o.matrix_world
        me = o.data
        mats = [m.name if m else "" for m in me.materials]
        is_glz_obj = ("Glazing" in o.name)
        if not is_glz_obj:
            bm_tmp = bmesh.new()
            bm_tmp.from_mesh(me)
            bmesh.ops.transform(bm_tmp, matrix=mw, verts=bm_tmp.verts)
            # Copy solid faces into bm_solid
            vmap = [bm_solid.verts.new(v.co) for v in bm_tmp.verts]
            for f in bm_tmp.faces:
                try:
                    bm_solid.faces.new([vmap[v.index] for v in f.verts])
                except ValueError:
                    pass
            bm_tmp.free()
        else:
            for poly in me.polygons:
                c = mw @ poly.center
                n = (mw.to_3x3() @ poly.normal).normalized()
                glass_faces.append((o.name, c, n))
    bvh = BVHTree.FromBMesh(bm_solid)
    bm_solid.free()

    blocked = []
    for onm, c, n in glass_faces:
        # Check slightly inside (0.28m) and slightly outside (0.22m) along normal for solid masonry blocking the pane!
        hit_o, _, _, dist_o = bvh.ray_cast(c + n * 0.02, n, 0.25)
        hit_i, _, _, dist_i = bvh.ray_cast(c - n * 0.02, -n, 0.25)
        if hit_o is not None or hit_i is not None:
            uvc = world_to_uv(c.x, c.y)
            blocked.append(f"{onm} uv=({uvc[0]:.2f},{uvc[1]:.2f},{c.z:.2f}) out={dist_o} in={dist_i}")

    res = {
        "sha256": sha,
        "bytes": os.path.getsize(BLEND_PATH),
        "scene": scn.name,
        "collection": col.name if col else None,
        "objects_in_collection": len(col_objs),
        "meshes": len(meshes),
        "total_verts": total_verts,
        "total_faces": total_faces,
        "lights": len(lights),
        "bad_visible_lights": bad_lights,
        "leaked_objects": leaked,
        "cameras": cameras,
        "fonts": fonts,
        "packed_images": packed,
        "unpacked_images": len(unpacked),
        "external_libs": ext_libs,
        "gis_fid801_max_err_m": round(max_gis_err, 5),
        "bounds_world_min": [round(v, 4) for v in wmin],
        "bounds_world_max": [round(v, 4) for v in wmax],
        "size_m": [round(wmax[k] - wmin[k], 4) for k in range(3)],
        "diff_mat_coplanar_overlaps": len(diff_ov),
        "same_mat_coplanar_overlaps": len(same_ov),
        "diff_samples": diff_ov[:15],
        "same_samples": same_ov[:15],
        "glass_faces_checked": len(glass_faces),
        "blocked_glass_count": len(blocked),
        "blocked_samples": blocked[:15],
    }
    res["PASS_ALL"] = (
        res["scene"] == f"Building_{BID}"
        and res["collection"] == f"Asset_{BID}"
        and len(bad_lights) == 0
        and len(leaked) == 0
        and len(cameras) == 0
        and len(fonts) == 0
        and len(unpacked) == 0
        and ext_libs == 0
        and len(diff_ov) == 0
        and len(same_ov) == 0
        and len(blocked) == 0
    )
    out_json = os.path.join(out_dir, "fresh_open_check.json")
    with open(out_json, "w") as f:
        json.dump(res, f, indent=2)
    print(json.dumps(res, indent=2))

def _setup_render_scene(is_ext=True):
    scn = bpy.context.scene
    scn.render.engine = "CYCLES"
    scn.cycles.device = "CPU"
    scn.cycles.use_denoising = True
    scn.cycles.samples = 48 if is_ext else 56
    scn.cycles.max_bounces = 8
    scn.cycles.diffuse_bounces = 4
    scn.cycles.glossy_bounces = 4
    scn.cycles.transparent_max_bounces = 8
    scn.render.resolution_x = 1280
    scn.render.resolution_y = 800
    scn.render.image_settings.file_format = "PNG"
    scn.view_settings.view_transform = "AgX"
    scn.view_settings.exposure = -0.35 if is_ext else 0.15

    # Clean Multiple-Scattering daylight sky (properly exposed for rich limestone/dark-timber contrast!)
    w = bpy.data.worlds.new("AuditWorld")
    scn.world = w
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(235.0)  # Warm afternoon sun illuminating West front & South!
    bg.inputs["Strength"].default_value = 0.095 if is_ext else 0.075
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Seamless 4,000m green turf horizon catch plane at Z = -0.025m (no blue-sky horizon gap in aerials!)
    bm = bmesh.new()
    s = 2000.0
    vs = [bm.verts.new(uvz_to_world(u, v, -0.025)) for u, v in [(-s, -s), (s, -s), (s, s), (-s, s)]]
    bm.faces.new(vs)
    me = bpy.data.meshes.new("_AuditGround")
    bm.to_mesh(me); bm.free()
    gm = bpy.data.materials.new("_AuditGrass")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.075, 0.145, 0.048, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    go = bpy.data.objects.new("_AuditGround", me)
    scn.collection.objects.link(go)

    cam_d = bpy.data.cameras.new("_AuditCam")
    cam = bpy.data.objects.new("_AuditCam", cam_d)
    scn.collection.objects.link(cam)
    scn.camera = cam
    return cam

def _aim_cam(cam, pos_uvz, tgt_uvz, lens=28.0):
    p = uvz_to_world(*pos_uvz)
    t = uvz_to_world(*tgt_uvz)
    cam.location = p
    cam.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.clip_start = 0.05
    cam.data.clip_end = 5000.0

def _cutaway_hide(z_cut):
    """Clip geometry cleanly at z_cut for crisp cutaway floorplan renders (in-memory only, never saved!)."""
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name.startswith("_Audit"):
            continue
        me = o.data
        bm = bmesh.new(); bm.from_mesh(me)
        # Hide polygons whose centroid Z >= z_cut
        to_del = [f for f in bm.faces if f.calc_center_median().z >= z_cut]
        if to_del:
            bmesh.ops.delete(bm, geom=to_del, context="FACES")
            bm.to_mesh(me)
        bm.free()

# 25 comprehensive shots: 10 Exterior + 12 Interior + 3 Cutaways
SHOTS = [
    # Batch 0: Exterior West/SW/NW heroes + South/North (7 shots)
    ("ext_01_west_front_hero.png",     "ext", (-36.5,   0.0,  5.5), ( 0.0,  0.0, 4.9), 36.0),
    ("ext_02_sw_oblique_photo.png",    "ext", (-30.0, -23.0,  5.0), ( 0.0, -0.5, 4.8), 34.0),
    ("ext_03_nw_oblique_gable.png",    "ext", (-27.0,  26.0,  5.4), ( 0.0,  2.5, 4.8), 34.0),
    ("ext_04_west_terrace_entry.png",  "ext", (-16.0,  -3.5,  2.2), (-5.8, -2.0, 2.5), 32.0),
    ("ext_05_nw_turret_kdr_close.png", "ext", (-15.0,   9.5,  3.2), (-5.8,  8.2, 3.8), 36.0),
    ("ext_06_south_wing_elev.png",     "ext", ( -2.0, -30.0,  5.0), ( 0.0, -5.0, 4.6), 34.0),
    ("ext_07_north_double_gable.png",  "ext", (  1.5,  30.0,  5.2), ( 0.5,  7.0, 4.8), 34.0),
    # Batch 1: Exterior East/SE/NE + Aerial Roof + Top Plan (4 shots) + F1 Interior (3 shots)
    ("ext_08_east_rear_elev.png",      "ext", ( 38.0,   0.0,  5.5), ( 0.5,  0.0, 4.8), 34.0),
    ("ext_09_ne_aerial_iso.png",       "ext", ( 24.0,  26.0, 18.0), ( 0.0,  0.5, 4.5), 32.0),
    ("ext_10_sw_aerial_roof.png",      "ext", (-26.0, -24.0, 18.5), ( 0.0,  0.5, 4.5), 32.0),
    ("ext_11_top_plan_aerial.png",     "ext", (  0.0,   0.0, 64.0), ( 0.0,  0.01, 4.0), 34.0),
    ("int_01_f1_grand_foyer.png",      "int", ( -4.2,  -8.4,  1.65), ( 1.2, -6.2, 1.50), 21.0),
    ("int_02_f1_great_room_fire.png",  "int", ( -4.6,  -3.6,  1.60), ( 0.1,  0.5, 1.45), 21.0),
    ("int_03_f1_great_room_piano.png", "int", ( -0.4,  -3.2,  1.60), (-3.2,  2.8, 1.35), 21.0),
    # Batch 2: F1 Library, Dining, Kitchen, Billiards + F2 Hallway, Bedroom Suites (6 shots)
    ("int_04_f1_south_library.png",    "int", ( -2.9, -12.6,  1.60), ( 0.5, -10.6, 1.30), 20.0),
    ("int_05_f1_dining_hall.png",      "int", (  5.3,  -4.2,  1.65), ( 2.2,  1.2, 1.35), 21.0),
    ("int_06_f1_commercial_kitchen.png","int",(  5.4,   6.3,  1.65), ( 2.0, 10.6, 1.30), 21.0),
    ("int_07_f1_nw_billiards.png",     "int", (  0.1,   6.2,  1.65), (-3.8,  8.6, 1.25), 21.0),
    ("int_08_f2_bedroom_suite_wc.png", "int", ( -1.2,   1.0,  5.20), (-3.9,  3.8, 4.85), 20.0),
    ("int_09_f2_exec_office.png",      "int", ( -1.5,  12.1,  5.10), ( 1.4, 12.4, 4.75), 20.0),
    # Batch 3: F2 Bathroom, F2 NW Suite, F3 Cold Dorm + 3 Floorplan Cutaways (6 shots)
    ("int_10_f2_communal_bath.png",    "int", (  2.7,   5.3,  5.20), ( 3.1,  2.1, 4.65), 20.0),
    ("int_11_f2_nw_turret_suite.png",  "int", ( -1.3,   6.4,  5.20), (-4.2,  9.2, 4.80), 20.0),
    ("int_12_f3_attic_cold_dorm.png",  "int", (  0.6,  -4.8,  8.40), ( 0.6,  4.0, 7.95), 20.0),
    ("plan_01_f1_cutaway_iso.png",     "cut1",(-18.0, -18.0, 21.0), ( 0.0,  0.0, 1.5), 34.0),
    ("plan_02_f2_cutaway_iso.png",     "cut2",(-18.0, -18.0, 24.0), ( 0.0,  0.0, 4.8), 34.0),
    ("plan_03_f3_cutaway_iso.png",     "cut3",(-18.0, -18.0, 26.0), ( 0.0,  0.0, 7.8), 34.0),
]

BATCH_SLICES = [(0, 7), (7, 14), (14, 20), (20, 26)]

def render_batch(batch_idx, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    a, b = BATCH_SLICES[batch_idx]
    for fn, mode, pos, tgt, lens in SHOTS[a:b]:
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        is_ext = (mode == "ext" or mode.startswith("cut"))
        cam = _setup_render_scene(is_ext=is_ext)
        if mode == "cut1": _cutaway_hide(3.20)
        elif mode == "cut2": _cutaway_hide(6.55)
        elif mode == "cut3": _cutaway_hide(9.50)
        _aim_cam(cam, pos, tgt, lens=lens)
        out_png = os.path.join(out_dir, fn)
        bpy.context.scene.render.filepath = out_png
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {fn}")

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--audit", action="store_true")
    ap.add_argument("--batch", type=int, default=-1)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    if args.audit:
        run_audit(args.out)
    elif args.batch >= 0:
        render_batch(args.batch, args.out)
