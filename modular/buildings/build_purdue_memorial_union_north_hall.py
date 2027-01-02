#!/usr/bin/env python3
"""Purdue Memorial Union ground floor, north block: dining hall per the 2026 visitor map.

Replaces the bowling hall (Union Rack & Roll is in the basement) with the venues and walls traced from
references/Purdue_Memorial_Union_floor_plan_2026_01.pdf p1. The 10/87 facilities sheet shows the pre-renovation
kitchen and dining rooms here, so it is not used. Edits the saved library in place; safe to re-run.
Usage: blender -b modular/buildings/purdue_memorial_union.blend -P modular/buildings/build_purdue_memorial_union_north_hall.py

Map-to-model fit (estimate, about 0.5 m): 4.9 map px per metre.
"""
import os, importlib.util, math, bpy, bmesh
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("pmu2", os.path.join(here, "build_purdue_memorial_union_second_pass.py"))
pmu = importlib.util.module_from_spec(spec); spec.loader.exec_module(pmu)

def XY(cx, cy):  # coordinates on the 4x crop of the map (origin map px 30,130 at 1429 px page width)
    return (-35.0 + (cx / 4 + 30 - 45) / 4.9, 56.7 - (cy / 4 + 130 - 145) / 4.9)

col = bpy.data.collections[pmu.COLLECTION_NAME]
root = bpy.data.objects[pmu.ROOT_NAME]
mats = {}
for o in list(col.objects):
    for pre in ("PMU2_Int_Ground_", "PMU2_Int_FirstFloor_", "PMU2_Int_Slabs_"):
        if o.type == "MESH" and o.name.startswith(pre) and o.data.materials:
            mats.setdefault(o.name[len(pre):], o.data.materials[0])
for o in list(col.objects):
    if o.name.startswith(("PMU2_Int_NorthHall", "PMU2_Text_NorthHall", "PMU2_Lt_G_NorthHall", "PMU2_Lt_G_RackRoll")):
        bpy.data.objects.remove(o, do_unlink=True)

# ---- remove the bowling hall, its concourse furniture and the two partitions that enclosed it
removed = {}
for o in [o for o in col.objects if o.type == "MESH" and o.name.startswith("PMU2_Int_Ground_")]:
    bm = bmesh.new(); bm.from_mesh(o.data)
    seen, kill = set(), []
    for v in bm.verts:
        if v in seen: continue
        isl, stack = [], [v]; seen.add(v)
        while stack:
            a = stack.pop(); isl.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen: seen.add(b); stack.append(b)
        p = [o.matrix_world @ a.co for a in isl]
        lo = [min(q[i] for q in p) for i in range(3)]; hi = [max(q[i] for q in p) for i in range(3)]
        cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
        hall = -21.75 < cx < 16.35 and 14.53 < cy < 56.65 and lo[0] > -21.75 and hi[0] < 16.4
        south_partition = -25.2 < cx < 16.4 and 14.2 < cy < 14.6 and hi[1] - lo[1] < 0.8
        if (hall or south_partition) and lo[2] > -0.05 and hi[2] < 3.5:
            kill += isl
    if kill:
        removed[o.name] = len(kill)
        bmesh.ops.delete(bm, geom=kill, context="VERTS")
        bm.to_mesh(o.data)
    empty = not bm.verts; bm.free()
    if empty: bpy.data.objects.remove(o, do_unlink=True)
print("removed verts", removed)

B = pmu.Builder(col, root, mats)
g, Z, ZC = "Int_NorthHall", pmu.Z_G, pmu.Z_G_CEIL
# stub of the G077 south wall that shared a mesh piece with the removed partition
B.box(g, "oak", -26.2, -25.2, 14.28, 14.52, Z, Z + 1.45); B.box(g, "plaster", -26.2, -25.2, 14.28, 14.52, Z + 1.45, ZC)

def wall(a, b, t=0.22):
    (x0, y0), (x1, y1) = XY(*a), XY(*b)
    if abs(x1 - x0) >= abs(y1 - y0):
        y = (y0 + y1) / 2; B.box(g, "plaster", min(x0, x1), max(x0, x1), y - t / 2, y + t / 2, Z, ZC)
    else:
        x = (x0 + x1) / 2; B.box(g, "plaster", x - t / 2, x + t / 2, min(y0, y1), max(y0, y1), Z, ZC)
for a, b in [((960,148),(1072,148)), ((960,148),(960,248)), ((1072,148),(1072,355)), ((928,255),(928,333)),
             ((330,325),(355,325)), ((355,325),(355,352)), ((355,352),(404,352)), ((396,352),(396,416)),
             ((396,416),(725,416)), ((330,325),(330,445)), ((704,430),(704,520)), ((704,590),(685,590)),
             ((874,480),(874,640))]:
    wall(a, b)
def block(x0, y0, x1, y1, mat="stone_int", z1=None):
    (ax, ay), (bx, by) = XY(x0, y0), XY(x1, y1)
    B.box(g, mat, min(ax, bx), max(ax, bx), min(ay, by), max(ay, by), Z, ZC if z1 is None else z1)
for r in [(325,595,343,613), (325,675,355,752), (503,768,525,805), (503,858,525,895), (330,870,382,935),
          (325,820,345,838), (765,418,838,437), (765,595,838,608)]:
    block(*r)
# lift / shaft shown beside the hall
block(874, 420, 968, 480)
(ex0, ey0), (ex1, _) = XY(890, 480), XY(950, 480)
B.box(g, "steel", ex0, ex1, ey0 - 0.05, ey0, Z, Z + 2.2)

VENUES = {
 "ANYWAY YOU SLICE IT": [(399,147),(617,147),(617,249),(399,249)],
 "KNOW EATERY": [(730,192),(785,192),(785,161),(928,161),(928,253),(885,257),(730,257)],
 "BURGERS + FRIES": [(510,327),(723,327),(723,396),(630,396),(630,405),(582,405),(582,415),(498,415),(498,388),(510,388)],
 "FOOD LAB": [(440,513),(516,513),(516,542),(532,542),(532,595),(516,595),(516,704),(443,704)],
 "TENDERS LOVE & CHICKEN": [(517,635),(567,635),(567,613),(701,613),(701,710),(517,710)],
 "ZEN": [(780,688),(800,688),(800,702),(878,694),(878,880),(800,880),(780,850)],
}
def obb(group, mat, p, q, t, z0, z1):
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy)
    if L < 0.05: return
    nx, ny = -dy / L * t / 2, dx / L * t / 2
    B.prism_xy(group, mat, [(p[0]-nx, p[1]-ny), (q[0]-nx, q[1]-ny), (q[0]+nx, q[1]+ny), (p[0]+nx, p[1]+ny)], z0, z1)
for name, pts in VENUES.items():
    P = [XY(*p) for p in pts]
    xs, ys = [p[0] for p in P], [p[1] for p in P]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    for i in range(len(P)):
        p, q = P[i], P[(i + 1) % len(P)]
        obb(g, "oak", p, q, 0.5, Z, Z + 0.94)
        obb(g, "dark_marble", p, q, 0.66, Z + 0.94, Z + 1.0)
        obb(g, "walnut", p, q, 0.18, Z + 2.55, Z + 3.05)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    wide = (x1 - x0) >= (y1 - y0)
    L = (x1 - x0) if wide else (y1 - y0)
    n = max(2, int(L / 1.7))
    for i in range(n):  # back line of equipment down the middle
        s = (i + 0.5) / n * (L - 1.6) - (L - 1.6) / 2
        px, py = (cx + s, cy) if wide else (cx, cy + s)
        B.box(g, "steel", px - 0.55, px + 0.55, py - 0.45, py + 0.45, Z, Z + 0.95)
        B.box(g, "iron", px - 0.25, px + 0.25, py - 0.2, py + 0.2, Z + 0.95, Z + 1.35)
    for px, py in ((x0 + 0.1, y0 + 0.1), (x1 - 0.1, y0 + 0.1), (x1 - 0.1, y1 - 0.1), (x0 + 0.1, y1 - 0.1)):
        B.box(g, "iron", px - 0.06, px + 0.06, py - 0.06, py + 0.06, Z + 1.0, Z + 2.55)
    # sign on the south face of the fascia
    pmu.add_3d_text_mesh(col, root, "PMU2_Text_NorthHall_" + name.split()[0], name, (cx, y0 - 0.12, Z + 2.8),
                         (math.pi / 2, 0, 0), min(0.3, (x1 - x0) / len(name) * 1.25), 0.012, mats["gold"])

# dining tables in the open floor around the counters
for x, y in [(-19.4,50.0),(-18.5,45.5),(-18.5,34.0),(-18.5,29.5),(-18.5,25.0),(-18.5,20.0),
             (-3.0,54.3),(3.0,43.0),(7.0,43.0),(11.0,43.0),(3.0,39.8),(13.2,43.0),(13.2,33.0),(13.2,28.0),
             (1.5,31.0),(5.5,31.0),(9.0,31.0),(1.5,27.0),(-14.0,18.0),(-9.0,18.0),(-4.0,18.0),(-9.0,36.0),(-4.0,36.0)]:
    pmu.add_table_set(B, g, x, y, Z, kind="dining", n_chairs=4)
B.finalize()

for i, (x, y) in enumerate([(-12,49),(5,49),(-6,38),(8,34),(-12,24),(3,19),(-18,38),(12,50)]):
    d = bpy.data.lights.new("PMU2_Lt_G_NorthHall_%d" % i, "AREA"); d.energy = 150.0; d.color = (1.0, 0.92, 0.78); d.shape = "SQUARE"; d.size = 2.4
    o = bpy.data.objects.new(d.name, d); col.objects.link(o); o.parent = root; o.location = (x, y, 3.12)
    o.visible_camera = False; o.visible_glossy = False
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print("saved", bpy.data.filepath)
