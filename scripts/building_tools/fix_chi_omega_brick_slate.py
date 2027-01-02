"""Chi Omega (402 Waldron): match brick and slate colour to the street photos in
audit/chi_omega_a9eb08d/second_pass/sources (sv_02, sv_08).
Run: blender -b modular/buildings/chi_omega_a9eb08d.blend -P scripts/building_tools/fix_chi_omega_brick_slate.py"""
import bpy

def set_colours(name, colour1, colour2, viewport):
    mat = bpy.data.materials[name]
    tex = next(n for n in mat.node_tree.nodes if n.type == 'TEX_BRICK')
    tex.inputs['Color1'].default_value = (*colour1, 1)
    tex.inputs['Color2'].default_value = (*colour2, 1)
    mat.diffuse_color = (*viewport, 1)
    bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    if not bsdf.inputs['Base Color'].is_linked:
        bsdf.inputs['Base Color'].default_value = (*viewport, 1)

set_colours('CO_Brick', (0.072, 0.036, 0.027), (0.14, 0.068, 0.048), (0.11, 0.055, 0.040))
set_colours('CO_SlateRoof', (0.19, 0.20, 0.23), (0.29, 0.30, 0.33), (0.235, 0.245, 0.275))
bpy.ops.wm.save_mainfile(compress=True)
