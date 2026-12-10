"""Fresh-open audit (rotated-UV OBB SAT + bidirectional BVH glazing + manifest contract) & 24-view Cycles renderer for Joyful Journey."""
import os, sys, math, json, time, hashlib, argparse
from collections import deque
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT_WIN = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
BLEND_PATH = os.path.join(ROOT_WIN, "modular", "buildings", "massing_joyful_journeys_abaf5c3.blend")
AUDIT_ROOT = os.path.join(ROOT_WIN, "audit", "massing_joyful_journeys_abaf5c3", "second_pass")
SCRIPTS_DIR = os.path.join(AUDIT_ROOT, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from jj_core import uv_to_world, world_to_uv, ORIGIN_X, ORIGIN_Y

EXPECTED_SCENE = "Building_massing_joyful_journeys_abaf5c3"
EXPECTED_COL   = "Asset_massing_joyful_journeys_abaf5c3"
EXPECTED_ROOT  = "AssetRoot_massing_joyful_journeys_abaf5c3"

VIEWS = [
    # 10 Exterior views (1:1 Street View & Esri match + 4 uncropped elevations + aerial)
    ("ext_01_south_hero",           (  4.5, -28.5,  4.8), (  0.5,  -2.0, 2.8), 27, "ext", []),
    ("ext_02_se_intersection_hero", ( 31.5, -22.5,  6.2), (  4.5,  -1.5, 3.4), 30, "ext", []),
    ("ext_03_east_salisbury",       ( 34.0,   2.0,  4.2), ( 14.0,  -0.5, 3.6), 32, "ext", []),
    ("ext_04_ne_garden_flagpole",   ( 27.0,  23.5,  6.8), (  3.5,   2.0, 3.0), 30, "ext", []),
    ("ext_05_sw_arborvitae_wing",   (-27.5, -21.0,  5.2), ( -7.0,  -1.5, 2.6), 30, "ext", []),
    ("ext_06_elev_south",           (  0.0, -42.0,  4.4), (  0.0,  -2.0, 3.6), 30, "ext", []),
    ("ext_07_elev_east",            ( 42.0,  -0.5,  4.2), ( 12.0,  -0.5, 3.6), 44, "ext", []),
    ("ext_08_elev_north",           (  0.0,  41.0,  4.4), (  0.0,   2.0, 3.5), 30, "ext", []),
    ("ext_09_elev_west",            (-42.0,   0.5,  4.0), (-10.0,   0.5, 3.2), 44, "ext", []),
    ("ext_10_aerial_north",         (  0.0, -24.0, 44.0), (  0.0,   0.0, 2.0), 34, "ext", []),
    # 11 Interior views (all 6 walkable 1F spaces + 2F Executive/Care-Team Suite)
    ("int_01_foyer_reception",      (  1.1,  -5.7,  1.62), (  0.8,   1.4, 1.32), 23, "int", []),
    ("int_02_hearth_fireplace",     ( -1.5,  -2.2,  1.55), ( -7.2,  -5.2, 1.08), 23, "int", []),
    ("int_03_piano_singalong",      ( -1.8,  -5.5,  1.55), ( -5.8,  -0.4, 1.08), 24, "int", []),
    ("int_04_oma_art_studio",       ( -9.4,  -3.6,  1.65), (-15.6,   1.4, 1.05), 23, "int", []),
    ("int_05_oma_gallery_north",    (-12.5,   2.2,  1.60), ( -8.3,   8.6, 1.45), 23, "int", []),
    ("int_06_dining_room",          (  8.8,  -6.2,  1.70), (  4.4,  -2.4, 1.05), 23, "int", []),
    ("int_07_warming_kitchen",      (  3.2,  -1.4,  1.60), (  7.2,   4.5, 1.25), 23, "int", []),
    ("int_08_games_bingo_parlor",   ( 17.1,  -5.5,  1.65), ( 10.9,  -0.8, 1.30), 21, "int", []),
    ("int_09_ada_restroom",         (  2.45,  3.55, 1.54), ( -1.8,   4.15, 1.05), 18, "int", []),
    ("int_10_f2_executive_office",  ( 16.1,   2.7,  4.78), ( 12.2,  -1.7, 4.26), 22, "int", []),
    ("int_11_f2_consult_nursing",   ( 16.7,  -1.0,  4.78), ( 11.2,  -4.2, 4.18), 23, "int", []),
    # 3 Architectural Cutaways
    ("plan_01_f1_cutaway",          (  0.0, -14.0, 32.0), (  0.0,   0.5, 1.0), 31, "cut", ["JJ_Roof", "JJ_Interior_F2_And_Ceils"]),
    ("plan_02_f2_cutaway",          ( 13.5, -14.0, 20.0), ( 13.5,  -0.5, 4.0), 33, "cut", ["JJ_Roof"]),
    ("plan_03_section_oblique",     ( 22.0, -20.0, 16.5), (  0.5,  -0.5, 1.2), 27, "cut", ["JJ_Roof", "JJ_Interior_F2_And_Ceils"]),
]


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


def _extract_uv_boxes(mesh_objs):
    """Extract all 6-face axis-aligned box components in local rotated (U, V, Z) frame for exact OBB 3D SAT."""
    boxes = []
    for obj in mesh_objs:
        mw = obj.matrix_world
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        bm.faces.ensure_lookup_table()
        bm.verts.ensure_lookup_table()
        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            comp_f, comp_v = [], set()
            q = deque([f])
            visited.add(f.index)
            while q:
                cur = q.popleft()
                comp_f.append(cur)
                for v in cur.verts:
                    comp_v.add(v)
                    for lf in v.link_faces:
                        if lf.index not in visited:
                            visited.add(lf.index)
                            q.append(lf)
            if len(comp_f) != 6 or len(comp_v) != 8:
                continue
            pts_uv = [world_to_uv(*(mw @ v.co)) for v in comp_v]
            us = [p[0] for p in pts_uv]
            vs = [p[1] for p in pts_uv]
            zs = [p[2] for p in pts_uv]
            u0, u1 = min(us), max(us)
            v0, v1 = min(vs), max(vs)
            z0, z1 = min(zs), max(zs)
            if (u1 - u0) < 0.005 or (v1 - v0) < 0.005 or (z1 - z0) < 0.005:
                continue
            # Confirm every vertex lies on one of the 8 OBB corners (not a sheared/sloped prism)
            ok = True
            for pu, pv, pz in pts_uv:
                if (min(abs(pu - u0), abs(pu - u1)) > 0.004 or
                    min(abs(pv - v0), abs(pv - v1)) > 0.004 or
                    min(abs(pz - z0), abs(pz - z1)) > 0.004):
                    ok = False
                    break
            if not ok:
                continue
            mi = comp_f[0].material_index
            mname = obj.data.materials[mi].name if mi < len(obj.data.materials) and obj.data.materials[mi] else "None"
            boxes.append((obj.name, mname, u0, u1, v0, v1, z0, z1))
        bm.free()
    return boxes


def _run_sat(boxes, tol=0.008):
    hits = []
    n = len(boxes)
    for i in range(n):
        on1, m1, u0, u1, v0, v1, z0, z1 = boxes[i]
        for j in range(i + 1, n):
            on2, m2, a0, a1, b0, b1, c0, c1 = boxes[j]
            du = min(u1, a1) - max(u0, a0)
            if du <= tol:
                continue
            dv = min(v1, b1) - max(v0, b0)
            if dv <= tol:
                continue
            dz = min(z1, c1) - max(z0, c0)
            if dz <= tol:
                continue
            hits.append({
                "a": f"{on1}:{m1} U[{u0:.2f},{u1:.2f}] V[{v0:.2f},{v1:.2f}] Z[{z0:.2f},{z1:.2f}]",
                "b": f"{on2}:{m2} U[{a0:.2f},{a1:.2f}] V[{b0:.2f},{b1:.2f}] Z[{c0:.2f},{c1:.2f}]",
                "ov": [round(du, 4), round(dv, 4), round(dz, 4)],
            })
    return hits


def _run_glazing_bvh(mesh_objs):
    """Bidirectional BVH glazing audit: test BOTH outward & inward raycasts on every glass pane!"""
    occ_verts, occ_polys = [], []
    glass_faces = []
    v_off = 0
    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        mats = [m.name if m else "" for m in me.materials]
        world_vs = [mw @ v.co for v in me.vertices]
        occ_verts.extend(world_vs)
        for p in me.polygons:
            mn = mats[p.material_index] if p.material_index < len(mats) else ""
            if mn in ("JJ_Glass", "JJ_FrostedGlass"):
                c = mw @ p.center
                n = (mw.to_3x3() @ p.normal).normalized()
                glass_faces.append((obj.name, mn, c, n))
            else:
                vs = [v_off + vi for vi in p.vertices]
                for k in range(1, len(vs) - 1):
                    occ_polys.append((vs[0], vs[k], vs[k + 1]))
        v_off += len(world_vs)

    bvh = BVHTree.FromPolygons(occ_verts, occ_polys)
    blocked = []
    for on, mn, c, n in glass_faces:
        hit_both = False
        for sgn in (1.0, -1.0):
            loc, _, _, dist = bvh.ray_cast(c + n * sgn * 0.035, n * sgn, 0.24)
            if loc is not None:
                hit_both = True
                uv_c = world_to_uv(c.x, c.y, c.z)
                blocked.append({
                    "obj": on, "mat": mn, "dir": "+" if sgn > 0 else "-",
                    "uvz": [round(x, 3) for x in uv_c], "dist": round(dist, 4),
                })
                break
    return len(glass_faces), blocked


def run_audit(rev_dir):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sc = bpy.context.scene
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = list(bpy.data.fonts)
    unpacked = [i.name for i in bpy.data.images if i.packed_file is None and i.name != "Render Result"]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

    # World bounding box & neighbor clearance check
    xs, ys, zs = [], [], []
    for o in mesh_objs:
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
    bounds = {
        "x": [round(min(xs), 3), round(max(xs), 3)],
        "y": [round(min(ys), 3), round(max(ys), 3)],
        "z": [round(min(zs), 3), round(max(zs), 3)],
    }
    # Neighbor clearance: North neighbor Y >= 2081.82, West neighbor X <= -107.12
    neighbor_ok = (bounds["y"][1] < 2081.6) and (bounds["x"][0] > -107.0)

    boxes = _extract_uv_boxes(mesh_objs)
    sat_hits = _run_sat(boxes, tol=0.008)
    n_glass, blocked_glass = _run_glazing_bvh(mesh_objs)

    checks = {
        "scene_exact": sc.name == EXPECTED_SCENE,
        "collection_exact": EXPECTED_COL in bpy.data.collections,
        "root_exact": (EXPECTED_ROOT in bpy.data.objects and bpy.data.objects[EXPECTED_ROOT].type == "EMPTY"),
        "zero_cameras": len(cams) == 0,
        "zero_fonts": len(fonts) == 0,
        "zero_unpacked_images": len(unpacked) == 0,
        "zero_bad_lights": len(bad_lights) == 0,
        "neighbor_clear": neighbor_ok,
        "zero_sat_overlaps": len(sat_hits) == 0,
        "zero_blocked_glazing": len(blocked_glass) == 0 and n_glass > 0,
    }
    pass_all = all(checks.values())

    report = {
        "blend_path": BLEND_PATH,
        "blend_sha256": _sha256(BLEND_PATH),
        "blend_mtime": os.path.getmtime(BLEND_PATH),
        "scene": sc.name,
        "meshes": [o.name for o in mesh_objs],
        "total_verts": sum(len(o.data.vertices) for o in mesh_objs),
        "total_faces": sum(len(o.data.polygons) for o in mesh_objs),
        "lights": len(lights),
        "packed_images": len([i for i in bpy.data.images if i.packed_file is not None]),
        "bounds_world": bounds,
        "box_count": len(boxes),
        "sat_overlap_count": len(sat_hits),
        "sat_samples": sat_hits[:20],
        "glass_face_count": n_glass,
        "blocked_glazing_count": len(blocked_glass),
        "blocked_glazing_samples": blocked_glass[:20],
        "checks": checks,
        "PASS_ALL": pass_all,
    }
    os.makedirs(rev_dir, exist_ok=True)
    out_json = os.path.join(rev_dir, "fresh_open_check.json")
    with open(out_json, "w") as f:
        json.dump(report, f, indent=2)

    print(f"AUDIT PASS_ALL={pass_all} | Boxes={len(boxes)} | SAT={len(sat_hits)} | BlockedGlass={len(blocked_glass)}/{n_glass} | BoundsX={bounds['x']} Y={bounds['y']} Z={bounds['z']} | NeighborClear={neighbor_ok}")
    if sat_hits:
        for h in sat_hits[:10]:
            print("  SAT:", h["ov"], h["a"], "vs", h["b"])
    if blocked_glass:
        for b in blocked_glass[:10]:
            print("  GLASS:", b)
    return report


def _setup_review_stage(scene):
    """Temporary review-only Blender 5.3 PREETHAM sky + Sun + 450m grass horizon skirt (NEVER saved into .blend!)."""
    w = bpy.data.worlds.new("JJ_ReviewWorld")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg  = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "PREETHAM"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation  = math.radians(145.0)
    sky.turbidity = 2.4
    bg.inputs["Strength"].default_value = 0.78
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Review-only Sun lamp for crisp residential architectural shadows
    sd = bpy.data.lights.new("JJ_ReviewSun", type="SUN")
    sd.energy = 3.2
    sd.angle = math.radians(1.5)
    sd.color = (1.0, 0.97, 0.92)
    so = bpy.data.objects.new("JJ_ReviewSun", sd)
    so.rotation_euler = (math.radians(52.0), math.radians(12.0), math.radians(-35.0))
    scene.collection.objects.link(so)

    # Review-only 450m grass horizon skirt at Z=-0.075 (zero horizon edge visible!)
    bm = bmesh.new()
    r = 450.0
    vs = [bm.verts.new((ORIGIN_X + dx, ORIGIN_Y + dy, -0.075)) for dx, dy in ((-r, -r), (r, -r), (r, r), (-r, r))]
    bm.faces.new(vs)
    me = bpy.data.meshes.new("JJ_HorizonSkirt")
    bm.to_mesh(me); bm.free()
    gm = bpy.data.materials.new("JJ_HorizonGrass"); gm.use_nodes = True
    gb = gm.node_tree.nodes.get("Principled BSDF")
    gb.inputs["Base Color"].default_value = (0.14, 0.23, 0.08, 1.0)
    gb.inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    go = bpy.data.objects.new("JJ_HorizonSkirt", me)
    scene.collection.objects.link(go)

    return bg, sd


def _point_cam(cam_obj, cam_uv, tgt_uv, lens):
    loc = Vector(uv_to_world(*cam_uv))
    tgt = Vector(uv_to_world(*tgt_uv))
    cam_obj.location = loc
    cam_obj.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 1500.0


def render_views(rev_dir, start_idx, end_idx, samples):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.035
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2
    sc.cycles.transparent_max_bounces = 4
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 720
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0

    bg, sun_data = _setup_review_stage(sc)
    cd = bpy.data.cameras.new("JJ_ReviewCam")
    cam = bpy.data.objects.new("JJ_ReviewCam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam

    os.makedirs(rev_dir, exist_ok=True)
    for idx in range(start_idx, min(end_idx, len(VIEWS))):
        name, cam_uv, tgt_uv, lens, mode, hide_list = VIEWS[idx]
        for o in bpy.data.objects:
            if o.type == "MESH":
                o.hide_render = (o.name in hide_list)
        if mode == "int":
            bg.inputs["Strength"].default_value = 0.35
            sun_data.energy = 2.4
        elif mode == "cut":
            bg.inputs["Strength"].default_value = 0.65
            sun_data.energy = 2.8
        else:
            bg.inputs["Strength"].default_value = 0.78
            sun_data.energy = 3.2
        _point_cam(cam, cam_uv, tgt_uv, lens)
        out_png = os.path.join(rev_dir, f"{name}.png")
        sc.render.filepath = out_png
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"[{idx:02d}/{len(VIEWS)-1:02d}] RENDERED {name}.png ({time.time() - t0:.1f}s)", flush=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=len(VIEWS))
    ap.add_argument("--samples", type=int, default=48)
    args = ap.parse_args(argv)

    rev_dir = os.path.join(AUDIT_ROOT, args.rev)
    if args.audit_only:
        run_audit(rev_dir)
    else:
        render_views(rev_dir, args.start, args.end, args.samples)


if __name__ == "__main__":
    main()
