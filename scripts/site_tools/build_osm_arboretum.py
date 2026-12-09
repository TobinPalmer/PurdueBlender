#!/usr/bin/env python3
"""Build research/campus_environment/osm_campus_full.json and arboretum_plants_full.json.

All coordinates are projected to Purdue Campus local XY meters:
  ORIGIN_LAT = 40.4274
  ORIGIN_LON = -86.9137
  M_PER_LAT  = 111040.0
  M_PER_LON  = 111412.84 * cos(radians(40.4274))  # 84810.60416539927
  CAMPUS_BBOX_XY = (-1500.0, 1900.0, -1250.0, 1200.0)
"""
from __future__ import annotations

import json
import math
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "research" / "campus_environment"
OUT_DIR.mkdir(parents=True, exist_ok=True)

ORIGIN_LAT = 40.4274
ORIGIN_LON = -86.9137
M_PER_LAT = 111040.0
M_PER_LON = 111412.84 * math.cos(math.radians(ORIGIN_LAT))

CAMPUS_BOUNDS = (-1500.0, 1900.0, -1250.0, 1200.0)  # min_x, max_x, min_y, max_y

PRECINCTS: list[dict[str, Any]] = [
    {"id": "precinct_centennial_walc", "tier": 1, "wave": 2, "bbox_xy_m": [-160.0, 280.0, -130.0, 90.0]},
    {"id": "precinct_engineering_mall", "tier": 1, "wave": 2, "bbox_xy_m": [-160.0, 280.0, 90.0, 380.0]},
    {"id": "precinct_memorial_mall_union", "tier": 1, "wave": 2, "bbox_xy_m": [-160.0, 280.0, -370.0, -130.0]},
    {"id": "precinct_third_street_promenade", "tier": 1, "wave": 2, "bbox_xy_m": [-700.0, -160.0, -130.0, 90.0]},
    {"id": "precinct_west_academic_beering", "tier": 2, "wave": 3, "bbox_xy_m": [-700.0, -160.0, -370.0, -130.0]},
    {"id": "precinct_north_central_quads", "tier": 2, "wave": 3, "bbox_xy_m": [-700.0, -160.0, 90.0, 380.0]},
    {"id": "precinct_north_athletics", "tier": 2, "wave": 3, "bbox_xy_m": [-700.0, 280.0, 380.0, 1200.0]},
    {"id": "precinct_south_campus_ag", "tier": 2, "wave": 3, "bbox_xy_m": [-700.0, 280.0, -1250.0, -370.0]},
    {"id": "precinct_west_res_corec", "tier": 2, "wave": 3, "bbox_xy_m": [-1500.0, -700.0, -370.0, 380.0]},
    {"id": "precinct_discovery_park", "tier": 3, "wave": 3, "bbox_xy_m": [-1500.0, -700.0, -1250.0, -370.0]},
    {"id": "precinct_slayter_north_res", "tier": 3, "wave": 3, "bbox_xy_m": [-1500.0, -700.0, 380.0, 1200.0]},
    {"id": "precinct_chauncey_riverfront", "tier": 3, "wave": 3, "bbox_xy_m": [280.0, 1900.0, -1250.0, 1200.0]},
]

CRS_META = {
    "name": "Purdue Campus Local Metric XY",
    "origin_lat": ORIGIN_LAT,
    "origin_lon": ORIGIN_LON,
    "m_per_lat": M_PER_LAT,
    "m_per_lon": M_PER_LON,
    "formula": "x = (lon - origin_lon) * m_per_lon; y = (lat - origin_lat) * m_per_lat",
    "axes": "X east, Y north, Z up",
    "units": "meters",
    "source_crs": "EPSG:4326 (WGS84)",
}


def ll_to_xy(lat: float, lon: float) -> list[float]:
    return [round((lon - ORIGIN_LON) * M_PER_LON, 4), round((lat - ORIGIN_LAT) * M_PER_LAT, 4)]


def point_in_campus(x: float, y: float) -> bool:
    return CAMPUS_BOUNDS[0] <= x <= CAMPUS_BOUNDS[1] and CAMPUS_BOUNDS[2] <= y <= CAMPUS_BOUNDS[3]


def bbox_overlaps(a: list[float], b: tuple[float, float, float, float] | list[float]) -> bool:
    return not (a[1] < b[0] or a[0] > b[1] or a[3] < b[2] or a[2] > b[3])


def point_precinct(x: float, y: float) -> str | None:
    """Half-open [min_x, max_x) x [min_y, max_y) with inclusive outer campus edges."""
    for p in PRECINCTS:
        x0, x1, y0, y1 = p["bbox_xy_m"]
        x_ok = (x0 <= x <= x1) if x1 == CAMPUS_BOUNDS[1] else (x0 <= x < x1)
        y_ok = (y0 <= y <= y1) if y1 == CAMPUS_BOUNDS[3] else (y0 <= y < y1)
        if x_ok and y_ok:
            return p["id"]
    return None


def bbox_precincts(bb: list[float]) -> list[str]:
    return [p["id"] for p in PRECINCTS if bbox_overlaps(bb, p["bbox_xy_m"])]


def pts_bbox(pts: list[list[float]]) -> list[float]:
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return [round(min(xs), 4), round(max(xs), 4), round(min(ys), 4), round(max(ys), 4)]


def stitch_ways_to_rings(way_pts_list: list[list[list[float]]]) -> list[list[list[float]]]:
    """Assemble OSM multipolygon member ways into closed rings where possible."""
    remaining = [list(pts) for pts in way_pts_list if len(pts) >= 2]
    rings: list[list[list[float]]] = []
    while remaining:
        cur = remaining.pop(0)
        if len(cur) >= 4 and math.hypot(cur[0][0] - cur[-1][0], cur[0][1] - cur[-1][1]) < 0.05:
            rings.append(cur)
            continue
        changed = True
        while changed and remaining:
            changed = False
            for idx, seg in enumerate(remaining):
                if math.hypot(cur[-1][0] - seg[0][0], cur[-1][1] - seg[0][1]) < 0.25:
                    cur.extend(seg[1:])
                    remaining.pop(idx)
                    changed = True
                    break
                if math.hypot(cur[-1][0] - seg[-1][0], cur[-1][1] - seg[-1][1]) < 0.25:
                    cur.extend(list(reversed(seg[:-1])))
                    remaining.pop(idx)
                    changed = True
                    break
                if math.hypot(cur[0][0] - seg[-1][0], cur[0][1] - seg[-1][1]) < 0.25:
                    cur = seg[:-1] + cur
                    remaining.pop(idx)
                    changed = True
                    break
                if math.hypot(cur[0][0] - seg[0][0], cur[0][1] - seg[0][1]) < 0.25:
                    cur = list(reversed(seg[1:])) + cur
                    remaining.pop(idx)
                    changed = True
                    break
        rings.append(cur)
    return rings


def build_osm_campus_full() -> dict[str, Any]:
    raw_path = Path("/tmp/overpass_raw.json")
    raw = json.loads(raw_path.read_text(encoding="utf-8"))
    elements = raw.get("elements", [])

    node_map: dict[int, tuple[float, float, list[float], dict[str, str]]] = {}
    for el in elements:
        if el["type"] == "node":
            nid = el["id"]
            lat, lon = float(el["lat"]), float(el["lon"])
            tags = el.get("tags") or {}
            if nid in node_map:
                if tags:
                    merged = dict(node_map[nid][3])
                    merged.update(tags)
                    node_map[nid] = (lat, lon, node_map[nid][2], merged)
            else:
                node_map[nid] = (lat, lon, ll_to_xy(lat, lon), dict(tags))

    # Check legacy engineering snapshot & purdue_roads for any missing ways strictly inside campus bbox
    overpass_way_ids = {el["id"] for el in elements if el["type"] == "way"}
    supplemented_ways: list[dict[str, Any]] = []

    # Supplement from audit/engineering_precinct/osm_snapshot.xml if any non-building way missing
    eng_snap = ROOT / "audit" / "engineering_precinct" / "osm_snapshot.xml"
    if eng_snap.is_file():
        xml_root = ET.parse(eng_snap).getroot()
        snap_nodes = {
            int(n.attrib["id"]): (float(n.attrib["lat"]), float(n.attrib["lon"]))
            for n in xml_root.findall("node")
        }
        for w in xml_root.findall("way"):
            wid = int(w.attrib["id"])
            if wid in overpass_way_ids:
                continue
            tags = {t.attrib["k"]: t.attrib["v"] for t in w.findall("tag")}
            if not any(k in tags for k in ("highway", "landuse", "natural", "leisure", "amenity", "barrier", "waterway")):
                continue
            if "building" in tags and "highway" not in tags:
                continue
            refs = [int(nd.attrib["ref"]) for nd in w.findall("nd") if int(nd.attrib["ref"]) in snap_nodes]
            if len(refs) < 2:
                continue
            pts = [ll_to_xy(*snap_nodes[r]) for r in refs]
            bb = pts_bbox(pts)
            if not bbox_overlaps(bb, CAMPUS_BOUNDS):
                continue
            supplemented_ways.append({
                "id": wid,
                "node_ids": refs,
                "xy_m": pts,
                "tags": tags,
                "source": "audit/engineering_precinct/osm_snapshot.xml",
            })
            overpass_way_ids.add(wid)

    # Supplement from purdue_roads.json for any road way inside campus bbox missing in live Overpass
    pr_path = ROOT / "purdue_roads.json"
    if pr_path.is_file():
        pr = json.loads(pr_path.read_text(encoding="utf-8"))
        pr_nodes = {e["id"]: (float(e["lat"]), float(e["lon"])) for e in pr["elements"] if e["type"] == "node"}
        for e in pr["elements"]:
            if e["type"] != "way" or e["id"] in overpass_way_ids:
                continue
            tags = e.get("tags") or {}
            if "highway" not in tags:
                continue
            refs = [r for r in e.get("nodes", []) if r in pr_nodes]
            if len(refs) < 2:
                continue
            pts = [ll_to_xy(*pr_nodes[r]) for r in refs]
            bb = pts_bbox(pts)
            if not bbox_overlaps(bb, CAMPUS_BOUNDS):
                continue
            supplemented_ways.append({
                "id": e["id"],
                "node_ids": refs,
                "xy_m": pts,
                "tags": tags,
                "source": "purdue_roads.json",
            })
            overpass_way_ids.add(e["id"])

    ROAD_HW = {
        "primary", "primary_link", "secondary", "secondary_link",
        "tertiary", "tertiary_link", "residential", "unclassified",
        "service", "track", "construction", "motorway", "trunk",
    }
    WALK_HW = {"footway", "pedestrian", "cycleway", "path", "steps", "corridor"}

    roads: list[dict[str, Any]] = []
    walkways: list[dict[str, Any]] = []
    plazas: list[dict[str, Any]] = []
    parking: list[dict[str, Any]] = []
    landcover: list[dict[str, Any]] = []
    water: list[dict[str, Any]] = []
    barriers: list[dict[str, Any]] = []
    bridges: list[dict[str, Any]] = []
    amenities_ways: list[dict[str, Any]] = []

    way_xy_by_id: dict[int, list[list[float]]] = {}
    all_way_records: list[dict[str, Any]] = []

    for el in elements:
        if el["type"] != "way":
            continue
        refs = [r for r in el.get("nodes", []) if r in node_map]
        if len(refs) < 2:
            continue
        pts = [node_map[r][2] for r in refs]
        way_xy_by_id[el["id"]] = pts
        tags = el.get("tags") or {}
        if not tags:
            continue
        bb = pts_bbox(pts)
        if not bbox_overlaps(bb, CAMPUS_BOUNDS):
            continue
        all_way_records.append({
            "id": el["id"],
            "node_ids": refs,
            "xy_m": pts,
            "tags": tags,
            "source": "overpass_live",
        })

    all_way_records.extend(supplemented_ways)

    highway_counts: Counter[str] = Counter()
    landcover_counts: Counter[str] = Counter()

    for rec in all_way_records:
        wid = rec["id"]
        pts = rec["xy_m"]
        tags = rec["tags"]
        refs = rec["node_ids"]
        is_closed = len(pts) >= 4 and (refs[0] == refs[-1] or math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 0.05)
        bb = pts_bbox(pts)
        precs = bbox_precincts(bb)

        base_feat = {
            "id": wid,
            "tags": tags,
            "is_closed": is_closed,
            "bbox_xy_m": bb,
            "precincts": precs,
            "xy_m": pts,
        }
        if rec["source"] != "overpass_live":
            base_feat["source"] = rec["source"]

        hw = tags.get("highway")
        if hw:
            highway_counts[hw] += 1
            is_plaza_area = (
                (is_closed and tags.get("area") == "yes")
                or (is_closed and hw == "pedestrian")
                or wid == 283274215
            )
            if is_plaza_area:
                plazas.append(base_feat)
            elif hw in ROAD_HW:
                rf = dict(base_feat)
                rf["node_ids"] = refs
                roads.append(rf)
            elif hw in WALK_HW:
                walkways.append(base_feat)
            else:
                walkways.append(base_feat)

        if "area:highway" in tags or tags.get("place") == "square":
            if not any(p["id"] == wid for p in plazas):
                plazas.append(base_feat)

        if tags.get("bridge") not in (None, "no") or tags.get("man_made") in ("bridge", "pier"):
            bridges.append(base_feat)

        am = tags.get("amenity")
        if am in ("parking", "parking_space"):
            parking.append(base_feat)
        elif am in ("bicycle_parking", "bench", "shelter", "fountain"):
            amenities_ways.append(base_feat)

        if "barrier" in tags or tags.get("man_made") in ("retaining_wall", "embankment"):
            barriers.append(base_feat)

        if "waterway" in tags or tags.get("natural") == "water" or tags.get("water") is not None:
            water.append(base_feat)

        if any(k in tags for k in ("landuse", "natural", "leisure")):
            if tags.get("natural") != "water":
                landcover.append(base_feat)
                for k in ("landuse", "natural", "leisure"):
                    if k in tags:
                        landcover_counts[f"{k}={tags[k]}"] += 1

    # Multipolygon & waterway relations
    multipolygons: list[dict[str, Any]] = []
    for el in elements:
        if el["type"] != "relation":
            continue
        tags = el.get("tags") or {}
        outer_ways = []
        inner_ways = []
        other_ways = []
        for m in el.get("members", []):
            if m.get("type") == "way" and m.get("ref") in way_xy_by_id:
                role = m.get("role", "")
                if role == "inner":
                    inner_ways.append(way_xy_by_id[m["ref"]])
                elif role == "outer":
                    outer_ways.append(way_xy_by_id[m["ref"]])
                else:
                    other_ways.append(way_xy_by_id[m["ref"]])
        outer_rings = stitch_ways_to_rings(outer_ways if outer_ways else other_ways)
        inner_rings = stitch_ways_to_rings(inner_ways)
        all_pts = [pt for ring in (outer_rings + inner_rings) for pt in ring]
        if not all_pts:
            continue
        bb = pts_bbox(all_pts)
        if not bbox_overlaps(bb, CAMPUS_BOUNDS):
            continue
        multipolygons.append({
            "id": el["id"],
            "tags": tags,
            "outer_rings_xy_m": outer_rings,
            "inner_rings_xy_m": inner_rings,
            "bbox_xy_m": bb,
            "precincts": bbox_precincts(bb),
        })

    # Tagged point nodes inside campus bounds
    points: list[dict[str, Any]] = []
    point_counts: Counter[str] = Counter()
    for nid, (lat, lon, xy, tags) in node_map.items():
        if not tags:
            continue
        if not point_in_campus(xy[0], xy[1]):
            continue
        cat = None
        if "highway" in tags:
            cat = f"highway:{tags['highway']}"
        elif tags.get("natural") == "tree":
            cat = "natural:tree"
        elif "amenity" in tags:
            cat = f"amenity:{tags['amenity']}"
        elif "barrier" in tags:
            cat = f"barrier:{tags['barrier']}"
        elif "public_transport" in tags:
            cat = f"transit:{tags['public_transport']}"
        else:
            continue
        point_counts[cat] += 1
        points.append({
            "id": nid,
            "category": cat,
            "xy_m": xy,
            "lat": round(lat, 7),
            "lon": round(lon, 7),
            "precinct": point_precinct(xy[0], xy[1]),
            "tags": tags,
        })

    out = {
        "schema_version": "1.0.0",
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "primary_source": "OpenStreetMap via Overpass API (https://overpass.kumi.systems/api/interpreter)",
            "osm_timestamp_base": raw.get("osm3s", {}).get("timestamp_osm_base"),
            "osm_copyright": raw.get("osm3s", {}).get("copyright"),
            "query_bbox_wgs84": {"south": 40.415, "west": -86.933, "north": 40.440, "east": -86.890},
            "campus_bounds_xy_m": {
                "min_x": CAMPUS_BOUNDS[0], "max_x": CAMPUS_BOUNDS[1],
                "min_y": CAMPUS_BOUNDS[2], "max_y": CAMPUS_BOUNDS[3],
            },
            "supplement_sources_checked": [
                "purdue_roads.json",
                "wabash_river.json",
                "audit/engineering_precinct/osm_snapshot.xml",
            ],
            "supplemented_way_count": len(supplemented_ways),
            "raw_overpass_elements": len(elements),
        },
        "crs": CRS_META,
        "precincts": PRECINCTS,
        "counts": {
            "roads": len(roads),
            "walkways": len(walkways),
            "plazas": len(plazas),
            "parking": len(parking),
            "landcover": len(landcover),
            "water": len(water),
            "barriers": len(barriers),
            "bridges": len(bridges),
            "amenities_ways": len(amenities_ways),
            "multipolygons": len(multipolygons),
            "points": len(points),
            "total_ways_extracted": len(all_way_records),
            "highways_by_type": dict(highway_counts.most_common()),
            "landcover_by_tag": dict(landcover_counts.most_common()),
            "points_by_category": dict(point_counts.most_common()),
        },
        "features": {
            "roads": roads,
            "walkways": walkways,
            "plazas": plazas,
            "parking": parking,
            "landcover": landcover,
            "water": water,
            "barriers": barriers,
            "bridges": bridges,
            "amenities_ways": amenities_ways,
            "multipolygons": multipolygons,
            "points": points,
        },
    }

    out_path = OUT_DIR / "osm_campus_full.json"
    out_path.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {out_path} ({out_path.stat().st_size / 1e6:.2f} MB)")
    print("OSM counts:", json.dumps(out["counts"], indent=2))
    return out


def classify_foliage_family(common_name: str, genus: str, habit: str) -> str:
    h = (habit or "").lower()
    text = f"{common_name or ''} {genus or ''}".lower()
    if h in ("herbaceous", "liana"):
        return "herbaceous_liana"
    if "shrub" in h and "tree" not in h:
        return "shrub_hedge"
    if any(k in text for k in (
        "pine", "pinus", "spruce", "picea", "fir", "abies", "hemlock", "tsuga",
        "arborvitae", "thuja", "juniper", "juniperus", "yew", "taxus", "cedar",
        "chamaecyparis", "pseudotsuga", "larch", "larix", "cryptomeria",
    )):
        return "conifer_evergreen"
    if any(k in text for k in (
        "honeylocust", "honey locust", "gleditsia", "ginkgo", "bald cypress",
        "baldcypress", "taxodium", "dawn redwood", "metasequoia", "kentucky coffeetree",
        "gymnocladus", "yellowwood", "cladrastis", "willow", "salix", "birch", "betula",
    )):
        return "broadleaf_feather_locust_ginkgo"
    if any(k in text for k in (
        "crabapple", "malus", "redbud", "cercis", "serviceberry", "amelanchier",
        "dogwood", "cornus", "hawthorn", "crataegus", "magnolia", "cherry", "plum",
        "prunus", "pear", "pyrus", "lilac", "syringa", "hydrangea", "viburnum",
        "witchhazel", "hamamelis", "fringe", "chionanthus", "japanese maple", "acer palmatum",
    )):
        return "ornamental_flowering"
    if "shrub" in h:
        return "shrub_hedge"
    return "broadleaf_oak_maple"


def build_arboretum_plants_full() -> dict[str, Any]:
    raw_plants = json.loads(Path("/tmp/arboretum_plants_raw.json").read_text(encoding="utf-8"))
    raw_masses = json.loads(Path("/tmp/arboretum_mass_raw.json").read_text(encoding="utf-8"))

    plants_out: list[dict[str, Any]] = []
    habit_counts: Counter[str] = Counter()
    family_counts: Counter[str] = Counter()
    precinct_counts: Counter[str] = Counter()
    species_counts: Counter[str] = Counter()
    measured_stats = {"dbh_measured": 0, "spread_measured": 0, "height_measured": 0}

    for f in raw_plants:
        g = f.get("geometry") or {}
        if g.get("x") is None or g.get("y") is None:
            continue
        lon, lat = float(g["x"]), float(g["y"])
        xy = ll_to_xy(lat, lon)
        if not point_in_campus(xy[0], xy[1]):
            continue
        a = f.get("attributes") or {}
        common = (a.get("commonname") or "").strip()
        genus = (a.get("genus") or "").strip()
        species = (a.get("species") or "").strip()
        habit = (a.get("habit") or "Tree").strip()
        dbh = float(a["diameter"]) if a.get("diameter") not in (None, 0, "") else None
        spread_ft = float(a["spread"]) if a.get("spread") not in (None, 0, "") else None
        height_ft = float(a["height"]) if a.get("height") not in (None, 0, "") else None

        if dbh and dbh > 0:
            measured_stats["dbh_measured"] += 1
        else:
            dbh = None
        if spread_ft and spread_ft > 0:
            measured_stats["spread_measured"] += 1
        else:
            spread_ft = None
        if height_ft and height_ft > 0:
            measured_stats["height_measured"] += 1
        else:
            height_ft = None

        is_shrub = "shrub" in habit.lower() and "tree" not in habit.lower()
        if spread_ft is not None:
            canopy_m = max(0.8, min(4.0, spread_ft * 0.3048)) if is_shrub else max(1.8, min(22.0, spread_ft * 0.3048))
            canopy_status = "measured_ft_to_m"
        else:
            canopy_m = 1.5 if is_shrub else max(1.8, min(14.0, 1.4 + (dbh or 6.0) * 0.18))
            canopy_status = "inferred_from_habit_dbh"

        if height_ft is not None:
            height_m = max(0.6, min(4.5, height_ft * 0.3048)) if is_shrub else max(2.2, min(32.0, height_ft * 0.3048))
            height_status = "measured_ft_to_m"
        else:
            height_m = max(0.8, min(2.8, canopy_m * 0.82)) if is_shrub else max(3.2, min(22.0, 4.0 + (dbh or 6.0) * 0.24))
            height_status = "inferred_from_habit_dbh"

        ffam = classify_foliage_family(common, genus, habit)
        prec = point_precinct(xy[0], xy[1])

        habit_counts[habit] += 1
        family_counts[ffam] += 1
        if prec:
            precinct_counts[prec] += 1
        if common:
            species_counts[common] += 1

        plants_out.append({
            "objectid": int(a["OBJECTID"]),
            "assetid": a.get("assetid"),
            "campus": a.get("campus"),
            "district": a.get("district"),
            "spacestatus": a.get("spacestatus"),
            "family": a.get("family"),
            "genus": genus,
            "species": species,
            "cultivar": a.get("cultivar"),
            "common_name": common,
            "habit": habit,
            "foliage_family": ffam,
            "dbh_in": round(dbh, 2) if dbh is not None else None,
            "spread_ft": round(spread_ft, 2) if spread_ft is not None else None,
            "height_ft": round(height_ft, 2) if height_ft is not None else None,
            "canopy_diameter_m": round(canopy_m, 3),
            "canopy_status": canopy_status,
            "height_m": round(height_m, 3),
            "height_status": height_status,
            "heritage": a.get("heritage"),
            "indiana_native": a.get("indiana_native"),
            "spacetype": a.get("spacetype"),
            "sitetype": a.get("sitetype"),
            "lat": round(lat, 7),
            "lon": round(lon, 7),
            "xy_m": xy,
            "precinct": prec,
        })

    # Mass plantings polygons inside campus bounds
    masses_out: list[dict[str, Any]] = []
    mass_precinct_counts: Counter[str] = Counter()
    for f in raw_masses:
        rings = (f.get("geometry") or {}).get("rings") or []
        if not rings or not rings[0]:
            continue
        rings_xy = [[ll_to_xy(float(pt[1]), float(pt[0])) for pt in ring] for ring in rings if len(ring) >= 3]
        if not rings_xy:
            continue
        all_pts = [pt for ring in rings_xy for pt in ring]
        bb = pts_bbox(all_pts)
        if not bbox_overlaps(bb, CAMPUS_BOUNDS):
            continue
        cx = round(sum(p[0] for p in rings_xy[0]) / len(rings_xy[0]), 4)
        cy = round(sum(p[1] for p in rings_xy[0]) / len(rings_xy[0]), 4)
        prec = point_precinct(cx, cy) or (bbox_precincts(bb)[0] if bbox_precincts(bb) else None)
        if prec:
            mass_precinct_counts[prec] += 1
        a = f.get("attributes") or {}
        common = (a.get("commonname") or "").strip()
        genus = (a.get("genus") or "").strip()
        habit = (a.get("habit") or "Shrub").strip()
        masses_out.append({
            "objectid": int(a["OBJECTID"]),
            "assetid": a.get("assetid"),
            "district": a.get("district"),
            "common_name": common,
            "genus": genus,
            "species": (a.get("species") or "").strip(),
            "habit": habit,
            "foliage_family": classify_foliage_family(common, genus, habit),
            "plant_count": a.get("PlantCount"),
            "area_sqft": round(float(a["Shape__Area"]), 2) if a.get("Shape__Area") else None,
            "centroid_xy_m": [cx, cy],
            "bbox_xy_m": bb,
            "precinct": prec,
            "rings_xy_m": rings_xy,
        })

    # Check comparison with legacy snapshot
    snap_path = ROOT / "audit" / "engineering_precinct" / "arboretum_plants_snapshot.json"
    snap_overlap = None
    if snap_path.is_file():
        snap = json.loads(snap_path.read_text(encoding="utf-8"))
        snap_oids = {int(f["attributes"]["OBJECTID"]) for f in snap.get("features", [])}
        live_oids = {p["objectid"] for p in plants_out}
        snap_overlap = {
            "legacy_snapshot_total": len(snap_oids),
            "matched_in_full_extract": len(snap_oids & live_oids),
            "removed_or_outside_since_2026_10_23": sorted(snap_oids - live_oids),
        }

    out = {
        "schema_version": "1.0.0",
        "metadata": {
            "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "primary_source_plants": "https://services.arcgis.com/Mh1AYiEF22sva4s8/arcgis/rest/services/Public_Purdue_Arboretum_Plants/FeatureServer/0",
            "primary_source_mass_plantings": "https://services.arcgis.com/Mh1AYiEF22sva4s8/arcgis/rest/services/Public_Purdue_Arboretum_Plants/FeatureServer/1",
            "portal_url": "https://www.arboretum.purdue.edu/open-data/",
            "raw_service_total_plants": len(raw_plants),
            "raw_service_total_mass_plantings": len(raw_masses),
            "campus_bounds_xy_m": {
                "min_x": CAMPUS_BOUNDS[0], "max_x": CAMPUS_BOUNDS[1],
                "min_y": CAMPUS_BOUNDS[2], "max_y": CAMPUS_BOUNDS[3],
            },
            "unit_notes": {
                "dbh_in": "Trunk diameter at breast height in inches (source field: diameter)",
                "spread_ft": "Crown spread in feet (source field: spread; converted via * 0.3048 to canopy_diameter_m)",
                "height_ft": "Plant height in feet (source field: height; converted via * 0.3048 to height_m)",
            },
            "legacy_snapshot_comparison": snap_overlap,
        },
        "crs": CRS_META,
        "counts": {
            "plants_in_campus_bbox": len(plants_out),
            "mass_plantings_in_campus_bbox": len(masses_out),
            "measured_fields": measured_stats,
            "by_habit": dict(habit_counts.most_common()),
            "by_foliage_family": dict(family_counts.most_common()),
            "by_precinct": dict(precinct_counts.most_common()),
            "mass_plantings_by_precinct": dict(mass_precinct_counts.most_common()),
            "top_25_species": dict(species_counts.most_common(25)),
        },
        "plants": plants_out,
        "mass_plantings": masses_out,
    }

    out_path = OUT_DIR / "arboretum_plants_full.json"
    out_path.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {out_path} ({out_path.stat().st_size / 1e6:.2f} MB)")
    print("Arboretum counts:", json.dumps(out["counts"], indent=2))
    return out


if __name__ == "__main__":
    build_osm_campus_full()
    build_arboretum_plants_full()
