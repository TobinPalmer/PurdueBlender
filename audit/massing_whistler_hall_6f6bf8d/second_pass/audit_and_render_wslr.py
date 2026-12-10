"""Fresh-open 7-Gate Audit + 25 Post-Save GPU OPTIX Cycles Renders for Rank 78: Whistler Hall (massing_whistler_hall_6f6bf8d)."""
import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

REPO_ROOT = Path(__file__).resolve().parents[3]
ASSET_ID = "massing_whistler_hall_6f6bf8d"
BLEND_PATH = REPO_ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"
AUDIT_ROOT = REPO_ROOT / "audit" / ASSET_ID / "second_pass"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _extract_components(obj):
    """Decompose a mesh into connected solid components (skipping single-sheet thin quads)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    bm.faces.ensure_lookup_table()
    visited = set()
    comps = []
    for f in bm.faces:
        if f.index in visited:
            continue
        stack = [f]
        comp_faces = []
        visited.add(f.index)
        while stack:
            cur = stack.pop()
            comp_faces.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf.index not in visited:
                        visited.add(nf.index)
                        stack.append(nf)
        if len(comp_faces) < 4:
            continue  # Skip single-sheet decals/glass/sign faces
        verts = []
        vmap = {}
        polys = []
        mn = Vector((1e9, 1e9, 1e9))
        mx = Vector((-1e9, -1e9, -1e9))
        for cf in comp_faces:
            poly = []
            for v in cf.verts:
                if v.index not in vmap:
                    vmap[v.index] = len(verts)
                    co = v.co.copy()
                    verts.append(co)
                    for k in range(3):
                        mn[k] = min(mn[k], co[k])
                        mx[k] = max(mx[k], co[k])
                poly.append(vmap[v.index])
            if len(poly) == 3:
                polys.append(tuple(poly))
            elif len(poly) == 4:
                polys.append((poly[0], poly[1], poly[2]))
                polys.append((poly[0], poly[2], poly[3]))
        sz = mx - mn
        if min(sz.x, sz.y, sz.z) < 0.005:
            continue
        comps.append((obj.name, mn, mx, verts, polys))
    bm.free()
    return comps


def run_sat_overlap_check(mesh_objs):
    """Exact 3D shrunken-box BVH overlap check across all architectural solid components (0.003 m inset)."""
    comps = []
    for o in mesh_objs:
        if "Foliage" in o.name or "Glazing" in o.name:
            continue
        comps.extend(_extract_components(o))
    # Build slightly shrunken (3 mm) BVHTrees to separate true volume intersections from legal flush contacts
    trees = []
    for name, mn, mx, verts, polys in comps:
        ctr = 0.5 * (mn + mx)
        sz = mx - mn
        sx = max(0.01, (sz.x - 0.006) / sz.x)
        sy = max(0.01, (sz.y - 0.006) / sz.y)
        szf = max(0.01, (sz.z - 0.006) / sz.z)
        s_verts = [Vector((ctr.x + (v.x - ctr.x) * sx, ctr.y + (v.y - ctr.y) * sy, ctr.z + (v.z - ctr.z) * szf)) for v in verts]
        trees.append((name, mn, mx, BVHTree.FromPolygons(s_verts, polys)))
    hits = []
    n = len(trees)
    for i in range(n):
        n1, mn1, mx1, t1 = trees[i]
        for j in range(i + 1, n):
            n2, mn2, mx2, t2 = trees[j]
            if mx1.x <= mn2.x + 0.006 or mx2.x <= mn1.x + 0.006: continue
            if mx1.y <= mn2.y + 0.006 or mx2.y <= mn1.y + 0.006: continue
            if mx1.z <= mn2.z + 0.006 or mx2.z <= mn1.z + 0.006: continue
            ov = t1.overlap(t2)
            if ov:
                hits.append({
                    "a": n1, "b": n2,
                    "a_bounds": [round(mn1.x, 3), round(mx1.x, 3), round(mn1.y, 3), round(mx1.y, 3), round(mn1.z, 3), round(mx1.z, 3)],
                    "b_bounds": [round(mn2.x, 3), round(mx2.x, 3), round(mn2.y, 3), round(mx2.y, 3), round(mn2.z, 3), round(mx2.z, 3)],
                })
    return len(comps), hits


def run_glazing_check(coll):
    gl_obj = bpy.data.objects.get("WSLR_Ext_Glazing")
    if gl_obj is None:
        return 0, [{"err": "Missing WSLR_Ext_Glazing"}]
    # Build combined BVH of all solid architectural meshes (excluding foliage & glazing itself)
    bm_all = bmesh.new()
    for o in coll.objects:
        if o.type != "MESH" or "Glazing" in o.name or "Foliage" in o.name:
            continue
        tmp = bmesh.new()
        tmp.from_mesh(o.data)
        tmp.transform(o.matrix_world)
        for v in tmp.verts:
            bm_all.verts.new(v.co)
        bm_all.verts.ensure_lookup_table()
        off = len(bm_all.verts) - len(tmp.verts)
        for f in tmp.faces:
            try:
                bm_all.faces.new([bm_all.verts[off + v.index] for v in f.verts])
            except ValueError:
                pass
        tmp.free()
    bvh = BVHTree.FromBMesh(bm_all)
    bm_all.free()

    bm_g = bmesh.new()
    bm_g.from_mesh(gl_obj.data)
    bm_g.transform(gl_obj.matrix_world)
    blocked = []
    n_panes = len(bm_g.faces)
    for f in bm_g.faces:
        ctr = f.calc_center_median()
        nrm = f.normal.normalized()
        # Outward raycast (0.09..0.55 m) & Inward raycast (0.09..0.30 m)
        for direction, dist, label in ((nrm, 0.55, "outward"), (-nrm, 0.30, "inward")):
            loc, _, _, d = bvh.ray_cast(ctr + direction * 0.09, direction, dist)
            if loc is not None:
                blocked.append({
                    "face": f.index, "dir": label, "dist": round(d + 0.09, 3),
                    "ctr": [round(ctr.x, 3), round(ctr.y, 3), round(ctr.z, 3)],
                    "hit": [round(loc.x, 3), round(loc.y, 3), round(loc.z, 3)],
                })
    bm_g.free()
    return n_panes, blocked


def run_fresh_audit(out_dir: Path):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    coll = bpy.data.collections.get(COLL_NAME)
    root = bpy.data.objects.get(ROOT_NAME)
    objs = list(coll.objects) if coll else []
    meshes = [o for o in objs if o.type == "MESH"]
    lights = [o for o in objs if o.type == "LIGHT"]

    bad_lights = [o.name for o in lights if (o.data.type != "AREA" or o.visible_camera or o.visible_glossy or o.visible_transmission or o.visible_shadow)]
    unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None]
    cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [f.name for f in bpy.data.fonts if f.name != "Bfont Regular"]
    strays = [o.name for o in bpy.data.objects if coll is None or o.name not in coll.objects]
    unparented = [o.name for o in objs if o != root and o.parent != root]

    # Exact Shell + Greenhouse Bounds Check (matching Purdue GIS FID 84 local ring!)
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    for nm in ("WSLR_Ext_Shell", "WSLR_Ext_Greenhouse"):
        o = bpy.data.objects.get(nm)
        if o:
            for c in o.bound_box:
                wc = o.matrix_world @ Vector(c)
                for k in range(3):
                    mn[k] = min(mn[k], wc[k]); mx[k] = max(mx[k], wc[k])

    n_comps, sat_hits = run_sat_overlap_check(meshes)
    n_panes, blocked_glazing = run_glazing_check(coll)

    bounds_ok = (abs(mn.x - (-15.85)) < 0.08 and abs(mx.x - 15.85) < 0.08 and
                 abs(mn.y - (-43.39)) < 0.08 and abs(mx.y - 43.39) < 0.08 and
                 abs(mn.z - 0.0) < 0.05 and abs(mx.z - 10.85) < 0.10)

    gates = {
        "scene_and_collection_ok": (scene.name == SCENE_NAME and coll is not None and root is not None and root.location.length < 1e-5),
        "bounds_match_gis_fid84_local": bounds_ok,
        "lights_all_invisible_area": (len(lights) >= 16 and len(bad_lights) == 0),
        "images_all_packed": (len(bpy.data.images) == 20 and len(unpacked_imgs) == 0),
        "zero_leaks": (len(cameras) == 0 and len(fonts) == 0 and len(strays) == 0 and len(unparented) == 0 and len(bpy.data.libraries) == 0),
        "zero_sat_overlaps": (len(sat_hits) == 0),
        "zero_blocked_glazing": (len(blocked_glazing) == 0),
    }
    report = {
        "asset_id": ASSET_ID,
        "blend_path": str(BLEND_PATH.relative_to(REPO_ROOT)),
        "blend_bytes": BLEND_PATH.stat().st_size,
        "blend_sha256": sha256_file(BLEND_PATH),
        "blend_mtime": BLEND_PATH.stat().st_mtime,
        "scene": scene.name,
        "collection": coll.name if coll else None,
        "root": root.name if root else None,
        "mesh_count": len(meshes),
        "total_verts": sum(len(o.data.vertices) for o in meshes),
        "total_faces": sum(len(o.data.polygons) for o in meshes),
        "light_count": len(lights),
        "packed_images": len(bpy.data.images),
        "shell_bounds_local_m": {"x": [round(mn.x, 4), round(mx.x, 4)], "y": [round(mn.y, 4), round(mx.y, 4)], "z": [round(mn.z, 4), round(mx.z, 4)]},
        "sat_components_checked": n_comps,
        "sat_overlaps": len(sat_hits),
        "sat_overlap_samples": sat_hits[:12],
        "glazing_panes_checked": n_panes,
        "blocked_glazing": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:12],
        "bad_lights": bad_lights,
        "unpacked_images": unpacked_imgs,
        "strays": strays,
        "unparented": unparented,
        "gates": gates,
        "PASS_ALL": all(gates.values()),
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "fresh_open_check.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"[AUDIT] PASS_ALL={report['PASS_ALL']} | verts={report['total_verts']} faces={report['total_faces']} | "
          f"SAT={report['sat_overlaps']}/{n_comps} | Glazing={report['blocked_glazing']}/{n_panes} | "
          f"Lights={len(lights)} (bad={len(bad_lights)}) | Images={len(bpy.data.images)} (unpacked={len(unpacked_imgs)})")
    if sat_hits:
        for h in sat_hits[:8]:
            print("  SAT HIT:", h)
    if blocked_glazing:
        for b in blocked_glazing[:8]:
            print("  GLAZING HIT:", b)
    return report


def _setup_cycles_gpu(scene):
    scene.render.engine = "CYCLES"
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 640
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.cycles.use_denoising = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_light_tree = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"

    # Prefer OPTIX -> CUDA -> CPU fallback
    prefs = bpy.context.preferences.addons["cycles"].preferences
    device_set = False
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.get_devices()
            gpu_devs = [d for d in prefs.devices if d.type == backend]
            if gpu_devs:
                for d in prefs.devices:
                    d.use = (d.type == backend)
                scene.cycles.device = "GPU"
                print(f"[CYCLES] Using GPU backend={backend} ({gpu_devs[0].name})")
                device_set = True
                break
        except Exception:
            continue
    if not device_set:
        scene.cycles.device = "CPU"
        print("[CYCLES] Fallback to CPU rendering")


def _setup_world_and_surround(scene):
    """Temporary render-only daylight Nishita sky + lush campus surround turf & S. University St. road (NEVER saved!)."""
    w = bpy.data.worlds.new("WSLR_RenderWorld")
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(132.0)  # Warm SW-West afternoon campus sun illuminating West & South facades!
    bg.inputs["Strength"].default_value = 0.14
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = w

    # Temporary campus lawn plane (-700..+700 m, Z=-0.01) + S. University St. asphalt roadway strip (X=-32..-21.5)
    m_turf = bpy.data.materials.new("Tmp_Turf"); m_turf.use_nodes = True
    bsdf = m_turf.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.075, 0.155, 0.048, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    bpy.ops.mesh.primitive_plane_add(size=1400.0, location=(0.0, 0.0, -0.01))
    turf = bpy.context.active_object; turf.name = "_Tmp_Surround_Turf"; turf.data.materials.append(m_turf)

    m_road = bpy.data.materials.new("Tmp_Road"); m_road.use_nodes = True
    bsdf_r = m_road.node_tree.nodes["Principled BSDF"]
    bsdf_r.inputs["Base Color"].default_value = (0.095, 0.10, 0.105, 1.0)
    bsdf_r.inputs["Roughness"].default_value = 0.86
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-26.8, 0.0, -0.004))
    road = bpy.context.active_object; road.name = "_Tmp_Surround_Road"; road.scale = (10.8, 1400.0, 0.012); road.data.materials.append(m_road)
    return w


def _point_cam(cam_obj, loc, target, lens=28.0, ortho_scale=None):
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens


def _apply_cutaway(coll, z_cut=None, x_cut_min=None):
    """Apply non-destructive temporary Boolean/Bisect hide-copy cutaways for plan_01..03 (never saved!)."""
    orig_objs = [o for o in coll.objects if o.type == "MESH"]
    # Restore visibility first
    for o in orig_objs:
        o.hide_render = False
    for o in list(bpy.data.objects):
        if o.name.startswith("_Cut_"):
            bpy.data.objects.remove(o, do_unlink=True)
    if z_cut is None and x_cut_min is None:
        return
    for o in orig_objs:
        if "Foliage" in o.name:
            o.hide_render = True
            continue
        o.hide_render = True
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        if z_cut is not None:
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0), clear_outer=True, clear_inner=False)
        if x_cut_min is not None:
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(x_cut_min, 0.0, 0.0), plane_no=(-1.0, 0.0, 0.0), clear_outer=True, clear_inner=False)
        m = bpy.data.meshes.new(f"_Cut_{o.name}")
        bm.to_mesh(m); bm.free()
        for mat in o.data.materials:
            m.materials.append(mat)
        co = bpy.data.objects.new(f"_Cut_{o.name}", m)
        bpy.context.scene.collection.objects.link(co)


def render_suite(out_dir: Path):
    scene = bpy.context.scene
    coll = bpy.data.collections.get(COLL_NAME)
    _setup_cycles_gpu(scene)
    world = _setup_world_and_surround(scene)
    cam_data = bpy.data.cameras.new("_Tmp_Cam"); cam_data.clip_start = 0.05; cam_data.clip_end = 500.0
    cam_obj = bpy.data.objects.new("_Tmp_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    ext_shots = [
        ("ext_01_nw_hero_univ.png",          (-44.0, +48.0, 12.5), (-4.0, +16.0, 5.2), 34.0, None),
        ("ext_02_west_elevation.png",        (-94.0, 0.0,   10.0), (-8.0, 0.0,   5.5), 30.0, None),
        ("ext_03_sw_crimson_greenhouse.png", (-38.0, -56.0, 11.5), (-3.0, -28.0, 4.8), 32.0, None),
        ("ext_04_south_greenhouse_hero.png", (+14.0, -64.0, 9.5),  (+5.5, -36.5, 3.6), 34.0, None),
        ("ext_05_east_long_facade.png",      (+94.0, 0.0,   11.0), (+14.0, 0.0,  5.8), 30.0, None),
        ("ext_06_ne_oblique_link.png",       (+46.0, +62.0, 13.5), (+4.0, +24.0, 5.5), 34.0, None),
        ("ext_07_aerial_roof_spine.png",     (-52.0, -52.0, 44.0), (+1.0, -2.0,  6.5), 32.0, None),
        ("ext_08_aerial_ortho_top.png",      (0.0,   0.0,   120.0),(0.0,   0.0,   0.0), 35.0, 166.0),
        ("ext_09_nw_entry_sign_closeup.png", (-27.0, +35.0, 2.2),  (-15.5, +32.8, 1.8), 32.0, None),
        ("ext_10_sw_greenhouse_detail.png",  (-24.0, -49.5, 4.2),  (-6.5, -34.0, 3.6), 30.0, None),
    ]
    int_shots = [
        ("int_01_nw_lobby_heritage.png",       (-6.8, +29.5, 1.85), (+5.5, +24.5, 1.80), 22.0, None),
        ("int_02_atrium_stairs_curtain.png",   (-2.0, +20.2, 2.05), (-13.2, +22.2, 1.95), 22.0, None),
        ("int_03_wslr116_auditorium_front.png",(+1.8, -2.2,  2.35), (+1.8, +13.5, 2.15), 22.0, None),
        ("int_04_wslr116_auditorium_tiers.png",(+2.5, +11.2, 2.10), (+1.5, +0.5,  1.45), 22.0, None),
        ("int_05_electron_microscopy.png",     (+1.5, -24.5, 1.95), (+1.5, -13.5, 1.65), 22.0, None),
        ("int_06_greenhouse_interior_north.png",(+6.6, -42.4, 2.15),(+4.8, -32.2, 1.80), 22.0, None),
        ("int_07_greenhouse_interior_south.png",(+6.6, -32.4, 2.10),(+5.2, -42.5, 1.60), 22.0, None),
        ("int_08_l1_ada_restroom.png",         (+10.4, +21.05, 1.72),(+11.4, +15.8, 1.48), 16.5, None),
        ("int_09_l2_research_corridor.png",    (+2.0, +1.2,  6.20), (+2.0, +16.0, 6.05), 22.0, None),
        ("int_10_l2_wet_biochem_lab.png",      (-10.8, +29.0, 6.45),(-2.2, +15.0, 5.75), 22.0, None),
        ("int_11_l2_analytical_hplc_lab.png",  (+9.5, -11.5, 6.40), (+8.8, +9.0,  5.70), 22.0, None),
        ("int_12_l2_colloquium_suite.png",     (-4.5, -3.2,  6.30), (-4.5, +7.8,  5.75), 22.0, None),
    ]

    t0 = time.time()
    # Exterior renders (36 samples + GPU OPTIX adaptive sampling!)
    scene.cycles.samples = 36
    for fname, loc, tgt, lens, ortho in ext_shots:
        _point_cam(cam_obj, loc, tgt, lens, ortho)
        scene.render.filepath = str(out_dir / fname)
        bpy.ops.render.render(write_still=True)
        print(f"  [EXT] {fname} ({time.time()-t0:.1f}s)")

    # Interior renders (48 samples + calibrated daylight balance!)
    scene.cycles.samples = 48
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.09
    for fname, loc, tgt, lens, ortho in int_shots:
        _point_cam(cam_obj, loc, tgt, lens, ortho)
        scene.render.filepath = str(out_dir / fname)
        bpy.ops.render.render(write_still=True)
        print(f"  [INT] {fname} ({time.time()-t0:.1f}s)")

    # Cutaway Plan & Section Renders (36 samples!)
    scene.cycles.samples = 36
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.14
    for fname, z_cut, x_cut, loc, tgt, ortho in [
        ("plan_01_cutaway_l1.png",        3.65, None,  (-28.0, -14.0, 64.0), (+1.0, -1.0, 1.5), 96.0),
        ("plan_02_cutaway_l2.png",        7.95, None,  (-28.0, -14.0, 68.0), (+1.0, +3.0, 5.5), 96.0),
        ("plan_03_section_longitudinal.png", None, -1.5, (-58.0, -4.0, 12.0), (+5.0, -4.0, 4.8), 72.0),
    ]:
        _apply_cutaway(coll, z_cut=z_cut, x_cut_min=x_cut)
        _point_cam(cam_obj, loc, tgt, 35.0, ortho)
        scene.render.filepath = str(out_dir / fname)
        bpy.ops.render.render(write_still=True)
        print(f"  [PLAN] {fname} ({time.time()-t0:.1f}s)")

    _apply_cutaway(coll, None, None)
    print(f"[DONE] Rendered all 25 post-save Cycles PNGs in {time.time()-t0:.1f}s!")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--audit-only", action="store_true")
    args = ap.parse_args(argv)
    out_dir = AUDIT_ROOT / args.rev
    rep = run_fresh_audit(out_dir)
    if not args.audit_only:
        render_suite(out_dir)


if __name__ == "__main__":
    main()
