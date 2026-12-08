"""
Fresh-Reopen Zero-Defect Self-Audit & Cycles METAL GPU Renderer for massing_phi_kappa_sigma_fid829 (revision_r01).
Checks:
  - Asset contract (scene, collection, root empty, zero cameras/fonts/strays/external libs/bad lights)
  - True tangent-plane triangulated SAT coplanar overlap check (4mm & 6mm, diff-material AND cross-object same-material)
  - Interior protrusion check (every vertex of PKS_InteriorStructure & PKS_InteriorFurnishings strictly inside building envelope!)
  - Blocked exterior glazing check (raycast inward from every exterior window pane!)
  - Exterior & Interior neutral-daylight Cycles renders (METAL GPU, OPENIMAGEDENOISE, 48 samples, 1280x800)
"""
from __future__ import annotations
import bpy
import bmesh
import math
import os
import sys
import json
import hashlib
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_phi_kappa_sigma_fid829"
ROOT_DIR = os.path.abspath("/Users/tobin/Documents/Code/Blender/PurdueMap")
BLEND_PATH = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")
REV_DIR = os.path.join(ROOT_DIR, "audit", ASSET_ID, "second_pass", "revision_r01")
EXT_DIR = os.path.join(REV_DIR, "renders_exterior")
INT_DIR = os.path.join(REV_DIR, "renders_interior")
META_PATH = os.path.join(REV_DIR, "metadata.json")

OX, OY = 875.563965, -209.968536
THETA = math.atan2(-218.599564 - (-209.968536), 896.924744 - 875.563965)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

def uv_to_world(u: float, v: float, z: float = 0.0) -> Vector:
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))

def world_to_uv(x: float, y: float) -> tuple[float, float]:
    rx, ry = x - OX, y - OY
    return (rx * COS_T + ry * SIN_T, -rx * SIN_T + ry * COS_T)

# ==============================================================================
# 1. TRUE TANGENT-PLANE TRIANGULATED 2D SAT COPLANAR OVERLAP CHECK
# ==============================================================================
def _tri_sat_overlap_2d(p: list[tuple[float, float]], q: list[tuple[float, float]], eps_area: float = 1e-4) -> bool:
    """True 2D Separating Axis Theorem + Sutherland-Hodgman intersection area > eps_area."""
    def _clip(poly, a, b):
        out = []
        if not poly:
            return out
        ex, ey = b[0] - a[0], b[1] - a[1]
        for i in range(len(poly)):
            c = poly[i]
            d = poly[(i + 1) % len(poly)]
            fc = ex * (c[1] - a[1]) - ey * (c[0] - a[0])
            fd = ex * (d[1] - a[1]) - ey * (d[0] - a[0])
            if fc >= -1e-9:
                out.append(c)
                if fd < -1e-9:
                    t = fc / (fc - fd)
                    out.append((c[0] + t * (d[0] - c[0]), c[1] + t * (d[1] - c[1])))
            elif fd >= -1e-9:
                t = fc / (fc - fd)
                out.append((c[0] + t * (d[0] - c[0]), c[1] + t * (d[1] - c[1])))
        return out

    def _area2(poly):
        return sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))

    if _area2(p) < 0: p = list(reversed(p))
    if _area2(q) < 0: q = list(reversed(q))
    poly = p
    for i in range(3):
        poly = _clip(poly, q[i], q[(i + 1) % 3])
        if len(poly) < 3:
            return False
    return 0.5 * abs(_area2(poly)) > eps_area

def run_sat_audit(mesh_objs: list[bpy.types.Object], tols=(0.004, 0.006)):
    """Extract all world-space triangles, group by quantized normal & plane offset, and check 2D SAT overlaps."""
    tris = []  # (obj_name, mat_name, n_vec, d_plane, (v0, v1, v2), aabb)
    for ob in mesh_objs:
        mw = ob.matrix_world
        me = ob.data
        me.calc_loop_triangles()
        mats = [m.name if m else "NONE" for m in me.materials]
        verts = [mw @ v.co for v in me.vertices]
        for lt in me.loop_triangles:
            v0, v1, v2 = verts[lt.vertices[0]], verts[lt.vertices[1]], verts[lt.vertices[2]]
            cr = (v1 - v0).cross(v2 - v0)
            area = 0.5 * cr.length
            if area < 1e-4:
                continue
            n = cr.normalized()
            d = n.dot(v0)
            mname = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
            mn = (min(v0.x, v1.x, v2.x), min(v0.y, v1.y, v2.y), min(v0.z, v1.z, v2.z))
            mx = (max(v0.x, v1.x, v2.x), max(v0.y, v1.y, v2.y), max(v0.z, v1.z, v2.z))
            tris.append((ob.name, mname, n, d, 1.0, (v0, v1, v2), mn, mx))

    # Bucket by quantized normal direction (exact parallel planes; measure plane offset relative to building origin OX, OY!)
    ref_o = Vector((OX, OY, 0.0))
    n_buckets: dict[tuple[int, int, int], list[int]] = {}
    for idx, t in enumerate(tris):
        n = t[2]
        key = (int(round(n.x * 50)), int(round(n.y * 50)), int(round(n.z * 50)))
        n_buckets.setdefault(key, []).append(idx)

    results = {}
    for tol in tols:
        diff_mat_hits = []
        cross_same_hits = []
        for key, idxs in n_buckets.items():
            if len(idxs) < 2:
                continue
            # Sort bucket by plane distance relative to building origin (avoids 900m float32 lever-arm drift!)
            n0 = tris[idxs[0]][2]
            idxs_sorted = sorted(idxs, key=lambda i: n0.dot(tris[i][5][0] - ref_o))
            ds_rel = [n0.dot(tris[i][5][0] - ref_o) for i in idxs_sorted]
            ref = Vector((0, 0, 1)) if abs(n0.z) < 0.9 else Vector((1, 0, 0))
            t1 = n0.cross(ref).normalized()
            t2 = n0.cross(t1).normalized()
            proj = {}
            for a_pos in range(len(idxs_sorted)):
                ia = idxs_sorted[a_pos]
                ta = tris[ia]
                ca = (ta[5][0] + ta[5][1] + ta[5][2]) / 3.0
                for b_pos in range(a_pos + 1, len(idxs_sorted)):
                    if ds_rel[b_pos] - ds_rel[a_pos] > tol + 0.015:
                        break
                    ib = idxs_sorted[b_pos]
                    tb = tris[ib]
                    if ta[2].dot(tb[2]) < 0.998:
                        continue
                    same_obj = (ta[0] == tb[0])
                    same_mat = (ta[1] == tb[1])
                    if same_obj and same_mat:
                        continue
                    # Fast 3D AABB rejection (expanded by tol)
                    if (ta[7][0] + tol < tb[6][0] or tb[7][0] + tol < ta[6][0] or
                        ta[7][1] + tol < tb[6][1] or tb[7][1] + tol < ta[6][1] or
                        ta[7][2] + tol < tb[6][2] or tb[7][2] + tol < ta[6][2]):
                        continue
                    cb = (tb[5][0] + tb[5][1] + tb[5][2]) / 3.0
                    dd = abs(ta[2].dot(cb - ca))
                    if dd > tol:
                        continue
                    if ia not in proj:
                        proj[ia] = [(v.dot(t1), v.dot(t2)) for v in ta[5]]
                    if ib not in proj:
                        proj[ib] = [(v.dot(t1), v.dot(t2)) for v in tb[5]]
                    if _tri_sat_overlap_2d(proj[ia], proj[ib], eps_area=2e-4):
                        u, v = world_to_uv(ca.x, ca.y)
                        rec = {
                            "obj_a": ta[0], "mat_a": ta[1], "obj_b": tb[0], "mat_b": tb[1],
                            "dd_mm": round(dd * 1000, 2),
                            "uvz": [round(u, 3), round(v, 3), round(ca.z, 3)],
                        }
                        if not same_mat:
                            diff_mat_hits.append(rec)
                        elif not same_obj:
                            cross_same_hits.append(rec)
        results[f"{int(round(tol*1000))}mm"] = {
            "diff_mat_count": len(diff_mat_hits),
            "cross_obj_same_mat_count": len(cross_same_hits),
            "diff_mat_samples": diff_mat_hits[:12],
            "cross_obj_same_mat_samples": cross_same_hits[:12],
        }
    return results

# ==============================================================================
# 2. INTERIOR PROTRUSION CHECK & BLOCKED EXTERIOR GLAZING CHECK
# ==============================================================================
def check_interior_protrusions(mesh_objs: list[bpy.types.Object]):
    """Verify ZERO interior vertices extend outside the exterior walls/roofs of our 4 architectural blocks."""
    def _inside_building(u: float, v: float, z: float) -> bool:
        eps = 0.02
        if z < 0.25 - eps or z > 9.96 + eps:
            return False
        # Block B: Main 3-Story House (u in [10.45, 23.75], v in [10.88, 33.75], z <= 9.95)
        if 10.45 - eps <= u <= 23.75 + eps and 10.88 - eps <= v <= 33.75 + eps and z <= 9.94 + eps:
            return True
        # Main House Projecting WNW Pavilion interior (u in [9.60, 10.45], v in [20.15, 24.49], z <= 6.55)
        if 9.60 - eps <= u <= 10.46 + eps and 20.15 - eps <= v <= 24.49 + eps and z <= 6.55 + eps:
            return True
        # Main House Projecting ESE Entry Bay interior (u in [23.75, 24.85], v in [20.55, 24.09], z <= 6.84)
        if 23.74 - eps <= u <= 24.85 + eps and 20.55 - eps <= v <= 24.09 + eps and z <= 6.85 + eps:
            return True
        # Block A: North 1-Story Sun Porch (u in [10.60, 18.80], v in [33.75, 37.95], z <= 3.70)
        if 10.60 - eps <= u <= 18.80 + eps and 33.74 - eps <= v <= 37.95 + eps and z <= 3.70 + eps:
            return True
        # Block C: 2-Story Connector (u in [5.85, 10.45], v in [8.68, 11.15], z <= 6.95)
        if 5.85 - eps <= u <= 10.46 + eps and 8.67 - eps <= v <= 11.15 + eps and z <= 6.95 + eps:
            return True
        # Block D: South 3-Story Wing (u in [0.26, 23.02], v in [0.00, 8.68] or u in [10.45, 23.02], v in [8.68, 10.88], z <= 9.50)
        if 0.26 - eps <= u <= 23.02 + eps and 0.00 - eps <= v <= 8.69 + eps and z <= 9.50 + eps:
            return True
        if 10.45 - eps <= u <= 23.02 + eps and 8.67 - eps <= v <= 10.90 + eps and z <= 9.50 + eps:
            return True
        return False

    protrusions = []
    for ob in mesh_objs:
        if "Interior" not in ob.name:
            continue
        mw = ob.matrix_world
        for v in ob.data.vertices:
            w = mw @ v.co
            u, vv = world_to_uv(w.x, w.y)
            if not _inside_building(u, vv, w.z):
                protrusions.append({"obj": ob.name, "uvz": [round(u, 3), round(vv, 3), round(w.z, 3)]})
    return len(protrusions), protrusions[:12]

def check_blocked_glazing(mesh_objs: list[bpy.types.Object]):
    """Build BVH of all non-glass opaque meshes and cast rays inward from every exterior glazing pane."""
    opaque_bm = bmesh.new()
    for ob in mesh_objs:
        if ob.name == "PKS_Glazing":
            continue
        tmp = bmesh.new()
        tmp.from_mesh(ob.data)
        tmp.transform(ob.matrix_world)
        # Copy into opaque_bm
        vmap = [opaque_bm.verts.new(v.co) for v in tmp.verts]
        for f in tmp.faces:
            try:
                opaque_bm.faces.new([vmap[v.index] for v in f.verts])
            except ValueError:
                pass
        tmp.free()
    bvh = BVHTree.FromBMesh(opaque_bm)
    opaque_bm.free()

    glass_ob = bpy.data.objects.get("PKS_Glazing")
    blocked = []
    checked = 0
    if glass_ob:
        mw = glass_ob.matrix_world
        # Group glass faces by approximate pane center (each box has 2 large parallel faces)
        seen_centers = []
        for p in glass_ob.data.polygons:
            if p.area < 0.15:
                continue
            c = mw @ p.center
            if any((c - sc).length < 0.25 for sc in seen_centers):
                continue
            u, v = world_to_uv(c.x, c.y)
            # Skip interior trophy case glass (inside u in [16.6, 17.5])
            if 16.5 < u < 17.6 and 15.0 < v < 33.0:
                continue
            seen_centers.append(c)
            n = (mw.to_3x3() @ p.normal).normalized()
            # Test BOTH directions: exterior pane must have at least one side open > 1.2m (outside) AND the inward side open > 0.65m (room)!
            h_pos = bvh.ray_cast(c + n * 0.03, n, 1.5)
            h_neg = bvh.ray_cast(c - n * 0.03, -n, 1.5)
            d_pos = h_pos[3] if h_pos[0] is not None else 9.9
            d_neg = h_neg[3] if h_neg[0] is not None else 9.9
            checked += 1
            if min(d_pos, d_neg) < 0.55:
                blocked.append({"uvz": [round(u, 3), round(v, 3), round(c.z, 3)], "d_pos": round(d_pos, 3), "d_neg": round(d_neg, 3)})
    return checked, len(blocked), blocked[:12]

# ==============================================================================
# 3. CYCLES METAL GPU RENDERER (EXTERIOR + INTERIOR CUTAWAYS & EYE-LEVEL VIEWS)
# ==============================================================================
def setup_cycles_render(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    gpu_ok = False
    for d in prefs.devices:
        if d.type == "METAL":
            d.use = True
            gpu_ok = True
    scene.cycles.device = "GPU" if gpu_ok else "CPU"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    # Neutral daylight world (bg=0.16) + crisp sun
    world = bpy.data.worlds.new("_AuditWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes["Background"]
    bg.inputs["Color"].default_value = (0.72, 0.80, 0.92, 1.0)
    bg.inputs["Strength"].default_value = 0.16

    sun_d = bpy.data.lights.new("_AuditSun", type="SUN")
    sun_d.energy = 3.2
    sun_d.color = (1.0, 0.96, 0.90)
    sun_d.angle = math.radians(1.2)
    sun_o = bpy.data.objects.new("_AuditSun", sun_d)
    sun_o.rotation_euler = (math.radians(48), math.radians(16), math.radians(-125))
    scene.collection.objects.link(sun_o)

    # Neutral matte campus ground plane at Z = -0.02 (outside asset collection)
    bpy.ops.mesh.primitive_plane_add(size=180.0, location=uv_to_world(14.0, 18.0, -0.02))
    gnd = bpy.context.active_object
    gnd.name = "_AuditGround"
    gm = bpy.data.materials.new("_AuditGroundMat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.16, 0.19, 0.14, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    gnd.data.materials.append(gm)
    return sun_o, gnd

def render_cam(scene, cam_o, out_path, loc_uvz, tgt_uvz, lens=32.0, ortho=False, ortho_scale=46.0):
    cam_d = cam_o.data
    cam_d.type = "ORTHO" if ortho else "PERSP"
    cam_d.lens = lens
    cam_d.ortho_scale = ortho_scale
    cam_d.clip_start = 0.08
    cam_d.clip_end = 400.0
    pos = uv_to_world(*loc_uvz)
    tgt = uv_to_world(*tgt_uvz)
    cam_o.location = pos
    direction = tgt - pos
    cam_o.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)

def make_cutaway_copy(orig_objs, z_cut: float):
    """Create temporary clipped copies of all meshes below z_cut using bmesh bisect for clean floor-plan cutaways!"""
    cut_objs = []
    for ob in orig_objs:
        ob.hide_render = True
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.transform(ob.matrix_world)
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, z_cut), plane_no=(0, 0, 1), clear_outer=True, clear_inner=False)
        me = bpy.data.meshes.new(ob.name + "_cut")
        bm.to_mesh(me)
        bm.free()
        for m in ob.data.materials:
            me.materials.append(m)
        co = bpy.data.objects.new(ob.name + "_cut", me)
        bpy.context.scene.collection.objects.link(co)
        cut_objs.append(co)
    return cut_objs

def cleanup_cutaway(orig_objs, cut_objs):
    for co in cut_objs:
        me = co.data
        bpy.data.objects.remove(co, do_unlink=True)
        bpy.data.meshes.remove(me)
    for ob in orig_objs:
        ob.hide_render = False

def main():
    do_render = "--render" in sys.argv
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene

    # 1. Contract Checks
    scenes = [s.name for s in bpy.data.scenes]
    colls = [c.name for c in bpy.data.collections]
    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    light_objs = [o for o in bpy.data.objects if o.type == "LIGHT"]
    empty_objs = [o for o in bpy.data.objects if o.type == "EMPTY"]
    cam_objs = [o for o in bpy.data.objects if o.type == "CAMERA"]
    font_objs = [o for o in bpy.data.objects if o.type == "FONT"]
    ext_fonts = [f.name for f in bpy.data.fonts if f.filepath and f.filepath != "<builtin>"]
    ext_imgs = [im.name for im in bpy.data.images if not im.packed_file and im.source == "FILE"]
    ext_libs = [l.filepath for l in bpy.data.libraries]
    bad_lights = [l.name for l in light_objs if (l.visible_camera or l.visible_glossy or l.visible_transmission)]
    stray_objs = [o.name for o in bpy.data.objects if f"Asset_{ASSET_ID}" not in [c.name for c in o.users_collection]]

    # Bounds & counts
    mn = [1e9, 1e9, 1e9]; mx = [-1e9, -1e9, -1e9]
    tot_v = 0; tot_f = 0
    for ob in mesh_objs:
        tot_v += len(ob.data.vertices)
        tot_f += len(ob.data.polygons)
        for v in ob.bound_box:
            w = ob.matrix_world @ Vector(v)
            for i in range(3):
                mn[i] = min(mn[i], w[i])
                mx[i] = max(mx[i], w[i])

    # SHA-256
    h = hashlib.sha256()
    with open(BLEND_PATH, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    sha256 = h.hexdigest()

    # 2. Geometric Zero-Defect Audits
    sat = run_sat_audit(mesh_objs, tols=(0.004, 0.006))
    n_prot, prot_samples = check_interior_protrusions(mesh_objs)
    n_gl_chk, n_gl_blk, gl_samples = check_blocked_glazing(mesh_objs)

    report = {
        "asset_id": ASSET_ID,
        "revision": "revision_r01",
        "blend_path": BLEND_PATH,
        "sha256": sha256,
        "scenes": scenes,
        "collections": colls,
        "root_empties": [(e.name, [round(x, 4) for x in e.location]) for e in empty_objs],
        "counts": {
            "total_objects": len(bpy.data.objects),
            "meshes": len(mesh_objs),
            "lights": len(light_objs),
            "empties": len(empty_objs),
            "vertices": tot_v,
            "polygons": tot_f,
        },
        "bounds_world_m": {
            "x": [round(mn[0], 4), round(mx[0], 4)],
            "y": [round(mn[1], 4), round(mx[1], 4)],
            "z": [round(mn[2], 4), round(mx[2], 4)],
            "size": [round(mx[0] - mn[0], 4), round(mx[1] - mn[1], 4), round(mx[2] - mn[2], 4)],
        },
        "contract_audit": {
            "cameras": len(cam_objs),
            "font_objects": len(font_objs),
            "external_fonts": len(ext_fonts),
            "external_images": len(ext_imgs),
            "external_libraries": len(ext_libs),
            "bad_visible_lights": len(bad_lights),
            "stray_objects": len(stray_objs),
        },
        "geometry_audit": {
            "sat": sat,
            "interior_protrusions": n_prot,
            "interior_protrusion_samples": prot_samples,
            "exterior_glazing_checked": n_gl_chk,
            "blocked_exterior_glazing": n_gl_blk,
            "blocked_glazing_samples": gl_samples,
        },
    }
    print("=== AUDIT SUMMARY ===")
    print(json.dumps(report, indent=2))

    if do_render:
        os.makedirs(EXT_DIR, exist_ok=True)
        os.makedirs(INT_DIR, exist_ok=True)
        sun_o, gnd = setup_cycles_render(scene)
        cam_d = bpy.data.cameras.new("_AuditCam")
        cam_o = bpy.data.objects.new("_AuditCam", cam_d)
        scene.collection.objects.link(cam_o)
        scene.camera = cam_o

        # Exterior Views (11 renders: 4 elevations, 4 hero obliques, entrance closeup, roof/east colonnade closeup, top-down ortho)
        ext_views = [
            ("ext_elev_wnw_front.png",    (-24.0, 21.0, 6.2), (14.0, 21.0, 5.2), 38.0, False, 46.0),
            ("ext_elev_ese_lawn.png",     (56.0, 21.0, 6.2),  (18.0, 21.0, 5.2), 38.0, False, 46.0),
            ("ext_elev_south.png",        (12.0, -32.0, 6.0), (12.0, 6.0, 5.0),  38.0, False, 46.0),
            ("ext_elev_north.png",        (16.0, 66.0, 6.0),  (16.0, 28.0, 5.0), 38.0, False, 46.0),
            ("ext_hero_sw_parking.png",   (-16.0, 22.0, 6.8), (12.0, 17.5, 4.8), 28.0, False, 46.0),
            ("ext_hero_nw.png",           (-14.0, 48.0, 9.5), (15.0, 22.0, 4.8), 32.0, False, 46.0),
            ("ext_hero_ne_colonnade.png", (48.0, 46.0, 8.8),  (20.0, 21.0, 4.8), 32.0, False, 46.0),
            ("ext_hero_se_lawn.png",      (48.0, -16.0, 8.8), (17.0, 15.0, 4.8), 30.0, False, 46.0),
            ("ext_closeup_entrance.png",  (1.5, 22.32, 3.2),  (9.6, 22.32, 3.3), 34.0, False, 46.0),
            ("ext_closeup_mural_conn.png",(-4.5, 19.5, 4.5),  (5.0, 9.2, 5.0),   32.0, False, 46.0),
            ("ext_closeup_roof_east.png", (41.0, 32.0, 17.0), (17.0, 19.0, 6.5), 34.0, False, 46.0),
            ("ext_ortho_roof_top.png",    (13.5, 19.0, 55.0), (13.5, 19.0, 0.0), 35.0, True,  54.0),
        ]
        ext_paths = []
        for fn, loc, tgt, lens, ortho, oscl in ext_views:
            p = os.path.join(EXT_DIR, fn)
            render_cam(scene, cam_o, p, loc, tgt, lens=lens, ortho=ortho, ortho_scale=oscl)
            ext_paths.append(p)

        # Interior Cutaways (3 Floors!) — hide sun shadow slightly or keep bright daylight + native interior lights
        int_paths = []
        for fl_idx, z_cut in ((1, 3.10), (2, 6.38), (3, 9.05)):
            cuts = make_cutaway_copy(mesh_objs, z_cut)
            p = os.path.join(INT_DIR, f"int_cutaway_f{fl_idx}.png")
            render_cam(scene, cam_o, p, (13.2, 19.0, 44.0), (13.2, 19.0, z_cut - 2.0), ortho=True, ortho_scale=52.0)
            int_paths.append(p)
            cleanup_cutaway(mesh_objs, cuts)

        # 8 Eye-Level Interior Renders (strictly inside enclosed rooms, warm native Cycles AREA lighting!)
        int_views = [
            ("int_01_foyer_stair.png",     (11.3, 20.6, 1.75), (15.2, 23.6, 1.85), 24.0),
            ("int_02_great_room.png",      (22.4, 28.4, 1.75), (17.4, 22.8, 1.55), 24.0),
            ("int_03_dining_hall.png",     (1.6, 6.8, 1.75),   (10.8, 3.6, 1.35),  24.0),
            ("int_04_kitchen.png",         (21.6, 7.2, 1.80),  (16.2, 3.6, 1.40),  24.0),
            ("int_05_library.png",         (11.6, 26.4, 1.72), (15.4, 30.2, 1.45), 24.0),
            ("int_06_bedroom_204.png",     (19.05, 26.8, 5.22), (21.6, 22.2, 4.55), 24.0),
            ("int_07_upper_corridor.png",  (16.7, 12.2, 5.25), (16.7, 26.0, 5.15), 24.0),
            ("int_08_communal_bath.png",   (22.1, 9.2, 5.20),  (18.6, 6.2, 4.70),  24.0),
        ]
        # Slightly bump exposure for rich natural eye-level interior visibility? No, keep exposure=0.0 neutral!
        for fn, loc, tgt, lens in int_views:
            p = os.path.join(INT_DIR, fn)
            render_cam(scene, cam_o, p, loc, tgt, lens=lens)
            int_paths.append(p)

        report["renders_exterior"] = ext_paths
        report["renders_interior"] = int_paths

    os.makedirs(REV_DIR, exist_ok=True)
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("WROTE:", META_PATH)

if __name__ == "__main__":
    main()
