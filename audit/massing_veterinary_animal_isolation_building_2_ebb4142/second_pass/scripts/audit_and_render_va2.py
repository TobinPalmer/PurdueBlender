"""
Independent Fresh-Open Auditor & 24-View Cycles CPU Renderer for
Veterinary Animal Isolation Building 2 (VA2, Rank 155, massing_veterinary_animal_isolation_building_2_ebb4142).

Checks:
  1. Scene / Collection / Root / Asset-local contract + 0 cameras/fonts/strays/external libs
  2. Packed textures (9/9 packed RGBA images, 0 missing)
  3. Native invisible Cycles lighting (0 visible_camera/glossy/transmission area lights)
  4. Strict 2D-clipped intra+inter-object coplanar/near-coplanar SAT (<= 6.0 mm, >= 0.004 m^2)
  5. Exterior glazing visibility raycast (probe_dist = 0.45 m, 0 blocked glazing)
  6. 24 Cycles CPU views (10 exterior, 12 interior across 1F & 2F interstitial, 2 cutaway floor plans)
"""
import bpy
import bmesh
import math
import os
import sys
import json
import hashlib
import argparse
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_veterinary_animal_isolation_building_2_ebb4142"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
BLEND_PATH = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")
OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/r03")

THETA = -0.02208793
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uvz(u, v, z):
    return Vector((u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z))


# ---------------------------------------------------------------------------
# STRICT 2D-CLIPPED INTRA + INTER-OBJECT COPLANAR / NEAR-COPLANAR SAT CHECK
# ---------------------------------------------------------------------------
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
    if not out:
        return []
    for i in range(len(clip)):
        a = clip[i]
        b = clip[(i + 1) % len(clip)]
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


def _poly_area_2d(pts):
    n = len(pts)
    if n < 3:
        return 0.0
    a = 0.0
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        a += x0 * y1 - x1 * y0
    return abs(a) * 0.5


def run_strict_sat(col, dist_tol=0.006, area_min=0.004):
    """Exact 2D Sutherland-Hodgman coplanar overlap test across ALL polygons (intra + inter object)."""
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
            # Canonical normal direction for spatial bucketing
            cn = n.copy()
            if (cn.x < -1e-5) or (abs(cn.x) <= 1e-5 and cn.y < -1e-5) or (abs(cn.x) <= 1e-5 and abs(cn.y) <= 1e-5 and cn.z < 0):
                cn = -cn
            d = cn.dot(c)
            bmin = Vector((min(v.x for v in pts), min(v.y for v in pts), min(v.z for v in pts)))
            bmax = Vector((max(v.x for v in pts), max(v.y for v in pts), max(v.z for v in pts)))
            mat_name = me.materials[p.material_index].name if (0 <= p.material_index < len(me.materials) and me.materials[p.material_index]) else "NONE"
            faces.append((ob.name, pi, mat_name, n, cn, d, pts, bmin, bmax))

    # Bucket by quantized canonical normal (2 deg grid) and plane offset
    buckets = {}
    for idx, f in enumerate(faces):
        cn = f[4]
        key = (round(cn.x * 30), round(cn.y * 30), round(cn.z * 30))
        buckets.setdefault(key, []).append(idx)

    inter_hits = []
    intra_hits = []
    for key, idxs in buckets.items():
        if len(idxs) < 2:
            continue
        # Sort by plane offset d for fast sweep-line within parallel normal bucket
        idxs.sort(key=lambda i: faces[i][5])
        m = len(idxs)
        for ii in range(m):
            ia = idxs[ii]
            oa, pia, ma, na, cna, da, ptsa, amin, amax = faces[ia]
            for jj in range(ii + 1, m):
                ib = idxs[jj]
                ob, pib, mb, nb, cnb, db, ptsb, bmin, bmax = faces[ib]
                if db - da > dist_tol + 0.002:
                    break
                if na.dot(nb) < 0.996:
                    continue
                # Quick 3D AABB rejection
                if (amax.x + dist_tol < bmin.x or bmax.x + dist_tol < amin.x or
                        amax.y + dist_tol < bmin.y or bmax.y + dist_tol < amin.y or
                        amax.z + dist_tol < bmin.z or bmax.z + dist_tol < amin.z):
                    continue
                # Exact plane-to-plane distance check
                dist = abs(cna.dot(ptsb[0] - ptsa[0]))
                if dist > dist_tol:
                    continue
                # Project both polygons into 2D orthonormal frame on plane cna
                up = Vector((0, 0, 1)) if abs(cna.z) < 0.9 else Vector((1, 0, 0))
                u_ax = cna.cross(up).normalized()
                v_ax = cna.cross(u_ax).normalized()
                p2a = [(u_ax.dot(v), v_ax.dot(v)) for v in ptsa]
                p2b = [(u_ax.dot(v), v_ax.dot(v)) for v in ptsb]
                # Ensure CCW winding for clipping
                def ensure_ccw(poly):
                    s = sum(poly[k][0] * poly[(k + 1) % len(poly)][1] - poly[(k + 1) % len(poly)][0] * poly[k][1] for k in range(len(poly)))
                    return poly if s >= 0 else list(reversed(poly))
                clipped = _clip_poly_2d(ensure_ccw(p2a), ensure_ccw(p2b))
                ov_area = _poly_area_2d(clipped)
                if ov_area >= area_min:
                    ctr = 0.5 * (sum(ptsa, Vector((0, 0, 0))) / len(ptsa) + sum(ptsb, Vector((0, 0, 0))) / len(ptsb))
                    rec = {
                        "obj_a": oa, "mat_a": ma, "obj_b": ob, "mat_b": mb,
                        "dist_mm": round(dist * 1000.0, 2),
                        "area_m2": round(ov_area, 4),
                        "center": [round(ctr.x, 3), round(ctr.y, 3), round(ctr.z, 3)],
                    }
                    if oa == ob:
                        intra_hits.append(rec)
                    else:
                        inter_hits.append(rec)
    return inter_hits, intra_hits


# ---------------------------------------------------------------------------
# GLAZING VISIBILITY RAYCAST CHECK
# ---------------------------------------------------------------------------
def run_glazing_check(col, probe_dist=0.45):
    """Ensure every exterior glass face has unobstructed sightlines outside & inside."""
    # Build combined BVH of all opaque non-glass meshes
    bm_op = bmesh.new()
    for ob in col.all_objects:
        if ob.type != 'MESH' or "Glass" in ob.name:
            continue
        mw = ob.matrix_world
        me = ob.data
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

    total = 0
    blocked = []
    for ob in col.all_objects:
        if ob.type != 'MESH' or "Glass_Ext" not in ob.name:
            continue
        mw = ob.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = ob.data
        for pi, p in enumerate(me.polygons):
            total += 1
            c = mw @ p.center
            n = (nm @ p.normal).normalized()
            hit_out = bvh.ray_cast(c + n * 0.02, n, probe_dist)
            hit_in = bvh.ray_cast(c - n * 0.02, -n, probe_dist)
            if hit_out[0] is not None or hit_in[0] is not None:
                blocked.append({
                    "obj": ob.name, "poly": pi,
                    "center": [round(c.x, 3), round(c.y, 3), round(c.z, 3)],
                    "out_hit_m": round(hit_out[3], 3) if hit_out[0] else None,
                    "in_hit_m": round(hit_in[3], 3) if hit_in[0] else None,
                })
    return total, blocked


# ---------------------------------------------------------------------------
# CONTRACT AUDIT
# ---------------------------------------------------------------------------
def audit_blend():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    with open(BLEND_PATH, "rb") as f:
        sha256 = hashlib.sha256(f.read()).hexdigest()

    scene = bpy.context.scene
    col = bpy.data.collections.get(COL_NAME)
    root = bpy.data.objects.get(ROOT_NAME)

    cameras = [o.name for o in bpy.data.objects if o.type == 'CAMERA']
    fonts = [o.name for o in bpy.data.objects if o.type == 'FONT']
    col_objs = set(col.all_objects) if col else set()
    strays = [o.name for o in bpy.data.objects if o not in col_objs]
    ext_libs = [l.filepath for l in bpy.data.libraries]

    packed_imgs = []
    unpacked_imgs = []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        if img.packed_file is not None:
            packed_imgs.append(img.name)
        else:
            unpacked_imgs.append(img.name)

    lights = [o for o in col_objs if o.type == 'LIGHT']
    bad_lights = [
        o.name for o in lights
        if o.visible_camera or o.visible_glossy or o.visible_transmission
    ]

    # Bounding box in local space (exact GIS footprint check!)
    xs, ys, zs = [], [], []
    verts_tot = 0
    faces_tot = 0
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
        scene.name == SCENE_NAME
        and col is not None
        and root is not None
        and root.location.length < 1e-4
        and len(cameras) == 0
        and len(fonts) == 0
        and len(strays) == 0
        and len(ext_libs) == 0
        and len(unpacked_imgs) == 0
        and len(packed_imgs) >= 9
        and len(lights) >= 20
        and len(bad_lights) == 0
        and len(inter_sat) == 0
        and len(intra_sat) == 0
        and len(gl_blocked) == 0
    )

    res = {
        "asset_id": ASSET_ID,
        "sha256": sha256,
        "scene_name": scene.name,
        "collection_ok": col is not None,
        "root_ok": root is not None and root.location.length < 1e-4,
        "origin_xy_m": list(scene.get("origin_xy_m", [])),
        "mesh_count": sum(1 for o in col_objs if o.type == 'MESH'),
        "verts": verts_tot,
        "faces": faces_tot,
        "materials": len(bpy.data.materials),
        "packed_images": len(packed_imgs),
        "unpacked_images": unpacked_imgs,
        "lights_count": len(lights),
        "bad_visible_lights": bad_lights,
        "cameras": cameras,
        "fonts": fonts,
        "strays": strays,
        "external_libs": ext_libs,
        "bbox_x": [round(min(xs), 3), round(max(xs), 3)],
        "bbox_y": [round(min(ys), 3), round(max(ys), 3)],
        "bbox_z": [round(min(zs), 3), round(max(zs), 3)],
        "sat_inter_count": len(inter_sat),
        "sat_intra_count": len(intra_sat),
        "sat_inter_sample": inter_sat[:20],
        "sat_intra_sample": intra_sat[:20],
        "glazing_ext_total": gl_total,
        "glazing_blocked_count": len(gl_blocked),
        "glazing_blocked_sample": gl_blocked[:15],
        "PASS_ALL": pass_all,
    }
    os.makedirs(OUT_DIR, exist_ok=True)
    out_json = os.path.join(OUT_DIR, "fresh_open_check.json")
    with open(out_json, "w") as f:
        json.dump(res, f, indent=2)
    print(f"AUDIT: PASS_ALL={pass_all} | SAT inter={len(inter_sat)} intra={len(intra_sat)} | "
          f"Glazing blocked={len(gl_blocked)}/{gl_total} | Lights={len(lights)} (bad={len(bad_lights)}) | "
          f"Packed={len(packed_imgs)} | Strays={len(strays)}")
    if inter_sat:
        print("  INTER SAT SAMPLES:", inter_sat[:8])
    if intra_sat:
        print("  INTRA SAT SAMPLES:", intra_sat[:8])
    if gl_blocked:
        print("  GLAZING BLOCKED SAMPLES:", gl_blocked[:8])
    return res


# ---------------------------------------------------------------------------
# 24-VIEW CYCLES CPU RENDER SUITE (NEVER SAVED INTO .BLEND!)
# ---------------------------------------------------------------------------
def setup_render_env(samples=24, width=960, height=640):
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

    # Neutral Purdue daylight Nishita sky + clean grass/pavement context ground (temporary, never saved!)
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
    sky.sun_rotation = math.radians(135.0)
    if hasattr(sky, "air_density"):
        sky.air_density = 1.2
    if hasattr(sky, "dust_density"):
        sky.dust_density = 1.0
    bg.inputs["Strength"].default_value = 0.085
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = w

    # Subtle matte campus context ground plane strictly below building apron (Z = -0.15, wide horizon!)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=500.0)
    for v in bm.verts:
        v.co.z = -0.15
    me = bpy.data.meshes.new("Audit_Ground_Mesh")
    bm.to_mesh(me)
    bm.free()
    gm = bpy.data.materials.new("Audit_Ground_Mat")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.19, 0.11, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.94
    me.materials.append(gm)
    gob = bpy.data.objects.new("Audit_Ground", me)
    scene.collection.objects.link(gob)
    return gob


def make_camera(name, loc_uvz, tgt_uvz, lens=28.0, ortho_scale=None, topdown_landscape=False):
    cd = bpy.data.cameras.new(name + "_Data")
    if ortho_scale is not None:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho_scale
    else:
        cd.type = 'PERSP'
        cd.lens = lens
    cd.clip_start = 0.08
    cd.clip_end = 400.0
    co = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(co)
    p0 = uvz(*loc_uvz)
    p1 = uvz(*tgt_uvz)
    co.location = p0
    if topdown_landscape:
        # Align 38 m N-S building length horizontally across 960x640 widescreen frame (North -> right, East -> down)
        co.rotation_euler = (0.0, 0.0, THETA - math.pi * 0.5)
    else:
        direction = (p1 - p0).normalized()
        # Local -Z tracks target, local +Y points world UP -> 100% level architectural horizon!
        rot_q = direction.to_track_quat('-Z', 'Y')
        co.rotation_euler = rot_q.to_euler()
    return co


def render_all_views(samples=24, width=960, height=640):
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    gob = setup_render_env(samples=samples, width=width, height=height)
    rdir = os.path.join(OUT_DIR, "renders")
    os.makedirs(rdir, exist_ok=True)
    scene = bpy.context.scene

    # --- 10 EXTERIOR VIEWS ---
    ext_shots = [
        ("ext_01_se_hero", (24.0, -32.0, 9.5), (0.0, -2.0, 2.6), 34.0, None),
        ("ext_02_sw_hero", (-24.0, -32.0, 9.5), (0.0, -2.0, 2.6), 34.0, None),
        ("ext_03_nw_hero", (-24.0, 32.0, 10.5), (0.0, 2.0, 2.8), 34.0, None),
        ("ext_04_ne_hero", (24.0, 32.0, 10.5), (0.0, 2.0, 2.8), 34.0, None),
        ("ext_05_east_elev", (46.0, 0.0, 3.2), (0.0, 0.0, 2.8), 32.0, None),
        ("ext_06_west_elev", (-46.0, 0.0, 3.2), (0.0, 0.0, 2.8), 32.0, None),
        ("ext_07_south_entry_close", (3.6, -27.2, 2.4), (-1.2, -18.5, 2.0), 32.0, None),
        ("ext_08_north_receiving_close", (4.5, 27.2, 2.5), (1.0, 18.5, 2.1), 32.0, None),
        ("ext_09_east_entry_plaque_close", (13.4, -14.4, 2.1), (6.45, -14.2, 1.85), 34.0, None),
        ("ext_10_roof_ortho", (0.0, 0.0, 52.0), (0.0, 0.0, 5.2), 35.0, 44.0),
    ]

    for name, loc, tgt, lens, ortho in ext_shots:
        is_top = (ortho is not None)
        cam = make_camera(name, loc, tgt, lens=lens, ortho_scale=(46.0 if is_top else None), topdown_landscape=is_top)
        scene.camera = cam
        scene.render.filepath = os.path.join(rdir, f"{name}.png")
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)

    # --- 12 INTERIOR VIEWS (ALL 1F ROOMS + 2F WALKABLE INTERSTITIAL!) ---
    scene.view_settings.exposure = 0.0
    int_shots = [
        ("int_01_corridor_biosecurity", (0.0, -11.4, 1.55), (0.0, 6.0, 1.45), 22.0),
        ("int_02_south_vestibule_gowning", (-1.80, -13.15, 1.55), (-4.55, -17.35, 1.05), 18.0),
        ("int_03_shelter_restroom", (5.55, -16.25, 1.48), (2.40, -17.70, 0.95), 18.0),
        ("int_04_iso101_poultry", (-1.75, -11.8, 1.60), (-5.1, -8.8, 1.20), 20.0),
        ("int_05_iso102_rodent_ivc_bsc", (-1.75, -0.65, 1.60), (-4.6, -4.7, 1.15), 20.0),
        ("int_06_iso103_swine_pens", (-1.75, 0.95, 1.60), (-5.1, 4.4, 0.95), 20.0),
        ("int_07_iso104_vet_lab", (1.80, -7.0, 1.60), (4.4, -11.2, 1.15), 20.0),
        ("int_08_iso105_ruminant_pens", (1.80, -5.5, 1.60), (5.0, -1.8, 1.00), 20.0),
        ("int_09_iso106_autoclave_wash", (1.82, 4.30, 1.55), (4.85, 2.20, 1.22), 20.0),
        ("int_10_north_receiving_storage", (1.92, 17.25, 1.58), (-2.60, 13.85, 1.05), 18.0),
        ("int_11_clinician_bas_office", (1.85, 7.2, 1.55), (4.8, 10.6, 1.15), 20.0),
        ("int_12_l2_hvac_interstitial", (0.0, -14.8, 4.55), (0.0, 4.0, 4.30), 20.0),
    ]
    for name, loc, tgt, lens in int_shots:
        cam = make_camera(name, loc, tgt, lens=lens)
        scene.camera = cam
        scene.render.filepath = os.path.join(rdir, f"{name}.png")
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam, do_unlink=True)

    # --- 2 ORTHOGRAPHIC CUTAWAY FLOOR PLANS (1F Occupied & 2F Interstitial!) ---
    gob.hide_render = True
    scene.view_settings.exposure = 0.15

    def render_cutaway(name, z_cut):
        # Reload clean scene so destructive bisect on previous plan doesn't affect next
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
        g2 = setup_render_env(samples=samples, width=width, height=height)
        g2.hide_render = True
        sc = bpy.context.scene
        sc.view_settings.exposure = 0.15
        # Soft neutral studio background for crisp architectural plan readability
        bg = sc.world.node_tree.nodes.get("Background")
        for l in list(sc.world.node_tree.links):
            if l.to_node == bg:
                sc.world.node_tree.links.remove(l)
        bg.inputs["Color"].default_value = (0.18, 0.20, 0.22, 1.0)
        bg.inputs["Strength"].default_value = 0.85

        col = bpy.data.collections.get(COL_NAME)
        for o in list(col.all_objects):
            if o.type == 'LIGHT':
                if o.location.z > z_cut + 0.35:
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
                bm.to_mesh(o.data)
                bm.free()

        cam = make_camera(name, (0.0, 0.0, 42.0), (0.0, 0.0, z_cut - 1.5), ortho_scale=44.0, topdown_landscape=True)
        sc.camera = cam
        sc.render.filepath = os.path.join(rdir, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    render_cutaway("plan_01_l1_occupied", 2.95)
    render_cutaway("plan_02_l2_interstitial", 5.05)
    print(f"RENDERED ALL 24 VIEWS INTO {rdir}")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--audit-only", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--rev", type=str, default="r03")
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--width", type=int, default=960)
    ap.add_argument("--height", type=int, default=640)
    args = ap.parse_args(argv)

    global OUT_DIR
    OUT_DIR = os.path.abspath(f"audit/{ASSET_ID}/second_pass/{args.rev}")

    res = audit_blend()
    if args.render and not args.audit_only:
        render_all_views(samples=args.samples, width=args.width, height=args.height)
    if not res["PASS_ALL"] and args.audit_only:
        print("AUDIT HAS FINDINGS — INSPECT fresh_open_check.json")


if __name__ == "__main__":
    main()
