"""Put back furniture an interior rebuild dropped, without touching anything already in the file.
usage: blender -b --factory-startup -P restore_furniture.py -- OLD.blend CURRENT.blend OUT.blend 'CFG_JSON'
OLD is the pre-rebuild file (commit 802ee69c). Groups that cross current walls or stairs, or have no floor, are dropped whole."""
import bpy,bmesh,re,sys,json,collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
old,new,out,cfg=sys.argv[sys.argv.index('--')+1:]
cfg=json.loads(cfg)
INC=re.compile(cfg['inc']); EXC=re.compile(cfg['exc'],re.I)
bpy.ops.wm.open_mainfile(filepath=new,load_ui=False)
now={o.name for o in bpy.data.objects}
BLOCK=re.compile(cfg.get('block',r'wall|core|stair|rail|column|elevator|shaft|_Ext_|brick|Bench_desk|Seats|partition'),re.I)
FLOOR=re.compile(cfg.get('floor',r'slab|floor|tier|carpet|terrazzo|concrete'),re.I)
def soup(rx,skip=None):
    V=[];F=[]
    for o in bpy.data.objects:
        if o.type!='MESH' or not rx.search(o.name) or (skip and skip.search(o.name)): continue
        M=o.matrix_world;b=len(V);V+=[M@v.co for v in o.data.vertices];F+=[[b+i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V,F) if F else None
walls=soup(BLOCK,re.compile(r'RoomNumber|Marker|Mural|Slab',re.I)); floors=soup(FLOOR)
before={o.name:(len(o.data.vertices) if o.type=='MESH' else 0) for o in bpy.data.objects}
# candidates from the old file
with bpy.data.libraries.load(old) as (src,dst):
    dst.objects=[n for n in src.objects if n not in now and INC.search(n) and not EXC.search(n)]
objs=[o for o in dst.objects if o and o.type=='MESH']
tmp=bpy.data.collections.new('tmp');bpy.context.scene.collection.children.link(tmp)
world={}
for o in objs:
    tmp.objects.link(o)
bpy.context.view_layer.update()
for o in objs: world[o.name]=o.matrix_world.copy()
# drop architecture faces that share an object with furniture
MEXC=re.compile(cfg['mexc'],re.I) if cfg.get('mexc') else None
if MEXC:
    for o in objs:
        bm=bmesh.new();bm.from_mesh(o.data)
        dead=[f for f in bm.faces if f.material_index<len(o.data.materials) and o.data.materials[f.material_index] and MEXC.search(o.data.materials[f.material_index].name.split('_',1)[-1])]
        bmesh.ops.delete(bm,geom=dead,context='FACES');bm.to_mesh(o.data);bm.free()
# islands
isl=[]
for o in objs:
    bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table();seen=set();M=world[o.name]
    g=re.match(cfg.get('group',r'(.*?)_(?:int_|dark_metal|silver|cms_|prime_|stone|[A-Z][a-z]+$)'),o.name); g=g.group(1) if g else o.name
    for f0 in bm.faces:
        if f0 in seen: continue
        st=[f0];seen.add(f0);fs=[]
        while st:
            f=st.pop();fs.append(f)
            for v in f.verts:
                for h in v.link_faces:
                    if h not in seen: seen.add(h);st.append(h)
        vs=list({v for f in fs for v in f.verts});P=[M@v.co for v in vs];ix={v:i for i,v in enumerate(vs)}
        lo=[min(p[i] for p in P) for i in range(3)];hi=[max(p[i] for p in P) for i in range(3)]
        isl.append(dict(o=o.name,g=g,idx=[f.index for f in fs],lo=lo,hi=hi,P=P,F=[[ix[v] for v in f.verts] for f in fs]))
    bm.free()
# pieces: touching islands of the same group
par=list(range(len(isl)))
def find(i):
    while par[i]!=i: par[i]=par[par[i]];i=par[i]
    return i
T=cfg.get('T',0.04)
order=sorted(range(len(isl)),key=lambda i:isl[i]['lo'][0])
for a,i in enumerate(order):
    A=isl[i]
    for j in order[a+1:]:
        B=isl[j]
        if B['lo'][0]>A['hi'][0]+T: break
        if A['g']==B['g'] and all(A['lo'][k]<=B['hi'][k]+T and B['lo'][k]<=A['hi'][k]+T for k in (1,2)): par[find(i)]=find(j)
pieces=collections.defaultdict(list)
for i in range(len(isl)): pieces[find(i)].append(isl[i])
why=collections.Counter();keep=collections.defaultdict(set)
PL=list(pieces.values())
BB=[([min(x['lo'][k] for x in pc) for k in range(3)],[max(x['hi'][k] for x in pc) for k in range(3)]) for pc in PL]
small=[i for i,(l,h) in enumerate(BB) if h[2]-l[2]<2.4 and max(h[0]-l[0],h[1]-l[1])<6]
cp=list(range(len(PL)))
def cf(i):
    while cp[i]!=i: cp[i]=cp[cp[i]];i=cp[i]
    return i
G=cfg.get('gap',0.35)
for n,i in enumerate(small):
    for j in small[n+1:]:
        (al,ah),(bl,bh)=BB[i],BB[j]
        if all(al[k]<=bh[k]+G and bl[k]<=ah[k]+G for k in (0,1)) and abs(al[2]-bl[2])<1.6: cp[cf(i)]=cf(j)
passed={};
for ix,pc in enumerate(PL):
    lo=[min(x['lo'][k] for x in pc) for k in range(3)];hi=[max(x['hi'][k] for x in pc) for k in range(3)]
    V=[];F=[]
    for x in pc:
        b=len(V);V+=x['P'];F+=[[b+i for i in f] for f in x['F']]
    if walls and BVHTree.FromPolygons(V,F).overlap(walls): why['crosses wall']+=1;passed[ix]=False;continue
    if hi[2]-lo[2]>cfg.get('maxh',99): why['too tall']+=1;passed[ix]=False;continue
    if max(hi[0]-lo[0],hi[1]-lo[1])<cfg.get('minw',0): why['orphan bit']+=1;passed[ix]=False;continue
    c=Vector(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]+0.5))
    if walls and any(walls.ray_cast(c,Vector(d))[0] is None for d in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0))): why['outside']+=1;passed[ix]=False;continue
    ok=False
    for fx,fy in ((.5,.5),(.15,.15),(.85,.85),(.15,.85),(.85,.15)):
        p=Vector((lo[0]+(hi[0]-lo[0])*fx,lo[1]+(hi[1]-lo[1])*fy,lo[2]+0.12))
        h=floors.ray_cast(p,Vector((0,0,-1)),0.45)
        if h[0] is not None: ok=True;break
    if not ok: why['no floor under']+=1;passed[ix]=False;continue
    passed[ix]=True
bad={cf(i) for i in small if not passed[i]}
ext=collections.defaultdict(lambda:[[1e9]*2,[-1e9]*2])
for i,(l,h) in enumerate(BB):
    if passed[i]:
        e=ext[cf(i)]
        for k in (0,1): e[0][k]=min(e[0][k],l[k]);e[1][k]=max(e[1][k],h[k])
for ix,pc in enumerate(PL):
    if not passed[ix]: continue
    if cf(ix) in bad: why['group partly blocked']+=1;continue
    e=ext[cf(ix)]
    if max(e[1][0]-e[0][0],e[1][1]-e[0][1])<cfg.get('lone',0.75): why['lone bit']+=1;continue
    why['kept']+=1
    for x in pc: keep[x['o']].update(x['idx'])
coll=bpy.data.collections[cfg['coll']];root=bpy.data.objects.get(cfg['root'])
added=0
for o in objs:
    tmp.objects.unlink(o)
    if o.name not in keep: bpy.data.objects.remove(o);continue
    bm=bmesh.new();bm.from_mesh(o.data);bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index not in keep[o.name]],context='FACES')
    o.parent=None;o.matrix_world=world[o.name]
    bm.to_mesh(o.data);bm.free()
    # reuse the current file's materials
    for s,m in enumerate(o.data.materials):
        if m:
            base=re.sub(r'\.\d{3}$','',m.name)
            if base!=m.name and base in bpy.data.materials: o.data.materials[s]=bpy.data.materials[base]
    coll.objects.link(o)
    if root: o.parent=root;o.matrix_parent_inverse=root.matrix_world.inverted()
    added+=1
bpy.data.collections.remove(tmp)
bpy.context.view_layer.update()
for n,v in before.items():
    assert n in bpy.data.objects and (bpy.data.objects[n].type!='MESH' or len(bpy.data.objects[n].data.vertices)==v),n
print('RES',dict(why),'objects added',added,'faces',sum(len(v) for v in keep.values()))
bpy.ops.wm.save_as_mainfile(filepath=out,compress=True,copy=True)
