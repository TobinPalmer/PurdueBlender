"""Independently reopen the frozen Knoy Hall asset and ray-sample its built opening strips."""
from collections import Counter
import hashlib
import json
import sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:]
sys.path.insert(0, args[0])
import build_knoy_hall_geometry_r03 as geometry

source = Path(bpy.data.filepath)
collection = bpy.data.collections["Asset_knoy_hall"]
scene = bpy.context.scene
meshes = [o for o in collection.all_objects if o.type == "MESH"]
root = next(o for o in collection.objects if o.type == "EMPTY" and o.parent is None)
deps = bpy.context.evaluated_depsgraph_get()
verts = {o.name: [o.matrix_world @ v.co for v in o.data.vertices] for o in meshes}
bounds = [[min(v[i] for points in verts.values() for v in points),
           max(v[i] for points in verts.values() for v in points)] for i in range(3)]

def hits(face, marks, heights, start=-3.0, distance=8.0):
    na, nb = geometry.FACE_LINES[face]
    a, b = (Vector((*geometry.P[n], 0.0)) for n in (na, nb))
    direction = (b - a).normalized()
    inward = Vector((direction.y, -direction.x, 0))
    rows = []
    for u, z in zip(marks, heights):
        point = a + u * direction + start * inward + Vector((0, 0, z))
        ok, loc, _, _, ob, _ = scene.ray_cast(deps, point, inward, distance=distance)
        rows.append({"u_m": round(u, 3), "z_m": round(z, 3), "hit": ob.name if ok else None,
                     "inward_depth_m": round((loc - a).dot(inward), 3) if ok else None})
    return rows

schedule = {}
for part in geometry.openings():
    if part["kind"] != "strip":
        continue
    face, level, n = part["face"], part["k"], part["n"]
    left, right = part["u0"], part["u1"]
    width = (right - left) / n
    z = (part["z0"] + part["z1"]) / 2
    center = hits(face, [left + width*(index + 0.5) for index in range(n)], [z]*n)
    seams = hits(face, [left + width*index for index in range(1,n)], [z]*(n-1))
    schedule.setdefault(face, []).append(dict(level=level, center_sample_count=n, nominal_pitch_m=round(width,3),
                                               center_hits=Counter(row["hit"] or "no hit" for row in center),
                                               seam_hits=Counter(row["hit"] or "no hit" for row in seams)))
blank_checks = {
    "southwest_lower_L2": hits("W3", [4.0, 12.0, 20.0, 28.0], [6.6]*4),
    "north_east_stair_NE14": hits("NE14", [2.0, 4.0, 6.0]*4, [2.0]*3+[6.5]*3+[11.0]*3+[15.4]*3),
    "west_blank_core_L2": hits("W_3_4", [2.0, 5.0, 7.0], [6.6]*3),
}
portal_checks = {
    "east": hits("ENT", [6.5, 7.25, 8.0, 8.75, 9.5, 10.25], [2.7]*6),
    "west": hits("W_N", [8.1, 8.7, 9.35, 10.0, 10.7], [1.7]*5),
}
raw = {
    "asset_path": "modular/buildings/knoy_hall.blend",
    "asset_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    "blender_version": bpy.app.version_string,
    "file_version": list(bpy.data.version),
    "scene": scene.name, "collection": collection.name, "object_count": len(collection.all_objects),
    "mesh_count": len(meshes),
    "scene_contains_export": collection in scene.collection.children_recursive,
    "unassigned_material_slots": [o.name for o in meshes if not o.material_slots and o.data.polygons],
    "saved_lights": [o.name for o in collection.all_objects if o.type == "LIGHT"],
    "lab114_old_door_objects": [o.name for o in collection.all_objects if o.name in {"KNOY_Illustrative_Door_11", "KNOY_Illustrative_Door_12"}],
    "saved_light_count": sum(o.type == "LIGHT" for o in collection.all_objects),
    "specialty_lab_feature_names": sorted(o.name for o in collection.all_objects if any(
        key in o.name.lower() for key in ("printer", "chroma", "cyclorama", "maker", "hydraulic", "tensile", "previzion"))),
    "root": root.name, "root_is_identity": root.matrix_world == Matrix.Identity(4),
    "main_collection_parenting": all(o.parent is root for o in meshes),
    "linked_libraries": [l.filepath for l in bpy.data.libraries],
    "unpacked_file_images": [i.filepath for i in bpy.data.images if i.source == "FILE" and not i.packed_file],
    "world_bounds": [[round(c,4) for c in row] for row in bounds],
    "below_grade_meshes": {n: round(min(v.z for v in points), 4) for n,points in verts.items()
                            if points and min(v.z for v in points) < -0.001},
    "opening_schedule_checks": schedule, "blank_checks": blank_checks, "portal_checks": portal_checks,
    "interesting_objects": sorted(n for n in verts if any(word in n.lower()
                                  for word in ("footprint", "solar", "pven", "roof", "stair", "lobby", "elevator"))),
}
if len(args) > 2:
    reference_wire = "KNOY_Footprint_Reference_Wire"
    candidate = [tuple(point) for point in verts[reference_wire]]
    bpy.ops.wm.open_mainfile(filepath=args[2])
    wire = bpy.data.objects[reference_wire]
    original = [tuple(wire.matrix_world @ vertex.co) for vertex in wire.data.vertices]
    raw["unchanged_reference_wire"] = candidate == original
    raw["reference_wire_vertices"] = len(original)
    raw["comparison_base_sha256"] = hashlib.sha256(Path(args[2]).read_bytes()).hexdigest()
Path(args[1]).write_text(json.dumps(raw,indent=2)+"\n")
