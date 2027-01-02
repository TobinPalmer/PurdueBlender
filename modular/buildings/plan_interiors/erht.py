# Earhart: basement and tower bath cores, extruded from the vector linework of the drive_erht sheets.
# Basement depth (3 m) and wall/fixture heights are estimated. Run once on the unmodified model.
import bpy,bmesh,math,os,sys,pymupdf
from mathutils import Vector
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))
BLEND=os.path.join(ROOT,'modular/buildings/massing_earhart_hall_0f14209.blend')
REF=os.path.join(ROOT,'research/second_pass/buildings/massing_earhart_hall_0f14209/references/drive_erht-%s.pdf')
bpy.ops.wm.open_mainfile(filepath=BLEND)
coll=bpy.data.collections['Asset_massing_earhart_hall_0f14209']
def segs(n):
    out=[]
    for g in pymupdf.open(REF%n)[0].get_drawings():
        w=round(g.get('width') or 0,2)
        for it in g['items']:
            if it[0]=='l': out.append((w,(it[1].x,it[1].y),(it[2].x,it[2].y),'l'))
            elif it[0]=='c':
                xs=[p.x for p in it[1:]];ys=[p.y for p in it[1:]]
                out.append((w,(min(xs),min(ys)),(max(xs),max(ys)),'c'))
            elif it[0]=='re':
                r=it[1];p=[(r.x0,r.y0),(r.x1,r.y0),(r.x1,r.y1),(r.x0,r.y1)]
                out+=[(w,a,b,'l') for a,b in zip(p,p[1:]+p[:1])]
    return out
def axis(a,b):
    dx,dy=abs(a[0]-b[0]),abs(a[1]-b[1]);return min(dx,dy)<=0.05*max(dx,dy)
def drop_glyphs(S):
    par={}
    def f(k):
        par.setdefault(k,k)
        while par[k]!=k: par[k]=par[par[k]];k=par[k]
        return k
    K=lambda p:(round(p[0]*2),round(p[1]*2))
    for s in S: par[f(K(s[1]))]=f(K(s[2]))
    bb={}
    for s in S:
        r=f(K(s[1]));b=bb.setdefault(r,[1e9,1e9,-1e9,-1e9])
        for p in s[1:3]: b[0]=min(b[0],p[0]);b[1]=min(b[1],p[1]);b[2]=max(b[2],p[0]);b[3]=max(b[3],p[1])
    return [s for s in S if max(bb[f(K(s[1]))][2]-bb[f(K(s[1]))][0],bb[f(K(s[1]))][3]-bb[f(K(s[1]))][1])>6]
def reg(S,guess):
    ax=[p for s in S if s[3]=='l' and axis(s[1],s[2]) and math.dist(s[1],s[2])>5 for p in s[1:3]]
    gx0,gx1,gy0,gy1=guess
    x0=min(p[0] for p in ax if abs(p[0]-gx0)<5);x1=max(p[0] for p in ax if abs(p[0]-gx1)<5)
    y0=min(p[1] for p in ax if abs(p[1]-gy0)<5 and (p[0]<gx0+70 or p[0]>gx1-70))
    y1=max(p[1] for p in ax if abs(p[1]-gy1)<5 and (p[0]<gx0+70 or p[0]>gx1-70))
    sx=85.48/(x1-x0);sy=70.2/(y1-y0)
    return lambda p:(-997.24+(p[0]-x0)*sx,-139.2-(p[1]-y0)*sy)
def mat(n,c=None):
    m=bpy.data.materials.get(n)
    if not m:
        m=bpy.data.materials.new(n);m.diffuse_color=c
    return m
groups={}
F=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]
def prism(g,m,q,z0,z1):
    G=groups.setdefault((g,m),([],[]));n=len(G[0])
    G[0].extend([(x,y,z0) for x,y in q]+[(x,y,z1) for x,y in q]);G[1].extend([[i+n for i in f] for f in F])
def box(g,m,x0,y0,x1,y1,z0,z1):
    x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));prism(g,m,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1)
def wall(g,m,a,b,z0,z1,t=0.08):
    a=Vector(a);b=Vector(b)
    if (b-a).length<0.04: return
    d=(b-a).normalized();n=Vector((-d.y,d.x))*t/2
    prism(g,m,[tuple(a-n),tuple(b-n),tuple(b+n),tuple(a+n)],z0,z1)
# ---- basement
Z=-3.0;T=-0.12;s110=1224/1333
S=segs('b');M=reg(S,(229*s110,1111*s110,73*s110,792*s110))
def R(x0,y0,x1,y1): a=M((x0*s110,y0*s110));b=M((x1*s110,y1*s110));return (min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1]))
for r in ((229,73,352,792),(988,73,1111,792),(352,233,988,686),(467,108,575,233),(575,168,765,233),(475,676,865,690)):
    box('Basement_Floor','ERHT_Lobby_Terrazzo',*R(*r),Z-0.15,Z)
stairs=[R(*r) for r in ((244,152,282,187),(1062,152,1098,187),(244,677,280,712),(1062,677,1096,712),(736,183,752,213))]
inside=lambda p,r:r[0]<=p[0]<=r[2] and r[1]<=p[1]<=r[3]
wl=drop_glyphs([s for s in S if s[3]=='l' and s[0] in (0.12,0.17,0.06)])
for w,a,b,t in wl:
    if not axis(a,b): continue
    A,B=M(a),M(b)
    if any(inside(A,r) and inside(B,r) and math.dist(A,B)<2.2 for r in stairs): continue
    wall('Basement_Walls','ERHT_Int_Warm_Plaster',A,B,Z,T)
for r in stairs:
    n=14;h=(0.04-Z)/n;mid=(r[1]+r[3])/2
    alongx=(r[2]-r[0])>=(r[3]-r[1])*1.0
    for i in range(n):
        if alongx: box('Basement_Stair_treads','ERHT_Brushed_Stainless',r[0]+.6+(r[2]-r[0]-1.2)*i/n,r[1]+.15,r[0]+.6+(r[2]-r[0]-1.2)*(i+1)/n,mid,Z,Z+h*(i+1))
        else: box('Basement_Stair_treads','ERHT_Brushed_Stainless',r[0]+.15,r[1]+.6+(r[3]-r[1]-1.2)*i/n,(r[0]+r[2])/2,r[1]+.6+(r[3]-r[1]-1.2)*(i+1)/n,Z,Z+h*(i+1))
# ---- bath cores, floors 1-8
cores={'West':(-990.75,-179.1,-985.6,-162.7),'East':(-923.5,-178.9,-918.6,-162.7)}
tops=[0.04,2.36,5.0,7.64,10.28,12.92,15.56,18.2]
removed=0
for side,c in cores.items():
    o=bpy.data.objects[f'ERHT_Interior_{side}Tower'];bm=bmesh.new();bm.from_mesh(o.data);mw=o.matrix_world
    dead=[f for f in bm.faces if inside(mw@f.calc_center_median(),c) and any(z+0.06<(mw@f.calc_center_median()).z<z+2.2 for z in tops)]
    removed+=len(dead);bmesh.ops.delete(bm,geom=dead,context='FACES');bm.to_mesh(o.data);bm.free()
mat('ERHT_Restroom_Floor_Tile')
for fl,z in enumerate(tops,1):
    S=segs(str(fl))
    g=(273*s110,1067*s110,107*s110,757*s110) if fl<3 else (251.6,981,99,694)
    M=reg(S,g)
    m=[(w,M(a),M(b),t) for w,a,b,t in S]
    for side,c in cores.items():
        pad=(c[0]-.15,c[1]-.15,c[2]+.15,c[3]+.15)
        raw=[S[i] for i,s in enumerate(m) if inside(s[1],pad) and inside(s[2],pad)]
        box(f'Bath_{side}_Floor','ERHT_Restroom_Floor_Tile',*c,z,z+0.02)
        for w,a,b,t in drop_glyphs([s for s in raw if s[3]=='l']):
            if not axis(a,b): continue
            if w==0.06: wall(f'Bath_{side}_Fixtures','ERHT_Restroom_Stall_Slate',M(a),M(b),z+0.02,z+1.5,0.04)
            else: wall(f'Bath_{side}_Walls','ERHT_Int_Warm_Plaster',M(a),M(b),z,z+2.28)
        for w,a,b,t in raw:
            if t=='c' and max(b[0]-a[0],b[1]-a[1])<3.2 and min(b[0]-a[0],b[1]-a[1])>0.6:
                A,B=M(a),M(b);box(f'Bath_{side}_Porcelain_toilet_sink','ERHT_White_Porcelain',A[0],A[1],B[0],B[1],z+0.02,z+0.45)
for (g,m),(vs,fs) in groups.items():
    me=bpy.data.meshes.new(f'ERHT_{g}');me.from_pydata(vs,[],fs);me.materials.append(bpy.data.materials[m])
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    coll.objects.link(bpy.data.objects.new(me.name,me))
print('removed faces',removed,'objects',len(groups))
bpy.ops.wm.save_as_mainfile(filepath=BLEND,compress=True)
