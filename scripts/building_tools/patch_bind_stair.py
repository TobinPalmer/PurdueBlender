"""Bindley: model the east curved tower as stair 1S03/2S03 (per floor plans), not two conference rooms.
usage: python patch_bind_stair.py in.blend out.blend builder.py"""
import sys, math, importlib.util
import bpy, bmesh
src, dst, builder = sys.argv[-3:]
spec = importlib.util.spec_from_file_location("b2", builder); b2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(b2)
bpy.ops.wm.open_mainfile(filepath=src, load_ui=False)
b2.MATS = bpy.data.materials
O = {n: bpy.data.objects[n] for n in ("BIND_InteriorFurnishings", "BIND_InteriorStructure", "BIND_Glazing")}

def islands(bm):
    seen = set()
    for v in bm.verts:
        if v in seen: continue
        st, part = [v], []; seen.add(v)
        while st:
            a = st.pop(); part.append(a)
            for e in a.link_edges:
                c = e.other_vert(a)
                if c not in seen: seen.add(c); st.append(c)
        yield part

def delete(name, test):
    o = O[name]; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    dead, n = [], 0
    for p in islands(bm):
        lo = [min(v.co[i] for v in p) for i in range(3)]; hi = [max(v.co[i] for v in p) for i in range(3)]
        if test(lo, hi): dead += p; n += 1
    bmesh.ops.delete(bm, geom=dead, context="VERTS"); bm.to_mesh(o.data); bm.free()
    print("removed", n, "from", name); return n

near = lambda a, b: abs(a - b) < 0.03
# 1. conference table, chairs and wall screen on both floors
delete("BIND_InteriorFurnishings", lambda lo, hi: lo[0] > 9.55 and hi[0] < 19.9 and lo[1] > -12.4 and hi[1] < -4.6
       and ((lo[2] > 0.44 and hi[2] < 4.3) or (lo[2] > 4.84 and hi[2] < 9.0)))
# 2. second-floor slab (to cut the stair opening) and conference carpet on both floors
assert delete("BIND_InteriorStructure", lambda lo, hi: near(lo[2], 4.35) and near(hi[2], 4.85) and (near(lo[0], 16.08) or near(hi[0], 16.06)) and lo[1] < -12.0) == 2
assert delete("BIND_InteriorStructure", lambda lo, hi: near(lo[0], 10.3) and near(hi[0], 16.15) and hi[2] - lo[2] < 0.02) == 2

root = O["BIND_InteriorStructure"].parent
coll = bpy.data.collections.new("tmp"); bpy.context.scene.collection.children.link(coll)
S, F, G = b2.MeshGroup("S"), b2.MeshGroup("F"), b2.MeshGroup("G")
Z1, Z2, ZC = b2.Z_1_FLR, b2.Z_2_FLR, b2.Z_1_CLG
fm = {"U": "BIND_Terrazzo", "D": "BIND_CeilingTile"}
OX0, OY0, OY1 = 15.20, -11.35, -5.70          # stair opening
S.add_box(5.68, OX0, -12.56, -1.61, ZC, Z2, "BIND_Drywall", fm)
S.add_box(OX0, 16.06, OY1, -1.61, ZC, Z2, "BIND_Drywall", fm)
S.add_box(OX0, 16.06, -12.56, OY0, ZC, Z2, "BIND_Drywall", fm)
T = 0.36
rx, ry, cy = 3.84 - T - 0.16, 4.32 - T - 0.16, -8.48
def cap(y_edge, north):
    x = 16.21 + rx * math.sqrt(1 - ((y_edge - cy) / ry) ** 2)
    a = math.asin((y_edge - cy) / ry)
    if north:
        pts = [(16.08, y_edge), (x, y_edge)] + [(16.21 + rx*math.cos(t), cy + ry*math.sin(t)) for t in [a + (math.pi/2 - a)*i/6 for i in range(1, 7)]] + [(16.08, cy + ry)]
    else:
        pts = [(16.08, cy - ry), (16.21, cy - ry)] + [(16.21 + rx*math.cos(t), cy + ry*math.sin(t)) for t in [-math.pi/2 + (a + math.pi/2)*i/6 for i in range(1, 7)]] + [(16.08, y_edge)]
    S.add_prism(pts, ZC, Z2, "BIND_Drywall", top_mat="BIND_Terrazzo", bot_mat="BIND_CeilingTile")
    return x
xn, xs = cap(OY1, True), cap(OY0, False)
for z in (Z1, Z2):                           # terrazzo in place of the carpet
    if z == Z1:
        S.add_box(10.3, 16.15, -12.4, -4.55, z, z + 0.01, "BIND_Terrazzo")
    else:
        for bx in ((10.3, OX0, -12.4, -4.55), (OX0, 16.15, OY1, -4.55), (OX0, 16.15, -12.4, OY0)):
            S.add_box(*bx, z, z + 0.01, "BIND_Terrazzo")
# 3. two-run switchback stair, 1F to 2F
mid = Z1 + (Z2 - Z1) / 2
b2.add_steel_stair_flight(F, G, 15.25, 16.60, -10.00, -5.90, Z1, mid, run_axis="Y", run_dir=-1, n_steps=13)
F.add_box(15.25, 18.30, OY0, -10.005, mid - 0.22, mid, "BIND_WhiteSteel", {"U": "BIND_Terrazzo"})
b2.add_steel_stair_flight(F, G, 16.95, 18.30, -10.00, OY1, mid, Z2, run_axis="Y", run_dir=+1, n_steps=13)
b2.add_glass_guardrail(F, G, "X", OY0 + 0.05, 15.30, 18.25, mid)          # landing edge
for px in (15.5, 18.05):
    F.add_box(px - 0.05, px + 0.05, -11.00, -10.90, Z1, mid - 0.22, "BIND_WhiteSteel")
# 4. guards round the second-floor opening
b2.add_glass_guardrail(F, G, "Y", OX0 - 0.05, OY0, OY1, Z2 + 0.01)
b2.add_glass_guardrail(F, G, "X", OY0 - 0.05, OX0, xs - 0.05, Z2 + 0.01)
b2.add_glass_guardrail(F, G, "X", OY1 + 0.05, OX0, 16.90, Z2 + 0.01)
b2.add_glass_guardrail(F, G, "X", OY1 + 0.05, 18.35, xn - 0.05, Z2 + 0.01)

for grp, target in ((S, "BIND_InteriorStructure"), (F, "BIND_InteriorFurnishings"), (G, "BIND_Glazing")):
    tmp = grp.finalize(coll, root); t = O[target]
    bpy.ops.object.select_all(action="DESELECT")
    tmp.select_set(True); t.select_set(True); bpy.context.view_layer.objects.active = t
    bpy.ops.object.join()
bpy.data.collections.remove(coll)
bpy.ops.wm.save_as_mainfile(filepath=dst, copy=True, compress=True)
print("saved", dst)
