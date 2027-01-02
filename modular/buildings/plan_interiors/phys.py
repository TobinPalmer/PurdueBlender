import math
from px import *
from planlib import Scene, inpoly, polydist, pieces
A_=math.radians(-50.80); UX,UY=math.cos(A_),math.sin(A_); VX,VY=-UY,UX
def m(p): return (p[0]*UX+p[1]*VX, p[0]*UY+p[1]*VY)
def box(a,b,c,d): return [(a,b),(c,b),(c,d),(a,d)]
FL={-1:-3.5,0:0.0,1:2.65,2:6.75,3:11.15}; TOP={-1:-0.25,0:2.43,1:6.53,2:10.93,3:14.5}
PAGE={-1:2,0:3,1:4,2:5,3:6}; NAME={-1:'B',0:'G',1:'1F',2:'2F',3:'3F'}
LOW=[(-57.15,25.1),(-26,25.1),(-26,17.5),(-15,17.5),(-15,25.1),(53,25.1),(53,-29.8),(15.7,-29.8),(15.7,8.3),(-1.9,8.3),(-1.9,-21.8),(-57.15,-21.8)]
UP=[(-57.15,25.1),(-26,25.1),(-26,17.5),(-15,17.5),(-15,25.1),(53,25.1),(53,-29.8),(39.7,-29.8),(39.7,8.3),(-1.9,8.3),(-1.9,-21.8),(-57.15,-21.8)]
BAS=[TF[2](p) for p in [(54,82),(320,82),(320,153),(408,153),(408,82),(955,82),(955,279),(853,279),(853,221),(786,221),(786,396),(814,396),(814,531),(654,531),(654,221),(603,221),(603,494),(504,494),(504,514),(363,514),(363,465),(54,465)]]
OUT={-1:BAS,0:LOW,1:LOW,2:UP,3:UP}
# name: rect(u0,v0,u1,v1), lowest, highest level
STAIR={'A':((-27.5,16.5,-24.8,24.8),-1,3),'B':((17.5,16.5,21.2,24.8),-1,3),'C':((-5.0,4.0,-2.3,12.8),-1,3),'D':((-34.2,-21.5,-28.2,-17.8),-1,3),
 'E':((40.7,-29.4,43.7,-22.0),0,3),'F':((20.8,-29.4,24.0,-24.4),-1,1),'G':((26.5,-22.5,29.5,-16.5),-1,0),'H':((47.5,-5.0,50.8,0.0),0,1),
 'I':((-21.9,-21.4,-19.0,-16.5),0,1),'J':((-2.6,-20.0,0.0,-15.4),-1,0),'K':((-0.8,-12.0,1.9,-7.0),-1,0)}
LIFT={'E1':((-27.0,10.4,-24.6,13.0),-1,3),'F1':((-25.2,-21.2,-22.4,-17.8),-1,3),'F2':((18.1,8.5,20.7,11.3),-1,3)}
HALL=(21.4,-23.9,41.2,8.6)
def rin(p,r,s=0.0): return r[0]+s<p[0]<r[2]-s and r[1]+s<p[1]<r[3]-s
sc=Scene()
for lv,i in PAGE.items():
    f=TF[i]; res,words=page(i); poly=OUT[lv]; z0,z1=FL[lv],TOP[lv]; seen=set(); g=f'PHYS_Int_{NAME[lv]}_Walls'
    for s,b,w in res['room']+res['line']:
        pts=[f(p) for p in s]
        for a,b_ in zip(pts,pts[1:]):
            if math.dist(a,b_)<0.25: continue
            for pa,pb in pieces(a,b_,0.5):
                mid=((pa[0]+pb[0])/2,(pa[1]+pb[1])/2)
                if not inpoly(mid,poly) and polydist(mid,poly)>0.5: continue
                if lv>=0 and polydist(mid,poly)<0.6: continue
                if any(lo<=lv<=hi and rin(mid,r,0.25) for r,lo,hi in list(STAIR.values())+list(LIFT.values())): continue
                d=abs(pb[0]-pa[0])>abs(pb[1]-pa[1]); key=(round(mid[0]/0.3),round(mid[1]/0.3),d)
                if key in seen: continue
                seen.add(key)
                tall=lv==1 and HALL[0]-.8<mid[0]<HALL[2]+.8 and HALL[1]-.8<mid[1]<HALL[3]+.8
                sc.wall(m(pa),m(pb),z0,10.9 if tall else z1,'wall',0.14,g)
    for x0,y0,x1,y1,t,*_ in words:
        p=f(((x0+x1)/2,(y0+y1)/2))
        if inpoly(p,poly) and any(c.isdigit() for c in t):
            n=min(2.2,0.35*len(t)); sc.wall(m((p[0]-n/2,p[1])),m((p[0]+n/2,p[1])),z0,z0+0.015,'bench',0.35,f'PHYS_Int_{NAME[lv]}_RoomNumbers')
    for k,x,y in icons(i):
        p=f((x,y))
        if k in ('man','woman') and p[1]>-24:
            sc.wall(m((p[0]-.5,p[1])),m((p[0]+.5,p[1])),z0,z0+0.04,'fixture',1.0,f'PHYS_Int_{NAME[lv]}_RestroomMarkers')
def uvrect(r): return [m(p) for p in box(*r)]
for k,(r,lo,hi) in STAIR.items():
    u0,v0,u1,v1=r; along_v=(v1-v0)>(u1-u0)
    for l in range(lo,hi):
        z0,z1=FL[l],FL[l+1]; zm=(z0+z1)/2; g='PHYS_Int_Stairs'
        if along_v:
            w=(u1-u0)/2-.1; ua,ub=u0+(u1-u0)*.25,u0+(u1-u0)*.75; ld=min(1.4,(v1-v0)*.25)
            sc.flight(m((ua,v0+.6)),m((ua,v1-ld)),w,z0,zm,g); sc.flight(m((ub,v1-ld)),m((ub,v0+.6)),w,zm,z1,g)
            sc.slab(uvrect((u0,v1-ld,u1,v1)),[],zm-.22,zm,'stair',g)
        else:
            w=(v1-v0)/2-.1; va,vb=v0+(v1-v0)*.25,v0+(v1-v0)*.75; ld=min(1.4,(u1-u0)*.25)
            sc.flight(m((u0+.6,va)),m((u1-ld,va)),w,z0,zm,g); sc.flight(m((u1-ld,vb)),m((u0+.6,vb)),w,zm,z1,g)
            sc.slab(uvrect((u1-ld,v0,u1,v1)),[],zm-.22,zm,'stair',g)
for k,(r,lo,hi) in LIFT.items():
    u0,v0,u1,v1=r; g='PHYS_Int_Elevators'; zb,zt=FL[lo],TOP[hi]
    for a,b in (((u0,v0),(u1,v0)),((u0,v0),(u0,v1)),((u1,v0),(u1,v1))): sc.wall(m(a),m(b),zb,zt,'core',0.15,g)
    L=lambda t:m((u0+(u1-u0)*t,v1))
    sc.wall(L(0),L(.22),zb,zt,'core',.15,g); sc.wall(L(.78),L(1),zb,zt,'core',.15,g)
    for l in range(lo,hi+1):
        z=FL[l]; sc.wall(L(.22),L(.78),z+2.2,FL[l+1] if l<hi else zt,'core',.15,g)
        sc.wall(L(.23),L(.49),z,z+2.2,'metal',.06,g); sc.wall(L(.51),L(.77),z,z+2.2,'metal',.06,g)
    sc.slab(uvrect((u0+.1,v0+.1,u1-.1,v1-.1)),[],zb,zb+.05,'metal',g)
# floor slabs with openings
for lv,poly in OUT.items():
    holes=[uvrect((r[0]+.1,r[1]+.1,r[2]-.1,r[3]-.1)) for r,lo,hi in list(STAIR.values())+list(LIFT.values()) if lo<lv<=hi and inpoly(((r[0]+r[2])/2,(r[1]+r[3])/2),poly)]
    sc.slab([m(p) for p in poly],holes,FL[lv]-.22,FL[lv],'slab',f'PHYS_Int_{NAME[lv]}_Slab')
# PHYS 114 (Northwestern side) and 112 (Mall side): stages at the northwest, seats rising to the southeast
for va,vb in ((-6.5,6.8),(-22.3,-9.0)):
    for i in range(11):
        u=27.0+i*1.12; z=2.65+0.2*i
        sc.slab(uvrect((u,va,u+1.12,vb)),[],2.65,z+0.02,'slab','PHYS_Int_LecHalls_Tiers')
        sc.wall(m((u+.7,va+.7)),m((u+.7,vb-.7)),z,z+0.45,'chair',0.45,'PHYS_Int_LecHalls_Seats')
        sc.wall(m((u+.92,va+.7)),m((u+.92,vb-.7)),z+0.45,z+0.95,'chair',0.08,'PHYS_Int_LecHalls_Seats')
    sc.wall(m((24.0,(va+vb)/2-3)),m((24.0,(va+vb)/2+3)),2.65,3.6,'desk',0.7,'PHYS_Int_LecHalls_Bench')
sc.dump('phys.json',collection='Asset_physics_building',root='AssetRoot_physics_building',
        delete=['PHYS_Int','Photographic revision 31'],keep=['PHYS_Int_Skybridge','PHYS_Int_GrandLobby_stone'])
print(len(sc.boxes),'boxes')
