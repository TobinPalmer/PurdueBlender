"""VPTH 112 lecture AV and seat supports. Input bb266f37, pass -- output.blend."""
import bpy,bmesh,hashlib,sys,math
from pathlib import Path
from mathutils import Matrix,Vector
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='bb266f37baf12c4adb2508c131d42cd7c5ec60cb873ddd956fbab56d1c88886e'
frame=Matrix.Translation((-2.45,7.968,0))@Matrix.Rotation(-.0312,4,'Z')
anchor=bpy.data.objects['VPTH_L1_Furnishings_And_Labs']
def place(name,xyz,data,seat=False):
    o=bpy.data.objects.new('VPTH 112 '+name,data)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=frame@Matrix.Translation(xyz)
    if seat:
        o['campus_id']='vpth/112/'+name
        o['campus_action'],o['campus_role']='sit','seat'

mats=[bpy.data.materials[n] for n in ('iron_black','trim_oak','chrome','Campus finish cream','screen_dark',
                                      'Campus finish paper','Campus finish teal','Campus finish gold')]
def box(x,y,z,w,d,h,material):
    mat=Matrix.Translation((x,y,z))@Matrix.Diagonal((w,d,h,1))
    for v in bmesh.ops.create_cube(bm,size=1,matrix=mat)['verts']:
        for f in v.link_faces:f.material_index=material
def rod(a,b,r,m):
    v=Vector(b)-Vector(a)
    mat=Matrix.Translation((Vector(a)+Vector(b))/2)@v.to_track_quat('Z','Y').to_matrix().to_4x4()
    for pt in bmesh.ops.create_cone(bm,segments=12,radius1=r,radius2=r,cap_ends=True,depth=v.length,matrix=mat)['verts']:
        for f in pt.link_faces:f.material_index=m

def finish(name):
    mesh=bpy.data.meshes.new('VPTH 112 '+name)
    for m in mats:mesh.materials.append(m)
    bm.to_mesh(mesh)
    bm.free()
    return mesh

# Retain the exact upholstered profile, oak tablet and material slots of the
# first seat. Replace the thirty loose copies with one shared supported mesh.
seats=[(r,c,6.72+r*1.56,y,1.364+(r+1)*.16) for r in range(5)
       for c,y in enumerate((2.95,3.72,4.49,5.85,6.62,7.39))]
source=bmesh.new()
source.from_mesh(anchor.data)
xf=frame.inverted()@anchor.matrix_world
for v in source.verts:
    x,y,z=xf@v.co
    v.tag=False
    if 6.3<x<13.24 and 2.7<y<7.78:
        for r,c,u,t,h in seats:
            if -.39<x-u<.23 and -.23<y-t<.37 and .005<z-h<.95:
                v.tag=True
                break
assert all(len({v.tag for v in f.verts})==1 for f in source.faces)
bm=source.copy()
bmesh.ops.delete(source,geom=[v for v in source.verts if v.tag],context='VERTS')
source.to_mesh(anchor.data)
source.free()
bm.transform(Matrix.Translation((-6.72,-2.95,-1.524))@xf)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.tag or v.co.x>.3 or v.co.y>.4],context='VERTS')
assert len(bm.verts)>200
for f in bm.faces:
    m=anchor.data.materials[f.material_index]
    if m not in mats:mats.append(m)
    f.material_index=mats.index(m)
for v in bm.verts:
    if v.co.z<.01:v.co.z=0
for y in (-.185,.185):
    box(0,y,.427,.406,.034,.016,1)
    box(.211,y,.541,.022,.028,.242,0)
    box(.191,y,.539,.037,.026,.036,0)
box(-.059,.208,.681,.036,.035,.008,0)
bm.transform(Matrix.Translation((0,0,-.505)))
shared=finish('oak writing seat')
for r,c,x,y,z in seats:
    place(f'row-{r+1}-seat-{c+1}',(x,y,z+.505),shared,True)

# Fill the original 20 mm gaps between successive carpet platforms.
bm=bmesh.new()
mats.append(bpy.data.materials['carpet_grey'])
for r in range(4):
    h=.16*(r+1)
    box(7.45+r*1.56,5.25,1.364+h/2,.02,5.6,h,len(mats)-1)
place('riser infills',(0,0,0),finish('carpet returns'))

# The room inventory specifies three screens. Retracted ceiling housings
# leave the slate visible as in the classroom crop. Positions are inferred.
bm=bmesh.new()
for y in (-2.08,0,2.08):
    box(0,y,-.079,.175,2.042,.158,3)
    box(0,y,-.161,.081,1.974,.008,0)
    box(0,y,-.192,.01,1.924,.054,5)
    rod((0,y-.973,-.22),(0,y+.973,-.22),.017,0)
    for d in (-.917,.917):
        box(.09,y+d,-.082,.008,.029,.126,2)
place('retracted screens',(2.647,5.45,5.18),finish('screen rail'))

# Lectern top, original presentation monitor, and desk camera stay in place.
bm=bmesh.new()
box(0,0,.011,.155,.344,.022,0)
for i in range(5):
    for j in range(12):
        box(-.054+i*.026,-.1485+j*.027,.024,.022,.023,.004,3)
box(-.007,.235,.016,.095,.059,.032,0)
rod((.013,-.278,0),(.013,-.278,.018),.042,0)
rod((.013,-.278,.018),(.013,-.278,.185),.007,2)
rod((.013,-.278,.185),(-.081,-.264,.28),.007,0)
rod((-.081,-.264,.28),(-.135,-.255,.302),.017,0)
box(.111,0,.387,.044,.081,.034,0)
rod((.089,0,.387),(.078,0,.387),.011,2)
rod((.078,0,.387),(.073,0,.387),.008,4)
place('keyboard webcam and microphone',(3.566,3.85,2.46),finish('presenter controls'))
bm=bmesh.new()
box(-.004,0,0,.008,.366,.127,0)
box(-.009,0,.021,.004,.301,.009,2)
rod((-.008,.141,-.033),(-.014,.141,-.033),.009,6)
place('media player',(3.45,3.85,2.214),finish('media bay'))

# There was a single 802 mm drop from the top platform to the rear floor.
# Continue the center aisle in four intermediate steps and guard the sides.
bm=bmesh.new()
for i in range(4):
    h=(4-i)*.16
    box(13.84+i*.32,5.235,1.364+h/2,.32,1.16,h,len(mats)-1)
    box(13.979+i*.32,5.235,1.365+h,.031,1.16,.002,1)
for side in (-1,1):
    y=5.235+side*.57
    for i in range(5):
        x=13.65+.32*i
        z=2.164-.16*i
        rod((x,y,z),(x,y,z+.907),.017,0)
    rod((13.65,y,3.071),(14.93,y,2.431),.026,1)
    end=2.51 if side<0 else 7.99
    for i in range(1,6):
        v=y+(end-y)*i/5
        rod((13.65,v,2.164),(13.65,v,3.071),.016,0)
    for z,r,m in ((3.071,.026,1),(2.636,.013,0)):
        rod((13.65,y,z),(13.65,end,z),r,m)
place('rear aisle and rail',(0,0,0),finish('rear aisle'))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
