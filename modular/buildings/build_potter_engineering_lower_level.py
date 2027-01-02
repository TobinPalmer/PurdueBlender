#!/usr/bin/env python3
"""Potter Engineering Center lower level, mezzanine (M060) and south-west stair, from references/potr-b.pdf.

Walls are the straight wall lines of the scanned sheet (data/basement_walls.json, display pixel frame, north up).
Fit: x = 50.5 + (px-777)/14.8, y = 59.3 - (py-38)/14.8, tied to the two tower stairs. Floor heights are estimates
(no section): lower level -4.6 m, mezzanine -2.3 m. Edits the saved library; exterior meshes untouched. Safe to re-run.
Usage: blender -b modular/buildings/potter_engineering.blend -P modular/buildings/build_potter_engineering_lower_level.py
"""
import os, json, math, bpy, bmesh
from mathutils import Matrix
here = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(here, "../../research/second_pass/buildings/potter_engineering/data/basement_walls.json")))
col = bpy.data.collections.get("Asset_potter_engineering") or bpy.context.scene.collection
root = bpy.data.objects["AssetRoot_potter_engineering"]
for o in list(bpy.data.objects):
    if o.name.startswith("POTR_LL_"): bpy.data.objects.remove(o, do_unlink=True)
def X(px): return 50.5 + (px - 777) / 14.8
def Y(py): return 59.3 - (py - 38) / 14.8
FL, MZ, TOP = -4.6, -2.3, -0.15
geo = {}
def box(g, x0, x1, y0, y1, z0, z1):
    V, F = geo.setdefault(g, ([], [])); b = len(V)
    V += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    F += [(b+3, b+2, b+1, b), (b+4, b+5, b+6, b+7)] + [(b+i, b+(i+1)%4, b+4+(i+1)%4, b+4+i) for i in range(4)]
def pbox(g, a, b, c, d, z0, z1): box(g, X(a), X(c), Y(d), Y(b), z0, z1)
for a, b, c, d in D["walls"]:
    pbox("wall", a, b, c, d, FL, TOP)
STAIR = D["stairs"]
holes = [STAIR[k] for k in ("BS01", "BS02", "BS03", "BS04", "BS05")]
def tiles(g, rects, z0, z1, cut=()):
    xs = sorted({v for r in rects for v in (r[0], r[2])} | {v for h in cut for v in (h[0], h[2])})
    ys = sorted({v for r in rects for v in (r[1], r[3])} | {v for h in cut for v in (h[1], h[3])})
    inside = lambda rs, x, y: any(r[0] < x < r[2] and r[1] < y < r[3] for r in rs)
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            m = ((a + b) / 2, (c + d) / 2)
            if inside(rects, *m) and not inside(cut, *m): pbox(g, a, c, b, d, z0, z1)
FOOT = [(312, 97, 372, 155), (318, 150, 890, 296), (283, 240, 318, 296), (48, 240, 175, 610), (175, 290, 890, 873),
        (168, 575, 175, 873), (168, 873, 405, 1012), (752, 60, 808, 150), (750, 873, 805, 965), (95, 868, 168, 906)]
tiles("floor", FOOT, FL - 0.25, FL)
tiles("ceiling", FOOT, TOP, 0.0, cut=holes)
MEZZ = [(170, 580, 312, 1008)]
tiles("mezz", MEZZ, MZ - 0.18, MZ, cut=[STAIR["BS05"]])
for py in range(585, 1000, 22):  # mezzanine edge rail along its east side
    pbox("rail", 309, py, 311, py + 2, MZ, MZ + 1.05)
pbox("rail", 308, 580, 312, 1008, MZ + 1.05, MZ + 1.1)
# rounded ends of the three outer stair towers
def arc(cx, cy, r, a0, a1, n=14):
    for i in range(n):
        t0, t1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        P = [(X(cx + rr * math.cos(t)), Y(cy + rr * math.sin(t))) for rr, t in ((r - 4, t0), (r + 1, t0), (r + 1, t1), (r - 4, t1))]
        V, F = geo.setdefault("wall", ([], [])); b = len(V)
        V += [(x, y, FL) for x, y in P] + [(x, y, TOP) for x, y in P]
        F += [(b+3, b+2, b+1, b), (b+4, b+5, b+6, b+7)] + [(b+i_, b+(i_+1)%4, b+4+(i_+1)%4, b+4+i_) for i_ in range(4)]
arc(780, 70, 30, math.pi, 2 * math.pi); arc(777, 948, 29, 0, math.pi); arc(112, 887, 20, math.pi / 2, 3 * math.pi / 2)
# switchback flights (two per storey), running along the longer side of each stair box
def switchback(r, z0, z1, n=13):
    x0, x1, y0, y1 = X(r[0]) + 0.2, X(r[2]) - 0.2, Y(r[3]) + 0.2, Y(r[1]) - 0.2
    along_y = (y1 - y0) >= (x1 - x0)
    def b(u0, u1, v0, v1, za, zb, g="stair"):
        if along_y: box(g, v0, v1, u0, u1, za, zb)
        else: box(g, u0, u1, v0, v1, za, zb)
    u0, u1, v0, v1 = (y0, y1, x0, x1) if along_y else (x0, x1, y0, y1)
    land = min(0.9, (u1 - u0) * 0.22); a, c = u0 + land, u1 - land; vm = (v0 + v1) / 2; zm = (z0 + z1) / 2
    for i in range(n):
        h = (zm - z0) * (i + 1) / n
        b(a + (c - a) * i / n, a + (c - a) * (i + 1) / n, v0, vm - 0.04, z0 + h - 0.25, z0 + h)
        b(c - (c - a) * (i + 1) / n, c - (c - a) * i / n, vm + 0.04, v1, zm + h - 0.25, zm + h)
    b(c, u1, v0, v1, zm - 0.2, zm); b(u0, a, v0, v1, z1 - 0.2, z1)
    b(a, c, vm - 0.03, vm + 0.03, zm - 0.1, zm + 0.95, "rail")
for k in ("BS01", "BS02", "BS03"): switchback(STAIR[k], FL, 0.2)
for k in ("BS04", "BS05"):
    switchback(STAIR[k], FL, MZ, 7); switchback(STAIR[k], MZ, 0.2, 7)
# library stacks (B60, M060 and B60A) and study-cell desks, schematic
def stack(a, b, c, d, z):
    pbox("stack", a, b, c, d, z, z + 1.9)
for px in range(360, 680, 34):
    stack(px, 730, px + 8, 800, FL)
for py in range(640, 960, 30):
    stack(195, py, 285, py + 7, FL); stack(195, py, 285, py + 7, MZ)
for px in (425, 461, 497, 532, 567, 602, 637, 672, 708):
    pbox("desk", px, 850, px + 20, 861, FL + 0.72, FL + 0.77)
# openings in the floor 1 slab above the basement stairs (edited inside its own mesh; nothing left to cut on re-run)
slab = bpy.data.objects.get("POTR_SP_Interior_F1_Floor_Slab")
if slab:
    mw = slab.matrix_world; inv = mw.inverted()
    for r in holes:
        hx0, hx1, hy0, hy1 = X(r[0]), X(r[2]), Y(r[3]), Y(r[1])
        bm = bmesh.new(); bm.from_mesh(slab.data); seen = set(); kill = []; add = []
        for v in bm.verts:
            if v in seen: continue
            isl, st = [], [v]; seen.add(v)
            while st:
                a = st.pop(); isl.append(a)
                for e in a.link_edges:
                    o_ = e.other_vert(a)
                    if o_ not in seen: seen.add(o_); st.append(o_)
            P = [mw @ a.co for a in isl]
            x0, x1 = min(p.x for p in P), max(p.x for p in P); y0, y1 = min(p.y for p in P), max(p.y for p in P)
            z0, z1 = min(p.z for p in P), max(p.z for p in P)
            ox0, ox1, oy0, oy1 = max(x0, hx0), min(x1, hx1), max(y0, hy0), min(y1, hy1)
            if ox1 - ox0 > 0.05 and oy1 - oy0 > 0.05:
                kill += isl; mi = isl[0].link_faces[0].material_index
                for a0, a1, b0, b1 in ((x0, ox0, y0, y1), (ox1, x1, y0, y1), (ox0, ox1, y0, oy0), (ox0, ox1, oy1, y1)):
                    if a1 - a0 > 0.01 and b1 - b0 > 0.01: add.append((a0, a1, b0, b1, z0, z1, mi))
        bmesh.ops.delete(bm, geom=kill, context="VERTS")
        for a0, a1, b0, b1, z0, z1, mi in add:
            res = bmesh.ops.create_cube(bm, size=1.0, matrix=inv @ Matrix.Translation(((a0+a1)/2, (b0+b1)/2, (z0+z1)/2)) @ Matrix.Diagonal((a1-a0, b1-b0, max(z1-z0, 0.001), 1.0)))
            for f in {f for v in res["verts"] for f in v.link_faces}: f.material_index = mi
        bm.to_mesh(slab.data); bm.free()
        if kill: print("cut slab over", r)
def mat(name, color):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name); m.diffuse_color = color; m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = color
    return m
def pick(sub, color):
    return bpy.data.materials.get("POTR_SP_Interior_" + sub) or mat("POTR_LL_" + sub, color)
M = {"wall": pick("Wall", (0.8, 0.77, 0.7, 1)), "floor": pick("Carpet", (0.35, 0.28, 0.2, 1)), "ceiling": pick("Acoustic", (0.85, 0.85, 0.82, 1)),
     "mezz": pick("Concrete", (0.5, 0.5, 0.48, 1)), "stair": pick("ExposedAggregate", (0.45, 0.43, 0.4, 1)), "rail": pick("DarkFrame", (0.06, 0.06, 0.07, 1)),
     "stack": pick("Metal_Grey", (0.3, 0.32, 0.35, 1)), "desk": pick("DoorWood", (0.4, 0.22, 0.1, 1))}
for g, (V, F) in geo.items():
    me = bpy.data.meshes.new("POTR_LL_" + g); me.from_pydata(V, [], F); me.update(); me.materials.append(M[g])
    o = bpy.data.objects.new(me.name, me); col.objects.link(o); o.parent = root
for i, (px, py) in enumerate([(240,300),(420,200),(560,320),(700,220),(830,200),(830,480),(830,800),(260,480),(530,480),(650,520),(450,750),(620,750),(500,860),(240,700),(240,900),(100,450)]):
    for z in ((TOP - 0.1,) if not (170 < px < 312 and py > 580) else (TOP - 0.1, MZ - 0.3)):
        d = bpy.data.lights.new("POTR_LL_L", "AREA"); d.energy = 120.0; d.size = 1.6; d.color = (1.0, 0.95, 0.86)
        o = bpy.data.objects.new("POTR_LL_Light_%d" % i, d); col.objects.link(o); o.parent = root; o.location = (X(px), Y(py), z); o.visible_camera = False
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print("saved", bpy.data.filepath, {g: m.name for g, m in M.items()})
