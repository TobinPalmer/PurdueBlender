"""427 Russell, Winter 2023 p.2 lounge. Run on 74ea4c2d with -- output.blend."""
import bpy, bmesh, math, sys, hashlib
from pathlib import Path
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='74ea4c2d30201f5dd943f7b3ff45e2a12b03fcd02ddfacb2a477417d27b5ed94'
frame=Matrix.Translation((-508.848457,162.412921,-2.15)) @ Matrix.Rotation(math.radians(1.421044),4,'Z')
anchor=bpy.data.objects['SK_InteriorFurnishings']
local=frame.inverted() @ anchor.matrix_world
bm=bmesh.new()
bm.from_mesh(anchor.data)
old=[]
for v in bm.verts:
    x,y,z=local@v.co
    if 16.75<x<19.25 and 7.55<y<10.32 and 0<z<1.27:
        old.append(v)
assert old and all(all(w in old for w in e.verts) for v in old for e in v.link_edges)
bmesh.ops.delete(bm,geom=old,context='VERTS')
bm.to_mesh(anchor.data)
bm.free()
anchor.data.update()
mats=[bpy.data.materials['SK_'+s] for s in
      ('DarkIron','WhiteTrim','WarmOak','Glass','Brass','CrestMaroon','WalnutWood','BookNavy','Porcelain')]
for name,rgb in [('Flax',(.32,.268,.216)),('Hide',(.49,.167,.047)),('Gilt',(.91,.58,.125)),('Anthracite',(.018,.015,.016))]:
    mat=bpy.data.materials.new('SK Lounge '+name)
    mat.diffuse_color=(*rgb,1)
    bs=mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=mat.diffuse_color
    bs.inputs['Roughness'].default_value=.43 if name=='Hide' else .66
    if name=='Gilt':
        bs.inputs['Metallic'].default_value=.45
    mats.append(mat)
def box(x,y,z,w,d,h,mat):
    m=Matrix.Translation((x,y,z)) @ Matrix.Diagonal((w,d,h,1))
    for v in bmesh.ops.create_cube(bm,size=1,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat


def rod(a,b,r,mat):
    axis=Vector(b)-Vector(a)
    m=Matrix.Translation((Vector(a)+Vector(b))/2) @ axis.to_track_quat('Z','Y').to_matrix().to_4x4()
    for v in bmesh.ops.create_cone(bm,segments=32 if r>.3 else 10,cap_ends=True,radius1=r,radius2=r,
                                   depth=axis.length,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat


def place(name,x,y,z,angle=0,data=None):
    if data is None:
        data=bpy.data.meshes.new(name)
        for mat in mats:
            data.materials.append(mat)
        bm.to_mesh(data)
        bm.free()
        data.update()
    o=bpy.data.objects.new(name,data)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=frame @ Matrix.Translation((x,y,z)) @ Matrix.Rotation(angle,4,'Z')
    return o


def round_edges(obj,width):
    mod=obj.modifiers.new('Piped edge','BEVEL')
    mod.width=width
    mod.segments=3


# Photo shows a dark field with broken ivory diamonds and a low cognac ottoman.
bm=bmesh.new()
box(0,0,.009,5.42,4.76,.014,12)
for col in range(-4,5):
    for row in range(-3,4):
        for r in (.27,.187,.064):
            for j in range(4):
                def point(i):
                    a=i*math.pi/2
                    return (.58*col+r*math.cos(a),.61*row+r*math.sin(a),.016)
                rod(point(j),point(j+1),.0085,1)
place('SK lounge diamond weave',15.91,9.74,0)
bm=bmesh.new()
for z,r in [(.196,.695),(.413,.71)]:
    rod((0,0,z-.098),(0,0,z+.098),r,10)
rod((0,0,.02),(0,0,.11),.57,6)
rod((0,0,.287),(0,0,.322),.69,6)
for i in range(8):
    a=i*math.pi/4
    rod((0,0,.51),(.685*math.sin(a),.685*math.cos(a),.51),.004,6)
round_edges(place('SK lounge stitched ottoman',15.91,9.74,0),.028)
bm=bmesh.new()
box(0,0,.219,2.55,.929,.23,9)
box(0,-.407,.54,2.53,.187,.674,9)
for side in (-1,1):
    box(side*1.165,.025,.428,.22,.85,.37,9)
    rod((side*1.177,-.416,.618),(side*1.177,.464,.618),.151,9)
    for y in (-.37,.37):
        box(side*1.12,y,.063,.086,.086,.104,6)
sofa=place('SK lounge south roll arm',15.91,7.97,0)
round_edges(sofa,.048)
round_edges(place('SK lounge north roll arm',15.91,11.51,0,math.pi,sofa.data),.048)
bm=bmesh.new()
box(0,0,-.087,.68,.754,.174,9)
box(0,-.324,.177,.682,.168,.418,9)
data=None
for row,(y,a) in enumerate([(8.054,0),(11.426,math.pi)]):
    for col in range(3):
        o=place(f'SK lounge cushion {row+1}.{col+1}',15.91+(col-1)*.698,y,.505,a,data)
        data=o.data
        round_edges(o,.055)
        o['campus_role'],o['campus_action']='seat','sit'
        o['campus_id']=f'sk/bum-room/sofa/{row+1}/{col+1}'

# Serif wall letters from the post-renovation photograph.
bm=bmesh.new()
def stroke(a,b,w,mat):
    dx,dz=b[0]-a[0],b[1]-a[1]
    m=Matrix.Translation(((a[0]+b[0])/2,-.015,(a[1]+b[1])/2)) @ Matrix.Rotation(-math.atan2(dz,dx),4,'Y')
    for v in bmesh.ops.create_cube(bm,size=1,matrix=m@Matrix.Diagonal((math.hypot(dx,dz),.044,w,1)))['verts']:
        for f in v.link_faces:
            f.material_index=mat
for a,b in [((-.84,.55),(-.08,.55)),((-.84,.59),(-.4,0)),((-.4,0),(-.84,-.57)),((-.84,-.54),(-.08,-.54)),
            ((.12,-.54),(.12,.54)),((.12,-.09),(.74,.55)),((.34,.125),(.78,-.55))]:
    stroke(a,b,.124,11)
for x in (.12,.73):
    for z in (-.55,.55):
        box(x,-.015,z,.295,.044,.081,11)
place('SK lounge gilt Sigma Kappa',16.24,13.846,1.6)
bm=bmesh.new()
for side in (-1,1):
    box(side*.768,0,1.045,.055,.446,2.07,2)
    box(side*.374,-.209,1.29,.69,.02,1.385,3)
    for x in (.018,.724):
        box(side*x,-.23,1.295,.033,.042,1.45,6)
    box(side*.375,-.209,.308,.72,.045,.544,2)
    rod((side*.076,-.224,.422),(side*.076,-.271,.422),.021,4)
for h in (.05,.57,1.05,1.53,2.047):
    box(0,0,h,1.51,.404,.043,2)
for h in (.598,1.078,1.558):
    for x in (-.56,-.21,.21,.56):
        box(x,0,h+.026,.146,.117,.052,6)
        rod((x,0,h+.052),(x,0,h+.186),.017,4)
        rod((x,0,h+.186),(x,0,h+.29),.077,4)
place('SK lounge trophy cabinet',13.31,13.573,0)
bm=bmesh.new()
for x in (-.202,.202):
    for y in (-.16,.16):
        box(x,y,.317,.022,.022,.617,0)
box(0,0,.639,.448,.375,.033,0)
box(.035,0,.664,.267,.18,.014,8)
place('SK lounge writing stand',17.48,8.86,0)

# The newsletter confirms the renovated fireplace and movie viewing.
# Its finish and the location of the screen follow the proposed west wall.
bm=bmesh.new()
box(.135,0,1.345,.26,2.50,2.68,6)
box(.36,0,.089,.66,2.37,.164,0)
box(.277,0,.567,.045,1.47,.81,12)
for side in (-1,1):
    box(.386,side*.902,.625,.254,.334,.914,1)
    box(.52,side*.902,.62,.032,.211,.788,9)
    box(.396,side*.902,.239,.293,.388,.132,1)
box(.379,0,1.067,.24,2.127,.178,1)
box(.42,0,1.192,.405,2.305,.089,2)
for i in range(3):
    rod((.376+i*.069,-.546,.242),(.376+i*.069,.546,.242),.034,6)
for j in range(-9,10):
    box(.49,.069*j,.415,.014,.012,.439,0)
box(.49,0,.635,.021,1.28,.023,0)
box(.307,0,1.90,.077,1.82,1.055,0)
box(.35,0,1.90,.012,1.753,.99,12)
place('SK lounge hearth and screen',12.126,9.74,0)
for i,(x,y) in enumerate([(15.67,12.45),(14.19,8.11),(16.08,9.76)]):
    bm=bmesh.new()
    rod((0,0,-.026),(0,0,0),.134,1)
    rod((0,0,-.03),(0,0,-.026),.107,8)
    fixture=place(f'SK lounge downlight {i+1}',x,y,2.698)
    lamp=bpy.data.lights.new(fixture.name,'AREA')
    lamp.energy=87
    lamp.shape='DISK'
    lamp.size=.32
    lamp.color=(1,.905,.79)
    obj=bpy.data.objects.new(fixture.name+' pool',lamp)
    anchor.users_collection[0].objects.link(obj)
    obj.parent=fixture
    obj.location=(0,0,-.04)

bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
