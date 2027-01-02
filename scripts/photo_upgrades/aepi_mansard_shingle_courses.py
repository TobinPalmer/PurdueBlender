"""Alpha Epsilon Pi: run the mansard shingle courses horizontally.

The mansard used the flat-roof shingle shader, which is projected from world
X/Y. On the steep faces that reads as vertical planks; the 2009 AEPi photo
(commons.wikimedia.org/wiki/File:PurdueAEPIhouse.jpg) shows level, staggered
shingle courses. Adds a metre-scaled UV (along wall, height) and a UV-mapped
copy of the material. Geometry is untouched; the flat roof deck keeps the
original shader.

blender -b modular/buildings/alpha_epsilon_pi.blend -P this_file.py
"""
import bpy
from mathutils import Vector

base = bpy.data.materials['Charcoal shingle']
new = bpy.data.materials.get('Charcoal shingle mansard')
if new:
    raise SystemExit('already applied')
new = base.copy()
new.name = 'Charcoal shingle mansard'
nt = new.node_tree
brick = next(n for n in nt.nodes if n.type == 'TEX_BRICK')
uvn = nt.nodes.new('ShaderNodeUVMap')
uvn.uv_map = 'shingle_m'
nt.links.new(uvn.outputs['UV'], brick.inputs['Vector'])
brick.inputs['Brick Width'].default_value = 0.32
brick.inputs['Row Height'].default_value = 0.16   # matches the modelled course steps
brick.inputs['Mortar Size'].default_value = 0.012
brick.offset = 0.5

names = [o.name for o in bpy.data.objects if o.type == 'MESH'
         and (o.name == 'L3 Mansard Charcoal shingle' or o.name.startswith('Refinement David Ross Shingle'))]
assert len(names) == 2, names
for name in names:
    o = bpy.data.objects[name]
    me = o.data
    z0 = min((o.matrix_world @ v.co).z for v in me.vertices)
    uv = me.uv_layers.get('shingle_m') or me.uv_layers.new(name='shingle_m')
    normal_m = o.matrix_world.to_3x3().inverted().transposed()
    for p in me.polygons:
        n = (normal_m @ p.normal).normalized()
        t = Vector((-n.y, n.x, 0))
        t = t.normalized() if t.length > 0.2 else Vector((1, 0, 0))
        for li in p.loop_indices:
            co = o.matrix_world @ me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (co.dot(t), co.z - z0)
    uv.active_render = True
    for slot in o.material_slots:
        if slot.material and slot.material.name.startswith('Charcoal shingle'):
            slot.material = new
    print('updated', name, len(me.polygons))
bpy.ops.wm.save_mainfile(compress=True)
