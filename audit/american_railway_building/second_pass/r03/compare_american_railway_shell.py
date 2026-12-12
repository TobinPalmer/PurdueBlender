"""Compare RAILX mesh vertices and polygon connectivity across Railway r02 and r03."""
import hashlib
import json
from pathlib import Path

import bpy

candidate = Path(bpy.data.filepath)
base = candidate.with_name("base_r02.blend")
def record(asset_path):
    bpy.ops.wm.open_mainfile(filepath=str(asset_path))
    collection = bpy.data.collections["Asset_american_railway_building"]
    objects = {}
    for obj in collection.objects:
        if obj.type != "MESH" or not obj.name.startswith("RAILX_"):
            continue
        vertices = [list(obj.matrix_world @ v.co) for v in obj.data.vertices]
        polygons = [tuple(p.vertices) for p in obj.data.polygons]
        objects[obj.name] = {
            "vertices": len(vertices),
            "faces": len(polygons),
            "vertex_digest": hashlib.sha256(json.dumps(vertices).encode()).hexdigest(),
            "face_digest": hashlib.sha256(json.dumps(polygons).encode()).hexdigest(),
        }
    return objects
before, after = record(base), record(candidate)
result = {
    "base_sha256": hashlib.sha256(base.read_bytes()).hexdigest(),
    "candidate_sha256": hashlib.sha256(candidate.read_bytes()).hexdigest(),
    "unchanged_exterior_meshes": sorted(n for n in after if n in before and before[n] == after[n]),
    "changed_exterior_meshes": sorted(n for n in after if n in before and before[n] != after[n]),
    "exterior_meshes_reclassified_to_archived_interior": sorted(before.keys() - after.keys()),
    "new_meshes_with_inherited_prefix": sorted(after.keys() - before.keys()),
}
assert result["changed_exterior_meshes"] == ["RAILX_Lights_CardReader"]
assert before["RAILX_Lights_CardReader"]["face_digest"] == after["RAILX_Lights_CardReader"]["face_digest"]
(candidate.parent/"r03"/"shell_comparison.json").write_text(json.dumps(result, indent=2)+"\n")
