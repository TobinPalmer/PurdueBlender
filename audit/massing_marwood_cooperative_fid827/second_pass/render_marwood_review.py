"""Fresh-open technical audit (manifest, SAT overlap, glazing raycast) & 25-view Cycles review renderer for Marwood."""
import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
BLEND_PATH = REPO_ROOT / "modular" / "buildings" / "massing_marwood_cooperative_fid827.blend"
SCRIPTS_DIR = Path(__file__).resolve().parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from marwood_core import OX, OY, UX, UY, VX, VY, to_world

# Allow revision folder override via --rev r01 (default r01), optional --only prefixes, and --worker/--total sharding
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
    """Sutherland-Hodgman 2D convex polygon clipping for exact coplanar overlap area."""
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        den = dx1 * dy2 - dy1 * dx2
        if abs(den) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / den
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    output = list(subject)
    for i in range(len(clip)):
        if not output:
            return []
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp = output
        output = []
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    output.append(intersect(s, e, a, b))
                output.append(e)
            elif inside(s, a, b):
                output.append(intersect(s, e, a, b))
            s = e
    return output


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    return 0.5 * abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                         for i in range(len(pts))))


def ensure_ccw_2d(pts):
    s = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if s >= 0 else list(reversed(pts))


def run_audit():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    sha = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    mtime = BLEND_PATH.stat().st_mtime

    scene = bpy.context.scene
    col = bpy.data.collections.get("Asset_massing_marwood_cooperative_fid827")
    root = bpy.data.objects.get("AssetRoot_massing_marwood_cooperative_fid827")

    meshes = [o for o in scene.objects if o.type == "MESH"]
    lights = [o for o in scene.objects if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
    unpacked = [i.name for i in bpy.data.images if i.packed_file is None]

    # World bounding box across all mesh vertices
    xs, ys, zs = [], [], []
    total_verts, total_faces = 0, 0
    for o in meshes:
        mw = o.matrix_world
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        for v in o.data.vertices:
            w = mw @ v.co
            xs.append(w.x)
            ys.append(w.y)
            zs.append(w.z)

    # 1. Strict Coplanar SAT Overlap Check (<= 6mm, same-normal coplanar polygons with intersection area > 0.0005 m^2)
    # Subtract local centroid origin OX/OY BEFORE computing plane distance d so float32 normal noise
    # at world X~800m never creates false 3mm errors between planes 30mm apart!
    origin_ref = Vector((OX, OY, 0.0))
    planes = {}
    for o in meshes:
        mw = o.matrix_world
        mats = o.data.materials
        verts = [mw @ v.co for v in o.data.vertices]
        for poly in o.data.polygons:
            if poly.area < 0.001:
                continue
            mat_name = mats[poly.material_index].name if poly.material_index < len(mats) and mats[poly.material_index] else "NONE"
            # Skip foliage/organic cluster self-overlaps and flag thin double-sided sheet
            if "Foliage" in mat_name or "Bark" in mat_name or "USFlag" in mat_name:
                continue
            n = (mw.to_3x3() @ poly.normal).normalized()
            pts = [verts[vi] for vi in poly.vertices]
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            d = n.dot(c - origin_ref)
            qn = (round(n.x, 2), round(n.y, 2), round(n.z, 2))
            qd = round(d / 0.006)
            for dd in (qd - 1, qd, qd + 1):
                planes.setdefault((qn, dd), [])
            planes[(qn, qd)].append((o.name, poly.index, mat_name, n, d, pts, c))

    sat_hits = []
    seen_pairs = set()
    for (qn, qd), items in list(planes.items()):
        if not items:
            continue
        candidates = list(items) + list(planes.get((qn, qd + 1), []))
        if len(candidates) < 2:
            continue
        n0 = items[0][3]
        ref = Vector((0, 0, 1)) if abs(n0.z) < 0.9 else Vector((1, 0, 0))
        b1 = n0.cross(ref).normalized()
        b2 = n0.cross(b1).normalized()
        proj = []
        for it in candidates:
            p2 = ensure_ccw_2d([((p - origin_ref).dot(b1), (p - origin_ref).dot(b2)) for p in it[5]])
            xs2 = [p[0] for p in p2]
            ys2 = [p[1] for p in p2]
            proj.append((it, p2, min(xs2), max(xs2), min(ys2), max(ys2)))
        n_items = len(items)
        for i in range(n_items):
            it1, p1, x1a, x1b, y1a, y1b = proj[i]
            for j in range(i + 1, len(proj)):
                it2, p2, x2a, x2b, y2a, y2b = proj[j]
                if x1b <= x2a + 1e-4 or x2b <= x1a + 1e-4 or y1b <= y2a + 1e-4 or y2b <= y1a + 1e-4:
                    continue
                if it1[3].dot(it2[3]) < 0.995:
                    continue
                # True local plane-to-plane separation between face centroids!
                sep = abs(it1[3].dot(it2[6] - it1[6]))
                if sep > 0.006:
                    continue
                pair_id = tuple(sorted([(it1[0], it1[1]), (it2[0], it2[1])]))
                if pair_id in seen_pairs:
                    continue
                seen_pairs.add(pair_id)
                inter = clip_poly_2d(p1, p2)
                area = poly_area_2d(inter)
                if area > 0.0005:
                    c1 = it1[6]
                    cu = (c1.x - OX) * UX + (c1.y - OY) * UY
                    cv = (c1.x - OX) * VX + (c1.y - OY) * VY
                    sat_hits.append({
                        "obj1": it1[0], "mat1": it1[2],
                        "obj2": it2[0], "mat2": it2[2],
                        "area_m2": round(area, 5),
                        "dist_mm": round(sep * 1000.0, 2),
                        "uvz": [round(cu, 3), round(cv, 3), round(c1.z, 3)],
                    })

    # 2. Glazing Raycast Check (verify zero opaque wall geometry blocking clear exterior glass!)
    opaque_verts, opaque_polys = [], []
    v_off = 0
    glass_faces = []
    for o in meshes:
        mw = o.matrix_world
        mats = o.data.materials
        wverts = [mw @ v.co for v in o.data.vertices]
        opaque_verts.extend(wverts)
        for poly in o.data.polygons:
            mat_name = mats[poly.material_index].name if poly.material_index < len(mats) and mats[poly.material_index] else ""
            if "Glass" in mat_name:
                pts = [wverts[vi] for vi in poly.vertices]
                c = sum(pts, Vector((0, 0, 0))) / len(pts)
                n = (mw.to_3x3() @ poly.normal).normalized()
                glass_faces.append((o.name, poly.index, mat_name, c, n))
            else:
                vs = [v_off + vi for vi in poly.vertices]
                for k in range(1, len(vs) - 1):
                    opaque_polys.append((vs[0], vs[k], vs[k + 1]))
        v_off += len(wverts)

    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    blocked_glass = []
    for oname, pidx, mname, c, n in glass_faces:
        # Check short inward (-n) and outward (+n) clearance within wall thickness (0.015..0.14 m)
        hit_in, _, _, dist_in = bvh.ray_cast(c - n * 0.015, -n, 0.14)
        hit_out, _, _, dist_out = bvh.ray_cast(c + n * 0.015, n, 0.14)
        if hit_in is not None or hit_out is not None:
            cu = (c.x - OX) * UX + (c.y - OY) * UY
            cv = (c.x - OX) * VX + (c.y - OY) * VY
            blocked_glass.append({
                "obj": oname, "mat": mname,
                "uvz": [round(cu, 3), round(cv, 3), round(c.z, 3)],
                "dist_in": round(dist_in, 4) if hit_in else None,
                "dist_out": round(dist_out, 4) if hit_out else None,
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
        "world_bounds_m": {
            "x": [round(min(xs), 4), round(max(xs), 4)],
            "y": [round(min(ys), 4), round(max(ys), 4)],
            "z": [round(min(zs), 4), round(max(zs), 4)],
        },
        "sat_overlap_count": len(sat_hits),
        "sat_overlaps_sample": sat_hits[:25],
        "glass_face_count": len(glass_faces),
        "blocked_glass_count": len(blocked_glass),
        "blocked_glass_sample": blocked_glass[:20],
    }
    (OUT_DIR / "fresh_open_check.json").write_text(json.dumps(report, indent=2))
    print(f"AUDIT RESULT ({REV}): SHA={sha[:12]}.. | SAT={len(sat_hits)} | BlockedGlass={len(blocked_glass)}/{len(glass_faces)} | BadLights={len(bad_lights)} | Unpacked={len(unpacked)} | Cams={len(bpy.data.cameras)}")
    for h in sat_hits[:10]:
        print("  SAT:", h)
    for b in blocked_glass[:10]:
        print("  BLOCKED_GLASS:", b)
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

    # Crisp natural bright blue afternoon sky gradient + warm WSW sun + soft east bounce fill (never dark navy or blown out!)
    world = bpy.data.worlds.new("MRW_Review_World")
    scene.world = world
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.72, 0.84, 0.96, 1.0)  # bright soft horizon sky blue
    ramp.color_ramp.elements[1].position = 0.45
    ramp.color_ramp.elements[1].color = (0.30, 0.56, 0.88, 1.0)  # crisp Purdue afternoon zenith blue
    nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.15
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Dedicated warm architectural WSW SUN lamp + subtle cool ENE sky-bounce fill so ALL 4 elevations read crisply!
    sun_d = bpy.data.lights.new("TmpReviewSun", type="SUN")
    sun_d.energy = 2.8
    sun_d.color = (1.0, 0.96, 0.88)
    sun_d.angle = math.radians(2.2)
    sun_o = bpy.data.objects.new("TmpReviewSun", sun_d)
    sun_o.rotation_euler = Vector((0.72, 0.35, -0.60)).normalized().to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(sun_o)

    # Temporary 4,000 m matching lawn ground horizon skirt (strictly NOT saved in .blend!)
    bpy.ops.mesh.primitive_plane_add(size=4000.0, location=(OX, OY, -0.055))
    gnd = bpy.context.active_object
    gnd.name = "TmpReviewGroundHorizon"
    gmat = bpy.data.materials.new("TmpReviewGroundMat")
    gbsdf = gmat.node_tree.nodes.get("Principled BSDF")
    if gbsdf:
        gbsdf.inputs["Base Color"].default_value = (0.16, 0.25, 0.095, 1.0)
        gbsdf.inputs["Roughness"].default_value = 0.92
    gnd.data.materials.append(gmat)


def make_cam(scene, name, loc_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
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
    p = Vector(to_world(*loc_uvz))
    t = Vector(to_world(*tgt_uvz))
    cam.location = p
    direction = (t - p).normalized()
    up = Vector((UX, UY, 0.0)) if abs(direction.z) > 0.99 else Vector((0, 0, 1))
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if abs(direction.z) > 0.99:
        # Align top-down orthographic camera neatly to house axes (+v = up on screen!)
        z_ax = -direction
        y_ax = Vector((VX, VY, 0.0)).normalized()
        x_ax = y_ax.cross(z_ax).normalized()
        rot_m = Matrix((x_ax, y_ax, z_ax)).transposed()
        cam.rotation_euler = rot_m.to_euler()
    scene.camera = cam
    return cam


def render_views():
    scene = bpy.context.scene
    setup_render(scene)

    views = [
        # --- 11 EXTERIOR VIEWS ---
        ("ext_01_front_photo_match.png",   (-16.5, 13.0,  2.8), ( 4.0, 13.5,  3.5), 28.0, None, 0.0),
        ("ext_02_front_gable_closeup.png", ( -8.8, 13.6,  3.2), ( 0.4, 13.8,  3.8), 32.0, None, 0.0),
        ("ext_03_front_terrace_closeup.png",( -7.8,  5.5,  2.2), ( 0.8,  5.5,  2.2), 30.0, None, 0.0),
        ("ext_04_elev_west_front.png",     (-26.0, 15.0,  3.6), ( 4.0, 15.0,  3.6), 34.0, None, 0.0),
        ("ext_05_elev_north.png",          (  7.0, 47.0,  3.4), ( 7.0, 25.0,  3.2), 34.0, None, 0.0),
        ("ext_06_elev_east_rear.png",      ( 42.0, 15.0,  3.8), (11.0, 15.0,  3.6), 34.0, None, 0.15),
        ("ext_07_elev_south.png",          (  7.0,-22.0,  3.6), ( 7.0,  4.0,  3.5), 34.0, None, 0.05),
        ("ext_08_oblique_nw.png",          (-16.0, 35.0,  9.5), ( 5.5, 17.5,  3.2), 28.0, None, 0.0),
        ("ext_09_oblique_se.png",          ( 28.0,-13.0,  9.5), ( 7.5, 10.5,  3.2), 28.0, None, 0.10),
        ("ext_10_oblique_ne.png",          ( 29.0, 39.0,  9.5), ( 8.0, 18.0,  3.2), 28.0, None, 0.10),
        ("ext_11_aerial_top.png",          (  6.8, 15.0, 44.0), ( 6.8, 15.0,  3.0), None, 52.0, 0.0),

        # --- 11 INTERIOR ROOM VIEWS (exposure +0.55 for inviting well-lit photography!) ---
        ("int_01_foyer_stair.png",         ( 1.75,  8.10, 2.35), ( 5.20, 10.20, 2.15), 22.0, None, 0.55),
        ("int_02_living_fireplace.png",    ( 0.85, 12.60, 2.35), ( 5.50, 14.80, 2.05), 22.0, None, 0.55),
        ("int_03_living_front_window.png", ( 5.10, 16.40, 2.35), ( 0.40, 14.30, 2.05), 22.0, None, 0.45),
        ("int_04_rec_billiards_tv.png",    ( 1.75,  1.45, 2.40), ( 5.10,  5.60, 1.90), 22.0, None, 0.55),
        ("int_05_study_alcove.png",        ( 5.80,  1.25, 2.35), ( 8.20,  3.60, 1.95), 22.0, None, 0.55),
        ("int_06_dining_hall.png",         ( 1.45, 21.40, 2.50), ( 5.20, 27.60, 1.95), 22.0, None, 0.50),
        ("int_07_commercial_kitchen.png",  ( 8.20, 21.85, 2.45), (11.50, 27.60, 1.90), 20.0, None, 0.50),
        ("int_08_bathroom_1f.png",         ( 7.95, 11.65, 2.18), (10.15, 12.50, 1.55), 15.0, None, 0.55),
        ("int_09_bedroom_101.png",         ( 8.25, 16.20, 2.35), (13.40, 18.60, 1.85), 22.0, None, 0.55),
        ("int_10_suite_201_front_gable.png",( 4.35, 14.50, 5.25), ( 0.40, 14.50, 4.95), 20.0, None, 0.55),
        ("int_11_suite_202_2f_hall.png",   ( 8.25, 17.70, 5.25), (13.80, 17.70, 4.95), 20.0, None, 0.55),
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

    # --- 3 ARCHITECTURAL FLOORPLAN & SECTION CUTAWAYS (hide temporary ground horizon cleanly for plan views!) ---
    gnd_tmp = bpy.data.objects.get("TmpReviewGroundHorizon")
    if gnd_tmp:
        gnd_tmp.hide_render = True
    cutaways = [
        ("plan_01_floor1_cutaway.png", dict(z_cut=3.40, cam_loc=(6.8, 15.2, 32.0), cam_tgt=(6.8, 15.2, 1.2), ortho_scale=48.0)),
        ("plan_02_floor2_cutaway.png", dict(z_cut=5.95, cam_loc=(6.8, 12.5, 26.0), cam_tgt=(6.8, 12.5, 4.4), ortho_scale=28.5, z_min_cut=2.10, hide_roof=True)),
        ("plan_03_section_oblique.png", dict(z_cut=3.45, cam_loc=(-11.0, -7.0, 18.5), cam_tgt=(6.8, 14.5, 1.8), lens=30.0)),
    ]
    for c_i, (fname, kw) in enumerate(cutaways):
        if not _wanted(fname, len(views) + c_i):
            continue
        _render_cutaway(scene, fname, **kw)


def _render_cutaway(scene, fname, z_cut, cam_loc, cam_tgt, ortho_scale=None, lens=30.0, z_min_cut=None, hide_roof=False):
    """Non-destructive temporary cutaway render by hiding polygons above z_cut (and optionally roof materials)."""
    scene.view_settings.exposure = 0.25
    meshes = [o for o in scene.objects if o.type == "MESH"]
    saved = []
    for o in meshes:
        orig_mesh = o.data
        dup = orig_mesh.copy()
        mw = o.matrix_world
        mats = dup.materials
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(dup)
        to_del = []
        for f in bm.faces:
            cz = (mw @ f.calc_center_median()).z
            mname = mats[f.material_index].name if f.material_index < len(mats) and mats[f.material_index] else ""
            is_roof = hide_roof and (mname in ("MRW_RoofShingle", "MRW_FlatRoof", "MRW_CeilingWhite", "MRW_TudorTimber") and cz > 4.20)
            if is_roof or cz > z_cut or (z_min_cut is not None and cz < z_min_cut):
                to_del.append(f)
        if to_del:
            bmesh.ops.delete(bm, geom=to_del, context="FACES")
        bm.to_mesh(dup)
        bm.free()
        o.data = dup
        saved.append((o, orig_mesh, dup))

    cam = make_cam(scene, "TmpCutCam", cam_loc, cam_tgt, lens=lens, ortho_scale=ortho_scale)
    scene.render.filepath = str(OUT_DIR / fname)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam, do_unlink=True)

    for o, orig_mesh, dup in saved:
        o.data = orig_mesh
        bpy.data.meshes.remove(dup)


if __name__ == "__main__":
    t0 = time.time()
    if WORKER_IDX == 0 and ONLY_PREFIXES is None:
        rep = run_audit()
    else:
        bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    if not AUDIT_ONLY:
        render_views()
        print(f"Completed Cycles views (worker {WORKER_IDX}/{WORKER_TOTAL}) in {time.time() - t0:.1f}s -> {OUT_DIR}")
