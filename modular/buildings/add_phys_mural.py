import bpy,math,random,hashlib,sys
from mathutils import Vector
random.seed(7)
a=math.radians(-50.8); ca,sa=math.cos(a),math.sin(a)
P=lambda u,v,z:Vector((u*ca-v*sa,u*sa+v*ca,z))
UC,ZC,V=0.95,12.78,15.93
def rooms():
    h=hashlib.sha256()
    for o in sorted(bpy.data.objects,key=lambda o:o.name):
        if 'RoomNumber' in o.name:
            h.update(o.name.encode()+str([tuple(round(c,5) for c in o.matrix_world@v.co) for v in o.data.vertices] if o.type=='MESH' else o.matrix_world).encode())
    return h.hexdigest()
before=rooms()
assert not [o for o in bpy.data.objects if 'CMSMural' in o.name]
G={}
def poly(key,pts,layer):
    vs,fs=G.setdefault(key,([],[])); n=len(vs)
    q=[P(u,V-layer,z) for u,z in pts]; vs.extend(q)
    face=list(range(n,n+len(q)))
    nrm=(q[1]-q[0]).cross(q[2]-q[0]); front=P(0,-1,0)
    fs.append(face if nrm.dot(front)>0 else face[::-1])
rect=lambda k,u0,u1,z0,z1,l:poly(k,[(u0,z0),(u1,z0),(u1,z1),(u0,z1)],l)
pol=lambda r,t:(UC+r*math.cos(t),ZC+r*math.sin(t))
def sector(k,r0,r1,t0,t1,l,n=1):
    for i in range(n):
        x=t0+(t1-t0)*i/n; y=t0+(t1-t0)*(i+1)/n
        poly(k,[pol(r0,x),pol(r1,x),pol(r1,y),pol(r0,y)],l)
def disc(k,r,l,n=64): poly(k,[pol(r,2*math.pi*i/n) for i in range(n)],l)
rect('black',-2.35,4.25,11.30,14.28,0.004)
# surrounding detector structure (blue/steel modules seen at the photo edges)
for ring,(r0,r1) in enumerate([(1.45,1.72),(1.80,2.15),(2.24,2.62),(2.70,3.05)]):
    n=24+ring*6
    for i in range(n):
        t0=2*math.pi*(i+0.12)/n; t1=2*math.pi*(i+0.80)/n
        c=[pol(r0,t0),pol(r1,t0),pol(r1,t1),pol(r0,t1)]
        if all(-2.3<u<4.2 and 11.35<z<14.23 for u,z in c):
            k=random.choice(['blue','blue','navy','steel'])
            poly(k,c,0.008); sector('cyan' if random.random()<.3 else 'dsteel',r0+.06,r0+.10,t0+.01,t1-.01,0.010)
disc('black',1.39,0.012)
disc('dark',1.32,0.014)
for i in range(260):
    t=2*math.pi*i/260+random.uniform(-.008,.008); w=random.uniform(.004,.011)
    r0=random.uniform(.63,.85); r1=random.uniform(max(r0+.15,1.0),1.30); sk=random.uniform(-.06,.06)
    k=random.choices(['orange','copper','red','steel','green','silver'],[34,28,14,12,5,7])[0]
    poly(k,[pol(r0,t-w/r0),pol(r1,t+sk-w/r1),pol(r1,t+sk+w/r1),pol(r0,t+w/r0)],0.016+random.random()*.003)
for radius,n,off in [(0.76,14,0.0),(0.98,20,0.5),(1.19,26,0.25)]:
    for i in range(n):
        t=2*math.pi*(i+off)/n
        cu,cz=pol(radius,t); er=(math.cos(t),math.sin(t)); et=(-math.sin(t),math.cos(t))
        box=lambda hr,ht,dr=0:[(cu+er[0]*(sr*hr+dr)+et[0]*st*ht,cz+er[1]*(sr*hr+dr)+et[1]*st*ht) for sr,st in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        poly('cream',box(.055,.065),0.021); poly('amber',box(.022,.055,-.012),0.023)
disc('black',0.64,0.026)
for r,k in [(.60,'dsteel'),(.54,'steel'),(.48,'dsteel'),(.42,'silver'),(.36,'dsteel'),(.30,'steel')]:
    n=int(r*90)
    for i in range(n): sector(k,r-.028,r,2*math.pi*i/n,2*math.pi*(i+.68)/n,0.028)
disc('dark',0.22,0.030); disc('silver',0.19,0.032); disc('dsteel',0.135,0.034); disc('steel',0.10,0.036)
disc('black',0.045,0.040)
for i in range(12):
    t=2*math.pi*i/12; cu,cz=pol(.163,t)
    poly('black',[(cu+.012*math.cos(q*math.pi/4),cz+.012*math.sin(q*math.pi/4)) for q in range(8)],0.038)
    sector('silver',.05,.095,t-.04,t+.04,0.038)
col={'black':(.004,.004,.006,0,.8),'dark':(.035,.025,.022,0,.7),'navy':(.01,.025,.08,.2,.5),'blue':(.02,.10,.32,.3,.4),'cyan':(.08,.35,.55,.2,.4),
'steel':(.28,.30,.32,.7,.35),'dsteel':(.09,.10,.11,.6,.45),'silver':(.62,.64,.66,.8,.28),'orange':(.85,.24,.015,0,.45),'copper':(.45,.17,.05,.6,.4),
'red':(.35,.025,.012,0,.5),'green':(.03,.18,.07,0,.5),'cream':(.80,.74,.55,0,.4),'amber':(.95,.36,.01,0,.4)}
root=bpy.data.objects['AssetRoot_physics_building']; coll=bpy.data.collections['Asset_physics_building']
for k,(vs,fs) in G.items():
    m=bpy.data.materials.new('PHYS_Int_CMS_'+k); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']; r,g,bl,met,rough=col[k]
    b.inputs['Base Color'].default_value=(r,g,bl,1); b.inputs['Metallic'].default_value=met; b.inputs['Roughness'].default_value=rough
    m.diffuse_color=(r,g,bl,1)
    me=bpy.data.meshes.new('PHYS_Int_3F_CMSMural_'+k); me.from_pydata([tuple(v) for v in vs],[],fs); me.materials.append(m); me.validate()
    o=bpy.data.objects.new(me.name,me); coll.objects.link(o); o.parent=root; o.matrix_parent_inverse=root.matrix_world.inverted()
bpy.context.view_layer.update()
assert rooms()==before
print('ROOMS_UNCHANGED',before[:16],'objects',len(G),'faces',sum(len(f) for _,f in G.values()))
bpy.ops.wm.save_as_mainfile(filepath='/tmp/out/physics_building_phys_3bf42f3.blend',compress=True,copy=True)
