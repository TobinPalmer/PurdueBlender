import bpy
from mathutils import Vector
ref=bpy.data.objects['Terrace, concrete stair and cedar entry canopy | black']
col=ref.users_collection[0]
M=lambda n: bpy.data.materials['Triangle | '+n]
def mesh(name,verts,faces,mat,thick=0.0):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    me.materials.append(M(mat))
    o=bpy.data.objects.new(name,me); col.objects.link(o)
    if ref.parent: o.parent=ref.parent; o.matrix_parent_inverse=ref.parent.matrix_world.inverted()
    return o
def box(name,lo,hi,mat):
    x0,y0,z0=lo; x1,y1,z1=hi
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]
    return mesh(name,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat)
def prism(name,pts,x0,x1,mat):
    n=len(pts); v=[(x0,y,z) for y,z in pts]+[(x1,y,z) for y,z in pts]
    f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh(name,v,f,mat)
def bar(name,x,a,b,w,mat='black'):
    d=Vector((b[0]-a[0],b[1]-a[1])).normalized(); p=Vector((-d.y,d.x))*w/2
    pts=[(a[0]+p.x,a[1]+p.y),(b[0]+p.x,b[1]+p.y),(b[0]-p.x,b[1]-p.y),(a[0]-p.x,a[1]-p.y)]
    return prism(name,pts,x,x+0.06,mat)
C=-218.08; X0=-282.6; XF=-279.38; P='Triangle entry vestibule '
# dark gable roof slopes with standing seams
for s,lab in((-1,'south'),(1,'north')):
    e=C+s*1.62; 
    prism(P+'roof '+lab,[(C,5.36),(e,3.80),(e,3.90),(C,5.47)],X0,-279.02,'roofdark')
    x=X0+0.25
    while x<-279.05:
        prism(P+'roof seam',[(C,5.47),(e,3.90),(e,3.945),(C,5.515)],x,x+0.045,'black'); x+=0.42
box(P+'ridge cap',(X0,C-0.07,5.45),(-279.0,C+0.07,5.55),'black')
# cedar side walls with board joints
for s in(-1,1):
    y=C+s*1.18
    box(P+'cedar side wall',(X0,y-0.05,1.2),(XF,y+0.05,3.80),'cedar')
    x=X0+0.3
    while x<XF-0.1:
        box(P+'board joint',(x,y+s*0.05-0.006,1.2),(x+0.018,y+s*0.05+0.006,3.80),'black'); x+=0.24
# front: cedar surround, door, shaped glazing
F0,F1=XF-0.10,XF
for s in(-1,1):
    box(P+'cedar front pier',(F0,min(C+s*0.72,C+s*1.18),1.2),(F1,max(C+s*0.72,C+s*1.18),3.78),'cedar')
    for k in(0.86,1.02):
        box(P+'board joint',(F1,C+s*k-0.009,1.2),(F1+0.006,C+s*k+0.009,3.78),'black')
# tapered window above the door
T=[(C-0.72,3.74),(C+0.72,3.74),(C+0.40,3.08),(C-0.40,3.08)]
prism(P+'tapered transom glass',T,F0+0.03,F0+0.05,'warmwhite')
for i in range(4): bar(P+'transom frame',F1-0.05,T[i],T[(i+1)%4],0.07)
bar(P+'transom mullion',F1-0.05,(C,3.74),(C,3.08),0.05)
for s in(-1,1):
    prism(P+'cedar transom fill',[(C+s*0.72,3.74),(C+s*0.40,3.08),(C+s*0.72,3.08)][::s],F0,F1,'cedar')
# door leaf with inverted triangle light
door=prism(P+'door',[(C-0.72,1.2),(C+0.72,1.2),(C+0.72,3.08),(C-0.72,3.08)],F0+0.01,F1-0.03,'cedar')
D=[(C-0.30,2.92),(C+0.30,2.92),(C,2.42)]
prism(P+'door triangle glass',D,F1-0.03,F1-0.02,'warmwhite')
for i in range(3): bar(P+'door light frame',F1-0.035,D[i],D[(i+1)%3],0.05)
for y in(C-0.72,C,C+0.72): bar(P+'door stile',F1-0.04,(y,1.2),(y,3.08),0.05)
bar(P+'tie beam',F1,(C-1.45,3.80),(C+1.45,3.80),0.17)
# glazed front gable
G=[(C-1.36,3.90),(C+1.36,3.90),(C,5.24)]
prism(P+'gable glass',G,XF-0.08,XF-0.06,'warmwhite')
for i in range(3): bar(P+'gable frame',XF-0.04,G[i],G[(i+1)%3],0.11)
bar(P+'gable king post',XF-0.04,(C,3.90),(C,5.24),0.09)
bar(P+'gable collar',XF-0.04,(C-0.66,4.55),(C+0.66,4.55),0.08)
for s in(-1,1): bar(P+'gable brace',XF-0.04,(C+s*0.66,4.55),(C,3.90),0.06)
# one door leaf with its origin on the hinge, so it can be swung open
parts=[o for o in col.objects if o.name.startswith(P+'door')]
for o in parts: o.data.transform(o.matrix_world); o.parent=None; o.matrix_world.identity()
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active=door; bpy.ops.object.join()
door.name=P+'door leaf'
hinge=Vector((XF-0.05,C-0.72,1.2))
door.data.transform(__import__('mathutils').Matrix.Translation(-hinge)); door.location=hinge
if ref.parent:
    bpy.context.view_layer.update(); mw=door.matrix_world.copy(); door.parent=ref.parent; door.matrix_world=mw
bpy.context.view_layer.update()
door.rotation_euler.z+=__import__('math').radians(95)  # stands open, swung inward
bpy.context.view_layer.update()
print('DOOR',list(door.matrix_world.translation),len([o for o in col.objects if o.name.startswith(P)]))
