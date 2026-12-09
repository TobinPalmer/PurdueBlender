#!/usr/bin/env python3
"""Read-only inspection of campus_site.blend (Loeb Fountain, Founders Park) and real 3D building footprints inside precinct_memorial_mall_union."""
import json
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
MODULAR = ROOT / "modular"
X0, X1, Y0, Y1 = -160.0, 280.0, -370.0, -130.0

print("=== INSPECTING campus_site.blend (READ-ONLY) ===")
site_blend = MODULAR / "site" / "campus_site.blend"
bpy.ops.wm.open_mainfile(filepath=str(site_blend))
for ob in bpy.data.objects:
    if ob.type != "MESH":
        continue
    pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    if max(xs) >= X0 - 15 and min(xs) <= X1 + 15 and max(ys) >= Y0 - 15 and min(ys) <= Y1 + 15:
        print(f"  SITE OBJ: {ob.name:40s} X[{min(xs):6.2f},{max(xs):6.2f}] Y[{min(ys):6.2f},{max(ys):6.2f}] Z[{min(zs):5.2f},{max(zs):5.2f}] faces={len(ob.data.polygons)}")

print("\n=== INSPECTING DETAILED BUILDING 3D GROUND BOUNDS IN PRECINCT ===")
manifest = json.loads((MODULAR / "manifest.json").read_text(encoding="utf-8"))
by_id = {a["id"]: a for a in manifest["assets"]}
mask = json.loads((ROOT / "research" / "campus_environment" / "building_footprints_mask.json").read_text(encoding="utf-8"))
for b in mask["buildings"]:
    bb = b["footprint_bbox_xy_m"]
    if bb[1] >= X0 - 5 and bb[0] <= X1 + 5 and bb[3] >= Y0 - 5 and bb[2] <= Y1 + 5:
        rec = by_id.get(b["id"])
        if not rec or rec.get("kind") != "detailed":
            continue
        fpath = (MODULAR / rec["file"]).resolve()
        if not fpath.is_file():
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        with bpy.data.libraries.load(str(fpath), link=True) as (src, dst):
            if rec["collection"] in src.collections:
                dst.collections = [rec["collection"]]
        if not dst.collections or dst.collections[0] is None:
            continue
        col = dst.collections[0]
        ox, oy = rec.get("placement_origin_xy_m", [0.0, 0.0])
        xs, ys, zs = [], [], []
        for ob in col.all_objects:
            if ob.type != "MESH":
                continue
            for c in ob.bound_box:
                w = ob.matrix_world @ Vector(c)
                if w.z <= 4.0:
                    xs.append(w.x + ox); ys.append(w.y + oy); zs.append(w.z)
        if xs:
            print(f"  BLDG 3D: {b['id']:35s} GIS X[{bb[0]:6.1f},{bb[1]:6.1f}] Y[{bb[2]:6.1f},{bb[3]:6.1f}] | 3D(Z<=4) X[{min(xs):6.1f},{max(xs):6.1f}] Y[{min(ys):6.1f},{max(ys):6.1f}] Z[{min(zs):5.2f},{max(zs):5.2f}]")
