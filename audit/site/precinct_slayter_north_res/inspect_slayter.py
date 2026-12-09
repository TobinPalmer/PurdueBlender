#!/usr/bin/env python3
"""Inspect all data sources inside precinct_slayter_north_res: X[-1500, -700), Y[380, 1200)."""
from __future__ import annotations
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RES = ROOT / "research" / "campus_environment"
MODULAR = ROOT / "modular"
X0, X1, Y0, Y1 = -1500.0, -700.0, 380.0, 1200.0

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
        blds.append((b["id"], bb, b["centroid_xy_m"], rec.get("kind", "?")))
print(f"Total buildings in/near: {len(blds)}")
for bid, bb, cen, kind in sorted(blds, key=lambda r: (r[3] != "detailed", r[1][0], r[1][2]))[:45]:
    in_flag = "IN" if bbox_overlaps(bb, pad=0.0) else "NEAR"
    print(f"  [{in_flag:4s}] {bid:48s} kind={kind:8s} X[{bb[0]:7.1f},{bb[1]:7.1f}] Y[{bb[2]:6.1f},{bb[3]:6.1f}]")

print("\n=== 2. ARBORETUM PLANTS & MASS PLANTING BEDS ===")
arb = json.loads((RES / "arboretum_plants_full.json").read_text(encoding="utf-8"))
plants = [p for p in arb.get("plants", []) if in_box(p["xy_m"][0], p["xy_m"][1])]
print(f"Total Arboretum plants inside bounds: {len(plants)}")
print("By habit:", dict(Counter(p.get("habit", "?") for p in plants)))
print("By foliage_family:", dict(Counter(p.get("foliage_family", "?") for p in plants)))
beds = [b for b in arb.get("mass_plantings", []) if b.get("bbox_xy_m") and bbox_overlaps(b["bbox_xy_m"], 0.0)]
print(f"Mass planting beds overlapping: {len(beds)}")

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
    if fkey == "landcover":
        lc_types = Counter()
        for h in hits:
            t = h.get("tags", {})
            cat = t.get("leisure") or t.get("landuse") or t.get("natural") or "?"
            lc_types[cat] += 1
            if t.get("leisure") in ("pitch", "stadium", "track", "sports_centre", "park") or "slayter" in (t.get("name") or "").lower():
                print(f"      * LC {cat:15s} sport={t.get('sport')} name={t.get('name')} bb={h.get('bbox_xy_m')}")
        print("      Landcover breakdown:", dict(lc_types))
    if fkey == "roads":
        rnames = Counter(h.get("tags", {}).get("name") or h.get("tags", {}).get("highway") for h in hits)
        print("      Roads:", dict(rnames.most_common(20)))
    if fkey == "points":
        pt_types = Counter()
        for h in hits:
            t = h.get("tags", {})
            for k in ("natural", "highway", "amenity", "barrier"):
                if k in t:
                    pt_types[f"{k}:{t[k]}"] += 1
        print("      Points:", dict(pt_types.most_common(15)))

print("\n=== 4. WAVE 1 CURBS OVERLAPPING PRECINCT ===")
curbs_dir = RES / "curbs"
for cf in sorted(curbs_dir.glob("*.json")):
    cd = json.loads(cf.read_text(encoding="utf-8"))
    cnt = 0
    for k in ("curb_segments", "curbs", "lot_curb_rings", "service_drive_curbs"):
        for s in cd.get(k, []):
            pts = s if isinstance(s, list) else (s.get("xy_m") or s.get("ring_xy_m") or [])
            if len(pts) < 2 or not isinstance(pts[0], (list, tuple)):
                continue
            xs = [pt[0] for pt in pts]; ys = [pt[1] for pt in pts]
            if max(xs) >= X0 - 5 and min(xs) <= X1 + 5 and max(ys) >= Y0 - 5 and min(ys) <= Y1 + 5:
                cnt += 1
    if cnt:
        print(f"  {cf.name}: {cnt} curb/lot features overlapping")
