"""Fresh file route and opening checks for the Hicks r04 builder."""
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

scene = bpy.data.scenes["Building_hicks_library"]
bpy.context.window.scene = scene
dg = bpy.context.evaluated_depsgraph_get()
asset = bpy.data.collections["Asset_hicks_library"]
root = bpy.data.objects["AssetRoot_hicks_library"]
angle = math.radians(.38)


def point(x, y, z):
    return Vector((.025 + math.cos(angle)*(x - .025) - math.sin(angle)*(y + .60),
                   -.60 + math.sin(angle)*(x - .025) + math.cos(angle)*(y + .60), z))


def ray(x, y, z, upward, distance):
    hit, loc, _, _, obj, _ = scene.ray_cast(dg, point(x, y, z),
                                               Vector((0, 0, 1 if upward else -1)), distance=distance)
    return (obj.name, round(loc.z, 4)) if hit else (None, None)


z1, zg = .03, -5.304
zmid = (z1 + zg) / 2
flight_report = {}
below = 0
for face, inner, bend in (("west", -2.10, -6.79), ("east", 2.05, 6.72)):
    for tier, start, end, y0, y1, low, high in (
        ("lower", inner, bend, 1.74, 3.44, zg, zmid),
        ("upper", bend, inner, 3.62, 5.47, zmid, z1),
    ):
        misses, obstructions = [], []
        for step in range(14):
            x = start + (end-start)*(step + .5)/14
            z = low + (high-low)*(step+1)/15
            for y in (y0 + .25, (y0 + y1)/2, y1 - .25):
                floor = ray(x, y, z + .14, False, .21)
                above = ray(x, y, z + .08, True, 1.95)
                if floor[0] != "HIKS_R04_Four_Switchback_Flights" or abs(floor[1] - z) > .002:
                    misses.append([step+1, y, floor])
                if above[0]:
                    obstructions.append([step+1, y, above])
                below += 1
        flight_report[face + "_" + tier] = {"stations": 42, "tread_failures": misses, "headroom_hits": obstructions}

bridge = [ray(x, y, .2, False, .25) for x in (-1.6, 0, 1.6) for y in (.45, 1.0, 3.5, 5.40)]
landings = {f"{x}:{y}": ray(x, y, zmid + .15, False, .18) for x in (-8.15, 8.15) for y in (2.1, 3.5, 4.9)}
ground = [ray(x, y, -5.1, False, .28) for x in (-1.8, 0, 1.8) for y in (-1.3, .2, 1.8, 4.0)]
exterior_frame = bpy.data.objects["HIKS_SP_Storefront_Frames"]
r = exterior_frame.matrix_world
ys = set()
for v in exterior_frame.data.vertices:
    wx, wy, wz = r @ v.co
    x = .025 + math.cos(angle)*(wx - .025) + math.sin(angle)*(wy + .60)
    y = -.60 - math.sin(angle)*(wx - .025) + math.cos(angle)*(wy + .60)
    if 12.29 <= x <= 12.47 and .1 <= y < 4.70:
        ys.add(round(y, 4))

shoulders = [{"x": x, "y": y, "hit": ray(x, y, -5.1, False, .28)}
             for x in (-3.16, -2.85, -2.55, 2.55, 2.85, 3.16)
             for y in (-1.38, -.75, .05, .65)]
slab = bpy.data.objects["HIKS_FloorSlab_Ground_Subterranean"]
sill_edges = set()
for v in exterior_frame.data.vertices:
    wx, wy, wz = r @ v.co
    x = .025 + math.cos(angle)*(wx - .025) + math.sin(angle)*(wy + .60)
    y = -.60 - math.sin(angle)*(wx - .025) + math.cos(angle)*(wy + .60)
    if 12.26 < x < 12.50 and 0.1 < y < 4.7 and .10 < wz < .80:
        sill_edges.add(round(wz, 3))
columns = bpy.data.objects["HIKS_Subterranean_Concrete_Columns"]
under_stair_col_vertices_over_ground = 0
for v in columns.data.vertices:
    wx, wy, wz = columns.matrix_world @ v.co
    x = .025 + math.cos(angle)*(wx - .025) + math.sin(angle)*(wy + .60)
    y = -.60 - math.sin(angle)*(wx - .025) + math.cos(angle)*(wy + .60)
    if -8.42 < x < 8.35 and 1.55 < y < 5.5 and wz > -5.304:
        under_stair_col_vertices_over_ground += 1
checked = {
    "asset_sha256": hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
    "blender": bpy.app.version_string,
    "object_count": len(asset.all_objects),
    "asset_members_without_root_parent": [o.name for o in asset.all_objects if o != root and o.parent != root],
    "legacy_spiral_absent": "HIKS_Central_Spiral_Staircase" not in bpy.data.objects,
    "east_fixed_mullion_edge_coordinates_m": sorted(ys),
    "east_fixed_bay_nominal_width_m": round(4.755/4, 4),
    "old_fascia_object_absent": "HIKS_SP_Recess_Fascia_Soffit" not in bpy.data.objects,
    "maximum_stair_riser_m": round((z1-zg)/30, 4),
    "flight_station_count": below,
    "flights": flight_report,
    "ground_shoulder_hits": shoulders,
    "ground_shoulder_failures": sum(hit["hit"][0] != slab.name for hit in shoulders),
    "east_fixed_sill_edges_z_m": sorted(sill_edges),
    "column_vertices_above_ground_in_stair_zone": under_stair_col_vertices_over_ground,
    "bridge_floor_hits": bridge,
    "intermediate_landing_hits": landings,
    "ground_vestibule_hits": ground,
}
Path(sys.argv[sys.argv.index("--")+1]).write_text(json.dumps(checked, indent=2) + "\n", encoding="utf-8")
print(json.dumps(checked, indent=2))
