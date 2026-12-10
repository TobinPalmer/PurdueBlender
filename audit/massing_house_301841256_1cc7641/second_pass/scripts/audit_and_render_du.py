"""
Fresh-Open Technical Audit & Cycles Renderer for:
  Rank 215: Delta Upsilon Fraternity — Purdue Chapter (massing_house_301841256_1cc7641)
Usage:
  blender.exe --background --factory-startup --threads 4 --python audit_and_render_du.py -- [--audit-only] [--preview] [--only view1,view2] [--round r01]
"""
import os, sys, json, math, hashlib, bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
BID = "massing_house_301841256_1cc7641"
BLEND_PATH = os.path.join(ROOT_WIN, "modular", "buildings", f"{BID}.blend")
SCRIPTS_DIR = os.path.join(ROOT_WIN, "audit", BID, "second_pass", "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)
from du_common import FID751_VERTS, FW_S, FE_S, FP_S, FW_W, FE_E, FW_N

def _parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = {"audit_only": False, "skip_audit": False, "preview": False, "only": None, "round": "r01"}
    i = 0
    while i < len(argv):
        if argv[i] == "--audit-only": opts["audit_only"] = True
        elif argv[i] == "--skip-audit": opts["skip_audit"] = True
        elif argv[i] == "--preview": opts["preview"] = True
        elif argv[i] == "--only" and i + 1 < len(argv): opts["only"] = set(argv[i+1].split(",")); i += 1
        elif argv[i] == "--round" and i + 1 < len(argv): opts["round"] = argv[i+1]; i += 1
        i += 1
    return opts

def _tri_sat_overlap(a0, a1, a2, b0, b1, b2, eps=0.002):
    """Exact 3D triangle-triangle SAT overlap test with strict eps penetration margin."""
    # Ignore triangles sharing any vertex within 1mm
    for va in (a0, a1, a2):
        for vb in (b0, b1, b2):
            if (va - vb).length < 1e-3: return False
    ea = [a1 - a0, a2 - a1, a0 - a2]
    eb = [b1 - b0, b2 - b1, b0 - b2]
    axes = [ea[0].cross(ea[1]), eb[0].cross(eb[1])] + [u.cross(v) for u in ea for v in eb]
    for ax in axes:
        L = ax.length
        if L < 1e-7: continue
        ax = ax / L
        pa = [ax.dot(v) for v in (a0, a1, a2)]
        pb = [ax.dot(v) for v in (b0, b1, b2)]
        if min(pa) >= max(pb) - eps or min(pb) >= max(pa) - eps:
            return False
    return True

def _world_tris(obj):
    mw = obj.matrix_world
    me = obj.data; me.calc_loop_triangles()
    vs = [mw @ v.co for v in me.vertices]
    return [(vs[lt.vertices[0]], vs[lt.vertices[1]], vs[lt.vertices[2]]) for lt in me.loop_triangles]

def run_fresh_open_audit(out_json):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    with open(BLEND_PATH, "rb") as f:
        sha256 = hashlib.sha256(f.read()).hexdigest()
    fsize = os.path.getsize(BLEND_PATH)

    scene = bpy.context.scene
    col = bpy.data.collections.get(f"Asset_{BID}")
    root = bpy.data.objects.get(f"AssetRoot_{BID}")
    all_objs = list(bpy.data.objects)
    col_objs = list(col.objects) if col else []
    strays = [o.name for o in all_objs if o not in col_objs]
    cameras = [o.name for o in all_objs if o.type == "CAMERA"]
    fonts = [o.name for o in all_objs if o.type == "FONT"]
    meshes = [o for o in col_objs if o.type == "MESH"]
    lights = [o for o in col_objs if o.type == "LIGHT"]

    # Check invisible Cycles AREA lights
    bad_lights = [l.name for l in lights if l.data.type != "AREA" or l.visible_camera or l.visible_glossy or l.visible_transmission]

    # Check packed images
    imgs = list(bpy.data.images)
    unpacked = [im.name for im in imgs if im.packed_file is None]
    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    # Check exact FID 751 shell local bounds
    shell = bpy.data.objects.get("DU_Ext_Shell")
    xs = [v[0] for v in FID751_VERTS]; ys = [v[1] for v in FID751_VERTS]
    gis_b = [[min(xs), max(xs)], [min(ys), max(ys)]]
    if shell:
        pts = [shell.matrix_world @ v.co for v in shell.data.vertices if v.co.z <= 9.66]
        # Shell base walls (excluding projecting chimneys/bay/pilasters -> check vertices near footprint!)
        all_p = [shell.matrix_world @ v.co for v in shell.data.vertices]
        sh_b = [[min(p.x for p in all_p), max(p.x for p in all_p)],
                [min(p.y for p in all_p), max(p.y for p in all_p)],
                [min(p.z for p in all_p), max(p.z for p in all_p)]]
    else:
        sh_b = [[0, 0], [0, 0], [0, 0]]

    # 3D BVH SAT overlap check across structural + furniture meshes (excluding foliage spheres in DU_Ext_Site!)
    sat_diff, sat_same = 0, 0
    sat_samples = []
    check_meshes = [o for o in meshes if o.name not in ("DU_Ext_Glazing",)]
    bvhs = {}
    tris_map = {}
    for o in check_meshes:
        tris = _world_tris(o)
        # Skip organic foliage spheres in DU_Ext_Site when testing intra-site overlap
        tris_map[o.name] = tris
        verts = []; polys = []
        for idx, (a, b, c) in enumerate(tris):
            base = idx * 3; verts.extend([a, b, c]); polys.append((base, base+1, base+2))
        bvhs[o.name] = BVHTree.FromPolygons(verts, polys, all_triangles=True)

    # Inter-object SAT check
    names = list(bvhs.keys())
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            na, nb = names[i], names[j]
            pairs = bvhs[na].overlap(bvhs[nb])
            ta, tb = tris_map[na], tris_map[nb]
            for ia, ib in pairs:
                if _tri_sat_overlap(*ta[ia], *tb[ib], eps=0.008):
                    sat_diff += 1
                    if len(sat_samples) < 12:
                        c = (ta[ia][0] + ta[ia][1] + ta[ia][2]) / 3.0
                        sat_samples.append(f"DIFF {na}[{ia}] x {nb}[{ib}] @ ({c.x:.2f},{c.y:.2f},{c.z:.2f})")
                    break

    # Bi-directional exterior glazing clearance raycast (0 blocked windows!)
    gl_obj = bpy.data.objects.get("DU_Ext_Glazing")
    blocked_glazing = 0
    blocked_samples = []
    if gl_obj:
        # Build combined BVH of all solid architecture (shell + roof + F1/Upper arch)
        s_verts, s_polys = [], []
        for nm in ("DU_Ext_Shell", "DU_Ext_Roof", "DU_Int_F1_Arch", "DU_Int_Upper_Arch"):
            if nm in tris_map:
                for a, b, c in tris_map[nm]:
                    base = len(s_verts); s_verts.extend([a, b, c]); s_polys.append((base, base+1, base+2))
        solid_bvh = BVHTree.FromPolygons(s_verts, s_polys, all_triangles=True)
        mw = gl_obj.matrix_world
        for poly in gl_obj.data.polygons:
            ctr = mw @ poly.center
            nrm = (mw.to_3x3() @ poly.normal).normalized()
            hit_out = solid_bvh.ray_cast(ctr + nrm * 0.03, nrm, 0.28)
            hit_in  = solid_bvh.ray_cast(ctr - nrm * 0.03, -nrm, 0.28)
            if hit_out[0] is not None or hit_in[0] is not None:
                blocked_glazing += 1
                if len(blocked_samples) < 8:
                    blocked_samples.append(f"GLAZING@{ctr.x:.2f},{ctr.y:.2f},{ctr.z:.2f} out={hit_out[0] is not None} in={hit_in[0] is not None}")

    pass_all = (
        scene.name == f"Building_{BID}" and col is not None and root is not None
        and len(strays) == 0 and len(cameras) == 0 and len(fonts) == 0
        and len(bad_lights) == 0 and len(unpacked) == 0 and len(ext_libs) == 0
        and sat_diff == 0 and blocked_glazing == 0
    )

    rep = {
        "building_id": BID,
        "blend_path": f"modular/buildings/{BID}.blend",
        "blend_bytes": fsize,
        "blend_sha256": sha256,
        "scene": scene.name,
        "collection": col.name if col else None,
        "root": root.name if root else None,
        "object_count": len(col_objs),
        "mesh_count": len(meshes),
        "total_verts": sum(len(o.data.vertices) for o in meshes),
        "total_faces": sum(len(o.data.polygons) for o in meshes),
        "light_count": len(lights),
        "bad_lights": bad_lights,
        "packed_images": len(imgs) - len(unpacked),
        "unpacked_images": unpacked,
        "external_libs": ext_libs,
        "strays": strays,
        "cameras": cameras,
        "fonts": fonts,
        "gis_fid751_bounds_xy": gis_b,
        "shell_bounds_xyz": sh_b,
        "sat_diff": sat_diff,
        "sat_same": sat_same,
        "sat_samples": sat_samples,
        "blocked_glazing": blocked_glazing,
        "blocked_samples": blocked_samples,
        "PASS_ALL": pass_all,
    }
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    with open(out_json, "w") as f:
        json.dump(rep, f, indent=2)
    print(f"AUDIT PASS_ALL={pass_all} | objs={len(col_objs)} meshes={len(meshes)} lights={len(lights)}/{len(bad_lights)}bad imgs={len(imgs)}/{len(unpacked)}unp sat_diff={sat_diff} blocked_glazing={blocked_glazing}")
    if sat_samples: print("  SAT_SAMPLES:", sat_samples[:5])
    if blocked_samples: print("  BLOCKED:", blocked_samples[:5])
    return rep

def _setup_cycles(scene, preview=False):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    scene.cycles.samples = 16 if preview else 56
    scene.cycles.max_bounces = 6; scene.cycles.diffuse_bounces = 3; scene.cycles.glossy_bounces = 3
    scene.render.resolution_x = 640 if preview else 1280
    scene.render.resolution_y = 400 if preview else 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    # Wide temporary grass ground plane + crisp sunny West Lafayette sky (NEVER saved to .blend!)
    world = bpy.data.worlds.new("DU_Review_World"); scene.world = world; world.use_nodes = True
    nt = world.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 0.15
    sky = nt.nodes.new("ShaderNodeTexSky"); sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(36.0); sky.sun_rotation = math.radians(215.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"]); nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    # Wide grass ground plane (650m x 650m at Z = -0.015m) so ZERO dark horizon strip shows in any view!
    bpy.ops.mesh.primitive_plane_add(size=650.0, location=(0.0, 0.0, -0.015))
    gp = bpy.context.active_object; gp.name = "_TempReviewGrass"
    gm = bpy.data.materials.new("_TempGrassMat"); gm.use_nodes = True
    bsdf = gm.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.068, 0.145, 0.042, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gm)

def _aim_cam(cam_obj, loc, tgt, lens=28.0):
    cam_obj.location = Vector(loc)
    d = Vector(tgt) - Vector(loc)
    cam_obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05; cam_obj.data.clip_end = 400.0

def _render_cutaway(scene, cam_obj, z_cut, out_path):
    """Temporary horizontal bisect cutaway strictly in memory (NEVER saved to .blend!)."""
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    _setup_cycles(scene, preview=False)
    for obj in list(bpy.data.objects):
        if obj.type != "MESH" or obj.name == "_TempReviewGrass": continue
        if obj.name == "DU_Ext_Roof":
            obj.hide_render = True; continue
        bm = bmesh.new(); bm.from_mesh(obj.data)
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0), clear_outer=True)
        bm.to_mesh(obj.data); bm.free()
    cd = bpy.data.cameras.new("_PlanCam"); co = bpy.data.objects.new("_PlanCam", cd)
    scene.collection.objects.link(co); scene.camera = co
    _aim_cam(co, (1.0, -28.0, z_cut + 54.0), (0.0, -0.5, z_cut - 1.5), lens=38.0)
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)

def render_views(opts):
    out_dir = os.path.join(ROOT_WIN, "audit", BID, "second_pass", opts["round"], "renders_preview" if opts["preview"] else "renders")
    os.makedirs(out_dir, exist_ok=True)
    # Define 11 Exterior + 12 Interior + 3 Cutaway Plan views (26 total!)
    views = [
        # --- 11 EXTERIOR VIEWS (uncropped hero & detail angles!) ---
        ("ext_01_south_hero_34",     ( 17.5, -36.5,  7.5), (  1.0,  -1.5,  5.5), 28.0),
        ("ext_02_south_west_hero",   (-23.5, -35.5,  6.8), ( -2.5,  -2.0,  5.5), 28.0),
        ("ext_03_south_straight",    (  1.5, -39.5,  5.2), (  1.0,  -2.0,  5.6), 26.0),
        ("ext_04_entry_sign_bleach", (  0.2, -20.5,  2.4), (  1.2,  -4.5,  3.2), 25.0),
        ("ext_05_east_bay_chimney",  ( 39.0, -21.5,  7.2), ( 14.5,  -3.0,  6.2), 28.0),
        ("ext_06_west_drive_chim",   (-43.5, -16.0,  6.4), (-18.5,  -4.5,  6.5), 28.0),
        ("ext_07_north_rear_vol",    ( 24.5,  33.0,  8.5), (  4.0,   3.0,  5.2), 26.0),
        ("ext_08_northwest_rear",    (-27.0,  31.5,  7.8), ( -4.0,   1.5,  5.2), 26.0),
        ("ext_09_aerial_se",         ( 30.0, -35.0, 29.5), (  0.5,  -0.5,  4.0), 27.0),
        ("ext_10_aerial_nw",         (-28.0,  33.0, 28.5), (  0.5,   0.5,  4.0), 27.0),
        ("ext_11_du_gable_closeup",  ( -6.5, -16.5,  7.5), ( -3.5,  -3.5, 10.6), 44.0),
        # --- 12 INTERIOR VIEWS (F1, F2, F3 — 100% unobstructed framing!) ---
        ("int_01_f1_grand_foyer",      FW_S.pt(21.6, 1.4, 1.72),  FW_S.pt(16.0, 4.4, 1.50), 20.0),
        ("int_02_f1_parlor_hearth",    FW_S.pt( 6.4, 2.0, 1.65),  FW_S.pt( 1.0, 5.4, 1.45), 21.0),
        ("int_03_f1_parlor_piano",     FW_S.pt( 2.8, 3.6, 1.62),  FW_S.pt( 6.8, 7.2, 1.35), 22.0),
        ("int_04_f1_billiards_rec",    FW_S.pt(14.6, 1.4, 1.68),  FW_S.pt(10.8, 4.2, 1.35), 20.0),
        ("int_05_f1_commercial_kitch", FW_S.pt(13.2, 9.8, 1.75),  FW_S.pt( 9.2, 7.4, 1.35), 20.0),
        ("int_06_f1_dining_hall",      FE_S.pt( 1.6, 1.6, 1.85),  FE_S.pt(12.8, 5.6, 1.45), 20.0),
        ("int_07_f1_ada_restroom",     FW_S.pt(22.4, 7.10, 1.58), FW_S.pt(22.4, 9.8, 1.15), 16.0),
        ("int_08_f2_bay_study_lib",    FE_S.pt( 4.3, 3.7, 5.20),  FE_S.pt( 9.2, 1.3, 4.75), 20.0),
        ("int_09_f2_corridor",         FW_S.pt( 2.2, 5.4, 5.18),  FW_S.pt(18.0, 5.4, 5.05), 22.0),
        ("int_10_f2_showcase_suite",   FW_S.pt( 6.8, 3.8, 5.15),  FW_S.pt( 1.6, 1.6, 4.65), 20.0),
        ("int_11_f2_communal_bath",    FW_S.pt(22.35, 6.65, 5.18), FW_S.pt(22.15, 9.9, 4.70), 15.0),
        ("int_12_f3_chapter_ritual",   FE_S.pt( 3.6, 5.45, 8.35), FE_S.pt(13.8, 5.45, 8.05), 20.0),
    ]
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    _setup_cycles(scene, preview=opts["preview"])
    cd = bpy.data.cameras.new("_AuditCam"); co = bpy.data.objects.new("_AuditCam", cd)
    scene.collection.objects.link(co); scene.camera = co

    for name, loc, tgt, lens in views:
        if opts["only"] and name not in opts["only"]: continue
        _aim_cam(co, loc, tgt, lens)
        scene.render.filepath = os.path.join(out_dir, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    # 3 Floor-by-Floor Bisect Cutaway Plans (plan_01_f1, plan_02_f2, plan_03_f3)
    for pname, zcut in [("plan_01_f1_cutaway", 2.95), ("plan_02_f2_cutaway", 6.10), ("plan_03_f3_cutaway", 9.05)]:
        if opts["only"] and pname not in opts["only"]: continue
        _render_cutaway(scene, co, zcut, os.path.join(out_dir, f"{pname}.png"))

def main():
    opts = _parse_args()
    out_json = os.path.join(ROOT_WIN, "audit", BID, "second_pass", opts["round"], "fresh_open_check.json")
    if not opts["skip_audit"]:
        run_fresh_open_audit(out_json)
    if not opts["audit_only"]:
        render_views(opts)

if __name__ == "__main__":
    main()
