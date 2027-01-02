#!/usr/bin/env python3
"""Mathematical Sciences lower floors, walls traced from the floor sheets in references/ (data/plan_walls.json).

Floor heights are estimates (no section drawing). Adds MATH_LL_* objects to the saved library; exterior meshes
untouched. Safe to re-run.
Usage: blender -b modular/buildings/math_sciences.blend -P modular/buildings/build_math_sciences_plan_lower.py
"""
import os, json, math, bpy, bmesh
from mathutils import Matrix
here = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(here, "../../research/second_pass/buildings/math_sciences/data/plan_walls.json")))
PFX = "MATH_LL_"
col = bpy.data.collections.get("Asset_math_sciences") or bpy.context.scene.collection
root = bpy.data.objects.get("AssetRoot_math_sciences")
for o in list(bpy.data.objects):
    if o.name.startswith(PFX): bpy.data.objects.remove(o, do_unlink=True)
R = Matrix.Rotation(math.radians(D["rot"]), 4, "Z")
geo = {}
def box(g, x0, x1, y0, y1, z0, z1):
    V, F = geo.setdefault(g, ([], [])); b = len(V)
    P = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    V += [tuple(R @ Matrix.Translation(p).translation) for p in P]
    F += [(b+3, b+2, b+1, b), (b+4, b+5, b+6, b+7)] + [(b+i, b+(i+1)%4, b+4+(i+1)%4, b+4+i) for i in range(4)]
def tiles(g, rects, z0, z1, cut=()):
    xs = sorted({v for r in rects for v in r[:2]} | {v for h in cut for v in h[:2]})
    ys = sorted({v for r in rects for v in r[2:]} | {v for h in cut for v in h[2:]})
    inside = lambda rs, x, y: any(r[0] < x < r[1] and r[2] < y < r[3] for r in rs)
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            m = ((a + b) / 2, (c + d) / 2)
            if inside(rects, *m) and not inside(cut, *m): box(g, a, b, c, d, z0, z1)
def switchback(r, z0, z1, n=10):
    x0, x1, y0, y1 = r[0] + 0.15, r[1] - 0.15, r[2] + 0.15, r[3] - 0.15
    along_y = (y1 - y0) >= (x1 - x0)
    u0, u1, v0, v1 = (y0, y1, x0, x1) if along_y else (x0, x1, y0, y1)
    def b(a0, a1, b0, b1, za, zb, g="stair"):
        if along_y: box(g, b0, b1, a0, a1, za, zb)
        else: box(g, a0, a1, b0, b1, za, zb)
    land = min(0.9, (u1 - u0) * 0.22); a, c = u0 + land, u1 - land; vm = (v0 + v1) / 2; zm = (z0 + z1) / 2
    for i in range(n):
        h = (zm - z0) * (i + 1) / n
        b(a + (c - a) * i / n, a + (c - a) * (i + 1) / n, v0, vm - 0.04, z0 + h - 0.22, z0 + h)
        b(c - (c - a) * (i + 1) / n, c - (c - a) * i / n, vm + 0.04, v1, zm + h - 0.22, zm + h)
    b(c, u1, v0, v1, zm - 0.18, zm); b(u0, a, v0, v1, z1 - 0.18, z1)
    b(a, c, vm - 0.03, vm + 0.03, zm - 0.1, zm + 0.95, "rail")
def fixtures(rooms, z0):
    for x0, x1, y0, y1 in rooms:  # toilets along one long side, sinks along the other
        along_y = (y1 - y0) >= (x1 - x0); L = (y1 - y0) if along_y else (x1 - x0)
        for k in range(max(1, int(L / 1.1))):
            u = 0.6 + k * 1.1
            if along_y:
                box("fixture", x1 - 0.8, x1 - 0.25, y0 + u - 0.2, y0 + u + 0.2, z0, z0 + 0.42)
                box("fixture", x1 - 0.25, x1 - 0.1, y0 + u - 0.22, y0 + u + 0.22, z0 + 0.35, z0 + 0.85)
                box("rail", x1 - 1.4, x1 - 0.1, y0 + u + 0.5, y0 + u + 0.54, z0 + 0.25, z0 + 1.9)
                box("fixture", x0 + 0.1, x0 + 0.55, y0 + u - 0.25, y0 + u + 0.25, z0 + 0.72, z0 + 0.86)
            else:
                box("fixture", x0 + u - 0.2, x0 + u + 0.2, y1 - 0.8, y1 - 0.25, z0, z0 + 0.42)
                box("fixture", x0 + u - 0.22, x0 + u + 0.22, y1 - 0.25, y1 - 0.1, z0 + 0.35, z0 + 0.85)
                box("rail", x0 + u + 0.5, x0 + u + 0.54, y1 - 1.4, y1 - 0.1, z0 + 0.25, z0 + 1.9)
                box("fixture", x0 + u - 0.25, x0 + u + 0.25, y0 + 0.1, y0 + 0.55, z0 + 0.72, z0 + 0.86)
floors = D["floors"]
for i, f in enumerate(floors):
    z0, z1 = f["z0"], f["z1"]
    for w in f["walls"]: box("wall", *w, z0, z1)
    for ax, ay, bx, by in f.get("diag", []):
        L = math.hypot(bx - ax, by - ay); nx_, ny_ = -(by - ay) / L * 0.12, (bx - ax) / L * 0.12
        V, F = geo.setdefault("wall", ([], [])); b = len(V)
        V += [(x, y, z) for z in (z0, z1) for x, y in ((ax - nx_, ay - ny_), (bx - nx_, by - ny_), (bx + nx_, by + ny_), (ax + nx_, ay + ny_))]
        F += [(b+3, b+2, b+1, b), (b+4, b+5, b+6, b+7)] + [(b+i, b+(i+1)%4, b+4+(i+1)%4, b+4+i) for i in range(4)]
    tiles("floor", f["foot"], z0 - 0.2, z0, cut=floors[i - 1]["stairs"] if i else ())
    up = floors[i + 1]["z0"] if i + 1 < len(floors) else D["top"]
    for s in f["stairs"]: switchback(s, z0, up)
    fixtures(f["wc"], z0)
# restroom cores added on existing upper floors
for f in D.get("extra", []):
    for w in f["walls"]: box("wall", *w, f["z0"], f["z1"])
    fixtures(f["wc"], f["z0"])
# openings above the top stair flights in the existing ground / floor 1 slabs (re-running finds nothing left to cut)
slab = bpy.data.objects.get("MATH_SP_Ground_Floor_Terrazzo")
if slab:
    mw = slab.matrix_world; inv = mw.inverted()
    for hx0, hx1, hy0, hy1 in floors[-1]["stairs"]:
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
            if z1 - z0 > 0.5 or z0 < -0.3 or z0 > D["top"] + 0.05 or not isl[0].link_faces: continue
            ox0, ox1, oy0, oy1 = max(x0, hx0), min(x1, hx1), max(y0, hy0), min(y1, hy1)
            if ox1 - ox0 > 0.05 and oy1 - oy0 > 0.05:
                kill += isl; mi = isl[0].link_faces[0].material_index
                for a0, a1, b0, b1 in ((x0, ox0, y0, y1), (ox1, x1, y0, y1), (ox0, ox1, y0, oy0), (ox0, ox1, oy1, y1)):
                    if a1 - a0 > 0.01 and b1 - b0 > 0.01: add.append((a0, a1, b0, b1, z0, z1, mi))
        bmesh.ops.delete(bm, geom=kill, context="VERTS")
        for a0, a1, b0, b1, z0, z1, mi in add:
            res = bmesh.ops.create_cube(bm, size=1.0, matrix=inv @ Matrix.Translation(((a0+a1)/2, (b0+b1)/2, (z0+z1)/2)) @ Matrix.Diagonal((a1-a0, b1-b0, max(z1-z0, 0.001), 1.0)))
            for fc in {fc for v in res["verts"] for fc in v.link_faces}: fc.material_index = mi
        bm.to_mesh(slab.data); bm.free()
        if kill: print("cut slab")
def mat(name, color):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name); m.diffuse_color = color; m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = color
    return m
M = {"wall": mat(PFX + "wall", (0.75, 0.72, 0.65, 1)), "floor": mat(PFX + "floor", (0.32, 0.29, 0.25, 1)), "stair": mat(PFX + "stair", (0.45, 0.43, 0.4, 1)),
     "rail": mat(PFX + "metal", (0.07, 0.07, 0.08, 1)), "fixture": mat(PFX + "porcelain", (0.9, 0.9, 0.88, 1))}
for g, (V, F) in geo.items():
    me = bpy.data.meshes.new(PFX + g); me.from_pydata(V, [], F); me.update(); me.materials.append(M[g])
    o = bpy.data.objects.new(me.name, me); col.objects.link(o)
    if root: o.parent = root; o.matrix_parent_inverse = root.matrix_world.inverted()
for f in floors:
    for i, r in enumerate(f["foot"]):
        nx, ny = max(1, round((r[1]-r[0]) / 9)), max(1, round((r[3]-r[2]) / 9))
        for a in range(nx):
            for b in range(ny):
                d = bpy.data.lights.new(PFX + "L", "AREA"); d.energy = 90.0; d.size = 1.5; d.color = (1.0, 0.95, 0.86)
                o = bpy.data.objects.new(PFX + "Light", d); col.objects.link(o)
                if root: o.parent = root; o.matrix_parent_inverse = root.matrix_world.inverted()
                o.location = R @ Matrix.Translation((r[0]+(a+0.5)*(r[1]-r[0])/nx, r[2]+(b+0.5)*(r[3]-r[2])/ny, f["z1"] - 0.15)).translation; o.visible_camera = False
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print("saved", bpy.data.filepath, [(f["name"], len(f["walls"])) for f in floors])
