#!/usr/bin/env python3
"""Hovde Hall interior from the floor sheets (basement, ground, floors 1-3). Exterior objects are not touched.

Walls are the paired wall lines of the vector sheets in references/, stored in data/plan_walls.json
(ground-sheet pixel frame; registration is the control points of research/room_numbers/hovde_hall.json).
Replaces the invented interior (imperial stair, mirrored corridor layout, period rooms). Safe to re-run.
Usage: blender -b modular/buildings/hovde_hall.blend -P modular/buildings/build_hovde_hall_plan_interior.py
"""
import os, json, math, bpy
here = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(here, "../../research/second_pass/buildings/hovde_hall/data/plan_walls.json")))
R = json.load(open(os.path.join(here, "../../research/room_numbers/hovde_hall.json")))
col = bpy.data.collections["Asset_hovde_hall"]; root = bpy.data.objects["AssetRoot_hovde_hall"]
OLD = ("Interior_Walls", "Interior_Doors", "Interior_Stairs", "Grand_Stair", "Stair_Balustrades", "Stair_Railings",
       "Meeting_Set", "Storage_", "Workstation_", "Radiators", "Presidents_Office", "Pres_Ceiling", "Trustees_Room",
       "Wood_Panelling", "Lobby_Cornice", "Portrait", "Service_Fittings", "Floor_Slabs", "Ceiling_Light_Panels", "PlanInt")
for o in list(col.objects):
    n = o.name
    if (n.startswith("HOVD2_") and any(k in n for k in OLD)) or n.startswith("HOVD2_PlanInt"):
        bpy.data.objects.remove(o, do_unlink=True)
# the old layout's period-room fittings (all interior, some unparented) and its lamps
for o in list(bpy.data.objects):
    if (o.name.startswith("HOVD_") and o.name != "HOVD_Root") or o.name.startswith(("HOVD2_Lamp_", "Photographic revision 6")):
        bpy.data.objects.remove(o, do_unlink=True)

# ---- registration: px -> model (metres)
def _fit():
    (p0, q0, X0, Y0), (p1, q1, X1, Y1), (p2, q2, X2, Y2) = R["floors"][0]["control"][:3]
    ax, ay = (X2 - X0) / (p2 - p0), (Y2 - Y0) / (p2 - p0)  # along the sheet x axis
    bx, by = (X1 - X0) / (q1 - q0), (Y1 - Y0) / (q1 - q0)  # along the sheet y axis
    return lambda px, py: (X0 + ax * (px - p0) + bx * (py - q0), Y0 + ay * (px - p0) + by * (py - q0))
T = _fit()
geo = {}
def box(mat, px0, py0, px1, py1, z0, z1):
    """axis-aligned in the sheet, rotated into the model"""
    P = [T(px0, py0), T(px1, py0), T(px1, py1), T(px0, py1)]
    if sum(P[i][0] * P[(i + 1) % 4][1] - P[(i + 1) % 4][0] * P[i][1] for i in range(4)) < 0: P = P[::-1]
    V, F = geo.setdefault(mat, ([], [])); b = len(V)
    V += [(x, y, z0) for x, y in P] + [(x, y, z1) for x, y in P]
    F += [(b + 3, b + 2, b + 1, b), (b + 4, b + 5, b + 6, b + 7)]
    F += [(b + i, b + (i + 1) % 4, b + 4 + (i + 1) % 4, b + 4 + i) for i in range(4)]
PPM = 14.7
LEVEL = {"B": -3.6, "G": 0.02, "1": 3.99, "2": 7.97, "3": 11.6}
TOP = {"B": -0.25, "G": 3.69, "1": 7.67, "2": 11.3, "3": 13.75}
STAIR = {k: tuple(v) for k, v in D["stairs"].items()}
EL = D["elevator"]; BS02 = (544, 361, 606, 383)
WALL, FLOOR, CEIL = "HOVD2_Plaster_Wall", "HOVD2_Floor_Linoleum_Tile", "HOVD2_Ceiling_Plaster"
for key, rects in D["floors"].items():
    for x0, y0, x1, y1 in rects:
        # keep long wall lines inside the shell
        lo, hi = (290, 562) if 325 < (x0 + x1) / 2 < 1005 else (276, 574)
        x0, y0, x1, y1 = max(x0, 154), max(y0, lo), min(x1, 1176), min(y1, hi)
        if x1 <= x0 or y1 <= y0: continue
        box(WALL, x0, y0, x1, y1, LEVEL[key], TOP[key])

# ---- slabs with real stair and lift openings
FOOT = [(154, 276, 325, 574), (325, 290, 1005, 562), (1005, 276, 1176, 574)]
def slab(mat, z0, z1, holes):
    for fx0, fy0, fx1, fy1 in FOOT:
        xs = sorted({fx0, fx1} | {v for h in holes for v in (h[0], h[2]) if fx0 < v < fx1})
        ys = sorted({fy0, fy1} | {v for h in holes for v in (h[1], h[3]) if fy0 < v < fy1})
        for a, b in zip(xs, xs[1:]):
            for c, d in zip(ys, ys[1:]):
                if not any(h[0] <= (a + b) / 2 <= h[2] and h[1] <= (c + d) / 2 <= h[3] for h in holes):
                    box(mat, a, c, b, d, z0, z1)
slab("HOVD2_Terrazzo_Corridor", -3.85, -3.6, [])
slab("HOVD2_Terrazzo_Corridor", -0.25, 0.02, [STAIR["S01"], BS02, EL])
for z0, z1 in ((3.69, 3.99), (7.67, 7.97), (11.3, 11.6)):
    slab(FLOOR, z0, z1, [STAIR["S01"], STAIR["S02"], STAIR["S03"], EL])
slab(CEIL, 13.75, 13.95, [])
# basement perimeter
for a, b, c, d in ((154, 276, 325, 282), (154, 568, 325, 574), (154, 276, 160, 574), (325, 290, 1005, 296), (325, 556, 1005, 562),
                   (325, 276, 331, 296), (325, 556, 331, 574), (999, 276, 1005, 296), (999, 556, 1005, 574),
                   (1005, 276, 1176, 282), (1005, 568, 1176, 574), (1170, 276, 1176, 574)):
    box("HOVD2_Limestone_Smooth", a, b, c, d, -3.6, -0.25)

# ---- stairs
ST = "HOVD2_Stair_Limestone"; RAIL = "HOVD2_Metal_Dark"
def flight_x(px_lo, px_hi, py0, py1, z0, z1, n=22):  # climbs from px_lo toward px_hi
    for i in range(n):
        a, b = px_lo + (px_hi - px_lo) * i / n, px_lo + (px_hi - px_lo) * (i + 1) / n
        top = z0 + (z1 - z0) * (i + 1) / n
        box(ST, min(a, b), py0, max(a, b), py1, top - 0.32, top)
        for y in (py0, py1 - 0.8):
            box(RAIL, (a + b) / 2 - 0.4, y, (a + b) / 2 + 0.4, y + 0.8, top, top + 0.92)
            box(RAIL, min(a, b), y, max(a, b), y + 0.8, top + 0.9, top + 0.96)
def switchback(rect, z0, z1, n=11):
    x0, y0, x1, y1 = rect; mid = (x0 + x1) / 2; run0, run1 = y0 + 14, y1 - 14
    zm = (z0 + z1) / 2
    for i in range(n):
        h = (zm - z0) * (i + 1) / n
        box(ST, x0 + 1, run1 - (run1 - run0) * (i + 1) / n, mid - 1, run1 - (run1 - run0) * i / n, z0 + h - 0.3, z0 + h)
        box(ST, mid + 1, run0 + (run1 - run0) * i / n, x1 - 1, run0 + (run1 - run0) * (i + 1) / n, zm + h - 0.3, zm + h)
    box(ST, x0 + 1, y0 + 1, x1 - 1, run0, zm - 0.25, zm)
    box(RAIL, mid - 0.5, run0, mid + 0.5, run1, zm - 0.2, zm + 0.9)
order = ["B", "G", "1", "2", "3"]
for lo, hi in zip(order, order[1:]):
    switchback(STAIR["S01"], LEVEL[lo] + (0.02 if lo == "G" else 0), LEVEL[hi])
for lo, hi in zip(order[1:], order[2:]):
    x0, y0, x1, y1 = STAIR["S02"]; flight_x(x0, x1, y0 + 1, y1 - 1, LEVEL[lo], LEVEL[hi])
    x0, y0, x1, y1 = STAIR["S03"]; flight_x(x1, x0, y0 + 1, y1 - 1, LEVEL[lo], LEVEL[hi])
flight_x(BS02[0], BS02[2], BS02[1] + 1, BS02[3] - 1, LEVEL["B"], 0.02, 20)
# ---- lift shaft E01
ex0, ey0, ex1, ey1 = EL
for key in order:
    z0, z1 = LEVEL[key], TOP[key]
    for a, b, c, d in ((ex0 - 2, ey0, ex0, ey1), (ex1, ey0, ex1 + 2, ey1), (ex0 - 2, ey1, ex1 + 2, ey1 + 2)):
        box(WALL, a, b, c, d, z0, z1)
    box("HOVD2_Stainless_Steel", ex0, ey0, (ex0 + ex1) / 2 - 0.3, ey0 + 1.2, z0, z0 + 2.2)
    box("HOVD2_Stainless_Steel", (ex0 + ex1) / 2 + 0.3, ey0, ex1, ey0 + 1.2, z0, z0 + 2.2)
    box(WALL, ex0, ey0, ex1, ey0 + 2, z0 + 2.2, z1)

# ---- restroom fixtures and plain desks at the room positions on the sheets
TOILETS = {"001", "069", "126", "127", "219", "221", "208", "325A", "327A"}
NOFURN = ("H", "S0", "E0")
for fl in R["floors"]:
    z = fl["z"]; z = {"G": 0.02, "1": 3.99, "2": 7.97, "3": 11.6}.get(fl["name"], z)
    for num, px, py in fl["rooms"]:
        if num in TOILETS:
            box("HOVD2_Porcelain_White", px - 9, py - 6, px - 3, py + 2, z, z + 0.42)
            box("HOVD2_Porcelain_White", px - 9, py - 9, px - 3, py - 6, z, z + 0.82)
            box("HOVD2_Porcelain_White", px + 3, py - 5, px + 10, py + 1, z + 0.78, z + 0.9)
        elif not any(k in num for k in NOFURN) and not any(s[0] - 8 < px < s[2] + 8 and s[1] - 8 < py < s[3] + 8 for s in list(STAIR.values()) + [EL]):
            box("HOVD2_Wood_Oak_Furniture", px - 11, py + 6, px + 11, py + 17, z + 0.72, z + 0.77)
            for lx in (px - 10, px + 9):
                box("HOVD2_Metal_Dark", lx, py + 7, lx + 1, py + 16, z, z + 0.72)
            box("HOVD2_Chair_Fabric", px - 3.5, py + 20, px + 3.5, py + 27, z + 0.42, z + 0.5)
            box("HOVD2_Chair_Fabric", px - 3.5, py + 26, px + 3.5, py + 27.5, z + 0.5, z + 0.95)
            box("HOVD2_Metal_Dark", px - 0.6, py + 23, px + 0.6, py + 24.2, z, z + 0.42)

for m, (V, F) in geo.items():
    me = bpy.data.meshes.new("HOVD2_PlanInt_" + m[6:]); me.from_pydata(V, [], F); me.update()
    me.materials.append(bpy.data.materials[m])
    o = bpy.data.objects.new(me.name, me); col.objects.link(o); o.parent = root
# ---- lights
for key in order:
    z = TOP[key] - 0.15
    for i, px in enumerate(range(230, 1150, 150)):
        for j, py in enumerate((330, 435, 525)):
            d = bpy.data.lights.new("HOVD2_PlanInt_L", "AREA"); d.energy = 90.0; d.size = 1.2; d.color = (1.0, 0.93, 0.82)
            o = bpy.data.objects.new("HOVD2_PlanInt_Light_%s_%d_%d" % (key, i, j), d); col.objects.link(o); o.parent = root
            x, y = T(px, py); o.location = (x, y, z); o.visible_camera = False
bpy.data.orphans_purge()
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print("saved", len(geo), "meshes")
