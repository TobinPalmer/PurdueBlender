"""Hicks Library basement and ground interior from the 2026 evacuation plans (HIKS_Int_* objects).
Usage: blender -b modular/buildings/hicks_library.blend -P modular/buildings/build_hicks_library_interior.py
Keeps perimeter, slabs, columns, stacks and furnishings; replaces the earlier guessed partitions. Safe to re-run."""
import bpy,bmesh,json,math,os
from mathutils import Vector
HERE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'hicks_library_interior')
W=json.load(open(os.path.join(HERE,'walls.json')))
Z={'b':(-9.4,-6.25),'g':(-5.3,-2.25)}
col=bpy.data.collections['HIKS_R06_Lower_Levels']
for o in [o for o in bpy.data.objects if o.name.startswith('HIKS_Int_')]: bpy.data.objects.remove(o,do_unlink=True)
old=bpy.data.objects.get('HIKS_R06_Ground_Partitions_Columns'); par=old.parent if old else col.objects[0].parent
def mat(n,rgb):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color=(*rgb,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    if p: p.inputs['Base Color'].default_value=(*rgb,1)
    return m
PL=mat('HIKS_Int_Plaster',(0.8,0.78,0.72)); ST=mat('HIKS_Int_Stair',(0.5,0.48,0.45)); FX=mat('HIKS_Int_Porcelain',(0.9,0.92,0.93)); PT=mat('HIKS_Int_Partition',(0.35,0.42,0.45))
def obj(name,bm,m):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o=bpy.data.objects.new(name,me); col.objects.link(o)
    if par: o.parent=par; o.matrix_parent_inverse=par.matrix_world.inverted()
    return o
def box(bm,x0,x1,y0,y1,z0,z1):
    p=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    lo=[bm.verts.new((x,y,z0)) for x,y in p]; hi=[bm.verts.new((x,y,z1)) for x,y in p]
    bm.faces.new(lo); bm.faces.new(hi)
    for i in range(4): bm.faces.new((lo[i],lo[(i+1)%4],hi[(i+1)%4],hi[i]))
# ---- the traced sheets carry the real walls and columns: drop the guessed ones
bpy.data.objects.remove(old,do_unlink=True) if old else None
# ---- the basement was laid out about 10 % too wide; fit it to the column grid shared with the ground sheet
done=col.get('hiks_basement_refit')
if not done:
    for o in list(bpy.data.objects):   # incl. the repository shelving and stack lights
        if o.type=='MESH' and not o.name.startswith('HIKS_Int_') and max((o.matrix_world@Vector(c)).z for c in o.bound_box)<=-5.9:
            M=o.matrix_world.copy()
            if o.data.users>1: o.data=o.data.copy()
            for v in o.data.vertices:
                w=M@v.co; x,y=0.905*w.x+0.57, 0.905*w.y+1.76; v.co=M.inverted()@Vector((x,y,w.z))
            o.data.update()
    for o in bpy.data.objects:   # stack row labels and basement lights follow
        p=o.matrix_world.translation
        if o.type in ('FONT','LIGHT') and -9.8<p.z<-5.9:
            M=o.matrix_world.copy(); M.translation=(0.905*p.x+0.57, 0.905*p.y+1.76, p.z); o.matrix_world=M
    col['hiks_basement_refit']=1
# ---- traced walls
for k,loops in W.items():
    z0,z1=Z[k]; bm=bmesh.new(); edges=[]
    for L in loops:
        vs=[bm.verts.new((x,y,z0)) for x,y in L]
        for i in range(len(vs)):
            try: edges.append(bm.edges.new((vs[i],vs[(i+1)%len(vs)])))
            except ValueError: pass
    bmesh.ops.triangle_fill(bm,edges=edges,use_beauty=True,use_dissolve=False)
    r=bmesh.ops.extrude_face_region(bm,geom=bm.faces[:])
    bmesh.ops.translate(bm,verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,0,z1-z0))
    obj(f"HIKS_Int_{'Basement' if k=='b' else 'Ground'}_Walls",bm,PL)
def bx(x,y): return (0.905*x+0.57, 0.905*y+1.76)   # column-matched basement registration
def fb(u,v): return bx(-74+(u-50)/10.45, 16.5-(v-160)/10.45)
def fg(u,v): return (-66.4+(u-128)/10.54, 15.9-(v-168)/10.54)
def stair(name,f,r,axis,z0,z1):
    (xa,ya),(xb,yb)=f(r[0],r[1]),f(r[2],r[3]); x0,x1=sorted((xa,xb)); y0,y1=sorted((ya,yb)); bm=bmesh.new()
    n=int(round((z1-z0)/0.178)); half=n//2; rise=(z1-z0)/n
    L,Wd=(x1-x0,y1-y0) if axis=='x' else (y1-y0,x1-x0)
    land=min(1.3,L*0.25); tread=(L-land)/half; w=Wd/2-0.08
    def put(s0,s1,t0,t1,a,b):
        if axis=='x': box(bm,x0+s0,x0+s1,y0+t0,y0+t1,a,b)
        else: box(bm,x0+t0,x0+t1,y0+s0,y0+s1,a,b)
    for i in range(half): put(i*tread,(i+1)*tread,0,w,z0+(i+1)*rise-0.22,z0+(i+1)*rise)
    zm=z0+half*rise; put(half*tread,L,0,Wd,zm-0.18,zm); m=n-half; run=half*tread
    for i in range(m):
        s=run*(1-(i+1)/m); put(s,s+run/m,Wd-w,Wd,zm+(i+1)*rise-0.22,zm+(i+1)*rise)
    obj(name,bm,ST)
stair('HIKS_Int_Basement_Stair_West',fb,(52,272,135,304),'x',-9.4,-5.3)
stair('HIKS_Int_Basement_Stair_East',fb,(1315,470,1400,500),'x',-9.4,-5.3)
stair('HIKS_Int_Basement_Stair_South',fb,(888,605,926,680),'y',-9.4,-5.3)
stair('HIKS_Int_Ground_Stair_West',fg,(132,264,205,291),'x',-5.3,-0.1)
stair('HIKS_Int_Ground_Stair_East',fg,(1283,443,1360,470),'x',-5.3,-0.1)
stair('HIKS_Int_Ground_Stair_South',fg,(893,565,927,636),'y',-5.3,-0.1)
def restroom(tag,f,u,v,z,n=4):   # fixtures in a north-south row with stall partitions
    x,y=f(u,v); fx=bmesh.new(); pt=bmesh.new()
    for i in range(n):
        yy=y+((n-1)/2-i)*0.95
        box(fx,x-0.2,x+0.25,yy-0.19,yy+0.19,z,z+0.42); box(fx,x+0.25,x+0.43,yy-0.22,yy+0.22,z+0.35,z+0.8)
    for i in range(n+1):
        yy=y+(n/2-i)*0.95; box(pt,x-0.75,x+0.5,yy-0.02,yy+0.02,z+0.25,z+1.9)
    obj(f'HIKS_Int_Restroom_{tag}_Toilets',fx,FX); obj(f'HIKS_Int_Restroom_{tag}_Partitions',pt,PT)
restroom('B858',fb,1068,652,-9.4); restroom('B864',fb,1105,652,-9.4)
for tag,u in (('G942A',557),('G948A',598),('G958A',1055),('G964A',1096)): restroom(tag,fg,u,613,-5.3)
restroom('G983',fg,1004,297,-5.3,1); restroom('G985',fg,1004,328,-5.3,1)
bpy.ops.wm.save_mainfile(compress=True)
print('done')
