"""Fresh-Open 7-Gate Audit & 25-View Cycles Renderer for Rank 221: Zeta Beta Tau (massing_house_301841332_9b3bd1f)."""
import hashlib
import json
import math
import os
import sys
import time
from collections import deque
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT_DIR = Path(__file__).resolve().parents[3]
AUDIT_DIR = Path(__file__).resolve().parent
SCRIPT_DIR = AUDIT_DIR / "scripts"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from zbt_core import ASSET_ID, SCENE_NAME, COLL_NAME, ROOT_NAME, uvz

BLEND_PATH = ROOT_DIR / "modular" / "buildings" / f"{ASSET_ID}.blend"
OUT_DIR = AUDIT_DIR / "r02"


def _split_components_inset(obj, inset=0.0035):
    """Split a world-space mesh into connected solid components, slightly inset along face normals for exact 3D SAT."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.transform(obj.matrix_world)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    visited = set()
    comps = []
    for f in bm.faces:
        if f.index in visited:
            continue
        q = deque([f]); visited.add(f.index); c_faces = []
        while q:
            cur = q.popleft(); c_faces.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf.index not in visited:
                        visited.add(nf.index); q.append(nf)
        if len(c_faces) < 4:
            continue  # Skip single-sheet quads (glazing, decals, flags, art canvases)
        v_map = {}
        c_verts, c_polys = [], []
        v_norms = {}
        for cf in c_faces:
            for v in cf.verts:
                v_norms.setdefault(v.index, Vector((0, 0, 0)))
                v_norms[v.index] += cf.normal
        # Compute centroid for stable inward inset
        xs = [v.co.x for cf in c_faces for v in cf.verts]
        ys = [v.co.y for cf in c_faces for v in cf.verts]
        zs = [v.co.z for cf in c_faces for v in cf.verts]
        bb_min, bb_max = Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs)))
        if (bb_max - bb_min).length < 0.02:
            continue
        for cf in c_faces:
            poly = []
            for v in cf.verts:
                if v.index not in v_map:
                    n = v_norms[v.index]
                    n = n.normalized() if n.length > 1e-6 else Vector((0, 0, 0))
                    # Clamp inset to <= 25% of smallest dimension
                    ins = min(inset, 0.25 * min(max(bb_max.x - bb_min.x, 1e-4),
                                                max(bb_max.y - bb_min.y, 1e-4),
                                                max(bb_max.z - bb_min.z, 1e-4)))
                    v_map[v.index] = len(c_verts)
                    c_verts.append(v.co - n * ins)
                poly.append(v_map[v.index])
            if len(poly) == 3:
                c_polys.append(tuple(poly))
            elif len(poly) == 4:
                c_polys.append((poly[0], poly[1], poly[2]))
                c_polys.append((poly[0], poly[2], poly[3]))
            elif len(poly) > 4:
                for k in range(1, len(poly) - 1):
                    c_polys.append((poly[0], poly[k], poly[k + 1]))
        if c_polys:
            bvh = BVHTree.FromPolygons(c_verts, c_polys, all_triangles=True)
            comps.append((bb_min, bb_max, bvh))
    bm.free()
    return comps


def _aabb_overlap(a0, a1, b0, b1):
    return (a0.x < b1.x and a1.x > b0.x and a0.y < b1.y and a1.y > b0.y and a0.z < b1.z and a1.z > b0.z)


def run_audit():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    coll = bpy.data.collections.get(COLL_NAME)
    root = bpy.data.objects.get(ROOT_NAME)

    # 1. Pure Scene / Collection / Root / Stray Contract
    strays = [o.name for o in bpy.data.objects if coll is None or o.name not in coll.objects]
    unparented = [o.name for o in (coll.objects if coll else []) if o != root and o.parent != root]
    cams = [c.name for c in bpy.data.cameras]
    fonts = [f.name for f in bpy.data.fonts]
    libs = [l.filepath for l in bpy.data.libraries]

    # 2. Exact FID 762 World Bounds (Shell & Full Roof Z)
    shell = bpy.data.objects.get("ZBT_Ext_Shell")
    roof = bpy.data.objects.get("ZBT_Ext_Roof")
    sh_pts = [shell.matrix_world @ v.co for v in shell.data.vertices]
    rf_pts = [roof.matrix_world @ v.co for v in roof.data.vertices]
    sh_min = [round(min(p[i] for p in sh_pts), 4) for i in range(3)]
    sh_max = [round(max(p[i] for p in sh_pts), 4) for i in range(3)]
    z_max_all = round(max(max(p.z for p in sh_pts), max(p.z for p in rf_pts)), 4)
    # FID 762 exact bounds: X=[-994.4835, -952.0588], Y=[721.3238, 775.7902], Z=[0.0, 10.20]
    bounds_ok = (abs(sh_min[0] - (-994.4835)) < 0.25 and abs(sh_max[0] - (-952.0588)) < 0.25 and
                 abs(sh_min[1] - 721.3238) < 0.25 and abs(sh_max[1] - 775.7902) < 0.25 and
                 sh_min[2] >= -0.01 and abs(z_max_all - 10.20) < 0.25)

    # 3. Packed RGBA Images
    unpacked = [im.name for im in bpy.data.images if im.packed_file is None or im.size[0] == 0]
    n_images = len(bpy.data.images)

    # 4. Invisible Native Cycles AREA Lights
    lights = [o for o in coll.objects if o.type == 'LIGHT']
    bad_lights = [o.name for o in lights if o.data.type != 'AREA' or
                  o.visible_camera or o.visible_glossy or o.visible_transmission or o.visible_shadow]

    # 5. Exact 3D Triangle-Intersection BVH SAT (Inter-Object + Intra-Object; excludes organic multi-frond foliage)
    sat_meshes = [o for o in coll.objects if o.type == 'MESH' and o.name not in ("ZBT_Ext_Foliage", "ZBT_Ext_Glazing")]
    comp_map = {o.name: _split_components_inset(o, inset=0.0035) for o in sat_meshes}
    inter_hits, intra_hits = [], []
    names = [o.name for o in sat_meshes]
    for i, na in enumerate(names):
        ca = comp_map[na]
        # Intra-object overlaps
        for p in range(len(ca)):
            a0, a1, ba = ca[p]
            for q in range(p + 1, len(ca)):
                b0, b1, bb = ca[q]
                if _aabb_overlap(a0, a1, b0, b1) and ba.overlap(bb):
                    if len(intra_hits) < 40:
                        intra_hits.append({"obj": na, "c1": p, "c2": q,
                                           "loc": [round(0.5*(a0[k]+a1[k]), 2) for k in range(3)]})
        # Inter-object overlaps
        for j in range(i + 1, len(names)):
            nb = names[j]; cb = comp_map[nb]
            for p, (a0, a1, ba) in enumerate(ca):
                for q, (b0, b1, bb) in enumerate(cb):
                    if _aabb_overlap(a0, a1, b0, b1) and ba.overlap(bb):
                        if len(inter_hits) < 40:
                            inter_hits.append({"a": na, "b": nb,
                                               "loc": [round(0.5*(a0[k]+a1[k]), 2) for k in range(3)]})

    # 6. Bi-Directional Exterior Glazing Audit (Outward 0.08..0.65 m AND Inward 0.08..0.45 m!)
    gl_obj = bpy.data.objects.get("ZBT_Ext_Glazing")
    opaque_bvhs = []
    for o in coll.objects:
        if o.type == 'MESH' and o.name not in ("ZBT_Ext_Glazing", "ZBT_Ext_Foliage"):
            bm_o = bmesh.new(); bm_o.from_mesh(o.data); bm_o.transform(o.matrix_world)
            opaque_bvhs.append((o.name, BVHTree.FromBMesh(bm_o))); bm_o.free()
    bm_g = bmesh.new(); bm_g.from_mesh(gl_obj.data); bm_g.transform(gl_obj.matrix_world)
    blocked_out, blocked_in = [], []
    n_panes = len(bm_g.faces)
    for fi, f in enumerate(bm_g.faces):
        ctr = f.calc_center_median()
        nrm = f.normal.normalized()
        for onm, bvh in opaque_bvhs:
            hit_o = bvh.ray_cast(ctr + nrm * 0.08, nrm, 0.57)
            if hit_o[0] is not None:
                if len(blocked_out) < 25:
                    blocked_out.append({"pane": fi, "hit": onm, "dist": round(hit_o[3] + 0.08, 3),
                                        "pos": [round(ctr[k], 2) for k in range(3)]})
                break
        for onm, bvh in opaque_bvhs:
            hit_i = bvh.ray_cast(ctr - nrm * 0.08, -nrm, 0.37)
            if hit_i[0] is not None:
                if len(blocked_in) < 25:
                    blocked_in.append({"pane": fi, "hit": onm, "dist": round(hit_i[3] + 0.08, 3),
                                       "pos": [round(ctr[k], 2) for k in range(3)]})
                break
    bm_g.free()

    pass_all = (
        scene.name == SCENE_NAME and coll is not None and root is not None and
        len(strays) == 0 and len(unparented) == 0 and len(cams) == 0 and len(fonts) == 0 and len(libs) == 0 and
        bounds_ok and len(unpacked) == 0 and n_images == 21 and
        len(lights) > 0 and len(bad_lights) == 0 and
        len(inter_hits) == 0 and len(intra_hits) == 0 and
        len(blocked_out) == 0 and len(blocked_in) == 0
    )

    blend_bytes = os.path.getsize(BLEND_PATH)
    blend_sha256 = hashlib.sha256(open(BLEND_PATH, "rb").read()).hexdigest()
    report = {
        "asset_id": ASSET_ID,
        "blend_bytes": blend_bytes,
        "blend_sha256": blend_sha256,
        "blend_mtime": round(os.path.getmtime(BLEND_PATH), 3),
        "scene": scene.name,
        "collection": coll.name if coll else None,
        "root": root.name if root else None,
        "mesh_count": sum(1 for o in coll.objects if o.type == 'MESH'),
        "light_count": len(lights),
        "packed_images": n_images,
        "unpacked_images": unpacked,
        "bad_visible_lights": bad_lights,
        "strays": strays,
        "unparented": unparented,
        "cameras": cams,
        "fonts": fonts,
        "libraries": libs,
        "shell_bounds_min": sh_min,
        "shell_bounds_max": sh_max,
        "roof_z_max": z_max_all,
        "bounds_ok": bounds_ok,
        "sat_inter_count": len(inter_hits),
        "sat_intra_count": len(intra_hits),
        "sat_inter_samples": inter_hits[:10],
        "sat_intra_samples": intra_hits[:10],
        "glazing_panes": n_panes,
        "blocked_glazing_out": len(blocked_out),
        "blocked_glazing_in": len(blocked_in),
        "blocked_out_samples": blocked_out[:10],
        "blocked_in_samples": blocked_in[:10],
        "PASS_ALL": pass_all,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUT_DIR / "fresh_open_check.json", "w", encoding="utf-8") as fp:
        json.dump(report, fp, indent=2)
    print(f"[AUDIT] PASS_ALL={pass_all} | bounds_ok={bounds_ok} | SAT={len(inter_hits)}/{len(intra_hits)} "
          f"| glazing={len(blocked_out)}/{len(blocked_in)} of {n_panes} | imgs={n_images} (unpacked={len(unpacked)}) | lights={len(lights)} (bad={len(bad_lights)})")
    if inter_hits:
        print("  INTER:", inter_hits[:6])
    if intra_hits:
        print("  INTRA:", intra_hits[:6])
    if blocked_out:
        print("  BLK_OUT:", blocked_out[:6])
    if blocked_in:
        print("  BLK_IN:", blocked_in[:6])
    return report


def _setup_cycles(scene, samples=48, exposure=0.05):
    scene.render.engine = 'CYCLES'
    # Try OPTIX / CUDA GPU first for 10x faster crisp Cycles renders, falling back cleanly to CPU
    use_gpu = False
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for dev_type in ('OPTIX', 'CUDA'):
            try:
                prefs.compute_device_type = dev_type
                prefs.get_devices()
                gpus = [d for d in prefs.devices if d.type == dev_type]
                if gpus:
                    for d in prefs.devices:
                        d.use = (d.type == dev_type)
                    scene.cycles.device = 'GPU'
                    use_gpu = True
                    break
            except Exception:
                pass
    except Exception:
        pass
    if not use_gpu:
        scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_denoising = True
    scene.cycles.use_light_tree = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 5
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 640
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Punchy'
    scene.view_settings.exposure = exposure


def _setup_sky_and_lawn(scene):
    w = bpy.data.worlds.new("ZBT_Render_World")
    scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(225.0)
    bg.inputs["Strength"].default_value = 0.085
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Temporary 800 m green campus lawn plane (NEVER saved back to .blend!)
    bm = bmesh.new()
    s = 400.0
    vs = [bm.verts.new(uvz(-s, -s, -0.002)), bm.verts.new(uvz(s, -s, -0.002)),
          bm.verts.new(uvz(s, s, -0.002)), bm.verts.new(uvz(-s, s, -0.002))]
    bm.faces.new(vs)
    me = bpy.data.meshes.new("Temp_Lawn"); bm.to_mesh(me); bm.free()
    ml = bpy.data.materials.new("Temp_Lawn_Mat"); ml.use_nodes = True
    bsdf = ml.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.075, 0.185, 0.045, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    me.materials.append(ml)
    obj = bpy.data.objects.new("Temp_Lawn", me)
    scene.collection.objects.link(obj)
    return obj


def _aim_cam(cam_obj, loc_uvz, tgt_uvz, lens=28.0):
    p0, p1 = uvz(*loc_uvz), uvz(*tgt_uvz)
    cam_obj.location = p0
    cam_obj.rotation_euler = (p1 - p0).to_track_quat('-Z', 'Y').to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.08
    cam_obj.data.clip_end = 1000.0


def render_all():
    scene = bpy.context.scene
    _setup_sky_and_lawn(scene)
    cam_data = bpy.data.cameras.new("Temp_Cam")
    cam_obj = bpy.data.objects.new("Temp_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    ext_shots = [
        ("ext_01_nw_front_hero.png",          (-2.0, +42.0,  6.2), (+2.0, +16.0, 4.0), 28.0),
        ("ext_02_nw_sw_oblique.png",          (-26.0, +38.0, 7.5), (-2.0,  +6.0, 4.2), 28.0),
        ("ext_03_nw_ne_oblique.png",          (+32.0, +34.0, 7.0), (+4.0, +10.0, 4.2), 28.0),
        ("ext_04_sw_end_crest.png",           (-44.0,  -8.0, 5.8), (-22.0, -10.0, 5.4), 32.0),
        ("ext_05_se_rear_parking.png",        (-18.0, -40.0, 8.5), (-4.0, -12.0, 4.5), 26.0),
        ("ext_06_se_ne_oblique.png",          (+34.0, -34.0, 9.5), (-2.0,  -8.0, 4.5), 26.0),
        ("ext_07_aerial_nw_overview.png",     (-16.0, +44.0, 32.0), (-2.0, +2.0, 3.0), 28.0),
        ("ext_08_aerial_roof_letters.png",    (-4.0,  -34.0, 34.0), (-6.0, -6.0, 6.0), 28.0),
        ("ext_09_detail_deck_sign.png",       (-16.5, +36.0, 2.7), (-5.0, +21.5, 2.1), 26.0),
        ("ext_10_detail_court_fireescape.png",(+25.0, +16.0, 4.5), (+13.5, +11.0, 3.5), 28.0),
    ]
    int_shots = [
        ("int_01_1f_foyer_trophy_stair.png",  (+1.6, +19.5, 1.55), (+3.2, +12.5, 1.35), 20.0),
        ("int_02_1f_fireplace_parlor.png",    (-5.2, +18.2, 1.50), (-1.6, +13.2, 1.25), 20.0),
        ("int_03_1f_billiards_rec.png",       (+10.6, +18.0, 1.55), (+7.8, +11.0, 1.15), 20.0),
        ("int_04_2f_great_hall_chapter.png",  (+2.6, +17.5, 4.95), (+2.6,  +8.5, 5.05), 18.0),
        ("int_05_2f_commercial_kitchen.png",  (+9.2,  +6.9, 4.80), (+2.2,  +4.2, 4.45), 20.0),
        ("int_06_1f_link_study_library.png",  (+0.1,  +2.2, 1.55), (+2.6,  -2.8, 1.25), 20.0),
        ("int_07_1f_link_ada_restroom.png",   (+5.3, -1.60, 1.48), (+5.3,  -4.5, 1.05), 15.0),
        ("int_08_l2_dorm_corridor.png",       (-21.5, -10.86, 4.65), (-9.0, -10.86, 4.45), 22.0),
        ("int_09_l2_se_suite_a.png",          (-18.2, -12.35, 4.55), (-18.6, -15.5, 4.42), 15.0),
        ("int_10_l3_nw_suite_b.png",          (+2.9,  -9.35, 7.65), (+2.4,  -6.2, 7.52), 15.0),
        ("int_11_l2_communal_bath.png",       (-11.4, -12.35, 4.60), (-8.4, -15.4, 4.15), 16.0),
        ("int_12_2f_skylight_vault_dais.png", (-4.8,  +9.4, 4.85), (+3.2, +17.8, 5.45), 18.0),
    ]

    _setup_cycles(scene, samples=36, exposure=0.05)
    for fname, loc, tgt, lens in ext_shots:
        _aim_cam(cam_obj, loc, tgt, lens)
        scene.render.filepath = str(OUT_DIR / fname)
        bpy.ops.render.render(write_still=True)

    _setup_cycles(scene, samples=48, exposure=0.45)
    for fname, loc, tgt, lens in int_shots:
        _aim_cam(cam_obj, loc, tgt, lens)
        scene.render.filepath = str(OUT_DIR / fname)
        bpy.ops.render.render(write_still=True)

    # 3 Isometric Floor-Plan Cutaways (Z=2.65, 5.75, 8.75) using FLOAT Boolean cutter
    _setup_cycles(scene, samples=36, exposure=0.10)
    bm_c = bmesh.new()
    bmesh.ops.create_cube(bm_c, size=1.0)
    me_c = bpy.data.meshes.new("Temp_CutBox"); bm_c.to_mesh(me_c); bm_c.free()
    cut_obj = bpy.data.objects.new("Temp_CutBox", me_c)
    cut_obj.hide_render = True; cut_obj.hide_viewport = True
    scene.collection.objects.link(cut_obj)

    coll = bpy.data.collections.get(COLL_NAME)
    cut_targets = [o for o in coll.objects if o.type == 'MESH' and o.name not in ("ZBT_Ext_Site", "ZBT_Ext_Foliage")]
    for fname, z_cut in [
        ("plan_01_level1_cutaway.png", 2.65),
        ("plan_02_level2_cutaway.png", 5.75),
        ("plan_03_level3_cutaway.png", 8.75),
    ]:
        cut_obj.location = uvz(-4.0, +2.0, z_cut + 25.0)
        cut_obj.scale = (120.0, 120.0, 50.0)
        bpy.context.view_layer.update()
        mods = []
        for o in cut_targets:
            m = o.modifiers.new("Cut", 'BOOLEAN')
            m.operation = 'DIFFERENCE'; m.solver = 'FLOAT'; m.object = cut_obj
            mods.append((o, m))
        _aim_cam(cam_obj, (-24.0, +36.0, 44.0), (-4.0, -2.0, z_cut - 1.5), 32.0)
        scene.render.filepath = str(OUT_DIR / fname)
        bpy.ops.render.render(write_still=True)
        for o, m in mods:
            o.modifiers.remove(m)


if __name__ == "__main__":
    t0 = time.time()
    rep = run_audit()
    if "--audit-only" not in sys.argv:
        if not rep["PASS_ALL"]:
            print("[ABORT] Fresh-open audit failed — fix gates before rendering!")
            sys.exit(2)
        render_all()
        print(f"[DONE] 25 renders complete in {time.time() - t0:.1f}s -> {OUT_DIR}")
