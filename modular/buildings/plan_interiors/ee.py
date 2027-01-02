import os, math
from planlib import *
R = os.environ.get('REFS', '/tmp/repo/research/second_pass/buildings/electrical_engineering/references/')
S = 0.095; C = (-0.8, 12.35); A = (-0.628, 0.778); Bv = (0.774, 0.634)   # sheet +x / +y(down) in model space
FFL = {-1: -3.5, 0: 0.0, 1: 3.5, 2: 7.75, 3: 11.6}; TOP = {-1: -0.25, 0: 3.25, 1: 7.45, 2: 11.3, 3: 15.0}
def m(p):
    px, py = p
    if 248 < px < 380 and py > 196:  # connector: existing shell is ~13.5 m deep, sheets draw ~22 m
        w = min(1, (px - 248) / 8, (380 - px) / 8); py = py + w * (196 + (py - 196) * 0.62 - py)
    u, v = (px - 738) * S, (py - 429.5) * S
    return (C[0] + u * A[0] + v * Bv[0], C[1] + u * A[1] + v * Bv[1])
def box(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
MAIN = box(380, 136, 1096, 723); ANNEX = box(52, 196, 248, 590); CONN = box(248, 196, 380, 428)
def perimeter(p, tol=4):
    for poly in (MAIN, ANNEX):
        if polydist(p, poly) <= tol: return True
    return inpoly(p, CONN) and (abs(p[1] - 196) <= tol or abs(p[1] - 428) <= tol) and 252 < p[0] < 376
def inbuilding(p): return inpoly(p, MAIN) or inpoly(p, ANNEX) or inpoly(p, CONN)
STAIR = {'S01': (693,650,781,696), 'S02': (1028,414,1067,449), 'S03': (388,379,434,420), 'S04': (401,143,431,181),
         'S05': (1047,143,1086,176), 'S07': (262,339,293,365), 'S08': (60,206,90,264), 'S09': (60,522,92,581)}
SERVES = {'S01': (0,3), 'S02': (0,3), 'S03': (0,3), 'S04': (-1,1), 'S05': (0,2), 'S07': (-1,2), 'S08': (-1,2), 'S09': (-1,2)}
LIFT = {'E01': ((961,579,992,608), 0, 3, (0,-1)), 'E02': ((437,143,463,179), -1, 1, (0,1)), 'E03': ((260,369,293,389), -1, 2, (0,-1))}
HALL = (633,340,845,622); T117 = (485,456,585,560); T170 = (92,214,246,325)
REST = {0: [(1160,276,1222,315)], 1: [(1040,343,1092,378),(494,563,524,600),(92,537,150,585),(652,660,692,718)],
        2: [(1028,340,1092,398),(493,563,526,598),(110,525,182,585)], 3: [(490,565,522,600),(655,678,686,718)]}
sc = Scene()

VOID = {1: [box(850,342,918,606), box(639,346,839,616)], 2: [box(557,141,916,335), box(592,337,916,606)],
        3: [box(588,141,918,606), box(558,141,588,298), box(40,180,378,600)]}
PENT = box(608,181,869,282)
def add(level, walls, leaves=(), curves=()):
    z0, z1 = FFL[level], TOP[level]; rest = REST.get(level, [])
    def emit(a, b, leaf):
        for pa, pb in pieces(a, b, 8):
            mid = ((pa[0]+pb[0])/2, (pa[1]+pb[1])/2)
            if level >= 0 and (not inbuilding(mid) or perimeter(mid)): continue
            if any(inpoly(mid, v) for v in VOID.get(level, [])) and not (level == 2 and inpoly(mid, PENT)): continue
            if any(r[0]+2 < mid[0] < r[2]-2 and r[1]+2 < mid[1] < r[3]-2 and SERVES[k][0] <= level <= SERVES[k][1] for k, r in STAIR.items()): continue
            A_, B_ = m(pa), m(pb)
            if leaf: sc.wall(A_, B_, z0, z0+2.1, 'door', 0.05, f'BHEE_Int_L{level}_Doors')
            elif any(inpoly(mid, box(*r)) for r in rest): sc.wall(A_, B_, z0, z0+1.5, 'partition', 0.05, f'BHEE_Int_L{level}_Restrooms')
            else: sc.wall(A_, B_, z0, z1, 'wall', 0.1, f'BHEE_Int_L{level}_Walls')
    for a, b in walls: emit(a, b, False)
    for a, b in leaves: emit(a, b, True)
    for c in curves:
        p = c[0]
        if any(inpoly(p, box(*r)) for r in rest):
            xs = [q[0] for q in c]; ys = [q[1] for q in c]
            if max(xs)-min(xs) < 7 and max(ys)-min(ys) < 7:
                P = m(((min(xs)+max(xs))/2, (min(ys)+max(ys))/2)); sc.rect(P[0]-.17, P[1]-.17, P[0]+.17, P[1]+.17, z0, z0+.42, 'fixture', f'BHEE_Int_L{level}_Restrooms')

def sheet(level, name, tf=lambda p: p, keep=lambda b: True):
    paths = [g for g in vector_paths(R+f'ee-{name}.pdf', 1220, clip=(20, 60, 1110, 745)) if not (g['box'][2] < 110 and g['box'][1] > 640)]
    paths = [g for g in paths if keep(g['box'])]
    labels = []
    walls, leaves, curves, greens = split_doors(paths, 6.0, labels, green=lambda c: False)
    t = lambda L: [(tf(a), tf(b)) for a, b in L]
    walls = t(walls)
    if level == 1:  # tiered rooms: keep their linework low
        low = [(a, b) for a, b in walls if any(inpoly(a, box(*r)) and inpoly(b, box(*r)) and min(polydist(a, box(*r)), polydist(b, box(*r))) > 5 for r in (T117, T170))]
        walls = [w for w in walls if w not in low]
        for a, b in low:
            mid = ((a[1]+b[1])/2)
            rise = max(0, int((mid - 225) / 22)) * 0.0 + (max(0, int((325 - mid) / 22)) * 0.3 if a[0] < 300 else max(0, int((mid - 470) / 18)) * 0.25)
            sc.wall(m(a), m(b), FFL[1], FFL[1]+0.35+rise, 'desk', 0.25, 'BHEE_Int_L1_TieredRows')
    add(level, walls, t(leaves), [[tf(q) for q in c] for c in curves])
    for a, b in t(labels):
        if level < 0 or (inbuilding(a) and not perimeter(a) and not any(inpoly(a, v) for v in VOID.get(level, []) if level != 1)): sc.wall(m(a), m(b), FFL[level], FFL[level]+0.015, 'bench', 0.05, f'BHEE_Int_L{level}_RoomNumbers')

sheet(1, '1'); sheet(2, '2'); sheet(3, '3')
sheet(-1, 'b', tf=lambda p: (1.16*p[0]-102, 1.16*p[1]-67), keep=lambda b: b[0] < 566 and b[2] < 575 and not (b[2] < 180 and b[1] > 615) and not (b[0] > 414 and b[1] > 343))

# ground floor: traced from the MSKTD 2015 ground plan (1471 px wide view of the embedded image)
def g(p): return (380 + (p[0]-570)*1.0965, 136 + (p[1]-88)*1.093)
W, D = [], []
def H(y, x0, x1): W.append((g((x0, y)), g((x1, y))))
def V(x, y0, y1): W.append((g((x, y0)), g((x, y1))))
# annex + connector
for y,a,b in ((147,306,450),(210,376,450),(268,306,362),(268,376,450),(296,376,450),(330,376,450),(390,376,450),(445,376,450),(236,453,554),(292,453,505),(318,453,570),(343,453,570),(440,276,306)): H(y,a,b)
for x,a,b in ((306,147,268),(362,147,268),(376,268,500),(306,330,500),(450,147,500),(453,147,343),(510,236,292),(554,147,318),(402,268,296),(426,268,296),(500,318,343),(522,312,343)): V(x,a,b)
# SW bar
for y,a,b in ((150,574,720),(150,1163,1220),(122,1135,1220),(272,574,722),(250,724,912),(250,914,1134),(150,785,935),(216,1063,1134),(122,574,720),(121,760,785)): H(y,a,b)
for x,a,b in ((612,93,122),(646,93,150),(720,93,272),(724,150,250),(760,93,150),(785,93,150),(819,150,250),(913,150,250),(950,150,250),(935,93,150),(1063,93,250),(1134,93,272),(1163,122,272),(650,150,272)): V(x,a,b)
H(150,1064,1134); H(216,1163,1220)
# corridors, courts, wings
for y,a,b in ((312,660,798),(376,660,754),(413,660,754),(522,660,754),(282,798,995),(402,798,995),(458,866,893),(466,893,995),(519,662,700),(492,727,754),
              (315,1068,1124),(342,1068,1124),(378,1068,1124),(435,1068,1124),(465,1068,1124),(495,1068,1124),
              (315,1158,1220),(338,1158,1220),(377,1158,1220),(408,1158,1220),(437,1158,1220),(470,1158,1220),(498,1158,1220),(533,1158,1220),(555,1068,1220),(556,574,795),(556,800,1000),(624,574,1220),
              (347,574,632),(378,574,632),(440,574,632),(471,574,632),(526,574,632),(404,798,1000)): H(y,a,b)
for x,a,b in ((660,312,522),(754,312,522),(758,312,556),(795,282,556),(798,282,402),(995,282,556),(1000,312,556),(700,456,519),(866,404,466),(895,404,466),(940,404,466),
              (1068,278,556),(1124,278,556),(1158,278,624),(1220,88,624),(632,347,556),(636,556,624),(720,560,624),(784,560,624),(856,560,624),(938,560,624),(973,560,624),(1007,560,624),(1037,560,624),(1067,560,624),(1158,556,624),(1100,495,520),(1186,315,338),(662,395,413)): V(x,a,b)
add(0, W, D)

# vertical circulation
def rect(r):
    pts = [m(p) for p in box(*r)]; return pts
def flight_px(a, b, w, z0, z1): sc.flight(m(a), m(b), w, z0, z1, 'BHEE_Int_Stairs')
def switch_px(r, axis, hi, z0, z1):
    x0, y0, x1, y1 = r; zm = (z0+z1)/2; land = 12 if min(x1-x0, y1-y0) > 24 else 9
    if axis == 'x':
        ya, yb = y0+(y1-y0)*.25, y0+(y1-y0)*.75; near, far = (x0+3, x1-land) if hi else (x1-3, x0+land); w = (y1-y0)/2*S-.08
        flight_px((near,ya),(far,ya),w,z0,zm); flight_px((far,yb),(near,yb),w,zm,z1); L = (x1-land, y0, x1, y1) if hi else (x0, y0, x0+land, y1)
    else:
        xa, xb = x0+(x1-x0)*.25, x0+(x1-x0)*.75; near, far = (y0+3, y1-land) if hi else (y1-3, y0+land); w = (x1-x0)/2*S-.08
        flight_px((xa,near),(xa,far),w,z0,zm); flight_px((xb,far),(xb,near),w,zm,z1); L = (x0, y1-land, x1, y1) if hi else (x0, y0, x1, y0+land)
    p = rect(L); sc.slab(p, [], zm-.22, zm, 'stair', 'BHEE_Int_Stairs')
AX = {'S01': None, 'S02': ('x', True), 'S03': ('x', False), 'S04': ('y', True), 'S05': ('y', False), 'S07': ('x', True), 'S08': ('y', False), 'S09': ('y', True)}
for k, r in STAIR.items():
    lo, hi = SERVES[k]
    for l in range(lo, hi):
        z0, z1 = FFL[l], FFL[l+1]
        if k == 'S01':  # grand stair: two side flights and a centre flight
            zm = (z0+z1)/2
            for x in (706, 768): flight_px((x,654),(x,686),2.0,z0,zm)
            flight_px((737,686),(737,654),2.8,zm,z1)
            sc.slab(rect((693,686,781,696)), [], zm-.22, zm, 'stair', 'BHEE_Int_Stairs')
        else: switch_px(r, *AX[k], z0, z1)
for k, (r, lo, hi, d) in LIFT.items():
    p = rect(r); zs = [FFL[l] for l in range(lo, hi+1)]; top = TOP[hi]
    cx, cy = (r[0]+r[2])/2, (r[1]+r[3])/2
    for a, b, n in ((p[0],p[1],(0,-1)),(p[1],p[2],(1,0)),(p[2],p[3],(0,1)),(p[3],p[0],(-1,0))):
        if n != d: sc.wall(a, b, zs[0], top, 'core', .15, 'BHEE_Int_Elevators'); continue
        L = lambda t: (a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t)
        sc.wall(a, L(.18), zs[0], top, 'core', .15, 'BHEE_Int_Elevators'); sc.wall(L(.82), b, zs[0], top, 'core', .15, 'BHEE_Int_Elevators')
        for i, z in enumerate(zs):
            sc.wall(L(.18), L(.82), z+2.2, zs[i+1] if i+1 < len(zs) else top, 'core', .15, 'BHEE_Int_Elevators')
            sc.wall(L(.19), L(.49), z, z+2.2, 'metal', .06, 'BHEE_Int_Elevators'); sc.wall(L(.51), L(.81), z, z+2.2, 'metal', .06, 'BHEE_Int_Elevators')
    sc.slab(p, [], zs[0], zs[0]+.05, 'metal', 'BHEE_Int_Elevators')

# EE129: width from the sheet, rows rising from the SW stage, three seat blocks
hx0, _, hx1, _ = HALL
for i in range(14):
    y = 405 + i*15; z = FFL[1] - 1.0 + i*0.17
    for a, b in ((645,700),(712,766),(778,833)):
        sc.slab(rect((a, y-7, b, y+8)), [], FFL[1]-1.2, z, 'slab', 'BHEE_Int_EE129_Tiers')
        sc.wall(m((a,y)), m((b,y)), z, z+.45, 'chair', .45, 'BHEE_Int_EE129_Seats')
        sc.wall(m((a,y+3)), m((b,y+3)), z+.45, z+.95, 'chair', .08, 'BHEE_Int_EE129_Seats')
sc.slab(rect((645,345,833,385)), [], FFL[1]-1.2, FFL[1]-0.4, 'desk', 'BHEE_Int_EE129_Stage')

# slabs
def hole(k, g_=1.0): x0,y0,x1,y1 = STAIR[k] if k in STAIR else LIFT[k][0]; return [m(p) for p in box(x0+g_,y0+g_,x1-g_,y1-g_)]
def holes(level, area):
    out = []
    for k, (lo, hi) in SERVES.items():
        r = STAIR[k]
        if lo < level <= hi and inpoly(((r[0]+r[2])/2, (r[1]+r[3])/2), area): out.append(hole(k))
    for k, (r, lo, hi, d) in LIFT.items():
        if lo < level <= hi and inpoly(((r[0]+r[2])/2, (r[1]+r[3])/2), area): out.append(hole(k))
    return out
def slab(level, pts, area, extra=()):
    sc.slab([m(p) for p in pts], holes(level, area) + [[m(p) for p in e] for e in extra], FFL[level]-.22, FFL[level], 'slab', f'BHEE_Int_L{level}_Slab')
inset = lambda b, d=3: box(b[0][0]+d, b[0][1]+d, b[2][0]-d, b[2][1]-d)
connin = [(251,199),(377,199),(377,425),(251,425)]
slab(0, inset(MAIN), MAIN, [box(760,405,846,600), box(848,340,920,600)] if False else [])
slab(1, inset(MAIN), MAIN, [box(848,340,920,608), box(634,340,846,622)])
u2 = [(383,139),(555,139),(555,335),(590,335),(590,608),(918,608),(918,139),(1093,139),(1093,720),(383,720)]
u3 = [(383,139),(555,139),(555,300),(585,300),(585,608),(920,608),(920,139),(1093,139),(1093,720),(383,720)]
slab(2, u2, MAIN); slab(3, u3, MAIN)
sc.slab([m(p) for p in box(612,185,865,278)], [], FFL[2]-.22, FFL[2], 'slab', 'BHEE_Int_L2_Slab')
for l in (0, 1, 2):
    slab(l, inset(ANNEX), ANNEX); slab(l, connin, CONN)
for area in (box(135,200,303,560), box(415,178,562,345)):  # basement floor, excavated parts only
    pts = [(1.16*x-102, 1.16*y-67) for x, y in area]
    sc.slab([m(p) for p in pts], [], FFL[-1]-.25, FFL[-1], 'slab', 'BHEE_Int_L-1_Slab')
sc.dump('/tmp/work/ee.json', collection='Asset_electrical_engineering', root='AssetRoot_electrical_engineering',
        delete=['BHEE_Int', 'BHEE_GreenRoom', 'BHEE adjustable lab chairs', 'BHEE instrument panels', 'Photographic revision 7'], keep=[])
print(len(sc.boxes), 'boxes')
