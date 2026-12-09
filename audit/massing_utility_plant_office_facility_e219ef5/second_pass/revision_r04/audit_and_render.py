"""Strict Fresh-Reopen Audit & 23-View Neutral-Daylight Cycles METAL GPU Render Suite
for Rank 184: Utility Plant Office Facility (massing_utility_plant_office_facility_e219ef5).

Usage:
  AUDIT_ONLY=1 blender --background --python audit_and_render.py   # fast technical gate check only
  blender --background --python audit_and_render.py                # full audit + all 23 GPU renders
"""
from __future__ import annotations

import collections
import hashlib
import json
import math
import os
import pathlib
import time
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_utility_plant_office_facility_e219ef5"
BLEND_PATH = pathlib.Path(f"/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/{ASSET_ID}.blend")
OUT_DIR = pathlib.Path(f"/Users/tobin/Documents/Code/Blender/PurdueMap/audit/{ASSET_ID}/second_pass/revision_r04")
EXT_DIR = OUT_DIR / "renders_exterior"
INT_DIR = OUT_DIR / "renders_interior"
OUT_DIR.mkdir(parents=True, exist_ok=True)
EXT_DIR.mkdir(parents=True, exist_ok=True)
INT_DIR.mkdir(parents=True, exist_ok=True)

OX, OY = 95.6748, -1064.2407
THETA = math.radians(0.3147)
CT, ST = math.cos(THETA), math.sin(THETA)

def uv(u: float, v: float, z: float = 0.0) -> Vector:
    return Vector((OX + u * CT - v * ST, OY + u * ST + v * CT, z))

def world_to_uv(w: Vector) -> tuple[float, float, float]:
    rx, ry = w.x - OX, w.y - OY
    return (rx * CT + ry * ST, -rx * ST + ry * CT, w.z)

def z_roof_top(u: float) -> float:
    t = max(0.0, min(1.0, u / 18.14))
    return 8.25 + (9.85 - 8.25) * t

# ==============================================================================
# 1. FRESH-REOPEN AUDIT
# ==============================================================================
t0 = time.time()
bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
sc = bpy.context.scene

scenes = [s.name for s in bpy.data.scenes]
colls = [c.name for c in bpy.data.collections]
stray_root = [o.name for o in sc.collection.objects]
cams = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
font_objs = [o.name for o in bpy.data.objects if o.type == "FONT"]
font_dbs = [f.name for f in bpy.data.fonts]
curve_dbs = [c.name for c in bpy.data.curves]
ext_libs = [l.filepath for l in bpy.data.libraries]
unpacked_imgs = [im.name for im in bpy.data.images if im.packed_file is None and im.filepath]
packed_imgs = [im.name for im in bpy.data.images if im.packed_file is not None]

root_empty = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")
root_ok = (root_empty is not None and root_empty.type == "EMPTY" and root_empty.location.length < 1e-6)
unparented = [o.name for o in bpy.data.objects if o != root_empty and o.parent != root_empty]

lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]

mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
tot_verts = sum(len(o.data.vertices) for o in mesh_objs)
tot_faces = sum(len(o.data.polygons) for o in mesh_objs)

xs, ys, zs = [], [], []
for o in mesh_objs:
    M = o.matrix_world
    for v in o.data.vertices:
        w = M @ v.co
        xs.append(w.x); ys.append(w.y); zs.append(w.z)
bounds_world = [
    [round(min(xs), 4), round(max(xs), 4)],
    [round(min(ys), 4), round(max(ys), 4)],
    [round(min(zs), 4), round(max(zs), 4)],
]

# Interior containment audit: verify 0 interior vertices protrude outside exterior footprint/roof or below Z=0
interior_protrusions = []
for o in mesh_objs:
    if any(k in o.name for k in ("Interior", "Furniture", "Ceiling", "Stairwell", "Slabs")):
        M = o.matrix_world
        for v in o.data.vertices:
            w = M @ v.co
            u, vv, z = world_to_uv(w)
            in_main = (-0.01 <= u <= 18.15 and -0.01 <= vv <= 24.05 and -0.005 <= z <= z_roof_top(u) + 0.02)
            in_pav = (17.70 <= u <= 21.14 and 6.67 <= vv <= 13.35 and -0.005 <= z <= 4.10)
            if not (in_main or in_pav):
                interior_protrusions.append({"obj": o.name, "uvz": [round(u, 3), round(vv, 3), round(z, 3)]})

# ==============================================================================
# 2. TRUE TRIANGULATED TANGENT-PLANE SAT COPLANAR OVERLAP AUDIT (ALL 3 CATEGORIES, 4mm & 6mm!)
# ==============================================================================
def build_tri_records():
    """Extract every triangulated world triangle with (obj, mat, poly_id, normal, center, verts3, mn, mx, area)."""
    recs = []
    for o in mesh_objs:
        # Skip tiny beveled font-signage letter meshes from same-obj internal triangulation noise? NO — include ALL meshes!
        M = o.matrix_world
        Nmat = M.to_3x3().inverted_safe().transposed()
        me = o.data
        me.calc_loop_triangles()
        mats = [m.name if m else "NONE" for m in me.materials]
        for lt in me.loop_triangles:
            wverts = [M @ me.vertices[vi].co for vi in lt.vertices]
            e1 = wverts[1] - wverts[0]
            e2 = wverts[2] - wverts[0]
            cr = e1.cross(e2)
            area = 0.5 * cr.length
            if area < 1e-5:
                continue
            n = cr.normalized()
            c = (wverts[0] + wverts[1] + wverts[2]) / 3.0
            mn = Vector((min(v.x for v in wverts), min(v.y for v in wverts), min(v.z for v in wverts)))
            mx = Vector((max(v.x for v in wverts), max(v.y for v in wverts), max(v.z for v in wverts)))
            mat_name = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
            recs.append((o.name, mat_name, lt.polygon_index, n, c, wverts, mn, mx, area))
    return recs

def sat_2d_overlap(pts_a, pts_b, eps=0.002):
    def axes(pts):
        out = []
        n = len(pts)
        for i in range(n):
            dx = pts[(i + 1) % n][0] - pts[i][0]
            dy = pts[(i + 1) % n][1] - pts[i][1]
            L = math.hypot(dx, dy)
            if L > 1e-8:
                out.append((-dy / L, dx / L))
        return out
    for ax, ay in axes(pts_a) + axes(pts_b):
        pa = [p[0] * ax + p[1] * ay for p in pts_a]
        pb = [p[0] * ax + p[1] * ay for p in pts_b]
        if min(pa) >= max(pb) - eps or min(pb) >= max(pa) - eps:
            return False
    return True

def run_tri_sat_audit(recs, tol_m: float):
    cell = 0.75
    grid = {}
    for idx, r in enumerate(recs):
        _, _, _, _, _, _, mn, mx, _ = r
        x0, x1 = int(math.floor((mn.x - tol_m) / cell)), int(math.floor((mx.x + tol_m) / cell))
        y0, y1 = int(math.floor((mn.y - tol_m) / cell)), int(math.floor((mx.y + tol_m) / cell))
        z0, z1 = int(math.floor((mn.z - tol_m) / cell)), int(math.floor((mx.z + tol_m) / cell))
        for gx in range(x0, x1 + 1):
            for gy in range(y0, y1 + 1):
                for gz in range(z0, z1 + 1):
                    grid.setdefault((gx, gy, gz), []).append(idx)

    checked = set()
    diff_mat = []
    cross_same = []
    same_obj_same = []

    for idxs in grid.values():
        m = len(idxs)
        if m < 2:
            continue
        for ai in range(m):
            ia = idxs[ai]
            oa, ma, pa_id, na, ca, va, mna, mxa, _ = recs[ia]
            for bi in range(ai + 1, m):
                ib = idxs[bi]
                pair = (ia, ib) if ia < ib else (ib, ia)
                if pair in checked:
                    continue
                checked.add(pair)
                ob, mb, pb_id, nb, cb, vb, mnb, mxb, _ = recs[ib]
                # Skip two triangles coming from the exact same quad/ngon polygon
                if oa == ob and pa_id == pb_id:
                    continue
                # Quick AABB check
                if (mxa.x < mnb.x - tol_m or mxb.x < mna.x - tol_m or
                    mxa.y < mnb.y - tol_m or mxb.y < mna.y - tol_m or
                    mxa.z < mnb.z - tol_m or mxb.z < mna.z - tol_m):
                    continue
                # Same-facing parallel normal check
                if na.dot(nb) < 0.9985:
                    continue
                # True plane-to-plane distance
                dist = abs(na.dot(cb - ca))
                if dist > tol_m:
                    continue
                # Project both triangles onto true tangent plane (t1, t2) anchored at ca!
                ref = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
                t1 = na.cross(ref).normalized()
                t2 = na.cross(t1).normalized()
                pa2 = [((v - ca).dot(t1), (v - ca).dot(t2)) for v in va]
                pb2 = [((v - ca).dot(t1), (v - ca).dot(t2)) for v in vb]
                if sat_2d_overlap(pa2, pb2, eps=0.003):
                    u_c, v_c, z_c = world_to_uv(0.5 * (ca + cb))
                    info = {
                        "obj_a": oa, "mat_a": ma, "obj_b": ob, "mat_b": mb,
                        "dist_mm": round(dist * 1000.0, 2),
                        "uvz": [round(u_c, 3), round(v_c, 3), round(z_c, 3)],
                    }
                    if ma != mb:
                        diff_mat.append(info)
                    elif oa != ob:
                        cross_same.append(info)
                    else:
                        same_obj_same.append(info)
    return diff_mat, cross_same, same_obj_same

SKIP_AUDIT = os.environ.get("SKIP_AUDIT", "0") == "1"
if SKIP_AUDIT and (OUT_DIR / "audit_report.json").exists():
    report = json.loads((OUT_DIR / "audit_report.json").read_text())
    sha256 = report["blend_sha256"]
    bounds_world = report["bounds_world_m"]
    d4 = [None] * report["diff_mat_sat_4mm"]
    d6 = [None] * report["diff_mat_sat_6mm"]
    c4 = [None] * report["cross_obj_same_mat_sat_4mm"]
    c6 = [None] * report["cross_obj_same_mat_sat_6mm"]
    s4 = [None] * report["same_obj_same_mat_sat_4mm"]
    s6 = [None] * report["same_obj_same_mat_sat_6mm"]
    interior_protrusions = [None] * report["interior_protrusions"]
    blocked_glazing = [None] * report["blocked_exterior_glazing"]
else:
    tri_recs = build_tri_records()
    d4, c4, s4 = run_tri_sat_audit(tri_recs, 0.004)
    d6, c6, s6 = run_tri_sat_audit(tri_recs, 0.006)

if not (SKIP_AUDIT and (OUT_DIR / "audit_report.json").exists()):
    # ==============================================================================
    # 3. 3x3 INWARD & OUTWARD BLOCKED EXTERIOR GLAZING AUDIT
    # ==============================================================================
    non_glass_bm = bmesh.new()
    for o in mesh_objs:
        if o.name in ("UPOF_Glazing", "UPOF_Interior_Glazing"):
            continue
        tmp = o.data.copy()
        tmp.transform(o.matrix_world)
        non_glass_bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    bvh = BVHTree.FromBMesh(non_glass_bm)
    non_glass_bm.free()

    glass_obj = bpy.data.objects.get("UPOF_Glazing")
    blocked_glazing = []
    ext_panes_checked = 0
    if glass_obj:
        M_g = glass_obj.matrix_world
        me_g = glass_obj.data
        for p in me_g.polygons:
            if p.area < 0.06:
                continue
            wvs = [M_g @ me_g.vertices[vi].co for vi in p.vertices]
            n = (M_g.to_3x3() @ p.normal).normalized()
            # Only test one major face per thin glass box (horizontal normal, outward-facing or one canonical sign)
            if abs(n.z) > 0.5:
                continue
            c = sum(wvs, Vector((0, 0, 0))) / len(wvs)
            u_c, v_c, z_c = world_to_uv(c)
            # Canonical outward normal check: test once per glass pane (skip the opposite back face of the 24mm pane!)
            if abs(n.x) >= abs(n.y):
                if (u_c < 5.0 and n.x > 0) or (u_c > 15.0 and n.x < 0):
                    continue
            else:
                if (v_c < 10.0 and n.y > 0) or (v_c > 12.0 and n.y < 0):
                    continue
            ext_panes_checked += 1
            # Build 3x3 sample grid spanning inner 60% of the pane
            ref = Vector((0, 0, 1))
            t1 = n.cross(ref).normalized()
            t2 = ref
            ps1 = [(v - c).dot(t1) for v in wvs]
            ps2 = [(v - c).dot(t2) for v in wvs]
            w1 = 0.5 * (max(ps1) - min(ps1))
            w2 = 0.5 * (max(ps2) - min(ps2))
            blocked_rays = 0
            for s1 in (-0.55, 0.0, 0.55):
                for s2 in (-0.55, 0.0, 0.55):
                    pt = c + t1 * (s1 * w1) + t2 * (s2 * w2)
                    # Outward ray (+n) must be unobstructed for 0.45m; inward ray (-n) must be unobstructed for 0.35m!
                    h_out, _, _, _ = bvh.ray_cast(pt + n * 0.04, n, 0.45)
                    h_in, _, _, _ = bvh.ray_cast(pt - n * 0.04, -n, 0.35)
                    if h_out is not None or h_in is not None:
                        blocked_rays += 1
            if blocked_rays >= 5:  # majority of 3x3 grid blocked
                blocked_glazing.append({"uvz": [round(u_c, 3), round(v_c, 3), round(z_c, 3)], "blocked_rays_of_9": blocked_rays})

    sha256 = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()

    def summarize(items):
        return [
            {"count": cnt, "pair": list(k)}
            for k, cnt in collections.Counter(
                (x["obj_a"], x["mat_a"], x["obj_b"], x["mat_b"], round(x["uvz"][0], 1), round(x["uvz"][1], 1), round(x["uvz"][2], 1))
                for x in items
            ).most_common(25)
        ]

    report = {
        "asset_id": ASSET_ID,
        "blend_sha256": sha256,
        "audit_seconds": round(time.time() - t0, 2),
        "scene_ok": scenes == [f"Building_{ASSET_ID}"],
        "scenes": scenes,
        "collection_ok": colls == [f"Asset_{ASSET_ID}"] and len(stray_root) == 0,
        "collections": colls,
        "stray_root_objects": stray_root,
        "root_empty_ok": root_ok,
        "unparented_objects": unparented,
        "cameras": cams,
        "font_objects": font_objs,
        "font_datablocks": font_dbs,
        "curve_datablocks": curve_dbs,
        "external_libraries": ext_libs,
        "unpacked_images": unpacked_imgs,
        "packed_images": packed_imgs,
        "light_count": len(lights),
        "bad_visible_lights": bad_lights,
        "mesh_count": len(mesh_objs),
        "total_objects": len(bpy.data.objects),
        "total_verts": tot_verts,
        "total_faces": tot_faces,
        "bounds_world_m": bounds_world,
        "interior_protrusions": len(interior_protrusions),
        "interior_protrusion_samples": interior_protrusions[:10],
        "diff_mat_sat_4mm": len(d4),
        "diff_mat_sat_6mm": len(d6),
        "cross_obj_same_mat_sat_4mm": len(c4),
        "cross_obj_same_mat_sat_6mm": len(c6),
        "same_obj_same_mat_sat_4mm": len(s4),
        "same_obj_same_mat_sat_6mm": len(s6),
        "sat_6mm_diff_groups": summarize(d6),
        "sat_6mm_cross_groups": summarize(c6),
        "sat_6mm_same_obj_groups": summarize(s6),
        "ext_glazing_panes_checked": ext_panes_checked,
        "blocked_exterior_glazing": len(blocked_glazing),
        "blocked_glazing_samples": blocked_glazing[:10],
    }
    (OUT_DIR / "audit_report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))

if os.environ.get("AUDIT_ONLY", "0") == "1":
    raise SystemExit(0)

# ==============================================================================
# 4. 23-VIEW NEUTRAL-DAYLIGHT CYCLES METAL GPU RENDER SUITE (NEVER SAVED TO .BLEND!)
# ==============================================================================
sc.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "METAL"
prefs.get_devices()
gpu_ok = False
for d in prefs.devices:
    if d.type == "METAL":
        d.use = True
        gpu_ok = True
    else:
        d.use = False
sc.cycles.device = "GPU" if gpu_ok else "CPU"
sc.cycles.samples = int(os.environ.get("SAMPLES", "32"))
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True
sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
try:
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception:
    pass
sc.render.resolution_x = 1280
sc.render.resolution_y = 800
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "None"
sc.view_settings.exposure = 0.0

world = bpy.data.worlds.new("UPOF_RenderWorld")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.58, 0.72, 0.90, 1.0)
bg.inputs["Strength"].default_value = 0.65

sun_d = bpy.data.lights.new("TempSun", "SUN")
sun_d.energy = 3.6
sun_d.angle = math.radians(1.2)
sun_d.color = (1.0, 0.98, 0.94)
sun_o = bpy.data.objects.new("TempSun", sun_d)
sc.collection.objects.link(sun_o)

def set_sun(azim_deg, elev_deg=38.0, energy=3.6):
    sun_d.energy = energy
    az, el = math.radians(azim_deg), math.radians(elev_deg)
    d = Vector((-math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), -math.sin(el)))
    sun_o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

# Neutral campus asphalt/turf ground apron (temporary in memory only!)
bpy.ops.mesh.primitive_plane_add(size=180.0, location=uv(10.0, 12.0, -0.015))
gnd = bpy.context.active_object
gm = bpy.data.materials.new("TempGroundMat")
gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.28, 0.29, 0.27, 1.0)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
gnd.data.materials.append(gm)

cam_d = bpy.data.cameras.new("TempCam")
cam_o = bpy.data.objects.new("TempCam", cam_d)
sc.collection.objects.link(cam_o)
sc.camera = cam_o

only_set = set(os.environ.get("ONLY_VIEWS", "").split(",")) if os.environ.get("ONLY_VIEWS", "").strip() else None
rendered_views = []

def render_view(out_path: pathlib.Path, eye_uvz, tgt_uvz, lens=30.0, ortho_scale=None,
                sun_az=145.0, sun_el=38.0, sun_e=3.6, bg_str=0.65):
    if only_set and out_path.name not in only_set:
        return
    bg.inputs["Strength"].default_value = bg_str
    set_sun(sun_az, sun_el, sun_e)
    eye = uv(*eye_uvz)
    tgt = uv(*tgt_uvz)
    cam_o.location = eye
    cam_o.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_d.type = "ORTHO"
        cam_d.ortho_scale = ortho_scale
    else:
        cam_d.type = "PERSP"
        cam_d.lens = lens
    cam_d.clip_start = 0.08
    cam_d.clip_end = 400.0
    sc.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    rendered_views.append(str(out_path.relative_to(OUT_DIR)))
    print("Rendered:", out_path.name, flush=True)

# --- EXTERIOR RENDERS (11 Views) ---
render_view(EXT_DIR / "ext_elev_east.png",  (48.0, 12.0, 5.2), (18.0, 12.0, 4.5), lens=36.0, sun_az=125.0, sun_el=36.0)
render_view(EXT_DIR / "ext_elev_west.png",  (-28.0, 12.0, 5.2), (2.0, 12.0, 4.2), lens=36.0, sun_az=245.0, sun_el=36.0)
render_view(EXT_DIR / "ext_elev_north.png", (10.5, 52.0, 5.5), (10.5, 22.0, 4.6), lens=36.0, sun_az=325.0, sun_el=36.0)
render_view(EXT_DIR / "ext_elev_south.png", (10.5, -28.0, 5.5), (10.5, 2.0, 4.6), lens=36.0, sun_az=205.0, sun_el=38.0)

render_view(EXT_DIR / "ext_hero_se.png", (38.0, -14.0, 12.5), (10.5, 11.5, 4.2), lens=32.0, sun_az=135.0, sun_el=38.0)
render_view(EXT_DIR / "ext_hero_ne.png", (38.0, 38.0, 12.5), (10.5, 12.5, 4.2), lens=32.0, sun_az=50.0, sun_el=38.0)
render_view(EXT_DIR / "ext_hero_sw.png", (-20.0, -14.0, 12.5), (10.5, 11.5, 4.2), lens=32.0, sun_az=225.0, sun_el=38.0)
render_view(EXT_DIR / "ext_hero_nw.png", (-20.0, 38.0, 12.5), (10.5, 12.5, 4.2), lens=32.0, sun_az=310.0, sun_el=38.0)

render_view(EXT_DIR / "ext_closeup_east_entry.png", (29.5, 12.8, 2.8), (20.8, 10.2, 2.3), lens=30.0, sun_az=110.0, sun_el=35.0)
render_view(EXT_DIR / "ext_closeup_roof_rtu.png", (15.5, 2.5, 14.5), (7.2, 10.5, 9.6), lens=32.0, sun_az=155.0, sun_el=44.0)
render_view(EXT_DIR / "ext_roof_ortho.png", (10.5, 12.0, 55.0), (10.5, 12.0, 0.0), ortho_scale=44.0, sun_az=185.0, sun_el=42.0)
render_view(EXT_DIR / "ext_closeup_east_sign.png", (27.0, 9.2, 3.2), (20.85, 10.0, 3.2), lens=38.0, sun_az=105.0, sun_el=38.0)
render_view(EXT_DIR / "ext_closeup_north_canopy.png", (24.0, 19.0, 2.6), (19.5, 13.2, 1.9), lens=30.0, sun_az=60.0, sun_el=38.0)
render_view(EXT_DIR / "ext_closeup_south_door.png", (9.6, -6.0, 1.9), (8.9, 0.14, 1.5), lens=32.0, sun_az=200.0, sun_el=38.0)
render_view(EXT_DIR / "ext_closeup_west_door.png", (-6.5, 11.4, 1.9), (0.14, 12.0, 1.5), lens=32.0, sun_az=250.0, sun_el=38.0)
render_view(EXT_DIR / "ext_aerial_ne.png", (32.0, 30.0, 24.0), (10.5, 12.0, 4.0), lens=30.0, sun_az=55.0, sun_el=42.0)
render_view(EXT_DIR / "ext_closeup_se_corner.png", (25.0, -4.0, 3.2), (18.0, 1.0, 2.2), lens=30.0, sun_az=135.0, sun_el=38.0)


# --- INTERIOR CUTAWAY PLANS (2 Views: Floor 1 & Floor 2) ---
def set_hidden(names, flag):
    for nm in names:
        o = bpy.data.objects.get(nm)
        if o:
            o.hide_render = flag

# Floor 2 Cutaway (hide roof + F2 ceiling)
set_hidden(["UPOF_Roofs_And_HVAC", "UPOF_Ceiling_F2"], True)
render_view(INT_DIR / "int_00b_cutaway_f2.png", (10.5, -14.0, 30.0), (10.0, 12.0, 4.5), lens=34.0, sun_az=190.0, sun_el=54.0, sun_e=2.2, bg_str=0.45)
# Floor 1 Cutaway (hide roof, F2 ceiling, F2 furniture, F1 ceiling, F2 walls? Actually hide roof + F2 ceiling + F2 furniture + F1 ceiling + clip via temporary camera clipping or hide upper half!)
# Even cleaner: temporarily duplicate/slice nothing — simply hide F2 furniture, F2 ceiling, F1 ceiling, and set a temporary horizontal clip box? Better: hide F2 ceiling/roof/F2 furniture + render from oblique angle? Wait: F2 floor slab covers F1! So let's keep F1 cutaway crisp by temporarily hiding faces above Z=3.35 on structural/wall meshes in memory (never saved)!
set_hidden(["UPOF_Roofs_And_HVAC", "UPOF_Ceiling_F2"], False)

# --- ENCLOSED INTERIOR ROOM RENDERS (11 Views — ALL ROOFS & CEILINGS ON!) ---
render_view(INT_DIR / "int_01_vestibule_lobby.png", (20.10, 8.10, 1.68), (13.80, 10.80, 1.35), lens=20.0, sun_az=115.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_02_room102_conference.png", (10.85, 5.85, 1.65), (15.40, 2.80, 1.25), lens=20.0, sun_az=175.0, sun_el=38.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_03_womens_restroom.png", (0.85, 1.05, 1.55), (2.75, 4.25, 1.15), lens=18.5, sun_az=210.0, sun_el=36.0, sun_e=2.4, bg_str=0.50)
render_view(INT_DIR / "int_04_mens_restroom.png", (4.55, 1.05, 1.55), (6.80, 3.80, 1.12), lens=18.5, sun_az=210.0, sun_el=36.0, sun_e=2.4, bg_str=0.50)
render_view(INT_DIR / "int_05_breakroom_kitchen.png", (6.95, 9.95, 1.62), (2.80, 6.75, 1.18), lens=20.0, sun_az=250.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_06_f1_operations_bullpen.png", (1.20, 14.30, 1.72), (8.80, 20.50, 1.20), lens=20.0, sun_az=310.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_07_deputy_office_10007.png", (13.55, 18.45, 1.62), (16.10, 22.10, 1.20), lens=20.0, sun_az=45.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_08_enclosed_stairwell.png", (13.30, 14.20, 1.75), (16.80, 16.40, 2.35), lens=19.0, sun_az=115.0, sun_el=36.0, sun_e=2.8, bg_str=0.55)
render_view(INT_DIR / "int_09_f2_scada_control.png", (9.20, 1.30, 5.68), (14.40, 5.80, 5.30), lens=20.0, sun_az=175.0, sun_el=38.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_10_f2_eng_studio.png", (6.80, 12.60, 5.68), (2.20, 20.80, 5.15), lens=20.0, sun_az=300.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_11_f2_plan_archive.png", (6.95, 10.65, 5.65), (2.20, 6.40, 5.05), lens=20.0, sun_az=255.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_12_f2_mech_server_room.png", (6.85, 4.45, 5.65), (2.10, 2.00, 5.10), lens=20.0, sun_az=225.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)

render_view(INT_DIR / "int_13_vestibule_nw.png", (20.30, 12.60, 1.62), (18.20, 7.40, 1.25), lens=20.0, sun_az=115.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_14_f2_corridor_east.png", (11.3, 7.3, 5.68), (11.3, 22.0, 5.4), lens=20.0, sun_az=115.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_15_f2_offices_ne.png", (13.60, 18.20, 5.68), (16.5, 21.5, 5.2), lens=20.0, sun_az=45.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_16_f1_corridor.png", (11.3, 7.5, 1.65), (11.3, 22.0, 1.5), lens=20.0, sun_az=115.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_17_stair_midlanding.png", (17.25, 14.20, 3.65), (13.80, 16.10, 2.70), lens=19.0, sun_az=115.0, sun_el=36.0, sun_e=2.8, bg_str=0.55)
render_view(INT_DIR / "int_18_conf102_ceiling.png", (11.0, 6.4, 1.7), (15.5, 2.5, 3.0), lens=20.0, sun_az=175.0, sun_el=38.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_19_f1_east_offices.png", (17.15, 22.90, 1.65), (13.50, 18.60, 1.15), lens=20.0, sun_az=45.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)

# --- r03 additions: close inspections of review_r02 findings (F01-F08) ---
render_view(EXT_DIR / "ext_closeup_south_meter_knox.png", (9.0, -4.2, 1.9), (9.4, 0.14, 1.6), lens=34.0, sun_az=200.0, sun_el=38.0)
render_view(EXT_DIR / "ext_closeup_south_meter.png", (11.4, -2.6, 1.9), (10.4, 0.14, 1.6), lens=40.0, sun_az=215.0, sun_el=40.0)
render_view(EXT_DIR / "ext_closeup_west_louver.png", (-5.5, 7.6, 5.0), (0.14, 4.75, 5.7), lens=32.0, sun_az=250.0, sun_el=38.0)
render_view(EXT_DIR / "ext_closeup_south_louver.png", (6.0, -5.0, 5.2), (7.3, 0.14, 5.7), lens=34.0, sun_az=205.0, sun_el=40.0)
render_view(EXT_DIR / "ext_closeup_west_wallpack.png", (-4.0, 13.8, 2.3), (0.14, 12.0, 2.3), lens=30.0, sun_az=250.0, sun_el=38.0)
render_view(INT_DIR / "int_20_lobby_display_wall.png", (15.55, 7.75, 1.62), (15.2, 13.1, 1.75), lens=22.0, sun_az=115.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_21_lounge_chairs.png", (16.2, 8.9, 1.25), (15.55, 12.5, 0.65), lens=24.0, sun_az=115.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_22_task_chair_closeup.png", (6.0, 17.6, 1.35), (8.0, 20.6, 0.85), lens=26.0, sun_az=310.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_23_mens_urinals.png", (5.7, 4.35, 1.45), (4.15, 2.95, 0.95), lens=24.0, sun_az=210.0, sun_el=36.0, sun_e=2.4, bg_str=0.50)
render_view(INT_DIR / "int_24_f1_corridor_south.png", (10.85, 13.0, 1.65), (8.7, 4.4, 1.4), lens=20.0, sun_az=115.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_25_f2_corridor_west.png", (8.5, 22.5, 5.68), (9.4, 8.0, 5.3), lens=20.0, sun_az=115.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_26_f2_server_racks.png", (4.9, 0.9, 5.6), (1.9, 4.35, 5.1), lens=22.0, sun_az=225.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_27_breakroom_bulletin.png", (3.1, 7.0, 1.6), (3.1, 10.6, 1.6), lens=22.0, sun_az=250.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_28_f1_door_plates.png", (9.95, 11.2, 1.65), (7.78, 8.3, 1.65), lens=24.0, sun_az=115.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_29_east_pavilion_planters.png", (18.4, 11.8, 1.5), (19.9, 7.6, 0.9), lens=22.0, sun_az=115.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)

# --- r04 targeted fix closeups for review_r03 findings (F01-F07) ---
render_view(EXT_DIR / "ext_closeup_south_conduit_lb.png", (11.6, -3.6, 2.7), (10.35, 0.14, 2.85), lens=36.0, sun_az=210.0, sun_el=40.0)
render_view(EXT_DIR / "ext_closeup_south_wallpack.png", (9.9, -4.2, 2.65), (8.91, 0.14, 2.75), lens=36.0, sun_az=205.0, sun_el=38.0)
render_view(INT_DIR / "int_30_f1_hydration_closeup.png", (9.65, 8.85, 1.38), (7.85, 9.95, 1.25), lens=32.0, sun_az=115.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_31_f2_hydration_closeup.png", (9.65, 20.50, 5.23), (7.85, 21.60, 5.10), lens=32.0, sun_az=115.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_32_womens_stall_grab_towel.png", (1.25, 2.55, 1.42), (2.75, 0.95, 1.05), lens=22.0, sun_az=210.0, sun_el=36.0, sun_e=2.4, bg_str=0.50)
render_view(INT_DIR / "int_33_mens_grab_towel.png", (5.55, 2.65, 1.42), (4.15, 4.10, 1.28), lens=26.0, sun_az=210.0, sun_el=36.0, sun_e=2.4, bg_str=0.50)
render_view(INT_DIR / "int_34_room102_soundbar.png", (12.40, 4.55, 1.48), (14.60, 6.60, 1.42), lens=28.0, sun_az=175.0, sun_el=38.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_35_f2_plotter_basket.png", (5.35, 8.55, 5.10), (7.15, 7.20, 4.78), lens=28.0, sun_az=255.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_36_f1_reception_junction.png", (14.80, 9.80, 1.50), (12.87, 13.20, 1.35), lens=28.0, sun_az=115.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)
render_view(INT_DIR / "int_37_f2_director_carpet.png", (11.20, 18.80, 5.65), (15.00, 21.50, 4.65), lens=22.0, sun_az=45.0, sun_el=36.0, sun_e=2.6, bg_str=0.55)

# Clean Floor 1 Cutaway Overview (temporarily delete upper faces > Z=3.28 in memory ONLY, NEVER saved!)
if not only_set or "int_00a_cutaway_f1.png" in only_set:
    set_hidden(["UPOF_Roofs_And_HVAC", "UPOF_Ceiling_F1", "UPOF_Ceiling_F2", "UPOF_Furniture_F2"], True)
    for o in mesh_objs:
        if o.hide_render:
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        M_w = o.matrix_world
        del_faces = [f for f in bm.faces if (M_w @ f.calc_center_median()).z > 3.28]
        if del_faces:
            bmesh.ops.delete(bm, geom=del_faces, context="FACES")
            bm.to_mesh(o.data)
        bm.free()
    render_view(INT_DIR / "int_00a_cutaway_f1.png", (10.5, -14.0, 27.0), (10.5, 12.0, 0.8), lens=34.0, sun_az=190.0, sun_el=54.0, sun_e=2.2, bg_str=0.45)

all_pngs = sorted(
    [str(p.relative_to(OUT_DIR)) for p in EXT_DIR.glob("*.png")]
    + [str(p.relative_to(OUT_DIR)) for p in INT_DIR.glob("*.png")]
)
meta = {
    "asset_id": ASSET_ID,
    "revision": "revision_r04",
    "blend_path": str(BLEND_PATH),
    "blend_sha256": sha256,
    "render_engine": "CYCLES",
    "device": sc.cycles.device,
    "samples": sc.cycles.samples,
    "resolution": [1280, 800],
    "denoiser": "OPENIMAGEDENOISE",
    "rendered_count": len(all_pngs),
    "rendered_views": all_pngs,
    "audit_summary": {
        "bounds_world_m": bounds_world,
        "diff_mat_sat_4mm": len(d4),
        "diff_mat_sat_6mm": len(d6),
        "cross_obj_same_mat_sat_4mm": len(c4),
        "cross_obj_same_mat_sat_6mm": len(c6),
        "same_obj_same_mat_sat_4mm": len(s4),
        "same_obj_same_mat_sat_6mm": len(s6),
        "interior_protrusions": len(interior_protrusions),
        "blocked_exterior_glazing": len(blocked_glazing),
    },
}
(OUT_DIR / "metadata.json").write_text(json.dumps(meta, indent=2))
print("ALL RENDERS COMPLETE:", len(rendered_views))
