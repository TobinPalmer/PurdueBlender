#!/usr/bin/env python3
"""Inspect exact Wave 1 road & parking curb envelopes inside precinct_memorial_mall_union."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RES = ROOT / "research" / "campus_environment"
X0, X1, Y0, Y1 = -160.0, 280.0, -370.0, -130.0

for fname in ("roads_mitch_daniels_state_curbs.json", "roads_central_ns_curbs.json", "roads_parking_service_curbs.json"):
    p = RES / "curbs" / fname
    d = json.loads(p.read_text(encoding="utf-8"))
    print(f"\n=== {fname} ===")
    for k in ("curb_segments", "curbs", "lot_curb_rings", "service_drive_curbs"):
        if k not in d:
            continue
        segs = d[k]
        hits = []
        for s in segs:
            pts = s.get("xy_m") or s.get("ring_xy_m") or s.get("outer_ring_xy_m") or []
            if len(pts) < 2:
                continue
            xs = [pt[0] for pt in pts]; ys = [pt[1] for pt in pts]
            if max(xs) >= X0 - 2 and min(xs) <= X1 + 2 and max(ys) >= Y0 - 2 and min(ys) <= Y1 + 2:
                hits.append((s.get("name") or s.get("road_name") or s.get("id") or k, min(xs), max(xs), min(ys), max(ys), len(pts)))
        print(f"  {k}: {len(hits)} overlapping")
        for nm, x0, x1, y0, y1, n in hits[:25]:
            print(f"    - {str(nm):32s} X[{x0:6.1f},{x1:6.1f}] Y[{y0:6.1f},{y1:6.1f}] pts={n}")
