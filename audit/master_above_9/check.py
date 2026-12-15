"""Run in Blender 5.3 with the saved master open. Does not modify the scene."""
import hashlib
import json
import sys
from pathlib import Path

import bpy

folder = Path(__file__).resolve().parent
root = folder.parents[1]
report = json.loads((folder / "results.json").read_bytes())
# Opt in to the two later, hash-bound sculpture revisions. The default
# continues to verify the original placement snapshot exactly.
if "--site-review-2026-12-14" in sys.argv:
    site = json.loads((folder.parent / "site_review_2026_12_14" / "results.json").read_bytes())
    for key in ("Class", "Faith"):
        artwork = site["groups"][key]
        record, = [r for r in report["buildings"] if r["asset"] == artwork["file"]]
        assert record["asset_sha256"] == artwork["previous_sha256"]
        record["asset_sha256"] = artwork["sha256"]
master = Path(bpy.data.filepath)
assert hashlib.sha256(master.read_bytes()).hexdigest() == report["master_sha256"]
scene = bpy.context.scene
instances = [o for o in scene.objects if o.instance_collection]
children = list(scene.collection.children_recursive)
assert not any(lib.is_missing for lib in bpy.data.libraries)
assert not any(c.is_missing for c in bpy.data.collections)
assert not any("1106726513" in c.name for c in children)
assert len([o for o in scene.objects if o.name.startswith("SitePad_")]) >= 4
for record in report["buildings"]:
    name = record["collection"]
    markers = [o for o in instances if o.instance_collection.name == name]
    linked = [c for c in children if c.name == name]
    linked.extend(o.instance_collection for o in markers)
    assert len(linked) == 1, name
    collection = linked[0]
    assert collection.library and len(collection.all_objects) == record["objects"], name
    assert not collection.hide_render and not collection.hide_viewport, name
    path = Path(bpy.path.abspath(collection.library.filepath)).resolve()
    assert path == (root / record["asset"]).resolve(), name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == record["asset_sha256"], name
    for obj in markers:
        assert obj.visible_get() and not obj.hide_render, name
        for row, expected in zip(obj.matrix_world, record["matrix"]):
            assert all(abs(x - y) < 0.001 for x, y in zip(row, expected)), name
print(f'Checked {len(report["buildings"])} unique placements in {master.name}')
