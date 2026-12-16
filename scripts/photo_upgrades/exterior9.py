"""Facade corrections for queue rows 57, 58 and 60. Run Blender -P … -- RANK OUTPUT."""
from pathlib import Path
import hashlib
import math
import sys
import bpy
from mathutils import Matrix, Vector

rank, dest = sys.argv[sys.argv.index("--")+1:]
expected = {"57":"427c1623b5b4a969", "58":"f3e2124a7a0a9563", "60":"f2edde379ca704ec"}
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest().startswith(expected[rank])
collection = next(c for c in bpy.context.scene.collection.children if c.name.startswith("Asset_"))
materials = bpy.data.materials
vertices, faces, indices, slots = [], [], [], []
origin = Vector((0,0,0))
rotation = Matrix.Identity(3)


def block(x,y,z,w,d,h,material):
    if material not in slots:
        slots.append(material)
    i = len(vertices)
    for dz in [-1,1]:
        for dx,dy in [(-1,-1),(1,-1),(1,1),(-1,1)]:
            vertices.append(origin + rotation @ Vector((x+dx*w/2,y+dy*d/2,z+dz*h/2)))
    for face in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
        faces.append(tuple(i+j for j in face))
        indices.append(slots.index(material))


def courses(name, light, dark, joint):
    brick = next(n for n in materials[name].node_tree.nodes if n.type == 'TEX_BRICK')
    for key, rgb in zip(('Color1','Color2','Mortar'),(light,dark,joint)):
        brick.inputs[key].default_value = (*rgb,1)


def reflective(material, tint, strength):
    tree = material.node_tree
    output = next(n for n in tree.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
    original = output.inputs[0].links[0].from_socket
    new = tree.nodes.new
    link = tree.links.new
    pane = new('ShaderNodeBsdfPrincipled')
    pane.inputs['Base Color'].default_value = (*tint,1)
    pane.inputs['Metallic'].default_value = .25
    pane.inputs['Roughness'].default_value = .11
    mix = new('ShaderNodeMixShader')
    layer = new('ShaderNodeLayerWeight')
    factor = new('ShaderNodeMapRange')
    factor.inputs['To Min'].default_value = strength
    factor.inputs['To Max'].default_value = min(.92,strength+.32)
    link(layer.outputs['Facing'],factor.inputs[0])
    link(factor.outputs[0],mix.inputs[0])
    link(original,mix.inputs[1])
    link(pane.outputs[0],mix.inputs[2])
    link(mix.outputs[0],output.inputs[0])


if rank == '57':
    name = "DSP cross gable • stepped stone surrounds"
    rotation = Matrix.Rotation(math.radians(129.44405524991802),3,'Z')
    courses('DSP_Limestone',(.81,.74,.59),(.66,.59,.48),(.48,.43,.36))
    courses('DSP_Cream_Arch_Brick',(.77,.68,.51),(.62,.53,.42),(.45,.38,.29))
    courses('DSP_Buff_Brick',(.19,.088,.041),(.34,.195,.091),(.27,.23,.18))
    # Separate the external pane response from the foyer door and internal glass.
    obj = bpy.data.objects['DSP_Exterior_Glazing']
    slot = obj.material_slots['DSP_Glass_Clear']
    slot.material = slot.material.copy()
    slot.material.name = 'DSP bronze casement glass'
    reflective(slot.material,(.055,.09,.12),.52)
    for bottom,top in [(1.25,3.48),(4.62,6.42)]:
        for u in [2.33,3.56,4.72,5.95]:
            block(u,-9.622,(bottom+top)/2,.075,.052,top-bottom+.117,'DSP_Limestone')
        block(4.14,-9.669,top+.23,3.98,.078,.057,'DSP_Limestone')
        block(4.14,-9.668,bottom-.08,3.94,.063,.062,'DSP_Limestone')
        for u in [2.3,5.98]:
            block(u,-9.67,top+.13,.17,.048,.18,'DSP_Limestone')
elif rank == '58':
    name = "Institute • west and rear sash reveals"
    origin = Vector((-328.4901,-290.2452,0))
    rotation = Matrix.Rotation(math.radians(1.4183),3,'Z')
    courses('Waldron brick',(.285,.091,.056),(.156,.044,.025),(.31,.216,.163))
    reflective(materials['Window glass'],(.047,.075,.061),.38)
    # Use each opening's actual width on the opposite elevations.
    for side, openings in [(-1,[(13.8,14.56),(10.09,10.85),(.57,1.33),(-3.85,-3.09),(-10.34,-9.58),(-14.15,-13.39)]),
                           (1,[(14.06,14.84),(10.33,11.98),(7.36,8.14),(2.46,3.24),(-5.44,-4.66),(-11.54,-10.76)])]:
        for low,high in openings:
            y = (low+high)/2
            block(9.102*side,y,1.346,.196,high-low+.159,.063,'Limestone')
            block(9.11*side,y,2.652,.108,high-low+.145,.041,'Dark bronze frames')
            for jamb in (low-.018,high+.018):
                block(9.07*side,jamb,2,.118,.036,1.26,'Dark bronze frames')
    for obj in collection.all_objects:
        if obj.name.startswith('Waldron •'):
            for v in obj.data.vertices:
                x,y,z = v.co
                v.co.z *= 1+.15*math.sin(y*2.1)+.07*math.sin(4*y+x)+.06*math.sin(x*19+y*11)
                v.co.x += .046*math.sin(y*2.3+3*z)
            obj.data.update()
elif rank == '60':
    name = "Twin Pines • lap siding drip edges"
    # Physical drip edges stop at wall openings, continuing level around the corners.
    for obj in collection.all_objects:
        side = obj.name.split(' wall')[0]
        if side not in ('West','East','North','South') or ' wall' not in obj.name or obj.type!='MESH':
            continue
        if not any(m and m.name=='Warm gray sage clapboard' for m in obj.data.materials):
            continue
        pts = [obj.matrix_world @ v.co for v in obj.data.vertices]
        (a,b),(c,d),(low,high) = [(min(v),max(v)) for v in zip(*pts)]
        for j in range(1,45):
            z = .64 + j*.146
            if not low <= z < high:
                continue
            if side in ('West','East'):
                block(a-.007 if side=='West' else b+.007,(c+d)/2,z,.017,d-c,.014,'Warm gray sage clapboard')
            else:
                block((a+b)/2,c-.007 if side=='South' else d+.007,z,b-a,.017,.014,'Warm gray sage clapboard')

mesh = bpy.data.meshes.new(name)
mesh.from_pydata(vertices,[],faces)
for slot in slots:
    mesh.materials.append(materials[slot])
for face,index in zip(mesh.polygons,indices):
    face.material_index = index
mesh.update()
assert faces and not mesh.validate()
collection.objects.link(bpy.data.objects.new(name,mesh))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(dest).resolve()),compress=True)
