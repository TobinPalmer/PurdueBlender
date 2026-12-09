"""Read-only Blender 5.3 audit of Bell Tower, WALC, and all buildings within 220m
in purdue_campus_master.blend.

Strictly READ-ONLY on all .blend files (never saves any .blend).
Writes ONLY to audit/alignment_10_of_10/bell_tower_walc_audit/.
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

t0 = time.time()


def log(msg: str) -> None:
    print(f"[{time.time() - t0:6.1f}s] {msg}", flush=True)


ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = Path(__file__).resolve().parent
MASTER_PATH = ROOT / "purdue_campus_master.blend"
MANIFEST_PATH = ROOT / "modular" / "manifest.json"

BELL_XY = (-31.1216, -12.9836)
WALC_XY = (28.9300, -1.2200)
ZONE_RADIUS_M = 220.0


# ---------------------------------------------------------------------------
# 2D computational geometry
# ---------------------------------------------------------------------------

def cross2(o: tuple[float, float], a: tuple[float, float], b: tuple[float, float]) -> float:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def convex_hull_2d(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    pts = sorted({(round(x, 3), round(y, 3)) for x, y in points})
    if len(pts) <= 2:
        return pts
    lower: list[tuple[float, float]] = []
    for p in pts:
        while len(lower) >= 2 and cross2(lower[-2], lower[-1], p) <= 0.0:
            lower.pop()
        lower.append(p)
    upper: list[tuple[float, float]] = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross2(upper[-2], upper[-1], p) <= 0.0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def poly_area_2d(poly: list[tuple[float, float]]) -> float:
    n = len(poly)
    if n < 3:
        return 0.0
    s = 0.0
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return 0.5 * abs(s)


def _line_intersect(p1, p2, p3, p4):
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(denom) < 1e-12:
        return p2
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def clip_poly_by_convex_ccw(subject, clipper):
    if len(subject) < 3 or len(clipper) < 3:
        return []
    out = list(subject)
    cn = len(clipper)
    for i in range(cn):
        a = clipper[i]
        b = clipper[(i + 1) % cn]
        inp = out
        out = []
        if not inp:
            break
        s = inp[-1]
        s_in = cross2(a, b, s) >= -1e-9
        for e in inp:
            e_in = cross2(a, b, e) >= -1e-9
            if e_in:
                if not s_in:
                    out.append(_line_intersect(s, e, a, b))
                out.append(e)
            elif s_in:
                out.append(_line_intersect(s, e, a, b))
            s = e
            s_in = e_in
    return out


def poly_intersection_area(p1, p2) -> float:
    if len(p1) < 3 or len(p2) < 3:
        return 0.0
    return poly_area_2d(clip_poly_by_convex_ccw(p1, p2))


def _point_seg_dist_sq(px, py, ax, ay, bx, by) -> float:
    dx = bx - ax
    dy = by - ay
    l2 = dx * dx + dy * dy
    if l2 <= 1e-12:
        return (px - ax) ** 2 + (py - ay) ** 2
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    qx = ax + t * dx
    qy = ay + t * dy
    return (px - qx) ** 2 + (py - qy) ** 2


def _seg_seg_dist_sq(a, b, c, d) -> float:
    d1 = cross2(c, d, a)
    d2 = cross2(c, d, b)
    d3 = cross2(a, b, c)
    d4 = cross2(a, b, d)
    if ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and (
        (d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)
    ):
        return 0.0
    return min(
        _point_seg_dist_sq(a[0], a[1], c[0], c[1], d[0], d[1]),
        _point_seg_dist_sq(b[0], b[1], c[0], c[1], d[0], d[1]),
        _point_seg_dist_sq(c[0], c[1], a[0], a[1], b[0], b[1]),
        _point_seg_dist_sq(d[0], d[1], a[0], a[1], b[0], b[1]),
    )


def convex_poly_distance(p1, p2) -> float:
    if len(p1) < 3 or len(p2) < 3:
        return float("inf")
    if poly_intersection_area(p1, p2) > 1e-9:
        return 0.0
    best = float("inf")
    n1, n2 = len(p1), len(p2)
    for i in range(n1):
        a, b = p1[i], p1[(i + 1) % n1]
        for j in range(n2):
            c, d = p2[j], p2[(j + 1) % n2]
            ds = _seg_seg_dist_sq(a, b, c, d)
            if ds < best:
                best = ds
                if best == 0.0:
                    return 0.0
    return math.sqrt(best)


def aabb_point_dist(bbox, pt_xy) -> float:
    dx = max(0.0, max(bbox[0][0] - pt_xy[0], pt_xy[0] - bbox[0][1]))
    dy = max(0.0, max(bbox[1][0] - pt_xy[1], pt_xy[1] - bbox[1][1]))
    return math.hypot(dx, dy)


def aabb_xy_gap(a, b) -> float:
    dx = max(0.0, max(a[0][0] - b[0][1], b[0][0] - a[0][1]))
    dy = max(0.0, max(a[1][0] - b[1][1], b[1][0] - a[1][1]))
    return math.hypot(dx, dy)


# ---------------------------------------------------------------------------
# Blender geometry extraction
# ---------------------------------------------------------------------------

def collection_local_matrix(obj: bpy.types.Object, cache: dict) -> Matrix:
    if obj in cache:
        return cache[obj]
    m = obj.matrix_local.copy()
    if obj.parent is not None:
        m = collection_local_matrix(obj.parent, cache) @ m
    cache[obj] = m
    return m


def fast_collection_bbox(col: bpy.types.Collection, inst_mat: Matrix):
    objs = list(col.all_objects)
    mesh_objs = [o for o in objs if o.type in {"MESH", "CURVE", "FONT"}]
    cache: dict = {}
    xmin = ymin = zmin = float("inf")
    xmax = ymax = zmax = float("-inf")
    any_pt = False
    for o in mesh_objs:
        wmat = inst_mat @ collection_local_matrix(o, cache)
        for corner in o.bound_box:
            p = wmat @ Vector(corner)
            any_pt = True
            if p.x < xmin: xmin = p.x
            if p.x > xmax: xmax = p.x
            if p.y < ymin: ymin = p.y
            if p.y > ymax: ymax = p.y
            if p.z < zmin: zmin = p.z
            if p.z > zmax: zmax = p.z
    if not any_pt:
        return None, len(objs), len(mesh_objs)
    return [[xmin, xmax], [ymin, ymax], [zmin, zmax]], len(objs), len(mesh_objs)


def extract_vertex_footprint(col: bpy.types.Collection, inst_mat: Matrix):
    objs = list(col.all_objects)
    mesh_objs = [o for o in objs if o.type in {"MESH", "CURVE", "FONT"} and not o.hide_render]
    cache: dict = {}
    world_chunks = []
    local_chunks = []
    total_verts = 0

    for o in mesh_objs:
        lmat = collection_local_matrix(o, cache)
        wmat = inst_mat @ lmat
        me = o.data if (o.type == "MESH" and o.data is not None) else None
        if me is not None and len(me.vertices) > 0:
            nv = len(me.vertices)
            buf = np.empty(nv * 3, dtype=np.float32)
            me.vertices.foreach_get("co", buf)
            pts = buf.reshape((nv, 3))
            lm = np.array(lmat, dtype=np.float32)
            wm = np.array(wmat, dtype=np.float32)
            local_chunks.append(pts @ lm[:3, :3].T + lm[:3, 3])
            world_chunks.append(pts @ wm[:3, :3].T + wm[:3, 3])
            total_verts += nv
        else:
            local_chunks.append(np.array([tuple(lmat @ Vector(c)) for c in o.bound_box], dtype=np.float32))
            world_chunks.append(np.array([tuple(wmat @ Vector(c)) for c in o.bound_box], dtype=np.float32))

    if not world_chunks:
        return None

    wpts = np.vstack(world_chunks)
    lpts = np.vstack(local_chunks)

    xmin, ymin, zmin = [float(v) for v in wpts.min(axis=0)]
    xmax, ymax, zmax = [float(v) for v in wpts.max(axis=0)]
    lxmin, lymin, lzmin = [float(v) for v in lpts.min(axis=0)]
    lxmax, lymax, lzmax = [float(v) for v in lpts.max(axis=0)]

    q_all = np.unique(np.round(wpts[:, :2] * 100.0).astype(np.int32), axis=0) / 100.0
    full_hull = convex_hull_2d([(float(x), float(y)) for x, y in q_all])

    def slice_info(z_lo: float, z_hi: float, fallback_all: bool = True):
        mask = (wpts[:, 2] >= z_lo) & (wpts[:, 2] <= z_hi)
        arr = wpts[mask]
        src = f"z_{z_lo}_to_{z_hi}"
        if len(arr) < 3 and fallback_all:
            arr = wpts
            src = "all_verts_fallback"
        if len(arr) < 3:
            return None, []
        q = np.unique(np.round(arr[:, :2] * 100.0).astype(np.int32), axis=0) / 100.0
        hull = convex_hull_2d([(float(x), float(y)) for x, y in q])
        ax0, ay0 = [float(v) for v in arr[:, :2].min(axis=0)]
        ax1, ay1 = [float(v) for v in arr[:, :2].max(axis=0)]
        return {
            "source": src,
            "vertex_count": int(len(arr)),
            "bbox_xy_m": [[round(ax0, 4), round(ax1, 4)], [round(ay0, 4), round(ay1, 4)]],
            "centroid_xy_m": [round(0.5 * (ax0 + ax1), 4), round(0.5 * (ay0 + ay1), 4)],
            "dims_xy_m": [round(ax1 - ax0, 4), round(ay1 - ay0, 4)],
            "hull_xy_m": [[round(x, 3), round(y, 3)] for x, y in hull],
            "hull_area_m2": round(poly_area_2d(hull), 3),
        }, hull

    wall_info, wall_hull = slice_info(0.5, 4.0, fallback_all=True)
    z2_info, z2_hull = slice_info(1.5, 2.5, fallback_all=False)

    return {
        "vertex_count": total_verts,
        "local_bbox_m": [
            [round(lxmin, 4), round(lxmax, 4)],
            [round(lymin, 4), round(lymax, 4)],
            [round(lzmin, 4), round(lzmax, 4)],
        ],
        "local_xy_center_m": [round(0.5 * (lxmin + lxmax), 4), round(0.5 * (lymin + lymax), 4)],
        "world_bbox_m": [
            [round(xmin, 4), round(xmax, 4)],
            [round(ymin, 4), round(ymax, 4)],
            [round(zmin, 4), round(zmax, 4)],
        ],
        "world_xy_centroid_m": [round(0.5 * (xmin + xmax), 4), round(0.5 * (ymin + ymax), 4)],
        "world_xy_dims_m": [round(xmax - xmin, 4), round(ymax - ymin, 4)],
        "z_min_m": round(zmin, 4),
        "z_max_m": round(zmax, 4),
        "world_hull_xy_m": [[round(x, 3), round(y, 3)] for x, y in full_hull],
        "world_hull_area_m2": round(poly_area_2d(full_hull), 3),
        "wall_slice_z_0_5_to_4_0": wall_info,
        "slice_z_1_5_to_2_5": z2_info,
        "_full_hull": full_hull,
        "_wall_hull": wall_hull,
    }


def render_views(scene: bpy.types.Scene, out_dir: Path) -> dict:
    """Render top-down orthographic and oblique aerial views of Bell Tower & WALC zone."""
    # Hide distant building instances/collections AND distant site precincts for fast Cycles CPU BVH
    cx_ref, cy_ref = 0.0, -10.0
    hidden_objs = []
    hidden_cols = []
    keep_precincts = {
        "Precinct_Centennial_WALC",
        "Precinct_Engineering_Mall",
        "Precinct_Memorial_Mall_Union",
        "Precinct_West_Academic_Beering",
    }
    for obj in scene.objects:
        if obj.name.startswith("Placement_") and not obj.hide_render:
            if math.hypot(obj.location.x - cx_ref, obj.location.y - cy_ref) > 420.0:
                obj.hide_render = True
                hidden_objs.append(obj)
    for col in scene.collection.children:
        if col.name == "Site_02_Campus_Precincts":
            for pc in col.children:
                if pc.name not in keep_precincts and not pc.hide_render:
                    pc.hide_render = True
                    hidden_cols.append(pc)
            continue
        if col.name.startswith("Site_") or col.name in {"Asset_campus_site", "Linked_Engineering_Mall_Patch", "MasterOverride_NorthwesternParkingGarage_PGSC"}:
            continue
        if col.hide_render:
            continue
        keep = False
        for o in col.all_objects:
            if o.type == "MESH":
                p = o.matrix_world @ Vector(o.bound_box[0])
                if math.hypot(p.x - cx_ref, p.y - cy_ref) <= 450.0:
                    keep = True
                break
        if not keep:
            col.hide_render = True
            hidden_cols.append(col)

    # Also ensure clean daylight illumination (temporary sun if existing sun is sunset/low)
    orig_lights = []
    for obj in scene.objects:
        if obj.type == "LIGHT":
            orig_lights.append((obj, obj.hide_render))
            obj.hide_render = True
    sun_data = bpy.data.lights.new("Audit_Temp_Sun", type="SUN")
    sun_data.energy = 4.0
    sun_data.angle = math.radians(1.5)
    sun_obj = bpy.data.objects.new("Audit_Temp_Sun", sun_data)
    scene.collection.objects.link(sun_obj)
    # High midday-ish SW sun so shadows are crisp but short
    sun_obj.rotation_euler = (math.radians(28.0), math.radians(-12.0), math.radians(-35.0))

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 1
    scene.render.image_settings.file_format = "PNG"

    meta = {}

    # 1. Wide top-down orthographic (360m x 360m centered at (0, -10))
    # 2. Zoom top-down orthographic (200m x 200m centered at (-5, -10))
    ortho_specs = [
        ("raw_topdown_wide.png", (0.0, -10.0), 360.0, 1280, 1280),
        ("raw_topdown_zoom.png", (-5.0, -10.0), 200.0, 1280, 1280),
    ]
    for fname, (ox, oy), scale, res_x, res_y in ortho_specs:
        cam_data = bpy.data.cameras.new("Audit_Ortho_Cam")
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = scale
        cam_data.clip_start = 1.0
        cam_data.clip_end = 2000.0
        cam_obj = bpy.data.objects.new("Audit_Ortho_Cam", cam_data)
        scene.collection.objects.link(cam_obj)
        cam_obj.location = (ox, oy, 300.0)
        cam_obj.rotation_euler = (0.0, 0.0, 0.0)
        scene.camera = cam_obj
        scene.render.resolution_x = res_x
        scene.render.resolution_y = res_y
        scene.render.resolution_percentage = 100
        out_png = out_dir / fname
        scene.render.filepath = str(out_png)
        log(f"Rendering {fname} ({res_x}x{res_y}, ortho_scale={scale}m centered at {(ox, oy)})...")
        bpy.ops.render.render(write_still=True)
        meta[fname] = {
            "type": "ORTHO",
            "center_xy": [ox, oy],
            "ortho_scale_m": scale,
            "res_x": res_x,
            "res_y": res_y,
            "extent_world_m": {
                "xmin": ox - 0.5 * scale,
                "xmax": ox + 0.5 * scale,
                "ymin": oy - 0.5 * scale,
                "ymax": oy + 0.5 * scale,
            },
        }
        bpy.data.objects.remove(cam_obj, do_unlink=True)
        bpy.data.cameras.remove(cam_data, do_unlink=True)

    # 3. Oblique aerials (SW looking NE, SE looking NW)
    oblique_specs = [
        ("raw_oblique_sw.png", (-135.0, -135.0, 115.0), (-2.0, -8.0, 12.0), 32.0, 1280, 840),
        ("raw_oblique_se.png", (125.0, -125.0, 110.0), (-8.0, -8.0, 12.0), 32.0, 1280, 840),
    ]
    for fname, pos, tgt, lens, res_x, res_y in oblique_specs:
        cam_data = bpy.data.cameras.new("Audit_Oblique_Cam")
        cam_data.type = "PERSP"
        cam_data.lens = lens
        cam_data.clip_start = 0.5
        cam_data.clip_end = 5000.0
        cam_obj = bpy.data.objects.new("Audit_Oblique_Cam", cam_data)
        scene.collection.objects.link(cam_obj)
        p_vec = Vector(pos)
        t_vec = Vector(tgt)
        cam_obj.location = p_vec
        cam_obj.rotation_euler = (t_vec - p_vec).to_track_quat("-Z", "Y").to_euler()
        scene.camera = cam_obj
        scene.render.resolution_x = res_x
        scene.render.resolution_y = res_y
        scene.render.resolution_percentage = 100
        out_png = out_dir / fname
        scene.render.filepath = str(out_png)
        log(f"Rendering {fname} ({res_x}x{res_y})...")
        bpy.ops.render.render(write_still=True)
        meta[fname] = {
            "type": "PERSP",
            "pos": list(pos),
            "target": list(tgt),
            "lens_mm": lens,
            "res_x": res_x,
            "res_y": res_y,
        }
        bpy.data.objects.remove(cam_obj, do_unlink=True)
        bpy.data.cameras.remove(cam_data, do_unlink=True)

    # Cleanup temp objects in memory (never saving)
    bpy.data.objects.remove(sun_obj, do_unlink=True)
    bpy.data.lights.remove(sun_data, do_unlink=True)
    for obj, was_hidden in orig_lights:
        obj.hide_render = was_hidden
    for o in hidden_objs:
        o.hide_render = False
    for c in hidden_cols:
        c.hide_render = False

    return meta


def main() -> None:
    log(f"Opening {MASTER_PATH} (STRICTLY READ-ONLY)...")
    if not bpy.data.filepath:
        bpy.ops.wm.open_mainfile(filepath=str(MASTER_PATH))
    scene = bpy.context.scene
    root_col = scene.collection
    log(f"Opened master: {bpy.data.filepath} (libs={len(bpy.data.libraries)}, scene.objects={len(scene.objects)}, root_children={len(root_col.children)})")

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest_by_id = {a["id"]: a for a in manifest["assets"]}
    col_to_id = {a["collection"]: a["id"] for a in manifest["assets"]}

    # Summarize top-level structure
    top_level_cols = []
    for c in root_col.children:
        top_level_cols.append({
            "name": c.name,
            "library": c.library.filepath if c.library else None,
            "child_collections": [sc.name for sc in c.children],
            "direct_obj_count": len(c.objects),
            "all_obj_count": len(c.all_objects),
            "hide_viewport": c.hide_viewport,
            "hide_render": c.hide_render,
        })

    # Inspect ALL buildings: Placement_* instances + direct child building collections
    entries = []
    seen_ids = set()

    # A. Placement_* and any other collection instances in scene
    for obj in scene.objects:
        if obj.instance_type == "COLLECTION" and obj.instance_collection is not None:
            col = obj.instance_collection
            aid = obj.get("asset_id") or (obj.name[len("Placement_"):] if obj.name.startswith("Placement_") else obj.name)
            bbox, n_obj, n_mesh = fast_collection_bbox(col, obj.matrix_world)
            entries.append({
                "id": aid,
                "source_kind": "collection_instance",
                "marker_name": obj.name,
                "col": col,
                "inst_mat": obj.matrix_world.copy(),
                "marker_loc": [round(float(v), 4) for v in obj.location],
                "marker_rot_deg": [round(math.degrees(float(v)), 4) for v in obj.rotation_euler],
                "marker_scale": [round(float(v), 4) for v in obj.scale],
                "hide_viewport": bool(obj.hide_viewport),
                "hide_render": bool(obj.hide_render),
                "library_filepath": col.library.filepath if col.library else None,
                "fast_bbox": bbox,
                "n_obj": n_obj,
                "n_mesh": n_mesh,
            })
            seen_ids.add(aid)

    # B. Direct child collections in root_col (skip Site_* which we inspect separately)
    site_cols = []
    for col in root_col.children:
        if col.name.startswith("Site_") or col.name in {"Asset_campus_site", "Linked_Engineering_Mall_Patch"}:
            site_cols.append(col)
            continue
        aid = col_to_id.get(col.name, col.name)
        bbox, n_obj, n_mesh = fast_collection_bbox(col, Matrix.Identity(4))
        entries.append({
            "id": aid,
            "source_kind": "direct_collection" if col.library else "local_collection",
            "marker_name": None,
            "col": col,
            "inst_mat": Matrix.Identity(4),
            "marker_loc": None,
            "marker_rot_deg": None,
            "marker_scale": None,
            "hide_viewport": bool(col.hide_viewport),
            "hide_render": bool(col.hide_render),
            "library_filepath": col.library.filepath if col.library else None,
            "fast_bbox": bbox,
            "n_obj": n_obj,
            "n_mesh": n_mesh,
        })

    # C. Also check ANY direct non-empty mesh/object sitting in root_col.objects (not in a subcollection)
    loose_objs = []
    for obj in root_col.objects:
        if obj.type in {"MESH", "CURVE", "FONT"}:
            pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
            bbox = [
                [round(min(p.x for p in pts), 4), round(max(p.x for p in pts), 4)],
                [round(min(p.y for p in pts), 4), round(max(p.y for p in pts), 4)],
                [round(min(p.z for p in pts), 4), round(max(p.z for p in pts), 4)],
            ]
            d_bell = aabb_point_dist(bbox, BELL_XY)
            d_walc = aabb_point_dist(bbox, WALC_XY)
            if min(d_bell, d_walc) <= ZONE_RADIUS_M:
                loose_objs.append({
                    "name": obj.name,
                    "type": obj.type,
                    "bbox": bbox,
                    "dist_bell_m": round(d_bell, 3),
                    "dist_walc_m": round(d_walc, 3),
                })

    log(f"Indexed {len(entries)} building entries + {len(site_cols)} site collections + {len(loose_objs)} loose zone meshes")

    # Filter to buildings within ZONE_RADIUS_M of Bell Tower, WALC, or (0,0)
    zone_buildings = []
    zero_origin_suspects = []
    for e in entries:
        bb = e["fast_bbox"]
        if bb is None:
            continue
        d_bell = aabb_point_dist(bb, BELL_XY)
        d_walc = aabb_point_dist(bb, WALC_XY)
        d_orig = aabb_point_dist(bb, (0.0, 0.0))
        if min(d_bell, d_walc, d_orig) <= ZONE_RADIUS_M:
            fp = extract_vertex_footprint(e["col"], e["inst_mat"])
            if fp is None:
                continue
            mrec = manifest_by_id.get(e["id"])
            rec = {
                "id": e["id"],
                "collection_name": e["col"].name,
                "source_kind": e["source_kind"],
                "manifest_kind": mrec.get("kind") if mrec else None,
                "manifest_placement_xy": mrec.get("placement_origin_xy_m") if mrec else None,
                "manifest_bounds_world_m": mrec.get("bounds_world_m") if mrec else None,
                "manifest_visibility": mrec.get("master_visibility") if mrec else None,
                "marker_name": e["marker_name"],
                "marker_loc": e["marker_loc"],
                "marker_rot_deg": e["marker_rot_deg"],
                "marker_scale": e["marker_scale"],
                "hide_viewport": e["hide_viewport"],
                "hide_render": e["hide_render"],
                "library_filepath": e["library_filepath"],
                "object_count": e["n_obj"],
                "mesh_count": e["n_mesh"],
                "dist_aabb_to_bell_center_m": round(d_bell, 3),
                "dist_aabb_to_walc_center_m": round(d_walc, 3),
                "dist_aabb_to_origin_m": round(d_orig, 3),
                **{k: v for k, v in fp.items() if not k.startswith("_")},
                "_full_hull": fp["_full_hull"],
                "_wall_hull": fp["_wall_hull"],
            }
            zone_buildings.append(rec)
            # Check if a massing building's centroid is suspiciously near (0,0) when manifest bounds are far away!
            if e["source_kind"] == "direct_collection" and mrec and mrec.get("bounds_world_m"):
                mb = mrec["bounds_world_m"]
                mcx = 0.5 * (mb[0][0] + mb[0][1])
                mcy = 0.5 * (mb[1][0] + mb[1][1])
                acx, acy = fp["world_xy_centroid_m"]
                if math.hypot(acx - mcx, acy - mcy) > 5.0:
                    zero_origin_suspects.append({
                        "id": e["id"],
                        "actual_centroid_xy": [acx, acy],
                        "manifest_centroid_xy": [round(mcx, 2), round(mcy, 2)],
                        "delta_m": round(math.hypot(acx - mcx, acy - mcy), 2),
                    })

    # Compute exact polygon clearance distances from bell_tower and walc
    bell_rec = next((b for b in zone_buildings if b["id"] == "bell_tower"), None)
    walc_rec = next((b for b in zone_buildings if b["id"] == "walc"), None)
    for b in zone_buildings:
        if bell_rec is not None and b["id"] != "bell_tower":
            b["clearance_to_bell_tower_wall_m"] = round(convex_poly_distance(b["_wall_hull"], bell_rec["_wall_hull"]), 3)
            b["clearance_to_bell_tower_full_m"] = round(convex_poly_distance(b["_full_hull"], bell_rec["_full_hull"]), 3)
            b["overlap_with_bell_tower_wall_m2"] = round(poly_intersection_area(b["_wall_hull"], bell_rec["_wall_hull"]), 3)
        if walc_rec is not None and b["id"] != "walc":
            b["clearance_to_walc_wall_m"] = round(convex_poly_distance(b["_wall_hull"], walc_rec["_wall_hull"]), 3)
            b["clearance_to_walc_full_m"] = round(convex_poly_distance(b["_full_hull"], walc_rec["_full_hull"]), 3)
            b["overlap_with_walc_wall_m2"] = round(poly_intersection_area(b["_wall_hull"], walc_rec["_wall_hull"]), 3)

    zone_buildings.sort(key=lambda b: b.get("clearance_to_bell_tower_wall_m", -1.0))

    # Strip internal hull tuples before JSON export
    for b in zone_buildings:
        b.pop("_full_hull", None)
        b.pop("_wall_hull", None)

    # Inspect Site collections (especially precinct_centennial_walc!)
    site_details = {}
    for sc in site_cols:
        sub_info = []
        # Check sub-collections inside Site_00..03
        def inspect_site_col(col, prefix=""):
            cname = f"{prefix}{col.name}"
            objs_in_zone = []
            cache = {}
            for o in col.objects:
                if o.type not in {"MESH", "CURVE", "FONT"}:
                    continue
                wmat = collection_local_matrix(o, cache)
                pts = [wmat @ Vector(c) for c in o.bound_box]
                bb = [
                    [round(min(p.x for p in pts), 3), round(max(p.x for p in pts), 3)],
                    [round(min(p.y for p in pts), 3), round(max(p.y for p in pts), 3)],
                    [round(min(p.z for p in pts), 3), round(max(p.z for p in pts), 3)],
                ]
                if min(aabb_point_dist(bb, BELL_XY), aabb_point_dist(bb, WALC_XY)) <= 160.0:
                    objs_in_zone.append({
                        "name": o.name,
                        "bbox": bb,
                        "hide_render": o.hide_render,
                        "verts": len(o.data.vertices) if (o.type == "MESH" and o.data) else 0,
                    })
            sub_info.append({
                "collection": cname,
                "library": col.library.filepath if col.library else None,
                "total_direct_objs": len(col.objects),
                "zone_objs_count": len(objs_in_zone),
                "zone_objs_sample": objs_in_zone[:60] if "centennial" in cname.lower() or "walc" in cname.lower() or "fountain" in cname.lower() or "road" in cname.lower() else objs_in_zone[:15],
            })
            for child in col.children:
                inspect_site_col(child, prefix=cname + "/")
        inspect_site_col(sc)
        site_details[sc.name] = sub_info

    # Write JSON inventory FIRST before rendering!
    out_data = {
        "master_filepath": str(MASTER_PATH),
        "blender_version": bpy.app.version_string,
        "library_count": len(bpy.data.libraries),
        "total_building_entries_indexed": len(entries),
        "zone_radius_m": ZONE_RADIUS_M,
        "zone_building_count": len(zone_buildings),
        "zero_origin_suspects": zero_origin_suspects,
        "loose_zone_meshes": loose_objs,
        "zone_buildings": zone_buildings,
        "site_collections": site_details,
        "render_meta": {},
    }
    out_json = OUT_DIR / "master_zone_inventory.json"
    out_json.write_text(json.dumps(out_data, indent=2), encoding="utf-8")
    log(f"Wrote {out_json} ({len(zone_buildings)} zone buildings, {len(zero_origin_suspects)} zero-origin suspects)")

    # Print concise summary table to stdout BEFORE rendering
    print("\n=== ZONE BUILDINGS SORTED BY CLEARANCE TO BELL TOWER ===", flush=True)
    for b in zone_buildings[:50]:
        c_bell = b.get("clearance_to_bell_tower_wall_m", 0.0)
        c_walc = b.get("clearance_to_walc_wall_m", 0.0)
        cx, cy = b["world_xy_centroid_m"]
        dx, dy = b["world_xy_dims_m"]
        print(
            f"  {b['id']:55s} kind={str(b['source_kind']):19s} "
            f"c_bell={c_bell:6.2f}m  c_walc={c_walc:6.2f}m  "
            f"ctr=({cx:7.2f},{cy:7.2f}) dim=({dx:5.1f}x{dy:5.1f}) z=[{b['z_min_m']:.2f},{b['z_max_m']:.2f}]",
            flush=True,
        )

    # Render views and update JSON with render_meta
    render_meta = render_views(scene, OUT_DIR)
    out_data["render_meta"] = render_meta
    out_json.write_text(json.dumps(out_data, indent=2), encoding="utf-8")
    log("ALL DONE (inventory + 4 renders)!")


if __name__ == "__main__":
    main()
