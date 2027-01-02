"""Furnish the walkout-level lounge from the chapter's basement plan.

sources/purduebyx_parking.png shows a round table with four chairs at the NE
end of the lounge, plus sofas on three sides and an angled armchair. The plan
puts the table-tennis tables in the new Recreation Room, not in this lounge.
Run once: blender -b fairway_cooperative_2101b77.blend --python this_file.py
"""
import importlib.util, math
from pathlib import Path
import bpy, bmesh

spec = importlib.util.spec_from_file_location(
    "fch", Path(__file__).with_name("build_fairway_cooperative_2101b77_second_pass.py"))
fch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fch)

furn = bpy.data.objects["FCH_Furniture_L0_Basement"]
root = bpy.data.objects[fch.ROOT_NAME]
coll = bpy.data.collections[fch.COLL_NAME]
assert "lounge_fix" not in furn, "already applied"


class Mats(dict):
    def __missing__(self, key):
        for name in (key, f"FCH_{key}", f"M_{key}", f"FCH_M_{key}"):
            if name in bpy.data.materials:
                return bpy.data.materials[name]
        hits = [m for m in bpy.data.materials if m.name.endswith(key)]
        assert len(hits) == 1, (key, [m.name for m in bpy.data.materials])
        return hits[0]


M = Mats()
Z = fch.Z_F0

# 1. Remove the table-tennis table.
bm = bmesh.new()
bm.from_mesh(furn.data)
to_local = furn.matrix_world
doomed = []
for v in bm.verts:
    d = to_local @ v.co - fch.ORIGIN
    u, w = d.dot(fch.U_AXIS), d.dot(fch.V_AXIS)
    if 11.35 <= u <= 14.25 and 10.95 <= w <= 12.65 and Z - 0.02 <= d.z <= Z + 0.95:
        doomed.append(v)
removed = len(doomed)
bmesh.ops.delete(bm, geom=doomed, context="VERTS")
bm.to_mesh(furn.data)
bm.free()

# 2. Add the plan's furniture.
mb = fch.MeshBuilder("FCH_Lounge_Fix")
tu, tv = 12.20, 13.25
mb.add_cylinder(tu, tv, Z, Z + 0.03, 0.30, 0.28, 24, M["Int_Steel_Painted"])
mb.add_cylinder(tu, tv, Z + 0.03, Z + 0.71, 0.05, 0.05, 12, M["Int_Steel_Painted"])
mb.add_cylinder(tu, tv, Z + 0.71, Z + 0.75, 0.55, 0.55, 32, M["Int_Wood_Maple"])
for ang in (0.0, 0.5, 1.0, 1.5):
    a = ang * math.pi
    fch.add_chair(mb, M, tu + 0.80 * math.cos(a), tv + 0.80 * math.sin(a), Z, a + math.pi, M["Int_Fabric_Navy"])
rug = Z + 0.010
fch.add_sofa(mb, M, 21.25, 9.55, rug, math.pi, width=2.00, fab_mat=M["Int_Leather_Brown"])
fch.add_armchair(mb, M, 17.05, 11.55, rug, -math.pi * 0.25, M["Int_Fabric_Cream"])
new = mb.build(coll, root)
bpy.context.view_layer.update()

with bpy.context.temp_override(active_object=furn, selected_editable_objects=[furn, new]):
    bpy.ops.object.join()
furn["lounge_fix"] = True
print("removed verts", removed, "faces now", len(furn.data.polygons))
bpy.ops.wm.save_mainfile(compress=True)
