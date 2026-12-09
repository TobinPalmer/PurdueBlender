#!/usr/bin/env python3
"""Inspect all data sources inside precinct_memorial_mall_union: X[-160, 280), Y[-370, -130)."""
from __future__ import annotations
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RES = ROOT / "research" / "campus_environment"
MODULAR = ROOT / "modular"
X0, X1, Y0, Y1 = -160.0, 280.0, -370.0, -130.0

def in_box(x: float, y: float, pad: float = 0.0) -> bool:
    return (X0 - pad) <= x < (X1 + pad) and (Y0 - pad) <= y < (Y1 + pad)

def bbox_overlaps(bb, pad: float = 5.0) -> bool:
    return bb[1] >= X0 - pad and bb[0] <= X1 + pad and bb[3] >= Y0 - pad and bb[2] <= Y1 + pad

print("=== 1. BUILDINGS IN/NEAR PRECINCT ===")
mask = json.loads((RES / "building_footprints_mask.json").read_text(encoding="utf-8"))
manifest = json.loads((MODULAR / "manifest.json").read_text(encoding="utf-8"))
by_id = {a["id"]: a for a in manifest["assets"]}
blds = []
for b in mask["buildings"]:
    bb = b["footprint_bbox_xy_m"]
    if bbox_overlaps(bb, pad=30.0):
        rec = by_id.get(b["id"], {})
        blds.append((b["id"], bb, b["centroid_xy_m"], rec.get("kind", "?"), rec.get("collection", ""), rec.get("file", "")))
for bid, bb, cen, kind, col, f in sorted(blds, key=lambda r: (r[1][0], r[1][2])):
    in_flag = "IN" if bbox_overlaps(bb, pad=0.0) else "NEAR"
    print(f"  [{in_flag:4s}] {bid:42s} kind={kind:8s} X[{bb[0]:6.1f},{bb[1]:6.1f}] Y[{bb[2]:6.1f},{bb[3]:6.1f}] cen=({cen[0]:6.1f},{cen[1]:6.1f})")

print("\n=== 2. ARBORETUM PLANTS & MASS PLANTING BEDS ===")
arb = json.loads((RES / "arboretum_plants_full.json").read_text(encoding="utf-8"))
plants = [p for p in arb.get("plants", []) if in_box(p["xy_m"][0], p["xy_m"][1])]
print(f"Total plants inside exact bounds: {len(plants)}")
print("By habit:", dict(Counter(p.get("habit", "?") for p in plants)))
print("By foliage_family:", dict(Counter(p.get("foliage_family", "?") for p in plants)))
print("Top 25 common_name:", Counter(p.get("common_name", "?") for p in plants).most_common(25))

beds = []
for bed in arb.get("mass_plantings", []):
    bb = bed.get("bbox_xy_m")
    if bb and bbox_overlaps(bb, pad=0.0):
        beds.append(bed)
print(f"Mass planting beds overlapping bounds: {len(beds)}")
print("Top 15 bed habits/families:", Counter((b.get("habit", "?"), b.get("foliage_family", "?")) for b in beds).most_common(15))

print("\n=== 3. OSM FEATURES IN PRECINCT ===")
osm = json.loads((RES / "osm_campus_full.json").read_text(encoding="utf-8"))
for fkey, items in osm["features"].items():
    hits = []
    for it in items:
        bb = it.get("bbox_xy_m")
        if bb:
            if bbox_overlaps(bb, pad=2.0):
                hits.append(it)
        elif "xy_m" in it and isinstance(it["xy_m"], list) and len(it["xy_m"]) == 2 and isinstance(it["xy_m"][0], (int, float)):
            if in_box(it["xy_m"][0], it["xy_m"][1], pad=2.0):
                hits.append(it)
    print(f"  {fkey:20s}: {len(hits)} features")
    if fkey in ("roads", "plazas", "water", "barriers", "amenities_ways", "parking"):
        for h in hits[:30]:
            tags = h.get("tags", {})
            nm = tags.get("name") or tags.get("highway") or tags.get("amenity") or tags.get("barrier") or tags.get("leisure") or str(tags)[:50]
            bb = h.get("bbox_xy_m") or h.get("xy_m")
            print(f"      - {nm:42s} {bb} tags={dict(list(tags.items())[:4])}")
    if fkey == "points":
        pt_types = Counter()
        for h in hits:
            t = h.get("tags", {})
            for k in ("natural", "highway", "amenity", "barrier", "historic", "tourism", "man_made"):
                if k in t:
                    pt_types[f"{k}:{t[k]}"] += 1
                    if k in ("historic", "tourism", "man_made") or t.get("amenity") in ("fountain", "bench", "bicycle_parking", "waste_basket", "recycling"):
                        if k in ("historic", "tourism", "man_made") or t.get("amenity") == "fountain":
                            print(f"      * POI {k}:{t[k]} name={t.get('name')} xy={h.get('xy_m')}")
        print("      Point breakdown:", dict(pt_types.most_common(20)))
    if fkey == "landcover":
        lc_types = Counter()
        for h in hits:
            t = h.get("tags", {})
            lc_types[t.get("landuse") or t.get("leisure") or t.get("natural") or "?"] += 1
        print("      Landcover breakdown:", dict(lc_types))

print("\n=== 4. WAVE 1 CURB FILES OVERLAPPING PRECINCT ===")
curbs_dir = RES / "curbs"
for cf in sorted(curbs_dir.glob("*.json")):
    cd = json.loads(cf.read_text(encoding="utf-8"))
    segs = cd.get("curb_segments") or cd.get("curbs") or []
    hits = []
    road_names = Counter()
    for s in segs:
        pts = s.get("xy_m") or []
        if len(pts) < 2:
            continue
        xs = [pt[0] for pt in pts]
        ys = [pt[1] for pt in pts]
        if max(xs) >= X0 - 5 and min(xs) <= X1 + 5 and max(ys) >= Y0 - 5 and min(ys) <= Y1 + 5:
            hits.append(s)
            road_names[s.get("road_name") or s.get("name") or s.get("corridor") or "unnamed"] += 1
    if hits:
        print(f"  {cf.name}: {len(hits)} segments | roads={dict(road_names)}")
    else:
        print(f"  {cf.name}: keys={list(cd.keys())}")
