"""Alpha Kappa Lambda: run the pitched-roof shingle courses horizontally.

The sloped roofs used a shingle shader projected from world X/Y, which smears
into vertical stripes and blocks on the mansards. The chapter house photo in
audit/alpha_kappa_lambda/sources/akl_inside_2022_page-10.png shows dark
shingle roofing. Adds a metre-scaled UV (along eave, up slope) and a UV-mapped
copy of each shingle material. Geometry and colour are untouched.

blender -b modular/buildings/massing_alpha_kappa_lambda_88dda6c.blend -P this_file.py
"""
import bpy
from mathutils import Vector

if any(m.name.endswith(' coursed') for m in bpy.data.materials):
    raise SystemExit('already applied')

copies = {}
def coursed(mat):
    if mat.name not in copies:
        new = mat.copy()
        new.name = mat.name + ' coursed'
        nt = new.node_tree
        brick = next(n for n in nt.nodes if n.type == 'TEX_BRICK')
        uvn = nt.nodes.new('ShaderNodeUVMap')
        uvn.uv_map = 'shingle_m'
        nt.links.new(uvn.outputs['UV'], brick.inputs['Vector'])
        brick.inputs['Brick Width'].default_value = 0.32
        brick.inputs['Row Height'].default_value = 0.16
        brick.inputs['Mortar Size'].default_value = 0.012
        brick.offset = 0.5
        copies[mat.name] = new
    return copies[mat.name]

count = 0
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    slots = [s for s in o.material_slots if s.material
             and s.material.name.startswith('Charcoal shingle')
             and any(n.type == 'TEX_BRICK' for n in s.material.node_tree.nodes)]
    if not slots:
        continue
    me = o.data
    uv = me.uv_layers.get('shingle_m') or me.uv_layers.new(name='shingle_m')
    normal_m = o.matrix_world.to_3x3().inverted().transposed()
    for p in me.polygons:
        n = (normal_m @ p.normal).normalized()
        t = Vector((-n.y, n.x, 0))
        t = t.normalized() if t.length > 0.1 else Vector((1, 0, 0))
        s = n.cross(t)
        if s.z < 0:
            s = -s
        for li in p.loop_indices:
            co = o.matrix_world @ me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (co.dot(t), co.dot(s))
    uv.active_render = True
    for slot in slots:
        slot.material = coursed(slot.material)
    count += 1
    print('updated', o.name, len(me.polygons))
assert count, 'no shingle roofs found'
bpy.ops.wm.save_mainfile(compress=True)
