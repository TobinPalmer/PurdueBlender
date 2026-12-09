#!/usr/bin/env python3
"""Inspect roads_mitch_daniels_state ways, intersections, bridges, bus stops, and street profiles."""
import json
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ENV = ROOT / "research" / "campus_environment"
rix = json.loads((ENV / "road_intersections.json").read_text(encoding="utf-8"))
osm = json.loads((ENV / "osm_campus_full.json").read_text(encoding="utf-8"))

corr = rix["corridors"]["roads_mitch_daniels_state"]
way_ids = set(corr["way_ids"])
ways_by_id = {w["id"]: w for w in osm["features"]["roads"]}
my_ways = [ways_by_id[wid] for wid in corr["way_ids"] if wid in ways_by_id]

print(f"Corridor ways: {len(my_ways)} (expected {corr['way_count']})")
names = Counter((w["tags"].get("name") or f"unnamed:{w['tags'].get('highway')}") for w in my_ways)
print("\nTop 25 streets:")
for k, v in names.most_common(25):
    print(f"  {v:3d}x  {k}")

bridges = [w for w in my_ways if w["tags"].get("bridge") in ("yes", "viaduct", "cantilever")]
print(f"\nBridges in corridor: {len(bridges)}")
for b in bridges[:15]:
    xs = [p[0] for p in b["xy_m"]]
    ys = [p[1] for p in b["xy_m"]]
    print(f"  way {b['id']} {b['tags'].get('name')} x=[{min(xs):.1f},{max(xs):.1f}] y=[{min(ys):.1f},{max(ys):.1f}] layer={b['tags'].get('layer')}")

xs_all = [p[0] for w in my_ways for p in w["xy_m"]]
ys_all = [p[1] for w in my_ways for p in w["xy_m"]]
print(f"\nCorridor XY extent: X=[{min(xs_all):.1f}, {max(xs_all):.1f}], Y=[{min(ys_all):.1f}, {max(ys_all):.1f}]")
print(f"Ways with max_x > 800m (State St Hill / River Valley): {sum(1 for w in my_ways if max(p[0] for p in w['xy_m']) > 800.0)}")
print(f"Ways completely west of X=800m: {sum(1 for w in my_ways if max(p[0] for p in w['xy_m']) <= 800.0)}")

owned_ix = [ix for ix in rix["intersections"] if ix["primary_owner_corridor"] == "roads_mitch_daniels_state"]
shared_ix = [ix for ix in rix["intersections"] if "roads_mitch_daniels_state" in ix["corridors"] and ix["is_cross_corridor_seam"]]
print(f"\nOwned intersections: {len(owned_ix)}, Shared cross-corridor seams: {len(shared_ix)}")
ctrl_cnt = Counter(ix["control_type"] for ix in owned_ix)
print("Control types among owned intersections:", dict(ctrl_cnt))

# Check key named hero intersections
print("\nKey Hero Intersections along Mitch Daniels / State St:")
for ix in owned_ix:
    st = " & ".join(ix["streets"])
    low = st.lower()
    if any(k in low for k in ("grant", "university", "jischke", "chauncey", "northwestern", "russell", "sheetz", "river", "tapawingo", "mccormick")):
        if any(k in low for k in ("mitch daniels", "state street", "wiggins", "fowler")):
            print(f"  {st:55s} @ ({ix['anchor_xy_m'][0]:7.1f}, {ix['anchor_xy_m'][1]:7.1f}) ctrl={ix['control_type']:15s} stop_off={ix['stop_bar_offset_m']} max_w={ix['max_approach_width_m']} legs={len(ix['approaches'])}")

# Check bus stops & signals near corridor
pts = osm["features"]["points"]
bus_stops = [p for p in pts if p["category"] == "highway:bus_stop"]
print(f"\nTotal campus bus stops: {len(bus_stops)}")
for bs in bus_stops:
    bx, by = bs["xy_m"]
    # min dist to any vertex of my_ways
    md = min(math.hypot(bx - p[0], by - p[1]) for w in my_ways for p in w["xy_m"])
    if md <= 25.0:
        print(f"  Bus stop near corridor ({md:4.1f}m): {bs['tags'].get('name', 'unnamed')} @ ({bx:.1f}, {by:.1f})")

# Check oneway & lanes distribution
oneway_cnt = Counter(w["tags"].get("oneway", "no") for w in my_ways)
lanes_cnt = Counter(w["tags"].get("lanes", "untagged") for w in my_ways)
hw_cnt = Counter(w["tags"].get("highway", "") for w in my_ways)
print(f"\nHighway types: {dict(hw_cnt)}")
print(f"Oneway tags: {dict(oneway_cnt)}")
print(f"Lanes tags: {dict(lanes_cnt)}")
