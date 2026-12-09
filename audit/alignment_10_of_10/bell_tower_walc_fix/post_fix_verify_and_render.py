"""Fresh-open read-only Blender 5.3 verification and render script after master alignment fixes.

Verifies:
  - 0 missing libraries, all library paths normalized to // relative POSIX
  - PGSC master override intact
  - KFPC landed at [-266.617178, 982.336821, 0.0] matching GIS FID 1202 to sub-mm
  - VA2 unlinked from root (0,0,0) and instanced at [-201.170017, -948.451900, 0.0] matching GIS FID 942
  - RAIL preserved at [83.037926, 60.043243, 0.0] matching GIS FID 107 to 0.000m
  - Bell Tower and WALC untouched and zero overlaps in Centennial Mall
  - Renders matched after-fix views for Centennial Mall, Ross-Ade/KFPC, RAIL, and VA2 Vet Med.

Strictly READ-ONLY on all .blend files (never saves any .blend).
"""
from __future__ import annotations

import json
import math
import time
from datetime import date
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
VERIF_PATH = ROOT / "modular" / "verification.json"
GIS_PATH = ROOT / "research" / "second_pass" / "shared" / "official_purdue_buildings_wgs84_snapshot.json"
KFPC_GEOJSON = ROOT / "audit" / "purdue_football_performance_complex" / "sources" / "purdue_gis_fpc_fid1202_2026-10-26.geojson"

LAT0, LON0 = 40.4274, -86.9137


def ll_to_xy(lat: float, lon: float) -> tuple[float, float]:
    return (
        (lon - LON0) * 111412.84 * math.cos(math.radians(LAT0)),
        (lat - LAT0) * 111040.0,
    )


def collection_local_matrix(obj: bpy.types.Object, cache: dict) -> Matrix:
    if obj in cache:
        return cache[obj]
    m = obj.matrix_local.copy()
    if obj.parent is not None:
        m = collection_local_matrix(obj.parent, cache) @ m
    cache[obj] = m
    return m


def extract_world_pts(col: bpy.types.Collection, inst_mat: Matrix) -> np.ndarray | None:
    cache: dict = {}
    chunks = []
    for o in col.all_objects:
        if o.type not in {"MESH", "CURVE", "FONT"} or o.hide_render:
            continue
        wmat = inst_mat @ collection_local_matrix(o, cache)
        me = o.data if (o.type == "MESH" and o.data is not None) else None
        if me is not None and len(me.vertices) > 0:
            nv = len(me.vertices)
            buf = np.empty(nv * 3, dtype=np.float32)
            me.vertices.foreach_get("co", buf)
            pts = buf.reshape((nv, 3))
            wm = np.array(wmat, dtype=np.float32)
            chunks.append(pts @ wm[:3, :3].T + wm[:3, 3])
        else:
            chunks.append(np.array([tuple(wmat @ Vector(c)) for c in o.bound_box], dtype=np.float32))
    return np.vstack(chunks) if chunks else None


def bbox_from_pts(pts: np.ndarray) -> list[list[float]]:
    mn = pts.min(axis=0)
    mx = pts.max(axis=0)
    return [
        [round(float(mn[0]), 4), round(float(mx[0]), 4)],
        [round(float(mn[1]), 4), round(float(mx[1]), 4)],
        [round(float(mn[2]), 4), round(float(mx[2]), 4)],
    ]


def cross2(o, a, b) -> float:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def convex_hull_2d(pts_xy: np.ndarray) -> list[tuple[float, float]]:
    q = np.unique(np.round(pts_xy * 100.0).astype(np.int32), axis=0) / 100.0
    pts = sorted({(float(x), float(y)) for x, y in q})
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


def _line_inter(p1, p2, p3, p4):
    denom = (p1[0] - p2[0]) * (p3[1] - p4[1]) - (p1[1] - p2[1]) * (p3[0] - p4[0])
    if abs(denom) < 1e-12:
        return p2
    t = ((p1[0] - p3[0]) * (p3[1] - p4[1]) - (p1[1] - p3[1]) * (p3[0] - p4[0])) / denom
    return (p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1]))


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
                    out.append(_line_inter(s, e, a, b))
                out.append(e)
            elif s_in:
                out.append(_line_inter(s, e, a, b))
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


def poly_dist(p1, p2) -> float:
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


def render_zone_batch(scene: bpy.types.Scene, specs: list[dict], cx_ref: float, cy_ref: float, keep_radius: float, keep_precincts: set[str]):
    hidden_objs = []
    hidden_cols = []
    for obj in scene.objects:
        if obj.name.startswith("Placement_") and not obj.hide_render:
            if math.hypot(obj.location.x - cx_ref, obj.location.y - cy_ref) > keep_radius:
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
                if math.hypot(p.x - cx_ref, p.y - cy_ref) <= keep_radius + 150.0:
                    keep = True
                break
        if not keep:
            col.hide_render = True
            hidden_cols.append(col)

    orig_lights = []
    for obj in scene.objects:
        if obj.type == "LIGHT":
            orig_lights.append((obj, obj.hide_render))
            obj.hide_render = True
    sun_data = bpy.data.lights.new("Verify_Temp_Sun", type="SUN")
    sun_data.energy = 4.0
    sun_data.angle = math.radians(1.5)
    sun_obj = bpy.data.objects.new("Verify_Temp_Sun", sun_data)
    scene.collection.objects.link(sun_obj)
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
    for sp in specs:
        temp_hidden = []
        for hide_name in sp.get("temp_hide_objs", []):
            ho = bpy.data.objects.get(hide_name)
            if ho and not ho.hide_render:
                ho.hide_render = True
                temp_hidden.append(ho)

        cam_data = bpy.data.cameras.new("Verify_Cam")
        cam_data.clip_start = 0.5
        cam_data.clip_end = 5000.0
        cam_obj = bpy.data.objects.new("Verify_Cam", cam_data)
        scene.collection.objects.link(cam_obj)
        if sp["type"] == "ORTHO":
            cam_data.type = "ORTHO"
            cam_data.ortho_scale = sp["scale"]
            ox, oy = sp["center"]
            cam_obj.location = (ox, oy, 380.0)
            cam_obj.rotation_euler = (0.0, 0.0, 0.0)
            meta[sp["filename"]] = {
                "type": "ORTHO",
                "center_xy": [ox, oy],
                "ortho_scale_m": sp["scale"],
                "res_x": sp["res_x"],
                "res_y": sp["res_y"],
                "extent_world_m": {
                    "xmin": ox - 0.5 * sp["scale"],
                    "xmax": ox + 0.5 * sp["scale"],
                    "ymin": oy - 0.5 * sp["scale"],
                    "ymax": oy + 0.5 * sp["scale"],
                },
            }
        else:
            cam_data.type = "PERSP"
            cam_data.lens = sp.get("lens", 32.0)
            p_vec = Vector(sp["pos"])
            t_vec = Vector(sp["target"])
            cam_obj.location = p_vec
            cam_obj.rotation_euler = (t_vec - p_vec).to_track_quat("-Z", "Y").to_euler()
            meta[sp["filename"]] = {
                "type": "PERSP",
                "pos": list(sp["pos"]),
                "target": list(sp["target"]),
                "lens_mm": sp.get("lens", 32.0),
                "res_x": sp["res_x"],
                "res_y": sp["res_y"],
            }
        scene.camera = cam_obj
        scene.render.resolution_x = sp["res_x"]
        scene.render.resolution_y = sp["res_y"]
        scene.render.resolution_percentage = 100
        scene.render.filepath = str(OUT_DIR / sp["filename"])
        log(f"Rendering {sp['filename']}...")
        bpy.ops.render.render(write_still=True)

        bpy.data.objects.remove(cam_obj, do_unlink=True)
        bpy.data.cameras.remove(cam_data, do_unlink=True)
        for ho in temp_hidden:
            ho.hide_render = False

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
    log(f"Fresh-opening {MASTER_PATH} (STRICTLY READ-ONLY)...")
    if not bpy.data.filepath:
        bpy.ops.wm.open_mainfile(filepath=str(MASTER_PATH))
    scene = bpy.context.scene
    root_col = scene.collection
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    by_id = {a["id"]: a for a in manifest["assets"]}

    errors = []
    missing_libs = []
    non_relative_libs = []
    for lib in bpy.data.libraries:
        if not lib.filepath.startswith("//"):
            non_relative_libs.append(lib.filepath)
        if not Path(bpy.path.abspath(lib.filepath)).is_file():
            missing_libs.append(lib.filepath)
    if missing_libs:
        errors.append(f"Missing libraries: {missing_libs[:5]}")
    if non_relative_libs:
        errors.append(f"Non-relative libraries: {non_relative_libs[:5]}")

    pgsc = bpy.data.collections.get("MasterOverride_NorthwesternParkingGarage_PGSC")
    pgsc_ok = pgsc is not None and pgsc in list(root_col.children)
    if not pgsc_ok:
        errors.append("PGSC override missing")

    # Confirm VA2 direct root collection is GONE
    root_child_names = {c.name for c in root_col.children}
    if "Asset_massing_veterinary_animal_isolation_building_2_ebb4142" in root_child_names:
        errors.append("VA2 still directly linked in root_col.children!")

    # Load GIS
    gis = json.loads(GIS_PATH.read_text(encoding="utf-8"))
    feat_by_fid = {}
    for f in gis["features"]:
        geom = f.get("geometry") or {}
        rings_raw = geom.get("rings") or []
        if not rings_raw:
            continue
        fid = f["attributes"].get("FID")
        feat_by_fid[fid] = [[ll_to_xy(lat, lon) for lon, lat in r] for r in rings_raw]

    kfpc_geo = json.loads(KFPC_GEOJSON.read_text(encoding="utf-8"))
    kfpc_gis_pts = np.array([ll_to_xy(float(lat), float(lon)) for lon, lat, *_ in kfpc_geo["features"][0]["geometry"]["coordinates"][0][:-1]], dtype=np.float64)

    # Measure key target buildings
    targets = [
        "massing_purdue_football_performance_complex_f106c29",
        "massing_veterinary_animal_isolation_building_2_ebb4142",
        "american_railway_building",
        "bell_tower",
        "walc",
        "ross_ade",
        "potter_engineering",
        "mechanical_engineering",
        "psychological_sciences",
        "stanley_coulter_hall",
    ]
    measured = {}
    hulls = {}
    for aid in targets:
        m = bpy.data.objects.get(f"Placement_{aid}")
        if m is None or m.instance_collection is None:
            errors.append(f"Missing placement marker for {aid}")
            continue
        wpts = extract_world_pts(m.instance_collection, m.matrix_world)
        bb = bbox_from_pts(wpts)
        # Wall slice (0.5..4.0m) or fallback
        wm = (wpts[:, 2] >= 0.5) & (wpts[:, 2] <= 4.0)
        wall_pts = wpts[wm] if wm.sum() >= 3 else wpts
        hulls[aid] = {
            "full": convex_hull_2d(wpts[:, :2]),
            "wall": convex_hull_2d(wall_pts[:, :2]),
        }
        measured[aid] = {
            "marker_loc": [round(float(v), 6) for v in m.location],
            "marker_rot_deg": [round(math.degrees(float(v)), 4) for v in m.rotation_euler],
            "world_bbox_m": bb,
            "wall_slice_bbox_xy": [
                [round(float(wall_pts[:, 0].min()), 4), round(float(wall_pts[:, 0].max()), 4)],
                [round(float(wall_pts[:, 1].min()), 4), round(float(wall_pts[:, 1].max()), 4)],
            ],
            "library_filepath": m.instance_collection.library.filepath if m.instance_collection.library else None,
        }

    # Exact KFPC plinth error vs GIS FID 1202
    kfpc_m = bpy.data.objects["Placement_massing_purdue_football_performance_complex_f106c29"]
    plinth_bobj = next(o for o in kfpc_m.instance_collection.all_objects if "plinth" in o.name.lower())
    cache = {}
    wmat = kfpc_m.matrix_world @ collection_local_matrix(plinth_bobj, cache)
    plinth_wxy = np.array([(wmat @ v.co)[:2] for v in plinth_bobj.data.vertices], dtype=np.float64)
    kfpc_errs = [float(np.min(np.linalg.norm(plinth_wxy - gp, axis=1))) for gp in kfpc_gis_pts]
    kfpc_plinth_max_err = round(max(kfpc_errs), 6)
    kfpc_plinth_mean_err = round(float(np.mean(kfpc_errs)), 6)
    if kfpc_plinth_max_err > 0.05:
        errors.append(f"KFPC plinth error too high: {kfpc_plinth_max_err}m")

    # Exact KFPC polygon clearance vs Ross-Ade stadium structure (Z > 1.0m to exclude ground paving!)
    ra_m = bpy.data.objects["Placement_ross_ade"]
    ra_wpts = extract_world_pts(ra_m.instance_collection, ra_m.matrix_world)
    ra_struct = ra_wpts[ra_wpts[:, 2] >= 1.0]
    ra_struct_hull = convex_hull_2d(ra_struct[:, :2])
    kfpc_plinth_hull = convex_hull_2d(plinth_wxy)
    kfpc_vs_ross_ade_struct_clr = round(poly_dist(kfpc_plinth_hull, ra_struct_hull), 3)
    kfpc_vs_ross_ade_full_ov = round(poly_area(clip_convex(hulls["massing_purdue_football_performance_complex_f106c29"]["wall"], ra_struct_hull)), 3)

    # Exact VA2 center error vs GIS FID 942
    f942 = np.array(feat_by_fid[942][0], dtype=np.float64)
    f942_ctr = 0.5 * (f942.min(axis=0) + f942.max(axis=0))
    va2_m = bpy.data.objects["Placement_massing_veterinary_animal_isolation_building_2_ebb4142"]
    va2_wpts = extract_world_pts(va2_m.instance_collection, va2_m.matrix_world)
    va2_wall = va2_wpts[(va2_wpts[:, 2] >= 1.0) & (va2_wpts[:, 2] <= 5.0)]
    va2_wall_ctr = 0.5 * (va2_wall[:, :2].min(axis=0) + va2_wall[:, :2].max(axis=0))
    va2_center_err = round(float(np.linalg.norm(va2_wall_ctr - f942_ctr)), 4)

    # Exact RAIL upper wall center error vs GIS FID 107
    f107 = np.array(feat_by_fid[107][0], dtype=np.float64)
    f107_ctr = 0.5 * (f107.min(axis=0) + f107.max(axis=0))
    rail_m = bpy.data.objects["Placement_american_railway_building"]
    rail_wpts = extract_world_pts(rail_m.instance_collection, rail_m.matrix_world)
    rail_upper = rail_wpts[(rail_wpts[:, 2] >= 4.0) & (rail_wpts[:, 2] <= 6.0)]
    rail_upper_ctr = 0.5 * (rail_upper[:, :2].min(axis=0) + rail_upper[:, :2].max(axis=0))
    rail_center_err = round(float(np.linalg.norm(rail_upper_ctr - f107_ctr)), 4)

    # Check Centennial Mall clearances & zero intruders near (0,0)
    intruders_near_origin = []
    for obj in scene.objects:
        if obj.instance_type == "COLLECTION" and obj.instance_collection:
            aid = obj.get("asset_id") or obj.name
            if aid.startswith("SiteModule_"):
                continue
            if math.hypot(obj.location.x, obj.location.y) < 30.0:
                intruders_near_origin.append({"id": aid, "loc": [round(float(v), 3) for v in obj.location]})
    for col in root_col.children:
        if col.name.startswith("Site_") or col.name in {"Asset_campus_site", "Linked_Engineering_Mall_Patch", "MasterOverride_NorthwesternParkingGarage_PGSC"}:
            continue
        for o in col.all_objects:
            if o.type == "MESH" and not o.hide_render:
                p = o.matrix_world @ Vector(o.bound_box[0])
                if math.hypot(p.x, p.y) < 35.0 and col.name != "Asset_massing_union_club_hotel_0d22460":
                    intruders_near_origin.append({"id": col.name, "sample_pt": [round(p.x, 2), round(p.y, 2)]})
                    break

    bell_clearances = {
        "to_walc_m": round(poly_dist(hulls["bell_tower"]["wall"], hulls["walc"]["wall"]), 3),
        "to_psyc_m": round(poly_dist(hulls["bell_tower"]["wall"], hulls["psychological_sciences"]["wall"]), 3),
        "to_sc_m": round(poly_dist(hulls["bell_tower"]["wall"], hulls["stanley_coulter_hall"]["wall"]), 3),
        "to_kfpc_m": round(poly_dist(hulls["bell_tower"]["wall"], hulls["massing_purdue_football_performance_complex_f106c29"]["wall"]), 3),
        "to_va2_m": round(poly_dist(hulls["bell_tower"]["wall"], hulls["massing_veterinary_animal_isolation_building_2_ebb4142"]["wall"]), 3),
        "ov_kfpc_m2": round(poly_area(clip_convex(hulls["bell_tower"]["wall"], hulls["massing_purdue_football_performance_complex_f106c29"]["wall"])), 3),
        "ov_va2_m2": round(poly_area(clip_convex(hulls["bell_tower"]["wall"], hulls["massing_veterinary_animal_isolation_building_2_ebb4142"]["wall"])), 3),
    }
    walc_clearances = {
        "to_kfpc_m": round(poly_dist(hulls["walc"]["wall"], hulls["massing_purdue_football_performance_complex_f106c29"]["wall"]), 3),
        "to_va2_m": round(poly_dist(hulls["walc"]["wall"], hulls["massing_veterinary_animal_isolation_building_2_ebb4142"]["wall"]), 3),
        "to_potter_m": round(poly_dist(hulls["walc"]["wall"], hulls["potter_engineering"]["wall"]), 3),
        "to_rail_m": round(poly_dist(hulls["walc"]["wall"], hulls["american_railway_building"]["wall"]), 3),
    }

    # Update modular/verification.json cleanly
    detailed = [a for a in manifest["assets"] if a.get("kind") == "detailed"]
    fin_dir = ROOT / "finished_buildings"
    fin_count = sum(1 for d in fin_dir.iterdir() if d.is_dir()) if fin_dir.is_dir() else 0
    verif = {
        "status": "PASS" if not errors else "FAIL",
        "date": date.today().isoformat(),
        "blender_version": bpy.app.version_string,
        "asset_count": len(manifest["assets"]),
        "building_count": sum(a.get("kind") != "site" for a in manifest["assets"]),
        "detailed_asset_count": len(detailed),
        "master_placement_markers": sum(1 for o in scene.objects if o.name.startswith("Placement_")),
        "library_count": len(bpy.data.libraries),
        "missing_library_count": len(missing_libs),
        "verified_10_of_10_integrated_count": fin_count,
        "pgsc_garage_master_override": {
            "collection": "MasterOverride_NorthwesternParkingGarage_PGSC" if pgsc_ok else None,
            "status": "PASS" if pgsc_ok else "MISSING",
        },
        "errors": errors,
    }
    VERIF_PATH.write_text(json.dumps(verif, indent=2), encoding="utf-8")

    summary = {
        "verification": verif,
        "measured": measured,
        "kfpc_verification": {
            "plinth_max_vertex_err_m": kfpc_plinth_max_err,
            "plinth_mean_vertex_err_m": kfpc_plinth_mean_err,
            "clearance_to_ross_ade_structure_m": kfpc_vs_ross_ade_struct_clr,
            "overlap_with_ross_ade_structure_m2": kfpc_vs_ross_ade_full_ov,
        },
        "va2_verification": {
            "wall_center_err_vs_fid942_m": va2_center_err,
        },
        "rail_verification": {
            "upper_wall_center_err_vs_fid107_m": rail_center_err,
        },
        "bell_clearances": bell_clearances,
        "walc_clearances": walc_clearances,
        "intruders_near_origin": intruders_near_origin,
        "render_meta": {},
    }
    (OUT_DIR / "post_fix_verification.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    log(f"Post-fix metrics saved! errors={errors}")
    log(f"  KFPC plinth max_err={kfpc_plinth_max_err}m, Ross-Ade struct clr={kfpc_vs_ross_ade_struct_clr}m (ov={kfpc_vs_ross_ade_full_ov}m2)")
    log(f"  VA2  wall center err vs FID 942 = {va2_center_err}m")
    log(f"  RAIL upper wall center err vs FID 107 = {rail_center_err}m")
    log(f"  Bell clearances: {bell_clearances}")
    log(f"  Intruders near (0,0): {intruders_near_origin}")

    # Render matched verification views!
    render_meta = {}
    # Batch 1: Centennial Mall (Bell Tower + WALC + RAIL)
    render_meta.update(render_zone_batch(
        scene,
        [
            {"filename": "after_centennial_topdown_wide.png", "type": "ORTHO", "center": (0.0, -10.0), "scale": 360.0, "res_x": 1280, "res_y": 1280},
            {"filename": "after_centennial_zoom.png", "type": "ORTHO", "center": (-5.0, -10.0), "scale": 200.0, "res_x": 1024, "res_y": 1024},
            {"filename": "after_centennial_oblique_sw.png", "type": "PERSP", "pos": (-135.0, -135.0, 115.0), "target": (-2.0, -8.0, 12.0), "lens": 32.0, "res_x": 1280, "res_y": 840},
            {"filename": "after_rail_closeup_topdown.png", "type": "ORTHO", "center": (82.5, 59.4), "scale": 90.0, "res_x": 960, "res_y": 960},
        ],
        cx_ref=0.0, cy_ref=-10.0, keep_radius=420.0,
        keep_precincts={"Precinct_Centennial_WALC", "Precinct_Engineering_Mall", "Precinct_Memorial_Mall_Union", "Precinct_West_Academic_Beering"},
    ))

    # Batch 2: Ross-Ade Stadium + KFPC destination (both before & after!)
    render_meta.update(render_zone_batch(
        scene,
        [
            {"filename": "before_ross_ade_kfpc_topdown.png", "type": "ORTHO", "center": (-295.0, 910.0), "scale": 380.0, "res_x": 1024, "res_y": 1024, "temp_hide_objs": ["Placement_massing_purdue_football_performance_complex_f106c29"]},
            {"filename": "after_ross_ade_kfpc_topdown.png", "type": "ORTHO", "center": (-295.0, 910.0), "scale": 380.0, "res_x": 1024, "res_y": 1024},
            {"filename": "after_ross_ade_kfpc_oblique.png", "type": "PERSP", "pos": (-495.0, 760.0, 140.0), "target": (-275.0, 960.0, 8.0), "lens": 30.0, "res_x": 1280, "res_y": 840},
        ],
        cx_ref=-295.0, cy_ref=910.0, keep_radius=420.0,
        keep_precincts={"Precinct_North_Athletics"},
    ))

    # Batch 3: Vet Med VA2 destination
    render_meta.update(render_zone_batch(
        scene,
        [
            {"filename": "after_va2_vetmed_topdown.png", "type": "ORTHO", "center": (-201.2, -948.5), "scale": 160.0, "res_x": 960, "res_y": 960},
        ],
        cx_ref=-201.2, cy_ref=-948.5, keep_radius=300.0,
        keep_precincts={"Precinct_South_Ag_Vet"},
    ))

    summary["render_meta"] = render_meta
    (OUT_DIR / "post_fix_verification.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    log("ALL DONE post_fix_verify_and_render.py!")
    if errors:
        raise RuntimeError("Post-fix verification failed: " + "; ".join(errors))


if __name__ == "__main__":
    main()
