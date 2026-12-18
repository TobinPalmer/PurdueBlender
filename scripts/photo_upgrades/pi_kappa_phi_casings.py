"""Fit stepped dark casings to the west upper windows visible in A and C."""
import hashlib
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert hashlib.sha256(src.read_bytes()).hexdigest() == 'b8197229fe02aa261c650bbbf2c488e34183c58964e5b0af69f36b9af9ac30ce'
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
glass = bpy.data.objects['PKP_ExtTrim_Glass']
bm = bmesh.new()
up = Vector((0, 0, 1))
for index in (12, 18, 24, 38, 44, 50, 68, 74, 80, 86):
    pane = glass.data.polygons[index]
    assert pane.normal.x < -.99 and pane.center.z > 4
    across = up.cross(pane.normal).normalized()
    half = [max((glass.data.vertices[i].co - pane.center).dot(axis)
                for i in pane.vertices) for axis in (across, up)]
    loops = []
    # Continuous mitered profile. Dimensions are estimated from the front photos.
    for depth, border in ((.062, -.024), (.099, -.024), (.099, .008),
                          (.127, .008), (.127, .071), (.062, .071)):
        loops.append([bm.verts.new(pane.center + depth * pane.normal
                                  + x * (half[0] + border) * across
                                  + z * (half[1] + border) * up)
                      for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for a, b in zip(loops, loops[1:] + loops[:1]):
        for i in range(4):
            bm.faces.new((a[i-1], a[i], b[i], b[i-1]))
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
bmesh.ops.bevel(bm, geom=list(bm.edges), offset=.002, segments=2, affect='EDGES')
bm.normal_update()
assert all(e.is_manifold for e in bm.edges)
mesh = bpy.data.meshes.new('PKP_WestSteppedCasings')
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()
mat = bpy.data.materials.new('PKP West dark bronze')
mat.diffuse_color = (.023, .016, .015, 1)
mat.use_nodes = True
shader = mat.node_tree.nodes.get('Principled BSDF')
shader.inputs['Base Color'].default_value = mat.diffuse_color
shader.inputs['Roughness'].default_value = .38
mesh.materials.append(mat)
obj = bpy.data.objects.new(mesh.name, mesh)
glass.users_collection[0].objects.link(obj)
obj.parent = glass.parent
obj.matrix_world = glass.matrix_world.copy()
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
