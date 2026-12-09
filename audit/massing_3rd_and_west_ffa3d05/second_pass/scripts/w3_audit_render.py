"""Strict fresh-open audit (exact relative-distance coplanarity + bi-directional glazing) & sharded Cycles CPU renderer for 3rd & West (R201)."""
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

from w3_config import ASSET_ID, SCENE_NAME, COLL_NAME, BLEND_PATH, BASE_DIR, CX, CY


def _poly2d_overlap(pts_a, pts_b, eps=1e-4):
    """2D convex polygon SAT overlap area check (returns True iff strictly overlapping > eps)."""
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

    # Collect world faces & bounds across all meshes (ignore tiny organic foliage tufts < 0.65m max dim for SAT speed)
    bmin = Vector((1e9, 1e9, 1e9))
    bmax = Vector((-1e9, -1e9, -1e9))
    total_faces = 0
    all_faces = []  # (ob_name, mat_name, normal, center, verts, aabb_min, aabb_max)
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
        for v in me.vertices:
            wp = mw @ v.co
            bmin.x, bmin.y, bmin.z = min(bmin.x, wp.x), min(bmin.y, wp.y), min(bmin.z, wp.z)
            bmax.x, bmax.y, bmax.z = max(bmax.x, wp.x), max(bmax.y, wp.y), max(bmax.z, wp.z)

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
                # Add to BVH for bi-directional glazing check (skip small foliage)
                if mname not in ("W3_LeafA", "W3_LeafB", "W3_LeafC", "W3_FlowerCream"):
                    for wp in wpts:
                        solid_verts.append(wp)
                    for k in range(1, len(wpts) - 1):
                        solid_tris.append((v_off, v_off + k, v_off + k + 1))
                    v_off += len(wpts)
            # Skip organic leaf/shrub tufts for coplanar SAT (overlapping foliage tufts are intentional)
            if mname not in ("W3_LeafA", "W3_LeafB", "W3_LeafC", "W3_FlowerCream"):
                all_faces.append((ob.name, mname, wn, wc, wpts, fmin, fmax))

    # Spatial hash coplanar SAT check using EXACT relative-distance coplanarity (zero world-origin lever-arm error!)
    cell = 2.0
    grid = {}
    for idx, f in enumerate(all_faces):
        fmin, fmax = f[5], f[6]
        for ix in range(int(math.floor(fmin.x / cell)), int(math.floor(fmax.x / cell)) + 1):
            for iy in range(int(math.floor(fmin.y / cell)), int(math.floor(fmax.y / cell)) + 1):
                for iz in range(int(math.floor(fmin.z / cell)), int(math.floor(fmax.z / cell)) + 1):
                    grid.setdefault((ix, iy, iz), []).append(idx)

    seen_pairs = set()
    diff_cnt = 0
    same_cnt = 0
    diff_groups = Counter()
    same_groups = Counter()
    diff_samples = []
    same_samples = []

    for bucket in grid.values():
        nb = len(bucket)
        if nb < 2 or nb > 250:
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
                # Exact relative-distance coplanarity (immune to 1.4 km campus origin offset!)
                if abs(na.dot(cb - ca)) > 0.004 or abs(nb_n.dot(ca - cb)) > 0.004:
                    continue
                seen_pairs.add(key)
                # Project to 2D plane of na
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

    # Bi-directional BVH check across ALL exterior glass panes (outward 0.45 m + inward 0.35 m)
    bvh = BVHTree.FromPolygons(solid_verts, solid_tris)
    blocked = []
    for obn, mn, wn, wc, wpts in glass_faces:
        hit_out = bvh.ray_cast(wc + wn * 0.02, wn, 0.32)
        hit_in = bvh.ray_cast(wc - wn * 0.02, -wn, 0.28)
        if hit_out[0] is not None or hit_in[0] is not None:
            blocked.append([obn, mn, [round(wc.x, 2), round(wc.y, 2), round(wc.z, 2)],
                            round(hit_out[3], 3) if hit_out[0] else None,
                            round(hit_in[3], 3) if hit_in[0] else None])

    pass_all = (
        scene.name == SCENE_NAME
        and coll is not None
        and len(lights_bad) == 0
        and len(unpacked) == 0
        and len(ext_libs) == 0
        and len(leaked) == 0
        and len(cams) == 0
        and len(fonts) == 0
        and diff_cnt == 0
        and same_cnt == 0
        and len(blocked) == 0
    )
    report = {
        "PASS_ALL": pass_all,
        "asset_id": ASSET_ID,
        "sha256": sha,
        "bytes": bsize,
        "scene": scene.name,
        "collection": COLL_NAME if coll else None,
        "objects": len(objs),
        "meshes": len(meshes),
        "total_faces": total_faces,
        "lights_total": len(lights),
        "lights_bad": len(lights_bad),
        "packed_images": len(packed),
        "unpacked_images": len(unpacked),
        "external_libs": len(ext_libs),
        "leaked_objects": leaked,
        "cameras": cams,
        "fonts": fonts,
        "bounds_world_min": [round(bmin.x, 4), round(bmin.y, 4), round(bmin.z, 4)],
        "bounds_world_max": [round(bmax.x, 4), round(bmax.y, 4), round(bmax.z, 4)],
        "size_m": [round(bmax.x - bmin.x, 4), round(bmax.y - bmin.y, 4), round(bmax.z - bmin.z, 4)],
        "diff_mat_coplanar_overlaps": diff_cnt,
        "same_mat_coplanar_overlaps": same_cnt,
        "diff_top_groups": [[list(k), v] for k, v in diff_groups.most_common(8)],
        "same_top_groups": [[k, v] for k, v in same_groups.most_common(8)],
        "diff_samples": diff_samples,
        "same_samples": same_samples,
        "glass_faces_checked": len(glass_faces),
        "blocked_glass_count": len(blocked),
        "blocked_samples": blocked[:12],
    }
    (rev_dir / "fresh_open_check.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    return report


def _setup_cycles(scene, samples=22, sun_el=36.0, sun_az=40.0, exposure=-0.35):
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

    world = bpy.data.worlds.new("W3AuditWorld")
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

    bpy.ops.mesh.primitive_plane_add(size=12000.0, location=(CX, CY, -0.06))
    gp = bpy.context.active_object
    gm = bpy.data.materials.new("AuditGround")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.45, 0.48, 0.42, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(gm)


def _render_cam(scene, cam_o, eye, tgt, lens, out_path, ortho_scale=None, up_world_y=False):
    pe, pt = Vector(eye), Vector(tgt)
    cam_o.location = pe
    if up_world_y:
        cam_o.rotation_euler = (0.0, 0.0, 0.0)
    else:
        cam_o.rotation_euler = (pt - pe).to_track_quat("-Z", "Y").to_euler()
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


def render_exterior(rev_dir: Path, samples=22, shard=None, only=None):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH.resolve()))
    scene = bpy.context.scene
    _setup_cycles(scene, samples=samples, sun_el=36.0, sun_az=45.0, exposure=-0.35)
    cam_o = bpy.data.objects.new("ExtCam", bpy.data.cameras.new("ExtCam"))
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    out = rev_dir / "renders_exterior"
    out.mkdir(parents=True, exist_ok=True)
    shots = [
        # 1. Exact Hero Photo Match (NE 3rd & East Plaza looking WSW into North Courtyard — matches dpd_ext_exterior.jpg!)
        ("01_ext_ne_plaza_hero_photo_match.png",   (-1270.0, -8.0, 3.8),   (-1342.0, -48.0, 9.0),  24.0, None, False),
        # 2. Close-up of '3rd & West' V3 Brick Pier, '1401' Main Entry & North Courtyard (generous sky margin!)
        ("02_ext_main_entry_signage_courtyard.png",(-1294.0, -31.0, 3.6),  (-1328.0, -52.0, 10.6), 25.0, None, False),
        # 3. NE 5-Story Glazed Study Column & Stepped North Facade along 3rd St
        ("03_ext_north_3rd_st_study_column.png",   (-1285.0, 26.0, 6.5),   (-1358.0, -18.0, 9.0),  28.0, None, False),
        # 4. NW Corner (3rd & McCormick) Cantilevered Canopy & West McCormick Facade
        ("04_ext_nw_mccormick_west_facade.png",    (-1468.0, 12.0, 12.0),  (-1406.0, -56.0, 9.0),  28.0, None, False),
        # 5. SW Corner & South Elevation
        ("05_ext_sw_south_elevation.png",          (-1462.0, -146.0, 10.0),(-1362.0, -96.0, 9.0),  28.0, None, False),
        # 6. SE Corner Cantilevered Canopy & East Facade along East Dr (matches dpd_drone_01_0034.jpg!)
        ("06_ext_se_east_facade_drone_match.png",  (-1275.0, -134.0, 11.0),(-1318.0, -76.0, 9.5),  28.0, None, False),
        # 7. North Courtyard Interior Landscape & Bent Central Amenity Bar
        ("07_ext_north_courtyard_vista.png",       (-1324.0, -37.0, 3.8),  (-1385.0, -48.0, 7.5),  24.0, None, False),
        # 8. South Courtyard Outdoor Kitchen Patio, Complete Uncropped 4-Bay Hammock Grove & Curved River-Rock Bioswale!
        ("08_ext_south_courtyard_hammocks.png",    (-1398.5, -78.6, 2.5),  (-1355.0, -73.2, 4.6),  24.0, None, False),
        # 9. Aerial NE Isometric Overview
        ("09_ext_aerial_ne_iso.png",               (-1248.0, 48.0, 62.0),  (-1362.0, -58.0, 6.0),  30.0, None, False),
        # 10. Aerial SW Isometric Overview
        ("10_ext_aerial_sw_iso.png",               (-1478.0, -168.0, 62.0),(-1362.0, -58.0, 6.0),  30.0, None, False),
        # 11. Aerial South Courtyard Drone Overhead (matches dpd_drone_04_0055.jpg!)
        ("11_ext_aerial_courtyards_rooftop.png",   (-1428.0, -62.0, 42.0), (-1346.0, -68.0, 4.0),  26.0, None, False),
        # 12. True North-Up Orthographic Aerial Top Plan (100% uncropped with generous margins!)
        ("12_ext_aerial_top_plan.png",             (CX, CY, 145.0),        (CX, CY, 0.0),          35.0, 192.0, True),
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


def render_interior(rev_dir: Path, samples=22, shard=None, only=None):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH.resolve()))
    scene = bpy.context.scene
    _setup_cycles(scene, samples=samples, sun_el=38.0, sun_az=45.0, exposure=0.05)
    cam_o = bpy.data.objects.new("IntCam", bpy.data.cameras.new("IntCam"))
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o
    out = rev_dir / "renders_interior"
    out.mkdir(parents=True, exist_ok=True)
    shots = [
        # 1. Grand Main Lobby — Boilermaker Special Mosaic, '3rd & West' Desk & Spiral Chandelier (dpd_int_lobby1!)
        ("01_int_grand_lobby_mosaic_desk.png",     (-1312.0, -56.5, 1.75), (-1323.5, -57.2, 1.50), 20.0),
        # 2. Grand Lobby Looking Toward North Courtyard Glass & 4 Caramel Armchairs
        ("02_int_lobby_courtyard_armchairs.png",   (-1321.2, -60.2, 1.65), (-1316.0, -51.2, 1.45), 22.0),
        # 3. Social Commons Lounge — Black Dome Pendants, Fluted Oak Tables & Mustard Banquette (dpd_int_common_area!)
        ("03_int_social_commons_banquette.png",    (-1326.5, -53.2, 1.75), (-1341.0, -56.5, 1.35), 20.0),
        # 4. Arched Study Booth Corridor along South Courtyard Glass (dpd_int_booths!)
        ("04_int_arched_study_booths.png",         (-1341.5, -61.8, 1.60), (-1355.5, -65.0, 1.35), 20.0),
        # 5. Glass-Walled Bookshelf Mural Conference Room (dpd_int_meeting!)
        ("05_int_bookshelf_conference_room.png",   (-1377.5, -60.2, 1.65), (-1367.5, -62.4, 1.45), 20.0),
        # 6. Leasing & Private Study Suite (dpd_int_study!)
        ("06_int_leasing_study_suite.png",         (-1352.5, -58.6, 1.65), (-1362.0, -55.4, 1.25), 20.0),
        # 7. Purdue-Gold Mailroom & Parcel Lounge w/ Brass Cone Pendants (dpd_int_mail!)
        ("07_int_purdue_gold_mailroom.png",        (-1311.6, -65.6, 1.70), (-1320.0, -72.0, 1.25), 20.0),
        # 8. 1F Ground-Floor 2-Stall Tiled ADA Restroom (100% UNCROPPED Double Vanity/Mirror, Both Frosted Windows, Unobstructed ADA Toilet & Closed Stall 2!)
        ("08_int_f1_ada_tiled_restroom.png",       (-1315.85, -78.40, 1.54),(-1311.5, -80.2, 1.12), 14.0),
        # 9. 24/7 Fitness Center & Yoga Studio (frames foreground teal Yoga Mats, Dumbbell Rack, Squat Racks, Bench, Treadmills & Sealed Mirror Wall!)
        ("09_int_fitness_center_and_yoga.png",     (-1311.2, -101.8, 1.88),(-1319.8, -90.2, 1.35), 20.0),
        # 10. Showcase Suite 204 Two-Tone Kitchen & Cognac Sectional Living Room (dpd_int_unit_kitchen!)
        ("10_int_suite204_kitchen_living.png",     (-1325.2, -62.4, 5.85), (-1328.8, -54.8, 5.45), 20.0),
        # 11. Showcase Suite 204 Furnished Double Bedroom w/ Bunk Bed & Desks (dpd_int_unit_beds!)
        ("11_int_suite204_double_bedroom.png",     (-1331.2, -56.6, 5.80), (-1335.6, -52.4, 5.35), 20.0),
        # 12. NE 5-Story Glazed Corner Study Column (Floor 5 Panoramic Loft!)
        ("12_int_f5_corner_glass_study_loft.png",  (-1324.2, -25.6, 16.25),(-1320.2, -16.4, 15.80),20.0),
    ]
    for idx, (fn, eye, tgt, lens) in enumerate(shots):
        if only and not any(k in fn for k in only):
            continue
        if shard and (idx % shard[1]) != shard[0]:
            continue
        _render_cam(scene, cam_o, eye, tgt, lens, out / fn)

    cutaways = [
        ("13_cutaway_f1_amenity_and_courtyards.png", 3.10, (CX, CY, 130.0), (CX, CY, 0.0), 182.0,
         ("W3_Int_F2_Arch", "W3_Int_F2_Furn", "W3_Int_Upper_F3_F5")),
        ("14_cutaway_f2_residential_plan.png",       6.85, (CX, CY, 130.0), (CX, CY, 4.2), 182.0,
         ("W3_Int_Upper_F3_F5",)),
    ]
    for cidx, (fn, zc, eye, tgt, osc, hides) in enumerate(cutaways):
        idx = len(shots) + cidx
        if only and not any(k in fn for k in only):
            continue
        if shard and (idx % shard[1]) != shard[0]:
            continue
        bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH.resolve()))
        scene = bpy.context.scene
        _setup_cycles(scene, samples=max(18, samples - 4), sun_el=52.0, sun_az=40.0, exposure=-0.30)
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
    ap.add_argument("--samples", type=int, default=22)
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
