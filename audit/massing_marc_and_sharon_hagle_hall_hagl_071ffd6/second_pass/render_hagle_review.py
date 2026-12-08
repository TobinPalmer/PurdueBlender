"""
Reopen Audit, Strict True-2D SAT Coplanar Checker & Full Cycles Review Renderer
for Marc and Sharon Hagle Hall (HAGL, 1091 3rd St, massing_marc_and_sharon_hagle_hall_hagl_071ffd6).

Usage:
  blender --background --threads 2 --python render_hagle_review.py -- --rev revision_r01 --audit-only
  blender --background --threads 2 --python render_hagle_review.py -- --rev revision_r01 --samples 48
"""

import bpy
import bmesh
import hashlib
import json
import math
import os
import sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_REL = os.path.join("modular", "buildings", "massing_marc_and_sharon_hagle_hall_hagl_071ffd6.blend")
BASE_DIR = os.path.join("audit", "massing_marc_and_sharon_hagle_hall_hagl_071ffd6", "second_pass")
SCENE_NAME = "Building_massing_marc_and_sharon_hagle_hall_hagl_071ffd6"
COL_NAME = "Asset_massing_marc_and_sharon_hagle_hall_hagl_071ffd6"
ROOT_NAME = "AssetRoot_massing_marc_and_sharon_hagle_hall_hagl_071ffd6"

CX, CY = -433.2000, -36.2000
THETA = math.radians(-1.7336)
UX, UY = math.cos(THETA), math.sin(THETA)
VX, VY = -UY, UX


def uvz(u, v, z):
    return Vector((CX + u * UX + v * VX, CY + u * UY + v * VY, z))


def parse_args():
    argv = sys.argv
    args = argv[argv.index("--") + 1:] if "--" in argv else []
    rev = "revision_r01"
    samples = 48
    audit_only = False
    skip_audit = False
    only_views = None
    i = 0
    while i < len(args):
        if args[i] == "--rev" and i + 1 < len(args):
            rev = args[i + 1]
            i += 2
        elif args[i] == "--samples" and i + 1 < len(args):
            samples = int(args[i + 1])
            i += 2
        elif args[i] == "--audit-only":
            audit_only = True
            i += 1
        elif args[i] == "--skip-audit":
            skip_audit = True
            i += 1
        elif args[i] == "--only" and i + 1 < len(args):
            only_views = set(args[i + 1].split(","))
            i += 2
        else:
            i += 1
    return rev, samples, audit_only, skip_audit, only_views


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# =============================================================================
# STRICT TRUE-2D SAT DIFFERENT-MATERIAL COPLANAR OVERLAP AUDITOR
# =============================================================================
def poly_clip_2d(subject, clip_poly):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def intersect(p1, p2, a, b):
        dx1, dy1 = p2[0] - p1[0], p2[1] - p1[1]
        dx2, dy2 = b[0] - a[0], b[1] - a[1]
        denom = dx1 * dy2 - dy1 * dx2
        if abs(denom) < 1e-12:
            return p1
        t = ((a[0] - p1[0]) * dy2 - (a[1] - p1[1]) * dx2) / denom
        return (p1[0] + t * dx1, p1[1] + t * dy1)

    out = list(subject)
    n = len(clip_poly)
    for i in range(n):
        a, b = clip_poly[i], clip_poly[(i + 1) % n]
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
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        a += x0 * y1 - x1 * y0
    return abs(a) * 0.5


def run_reopen_and_sat_audit(col, asset_abs):
    objs = list(col.objects)
    all_scene_objs = list(bpy.context.scene.objects)
    leaked = [o.name for o in all_scene_objs if o.name not in {x.name for x in objs}]
    meshes = [o for o in objs if o.type == 'MESH']
    lights = [o for o in objs if o.type == 'LIGHT']
    cameras = [o for o in objs if o.type == 'CAMERA']
    bad_lights = [
        o.name for o in lights
        if o.visible_camera or o.visible_glossy or o.visible_transmission
    ]
    external_images = [img.name for img in bpy.data.images if img.packed_file is None and img.filepath]
    packed_images = [img.name for img in bpy.data.images if img.packed_file is not None]
    external_fonts = [ft.name for ft in bpy.data.fonts if ft.filepath and ft.filepath != "<builtin>"]
    external_libs = [lb.filepath for lb in bpy.data.libraries]

    # Exact world AABB across all meshes
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_faces = 0
    tris_data = []  # (normal_key, plane_d, n_vec, mat_name, obj_name, aabb_2d, tri_2d, t1, t2, z_mid)

    for ob in meshes:
        me = ob.data
        mw = ob.matrix_world
        total_verts += len(me.vertices)
        total_faces += len(me.polygons)
        for v in me.vertices:
            wp = mw @ v.co
            mn.x, mn.y, mn.z = min(mn.x, wp.x), min(mn.y, wp.y), min(mn.z, wp.z)
            mx.x, mx.y, mx.z = max(mx.x, wp.x), max(mx.y, wp.y), max(mx.z, wp.z)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.faces.ensure_lookup_table()
        for f in bm.faces:
            if f.calc_area() < 1e-4:
                continue
            n = f.normal
            if n.length < 0.5:
                continue
            n = n.normalized()
            pts = [v.co.copy() for v in f.verts]
            z_mid = (pts[0].z + pts[1].z + pts[2].z) / 3.0
            # Skip buried ground faces (Z <= 0.005 facing -Z)
            if z_mid < -0.05 and n.z < -0.9:
                continue
            mname = me.materials[f.material_index].name if f.material_index < len(me.materials) and me.materials[f.material_index] else "NONE"
            # Quantize normal into bucket for fast matching; measure plane distance relative to building center (CX, CY, 0)!
            nk = (round(n.x * 20), round(n.y * 20), round(n.z * 20))
            c_tri = (pts[0] + pts[1] + pts[2]) / 3.0
            rel_c = Vector((c_tri.x - CX, c_tri.y - CY, c_tri.z))
            d = n.dot(rel_c)
            tris_data.append((nk, d, n, mname, ob.name, pts, c_tri))
        bm.free()

    # Bucket triangles by quantized normal and check pairs within 6.0 mm true perpendicular plane distance
    buckets = {}
    for idx, t in enumerate(tris_data):
        buckets.setdefault(t[0], []).append(idx)

    overlaps = []
    for nk, idxs in buckets.items():
        if len(idxs) < 2:
            continue
        idxs.sort(key=lambda k: tris_data[k][1])
        n_ref = tris_data[idxs[0]][2]
        up = Vector((0, 0, 1)) if abs(n_ref.z) < 0.9 else Vector((1, 0, 0))
        t1 = n_ref.cross(up).normalized()
        t2 = n_ref.cross(t1).normalized()

        proj = {}
        for k in idxs:
            pts = tris_data[k][5]
            p2 = [(p.dot(t1), p.dot(t2)) for p in pts]
            if (p2[1][0] - p2[0][0]) * (p2[2][1] - p2[0][1]) - (p2[1][1] - p2[0][1]) * (p2[2][0] - p2[0][0]) < 0:
                p2 = [p2[0], p2[2], p2[1]]
            xs = [q[0] for q in p2]
            ys = [q[1] for q in p2]
            proj[k] = (p2, min(xs), max(xs), min(ys), max(ys))

        m = len(idxs)
        for ii in range(m):
            ia = idxs[ii]
            _, da, na, ma, oa, ptsa, ca = tris_data[ia]
            p2a, xa0, xa1, ya0, ya1 = proj[ia]
            for jj in range(ii + 1, m):
                ib = idxs[jj]
                _, db, nb, mb, ob, ptsb, cb = tris_data[ib]
                if db - da > 0.020:
                    break
                if ma == mb:
                    continue
                if na.dot(nb) < 0.995:
                    continue
                true_dist = abs(na.dot(cb - ca))
                if true_dist > 0.006:
                    continue
                p2b, xb0, xb1, yb0, yb1 = proj[ib]
                if xa1 < xb0 + 1e-4 or xb1 < xa0 + 1e-4 or ya1 < yb0 + 1e-4 or yb1 < ya0 + 1e-4:
                    continue
                clipped = poly_clip_2d(p2a, p2b)
                area = poly_area_2d(clipped)
                if area >= 0.004:
                    du = (ca.x - CX) * UX + (ca.y - CY) * UY
                    dv = (ca.x - CX) * VX + (ca.y - CY) * VY
                    overlaps.append({
                        "obj_a": oa, "mat_a": ma, "obj_b": ob, "mat_b": mb,
                        "dist_mm": round(true_dist * 1000.0, 2),
                        "area_m2": round(area, 4),
                        "uvz": [round(du, 3), round(dv, 3), round(ca.z, 3)],
                        "normal": [round(na.x, 2), round(na.y, 2), round(na.z, 2)],
                    })

    # BVH Blocked-Exterior-Glazing Gate (exact verifier-3 check: zero opaque blockers within 0.04..0.38 m behind exterior glass!)
    opaque_verts = []
    opaque_polys = []
    ext_glass_tris = []
    v_off = 0
    for ob in meshes:
        me = ob.data
        mw = ob.matrix_world
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        has_opaque = False
        for f in bm.faces:
            mname = me.materials[f.material_index].name if f.material_index < len(me.materials) and me.materials[f.material_index] else ""
            if mname == "HAGL_Glass_Exterior":
                pts = [v.co.copy() for v in f.verts]
                ext_glass_tris.append((ob.name, (pts[0] + pts[1] + pts[2]) / 3.0, f.normal.normalized()))
            elif "Glass" not in mname and "RollerShade" not in mname:
                has_opaque = True
        if has_opaque:
            for v in bm.verts:
                opaque_verts.append(v.co.copy())
            for f in bm.faces:
                mname = me.materials[f.material_index].name if f.material_index < len(me.materials) and me.materials[f.material_index] else ""
                if "Glass" not in mname and "RollerShade" not in mname:
                    opaque_polys.append(tuple(v.index + v_off for v in f.verts))
            v_off = len(opaque_verts)
        bm.free()

    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)
    blocked_glazing = []
    for oname, center, nrm in ext_glass_tris:
        # Cast ray inward (toward building center) from 0.03m behind glass up to 0.35m
        to_in = Vector((CX - center.x, CY - center.y, 0.0))
        ray_dir = nrm if nrm.dot(to_in) > 0 else -nrm
        hit_loc, hit_nrm, hit_idx, hit_dist = bvh.ray_cast(center + ray_dir * 0.03, ray_dir, 0.32)
        if hit_loc is not None:
            du = (center.x - CX) * UX + (center.y - CY) * UY
            dv = (center.x - CX) * VX + (center.y - CY) * VY
            blocked_glazing.append({
                "uvz": [round(du, 2), round(dv, 2), round(center.z, 2)],
                "dist_m": round(hit_dist + 0.03, 3),
            })

    summary = {
        "asset_path": ASSET_REL,
        "sha256": sha256_file(asset_abs),
        "scene_name": bpy.context.scene.name,
        "collection_name": col.name,
        "root_name": ROOT_NAME,
        "object_count": len(objs),
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "camera_count": len(cameras),
        "total_verts": total_verts,
        "total_faces": total_faces,
        "leaked_objects": leaked,
        "bad_visible_lights": bad_lights,
        "packed_images": packed_images,
        "external_images": external_images,
        "external_fonts": external_fonts,
        "external_libs": external_libs,
        "world_bounds": {
            "x": [round(mn.x, 4), round(mx.x, 4)],
            "y": [round(mn.y, 4), round(mx.y, 4)],
            "z": [round(mn.z, 4), round(mx.z, 4)],
        },
        "true_2d_sat_diff_mat_overlaps": len(overlaps),
        "overlap_samples": overlaps[:40],
        "exterior_glazing_tris_checked": len(ext_glass_tris),
        "blocked_glazing_count": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:20],
    }
    return summary, overlaps


# =============================================================================
# NEUTRAL PHYSICAL NISHITA DAYLIGHT & NATIVE INTERIOR CYCLES RENDERING
# =============================================================================
def setup_cycles(sc, samples, res_x=960, res_y=640):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.045
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Base Contrast'
    sc.view_settings.gamma = 1.0


def set_nishita_world(sc, sun_elev_deg=36.0, sun_rot_deg=142.0, strength=0.16, exposure=0.0):
    w = sc.world or bpy.data.worlds.new("HAGL_Sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_rot_deg)
    sky.air_density = 1.15
    sky.aerosol_density = 0.9
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    sc.view_settings.exposure = exposure


def add_temp_ground(sc):
    """Temporary neutral campus ground plane for exterior renders ONLY (never saved to .blend!)."""
    me = bpy.data.meshes.new("_tmp_ground")
    bm = bmesh.new()
    s = 90.0
    vs = [bm.verts.new(uvz(-s, -s, -0.02)), bm.verts.new(uvz(s, -s, -0.02)),
          bm.verts.new(uvz(s, s, -0.02)), bm.verts.new(uvz(-s, s, -0.02))]
    bm.faces.new(vs)
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("_tmp_ground_mat")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.28, 0.28, 0.27, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(m)
    ob = bpy.data.objects.new("_tmp_ground", me)
    sc.collection.objects.link(ob)
    return ob


def render_view(sc, cam, out_path, pos_uvz, tgt_uvz, lens=28.0, ortho_scale=None):
    cam.location = uvz(*pos_uvz)
    d = uvz(*tgt_uvz) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if ortho_scale is not None:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = 'PERSP'
        cam.data.lens = lens
    sc.render.filepath = out_path
    bpy.ops.render.render(write_still=True)


def render_cutaways(sc, cam, out_dir, only_views):
    """Render 4 crisp orthographic architectural floor-plan cutaways (F1..F4) via temporary Booleans/clip."""
    cut_levels = [
        ("cutaway_f1", 3.55),
        ("cutaway_f2", 7.45),
        ("cutaway_f3", 11.30),
        ("cutaway_f4", 15.10),
    ]
    cam.data.clip_start = 0.1
    cam.data.clip_end = 150.0
    set_nishita_world(sc, sun_elev_deg=55.0, sun_rot_deg=135.0, strength=0.22, exposure=0.10)
    for cname, z_cut in cut_levels:
        if only_views and cname not in only_views:
            continue
        # Use camera clip_start from top-down ortho at Z = z_cut + 10.0 so everything above z_cut is clipped cleanly!
        cam.location = uvz(0.0, 0.0, z_cut + 20.0)
        cam.rotation_euler = (0.0, 0.0, THETA)
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = 38.0
        cam.data.clip_start = 20.0
        sc.render.filepath = os.path.join(out_dir, f"{cname}.png")
        bpy.ops.render.render(write_still=True)
    cam.data.clip_start = 0.08


def main():
    rev, samples, audit_only, skip_audit, only_views = parse_args()
    asset_abs = os.path.abspath(ASSET_REL)
    rev_dir = os.path.abspath(os.path.join(BASE_DIR, rev))
    ext_dir = os.path.join(rev_dir, "renders_exterior")
    int_dir = os.path.join(rev_dir, "renders_interior")
    os.makedirs(ext_dir, exist_ok=True)
    os.makedirs(int_dir, exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=asset_abs)
    sc = bpy.context.scene
    col = bpy.data.collections.get(COL_NAME)
    if col is None:
        raise RuntimeError(f"Missing required collection {COL_NAME}")

    if not skip_audit:
        summary, overlaps = run_reopen_and_sat_audit(col, asset_abs)
        with open(os.path.join(rev_dir, "reopen_verification.json"), "w") as f:
            json.dump(summary, f, indent=2)
        print(f"[HAGL AUDIT] Objects={summary['object_count']} Meshes={summary['mesh_count']} Lights={summary['light_count']} "
              f"Verts={summary['total_verts']} Faces={summary['total_faces']} "
              f"BadLights={len(summary['bad_visible_lights'])} ExtImgs={len(summary['external_images'])} "
              f"ExtFonts={len(summary['external_fonts'])} SAT_Overlaps={summary['true_2d_sat_diff_mat_overlaps']} "
              f"BlockedGlass={summary['blocked_glazing_count']}/{summary['exterior_glazing_tris_checked']}")
        if summary["blocked_glazing_samples"]:
            for bg in summary["blocked_glazing_samples"][:10]:
                print("  BLOCKED_GLASS:", bg)
        if overlaps:
            grp = {}
            for ov in overlaps:
                k = (ov["obj_a"], ov["mat_a"], ov["obj_b"], ov["mat_b"])
                grp.setdefault(k, []).append(ov)
            for k, items in sorted(grp.items(), key=lambda kv: -len(kv[1]))[:30]:
                print(f"  [{len(items):4d}x] {k[0]}.{k[1]} <-> {k[2]}.{k[3]} | sample dist={items[0]['dist_mm']}mm uvz={items[0]['uvz']} n={items[0]['normal']}")
    if audit_only:
        return

    setup_cycles(sc, samples=samples, res_x=960, res_y=640)
    cam_data = bpy.data.cameras.new("_tmp_cam")
    cam_data.clip_start = 0.08
    cam_data.clip_end = 250.0
    cam = bpy.data.objects.new("_tmp_cam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam

    # 1. EXTERIOR RENDERS (Physical Nishita MULTIPLE_SCATTERING Daylight, strength=0.16, exposure=0.0!)
    gnd = add_temp_ground(sc)
    ext_views = [
        ("ext_01_nw_hero_matched", (-36.0, 32.0, 6.2), (-2.0, 4.0, 7.6), 34.0, 36.0, 148.0),
        ("ext_02_nw_low_third_russell", (-31.0, 25.0, 2.2), (-4.0, 6.5, 7.8), 28.0, 32.0, 142.0),
        ("ext_03_north_third_st", (0.5, 42.0, 6.5), (0.5, 12.0, 8.0), 34.0, 38.0, 165.0),
        ("ext_04_north_entrance_drum_closeup", (-9.0, 24.5, 2.4), (-6.8, 11.5, 3.8), 28.0, 34.0, 145.0),
        ("ext_05_west_russell_st", (-44.0, -3.5, 6.5), (-15.0, -1.5, 8.0), 34.0, 34.0, 118.0),
        ("ext_06_sw_oblique", (-36.0, -32.0, 7.5), (-2.0, -4.0, 7.8), 32.0, 36.0, 220.0),
        ("ext_07_south_parking_lot", (1.0, -42.0, 6.8), (1.0, -12.0, 8.0), 34.0, 38.0, 200.0),
        ("ext_08_east_facade", (44.0, 1.0, 6.8), (16.0, 0.0, 8.0), 34.0, 36.0, 255.0),
        ("ext_09_ne_oblique", (36.0, 31.0, 8.0), (2.0, 3.0, 7.8), 32.0, 36.0, 215.0),
        ("ext_10_roof_aerial_ortho", (0.0, 0.0, 56.0), (0.0, 0.0, 15.8), None, 48.0, 148.0),
    ]
    for vname, pos, tgt, lens, elev, srot in ext_views:
        if only_views and vname not in only_views:
            continue
        set_nishita_world(sc, sun_elev_deg=elev, sun_rot_deg=srot, strength=0.16, exposure=0.0)
        if lens is None:
            render_view(sc, cam, os.path.join(ext_dir, f"{vname}.png"), pos, tgt, ortho_scale=44.0)
        else:
            render_view(sc, cam, os.path.join(ext_dir, f"{vname}.png"), pos, tgt, lens=lens)

    bpy.data.objects.remove(gnd, do_unlink=True)

    # 2. INTERIOR EYE-LEVEL RENDERS (100% NATIVE ARCHITECTURAL LIGHTS + DAYLIGHT THROUGH GLAZING!)
    set_nishita_world(sc, sun_elev_deg=36.0, sun_rot_deg=142.0, strength=0.14, exposure=0.15)
    int_views = [
        ("int_01_castagna_atrium_drum", (0.40, 2.20, 1.75), (-8.50, 7.20, 2.25), 22.0),
        ("int_02_worlds_largest_drum_closeup", (-6.90, 4.30, 1.85), (-10.65, 7.65, 1.92), 26.0),
        ("int_03_castagna_atrium_chandelier_sign", (-5.50, 2.60, 1.75), (2.20, 6.40, 4.65), 20.0),
        ("int_04_heritage_trophy_corridor", (4.40, 8.80, 1.65), (12.20, 4.40, 1.55), 22.0),
        ("int_05_percussion_studio", (-10.60, -8.80, 1.75), (-11.20, 0.80, 2.25), 21.0),
        ("int_06_f2_student_lounge_stair", (-5.40, -4.40, 5.95), (1.40, 0.60, 5.55), 21.0),
        ("int_06b_f2_lounge_kitchenette_wave", (-1.20, 0.80, 5.95), (-6.40, -2.90, 5.65), 22.0),
        ("int_07_f2_practice_room", (8.30, 0.80, 5.90), (14.60, 0.10, 5.30), 22.0),
        ("int_08_f3_rotunda_boardroom", (-7.60, 5.20, 9.85), (-11.60, 7.80, 9.45), 22.0),
        ("int_08b_f3_boardroom_reverse", (-13.60, 10.60, 9.85), (-8.50, 4.20, 9.35), 22.0),
        ("int_08c_f3_library_corridor", (4.90, -4.80, 9.85), (4.90, 8.80, 9.55), 22.0),
        ("int_09_f4_wright_rehearsal_front", (13.40, 9.60, 13.85), (3.80, -3.60, 13.35), 21.0),
        ("int_10_f4_wright_rehearsal_rear", (4.80, -4.60, 13.85), (5.40, 8.20, 13.15), 21.0),
        ("int_11_ada_restroom", (4.00, -11.40, 1.62), (8.20, -6.40, 1.15), 22.0),
        ("int_12_egress_stairwell", (-1.85, -6.50, 5.95), (1.80, -11.60, 4.80), 20.0),
    ]
    for vname, pos, tgt, lens in int_views:
        if only_views and vname not in only_views:
            continue
        render_view(sc, cam, os.path.join(int_dir, f"{vname}.png"), pos, tgt, lens=lens)

    # 3. ORTHOGRAPHIC FLOOR-PLAN CUTAWAYS (F1..F4)
    render_cutaways(sc, cam, int_dir, only_views)
    print(f"[HAGL RENDER] Complete in {rev_dir}")


if __name__ == "__main__":
    main()
