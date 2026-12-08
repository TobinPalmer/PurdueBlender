"""Read-only Blender 5.3 exporter for audit/alignment_10_of_10/master_snapshot.json.

Run with:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b \
    "$(wslpath -w purdue_campus_master.blend)" \
    --python "$(wslpath -w scripts/export_master_alignment_snapshot.py)"

Strictly READ-ONLY on purdue_campus_master.blend (never saves the .blend file).
"""
from __future__ import annotations

import json
import math
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

t0 = time.time()


def log(msg: str) -> None:
    print(f"[{time.time() - t0:6.1f}s] {msg}", flush=True)


ROOT = Path(__file__).resolve().parents[1]
MODULAR = ROOT / "modular"
README_PATH = ROOT / "README.md"
MANIFEST_PATH = MODULAR / "manifest.json"
OUT_PATH = ROOT / "audit" / "alignment_10_of_10" / "master_snapshot.json"

FILE_STEM_TO_ID = {
    "physics_building_phys_3bf42f3": "physics_building",
}


# ---------------------------------------------------------------------------
# 2D computational geometry helpers (exact, dependency-free)
# ---------------------------------------------------------------------------

def cross2(o: tuple[float, float], a: tuple[float, float], b: tuple[float, float]) -> float:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def convex_hull_2d(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Andrew's monotone chain 2D convex hull in CCW order."""
    # Deduplicate on a 1mm grid to keep hulls fast and clean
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


def clip_poly_by_convex_ccw(
    subject: list[tuple[float, float]],
    clipper: list[tuple[float, float]],
) -> list[tuple[float, float]]:
    """Sutherland-Hodgman clipping of subject polygon against CCW convex clipper."""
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


def _line_intersect(
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    p4: tuple[float, float],
) -> tuple[float, float]:
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(denom) < 1e-12:
        return p2
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def poly_intersection_area(
    p1: list[tuple[float, float]],
    p2: list[tuple[float, float]],
) -> float:
    if len(p1) < 3 or len(p2) < 3:
        return 0.0
    inter = clip_poly_by_convex_ccw(p1, p2)
    return poly_area_2d(inter)


def _point_seg_dist_sq(
    px: float, py: float, ax: float, ay: float, bx: float, by: float
) -> float:
    dx = bx - ax
    dy = by - ay
    l2 = dx * dx + dy * dy
    if l2 <= 1e-12:
        return (px - ax) ** 2 + (py - ay) ** 2
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    qx = ax + t * dx
    qy = ay + t * dy
    return (px - qx) ** 2 + (py - qy) ** 2


def _seg_seg_dist_sq(
    a: tuple[float, float],
    b: tuple[float, float],
    c: tuple[float, float],
    d: tuple[float, float],
) -> float:
    # Fast check if segments intersect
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


def convex_poly_distance(
    p1: list[tuple[float, float]],
    p2: list[tuple[float, float]],
) -> float:
    """Exact minimum Euclidean distance between two CCW convex polygons (0 if overlapping)."""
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


def aabb_xy_gap(a: list[list[float]], b: list[list[float]]) -> float:
    dx = max(0.0, max(a[0][0] - b[0][1], b[0][0] - a[0][1]))
    dy = max(0.0, max(a[1][0] - b[1][1], b[1][0] - a[1][1]))
    return math.hypot(dx, dy)


def aabb_xy_overlaps(a: list[list[float]], b: list[list[float]], pad: float = 0.0) -> bool:
    return not (
        a[0][1] + pad < b[0][0]
        or b[0][1] + pad < a[0][0]
        or a[1][1] + pad < b[1][0]
        or b[1][1] + pad < a[1][0]
    )


# ---------------------------------------------------------------------------
# README & manifest parsing
# ---------------------------------------------------------------------------

def parse_readme() -> tuple[list[dict], dict[int, dict]]:
    text = README_PATH.read_text(encoding="utf-8")
    sec1_m = re.search(
        r"<!-- building-upgrades-table:start -->(.*?)<!-- building-upgrades-table:end -->",
        text,
        re.S,
    )
    sec2_m = re.search(
        r"<!-- alignment-table:start -->(.*?)<!-- alignment-table:end -->",
        text,
        re.S,
    )
    if not sec1_m or not sec2_m:
        raise RuntimeError("Missing README table markers")

    align_by_rank: dict[int, dict] = {}
    for line in sec2_m.group(1).splitlines():
        if not line.startswith("|"):
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 6 or not parts[0].isdigit():
            continue
        rank = int(parts[0])
        align_by_rank[rank] = {
            "master_placement_readme": parts[3],
            "position_status_readme": parts[4],
            "notes_readme": parts[5],
        }

    rows_10: list[dict] = []
    for line in sec1_m.group(1).splitlines():
        if not line.startswith("|") or "10.0/10" not in line:
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        if len(parts) < 4 or not parts[0].isdigit():
            continue
        rank = int(parts[0])
        asset_cell = parts[1]
        owner = parts[2]
        nm = re.match(r"\[([^\]]+)\]\(modular/(buildings/[^)]+\.blend)\)", asset_cell)
        if nm:
            name = nm.group(1)
            rel_file = nm.group(2)
            stem = Path(rel_file).stem
        else:
            name = asset_cell
            rel_file = None
            stem = None
        bid = FILE_STEM_TO_ID.get(stem, stem) if stem else None
        rows_10.append({
            "rank": rank,
            "name": name,
            "owner": owner,
            "file": rel_file,
            "file_stem": stem,
            "building_id": bid,
            **align_by_rank.get(rank, {}),
        })
    return rows_10, align_by_rank


# ---------------------------------------------------------------------------
# Blender scene geometry helpers
# ---------------------------------------------------------------------------

def collection_local_matrix(obj: bpy.types.Object, cache: dict) -> Matrix:
    if obj in cache:
        return cache[obj]
    m = obj.matrix_local.copy()
    if obj.parent is not None:
        m = collection_local_matrix(obj.parent, cache) @ m
    cache[obj] = m
    return m


def compute_fast_world_bbox(
    col: bpy.types.Collection,
    instance_matrix: Matrix,
) -> tuple[list[list[float]] | None, int, int]:
    objs = list(col.all_objects)
    mesh_objs = [o for o in objs if o.type in {"MESH", "CURVE", "FONT"} and not o.hide_render]
    cache: dict = {}
    xmin = ymin = zmin = float("inf")
    xmax = ymax = zmax = float("-inf")
    any_pt = False
    for o in mesh_objs:
        wmat = instance_matrix @ collection_local_matrix(o, cache)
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


def extract_evaluated_footprint(
    col: bpy.types.Collection,
    instance_matrix: Matrix,
) -> dict | None:
    objs = list(col.all_objects)
    mesh_objs = [o for o in objs if o.type in {"MESH", "CURVE", "FONT"} and not o.hide_render]
    cache: dict = {}
    all_chunks: list[np.ndarray] = []
    total_verts = 0

    for o in mesh_objs:
        wmat = instance_matrix @ collection_local_matrix(o, cache)
        me = o.data if (o.type == "MESH" and o.data is not None) else None

        if me is not None and len(me.vertices) > 0:
            nv = len(me.vertices)
            buf = np.empty(nv * 3, dtype=np.float32)
            me.vertices.foreach_get("co", buf)
            pts = buf.reshape((nv, 3))
            m_np = np.array(wmat, dtype=np.float32)
            wpts = pts @ m_np[:3, :3].T + m_np[:3, 3]
            all_chunks.append(wpts)
            total_verts += nv
        else:
            bb = np.array([tuple(wmat @ Vector(c)) for c in o.bound_box], dtype=np.float32)
            all_chunks.append(bb)

    if not all_chunks:
        return None

    pts_all = np.vstack(all_chunks)
    xmin, ymin, zmin = [float(v) for v in pts_all.min(axis=0)]
    xmax, ymax, zmax = [float(v) for v in pts_all.max(axis=0)]

    # Quantize XY to 5mm grid before 2D convex hull for speed
    q_all = np.unique(np.round(pts_all[:, :2] * 200.0).astype(np.int32), axis=0) / 200.0
    full_hull = convex_hull_2d([(float(x), float(y)) for x, y in q_all])

    zcol = pts_all[:, 2]
    wall_mask = (zcol >= 0.5) & (zcol <= 4.0)
    wall_source = "z_0.5_to_4.0"
    wall_arr = pts_all[wall_mask]
    if len(wall_arr) < 3:
        low_mask = (zcol >= 0.15) & (zcol <= 6.0)
        low_arr = pts_all[low_mask]
        if len(low_arr) >= 3:
            wall_arr = low_arr
            wall_source = "z_0.15_to_6.0_fallback"
        else:
            wall_arr = pts_all
            wall_source = "all_verts_fallback"

    q_wall = np.unique(np.round(wall_arr[:, :2] * 200.0).astype(np.int32), axis=0) / 200.0
    wall_hull = convex_hull_2d([(float(x), float(y)) for x, y in q_wall])
    wxmin, wymin = [float(v) for v in wall_arr[:, :2].min(axis=0)]
    wxmax, wymax = [float(v) for v in wall_arr[:, :2].max(axis=0)]

    return {
        "vertex_count": total_verts,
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
        "wall_slice_z_0_5_to_4_0": {
            "source": wall_source,
            "vertex_count": int(len(wall_arr)),
            "bbox_xy_m": [
                [round(wxmin, 4), round(wxmax, 4)],
                [round(wymin, 4), round(wymax, 4)],
            ],
            "centroid_xy_m": [
                round(0.5 * (wxmin + wxmax), 4),
                round(0.5 * (wymin + wymax), 4),
            ],
            "dims_xy_m": [
                round(wxmax - wxmin, 4),
                round(wymax - wymin, 4),
            ],
            "hull_xy_m": [[round(x, 3), round(y, 3)] for x, y in wall_hull],
            "hull_area_m2": round(poly_area_2d(wall_hull), 3),
        },
        "_full_hull_tuples": full_hull,
        "_wall_hull_tuples": wall_hull,
    }


# ---------------------------------------------------------------------------
# Spatial grid for site road/curb/sidewalk triangles
# ---------------------------------------------------------------------------

class TriangleGrid2D:
    def __init__(self, cell_size: float = 20.0) -> None:
        self.cell_size = cell_size
        self.tris: list[tuple[list[tuple[float, float]], tuple[float, float, float, float]]] = []
        self.grid: dict[tuple[int, int], list[int]] = {}

    def add_mesh_object(self, obj: bpy.types.Object, wmat: Matrix) -> int:
        if obj.type != "MESH" or obj.data is None:
            return 0
        me = obj.data
        me.calc_loop_triangles()
        verts_xy = [tuple((wmat @ v.co)[:2]) for v in me.vertices]
        added = 0
        cs = self.cell_size
        for lt in me.loop_triangles:
            p0 = verts_xy[lt.vertices[0]]
            p1 = verts_xy[lt.vertices[1]]
            p2 = verts_xy[lt.vertices[2]]
            # Ensure CCW orientation
            c = cross2(p0, p1, p2)
            if abs(c) < 1e-6:
                continue
            tri = [p0, p1, p2] if c > 0 else [p0, p2, p1]
            tx0 = min(p0[0], p1[0], p2[0])
            tx1 = max(p0[0], p1[0], p2[0])
            ty0 = min(p0[1], p1[1], p2[1])
            ty1 = max(p0[1], p1[1], p2[1])
            idx = len(self.tris)
            self.tris.append((tri, (tx0, tx1, ty0, ty1)))
            ix0, ix1 = int(math.floor(tx0 / cs)), int(math.floor(tx1 / cs))
            iy0, iy1 = int(math.floor(ty0 / cs)), int(math.floor(ty1 / cs))
            for ix in range(ix0, ix1 + 1):
                for iy in range(iy0, iy1 + 1):
                    self.grid.setdefault((ix, iy), []).append(idx)
            added += 1
        return added

    def query_hull(
        self,
        hull: list[tuple[float, float]],
        search_pad_m: float = 15.0,
    ) -> tuple[float, float | None]:
        """Returns (total_overlap_area_m2, min_distance_m_within_pad)."""
        if len(hull) < 3 or not self.tris:
            return 0.0, None
        hx0 = min(p[0] for p in hull)
        hx1 = max(p[0] for p in hull)
        hy0 = min(p[1] for p in hull)
        hy1 = max(p[1] for p in hull)
        cs = self.cell_size
        ix0 = int(math.floor((hx0 - search_pad_m) / cs))
        ix1 = int(math.floor((hx1 + search_pad_m) / cs))
        iy0 = int(math.floor((hy0 - search_pad_m) / cs))
        iy1 = int(math.floor((hy1 + search_pad_m) / cs))

        seen: set[int] = set()
        overlap_area = 0.0
        min_dist = float("inf")
        for ix in range(ix0, ix1 + 1):
            for iy in range(iy0, iy1 + 1):
                bucket = self.grid.get((ix, iy))
                if not bucket:
                    continue
                for tidx in bucket:
                    if tidx in seen:
                        continue
                    seen.add(tidx)
                    tri, (tx0, tx1, ty0, ty1) = self.tris[tidx]
                    # Fast AABB gap check
                    dx = max(0.0, max(hx0 - tx1, tx0 - hx1))
                    dy = max(0.0, max(hy0 - ty1, ty0 - hy1))
                    lb = math.hypot(dx, dy)
                    if lb == 0.0:
                        area = poly_intersection_area(tri, hull)
                        if area > 1e-6:
                            overlap_area += area
                            min_dist = 0.0
                            continue
                    if lb < min_dist and lb <= search_pad_m:
                        d = convex_poly_distance(tri, hull)
                        if d < min_dist:
                            min_dist = d
        return round(overlap_area, 3), (round(min_dist, 3) if min_dist < float("inf") else None)


# ---------------------------------------------------------------------------
# Main audit routine
# ---------------------------------------------------------------------------

def main() -> None:
    log("Script started; opening purdue_campus_master.blend...")
    master_path = ROOT / "purdue_campus_master.blend"
    if not bpy.data.filepath:
        bpy.ops.wm.open_mainfile(filepath=str(master_path))
    scene = bpy.context.scene
    root_col = scene.collection

    log(f"Opened master: {bpy.data.filepath} (libs={len(bpy.data.libraries)}, objs={len(scene.objects)})")

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    by_id = {a["id"]: a for a in manifest["assets"]}
    by_file = {a["file"]: a for a in manifest["assets"]}
    excluded_by_id = {a["id"]: a for a in manifest.get("excluded_assets", [])}
    rows_10, _ = parse_readme()
    log(f"Parsed {len(rows_10)} verified 10/10 buildings from README.md")

    # 1. Index ALL active building instances/collections in purdue_campus_master.blend
    master_buildings: dict[str, dict] = {}

    # 1a. Placement_<id> detailed instances
    for obj in scene.objects:
        if obj.name.startswith("Placement_") and obj.instance_type == "COLLECTION" and obj.instance_collection is not None:
            aid = obj.get("asset_id") or obj.name[len("Placement_"):]
            col = obj.instance_collection
            bbox, n_obj, n_mesh = compute_fast_world_bbox(col, obj.matrix_world)
            lib = col.library
            lib_path = lib.filepath if lib else None
            abs_ok = False
            if lib is not None:
                try:
                    abs_ok = Path(bpy.path.abspath(lib.filepath)).is_file()
                except Exception:
                    abs_ok = False
            master_buildings[aid] = {
                "id": aid,
                "master_link_kind": "detailed_instance",
                "col": col,
                "instance_matrix": obj.matrix_world.copy(),
                "marker_obj": obj,
                "library_filepath": lib_path,
                "library_file_exists": abs_ok,
                "fast_bbox_m": bbox,
                "object_count": n_obj,
                "mesh_count": n_mesh,
            }

    # 1b. Direct child collections in master (massing buildings + PGSC override)
    col_name_to_aid = {a["collection"]: a["id"] for a in manifest["assets"]}
    for col in root_col.children:
        if col.name == "Asset_campus_site" or col.name == "Linked_Engineering_Mall_Patch":
            continue
        aid = col_name_to_aid.get(col.name)
        if aid is None and col.name == "MasterOverride_NorthwesternParkingGarage_PGSC":
            aid = "MasterOverride_NorthwesternParkingGarage_PGSC"
        if aid is None:
            # Skip non-building collections if any
            if col.library is None:
                continue
            aid = col.name
        bbox, n_obj, n_mesh = compute_fast_world_bbox(col, Matrix.Identity(4))
        lib = col.library
        lib_path = lib.filepath if lib else None
        abs_ok = True if lib is None else Path(bpy.path.abspath(lib.filepath)).is_file()
        master_buildings[aid] = {
            "id": aid,
            "master_link_kind": "direct_collection" if lib is not None else "local_override",
            "col": col,
            "instance_matrix": Matrix.Identity(4),
            "marker_obj": None,
            "library_filepath": lib_path,
            "library_file_exists": abs_ok,
            "fast_bbox_m": bbox,
            "object_count": n_obj,
            "mesh_count": n_mesh,
        }

    log(f"Indexed {len(master_buildings)} active building collections/instances in master")

    # 2. Index road, curb, and sidewalk meshes from Asset_campus_site
    road_grid = TriangleGrid2D(cell_size=20.0)
    curb_grid = TriangleGrid2D(cell_size=20.0)
    sidewalk_grid = TriangleGrid2D(cell_size=20.0)

    road_names = {"Purdue_Road_Asphalt_Surface", "Purdue_Dedicated_Green_Bike_Lanes"}
    curb_names = {"Purdue_Raised_Concrete_Curbs", "Third_Street_Granite_Curb_South", "Third_Street_Granite_Curb_North"}
    sidewalk_names = {
        "Purdue_Elevated_Sidewalks_Wide",
        "Third_Street_Promenade_Brick_Corridor",
        "Third_Street_Promenade_Center_CycleTrack",
    }

    site_col = bpy.data.collections.get("Asset_campus_site")
    site_stats = {"road_tris": 0, "curb_tris": 0, "sidewalk_tris": 0, "site_col_found": site_col is not None}
    if site_col is not None:
        scache: dict = {}
        for o in site_col.all_objects:
            if o.type != "MESH":
                continue
            wmat = collection_local_matrix(o, scache)
            if o.name in road_names:
                site_stats["road_tris"] += road_grid.add_mesh_object(o, wmat)
            elif o.name in curb_names:
                site_stats["curb_tris"] += curb_grid.add_mesh_object(o, wmat)
            elif o.name in sidewalk_names:
                site_stats["sidewalk_tris"] += sidewalk_grid.add_mesh_object(o, wmat)
    log(f"Indexed campus_site triangles: {site_stats}")

    # 3. Evaluate detailed footprints for all 10/10 buildings and any AABB-overlapping neighbors
    fp_cache: dict[str, dict | None] = {}

    def get_fp(aid: str) -> dict | None:
        if aid not in fp_cache:
            entry = master_buildings.get(aid)
            if entry is None:
                fp_cache[aid] = None
            else:
                fp_cache[aid] = extract_evaluated_footprint(
                    entry["col"], entry["instance_matrix"]
                )
        return fp_cache[aid]

    # Map README 10/10 rows to manifest IDs
    target_ids: list[str] = []
    row_records: list[dict] = []
    for row in rows_10:
        rec = by_file.get(row["file"]) if row["file"] else None
        if rec is None and row["building_id"]:
            rec = by_id.get(row["building_id"])
        mid = rec["id"] if rec else (row["building_id"] or row["file_stem"])
        target_ids.append(mid)
        row_records.append((row, rec, mid))

    log("Computing evaluated footprints, neighbor overlaps, and road/sidewalk clearances...")
    buildings_out: list[dict] = []
    summary_flags = {
        "missing_or_unlinked": [],
        "excluded_in_manifest": [],
        "superseded_in_manifest": [],
        "z_min_off_ground": [],
        "overlaps_building": [],
        "overlaps_road": [],
        "placement_marker_mismatch": [],
    }

    for row, rec, mid in row_records:
        is_excluded = mid in excluded_by_id
        is_superseded = bool(rec and (rec.get("master_visibility") or "").startswith("superseded"))
        kind = "excluded" if is_excluded else (rec.get("kind") if rec else "missing_from_manifest")
        mb = master_buildings.get(mid)

        entry_out: dict = {
            "rank": row["rank"],
            "name": row["name"],
            "owner": row["owner"],
            "building_id": mid,
            "readme_building_id": row["building_id"],
            "file": row["file"],
            "kind": kind,
            "manifest_kind": rec.get("kind") if rec else None,
            "excluded_reason": excluded_by_id[mid].get("reason") if is_excluded else None,
            "master_visibility": rec.get("master_visibility") if rec else None,
            "readme_master_placement": row.get("master_placement_readme"),
            "readme_position_status": row.get("position_status_readme"),
            "readme_notes": row.get("notes_readme"),
            "manifest_placement_origin_xy_m": rec.get("placement_origin_xy_m") if rec else None,
            "linked_ok": False,
            "library_filepath": None,
            "collection_name": rec.get("collection") if rec else None,
            "placement_marker": None,
            "flags": [],
        }

        if is_excluded:
            entry_out["flags"].append("excluded_in_manifest")
            summary_flags["excluded_in_manifest"].append(mid)
        if is_superseded:
            entry_out["flags"].append("superseded_in_manifest")
            summary_flags["superseded_in_manifest"].append(mid)

        if mb is None:
            entry_out["flags"].append("missing_or_unlinked")
            summary_flags["missing_or_unlinked"].append(mid)
            buildings_out.append(entry_out)
            continue

        fp = get_fp(mid)
        linked_ok = bool(mb["library_file_exists"] and fp is not None and mb["mesh_count"] > 0)
        entry_out["linked_ok"] = linked_ok
        entry_out["master_link_kind"] = mb["master_link_kind"]
        entry_out["library_filepath"] = mb["library_filepath"]
        entry_out["collection_name"] = mb["col"].name
        entry_out["object_count"] = mb["object_count"]
        entry_out["mesh_count"] = mb["mesh_count"]

        if not linked_ok:
            entry_out["flags"].append("missing_or_unlinked")
            summary_flags["missing_or_unlinked"].append(mid)

        if mb["marker_obj"] is not None:
            mo = mb["marker_obj"]
            loc = [round(float(v), 4) for v in mo.location]
            rot_deg = [round(math.degrees(float(v)), 4) for v in mo.rotation_euler]
            scl = [round(float(v), 4) for v in mo.scale]
            entry_out["placement_marker"] = {
                "name": mo.name,
                "location_m": loc,
                "rotation_euler_deg": rot_deg,
                "scale": scl,
            }
            mxy = rec.get("placement_origin_xy_m") if rec else None
            if mxy and (abs(loc[0] - mxy[0]) > 0.01 or abs(loc[1] - mxy[1]) > 0.01 or abs(loc[2]) > 0.01):
                entry_out["flags"].append("placement_marker_mismatch")
                summary_flags["placement_marker_mismatch"].append(mid)

        if fp is None:
            buildings_out.append(entry_out)
            continue

        # Copy public footprint fields (omit internal tuple caches)
        for k in (
            "vertex_count",
            "world_bbox_m",
            "world_xy_centroid_m",
            "world_xy_dims_m",
            "z_min_m",
            "z_max_m",
            "world_hull_xy_m",
            "world_hull_area_m2",
            "wall_slice_z_0_5_to_4_0",
        ):
            entry_out[k] = fp[k]

        if abs(fp["z_min_m"]) > 0.15:
            entry_out["flags"].append("z_min_off_ground")
            summary_flags["z_min_off_ground"].append(mid)

        # Pairwise XY overlap check against ALL other linked buildings in master
        my_bbox = fp["world_bbox_m"]
        my_full = fp["_full_hull_tuples"]
        my_wall = fp["_wall_hull_tuples"]

        building_overlaps = []
        nearest_buildings = []
        for other_id, other_mb in master_buildings.items():
            if other_id == mid:
                continue
            obbox = other_mb["fast_bbox_m"]
            if obbox is None:
                continue
            gap = aabb_xy_gap(my_bbox, obbox)
            if gap > 5.0:
                continue
            if gap == 0.0:
                ofp = get_fp(other_id)
                if ofp is not None:
                    wall_ov = poly_intersection_area(my_wall, ofp["_wall_hull_tuples"])
                    full_ov = poly_intersection_area(my_full, ofp["_full_hull_tuples"])
                    if wall_ov > 0.1 or full_ov > 0.25:
                        building_overlaps.append({
                            "other_id": other_id,
                            "wall_slice_overlap_area_m2": round(wall_ov, 3),
                            "full_hull_overlap_area_m2": round(full_ov, 3),
                            "other_bbox_xy_m": ofp["world_bbox_m"][:2],
                        })
                    else:
                        dist = convex_poly_distance(my_wall, ofp["_wall_hull_tuples"])
                        nearest_buildings.append({"other_id": other_id, "wall_distance_m": round(dist, 3)})
            else:
                nearest_buildings.append({"other_id": other_id, "aabb_gap_m": round(gap, 3)})

        building_overlaps.sort(key=lambda x: -x["wall_slice_overlap_area_m2"])
        nearest_buildings.sort(key=lambda x: x.get("wall_distance_m", x.get("aabb_gap_m", 999.0)))
        entry_out["building_overlaps"] = building_overlaps
        entry_out["nearest_buildings_within_5m"] = nearest_buildings[:8]

        if any(ov["wall_slice_overlap_area_m2"] > 0.25 for ov in building_overlaps):
            entry_out["flags"].append("overlaps_building")
            summary_flags["overlaps_building"].append(mid)

        # Road / curb / sidewalk overlap & distance checks
        road_wall_ov, road_wall_dist = road_grid.query_hull(my_wall, search_pad_m=20.0)
        road_full_ov, _ = road_grid.query_hull(my_full, search_pad_m=2.0)
        curb_wall_ov, curb_wall_dist = curb_grid.query_hull(my_wall, search_pad_m=15.0)
        sw_wall_ov, sw_wall_dist = sidewalk_grid.query_hull(my_wall, search_pad_m=15.0)

        entry_out["site_clearance"] = {
            "road_wall_overlap_area_m2": road_wall_ov,
            "road_full_overlap_area_m2": road_full_ov,
            "min_road_distance_m": road_wall_dist,
            "curb_wall_overlap_area_m2": curb_wall_ov,
            "min_curb_distance_m": curb_wall_dist,
            "sidewalk_wall_overlap_area_m2": sw_wall_ov,
            "min_sidewalk_distance_m": sw_wall_dist,
        }
        if road_wall_ov > 0.25:
            entry_out["flags"].append("overlaps_road")
            summary_flags["overlaps_road"].append(mid)

        buildings_out.append(entry_out)

    # Check missing libraries across whole master
    missing_master_libs = []
    for lib in bpy.data.libraries:
        if not Path(bpy.path.abspath(lib.filepath)).is_file():
            missing_master_libs.append(lib.filepath)

    pgsc_col = bpy.data.collections.get("MasterOverride_NorthwesternParkingGarage_PGSC")
    pgsc_ok = pgsc_col is not None and pgsc_col in list(root_col.children)

    snapshot = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "blender_version": bpy.app.version_string,
        "master_blend": "purdue_campus_master.blend",
        "master_library_count": len(bpy.data.libraries),
        "master_missing_library_count": len(missing_master_libs),
        "master_active_building_count": len(master_buildings),
        "pgsc_override_present": pgsc_ok,
        "site_index_stats": site_stats,
        "summary": {
            "total_10_of_10": len(buildings_out),
            "linked_ok_count": sum(1 for b in buildings_out if b["linked_ok"]),
            "flagged_count": sum(1 for b in buildings_out if b["flags"]),
            "flags_by_type": {k: len(v) for k, v in summary_flags.items()},
            "flagged_ids_by_type": summary_flags,
        },
        "buildings": buildings_out,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
    log(f"Wrote {OUT_PATH} ({len(buildings_out)} buildings, flagged={snapshot['summary']['flagged_count']})")
    print(json.dumps(snapshot["summary"], indent=2), flush=True)


if __name__ == "__main__":
    main()
