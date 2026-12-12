"""Independently verify the hashed Railway r03 Blender file."""
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

asset = Path(bpy.data.filepath)
scene = bpy.context.scene
assert scene.name == "Building_american_railway_building"
collection = bpy.data.collections["Asset_american_railway_building"]
root = collection.objects["AssetRoot"]
assert root.matrix_world == Matrix.Identity(4)
assert not bpy.data.libraries
archive = collection.children["RAIL_r02_archived_illustrative_interior"]
assert archive.hide_viewport and archive.hide_render and all(o.hide_render for o in archive.all_objects)
expected = "251a77eeff4cdc24998bf82407be5add852a080e6f7bdf20cc519907b9c65ab6"
digest = hashlib.sha256(asset.read_bytes()).hexdigest()
assert digest == expected
deps = bpy.context.evaluated_depsgraph_get()
visible_mesh = [o for o in collection.all_objects if o.type == "MESH" and o.visible_get() and not o.hide_render]
vertices = [o.matrix_world @ vertex.co for o in visible_mesh for vertex in o.data.vertices]
bounds = [[round(min(p[i] for p in vertices), 4), round(max(p[i] for p in vertices), 4)] for i in range(3)]
assert bounds == [[-9.9487, 11.4472], [-9.1693, 9.8981], [0.0, 9.66]], bounds
materialless = [o.name for o in visible_mesh if not o.data.materials]
external_images = [i.filepath for i in bpy.data.images if i.source == "FILE" and not i.packed_file]
assert not materialless and not external_images

theta = math.radians(39.3718)
u = Vector((math.cos(theta), math.sin(theta), 0))
v = Vector((-u.y, u.x, 0))
origin = Vector((-0.4781, -0.6579, 0))

def point(x, y, z):
    return origin + u * (x - 15.8547 / 2) + v * (y - 8.2821 / 2) + Vector((0, 0, z))

def project(x, y, z, direction, distance):
    ok, p, _, _, obj, _ = scene.ray_cast(deps, point(x, y, z), Vector((0, 0, direction)), distance=distance)
    return {"x": round(x, 4), "y": y, "hit": obj.name if ok else None, "z": round(p.z, 4) if ok else None}

floor = {
    "ground": [project(x, y, 0.35, -1, 0.34) for x, y in ((0.7, 4.18), (2.9, 4.18), (6.3, 4.1), (8.1, 3.75), (11.7, 3.5))],
    "upper": [project(x, y, 3.1, -1, 0.30) for x, y in ((1.2, 2.0), (3.98, 7.21), (4.45, 6.6), (9.35, 6.5), (12.75, 1.02))],
}
for key, datum in (("ground", 0.08), ("upper", 2.84)):
    assert all(row["z"] is not None and abs(row["z"] - datum) < 0.018 for row in floor[key]), (key, floor[key])

stairs = []
for number in range(16):
    lower = number < 8
    x = 3.55 - (number + .5) * (3.55 - 1.45) / 8 if lower else 1.45 + (number - 7.5) * (3.75 - 1.45) / 8
    y = 5.64 if lower else 7.15
    true_z = 0.08 + (number + 1) * 0.1725
    tread = project(x, y, true_z + 0.09, -1, 0.19)
    overhead = project(x, y, true_z + 0.025, +1, 3.70)
    assert tread["z"] is not None and abs(tread["z"] - true_z) < 0.015, (number, tread)
    stairs.append({
        "step": number + 1,
        "tread": tread,
        "ceiling_hit": overhead["hit"],
        "ceiling_clearance_m": round(overhead["z"] - tread["z"], 3) if overhead["z"] is not None else None,
    })

stair_landings = {
    "ground_entry": [project(x, 5.7, .23, -1, .20) for x in (3.58, 3.68, 3.78)],
    "turn": [project(1.08, y, 1.62, -1, .30) for y in (5.68, 6.46, 7.17)],
    "upper_exit": [project(x, 7.15, 3.07, -1, .25) for x in (3.76, 3.89, 4.05)],
}
for name, datum in (("ground_entry", .08), ("turn", 1.46), ("upper_exit", 2.84)):
    assert all(row["z"] is not None and abs(row["z"] - datum) < .018 for row in stair_landings[name]), (name, stair_landings[name])

out = Path(sys.argv[sys.argv.index("--") + 1])
data = {
    "asset_sha256": digest,
    "version": bpy.app.version_string,
    "scene": scene.name,
    "collection": collection.name,
    "root_is_identity": True,
    "visible_mesh_count": len(visible_mesh),
    "archive_hidden_in_viewport_and_render": True,
    "archived_objects": len(archive.all_objects),
    "evaluated_bounds_m": bounds,
    "linked_libraries": [],
    "external_images": external_images,
    "materialless_visible_meshes": materialless,
    "floor_probes": floor,
    "stair_landing_probes": stair_landings,
    "overhead_probe_distance_m_above_tread": 3.725,
    "stair_treads_and_headroom_probe": stairs,
}
out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
