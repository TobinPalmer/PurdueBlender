"""Independently reopen the frozen Union Club Hotel revision in Blender."""
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

asset_id = "massing_union_club_hotel_0d22460"
expected, output, mode = sys.argv[sys.argv.index("--") + 1:]
asset_file = Path(bpy.data.filepath)
digest = hashlib.sha256(asset_file.read_bytes()).hexdigest()
assert digest == expected, digest
scene = bpy.context.scene
asset = bpy.data.collections["Asset_" + asset_id]
root = asset.all_objects["AssetRoot"]
assert scene.name == "Building_" + asset_id and root.matrix_world == Matrix.Identity(4)
members = {o.name for o in asset.all_objects}
assert members <= {o.name for o in scene.objects}
meshes = [o for o in asset.all_objects if o.type == "MESH"]
active = [o for o in meshes if not o.hide_render and o.visible_get()]
deps = bpy.context.evaluated_depsgraph_get()

def world_coords(obj):
    ev = obj.evaluated_get(deps)
    mesh = ev.to_mesh()
    try:
        return [ev.matrix_world @ v.co for v in mesh.vertices]
    finally:
        ev.to_mesh_clear()

surface_data = {o.name: world_coords(o) for o in active}
points = [v for values in surface_data.values() for v in values]
bounds = [[round(min(v[i] for v in points), 5), round(max(v[i] for v in points), 5)] for i in range(3)]
exterior_data = {name: coords for name, coords in surface_data.items() if name.startswith("UCH_") and coords}
exterior_points = [v for coords in exterior_data.values() for v in coords]
exterior_bounds = [[round(min(v[i] for v in exterior_points), 5), round(max(v[i] for v in exterior_points), 5)] for i in range(3)]
foot = asset.all_objects["Union Club Hotel"]
structural_ring = sorted(tuple(round(q, 6) for q in v) for v in world_coords(foot))
ring_digest = hashlib.sha256(repr(structural_ring).encode()).hexdigest()
unpacked_images = [im.filepath for im in bpy.data.images if im.source == "FILE" and not im.packed_file]
links = [lib.filepath for lib in bpy.data.libraries]
empty_meshes = [o.name for o in active if not surface_data[o.name] or not o.data.polygons]
no_materials = [o.name for o in active if not o.data.materials or any(slot is None for slot in o.data.materials)]
manifest_missing_parents = [o.name for o in asset.all_objects if o != root and o.parent != root]
assert not links and not unpacked_images and not no_materials, (links, unpacked_images, no_materials)
if mode == "candidate":
    assert not empty_meshes, empty_meshes
    assert asset.get("PMUC revision") in {"R05","R06"}
assert bpy.app.version[:2] == (5, 3)

offset = Vector((235.802, -284.826, 0))
active_names = {o.name for o in active}
structural_slabs = {o.name for o in active
                    if "structural floor" in o.name or "finish" in o.name and o.name.startswith("L")}
def ray(local, ray_direction=(0, 0, -1), distance=15, allowed=None):
    origin = Vector(local) + offset
    direction = Vector(ray_direction).normalized()
    for _ in range(110):
        hit, pos, _, _, obj, _ = scene.ray_cast(deps, origin, direction, distance=distance)
        if not hit:
            return None
        if obj.name in active_names and (allowed is None or obj.name in allowed):
            return {"object": obj.name, "local_hit_m": [round(v, 4) for v in pos - offset]}
        distance -= (origin - pos).length + .002
        if distance <= 0:
            return None
        origin = pos + .002 * direction
    raise RuntimeError("Exhausted independent ray samples")

def ray_to(start, end, allowed=None):
    difference = Vector(end) - Vector(start)
    return ray(start, difference, difference.length, allowed)

points = {
    "vestibule_to_entry": ((31.0, 14.41, 1.55), (28.7, 14.41, 1.55)),
    "entry_to_lobby": ((23.55, 14.4, 1.55), (20.40, 14.4, 1.55)),
    "bridge_south_end": ((12.55, 10.2, 5.20), (12.55, 8.75, 5.20)),
    "bridge_north_end": ((12.55, 19.2, 5.20), (12.55, 21.3, 5.20)),
    "mid_wing_connection": ((21.7, 75.8, 5.20), (21.7, 77.72, 5.20)),
    "north_wing_connection": ((14.5, 81.20, 5.20), (16.0, 81.20, 5.20)),
    "entry_vault_clearance": ((27.52, 20.12, 5.62), (27.52, 20.12, 3.1)),
    "west_atrium_vision_glass": ((4.88, 16.12, 2.16), (5.88, 16.12, 2.16)),
    "bay_suite_east_window": ((32.73, 44.18, 1.61), (31.0, 44.18, 1.61)),
    "grand_south_ascending_route": ((17.62, 9.66, 1.68), (17.62, 4.86, 4.00)),
    "grand_south_upper_landing": ((17.62, 4.88, 4.00), (17.62, 1.20, 4.00)),
    "builder_bar_view": ((8.51,19.46,1.67),(8.64,22.61,1.50)),
    "bar_inside_view": ((8.45,20.62,1.65),(8.58,22.90,1.54)),
    "west_atrium_glass_void": ((7.35, 17.53, 6.24), (7.35, 17.53, 3.05)),
    "east_atrium_void": ((17.16, 14.60, 6.24), (17.16, 14.60, 3.05)),
}
route_samples = {name: {"start": a, "end": b, "hit": ray_to(a, b)} for name, (a,b) in points.items()}
grand_stair = []
for riser in range(14):
    y = 9.80 - (riser + .5) * 5 / 14
    expected_z = .05 + (riser + 1) * 2.50 / 14
    for x in (16.50, 18.52):
        hit = ray((x, y, expected_z + .14), distance=.23)
        headroom = ray((x, y, expected_z + .10), (0, 0, 1), 1.90)
        grand_stair.append({"step": riser + 1, "x": x, "y": y, "target_z": expected_z,
                            "tread_hit": hit, "headroom_hit": headroom})
corridor_floor_samples = {}
for n, level in enumerate((.05, 3.65, 6.85, 9.95, 13.05), 1):
    blocks = {"north_west_gallery": [(6.8, y) for y in (83.8, 92.5, 103.2)],
              "north_cross_gallery": [(x, 111.8) for x in (9.2, 22.0, 30.6)],
              "north_east_stair_approach": [(33.4, 109.5)]}
    if n <= 3:
        blocks.update({"south_gallery": [(12.65,y) for y in (25.5,35.4,41.0,43.0)],
                       "middle_gallery": [(21.74,y) for y in (45.5,57.5,76.5)],
                       "connector": [(21.7,77.6),(20.3,80.22),(15.73,81.22)]})
    corridor_floor_samples[f"L{n:02d}"] = {block: [{"xy_m": (x,y),
        "result": ray((x,y,level+.26),distance=.39,allowed=structural_slabs)}
        for x,y in locs] for block,locs in blocks.items()}

direct_mesh_fingerprints = {}
for obj in asset.objects:
    if obj.type != "MESH" or obj.name not in surface_data:
        continue
    evaluated = obj.evaluated_get(deps)
    mesh = evaluated.to_mesh()
    try:
        positions = [tuple(round(c,6) for c in v) for v in surface_data[obj.name]]
        faces = [(tuple(p.vertices),p.material_index) for p in mesh.polygons]
        materials = [slot.material.name for slot in evaluated.material_slots]
        direct_mesh_fingerprints[obj.name] = hashlib.sha256(repr((positions,faces,materials)).encode()).hexdigest()
    finally:
        evaluated.to_mesh_clear()
canted = "UCH_CantedBay_Walls"
out = {"asset_sha256": digest, "blender": bpy.app.version_string, "scene": scene.name, "collection": asset.name,
       "root": root.name, "root_is_identity": True, "all_asset_objects": len(asset.all_objects),
       "active_meshes": len(active), "empty_active_meshes": empty_meshes, "unpacked_external_images": unpacked_images,
       "linked_libraries": links, "missing_materials": no_materials,
       "objects_without_direct_root_parent": manifest_missing_parents, "active_vertex_bounds_m": bounds,
       "standing_shell_bounds_m": exterior_bounds, "footprint_vertex_count": len(structural_ring),
       "footprint_world_vertex_digest": ring_digest, "canted_bay_evaluated_vertices": len(surface_data.get(canted, [])),
       "canted_bay_polygons": len(asset.all_objects[canted].data.polygons),
       "interior_model_room_stamp_count": asset.get("Guest room typologies modeled"),
       "direct_mesh_fingerprints":direct_mesh_fingerprints, "route_and_atrium_samples": route_samples, "grand_stair_samples": grand_stair,
       "corridor_floor_spot_samples": corridor_floor_samples,
       "asset_collection_counts": {c.name: len(c.all_objects) for c in asset.children}}
Path(output).write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
print(f"Opened {scene.name}: {len(active)} active meshes; {digest}; {bounds}")
