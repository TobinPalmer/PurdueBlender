"""Independent read-only Blender 5.3 fresh-open verification of purdue_campus_master.blend
and modular/manifest.json after alignment-fixer's changes (#16).

Strictly READ-ONLY on all .blend files, manifest.json, and README.md.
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
GIS_PATH = ROOT / "research" / "second_pass" / "shared" / "official_purdue_buildings_wgs84_snapshot.json"

LAT0, LON0 = 40.4274, -86.9137


def ll_to_xy(lat: float, lon: float) -> tuple[float, float]:
    return (
        (lon - LON0) * 111412.84 * math.cos(math.radians(LAT0)),
        (lat - LAT0) * 111040.0,
    )


def cross2(o, a, b) -> float:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def convex_hull_2d(points):
    pts = sorted({(round(p[0], 3), round(p[1], 3)) for p in points})
    if len(pts) <= 2:
        return pts
    lower = []
    for p in pts:
        while len(lower) >= 2 and cross2(lower[-2], lower[-1], p) <= 0.0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross2(upper[-2], upper[-1], p) <= 0.0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def poly_area(poly) -> float:
    n = len(poly)
    if n < 3:
        return 0.0
    return 0.5 * abs(sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)))


def _line_intersect(p1, p2, p3, p4):
    x1, y1 = p1; x2, y2 = p2; x3, y3 = p3; x4, y4 = p4
    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(denom) < 1e-12:
        return p2
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def clip_convex(subject, clipper):
    if len(subject) < 3 or len(clipper) < 3:
        return []
    out = list(subject)
    cn = len(clipper)
    for i in range(cn):
        a, b = clipper[i], clipper[(i + 1) % cn]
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
            s, s_in = e, e_in
    return out


def point_seg_dist_sq(px, py, ax, ay, bx, by) -> float:
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    if l2 <= 1e-12:
        return (px - ax) ** 2 + (py - ay) ** 2
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    return (px - (ax + t * dx)) ** 2 + (py - (ay + t * dy)) ** 2


def seg_seg_dist_sq(a, b, c, d) -> float:
    d1, d2 = cross2(c, d, a), cross2(c, d, b)
    d3, d4 = cross2(a, b, c), cross2(a, b, d)
    if ((d1 > 0 and d2 < 0) or (d1 < 0 and d2 > 0)) and ((d3 > 0 and d4 < 0) or (d3 < 0 and d4 > 0)):
        return 0.0
    return min(
        point_seg_dist_sq(a[0], a[1], c[0], c[1], d[0], d[1]),
        point_seg_dist_sq(b[0], b[1], c[0], c[1], d[0], d[1]),
        point_seg_dist_sq(c[0], c[1], a[0], a[1], b[0], b[1]),
        point_seg_dist_sq(d[0], d[1], a[0], a[1], b[0], b[1]),
    )


def convex_poly_dist(p1, p2) -> float:
    if len(p1) < 3 or len(p2) < 3:
        return float("inf")
    if poly_area(clip_convex(p1, p2)) > 1e-9:
        return 0.0
    best = float("inf")
    for i in range(len(p1)):
        a, b = p1[i], p1[(i + 1) % len(p1)]
        for j in range(len(p2)):
            c, d = p2[j], p2[(j + 1) % len(p2)]
            ds = seg_seg_dist_sq(a, b, c, d)
            if ds < best:
                best = ds
    return math.sqrt(best)


def aabb_pt_dist(bb, pt) -> float:
    dx = max(0.0, max(bb[0][0] - pt[0], pt[0] - bb[0][1]))
    dy = max(0.0, max(bb[1][0] - pt[1], pt[1] - bb[1][1]))
    return math.hypot(dx, dy)


def col_local_mat(obj, cache):
    if obj in cache:
        return cache[obj]
    m = obj.matrix_local.copy()
    if obj.parent is not None:
        m = col_local_mat(obj.parent, cache) @ m
    cache[obj] = m
    return m


def fast_bbox(col, inst_mat):
    cache = {}
    xmin = ymin = zmin = float("inf")
    xmax = ymax = zmax = float("-inf")
    any_pt = False
    for o in col.all_objects:
        if o.type not in {"MESH", "CURVE", "FONT"} or o.hide_render:
            continue
        wm = inst_mat @ col_local_mat(o, cache)
        for c in o.bound_box:
            p = wm @ Vector(c)
            any_pt = True
            if p.x < xmin: xmin = p.x
            if p.x > xmax: xmax = p.x
            if p.y < ymin: ymin = p.y
            if p.y > ymax: ymax = p.y
            if p.z < zmin: zmin = p.z
            if p.z > zmax: zmax = p.z
    return [[xmin, xmax], [ymin, ymax], [zmin, zmax]] if any_pt else None


def get_world_verts(col, inst_mat, name_filter=None):
    cache = {}
    chunks = []
    for o in col.all_objects:
        if o.type != "MESH" or o.data is None or o.hide_render:
            continue
        if name_filter and name_filter not in o.name:
            continue
        nv = len(o.data.vertices)
        if nv == 0:
            continue
        wm = inst_mat @ col_local_mat(o, cache)
        buf = np.empty(nv * 3, dtype=np.float32)
        o.data.vertices.foreach_get("co", buf)
        pts = buf.reshape((nv, 3))
        m_np = np.array(wm, dtype=np.float32)
        chunks.append(pts @ m_np[:3, :3].T + m_np[:3, 3])
    return np.vstack(chunks) if chunks else np.zeros((0, 3), dtype=np.float32)


def slice_bbox_hull(pts: np.ndarray, z0: float, z1: float):
    m = (pts[:, 2] >= z0) & (pts[:, 2] <= z1)
    arr = pts[m] if np.count_nonzero(m) >= 3 else pts
    if len(arr) < 3:
        return None, []
    xmin, ymin = float(arr[:, 0].min()), float(arr[:, 1].min())
    xmax, ymax = float(arr[:, 0].max()), float(arr[:, 1].max())
    q = np.unique(np.round(arr[:, :2] * 100.0).astype(np.int32), axis=0) / 100.0
    hull = convex_hull_2d([(float(x), float(y)) for x, y in q])
    return {
        "bbox_xy": [[round(xmin, 4), round(xmax, 4)], [round(ymin, 4), round(ymax, 4)]],
        "ctr_xy": [round(0.5 * (xmin + xmax), 4), round(0.5 * (ymin + ymax), 4)],
        "dims_xy": [round(xmax - xmin, 4), round(ymax - ymin, 4)],
    }, hull


def render_fast_ortho(scene, cx, cy, scale_m, out_png: Path, keep_precincts: set[str]):
    # Hide ALL distant Placement_ AND SiteModule_ objects + distant direct collections for fast Cycles BVH
    hidden_objs = []
    hidden_cols = []
    rad = scale_m * 1.1 + 120.0
    for obj in scene.objects:
        if obj.hide_render:
            continue
        if obj.name.startswith("Placement_"):
            if math.hypot(obj.location.x - cx, obj.location.y - cy) > rad:
                obj.hide_render = True
                hidden_objs.append(obj)
        elif obj.name.startswith("SiteModule_precinct_"):
            if obj.name not in keep_precincts:
                obj.hide_render = True
                hidden_objs.append(obj)
    for col in scene.collection.children:
        if col.name.startswith("Site_") or col.name == "MasterOverride_NorthwesternParkingGarage_PGSC":
            continue
        if col.hide_render:
            continue
        keep = False
        for o in col.all_objects:
            if o.type == "MESH":
                p = o.matrix_world @ Vector(o.bound_box[0])
                if math.hypot(p.x - cx, p.y - cy) <= rad + 80.0:
                    keep = True
                break
        if not keep:
            col.hide_render = True
            hidden_cols.append(col)

    orig_lights = [(o, o.hide_render) for o in scene.objects if o.type == "LIGHT"]
    for o, _ in orig_lights:
        o.hide_render = True
    sun_d = bpy.data.lights.new("VerifySun", type="SUN")
    sun_d.energy = 4.0
    sun_o = bpy.data.objects.new("VerifySun", sun_d)
    scene.collection.objects.link(sun_o)
    sun_o.rotation_euler = (math.radians(28), math.radians(-12), math.radians(-35))

    cam_d = bpy.data.cameras.new("VerifyOrtho")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = scale_m
    cam_d.clip_start = 1.0
    cam_d.clip_end = 2000.0
    cam_o = bpy.data.objects.new("VerifyOrtho", cam_d)
    scene.collection.objects.link(cam_o)
    cam_o.location = (cx, cy, 300.0)
    cam_o.rotation_euler = (0.0, 0.0, 0.0)
    scene.camera = cam_o

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 1
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 1024
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(out_png)
    log(f"Rendering {out_png.name} (1024x1024, scale={scale_m}m @ {(cx, cy)})...")
    bpy.ops.render.render(write_still=True)

    bpy.data.objects.remove(cam_o, do_unlink=True)
    bpy.data.cameras.remove(cam_d, do_unlink=True)
    bpy.data.objects.remove(sun_o, do_unlink=True)
    bpy.data.lights.remove(sun_d, do_unlink=True)
    for o, wh in orig_lights:
        o.hide_render = wh
    for o in hidden_objs:
        o.hide_render = False
    for c in hidden_cols:
        c.hide_render = False


def main() -> None:
    log(f"Fresh-opening {MASTER_PATH} (STRICTLY READ-ONLY)...")
    if not bpy.data.filepath:
        bpy.ops.wm.open_mainfile(filepath=str(MASTER_PATH))
    scene = bpy.context.scene
    root_col = scene.collection

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    by_id = {a["id"]: a for a in manifest["assets"]}
    col_to_id = {a["collection"]: a["id"] for a in manifest["assets"]}
    gis = json.loads(GIS_PATH.read_text(encoding="utf-8"))
    gis_by_fid = {}
    for f in gis["features"]:
        fid = f["attributes"].get("FID")
        rings = (f.get("geometry") or {}).get("rings") or []
        if rings:
            gis_by_fid[fid] = [[ll_to_xy(lat, lon) for lon, lat in r] for r in rings]

    # 1. Master integrity checks
    missing_libs = []
    non_relative_libs = []
    for lib in bpy.data.libraries:
        if not lib.filepath.startswith("//"):
            non_relative_libs.append(lib.filepath)
        if not Path(bpy.path.abspath(lib.filepath)).is_file():
            missing_libs.append(lib.filepath)

    pgsc_ok = any(c.name == "MasterOverride_NorthwesternParkingGarage_PGSC" and not c.hide_render for c in root_col.children)
    placement_objs = [o for o in scene.objects if o.name.startswith("Placement_") and o.instance_type == "COLLECTION"]

    # Check duplicate links / root-linked VA2 or KFPC
    root_child_names = [c.name for c in root_col.children]
    va2_still_in_root = "Asset_massing_veterinary_animal_isolation_building_2_ebb4142" in root_child_names
    kfpc_in_root = "Asset_massing_purdue_football_performance_complex_f106c29" in root_child_names

    # 2. Index ALL active building entries
    entries = []
    for o in placement_objs:
        if o.instance_collection is None:
            continue
        aid = o.get("asset_id") or o.name[len("Placement_"):]
        bb = fast_bbox(o.instance_collection, o.matrix_world)
        entries.append((aid, "placement", o, o.instance_collection, o.matrix_world.copy(), bb))
    for c in root_col.children:
        if c.name.startswith("Site_") or c.name in {"Asset_campus_site", "Linked_Engineering_Mall_Patch"}:
            continue
        aid = col_to_id.get(c.name, c.name)
        bb = fast_bbox(c, Matrix.Identity(4))
        entries.append((aid, "direct", None, c, Matrix.Identity(4), bb))

    # 3. Check Centennial Mall / Bell Tower / WALC zone (radius 180m) for ANY intruders
    BELL_XY = (-31.1216, -12.9836)
    WALC_XY = (28.9300, -1.2200)
    KFPC_XY = (-261.0447, 982.3368)
    VA2_XY = (-201.1700, -948.4519)

    bell_entry = next(e for e in entries if e[0] == "bell_tower")
    walc_entry = next(e for e in entries if e[0] == "walc")
    kfpc_entry = next(e for e in entries if e[0] == "massing_purdue_football_performance_complex_f106c29")
    va2_entry = next(e for e in entries if e[0] == "massing_veterinary_animal_isolation_building_2_ebb4142")
    rail_entry = next(e for e in entries if e[0] == "american_railway_building")

    def full_inspect(entry):
        aid, kind, marker, col, imat, bb = entry
        pts = get_world_verts(col, imat)
        zmin, zmax = float(pts[:, 2].min()), float(pts[:, 2].max())
        wall, wall_hull = slice_bbox_hull(pts, 0.5, 4.0)
        full, full_hull = slice_bbox_hull(pts, -100.0, 1000.0)
        return {
            "id": aid,
            "kind": kind,
            "marker_loc": [round(float(v), 6) for v in marker.location] if marker else None,
            "marker_rot_deg": [round(math.degrees(float(v)), 4) for v in marker.rotation_euler] if marker else None,
            "z_min_m": round(zmin, 4),
            "z_max_m": round(zmax, 4),
            "wall_slice": wall,
            "full_bbox": full,
            "_wall_hull": wall_hull,
            "_pts": pts,
        }

    bell_d = full_inspect(bell_entry)
    walc_d = full_inspect(walc_entry)
    kfpc_d = full_inspect(kfpc_entry)
    va2_d = full_inspect(va2_entry)
    rail_d = full_inspect(rail_entry)

    # Check ALL buildings within 120m of Bell Tower or WALC or (0,0)
    centennial_neighbors = []
    for e in entries:
        aid, kind, marker, col, imat, bb = e
        if bb is None:
            continue
        if min(aabb_pt_dist(bb, BELL_XY), aabb_pt_dist(bb, WALC_XY), aabb_pt_dist(bb, (0, 0))) <= 120.0:
            d = full_inspect(e)
            c_bell = 0.0 if aid == "bell_tower" else convex_poly_dist(d["_wall_hull"], bell_d["_wall_hull"])
            ov_bell = 0.0 if aid == "bell_tower" else poly_area(clip_convex(d["_wall_hull"], bell_d["_wall_hull"]))
            c_walc = 0.0 if aid == "walc" else convex_poly_dist(d["_wall_hull"], walc_d["_wall_hull"])
            ov_walc = 0.0 if aid == "walc" else poly_area(clip_convex(d["_wall_hull"], walc_d["_wall_hull"]))
            centennial_neighbors.append({
                "id": aid,
                "kind": kind,
                "c_bell_m": round(c_bell, 3),
                "ov_bell_m2": round(ov_bell, 3),
                "c_walc_m": round(c_walc, 3),
                "ov_walc_m2": round(ov_walc, 3),
                "wall_ctr": d["wall_slice"]["ctr_xy"],
                "z_range": [d["z_min_m"], d["z_max_m"]],
            })
    centennial_neighbors.sort(key=lambda x: x["c_bell_m"])

    # KFPC exact plinth check vs GIS FID 1202 (note: check both FID 1202 and FID 937 if present in gis_by_fid)
    kfpc_plinth_pts = get_world_verts(kfpc_entry[3], kfpc_entry[4], name_filter="plinth")
    if len(kfpc_plinth_pts) == 0:
        kfpc_plinth_pts = kfpc_d["_pts"]
    kfpc_plinth_bbox = [
        [round(float(kfpc_plinth_pts[:, 0].min()), 4), round(float(kfpc_plinth_pts[:, 0].max()), 4)],
        [round(float(kfpc_plinth_pts[:, 1].min()), 4), round(float(kfpc_plinth_pts[:, 1].max()), 4)],
        [round(float(kfpc_plinth_pts[:, 2].min()), 4), round(float(kfpc_plinth_pts[:, 2].max()), 4)],
    ]
    # Check KFPC neighbors at Ross-Ade within 100m
    kfpc_neighbors = []
    for e in entries:
        aid, kind, marker, col, imat, bb = e
        if aid == kfpc_entry[0] or bb is None:
            continue
        if aabb_pt_dist(bb, KFPC_XY) <= 130.0:
            d = full_inspect(e)
            dist = convex_poly_dist(d["_wall_hull"], kfpc_d["_wall_hull"])
            ov = poly_area(clip_convex(d["_wall_hull"], kfpc_d["_wall_hull"]))
            kfpc_neighbors.append({"id": aid, "dist_m": round(dist, 3), "ov_m2": round(ov, 3), "wall_ctr": d["wall_slice"]["ctr_xy"]})
    kfpc_neighbors.sort(key=lambda x: x["dist_m"])

    # VA2 exact check vs GIS FID 942 + Vet Med neighbors
    va2_gis_pts = [p for r in gis_by_fid.get(942, []) for p in r]
    va2_gis_bbox = [
        [round(min(p[0] for p in va2_gis_pts), 4), round(max(p[0] for p in va2_gis_pts), 4)],
        [round(min(p[1] for p in va2_gis_pts), 4), round(max(p[1] for p in va2_gis_pts), 4)],
    ] if va2_gis_pts else None
    va2_neighbors = []
    for e in entries:
        aid, kind, marker, col, imat, bb = e
        if aid == va2_entry[0] or bb is None:
            continue
        if aabb_pt_dist(bb, VA2_XY) <= 80.0:
            d = full_inspect(e)
            dist = convex_poly_dist(d["_wall_hull"], va2_d["_wall_hull"])
            ov = poly_area(clip_convex(d["_wall_hull"], va2_d["_wall_hull"]))
            va2_neighbors.append({"id": aid, "dist_m": round(dist, 3), "ov_m2": round(ov, 3), "wall_ctr": d["wall_slice"]["ctr_xy"]})
    va2_neighbors.sort(key=lambda x: x["dist_m"])

    # RAIL 2F/parapet check (Z in [4.0, 9.8]) vs GIS FID 107
    rail_upper, _ = slice_bbox_hull(rail_d["_pts"], 4.0, 9.8)
    rail_gis_pts = [p for r in gis_by_fid.get(107, []) for p in r]
    rail_gis_ctr = [
        round(0.5 * (min(p[0] for p in rail_gis_pts) + max(p[0] for p in rail_gis_pts)), 4),
        round(0.5 * (min(p[1] for p in rail_gis_pts) + max(p[1] for p in rail_gis_pts)), 4),
    ]
    rail_upper_err = round(math.hypot(rail_upper["ctr_xy"][0] - rail_gis_ctr[0], rail_upper["ctr_xy"][1] - rail_gis_ctr[1]), 4)

    # Check manifest consistency for all 5 buildings
    manifest_check = {}
    for bid, d in [
        ("bell_tower", bell_d),
        ("walc", walc_d),
        ("massing_purdue_football_performance_complex_f106c29", kfpc_d),
        ("massing_veterinary_animal_isolation_building_2_ebb4142", va2_d),
        ("american_railway_building", rail_d),
    ]:
        rec = by_id.get(bid, {})
        mxy = rec.get("placement_origin_xy_m")
        loc = d["marker_loc"]
        delta = round(math.hypot(mxy[0] - loc[0], mxy[1] - loc[1]), 6) if (mxy and loc) else None
        manifest_check[bid] = {
            "kind": rec.get("kind"),
            "master_visibility": rec.get("master_visibility"),
            "manifest_xy": mxy,
            "marker_loc": loc,
            "marker_vs_manifest_delta_m": delta,
        }

    # Render 2 fast independent verification top-down views
    render_fast_ortho(
        scene, -5.0, -10.0, 240.0,
        OUT_DIR / "independent_verify_centennial_topdown.png",
        {"SiteModule_precinct_centennial_walc", "SiteModule_precinct_engineering_mall", "SiteModule_precinct_memorial_mall_union"},
    )
    render_fast_ortho(
        scene, -270.0, 950.0, 280.0,
        OUT_DIR / "independent_verify_kfpc_ross_ade.png",
        {"SiteModule_precinct_north_athletics"},
    )

    result = {
        "master_integrity": {
            "blender_version": bpy.app.version_string,
            "library_count": len(bpy.data.libraries),
            "missing_library_count": len(missing_libs),
            "non_relative_library_count": len(non_relative_libs),
            "pgsc_override_ok": pgsc_ok,
            "placement_marker_count": len(placement_objs),
            "va2_still_direct_in_root": va2_still_in_root,
            "kfpc_still_direct_in_root": kfpc_in_root,
        },
        "centennial_neighbors_within_120m": centennial_neighbors,
        "kfpc_check": {
            "marker_loc": kfpc_d["marker_loc"],
            "marker_rot_deg": kfpc_d["marker_rot_deg"],
            "z_range": [kfpc_d["z_min_m"], kfpc_d["z_max_m"]],
            "plinth_bbox_m": kfpc_plinth_bbox,
            "full_bbox_xy": kfpc_d["full_bbox"]["bbox_xy"],
            "neighbors_within_130m": kfpc_neighbors,
        },
        "va2_check": {
            "marker_loc": va2_d["marker_loc"],
            "marker_rot_deg": va2_d["marker_rot_deg"],
            "z_range": [va2_d["z_min_m"], va2_d["z_max_m"]],
            "wall_slice": va2_d["wall_slice"],
            "gis_fid942_bbox_xy": va2_gis_bbox,
            "neighbors_within_80m": va2_neighbors,
        },
        "rail_check": {
            "marker_loc": rail_d["marker_loc"],
            "z_range": [rail_d["z_min_m"], rail_d["z_max_m"]],
            "upper_walls_z4_to_9_8": rail_upper,
            "gis_fid107_ctr_xy": rail_gis_ctr,
            "upper_walls_vs_fid107_err_m": rail_upper_err,
        },
        "manifest_check": manifest_check,
    }
    out_json = OUT_DIR / "independent_post_fix_verify.json"
    out_json.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)
    log(f"DONE independent post-fix verification -> {out_json}")


if __name__ == "__main__":
    main()
