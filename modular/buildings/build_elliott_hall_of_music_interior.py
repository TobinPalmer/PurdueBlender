"""Elliott Hall of Music interior, basement to 5th floor, from references/ floor sheets (ELLT_Int_* objects).
Walls are the traced plan linework (walls.json from trace.py). Stairs, tiers and restroom fixtures are placed
from the same sheets. Also turns the B3 auditorium set 180 degrees so the stage is at the annex end and the
balcony at the lobby end, as drawn. Floor heights are estimates (no section drawing). Safe to re-run.
Usage: blender -b modular/buildings/elliott_hall_of_music.blend -P modular/buildings/build_elliott_hall_of_music_interior.py
"""
import bpy,bmesh,json,math,os
from mathutils import Matrix
HERE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'elliott_hall_of_music_interior')
W=json.load(open(os.path.join(HERE,'walls.json')))
TH=math.radians(39.3); C,S_=math.cos(TH),math.sin(TH)
def xy(a,b): return (a*C-b*S_, a*S_+b*C)
def bs(u,v): return (-30.6+(941-u)/11.75, 2.9+(425-v)/11.75)
def s1(u,v): return (-30.6+(962-v)/10.94, 2.9+(u-475)/10.94)
def s3(u,v): return (-21+(832-u)/13.3, 2.9+(412-v)/13.3)
Z={'basement':(-4.4,-0.2),'01':(0.3,4.6),'02':(4.8,9.4),'03':(9.6,14.2),'04':(14.4,19.0),'05':(19.2,22.2)}
NAME={'basement':'B','01':'F1','02':'F2','03':'F3','04':'F4','05':'F5'}
col=bpy.data.collections['Asset_elliott_hall_of_music']
root=bpy.data.objects['AssetRoot_elliott_hall_of_music']
for o in [o for o in bpy.data.objects if o.name.startswith('ELLT_Int_')]: bpy.data.objects.remove(o,do_unlink=True)
def mat(n,rgb):
    m=bpy.data.materials.get(n) or bpy.data.materials.new(n); m.diffuse_color=(*rgb,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    if p: p.inputs['Base Color'].default_value=(*rgb,1)
    return m
PL=mat('ELLT_Int_Plaster',(0.78,0.74,0.65)); FLR=mat('ELLT_Int_Terrazzo',(0.42,0.39,0.35)); ST=mat('ELLT_Int_Stair',(0.5,0.48,0.45))
FX=mat('ELLT_Int_Porcelain',(0.9,0.92,0.93)); PT=mat('ELLT_Int_Partition',(0.35,0.42,0.45))
def obj(name,bm,m):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o=bpy.data.objects.new(name,me); col.objects.link(o); o.parent=root; o.matrix_parent_inverse=root.matrix_world.inverted()
    return o
def prism(bm,pts,z0,z1):
    lo=[bm.verts.new((*xy(a,b),z0)) for a,b in pts]; hi=[bm.verts.new((*xy(a,b),z1)) for a,b in pts]; n=len(pts)
    bm.faces.new(lo); bm.faces.new(hi)
    for i in range(n): bm.faces.new((lo[i],lo[(i+1)%n],hi[(i+1)%n],hi[i]))
def box(bm,a0,a1,b0,b1,z0,z1): prism(bm,[(a0,b0),(a1,b0),(a1,b1),(a0,b1)],z0,z1)
def rect(f,u0,v0,u1,v1):
    p=[f(u0,v0),f(u1,v1)]; return sorted([p[0][0],p[1][0]]),sorted([p[0][1],p[1][1]])
# ---- walls
for sh,polys in W.items():
    z0,z1=Z[sh]; bm=bmesh.new(); edges=[]
    for loops in polys:
        for L in loops:
            vs=[bm.verts.new((*xy(a,b),z0)) for a,b in L]
            for i in range(len(vs)):
                try: edges.append(bm.edges.new((vs[i],vs[(i+1)%len(vs)])))
                except ValueError: pass
    bmesh.ops.triangle_fill(bm,edges=edges,use_beauty=True,use_dissolve=False)
    faces=bm.faces[:]
    r=bmesh.ops.extrude_face_region(bm,geom=faces)
    bmesh.ops.translate(bm,verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,0,z1-z0))
    obj(f'ELLT_Int_{NAME[sh]}_Walls',bm,PL)
# ---- basement slab and perimeter (footprint outline taken from the roof cap)
roof=bpy.data.objects['ELLT_Official_Footprint_Roof_Estimated_22_5m']
rb=bmesh.new(); rb.from_mesh(roof.data); rb.transform(roof.matrix_world)
top={f for f in rb.faces if all(abs(v.co.z-22.5)<0.05 for v in f.verts)}
slab=bmesh.new(); per=bmesh.new()
for f in top:
    co=[(v.co.x,v.co.y) for v in f.verts]
    for z in (-4.5,): slab.faces.new([slab.verts.new((x,y,z)) for x,y in co])
for e in rb.edges:
    if sum(f in top for f in e.link_faces)==1:
        p,q=[v.co for v in e.verts]; d=(q-p).normalized(); n=d.orthogonal(); n.z=0; n=d.cross((0,0,1))*0.2
        pts=[p+n,q+n,q-n,p-n]
        lo=[per.verts.new((c.x,c.y,-4.5)) for c in pts]; hi=[per.verts.new((c.x,c.y,0.0)) for c in pts]
        per.faces.new(lo); per.faces.new(hi)
        for i in range(4): per.faces.new((lo[i],lo[(i+1)%4],hi[(i+1)%4],hi[i]))
rb.free(); obj('ELLT_Int_B_Floor',slab,FLR); obj('ELLT_Int_B_Perimeter_Wall',per,PL)
# ---- upper floor slabs (rooms around the hall; hall itself is the B3 set)
def slabs(name,f,rects,z):
    bm=bmesh.new()
    for r in rects:
        (a0,a1),(b0,b1)=rect(f,*r); box(bm,a0,a1,b0,b1,z-0.15,z)
    obj(name,bm,FLR)
slabs('ELLT_Int_F1_Floor',s1,[(167,228,818,318),(345,150,640,228),(167,318,262,850),(720,318,818,850),(262,850,720,962)],0.3)
slabs('ELLT_Int_F2_Floor',bs,[(155,72,225,770),(225,72,640,122),(225,718,640,770),(640,72,828,175),(730,175,828,225),(640,660,828,770),(730,620,828,660)],4.8)
for n,z in (('F3',9.6),('F4',14.4)):
    slabs(f'ELLT_Int_{n}_Floor',s3,[(78,17,832,70),(78,754,832,808),(615,70,832,135),(615,695,832,754)],z)
# ---- stairs: two half flights with a landing, along the sheet's tread direction
def stair(name,f,r,axis,z0,z1):
    (a0,a1),(b0,b1)=rect(f,*r); bm=bmesh.new()
    n=max(6,int(round((z1-z0)/0.18))); half=n//2; rise=(z1-z0)/n
    la,lb=a1-a0,b1-b0; along_a=axis=='a'
    L,Wd=(la,lb) if along_a else (lb,la)
    land=min(1.2,L*0.25); tread=(L-land)/half; w=Wd/2-0.08
    def put(s0,s1_,t0,t1,zz0,zz1):
        if along_a: box(bm,a0+s0,a0+s1_,b0+t0,b0+t1,zz0,zz1)
        else: box(bm,a0+t0,a0+t1,b0+s0,b0+s1_,zz0,zz1)
    for i in range(half):
        put(i*tread,(i+1)*tread,0,w,z0+(i+1)*rise-0.22,z0+(i+1)*rise)
    zm=z0+half*rise
    put(half*tread,L,0,Wd,zm-0.18,zm)
    m=n-half
    for i in range(m):
        s=(half*tread)*(1-(i+1)/m); put(s,s+half*tread/m,Wd-w,Wd,zm+(i+1)*rise-0.22,zm+(i+1)*rise)
    obj(name,bm,ST)
# name, sheet boxes (display px), tread direction ('a' = along the building axis)
BST=[('BS11a',(292,258,372,287),'a'),('BS11b',(292,562,372,590),'a'),('BS07',(790,88,822,160),'b'),('BS04',(792,712,822,765),'b'),('BS06a',(1118,393,1190,412),'a'),('BS06b',(1118,440,1190,458),'a')]
for n,r,ax in BST: stair(f'ELLT_Int_B_Stair_{n}',bs,r,ax,-4.4,0.3)
F1=[('1S01',(345,165,452,222),'a'),('1S10',(528,165,640,222),'a'),('1S02',(178,242,218,303),'a'),('1S09',(772,242,812,303),'a'),('1S03',(173,592,208,682),'a'),('1S08',(785,592,818,682),'a'),('1S04',(182,810,220,840),'b'),('1S07',(770,810,804,840),'b'),('1S06',(464,1130,506,1170),'a')]
for n,r,ax in F1: stair(f'ELLT_Int_F1_Stair_{n}',s1,r,ax,0.3,4.8)
F2=[('2S09',(188,80,226,132),'b'),('2S02',(188,710,226,764),'b'),('2S08a',(408,80,482,97),'a'),('2S08b',(505,80,578,97),'a'),('2S03a',(408,745,482,762),'a'),('2S03b',(505,745,578,762),'a'),('2S07',(788,92,820,120),'b'),('2S04',(788,722,820,752),'b')]
for n,r,ax in F2: stair(f'ELLT_Int_F2_Stair_{n}',bs,r,ax,4.8,9.6)
F3=[('3S09',(112,32,162,58),'a'),('3S02',(112,768,162,794),'a'),('3S08',(357,30,420,52),'a'),('3S03',(357,774,420,798),'a'),('3S07',(788,44,822,92),'b'),('3S04',(788,757,822,795),'b')]
for n,r,ax in F3: stair(f'ELLT_Int_F3_Stair_{n}',s3,r,ax,9.6,14.4)
# ---- recital room 015 tiers (semicircle, rising outward)
bm=bmesh.new(); ca,cb=bs(614,425)
for i in range(6):
    r0=(30+i*21)/11.75; r1=r0+21/11.75
    for k in range(18):
        t0=math.radians(-90+k*10); t1=t0+math.radians(10)
        prism(bm,[(ca-r*math.cos(t),cb+r*math.sin(t)) for r,t in ((r0,t0),(r1,t0),(r1,t1),(r0,t1))],-4.4,-4.4+0.18*(i+1))
obj('ELLT_Int_B_Room015_Tiers',bm,FLR)
# ---- restroom fixtures
def restroom(tag,f,u,v,z,n=3,axis='a'):
    a,b=f(u,v); fx=bmesh.new(); pt=bmesh.new()
    for i in range(n):
        o=(i-(n-1)/2)*0.95
        pa,pb=(a+o,b) if axis=='a' else (a,b+o)
        box(fx,pa-0.19,pa+0.19,pb-0.25,pb+0.2,z,z+0.42); box(fx,pa-0.22,pa+0.22,pb+0.2,pb+0.38,z+0.35,z+0.8)
    for i in range(n+1):
        o=(i-n/2)*0.95
        if axis=='a': box(pt,a+o-0.02,a+o+0.02,b-0.7,b+0.45,z+0.25,z+1.9)
        else: box(pt,a-0.7,a+0.45,b+o-0.02,b+o+0.02,z+0.25,z+1.9)
    obj(f'ELLT_Int_{tag}_Restroom_Toilets',fx,FX); obj(f'ELLT_Int_{tag}_Restroom_Partitions',pt,PT)
restroom('B_Room040',bs,1028,226,-4.4,3,'b'); restroom('B_Room039',bs,1068,240,-4.4,3,'b')
restroom('F2_Room202',bs,322,97,4.8); restroom('F2_Room207',bs,322,748,4.8); restroom('F2_Room210',bs,750,660,4.8,2); restroom('F2_Room240',bs,797,197,4.8,2)
restroom('F3_Room343',s3,808,172,9.6,1)
# ---- first floor partitions the scan is too faint to trace (stage annex rooms 131-139, 120-122, 141)
def seg(bm,f,p,q,z0,z1,t=0.18):
    (a0,b0),(a1,b1)=f(*p),f(*q); L=math.hypot(a1-a0,b1-b0); na,nb=-(b1-b0)/L*t/2,(a1-a0)/L*t/2
    prism(bm,[(a0+na,b0+nb),(a1+na,b1+nb),(a1-na,b1-nb),(a0-na,b0-nb)],z0,z1)
bm=bmesh.new()
for p,q in [((265,1008),(325,998)),((285,1054),(338,1027)),((318,1088),(357,1050)),((367,1124),(392,1088)),((407,1150),(424,1110)),
            ((522,1160),(520,1116)),((577,1146),(554,1108)),((624,1118),(594,1087)),((662,1086),(624,1058)),((692,1050),(646,1028)),((716,1004),(656,988)),
            ((175,765),(262,765)),((205,765),(205,808)),((235,765),(235,808)),((722,765),(808,765)),((722,808),(808,808))]:
    seg(bm,s1,p,q,0.3,4.6)
for k in range(12):   # corridor wall 130A, with a door gap in every bay
    t0=math.radians(5+k*14.2); t1=t0+math.radians(9.5)
    seg(bm,s1,(475-158*math.cos(t0),962+158*math.sin(t0)),(475-158*math.cos(t1),962+158*math.sin(t1)),0.3,4.6)
obj('ELLT_Int_F1_Annex_Partitions',bm,PL)
# ---- auditorium set: point the stage down the building axis toward the annex (balcony at the lobby end)
stage=bpy.data.objects['ELLT_B3_stage']
if not stage.get('ellt_turned'):
    me=stage.data; W3=[stage.matrix_world@v.co for v in me.vertices]
    e=max(me.edges,key=lambda e:(W3[e.vertices[0]]-W3[e.vertices[1]]).xy.length)
    d=W3[e.vertices[1]]-W3[e.vertices[0]]
    ax=math.atan2(d.y,d.x)+math.pi/2                       # stage axis, either sense
    c=sum(W3,W3[0]*0)/len(W3)
    if math.cos(ax)*c.x+math.sin(ax)*c.y<0: ax+=math.pi    # toward where the stage sits now
    cx,cy=xy(-0.5,2.9)
    R=Matrix.Translation((cx,cy,0))@Matrix.Rotation(TH+math.pi-ax,4,'Z')
    for o in list(bpy.data.objects):
        if o.name.startswith(('ELLT_B3_','ELLT_R12_Pit_Lift','ELLT_Indicative_Wheelchair')):
            o.matrix_world=R@o.matrix_world; o['ellt_turned']=1
    print('turned from axis',round(math.degrees(ax),1))
bpy.ops.wm.save_mainfile(compress=True)
print('done',len([o for o in bpy.data.objects if o.name.startswith('ELLT_Int_')]))
