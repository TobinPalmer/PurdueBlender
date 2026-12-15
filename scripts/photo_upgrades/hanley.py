"""Hanley Hall. Run on the original asset with -- output.blend."""
import bpy,bmesh,math,sys,hashlib
from pathlib import Path
from mathutils import Matrix,Vector
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='ea81f4c7aca49a11c5bf1b49d2ca01d7f3f1aea1cb2b19b9259f09e1b896c5c6'
frame=Matrix.Translation((-765.575,-308.617,0))@Matrix.Rotation(math.radians(-1.14),4,'Z')
anchor=bpy.data.objects['HNLY_Interior_FurnishingsAndSignage']
rooms=[(4.8,23.4),(-21.75,19.6),(-9.85,20.4),(-3.30,20.4)]
chairs=[]
for i,(x,y) in enumerate(rooms):
    for j,dy in enumerate((-.98,.98)):
        for k,a in enumerate((0,1.57,3.14,4.71)):
            chairs.append((x+1.35+.72*math.cos(a),y+dy+.72*math.sin(a),k,f'room{i+1}-table{j+1}-seat{k+1}'))
# Remove only complete original chair components and the two boxes obstructing each basin.
b=bmesh.new()
b.from_mesh(anchor.data)
xf=frame.inverted()@anchor.matrix_world
dead=[]
counts=[0]*33
for v in b.verts:
    if v.tag:continue
    group={v}
    queue=[v]
    while queue:
        a=queue.pop()
        a.tag=True
        for e in a.link_edges:
            u=e.other_vert(a)
            if u not in group:group.add(u);queue.append(u)
    if len(group) not in (8,12,14):continue
    pts=[xf@u.co for u in group]
    x,y,z=sum(pts,Vector())/len(pts)
    if any(abs(x-cx+2.075)<.012 and abs(y-cy-1.05)<.002 and min(abs(z-.51),abs(z-.89))<.002 for cx,cy in rooms):
        counts[-1]+=1
        dead.extend(group)
    elif .149<z<.711:
        for n,(cx,cy,k,name) in enumerate(chairs):
            if abs(x-cx)<.151 and abs(y-cy)<.151 and all(abs(u.x-cx)<.152 and abs(u.y-cy)<.152 for u in pts):
                counts[n]+=1
                dead.extend(group)
                break
print(counts)
assert counts==[6]*32+[8]
bmesh.ops.delete(b,geom=dead,context='VERTS')
b.to_mesh(anchor.data)
b.free()
mats=[bpy.data.materials['Mat_'+m] for m in ('Child_Red','Child_Gold','Metal_Stainless','Wood_Birch','Stone_Counter','Metal_DarkBlack','Porcelain_White','Int_AccentSage','Fabric_Chair','Wood_Walnut')]
bm=bmesh.new()
def place(name,at=(0,0,0),angle=0,data=None,seat=False):
    global bm
    if data is None:
        data=bpy.data.meshes.new('HNLY '+name)
        for m in mats:data.materials.append(m)
        bm.to_mesh(data)
        bm.free()
        bm=bmesh.new()
    o=bpy.data.objects.new('HNLY '+name,data)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=frame@Matrix.Translation(at)@Matrix.Rotation(angle,4,'Z')
    if seat:
        o['campus_id']='hnly/mcdls/'+name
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

linked={}
for x,y,k,name in chairs:
    color=k%2
    if color not in linked:
        box(0,0,.295,.30,.30,.03,color)
        box(.13,0,.435,.036,.26,.25,color)
        for dx in (-.11,.11):
            for dy in (-.11,.11):rod((dx,dy,0),(dx,dy,.28),.012,2,8)
    linked[color]=place(name,(x,y,.15),k*math.pi/2,linked.get(color),True)

for i,(x,y) in enumerate(rooms):
    box(.005,0,.315,.55,1.2,.63,3)
    for z,h,mat,right in ((.675,.09,3,.28),(.74,.04,4,.30)):
        for side in (-1,1):
            edge=right if side>0 else .27
            box(side*(edge+.18)/2,0,z,edge-.18,1.2,h,mat)
            box(0,side*.405,z,.36,.39,h,mat)
    rod((0,0,.655),(0,0,.658),.029,5)
    rod((-.07,0,.92),(-.07,0,.896),.012,2)
    for side in (-1,1):
        box(.287,side*.295,.346,.014,.577,.572,3)
        rod((.295,side*.065,.53),(.319,side*.065,.53),.014,2)
    place(f'Wash station {i+1}',(x-2.08,y+1.05,.15))

# Music circle after Purdue HHS's centennial photograph.
for i,(x,y) in enumerate(((-.48,.25),(.26,-.37),(.36,.46))):
    for low,high,r,m in ((0,.017,.109,1),(.017,.142,.1,0),(.142,.155,.109,1),(.155,.158,.096,6)):
        rod((x,y,low),(x,y,high),r,m,24)
    for j in range(8):
        a=j*math.pi/4
        u,v=x+.1*math.cos(a),y+.1*math.sin(a)
        rod((u,v,.017),(u,v,.142),.005,1)
    rod((x-.12,y-.16,.014),(x+.087,y-.16,.014),.009,3)
    rod((x+.087,y-.16,.014),(x+.128,y-.16,.014),.014,0)
place('Circle time drums',(4.25,23.4,.165))
for i,(x,y) in enumerate(rooms):
    for j in range(5):
        a=j*math.tau/5
        u,v=.30*math.cos(a),.30*math.sin(a)
        if i==1:
            for level in range(j+1):
                box(u,v,.027+.054*level,.09,.065,.054,(j+level)%4)
        elif i==2:
            rod((u,v,0),(u,v,.10),.052,3)
            for k in range(4):
                rod((u-.024+k*.016,v,.10),(u-.024+k*.016,v,.135+.008*k),.006,(0,1,7,8)[k])
        else:
            box(u,v,.009,.18,.14,.018,(0,1,7,8,9)[j])
            box(u,v,.019,.162,.13,.002,6)
            box(u-.02,v,.021,.085,.07,.002,(j+1)%4)
    place(f'Table activity {i+1}',(x+1.35,y+.98,.67))
# Reception desk panel reveals, visitor log, display bezel and document trays.
for j in range(7):
    box(1.8+j*.4,6.387,.69,.385,.026,.90,3)
box(3,6.368,.38,2.79,.012,.045,9)
box(3,6.368,.45,2.79,.012,.015,9)
box(3,6.824,1.52,.554,.008,.294,8)
box(2.2,6.60,1.23,.33,.38,.02,9)
box(2.2,6.60,1.244,.30,.35,.008,6)
for n in range(10):box(2.2,6.46+.029*n,1.249,.26,.001,.001,5)
for j in range(3):
    box(4,6.84,1.23+j*.076,.36,.26,.02,5)
    box(4,6.84,1.25+j*.076,.31,.21,.02,6)
for side in (-1,1):box(4+side*.18,6.84,1.306,.01,.26,.172,5)
place('Reception millwork and check-in')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
