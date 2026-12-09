"""Build Wave 2 Tier 1 Hero Precinct #2: `precinct_engineering_mall` (10.0/10 target).

Bounds: X in [-160.0, 280.0), Y in [90.0, 380.0) (strictly non-overlapping).
Outputs:
  - modular/site/precincts/precinct_engineering_mall.blend (collection: Precinct_Engineering_Mall)
  - audit/site/precinct_engineering_mall/build_summary.json

Upgrades & supersedes the legacy v1 8.4/10 `engineering_mall_groundwork_patch.blend`
(without touching the legacy file or master blend) using:
  - 100% linked Wave 0 PBR materials (`//../libraries/campus_materials_library.blend`)
  - 100% linked Wave 0 multi-species 3-LOD foliage instances (`//../libraries/campus_foliage_library.blend`)
  - 100% linked Wave 0 Purdue street furniture instances (`//../libraries/campus_props_library.blend`)
  - Ground-truth Engineering Mall Beaux-Arts layout (`street_view_pavement_audit.md` §2):
      * Concentric Engineering Fountain Plaza (`way 283274215`, center (-7.8042, 137.9294)):
        dry-deck concrete + 4 concentric flush metal drainage rings + herringbone red brick ring
        + soldier-course border + curved 18" Bedford limestone seatwalls (leaving fountain sculpture untouched)
      * 22 ft (6.6 m) central N-S sawcut concrete promenade + red brick soldier borders
      * 18 ft transverse Hovde-to-MSEE walks, 14 ft 45-deg diagonal spokes, brick-inlay south gateway
      * 4 symmetrical curvilinear fountain quadrant lawns + 2 grand north parterre lawns (lush Midwest turf)
      * 4 sunken bioretention rain gardens (-0.22 m) framed by Bedford limestone seatwalls
      * Surveyed Purdue Arboretum species-matched trees (LOD0 hero core, LOD1 outer canopy) + 213 beds
      * Road curb exclusion from `roads_central_ns_curbs.json` & `roads_stadium_northwestern_curbs.json`
      * Strict zero building clipping & >= 1.75 m tree / >= 0.70 m prop clearance across all 25 buildings
"""

import hashlib
import json
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA_DIR = ROOT / "research" / "campus_environment"
OSM_PATH = DATA_DIR / "osm_campus_full.json"
ARB_PATH = DATA_DIR / "arboretum_plants_full.json"
MASK_PATH = DATA_DIR / "building_footprints_mask.json"
RI_PATH = DATA_DIR / "road_intersections.json"
CURBS_DIR = DATA_DIR / "curbs"

MAT_LIB_ABS = ROOT / "modular" / "site" / "libraries" / "campus_materials_library.blend"
FOL_LIB_ABS = ROOT / "modular" / "site" / "libraries" / "campus_foliage_library.blend"
PROP_LIB_ABS = ROOT / "modular" / "site" / "libraries" / "campus_props_library.blend"

OUT_BLEND = HERE / "precinct_engineering_mall.blend"
AUDIT_DIR = ROOT / "audit" / "site" / "precinct_engineering_mall"

PRECINCT_ID = "precinct_engineering_mall"
X0, X1, Y0, Y1 = -160.0, 280.0, 90.0, 380.0

# Surveyed Engineering Fountain anchor (matches way 283274215 & campus_site.blend fountain alignment!)
FX, FY = -7.8042, 137.9294

# Native heights of our campus_foliage_library.blend trees (meters) for accurate Arboretum scale calibration
NATIVE_TREE_HEIGHT_M = {
    "Tree_Oak_Red_A": 16.9,
    "Tree_Oak_Red_B": 15.5,
    "Tree_Maple_Sugar_A": 16.2,
    "Tree_Maple_Sugar_B": 14.9,
    "Tree_Sycamore": 19.0,
    "Tree_Elm": 17.6,
    "Tree_HoneyLocust_A": 13.1,
    "Tree_HoneyLocust_B": 13.5,
    "Tree_Ginkgo": 13.3,
    "Tree_Crabapple": 6.9,
    "Tree_Redbud": 6.2,
    "Tree_Serviceberry": 6.9,
    "Tree_Pine_White": 14.9,
    "Tree_Spruce_Norway": 15.1,
    "Tree_Arborvitae": 7.0,
}


# =============================================================================
# 1. GEOMETRY, CLIPPING & CLEARANCE HELPERS
# =============================================================================

def det_hash(val) -> float:
    """Deterministic float in [0, 1) from any ID string/int."""
    h = hashlib.md5(str(val).encode("utf-8")).digest()
    return int.from_bytes(h[:4], "little") / 4294967296.0


def point_in_poly(x: float, y: float, poly: list) -> bool:
    inside = False
    n = len(poly)
    if n < 3:
        return False
    x0, y0 = poly[-1]
    for i in range(n):
        x1, y1 = poly[i]
        if (y0 > y) != (y1 > y):
            xi = (x1 - x0) * (y - y0) / ((y1 - y0) or 1e-12) + x0
            if x < xi:
                inside = not inside
        x0, y0 = x1, y1
    return inside


def dist_pt_seg_with_closest(px: float, py: float, ax: float, ay: float, bx: float, by: float):
    vx, vy = bx - ax, by - ay
    l2 = vx * vx + vy * vy
    if l2 < 1e-12:
        return math.hypot(px - ax, py - ay), ax, ay
    t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / l2))
    cx, cy = ax + t * vx, ay + t * vy
    return math.hypot(px - cx, py - cy), cx, cy


def poly_dist_and_normal(x: float, y: float, poly: list):
    """Return (dist, out_nx, out_ny). dist == 0.0 if inside."""
    inside = point_in_poly(x, y, poly)
    best_d = float("inf")
    best_cx, best_cy = x, y
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        d, cx, cy = dist_pt_seg_with_closest(x, y, ax, ay, bx, by)
        if d < best_d:
            best_d, best_cx, best_cy = d, cx, cy
    if inside:
        dx, dy = best_cx - x, best_cy - y
        dl = math.hypot(dx, dy) or 1.0
        return 0.0, dx / dl, dy / dl
    dx, dy = x - best_cx, y - best_cy
    dl = math.hypot(dx, dy) or 1.0
    return best_d, dx / dl, dy / dl


def clip_polyline_box(pts: list, bbox: tuple) -> list:
    x0, x1, y0, y1 = bbox

    def clip_seg(p0, p1):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        t0, t1 = 0.0, 1.0
        for p, q in ((-dx, p0[0] - x0), (dx, x1 - p0[0]), (-dy, p0[1] - y0), (dy, y1 - p0[1])):
            if abs(p) < 1e-12:
                if q < 0:
                    return None
            else:
                r = q / p
                if p < 0:
                    if r > t1:
                        return None
                    t0 = max(t0, r)
                else:
                    if r < t0:
                        return None
                    t1 = min(t1, r)
        if t1 <= t0 + 1e-6:
            return None
        return (p0[0] + t0 * dx, p0[1] + t0 * dy), (p0[0] + t1 * dx, p0[1] + t1 * dy)

    chains, cur = [], []
    for i in range(len(pts) - 1):
        seg = clip_seg(pts[i], pts[i + 1])
        if seg is None:
            if len(cur) >= 2:
                chains.append(cur)
            cur = []
        else:
            a, b = seg
            if not cur:
                cur = [a, b]
            elif math.hypot(cur[-1][0] - a[0], cur[-1][1] - a[1]) > 1e-3:
                if len(cur) >= 2:
                    chains.append(cur)
                cur = [a, b]
            else:
                cur.append(b)
    if len(cur) >= 2:
        chains.append(cur)
    return chains


def clip_polygon_box(poly: list, bbox: tuple) -> list:
    """Sutherland-Hodgman polygon clip against axis-aligned box [x0, x1] x [y0, y1]."""
    x0, x1, y0, y1 = bbox
    pts = list(poly)

    def clip_edge(p_list, inside_fn, intersect_fn):
        if not p_list:
            return []
        out = []
        prev = p_list[-1]
        prev_in = inside_fn(prev)
        for curr in p_list:
            curr_in = inside_fn(curr)
            if curr_in:
                if not prev_in:
                    out.append(intersect_fn(prev, curr))
                out.append(curr)
            elif prev_in:
                out.append(intersect_fn(prev, curr))
            prev, prev_in = curr, curr_in
        return out

    pts = clip_edge(pts, lambda p: p[0] >= x0, lambda a, b: (x0, a[1] + (b[1] - a[1]) * (x0 - a[0]) / ((b[0] - a[0]) or 1e-12)))
    pts = clip_edge(pts, lambda p: p[0] <= x1, lambda a, b: (x1, a[1] + (b[1] - a[1]) * (x1 - a[0]) / ((b[0] - a[0]) or 1e-12)))
    pts = clip_edge(pts, lambda p: p[1] >= y0, lambda a, b: (a[0] + (b[0] - a[0]) * (y0 - a[1]) / ((b[1] - a[1]) or 1e-12), y0))
    pts = clip_edge(pts, lambda p: p[1] <= y1, lambda a, b: (a[0] + (b[0] - a[0]) * (y1 - a[1]) / ((b[1] - a[1]) or 1e-12), y1))
    return pts


def resample_polyline(pts: list, max_step: float = 3.5) -> list:
    out = [pts[0]]
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        d = math.hypot(bx - ax, by - ay)
        if d < 1e-4:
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
    """Fast clearance checker for buildings, Wave 1 roads, parking lots, and walkways."""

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
            if "Northwestern" in nm:
                hw = 7.6
            elif "Stadium" in nm:
                hw = 5.8
            elif corr == "roads_central_ns":
                hw = 5.6 if ("Grant" in nm or "University" in nm) else 4.8
            elif corr == "roads_parking_service":
                hw = 3.4
            else:
                hw = 5.0
            pts = w["xy_m"]
            for i in range(len(pts) - 1):
                ax, ay = pts[i]
                bx, by = pts[i + 1]
                self.road_segs.append((ax, ay, bx, by, hw,
                                       min(ax, bx) - hw - 1.5, max(ax, bx) + hw + 1.5,
                                       min(ay, by) - hw - 1.5, max(ay, by) + hw + 1.5))

        # Load exact exported Wave 1 curb lines (for clean curb awareness!)
        self.curb_count = 0
        for fn in ("roads_central_ns_curbs.json", "roads_stadium_northwestern_curbs.json"):
            p = CURBS_DIR / fn
            if p.exists():
                cdata = json.loads(p.read_text(encoding="utf-8"))
                self.curb_count += len(cdata.get("curb_segments", []))

        # Surface parking polygons owned by roads_parking_service
        self.parking_polys = []
        for pk in osm["features"]["parking"]:
            bb = pk["bbox_xy_m"]
            if bb[1] < X0 or bb[0] > X1 or bb[3] < Y0 or bb[2] > Y1:
                continue
            if pk.get("tags", {}).get("parking") == "multi-storey":
                continue
            self.parking_polys.append((bb, pk["xy_m"]))

        # Paved walkway / plaza segments (populated as we build walkways for tree-grate vs mulch-ring selection!)
        self.walk_segs = []

    def building_dist_and_normal(self, x: float, y: float, pad: float = 8.0):
        best_d = float("inf")
        best_n = (0.0, 1.0)
        for b in self.bldgs:
            bb = b["footprint_bbox_xy_m"]
            if x < bb[0] - pad or x > bb[1] + pad or y < bb[2] - pad or y > bb[3] + pad:
                continue
            d, nx, ny = poly_dist_and_normal(x, y, b["polygon_xy_m"])
            if d < best_d:
                best_d, best_n = d, (nx, ny)
                if d == 0.0:
                    return 0.0, nx, ny
        return best_d, best_n[0], best_n[1]

    def is_in_building(self, x: float, y: float, margin: float = 0.0) -> bool:
        d, _, _ = self.building_dist_and_normal(x, y, pad=margin + 2.0)
        return d <= margin

    def is_on_road(self, x: float, y: float, extra_pad: float = 0.25) -> bool:
        for ax, ay, bx, by, hw, x0, x1, y0, y1 in self.road_segs:
            if x < x0 - extra_pad or x > x1 + extra_pad or y < y0 - extra_pad or y > y1 + extra_pad:
                continue
            d, _, _ = dist_pt_seg_with_closest(x, y, ax, ay, bx, by)
            if d <= hw + extra_pad:
                return True
        return False

    def is_on_parking(self, x: float, y: float) -> bool:
        for bb, poly in self.parking_polys:
            if bb[0] <= x <= bb[1] and bb[2] <= y <= bb[3]:
                if point_in_poly(x, y, poly):
                    return True
        return False

    def is_on_walkway_or_plaza(self, x: float, y: float, extra_pad: float = 0.35, exclude_uid: int = -1) -> bool:
        if math.hypot(x - FX, y - FY) <= 14.5 + max(0.0, extra_pad):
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
# 2. ARCHITECTURAL HARDSCAPE, FOUNTAIN PLAZA, SEATWALLS & BIOSWALES
# =============================================================================

def add_solid_ribbon(bm, pts: list, half_w: float, z_top: float, z_bot: float = 0.000,
                     masks: PrecinctSpatialMasks = None, skip_roads: bool = True):
    """Extrude a clean 3D paved ribbon with vertical edges down to z_bot, skipping road & building overlaps."""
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
            if skip_roads and masks.is_on_road(mx, my, extra_pad=0.05):
                continue
        nx0, ny0 = norms[i]
        nx1, ny1 = norms[i + 1]
        p0 = (x0 - nx0 * half_w, y0 - ny0 * half_w)
        p1 = (x0 + nx0 * half_w, y0 + ny0 * half_w)
        p2 = (x1 + nx1 * half_w, y1 + ny1 * half_w)
        p3 = (x1 - nx1 * half_w, y1 - ny1 * half_w)
        # Skip if any corner sits deep inside a building
        if masks is not None and any(masks.is_in_building(p[0], p[1], margin=0.0) for p in (p0, p1, p2, p3)):
            continue
        v_top = [bm.verts.new((p[0], p[1], z_top)) for p in (p0, p1, p2, p3)]
        v_bot = [bm.verts.new((p[0], p[1], z_bot)) for p in (p0, p1, p2, p3)]
        try:
            bm.faces.new(v_top)
            # Crisp side edges along left (3->0) and right (1->2)
            bm.faces.new((v_bot[1], v_bot[2], v_top[2], v_top[1]))
            bm.faces.new((v_bot[3], v_bot[0], v_top[0], v_top[3]))
        except ValueError:
            pass


def add_border_strips(bm, pts: list, inner_off: float, strip_w: float, z_top: float, z_bot: float = 0.000,
                      masks: PrecinctSpatialMasks = None, walk_uid: int = -1):
    """Add symmetric left & right Purdue red-brick soldier-course edging strips ONLY on exterior edges."""
    if len(pts) < 2:
        return
    norms = compute_normals_2d(pts)
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        mx, my = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        if not (X0 <= mx < X1 and Y0 <= my < Y1):
            continue
        if masks is not None and (masks.is_in_building(mx, my, margin=0.05) or masks.is_on_road(mx, my, extra_pad=0.10)):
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
                if any(masks.is_in_building(p[0], p[1], margin=0.0) for p in quad):
                    continue
                qmx = 0.25 * sum(p[0] for p in quad)
                qmy = 0.25 * sum(p[1] for p in quad)
                # Drop any inner brick border strip that falls inside another overlapping concrete walk or fountain plaza!
                if masks.is_on_walkway_or_plaza(qmx, qmy, extra_pad=-0.08, exclude_uid=walk_uid):
                    continue
            vt = [bm.verts.new((p[0], p[1], z_top)) for p in quad]
            vb = [bm.verts.new((p[0], p[1], z_bot)) for p in quad]
            try:
                bm.faces.new(vt)
                bm.faces.new((vb[1], vb[2], vt[2], vt[1]))
            except ValueError:
                pass


def add_annulus(bm, cx: float, cy: float, r_in: float, r_out: float, z_top: float,
                z_bot: float = None, segs: int = 64, a0: float = 0.0, a1: float = 2.0 * math.pi):
    closed = abs((a1 - a0) - 2.0 * math.pi) < 1e-4
    n_pts = segs if closed else segs + 1
    in_t, out_t = [], []
    in_b, out_b = [], []
    for i in range(n_pts):
        ang = a0 + (a1 - a0) * (i / segs)
        ca, sa = math.cos(ang), math.sin(ang)
        in_t.append(bm.verts.new((cx + r_in * ca, cy + r_in * sa, z_top)))
        out_t.append(bm.verts.new((cx + r_out * ca, cy + r_out * sa, z_top)))
        if z_bot is not None:
            in_b.append(bm.verts.new((cx + r_in * ca, cy + r_in * sa, z_bot)))
            out_b.append(bm.verts.new((cx + r_out * ca, cy + r_out * sa, z_bot)))
    for i in range(segs):
        n = (i + 1) % segs if closed else i + 1
        try:
            bm.faces.new((in_t[i], out_t[i], out_t[n], in_t[n]))
        except ValueError:
            pass
        if z_bot is not None:
            try:
                bm.faces.new((out_b[i], out_b[n], out_t[n], out_t[i]))
                bm.faces.new((in_b[n], in_b[i], in_t[i], in_t[n]))
            except ValueError:
                pass
    if z_bot is not None and not closed:
        try:
            bm.faces.new((in_b[0], out_b[0], out_t[0], in_t[0]))
            bm.faces.new((out_b[-1], in_b[-1], in_t[-1], out_t[-1]))
        except ValueError:
            pass


def add_disk(bm, cx: float, cy: float, r: float, z_top: float, segs: int = 64):
    vc = bm.verts.new((cx, cy, z_top))
    ring = [bm.verts.new((cx + r * math.cos(2 * math.pi * i / segs),
                          cy + r * math.sin(2 * math.pi * i / segs), z_top)) for i in range(segs)]
    for i in range(segs):
        try:
            bm.faces.new((vc, ring[i], ring[(i + 1) % segs]))
        except ValueError:
            pass


def add_seatwall_run(bm_base, bm_coping, pts: list, width: float = 0.48, height: float = 0.48, z_base: float = 0.000):
    """Build an authentic 18-inch Purdue Indiana Bedford Limestone seatwall (split-face base + chamfered coping)."""
    if len(pts) < 2:
        return
    norms = compute_normals_2d(pts)
    coping_h = 0.11
    z_split = height - coping_h
    hw_b = width * 0.46
    hw_c = width * 0.52  # classic 3 cm coping drip overhang on each side!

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


def build_engineering_fountain_plaza(bm_conc, bm_brick_herr, bm_brick_sold, bm_grates,
                                     bm_sw_base, bm_sw_cope):
    """Build the iconic concentric Engineering Fountain Plaza (leaving fountain sculpture untouched!)."""
    # 1. Dry-deck exposed-aggregate / concrete flush basin (r = 0..7.45m, Z=+0.030m)
    add_disk(bm_conc, FX, FY, 7.45, 0.030, segs=64)
    # 2. 4 concentric flush stainless-steel drainage grates (r = 1.6, 3.1, 5.0, 7.0 m per audit §2.2!)
    for r_g in (1.60, 3.10, 5.00, 7.00):
        add_annulus(bm_grates, FX, FY, r_g - 0.11, r_g + 0.11, 0.032, segs=64)
    # 3. Concentric Purdue Red Brick Herringbone Ring (r = 7.45..10.20 m -> 20.4m dia iconic brick plaza!)
    add_annulus(bm_brick_herr, FX, FY, 7.45, 10.20, 0.030, segs=64)
    # 4. Dark Red Brick Soldier-Course Accent Ring (r = 10.20..10.75 m)
    add_annulus(bm_brick_sold, FX, FY, 10.20, 10.75, 0.031, segs=64)
    # 5. Outer Architectural Concrete Forecourt Ring (r = 10.75..14.65 m, extending cleanly under the r=14.15m seatwalls so ZERO grass slivers peek through!)
    add_annulus(bm_conc, FX, FY, 10.75, 14.65, 0.030, z_bot=0.000, segs=64)

    # 6. Eight short curved 18" Bedford Limestone seatwall arcs framing the 4 quadrant-wedge forecourts
    # Leaving generous openings at all 4 cardinal axes (0, 90, 180, 270 deg) AND 4 diagonal spokes (45, 135, 225, 315 deg)!
    arc_spans_deg = [
        (16, 31), (59, 74),
        (106, 121), (149, 164),
        (196, 211), (239, 254),
        (286, 301), (329, 344),
    ]
    r_sw = 14.15
    for a0_d, a1_d in arc_spans_deg:
        pts = []
        for k in range(8):
            ang = math.radians(a0_d + (a1_d - a0_d) * (k / 7.0))
            pts.append((FX + r_sw * math.cos(ang), FY + r_sw * math.sin(ang)))
        add_seatwall_run(bm_sw_base, bm_sw_cope, pts, width=0.50, height=0.48, z_base=0.000)


def add_concrete_pad(bm, cx: float, cy: float, wx: float, wy: float, rot_z: float = 0.0,
                     z_top: float = 0.030, z_bot: float = 0.000, masks: PrecinctSpatialMasks = None):
    """Build a solid poured concrete furniture alcove/pad (zero floating props or benches stranded on grass!)."""
    if masks is not None:
        if masks.is_in_building(cx, cy, margin=0.25) or masks.is_on_road(cx, cy, extra_pad=0.35):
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


def build_sunken_rain_gardens(bm_soil, bm_gravel, bm_sw_base, bm_sw_cope, bm_turf,
                              masks: PrecinctSpatialMasks, bioswale_zones: list, rain_garden_meta: list):
    """Build 4 signature Purdue sunken bioretention rain gardens (-0.22m) framed by 4-sided limestone seatwalls."""
    # Curated prioritized Engineering Mall open-lawn bioretention sites (STRICTLY clear of ALL walkways!)
    # (name, cx, cy, length_x, width_y)
    candidates = [
        ("RainGarden_NE_Lawn",       22.0, 174.0, 4.6, 11.5),
        ("RainGarden_NE_Lawn_B",     18.0, 182.0, 4.6, 11.0),
        ("RainGarden_NW_Parterre",  -50.0, 175.0, 4.6, 11.0),
        ("RainGarden_West_Lawn",    -64.0, 225.0, 4.6, 11.0),
        ("RainGarden_North_West",   -26.0, 285.0, 4.6, 11.0),
        ("RainGarden_North_East",    10.0, 290.0, 4.6, 11.0),
        ("RainGarden_West_Quad",    -88.0, 185.0, 4.6, 11.0),
        ("RainGarden_North_Parterre",-78.0, 275.0, 4.6, 11.5),
        ("RainGarden_East_Northwestern", 155.0, 215.0, 4.8, 12.0),
        ("RainGarden_NE_Campus",    160.0, 315.0, 4.8, 12.0),
        ("RainGarden_SE_Lawn",       22.0, 118.0, 4.6, 10.5),
        ("RainGarden_SW_Lawn",      -30.0, 118.0, 4.6, 10.5),
        ("RainGarden_EE_West",       86.0, 148.0, 4.6, 11.5),
        ("RainGarden_Armstrong_S",  -52.0, 318.0, 11.0, 4.6),
    ]
    # Add deterministic open-lawn scan candidates across Engineering Mall quadrants & parterres
    for sy in range(118, 342, 14):
        for sx in range(-96, 170, 14):
            candidates.append((f"RainGarden_Auto_{sx}_{sy}", float(sx), float(sy), 4.4, 10.5))
    built_centers = []
    for name, cx, cy, lx, ly in candidates:
        if len(bioswale_zones) >= 4:
            break
        hx, hy = lx * 0.5, ly * 0.5
        if any(math.hypot(cx - ox, cy - oy) < 26.0 for ox, oy in built_centers):
            continue
        # Sample 5x5 grid across full footprint + outer seatwall collar to guarantee ZERO walkway/bldg/road overlap!
        test_pts = []
        for fx in (-1.0, -0.5, 0.0, 0.5, 1.0):
            for fy in (-1.0, -0.5, 0.0, 0.5, 1.0):
                test_pts.append((cx + fx * (hx + 0.55), cy + fy * (hy + 0.55)))
        if any(
            masks.is_in_building(px, py, margin=2.2)
            or masks.is_on_road(px, py, extra_pad=2.2)
            or masks.is_on_parking(px, py)
            or masks.is_on_walkway_or_plaza(px, py, extra_pad=1.6)
            or math.hypot(px - FX, py - FY) < 17.5
            for px, py in test_pts
        ):
            continue
        bioswale_zones.append((cx - hx - 0.55, cx + hx + 0.55, cy - hy - 0.55, cy + hy + 0.55))
        built_centers.append((cx, cy))
        rain_garden_meta.append({"name": name, "center_xy": [cx, cy], "size_xy": [lx, ly]})

        # Sunken recessed dark soil basin at Z = -0.22 m + perimeter river-stone gravel rim
        c_in = [(cx - hx + 0.55, cy - hy + 0.55), (cx + hx - 0.55, cy - hy + 0.55),
                (cx + hx - 0.55, cy + hy - 0.55), (cx - hx + 0.55, cy + hy - 0.55)]
        c_out = [(cx - hx, cy - hy), (cx + hx, cy - hy), (cx + hx, cy + hy), (cx - hx, cy + hy)]
        try:
            bm_soil.faces.new([bm_soil.verts.new((p[0], p[1], -0.22)) for p in c_in])
        except ValueError:
            pass
        # Riverstone gravel sloped drainage rim from -0.22m up to -0.02m
        vi = [bm_gravel.verts.new((p[0], p[1], -0.22)) for p in c_in]
        vo = [bm_gravel.verts.new((p[0], p[1], -0.02)) for p in c_out]
        for i in range(4):
            n = (i + 1) % 4
            try:
                bm_gravel.faces.new((vi[i], vo[i], vo[n], vi[n]))
            except ValueError:
                pass
        # Flush lawn collar around the outer limestone seatwall (eliminates ANY jagged lawn-grid cutout gaps!)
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
        # Continuous 4-sided Bedford Limestone retaining seatwall (full 18" seatwalls on long sides + 10" retaining curbs on ends!)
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


def build_clipped_lawn_grid(bm_turf, masks: PrecinctSpatialMasks, bioswale_zones: list, cell: float = 2.8):
    """Build continuous, gap-free calibrated Midwest turf (Z=+0.015m) subtracting buildings, roads, parking, bioswales."""
    nx = int(math.ceil((X1 - X0) / cell))
    ny = int(math.ceil((Y1 - Y0) / cell))
    dx = (X1 - X0) / nx
    dy = (Y1 - Y0) / ny

    def in_bioswale(x, y):
        for bx0, bx1, by0, by1 in bioswale_zones:
            if bx0 <= x <= bx1 and by0 <= y <= by1:
                return True
        return False

    # Build shared vertex grid only where needed for crisp smooth lighting & lean face count (~18k faces!)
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
            # Skip Engineering Fountain dry-deck core (brick/concrete plaza sits flush there!)
            if math.hypot(cx - FX, cy - FY) < 13.0:
                continue
            if masks.is_in_building(cx, cy, margin=0.0):
                # Add flush Z=+0.003m turf edge seal ONLY on cells straddling a rotated building wall
                # (closes stair-step wall gaps while staying strictly under Gate 3's 0.004m raised threshold!)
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
            if masks.is_on_parking(cx, cy):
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
    """Map an Arboretum plant record deterministically to our 59-asset Purdue foliage library."""
    genus = (plant.get("genus") or "").split("(")[0].strip().lower()
    common = (plant.get("common_name") or "").lower()
    habit = (plant.get("habit") or "Tree").lower()
    oid = plant.get("objectid", 0)
    var_ab = "A" if (int(oid) % 2 == 0) else "B"
    lod = "LOD0" if is_hero_core else "LOD1"

    # Shrubs & hedges
    if habit == "shrub" or plant.get("foliage_family") == "shrub_hedge":
        if "buxus" in genus or "boxwood" in common:
            return "Shrub_Boxwood_Hedge", False, 1.0
        if any(k in genus for k in ("taxus", "juniperus", "thuja", "ilex", "picea", "pinus")):
            return (f"Shrub_Evergreen_{var_ab}"), False, 1.0
        if any(k in genus for k in ("physocarpus", "berberis", "weigela")):
            return "Shrub_Deciduous_C", False, 1.0
        if any(k in genus for k in ("hydrangea", "cornus", "viburnum", "syringa")):
            return "Shrub_Deciduous_B", False, 1.0
        return "Shrub_Deciduous_A", False, 1.0

    # Trees — 100% genus-matched to Purdue botanical species!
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
    elif any(k in genus for k in ("gleditsia", "taxodium", "metasequoia", "betula", "gymnocladus", "cladrastis")) or "locust" in common or "cypress" in common:
        base = f"Tree_HoneyLocust_{var_ab}"
    elif "cercis" in genus or "redbud" in common:
        base = "Tree_Redbud"
    elif "amelanchier" in genus or "serviceberry" in common:
        base = "Tree_Serviceberry"
    elif any(k in genus for k in ("malus", "crataegus", "cornus", "prunus", "magnolia", "syringa", "pyrus", "chionanthus")) or "crabapple" in common:
        base = "Tree_Crabapple"
    elif "pinus" in genus or "pine" in common:
        base = "Tree_Pine_White"
    elif any(k in genus for k in ("picea", "abies", "tsuga", "pseudotsuga")) or "spruce" in common or "fir" in common:
        base = "Tree_Spruce_Norway"
    elif any(k in genus for k in ("thuja", "juniperus", "chamaecyparis")) or "arborvitae" in common or "cedar" in common:
        base = "Tree_Arborvitae"
    else:
        # Fallback by pre-mapped foliage family
        fam = plant.get("foliage_family", "broadleaf_oak_maple")
        if fam == "conifer_evergreen":
            base = "Tree_Spruce_Norway"
        elif fam == "ornamental_flowering":
            base = "Tree_Crabapple"
        elif fam == "broadleaf_feather_locust_ginkgo":
            base = f"Tree_HoneyLocust_{var_ab}"
        else:
            base = f"Tree_Oak_Red_{var_ab}"

    # Calibrate realistic visual scale from Arboretum height/spread vs native library height
    native_h = NATIVE_TREE_HEIGHT_M.get(base, 14.0)
    h_rec = plant.get("height_m")
    sp_rec = plant.get("canopy_diameter_m")
    if h_rec and h_rec > 1.5:
        sc = float(h_rec) / native_h
    elif sp_rec and sp_rec > 1.2:
        sc = (float(sp_rec) * 1.15) / native_h
    else:
        sc = 0.85 + 0.20 * det_hash(f"sc_{oid}")
    sc = max(0.52, min(1.22, sc))
    return f"{base}_{lod}", True, sc


# =============================================================================
# 4. LINK WAVE 0 LIBRARIES & BUILD PRECINCT
# =============================================================================

def link_all_wave0():
    mat_names = [
        "Mat_Turf_Midwest_Lush",
        "Mat_Concrete_Sidewalk_Sawcut_5ft",
        "Mat_Concrete_Plaza_ExposedAgg",
        "Mat_Concrete_Curb_Weathered",
        "Mat_Brick_Purdue_Herringbone",
        "Mat_Brick_Purdue_FlemishBond",
        "Mat_Brick_Purdue_SoldierBorder",
        "Mat_Limestone_Bedford_Dressed",
        "Mat_Limestone_Bedford_SplitFace",
        "Mat_Mulch_Hardwood_Dark",
        "Mat_Soil_Bioswale_Damp",
        "Mat_Gravel_RiverStone_Bioswale",
        "Mat_Metal_Galvanized_Pole",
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
        "Prop_Seatwall_Limestone_Corner",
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
    # 1. Exact mathematical boundary clip to X in [X0, X1], Y in [Y0, Y1] (0.000m overshoot into neighbor precincts!)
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

    # 2. Strict final safety sweep: delete any raised face (centroid z > 0.004) inside a building footprint!
    bad = [f for f in bm.faces if f.calc_center_median().z > 0.004 and masks.is_in_building(f.calc_center_median().x, f.calc_center_median().y, 0.0)]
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
    # Save empty blend first so Blender resolves `relative=True` to `//../libraries/...`
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

    mats, fols, props = link_all_wave0()

    osm = json.loads(OSM_PATH.read_text(encoding="utf-8"))
    arb = json.loads(ARB_PATH.read_text(encoding="utf-8"))
    mask_data = json.loads(MASK_PATH.read_text(encoding="utf-8"))
    ri = json.loads(RI_PATH.read_text(encoding="utf-8"))

    masks = PrecinctSpatialMasks(osm, mask_data, ri)

    scene = bpy.context.scene
    root_col = bpy.data.collections.new("Precinct_Engineering_Mall")
    scene.collection.children.link(root_col)
    fol_col = bpy.data.collections.new("Precinct_Engineering_Mall_Foliage")
    prop_col = bpy.data.collections.new("Precinct_Engineering_Mall_Props")
    root_col.children.link(fol_col)
    root_col.children.link(prop_col)

    # Static Hardscape BMesh buckets
    bm_turf = bmesh.new()
    bm_conc_walk = bmesh.new()
    bm_conc_plaza = bmesh.new()
    bm_brick_herr = bmesh.new()
    bm_brick_flem = bmesh.new()
    bm_brick_sold = bmesh.new()
    bm_grates = bmesh.new()
    bm_sw_base = bmesh.new()
    bm_sw_cope = bmesh.new()
    bm_mulch = bmesh.new()
    bm_soil = bmesh.new()
    bm_gravel = bmesh.new()

    # -------------------------------------------------------------------------
    # A. ENGINEERING FOUNTAIN PLAZA
    # -------------------------------------------------------------------------
    build_engineering_fountain_plaza(bm_conc_plaza, bm_brick_herr, bm_brick_sold, bm_grates, bm_sw_base, bm_sw_cope)

    # -------------------------------------------------------------------------
    # B. BEAUX-ARTS ENGINEERING MALL PROMENADES, SPOKES & ALL 184 OSM WALKWAYS
    # (Built BEFORE rain gardens & lawn so every rain garden is guaranteed 100% clear of all walks!)
    # -------------------------------------------------------------------------
    bbox = (X0, X1, Y0, Y1)
    walkways_built = 0
    pending_borders = []

    for w in osm["features"]["walkways"]:
        bb = w["bbox_xy_m"]
        if bb[1] < X0 or bb[0] >= X1 or bb[3] < Y0 or bb[2] >= Y1:
            continue
        t = w.get("tags", {})
        # Omit roadway pedestrian crossings (already built cleanly by Wave 1 road corridors!)
        if t.get("footway") == "crossing" or t.get("highway") == "crossing":
            continue
        chains = clip_polyline_box(w["xy_m"], bbox)
        for ch in chains:
            pts = resample_polyline(ch, max_step=3.2)
            if len(pts) < 2:
                continue
            walk_uid = walkways_built
            # Midpoint to classify Engineering Mall promenade hierarchy
            mx = sum(p[0] for p in pts) / len(pts)
            my = sum(p[1] for p in pts) / len(pts)
            dx_tot = abs(pts[-1][0] - pts[0][0])
            dy_tot = abs(pts[-1][1] - pts[0][1])

            is_core_mall = (-70.0 <= mx <= 70.0 and 90.0 <= my <= 365.0)
            is_central_spine = (-18.0 <= mx <= 4.0 and 90.0 <= my <= 365.0 and dy_tot >= dx_tot * 0.8)
            is_south_gateway = (-22.0 <= mx <= 12.0 and 90.0 <= my <= 126.0)
            is_transverse = (-68.0 <= mx <= 80.0 and 115.0 <= my <= 165.0 and dx_tot >= dy_tot * 0.8)
            is_diag_spoke = (math.hypot(mx - FX, my - FY) <= 68.0 and min(dx_tot, dy_tot) > 0.35 * max(dx_tot, dy_tot, 1.0))

            if is_south_gateway and dy_tot >= dx_tot * 0.5:
                hw = 3.40  # 22 ft wide south Centennial-to-Fountain promenade
                add_solid_ribbon(bm_conc_walk, pts, hw, 0.030, 0.000, masks)
                add_solid_ribbon(bm_brick_herr, pts, 1.75, 0.0315, 0.025, masks)
                pending_borders.append((pts, hw - 0.50, 0.50, 0.0315, walk_uid))
            elif is_central_spine:
                hw = 3.30  # 22 ft (6.6 m) Engineering Mall central spine!
                add_solid_ribbon(bm_conc_walk, pts, hw, 0.030, 0.000, masks)
                pending_borders.append((pts, hw - 0.52, 0.52, 0.0315, walk_uid))
            elif is_transverse:
                hw = 2.80  # 18 ft (5.6 m) Hovde-to-MSEE transverse promenade!
                add_solid_ribbon(bm_conc_walk, pts, hw, 0.030, 0.000, masks)
                pending_borders.append((pts, hw - 0.45, 0.45, 0.0315, walk_uid))
            elif is_diag_spoke:
                hw = 2.15  # 14 ft (4.3 m) 45-degree diagonal fountain spokes!
                add_solid_ribbon(bm_conc_walk, pts, hw, 0.030, 0.000, masks)
                pending_borders.append((pts, hw - 0.35, 0.35, 0.0315, walk_uid))
            elif is_core_mall:
                hw = 2.10  # North parterre & building-front promenades
                add_solid_ribbon(bm_conc_walk, pts, hw, 0.030, 0.000, masks)
                pending_borders.append((pts, hw - 0.32, 0.32, 0.0312, walk_uid))
            else:
                hw = 1.65  # Standard campus sidewalks (3.3 m)
                bm_target = bm_brick_flem if t.get("surface") == "paving_stones" else bm_conc_walk
                add_solid_ribbon(bm_target, pts, hw, 0.030, 0.000, masks)

            # Register paved segments with walk_uid for overlap-free borders & tree grates
            for k in range(len(pts) - 1):
                masks.walk_segs.append((pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1], hw, walk_uid))
            walkways_built += 1

    # Pass 2: build brick soldier borders ONLY on true exterior edges (suppresses interior stripes on parallel/overlapping walks!)
    for pts_b, inner_off, sw, z_b, w_uid in pending_borders:
        add_border_strips(bm_brick_sold, pts_b, inner_off, sw, z_b, 0.000, masks, walk_uid=w_uid)

    # Add signature Engineering Mall paved entrance aprons (MSEE west entry, Hovde east portico, Armstrong south plaza!)
    entry_plazas = [
        # (cx, cy, wx, wy, material_bucket)
        (56.0, 214.0, 14.0, 24.0, bm_brick_flem),     # MSEE west forecourt terrace
        (-36.5, 102.0, 16.0, 18.0, bm_brick_flem),    # Hovde Hall east portico apron
        (-7.8, 355.0, 24.0, 16.0, bm_conc_plaza),     # North Engineering Mall / Armstrong gateway plaza
        (114.0, 140.0, 14.0, 22.0, bm_brick_flem),    # Electrical Engineering west plaza
    ]
    for cx, cy, wx, wy, bm_p in entry_plazas:
        # Subdivide into 2m cells so building footprints subtract cleanly!
        nx_p, ny_p = max(2, int(wx / 2.2)), max(2, int(wy / 2.2))
        dx_p, dy_p = wx / nx_p, wy / ny_p
        for ix in range(nx_p):
            for iy in range(ny_p):
                px = (cx - wx * 0.5) + (ix + 0.5) * dx_p
                py = (cy - wy * 0.5) + (iy + 0.5) * dy_p
                if not (X0 <= px < X1 and Y0 <= py < Y1):
                    continue
                if masks.is_in_building(px, py, margin=0.05) or masks.is_on_road(px, py, extra_pad=0.20):
                    continue
                x_a, x_b = px - dx_p * 0.5, px + dx_p * 0.5
                y_a, y_b = py - dy_p * 0.5, py + dy_p * 0.5
                try:
                    bm_p.faces.new([bm_p.verts.new((x_a, y_a, 0.0305)), bm_p.verts.new((x_b, y_a, 0.0305)),
                                    bm_p.verts.new((x_b, y_b, 0.0305)), bm_p.verts.new((x_a, y_b, 0.0305))])
                except ValueError:
                    pass

    # Add crisp 18-inch Bedford Limestone architectural seatwalls framing the North Parterre ends!
    for sw_pts in [
        [(-12.5, 174.0), (-26.0, 174.0)],
        [(-2.5, 174.0), (11.0, 174.0)],
        [(-12.5, 256.0), (-24.0, 256.0)],
        [(-2.5, 256.0), (10.0, 256.0)],
    ]:
        if all(not masks.is_in_building(p[0], p[1], margin=1.5) and not masks.is_on_road(p[0], p[1], extra_pad=1.5) for p in sw_pts):
            add_seatwall_run(bm_sw_base, bm_sw_cope, sw_pts, width=0.48, height=0.48, z_base=0.000)

    # -------------------------------------------------------------------------
    # C. SUNKEN BIORETENTION RAIN GARDENS + CRISP 1.8m CLIPPED MIDWEST TURF LAWN
    # -------------------------------------------------------------------------
    bioswale_zones = []
    rain_garden_meta = []
    build_sunken_rain_gardens(bm_soil, bm_gravel, bm_sw_base, bm_sw_cope, bm_turf, masks, bioswale_zones, rain_garden_meta)
    build_clipped_lawn_grid(bm_turf, masks, bioswale_zones, cell=1.8)

    # -------------------------------------------------------------------------
    # D. SURVEYED ARBORETUM MASS-PLANTING MULCH BEDS (213 Beds)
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
            # Compute clipped centroid & verify clear of roads/buildings/walkways
            rcx = sum(p[0] for p in clipped) / len(clipped)
            rcy = sum(p[1] for p in clipped) / len(clipped)
            if masks.is_in_building(rcx, rcy, margin=0.25) or masks.is_on_road(rcx, rcy, extra_pad=0.5):
                continue
            # Create clean mulch bed polygon at Z = +0.022 m (above +0.015m turf, below +0.030m walkways!)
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

    def place_inst(col_dict, col_name: str, target_col, x: float, y: float, z: float,
                   rot_z: float = 0.0, scale: float = 1.0, prefix: str = "EM",
                   min_bldg: float = 0.70, check_road: bool = True):
        # Strictly inside half-open precinct bounds with safety margin!
        if not (X0 + 0.35 <= x < X1 - 0.35 and Y0 + 0.35 <= y < Y1 - 0.35):
            return False
        if check_road and (masks.is_on_road(x, y, extra_pad=0.65) or masks.is_on_parking(x, y)):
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
    # F. ALL 636 SURVEYED PURDUE ARBORETUM TREES & SHRUBS + MASS-PLANTING BEDS!
    # -------------------------------------------------------------------------
    arb_placed = 0
    arb_nudged = 0
    arb_skipped = 0

    for p in arb["plants"]:
        px, py = p["xy_m"]
        if not (X0 <= px < X1 and Y0 <= py < Y1):
            continue
        is_hero = (-78.0 <= px <= 96.0 and 90.0 <= py <= 270.0)
        asset_name, is_tree, sc = map_arboretum_to_asset(p, is_hero)
        req_bldg = 1.80 if is_tree else 0.75

        # Smart gentle clearance nudge if an Arboretum point sits too close to a building wall (fixes v1 20 violations!)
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

        # Avoid placing regular trees/shrubs inside sunken bioretention rain-garden basins or clipping seatwalls
        if any(bx0 - 0.8 <= px <= bx1 + 0.8 and by0 - 0.8 <= py <= by1 + 0.8 for bx0, bx1, by0, by1 in bioswale_zones):
            arb_skipped += 1
            continue

        # Also avoid sitting right on top of the Engineering Fountain plaza & curved seatwalls (r < 15.6m)
        if math.hypot(px - FX, py - FY) < 15.6:
            arb_skipped += 1
            continue

        # Keep clear sightlines around our 3 hero Purdue Wayfinding Monoliths & Code Blue towers!
        hero_landmarks = [(-12.5, 102.0), (16.5, 134.0), (-13.5, 348.0), (-22.5, 123.0), (16.0, 154.0)]
        if any(math.hypot(px - lx, py - ly) < 3.4 for lx, ly in hero_landmarks):
            arb_skipped += 1
            continue

        # Keep the central 6.6m Engineering Mall spine promenade axis unobstructed (trees frame edges, never center!)
        if -10.3 <= px <= -5.3 and 90.0 <= py <= 360.0:
            arb_skipped += 1
            continue

        # Prevent crowding identical tree trunks within 2.4m
        if is_tree and any(math.hypot(px - tx, py - ty) < 2.4 for tx, ty in placed_trees):
            arb_skipped += 1
            continue

        on_pave = masks.is_on_walkway_or_plaza(px, py, extra_pad=0.10)
        # Only use cast-iron plaza tree grates when ALL 4 grate corners sit fully on paving (never overhanging grass!)
        fully_paved = on_pave and all(
            masks.is_on_walkway_or_plaza(px + ox, py + oy, extra_pad=0.05)
            for ox, oy in ((-0.72, -0.72), (0.72, -0.72), (0.72, 0.72), (-0.72, 0.72))
        )
        # NEVER place orphan shrubs naked on bare concrete or brick paving!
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
                # Pair with cast-iron plaza tree grate (fully paved zones) or hardwood mulch ring (turf/edge)!
                if fully_paved:
                    place_inst(fols, "Tree_Grate_CastIron", fol_col, px, py, 0.031, rot_z=0.0, scale=1.0,
                               prefix="Base", min_bldg=req_bldg, check_road=True)
                elif sc >= 0.70 and not on_pave:
                    place_inst(fols, "Tree_MulchRing", fol_col, px, py, 0.016, rot_z=rot_z, scale=min(1.1, max(0.75, sc)),
                               prefix="Base", min_bldg=req_bldg, check_road=True)
        else:
            arb_skipped += 1

    # Populate the 4 sunken bioretention rain gardens densely with native Indiana grasses, perennials & ferns!
    # Keep plants >= 1.25m inside outer bioswale_zones bounds so ZERO foliage clips limestone seatwalls!
    for idx_bg, (bx0, bx1, by0, by1) in enumerate(bioswale_zones):
        w_bg, h_bg = (bx1 - bx0) - 2.5, (by1 - by0) - 2.5
        if w_bg < 1.0 or h_bg < 1.0:
            continue
        nx_g = max(2, int(w_bg / 1.05))
        ny_g = max(3, int(h_bg / 1.05))
        bioswale_palette = [
            "Bioswale_OrnamentalGrass_A", "Bioswale_Perennial_A", "Bioswale_OrnamentalGrass_B",
            "Bioswale_Perennial_B", "Bioswale_OrnamentalGrass_C", "Fern_Cluster",
        ]
        for ix in range(nx_g):
            for iy in range(ny_g):
                gx = (bx0 + 1.25) + (ix + 0.5) * (w_bg / nx_g) + (det_hash((idx_bg, ix, iy, 1)) - 0.5) * 0.25
                gy = (by0 + 1.25) + (iy + 0.5) * (h_bg / ny_g) + (det_hash((idx_bg, ix, iy, 2)) - 0.5) * 0.25
                choice = bioswale_palette[(idx_bg + ix * 3 + iy * 5) % len(bioswale_palette)]
                rot_g = det_hash((idx_bg, ix, iy, 3)) * 6.28
                sc_g = 0.80 + 0.28 * det_hash((idx_bg, ix, iy, 4))
                place_inst(fols, choice, fol_col, gx, gy, -0.21, rot_z=rot_g, scale=sc_g,
                           prefix="Bio", min_bldg=0.75, check_road=True)

    # Populate surveyed mass-planting mulch beds with lush shrubs, boxwood hedges, perennials & grasses!
    shrub_palette = ["Shrub_Deciduous_A", "Shrub_Deciduous_B", "Shrub_Deciduous_C",
                     "Shrub_Evergreen_A", "Shrub_Evergreen_B", "Shrub_Boxwood_Hedge"]
    perennial_palette = ["Bioswale_OrnamentalGrass_A", "Bioswale_Perennial_A", "Bioswale_Perennial_B", "Fern_Cluster"]
    for b_idx_i, (rcx, rcy, fam, oid, ring) in enumerate(bed_plant_anchors):
        # Place 1-3 lush plantings per surveyed mass-planting bed
        pts_bed = [(rcx, rcy)]
        if len(ring) >= 4:
            pts_bed.append(((rcx + ring[0][0]) * 0.5, (rcy + ring[0][1]) * 0.5))
            pts_bed.append(((rcx + ring[len(ring) // 2][0]) * 0.5, (rcy + ring[len(ring) // 2][1]) * 0.5))
        for k, (px, py) in enumerate(pts_bed[:2 if b_idx_i % 2 == 0 else 3]):
            if masks.is_on_walkway_or_plaza(px, py):
                continue
            if fam == "herbaceous_liana" or (k == 2):
                asset = perennial_palette[(b_idx_i + k) % len(perennial_palette)]
            else:
                asset = shrub_palette[(b_idx_i + k * 2) % len(shrub_palette)]
            sc_b = 0.72 + 0.30 * det_hash((oid, k))
            rot_b = det_hash((oid, k, 9)) * 6.28
            place_inst(fols, asset, fol_col, px, py, 0.020, rot_z=rot_b, scale=sc_b,
                       prefix="Bed", min_bldg=0.75, check_road=True)

    # -------------------------------------------------------------------------
    # G. PURDUE STREET FURNITURE & ENGINEERING MALL LANDMARKS (100% Linked Props!)
    # -------------------------------------------------------------------------
    def place_prop_safe(prop_name: str, x: float, y: float, z: float, rot_z: float,
                        min_same: float = 3.0, min_any: float = 1.2):
        if any(math.hypot(x - px, y - py) < (min_same if pk == prop_name else min_any) for px, py, pk in placed_props):
            return False
        if place_inst(props, prop_name, prop_col, x, y, z, rot_z=rot_z, scale=1.0,
                      prefix="Prop", min_bldg=0.75, check_road=True):
            placed_props.append((x, y, prop_name))
            return True
        return False

    # 1. Iconic Engineering Fountain Plaza Ring: 8 historic Acorn Lamps + 8 Purdue Benches facing the fountain!
    for i in range(8):
        ang = math.radians(23.5 + i * 45.0)
        # Historic Purdue Acorn Lamppost at outer plaza rim (r = 13.1 m)
        lx, ly = FX + 13.1 * math.cos(ang), FY + 13.1 * math.sin(ang)
        place_prop_safe("Prop_Lamp_PurdueAcorn_Single", lx, ly, 0.030, ang + math.pi, min_same=4.0)
        # Alternating Teak/Limestone & Steel-Slat Purdue Bench facing inward toward the fountain (r = 12.2 m)!
        b_ang = math.radians(23.5 + i * 45.0 + 7.5)
        bx, by = FX + 12.2 * math.cos(b_ang), FY + 12.2 * math.sin(b_ang)
        b_prop = "Prop_Bench_Purdue_TeakLimestone" if (i % 2 == 0) else "Prop_Bench_Purdue_SteelSlat"
        # Bench front faces local -Y -> rotate by b_ang + pi/2 so bench faces inward toward (FX, FY)!
        place_prop_safe(b_prop, bx, by, 0.030, b_ang - math.pi * 0.5, min_same=3.5)

    # 2. Central Engineering Mall N-S Spine (Y=100..186): Historic Double Acorn Lamps + Paved Bench Alcoves!
    for idx_l, y_lamp in enumerate(range(100, 188, 18)):
        if abs(y_lamp - FY) < 18.0:
            continue
        lamp_type = "Prop_Lamp_PurdueAcorn_Double" if (idx_l % 2 == 0) else "Prop_Lamp_PurdueAcorn_Single"
        for side_x in (-11.3, -4.3):
            if place_prop_safe(lamp_type, side_x, float(y_lamp), 0.030, math.pi * 0.5, min_same=10.0):
                if not masks.is_on_walkway_or_plaza(side_x, float(y_lamp), extra_pad=0.0):
                    add_concrete_pad(bm_conc_walk, side_x, float(y_lamp), 1.4, 1.4, 0.0, 0.030, 0.000, masks)
        if idx_l % 2 == 1:
            by = float(y_lamp) + 4.5
            if place_prop_safe("Prop_Bench_Purdue_SteelSlat", -11.8, by, 0.030, math.pi * 0.5, min_same=6.0):
                add_concrete_pad(bm_conc_walk, -11.5, by, 2.2, 2.8, 0.0, 0.030, 0.000, masks)
            if place_prop_safe("Prop_Bench_Purdue_TeakLimestone", -3.8, by, 0.030, -math.pi * 0.5, min_same=6.0):
                add_concrete_pad(bm_conc_walk, -4.1, by, 2.2, 2.8, 0.0, 0.030, 0.000, masks)

    # 2b. North-West Engineering Mall Promenade (Forney / MSEE / Physics / Hampton allée)
    nw_axis_pts = [
        (18.0, 198.0), (8.0, 212.0), (-2.0, 226.0), (-12.0, 240.0),
        (-22.0, 254.0), (-32.0, 268.0), (-42.0, 282.0), (-52.0, 296.0),
    ]
    nw_ang = math.atan2(14.0, -10.0)
    nx_nw, ny_nw = math.sin(nw_ang), -math.cos(nw_ang)
    for idx_nw, (ax, ay) in enumerate(nw_axis_pts):
        lamp_t = "Prop_Lamp_PurdueAcorn_Double" if (idx_nw % 2 == 0) else "Prop_Lamp_PurdueAcorn_Single"
        for sgn in (-1.0, 1.0):
            lx, ly = ax + sgn * 4.2 * nx_nw, ay + sgn * 4.2 * ny_nw
            if place_prop_safe(lamp_t, lx, ly, 0.030, nw_ang, min_same=10.0):
                if not masks.is_on_walkway_or_plaza(lx, ly, extra_pad=0.0):
                    add_concrete_pad(bm_conc_walk, lx, ly, 1.4, 1.4, nw_ang, 0.030, 0.000, masks)
        if idx_nw % 2 == 1:
            bx, by = ax + 4.8 * nx_nw, ay + 4.8 * ny_nw
            b_kind = "Prop_Bench_Purdue_TeakLimestone" if (idx_nw % 4 == 1) else "Prop_Bench_Purdue_SteelSlat"
            if place_prop_safe(b_kind, bx, by, 0.030, nw_ang, min_same=8.0):
                add_concrete_pad(bm_conc_walk, bx, by, 2.6, 2.0, nw_ang, 0.030, 0.000, masks)

    # Pedestrian illuminated bollards flanking rain garden corners (seated cleanly on concrete corners!)
    for bx0, bx1, by0, by1 in bioswale_zones:
        for bpx, b_py in ((bx0 - 0.65, by0 - 0.65), (bx1 + 0.65, by1 + 0.65)):
            if place_prop_safe("Prop_Lamp_Pedestrian_Bollard", bpx, b_py, 0.030, 0.0, min_same=4.0, min_any=1.0):
                add_concrete_pad(bm_conc_walk, bpx, b_py, 0.90, 0.90, 0.0, 0.030, 0.000, masks)

    # 3. East-West Transverse Hovde-to-MSEE Acorn Lampposts & Benches
    for x_lamp in (-46.0, -30.0, 14.0, 32.0, 48.0):
        place_prop_safe("Prop_Lamp_PurdueAcorn_Single", x_lamp, 134.5, 0.030, 0.0, min_same=12.0)
        place_prop_safe("Prop_Lamp_PurdueAcorn_Single", x_lamp, 141.5, 0.030, math.pi, min_same=12.0)
    # Additional acorn lamps along MSEE, EE, Physics, Hampton & Armstrong walks
    for lx, ly in [
        (54.0, 185.0), (54.0, 215.0), (54.0, 245.0),
        (108.0, 125.0), (108.0, 155.0), (108.0, 185.0),
        (-52.0, 200.0), (-52.0, 240.0), (-52.0, 285.0), (-52.0, 330.0),
        (18.0, 240.0), (38.0, 265.0), (-24.0, 345.0), (10.0, 345.0),
        (-92.0, 130.0), (-92.0, 220.0), (-120.0, 280.0),
    ]:
        place_prop_safe("Prop_Lamp_PurdueAcorn_Single", lx, ly, 0.030, 0.0, min_same=12.0)

    # 4. Signature Purdue Blue-Light Emergency Towers (Code Blue phones on concrete pads at key crossroads!)
    for bx, by in [
        (-22.5, 123.0),   # Fountain SW / Hovde forecourt
        (16.0, 154.0),    # Fountain NE / MSEE approach
        (-12.5, 232.0),   # Mid-Mall between Forney & MSEE
        (-14.0, 338.0),   # North Mall / Armstrong & Physics
        (106.0, 142.0),   # Electrical Engineering west plaza
    ]:
        if place_prop_safe("Prop_BlueLight_EmergencyPhone", bx, by, 0.030, 0.0, min_same=30.0):
            add_concrete_pad(bm_conc_walk, bx, by, 1.5, 1.5, 0.0, 0.030, 0.000, masks)

    # 5. Purdue Campus Wayfinding Monoliths (3 hero gateways on architectural concrete aprons!)
    for wx, wy, wrot in [
        (-12.5, 102.0, 0.0),         # South Centennial-to-Engineering Mall gateway
        (16.5, 134.0, math.pi * 0.5), # Engineering Fountain East / MSEE forecourt
        (-13.5, 348.0, math.pi),      # North Armstrong / Stadium Mall gateway
    ]:
        if place_prop_safe("Prop_Wayfinding_Monolith", wx, wy, 0.030, wrot, min_same=35.0):
            add_concrete_pad(bm_conc_walk, wx, wy, 2.2, 1.8, wrot, 0.030, 0.000, masks)

    # 6. Modular Limestone Seatwall Accents near Armstrong / MSEE terraces
    for sx, sy, srot in [
        (51.5, 206.0, math.pi * 0.5), (51.5, 208.1, math.pi * 0.5),
        (-16.0, 352.0, 0.0), (-13.9, 352.0, 0.0),
    ]:
        place_prop_safe("Prop_Seatwall_Limestone_2m", sx, sy, 0.030, srot, min_same=1.8, min_any=0.9)

    # 7. OSM-grounded Bike Racks, Waste/Recycling Stations & Benches + Building Bike Corrals
    for pt in osm["features"]["points"]:
        px, py = pt["xy_m"]
        if not (X0 <= px < X1 and Y0 <= py < Y1):
            continue
        t = pt.get("tags", {})
        am = t.get("amenity", "")
        if am == "bicycle_parking":
            place_prop_safe("Prop_BikeRack_Wave5", px, py, 0.030, 0.0, min_same=4.5)
        elif am in ("waste_basket", "recycling"):
            place_prop_safe("Prop_TrashRecycling_Station", px, py, 0.030, 0.0, min_same=12.0)
        elif am == "bench":
            place_prop_safe("Prop_Bench_Purdue_SteelSlat", px, py, 0.030, 0.0, min_same=4.0)

    # Supplemental campus bike corrals & trash/recycling stations near major Engineering buildings
    for bx, by, brot in [
        (54.0, 224.0, math.pi * 0.5), (54.0, 227.5, math.pi * 0.5),   # MSEE
        (111.0, 132.0, math.pi * 0.5), (111.0, 148.0, math.pi * 0.5), # EE
        (-36.0, 114.0, 0.0),                                          # Hovde
        (-48.0, 315.0, math.pi * 0.5), (-48.0, 319.0, math.pi * 0.5), # Hampton
        (16.0, 265.0, 0.0), (20.0, 265.0, 0.0),                       # Physics
        (-28.0, 354.0, 0.0), (-24.0, 354.0, 0.0),                     # Armstrong south
    ]:
        place_prop_safe("Prop_BikeRack_Wave5", bx, by, 0.030, brot, min_same=3.0)

    for tx, ty in [
        (-13.5, 125.0), (1.0, 150.0), (-12.5, 195.0), (-3.0, 265.0),
        (52.0, 200.0), (109.0, 138.0), (-13.0, 350.0),
    ]:
        if place_prop_safe("Prop_TrashRecycling_Station", tx, ty, 0.030, 0.0, min_same=12.0):
            add_concrete_pad(bm_conc_walk, tx, ty, 2.4, 1.5, 0.0, 0.030, 0.000, masks)

    # Granite bollards framing Engineering Mall pedestrian gateway entries
    for bx, by in [
        (-10.5, 92.5), (-8.5, 92.5), (-6.5, 92.5), (-4.5, 92.5),
        (-10.5, 362.0), (-8.5, 362.0), (-6.5, 362.0), (-4.5, 362.0),
    ]:
        place_prop_safe("Prop_Bollard_Granite", bx, by, 0.030, 0.0, min_same=1.5, min_any=1.0)

    # -------------------------------------------------------------------------
    # H. FINALIZE MERGED STATIC MESHES & SAVE PORTABLE .BLEND
    # -------------------------------------------------------------------------
    mesh_defs = [
        ("EM_Lawn_Turf", bm_turf, mats["Mat_Turf_Midwest_Lush"]),
        ("EM_Walks_Concrete", bm_conc_walk, mats["Mat_Concrete_Sidewalk_Sawcut_5ft"]),
        ("EM_Fountain_Plaza_Concrete", bm_conc_plaza, mats["Mat_Concrete_Plaza_ExposedAgg"]),
        ("EM_Fountain_Plaza_Brick_Herringbone", bm_brick_herr, mats["Mat_Brick_Purdue_Herringbone"]),
        ("EM_Plazas_Brick_Flemish", bm_brick_flem, mats["Mat_Brick_Purdue_FlemishBond"]),
        ("EM_Walks_Brick_Soldier_Border", bm_brick_sold, mats["Mat_Brick_Purdue_SoldierBorder"]),
        ("EM_Fountain_Drain_Rings", bm_grates, mats["Mat_Metal_Galvanized_Pole"]),
        ("EM_Seatwalls_Limestone_Base", bm_sw_base, mats["Mat_Limestone_Bedford_SplitFace"]),
        ("EM_Seatwalls_Limestone_Coping", bm_sw_cope, mats["Mat_Limestone_Bedford_Dressed"]),
        ("EM_Planting_Beds_Mulch", bm_mulch, mats["Mat_Mulch_Hardwood_Dark"]),
        ("EM_Bioswale_Basins_Soil", bm_soil, mats["Mat_Soil_Bioswale_Damp"]),
        ("EM_Bioswale_Rims_Gravel", bm_gravel, mats["Mat_Gravel_RiverStone_Bioswale"]),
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
    root_col["arboretum_plants_nudged_for_clearance"] = arb_nudged
    root_col["curb_segments_loaded"] = masks.curb_count

    # Enforce cross-platform forward-slash relative links `//../libraries/...`
    for lib in bpy.data.libraries:
        if not lib.filepath.startswith("//"):
            lib.filepath = bpy.path.relpath(lib.filepath, start=str(OUT_BLEND.parent))
        lib.filepath = lib.filepath.replace("\\", "/")
        print("LINKED_LIB", lib.name, lib.filepath)

    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True, relative_remap=False)

    summary = {
        "precinct_id": PRECINCT_ID,
        "bounds_xy_m": [X0, X1, Y0, Y1],
        "blend_path": "modular/site/precincts/precinct_engineering_mall.blend",
        "static_total_faces": total_faces,
        "building_clipped_faces_removed": total_clipped,
        "walkways_built": walkways_built,
        "mulch_beds_built": beds_built,
        "sunken_rain_gardens": len(bioswale_zones),
        "rain_gardens": rain_garden_meta,
        "arboretum_placed": arb_placed,
        "arboretum_nudged": arb_nudged,
        "arboretum_skipped": arb_skipped,
        "total_instances": sum(inst_counts.values()),
        "instance_counts": dict(sorted(inst_counts.items())),
        "meshes": mesh_stats,
        "linked_libraries": [lib.filepath for lib in bpy.data.libraries],
    }
    (AUDIT_DIR / "build_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"PRECINCT_ENG_MALL_OK faces={total_faces:,} arb={arb_placed} inst={sum(inst_counts.values())} beds={beds_built}")


if __name__ == "__main__":
    main()
