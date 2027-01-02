import math, numpy as np
from scipy import ndimage
RES=0.15; HW=0.55
def raster(segs,poly,extra=(),excl=()):
    from PIL import Image, ImageDraw
    xs=[p[0] for p in poly]; ys=[p[1] for p in poly]; x0,y0=min(xs)-1,min(ys)-1
    W,H=int((max(xs)-x0+1)/RES)+1,int((max(ys)-y0+1)/RES)+1
    T=lambda p:((p[0]-x0)/RES,(p[1]-y0)/RES)
    ins=Image.new('L',(W,H),0); ImageDraw.Draw(ins).polygon([T(p) for p in poly],fill=1)
    wal=Image.new('L',(W,H),0); d=ImageDraw.Draw(wal)
    for a,b in segs: d.line([T(a),T(b)],fill=1,width=3)
    d.line([T(p) for p in poly+poly[:1]],fill=1,width=3)
    for a,b in extra: d.line([T(a),T(b)],fill=1,width=3)
    for e in excl: d.polygon([T(p) for p in e],fill=1)
    return np.array(ins,bool)&~np.array(wal,bool),T
def find(segs,poly,minarea=2.5,extra=(),excl=()):
    free,T=raster(segs,poly,extra,excl); lab,n=ndimage.label(free)
    size=ndimage.sum(np.ones_like(lab),lab,range(1,n+1))*RES*RES
    main=int(np.argmax(size))+1; rooms={i+1 for i in range(n) if size[i]>=minarea}
    conn={main}; doors=[]
    def at(p):
        x,y=T(p); x,y=int(x),int(y)
        return lab[y,x] if 0<=y<lab.shape[0] and 0<=x<lab.shape[1] else 0
    cand={}
    for a,b in segs:
        L=math.dist(a,b)
        if L<0.2: continue
        t=((b[0]-a[0])/L,(b[1]-a[1])/L); nv=(-t[1],t[0])
        for k in range(int(L/0.25)+1):
            p=(a[0]+t[0]*k*0.25,a[1]+t[1]*k*0.25); pairs=set()
            for s in (-HW,0,HW):
                q=(p[0]+t[0]*s,p[1]+t[1]*s)
                l=at((q[0]+nv[0]*0.45,q[1]+nv[1]*0.45)); r=at((q[0]-nv[0]*0.45,q[1]-nv[1]*0.45))
                pairs.add((min(l,r),max(l,r)))
            if len(pairs)==1:
                l,r=pairs.pop()
                if l and r and l!=r: cand.setdefault((l,r),[]).append((p,t))
    for corridor_only in (True,False):
        while True:
            new=[]
            for (l,r),c in cand.items():
                for a,b in ((l,r),(r,l)):
                    if a in conn and b not in conn and b in rooms and (a==main or not corridor_only):
                        new.append((b,len(c),c))
            if not new: break
            done=set()
            for b,_,c in sorted(new,key=lambda x:-x[1]):
                if b in done: continue
                done.add(b); conn.add(b); doors.append(c[len(c)//2])
            if corridor_only: break
    return doors,len(rooms),len(rooms&conn)
def clip(a,b,doors):
    """split segment a-b around door openings; returns (kept, removed) pieces"""
    L=math.dist(a,b)
    if L<1e-6: return [],[]
    t=((b[0]-a[0])/L,(b[1]-a[1])/L); cuts=[]
    for p,d in doors:
        if abs(t[0]*d[0]+t[1]*d[1])<0.9: continue
        dx,dy=p[0]-a[0],p[1]-a[1]; s=dx*t[0]+dy*t[1]; off=abs(-dx*t[1]+dy*t[0])
        if off<0.35 and s+HW>0 and s-HW<L: cuts.append((max(0,s-HW),min(L,s+HW)))
    P=lambda s:(a[0]+t[0]*s,a[1]+t[1]*s)
    kept=[];gone=[];cur=0
    for s0,s1 in sorted(cuts):
        if s0>cur: kept.append((P(cur),P(s0)))
        if s1>max(cur,s0): gone.append((P(max(cur,s0)),P(s1))); cur=s1
    if cur<L: kept.append((P(cur),P(L)))
    return kept,gone

def cut_walls(sc,regions):
    """cut standard openings into sc's full-height walls so every enclosed room is reachable.
    regions: list of (floor_z, outline polygon, excluded polygons). Openings are assumed, not surveyed."""
    from planlib import inpoly
    log=[]
    for z,poly,excl in regions:
        here=[x for x in sc.boxes if abs(x['z0']-z)<0.01 and inpoly(((x['a'][0]+x['b'][0])/2,(x['a'][1]+x['b'][1])/2),poly)]
        walls=[x for x in here if x['mat']=='wall']
        other=[(x['a'],x['b']) for x in here if x['mat'] in ('core','partition','column','glass','shelf')]
        drs,nr,nc=find([(x['a'],x['b']) for x in walls],poly,extra=other,excl=excl)
        log.append((z,len(drs),nr,nc))
        for x in walls:
            kept,gone=clip(x['a'],x['b'],drs)
            if not gone: continue
            sc.boxes.remove(x)
            for a,b in kept: sc.wall(a,b,x['z0'],x['z1'],'wall',x['t'],x['g'])
            for a,b in gone:
                if x['z1']>x['z0']+2.2: sc.wall(a,b,x['z0']+2.15,x['z1'],'wall',x['t'],x['g'])
    return log
