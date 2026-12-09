"""Read-only Blender 5.3 pre-fix diagnostic for KFPC, RAIL, Bell Tower, Union Club Hotel,
Centennial Mall, and Ross-Ade Stadium / Athletic zone in purdue_campus_master.blend.

Strictly READ-ONLY on all .blend files. Writes ONLY to audit/alignment_10_of_10/bell_tower_walc_fix/.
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


def extract_collection_verts(col: bpy.types.Collection, inst_mat: Matrix, include_hidden: bool = False):
    cache: dict = {}
    local_chunks = []
    world_chunks = []
    per_obj = []
    for o in col.all_objects:
        if o.type not in {"MESH", "CURVE", "FONT"}:
            continue
        if not include_hidden and o.hide_render:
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
            lpts = pts @ lm[:3, :3].T + lm[:3, 3]
            wpts = pts @ wm[:3, :3].T + wm[:3, 3]
        else:
            lpts = np.array([tuple(lmat @ Vector(c)) for c in o.bound_box], dtype=np.float32)
            wpts = np.array([tuple(wmat @ Vector(c)) for c in o.bound_box], dtype=np.float32)
            nv = len(lpts)
        local_chunks.append(lpts)
        world_chunks.append(wpts)
        lmin, lmax = lpts.min(axis=0), lpts.max(axis=0)
        wmin, wmax = wpts.min(axis=0), wpts.max(axis=0)
        per_obj.append({
            "name": o.name,
            "type": o.type,
            "verts": int(nv),
            "hide_render": bool(o.hide_render),
            "local_bbox": [
                [round(float(lmin[0]), 4), round(float(lmax[0]), 4)],
                [round(float(lmin[1]), 4), round(float(lmax[1]), 4)],
                [round(float(lmin[2]), 4), round(float(lmax[2]), 4)],
            ],
            "world_bbox": [
                [round(float(wmin[0]), 4), round(float(wmax[0]), 4)],
                [round(float(wmin[1]), 4), round(float(wmax[1]), 4)],
                [round(float(wmin[2]), 4), round(float(wmax[2]), 4)],
            ],
        })
    if not world_chunks:
        return None, None, per_obj
    return np.vstack(local_chunks), np.vstack(world_chunks), per_obj


def bbox_from_pts(pts: np.ndarray) -> list[list[float]]:
    mn = pts.min(axis=0)
    mx = pts.max(axis=0)
    return [
        [round(float(mn[0]), 4), round(float(mx[0]), 4)],
        [round(float(mn[1]), 4), round(float(mx[1]), 4)],
        [round(float(mn[2]), 4), round(float(mx[2]), 4)],
    ]


def aabb_overlap_xy(a, b) -> float:
    ox = max(0.0, min(a[0][1], b[0][1]) - max(a[0][0], b[0][0]))
    oy = max(0.0, min(a[1][1], b[1][1]) - max(a[1][0], b[1][0]))
    return ox * oy


def aabb_dist_xy(a, b) -> float:
    dx = max(0.0, max(a[0][0] - b[0][1], b[0][0] - a[0][1]))
    dy = max(0.0, max(a[1][0] - b[1][1], b[1][0] - a[1][1]))
    return math.hypot(dx, dy)


def render_ortho_and_oblique(scene: bpy.types.Scene, specs: list[dict], keep_center: tuple[float, float], keep_radius: float):
    cx_ref, cy_ref = keep_center
    hidden_objs = []
    hidden_cols = []
    for obj in scene.objects:
        if obj.name.startswith("Placement_") and not obj.hide_render:
            if math.hypot(obj.location.x - cx_ref, obj.location.y - cy_ref) > keep_radius:
                obj.hide_render = True
                hidden_objs.append(obj)
    for col in scene.collection.children:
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
    sun_data = bpy.data.lights.new("Diag_Temp_Sun", type="SUN")
    sun_data.energy = 4.0
    sun_data.angle = math.radians(1.5)
    sun_obj = bpy.data.objects.new("Diag_Temp_Sun", sun_data)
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

    for sp in specs:
        cam_data = bpy.data.cameras.new("Diag_Cam")
        cam_data.clip_start = 0.5
        cam_data.clip_end = 5000.0
        cam_obj = bpy.data.objects.new("Diag_Cam", cam_data)
        scene.collection.objects.link(cam_obj)
        if sp["type"] == "ORTHO":
            cam_data.type = "ORTHO"
            cam_data.ortho_scale = sp["scale"]
            ox, oy = sp["center"]
            cam_obj.location = (ox, oy, 400.0)
            cam_obj.rotation_euler = (0.0, 0.0, 0.0)
        else:
            cam_data.type = "PERSP"
            cam_data.lens = sp.get("lens", 35.0)
            p_vec = Vector(sp["pos"])
            t_vec = Vector(sp["target"])
            cam_obj.location = p_vec
            cam_obj.rotation_euler = (t_vec - p_vec).to_track_quat("-Z", "Y").to_euler()
        scene.camera = cam_obj
        scene.render.resolution_x = sp["res_x"]
        scene.render.resolution_y = sp["res_y"]
        scene.render.resolution_percentage = 100
        scene.render.filepath = str(OUT_DIR / sp["filename"])
        log(f"Rendering {sp['filename']}...")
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


def main() -> None:
    import sys
    skip_render = "--no-render" in sys.argv
    log(f"Opening {MASTER_PATH} (STRICTLY READ-ONLY)...")
    if not bpy.data.filepath:
        bpy.ops.wm.open_mainfile(filepath=str(MASTER_PATH))
    scene = bpy.context.scene
    root_col = scene.collection
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest_by_id = {a["id"]: a for a in manifest["assets"]}
    col_to_id = {a["collection"]: a["id"] for a in manifest["assets"]}

    # Load GIS features
    gis = json.loads(GIS_PATH.read_text(encoding="utf-8"))
    feat_by_fid = {}
    for f in gis["features"]:
        geom = f.get("geometry") or {}
        rings_raw = geom.get("rings") or []
        if not rings_raw:
            continue
        fid = f["attributes"].get("FID")
        rings_xy = [[ll_to_xy(lat, lon) for lon, lat in r] for r in rings_raw]
        feat_by_fid[fid] = {
            "fid": fid,
            "abbr": f["attributes"].get("BLDG_ABBR"),
            "name": f["attributes"].get("BUILDING_N"),
            "rings_xy": rings_xy,
        }

    kfpc_geo = json.loads(KFPC_GEOJSON.read_text(encoding="utf-8"))
    kfpc_ring_raw = kfpc_geo["features"][0]["geometry"]["coordinates"][0]
    kfpc_gis_ring = [ll_to_xy(float(lat), float(lon)) for lon, lat, *_ in kfpc_ring_raw]
    if kfpc_gis_ring[0] == kfpc_gis_ring[-1]:
        kfpc_gis_ring.pop()
    kfpc_gis_pts = np.array(kfpc_gis_ring, dtype=np.float64)
    kfpc_gis_min = kfpc_gis_pts.min(axis=0)
    kfpc_gis_max = kfpc_gis_pts.max(axis=0)
    kfpc_gis_mid = 0.5 * (kfpc_gis_min + kfpc_gis_max)

    # 1. Detailed inspection of KFPC
    log("=== 1. KFPC Detailed Inspection ===")
    kfpc_marker = bpy.data.objects.get("Placement_massing_purdue_football_performance_complex_f106c29")
    kfpc_col = kfpc_marker.instance_collection
    kfpc_lpts, kfpc_wpts, kfpc_objs = extract_collection_verts(kfpc_col, kfpc_marker.matrix_world)
    kfpc_local_bbox = bbox_from_pts(kfpc_lpts)
    kfpc_world_bbox = bbox_from_pts(kfpc_wpts)

    # Find plinth object and any objects extending beyond main GIS width
    plinth_objs = [o for o in kfpc_objs if "plinth" in o["name"].lower() or "slab" in o["name"].lower() or "floor" in o["name"].lower()]
    west_outliers = sorted(kfpc_objs, key=lambda o: o["local_bbox"][0][0])[:10]
    east_outliers = sorted(kfpc_objs, key=lambda o: o["local_bbox"][0][1], reverse=True)[:10]

    # Exact plinth vertex match to GIS FID 1202
    plinth_match = {}
    plinth_bobj = next((o for o in kfpc_col.all_objects if "plinth" in o.name.lower()), None)
    if plinth_bobj is not None:
        cache = {}
        lmat = collection_local_matrix(plinth_bobj, cache)
        p_verts = np.array([tuple(lmat @ v.co) for v in plinth_bobj.data.vertices], dtype=np.float64)
        # Unique XY of plinth
        p_xy = p_verts[:, :2]
        p_min = p_xy.min(axis=0)
        p_max = p_xy.max(axis=0)
        p_mid = 0.5 * (p_min + p_max)
        # Solved placement so plinth matches GIS FID 1202 exactly (assuming rot=0)
        solved_xy = kfpc_gis_mid - p_mid
        # Compute exact nearest-vertex error at solved_xy (0 deg) vs (-261.044676, 982.336821)
        shifted_solved = p_xy + solved_xy
        err_solved = [float(np.min(np.linalg.norm(shifted_solved - gp, axis=1))) for gp in kfpc_gis_pts]
        naive_xy = np.array([-261.0446763075753, 982.3368211826471])
        shifted_naive = p_xy + naive_xy
        err_naive = [float(np.min(np.linalg.norm(shifted_naive - gp, axis=1))) for gp in kfpc_gis_pts]
        plinth_match = {
            "plinth_obj_name": plinth_bobj.name,
            "plinth_local_xy_bbox": [[round(float(p_min[0]), 6), round(float(p_max[0]), 6)], [round(float(p_min[1]), 6), round(float(p_max[1]), 6)]],
            "plinth_local_xy_mid": [round(float(p_mid[0]), 6), round(float(p_mid[1]), 6)],
            "plinth_local_z": [round(float(p_verts[:, 2].min()), 6), round(float(p_verts[:, 2].max()), 6)],
            "gis_fid1202_xy_bbox": [[round(float(kfpc_gis_min[0]), 6), round(float(kfpc_gis_max[0]), 6)], [round(float(kfpc_gis_min[1]), 6), round(float(kfpc_gis_max[1]), 6)]],
            "gis_fid1202_xy_mid": [round(float(kfpc_gis_mid[0]), 6), round(float(kfpc_gis_mid[1]), 6)],
            "solved_placement_xy_m": [round(float(solved_xy[0]), 6), round(float(solved_xy[1]), 6)],
            "max_vertex_err_at_solved_xy_m": round(max(err_solved), 6),
            "mean_vertex_err_at_solved_xy_m": round(float(np.mean(err_solved)), 6),
            "max_vertex_err_at_naive_261_xy_m": round(max(err_naive), 6),
            "mean_vertex_err_at_naive_261_xy_m": round(float(np.mean(err_naive)), 6),
            "solved_full_world_bbox_m": [
                [round(float(kfpc_local_bbox[0][0] + solved_xy[0]), 4), round(float(kfpc_local_bbox[0][1] + solved_xy[0]), 4)],
                [round(float(kfpc_local_bbox[1][0] + solved_xy[1]), 4), round(float(kfpc_local_bbox[1][1] + solved_xy[1]), 4)],
                kfpc_local_bbox[2],
            ],
        }
    log(f"KFPC plinth match: {json.dumps(plinth_match, indent=2)}")

    # 2. Detailed inspection of RAIL (american_railway_building)
    log("=== 2. RAIL Detailed Inspection ===")
    rail_marker = bpy.data.objects.get("Placement_american_railway_building")
    rail_col = rail_marker.instance_collection
    rail_lpts, rail_wpts, rail_objs = extract_collection_verts(rail_col, rail_marker.matrix_world)
    rail_local_bbox = bbox_from_pts(rail_lpts)
    rail_world_bbox = bbox_from_pts(rail_wpts)

    # Check wall slices at multiple heights for RAIL (to distinguish roof eaves/canopy from structural walls)
    rail_slices = {}
    for label, zlo, zhi in [("all", -10, 50), ("ground_0_to_0_5", -0.1, 0.5), ("wall_1_to_3", 1.0, 3.0), ("wall_0_5_to_4", 0.5, 4.0), ("upper_4_to_6", 4.0, 6.0), ("roof_6_to_10", 6.0, 10.5)]:
        m = (rail_wpts[:, 2] >= zlo) & (rail_wpts[:, 2] <= zhi)
        if m.any():
            sw = rail_wpts[m]
            sl = rail_lpts[m]
            rail_slices[label] = {
                "count": int(m.sum()),
                "world_xy": [[round(float(sw[:, 0].min()), 4), round(float(sw[:, 0].max()), 4)], [round(float(sw[:, 1].min()), 4), round(float(sw[:, 1].max()), 4)]],
                "world_dims": [round(float(sw[:, 0].max() - sw[:, 0].min()), 4), round(float(sw[:, 1].max() - sw[:, 1].min()), 4)],
                "world_ctr": [round(float(0.5 * (sw[:, 0].min() + sw[:, 0].max())), 4), round(float(0.5 * (sw[:, 1].min() + sw[:, 1].max())), 4)],
                "local_xy": [[round(float(sl[:, 0].min()), 4), round(float(sl[:, 0].max()), 4)], [round(float(sl[:, 1].min()), 4), round(float(sl[:, 1].max()), 4)]],
            }

    # Check FID 107 & FID 110 GIS
    f107 = feat_by_fid[107]["rings_xy"][0]
    f110 = feat_by_fid[110]["rings_xy"][0]
    f107_pts = np.array(f107, dtype=np.float64)
    f110_pts = np.array(f110, dtype=np.float64)
    rail_gis_107 = {
        "xy_bbox": [[round(float(f107_pts[:, 0].min()), 4), round(float(f107_pts[:, 0].max()), 4)], [round(float(f107_pts[:, 1].min()), 4), round(float(f107_pts[:, 1].max()), 4)]],
        "dims": [round(float(f107_pts[:, 0].max() - f107_pts[:, 0].min()), 4), round(float(f107_pts[:, 1].max() - f107_pts[:, 1].min()), 4)],
        "ctr": [round(float(0.5 * (f107_pts[:, 0].min() + f107_pts[:, 0].max())), 4), round(float(0.5 * (f107_pts[:, 1].min() + f107_pts[:, 1].max())), 4)],
    }
    rail_gis_110 = {
        "xy_bbox": [[round(float(f110_pts[:, 0].min()), 4), round(float(f110_pts[:, 0].max()), 4)], [round(float(f110_pts[:, 1].min()), 4), round(float(f110_pts[:, 1].max()), 4)]],
        "dims": [round(float(f110_pts[:, 0].max() - f110_pts[:, 0].min()), 4), round(float(f110_pts[:, 1].max() - f110_pts[:, 1].min()), 4)],
    }
    # Inspect key RAIL mesh objects (walls, masonry, foundation, roof)
    rail_wall_objs = [o for o in rail_objs if any(k in o["name"].lower() for k in ("wall", "brick", "masonry", "plinth", "base", "found", "body", "slab", "cornice", "roof", "annex", "equip", "porch", "entry", "step"))]
    log(f"RAIL marker: loc={[round(v, 4) for v in rail_marker.location]}, rot={[round(math.degrees(v), 4) for v in rail_marker.rotation_euler]}")
    log(f"RAIL slices: {json.dumps(rail_slices, indent=2)}")
    log(f"RAIL GIS 107: {rail_gis_107}")
    log(f"RAIL GIS 110: {rail_gis_110}")

    # 3. Bell Tower & WALC bounds
    log("=== 3. Bell Tower & WALC Bounds ===")
    bell_marker = bpy.data.objects.get("Placement_bell_tower")
    bell_lpts, bell_wpts, _ = extract_collection_verts(bell_marker.instance_collection, bell_marker.matrix_world)
    bell_info = {
        "marker_loc": [round(float(v), 6) for v in bell_marker.location],
        "marker_rot_deg": [round(math.degrees(float(v)), 4) for v in bell_marker.rotation_euler],
        "local_bbox": bbox_from_pts(bell_lpts),
        "world_bbox": bbox_from_pts(bell_wpts),
        "manifest_local_bounds_m": manifest_by_id["bell_tower"].get("local_bounds_m"),
        "manifest_bounds_world_m": manifest_by_id["bell_tower"].get("bounds_world_m"),
    }
    log(f"Bell Tower: {json.dumps(bell_info, indent=2)}")

    # 4. Union Club Hotel (0,0) anomaly inspection
    log("=== 4. Union Club Hotel Inspection ===")
    uch_col = bpy.data.collections.get("Asset_massing_union_club_hotel_0d22460")
    uch_info = {"found": uch_col is not None, "objects": []}
    if uch_col is not None:
        _, _, uch_objs = extract_collection_verts(uch_col, Matrix.Identity(4), include_hidden=True)
        for o in uch_col.all_objects:
            if o.type not in {"MESH", "CURVE", "FONT"}:
                uch_info["objects"].append({
                    "name": o.name, "type": o.type,
                    "location": [round(float(v), 4) for v in o.location],
                    "parent": o.parent.name if o.parent else None,
                })
        uch_info["mesh_objects"] = uch_objs
        # Highlight any object with X < 100 or Y > -100
        uch_info["near_origin_objects"] = [
            o for o in uch_objs
            if o["world_bbox"][0][0] < 100.0 or o["world_bbox"][1][1] > -100.0
        ]
    log(f"Union Club Hotel near-origin objects: {json.dumps(uch_info.get('near_origin_objects'), indent=2)}")

    # 5. Campus-wide scan: Ross-Ade / Athletic Zone + Centennial Mall + Any manifest mismatch / zero-origin
    log("=== 5. Campus-wide & Ross-Ade / Centennial Mall Scan ===")
    all_entries = []
    for obj in scene.objects:
        if obj.instance_type == "COLLECTION" and obj.instance_collection is not None:
            col = obj.instance_collection
            aid = obj.get("asset_id") or (obj.name[len("Placement_"):] if obj.name.startswith("Placement_") else obj.name)
            all_entries.append((aid, "instance", obj.name, col, obj.matrix_world.copy(), obj))
    for col in root_col.children:
        if col.name.startswith("Site_") or col.name in {"Asset_campus_site", "Linked_Engineering_Mall_Patch"}:
            continue
        aid = col_to_id.get(col.name, col.name)
        all_entries.append((aid, "direct", None, col, Matrix.Identity(4), None))

    ross_ade_zone = []
    centennial_zone = []
    manifest_mismatches = []
    kfpc_solved_bbox = plinth_match.get("solved_full_world_bbox_m")

    for aid, skind, mname, col, imat, marker in all_entries:
        cache = {}
        xmin = ymin = zmin = float("inf")
        xmax = ymax = zmax = float("-inf")
        any_pt = False
        for o in col.all_objects:
            if o.type not in {"MESH", "CURVE", "FONT"} or o.hide_render:
                continue
            wmat = imat @ collection_local_matrix(o, cache)
            for corner in o.bound_box:
                p = wmat @ Vector(corner)
                any_pt = True
                xmin = min(xmin, p.x); xmax = max(xmax, p.x)
                ymin = min(ymin, p.y); ymax = max(ymax, p.y)
                zmin = min(zmin, p.z); zmax = max(zmax, p.z)
        if not any_pt:
            continue
        bb = [[round(xmin, 3), round(xmax, 3)], [round(ymin, 3), round(ymax, 3)], [round(zmin, 3), round(zmax, 3)]]
        cx, cy = 0.5 * (xmin + xmax), 0.5 * (ymin + ymax)
        mrec = manifest_by_id.get(aid)
        rec = {
            "id": aid,
            "collection": col.name,
            "source_kind": skind,
            "marker_name": mname,
            "marker_loc": [round(float(v), 4) for v in marker.location] if marker else None,
            "marker_rot_deg": [round(math.degrees(float(v)), 3) for v in marker.rotation_euler] if marker else None,
            "world_bbox_m": bb,
            "centroid_xy": [round(cx, 3), round(cy, 3)],
            "dims_xy": [round(xmax - xmin, 3), round(ymax - ymin, 3)],
            "manifest_visibility": mrec.get("master_visibility") if mrec else None,
        }
        # Check manifest centroid mismatch (> 3.0m)
        if mrec and mrec.get("bounds_world_m"):
            mb = mrec["bounds_world_m"]
            mcx = 0.5 * (mb[0][0] + mb[0][1])
            mcy = 0.5 * (mb[1][0] + mb[1][1])
            d_man = math.hypot(cx - mcx, cy - mcy)
            if d_man > 3.0:
                manifest_mismatches.append({
                    "id": aid,
                    "actual_ctr": [round(cx, 2), round(cy, 2)],
                    "manifest_ctr": [round(mcx, 2), round(mcy, 2)],
                    "delta_m": round(d_man, 2),
                    "world_bbox_m": bb,
                })

        # Ross-Ade / KFPC zone: within 350m of KFPC target (-266, 982) or Ross-Ade (-403, 805)
        d_kfpc = math.hypot(cx - (-266.6), cy - 982.3)
        d_ra = math.hypot(cx - (-403.2), cy - 805.2)
        if min(d_kfpc, d_ra) <= 380.0:
            if kfpc_solved_bbox and aid != "massing_purdue_football_performance_complex_f106c29":
                rec["aabb_dist_to_solved_kfpc_m"] = round(aabb_dist_xy(bb, kfpc_solved_bbox), 3)
                rec["aabb_overlap_with_solved_kfpc_m2"] = round(aabb_overlap_xy(bb, kfpc_solved_bbox), 3)
            ross_ade_zone.append(rec)

        # Centennial Mall zone: within 180m of (0, 0)
        if math.hypot(cx, cy) <= 180.0:
            centennial_zone.append(rec)

    ross_ade_zone.sort(key=lambda r: r.get("aabb_dist_to_solved_kfpc_m", 999.0))
    log(f"Ross-Ade zone buildings: {len(ross_ade_zone)}; Centennial Mall buildings: {len(centennial_zone)}; Manifest mismatches >3m: {len(manifest_mismatches)}")
    for r in ross_ade_zone[:20]:
        log(f"  RA-ZONE: {r['id']:52s} dist_kfpc={r.get('aabb_dist_to_solved_kfpc_m', -1):6.2f}m ov={r.get('aabb_overlap_with_solved_kfpc_m2', 0):7.1f}m2 bbX={r['world_bbox_m'][0]} bbY={r['world_bbox_m'][1]} z={r['world_bbox_m'][2]}")
    if manifest_mismatches:
        log("Manifest mismatches > 3m:")
        for mm in manifest_mismatches:
            log(f"  MISMATCH: {mm}")

    # Save full JSON report
    out = {
        "master_filepath": str(MASTER_PATH),
        "blender_version": bpy.app.version_string,
        "library_count": len(bpy.data.libraries),
        "missing_libraries": [lib.filepath for lib in bpy.data.libraries if not Path(bpy.path.abspath(lib.filepath)).is_file()],
        "kfpc": {
            "marker_loc": [round(float(v), 6) for v in kfpc_marker.location],
            "marker_rot_deg": [round(math.degrees(float(v)), 4) for v in kfpc_marker.rotation_euler],
            "local_bbox": kfpc_local_bbox,
            "world_bbox": kfpc_world_bbox,
            "plinth_match": plinth_match,
            "plinth_and_slab_objs": plinth_objs[:20],
            "west_most_objs": west_outliers,
            "east_most_objs": east_outliers,
        },
        "rail": {
            "marker_loc": [round(float(v), 6) for v in rail_marker.location],
            "marker_rot_deg": [round(math.degrees(float(v)), 4) for v in rail_marker.rotation_euler],
            "local_bbox": rail_local_bbox,
            "world_bbox": rail_world_bbox,
            "slices": rail_slices,
            "gis_107": rail_gis_107,
            "gis_110": rail_gis_110,
            "key_objects": rail_wall_objs[:40],
        },
        "bell_tower": bell_info,
        "union_club_hotel": uch_info,
        "ross_ade_zone_buildings": ross_ade_zone,
        "centennial_zone_buildings": centennial_zone,
        "manifest_mismatches_gt_3m": manifest_mismatches,
    }
    (OUT_DIR / "pre_fix_diagnostics.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    log("Wrote pre_fix_diagnostics.json")

    if not skip_render:
        # Render BEFORE-fix Ross-Ade/KFPC destination + RAIL closeup (Centennial Mall before already exists in bell_tower_walc_audit!)
        render_ortho_and_oblique(
            scene,
            [
                {"filename": "before_ross_ade_topdown.png", "type": "ORTHO", "center": (-295.0, 910.0), "scale": 420.0, "res_x": 1024, "res_y": 1024},
            ],
            keep_center=(-295.0, 910.0),
            keep_radius=450.0,
        )
        render_ortho_and_oblique(
            scene,
            [
                {"filename": "before_rail_topdown.png", "type": "ORTHO", "center": (80.0, 58.0), "scale": 90.0, "res_x": 960, "res_y": 960},
            ],
            keep_center=(80.0, 58.0),
            keep_radius=240.0,
        )
    log("DONE pre_fix_inspect.py!")


if __name__ == "__main__":
    main()
