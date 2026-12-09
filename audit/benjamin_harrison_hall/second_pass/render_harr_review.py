"""Independent fresh-open technical audit (manifest, SAT overlap, glazing raycast) & 25-view Cycles reviewer for Benjamin Harrison Hall."""
import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

REPO_ROOT = Path(__file__).resolve().parents[3]
BLEND_PATH = REPO_ROOT / "modular" / "buildings" / "benjamin_harrison_hall.blend"

REV = "r01"
AUDIT_ONLY = False
ONLY_PREFIXES = None
WORKER_IDX = 0
WORKER_TOTAL = 1
if "--" in sys.argv:
    args = sys.argv[sys.argv.index("--") + 1:]
    for i, a in enumerate(args):
        if a == "--rev" and i + 1 < len(args):
            REV = args[i + 1]
        elif a == "--audit-only":
            AUDIT_ONLY = True
        elif a == "--only" and i + 1 < len(args):
            ONLY_PREFIXES = tuple(p.strip() for p in args[i + 1].split(",") if p.strip())
        elif a == "--worker" and i + 1 < len(args):
            WORKER_IDX = int(args[i + 1])
        elif a == "--total" and i + 1 < len(args):
            WORKER_TOTAL = int(args[i + 1])

OUT_DIR = Path(__file__).resolve().parent / REV
OUT_DIR.mkdir(parents=True, exist_ok=True)


def clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-12:
            return p2
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / den
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = list(subject)
    for i in range(len(clip)):
        a, b = clip[i - 1], clip[i]
        inp = out
        out = []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(intersect(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(intersect(s, e, a, b))
            s = e
    return out


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return abs(a) * 0.5


def ensure_ccw_2d(pts):
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if a >= 0 else list(reversed(pts))


def run_audit():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    scene = bpy.context.scene
    sha = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    mtime = os.path.getmtime(BLEND_PATH)
    col = bpy.data.collections.get("Asset_benjamin_harrison_hall")
    root = bpy.data.objects.get("AssetRoot_benjamin_harrison_hall")
    meshes = [o for o in scene.objects if o.type == "MESH"]
    lights = [o for o in scene.objects if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if o.visible_camera]
    unpacked = [im.name for im in bpy.data.images if im.packed_file is None]

    xs, ys, zs = [], [], []
    total_verts = total_faces = 0
    for o in meshes:
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            xs.append(w.x)
            ys.append(w.y)
            zs.append(w.z)

    # 1. Exact Coplanar SAT Overlap Check (< 6mm separation & > 0.0005 m^2 overlap, same normal direction)
    planes = {}
    for o in meshes:
        mw = o.matrix_world
        mats = o.data.materials
        wverts = [mw @ v.co for v in o.data.vertices]
        for poly in o.data.polygons:
            if poly.area < 0.0005:
                continue
            mat_name = mats[poly.material_index].name if poly.material_index < len(mats) and mats[poly.material_index] else ""
            if "Foliage" in mat_name:
                continue
            pts = [wverts[vi] for vi in poly.vertices]
            n = (mw.to_3x3() @ poly.normal).normalized()
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            d = n.dot(c)
            qn = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
            qd = int(math.floor(d / 0.006))
            planes.setdefault((qn, qd), []).append((o.name, poly.index, mat_name, n, d, pts, c))

    sat_hits = []
    seen = set()
    for (qn, qd), items in planes.items():
        cands = list(items) + list(planes.get((qn, qd + 1), []))
        if len(cands) < 2:
            continue
        n0 = items[0][3]
        ref = Vector((0, 0, 1)) if abs(n0.z) < 0.9 else Vector((1, 0, 0))
        b1 = n0.cross(ref).normalized()
        b2 = n0.cross(b1).normalized()
        proj = []
        for it in cands:
            p2 = ensure_ccw_2d([(p.dot(b1), p.dot(b2)) for p in it[5]])
            xs2, ys2 = [p[0] for p in p2], [p[1] for p in p2]
            proj.append((it, p2, min(xs2), max(xs2), min(ys2), max(ys2)))
        n_it = len(items)
        for i in range(n_it):
            it1, p1, x1a, x1b, y1a, y1b = proj[i]
            for j in range(i + 1, len(proj)):
                it2, p2, x2a, x2b, y2a, y2b = proj[j]
                if x1b <= x2a + 1e-4 or x2b <= x1a + 1e-4 or y1b <= y2a + 1e-4 or y2b <= y1a + 1e-4:
                    continue
                if it1[3].dot(it2[3]) < 0.995:
                    continue
                sep = abs(it1[3].dot(it2[6] - it1[6]))
                if sep > 0.006:
                    continue
                pid = tuple(sorted([(it1[0], it1[1]), (it2[0], it2[1])]))
                if pid in seen:
                    continue
                seen.add(pid)
                area = poly_area_2d(clip_poly_2d(p1, p2))
                if area > 0.0005:
                    c1 = it1[6]
                    sat_hits.append({
                        "obj1": it1[0], "mat1": it1[2], "obj2": it2[0], "mat2": it2[2],
                        "area_m2": round(area, 5), "dist_mm": round(sep * 1000.0, 2),
                        "xyz": [round(c1.x, 3), round(c1.y, 3), round(c1.z, 3)],
                    })

    # 2. Glazing Raycast Check (verify zero opaque geometry blocking clear exterior glass within ±0.14m!)
    op_v, op_p = [], []
    v_off = 0
    glass_faces = []
    for o in meshes:
        mw = o.matrix_world
        mats = o.data.materials
        wverts = [mw @ v.co for v in o.data.vertices]
        op_v.extend(wverts)
        for poly in o.data.polygons:
            mname = mats[poly.material_index].name if poly.material_index < len(mats) and mats[poly.material_index] else ""
            if "ClearGlass" in mname or "FrostedGlass" in mname:
                pts = [wverts[vi] for vi in poly.vertices]
                c = sum(pts, Vector((0, 0, 0))) / len(pts)
                n = (mw.to_3x3() @ poly.normal).normalized()
                glass_faces.append((o.name, poly.index, mname, c, n))
            else:
                vs = [v_off + vi for vi in poly.vertices]
                for k in range(1, len(vs) - 1):
                    op_p.append((vs[0], vs[k], vs[k + 1]))
        v_off += len(wverts)

    bvh = BVHTree.FromPolygons(op_v, op_p)
    blocked = []
    for onm, pidx, mnm, c, n in glass_faces:
        h_in, _, _, d_in = bvh.ray_cast(c - n * 0.015, -n, 0.14)
        h_out, _, _, d_out = bvh.ray_cast(c + n * 0.015, n, 0.14)
        if h_in is not None or h_out is not None:
            blocked.append({
                "obj": onm, "mat": mnm,
                "xyz": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                "d_in": round(d_in, 4) if h_in else None, "d_out": round(d_out, 4) if h_out else None,
            })

    report = {
        "blend_path": str(BLEND_PATH),
        "blend_sha256": sha,
        "blend_mtime": mtime,
        "scene_name": scene.name,
        "collection_present": col is not None,
        "root_empty_present": root is not None,
        "root_location": list(root.location) if root else None,
        "mesh_objects": len(meshes),
        "light_objects": len(lights),
        "bad_visible_lights": bad_lights,
        "leaked_cameras": len(bpy.data.cameras),
        "leaked_fonts": len(bpy.data.fonts),
        "packed_images": len(bpy.data.images),
        "unpacked_images": unpacked,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "local_bounds_m": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
        },
        "sat_overlap_count": len(sat_hits),
        "sat_overlaps_sample": sat_hits[:25],
        "glass_face_count": len(glass_faces),
        "blocked_glass_count": len(blocked),
        "blocked_glass_sample": blocked[:20],
        "PASS_ALL": (
            scene.name == "Building_benjamin_harrison_hall"
            and col is not None and root is not None
            and len(bad_lights) == 0 and len(unpacked) == 0
            and len(bpy.data.cameras) == 0 and len(bpy.data.fonts) == 0
            and len(sat_hits) == 0 and len(blocked) == 0
        ),
    }
    (OUT_DIR / "fresh_open_check.json").write_text(json.dumps(report, indent=2))
    print(f"AUDIT ({REV}): PASS_ALL={report['PASS_ALL']} | SHA={sha[:12]}.. | SAT={len(sat_hits)} | BlockedGlass={len(blocked)}/{len(glass_faces)} | BadLights={len(bad_lights)} | Unpacked={len(unpacked)} | Cams={len(bpy.data.cameras)}")
    for h in sat_hits[:12]:
        print("  SAT:", h)
    for b in blocked[:12]:
        print("  BLOCKED:", b)
    return report


def setup_render(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.045
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("HARR_Review_World")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.72, 0.84, 0.96, 1.0)
    ramp.color_ramp.elements[1].position = 0.45
    ramp.color_ramp.elements[1].color = (0.28, 0.54, 0.86, 1.0)
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.15
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Warm ESE sun illuminating East MacArthur entrance, breeze-block screen & South State St tower!
    sun_d = bpy.data.lights.new("TmpReviewSun", type="SUN")
    sun_d.energy = 2.9
    sun_d.color = (1.0, 0.96, 0.89)
    sun_d.angle = math.radians(2.0)
    sun_o = bpy.data.objects.new("TmpReviewSun", sun_d)
    sun_o.rotation_euler = Vector((-0.68, 0.42, -0.60)).normalized().to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(sun_o)

    # Temporary non-saved 4,000 m lawn horizon skirt
    bpy.ops.mesh.primitive_plane_add(size=4000.0, location=(0.0, 0.0, -0.065))
    gnd = bpy.context.active_object
    gnd.name = "TmpReviewGroundHorizon"
    gmat = bpy.data.materials.new("TmpReviewGroundMat")
    bsdf = gmat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.16, 0.26, 0.10, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gnd.data.materials.append(gmat)


def make_cam(scene, name, loc, tgt, lens=28.0, ortho_scale=None):
    cd = bpy.data.cameras.new(name)
    if ortho_scale is not None:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_scale
    else:
        cd.type = "PERSP"
        cd.lens = lens
    cd.clip_start = 0.1
    cd.clip_end = 5000.0
    cam = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(cam)
    p, t = Vector(loc), Vector(tgt)
    cam.location = p
    d = (t - p).normalized()
    if abs(d.z) > 0.99:
        # True North-up (+Y up on screen!)
        z_ax = -d
        y_ax = Vector((0.0, 1.0, 0.0))
        x_ax = y_ax.cross(z_ax).normalized()
        cam.rotation_euler = Matrix((x_ax, y_ax, z_ax)).transposed().to_euler()
    else:
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    return cam


def render_views():
    scene = bpy.context.scene
    setup_render(scene)
    views = [
        # --- 11 EXTERIOR VIEWS (photo-matched to Purdue hero, arch entrance, Esri z19 & Street View!) ---
        ("ext_01_east_hero_photo_match.png",   ( 62.0,  20.0,  3.2), ( 26.0,   8.0,  6.5), 26.0, None, 0.0),
        ("ext_02_ne_entrance_closeup.png",     ( 54.0,  29.2,  2.5), ( 26.0,  28.6,  4.8), 25.0, None, 0.0),
        ("ext_03_breeze_block_closeup.png",    ( 44.5,   0.0,  2.8), ( 28.5,   0.0,  3.5), 32.0, None, 0.0),
        ("ext_04_elev_east_macarthur.png",     (128.0,   0.0, 12.0), ( 20.0,   0.0, 11.0), 34.0, None, 0.0),
        ("ext_05_elev_south_state_st.png",     (  3.0,-128.0, 12.0), (  3.0, -35.0, 11.5), 34.0, None, 0.0),
        ("ext_06_elev_west_service.png",       (-128.0,  0.0, 12.0), (-20.0,   0.0, 11.0), 34.0, None, 0.15),
        ("ext_07_elev_north_first_st.png",     (  3.0, 128.0, 12.0), (  3.0,  35.0, 11.5), 34.0, None, 0.15),
        ("ext_08_oblique_se_hero.png",         ( 88.0, -82.0, 34.0), (  6.0,  -4.0,  8.5), 28.0, None, 0.0),
        ("ext_09_oblique_ne_hero.png",         ( 88.0,  82.0, 34.0), (  6.0,   4.0,  8.5), 28.0, None, 0.0),
        ("ext_10_oblique_nw_rooftops.png",     (-88.0,  82.0, 38.0), (  2.0,   2.0, 10.5), 28.0, None, 0.10),
        ("ext_11_aerial_top_north_up.png",     (  2.0,   0.0,150.0), (  2.0,   0.0,  8.0), None, 164.0, 0.0),

        # --- 11 INTERIOR SHOWCASE VIEWS (1F Commons + Floor 3 North Tower!) ---
        ("int_01_main_lobby_front_desk.png",   ( 20.5,  10.8,  2.3), (  9.5,  14.5,  2.0), 20.0, None, 0.45),
        ("int_02_lobby_piano_lounge.png",      ( 15.2,   4.2,  2.3), ( 22.8,  13.2,  1.6), 20.0, None, 0.45),
        ("int_03_harrison_grille_counter.png", ( 20.5,  -7.5,  2.3), (  9.5,  -3.6,  2.0), 20.0, None, 0.45),
        ("int_04_harrison_grille_booths.png",  ( 14.5, -17.5,  2.3), ( 24.5,  -8.0,  1.7), 20.0, None, 0.40),
        ("int_05_cavalier_rec_billiards.png",  (-11.4, -17.2,  2.35),( -2.2,  -7.0,  1.55), 18.0, None, 0.45),
        ("int_06_study_commons_music.png",     (  5.5,  15.5,  2.4), ( -6.5,   4.5,  1.7), 20.0, None, 0.45),
        ("int_07_central_laundry.png",         (-14.2,  -2.2,  2.3), (-22.5,   4.8,  1.6), 20.0, None, 0.45),
        ("int_08_restroom_1f_ada.png",         (-15.0,  13.6,  2.00),(-22.6,  12.0,  1.38), 14.2, None, 0.45),
        ("int_09_f3_corridor_elevators.png",   (  1.5,  36.85, 7.3), ( 14.0,  36.85, 7.1), 20.0, None, 0.45),
        ("int_10_f3_dorm_room_n314.png",       (  1.2,  38.45, 7.25),(  1.2,  42.50, 6.85), 18.0, None, 0.45),
        ("int_11_f3_courtyard_lounge.png",     ( 16.5,  35.10, 7.30),( 22.8,  32.60, 6.85), 18.0, None, 0.45),
    ]

    def _wanted(fname, idx):
        if ONLY_PREFIXES is not None:
            return any(fname.startswith(p) for p in ONLY_PREFIXES)
        return (idx % WORKER_TOTAL) == WORKER_IDX

    for idx, (fname, loc, tgt, lens, ortho, exp) in enumerate(views):
        if not _wanted(fname, idx):
            continue
        scene.view_settings.exposure = exp
        cam = make_cam(scene, "TmpCam", loc, tgt, lens=lens or 28.0, ortho_scale=ortho)
        scene.render.filepath = str(OUT_DIR / fname)
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)

    # --- 3 ARCHITECTURAL PLAN & SECTION CUTAWAYS ---
    gnd_tmp = bpy.data.objects.get("TmpReviewGroundHorizon")
    if gnd_tmp:
        gnd_tmp.hide_render = True
    cutaways = [
        ("plan_01_floor1_commons_cutaway.png", dict(z_cut=4.80, cam_loc=(2.0, 0.0, 118.0), cam_tgt=(2.0, 0.0, 1.5), ortho_scale=156.0)),
        ("plan_02_floor3_north_tower_cutaway.png", dict(z_cut=7.65, z_min_cut=5.45, cam_loc=(3.0, 36.8, 55.0), cam_tgt=(3.0, 36.8, 6.2), ortho_scale=76.0)),
        ("plan_03_section_oblique_commons.png", dict(z_cut=4.80, cam_loc=(56.0, -36.0, 38.0), cam_tgt=(4.0, 0.0, 1.5), lens=28.0)),
    ]
    for ci, (fname, kw) in enumerate(cutaways):
        if not _wanted(fname, len(views) + ci):
            continue
        _render_cutaway(scene, fname, **kw)


def _render_cutaway(scene, fname, z_cut, cam_loc, cam_tgt, ortho_scale=None, lens=28.0, z_min_cut=None):
    scene.view_settings.exposure = 0.25
    meshes = [o for o in scene.objects if o.type == "MESH"]
    saved = []
    for o in meshes:
        orig = o.data
        dup = orig.copy()
        mw = o.matrix_world
        bm = bmesh.new()
        bm.from_mesh(dup)
        to_del = [f for f in bm.faces if (mw @ f.calc_center_median()).z > z_cut or (z_min_cut is not None and (mw @ f.calc_center_median()).z < z_min_cut)]
        if to_del:
            bmesh.ops.delete(bm, geom=to_del, context="FACES")
        bm.to_mesh(dup)
        bm.free()
        o.data = dup
        saved.append((o, orig, dup))
    cam = make_cam(scene, "TmpCutCam", cam_loc, cam_tgt, lens=lens, ortho_scale=ortho_scale)
    scene.render.filepath = str(OUT_DIR / fname)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)
    for o, orig, dup in saved:
        o.data = orig
        bpy.data.meshes.remove(dup)


if __name__ == "__main__":
    t0 = time.time()
    if WORKER_IDX == 0 and ONLY_PREFIXES is None:
        run_audit()
    else:
        bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    if not AUDIT_ONLY:
        render_views()
        print(f"Completed Cycles views (worker {WORKER_IDX}/{WORKER_TOTAL}) in {time.time() - t0:.1f}s -> {OUT_DIR}")
