import math
from px import *
from planlib import Scene, inpoly, polydist, pieces
import doors as D
DOORLOG={}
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
    f=TF[i]; res,words=page(i); poly=OUT[lv]; z0,z1=FL[lv],TOP[lv]; seen=set(); W=[]; R=[]; g=f'PHYS_Int_{NAME[lv]}_Walls'
    for s,b,w in res['room']+res['line']:
        pts=[f(p) for p in s]
        for a,b_ in zip(pts,pts[1:]):
            if math.dist(a,b_)<0.25: continue
            for pa,pb in pieces(a,b_,0.5):
                mid=((pa[0]+pb[0])/2,(pa[1]+pb[1])/2)
                if not inpoly(mid,poly) and polydist(mid,poly)>0.5: continue
                if lv>=0 and polydist(mid,poly)<0.6:
                    R.append((pa,pb)); continue
                if any(lo<=lv<=hi and rin(mid,r,0.25) for r,lo,hi in list(STAIR.values())+list(LIFT.values())): continue
                d=abs(pb[0]-pa[0])>abs(pb[1]-pa[1]); key=(round(mid[0]/0.3),round(mid[1]/0.3),d)
                if key in seen: continue
                seen.add(key)
                W.append((pa,pb))
    J=[]
    for a,b_ in W:  # walls shared with the outline are handled by the raster outline
        J.append((a,b_))
    drs,nr,nc=D.find(J+R,poly)
    drs=[(p,t) for p,t in drs if lv<0 or polydist(p,poly)>0.8]
    DOORLOG[NAME[lv]]=(len(drs),nr,nc)
    for pa,pb in J:
        mid=((pa[0]+pb[0])/2,(pa[1]+pb[1])/2)
        tall=lv==1 and HALL[0]-.8<mid[0]<HALL[2]+.8 and HALL[1]-.8<mid[1]<HALL[3]+.8
        zt=10.9 if tall else z1
        kept,gone=D.clip(pa,pb,drs)
        for qa,qb in kept: sc.wall(m(qa),m(qb),z0,zt,'wall',0.14,g)
        for qa,qb in gone:
            sc.wall(m(qa),m(qb),z0+2.15,zt,'wall',0.14,g)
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

# ---- second fix pass: sheets the 2015 evacuation plans don't cover (1990s Maps & Records scans, hand-traced) ----
import json, os
ROOF=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'phys_roof.json')))
def poly_walls(pts,f,z0,z1,g,mat='wall',t=0.14):
    q=[f(p) for p in pts]
    for a,b_ in zip(q,q[1:]): sc.wall(m(a),m(b_),z0,z1,mat,t,g)
def flat(pts,f,z,g): sc.slab([m(f(p)) for p in pts],[],z-.22,z,'slab',g)
def stairs(r,f,z0,z1):
    a,b_=f((r[0],r[1])),f((r[2],r[3])); u0,u1=sorted((a[0],b_[0])); v0,v1=sorted((a[1],b_[1]))
    w=(u1-u0)/2-.05; ua,ub=u0+(u1-u0)*.25,u0+(u1-u0)*.75; zm=(z0+z1)/2; ld=min(1.2,(v1-v0)*.25); g='PHYS_Int_Stairs'
    sc.flight(m((ua,v0+.2)),m((ua,v1-ld)),w,z0,zm,g); sc.flight(m((ub,v1-ld)),m((ub,v0+.2)),w,zm,z1,g)
    sc.slab(uvrect((u0,v1-ld,u1,v1)),[],zm-.22,zm,'stair',g)

# attic (phys-4): 401-410, 450, 460, 490, air intake. Walls stop under the existing roof.
AT=lambda p:(-57.15+(180+p[0]/2-188)*.108, 25.2-(220+p[1]/2-236)*.108)
ATZ=14.72
def roofz(u,v):
    z=[ROOF.get(f'{i},{j}') for i in (math.floor(u-.5),math.floor(u+.5)) for j in (math.floor(v-.5),math.floor(v+.5))]
    return min([h for h in z if h is not None and h>ATZ] or [ATZ])
def attic(*pts,t=0.1):
    q=[AT(p) for p in pts]
    for a,b_ in zip(q,q[1:]):
        for pa,pb in pieces(a,b_,0.8):
            zt=min(16.9,roofz((pa[0]+pb[0])/2,(pa[1]+pb[1])/2)-0.15)
            if zt-ATZ>0.25: sc.wall(m(pa),m(pb),ATZ,zt,'wall',t,'PHYS_Int_Attic_Walls')
attic((30,150),(120,150))                     # 401-410 corridor faces
attic((120,150),(518,150),(518,158))
for x in (127,238,352,465,561): attic((x,45),(x,150))
attic((120,150),(120,300)); attic((120,300),(120,765))
for y in (430,542,655,765): attic((30,y),(120,y))
attic((455,45),(610,45)); attic((610,45),(610,185))
attic((297,207),(465,207),(465,300),(540,365),(540,415),(668,415),(668,710),(610,770),(300,770))  # 460 south
attic((297,207),(297,430),(183,430),(183,535),(164,535),(164,640),(180,654))                        # 460 north
attic((374,250),(418,250),(418,770),(374,770),(374,250)); attic((374,315),(418,315)); attic((374,422),(418,422))
attic((508,728),(560,728),(560,766),(508,766),(508,728))
attic((178,654),(297,654),(297,763),(178,763),(178,654))                                             # air intake
attic((1033,517),(715,517),(715,758),(676,758),(676,785),(718,785))                                  # 490
attic((431,890),(431,820),(585,820),(585,890)); attic((600,890),(600,818),(668,818),(668,890),t=0.15); attic((674,890),(674,815),(725,815),(725,890))
NWB=[(-57.15,25.1),(-26,25.1),(-26,17.5),(-15,17.5),(-15,8.3),(-1.9,8.3),(-1.9,-21.8),(-57.15,-21.8)]
sc.slab([m(p) for p in NWB],[uvrect((-33.0,17.0,-27.0,23.0)),uvrect((-34.0,-21.2,-28.4,-18.0)),uvrect((-21.7,-21.2,-19.2,-16.8))],ATZ-.2,ATZ,'slab','PHYS_Int_Attic_Slab')
for r in ((-33.0,17.0,-27.0,23.0),(-34.0,-21.2,-28.4,-18.0),(-21.7,-21.2,-19.2,-16.8)):
    stairs(r,lambda p:p,FL[3],ATZ)
for a,b_ in (((-25.2,-21.2),(-25.2,-17.8)),((-25.2,-17.8),(-22.4,-17.8)),((-22.4,-17.8),(-22.4,-21.2))): sc.wall(m(a),m(b_),TOP[3],min(16.9,roofz(*a)-.15),'core',.15,'PHYS_Int_Elevators')

# sub-basement (phys-ab) and PRIME basement wing B151-B184 (phys-b). Below grade, outside the footprint at the Mall end.
SZ,ST=-7.0,-3.75
SB=lambda p:(-57.15+(p[0]-84)*.1375, 25.2-(p[1]-115)*.1375)          # phys-ab sheet px
PS=lambda p:SB((920+p[0]/3, 160+p[1]/3))                             # PRIME part of phys-ab
PB=lambda p:PS((p[0], 95+(p[1]-40)*.914))                            # phys-b PRIME wing, registered on stairs and cyclotron vault
def sub(*pts,t=0.14): poly_walls(pts,PS,SZ,ST,'PHYS_Int_SB_Walls',t=t)
def bas(*pts,t=0.14): poly_walls(pts,PB,FL[-1],TOP[-1],'PHYS_Int_PRIME_Walls',t=t)
# S03x and S176
for pts in ([(487,296),(572,296),(572,478),(487,478),(487,296)],[(487,331),(535,331),(535,380)],[(535,298),(535,331)],
            [(535,386),(535,420),(520,420)],[(505,420),(487,420)],[(535,380),(548,380)],[(560,380),(572,380)],[(535,420),(535,425),(572,425)],[(487,425),(520,425)],[(535,435),(572,435)],[(573,413),(590,413),(590,480),(572,480)]):
    poly_walls(pts,SB,SZ,ST,'PHYS_Int_SB_Walls')
S176=[(182,267),(226,267),(226,398),(182,398),(182,336),(66,336),(66,316),(182,316),(182,267)]
poly_walls(S176,SB,SZ,ST,'PHYS_Int_SB_Walls'); flat(S176[:-1],SB,SZ,'PHYS_Int_SB_Slab')
flat([(487,296),(572,296),(572,478),(487,478)],SB,SZ,'PHYS_Int_SB_Slab')
# PRIME sub-basement
PSO=[(130,92),(185,92),(185,125),(390,125),(390,47),(740,47),(740,122),(795,122),(795,1108),(610,1108),(610,1025),(575,1025),(310,1280),(18,995),(68,945),(68,585),(128,585),(128,355),(62,355),(62,165),(128,165),(128,92)]
sub(*PSO,PSO[0],t=0.3); flat(PSO,PS,SZ,'PHYS_Int_SB_Slab')
sub((310,735),(600,1000),(575,1025),t=1.0); sub((310,735),(20,995),t=1.0)          # S171 vault walls
sub((668,130),(450,130),(450,245),t=1.1); sub((450,285),(450,350),(545,350),(605,415),(605,520),t=1.1); sub((598,535),(598,985),t=0.9)
for a in ([(62,222),(90,222)],[(108,222),(185,222),(185,125)],[(128,92),(128,222)],[(62,285),(85,285)],[(105,285),(128,285),(128,355)],
          [(182,405),(182,285),(285,285)],[(310,285),(420,285),(420,405),(310,405)],[(298,405),(182,405)],[(248,285),(248,405)],[(362,285),(362,405)],[(362,347),(420,347)],
          [(188,408),(188,445)],[(188,478),(188,535),(205,535)],[(225,535),(355,535)],[(375,535),(425,535)],[(445,535),(505,535)],[(525,535),(590,535)],[(188,408),(418,408),(418,495)],
          [(178,540),(178,660),(208,660)],[(228,660),(350,660)],[(372,660),(425,660)],[(445,660),(490,660)],[(515,660),(590,660)],[(290,540),(290,660)],[(390,540),(390,660)],[(488,540),(488,660)],
          [(470,845),(505,845)],[(535,845),(590,845)]): sub(*a)
stairs((130,95,185,222),PS,SZ,FL[-1]); stairs((72,592,128,718),PS,SZ,FL[-1])
# PRIME basement
PBO=[(55,30),(180,30),(180,70),(820,70),(820,1140),(630,1140),(630,1030),(330,1330),(30,1025),(65,985),(65,580),(125,580),(125,250),(55,250)]
bas(*PBO,PBO[0],t=0.3)
DIA=[(30,1025),(315,735),(625,1030),(330,1330)]
flat([(55,30),(180,30),(180,70),(820,70),(820,1140),(630,1140),(625,1030),(315,735),(30,1025),(65,985),(65,580),(125,580),(125,250),(55,250)],PB,FL[-1],'PHYS_Int_PRIME_Slab')   # open over the cyclotron vault
bas(*DIA,DIA[0],t=1.0); bas((472,72),(472,325),(605,325),t=0.8); bas((612,70),(612,1030),t=0.9)
for a in ([(180,72),(180,195)],[(180,232),(180,252),(330,252),(330,72)],[(330,252),(330,330)],[(462,72),(462,330)],[(415,235),(415,177),(462,177)],[(415,250),(462,250)],[(402,253),(462,253)],[(402,253),(402,330)],
          [(172,255),(172,330),(200,330)],[(222,255),(222,318)],[(222,330),(255,330)],[(275,255),(275,318)],[(275,330),(305,330)],[(327,255),(327,330),(348,330)],[(375,330),(440,330)],[(172,255),(327,255)],
          [(165,382),(340,382)],[(165,382),(165,560)],[(165,595),(165,615),(362,615),(362,382)],[(165,432),(265,432),(265,528),(165,528)],
          [(362,385),(385,382)],[(405,382),(415,382),(415,615),(390,615)],[(362,460),(415,460)],[(362,538),(415,538)],
          [(462,345),(608,345)],[(462,345),(462,390)],[(462,415),(462,447),(608,447)],[(465,450),(465,482)],[(465,508),(465,552),(608,552)],[(465,450),(608,450)],[(460,553),(460,655),(608,655)],[(460,553),(608,553)],
          [(168,658),(247,658),(247,793),(168,793),(168,765)],[(168,658),(168,740)],[(247,660),(255,660)],[(280,660),(340,660)],[(365,660),(495,660)],[(320,660),(320,730)],[(393,660),(393,748)],
          [(502,660),(502,735)],[(502,765),(502,870)],[(555,660),(555,740),(502,740)],[(557,740),(608,740)],
          [(72,755),(130,755),(130,800)],[(130,825),(130,840),(72,840)],[(72,900),(130,900),(130,860)],[(168,800),(200,800),(200,840),(168,840)],
          [(72,590),(125,590),(125,720),(72,720)],[(55,185),(110,185)],[(122,40),(122,180),(150,180)]): bas(*a)
stairs((125,40,180,180),PB,FL[-1],0.0); stairs((72,592,125,718),PB,FL[-1],0.0)

# room 086 / 086A (phys-gr), in the one-storey annex on the Mall side
GR=lambda p:(-57.15+(p[0]-57)*.0999, 25.2-(p[1]-160)*.0999)
for a in ([(437,645),(610,645),(610,698),(437,698),(437,668)],[(437,645),(437,650)],[(462,645),(462,670)],[(462,690),(462,698)]):
    poly_walls(a,GR,FL[0],TOP[0],'PHYS_Int_G_Walls')
flat([(437,645),(610,645),(610,698),(437,698)],GR,FL[0],'PHYS_Int_G_Slab')
sc.dump('phys.json',collection='Asset_physics_building',root='AssetRoot_physics_building',
        delete=['PHYS_Int','Photographic revision 31'],keep=['PHYS_Int_Skybridge','PHYS_Int_GrandLobby_stone'])
print(len(sc.boxes),'boxes'); print('doors,rooms,connected',DOORLOG)
