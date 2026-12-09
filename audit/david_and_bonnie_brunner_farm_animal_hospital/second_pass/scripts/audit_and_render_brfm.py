"""
Independent Fresh-Open Auditor & 26-View Cycles CPU Renderer for
Rank 175: David and Bonnie Brunner Farm Animal Hospital (BRFM).
"""
import bpy
import bmesh
import math
import os
import sys
import json
import hashlib
import argparse
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "david_and_bonnie_brunner_farm_animal_hospital"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
BLEND_PATH = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/r01")

THETA = -0.027625
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def W(u, v, z):
    return Vector((u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z))


def _clip_poly_2d(subject, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        ex, ey = b[0] - a[0], b[1] - a[1]
        denom = dx * ey - dy * ex
        if abs(denom) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * ey - (a[1] - p1[1]) * ex) / denom
        return (p1[0] + t * dx, p1[1] + t * dy)

    out = list(subject)
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp, out = out, []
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


def _poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    return abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))) * 0.5


def run_strict_sat(col, dist_tol=0.006, area_min=0.004):
    faces = []
    for ob in sorted(col.all_objects, key=lambda o: o.name):
        if ob.type != 'MESH' or ob.hide_render:
            continue
        mw = ob.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = ob.data
        verts_w = [mw @ v.co for v in me.vertices]
        for pi, p in enumerate(me.polygons):
            if p.area < area_min:
                continue
            n = (nm @ p.normal).normalized()
            pts = [verts_w[vi] for vi in p.vertices]
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            cn = n.copy()
            if (cn.x < -1e-5) or (abs(cn.x) <= 1e-5 and cn.y < -1e-5) or (abs(cn.x) <= 1e-5 and abs(cn.y) <= 1e-5 and cn.z < 0):
                cn = -cn
            d = cn.dot(c)
            bmin = Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts)))
            bmax = Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
            mat_name = me.materials[p.material_index].name if (0 <= p.material_index < len(me.materials) and me.materials[p.material_index]) else "NONE"
            faces.append((ob.name, pi, mat_name, n, cn, d, pts, bmin, bmax))

    buckets = {}
    for idx, f in enumerate(faces):
        cn = f[4]
        buckets.setdefault((round(cn.x * 30), round(cn.y * 30), round(cn.z * 30)), []).append(idx)

    inter_hits, intra_hits = [], []
    for idxs in buckets.values():
        if len(idxs) < 2:
            continue
        idxs.sort(key=lambda i: faces[i][5])
        for ii in range(len(idxs)):
            oa, pia, ma, na, cna, da, ptsa, amin, amax = faces[idxs[ii]]
            for jj in range(ii + 1, len(idxs)):
                ob, pib, mb, nb, cnb, db, ptsb, bmin, bmax = faces[idxs[jj]]
                if db - da > dist_tol + 0.002:
                    break
                if na.dot(nb) < 0.996:
                    continue
                if (amax.x + dist_tol < bmin.x or bmax.x + dist_tol < amin.x or
                        amax.y + dist_tol < bmin.y or bmax.y + dist_tol < amin.y or
                        amax.z + dist_tol < bmin.z or bmax.z + dist_tol < amin.z):
                    continue
                dist = abs(cna.dot(ptsb[0] - ptsa[0]))
                if dist > dist_tol:
                    continue
                up = Vector((0, 0, 1)) if abs(cna.z) < 0.9 else Vector((1, 0, 0))
                u_ax = cna.cross(up).normalized()
                v_ax = cna.cross(u_ax).normalized()
                p2a = [(u_ax.dot(v), v_ax.dot(v)) for v in ptsa]
                p2b = [(u_ax.dot(v), v_ax.dot(v)) for v in ptsb]

                def ccw(poly):
                    s = sum(poly[k][0] * poly[(k + 1) % len(poly)][1] - poly[(k + 1) % len(poly)][0] * poly[k][1] for k in range(len(poly)))
                    return poly if s >= 0 else list(reversed(poly))

                ov = _poly_area_2d(_clip_poly_2d(ccw(p2a), ccw(p2b)))
                if ov >= area_min:
                    ctr = 0.5 * (sum(ptsa, Vector((0, 0, 0))) / len(ptsa) + sum(ptsb, Vector((0, 0, 0))) / len(ptsb))
                    lu = ctr.x * COS_T + ctr.y * SIN_T
                    lv = -ctr.x * SIN_T + ctr.y * COS_T
                    rec = {"obj_a": oa, "mat_a": ma, "obj_b": ob, "mat_b": mb,
                           "dist_mm": round(dist * 1000.0, 2), "area_m2": round(ov, 4),
                           "local_uvz": [round(lu, 3), round(lv, 3), round(ctr.z, 3)]}
                    (intra_hits if oa == ob else inter_hits).append(rec)
    return inter_hits, intra_hits


def run_glazing_check(col, probe_dist=0.45):
    bm_op = bmesh.new()
    for ob in col.all_objects:
        if ob.type != 'MESH' or "Glass" in ob.name:
            continue
        mw, me = ob.matrix_world, ob.data
        vs = [bm_op.verts.new(mw @ v.co) for v in me.vertices]
        for p in me.polygons:
            mat = me.materials[p.material_index] if (0 <= p.material_index < len(me.materials)) else None
            if mat and "Glass" in mat.name:
                continue
            try:
                bm_op.faces.new([vs[vi] for vi in p.vertices])
            except ValueError:
                pass
    bmesh.ops.triangulate(bm_op, faces=bm_op.faces)
    bvh = BVHTree.FromBMesh(bm_op)
    bm_op.free()

    total, blocked = 0, []
    for ob in col.all_objects:
        if ob.type != 'MESH' or "Glass_Ext" not in ob.name:
            continue
        mw, me = ob.matrix_world, ob.data
        nm = mw.to_3x3().inverted_safe().transposed()
        for pi, p in enumerate(me.polygons):
            total += 1
            c = mw @ p.center
            n = (nm @ p.normal).normalized()
            ho = bvh.ray_cast(c + n * 0.02, n, probe_dist)
            hi = bvh.ray_cast(c - n * 0.02, -n, probe_dist)
            if ho[0] is not None or hi[0] is not None:
                lu = c.x * COS_T + c.y * SIN_T
                lv = -c.x * SIN_T + c.y * COS_T
                blocked.append({"obj": ob.name, "poly": pi, "local_uvz": [round(lu, 3), round(lv, 3), round(c.z, 3)],
                                "out_hit_m": round(ho[3], 3) if ho[0] else None, "in_hit_m": round(hi[3], 3) if hi[0] else None})
    return total, blocked


def audit_blend():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sha256 = hashlib.sha256(open(BLEND_PATH, "rb").read()).hexdigest()
    scene = bpy.context.scene
    col = bpy.data.collections.get(COL_NAME)
    root = bpy.data.objects.get(ROOT_NAME)
    cameras = [o.name for o in bpy.data.objects if o.type == 'CAMERA']
    fonts = [o.name for o in bpy.data.objects if o.type == 'FONT']
    col_objs = set(col.all_objects) if col else set()
    strays = [o.name for o in bpy.data.objects if o not in col_objs]
    ext_libs = [l.filepath for l in bpy.data.libraries]
    packed_imgs = [i.name for i in bpy.data.images if i.name not in ("Render Result", "Viewer Node") and i.packed_file is not None]
    unpacked_imgs = [i.name for i in bpy.data.images if i.name not in ("Render Result", "Viewer Node") and i.packed_file is None]
    lights = [o for o in col_objs if o.type == 'LIGHT']
    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission or o.visible_shadow]

    xs, ys, zs, verts_tot, faces_tot = [], [], [], 0, 0
    for o in col_objs:
        if o.type == 'MESH':
            verts_tot += len(o.data.vertices)
            faces_tot += len(o.data.polygons)
            mw = o.matrix_world
            for c in o.bound_box:
                p = mw @ Vector(c)
                xs.append(p.x); ys.append(p.y); zs.append(p.z)

    inter_sat, intra_sat = run_strict_sat(col)
    gl_total, gl_blocked = run_glazing_check(col)
    pass_all = (
        scene.name == SCENE_NAME and col is not None and root is not None and root.location.length < 1e-4
        and len(cameras) == 0 and len(fonts) == 0 and len(strays) == 0 and len(ext_libs) == 0
        and len(unpacked_imgs) == 0 and len(packed_imgs) >= 19
        and len(lights) >= 45 and len(bad_lights) == 0
        and len(inter_sat) == 0 and len(intra_sat) == 0 and len(gl_blocked) == 0
    )
    res = {
        "asset_id": ASSET_ID, "sha256": sha256, "scene_name": scene.name,
        "collection_ok": col is not None, "root_ok": root is not None and root.location.length < 1e-4,
        "local_coordinates": bool(scene.get("local_coordinates", False)),
        "placement_origin_xy_m": list(scene.get("placement_origin_xy_m", [])),
        "mesh_count": sum(1 for o in col_objs if o.type == 'MESH'),
        "verts": verts_tot, "faces": faces_tot, "materials": len(bpy.data.materials),
        "packed_images": len(packed_imgs), "unpacked_images": unpacked_imgs,
        "lights_count": len(lights), "bad_visible_lights": bad_lights,
        "cameras": cameras, "fonts": fonts, "strays": strays, "external_libs": ext_libs,
        "bbox_x": [round(min(xs), 3), round(max(xs), 3)],
        "bbox_y": [round(min(ys), 3), round(max(ys), 3)],
        "bbox_z": [round(min(zs), 3), round(max(zs), 3)],
        "sat_inter_count": len(inter_sat), "sat_intra_count": len(intra_sat),
        "sat_inter_sample": inter_sat[:20], "sat_intra_sample": intra_sat[:20],
        "glazing_ext_total": gl_total, "glazing_blocked_count": len(gl_blocked),
        "glazing_blocked_sample": gl_blocked[:20], "PASS_ALL": pass_all,
    }
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "fresh_open_check.json"), "w") as f:
        json.dump(res, f, indent=2)
    print(f"AUDIT: PASS_ALL={pass_all} | SAT inter={len(inter_sat)} intra={len(intra_sat)} | "
          f"Glazing blocked={len(gl_blocked)}/{gl_total} | Lights={len(lights)} (bad={len(bad_lights)}) | "
          f"Packed={len(packed_imgs)} | Strays={len(strays)} | "
          f"LocalX={res['bbox_x']} LocalY={res['bbox_y']} LocalZ={res['bbox_z']}")
    if inter_sat:
        print("  INTER SAT:", inter_sat[:10])
    if intra_sat:
        print("  INTRA SAT:", intra_sat[:10])
    if gl_blocked:
        print("  GLAZING BLOCKED:", gl_blocked[:10])
    return res


def setup_render_env(samples=24, width=960, height=640, sun_rot_deg=225.0):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Base Contrast'
    except Exception:
        pass
    scene.view_settings.exposure = 0.0

    w = bpy.data.worlds.new("Audit_Daylight")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky.sky_type = 'MULTIPLE_SCATTERING'
    except Exception:
        sky.sky_type = 'NISHITA'
    sky.sun_disc = True
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(sun_rot_deg)
    bg.inputs["Strength"].default_value = 0.095
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = w

    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=2600.0)
    for v in bm.verts:
        v.co.z = -0.15
    me = bpy.data.meshes.new("Audit_Ground_Mesh")
    bm.to_mesh(me); bm.free()
    gm = bpy.data.materials.new("Audit_Ground_Mat")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.20, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    me.materials.append(gm)
    gob = bpy.data.objects.new("Audit_Ground", me)
    scene.collection.objects.link(gob)
    return gob


def make_camera(name, loc_uvz, tgt_uvz, lens=28.0, ortho_scale=None, topdown_north_up=False):
    cd = bpy.data.cameras.new(name + "_Data")
    if ortho_scale is not None:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho_scale
    else:
        cd.type = 'PERSP'; cd.lens = lens
    cd.clip_start = 0.08; cd.clip_end = 500.0
    co = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(co)
    p0, p1 = W(*loc_uvz), W(*tgt_uvz)
    co.location = p0
    if topdown_north_up:
        co.rotation_euler = (0.0, 0.0, THETA)
    else:
        co.rotation_euler = (p1 - p0).normalized().to_track_quat('-Z', 'Y').to_euler()
    return co


def render_views(part="all", samples=24, width=960, height=640, only=None):
    only_set = set(only.split(",")) if only else None
    rdir = os.path.join(OUT_DIR, "renders")
    os.makedirs(rdir, exist_ok=True)

    if part in ("all", "ext"):
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        setup_render_env(samples=samples, width=width, height=height, sun_rot_deg=215.0)
        scene = bpy.context.scene
        ext_shots = [
            ("ext_01_nw_hero_photo_match", (-34.0, 39.0, 2.6), (-14.0, 20.0, 2.8), 28.0, None),
            ("ext_02_nw_oblique", (-64.0, 62.0, 20.0), (0.0, 1.0, 3.5), 32.0, None),
            ("ext_03_ne_oblique", (66.0, 62.0, 20.0), (2.0, 1.0, 3.5), 32.0, None),
            ("ext_04_se_oblique", (66.0, -60.0, 20.0), (2.0, -1.0, 3.5), 32.0, None),
            ("ext_05_sw_oblique", (-64.0, -60.0, 20.0), (-2.0, -1.0, 3.5), 32.0, None),
            ("ext_06_north_elev", (0.0, 96.0, 4.5), (0.0, 20.0, 3.5), 34.0, None),
            ("ext_07_south_elev", (0.0, -96.0, 4.5), (0.0, -20.0, 3.2), 34.0, None),
            ("ext_08_west_elev", (-96.0, 0.0, 4.5), (-25.0, 0.0, 3.2), 34.0, None),
            ("ext_09_east_elev", (96.0, 0.0, 4.5), (25.0, 0.0, 3.5), 34.0, None),
            ("ext_10_entrance_d_close", (-21.0, 29.5, 2.2), (-8.5, 23.6, 2.0), 30.0, None),
            ("ext_11_roof_ortho", (0.0, 1.0, 88.0), (0.0, 1.0, 5.0), 35.0, 82.0),
        ]
        if only_set:
            ext_shots = [s for s in ext_shots if s[0] in only_set]
        for name, loc, tgt, lens, ortho in ext_shots:
            is_top = (ortho is not None)
            scene.render.resolution_x = 840 if is_top else width
            scene.render.resolution_y = 840 if is_top else height
            cam = make_camera(name, loc, tgt, lens=lens, ortho_scale=ortho, topdown_north_up=is_top)
            scene.camera = cam
            scene.render.filepath = os.path.join(rdir, f"{name}.png")
            bpy.ops.render.render(write_still=True)
            bpy.data.objects.remove(cam, do_unlink=True)
        print(f"FINISHED EXTERIOR RENDERS ({len(ext_shots)} views)")

    if part in ("all", "int", "int_a", "int_b"):
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        setup_render_env(samples=samples, width=width, height=height, sun_rot_deg=215.0)
        scene = bpy.context.scene
        int_shots = [
            ("int_01_reception_lobby", (-5.4, 22.4, 1.55), (-1.0, 18.0, 1.45), 19.0),
            ("int_02_conference_107", (8.8, 24.4, 1.55), (4.2, 20.8, 1.25), 20.0),
            ("int_03_clinician_office_109", (14.6, 24.4, 1.55), (10.4, 20.8, 1.20), 20.0),
            ("int_04_ada_restroom_113", (17.2, 17.8, 1.52), (18.6, 20.6, 1.10), 18.0),
            ("int_05_corridor_north_1h03", (-14.0, 15.88, 1.58), (12.0, 15.88, 1.45), 22.0),
            ("int_06_drive_through_1h11", (-27.2, -16.5, 1.75), (-26.8, 14.0, 1.65), 20.0),
            ("int_07_chute_crowding_tub", (-19.5, -9.8, 1.85), (-15.5, -1.5, 1.25), 19.0),
            ("int_08_isolation_130b", (-16.2, 3.8, 1.65), (-10.8, 6.2, 1.25), 19.0),
            ("int_09_small_farm_187_pens", (-7.6, 7.6, 1.60), (1.8, 7.2, 1.25), 19.0),
            ("int_10_cattle_squeeze_chute", (-7.8, -5.6, 1.72), (-1.6, -1.6, 1.35), 20.0),
            ("int_11_cattle_tilt_table", (5.6, -7.2, 1.68), (5.6, -1.2, 1.40), 19.0),
            ("int_12_surgery_suite_120", (13.8, 2.2, 1.68), (21.2, 8.6, 1.40), 19.0),
            ("int_13_cattle_stalls_1h07", (-13.8, -21.2, 1.68), (12.0, -19.6, 1.45), 20.0),
        ]
        if only_set:
            int_shots = [s for s in int_shots if s[0] in only_set]
        elif part == "int_a":
            int_shots = int_shots[:7]
        elif part == "int_b":
            int_shots = int_shots[7:]
        for name, loc, tgt, lens in int_shots:
            cam = make_camera(name, loc, tgt, lens=lens)
            scene.camera = cam
            scene.render.filepath = os.path.join(rdir, f"{name}.png")
            bpy.ops.render.render(write_still=True)
            bpy.data.objects.remove(cam, do_unlink=True)
        print(f"FINISHED INTERIOR RENDERS ({part}: {len(int_shots)} views)")

    if part in ("all", "plan"):
        def render_cutaway(name, z_cut, center_uv, ortho_s, rx=900, ry=800):
            bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
            g2 = setup_render_env(samples=samples, width=rx, height=ry)
            g2.hide_render = True
            sc = bpy.context.scene
            sc.view_settings.exposure = 0.15
            bg = sc.world.node_tree.nodes.get("Background")
            for l in list(sc.world.node_tree.links):
                if l.to_node == bg:
                    sc.world.node_tree.links.remove(l)
            bg.inputs["Color"].default_value = (0.18, 0.20, 0.22, 1.0)
            bg.inputs["Strength"].default_value = 0.90
            col = bpy.data.collections.get(COL_NAME)
            for o in list(col.all_objects):
                if o.type == 'LIGHT':
                    if o.location.z > z_cut + 1.35:
                        o.hide_render = True
                    continue
                if o.type != 'MESH':
                    continue
                mw = o.matrix_world
                zs_o = [(mw @ Vector(c)).z for c in o.bound_box]
                if min(zs_o) >= z_cut:
                    o.hide_render = True
                    continue
                if max(zs_o) > z_cut:
                    bm = bmesh.new()
                    bm.from_mesh(o.data)
                    bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
                    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
                    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True)
                    bmesh.ops.transform(bm, matrix=mw.inverted_safe(), verts=bm.verts)
                    bm.to_mesh(o.data); bm.free()
            cam = make_camera(name, (center_uv[0], center_uv[1], 72.0), (center_uv[0], center_uv[1], z_cut - 1.5),
                              ortho_scale=ortho_s, topdown_north_up=True)
            sc.camera = cam
            sc.render.filepath = os.path.join(rdir, f"{name}.png")
            bpy.ops.render.render(write_still=True)

        render_cutaway("plan_01_full_floor", 3.05, (0.0, 1.0), 76.0, rx=920, ry=800)
        render_cutaway("plan_02_clinical_detail", 3.05, (4.0, 2.0), 48.0, rx=920, ry=800)
        print("FINISHED CUTAWAY FLOOR PLANS (2 views)")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", default="r01")
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--part", default="all", choices=["all", "ext", "int", "int_a", "int_b", "plan"])
    ap.add_argument("--only", default=None)
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--width", type=int, default=960)
    ap.add_argument("--height", type=int, default=640)
    args = ap.parse_args(argv)
    global OUT_DIR
    OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/{args.rev}")

    if args.audit_only or args.part == "all":
        audit_blend()
        if args.audit_only:
            return
    if args.render:
        render_views(part=args.part, samples=args.samples, width=args.width, height=args.height, only=args.only)


if __name__ == "__main__":
    main()
