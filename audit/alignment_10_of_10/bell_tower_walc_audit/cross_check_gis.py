"""Cross-check all buildings in master_zone_inventory.json against authoritative
Purdue GIS footprints (official_purdue_buildings_wgs84_snapshot.json +
official_location_matches.json).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = Path(__file__).resolve().parent
INV_PATH = OUT_DIR / "master_zone_inventory.json"
GIS_PATH = ROOT / "research" / "second_pass" / "shared" / "official_purdue_buildings_wgs84_snapshot.json"
MATCH_PATH = ROOT / "research" / "second_pass" / "shared" / "official_location_matches.json"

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
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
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


def poly_dist(p1, p2) -> float:
    if len(p1) < 3 or len(p2) < 3:
        return float("inf")
    # Convex hull overlap check (exact for convex polygons)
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


def rings_min_dist(rings1, rings2) -> float:
    best = float("inf")
    for r1 in rings1:
        for r2 in rings2:
            for i in range(len(r1) - 1):
                a, b = r1[i], r1[i + 1]
                for j in range(len(r2) - 1):
                    c, d = r2[j], r2[j + 1]
                    ds = seg_seg_dist_sq(a, b, c, d)
                    if ds < best:
                        best = ds
    return math.sqrt(best)


def main() -> None:
    inv = json.loads(INV_PATH.read_text(encoding="utf-8"))
    gis = json.loads(GIS_PATH.read_text(encoding="utf-8"))
    matches = json.loads(MATCH_PATH.read_text(encoding="utf-8"))

    feat_by_fid = {}
    for f in gis["features"]:
        fid = f["attributes"].get("FID")
        rings_xy = [[ll_to_xy(lat, lon) for lon, lat in ring] for ring in ((f.get("geometry") or {}).get("rings") or [])]
        feat_by_fid[fid] = {
            "fid": fid,
            "abbr": f["attributes"].get("BLDG_ABBR"),
            "name": f["attributes"].get("BUILDING_N"),
            "address": f["attributes"].get("ADDRESS"),
            "rings_xy": rings_xy,
        }

    match_by_bid = {m["building_id"]: m for m in matches}
    # Explicit fallback FIDs for any ID whose name differs slightly
    EXTRA_FIDS = {
        "elliott_hall_of_music": [617],
        "math_sciences": [227],
        "dudley_hall": [432],
        "lambertus_hall": [433],
        "massing_house_1033674919_47f34c7": [888],
        "massing_chaney_hale_hall_of_science_chas_6bb9ef7": [945],
        "massing_schleman_hall_schm_ad4b05b": [224],
        "massing_hall_of_data_science_and_ai_dsai_c8a41cc": [196],
        "massing_forney_hall_of_chemical_engineering_frny_d94ba3a": [52],
        "massing_grissom_hall_01fd0e0": [236],
        "massing_union_club_hotel_0d22460": [],
    }

    bell_gis_rings = feat_by_fid[290]["rings_xy"]
    walc_gis_rings = feat_by_fid[906]["rings_xy"]

    buildings = [
        b for b in inv["zone_buildings"]
        if not b["id"].startswith("SiteModule_") and not b["id"].startswith("Terrain")
    ]

    results = []
    for b in buildings:
        bid = b["id"]
        fids = []
        if bid in match_by_bid and match_by_bid[bid].get("feature_ids"):
            fids = list(match_by_bid[bid]["feature_ids"])
        elif bid in EXTRA_FIDS:
            fids = list(EXTRA_FIDS[bid])

        # Filter to primary building polygon if multiple FIDs (e.g. ME has tiny shed FID 108, RAIL has FID 110)
        # Keep primary FIDs plus combined rings
        all_rings = []
        primary_rings = []
        gis_names = []
        gis_abbrs = []
        for fid in fids:
            ft = feat_by_fid.get(fid)
            if ft:
                all_rings.extend(ft["rings_xy"])
                gis_names.append(ft["name"])
                gis_abbrs.append(ft["abbr"])
        if fids:
            # Largest ring area feature as primary
            best_fid = max(fids, key=lambda fid: sum(poly_area(r) for r in feat_by_fid[fid]["rings_xy"]) if fid in feat_by_fid else 0.0)
            primary_rings = feat_by_fid[best_fid]["rings_xy"]

        ws = b.get("wall_slice_z_0_5_to_4_0") or {}
        m_bbox = ws.get("bbox_xy_m") or b["world_bbox_m"][:2]
        m_ctr = ws.get("centroid_xy_m") or b["world_xy_centroid_m"]
        m_dims = ws.get("dims_xy_m") or b["world_xy_dims_m"]
        m_hull = [tuple(p) for p in (ws.get("hull_xy_m") or b["world_hull_xy_m"])]

        row = {
            "id": bid,
            "source_kind": b["source_kind"],
            "manifest_kind": b["manifest_kind"],
            "manifest_visibility": b["manifest_visibility"],
            "marker_loc": b["marker_loc"],
            "marker_rot_deg": b["marker_rot_deg"],
            "z_min_m": b["z_min_m"],
            "z_max_m": b["z_max_m"],
            "master_wall_bbox_xy": m_bbox,
            "master_wall_ctr_xy": m_ctr,
            "master_wall_dims_xy": m_dims,
            "master_full_bbox_xy": b["world_bbox_m"][:2],
            "master_full_ctr_xy": b["world_xy_centroid_m"],
            "master_full_dims_xy": b["world_xy_dims_m"],
            "master_c_bell_m": b.get("clearance_to_bell_tower_wall_m", 0.0),
            "master_c_walc_m": b.get("clearance_to_walc_wall_m", 0.0),
            "master_ov_bell_m2": b.get("overlap_with_bell_tower_wall_m2", 0.0),
            "master_ov_walc_m2": b.get("overlap_with_walc_wall_m2", 0.0),
            "gis_fids": fids,
            "gis_abbr": gis_abbrs[0] if gis_abbrs else None,
            "gis_name": gis_names[0] if gis_names else None,
        }

        if primary_rings:
            gpts = [p for r in primary_rings for p in r]
            gxmin, gxmax = min(p[0] for p in gpts), max(p[0] for p in gpts)
            gymin, gymax = min(p[1] for p in gpts), max(p[1] for p in gpts)
            gcx, gcy = 0.5 * (gxmin + gxmax), 0.5 * (gymin + gymax)
            ghull = convex_hull_2d(gpts)
            g_area = sum(poly_area(r) for r in primary_rings)
            inter_hull_area = poly_area(clip_convex(m_hull, ghull))
            hull_iou = inter_hull_area / max(1e-6, poly_area(m_hull) + poly_area(ghull) - inter_hull_area)

            dx = gcx - m_ctr[0]
            dy = gcy - m_ctr[1]
            err = math.hypot(dx, dy)

            # Edge deltas (GIS - Master): positive means Master needs to move +X/+Y or is undersized
            d_west = gxmin - m_bbox[0][0]
            d_east = gxmax - m_bbox[0][1]
            d_south = gymin - m_bbox[1][0]
            d_north = gymax - m_bbox[1][1]

            gis_c_bell = 0.0 if 290 in fids else rings_min_dist(primary_rings, bell_gis_rings)
            gis_c_walc = 0.0 if 906 in fids else rings_min_dist(primary_rings, walc_gis_rings)

            row.update({
                "gis_bbox_xy": [[round(gxmin, 3), round(gxmax, 3)], [round(gymin, 3), round(gymax, 3)]],
                "gis_ctr_xy": [round(gcx, 3), round(gcy, 3)],
                "gis_dims_xy": [round(gxmax - gxmin, 3), round(gymax - gymin, 3)],
                "gis_area_m2": round(g_area, 2),
                "dx_gis_minus_master_m": round(dx, 3),
                "dy_gis_minus_master_m": round(dy, 3),
                "center_err_m": round(err, 3),
                "edge_err_w_e_s_n_m": [round(d_west, 3), round(d_east, 3), round(d_south, 3), round(d_north, 3)],
                "hull_iou": round(hull_iou, 4),
                "gis_c_bell_m": round(gis_c_bell, 2),
                "gis_c_walc_m": round(gis_c_walc, 2),
                "bell_clearance_delta_m": round(row["master_c_bell_m"] - gis_c_bell, 2),
                "walc_clearance_delta_m": round(row["master_c_walc_m"] - gis_c_walc, 2),
                "gis_primary_rings_xy": [[[round(p[0], 3), round(p[1], 3)] for p in r] for r in primary_rings],
            })
        results.append(row)

    # Pairwise building-building overlaps among all zone buildings
    pair_overlaps = []
    for i in range(len(buildings)):
        bi = buildings[i]
        wsi = bi.get("wall_slice_z_0_5_to_4_0") or {}
        hi = [tuple(p) for p in (wsi.get("hull_xy_m") or bi["world_hull_xy_m"])]
        for j in range(i + 1, len(buildings)):
            bj = buildings[j]
            wsj = bj.get("wall_slice_z_0_5_to_4_0") or {}
            hj = [tuple(p) for p in (wsj.get("hull_xy_m") or bj["world_hull_xy_m"])]
            ov = poly_area(clip_convex(hi, hj))
            if ov > 0.1:
                pair_overlaps.append({
                    "a": bi["id"],
                    "b": bj["id"],
                    "wall_hull_overlap_m2": round(ov, 2),
                })

    out = {
        "buildings": results,
        "pairwise_wall_overlaps": pair_overlaps,
    }
    (OUT_DIR / "gis_cross_check.json").write_text(json.dumps(out, indent=2), encoding="utf-8")

    print("=== GIS CROSS-CHECK: BELL TOWER, WALC & ALL BUILDINGS WITHIN 220m ===")
    print(f"{'ID':42s} {'ABBR':5s} {'cBell(M/G)':13s} {'cWALC(M/G)':13s} {'DX':7s} {'DY':7s} {'ERR':6s} {'IoU':6s} {'Zmin':6s} {'Edge(W,E,S,N)'}")
    for r in results:
        abbr = str(r.get("gis_abbr") or "-")
        cb = f"{r['master_c_bell_m']:5.1f}/{r.get('gis_c_bell_m', -1):5.1f}"
        cw = f"{r['master_c_walc_m']:5.1f}/{r.get('gis_c_walc_m', -1):5.1f}"
        dx = f"{r.get('dx_gis_minus_master_m', 0):+6.2f}" if "dx_gis_minus_master_m" in r else "    - "
        dy = f"{r.get('dy_gis_minus_master_m', 0):+6.2f}" if "dy_gis_minus_master_m" in r else "    - "
        err = f"{r.get('center_err_m', 0):5.2f}" if "center_err_m" in r else "   - "
        iou = f"{r.get('hull_iou', 0):5.3f}" if "hull_iou" in r else "   - "
        ed = r.get("edge_err_w_e_s_n_m")
        eds = f"({ed[0]:+.2f},{ed[1]:+.2f},{ed[2]:+.2f},{ed[3]:+.2f})" if ed else "-"
        print(f"{r['id'][:42]:42s} {abbr:5s} {cb:13s} {cw:13s} {dx:7s} {dy:7s} {err:6s} {iou:6s} {r['z_min_m']:+5.2f} {eds}")

    print("\n=== PAIRWISE WALL OVERLAPS IN ZONE ===")
    for p in pair_overlaps:
        print(f"  {p['a']} <-> {p['b']}: {p['wall_hull_overlap_m2']} m^2")


if __name__ == "__main__":
    main()
