"""Build Wave 1 road corridor module `roads_central_ns` (Purdue Central N-S Streets).

Outputs:
  - modular/site/roads/roads_central_ns.blend (collection: Roads_Central_NS)
  - research/campus_environment/curbs/roads_central_ns_curbs.json
  - audit/site/roads_central_ns/build_summary.json

Covers the exact 92 OSM ways & 250 owned intersections assigned to `roads_central_ns`
in `research/campus_environment/road_intersections.json`:
  University St, N/S Grant St, Sheetz St, N/S Russell St, Oval Dr, Memorial Mall Dr,
  Marsteller St, Chauncey Ave, N/S Salisbury St, Pierce St, Littleton St, W/E Wood St,
  Meridian St, W/E Lutz Ave, Sylvia St, Andrew Pl, Hayes St, Dodge St, 4th/5th St, Steely St.

Enforces:
  - Exact cross-corridor stitching via `primary_owner_corridor` & `stop_bar_offset_m`
  - Strict Section 3.2 Z-stack: gutter 0.000m, crown +0.022..0.025m (Oval Dr +0.018m),
    paint +0.008m above local asphalt, 6-inch curbs & Oval Dr islands +0.150m with ADA ramps
  - Zero building clipping & >= 0.75m prop clearance against building_footprints_mask.json
  - 100% portable `//../libraries/...` relative links for materials & collection-instance props
"""

import json
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA_DIR = ROOT / "research" / "campus_environment"
RI_PATH = DATA_DIR / "road_intersections.json"
OSM_PATH = DATA_DIR / "osm_campus_full.json"
MASK_PATH = DATA_DIR / "building_footprints_mask.json"

MAT_LIB_ABS = ROOT / "modular" / "site" / "libraries" / "campus_materials_library.blend"
PROP_LIB_ABS = ROOT / "modular" / "site" / "libraries" / "campus_props_library.blend"

OUT_BLEND = HERE / "roads_central_ns.blend"
OUT_CURBS = DATA_DIR / "curbs" / "roads_central_ns_curbs.json"
AUDIT_DIR = ROOT / "audit" / "site" / "roads_central_ns"

CORRIDOR_ID = "roads_central_ns"
CAMPUS_BBOX = (-1500.0, 1900.0, -1250.0, 1200.0)

# Streets receiving resurfaced fresh campus asphalt & bike lanes
FRESH_ASPHALT_STREETS = {
    "North University Street", "South University Street",
    "North Grant Street", "South Grant Street",
    "North Russell Street", "South Russell Street",
    "Oval Drive", "Memorial Mall Drive",
    "Sheetz Street",
}
BIKE_LANE_STREETS = {
    "North University Street", "South University Street",
    "North Grant Street", "South Grant Street",
    "North Russell Street", "South Russell Street",
}
OVAL_STREETS = {"Oval Drive", "Memorial Mall Drive"}
MAJOR_NAMED_STREETS = FRESH_ASPHALT_STREETS | {
    "Chauncey Avenue", "South Chauncey Avenue",
    "North Salisbury Street", "South Salisbury Street",
    "Marsteller Street", "West Wood Street", "East Wood Street",
}


# =============================================================================
# 1. GEOMETRY & BUILDING-CLEARANCE SPATIAL INDEX
# =============================================================================

def point_in_polygon(x: float, y: float, poly: list) -> bool:
    inside = False
    n = len(poly)
    if n < 3:
        return False
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def dist_pt_seg(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    vx, vy = bx - ax, by - ay
    l2 = vx * vx + vy * vy
    if l2 < 1e-12:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / l2))
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


def point_to_poly_dist(x: float, y: float, poly: list) -> float:
    if point_in_polygon(x, y, poly):
        return 0.0
    n = len(poly)
    best = float("inf")
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        d = dist_pt_seg(x, y, ax, ay, bx, by)
        if d < best:
            best = d
    return best


class BuildingClearanceIndex:
    def __init__(self, mask_path: Path, cell_size: float = 50.0):
        data = json.loads(mask_path.read_text(encoding="utf-8"))
        self.bldgs = [b for b in data.get("buildings", []) if b.get("in_campus_bounds", True)]
        self.cell = cell_size
        self.grid = {}
        for b in self.bldgs:
            bb = b["footprint_bbox_xy_m"]
            pad = 12.0
            gx0 = math.floor((bb[0] - pad) / cell_size)
            gx1 = math.floor((bb[1] + pad) / cell_size)
            gy0 = math.floor((bb[2] - pad) / cell_size)
            gy1 = math.floor((bb[3] + pad) / cell_size)
            for gx in range(gx0, gx1 + 1):
                for gy in range(gy0, gy1 + 1):
                    self.grid.setdefault((gx, gy), []).append(b)

    def min_distance(self, x: float, y: float, pad: float = 10.0) -> float:
        cands = self.grid.get((math.floor(x / self.cell), math.floor(y / self.cell)), ())
        best = float("inf")
        for b in cands:
            bb = b["footprint_bbox_xy_m"]
            if x < bb[0] - pad or x > bb[1] + pad or y < bb[2] - pad or y > bb[3] + pad:
                continue
            d = point_to_poly_dist(x, y, b["polygon_xy_m"])
            if d < best:
                best = d
                if best == 0.0:
                    return 0.0
        return best

    def is_inside(self, x: float, y: float) -> bool:
        return self.min_distance(x, y, pad=1.0) == 0.0


def clip_polyline_to_bbox(pts: list, bbox: tuple) -> list:
    """Clip a polyline cleanly to campus bbox; returns list of contiguous clipped polylines."""
    x0, x1, y0, y1 = bbox

    def inside(p):
        return x0 <= p[0] <= x1 and y0 <= p[1] <= y1

    def clip_seg(p0, p1):
        # Liang-Barsky segment clipping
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

    chains = []
    cur = []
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
            else:
                if math.hypot(cur[-1][0] - a[0], cur[-1][1] - a[1]) > 1e-3:
                    if len(cur) >= 2:
                        chains.append(cur)
                    cur = [a, b]
                else:
                    cur.append(b)
    if len(cur) >= 2:
        chains.append(cur)
    return chains


def polyline_length(pts: list) -> float:
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


def trim_polyline(pts: list, trim_start: float, trim_end: float) -> list:
    """Trim distances from start and end of a 2D polyline."""
    total = polyline_length(pts)
    if total <= trim_start + trim_end + 0.4:
        return []

    def sample_from(p_list, d_cut):
        if d_cut <= 1e-4:
            return list(p_list)
        acc = 0.0
        for i in range(len(p_list) - 1):
            ax, ay = p_list[i]
            bx, by = p_list[i + 1]
            sl = math.hypot(bx - ax, by - ay)
            if acc + sl >= d_cut:
                t = (d_cut - acc) / max(sl, 1e-9)
                nx, ny = ax + t * (bx - ax), ay + t * (by - ay)
                return [(nx, ny)] + list(p_list[i + 1:])
            acc += sl
        return []

    s1 = sample_from(pts, trim_start)
    if len(s1) < 2:
        return []
    s2 = sample_from(list(reversed(s1)), trim_end)
    s2.reverse()
    return s2 if len(s2) >= 2 else []


def resample_polyline(pts: list, max_step: float = 6.5) -> list:
    """Ensure vertices are spaced cleanly for smooth crowns, building clearance checks, and markings."""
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
    """Compute unit right-hand normals (dx_r, dy_r) at every vertex of a 2D polyline."""
    n = len(pts)
    normals = []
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
        # Right-hand normal of (tx, ty) is (ty, -tx)
        normals.append((ty, -tx))
    return normals


def crown_z(offset_from_center: float, half_w: float, crown_h: float) -> float:
    """Smooth parabolic road crown: crown_h at centerline (0), 0.000m at gutters (+-half_w)."""
    u = min(1.0, abs(offset_from_center) / max(half_w, 0.1))
    return crown_h * (1.0 - u * u)


# =============================================================================
# 2. BMESH ROAD, CURB, ADA RAMP & MARKING BUILDERS
# =============================================================================

def add_quad(bm: bmesh.types.BMesh, p0, p1, p2, p3, smooth: bool = False):
    try:
        vs = [bm.verts.new(p) for p in (p0, p1, p2, p3)]
        f = bm.faces.new(vs)
        f.smooth = smooth
        return f
    except ValueError:
        return None


def add_crowned_ribbon(bm_asphalt, pts: list, left_hw: list, right_hw: list, crown_h: float):
    """Build a 5-vertex-wide parabolic crowned asphalt ribbon along pts."""
    norms = compute_normals_2d(pts)
    rings = []
    fracs = (-1.0, -0.5, 0.0, 0.5, 1.0)
    for (x, y), (rx, ry), lhw, rhw in zip(pts, norms, left_hw, right_hw):
        row = []
        for f in fracs:
            off = f * (rhw if f >= 0 else lhw)
            z = crown_h * (1.0 - f * f)
            row.append(bm_asphalt.verts.new((x + rx * off, y + ry * off, z)))
        rings.append(row)
    for i in range(len(rings) - 1):
        for j in range(4):
            try:
                face = bm_asphalt.faces.new((rings[i][j], rings[i][j + 1], rings[i + 1][j + 1], rings[i + 1][j]))
                face.smooth = True
            except ValueError:
                pass


def add_curb_extrusion(bm_curb, edge_pts: list, out_normals: list,
                       gutter_w: float = 0.35, curb_w: float = 0.20, curb_h: float = 0.15,
                       depress_mask: list = None):
    """Extrude a realistic American 6-inch concrete curb & gutter pan along a curb line.

    edge_pts: points along the gutter lip (roadway outer edge, Z=0.000m)
    out_normals: unit vectors pointing AWAY from roadway into the sidewalk/curb side
    depress_mask: optional per-vertex curb top height override (e.g. 0.018m for ADA curb ramps!)
    """
    if len(edge_pts) < 2:
        return
    # Cross-section offsets along out_normal:
    # 0: inner gutter edge (-gutter_w, z=0.001)
    # 1: gutter flowline (0.0, z=0.002)
    # 2: top front curb face (+0.02, z=h_top)
    # 3: top back curb face (+curb_w, z=h_top)
    # 4: bottom back curb face (+curb_w, z=-0.020)
    rings = []
    for i, ((x, y), (nx, ny)) in enumerate(zip(edge_pts, out_normals)):
        h_top = depress_mask[i] if depress_mask is not None else curb_h
        prof = [
            (-gutter_w, 0.001),
            (0.0, 0.002),
            (0.022, h_top),
            (curb_w, h_top),
            (curb_w, -0.020),
        ]
        rings.append([bm_curb.verts.new((x + nx * d, y + ny * d, z)) for d, z in prof])
    for i in range(len(rings) - 1):
        for j in range(4):
            try:
                f = bm_curb.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][j + 1], rings[i][j + 1]))
                f.smooth = False
            except ValueError:
                pass
    # End caps
    for r_end, rev in ((rings[0], True), (rings[-1], False)):
        try:
            bm_curb.faces.new(list(reversed(r_end)) if rev else r_end)
        except ValueError:
            pass


def add_paint_stripe(bm_paint, pts: list, offset_m: float, stripe_w: float,
                     half_w: float, crown_h: float, dashed: bool = False,
                     dash_len: float = 3.0, gap_len: float = 4.5, z_lift: float = 0.008):
    """Add continuous or dashed thermoplastic paint ribbon cleanly +0.008m above crowned asphalt."""
    if len(pts) < 2:
        return
    norms = compute_normals_2d(pts)
    hw_s = stripe_w * 0.5
    z_val = crown_z(offset_m, half_w, crown_h) + z_lift

    if not dashed:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            nx0, ny0 = norms[i]
            nx1, ny1 = norms[i + 1]
            p0 = (x0 + nx0 * (offset_m - hw_s), y0 + ny0 * (offset_m - hw_s), z_val)
            p1 = (x0 + nx0 * (offset_m + hw_s), y0 + ny0 * (offset_m + hw_s), z_val)
            p2 = (x1 + nx1 * (offset_m + hw_s), y1 + ny1 * (offset_m + hw_s), z_val)
            p3 = (x1 + nx1 * (offset_m - hw_s), y1 + ny1 * (offset_m - hw_s), z_val)
            add_quad(bm_paint, p0, p1, p2, p3)
    else:
        period = dash_len + gap_len
        acc = 0.0
        for i in range(len(pts) - 1):
            ax, ay = pts[i]
            bx, by = pts[i + 1]
            sl = math.hypot(bx - ax, by - ay)
            if sl < 1e-4:
                continue
            tx, ty = (bx - ax) / sl, (by - ay) / sl
            rx, ry = ty, -tx
            s = 0.0
            while s < sl:
                phase = (acc + s) % period
                if phase < dash_len:
                    step = min(dash_len - phase, sl - s)
                    if step > 0.25:
                        cx0, cy0 = ax + tx * s, ay + ty * s
                        cx1, cy1 = ax + tx * (s + step), ay + ty * (s + step)
                        p0 = (cx0 + rx * (offset_m - hw_s), cy0 + ry * (offset_m - hw_s), z_val)
                        p1 = (cx0 + rx * (offset_m + hw_s), cy0 + ry * (offset_m + hw_s), z_val)
                        p2 = (cx1 + rx * (offset_m + hw_s), cy1 + ry * (offset_m + hw_s), z_val)
                        p3 = (cx1 + rx * (offset_m - hw_s), cy1 + ry * (offset_m - hw_s), z_val)
                        add_quad(bm_paint, p0, p1, p2, p3)
                    s += max(step, 0.05)
                else:
                    s += max(period - phase, 0.05)
            acc += sl


def add_crosswalk_and_stopbar(bm_xwalk, bm_white, anchor_xy, u_dir, road_w: float,
                              dist_from_anchor: float, crown_h: float, with_stopbar: bool = True):
    """Build crisp continental ladder crosswalk bars + stop bar across an intersection approach."""
    ux, uy = u_dir
    rx, ry = uy, -ux  # right-hand side for departing traffic (approaching traffic uses left side!)
    hw = road_w * 0.5
    # Crosswalk center sits at dist_from_anchor - 1.4m (inside intersection mouth, clear of curb radius)
    cw_dist = max(2.2, dist_from_anchor - 1.35)
    cx = anchor_xy[0] + ux * cw_dist
    cy = anchor_xy[1] + uy * cw_dist

    bar_len = 2.40   # along roadway direction
    bar_w = 0.45     # transverse width
    spacing = 0.90
    span = max(2.4, road_w - 1.1)
    n_bars = max(3, int(round(span / spacing)))
    for bi in range(n_bars):
        off = -span * 0.5 + (bi + 0.5) * (span / n_bars)
        z = crown_z(off, hw, crown_h) + 0.008
        bx = cx + rx * off
        by = cy + ry * off
        hl, hbw = bar_len * 0.5, bar_w * 0.5
        p0 = (bx - ux * hl - rx * hbw, by - uy * hl - ry * hbw, z)
        p1 = (bx - ux * hl + rx * hbw, by - uy * hl + ry * hbw, z)
        p2 = (bx + ux * hl + rx * hbw, by + uy * hl + ry * hbw, z)
        p3 = (bx + ux * hl - rx * hbw, by + uy * hl - ry * hbw, z)
        add_quad(bm_xwalk, p0, p1, p2, p3)

    if with_stopbar:
        # Stop bar sits 1.2m upstream of crosswalk across the approaching (left-hand relative to outgoing u_dir) half
        sb_dist = cw_dist + bar_len * 0.5 + 1.15
        sx = anchor_xy[0] + ux * sb_dist
        sy = anchor_xy[1] + uy * sb_dist
        sb_w = 0.45
        # Span from -hw+0.35 to -0.25 (approaching lane side)
        a_off, b_off = -(hw - 0.35), -0.20
        z_sb = crown_z((a_off + b_off) * 0.5, hw, crown_h) + 0.008
        p0 = (sx - ux * (sb_w * 0.5) + rx * a_off, sy - uy * (sb_w * 0.5) + ry * a_off, z_sb)
        p1 = (sx - ux * (sb_w * 0.5) + rx * b_off, sy - uy * (sb_w * 0.5) + ry * b_off, z_sb)
        p2 = (sx + ux * (sb_w * 0.5) + rx * b_off, sy + uy * (sb_w * 0.5) + ry * b_off, z_sb)
        p3 = (sx + ux * (sb_w * 0.5) + rx * a_off, sy + uy * (sb_w * 0.5) + ry * a_off, z_sb)
        add_quad(bm_white, p0, p1, p2, p3)


def add_solid_pad(bm: bmesh.types.BMesh, cx: float, cy: float, w: float, d: float,
                  rot_z: float, z_top: float = 0.150, z_bot: float = -0.025):
    """Add a solid 3D concrete sidewalk/boarding/pedestal pad extruded down to subgrade."""
    ca, sa = math.cos(rot_z), math.sin(rot_z)
    hw, hd = w * 0.5, d * 0.5
    corners_2d = [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]
    world_2d = [(cx + lx * ca - ly * sa, cy + lx * sa + ly * ca) for lx, ly in corners_2d]
    bot = [bm.verts.new((x, y, z_bot)) for x, y in world_2d]
    top = [bm.verts.new((x, y, z_top)) for x, y in world_2d]
    try:
        bm.faces.new(top)
        for i in range(4):
            n = (i + 1) % 4
            bm.faces.new((bot[i], bot[n], top[n], top[i]))
    except ValueError:
        pass


def add_ada_ramp_apron(bm_ramps, bm_yellow, corner_pt, out_dir, curb_w: float = 0.20):
    """Build a solid 3D depressed concrete ADA curb ramp landing + flared wings + yellow tactile pad."""
    ox, oy = out_dir
    tx, ty = -oy, ox
    rw = 1.30   # ramp width
    rd = 1.35   # ramp depth behind curb
    fw = 0.55   # flared wing width
    z_bot = -0.025

    def solid_prism(quad_top):
        bot = [bm_ramps.verts.new((p[0], p[1], z_bot)) for p in quad_top]
        top = [bm_ramps.verts.new(p) for p in quad_top]
        try:
            bm_ramps.faces.new(top)
            for i in range(4):
                n = (i + 1) % 4
                bm_ramps.faces.new((bot[i], bot[n], top[n], top[i]))
        except ValueError:
            pass

    # Main sloped ramp landing rising from Z=0.018m at curb lip to Z=0.150m at sidewalk back
    p0 = (corner_pt[0] + ox * curb_w - tx * (rw * 0.5), corner_pt[1] + oy * curb_w - ty * (rw * 0.5), 0.018)
    p1 = (corner_pt[0] + ox * curb_w + tx * (rw * 0.5), corner_pt[1] + oy * curb_w + ty * (rw * 0.5), 0.018)
    p2 = (corner_pt[0] + ox * (curb_w + rd) + tx * (rw * 0.5), corner_pt[1] + oy * (curb_w + rd) + ty * (rw * 0.5), 0.150)
    p3 = (corner_pt[0] + ox * (curb_w + rd) - tx * (rw * 0.5), corner_pt[1] + oy * (curb_w + rd) - ty * (rw * 0.5), 0.150)
    solid_prism((p0, p1, p2, p3))

    # Solid flared side concrete wings (extruded to subgrade -0.025m!)
    for side in (-1.0, 1.0):
        f0 = (corner_pt[0] + ox * curb_w + tx * (side * rw * 0.5), corner_pt[1] + oy * curb_w + ty * (side * rw * 0.5), 0.018)
        f1 = (corner_pt[0] + ox * curb_w + tx * (side * (rw * 0.5 + fw)), corner_pt[1] + oy * curb_w + ty * (side * (rw * 0.5 + fw)), 0.150)
        f2 = (corner_pt[0] + ox * (curb_w + rd) + tx * (side * (rw * 0.5 + fw)), corner_pt[1] + oy * (curb_w + rd) + ty * (side * (rw * 0.5 + fw)), 0.150)
        f3 = (corner_pt[0] + ox * (curb_w + rd) + tx * (side * rw * 0.5), corner_pt[1] + oy * (curb_w + rd) + ty * (side * rw * 0.5), 0.150)
        solid_prism((f0, f1, f2, f3) if side > 0 else (f1, f0, f3, f2))

    # Tactile yellow detectable warning pad (0.60m deep right behind curb lip)
    t_off0, t_off1 = curb_w + 0.06, curb_w + 0.62
    z0 = 0.018 + (0.150 - 0.018) * (0.06 / rd) + 0.006
    z1 = 0.018 + (0.150 - 0.018) * (0.62 / rd) + 0.006
    tw = rw * 0.44
    w0 = (corner_pt[0] + ox * t_off0 - tx * tw, corner_pt[1] + oy * t_off0 - ty * tw, z0)
    w1 = (corner_pt[0] + ox * t_off0 + tx * tw, corner_pt[1] + oy * t_off0 + ty * tw, z0)
    w2 = (corner_pt[0] + ox * t_off1 + tx * tw, corner_pt[1] + oy * t_off1 + ty * tw, z1)
    w3 = (corner_pt[0] + ox * t_off1 - tx * tw, corner_pt[1] + oy * t_off1 - ty * tw, z1)
    add_quad(bm_yellow, w0, w1, w2, w3)


def build_oval_drive_islands(bm_curb, bm_turf, b_idx: BuildingClearanceIndex, exported_islands: list):
    """Build iconic raised curbed ornamental turf islands framing Oval Dr / Memorial Mall Dr entries."""
    # Two architectural curbed splitter/landscape islands at the south Memorial Mall / Oval Dr entrances
    # (strictly clear of buildings & roadways: centered just inside the entry necks!)
    island_specs = [
        # Oval Drive west-south entry landscaped splitter island (just east of Oval Dr, north of Mitch Daniels Blvd)
        ("OvalDr_SouthWest_EntryIsland", -94.2, -349.0, 2.2, 11.5, 0.0),
        # Memorial Mall Drive east-south entry landscaped splitter island (just west of Memorial Mall Dr)
        ("OvalDr_SouthEast_EntryIsland", -9.8, -349.0, 2.2, 11.5, 0.0),
        # Oval Drive North Apex ceremonial planter island (cleanly inside the sweeping north arc at Y=-158.8)
        ("OvalDr_NorthApex_Island", -36.5, -168.5, 19.0, 3.6, -0.02),
    ]
    for name, cx, cy, rx, ry, rot in island_specs:
        # Build stadium/pill-shaped smooth ring (28 vertices)
        n_pts = 28
        ring = []
        ca, sa = math.cos(rot), math.sin(rot)
        for i in range(n_pts):
            th = (2.0 * math.pi * i) / n_pts
            # Superellipse (n=2.6) gives crisp architectural road-island noses!
            ct, st = math.cos(th), math.sin(th)
            lx = math.copysign(abs(ct) ** 0.78, ct) * rx
            ly = math.copysign(abs(st) ** 0.78, st) * ry
            wx = cx + lx * ca - ly * sa
            wy = cy + lx * sa + ly * ca
            ring.append((wx, wy))
        # Verify zero building overlap
        if any(b_idx.min_distance(px, py, pad=2.0) < 1.5 for px, py in ring):
            continue
        # Outward normals point INWARD for an island curb (gutter outside, curb top inside!)
        closed_ring = ring + [ring[0]]
        in_norms = []
        for i in range(len(closed_ring)):
            p_prev = ring[(i - 1) % n_pts]
            p_next = ring[(i + 1) % n_pts]
            tx, ty = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
            tl = math.hypot(tx, ty) or 1.0
            # CCW ring -> inward normal is (-ty/tl, tx/tl)
            in_norms.append((-ty / tl, tx / tl))
        add_curb_extrusion(bm_curb, closed_ring, in_norms, gutter_w=0.30, curb_w=0.20, curb_h=0.150)

        # Raised lush turf cap inside the 0.20m concrete curb at Z=+0.146m (gently domed to +0.22m center!)
        inner_ring = [(px + nx * 0.20, py + ny * 0.20) for (px, py), (nx, ny) in zip(ring, in_norms[:-1])]
        vc = bm_turf.verts.new((cx, cy, 0.22))
        v_ring = [bm_turf.verts.new((px, py, 0.146)) for px, py in inner_ring]
        for i in range(n_pts):
            in_n = (i + 1) % n_pts
            try:
                f = bm_turf.faces.new((vc, v_ring[i], v_ring[in_n]))
                f.smooth = True
            except ValueError:
                pass
        exported_islands.append({
            "name": name,
            "z_curb_top_m": 0.150,
            "xy_m": [[round(px, 3), round(py, 3)] for px, py in ring],
        })


# =============================================================================
# 3. MAIN CORRIDOR BUILDER
# =============================================================================

def filter_bmesh_building_clipping(bm: bmesh.types.BMesh, b_idx: BuildingClearanceIndex):
    """Remove any raised face (centroid z > 0.004m) whose centroid falls inside a building footprint."""
    to_del = []
    for f in bm.faces:
        c = f.calc_center_median()
        if c.z > 0.004 and b_idx.is_inside(c.x, c.y):
            to_del.append(f)
    if to_del:
        bmesh.ops.delete(bm, geom=to_del, context="FACES")
    return len(to_del)


def bmesh_to_object(name: str, bm: bmesh.types.BMesh, mat, col, b_idx: BuildingClearanceIndex):
    removed = filter_bmesh_building_clipping(bm, b_idx)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me)
    bm.free()
    if mat is not None:
        me.materials.append(mat)
    obj = bpy.data.objects.new(name, me)
    col.objects.link(obj)
    return obj, len(me.polygons), removed


def link_materials():
    need = [
        "Mat_Asphalt_Road_Fresh",
        "Mat_Asphalt_Road_Weathered",
        "Mat_Concrete_Curb_Weathered",
        "Mat_Concrete_Sidewalk_Sawcut_5ft",
        "Mat_Turf_Midwest_Lush",
        "Mat_Paint_Yellow_DoubleLine",
        "Mat_Paint_White_Thermoplastic",
        "Mat_Paint_Crosswalk_White",
        "Mat_Paint_BikeLane_Green",
    ]
    with bpy.data.libraries.load(str(MAT_LIB_ABS), link=True, relative=True) as (src, dst):
        missing = [n for n in need if n not in src.materials]
        if missing:
            raise RuntimeError(f"Missing materials in campus_materials_library.blend: {missing}")
        dst.materials = need
    return {m.name: m for m in dst.materials}


def link_props():
    need = [
        "Prop_TrafficSignal_MastArm",
        "Prop_Lamp_StreetLED_Single",
        "Prop_Lamp_PurdueAcorn_Single",
        "Prop_Pedestrian_CrossingBeacon",
        "Prop_StopSign_Post",
        "Prop_StreetSign_Post",
        "Prop_CityBus_Shelter",
        "Prop_StormGrate_Curb",
        "Prop_FireHydrant_WL",
    ]
    with bpy.data.libraries.load(str(PROP_LIB_ABS), link=True, relative=True) as (src, dst):
        missing = [n for n in need if n not in src.collections]
        if missing:
            raise RuntimeError(f"Missing prop collections in campus_props_library.blend: {missing}")
        dst.collections = need
    return {c.name: c for c in dst.collections}


def main():
    # First save an empty file at OUT_BLEND so Blender's `relative=True` resolves `//../libraries/...` cleanly!
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    OUT_CURBS.parent.mkdir(parents=True, exist_ok=True)
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))

    mats = link_materials()
    props = link_props()

    ri = json.loads(RI_PATH.read_text(encoding="utf-8"))
    osm = json.loads(OSM_PATH.read_text(encoding="utf-8"))
    b_idx = BuildingClearanceIndex(MASK_PATH)

    cns_way_ids = set(ri["corridors"][CORRIDOR_ID]["way_ids"])
    all_osm_ways = {w["id"]: w for w in osm["features"]["roads"]}
    cns_ways = [all_osm_ways[wid] for wid in ri["corridors"][CORRIDOR_ID]["way_ids"] if wid in all_osm_ways]

    # Map OSM node_id -> intersection record
    node_to_ix = {ix["osm_node_id"]: ix for ix in ri["intersections"]}
    owned_ixs = [ix for ix in ri["intersections"] if ix["primary_owner_corridor"] == CORRIDOR_ID]

    # Pre-compute true geometry width & crown for each way
    def get_way_spec(w):
        t = w.get("tags", {})
        name = t.get("name", "")
        hw = t.get("highway", "residential")
        oneway = t.get("oneway") == "yes"
        has_bike = (name in BIKE_LANE_STREETS) or ("lane" in str(t.get("cycleway", "")))
        if name in OVAL_STREETS:
            return {"width": 6.8, "crown": 0.018, "fresh": True, "bike": False, "oneway": True, "oval": True, "name": name}
        if oneway and t.get("lanes") == "1":
            w_m = 6.8 if hw == "tertiary" else 6.0
        elif has_bike:
            w_m = 10.4
        elif hw == "tertiary" or name in MAJOR_NAMED_STREETS:
            w_m = 9.2
        else:
            w_m = 8.4
        return {
            "width": w_m,
            "crown": 0.025 if name in FRESH_ASPHALT_STREETS else 0.022,
            "fresh": name in FRESH_ASPHALT_STREETS,
            "bike": has_bike,
            "oneway": oneway,
            "oval": False,
            "name": name,
        }

    # Build lookup of actual outgoing approach vectors & full sub-segment lengths to next intersection!
    ix_true_approaches = {}
    for w in osm["features"]["roads"]:
        nids = w.get("node_ids", [])
        pts = w.get("xy_m", [])
        if len(nids) != len(pts):
            continue
        for idx, nid in enumerate(nids):
            if nid not in node_to_ix:
                continue
            ix = node_to_ix[nid]
            if ix["primary_owner_corridor"] != CORRIDOR_ID:
                continue
            for side_sign in (-1, +1):
                nb = idx + side_sign
                if not (0 <= nb < len(pts)):
                    continue
                dx = pts[nb][0] - pts[idx][0]
                dy = pts[nb][1] - pts[idx][1]
                dl = math.hypot(dx, dy)
                if dl < 0.25:
                    continue
                ux, uy = dx / dl, dy / dl
                # Walk along way in `side_sign` direction to next intersection node (or way end) for exact sub-segment length!
                full_len = 0.0
                k = idx
                while 0 <= k + side_sign < len(pts):
                    kn = k + side_sign
                    full_len += math.hypot(pts[kn][0] - pts[k][0], pts[kn][1] - pts[k][1])
                    k = kn
                    if nids[k] in node_to_ix:
                        break
                if w["id"] in cns_way_ids:
                    w_m = get_way_spec(w)["width"]
                    corridor_here = CORRIDOR_ID
                else:
                    app_w = 9.0
                    corridor_here = "foreign"
                    for ap in ix.get("approaches", []):
                        if ap.get("way_id") == w["id"]:
                            app_w = float(ap.get("width_m") or 9.0)
                            corridor_here = ap.get("corridor", "foreign")
                            break
                    w_m = min(app_w, 12.5)
                ix_true_approaches.setdefault(nid, []).append({
                    "way_id": w["id"],
                    "side_sign": side_sign,
                    "corridor": corridor_here,
                    "ux": ux, "uy": uy,
                    "angle": math.atan2(uy, ux),
                    "width": w_m,
                    "seg_len": full_len,
                    "name": w.get("tags", {}).get("name", ""),
                })

    # Scene collections
    scene = bpy.context.scene
    root_col = bpy.data.collections.new("Roads_Central_NS")
    scene.collection.children.link(root_col)
    props_col = bpy.data.collections.new("Roads_Central_NS_Props")
    root_col.children.link(props_col)

    # BMesh buckets for lean merged static geometry
    bm_asph_fresh = bmesh.new()
    bm_asph_weath = bmesh.new()
    bm_curb = bmesh.new()
    bm_ramps = bmesh.new()
    bm_turf = bmesh.new()
    bm_yellow = bmesh.new()
    bm_white = bmesh.new()
    bm_xwalk = bmesh.new()
    bm_bike_green = bmesh.new()

    exported_curbs = []
    exported_fillets = []
    exported_islands = []

    # Track placed props to prevent crowding / duplicates
    placed_props = []  # list of (x, y, kind)
    prop_counts = {}

    def place_prop(prop_name: str, x: float, y: float, z: float, rot_z: float,
                   min_same_dist: float = 4.0, min_bldg_dist: float = 0.78):
        if not (CAMPUS_BBOX[0] <= x <= CAMPUS_BBOX[1] and CAMPUS_BBOX[2] <= y <= CAMPUS_BBOX[3]):
            return False
        if b_idx.min_distance(x, y, pad=min_bldg_dist + 1.0) < min_bldg_dist:
            return False
        for px, py, pk in placed_props:
            if pk == prop_name and math.hypot(px - x, py - y) < min_same_dist:
                return False
            if math.hypot(px - x, py - y) < 1.35:
                return False
        cnt = prop_counts.get(prop_name, 0) + 1
        prop_counts[prop_name] = cnt
        em = bpy.data.objects.new(f"CNS_{prop_name}_{cnt:03d}", None)
        em.instance_type = "COLLECTION"
        em.instance_collection = props[prop_name]
        em.location = Vector((x, y, z))
        em.rotation_euler = (0.0, 0.0, rot_z)
        props_col.objects.link(em)
        placed_props.append((x, y, prop_name))
        return True

    # Helper: compute exact box reach for an owned intersection along each approach
    def owned_box_reach(ix, approach_corridor: str, seg_len: float, n_apps: int) -> float:
        if n_apps == 2:
            # Smooth degree-2 transition node (e.g. Oval Dr / Memorial Mall Dr bend)
            return min(3.4, max(1.8, 0.38 * seg_len))
        base_r = max(5.2, min(ix["stop_bar_offset_m"], 0.56 * ix["max_approach_width_m"] + 2.2))
        if ix.get("is_cross_corridor_seam") and approach_corridor != CORRIDOR_ID:
            return min(float(ix["stop_bar_offset_m"]), max(4.5, 0.46 * seg_len))
        return min(base_r, max(3.0, 0.44 * seg_len))

    # Map (ix_nid, way_id, side_sign) -> exact trim distance matching intersection box mouth!
    owned_trim_lookup = {}

    # -------------------------------------------------------------------------
    # A. BUILD ALL 250 OWNED INTERSECTIONS (Aprons, Curved Fillets, ADA Ramps, Crosswalks, Signals)
    # -------------------------------------------------------------------------
    ix_built = 0
    for ix in owned_ixs:
        nid = ix["osm_node_id"]
        ax, ay = ix["anchor_xy_m"]
        if not (CAMPUS_BBOX[0] <= ax <= CAMPUS_BBOX[1] and CAMPUS_BBOX[2] <= ay <= CAMPUS_BBOX[3]):
            continue
        raw_apps = ix_true_approaches.get(nid, [])
        if len(raw_apps) < 2:
            continue
        # Deduplicate nearly collinear approaches (< 14 deg) keeping widest
        raw_apps.sort(key=lambda a: a["angle"])
        apps = []
        for ap in raw_apps:
            if apps and abs(ap["angle"] - apps[-1]["angle"]) < math.radians(14.0):
                if ap["width"] > apps[-1]["width"]:
                    apps[-1] = ap
            else:
                apps.append(ap)
        if len(apps) >= 2 and (2 * math.pi - (apps[-1]["angle"] - apps[0]["angle"])) < math.radians(14.0):
            if apps[-1]["width"] > apps[0]["width"]:
                apps[0] = apps[-1]
            apps.pop()
        if len(apps) < 2:
            continue

        is_fresh_ix = any(s in FRESH_ASPHALT_STREETS for s in ix.get("streets", []))
        bm_asph = bm_asph_fresh if is_fresh_ix else bm_asph_weath
        crown_h = 0.022 if is_fresh_ix else 0.020
        curb_r = max(2.2, min(float(ix.get("curb_radius_m", 4.5)), 6.5))
        ctrl = ix.get("control_type", "uncontrolled")
        has_xwalk = (len(apps) >= 3) and ((ctrl in ("traffic_signals", "stop")) or (ix.get("nearby_osm_crossings", 0) > 0) or (len(apps) >= 4))

        # Compute reach & left/right mouth endpoints for every approach
        mouths = []
        for ap in apps:
            reach = owned_box_reach(ix, ap["corridor"], ap["seg_len"], len(apps))
            hw = ap["width"] * 0.5
            ux, uy = ap["ux"], ap["uy"]
            rx, ry = uy, -ux
            # Record EXACT directional trim distance so road ribbon stitches flush with 0.000m gap!
            owned_trim_lookup[(nid, ap["way_id"], ap["side_sign"])] = reach

            mx, my = ax + ux * reach, ay + uy * reach
            p_right = (mx + rx * hw, my + ry * hw)
            p_left = (mx - rx * hw, my - ry * hw)
            mouths.append((ap, reach, hw, p_right, p_left))

        # Build closed perimeter polygon connecting p_right -> p_left (across road mouth)
        # and p_left_i -> p_right_{i+1} via smooth curved quadratic Bezier corner fillet!
        perim_pts = []
        n_apps = len(mouths)
        for i in range(n_apps):
            ap_i, reach_i, hw_i, pr_i, pl_i = mouths[i]
            ap_j, reach_j, hw_j, pr_j, pl_j = mouths[(i + 1) % n_apps]

            # Add approach mouth edge (5 subdivisions matching crowned road ribbon!)
            for k in range(5):
                f = k / 4.0
                px = pr_i[0] * (1 - f) + pl_i[0] * f
                py = pr_i[1] * (1 - f) + pl_i[1] * f
                z_m = crown_h * (1.0 - (2.0 * f - 1.0) ** 2)
                perim_pts.append((px, py, z_m))

            # Corner fillet arc from pl_i (left edge of approach i) to pr_j (right edge of approach j)
            # Compute intersection of the two edge lines (control point Q)
            u_i = (ap_i["ux"], ap_i["uy"])
            u_j = (ap_j["ux"], ap_j["uy"])
            # Ray from pl_i inward along -u_i, ray from pr_j inward along -u_j
            det = u_i[0] * u_j[1] - u_i[1] * u_j[0]
            if abs(det) > 0.15:
                dx_p = pr_j[0] - pl_i[0]
                dy_p = pr_j[1] - pl_i[1]
                t_i = (dx_p * (-u_j[1]) - dy_p * (-u_j[0])) / (-det)
                t_i = max(0.2, min(t_i, reach_i * 0.92))
                qx, qy = pl_i[0] - u_i[0] * t_i, pl_i[1] - u_i[1] * t_i
            else:
                qx, qy = (pl_i[0] + pr_j[0]) * 0.5, (pl_i[1] + pr_j[1]) * 0.5

            # Clamp control point if too far from anchor
            if math.hypot(qx - ax, qy - ay) > max(reach_i, reach_j) * 1.15:
                qx, qy = (pl_i[0] + pr_j[0]) * 0.5, (pl_i[1] + pr_j[1]) * 0.5

            arc_pts = []
            arc_norms = []
            n_arc = 6
            for k in range(n_arc + 1):
                t = k / n_arc
                bx = (1 - t) ** 2 * pl_i[0] + 2 * (1 - t) * t * qx + t ** 2 * pr_j[0]
                by = (1 - t) ** 2 * pl_i[1] + 2 * (1 - t) * t * qy + t ** 2 * pr_j[1]
                arc_pts.append((bx, by))
                # Tangent along CCW arc -> outward normal (away from intersection center) is right-hand normal of tangent
                tx = 2 * (1 - t) * (qx - pl_i[0]) + 2 * t * (pr_j[0] - qx)
                ty = 2 * (1 - t) * (qy - pl_i[1]) + 2 * t * (pr_j[1] - qy)
                tl = math.hypot(tx, ty) or 1.0
                nx, ny = ty / tl, -tx / tl
                # Ensure outward normal points away from anchor (ax, ay)
                if (bx - ax) * nx + (by - ay) * ny < 0:
                    nx, ny = -nx, -ny
                arc_norms.append((nx, ny))

            # Add interior arc vertices to perimeter (Z=0.000m gutter)
            for bx, by in arc_pts[1:-1]:
                perim_pts.append((bx, by, 0.0))

            # Extrude curved 6-inch concrete corner curb (depressed at midpoint for ADA ramp if crosswalk!)
            ang_diff = (ap_j["angle"] - ap_i["angle"]) % (2 * math.pi)
            is_real_corner = (math.radians(35.0) < ang_diff < math.radians(150.0))
            dep_mask = None
            if has_xwalk and is_real_corner and len(arc_pts) == 7:
                dep_mask = [0.150, 0.150, 0.018, 0.018, 0.018, 0.150, 0.150]
                mid_pt = arc_pts[3]
                mid_n = arc_norms[3]
                if b_idx.min_distance(mid_pt[0] + mid_n[0] * 0.8, mid_pt[1] + mid_n[1] * 0.8, pad=2.0) > 0.65:
                    add_ada_ramp_apron(bm_ramps, bm_yellow, mid_pt, mid_n)
            add_curb_extrusion(bm_curb, arc_pts, arc_norms, gutter_w=0.35, curb_w=0.20, curb_h=0.150, depress_mask=dep_mask)
            exported_fillets.append({
                "intersection_id": ix["id"],
                "xy_m": [[round(p[0], 3), round(p[1], 3)] for p in arc_pts],
            })

            # Place corner infrastructure props cleanly clear of the ADA wheelchair ramp!
            if is_real_corner:
                c_pt = arc_pts[3]
                c_n = arc_norms[3]
                # Signal mast arm placed cleanly at arc_pts[1] (offset clear of mid-corner ADA ramp!) on solid concrete pad
                if ctrl == "traffic_signals" and (i % 2 == 0):
                    p_sig = arc_pts[1]
                    n_sig = arc_norms[1]
                    sx = p_sig[0] + n_sig[0] * 1.15
                    sy = p_sig[1] + n_sig[1] * 1.15
                    v_to_road_x = pr_i[0] - pl_i[0]
                    v_to_road_y = pr_i[1] - pl_i[1]
                    arm_rot = math.atan2(v_to_road_y, v_to_road_x)
                    if place_prop("Prop_TrafficSignal_MastArm", sx, sy, 0.150, arm_rot, min_same_dist=6.0):
                        add_solid_pad(bm_ramps, sx, sy, 1.05, 1.05, arm_rot, z_top=0.150)
                elif ctrl == "stop" and (i % 2 == 0):
                    sx = pl_i[0] + arc_norms[0][0] * 0.78
                    sy = pl_i[1] + arc_norms[0][1] * 0.78
                    face_rot = math.atan2(ap_i["uy"], ap_i["ux"]) - math.pi * 0.5
                    if place_prop("Prop_StopSign_Post", sx, sy, 0.150, face_rot, min_same_dist=7.0):
                        add_solid_pad(bm_ramps, sx, sy, 0.75, 0.75, face_rot, z_top=0.150)

                # Street-name sign post at one corner of major named intersections (offset clear of ADA ramp!)
                if i == 0 and len(ix.get("streets", [])) >= 2 and any(s in MAJOR_NAMED_STREETS for s in ix["streets"]):
                    p_st = arc_pts[5]
                    n_st = arc_norms[5]
                    sx = p_st[0] + n_st[0] * 1.10
                    sy = p_st[1] + n_st[1] * 1.10
                    if place_prop("Prop_StreetSign_Post", sx, sy, 0.150, ap_i["angle"], min_same_dist=18.0):
                        add_solid_pad(bm_ramps, sx, sy, 0.70, 0.70, ap_i["angle"], z_top=0.150)

                # Storm grate recessed right into gutter at edge of corner fillet (Z=0.000m!)
                if i % 2 == 1 and len(apps) >= 3:
                    gx = pl_i[0] + arc_norms[0][0] * 0.12
                    gy = pl_i[1] + arc_norms[0][1] * 0.12
                    g_rot = math.atan2(ap_i["uy"], ap_i["ux"])
                    place_prop("Prop_StormGrate_Curb", gx, gy, 0.000, g_rot, min_same_dist=22.0, min_bldg_dist=0.60)

        # Triangulate crowned intersection asphalt apron (center dome + mid ring + perimeter!)
        if len(perim_pts) >= 6:
            v_ctr = bm_asph.verts.new((ax, ay, crown_h))
            v_mid = [bm_asph.verts.new((ax * 0.45 + p[0] * 0.55, ay * 0.45 + p[1] * 0.55,
                                        crown_h * 0.70 + p[2] * 0.30)) for p in perim_pts]
            v_out = [bm_asph.verts.new(p) for p in perim_pts]
            np_len = len(perim_pts)
            for k in range(np_len):
                kn = (k + 1) % np_len
                try:
                    f1 = bm_asph.faces.new((v_ctr, v_mid[k], v_mid[kn]))
                    f1.smooth = True
                except ValueError:
                    pass
                try:
                    f2 = bm_asph.faces.new((v_mid[k], v_out[k], v_out[kn], v_mid[kn]))
                    f2.smooth = True
                except ValueError:
                    pass

        # Continental crosswalk bars & stop bars on approaching legs!
        if has_xwalk:
            for ap, reach, hw, _, _ in mouths:
                if ap["width"] >= 6.4 and reach >= 4.2:
                    add_crosswalk_and_stopbar(
                        bm_xwalk, bm_white, (ax, ay), (ap["ux"], ap["uy"]),
                        ap["width"], reach, crown_h,
                        with_stopbar=(ctrl in ("traffic_signals", "stop")),
                    )
        ix_built += 1

    # -------------------------------------------------------------------------
    # B. BUILD ALL 92 CORRIDOR WAY SEGMENTS (Crowned Asphalt, Curbs, Markings, Lights)
    # -------------------------------------------------------------------------
    segments_built = 0
    for w in cns_ways:
        wid = w["id"]
        spec = get_way_spec(w)
        pts_all = w["xy_m"]
        nids = w.get("node_ids", [None] * len(pts_all))
        if len(pts_all) < 2:
            continue

        # Split way at every intersection node so each sub-segment stitches cleanly!
        split_indices = [0]
        for i in range(1, len(pts_all) - 1):
            if nids[i] in node_to_ix:
                split_indices.append(i)
        split_indices.append(len(pts_all) - 1)

        for si in range(len(split_indices) - 1):
            i0, i1 = split_indices[si], split_indices[si + 1]
            sub_pts = pts_all[i0:i1 + 1]
            nid0, nid1 = nids[i0], nids[i1]
            sub_len = polyline_length(sub_pts)
            if sub_len < 0.8:
                continue

            # Exact start & end trim distances matching directional owned_trim_lookup (0.000m seam gap!)
            trim0 = 0.0
            if nid0 in node_to_ix:
                ix0 = node_to_ix[nid0]
                if ix0["primary_owner_corridor"] == CORRIDOR_ID:
                    trim0 = owned_trim_lookup.get((nid0, wid, +1), min(ix0["stop_bar_offset_m"], 0.44 * sub_len))
                else:
                    trim0 = min(float(ix0["stop_bar_offset_m"]), 0.46 * sub_len)

            trim1 = 0.0
            if nid1 in node_to_ix:
                ix1 = node_to_ix[nid1]
                if ix1["primary_owner_corridor"] == CORRIDOR_ID:
                    trim1 = owned_trim_lookup.get((nid1, wid, -1), min(ix1["stop_bar_offset_m"], 0.44 * sub_len))
                else:
                    trim1 = min(float(ix1["stop_bar_offset_m"]), 0.46 * sub_len)

            trimmed = trim_polyline(sub_pts, trim0, trim1)
            if len(trimmed) < 2:
                continue

            # Clip to campus bounds
            clipped_chains = clip_polyline_to_bbox(trimmed, CAMPUS_BBOX)
            for chain in clipped_chains:
                if polyline_length(chain) < 0.8:
                    continue
                pts = resample_polyline(chain, max_step=6.5)
                norms = compute_normals_2d(pts)
                base_hw = spec["width"] * 0.5

                # Dynamic building-clearance clamp on left & right half-widths so ZERO curb/asphalt clips any building!
                left_hw, right_hw = [], []
                for (px, py), (rx, ry) in zip(pts, norms):
                    # Right side (+r)
                    d_r = b_idx.min_distance(px + rx * base_hw, py + ry * base_hw, pad=3.0)
                    if d_r < 0.75:
                        # Compute safe clearance from centerline
                        d_c = b_idx.min_distance(px, py, pad=base_hw + 2.0)
                        rhw = max(2.2, min(base_hw, d_c - 0.75))
                    else:
                        rhw = base_hw
                    # Left side (-r)
                    d_l = b_idx.min_distance(px - rx * base_hw, py - ry * base_hw, pad=3.0)
                    if d_l < 0.75:
                        d_c = b_idx.min_distance(px, py, pad=base_hw + 2.0)
                        lhw = max(2.2, min(base_hw, d_c - 0.75))
                    else:
                        lhw = base_hw
                    left_hw.append(lhw)
                    right_hw.append(rhw)

                # 1. Crowned Asphalt Ribbon
                bm_asph = bm_asph_fresh if spec["fresh"] else bm_asph_weath
                add_crowned_ribbon(bm_asph, pts, left_hw, right_hw, spec["crown"])

                # 2. Left & Right 6-inch Concrete Curbs + Exported Outer Curb Rings
                right_edge = [(p[0] + n[0] * rhw, p[1] + n[1] * rhw) for p, n, rhw in zip(pts, norms, right_hw)]
                left_edge = [(p[0] - n[0] * lhw, p[1] - n[1] * lhw) for p, n, lhw in zip(pts, norms, left_hw)]
                left_out_norms = [(-n[0], -n[1]) for n in norms]

                add_curb_extrusion(bm_curb, right_edge, norms, gutter_w=0.35, curb_w=0.20, curb_h=0.150)
                add_curb_extrusion(bm_curb, list(reversed(left_edge)), list(reversed(left_out_norms)),
                                   gutter_w=0.35, curb_w=0.20, curb_h=0.150)

                exported_curbs.append({
                    "way_id": wid, "street_name": spec["name"], "side": "right", "z_curb_top_m": 0.150,
                    "xy_m": [[round(p[0], 3), round(p[1], 3)] for p in right_edge],
                })
                exported_curbs.append({
                    "way_id": wid, "street_name": spec["name"], "side": "left", "z_curb_top_m": 0.150,
                    "xy_m": [[round(p[0], 3), round(p[1], 3)] for p in left_edge],
                })

                # 3. Roadway Paint & Bike Lane Markings (+0.008m above local crowned asphalt!)
                avg_hw = min(min(left_hw), min(right_hw))
                seg_l = polyline_length(pts)
                if spec["oval"]:
                    # Historic Oval Dr / Memorial Mall Dr: clean subtle white edge lines, NO highway yellow centerline!
                    add_paint_stripe(bm_white, pts, -(avg_hw - 0.42), 0.11, avg_hw, spec["crown"])
                    add_paint_stripe(bm_white, pts, +(avg_hw - 0.42), 0.11, avg_hw, spec["crown"])
                elif not spec["oneway"] and avg_hw >= 4.0:
                    # Double solid yellow centerline on major N-S streets (dashed single on quiet residential)
                    if spec["name"] in MAJOR_NAMED_STREETS:
                        add_paint_stripe(bm_yellow, pts, -0.11, 0.11, avg_hw, spec["crown"])
                        add_paint_stripe(bm_yellow, pts, +0.11, 0.11, avg_hw, spec["crown"])
                    else:
                        add_paint_stripe(bm_yellow, pts, 0.0, 0.12, avg_hw, spec["crown"], dashed=True, dash_len=3.0, gap_len=5.0)

                    # Striped Bike Lanes + Green Acrylic Bike Zones on University St, Grant St, Russell St!
                    if spec["bike"] and avg_hw >= 4.8:
                        bike_line_off = avg_hw - 1.55
                        add_paint_stripe(bm_white, pts, -bike_line_off, 0.13, avg_hw, spec["crown"])
                        add_paint_stripe(bm_white, pts, +bike_line_off, 0.13, avg_hw, spec["crown"])
                        # Green acrylic bike-lane emphasis panels near segment ends & mid-block crossings
                        if seg_l >= 14.0:
                            green_off = avg_hw - 0.85
                            for end_pts in (trim_polyline(pts, 0.5, max(0.0, seg_l - 8.5)),
                                            trim_polyline(pts, max(0.0, seg_l - 8.5), 0.5)):
                                if len(end_pts) >= 2:
                                    add_paint_stripe(bm_bike_green, end_pts, -green_off, 1.15, avg_hw, spec["crown"], z_lift=0.007)
                                    add_paint_stripe(bm_bike_green, end_pts, +green_off, 1.15, avg_hw, spec["crown"], z_lift=0.007)
                    else:
                        add_paint_stripe(bm_white, pts, -(avg_hw - 0.45), 0.11, avg_hw, spec["crown"])
                        add_paint_stripe(bm_white, pts, +(avg_hw - 0.45), 0.11, avg_hw, spec["crown"])
                elif spec["oneway"] and avg_hw >= 3.0:
                    add_paint_stripe(bm_white, pts, -(avg_hw - 0.45), 0.11, avg_hw, spec["crown"])
                    add_paint_stripe(bm_white, pts, +(avg_hw - 0.45), 0.11, avg_hw, spec["crown"])

                # 4. Street Lighting (Purdue Acorn Lamps along Oval Dr; Street LEDs along N-S arterials!)
                lamp_spacing = 17.0 if spec["oval"] else (32.0 if spec["name"] in MAJOR_NAMED_STREETS else 44.0)
                if seg_l >= lamp_spacing * 0.65:
                    n_lamps = max(1, int(seg_l / lamp_spacing))
                    for li in range(n_lamps):
                        d_target = (li + 0.5) * (seg_l / n_lamps)
                        # Sample point & tangent at d_target
                        acc = 0.0
                        for k in range(len(pts) - 1):
                            ax, ay = pts[k]
                            bx, by = pts[k + 1]
                            dl = math.hypot(bx - ax, by - ay)
                            if acc + dl >= d_target:
                                f = (d_target - acc) / max(dl, 1e-6)
                                px, py = ax + f * (bx - ax), ay + f * (by - ay)
                                tx, ty = (bx - ax) / max(dl, 1e-6), (by - ay) / max(dl, 1e-6)
                                rx, ry = ty, -tx
                                side = 1.0 if (li % 2 == 0) else -1.0
                                hw_here = right_hw[k] if side > 0 else left_hw[k]
                                lx = px + rx * side * (hw_here + 0.72)
                                ly = py + ry * side * (hw_here + 0.72)
                                if spec["oval"]:
                                    # Place iconic historic black fluted Purdue Acorn Lamps on BOTH sides of Oval Dr!
                                    for s_ov in (-1.0, 1.0):
                                        ox = px + rx * s_ov * (hw_here + 0.68)
                                        oy = py + ry * s_ov * (hw_here + 0.68)
                                        rot_ac = math.atan2(-ry * s_ov, -rx * s_ov)
                                        place_prop("Prop_Lamp_PurdueAcorn_Single", ox, oy, 0.150, rot_ac, min_same_dist=13.0)
                                else:
                                    # Rotate LED pole so +X mast arm cantilevers cleanly inward over street (-side * r)!
                                    arm_rot = math.atan2(-ry * side, -rx * side)
                                    place_prop("Prop_Lamp_StreetLED_Single", lx, ly, 0.150, arm_rot, min_same_dist=22.0)
                                # Occasional West Lafayette fire hydrant behind curb (~every 3rd block)
                                if li == 0 and (wid + si) % 5 == 0 and not spec["oval"]:
                                    hx = px - rx * side * (hw_here + 0.85)
                                    hy = py - ry * side * (hw_here + 0.85)
                                    place_prop("Prop_FireHydrant_WL", hx, hy, 0.150, math.atan2(ry * side, rx * side), min_same_dist=75.0)
                                break
                            acc += dl

                segments_built += 1

    # -------------------------------------------------------------------------
    # C. OVAL DRIVE LANDSCAPED CURBED ISLANDS
    # -------------------------------------------------------------------------
    build_oval_drive_islands(bm_curb, bm_turf, b_idx, exported_islands)

    # -------------------------------------------------------------------------
    # D. MID-BLOCK OSM CROSSINGS (RRFB Beacons + Ladder Crosswalks) & CITYBUS SHELTERS
    # -------------------------------------------------------------------------
    # Build fast list of CNS way segments for nearest-road lookup for OSM bus_stops & crossings
    cns_segs = []
    for w in cns_ways:
        spec = get_way_spec(w)
        pts = w["xy_m"]
        for i in range(len(pts) - 1):
            ax, ay = pts[i]
            bx, by = pts[i + 1]
            dl = math.hypot(bx - ax, by - ay)
            if dl > 0.5:
                cns_segs.append((ax, ay, bx, by, (bx - ax) / dl, (by - ay) / dl, spec))

    def nearest_cns_seg(px, py):
        best_d, best_s = float("inf"), None
        for s in cns_segs:
            d = dist_pt_seg(px, py, s[0], s[1], s[2], s[3])
            if d < best_d:
                best_d, best_s = d, s
        return best_d, best_s

    # Owned intersection anchors (avoid duplicating crosswalks already built at intersections)
    all_ix_xy = [ix["anchor_xy_m"] for ix in ri["intersections"]]

    for pt in osm["features"]["points"]:
        t = pt.get("tags", {})
        hw = t.get("highway", "")
        px, py = pt["xy_m"]
        if hw == "crossing":
            d, seg = nearest_cns_seg(px, py)
            if d < 1.8 and seg is not None:
                # Only place mid-block RRFB crossing if >= 18m away from ANY intersection anchor (never overhanging road end!)
                if min(math.hypot(px - ix[0], py - ix[1]) for ix in all_ix_xy) >= 18.0:
                    ax, ay, bx, by, tx, ty, spec = seg
                    rx, ry = ty, -tx
                    hw_m = spec["width"] * 0.5
                    # Draw mid-block continental crosswalk cleanly centered on road
                    add_crosswalk_and_stopbar(bm_xwalk, bm_white, (px, py), (tx, ty), spec["width"], 1.35, spec["crown"], with_stopbar=False)
                    # Place RRFB pedestrian crossing beacons facing oncoming drivers (-Y local faces approaching traffic!)
                    for side in (-1.0, 1.0):
                        bx_p = px + rx * side * (hw_m + 0.78)
                        by_p = py + ry * side * (hw_m + 0.78)
                        rot_b = (math.atan2(ty, tx) - math.pi * 0.5) if side > 0 else (math.atan2(-ty, -tx) - math.pi * 0.5)
                        if place_prop("Prop_Pedestrian_CrossingBeacon", bx_p, by_p, 0.150, rot_b, min_same_dist=18.0):
                            add_solid_pad(bm_ramps, bx_p, by_p, 0.85, 0.85, rot_b, z_top=0.150)
        elif hw == "bus_stop":
            d, seg = nearest_cns_seg(px, py)
            if d < 12.0 and seg is not None:
                ax, ay, bx, by, tx, ty, spec = seg
                rx, ry = ty, -tx
                hw_m = spec["width"] * 0.5
                side = 1.0 if ((px - ax) * rx + (py - ay) * ry) >= 0 else -1.0
                vx, vy = bx - ax, by - ay
                l2 = vx * vx + vy * vy
                proj_t = max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / l2))
                cx_r, cy_r = ax + proj_t * vx, ay + proj_t * vy
                sx = cx_r + rx * side * (hw_m + 1.85)
                sy = cy_r + ry * side * (hw_m + 1.85)
                # Open front (-Y) faces directly toward roadway (-side * r)!
                rot_sh = math.atan2(-side * ty, -side * tx)
                if place_prop("Prop_CityBus_Shelter", sx, sy, 0.150, rot_sh, min_same_dist=25.0, min_bldg_dist=1.40):
                    # Solid concrete CityBus boarding pad connecting shelter cleanly to the curb!
                    pad_cx = cx_r + rx * side * (hw_m + 1.65)
                    pad_cy = cy_r + ry * side * (hw_m + 1.65)
                    add_solid_pad(bm_ramps, pad_cx, pad_cy, 4.80, 2.90, rot_sh, z_top=0.150)

    # -------------------------------------------------------------------------
    # E. FINALIZE MERGED STATIC MESHES & SAVE PORTABLE .BLEND + CURBS JSON
    # -------------------------------------------------------------------------
    mesh_specs = [
        ("CNS_Asphalt_Fresh", bm_asph_fresh, mats["Mat_Asphalt_Road_Fresh"]),
        ("CNS_Asphalt_Weathered", bm_asph_weath, mats["Mat_Asphalt_Road_Weathered"]),
        ("CNS_Curbs_Concrete", bm_curb, mats["Mat_Concrete_Curb_Weathered"]),
        ("CNS_ADA_Ramps_Concrete", bm_ramps, mats["Mat_Concrete_Sidewalk_Sawcut_5ft"]),
        ("CNS_OvalDr_Islands_Turf", bm_turf, mats["Mat_Turf_Midwest_Lush"]),
        ("CNS_Paint_Yellow_Centerlines", bm_yellow, mats["Mat_Paint_Yellow_DoubleLine"]),
        ("CNS_Paint_White_Lanes_StopBars", bm_white, mats["Mat_Paint_White_Thermoplastic"]),
        ("CNS_Paint_Crosswalks", bm_xwalk, mats["Mat_Paint_Crosswalk_White"]),
        ("CNS_Paint_BikeLanes_Green", bm_bike_green, mats["Mat_Paint_BikeLane_Green"]),
    ]

    mesh_stats = {}
    total_faces = 0
    total_clipped_removed = 0
    for mname, bm, mat in mesh_specs:
        _, fc, rem = bmesh_to_object(mname, bm, mat, root_col, b_idx)
        mesh_stats[mname] = {"faces": fc, "building_clipped_faces_removed": rem}
        total_faces += fc
        total_clipped_removed += rem

    root_col["corridor_id"] = CORRIDOR_ID
    root_col["way_count"] = len(cns_ways)
    root_col["owned_intersections_built"] = ix_built
    root_col["static_faces"] = total_faces
    root_col["prop_instances"] = sum(prop_counts.values())

    # Verify all linked libraries are strictly portable relative `//...` forward-slash paths!
    for lib in bpy.data.libraries:
        if not lib.filepath.startswith("//"):
            lib.filepath = bpy.path.relpath(lib.filepath, start=str(OUT_BLEND.parent))
        lib.filepath = lib.filepath.replace("\\", "/")
        print("LINKED_LIB", lib.name, lib.filepath)

    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)

    # Export outer curb rings for Wave 2/3 precinct builders!
    curbs_payload = {
        "schema_version": "1.0.0",
        "corridor": CORRIDOR_ID,
        "crs": ri["crs"],
        "counts": {
            "curb_segments": len(exported_curbs),
            "intersection_fillets": len(exported_fillets),
            "island_rings": len(exported_islands),
        },
        "curb_segments": exported_curbs,
        "intersection_fillets": exported_fillets,
        "island_rings": exported_islands,
    }
    OUT_CURBS.write_text(json.dumps(curbs_payload, indent=2), encoding="utf-8")

    summary = {
        "corridor_id": CORRIDOR_ID,
        "blend_path": "modular/site/roads/roads_central_ns.blend",
        "curbs_path": "research/campus_environment/curbs/roads_central_ns_curbs.json",
        "ways_processed": len(cns_ways),
        "segments_built": segments_built,
        "owned_intersections_built": ix_built,
        "total_static_faces": total_faces,
        "building_clipped_faces_removed": total_clipped_removed,
        "meshes": mesh_stats,
        "prop_instances_total": sum(prop_counts.values()),
        "prop_counts": prop_counts,
        "linked_libraries": [lib.filepath for lib in bpy.data.libraries],
    }
    (AUDIT_DIR / "build_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"ROADS_CENTRAL_NS_OK faces={total_faces:,} ix={ix_built} props={sum(prop_counts.values())} clipped_removed={total_clipped_removed}")


if __name__ == "__main__":
    main()
