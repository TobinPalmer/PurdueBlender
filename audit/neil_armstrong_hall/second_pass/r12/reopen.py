"""Check modular Armstrong Hall revision after a fresh Blender open."""
import hashlib
import json
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

asset = Path(bpy.data.filepath)
scene = bpy.data.scenes["Building_neil_armstrong_hall"]
collection = bpy.data.collections["Asset_neil_armstrong_hall"]
root = bpy.data.objects["AssetRoot_neil_armstrong_hall"]
assert root.matrix_world == Matrix.Identity(4)
deps = bpy.context.evaluated_depsgraph_get()
meshes = [o.evaluated_get(deps) for o in collection.all_objects if o.type == "MESH"]
corners = [o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box]
bounds = [[round(min(v[i] for v in corners), 3), round(max(v[i] for v in corners), 3)] for i in range(3)]
assert bounds == [[-93.808, 89.695], [-42.32, 21.632], [-0.1, 22.911]], bounds
assert not bpy.data.libraries
external = [i.filepath for i in bpy.data.images if i.source == "FILE" and not i.packed_file]
assert not external
bare = [o.name for o in meshes if not o.data.materials]
assert not bare
assert bpy.data.objects["ARMS_Apollo_HeatShield"].hide_render
assert all(o.hide_render for o in collection.all_objects
           if o.name.startswith(("ARMS_Compass_Radial_", "ARMS_Terrazzo_Inlay_Ring_")))

# Pixels which hit the projecting partition in the r11 comparison now reach
# the exterior brick. The supported architectural pier is still in view.
loc = Vector((-105, -50, 5))
rotation = (Vector((-68, -15, 10)) - loc).to_track_quat("-Z", "Y")
screen_probes = {}
for x, y in [(284, 400), (284, 443), (284, 492), (316, 480)]:
    d = Vector(((x / 1200 - 0.5) * 36 / 35, (0.5 - y / 750) * 36 / 35 * 750 / 1200, -1))
    ok, _, _, _, obj, _ = scene.ray_cast(deps, loc, rotation @ d.normalized())
    assert ok and obj.name.startswith("ARMS_SP_SW_Wing"), (x, y, getattr(obj, "name", None))
    screen_probes[f"{x},{y}"] = obj.name
p = Path(sys.argv[sys.argv.index("--") + 1])
result = {
    "asset_path": "modular/buildings/neil_armstrong_hall.blend",
    "asset_sha256": hashlib.sha256(asset.read_bytes()).hexdigest(),
    "version": bpy.app.version_string,
    "scene": scene.name,
    "collection": collection.name,
    "root": root.name,
    "root_is_identity": True,
    "bounds_m": bounds,
    "mesh_count": len(meshes),
    "object_count": len(collection.all_objects),
    "external_images": external,
    "materialless_meshes": bare,
    "southwest_view_probe": screen_probes,
}
p.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
