"""Reconstruct the visible west-wall plaque rhythm from rank 47 reference H."""
import hashlib
import sys
from pathlib import Path

import bmesh
import bpy

src, dst = map(Path, sys.argv[-2:])
assert src.resolve() != dst.resolve()
assert hashlib.sha256(src.read_bytes()).hexdigest() == '0e28710a2fd48e54405f14dd2c8247528c8dcace9e86413975de086fdd39796d'
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
anchor = bpy.data.objects['ST_Int_Sanctuary_BrickWalls']
bm = bmesh.new()


def block(slot, center, size):
    verts = bmesh.ops.create_cube(bm, size=1)['verts']
    for v in verts:
        v.co = tuple(a + b * c for a, b, c in zip(center, size, v.co))
        for face in v.link_faces:
            face.material_index = slot


# Continue the upper plaster below the sill, leaving the lower bays open.
block(0, (-16.8, 7.5, 3.68), (.13, 14.4, 1.22))
for i in range(9):
    y = 1.5 + i * 1.5
    block(1, (-16.70, y, 3.62), (.07, .89, .89))
    block(2, (-16.66, y, 3.62), (.012, .79, .79))
    block(3, (-16.65, y, 3.265), (.01, .34, .044))
    block(3, (-16.61, y, 4.17), (.25, .19, .044))
    block(4, (-16.53, y, 4.14), (.08, .14, .018))

bmesh.ops.bevel(bm, geom=list(bm.edges), offset=.003, segments=2, affect='EDGES')
bm.normal_update()
assert all(e.is_manifold for e in bm.edges)
mesh = bpy.data.meshes.new('ST_Int_West_Plaques')
for name, color in [('Plaster', (.69, .59, .47)), ('Walnut', (.065, .033, .019)),
                    ('Panel', (.019, .017, .018)), ('Bronze', (.46, .27, .092)),
                    ('Picture light', (1, .61, .26))]:
    mat = bpy.data.materials.new('ST West ' + name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = mat.diffuse_color
    if name == 'Picture light':
        shader.inputs['Emission Color'].default_value = mat.diffuse_color
        shader.inputs['Emission Strength'].default_value = 65
    mesh.materials.append(mat)
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()
obj = bpy.data.objects.new(mesh.name, mesh)
anchor.users_collection[0].objects.link(obj)
obj.parent = anchor.parent
if obj.parent:
    obj.matrix_parent_inverse = obj.parent.matrix_world.inverted()
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
