"""BCC first floor, west of the lobby: lay out rooms, restrooms, elevator and north stair per the floor plan.
usage: python patch_bcc_floor1.py in.blend out.blend"""
import sys, math
import bpy, bmesh
from mathutils import Vector, Matrix
src, dst = sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=src, load_ui=False)
obj = bpy.data.objects["BCC_Interior"]
M = obj.matrix_world.copy(); Mi = M.inverted()
bm = bmesh.new(); bm.from_mesh(obj.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
names = [m.name.replace("BCC_", "") for m in obj.data.materials]
def midx(n): return next(i for i, x in enumerate(names) if x.startswith(n))
seen, isl = set(), []
for v in bm.verts:
    if v in seen: continue
    st, p = [v], []; seen.add(v)
    while st:
        a = st.pop(); p.append(a)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b not in seen: seen.add(b); st.append(b)
    P = [M @ x.co for x in p]
    isl.append((p, [min(q[i] for q in P) for i in range(3)], [max(q[i] for q in P) for i in range(3)], names[p[0].link_faces[0].material_index]))
def inside(lo, hi, x0, x1, y0, y1): return lo[0] >= x0 and hi[0] <= x1 and lo[1] >= y0 and hi[1] <= y1
floor1 = lambda lo, hi: lo[2] > 0.12 and hi[2] < 4.2
dead, bath, move = [], [], []
for p, lo, hi, mat in isl:
    if not floor1(lo, hi): continue
    tall = hi[2] - lo[2]
    if mat.startswith("Wall_Cream") and inside(lo, hi, -13.15, 0.0, -13.7, 13.2) and (tall > 1.2): dead.append(p)
    elif inside(lo, hi, -0.40, -0.04, -10.45, -7.75): dead.append(p)                 # old door trim
    elif inside(lo, hi, -5.75, -1.9, 8.3, 13.2):                                     # old restroom
        if mat.startswith("Wall_Cream") or (inside(lo, hi, -5.3, -4.1, 8.1, 8.9) and hi[2] > 2.0): dead.append(p)
        else: bath.append(p)
    elif inside(lo, hi, -7.15, -5.95, 8.8, 10.65): move.append((p, Vector((-3.4, -19.2, 0))))     # piano
    elif inside(lo, hi, -14.6, -10.0, 4.4, 8.2) and hi[2] < 2.0: move.append((p, Vector((-0.8, -16.1, 0))))  # table set
    elif inside(lo, hi, -11.9, -2.9, -13.35, -4.6) and hi[2] < 2.5: move.append((p, Vector((4.6, 0, 0))))    # lounge
    elif inside(lo, hi, -14.6, -0.5, 1.2, 13.2) and hi[2] < 3.0: dead.append(p)     # old NW furnishings
print("walls/trim/old furniture removed", len(dead), "restroom parts", len(bath), "moved", len(move))
for p, d in move:
    bmesh.ops.translate(bm, verts=p, vec=d)
def dup(p, d):
    faces = list({f for v in p for f in v.link_faces}); edges = list({e for v in p for e in v.link_edges})
    r = bmesh.ops.duplicate(bm, geom=p + edges + faces)
    bmesh.ops.translate(bm, verts=[g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)], vec=d)
for p in bath:                              # men's and women's where the plan puts 110 and 108
    dup(p, Vector((-3.5, -9.4, 0))); bmesh.ops.translate(bm, verts=p, vec=Vector((0, -9.4, 0)))
bmesh.ops.delete(bm, geom=[v for p in dead for v in p], context="VERTS")
keys = [o for o in bpy.data.objects if "Rehearsal key" in o.name]
for o in keys: o.matrix_world = Matrix.Translation((-3.4, -19.2, 0)) @ o.matrix_world
L = bpy.data.objects.get("L_Bath_F1")
if L:
    L.location.y -= 9.4; L2 = L.copy(); bpy.context.scene.collection.objects.link(L2); L2.location.x -= 3.5

def prism(poly, z0, z1, mat):
    vb = [bm.verts.new(Mi @ Vector((x, y, z0))) for x, y in poly]; vt = [bm.verts.new(Mi @ Vector((x, y, z1))) for x, y in poly]
    fs = [bm.faces.new(vb[::-1]), bm.faces.new(vt)] + [bm.faces.new([vb[i], vb[(i+1) % len(poly)], vt[(i+1) % len(poly)], vt[i]]) for i in range(len(poly))]
    for f in fs: f.material_index = midx(mat)
    bmesh.ops.recalc_face_normals(bm, faces=fs)
X = lambda u: -15.98 + (u - 163) * 0.0478
Y = lambda v: 13.4 - (v - 40) * 0.0478
def bar(a, b, s0, s1, t, z0, z1, mat):
    d = (b - a).normalized(); n = Vector((-d.y, d.x, 0)) * t / 2
    q = [a + d*s0 - n, a + d*s1 - n, a + d*s1 + n, a + d*s0 + n]
    prism([(c.x, c.y) for c in q], z0, z1, mat)
def wall(u0, v0, u1, v1, doors=()):
    """plan-pixel endpoints; doors as (start, end) fractions along the wall"""
    a, b = Vector((X(u0), Y(v0), 0)), Vector((X(u1), Y(v1), 0)); n = (b - a).length
    s = 0.0
    for f0, f1 in sorted(doors):
        if f0*n - s > 0.02: bar(a, b, s, f0*n, .15, .15, 4.09, "Wall_Cream")
        bar(a, b, f0*n, f1*n, .15, 2.45, 4.09, "Wall_Cream")
        for c in (f0*n, f1*n - .05): bar(a, b, c, c + .05, .19, .15, 2.45, "Wood_Walnut")
        bar(a, b, f0*n + .05, f1*n - .05, .19, 2.39, 2.45, "Wood_Walnut")
        s = f1*n
    if n - s > 0.02: bar(a, b, s, n, .15, .15, 4.09, "Wall_Cream")
def door(u0, v0, u1, v1, c, w=1.0):
    n = math.hypot(X(u1) - X(u0), Y(v1) - Y(v0))
    h = (v1 - v0) if u0 == u1 else (u1 - u0); f = (c - (v0 if u0 == u1 else u0)) / h
    return (f - w/2/n, f + w/2/n)
def W(u0, v0, u1, v1, *cs): wall(u0, v0, u1, v1, [door(u0, v0, u1, v1, *c) for c in cs])
# north rooms 153 151 145 141 and corridor 1H04
W(163,115,453,115,(295,),(376,),(430,)); W(233,45,233,115,(100,)); W(312,45,312,115); W(391,45,391,115)
W(163,140,233,140); W(233,140,233,228,(165,)); W(163,228,233,228)
# 150 148 142
W(266,140,321,140,(293,)); W(266,140,266,212); W(321,140,321,212); W(266,212,482,212,(455,))
W(321,190,406,190,(340,)); W(406,146,406,212); W(482,146,482,212); W(406,146,482,146,(422,))
# 104 and restrooms 108 / 110
W(235,238,445,238); W(163,345,300,345,(275,)); W(300,238,300,345); W(377,243,377,345)
W(445,238,445,345); W(300,345,445,345,(335,),(410,))
# 101, 107, 115A, 115
W(163,437,265,437,(240,)); W(265,382,265,437); W(265,382,365,382,(330,)); W(305,437,305,606)
W(305,470,365,470); W(365,382,365,606,(572,1.4)); W(365,400,480,400)
wall(480,400,545,470,[(.35,.65)]); W(545,470,545,606)
# north stair 1S02
W(453,20,453,115); W(543,20,543,115); W(453,113,543,113,(498,1.4))
for k in range(12):
    y = Y(100) + k*.24
    prism([(X(458), y), (X(490), y), (X(490), y+.24), (X(458), y+.24)], .15, .15 + (k+1)*.165, "Concrete")
for k in range(11):
    y = Y(100) + (11-k)*.24
    prism([(X(506), y-.24), (X(538), y-.24), (X(538), y), (X(506), y)], 2.13 + k*.165, 2.13 + (k+1)*.165, "Concrete")
prism([(X(458), Y(100)+12*.24), (X(538), Y(100)+12*.24), (X(538), Y(27)), (X(458), Y(27))], 1.99, 2.13, "Concrete")
# elevator 1E01, turned 45 degrees like the plan
cx, cy, r = 485, 272, 34
W(cx-r,cy,cx,cy-r); W(cx,cy-r,cx+r,cy); W(cx-r,cy,cx,cy+r)
a, b = Vector((X(cx), Y(cy+r), 0)), Vector((X(cx+r), Y(cy), 0)); n = (b-a).length
wall(cx, cy+r, cx+r, cy, [(.2,.8)])
bar(a, b, .2*n+.05, .5*n-.006, .06, .16, 2.38, "Bronze_Dark"); bar(a, b, .5*n+.006, .8*n-.05, .06, .16, 2.38, "Bronze_Dark")
bm.to_mesh(obj.data); bm.free()
bpy.ops.wm.save_as_mainfile(filepath=dst, copy=True, compress=True)
print("saved", dst)

# ---- second pass: lights, two display pedestals, and hall 127 turned to face its stage on the east side
bpy.ops.wm.open_mainfile(filepath=dst, load_ui=False)
obj = bpy.data.objects["BCC_Interior"]; M = obj.matrix_world.copy(); Mi = M.inverted()
bm = bmesh.new(); bm.from_mesh(obj.data); bm.verts.ensure_lookup_table()
names = [m.name.replace("BCC_", "") for m in obj.data.materials]
seen, dead, n_st = set(), [], 0
for v in list(bm.verts):
    if v in seen: continue
    st, p = [v], []; seen.add(v)
    while st:
        a = st.pop(); p.append(a)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b not in seen: seen.add(b); st.append(b)
    P = [M @ x.co for x in p]
    lo = [min(q[i] for q in P) for i in range(3)]; hi = [max(q[i] for q in P) for i in range(3)]
    if not (lo[2] > 0.1 and hi[2] < 3.0): continue
    if lo[0] >= -13.9 and hi[0] <= -12.85 and lo[1] >= -10.05 and hi[1] <= -9.0:
        bmesh.ops.translate(bm, verts=p, vec=(-1.8, -3.2, 0))
    elif lo[0] >= -2.75 and hi[0] <= -1.78 and lo[1] >= -10.2 and hi[1] <= -9.2:
        bmesh.ops.translate(bm, verts=p, vec=(3.4, -3.0, 0))
    elif lo[0] >= 8.9 and hi[0] <= 16.1 and lo[1] >= 9.7 and hi[1] <= 12.8:      # old north stage and lectern
        if hi[0] - lo[0] > 5: dead += p
        else: bmesh.ops.translate(bm, verts=p, vec=(15.4 - 12.48, 9.6 - 10.48, 0))
    elif lo[0] >= 16.9 and hi[0] <= 17.35 and lo[1] >= 1.0 and hi[1] <= 9.2:     # mirror and rail to the north wall
        for x in p:
            w = M @ x.co
            x.co = Mi @ Vector((13.0 + (w.y - 5.11), 12.95 - (17.18 - w.x), w.z))
        n_st += 1
bmesh.ops.delete(bm, geom=dead, context="VERTS")
def box(x0, x1, y0, y1, z0, z1, mat):
    q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    vb = [bm.verts.new(Mi @ Vector((x, y, z0))) for x, y in q]; vt = [bm.verts.new(Mi @ Vector((x, y, z1))) for x, y in q]
    fs = [bm.faces.new(vb[::-1]), bm.faces.new(vt)] + [bm.faces.new([vb[i], vb[(i+1)%4], vt[(i+1)%4], vt[i]]) for i in range(4)]
    for f in fs: f.material_index = names.index(mat)
    bmesh.ops.recalc_face_normals(bm, faces=fs)
box(14.6, 17.05, 1.3, 11.9, .14, .62, "Wood_Walnut")
box(13.9, 14.25, 1.5, 2.9, .14, .30, "Wood_Oak"); box(14.25, 14.6, 1.5, 2.9, .14, .46, "Wood_Oak")
bm.to_mesh(obj.data); bm.free()
for o in [o for o in bpy.data.objects if "Hall dais steps" in o.name]: bpy.data.objects.remove(o)
seats = sorted([o for o in bpy.data.objects if "Hall seat" in o.name], key=lambda o: o.name)
src_seat = seats[0]
def centre(o):
    P = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector((sum(p.x for p in P)/8, sum(p.y for p in P)/8, 0))
c0 = centre(src_seat); base = src_seat.matrix_world.copy(); new = []
for i in range(5):
    for j in range(10):
        o = src_seat.copy(); src_seat.users_collection[0].objects.link(o)
        to = Vector((9.7 + .82*i, 2.2 + .93*j, 0))
        o.matrix_world = Matrix.Translation(to) @ Matrix.Rotation(-math.pi/2, 4, "Z") @ Matrix.Translation(-c0) @ base
        o.name = f"BCC • Hall seat {'ABCDE'[i]}{j+1}"; new.append(o)
for o in seats: bpy.data.objects.remove(o)
for k, o in enumerate(new): o.name = f"BCC • Hall seat {'ABCDE'[k//10]}{k%10+1}"
L = bpy.data.objects["L_Bath_F1"]
for n, (u, v) in enumerate(((198,80),(272,78),(350,78),(422,78),(198,185),(294,175),(364,165),(444,178),(345,128),(230,290),(498,80),(280,362),(315,430),(214,520),(336,540),(440,500))):
    o = L.copy(); o.data = L.data.copy(); o.data.energy = L.data.energy * .55; o.name = f"L_F1_Plan_{n}"
    bpy.context.scene.collection.objects.link(o); o.location = (-15.98 + (u-163)*.0478, 13.4 - (v-40)*.0478, L.location.z)
bpy.ops.wm.save_as_mainfile(filepath=dst, copy=True, compress=True)
print("pass 2 done; mirror parts", n_st, "seats", len(new))
