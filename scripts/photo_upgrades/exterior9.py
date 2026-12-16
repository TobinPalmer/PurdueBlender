"""Facade corrections for campus libraries. Run Blender -P … -- RANK OUTPUT."""
from pathlib import Path
import hashlib
import math
import sys
import bpy
from mathutils import Matrix, Vector

rank, dest = sys.argv[sys.argv.index("--")+1:]
expected = {"811":"40a8d41bbba3fb14", "808":"d5045e10606434fb", "232":"ecfb53569abfb24b", "228":"9eb13705409f4a75", "227":"871dcbd7bd0bcad4", "226":"d6f61a323624fb24", "225":"872e0da2d194ae86", "224":"f9b94708ea081eac", "223":"0fabc2a7f26f94d8", "220":"0c616515d93c5987", "219":"88b389a77c472bb1", "216":"038a416c714f4a57", "202":"8b20ccb5f868a1ad", "200":"ec31fbfe2345881c", "194":"6eeaf27bb57f7dc9", "189":"b61269d44e6f7034", "184":"859e7af8c476ceb1", "182":"aa89d2bffaf453a5", "181":"929215abcd8c7b3a", "178":"b4cbbddc0ea8e845", "176":"bfccd3fde3fd944e", "171":"b0cabca8a40d0c39", "170":"bf5f228d157a2de7", "162":"e3d302dab68e0a0f", "161":"c0aabe5ea8583f59", "155":"d39d3d91f606dcaa", "154":"1d006a8a1722b722", "148":"2cc2ddc114e4de12", "137":"7162d3a3870e9642", "136":"ecbc593f1a8bcb62", "104":"7ece32773900d8cb", "87":"3d5cecf95a95f17f", "76":"9588c726dc8c20fb", "57":"427c1623b5b4a969", "58":"f3e2124a7a0a9563", "60":"f2edde379ca704ec"}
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


def panes(key, material):
    """Yield the local horizontal axis, center and size of upright glazed faces."""
    obj = bpy.data.objects[key]
    mesh = obj.data
    seen = set()
    for f in mesh.polygons:
        if mesh.materials[f.material_index].name != material or len(f.vertices)!=4:
            continue
        pts = [obj.matrix_world@mesh.vertices[i].co for i in f.vertices]
        top = max(v.z for v in pts)
        low = min(v.z for v in pts)
        bottom = [v for v in pts if abs(v.z-low)<.001]
        if len(bottom)!=2 or top-low<.4:
            continue
        edge = bottom[1]-bottom[0]
        center = sum(pts,Vector())/4
        if edge.length<.4 or any((center-other).length<.032 for other in seen):
            continue
        seen.add(center.copy().freeze())
        yield center,Matrix.Rotation(math.atan2(edge.y,edge.x),3,'Z'),edge.length,top-low


def specimen(x,y,z,height,width,bark,leaf,shade,seed):
    """Compact branching crown, in the library's local frame."""
    import bmesh
    import random
    rng = random.Random(seed)
    bm = bmesh.new()
    def assign(verts,mat):
        if mat not in slots:
            slots.append(mat)
        for v in verts:
            for f in v.link_faces:
                f.material_index = slots.index(mat)
    def limb(a,b,r):
        axis = b-a
        transform = Matrix.Translation((a+b)/2)@axis.to_track_quat('Z','Y').to_matrix().to_4x4()
        assign(bmesh.ops.create_cone(bm,segments=7,cap_ends=True,radius1=r,radius2=r*.52,
                                     depth=axis.length,matrix=transform)['verts'],bark)
    root = Vector((x,y,z))
    limb(root,root+Vector((0,0,height*.82)),height*.027)
    for j in range(14):
        t = j/14
        a = 2.4*j
        branch = root+Vector((0,0,height*(.31+.46*t)))
        tip = branch+Vector((width*(1-.65*t)*math.cos(a),width*(1-.65*t)*math.sin(a),height*.215))
        limb(branch,tip,height*.011*(1-.57*t))
        for i in range(8):
            pos = tip+Vector((rng.uniform(-.34,.34)*width,rng.uniform(-.34,.34)*width,rng.uniform(-.069,.078)*height))
            group = bmesh.ops.create_icosphere(bm,subdivisions=1,radius=width*rng.uniform(.19,.36))['verts']
            for v in group:
                v.co.z *= .68
                v.co = pos+v.co*rng.uniform(.8,1.21)
            assign(group,leaf if i%3 else shade)
    bm.verts.index_update()
    first = len(vertices)
    vertices.extend(origin+rotation@v.co for v in bm.verts)
    for f in bm.faces:
        faces.append(tuple(first+v.index for v in f.verts))
        indices.append(f.material_index)
    bm.free()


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

elif rank == '76':
    name = "Waldron • terrace irons and lantern frames"
    iron = 'Bronze frames.002'
    for y in (13.19,15.22):
        for j in range(6):
            x = -370.847+j*.317
            foot = 1.02-.17*j
            w = .044 if j in (0,5) else .022
            block(x,y,foot+.45,w,w,.91,iron)
            block(x,y,foot+.022,w+.036,w+.036,.05,iron)
            block(x,y,foot+.72,w+.018,w+.018,.041,iron)
        for level in (.9,.17):
            block(-370.0545,y,.595+level,1.68,.055,.046,iron)
            for point in vertices[-8:]:
                point.z -= (point.x+370.0545)*.17/.317
    for y in (12.984,15.429):
        for z in (2.84,3.1):
            block(-378.821,y,z,.018,.242,.018,iron)
        block(-378.819,y,2.984,.015,.014,.495,iron)
        block(-378.96,y,3.297,.119,.111,.107,iron)
    # Recessed, divided fanlight under the projecting central cornice.
    block(-378.968,14.206,3.374,.022,1.76,.39,'Low iron blue glass')
    for j in range(7):
        block(-378.945,13.336+.29*j,3.374,.032,.032,.396,'Painted warm white.001')
    for z in (3.18,3.566):
        block(-378.94,14.206,z,.042,1.79,.038,'Painted warm white.001')

elif rank == '87':
    name = "ISGL • Russell garden enclosure and First Street shrubs"
    origin = Vector((-441.815911,-224.345195,0))
    rotation = Matrix.Rotation(math.atan2(-.029810,.999556),3,'Z')
    glazing = bpy.data.objects['ISGL_ExtTrim_Glass'].material_slots[0]
    glazing.material = glazing.material.copy()
    glazing.material.name = 'ISGL Russell smoke glass'
    reflective(glazing.material,(.038,.042,.05),.62)
    for i in range(7):
        v = 12.6 - (i+1)*1.54
        block(-2.82,v,.76,.1,.1,1.52,'ISGL_Walnut')
        block(-2.82,v,1.523,.137,.137,.047,'ISGL_Oak')
        for z in (.362,1.182):
            block(-2.82,v+.77,z,.06,1.44,.084,'ISGL_Walnut')
        for j in range(11):
            y = v+.109+j*.13
            block(-2.884,y,.65,.038,.095,1.14,'ISGL_Oak')
            for p in vertices[-4:]:
                p.z += .095 if p.y > (origin+rotation@Vector((-2.884,y,0))).y else 0
    for y in (1.82,20.3):
        for z in (.362,1.182):
            block(-1.41,y,z,2.74,.061,.084,'ISGL_Walnut')
        for i in range(21):
            block(-2.71+i*.13,y-.05,.65,.096,.036,1.14,'ISGL_Oak')
    import bmesh
    foliage = 'ISGL_Evergreen'
    slots.append(foliage)
    for i,(x,y,height) in enumerate([(-2.91,-2.81,.93),(-.56,-3.06,.61),
                                     (-.22,-2.75,.53),(8.19,-.61,.75),(8.94,-.52,.65),
                                     (9.64,-.57,.54),(10.32,-.51,.61)]):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)
        bm.verts.index_update()
        start = len(vertices)
        for v in bm.verts:
            a,b,c = v.co*(1+.12*math.sin(42*v.index+i))
            vertices.append(origin+rotation@Vector((x+.42*a,y+.37*b,height*(.51+.5*c))))
        for f in bm.faces:
            faces.append(tuple(start+v.index for v in f.verts))
            indices.append(slots.index(foliage))
        bm.free()

elif rank == '104':
    name = "ATO • Russell downpipes and scuppers"
    origin = Vector((-425.2839,65.0183,0))
    rotation = Matrix.Rotation(math.radians(1.4017),3,'Z')
    # Move the meeting rails and both adjoining edges of the glass together.
    for key,mat in [('Trim','ATO_Alum_White'),('Glass','ATO_Glass_Revive')]:
        obj = bpy.data.objects['ATO_Exterior_'+key]
        mesh = obj.data
        slot = mesh.materials.find(mat)
        moved = 0
        for i in {i for f in mesh.polygons if f.material_index==slot for i in f.vertices}:
            v = mesh.vertices[i]
            u,y,z = rotation.transposed() @ (obj.matrix_world @ v.co-origin)
            if (u < -22.20 or y < -18.6) and any(abs(z-h)<.042 for h in (2.79,5.84,8.89,11.94)):
                v.co += obj.matrix_world.inverted().to_3x3() @ Vector((0,0,.396))
                moved += 1
        print(key,moved)
        assert moved > 100
        mesh.update()
    reflective(materials['ATO_Glass_Revive'],(.083,.14,.132),.48)
    tree = materials['ATO_Brick_Revive'].node_tree
    base = next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[0]
    hsv = tree.nodes.new('ShaderNodeHueSaturation')
    hsv.inputs['Value'].default_value = 1.56
    hsv.inputs['Saturation'].default_value = .81
    tree.links.new(base.links[0].from_socket,hsv.inputs['Color'])
    tree.links.new(hsv.outputs[0],base)
    for y in (-13.03,-14.06):
        block(-22.504,y,6.6,.113,.114,13.14,'ATO_Iron_Black')
        block(-22.526,y,13.22,.2,.23,.26,'ATO_Alum_Dark')
        for j in range(5):
            block(-22.491,y,.46+j*3.055,.166,.16,.047,'ATO_Alum_Dark')
    # The two Russell corners use narrower alternating returns than the alley.
    trim = bpy.data.objects['ATO_Exterior_Trim']
    transform = trim.matrix_world
    for v in trim.data.vertices:
        pos = rotation.transposed() @ (transform @ v.co-origin)
        for y,sign in [(-19.3,-1),(-5.53,1)]:
            for length in (.45,.75):
                if abs(pos.x+22.4+length)<.002 and min(abs(pos.y-y-sign*d) for d in (.006,.066))<.002:
                    pos.x = -22.4 + length*.58
                if abs(pos.y-y+sign*length)<.002 and min(abs(pos.x+22.4+d) for d in (.006,.066))<.002:
                    pos.y = y-sign*length*.58
        v.co = transform.inverted() @ (origin+rotation @ pos)
    trim.data.update()
    stone = materials['ATO_Limestone_Trim'].node_tree
    shader = next(n for n in stone.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs[0].default_value = (.52,.458,.39,1)

    # Continue the south screen toward Russell on the existing fence line.
    for j in range(5):
        x = -22.1+j*2.32
        block(x,-21.6,1.24,.10,.13,2.52,'ATO_Galvanized')
        block(x,-21.6,.06,.24,.23,.12,'ATO_Concrete_Pad')
    for j in range(14):
        block(-16.325,-21.6,.2025+.158*j,11.55,.10,.025,'ATO_Galvanized')
        for i,p in enumerate(vertices[-8:]):
            p.z += .03 if i%4 >= 2 else -.03
    block(-16.325,-21.6,2.43,11.55,.06,.06,'ATO_Galvanized')

elif rank == '136':
    name = "Henni • glazed rowlock and sill flashing"
    reflective(materials['HENNI_Storefront_Glass'],(.062,.073,.078),.30)
    origin = Vector((474.244,-309.205,0))
    rotation = Matrix.Rotation(-.0067,3,'Z')
    for j,rgb in enumerate([(.061,.059,.065),(.091,.085,.093),(.049,.049,.059)]):
        tile = bpy.data.materials.new('Henni fired sill '+str(j))
        tile.diffuse_color = (*rgb,1)
        tile.use_nodes = True
        shader = next(n for n in tile.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        shader.inputs[0].default_value = (*rgb,1)
        shader.inputs['Roughness'].default_value = .34
    for start,length,h,count in [(0,2.337,.405,30),(3.324,2.04,.435,26)]:
        pitch = length/count
        block(.004,start+length/2,h,.012,length,.11,'HENNI_Galv_Metal')
        for i in range(count):
            block(.014,start+(i+.5)*pitch,h,.019,pitch-.007,.11,'Henni fired sill '+str((i*7+i//4)%3))
        block(-.006,start+length/2,h+.064,.069,length,.017,'HENNI_Galv_Metal')

elif rank == '137':
    name = "Maclure • Wiggins window caps and porch millwork"
    reflective(materials['MC_Glass_Exterior'],(.061,.072,.078),.41)
    for mat in ['MC_Deck_Cedar','MC_Deck_DarkRail']:
        tree = materials[mat].node_tree
        port = next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[0]
        tone = tree.nodes.new('ShaderNodeHueSaturation')
        tone.inputs['Value'].default_value = 1.38
        tone.inputs['Hue'].default_value = .524
        tree.links.new(port.links[0].from_socket,tone.inputs['Color'])
        tree.links.new(tone.outputs[0],port)
    for x,y,z,w in [(2.38,-9.51,3.265,1.185),(2.38,-9.51,6.305,1.185),
                    (-1.964,-9.077,3.265,1.45),(-.934,-9.077,6.305,.85),
                    (-2.734,-9.074,6.305,.85)]:
        block(x,y,z+.019,w+.096,.108,.041,'MC_Trim_White')
        block(x,y-.014,z+.049,w+.121,.13,.019,'MC_Flashing_Dark')
        block(x,y-.066,z+.038,w+.121,.018,.024,'MC_Trim_White')
    for x in (-5.54,-2.50,.60,4.02):
        block(x,-11.86,1.649,.173,.174,.04,'MC_Deck_Cedar')
        block(x,-11.86,1.678,.14,.14,.019,'MC_Deck_DarkRail')
        for z in (.773,1.465):
            block(x,-11.938,z,.024,.015,.024,'MC_Stainless')
    for y in (-9.38,-6.2):
        for z,w,h in [(.754,.204,.174),(.871,.222,.06),(3.008,.21,.07),(3.094,.264,.106)]:
            block(6.1,y,z,w,w,h,'MC_Deck_Cedar')
    for j in range(17):
        block(5.146,-9.368+.37*j,.664,2.052,.009,.009,'MC_Deck_DarkRail')

    # The edging bows out in front of the inscribed stone (img-6427).
    garden = bpy.data.objects['MC_Site_Boulder_And_Garden'].data
    edge = garden.materials.find('MC_Edging_Stone')
    for idx in {i for p in garden.polygons if p.material_index==edge for i in p.vertices}:
        v = garden.vertices[idx].co
        if v.y < -13 and v.x > 1.6:
            v.y -= .31*math.sin(math.pi*min(1,(v.x-1.6)/2.48))**2
    garden.update()
    for j in range(11):
        x = 1.74+.21*j
        depth = .31*math.sin(math.pi*(x-1.6)/2.48)**2
        block(x,-13.042-depth/2,.044,.212,.19+depth,.053,'MC_Mulch_Dark')
        for i in range(5):
            h = .107+.09*math.sin(i*2+j)**2
            block(x-.078+i*.038,-13.099-depth/2,.064+h/2,.026,.021,h,'MC_Foliage_Green')
            for p in vertices[-4:]:
                p.x += .031*(i-2)
                p.y += .05*math.sin(j+i)
    sign = materials['MC_Boulder_Stone'].node_tree
    port = next(n for n in sign.nodes if n.type=='BSDF_PRINCIPLED').inputs[0]
    brighten = sign.nodes.new('ShaderNodeHueSaturation')
    brighten.inputs['Value'].default_value = 1.46
    sign.links.new(port.links[0].from_socket,brighten.inputs['Color'])
    sign.links.new(brighten.outputs[0],port)

elif rank == '148':
    name = "NSERL • Russell walk, dedication plaque and foundation planting"
    origin = Vector((32.236,6.282,0))
    rotation = Matrix.Rotation(-.03465,3,'Z')
    for j in range(3):
        block(.6+1.2*j,0,.041,1.195,2.697,.106,'NSERL_Broom_Concrete')
    import random
    import bmesh
    rng = random.Random(275)
    for i,color in enumerate([(.061,.125,.026),(.124,.191,.037),(.196,.218,.044),
                              (.043,.077,.02),(.235,.137,.056)]):
        mat = bpy.data.materials.new('Russell planting '+str(i))
        mat.diffuse_color = (*color,1)
        shader = next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
        shader.inputs[0].default_value = (*color,1)
        shader.inputs["Roughness"].default_value = .84
        slots.append(mat.name)
    def crown(x,y,z,rx,ry,rz,slot):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1)
        bm.verts.index_update()
        start = len(vertices)
        for v in bm.verts:
            a,b,c = v.co*rng.uniform(.81,1.16)
            vertices.append(origin+rotation@Vector((x+a*rx,y+b*ry,z+c*rz)))
        for f in bm.faces:
            faces.append(tuple(start+v.index for v in f.verts))
            indices.append(slots.index('Russell planting '+str(slot)))
        bm.free()
    for sign,length in [(-1,7.1),(1,3.95)]:
        for j in range(int(length*6)):
            for i in range(9):
                crown(.16+i*.19,sign*(1.56+j*.166),.096,.173,.2,rng.uniform(.118,.235),rng.choice([0,1,3]))
    for x,y,h,w in [(.76,-3.72,1.41,1.14),(.74,2.79,1.28,.99),(.78,-7.32,1.05,1.17)]:
        block(x,y,.46,.093,.094,.92,'NSERL_Dark_Bronze_Metal')
        for j in range(125):
            angle = j*2.39996
            r = math.sqrt(rng.random())
            crown(x+.6*r*math.cos(angle),y+w*r*math.sin(angle),
                  h*(.83-.24*r*r)+rng.uniform(-.21,.21),.182,.247,.204,rng.choice([0,1,2,4]))
    block(1.51,-3.12,.257,.062,.067,.51,'NSERL_Dark_Bronze_Metal')
    block(1.51,-3.12,.527,.384,.614,.037,'NSERL_Brushed_Cast_Aluminum')
    for p in vertices[-8:]:
        p.z -= .51*((rotation.transposed()@(p-origin)).x-1.51)

elif rank == '154':
    name = "Brees • west banner stays and bronze hems"
    # Rectify just the Champions panel from the repository's west survey.
    import numpy as np
    src = Path('audit/brees_student_athletic_academic_center/second_pass/sources/S01_purdue_west_facade_sign_banner_ivy.jpg')
    if not src.exists():
        src = Path(bpy.data.filepath).parent / src.name
    img = bpy.data.images.load(str(src.resolve()))
    assert tuple(img.size)==(956,620)
    pixels = np.empty(956*620*4,dtype=np.float32)
    img.pixels.foreach_get(pixels)
    pixels = pixels.reshape(620,956,4)[::-1]
    v,u = np.mgrid[1:0:156j,0:1:300j]
    x = (1-v)*(205+254*u)+v*(200+255*u)
    y = (1-v)*(165+26*u)+v*(308+5*u)
    texture = bpy.data.images.new('Brees west survey • Champions',300,156,alpha=False)
    texture.pixels.foreach_set(pixels[y.astype(int),x.astype(int)].ravel())
    texture.update()
    texture.pack()
    bpy.data.images.remove(img)
    tree = materials['BRES_Champions_Banner'].node_tree
    next(n for n in tree.nodes if n.type=='TEX_IMAGE').image = texture
    for key,gain in [('BRES_Boston_Ivy_Bright',2.17),('BRES_Boston_Ivy_Deep',1.76),
                     ('BRES_Bronze_Fascia_Ribbed',1.56),('BRES_Brick_Flashed',1.22)]:
        tree = materials[key].node_tree
        port = next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[0]
        adjust = tree.nodes.new('ShaderNodeHueSaturation')
        adjust.inputs['Value'].default_value = gain
        tree.links.new(port.links[0].from_socket,adjust.inputs['Color'])
        tree.links.new(adjust.outputs[0],port)
    origin = Vector((-32.7097,9.6502,0))
    rotation = Matrix.Rotation(.04773,3,'Z')
    for z in (5.963,8.237):
        block(-.01,0,z,.029,5.68,.026,'BRES_Bronze_Aluminum')
        for j in range(9):
            block(-.029,-2.77+j*.6925,z,.012,.029,.023,'BRES_Brushed_Stainless')

elif rank in ('155','161'):
    va = rank == '155'
    name = 'VA2 • apron upstands and cap strips' if va else 'AHF • south yard edge and membrane laps'
    prefix = 'VA2_' if va else 'AHF_'
    # Broad mottling across the field membrane, fine texture left intact.
    tree = materials[prefix+'Roof_EPDM_Charcoal'].node_tree
    port = next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[0]
    noise = tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = .51 if va else .27
    noise.inputs['Detail'].default_value = 5
    geo = tree.nodes.new('ShaderNodeNewGeometry')
    tree.links.new(geo.outputs['Position'],noise.inputs[0])
    gain = tree.nodes.new('ShaderNodeMapRange')
    for key,val in zip(('From Min','From Max','To Min','To Max'),(.32,.7,.54 if va else 1.29,2.32 if va else 2.59)):
        gain.inputs[key].default_value = val
    tree.links.new(noise.outputs[0],gain.inputs[0])
    mix = tree.nodes.new('ShaderNodeVectorMath')
    mix.operation = 'SCALE'
    tree.links.new(port.links[0].from_socket,mix.inputs[0])
    tree.links.new(gain.outputs[0],mix.inputs['Scale'])
    tree.links.new(mix.outputs[0],port)
    if va:
        rotation = Matrix.Rotation(-.0221,3,'Z')
        for side in (-1,1):
            block(side*4.55,0,5.294,.106,36.23,.092,'VA2_Anodized_DarkBronze')
            block(side*4.55,0,5.35,.146,36.23,.022,'VA2_Galvanized_Steel')
            for i in range(18):
                block(side*5.32,i*2.03-17.25,5.269,1.37,.037,.016,'VA2_Galvanized_Steel')
        for x in (-3.08,3.08):
            for y in (-16.96,14.93):
                block(x,y,5.272,.551,.541,.041,'VA2_Galvanized_Steel')
                block(x,y,5.309,.321,.318,.036,'VA2_Anodized_DarkBronze')
    else:
        origin = Vector((-55.768,-1029.724,0))
        rotation = Matrix.Rotation(-.02246,3,'Z')
        for i in range(1,20):
            length = 18.99 if i<10 else 33.02 if i<13 else 34.79
            block(1.5*i,length/2,4.554,.061,length,.013,'AHF_Roof_EPDM_Charcoal')
        for x,y,w,d in [(6.94,18.98,13.87,.126),(13.99,26.04,.126,13.94),
                        (15.42,33.065,2.86,.126),(16.834,33.98,.126,1.73)]:
            block(x,y,4.638,w,d,.168,'AHF_Anodized_DarkBronze')
            block(x,y,4.736,w+.05,d+.05,.03,'AHF_Galvanized_Steel')

elif rank == '162':
    name = "Smalley • west directory trim and bronze glazing beads"
    origin = Vector((-830.4545,-51.4028,0))
    rotation = Matrix.Rotation(math.radians(-1.572394),3,'Z')
    reflective(materials['SM_Glass'],(.042,.066,.083),.49)
    courses('SM_Brick',(.26,.078,.046),(.133,.033,.022),(.225,.157,.112))
    for y in (10.708,12.352):
        block(-4.81,y,1.167,.149,.016,1.146,'Campus finish coal')
        for z in (.591,1.734):
            block(-4.81,y,z,.153,.023,.081,'Campus finish gold')
    for y in (10.93,12.13):
        block(-4.81,y,.078,.152,.152,.123,'SM_BronzeFrame')
    # The exterior bank uses three lights per bay. Keep the meeting rail clear.
    obj = bpy.data.objects['SM_Glazing']
    for i in range(0,len(obj.data.vertices),8):
        vs = [rotation.transposed()@(obj.matrix_world@v.co-origin) for v in obj.data.vertices[i:i+8]]
        (a,b),(c,d),(e,f) = [(min(q),max(q)) for q in zip(*vs)]
        if not (.89<b-a<1.18 and d-c<.03 and 1.20<f-e<1.39):
            continue
        y = c-.018 if c<6 else d+.018
        block((a+b)/2,y,e+.019,b-a,.039,.038,'SM_BronzeFrame')
        for x in (a+.009,b-.009):
            block(x,y,(e+f)/2,.021,.031,f-e,'SM_BronzeFrame')

    obj = bpy.data.objects['Photographic revision 162']
    for v in obj.data.vertices:
        p = rotation.transposed()@(obj.matrix_world@v.co-origin)
        if -6.77<p.x<-1.65 and 12.67<p.y<14.94 and abs(p.z-.03)<.001:
            p.z += .12*(p.x+6.754)/5.088
            v.co = obj.matrix_world.inverted()@(origin+rotation@p)
    block(-1.643,13.8,.075,.046,2.25,.15,'SM_Concrete')
    block(-3.41,17.26,.009,6.7,4.66,.018,'Campus finish turf')
elif rank == '170':
    name = "VMIF • roof apron and central flashing"
    origin = Vector((-121.479,-1042.459,0))
    rotation = Matrix.Rotation(-.02047,3,'Z')
    for side in (-1,1):
        block(side*1.663,0,4.29,.137,2.56,.08,'VM_GalvSteel')
        block(0,side*1.266,4.29,3.21,.116,.08,'VM_GalvSteel')
    for j in range(11):
        x = -4.28+.823*j
        for y,l in [(-7.81,6.37),(5.157,6.36)]:
            block(x,y,4.254,.035,l,.012,'VM_StandingSeam')
    reflective(materials['VM_Glass'],(.10,.134,.155),.37)
elif rank == '171':
    name = "Gemini • Littleton wall joints and uplights"
    origin = Vector((-16.6875,-9.417,0))
    rotation = Matrix.Rotation(-.3567,3,'Z')
    reflective(materials['GEM_Glass_Ext'],(.046,.055,.066),.52)
    for y in (-1.825,1.825):
        for j in range(1,8):
            block(-.399,y,.059+.176*j,.018,.733,.012,'GEM_Limestone')
            block(-.4,y+(-.107 if j%2 else .146),.146+.176*j,.021,.011,.162,'GEM_Limestone')
        block(-.84,y,.155,.078,.074,.213,'GEM_Charcoal')
        block(-.84,y,.27,.171,.158,.124,'GEM_Charcoal')
        block(-.797,y,.332,.082,.128,.014,'GEM_Limestone')
    for i in range(18):
        block(-1.055,-2.274+i*.267,.103,.161,.265,.14,'GEM_StoneBlock')

    courses('GEM_StoneBlock',(.43,.33,.21),(.275,.19,.116),(.15,.112,.079))
    courses('GEM_CreamSiding',(.86,.697,.481),(.78,.634,.423),(.55,.43,.291))
    for y in (-2.435,2.435):
        for j in range(4):
            block(-.855+j*.254,y,.105,.245,.153,.136,'GEM_StoneBlock')
    block(-.713,0,.052,.618,4.84,.024,'GEM_Mulch')

elif rank == '176':
    name = "Sigma Chi • Littleton marker and balcony joinery"
    origin = Vector((861.3872,-278.1862,0))
    rotation = Matrix.Rotation(-math.atan2(13.116,26.7125),3,'Z')
    reflective(materials['SC_Glass'],(.031,.044,.052),.55)
    courses('SC_Brick',(.66,.49,.242),(.488,.352,.162),(.437,.335,.214))
    # Recessed appearance of the splayed cross on the granite marker.
    marker = bpy.data.objects['Ext_Trim.001']
    granite = marker.data.materials.find('Campus finish granite')
    for i in {i for f in marker.data.polygons if f.material_index==granite for i in f.vertices}:
        v = marker.data.vertices[i]
        p = rotation.transposed()@(marker.matrix_world@v.co-origin)
        p.y = 11.46+(p.y-11.46)*(1.08-.21*p.z)
        p.z += .087*(p.y-11.46)*p.z
        v.co = marker.matrix_world.inverted()@(origin+rotation@p)
    marker.data.update()
    for j in range(4):
        for n in range(9):
            block(-2.519,11.46,.843+.0135*n,.008,.043+.011*n,.013,'SC_DarkBronze')
            for p in vertices[-8:]:
                q = rotation.transposed()@(p-origin)
                center = Vector((-2.519,11.46,.843))
                p.xyz = origin+rotation@(center+Matrix.Rotation(j*math.pi/2,3,'X')@(q-center))
    for y in (11.43,18.33):
        for z in (4.57,5.425,6.694):
            block(-1.041,y,z,.208,.21,.101,'SC_DarkTimber')
        for dy in (-.43,.43):
            block(-1.06,y+dy,6.541,.122,.906,.108,'SC_DarkTimber')
            for p in vertices[-8:]:
                q = rotation.transposed()@(p-origin)
                p.z += (q.y-y-dy)*(.72 if dy>0 else -.72)
    for j in range(16):
        block(-1.115,11.554+.442*j,4.38,.17,.114,.181,'SC_DarkTimber')
    for y in (11.39,18.37):
        for j in range(6):
            block(-.15-j*.157,y,4.939,.038,.036,.891,'SC_DarkTimber')
        block(-.585,y,5.421,1.051,.091,.083,'SC_DarkTimber')
elif rank == '178':
    name = "Beta Mu • rectangular gable sash and lintel"
    origin = Vector((808.0693,-414.8311,0))
    rotation = Matrix.Rotation(math.radians(-19.3596),3,'Z')
    origin += rotation@Vector((-8.088,20.634,0))
    rotation = rotation@Matrix.Rotation(-.05891,3,'Z')
    # Preserve the arch backing behind a square-headed timber insert.
    block(-.073,0,11.662,.118,1.546,.873,'BT_Brick')
    block(-.144,0,11.258,.053,1.444,.097,'BT_Limestone')
    for y in (-.588,.588):
        block(-.053,y,10.711,.16,.08,1.136,'BT_CreamTrim')
    for j in range(5):
        block(-.077,-.394+.197*j,10.692,.047,.029,1.034,'BT_CreamTrim')
    for z in (10.209,10.534,10.858,11.186):
        block(-.083,0,z,.051,1.11,.032,'BT_CreamTrim')
    for side in (-1,1):
        for j in range(3):
            block(-.094,side*(.684+.049*(j%2)),10.395+.343*j,.084,.133+.098*(j%2),.124,'BT_Limestone')
    reflective(materials['BT_Glass'],(.078,.088,.097),.45)
    tree = materials['BT_PortalMahogany'].node_tree
    port = next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[0]
    if port.is_linked:
        tone = tree.nodes.new('ShaderNodeHueSaturation')
        tone.inputs['Value'].default_value = .34
        tree.links.new(port.links[0].from_socket,tone.inputs['Color'])
        tree.links.new(tone.outputs[0],port)
    else:
        port.default_value = (.079,.033,.015,1)

elif rank == '181':
    name = "Hull • field entrance flashing and cladding returns"
    origin = Vector((-.050806,-2.013703,0))
    rotation = Matrix.Rotation(math.radians(-1.446215),3,'Z')
    reflective(materials['HULL_Glass_Exterior'],(.057,.091,.115),.62)
    for y,z,w in [(-5.712,2.24,1.852),(-2.1,3.48,3.61)]:
        block(-6.642,y,z+.054,.205,w+.195,.079,'HULL_Metal_SilverCoping')
        block(-6.741,y,z+.019,.034,w+.202,.059,'HULL_Metal_CharcoalFlat')
        for s in (-1,1):
            block(-6.573,y+s*(w/2+.027),z/2+.042,.088,.071,z-.083,'HULL_Metal_CharcoalFlat')
    for y in (-6.2,-5.22):
        for z in (.78,1.298):
            block(-6.645,y,z,.174,.037,.042,'HULL_Metal_Chrome')
        block(-6.738,y,1.039,.034,.033,.556,'HULL_Metal_Chrome')
    for i in range(76):
        y = -7.88+i*.207
        bottom = 3.64 if -3.99<y<-.21 else 2.42 if -6.79<y<-4.66 else .086
        if bottom < 4.25:
            block(-6.573,y,(4.25+bottom)/2,.025,.026,4.25-bottom,'HULL_Metal_CharcoalFlat')
        block(-6.573,y,6.07,.025,.026,2.32,'HULL_Metal_CharcoalFlat')
elif rank == '182':
    name = "Phi Kappa Sigma • paired shutter hardware and raised sills"
    origin = Vector((875.564,-209.969,0))
    rotation = Matrix.Rotation(math.radians(-22.0016),3,'Z')
    reflective(materials['PKS_Glass'],(.054,.068,.086),.53)
    for y in (13,15.6,18.2,26.44,29.04,31.64):
        for low,high in ((1.17,2.73),(4.51,6.05),(7.77,8.91)):
            block(10.391,y,low-.103,.216,1.186,.074,'PKS_Limestone')
            for s in (-1,1):
                for z in (low+.123,high-.123):
                    block(10.388,y+s*.789,z,.033,.351,.032,'PKS_DarkBronze')
                    block(10.367,y+s*.625,z,.052,.051,.089,'PKS_DarkBronze')

elif rank == '184':
    name = "UPOF • roof edge folds and west drainage"
    origin = Vector((95.6748,-1064.2407,0))
    rotation = Matrix.Rotation(math.radians(.3147),3,'Z')
    reflective(materials['Glazing_Clear'],(.087,.145,.18),.36)
    for x,z in [(.065,8.266),(18.116,9.857)]:
        block(x,12.02,z,.122,23.94,.069,'Ext_Soffit_Alum')
        for i in range(1,10):
            block(x,2.4*i,z,.133,.042,.084,'Ext_RTU_Galv')
    for y in (.064,23.976):
        block(9.09,y,9.068,18.055,.11,.115,'Ext_Soffit_Alum')
        for p in vertices[-8:]:
            p.z += ((rotation.transposed()@(p-origin)).x-9.09)*1.592/18.04
    block(.036,12.02,8.15,.134,23.88,.035,'Ext_RTU_Galv')
    block(-.021,12.02,8.199,.025,23.88,.104,'Ext_RTU_Galv')
elif rank == '189':
    name = "Purdue Village • office transom and connector flashing"
    origin = Vector((-869.69233,-797.562046,0))
    rotation = Matrix.Rotation(math.radians(45.292851),3,'Z')
    reflective(materials['PVAB_Glass_Arch'],(.027,.036,.034),.8)
    for y in (16.82,17.88,18.945):
        block(16.302,y,2.249,.098,1.054,.05,'PVAB_BronzeFrame')
        block(16.308,y,.16,.11,1.034,.099,'PVAB_SteelGalv')
        for s in (-1,1):
            block(16.299,y+s*.48,1.225,.065,.023,2.044,'PVAB_BronzeFrame')
    for j in range(5):
        block(16.368,16.818+j*1.061,2.951,.235,1.054,.047,'PVAB_TrimWhite')
    for j in range(18):
        block(-32.66+1.65*j,15.608,5.143,1.644,.092,.099,'PVAB_SteelGalv')
    # The office photo shows a shaded, glazed entrance at the end of a
    # narrow walk, pale fluted panels, a lawn and low pink/cream borders.
    # Keep the existing monument outside the documented clear sight line.
    shell = bpy.data.objects['PVAB_Exterior_Shell']
    shift = shell.matrix_world.inverted().to_3x3() @ (rotation @ Vector((0,5.6,0)))
    for v in shell.data.vertices:
        q = rotation.transposed() @ (shell.matrix_world @ v.co-origin)
        if 22.15 < q.x < 23.47 and 22.11 < q.y < 24.72 and q.z<1.66:
            v.co += shift
    block(17.53,19.30,2.931,2.442,6.13,.053,'PVAB_TrimWhite')
    lawn = materials.new('PVAB • fescue')
    next(n for n in lawn.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[0].default_value=(.154,.243,.048,1)
    block(24.19,27.091,-.036,7.8,10.47,.084,lawn.name)
    block(24.65,17.51,-.036,6.68,3.66,.084,lawn.name)
    block(19.451,22.105,-.006,1.854,.493,.062,'PVAB_Mulch')
    for j in range(24):
        y=22.25+.391*j
        for i in range(3):
            x=19.51+.26*i
            z=.155+.053*math.sin(j*5+i)
            block(x,y,z/2,.029,.028,z,'PVAB_FoliageDark')
            block(x,y,z,.16,.166,.111,'PVAB_FoliageMid')
            for dx,dy in [(-.051,.046),(.056,-.039),(.036,.058)]:
                block(x+dx,y+dy,z+.068,.061,.065,.048,'PVAB_FlowerPink' if j<12 else 'PVAB_FlowerCream')
    for j,(x,y,h,w) in enumerate([(20.2,16.4,6.65,2.22),(21.8,17.64,1.64,.91),(20.52,17.2,1.28,.745),(19.29,28.3,1.14,.63)]):
        specimen(x,y,.01,h,w,'PVAB_PineBark','PVAB_FoliageMid','PVAB_FoliageDark',189+j)
    for j in range(6):
        block(17.47+j*1.873,20.6,.031,.011,2.494,.007,'PVAB_SteelDark')
    for j in range(15):
        block(16.767,16.036+.423*j,3.546,.049,.045,1.067,'PVAB_MetalPale')
    block(16.79,20.49,3.46,.18,.491,.069,'PVAB_BronzeFrame')
elif rank == '194':
    name = "Tri Delta • slatted blinds beneath the fanlights"
    rotation = Matrix.Rotation(math.radians(-4.98),3,'Z')
    reflective(materials['DDD_Glass'],(.038,.067,.082),.14)
    courses('DDD_BuffBrickLower',(.55,.392,.295),(.496,.352,.26),(.43,.321,.259))
    for x in (-19.20,-13.30,-8.35,-5.55,5.75,8.25,13.10,19.10):
        y = -13.254 if abs(x)>10 else -6.884
        # White slatted blinds behind the existing radial muntins.
        for j in range(27 if abs(x)>10 else 19):
            block(x,y+.066,2.458-.0615*j,1.305,.051,.026,'DDD_WhiteTrim')
            for point in vertices[-8:]:
                q = rotation.transposed()@point
                point.z += .39*(q.y-y-.066)
        for offset in (-.449,.449):
            block(x+offset,y+.089,1.653,.014,.012,1.676,'DDD_WhiteTrim')
        for offset in (-.331,0,.331):
            block(x+offset,y,1.635,.021,.025,1.718,'DDD_WhiteTrim')
        block(x,y-.193,.715,1.559,.215,.068,'DDD_Limestone')
elif rank == '200':
    name = "Alpha Phi • precast bay drips and terrace mullion caps"
    origin = Vector((-1138.0775,757.0302,0))
    rotation = Matrix.Rotation(math.atan2(-.60574477,.79565902),3,'Z')
    reflective(materials['Mat_Glass_Arch'],(.032,.047,.059),.62)
    shell = bpy.data.objects['Ext_Waffle_Trim']
    for f in shell.data.polygons:
        if f.normal.z>.1:
            continue
        pts = [rotation.transposed()@(shell.matrix_world@shell.data.vertices[i].co-origin) for i in f.vertices]
        (a,b),(c,d),(e,g) = [(min(w),max(w)) for w in zip(*pts)]
        if abs(d-c)<.004 and d>30.91 and b-a>.58 and g-e>.21:
            block((a+b)/2,d+.015,e+.028,b-a,.037,.048,'Mat_Cream_Precast')
        if abs(b-a)<.004 and a>28.1 and d-c>.58 and g-e>.21:
            block(b+.015,(c+d)/2,e+.028,.037,d-c,.048,'Mat_Cream_Precast')

    for x in (5.31,8.16,11.48,14.77,18.08,21.36,23.89):
        block(x,33.166,3.303,.021,.039,.279,'Mat_Brushed_Aluminum')
    block(14.605,33.179,3.174,18.807,.068,.061,'Mat_Cream_Precast')
    terrace = bpy.data.objects['Ext_Terrace_Canopy']
    railing = terrace.data.materials.find('Mat_Bronze_Aluminum')
    silver = len(terrace.data.materials)
    terrace.data.materials.append(materials['Mat_Brushed_Aluminum'])
    for f in terrace.data.polygons:
        if f.material_index == railing:
            center = rotation.transposed()@(terrace.matrix_world@f.center-origin)
            if center.z>3.48 and center.y>30.9 and center.x<24.05:
                f.material_index = silver

    specimen(26.35,29.82,.14,4.85,1.43,'Mat_Walnut_Dark','Mat_Shrub_Foliage','Mat_Shrub_Dark',601)

elif rank == '202':
    name = "Alpha Chi • dark sash rails and limestone stool profiles"
    reflective(materials['AXO_Glass_Exterior'],(.065,.079,.086),.42)
    courses('AXO_Brick_HeritageRed',(.262,.07,.036),(.152,.039,.026),(.314,.231,.167))
    for origin,rotation,w,h in panes('AXO_ExteriorGlazing','AXO_Glass_Exterior'):
        if 1.86<h<2 and w<1.3:
            block(0,0,.051,w,.073,.053,'AXO_Window_BlackFrame')
            block(0,0,-h/2-.087,w+.23,.435,.052,'AXO_IndianaLimestone')
            for x in (-w/2+.017,w/2-.017):
                block(x,0,0,.028,.081,h,'AXO_Window_BlackFrame')
elif rank == '216':
    name = "Evans • parking court lintels and paired sash heads"
    rotation = Matrix.Rotation(math.radians(-21.8),3,'Z')
    reflective(materials['ES_Glass'],(.082,.125,.153),.47)
    for x in (-12.2,-8.8,-5.6,1.4,5.2,9):
        for z,w,h in ((1.78,1.044,1.484),(5.06,.964,1.284)):
            block(x,-8.017,z+h/2+.113,w+.304,.177,.087,'ES_Limestone')
            block(x,-8.059,z-h/2-.085,w+.249,.218,.062,'ES_Limestone')
            block(x,-7.86,z,w,.054,.041,'ES_WhiteTrim')
elif rank == '219':
    name = "Schowe • bronze casement rails and projecting limestone"
    reflective(materials['SCHO_Glass_Arch'],(.038,.049,.044),.59)
    reflective(materials['SCHO_Glass_Frosted'],(.131,.156,.169),.77)
    for origin,rotation,w,h in panes('SCHO_Exterior_Glass','SCHO_Glass_Arch'):
        if 1.2<h<1.7 and .72<w<1.82:
            block(0,0,-h/2-.067,w+.192,.397,.081,'SCHO_Limestone_Trim')
            block(0,0,.11*h,w,.053,.034,'SCHO_Bronze_Frame')
            if w>1.22:
                block(0,0,0,.039,.063,h,'SCHO_Bronze_Frame')
elif rank == '220':
    name = "Theta Chi • white divided lights and sill returns"
    courses('TC_Brick_Red',(.493,.102,.041),(.276,.061,.021),(.416,.269,.182))
    reflective(materials['TC_Glass_Clear'],(.076,.112,.151),.56)
    for origin,rotation,w,h in panes('TC_Ext_Glazing','TC_Glass_Clear'):
        if 1.15<h<1.76 and .9<w<1.4 and origin.z>1.35:
            for j in range(1,4 if w>1.34 else 3):
                block(w*(j/(4 if w>1.34 else 3)-.5),0,0,.022,.049,h,'TC_Trim_White')
            for j in (-1,0,1):
                block(0,0,j*h/4,w,.049,.022,'TC_Trim_White')
            block(0,0,-h/2-.061,w+.118,.34,.048,'TC_Limestone_Trim')

elif rank == '223':
    name = "Joyful Journey • sidelights and painted entry millwork"
    origin = Vector((-82.486,2060.834,0))
    rotation = Matrix.Rotation(math.radians(17.875),3,'Z')
    reflective(materials['JJ_Glass'],(.035,.062,.071),.63)
    for key,color in [('JJ_BarnRedShutter',(.219,.022,.035)),('JJ_WhiteTrim',(.87,.861,.785)),
                      ('JJ_WarmWoodDoor',(.074,.019,.014))]:
        tree = materials[key].node_tree
        next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[0].default_value=(*color,1)
    for x in (-.742,.742):
        block(x,-.061,1.208,.119,.118,2.157,'JJ_WhiteTrim')
        block(x,-.074,.249,.16,.15,.214,'JJ_WhiteTrim')
        block(x,-.078,2.18,.157,.155,.106,'JJ_WhiteTrim')
    block(0,-.071,2.298,1.654,.159,.088,'JJ_WhiteTrim')
    for x in (-.354,.354):
        for dx in (-.255,.255):
            block(x+dx,-.058,.58,.028,.031,.644,'JJ_WarmWoodDoor')
        for z in (.258,.902):
            block(x,-.058,z,.538,.031,.032,'JJ_WarmWoodDoor')
elif rank == '224':
    name = "Zundo • operatory sill pans and bronze glazing stops"
    reflective(materials['Zundo_Glass_Clear'],(.065,.104,.11),.51)
    for origin,rotation,w,h in panes('Zundo_Exterior_Glazing','Zundo_Glass_Clear'):
        if 1.12<h<1.18:
            block(0,0,-h/2-.084,w+.232,.431,.061,'Zundo_Limestone')
            for x in (-w/2+.019,w/2-.019):
                block(x,0,0,.039,.055,h,'Zundo_Bronze_Window_Frame')
            block(0,0,h/2-.018,w,.053,.035,'Zundo_Bronze_Window_Frame')
elif rank == '225':
    name = "Riverside • five road bays and stepped sill caps"
    reflective(materials['Mat_RCC_ClearGlass'],(.057,.085,.109),.49)
    for i in range(5):
        for level in ('Low','Up_Bot','Up_Top'):
            key = f'Glazing_N{i}_{level}'
            for origin,rotation,w,h in panes(key,'Mat_RCC_ClearGlass'):
                if level != 'Up_Top':
                    block(0,0,-h/2-.058,w+.185,.382,.069,'Mat_RCC_Limestone')
                block(0,0,h/2-.021,w,.076,.044,'Mat_RCC_WhiteTrim')
                for s in (-1,1):
                    block(s*(w/2-.017),0,0,.032,.072,h,'Mat_RCC_WhiteTrim')
elif rank == '226':
    name = "Grand View • ash sash liners and limestone drip profiles"
    reflective(materials['COTT_Window_ClearGlass'],(.081,.105,.099),.37)
    for origin,rotation,w,h in panes('COTT_Exterior_Windows_Doors_Trim','COTT_Window_ClearGlass'):
        if origin.z>1.3 and h<1.38:
            block(0,0,h/2-.016,w,.062,.034,'COTT_Blonde_Ash_HorizMillwork')
            for x in (-w/2+.013,w/2-.013):
                block(x,0,0,.031,.061,h,'COTT_Blonde_Ash_Millwork')
            if origin.z<1.8:
                block(0,0,-h/2-.081,w+.188,.431,.058,'COTT_Bedford_Limestone')
    # Library board report, page 24. The freestanding sign faces the ramp approach.
    origin = Vector((394.065,1472.939,0))
    rotation = Matrix.Rotation(math.radians(36.65),3,'Z')
    origin += rotation @ Vector((10.25,-4.65,0))
    rotation = rotation @ Matrix.Rotation(math.radians(70),3,'Z')
    enamel = bpy.data.materials.new("Grand View • green sign enamel")
    next(n for n in enamel.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[0].default_value=(.019,.19,.144,1)
    for x in (-.68,.68):
        block(x,0,.666,.097,.097,1.332,enamel.name)
        for i in range(4):
            block(x,0,1.351+i*.031,.091-.019*i,.091-.019*i,.032,enamel.name)
    block(0,0,.819,1.269,.057,.78,enamel.name)
    for x in (-.59,.59):
        block(x,-.032,.82,.025,.012,.77,'COTT_White_EaveSoffit')
    for label,z,size in [("CARETAKER’S",1.054,.139),("COTTAGE",.88,.142),("W. L. History Center",.555,.087)]:
        font = bpy.data.curves.new(label,'FONT')
        font.body, font.size, font.align_x = label,size,'CENTER'
        ob = bpy.data.objects.new(label,font)
        collection.objects.link(ob)
        bpy.context.view_layer.update()
        lettering = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        start = len(vertices)
        vertices.extend(origin+rotation@Vector((v.co.x,-.038,z+v.co.y)) for v in lettering.vertices)
        for poly in lettering.polygons:
            faces.append(tuple(start+i for i in poly.vertices))
            indices.append(slots.index('COTT_White_EaveSoffit'))
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.meshes.remove(lettering)
        bpy.data.curves.remove(font)
elif rank == '227':
    name = "Provenance 005 • black meeting rails and roller shades"
    reflective(materials['P05_Glass_Ext'],(.063,.082,.09),.39)
    for j,(origin,rotation,w,h) in enumerate(panes('P05_Exterior_Glazing','P05_Glass_Ext')):
        if h<.72 or w<.81:
            continue
        block(0,0,h/2-.019,w,.075,.038,'P05_Metal_Black')
        for x in (-w/2+.016,w/2-.016):
            block(x,0,0,.032,.072,h,'P05_Metal_Black')
        if 1.74 < origin.z%3 < 2.45:
            depth = .156+.095*((j//4)%5)
            inside = 1 if (rotation.transposed()@(Vector((-1548,-453,0))-origin)).y>0 else -1
            block(0,inside*.089,(h-depth)/2,w-.059,.019,depth,'P05_Wall_White')
            block(0,inside*.089,h/2-depth,w-.04,.032,.027,'P05_Metal_Black')
    # Building F lies between E and G on the county sheet. Only the four
    # central residential gables belong here, not the corner storefronts.
    origin = Vector((-1548.4065,-457.2112,0))
    rotation = Matrix.Rotation(math.radians(-.09818),3,'Z')
    site = bpy.data.objects['P05_Site_Hardscape']
    # Keep the tree pits fixed. The young trees in the full street photograph
    # clear the upper windows and sit well below the eaves.
    tree_vertices = {i for f in site.data.polygons
                     if site.data.materials[f.material_index].name.startswith(('P05_Bark','P05_Foliage'))
                     for i in f.vertices}
    for i in tree_vertices:
        v = site.data.vertices[i]
        p = rotation.transposed() @ (site.matrix_world @ v.co-origin)
        x = min((-22.5,-13.6,-4.7,4.1,13.0),key=lambda dx:abs(p.x-dx))
        y = -13.2 if x == -22.5 else -13.4
        if p.z<.9 and (abs(p.y-y)>.24 or abs(p.x-x)>.25):
            continue
        base = Vector((x,y,0))
        v.co = site.matrix_world.inverted() @ (origin+rotation @ (base+(p-base)*.626))
    for x in (-10.775,-1.925,6.925,15.775):
        # Narrow recessed slots beneath the south ridge caps.
        block(x,-9.634,10.22,.448,.039,1.489,'P05_Metal_Black')
        for j in range(17):
            block(x,-9.673,9.56+j*.082,.411,.061,.019,'P05_Door_Charcoal')
        for side in (-1,1):
            block(x+side*.235,-9.652,10.22,.031,.099,1.509,'P05_Metal_Black')
    for x in (-6.35,2.50,11.35):
        block(x,-9.731,4.53,.103,.119,8.905,'P05_Metal_Black')
        block(x,-9.747,8.906,.289,.201,.19,'P05_Metal_Black')
        for z in (.365,3.01,6.01,8.55):
            block(x,-9.503 if x==2.50 else -9.617,z,.149,.513 if x==2.50 else .325,.043,'P05_Door_Charcoal')
elif rank == '228':
    name = "Family Express • storefront head channels and sill pans"
    reflective(materials['Mat_Glass_ClearVision'],(.047,.095,.125),.58)
    for origin,rotation,w,h in panes('FEXP_Exterior_StorefrontGlazingAndDoors','Mat_Glass_ClearVision'):
        if 1.57<h<1.91:
            block(0,0,-h/2-.024,w+.02,.146,.054,'Mat_Metal_Aluminum')
            block(0,0,h/2+.022,w,.117,.05,'Mat_Metal_DarkCharcoal')
            for x in (-w/2+.012,w/2-.012):
                block(x,0,0,.022,.083,h,'Mat_Metal_Aluminum')

elif rank == '232':
    import bmesh
    import random
    name = "Haas • west areaway planting and scored walk"
    origin = Vector((-26.224,11.965,0))
    rotation = Matrix.Rotation(.0071,3,'Z')
    rng = random.Random(232)
    for key,color in [('Haas • Boxwood',(.083,.184,.025)),('Haas • Soil',(.071,.041,.029))]:
        m = materials.new(key)
        next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[0].default_value=(*color,1)
    for side in (-1,1):
        # The existing limestone cheeks fall a metre towards the street.
        block(-2.5,side*4.22,.3,4.98,4.59,.6,'Haas • Soil')
        for v in vertices[-4:]:
            v.z += .97*(v.x+31.27)/5.1
        block(-5.08,side*4.22,.325,.19,4.62,.65,'Limestone trim')
        block(-5.08,side*4.22,.686,.23,4.68,.082,'HAAS_New_Bedford_Limestone')
        for row in range(4):
            for j in range(4):
                x = -4.38+row*1.09
                y = side*(2.52+j*1.108)
                center = Vector((x,y,.88+.19*(x+5)))
                bm = bmesh.new()
                bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.76)
                bm.verts.index_update()
                start = len(vertices)
                for v in bm.verts:
                    p = v.co*rng.uniform(.93,1.08)
                    p.z = min(p.z,.42)*.87
                    vertices.append(origin+rotation@(center+p))
                for f in bm.faces:
                    faces.append(tuple(start+v.index for v in f.verts))
                    mat = 'Haas • Boxwood' if rng.random()<.32 else 'Haas • Foliage'
                    if mat not in slots:
                        slots.append(mat)
                    indices.append(slots.index(mat))
                bm.free()
    for x in (-5.91,-7.40):
        for j in range(-4,5):
            block(x,j*1.48,.014,1.481,1.471,.117,'Limestone trim')

elif rank == '808':
    name = "ADM • corrugated teaching wing and recessed entry"
    prefix = 'purdue_adm_agricultural_innovation_center | '
    rotation = Matrix.Rotation(math.radians(-.106),3,'Z')
    reflective(materials[prefix+'Glass'],(.017,.017,.016),.82)
    block(11.373,-19.837,2.467,2.616,.304,.043,prefix+'Graphite')
    block(11.373,-19.978,2.426,2.6,.034,.056,prefix+'Graphite')
    for x in (10.293,12.453):
        block(x,-19.837,.083,.225,.225,.166,prefix+'Concrete')
        block(x,-19.837,.181,.191,.207,.03,prefix+'Graphite')
    # The Purdue calendar shows a ribbed teaching range with a flush eave,
    # recessed entry and isolated square lights. Retain the vestibule and slab.
    import bmesh
    front = bpy.data.objects['Front range | classroom and conference suite']
    bm = bmesh.new()
    bm.from_mesh(front.data)
    to_local = rotation.transposed() @ front.matrix_world.to_3x3()
    offset = rotation.transposed() @ front.matrix_world.translation
    remove = []
    original_verts = list(bm.verts)
    for i in range(0,len(original_verts),8):
        group = original_verts[i:i+8]
        pts = [to_local @ v.co + offset for v in group]
        if max(p.y for p in pts)<-15.39 or min(p.y for p in pts)<-16.4:
            remove.extend(group)
    bmesh.ops.delete(bm,geom=remove,context='VERTS')
    bm.to_mesh(front.data)
    bm.free()
    def enamel(key,color):
        m=materials[prefix+key]
        next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[0].default_value=(*color,1)
        m.diffuse_color=(*color,1)
    enamel('Brick',(.52,.386,.286))
    enamel('Limestone',(.467,.346,.268))
    enamel('Metal roof',(.321,.164,.12))
    # Sign stands in the verge, away from the recessed entry walk.
    move = rotation @ Vector((6.95,-9.6,0))
    sign = bpy.data.objects['Approach | freestanding identification and concrete walk']
    for v in list(sign.data.vertices)[8:]:
        v.co += sign.matrix_world.inverted().to_3x3() @ move
    for label in ('PURDUE UNIVERSITY','ADM','AGRICULTURAL','INNOVATION','CENTER','Research Machining Services'):
        bpy.data.objects[label].location += move
    for j,v in enumerate(vertices):
        vertices[j] = v+move
    siding = prefix+'Brick'
    shadow = prefix+'Limestone'
    dark = prefix+'Graphite'
    glass = prefix+'Glass'
    def sheet(a,b,low,high):
        block((a+b)/2,-15.59,(low+high)/2,b-a,.254,high-low,siding)
        for j in range(150):
            x = -9.51+j*.306
            if a+.02<x<b-.02:
                block(x,-15.736,(low+high)/2,.036,.048,high-low,shadow)
    for start,end,centers in [(-9.59,14.923,(-6.9,-1.1,4.7,10.5)),(17.973,31.51,(21.1,25.55,29.9))]:
        cursor=start
        for x in centers:
            sheet(cursor,x-.86,0,4.02)
            sheet(x-.86,x+.86,0,1.17)
            sheet(x-.86,x+.86,2.88,4.02)
            block(x,-15.625,2.025,1.72,.051,1.71,glass)
            for side in (-1,1):
                block(x+side*.833,-15.643,2.025,.054,.19,1.71,dark)
                block(x,-15.643,2.025+side*.829,1.66,.19,.053,dark)
            block(x,-15.742,1.139,1.79,.174,.052,shadow)
            cursor=x+.86
        sheet(cursor,end,0,4.02)
    sheet(14.923,17.973,2.913,4.02)
    # The lower roof meets the ribbed high-bay wall below its eave.
    roof = bpy.data.objects['Roof | main span']
    for v in roof.data.vertices:
        world = roof.matrix_world @ v.co
        local = rotation.transposed() @ world
        if local.y < -7.95:
            world.z -= .117 * max(0,local.y+15.91)
            v.co = roof.matrix_world.inverted() @ world
    for x in (-9.493,31.416):
        block(x,-11.88,4.049,.183,7.512,.105,shadow)
    for j in range(299):
        block(-45.58+j*.306,-8.43,4.875,.035,.078,1.54,shadow)
    for x in (5.28,21.28,28.11):
        block(x,-15.866,3.464,.52,.322,.154,dark)
        block(x,-15.91,3.382,.467,.249,.032,prefix+'Lighting')
    block(10.96,-15.792,4.052,41.28,.19,.104,prefix+'Metal roof')
    for x in (-3.9,1.6,7.28,13.05,18.95,24.68,30.38):
        block(x,-16.47,.077,1.89,.196,.154,prefix+'Concrete')
    for x in (-3.85,12.58,24.155):
        block(x,-15.825,1.983,.134,.134,3.966,shadow)
    block(-3.13,-16.09,.428,.88,.631,.856,prefix+'Porcelain')
    for j in range(11):
        block(-3.13,-16.413,.154+j*.045,.693,.026,.024,dark)
    # Separate the grassy sign verge and gravel apron from the entry path.
    for key,light,deep,scale in [('Verge',(.189,.278,.052),(.077,.108,.024),8),
                                 ('Gravel',(.48,.445,.411),(.25,.225,.206),34)]:
        mat = materials.new(prefix+key)
        tree = mat.node_tree
        bsdf = next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
        noise = tree.nodes.new('ShaderNodeTexNoise')
        tree.links.new(tree.nodes.new('ShaderNodeNewGeometry').outputs['Position'],noise.inputs[0])
        noise.inputs['Scale'].default_value=scale
        blend = tree.nodes.new('ShaderNodeMixRGB')
        blend.inputs[1].default_value=(*light,1)
        blend.inputs[2].default_value=(*deep,1)
        tree.links.new(noise.outputs['Fac'],blend.inputs[0])
        tree.links.new(blend.outputs[0],bsdf.inputs[0])
    block(10.97,-22.082,-.044,41.09,12.706,.102,prefix+'Gravel')
    block(10.97,-29.89,-.047,41.09,2.904,.117,prefix+'Verge')
    for x in (7.39,24.03):
        block(x,-16.001,.011,6.84,.493,.021,prefix+'Verge')
    for x in (19.14,19.692):
        block(x,-16.416,1.39,.044,.042,2.78,dark)
    block(19.416,-16.442,2.312,.681,.047,1.017,dark)
    for z in (2.112,2.554):
        block(19.416,-16.472,z,.592,.023,.367,prefix+'Porcelain')
        for i in range(3):
            block(19.416,-16.49,z+.089-i*.067,.423-.041*i,.013,.024,dark)
elif rank == '811':
    name = "Crew • north roll-up guides, door hardware and awning sash"
    prefix = 'purdue_crew_boathouse | '
    rotation = Matrix.Rotation(math.radians(-.331),3,'Z')
    for x in (-16.299,-8.679,-1.069,6.041,15.681):
        for s in (-1,1):
            block(x+s*2.347,19.446,2.08,.046,.111,3.74,prefix+'Graphite')
        for i in range(1,39):
            block(x,19.398,.218+i*.096,4.647,.017,.013,prefix+'Metal roof')
    bronze = materials.new('Crew • bronze door enamel')
    next(n for n in bronze.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs[0].default_value=(.185,.134,.114,1)
    for a,b in [(-20.464,-18.734),(-13.864,-11.114),(-6.244,-3.504),(1.366,3.606),(8.476,13.246),(18.116,20.966)]:
        block((a+b)/2,19.612,4.457,b-a,.176,.073,prefix+'Limestone')
    for x in (9.746,11.936):
        block(x,19.608,1.402,1.113,.037,2.405,bronze.name)
        block(x,19.635,.339,1.097,.027,.224,prefix+'Concrete')
        block(x+.437,19.665,1.14,.096,.065,.254,prefix+'Graphite')
        block(x+.375,19.713,1.14,.182,.052,.038,prefix+'Porcelain')
        block(x,19.692,2.882,.118,.106,.214,prefix+'Graphite')
    for x in (-12.875,-4.824,2.396,10.826):
        block(x,19.715,6.138,.86,.086,.064,prefix+'Graphite')
        block(x,19.749,5.678,1.027,.237,.072,prefix+'Metal roof')

mesh = bpy.data.meshes.new(name)
mesh.from_pydata(vertices,[],faces)
if rank == '178':
    uv = mesh.uv_layers.new(name='UVMap')
    for loop in mesh.loops:
        p = rotation.transposed()@(mesh.vertices[loop.vertex_index].co-origin)
        uv.data[loop.index].uv = (p.y+20.634,p.z)
for slot in slots:
    mesh.materials.append(materials[slot])
for face,index in zip(mesh.polygons,indices):
    face.material_index = index
mesh.update()
assert faces and not mesh.validate()
collection.objects.link(bpy.data.objects.new(name,mesh))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(dest).resolve()),compress=True)
