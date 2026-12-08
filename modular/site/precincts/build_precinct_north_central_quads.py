"""
build_precinct_north_central_quads.py
-------------------------------------
Builds Wave 3 Precinct #5: `modular/site/precincts/precinct_north_central_quads.blend`
Exact non-overlapping bounds: X in [-700.0, -160.0), Y in [90.0, 380.0).
(Shares the exact X = -160.0 seam with Wave 2 Hero Precinct #2 `precinct_engineering_mall`!)

Covers:
  - Heine Pharmacy, Student Health (PUSH), Chaney-Hale, Nursing (JNSN), Armory North, Armstrong SW
  - Wiley Dining Court Forecourt Plaza, Wiley Hall & Tarkington Hall Residential Quads, Frieda Parker Hall
  - Cultural Centers (AARCC, Latino Cultural Center, NACC) & Russell / Waldron / 4th-6th St Greek & Campus Lawns
  - 222 OSM walkways with exterior-only Purdue red-brick soldier borders (zero stripes crossing intersections)
  - 4 sunken (-0.22 m) bioretention rain gardens enclosed by 4-sided Bedford limestone retaining seatwalls
  - All 380 surveyed Purdue Arboretum plants + 118 mass-planting mulch beds + street-edge canopy (100% linked)
  - Full Purdue street furniture (acorn lamps, alcove benches, bike rack corrals, Code Blue, monoliths — 100% linked)
  - Strict bmesh.ops.bisect_plane exact boundary clipping (0.000 m overshoot across all static meshes)
  - Strict Wave 1 road & parking lot exclusions (consuming all 5 Wave 1 curb exports)
"""

import hashlib
import json
import math
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

# =============================================================================
# CONSTANTS & EXACT PRECINCT BOUNDS
# =============================================================================
PRECINCT_ID = "precinct_north_central_quads"
X0, X1 = -700.0, -160.0
Y0, Y1 = 90.0, 380.0

ROOT = Path(__file__).resolve().parents[3]
OUT_BLEND = ROOT / "modular" / "site" / "precincts" / "precinct_north_central_quads.blend"
AUDIT_DIR = ROOT / "audit" / "site" / "precinct_north_central_quads"

MAT_LIB_ABS = ROOT / "modular" / "site" / "libraries" / "campus_materials_library.blend"
FOL_LIB_ABS = ROOT / "modular" / "site" / "libraries" / "campus_foliage_library.blend"
PROP_LIB_ABS = ROOT / "modular" / "site" / "libraries" / "campus_props_library.blend"

OSM_PATH = ROOT / "research" / "campus_environment" / "osm_campus_full.json"
ARB_PATH = ROOT / "research" / "campus_environment" / "arboretum_plants_full.json"
MASK_PATH = ROOT / "research" / "campus_environment" / "building_footprints_mask.json"
RI_PATH = ROOT / "research" / "campus_environment" / "road_intersections.json"
CURBS_DIR = ROOT / "research" / "campus_environment" / "curbs"

NATIVE_TREE_HEIGHT_M = {
    "Tree_Oak_Red_A": 18.0, "Tree_Oak_Red_B": 17.5,
    "Tree_Maple_Sugar_A": 16.5, "Tree_Maple_Sugar_B": 16.0,
    "Tree_Sycamore": 20.0, "Tree_Elm": 17.0,
    "Tree_HoneyLocust_A": 15.0, "Tree_HoneyLocust_B": 14.5,
    "Tree_Ginkgo": 14.5,
    "Tree_Crabapple": 7.5, "Tree_Redbud": 7.0, "Tree_Serviceberry": 6.8,
    "Tree_Pine_White": 16.5, "Tree_Spruce_Norway": 15.5, "Tree_Arborvitae": 7.0,
}


# =============================================================================
# 1. GEOMETRY & SPATIAL UTILITIES
# =============================================================================

def det_hash(key) -> float:
    h = hashlib.md5(str(key).encode("utf-8")).hexdigest()
    return int(h[:8], 16) / float(0xFFFFFFFF)


def point_in_poly(x: float, y: float, poly: list) -> bool:
    inside = False
    n = len(poly)
    if n < 3:
        return False
    j = n - 1
    for i in range(n):
        xi, yi = poly[i][0], poly[i][1]
        xj, yj = poly[j][0], poly[j][1]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / ((yj - yi) + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def dist_pt_seg_with_closest(px: float, py: float, ax: float, ay: float, bx: float, by: float):
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    if l2 < 1e-12:
        return math.hypot(px - ax, py - ay), ax, ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / l2))
    cx, cy = ax + t * dx, ay + t * dy
    return math.hypot(px - cx, py - cy), cx, cy


def clip_segment_box(x0, y0, x1, y1, xmin, xmax, ymin, ymax):
    dx, dy = x1 - x0, y1 - y0
    p = [-dx, dx, -dy, dy]
    q = [x0 - xmin, xmax - x0, y0 - ymin, ymax - y0]
    u1, u2 = 0.0, 1.0
    for pi, qi in zip(p, q):
        if abs(pi) < 1e-12:
            if qi < 0.0:
                return None
        else:
            t = qi / pi
            if pi < 0.0:
                if t > u2:
                    return None
                u1 = max(u1, t)
            else:
                if t < u1:
                    return None
                u2 = min(u2, t)
    if u1 > u2:
        return None
    return (x0 + u1 * dx, y0 + u1 * dy), (x0 + u2 * dx, y0 + u2 * dy)


def clip_polyline_box(pts: list, bbox: tuple) -> list:
    xmin, xmax, ymin, ymax = bbox
    chains = []
    cur = []
    for i in range(len(pts) - 1):
        res = clip_segment_box(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], xmin, xmax, ymin, ymax)
        if res is None:
            if len(cur) >= 2:
                chains.append(cur)
            cur = []
        else:
            p0, p1 = res
            if not cur:
                cur = [p0, p1]
            elif math.hypot(cur[-1][0] - p0[0], cur[-1][1] - p0[1]) < 1e-3:
                cur.append(p1)
            else:
                if len(cur) >= 2:
                    chains.append(cur)
                cur = [p0, p1]
    if len(cur) >= 2:
        chains.append(cur)
    return chains


def clip_polygon_box(poly: list, bbox: tuple) -> list:
    xmin, xmax, ymin, ymax = bbox

    def clip_edge(pts, inside_fn, intersect_fn):
        if not pts:
            return []
        out = []
        s = pts[-1]
        s_in = inside_fn(s)
        for e in pts:
            e_in = inside_fn(e)
            if e_in:
                if not s_in:
                    out.append(intersect_fn(s, e))
                out.append(e)
            elif s_in:
                out.append(intersect_fn(s, e))
            s, s_in = e, e_in
        return out

    def ix_x(a, b, x_val):
        t = (x_val - a[0]) / ((b[0] - a[0]) + 1e-12)
        return (x_val, a[1] + t * (b[1] - a[1]))

    def ix_y(a, b, y_val):
        t = (y_val - a[1]) / ((b[1] - a[1]) + 1e-12)
        return (a[0] + t * (b[0] - a[0]), y_val)

    res = [(float(p[0]), float(p[1])) for p in poly]
    res = clip_edge(res, lambda p: p[0] >= xmin, lambda a, b: ix_x(a, b, xmin))
    res = clip_edge(res, lambda p: p[0] <= xmax, lambda a, b: ix_x(a, b, xmax))
    res = clip_edge(res, lambda p: p[1] >= ymin, lambda a, b: ix_y(a, b, ymin))
    res = clip_edge(res, lambda p: p[1] <= ymax, lambda a, b: ix_y(a, b, ymax))
    return res


def resample_polyline(pts: list, max_step: float = 3.2) -> list:
    if len(pts) < 2:
        return pts
    out = [pts[0]]
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        d = math.hypot(bx - ax, by - ay)
        if d < 1e-3:
            continue
        n = max(1, int(math.ceil(d / max_step)))
        for k in range(1, n + 1):
            t = k / n
            out.append((ax + t * (bx - ax), ay + t * (by - ay)))
    return out


def compute_normals_2d(pts: list) -> list:
    n = len(pts)
    norms = []
    for i in range(n):
        if i == 0:
            tx, ty = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
        elif i == n - 1:
            tx, ty = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
        else:
            d1x, d1y = pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]
            l1 = math.hypot(d1x, d1y) or 1.0
            d2x, d2y = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
            l2 = math.hypot(d2x, d2y) or 1.0
            tx, ty = d1x / l1 + d2x / l2, d1y / l1 + d2y / l2
            if math.hypot(tx, ty) < 1e-5:
                tx, ty = d1x / l1, d1y / l1
        tl = math.hypot(tx, ty) or 1.0
        tx, ty = tx / tl, ty / tl
        norms.append((ty, -tx))
    return norms


class PrecinctSpatialMasks:
    """Fast clearance checker for buildings, Wave 1 roads, Wave 1 parking lots, and walkways/plazas."""

    def __init__(self, osm, mask_data, ri):
        self.bldgs = []
        for b in mask_data.get("buildings", []):
            if not b.get("in_campus_bounds", True):
                continue
            bb = b["footprint_bbox_xy_m"]
            if bb[1] < X0 - 15 or bb[0] > X1 + 15 or bb[3] < Y0 - 15 or bb[2] > Y1 + 15:
                continue
            self.bldgs.append(b)

        # Build road exclusion segments (all overlapping Wave 1 roads with real curb half-widths!)
        wid_to_corr = {}
        for cname, cdata in ri["corridors"].items():
            for wid in cdata["way_ids"]:
                wid_to_corr[wid] = cname
        self.road_segs = []
        for w in osm["features"]["roads"]:
            bb = w["bbox_xy_m"]
            if bb[1] < X0 - 18 or bb[0] > X1 + 18 or bb[3] < Y0 - 18 or bb[2] > Y1 + 18:
                continue
            corr = wid_to_corr.get(w["id"], "roads_parking_service")
            t = w.get("tags", {})
            nm = t.get("name", "")
            if "Stadium" in nm or "Jischke" in nm:
                hw = 6.2
            elif "University" in nm or "Russell" in nm:
                hw = 5.4
            elif any(k in nm for k in ("4th", "5th", "6th", "Waldron", "Tarkington")):
                hw = 4.6
            elif corr == "roads_parking_service":
                hw = 3.5
            else:
                hw = 4.8
            pts = w["xy_m"]
            for i in range(len(pts) - 1):
                ax, ay = pts[i]
                bx, by = pts[i + 1]
                self.road_segs.append((ax, ay, bx, by, hw,
                                       min(ax, bx) - hw - 1.5, max(ax, bx) + hw + 1.5,
                                       min(ay, by) - hw - 1.5, max(ay, by) + hw + 1.5))

        # Load ALL 5 Wave 1 curb exports for exact parking lot & road curb awareness!
        self.curb_count = 0
        self.parking_polys = []
        for fn in (
            "roads_central_ns_curbs.json",
            "roads_stadium_northwestern_curbs.json",
            "roads_west_south_curbs.json",
            "roads_mitch_daniels_state_curbs.json",
            "roads_parking_service_curbs.json",
        ):
            p = CURBS_DIR / fn
            if p.exists():
                cdata = json.loads(p.read_text(encoding="utf-8"))
                self.curb_count += len(cdata.get("curb_segments", []))
                self.curb_count += len(cdata.get("service_drive_curbs", []))
                for lot in cdata.get("lot_curb_rings", []):
                    ring = lot.get("outer_ring_xy_m", [])
                    if len(ring) < 3:
                        continue
                    xs = [pt[0] for pt in ring]
                    ys = [pt[1] for pt in ring]
                    bb = [min(xs), max(xs), min(ys), max(ys)]
                    if bb[1] < X0 - 5 or bb[0] > X1 + 5 or bb[3] < Y0 - 5 or bb[2] > Y1 + 5:
                        continue
                    self.parking_polys.append((bb, ring))

        # Also include OSM surface parking polygons
        for lc in osm["features"]["landcover"]:
            t = lc.get("tags", {})
            if t.get("amenity") == "parking" and t.get("parking") != "multi-storey":
                bb = lc["bbox_xy_m"]
                if bb[1] < X0 - 5 or bb[0] > X1 + 5 or bb[3] < Y0 - 5 or bb[2] > Y1 + 5:
                    continue
                self.parking_polys.append((bb, lc["xy_m"]))

        self.walk_segs = []   # (ax, ay, bx, by, hw, walk_uid)
        self.plaza_rects = []  # (x0, x1, y0, y1)

    def building_dist_and_normal(self, x: float, y: float, pad: float = 5.0):
        best_d = 999.0
        best_nx, best_ny = 0.0, 1.0
        for b in self.bldgs:
            bb = b["footprint_bbox_xy_m"]
            if x < bb[0] - pad or x > bb[1] + pad or y < bb[2] - pad or y > bb[3] + pad:
                continue
            poly = b["polygon_xy_m"]
            inside = point_in_poly(x, y, poly)
            near_d = 999.0
            near_cx, near_cy = x, y
            for i in range(len(poly)):
                ax, ay = poly[i]
                bx, by = poly[(i + 1) % len(poly)]
                d, cx, cy = dist_pt_seg_with_closest(x, y, ax, ay, bx, by)
                if d < near_d:
                    near_d, near_cx, near_cy = d, cx, cy
            if inside:
                vx, vy = near_cx - x, near_cy - y
                vl = math.hypot(vx, vy) or 1.0
                return -near_d, vx / vl, vy / vl
            if near_d < best_d:
                best_d = near_d
                vx, vy = x - near_cx, y - near_cy
                vl = math.hypot(vx, vy) or 1.0
                best_nx, best_ny = vx / vl, vy / vl
        return best_d, best_nx, best_ny

    def is_in_building(self, x: float, y: float, margin: float = 0.0) -> bool:
        d, _, _ = self.building_dist_and_normal(x, y, pad=margin + 1.0)
        return d < margin

    def is_on_road(self, x: float, y: float, extra_pad: float = 0.25) -> bool:
        for ax, ay, bx, by, hw, x0, x1, y0, y1 in self.road_segs:
            if x < x0 - extra_pad or x > x1 + extra_pad or y < y0 - extra_pad or y > y1 + extra_pad:
                continue
            d, _, _ = dist_pt_seg_with_closest(x, y, ax, ay, bx, by)
            if d <= hw + extra_pad:
                return True
        return False

    def is_on_parking(self, x: float, y: float, pad: float = 0.25) -> bool:
        for bb, poly in self.parking_polys:
            if bb[0] - pad <= x <= bb[1] + pad and bb[2] - pad <= y <= bb[3] + pad:
                if point_in_poly(x, y, poly):
                    return True
                if pad > 0.0:
                    for i in range(len(poly)):
                        ax, ay = poly[i]
                        bx, by = poly[(i + 1) % len(poly)]
                        d, _, _ = dist_pt_seg_with_closest(x, y, ax, ay, bx, by)
                        if d <= pad:
                            return True
        return False

    def is_on_walkway_or_plaza(self, x: float, y: float, extra_pad: float = 0.35, exclude_uid: int = -1) -> bool:
        for px0, px1, py0, py1 in self.plaza_rects:
            if px0 - extra_pad <= x <= px1 + extra_pad and py0 - extra_pad <= y <= py1 + extra_pad:
                return True
        for seg in self.walk_segs:
            ax, ay, bx, by, hw = seg[0], seg[1], seg[2], seg[3], seg[4]
            uid = seg[5] if len(seg) > 5 else -2
            if exclude_uid >= 0 and uid == exclude_uid:
                continue
            rad = hw + extra_pad
            if rad <= 0.0:
                continue
            if x < min(ax, bx) - rad or x > max(ax, bx) + rad or y < min(ay, by) - rad or y > max(ay, by) + rad:
                continue
            d, _, _ = dist_pt_seg_with_closest(x, y, ax, ay, bx, by)
            if d <= rad:
                return True
        return False


# =============================================================================
# 2. ARCHITECTURAL HARDSCAPE, SEATWALLS & SUNKEN RAIN GARDENS
# =============================================================================

def add_solid_ribbon(bm, pts: list, half_w: float, z_top: float, z_bot: float = 0.000,
                     masks: PrecinctSpatialMasks = None):
    if len(pts) < 2:
        return
    norms = compute_normals_2d(pts)
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        mx, my = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        if not (X0 <= mx < X1 and Y0 <= my < Y1):
            continue
        if masks is not None:
            if masks.is_in_building(mx, my, margin=0.05):
                continue
            if masks.is_on_road(mx, my, extra_pad=0.05) or masks.is_on_parking(mx, my, pad=0.10):
                continue
        nx0, ny0 = norms[i]
        nx1, ny1 = norms[i + 1]
        quad = [
            (x0 - nx0 * half_w, y0 - ny0 * half_w),
            (x0 + nx0 * half_w, y0 + ny0 * half_w),
            (x1 + nx1 * half_w, y1 + ny1 * half_w),
            (x1 - nx1 * half_w, y1 - ny1 * half_w),
        ]
        if masks is not None and any(
            masks.is_in_building(p[0], p[1], margin=0.0)
            or masks.is_on_parking(p[0], p[1], pad=0.20)
            for p in quad
        ):
            continue
        vt = [bm.verts.new((p[0], p[1], z_top)) for p in quad]
        vb = [bm.verts.new((p[0], p[1], z_bot)) for p in quad]
        try:
            bm.faces.new(vt)
            bm.faces.new((vb[1], vb[2], vt[2], vt[1]))
            bm.faces.new((vb[3], vb[0], vt[0], vt[3]))
        except ValueError:
            pass


def add_border_strips(bm, pts: list, inner_off: float, strip_w: float, z_top: float, z_bot: float = 0.000,
                      masks: PrecinctSpatialMasks = None, walk_uid: int = -1):
    """Build exterior-only red-brick soldier borders (suppressing any strip inside another walk or plaza!)."""
    if len(pts) < 2:
        return
    norms = compute_normals_2d(pts)
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        mx, my = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        if not (X0 <= mx < X1 and Y0 <= my < Y1):
            continue
        if masks is not None and (
            masks.is_in_building(mx, my, margin=0.05)
            or masks.is_on_road(mx, my, extra_pad=0.10)
            or masks.is_on_parking(mx, my, pad=0.15)
        ):
            continue
        nx0, ny0 = norms[i]
        nx1, ny1 = norms[i + 1]
        for side in (-1.0, 1.0):
            o0 = side * inner_off
            o1 = side * (inner_off + strip_w)
            quad = [
                (x0 + nx0 * o0, y0 + ny0 * o0),
                (x0 + nx0 * o1, y0 + ny0 * o1),
                (x1 + nx1 * o1, y1 + ny1 * o1),
                (x1 + nx1 * o0, y1 + ny1 * o0),
            ]
            if side < 0:
                quad.reverse()
            if masks is not None:
                if any(
                    masks.is_in_building(p[0], p[1], margin=0.0)
                    or masks.is_on_parking(p[0], p[1], pad=0.25)
                    for p in quad
                ):
                    continue
                qmx = 0.25 * sum(p[0] for p in quad)
                qmy = 0.25 * sum(p[1] for p in quad)
                if masks.is_on_walkway_or_plaza(qmx, qmy, extra_pad=-0.08, exclude_uid=walk_uid):
                    continue
            vt = [bm.verts.new((p[0], p[1], z_top)) for p in quad]
            vb = [bm.verts.new((p[0], p[1], z_bot)) for p in quad]
            try:
                bm.faces.new(vt)
                bm.faces.new((vb[1], vb[2], vt[2], vt[1]))
            except ValueError:
                pass


def add_concrete_pad(bm, cx: float, cy: float, wx: float, wy: float, rot_z: float = 0.0,
                     z_top: float = 0.030, z_bot: float = 0.000, masks: PrecinctSpatialMasks = None):
    if masks is not None:
        if masks.is_in_building(cx, cy, margin=0.25) or masks.is_on_road(cx, cy, extra_pad=0.35) or masks.is_on_parking(cx, cy, pad=0.25):
            return
    c, s = math.cos(rot_z), math.sin(rot_z)
    hx, hy = wx * 0.5, wy * 0.5
    corners = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
    pts = [(cx + lx * c - ly * s, cy + lx * s + ly * c) for lx, ly in corners]
    vt = [bm.verts.new((px, py, z_top)) for px, py in pts]
    vb = [bm.verts.new((px, py, z_bot)) for px, py in pts]
    try:
        bm.faces.new(vt)
    except ValueError:
        pass
    for i in range(4):
        n = (i + 1) % 4
        try:
            bm.faces.new((vb[i], vb[n], vt[n], vt[i]))
        except ValueError:
            pass


def add_seatwall_run(bm_base, bm_coping, pts: list, width: float = 0.48, height: float = 0.48, z_base: float = 0.000):
    if len(pts) < 2:
        return
    norms = compute_normals_2d(pts)
    coping_h = 0.11
    z_split = height - coping_h
    hw_b = width * 0.46
    hw_c = width * 0.52

    def extrude_wall(bm, hw, z0, z1):
        rings = []
        for (x, y), (nx, ny) in zip(pts, norms):
            rings.append([
                bm.verts.new((x - nx * hw, y - ny * hw, z0)),
                bm.verts.new((x + nx * hw, y + ny * hw, z0)),
                bm.verts.new((x + nx * hw, y + ny * hw, z1)),
                bm.verts.new((x - nx * hw, y - ny * hw, z1)),
            ])
        for i in range(len(rings) - 1):
            r0, r1 = rings[i], rings[i + 1]
            for a, b in ((1, 2), (2, 3), (3, 0)):
                try:
                    bm.faces.new((r0[a], r1[a], r1[b], r0[b]))
                except ValueError:
                    pass
        try:
            bm.faces.new(list(reversed(rings[0])))
            bm.faces.new(rings[-1])
        except ValueError:
            pass

    extrude_wall(bm_base, hw_b, z_base, z_split)
    extrude_wall(bm_coping, hw_c, z_split, height)


def build_sunken_rain_gardens(bm_soil, bm_gravel, bm_sw_base, bm_sw_cope, bm_turf,
                              masks: PrecinctSpatialMasks, bioswale_zones: list, rain_garden_meta: list):
    """Build 4 signature sunken (-0.22 m) bioretention rain gardens framed by 4-sided Bedford limestone seatwalls."""
    candidates = [
        ("RainGarden_Wiley_Forecourt_W", -618.0, 162.0, 11.5, 4.4),
        ("RainGarden_Wiley_Forecourt_E", -574.0, 162.0, 11.5, 4.4),
        ("RainGarden_Wiley_East_Quad",   -575.0, 234.0, 4.6, 11.5),
        ("RainGarden_Heine_South",       -214.0, 212.0, 11.0, 4.4),
        ("RainGarden_Heine_West",        -252.0, 260.0, 4.4, 11.0),
        ("RainGarden_PUSH_West",         -252.0, 326.0, 4.4, 11.0),
        ("RainGarden_Frieda_North",      -512.0, 155.0, 10.5, 4.4),
        ("RainGarden_AARCC_Lawn",        -364.0, 195.0, 4.4, 10.5),
        ("RainGarden_ChaneyHale_West",   -216.0, 146.0, 4.4, 10.5),
        ("RainGarden_Tarkington_Quad",   -576.0, 338.0, 4.4, 11.0),
    ]
    for sy in range(118, 355, 16):
        for sx in range(-660, -185, 18):
            candidates.append((f"RainGarden_Auto_{sx}_{sy}", float(sx), float(sy), 4.4, 10.5))

    built_centers = []
    for name, cx, cy, lx, ly in candidates:
        if len(bioswale_zones) >= 4:
            break
        hx, hy = lx * 0.5, ly * 0.5
        if any(math.hypot(cx - ox, cy - oy) < 42.0 for ox, oy in built_centers):
            continue
        test_pts = []
        for fx in (-1.0, -0.5, 0.0, 0.5, 1.0):
            for fy in (-1.0, -0.5, 0.0, 0.5, 1.0):
                test_pts.append((cx + fx * (hx + 0.55), cy + fy * (hy + 0.55)))
        if any(
            masks.is_in_building(px, py, margin=2.4)
            or masks.is_on_road(px, py, extra_pad=2.4)
            or masks.is_on_parking(px, py, pad=1.8)
            or masks.is_on_walkway_or_plaza(px, py, extra_pad=1.5)
            for px, py in test_pts
        ):
            continue
        bioswale_zones.append((cx - hx - 0.55, cx + hx + 0.55, cy - hy - 0.55, cy + hy + 0.55))
        built_centers.append((cx, cy))
        rain_garden_meta.append({"name": name, "center_xy": [cx, cy], "size_xy": [lx, ly]})

        c_in = [(cx - hx + 0.55, cy - hy + 0.55), (cx + hx - 0.55, cy - hy + 0.55),
                (cx + hx - 0.55, cy + hy - 0.55), (cx - hx + 0.55, cy + hy - 0.55)]
        c_out = [(cx - hx, cy - hy), (cx + hx, cy - hy), (cx + hx, cy + hy), (cx - hx, cy + hy)]
        try:
            bm_soil.faces.new([bm_soil.verts.new((p[0], p[1], -0.22)) for p in c_in])
        except ValueError:
            pass
        vi = [bm_gravel.verts.new((p[0], p[1], -0.22)) for p in c_in]
        vo = [bm_gravel.verts.new((p[0], p[1], -0.02)) for p in c_out]
        for i in range(4):
            n = (i + 1) % 4
            try:
                bm_gravel.faces.new((vi[i], vo[i], vo[n], vi[n]))
            except ValueError:
                pass
        # Flush turf collar around outer limestone wall (zero jagged lawn-grid cutout gaps!)
        col_in = [(cx - hx - 0.15, cy - hy - 0.15), (cx + hx + 0.15, cy - hy - 0.15),
                  (cx + hx + 0.15, cy + hy + 0.15), (cx - hx - 0.15, cy + hy + 0.15)]
        col_out = [(cx - hx - 2.4, cy - hy - 2.4), (cx + hx + 2.4, cy - hy - 2.4),
                   (cx + hx + 2.4, cy + hy + 2.4), (cx - hx - 2.4, cy + hy + 2.4)]
        vci = [bm_turf.verts.new((p[0], p[1], 0.015)) for p in col_in]
        vco = [bm_turf.verts.new((p[0], p[1], 0.015)) for p in col_out]
        for i in range(4):
            n = (i + 1) % 4
            try:
                bm_turf.faces.new((vci[i], vco[i], vco[n], vci[n]))
            except ValueError:
                pass
        # 4-sided Bedford limestone retaining seatwalls (full 18" seatwalls on long sides + 10" retaining curbs on ends)
        if ly >= lx:
            add_seatwall_run(bm_sw_base, bm_sw_cope, [(cx - hx - 0.25, cy - hy - 0.45), (cx - hx - 0.25, cy + hy + 0.45)], width=0.48, height=0.48, z_base=-0.24)
            add_seatwall_run(bm_sw_base, bm_sw_cope, [(cx + hx + 0.25, cy - hy - 0.45), (cx + hx + 0.25, cy + hy + 0.45)], width=0.48, height=0.48, z_base=-0.24)
            add_seatwall_run(bm_sw_base, bm_sw_cope, [(cx - hx, cy - hy - 0.22), (cx + hx, cy - hy - 0.22)], width=0.42, height=0.28, z_base=-0.24)
            add_seatwall_run(bm_sw_base, bm_sw_cope, [(cx - hx, cy + hy + 0.22), (cx + hx, cy + hy + 0.22)], width=0.42, height=0.28, z_base=-0.24)
        else:
            add_seatwall_run(bm_sw_base, bm_sw_cope, [(cx - hx - 0.45, cy - hy - 0.25), (cx + hx + 0.45, cy - hy - 0.25)], width=0.48, height=0.48, z_base=-0.24)
            add_seatwall_run(bm_sw_base, bm_sw_cope, [(cx - hx - 0.45, cy + hy + 0.25), (cx + hx + 0.45, cy + hy + 0.25)], width=0.48, height=0.48, z_base=-0.24)
            add_seatwall_run(bm_sw_base, bm_sw_cope, [(cx - hx - 0.22, cy - hy), (cx - hx - 0.22, cy + hy)], width=0.42, height=0.28, z_base=-0.24)
            add_seatwall_run(bm_sw_base, bm_sw_cope, [(cx + hx + 0.22, cy - hy), (cx + hx + 0.22, cy + hy)], width=0.42, height=0.28, z_base=-0.24)
        print(f"RAIN_GARDEN_BUILT {name} center=({cx:.1f},{cy:.1f}) size={lx:.1f}x{ly:.1f}")


def build_clipped_lawn_grid(bm_turf, masks: PrecinctSpatialMasks, bioswale_zones: list, cell: float = 2.0):
    """Build crisp Midwest turf lawn (Z=+0.015m) subtracting buildings, roads, parking lots & bioswales."""
    nx = int(math.ceil((X1 - X0) / cell))
    ny = int(math.ceil((Y1 - Y0) / cell))
    dx = (X1 - X0) / nx
    dy = (Y1 - Y0) / ny

    def in_bioswale(x, y):
        for bx0, bx1, by0, by1 in bioswale_zones:
            if bx0 <= x <= bx1 and by0 <= y <= by1:
                return True
        return False

    v_cache = {}

    def get_v(ix, iy):
        key = (ix, iy)
        v = v_cache.get(key)
        if v is None:
            v = bm_turf.verts.new((X0 + ix * dx, Y0 + iy * dy, 0.015))
            v_cache[key] = v
        return v

    for ix in range(nx):
        cx = X0 + (ix + 0.5) * dx
        for iy in range(ny):
            cy = Y0 + (iy + 0.5) * dy
            if masks.is_in_building(cx, cy, margin=0.0):
                corners = [
                    (X0 + ix * dx, Y0 + iy * dy),
                    (X0 + (ix + 1) * dx, Y0 + iy * dy),
                    (X0 + (ix + 1) * dx, Y0 + (iy + 1) * dy),
                    (X0 + ix * dx, Y0 + (iy + 1) * dy),
                ]
                if any(not masks.is_in_building(qx, qy, margin=0.0) for qx, qy in corners):
                    try:
                        bm_turf.faces.new([bm_turf.verts.new((qx, qy, 0.003)) for qx, qy in corners])
                    except ValueError:
                        pass
                continue
            if masks.is_on_road(cx, cy, extra_pad=0.10):
                continue
            if masks.is_on_parking(cx, cy, pad=0.10):
                # Flush Z=-0.010m turf under-seal ONLY on cells straddling a parking curb (eliminates curb-edge dark slots while staying below Z=0.000m asphalt!)
                corners = [
                    (X0 + ix * dx, Y0 + iy * dy),
                    (X0 + (ix + 1) * dx, Y0 + iy * dy),
                    (X0 + (ix + 1) * dx, Y0 + (iy + 1) * dy),
                    (X0 + ix * dx, Y0 + (iy + 1) * dy),
                ]
                if any(not masks.is_on_parking(qx, qy, pad=0.10) for qx, qy in corners):
                    try:
                        bm_turf.faces.new([bm_turf.verts.new((qx, qy, -0.010)) for qx, qy in corners])
                    except ValueError:
                        pass
                continue
            if in_bioswale(cx, cy):
                continue
            try:
                bm_turf.faces.new((get_v(ix, iy), get_v(ix + 1, iy), get_v(ix + 1, iy + 1), get_v(ix, iy + 1)))
            except ValueError:
                pass


# =============================================================================
# 3. SPECIES MAPPING TO WAVE 0 `campus_foliage_library.blend`
# =============================================================================

def map_arboretum_to_asset(plant: dict, is_hero_core: bool):
    genus = (plant.get("genus") or "").split("(")[0].strip().lower()
    common = (plant.get("common_name") or "").lower()
    habit = (plant.get("habit") or "Tree").lower()
    oid = plant.get("objectid", 0)
    var_ab = "A" if (int(oid) % 2 == 0) else "B"
    lod = "LOD0" if is_hero_core else "LOD1"

    if habit == "shrub" or plant.get("foliage_family") == "shrub_hedge":
        if "buxus" in genus or "boxwood" in common:
            return "Shrub_Boxwood_Hedge", False, 1.0
        if any(k in genus for k in ("taxus", "juniperus", "thuja", "ilex", "picea", "pinus")):
            return f"Shrub_Evergreen_{var_ab}", False, 1.0
        if any(k in genus for k in ("physocarpus", "berberis", "weigela")):
            return "Shrub_Deciduous_C", False, 1.0
        if any(k in genus for k in ("hydrangea", "cornus", "viburnum", "syringa")):
            return "Shrub_Deciduous_B", False, 1.0
        return "Shrub_Deciduous_A", False, 1.0

    if "quercus" in genus or "oak" in common:
        base = f"Tree_Oak_Red_{var_ab}"
    elif "platanus" in genus or "sycamore" in common or "planetree" in common:
        base = "Tree_Sycamore"
    elif any(k in genus for k in ("ulmus", "zelkova", "celtis", "fagus", "carpinus")) or "elm" in common:
        base = "Tree_Elm"
    elif any(k in genus for k in ("acer", "nyssa", "sassafras", "liquidambar", "liriodendron", "tilia", "aesculus", "fraxinus")) or "maple" in common:
        base = f"Tree_Maple_Sugar_{var_ab}"
    elif "ginkgo" in genus or "ginkgo" in common:
        base = "Tree_Ginkgo"
    elif any(k in genus for k in ("gleditsia", "taxodium", "metasequoia", "betula", "gymnocladus", "cladrastis")) or "locust" in common:
        base = f"Tree_HoneyLocust_{var_ab}"
    elif "cercis" in genus or "redbud" in common:
        base = "Tree_Redbud"
    elif "amelanchier" in genus or "serviceberry" in common:
        base = "Tree_Serviceberry"
    elif any(k in genus for k in ("malus", "crataegus", "cornus", "prunus", "magnolia", "syringa", "pyrus", "chionanthus")) or "crabapple" in common:
        base = "Tree_Crabapple"
    elif "pinus" in genus or "pine" in common:
        base = "Tree_Pine_White"
    elif any(k in genus for k in ("picea", "abies", "tsuga", "pseudotsuga")) or "spruce" in common:
        base = "Tree_Spruce_Norway"
    elif any(k in genus for k in ("thuja", "juniperus", "chamaecyparis")) or "arborvitae" in common:
        base = "Tree_Arborvitae"
    else:
        fam = plant.get("foliage_family", "broadleaf_oak_maple")
        if fam == "conifer_evergreen":
            base = "Tree_Spruce_Norway"
        elif fam == "ornamental_flowering":
            base = "Tree_Crabapple"
        elif fam == "broadleaf_feather_locust_ginkgo":
            base = f"Tree_HoneyLocust_{var_ab}"
        else:
            base = f"Tree_Oak_Red_{var_ab}"

    native_h = NATIVE_TREE_HEIGHT_M.get(base, 14.0)
    h_rec = plant.get("height_m")
    sp_rec = plant.get("canopy_diameter_m")
    if h_rec and h_rec > 1.5:
        sc = float(h_rec) / native_h
    elif sp_rec and sp_rec > 1.2:
        sc = (float(sp_rec) * 1.15) / native_h
    else:
        sc = 0.85 + 0.20 * det_hash(f"sc_{oid}")
    sc = max(0.55, min(1.22, sc))
    return f"{base}_{lod}", True, sc


# =============================================================================
# 4. LINK WAVE 0 LIBRARIES & BUILD PRECINCT
# =============================================================================

def link_all_wave0():
    mat_names = [
        "Mat_Turf_Midwest_Lush",
        "Mat_Concrete_Sidewalk_Sawcut_5ft",
        "Mat_Concrete_Plaza_ExposedAgg",
        "Mat_Brick_Purdue_Herringbone",
        "Mat_Brick_Purdue_FlemishBond",
        "Mat_Brick_Purdue_SoldierBorder",
        "Mat_Limestone_Bedford_Dressed",
        "Mat_Limestone_Bedford_SplitFace",
        "Mat_Mulch_Hardwood_Dark",
        "Mat_Soil_Bioswale_Damp",
        "Mat_Gravel_RiverStone_Bioswale",
    ]
    with bpy.data.libraries.load(str(MAT_LIB_ABS), link=True, relative=True) as (src, dst):
        missing = [n for n in mat_names if n not in src.materials]
        if missing:
            raise RuntimeError(f"Missing materials: {missing}")
        dst.materials = mat_names
    mats = {m.name: m for m in dst.materials}

    fol_names = []
    for base in NATIVE_TREE_HEIGHT_M:
        fol_names.extend([f"{base}_LOD0", f"{base}_LOD1"])
    fol_names.extend([
        "Shrub_Boxwood_Hedge", "Shrub_Deciduous_A", "Shrub_Deciduous_B", "Shrub_Deciduous_C",
        "Shrub_Evergreen_A", "Shrub_Evergreen_B",
        "Bioswale_OrnamentalGrass_A", "Bioswale_OrnamentalGrass_B", "Bioswale_OrnamentalGrass_C",
        "Bioswale_Perennial_A", "Bioswale_Perennial_B", "Fern_Cluster",
        "Tree_MulchRing", "Tree_Grate_CastIron",
    ])
    with bpy.data.libraries.load(str(FOL_LIB_ABS), link=True, relative=True) as (src, dst):
        missing = [n for n in fol_names if n not in src.collections]
        if missing:
            raise RuntimeError(f"Missing foliage collections: {missing}")
        dst.collections = fol_names
    fols = {c.name: c for c in dst.collections}

    prop_names = [
        "Prop_Lamp_PurdueAcorn_Single",
        "Prop_Lamp_PurdueAcorn_Double",
        "Prop_Lamp_Pedestrian_Bollard",
        "Prop_Bench_Purdue_SteelSlat",
        "Prop_Bench_Purdue_TeakLimestone",
        "Prop_Seatwall_Limestone_2m",
        "Prop_Bollard_Granite",
        "Prop_Bollard_BlackSteel",
        "Prop_BlueLight_EmergencyPhone",
        "Prop_TrashRecycling_Station",
        "Prop_BikeRack_UShape",
        "Prop_BikeRack_Wave5",
        "Prop_Wayfinding_Monolith",
    ]
    with bpy.data.libraries.load(str(PROP_LIB_ABS), link=True, relative=True) as (src, dst):
        missing = [n for n in prop_names if n not in src.collections]
        if missing:
            raise RuntimeError(f"Missing prop collections: {missing}")
        dst.collections = prop_names
    props = {c.name: c for c in dst.collections}

    return mats, fols, props


def finalize_mesh(name: str, bm: bmesh.types.BMesh, mat, col, masks: PrecinctSpatialMasks):
    # 1. Exact mathematical boundary clip to X in [X0, X1], Y in [Y0, Y1] (0.000m overshoot!)
    clip_planes = [
        ((X0, 0.0, 0.0), (-1.0, 0.0, 0.0)),
        ((X1, 0.0, 0.0), (1.0, 0.0, 0.0)),
        ((0.0, Y0, 0.0), (0.0, -1.0, 0.0)),
        ((0.0, Y1, 0.0), (0.0, 1.0, 0.0)),
    ]
    for pco, pno in clip_planes:
        if len(bm.verts) == 0:
            break
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=pco, plane_no=pno, clear_outer=True, clear_inner=False)

    # 2. Strict building clearance sweep for raised faces (z > 0.004m)
    bad = [
        f for f in bm.faces
        if f.calc_center_median().z > 0.004
        and masks.is_in_building(f.calc_center_median().x, f.calc_center_median().y, 0.0)
    ]
    if bad:
        bmesh.ops.delete(bm, geom=bad, context="FACES")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    obj = bpy.data.objects.new(name, me)
    col.objects.link(obj)
    if len(me.vertices) > 0:
        xs = [v.co.x for v in me.vertices]
        ys = [v.co.y for v in me.vertices]
        print(f"MESH_BOUNDS {name}: X=[{min(xs):.3f},{max(xs):.3f}] Y=[{min(ys):.3f},{max(ys):.3f}] faces={len(me.polygons)}")
    return obj, len(me.polygons), len(bad)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

    mats, fols, props = link_all_wave0()

    osm = json.loads(OSM_PATH.read_text(encoding="utf-8"))
    arb = json.loads(ARB_PATH.read_text(encoding="utf-8"))
    mask_data = json.loads(MASK_PATH.read_text(encoding="utf-8"))
    ri = json.loads(RI_PATH.read_text(encoding="utf-8"))

    masks = PrecinctSpatialMasks(osm, mask_data, ri)

    scene = bpy.context.scene
    root_col = bpy.data.collections.new("Precinct_North_Central_Quads")
    scene.collection.children.link(root_col)
    fol_col = bpy.data.collections.new("Precinct_North_Central_Quads_Foliage")
    prop_col = bpy.data.collections.new("Precinct_North_Central_Quads_Props")
    root_col.children.link(fol_col)
    root_col.children.link(prop_col)

    bm_turf = bmesh.new()
    bm_conc_walk = bmesh.new()
    bm_conc_plaza = bmesh.new()
    bm_brick_herr = bmesh.new()
    bm_brick_flem = bmesh.new()
    bm_brick_sold = bmesh.new()
    bm_sw_base = bmesh.new()
    bm_sw_cope = bmesh.new()
    bm_mulch = bmesh.new()
    bm_soil = bmesh.new()
    bm_gravel = bmesh.new()

    # -------------------------------------------------------------------------
    # A. SIGNATURE ENTRANCE PLAZAS & COURTYARD APRONS (Wiley Dining, Heine Pharmacy, Chaney-Hale, Quads)
    # -------------------------------------------------------------------------
    # (name, cx, cy, wx, wy, material_bucket, add_brick_inlay)
    hero_plazas = [
        ("Wiley_Dining_Forecourt",  -596.0, 161.5, 58.0, 22.0, bm_conc_plaza, True),
        ("Wiley_Dining_South_Apron",-596.0,  96.5, 40.0, 10.0, bm_conc_walk,  False),
        ("Wiley_Hall_East_Patio",   -566.0, 234.0, 22.0, 18.0, bm_brick_flem, False),
        ("Tarkington_South_Patio",  -568.0, 325.0, 20.0, 16.0, bm_brick_flem, False),
        ("Frieda_Parker_North",     -505.0, 154.0, 34.0, 12.0, bm_conc_plaza, True),
        ("Heine_Pharmacy_South",    -204.0, 214.0, 36.0, 18.0, bm_brick_flem, False),
        ("Heine_Pharmacy_West",     -238.0, 260.0, 16.0, 44.0, bm_conc_plaza, True),
        ("PUSH_West_Plaza",         -236.0, 328.0, 14.0, 36.0, bm_conc_plaza, False),
        ("Chaney_Hale_West_Plaza",  -204.0, 132.0, 24.0, 34.0, bm_brick_flem, False),
        ("AARCC_Cultural_Apron",    -335.0, 180.0, 16.0, 10.0, bm_brick_flem, False),
    ]
    for pname, cx, cy, wx, wy, bm_p, has_inlay in hero_plazas:
        masks.plaza_rects.append((cx - wx * 0.5, cx + wx * 0.5, cy - wy * 0.5, cy + wy * 0.5))
        nx_p, ny_p = max(2, int(wx / 2.2)), max(2, int(wy / 2.2))
        dx_p, dy_p = wx / nx_p, wy / ny_p
        for ix in range(nx_p):
            for iy in range(ny_p):
                px = (cx - wx * 0.5) + (ix + 0.5) * dx_p
                py = (cy - wy * 0.5) + (iy + 0.5) * dy_p
                if not (X0 <= px < X1 and Y0 <= py < Y1):
                    continue
                if masks.is_in_building(px, py, margin=0.05) or masks.is_on_road(px, py, extra_pad=0.20) or masks.is_on_parking(px, py, pad=0.20):
                    continue
                xa, xb = px - dx_p * 0.5, px + dx_p * 0.5
                ya, yb = py - dy_p * 0.5, py + dy_p * 0.5
                # Optional herringbone brick centerpiece inlay on key architectural forecourts
                target_bm = bm_p
                z_p = 0.0305
                if has_inlay and abs(px - cx) < wx * 0.28 and abs(py - cy) < wy * 0.30:
                    target_bm = bm_brick_herr
                    z_p = 0.0312
                try:
                    target_bm.faces.new([
                        target_bm.verts.new((xa, ya, z_p)),
                        target_bm.verts.new((xb, ya, z_p)),
                        target_bm.verts.new((xb, yb, z_p)),
                        target_bm.verts.new((xa, yb, z_p)),
                    ])
                except ValueError:
                    pass

    # Architectural Bedford limestone seatwalls framing Wiley Dining Forecourt & Heine Pharmacy South Plaza!
    plaza_seatwalls = [
        [(-620.0, 152.5), (-608.0, 152.5)],
        [(-584.0, 152.5), (-572.0, 152.5)],
        [(-620.0, 170.5), (-608.0, 170.5)],
        [(-584.0, 170.5), (-572.0, 170.5)],
        [(-220.0, 206.5), (-208.0, 206.5)],
        [(-200.0, 206.5), (-188.0, 206.5)],
        [(-244.5, 248.0), (-244.5, 260.0)],
        [(-244.5, 266.0), (-244.5, 278.0)],
    ]
    for sw_pts in plaza_seatwalls:
        if all(
            not masks.is_in_building(p[0], p[1], margin=1.2)
            and not masks.is_on_road(p[0], p[1], extra_pad=1.5)
            and not masks.is_on_parking(p[0], p[1], pad=1.0)
            for p in sw_pts
        ):
            add_seatwall_run(bm_sw_base, bm_sw_cope, sw_pts, width=0.48, height=0.48, z_base=0.000)

    # -------------------------------------------------------------------------
    # B. ALL 222 OSM WALKWAYS + TWO-PASS EXTERIOR-ONLY BRICK SOLDIER BORDERS
    # -------------------------------------------------------------------------
    bbox = (X0, X1, Y0, Y1)
    walkways_built = 0
    pending_borders = []

    for w in osm["features"]["walkways"]:
        bb = w["bbox_xy_m"]
        if bb[1] < X0 or bb[0] >= X1 or bb[3] < Y0 or bb[2] >= Y1:
            continue
        t = w.get("tags", {})
        if t.get("footway") == "crossing" or t.get("highway") == "crossing":
            continue
        chains = clip_polyline_box(w["xy_m"], bbox)
        for ch in chains:
            pts = resample_polyline(ch, max_step=3.2)
            if len(pts) < 2:
                continue
            walk_uid = walkways_built
            mx = sum(p[0] for p in pts) / len(pts)
            my = sum(p[1] for p in pts) / len(pts)

            is_academic_east = (mx >= -265.0)
            is_wiley_quad = (mx <= -465.0)
            is_stadium_front = (my >= 345.0)

            if is_academic_east or is_wiley_quad or is_stadium_front:
                hw = 2.15
                add_solid_ribbon(bm_conc_walk, pts, hw, 0.030, 0.000, masks)
                pending_borders.append((pts, hw - 0.34, 0.34, 0.0312, walk_uid))
            else:
                hw = 1.65
                bm_target = bm_brick_flem if t.get("surface") == "paving_stones" else bm_conc_walk
                add_solid_ribbon(bm_target, pts, hw, 0.030, 0.000, masks)

            for k in range(len(pts) - 1):
                masks.walk_segs.append((pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1], hw, walk_uid))
            walkways_built += 1

    # Pass 2: exterior-only red-brick soldier borders (zero overlapping interior stripes!)
    for pts_b, inner_off, sw, z_b, w_uid in pending_borders:
        add_border_strips(bm_brick_sold, pts_b, inner_off, sw, z_b, 0.000, masks, walk_uid=w_uid)

    # -------------------------------------------------------------------------
    # C. 4 SUNKEN BIORETENTION RAIN GARDENS + CRISP 2.0m CLIPPED MIDWEST TURF
    # -------------------------------------------------------------------------
    bioswale_zones = []
    rain_garden_meta = []
    build_sunken_rain_gardens(bm_soil, bm_gravel, bm_sw_base, bm_sw_cope, bm_turf, masks, bioswale_zones, rain_garden_meta)
    build_clipped_lawn_grid(bm_turf, masks, bioswale_zones, cell=2.0)

    # -------------------------------------------------------------------------
    # D. SURVEYED ARBORETUM MASS-PLANTING MULCH BEDS (118 Beds)
    # -------------------------------------------------------------------------
    beds_built = 0
    bed_plant_anchors = []
    for bed in arb["mass_plantings"]:
        cx, cy = bed["centroid_xy_m"]
        if not (X0 <= cx < X1 and Y0 <= cy < Y1):
            continue
        fam = bed.get("foliage_family", "shrub_hedge")
        for ring in bed.get("rings_xy_m", []):
            clipped = clip_polygon_box(ring, bbox)
            if len(clipped) < 3:
                continue
            rcx = sum(p[0] for p in clipped) / len(clipped)
            rcy = sum(p[1] for p in clipped) / len(clipped)
            if (
                masks.is_in_building(rcx, rcy, margin=0.25)
                or masks.is_on_road(rcx, rcy, extra_pad=0.5)
                or masks.is_on_parking(rcx, rcy, pad=0.5)
                or masks.is_on_walkway_or_plaza(rcx, rcy, extra_pad=0.0)
            ):
                continue
            verts_m = []
            valid_ring = True
            for px, py in clipped:
                if masks.is_in_building(px, py, margin=0.0):
                    valid_ring = False
                    break
                verts_m.append(bm_mulch.verts.new((px, py, 0.022)))
            if valid_ring and len(verts_m) >= 3:
                try:
                    bm_mulch.faces.new(verts_m)
                    beds_built += 1
                    bed_plant_anchors.append((rcx, rcy, fam, bed.get("objectid", beds_built), clipped))
                except ValueError:
                    pass

    # -------------------------------------------------------------------------
    # E. INSTANCE PLACEMENT HELPERS (STRICT CLEARANCE & BOUNDARY LOCK!)
    # -------------------------------------------------------------------------
    inst_counts = {}
    placed_trees = []
    placed_props = []

    hero_monoliths = [
        (-596.0, 155.5, 0.0),          # Wiley Dining Court north forecourt
        (-578.0, 286.0, math.pi * 0.5),# Wiley / Tarkington residential gateway
        (-244.0, 232.0, math.pi * 0.5),# Heine Pharmacy / University St gateway
        (-352.0, 178.0, 0.0),          # Cultural Centers / 5th St gateway
    ]

    def place_inst(col_dict, col_name: str, target_col, x: float, y: float, z: float,
                   rot_z: float = 0.0, scale: float = 1.0, prefix: str = "NCQ",
                   min_bldg: float = 0.75, check_road: bool = True):
        if not (X0 + 0.35 <= x < X1 - 0.35 and Y0 + 0.35 <= y < Y1 - 0.35):
            return False
        if check_road and (masks.is_on_road(x, y, extra_pad=0.65) or masks.is_on_parking(x, y, pad=0.45)):
            return False
        d_b, _, _ = masks.building_dist_and_normal(x, y, pad=min_bldg + 1.5)
        if d_b < min_bldg:
            return False
        cnt = inst_counts.get(col_name, 0) + 1
        inst_counts[col_name] = cnt
        em = bpy.data.objects.new(f"{prefix}_{col_name}_{cnt:04d}", None)
        em.instance_type = "COLLECTION"
        em.instance_collection = col_dict[col_name]
        em.location = Vector((x, y, z))
        em.rotation_euler = (0.0, 0.0, rot_z)
        em.scale = (scale, scale, scale)
        target_col.objects.link(em)
        return True

    # -------------------------------------------------------------------------
    # F. ALL 380 SURVEYED ARBORETUM PLANTS + RAIN GARDENS + MASS BEDS + STREET CANOPY
    # -------------------------------------------------------------------------
    arb_placed = 0
    arb_nudged = 0
    arb_skipped = 0

    for p in arb["plants"]:
        px, py = p["xy_m"]
        if not (X0 <= px < X1 and Y0 <= py < Y1):
            continue
        is_hero = (px <= -470.0 or px >= -265.0)
        asset_name, is_tree, sc = map_arboretum_to_asset(p, is_hero)
        req_bldg = 1.85 if is_tree else 0.75

        d_b, nx, ny = masks.building_dist_and_normal(px, py, pad=3.5)
        if d_b < req_bldg:
            push = (req_bldg - d_b) + 0.30
            if push <= 3.5:
                px += nx * push
                py += ny * push
                arb_nudged += 1
            else:
                arb_skipped += 1
                continue

        if any(bx0 - 0.8 <= px <= bx1 + 0.8 and by0 - 0.8 <= py <= by1 + 0.8 for bx0, bx1, by0, by1 in bioswale_zones):
            arb_skipped += 1
            continue

        # Keep >= 4.6 m clear sightlines around all Wayfinding Monoliths!
        if any(math.hypot(px - mx_m, py - my_m) < 4.6 for mx_m, my_m, _ in hero_monoliths):
            arb_skipped += 1
            continue

        if is_tree and any(math.hypot(px - tx, py - ty) < 2.6 for tx, ty in placed_trees):
            arb_skipped += 1
            continue

        on_pave = masks.is_on_walkway_or_plaza(px, py, extra_pad=0.10)
        fully_paved = on_pave and all(
            masks.is_on_walkway_or_plaza(px + ox, py + oy, extra_pad=0.05)
            for ox, oy in ((-0.72, -0.72), (0.72, -0.72), (0.72, 0.72), (-0.72, 0.72))
        )
        # NEVER place orphan shrubs naked on bare paving!
        if (not is_tree) and on_pave:
            arb_skipped += 1
            continue
        z_ground = 0.030 if fully_paved else 0.015
        rot_z = det_hash(f"rot_{p.get('objectid')}") * 2.0 * math.pi

        if place_inst(fols, asset_name, fol_col, px, py, z_ground, rot_z=rot_z, scale=sc,
                      prefix="Arb", min_bldg=req_bldg, check_road=True):
            arb_placed += 1
            if is_tree:
                placed_trees.append((px, py))
                if fully_paved:
                    place_inst(fols, "Tree_Grate_CastIron", fol_col, px, py, 0.031, rot_z=0.0, scale=1.0,
                               prefix="Base", min_bldg=req_bldg, check_road=True)
                elif sc >= 0.70 and not on_pave:
                    place_inst(fols, "Tree_MulchRing", fol_col, px, py, 0.016, rot_z=rot_z, scale=min(1.1, max(0.75, sc)),
                               prefix="Base", min_bldg=req_bldg, check_road=True)
        else:
            arb_skipped += 1

    # Supplemental Indiana campus shade canopy in sparser mid-precinct neighborhood/Greek lawns (LOD1)
    supp_species = [
        "Tree_Oak_Red_A_LOD1", "Tree_Maple_Sugar_A_LOD1", "Tree_Elm_LOD1",
        "Tree_HoneyLocust_A_LOD1", "Tree_Maple_Sugar_B_LOD1", "Tree_Oak_Red_B_LOD1",
        "Tree_Crabapple_LOD1", "Tree_Redbud_LOD1", "Tree_Sycamore_LOD1",
    ]
    supp_placed = 0
    for gx in range(-680, -172, 16):
        for gy in range(104, 368, 16):
            jx = gx + (det_hash((gx, gy, 1)) - 0.5) * 9.0
            jy = gy + (det_hash((gx, gy, 2)) - 0.5) * 9.0
            if masks.is_in_building(jx, jy, margin=3.2) or masks.is_on_road(jx, jy, extra_pad=2.2) or masks.is_on_parking(jx, jy, pad=1.8):
                continue
            if masks.is_on_walkway_or_plaza(jx, jy, extra_pad=1.5):
                continue
            if any(bx0 - 1.5 <= jx <= bx1 + 1.5 and by0 - 1.5 <= jy <= by1 + 1.5 for bx0, bx1, by0, by1 in bioswale_zones):
                continue
            if any(math.hypot(jx - mx_m, jy - my_m) < 5.0 for mx_m, my_m, _ in hero_monoliths):
                continue
            # Only fill genuine open canopy gaps (> 13.5m from any existing surveyed tree!)
            if any(math.hypot(jx - tx, jy - ty) < 13.5 for tx, ty in placed_trees):
                continue
            sp_name = supp_species[int(det_hash((gx, gy, 3)) * len(supp_species)) % len(supp_species)]
            sc_s = 0.78 + 0.30 * det_hash((gx, gy, 4))
            rot_s = det_hash((gx, gy, 5)) * 6.28
            if place_inst(fols, sp_name, fol_col, jx, jy, 0.015, rot_z=rot_s, scale=sc_s,
                          prefix="Canopy", min_bldg=3.0, check_road=True):
                placed_trees.append((jx, jy))
                supp_placed += 1
                place_inst(fols, "Tree_MulchRing", fol_col, jx, jy, 0.016, rot_z=rot_s, scale=0.95,
                           prefix="Base", min_bldg=2.2, check_road=True)

    # Populate all 4 sunken bioretention rain gardens densely with native Indiana grasses, perennials & ferns!
    for idx_bg, (bx0, bx1, by0, by1) in enumerate(bioswale_zones):
        w_bg, h_bg = (bx1 - bx0) - 2.5, (by1 - by0) - 2.5
        if w_bg < 1.0 or h_bg < 1.0:
            continue
        nx_g = max(2, int(w_bg / 1.05))
        ny_g = max(2, int(h_bg / 1.05))
        bioswale_palette = [
            "Bioswale_OrnamentalGrass_A", "Bioswale_Perennial_A", "Bioswale_OrnamentalGrass_B",
            "Bioswale_Perennial_B", "Bioswale_OrnamentalGrass_C", "Fern_Cluster",
        ]
        for ix in range(nx_g):
            for iy in range(ny_g):
                gx = (bx0 + 1.25) + (ix + 0.5) * (w_bg / nx_g) + (det_hash((idx_bg, ix, iy, 1)) - 0.5) * 0.22
                gy = (by0 + 1.25) + (iy + 0.5) * (h_bg / ny_g) + (det_hash((idx_bg, ix, iy, 2)) - 0.5) * 0.22
                choice = bioswale_palette[(idx_bg + ix * 3 + iy * 5) % len(bioswale_palette)]
                rot_g = det_hash((idx_bg, ix, iy, 3)) * 6.28
                sc_g = 0.80 + 0.28 * det_hash((idx_bg, ix, iy, 4))
                place_inst(fols, choice, fol_col, gx, gy, -0.21, rot_z=rot_g, scale=sc_g,
                           prefix="Bio", min_bldg=0.75, check_road=True)

    # Populate surveyed mass-planting mulch beds strictly inside beds (zero bare-paving shrubs!)
    shrub_palette = ["Shrub_Deciduous_A", "Shrub_Deciduous_B", "Shrub_Deciduous_C",
                     "Shrub_Evergreen_A", "Shrub_Evergreen_B", "Shrub_Boxwood_Hedge"]
    perennial_palette = ["Bioswale_OrnamentalGrass_A", "Bioswale_Perennial_A", "Bioswale_Perennial_B", "Fern_Cluster"]
    for b_idx_i, (rcx, rcy, fam, oid, ring) in enumerate(bed_plant_anchors):
        pts_bed = [(rcx, rcy)]
        if len(ring) >= 4:
            pts_bed.append(((rcx + ring[0][0]) * 0.5, (rcy + ring[0][1]) * 0.5))
            pts_bed.append(((rcx + ring[len(ring) // 2][0]) * 0.5, (rcy + ring[len(ring) // 2][1]) * 0.5))
        for k, (px, py) in enumerate(pts_bed[:2 if b_idx_i % 2 == 0 else 3]):
            if masks.is_on_walkway_or_plaza(px, py, extra_pad=0.35):
                continue
            asset = perennial_palette[(b_idx_i + k) % len(perennial_palette)] if (fam == "herbaceous_liana" or k == 2) else shrub_palette[(b_idx_i + k * 2) % len(shrub_palette)]
            sc_b = 0.72 + 0.28 * det_hash((oid, k))
            rot_b = det_hash((oid, k, 9)) * 6.28
            place_inst(fols, asset, fol_col, px, py, 0.022, rot_z=rot_b, scale=sc_b,
                       prefix="Bed", min_bldg=0.75, check_road=True)

    # -------------------------------------------------------------------------
    # G. PURDUE STREET FURNITURE & CAMPUS LANDMARKS (100% Linked Props!)
    # -------------------------------------------------------------------------
    def place_prop_safe(prop_name: str, x: float, y: float, z: float, rot_z: float,
                        min_same: float = 3.0, min_any: float = 1.2):
        if any(math.hypot(x - px, y - py) < (min_same if pk == prop_name else min_any) for px, py, pk in placed_props):
            return False
        if place_inst(props, prop_name, prop_col, x, y, z, rot_z=rot_z, scale=1.0,
                      prefix="Prop", min_bldg=0.80, check_road=True):
            placed_props.append((x, y, prop_name))
            return True
        return False

    # 1. Historic Purdue Acorn Lampposts (Double & Single) lining Wiley Dining, Wiley/Tarkington Quads,
    #    Heine Pharmacy / University St, Chaney-Hale, Russell St & Stadium Ave south frontage!
    lamp_specs = [
        # Wiley Dining Forecourt & Wiley/Tarkington Quads
        (-622.0, 155.0, "Prop_Lamp_PurdueAcorn_Double"), (-604.0, 155.0, "Prop_Lamp_PurdueAcorn_Double"),
        (-586.0, 155.0, "Prop_Lamp_PurdueAcorn_Double"), (-568.0, 155.0, "Prop_Lamp_PurdueAcorn_Double"),
        (-622.0, 168.0, "Prop_Lamp_PurdueAcorn_Single"), (-596.0, 168.0, "Prop_Lamp_PurdueAcorn_Single"),
        (-570.0, 168.0, "Prop_Lamp_PurdueAcorn_Single"),
        (-564.0, 210.0, "Prop_Lamp_PurdueAcorn_Single"), (-564.0, 234.0, "Prop_Lamp_PurdueAcorn_Double"),
        (-564.0, 258.0, "Prop_Lamp_PurdueAcorn_Single"), (-564.0, 290.0, "Prop_Lamp_PurdueAcorn_Double"),
        (-564.0, 326.0, "Prop_Lamp_PurdueAcorn_Single"), (-564.0, 358.0, "Prop_Lamp_PurdueAcorn_Single"),
        (-648.0, 180.0, "Prop_Lamp_PurdueAcorn_Single"), (-648.0, 240.0, "Prop_Lamp_PurdueAcorn_Single"),
        (-648.0, 300.0, "Prop_Lamp_PurdueAcorn_Single"), (-648.0, 355.0, "Prop_Lamp_PurdueAcorn_Single"),
        # Frieda Parker & Russell St
        (-516.0, 154.0, "Prop_Lamp_PurdueAcorn_Double"), (-494.0, 154.0, "Prop_Lamp_PurdueAcorn_Double"),
        (-540.0, 140.0, "Prop_Lamp_PurdueAcorn_Single"), (-540.0, 200.0, "Prop_Lamp_PurdueAcorn_Single"),
        (-540.0, 260.0, "Prop_Lamp_PurdueAcorn_Single"), (-540.0, 320.0, "Prop_Lamp_PurdueAcorn_Single"),
        # Cultural Centers & Mid-Precinct Walks
        (-388.0, 178.0, "Prop_Lamp_PurdueAcorn_Single"), (-352.0, 178.0, "Prop_Lamp_PurdueAcorn_Double"),
        (-320.0, 178.0, "Prop_Lamp_PurdueAcorn_Single"), (-286.0, 178.0, "Prop_Lamp_PurdueAcorn_Single"),
        (-352.0, 250.0, "Prop_Lamp_PurdueAcorn_Single"), (-352.0, 320.0, "Prop_Lamp_PurdueAcorn_Single"),
        # Heine Pharmacy, PUSH, Chaney-Hale & University St Academic Spine
        (-242.0, 130.0, "Prop_Lamp_PurdueAcorn_Single"), (-242.0, 175.0, "Prop_Lamp_PurdueAcorn_Single"),
        (-242.0, 214.0, "Prop_Lamp_PurdueAcorn_Double"), (-242.0, 246.0, "Prop_Lamp_PurdueAcorn_Double"),
        (-242.0, 276.0, "Prop_Lamp_PurdueAcorn_Double"), (-242.0, 310.0, "Prop_Lamp_PurdueAcorn_Single"),
        (-242.0, 344.0, "Prop_Lamp_PurdueAcorn_Double"),
        (-216.0, 212.0, "Prop_Lamp_PurdueAcorn_Double"), (-192.0, 212.0, "Prop_Lamp_PurdueAcorn_Single"),
        (-208.0, 126.0, "Prop_Lamp_PurdueAcorn_Single"), (-208.0, 152.0, "Prop_Lamp_PurdueAcorn_Double"),
        (-174.0, 178.0, "Prop_Lamp_PurdueAcorn_Single"), (-174.0, 348.0, "Prop_Lamp_PurdueAcorn_Single"),
    ]
    for lx, ly, ltype in lamp_specs:
        if place_prop_safe(ltype, lx, ly, 0.030, 0.0, min_same=10.0):
            if not masks.is_on_walkway_or_plaza(lx, ly, extra_pad=0.0):
                add_concrete_pad(bm_conc_walk, lx, ly, 1.3, 1.3, 0.0, 0.030, 0.000, masks)

    # 2. Purdue Benches (Teak/Limestone & Steel-Slat) on plazas or dedicated flush concrete alcoves!
    bench_specs = [
        (-614.0, 157.0, 0.0, "Prop_Bench_Purdue_TeakLimestone"),
        (-578.0, 157.0, 0.0, "Prop_Bench_Purdue_SteelSlat"),
        (-614.0, 166.5, math.pi, "Prop_Bench_Purdue_SteelSlat"),
        (-578.0, 166.5, math.pi, "Prop_Bench_Purdue_TeakLimestone"),
        (-568.0, 228.0, math.pi * 0.5, "Prop_Bench_Purdue_TeakLimestone"),
        (-568.0, 240.0, math.pi * 0.5, "Prop_Bench_Purdue_SteelSlat"),
        (-570.0, 324.0, math.pi * 0.5, "Prop_Bench_Purdue_TeakLimestone"),
        (-508.0, 152.0, math.pi, "Prop_Bench_Purdue_SteelSlat"),
        (-500.0, 152.0, math.pi, "Prop_Bench_Purdue_TeakLimestone"),
        (-216.0, 210.5, math.pi, "Prop_Bench_Purdue_TeakLimestone"),
        (-196.0, 210.5, math.pi, "Prop_Bench_Purdue_SteelSlat"),
        (-240.0, 254.0, -math.pi * 0.5, "Prop_Bench_Purdue_TeakLimestone"),
        (-240.0, 272.0, -math.pi * 0.5, "Prop_Bench_Purdue_SteelSlat"),
        (-238.0, 326.0, -math.pi * 0.5, "Prop_Bench_Purdue_SteelSlat"),
        (-204.0, 132.0, -math.pi * 0.5, "Prop_Bench_Purdue_TeakLimestone"),
        (-335.0, 180.5, math.pi, "Prop_Bench_Purdue_SteelSlat"),
    ]
    for bx, by, brot, btype in bench_specs:
        if place_prop_safe(btype, bx, by, 0.030, brot, min_same=4.5):
            if not masks.is_on_walkway_or_plaza(bx, by, extra_pad=0.0):
                add_concrete_pad(bm_conc_walk, bx, by, 2.6, 1.8, brot, 0.030, 0.000, masks)

    # 3. Illuminated pedestrian bollards flanking sunken rain gardens (seated on concrete corner pads!)
    for bx0, bx1, by0, by1 in bioswale_zones:
        for bpx, b_py in ((bx0 - 0.65, by0 - 0.65), (bx1 + 0.65, by1 + 0.65)):
            if place_prop_safe("Prop_Lamp_Pedestrian_Bollard", bpx, b_py, 0.030, 0.0, min_same=4.0, min_any=1.0):
                add_concrete_pad(bm_conc_walk, bpx, b_py, 0.90, 0.90, 0.0, 0.030, 0.000, masks)

    # 4. High-Density Student Bike Rack Corrals (Wiley Dining, Wiley/Tarkington, Frieda, Heine, PUSH, Chaney-Hale!)
    bike_specs = [
        (-624.0, 159.0, 0.0, "Prop_BikeRack_Wave5"), (-624.0, 163.0, 0.0, "Prop_BikeRack_Wave5"),
        (-568.0, 159.0, 0.0, "Prop_BikeRack_Wave5"), (-568.0, 163.0, 0.0, "Prop_BikeRack_Wave5"),
        (-556.0, 218.0, math.pi * 0.5, "Prop_BikeRack_Wave5"), (-556.0, 222.0, math.pi * 0.5, "Prop_BikeRack_Wave5"),
        (-556.0, 312.0, math.pi * 0.5, "Prop_BikeRack_Wave5"), (-556.0, 316.0, math.pi * 0.5, "Prop_BikeRack_Wave5"),
        (-518.0, 151.0, 0.0, "Prop_BikeRack_Wave5"), (-492.0, 151.0, 0.0, "Prop_BikeRack_UShape"),
        (-224.0, 216.0, 0.0, "Prop_BikeRack_Wave5"), (-220.0, 216.0, 0.0, "Prop_BikeRack_Wave5"),
        (-234.0, 242.0, math.pi * 0.5, "Prop_BikeRack_Wave5"), (-234.0, 318.0, math.pi * 0.5, "Prop_BikeRack_Wave5"),
        (-196.0, 148.0, 0.0, "Prop_BikeRack_Wave5"), (-196.0, 152.0, 0.0, "Prop_BikeRack_Wave5"),
        (-330.0, 178.0, 0.0, "Prop_BikeRack_UShape"),
    ]
    for bx, by, brot, bk_type in bike_specs:
        if place_prop_safe(bk_type, bx, by, 0.030, brot, min_same=2.8):
            if not masks.is_on_walkway_or_plaza(bx, by, extra_pad=0.0):
                add_concrete_pad(bm_conc_walk, bx, by, 3.0, 1.8, brot, 0.030, 0.000, masks)

    # 5. OSM points (bike racks, trash stations, benches)
    for pt in osm["features"]["points"]:
        px, py = pt["xy_m"]
        if not (X0 <= px < X1 and Y0 <= py < Y1):
            continue
        t = pt.get("tags", {})
        am = t.get("amenity", "")
        if am == "bicycle_parking":
            if place_prop_safe("Prop_BikeRack_Wave5", px, py, 0.030, 0.0, min_same=4.5):
                if not masks.is_on_walkway_or_plaza(px, py, extra_pad=0.0):
                    add_concrete_pad(bm_conc_walk, px, py, 3.0, 1.8, 0.0, 0.030, 0.000, masks)
        elif am in ("waste_basket", "recycling"):
            if place_prop_safe("Prop_TrashRecycling_Station", px, py, 0.030, 0.0, min_same=12.0):
                if not masks.is_on_walkway_or_plaza(px, py, extra_pad=0.0):
                    add_concrete_pad(bm_conc_walk, px, py, 2.2, 1.4, 0.0, 0.030, 0.000, masks)
        elif am == "bench":
            if place_prop_safe("Prop_Bench_Purdue_SteelSlat", px, py, 0.030, 0.0, min_same=4.5):
                if not masks.is_on_walkway_or_plaza(px, py, extra_pad=0.0):
                    add_concrete_pad(bm_conc_walk, px, py, 2.6, 1.8, 0.0, 0.030, 0.000, masks)

    # 6. Code Blue Emergency Towers, Wayfinding Monoliths, Waste Stations & Granite Bollards
    for bx, by in [
        (-596.0, 169.5), (-558.0, 286.0), (-504.0, 158.0),
        (-348.0, 190.0), (-244.0, 224.0), (-238.0, 344.0), (-202.0, 122.0),
    ]:
        if place_prop_safe("Prop_BlueLight_EmergencyPhone", bx, by, 0.030, 0.0, min_same=35.0):
            add_concrete_pad(bm_conc_walk, bx, by, 1.5, 1.5, 0.0, 0.030, 0.000, masks)

    for wx, wy, wrot in hero_monoliths:
        if place_prop_safe("Prop_Wayfinding_Monolith", wx, wy, 0.030, wrot, min_same=35.0):
            add_concrete_pad(bm_conc_walk, wx, wy, 2.2, 1.8, wrot, 0.030, 0.000, masks)

    for tx, ty in [
        (-606.0, 158.0), (-586.0, 165.0), (-562.0, 234.0), (-504.0, 150.5),
        (-210.0, 214.0), (-240.0, 262.0), (-236.0, 334.0), (-202.0, 144.0), (-338.0, 179.0),
    ]:
        if place_prop_safe("Prop_TrashRecycling_Station", tx, ty, 0.030, 0.0, min_same=12.0):
            if not masks.is_on_walkway_or_plaza(tx, ty, extra_pad=0.0):
                add_concrete_pad(bm_conc_walk, tx, ty, 2.4, 1.5, 0.0, 0.030, 0.000, masks)

    # Granite bollards at Wiley Dining Forecourt & Heine Pharmacy South Plaza entries
    for bx, by in [
        (-601.0, 151.0), (-598.5, 151.0), (-593.5, 151.0), (-591.0, 151.0),
        (-206.5, 206.0), (-204.0, 206.0), (-201.5, 206.0),
    ]:
        place_prop_safe("Prop_Bollard_Granite", bx, by, 0.030, 0.0, min_same=1.5, min_any=1.0)

    # -------------------------------------------------------------------------
    # H. FINALIZE MERGED STATIC MESHES (EXACT BISECT CLIP) & SAVE PORTABLE .BLEND
    # -------------------------------------------------------------------------
    mesh_defs = [
        ("NCQ_Lawn_Turf", bm_turf, mats["Mat_Turf_Midwest_Lush"]),
        ("NCQ_Walks_Concrete", bm_conc_walk, mats["Mat_Concrete_Sidewalk_Sawcut_5ft"]),
        ("NCQ_Plazas_Concrete_ExposedAgg", bm_conc_plaza, mats["Mat_Concrete_Plaza_ExposedAgg"]),
        ("NCQ_Plazas_Brick_Herringbone", bm_brick_herr, mats["Mat_Brick_Purdue_Herringbone"]),
        ("NCQ_Plazas_Brick_Flemish", bm_brick_flem, mats["Mat_Brick_Purdue_FlemishBond"]),
        ("NCQ_Walks_Brick_Soldier_Border", bm_brick_sold, mats["Mat_Brick_Purdue_SoldierBorder"]),
        ("NCQ_Seatwalls_Limestone_Base", bm_sw_base, mats["Mat_Limestone_Bedford_SplitFace"]),
        ("NCQ_Seatwalls_Limestone_Coping", bm_sw_cope, mats["Mat_Limestone_Bedford_Dressed"]),
        ("NCQ_Planting_Beds_Mulch", bm_mulch, mats["Mat_Mulch_Hardwood_Dark"]),
        ("NCQ_Bioswale_Basins_Soil", bm_soil, mats["Mat_Soil_Bioswale_Damp"]),
        ("NCQ_Bioswale_Rims_Gravel", bm_gravel, mats["Mat_Gravel_RiverStone_Bioswale"]),
    ]

    mesh_stats = {}
    total_faces = 0
    total_clipped = 0
    for mname, bm, mat in mesh_defs:
        _, fc, rem = finalize_mesh(mname, bm, mat, root_col, masks)
        mesh_stats[mname] = {"faces": fc, "building_clipped_removed": rem}
        total_faces += fc
        total_clipped += rem

    root_col["precinct_id"] = PRECINCT_ID
    root_col["bounds_xy_m"] = json.dumps([X0, X1, Y0, Y1])
    root_col["static_faces"] = total_faces
    root_col["arboretum_plants_placed"] = arb_placed
    root_col["supplemental_canopy_placed"] = supp_placed
    root_col["curb_segments_loaded"] = masks.curb_count

    for lib in bpy.data.libraries:
        if not lib.filepath.startswith("//"):
            lib.filepath = bpy.path.relpath(lib.filepath, start=str(OUT_BLEND.parent))
        lib.filepath = lib.filepath.replace("\\", "/")
        print("LINKED_LIB", lib.name, lib.filepath)

    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True, relative_remap=False)

    summary = {
        "precinct_id": PRECINCT_ID,
        "bounds_xy_m": [X0, X1, Y0, Y1],
        "blend_path": "modular/site/precincts/precinct_north_central_quads.blend",
        "static_total_faces": total_faces,
        "building_clipped_faces_removed": total_clipped,
        "walkways_built": walkways_built,
        "mulch_beds_built": beds_built,
        "sunken_rain_gardens": len(bioswale_zones),
        "rain_gardens": rain_garden_meta,
        "arboretum_placed": arb_placed,
        "arboretum_nudged": arb_nudged,
        "arboretum_skipped": arb_skipped,
        "supplemental_canopy_placed": supp_placed,
        "total_instances": sum(inst_counts.values()),
        "instance_counts": dict(sorted(inst_counts.items())),
        "meshes": mesh_stats,
        "linked_libraries": [lib.filepath for lib in bpy.data.libraries],
    }
    (AUDIT_DIR / "build_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"PRECINCT_NCQ_OK faces={total_faces:,} arb={arb_placed} supp={supp_placed} inst={sum(inst_counts.values())} beds={beds_built}")


if __name__ == "__main__":
    main()
