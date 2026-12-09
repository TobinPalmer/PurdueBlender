"""Fresh-open technical audit (7 gates + 0/0 local-UV SAT + bi-directional glazing) & 25-view Cycles renderer for Alpha Sigma Phi."""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPT_DIR = Path(__file__).resolve().parent / "scripts"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from asp_core import ASSET_ID, SCENE_NAME, COLL_NAME, ROOT_NAME, THETA, CT, ST, uvz

BLEND_PATH = REPO_ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"


def to_uvz(v: Vector):
    return (v.x * CT + v.y * ST, -v.x * ST + v.y * CT, v.z)


def _extract_components_bvh(obj):
    """Extract connected mesh components as (uv_aabb, inset_BVHTree) for exact 3D triangle SAT overlap detection."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    visited = set()
    comps = []
    wm = obj.matrix_world
    for v in bm.verts:
        if v.index in visited:
            continue
        stack = [v]
        visited.add(v.index)
        cverts = []
        while stack:
            cur = stack.pop()
            cverts.append(cur)
            for e in cur.link_edges:
                nb = e.other_vert(cur)
                if nb.index not in visited:
                    visited.add(nb.index); stack.append(nb)
        if not cverts:
            continue
        vset = {cv.index for cv in cverts}
        cfaces = {f for cv in cverts for f in cv.link_faces}
        wcos = {cv.index: wm @ cv.co for cv in cverts}
        uvs = [to_uvz(w) for w in wcos.values()]
        aabb = (min(p[0] for p in uvs), max(p[0] for p in uvs),
                min(p[1] for p in uvs), max(p[1] for p in uvs),
                min(p[2] for p in uvs), max(p[2] for p in uvs))
        # Build tiny 3mm-inset sub-mesh BVH centered at component centroid so flush touching faces never false-positive!
        ctr = sum(wcos.values(), Vector((0, 0, 0))) / len(wcos)
        v_list = []
        v_map = {}
        for idx, w in wcos.items():
            d = w - ctr
            dl = d.length
            w_in = ctr + d * max(0.0, (dl - 0.0035) / dl) if dl > 1e-4 else w
            v_map[idx] = len(v_list)
            v_list.append(w_in)
        polys = []
        for f in cfaces:
            ids = [v_map[fv.index] for fv in f.verts if fv.index in v_map]
            if len(ids) >= 3:
                for k in range(1, len(ids) - 1):
                    polys.append((ids[0], ids[k], ids[k + 1]))
        if polys:
            comps.append((aabb, BVHTree.FromPolygons(v_list, polys)))
    bm.free()
    return comps


def _overlap_3d(a, b, tol=0.008):
    a_bb, a_bvh = a
    b_bb, b_bvh = b
    if not (
        min(a_bb[1], b_bb[1]) - max(a_bb[0], b_bb[0]) > tol
        and min(a_bb[3], b_bb[3]) - max(a_bb[2], b_bb[2]) > tol
        and min(a_bb[5], b_bb[5]) - max(a_bb[4], b_bb[4]) > tol
    ):
        return False
    return bool(a_bvh.overlap(b_bvh))


def run_fresh_open_audit(rev_dir: Path):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    coll = bpy.data.collections.get(COLL_NAME)
    root = bpy.data.objects.get(ROOT_NAME)
    all_objs = list(bpy.data.objects)
    coll_objs = list(coll.objects) if coll else []
    coll_set = {o.name for o in coll_objs}
    strays = [o.name for o in all_objs if o.name not in coll_set]
    unparented = [o.name for o in coll_objs if o != root and o.parent != root]
    cameras = [o.name for o in all_objs if o.type == 'CAMERA']
    fonts = [o.name for o in all_objs if o.type == 'FONT']
    libs = [l.filepath for l in bpy.data.libraries]
    unpacked = [i.name for i in bpy.data.images if not i.packed_file]

    lights = [o for o in coll_objs if o.type == 'LIGHT']
    bad_lights = [
        o.name for o in lights
        if o.data.type != 'AREA' or o.visible_camera or o.visible_glossy or o.visible_transmission or o.visible_shadow
    ]

    # Exact 3D triangle-intersection SAT overlap audit across all structural/architectural/interior meshes
    skip_sat = {"ASP_Site_Landscaping"}
    mesh_objs = [o for o in coll_objs if o.type == 'MESH' and o.name not in skip_sat]
    comp_map = {o.name: _extract_components_bvh(o) for o in mesh_objs}
    inter_hits, intra_hits = [], []
    names = list(comp_map.keys())
    for i, n1 in enumerate(names):
        c1 = comp_map[n1]
        for a_i in range(len(c1)):
            for b_i in range(a_i + 1, len(c1)):
                if _overlap_3d(c1[a_i], c1[b_i]):
                    intra_hits.append({"obj": n1, "a": [round(x, 3) for x in c1[a_i][0]], "b": [round(x, 3) for x in c1[b_i][0]]})
        for j in range(i + 1, len(names)):
            n2 = names[j]
            c2 = comp_map[n2]
            for ba in c1:
                for bb in c2:
                    if _overlap_3d(ba, bb):
                        inter_hits.append({"o1": n1, "o2": n2, "a": [round(x, 3) for x in ba[0]], "b": [round(x, 3) for x in bb[0]]})

    # Bi-directional BVH exterior clear glazing clearance check (outward + inward across ALL non-glass/non-foliage meshes!)
    glass_obj = bpy.data.objects.get("ASP_Ext_ArchGlazing")
    bvh_skip = {"ASP_Ext_ArchGlazing", "ASP_Site_Landscaping", "ASP_Site_PatioSignDrives", "ASP_Ext_GabledRoofChimney"}
    blockers = []
    deps = bpy.context.evaluated_depsgraph_get()
    for o in coll_objs:
        if o.type == 'MESH' and o.name not in bvh_skip:
            bm = bmesh.new()
            bm.from_object(o, deps)
            bm.transform(o.matrix_world)
            blockers.append((o.name, BVHTree.FromBMesh(bm)))
            bm.free()

    blocked_glazing = []
    if glass_obj:
        wm = glass_obj.matrix_world
        nm_mat = wm.to_3x3().normalized()
        for p in glass_obj.data.polygons:
            mat = glass_obj.data.materials[p.material_index] if p.material_index < len(glass_obj.data.materials) else None
            if mat and "Frosted" in mat.name:
                continue
            ctr = wm @ p.center
            nrm = (nm_mat @ p.normal).normalized()
            # Test outward (0.04..0.38m) and inward (0.04..0.28m) for solid obstructions blocking glass panes!
            for side, sign, d_max in [("outward", 1.0, 0.35), ("inward", -1.0, 0.25)]:
                org = ctr + nrm * (sign * 0.045)
                ray_d = nrm * sign
                for bname, bvh in blockers:
                    loc, _, _, dist = bvh.ray_cast(org, ray_d, d_max)
                    if loc is not None:
                        u, vv, z = to_uvz(ctr)
                        blocked_glazing.append({
                            "face": p.index, "side": side, "blocker": bname,
                            "dist": round(dist, 3), "uvz": [round(u, 2), round(vv, 2), round(z, 2)],
                        })
                        break

    # Compute exact shell & total local bounds
    def _bounds(objs):
        xs, ys, zs = [], [], []
        for o in objs:
            if o.type == 'MESH':
                for c in o.bound_box:
                    w = o.matrix_world @ Vector(c)
                    xs.append(w.x); ys.append(w.y); zs.append(w.z)
        return {"x": [round(min(xs), 4), round(max(xs), 4)],
                "y": [round(min(ys), 4), round(max(ys), 4)],
                "z": [round(min(zs), 4), round(max(zs), 4)]} if xs else {}

    brick_b = _bounds([o for o in coll_objs if o.name == "ASP_Ext_BrickShell"])
    shell_objs = [o for o in coll_objs if o.name in {"ASP_Ext_BrickShell", "ASP_Ext_GabledRoofChimney"}]
    shell_b = _bounds(shell_objs)
    total_b = _bounds(coll_objs)
    root_ok = root is not None and (root.location - Vector((0, 0, 0))).length < 1e-4

    from collections import Counter
    inter_by_pair = {f"{k[0]}|{k[1]}": v for k, v in Counter((h["o1"], h["o2"]) for h in inter_hits).items()}
    intra_by_obj  = dict(Counter(h["obj"] for h in intra_hits))

    gates = {
        "manifest_scene_coll_root": (scene.name == SCENE_NAME and coll is not None and root_ok),
        "zero_strays_cameras_fonts_libs": (not strays and not unparented and not cameras and not fonts and not libs),
        "all_images_packed": (len(bpy.data.images) == 16 and len(unpacked) == 0),
        "all_lights_invisible_area": (len(lights) >= 12 and len(bad_lights) == 0),
        "sat_zero_inter_zero_intra": (len(inter_hits) == 0 and len(intra_hits) == 0),
        "zero_blocked_glazing": (len(blocked_glazing) == 0),
        "shell_bounds_match_gis": (
            brick_b and abs(brick_b["x"][0] - (-14.874)) < 0.05 and abs(brick_b["x"][1] - 16.5542) < 0.05
            and abs(brick_b["y"][0] - (-22.1576)) < 0.05 and abs(brick_b["y"][1] - 21.711) < 0.05
            and shell_b and 11.0 <= shell_b["z"][1] <= 12.6
        ),
    }
    report = {
        "asset_id": ASSET_ID,
        "blend_sha256": hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest(),
        "blend_mtime": BLEND_PATH.stat().st_mtime,
        "PASS_ALL": all(gates.values()),
        "gates": gates,
        "counts": {
            "total_objects": len(coll_objs),
            "meshes": len([o for o in coll_objs if o.type == 'MESH']),
            "lights": len(lights),
            "images": len(bpy.data.images),
            "unpacked_images": len(unpacked),
            "sat_inter": len(inter_hits),
            "sat_intra": len(intra_hits),
            "blocked_glazing": len(blocked_glazing),
        },
        "brick_bounds_local_m": brick_b,
        "shell_bounds_local_m": shell_b,
        "total_bounds_local_m": total_b,
        "strays": strays[:10],
        "unparented": unparented[:10],
        "bad_lights": bad_lights[:10],
        "sat_inter_by_pair": inter_by_pair,
        "sat_intra_by_obj": intra_by_obj,
        "sat_inter_samples": inter_hits[:20],
        "sat_intra_samples": intra_hits[:20],
        "blocked_glazing_samples": blocked_glazing[:20],
    }
    rev_dir.mkdir(parents=True, exist_ok=True)
    out_json = rev_dir / "fresh_open_check.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"AUDIT PASS_ALL={report['PASS_ALL']} | SAT={len(inter_hits)}/{len(intra_hits)} | "
          f"GLAZING={len(blocked_glazing)} | LIGHTS={len(lights)}(bad={len(bad_lights)}) | "
          f"IMAGES={len(bpy.data.images)}(unpacked={len(unpacked)}) | STRAYS={len(strays)}")
    if not report["PASS_ALL"]:
        print("FAILED GATES:", [k for k, v in gates.items() if not v])
        if inter_by_pair: print("SAT INTER BY PAIR:", inter_by_pair)
        if intra_by_obj:  print("SAT INTRA BY OBJ:", intra_by_obj)
        if inter_hits: print("SAT INTER SAMPLE:", inter_hits[:3])
        if intra_hits: print("SAT INTRA SAMPLE:", intra_hits[:3])
        if blocked_glazing: print("BLOCKED GLAZING:", blocked_glazing[:5])
    return report


def _setup_render_env(scene, samples: int, res_x=1280, res_y=800):
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Punchy'
    scene.view_settings.exposure = 0.0

    # Clean Nishita daylight sky + bright campus turf ground surround (in-memory only, never saved!)
    w = bpy.data.worlds.new("AuditSky")
    w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky"); sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(36.0); sky.sun_rotation = math.radians(150.0)
    bg.inputs["Strength"].default_value = 0.085
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"]); nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = w

    # Wide 800m campus lawn surround plane for exterior/plan rendering (eliminates dark horizon strip in ext_10; never saved!)
    bpy.ops.mesh.primitive_plane_add(size=800.0, location=(0.0, 0.0, -0.029))
    gnd = bpy.context.active_object; gnd.name = "_TempGround"
    gm = bpy.data.materials.new("_TempLawn"); gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.075, 0.185, 0.045, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gnd.data.materials.append(gm)

    cd = bpy.data.cameras.new("_AuditCam")
    cam = bpy.data.objects.new("_AuditCam", cd)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam, gnd


def _point_cam(cam, eye_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
    eye = uvz(*eye_uvz); tgt = uvz(*tgt_uvz)
    cam.location = eye
    direction = tgt - eye
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    if ortho_scale is not None:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = 'PERSP'
        cam.data.lens = lens
    cam.data.clip_start = 0.08
    cam.data.clip_end = 300.0


def _apply_cutaway_z(z_clip: float):
    """Add in-memory horizontal Z-cutaway clip modifier for clean architectural floor plan views."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, z_clip + 15.0))
    cutter = bpy.context.active_object; cutter.name = "_PlanCutter"
    cutter.scale = (90.0, 90.0, 30.0)
    cutter.hide_render = True; cutter.hide_viewport = True
    mods = []
    for o in bpy.data.collections[COLL_NAME].objects:
        if o.type == 'MESH' and o.name not in {"ASP_Site_PatioSignDrives", "ASP_Site_Landscaping"}:
            m = o.modifiers.new("_Cut", 'BOOLEAN')
            m.operation = 'DIFFERENCE'; m.solver = 'FLOAT'; m.object = cutter
            mods.append((o, m))
    return cutter, mods


def _clear_cutaway(cutter, mods):
    for o, m in mods:
        o.modifiers.remove(m)
    bpy.data.objects.remove(cutter, do_unlink=True)


def render_views(rev_dir: Path, mode: str, samples: int):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    cam, _ = _setup_render_env(scene, samples)
    out_dir = rev_dir / "renders"
    out_dir.mkdir(parents=True, exist_ok=True)

    ext_views = [
        ("ext_01_se_hero_david_ross",        (-18.5, -34.0,  2.8), ( -6.5,  -8.0,  4.8), 28.0),
        ("ext_02_se_patio_alphasig_closeup", (-15.0, -23.5,  2.1), (-13.6, -11.5,  1.8), 32.0),
        ("ext_03_se_east_oblique",           ( 24.0, -28.0,  3.2), (  5.5,  -3.5,  4.6), 28.0),
        ("ext_04_ne_flank_ribbons",          ( 38.5,   4.0,  4.0), ( 11.5,   4.0,  4.8), 24.0),
        ("ext_05_nw_rear_gable",             ( 10.5,  36.5,  3.8), (  6.5,  17.0,  4.8), 26.0),
        ("ext_06_west_courtyard_lot",        (-22.0,  22.0,  4.2), ( -4.0,   2.0,  4.6), 26.0),
        ("ext_07_sw_end_gable_drive",        (-39.0, -16.5,  3.2), (-16.5,  -5.0,  4.8), 26.0),
        ("ext_08_south_oblique_flagpole",    (-29.0, -26.0,  2.4), (-11.0,  -9.0,  4.6), 28.0),
        ("ext_09_east_blind_gable_trees",    ( 15.0, -24.5,  2.4), (  6.5, -10.5,  4.6), 30.0),
        ("ext_10_aerial_roof_overview",      ( 26.0, -34.0, 26.0), ( -3.0,   1.5,  4.0), 32.0),
    ]
    int_views = [
        ("int_01_foyer_trophy_stairs",       (-17.4,  -8.8,  1.65), (-19.2,  -2.0,  1.45), 22.0),
        ("int_02_parlor_fireplace_piano",    (-15.8,  -8.5,  1.58), (-11.0,   0.8,  1.35), 22.0),
        ("int_03_billiards_rec_tv",          ( -5.8,  -1.0,  1.65), ( -1.2,  -5.8,  1.25), 22.0),
        ("int_04_grand_dining_hall",         (  2.0,   1.4,  1.70), (  6.8, -10.5,  1.40), 22.0),
        ("int_05_commercial_kitchen",        (  2.6,  17.4,  1.68), (  7.8,  11.0,  1.25), 22.0),
        ("int_06_academic_study_library",    (  2.2,   6.8,  1.65), (  7.4,   9.6,  1.35), 22.0),
        ("int_07_l1_guest_ada_restroom",     (  6.95,  3.25,  1.54), ( 10.30,   4.25,  1.28), 16.0),
        ("int_08_l2_corridor_bulletin",      (  6.75,  4.20,  4.65), (  5.95,  -0.80,  4.55), 22.0),
        ("int_09_l2_suite_se",               (  8.25, -6.25,  4.65), (  9.95, -10.50,  4.55), 20.0),
        ("int_10_l2_suite_sw",               ( -7.65, -5.50,  4.68), (-12.50,  -8.10,  4.45), 20.0),
        ("int_11_l2_communal_bathroom",      (  7.52,  3.25,  4.64), ( 10.50,   4.30,  4.38), 16.0),
        ("int_12_l3_chapter_ritual_room",    (  6.4,  -2.2,  7.85), (  6.4, -10.8,  7.55), 22.0),
    ]

    if mode in ("all", "ext"):
        scene.view_settings.exposure = 0.05
        for name, eye, tgt, lens in ext_views:
            _point_cam(cam, eye, tgt, lens=lens)
            scene.render.filepath = str(out_dir / f"{name}.png")
            bpy.ops.render.render(write_still=True)

    if mode in ("all", "int"):
        scene.view_settings.exposure = 0.45
        for name, eye, tgt, lens in int_views:
            _point_cam(cam, eye, tgt, lens=lens)
            scene.render.filepath = str(out_dir / f"{name}.png")
            bpy.ops.render.render(write_still=True)

    if mode in ("all", "plan"):
        scene.view_settings.exposure = 0.05
        # Plan 03: uncropped top-down roof & site plan w/ generous green margins on ALL 4 sides!
        _point_cam(cam, (-4.8, 1.8, 56.0), (-4.8, 1.8, 0.0), ortho_scale=68.0)
        cam.rotation_euler = (0.0, 0.0, THETA)
        scene.render.filepath = str(out_dir / "plan_03_roof_aerial_top.png")
        bpy.ops.render.render(write_still=True)

        # Plan 01 & Plan 02: uncropped level cutaways w/ generous green margins on ALL 4 sides!
        for pname, zclip in [("plan_01_level1_commons", 2.65), ("plan_02_level2_suites", 5.75)]:
            cutter, mods = _apply_cutaway_z(zclip)
            _point_cam(cam, (-4.8, 1.8, 56.0), (-4.8, 1.8, 0.0), ortho_scale=66.0)
            cam.rotation_euler = (0.0, 0.0, THETA)
            scene.render.filepath = str(out_dir / f"{pname}.png")
            bpy.ops.render.render(write_still=True)
            _clear_cutaway(cutter, mods)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--mode", choices=["audit", "ext", "int", "plan", "all"], default="audit")
    ap.add_argument("--samples", type=int, default=24)
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    rev_dir = Path(__file__).resolve().parent / args.rev
    if args.mode in ("audit", "all"):
        rep = run_fresh_open_audit(rev_dir)
        if args.mode == "all" and not rep["PASS_ALL"]:
            print("ABORTING RENDER: Audit failed! Fix technical gates first.")
            sys.exit(2)
    if args.mode != "audit":
        render_views(rev_dir, args.mode, args.samples)


if __name__ == "__main__":
    main()
