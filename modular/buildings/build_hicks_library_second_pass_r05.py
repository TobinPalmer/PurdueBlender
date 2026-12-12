"""Apply the documented East sill and clear the stair wells in the exact Hicks r04."""
import hashlib
import json
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_hicks_library_second_pass_r04 as r04

SOURCE_SHA = "632112f0b9d6f914b7e8ebeba76d799e8f4c0f869e7a9285423060ca438c4dce"
COLUMN = "HIKS_Subterranean_Concrete_Columns"


def footprint_local(v):
    origin = Vector((r04.geo.CX, r04.geo.CY, 0))
    return Matrix.Rotation(-r04.geo.TH, 3, "Z") @ (v - origin) + origin


def trim_legacy_columns(log):
    support = bpy.data.objects[COLUMN]
    bm = bmesh.new()
    bm.from_mesh(support.data)
    remaining = set(bm.verts)
    local_to_world = support.matrix_world
    world_to_local = local_to_world.inverted()
    while remaining:
        to_visit = [remaining.pop()]
        component = []
        while to_visit:
            vertex = to_visit.pop()
            component.append(vertex)
            for edge in vertex.link_edges:
                neighbor = edge.other_vert(vertex)
                if neighbor in remaining:
                    remaining.remove(neighbor)
                    to_visit.append(neighbor)
        outline = [footprint_local(local_to_world @ v.co) for v in component]
        x = sum(v.x for v in outline) / len(outline)
        y = sum(v.y for v in outline) / len(outline)
        if -8.58 < x < 8.52 and 1.60 < y < 5.60:
            for v in component:
                world = local_to_world @ v.co
                world.z = min(world.z, -5.59)
                v.co = world_to_local @ world
            log["columns_truncated_at_ground_slab"].append([round(x, 3), round(y, 3), -5.59])
    rim = [edge for edge in bm.edges if edge.is_boundary]
    bmesh.ops.holes_fill(bm, edges=rim, sides=8)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(support.data)
    bm.free()
    support.data.update()


def close_ground_slab(log):
    """Reuse the exact inherited perimeter, with one continuous Ground slab."""
    obj = bpy.data.objects["HIKS_FloorSlab_Ground_Subterranean"]
    old = obj.data
    top_vertices = {v.index for v in old.vertices if abs(v.co.z - r04.GROUND) < .01}
    walls = {}
    for poly in old.polygons:
        top_edge = [i for i in poly.vertices if i in top_vertices]
        if len(top_edge) != 2 or len(top_edge) == len(poly.vertices):
            continue
        a, b = top_edge
        walls.setdefault(a, set()).add(b)
        walls.setdefault(b, set()).add(a)
    rings = []
    visited = set()
    for start in sorted(walls):
        if start in visited:
            continue
        indices = []
        previous, current = None, start
        while current not in visited:
            indices.append(current)
            visited.add(current)
            neighbors = walls[current] - {previous}
            if not neighbors:
                raise RuntimeError("A legacy Ground slab perimeter loop is open.")
            previous, current = current, min(neighbors)
        if current != start:
            raise RuntimeError("Unexpected branching in a Ground slab perimeter loop.")
        rings.append([old.vertices[i].co.copy() for i in indices])
    ring = max(rings, key=lambda points: abs(r04.geo.newell(points).z))
    count = len(ring)
    if r04.geo.newell(ring).z < 0:
        ring.reverse()
    base = [(p.x, p.y, r04.GROUND - .35) for p in ring]
    top = [(p.x, p.y, r04.GROUND) for p in ring]
    walls = [(i, (i+1) % count, count + (i+1) % count, count+i) for i in range(count)]
    replacement = bpy.data.meshes.new(old.name + "_Continuous")
    replacement.from_pydata(base+top, [], [tuple(range(count-1, -1, -1)), tuple(range(count, count*2)), *walls])
    replacement.validate()
    replacement.update()
    for material in old.materials:
        replacement.materials.append(material)
    obj.data = replacement

    obj = bpy.data.objects["HIKS_R04_Pavilion_Slab"]
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1], context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    log["ground_slab_continuous_perimeter_vertices"] = count


def main():
    dest, report = map(Path, sys.argv[sys.argv.index("--") + 1:])
    source = Path(bpy.data.filepath)
    if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE_SHA:
        raise RuntimeError("Reopen the exact Hicks r04 asset.")
    log = {"revision": "r05", "baseline_sha256": SOURCE_SHA, "removed": [],
           "created": [], "berms": [], "columns_truncated_at_ground_slab": []}
    trim_legacy_columns(log)
    close_ground_slab(log)
    for obj in list(r04.ASSET.all_objects):
        if obj.name.startswith(("HIKS_Study_Linear_Luminaire", "HIKS_Study_LuminaireSuspension")) and obj.location.y > 3.5:
            log["removed"].append(obj.name)
            bpy.data.objects.remove(obj, do_unlink=True)

    # Replace the exterior meshes generated in r04, with just the east schedule changed.
    ext = bpy.data.collections["HIKS_SP_Exterior"]
    preserve = {"HIKS_SP_Roof_Coping", "HIKS_SP_Roof_Membrane"}
    for obj in list(ext.objects):
        if obj.name not in preserve:
            log["removed"].append(obj.name)
            bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.objects.remove(bpy.data.objects["HIKS_SP_Lobby_Bulkheads"], do_unlink=True)
    door, fixed = r04.ex.SF["E"]
    r04.ex.SF["E"] = [door, (*fixed[:4], .66)]
    material = r04.material_palette()
    material["bronze"] = bpy.data.materials["HIKS_SP_Dark_Bronze_Metal"]
    r04.exterior(material, log)
    note = bpy.data.texts["EVIDENCE_AND_INTERIOR_NOTES.txt"]
    note.from_string(
        "HICKS r05. Raised the East fixed storefront to its documented 0.66 m sill. "
        "Removed inherited fixture intrusions and stopped three lower columns beneath "
        "the reconstructed stair and Ground entry zone. Closed the legacy Ground slab opening.\n\n" + note.as_string()
    )
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest), compress=True)
    log["asset_sha256"] = hashlib.sha256(dest.read_bytes()).hexdigest()
    report.write_text(json.dumps(log, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
