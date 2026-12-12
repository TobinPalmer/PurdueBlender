"""Probe Mann's elevator landing and upper-gallery route after a fresh open."""
import hashlib
import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

scene = bpy.context.scene
asset = Path(bpy.data.filepath)
root = bpy.data.objects["AssetRoot_massing_mann_hall_2b4ebda"]
assert root.matrix_world == Matrix.Identity(4)
assert root["revision"] == "second_pass_r02"
deps = bpy.context.evaluated_depsgraph_get()

def surface(x, y, z):
    ok, p, _, _, obj, _ = scene.ray_cast(deps, Vector((x, y, z)), Vector((0, 0, -1)))
    return {"xy_m": [x, y], "z_m": round(p.z, 4) if ok else None, "object": obj.name if ok else None}

bank = {}
for name, datum in (("F1", 0.08), ("F2", 4.57)):
    samples = [surface(x, y, datum + 1.35)
               for x in (-760.0, -760.2, -760.5, -760.9, -761.2)
               for y in (-473.9, -473.68, -473.48, -473.28, -473.06)]
    assert all(s["z_m"] is not None and abs(s["z_m"] - datum) < 0.045 for s in samples), (name, samples)
    bank[name] = samples

# From the doors, turn south down the new gallery onto the existing bridge.
# Probe both edges of the travel band, with one close sample either side of
# the builder's millimetric separation joint between connected slab shells.
route = [surface(x, y, 5.92)
         for y in (-473.48, -473.75, -474.0, -474.25, -474.5, -474.75, -475.0,
                   -475.25, -475.5, -475.75, -476.0, -476.25, -476.5, -476.75,
                   -477.0, -477.25, -477.44, -477.55, -477.72, -478.0, -478.25)
         for x in (-761.18, -760.67, -760.16)]
assert all(s["z_m"] is not None and abs(s["z_m"] - 4.57) < 0.045 for s in route), route
report = {
    "asset_sha256": hashlib.sha256(asset.read_bytes()).hexdigest(),
    "building_id": "massing_mann_hall_2b4ebda",
    "door_approach": bank,
    "f2_gallery_to_south_bridge": route,
    "f2_probe_width_m": 1.02,
}
out = Path(sys.argv[sys.argv.index("--") + 1])
out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print("Mann elevator probe passed", len(bank["F1"]), len(bank["F2"]), len(route))
