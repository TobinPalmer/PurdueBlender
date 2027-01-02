#!/usr/bin/env python3
"""Purdue Memorial Union basement, traced from references/drive_pmu-b.pdf (room numbers B1-B93, BH03/BH05, stairs BS01-BS13).

Appends to the saved modular library (exterior and upper floors untouched). Safe to re-run: it replaces its own objects.
Usage: blender -b modular/buildings/purdue_memorial_union.blend -P modular/buildings/build_purdue_memorial_union_basement.py

Registration (estimate): sheet rotated 90 deg clockwise and resampled to 2420x1870 px, 15.36 px/m, fitted to the
west and east walls of the existing shell and checked against stairs on the ground sheet. Depth (3.6 m clear) is assumed;
no section drawing was available. The 1987-style sheet may predate renovations.
"""
import bpy, math
from mathutils import Vector
def H(v,u0,u1): return (u0,v,u1,v)
def V(u,v0,v1): return (u,v0,u,v1)
def P(*pts): return [(*a,*b) for a,b in zip(pts,pts[1:])]
EXT=[  # perimeter and retaining walls
 *P((904,300),(978,300),(978,296),(1108,300),(1108,288),(1175,288),(1175,310),(1222,310),(1222,312),(1398,316),(1398,289),(1442,289),(1442,310),
    (1512,312),(1534,294),(1565,294),(1590,316),(1660,320),(1660,296),(1746,300),(1746,296),(1800,300),(1862,305),(2110,310),(2222,312),(2318,316),(2318,470),
    (2356,470),(2356,545),(2318,545),(2318,660),(2312,1106),(2032,1104),(2032,1160),(1705,1158),(1703,1100),(1660,1100),(1646,1100)),
 *P((904,300),(900,640),(915,640),(900,1000),(860,1000),(860,1085),(886,1090),(900,1110),(938,1116),(940,1180),(963,1200),(963,1385)),
 *P((963,1385),(785,1383),(785,1432),(397,1420),(376,1730),(608,1748),(608,1732),(955,1740),(955,1722),(952,1720),(1016,1730)),
 *P((1090,1385),(1010,1378),(975,1362),(955,1378),(893,1376),(893,1150),(893,1000),(860,985),(860,970),(893,965)),
 *P((1240,965),(1470,962),(1440,940),(1250,945),(1240,965)),
 *P((1240,965),(1240,1000),(1250,1030),(1240,1060),(1240,1150)),
 *P((1303,970),(1305,1166),(1500,1170),(1500,1000),(1498,965)),
 *P((1646,945),(1646,1100)),
]
EXT+=[*P((1235,1150),(1235,1380),(1300,1382),(1320,1362),(1355,1362),(1380,1382),(1430,1385),(1430,1525),(1360,1525),(1360,1660),(1290,1690),(1290,1735),(1016,1730))]
INT=[
 # south wing B50 group
 V(976,300,440),H(438,904,976),V(1105,300,470),H(520,904,970),V(968,500,640),H(543,970,1118),H(548,970,1125),H(590,976,1118),V(1033,543,590),V(1072,543,590),V(976,590,640),H(640,904,1120),
 V(1122,590,640),V(1105,543,590),
 # BS04 / B54 / tunnel to Stewart
 V(1134,300,452),V(1163,388,452),H(388,1108,1163),H(452,1108,1180),V(1175,225,452),V(1222,240,452),
 # corridor BH05 west wall rooms
 H(452,1222,1735),H(346,1222,1303),V(1303,316,346),V(1380,318,455),V(1445,316,455),V(1510,312,455),H(465,1735,1752),
 V(1714,305,465),V(1767,330,390),H(390,1742,1822),V(1822,300,465),V(1775,390,465),V(1856,305,465),V(1879,310,465),V(1910,310,465),
 H(462,1690,1735),V(1735,465,470),
 V(2112,310,462),V(2180,312,462),H(385,2180,2318),H(448,2180,2318),H(462,1862,2232),
 V(1990,370,462),H(370,1990,2038),V(2038,370,462),H(415,1945,2038),V(1945,415,462),
 H(470,2240,2356),V(2240,470,545),V(2290,470,545),H(545,2240,2356),
 # corridor BH05 east wall
 H(522,1118,1390),H(527,1390,1662),H(530,1662,2008),H(532,2045,2318),V(1188,522,650),V(1272,522,650),V(1392,523,655),V(1458,524,655),V(1515,525,655),
 V(1776,530,660),V(2008,530,670),V(2045,532,660),H(670,2008,2045),
 H(655,1188,1515),H(660,1515,2045),H(662,2045,2318),
 V(2045,660,945),H(745,2045,2318),
 # B91 / B93 / B89 suite
 V(1917,665,818),H(818,1917,2040),H(768,1967,2040),V(1967,768,818),V(1967,820,945),H(945,1967,2045),V(2110,745,945),H(808,2045,2110),H(950,2045,2110),
 H(880,1698,1845),V(1845,868,945),V(1698,880,945),H(943,1698,1845),
 H(950,1660,2045),H(1010,1760,2040),V(1762,945,1010),V(1700,955,1010),H(1012,1700,1762),H(1070,1703,1995),H(1105,1705,1995),V(1995,1070,1158),V(2032,1070,1104),
 # B45 group
 H(750,1765,1862),V(1765,750,808),V(1815,750,808),V(1862,750,808),H(808,1765,1862),
 V(1575,808,875),H(808,1575,1650),V(1650,808,875),H(875,1575,1650),
 V(1715,808,875),H(808,1715,1785),V(1785,808,875),H(875,1715,1785),
 V(1540,850,895),H(850,1540,1575),H(895,1540,1580),V(1540,895,945),
 H(985,1475,1500),H(995,1580,1628),V(1580,995,1040),V(1628,995,1040),H(1040,1528,1628),V(1528,975,1060),V(1580,975,1060),H(1060,1528,1580),
 V(1830,980,1040),H(1040,1770,1830),
 # B89C / BE07
 V(2185,1000,1100),V(2245,1000,1100),H(1068,2185,2245),V(2275,1030,1100),
 # BH03 rooms (B29-B42)
 H(690,977,1123),V(977,690,1085),V(1053,723,1105),V(1083,723,1105),V(1156,723,1140),H(722,1083,1156),
 H(723,977,1053),H(797,978,1053),H(797,1083,1156),H(868,977,1053),H(867,1083,1156),H(933,975,1053),H(935,1083,1156),
 H(996,975,1053),H(1000,1083,1156),H(1043,975,1053),H(1085,975,1053),H(1088,1083,1156),H(1140,1070,1156),
 V(1123,300+343,690),V(1155,530,690),H(1110,978,1010),
 # BH03 spine south
 V(995,1180,1465),V(1024,1180,1475),H(1465,963,1024),
 # south-east block
 V(890,1385,1430),H(1430,785,890),V(890,1398,1440),V(922,1398,1440),H(1440,890,922),V(963,1398,1465),V(955,1500,1520),H(1500,963,1090),
 V(940,1520,1570),V(893,1575,1635),H(1575,893,940),H(1635,893,955),V(955,1500,1640),V(925,1635,1680),H(1680,925,955),
 H(1502,1000,1418),V(1360,1502,1660),H(1660,1070,1360),
 V(1090,1660,1735),V(1145,1660,1735),V(1190,1680,1735),H(1685,1190,1290),V(1290,1685,1735),H(1685,1090,1145),
]
DOORS=[(1250,452),(1352,452),(1410,452),(1560,452),(1740,462),(1795,465),(1862,462),(1940,462),(2075,462),(2140,462),(2240,495),(2240,530),(1115,300+185),(1100,470),(960,470),(975,395),(960,520),(1000,565),(1050,544),(1085,544),(1122,575),
 (1150,452),(1148,522),(1230,522),(1290,522),(1415,526),(1490,526),(1640,528),(1840,530),(2035,532),(2160,532),(1303,330),(1180,345),
 (1040,722),(1055,757),(1055,830),(1055,900),(1055,965),(1055,1030),(1055,1065),(1083,757),(1083,830),(1083,900),(1083,965),(1083,1030),(1083,1118),(1010,1110),(1120,690),
 (1000,1465),(915,1440),(940,1398),(1015,1502),(955,1575),(940,1635),(1110,1660),(1180,1660),(1215,1685),(1270,1685),(1340,1660),(830,1425),
 (1790,750),(1835,750),(1600,875),(1690,668),(2060,745),(2060,808),(2120,745),(1775,1012),(1730,955),(1900,1070),(1995,1035),(2270,1068),(1850,668),(1470,662),(1420,662),
 (1655,1010),(2005,750),(1925,662)]
COLS=[(917, 475), (1660, 493), (1072, 519), (1498, 525), (1008, 534), (1007, 547), (2102, 565), (977, 582), (1183, 587), (1711, 594), (1842, 597), (1914, 598), (1978, 600), (1017, 602), (2109, 604), (1117, 604), (2177, 605), (2243, 607), (1667, 608), (1115, 611), (975, 622), (1109, 625), (1180, 643), (1309, 646), (1434, 648), (1580, 651), (1645, 653), (1710, 654), (1912, 659), (1976, 660), (2108, 668), (2178, 669), (2244, 672), (1174, 730), (979, 733), (1244, 733), (1312, 733), (1375, 734), (1443, 736), (1512, 736), (1579, 738), (1646, 739), (1711, 741), (979, 741), (1427, 740), (1269, 751), (1636, 777), (1626, 779), (1172, 800), (1242, 802), (1309, 803), (1376, 804), (1444, 805), (1513, 807), (1710, 810), (2108, 817), (2175, 819), (2240, 821), (2306, 823), (1083, 868), (1172, 869), (1238, 870), (1307, 872), (1374, 874), (1443, 875), (1509, 875), (2107, 887), (2173, 889), (2239, 891), (1168, 940), (1507, 945), (1574, 947), (2105, 956), (2171, 959), (2237, 960), (1167, 978), (1732, 989), (1450, 997), (1461, 996), (1910, 998), (1576, 1016), (2105, 1027), (2171, 1028), (2239, 1029), (1411, 1030), (1400, 1032), (1165, 1047), (2266, 1054), (1692, 1070), (1164, 1111), (2021, 1115), (988, 1117), (1880, 1126), (1893, 1128), (994, 1142), (1162, 1149), (2014, 1150), (994, 1152), (1671, 1166), (1682, 1166), (1670, 1183), (1637, 1184), (1639, 1193)]
# excavated floor areas (u,v polygons). B27A is annotated "unexcavated" and gets no floor.
FLOOR=[
 [(904,300),(1108,292),(1175,292),(1175,225),(1222,240),(1222,312),(1660,316),(1746,298),(2318,316),(2318,470),(2356,470),(2356,545),(2318,545),(2312,1106),(2032,1104),(2032,1160),(1705,1158),(1703,1100),(1646,1100),(1646,945),(1500,945),(1500,970),(1240,965),(1240,1150),(963,1150),(963,640),(904,640)],
 [(900,640),(963,640),(963,1150),(1240,1150),(1240,965),(1303,970),(1305,1166),(1500,1170),(1500,965),(1646,945),(1240,965)],
 [(900,640),(963,640),(963,1180),(940,1180),(938,1116),(900,1110),(886,1090),(860,1085),(860,1000),(900,1000)],
 [(963,1180),(1030,1180),(1030,1465),(963,1465)],
 [(893,1376),(955,1378),(975,1362),(1010,1378),(1090,1385),(1088,1500),(963,1500),(963,1385),(893,1385)],
 [(376,1730),(397,1420),(785,1432),(785,1383),(963,1385),(963,1500),(1018,1500),(1018,1718),(955,1720),(955,1740),(608,1732),(608,1748)],
 [(963,1500),(1088,1500),(1088,1535),(1018,1535),(1018,1660),(963,1660)],
]
FLOOR+=[[(1500,945),(1646,945),(1646,1100),(1500,1100)]]
FLOOR+=[[(963,1385),(1235,1383),(1300,1382),(1320,1362),(1355,1362),(1380,1382),(1430,1385),(1430,1500),(963,1500)],
 [(963,1500),(1360,1500),(1360,1690),(1290,1690),(1290,1735),(963,1735)]]
STAIRS=[ # name, u0,u1,v0,v1, axis the flight climbs along
 ('BS04',1110,1162,312,386,'v'),('BS05',1826,1854,318,395,'v'),('BS07',2270,2320,478,540,'u'),('BS10',1662,1696,1000,1056,'v'),
 ('BS12',1999,2028,1075,1150,'v'),('BS13',902,924,1445,1495,'v'),('BS01',1115,1140,1670,1730,'v'),('UP',1212,1258,736,760,'u')]
LABELS={'B50C':(940,370),'B50D':(940,480),'B50':(1042,400),'B54':(1150,420),'B58':(1300,425),'B62':(1412,385),'B64':(1478,385),'B68':(1600,390),'B70':(1737,358),'B74A':(1798,370),'B78':(1895,358),
 'B80':(1940,400),'B86':(2145,402),'B88':(2250,380),'B90':(2220,425),'BH05':(1600,492),'B55':(1230,600),'B57':(1330,610),'B61':(1425,600),'B63':(1485,600),'B69':(1620,600),'B71':(1870,605),'B87':(2190,645),
 'B91':(1975,715),'B93':(2005,882),'B89A':(2075,770),'B89B':(2075,855),'B89':(2205,860),'BE07':(2215,1055),'B45':(1690,775),'B45A':(1790,780),'B45B':(1838,780),'B45D':(1750,840),'B45E':(1612,840),'B45F':(1600,1015),'B45G':(1554,1030),'B45H':(1585,1070),
 'B49B':(1900,980),'B49':(1880,1040),'B49A':(1850,1135),'B43':(1045,615),'B43A':(1200,700),'B43B':(1195,1000),'B44':(1040,668),'B42':(1015,706),'B40':(1015,760),'B38':(1015,832),'B36':(1015,900),'B34':(1015,965),'B32':(1015,1020),'B30':(1015,1064),
 'B39':(1120,760),'B37':(1120,832),'B35':(1120,900),'B33':(1120,965),'B31':(1120,1042),'B29':(1118,1115),'B28':(915,1040),'BH03':(1068,900),'B27B':(1350,1456),
 'B14':(830,1406),'B13':(945,1412),'B16':(906,1415),'B12':(640,1580),'B4':(925,1602),'B4A':(940,1545),'B1':(1190,1580),'B10':(1030,1715),'B8':(1165,1712),'B6':(1240,1712)}

PPM=15.36
def XY(u,v): return (-35.0+(v-313.7)/PPM, 57.5-(2322-u)/PPM)
FL, CEIL, TOP = -3.8, -0.35, -0.2
PREFIX='PMU2_Int_Basement'
for o in [o for o in bpy.data.objects if o.name.startswith(PREFIX)]: bpy.data.objects.remove(o, do_unlink=True)
col=bpy.data.collections['Asset_purdue_memorial_union']
root=next(o for o in col.objects if o.type=='EMPTY' and o.parent is None)
geo={}
def mat_for(key):
    m=bpy.data.materials.get(key)
    if m: return m
    for cand in bpy.data.materials:
        if cand.name.lower().endswith(key.lower()): return cand
    m=bpy.data.materials.new(key); return m
def solid(group, pts, z0, z1):
    """extruded CCW polygon in model metres"""
    if sum((pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1]) for i in range(len(pts)))<0: pts=pts[::-1]
    V,F=geo.setdefault(group,([],[])); n=len(pts); b=len(V)
    V.extend((x,y,z0) for x,y in pts); V.extend((x,y,z1) for x,y in pts)
    F.append(tuple(b+i for i in reversed(range(n)))); F.append(tuple(b+n+i for i in range(n)))
    for i in range(n): F.append((b+i,b+(i+1)%n,b+n+(i+1)%n,b+n+i))
def box(group,x0,x1,y0,y1,z0,z1): solid(group,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1)
def obox(group,cx,cy,lx,ly,z0,z1,ang=0.0):
    c,s=math.cos(ang),math.sin(ang)
    solid(group,[(cx+c*a-s*b,cy+s*a+c*b) for a,b in((-lx/2,-ly/2),(lx/2,-ly/2),(lx/2,ly/2),(-lx/2,ly/2))],z0,z1)
def inpoly(p,poly):
    x,y=p; r=False
    for i in range(len(poly)):
        x1,y1=poly[i]; x2,y2=poly[(i+1)%len(poly)]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: r=not r
    return r
# ---- floor and ceiling: union of excavated polygons as non-overlapping strips
STEP=3
cells={}
for j in range(220//STEP,1760//STEP):
    v=j*STEP+STEP/2
    runs=[]; start=None
    for i in range(370//STEP,2362//STEP+1):
        inside=any(inpoly((i*STEP+STEP/2,v),p) for p in FLOOR)
        if inside and start is None: start=i
        if not inside and start is not None: runs.append((start,i)); start=None
    cells[j]=runs
done=set()
for j in sorted(cells):
    for r in cells[j]:
        if (j,r) in done: continue
        k=j
        while r in cells.get(k+1,[]) and (k+1,r) not in done: k+=1
        for q in range(j,k+1): done.add((q,r))
        a=XY(r[0]*STEP,j*STEP); b=XY(r[1]*STEP,(k+1)*STEP)
        box('terrazzo',a[0],b[0],a[1],b[1],FL-0.25,FL)
        box('plaster_ceil',a[0],b[0],a[1],b[1],CEIL,TOP)
# ---- walls with door gaps
DW, DH = 1.1, 2.2
def snap(d):
    # move each traced door onto its nearest wall, clear of the wall ends
    p=Vector(XY(*d)); best=None
    for sg in EXT+INT:
        a=Vector(XY(sg[0],sg[1])); b=Vector(XY(sg[2],sg[3])); L=(b-a).length
        if L<DW+0.1: continue
        t=(b-a)/L; s_=max(DW/2+0.05,min(L-DW/2-0.05,(p-a).dot(t))); q=a+t*s_
        if best is None or (q-p).length<best[0]: best=((q-p).length,q)
    return best[1] if best and best[0]<2.0 else p
doors=[snap(d) for d in DOORS]
seen=set(); used=[False]*len(doors)
def wall(seg,thick,group):
    a=Vector(XY(seg[0],seg[1])); b=Vector(XY(seg[2],seg[3])); L=(b-a).length
    if L<0.05: return
    key=tuple(sorted([tuple(round(c,1) for c in a),tuple(round(c,1) for c in b)]))
    if key in seen: return
    seen.add(key)
    t=(b-a)/L; ang=math.atan2(t.y,t.x)
    gaps=[]
    for i,d in enumerate(doors):
        s=(d-a).dot(t); off=abs((d-a).cross(t))
        if off<0.45 and 0.2<s<L-0.2: gaps.append((max(0,s-DW/2),min(L,s+DW/2))); used[i]=True
    gaps.sort(); cur=0.0
    def piece(s0,s1,z0,z1,g=group,th=thick):
        if s1-s0<0.02: return
        c=a+t*((s0+s1)/2); obox(g,c.x,c.y,s1-s0,th,z0,z1,ang)
    for g0,g1 in gaps:
        piece(cur,g0,FL,CEIL)
        piece(max(cur,g0),g1,FL+DH,CEIL)
        for s in(g0,g1): piece(s-0.05,s+0.05,FL,FL+DH,'walnut',thick+0.06)
        piece(g0,g1,FL+DH-0.08,FL+DH,'walnut',thick+0.06)
        cur=max(cur,g1)
    piece(cur,L+thick/2,FL,CEIL)
for s in EXT: wall(s,0.36,'stone_int')
for s in INT: wall(s,0.16,'plaster')
for u,v in COLS:
    if not any(inpoly((u,v),p) for p in FLOOR) or (1420<u<1700 and v>1100): continue
    x,y=XY(u,v); box('stone_int',x-0.22,x+0.22,y-0.22,y+0.22,FL,CEIL)
# ---- stairs: flights rising to the ground slab underside (ground-slab openings not cut)
for name,u0,u1,v0,v1,axis in STAIRS:
    (x0,y0),(x1,y1)=XY(u0,v0),XY(u1,v1); n=19; rise=(TOP-FL)/n
    for i in range(n):
        if axis=='v':  # plan 'v' runs west-east = model x
            a=x0+(x1-x0)*i/n; b=x0+(x1-x0)*(i+1)/n; box('terrazzo_stair',a,b,y0+0.1,y1-0.1,FL,FL+rise*(i+1))
        else:
            a=y0+(y1-y0)*i/n; b=y0+(y1-y0)*(i+1)/n; box('terrazzo_stair',x0+0.1,x1-0.1,a,b,FL,FL+rise*(i+1))
    e=bpy.data.objects.new(f'{PREFIX}_Stair_{name}',None); e.location=((x0+x1)/2,(y0+y1)/2,FL); col.objects.link(e); e.parent=root
# ---- Union Rack & Roll (B12): lanes run toward the far (south) wall, billiards by the entrance
NL=8; pitch=1.78
(xa,_),(xb,_)=XY(0,1430),XY(0,1725); xs=(xa+xb)/2-NL*pitch/2
ys=XY(430,0)[1]; foul=ys+19.4
for i in range(NL):
    x=xs+i*pitch; cx=x+pitch/2
    box('wood_floor',cx-0.53,cx+0.53,ys+1.1,foul,FL,FL+0.06)
    for s in(-1,1): box('dark',cx+s*0.65-0.11,cx+s*0.65+0.11,ys+1.1,foul,FL,FL+0.03)
    box('wood_floor',cx-pitch/2+0.02,cx+pitch/2-0.02,foul+0.08,foul+4.6,FL,FL+0.05)
    box('dark',cx-0.53,cx+0.53,foul,foul+0.08,FL,FL+0.065)
    for row in range(4):
        for k in range(row+1):
            px=cx+(k-row/2)*0.305; py=ys+2.05-row*0.264
            obox('plaster',px,py,0.09,0.09,FL+0.06,FL+0.44,math.pi/4)
    box('iron',cx-0.75,cx+0.75,ys+0.3,ys+1.1,FL+0.9,FL+1.7)  # pinsetter hood
    if i%2==0:
        bx=x+pitch
        box('walnut',bx-0.25,bx+0.25,foul+4.0,foul+4.9,FL,FL+0.7)   # ball return
        box('leather',bx-1.2,bx+1.2,foul+5.6,foul+6.1,FL,FL+0.45)   # team bench
for x in(xs-0.1,xs+NL*pitch+0.1): box('iron',x-0.08,x+0.08,ys+0.3,foul,FL,FL+0.25)
def billiard(cx,cy):
    obox('walnut',cx,cy,1.4,2.65,FL+0.6,FL+0.84); obox('felt',cx,cy,1.2,2.45,FL+0.84,FL+0.86)
    for dx in(-0.55,0.55):
        for dy in(-1.15,1.15): box('walnut',cx+dx-0.08,cx+dx+0.08,cy+dy-0.08,cy+dy+0.08,FL,FL+0.6)
bx0=XY(860,0)[1]
for x in(xs+1.5,xs+5.5,xs+9.5,xs+13.0): billiard(x,bx0)
# ---- Boiler Game Mine (B1): cabinets along the walls, play tables in the middle
(ax,ay),(bx,by)=XY(1090,1525),XY(1335,1645)
for k in range(14):
    y=ay+1.0+k*(by-ay-2.0)/13
    for x in(ax+0.5,bx-0.5):
        box('dark',x-0.38,x+0.38,y-0.33,y+0.33,FL,FL+1.75); box('glass_screen',x-0.39 if x>ax+1 else x+0.37,x-0.37 if x>ax+1 else x+0.39,y-0.26,y+0.26,FL+1.05,FL+1.5)
for k in range(4):
    for m in(0.35,0.65):
        x=ax+(bx-ax)*m; y=ay+2.2+k*(by-ay-4.4)/3
        box('oak',x-0.6,x+0.6,y-0.45,y+0.45,FL+0.72,FL+0.78); box('iron',x-0.06,x+0.06,y-0.06,y+0.06,FL,FL+0.72)
# ---- student organisation offices (B50 group) and small offices B29-B42
def desk(x,y):
    box('oak',x-0.75,x+0.75,y-0.38,y+0.38,FL+0.72,FL+0.76)
    for dx in(-0.68,0.68): box('iron',x+dx-0.03,x+dx+0.03,y-0.34,y+0.34,FL,FL+0.72)
    box('leather',x-0.25,x+0.25,y+0.55,y+1.05,FL+0.42,FL+0.5); box('leather',x-0.25,x+0.25,y+1.0,y+1.08,FL+0.5,FL+1.0); box('iron',x-0.04,x+0.04,y+0.76,y+0.84,FL,FL+0.42)
for name in('B40','B38','B36','B34','B32','B30','B39','B37','B35','B33','B31','B29'):
    x,y=XY(*LABELS[name]); desk(x,y-0.5)
for u,v in((940,350),(1020,340),(1060,380),(940,470),(1000,615),(1075,615)):
    x,y=XY(u,v); desk(x,y)
for name,(u,v) in LABELS.items():
    x,y=XY(u,v); e=bpy.data.objects.new(f'{PREFIX}_Room_{name}',None); e.location=(x,y,FL+1.5); e.empty_display_size=0.4; col.objects.link(e); e.parent=root
for name,(u,v) in LABELS.items():
    x,y=XY(u,v); cu=bpy.data.curves.new(PREFIX+'_txt','FONT'); cu.body=name; cu.size=0.6; cu.align_x=cu.align_y='CENTER'
    t=bpy.data.objects.new(f'{PREFIX}_Number_{name}',cu); t.location=(x,y,FL+0.015); t.rotation_euler=(0,0,math.pi/2); col.objects.link(t); t.parent=root
    cu.materials.append(mat_for('PMU2_Wrought_Iron'))
MATS={'terrazzo':'terrazzo','terrazzo_stair':'terrazzo','plaster':'plaster','plaster_ceil':'plaster','stone_int':'stone_int','walnut':'walnut','wood_floor':'wood_floor','oak':'oak','iron':'iron','dark':'dark','leather':'leather','felt':'carpet_lounge','glass_screen':'glass'}
FALLBACK={'terrazzo':'PMU2_Terrazzo_Floor'}
for g,(V,F) in geo.items():
    me=bpy.data.meshes.new(f'{PREFIX}_{g}'); me.from_pydata(V,[],F); me.update()
    ref=bpy.data.objects.get(f"PMU2_Int_Ground_{MATS[g]}") or bpy.data.objects.get(f"PMU2_Int_Slabs_{MATS[g]}") or bpy.data.objects.get(f"PMU2_Int_FirstFloor_{MATS[g]}")
    m=ref.data.materials[0] if ref and ref.data.materials else mat_for(MATS[g]); me.materials.append(m)
    o=bpy.data.objects.new(f'{PREFIX}_{g}',me); col.objects.link(o); o.parent=root
    print('obj',o.name,m.name,len(V))
# ---- lights
def lamp(u,v,e):
    x,y=XY(u,v); d=bpy.data.lights.new(PREFIX+'_lamp','POINT'); d.energy=e; d.color=(1.0,0.92,0.8); d.shadow_soft_size=0.5
    o=bpy.data.objects.new(PREFIX+'_Light',d); o.location=(x,y,CEIL-0.3); col.objects.link(o); o.parent=root
for u in range(1150,2300,190): lamp(u,495,90)
for u,v in((1040,400),(1068,800),(1068,1060),(1680,800),(1870,600),(2190,640),(2190,900),(1900,1040),(1300,600),(1190,860),(1600,600),(1940,400),(1200,1580),(1300,1440),(650,1500),(650,1660),(860,1580),(450,1580),(1000,1300),(1600,400)):
    lamp(u,v,130)
print('doors unmatched',[DOORS[i] for i,x in enumerate(used) if not x])
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('saved',bpy.data.filepath)
