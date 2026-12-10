import os, sys, math, json, hashlib, argparse
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
BID = "life_science_plant_and_soils_laboratory"
BLEND_PATH = os.path.join(ROOT_WIN, "modular", "buildings", f"{BID}.blend")
MANIFEST_PATH = os.path.join(ROOT_WIN, "modular", "manifest.json")
SCRIPTS_DIR = os.path.join(ROOT_WIN, "audit", BID, "second_pass", "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)
from lsps_common import A_FRM, Z_B, Z_L1, Z_L2

# Physically attached campus complex links / legacy massing stubs that legitimately touch LSPS's GIS ring:
ATTACHED_IDS = {
    BID, "campus_site",
    "massing_life_science_plant_and_soils_laboratory_5963acd",           # own legacy massing stub
    "massing_house_587540581_cd4d006",                                    # own North bridge stub
    "lilly_hall_e7fc13e",                                                 # U-shaped Lilly Hall wrapping North/East
    "massing_life_science_ranges_greenhouse_and_service_building_c96231f",# attached South Life Science Ranges
    "massing_house_587549840_07f2e96",                                    # legacy South greenhouse stub
}

def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--only", default="")
    return ap.parse_args(argv)

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""): h.update(ch)
    return h.hexdigest()

def _mesh_components_obb(obj):
    me = obj.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    visited = set(); comps = []
    ux, uy = A_FRM.ux, A_FRM.uy; vx, vy = A_FRM.vx, A_FRM.vy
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

    col_objs = set(col.objects) if col else set()
    res["stray_objects"] = [o.name for o in bpy.data.objects if o not in col_objs]
    res["cameras_count"] = len(bpy.data.cameras)
    res["fonts_count"] = len(bpy.data.fonts)
    res["libraries_count"] = len(bpy.data.libraries)

    unpacked = [im.name for im in bpy.data.images if im.packed_file is None]
    res["images_total"] = len(bpy.data.images)
    res["images_unpacked"] = unpacked

    lights = [o for o in col_objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if o.data.type != "AREA" or o.visible_camera or o.visible_glossy or o.visible_transmission or o.visible_shadow]
    res["lights_total"] = len(lights)
    res["bad_lights"] = bad_lights

    meshes = [o for o in col_objs if o.type == "MESH"]
    mn = [1e9]*3; mx = [-1e9]*3; n_verts = 0; n_faces = 0; n_nan = 0
    for o in meshes:
        mw = o.matrix_world
        n_verts += len(o.data.vertices); n_faces += len(o.data.polygons)
        for v in o.data.vertices:
            p = mw @ v.co
            if any(math.isnan(c) or math.isinf(c) for c in p): n_nan += 1
            for i in range(3): mn[i] = min(mn[i], p[i]); mx[i] = max(mx[i], p[i])
    res["mesh_count"] = len(meshes)
    res["verts"] = n_verts; res["faces"] = n_faces; res["nan_verts"] = n_nan
    res["bounds_min"] = [round(c, 3) for c in mn]
    res["bounds_max"] = [round(c, 3) for c in mx]

    # Manifest separate neighbor collision check
    collisions = []
    if os.path.exists(MANIFEST_PATH):
        man = json.load(open(MANIFEST_PATH))
        me_entry = [a for a in man["assets"] if a["id"] == BID][0]
        ox, oy = me_entry["placement_origin_xy_m"]
        wx0, wx1 = ox + mn[0], ox + mx[0]; wy0, wy1 = oy + mn[1], oy + mx[1]
        for a in man["assets"]:
            if a["id"] in ATTACHED_IDS: continue
            bw = a.get("bounds_world_m")
            if not bw or len(bw) < 2: continue
            nx0, nx1 = bw[0]; ny0, ny1 = bw[1]
            if (min(wx1, nx1) - max(wx0, nx0) > 0.05) and (min(wy1, ny1) - max(wy0, ny0) > 0.05):
                collisions.append(a["id"])
    res["manifest_neighbor_collisions"] = collisions

    # Rotated A_FRM OBB 3D SAT overlap check (Furniture intra & Furniture vs Interior Shell)
    furn_obj = bpy.data.objects.get("LSPS_Int_Furn")
    shell_obj = bpy.data.objects.get("LSPS_Int_Shell")
    f_obbs = _mesh_components_obb(furn_obj) if furn_obj else []
    s_obbs = _mesh_components_obb(shell_obj) if shell_obj else []
    eps = 0.015; intra = 0; inter = 0
    for i in range(len(f_obbs)):
        a = f_obbs[i]
        for j in range(i + 1, len(f_obbs)):
            b = f_obbs[j]
            if (min(a[1], b[1]) - max(a[0], b[0]) > eps and
                min(a[3], b[3]) - max(a[2], b[2]) > eps and
                min(a[5], b[5]) - max(a[4], b[4]) > eps):
                intra += 1
        for b in s_obbs:
            if (min(a[1], b[1]) - max(a[0], b[0]) > eps and
                min(a[3], b[3]) - max(a[2], b[2]) > eps and
                min(a[5], b[5]) - max(a[4], b[4]) > eps):
                inter += 1
    res["furniture_components"] = len(f_obbs); res["structure_components"] = len(s_obbs)
    res["sat_intra_overlaps"] = intra; res["sat_inter_overlaps"] = inter

    # Bi-directional exterior glazing blocker check (outward & inward to 0.45m!)
    all_verts = []; all_tris = []; glass_faces = []
    for o in meshes:
        me = o.data; mw = o.matrix_world
        mats = [m.name if m else "" for m in me.materials]
        base = len(all_verts)
        for v in me.vertices: all_verts.append(mw @ v.co)
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else ""
            if "Glass" in mname:
                if o.name == "LSPS_Exterior":
                    c = mw @ p.center; n = (mw.to_3x3() @ p.normal).normalized()
                    glass_faces.append((c, n))
                continue
            vs = p.vertices
            for k in range(1, len(vs) - 1):
                all_tris.append((base + vs[0], base + vs[k], base + vs[k + 1]))
    bvh = BVHTree.FromPolygons(all_verts, all_tris)
    blocked = []
    for c, n in glass_faces:
        h1 = bvh.ray_cast(c + n * 0.03, n, 0.45)
        h2 = bvh.ray_cast(c - n * 0.03, -n, 0.45)
        if h1[0] is not None or h2[0] is not None:
            blocked.append([round(c.x, 2), round(c.y, 2), round(c.z, 2)])
    res["exterior_glazing_total"] = len(glass_faces)
    res["exterior_glazing_blocked"] = len(blocked)
    res["exterior_glazing_blocked_samples"] = blocked[:15]

    res["PASS_ALL"] = bool(
        res["exact_scene"] and res["exact_collection"] and res["exact_root_at_origin"]
        and not res["stray_objects"] and res["cameras_count"] == 0 and res["fonts_count"] == 0
        and res["libraries_count"] == 0 and not unpacked and not bad_lights and n_nan == 0
        and not collisions and intra == 0 and inter == 0 and len(blocked) == 0
    )
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "fresh_open_check.json"), "w") as f:
        json.dump(res, f, indent=2)
    print(f"AUDIT PASS_ALL={res['PASS_ALL']} | verts={n_verts} faces={n_faces} imgs={res['images_total']} "
          f"lights={res['lights_total']}/{len(bad_lights)}bad | nbr_col={len(collisions)} | "
          f"sat={intra}/{inter} | glass_blk={len(blocked)}/{len(glass_faces)}")
    return res

def setup_cycles(scene, preview=False, is_interior=False):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend; prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type != "CPU"]
            if gpus:
                for d in prefs.devices: d.use = (d.type != "CPU")
                scene.cycles.device = "GPU"; break
        except Exception: pass
    scene.cycles.use_denoising = True
    scene.cycles.samples = 22 if preview else (64 if is_interior else 52)
    scene.cycles.max_bounces = 8 if is_interior else 6
    scene.render.resolution_x = 640 if preview else 1280
    scene.render.resolution_y = 400 if preview else 800
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = 0.15 if is_interior else -0.25
    w = bpy.data.worlds.new("_ReviewWorld"); scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky"); sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(36.0); sky.sun_rotation = math.radians(228.0)
    bg.inputs["Strength"].default_value = 0.12 if is_interior else 0.16
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"]); nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

def add_review_ground(scene):
    me = bpy.data.meshes.new("_ReviewGround")
    me.from_pydata([(-220,-220,-0.025),(220,-220,-0.025),(220,220,-0.025),(-220,220,-0.025)], [], [(0,1,2,3)])
    m = bpy.data.materials.new("_ReviewGrass"); m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.22, 0.09, 1.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    me.materials.append(m)
    obj = bpy.data.objects.new("_ReviewGround", me); scene.collection.objects.link(obj)
    return obj

def place_camera(scene, name, loc_a, tgt_a, lens=28.0):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 1000.0
    cam = bpy.data.objects.new(name, cd)
    p = Vector(A_FRM.pt(*loc_a)); t = Vector(A_FRM.pt(*tgt_a))
    cam.location = p; cam.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam); scene.camera = cam
    return cam

def bisect_cutaway(z_cut, z_keep_min=None):
    for o in list(bpy.data.objects):
        if o.type != "MESH" or o.name.startswith("_Review"): continue
        bm = bmesh.new(); bm.from_mesh(o.data)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
        if z_keep_min is not None:
            geom2 = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom2, plane_co=(0, 0, z_keep_min), plane_no=(0, 0, -1), clear_outer=True)
        bm.to_mesh(o.data); bm.free(); o.data.update()

def get_views():
    ext = [
        ("ext_01_nw_hero",        (-58, 22, 10.5),     (-6, -4, 4.2),   32),
        ("ext_02_west_entry",     (-55, -4.5, 3.6),    (-30.8, -4.5, 4.0), 34),
        ("ext_03_sw_hero",        (-56, -34, 10.5),    (-6, -5, 4.2),   32),
        ("ext_04_south_ribbon",   (0, -56, 8.8),       (0, -12.9, 4.0), 26),
        ("ext_05_se_hero",        (58, -34, 10.5),     (8, -5, 4.2),    32),
        ("ext_06_east_service",   (56, -4.5, 4.2),     (31.0, -4.5, 4.0), 34),
        ("ext_07_ne_bridge",      (56, 32, 11.0),      (4, 2, 4.5),     32),
        ("ext_08_aerial_sw",      (-55, -48, 38),      (0, -4, 3.5),    30),
        ("ext_09_aerial_ne",      (55, 46, 38),        (0, -4, 3.5),    30),
        ("ext_10_west_portal_cu", (-42, -5.8, 2.2),    (-30.8, -5.8, 2.2), 34),
    ]
    intr = [
        ("int_01_west_lobby",       (-29.8, -4.2, 1.55),   (-23.2, -0.5, 1.35), 21),
        ("int_02_ppdl_rm101",       (-23.2, -11.8, 1.65),  (-16.5, -7.2, 1.15), 21),
        ("int_03_sample_dryers",    (-13.6, -8.55, 1.58),  (-5.8, -8.55, 1.15), 20),
        ("int_04_soil_grinders",    (7.2, -11.8, 1.65),    (16.5, -7.2, 1.20),  20),
        ("int_05_soil_chem_lab",    (29.8, -11.8, 1.65),   (22.5, -7.0, 1.25),  21),
        ("int_06_greenhouse_link",  (-1.5, -13.0, 1.60),   (-1.5, -17.4, 1.10), 21),
        ("int_07_ada_bath_1f",      (3.35, -2.05, 1.56),   (3.25, 1.85, 1.00),  16),
        ("int_08_genetics_lab_2f",  (-29.6, -11.8, Z_L2+1.65), (-20.0, -7.2, Z_L2+1.20), 21),
        ("int_09_growth_chambers",  (-13.4, -11.8, Z_L2+1.65), (-7.0, -6.4, Z_L2+1.25),  21),
        ("int_10_seminar_room_2f",  (14.8, -1.8, Z_L2+1.65),   (7.2, 0.8, Z_L2+1.25),    21),
        ("int_11_faculty_office_2f",(24.4, -1.8, Z_L2+1.60),   (17.5, 0.8, Z_L2+1.15),   21),
        ("int_12_seed_vault_b",     (-5.2, -7.3, Z_B+1.65),    (-15.5, -7.3, Z_B+1.25),  20),
    ]
    plans = [
        ("plan_01_l1_cutaway",      (-46, -42, 46),  (0, -4, Z_L1), 28, Z_L1 + 2.15, None),
        ("plan_02_l2_cutaway",      (-46, -42, 50),  (0, -4, Z_L2), 28, Z_L2 + 2.10, None),
        ("plan_03_basement_cutaway",(-38, -36, 36),  (-4, -5, Z_B), 28, Z_B + 2.25,  None),
    ]
    return ext, intr, plans

def render_selected(out_dir, preview=False, only_set=None):
    ext, intr, plans = get_views()
    os.makedirs(out_dir, exist_ok=True)
    need_std = [v for v in ext + intr if (not only_set or v[0] in only_set)]
    if need_std:
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        scene = bpy.context.scene; add_review_ground(scene)
        for name, loc, tgt, lens in need_std:
            setup_cycles(scene, preview=preview, is_interior=name.startswith("int_"))
            cam = place_camera(scene, f"_Cam_{name}", loc, tgt, lens=lens)
            scene.render.filepath = os.path.join(out_dir, f"{name}.png")
            bpy.ops.render.render(write_still=True)
            bpy.data.objects.remove(cam, do_unlink=True)
            print(f"RENDERED {name}.png")
    for name, loc, tgt, lens, zcut, zmin in plans:
        if only_set and name not in only_set: continue
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        scene = bpy.context.scene
        if name != "plan_03_basement_cutaway": add_review_ground(scene)
        bisect_cutaway(zcut, zmin)
        setup_cycles(scene, preview=preview, is_interior=False)
        cam = place_camera(scene, f"_Cam_{name}", loc, tgt, lens=lens)
        scene.render.filepath = os.path.join(out_dir, f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {name}.png")

def main():
    args = parse_args()
    if not args.audit_only:
        run_fresh_audit(args.out_dir)
        only_set = set(x.strip() for x in args.only.split(",") if x.strip()) if args.only else None
        render_selected(args.out_dir, preview=args.preview, only_set=only_set)
    else:
        run_fresh_audit(args.out_dir)

if __name__ == "__main__":
    main()
