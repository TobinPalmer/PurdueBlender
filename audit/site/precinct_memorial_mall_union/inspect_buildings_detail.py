#!/usr/bin/env python3
"""Inspect Hicks Library objects and OSM plazas/landcover/memorials in precinct_memorial_mall_union."""
import json
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
MODULAR = ROOT / "modular"
RES = ROOT / "research" / "campus_environment"

# 1. Inspect Hicks Library objects above Z=-1.0
manifest = json.loads((MODULAR / "manifest.json").read_text(encoding="utf-8"))
by_id = {a["id"]: a for a in manifest["assets"]}
for bid in ("hicks_library", "university_hall", "purdue_memorial_union", "stewart_center"):
    rec = by_id[bid]
    fpath = (MODULAR / rec["file"]).resolve()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(fpath), link=True) as (src, dst):
        dst.collections = [rec["collection"]]
    col = dst.collections[0]
    ox, oy = rec.get("placement_origin_xy_m", [0.0, 0.0])
    print(f"\n=== {bid} (origin={ox:.1f},{oy:.1f}) objects with maxZ > -0.5 and minZ < 2.0 ===")
    for ob in sorted(col.all_objects, key=lambda o: o.name):
        if ob.type != "MESH":
            continue
        pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        xs = [p.x + ox for p in pts]; ys = [p.y + oy for p in pts]; zs = [p.z for p in pts]
        if max(zs) > -0.2 and min(zs) < 1.5 and (max(xs) - min(xs) > 3.0 or max(ys) - min(ys) > 3.0):
            print(f"  {ob.name:42s} X[{min(xs):6.1f},{max(xs):6.1f}] Y[{min(ys):6.1f},{max(ys):6.1f}] Z[{min(zs):5.2f},{max(zs):5.2f}]")
