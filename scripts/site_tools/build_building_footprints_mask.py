#!/usr/bin/env python3
"""Compile unified 2D building footprint clearance mask:
   research/campus_environment/building_footprints_mask.json

Unifies three authoritative project sources in campus local XY meters:
  1. modular/manifest.json (all active detailed + non-superseded, non-excluded massing buildings)
  2. audit/official_footprints_reference.blend (508 official Purdue GIS building polygons)
  3. purdue_campus_buildings.json (OpenStreetMap building footprint polygons)
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
OUT_PATH = ROOT / "research" / "campus_environment" / "building_footprints_mask.json"

ORIGIN_LAT = 40.4274
ORIGIN_LON = -86.9137
M_PER_LAT = 111040.0
M_PER_LON = 111412.84 * math.cos(math.radians(ORIGIN_LAT))
CAMPUS_BOUNDS = (-1500.0, 1900.0, -1250.0, 1200.0)

PRECINCTS = [
    ("precinct_centennial_walc", [-160.0, 280.0, -130.0, 90.0]),
    ("precinct_engineering_mall", [-160.0, 280.0, 90.0, 380.0]),
    ("precinct_memorial_mall_union", [-160.0, 280.0, -370.0, -130.0]),
    ("precinct_third_street_promenade", [-700.0, -160.0, -130.0, 90.0]),
    ("precinct_west_academic_beering", [-700.0, -160.0, -370.0, -130.0]),
    ("precinct_north_central_quads", [-700.0, -160.0, 90.0, 380.0]),
    ("precinct_north_athletics", [-700.0, 280.0, 380.0, 1200.0]),
    ("precinct_south_campus_ag", [-700.0, 280.0, -1250.0, -370.0]),
    ("precinct_west_res_corec", [-1500.0, -700.0, -370.0, 380.0]),
    ("precinct_discovery_park", [-1500.0, -700.0, -1250.0, -370.0]),
    ("precinct_slayter_north_res", [-1500.0, -700.0, 380.0, 1200.0]),
    ("precinct_chauncey_riverfront", [280.0, 1900.0, -1250.0, 1200.0]),
]


def ll_to_xy(lat: float, lon: float) -> list[float]:
    return [round((lon - ORIGIN_LON) * M_PER_LON, 4), round((lat - ORIGIN_LAT) * M_PER_LAT, 4)]


def bbox_overlaps(a: list[float], b: list[float] | tuple[float, float, float, float]) -> bool:
    return not (a[1] < b[0] or a[0] > b[1] or a[3] < b[2] or a[2] > b[3])


def bbox_iou(a: list[float], b: list[float]) -> float:
    ix0 = max(a[0], b[0])
    ix1 = min(a[1], b[1])
    iy0 = max(a[2], b[2])
    iy1 = min(a[3], b[3])
    if ix1 <= ix0 or iy1 <= iy0:
        return 0.0
    inter = (ix1 - ix0) * (iy1 - iy0)
    area_a = max(1e-6, (a[1] - a[0]) * (a[3] - a[2]))
    area_b = max(1e-6, (b[1] - b[0]) * (b[3] - b[2]))
    return inter / max(1e-6, area_a + area_b - inter)


def bbox_center(bb: list[float]) -> tuple[float, float]:
    return ((bb[0] + bb[1]) * 0.5, (bb[2] + bb[3]) * 0.5)


def bbox_precincts(bb: list[float]) -> list[str]:
    return [pid for pid, pb in PRECINCTS if bbox_overlaps(bb, pb)]


def ring_area(ring: list[list[float]]) -> float:
    if len(ring) < 3:
        return 0.0
    s = 0.0
    n = len(ring)
    for i in range(n):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % n]
        s += x0 * y1 - x1 * y0
    return abs(s) * 0.5


def ensure_ccw_open(ring: list[list[float]]) -> list[list[float]]:
    pts = [list(p) for p in ring]
    if len(pts) > 1 and math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 0.01:
        pts = pts[:-1]
    if len(pts) < 3:
        return pts
    signed = 0.0
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        signed += x0 * y1 - x1 * y0
    if signed < 0:
        pts.reverse()
    return [[round(p[0], 4), round(p[1], 4)] for p in pts]


def aabb_to_ring(bb: list[float]) -> list[list[float]]:
    x0, x1, y0, y1 = [round(v, 4) for v in bb]
    return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]


def load_superseded_ids() -> set[str]:
    txt = (ROOT / "scripts" / "rebuild_master_clean_53.py").read_text(encoding="utf-8")
    m = re.search(r"SUPERSEDED\s*=\s*\{(.*?)\}", txt, re.S)
    return set(re.findall(r'"([^"]+)"', m.group(1))) if m else set()


def clean_model_bbox(a: dict[str, Any]) -> tuple[list[float] | None, list[float]]:
    """Select the cleanest tightest XY bounding box from manifest bounds fields.

    Some detailed/massing assets have a stray helper/origin vertex near (0, 0) in one
    of bounds_world_m / source_bounds_world_m / exterior_bounds_world_m, inflating that
    AABB across hundreds of meters. Choosing the smallest plausible candidate eliminates
    origin-stretched artifacts while preserving exact building placement.
    """
    cands = []
    z_bounds = [0.0, 10.0]
    for key in ("exterior_bounds_world_m", "source_bounds_world_m", "bounds_world_m"):
        bw = a.get(key)
        if not bw or len(bw) < 2:
            continue
        bb = [round(float(bw[0][0]), 4), round(float(bw[0][1]), 4), round(float(bw[1][0]), 4), round(float(bw[1][1]), 4)]
        w = bb[1] - bb[0]
        h = bb[3] - bb[2]
        if w <= 0.1 or h <= 0.1:
            continue
        area = w * h
        cands.append((area, key, bb, bw))
        if len(bw) >= 3 and key == "bounds_world_m":
            z_bounds = [round(float(bw[2][0]), 4), round(float(bw[2][1]), 4)]
    if not cands:
        return None, z_bounds
    cands.sort(key=lambda t: t[0])
    # Pick tightest box unless it's tiny (< 5 m^2) while a reasonable building box exists
    chosen = cands[0]
    if chosen[0] < 5.0 and len(cands) > 1 and cands[1][0] < 50000.0:
        chosen = cands[1]
    if len(chosen[3]) >= 3:
        z_bounds = [round(float(chosen[3][2][0]), 4), round(float(chosen[3][2][1]), 4)]
    return chosen[2], z_bounds


def norm_tokens(s: str) -> set[str]:
    stop = {"massing", "hall", "building", "purdue", "university", "of", "the", "and", "for", "house", "fid", "west", "east", "north", "south"}
    toks = {t for t in re.findall(r"[a-z0-9]+", s.lower()) if len(t) >= 3 and t not in stop and not re.fullmatch(r"[0-9a-f]{7}", t)}
    return toks


def main() -> None:
    manifest = json.loads((ROOT / "modular" / "manifest.json").read_text(encoding="utf-8"))
    excluded_ids = {r["id"] for r in manifest.get("excluded_assets", [])}
    superseded_ids = load_superseded_ids()

    # Load official GIS footprints exported from audit/official_footprints_reference.blend
    off_raw = json.loads(Path("/tmp/official_footprints.json").read_text(encoding="utf-8"))
    official_polys = []
    for idx, rec in enumerate(off_raw):
        rings = [ensure_ccw_open(r) for r in rec["rings_xy_m"] if len(r) >= 3]
        if not rings:
            continue
        ring = max(rings, key=ring_area)
        if ring_area(ring) < 2.0:
            continue
        official_polys.append({
            "idx": idx,
            "name": rec["name"],
            "tokens": norm_tokens(rec["name"]),
            "official_code": (rec.get("official_code") or "").strip(),
            "source_fid": rec.get("source_fid"),
            "ring": ring,
            "area_m2": round(ring_area(ring), 2),
            "bbox": rec["bbox_xy_m"],
        })

    # Load OSM building footprints from purdue_campus_buildings.json
    osm_raw = json.loads((ROOT / "purdue_campus_buildings.json").read_text(encoding="utf-8"))
    osm_nodes = {e["id"]: (float(e["lat"]), float(e["lon"])) for e in osm_raw["elements"] if e["type"] == "node"}
    osm_polys = []
    for e in osm_raw["elements"]:
        if e["type"] != "way":
            continue
        tags = e.get("tags") or {}
        if "building" not in tags:
            continue
        pts = [ll_to_xy(*osm_nodes[r]) for r in e.get("nodes", []) if r in osm_nodes]
        ring = ensure_ccw_open(pts)
        if len(ring) < 3 or ring_area(ring) < 2.0:
            continue
        xs = [p[0] for p in ring]
        ys = [p[1] for p in ring]
        bb = [round(min(xs), 4), round(max(xs), 4), round(min(ys), 4), round(max(ys), 4)]
        osm_polys.append({
            "osm_id": e["id"],
            "name": tags.get("name") or "",
            "tokens": norm_tokens(tags.get("name") or ""),
            "building_tag": tags.get("building"),
            "ring": ring,
            "area_m2": round(ring_area(ring), 2),
            "bbox": bb,
        })

    active_buildings: list[dict[str, Any]] = []
    matched_official_idx: set[int] = set()
    matched_osm_ids: set[int] = set()
    source_counts: Counter[str] = Counter()
    precinct_counts: Counter[str] = Counter()
    relocated_conflicts: list[dict[str, Any]] = []

    def inter_ratio_poly(model_bb: list[float], poly_bb: list[float]) -> float:
        ix0, ix1 = max(model_bb[0], poly_bb[0]), min(model_bb[1], poly_bb[1])
        iy0, iy1 = max(model_bb[2], poly_bb[2]), min(model_bb[3], poly_bb[3])
        if ix1 <= ix0 or iy1 <= iy0:
            return 0.0
        inter = (ix1 - ix0) * (iy1 - iy0)
        p_area = max(1e-6, (poly_bb[1] - poly_bb[0]) * (poly_bb[3] - poly_bb[2]))
        return inter / p_area

    for a in manifest["assets"]:
        aid = a["id"]
        kind = a.get("kind")
        if aid in excluded_ids or kind == "site":
            continue
        if kind == "massing" and (aid in superseded_ids or (a.get("master_visibility") or "").startswith("superseded")):
            continue

        model_bb, z_bounds = clean_model_bbox(a)
        if model_bb is None:
            continue

        aid_tokens = norm_tokens(aid)

        # Known master origin-placement conflict: Football Performance Complex sits at local (-5.6, 0)
        # instead of north of Ross-Ade; resolve directly via official GIS name match so it never masks WALC!
        forced_gis = None
        if aid == "massing_purdue_football_performance_complex_f106c29":
            for op in official_polys:
                if "football" in op["name"].lower() and "performance" in op["name"].lower():
                    forced_gis = op
                    break
            if forced_gis:
                relocated_conflicts.append({
                    "id": aid,
                    "manifest_bb": model_bb,
                    "resolved_gis_name": forced_gis["name"],
                    "resolved_gis_bb": forced_gis["bbox"],
                    "reason": "Known master location conflict (README rank 179); resolved to Official Purdue GIS footprint north of Ross-Ade.",
                })
                model_bb = forced_gis["bbox"]

        in_campus = bbox_overlaps(model_bb, CAMPUS_BOUNDS)

        # Find best matching Official Purdue GIS polygon
        best_off = forced_gis
        best_off_iou = 1.0 if forced_gis else 0.0
        if best_off is None:
            for op in official_polys:
                if not bbox_overlaps(model_bb, op["bbox"]):
                    continue
                iou = bbox_iou(model_bb, op["bbox"])
                # Boost containment match when model_bb includes yard pad around exact GIS building
                cov = inter_ratio_poly(model_bb, op["bbox"])
                tok_overlap = len(aid_tokens & op["tokens"])
                score = iou + (0.25 if (cov >= 0.85 and tok_overlap >= 1) else 0.0)
                if score > best_off_iou:
                    best_off_iou = score
                    best_off = op

        # Find best matching OSM building polygon
        best_osm = None
        best_osm_iou = 0.0
        for mp in osm_polys:
            if not bbox_overlaps(model_bb, mp["bbox"]):
                continue
            iou = bbox_iou(model_bb, mp["bbox"])
            cov = inter_ratio_poly(model_bb, mp["bbox"])
            tok_overlap = len(aid_tokens & mp["tokens"])
            score = iou + (0.25 if (cov >= 0.85 and tok_overlap >= 1) else 0.0)
            if score > best_osm_iou:
                best_osm_iou = score
                best_osm = mp

        def max_edge_delta(bb_a: list[float], bb_b: list[float]) -> float:
            return max(abs(bb_a[i] - bb_b[i]) for i in range(4))

        chosen_source = "manifest_bounds_world_m"
        chosen_ring = aabb_to_ring(model_bb)
        chosen_area = round((model_bb[1] - model_bb[0]) * (model_bb[3] - model_bb[2]), 2)
        chosen_bb = model_bb
        matched_gis_fid = None
        matched_osm_id = None
        match_iou = 1.0

        use_off = best_off is not None and (
            forced_gis is not None
            or best_off_iou >= 0.42
            or (best_off_iou >= 0.28 and max_edge_delta(model_bb, best_off["bbox"]) <= 12.0)
        )
        use_osm = best_osm is not None and (
            best_osm_iou >= 0.42
            or (best_osm_iou >= 0.28 and max_edge_delta(model_bb, best_osm["bbox"]) <= 12.0)
        )

        if use_off and (not use_osm or best_off_iou >= best_osm_iou - 0.10):
            chosen_source = "official_purdue_gis_footprint"
            chosen_ring = best_off["ring"]
            chosen_area = best_off["area_m2"]
            chosen_bb = best_off["bbox"]
            matched_gis_fid = best_off["source_fid"]
            match_iou = round(min(1.0, bbox_iou(model_bb, best_off["bbox"])), 3)
            matched_official_idx.add(best_off["idx"])
            if best_osm and bbox_iou(model_bb, best_osm["bbox"]) >= 0.35:
                matched_osm_ids.add(best_osm["osm_id"])
                matched_osm_id = best_osm["osm_id"]
        elif use_osm:
            chosen_source = "osm_building_footprint"
            chosen_ring = best_osm["ring"]
            chosen_area = best_osm["area_m2"]
            chosen_bb = best_osm["bbox"]
            matched_osm_id = best_osm["osm_id"]
            match_iou = round(min(1.0, bbox_iou(model_bb, best_osm["bbox"])), 3)
            matched_osm_ids.add(best_osm["osm_id"])
            if best_off and bbox_iou(model_bb, best_off["bbox"]) >= 0.35:
                matched_official_idx.add(best_off["idx"])
                matched_gis_fid = best_off["source_fid"]

        # Union envelope combining modeled bbox and matched polygon bbox (conservative outer search box)
        env_bb = [
            round(min(model_bb[0], chosen_bb[0]), 4),
            round(max(model_bb[1], chosen_bb[1]), 4),
            round(min(model_bb[2], chosen_bb[2]), 4),
            round(max(model_bb[3], chosen_bb[3]), 4),
        ]
        precs = bbox_precincts(chosen_bb) if in_campus else []
        source_counts[chosen_source] += 1
        for p in precs:
            precinct_counts[p] += 1

        cx, cy = bbox_center(chosen_bb)
        active_buildings.append({
            "id": aid,
            "kind": kind,
            "collection": a.get("collection"),
            "file": a.get("file"),
            "in_campus_bounds": in_campus,
            "precincts": precs,
            "footprint_source": chosen_source,
            "match_iou": match_iou,
            "official_gis_fid": matched_gis_fid,
            "osm_way_id": matched_osm_id,
            "placement_origin_xy_m": [round(float(v), 4) for v in a["placement_origin_xy_m"]] if a.get("placement_origin_xy_m") else None,
            "centroid_xy_m": [round(cx, 4), round(cy, 4)],
            "model_bbox_xy_m": model_bb,
            "footprint_bbox_xy_m": chosen_bb,
            "envelope_bbox_xy_m": env_bb,
            "z_bounds_m": z_bounds,
            "area_m2": chosen_area,
            "polygon_xy_m": chosen_ring,
        })

    # Collect unmatched official GIS footprints strictly inside campus bounds as supplementary reference masks
    supplementary_gis = []
    for op in official_polys:
        if op["idx"] in matched_official_idx:
            continue
        if not bbox_overlaps(op["bbox"], CAMPUS_BOUNDS):
            continue
        supplementary_gis.append({
            "source": "official_purdue_gis_unmatched",
            "name": op["name"],
            "official_code": op["official_code"],
            "official_gis_fid": op["source_fid"],
            "bbox_xy_m": op["bbox"],
            "precincts": bbox_precincts(op["bbox"]),
            "area_m2": op["area_m2"],
            "polygon_xy_m": op["ring"],
        })

    in_campus_active = [b for b in active_buildings if b["in_campus_bounds"]]

    out = {
        "schema_version": "1.0.0",
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "sources": [
                "modular/manifest.json",
                "audit/official_footprints_reference.blend",
                "purdue_campus_buildings.json",
                "scripts/rebuild_master_clean_53.py (SUPERSEDED filter)",
            ],
            "campus_bounds_xy_m": {
                "min_x": CAMPUS_BOUNDS[0], "max_x": CAMPUS_BOUNDS[1],
                "min_y": CAMPUS_BOUNDS[2], "max_y": CAMPUS_BOUNDS[3],
            },
            "clearance_policy_m": {
                "building_interior_forbidden_m": 0.0,
                "curb_and_prop_min_clearance_m": 0.5,
                "shrub_bed_min_clearance_m": 0.5,
                "tree_trunk_min_clearance_m": 1.5,
                "mature_canopy_tree_recommended_clearance_m": 2.5,
            },
            "resolved_manifest_conflicts": relocated_conflicts,
        },
        "crs": {
            "origin_lat": ORIGIN_LAT,
            "origin_lon": ORIGIN_LON,
            "m_per_lat": M_PER_LAT,
            "m_per_lon": M_PER_LON,
            "axes": "X east, Y north, Z up",
            "units": "meters",
        },
        "counts": {
            "active_buildings_total": len(active_buildings),
            "active_buildings_in_campus_bounds": len(in_campus_active),
            "active_detailed": sum(1 for b in active_buildings if b["kind"] == "detailed"),
            "active_massing": sum(1 for b in active_buildings if b["kind"] == "massing"),
            "by_footprint_source": dict(source_counts.most_common()),
            "by_precinct": dict(precinct_counts.most_common()),
            "official_gis_polygons_total": len(official_polys),
            "osm_building_polygons_total": len(osm_polys),
            "supplementary_unmatched_gis_in_campus": len(supplementary_gis),
        },
        "buildings": active_buildings,
        "supplementary_gis_footprints": supplementary_gis,
    }

    OUT_PATH.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size / 1e6:.2f} MB)")
    print("Building mask counts:", json.dumps(out["counts"], indent=2))


if __name__ == "__main__":
    main()
