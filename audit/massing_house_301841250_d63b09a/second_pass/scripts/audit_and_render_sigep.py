"""Fresh-open 7-gate technical audit + OPTIX GPU 25-view post-save render suite for
Rank 112: Sigma Phi Epsilon (massing_house_301841250_d63b09a, kind = massing)."""

import hashlib
import json
import math
import os
import sys
import time
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BUILDING_ID = "massing_house_301841250_d63b09a"
SCENE_NAME = f"Building_{BUILDING_ID}"
COLL_NAME = f"Asset_{BUILDING_ID}"
ROOT_NAME = f"AssetRoot_{BUILDING_ID}"
BLEND_PATH = r"C:\Users\Tobin\Documents\Blender\PurdueMap\modular\buildings\massing_house_301841250_d63b09a.blend"
BASE_AUDIT = r"C:\Users\Tobin\Documents\Blender\PurdueMap\audit\massing_house_301841250_d63b09a\second_pass"


def _bbox_world(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def _aabb_overlap(a, b, tol=0.004):
    return (
        min(a[1], b[1]) - max(a[0], b[0]) > tol
        and min(a[3], b[3]) - max(a[2], b[2]) > tol
        and min(a[5], b[5]) - max(a[4], b[4]) > tol
    )


def _shrunk_bvh(obj, deps, eps=0.003):
    eo = obj.evaluated_get(deps)
    me = eo.to_mesh()
    mw = obj.matrix_world
    verts = [mw @ v.co for v in me.vertices]
    if not verts:
        eo.to_mesh_clear()
        return None
    ctr = sum(verts, Vector((0, 0, 0))) / len(verts)
    sverts = []
    for v in verts:
        d = v - ctr
        ln = d.length
        sverts.append(ctr + d * max(0.0, (ln - eps) / ln) if ln > 1e-6 else v)
    polys = [tuple(p.vertices) for p in me.polygons if len(p.vertices) >= 3]
    tris = []
    for p in polys:
        for i in range(1, len(p) - 1):
            tris.append((p[0], p[i], p[i + 1]))
    eo.to_mesh_clear()
    if not tris:
        return None
    return BVHTree.FromPolygons(sverts, tris)


def run_fresh_open_audit(out_dir):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    deps = bpy.context.evaluated_depsgraph_get()
    coll = bpy.data.collections.get(COLL_NAME)
    root = bpy.data.objects.get(ROOT_NAME)
    objs = list(coll.objects) if coll else []

    unparented = [o.name for o in objs if o != root and o.parent != root]
    leaked = [o.name for o in bpy.data.objects if o not in objs]
    cams = [o.name for o in bpy.data.objects if o.type == 'CAMERA']
    lights = [o for o in objs if o.type == 'LIGHT']
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
    unpacked = [i.name for i in bpy.data.images if not i.packed_file]

    # World bounds + neighbor clearance check (Acacia Y_max = 371.795 m, Pike X_min = -286.14 m)
    mesh_objs = [o for o in objs if o.type == 'MESH']
    bboxes = {o.name: _bbox_world(o) for o in mesh_objs}
    all_x0 = min(b[0] for b in bboxes.values())
    all_x1 = max(b[1] for b in bboxes.values())
    all_y0 = min(b[2] for b in bboxes.values())
    all_y1 = max(b[3] for b in bboxes.values())
    all_z0 = min(b[4] for b in bboxes.values())
    all_z1 = max(b[5] for b in bboxes.values())

    # 3D BVH SAT overlap check across all solid non-foliage meshes
    solid = [o for o in mesh_objs if not o.name.startswith("Glazing_") and "_Leaves" not in o.name and "_Wood" not in o.name]
    bvhs = {o.name: _shrunk_bvh(o, deps, 0.003) for o in solid}
    sat_overlaps = []
    names = [o.name for o in solid]
    for i in range(len(names)):
        ni = names[i]; bi = bboxes[ni]; ti = bvhs[ni]
        if ti is None:
            continue
        for j in range(i + 1, len(names)):
            nj = names[j]
            if not _aabb_overlap(bi, bboxes[nj], 0.005):
                continue
            tj = bvhs[nj]
            if tj is not None and ti.overlap(tj):
                sat_overlaps.append([ni, nj])

    # Bi-directional glazing clearance check (outward 1.25 m, inward 0.55 m)
    manifest_path = os.path.join(BASE_AUDIT, "r01", "glazing_manifest.json")
    glazing_list = json.load(open(manifest_path, "r", encoding="utf-8")) if os.path.exists(manifest_path) else []
    ray_objs = [o for o in mesh_objs if not o.name.startswith("Glazing_") and "_Leaves" not in o.name and "_Wood" not in o.name]
    ray_bvhs = {o.name: _shrunk_bvh(o, deps, 0.0) for o in ray_objs}
    blocked_glazing = []
    for rec in glazing_list:
        c = Vector(rec["center_xyz"])
        out_v = Vector((rec["out_xy"][0], rec["out_xy"][1], 0.0)).normalized()
        for dname, dvec, dist in (("out", out_v, 1.25), ("in", -out_v, 0.55)):
            orig = c + dvec * 0.04
            for oname, tree in ray_bvhs.items():
                if tree is None:
                    continue
                loc, _, _, d = tree.ray_cast(orig, dvec, dist)
                if loc is not None:
                    blocked_glazing.append({"glazing": rec["name"], "dir": dname, "hit": oname, "dist": round(d, 3)})
                    break

    sha = hashlib.sha256(open(BLEND_PATH, "rb").read()).hexdigest()
    pass_all = (
        bpy.context.scene.name == SCENE_NAME
        and coll is not None and coll.name == COLL_NAME
        and root is not None and tuple(round(v, 4) for v in root.location) == (0.0, 0.0, 0.0)
        and not bad_lights and not unpacked and not unparented and not leaked and not cams
        and len(bpy.data.fonts) == 0 and len(bpy.data.libraries) == 0
        and all_y0 >= 375.50 and all_x1 <= -310.80
        and len(sat_overlaps) == 0 and len(blocked_glazing) == 0
    )
    report = {
        "blend_sha256": sha,
        "blend_bytes": os.path.getsize(BLEND_PATH),
        "PASS_ALL": pass_all,
        "scene": bpy.context.scene.name,
        "scene_ok": bpy.context.scene.name == SCENE_NAME,
        "collection_ok": coll is not None and coll.name == COLL_NAME,
        "root_ok": root is not None and tuple(round(v, 4) for v in root.location) == (0.0, 0.0, 0.0),
        "object_count": len(objs),
        "mesh_count": len(mesh_objs),
        "light_count": len(lights),
        "bad_visible_lights": bad_lights,
        "image_count": len(bpy.data.images),
        "unpacked_images": unpacked,
        "unparented_objects": unparented,
        "leaked_objects": leaked,
        "cameras_in_blend": cams,
        "fonts_in_blend": len(bpy.data.fonts),
        "libraries_in_blend": len(bpy.data.libraries),
        "world_bounds_xyz": [round(all_x0, 3), round(all_x1, 3), round(all_y0, 3), round(all_y1, 3), round(all_z0, 3), round(all_z1, 3)],
        "clear_of_acacia_south": all_y0 >= 375.50,
        "clear_of_pike_east": all_x1 <= -310.80,
        "sat_overlap_count": len(sat_overlaps),
        "sat_overlaps_sample": sat_overlaps[:25],
        "glazing_checked": len(glazing_list),
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_sample": blocked_glazing[:25],
    }
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "fresh_open_check.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))
    return report


def _setup_cycles(scene, samples=40, res_x=1152, res_y=768):
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transparent_max_bounces = 10
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.exposure = 0.0
    # OPTIX GPU auto-detect w/ CPU fallback!
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for btype in ('OPTIX', 'CUDA'):
            try:
                prefs.compute_device_type = btype
                prefs.get_devices()
                devs = [d for d in prefs.devices if d.type == btype]
                if devs:
                    for d in prefs.devices:
                        d.use = (d.type == btype)
                    scene.cycles.device = 'GPU'
                    print(f"[CYCLES] Using {btype} GPU: {[d.name for d in devs]}")
                    return
            except Exception:
                pass
    except Exception:
        pass
    scene.cycles.device = 'CPU'
    print("[CYCLES] Fallback to CPU")


def _setup_sky(scene, elev_deg=36.0, rot_deg=128.0, strength=1.0):
    w = bpy.data.worlds.new("AuditSky")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = True
    sky.sun_elevation = math.radians(elev_deg)
    sky.sun_rotation = math.radians(rot_deg)
    if hasattr(sky, "air_density"):
        sky.air_density = 1.1
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = w


def _add_render_only_surround_turf(scene):
    """Temporary render-only green matte surround turf at Z=-0.055 (NEVER saved to .blend!)."""
    import bmesh
    me = bpy.data.meshes.new("_TmpSurroundTurf")
    bm = bmesh.new()
    pts = [Vector((-430, 310, -0.055)), Vector((-240, 310, -0.055)), Vector((-240, 500, -0.055)), Vector((-430, 500, -0.055))]
    bm.faces.new([bm.verts.new(p) for p in pts])
    bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new("_TmpTurfMat")
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.06, 0.14, 0.04, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    obj = bpy.data.objects.new("_TmpSurroundTurf", me)
    obj.data.materials.append(m)
    scene.collection.objects.link(obj)
    return obj


def _aim_cam(cam, loc, tgt, lens=30.0, ortho=False, ortho_scale=56.0):
    cam.location = Vector(loc)
    dv = Vector(tgt) - Vector(loc)
    cam.rotation_euler = dv.to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    cam.data.lens = lens
    cam.data.ortho_scale = ortho_scale
    cam.data.clip_start = 0.05
    cam.data.clip_end = 400.0


def render_suite(out_dir):
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    _setup_cycles(scene, samples=44, res_x=1152, res_y=768)
    _setup_sky(scene, 36.0, 128.0, 1.0)
    _add_render_only_surround_turf(scene)

    cd = bpy.data.cameras.new("_AuditCam")
    cam = bpy.data.objects.new("_AuditCam", cd)
    scene.collection.objects.link(cam)
    scene.camera = cam

    ext_views = [
        ("ext_01_nw_hero_waldron_stadium", (-354.5, 434.0, 5.0), (-325.0, 405.5, 5.3), 28.0, False, 56.0, 36.0, 132.0),
        ("ext_02_west_entry_portico_closeup", (-341.0, 404.3, 2.8), (-328.0, 404.3, 4.1), 32.0, False, 56.0, 34.0, 118.0),
        ("ext_03_west_waldron_elev", (-358.5, 398.5, 4.8), (-325.0, 398.5, 5.1), 30.0, False, 56.0, 35.0, 124.0),
        ("ext_04_sw_volleyball_south_wing", (-352.0, 371.0, 4.4), (-323.5, 392.0, 4.7), 29.0, False, 56.0, 36.0, 145.0),
        ("ext_05_north_stadium_sunroom", (-322.0, 439.5, 4.5), (-322.0, 415.0, 5.6), 28.0, False, 56.0, 36.0, 225.0),
        ("ext_06_ne_alley_chimney", (-295.0, 431.5, 5.2), (-320.0, 407.0, 5.6), 29.0, False, 56.0, 36.0, 235.0),
        ("ext_07_east_alley_elev", (-291.5, 397.5, 4.6), (-317.5, 397.5, 5.0), 30.0, False, 56.0, 35.0, 250.0),
        ("ext_08_se_rear_tail", (-297.5, 365.5, 4.8), (-320.0, 389.0, 4.8), 29.0, False, 56.0, 36.0, 220.0),
        ("ext_09_aerial_nw", (-362.0, 438.0, 26.0), (-323.0, 398.0, 4.5), 34.0, False, 56.0, 40.0, 130.0),
        ("ext_10_top_ortho", (-325.0, 399.0, 62.0), (-325.0, 399.0, 0.0), 35.0, True, 55.0, 44.0, 135.0),
    ]
    for name, loc, tgt, lens, ortho, oscl, elev, rot in ext_views:
        _setup_sky(scene, elev, rot, 1.0)
        _aim_cam(cam, loc, tgt, lens, ortho, oscl)
        scene.render.filepath = os.path.join(out_dir, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    # Interior Views (warm balanced exposure!)
    _setup_sky(scene, 38.0, 128.0, 0.85)
    scene.view_settings.exposure = 0.25
    int_views = [
        ("int_01_grand_foyer_stair", (-326.8, 403.6, 1.95), (-320.8, 405.2, 1.85), 21.0),
        ("int_02_great_hall_fireplace_piano", (-318.0, 409.2, 2.00), (-324.8, 414.2, 1.50), 18.0),
        ("int_03_north_sunroom", (-325.9, 417.3, 1.85), (-319.6, 418.4, 1.40), 21.0),
        ("int_04_formal_dining_hall", (-329.3, 393.0, 2.05), (-317.8, 397.4, 1.35), 21.0),
        ("int_05_commercial_kitchen", (-315.4, 382.2, 1.95), (-318.8, 389.0, 1.45), 20.0),
        ("int_06_study_library", (-325.6, 382.2, 1.95), (-321.4, 389.8, 1.45), 20.0),
        ("int_07_restroom_l1_ada", (-321.55, 380.45, 1.85), (-317.6, 377.7, 1.25), 19.0),
        ("int_08_l2_stair_gallery", (-326.5, 401.8, 5.70), (-320.8, 407.2, 5.45), 20.0),
        ("int_09_l2_brothers_suite", (-329.4, 409.2, 5.65), (-324.4, 414.2, 5.05), 20.0),
        ("int_10_l2_skylight_commons", (-325.4, 382.2, 5.70), (-317.4, 389.4, 5.10), 20.0),
        ("int_11_restroom_l2_bath", (-321.50, 377.40, 5.65), (-317.6, 380.2, 5.05), 19.0),
        ("int_12_l3_chapter_billiard_loft", (-326.5, 401.2, 9.15), (-323.8, 409.6, 8.55), 19.0),
    ]
    for name, loc, tgt, lens in int_views:
        _aim_cam(cam, loc, tgt, lens, False, 50.0)
        scene.render.filepath = os.path.join(out_dir, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    # 3 Clean Orthographic Cutaway Floor Plans
    scene.view_settings.exposure = 0.05
    coll = bpy.data.collections.get(COLL_NAME)
    mesh_objs = [o for o in coll.objects if o.type == 'MESH']
    bboxes = {o.name: _bbox_world(o) for o in mesh_objs}
    cutaways = [
        ("plan_01_l1_cutaway", -0.10, 3.60),
        ("plan_02_l2_cutaway", 3.70, 7.00),
        ("plan_03_l3_cutaway", 7.10, 10.22),
    ]
    for name, z_lo, z_hi in cutaways:
        for o in mesh_objs:
            b = bboxes[o.name]
            hide = (b[4] >= z_hi) or (b[5] <= z_lo) or o.name.startswith("Ext_Roof_") or o.name.startswith("Int_Ceil") or o.name.startswith("Site_")
            o.hide_render = hide
        _aim_cam(cam, (-321.5, 398.5, 48.0), (-321.5, 398.5, z_lo + 1.0), 35.0, True, 46.0)
        scene.render.filepath = os.path.join(out_dir, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    print(f"RENDERED 25 VIEWS TO {out_dir} in {time.time() - t0:.1f}s")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    audit_only = "--audit-only" in argv
    rev = "r01"
    for a in argv:
        if a.startswith("--rev="):
            rev = a.split("=", 1)[1]
    out_dir = os.path.join(BASE_AUDIT, rev)
    rep = run_fresh_open_audit(out_dir)
    if not audit_only:
        if not rep.get("PASS_ALL"):
            print("AUDIT FAILED — SKIPPING RENDERS!")
            sys.exit(1)
        render_suite(out_dir)


if __name__ == "__main__":
    main()
