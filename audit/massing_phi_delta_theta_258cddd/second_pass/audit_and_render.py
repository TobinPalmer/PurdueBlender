"""Self-Audit + Matched Exterior + Native-Lit Interior + Floor-Plan Cutaway Renderer
for Phi Delta Theta (massing_phi_delta_theta_258cddd).

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
    --python audit/massing_phi_delta_theta_258cddd/second_pass/audit_and_render.py < /dev/null -- \
    --rev r01 --mode all
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[3]
BUILDING_ID = "massing_phi_delta_theta_258cddd"
ASSET_PATH = ROOT / "modular" / "buildings" / f"{BUILDING_ID}.blend"
COLL_NAME = f"Asset_{BUILDING_ID}"

OX = 90.20
OY = -403.00
ANG_RAD = math.radians(0.80)
CA = math.cos(ANG_RAD)
SA = math.sin(ANG_RAD)


def to_world(u: float, v: float, z: float) -> Vector:
    return Vector((OX + u * CA - v * SA, OY + u * SA + v * CA, z))


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--rev", default="r01")
    p.add_argument("--mode", choices=["audit", "ext", "int", "cut", "all"], default="all")
    p.add_argument("--res", type=int, default=960)
    p.add_argument("--samples", type=int, default=24)
    p.add_argument("--only", default="")
    return p.parse_args(argv)


def _poly_area_2d(pts: list[tuple[float, float]]) -> float:
    n = len(pts)
    if n < 3:
        return 0.0
    s = 0.0
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return abs(s) * 0.5


def _clip_convex_2d(subj: list[tuple[float, float]], clip: list[tuple[float, float]]) -> list[tuple[float, float]]:
    # Ensure CCW winding for clip polygon
    area = sum(clip[i][0] * clip[(i + 1) % len(clip)][1] - clip[(i + 1) % len(clip)][0] * clip[i][1] for i in range(len(clip)))
    if area < 0:
        clip = list(reversed(clip))
    out = list(subj)
    for i in range(len(clip)):
        if not out:
            return []
        ax, ay = clip[i]
        bx, by = clip[(i + 1) % len(clip)]
        ex, ey = bx - ax, by - ay

        def inside(p):
            return ex * (p[1] - ay) - ey * (p[0] - ax) >= -1e-7

        def intersect(p1, p2):
            dx, dy = p2[0] - p1[0], p2[1] - p1[1]
            denom = ex * dy - ey * dx
            if abs(denom) < 1e-12:
                return p1
            t = (ex * (ay - p1[1]) - ey * (ax - p1[0])) / denom
            return (p1[0] + t * dx, p1[1] + t * dy)

        inp = out
        out = []
        s = inp[-1]
        for e in inp:
            if inside(e):
                if not inside(s):
                    out.append(intersect(s, e))
                out.append(e)
            elif inside(s):
                out.append(intersect(s, e))
            s = e
    return out


def run_geometric_audit(coll: bpy.types.Collection) -> dict:
    """Strict self-audit: exact 2D-clipped same-facing coplanar diff-mat overlap check + glass blockage check."""
    faces_info = []
    glass_checks = []

    bm_solid = bmesh.new()
    for ob in coll.objects:
        if ob.type != "MESH":
            continue
        mw = ob.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = ob.data
        mats = [m.name if m else "NONE" for m in me.materials]
        verts_w = [mw @ v.co for v in me.vertices]
        for poly in me.polygons:
            mname = mats[poly.material_index] if poly.material_index < len(mats) else "NONE"
            pts = [verts_w[vi] for vi in poly.vertices]
            n = (nm @ poly.normal).normalized()
            c = mw @ poly.center
            d = n.dot(c)
            xs = [p.x for p in pts]
            ys = [p.y for p in pts]
            zs = [p.z for p in pts]
            faces_info.append((mname, ob.name, n, d, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)), c, poly.area, pts))
            if mname == "PDT_Glass_Clear" and poly.area > 0.08:
                glass_checks.append((ob.name, c, n, poly.area, pts))
            elif mname != "PDT_Glass_Clear":
                bvs = [bm_solid.verts.new(p) for p in pts]
                try:
                    bm_solid.faces.new(bvs)
                except ValueError:
                    pass

    buckets = defaultdict(list)
    for idx, (mname, oname, n, d, bb, c, area, pts) in enumerate(faces_info):
        if area < 1e-4:
            continue
        qn = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
        qd = round(d / 0.006)
        buckets[(qn, qd)].append(idx)

    overlaps = []
    checked_pairs = set()
    for (qn, qd), idxs in buckets.items():
        cand = idxs + buckets.get((qn, qd + 1), [])
        for i in range(len(idxs)):
            a = idxs[i]
            ma, oa, na, da, bba, ca, aa, ptsa = faces_info[a]
            for j in range(i + 1, len(cand)):
                b = cand[j]
                if a == b:
                    continue
                pair = (a, b) if a < b else (b, a)
                if pair in checked_pairs:
                    continue
                checked_pairs.add(pair)
                mb, obn, nb, db, bbb, cb, ab, ptsb = faces_info[b]
                if ma == mb:
                    continue
                if na.dot(nb) < 0.995:
                    continue
                if abs(da - db) > 0.004:
                    continue
                # Quick 3D AABB reject (all 3 axes must overlap!)
                if (min(bba[1], bbb[1]) < max(bba[0], bbb[0]) - 0.005 or
                    min(bba[3], bbb[3]) < max(bba[2], bbb[2]) - 0.005 or
                    min(bba[5], bbb[5]) < max(bba[4], bbb[4]) - 0.005):
                    continue
                # Project both polygons onto orthonormal basis (t1, t2) on the plane
                ref = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
                t1 = na.cross(ref).normalized()
                t2 = na.cross(t1).normalized()
                p2a = [(p.dot(t1), p.dot(t2)) for p in ptsa]
                p2b = [(p.dot(t1), p.dot(t2)) for p in ptsb]
                inter = _clip_convex_2d(p2a, p2b)
                iarea = _poly_area_2d(inter)
                if iarea > 0.0005:  # > 5 cm^2 real coplanar overlap!
                    overlaps.append({
                        "mat_a": ma, "mat_b": mb, "obj_a": oa, "obj_b": obn,
                        "center_a": [round(ca.x, 3), round(ca.y, 3), round(ca.z, 3)],
                        "center_b": [round(cb.x, 3), round(cb.y, 3), round(cb.z, 3)],
                        "plane_dist": round(abs(da - db), 5),
                        "overlap_area_m2": round(iarea, 5),
                    })

    # Glass blockage check: cast at 4 quadrant points (offset from center mullions) along +n and -n!
    bvh = BVHTree.FromBMesh(bm_solid)
    bm_solid.free()
    blocked_glass = []
    for oname, c, n, area, pts in glass_checks:
        ref = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
        t1 = n.cross(ref).normalized()
        t2 = n.cross(t1).normalized()
        u_vals = [(p - c).dot(t1) for p in pts]
        v_vals = [(p - c).dot(t2) for p in pts]
        hu = 0.5 * (max(u_vals) - min(u_vals))
        hv = 0.5 * (max(v_vals) - min(v_vals))
        blocked_quads = 0
        for su in (-0.28, 0.28):
            for sv in (-0.28, 0.28):
                sp = c + t1 * (su * hu) + t2 * (sv * hv)
                hit_p = bvh.ray_cast(sp + n * 0.03, n, 0.35)
                hit_m = bvh.ray_cast(sp - n * 0.03, -n, 0.35)
                if hit_p[0] is not None and hit_m[0] is not None:
                    blocked_quads += 1
        if blocked_quads >= 3:
            blocked_glass.append({
                "center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                "area": round(area, 3),
                "blocked_quads": blocked_quads,
            })

    return {
        "total_faces": len(faces_info),
        "diff_mat_coplanar_overlaps": len(overlaps),
        "overlap_samples": overlaps[:25],
        "glass_faces_checked": len(glass_checks),
        "blocked_glass_count": len(blocked_glass),
        "blocked_glass_samples": blocked_glass[:15],
    }


def setup_cycles(scene, res_x: int, res_y: int, samples: int, exposure: float = 0.0):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = exposure


def setup_sky_world(scene, sun_elev_deg=38.0, sun_rot_deg=140.0, strength=0.16):
    w = bpy.data.worlds.new("AuditSky")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_rot_deg)
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = w


def add_ground_plane(scene):
    bpy.ops.mesh.primitive_plane_add(size=180.0, location=to_world(0.0, 0.0, -0.02))
    gp = bpy.context.object
    gp.name = "_TempGround"
    m = bpy.data.materials.new("_TempGroundMat")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.16, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gp.data.materials.append(m)
    return gp


def render_cam(scene, cam_obj, eye_uvz, tgt_uvz, out_path: Path, lens=32.0, ortho_scale=None, clip_start=0.1):
    cam_obj.location = to_world(*eye_uvz)
    tgt = to_world(*tgt_uvz)
    direction = tgt - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = clip_start
    cam_obj.data.clip_end = 500.0
    scene.render.filepath = str(out_path.resolve())
    bpy.ops.render.render(write_still=True)


def render_cutaways(scene, cam_obj, coll, out_dir: Path, res: int, samples: int):
    """Orthographic clean horizontal slices of F1, F2, F3 using temporary bisected mesh copies."""
    setup_cycles(scene, 1100, 720, samples, exposure=0.25)
    setup_sky_world(scene, sun_elev_deg=65.0, sun_rot_deg=145.0, strength=0.16)

    # Hide original meshes during cutaway rendering
    orig_meshes = [ob for ob in coll.objects if ob.type == "MESH"]
    slices = [
        ("cutaway_f1.png", 2.85, 0.00),
        ("cutaway_f2.png", 6.15, 3.45),
        ("cutaway_f3.png", 9.35, 6.85),
    ]
    for fname, z_cut_top, z_cut_bot in slices:
        temps = []
        for ob in orig_meshes:
            ob.hide_render = True
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bm.transform(ob.matrix_world)
            # Slice above z_cut_top
            bmesh.ops.bisect_plane(
                bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
                plane_co=(0.0, 0.0, z_cut_top), plane_no=(0.0, 0.0, 1.0),
                clear_outer=True, clear_inner=False,
            )
            if z_cut_bot > 0.1:
                bmesh.ops.bisect_plane(
                    bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
                    plane_co=(0.0, 0.0, z_cut_bot), plane_no=(0.0, 0.0, -1.0),
                    clear_outer=True, clear_inner=False,
                )
            me = bpy.data.meshes.new("_Cut_" + ob.name)
            bm.to_mesh(me)
            bm.free()
            for m in ob.data.materials:
                me.materials.append(m)
            to = bpy.data.objects.new("_Cut_" + ob.name, me)
            scene.collection.objects.link(to)
            temps.append(to)

        render_cam(scene, cam_obj, (-1.0, -2.5, 42.0), (-1.0, -2.5, z_cut_bot + 1.0),
                   out_dir / fname, ortho_scale=48.0)

        for to in temps:
            bpy.data.objects.remove(to, do_unlink=True)
        for ob in orig_meshes:
            ob.hide_render = False


def main():
    args = parse_args()
    bpy.ops.wm.open_mainfile(filepath=str(ASSET_PATH))
    scene = bpy.context.scene
    coll = bpy.data.collections.get(COLL_NAME)
    assert coll is not None, f"Missing collection {COLL_NAME}"

    rev_dir = ROOT / "audit" / BUILDING_ID / "second_pass" / f"revision_{args.rev}"
    ext_dir = rev_dir / "renders_matched"
    int_dir = rev_dir / "renders_interior"
    ext_dir.mkdir(parents=True, exist_ok=True)
    int_dir.mkdir(parents=True, exist_ok=True)

    # 1. Self-audit
    if args.mode in ("audit", "all"):
        res = run_geometric_audit(coll)
        (rev_dir / "self_audit.json").write_text(json.dumps(res, indent=2))
        print("SELF_AUDIT:", json.dumps({k: res[k] for k in ("total_faces", "diff_mat_coplanar_overlaps", "glass_faces_checked", "blocked_glass_count")}))
        if res["diff_mat_coplanar_overlaps"] > 0:
            print("OVERLAP_SAMPLES:", json.dumps(res["overlap_samples"][:8], indent=2))
        if res["blocked_glass_count"] > 0:
            print("BLOCKED_GLASS:", json.dumps(res["blocked_glass_samples"][:8], indent=2))

    cam_data = bpy.data.cameras.new("_AuditCam")
    cam_obj = bpy.data.objects.new("_AuditCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # 2. Matched Exterior Views (neutral daylight sky matching sp_render.py: exposure=0.0, bg=0.16!)
    if args.mode in ("ext", "all"):
        gp = add_ground_plane(scene)
        setup_cycles(scene, 1100, 720, args.samples, exposure=0.0)
        # V1 2017 photo: oblique from NE looking SW at North frontage (sun high & slightly E of N)
        setup_sky_world(scene, sun_elev_deg=44.0, sun_rot_deg=155.0, strength=0.16)
        render_cam(scene, cam_obj, (24.0, 42.0, 3.2), (2.5, 4.5, 6.4), ext_dir / "match_V1_north_street.png", lens=36.0)
        render_cam(scene, cam_obj, (13.5, 24.5, 3.6), (10.3, 8.2, 6.8), ext_dir / "match_portico_closeup.png", lens=34.0)
        render_cam(scene, cam_obj, (-16.0, 29.0, 3.4), (-11.0, 3.0, 5.8), ext_dir / "match_west_wing_tower.png", lens=35.0)
        render_cam(scene, cam_obj, (42.0, 2.0, 4.5), (16.0, 1.0, 6.2), ext_dir / "match_east_marsteller.png", lens=36.0)
        # South rear sunlit view
        setup_sky_world(scene, sun_elev_deg=42.0, sun_rot_deg=25.0, strength=0.16)
        render_cam(scene, cam_obj, (-5.0, -38.0, 8.0), (0.0, -7.0, 5.5), ext_dir / "match_south_rear.png", lens=32.0)
        # Top-down aerial roof matching Esri z20
        setup_sky_world(scene, sun_elev_deg=55.0, sun_rot_deg=35.0, strength=0.16)
        render_cam(scene, cam_obj, (-1.0, -2.5, 58.0), (-1.0, -2.5, 6.0), ext_dir / "match_aerial_roof.png", ortho_scale=52.0)
        bpy.data.objects.remove(gp, do_unlink=True)

    # 3. Eye-level Interior Views (100% native lighting — zero added lamps!)
    if args.mode in ("int", "all"):
        setup_cycles(scene, 960, 640, args.samples, exposure=0.45)
        setup_sky_world(scene, sun_elev_deg=36.0, sun_rot_deg=155.0, strength=0.16)
        views = [
            ("int_f1_foyer_armstrong.png", (8.8, 5.8, 2.15), (13.8, 3.8, 1.90), 24.0),
            ("int_f1_grand_stair.png", (10.3, 1.8, 2.15), (10.3, -5.2, 2.55), 24.0),
            ("int_f1_great_room.png", (15.0, 5.5, 2.15), (19.2, -0.6, 1.80), 24.0),
            ("int_f1_library.png", (1.2, 6.2, 2.15), (5.5, 2.2, 1.80), 24.0),
            ("int_f1_dining_hall.png", (-0.8, -8.0, 1.85), (-8.5, -3.5, 1.55), 24.0),
            ("int_f1_commercial_kitchen.png", (-1.5, 1.6, 1.85), (-9.2, -0.5, 1.40), 24.0),
            ("int_f1_chapter_room.png", (-20.2, 0.25, 1.85), (-10.4, 0.30, 1.75), 24.0),
            ("int_f1_rec_billiards.png", (-11.2, -7.8, 1.85), (-19.2, -4.6, 1.35), 24.0),
            ("int_f2_student_suite.png", (15.8, 1.1, 5.45), (18.8, 5.4, 5.05), 21.0),
            ("int_f2_marble_bath.png", (3.58, -4.74, 5.48), (2.35, -3.10, 5.05), 20.0),
            ("int_f2_corridor_stair.png", (14.8, -0.55, 5.52), (8.2, -2.10, 5.15), 22.0),
            ("int_f3_portico_suite.png", (9.25, 0.95, 8.72), (10.35, 5.40, 8.45), 20.0),
        ]
        only_set = {x.strip() for x in args.only.split(",") if x.strip()}
        for fname, eye, tgt, lens in views:
            if only_set and fname not in only_set:
                continue
            render_cam(scene, cam_obj, eye, tgt, int_dir / fname, lens=lens)

    # 4. Orthographic Floor-Plan Cutaways
    if args.mode in ("cut", "all"):
        render_cutaways(scene, cam_obj, coll, int_dir, args.res, max(16, args.samples - 4))


if __name__ == "__main__":
    main()
