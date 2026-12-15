"""Terry House visitor lounge. Run on 3de1861f with -- output.blend."""
import bpy,bmesh,math,sys,hashlib
from pathlib import Path
from mathutils import Matrix,Vector
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='3de1861fb6b3862b11f883c7ce37a6f0b490ca80c9e5ba5299a518fea5e80ba1'
frame=Matrix.Translation((-725.005615,-566.880708,0))@Matrix.Rotation(.003758624,4,'Z')
anchor=bpy.data.objects['TERY_Interior_Furniture_Props']
mats=[bpy.data.materials['TERY_'+m] for m in ('Walnut','Fabric_Navy','Fabric_Gold','Chrome','Oak_Light','Dark_Bronze','Terracotta_Fascia','Paper_White','Foliage_Green','Purdue_Gold')]
src=bmesh.new()
src.from_mesh(anchor.data)
xf=frame.inverted()@anchor.matrix_world
seats=(7,9,11,13)
dead=[v for v in src.verts if any(abs((xf@v.co).x-x)<.40 for x in seats) and abs((xf@v.co).y+8.15)<.38 and .06<(xf@v.co).z<1.01]
assert all(e.other_vert(v) in dead for v in dead for e in v.link_edges)
counts=[sum(abs((xf@v.co).x-x)<.40 for v in dead) for x in seats]
assert min(counts)>100 and len(set(counts))==1,counts
bmesh.ops.delete(src,geom=dead,context='VERTS')
src.to_mesh(anchor.data)
src.free()
bm=bmesh.new()
def place(name,at=(0,0,0),angle=0,data=None,seat=False):
    global bm
    if data is None:
        data=bpy.data.meshes.new('TERY '+name)
        for m in mats:data.materials.append(m)
        bm.to_mesh(data)
        bm.free()
        bm=bmesh.new()
    o=bpy.data.objects.new('TERY '+name,data)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=frame@Matrix.Translation(at)@Matrix.Rotation(angle,4,'Z')
    if seat:
        o['campus_id']='tery/visitor/'+name
        o['campus_role'],o['campus_action']='seat','sit'
    return data

def paint(verts,m):
    for v in verts:
        for f in v.link_faces:f.material_index=m

def box(x,y,z,w,d,h,m):
    mat=Matrix.Translation((x,y,z))@Matrix.Diagonal((w,d,h,1))
    verts=bmesh.ops.create_cube(bm,size=1,matrix=mat)['verts']
    paint(verts,m)
    return verts

def rod(a,b,r,m,n=12):
    v=Vector(b)-Vector(a)
    mat=Matrix.Translation((Vector(a)+Vector(b))/2)@v.to_track_quat('Z','Y').to_matrix().to_4x4()
    paint(bmesh.ops.create_cone(bm,segments=n,cap_ends=True,radius1=r,radius2=r,depth=v.length,matrix=mat)['verts'],m)

def soft(x,y,z,w,d,h,m,r,angle=0):
    verts=box(x,y,z,w,d,h,m)
    edges={e for v in verts for e in v.link_edges}
    bmesh.ops.rotate(bm,verts=verts,cent=(x,y,z),matrix=Matrix.Rotation(angle,3,'X'))
    bm.normal_update()
    bmesh.ops.bevel(bm,geom=list(edges)+list(verts),offset=r,profile=.55,segments=4,affect='EDGES',material=m)

for side in (-1,1):
    for end in (-1,1):
        rod((side*.36,end*.34,0),(side*.339,end*.292,.583),.025,0)
    soft(side*.34,0,.58,.077,.777,.056,0,.014)
    box(side*.33,0,.327,.05,.657,.069,0)
box(0,0,.357,.65,.68,.063,0)
soft(0,.014,.452,.626,.642,.13,1,.044)
soft(0,-.289,.723,.608,.148,.46,1,.048,.135)
soft(.135,-.136,.655,.268,.124,.282,2,.054,.19)
for side in (-1,1):
    rod((side*.275,-.313,.35),(side*.275,-.37,.895),.018,0)
    for y in (-.26,.26):rod((side*.376,y,.575),(side*.382,y,.575),.008,3)
data=None
for i,x in enumerate(seats):
    data=place(f'armchair-{i+1}',(x,-8.15,.058),0,data,True)
# Paired walnut end tables. Retain the original central coffee table and brochures.
for n,x in enumerate((8,12)):
    if n==0:
        for a in (-.18,.18):
            for b in (-.19,.19):rod((a,b,0),(a,b,.53),.015,5)
        soft(0,0,.548,.48,.5,.036,0,.009)
        box(0,0,.16,.39,.41,.024,4)
        for j in range(3):
            box(.02*j,0,.576+j*.02,.225,.31,.02,(1,7,2)[j])
    table=place(f'End table {n+1}',(x,-8.15,.058),data=table if n else None)
# A modelled relief drawing of the red canopy and horizontal window bands.
# The visitor-wall display is an inferred furnishing.
box(0,0,0,3.68,.045,1.10,0)
box(0,.025,0,3.60,.005,1.02,7)
box(0,.034,-.04,3.32,.012,.394,4)
for j in range(-11,12):
    box(j*.14,.045,-.006,.13,.011,.248,1)
box(0,.06,.15,3.42,.025,.062,6)
box(0,.085,.21,.78,.082,.056,6)
for x in (-.304,.304):box(x,.075,-.029,.019,.03,.428,5)
for i in range(22):
    x=(i-10.5)*.15
    if abs(x)>.31:box(x,.06,-.205,.148,.036,.076+.042*math.sin(i)**2,8)
place('Visitor lounge architectural relief',(10,-9.806,1.94))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
