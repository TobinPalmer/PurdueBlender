"""Probe the exact saved F1 approach and F2 elevator-to-bridge landing."""
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Vector

scene = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
asset = Path(bpy.data.filepath)

def cast(origin, direction, distance):
    hit, p, _, _, obj, _ = scene.ray_cast(dg, Vector(origin), Vector(direction), distance=distance)
    return {"hit": obj.name, "z": round(p.z, 4), "distance": round((p - Vector(origin)).length, 4)} if hit else None

banks = {}
for level, z in (("F1", .099), ("F2", 4.57)):
    bank = []
    for x in (-760.08, -760.37, -760.68, -760.95, -761.14):
        for y in (-473.82, -473.61, -473.43, -473.18):
            floor = cast((x, y, z + 1.20), (0, 0, -1), 1.40)
            bank.append({"x": x, "y": y, "surface": floor})
    banks[level] = bank

paths = []
for x in (-761.14, -760.69, -760.24):
    floors = []
    for k in range(26):
        y = -473.35 - .20 * k
        floor = cast((x, y, 5.75), (0, 0, -1), 1.34)
        floors.append({"y": round(y, 4), "surface": floor})
    path_at_height = [{"z": z, "first_collision": cast((x, -473.35, z), (0, -1, 0), 5.0)}
                      for z in (5.15, 5.55, 6.05)]
    paths.append({"x": x, "floors": floors, "whole_gallery_line_at_height": path_at_height})

seam = [{"y": y, "surface": cast((-760.69, y, 5.75), (0, 0, -1), 1.34)}
        for y in (-477.40, -477.44, -477.48, -477.50, -477.52, -477.54, -477.58, -477.65)]
joint = [{"y": y, "surface": cast((-760.69, y, 5.75), (0, 0, -1), 1.34)}
         for y in (-477.490, -477.494, -477.496, -477.497, -477.498, -477.499,
                   -477.500, -477.501, -477.502, -477.503, -477.504, -477.506, -477.510)]
out = {
    "asset_sha256": hashlib.sha256(asset.read_bytes()).hexdigest(),
    "approaches": banks, "upper_walk_lines": paths, "seam": seam, "fine_joint": joint,
    "test_is_model_geometry": True,
}
Path(__file__).with_name("elevator_probe.json").write_text(json.dumps(out, indent=2) + "\n")
for floor, bank in banks.items():
    print(floor, sum(p["surface"] is not None for p in bank), len(bank))
for q in paths:
    print("F2", q["x"], sum(p["surface"] is not None for p in q["floors"]), len(q["floors"]),
          q["whole_gallery_line_at_height"])
