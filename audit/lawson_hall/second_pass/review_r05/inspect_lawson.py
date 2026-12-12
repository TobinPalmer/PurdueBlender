"""Reopen and sample the exact Lawson library in a fresh Blender process."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def identity(matrix):
    return all(abs(matrix[i][j] - float(i == j)) < 1e-6
               for i in range(4) for j in range(4))


def ray(scene, origin, direction, distance):
    hit, loc, normal, index, obj, _ = scene.ray_cast(
        bpy.context.evaluated_depsgraph_get(), Vector(origin), Vector(direction), distance=distance
    )
    if not hit:
        return None
    material = obj.data.polygons[index].material_index if 0 <= index < len(obj.data.polygons) else None
    return {
        "object": obj.name,
        "material": obj.data.materials[material].name if material is not None
                    and material < len(obj.data.materials) and obj.data.materials[material] else None,
        "hit": [round(v, 4) for v in loc],
        "normal": [round(v, 4) for v in normal],
    }


def scan_south(scene):
    scan = []
    for n in range(491):
        x = -15.6 + n * 0.04
        hit = ray(scene, (x, -47, 7.20), (0, 1, 0), 9.0)
        scan.append({"x": round(x, 2), "surface": hit})
    return scan


def floor_regions(scene):
    controls = {
        "commons_exposed": [(x, y) for x in (3.1, 6.3, 8.7, 11.4, 13.0)
                             for y in (-3.1, -5.7, -8.0, -11.0, -13.1, -15.7)],
        "gallery_edge": [(-0.2, y) for y in (-3, -6, -10, -13, -15)],
        "north_circulation": [(-1, 22), (-0.7, 28), (-0.5, 33), (8.7, 19), (8.7, 32)],
        "south_circulation": [(4.8, -29.4), (0.7, -29.3), (-3.4, -29.0), (-6.5, -29.0)],
        "NE_stair": [(x, y) for x in (9.7, 10.5, 11.3, 12.1, 12.9, 13.7)
                     for y in (36, 36.7, 37.4, 38.1, 38.8, 39.5, 40.2)],
        "SW_stair": [(x, y) for x in (-14.8, -14.1, -13.4, -12.7, -12.0, -11.3)
                     for y in (-27.3, -26.3, -25.3, -24.3, -23.3, -22.3, -21.3, -20.3)],
    }
    levels = (("L1", 1.08, 0.80), ("L2", 5.63, 1.0), ("L3", 10.21, 1.0))
    return {key: {level: [{"xy": [x, y], "surface": ray(scene, (x, y, z), (0, 0, -1), distance)}
                         for x, y in points] for level, z, distance in levels}
            for key, points in controls.items()}


def balcony_edge(scene):
    """Sample the L2 slab edge on the quiet Commons section north of the stair arc."""
    return [
        {"xy": [round(x, 3), y],
         "surface": ray(scene, (x, y, 5.62), (0, 0, -1), 0.6)}
        for y in (-3.5, -6.5, -9.0, -12.0, -14.5)
        for x in (0.5, 0.85, 1.05, 1.15, 1.25, 1.35, 1.45, 1.65, 2.1)
    ]


def commons_stair_route(scene):
    """Sample the two documented Commons flight centers and curved landing."""
    distance = 0.26
    treads = []
    for flight, x in (("lower", 2.5), ("upper", 4.6)):
        for index in range(12):
            y = -20.10 + (index + 0.5) * (3.2 / 12)
            floor = 0.90 + (index + 1) * 0.1875 if flight == "lower" else 5.40 - index * 0.1875
            treads.append({"flight": flight, "xyz": [x, round(y, 4), floor],
                           "surface": ray(scene, (x, y, floor + 0.06), (0, 0, -1), distance)})
    lower_entry = [ray(scene, (2.5, y, 1.05), (0, 0, -1), distance)
                   for y in (-20.57, -20.31, -20.16)]
    upper_arrival = [ray(scene, (4.6, y, 5.58), (0, 0, -1), distance)
                     for y in (-20.16, -20.33, -20.58)]
    landing = [ray(scene, (x, -16.74, 3.31), (0, 0, -1), distance)
               for x in (1.91, 2.50, 3.65, 4.6, 5.20)]
    return {"treads": treads, "lower_entry": lower_entry, "upper_arrival": upper_arrival,
            "turn_landing": landing}


def revised_routes(scene):
    """Use offset and cross-width samples to check all four enclosed stair stages."""
    cores = {
        "northeast": ((8.62, 35.87), (1, 0), (0, 1), 5.98, 4.31, 4.73),
        "southwest": ((-15.02, -27.63), (0, 1), (1, 0), 7.78, 4.11, 6.05),
    }
    cols = [(.14, .27, .39), (.61, .73, .86)]
    evidence = {}
    for name, (origin, travel, cross, depth, width, run) in cores.items():
        def xy(s, t):
            return tuple(origin[i] + travel[i] * s + cross[i] * width * t for i in range(2))
        treads, turns, entry_lines, flight_obstructions = [], [], [], []
        for bottom, top in ((.90, 5.40), (5.40, 10.0)):
            rise = (top - bottom) / 24
            for flight, cross_offsets in enumerate(cols):
                for index in range(12):
                    expected = (bottom + rise * (index + 1)) if flight == 0 else (top - rise * index)
                    along = (index + .68) * run / 12
                    for cross_offset in cross_offsets:
                        x, y = xy(along, cross_offset)
                        if index < 11:
                            for clearance in (.50, 1.05, 1.65, 1.90):
                                step = run / 12
                                delta = Vector((*[axis * step for axis in travel], rise if flight == 0 else -rise))
                                sightline = ray(scene, (x, y, expected + clearance), delta.normalized(), delta.length)
                                if sightline:
                                    flight_obstructions.append({"xyz": [x, y, expected], "clearance": clearance,
                                                                "flight": flight, "index": index, "hit": sightline})
                        treads.append({"xy": [x, y], "expected": expected,
                                       "surface": ray(scene, (x, y, expected + .065), (0, 0, -1), .16)})
                floor = bottom if flight == 0 else top
                for cross_offset in cross_offsets:
                    x, y = xy(-.32, cross_offset)
                    entry_lines.append({"xy": [x, y], "floor": floor,
                                        "support": ray(scene, (x, y, floor + .15), (0, 0, -1), .28),
                                        "waist_obstruction": ray(scene, (x, y, floor + 1.12), (*travel, 0), .58)})
            for along in (run + .18, depth - .18):
                for cross_offset in (.19, .47, .81):
                    x, y = xy(along, cross_offset)
                    expected = (bottom + top) / 2
                    turns.append({"xy": [x, y], "expected": expected,
                                  "surface": ray(scene, (x, y, expected + .07), (0, 0, -1), .16)})
        evidence[name] = {"treads": treads, "turns": turns, "entries": entry_lines,
                          "flight_obstruction_rays": flight_obstructions}
    return evidence


def furniture_support(scene):
    table_centers = ((6.50, -3.00), (6.85, -7.00), (6.95, -12.00), (8.25, -16.15),
                     (11.77, -4.85), (12.90, -9.28))
    return [{"xy": [x, y], "top": ray(scene, (x, y, 2.1), (0, 0, -1), 1.4),
             "pedestal_base": ray(scene, (x + .13, y, 1.12), (0, 0, -1), .3),
             "back_bottom": ray(scene, (x + 1.174, y, 1.42), (0, 0, 1), .22),
             "seat_top": ray(scene, (x + 1.174, y, 1.42), (0, 0, -1), .2),
             "nearby_floor": ray(scene, (x + .51, y + .13, 1.12), (0, 0, -1), .3)}
            for x, y in table_centers]


def inspect(out):
    scene = bpy.context.scene
    collection = bpy.data.collections["Asset_lawson_hall"]
    objects = list(collection.all_objects)
    root = bpy.data.objects["AssetRoot_lawson_hall"]
    render_meshes = [ob for ob in objects if ob.type == "MESH" and not ob.hide_render]
    bounds = [ob.matrix_world @ Vector(point) for ob in render_meshes for point in ob.bound_box]
    stair_meshes = {}
    for obj in render_meshes:
        if any(word in obj.name.lower() for word in ("stair", "landing", "tread", "flight", "slab")):
            stair_meshes[obj.name] = [[round(fn((obj.matrix_world @ Vector(p))[i] for p in obj.bound_box), 3)
                                        for i in range(3)] for fn in (min, max)]
    result = {
        "asset_sha256": hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
        "version": bpy.app.version_string,
        "save_version": list(bpy.data.version),
        "scene": scene.name,
        "collection": collection.name,
        "collection_linked": collection.name in scene.collection.children,
        "root_identity": identity(root.matrix_world),
        "object_types": Counter(ob.type for ob in objects),
        "packed_images": [im.name for im in bpy.data.images if im.packed_file],
        "external_images": [im.name for im in bpy.data.images if im.source == "FILE" and not im.packed_file],
        "external_libraries": [lib.filepath for lib in bpy.data.libraries],
        "materialless_meshes": [ob.name for ob in render_meshes if not any(ob.data.materials)],
        "bounds": [[round(fn(v[i] for v in bounds), 4) for i in range(3)] for fn in (min, max)],
        "stair_and_slab_object_bounds": stair_meshes,
        "floor_regions": floor_regions(scene),
        "commons_l2_edge": balcony_edge(scene),
        "commons_stair_route": commons_stair_route(scene),
        "enclosed_stair_routes": revised_routes(scene),
        "furniture_supports": furniture_support(scene),
        "south_openings": scan_south(scene),
    }
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    inspect(Path(sys.argv[sys.argv.index("--") + 1]))
