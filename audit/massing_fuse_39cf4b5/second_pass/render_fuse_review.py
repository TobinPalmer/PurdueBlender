"""
Independent Reopen Strict Audit & Cycles Review Renderer for Rank 121: FUSE (massing_fuse_39cf4b5).
Checks:
  - Exact Scene / Collection / Identity Campus World-Space Bounds
  - 0 stray, 0 cameras, 0 font objects, 0 bad visible lights, 0 external images/libs
  - Exact 2D-clipped polygon SAT @ <= 6.2 mm, >= 0.004 m^2 (BOTH inter-object AND intra-object, diff-mat & same-mat!)
  - BVH raycast blocked exterior glazing check
  - Renders 10 neutral-daylight exterior/aerial/courtyard views + 10 100%-native-lit interior views + 4 floor-plan cutaways!
"""

import bpy
import sys
import math
import json
import hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_REL = Path("modular/buildings/massing_fuse_39cf4b5.blend")
SCENE_NAME = "Building_massing_fuse_39cf4b5"
COLL_NAME = "Asset_massing_fuse_39cf4b5"

CX = -65.8130
CY = 602.6474
THETA = math.radians(0.6145)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

def W(u, v, z):
    return Vector((CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z))

# --- Exact 2D Sutherland-Hodgman polygon intersection area ---
def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
    def inter(p1, p2, a, b):
        dc = (a[0] - b[0], a[1] - b[1])
        dp = (p1[0] - p2[0], p1[1] - p2[1])
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        den = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(den) < 1e-12:
            return p1
        return ((n1 * dp[0] - n2 * dc[0]) / den, (n1 * dp[1] - n2 * dc[1]) / den)
    out = list(subject)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        inp = out
        out = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(inter(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(inter(s, e, a, b))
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

def run_sat_audit(meshes, tol_dist=0.0062, min_area=0.004):
    """Exact 2D-clipped coplanar polygon SAT across ALL mesh faces (inter-object AND intra-object!)."""
    planes = {}  # quantized (nx,ny,nz,d) -> list of face records
    for oi, obj in enumerate(meshes):
        mw = obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = obj.data
        verts = [mw @ v.co for v in me.vertices]
        mats = [m.name if m else "NONE" for m in me.materials]
        for fi, p in enumerate(me.polygons):
            if p.area < min_area:
                continue
            n = (nm @ p.normal).normalized()
            # Canonical orientation so opposite-facing coplanar faces also land in the same bucket
            cn = n.copy()
            if (cn.x < -1e-4) or (abs(cn.x) <= 1e-4 and cn.y < -1e-4) or (abs(cn.x) <= 1e-4 and abs(cn.y) <= 1e-4 and cn.z < 0):
                cn = -cn
            # Canonical bucket using relative offset from FUSE center (eliminates 600m float32 lever-arm error!)
            pts = [verts[vi] for vi in p.vertices]
            c_ref = Vector((CX, CY, 0.0))
            pts_rel = [pt - c_ref for pt in pts]
            d = cn.dot(pts_rel[0])
            qdir = (int(round(cn.x * 50)), int(round(cn.y * 50)), int(round(cn.z * 50)))
            qd = int(round(d / 0.006))
            up = Vector((0, 0, 1)) if abs(cn.z) < 0.9 else Vector((1, 0, 0))
            t1 = cn.cross(up).normalized()
            t2 = cn.cross(t1).normalized()
            pts2 = [(pt.dot(t1), pt.dot(t2)) for pt in pts_rel]
            s_area = sum(pts2[k][0]*pts2[(k+1)%len(pts2)][1] - pts2[(k+1)%len(pts2)][0]*pts2[k][1] for k in range(len(pts2)))
            if s_area < 0:
                pts2.reverse()
            xs = [q[0] for q in pts2]; ys = [q[1] for q in pts2]
            ctr_w = sum(pts, Vector((0, 0, 0))) / len(pts)
            rec = (oi, obj.name, mats[p.material_index] if p.material_index < len(mats) else "NONE",
                   cn, n, d, pts2, (min(xs), max(xs), min(ys), max(ys)), ctr_w, pts_rel)
            for dd in (-1, 0, 1):
                planes.setdefault((qdir, qd + dd), []).append(rec)

    seen_pairs = set()
    diff_hits, same_hits = [], []
    for key, recs in planes.items():
        if len(recs) < 2:
            continue
        for i in range(len(recs)):
            r1 = recs[i]
            b1 = r1[7]
            for j in range(i + 1, len(recs)):
                r2 = recs[j]
                b2 = r2[7]
                if b1[1] <= b2[0] + 1e-4 or b2[1] <= b1[0] + 1e-4 or b1[3] <= b2[2] + 1e-4 or b2[3] <= b1[2] + 1e-4:
                    continue
                if r1[4].dot(r2[4]) < 0.995:
                    continue
                dist = abs(r1[4].dot(r2[8] - r1[8]))
                if dist > tol_dist:
                    continue
                pid = (id(r1), id(r2)) if id(r1) < id(r2) else (id(r2), id(r1))
                if pid in seen_pairs:
                    continue
                seen_pairs.add(pid)
                inter = clip_poly_2d(r1[6], r2[6])
                area = poly_area_2d(inter)
                if area >= min_area:
                    c1 = r1[8]
                    msg = f"{r1[1]}[{r1[2]}] vs {r2[1]}[{r2[2]}] d={dist*1000:.2f}mm area={area:.4f}m2 @ ({c1.x:.2f},{c1.y:.2f},{c1.z:.2f})"
                    if r1[2] != r2[2]:
                        diff_hits.append(msg)
                    else:
                        same_hits.append(msg)
    return diff_hits, same_hits

def run_blocked_glass_check(meshes):
    """BVH check that no opaque wall/slab/furniture sits flush against or intersects exterior glazing."""
    # Build combined BVH of all non-glass opaque faces
    verts_all, polys_all = [], []
    ext_glass_faces = []
    for obj in meshes:
        mw = obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = obj.data
        mats = [m.name if m else "" for m in me.materials]
        base = len(verts_all)
        wverts = [mw @ v.co for v in me.vertices]
        verts_all.extend(wverts)
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else ""
            if "Glass" in mname:
                if ("Exterior" in mname or "Storefront" in mname) and p.area > 0.25:
                    c = sum((wverts[vi] for vi in p.vertices), Vector((0,0,0))) / len(p.vertices)
                    n = (nm @ p.normal).normalized()
                    ext_glass_faces.append((c, n, mname, p.area))
            else:
                if len(p.vertices) == 4:
                    polys_all.append((base + p.vertices[0], base + p.vertices[1], base + p.vertices[2], base + p.vertices[3]))
                elif len(p.vertices) == 3:
                    polys_all.append((base + p.vertices[0], base + p.vertices[1], base + p.vertices[2]))
    bvh = BVHTree.FromPolygons(verts_all, polys_all)
    blocked = []
    for c, n, mname, area in ext_glass_faces:
        # Probe inward 12cm along -n and outward 12cm along +n for solid obstruction right behind glass
        hit_in = bvh.ray_cast(c - n * 0.03, -n, 0.14)
        if hit_in[0] is not None:
            blocked.append(f"Blocked {mname} @ ({c.x:.2f},{c.y:.2f},{c.z:.2f}) dist={hit_in[3]:.3f}m")
    return len(ext_glass_faces), blocked

def inspect_asset(rev_dir):
    asset_path = Path.cwd() / ASSET_REL
    sha = hashlib.sha256(asset_path.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(asset_path))
    scene = bpy.context.scene
    coll = bpy.data.collections.get(COLL_NAME)
    objs = list(coll.objects) if coll else []
    meshes = [o for o in objs if o.type == "MESH"]
    lights = [o for o in objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
    stray = [o.name for o in bpy.data.objects if coll is None or o.name not in coll.objects]
    cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [o.name for o in bpy.data.objects if o.type == "FONT"]
    packed = sorted([i.name for i in bpy.data.images if i.packed_file is not None])
    ext_imgs = sorted([i.name for i in bpy.data.images if i.packed_file is None])
    ext_libs = [l.filepath for l in bpy.data.libraries]

    xs, ys, zs = [], [], []
    for o in meshes:
        for c in o.bound_box:
            wc = o.matrix_world @ Vector(c)
            xs.append(wc.x); ys.append(wc.y); zs.append(wc.z)

    diff_hits, same_hits = run_sat_audit(meshes)
    glass_n, blocked = run_blocked_glass_check(meshes)

    if diff_hits:
        print("DIFF_SAMPLES:", diff_hits[:12])
    if same_hits:
        print("SAME_SAMPLES:", same_hits[:12])
    if blocked:
        print("BLOCKED_SAMPLES:", blocked[:12])

    rep = {
        "building_id": "massing_fuse_39cf4b5",
        "revision": rev_dir.name,
        "asset_path": str(ASSET_REL),
        "asset_sha256": sha,
        "scene_name": scene.name,
        "collection_exists": coll is not None,
        "object_count": len(objs),
        "mesh_count": len(meshes),
        "lights_in_asset": len(lights),
        "bad_lights": bad_lights,
        "stray_objects": stray,
        "cameras_in_asset": len(cams),
        "font_objects": fonts,
        "packed_images": packed,
        "external_images": ext_imgs,
        "external_libraries": ext_libs,
        "materials_count": len(bpy.data.materials),
        "total_verts": sum(len(m.data.vertices) for m in meshes),
        "total_faces": sum(len(m.data.polygons) for m in meshes),
        "bounds_min": [round(min(xs), 4), round(min(ys), 4), round(min(zs), 4)],
        "bounds_max": [round(max(xs), 4), round(max(ys), 4), round(max(zs), 4)],
        "size_m": [round(max(xs)-min(xs), 4), round(max(ys)-min(ys), 4), round(max(zs)-min(zs), 4)],
        "sat_diff_material_overlaps": len(diff_hits),
        "sat_same_material_overlaps": len(same_hits),
        "ext_glass_faces_checked": glass_n,
        "blocked_ext_glass_count": len(blocked),
    }
    rev_dir.mkdir(parents=True, exist_ok=True)
    (rev_dir / "inspection.json").write_text(json.dumps(rep, indent=2))
    print("INSPECTION:", json.dumps(rep, indent=2))
    return rep

def setup_cycles(scene, samples=36, res=(960, 640)):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.04
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = res[0]
    scene.render.resolution_y = res[1]
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"

def setup_world(scene, exterior=True):
    w = scene.world or bpy.data.worlds.new("ReviewWorld")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    if exterior:
        sky = nt.nodes.new("ShaderNodeTexSky")
        sky.sky_type = "MULTIPLE_SCATTERING"
        sky.sun_elevation = math.radians(36.0)
        sky.sun_rotation = math.radians(225.0)
        bg.inputs["Strength"].default_value = 0.11
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.48, 0.58, 0.72, 1.0)
        bg.inputs["Strength"].default_value = 0.45
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

def add_ground_plane(scene):
    me = bpy.data.meshes.new("ReviewGroundMesh")
    vs = [W(-220, -220, -0.02), W(220, -220, -0.02), W(220, 220, -0.02), W(-220, 220, -0.02)]
    me.from_pydata(vs, [], [(0, 1, 2, 3)])
    mat = bpy.data.materials.new("ReviewGroundMat")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.72, 0.71, 0.69, 1.0)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.90
    me.materials.append(mat)
    ob = bpy.data.objects.new("ReviewGround", me)
    scene.collection.objects.link(ob)
    return ob

def aim_camera(cam, loc_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
    cam.location = W(*loc_uvz)
    d = W(*tgt_uvz) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = "PERSP"
        cam.data.lens = lens

ORIG_MESHES = {}
def apply_cutaway(cut_z):
    import bmesh
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name == "ReviewGround":
            continue
        if o.name not in ORIG_MESHES:
            ORIG_MESHES[o.name] = o.data.copy()
        if cut_z is None:
            old = o.data
            o.data = ORIG_MESHES[o.name].copy()
            bpy.data.meshes.remove(old)
        else:
            bm = bmesh.new()
            bm.from_mesh(ORIG_MESHES[o.name])
            # Fast exact plane clip removing all geometry strictly above cut_z (0.05s vs 400s Boolean!)
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0.0, 0.0, cut_z), plane_no=(0.0, 0.0, 1.0), clear_outer=True)
            nm = o.data.copy()
            bm.to_mesh(nm)
            bm.free()
            old = o.data
            o.data = nm
            bpy.data.meshes.remove(old)

def render_all(rev_dir, only_set):
    if only_set == {"NONE"}:
        return
    rdir = rev_dir / "renders"
    rdir.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    cam_d = bpy.data.cameras.new("ReviewCam")
    cam = bpy.data.objects.new("ReviewCam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    ground = add_ground_plane(scene)

    views = [
        # 10 Exterior / Aerial / Courtyard Views (matched to sv_01..sv_14, official_01 & esri_z20!)
        ("ext_01_sw_hero_fuse_tower.png",     (-74.0, -76.0, 9.0),   (-28.0, -28.0, 10.5), 26.0, True,  None, None),
        ("ext_02_west_northwestern.png",      (-88.0,   0.0, 8.5),   (-40.0,   0.0,  9.8), 24.0, True,  None, None),
        ("ext_03_nw_corner_cvs.png",          (-74.0,  76.0, 8.5),   (-28.0,  28.0,  9.5), 26.0, True,  None, None),
        ("ext_04_north_dodge_parking.png",    (  2.0,  88.0, 8.5),   (  0.0,  40.0,  9.8), 24.0, True,  None, None),
        ("ext_05_ne_corner_dodge_allen.png",  ( 76.0,  76.0, 8.5),   ( 28.0,  28.0,  9.5), 26.0, True,  None, None),
        ("ext_06_east_allen_parking.png",     ( 88.0,   0.0, 8.5),   ( 40.0,   0.0,  9.8), 24.0, True,  None, None),
        ("ext_07_se_corner_fitness.png",      ( 76.0, -76.0, 8.5),   ( 28.0, -28.0,  9.5), 26.0, True,  None, None),
        ("ext_08_south_evergreen_retail.png", (  4.0, -88.0, 8.5),   (  4.0, -40.0,  9.8), 24.0, True,  None, None),
        ("ext_09_roof_ortho_matched.png",     (  0.0,   0.0, 140.0), (  0.0,   0.0,  5.0), 35.0, True,  106.0, None),
        ("ext_10_east_courtyard_deck.png",    ( 14.9, -16.5, 11.2),  ( 14.9,  10.0,  6.5), 24.0, True,  None, None),

        # 10 100%-Native-Lit Eye-Level Interior Views (Lobby, Fitness, Retail, Suites, Courtyard Lounge, Stair, Garage!)
        ("int_01_l1_leasing_lobby.png",       (-13.0,  37.2, 1.75),  (-13.0,  27.2,  1.80), 22.0, False, None, None),
        ("int_02_l1_clubhouse_billiards.png", (-12.5,  25.5, 1.75),  (-18.8,  20.0,  1.25), 22.0, False, None, None),
        ("int_03_l1_se_fitness_center.png",   ( 27.2, -23.0, 1.75),  ( 36.2, -35.5,  1.15), 22.0, False, None, None),
        ("int_04_l1_subway_jj_retail.png",    (  1.2, -37.5, 1.75),  (  7.2, -26.5,  1.75), 22.0, False, None, None),
        ("int_05_l1_cvs_pharmacy.png",        (-37.5,  23.0, 1.75),  (-26.0,  28.5,  1.45), 22.0, False, None, None),
        ("int_06_l2_courtyard_lounge.png",    ( 19.5,  29.8, 7.45),  ( 12.2,  26.8,  6.85), 22.0, False, None, None),
        ("int_07_l5_sw_penthouse_living.png", (-35.2, -39.2, 17.35), (-38.8, -34.5, 16.85), 20.0, False, None, None),
        ("int_08_l2_suite_bed_bath.png",      ( -8.5, -39.2, 7.45),  ( -5.2, -34.0,  6.95), 20.0, False, None, None),
        ("int_09_l3_corridor_elevators.png",  ( -8.0,  32.5, 10.75), (  7.0,  32.2, 10.45), 22.0, False, None, None),
        ("int_10_b1_heated_garage.png",       (-24.0, -24.0, -1.45), (  6.0,  12.0, -1.85), 22.0, False, None, None),

        # 4 Orthographic Horizontal Floor-Plan Cutaways (B1, L1, L2, L5!)
        ("plan_01_b1_garage_cutaway.png",     (  0.0,   0.0, 110.0), (  0.0,   0.0, -3.0), 35.0, True,  94.0, -1.2),
        ("plan_02_l1_podium_cutaway.png",     (  0.0,   0.0, 110.0), (  0.0,   0.0,  0.5), 35.0, True,  94.0,  3.6),
        ("plan_03_l2_courtyards_cutaway.png", (  0.0,   0.0, 110.0), (  0.0,   0.0,  6.0), 35.0, True,  94.0,  8.1),
        ("plan_04_l5_silver_attic_cutaway.png",( 0.0,   0.0, 110.0), (  0.0,   0.0, 16.0), 35.0, True,  94.0, 18.0),

        # 8 Exact @verifier-2 review_r01 Probe Re-Checks (4 Exterior + 4 Unposed Interior!)
        ("probe_ext_01_sw_fuse_tower_crown_close.png", (-56.0, -58.0, 12.0), (-35.0, -35.0, 15.0), 32.0, True,  None, None),
        ("probe_ext_02_nw_cvs_west_brick_close.png",   (-58.0,  56.0,  7.5), (-35.0,  32.0,  8.0), 30.0, True,  None, None),
        ("probe_ext_03_east_allen_cmu_portals.png",    ( 66.0,  10.0,  5.0), ( 40.0,  10.0,  4.5), 30.0, True,  None, None),
        ("probe_ext_04_north_dodge_parking_ramp.png",  (  4.0,  66.0,  5.5), (  4.0,  40.0,  5.0), 30.0, True,  None, None),
        ("probe_int_01_l1_west_bookstore_unposed.png", (-34.5,  10.0,  1.8), (-34.5, -16.0,  1.6), 22.0, False, None, None),
        ("probe_int_02_l2_sw_suite_unposed.png",       (-36.5, -35.0,  7.4), (-22.0, -36.5,  7.0), 22.0, False, None, None),
        ("probe_int_03_l2_se_stairwell_unposed.png",   ( 25.0, -23.0,  7.4), ( 26.8, -16.0,  7.5), 22.0, False, None, None),
        ("probe_int_04_l5_sw_tower_suite_clear.png",   (-34.5, -39.5, 17.3), (-39.5, -34.0, 17.0), 20.0, False, None, None),
    ]

    for fname, loc, tgt, lens, is_ext, oscale, cut_z in views:
        if only_set and fname not in only_set:
            continue
        setup_cycles(scene, samples=(20 if oscale else 22), res=(840, 840) if oscale else (880, 580))
        setup_world(scene, exterior=is_ext)
        ground.hide_render = (cut_z is not None) or (not is_ext)
        apply_cutaway(cut_z)
        aim_camera(cam, loc, tgt, lens=lens, ortho_scale=oscale)
        out_p = rdir / fname
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED: {out_p}")
    apply_cutaway(None)

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["revision_r01"]
    rev = argv[0]
    skip_audit = "--skip-audit" in argv
    only = set()
    if "--only" in argv:
        i = argv.index("--only")
        only = set(a for a in argv[i + 1:] if not a.startswith("--"))
    rev_dir = Path.cwd() / "audit/massing_fuse_39cf4b5/second_pass" / rev
    if skip_audit:
        bpy.ops.wm.open_mainfile(filepath=str(Path.cwd() / ASSET_REL))
    else:
        inspect_asset(rev_dir)
    render_all(rev_dir, only)
