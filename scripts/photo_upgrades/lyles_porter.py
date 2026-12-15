"""A.H. Ismail Center equipment, based on Purdue HHS inventory and photos."""
import hashlib
import math
import runpy
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix,Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==(
    '3202fe2495cc3e1348a73f13493d2e7bff26e9d9ece1319c01acb9a3556d74fe'
)
lib=runpy.run_path('modular/buildings/build_lyles_porter_hall_second_pass.py')
frame=Matrix.Rotation(lib['THETA'],4,'Z')
furn=bpy.data.objects['LYLE_Furniture_Clinics_Signs']
col=furn.users_collection[0]
bm=bmesh.new()
bm.from_mesh(furn.data)
local=frame.inverted() @ furn.matrix_world
# Remove the four box-deck treadmills and box weights. Keep their rack and bikes.
groups=[set() for i in range(4)]
weights=set()
for f in bm.faces:
    u,v,z=local@f.calc_center_median()
    m=furn.data.materials[f.material_index].name
    if 34.48<u<36.72 and .1<z<1.63:
        for j in range(4):
            if abs(v+26-3*j)<.501:
                groups[j].add(f)
    if 31.72<u<36.29 and -10.85<v<-10.42 and .53<z<1.03 and m in ('LYLE_Chrome','LYLE_Fabric_Charcoal'):
        weights.add(f)
print([len(g) for g in groups],len(weights))
assert len({len(g) for g in groups})==1 and len(groups[0])>60 and len(weights)==360
remove=weights.union(*groups)
assert all(g in remove for f in remove for v in f.verts for g in v.link_faces)
bmesh.ops.delete(bm,geom=list(remove),context='FACES')
bm.to_mesh(furn.data)
bm.free()
furn.data.update()

mats=[bpy.data.materials['LYLE_'+m] for m in ['Metal_DarkBronze','Steel_Stainless','Fabric_Charcoal',
      'Chrome','Screen_Clinical','Purdue_Gold','Trim_White','Carpet_Clinic','ServiceDoor_Red']]
black,steel,pad,chrome,lcd,gold,white,carpet,red=range(len(mats))
bm=bmesh.new()


def box(x,y,z,w,d,h,slot=black,angle=0,bevel=0):
    mat=Matrix.Translation((x,y,z))@Matrix.Rotation(angle,4,'Y')@Matrix.Diagonal((w,d,h,1))
    verts=bmesh.ops.create_cube(bm,size=1,matrix=mat)['verts']
    for v in verts:
        for f in v.link_faces:
            f.material_index=slot
    if bevel:
        bmesh.ops.bevel(bm,geom=list({e for v in verts for e in v.link_edges}),offset=bevel,
                        segments=2,affect='EDGES',material=slot)


def rod(a,b,r,slot=black,n=12):
    a,b=Vector(a),Vector(b)
    mat=Matrix.Translation((a+b)/2)@(b-a).to_track_quat('Z','Y').to_matrix().to_4x4()
    for v in bmesh.ops.create_cone(bm,segments=n,cap_ends=True,radius1=r,radius2=r,
                                   depth=(b-a).length,matrix=mat)['verts']:
        for f in v.link_faces:
            f.material_index=slot


def prototype(name):
    data=bpy.data.meshes.new('Ismail '+name)
    bm.to_mesh(data)
    bm.clear()
    for m in mats:
        data.materials.append(m)
    return data


def place(data,no,x,y,z=.107):
    obj=bpy.data.objects.new(f'{data.name} {no:02}',data)
    col.objects.link(obj)
    obj.parent=furn.parent
    obj.matrix_world=frame @ Matrix.Translation((x,y,z))
    obj['campus_role']='fitness_equipment'
    obj['equipment_type']=data.name[7:]
    return obj


def console(x,z):
    box(x,0,z,.104,.49,.325,black,.29,.024)
    box(x-.052,0,z+.015,.012,.419,.225,lcd,.29)
    box(x-.102,0,z-.157,.144,.504,.049,black,0,.014)
    for k in range(-2,3):
        box(x-.11,k*.082,z-.13,.046,.055,.01,red if not k else steel)


# Treadmill fleet, consoles facing the runner and the deck facing east.
box(0,0,.104,2.16,.91,.169,black,0,.041)
box(-.18,0,.194,1.72,.59,.029,pad)
box(.847,0,.231,.405,.754,.168,black,-.12,.039)
for side in (-1,1):
    y=side*.399
    box(-.11,y,.195,1.917,.101,.036,steel)
    for x in (-.9,.9):
        box(x,y,.022,.167,.082,.044)
    rod((.86,y,.2),(.613,y,1.16),.055,steel)
    rod((.62,y,1.04),(-.31,y,.94),.033)
    rod((.62,y,1.04),(.52,y*.58,1.04),.033)
    rod((.52,y*.58,1.04),(.28,y*.58,.974),.025,chrome)
    box(.586,y*.79,1.165,.24,.168,.088,black,0,.018)
    rod((.558,y*.8,1.2),(.558,y*.8,1.214),.058,pad)
box(.61,0,1.144,.103,.8,.083)
console(.62,1.40)
tread=prototype('treadmill')
for j in range(6):
    place(tread,j+1,35.6,-27.3+j*2.34)

for x in (-.71,.71):
    rod((x,-.348,.04),(x,.348,.04),.04)
box(0,0,.119,1.52,.118,.095,steel)
rod((.51,-.137,.353),(.51,.137,.353),.26,black,28)
rod((.47,0,.47),(.572,0,1.13),.054,steel)
console(.537,1.214)
box(-.39,0,.282,.22,.151,.24)
box(-.39,0,.453,.466,.47,.111,pad,0,.038)
box(-.659,0,.754,.105,.449,.552,pad,-.21,.039)
for side in (-1,1):
    y=side*.286
    rod((-.39,0,.319),(-.39,y,.47),.023,steel)
    rod((-.42,y,.47),(-.13,y,.496),.025)
    rod((.51,side*.135,.353),(.51,side*.158,.353),.108,chrome,20)
    rod((.51,side*.169,.353),(.51+side*.146,side*.169,.353),.018)
    box(.51+side*.146,side*.232,.353,.136,.126,.034)
recline=prototype('recline bike')
for j in range(3):
    place(recline,j+1,31.1,-16+j*1.62)

# Two graduated rows with horizontal chrome handles and hex heads.
for j in range(5):
    r=.048+j*.004
    rod((0,-.10,0),(0,.10,0),.014,chrome)
    for side in (-1,1):
        rod((0,.067*side,0),(0,.128*side,0),r,black,6)
    bell=prototype('hex dumbbell '+str(j+1))
    for row,(z,y) in enumerate(((.54,-10.72),(.88,-10.56))):
        for k in range(2):
            place(bell,2*row+k+1,31.85+(5*k+j)*.48,y,z+r*math.cos(math.pi/6))

# Rowing ergometer, with a supported monorail and fan cage.
box(-.246,0,.27,1.88,.084,.09,steel)
for x in (-1.076,.842):
    rod((x,-.286,.036),(x,.286,.036),.036)
    rod((x,0,.04),(x,0,.28),.034)
box(-.284,0,.34,.19,.136,.063)
box(-.284,0,.39,.255,.335,.069,pad,0,.023)
for side in (-1,1):
    box(.365,side*.136,.266,.308,.131,.025,black,-.81)
    box(.37,side*.136,.296,.069,.149,.039,steel,-.81)
rod((.61,0,.27),(.91,0,.49),.065)
rod((.904,-.088,.52),(.904,.088,.52),.231,black,32)
for side in (-1,1):
    y=side*.092
    rod((.904,y,.52),(.904,y+side*.006,.52),.19,steel,28)
    for i in range(12):
        a=i*math.pi/6
        rod((.904,y,.52),(.904+.189*math.cos(a),y,.52+.189*math.sin(a)),.006)
rod((.81,0,.707),(.56,0,.95),.021)
box(.539,0,.995,.04,.182,.156,black,.25)
box(.517,0,.999,.01,.141,.109,lcd,.25)
rod((.43,-.237,.63),(.43,.237,.63),.018)
rod((.43,0,.63),(.84,0,.52),.005,chrome)
place(prototype('rowing ergometer'),1,31.46,-28.3)

# Rack against the mirror, fine ribbed finish underfoot and panel grid.
mirror=bpy.data.materials['LYLE_Chrome'].copy()
mirror.name='Ismail silvered glass'
next(n for n in mirror.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Roughness'].default_value=.025
mats.extend([mirror,bpy.data.materials['LYLE_LED_Warm']])
for i in range(5):
    box(31.6+i*1.2,-10.242,1.52,1.193,.027,2.59,9)
for z in (.216,2.826):
    box(34,-10.247,z,6.03,.048,.023,steel)
for i in range(21):
    box(29+i*.62,-21.28,4.342,.016,21.98,.013,steel)
for i in range(36):
    box(35.15,-10.38-i*.62,4.341,12.94,.016,.012,steel)
for y in (-29.28,-19.36):
    for x in (31.17,36.75,39.85):
        box(x,y,4.323,1.24,.62,.022,white)
        box(x,y,4.304,1.16,.554,.018,10)
for x in (31.17,36.75):
    for y in (-29.28,-19.36):
        data=bpy.data.lights.new('Ismail troffer','AREA')
        data.shape='RECTANGLE'
        data.size=1.16
        data.size_y=.55
        data.energy=265
        obj=bpy.data.objects.new(f'Ismail lighting {x} {y}',data)
        col.objects.link(obj)
        obj.parent=furn.parent
        obj.matrix_world=frame @ Matrix.Translation((x,y,4.28))
fixtures=place(prototype('mirrors and ceiling grid'),1,0,0,0)
fixtures['campus_role']='fixtures'
finish=mats[carpet].copy()
finish.name='Ismail striped carpet'
nt=finish.node_tree
stripe=nt.nodes.new('ShaderNodeTexWave')
stripe.bands_direction='X'
stripe.inputs['Scale'].default_value=27
stripe.inputs['Distortion'].default_value=.07
color=nt.nodes.new('ShaderNodeValToRGB')
color.color_ramp.elements[0].color=(.082,.079,.075,1)
color.color_ramp.elements[1].color=(.255,.232,.204,1)
nt.links.new(next(n for n in nt.nodes if n.type=='TEX_COORD').outputs['Object'],stripe.inputs['Vector'])
nt.links.new(stripe.outputs['Fac'],color.inputs['Fac'])
nt.links.new(color.outputs['Color'],next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'])
mats[carpet]=finish

# Carpet stops at the clinic opening. No change to adjacent medical vinyl.
box(35.17,-21.24,.002,12.98,21.96,.004,carpet)
surface=place(prototype('exercise carpet'),1,0,0,.102)
surface['campus_role']='floor'
bm.free()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
