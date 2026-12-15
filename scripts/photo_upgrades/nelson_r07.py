import bpy, bmesh, math, sys, hashlib
from pathlib import Path
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='6f06e6fadc3eb4d8c924c44bd85a853cb78d0e64b647d415348653b731821095'
frame=Matrix.Translation((-151.997340,-647.596842,0)) @ Matrix.Rotation(math.radians(-1.3405),4,'Z')
def box(x,y,z,w,d,h,mat):
    m=Matrix.Translation((x,y,z)) @ Matrix.Diagonal((w,d,h,1))
    for v in bmesh.ops.create_cube(bm,size=1,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat


furn=bpy.data.objects['NLSN_Floor1_Furnishings_Atrium_Lecture']
bm=bmesh.new()
bm.from_mesh(furn.data)
t=frame.inverted()@furn.matrix_world
coords={v:t@v.co for v in bm.verts}
# Keep the original swivel chair geometry and fabrics. Set caster bottoms
# on the tier and use a seat-height pivot for each instance.
seats=[]
for r in (0,1):
    pivot=Vector((11.15,-5.02+2.35*r,.45+.20*r))
    group=sorted([v for v,p in coords.items() if abs(p.x-pivot.x)<.28 and abs(p.y-pivot.y)<.28 and .005<p.z-pivot.z<.95],key=lambda v:v.index)
    assert len(group)==240,len(group)
    faces=sorted({f for v in group for f in v.link_faces},key=lambda f:f.index)
    idx={v:i for i,v in enumerate(group)}
    data=bpy.data.meshes.new('Nelson swivel '+str(r))
    data.from_pydata([coords[v]-pivot-Vector((0,0,.545)) for v in group],[],[[idx[v] for v in f.verts] for f in faces])
    for m in furn.data.materials:
        data.materials.append(m)
    for poly,f in zip(data.polygons,faces):
        poly.material_index=f.material_index
        poly.use_smooth=f.smooth
    seats.append(data)
old={v for v,(x,y,z) in coords.items() if .251<z<2.55 and ((9.99<x<23.86 and -6.3<y<7.94) or (10<x<23 and 23<y<29))}
assert len(old)==11664+3376,len(old)
assert all(e.other_vert(v) in old for v in old for e in v.link_edges)
bmesh.ops.delete(bm,geom=list(old),context='VERTS')
bm.to_mesh(furn.data)
bm.clear()

def put(name,data,x,y,z,yaw=0):
    o=bpy.data.objects.new('NLSN • '+name,data)
    furn.users_collection[0].objects.link(o)
    o.parent=furn.parent
    o.matrix_world=frame@Matrix.Translation((x,y,z))@Matrix.Rotation(yaw,4,'Z')
    return o

def seat(room,r,i,x,y,z,yaw=0):
    key=f'{chr(65+r)}{i+1:02}'
    o=put(room+' '+key,seats[r%2],x,y,z+.531,yaw)
    o['campus_id']=f'nlsn/{room}/{key}'
    o['campus_role'],o['campus_action']='seat','sit'

# Six continuous tiers. Leave a central break in the desks and a half
# step on each rise. The instructor bench and projection screen stay put.
for r in range(6):
    y=-6.2+2.35*r
    z=.45+.20*r
    box(16.90,y+1.175,(z+.25)/2,13.8,2.35,z-.25,0)
    box(16.90,y-.18,z-.155,1.56,.36,.09,0)
    box(16.90,y-.18,z-.105,1.56,.36,.01,1)
    n=3 if r in (0,5) else 4
    for side in (-1,1):
        x=16.9+side*3.59
        width=1.32*n
        box(x,y+.43,z+.73,width,.50,.06,1)
        box(x,y+.22,z+.35,width,.08,.70,2)
        for end in (-1,1):
            box(x+end*(width/2-.09),y+.42,z+.35,.06,.32,.70,2)
        for i in range(n):
            seat('1215',r,i+(n if side>0 else 0),x+(i-(n-1)*.5)*1.32,y+1.18,z)

# Room 1195. Two banks facing the west display and a clear door-side aisle.
for r in range(9):
    x=10.49+1.64*r
    n=4 if r<8 else 2
    for side in (-1,1):
        y=26.25+side*2.12
        width=n*.78
        box(x,y,1.005,.54,width,.05,1)
        box(x-.18,y,.851,.045,width,.258,2)
        for end in (-1,1):
            box(x,y+end*(width/2-.105),.615,.06,.05,.73,3)
            box(x,y+end*(width/2-.105),.27,.48,.058,.04,3)
        for i in range(n):
            seat('1195',r,i+(n if side>0 else 0),x+.687,y+(i-(n-1)*.5)*.78,.25,-math.pi/2)
data=bpy.data.meshes.new('Nelson classroom desks and aisle')
for m in ('Office_Carpet','Warm_Oak','Dark_Walnut','Black_Iron'):
    data.materials.append(bpy.data.materials['NLSN_'+m])
bm.to_mesh(data)
bm.free()
put('Classroom desks and aisle',data,0,0,0)

# Retain the six sets of tabletop notes and laptops from the earlier pass.
o=bpy.data.objects['Photographic revision 115']
t=frame.inverted()@o.matrix_world
inv=t.inverted()
moved=0
for v in o.data.vertices:
    x,y,z=t@v.co
    if 10<x<23 and 23<y<29 and .251<z<2.55:
        i=round((x-13.4)/1.38)
        side=1 if y>26 else -1
        dx=x-13.4-i*1.38
        dy=y-26.1-side*.61
        v.co=inv@Vector((10.49+1.64*(i+1)+side*dy,26.25+side*(2.12+dx),z))
        moved+=1
assert moved==576
o.data.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
