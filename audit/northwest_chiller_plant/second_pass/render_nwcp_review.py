"""Fresh-open quadruple-zero technical audit & 24-view Cycles review renderer for NWCP (1254 3rd St)."""
import os, sys, json, math, time, hashlib, argparse
import bpy, mathutils
from mathutils.bvhtree import BVHTree

ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
BLEND_PATH = os.path.join(ROOT_WIN, "modular", "buildings", "northwest_chiller_plant.blend")


def run_fresh_open_audit(out_json):
    """Run strict independent fresh-open technical audit on saved northwest_chiller_plant.blend."""
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sc = bpy.context.scene
    col = bpy.data.collections.get("Asset_northwest_chiller_plant")
    root = bpy.data.objects.get("AssetRoot_northwest_chiller_plant")
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [o for o in bpy.data.objects if o.type == "FONT"]
    bad_lights = [o.name for o in lights if o.visible_camera]
    unpacked = [i.name for i in bpy.data.images if not i.packed_file]

    # Compute exact local bounds across all meshes
    xs, ys, zs = [], [], []
    tv, tf = 0, 0
    for o in meshes:
        tv += len(o.data.vertices)
        tf += len(o.data.polygons)
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            xs.append(w.x); ys.append(w.y); zs.append(w.z)

    # Full 3D AABB SAT overlap check across connected closed 6-face box components (tol = 0.004m)
    import bmesh
    boxes = []
    for o in meshes:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        visited = set()
        for f in bm.faces:
            if f.index in visited: continue
            stack, comp = [f], []
            visited.add(f.index)
            while stack:
                cf = stack.pop()
                comp.append(cf)
                for e in cf.edges:
                    for lf in e.link_faces:
                        if lf.index not in visited:
                            visited.add(lf.index)
                            stack.append(lf)
            if len(comp) == 6:
                pts = [o.matrix_world @ v.co for cf in comp for v in cf.verts]
                bx = (min(p.x for p in pts), max(p.x for p in pts))
                by = (min(p.y for p in pts), max(p.y for p in pts))
                bz = (min(p.z for p in pts), max(p.z for p in pts))
                m_idx = comp[0].material_index
                m_nm = o.data.materials[m_idx].name if m_idx < len(o.data.materials) and o.data.materials[m_idx] else ""
                if (bx[1] - bx[0]) > 0.015 and (by[1] - by[0]) > 0.015 and (bz[1] - bz[0]) > 0.015:
                    boxes.append((o.name, m_nm, bx, by, bz))
        bm.free()

    sat_hits = []
    tol = 0.005
    n_b = len(boxes)
    for i in range(n_b):
        o1, m1, x1, y1, z1 = boxes[i]
        for j in range(i + 1, n_b):
            o2, m2, x2, y2, z2 = boxes[j]
            ox = min(x1[1], x2[1]) - max(x1[0], x2[0])
            if ox <= tol: continue
            oy = min(y1[1], y2[1]) - max(y1[0], y2[0])
            if oy <= tol: continue
            oz = min(z1[1], z2[1]) - max(z1[0], z2[0])
            if oz <= tol: continue
            sat_hits.append({"a": f"{o1}:{m1}", "b": f"{o2}:{m2}", "ov": [round(ox, 4), round(oy, 4), round(oz, 4)],
                             "pos": [round(0.5*(max(x1[0],x2[0])+min(x1[1],x2[1])),2), round(0.5*(max(y1[0],y2[0])+min(y1[1],y2[1])),2), round(0.5*(max(z1[0],z2[0])+min(z1[1],z2[1])),2)]})

    # Bidirectional exterior glazing occlusion check via BVH across ALL opaque faces (both outward & inward 0.45m!)
    all_verts, all_polys, glass_faces = [], [], []
    v_off = 0
    for o in meshes:
        mats = o.data.materials
        verts = [o.matrix_world @ v.co for v in o.data.vertices]
        for p in o.data.polygons:
            mn = mats[p.material_index].name if p.material_index < len(mats) and mats[p.material_index] else ""
            if "Glass" in mn:
                c = sum((verts[vi] for vi in p.vertices), mathutils.Vector()) / len(p.vertices)
                n = (o.matrix_world.to_3x3() @ p.normal).normalized()
                glass_faces.append((c, n, mn))
            else:
                all_polys.append([vi + v_off for vi in p.vertices])
        all_verts.extend(verts)
        v_off += len(verts)

    bvh = BVHTree.FromPolygons(all_verts, all_polys)
    blocked = []
    for c, n, mn in glass_faces:
        h_out = bvh.ray_cast(c + n * 0.02, n, 0.35)
        h_in = bvh.ray_cast(c - n * 0.02, -n, 0.35)
        if h_out[0] is not None or h_in[0] is not None:
            blocked.append({"c": [round(v, 2) for v in c], "out": h_out[3] if h_out[0] else None, "in": h_in[3] if h_in[0] else None})

    sha = hashlib.sha256(open(BLEND_PATH, "rb").read()).hexdigest()
    res = {
        "blend_path": BLEND_PATH,
        "blend_sha256": sha,
        "blend_mtime": os.path.getmtime(BLEND_PATH),
        "scene_name": sc.name,
        "collection_present": col is not None,
        "root_empty_present": root is not None,
        "root_location": [round(v, 4) for v in root.location] if root else None,
        "mesh_objects": len(meshes),
        "light_objects": len(lights),
        "bad_visible_lights": bad_lights,
        "leaked_cameras": len(cams),
        "leaked_fonts": len(fonts),
        "packed_images": len(bpy.data.images) - len(unpacked),
        "unpacked_images": unpacked,
        "total_verts": tv,
        "total_faces": tf,
        "local_bounds_m": {"x": [round(min(xs), 4), round(max(xs), 4)], "y": [round(min(ys), 4), round(max(ys), 4)], "z": [round(min(zs), 4), round(max(zs), 4)]},
        "sat_overlap_count": len(sat_hits),
        "sat_overlaps_sample": sat_hits[:12],
        "glass_face_count": len(glass_faces),
        "blocked_glass_count": len(blocked),
        "blocked_glass_sample": blocked[:8],
    }
    res["PASS_ALL"] = (
        res["scene_name"] == "Scene"
        and res["collection_present"] and res["root_empty_present"]
        and res["leaked_cameras"] == 0 and res["leaked_fonts"] == 0
        and len(bad_lights) == 0 and len(unpacked) == 0
        and res["sat_overlap_count"] == 0 and res["blocked_glass_count"] == 0
    )
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    json.dump(res, open(out_json, "w"), indent=2)
    print(f"AUDIT: PASS_ALL={res['PASS_ALL']} | SHA={sha[:12]}.. | SAT={res['sat_overlap_count']} | BlockedGlass={res['blocked_glass_count']}/{res['glass_face_count']} | BadLights={len(bad_lights)} | Unpacked={len(unpacked)} | Cams={len(cams)}")
    if sat_hits:
        for h in sat_hits[:10]: print("  SAT HIT:", h)
    if blocked:
        for b in blocked[:6]: print("  BLOCKED GLASS:", b)
    return res


def setup_world_and_render(sc, is_interior=False):
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = True
    sc.cycles.samples = 48 if is_interior else 40
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 800
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    if not sc.world:
        sc.world = bpy.data.worlds.new("NWCP_World")
    sc.world.use_nodes = True
    nt = sc.world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "PREETHAM"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(145.0)
    bg.inputs["Strength"].default_value = 0.35 if is_interior else 0.78
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def look_at(obj, loc, target):
    obj.location = mathutils.Vector(loc)
    direction = mathutils.Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def get_views():
    """24 curated exterior (10), interior (11) & cutaway (3) views matching all real GSV angles + every room!"""
    return [
        # --- EXTERIOR (10 views: hero photo matches to sv_01..10, all 4 elevations, obliques & aerial) ---
        ("ext_01_nw_hero_clerestory",      (-44.0, 44.0, 6.2),   (-2.0, 4.0, 5.2),    32, "PERSP", False, False),
        ("ext_02_se_hero_barrel_vault",    (45.0, -40.0, 7.2),   (2.0, -3.5, 4.8),    32, "PERSP", False, False),
        ("ext_03_south_3rd_closeup_door",  (-2.5, -36.0, 2.8),   (-1.5, -18.5, 3.6),  28, "PERSP", False, False),
        ("ext_04_sw_corner_windows",       (-36.0, -36.0, 3.8),  (-9.0, -14.0, 4.2),  32, "PERSP", False, False),
        ("ext_05_elev_south_3rd_st",       (1.5, -72.0, 5.5),    (1.5, 0.0, 5.5),     66, "ORTHO", False, False),
        ("ext_06_elev_west_mccormick",     (-72.0, 1.5, 5.5),    (0.0, 1.5, 5.5),     66, "ORTHO", False, False),
        ("ext_07_elev_north_clerestory",   (1.5, 72.0, 5.5),     (1.5, 0.0, 5.5),     66, "ORTHO", False, False),
        ("ext_08_elev_east_ne_pad",        (72.0, 1.5, 5.5),     (0.0, 1.5, 5.5),     66, "ORTHO", False, False),
        ("ext_09_oblique_ne_equipment",    (44.0, 44.0, 18.0),   (3.0, 2.0, 4.0),     34, "PERSP", False, False),
        ("ext_10_aerial_top_north_up",     (1.5, 1.0, 88.0),     (1.5, 1.0, 0.0),     78, "ORTHO", False, False),
        # --- INTERIOR (11 views covering EVERY room & bay!) ---
        ("int_01_chiller_hall_wide",       (-15.5, -15.8, 3.4),  (8.5, -5.5, 2.8),    19, "PERSP", True,  False),
        ("int_02_chillers_hmi_closeup",    (-6.8, -15.6, 2.1),   (-2.8, -9.2, 1.9),   24, "PERSP", True,  False),
        ("int_03_bridge_crane_clerestory", (16.5, -15.5, 3.8),   (-4.0, -1.5, 5.2),   20, "PERSP", True,  False),
        ("int_04_catwalk_headers_staging", (-14.2, -1.5, 2.6),   (8.0, -3.5, 3.6),    20, "PERSP", True,  False),
        ("int_05_pump_bay_headers",        (9.5, 13.5, 2.3),     (2.8, 6.2, 1.6),     19, "PERSP", True,  False),
        ("int_06_scada_control_room",      (-15.8, 12.2, 1.95),  (-8.5, 14.8, 1.55),  18, "PERSP", True,  False),
        ("int_07_scada_ops_whiteboard",    (-8.4, 16.8, 1.95),   (-14.2, 11.4, 1.45), 18, "PERSP", True,  False),
        ("int_08_nw_entry_vestibule",      (-8.2, 18.7, 1.78),   (-13.8, 20.1, 1.48), 18, "PERSP", True,  False),
        ("int_09_switchgear_vfd_room",     (-3.6, 10.9, 1.95),   (-3.2, 19.2, 1.65),  17, "PERSP", True,  False),
        ("int_10_maintenance_workshop",    (1.4, 18.8, 1.95),    (7.8, 16.8, 1.35),   18, "PERSP", True,  False),
        ("int_11_restroom_locker_ada",     (-8.5, 8.8, 1.85),    (-15.8, 6.2, 1.25),  16.5, "PERSP", True,  False),
        # --- CUTAWAYS (3 uncropped architectural plan & section views hiding NWCP_Roof & NWCP_Interior_Ceilings!) ---
        ("plan_01_full_plant_cutaway",     (1.5, 1.0, 82.0),     (1.5, 1.0, 0.0),     80, "ORTHO", False, True),
        ("plan_02_north_wing_rooms_plan",  (-3.2, 12.8, 52.0),   (-3.2, 12.8, 0.0),   40, "ORTHO", False, True),
        ("plan_03_section_oblique_plant",  (-38.0, -34.0, 28.0), (1.0, 1.0, 2.5),     34, "PERSP", False, True),
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--total", type=int, default=1)
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    args = ap.parse_args(argv)

    out_dir = os.path.join(ROOT_WIN, "audit", "northwest_chiller_plant", "second_pass", args.rev)
    os.makedirs(out_dir, exist_ok=True)
    if args.worker == 0:
        run_fresh_open_audit(os.path.join(out_dir, "fresh_open_check.json"))
    if args.audit_only:
        return

    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sc = bpy.context.scene
    cam_data = bpy.data.cameras.new("RenderCam")
    cam_obj = bpy.data.objects.new("RenderCam", cam_data)
    sc.collection.objects.link(cam_obj)
    sc.camera = cam_obj

    # Temporary review-only Sun lamp & 400m campus lawn horizon skirt (NEVER saved to .blend!)
    sun_d = bpy.data.lights.new("ReviewSun", type="SUN")
    sun_d.energy = 3.2
    sun_d.angle = math.radians(1.5)
    sun_o = bpy.data.objects.new("ReviewSun", sun_d)
    sun_o.rotation_euler = (math.radians(48.0), math.radians(10.0), math.radians(-38.0))
    sc.collection.objects.link(sun_o)

    bpy.ops.mesh.primitive_plane_add(size=450.0, location=(0.0, 0.0, -0.075))
    grd = bpy.context.active_object
    grd.name = "ReviewGroundHorizon"
    m_lawn = bpy.data.materials.get("NWCP_Lawn")
    if m_lawn:
        grd.data.materials.append(m_lawn)

    roof_obj = bpy.data.objects.get("NWCP_Roof")
    ceil_obj = bpy.data.objects.get("NWCP_Interior_Ceilings")

    views = get_views()
    for idx, (nm, loc, tgt, param, ctype, is_int, hide_roof) in enumerate(views):
        if idx % args.total != args.worker:
            continue
        setup_world_and_render(sc, is_interior=is_int)
        if roof_obj: roof_obj.hide_render = hide_roof
        if ceil_obj: ceil_obj.hide_render = hide_roof
        cam_data.type = ctype
        if ctype == "ORTHO":
            cam_data.ortho_scale = param
        else:
            cam_data.lens = param
        cam_data.clip_start = 0.08
        cam_data.clip_end = 400.0
        look_at(cam_obj, loc, tgt)
        sc.render.filepath = os.path.join(out_dir, f"{nm}.png")
        bpy.ops.render.render(write_still=True)

    print(f"Completed NWCP {args.rev} Cycles views (worker {args.worker}/{args.total}) in {time.time()-t0:.1f}s -> {out_dir}")


if __name__ == "__main__":
    main()
