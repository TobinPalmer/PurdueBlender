# Hillenbrand: wing A suite baths, room walls and end stairs (floors 1-8) and the whole-complex basement,
# extruded from the vector linework of sheets hill-2..8 and hill-b. Floor 1 sheet is a raster scan, so floor 1
# uses the hill-2 linework (same layout). Basement depth and wall/fixture heights are estimated.
# Run once on the unmodified model: python hill.py <repo> <out.blend>
import bpy,bmesh,math,os,sys,pymupdf
from mathutils import Vector
from PIL import Image,ImageDraw
ROOT=os.path.abspath(sys.argv[1])
BLEND=os.path.join(ROOT,'modular/buildings/massing_hillenbrand_hall_a71e418.blend')
REF=os.path.join(ROOT,'research/second_pass/buildings/massing_hillenbrand_hall_a71e418/references/hill-%s.pdf')
bpy.ops.wm.open_mainfile(filepath=BLEND)
coll=bpy.data.collections['Asset_massing_hillenbrand_hall_a71e418']
def load(n):
    p=pymupdf.open(REF%n)[0];M=p.rotation_matrix;L=[];C=[]
    for g in p.get_drawings():
        w=round(g.get('width') or 0,2)
        for it in g['items']:
            if it[0]=='c': C.append((w,[((q*M).x,(q*M).y) for q in it[1:]]))
            elif it[0]=='l': L.append((w,tuple(it[1]*M),tuple(it[2]*M)))
            elif it[0] in ('re','qu'):
                r=it[1];q=[r.tl,r.tr,r.br,r.bl] if it[0]=='re' else [r.ul,r.ur,r.lr,r.ll]
                q=[tuple(a*M) for a in q];L+=[(w,a,b) for a,b in zip(q,q[1:]+q[:1])]
    return L,C
def axis(a,b):
    dx,dy=abs(a[0]-b[0]),abs(a[1]-b[1]);return min(dx,dy)<=0.04*max(dx,dy)
def bbox(P): return (min(p[0] for p in P),min(p[1] for p in P),max(p[0] for p in P),max(p[1] for p in P))
def comps(items,ends,tol=0.5):
    par=list(range(len(items)))
    def f(k):
        while par[k]!=k: par[k]=par[par[k]];k=par[k]
        return k
    grid={}
    for i,s in enumerate(items):
        for p in ends(s):
            k=(round(p[0]/tol),round(p[1]/tol))
            for dx in (-1,0,1):
                for dy in (-1,0,1):
                    for j,q in grid.get((k[0]+dx,k[1]+dy),()):
                        if math.dist(p,q)<=tol: par[f(i)]=f(j)
            grid.setdefault(k,[]).append((i,p))
    out={}
    for i,s in enumerate(items): out.setdefault(f(i),[]).append(s)
    return list(out.values())
inside=lambda p,r,pad=0:r[0]-pad<=p[0]<=r[2]+pad and r[1]-pad<=p[1]<=r[3]+pad
groups={}
F=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]
def prism(g,m,q,z0,z1):
    G=groups.setdefault((g,m),([],[]));n=len(G[0])
    G[0].extend([(x,y,z0) for x,y in q]+[(x,y,z1) for x,y in q]);G[1].extend([[i+n for i in f] for f in F])
def box(g,m,x0,y0,x1,y1,z0,z1):
    x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));prism(g,m,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1)
def wall(g,m,a,b,z0,z1,t=0.07):
    a=Vector(a);b=Vector(b)
    if (b-a).length<0.04: return
    d=(b-a).normalized();n=Vector((-d.y,d.x))*t/2
    prism(g,m,[tuple(a-n),tuple(b-n),tuple(b+n),tuple(a+n)],z0,z1)
wallrects=[]  # (x0,y0,x1,y1,z) footprints of new floor walls
def flight(g,x0,y0,x1,y1,along,z0,z1,rev=False,n=9):
    for i in range(n):
        a,b=i/n,(i+1)/n
        if rev: a,b=1-b,1-a
        top=z0+(z1-z0)*(i+1)/n
        if along=='x': box(g,'Hill_Brushed_Silver',x0+(x1-x0)*a,y0,x0+(x1-x0)*b,y1,top-0.18,top)
        else: box(g,'Hill_Brushed_Silver',x0,y0+(y1-y0)*a,x1,y0+(y1-y0)*b,top-0.18,top)
# ---------------- wing A floors
FM=lambda p:(-1161.4+(p[0]-64)*0.09125,-19.6-(p[1]-7)*0.09085)
Z=[0.04,3.91,7.01,10.11,13.21,16.31,19.41,22.51]
HT=[3.7]+[2.88]*7
TREADS={'W':(68,459,99,487),'N':(424,8,452,43)}
def frame(main):
    # extent of the long wall lines: the sheets differ in offset and (by up to 2.5%) in plot scale
    L=[(a,b) for a,b in main if 15<math.dist(a,b)<200 and min(abs(a[0]-b[0]),abs(a[1]-b[1]))<.3]
    X=[a[0] for a,b in L if abs(a[0]-b[0])<.3];Y=[a[1] for a,b in L if abs(a[1]-b[1])<.3]
    return min(X),min(Y),max(X),max(Y)
def to3(main):
    global R3
    x0,y0,x1,y1=frame(main);X0,Y0,X1,Y1=R3
    sx=(X1-X0)/(x1-x0);sy=(Y1-Y0)/(y1-y0)
    return lambda p:(X0+(p[0]-x0)*sx,Y0+(p[1]-y0)*sy),sx,sy
R3=frame([(a,b) for w,a,b in load('3')[0] if w>=2.0])
for fl,(z,h) in enumerate(zip(Z,HT),1):
    n=str(max(fl,2))
    L,C=load(n)
    main=[(w,a,b) for w,a,b in L if w>=2.0]
    # sheet offset check against the stair bumps
    sh,sx,sy=to3([(a,b) for w,a,b in main])
    assert .97<sx<1.03 and .97<sy<1.03,(n,sx,sy)
    main=[(sh(a),sh(b)) for w,a,b in main]
    cur=[[sh(p) for p in c] for w,c in C]
    # fixtures: closed curve shapes (toilets, basins, tubs). Door swings are open arcs.
    fixtures=[];arcs=[]
    mixed=[('c',c) for c in cur]+[('l',[a,b]) for a,b in main if math.dist(a,b)<6 and not axis(a,b)]
    for comp in comps(mixed,lambda s:(s[1][0],s[1][-1]),0.7):
        if not any(k=='c' for k,_ in comp): continue
        P=[p for _,c in comp for p in c];b=bbox(P);W,H=b[2]-b[0],b[3]-b[1]
        ends=[p for _,c in comp for p in (c[0],c[-1])]
        open_=sum(1 for p in ends if sum(math.dist(p,q)<0.7 for q in ends)<2)
        if open_<=2 and 2.5<min(W,H) and max(W,H)<25 and (len(comp)>=4): fixtures.append(b)
        else: arcs+= [p for _,c in comp for p in (c[0],c[-1])]
    merged=[]
    for b in sorted(fixtures,key=lambda b:-(b[2]-b[0])*(b[3]-b[1])):
        if not any(inside(((b[0]+b[2])/2,(b[1]+b[3])/2),m,1) for m in merged): merged.append(b)
    fx=0
    for b in merged:
        if not (inside(FM((b[0],b[1])),(-1162,-66,-1115,-19))): continue
        a,c=FM((b[0],b[1])),FM((b[2],b[3]))
        tub=max(b[2]-b[0],b[3]-b[1])>13
        box(f'A_Bath_Porcelain','Hill_Porcelain',a[0],a[1],c[0],c[1],z,z+(0.5 if tub else 0.42));fx+=1
        if tub: box('A_Bath_Floor','Hill_Bath_Tile',a[0]-.1,a[1]-.1,c[0]+.1,c[1]+.1,z,z+0.012)
    walls=0
    for a,b in main:
        ln=math.dist(a,b)
        if ln<0.8 or (not axis(a,b) and ln<12): continue
        if min(a[1],b[1])>555:  # clip the match line, which runs on from the elevator block's south wall
            if max(a[0],b[0])<497: continue
            a=(max(a[0],497),a[1]);b=(max(b[0],497),b[1]);ln=math.dist(a,b)
        mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
        if not (95<=mid[0]<=572 and 40<=mid[1]<=578 or inside(mid,(60,340,102,510)) or inside(mid,(400,5,525,45))): continue
        if not (mid[0]>395 or mid[1]>320): continue
        if mid[1]>573 or (mid[1]>520 and mid[0]<420) or (mid[1]>555 and mid[0]<495): continue  # sheet title, north arrow, match line
        if any(inside(a,t) and inside(b,t) for t in TREADS.values()): continue
        if any(inside(a,m,1.5) and inside(b,m,1.5) for m in merged): continue
        if ln<11 and any(math.dist(a,p)<0.6 or math.dist(b,p)<0.6 for p in arcs): continue  # door leaves
        A,B=FM(a),FM(b);wall(f'A_Walls_F{fl}','Hill_Int_Wall',A,B,z,z+h);walls+=1
        wallrects.append((*bbox([A,B]),fl))
    print('floor',fl,'sheet',n,'scale',round(sx,4),round(sy,4),'walls',walls,'fixtures',fx)
# the sheets show an elevator block (E01-03 lobby) projecting south of wing A on every floor and the roof;
# the shell lacked it, so enclose it in plain brick (openings are not on the plans)
for x0,y0,x1,y1 in ((-1122.2,-71.1,-1121.95,-65.3),(-1122.2,-71.1,-1115.2,-70.86),(-1115.45,-71.1,-1115.2,-65.3)):
    box('A_ElevatorBlock_Shell','Hill_Brick_Main',x0,y0,x1,y1,0.0,25.4)
box('A_ElevatorBlock_Roof','Hill_EPDM_Roof',-1122.2,-71.1,-1115.2,-65.3,25.3,25.55)
# end stairs, basement to floor 8 (two flights and a half landing each)
levels=[-3.2]+Z
for lo,hi in zip(levels,levels[1:]):
    m=(lo+hi)/2
    # 3S01, west end: flights run north-south
    x0,y0=FM((69,461));xm,y1=FM((84,485));x1,_=FM((98.5,485));_,ys=FM((84,505))
    flight('A_Stair_West',x0,y0,xm-.04,y1,'y',lo,m);box('A_Stair_West','Hill_Brushed_Silver',x0,y1,x1,ys,m-.15,m)
    flight('A_Stair_West',xm+.04,y0,x1,y1,'y',m,hi,rev=True)
    _,yn=FM((84,440));box('A_Stair_West','Hill_Brushed_Silver',x0,y0,x1,yn,hi-.15,hi)
    # 3S02, north end: flights run east-west
    xa,ya=FM((450.5,41));xb,ym=FM((425.5,27));_,yt=FM((425.5,12.5));xw,_=FM((409,27));xe,_=FM((466,27))
    flight('A_Stair_North',xb,ya,xa,ym-.04,'x',lo,m,rev=True);box('A_Stair_North','Hill_Brushed_Silver',xw,ya,xb,yt,m-.15,m)
    flight('A_Stair_North',xb,ym+.04,xa,yt,'x',m,hi)
    box('A_Stair_North','Hill_Brushed_Silver',xa,ya,xe,yt,hi-.15,hi)
# ---------------- basement, whole complex
BM=lambda p:(-1161.4+(p[0]-135.3)*0.22678,-19.6-(p[1]-43)*0.22568)
BZ=-3.2
L,C=load('b')
S=[(a,b) for w,a,b in L if w in (0.06,0.12)]
S=[(a,b) for a,b in S if not (a[0]>300 and a[1]>540 and a[0]<450 and a[1]>540 and a[1]<580)]  # title block
cols=[];keep=[]
for comp in comps(S,lambda s:s,0.35):
    P=[p for s in comp for p in s];b=bbox(P);W,H=b[2]-b[0],b[3]-b[1]
    if max(W,H)>6: keep+=comp
    elif len(comp)==4 and 1.5<min(W,H) and abs(W-H)<0.6 and all(axis(*s) for s in comp): cols.append(b)
# stair treads: runs of equal parallel short lines at tread spacing
tr=[]
for o in (0,1):
    cand=[s for s in S if axis(*s) and abs(s[0][o]-s[1][o])<0.2 and 3<math.dist(*s)<12]
    par={}
    for s in cand: par.setdefault((o,round(min(s[0][1-o],s[1][1-o])),round(max(s[0][1-o],s[1][1-o]))),[]).append(s)
    for v in par.values():
        v.sort(key=lambda s:s[0][o]);run=[v[0]]
        for s in v[1:]+[None]:
            if s is not None and s[0][o]-run[-1][0][o]<2.2: run.append(s);continue
            if len(run)>=6: tr.append((o,run))
            run=[s]
stairs=[]
for o,run in tr:
    b=bbox([p for s in run for p in s]);stairs.append((o,b))
    if b[1]<300: continue  # wing A end stairs are already built above
    flight('Basement_Stairs',*BM((b[0],b[3])),*BM((b[2],b[1])),'x' if o==0 else 'y',BZ,0.0,n=min(len(run),18))
trset={id(s) for _,run in tr for s in run}
n=0
for s in keep:
    a,b=s
    if id(s) in trset or (not axis(a,b) and math.dist(a,b)<5): continue
    if any(inside(a,r,.5) and inside(b,r,.5) for _,r in stairs): continue
    wall('Basement_Walls','Hill_Int_Wall',BM(a),BM(b),BZ,-0.06,0.12);n+=1
for c in cols: box('Basement_Columns','Hill_Limestone',*BM((c[0],c[3])),*BM((c[2],c[1])),BZ,-0.06)
# basement slab: everything the linework encloses
k=2
img=Image.new('L',(792*k,612*k),0);d=ImageDraw.Draw(img)
for a,b in keep: d.line([(a[0]*k,a[1]*k),(b[0]*k,b[1]*k)],fill=128,width=5)
for w,c in C:
    d.line([(c[0][0]*k,c[0][1]*k),(c[-1][0]*k,c[-1][1]*k)],fill=128,width=5)
ImageDraw.floodfill(img,(0,0),255)
px=img.load();STEP=4
for j in range(0,612*k,STEP):
    i=0
    while i<792*k:
        if px[i,j]!=255:
            s=i
            while i<792*k and px[i,j]!=255: i+=STEP
            if i-s>12: box('Basement_Floor','Hill_Paver_Plaza',*BM((s/k,(j+STEP)/k)),*BM((i/k,j/k)),BZ-.15,BZ)
        i+=STEP
print('basement walls',n,'columns',len(cols),'stair runs',len(tr),[tuple(round(v) for v in b) for _,b in stairs])
# ---------------- remove the generic wing A layout the sheets replace
def islands(bm):
    seen=set()
    for f in bm.faces:
        if f in seen: continue
        st=[f];seen.add(f);c=[]
        while st:
            g=st.pop();c.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen: seen.add(h);st.append(h)
        yield c
WA=(-1162,-66,-1115,-19)
for name in ('HILL_Interior_Towers','Photographic revision 185'):
    o=bpy.data.objects[name];mw=o.matrix_world;bm=bmesh.new();bm.from_mesh(o.data)
    dead=[];part=0;furn=[]
    for c in islands(bm):
        P=[mw@v.co for f in c for v in f.verts]
        lo=[min(p[i] for p in P) for i in range(3)];hi=[max(p[i] for p in P) for i in range(3)]
        cx,cy=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2
        if not inside((cx,cy),WA): continue
        mat=o.data.materials[c[0].material_index].name
        if name.startswith('Photo'):
            # the stair and full-height shaft walls mid-corridor at the elbow are on no sheet
            if inside((cx,cy),(-1126.5,-61,-1120,-55.5)): dead+=c
        elif mat=='Hill_Int_Wall': dead+=c;part+=1
        # generic elevator front mid-junction; the sheets put the elevators at the south-east corner
        elif inside((cx,cy),(-1126.5,-61,-1120,-55.5)) and hi[2]-lo[2]>.3 and not any(t in mat for t in ('Carpet','Ceiling','Floor')): dead+=c
        elif hi[2]-lo[2]<3 and not any(t in mat for t in ('Carpet','Ceiling','Floor','Tile','Light')):
            furn.append((lo,hi,c))
    # furniture clusters that a new wall would pass through
    def touch(a,b): return all(a[0][i]-.05<=b[1][i] and b[0][i]-.05<=a[1][i] for i in range(3))
    cl=[]
    for it in furn:
        hit=[k for k in cl if any(touch(it,j) for j in k)]
        new=[it]+[j for k in hit for j in k]
        cl=[k for k in cl if k not in hit]+[new]
    gone=0
    for k in cl:
        if any(w[0]-.02<hi[0] and lo[0]<w[2]+.02 and w[1]-.02<hi[1] and lo[1]<w[3]+.02 and Z[w[4]-1]-.1<lo[2]<Z[w[4]-1]+HT[w[4]-1]
               for lo,hi,_ in k for w in wallrects):
            gone+=1
            for _,_,c in k: dead+=c
    print(name,'partitions removed',part,'furniture groups removed',gone,'of',len(cl),'faces',len(dead))
    bmesh.ops.delete(bm,geom=dead,context='FACES');bm.to_mesh(o.data);bm.free()
for (g,m),(vs,fs) in groups.items():
    me=bpy.data.meshes.new(f'HILL_{g}');me.from_pydata(vs,[],fs);me.materials.append(bpy.data.materials[m])
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    coll.objects.link(bpy.data.objects.new(me.name,me))
print('objects',len(groups))
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2],compress=True,copy=True)
