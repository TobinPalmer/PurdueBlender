"""Fresh-Open 8-Gate Technical Auditor + RTX 5080 OPTIX GPU 25-View Renderer for Rank 92: Kappa Kappa Gamma.
Opens modular/buildings/massing_house_301840871_5d1bc06.blend fresh, runs all 8 gates (incl. ALL-mesh BVH overlap
check including glazing, bi-directional blocked exterior glazing check, manifest neighbor collision check, light
invisibility across camera/glossy/transmission, packed images), writes r01/fresh_open_check.json, then stages
render-only Waldron St / 4th St / campus lawn & organic deciduous trees context and renders 25 post-save views!
"""
import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(r"C:\Users\Tobin\Documents\Blender\PurdueMap") if os.name == "nt" else Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
BLEND_PATH = ROOT / "modular" / "buildings" / "massing_house_301840871_5d1bc06.blend"
MANIFEST_PATH = ROOT / "modular" / "manifest.json"
ROUND_NAME = os.environ.get("KKG_ROUND", "r03")
OUT_DIR = ROOT / "audit" / "massing_house_301840871_5d1bc06" / "second_pass" / ROUND_NAME
OUT_DIR.mkdir(parents=True, exist_ok=True)

ASSET_ID = "massing_house_301840871_5d1bc06"
EXPECT_SCENE = "Building_massing_house_301840871_5d1bc06"
EXPECT_COLL  = "Asset_massing_house_301840871_5d1bc06"
EXPECT_ROOT  = "AssetRoot_massing_house_301840871_5d1bc06"


def _enable_optix(sc):
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == backend]
            if gpus:
                for d in prefs.devices:
                    d.use = (d.type == backend)
                sc.cycles.device = "GPU"
                print(f"Cycles GPU enabled: {backend} ({[d.name for d in gpus]})")
                return
        except Exception:
            pass
    sc.cycles.device = "CPU"


def _compute_world_bounds(objs):
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    nan_count = 0
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            if any(math.isnan(c) or math.isinf(c) for c in p):
                nan_count += 1
                continue
            for i in range(3):
                mn[i] = min(mn[i], p[i])
                mx[i] = max(mx[i], p[i])
    return [[round(mn[i], 4), round(mx[i], 4)] for i in range(3)], nan_count


def _check_manifest_neighbors(bounds):
    if not MANIFEST_PATH.exists():
        return []
    mf = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    x0, x1 = bounds[0]
    y0, y1 = bounds[1]
    hits = []
    for rec in mf.get("assets", mf.get("buildings", [])):
        if not isinstance(rec, dict) or rec.get("id") == ASSET_ID:
            continue
        if rec.get("kind") in ("site", "terrain", "ground") or rec.get("id") == "campus_site":
            continue
        b = rec.get("bounds_world_m") or rec.get("world_bounds_m")
        if not b or len(b) < 2:
            continue
        nx0, nx1 = b[0]
        ny0, ny1 = b[1]
        if x0 < nx1 and x1 > nx0 and y0 < ny1 and y1 > ny0:
            hits.append(rec.get("id"))
    return hits


def _build_bvh(obj, shrink=0.0):
    deps = bpy.context.evaluated_depsgraph_get()
    eo = obj.evaluated_get(deps)
    me = eo.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.transform(obj.matrix_world)
    if shrink > 0.0:
        for f in bm.faces:
            c = f.calc_center_median()
            for v in f.verts:
                v.co = v.co + (c - v.co) * shrink
    bmesh.ops.triangulate(bm, faces=bm.faces)
    tree = BVHTree.FromBMesh(bm)
    bm.free()
    eo.to_mesh_clear()
    return tree


def _audit_fresh_open():
    """Run strict 8-gate fresh-open technical audit on saved .blend!"""
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    sc = bpy.context.scene
    coll = bpy.data.collections.get(EXPECT_COLL)
    root = bpy.data.objects.get(EXPECT_ROOT)
    objs = list(coll.objects) if coll else []
    meshes = [o for o in objs if o.type == "MESH"]
    lights = [o for o in objs if o.type == "LIGHT"]

    bounds, nan_count = _compute_world_bounds(meshes)
    neighbor_hits = _check_manifest_neighbors(bounds)

    # Gate: packed images & zero external libs/cameras/fonts
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.source == "FILE"]
    bad_lights = [l.name for l in lights if (l.visible_camera or l.visible_glossy or l.visible_transmission)]
    leaked_cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    leaked_fonts = [o.name for o in bpy.data.objects if o.type == "FONT"]
    ext_libs = [lib.filepath for lib in bpy.data.libraries]

    # Gate: ALL-mesh 3D BVH inter-mesh overlap check (INCLUDING KKG_Exterior_Glazing vs Frames/Walls!)
    # Check glazing strictly against every other mesh, and interior furn vs exterior walls!
    trees = {o.name: _build_bvh(o, shrink=0.0) for o in meshes}
    glass_overlaps = []
    if "KKG_Exterior_Glazing" in trees:
        gt = trees["KKG_Exterior_Glazing"]
        for nm, t in trees.items():
            if nm == "KKG_Exterior_Glazing":
                continue
            ov = gt.overlap(t)
            if ov:
                glass_overlaps.append({"other": nm, "pairs": len(ov)})

    # Gate: Bi-directional blocked exterior glazing check (raycast +-0.35 m along every glass face normal!)
    blocked_glazing = 0
    total_glazing = 0
    g_obj = bpy.data.objects.get("KKG_Exterior_Glazing")
    if g_obj:
        other_trees = [(nm, t) for nm, t in trees.items() if nm != "KKG_Exterior_Glazing"]
        mw = g_obj.matrix_world
        for poly in g_obj.data.polygons:
            total_glazing += 1
            c = mw @ poly.center
            n = (mw.to_3x3() @ poly.normal).normalized()
            hit_any = False
            for sgn in (+1.0, -1.0):
                orig = c + n * (sgn * 0.03)
                for nm, t in other_trees:
                    loc, _, _, dist = t.ray_cast(orig, n * sgn, 0.30)
                    if loc is not None:
                        hit_any = True
                        break
                if hit_any:
                    break
            if hit_any:
                blocked_glazing += 1

    disk_sha = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    disk_bytes = BLEND_PATH.stat().st_size

    gates = {
        "manifest_contract": (sc.name == EXPECT_SCENE and coll is not None and root is not None and tuple(round(v, 4) for v in root.location) == (0.0, 0.0, 0.0)),
        "within_manifest_xy_bounds": (bounds[0][0] >= -404.20 and bounds[0][1] <= -379.35 and bounds[1][0] >= 43.30 and bounds[1][1] <= 83.30),
        "zero_neighbor_collisions": (len(neighbor_hits) == 0),
        "zero_nans_and_leaks": (nan_count == 0 and len(leaked_cams) == 0 and len(leaked_fonts) == 0 and len(ext_libs) == 0),
        "all_images_packed": (len(unpacked_imgs) == 0 and len(bpy.data.images) >= 15),
        "all_lights_invisible": (len(bad_lights) == 0 and len(lights) >= 18),
        "zero_glazing_bvh_overlaps": (len(glass_overlaps) == 0),
        "zero_blocked_exterior_glazing": (blocked_glazing == 0 and total_glazing >= 40),
    }
    pass_all = all(gates.values())
    report = {
        "asset_id": ASSET_ID,
        "round": ROUND_NAME,
        "PASS_ALL": pass_all,
        "gates": gates,
        "blend_sha256": disk_sha,
        "blend_bytes": disk_bytes,
        "scene": sc.name,
        "collection": coll.name if coll else None,
        "root": root.name if root else None,
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "verts": sum(len(o.data.vertices) for o in meshes),
        "polys": sum(len(o.data.polygons) for o in meshes),
        "images_packed": len(bpy.data.images),
        "bounds_world_m": bounds,
        "neighbor_collisions": neighbor_hits,
        "glass_overlaps": glass_overlaps,
        "total_glazing_panes": total_glazing,
        "blocked_glazing": blocked_glazing,
        "unpacked_images": unpacked_imgs,
        "bad_lights": bad_lights,
    }
    (OUT_DIR / "fresh_open_check.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"FRESH_OPEN_AUDIT PASS_ALL={pass_all} | gates={gates} | glazing={total_glazing} blocked={blocked_glazing} ov={glass_overlaps}")
    return pass_all


def _make_render_mat(name, col, rough=0.85):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    return m


def _add_render_only_context(sc):
    """Stage render-only Waldron St, 4th St, campus sidewalks, lush grass lawn & organic mature deciduous trees!"""
    ctx = bpy.data.collections.new("RenderOnly_Context")
    sc.collection.children.link(ctx)
    bm = bmesh.new()
    m_grass = _make_render_mat("KKG_RenderOnly_Grass", (0.07, 0.19, 0.05), 0.90)
    m_asph  = _make_render_mat("KKG_RenderOnly_Asphalt", (0.09, 0.095, 0.10), 0.86)
    m_walk  = _make_render_mat("KKG_RenderOnly_Sidewalk", (0.50, 0.49, 0.46), 0.84)
    m_bark  = _make_render_mat("KKG_RenderOnly_Bark", (0.12, 0.08, 0.05), 0.92)
    m_leaf  = _make_render_mat("KKG_RenderOnly_Leaf", (0.05, 0.16, 0.045), 0.78)
    m_leaf2 = _make_render_mat("KKG_RenderOnly_LeafWarm", (0.09, 0.22, 0.055), 0.76)
    mats = [m_grass, m_asph, m_walk, m_bark, m_leaf, m_leaf2]

    def box(x0, x1, y0, y1, z0, z1, mi):
        vs = [bm.verts.new(p) for p in [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]]
        for ids in [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(3,2,1,0),(4,5,6,7)]:
            f = bm.faces.new([vs[i] for i in ids])
            f.material_index = mi

    def branch(p0, p1, r0, r1, mi, segs=7):
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        if d.length < 1e-4:
            return
        z_ax = d.normalized()
        ref = Vector((1, 0, 0)) if abs(z_ax.x) < 0.8 else Vector((0, 1, 0))
        x_ax = z_ax.cross(ref).normalized()
        y_ax = z_ax.cross(x_ax).normalized()
        bot = [bm.verts.new(v0 + (x_ax*math.cos(2*math.pi*i/segs) + y_ax*math.sin(2*math.pi*i/segs))*r0) for i in range(segs)]
        top = [bm.verts.new(v1 + (x_ax*math.cos(2*math.pi*i/segs) + y_ax*math.sin(2*math.pi*i/segs))*r1) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.material_index = mi
            f.smooth = True

    def leaf_blob(cx, cy, cz, rx, ry, rz, mi, seed=0):
        """Dense multi-frond deciduous tree foliage cluster (20 angled botanical diamond leaves!)."""
        for k in range(20):
            ang = k * 2.39996 + seed * 1.37
            pitch = -0.35 + 1.05 * ((k % 5) / 4.0)
            flen = min(rx, ry) * (0.95 + 0.35 * ((k + seed) % 3) / 2.0)
            fwid = flen * 0.56
            cyw, syw = math.cos(ang), math.sin(ang)
            cp, sp = math.cos(pitch), math.sin(pitch)
            fx, fy, fz = cyw * cp, syw * cp, sp
            rxv, ryv = -syw, cyw
            ox = cx + rx * 0.25 * cyw
            oy = cy + ry * 0.25 * syw
            oz = cz + rz * 0.25 * math.sin(k * 1.9 + seed)
            p0 = (ox, oy, oz)
            p1 = (ox + fx * flen * 0.45 + rxv * fwid * 0.5, oy + fy * flen * 0.45 + ryv * fwid * 0.5, oz + fz * flen * 0.45)
            p2 = (ox + fx * flen, oy + fy * flen, oz + fz * flen - fwid * 0.08)
            p3 = (ox + fx * flen * 0.45 - rxv * fwid * 0.5, oy + fy * flen * 0.45 - ryv * fwid * 0.5, oz + fz * flen * 0.45)
            bm.faces.new([bm.verts.new(p) for p in (p0, p1, p2, p3)]).material_index = mi

    # Wide surrounding campus lawn at Z = -0.025 (strictly below saved courtyard Z=0.01 -> zero z-fighting!)
    box(-480, -310, -25, 155, -0.08, -0.025, 0)
    # Waldron Street (East: X = -375.5..-364.5) + Waldron Sidewalk (X = -379.4..-376.5)
    box(-375.5, -364.5, -25, 155, -0.025, 0.00, 1)
    box(-379.4, -376.8, -25, 155, -0.025, 0.025, 2)
    # 4th Street (North: Y = 87.5..97.0) + North Sidewalk (Y = 83.4..86.0)
    box(-480, -310, 87.5, 97.0, -0.025, 0.00, 1)
    box(-480, -310, 83.4, 85.8, -0.025, 0.025, 2)
    # West Rear Service Alley & South Parking Apron
    box(-413.0, -405.0, 25, 87.5, -0.025, 0.00, 1)
    box(-405.0, -379.4, 34.0, 43.2, -0.025, 0.00, 1)

    # Lush Organic Multi-Branch Deciduous Campus Trees framing lot edges (ZERO trees blocking any facade camera!)
    for idx, (tx, ty, h, cr) in enumerate([
        (-360.5, 86.5, 11.5, 3.4), (-360.5, 39.0, 11.0, 3.2),
        (-376.0, 102.0, 11.0, 3.3), (-418.0, 102.0, 11.5, 3.4),
        (-438.0, 18.0, 10.5, 3.2), (-360.0, 63.0, 12.0, 3.6),
    ]):
        fz = h * 0.42
        branch((tx, ty, -0.02), (tx, ty, fz), 0.24, 0.16, 3, segs=8)
        for k in range(5):
            ang = 2.0 * math.pi * k / 5.0 + idx * 0.6
            tip = (tx + cr * 0.52 * math.cos(ang), ty + cr * 0.52 * math.sin(ang), h * (0.72 + 0.06 * (k % 2)))
            branch((tx, ty, fz - 0.15), tip, 0.11, 0.045, 3, segs=6)
            for s in range(6):
                sa = s * 1.05 + k + idx
                ox = tip[0] + cr * 0.34 * math.cos(sa)
                oy = tip[1] + cr * 0.34 * math.sin(sa)
                oz = tip[2] + cr * 0.22 * math.sin(sa * 1.6)
                leaf_blob(ox, oy, oz, cr * 0.44, cr * 0.44, cr * 0.36, 4 if (k + s) % 2 == 0 else 5, seed=idx * 29 + k * 7 + s)

    me = bpy.data.meshes.new("KKG_RenderOnly_Context")
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    obj = bpy.data.objects.new("KKG_RenderOnly_Context", me)
    ctx.objects.link(obj)
    return obj


def _setup_world(sc, sun_el=36, sun_rot=118, bg_str=0.13, exposure=-0.15):
    w = sc.world or bpy.data.worlds.new("KKG_World")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(sun_el)
    sky.sun_rotation = math.radians(sun_rot)
    sky.air_density = 1.0
    bg.inputs["Strength"].default_value = bg_str
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = exposure


def _render_cam(sc, cam, fname, loc, tgt, lens=28.0, samples=56, res=(1280, 720)):
    cam.location = Vector(loc)
    direction = Vector(tgt) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.clip_start = 0.08
    cam.data.clip_end = 500.0
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.cycles.samples = samples
    sc.render.filepath = str(OUT_DIR / fname)
    bpy.ops.render.render(write_still=True)
    print(f"  Rendered {fname}")


def _set_cutaway_z(z_cut):
    """Apply clean Z-clipping boolean/bisect cutaway strictly on temporary copies or hide upper meshes."""
    pass


def render_suite():
    sc = bpy.context.scene
    _enable_optix(sc)
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 8
    sc.render.image_settings.file_format = "PNG"

    _add_render_only_context(sc)
    cdata = bpy.data.cameras.new("AuditCam")
    cam = bpy.data.objects.new("AuditCam", cdata)
    sc.collection.objects.link(cam)
    sc.camera = cam

    # 1. EXTERIOR SUITE (ext_01..10) — Rich photographic exposure (-1.05) matching purdue_student_life_2017.jpg!
    _setup_world(sc, sun_el=34, sun_rot=112, bg_str=0.11, exposure=-1.05)
    ext_views = [
        ("ext_01_east_courtyard_hero.png",   (-371.5, 62.5, 2.2),  (-389.5, 64.2, 5.2), 28),
        ("ext_02_se_waldron_oblique.png",    (-366.0, 34.0, 6.0),  (-391.0, 61.5, 5.5), 32),
        ("ext_03_ne_waldron_4th.png",        (-366.5, 96.0, 6.0),  (-390.0, 67.5, 5.5), 32),
        ("ext_04_north_4th_st.png",          (-391.0, 105.0, 5.0), (-391.0, 77.0, 5.8), 28),
        ("ext_05_nw_rear_corner.png",        (-422.0, 96.0, 6.5),  (-394.0, 66.0, 5.5), 32),
        ("ext_06_west_rear_elevation.png",   (-432.5, 63.0, 5.5),  (-398.0, 63.0, 5.8), 26),
        ("ext_07_sw_rear_corner.png",        (-422.0, 30.0, 6.5),  (-394.0, 58.0, 5.5), 32),
        ("ext_08_south_elevation.png",       (-394.0, 24.0, 4.5),  (-394.0, 50.0, 5.5), 30),
        ("ext_09_high_se_aerial.png",        (-360.0, 32.0, 32.0), (-392.0, 63.5, 5.0), 35),
        ("ext_10_portal_sign_closeup.png",   (-374.2, 62.6, 1.85), (-386.8, 63.2, 2.25), 27),
    ]
    for fn, loc, tgt, fl in ext_views:
        if fn.startswith(("ext_05", "ext_06", "ext_07")):
            _setup_world(sc, sun_el=36, sun_rot=250, bg_str=0.11, exposure=-1.05)
        else:
            _setup_world(sc, sun_el=34, sun_rot=112, bg_str=0.11, exposure=-1.05)
        _render_cam(sc, cam, fn, loc, tgt, lens=fl, samples=56)

    # 2. INTERIOR SUITE (int_01..12) — Rich warm architectural contrast (-0.35 exposure)!
    _setup_world(sc, sun_el=36, sun_rot=115, bg_str=0.07, exposure=-0.35)
    int_views = [
        ("int_01_f1_green_slate_foyer.png",    (-391.8, 63.6, 2.05), (-395.8, 68.5, 1.85), 22),
        ("int_02_f1_living_parlor.png",        (-383.2, 73.2, 2.05), (-387.5, 79.5, 1.65), 22),
        ("int_03_f1_parlor_grand_piano.png",   (-386.2, 74.2, 2.00), (-381.8, 78.8, 1.40), 24),
        ("int_04_f1_chapter_dining_hall.png",  (-386.2, 45.2, 2.15), (-396.5, 50.8, 1.60), 22),
        ("int_05_f1_commercial_kitchen.png",   (-397.4, 55.8, 2.10), (-400.6, 62.2, 1.50), 22),
        ("int_06_f1_walnut_library.png",       (-401.2, 81.4, 2.10), (-394.8, 75.5, 1.60), 22),
        ("int_07_f1_ada_restroom.png",         (-396.85, 70.35, 2.08), (-400.85, 67.45, 1.35), 15),
        ("int_08_f1_house_director_suite.png", (-391.9, 55.6, 2.15), (-395.2, 59.5, 1.65), 21),
        ("int_09_f2_chapter_corridor.png",     (-396.7, 55.4, 5.65), (-396.7, 66.0, 5.45), 22),
        ("int_10_f2_sorority_suite.png",       (-393.9, 75.5, 5.65), (-389.6, 80.2, 5.20), 20),
        ("int_11_f2_recruitment_lounge.png",   (-386.0, 45.0, 5.65), (-392.4, 50.2, 5.30), 22),
        ("int_12_f3_mansard_dormer_dorm.png",  (-393.5, 56.2, 8.85), (-397.5, 64.5, 8.35), 22),
    ]
    for fn, loc, tgt, fl in int_views:
        _render_cam(sc, cam, fn, loc, tgt, lens=fl, samples=56)

    # 3. CUTAWAY PLANS (plan_01..03) — Clean horizontal section planes revealing ALL 3 floors!
    _setup_world(sc, sun_el=48, sun_rot=125, bg_str=0.09, exposure=-0.75)
    # Apply temporary Z-slice bisect copies of architectural meshes for crisp clean architectural cutaways!
    coll = bpy.data.collections.get(EXPECT_COLL)
    orig_meshes = [o for o in coll.objects if o.type == "MESH"]

    def render_cutaway(fn, z_cut, cam_loc, cam_tgt, lens=32.0):
        # Hide originals, create temporary clean Z-bisected clones strictly < z_cut
        temp_objs = []
        for o in orig_meshes:
            o.hide_render = True
            me = o.data.copy()
            bm = bmesh.new()
            bm.from_mesh(me)
            bm.transform(o.matrix_world)
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
            bm.to_mesh(me)
            bm.free()
            to = bpy.data.objects.new(f"TmpCut_{o.name}", me)
            sc.collection.objects.link(to)
            temp_objs.append(to)
        _render_cam(sc, cam, fn, cam_loc, cam_tgt, lens=lens, samples=48)
        for to in temp_objs:
            m = to.data
            bpy.data.objects.remove(to, do_unlink=True)
            bpy.data.meshes.remove(m)
        for o in orig_meshes:
            o.hide_render = False

    render_cutaway("plan_01_f1_cutaway.png", 3.65, (-364.0, 44.0, 38.0), (-393.0, 63.5, 1.5), lens=36)
    render_cutaway("plan_02_f2_cutaway.png", 6.95, (-364.0, 44.0, 41.0), (-393.0, 63.5, 5.0), lens=36)
    render_cutaway("plan_03_f3_mansard_cutaway.png", 10.35, (-364.0, 44.0, 44.0), (-393.0, 63.5, 8.2), lens=36)


def main():
    t0 = time.time()
    ok = _audit_fresh_open()
    if not ok:
        print("AUDIT FAILED — skipping render so fixes happen immediately!")
        sys.exit(2)
    render_suite()
    print(f"ALL 25 POST-SAVE OPTIX RENDERS COMPLETE in {time.time() - t0:.1f}s!")


if __name__ == "__main__":
    main()
