"""Hash the saved exterior vertex coordinates, face rings and visible material slots."""
import hashlib
import json
from pathlib import Path
import sys

import bpy


def fingerprint():
    collection = bpy.data.collections["Asset_lawson_hall"]
    hashes = {}
    for obj in sorted(collection.all_objects, key=lambda item: item.name):
        if not obj.name.startswith("LWSN_SP_") or obj.type != "MESH":
            continue
        mesh = obj.data
        data = {
            "positions": [[round(c, 6) for c in obj.matrix_world @ v.co] for v in mesh.vertices],
            "faces": [(list(p.vertices), p.material_index) for p in mesh.polygons],
            "slots": [m.name if m else None for m in mesh.materials],
            "hide_render": obj.hide_render,
        }
        hashes[obj.name] = hashlib.sha256(json.dumps(data, separators=(",", ":")).encode()).hexdigest()
    asset = Path(bpy.data.filepath)
    return {"asset_sha256": hashlib.sha256(asset.read_bytes()).hexdigest(), "exterior_meshes": hashes}


if __name__ == "__main__":
    output = Path(sys.argv[sys.argv.index("--") + 1])
    output.write_text(json.dumps(fingerprint(), indent=2) + "\n", encoding="utf-8")
