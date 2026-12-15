"""Original Herrick building. Pass -- output.blend to a9f8f4a0."""
import bpy,bmesh,hashlib,sys,math
from pathlib import Path
from mathutils import Matrix,Vector
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='a9f8f4a014bd5ce8df9ff4cb926d22694a6b1bb41849faed18fc3baaad055819'
anchor=bpy.data.objects['HERL_1919_Barn_Exterior']
mats=[bpy.data.materials[n] for n in ('black_steel','chrome','stainless','silver_alum','glass_clear','lamp_lab','dark_bronze')]
source=bmesh.new()
source.from_mesh(anchor.data)
for v in source.verts:
    x,y,z=anchor.matrix_world@v.co
    v.tag=-615.835<x<-614.8025 and -485.003<y<-484.853 and .027<z<2.218
assert all(len({v.tag for v in f.verts})==1 for f in source.faces)
dead=[v for v in source.verts if v.tag]
print(len(dead))
assert len(dead)==64
bmesh.ops.delete(source,geom=dead,context='VERTS')
source.to_mesh(anchor.data)
source.free()
bm=bmesh.new()
def place(name,xyz):
    global bm
    data=bpy.data.meshes.new('HERL '+name)
    for m in mats:data.materials.append(m)
    bm.to_mesh(data)
    bm.free()
    bm=bmesh.new()
    o=bpy.data.objects.new(data.name,data)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=Matrix.Translation(xyz)
    return o
def paint(vs,m):
    for v in vs:
        for f in v.link_faces:f.material_index=m
def box(x,y,z,w,d,h,m):
    mat=Matrix.Translation((x,y,z))@Matrix.Diagonal((w,d,h,1))
    paint(bmesh.ops.create_cube(bm,size=1,matrix=mat)['verts'],m)
def rod(a,b,r,m):
    axis=Vector(b)-Vector(a)
    mat=Matrix.Translation((Vector(a)+Vector(b))/2)@axis.to_track_quat('Z','Y').to_matrix().to_4x4()
    paint(bmesh.ops.create_cone(bm,segments=16,radius1=r,radius2=r,cap_ends=True,depth=axis.length,matrix=mat)['verts'],m)

# Portico leaf. The former kickplate started below the stone walk and mat.
width=1.014
for x in (.04,width-.04):
    box(x,-.04,1.064,.08,.08,2.128,3)
box(width/2,-.04,.104,width-.16,.08,.208,3)
box(width/2,-.04,2.011,width-.16,.08,.234,3)
box(width/2,-.04,1.051,width-.16,.02,1.686,4)
rod((.172,-.08,.969),(.172,0,.969),.021,2)
for side in (-1,1):
    y=-.04+side*.113
    for x in (.172,width-.044):
        rod((x,-.04+side*.04,.969),(x,y,.969),.016,2)
    rod((.172,y,.969),(width-.044,y,.969),.022,2)
box(.226,-.097,2.014,.337,.034,.106,6)
rod((.327,-.122,2.014),(.327,-.122,2.09),.017,1)
o=place('north entry',(-615.827,-484.92,.086))
o['campus_id']='herl/portico/entry'
o['campus_action'],o['campus_role']='swing','door'
o['campus_axis'],o['campus_open_deg']='Z',90.
# Continue the existing 25 mm saddle up to the interior floor.
box(0,0,0,1.03,.36,1,2)
for v in bm.verts:v.co.z=(.04-.03*v.co.y/.36) if v.co.z>0 else 0
place('entry saddle',(-615.315,-485.03,.025))

# Archive pbuildings:576 shows a fixed ladder and surface-mounted conduit
# turning the chamber corner, with bright lights at the boxes.
for x in (-.288,.288):
    box(x,.201,2.968,.043,.047,5.936,0)
    for z in (.32,1.58,2.84,4.1,5.36):
        box(x,.092,z,.038,.185,.04,0)
        box(x,.006,z,.104,.012,.16,6)
        for dz in (-.055,.055):
            rod((x,.012,z+dz),(x,.025,z+dz),.01,2)
for i in range(20):
    z=.24+.294*i
    rod((-.268,.201,z),(.268,.201,z),.017,0)
place('chamber access ladder',(-620.28,-535.81,.08))

for x in (-623.6,-617.3,-613.3):
    box(x,.06,4.62,.201,.12,.211,6)
    rod((x,.12,4.62),(x,.208,4.62),.076,2)
    rod((x,.208,4.62),(x,.297,4.62),.067,5)
    for dx in (-.06,.06):
        rod((x+dx,.19,4.69),(x+dx,.31,4.69),.006,0)
        rod((x+dx,.31,4.69),(x+dx,.31,4.55),.006,0)
    rod((x-.06,.31,4.55),(x+.06,.31,4.55),.006,0)
for a,b in ((-625,-623.7),(-623.5,-617.4),(-617.2,-613.4),(-613.2,-611.62)):
    rod((a,.044,4.62),(b,.044,4.62),.019,0)
for x in (-624.4,-622.14,-619.47,-618.53,-615.82,-614.16,-612.38):
    box(x,.032,4.62,.043,.064,.081,2)
rod((-613.3,.046,4.724),(-613.3,.046,6.6),.019,0)
rod((-625,.044,4.62),(-625+.044,5.6,4.62),.019,0)
place('chamber surface lighting',(0,-535.81,0))
# S04 and S05 show low clipped hedges under the paired windows outside
# the portico plus smaller, separated plantings in front of the plinths.
import random
rng=random.Random(146)
mats.extend(bpy.data.materials[n] for n in ('shrub_dark','shrub_green','shrub_olive','mulch'))
for side in (-1,1):
    box(side*10.52,0,.028,5.984,1.334,.056,10)
    for i in range(10):
        x=side*(7.99+i*.563)
        for j in (-1,1):
            height=rng.uniform(.813,.97)
            verts=bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1)['verts']
            faces={f for v in verts for f in v.link_faces}
            for v in verts:
                a,b,c=v.co
                def clip(t):return math.copysign(abs(t)**.56,t)
                v.co=(x+.422*clip(a),j*.25+.364*clip(b),.055+height*(.494+.498*clip(c)))
            for f in faces:
                f.material_index=rng.choice([8,8,9]) if f.calc_center_median().z>.61 else rng.choice([7,8])
    for i in range(5):
        x=side*(1.966+i*.662)
        rod((x,1.913,.008),(x,1.913,.21),.021,6)
        for j in range(5):
            a=math.tau*j/5
            pos=(x+.118*math.cos(a),1.913+.118*math.sin(a),rng.uniform(.18,.284))
            paint(bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.167,matrix=Matrix.Translation(pos))['verts'],rng.choice((7,8,9)))
place('north courtyard planting',(-614.575,-483.955,0))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
