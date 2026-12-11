"""Apply configured building pads to the master terrain instance."""
import math

import bmesh


def grade_terrain_pads(instance, pads):
    """Copy the terrain subgrade and grade local pads while keeping the site library linked."""
    source = instance.instance_collection
    ground = source.objects["Campus_Terrain_Subgrade"]
    local_collection = source.copy()
    local_collection.name = source.name + "_MasterGraded"
    graded = ground.copy()
    graded.name = "Campus_Terrain_Subgrade_Graded"
    graded.data = ground.data.copy()
    local_collection.objects.unlink(ground)
    local_collection.objects.link(graded)
    instance.instance_collection = local_collection

    bm = bmesh.new()
    try:
        bm.from_mesh(graded.data)
        for pad in pads:
            xmin, ymin, xmax, ymax = pad["bounds_xy_m"]
            level = pad["subgrade_z_m"]
            apron = 4.0
            transition = 8.0

            # Subdivide intersecting faces before grading. Otherwise the coarse
            # terrain grid interpolates hillside vertices across the pad edge.
            buffer = apron + transition
            edges = set()
            for face in bm.faces:
                xs = [v.co.x for v in face.verts]
                ys = [v.co.y for v in face.verts]
                if (min(xs) <= xmax + buffer and max(xs) >= xmin - buffer
                        and min(ys) <= ymax + buffer and max(ys) >= ymin - buffer):
                    edges.update(face.edges)
            if not edges:
                raise ValueError(f'No terrain faces near configured pad {pad["asset_id"]}')
            bmesh.ops.subdivide_edges(bm, edges=list(edges), cuts=4, use_grid_fill=True)
            for vertex in bm.verts:
                x, y, z = vertex.co
                distance = math.hypot(max(xmin - x, 0, x - xmax), max(ymin - y, 0, y - ymax))
                if distance < buffer:
                    t = max(0.0, (distance - apron) / transition)
                    smooth = t * t * (3.0 - 2.0 * t)
                    vertex.co.z = level + smooth * (z - level)
        bm.to_mesh(graded.data)
        graded.data.update()
    finally:
        bm.free()

    return graded
