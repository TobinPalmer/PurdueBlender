"""Felix Haas Hall interior: classroom/office corridor layout from the floor sheets (HAAS_Int_* objects).
Floors 1-3 are traced from haas-1/2/3.pdf (10/2017); ground floor is laid out from the 2016 CS room diagram.
Usage: blender -b modular/buildings/felix_haas_hall.blend -P modular/buildings/build_haas_interior_from_sheets.py
Replaces the earlier invented fit-out; exterior objects are untouched. Safe to re-run."""
import bpy,bmesh,json,math,os,re
from mathutils import Vector
HERE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'felix_haas_hall_interior')
W=json.load(open(os.path.join(HERE,'walls.json')))
col=bpy.data.collections['Asset_felix_haas_hall']
def bbox(o):
    p=[o.matrix_world@Vector(c) for c in o.bound_box]
    return [f(q[i] for q in p) for i in range(3) for f in (min,max)]
DECOR={'Branch','Leaves','Shade','Diffuser','Drop','Glazed vase','Planter','Rim','Stem','Rail','Rail post','Lower rail','Return rail'}
gone=0
for o in list(col.all_objects):
    n=o.name; base=re.sub(r'\.\d+$','',n)
    kill = n.startswith(('HAAS_Int_','Fitout ','Refinement Haas ','Haas • Upper lab'))
    kill|= n.startswith('Refinement Split entry') and 'Inner ' not in n and 'West railing' not in n
    if base in DECOR and o.type=='MESH':
        b=bbox(o); kill|= b[0]>-26 and b[1]<12.8 and b[2]>-26 and b[3]<26.7
    if kill: bpy.data.objects.remove(o,do_unlink=True); gone+=1
print('removed',gone)
par=next((o for o in col.objects if o.type=='EMPTY' and o.name.startswith('AssetRoot')),None)
def mat(n,rgb):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color=(*rgb,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    if p: p.inputs['Base Color'].default_value=(*rgb,1)
    return m
PL=mat('HAAS_Int_Plaster',(0.8,0.77,0.7)); FL=mat('HAAS_Int_Floor',(0.45,0.42,0.38)); ST=mat('HAAS_Int_Stair',(0.3,0.25,0.2)); EL=mat('HAAS_Int_Elevator',(0.5,0.52,0.55))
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
LV=[0.1,3.8,7.5,11.2]
def view(box_):   # sheet "view" px (north right, 1220 wide) -> model metres
    u0,u1,v0,v1=box_
    return lambda u,v:(-26.1+(v-v0)/(v1-v0)*28.2, -26.1+(u-u0)/(u1-u0)*53.0)
f1=view((272,1028,173,565)); f2=view((258,1017,176,562)); f3=view((318,956,219,550))
def rect(f,u0,u1,v0,v1):
    a=f(u0,v0); b=f(u1,v1)
    return (min(a[0],b[0]),max(a[0],b[0]),min(a[1],b[1]),max(a[1],b[1]))
# ---- floors with stair and elevator openings (rects are x0,x1,y0,y1)
A=rect(f2,840,895,187,257); B=rect(f2,266,345,303,353); C=rect(f2,556,602,563,620); D=rect(f2,796,818,398,440); E=rect(f2,918,955,228,284); V=rect(f1,632,674,622,716)
MAIN=(-25.7,1.7,-25.6,26.4); NECK=(1.7,5.0,-11.0,11.0); PAV=(5.0,12.4,-11.2,12.2)
def slab(name,z,areas,holes):
    bm=bmesh.new(); xs=sorted({v for r in areas+holes for v in r[:2]}); ys=sorted({v for r in areas+holes for v in r[2:]})
    inside=lambda r,x,y: r[0]<x<r[1] and r[2]<y<r[3]
    for i in range(len(xs)-1):
        for j in range(len(ys)-1):
            x,y=(xs[i]+xs[i+1])/2,(ys[j]+ys[j+1])/2
            if any(inside(r,x,y) for r in areas) and not any(inside(r,x,y) for r in holes): box(bm,xs[i],xs[i+1],ys[j],ys[j+1],z-0.15,z)
    obj(name,bm,FL)
slab('HAAS_Int_Floor_G',LV[0],[MAIN,NECK,PAV],[])
slab('HAAS_Int_Floor_1',LV[1],[MAIN,NECK,PAV],[A,B,C,E,V])
slab('HAAS_Int_Floor_2',LV[2],[MAIN,NECK,PAV],[A,B,C,E])
slab('HAAS_Int_Floor_3',LV[3],[MAIN],[D])
# ---- traced walls, floors 1-3 (floor 3 sits under the hipped roof and is cut to it)
roof=bpy.data.objects.get('HAAS_Rebuild_Unified_Hipped_Roof')
def under_roof(x,y):
    Mi=roof.matrix_world.inverted(); d=(Mi.to_3x3()@Vector((0,0,-1))).normalized()
    hit,loc,*_=roof.ray_cast(Mi@Vector((x,y,40)),d)    # upper slope of the roof solid
    return min(LV[3]+2.4,(roof.matrix_world@loc).z-0.35) if hit else LV[3]+2.4
for k,loops in W.items():
    z0=LV[int(k)]; bm=bmesh.new(); edges=[]
    for L in loops:
        vs=[bm.verts.new((x,y,z0)) for x,y in L]
        for i in range(len(vs)):
            try: edges.append(bm.edges.new((vs[i],vs[(i+1)%len(vs)])))
            except ValueError: pass
    bmesh.ops.triangle_fill(bm,edges=edges,use_beauty=True,use_dissolve=False)
    r=bmesh.ops.extrude_face_region(bm,geom=bm.faces[:])
    for v in [v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)]:
        top=z0+3.5 if k!='3' else max(z0+0.3,under_roof(v.co.x,v.co.y))
        v.co.z=top
    obj(f'HAAS_Int_Walls_{k}',bm,PL)
# ---- ground floor rooms from the CS diagram (px of the 1050x800 rendering; north right)
def g(u,v): return (-26.1+(v-69)/(564-69)*28.2, -26.1+(u-75)/(1044-75)*53.0)
ROOMS='''G056 75 69 323 225 S;G050 323 69 574 197 S;G040 574 69 826 197 S;G030 890 69 1044 129 S;G030A 890 129 920 196 E;ELEV 920 129 960 196 W;GU028 988 129 1044 262 W;
G062 77 299 215 377 S;G060 215 299 284 377 S;GU003 324 257 361 317 N;G049 361 257 446 317 N;G047 446 257 531 317 N;G045 531 257 616 317 N;G041 616 257 765 313 N;
G061 324 317 361 377 S;G073 361 317 446 377 S;G075 446 317 531 377 S;G077 531 317 616 377 S;G013 617 322 766 377 S;G035 766 280 825 342 N;G015 766 342 825 378 S;G025 826 280 919 377 N;
G026 959 262 1044 319 W;G024 959 319 1044 377 W;G022 959 377 1044 434 W;G066 77 412 324 564 N;G072 324 434 540 564 N;G014 577 433 725 564 N;G016 725 434 873 564 N;G018 873 433 1044 564 N;
G004 589 567 646 647 N;GU004 646 567 703 647 N'''
bm=bmesh.new(); T=0.06; z0,z1=LV[0],LV[1]-0.15
for r in ROOMS.replace('\n','').split(';'):
    n,u0,v0,u1,v1,door=r.split(); u0,v0,u1,v1=map(int,(u0,v0,u1,v1))
    for side,(p,q) in dict(N=((u0,v0),(u1,v0)),S=((u0,v1),(u1,v1)),W=((u0,v0),(u0,v1)),E=((u1,v0),(u1,v1))).items():
        if (side=='N' and v0<=69) or (side=='S' and v1>=564 and v0<564) or (side=='W' and u0<=77) or (side=='E' and u1>=1044): continue
        a=Vector(g(*p)); b=Vector(g(*q)); L=(b-a).length; t=(b-a)/L
        gap=min(1.0,L-0.3); segs=[(0,L)] if side!=door else [(0,(L-gap)/2),((L+gap)/2,L)]
        for s0,s1 in segs:
            if s1-s0<0.05: continue
            c=a+t*s0; d=a+t*s1
            box(bm,min(c.x,d.x)-T,max(c.x,d.x)+T,min(c.y,d.y)-T,max(c.y,d.y)+T,z0,z1)
obj('HAAS_Int_Walls_G',bm,PL)
# ---- keep every wall inside the shell
for o in col.objects:
    if o.name.startswith('HAAS_Int_Walls_'):
        Mi=o.matrix_world.inverted()
        for v in o.data.vertices:
            p=o.matrix_world@v.co; p.x=min(max(p.x,-25.6),12.4); p.y=min(max(p.y,-25.55),26.35); v.co=Mi@p
# ---- stairs: two half flights with a mid landing
def stair(name,r,axis,z0,z1):
    x0,x1,y0,y1=r; bm=bmesh.new()
    n=int(round((z1-z0)/0.18)); half=n//2; rise=(z1-z0)/n
    L,Wd=(x1-x0,y1-y0) if axis=='x' else (y1-y0,x1-x0)
    land=min(1.2,L*0.25); tread=(L-land)/half; w=Wd/2-0.08
    def put(s0,s1,t0,t1,a,b):
        if axis=='x': box(bm,x0+s0,x0+s1,y0+t0,y0+t1,a,b)
        else: box(bm,x0+t0,x0+t1,y0+s0,y0+s1,a,b)
    for i in range(half): put(i*tread,(i+1)*tread,0,w,z0+(i+1)*rise-0.22,z0+(i+1)*rise)
    zm=z0+half*rise; put(half*tread,L,0,Wd,zm-0.18,zm); m=n-half; run=half*tread
    for i in range(m):
        s=run*(1-(i+1)/m); put(s,s+run/m,Wd-w,Wd,zm+(i+1)*rise-0.22,zm+(i+1)*rise)
    obj(name,bm,ST)
for i in (0,1):
    for tag,r,ax in (('North',A,'x'),('South',B,'y'),('Entry',C,'y')):
        stair(f'HAAS_Int_Stair_{tag}_{i}',r,ax,LV[i],LV[i+1])
stair('HAAS_Int_Stair_Inner_2',D,'x',LV[2],LV[3])
# entry door landing (2.4) and the steps up to floor 1
x0,x1,y0,y1=V; bm=bmesh.new(); box(bm,x0+2.2,12.5,y0,y1,2.25,2.4)
for i in range(8): box(bm,x0+2.2-(i+1)*0.27,x0+2.2-i*0.27,y0,y1,2.25+i*0.175,2.4+(i+1)*0.175)
obj('HAAS_Int_Entry_Steps',bm,ST)
bm=bmesh.new(); x0,x1,y0,y1=E; box(bm,x0+0.15,x1-0.15,y0+0.15,y1-0.15,LV[0],LV[0]+2.4); obj('HAAS_Int_Elevator_Car',bm,EL)
bpy.ops.wm.save_mainfile(compress=True)
print('done')
