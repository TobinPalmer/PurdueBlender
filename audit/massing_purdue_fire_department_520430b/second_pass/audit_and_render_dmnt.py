#!/usr/bin/env python3
"""
Fresh-open technical audit + Cycles exterior/interior/cutaway review renderer for DMNT (R173).
Usage:
  blender.exe --background --factory-startup --python audit_and_render_dmnt.py -- --rev r01 --mode all
  blender.exe --background --factory-startup --python audit_and_render_dmnt.py -- --rev r01 --mode audit
  blender.exe --background --factory-startup --python audit_and_render_dmnt.py -- --rev r01 --mode ext --only ext_01,ext_04
"""
import argparse
import hashlib
import json
import math
import pathlib
import sys
import time
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
ASSET_ID  = "massing_purdue_fire_department_520430b"
BLEND_PATH = REPO_ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"
AUDIT_BASE = REPO_ROOT / "audit" / ASSET_ID / "second_pass"

EXPECTED_SCENE = f"Building_{ASSET_ID}"
EXPECTED_COLL  = f"Asset_{ASSET_ID}"
EXPECTED_ROOT  = f"AssetRoot_{ASSET_ID}"

THETA_RAD = -0.020862
CT, ST = math.cos(THETA_RAD), math.sin(THETA_RAD)


def uvz(u, v, z):
    return Vector((u * CT - v * ST, u * ST + v * CT, z))


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--mode", default="all", choices=["audit", "ext", "int", "cutaways", "all"])
    ap.add_argument("--only", default="")
    ap.add_argument("--samples", type=int, default=48)
    ap.add_argument("--res", default="1024x640")
    return ap.parse_args(argv)


def _extract_components_boxes(obj):
    """Extract building-aligned (u, v, z) OBB per connected mesh component for exact rotated SAT check."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    mw = obj.matrix_world
    visited = set()
    boxes = []
    for f in bm.faces:
        if f.index in visited:
            continue
        stack = [f]
        visited.add(f.index)
        pts = []
        n_faces = 0
        while stack:
            cf = stack.pop()
            n_faces += 1
            for v in cf.verts:
                w = mw @ v.co
                u =  w.x * CT + w.y * ST
                vv = -w.x * ST + w.y * CT
                pts.append(Vector((u, vv, w.z)))
                for lf in v.link_faces:
                    if lf.index not in visited:
                        visited.add(lf.index)
                        stack.append(lf)
        if not pts or n_faces <= 2:
            continue
        xs = [p.x for p in pts]
        ys = [p.y for p in pts]
        zs = [p.z for p in pts]
        mn = Vector((min(xs), min(ys), min(zs)))
        mx = Vector((max(xs), max(ys), max(zs)))
        dims = mx - mn
        if min(dims.x, dims.y, dims.z) < 0.002:
            continue
        boxes.append((mn, mx, len(pts)))
    bm.free()
    return boxes


def _aabb_overlap_depth(a, b):
    ox = min(a[1].x, b[1].x) - max(a[0].x, b[0].x)
    oy = min(a[1].y, b[1].y) - max(a[0].y, b[0].y)
    oz = min(a[1].z, b[1].z) - max(a[0].z, b[0].z)
    if ox > 0 and oy > 0 and oz > 0:
        return min(ox, oy, oz)
    return 0.0


def run_fresh_open_audit(out_dir: pathlib.Path):
    """Run complete fresh-open audit (manifest, bounds, lights, packed images, SAT, blocked glazing)."""
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    deps = bpy.context.evaluated_depsgraph_get()

    sha = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    scenes = [s.name for s in bpy.data.scenes]
    colls  = [c.name for c in bpy.data.collections]
    coll   = bpy.data.collections.get(EXPECTED_COLL)
    root   = bpy.data.objects.get(EXPECTED_ROOT)

    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    lights = [o for o in bpy.data.objects if o.type == 'LIGHT']
    cameras = [o.name for o in bpy.data.objects if o.type == 'CAMERA']
    fonts   = [f.name for f in bpy.data.fonts]
    ext_libs = [l.filepath for l in bpy.data.libraries]

    # Bounds
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in meshes:
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c)
            mn.x = min(mn.x, p.x); mn.y = min(mn.y, p.y); mn.z = min(mn.z, p.z)
            mx.x = max(mx.x, p.x); mx.y = max(mx.y, p.y); mx.z = max(mx.z, p.z)

    # Parent & collection checks
    strays = []
    for o in bpy.data.objects:
        if coll is None or o.name not in coll.objects:
            strays.append(f"unlinked:{o.name}")
        if o.name != EXPECTED_ROOT and (o.parent is None or o.parent.name != EXPECTED_ROOT):
            strays.append(f"unparented:{o.name}")

    # Invisible lights check
    bad_lights = []
    for lo in lights:
        if lo.visible_camera or lo.visible_glossy or lo.visible_transmission or lo.visible_shadow:
            bad_lights.append(lo.name)

    # Packed images check
    unpacked = [img.name for img in bpy.data.images if img.packed_file is None]

    # Strict SAT overlap check (volumetric solid components across & within meshes, thresh = 0.003 m)
    THRESH = 0.003
    comp_map = {}
    for o in meshes:
        if "ArchGlazing" in o.name or "Landscaping" in o.name:
            continue
        comp_map[o.name] = _extract_components_boxes(o)

    sat_intra = []
    sat_inter = []
    names = sorted(comp_map.keys())
    for n in names:
        boxes = comp_map[n]
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                d = _aabb_overlap_depth(boxes[i], boxes[j])
                if d > THRESH:
                    sat_intra.append({"obj": n, "i": i, "j": j, "depth_m": round(d, 4),
                                      "a_min": [round(x, 3) for x in boxes[i][0]],
                                      "a_max": [round(x, 3) for x in boxes[i][1]],
                                      "b_min": [round(x, 3) for x in boxes[j][0]],
                                      "b_max": [round(x, 3) for x in boxes[j][1]]})
    for idx_a in range(len(names)):
        for idx_b in range(idx_a + 1, len(names)):
            na, nb = names[idx_a], names[idx_b]
            ba, bb = comp_map[na], comp_map[nb]
            for i, a in enumerate(ba):
                for j, b in enumerate(bb):
                    d = _aabb_overlap_depth(a, b)
                    if d > THRESH:
                        sat_inter.append({"a": na, "b": nb, "depth_m": round(d, 4),
                                          "a_min": [round(x, 3) for x in a[0]],
                                          "a_max": [round(x, 3) for x in a[1]],
                                          "b_min": [round(x, 3) for x in b[0]],
                                          "b_max": [round(x, 3) for x in b[1]]})

    # Blocked exterior glazing check (raycast both sides of every glass polygon against opaque meshes)
    glazing_obj = bpy.data.objects.get("DMNT_Ext_ArchGlazing")
    opaque_bvhs = []
    for o in meshes:
        if o.name in ("DMNT_Ext_ArchGlazing", "DMNT_Site_Landscaping"):
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        opaque_bvhs.append((o.name, BVHTree.FromBMesh(bm)))
        bm.free()

    glazing_total = 0
    glazing_blocked = []
    if glazing_obj is not None:
        mw = glazing_obj.matrix_world
        for poly in glazing_obj.data.polygons:
            glazing_total += 1
            c = mw @ poly.center
            n = (mw.to_3x3() @ poly.normal).normalized()
            # Cast 0.16 m outward and 0.16 m inward — must NOT hit opaque brick/wall/frame within 0.16 m!
            for side, sgn in (("out", 1.0), ("in", -1.0)):
                orig = c + n * (sgn * 0.008)
                for oname, bvh in opaque_bvhs:
                    hit, _, _, dist = bvh.ray_cast(orig, n * sgn, 0.16)
                    if hit is not None:
                        glazing_blocked.append({
                            "poly": poly.index, "side": side, "hit_obj": oname,
                            "dist_m": round(dist, 4), "center": [round(v, 3) for v in c],
                        })
                        break

    pass_all = (
        scenes == [EXPECTED_SCENE]
        and EXPECTED_COLL in colls
        and root is not None
        and len(strays) == 0
        and len(cameras) == 0
        and len(fonts) == 0
        and len(ext_libs) == 0
        and len(bad_lights) == 0
        and len(unpacked) == 0
        and len(sat_inter) == 0
        and len(sat_intra) == 0
        and len(glazing_blocked) == 0
    )

    report = {
        "asset_id": ASSET_ID,
        "blend_path": str(BLEND_PATH),
        "blend_bytes": BLEND_PATH.stat().st_size,
        "blend_sha256": sha,
        "blend_mtime": BLEND_PATH.stat().st_mtime,
        "PASS_ALL": pass_all,
        "scenes": scenes,
        "expected_scene": EXPECTED_SCENE,
        "collections": colls,
        "root_found": root is not None,
        "mesh_count": len(meshes),
        "vert_count": sum(len(o.data.vertices) for o in meshes),
        "poly_count": sum(len(o.data.polygons) for o in meshes),
        "light_count": len(lights),
        "bad_lights": bad_lights,
        "image_count": len(bpy.data.images),
        "unpacked_images": unpacked,
        "cameras": cameras,
        "fonts": fonts,
        "external_libs": ext_libs,
        "strays": strays,
        "bounds_local_m": {
            "x": [round(mn.x, 4), round(mx.x, 4)],
            "y": [round(mn.y, 4), round(mx.y, 4)],
            "z": [round(mn.z, 4), round(mx.z, 4)],
        },
        "sat_inter_count": len(sat_inter),
        "sat_intra_count": len(sat_intra),
        "sat_inter_sample": sat_inter[:15],
        "sat_intra_sample": sat_intra[:15],
        "glazing_total_panes": glazing_total,
        "glazing_blocked_count": len(glazing_blocked),
        "glazing_blocked_sample": glazing_blocked[:15],
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    out_json = out_dir / "fresh_open_check.json"
    out_json.write_text(json.dumps(report, indent=2) + "\n")
    print(f"[AUDIT] PASS_ALL={pass_all} | SAT inter={len(sat_inter)} intra={len(sat_intra)} | "
          f"Glazing blocked={len(glazing_blocked)}/{glazing_total} | Lights={len(lights)} (bad={len(bad_lights)}) | "
          f"Unpacked={len(unpacked)} | Strays={len(strays)}")
    if sat_inter:
        print("  SAT INTER SAMPLE:", sat_inter[:5])
    if sat_intra:
        print("  SAT INTRA SAMPLE:", sat_intra[:5])
    if glazing_blocked:
        print("  GLAZING BLOCKED SAMPLE:", glazing_blocked[:5])
    return report


def setup_world_and_horizon(scene):
    """Setup physical Nishita daylight sky + seamless 2,000 m grass horizon apron (audit-only, never saved!)."""
    world = bpy.data.worlds.new("AuditWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = True
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(215.0)  # warm SW afternoon sun illuminating South & West hero facades!
    sky.air_density = 1.15
    sky.aerosol_density = 1.0
    bg.inputs["Strength"].default_value = 0.085
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Seamless distant horizon turf plane flush at Z = -0.0285 m (0.5 mm below -0.028 lawn -> 0 edge shadow, below -0.024 subfloor!)
    bm = bmesh.new()
    s = 4000.0
    vs = [bm.verts.new(p) for p in [(-s, -s, -0.0285), (s, -s, -0.0285), (s, s, -0.0285), (-s, s, -0.0285)]]
    bm.faces.new(vs)
    mesh = bpy.data.meshes.new("_AuditHorizon")
    bm.to_mesh(mesh)
    bm.free()
    mat = bpy.data.materials.get("DMNT_Lawn_Turf")
    if mat:
        mesh.materials.append(mat)
    hobj = bpy.data.objects.new("_AuditHorizon", mesh)
    scene.collection.objects.link(hobj)


def look_at_camera(scene, cam_obj, eye, target, lens=28.0, ortho_scale=None):
    cam_obj.location = eye
    direction = (target - eye).normalized()
    cam_obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = 'ORTHO'
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = 'PERSP'
        cam_obj.data.lens = lens
    scene.camera = cam_obj


def render_views(out_dir: pathlib.Path, mode: str, only_filter: set, samples: int, res_xy):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x, scene.render.resolution_y = res_xy
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = -0.65

    setup_world_and_horizon(scene)

    cam_data = bpy.data.cameras.new("_AuditCam")
    cam_data.clip_start = 0.05
    cam_data.clip_end = 5000.0
    cam_obj = bpy.data.objects.new("_AuditCam", cam_data)
    scene.collection.objects.link(cam_obj)

    renders_dir = out_dir / "renders"
    renders_dir.mkdir(parents=True, exist_ok=True)

    # 10 Exterior Camera Views (in building UVZ space — generous uncropped margins on all 4 elevations & aerial!)
    ext_shots = [
        ("ext_01_south_hero_photo_match", uvz(0.6, -46.0, 2.6),   uvz(0.6, -10.5, 2.4),  26.0),
        ("ext_02_sw_oblique_west_wing",   uvz(-29.5, -29.0, 3.3), uvz(-5.5, -6.5, 2.3),  29.0),
        ("ext_03_se_oblique_east_wing",   uvz(31.5, -28.5, 3.5),  uvz(4.0, -5.0, 2.2),   29.0),
        ("ext_04_closeup_3bays_doors",    uvz(-3.4, -22.5, 1.8),  uvz(-3.4, -12.0, 2.1), 32.0),
        ("ext_05_closeup_east_plaque",    uvz(8.2, -25.0, 1.7),   uvz(8.8, -15.2, 1.7),  36.0),
        ("ext_06_closeup_west_hydrant",   uvz(-13.2, -23.5, 1.6), uvz(-12.2, -11.5, 1.6),34.0),
        ("ext_07_east_elevation_patio",   uvz(43.5, 0.5, 3.6),    uvz(13.5, 0.5, 2.1),   25.0),
        ("ext_08_north_rear_drive_thru",  uvz(-2.5, 41.5, 4.0),   uvz(-1.0, 9.5, 2.3),   26.0),
        ("ext_09_nw_oblique_rear",        uvz(-29.5, 26.5, 5.4),  uvz(-3.0, 3.0, 2.2),   29.0),
        ("ext_10_aerial_roof_hvac",       uvz(33.0, -35.0, 34.5), uvz(1.5, -2.5, 2.0),   30.0),
    ]

    # 14 Interior Camera Views (covering every single station zone cleanly with zero foreground obstruction!)
    int_shots = [
        ("int_01_apparatus_bay_hero",     uvz(3.2, -11.4, 2.15),  uvz(-4.8, -5.2, 1.45),  20.0),
        ("int_02_engine11_pump_detail",   uvz(-5.2, -10.8, 1.55), uvz(-7.5, -6.5, 1.45),  22.0),
        ("int_03_truck11_aerial_medic",   uvz(-0.8, 6.2, 2.35),   uvz(-3.2, -4.5, 1.55),  21.0),
        ("int_04_turnout_gear_wall",      uvz(-6.5, 6.2, 1.60),   uvz(-10.4, 4.8, 1.25),  24.0),
        ("int_05_lobby_heritage",         uvz(5.8, -14.7, 1.50),  uvz(4.1, -12.5, 1.25),  21.0),
        ("int_06_watch_dispatch_cad",     uvz(9.7, -9.8, 1.55),   uvz(9.7, -14.4, 1.30),  21.0),
        ("int_07_chief_office",           uvz(12.6, -7.8, 1.55),  uvz(13.8, -12.2, 1.05), 23.0),
        ("int_08_dayroom_recliners_tv",   uvz(13.5, -4.6, 1.55),  uvz(7.2, -2.5, 1.25),   22.0),
        ("int_09_kitchen_dining_hall",    uvz(7.2, 0.9, 1.65),    uvz(12.2, 4.2, 1.20),   21.0),
        ("int_10_training_cpr_class",     uvz(13.8, 5.8, 1.60),   uvz(10.0, 8.4, 1.25),   21.0),
        ("int_11_bunkroom_quarters",      uvz(5.6, 9.7, 1.72),    uvz(8.3, 14.3, 0.95),   21.0),
        ("int_12_restroom_and_fitness",   uvz(10.42, 9.85, 1.56), uvz(12.25, 11.05, 1.00), 17.5),
        ("int_13_fitness_pt_room",        uvz(10.6, 13.4, 1.55),  uvz(13.3, 15.6, 1.15),  22.0),
        ("int_14_west_decon_workshop",    uvz(-11.2, -10.4, 1.60),uvz(-14.8, -7.2, 1.15), 22.0),
    ]

    if mode in ("ext", "all"):
        for name, eye, tgt, lens in ext_shots:
            if only_filter and name not in only_filter and name[:6] not in only_filter:
                continue
            look_at_camera(scene, cam_obj, eye, tgt, lens=lens)
            scene.render.filepath = str(renders_dir / f"{name}.png")
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"  rendered {name}.png ({time.time()-t0:.1f}s)")

    if mode in ("int", "all"):
        scene.view_settings.exposure = -0.15
        for name, eye, tgt, lens in int_shots:
            if only_filter and name not in only_filter and name[:6] not in only_filter:
                continue
            look_at_camera(scene, cam_obj, eye, tgt, lens=lens)
            scene.render.filepath = str(renders_dir / f"{name}.png")
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"  rendered {name}.png ({time.time()-t0:.1f}s)")

    if mode in ("cutaways", "all"):
        # Orthographic floorplan cutaways: temporarily slice away roofs & ceilings above Z = 2.65 m!
        scene.view_settings.exposure = -0.30
        for oname in ("DMNT_Ext_RoofFasciaAndDecks",):
            o = bpy.data.objects.get(oname)
            if o:
                o.hide_render = True
        # Also hide high ceiling faces in struct & east shell via bisect/hide on copies (cleanest: Boolean/clip Z!)
        for o in bpy.data.objects:
            if o.type == 'MESH' and o.name in ("DMNT_Int_ApparatusHallStruct", "DMNT_Int_EastFloorsWallsCeil"):
                for poly in o.data.polygons:
                    if (o.matrix_world @ poly.center).z > 2.65:
                        poly.hide = True
                # Rebuild without hidden ceiling polygons for crisp cutaway visibility
                bm = bmesh.new()
                bm.from_mesh(o.data)
                del_faces = [f for f in bm.faces if (o.matrix_world @ f.calc_center_median()).z > 2.65]
                bmesh.ops.delete(bm, geom=del_faces, context='FACES')
                bm.to_mesh(o.data)
                bm.free()

        cut_shots = [
            ("cutaway_f1_full_station",      uvz(0.2, 0.5, 36.0),  uvz(0.2, 0.5, 0.0),  44.5),
            ("cutaway_apparatus_bay_detail", uvz(-3.2, -3.5, 22.0),uvz(-3.2, -3.5, 0.0), 19.5),
        ]
        scene.render.resolution_x, scene.render.resolution_y = 1280, 1152
        for name, eye, tgt, oscale in cut_shots:
            if only_filter and name not in only_filter:
                continue
            look_at_camera(scene, cam_obj, eye, tgt, ortho_scale=oscale)
            scene.render.filepath = str(renders_dir / f"{name}.png")
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            print(f"  rendered {name}.png ({time.time()-t0:.1f}s)")


def main():
    args = parse_args()
    out_dir = AUDIT_BASE / args.rev
    only_filter = {s.strip() for s in args.only.split(",") if s.strip()}
    w, h = [int(v) for v in args.res.lower().split("x")]

    if args.mode in ("audit", "all"):
        run_fresh_open_audit(out_dir)
    if args.mode in ("ext", "int", "cutaways", "all"):
        render_views(out_dir, args.mode, only_filter, args.samples, (w, h))


if __name__ == "__main__":
    main()
