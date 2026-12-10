import os, sys, math, json, hashlib, argparse
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
BID = "biochemistry_building"
BLEND_PATH = os.path.join(ROOT_WIN, "modular", "buildings", f"{BID}.blend")
SCRIPTS_DIR = os.path.join(ROOT_WIN, "audit", BID, "second_pass", "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)
from bchm_common import B_FRM, Z_BASE, Z_L2, Z_L3

def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--skip-audit", action="store_true")
    ap.add_argument("--only", default="")
    return ap.parse_args(argv)

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()

def _mesh_components_obb(obj):
    """Extract per-primitive welded solid boxes/cylinders for exact 3D rotated-B_FRM OBB SAT overlap check."""
    me = obj.data; bm = bmesh.new(); bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    visited = set(); comps = []
    ux, uy = B_FRM.ux, B_FRM.uy; vx, vy = B_FRM.vx, B_FRM.vy
    for v in bm.verts:
        if v.index in visited: continue
        stack = [v]; visited.add(v.index); cverts = []
        while stack:
            cur = stack.pop(); cverts.append(cur.co)
            for e in cur.link_edges:
                nb = e.other_vert(cur)
                if nb.index not in visited:
                    visited.add(nb.index); stack.append(nb)
        if len(cverts) < 8: continue
        ss = [p.x * ux + p.y * uy for p in cverts]
        dd = [p.x * vx + p.y * vy for p in cverts]
        zz = [p.z for p in cverts]
        comps.append((min(ss), max(ss), min(dd), max(dd), min(zz), max(zz)))
    bm.free()
    return comps

def run_fresh_audit(out_dir):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    res = {
        "building_id": BID,
        "blend_path": BLEND_PATH,
        "blend_size_bytes": os.path.getsize(BLEND_PATH),
        "blend_sha256": sha256_file(BLEND_PATH),
        "scenes": [s.name for s in bpy.data.scenes],
        "collections": [c.name for c in bpy.data.collections],
    }
    scene = bpy.data.scenes.get("Scene")
    col = bpy.data.collections.get(f"Asset_{BID}")
    root = bpy.data.objects.get(f"AssetRoot_{BID}")
    res["exact_scene"] = (scene is not None and len(bpy.data.scenes) == 1)
    res["exact_collection"] = (col is not None and len(bpy.data.collections) == 1)
    res["exact_root_at_origin"] = (root is not None and root.location.length < 1e-5)

    # Leaked objects / cameras / fonts / libraries
    col_objs = set(col.objects) if col else set()
    stray = [o.name for o in bpy.data.objects if o not in col_objs]
    res["stray_objects"] = stray
    res["cameras_count"] = len(bpy.data.cameras)
    res["fonts_count"] = len(bpy.data.fonts)
    res["libraries_count"] = len(bpy.data.libraries)

    # Images packed check
    unpacked = [im.name for im in bpy.data.images if im.packed_file is None]
    res["images_total"] = len(bpy.data.images)
    res["images_unpacked"] = unpacked

    # Lights check (must be native AREA and completely invisible to camera/glossy/transmission/shadow)
    lights = [o for o in col_objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if o.data.type != "AREA" or o.visible_camera or o.visible_glossy or o.visible_transmission or o.visible_shadow]
    res["lights_total"] = len(lights)
    res["bad_lights"] = bad_lights

    # Mesh stats, NaNs & bounds
    meshes = [o for o in col_objs if o.type == "MESH"]
    mn = [1e9, 1e9, 1e9]; mx = [-1e9, -1e9, -1e9]; n_verts = 0; n_faces = 0; n_nan = 0
    for o in meshes:
        mw = o.matrix_world
        n_verts += len(o.data.vertices); n_faces += len(o.data.polygons)
        for v in o.data.vertices:
            p = mw @ v.co
            if any(math.isnan(c) or math.isinf(c) for c in p): n_nan += 1
            for i in range(3):
                mn[i] = min(mn[i], p[i]); mx[i] = max(mx[i], p[i])
    res["mesh_count"] = len(meshes)
    res["verts"] = n_verts; res["faces"] = n_faces; res["nan_verts"] = n_nan
    res["bounds_min"] = [round(c, 3) for c in mn]
    res["bounds_max"] = [round(c, 3) for c in mx]

    # 3D SAT overlap check across interior furniture & structure components (tol=0.015m)
    furn = bpy.data.objects.get("BCHM_Interior_Furniture")
    struct = bpy.data.objects.get("BCHM_Interior_Structure")
    f_comps = _mesh_components_obb(furn) if furn else []
    s_comps = _mesh_components_obb(struct) if struct else []
    tol = 0.015
    intra_ov = 0; inter_ov = 0
    for i in range(len(f_comps)):
        a = f_comps[i]
        for j in range(i + 1, len(f_comps)):
            b = f_comps[j]
            if (min(a[1],b[1])-max(a[0],b[0]) > tol and
                min(a[3],b[3])-max(a[2],b[2]) > tol and
                min(a[5],b[5])-max(a[4],b[4]) > tol):
                intra_ov += 1
        for b in s_comps:
            if (min(a[1],b[1])-max(a[0],b[0]) > tol and
                min(a[3],b[3])-max(a[2],b[2]) > tol and
                min(a[5],b[5])-max(a[4],b[4]) > tol):
                inter_ov += 1
    res["furniture_components"] = len(f_comps)
    res["structure_components"] = len(s_comps)
    res["sat_intra_overlaps"] = intra_ov
    res["sat_inter_overlaps"] = inter_ov

    # Bi-directional exterior glazing blockage check (raycast 0.25m outward & inward from every exterior glass quad!)
    shell = bpy.data.objects.get("BCHM_Exterior_Shell")
    glass_total = 0; glass_blocked = 0; blocked_pts = []
    if shell:
        # Build combined BVH of all non-glass opaque faces across all 4 meshes
        bm_op = bmesh.new()
        for o in meshes:
            me = o.data; mats = me.materials
            g_idxs = {i for i, m in enumerate(mats) if m and ("Glass" in m.name or "Foliage" in m.name)}
            bm_t = bmesh.new(); bm_t.from_mesh(me)
            for f in list(bm_t.faces):
                if f.material_index in g_idxs:
                    bm_t.faces.remove(f)
            bmesh.ops.transform(bm_t, matrix=o.matrix_world, verts=bm_t.verts)
            me_t = bpy.data.meshes.new("_tmp_op"); bm_t.to_mesh(me_t); bm_t.free()
            bm_op.from_mesh(me_t); bpy.data.meshes.remove(me_t)
        bvh = BVHTree.FromBMesh(bm_op); bm_op.free()
        g_idxs = {i for i, m in enumerate(shell.data.materials) if m and "Glass" in m.name}
        for p in shell.data.polygons:
            if p.material_index not in g_idxs or p.area < 0.15: continue
            glass_total += 1
            c = shell.matrix_world @ p.center
            n = (shell.matrix_world.to_3x3() @ p.normal).normalized()
            hit1 = bvh.ray_cast(c + n * 0.08, n, 0.35)
            hit2 = bvh.ray_cast(c - n * 0.08, -n, 0.35)
            if hit1[0] is not None or hit2[0] is not None:
                glass_blocked += 1
                if len(blocked_pts) < 10:
                    blocked_pts.append([round(c.x, 2), round(c.y, 2), round(c.z, 2)])
    res["exterior_glazing_total"] = glass_total
    res["exterior_glazing_blocked"] = glass_blocked
    res["exterior_glazing_blocked_samples"] = blocked_pts

    res["PASS_ALL"] = (
        res["exact_scene"] and res["exact_collection"] and res["exact_root_at_origin"]
        and len(stray) == 0 and res["cameras_count"] == 0 and res["fonts_count"] == 0
        and res["libraries_count"] == 0 and len(unpacked) == 0 and res["images_total"] == 22
        and len(bad_lights) == 0 and n_nan == 0 and glass_blocked == 0
        and intra_ov == 0 and inter_ov == 0
    )
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "fresh_open_check.json"), "w") as f:
        json.dump(res, f, indent=2)
    print(f"AUDIT PASS_ALL={res['PASS_ALL']} | verts={n_verts} faces={n_faces} imgs={res['images_total']} "
          f"lights={len(lights)}/{len(bad_lights)}bad | sat={intra_ov}/{inter_ov} | glass_blk={glass_blocked}/{glass_total}")
    return res

def setup_cycles_world(scene, preview=False, is_interior=False):
    scene.render.engine = "CYCLES"
    # Auto-enable OPTIX / CUDA GPU when available (massive 6x speedup!), clean CPU fallback otherwise
    prefs = bpy.context.preferences.addons["cycles"].preferences
    gpu_ok = False
    for btype in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = btype
            prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == btype]
            if devs:
                for d in prefs.devices:
                    d.use = (d.type == btype)
                scene.cycles.device = "GPU"
                gpu_ok = True
                break
        except Exception:
            pass
    if not gpu_ok:
        scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    scene.cycles.samples = 16 if preview else 56
    scene.cycles.max_bounces = 6 if preview else 8
    scene.render.resolution_x = 640 if preview else 1280
    scene.render.resolution_y = 400 if preview else 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = 0.25 if is_interior else 0.0

    w = bpy.data.worlds.new("ReviewWorld")
    scene.world = w; w.use_nodes = True
    nt = w.node_tree; nodes = nt.nodes; links = nt.links; nodes.clear()
    out = nodes.new("ShaderNodeOutputWorld")
    bg = nodes.new("ShaderNodeBackground")
    sky = nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(132.0)  # Crisp SE afternoon sun illuminating East & South hero porticos!
    bg.inputs["Strength"].default_value = 0.15
    links.new(sky.outputs["Color"], bg.inputs["Color"])
    links.new(bg.outputs["Background"], out.inputs["Surface"])

def add_review_ground(scene):
    """Temporary 2400m x 2400m lush campus lawn plane (never saved into .blend!) eliminating any horizon strip."""
    me = bpy.data.meshes.new("_ReviewGround")
    bm = bmesh.new()
    s = 1200.0
    vs = [bm.verts.new(v) for v in ((-s,-s,-0.04),(s,-s,-0.04),(s,s,-0.04),(-s,s,-0.04))]
    bm.faces.new(vs); bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new("_ReviewGrass"); m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.075, 0.145, 0.042, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(m)
    obj = bpy.data.objects.new("_ReviewGround", me)
    scene.collection.objects.link(obj)
    return obj

def place_camera(scene, name, loc_b, tgt_b, lens=28.0):
    cam_d = bpy.data.cameras.new(name); cam_d.lens = lens; cam_d.clip_end = 1000.0
    cam = bpy.data.objects.new(name, cam_d)
    p = Vector(B_FRM.pt(*loc_b)); t = Vector(B_FRM.pt(*tgt_b))
    cam.location = p
    cam.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam

def bisect_cutaway(z_cut):
    """Temporarily bisect all building meshes cleanly at Z=z_cut for dollhouse floor-plan cutaways."""
    for o in list(bpy.data.objects):
        if o.type != "MESH" or o.name.startswith("_Review"): continue
        bm = bmesh.new(); bm.from_mesh(o.data)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
        bm.to_mesh(o.data); bm.free(); o.data.update()

def get_views():
    # 11 Exterior + 12 Interior + 3 Cutaway Plan views (all coordinates in B_FRM!)
    ext = [
        ("ext_01_se_hero",         (56, -42, 18),    (4, 2, 9),      32),
        ("ext_02_east_portico",    (46, 7.2, 6.2),   (22.5, 7.2, 7.8), 32),
        ("ext_03_south_portico",   (5.1, -50, 7.0),  (5.1, -24, 7.2), 34),
        ("ext_04_sw_1981_hero",    (-58, -48, 16),   (-14, -14, 8),   30),
        ("ext_05_ne_state_st",     (46, 56, 15),     (8, 16, 9),      32),
        ("ext_06_nw_annex",        (-32, 54, 12),    (-2, 22, 6),     32),
        ("ext_07_west_1981",       (-68, -8, 13),    (-26, -12, 8),   34),
        ("ext_08_aerial_se",       (66, -64, 58),    (-6, 4, 8),      30),
        ("ext_09_aerial_nw",       (-62, 58, 52),    (-2, 4, 8),      32),
        ("ext_10_cupola_close",    (36, -6, 19),     (12.9, 7.2, 19.5), 42),
        ("ext_11_patio_detail",    (22, -39, 3.2),   (6.0, -25.5, 4.2), 32),
    ]
    intr = [
        ("int_01_east_lobby",      (21.4, 4.2, Z_BASE+1.65),   (11.0, 10.2, Z_BASE+1.55), 24),
        ("int_02_lobby_plaque",    (14.8, 10.6, Z_BASE+1.68),  (10.3, 10.6, Z_BASE+1.75), 32),
        ("int_03_stairwell",       (12.2, 13.8, Z_BASE+1.55),  (5.8, 15.6, Z_BASE+2.50),  24),
        ("int_04_rm120_office",    (2.5, -21.0, Z_BASE+1.65),  (8.0, -14.5, Z_BASE+1.45), 24),
        ("int_05_rm120_conf",      (15.0, -21.2, Z_BASE+1.65), (18.2, -15.2, Z_BASE+1.35), 24),
        ("int_06_auditorium",      (-16.2, -5.2, Z_BASE+2.75), (-34.5, -12.0, Z_BASE+2.00), 24),
        ("int_07_core_coldroom",   (20.0, 22.8, Z_BASE+1.65),  (13.2, 29.2, Z_BASE+1.45), 24),
        ("int_08_restroom_1f",     (9.6, 5.2, Z_BASE+1.60),    (6.0, 8.2, Z_BASE+1.35),   22),
        ("int_09_wet_lab_2f",      (21.2, 35.0, Z_L2+1.68),    (13.4, 23.0, Z_L2+1.40),   24),
        ("int_10_library_2f",      (-10.2, -21.2, Z_L2+1.68),  (5.5, -16.2, Z_L2+1.45),   24),
        ("int_11_mass_spec_2f",    (-16.2, -21.5, Z_L2+1.70),  (-29.0, -9.5, Z_L2+1.35),  24),
        ("int_12_boardroom_3f",    (20.4, -20.8, Z_L3+1.55),   (6.5, -16.8, Z_L3+1.35),   24),
    ]
    plans = [
        ("plan_01_l1_cutaway",     (12, -58, 66),    (-7, 4, Z_BASE), 28, Z_BASE + 1.95),
        ("plan_02_l2_cutaway",     (12, -58, 68),    (-7, 4, Z_L2),   28, Z_L2 + 1.95),
        ("plan_03_l3_cutaway",     (12, -58, 70),    (-7, 4, Z_L3),   28, Z_L3 + 1.85),
    ]
    return ext, intr, plans

def render_selected(out_dir, preview=False, only_set=None):
    ext, intr, plans = get_views()
    os.makedirs(out_dir, exist_ok=True)
    # 1. Exterior & Interior renders (fresh load of untouched .blend!)
    need_std = [v for v in ext + intr if (not only_set or v[0] in only_set)]
    if need_std:
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        scene = bpy.context.scene
        add_review_ground(scene)
        for name, loc, tgt, lens in need_std:
            is_int = name.startswith("int_")
            setup_cycles_world(scene, preview=preview, is_interior=is_int)
            cam = place_camera(scene, f"_Cam_{name}", loc, tgt, lens=lens)
            scene.render.filepath = os.path.join(out_dir, f"{name}.png")
            bpy.ops.render.render(write_still=True)
            bpy.data.objects.remove(cam, do_unlink=True)
            print(f"RENDERED {name}.png")
    # 2. Cutaway Floor-Plan renders (each reloads fresh .blend and bisects cleanly!)
    for name, loc, tgt, lens, zcut in plans:
        if only_set and name not in only_set: continue
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        scene = bpy.context.scene
        add_review_ground(scene)
        bisect_cutaway(zcut)
        setup_cycles_world(scene, preview=preview, is_interior=False)
        cam = place_camera(scene, f"_Cam_{name}", loc, tgt, lens=lens)
        scene.render.filepath = os.path.join(out_dir, f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {name}.png")

def main():
    args = parse_args()
    if not args.skip_audit:
        run_fresh_audit(args.out_dir)
    if not args.audit_only:
        only_set = {s.strip() for s in args.only.split(",") if s.strip()} if args.only else None
        render_selected(args.out_dir, preview=args.preview, only_set=only_set)

if __name__ == "__main__":
    main()
