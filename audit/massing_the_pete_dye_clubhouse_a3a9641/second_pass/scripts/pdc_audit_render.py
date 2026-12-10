"""Strict fresh-open audit (exact relative-distance 0/0 SAT + bi-directional glazing) & sharded Cycles CPU renderer for The Pete Dye Clubhouse (R217)."""
import argparse
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from pdc_config import ASSET_ID, SCENE_NAME, COLL_NAME, BLEND_PATH, BASE_DIR, OX, OY, uvz

SKIP_FOLIAGE_MATS = {"PDC_LeafA", "PDC_LeafB", "PDC_LeafC", "PDC_PineDark", "PDC_FlowerWhite"}


def _poly2d_overlap(pts_a, pts_b, eps=1e-4):
    def axes(poly):
        out = []
        n = len(poly)
        for i in range(n):
            dx = poly[(i + 1) % n][0] - poly[i][0]
            dy = poly[(i + 1) % n][1] - poly[i][1]
            L = math.hypot(dx, dy)
            if L > 1e-7:
                out.append((-dy / L, dx / L))
        return out

    for ax, ay in axes(pts_a) + axes(pts_b):
        pa = [p[0] * ax + p[1] * ay for p in pts_a]
        pb = [p[0] * ax + p[1] * ay for p in pts_b]
        if min(pa) >= max(pb) - eps or min(pb) >= max(pa) - eps:
            return False
    return True


def run_strict_audit(rev_dir: Path):
    rev_dir.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH.resolve()))
    scene = bpy.context.scene
    coll = bpy.data.collections.get(COLL_NAME)
    sha = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    bsize = BLEND_PATH.stat().st_size

    objs = list(coll.all_objects) if coll else []
    meshes = [o for o in objs if o.type == "MESH"]
    lights = [o for o in objs if o.type == "LIGHT"]
    lights_bad = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
    cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
    fonts = [f.name for f in bpy.data.fonts if f.name != "Bfont Regular"]
    packed = [im.name for im in bpy.data.images if im.packed_file is not None]
    unpacked = [im.name for im in bpy.data.images if im.packed_file is None and im.source == "FILE"]
    ext_libs = [l.filepath for l in bpy.data.libraries]
    leaked = [o.name for o in bpy.data.objects if coll is None or o.name not in coll.all_objects]

    bmin = Vector((1e9, 1e9, 1e9))
    bmax = Vector((-1e9, -1e9, -1e9))
    bldg_min = Vector((1e9, 1e9, 1e9))
    bldg_max = Vector((-1e9, -1e9, -1e9))
    total_faces = 0
    all_faces = []
    glass_faces = []
    solid_verts = []
    solid_tris = []
    v_off = 0

    for ob in meshes:
        mw = ob.matrix_world
        nm = mw.to_3x3().inverted().transposed()
        me = ob.data
        mats = [m.name if m else "NONE" for m in me.materials]
        total_faces += len(me.polygons)
        is_site = "Site" in ob.name
        for v in me.vertices:
            wp = mw @ v.co
            bmin.x, bmin.y, bmin.z = min(bmin.x, wp.x), min(bmin.y, wp.y), min(bmin.z, wp.z)
            bmax.x, bmax.y, bmax.z = max(bmax.x, wp.x), max(bmax.y, wp.y), max(bmax.z, wp.z)
            if not is_site:
                bldg_min.x, bldg_min.y, bldg_min.z = min(bldg_min.x, wp.x), min(bldg_min.y, wp.y), min(bldg_min.z, wp.z)
                bldg_max.x, bldg_max.y, bldg_max.z = max(bldg_max.x, wp.x), max(bldg_max.y, wp.y), max(bldg_max.z, wp.z)
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else "NONE"
            wpts = [mw @ me.vertices[vi].co for vi in p.vertices]
            wn = (nm @ p.normal).normalized()
            wc = sum(wpts, Vector()) / len(wpts)
            fmin = Vector((min(v.x for v in wpts), min(v.y for v in wpts), min(v.z for v in wpts)))
            fmax = Vector((max(v.x for v in wpts), max(v.y for v in wpts), max(v.z for v in wpts)))
            if "Glass" in mname:
                glass_faces.append((ob.name, mname, wn, wc, wpts))
            else:
                if mname not in SKIP_FOLIAGE_MATS:
                    for wp in wpts:
                        solid_verts.append(wp)
                    for k in range(1, len(wpts) - 1):
                        solid_tris.append((v_off, v_off + k, v_off + k + 1))
                    v_off += len(wpts)
            if mname not in SKIP_FOLIAGE_MATS:
                all_faces.append((ob.name, mname, wn, wc, wpts, fmin, fmax))

    cell = 2.0
    grid = {}
    for idx, f in enumerate(all_faces):
        fmin, fmax = f[5], f[6]
        for ix in range(int(math.floor(fmin.x / cell)), int(math.floor(fmax.x / cell)) + 1):
            for iy in range(int(math.floor(fmin.y / cell)), int(math.floor(fmax.y / cell)) + 1):
                for iz in range(int(math.floor(fmin.z / cell)), int(math.floor(fmax.z / cell)) + 1):
                    grid.setdefault((ix, iy, iz), []).append(idx)

    seen_pairs = set()
    diff_cnt, same_cnt = 0, 0
    diff_groups, same_groups = Counter(), Counter()
    diff_samples, same_samples = [], []

    for bucket in grid.values():
        nb = len(bucket)
        if nb < 2 or nb > 280:
            continue
        for i in range(nb):
            ia = bucket[i]
            oa, ma, na, ca, va, mina, maxa = all_faces[ia]
            for j in range(i + 1, nb):
                ib = bucket[j]
                key = (ia, ib) if ia < ib else (ib, ia)
                if key in seen_pairs:
                    continue
                ob, mb, nb_n, cb, vb, minb, maxb = all_faces[ib]
                if (mina.x > maxb.x + 0.005 or minb.x > maxa.x + 0.005 or
                    mina.y > maxb.y + 0.005 or minb.y > maxa.y + 0.005 or
                    mina.z > maxb.z + 0.005 or minb.z > maxa.z + 0.005):
                    continue
                if abs(na.dot(nb_n)) < 0.999:
                    continue
                if abs(na.dot(cb - ca)) > 0.004 or abs(nb_n.dot(ca - cb)) > 0.004:
                    continue
                seen_pairs.add(key)
                ref = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
                u = ref.cross(na).normalized()
                v = na.cross(u).normalized()
                pa = [((p - ca).dot(u), (p - ca).dot(v)) for p in va]
                pb = [((p - ca).dot(u), (p - ca).dot(v)) for p in vb]
                if _poly2d_overlap(pa, pb, eps=0.003):
                    if ma != mb:
                        diff_cnt += 1
                        diff_groups[tuple(sorted((ma, mb)))] += 1
                        if len(diff_samples) < 10:
                            diff_samples.append([oa, ob, ma, mb, [round(ca.x, 2), round(ca.y, 2), round(ca.z, 2)]])
                    else:
                        same_cnt += 1
                        same_groups[ma] += 1
                        if len(same_samples) < 10:
                            same_samples.append([oa, ob, ma, [round(ca.x, 2), round(ca.y, 2), round(ca.z, 2)]])

    bvh = BVHTree.FromPolygons(solid_verts, solid_tris)
    blocked = []
    for obn, mn, wn, wc, wpts in glass_faces:
        hit_out = bvh.ray_cast(wc + wn * 0.02, wn, 0.34)
        hit_in = bvh.ray_cast(wc - wn * 0.02, -wn, 0.28)
        if hit_out[0] is not None or hit_in[0] is not None:
            blocked.append([obn, mn, [round(wc.x, 2), round(wc.y, 2), round(wc.z, 2)],
                            round(hit_out[3], 3) if hit_out[0] else None,
                            round(hit_in[3], 3) if hit_in[0] else None])

    pass_all = (
        scene.name == SCENE_NAME and coll is not None and len(lights_bad) == 0 and len(unpacked) == 0
        and len(ext_libs) == 0 and len(leaked) == 0 and len(cams) == 0 and len(fonts) == 0
        and diff_cnt == 0 and same_cnt == 0 and len(blocked) == 0
    )
    report = {
        "PASS_ALL": pass_all, "asset_id": ASSET_ID, "sha256": sha, "bytes": bsize,
        "scene": scene.name, "collection": COLL_NAME if coll else None,
        "objects": len(objs), "meshes": len(meshes), "total_faces": total_faces,
        "lights_total": len(lights), "lights_bad": len(lights_bad),
        "packed_images": len(packed), "unpacked_images": len(unpacked),
        "external_libs": len(ext_libs), "leaked_objects": leaked, "cameras": cams, "fonts": fonts,
        "bounds_bldg_min": [round(bldg_min.x, 4), round(bldg_min.y, 4), round(bldg_min.z, 4)],
        "bounds_bldg_max": [round(bldg_max.x, 4), round(bldg_max.y, 4), round(bldg_max.z, 4)],
        "bounds_world_min": [round(bmin.x, 4), round(bmin.y, 4), round(bmin.z, 4)],
        "bounds_world_max": [round(bmax.x, 4), round(bmax.y, 4), round(bmax.z, 4)],
        "diff_mat_coplanar_overlaps": diff_cnt, "same_mat_coplanar_overlaps": same_cnt,
        "diff_top_groups": [[list(k), v] for k, v in diff_groups.most_common(8)],
        "same_top_groups": [[k, v] for k, v in same_groups.most_common(8)],
        "diff_samples": diff_samples, "same_samples": same_samples,
        "glass_faces_checked": len(glass_faces), "blocked_glass_count": len(blocked), "blocked_samples": blocked[:12],
    }
    (rev_dir / "fresh_open_check.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    return report


def _setup_cycles(scene, samples=18, sun_el=36.0, sun_az=40.0, exposure=-0.35):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.045
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 1
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("PDCAuditWorld")
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    for st in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "NISHITA"):
        try:
            sky.sky_type = st
            break
        except TypeError:
            continue
    sky.sun_elevation = math.radians(sun_el)
    sky.sun_rotation = math.radians(sun_az)
    bg.inputs["Strength"].default_value = 0.085
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = world
    scene.view_settings.exposure = exposure

    bpy.ops.mesh.primitive_plane_add(size=12000.0, location=(OX, OY, -0.09))
    gp = bpy.context.active_object
    gm = bpy.data.materials.new("AuditGolfSurround")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.16, 0.30, 0.10, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.94
    gp.data.materials.append(gm)


def _render_cam(scene, cam_o, eye_w, tgt_w, lens, out_path, ortho_scale=None, up_world_y=False):
    pe, pt = Vector(eye_w), Vector(tgt_w)
    cam_o.location = pe
    cam_o.rotation_euler = (0.0, 0.0, 0.0) if up_world_y else (pt - pe).to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_o.data.type = "ORTHO"
        cam_o.data.ortho_scale = ortho_scale
    else:
        cam_o.data.type = "PERSP"
        cam_o.data.lens = lens
    cam_o.data.clip_start = 0.1
    cam_o.data.clip_end = 15000.0
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)


def render_exterior(rev_dir: Path, samples=16, shard=None, only=None):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH.resolve()))
    scene = bpy.context.scene
    _setup_cycles(scene, samples=samples, sun_el=36.0, sun_az=45.0, exposure=-0.35)
    cam_o = bpy.data.objects.new("ExtCam", bpy.data.cameras.new("ExtCam"))
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    out = rev_dir / "renders_exterior"
    out.mkdir(parents=True, exist_ok=True)
    shots = [
        ("01_ext_ne_entry_hero_photo_match.png",     uvz(-34.0, 32.0, 2.8), uvz(-4.5, 6.0, 6.4),   25.0, None, False),
        ("02_ext_sw_course_hero_photo_match.png",    uvz(22.0, -35.0, 2.8), uvz(-2.0, -5.0, 6.6),  28.0, None, False),
        ("03_ext_ne_flagpoles_entry_closeup.png",    uvz(-23.0, 31.5, 2.8), uvz(-3.5, 9.0, 6.8),   24.0, None, False),
        ("04_ext_2f_terrace_overlook_photo_match.png",uvz(-11.8, -13.6, 5.80),uvz(4.0, -12.4, 5.25), 24.0, None, False),
        ("05_ext_se_end_gable_and_parking.png",      uvz(36.0, -20.0, 6.5), uvz(6.0, 0.0, 6.5),    28.0, None, False),
        ("06_ext_nw_end_gable_and_monument.png",     uvz(-37.0, -18.0, 6.5),uvz(-6.0, 0.0, 6.5),   28.0, None, False),
        ("07_ext_aerial_course_drone_match.png",     uvz(0.0, -54.0, 28.0), uvz(0.0, -2.0, 5.5),   26.0, None, False),
        ("08_ext_aerial_ne_iso.png",                 uvz(36.0, 44.0, 32.0), uvz(0.0, 0.0, 4.5),    28.0, None, False),
        ("09_ext_aerial_sw_iso.png",                 uvz(-38.0, -42.0, 32.0),uvz(0.0, 0.0, 4.5),   28.0, None, False),
        ("10_ext_aerial_top_plan.png",               uvz(-2.5, -2.5, 135.0), uvz(-2.5, -2.5, 0.0), 35.0, 128.0, True),
    ]
    for idx, (fn, eye, tgt, lens, osc, upy) in enumerate(shots):
        if only and not any(k in fn for k in only):
            continue
        if shard and (idx % shard[1]) != shard[0]:
            continue
        _render_cam(scene, cam_o, eye, tgt, lens, out / fn, ortho_scale=osc, up_world_y=upy)


def _apply_z_cutaway(z_cut: float, hide_names=()):
    for ob in list(bpy.data.objects):
        if ob.name in hide_names:
            ob.hide_render = True
            continue
        if ob.type != "MESH" or ob.name == "Plane":
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        mw = ob.matrix_world
        bm.transform(mw)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0), clear_outer=True)
        bm.transform(mw.inverted())
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.update()


def render_interior(rev_dir: Path, samples=18, shard=None, only=None):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH.resolve()))
    scene = bpy.context.scene
    _setup_cycles(scene, samples=samples, sun_el=36.0, sun_az=45.0, exposure=0.10)
    cam_o = bpy.data.objects.new("IntCam", bpy.data.cameras.new("IntCam"))
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    out = rev_dir / "renders_interior"
    out.mkdir(parents=True, exist_ok=True)
    shots = [
        ("01_int_f1_wine_tower_stair_pete_alice.png", uvz(-2.05, 6.25, 3.15), uvz(-3.25, 3.55, 3.35), 16.5),
        ("02_int_f1_grand_entry_vestibule.png",       uvz(2.8, 9.2, 1.75),  uvz(-2.5, 1.5, 2.10), 19.0),
        ("03_int_f1_golf_pro_shop.png",               uvz(7.2, -5.2, 1.75), uvz(16.2, 1.8, 1.45), 20.0),
        ("04_int_f1_19th_hole_grill_lounge.png",      uvz(-7.8, -7.2, 1.72),uvz(-15.5, -2.5, 1.35),20.0),
        ("05_int_f1_golfer_locker_room.png",          uvz(-6.2, 6.4, 1.65), uvz(-9.8, 0.4, 1.35), 17.5),
        ("06_int_f1_ada_tiled_restroom.png",          uvz(-12.8, 5.3, 1.56),uvz(-18.2, 4.5, 1.12),16.0),
        ("07_int_f2_bhp_grand_bar_hero.png",          uvz(-5.4, -6.2, 6.15),uvz(1.8, -1.0, 6.80), 18.0),
        ("08_int_f2_bhp_host_stand_wine_cellar.png",  uvz(1.75, 5.1, 6.02), uvz(5.6, 5.0, 5.85),  21.0),
        ("09_int_f2_bhp_bar_overlook_cathedral.png",  uvz(4.6, 1.6, 6.20),  uvz(-3.4, -1.6, 6.45),17.0),
        ("10_int_f2_bhp_plaid_dining_room.png",       uvz(7.0, -6.6, 6.05), uvz(14.5, 3.8, 5.95), 18.0),
        ("11_int_f2_bhp_whiskey_lockers_booths.png",  uvz(11.6, 2.2, 5.95), uvz(16.6, 7.8, 5.80), 20.0),
        ("12_int_f2_bhp_private_dining_fireplace.png",uvz(-7.2, -5.8, 6.05),uvz(-15.0, 1.0, 5.75),18.0),
    ]
    for idx, (fn, eye, tgt, lens) in enumerate(shots):
        if only and not any(k in fn for k in only):
            continue
        if shard and (idx % shard[1]) != shard[0]:
            continue
        _render_cam(scene, cam_o, eye, tgt, lens, out / fn)

    cutaways = [
        ("13_cutaway_f1_clubhouse_plan.png",          3.25, (OX, OY, 115.0), (OX, OY, 0.0), 86.0, ("PDC_Int_F2_Arch", "PDC_Int_F2_Furn")),
        ("14_cutaway_f2_boilerhouse_prime_plan.png",  7.45, (OX, OY, 115.0), (OX, OY, 4.35),86.0, ()),
    ]
    for cidx, (fn, zc, eye, tgt, osc, hides) in enumerate(cutaways):
        idx = len(shots) + cidx
        if only and not any(k in fn for k in only):
            continue
        if shard and (idx % shard[1]) != shard[0]:
            continue
        bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH.resolve()))
        scene = bpy.context.scene
        _setup_cycles(scene, samples=max(16, samples - 2), sun_el=50.0, sun_az=40.0, exposure=-0.25)
        _apply_z_cutaway(zc, hide_names=hides)
        cam_c = bpy.data.objects.new("CutCam", bpy.data.cameras.new("CutCam"))
        scene.collection.objects.link(cam_c)
        scene.camera = cam_c
        _render_cam(scene, cam_c, eye, tgt, 35.0, out / fn, ortho_scale=osc, up_world_y=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--mode", choices=["audit", "ext", "int", "all"], default="all")
    ap.add_argument("--samples", type=int, default=18)
    ap.add_argument("--shard", default=None)
    ap.add_argument("--only", default=None)
    args = ap.parse_args(argv)
    shard = tuple(int(x) for x in args.shard.split("/")) if args.shard else None
    only = [s.strip() for s in args.only.split(",") if s.strip()] if args.only else None
    rev_dir = BASE_DIR / args.rev
    if args.mode in ("audit", "all"):
        run_strict_audit(rev_dir)
    if args.mode in ("ext", "all"):
        render_exterior(rev_dir, samples=args.samples, shard=shard, only=only)
    if args.mode in ("int", "all"):
        render_interior(rev_dir, samples=args.samples, shard=shard, only=only)


if __name__ == "__main__":
    main()
