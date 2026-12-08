"""Reopened technical audit (exact 2D SAT coplanar overlaps, blocked glass, invisible lights, GIS bounds)
and multi-angle Cycles review renderer for Rank 71: AAARCC (asian_american_resource_and_cultural_center)."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

BUILDING_ID = "asian_american_resource_and_cultural_center"
COLL_NAME = f"Asset_{BUILDING_ID}"
BLEND_REL = os.path.join("modular", "buildings", f"{BUILDING_ID}.blend")


def _parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--mode", default="all", choices=["audit", "ext", "int", "cut", "all"])
    ap.add_argument("--samples", type=int, default=20)
    ap.add_argument("--only", default="")
    return ap.parse_args(argv)


# ---------------------------------------------------------------------------
# EXACT 2D CONVEX POLYGON CLIPPING (SUTHERLAND-HODGMAN) FOR TRUE COPLANAR SAT
# ---------------------------------------------------------------------------
def _clip_poly_2d(poly: list[tuple[float, float]], clip: list[tuple[float, float]]) -> list[tuple[float, float]]:
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        x1, y1 = p1; x2, y2 = p2; x3, y3 = a; x4, y4 = b
        denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(denom) < 1e-12:
            return p1
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))

    out = list(poly)
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
        if not out:
            return []
        inp = out
        out = []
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


def _poly_area_2d(pts: list[tuple[float, float]]) -> float:
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)


def run_reopen_audit(coll: bpy.types.Collection, rev_dir: Path):
    faces = []
    glass_faces = []
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    mesh_objs = [o for o in coll.objects if o.type == "MESH"]
    light_objs = [o for o in coll.objects if o.type == "LIGHT"]
    bad_lights = [o.name for o in light_objs if o.visible_camera or o.visible_glossy or o.visible_transmission]
    leaked = [o.name for o in bpy.data.objects if o.name not in {x.name for x in coll.objects}]

    for obj in mesh_objs:
        mw = obj.matrix_world
        me = obj.data
        mats = [m.name if m else "NONE" for m in me.materials]
        for poly in me.polygons:
            ws = [mw @ me.vertices[vi].co for vi in poly.vertices]
            for v in ws:
                for i in range(3):
                    mn[i] = min(mn[i], v[i])
                    mx[i] = max(mx[i], v[i])
            if len(ws) < 3 or poly.area < 1e-4:
                continue
            n = (mw.to_3x3() @ poly.normal).normalized()
            c = sum(ws, Vector((0, 0, 0))) / len(ws)
            mname = mats[poly.material_index] if poly.material_index < len(mats) else "NONE"
            bb = (
                min(v.x for v in ws), max(v.x for v in ws),
                min(v.y for v in ws), max(v.y for v in ws),
                min(v.z for v in ws), max(v.z for v in ws),
            )
            rec = (obj.name, mname, n, c, ws, bb, poly.area)
            faces.append(rec)
            if "Glass" in mname:
                glass_faces.append(rec)

    # Spatial grid bucketing by quantized normal & offset for strict exact 2D-clipped SAT check (including Glass!)
    buckets: dict[tuple[int, int, int, int], list[int]] = {}
    for idx, (_, mname, n, c, _, _, farea) in enumerate(faces):
        if farea < 0.0045:
            continue
        nx, ny, nz = int(round(n.x * 20)), int(round(n.y * 20)), int(round(n.z * 20))
        d_bin = int(math.floor(n.dot(c) / 0.006))
        for off in (-1, 0, 1):
            key = (nx, ny, nz, d_bin + off)
            buckets.setdefault(key, []).append(idx)

    seen_pairs = set()
    overlaps = []
    for idxs in buckets.values():
        L = len(idxs)
        if L < 2:
            continue
        for a_i in range(L):
            ia = idxs[a_i]
            oa, ma, na, ca, wa, bba, _ = faces[ia]
            for b_i in range(a_i + 1, L):
                ib = idxs[b_i]
                pair = (ia, ib) if ia < ib else (ib, ia)
                if pair in seen_pairs:
                    continue
                seen_pairs.add(pair)
                ob, mb, nb, cb, wb, bbb, _ = faces[ib]
                if ma == mb:
                    continue
                if na.dot(nb) < 0.996:
                    continue
                # Quick 3D AABB reject
                if bba[1] < bbb[0] - 0.005 or bbb[1] < bba[0] - 0.005:
                    continue
                if bba[3] < bbb[2] - 0.005 or bbb[3] < bba[2] - 0.005:
                    continue
                if bba[5] < bbb[4] - 0.005 or bbb[5] < bba[4] - 0.005:
                    continue
                pdist = abs((cb - ca).dot(na))
                if pdist > 0.005:
                    continue
                # Project both polygons into face plane 2D basis
                ref = Vector((1, 0, 0)) if abs(na.x) < 0.8 else Vector((0, 1, 0))
                u_ax = na.cross(ref).normalized()
                v_ax = na.cross(u_ax).normalized()
                pa = [((p - ca).dot(u_ax), (p - ca).dot(v_ax)) for p in wa]
                pb = [((p - ca).dot(u_ax), (p - ca).dot(v_ax)) for p in wb]
                # Ensure CCW winding for clipping
                def _ccw(pts):
                    s = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
                    return pts if s >= 0 else list(reversed(pts))
                inter = _clip_poly_2d(_ccw(pa), _ccw(pb))
                area = _poly_area_2d(inter)
                if area >= 0.0004:
                    # Skip ground-plane Z=0 contacts
                    if abs(ca.z) < 0.015 and abs(cb.z) < 0.015 and abs(na.z) > 0.9:
                        continue
                    overlaps.append({
                        "mat_a": ma, "mat_b": mb, "obj_a": oa, "obj_b": ob,
                        "center_a": [round(ca.x, 3), round(ca.y, 3), round(ca.z, 3)],
                        "center_b": [round(cb.x, 3), round(cb.y, 3), round(cb.z, 3)],
                        "plane_dist": round(pdist, 5), "overlap_area_m2": round(area, 5),
                    })

    # Blocked glazing check via short bidirectional raycast from glass center along normal
    depsgraph = bpy.context.evaluated_depsgraph_get()
    blocked_glass = []
    for obj_name, _, n, c, _, _, area in glass_faces:
        if area < 0.02:
            continue
        hit_any = False
        for sgn in (-1.0, 1.0):
            hit, loc, hn, idx, hobj, _ = bpy.context.scene.ray_cast(depsgraph, c + n * (sgn * 0.008), n * sgn, distance=0.05)
            if hit and hobj:
                hm = hobj.data.materials[hobj.data.polygons[idx].material_index].name if hobj.data.materials else ""
                if "Glass" not in hm and "Trim" not in hm and "Firebox" not in hm:
                    hit_any = True
                    blocked_glass.append({"center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)], "hit_mat": hm})
                    break

    sha = hashlib.sha256(Path(BLEND_REL).resolve().read_bytes()).hexdigest()
    report = {
        "building_id": BUILDING_ID,
        "sha256": sha,
        "objects_in_collection": len(coll.objects),
        "meshes": len(mesh_objs),
        "lights": len(light_objs),
        "bad_visible_lights": bad_lights,
        "leaked_objects": leaked,
        "packed_images": sum(1 for i in bpy.data.images if i.packed_file is not None),
        "external_libs": len(bpy.data.libraries),
        "bounds_local_min": [round(x, 4) for x in mn],
        "bounds_local_max": [round(x, 4) for x in mx],
        "total_faces": len(faces),
        "diff_mat_coplanar_overlaps": len(overlaps),
        "overlap_samples": overlaps[:15],
        "glass_faces_checked": len(glass_faces),
        "blocked_glass_count": len(blocked_glass),
        "blocked_glass_samples": blocked_glass[:10],
    }
    rev_dir.mkdir(parents=True, exist_ok=True)
    (rev_dir / "self_audit.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("SELF_AUDIT:", json.dumps({k: report[k] for k in (
        "sha256", "objects_in_collection", "lights", "bad_visible_lights", "leaked_objects",
        "packed_images", "external_libs", "total_faces", "diff_mat_coplanar_overlaps",
        "glass_faces_checked", "blocked_glass_count",
    )}))
    if overlaps:
        print("OVERLAP_SAMPLES:", json.dumps(overlaps[:10], indent=2))
    if blocked_glass:
        print("BLOCKED_GLASS:", json.dumps(blocked_glass[:6], indent=2))


# ---------------------------------------------------------------------------
# CYCLES RENDERER (NEUTRAL PHYSICAL DAYLIGHT FOR EXT + 100% NATIVE FOR INT)
# ---------------------------------------------------------------------------
def setup_cycles(scene, w: int, h: int, samples: int, exposure: float = 0.0):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.exposure = exposure


def setup_sky_world(scene, sun_elev_deg: float = 36.0, sun_rot_deg: float = 145.0, strength: float = 0.16):
    w = bpy.data.worlds.get("AuditWorld") or bpy.data.worlds.new("AuditWorld")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_rot_deg)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_ground_plane(scene):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=40.0)
    me = bpy.data.meshes.new("_TmpGround_Mesh")
    bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new("_TmpGround_Mat")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.22, 0.08, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    me.materials.append(m)
    obj = bpy.data.objects.new("_TmpGround", me)
    obj.location = (0.0, 0.0, -0.005)
    scene.collection.objects.link(obj)
    return obj


def render_cam(scene, cam_obj, eye: tuple[float, float, float], tgt: tuple[float, float, float],
               out_path: Path, lens: float = 28.0, ortho_scale: float | None = None):
    cam_obj.location = Vector(eye)
    direction = Vector(tgt) - Vector(eye)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 200.0
    scene.render.filepath = str(out_path.resolve())
    bpy.ops.render.render(write_still=True)


def render_cutaways(scene, cam_obj, coll, out_dir: Path, samples: int):
    setup_cycles(scene, 1100, 900, samples, exposure=0.25)
    setup_sky_world(scene, sun_elev_deg=55.0, sun_rot_deg=155.0, strength=0.14)
    mesh_objs = [o for o in coll.objects if o.type == "MESH"]
    # Dark architectural backdrop slab below building for crisp floor-plan contrast
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=24.0)
    me = bpy.data.meshes.new("_CutBG_Mesh")
    bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new("_CutBG_Mat")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.025, 0.032, 0.045, 1.0)
    me.materials.append(m)
    bg = bpy.data.objects.new("_CutBG", me)
    bg.location = (0.0, 0.0, -0.05)
    scene.collection.objects.link(bg)

    for fname, z_lo, z_hi in (
        ("cutaway_f1.png", 0.55, 2.75),
        ("cutaway_f2.png", 3.35, 5.45),
    ):
        # Create temporary bisected copies so roofs & upper slabs clip cleanly without touching original meshes
        tmp_objs = []
        for o in mesh_objs:
            o.hide_render = True
            cpy = o.copy()
            cpy.data = o.data.copy()
            scene.collection.objects.link(cpy)
            bm_c = bmesh.new()
            bm_c.from_mesh(cpy.data)
            geom = list(bm_c.verts) + list(bm_c.edges) + list(bm_c.faces)
            bmesh.ops.bisect_plane(bm_c, geom=geom, plane_co=(0, 0, z_hi), plane_no=(0, 0, 1), clear_outer=True)
            geom = list(bm_c.verts) + list(bm_c.edges) + list(bm_c.faces)
            bmesh.ops.bisect_plane(bm_c, geom=geom, plane_co=(0, 0, z_lo), plane_no=(0, 0, -1), clear_outer=True)
            bm_c.to_mesh(cpy.data)
            bm_c.free()
            cpy.hide_render = False
            tmp_objs.append(cpy)
        render_cam(scene, cam_obj, (0.0, -0.2, 22.0), (0.0, -0.2, 0.5 * (z_lo + z_hi)), out_dir / fname, ortho_scale=15.5)
        for cpy in tmp_objs:
            bpy.data.objects.remove(cpy, do_unlink=True)
        for o in mesh_objs:
            o.hide_render = False
    bpy.data.objects.remove(bg, do_unlink=True)


def main():
    args = _parse_args()
    blend_abs = Path(BLEND_REL).resolve()
    bpy.ops.wm.open_mainfile(filepath=str(blend_abs))
    scene = bpy.context.scene
    coll = bpy.data.collections[COLL_NAME]

    rev_dir = Path("audit") / BUILDING_ID / "second_pass" / f"revision_{args.rev}"
    ext_dir = rev_dir / "renders_matched"
    int_dir = rev_dir / "renders_interior"
    ext_dir.mkdir(parents=True, exist_ok=True)
    int_dir.mkdir(parents=True, exist_ok=True)

    if args.mode in ("audit", "all"):
        run_reopen_audit(coll, rev_dir)

    cam_d = bpy.data.cameras.new("_AuditCam")
    cam_obj = bpy.data.objects.new("_AuditCam", cam_d)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    only_set = {x.strip() for x in args.only.split(",") if x.strip()}

    # 1. Matched Exterior & Aerial Views (neutral physical Cycles daylight AgX exposure=0.0, bg=0.16!)
    if args.mode in ("ext", "all"):
        gp = add_ground_plane(scene)
        setup_cycles(scene, 1100, 740, args.samples, exposure=0.0)
        ext_views = [
            ("match_north_5th_front.png",    (0.6, 17.5, 2.2),   (0.6, 1.5, 4.2),   36.0, 36.0, 210.0),
            ("match_north_entry_close.png",  (3.8, 11.2, 2.0),   (3.8, 4.4, 2.5),   38.0, 36.0, 210.0),
            ("match_nw_waldron_5th.png",     (-14.5, 14.2, 2.5), (-0.5, 1.2, 4.0),  34.0, 36.0, 225.0),
            ("match_west_waldron_ramp.png",  (-17.5, -3.5, 2.4), (-2.0, -0.5, 3.6), 34.0, 38.0, 255.0),
            ("match_south_rear_gable.png",   (0.5, -17.8, 2.8),  (0.5, -1.5, 4.2),  34.0, 36.0, 35.0),
            ("match_east_garden_gable.png",  (17.5, 1.2, 2.6),   (2.0, 0.2, 4.0),   34.0, 36.0, 125.0),
        ]
        for fname, eye, tgt, lens, elev, rot in ext_views:
            if only_set and fname not in only_set:
                continue
            setup_sky_world(scene, sun_elev_deg=elev, sun_rot_deg=rot, strength=0.16)
            render_cam(scene, cam_obj, eye, tgt, ext_dir / fname, lens=lens)
        if not only_set or "match_aerial_roof.png" in only_set:
            setup_sky_world(scene, sun_elev_deg=55.0, sun_rot_deg=35.0, strength=0.16)
            render_cam(scene, cam_obj, (0.0, -0.2, 26.0), (0.0, -0.2, 3.0), ext_dir / "match_aerial_roof.png", ortho_scale=17.5)
        bpy.data.objects.remove(gp, do_unlink=True)

    # 2. 100%-Native-Lit Eye-Level Interior Views (matched to all 7 official Purdue interior photos + IT Lab & Bath!)
    if args.mode in ("int", "all"):
        setup_cycles(scene, 960, 640, args.samples, exposure=0.35)
        setup_sky_world(scene, sun_elev_deg=36.0, sun_rot_deg=210.0, strength=0.16)
        int_views = [
            ("int_f1_sunroom_frontdesk.png", (-4.55, -1.85, 2.02), (-4.55, 2.40, 1.75), 20.0),
            ("int_f1_main_lounge.png",       (0.15, 3.85, 2.08),   (0.15, -0.30, 1.68), 19.0),
            ("int_f1_dining_south_bay.png",  (-1.25, -0.78, 2.05), (-1.25, -3.70, 1.65), 20.0),
            ("int_f1_dining_east_door.png",  (-2.55, -2.05, 2.02), (0.95, -1.95, 1.70), 21.0),
            ("int_f1_kitchen.png",           (3.75, -0.95, 2.05),  (2.40, -4.25, 1.65), 20.0),
            ("int_f1_entry_stairs.png",      (4.85, 3.65, 2.05),   (3.55, 0.20, 2.25),  21.0),
            ("int_f2_gallery_nook.png",      (2.45, 0.22, 4.82),   (-0.90, 0.22, 4.68), 21.0),
            ("int_f2_conference_room.png",   (-2.35, 3.65, 4.88),  (0.65, 2.10, 4.45),  20.0),
            ("int_f2_it_computer_lab.png",   (-2.40, -0.95, 4.85), (0.65, -3.10, 4.38), 20.0),
            ("int_f2_restroom.png",          (4.92, -0.42, 4.82),  (5.12, 0.82, 4.48),  19.0),
        ]
        for fname, eye, tgt, lens in int_views:
            if only_set and fname not in only_set:
                continue
            render_cam(scene, cam_obj, eye, tgt, int_dir / fname, lens=lens)

    # 3. Orthographic Floor-Plan Cutaways
    if args.mode in ("cut", "all"):
        render_cutaways(scene, cam_obj, coll, int_dir, max(16, args.samples - 4))


if __name__ == "__main__":
    main()
