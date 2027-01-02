"""Add the draped coolant hoses seen in G014 photo I07 to the five full-height glass columns.

Run from the repo root (idempotent; re-run after rebuilding the library):
  blender -b modular/buildings/forney_hall_of_chemical_engineering_frny_d94ba3a.blend \
    --python modular/buildings/fix_forney_g014_column_tubing.py
Placement and hose routes are estimates from one photograph, not measurements.
"""
import bpy
from mathutils import Vector

PREFIX = "FRNY_G014_ColumnTubing_"
# column axis (x, y) in library coordinates, taken from the existing glass sections
COLUMNS = [(-39.38, 245.55), (-40.45, 248.55), (-34.35, 249.85), (-36.55, 250.05), (-40.45, 254.85)]

for old in [o for o in bpy.data.objects if o.name.startswith(PREFIX)]:
    bpy.data.objects.remove(old, do_unlink=True)

rig = bpy.data.objects["FRNY_SP_Unit_Ops_Rig"]
mat = bpy.data.materials.get("FRNY_G014_clear_hose") or bpy.data.materials.new("FRNY_G014_clear_hose")
mat.diffuse_color = (0.82, 0.84, 0.78, 1.0)
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = mat.diffuse_color
bsdf.inputs["Roughness"].default_value = 0.35

for i, (x, y) in enumerate(COLUMNS):
    # supply and return: from the condenser down to the lower column, sagging to opposite sides
    for j, (side, top, bottom) in enumerate(((1, 5.75, 1.55), (-1, 5.15, 1.05))):
        curve = bpy.data.curves.new(f"{PREFIX}{i}_{j}", "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = 0.018
        curve.bevel_resolution = 2
        curve.use_fill_caps = True
        spline = curve.splines.new("BEZIER")
        pts = [(x + 0.04 * side, y, top), (x + 0.42 * side, y - 0.18, top - 0.55),
               (x + 0.30 * side, y - 0.30, 2.7), (x + 0.04 * side, y, bottom)]
        spline.bezier_points.add(len(pts) - 1)
        for point, co in zip(spline.bezier_points, pts):
            point.co = Vector(co)
            point.handle_left_type = point.handle_right_type = "AUTO"
        curve.materials.append(mat)
        obj = bpy.data.objects.new(curve.name, curve)
        for collection in rig.users_collection:
            collection.objects.link(obj)

bpy.ops.wm.save_mainfile(compress=True)
print("hoses:", len([o for o in bpy.data.objects if o.name.startswith(PREFIX)]))
