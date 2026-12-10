"""Fresh-Open 8-Gate Audit + 25 Post-Save GPU OPTIX Cycles Renders for Rank 90: Beta Sigma Psi (massing_house_301841254_29ab02d)."""
import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS_DIR = Path(__file__).resolve().parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
from bsp_core import ASSET_ID, SCENE_NAME, COLL_NAME, ROOT_NAME, OX, OY, THETA, to_world

BLEND_PATH = REPO_ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"
AUDIT_ROOT = REPO_ROOT / "audit" / ASSET_ID / "second_pass"


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _extract_components(obj):
    bm = bmesh.new(); bm.from_mesh(obj.data); bm.transform(obj.matrix_world)
    bm.faces.ensure_lookup_table(); visited = set(); comps = []
    for f in bm.faces:
        if f.index in visited: continue
        stack = [f]; comp_faces = []; visited.add(f.index)
        while stack:
            cur = stack.pop(); comp_faces.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf.index not in visited:
                        visited.add(nf.index); stack.append(nf)
        if len(comp_faces) < 4: continue
        verts = []; vmap = {}; polys = []
        mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
        for cf in comp_faces:
            poly = []
            for v in cf.verts:
                if v.index not in vmap:
                    vmap[v.index] = len(verts); co = v.co.copy(); verts.append(co)
                    for k in range(3):
                        mn[k] = min(mn[k], co[k]); mx[k] = max(mx[k], co[k])
                poly.append(vmap[v.index])
            if len(poly) == 3: polys.append(tuple(poly))
            elif len(poly) == 4:
                polys.append((poly[0], poly[1], poly[2])); polys.append((poly[0], poly[2], poly[3]))
        sz = mx - mn
        if min(sz.x, sz.y, sz.z) < 0.005: continue
        comps.append((obj.name, mn, mx, verts, polys))
    bm.free()
    return comps


def run_sat_overlap_check(mesh_objs):
    comps = []
    for o in mesh_objs:
        if "Foliage" in o.name or "Glazing" in o.name: continue
        comps.extend(_extract_components(o))
    trees = []
    for name, mn, mx, verts, polys in comps:
        ctr = 0.5 * (mn + mx); sz = mx - mn
        sx = max(0.01, (sz.x - 0.006) / sz.x); sy = max(0.01, (sz.y - 0.006) / sz.y); szf = max(0.01, (sz.z - 0.006) / sz.z)
        sv = [Vector((ctr.x + (v.x - ctr.x) * sx, ctr.y + (v.y - ctr.y) * sy, ctr.z + (v.z - ctr.z) * szf)) for v in verts]
        trees.append((name, mn, mx, BVHTree.FromPolygons(sv, polys)))
    hits = []; n = len(trees)
    for i in range(n):
        n1, mn1, mx1, t1 = trees[i]
        for j in range(i + 1, n):
            n2, mn2, mx2, t2 = trees[j]
            if mx1.x <= mn2.x + 0.006 or mx2.x <= mn1.x + 0.006: continue
            if mx1.y <= mn2.y + 0.006 or mx2.y <= mn1.y + 0.006: continue
            if mx1.z <= mn2.z + 0.006 or mx2.z <= mn1.z + 0.006: continue
            if t1.overlap(t2):
                hits.append({
                    "a": n1, "b": n2,
                    "a_bounds": [round(mn1.x, 3), round(mx1.x, 3), round(mn1.y, 3), round(mx1.y, 3), round(mn1.z, 3), round(mx1.z, 3)],
                    "b_bounds": [round(mn2.x, 3), round(mx2.x, 3), round(mn2.y, 3), round(mx2.y, 3), round(mn2.z, 3), round(mx2.z, 3)],
                })
    return len(comps), hits


def run_glazing_check(coll):
    gl_obj = bpy.data.objects.get("BSP_Ext_Glazing")
    if gl_obj is None: return 0, [{"err": "Missing BSP_Ext_Glazing"}]
    bm_all = bmesh.new()
    for o in coll.objects:
        if o.type != "MESH" or "Glazing" in o.name or "Foliage" in o.name: continue
        tmp = bmesh.new(); tmp.from_mesh(o.data); tmp.transform(o.matrix_world)
        for v in tmp.verts: bm_all.verts.new(v.co)
        bm_all.verts.ensure_lookup_table(); off = len(bm_all.verts) - len(tmp.verts)
        for f in tmp.faces:
            try: bm_all.faces.new([bm_all.verts[off + v.index] for v in f.verts])
            except ValueError: pass
        tmp.free()
    bvh = BVHTree.FromBMesh(bm_all); bm_all.free()
    bm_g = bmesh.new(); bm_g.from_mesh(gl_obj.data); bm_g.transform(gl_obj.matrix_world)
    blocked = []; n_panes = len(bm_g.faces)
    for f in bm_g.faces:
        ctr = f.calc_center_median(); nrm = f.normal.normalized()
        for direction, dist, label in ((nrm, 0.55, "outward"), (-nrm, 0.30, "inward")):
            loc, _, _, d = bvh.ray_cast(ctr + direction * 0.09, direction, dist)
            if loc is not None:
                blocked.append({"face": f.index, "dir": label, "dist": round(d + 0.09, 3),
                                "ctr": [round(ctr.x, 3), round(ctr.y, 3), round(ctr.z, 3)]})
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

    # Exact Shell WORLD bounds + All-asset neighbor clearance against manifest.json!
    sh = bpy.data.objects.get("BSP_Ext_Shell")
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    for c in sh.bound_box:
        wc = sh.matrix_world @ Vector(c)
        for k in range(3): mn[k] = min(mn[k], wc[k]); mx[k] = max(mx[k], wc[k])
    amn = Vector((1e9, 1e9, 1e9)); amx = Vector((-1e9, -1e9, -1e9))
    for o in meshes:
        for c in o.bound_box:
            wc = o.matrix_world @ Vector(c)
            for k in range(3): amn[k] = min(amn[k], wc[k]); amx[k] = max(amx[k], wc[k])

    manifest = json.loads((REPO_ROOT / "modular" / "manifest.json").read_text())
    nbr_hits = []
    for a in manifest.get("assets", []):
        if a["id"] == ASSET_ID or a.get("kind") == "site" or a["id"] == "campus_site": continue
        bw = a.get("bounds_world_m")
        if not bw: continue
        if amx.x > bw[0][0] and amn.x < bw[0][1] and amx.y > bw[1][0] and amn.y < bw[1][1]:
            nbr_hits.append(a["id"])

    n_comps, sat_hits = run_sat_overlap_check(meshes)
    n_panes, blocked_glazing = run_glazing_check(coll)

    bounds_ok = (abs(mn.x - (-297.99)) < 0.35 and abs(mx.x - (-276.48)) < 0.35 and
                 abs(mn.y - 278.32) < 0.35 and abs(mx.y - 301.30) < 0.35 and
                 abs(mn.z - 0.0) < 0.05 and 10.2 < mx.z < 10.7)

    gates = {
        "scene_and_collection_ok": (scene.name == SCENE_NAME and coll is not None and root is not None and root.location.length < 1e-5),
        "bounds_match_gis_fid793_world": bounds_ok,
        "zero_neighbor_collisions": (len(nbr_hits) == 0),
        "lights_all_invisible_area": (len(lights) >= 14 and len(bad_lights) == 0),
        "images_all_packed": (len(bpy.data.images) == 19 and len(unpacked_imgs) == 0),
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
        "scene": scene.name, "collection": coll.name if coll else None, "root": root.name if root else None,
        "mesh_count": len(meshes),
        "total_verts": sum(len(o.data.vertices) for o in meshes),
        "total_faces": sum(len(o.data.polygons) for o in meshes),
        "light_count": len(lights), "packed_images": len(bpy.data.images),
        "shell_bounds_world_m": {"x": [round(mn.x, 4), round(mx.x, 4)], "y": [round(mn.y, 4), round(mx.y, 4)], "z": [round(mn.z, 4), round(mx.z, 4)]},
        "full_bounds_world_m": {"x": [round(amn.x, 4), round(amx.x, 4)], "y": [round(amn.y, 4), round(amx.y, 4)], "z": [round(amn.z, 4), round(amx.z, 4)]},
        "neighbor_collisions": nbr_hits,
        "sat_components_checked": n_comps, "sat_overlaps": len(sat_hits), "sat_overlap_samples": sat_hits[:12],
        "glazing_panes_checked": n_panes, "blocked_glazing": len(blocked_glazing), "blocked_glazing_samples": blocked_glazing[:12],
        "bad_lights": bad_lights, "unpacked_images": unpacked_imgs, "strays": strays, "unparented": unparented,
        "gates": gates, "PASS_ALL": all(gates.values()),
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "fresh_open_check.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"[AUDIT] PASS_ALL={report['PASS_ALL']} | verts={report['total_verts']} faces={report['total_faces']} | "
          f"SAT={report['sat_overlaps']}/{n_comps} | Glazing={report['blocked_glazing']}/{n_panes} | "
          f"Nbr={len(nbr_hits)} | Lights={len(lights)} (bad={len(bad_lights)}) | Images={len(bpy.data.images)}")
    for h in sat_hits[:8]: print("  SAT HIT:", h)
    for b in blocked_glazing[:8]: print("  GLAZ HIT:", b)
    return report


def _setup_cycles_gpu(scene):
    scene.render.engine = "CYCLES"
    scene.render.resolution_x = 1024; scene.render.resolution_y = 640; scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.cycles.use_denoising = True; scene.cycles.use_adaptive_sampling = True; scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_light_tree = True; scene.cycles.max_bounces = 8; scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4; scene.cycles.transmission_bounces = 6; scene.cycles.transparent_max_bounces = 8
    scene.view_settings.view_transform = "AgX"; scene.view_settings.look = "AgX - Medium High Contrast"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend; prefs.get_devices()
            if any(d.type == backend for d in prefs.devices):
                for d in prefs.devices: d.use = (d.type == backend)
                scene.cycles.device = "GPU"; print(f"[CYCLES] GPU={backend}"); return
        except Exception: continue
    scene.cycles.device = "CPU"


def _setup_world_and_surround(scene):
    w = bpy.data.worlds.new("BSP_RenderWorld"); w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky"); sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(36.0); sky.sun_rotation = math.radians(-118.0)  # Warm SE-East sun lighting front facade!
    bg.inputs["Strength"].default_value = 0.14
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"]); nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = w
    m_turf = bpy.data.materials.new("Tmp_Turf"); m_turf.use_nodes = True
    bsdf = m_turf.node_tree.nodes["Principled BSDF"]; bsdf.inputs["Base Color"].default_value = (0.075, 0.155, 0.048, 1.0); bsdf.inputs["Roughness"].default_value = 0.92
    bpy.ops.mesh.primitive_plane_add(size=1400.0, location=(OX, OY, -0.01))
    turf = bpy.context.active_object; turf.name = "_Tmp_Turf"; turf.data.materials.append(m_turf)
    m_road = bpy.data.materials.new("Tmp_Road"); m_road.use_nodes = True
    bsdf_r = m_road.node_tree.nodes["Principled BSDF"]; bsdf_r.inputs["Base Color"].default_value = (0.095, 0.10, 0.105, 1.0); bsdf_r.inputs["Roughness"].default_value = 0.88
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=to_world(+22.2, 0.0, -0.004))
    road = bpy.context.active_object; road.name = "_Tmp_Road"; road.scale = (9.2, 1400.0, 0.012); road.rotation_euler = (0, 0, THETA); road.data.materials.append(m_road)
    return w


def _point_cam_uv(cam_obj, loc_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
    loc = to_world(*loc_uvz); tgt = to_world(*tgt_uvz)
    cam_obj.location = loc
    cam_obj.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"; cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"; cam_obj.data.lens = lens


def _apply_cutaway(coll, z_cut=None):
    orig_objs = [o for o in coll.objects if o.type == "MESH"]
    for o in orig_objs: o.hide_render = False
    for o in list(bpy.data.objects):
        if o.name.startswith("_Cut_"): bpy.data.objects.remove(o, do_unlink=True)
    if z_cut is None: return
    for o in orig_objs:
        if "Foliage" in o.name: o.hide_render = True; continue
        o.hide_render = True
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                               plane_co=(OX, OY, z_cut), plane_no=(0.0, 0.0, 1.0), clear_outer=True, clear_inner=False)
        m = bpy.data.meshes.new(f"_Cut_{o.name}"); bm.to_mesh(m); bm.free()
        for mat in o.data.materials: m.materials.append(mat)
        co = bpy.data.objects.new(f"_Cut_{o.name}", m); bpy.context.scene.collection.objects.link(co)


def render_suite(out_dir: Path):
    scene = bpy.context.scene; coll = bpy.data.collections.get(COLL_NAME)
    _setup_cycles_gpu(scene); world = _setup_world_and_surround(scene)
    cam_data = bpy.data.cameras.new("_Tmp_Cam"); cam_data.clip_start = 0.05; cam_data.clip_end = 500.0
    cam_obj = bpy.data.objects.new("_Tmp_Cam", cam_data); scene.collection.objects.link(cam_obj); scene.camera = cam_obj

    ext_shots = [
        ("ext_01_east_front_hero.png",     (+34.0, +1.5,   4.2),  (+2.5, +1.0,  4.4), 32.0, None),
        ("ext_02_ne_corner_hero.png",      (+32.0, +28.0,  6.5),  (+1.5, +2.0,  4.5), 32.0, None),
        ("ext_03_se_corner_oak.png",       (+32.0, -24.0,  6.0),  (+1.0, -2.5,  4.5), 32.0, None),
        ("ext_04_north_6th_elev.png",      (-1.0,  +38.0,  6.0),  (-1.0, +6.0,  4.8), 32.0, None),
        ("ext_05_nw_alley_dormers.png",    (-30.0, +28.0,  7.5),  (-3.0, +1.0,  4.8), 32.0, None),
        ("ext_06_west_elevation.png",      (-40.0, +0.5,   6.0),  (-5.0, +0.5,  5.0), 30.0, None),
        ("ext_07_south_elevation.png",     (0.0,   -38.0,  6.2),  (0.0,  -4.0,  4.8), 30.0, None),
        ("ext_08_aerial_ne_oblique.png",   (+28.0, +28.0,  26.0), (0.0,  0.0,   4.0), 32.0, None),
        ("ext_09_aerial_ortho_top.png",    (+2.0,  +1.0,   62.0), (+2.0, +1.0,  0.0), 35.0, 56.0),
        ("ext_10_portico_bench_detail.png",(+18.5, +4.2,   2.4),  (+6.0, +3.6,  2.5), 28.0, None),
    ]
    int_shots = [
        ("int_01_foyer_heritage.png",      (+3.8,  +1.4,   1.95), (-2.0, +4.0,  1.85), 20.0, None),
        ("int_02_foyer_staircase.png",     (-1.2,  +1.4,   2.05), (+2.8, +5.8,  2.10), 20.0, None),
        ("int_03_great_room_fireplace.png",(+6.1,  -5.2,   1.85), (+1.8, -5.2,  1.68), 20.0, None),
        ("int_04_great_room_piano.png",    (+3.2,  -8.4,   1.90), (+9.5, -4.8,  1.35), 20.0, None),
        ("int_05_dining_hall.png",         (-8.8,  -5.2,   1.95), (+1.0, -5.2,  1.70), 20.0, None),
        ("int_06_commercial_kitchen.png",  (-9.1,  +2.4,   2.05), (-3.0, +6.6,  1.45), 20.0, None),
        ("int_07_l1_ada_restroom.png",     (-0.9,  +7.6,   1.85), (-0.9, +10.8, 1.45), 16.5, None),
        ("int_08_l2_study_library.png",    (+8.8,  -7.8,   4.80), (+2.0, -2.0,  4.65), 20.0, None),
        ("int_09_l2_sw_bedroom.png",       (-4.1,  -7.4,   4.80), (-9.6, -6.4,  4.45), 19.0, None),
        ("int_10_l2_hallway_stairs.png",   (-0.5,  -1.2,   4.85), (+1.5, +6.5,  4.75), 20.0, None),
        ("int_11_l2_brothers_bath.png",    (-7.2,  +0.2,   4.85), (-7.2, +5.2,  4.45), 16.5, None),
        ("int_12_l3_chapter_rec.png",      (-1.5,  +3.8,   7.95), (-3.1, -6.5,  7.20), 19.0, None),
    ]

    t0 = time.time()
    scene.cycles.samples = 36
    for fname, loc, tgt, lens, ortho in ext_shots:
        _point_cam_uv(cam_obj, loc, tgt, lens, ortho)
        scene.render.filepath = str(out_dir / fname); bpy.ops.render.render(write_still=True)
        print(f"  [EXT] {fname} ({time.time()-t0:.1f}s)")
    scene.cycles.samples = 48
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.09
    for fname, loc, tgt, lens, ortho in int_shots:
        _point_cam_uv(cam_obj, loc, tgt, lens, ortho)
        scene.render.filepath = str(out_dir / fname); bpy.ops.render.render(write_still=True)
        print(f"  [INT] {fname} ({time.time()-t0:.1f}s)")
    scene.cycles.samples = 36
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.14
    for fname, z_cut, loc, tgt, ortho in [
        ("plan_01_cutaway_l1.png", 2.45, (+22.0, +16.0, 34.0), (+1.0, +0.5, 1.5), 42.0),
        ("plan_02_cutaway_l2.png", 5.20, (+22.0, +16.0, 36.0), (+1.0, +0.5, 4.5), 42.0),
        ("plan_03_cutaway_l3.png", 8.35, (+20.0, +16.0, 36.0), (-2.5, +0.5, 7.0), 34.0),
    ]:
        _apply_cutaway(coll, z_cut=z_cut); _point_cam_uv(cam_obj, loc, tgt, 35.0, ortho)
        scene.render.filepath = str(out_dir / fname); bpy.ops.render.render(write_still=True)
        print(f"  [PLAN] {fname} ({time.time()-t0:.1f}s)")
    _apply_cutaway(coll, None)
    print(f"[DONE] Rendered all 25 post-save Cycles PNGs in {time.time()-t0:.1f}s!")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--audit-only", action="store_true")
    args = ap.parse_args(argv)
    out_dir = AUDIT_ROOT / args.rev
    run_fresh_audit(out_dir)
    if not args.audit_only:
        render_suite(out_dir)


if __name__ == "__main__":
    main()
