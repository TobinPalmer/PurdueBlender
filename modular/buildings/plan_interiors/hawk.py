# Hawkins: basement + floors 2-10 partitions and central service cores, traced from the scanned floor sheets
# (floor 2 sheet is typical for 3-10). Registration, basement depth (3.2 m) and heights are estimates.
# Needs pymupdf, numpy, pillow. Run once on the unmodified model.
import bpy,bmesh,os,sys,numpy as np,pymupdf
from mathutils import Vector
from PIL import Image,ImageFilter
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..')) if '--' not in sys.argv else sys.argv[sys.argv.index('--')+1]
BLEND=os.path.join(ROOT,'modular/buildings/hawkins_hall_282335f.blend')
REF=os.path.join(ROOT,'research/second_pass/buildings/hawkins_hall_282335f/references/Hawkins_Hall_floor_%s_undated_01.pdf')
def walls(n,minlen=55):
    pg=pymupdf.open(REF%n)[0].get_pixmap(matrix=pymupdf.Matrix(220/72,220/72),colorspace=pymupdf.csGRAY)
    im=Image.frombytes('L',(pg.width,pg.height),pg.samples)
    m=im.point(lambda v:255 if v<140 else 0).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    a=np.array(m)>0
    par=[];runs=[];prev=[]
    def f(i):
        while par[i]!=i: par[i]=par[par[i]];i=par[i]
        return i
    for y in range(a.shape[0]):
        d=np.diff(np.concatenate(([0],a[y].astype(np.int8),[0])));cur=[]
        for x0,x1 in zip(np.where(d==1)[0],np.where(d==-1)[0]):
            i=len(runs);runs.append((y,int(x0),int(x1)));par.append(i);cur.append(i)
            for j in prev:
                if runs[j][1]<=x1 and runs[j][2]>=x0: par[f(j)]=f(i)
        prev=cur
    bb={}
    for i,(y,x0,x1) in enumerate(runs):
        b=bb.setdefault(f(i),[x0,y,x1,y]);b[0]=min(b[0],x0);b[2]=max(b[2],x1);b[3]=y
    keep={r for r,b in bb.items() if max(b[2]-b[0],b[3]-b[1])>minlen}
    o=np.zeros_like(a)
    for i,(y,x0,x1) in enumerate(runs):
        if f(i) in keep: o[y,x0:x1]=True
    return o,sorted((bb[r] for r in keep),key=lambda b:-(b[2]-b[0])*(b[3]-b[1]))
def rects(o):
    # 2x2 downsample, then merge identical runs on consecutive rows
    h,w=o.shape[0]//2*2,o.shape[1]//2*2
    s=o[:h,:w].reshape(h//2,2,w//2,2).sum((1,3))>=2
    open_={};out=[]
    for y in range(s.shape[0]+1):
        cur=set()
        if y<s.shape[0]:
            d=np.diff(np.concatenate(([0],s[y].astype(np.int8),[0])))
            cur=set(zip(np.where(d==1)[0].tolist(),np.where(d==-1)[0].tolist()))
        for k in list(open_):
            if k not in cur: out.append((k[0]*2,open_.pop(k)*2,k[1]*2,y*2))
        for k in cur: open_.setdefault(k,y)
    return out

bpy.ops.wm.open_mainfile(filepath=BLEND)
coll=bpy.data.collections['Asset_hawkins_hall_282335f']
# the sheets are drawn rotated 180 degrees from the model (footprint only fits that way)
def M2(px,py): return (150.7+(1146-px)*0.05095,-461.4-(2033-py)*0.05045)
EX,EY=M2(676,1304)
def MB(px,py): return (EX-(px-900)*0.051,EY+(py-1372)*0.05045)
groups={}
F=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]
def box(g,m,a,b,z0,z1):
    x0,x1=sorted((a[0],b[0]));y0,y1=sorted((a[1],b[1]))
    G=groups.setdefault((g,m),([],[]));n=len(G[0])
    q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    G[0].extend([(x,y,z0) for x,y in q]+[(x,y,z1) for x,y in q]);G[1].extend([[i+n for i in f] for f in F])
def hit(a,b,r): return min(a[0],b[0])<r[2] and max(a[0],b[0])>r[0] and min(a[1],b[1])<r[3] and max(a[1],b[1])>r[1]
def stair(g,r,z0,z1):
    n=14;x0,y0,x1,y1=r
    for i in range(n): box(g,'HAWK_Int_nosing_dark',(x0+.15,y0+(y1-y0)*i/n),((x0+x1)/2,y0+(y1-y0)*(i+1)/n),z0,z0+(z1-z0)*(i+1)/n)
def R(M,x0,y0,x1,y1):
    a,b=M(x0,y0),M(x1,y1);return (min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1]))
floors=[4.1,7.0,9.9,12.8,15.7,18.6,21.5,24.4,27.3]
# footprints of the model's own end stairs, which stay
mstair=[]
o=bpy.data.objects['HAWK_Int_nosing_dark'];pts=[o.matrix_world@v.co for v in o.data.vertices]
for sx in (lambda p:p.x<165 and p.y>-480, lambda p:p.x>180 and p.y>-505, lambda p:p.x>180 and p.y<-530):
    q=[p for p in pts if sx(p) and 4<p.z<30]
    if q: mstair.append((min(p.x for p in q),min(p.y for p in q),max(p.x for p in q),max(p.y for p in q)))
print('model stairs',[[round(v,1) for v in r] for r in mstair])
names='plaster_wall oak_wood walnut bedding_white mattress_navy chair_black fabric_gold fabric_green laminate_white vinyl_cream baseboard accent_sage accent_gold leaf_green leaf_olive soil_dark leather_tan screen_dark sconce_warm'.split()
removed=0
for n in names:
    o=bpy.data.objects.get('HAWK_Int_'+n)
    if not o: continue
    bm=bmesh.new();bm.from_mesh(o.data);mw=o.matrix_world
    def gone(f):
        c=mw@f.calc_center_median()
        if any(r[0]-.3<c.x<r[2]+.3 and r[1]-.3<c.y<r[3]+.3 for r in mstair): return False
        return any(z+0.03<c.z<z+2.58 for z in floors)
    dead=[f for f in bm.faces if gone(f)];removed+=len(dead)
    bmesh.ops.delete(bm,geom=dead,context='FACES');bm.to_mesh(o.data);bm.free()
# typical floor
o2,_=walls('02')
inset=lambda x0,y0,x1,y1: x0>820 and y1<900   # manager's-suite inset
sheet_stairs=[(319,268,384,344),(319,1141,384,1221),(942,1814,1004,1892)]
for x0,y0,x1,y1 in rects(o2):
    if x0<190 or x1>1160 or y0<130 or y1>2040 or inset(x0,y0,x1,y1): continue
    if any(x0>=s[0] and x1<=s[2] and y0>=s[1] and y1<=s[3] for s in sheet_stairs): continue
    a,b=M2(x0,y0),M2(x1,y1)
    if any(hit(a,b,r) for r in mstair): continue
    for z in floors: box('F02_10_Walls','HAWK_Int_plaster_wall',a,b,z,z+2.55)
for s in sheet_stairs:
    for z in floors[:-1]: stair('F02_10_CoreStair_treads',R(M2,*s),z,z+2.9)
# basement
Z=-3.2
ob,_=walls('basement',45)
for x0,y0,x1,y1 in rects(ob):
    if x0<400 or x1>1530 or y0<160 or y1>2100: continue
    # handwritten labels and ladder/step lines on the scan, not walls
    if any(x0>=r[0] and x1<=r[2] and y0<r[3] and y1>r[1] for r in ((674,748,744,800),(686,670,740,716),(436,1184,480,1244),(792,1300,980,1346),(792,1378,834,1424),(1304,1292,1362,1336),(494,1416,532,1476))): continue
    box('Basement_Walls','HAWK_Int_plaster_wall',MB(x0,y0),MB(x1,y1),Z,-0.12)
def D(x0,y0,x1,y1): f=2.684;return (x0*f-1602,y0*f,x1*f-1602,y1*f)
for d in ((758,71,868,525),(868,432,982,580),(858,480,982,580),(980,440,1105,512),(1105,443,1152,497),(980,512,1105,778)):
    x0,y0,x1,y1=D(*d);box('Basement_Floor','HAWK_Int_concrete_struct',MB(x0,y0),MB(x1,y1),Z-.15,Z)
for (g,m),(vs,fs) in groups.items():
    me=bpy.data.meshes.new('HAWK_Int_'+g);me.from_pydata(vs,[],fs);me.materials.append(bpy.data.objects[m].data.materials[0])
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    coll.objects.link(bpy.data.objects.new(me.name,me))
print('removed',removed,[k[0] for k in groups])
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+2] if '--' in sys.argv else BLEND,compress=True,copy='--' in sys.argv)
