"""PUSH southwest entrance, matched to gsv_nw_stadium_ave.jpg.

Opaque double doors with three small lites per leaf, a blue emergency call box,
and the vestibule's mullion and rail grid. Dimensions are estimates from one
street photograph. Run: blender -b <library.blend> --python this.py -- out.blend
"""
import sys
import bpy, bmesh
from mathutils import Vector, Matrix

N = Vector((-0.77, -0.63, 0)).normalized()          # facade outward normal
T = Vector((-N.y, N.x, 0))                          # image right
C = Vector((-224.1, 344.9, 0))
ob = bpy.data.objects['PUSH_Exterior_Shell']
me = ob.data
assert 'PUSH_Service_Door_Grey' not in me.materials, 'already applied'
inv = ob.matrix_world.inverted()

def mat(name, rgb, rough=0.5, metal=0.0, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1)
        b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = (*rgb, 1)
    if name not in me.materials:
        me.materials.append(m)
    return me.materials.find(name)

door = mat('PUSH_Service_Door_Grey', (0.33, 0.34, 0.33), 0.45)
blue = mat('PUSH_CallBox_Blue', (0.02, 0.12, 0.9), 0.3, emit=2.0)
alu = me.materials.find('PUSH_Brushed_Aluminum')
bronze = me.materials.find('PUSH_Dark_Bronze')
assert alu >= 0 and bronze >= 0

bm = bmesh.new()
bm.from_mesh(me)

def local(v):
    p = ob.matrix_world @ v - C
    return p.dot(T), p.dot(N), p.z

# Replace the single mid post with two posts: three equal bays beside the door bay.
old = [f for f in bm.faces if f.material_index == alu and
       all(1.20 < local(v.co)[0] < 1.34 and -0.19 < local(v.co)[1] < -0.05 and local(v.co)[2] < 2.87
           for v in f.verts)]
assert len(old) == 6, len(old)
bmesh.ops.delete(bm, geom=old, context='FACES')

def box(u0, u1, d0, d1, z0, z1, m):
    verts = []
    for z in (z0, z1):
        for u, d in ((u0, d0), (u1, d0), (u1, d1), (u0, d1)):
            verts.append(bm.verts.new(inv @ (C + T * u + N * d + Vector((0, 0, z)))))
    faces = []
    for ids in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        f = bm.faces.new([verts[i] for i in ids]); f.material_index = m; faces.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=faces)

# Vestibule grid.
for u in (0.46, 2.06):
    box(u, u + 0.08, -0.16, -0.08, 0.01, 2.85, alu)
for z in (0.58, 1.95):
    box(-1.09, 3.64, -0.155, -0.085, z, z + 0.06, alu)
    for u in (-1.17, 3.645):
        box(u, u + 0.07, -2.44, -0.16, z, z + 0.06, alu)

# Opaque door leaves over the former glazing, with three small lites each.
for u0, u1 in ((-3.50, -2.55), (-2.48, -1.52)):
    box(u0, u1, -2.655, -2.585, 0.04, 2.45, door)
    mid = (u0 + u1) / 2
    for z in (0.56, 1.24, 1.92):
        box(mid - 0.14, mid + 0.14, -2.59, -2.575, z - 0.14, z + 0.14, alu)
        box(mid - 0.11, mid + 0.11, -2.58, -2.570, z - 0.11, z + 0.11, bronze)
for u in (-2.66, -2.44):
    box(u, u + 0.07, -2.58, -2.53, 1.02, 1.09, alu)

# Emergency call box on the brick pier right of the doors.
box(-1.40, -1.18, -2.48, -2.36, 1.05, 1.52, bronze)
box(-1.33, -1.25, -2.44, -2.36, 1.54, 1.68, blue)

bm.to_mesh(me)
bm.free()
me.update()
out = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=True)
print('saved', out)
