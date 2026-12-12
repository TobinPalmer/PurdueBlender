"""Compare the exact saved r06 and r07 Lambertus Hall mesh geometry."""

import hashlib
import json
from pathlib import Path
import sys

import bpy
from mathutils.bvhtree import BVHTree

arguments = sys.argv[sys.argv.index("--") + 1 :]
baseline_path, candidate_path, output_path = map(Path, arguments)


def mesh_data(obj, mesh):
    verts = [tuple(obj.matrix_world @ vertex.co) for vertex in mesh.vertices]
    faces = [tuple(polygon.vertices) for polygon in mesh.polygons]
    return verts, faces


def mesh_summary(obj, mesh):
    verts, faces = mesh_data(obj, mesh)
    data = {
        "vertices": [[round(value, 6) for value in point] for point in verts],
        "faces": faces,
    }
    return hashlib.sha256(json.dumps(data, separators=(",", ":")).encode()).hexdigest()


def read_asset(path):
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()))
    collection = bpy.data.collections["Asset_lambertus_hall"]
    depsgraph = bpy.context.evaluated_depsgraph_get()
    meshes = {}
    for obj in collection.all_objects:
        if obj.type != "MESH":
            continue
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        try:
            meshes[obj.name] = {
                "raw": mesh_summary(obj, obj.data),
                "evaluated": mesh_summary(evaluated, mesh),
                "materials": [
                    material.name if material else None
                    for material in obj.data.materials
                ],
            }
        finally:
            evaluated.to_mesh_clear()
    return digest, meshes


baseline_sha, baseline = read_asset(baseline_path)
candidate_sha, candidate = read_asset(candidate_path)
assert (
    baseline_sha == "3670518ac2beec4b62dda4c8a6470a1eeb6434546e175333677ebc90a606fe30"
)
assert (
    candidate_sha == "8ca98ad1bf8d2ee2c8aa38497a43d2869b921c6b20f61d00485a099fbe47e1c6"
)
shared = baseline.keys() & candidate.keys()


def tree(obj):
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    try:
        verts, faces = mesh_data(evaluated, mesh)
        return BVHTree.FromPolygons(verts, faces)
    finally:
        evaluated.to_mesh_clear()


collection = bpy.data.collections["Asset_lambertus_hall"]
deck = collection.objects["High-bay | exposed deck ribs"]
deck_tree = tree(deck)
contacts = {}
for obj in collection.all_objects:
    name = obj.name.lower()
    if obj.type == "MESH" and obj != deck and ("high-bay" in name or "pendant" in name):
        hits = deck_tree.overlap(tree(obj))
        if hits:
            contacts[obj.name] = len(hits)

report = {
    "blender": bpy.app.version_string,
    "r06_sha256": baseline_sha,
    "r07_sha256": candidate_sha,
    "added_meshes": sorted(candidate.keys() - baseline.keys()),
    "removed_meshes": sorted(baseline.keys() - candidate.keys()),
    "changed_raw_mesh_geometry": sorted(
        name for name in shared if baseline[name]["raw"] != candidate[name]["raw"]
    ),
    "changed_evaluated_mesh_geometry": sorted(
        name
        for name in shared
        if baseline[name]["evaluated"] != candidate[name]["evaluated"]
    ),
    "changed_material_slots": sorted(
        name
        for name in shared
        if baseline[name]["materials"] != candidate[name]["materials"]
    ),
    "deck_surface_overlap_pairs": contacts,
    "limits": "Mesh signatures use world-space vertices rounded to six decimals and polygon indices. Material values, shader nodes and lighting are outside the comparison. Surface contacts indicate intersecting faces among tested objects. They do not establish design intent or exclude complete containment.",
}
output_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
