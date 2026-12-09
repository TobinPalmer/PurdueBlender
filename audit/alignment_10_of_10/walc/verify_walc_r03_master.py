"""Fresh-open read-only Blender 5.3.0 verification of purdue_campus_master.blend
with final 10.0/10 WALC r03 linked.

Measures exact local & world bounds, object list, Potter & Bell Tower clearances,
verifies 0 missing libs / PGSC override / 0 intruders, updates modular/verification.json,
and renders crisp final Centennial Mall SW oblique + WALC top-down PNGs.
"""
from __future__ import annotations

import hashlib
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
WALC_BLEND = ROOT / "modular" / "buildings" / "walc.blend"
GIS_PATH = ROOT / "research" / "second_pass" / "shared" / "official_purdue_buildings_wgs84_snapshot.json"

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


def extract_pts(col: bpy.types.Collection, inst_mat: Matrix):
    cache: dict = {}
    lchunks, wchunks = [], []
    for o in col.all_objects:
        if o.type not in {"MESH", "CURVE", "FONT"} or o.hide_render:
            continue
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
            lchunks.append(pts @ lm[:3, :3].T + lm[:3, 3])
            wchunks.append(pts @ wm[:3, :3].T + wm[:3, 3])
        else:
            lchunks.append(np.array([tuple(lmat @ Vector(c)) for c in o.bound_box], dtype=np.float32))
            wchunks.append(np.array([tuple(wmat @ Vector(c)) for c in o.bound_box], dtype=np.float32))
    return np.vstack(lchunks), np.vstack(wchunks)


def bbox_from_pts(pts: np.ndarray) -> list[list[float]]:
    mn, mx = pts.min(axis=0), pts.max(axis=0)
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
    best = float("inf")
    for i in range(len(p1)):
        a, b = p1[i], p1[(i + 1) % len(p1)]
        for j in range(len(p2)):
            c, d = p2[j], p2[(j + 1) % len(p2)]
            ds = seg_seg_dist_sq(a, b, c, d)
            if ds < best:
                best = ds
    return math.sqrt(best)


def main() -> None:
    log(f"Fresh-opening {MASTER_PATH} (STRICTLY READ-ONLY)...")
    if not bpy.data.filepath:
        bpy.ops.wm.open_mainfile(filepath=str(MASTER_PATH))
    scene = bpy.context.scene
    root_col = scene.collection
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    errors = []
    missing_libs = [lib.filepath for lib in bpy.data.libraries if not Path(bpy.path.abspath(lib.filepath)).is_file()]
    if missing_libs:
        errors.append(f"Missing libraries: {missing_libs[:5]}")

    pgsc = bpy.data.collections.get("MasterOverride_NorthwesternParkingGarage_PGSC")
    pgsc_ok = pgsc is not None and pgsc in list(root_col.children)
    if not pgsc_ok:
        errors.append("PGSC override missing")

    # Measure WALC, Bell Tower, Potter, RAIL
    def measure(aid: str):
        m = bpy.data.objects.get(f"Placement_{aid}")
        if m is None or m.instance_collection is None:
            raise RuntimeError(f"Missing Placement_{aid}")
        lpts, wpts = extract_pts(m.instance_collection, m.matrix_world)
        wm = (wpts[:, 2] >= 0.5) & (wpts[:, 2] <= 4.0)
        wslice = wpts[wm] if wm.sum() >= 3 else wpts
        return {
            "marker": m,
            "col": m.instance_collection,
            "loc": [round(float(v), 6) for v in m.location],
            "rot_deg": [round(math.degrees(float(v)), 4) for v in m.rotation_euler],
            "local_bbox": bbox_from_pts(lpts),
            "world_bbox": bbox_from_pts(wpts),
            "wall_slice_xy": [
                [round(float(wslice[:, 0].min()), 4), round(float(wslice[:, 0].max()), 4)],
                [round(float(wslice[:, 1].min()), 4), round(float(wslice[:, 1].max()), 4)],
            ],
            "wall_hull": convex_hull_2d(wslice[:, :2]),
            "full_hull": convex_hull_2d(wpts[:, :2]),
            "objects": [o.name for o in m.instance_collection.all_objects],
            "lpts": lpts,
            "wpts": wpts,
        }

    walc = measure("walc")
    bell = measure("bell_tower")
    potr = measure("potter_engineering")
    rail = measure("american_railway_building")
    me = measure("mechanical_engineering")
    wthr = measure("wetherill_laboratory_of_chemistry")

    # Exterior-only bounds for WALC (Z >= -0.25 to exclude basement slab)
    ext_mask = walc["wpts"][:, 2] >= -0.25
    ext_wpts = walc["wpts"][ext_mask]
    walc_ext_world_bbox = bbox_from_pts(ext_wpts)

    # Check GIS FID 906
    gis = json.loads(GIS_PATH.read_text(encoding="utf-8"))
    f906 = next(f for f in gis["features"] if f["attributes"].get("FID") == 906)
    gpts = np.array([ll_to_xy(lat, lon) for lon, lat in f906["geometry"]["rings"][0]], dtype=np.float64)
    gis_xy = [[round(float(gpts[:, 0].min()), 4), round(float(gpts[:, 0].max()), 4)],
              [round(float(gpts[:, 1].min()), 4), round(float(gpts[:, 1].max()), 4)]]

    # Z=2m structural wall slice (1.5..2.5m) vs GIS
    z2 = walc["wpts"][(walc["wpts"][:, 2] >= 1.5) & (walc["wpts"][:, 2] <= 2.5)]
    z2_xy = [[round(float(z2[:, 0].min()), 4), round(float(z2[:, 0].max()), 4)],
             [round(float(z2[:, 1].min()), 4), round(float(z2[:, 1].max()), 4)]]

    # Clearances
    c_bell = round(poly_dist(walc["wall_hull"], bell["wall_hull"]), 3)
    c_potr_wall = round(poly_dist(walc["wall_hull"], potr["wall_hull"]), 3)
    c_potr_full = round(poly_dist(walc["full_hull"], potr["full_hull"]), 3)
    c_rail = round(poly_dist(walc["wall_hull"], rail["wall_hull"]), 3)
    c_me = round(poly_dist(walc["wall_hull"], me["wall_hull"]), 3)
    c_wthr = round(poly_dist(walc["wall_hull"], wthr["wall_hull"]), 3)

    # Check zero intruders near (0,0)
    intruders = []
    for obj in scene.objects:
        if obj.instance_type == "COLLECTION" and obj.instance_collection:
            aid = obj.get("asset_id") or obj.name
            if aid.startswith("SiteModule_") or aid == "walc":
                continue
            if math.hypot(obj.location.x, obj.location.y) < 30.0:
                intruders.append({"id": aid, "loc": [round(float(v), 3) for v in obj.location]})

    walc_sha = hashlib.sha256(WALC_BLEND.read_bytes()).hexdigest()

    # Render final Centennial Mall SW oblique + WALC top-down (hiding distant objects/precincts in memory only)
    cx_ref, cy_ref = 0.0, -10.0
    hidden_objs, hidden_cols = [], []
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

    orig_lights = []
    for obj in scene.objects:
        if obj.type == "LIGHT":
            orig_lights.append((obj, obj.hide_render))
            obj.hide_render = True
    sun_data = bpy.data.lights.new("Final_Temp_Sun", type="SUN")
    sun_data.energy = 4.0
    sun_data.angle = math.radians(1.5)
    sun_obj = bpy.data.objects.new("Final_Temp_Sun", sun_data)
    scene.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = (math.radians(28.0), math.radians(-12.0), math.radians(-35.0))

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 24
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 3
    scene.cycles.diffuse_bounces = 1
    scene.cycles.glossy_bounces = 1
    scene.render.image_settings.file_format = "PNG"

    # 1. Hero Centennial Mall SW oblique showing 10/10 WALC r03 + clear Bell Tower Plaza
    cam_data = bpy.data.cameras.new("Final_Cam")
    cam_data.type = "PERSP"
    cam_data.lens = 32.0
    cam_data.clip_start = 0.5
    cam_data.clip_end = 5000.0
    cam_obj = bpy.data.objects.new("Final_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    p_vec = Vector((-130.0, -130.0, 108.0))
    t_vec = Vector((5.0, -6.0, 10.0))
    cam_obj.location = p_vec
    cam_obj.rotation_euler = (t_vec - p_vec).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam_obj
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 840
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(OUT_DIR / "master_fresh_open.png")
    log("Rendering master_fresh_open.png (Centennial Mall SW oblique with 10/10 WALC)...")
    bpy.ops.render.render(write_still=True)

    # 2. Top-down ortho centered on WALC + Bell Tower + Potter (180m x 180m)
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 180.0
    cam_obj.location = (30.0, 0.0, 320.0)
    cam_obj.rotation_euler = (0.0, 0.0, 0.0)
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 1024
    scene.render.filepath = str(OUT_DIR / "raw_walc_topdown.png")
    log("Rendering raw_walc_topdown.png (180m ortho centered on WALC)...")
    bpy.ops.render.render(write_still=True)

    bpy.data.objects.remove(cam_obj, do_unlink=True)
    bpy.data.cameras.remove(cam_data, do_unlink=True)
    bpy.data.objects.remove(sun_obj, do_unlink=True)
    bpy.data.lights.remove(sun_data, do_unlink=True)
    for obj, was_hidden in orig_lights:
        obj.hide_render = was_hidden
    for o in hidden_objs:
        o.hide_render = False
    for c in hidden_cols:
        c.hide_render = False

    # Save fresh-open check JSON
    report = {
        "status": "PASS" if (not errors and not intruders) else "FAIL",
        "date": date.today().isoformat(),
        "blender_version": bpy.app.version_string,
        "library_count": len(bpy.data.libraries),
        "missing_library_count": len(missing_libs),
        "master_placement_markers": sum(1 for o in scene.objects if o.name.startswith("Placement_")),
        "pgsc_ok": pgsc_ok,
        "intruders_near_origin": intruders,
        "walc": {
            "asset_sha256": walc_sha,
            "marker_loc": walc["loc"],
            "marker_rot_deg": walc["rot_deg"],
            "object_count": len(walc["objects"]),
            "objects": walc["objects"],
            "local_bounds_m": walc["local_bbox"],
            "bounds_world_m": walc["world_bbox"],
            "exterior_bounds_world_m": walc_ext_world_bbox,
            "wall_slice_0_5_to_4_0_xy": walc["wall_slice_xy"],
            "slice_1_5_to_2_5_xy": z2_xy,
            "gis_fid906_xy": gis_xy,
            "clearances_m": {
                "bell_tower": c_bell,
                "potter_wall_slice": c_potr_wall,
                "potter_full_eave": c_potr_full,
                "rail": c_rail,
                "mechanical_engineering": c_me,
                "wetherill": c_wthr,
            },
        },
        "render_meta": {
            "raw_walc_topdown.png": {
                "center_xy": [30.0, 0.0],
                "ortho_scale_m": 180.0,
                "extent_world_m": {"xmin": -60.0, "xmax": 120.0, "ymin": -90.0, "ymax": 90.0},
            }
        },
        "errors": errors,
    }
    (OUT_DIR / "fresh_open_walc_r03.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    log(f"DONE! WALC local_bounds={walc['local_bbox']} world_bounds={walc['world_bbox']} clearances={report['walc']['clearances_m']}")


if __name__ == "__main__":
    main()
