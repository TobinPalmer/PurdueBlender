"""Fresh-open audit & Cycles review renderer for Rank 195: Delta Zeta (massing_house_301841601_7ae6159)."""
import argparse
import hashlib
import json
import math
import pathlib
import sys
import time
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
ASSET_ID = "massing_house_301841601_7ae6159"
BLEND_PATH = REPO_ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"
AUDIT_BASE = REPO_ROOT / "audit" / ASSET_ID / "second_pass"

EXPECTED_SCENE = f"Building_{ASSET_ID}"
EXPECTED_COLL  = f"Asset_{ASSET_ID}"
EXPECTED_ROOT  = f"AssetRoot_{ASSET_ID}"

ORIGIN_WX = -829.6838
ORIGIN_WY = 735.8758
THETA = -0.245719
CT, ST = math.cos(THETA), math.sin(THETA)


def uvz(u, v, z):
    return Vector((ORIGIN_WX + u * CT - v * ST, ORIGIN_WY + u * ST + v * CT, z))


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--mode", default="all", choices=("audit", "ext", "int", "cutaways", "all"))
    ap.add_argument("--samples", type=int, default=36)
    ap.add_argument("--res", default="1024x640")
    ap.add_argument("--only", default="")
    return ap.parse_args(argv)


SQ2 = math.sqrt(0.5)
SAT_AXES = [
    Vector((1.0, 0.0, 0.0)),
    Vector((0.0, 1.0, 0.0)),
    Vector((0.0, 0.0, 1.0)),
    Vector((SQ2, SQ2, 0.0)),
    Vector((SQ2, -SQ2, 0.0)),
]


def _extract_components_boxes(obj):
    """Extract per-solid-component 5-axis SAT intervals (U, V, Z + 45-deg SE entrance axes; skips 1-2 face decals)."""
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
        stack = [f]; visited.add(f.index)
        pts = []; n_faces = 0
        while stack:
            cf = stack.pop(); n_faces += 1
            for v in cf.verts:
                w = mw @ v.co
                rx, ry = w.x - ORIGIN_WX, w.y - ORIGIN_WY
                pts.append(Vector((rx * CT + ry * ST, -rx * ST + ry * CT, w.z)))
                for lf in v.link_faces:
                    if lf.index not in visited:
                        visited.add(lf.index); stack.append(lf)
        if not pts or n_faces <= 2:
            continue
        u0 = min(p.x for p in pts); u1 = max(p.x for p in pts)
        v0 = min(p.y for p in pts); v1 = max(p.y for p in pts)
        z0 = min(p.z for p in pts); z1 = max(p.z for p in pts)
        if min(u1 - u0, v1 - v0, z1 - z0) < 0.002:
            continue
        p0 = min((p.x + p.y) * SQ2 for p in pts); p1 = max((p.x + p.y) * SQ2 for p in pts)
        m0 = min((p.x - p.y) * SQ2 for p in pts); m1 = max((p.x - p.y) * SQ2 for p in pts)
        ivs = ((u0, u1), (v0, v1), (z0, z1), (p0, p1), (m0, m1))
        boxes.append((Vector((u0, v0, z0)), Vector((u1, v1, z1)), ivs))
    bm.free()
    return boxes


def _aabb_overlap_depth(a, b):
    ia, ib = a[2], b[2]
    d0 = min(ia[0][1], ib[0][1]) - max(ia[0][0], ib[0][0])
    if d0 <= 0.0: return 0.0
    d1 = min(ia[1][1], ib[1][1]) - max(ia[1][0], ib[1][0])
    if d1 <= 0.0: return 0.0
    d2 = min(ia[2][1], ib[2][1]) - max(ia[2][0], ib[2][0])
    if d2 <= 0.0: return 0.0
    d3 = min(ia[3][1], ib[3][1]) - max(ia[3][0], ib[3][0])
    if d3 <= 0.0: return 0.0
    d4 = min(ia[4][1], ib[4][1]) - max(ia[4][0], ib[4][0])
    if d4 <= 0.0: return 0.0
    return min(d0, d1, d2, d3, d4)


def run_fresh_open_audit(out_dir: pathlib.Path):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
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

    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    for o in meshes:
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c)
            mn.x = min(mn.x, p.x); mn.y = min(mn.y, p.y); mn.z = min(mn.z, p.z)
            mx.x = max(mx.x, p.x); mx.y = max(mx.y, p.y); mx.z = max(mx.z, p.z)

    strays = []
    for o in bpy.data.objects:
        if coll is None or o.name not in coll.objects:
            strays.append(f"unlinked:{o.name}")
        if o.name != EXPECTED_ROOT and (o.parent is None or o.parent.name != EXPECTED_ROOT):
            strays.append(f"unparented:{o.name}")

    bad_lights = [lo.name for lo in lights if lo.visible_camera or lo.visible_glossy or lo.visible_transmission or lo.visible_shadow]
    unpacked = [img.name for img in bpy.data.images if img.packed_file is None]

    THRESH = 0.003
    comp_map = {o.name: _extract_components_boxes(o) for o in meshes if "ArchGlazing" not in o.name and "Landscaping" not in o.name}
    sat_intra, sat_inter = [], []
    names = sorted(comp_map.keys())
    for n in names:
        boxes = comp_map[n]
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                d = _aabb_overlap_depth(boxes[i], boxes[j])
                if d > THRESH:
                    sat_intra.append({"obj": n, "i": i, "j": j, "depth_m": round(d, 4),
                                      "a_min": [round(x, 3) for x in boxes[i][0]], "a_max": [round(x, 3) for x in boxes[i][1]],
                                      "b_min": [round(x, 3) for x in boxes[j][0]], "b_max": [round(x, 3) for x in boxes[j][1]]})
    for ia in range(len(names)):
        for ib in range(ia + 1, len(names)):
            na, nb = names[ia], names[ib]
            for a in comp_map[na]:
                for b in comp_map[nb]:
                    d = _aabb_overlap_depth(a, b)
                    if d > THRESH:
                        sat_inter.append({"a": na, "b": nb, "depth_m": round(d, 4),
                                          "a_min": [round(x, 3) for x in a[0]], "a_max": [round(x, 3) for x in a[1]],
                                          "b_min": [round(x, 3) for x in b[0]], "b_max": [round(x, 3) for x in b[1]]})

    # Blocked exterior glazing raycast check (both sides 0.16 m)
    glazing_obj = bpy.data.objects.get("DZ_Ext_ArchGlazing")
    opaque_bvhs = []
    for o in meshes:
        if o.name in ("DZ_Ext_ArchGlazing", "DZ_Site_Landscaping"):
            continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
        opaque_bvhs.append((o.name, BVHTree.FromBMesh(bm))); bm.free()
    glazing_total = 0; glazing_blocked = []
    if glazing_obj is not None:
        mw = glazing_obj.matrix_world
        for poly in glazing_obj.data.polygons:
            glazing_total += 1
            c = mw @ poly.center; n = (mw.to_3x3() @ poly.normal).normalized()
            for side, sgn in (("out", 1.0), ("in", -1.0)):
                orig = c + n * (sgn * 0.008)
                for oname, bvh in opaque_bvhs:
                    hit, _, _, dist = bvh.ray_cast(orig, n * sgn, 0.16)
                    if hit is not None:
                        glazing_blocked.append({"poly": poly.index, "side": side, "hit_obj": oname, "dist_m": round(dist, 4)})
                        break

    pass_all = (scenes == [EXPECTED_SCENE] and EXPECTED_COLL in colls and root is not None
                and not strays and not cameras and not fonts and not ext_libs
                and not bad_lights and not unpacked and not sat_inter and not sat_intra and not glazing_blocked)

    report = {
        "asset_id": ASSET_ID, "blend_path": str(BLEND_PATH), "blend_bytes": BLEND_PATH.stat().st_size,
        "blend_sha256": sha, "blend_mtime": BLEND_PATH.stat().st_mtime, "PASS_ALL": pass_all,
        "scenes": scenes, "expected_scene": EXPECTED_SCENE, "collections": colls, "root_found": root is not None,
        "mesh_count": len(meshes), "vert_count": sum(len(o.data.vertices) for o in meshes),
        "poly_count": sum(len(o.data.polygons) for o in meshes), "light_count": len(lights),
        "bad_lights": bad_lights, "image_count": len(bpy.data.images), "unpacked_images": unpacked,
        "cameras": cameras, "fonts": fonts, "external_libs": ext_libs, "strays": strays,
        "bounds_world_m": {"x": [round(mn.x, 4), round(mx.x, 4)], "y": [round(mn.y, 4), round(mx.y, 4)], "z": [round(mn.z, 4), round(mx.z, 4)]},
        "sat_inter_count": len(sat_inter), "sat_intra_count": len(sat_intra),
        "sat_inter_sample": sat_inter[:15], "sat_intra_sample": sat_intra[:15],
        "glazing_total_panes": glazing_total, "glazing_blocked_count": len(glazing_blocked),
        "glazing_blocked_sample": glazing_blocked[:15],
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "fresh_open_check.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"[AUDIT] PASS_ALL={pass_all} | SAT inter={len(sat_inter)} intra={len(sat_intra)} | "
          f"Glazing blocked={len(glazing_blocked)}/{glazing_total} | Lights={len(lights)} (bad={len(bad_lights)}) | "
          f"Unpacked={len(unpacked)} | Strays={len(strays)}")
    if sat_inter: print("  SAT INTER SAMPLE:", sat_inter[:6])
    if sat_intra: print("  SAT INTRA SAMPLE:", sat_intra[:6])
    if glazing_blocked: print("  GLAZING BLOCKED SAMPLE:", glazing_blocked[:6])
    return report


def setup_world_and_horizon(scene):
    world = bpy.data.worlds.new("AuditWorld"); scene.world = world; world.use_nodes = True
    nt = world.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky"); sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = True; sky.sun_elevation = math.radians(36.0); sky.sun_rotation = math.radians(150.0)
    sky.air_density = 1.15; sky.aerosol_density = 1.0
    bg.inputs["Strength"].default_value = 0.085
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"]); nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Seamless flush grass horizon plane at Z = -0.0285 m
    bm = bmesh.new(); s = 4000.0
    vs = [bm.verts.new(Vector((ORIGIN_WX + dx, ORIGIN_WY + dy, -0.0285))) for dx, dy in [(-s, -s), (s, -s), (s, s), (-s, s)]]
    bm.faces.new(vs); mesh = bpy.data.meshes.new("_AuditHorizon"); bm.to_mesh(mesh); bm.free()
    mat = bpy.data.materials.get("DZ_Lawn_Turf")
    if mat: mesh.materials.append(mat)
    hobj = bpy.data.objects.new("_AuditHorizon", mesh); scene.collection.objects.link(hobj)


def look_at_camera(scene, cam_obj, eye, target, lens=28.0, ortho_scale=None):
    cam_obj.location = eye
    cam_obj.rotation_euler = (target - eye).normalized().to_track_quat('-Z', 'Y').to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = 'ORTHO'; cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = 'PERSP'; cam_obj.data.lens = lens
    scene.camera = cam_obj


def render_views(out_dir: pathlib.Path, mode: str, only_filter: set, samples: int, res_xy):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'
    scene.cycles.samples = samples; scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6; scene.cycles.diffuse_bounces = 3; scene.cycles.glossy_bounces = 3
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x, scene.render.resolution_y = res_xy
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'; scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = -0.65
    setup_world_and_horizon(scene)

    cam_data = bpy.data.cameras.new("_AuditCam"); cam_data.clip_start = 0.05; cam_data.clip_end = 5000.0
    cam_obj = bpy.data.objects.new("_AuditCam", cam_data); scene.collection.objects.link(cam_obj)
    renders_dir = out_dir / "renders"; renders_dir.mkdir(parents=True, exist_ok=True)

    # 10 Exterior Review Shots (matching all 4 elevations, SE Hero Photo Match, arch/sign closeup & aerial!)
    ext_shots = [
        ("ext_01_se_hero_photo_match",    uvz( 36.0, -34.0,  3.2), uvz(  6.0,  -4.0, 5.2), 26.0),
        ("ext_02_se_arch_sign_closeup",   uvz( 24.5, -22.5,  2.2), uvz( 10.5,  -8.0, 4.6), 30.0),
        ("ext_03_east_hilltop_elevation", uvz( 54.0,  11.0,  4.2), uvz( 14.0,  11.0, 4.8), 26.0),
        ("ext_04_ne_oblique_hilltop",     uvz( 44.0,  44.0,  5.5), uvz(  6.0,  10.0, 4.6), 28.0),
        ("ext_05_south_wing_3gables",     uvz(-15.5, -52.0,  4.5), uvz(-15.5, -10.0, 4.8), 26.0),
        ("ext_06_sw_oblique_parking",     uvz(-62.0, -38.0,  5.5), uvz(-18.0,  -4.0, 4.6), 28.0),
        ("ext_07_west_gable_lot",         uvz(-68.0,  -4.5,  4.2), uvz(-34.0,  -4.5, 4.6), 28.0),
        ("ext_08_nw_courtyard_rear",      uvz(-44.0,  44.0,  7.5), uvz( -8.0,   4.0, 4.5), 26.0),
        ("ext_09_north_elevation",        uvz( -8.0,  58.0,  6.0), uvz( -8.0,  10.0, 4.8), 25.0),
        ("ext_10_aerial_roof_overview",   uvz( 36.0, -48.0, 48.0), uvz( -6.0,   2.0, 4.0), 30.0),
    ]

    # 12 Interior Review Shots (every single L1 + L2 + L3 signature room!)
    int_shots = [
        ("int_01_rotunda_grand_stair",    uvz( 11.6,  -3.4,  2.35), uvz(  7.5,  -2.2, 1.55), 16.0),
        ("int_02_rotunda_balcony_view",   uvz( 13.0,   2.2,  5.20), uvz(  8.0,  -4.4, 1.85), 18.0),
        ("int_03_parlor_fireplace_crest", uvz( -4.2,  -4.5,  1.65), uvz(  3.8,  -0.6, 1.55), 21.0),
        ("int_04_parlor_piano_lounge",    uvz(  2.8,  -7.5,  1.60), uvz( -3.6,  -9.6, 1.15), 22.0),
        ("int_05_grand_dining_hall",      uvz( -7.8,   2.4,  1.80), uvz(-16.5,  -6.2, 1.25), 20.0),
        ("int_06_commercial_kitchen",     uvz(-32.2,   1.2,  1.75), uvz(-24.8,  -4.6, 1.30), 21.0),
        ("int_07_academic_study_library", uvz(  0.6,   4.6,  1.65), uvz(  7.5,  10.5, 1.30), 19.0),
        ("int_08_chapter_ritual_room",    uvz( 13.8,  15.2,  1.70), uvz(  7.6,  22.6, 1.55), 21.0),
        ("int_09_l2_sorority_suite_se",   uvz(  9.6,   4.3,  4.95), uvz( 13.6,   7.6, 4.35), 20.0),
        ("int_10_l2_corridor_gallery",    uvz(  7.6,   4.5,  4.95), uvz(  7.6,  19.0, 4.75), 22.0),
        ("int_11_l2_communal_bathroom",   uvz(  9.1,  11.4,  4.90), uvz( 12.6,  13.4, 4.35), 17.5),
        ("int_12_l3_attic_gable_loft",    uvz(  6.4,   9.7,  7.95), uvz(  7.9,  14.5, 7.35), 20.0),
    ]

    if mode in ("ext", "all"):
        for name, eye, tgt, lens in ext_shots:
            if only_filter and name not in only_filter and name[:6] not in only_filter: continue
            look_at_camera(scene, cam_obj, eye, tgt, lens=lens)
            scene.render.filepath = str(renders_dir / f"{name}.png")
            t0 = time.time(); bpy.ops.render.render(write_still=True)
            print(f"  rendered {name}.png ({time.time()-t0:.1f}s)")

    if mode in ("int", "all"):
        scene.view_settings.exposure = -0.15
        for name, eye, tgt, lens in int_shots:
            if only_filter and name not in only_filter and name[:6] not in only_filter: continue
            look_at_camera(scene, cam_obj, eye, tgt, lens=lens)
            scene.render.filepath = str(renders_dir / f"{name}.png")
            t0 = time.time(); bpy.ops.render.render(write_still=True)
            print(f"  rendered {name}.png ({time.time()-t0:.1f}s)")

    if mode in ("cutaways", "all"):
        scene.view_settings.exposure = -0.30
        scene.render.resolution_x, scene.render.resolution_y = 1280, 960

        def render_plan(name, z_cut, hide_objs):
            if only_filter and name not in only_filter: return
            bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
            sc = bpy.context.scene
            sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
            sc.cycles.samples = samples; sc.cycles.use_denoising = True
            sc.cycles.max_bounces = 6; sc.render.resolution_x = 1280; sc.render.resolution_y = 960
            sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
            sc.view_settings.exposure = -0.30
            setup_world_and_horizon(sc)
            cd = bpy.data.cameras.new("_CutCam"); cd.clip_start = 0.05; cd.clip_end = 5000.0
            co = bpy.data.objects.new("_CutCam", cd); sc.collection.objects.link(co)
            for hn in hide_objs:
                o = bpy.data.objects.get(hn)
                if o: o.hide_render = True
            for o in bpy.data.objects:
                if o.type == 'MESH' and not o.hide_render:
                    bm = bmesh.new(); bm.from_mesh(o.data)
                    dels = [f for f in bm.faces if (o.matrix_world @ f.calc_center_median()).z > z_cut]
                    if dels:
                        bmesh.ops.delete(bm, geom=dels, context='FACES')
                        bm.to_mesh(o.data)
                    bm.free()
            look_at_camera(sc, co, uvz(-10.5, 1.5, 68.0), uvz(-10.5, 1.5, 0.0), ortho_scale=84.0)
            sc.render.filepath = str(renders_dir / f"{name}.png")
            t0 = time.time(); bpy.ops.render.render(write_still=True)
            print(f"  rendered {name}.png ({time.time()-t0:.1f}s)")

        render_plan("plan_01_level1_common", 2.95, ["DZ_Ext_RoofsAndGables", "DZ_Int_L2_FloorsWallsCeil", "DZ_Int_L2_SororitySuites", "DZ_Int_L2_CommunalBath", "DZ_Int_L3_AtticLofts"])
        render_plan("plan_02_level2_suites", 6.15, ["DZ_Ext_RoofsAndGables", "DZ_Int_L3_AtticLofts"])
        # Plan 03: Top-down full roof plan (no cut)
        render_plan("plan_03_roof_aerial_top", 25.0, [])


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
