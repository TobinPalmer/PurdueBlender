#!/usr/bin/env python3
"""Purdue Memorial Union room 370, West Tower: Purdue Amateur Radio Club (W9YB) station.

No measured plan of this room is in the references. The room fills the inside of the modelled West Entrance Tower at
roof level, reached by a stair from floor 2 (the club's listing: "2nd floor entrance to the West Tower"). The fit-out
follows public club photos (long wooden operating benches with shelf risers, radios, monitors, wall clock, cork board,
world maps, a wall-mounted antenna switch panel) and is schematic. Edits the saved library in place; safe to re-run.
Usage: blender -b modular/buildings/purdue_memorial_union.blend -P modular/buildings/build_purdue_memorial_union_west_tower.py
"""
import os, importlib.util, math, bpy, bmesh
from mathutils import Matrix
here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("pmu2w", os.path.join(here, "build_purdue_memorial_union_second_pass.py"))
pmu = importlib.util.module_from_spec(spec); spec.loader.exec_module(pmu)
col = bpy.data.collections[pmu.COLLECTION_NAME]
root = bpy.data.objects[pmu.ROOT_NAME]
for o in list(col.objects):
    if o.name.startswith(("PMU2_Int_WestTower", "PMU2_Text_WestTower", "PMU2_Lt_F3_Room370")):
        bpy.data.objects.remove(o, do_unlink=True)
mats = {}
for o in col.objects:
    for pre in ("PMU2_Int_Ground_", "PMU2_Int_FirstFloor_", "PMU2_Int_SecondAndTower_", "PMU2_Int_GreatHall_", "PMU2_Int_Slabs_"):
        if o.type == "MESH" and o.name.startswith(pre) and o.data.materials:
            mats.setdefault(o.name[len(pre):], o.data.materials[0])
# cut the stair well through the floor 2 ceiling panel (edited inside its own mesh, so re-runs find nothing to cut)
def cut_ceiling(name, hx0, hx1, hy0, hy1):
    o = bpy.data.objects.get(name)
    if not o: return
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set()
    for v in list(bm.verts):
        if not v.is_valid or v in seen: continue
        isl, stack = [], [v]; seen.add(v)
        while stack:
            a = stack.pop(); isl.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen: seen.add(b); stack.append(b)
        x0, x1 = min(a.co.x for a in isl), max(a.co.x for a in isl)
        y0, y1 = min(a.co.y for a in isl), max(a.co.y for a in isl)
        z0, z1 = min(a.co.z for a in isl), max(a.co.z for a in isl)
        if x0 < hx0 and x1 > hx1 and y0 < hy0 and y1 > hy1 and 11.9 < z0 and z1 < 12.3:
            bmesh.ops.delete(bm, geom=isl, context="VERTS")
            for a0, a1, b0, b1 in ((x0, hx0, y0, y1), (hx1, x1, y0, y1), (hx0, hx1, y0, hy0), (hx0, hx1, hy1, y1)):
                bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(((a0+a1)/2, (b0+b1)/2, (z0+z1)/2)) @ Matrix.Diagonal((a1-a0, b1-b0, z1-z0, 1.0)))
            print("cut", name)
    bm.to_mesh(o.data); bm.free()
cut_ceiling("PMU2_Int_Slabs_plaster", -31.6, -29.9, 15.2, 22.4)
B = pmu.Builder(col, root, mats)
g = "Int_WestTower"
X0, X1, Y0, Y1 = -39.91, -25.44, 13.94, 24.61
F, C = pmu.Z_ROOF, 15.30
SX0, SX1, SY0, SY1 = -31.6, -29.9, 15.2, 22.4  # stair well
# floor (the roof membrane already covers x > -29.74)
for x0, x1, y0, y1 in ((X0, SX0, Y0, Y1), (SX0, SX1, Y0, SY0), (SX0, SX1, SY1, Y1), (SX1, -29.74, Y0, Y1)):
    B.box(g, "wood_floor", x0, x1, y0, y1, F - 0.2, F + 0.005)
B.box(g, "wood_floor", -29.74, X1, Y0, Y1, F, F + 0.012)
B.box(g, "plaster", X0, X1, Y0, Y1, C, C + 0.06)
B.box(g, "plaster", X1 - 0.06, X1, Y0, Y1, F, C)
pmu.add_stair_flight(B, g, SX0, SX1, SY0, SY1, pmu.Z_F2, F, steps=24, tread_mat="oak")
for x in (SX0 - 0.05, SX1 + 0.05):  # well guard
    B.box(g, "iron", x - 0.03, x + 0.03, SY0, SY1 - 1.1, F + 0.95, F + 1.0)
    for i in range(7):
        y = SY0 + i * (SY1 - SY0 - 1.1) / 6
        B.box(g, "iron", x - 0.02, x + 0.02, y - 0.02, y + 0.02, F, F + 0.95)
def chair(x, y, facing):
    pmu.add_sculpted_chair(B, g, x, y, F, angle=facing, chair_mat="walnut", cushion_mat="leather")
def station(x, y, k):  # one position on the north-wall bench; operator sits to the south
    z = F + 0.78
    B.box(g, "iron", x - 0.28, x + 0.28, y + 0.0, y + 0.05, z + 0.12, z + 0.48)
    B.box(g, "glass", x - 0.26, x + 0.26, y - 0.012, y + 0.0, z + 0.14, z + 0.46)
    B.box(g, "iron", x - 0.04, x + 0.04, y + 0.0, y + 0.04, z, z + 0.14)
    B.box(g, "iron", x - 0.22, x + 0.22, y - 0.35, y - 0.17, z, z + 0.035)  # keyboard
    rx = x + (0.55 if k % 2 else -0.55)
    B.box(g, "steel", rx - 0.2, rx + 0.2, y - 0.18, y + 0.1, z, z + 0.14)
    B.box(g, "menu_glow", rx - 0.12, rx + 0.06, y - 0.192, y - 0.18, z + 0.05, z + 0.11)
    B.cylinder(g, "iron", rx + 0.12, y - 0.19, z + 0.06, z + 0.09, 0.03, segs=10)
# north-wall operating benches with shelf riser
bx0, bx1 = -39.5, -32.2
B.box(g, "walnut", bx0, bx1, Y1 - 0.85, Y1 - 0.02, F + 0.72, F + 0.78)
for x in (bx0 + 0.08, bx0 + 2.45, bx0 + 4.85, bx1 - 0.08):
    for y in (Y1 - 0.78, Y1 - 0.1):
        B.box(g, "walnut", x - 0.05, x + 0.05, y - 0.05, y + 0.05, F, F + 0.72)
B.box(g, "steel", bx0, bx1, Y1 - 0.32, Y1 - 0.02, F + 1.32, F + 1.36)
for i in range(5):
    x = bx0 + 0.05 + i * (bx1 - bx0 - 0.1) / 4
    B.box(g, "steel", x - 0.025, x + 0.025, Y1 - 0.3, Y1 - 0.05, F + 0.78, F + 1.32)
for k, x in enumerate((-38.5, -36.5, -34.5, -32.9)):
    station(x, Y1 - 0.45, k); chair(x, Y1 - 1.25, 0.0)
    B.box(g, "iron", x - 0.25, x + 0.15, Y1 - 0.28, Y1 - 0.06, F + 1.36, F + 1.52)
# south wall: workbench, cork board, maps, QSL cards
B.box(g, "oak", -39.3, -35.6, Y0 + 0.02, Y0 + 0.75, F + 0.84, F + 0.9)
for x in (-39.2, -35.7):
    B.box(g, "iron", x - 0.04, x + 0.04, Y0 + 0.1, Y0 + 0.68, F, F + 0.84)
for x in (-38.6, -37.4, -36.3):
    B.box(g, "steel", x - 0.25, x + 0.25, Y0 + 0.15, Y0 + 0.5, F + 0.9, F + 1.12)
B.box(g, "oak", -39.2, -37.2, Y0 + 0.01, Y0 + 0.04, F + 1.35, F + 2.35)
B.box(g, "model_green" if "model_green" in mats else "fabric_navy", -39.12, -37.28, Y0 + 0.04, Y0 + 0.05, F + 1.42, F + 2.28)
for x in (-36.5, -35.5, -34.5):
    B.box(g, "linen", x - 0.38, x + 0.38, Y0 + 0.01, Y0 + 0.02, F + 1.45, F + 2.15)
for i in range(9):
    for j in range(4):
        x, z = -33.9 + i * 0.22, F + 1.35 + j * 0.24
        B.box(g, "linen", x, x + 0.17, Y0 + 0.01, Y0 + 0.018, z, z + 0.17)
# antenna switch panel and clock on the north wall
B.box(g, "iron", -35.9, -35.1, Y1 - 0.12, Y1 - 0.01, F + 1.75, F + 2.55)
for i in range(4):
    for j in range(3):
        B.box(g, "bronze", -35.8 + i * 0.18, -35.74 + i * 0.18, Y1 - 0.14, Y1 - 0.12, F + 1.9 + j * 0.2, F + 1.96 + j * 0.2)
for a in range(20):
    t = a * math.tau / 20
    cx, cz = -37.2 + 0.2 * math.cos(t), F + 2.25 + 0.2 * math.sin(t)
    B.box(g, "iron", cx - 0.035, cx + 0.035, Y1 - 0.05, Y1 - 0.01, cz - 0.035, cz + 0.035)
B.box(g, "linen", -37.35, -37.05, Y1 - 0.03, Y1 - 0.01, F + 2.1, F + 2.4)
# lounge corner and equipment rack on the east side
pmu.add_sculpted_sofa(B, g, -27.4, 14.6, F + 0.012, length=2.2, facing="N", mat="leather")
pmu.add_sculpted_sofa(B, g, -26.1, 17.8, F + 0.012, length=1.8, facing="W", mat="fabric_navy")
B.box(g, "walnut", -28.1, -26.9, 16.2, 17.0, F + 0.4, F + 0.45)
B.box(g, "iron", -26.3, -25.6, 23.4, 24.2, F, F + 1.9)
for i in range(6):
    B.box(g, "steel", -26.33, -26.3, 23.45, 24.15, F + 0.15 + i * 0.28, F + 0.36 + i * 0.28)
for x in (-36.5, -29.0):  # ceiling fluorescent panels
    B.box(g, "lamp_warm", x - 0.6, x + 0.6, 19.1, 19.45, C - 0.02, C)
B.finalize()
pmu.add_3d_text_mesh(col, root, "PMU2_Text_WestTower_370", "370  W9YB", (-25.51, 19.3, F + 2.2),
                     (math.pi / 2, 0, -math.pi / 2), 0.35, 0.012, mats["bronze"])
for i, x in enumerate((-36.5, -29.0)):
    d = bpy.data.lights.new("PMU2_Lt_F3_Room370_%d" % i, "AREA"); d.energy = 120.0; d.color = (1.0, 0.94, 0.84); d.shape = "SQUARE"; d.size = 1.6
    o = bpy.data.objects.new(d.name, d); col.objects.link(o); o.parent = root; o.location = (x, 19.3, C - 0.08)
    o.visible_camera = False; o.visible_glossy = False
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print("saved", bpy.data.filepath)
