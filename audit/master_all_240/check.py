"""Run with Blender 5.3.1 in background on the saved master, from the repo root."""
import hashlib
import json
from pathlib import Path

import bpy
from mathutils import Matrix

root = Path(bpy.data.filepath).parent
scene = bpy.context.scene
report = json.loads((Path(__file__).parent / "results.json").read_text(encoding="utf8"))
manifest = json.loads((root / "modular/manifest.json").read_text(encoding="utf8"))
assets = {a["file"]: a for a in manifest["assets"]}
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == report["master_sha256"]
libraries = list(bpy.data.libraries)
assert len(libraries) == report["library_count"]
for lib in libraries:
    assert lib.filepath.startswith("//") and not lib.is_missing, lib.filepath
    assert Path(bpy.path.abspath(lib.filepath)).exists(), lib.filepath
assert len({r["asset"] for r in report["buildings"]}) == 240
markers = [o for o in scene.objects if o.instance_collection]
assert sum(o.name.startswith("SiteModule_") for o in markers) == 18
assert sum(o.name.startswith("Placement_") for o in markers) == 121
assert scene.collection.children.get("MasterOverride_NorthwesternParkingGarage_PGSC")
for marker in markers:
    if marker.name.startswith("SiteModule_"):
        assert marker.matrix_world == Matrix.Identity(4), marker.name
        assert marker.instance_collection.instance_offset.length < .00025, marker.name
        assert not marker.hide_render and marker.visible_get(), marker.name
    if marker.get("master_mesh_override"):
        obj = marker.instance_collection.objects[marker["master_mesh_override"]]
        assert obj.library is None and obj.data.library is None, obj.name
for r in report["buildings"]:
    path = root / r["asset"]
    a = assets[r["asset"].removeprefix("modular/")]
    with path.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == r["sha256"], path
    name = a.get("master_collection", a["collection"])
    instances = [o for o in markers if o.instance_collection.name == name]
    direct = scene.collection.children.get(name)
    assert len(instances) + int(direct is not None) == 1, name
    if a["kind"] == "detailed":
        marker, = instances
        assert marker.name == "Placement_" + a["id"] and marker.visible_get(), name
        assert not marker.hide_render and marker.instance_type == "COLLECTION", name
        col = marker.instance_collection
        expected = Matrix.Translation((*a["placement_origin_xy_m"], a.get("placement_origin_z_m", 0)))
        assert max(abs(v) for row in (marker.matrix_world - expected) for v in row) < .00025, name
        assert col.instance_offset.length < .00025, name
    else:
        col = direct
    assert not col.hide_render and not col.hide_viewport, name
    assert len(col.all_objects) == r["object_count"], name
    owners = {o.library for o in col.all_objects if o.library}
    assert any(Path(bpy.path.abspath(lib.filepath)).resolve() == path.resolve() for lib in owners), name
for pad in manifest["master_terrain_pads"]:
    if "object" in pad:
        obj = scene.objects[pad["object"]]
        top = max(obj.data.polygons, key=lambda face: face.center.z)
        points = [obj.matrix_world @ obj.data.vertices[i].co for i in top.vertices]
        assert all(abs(p.z - pad["subgrade_z_m"]) < .0001 for p in points)
        bounds = [fn(p[i] for p in points) for fn in (min, max) for i in (0, 1)]
        assert max(abs(a - b) for a, b in zip(bounds, pad["bounds_xy_m"])) < .001
        if "outline_xy_m" in pad:
            assert len(points) == len(pad["outline_xy_m"])
            for point, expected in zip(points, pad["outline_xy_m"]):
                assert all(abs(point[i] - expected[i]) < .001 for i in (0, 1))
for a in manifest["assets"]:
    if a.get("retired_in_master_audit") == "master_all_240":
        assert not scene.collection.children.get(a["collection"])
print("PASS: all 240 building paths, hashes, collections, placements, site links and pads")
