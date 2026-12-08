"""Reopened hygiene, ultra-strict exact 2D-clipped SAT audit (<=5mm / >=0.0004 m2),
blocked glazing check, and neutral-daylight + 100%-native interior Cycles renderer for BCC.
"""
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
from mathutils.bvhtree import BVHTree

BUILDING_ID = "black_cultural_center"
ASSET_PATH = "modular/buildings/black_cultural_center.blend"
COLL_NAME = "Asset_black_cultural_center"
SCENE_NAME = "Scene"
THETA = -0.017151
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def to_local(u: float, v: float, z: float) -> Vector:
    return Vector((u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z))


def _poly_area_2d(poly):
    n = len(poly)
    if n < 3:
        return 0.0
    return 0.5 * abs(sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)))


def _clip_poly_2d(subj, clip):
    out = list(subj)
    for i in range(len(clip)):
        if not out:
            return []
        cp1, cp2 = clip[i], clip[(i + 1) % len(clip)]
        ex, ey = cp2[0] - cp1[0], cp2[1] - cp1[1]
        inp = out
        out = []
        s = inp[-1]

        def inside(p):
            return ex * (p[1] - cp1[1]) - ey * (p[0] - cp1[0]) >= -1e-7

        def inter(a, b):
            dx, dy = b[0] - a[0], b[1] - a[1]
            den = ex * dy - ey * dx
            if abs(den) < 1e-12:
                return b
            t = (ex * (cp1[1] - a[1]) - ey * (cp1[0] - a[0])) / den
            return (a[0] + t * dx, a[1] + t * dy)

        for e in inp:
            if inside(e):
                if not inside(s):
                    out.append(inter(s, e))
                out.append(e)
            elif inside(s):
                out.append(inter(s, e))
            s = e
    return out


def run_audit(out_dir: str) -> dict:
    abs_blend = os.path.abspath(ASSET_PATH)
    bpy.ops.wm.open_mainfile(filepath=abs_blend)
    sha = hashlib.sha256(Path(abs_blend).read_bytes()).hexdigest()

    coll = bpy.data.collections.get(COLL_NAME)
    if coll is None:
        raise RuntimeError(f"Missing collection {COLL_NAME}")
    coll_objs = set(coll.all_objects)
    leaked = [o.name for o in bpy.data.objects if o not in coll_objs]
    lights = [o for o in coll_objs if o.type == "LIGHT"]
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

    faces = []
    glass_faces = []
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    for obj in coll_objs:
        if obj.type != "MESH":
            continue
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
            bb = (min(v.x for v in ws), max(v.x for v in ws),
                  min(v.y for v in ws), max(v.y for v in ws),
                  min(v.z for v in ws), max(v.z for v in ws))
            rec = (obj.name, mname, n, c, ws, bb, poly.area)
            faces.append(rec)
            if "glass" in mname.lower() and poly.area > 0.08:
                glass_faces.append(rec)

    buckets: dict[tuple[int, int, int, int], list[int]] = {}
    for idx, (_, mname, n, c, _, _, farea) in enumerate(faces):
        if farea < 0.0045:
            continue
        nx, ny, nz = int(round(n.x * 20)), int(round(n.y * 20)), int(round(n.z * 20))
        d_bin = int(math.floor(n.dot(c) / 0.006))
        for off in (-1, 0, 1):
            buckets.setdefault((nx, ny, nz, d_bin + off), []).append(idx)

    seen = set()
    overlaps = []
    same_overlaps = []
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
                if pair in seen:
                    continue
                seen.add(pair)
                ob, mb, nb, cb, wb, bbb, _ = faces[ib]
                if na.dot(nb) < 0.995:
                    continue
                if (bba[1] < bbb[0] - 0.005 or bbb[1] < bba[0] - 0.005 or
                        bba[3] < bbb[2] - 0.005 or bbb[3] < bba[2] - 0.005 or
                        bba[5] < bbb[4] - 0.005 or bbb[5] < bba[4] - 0.005):
                    continue
                pdist = abs((cb - ca).dot(na))
                if pdist > 0.005:
                    continue
                if abs(ca.z) < 0.015 and abs(cb.z) < 0.015 and abs(na.z) > 0.9:
                    continue
                ref = Vector((1, 0, 0)) if abs(na.x) < 0.8 else Vector((0, 1, 0))
                u_ax = na.cross(ref).normalized()
                v_ax = na.cross(u_ax).normalized()
                pa = [((p - ca).dot(u_ax), (p - ca).dot(v_ax)) for p in wa]
                pb = [((p - ca).dot(u_ax), (p - ca).dot(v_ax)) for p in wb]

                def _ccw(pts):
                    s = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
                    return pts if s >= 0 else list(reversed(pts))

                area = _poly_area_2d(_clip_poly_2d(_ccw(pa), _ccw(pb)))
                if ma != mb and area >= 0.0004:
                    overlaps.append({
                        "mat_a": ma, "mat_b": mb, "obj_a": oa, "obj_b": ob,
                        "center_a": [round(x, 3) for x in ca],
                        "center_b": [round(x, 3) for x in cb],
                        "plane_dist": round(pdist, 5),
                        "overlap_area_m2": round(area, 5),
                    })
                elif ma == mb and area >= 0.005:
                    same_overlaps.append({
                        "mat": ma, "obj_a": oa, "obj_b": ob,
                        "center_a": [round(x, 3) for x in ca],
                        "center_b": [round(x, 3) for x in cb],
                        "plane_dist": round(pdist, 5),
                        "overlap_area_m2": round(area, 5),
                    })

    # Blocked glazing check
    bm_solid = bmesh.new()
    for _, mname, _, _, ws, _, _ in faces:
        if "glass" in mname.lower():
            continue
        bvs = [bm_solid.verts.new(p) for p in ws]
        try:
            bm_solid.faces.new(bvs)
        except ValueError:
            pass
    bvh = BVHTree.FromBMesh(bm_solid)
    bm_solid.free()

    blocked = []
    for _, mname, n, c, ws, _, _ in glass_faces:
        ref = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
        t1 = n.cross(ref).normalized()
        t2 = n.cross(t1).normalized()
        u_vals = [(p - c).dot(t1) for p in ws]
        v_vals = [(p - c).dot(t2) for p in ws]
        hu = 0.5 * (max(u_vals) - min(u_vals))
        hv = 0.5 * (max(v_vals) - min(v_vals))
        blk = 0
        for su in (-0.28, 0.28):
            for sv in (-0.28, 0.28):
                sp = c + t1 * (su * hu) + t2 * (sv * hv)
                hp = bvh.ray_cast(sp + n * 0.03, n, 0.30)
                hm = bvh.ray_cast(sp - n * 0.03, -n, 0.30)
                if hp[0] is not None and hm[0] is not None:
                    blk += 1
        if blk >= 3:
            blocked.append({"center": [round(x, 3) for x in c], "blocked_quads": blk})

    rep = {
        "sha256": sha,
        "scene": bpy.context.scene.name,
        "collection": COLL_NAME,
        "objects_in_collection": len(coll_objs),
        "lights": len(lights),
        "bad_visible_lights": bad_lights,
        "leaked_objects": leaked,
        "packed_images": sum(1 for img in bpy.data.images if img.packed_file is not None),
        "external_libs": len(bpy.data.libraries),
        "bounds_local_min": [round(x, 4) for x in mn],
        "bounds_local_max": [round(x, 4) for x in mx],
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "total_faces": len(faces),
        "diff_mat_coplanar_overlaps": len(overlaps),
        "same_mat_coplanar_overlaps": len(same_overlaps),
        "overlap_samples": overlaps[:20],
        "same_overlap_samples": same_overlaps[:20],
        "glass_faces_checked": len(glass_faces),
        "blocked_glass_count": len(blocked),
        "blocked_glass_samples": blocked[:10],
    }
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "self_audit.json"), "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=2)
    print("SELF_AUDIT:", json.dumps({k: v for k, v in rep.items() if not k.endswith("_samples")}))
    if overlaps:
        print("OVERLAP_SAMPLES:", json.dumps(overlaps[:12], indent=2))
    if blocked:
        print("BLOCKED_GLASS:", json.dumps(blocked[:10], indent=2))
    return rep


def _setup_cycles(samples: int, w: int = 960, h: int = 640, bg_strength: float = 0.16,
                  sun_elev_deg: float = 38.0, sun_rot_deg: float = 148.0):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Base Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0
    world = bpy.data.worlds.new("ReviewWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = bg_strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_rot_deg)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def _add_ground():
    bpy.ops.mesh.primitive_plane_add(size=180.0, location=(0.0, 0.0, -0.02))
    gp = bpy.context.active_object
    m = bpy.data.materials.new("GroundLawn")
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.28, 0.30, 0.25, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    gp.data.materials.append(m)


def _render_cam(loc: Vector, target: Vector, out_path: str, lens: float = 28.0, ortho_scale: float | None = None):
    scene = bpy.context.scene
    cd = bpy.data.cameras.new("Cam")
    if ortho_scale is not None:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho_scale
    else:
        cd.lens = lens
    co = bpy.data.objects.new("Cam", cd)
    scene.collection.objects.link(co)
    co.location = loc
    d = target - loc
    co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    scene.camera = co
    scene.render.filepath = os.path.abspath(out_path)
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co, do_unlink=True)
    bpy.data.cameras.remove(cd, do_unlink=True)


def render_ext(out_dir: str, samples: int, only: set[str] | None):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET_PATH))
    _setup_cycles(samples, 960, 640, bg_strength=0.16, sun_elev_deg=38.0, sun_rot_deg=148.0)
    _add_ground()
    rdir = os.path.join(out_dir, "renders_matched")
    os.makedirs(rdir, exist_ok=True)
    views = [
        ("match_se_rotunda_hero.png",  to_local(22.0, -32.0, 4.2),  to_local(4.0, -8.0, 4.8),  30.0, None),
        ("match_south_portal_close.png",to_local(4.2, -23.5, 2.2),  to_local(4.2, -10.0, 3.6), 30.0, None),
        ("match_south_west_wing.png",  to_local(-10.0, -30.0, 3.2), to_local(-5.0, -13.0, 4.4),32.0, None),
        ("match_sw_west_oblique.png",  to_local(-33.0, -24.0, 4.2), to_local(-12.0, -4.0, 4.6),32.0, None),
        ("match_east_russell_mid.png", to_local(34.0, 3.5, 3.8),    to_local(14.0, 3.5, 4.6),  30.0, None),
        ("match_ne_north_rear.png",    to_local(24.0, 29.0, 4.4),   to_local(4.0, 10.0, 4.6),  32.0, None),
        ("match_nw_oblique.png",       to_local(-30.0, 28.0, 4.6),  to_local(-6.0, 6.0, 4.6),  32.0, None),
        ("match_aerial_roof.png",      to_local(0.0, -0.5, 58.0),   to_local(0.0, 0.0, 4.0),   35.0, 44.0),
    ]
    for fn, loc, tgt, lens, osc in views:
        if only and fn not in only:
            continue
        _render_cam(loc, tgt, os.path.join(rdir, fn), lens=lens, ortho_scale=osc)


def render_int(out_dir: str, samples: int, only: set[str] | None):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET_PATH))
    _setup_cycles(samples, 960, 640, bg_strength=0.14, sun_elev_deg=38.0, sun_rot_deg=148.0)
    rdir = os.path.join(out_dir, "renders_interior")
    os.makedirs(rdir, exist_ok=True)
    views = [
        ("int_f1_octagonal_lobby.png",      to_local(3.85, -8.80, 1.75),   to_local(3.85, 0.50, 4.20),    22.0),
        ("int_f1_rotunda_gallery.png",      to_local(5.60, -4.40, 1.70),   to_local(11.40, -10.10, 2.05), 22.0),
        ("int_f1_multipurpose_hall.png",    to_local(9.00, 1.50, 2.10),    to_local(13.80, 10.20, 2.60),  22.0),
        ("int_f1_formal_lounge.png",        to_local(-2.20, -12.00, 1.65), to_local(-9.00, -7.80, 1.55),  22.0),
        ("int_f1_restroom.png",             to_local(-5.40, 8.85, 1.60),   to_local(-3.20, 12.20, 1.35),  22.0),
        ("int_f1_nw_rehearsal_studio.png",  to_local(-14.80, 1.60, 1.80),  to_local(-9.80, 9.80, 1.55),   22.0),
        ("int_f1_central_west_gallery.png", to_local(-0.80, 0.20, 1.70),   to_local(-5.60, 5.40, 1.55),   22.0),
        ("int_f1_west_stairwell.png",       to_local(-13.80, -4.90, 1.65), to_local(-16.50, -3.20, 2.10), 20.0),
        ("int_f2_mezzanine_balcony.png",    to_local(3.85, -8.20, 6.10),   to_local(3.85, 1.00, 6.20),    22.0),
        ("int_f2_mezzanine_study.png",      to_local(0.30, 0.60, 6.10),    to_local(-4.20, 5.20, 5.50),   22.0),
        ("int_f2_rotunda_reading.png",      to_local(7.60, -6.20, 6.10),   to_local(11.60, -10.20, 5.95), 22.0),
        ("int_f2_bcc_library.png",          to_local(-2.20, -6.00, 6.15),  to_local(-11.80, -10.40, 5.75),22.0),
        ("int_f2_computer_lab.png",         to_local(-7.00, 12.20, 6.15),  to_local(-13.20, 4.50, 5.55),  22.0),
        ("int_f2_west_stair_top.png",       to_local(-13.80, -2.10, 6.00), to_local(-16.40, -4.40, 4.80), 20.0),
    ]
    for fn, loc, tgt, lens in views:
        if only and fn not in only:
            continue
        _render_cam(loc, tgt, os.path.join(rdir, fn), lens=lens)


def render_cut(out_dir: str, samples: int):
    rdir = os.path.join(out_dir, "renders_interior")
    os.makedirs(rdir, exist_ok=True)
    for fn, z_cut in (("cutaway_f1.png", 3.35), ("cutaway_f2.png", 7.45)):
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET_PATH))
        _setup_cycles(samples, 1100, 920, bg_strength=0.16, sun_elev_deg=55.0, sun_rot_deg=140.0)
        cap_mat = bpy.data.materials.new("CutCap")
        cap_mat.use_nodes = True
        cap_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.04, 0.04, 0.05, 1.0)
        for obj in list(bpy.data.objects):
            if obj.type != "MESH":
                continue
            mw = obj.matrix_world
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
            ret = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                         plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
            cut_edges = [g for g in ret["geom_cut"] if isinstance(g, bmesh.types.BMEdge)]
            if cut_edges:
                cap_idx = len(obj.data.materials)
                obj.data.materials.append(cap_mat)
                res_cap = bmesh.ops.edgenet_fill(bm, edges=cut_edges)
                for f in res_cap.get("faces", []):
                    f.material_index = cap_idx
            bmesh.ops.transform(bm, matrix=mw.inverted(), verts=bm.verts)
            bm.to_mesh(obj.data)
            bm.free()
            obj.data.update()
        _render_cam(to_local(0.0, -0.5, 48.0), to_local(0.0, 0.0, z_cut - 1.5),
                    os.path.join(rdir, fn), ortho_scale=42.0)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--mode", choices=["audit", "ext", "int", "cut"], default="audit")
    ap.add_argument("--samples", type=int, default=20)
    ap.add_argument("--only", default="")
    args = ap.parse_args(argv)
    out_dir = f"audit/{BUILDING_ID}/second_pass/revision_{args.rev}"
    only = {s.strip() for s in args.only.split(",") if s.strip()} if args.only else None
    if args.mode == "audit":
        run_audit(out_dir)
    elif args.mode == "ext":
        render_ext(out_dir, args.samples, only)
    elif args.mode == "int":
        render_int(out_dir, args.samples, only)
    elif args.mode == "cut":
        render_cut(out_dir, args.samples)


if __name__ == "__main__":
    main()
