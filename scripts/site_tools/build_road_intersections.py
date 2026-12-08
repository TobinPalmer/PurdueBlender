#!/usr/bin/env python3
"""Build canonical road intersections & corridor cross-section specifications:
   research/campus_environment/road_intersections.json

Extracts exact shared OSM road intersection anchors from osm_campus_full.json,
assigns every road way deterministically to one of the 5 Wave 1 road corridors,
identifies every cross-corridor stitch anchor + primary intersection owner,
groups dual-carriageway & roundabout junctions, and embeds authoritative Purdue
cross-section specs (widths, lanes, medians, cycle tracks, curbs, sidewalks).
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
ENV_DIR = ROOT / "research" / "campus_environment"
OSM_PATH = ENV_DIR / "osm_campus_full.json"
OUT_PATH = ENV_DIR / "road_intersections.json"

CAMPUS_BOUNDS = (-1500.0, 1900.0, -1250.0, 1200.0)

CORRIDOR_PRIORITY = [
    "roads_mitch_daniels_state",
    "roads_stadium_northwestern",
    "roads_central_ns",
    "roads_west_south",
    "roads_parking_service",
]

CROSS_SECTIONS: dict[str, dict[str, Any]] = {
    "mitch_daniels_blvd_campus": {
        "corridor": "roads_mitch_daniels_state",
        "description": "Mitch Daniels Blvd (former W State St) redesigned Purdue campus boulevard",
        "lanes_total": 2,
        "lane_width_m": 3.35,
        "turn_bay_width_m": 3.20,
        "median_width_m": 3.00,
        "median_type": "raised_curbed_landscaped_with_brick_nose",
        "curb_to_curb_typical_m": 10.20,
        "curb_to_curb_with_turn_bay_m": 13.40,
        "curb_height_m": 0.15,
        "cycle_track": {"present": True, "side": "south", "width_m": 3.00, "surface": "green_acrylic_asphalt_two_way"},
        "tree_buffer_width_m": 1.80,
        "sidewalk_width_m": 3.20,
        "z_gutter_m": 0.000,
        "z_crown_m": 0.025,
        "z_paint_m": 0.008,
        "z_curb_top_m": 0.150,
    },
    "state_street_chauncey_river": {
        "corridor": "roads_mitch_daniels_state",
        "description": "W/E State St through Chauncey Village descending to Wabash River bridge & US 231/River Rd",
        "lanes_total": 3,
        "lane_width_m": 3.35,
        "turn_bay_width_m": 3.35,
        "median_width_m": 0.0,
        "median_type": "flush_painted_or_curbed_gateway",
        "curb_to_curb_typical_m": 12.20,
        "curb_to_curb_with_turn_bay_m": 15.50,
        "curb_height_m": 0.15,
        "cycle_track": {"present": True, "side": "both_or_south", "width_m": 1.80, "surface": "marked_bike_lane"},
        "tree_buffer_width_m": 1.50,
        "sidewalk_width_m": 3.40,
        "z_gutter_m": 0.000,
        "z_crown_m": 0.025,
        "z_paint_m": 0.008,
        "z_curb_top_m": 0.150,
    },
    "northwestern_ave_arterial": {
        "corridor": "roads_stadium_northwestern",
        "description": "Northwestern Ave 4-lane major campus-east arterial (US 231 Business / SR 43 corridor)",
        "lanes_total": 4,
        "lane_width_m": 3.35,
        "turn_bay_width_m": 3.35,
        "median_width_m": 1.80,
        "median_type": "painted_center_or_raised_island",
        "curb_to_curb_typical_m": 14.00,
        "curb_to_curb_with_turn_bay_m": 17.35,
        "curb_height_m": 0.15,
        "cycle_track": {"present": False, "side": "none", "width_m": 0.0, "surface": "shared_or_sidepath"},
        "tree_buffer_width_m": 1.80,
        "sidewalk_width_m": 2.60,
        "z_gutter_m": 0.000,
        "z_crown_m": 0.025,
        "z_paint_m": 0.008,
        "z_curb_top_m": 0.150,
    },
    "w_stadium_ave_collector": {
        "corridor": "roads_stadium_northwestern",
        "description": "W Stadium Ave east-west north-campus spine fronting Armstrong, Mackey, Lambert, Cary Quad",
        "lanes_total": 2,
        "lane_width_m": 3.35,
        "turn_bay_width_m": 3.20,
        "median_width_m": 0.0,
        "median_type": "center_two_way_left_turn_at_nodes",
        "curb_to_curb_typical_m": 10.00,
        "curb_to_curb_with_turn_bay_m": 13.20,
        "curb_height_m": 0.15,
        "cycle_track": {"present": True, "side": "both", "width_m": 1.50, "surface": "striped_bike_lane"},
        "tree_buffer_width_m": 2.00,
        "sidewalk_width_m": 2.50,
        "z_gutter_m": 0.000,
        "z_crown_m": 0.022,
        "z_paint_m": 0.008,
        "z_curb_top_m": 0.150,
    },
    "stadium_mall_drive": {
        "corridor": "roads_stadium_northwestern",
        "description": "Stadium Mall Dr / Engineering Mall north-south pedestrian-priority service connector",
        "lanes_total": 2,
        "lane_width_m": 3.20,
        "turn_bay_width_m": 0.0,
        "median_width_m": 0.0,
        "median_type": "none",
        "curb_to_curb_typical_m": 7.40,
        "curb_to_curb_with_turn_bay_m": 7.40,
        "curb_height_m": 0.15,
        "cycle_track": {"present": False, "side": "shared", "width_m": 0.0, "surface": "sharrow"},
        "tree_buffer_width_m": 1.50,
        "sidewalk_width_m": 3.00,
        "z_gutter_m": 0.000,
        "z_crown_m": 0.020,
        "z_paint_m": 0.008,
        "z_curb_top_m": 0.150,
    },
    "central_ns_collector": {
        "corridor": "roads_central_ns",
        "description": "University St, Grant St, Sheetz St, Russell St, Marsteller St, Chauncey Ave campus N-S streets",
        "lanes_total": 2,
        "lane_width_m": 3.30,
        "turn_bay_width_m": 3.10,
        "median_width_m": 0.0,
        "median_type": "none",
        "curb_to_curb_typical_m": 9.20,
        "curb_to_curb_with_turn_bay_m": 12.30,
        "curb_height_m": 0.15,
        "cycle_track": {"present": True, "side": "select_segments", "width_m": 1.50, "surface": "striped_bike_lane"},
        "tree_buffer_width_m": 1.80,
        "sidewalk_width_m": 2.60,
        "z_gutter_m": 0.000,
        "z_crown_m": 0.022,
        "z_paint_m": 0.008,
        "z_curb_top_m": 0.150,
    },
    "oval_drive_loop": {
        "corridor": "roads_central_ns",
        "description": "Historic Memorial Mall Oval Drive loop (low-speed campus ceremonial drive)",
        "lanes_total": 2,
        "lane_width_m": 3.10,
        "turn_bay_width_m": 0.0,
        "median_width_m": 0.0,
        "median_type": "none",
        "curb_to_curb_typical_m": 6.80,
        "curb_to_curb_with_turn_bay_m": 6.80,
        "curb_height_m": 0.15,
        "cycle_track": {"present": False, "side": "shared", "width_m": 0.0, "surface": "shared"},
        "tree_buffer_width_m": 1.60,
        "sidewalk_width_m": 2.80,
        "z_gutter_m": 0.000,
        "z_crown_m": 0.018,
        "z_paint_m": 0.008,
        "z_curb_top_m": 0.150,
    },
    "martin_jischke_boulevard": {
        "corridor": "roads_west_south",
        "description": "Martin Jischke Dr divided boulevard (dual 1-way carriageways in OSM with landscaped median & cycleway)",
        "lanes_total": 2,
        "lane_width_m": 3.50,
        "turn_bay_width_m": 3.20,
        "median_width_m": 3.60,
        "median_type": "raised_curbed_landscaped_boulevard",
        "curb_to_curb_per_carriageway_m": 4.80,
        "curb_to_curb_typical_m": 13.20,
        "curb_to_curb_with_turn_bay_m": 16.40,
        "curb_height_m": 0.15,
        "cycle_track": {"present": True, "side": "east", "width_m": 3.00, "surface": "separated_asphalt_cycleway"},
        "tree_buffer_width_m": 2.00,
        "sidewalk_width_m": 2.50,
        "z_gutter_m": 0.000,
        "z_crown_m": 0.022,
        "z_paint_m": 0.008,
        "z_curb_top_m": 0.150,
    },
    "west_south_arterial_collector": {
        "corridor": "roads_west_south",
        "description": "MacArthur Dr, McCormick Rd, Harrison St, Wood St, First/Second St, Nimitz Dr, Gates Rd",
        "lanes_total": 2,
        "lane_width_m": 3.30,
        "turn_bay_width_m": 3.10,
        "median_width_m": 0.0,
        "median_type": "none_or_short_island_at_roundabouts",
        "curb_to_curb_typical_m": 9.00,
        "curb_to_curb_with_turn_bay_m": 12.10,
        "curb_height_m": 0.15,
        "cycle_track": {"present": True, "side": "select_corridors", "width_m": 1.50, "surface": "striped_bike_lane"},
        "tree_buffer_width_m": 1.80,
        "sidewalk_width_m": 2.20,
        "z_gutter_m": 0.000,
        "z_crown_m": 0.022,
        "z_paint_m": 0.008,
        "z_curb_top_m": 0.150,
    },
    "service_and_parking_drive": {
        "corridor": "roads_parking_service",
        "description": "Campus surface parking lots, parking aisles, loading bays, and service drives",
        "lanes_total": 2,
        "lane_width_m": 3.00,
        "stall_width_m": 2.75,
        "stall_length_m": 5.50,
        "ada_stall_width_m": 3.65,
        "ada_aisle_width_m": 1.50,
        "drive_aisle_two_way_m": 7.30,
        "service_drive_typical_m": 4.80,
        "curb_height_m": 0.15,
        "z_gutter_m": 0.000,
        "z_crown_m": 0.015,
        "z_paint_m": 0.008,
        "z_curb_top_m": 0.150,
    },
}


def assign_corridor(tags: dict[str, str], centroid_xy: tuple[float, float]) -> tuple[str, str]:
    """Deterministically assign every OSM road way to one of the 5 Wave 1 road corridors + cross-section."""
    name = (tags.get("name") or "").lower()
    hw = tags.get("highway") or ""
    cx, cy = centroid_xy

    # 1. Mitch Daniels Blvd / State St / Chauncey gateway & bridges
    if any(k in name for k in (
        "mitch daniels", "state street", "wiggins", "fowler", "south street",
        "columbia street", "river road", "tapawingo", "brown street", "north street",
        "roebuck", "pierce street", "littleton", "salisbury", "chauncey",
    )):
        if "mitch daniels" in name or ("west state" in name and cx < 280):
            return "roads_mitch_daniels_state", "mitch_daniels_blvd_campus"
        if any(k in name for k in ("state street", "wiggins", "fowler", "south street", "columbia", "river road", "tapawingo")):
            return "roads_mitch_daniels_state", "state_street_chauncey_river"
        if "chauncey" in name or "salisbury" in name or "pierce" in name or "littleton" in name:
            return "roads_central_ns", "central_ns_collector"
        return "roads_mitch_daniels_state", "state_street_chauncey_river"

    # 2. Stadium Ave & Northwestern Ave corridor
    if any(k in name for k in (
        "stadium", "northwestern", "cherry lane", "beering", "tower drive",
        "john r. wooden", "wooden drive", "david ross", "hilltop", "lindberg",
        "slayter", "allen street", "vine street", "evergreen", "waldron",
    )):
        if "northwestern" in name:
            return "roads_stadium_northwestern", "northwestern_ave_arterial"
        if "stadium mall" in name:
            return "roads_stadium_northwestern", "stadium_mall_drive"
        if "stadium" in name:
            return "roads_stadium_northwestern", "w_stadium_ave_collector"
        return "roads_stadium_northwestern", "w_stadium_ave_collector"

    # 3. Central N-S streets
    if any(k in name for k in (
        "university street", "grant street", "sheetz", "russell street",
        "oval drive", "marsteller", "andrew place", "lutz", "steely",
        "sylvia", "meridian", "dodge", "fowler", "hayes", "wood street",
    )):
        if "oval" in name:
            return "roads_central_ns", "oval_drive_loop"
        if "wood street" in name and cx < -160:
            return "roads_west_south", "west_south_arterial_collector"
        return "roads_central_ns", "central_ns_collector"

    # 4. West & South arterials/collectors
    if any(k in name for k in (
        "jischke", "macarthur", "mccormick", "harrison",
        "nimitz", "airport", "ahlers", "gates road", "us highway 231", "231",
        "williams street", "fannon", "squirrel", "lilac", "horticulture",
        "blackbird", "discovery", "provenance", "vawter", "ravinia", "barry", "kestrel",
    )) or (cx < 250 and any(k in name for k in ("wood street", "first street", "1st street", "second street", "2nd street", "3rd street", "third street"))):
        if "jischke" in name:
            return "roads_west_south", "martin_jischke_boulevard"
        return "roads_west_south", "west_south_arterial_collector"

    # 5. Service drives / tracks / parking aisles
    if hw in ("service", "track", "construction"):
        return "roads_parking_service", "service_and_parking_drive"

    # Fallback by spatial zone & road class for unnamed links / residential streets
    if hw in ("primary", "primary_link"):
        if cy > 150 and cx < 500:
            return "roads_stadium_northwestern", "northwestern_ave_arterial"
        return "roads_mitch_daniels_state", "state_street_chauncey_river"
    if hw in ("secondary", "secondary_link"):
        if cx < -160 or cy < -370:
            return "roads_west_south", "west_south_arterial_collector"
        return "roads_mitch_daniels_state", "state_street_chauncey_river"
    if cx < -400 or cy < -400:
        return "roads_west_south", "west_south_arterial_collector"
    if cy > 260 and cx < 350:
        return "roads_stadium_northwestern", "w_stadium_ave_collector"
    if cx > 350:
        return "roads_mitch_daniels_state", "state_street_chauncey_river"
    return "roads_central_ns", "central_ns_collector"


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return s[:48]


def estimate_way_width(tags: dict[str, str], profile_key: str) -> float:
    w_tag = tags.get("width")
    if w_tag:
        try:
            val = float(w_tag.split()[0])
            if 2.0 <= val <= 30.0:
                return round(val, 2)
        except Exception:
            pass
    lanes = tags.get("lanes")
    oneway = tags.get("oneway") == "yes"
    if lanes:
        try:
            n_lanes = max(1, int(lanes.split(";")[0]))
            w = n_lanes * 3.35 + (1.2 if oneway else 1.8)
            return round(min(22.0, max(3.8, w)), 2)
        except Exception:
            pass
    prof = CROSS_SECTIONS[profile_key]
    if oneway and "curb_to_curb_per_carriageway_m" in prof:
        return prof["curb_to_curb_per_carriageway_m"]
    if oneway:
        return round(max(4.5, prof.get("curb_to_curb_typical_m", 9.0) * 0.55), 2)
    return float(prof.get("curb_to_curb_typical_m", prof.get("service_drive_typical_m", 6.0)))


def main() -> None:
    osm = json.loads(OSM_PATH.read_text(encoding="utf-8"))
    roads = osm["features"]["roads"]
    points = osm["features"]["points"]
    precincts = osm["precincts"]

    def point_precinct(x: float, y: float) -> str | None:
        for p in precincts:
            x0, x1, y0, y1 = p["bbox_xy_m"]
            x_ok = (x0 <= x <= x1) if x1 == CAMPUS_BOUNDS[1] else (x0 <= x < x1)
            y_ok = (y0 <= y <= y1) if y1 == CAMPUS_BOUNDS[3] else (y0 <= y < y1)
            if x_ok and y_ok:
                return p["id"]
        return None

    # Traffic control point lookup
    signal_pts = [p["xy_m"] for p in points if p["category"] == "highway:traffic_signals"]
    stop_pts = [p["xy_m"] for p in points if p["category"] == "highway:stop"]
    crossing_pts = [p["xy_m"] for p in points if p["category"] == "highway:crossing"]

    def nearest_dist(xy: list[float], pts: list[list[float]]) -> float:
        best = 1e9
        x, y = xy
        for px, py in pts:
            d = math.hypot(x - px, y - py)
            if d < best:
                best = d
        return best

    # Map every road way to corridor + build node incidence graph
    corridor_ways: dict[str, list[int]] = defaultdict(list)
    corridor_streets: dict[str, Counter[str]] = defaultdict(Counter)
    node_xy: dict[int, list[float]] = {}
    node_legs: dict[int, list[dict[str, Any]]] = defaultdict(list)
    roundabout_ways = []

    for r in roads:
        pts = r["xy_m"]
        nids = r.get("node_ids", [])
        if len(pts) < 2 or len(nids) != len(pts):
            continue
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        tags = r["tags"]
        corridor, profile = assign_corridor(tags, (cx, cy))
        corridor_ways[corridor].append(r["id"])
        sname = tags.get("name") or f"unnamed_{tags.get('highway', 'road')}"
        if tags.get("name"):
            corridor_streets[corridor][tags["name"]] += 1

        width_m = estimate_way_width(tags, profile)
        is_rb = tags.get("junction") == "roundabout"
        if is_rb:
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            roundabout_ways.append({
                "way_id": r["id"],
                "corridor": corridor,
                "highway": tags.get("highway"),
                "xy_m": pts,
                "center_xy_m": [round(sum(xs) / len(xs), 4), round(sum(ys) / len(ys), 4)],
                "bbox_xy_m": [round(min(xs), 4), round(max(xs), 4), round(min(ys), 4), round(max(ys), 4)],
            })

        for i, nid in enumerate(nids):
            node_xy[nid] = pts[i]
            # Record outgoing bearing(s) from this node along this way
            bearings = []
            if i > 0:
                dx = pts[i - 1][0] - pts[i][0]
                dy = pts[i - 1][1] - pts[i][1]
                if math.hypot(dx, dy) > 0.05:
                    bearings.append(round(math.degrees(math.atan2(dy, dx)) % 360.0, 2))
            if i + 1 < len(pts):
                dx = pts[i + 1][0] - pts[i][0]
                dy = pts[i + 1][1] - pts[i][1]
                if math.hypot(dx, dy) > 0.05:
                    bearings.append(round(math.degrees(math.atan2(dy, dx)) % 360.0, 2))
            for b in bearings:
                node_legs[nid].append({
                    "way_id": r["id"],
                    "street_name": sname,
                    "highway": tags.get("highway"),
                    "corridor": corridor,
                    "profile": profile,
                    "width_m": width_m,
                    "lanes": tags.get("lanes"),
                    "oneway": tags.get("oneway"),
                    "roundabout": is_rb,
                    "bearing_deg": b,
                })

    # Extract raw intersection nodes:
    # Include any node strictly inside campus bounds where:
    #   (a) >= 2 distinct Wave 1 corridors meet (cross-corridor seam!), OR
    #   (b) >= 2 distinct named non-service streets meet, OR
    #   (c) degree >= 3 among primary/secondary/tertiary/unclassified/residential roads.
    raw_ix = []
    for nid, legs in node_legs.items():
        xy = node_xy[nid]
        if not (CAMPUS_BOUNDS[0] <= xy[0] <= CAMPUS_BOUNDS[1] and CAMPUS_BOUNDS[2] <= xy[1] <= CAMPUS_BOUNDS[3]):
            continue
        corridors = sorted({l["corridor"] for l in legs}, key=lambda c: CORRIDOR_PRIORITY.index(c))
        named_streets = sorted({l["street_name"] for l in legs if not l["street_name"].startswith("unnamed_")})
        non_service_legs = [l for l in legs if l["highway"] not in ("service", "track", "construction")]
        is_cross_corridor = len(corridors) >= 2
        is_major_named = len(named_streets) >= 2 and len(non_service_legs) >= 2
        is_arterial_node = len(non_service_legs) >= 3 and any(l["highway"] in ("primary", "secondary", "tertiary") for l in non_service_legs)

        if not (is_cross_corridor or is_major_named or is_arterial_node):
            continue
        # Skip trivial service-only junctions unless cross-corridor with a named road
        if not non_service_legs:
            continue

        primary_owner = corridors[0]
        max_w = max(l["width_m"] for l in non_service_legs)
        has_arterial = any(l["highway"] in ("primary", "secondary") for l in non_service_legs)
        is_rb_node = any(l["roundabout"] for l in legs)

        if is_rb_node:
            ctrl = "roundabout"
        elif nearest_dist(xy, signal_pts) <= 22.0:
            ctrl = "traffic_signals"
        elif nearest_dist(xy, stop_pts) <= 18.0:
            ctrl = "stop"
        else:
            ctrl = "uncontrolled"

        curb_radius = 7.5 if has_arterial else (5.5 if any(l["highway"] == "tertiary" for l in non_service_legs) else 4.0)
        stop_bar_offset = round(max_w * 0.5 + curb_radius + 1.5, 2)
        nearby_crossings = sum(1 for px, py in crossing_pts if math.hypot(xy[0] - px, xy[1] - py) <= 28.0)

        street_slug = "__".join(slugify(s) for s in named_streets[:3]) if named_streets else f"node_{nid}"
        raw_ix.append({
            "id": f"ix_{street_slug}_{nid}",
            "osm_node_id": nid,
            "anchor_xy_m": xy,
            "precinct": point_precinct(xy[0], xy[1]),
            "streets": named_streets,
            "corridors": corridors,
            "is_cross_corridor_seam": is_cross_corridor,
            "primary_owner_corridor": primary_owner,
            "control_type": ctrl,
            "nearby_osm_crossings": nearby_crossings,
            "curb_radius_m": curb_radius,
            "stop_bar_offset_m": stop_bar_offset,
            "max_approach_width_m": max_w,
            "approaches": legs,
        })

    # Sort deterministically: cross-corridor seams first, then arterial, then by XY
    raw_ix.sort(key=lambda x: (not x["is_cross_corridor_seam"], x["primary_owner_corridor"], x["anchor_xy_m"][0], x["anchor_xy_m"][1]))

    # Cluster roundabout ways into distinct roundabout hubs (within 45m)
    rb_clusters: list[list[dict[str, Any]]] = []
    for rw in roundabout_ways:
        cx, cy = rw["center_xy_m"]
        placed = False
        for cl in rb_clusters:
            ox, oy = cl[0]["center_xy_m"]
            if math.hypot(cx - ox, cy - oy) <= 45.0:
                cl.append(rw)
                placed = True
                break
        if not placed:
            rb_clusters.append([rw])

    roundabouts_out = []
    for idx, cl in enumerate(rb_clusters, 1):
        all_pts = [pt for w in cl for pt in w["xy_m"]]
        xs = [p[0] for p in all_pts]
        ys = [p[1] for p in all_pts]
        cx = round((min(xs) + max(xs)) * 0.5, 4)
        cy = round((min(ys) + max(ys)) * 0.5, 4)
        r_outer = round(max(math.hypot(p[0] - cx, p[1] - cy) for p in all_pts), 2)
        corrs = sorted({w["corridor"] for w in cl}, key=lambda c: CORRIDOR_PRIORITY.index(c))
        roundabouts_out.append({
            "id": f"roundabout_{idx:02d}",
            "center_xy_m": [cx, cy],
            "inscribed_radius_m": r_outer,
            "island_radius_m": round(max(2.5, r_outer - 5.5), 2),
            "circulatory_width_m": 5.5,
            "corridors": corrs,
            "primary_owner_corridor": corrs[0],
            "precinct": point_precinct(cx, cy),
            "way_ids": [w["way_id"] for w in cl],
        })

    # Key named campus arterial anchor summary (for human readability & quick lookup)
    key_anchors = [
        ix for ix in raw_ix
        if ix["is_cross_corridor_seam"]
        and len(ix["streets"]) >= 2
        and any(c != "roads_parking_service" for c in ix["corridors"])
        and sum(1 for c in ix["corridors"] if c != "roads_parking_service") >= 2
    ]

    corridor_summary = {}
    for cname in CORRIDOR_PRIORITY:
        corridor_summary[cname] = {
            "target_blend": f"modular/site/roads/{cname}.blend",
            "way_count": len(corridor_ways[cname]),
            "way_ids": sorted(corridor_ways[cname]),
            "named_streets": dict(corridor_streets[cname].most_common(30)),
            "owned_intersections": sum(1 for ix in raw_ix if ix["primary_owner_corridor"] == cname),
            "shared_seam_intersections": sum(1 for ix in raw_ix if ix["is_cross_corridor_seam"] and cname in ix["corridors"]),
        }

    out = {
        "schema_version": "1.0.0",
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "source": "Derived deterministically from research/campus_environment/osm_campus_full.json + street_view_pavement_audit.md",
            "stitching_protocol": (
                "At every cross-corridor intersection (is_cross_corridor_seam=true), primary_owner_corridor "
                "builds the intersection box pavement, corner curb fillets (curb_radius_m), and crosswalks. "
                "Secondary corridors terminate their asphalt/curb ribbons cleanly at stop_bar_offset_m from "
                "anchor_xy_m along their approach bearing_deg, guaranteeing zero Z-fighting and seamless curb joins. "
                "Each Wave 1 road builder exports its finalized outer curb loops to research/campus_environment/road_curbs.json."
            ),
            "corridor_ownership_priority": CORRIDOR_PRIORITY,
        },
        "crs": osm["crs"],
        "counts": {
            "total_intersections": len(raw_ix),
            "cross_corridor_seam_intersections": sum(1 for ix in raw_ix if ix["is_cross_corridor_seam"]),
            "major_arterial_seam_intersections": len(key_anchors),
            "signalized_intersections": sum(1 for ix in raw_ix if ix["control_type"] == "traffic_signals"),
            "stop_controlled_intersections": sum(1 for ix in raw_ix if ix["control_type"] == "stop"),
            "roundabouts": len(roundabouts_out),
            "parking_lot_polygons": len(osm["features"]["parking"]),
        },
        "cross_sections": CROSS_SECTIONS,
        "corridors": corridor_summary,
        "roundabouts": roundabouts_out,
        "major_arterial_seams": [
            {
                "id": ix["id"],
                "anchor_xy_m": ix["anchor_xy_m"],
                "streets": ix["streets"],
                "corridors": ix["corridors"],
                "primary_owner_corridor": ix["primary_owner_corridor"],
                "control_type": ix["control_type"],
                "stop_bar_offset_m": ix["stop_bar_offset_m"],
                "precinct": ix["precinct"],
            }
            for ix in key_anchors
        ],
        "intersections": raw_ix,
    }

    OUT_PATH.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size / 1e6:.2f} MB)")
    print("Road intersections counts:", json.dumps(out["counts"], indent=2))
    print("\nSample major arterial seams:")
    for s in out["major_arterial_seams"][:18]:
        print(f"  {s['streets']} @ {s['anchor_xy_m']} owner={s['primary_owner_corridor']} ctrl={s['control_type']} corr={s['corridors']}")


if __name__ == "__main__":
    main()
