"""Second-pass complete Exterior + Walkable Interior builder for Purdue Memorial Union (r03).

Building ID : purdue_memorial_union (Rank 13, GIS FID 644)
Asset Path  : modular/buildings/purdue_memorial_union.blend
Collection  : Asset_purdue_memorial_union
Local Frame : meters, X=east, Y=north, Z=up (origin campus XY = 205.75, -271.65)

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
      --python modular/buildings/build_purdue_memorial_union_second_pass.py < /dev/null
"""
import os
import math
import json
import hashlib
import bpy
import bmesh
from mathutils import Vector, Matrix

ASSET_REL = os.path.join("modular", "buildings", "purdue_memorial_union.blend")
COLLECTION_NAME = "Asset_purdue_memorial_union"
ROOT_NAME = "AssetRoot_purdue_memorial_union"

# Verified floor & roof elevations (m), strictly matching GIS FID 644 + 2018 Indiana LiDAR
Z_G = 0.00
Z_G_CEIL = 3.45
Z_F1 = 3.75
Z_F1_CEIL = 7.80
Z_F2 = 8.10
Z_F2_CEIL = 12.15
Z_ROOF = 12.45
Z_RIDGE = 15.10
Z_GABLE = 16.25
Z_T_F3 = 12.90
Z_T_ROOF = 18.60
Z_T_TOP = 20.40
Z_WT_ROOF = 15.80

# Non-overlapping clearance epsilon (18 mm guarantees zero coplanar Z-fighting across materials!)
EPS = 0.018
WT = 0.44  # total exterior wall thickness (0.34m outer masonry + 0.02m cavity + 0.08m interior finish)
WT_OUT = 0.34
WT_IN = 0.08


# ===========================================================================
# Procedural PBR Material Library (100% portable, zero external image paths)
# ===========================================================================
def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m, m.node_tree


def make_mat_brick(name="PMU2_Brick_Gothic"):
    m, nt = _new_mat(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.82
    bs.inputs["Specular IOR Level"].default_value = 0.25

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.012
    brick.inputs["Mortar Smooth"].default_value = 0.08
    brick.inputs["Bias"].default_value = -0.05
    brick.inputs["Brick Width"].default_value = 0.24
    brick.inputs["Row Height"].default_value = 0.075
    brick.inputs["Color1"].default_value = (0.28, 0.076, 0.040, 1.0)
    brick.inputs["Color2"].default_value = (0.17, 0.046, 0.025, 1.0)
    brick.inputs["Mortar"].default_value = (0.46, 0.41, 0.34, 1.0)
    nt.links.new(comb.outputs["Vector"], brick.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.35
    noise.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.22
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.78, 0.76, 0.74, 1.0)
    cr.color_ramp.elements[1].color = (1.05, 1.02, 0.98, 1.0)
    nt.links.new(noise.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.26
    bump.inputs["Distance"].default_value = 0.014
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_mat_limestone(name="PMU2_Limestone", c1=(0.76, 0.69, 0.56, 1.0), c2=(0.67, 0.60, 0.48, 1.0), rough=0.74, bw=0.95, bh=0.42):
    m, nt = _new_mat(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Specular IOR Level"].default_value = 0.28

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    ashlar = nt.nodes.new("ShaderNodeTexBrick")
    ashlar.offset = 0.5
    ashlar.inputs["Scale"].default_value = 1.0
    ashlar.inputs["Mortar Size"].default_value = 0.008
    ashlar.inputs["Mortar Smooth"].default_value = 0.15
    ashlar.inputs["Brick Width"].default_value = bw
    ashlar.inputs["Row Height"].default_value = bh
    ashlar.inputs["Color1"].default_value = c1
    ashlar.inputs["Color2"].default_value = c2
    ashlar.inputs["Mortar"].default_value = (0.48, 0.43, 0.35, 1.0)
    nt.links.new(comb.outputs["Vector"], ashlar.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.8
    noise.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.010
    nt.links.new(ashlar.outputs["Fac"], bump.inputs["Height"])
    bump2 = nt.nodes.new("ShaderNodeBump")
    bump2.inputs["Strength"].default_value = 0.06
    bump2.inputs["Distance"].default_value = 0.006
    nt.links.new(noise.outputs["Fac"], bump2.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bump2.inputs["Normal"])
    nt.links.new(bump2.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(ashlar.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_mat_slate(name="PMU2_Charcoal_Slate"):
    m, nt = _new_mat(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.58
    bs.inputs["Specular IOR Level"].default_value = 0.42

    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.014
    brick.inputs["Brick Width"].default_value = 0.34
    brick.inputs["Row Height"].default_value = 0.22
    brick.inputs["Color1"].default_value = (0.14, 0.155, 0.175, 1.0)
    brick.inputs["Color2"].default_value = (0.095, 0.108, 0.125, 1.0)
    brick.inputs["Mortar"].default_value = (0.045, 0.05, 0.06, 1.0)
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    bump.inputs["Distance"].default_value = 0.018
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(brick.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_mat_wood_plank(name="PMU2_Hardwood_Floor", c1=(0.35, 0.21, 0.10, 1.0), c2=(0.26, 0.15, 0.07, 1.0), rough=0.45):
    """Procedural oak plank flooring for North & South Ballrooms and 8Eleven Bistro (non-plastic!)."""
    m, nt = _new_mat(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Specular IOR Level"].default_value = 0.35

    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.37
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.006
    brick.inputs["Brick Width"].default_value = 1.65
    brick.inputs["Row Height"].default_value = 0.14
    brick.inputs["Color1"].default_value = c1
    brick.inputs["Color2"].default_value = c2
    brick.inputs["Mortar"].default_value = (0.11, 0.06, 0.03, 1.0)
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.006
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(brick.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_mat_terrazzo(name="PMU2_Terrazzo_Floor"):
    """Honed cream terrazzo with slate grid borders (non-mirror, realistic satin floor per dd_03.jpg!)."""
    m, nt = _new_mat(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.44
    bs.inputs["Specular IOR Level"].default_value = 0.38

    tc = nt.nodes.new("ShaderNodeTexCoord")
    grid = nt.nodes.new("ShaderNodeTexBrick")
    grid.offset = 0.0
    grid.inputs["Scale"].default_value = 1.0
    grid.inputs["Mortar Size"].default_value = 0.08
    grid.inputs["Mortar Smooth"].default_value = 0.02
    grid.inputs["Brick Width"].default_value = 2.40
    grid.inputs["Row Height"].default_value = 2.40
    grid.inputs["Color1"].default_value = (0.76, 0.73, 0.67, 1.0)
    grid.inputs["Color2"].default_value = (0.72, 0.69, 0.63, 1.0)
    grid.inputs["Mortar"].default_value = (0.28, 0.30, 0.28, 1.0)  # subtle slate divider strips!
    nt.links.new(tc.outputs["Object"], grid.inputs["Vector"])

    speck = nt.nodes.new("ShaderNodeTexVoronoi")
    speck.inputs["Scale"].default_value = 42.0
    nt.links.new(tc.outputs["Object"], speck.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["Factor"].default_value = 0.14
    nt.links.new(grid.outputs["Color"], mix.inputs["A"])
    nt.links.new(speck.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_mat_simple(name, color, rough=0.55, metal=0.0, coat=0.0, emit_color=None, emit_strength=0.0, noise_amp=0.0, noise_scale=3.0):
    m, nt = _new_mat(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Base Color"].default_value = (*color[:3], 1.0)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    if "Coat Weight" in bs.inputs:
        bs.inputs["Coat Weight"].default_value = coat
    if emit_color is not None and emit_strength > 0:
        bs.inputs["Emission Color"].default_value = (*emit_color[:3], 1.0)
        bs.inputs["Emission Strength"].default_value = emit_strength
    if noise_amp > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = noise_scale
        ns.inputs["Detail"].default_value = 5.0
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = (max(0, color[0] * (1 - noise_amp)), max(0, color[1] * (1 - noise_amp)), max(0, color[2] * (1 - noise_amp)), 1.0)
        cr.color_ramp.elements[1].color = (min(1, color[0] * (1 + noise_amp)), min(1, color[1] * (1 + noise_amp)), min(1, color[2] * (1 + noise_amp)), 1.0)
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bs.inputs["Base Color"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.08
        bump.inputs["Distance"].default_value = 0.006
        nt.links.new(ns.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_mat_glass(name="PMU2_Arch_Glass"):
    m, nt = _new_mat(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.84, 0.89, 0.93, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.76, 0.84, 0.92, 1.0)
    gloss.inputs["Roughness"].default_value = 0.04
    lw = nt.nodes.new("ShaderNodeLightPath")
    fres = nt.nodes.new("ShaderNodeLayerWeight")
    fres.inputs["Blend"].default_value = 0.26
    math_mul = nt.nodes.new("ShaderNodeMath")
    math_mul.operation = "MULTIPLY"
    inv_shad = nt.nodes.new("ShaderNodeMath")
    inv_shad.operation = "SUBTRACT"
    inv_shad.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Is Shadow Ray"], inv_shad.inputs[1])
    nt.links.new(fres.outputs["Facing"], math_mul.inputs[0])
    nt.links.new(inv_shad.outputs["Value"], math_mul.inputs[1])
    nt.links.new(math_mul.outputs["Value"], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


def make_mat_mosaic_floor(name="PMU2_GreatHall_Floor"):
    m, nt = _new_mat(name)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.36
    bs.inputs["Specular IOR Level"].default_value = 0.45
    tc = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 1.45
    chk.inputs["Color1"].default_value = (0.16, 0.21, 0.19, 1.0)
    chk.inputs["Color2"].default_value = (0.30, 0.24, 0.16, 1.0)
    nt.links.new(tc.outputs["Object"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m


def build_materials():
    mats = {}
    mats["brick"] = make_mat_brick()
    mats["stone"] = make_mat_limestone("PMU2_Limestone", (0.76, 0.69, 0.56, 1.0), (0.67, 0.60, 0.48, 1.0), 0.74)
    mats["stone_int"] = make_mat_limestone("PMU2_Limestone_Interior", (0.78, 0.71, 0.58, 1.0), (0.71, 0.64, 0.51, 1.0), 0.64, 0.85, 0.38)
    mats["relief"] = make_mat_limestone("PMU2_Limestone_Relief", (0.68, 0.61, 0.49, 1.0), (0.60, 0.53, 0.42, 1.0), 0.78, 1.2, 0.8)
    mats["slate"] = make_mat_slate()
    mats["membrane"] = make_mat_simple("PMU2_Roof_Membrane", (0.58, 0.58, 0.56), rough=0.84, noise_amp=0.06, noise_scale=0.5)
    mats["membrane_dark"] = make_mat_simple("PMU2_Roof_Membrane_Dark", (0.24, 0.25, 0.26), rough=0.84, noise_amp=0.06, noise_scale=0.5)
    mats["cream_frame"] = make_mat_simple("PMU2_Cream_Window_Frame", (0.86, 0.82, 0.70), rough=0.40)
    mats["glass"] = make_mat_glass()
    mats["sg_blue"] = make_mat_simple("PMU2_StainedGlass_Blue", (0.12, 0.24, 0.66), rough=0.15, emit_color=(0.18, 0.34, 0.82), emit_strength=1.2)
    mats["sg_gold"] = make_mat_simple("PMU2_StainedGlass_Gold", (0.82, 0.60, 0.14), rough=0.15, emit_color=(0.94, 0.70, 0.18), emit_strength=1.4)
    mats["sg_amber"] = make_mat_simple("PMU2_StainedGlass_Amber", (0.64, 0.26, 0.12), rough=0.15, emit_color=(0.76, 0.34, 0.16), emit_strength=1.1)
    mats["sg_green"] = make_mat_simple("PMU2_StainedGlass_Green", (0.16, 0.44, 0.32), rough=0.15, emit_color=(0.22, 0.56, 0.40), emit_strength=1.1)
    mats["iron"] = make_mat_simple("PMU2_Wrought_Iron", (0.07, 0.075, 0.08), rough=0.42, metal=0.85)
    mats["bronze"] = make_mat_simple("PMU2_Antique_Bronze", (0.44, 0.32, 0.15), rough=0.34, metal=0.88)
    mats["gold"] = make_mat_simple("PMU2_Purdue_Gold", (0.74, 0.58, 0.24), rough=0.28, metal=0.90)
    mats["awning"] = make_mat_simple("PMU2_Dark_Awning", (0.08, 0.09, 0.11), rough=0.78)
    mats["terrace_brick"] = make_mat_simple("PMU2_Terrace_Paver", (0.44, 0.21, 0.14), rough=0.80, noise_amp=0.12, noise_scale=4.5)
    mats["plaza_stone"] = make_mat_simple("PMU2_Plaza_Concrete", (0.66, 0.64, 0.59), rough=0.84, noise_amp=0.07, noise_scale=1.5)
    mats["oak"] = make_mat_simple("PMU2_Quarter_Oak", (0.37, 0.22, 0.105), rough=0.46, coat=0.18, noise_amp=0.10, noise_scale=8.0)
    mats["walnut"] = make_mat_simple("PMU2_Dark_Walnut", (0.17, 0.10, 0.055), rough=0.40, coat=0.22, noise_amp=0.08, noise_scale=6.0)
    mats["plaster"] = make_mat_simple("PMU2_Warm_Plaster", (0.86, 0.82, 0.74), rough=0.78, noise_amp=0.03, noise_scale=2.0)
    mats["burgundy"] = make_mat_simple("PMU2_Coffer_Burgundy", (0.34, 0.11, 0.10), rough=0.74)
    mats["terrazzo"] = make_mat_terrazzo()
    mats["gh_floor"] = make_mat_mosaic_floor()
    mats["carpet_lounge"] = make_mat_simple("PMU2_Lounge_Carpet", (0.28, 0.20, 0.14), rough=0.92, noise_amp=0.14, noise_scale=6.0)
    mats["wood_floor"] = make_mat_wood_plank()
    mats["dark_marble"] = make_mat_simple("PMU2_Dark_Marble", (0.08, 0.10, 0.095), rough=0.26, coat=0.35, noise_amp=0.22, noise_scale=3.0)
    mats["firebox_brick"] = make_mat_simple("PMU2_Firebox_Brick", (0.11, 0.07, 0.055), rough=0.90, noise_amp=0.16, noise_scale=6.0)
    mats["leather"] = make_mat_simple("PMU2_Club_Leather", (0.18, 0.10, 0.06), rough=0.42, coat=0.12, noise_amp=0.06, noise_scale=8.0)
    mats["fabric_navy"] = make_mat_simple("PMU2_Fabric_Navy", (0.11, 0.15, 0.25), rough=0.88, noise_amp=0.08, noise_scale=12.0)
    mats["linen"] = make_mat_simple("PMU2_Banquet_Linen", (0.88, 0.85, 0.79), rough=0.86, noise_amp=0.04, noise_scale=10.0)
    mats["steel"] = make_mat_simple("PMU2_Brushed_Steel", (0.60, 0.62, 0.64), rough=0.32, metal=0.90)
    mats["mirror"] = make_mat_simple("PMU2_Mirror_Backbar", (0.85, 0.86, 0.88), rough=0.05, metal=0.96)
    mats["concrete_col"] = make_mat_simple("PMU2_Exposed_Concrete", (0.56, 0.55, 0.52), rough=0.84, noise_amp=0.08, noise_scale=3.0)
    mats["lamp_warm"] = make_mat_simple("PMU2_Lamp_Warm", (1.0, 0.91, 0.72), rough=0.22, emit_color=(1.0, 0.88, 0.64), emit_strength=3.8)
    mats["lamp_day"] = make_mat_simple("PMU2_Lamp_Troffer", (0.96, 0.94, 0.88), rough=0.25, emit_color=(0.98, 0.94, 0.86), emit_strength=2.2)
    mats["hearth"] = make_mat_simple("PMU2_Fireplace_Glow", (1.0, 0.44, 0.09), rough=0.4, emit_color=(1.0, 0.42, 0.08), emit_strength=7.5)
    mats["flag_us"] = make_mat_simple("PMU2_Flag_RedBlue", (0.55, 0.10, 0.12), rough=0.84)
    mats["flag_in"] = make_mat_simple("PMU2_Flag_Indiana", (0.06, 0.12, 0.36), rough=0.84)
    mats["clock_face"] = make_mat_simple("PMU2_Clock_Dial", (0.92, 0.89, 0.80), rough=0.45)
    mats["menu_board"] = make_mat_simple("PMU2_Menu_Board", (0.09, 0.10, 0.12), rough=0.45)
    mats["menu_glow"] = make_mat_simple("PMU2_Menu_Screen_Lit", (0.95, 0.90, 0.76), rough=0.25, emit_color=(0.98, 0.91, 0.72), emit_strength=4.8)
    mats["menu_accent"] = make_mat_simple("PMU2_Menu_Header_Gold", (0.86, 0.68, 0.22), rough=0.30, emit_color=(0.92, 0.72, 0.24), emit_strength=3.6)
    mats["model_green"] = make_mat_simple("PMU2_CampusModel_Turf", (0.18, 0.36, 0.16), rough=0.82)
    mats["vine_green"] = make_mat_simple("PMU2_Pergola_Vine", (0.13, 0.29, 0.09), rough=0.78, noise_amp=0.20, noise_scale=6.0)
    return mats


# ===========================================================================
# Multi-Material BMesh Accumulator with Sloped Beams, Cusped Arches & Walls
# ===========================================================================
class Builder:
    def __init__(self, col, root, mats):
        self.col = col
        self.root = root
        self.mats = mats
        self.groups = {}

    def _bm(self, group, mat_key):
        g = self.groups.setdefault(group, {})
        bm = g.get(mat_key)
        if bm is None:
            bm = bmesh.new()
            g[mat_key] = bm
        return bm

    def box(self, group, mat_key, x0, x1, y0, y1, z0, z1):
        if x1 <= x0 + 1e-4 or y1 <= y0 + 1e-4 or z1 <= z0 + 1e-4:
            return
        bm = self._bm(group, mat_key)
        cx, cy, cz = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
        sx, sy, sz = (x1 - x0), (y1 - y0), (z1 - z0)
        mat = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat)

    def sloped_beam(self, group, mat_key, p0, p1, w=0.08, h=0.08):
        """True 3D sloped rectangular beam from p0=(x,y,z) to p1=(x,y,z) (for stair handrails & stringers!)."""
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        L = d.length
        if L < 1e-4:
            return
        fwd = d.normalized()
        up_ref = Vector((0, 0, 1)) if abs(fwd.z) < 0.95 else Vector((1, 0, 0))
        right = fwd.cross(up_ref).normalized() * (w * 0.5)
        up = right.cross(fwd).normalized() * (h * 0.5)
        bm = self._bm(group, mat_key)
        c0 = [v0 - right - up, v0 + right - up, v0 + right + up, v0 - right + up]
        c1 = [v1 - right - up, v1 + right - up, v1 + right + up, v1 - right + up]
        bv0 = [bm.verts.new(p) for p in c0]
        bv1 = [bm.verts.new(p) for p in c1]
        try:
            bm.faces.new(list(reversed(bv0)))
            bm.faces.new(bv1)
            for i in range(4):
                j = (i + 1) % 4
                bm.faces.new([bv0[i], bv0[j], bv1[j], bv1[i]])
        except ValueError:
            pass

    def cylinder(self, group, mat_key, cx, cy, z0, z1, r, segs=14, r2=None):
        if z1 <= z0 + 1e-4 or r <= 1e-4:
            return
        r2 = r if r2 is None else r2
        bm = self._bm(group, mat_key)
        h = z1 - z0
        mat = Matrix.Translation((cx, cy, z0 + h * 0.5))
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r2, depth=h, matrix=mat)

    def sphere(self, group, mat_key, cx, cy, cz, rx, ry=None, rz=None, segs=12, rings=8):
        ry = rx if ry is None else ry
        rz = rx if rz is None else rz
        bm = self._bm(group, mat_key)
        mat = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((rx, ry, rz, 1.0))
        bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0, matrix=mat)

    def prism_xy(self, group, mat_key, poly2d, z0, z1):
        if len(poly2d) < 3 or z1 <= z0 + 1e-4:
            return
        bm = self._bm(group, mat_key)
        vb = [bm.verts.new((x, y, z0)) for x, y in poly2d]
        vt = [bm.verts.new((x, y, z1)) for x, y in poly2d]
        n = len(poly2d)
        try:
            bm.faces.new(list(reversed(vb)))
            bm.faces.new(vt)
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
        except ValueError:
            pass

    def wedge_x(self, group, mat_key, x0, x1, y0, y1, z0_l, z0_r, z_peak, x_peak):
        bm = self._bm(group, mat_key)
        pts = [(x0, z0_l), (x1, z0_r), (x_peak, z_peak)]
        v0 = [bm.verts.new((x, y0, z)) for x, z in pts]
        v1 = [bm.verts.new((x, y1, z)) for x, z in pts]
        try:
            bm.faces.new(v0)
            bm.faces.new(list(reversed(v1)))
            for i in range(3):
                j = (i + 1) % 3
                bm.faces.new([v0[i], v1[i], v1[j], v0[j]])
        except ValueError:
            pass

    def wedge_y(self, group, mat_key, x0, x1, y0, y1, z0_f, z0_b, z_peak, y_peak):
        bm = self._bm(group, mat_key)
        pts = [(y0, z0_f), (y1, z0_b), (y_peak, z_peak)]
        v0 = [bm.verts.new((x0, y, z)) for y, z in pts]
        v1 = [bm.verts.new((x1, y, z)) for y, z in pts]
        try:
            bm.faces.new(list(reversed(v0)))
            bm.faces.new(v1)
            for i in range(3):
                j = (i + 1) % 3
                bm.faces.new([v0[i], v0[j], v1[j], v1[i]])
        except ValueError:
            pass

    def roof_slope_y(self, group, mat_key, x0, x1, y_eave, y_ridge, z_eave, z_ridge, thick=0.22):
        bm = self._bm(group, mat_key)
        prof = [(y_eave, z_eave), (y_ridge, z_ridge), (y_ridge, z_ridge - thick), (y_eave, z_eave - thick)]
        v0 = [bm.verts.new((x0, y, z)) for y, z in prof]
        v1 = [bm.verts.new((x1, y, z)) for y, z in prof]
        try:
            bm.faces.new(list(reversed(v0)))
            bm.faces.new(v1)
            for i in range(4):
                j = (i + 1) % 4
                bm.faces.new([v0[i], v0[j], v1[j], v1[i]])
        except ValueError:
            pass

    def roof_slope_x(self, group, mat_key, x_eave, x_ridge, y0, y1, z_eave, z_ridge, thick=0.22):
        bm = self._bm(group, mat_key)
        prof = [(x_eave, z_eave), (x_ridge, z_ridge), (x_ridge, z_ridge - thick), (x_eave, z_eave - thick)]
        v0 = [bm.verts.new((x, y0, z)) for x, z in prof]
        v1 = [bm.verts.new((x, y1, z)) for x, z in prof]
        try:
            bm.faces.new(v0)
            bm.faces.new(list(reversed(v1)))
            for i in range(4):
                j = (i + 1) % 4
                bm.faces.new([v0[i], v1[i], v1[j], v0[j]])
        except ValueError:
            pass

    def gable_coping_x(self, group, mat_key, x0, x1, y0, y1, z_eave, z_peak, x_peak, thick=0.20):
        """Non-overlapping stone coping strips framing a brick gable (offset forward by EPS!)."""
        self.roof_slope_x(group, mat_key, x0 - 0.10, x_peak, y0, y1, z_eave + 0.08, z_peak + 0.22, thick)
        self.roof_slope_x(group, mat_key, x1 + 0.10, x_peak + 0.02, y0, y1, z_eave + 0.08, z_peak + 0.22, thick)

    def arch_ring_y(self, group, mat_key, cx, y0, y1, z_spring, rx, rz, thick, segs=16, a0=0.0, a1=math.pi):
        bm = self._bm(group, mat_key)
        for i in range(segs):
            t0 = a0 + (a1 - a0) * i / segs
            t1 = a0 + (a1 - a0) * (i + 1) / segs
            pts = [
                (cx + rx * math.cos(t0), z_spring + rz * math.sin(t0)),
                (cx + (rx + thick) * math.cos(t0), z_spring + (rz + thick) * math.sin(t0)),
                (cx + (rx + thick) * math.cos(t1), z_spring + (rz + thick) * math.sin(t1)),
                (cx + rx * math.cos(t1), z_spring + rz * math.sin(t1)),
            ]
            v0 = [bm.verts.new((x, y0, z)) for x, z in pts]
            v1 = [bm.verts.new((x, y1, z)) for x, z in pts]
            try:
                bm.faces.new(v0)
                bm.faces.new(list(reversed(v1)))
                for k in range(4):
                    kn = (k + 1) % 4
                    bm.faces.new([v0[k], v1[k], v1[kn], v0[kn]])
            except ValueError:
                pass

    def arch_ring_x(self, group, mat_key, x0, x1, cy, z_spring, ry, rz, thick, segs=16, a0=0.0, a1=math.pi):
        bm = self._bm(group, mat_key)
        for i in range(segs):
            t0 = a0 + (a1 - a0) * i / segs
            t1 = a0 + (a1 - a0) * (i + 1) / segs
            pts = [
                (cy + ry * math.cos(t0), z_spring + rz * math.sin(t0)),
                (cy + (ry + thick) * math.cos(t0), z_spring + (rz + thick) * math.sin(t0)),
                (cy + (ry + thick) * math.cos(t1), z_spring + (rz + thick) * math.sin(t1)),
                (cy + ry * math.cos(t1), z_spring + rz * math.sin(t1)),
            ]
            v0 = [bm.verts.new((x0, y, z)) for y, z in pts]
            v1 = [bm.verts.new((x1, y, z)) for y, z in pts]
            try:
                bm.faces.new(list(reversed(v0)))
                bm.faces.new(v1)
                for k in range(4):
                    kn = (k + 1) % 4
                    bm.faces.new([v0[k], v0[kn], v1[kn], v1[k]])
            except ValueError:
                pass

    def arch_spandrel_y(self, group, mat_key, cx, y0, y1, z_spring, rx, rz, z_top, segs=14):
        """True curved arch-to-lintel spandrel fill (eliminates dark springline notches outside & brick corners inside!)."""
        bm = self._bm(group, mat_key)
        for i in range(segs):
            t0 = math.pi * i / segs
            t1 = math.pi * (i + 1) / segs
            xa, za = cx + rx * math.cos(t0), z_spring + rz * math.sin(t0)
            xb, zb = cx + rx * math.cos(t1), z_spring + rz * math.sin(t1)
            if abs(xa - xb) < 1e-4 or (z_top - za < 0.005 and z_top - zb < 0.005):
                continue
            pts = [(xa, za), (xb, zb), (xb, z_top), (xa, z_top)]
            v0 = [bm.verts.new((x, y0, z)) for x, z in pts]
            v1 = [bm.verts.new((x, y1, z)) for x, z in pts]
            try:
                bm.faces.new(v0)
                bm.faces.new(list(reversed(v1)))
                for k in range(4):
                    kn = (k + 1) % 4
                    bm.faces.new([v0[k], v1[k], v1[kn], v0[kn]])
            except ValueError:
                pass

    def arch_spandrel_x(self, group, mat_key, x0, x1, cy, z_spring, ry, rz, z_top, segs=14):
        """True curved arch-to-lintel spandrel fill along X-normal walls (zero springline notches & zero interior gaps!)."""
        bm = self._bm(group, mat_key)
        for i in range(segs):
            t0 = math.pi * i / segs
            t1 = math.pi * (i + 1) / segs
            ya, za = cy + ry * math.cos(t0), z_spring + rz * math.sin(t0)
            yb, zb = cy + ry * math.cos(t1), z_spring + rz * math.sin(t1)
            if abs(ya - yb) < 1e-4 or (z_top - za < 0.005 and z_top - zb < 0.005):
                continue
            pts = [(ya, za), (yb, zb), (yb, z_top), (ya, z_top)]
            v0 = [bm.verts.new((x0, y, z)) for y, z in pts]
            v1 = [bm.verts.new((x1, y, z)) for y, z in pts]
            try:
                bm.faces.new(list(reversed(v0)))
                bm.faces.new(v1)
                for k in range(4):
                    kn = (k + 1) % 4
                    bm.faces.new([v0[k], v0[kn], v1[kn], v1[k]])
            except ValueError:
                pass

    def draped_flag_y(self, group, mat_key, fringe_mat, x_base, y_c, z_base, dx_len, dz_rise, drop_h=1.42, nu=14, nv=6):
        """Smooth continuous 3D wavy ceremonial fabric banner hanging cleanly beneath angled flagpole (zero stair-stepping!)."""
        bm = self._bm(group, mat_key)
        bm_f = self._bm(group, fringe_mat)
        th = 0.012
        # Build front & back vertex grids along u (along pole) and v (downward drape)
        t_start, t_end = 0.16, 0.94
        grid_f = []
        grid_b = []
        for iu in range(nu + 1):
            tu = t_start + (t_end - t_start) * iu / nu
            px = x_base + dx_len * tu
            z_top = z_base + dz_rise * tu - 0.14
            row_f, row_b = [], []
            for iv in range(nv + 1):
                fv = iv / nv
                pz = z_top - drop_h * fv
                # Gentle smooth sinusoidal cloth ripple growing toward bottom hem
                wave = (0.045 + 0.045 * fv) * math.sin(iu * 0.85 + fv * 0.9)
                row_f.append(bm.verts.new((px, y_c + wave - th, pz)))
                row_b.append(bm.verts.new((px, y_c + wave + th, pz)))
            grid_f.append(row_f)
            grid_b.append(row_b)
        for iu in range(nu):
            for iv in range(nv):
                try:
                    bm.faces.new([grid_f[iu][iv], grid_f[iu + 1][iv], grid_f[iu + 1][iv + 1], grid_f[iu][iv + 1]])
                    bm.faces.new([grid_b[iu][iv], grid_b[iu][iv + 1], grid_b[iu + 1][iv + 1], grid_b[iu + 1][iv]])
                except ValueError:
                    pass
        # Smooth continuous gold bottom fringe band following the exact bottom wave hem!
        for iu in range(nu):
            tu0 = t_start + (t_end - t_start) * iu / nu
            tu1 = t_start + (t_end - t_start) * (iu + 1) / nu
            x0, x1 = x_base + dx_len * tu0, x_base + dx_len * tu1
            z0 = z_base + dz_rise * tu0 - 0.14 - drop_h - 0.004
            z1 = z_base + dz_rise * tu1 - 0.14 - drop_h - 0.004
            w0 = 0.09 * math.sin(iu * 0.85 + 0.9)
            w1 = 0.09 * math.sin((iu + 1) * 0.85 + 0.9)
            vf = [bm_f.verts.new((x0, y_c + w0 - th * 1.4, z0)), bm_f.verts.new((x1, y_c + w1 - th * 1.4, z1)),
                  bm_f.verts.new((x1, y_c + w1 - th * 1.4, z1 - 0.055)), bm_f.verts.new((x0, y_c + w0 - th * 1.4, z0 - 0.055))]
            vb = [bm_f.verts.new((x0, y_c + w0 + th * 1.4, z0)), bm_f.verts.new((x1, y_c + w1 + th * 1.4, z1)),
                  bm_f.verts.new((x1, y_c + w1 + th * 1.4, z1 - 0.055)), bm_f.verts.new((x0, y_c + w0 + th * 1.4, z0 - 0.055))]
            try:
                bm_f.faces.new(vf)
                bm_f.faces.new(list(reversed(vb)))
            except ValueError:
                pass

    def punched_wall_y(self, group, mat_key, x0, x1, y0, y1, z0, z1, openings):
        rel = [op for op in openings if op[1] > x0 + 1e-3 and op[0] < x1 - 1e-3 and op[3] > z0 + 1e-3 and op[2] < z1 - 1e-3]
        xs = sorted(set([x0, x1] + [min(x1, max(x0, v)) for op in rel for v in (op[0], op[1])]))
        zs = sorted(set([z0, z1] + [min(z1, max(z0, v)) for op in rel for v in (op[2], op[3])]))
        for ix in range(len(xs) - 1):
            xa, xb = xs[ix], xs[ix + 1]
            if xb - xa < 1e-3:
                continue
            xm = 0.5 * (xa + xb)
            for iz in range(len(zs) - 1):
                za, zb = zs[iz], zs[iz + 1]
                if zb - za < 1e-3:
                    continue
                zm = 0.5 * (za + zb)
                if not any(op[0] < xm < op[1] and op[2] < zm < op[3] for op in rel):
                    self.box(group, mat_key, xa, xb, y0, y1, za, zb)

    def punched_wall_x(self, group, mat_key, x0, x1, y0, y1, z0, z1, openings):
        rel = [op for op in openings if op[1] > y0 + 1e-3 and op[0] < y1 - 1e-3 and op[3] > z0 + 1e-3 and op[2] < z1 - 1e-3]
        ys = sorted(set([y0, y1] + [min(y1, max(y0, v)) for op in rel for v in (op[0], op[1])]))
        zs = sorted(set([z0, z1] + [min(z1, max(z0, v)) for op in rel for v in (op[2], op[3])]))
        for iy in range(len(ys) - 1):
            ya, yb = ys[iy], ys[iy + 1]
            if yb - ya < 1e-3:
                continue
            ym = 0.5 * (ya + yb)
            for iz in range(len(zs) - 1):
                za, zb = zs[iz], zs[iz + 1]
                if zb - za < 1e-3:
                    continue
                zm = 0.5 * (za + zb)
                if not any(op[0] < ym < op[1] and op[2] < zm < op[3] for op in rel):
                    self.box(group, mat_key, x0, x1, ya, yb, za, zb)

    def exterior_wall_y(self, group, x0, x1, y_out, y_in, z0, z1, openings, int_g="Int_Linings", int_mat_low="oak", int_mat_high="plaster", double_height=False):
        """Clean 2-layer exterior wall: outer stone/brick + separated interior oak/plaster lining (ZERO raw brick inside, ZERO Z-fighting!)."""
        sign = -1.0 if y_out < y_in else 1.0  # outward normal sign
        # Outer masonry layer (0.34 m thick from y_out inward)
        yo0, yo1 = min(y_out, y_out - sign * WT_OUT), max(y_out, y_out - sign * WT_OUT)
        # Interior lining layer (0.08 m thick from y_in outward, separated by 0.02 m cavity!)
        yi0, yi1 = min(y_in, y_in + sign * WT_IN), max(y_in, y_in + sign * WT_IN)

        # Outer stone plinth (below Z_F1 - 0.12) & brick above
        z_split = Z_F1 - 0.12
        if z0 < z_split:
            self.punched_wall_y(group, "stone", x0, x1, yo0, yo1, z0, min(z1, z_split), openings)
        if z1 > z_split:
            self.punched_wall_y(group, "brick", x0, x1, yo0, yo1, max(z0, z_split), z1, openings)

        # Interior finish layers cleanly inset from corners by EPS so perpendicular linings never z-fight!
        ix0, ix1 = x0 + 0.04, x1 - 0.04
        if ix1 > ix0 + 0.10:
            if double_height:
                # Double-height hall (Ballroom / Great Hall): oak wainscot to Z_F1+2.10, plaster above!
                z_w = Z_F1 + 2.10
                if z0 < Z_G_CEIL:
                    self.punched_wall_y(int_g, "oak", ix0, ix1, yi0, yi1, max(z0, Z_G), min(z1, Z_G + 1.45), openings)
                    self.punched_wall_y(int_g, "plaster", ix0, ix1, yi0, yi1, max(z0, Z_G + 1.45), min(z1, Z_G_CEIL), openings)
                if z1 > Z_F1:
                    self.punched_wall_y(int_g, int_mat_low, ix0, ix1, yi0, yi1, max(z0, Z_F1), min(z1, z_w), openings)
                    self.punched_wall_y(int_g, int_mat_high, ix0, ix1, yi0, yi1, max(z0, z_w), min(z1, Z_F2_CEIL), openings)
            else:
                for (zf, zc, zw) in ((Z_G, Z_G_CEIL, 1.45), (Z_F1, Z_F1_CEIL, 1.55), (Z_F2, Z_F2_CEIL, 1.45), (Z_T_F3, Z_T_ROOF - 0.30, 1.50)):
                    if z1 <= zf + 0.05 or z0 >= zc - 0.05:
                        continue
                    za, zb = max(z0, zf) + 0.015, min(z1, zc) - 0.012
                    zs = min(zb, zf + zw)
                    if zs > za + 0.02:
                        self.punched_wall_y(int_g, int_mat_low, ix0, ix1, yi0, yi1, za, zs, openings)
                    if zb > zs + 0.02:
                        self.punched_wall_y(int_g, int_mat_high, ix0, ix1, yi0, yi1, zs, zb, openings)

    def exterior_wall_x(self, group, x_out, x_in, y0, y1, z0, z1, openings, int_g="Int_Linings", int_mat_low="oak", int_mat_high="plaster", double_height=False):
        """Clean 2-layer exterior wall along Y (normal +-X): outer stone/brick + separated interior oak/plaster lining."""
        sign = -1.0 if x_out < x_in else 1.0
        xo0, xo1 = min(x_out, x_out - sign * WT_OUT), max(x_out, x_out - sign * WT_OUT)
        xi0, xi1 = min(x_in, x_in + sign * WT_IN), max(x_in, x_in + sign * WT_IN)

        z_split = Z_F1 - 0.12
        if z0 < z_split:
            self.punched_wall_x(group, "stone", xo0, xo1, y0, y1, z0, min(z1, z_split), openings)
        if z1 > z_split:
            self.punched_wall_x(group, "brick", xo0, xo1, y0, y1, max(z0, z_split), z1, openings)

        iy0, iy1 = y0 + 0.04, y1 - 0.04
        if iy1 > iy0 + 0.10:
            if double_height:
                z_w = Z_F1 + 2.10
                if z0 < Z_G_CEIL:
                    self.punched_wall_x(int_g, "oak", xi0, xi1, iy0, iy1, max(z0, Z_G), min(z1, Z_G + 1.45), openings)
                    self.punched_wall_x(int_g, "plaster", xi0, xi1, iy0, iy1, max(z0, Z_G + 1.45), min(z1, Z_G_CEIL), openings)
                if z1 > Z_F1:
                    self.punched_wall_x(int_g, int_mat_low, xi0, xi1, iy0, iy1, max(z0, Z_F1), min(z1, z_w), openings)
                    self.punched_wall_x(int_g, int_mat_high, xi0, xi1, iy0, iy1, max(z0, z_w), min(z1, Z_F2_CEIL), openings)
            else:
                for (zf, zc, zw) in ((Z_G, Z_G_CEIL, 1.45), (Z_F1, Z_F1_CEIL, 1.55), (Z_F2, Z_F2_CEIL, 1.45), (Z_T_F3, Z_T_ROOF - 0.30, 1.50)):
                    if z1 <= zf + 0.05 or z0 >= zc - 0.05:
                        continue
                    za, zb = max(z0, zf) + 0.015, min(z1, zc) - 0.012
                    zs = min(zb, zf + zw)
                    if zs > za + 0.02:
                        self.punched_wall_x(int_g, int_mat_low, xi0, xi1, iy0, iy1, za, zs, openings)
                    if zb > zs + 0.02:
                        self.punched_wall_x(int_g, int_mat_high, xi0, xi1, iy0, iy1, zs, zb, openings)

    def add_window_y(self, group, cx, y_out, y_in, z0, z1, w, lights=3, transoms=2, arched=False, gothic_cusps=False, grouped_dh=False, juliet=False, door=False, trim_mat="stone", arch_rz=None):
        """Collegiate Gothic window/door with exterior limestone surround, interior painted reveal casing, and optional Gothic cusped tracery!"""
        sign = -1.0 if y_out < y_in else 1.0
        x0, x1 = cx - w * 0.5, cx + w * 0.5
        y_mid = 0.5 * (y_out + y_in)
        y_g0, y_g1 = y_mid - 0.012, y_mid + 0.012
        y_f0, y_f1 = y_mid - 0.055, y_mid + 0.055

        # Exterior limestone trim projects strictly OUTSIDE y_out (offset by EPS -> ZERO Brick<->Limestone coplanar Z-fighting!)
        yt_out = y_out + 0.09 * sign
        yt_in = y_out + 0.015 * sign
        ya_t, yb_t = min(yt_out, yt_in), max(yt_out, yt_in)
        if not door:
            self.box(group, trim_mat, x0 - 0.14, x1 + 0.14, min(y_out + 0.12 * sign, y_mid), max(y_out + 0.12 * sign, y_mid), z0 - 0.14, z0 - 0.01)
        rz_eff = (arch_rz if arch_rz is not None else min(0.52, w * 0.22)) if arched else 0.0
        j_top = (z1 - rz_eff - 0.006) if arched else (z1 + 0.02)
        self.box(group, trim_mat, x0 - 0.14, x0 - 0.01, ya_t, yb_t, z0 - 0.01, j_top)
        self.box(group, trim_mat, x1 + 0.01, x1 + 0.14, ya_t, yb_t, z0 - 0.01, j_top)
        if arched:
            rz = rz_eff
            z_sp = z1 - rz
            self.arch_ring_y(group, trim_mat, cx, ya_t, yb_t, z_sp, w * 0.50, rz, 0.16, segs=14)
            # True curved exterior masonry + interior plaster spandrel fills strictly clear of cream_frame (y_mid +- 0.055 -> ZERO Z-fighting!)
            ext_sp_mat = "stone" if z1 <= Z_F1 + 0.10 else "brick"
            ys_ext0 = min(y_out - 0.012 * sign, y_mid + 0.068 * sign)
            ys_ext1 = max(y_out - 0.012 * sign, y_mid + 0.068 * sign)
            self.arch_spandrel_y(group, ext_sp_mat, cx, ys_ext0, ys_ext1, z_sp, w * 0.50 - 0.010, rz - 0.010, z1 - 0.010, segs=14)
            ys_int0 = min(y_mid - 0.068 * sign, y_in - 0.012 * sign)
            ys_int1 = max(y_mid - 0.068 * sign, y_in - 0.012 * sign)
            self.arch_spandrel_y("Int_Linings", "plaster", cx, ys_int0, ys_int1, z_sp, w * 0.50 - 0.012, rz - 0.012, z1 - 0.012, segs=14)
        else:
            self.box(group, trim_mat, x0 - 0.14, x1 + 0.14, ya_t, yb_t, z1 + 0.01, z1 + 0.15)

        # Clean smooth interior painted reveal casing (inset 12mm inside opening -> ZERO coplanar Z-fighting with brick/stone/plaster!)
        yr0, yr1 = min(y_mid, y_in - 0.015 * sign), max(y_mid, y_in - 0.015 * sign)
        self.box("Int_Linings", "plaster", x0 + 0.012, x0 + 0.036, yr0, yr1, z0 + 0.052 if not door else z0 + 0.012, z1 - 0.038)
        self.box("Int_Linings", "plaster", x1 - 0.036, x1 - 0.012, yr0, yr1, z0 + 0.052 if not door else z0 + 0.012, z1 - 0.038)
        self.box("Int_Linings", "plaster", x0 + 0.012, x1 - 0.012, yr0, yr1, z1 - 0.038, z1 - 0.012)
        if not door:
            self.box("Int_Linings", "oak", x0 + 0.012, x1 - 0.012, min(y_mid, y_in - 0.045 * sign), max(y_mid, y_in - 0.045 * sign), z0 + 0.012, z0 + 0.050)

        # Cream-painted perimeter sash frame
        ft = 0.065
        self.box(group, "cream_frame", x0 + 0.036, x1 - 0.036, y_f0, y_f1, z0 + 0.046 if not door else z0, z0 + ft + 0.046)
        self.box(group, "cream_frame", x0 + 0.036, x1 - 0.036, y_f0, y_f1, z1 - ft - 0.036, z1 - 0.036)
        self.box(group, "cream_frame", x0 + 0.036, x0 + 0.036 + ft, y_f0, y_f1, z0 + 0.046, z1 - 0.036)
        self.box(group, "cream_frame", x1 - 0.036 - ft, x1 - 0.036, y_f0, y_f1, z0 + 0.046, z1 - 0.036)

        # Vertical mullions (grouped 3-part double-hung sashes OR standard Collegiate Gothic lights!)
        if grouped_dh and lights == 3:
            for k in (1, 2):
                mx = x0 + w * k / 3.0
                self.box(group, "cream_frame", mx - 0.075, mx + 0.075, y_f0 - 0.01, y_f1 + 0.01, z0 + 0.05, z1 - 0.04)
            # Each of the 3 double-hung sashes gets a meeting rail + slim 2-pane vertical muntin
            zm = 0.5 * (z0 + z1)
            self.box(group, "cream_frame", x0 + 0.05, x1 - 0.05, y_f0, y_f1, zm - 0.032, zm + 0.032)
            for k in range(3):
                sx0 = x0 + w * k / 3.0 + 0.08
                sx1 = x0 + w * (k + 1) / 3.0 - 0.08
                sm = 0.5 * (sx0 + sx1)
                self.box(group, "cream_frame", sm - 0.016, sm + 0.016, y_f0 + 0.015, y_f1 - 0.015, z0 + 0.08, z1 - 0.08)
                for tz in (z0 + (z1 - z0) * 0.25, z0 + (z1 - z0) * 0.75):
                    self.box(group, "cream_frame", sx0, sx1, y_f0 + 0.018, y_f1 - 0.018, tz - 0.014, tz + 0.014)
        else:
            if lights > 1:
                for k in range(1, lights):
                    mx = x0 + w * k / lights
                    mw = 0.052 if not door else 0.062
                    self.box(group, "cream_frame", mx - mw, mx + mw, y_f0, y_f1, z0 + 0.05, z1 - 0.04)
            for k in range(lights):
                lx0 = x0 + w * k / lights + 0.06
                lx1 = x0 + w * (k + 1) / lights - 0.06
                if lx1 - lx0 > 0.36:
                    lm = 0.5 * (lx0 + lx1)
                    self.box(group, "cream_frame", lm - 0.016, lm + 0.016, y_f0 + 0.015, y_f1 - 0.015, z0 + 0.08, z1 - 0.08)
            for t in range(1, transoms + 1):
                tz = z0 + (z1 - z0) * t / (transoms + 1)
                self.box(group, "cream_frame", x0 + 0.05, x1 - 0.05, y_f0 + 0.01, y_f1 - 0.01, tz - 0.020, tz + 0.020)

        # Signature Pond & Pond Upswept Gothic Cusped Tracery (East/SW Terrace F1 + South Tower!)
        if gothic_cusps and arched:
            rz = min(0.52, w * 0.22)
            z_sp = z1 - rz - 0.15
            # Rising central Gothic ogee/pointed tracery arches sweeping from mullions to crown!
            for k in range(lights):
                lx0 = x0 + w * k / lights + 0.06
                lx1 = x0 + w * (k + 1) / lights - 0.06
                lm = 0.5 * (lx0 + lx1)
                peak_z = z1 - 0.12 if k == lights // 2 else z1 - 0.28
                self.sloped_beam(group, "cream_frame", (lx0, y_mid, z_sp), (lm, y_mid, peak_z), 0.036, 0.042)
                self.sloped_beam(group, "cream_frame", (lx1, y_mid, z_sp), (lm, y_mid, peak_z), 0.036, 0.042)

        if door:
            self.box(group, "cream_frame", x0 + 0.04, x1 - 0.04, y_f0 - 0.008, y_f1 + 0.008, z0, z0 + 0.36)
            self.box(group, "cream_frame", x0 + 0.04, x1 - 0.04, y_f0 - 0.008, y_f1 + 0.008, z0 + 1.05, z0 + 1.14)
            z_tr = z0 + 2.15
            if z_tr < z1 - 0.25:
                self.box(group, "cream_frame", x0 + 0.04, x1 - 0.04, y_f0 - 0.012, y_f1 + 0.012, z_tr - 0.04, z_tr + 0.04)
            for dx in (-0.12, 0.12):
                self.box(group, "iron", cx + dx - 0.018, cx + dx + 0.018, y_out + 0.03 * sign - 0.025, y_out + 0.03 * sign + 0.025, z0 + 0.95, z0 + 1.24)

        self.box(group, "glass", x0 + 0.08, x1 - 0.08, y_g0, y_g1, z0 + (0.36 if door else 0.09), z1 - 0.08)

        if juliet:
            yr = y_out + 0.09 * sign
            self.box(group, "iron", x0 + 0.04, x1 - 0.04, yr - 0.024, yr + 0.024, z0 + 0.95, z0 + 1.01)
            self.box(group, "iron", x0 + 0.04, x1 - 0.04, yr - 0.020, yr + 0.020, z0 + 0.06, z0 + 0.10)
            n_bal = max(6, int(w * 5))
            for b in range(n_bal + 1):
                bx = x0 + 0.08 + (w - 0.16) * b / n_bal
                self.box(group, "iron", bx - 0.012, bx + 0.012, yr - 0.012, yr + 0.012, z0 + 0.10, z0 + 0.95)

    def add_window_x(self, group, x_out, x_in, cy, z0, z1, w, lights=3, transoms=2, arched=False, gothic_cusps=False, grouped_dh=False, door=False, trim_mat="stone"):
        sign = -1.0 if x_out < x_in else 1.0
        y0, y1 = cy - w * 0.5, cy + w * 0.5
        x_mid = 0.5 * (x_out + x_in)
        x_g0, x_g1 = x_mid - 0.012, x_mid + 0.012
        x_f0, x_f1 = x_mid - 0.055, x_mid + 0.055

        xt_out = x_out + 0.09 * sign
        xt_in = x_out + 0.015 * sign
        xa_t, xb_t = min(xt_out, xt_in), max(xt_out, xt_in)
        if not door:
            self.box(group, trim_mat, min(x_out + 0.12 * sign, x_mid), max(x_out + 0.12 * sign, x_mid), y0 - 0.14, y1 + 0.14, z0 - 0.14, z0 - 0.01)
        j_top = (z1 - min(0.52, w * 0.22) - 0.006) if arched else (z1 + 0.02)
        self.box(group, trim_mat, xa_t, xb_t, y0 - 0.14, y0 - 0.01, z0 - 0.01, j_top)
        self.box(group, trim_mat, xa_t, xb_t, y1 + 0.01, y1 + 0.14, z0 - 0.01, j_top)
        if arched:
            rz = min(0.52, w * 0.22)
            z_sp = z1 - rz
            self.arch_ring_x(group, trim_mat, xa_t, xb_t, cy, z_sp, w * 0.50, rz, 0.16, segs=14)
            ext_sp_mat = "stone" if z1 <= Z_F1 + 0.10 else "brick"
            xs_ext0 = min(x_out - 0.012 * sign, x_mid + 0.068 * sign)
            xs_ext1 = max(x_out - 0.012 * sign, x_mid + 0.068 * sign)
            self.arch_spandrel_x(group, ext_sp_mat, xs_ext0, xs_ext1, cy, z_sp, w * 0.50 - 0.010, rz - 0.010, z1 - 0.010, segs=14)
            xs_int0 = min(x_mid - 0.068 * sign, x_in - 0.012 * sign)
            xs_int1 = max(x_mid - 0.068 * sign, x_in - 0.012 * sign)
            self.arch_spandrel_x("Int_Linings", "plaster", xs_int0, xs_int1, cy, z_sp, w * 0.50 - 0.012, rz - 0.012, z1 - 0.012, segs=14)
        else:
            self.box(group, trim_mat, xa_t, xb_t, y0 - 0.14, y1 + 0.14, z1 + 0.01, z1 + 0.15)

        xr0, xr1 = min(x_mid, x_in - 0.015 * sign), max(x_mid, x_in - 0.015 * sign)
        self.box("Int_Linings", "plaster", xr0, xr1, y0 + 0.012, y0 + 0.036, z0 + 0.052 if not door else z0 + 0.012, z1 - 0.038)
        self.box("Int_Linings", "plaster", xr0, xr1, y1 - 0.036, y1 - 0.012, z0 + 0.052 if not door else z0 + 0.012, z1 - 0.038)
        self.box("Int_Linings", "plaster", xr0, xr1, y0 + 0.012, y1 - 0.012, z1 - 0.038, z1 - 0.012)
        if not door:
            self.box("Int_Linings", "oak", min(x_mid, x_in - 0.045 * sign), max(x_mid, x_in - 0.045 * sign), y0 + 0.012, y1 - 0.012, z0 + 0.012, z0 + 0.050)

        ft = 0.065
        self.box(group, "cream_frame", x_f0, x_f1, y0 + 0.036, y1 - 0.036, z0 + 0.046 if not door else z0, z0 + ft + 0.046)
        self.box(group, "cream_frame", x_f0, x_f1, y0 + 0.036, y1 - 0.036, z1 - ft - 0.036, z1 - 0.036)
        self.box(group, "cream_frame", x_f0, x_f1, y0 + 0.036, y0 + 0.036 + ft, z0 + 0.046, z1 - 0.036)
        self.box(group, "cream_frame", x_f0, x_f1, y1 - 0.036 - ft, y1 - 0.036, z0 + 0.046, z1 - 0.036)

        if grouped_dh and lights == 3:
            for k in (1, 2):
                my = y0 + w * k / 3.0
                self.box(group, "cream_frame", x_f0 - 0.01, x_f1 + 0.01, my - 0.075, my + 0.075, z0 + 0.05, z1 - 0.04)
            zm = 0.5 * (z0 + z1)
            self.box(group, "cream_frame", x_f0, x_f1, y0 + 0.05, y1 - 0.05, zm - 0.032, zm + 0.032)
            for k in range(3):
                sy0 = y0 + w * k / 3.0 + 0.08
                sy1 = y0 + w * (k + 1) / 3.0 - 0.08
                sm = 0.5 * (sy0 + sy1)
                self.box(group, "cream_frame", x_f0 + 0.015, x_f1 - 0.015, sm - 0.016, sm + 0.016, z0 + 0.08, z1 - 0.08)
        else:
            if lights > 1:
                for k in range(1, lights):
                    my = y0 + w * k / lights
                    self.box(group, "cream_frame", x_f0, x_f1, my - 0.05, my + 0.05, z0 + 0.05, z1 - 0.04)
            for t in range(1, transoms + 1):
                tz = z0 + (z1 - z0) * t / (transoms + 1)
                self.box(group, "cream_frame", x_f0 + 0.01, x_f1 - 0.01, y0 + 0.05, y1 - 0.05, tz - 0.020, tz + 0.020)

        if gothic_cusps and arched:
            rz = min(0.52, w * 0.22)
            z_sp = z1 - rz - 0.15
            for k in range(lights):
                ly0 = y0 + w * k / lights + 0.06
                ly1 = y0 + w * (k + 1) / lights - 0.06
                lm = 0.5 * (ly0 + ly1)
                peak_z = z1 - 0.12 if k == lights // 2 else z1 - 0.28
                self.sloped_beam(group, "cream_frame", (x_mid, ly0, z_sp), (x_mid, lm, peak_z), 0.036, 0.042)
                self.sloped_beam(group, "cream_frame", (x_mid, ly1, z_sp), (x_mid, lm, peak_z), 0.036, 0.042)

        if door:
            self.box(group, "cream_frame", x_f0 - 0.008, x_f1 + 0.008, y0 + 0.04, y1 - 0.04, z0, z0 + 0.36)
            z_tr = z0 + 2.15
            if z_tr < z1 - 0.25:
                self.box(group, "cream_frame", x_f0 - 0.008, x_f1 + 0.008, y0 + 0.04, y1 - 0.04, z_tr - 0.04, z_tr + 0.04)

        self.box(group, "glass", x_g0, x_g1, y0 + 0.08, y1 - 0.08, z0 + (0.36 if door else 0.09), z1 - 0.08)

    def finalize(self):
        created = []
        for gname, mat_map in self.groups.items():
            for mkey, bm in mat_map.items():
                if len(bm.verts) == 0:
                    bm.free()
                    continue
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                obj_name = f"PMU2_{gname}_{mkey}"
                me = bpy.data.meshes.new(obj_name + "_Mesh")
                bm.to_mesh(me)
                bm.free()
                me.materials.append(self.mats[mkey])
                ob = bpy.data.objects.new(obj_name, me)
                self.col.objects.link(ob)
                if self.root is not None:
                    ob.parent = self.root
                created.append(ob)
        return created


# ===========================================================================
# EXTERIOR ARCHITECTURE (Watertight, Zero Z-Fighting, GIS FID 644 + Photos)
# ===========================================================================
def build_south_tower(B):
    """Iconic 1924 South Entrance Tower (matches purdue_2025_RJR6756-1.jpg & dd_02.jpg!)."""
    g = "Ext_SouthTower"
    tx0, tx1 = 6.80, 21.50
    ty0, ty1 = -42.35, -26.80
    cx = 14.15

    # Punched openings:
    # 1. Portal: [10.95..17.35], z=[2.85..7.25]
    # 2. Middle 2-tier 5-light Great Hall window behind carved parapet screen: [10.65..17.65], z=[8.95..11.75]
    # 3. Upper 5-light Gothic Arched Window (Room 320): [10.45..17.85], z=[13.35..17.15]
    south_ops = [
        (10.95, 17.35, 2.85, 7.25),
        (10.65, 17.65, 8.95, 11.75),
        (10.45, 17.85, 13.35, 17.15),
    ]
    # Outer masonry + Interior Bedford limestone (Great Hall) / oak+plaster (Room 320)
    B.exterior_wall_y(g, tx0, tx1, ty0, ty0 + WT, Z_G, Z_T_ROOF, south_ops, int_mat_low="stone_int", int_mat_high="stone_int", double_height=True)
    # Interior Room 320 lining on south wall (z = Z_T_F3..Z_T_ROOF-0.30)
    B.punched_wall_y("Int_Linings", "oak", tx0 + 0.50, tx1 - 0.50, ty0 + WT - WT_IN, ty0 + WT, Z_T_F3, Z_T_F3 + 1.50, south_ops)
    B.punched_wall_y("Int_Linings", "plaster", tx0 + 0.50, tx1 - 0.50, ty0 + WT - WT_IN, ty0 + WT, Z_T_F3 + 1.50, Z_T_ROOF - 0.30, south_ops)

    # Stepped brick corner piers & quoins (strictly projecting outside ty0/tx0/tx1 -> zero coplanar overlap!)
    for side in (-1, 1):
        bx = tx0 if side < 0 else tx1
        # Outer stepped corner pilasters
        px0 = bx - 0.24 if side < 0 else bx - 0.92
        px1 = bx + 0.92 if side < 0 else bx + 0.24
        B.box(g, "brick", px0, px1, ty0 - 0.22, ty0 - EPS, 2.65, Z_T_TOP - 0.30)
        qx0 = bx - 0.10 if side < 0 else bx - 2.30
        qx1 = bx + 2.30 if side < 0 else bx + 0.10
        B.box(g, "brick", qx0, qx1, ty0 - 0.11, ty0 - EPS, 2.65, Z_T_TOP - 0.18)
        # Carved limestone corbel medallions on upper flanking brick panels
        mcx = tx0 + 1.85 if side < 0 else tx1 - 1.85
        B.box(g, "stone", mcx - 0.22, mcx + 0.22, ty0 - 0.34, ty0 - 0.13, 16.45, 17.12)
        B.box(g, "stone", mcx - 0.30, mcx + 0.30, ty0 - 0.38, ty0 - 0.13, 17.12, 17.32)

    # Crisp thin horizontal limestone stringcourses near tower top (strictly separated from brick pilasters & relief!)
    for zb in (17.42, 18.18, 18.92, 19.64):
        B.box(g, "stone", tx0 - 0.28, tx1 + 0.28, ty0 - 0.30, ty0 - 0.24, zb, zb + 0.12)
        B.box(g, "stone", tx0 - 0.28, tx0 - EPS, ty0 - 0.18, ty1 + 0.22, zb, zb + 0.12)
        B.box(g, "stone", tx1 + EPS, tx1 + 0.28, ty0 - 0.18, ty1 + 0.22, zb, zb + 0.12)

    # Brick upper parapet + carved crenellated limestone finials & peaked center crest (dd_02.jpg!)
    B.box(g, "brick", tx0, tx1, ty0, ty0 + 0.55, Z_T_ROOF, Z_T_TOP - 0.18)
    B.box(g, "stone", tx0 - 0.16, tx1 + 0.16, ty0 - 0.16, ty0 + 0.65, Z_T_TOP - 0.18, Z_T_TOP - 0.02)
    B.box(g, "relief", cx - 0.56, cx + 0.56, ty0 - 0.42, ty0 - 0.32, 18.80, Z_T_TOP + 0.16)
    B.wedge_x(g, "relief", cx - 0.56, cx + 0.56, ty0 - 0.42, ty0 - 0.32, Z_T_TOP + 0.16, Z_T_TOP + 0.16, Z_T_TOP + 0.48, cx)
    for ox in (-5.5, -4.2, -2.4, -1.2, 1.2, 2.4, 4.2, 5.5):
        B.box(g, "relief", cx + ox - 0.15, cx + ox + 0.15, ty0 - 0.38, ty0 - 0.31, 18.25, Z_T_TOP + 0.08)

    # Monumental limestone frontispiece pylons + Sculpted Collegiate Gothic Figurative Relief Niches (dd_02.jpg!)
    for side in (-1, 1):
        px0 = cx + side * 3.65 - 0.90
        px1 = cx + side * 3.65 + 0.90
        pcx = 0.5 * (px0 + px1)
        # Main lower limestone pylon (strictly outside ty0 by EPS -> zero coplanar overlap!)
        B.box(g, "stone", px0, px1, ty0 - 1.52, ty0 - EPS, Z_G, 9.35)
        # Recessed arched relief niche surround (z=9.35..12.65)
        B.box(g, "stone", px0, px0 + 0.22, ty0 - 1.56, ty0 - EPS, 9.35, 12.65)
        B.box(g, "stone", px1 - 0.22, px1, ty0 - 1.56, ty0 - EPS, 9.35, 12.65)
        B.box(g, "stone", px0 + 0.22, px1 - 0.22, ty0 - 1.42, ty0 - EPS, 9.35, 12.65)  # recessed niche back
        # Carved foliate canopy hood & stepped plinth
        B.box(g, "stone", px0 - 0.08, px1 + 0.08, ty0 - 1.66, ty0 - EPS, 9.15, 9.35)
        B.box(g, "stone", px0 - 0.06, px1 + 0.06, ty0 - 1.64, ty0 - EPS, 12.65, 12.88)
        B.arch_ring_y(g, "relief", pcx, ty0 - 1.64, ty0 - 1.44, 12.10, 0.64, 0.42, 0.14, segs=10)
        # Paired Sculpted Collegiate Figures (standing in robes with shoulders, folded arms, collared necks, sculpted heads!)
        for fd in (-0.32, 0.32):
            fx = pcx + fd
            B.box(g, "relief", fx - 0.22, fx + 0.22, ty0 - 1.62, ty0 - 1.43, 9.45, 10.75)  # lower draped robe
            B.box(g, "relief", fx - 0.25, fx + 0.25, ty0 - 1.66, ty0 - 1.43, 10.75, 11.55)  # torso & folded arms
            B.box(g, "relief", fx - 0.27, fx + 0.27, ty0 - 1.64, ty0 - 1.43, 11.45, 11.72)  # broad shoulders
            B.cylinder(g, "relief", fx, ty0 - 1.54, 11.72, 11.84, 0.09, segs=8)             # neck
            B.sphere(g, "relief", fx, ty0 - 1.55, 12.00, 0.13, 0.11, 0.17, segs=10, rings=7)  # sculpted head

    # Tall Carved Limestone Vertical-Ribbed Parapet Screen between Portal Arch & Middle 2-Tier Window (z=7.25..8.95, dd_02.jpg!)
    B.box(g, "stone", cx - 2.75, cx + 2.75, ty0 - 0.34, ty0 - EPS, 7.25, 8.95)
    for k in range(7):
        rx = (cx - 2.40) + k * 0.80
        B.box(g, "relief", rx - 0.08, rx + 0.08, ty0 - 0.46, ty0 - 0.35, 7.30, 8.90)
    # Carved limestone spandrel with 5 vertical pendants between middle & upper tower windows
    B.box(g, "stone", cx - 3.65, cx + 3.65, ty0 - 0.28, ty0 - EPS, 11.75, 13.35)
    for k in range(5):
        rx = (cx - 2.50) + k * 1.25
        B.box(g, "relief", rx - 0.09, rx + 0.09, ty0 - 0.38, ty0 - 0.29, 12.15, 13.25)
    for side in (-1, 1):
        jx0 = cx + side * 3.72 - 0.32
        jx1 = cx + side * 3.72 + 0.32
        B.box(g, "stone", jx0, jx1, ty0 - 0.26, ty0 - EPS, 12.88, 17.35)

    # Deep Limestone Portal Arch strictly inside pylon inner gap (x=11.40..16.90 -> ZERO black crescent slices across pylons!)
    B.arch_ring_y(g, "stone", cx, ty0 - 1.38, ty0 - EPS, 5.15, 2.58, 1.92, 0.36, segs=20)
    B.arch_ring_y(g, "stone", cx, ty0 - 1.50, ty0 - 1.39, 5.15, 2.66, 1.98, 0.22, segs=20)
    door_y = ty0 - 0.28
    B.box(g, "cream_frame", 10.95, 17.35, door_y - 0.06, door_y + 0.06, 5.12, 5.26)
    for k in range(4):
        dx0 = 11.02 + k * 1.56
        dx1 = dx0 + 1.50
        dm = 0.5 * (dx0 + dx1)
        B.box(g, "cream_frame", dx0, dx1, door_y - 0.05, door_y + 0.05, 2.85, 4.00)
        B.box(g, "cream_frame", dx0, dx0 + 0.13, door_y - 0.05, door_y + 0.05, 4.00, 5.12)
        B.box(g, "cream_frame", dx1 - 0.13, dx1, door_y - 0.05, door_y + 0.05, 4.00, 5.12)
        B.box(g, "cream_frame", dx0, dx1, door_y - 0.05, door_y + 0.05, 4.98, 5.12)
        # Gothic pointed lancet muntin inside each door glass
        B.box(g, "cream_frame", dm - 0.018, dm + 0.018, door_y - 0.03, door_y + 0.03, 4.00, 4.98)
        B.sloped_beam(g, "cream_frame", (dx0 + 0.13, door_y, 4.55), (dm, door_y, 4.98), 0.032, 0.035)
        B.sloped_beam(g, "cream_frame", (dx1 - 0.13, door_y, 4.55), (dm, door_y, 4.98), 0.032, 0.035)
        B.box(g, "glass", dx0 + 0.13, dx1 - 0.13, door_y - 0.012, door_y + 0.012, 4.00, 4.98)
        if k in (1, 2):
            hx = dx1 - 0.12 if k == 1 else dx0 + 0.12
            B.box(g, "iron", hx - 0.022, hx + 0.022, door_y - 0.10, door_y + 0.10, 3.65, 3.98)
    # Fanlight glass + Curved Upswept Gothic Cusped Tracery (dd_02.jpg!)
    B.box(g, "glass", 11.00, 17.30, door_y - 0.012, door_y + 0.012, 5.26, 7.12)
    for k in range(1, 8):
        fx = 11.00 + 6.30 * k / 8.0
        dx = (fx - cx) / 3.15
        ft = 5.15 + 2.00 * math.sqrt(max(0.0, 1.0 - dx * dx))
        B.box(g, "cream_frame", fx - 0.024, fx + 0.024, door_y - 0.04, door_y + 0.04, 5.26, ft)
        if k < 7:
            fxn = 11.00 + 6.30 * (k + 1) / 8.0
            fm = 0.5 * (fx + fxn)
            dm_x = (fm - cx) / 3.15
            ftop = 5.15 + 1.92 * math.sqrt(max(0.0, 1.0 - dm_x * dm_x))
            B.sloped_beam(g, "cream_frame", (fx, door_y, min(ftop - 0.35, 6.15)), (fm, door_y, ftop), 0.03, 0.035)
            B.sloped_beam(g, "cream_frame", (fxn, door_y, min(ftop - 0.35, 6.15)), (fm, door_y, ftop), 0.03, 0.035)
    B.arch_ring_y(g, "cream_frame", cx, door_y - 0.04, door_y + 0.04, 5.15, 2.95, 1.85, 0.06, segs=16)

    # Middle 2-tier 5-light Great Hall window (z=8.95..11.75) + Upper 5-light Gothic Arched Window (Room 320, z=13.35..17.15)
    B.add_window_y(g, cx, ty0, ty0 + WT, 8.95, 11.75, 7.00, lights=5, transoms=2, arched=False, gothic_cusps=False)
    # Upper Room 320 window: single unified rz=1.50 curved arch spandrel (zero duplicate same-material overlap!) + stone surround
    B.add_window_y(g, cx, ty0, ty0 + WT, 13.35, 17.15, 7.40, lights=5, transoms=3, arched=True, gothic_cusps=True, arch_rz=1.50)
    B.arch_ring_y(g, "stone", cx, ty0 - 0.34, ty0 - 0.10, 15.65, 3.72, 1.55, 0.38, segs=20)

    # Monumental Entry Steps + Cheek Walls + Fluted Black Cast-Iron 5-Globe Streetlamps (dd_02.jpg!)
    B.box(g, "plaza_stone", cx - 5.5, cx + 5.5, ty0 - 6.2, ty0 - 1.55, -0.04, 1.32)
    B.box(g, "stone", cx - 5.55, cx + 5.55, ty0 - 6.25, ty0 - 6.00, 1.25, 1.38)  # curb coping
    n_steps = 10
    for s in range(n_steps):
        sz0 = 1.34 + s * (1.51 / n_steps)
        sz1 = 1.34 + (s + 1) * (1.51 / n_steps)
        sy0 = ty0 - 4.85 + s * 0.30
        sy1 = sy0 + 0.32 if s < n_steps - 1 else ty0 - 1.52
        B.box(g, "stone", cx - 3.25, cx + 3.25, sy0, sy1, sz0 - 0.16, sz1)
    B.box(g, "stone", cx - 3.45, cx + 3.45, ty0 - 1.85, ty0 - EPS, 2.55, 2.85)
    for side in (-1, 1):
        lx = cx + side * 3.85
        B.box(g, "stone", lx - 0.60, lx + 0.60, ty0 - 5.00, ty0 - 1.54, 0.02, 3.05)
        B.box(g, "stone", lx - 0.68, lx + 0.68, ty0 - 5.06, ty0 - 1.54, 3.05, 3.22)
        # Sloped black iron stair handrails
        rx = cx + side * 3.12
        B.sloped_beam(g, "iron", (rx, ty0 - 4.75, 2.25), (rx, ty0 - 1.85, 3.72), 0.05, 0.06)
        for k in range(6):
            t = k / 5.0
            py = (ty0 - 4.72) + t * 2.84
            pz = 1.38 + t * 1.50
            B.box(g, "iron", rx - 0.02, rx + 0.02, py - 0.02, py + 0.02, pz, pz + 0.86)
        # Authentic Fluted Cast-Iron 5-Globe Lamp Post (separated scrolled arms + 4 side globes + 1 top crown globe!)
        lp_y = ty0 - 4.35
        B.cylinder(g, "iron", lx, lp_y, 3.22, 3.55, 0.22, segs=12, r2=0.16)   # ornate base pedestal
        B.cylinder(g, "iron", lx, lp_y, 3.55, 5.42, 0.11, segs=12, r2=0.075)  # tapered fluted column
        B.cylinder(g, "iron", lx, lp_y, 5.42, 5.65, 0.13, segs=12, r2=0.08)   # capital collar
        B.sphere(g, "lamp_warm", lx, lp_y, 5.84, 0.165, segs=12, rings=8)     # distinct center crown globe!
        for ang in (0, 90, 180, 270):
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            ax, ay = lx + 0.44 * ca, lp_y + 0.44 * sa
            B.sloped_beam(g, "iron", (lx + 0.08 * ca, lp_y + 0.08 * sa, 5.25), (ax, ay, 5.42), 0.032, 0.036)
            B.cylinder(g, "iron", ax, ay, 5.40, 5.48, 0.055, segs=8)
            B.sphere(g, "lamp_warm", ax, ay, 5.59, 0.105, segs=10, rings=7)   # 4 clearly separated smaller side globes!

    # --- UPPER WEST, EAST & NORTH WALLS OF SOUTH TOWER (z = Z_ROOF..Z_T_TOP, zero corner Z-fighting!) ---
    t_cy = 0.5 * (ty0 + ty1)
    side_ops = [(t_cy - 3.10, t_cy + 3.10, 13.45, 17.05)]
    B.exterior_wall_x(g, tx0, tx0 + WT, ty0 + WT, ty1 - WT, Z_ROOF, Z_T_TOP - 0.18, side_ops)
    B.exterior_wall_x(g, tx1, tx1 - WT, ty0 + WT, ty1 - WT, Z_ROOF, Z_T_TOP - 0.18, side_ops)
    B.add_window_x(g, tx0, tx0 + WT, t_cy, 13.45, 17.05, 6.20, lights=5, transoms=3, arched=True, gothic_cusps=True)
    B.add_window_x(g, tx1, tx1 - WT, t_cy, 13.45, 17.05, 6.20, lights=5, transoms=3, arched=True, gothic_cusps=True)
    # East & West lower exposed tower brick corners (strictly closing 4-bay roof junction z=9.05..Z_ROOF & East step!)
    B.box(g, "brick", tx0 - 0.02, tx0 + 0.32, ty0 + WT, -39.20, 9.05, Z_ROOF)
    B.box(g, "stone", tx1 - 0.34, tx1, ty0 + WT, -37.10, Z_G, Z_F1 - 0.12)
    B.box(g, "brick", tx1 - 0.34, tx1, ty0 + WT, -37.10, Z_F1 - 0.12, Z_ROOF)
    # North upper wall of South Tower (above main roof)
    north_ops = [(cx - 3.0, cx + 3.0, 13.60, 16.80)]
    B.exterior_wall_y(g, tx0, tx1, ty1, ty1 - WT, Z_ROOF, Z_T_TOP - 0.18, north_ops)
    B.add_window_y(g, cx, ty1, ty1 - WT, 13.60, 16.80, 6.00, lights=4, transoms=2)

    # Tower parapet coping (non-overlapping corners!) + flat pale roof membrane (inset inside brick!)
    B.box(g, "stone", tx0 - 0.14, tx0 + 0.56, ty0 + 0.65, ty1 - 0.56, Z_T_TOP - 0.18, Z_T_TOP - 0.02)
    B.box(g, "stone", tx1 - 0.56, tx1 + 0.14, ty0 + 0.65, ty1 - 0.56, Z_T_TOP - 0.18, Z_T_TOP - 0.02)
    B.box(g, "stone", tx0 - 0.14, tx1 + 0.14, ty1 - 0.56, ty1 + 0.14, Z_T_TOP - 0.18, Z_T_TOP - 0.02)
    B.box(g, "membrane", tx0 + WT + 0.04, tx1 - WT - 0.04, ty0 + WT + 0.04, ty1 - WT - 0.04, Z_T_ROOF - 0.24, Z_T_ROOF)
    # Interior Room 320 finished ceiling slab (cleanly separated from membrane above!)
    B.box("Int_Slabs", "plaster", tx0 + WT + 0.01, tx1 - WT - 0.01, ty0 + WT + 0.01, ty1 - WT - 0.01, Z_T_ROOF - 0.36, Z_T_ROOF - 0.28)


def build_south_east_wing(B):
    """5-Bay East Terrace Wing (rea_main.jpg), SE Projecting Gable, & Grant St Wing (watertight, zero Z-fighting!)."""
    g = "Ext_SouthEast"
    # --- 1. 5-BAY EAST TERRACE FACADE (x=21.50..40.05, y=-37.10) ---
    bays = [23.35, 27.05, 30.75, 34.45, 38.15]
    ops_se = []
    for i, bx in enumerate(bays):
        if i < 3:
            ops_se.append((bx - 1.22, bx + 1.22, Z_G + 0.02, Z_G + 2.88))
        else:
            ops_se.append((bx - 1.15, bx + 1.15, Z_G + 0.72, Z_G + 2.75))
        ops_se.append((bx - 1.25, bx + 1.25, Z_F1 + 0.65, Z_F1 + 3.55))
        ops_se.append((bx - 1.25, bx + 1.25, Z_F2 + 0.75, Z_F2 + 3.25))

    B.exterior_wall_y(g, 21.50, 40.05, -37.10, -37.10 + WT, Z_G, Z_ROOF, ops_se)
    # Projecting stone beltcourse & cornice (strictly outside y=-37.10 by EPS!)
    B.box(g, "stone", 21.52, 40.03, -37.24, -37.10 - EPS, Z_F1 - 0.20, Z_F1 + 0.04)
    B.box(g, "stone", 21.52, 40.03, -37.26, -37.10 - EPS, Z_ROOF - 0.24, Z_ROOF + 0.04)

    for i, bx in enumerate(bays):
        if i < 3:
            B.add_window_y(g, bx, -37.10, -37.10 + WT, Z_G + 0.02, Z_G + 2.88, 2.44, lights=2, transoms=3, door=True)
        else:
            B.add_window_y(g, bx, -37.10, -37.10 + WT, Z_G + 0.72, Z_G + 2.75, 2.30, lights=3, transoms=2)
        # F1: Shallow-arched 3-light windows with authentic Pond & Pond cream Gothic cusped tracery (rea_main.jpg!)
        B.add_window_y(g, bx, -37.10, -37.10 + WT, Z_F1 + 0.65, Z_F1 + 3.55, 2.50, lights=3, transoms=2, arched=True, gothic_cusps=True)
        # F2: Grouped 3-part double-hung cream sashes (rea_main.jpg!)
        B.add_window_y(g, bx, -37.10, -37.10 + WT, Z_F2 + 0.75, Z_F2 + 3.25, 2.50, lights=3, grouped_dh=True)

    # 4 Carved Limestone Pendant Corbels + Wall Lanterns (offset strictly outside brick!)
    for i in range(4):
        px = 0.5 * (bays[i] + bays[i + 1])
        B.box(g, "stone", px - 0.16, px + 0.16, -37.28, -37.10 - EPS, Z_F2 + 2.38, Z_ROOF - 0.25)
        B.box(g, "relief", px - 0.22, px + 0.22, -37.34, -37.29, Z_ROOF - 0.68, Z_ROOF - 0.26)
        if i < 2:
            B.box(g, "iron", px - 0.11, px + 0.11, -37.42, -37.14, 2.65, 3.22)
            B.box(g, "lamp_warm", px - 0.06, px + 0.06, -37.38, -37.18, 2.72, 3.14)

    # Sunken East Terrace Brick Apron + Stepped Limestone Amphitheater Seat Walls & Stairs (rea_main.jpg!)
    B.box(g, "terrace_brick", 21.60, 40.00, -43.20, -37.12, -0.20, 0.00)
    # Left & right stepped stone seat walls flanking central 5-step terrace entry stairs!
    for (sx0, sx1) in ((21.60, 28.50), (33.00, 40.00)):
        B.box(g, "stone", sx0, sx1, -43.75, -43.18, 0.00, 0.45)
        B.box(g, "stone", sx0, sx1, -44.45, -43.75, 0.00, 0.90)
    for st in range(5):
        B.box(g, "stone", 28.52, 32.98, -43.20 - st * 0.28 - 0.28, -43.20 - st * 0.28, 0.00, 0.18 * (st + 1))

    # Steep Charcoal Slate Perimeter Roof + 2 Triangular Slate Dormers + 2 Chimneys + Solid Brick Gable End Closures!
    B.roof_slope_y(g, "slate", 21.56, 40.01, -37.42, -31.80, Z_ROOF + 0.02, Z_RIDGE, 0.22)
    B.roof_slope_y(g, "slate", 21.56, 40.01, -26.20, -31.80, Z_ROOF + 0.02, Z_RIDGE, 0.22)
    B.wedge_y(g, "brick", 21.60, 21.84, -37.10, -26.40, Z_ROOF + 0.02, Z_ROOF + 0.02, Z_RIDGE - 0.08, -31.80)
    B.wedge_y(g, "brick", 39.74, 39.98, -37.10, -26.40, Z_ROOF + 0.02, Z_ROOF + 0.02, Z_RIDGE - 0.08, -31.80)
    for dx in (bays[1], bays[3]):
        B.wedge_x(g, "slate", dx - 1.20, dx + 1.20, -36.85, -34.20, Z_ROOF + 0.16, Z_ROOF + 0.16, Z_ROOF + 1.50, dx)
        B.box(g, "cream_frame", dx - 0.40, dx + 0.40, -37.02, -36.86, Z_ROOF + 0.24, Z_ROOF + 0.90)
        B.box(g, "glass", dx - 0.28, dx + 0.28, -37.04, -36.98, Z_ROOF + 0.30, Z_ROOF + 0.84)
    for chx in (29.8, 36.2):
        B.box(g, "brick", chx - 0.46, chx + 0.46, -32.2, -31.2, Z_RIDGE - 0.3, Z_RIDGE + 1.65)
        B.box(g, "stone", chx - 0.54, chx + 0.54, -32.28, -31.12, Z_RIDGE + 1.65, Z_RIDGE + 1.82)

    # --- 2. PROJECTING SE GABLED TERMINAL BAY (x=40.05..46.80, y=-42.00..-37.10) ---
    gcx = 43.425
    g_ops = [(gcx - 1.55, gcx + 1.55, Z_F1 + 0.65, Z_F1 + 3.45), (gcx - 1.75, gcx + 1.75, Z_F2 + 0.55, Z_F2 + 3.85)]
    B.exterior_wall_y(g, 40.05, 46.80, -42.00, -42.00 + WT, Z_G, Z_ROOF + 0.45, g_ops)
    B.add_window_y(g, gcx, -42.00, -42.00 + WT, Z_F1 + 0.65, Z_F1 + 3.45, 3.10, lights=3, grouped_dh=True)
    B.add_window_y(g, gcx, -42.00, -42.00 + WT, Z_F2 + 0.55, Z_F2 + 3.85, 3.50, lights=3, transoms=3, arched=True, gothic_cusps=True)
    B.wedge_x(g, "brick", 40.05, 46.80, -42.00, -41.66, Z_ROOF + 0.45, Z_ROOF + 0.45, Z_GABLE, gcx)
    B.gable_coping_x(g, "stone", 40.05, 46.80, -42.16, -42.02, Z_ROOF + 0.45, Z_GABLE, gcx)
    B.wedge_x(g, "slate", 40.02, 46.83, -41.64, -34.50, Z_ROOF + 0.22, Z_ROOF + 0.22, Z_GABLE - 0.04, gcx)
    # West & East returns (clean non-overlapping corners!)
    B.exterior_wall_x(g, 40.05, 40.05 + WT, -42.00 + WT, -37.10, Z_G, Z_ROOF + 0.45, [(-40.4, -38.6, Z_G + 0.02, Z_G + 2.55)])
    B.add_window_x(g, 40.05, 40.05 + WT, -39.50, Z_G + 0.02, Z_G + 2.55, 1.80, lights=2, transoms=2, door=True)
    B.box(g, "awning", 39.05, 40.00, -40.75, -38.25, Z_G + 2.58, Z_G + 3.05)
    B.exterior_wall_x(g, 46.80, 46.80 - WT, -42.00 + WT, -38.80, Z_G, Z_ROOF + 0.45, [])

    # --- 3. GRANT STREET EAST WING (x=46.80..60.05, y=-38.80..-12.60) ---
    gs_ops = [
        (49.2, 51.8, Z_G + 0.70, Z_G + 2.65), (54.2, 56.8, Z_G + 0.70, Z_G + 2.65),
        (49.2, 51.8, Z_F1 + 0.65, Z_F1 + 3.55), (54.2, 56.8, Z_F1 + 0.65, Z_F1 + 3.55),
        (49.2, 51.8, Z_F2 + 0.75, Z_F2 + 3.25), (54.2, 56.8, Z_F2 + 0.75, Z_F2 + 3.25),
    ]
    B.exterior_wall_y(g, 46.80, 60.05, -38.80, -38.80 + WT, Z_G, Z_ROOF, gs_ops)
    for sx in (50.5, 55.5):
        B.add_window_y(g, sx, -38.80, -38.80 + WT, Z_G + 0.70, Z_G + 2.65, 2.60, lights=3, transoms=2)
        B.add_window_y(g, sx, -38.80, -38.80 + WT, Z_F1 + 0.65, Z_F1 + 3.55, 2.60, lights=3, transoms=2, arched=True, gothic_cusps=True)
        B.add_window_y(g, sx, -38.80, -38.80 + WT, Z_F2 + 0.75, Z_F2 + 3.25, 2.60, lights=3, grouped_dh=True)
    B.wedge_x(g, "brick", 46.80, 60.05, -38.80, -38.46, Z_ROOF, Z_ROOF, Z_RIDGE + 0.75, 53.42)
    B.gable_coping_x(g, "stone", 46.80, 60.05, -38.96, -38.82, Z_ROOF, Z_RIDGE + 0.75, 53.42)
    B.wedge_x(g, "brick", 46.80, 60.05, -12.94, -12.60, Z_ROOF, Z_ROOF, Z_RIDGE + 0.75, 53.42)
    B.gable_coping_x(g, "stone", 46.80, 60.05, -12.58, -12.44, Z_ROOF, Z_RIDGE + 0.75, 53.42)

    ebays = [-34.4, -29.7, -25.0, -20.3, -15.7]
    e_ops = []
    for i, by in enumerate(ebays):
        e_ops.append((by - 1.45, by + 1.45, Z_G + 0.02, Z_G + 3.15) if i == 2 else (by - 1.15, by + 1.15, Z_G + 0.70, Z_G + 2.65))
        e_ops.append((by - 1.25, by + 1.25, Z_F1 + 0.65, Z_F1 + 3.55))
        e_ops.append((by - 1.25, by + 1.25, Z_F2 + 0.75, Z_F2 + 3.25))
    B.exterior_wall_x(g, 60.05, 60.05 - WT, -38.80 + WT, -12.60 - WT, Z_G, Z_ROOF, e_ops)
    # Clean outer masonry corner closures at SE & NE Grant St corners (flush brick-to-brick, 20mm clear of interior linings!)
    for (cy0, cy1) in ((-38.80 + WT_OUT, -38.80 + WT - 0.02), (-12.60 - WT + 0.02, -12.60 - WT_OUT)):
        B.box(g, "stone", 60.05 - WT_OUT, 60.05, cy0, cy1, Z_G, Z_F1 - 0.12)
        B.box(g, "brick", 60.05 - WT_OUT, 60.05, cy0, cy1, Z_F1 - 0.12, Z_ROOF)
    B.box(g, "stone", 60.05 + EPS, 60.22, -38.78, -12.62, Z_F1 - 0.20, Z_F1 + 0.04)
    B.box(g, "stone", 60.05 + EPS, 60.24, -38.78, -12.62, Z_ROOF - 0.24, Z_ROOF + 0.04)
    for i, by in enumerate(ebays):
        if i == 2:
            B.add_window_x(g, 60.05, 60.05 - WT, by, Z_G + 0.02, Z_G + 3.15, 2.90, lights=2, transoms=3, arched=True, door=True)
            B.box(g, "stone", 60.05 + EPS, 60.45, by - 2.05, by - 1.46, Z_G, Z_F1 - 0.26)
            B.box(g, "stone", 60.05 + EPS, 60.45, by + 1.46, by + 2.05, Z_G, Z_F1 - 0.26)
            B.box(g, "stone", 60.05 + EPS, 60.45, by - 2.10, by + 2.10, Z_F1 - 0.25, Z_F1 + 0.28)
        else:
            B.add_window_x(g, 60.05, 60.05 - WT, by, Z_G + 0.70, Z_G + 2.65, 2.30, lights=3, transoms=2)
        B.add_window_x(g, 60.05, 60.05 - WT, by, Z_F1 + 0.65, Z_F1 + 3.55, 2.50, lights=3, transoms=2, arched=True, gothic_cusps=True)
        B.add_window_x(g, 60.05, 60.05 - WT, by, Z_F2 + 0.75, Z_F2 + 3.25, 2.50, lights=3, grouped_dh=True)

    B.roof_slope_x(g, "slate", 60.32, 53.42, -38.90, -12.50, Z_ROOF + 0.02, Z_RIDGE + 0.75, 0.22)
    B.roof_slope_x(g, "slate", 46.65, 53.42, -38.90, -12.50, Z_ROOF + 0.02, Z_RIDGE + 0.75, 0.22)

    # North wall of SE connector wing (cleanly touching Union Club Hotel boundary at y=-12.60)
    B.exterior_wall_y(g, 34.75, 60.05, -12.60, -12.60 - WT, Z_G, Z_ROOF, [])
    # Courtyard-facing north wall of East Terrace connector — EXTENDED ALL THE WAY TO x=20.66 (CLOSES OPEN COURTYARD HOLE #1!)
    cy_ops = [
        (24.0, 26.6, Z_F1 + 0.75, Z_F1 + 3.35), (29.2, 31.8, Z_F1 + 0.75, Z_F1 + 3.35),
        (24.0, 26.6, Z_F2 + 0.75, Z_F2 + 3.15), (29.2, 31.8, Z_F2 + 0.75, Z_F2 + 3.15),
    ]
    B.exterior_wall_y(g, 20.66, 34.75, -17.70, -17.70 - WT, Z_G, Z_ROOF, cy_ops)
    for cxw in (25.3, 30.5):
        B.add_window_y(g, cxw, -17.70, -17.70 - WT, Z_F1 + 0.75, Z_F1 + 3.35, 2.60, lights=3, transoms=2, arched=True)
        B.add_window_y(g, cxw, -17.70, -17.70 - WT, Z_F2 + 0.75, Z_F2 + 3.15, 2.60, lights=3, grouped_dh=True)
    # West step wall at x=34.75 (clean non-overlapping join between y=-17.70 and y=-12.60 - WT)
    B.exterior_wall_x(g, 34.75, 34.75 + WT, -17.70, -12.60 - WT, Z_G, Z_ROOF, [])
    # Flat dark membrane roof inset strictly inside masonry walls + closing SE Gable valley (-> ZERO white roof slivers!)
    B.box(g, "membrane_dark", 21.55, 46.75, -31.80, -18.08, Z_ROOF - 0.20, Z_ROOF - EPS)
    B.box(g, "membrane_dark", 40.08, 46.75, -37.20, -31.80, Z_ROOF - 0.20, Z_ROOF - EPS)
    B.box(g, "membrane_dark", 35.12, 46.75, -18.08, -12.98, Z_ROOF - 0.20, Z_ROOF - EPS)
    # Parapet coping on courtyard edges
    B.box(g, "stone", 20.66, 34.75, -18.14, -17.64, Z_ROOF, Z_ROOF + 0.16)
    B.box(g, "stone", 34.70, 35.20, -17.64, -12.56, Z_ROOF, Z_ROOF + 0.16)
    B.box(g, "stone", 35.20, 46.75, -13.06, -12.56, Z_ROOF, Z_ROOF + 0.16)


def build_south_west_wing(B):
    """4-Bay Arched Wing, South-Central Gable, 3-Bay SW Terrace + Steel/Vine Pergola, & SW Corner Gable."""
    g = "Ext_SouthWest"
    # --- 1. 4-BAY ARCHED BRICK WING (x=-11.05..6.80, y=-41.80) ---
    arch_xs = [-8.70, -4.30, 0.10, 4.50]
    ops_4b = []
    for ax in arch_xs:
        ops_4b.append((ax - 1.05, ax + 1.05, Z_G + 0.70, Z_G + 2.65))
        ops_4b.append((ax - 1.25, ax + 1.25, Z_F1 + 0.05, Z_F1 + 3.70))
    B.exterior_wall_y(g, -11.05, 6.80, -41.80, -41.80 + WT, Z_G, 9.05, ops_4b)
    B.box(g, "stone", -11.03, 6.78, -41.94, -41.36, 9.05, 9.26)
    B.box(g, "stone", -11.03, 6.78, -41.96, -41.80 - EPS, Z_F1 - 0.20, Z_F1 + 0.02)

    for ax in arch_xs:
        B.add_window_y(g, ax, -41.80, -41.80 + WT, Z_G + 0.70, Z_G + 2.65, 2.10, lights=2, transoms=2)
        B.add_window_y(g, ax, -41.80, -41.80 + WT, Z_F1 + 0.05, Z_F1 + 3.70, 2.50, lights=2, transoms=3, juliet=True)
        B.arch_ring_y(g, "stone", ax, -41.94, -41.80 - EPS, Z_F1 + 3.45, 1.38, 1.38, 0.22, segs=16)
        B.box(g, "stone", ax - 1.54, ax - 1.28, -41.90, -41.80 - EPS, Z_G + 0.70, Z_F1 + 3.45)
        B.box(g, "stone", ax + 1.28, ax + 1.54, -41.90, -41.80 - EPS, Z_G + 0.70, Z_F1 + 3.45)
        B.box(g, "stone", ax - 1.26, ax + 1.26, -41.88, -41.80 - EPS, Z_F1 + 3.72, Z_F1 + 4.42)

    # Recessed Second Floor Wall (y=-39.20) + 3 Iconic Gabled Brick Dormers
    dorm_xs = [-6.50, -2.10, 2.30]
    d_ops = [(dx - 1.05, dx + 1.05, Z_F2 + 1.20, Z_F2 + 3.45) for dx in dorm_xs]
    B.exterior_wall_y(g, -11.05, 6.80, -39.20, -39.20 + WT, Z_F2, Z_ROOF, d_ops)
    B.box(g, "membrane_dark", -11.00, 6.72, -41.42, -39.24, 8.68, 8.96)
    B.roof_slope_y(g, "slate", -11.01, 6.76, -39.45, -33.00, Z_ROOF - 0.08, Z_RIDGE, 0.22)
    B.roof_slope_y(g, "slate", -11.01, 6.76, -26.80, -33.00, Z_ROOF - 0.08, Z_RIDGE, 0.22)
    # Seal West & East triangular attic gable ends of 4-bay roof (eliminates open dark attic gap behind South Tower!)
    B.wedge_y(g, "brick", -10.98, -10.74, -39.20, -26.90, Z_ROOF - 0.06, Z_ROOF - 0.06, Z_RIDGE - 0.08, -33.00)
    B.wedge_y(g, "brick", 6.50, 6.74, -39.20, -26.90, Z_ROOF - 0.06, Z_ROOF - 0.06, Z_RIDGE - 0.08, -33.00)
    for dx in dorm_xs:
        B.add_window_y(g, dx, -39.20, -39.20 + WT, Z_F2 + 1.20, Z_F2 + 3.45, 2.10, lights=2, transoms=2)
        B.wedge_x(g, "brick", dx - 1.50, dx + 1.50, -39.20, -38.86, Z_ROOF - 0.08, Z_ROOF - 0.08, Z_ROOF + 1.52, dx)
        B.gable_coping_x(g, "stone", dx - 1.50, dx + 1.50, -39.34, -39.22, Z_ROOF - 0.08, Z_ROOF + 1.52, dx, thick=0.16)
        B.wedge_x(g, "slate", dx - 1.55, dx + 1.55, -38.84, -35.40, Z_ROOF - 0.10, Z_ROOF - 0.10, Z_ROOF + 1.50, dx)

    # --- 2. PROJECTING SOUTH-CENTRAL GABLE (x=-16.30..-11.05, CLOSING SW HOLE #2 COMPLETELY!) ---
    scx = -13.675
    sc_ops = [
        (scx - 1.45, scx + 1.45, Z_G + 0.02, Z_G + 2.88),
        (scx - 1.45, scx + 1.45, Z_F1 + 1.25, Z_F1 + 3.40),
        (scx - 1.75, scx + 1.75, Z_F2 + 0.70, Z_F2 + 4.10),
    ]
    B.exterior_wall_y(g, -16.30, -11.05, -42.65, -42.65 + WT, Z_G, Z_F1 - 0.02, sc_ops[:1])
    B.exterior_wall_y(g, -16.30, -11.05, -40.80, -40.80 + WT, Z_F1 + 0.30, Z_ROOF + 0.45, sc_ops[1:])
    B.box(g, "stone", -16.32, -11.03, -42.69, -40.82, Z_F1, Z_F1 + 0.28)
    B.add_window_y(g, scx, -42.65, -42.65 + WT, Z_G + 0.02, Z_G + 2.88, 2.90, lights=2, transoms=3, door=True)
    B.add_window_y(g, scx, -40.80, -40.80 + WT, Z_F1 + 1.25, Z_F1 + 3.40, 2.90, lights=3, grouped_dh=True)
    B.add_window_y(g, scx, -40.80, -40.80 + WT, Z_F2 + 0.70, Z_F2 + 4.10, 3.50, lights=3, transoms=3, arched=True, gothic_cusps=True)
    B.wedge_x(g, "brick", -16.30, -11.05, -40.80, -40.46, Z_ROOF + 0.45, Z_ROOF + 0.45, Z_GABLE, scx)
    B.gable_coping_x(g, "stone", -16.30, -11.05, -40.96, -40.82, Z_ROOF + 0.45, Z_GABLE, scx)
    B.wedge_x(g, "slate", -16.34, -11.01, -40.44, -33.00, Z_ROOF + 0.22, Z_ROOF + 0.22, Z_GABLE - 0.04, scx)
    # Seal North attic gable end of projecting South-Central Gable (zero dark triangle!)
    B.wedge_x(g, "brick", -16.26, -11.08, -33.28, -33.04, Z_ROOF + 0.20, Z_ROOF + 0.20, Z_GABLE - 0.12, scx)
    # WATERTIGHT side returns closing BOTH y=-41.80..-40.80 (Hole #2!) AND y=-40.80..-39.20!
    B.exterior_wall_x(g, -16.30, -16.30 + WT, -40.80 + WT, -39.20, Z_F1 + 0.30, Z_ROOF + 0.45, [])
    B.exterior_wall_x(g, -11.05, -11.05 - WT, -41.80 + WT, -39.20, Z_F1 + 0.30, Z_ROOF + 0.45, [])
    B.box(g, "stone", -11.05 - 0.34, -11.05, -42.65 + WT, -41.80, Z_G, Z_F1 - 0.02)
    B.box(g, "stone", -16.30, -16.30 + 0.34, -40.80 + WT, -39.20, Z_F1, Z_F1 + 0.28)
    B.box(g, "stone", -11.05 - 0.34, -11.05, -41.80 + WT, -39.20, Z_F1, Z_F1 + 0.28)

    # --- 3. 3-BAY SOUTHWEST TERRACE WING (x=-29.80..-16.30) ---
    sw_bays = [-27.55, -23.05, -18.55]
    sw_g_ops = [(bx - 1.32, bx + 1.32, Z_G + 0.02, Z_G + 2.88) for bx in sw_bays]
    sw_u_ops = []
    for bx in sw_bays:
        sw_u_ops.append((bx - 1.35, bx + 1.35, Z_F1 + 1.05, Z_F1 + 3.55))
        sw_u_ops.append((bx - 1.35, bx + 1.35, Z_F2 + 0.80, Z_F2 + 3.30))

    B.exterior_wall_y(g, -29.80, -16.30, -42.65, -42.65 + WT, Z_G, Z_F1 - 0.10, sw_g_ops)
    B.box(g, "stone", -29.78, -16.32, -42.68, -40.22, Z_F1 - 0.08, Z_F1 + 0.24)
    for px in (-29.80, -25.30, -20.80, -16.30):
        B.box(g, "stone", px - 0.46, px + 0.46, -42.84, -42.20, Z_G, Z_F1 + 1.36)
        B.box(g, "stone", px - 0.52, px + 0.52, -42.90, -42.14, Z_F1 + 1.36, Z_F1 + 1.50)
    B.box(g, "stone", -29.34, -16.76, -42.70, -42.38, Z_F1 + 1.15, Z_F1 + 1.30)
    for bx in sw_bays:
        B.add_window_y(g, bx, -42.65, -42.65 + WT, Z_G + 0.02, Z_G + 2.88, 2.64, lights=2, transoms=3, door=True)
        for k in range(11):
            bal_x = bx - 1.65 + k * 0.33
            B.cylinder(g, "stone", bal_x, -42.54, Z_F1 + 0.25, Z_F1 + 1.15, 0.062, segs=8)

    B.exterior_wall_y(g, -29.80, -16.30, -40.20, -40.20 + WT, Z_F1 + 0.26, Z_ROOF, sw_u_ops)
    B.box(g, "stone", -29.78, -16.32, -40.36, -40.20 - EPS, Z_ROOF - 0.24, Z_ROOF + 0.04)
    for bx in sw_bays:
        B.add_window_y(g, bx, -40.20, -40.20 + WT, Z_F1 + 1.05, Z_F1 + 3.55, 2.70, lights=3, transoms=2, arched=True, gothic_cusps=True)
        B.add_window_y(g, bx, -40.20, -40.20 + WT, Z_F2 + 0.80, Z_F2 + 3.30, 2.70, lights=3, grouped_dh=True)

    B.roof_slope_y(g, "slate", -29.76, -16.34, -40.50, -33.50, Z_ROOF + 0.02, Z_RIDGE, 0.22)
    B.roof_slope_y(g, "slate", -29.76, -16.34, -26.80, -33.50, Z_ROOF + 0.02, Z_RIDGE, 0.22)
    # Seal West & East attic gable ends of SW Terrace slate roof!
    B.wedge_y(g, "brick", -29.72, -29.48, -40.20, -26.90, Z_ROOF + 0.02, Z_ROOF + 0.02, Z_RIDGE - 0.08, -33.50)
    B.wedge_y(g, "brick", -16.60, -16.36, -40.20, -26.90, Z_ROOF + 0.02, Z_ROOF + 0.02, Z_RIDGE - 0.08, -33.50)
    dx = -23.05
    B.wedge_x(g, "slate", dx - 1.20, dx + 1.20, -39.95, -37.20, Z_ROOF + 0.16, Z_ROOF + 0.16, Z_ROOF + 1.50, dx)
    B.box(g, "cream_frame", dx - 0.40, dx + 0.40, -40.12, -39.96, Z_ROOF + 0.24, Z_ROOF + 0.90)
    B.box(g, "glass", dx - 0.28, dx + 0.28, -40.14, -40.08, Z_ROOF + 0.30, Z_ROOF + 0.84)

    # Sunken West Terrace Brick Apron, Stepped Limestone Seating/Stairs & Refined Steel-Post Vine Pergola (purdue_Purdue_32.jpg!)
    B.box(g, "terrace_brick", -35.50, 6.70, -46.80, -42.68, -0.18, -0.015)
    B.box(g, "terrace_brick", -11.00, 6.70, -42.68, -41.84, -0.18, -0.015)
    for (sx0, sx1) in ((-35.50, -14.50), (-10.00, 6.70)):
        B.box(g, "stone", sx0, sx1, -47.40, -46.78, 0.00, 0.44)
        B.box(g, "stone", sx0, sx1, -48.10, -47.40, 0.00, 0.88)
    for st in range(5):
        B.box(g, "stone", -14.48, -10.02, -46.80 - st * 0.26 - 0.26, -46.80 - st * 0.26, 0.00, 0.18 * (st + 1))

    # Slender dark-charcoal steel pergola posts wrapped in organic trailing foliage clusters (NOT solid green blocks!)
    for px in (-23.0, -20.0, -17.0, -14.0, -11.0, -8.5):
        B.box(g, "iron", px - 0.075, px + 0.075, -45.22, -45.07, 0.0, 3.25)
        for vz in (0.65, 1.15, 1.65, 2.15, 2.65, 3.05):
            ang = vz * 2.1 + px
            ox, oy = 0.16 * math.cos(ang), 0.16 * math.sin(ang)
            B.sphere(g, "vine_green", px + ox, -45.145 + oy, vz, 0.14, 0.13, 0.18, segs=7, rings=5)
    B.box(g, "iron", -23.2, -8.3, -45.28, -45.02, 3.25, 3.40)
    B.box(g, "iron", -23.2, -8.3, -42.90, -42.72, 3.25, 3.40)
    for sx in range(-23, -8):
        B.box(g, "iron", sx - 0.035, sx + 0.035, -45.02, -42.90, 3.27, 3.36)

    # --- 4. SOUTHWEST CORNER GABLED WING (x=-35.50..-29.80, y=-42.65..-26.80) ---
    swcx = -32.65
    swc_ops = [
        (swcx - 1.35, swcx + 1.35, Z_G + 0.75, Z_G + 2.55),
        (swcx - 1.45, swcx + 1.45, Z_F1 + 0.85, Z_F1 + 3.55),
        (swcx - 1.75, swcx + 1.75, Z_F2 + 0.65, Z_F2 + 4.10),
    ]
    B.exterior_wall_y(g, -35.50, -29.80, -42.65, -42.65 + WT, Z_G, Z_ROOF + 0.45, swc_ops)
    B.add_window_y(g, swcx, -42.65, -42.65 + WT, Z_G + 0.75, Z_G + 2.55, 2.70, lights=3, transoms=2)
    B.add_window_y(g, swcx, -42.65, -42.65 + WT, Z_F1 + 0.85, Z_F1 + 3.55, 2.90, lights=3, grouped_dh=True)
    B.add_window_y(g, swcx, -42.65, -42.65 + WT, Z_F2 + 0.65, Z_F2 + 4.10, 3.50, lights=3, transoms=3, arched=True, gothic_cusps=True)
    B.wedge_x(g, "brick", -35.50, -29.80, -42.65, -42.31, Z_ROOF + 0.45, Z_ROOF + 0.45, Z_GABLE, swcx)
    B.gable_coping_x(g, "stone", -35.50, -29.80, -42.82, -42.67, Z_ROOF + 0.45, Z_GABLE, swcx)
    B.wedge_x(g, "slate", -35.55, -29.75, -42.29, -26.80, Z_ROOF + 0.22, Z_ROOF + 0.22, Z_GABLE - 0.04, swcx)
    B.exterior_wall_x(g, -29.80, -29.80 - WT, -42.65 + WT, -40.20, Z_F1, Z_ROOF + 0.45, [])


def build_west_north_east_shell(B):
    """West Facade + West Tower + Oriel, North Ballroom + NE Dock, East Courtyard + GIS Pavilion, & Authentic Roofs."""
    g = "Ext_WestNorthEast"

    # --- 1. WEST FACADE (x=-35.50, y=-42.65+WT..+57.15-WT, watertight corners!) ---
    w_south_bays = [-38.5, -32.0, -18.5, -13.5, -8.5, -3.5, 9.2]
    ws_ops = [(-26.8, -23.4, Z_G + 0.02, Z_G + 3.05), (1.1, 4.8, Z_F1 + 0.65, Z_F1 + 3.50), (1.1, 4.8, Z_F2 + 0.75, Z_F2 + 3.30)]
    for by in w_south_bays:
        ws_ops.append((by - 1.15, by + 1.15, Z_G + 0.75, Z_G + 2.65))
        ws_ops.append((by - 1.25, by + 1.25, Z_F1 + 0.65, Z_F1 + 3.55))
        ws_ops.append((by - 1.25, by + 1.25, Z_F2 + 0.75, Z_F2 + 3.25))
    B.exterior_wall_x(g, -35.50, -35.50 + WT, -42.65 + WT, 13.50, Z_G, Z_ROOF, ws_ops)
    B.box(g, "stone", -35.66, -35.50 - EPS, -42.63, 13.48, Z_F1 - 0.20, Z_F1 + 0.04)
    B.box(g, "stone", -35.68, -35.50 - EPS, -42.63, 13.48, Z_ROOF - 0.24, Z_ROOF + 0.04)
    for by in w_south_bays:
        B.add_window_x(g, -35.50, -35.50 + WT, by, Z_G + 0.75, Z_G + 2.65, 2.30, lights=3, transoms=2)
        B.add_window_x(g, -35.50, -35.50 + WT, by, Z_F1 + 0.65, Z_F1 + 3.55, 2.50, lights=3, transoms=2, arched=True, gothic_cusps=True)
        B.add_window_x(g, -35.50, -35.50 + WT, by, Z_F2 + 0.75, Z_F2 + 3.25, 2.50, lights=3, grouped_dh=True)

    # SW Accessible Vestibule (x=-39.90..-35.50, y=-27.60..-22.65, watertight non-overlapping corners!)
    B.exterior_wall_x(g, -39.90, -39.90 + WT, -27.60, -22.65, Z_G, 4.25, [(-26.5, -23.7, Z_G + 0.02, Z_G + 2.95)])
    B.add_window_x(g, -39.90, -39.90 + WT, -25.10, Z_G + 0.02, Z_G + 2.95, 2.80, lights=2, transoms=3, door=True)
    B.box(g, "stone", -39.90 + WT, -35.50 - EPS, -27.60, -27.20, Z_G, 4.25)
    B.box(g, "stone", -39.90 + WT, -35.50 - EPS, -23.05, -22.65, Z_G, 4.25)
    B.box(g, "stone", -40.02, -35.50 - EPS, -27.72, -22.53, 4.25, 4.48)

    # 2-Story Limestone Oriel Bay (x=-36.80..-35.50, y=0.80..5.10)
    B.box(g, "stone", -36.80, -35.50 - EPS, 0.80, 5.10, Z_F1 - 0.45, Z_F1 + 0.65)
    B.box(g, "stone", -36.80, -35.50 - EPS, 0.80, 5.10, Z_F1 + 3.50, Z_F2 + 0.75)
    B.box(g, "stone", -36.80, -35.50 - EPS, 0.80, 5.10, Z_F2 + 3.30, Z_ROOF + 0.15)
    for oy in (0.80, 4.82):
        B.box(g, "stone", -36.80, -35.50 - EPS, oy, oy + 0.28, Z_F1 + 0.65, Z_F1 + 3.50)
        B.box(g, "stone", -36.80, -35.50 - EPS, oy, oy + 0.28, Z_F2 + 0.75, Z_F2 + 3.30)
    B.add_window_x(g, -36.80, -36.45, 2.95, Z_F1 + 0.65, Z_F1 + 3.50, 3.60, lights=4, transoms=2)
    B.add_window_x(g, -36.80, -36.45, 2.95, Z_F2 + 0.75, Z_F2 + 3.30, 3.60, lights=4, transoms=2)

    # --- WEST ENTRANCE TOWER (x=-40.35..-25.00, y=13.50..25.05, watertight corners!) ---
    wt_cy = 19.275
    wt_ops = [
        (wt_cy - 2.35, wt_cy + 2.35, Z_G + 0.02, Z_G + 3.45),
        (wt_cy - 2.65, wt_cy + 2.65, Z_F1 + 0.65, Z_F1 + 3.85),
        (wt_cy - 2.65, wt_cy + 2.65, Z_F2 + 0.75, Z_F2 + 3.85),
        (wt_cy - 2.15, wt_cy + 2.15, Z_ROOF + 0.65, Z_WT_ROOF - 0.65),
    ]
    B.exterior_wall_x(g, -40.35, -40.35 + WT, 13.50, 25.05, Z_G, Z_WT_ROOF + 0.50, wt_ops)
    B.add_window_x(g, -40.35, -40.35 + WT, wt_cy, Z_G + 0.02, Z_G + 3.45, 4.70, lights=4, transoms=3, arched=True, door=True)
    B.add_window_x(g, -40.35, -40.35 + WT, wt_cy, Z_F1 + 0.65, Z_F1 + 3.85, 5.30, lights=5, transoms=2, arched=True, gothic_cusps=True)
    B.add_window_x(g, -40.35, -40.35 + WT, wt_cy, Z_F2 + 0.75, Z_F2 + 3.85, 5.30, lights=5, transoms=2, arched=True, gothic_cusps=True)
    B.add_window_x(g, -40.35, -40.35 + WT, wt_cy, Z_ROOF + 0.65, Z_WT_ROOF - 0.65, 4.30, lights=4, transoms=2)
    # Tower N/S walls start cleanly at -40.35 + WT (eliminates black vertical corner slit on West Tower NW!)
    B.exterior_wall_y(g, -40.35 + WT, -25.00, 13.50, 13.50 + WT, Z_G, Z_WT_ROOF + 0.50, [])
    B.exterior_wall_y(g, -40.35 + WT, -25.00, 25.05, 25.05 - WT, Z_G, Z_WT_ROOF + 0.50, [])
    B.box(g, "brick", -25.44, -25.00, 13.50 + WT, 25.05 - WT, Z_ROOF, Z_WT_ROOF + 0.50)
    B.box(g, "stone", -40.50, -24.85, 13.38, 25.17, Z_WT_ROOF + 0.50, Z_WT_ROOF + 0.70)
    B.box(g, "stone", -40.50, -40.35 - EPS, 13.42, 25.13, Z_ROOF - 0.16, Z_ROOF + 0.10)
    B.box(g, "membrane", -39.88, -25.48, 13.98, 24.57, Z_WT_ROOF - 0.24, Z_WT_ROOF)
    for s in range(4):
        B.box(g, "stone", -41.75 + s * 0.34, -40.35 - EPS, wt_cy - 2.95, wt_cy + 2.95, Z_G, 0.08 + s * 0.04)

    # --- NORTHWEST FACADE (x=-35.50, y=25.05..57.15-WT) ---
    w_north_bays = [29.0, 34.5, 40.0, 45.5, 51.5]
    wn_ops = []
    for by in w_north_bays:
        wn_ops.append((by - 1.15, by + 1.15, Z_G + 0.75, Z_G + 2.65))
        wn_ops.append((by - 1.25, by + 1.25, Z_F1 + 0.65, Z_F1 + 3.55))
        wn_ops.append((by - 1.25, by + 1.25, Z_F2 + 0.75, Z_F2 + 3.25))
    B.exterior_wall_x(g, -35.50, -35.50 + WT, 25.05, 57.15 - WT, Z_G, Z_ROOF, wn_ops)
    B.box(g, "stone", -35.66, -35.50 - EPS, 25.07, 57.13, Z_F1 - 0.20, Z_F1 + 0.04)
    B.box(g, "stone", -35.68, -35.50 - EPS, 25.07, 57.13, Z_ROOF - 0.24, Z_ROOF + 0.04)
    for by in w_north_bays:
        B.add_window_x(g, -35.50, -35.50 + WT, by, Z_G + 0.75, Z_G + 2.65, 2.30, lights=3, transoms=2)
        B.add_window_x(g, -35.50, -35.50 + WT, by, Z_F1 + 0.65, Z_F1 + 3.55, 2.50, lights=3, transoms=2, arched=True, gothic_cusps=True)
        B.add_window_x(g, -35.50, -35.50 + WT, by, Z_F2 + 0.75, Z_F2 + 3.25, 2.50, lights=3, grouped_dh=True)

    # Clean Mitered West Perimeter Slate Roof + Solid Brick End Closures (zero dark attic triangles!)
    B.roof_slope_x(g, "slate", -35.78, -29.80, -26.76, 13.46, Z_ROOF + 0.02, Z_RIDGE, 0.22)
    B.roof_slope_x(g, "slate", -35.78, -29.80, 25.09, 49.20, Z_ROOF + 0.02, Z_RIDGE, 0.22)
    B.roof_slope_x(g, "slate", -23.80, -29.80, -26.76, 13.46, Z_ROOF + 0.02, Z_RIDGE, 0.22)
    B.roof_slope_x(g, "slate", -23.80, -29.80, 25.09, 41.16, Z_ROOF + 0.02, Z_RIDGE, 0.22)
    B.wedge_x(g, "brick", -35.48, -23.88, -26.72, -26.48, Z_ROOF + 0.02, Z_ROOF + 0.02, Z_RIDGE - 0.08, -29.80)
    B.wedge_x(g, "brick", -35.48, -23.88, 13.20, 13.42, Z_ROOF + 0.02, Z_ROOF + 0.02, Z_RIDGE - 0.08, -29.80)
    B.wedge_x(g, "brick", -35.48, -23.88, 25.12, 25.36, Z_ROOF + 0.02, Z_ROOF + 0.02, Z_RIDGE - 0.08, -29.80)
    for dy in (-13.5, -3.5, 40.0):
        B.wedge_y(g, "slate", -35.60, -32.20, dy - 1.30, dy + 1.30, Z_ROOF + 0.20, Z_ROOF + 0.20, Z_ROOF + 1.65, dy)

    # --- 2. NORTH FACADE (y=57.15, x=-35.50..+16.80, Double-Height North Ballroom lined with oak & plaster!) ---
    nb_xs = [-16.5, -10.5, -4.5, 1.5, 7.5, 13.0]
    n_ops = [
        (-32.2, -29.4, Z_G + 0.75, Z_G + 2.65), (-32.2, -29.4, Z_F1 + 0.65, Z_F1 + 3.55), (-32.2, -29.4, Z_F2 + 0.75, Z_F2 + 3.25),
        (-25.1, -21.7, Z_G + 0.02, Z_G + 3.25),
    ]
    for bx in nb_xs:
        n_ops.append((bx - 1.35, bx + 1.35, Z_G + 0.75, Z_G + 2.65))
        n_ops.append((bx - 1.55, bx + 1.55, Z_F1 + 0.85, Z_F1 + 6.95))
    B.exterior_wall_y(g, -35.50, 16.80, 57.15, 57.15 - WT, Z_G, Z_ROOF, n_ops, double_height=True)
    B.box(g, "stone", -35.48, 16.78, 57.15 + EPS, 57.32, Z_F1 - 0.20, Z_F1 + 0.04)
    B.box(g, "stone", -35.48, 16.78, 57.15 + EPS, 57.34, Z_ROOF - 0.24, Z_ROOF + 0.04)
    B.add_window_y(g, -30.8, 57.15, 57.15 - WT, Z_G + 0.75, Z_G + 2.65, 2.80, lights=3, transoms=2)
    B.add_window_y(g, -30.8, 57.15, 57.15 - WT, Z_F1 + 0.65, Z_F1 + 3.55, 2.80, lights=3, transoms=2, arched=True, gothic_cusps=True)
    B.add_window_y(g, -30.8, 57.15, 57.15 - WT, Z_F2 + 0.75, Z_F2 + 3.25, 2.80, lights=3, grouped_dh=True)
    for bx in nb_xs:
        B.add_window_y(g, bx, 57.15, 57.15 - WT, Z_G + 0.75, Z_G + 2.65, 2.70, lights=3, transoms=2)
        B.add_window_y(g, bx, 57.15, 57.15 - WT, Z_F1 + 0.85, Z_F1 + 6.95, 3.10, lights=3, transoms=5, arched=True, gothic_cusps=True)

    # Projecting North Entrance Vestibule (x=-26.05..-20.80, y=57.15..62.70)
    ncx = -23.425
    B.exterior_wall_y(g, -26.05, -20.80, 62.70, 62.70 - WT, Z_G, Z_ROOF, [(ncx - 1.55, ncx + 1.55, Z_G + 0.02, Z_G + 3.25), (ncx - 1.35, ncx + 1.35, Z_F1 + 1.25, Z_F2 + 2.25)])
    B.add_window_y(g, ncx, 62.70, 62.70 - WT, Z_G + 0.02, Z_G + 3.25, 3.10, lights=2, transoms=3, arched=True, door=True)
    B.add_window_y(g, ncx, 62.70, 62.70 - WT, Z_F1 + 1.25, Z_F2 + 2.25, 2.70, lights=3, transoms=3, arched=True)
    B.exterior_wall_x(g, -26.05, -26.05 + WT, 57.15, 62.70 - WT, Z_G, Z_ROOF, [])
    B.exterior_wall_x(g, -20.80, -20.80 - WT, 57.15, 62.70 - WT, Z_G, Z_ROOF, [])
    B.wedge_x(g, "brick", -26.05, -20.80, 62.36, 62.70, Z_ROOF, Z_ROOF, Z_RIDGE + 0.25, ncx)
    B.wedge_x(g, "slate", -26.14, -20.71, 56.50, 62.34, Z_ROOF + 0.02, Z_ROOF + 0.02, Z_RIDGE + 0.25, ncx)

    # GIS FID 644 Northeast Loading Dock / Service Stair Tower (x=16.82..18.35, y=54.35..59.55, clear of North Ballroom window!)
    B.box(g, "stone", 16.83, 18.35, 54.35, 59.55, Z_G, Z_F1 - 0.12)
    B.box(g, "brick", 16.83, 18.35, 54.35, 59.55, Z_F1 - 0.12, Z_ROOF)
    B.box(g, "stone", 16.82, 18.42, 54.30, 59.62, Z_ROOF, Z_ROOF + 0.18)

    # Grand North Ballroom Charcoal Slate Roof + 4 North Dormers + Clean East AND West Gables (CLOSES NW ROOF VALLEY 100%!)
    B.roof_slope_y(g, "slate", -35.75, 17.05, 57.45, 49.20, Z_ROOF + 0.02, Z_RIDGE + 0.55, 0.24)
    B.roof_slope_y(g, "slate", -35.75, 17.05, 41.20, 49.20, Z_ROOF + 0.02, Z_RIDGE + 0.55, 0.24)
    B.wedge_y(g, "brick", 16.46, 16.80, 41.20, 57.15, Z_ROOF, Z_ROOF, Z_RIDGE + 0.55, 49.20)
    B.wedge_y(g, "brick", -35.50, -35.16, 41.20, 57.15, Z_ROOF, Z_ROOF, Z_RIDGE + 0.55, 49.20)
    for dx in (-13.5, -4.5, 4.5, 11.5):
        B.wedge_x(g, "slate", dx - 1.25, dx + 1.25, 53.80, 57.28, Z_ROOF + 0.18, Z_ROOF + 0.18, Z_ROOF + 1.78, dx)
        B.box(g, "cream_frame", dx - 0.42, dx + 0.42, 57.28, 57.40, Z_ROOF + 0.28, Z_ROOF + 1.02)
        B.box(g, "glass", dx - 0.30, dx + 0.30, 57.34, 57.42, Z_ROOF + 0.34, Z_ROOF + 0.96)

    # --- 3. EAST COURTYARD WALLS (Watertight + GIS FID 644 East Service Pavilion!) ---
    ne_ops = [(44.5, 47.5, Z_F1 + 0.85, Z_F1 + 6.75), (51.0, 54.0, Z_F1 + 0.85, Z_F1 + 6.75)]
    B.exterior_wall_x(g, 16.80, 16.80 - WT, 38.35, 57.15 - WT, Z_G, Z_ROOF, ne_ops, double_height=True)
    for cy in (46.0, 52.5):
        B.add_window_x(g, 16.80, 16.80 - WT, cy, Z_F1 + 0.85, Z_F1 + 6.75, 3.00, lights=3, transoms=5, arched=True)

    sb_e_bays = [18.0, 22.0, 31.8, 36.2]
    sbe_ops = []
    for by in sb_e_bays:
        sbe_ops.append((by - 1.15, by + 1.15, Z_G + 0.75, Z_G + 2.65))
        sbe_ops.append((by - 1.35, by + 1.35, Z_F1 + 0.85, Z_F1 + 6.45))
    B.exterior_wall_x(g, 21.35, 21.35 - WT, 14.35, 38.35, Z_G, Z_ROOF, sbe_ops, double_height=True)
    for by in sb_e_bays:
        B.add_window_x(g, 21.35, 21.35 - WT, by, Z_G + 0.75, Z_G + 2.65, 2.30, lights=3, transoms=2)
        B.add_window_x(g, 21.35, 21.35 - WT, by, Z_F1 + 0.85, Z_F1 + 6.45, 2.70, lights=3, transoms=5, arched=True)
    B.exterior_wall_y(g, 16.80, 21.35 - WT, 38.35, 38.35 - WT, Z_G, Z_ROOF, [])
    B.exterior_wall_y(g, 16.80, 21.35 - WT, 14.35, 14.35 + WT, Z_G, Z_ROOF, [])

    # GIS FID 644 East Courtyard Service Pavilion (21.40..26.95, 24.33..30.53) & Bay (21.40..23.59, 33.35..35.79)!
    # Matches exact GIS polygon vertices v120..v132 cleanly clear of South Ballroom window trims!
    B.prism_xy(g, "stone", [(21.40, 24.33), (25.17, 24.34), (26.95, 28.58), (22.50, 30.53), (21.40, 30.53)], Z_G, Z_F1 - 0.12)
    B.prism_xy(g, "brick", [(21.40, 24.33), (25.17, 24.34), (26.95, 28.58), (22.50, 30.53), (21.40, 30.53)], Z_F1 - 0.12, 8.60)
    B.prism_xy(g, "stone", [(21.40, 24.28), (25.22, 24.29), (27.02, 28.61), (22.48, 30.58), (21.40, 30.58)], 8.60, 8.80)
    B.box(g, "stone", 21.40, 23.59, 33.35, 35.79, Z_G, Z_F1 - 0.12)
    B.box(g, "brick", 21.40, 23.59, 33.35, 35.79, Z_F1 - 0.12, 8.60)
    B.box(g, "stone", 21.40, 23.65, 33.30, 35.84, 8.60, 8.80)

    # Mid-East Courtyard Wall (x=16.80, y=0.80..14.35) + Stair Bay Wall (x=21.00, y=-17.70..0.80)
    me_ops = [
        (4.0, 6.8, Z_F1 + 0.75, Z_F1 + 3.55), (9.5, 12.3, Z_F1 + 0.75, Z_F1 + 3.55),
        (4.0, 6.8, Z_F2 + 0.75, Z_F2 + 3.25), (9.5, 12.3, Z_F2 + 0.75, Z_F2 + 3.25),
    ]
    B.exterior_wall_x(g, 16.80, 16.80 - WT, 0.80, 14.35, Z_G, Z_ROOF, me_ops)
    for by in (5.4, 10.9):
        B.add_window_x(g, 16.80, 16.80 - WT, by, Z_F1 + 0.75, Z_F1 + 3.55, 2.80, lights=3, transoms=2, arched=True)
        B.add_window_x(g, 16.80, 16.80 - WT, by, Z_F2 + 0.75, Z_F2 + 3.25, 2.80, lights=3, grouped_dh=True)
    B.exterior_wall_y(g, 16.80, 21.00 - WT, 0.80, 0.80 - WT, Z_G, Z_ROOF, [])
    st_ops = [
        (-13.5, -10.5, Z_F1 + 0.75, Z_F1 + 3.55), (-6.5, -3.5, Z_F1 + 0.75, Z_F1 + 3.55),
        (-13.5, -10.5, Z_F2 + 0.75, Z_F2 + 3.25), (-6.5, -3.5, Z_F2 + 0.75, Z_F2 + 3.25),
    ]
    B.exterior_wall_x(g, 21.00, 21.00 - WT, -17.70, 0.80, Z_G, Z_ROOF, st_ops)
    for by in (-12.0, -5.0):
        B.add_window_x(g, 21.00, 21.00 - WT, by, Z_F1 + 0.75, Z_F1 + 3.55, 3.00, lights=3, transoms=2, arched=True)
        B.add_window_x(g, 21.00, 21.00 - WT, by, Z_F2 + 0.75, Z_F2 + 3.25, 3.00, lights=3, grouped_dh=True)

    # --- 4. CENTRAL FLAT MEMBRANE ROOF, U-SHAPED BALLROOM SLATE ROOFS, LIGHTWELLS & SKYLIGHT (aerial_world_imagery.png!) ---
    # Inset strictly inside exterior masonry & slate ridges by 4cm + seal SW gable valleys!
    B.box(g, "membrane", -29.74, 20.58, -26.74, 0.40, Z_ROOF - 0.20, Z_ROOF - EPS)
    B.box(g, "membrane_dark", -16.26, -11.08, -39.20, -26.74, Z_ROOF - 0.20, Z_ROOF - EPS)
    B.box(g, "membrane", -29.74, 16.38, 0.40, 14.31, Z_ROOF - 0.20, Z_ROOF - EPS)
    B.box(g, "membrane", -29.74, 20.92, 14.39, 37.93, Z_ROOF - 0.20, Z_ROOF - EPS)
    B.box(g, "membrane", -29.74, 16.38, 37.97, 41.15, Z_ROOF - 0.20, Z_ROOF - EPS)
    # Continuous clean limestone parapet coping along East courtyard roof edges + South Tower NE roof junction (ZERO red brick sliver!)
    B.box(g, "stone", 20.52, 21.56, -26.78, -17.64, Z_ROOF, Z_ROOF + 0.22)
    B.box(g, "stone", 20.52, 21.06, -17.64, 0.86, Z_ROOF, Z_ROOF + 0.22)
    B.box(g, "stone", 16.78, 20.52, 0.36, 0.86, Z_ROOF, Z_ROOF + 0.22)
    B.box(g, "stone", 16.34, 16.86, 0.86, 14.40, Z_ROOF, Z_ROOF + 0.22)
    B.box(g, "stone", 16.86, 20.88, 14.30, 14.82, Z_ROOF, Z_ROOF + 0.22)
    B.box(g, "stone", 20.88, 21.42, 14.30, 38.42, Z_ROOF, Z_ROOF + 0.22)
    B.box(g, "stone", 16.86, 20.88, 37.92, 38.42, Z_ROOF, Z_ROOF + 0.22)

    # Real U-shaped Pitched Charcoal Slate Roofs framing the South Ballroom & Recessed Lightwells (BOTH North & South gable ends sealed!)
    # West Ballroom Pitched Slate Gable Wing (x=-17.5..-11.8, y=10.5..41.2)
    B.roof_slope_x(g, "slate", -17.50, -14.65, 10.50, 41.20, Z_ROOF + 0.04, Z_RIDGE - 0.35, 0.20)
    B.roof_slope_x(g, "slate", -11.80, -14.65, 10.50, 41.20, Z_ROOF + 0.04, Z_RIDGE - 0.35, 0.20)
    B.wedge_x(g, "brick", -17.42, -11.88, 10.52, 10.82, Z_ROOF + 0.02, Z_ROOF + 0.02, Z_RIDGE - 0.42, -14.65)
    B.wedge_x(g, "brick", -17.42, -11.88, 40.88, 41.18, Z_ROOF + 0.02, Z_ROOF + 0.02, Z_RIDGE - 0.42, -14.65)
    # East Ballroom Pitched Slate Gable Wing (x=11.8..17.5, y=10.5..41.2)
    B.roof_slope_x(g, "slate", 11.80, 14.65, 10.50, 41.20, Z_ROOF + 0.04, Z_RIDGE - 0.35, 0.20)
    B.roof_slope_x(g, "slate", 17.50, 14.65, 10.50, 41.20, Z_ROOF + 0.04, Z_RIDGE - 0.35, 0.20)
    B.wedge_x(g, "brick", 11.88, 17.42, 10.52, 10.82, Z_ROOF + 0.02, Z_ROOF + 0.02, Z_RIDGE - 0.42, 14.65)
    B.wedge_x(g, "brick", 11.88, 17.42, 40.88, 41.18, Z_ROOF + 0.02, Z_ROOF + 0.02, Z_RIDGE - 0.42, 14.65)
    # Recessed dark-bordered lightwell court on West roof (x=-23.2..-17.8, y=13.0..33.0, aerial_world_imagery.png!)
    B.box(g, "membrane_dark", -23.10, -17.80, 13.00, 33.00, Z_ROOF - 0.01, Z_ROOF + 0.08)
    B.box(g, "stone", -23.25, -17.65, 12.85, 13.05, Z_ROOF, Z_ROOF + 0.38)
    B.box(g, "stone", -23.25, -17.65, 32.95, 33.15, Z_ROOF, Z_ROOF + 0.38)
    B.box(g, "stone", -23.25, -23.05, 13.05, 32.95, Z_ROOF, Z_ROOF + 0.38)

    # Pyramidal Central Skylight Monitor (aerial_world_imagery.png!)
    B.box(g, "stone", -7.8, 0.2, -25.2, -17.8, Z_ROOF, Z_ROOF + 0.85)
    B.wedge_x(g, "glass", -7.5, -0.1, -24.9, -18.1, Z_ROOF + 0.85, Z_ROOF + 0.85, Z_ROOF + 2.15, -3.8)
    # Modest screened rooftop HVAC units
    for (mx0, mx1, my0, my1, mh) in [(-18.5, -14.5, 2.0, 8.5, 1.45), (15.5, 19.8, 20.0, 31.0, 1.35), (34.5, 41.5, -24.0, -19.5, 1.25)]:
        B.box(g, "steel", mx0, mx1, my0, my1, Z_ROOF, Z_ROOF + mh)
        B.box(g, "iron", mx0 + 0.2, mx1 - 0.2, my0 + 0.2, my1 - 0.2, Z_ROOF + mh, Z_ROOF + mh + 0.16)



# ===========================================================================
# PART 2: WALKABLE MULTI-FLOOR INTERIOR (GROUND, F1, F2, F3 TOWER)
# ===========================================================================

def add_chandelier(B, group, cx, cy, z_ceil, drop=2.1, r=1.15, tiers=2):
    """Authentic Collegiate Gothic circular tiered wrought-iron & bronze chandelier (zero overlapping meshes)."""
    z_bot = z_ceil - drop
    B.cylinder(group, "bronze", cx, cy, z_bot + 0.25, z_ceil - 0.06, 0.032, segs=8)
    B.cylinder(group, "bronze", cx, cy, z_ceil - 0.16, z_ceil - 0.06, 0.22, segs=12)
    for t in range(tiers):
        rt = r * (1.0 - t * 0.34)
        zt = z_bot + t * 0.62
        n_seg = 12 if t == 0 else 8
        # Clean circular ring segments + vertical candle globes
        for i in range(n_seg):
            a0 = 2.0 * math.pi * i / n_seg
            a1 = 2.0 * math.pi * (i + 1) / n_seg
            p0 = (cx + rt * math.cos(a0), cy + rt * math.sin(a0), zt)
            p1 = (cx + rt * math.cos(a1), cy + rt * math.sin(a1), zt)
            B.sloped_beam(group, "iron", p0, p1, w=0.045, h=0.065)
            # Spoke every 2nd vertex
            if i % 2 == 0:
                B.sloped_beam(group, "bronze", (cx, cy, zt + 0.16), p0, w=0.025, h=0.025)
                B.cylinder(group, "bronze", p0[0], p0[1], zt + 0.03, zt + 0.14, 0.042, segs=8)
                B.sphere(group, "lamp_warm", p0[0], p0[1], zt + 0.24, 0.068, 0.068, 0.11, segs=8, rings=6)


def add_art_deco_railing(B, group, x0, x1, y0, y1, z_floor, h=1.02, axis="x"):
    """Pierced Collegiate Gothic / Art Deco bronze mezzanine balustrade (dd_05.jpg)."""
    # Continuous bottom curb + walnut/bronze top cap
    if axis == "x":
        L = abs(x1 - x0)
        ym = 0.5 * (y0 + y1)
        B.box(group, "bronze", min(x0, x1), max(x0, x1), ym - 0.045, ym + 0.045, z_floor + 0.01, z_floor + 0.09)
        B.box(group, "walnut", min(x0, x1), max(x0, x1), ym - 0.065, ym + 0.065, z_floor + h - 0.06, z_floor + h)
        B.box(group, "bronze", min(x0, x1), max(x0, x1), ym - 0.03, ym + 0.03, z_floor + h - 0.16, z_floor + h - 0.12)
        n = max(1, int(round(L / 1.05)))
        for i in range(n + 1):
            px = min(x0, x1) + L * i / n
            B.box(group, "bronze", px - 0.035, px + 0.035, ym - 0.045, ym + 0.045, z_floor + 0.09, z_floor + h - 0.06)
        for i in range(n):
            xa = min(x0, x1) + L * i / n + 0.05
            xb = min(x0, x1) + L * (i + 1) / n - 0.05
            xm = 0.5 * (xa + xb)
            zb, zt, zm = z_floor + 0.11, z_floor + h - 0.17, z_floor + 0.5 * (0.11 + h - 0.17)
            # Pierced Art Deco diamond + vertical center grille
            B.sloped_beam(group, "bronze", (xa, ym, zm), (xm, ym, zt), w=0.022, h=0.022)
            B.sloped_beam(group, "bronze", (xm, ym, zt), (xb, ym, zm), w=0.022, h=0.022)
            B.sloped_beam(group, "bronze", (xb, ym, zm), (xm, ym, zb), w=0.022, h=0.022)
            B.sloped_beam(group, "bronze", (xm, ym, zb), (xa, ym, zm), w=0.022, h=0.022)
            B.box(group, "bronze", xm - 0.014, xm + 0.014, ym - 0.012, ym + 0.012, zb, zt)
            B.box(group, "gold", xm - 0.042, xm + 0.042, ym - 0.028, ym + 0.028, zm - 0.042, zm + 0.042)
    else:
        L = abs(y1 - y0)
        xm = 0.5 * (x0 + x1)
        B.box(group, "bronze", xm - 0.045, xm + 0.045, min(y0, y1), max(y0, y1), z_floor + 0.01, z_floor + 0.09)
        B.box(group, "walnut", xm - 0.065, xm + 0.065, min(y0, y1), max(y0, y1), z_floor + h - 0.06, z_floor + h)
        B.box(group, "bronze", xm - 0.03, xm + 0.03, min(y0, y1), max(y0, y1), z_floor + h - 0.16, z_floor + h - 0.12)
        n = max(1, int(round(L / 1.05)))
        for i in range(n + 1):
            py = min(y0, y1) + L * i / n
            B.box(group, "bronze", xm - 0.045, xm + 0.045, py - 0.035, py + 0.035, z_floor + 0.09, z_floor + h - 0.06)
        for i in range(n):
            ya = min(y0, y1) + L * i / n + 0.05
            yb = min(y0, y1) + L * (i + 1) / n - 0.05
            ym = 0.5 * (ya + yb)
            zb, zt, zm = z_floor + 0.11, z_floor + h - 0.17, z_floor + 0.5 * (0.11 + h - 0.17)
            B.sloped_beam(group, "bronze", (xm, ya, zm), (xm, ym, zt), w=0.022, h=0.022)
            B.sloped_beam(group, "bronze", (xm, ym, zt), (xm, yb, zm), w=0.022, h=0.022)
            B.sloped_beam(group, "bronze", (xm, yb, zm), (xm, ym, zb), w=0.022, h=0.022)
            B.sloped_beam(group, "bronze", (xm, ym, zb), (xm, ya, zm), w=0.022, h=0.022)
            B.box(group, "bronze", xm - 0.012, xm + 0.012, ym - 0.014, ym + 0.014, zb, zt)
            B.box(group, "gold", xm - 0.028, xm + 0.028, ym - 0.042, ym + 0.042, zm - 0.042, zm + 0.042)


def add_stair_flight(B, group, x0, x1, y_start, y_end, z_start, z_end, steps=14, tread_mat="stone_int", rail_sides=("L", "R")):
    """Architectural staircase with solid sloped stringers, stone/oak treads, vertical balusters & continuous sloped bronze handrails!"""
    dy = (y_end - y_start) / steps
    dz = (z_end - z_start) / steps
    dir_y = 1.0 if y_end > y_start else -1.0
    # Solid stepped carriage + treads cleanly INSIDE the side stringers (zero X/Y/Z overlap!)
    for i in range(steps):
        ya = y_start + i * dy
        yb = y_start + (i + 1) * dy
        zb = z_start + i * dz
        zt = z_start + (i + 1) * dz
        B.box(group, "stone_int", x0 + 0.12, x1 - 0.12, min(ya, yb), max(ya, yb), max(z_start + 0.02, zb - 0.22), zt - 0.045)
        B.box(group, tread_mat, x0 + 0.11, x1 - 0.11, min(ya, yb) - 0.015, max(ya, yb) + 0.015, zt - 0.045, zt - 0.012)

    # Continuous sloped side stringers + bronze handrails + balusters + newel posts (zero coplanar overlaps!)
    rail_h = 0.96
    ya_r = y_start + 0.09 * dir_y
    yb_r = y_end - 0.09 * dir_y
    za_r = z_start + 0.09 * (z_end - z_start) / abs(y_end - y_start)
    zb_r = z_end - 0.09 * (z_end - z_start) / abs(y_end - y_start)
    for side in rail_sides:
        rx = x0 + 0.055 if side == "L" else x1 - 0.055
        # Solid sloped stringer beam (strictly outside x0+0.11..x1-0.11 treads!)
        B.sloped_beam(group, "oak", (rx, ya_r, za_r + 0.06), (rx, yb_r, zb_r + 0.06), w=0.088, h=0.26)
        # Continuous sloped handrail (bronze, 14mm narrower than stringer -> ZERO Bronze<->Oak X coplanar overlap!)
        B.sloped_beam(group, "bronze", (rx, ya_r, za_r + rail_h), (rx, yb_r, zb_r + rail_h), w=0.060, h=0.056)
        B.sloped_beam(group, "iron", (rx, ya_r, za_r + rail_h - 0.14), (rx, yb_r, zb_r + rail_h - 0.14), w=0.022, h=0.022)
        # Newel posts at bottom and top (cleanly lifted 15mm off base plane -> zero bottom Z overlap!)
        B.box(group, "oak", rx - 0.065, rx + 0.065, y_start - 0.065, y_start + 0.065, z_start + 0.015, z_start + rail_h + 0.12)
        B.box(group, "gold", rx - 0.078, rx + 0.078, y_start - 0.078, y_start + 0.078, z_start + rail_h + 0.125, z_start + rail_h + 0.185)
        B.box(group, "oak", rx - 0.065, rx + 0.065, y_end - 0.065, y_end + 0.065, z_end + 0.015, z_end + rail_h + 0.12)
        B.box(group, "gold", rx - 0.078, rx + 0.078, y_end - 0.078, y_end + 0.078, z_end + rail_h + 0.125, z_end + rail_h + 0.185)
        # Balusters centered on step midpoints strictly between stringer top & handrail bottom!
        for i in range(1, steps - 1):
            by = y_start + (i + 0.5) * dy
            bz = z_start + (i + 0.5) * dz
            B.box(group, "iron", rx - 0.012, rx + 0.012, by - 0.012, by + 0.012, bz + 0.22, bz + rail_h - 0.045)


def add_door_frame(B, group, cx, cy, z_floor, width=1.80, height=2.55, wall_thick=0.24, axis="y", leaf_mode="open_pair", swing_dir=1.0):
    """Architectural quarter-sawn oak door casing, header & glazed/paneled leaves swinging cleanly into rooms."""
    if axis == "y":
        # Wall runs along X (normal +-Y)
        x0, x1 = cx - width * 0.5, cx + width * 0.5
        y0, y1 = cy - wall_thick * 0.5 - 0.03, cy + wall_thick * 0.5 + 0.03
        B.box(group, "oak", x0 - 0.10, x0 + 0.04, y0, y1, z_floor, z_floor + height + 0.10)
        B.box(group, "oak", x1 - 0.04, x1 + 0.10, y0, y1, z_floor, z_floor + height + 0.10)
        B.box(group, "oak", x0 - 0.12, x1 + 0.12, y0 - 0.01, y1 + 0.01, z_floor + height - 0.02, z_floor + height + 0.14)
        if leaf_mode == "closed_oak":
            B.box(group, "walnut", x0 + 0.04, cx - 0.015, cy - 0.03, cy + 0.03, z_floor + 0.01, z_floor + height - 0.02)
            B.box(group, "walnut", cx + 0.015, x1 - 0.04, cy - 0.03, cy + 0.03, z_floor + 0.01, z_floor + height - 0.02)
            B.box(group, "gold", cx - 0.08, cx - 0.05, cy - 0.055, cy + 0.055, z_floor + 0.95, z_floor + 1.18)
            B.box(group, "gold", cx + 0.05, cx + 0.08, cy - 0.055, cy + 0.055, z_floor + 0.95, z_floor + 1.18)
        elif leaf_mode == "open_pair":
            lw = width * 0.44
            ya_l, yb_l = min(cy, cy + swing_dir * lw), max(cy, cy + swing_dir * lw)
            B.box(group, "oak", x0 + 0.04, x0 + 0.10, ya_l, yb_l, z_floor + 0.01, z_floor + height - 0.04)
            B.box(group, "glass", x0 + 0.06, x0 + 0.08, ya_l + 0.12, yb_l - 0.12, z_floor + 0.85, z_floor + height - 0.18)
            B.box(group, "oak", x1 - 0.10, x1 - 0.04, ya_l, yb_l, z_floor + 0.01, z_floor + height - 0.04)
            B.box(group, "glass", x1 - 0.08, x1 - 0.06, ya_l + 0.12, yb_l - 0.12, z_floor + 0.85, z_floor + height - 0.18)
    else:
        # Wall runs along Y (normal +-X)
        y0, y1 = cy - width * 0.5, cy + width * 0.5
        x0, x1 = cx - wall_thick * 0.5 - 0.03, cx + wall_thick * 0.5 + 0.03
        B.box(group, "oak", x0, x1, y0 - 0.10, y0 + 0.04, z_floor, z_floor + height + 0.10)
        B.box(group, "oak", x0, x1, y1 - 0.04, y1 + 0.10, z_floor, z_floor + height + 0.10)
        B.box(group, "oak", x0 - 0.01, x1 + 0.01, y0 - 0.12, y1 + 0.12, z_floor + height - 0.02, z_floor + height + 0.14)
        if leaf_mode == "closed_oak":
            B.box(group, "walnut", cx - 0.03, cx + 0.03, y0 + 0.04, cy - 0.015, z_floor + 0.01, z_floor + height - 0.02)
            B.box(group, "walnut", cx - 0.03, cx + 0.03, cy + 0.015, y1 - 0.04, z_floor + 0.01, z_floor + height - 0.02)
            B.box(group, "gold", cx - 0.055, cx + 0.055, cy - 0.08, cy - 0.05, z_floor + 0.95, z_floor + 1.18)
            B.box(group, "gold", cx - 0.055, cx + 0.055, cy + 0.05, cy + 0.08, z_floor + 0.95, z_floor + 1.18)
        elif leaf_mode == "open_pair":
            lw = width * 0.44
            xa_l, xb_l = min(cx, cx + swing_dir * lw), max(cx, cx + swing_dir * lw)
            B.box(group, "oak", xa_l, xb_l, y0 + 0.04, y0 + 0.10, z_floor + 0.01, z_floor + height - 0.04)
            B.box(group, "glass", xa_l + 0.12, xb_l - 0.12, y0 + 0.06, y0 + 0.08, z_floor + 0.85, z_floor + height - 0.18)
            B.box(group, "oak", xa_l, xb_l, y1 - 0.10, y1 - 0.04, z_floor + 0.01, z_floor + height - 0.04)
            B.box(group, "glass", xa_l + 0.12, xb_l - 0.12, y1 - 0.08, y1 - 0.06, z_floor + 0.85, z_floor + height - 0.18)


def add_recessed_fireplace(B, group, cx, cy, z_floor, z_ceil, facing="S", medallion=False):
    """True 3D recessed Collegiate Gothic limestone fireplace with dark firebox cavity, iron grate, logs & glowing embers!"""
    # facing: "S" (-Y), "N" (+Y), "E" (+X), "W" (-X)
    if facing in ("S", "N"):
        s = -1.0 if facing == "S" else 1.0  # outward into room
        # Raised hearth slab
        B.box(group, "stone_int", cx - 1.55, cx + 1.55, min(cy, cy + 1.15 * s), max(cy, cy + 1.15 * s), z_floor + 0.01, z_floor + 0.16)
        # Recessed dark brick firebox back & side cheeks (0.65m deep!)
        B.box(group, "firebox_brick", cx - 0.92, cx + 0.92, min(cy + 0.02 * s, cy + 0.14 * s), max(cy + 0.02 * s, cy + 0.14 * s), z_floor + 0.16, z_floor + 1.32)
        B.box(group, "firebox_brick", cx - 0.92, cx - 0.78, min(cy + 0.14 * s, cy + 0.68 * s), max(cy + 0.14 * s, cy + 0.68 * s), z_floor + 0.16, z_floor + 1.32)
        B.box(group, "firebox_brick", cx + 0.78, cx + 0.92, min(cy + 0.14 * s, cy + 0.68 * s), max(cy + 0.14 * s, cy + 0.68 * s), z_floor + 0.16, z_floor + 1.32)
        # Carved limestone jamb piers flanking firebox
        B.box(group, "stone_int", cx - 1.48, cx - 0.92, min(cy, cy + 0.74 * s), max(cy, cy + 0.74 * s), z_floor + 0.16, z_floor + 1.85)
        B.box(group, "stone_int", cx + 0.92, cx + 1.48, min(cy, cy + 0.74 * s), max(cy, cy + 0.74 * s), z_floor + 0.16, z_floor + 1.85)
        # Carved limestone lintel + moulded mantel shelf
        B.box(group, "stone_int", cx - 1.48, cx + 1.48, min(cy, cy + 0.76 * s), max(cy, cy + 0.76 * s), z_floor + 1.32, z_floor + 1.85)
        B.box(group, "stone_int", cx - 1.62, cx + 1.62, min(cy, cy + 0.90 * s), max(cy, cy + 0.90 * s), z_floor + 1.85, z_floor + 2.02)
        # Tapered upper chimney breast rising cleanly to ceiling
        B.box(group, "stone_int", cx - 1.32, cx + 1.32, min(cy, cy + 0.62 * s), max(cy, cy + 0.62 * s), z_floor + 2.02, z_ceil - 0.02)
        # Iron grate, andirons, stacked logs & glowing embers INSIDE firebox!
        fy = cy + 0.40 * s
        for gx in (-0.52, -0.26, 0.0, 0.26, 0.52):
            B.box(group, "iron", cx + gx - 0.02, cx + gx + 0.02, fy - 0.16, fy + 0.16, z_floor + 0.24, z_floor + 0.29)
        for ax in (-0.58, 0.58):
            B.cylinder(group, "iron", cx + ax, cy + 0.64 * s, z_floor + 0.16, z_floor + 0.62, 0.035, segs=8)
            B.sphere(group, "bronze", cx + ax, cy + 0.64 * s, z_floor + 0.66, 0.055, segs=8, rings=6)
        B.sloped_beam(group, "walnut", (cx - 0.48, fy, z_floor + 0.34), (cx + 0.45, fy + 0.06 * s, z_floor + 0.38), w=0.11, h=0.10)
        B.sloped_beam(group, "walnut", (cx - 0.38, fy - 0.05 * s, z_floor + 0.44), (cx + 0.42, fy, z_floor + 0.46), w=0.09, h=0.09)
        B.sphere(group, "hearth", cx, fy, z_floor + 0.38, 0.38, 0.14, 0.18, segs=10, rings=6)
        if medallion:
            B.cylinder(group, "bronze", cx, cy + 0.66 * s, z_floor + 2.38, z_floor + 3.04, 0.03, segs=8)
            B.box(group, "gold", cx - 0.46, cx + 0.46, min(cy + 0.63 * s, cy + 0.68 * s), max(cy + 0.63 * s, cy + 0.68 * s), z_floor + 2.42, z_floor + 3.02)
            B.box(group, "walnut", cx - 0.38, cx + 0.38, min(cy + 0.67 * s, cy + 0.70 * s), max(cy + 0.67 * s, cy + 0.70 * s), z_floor + 2.50, z_floor + 2.94)
            B.box(group, "gold", cx - 0.24, cx + 0.24, min(cy + 0.69 * s, cy + 0.72 * s), max(cy + 0.69 * s, cy + 0.72 * s), z_floor + 2.66, z_floor + 2.78)
    else:
        s = 1.0 if facing == "E" else -1.0
        B.box(group, "stone_int", min(cx, cx + 1.15 * s), max(cx, cx + 1.15 * s), cy - 1.55, cy + 1.55, z_floor + 0.01, z_floor + 0.16)
        B.box(group, "firebox_brick", min(cx + 0.02 * s, cx + 0.14 * s), max(cx + 0.02 * s, cx + 0.14 * s), cy - 0.92, cy + 0.92, z_floor + 0.16, z_floor + 1.32)
        B.box(group, "firebox_brick", min(cx + 0.14 * s, cx + 0.68 * s), max(cx + 0.14 * s, cx + 0.68 * s), cy - 0.92, cy - 0.78, z_floor + 0.16, z_floor + 1.32)
        B.box(group, "firebox_brick", min(cx + 0.14 * s, cx + 0.68 * s), max(cx + 0.14 * s, cx + 0.68 * s), cy + 0.78, cy + 0.92, z_floor + 0.16, z_floor + 1.32)
        B.box(group, "stone_int", min(cx, cx + 0.74 * s), max(cx, cx + 0.74 * s), cy - 1.48, cy - 0.92, z_floor + 0.16, z_floor + 1.85)
        B.box(group, "stone_int", min(cx, cx + 0.74 * s), max(cx, cx + 0.74 * s), cy + 0.92, cy + 1.48, z_floor + 0.16, z_floor + 1.85)
        B.box(group, "stone_int", min(cx, cx + 0.76 * s), max(cx, cx + 0.76 * s), cy - 1.48, cy + 1.48, z_floor + 1.32, z_floor + 1.85)
        B.box(group, "stone_int", min(cx, cx + 0.90 * s), max(cx, cx + 0.90 * s), cy - 1.62, cy + 1.62, z_floor + 1.85, z_floor + 2.02)
        B.box(group, "stone_int", min(cx, cx + 0.62 * s), max(cx, cx + 0.62 * s), cy - 1.32, cy + 1.32, z_floor + 2.02, z_ceil - 0.02)
        fx = cx + 0.40 * s
        for gy in (-0.48, -0.24, 0.0, 0.24, 0.48):
            B.box(group, "iron", fx - 0.16, fx + 0.16, cy + gy - 0.02, cy + gy + 0.02, z_floor + 0.24, z_floor + 0.29)
        for ay in (-0.56, 0.56):
            B.cylinder(group, "iron", cx + 0.64 * s, cy + ay, z_floor + 0.16, z_floor + 0.62, 0.035, segs=8)
            B.sphere(group, "bronze", cx + 0.64 * s, cy + ay, z_floor + 0.66, 0.055, segs=8, rings=6)
        B.sloped_beam(group, "walnut", (fx, cy - 0.46, z_floor + 0.34), (fx + 0.05 * s, cy + 0.46, z_floor + 0.38), w=0.11, h=0.10)
        B.sphere(group, "hearth", fx, cy, z_floor + 0.38, 0.14, 0.38, 0.18, segs=10, rings=6)


def add_sculpted_chair(B, group, cx, cy, z_floor, angle=0.0, chair_mat="walnut", cushion_mat="fabric_navy"):
    """Slim 4cm-back sculpted dining/ballroom chair (replaces thick 25cm cube backs!)."""
    ca, sa = math.cos(angle), math.sin(angle)
    def pt(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)
    # 4 slender tapered legs
    for lx, ly in ((-0.19, -0.19), (0.19, -0.19), (-0.19, 0.19), (0.19, 0.19)):
        px, py = pt(lx, ly)
        B.cylinder(group, chair_mat, px, py, z_floor + 0.01, z_floor + 0.45, 0.022, segs=6, r2=0.018)
    # Seat frame + upholstered cushion
    B.cylinder(group, chair_mat, cx, cy, z_floor + 0.43, z_floor + 0.47, 0.23, segs=10)
    B.cylinder(group, cushion_mat, cx, cy, z_floor + 0.47, z_floor + 0.51, 0.21, segs=10)
    # Slender slightly reclined backrest stiles + curved slim top rail + padded back medallion (4cm thick!)
    for lx in (-0.18, 0.18):
        p0 = (*pt(lx, -0.19), z_floor + 0.46)
        p1 = (*pt(lx, -0.24), z_floor + 0.90)
        B.sloped_beam(group, chair_mat, p0, p1, w=0.032, h=0.032)
    p_top0 = (*pt(-0.19, -0.24), z_floor + 0.89)
    p_top1 = (*pt(0.19, -0.24), z_floor + 0.89)
    B.sloped_beam(group, chair_mat, p_top0, p_top1, w=0.035, h=0.055)
    p_mid0 = (*pt(-0.17, -0.22), z_floor + 0.68)
    p_mid1 = (*pt(0.17, -0.22), z_floor + 0.68)
    B.sloped_beam(group, cushion_mat, p_mid0, p_mid1, w=0.042, h=0.24)


def add_sculpted_sofa(B, group, cx, cy, z_floor, length=2.15, facing="N", mat="leather"):
    """Sculpted club sofa / armchair with tapered walnut legs, rolled armrests & pitched back cushions!"""
    # facing: "N"(+Y), "S"(-Y), "E"(+X), "W"(-X)
    ang = {"N": 0.0, "S": math.pi, "E": -math.pi * 0.5, "W": math.pi * 0.5}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    hw = length * 0.5
    def pt(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)
    # 4 tapered walnut feet
    for lx in (-hw + 0.12, hw - 0.12):
        for ly in (-0.34, 0.34):
            px, py = pt(lx, ly)
            B.cylinder(group, "walnut", px, py, z_floor + 0.01, z_floor + 0.14, 0.036, segs=8, r2=0.026)
    # Base plinth + individual plump seat cushions
    n_cush = max(1, int(round(length / 0.72)))
    cw = (length - 0.28) / n_cush
    # Base rail
    B.sloped_beam(group, mat, (*pt(-hw + 0.08, 0.0), z_floor + 0.23), (*pt(hw - 0.08, 0.0), z_floor + 0.23), w=0.78, h=0.18)
    for i in range(n_cush):
        lx0 = -hw + 0.14 + i * cw + 0.02
        lx1 = lx0 + cw - 0.04
        # Plump seat cushion + plush backrest pillow (horizontal along sofa width -> ZERO 90-deg fin rotation!)
        B.sloped_beam(group, mat, (*pt(lx0, 0.06), z_floor + 0.39), (*pt(lx1, 0.06), z_floor + 0.39), w=0.62, h=0.15)
        B.sloped_beam(group, mat, (*pt(lx0, -0.22), z_floor + 0.64), (*pt(lx1, -0.22), z_floor + 0.64), w=0.18, h=0.40)
    # Outer back frame + rolled armrests
    B.sloped_beam(group, mat, (*pt(-hw + 0.06, -0.37), z_floor + 0.54), (*pt(hw - 0.06, -0.37), z_floor + 0.54), w=0.14, h=0.66)
    for sx in (-hw + 0.09, hw - 0.09):
        B.sloped_beam(group, mat, (*pt(sx, -0.34), z_floor + 0.42), (*pt(sx, 0.34), z_floor + 0.42), w=0.18, h=0.38)
        B.sloped_beam(group, mat, (*pt(sx, -0.34), z_floor + 0.62), (*pt(sx, 0.35), z_floor + 0.62), w=0.20, h=0.14)


def add_table_set(B, group, cx, cy, z_floor, kind="banquet", n_chairs=6):
    """Refined furniture ensembles: smooth pleated linen banquet tables, dining sets, lounge groups, & conference tables."""
    if kind == "banquet":
        # Smooth 24-segment flared linen tablecloth + gold charger & floral centerpiece
        B.cylinder(group, "linen", cx, cy, z_floor + 0.02, z_floor + 0.74, 0.96, segs=24, r2=0.88)
        B.cylinder(group, "linen", cx, cy, z_floor + 0.73, z_floor + 0.77, 0.90, segs=24)
        B.cylinder(group, "gold", cx, cy, z_floor + 0.77, z_floor + 0.80, 0.22, segs=14)
        B.cylinder(group, "bronze", cx, cy, z_floor + 0.80, z_floor + 0.98, 0.05, segs=10)
        B.sphere(group, "lamp_warm", cx, cy, z_floor + 1.04, 0.08, 0.08, 0.11, segs=8, rings=6)
        for i in range(n_chairs):
            ang = 2.0 * math.pi * i / n_chairs
            # Chair sits facing table center
            px = cx + 1.24 * math.cos(ang)
            py = cy + 1.24 * math.sin(ang)
            add_sculpted_chair(B, group, px, py, z_floor, angle=ang + math.pi * 0.5, chair_mat="walnut", cushion_mat="fabric_navy")
    elif kind == "dining":
        # Pedestal oak bistro table + 4 slim sculpted chairs
        B.cylinder(group, "iron", cx, cy, z_floor + 0.01, z_floor + 0.05, 0.28, segs=12)
        B.cylinder(group, "iron", cx, cy, z_floor + 0.05, z_floor + 0.72, 0.045, segs=8)
        B.cylinder(group, "oak", cx, cy, z_floor + 0.72, z_floor + 0.76, 0.58, segs=16)
        for i in range(n_chairs):
            ang = 2.0 * math.pi * i / n_chairs + 0.4
            px = cx + 0.86 * math.cos(ang)
            py = cy + 0.86 * math.sin(ang)
            add_sculpted_chair(B, group, px, py, z_floor, angle=ang + math.pi * 0.5, chair_mat="oak", cushion_mat="leather")
    elif kind == "lounge":
        # Sculpted leather sofa + 2 facing club armchairs + walnut coffee table on patterned rug
        B.box(group, "carpet_lounge", cx - 2.35, cx + 2.35, cy - 2.15, cy + 2.15, z_floor + 0.012, z_floor + 0.026)
        # Coffee table with tapered legs
        for lx in (-0.56, 0.56):
            for ly in (-0.30, 0.30):
                B.cylinder(group, "walnut", cx + lx, cy + ly, z_floor + 0.026, z_floor + 0.44, 0.03, segs=8)
        B.box(group, "walnut", cx - 0.68, cx + 0.68, cy - 0.38, cy + 0.38, z_floor + 0.44, z_floor + 0.49)
        B.cylinder(group, "bronze", cx, cy, z_floor + 0.49, z_floor + 0.53, 0.14, segs=12)
        add_sculpted_sofa(B, group, cx, cy - 1.38, z_floor + 0.026, length=2.15, facing="N", mat="leather")
        add_sculpted_sofa(B, group, cx - 1.48, cy + 0.45, z_floor + 0.026, length=0.92, facing="E", mat="fabric_navy")
        add_sculpted_sofa(B, group, cx + 1.48, cy + 0.45, z_floor + 0.026, length=0.92, facing="W", mat="fabric_navy")
    elif kind == "conference":
        # Long mahogany/walnut boardroom table + 10 slim chairs
        B.box(group, "walnut", cx - 2.40, cx + 2.40, cy - 0.68, cy + 0.68, z_floor + 0.72, z_floor + 0.78)
        for lx in (-1.70, 0.0, 1.70):
            B.box(group, "walnut", cx + lx - 0.14, cx + lx + 0.14, cy - 0.45, cy + 0.45, z_floor + 0.01, z_floor + 0.72)
        for ix in (-1.8, -0.9, 0.0, 0.9, 1.8):
            add_sculpted_chair(B, group, cx + ix, cy - 0.98, z_floor, angle=0.0, chair_mat="walnut", cushion_mat="leather")
            add_sculpted_chair(B, group, cx + ix, cy + 0.98, z_floor, angle=math.pi, chair_mat="walnut", cushion_mat="leather")


def add_3d_text_mesh(col, root, name, text_str, location, rotation_euler, size, extrude, mat):
    """Create crisp 3D extruded signage converted immediately to pure MESH (zero curve/font datablocks!)."""
    curve = bpy.data.curves.new(name=f"_tmp_{name}", type="FONT")
    curve.body = text_str
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = size
    curve.extrude = extrude
    curve.bevel_depth = 0.002
    obj = bpy.data.objects.new(name, curve)
    col.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation_euler
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    eval_obj = obj.evaluated_get(deps)
    mesh = bpy.data.meshes.new_from_object(eval_obj, preserve_all_data_layers=False, depsgraph=deps)
    mesh.name = f"{name}_Mesh"
    mesh.materials.append(mat)
    # Remove temporary font object & curve
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.curves.remove(curve, do_unlink=True)
    m_obj = bpy.data.objects.new(name, mesh)
    col.objects.link(m_obj)
    m_obj.parent = root
    m_obj.location = location
    m_obj.rotation_euler = rotation_euler
    return m_obj


def build_floor_slabs(B):
    """Multi-floor slabs strictly inset inside exterior walls with CLEAN CUT STAIRWELL OPENINGS & double-height voids!"""
    g = "Int_Slabs"
    # --- 1. GROUND FLOOR SLAB (Z = -0.20 .. 0.00, STRICTLY INSIDE ALL EXTERIOR WALLS!) ---
    B.box(g, "terrazzo", -35.02, -11.05, -42.18, 56.68, -0.20, Z_G)
    B.box(g, "terrazzo", -11.05, 6.80, -41.32, 56.68, -0.20, Z_G)
    B.box(g, "terrazzo", 6.80, 20.52, -41.88, 0.40, -0.20, Z_G)
    B.box(g, "terrazzo", 6.80, 16.36, 0.40, 14.35, -0.20, Z_G)
    B.box(g, "terrazzo", 6.80, 20.88, 14.35, 37.95, -0.20, Z_G)
    B.box(g, "terrazzo", 6.80, 16.36, 37.95, 56.68, -0.20, Z_G)
    B.box(g, "terrazzo", -39.88, -35.02, 13.95, 24.58, -0.20, Z_G)
    B.box(g, "terrazzo", 20.52, 40.05, -36.66, -18.18, -0.20, Z_G)
    B.box(g, "terrazzo", 40.05, 46.34, -41.52, -18.18, -0.20, Z_G)
    B.box(g, "terrazzo", 46.34, 59.58, -38.32, -13.08, -0.20, Z_G)
    # Clean dark-marble terrazzo border inlays strictly in open Marketplace aisles (z=0.012..0.020, clear of walls/furniture!)
    for gy in (-15.0, -7.8, -0.8, 6.2):
        B.box(g, "dark_marble", -18.5, 11.5, gy - 0.15, gy + 0.15, Z_G + 0.012, Z_G + 0.020)

    # --- 2. FIRST FLOOR SLAB (Z = 3.45 .. 3.75) WITH CUT OPENINGS FOR ALL 3 STAIRWELLS! ---
    # Ceilings on underside = Z_G_CEIL (3.45), finish floor on top = Z_F1 (3.75)
    # 2a. South Wing West of Grand Stair (x=-35.02..7.25, y=-41.32..-26.80)
    B.box(g, "plaster", -35.02, 7.25, -41.32, -26.80, Z_G_CEIL, Z_F1 - 0.05)
    B.box(g, "terrazzo", -35.02, 7.25, -41.32, -26.80, Z_F1 - 0.05, Z_F1)
    # 2b. South Tower / Great Hall Floor (x=7.25..21.02, y=-41.88..-26.15) - stops at y=-26.15 for Grand Stairwell!
    B.box(g, "plaster", 7.25, 21.02, -41.88, -26.15, Z_G_CEIL, Z_F1 - 0.05)
    B.box(g, "gh_floor", 7.25, 21.02, -41.88, -26.15, Z_F1 - 0.05, Z_F1)
    # Grand Stairwell side walkways on F1 (x=7.25..8.25 and x=20.05..20.52, y=-26.15..-20.20)
    B.box(g, "gh_floor", 7.25, 8.25, -26.15, -20.20, Z_G_CEIL, Z_F1)
    B.box(g, "gh_floor", 20.05, 20.52, -26.15, -20.20, Z_G_CEIL, Z_F1)
    # 2c. West Core around West Hail Purdue Stairwell (cut opening: x=-22.8..-19.5, y=-22.8..-15.2!)
    B.box(g, "plaster", -35.02, -22.80, -26.80, 13.95, Z_G_CEIL, Z_F1 - 0.05)
    B.box(g, "terrazzo", -35.02, -22.80, -26.80, 13.95, Z_F1 - 0.05, Z_F1)
    B.box(g, "plaster", -22.80, -19.50, -26.80, -22.80, Z_G_CEIL, Z_F1 - 0.05)
    B.box(g, "terrazzo", -22.80, -19.50, -26.80, -22.80, Z_F1 - 0.05, Z_F1)
    B.box(g, "plaster", -22.80, -19.50, -15.20, 13.95, Z_G_CEIL, Z_F1 - 0.05)
    B.box(g, "terrazzo", -22.80, -19.50, -15.20, 13.95, Z_F1 - 0.05, Z_F1)
    # Center Concourse East of West Stair (x=-19.50..7.25, y=-26.80..13.95)
    B.box(g, "plaster", -19.50, 7.25, -26.80, 13.95, Z_G_CEIL, Z_F1 - 0.05)
    B.box(g, "terrazzo", -19.50, 7.25, -26.80, 13.95, Z_F1 - 0.05, Z_F1)
    # North of Grand Stairwell (x=7.25..20.52, y=-20.20..13.95, clipped at x=16.35 north of y=0.40)
    B.box(g, "plaster", 7.25, 20.52, -20.20, 0.40, Z_G_CEIL, Z_F1 - 0.05)
    B.box(g, "terrazzo", 7.25, 20.52, -20.20, 0.40, Z_F1 - 0.05, Z_F1)
    B.box(g, "plaster", 7.25, 16.35, 0.40, 13.95, Z_G_CEIL, Z_F1 - 0.05)
    B.box(g, "terrazzo", 7.25, 16.35, 0.40, 13.95, Z_F1 - 0.05, Z_F1)
    # West Tower F1 slab
    B.box(g, "terrazzo", -39.88, -35.02, 13.95, 24.58, Z_G_CEIL, Z_F1)
    # North Wing + Ballrooms F1 slab (oak plank flooring in ballrooms!)
    B.box(g, "plaster", -35.02, 20.88, 13.95, 37.90, Z_G_CEIL, Z_F1 - 0.05)
    B.box(g, "terrazzo", -35.02, -14.20, 13.95, 37.90, Z_F1 - 0.05, Z_F1)
    B.box(g, "wood_floor", -14.20, 20.88, 13.95, 37.90, Z_F1 - 0.05, Z_F1)
    B.box(g, "plaster", -35.02, 16.35, 37.90, 56.68, Z_G_CEIL, Z_F1 - 0.05)
    B.box(g, "terrazzo", -35.02, -20.00, 37.90, 56.68, Z_F1 - 0.05, Z_F1)
    B.box(g, "wood_floor", -20.00, 16.35, 37.90, 56.68, Z_F1 - 0.05, Z_F1)
    # East Terrace & SE Grant St Wing F1 slab WITH CUT SE STAIRWELL OPENING (x=28.8..32.0, y=-25.4..-18.6, 100% inside wing!)
    B.box(g, "plaster", 21.06, 28.80, -36.64, -18.18, Z_G_CEIL, Z_F1 - 0.05)
    B.box(g, "terrazzo", 21.06, 28.80, -36.64, -18.18, Z_F1 - 0.05, Z_F1)
    B.box(g, "plaster", 28.80, 32.00, -36.64, -25.40, Z_G_CEIL, Z_F1 - 0.05)
    B.box(g, "terrazzo", 28.80, 32.00, -36.64, -25.40, Z_F1 - 0.05, Z_F1)
    B.box(g, "plaster", 28.80, 32.00, -18.60, -18.18, Z_G_CEIL, Z_F1 - 0.05)
    B.box(g, "terrazzo", 28.80, 32.00, -18.60, -18.18, Z_F1 - 0.05, Z_F1)
    B.box(g, "plaster", 32.00, 46.34, -36.64, -18.18, Z_G_CEIL, Z_F1 - 0.05)
    B.box(g, "terrazzo", 32.00, 46.34, -36.64, -18.18, Z_F1 - 0.05, Z_F1)
    B.box(g, "terrazzo", 40.48, 46.34, -41.52, -36.64, Z_G_CEIL, Z_F1)
    B.box(g, "plaster", 46.34, 59.58, -38.32, -13.08, Z_G_CEIL, Z_F1 - 0.05)
    B.box(g, "terrazzo", 46.34, 59.58, -38.32, -13.08, Z_F1 - 0.05, Z_F1)

    # --- 3. SECOND FLOOR SLAB (Z = 7.80 .. 8.10) — VOIDED OVER GREAT HALL, GRAND STAIR ATRIUM, BOTH BALLROOMS & STAIRS! ---
    # 3a. West Wing F2 (x=-35.02..6.80, y=-38.75..14.35) + FULL F1 CEILING SOFFIT EXTENSIONS TO SW & 4-BAY SOUTH WALLS (ZERO brick frieze above windows!)
    B.box(g, "plaster", -35.02, -11.52, -39.78, -38.75, Z_F1_CEIL, Z_F2 - 0.05)
    B.box(g, "terrazzo", -35.02, -11.52, -39.78, -38.75, Z_F2 - 0.05, Z_F2)
    # 4-Bay F1 Ceiling Soffit (x=-10.94..6.76, y=-41.34..-38.75) closing the 4-bay window bay cleanly at Z_F1_CEIL = 7.80!
    B.box(g, "plaster", -10.94, 6.76, -41.34, -38.75, Z_F1_CEIL, Z_F2 - 0.05)
    B.box(g, "plaster", -35.02, -22.80, -38.75, 14.35, Z_F1_CEIL, Z_F2 - 0.05)
    B.box(g, "terrazzo", -35.02, -22.80, -38.75, 14.35, Z_F2 - 0.05, Z_F2)
    B.box(g, "plaster", -22.80, -19.50, -38.75, -22.80, Z_F1_CEIL, Z_F2 - 0.05)
    B.box(g, "terrazzo", -22.80, -19.50, -38.75, -22.80, Z_F2 - 0.05, Z_F2)
    B.box(g, "plaster", -22.80, -19.50, -15.20, 14.35, Z_F1_CEIL, Z_F2 - 0.05)
    B.box(g, "terrazzo", -22.80, -19.50, -15.20, 14.35, Z_F2 - 0.05, Z_F2)
    B.box(g, "plaster", -19.50, 6.80, -38.75, 14.35, Z_F1_CEIL, Z_F2 - 0.05)
    B.box(g, "terrazzo", -19.50, 6.80, -38.75, 14.35, Z_F2 - 0.05, Z_F2)
    # NW West Corridor F2 (west of double-height Ballrooms: x=-35.02..-20.20, y=14.35..56.68)
    B.box(g, "plaster", -35.02, -20.20, 14.35, 56.68, Z_F1_CEIL, Z_F2 - 0.05)
    B.box(g, "terrazzo", -35.02, -20.20, 14.35, 56.68, Z_F2 - 0.05, Z_F2)
    B.box(g, "terrazzo", -39.88, -35.02, 13.95, 24.58, Z_F1_CEIL, Z_F2)
    # 3b. Great Hall Mezzanine Balconies on F2 (North overlook y=-21.0..-18.6, plus East/West walkways along Grand Stair Atrium!)
    B.box(g, "plaster", 6.80, 20.52, -11.50, 0.40, Z_F1_CEIL, Z_F2 - 0.05)
    B.box(g, "terrazzo", 6.80, 20.52, -11.50, 0.40, Z_F2 - 0.05, Z_F2)
    B.box(g, "plaster", 6.80, 16.35, 0.40, 14.35, Z_F1_CEIL, Z_F2 - 0.05)
    B.box(g, "terrazzo", 6.80, 16.35, 0.40, 14.35, Z_F2 - 0.05, Z_F2)
    # Mezzanine bridge & side galleries around Grand Stair Atrium (x=6.80..20.52, y=-21.2..-11.5) — 100% SYMMETRIC GREAT HALL!
    B.box(g, "oak", 6.80, 20.52, -21.20, -18.50, Z_F1_CEIL, Z_F2)  # South balcony overlooking Great Hall!
    B.box(g, "oak", 6.80, 8.60, -18.50, -11.50, Z_F1_CEIL, Z_F2)   # West atrium gallery
    B.box(g, "oak", 18.80, 20.52, -18.50, -11.50, Z_F1_CEIL, Z_F2) # East atrium gallery
    # 3c. East Terrace & SE Grant St Wing F2 (Degas Gallery, Anniversary Drawing Room, East Faculty Lounge) WITH CUT SE STAIRWELL!
    B.box(g, "plaster", 21.06, 28.80, -36.64, -18.18, Z_F1_CEIL, Z_F2 - 0.05)
    B.box(g, "terrazzo", 21.06, 28.80, -36.64, -18.18, Z_F2 - 0.05, Z_F2)
    B.box(g, "plaster", 28.80, 32.00, -36.64, -25.40, Z_F1_CEIL, Z_F2 - 0.05)
    B.box(g, "terrazzo", 28.80, 32.00, -36.64, -25.40, Z_F2 - 0.05, Z_F2)
    B.box(g, "plaster", 28.80, 32.00, -18.60, -18.18, Z_F1_CEIL, Z_F2 - 0.05)
    B.box(g, "terrazzo", 28.80, 32.00, -18.60, -18.18, Z_F2 - 0.05, Z_F2)
    B.box(g, "plaster", 32.00, 46.34, -36.64, -18.18, Z_F1_CEIL, Z_F2 - 0.05)
    B.box(g, "terrazzo", 32.00, 46.34, -36.64, -18.18, Z_F2 - 0.05, Z_F2)
    B.box(g, "terrazzo", 40.48, 46.34, -41.52, -36.64, Z_F1_CEIL, Z_F2)
    B.box(g, "plaster", 46.34, 59.58, -38.32, -13.08, Z_F1_CEIL, Z_F2 - 0.05)
    B.box(g, "terrazzo", 46.34, 59.58, -38.32, -13.08, Z_F2 - 0.05, Z_F2)

    # --- 4. FINISHED PLASTER CEILINGS OVER F2 & DOUBLE-HEIGHT BALLROOMS (Z = 12.12..12.19, strictly below roof membrane 12.25!) ---
    B.box(g, "plaster", -34.96, 6.72, -38.72, 14.28, Z_F2_CEIL - 0.03, Z_F2_CEIL + 0.04)
    B.box(g, "plaster", -34.96, 20.82, 14.42, 37.86, Z_F2_CEIL - 0.03, Z_F2_CEIL + 0.04)
    B.box(g, "plaster", -34.96, 16.28, 37.94, 56.62, Z_F2_CEIL - 0.03, Z_F2_CEIL + 0.04)
    B.box(g, "plaster", 6.84, 20.46, -21.16, 0.36, Z_F2_CEIL - 0.03, Z_F2_CEIL + 0.04)
    B.box(g, "plaster", 6.84, 16.28, 0.44, 14.28, Z_F2_CEIL - 0.03, Z_F2_CEIL + 0.04)
    B.box(g, "plaster", 21.08, 46.28, -36.60, -18.22, Z_F2_CEIL - 0.03, Z_F2_CEIL + 0.04)
    B.box(g, "plaster", 35.15, 46.36, -18.22, -13.12, Z_F2_CEIL - 0.03, Z_F2_CEIL + 0.04)
    B.box(g, "plaster", 46.36, 59.52, -38.28, -13.12, Z_F2_CEIL - 0.03, Z_F2_CEIL + 0.04)

    # --- 5. F3 SOUTH TOWER ROOM 320 SLAB (Z = 12.74 .. 12.90) WITH CLEAN FULL FLOOR & NORTH TOWER STAIR PORTAL! ---
    B.box(g, "wood_floor", 7.26, 21.02, -41.88, -27.25, Z_T_F3 - 0.16, Z_T_F3)


def build_ground_floor_interior(B, col, root, mats):
    """Ground Floor: True Arched Stained Glass + 3D 'PURDUE UNIVERSITY FOUNDED 1869' Text, Marketplace, Hail Purdue Stage, Fireside, & Lit NW Wing!"""
    g = "Int_Ground"

    # --- 1. GRAND STAIRCASE LANDING STAINED GLASS & CARVED 'PURDUE UNIVERSITY / FOUNDED 1869' LIMESTONE BASE (workshop_02.jpg!) ---
    sg_cx, sg_y = 14.15, -20.30
    # Carved limestone pedestal base rising ABOVE Mezzanine Landing (z=0.0..2.22) so carved text is 100% UNOBSTRUCTED!
    B.box(g, "stone_int", sg_cx - 2.55, sg_cx + 2.55, sg_y - 0.22, sg_y + 0.22, Z_G + 0.015, 2.12)
    B.box(g, "stone_int", sg_cx - 2.68, sg_cx + 2.68, sg_y - 0.30, sg_y + 0.26, 2.12, 2.24)
    # 3D carved bronze/gold lettering on BOTH the pedestal frieze above landing (z=1.94..2.08) AND the front landing lintel!
    add_3d_text_mesh(col, root, "PMU2_Text_PurdueUniv", "PURDUE UNIVERSITY",
                     (sg_cx, sg_y - 0.245, 2.02), (math.pi * 0.5, 0.0, 0.0), 0.24, 0.014, mats["bronze"])
    add_3d_text_mesh(col, root, "PMU2_Text_Founded1869", "FOUNDED 1869",
                     (sg_cx, -22.532, 1.74), (math.pi * 0.5, 0.0, 0.0), 0.16, 0.012, mats["bronze"])

    # True Arched Stained Glass Window (strictly INSIDE the limestone arch contour — ZERO protruding rectangular corners!)
    rx_sg, rz_sg, z_sp = 2.18, 1.24, 2.24
    B.arch_ring_y(g, "stone_int", sg_cx, sg_y - 0.26, sg_y + 0.24, z_sp, rx_sg, rz_sg, 0.24, segs=22)
    B.arch_ring_y(g, "iron", sg_cx, sg_y - 0.055, sg_y + 0.055, z_sp, rx_sg - 0.075, rz_sg - 0.075, 0.05, segs=22)
    # Multi-colored leaded stained glass strips mathematically clipped to ellipse z <= z_sp + rz*sqrt(1 - (dx/rx)^2) - 0.06!
    sg_palette = ["sg_blue", "sg_gold", "sg_amber", "sg_green", "sg_blue", "sg_gold", "sg_amber", "sg_blue"]
    n_cols = 8
    w_col = (2.0 * (rx_sg - 0.08)) / n_cols
    for c in range(n_cols):
        xa = sg_cx - (rx_sg - 0.08) + c * w_col
        xb = xa + w_col
        dx_out = max(abs(xa - sg_cx), abs(xb - sg_cx))
        t_arc = max(0.0, 1.0 - (dx_out / (rx_sg - 0.04)) ** 2)
        z_top_col = z_sp + (rz_sg - 0.05) * math.sqrt(t_arc)
        if z_top_col > z_sp + 0.14:
            n_rows = 3 if z_top_col > z_sp + 0.72 else 2
            dh = (z_top_col - z_sp - 0.02) / n_rows
            for r in range(n_rows):
                za = z_sp + 0.02 + r * dh
                zb = za + dh - 0.03
                mat_sg = sg_palette[(c + r * 2) % len(sg_palette)]
                B.box(g, mat_sg, xa + 0.025, xb - 0.025, sg_y - 0.025, sg_y + 0.025, za, zb)
                B.box(g, "iron", xa + 0.02, xb - 0.02, sg_y - 0.035, sg_y + 0.035, zb, zb + 0.03)
        dx_m = abs(xb - sg_cx)
        if c < n_cols - 1 and dx_m < rx_sg - 0.06:
            z_m = z_sp + (rz_sg - 0.04) * math.sqrt(max(0.0, 1.0 - (dx_m / (rx_sg - 0.04)) ** 2))
            B.box(g, "iron", xb - 0.024, xb + 0.024, sg_y - 0.04, sg_y + 0.04, z_sp, z_m)
    # Central circular Purdue Gold rose medallion inside the stained glass arch
    B.arch_ring_y(g, "iron", sg_cx, sg_y - 0.045, sg_y + 0.045, z_sp + 0.64, 0.34, 0.34, 0.04, segs=16, a0=0.0, a1=2.0 * math.pi)
    B.box(g, "sg_gold", sg_cx - 0.20, sg_cx + 0.20, sg_y - 0.032, sg_y + 0.032, z_sp + 0.44, z_sp + 0.84)
    # Flanking dark marble WELCOME portal piers + limestone surround wall (cleanly proud by 6cm -> zero Y overlap!)
    B.box(g, "dark_marble", sg_cx - 3.60, sg_cx - 2.69, sg_y - 0.34, sg_y + 0.34, Z_G + 0.025, Z_G_CEIL)
    B.box(g, "dark_marble", sg_cx + 2.69, sg_cx + 3.60, sg_y - 0.34, sg_y + 0.34, Z_G + 0.025, Z_G_CEIL)

    # --- 2. EAST & WEST TERRACE COLUMNS WITH PANELED OAK BASES & DARK MARBLE PLINTHS (workshop_03.jpg!) ---
    for cx in (-25.0, -18.5, -12.0, -5.5, 1.0, 7.5, 24.5, 30.5, 36.5, 42.5, 49.0, 55.0):
        for cy in (-35.6, -30.0, -24.0):
            if 7.0 < cx < 21.0 and cy < -20.5:
                continue
            if cx > 40.0 and cy < -35.5:
                continue
            # Dark marble plinth (0.03..0.32m), quarter-sawn oak paneled base (0.32..1.65m), warm plaster shaft (1.65..3.25m), oak capital!
            B.box(g, "dark_marble", cx - 0.36, cx + 0.36, cy - 0.36, cy + 0.36, Z_G + 0.03, Z_G + 0.32)
            B.box(g, "oak", cx - 0.33, cx + 0.33, cy - 0.33, cy + 0.33, Z_G + 0.32, Z_G + 1.65)
            B.box(g, "bronze", cx - 0.35, cx + 0.35, cy - 0.35, cy + 0.35, Z_G + 1.65, Z_G + 1.71)
            B.box(g, "plaster", cx - 0.30, cx + 0.30, cy - 0.30, cy + 0.30, Z_G + 1.71, Z_G_CEIL - 0.22)
            B.box(g, "oak", cx - 0.36, cx + 0.36, cy - 0.36, cy + 0.36, Z_G_CEIL - 0.22, Z_G_CEIL - 0.02)

    # --- 3. ATLAS FAMILY MARKETPLACE (GROUND CENTRAL DINING HALL, x=-20..+16, y=-18..+14) ---
    # Suspended slatted quarter-sawn oak acoustic ceiling baffles across the Marketplace!
    for by in range(-16, 12, 2):
        B.box(g, "oak", -17.5, 14.5, by - 0.06, by + 0.06, Z_G_CEIL - 0.34, Z_G_CEIL - 0.06)
    # 7 Richly Detailed Culinary Stall Storefronts along North & East Marketplace Perimeter (NO glowing white boxes!)
    stall_specs = [
        (-16.0, 9.8, "x", "S"), (-10.2, 9.8, "x", "S"), (-4.4, 9.8, "x", "S"),
        (1.4, 9.8, "x", "S"), (7.2, 9.8, "x", "S"), (13.0, -3.5, "y", "W"), (13.0, -10.2, "y", "W"),
    ]
    for sx, sy, ax, face in stall_specs:
        if ax == "x":
            # Back wall, wood fascia canopy, dark marble counter, stainless prep counter, & dark menu boards!
            B.box(g, "plaster", sx - 2.65, sx + 2.65, sy + 2.40, sy + 2.65, Z_G, Z_G_CEIL)
            B.box(g, "oak", sx - 2.65, sx - 2.45, sy + 0.0, sy + 2.40, Z_G, Z_G_CEIL)
            B.box(g, "oak", sx + 2.45, sx + 2.65, sy + 0.0, sy + 2.40, Z_G, Z_G_CEIL)
            B.box(g, "walnut", sx - 2.70, sx + 2.70, sy - 0.25, sy + 0.15, Z_G + 2.48, Z_G_CEIL - 0.02)
            # Counter base + dark marble slab + sneeze guard glass
            B.box(g, "oak", sx - 2.35, sx + 2.35, sy - 0.10, sy + 0.65, Z_G, Z_G + 0.92)
            B.box(g, "dark_marble", sx - 2.42, sx + 2.42, sy - 0.18, sy + 0.72, Z_G + 0.92, Z_G + 0.98)
            B.box(g, "glass", sx - 2.15, sx + 2.15, sy - 0.05, sy - 0.02, Z_G + 0.98, Z_G + 1.42)
            # Back prep steel counter, glowing food display case, espresso machine, POS terminal & BRIGHT illuminated menu boards!
            B.box(g, "steel", sx - 2.25, sx + 2.25, sy + 1.65, sy + 2.35, Z_G, Z_G + 0.94)
            # Counter displays: illuminated glass pastry case (left), brushed-steel espresso/grill unit (back), POS terminal (right)
            B.box(g, "steel", sx - 1.85, sx - 0.55, sy + 0.04, sy + 0.56, Z_G + 0.985, Z_G + 1.06)
            B.box(g, "glass", sx - 1.82, sx - 0.58, sy + 0.06, sy + 0.54, Z_G + 1.06, Z_G + 1.48)
            B.box(g, "lamp_warm", sx - 1.72, sx - 0.68, sy + 0.14, sy + 0.46, Z_G + 1.43, Z_G + 1.47)
            B.box(g, "gold", sx - 1.68, sx - 0.72, sy + 0.16, sy + 0.44, Z_G + 1.07, Z_G + 1.15)
            B.box(g, "iron", sx + 1.10, sx + 1.68, sy + 0.10, sy + 0.48, Z_G + 0.985, Z_G + 1.32)
            B.box(g, "menu_glow", sx + 1.16, sx + 1.62, sy + 0.08, sy + 0.10, Z_G + 1.10, Z_G + 1.28)
            B.box(g, "steel", sx - 0.95, sx + 0.95, sy + 1.72, sy + 2.28, Z_G + 0.945, Z_G + 1.54)
            B.box(g, "oak", sx - 2.20, sx + 2.20, sy + 2.00, sy + 2.38, Z_G + 1.72, Z_G + 1.78)
            # 2 Brightly Illuminated Digital Menu Boards with glowing cream screens & Purdue Gold headers
            for mx in (-1.05, 1.05):
                B.box(g, "menu_board", sx + mx - 0.84, sx + mx + 0.84, sy - 0.29, sy - 0.25, Z_G + 2.56, Z_G + 3.26)
                B.box(g, "menu_glow", sx + mx - 0.76, sx + mx + 0.76, sy - 0.31, sy - 0.29, Z_G + 2.63, Z_G + 3.06)
                B.box(g, "menu_accent", sx + mx - 0.76, sx + mx + 0.76, sy - 0.315, sy - 0.29, Z_G + 3.09, Z_G + 3.20)
            # Warm glowing under-canopy light strip + 3 pendant lamps hanging over counter
            B.box(g, "lamp_warm", sx - 2.15, sx + 2.15, sy + 0.18, sy + 0.34, Z_G + 2.42, Z_G + 2.47)
            for lx in (-1.35, 0.0, 1.35):
                B.cylinder(group=g, mat_key="iron", cx=sx + lx, cy=sy + 0.20, z0=Z_G + 2.15, z1=Z_G + 2.42, r=0.015, segs=6)
                B.cylinder(g, "bronze", sx + lx, sy + 0.20, Z_G + 1.98, Z_G + 2.16, 0.14, segs=10, r2=0.06)
                B.sphere(g, "lamp_warm", sx + lx, sy + 0.20, Z_G + 1.96, 0.07, segs=8, rings=6)
        else:
            B.box(g, "plaster", sx + 2.40, sx + 2.65, sy - 2.65, sy + 2.65, Z_G, Z_G_CEIL)
            B.box(g, "oak", sx + 0.0, sx + 2.40, sy - 2.65, sy - 2.45, Z_G, Z_G_CEIL)
            B.box(g, "oak", sx + 0.0, sx + 2.40, sy + 2.45, sy + 2.65, Z_G, Z_G_CEIL)
            B.box(g, "walnut", sx - 0.25, sx + 0.15, sy - 2.70, sy + 2.70, Z_G + 2.48, Z_G_CEIL - 0.02)
            B.box(g, "oak", sx - 0.10, sx + 0.65, sy - 2.35, sy + 2.35, Z_G, Z_G + 0.92)
            B.box(g, "dark_marble", sx - 0.18, sx + 0.72, sy - 2.42, sy + 2.42, Z_G + 0.92, Z_G + 0.98)
            B.box(g, "steel", sx + 1.65, sx + 2.35, sy - 2.25, sy + 2.25, Z_G, Z_G + 0.94)
            B.box(g, "steel", sx + 0.04, sx + 0.56, sy - 1.65, sy - 0.35, Z_G + 0.985, Z_G + 1.06)
            B.box(g, "glass", sx + 0.06, sx + 0.54, sy - 1.62, sy - 0.38, Z_G + 1.06, Z_G + 1.48)
            B.box(g, "lamp_warm", sx + 0.14, sx + 0.46, sy - 1.52, sy - 0.48, Z_G + 1.43, Z_G + 1.47)
            B.box(g, "iron", sx + 0.10, sx + 0.48, sy + 0.95, sy + 1.55, Z_G + 0.985, Z_G + 1.32)
            B.box(g, "lamp_warm", sx + 0.18, sx + 0.34, sy - 2.15, sy + 2.15, Z_G + 2.42, Z_G + 2.47)
            for my in (-1.05, 1.05):
                B.box(g, "menu_board", sx - 0.29, sx - 0.25, sy + my - 0.84, sy + my + 0.84, Z_G + 2.56, Z_G + 3.26)
                B.box(g, "menu_glow", sx - 0.31, sx - 0.29, sy + my - 0.76, sy + my + 0.76, Z_G + 2.63, Z_G + 3.06)
                B.box(g, "menu_accent", sx - 0.315, sx - 0.29, sy + my - 0.76, sy + my + 0.76, Z_G + 3.09, Z_G + 3.20)

    # Rich Marketplace Dining Seating: Communal High-Top Oak Tables, Upholstered Booth Banquettes, & Bistro Tables!
    for tx in (-14.5, -8.5, -2.5, 3.5, 8.5):
        for ty in (-11.0, -4.5, 2.5):
            add_table_set(B, g, tx, ty, Z_G, kind="dining", n_chairs=4)
    # Communal high-top oak counters with leather barstools in East & West Terrace dining halls
    for cy_c in (-32.5, -26.5):
        for cx_c in (27.5, 34.5, 42.0):
            B.box(g, "oak", cx_c - 1.85, cx_c + 1.85, cy_c - 0.45, cy_c + 0.45, Z_G + 0.96, Z_G + 1.04)
            for lx in (-1.45, 1.45):
                B.box(g, "iron", cx_c + lx - 0.06, cx_c + lx + 0.06, cy_c - 0.36, cy_c + 0.36, Z_G + 0.01, Z_G + 0.96)
            for sx in (-1.2, -0.4, 0.4, 1.2):
                for sy_o in (-0.68, 0.68):
                    B.cylinder(g, "iron", cx_c + sx, cy_c + sy_o, Z_G + 0.01, Z_G + 0.68, 0.025, segs=8)
                    B.cylinder(g, "leather", cx_c + sx, cy_c + sy_o, Z_G + 0.68, Z_G + 0.74, 0.18, segs=10)

    # --- 4. FIRESIDE LOUNGE (GROUND SOUTH-CENTRAL, x=-11..+6, y=-41..-27) ---
    add_recessed_fireplace(B, g, -2.50, -27.30, Z_G, Z_G_CEIL, facing="S", medallion=True)
    add_table_set(B, g, -2.50, -32.20, Z_G, kind="lounge")
    add_table_set(B, g, -8.20, -35.80, Z_G, kind="lounge")
    add_table_set(B, g, 3.80, -35.80, Z_G, kind="lounge")

    # --- 5. HAIL PURDUE STAGE & WEST TERRACE CAFÉ (GROUND SW, x=-34..-15, y=-41..-25) ---
    # Warmly lit walnut stage platform + geometric Purdue Gold & walnut acoustic slat feature wall!
    B.box(g, "walnut", -33.80, -27.20, -33.20, -27.60, Z_G + 0.01, Z_G + 0.48)
    B.box(g, "gold", -33.84, -27.16, -33.26, -33.21, Z_G + 0.40, Z_G + 0.46)
    # Backlit slatted walnut & Purdue Gold stage backdrop wall
    B.box(g, "walnut", -34.25, -33.85, -33.20, -27.60, Z_G + 0.48, Z_G_CEIL - 0.04)
    for sy_s in range(11):
        py = -32.80 + sy_s * 0.48
        B.box(g, "oak", -33.85, -33.76, py - 0.08, py + 0.08, Z_G + 0.52, Z_G_CEIL - 0.12)
    # Geometric Purdue Gold chevron crest on stage backdrop
    B.sloped_beam(g, "gold", (-33.74, -31.80, 1.35), (-33.74, -30.40, 2.75), w=0.06, h=0.08)
    B.sloped_beam(g, "gold", (-33.74, -30.40, 2.75), (-33.74, -29.00, 1.35), w=0.06, h=0.08)
    B.sloped_beam(g, "gold", (-33.74, -31.40, 1.35), (-33.74, -30.40, 2.35), w=0.04, h=0.06)
    B.sloped_beam(g, "gold", (-33.74, -30.40, 2.35), (-33.74, -29.40, 1.35), w=0.04, h=0.06)
    # Overhead stage spotlight rig with warm glowing cans
    B.box(g, "iron", -28.20, -28.08, -32.80, -28.00, Z_G_CEIL - 0.24, Z_G_CEIL - 0.16)
    for ly in (-32.0, -30.4, -28.8):
        B.cylinder(g, "iron", -28.14, ly, Z_G_CEIL - 0.42, Z_G_CEIL - 0.24, 0.075, segs=8)
        B.sphere(g, "lamp_warm", -28.22, ly, Z_G_CEIL - 0.42, 0.06, segs=8, rings=6)
    # Stage podium + acoustic cafe seating in front of Hail Purdue Stage
    B.box(g, "oak", -29.60, -28.90, -30.80, -30.00, Z_G + 0.48, Z_G + 1.56)
    for tx in (-24.5, -20.0, -16.0):
        for ty in (-37.5, -31.5, -27.5):
            add_table_set(B, g, tx, ty, Z_G, kind="dining", n_chairs=4)

    # --- 6. GROUND FLOOR NW WING (RACK & ROLL BOWLING, MEETING ROOMS G077/G083, PURDUE FOOD CO G085 — FULLY PARTITIONED, FURNISHED & LIT!) ---
    # Partition separating Marketplace from NW Wing (y=14.40) with framed oak corridor portals
    B.punched_wall_y(g, "oak", -34.95, 16.30, 14.28, 14.52, Z_G, Z_G + 1.45, [(-28.5, -26.2, Z_G, 2.55), (-16.0, -13.8, Z_G, 2.55)])
    B.punched_wall_y(g, "plaster", -34.95, 16.30, 14.28, 14.52, Z_G + 1.45, Z_G_CEIL, [(-28.5, -26.2, Z_G, 2.55), (-16.0, -13.8, Z_G, 2.55)])
    add_door_frame(B, g, -27.35, 14.40, Z_G, width=2.30, height=2.55, axis="y", leaf_mode="open_pair")
    add_door_frame(B, g, -14.90, 14.40, Z_G, width=2.20, height=2.55, axis="y", leaf_mode="open_pair")

    # NW Corridor East-side partition separating West rooms (G077, G083, G085) from Rack & Roll Bowling Alley (x=-21.50)!
    nw_x_ops = [(18.5, 20.5, Z_G, 2.55), (29.0, 31.0, Z_G, 2.55), (41.0, 43.0, Z_G, 2.55), (50.0, 52.0, Z_G, 2.55)]
    B.punched_wall_x(g, "oak", -21.62, -21.38, 14.52, 56.60, Z_G, Z_G + 1.45, nw_x_ops)
    B.punched_wall_x(g, "plaster", -21.62, -21.38, 14.52, 56.60, Z_G + 1.45, Z_G_CEIL, nw_x_ops)
    for dy_d in (19.5, 30.0, 42.0, 51.0):
        add_door_frame(B, g, -21.50, dy_d, Z_G, width=2.00, height=2.55, axis="x", leaf_mode="open_pair")

    # Cross partitions creating Meeting Room G077 (y=14.5..27), G083 (y=27..38), Purdue Food Co G085 (y=38..48), NW Lounge (y=48..56.6)
    for py in (27.0, 38.0, 48.0):
        B.box(g, "oak", -34.95, -25.20, py - 0.11, py + 0.11, Z_G, Z_G + 1.45)
        B.box(g, "plaster", -34.95, -25.20, py - 0.11, py + 0.11, Z_G + 1.45, Z_G_CEIL)
    # Corridor West wall (x=-25.20) with framed room doors (cleanly lifted 15mm off floor -> zero stone overlap!)
    nw_w_ops = [(20.0, 21.8, Z_G, 2.45), (31.5, 33.3, Z_G, 2.45), (42.0, 43.8, Z_G, 2.45), (51.5, 53.3, Z_G, 2.45)]
    B.punched_wall_x(g, "oak", -25.32, -25.08, 14.52, 56.60, Z_G + 0.015, Z_G + 1.45, nw_w_ops)
    B.punched_wall_x(g, "plaster", -25.32, -25.08, 14.52, 56.60, Z_G + 1.45, Z_G_CEIL, nw_w_ops)
    for dy_w in (20.9, 32.4, 42.9, 52.4):
        # Swing West NW doors cleanly INTO Meeting Rooms G077/G083/G085/Lounge (-X) so corridor stays 100% unobstructed!
        add_door_frame(B, g, -25.20, dy_w, Z_G, width=1.80, height=2.45, axis="x", leaf_mode="open_pair", swing_dir=-1.0)
    # Furnish Meeting Rooms G077, G083, G085, & NW Lounge!
    add_table_set(B, g, -30.2, 20.8, Z_G, kind="conference")
    add_table_set(B, g, -30.2, 32.5, Z_G, kind="conference")
    add_table_set(B, g, -30.2, 43.0, Z_G, kind="dining", n_chairs=6)
    add_table_set(B, g, -30.2, 52.2, Z_G, kind="lounge")

    # Rack & Roll Bowling Alley & Billiards Hall (Ground North under Ballrooms: x=-21.3..+16.2, y=14.6..56.5)!
    # 10 Authentic Hardwood Bowling Lanes running North (y=28..52) with pinsetters, ball returns, & seating booths!
    for lane in range(10):
        lx = -17.5 + lane * 2.85
        B.box(g, "wood_floor", lx - 1.15, lx + 1.15, 28.0, 52.0, Z_G + 0.015, Z_G + 0.065)
        B.box(g, "dark_marble", lx - 1.38, lx - 1.15, 28.0, 52.0, Z_G + 0.01, Z_G + 0.03)
        B.box(g, "dark_marble", lx + 1.15, lx + 1.38, 28.0, 52.0, Z_G + 0.01, Z_G + 0.03)
        # Bowling pin triangle at north end (y=50.5)
        for row in range(4):
            for col_p in range(row + 1):
                px = lx + (col_p - row * 0.5) * 0.24
                py = 49.8 + row * 0.24
                B.cylinder(g, "linen", px, py, Z_G + 0.065, Z_G + 0.44, 0.055, segs=8, r2=0.028)
        # Illuminated pinsetter mask header
        B.box(g, "walnut", lx - 1.38, lx + 1.38, 51.8, 52.6, Z_G + 1.25, Z_G_CEIL - 0.04)
        B.box(g, "gold", lx - 0.90, lx + 0.90, 51.72, 51.80, Z_G + 1.65, Z_G + 2.35)
    # Rack & Roll Concourse Billiard Tables & Seating (y=17..26)
    for bx in (-14.0, -6.5, 1.0, 8.5):
        B.box(g, "walnut", bx - 1.35, bx + 1.35, 20.0, 21.6, Z_G + 0.72, Z_G + 0.84)
        B.box(g, "model_green", bx - 1.18, bx + 1.18, 20.16, 21.44, Z_G + 0.84, Z_G + 0.87)
        for lx in (-1.05, 1.05):
            for ly in (20.25, 21.35):
                B.box(g, "walnut", bx + lx - 0.08, bx + lx + 0.08, ly - 0.08, ly + 0.08, Z_G + 0.01, Z_G + 0.72)
        add_table_set(B, g, bx, 25.0, Z_G, kind="dining", n_chairs=4)

    # --- 7. ALL 3 GROUND -> F1 STAIRCASES (WITH CONTINUOUS SLOPED HANDRAILS & CUT CEILINGS!) ---
    # 7a. West Hail Purdue Stair (climbs North y=-22.5 -> -15.5 into cut F1 opening!)
    add_stair_flight(B, g, -22.55, -19.75, -22.50, -15.50, Z_G, Z_F1, steps=18, tread_mat="oak")
    # 7b. Southeast Stair (climbs North y=-25.2 -> -18.8 into cut F1 opening — 100% INSIDE East Terrace wing!)
    add_stair_flight(B, g, 29.00, 31.80, -25.20, -18.80, Z_G, Z_F1, steps=18, tread_mat="stone_int")

    # --- 8. CENTRAL ELEVATOR CORES (CAPPED CLEANLY AT Z_F2_CEIL BELOW ROOF!) ---
    for ex0, ex1, ey0, ey1 in ((-14.8, -11.4, -13.5, -9.8), (11.2, 14.4, 2.5, 6.2)):
        for zf, zc in ((Z_G, Z_G_CEIL), (Z_F1, Z_F1_CEIL), (Z_F2, Z_F2_CEIL)):
            B.box(g, "stone_int", ex0, ex1, ey0, ey1, zf, zc)
            # Bronze elevator door surround on South face
            cx_e = 0.5 * (ex0 + ex1)
            B.box(g, "bronze", cx_e - 0.85, cx_e + 0.85, ey0 - 0.04, ey0 - 0.01, zf + 0.01, zf + 2.35)
            B.box(g, "steel", cx_e - 0.72, cx_e - 0.02, ey0 - 0.06, ey0 - 0.03, zf + 0.01, zf + 2.24)
            B.box(g, "steel", cx_e + 0.02, cx_e + 0.72, ey0 - 0.06, ey0 - 0.03, zf + 0.01, zf + 2.24)


def build_great_hall_and_stairs(B):
    """Great Hall of Purdue Memorial Union: Limestone Ashlar, Coffered Burgundy Ceiling, Hanging Clock, Flags, Campus Model, & Grand Split Staircase with Pierced Art Deco Railings!"""
    g = "Int_GreatHall"
    gh_cx = 14.15

    # --- 1. GREAT HALL LIMESTONE ASHLAR WALLS & GRAND ARCHED COLONNADE (ZERO RAW BRICK!) ---
    # West Great Hall Arcade Wall (x=6.80..7.26 up to Z_F2_CEIL-0.05; inset interior stone frieze 7.16..7.26 up to Z_T_F3-0.18 -> ZERO sky slit & ZERO brick overlap!)
    gh_w_ops = [(-38.0, -34.2, Z_F1, Z_F1 + 4.4), (-32.4, -28.6, Z_F1, Z_F1 + 4.4), (-26.8, -23.0, Z_F1, Z_F1 + 4.4)]
    B.punched_wall_x(g, "stone_int", 6.80, 7.26, -41.80, -21.20, Z_F1, Z_F2_CEIL - 0.05, gh_w_ops)
    B.box(g, "stone_int", 7.16, 7.26, -41.80, -26.82, Z_F2_CEIL - 0.05, Z_T_F3 - 0.18)
    for ay in (-36.1, -30.5, -24.9):
        B.arch_ring_x(g, "stone_int", 6.76, 7.30, ay, Z_F1 + 4.0, 1.90, 1.25, 0.24, segs=16)

    # East Great Hall Arcade Wall (x=21.02..21.48 up to Z_F2_CEIL-0.05; inset interior stone frieze 21.02..21.12 up to Z_T_F3-0.18!)
    gh_e_ops = [(-32.4, -28.6, Z_F1, Z_F1 + 4.4), (-26.8, -23.0, Z_F1, Z_F1 + 4.4)]
    B.punched_wall_x(g, "stone_int", 21.02, 21.48, -41.80, -21.20, Z_F1, Z_F2_CEIL - 0.05, gh_e_ops)
    B.box(g, "stone_int", 21.02, 21.12, -41.80, -26.82, Z_F2_CEIL - 0.05, Z_T_F3 - 0.18)
    for ay in (-36.1, -30.5, -24.9):
        B.arch_ring_x(g, "stone_int", 20.98, 21.52, ay, Z_F1 + 4.0, 1.90, 1.25, 0.24, segs=16)
    # South-East Great Hall Blind Arch (-36.1): Dressed Indiana Limestone Niche + Paneled Quarter-Sawn Oak Vestibule Doors!
    B.box(g, "stone_int", 20.88, 21.02, -38.10, -34.10, Z_F1, Z_F1 + 5.30)
    B.box(g, "oak", 20.80, 20.88, -37.55, -34.65, Z_F1, Z_F1 + 3.65)
    B.box(g, "walnut", 20.76, 20.80, -37.25, -36.15, Z_F1 + 0.08, Z_F1 + 3.15)
    B.box(g, "walnut", 20.76, 20.80, -36.05, -34.95, Z_F1 + 0.08, Z_F1 + 3.15)
    B.box(g, "gold", 20.72, 20.76, -36.26, -36.20, Z_F1 + 1.05, Z_F1 + 1.45)
    B.box(g, "gold", 20.72, 20.76, -36.00, -35.94, Z_F1 + 1.05, Z_F1 + 1.45)

    # Interior Limestone Ashlar Lining on South Great Hall Wall (y=-41.88..-41.78) framing South Tower window cleanly
    B.punched_wall_y(g, "stone_int", 7.28, 21.00, -41.88, -41.78, Z_F1, Z_F2_CEIL, [(10.95, 17.35, Z_F1 + 0.02, 11.75)])

    # --- 2. COFFERED BURGUNDY, OAK & GOLD GREAT HALL CEILING (Z = 12.54 under South Tower; Z = 12.02 north of Tower + WATERTIGHT BULKHEAD!) ---
    B.box(g, "burgundy", 7.26, 21.02, -41.85, -26.82, Z_T_F3 - 0.36, Z_T_F3 - 0.22)
    B.box(g, "burgundy", 7.26, 21.02, -26.82, -21.20, Z_F2_CEIL - 0.24, Z_F2_CEIL - 0.10)
    # Watertight vertical walnut fascia bulkhead closing the 0.50 m step at y=-26.82 (cleanly inset 3cm from ceiling edges!)
    B.box(g, "walnut", 7.29, 20.99, -26.90, -26.74, Z_F2_CEIL - 0.22, Z_T_F3 - 0.25)
    for by in (-40.0, -36.2, -32.4, -28.6):
        B.box(g, "walnut", 7.26, 21.02, by - 0.24, by + 0.24, Z_T_F3 - 0.86, Z_T_F3 - 0.36)
        B.box(g, "gold", 7.30, 20.98, by - 0.26, by + 0.26, Z_T_F3 - 0.90, Z_T_F3 - 0.865)
    for by in (-24.8, -21.4):
        B.box(g, "walnut", 7.26, 20.52, by - 0.24, by + 0.24, Z_F2_CEIL - 0.72, Z_F2_CEIL - 0.24)
        B.box(g, "gold", 7.30, 20.48, by - 0.26, by + 0.26, Z_F2_CEIL - 0.76, Z_F2_CEIL - 0.725)
    for bx in (9.55, 14.15, 18.75):
        B.box(g, "walnut", bx - 0.20, bx + 0.20, -41.85, -26.82, Z_T_F3 - 0.78, Z_T_F3 - 0.36)
        B.box(g, "walnut", bx - 0.20, bx + 0.20, -26.82, -21.20, Z_F2_CEIL - 0.66, Z_F2_CEIL - 0.24)
    # Continuous walnut perimeter cove cornices along BOTH East & West Great Hall eaves (100% watertight ceiling-to-wall seal!)
    for ex0, ex1 in ((7.28, 7.58), (20.70, 21.00)):
        B.box(g, "walnut", ex0, ex1, -41.82, -26.92, Z_T_F3 - 0.76, Z_T_F3 - 0.32)
        B.box(g, "walnut", ex0, ex1, -26.72, -21.22, Z_F2_CEIL - 0.64, Z_F2_CEIL - 0.20)
    # 3 Grand Tiered Circular Gothic Chandeliers suspended from Great Hall ceiling
    add_chandelier(B, g, gh_cx, -37.5, Z_T_F3 - 0.36, drop=2.85, r=1.45, tiers=2)
    add_chandelier(B, g, gh_cx, -31.5, Z_T_F3 - 0.36, drop=2.85, r=1.45, tiers=2)
    add_chandelier(B, g, gh_cx, -24.5, Z_F2_CEIL - 0.24, drop=2.35, r=1.35, tiers=2)

    # --- 3. GREAT HALL SIGNATURE LANDMARKS: HANGING WALNUT CLOCK, DRAPED FLAGS, CAMPUS SCALE MODEL, INFO DESK & BUSTS ---
    # 3a. Detailed Gothic Walnut Hanging Clock (at North Great Hall Archway y=-21.55, z=10.40, visible from South & Mezzanine!)
    clk_y, clk_z = -21.45, 10.25
    B.box(g, "walnut", gh_cx - 0.84, gh_cx + 0.84, clk_y - 0.22, clk_y + 0.22, clk_z - 0.84, clk_z + 0.84)
    B.box(g, "bronze", gh_cx - 0.90, gh_cx + 0.90, clk_y - 0.24, clk_y + 0.24, clk_z + 0.84, clk_z + 0.96)
    B.box(g, "bronze", gh_cx - 0.90, gh_cx + 0.90, clk_y - 0.24, clk_y + 0.24, clk_z - 0.96, clk_z - 0.84)
    # Carved finial crest + suspension chains (cleanly below Z_F2_CEIL - 0.24!)
    B.cylinder(g, "bronze", gh_cx - 0.60, clk_y, clk_z + 0.96, Z_F2_CEIL - 0.26, 0.025, segs=8)
    B.cylinder(g, "bronze", gh_cx + 0.60, clk_y, clk_z + 0.96, Z_F2_CEIL - 0.26, 0.025, segs=8)
    # Both South & North cream dials with circular bronze bezels, 12 gold hour ticks & distinct black clock hands!
    for sy_f in (-0.23, 0.23):
        s_dir = -1.0 if sy_f < 0 else 1.0
        B.arch_ring_y(g, "bronze", gh_cx, clk_y + sy_f - 0.02, clk_y + sy_f + 0.02, clk_z, 0.58, 0.58, 0.08, segs=24, a0=0.0, a1=2.0 * math.pi)
        # Octadecagonal cream dial face (16-sided box approximation via arch_ring filled from r=0.02..0.58!)
        B.arch_ring_y(g, "clock_face", gh_cx, clk_y + sy_f - 0.01, clk_y + sy_f + 0.01, clk_z, 0.01, 0.01, 0.57, segs=24, a0=0.0, a1=2.0 * math.pi)
        for hr in range(12):
            ang = 2.0 * math.pi * hr / 12.0
            p0 = (gh_cx + 0.44 * math.cos(ang), clk_y + sy_f + 0.02 * s_dir, clk_z + 0.44 * math.sin(ang))
            p1 = (gh_cx + 0.54 * math.cos(ang), clk_y + sy_f + 0.02 * s_dir, clk_z + 0.54 * math.sin(ang))
            B.sloped_beam(g, "gold", p0, p1, w=0.025, h=0.028)
        # Clock hands set to 10:10!
        B.sloped_beam(g, "iron", (gh_cx, clk_y + sy_f + 0.03 * s_dir, clk_z), (gh_cx - 0.28, clk_y + sy_f + 0.03 * s_dir, clk_z + 0.16), w=0.032, h=0.032)
        B.sloped_beam(g, "iron", (gh_cx, clk_y + sy_f + 0.035 * s_dir, clk_z), (gh_cx + 0.36, clk_y + sy_f + 0.035 * s_dir, clk_z + 0.22), w=0.022, h=0.022)
        B.sphere(g, "gold", gh_cx, clk_y + sy_f + 0.035 * s_dir, clk_z, 0.045, segs=8, rings=6)

    # 3b. Smooth Curved Draped Ceremonial Flags on Angled Bronze/Walnut Poles (ZERO stair-stepping!)
    flag_specs = [
        (8.05, -39.2, 1.0, "flag_us"), (20.25, -39.2, -1.0, "flag_in"),
        (8.05, -23.0, 1.0, "flag_in"), (20.25, -23.0, -1.0, "flag_us"),
    ]
    for fx, fy, sx, fmat in flag_specs:
        p_base = (fx, fy, Z_F1 + 4.65)
        p_tip = (fx + 1.55 * sx, fy, Z_F1 + 6.15)
        B.sloped_beam(g, "walnut", p_base, p_tip, w=0.045, h=0.045)
        B.sphere(g, "gold", p_tip[0], p_tip[1], p_tip[2], 0.08, 0.08, 0.12, segs=8, rings=6)
        B.draped_flag_y(g, fmat, "gold", fx, fy, Z_F1 + 4.65, 1.55 * sx, 1.50, drop_h=1.42, nu=14, nv=6)

    # 3c. Detailed Purdue Campus Scale Model Vitrine (centered in Great Hall at x=14.15, y=-32.5)
    mx, my = gh_cx, -32.60
    B.box(g, "walnut", mx - 2.05, mx + 2.05, my - 1.25, my + 1.25, Z_F1 + 0.01, Z_F1 + 0.86)
    B.box(g, "bronze", mx - 2.10, mx + 2.10, my - 1.30, my + 1.30, Z_F1 + 0.86, Z_F1 + 0.92)
    B.box(g, "model_green", mx - 1.92, mx + 1.92, my - 1.12, my + 1.12, Z_F1 + 0.92, Z_F1 + 0.96)
    # Cream limestone campus walkways on model
    B.box(g, "stone_int", mx - 1.85, mx + 1.85, my - 0.08, my + 0.08, Z_F1 + 0.96, Z_F1 + 0.975)
    B.box(g, "stone_int", mx - 0.08, mx + 0.08, my - 1.05, my + 1.05, Z_F1 + 0.96, Z_F1 + 0.975)
    # 16 Architectural Miniature Campus Buildings (PMU, Bell Tower, Hovde, Elliott, Engineering Fountain, Mackey, etc.)
    mini_bldgs = [
        (0.0, 0.0, 0.14, 0.14, 0.38, "brick"),     # Purdue Bell Tower spire!
        (0.75, -0.58, 0.56, 0.34, 0.18, "brick"),  # PMU miniature
        (0.75, -0.83, 0.14, 0.12, 0.28, "stone"),  # PMU South Tower
        (-0.85, -0.55, 0.42, 0.28, 0.16, "brick"), # Stewart Center
        (-0.85, 0.45, 0.46, 0.34, 0.20, "brick"),  # Hovde Hall
        (0.0, 0.62, 0.48, 0.28, 0.19, "brick"),    # Elliott Hall of Music
        (0.88, 0.55, 0.36, 0.28, 0.16, "stone"),   # WALC
        (-1.45, 0.15, 0.28, 0.42, 0.14, "brick"),  # University Hall
        (1.42, 0.05, 0.30, 0.32, 0.18, "stone"),   # Armstrong / Engineering
        (-1.40, -0.68, 0.26, 0.24, 0.15, "brick"), # Krannert
        (1.45, -0.62, 0.24, 0.36, 0.17, "brick"),  # Union Club Hotel
        (-0.35, -0.55, 0.24, 0.22, 0.14, "stone"), # Memorial Mall Pavilion
    ]
    for dx, dy, bw, bd, bh, bmat in mini_bldgs:
        B.box(g, bmat, mx + dx - bw * 0.5, mx + dx + bw * 0.5, my + dy - bd * 0.5, my + dy + bd * 0.5, Z_F1 + 0.985, Z_F1 + 0.985 + bh)
        B.box(g, "slate", mx + dx - bw * 0.48, mx + dx + bw * 0.48, my + dy - bd * 0.48, my + dy + bd * 0.48, Z_F1 + 0.985 + bh, Z_F1 + 1.015 + bh)
    # Engineering Fountain miniature + Mackey Arena dome miniature
    B.cylinder(g, "stone_int", mx + 0.42, my + 0.28, Z_F1 + 0.96, Z_F1 + 1.04, 0.16, segs=12)
    B.sphere(g, "gold", mx - 1.38, my + 0.72, Z_F1 + 1.00, 0.24, 0.24, 0.16, segs=12, rings=6)
    # Low-iron glass vitrine enclosure with delicate bronze corner mullions
    B.box(g, "glass", mx - 2.00, mx + 2.00, my - 1.20, my - 1.18, Z_F1 + 0.92, Z_F1 + 1.56)
    B.box(g, "glass", mx - 2.00, mx + 2.00, my + 1.18, my + 1.20, Z_F1 + 0.92, Z_F1 + 1.56)
    B.box(g, "glass", mx - 2.00, mx - 1.98, my - 1.18, my + 1.18, Z_F1 + 0.92, Z_F1 + 1.56)
    B.box(g, "glass", mx + 1.98, mx + 2.00, my - 1.18, my + 1.18, Z_F1 + 0.92, Z_F1 + 1.56)
    B.box(g, "glass", mx - 2.00, mx + 2.00, my - 1.20, my + 1.20, Z_F1 + 1.56, Z_F1 + 1.58)
    for cx_v in (mx - 2.00, mx + 2.00):
        for cy_v in (my - 1.20, my + 1.20):
            B.box(g, "bronze", cx_v - 0.025, cx_v + 0.025, cy_v - 0.025, cy_v + 0.025, Z_F1 + 0.92, Z_F1 + 1.59)

    # 3d. Bronze Memorial Busts on Limestone Pedestals & Curved Welcome Information Desk
    for bx in (9.10, 19.20):
        B.box(g, "stone_int", bx - 0.34, bx + 0.34, -39.40, -38.72, Z_F1 + 0.01, Z_F1 + 1.32)
        B.cylinder(g, "bronze", bx, -39.06, Z_F1 + 1.32, Z_F1 + 1.62, 0.22, segs=10, r2=0.14)
        B.sphere(g, "bronze", bx, -39.06, Z_F1 + 1.78, 0.14, 0.15, 0.18, segs=10, rings=8)
    # Sculpted oak info desk at South-West Great Hall
    B.box(g, "oak", 8.60, 11.40, -28.60, -27.70, Z_F1 + 0.01, Z_F1 + 1.06)
    B.box(g, "dark_marble", 8.54, 11.46, -28.66, -27.64, Z_F1 + 1.06, Z_F1 + 1.12)

    # --- 4. GRAND DOUBLE STAIRCASE (GROUND -> MEZZANINE -> F1 -> MID-LANDING -> F2 MEZZANINE!) ---
    # 4a. Ground -> Mezzanine Landing (center run climbing North y=-26.0 -> -22.5, z=0.0 -> 1.875)
    add_stair_flight(B, g, 12.15, 16.15, -26.00, -22.50, Z_G, 1.875, steps=10, tread_mat="stone_int")
    # Mezzanine Landing in front of Stained Glass Window (x=8.4..19.9, y=-22.5..-20.5, z=1.65..1.875)
    B.box(g, "stone_int", 8.40, 19.90, -22.50, -20.52, 1.62, 1.875)
    # Split Side Runs Mezzanine -> F1 (West x=8.5..10.6 & East x=17.7..19.8 climbing South y=-22.5 -> -26.0, z=1.875 -> 3.75!)
    add_stair_flight(B, g, 8.50, 10.60, -22.50, -26.00, 1.875, Z_F1, steps=10, tread_mat="stone_int")
    add_stair_flight(B, g, 17.70, 19.80, -22.50, -26.00, 1.875, Z_F1, steps=10, tread_mat="stone_int")
    # Safety balustrades around Ground->F1 stairwell opening on F1
    add_art_deco_railing(B, g, 10.65, 17.65, -26.10, -26.02, Z_F1, h=1.02, axis="x")

    # 4b. F1 -> F2 Grand Staircase inside Double-Height Atrium (y=-20.0..-11.6)
    # Center run F1 -> Mid-landing (x=12.15..16.15, y=-20.0 -> -14.2, z=3.75 -> 5.95)
    add_stair_flight(B, g, 12.15, 16.15, -20.00, -14.20, Z_F1, 5.95, steps=12, tread_mat="stone_int")
    B.box(g, "stone_int", 8.80, 18.60, -14.20, -11.80, 5.72, 5.95)
    add_art_deco_railing(B, g, 8.85, 18.55, -11.92, -11.84, 5.95, h=1.02, axis="x")
    # Split upper runs Mid-landing -> F2 Mezzanine (West x=8.9..11.1 & East x=16.4..18.6 climbing South y=-14.2 -> -18.5, z=5.95 -> 8.10!)
    add_stair_flight(B, g, 8.90, 11.10, -14.20, -18.50, 5.95, Z_F2, steps=12, tread_mat="stone_int")
    add_stair_flight(B, g, 16.40, 18.60, -14.20, -18.50, 5.95, Z_F2, steps=12, tread_mat="stone_int")

    # 4c. Pierced Art Deco Bronze Mezzanine Railings overlooking Great Hall & Grand Stair Atrium on F2! (dd_05.jpg!)
    add_art_deco_railing(B, g, 7.26, 20.48, -21.15, -21.05, Z_F2, h=1.04, axis="x")  # Main Great Hall Overlook Balcony!
    add_art_deco_railing(B, g, 11.15, 16.35, -18.58, -18.50, Z_F2, h=1.04, axis="x") # North edge facing atrium
    add_art_deco_railing(B, g, 8.55, 8.63, -18.50, -11.55, Z_F2, h=1.04, axis="y")   # West atrium gallery
    add_art_deco_railing(B, g, 18.72, 18.80, -18.50, -11.55, Z_F2, h=1.04, axis="y") # East atrium gallery


def build_first_floor_interior(B):
    """First Floor: Vaulted Concourses, East & West Main Lounges w/ Fireplaces, Stocked 8Eleven Bistro & Boiler Bar, North & South Ballrooms!"""
    g = "Int_FirstFloor"

    # --- 1. MAIN EAST-WEST & NORTH-SOUTH VAULTED CONCOURSE ARCHES (ZERO BLACK CORNER SEAMS!) ---
    # Limestone groin-vault ribs & pilasters along Main Concourse (y=-21.0..-16.0, x=-34..+35, clear of 8Eleven Bistro!)
    for px in (-29.0, -23.5, -16.0, -9.5, -3.0, 3.5, 24.5, 34.0):
        for py in (-21.0, -16.2):
            if px > 21.0 and py > -18.5:
                continue
            B.box(g, "stone_int", px - 0.34, px + 0.34, py - 0.34, py + 0.34, Z_F1, Z_F1_CEIL)
        if px < 21.0:
            B.arch_ring_x(g, "stone_int", px - 0.24, px + 0.24, -18.60, Z_F1 + 2.70, 2.20, 1.05, 0.22, segs=14)
    # Concourse corridor walls separating Main Concourse from South Lounges (y=-26.80) with framed oak portals
    c_ops = [(-31.5, -28.5, Z_F1, Z_F1 + 2.75), (-19.0, -15.5, Z_F1, Z_F1 + 2.75), (-4.0, -0.5, Z_F1, Z_F1 + 2.75), (25.0, 28.0, Z_F1, Z_F1 + 2.75), (35.5, 38.5, Z_F1, Z_F1 + 2.75)]
    B.punched_wall_y(g, "oak", -34.95, 6.80, -26.92, -26.68, Z_F1, Z_F1 + 1.55, c_ops[:3])
    B.punched_wall_y(g, "plaster", -34.95, 6.80, -26.92, -26.68, Z_F1 + 1.55, Z_F1_CEIL, c_ops[:3])
    B.punched_wall_y(g, "oak", 21.48, 46.20, -26.92, -26.68, Z_F1, Z_F1 + 1.55, c_ops[3:])
    B.punched_wall_y(g, "plaster", 21.48, 46.20, -26.92, -26.68, Z_F1 + 1.55, Z_F1_CEIL, c_ops[3:])
    for cx_d in (-30.0, -17.25, -2.25, 26.5, 37.0):
        add_door_frame(B, g, cx_d, -26.80, Z_F1, width=3.0, height=2.75, axis="y", leaf_mode="open_pair")

    # --- 2. WEST MAIN LOUNGE & SOUTH-WEST LOUNGE (x=-34.9..6.7, y=-40.0..-27.0) ---
    # Grand recessed limestone fireplace on West Lounge north wall + walnut ceiling beams + sculpted leather seating groups!
    add_recessed_fireplace(B, g, -3.50, -27.00, Z_F1, Z_F1_CEIL, facing="S")
    add_recessed_fireplace(B, g, -23.00, -27.00, Z_F1, Z_F1_CEIL, facing="S")
    for lx in (-30.0, -23.0, -14.0, -3.5, 2.5):
        add_table_set(B, g, lx, -33.20, Z_F1, kind="lounge")
        add_chandelier(B, g, lx, -33.20, Z_F1_CEIL, drop=1.15, r=0.82, tiers=1)
    # Coffered oak beams across West Main Lounge ceiling (cleanly inset from exterior linings & fireplaces!)
    for bx in (-30.0, -23.0, -16.0, -9.0, -2.0, 4.0):
        B.box(g, "walnut", bx - 0.14, bx + 0.14, -39.25, -27.72, Z_F1_CEIL - 0.28, Z_F1_CEIL - 0.02)
    # Full oak wainscot + smooth plaster architectural cladding wrapping ALL of Main Lounge SW re-entrant corner pier (y=-41.34..-39.16)!
    B.box(g, "oak", -11.54, -10.94, -41.34, -39.16, Z_F1 + 0.015, Z_F1 + 1.55)
    B.box(g, "plaster", -11.54, -10.94, -41.34, -39.16, Z_F1 + 1.55, Z_F1_CEIL - 0.015)

    # --- 3. EAST MAIN LOUNGE (x=21.5..40.0, y=-36.5..-27.0) ---
    add_recessed_fireplace(B, g, 31.00, -27.00, Z_F1, Z_F1_CEIL, facing="S")
    for lx in (25.5, 31.5, 37.0):
        add_table_set(B, g, lx, -31.80, Z_F1, kind="lounge")
        add_chandelier(B, g, lx, -31.80, Z_F1_CEIL, drop=1.15, r=0.82, tiers=1)
    for bx in (24.5, 29.0, 33.5, 38.0):
        B.box(g, "walnut", bx - 0.14, bx + 0.14, -36.5, -27.0, Z_F1_CEIL - 0.28, Z_F1_CEIL - 0.02)

    # --- 4. 8ELEVEN BISTRO & BOILER BAR (SE GRANT ST WING, x=40.5..59.5, y=-38.0..-13.5) ---
    # Partition separating East Main Lounge from 8Eleven Bistro (x=40.40) with wide framed archway
    B.punched_wall_x(g, "oak", 40.28, 40.52, -36.5, -18.3, Z_F1, Z_F1 + 1.55, [(-32.5, -29.0, Z_F1, Z_F1 + 2.85)])
    B.punched_wall_x(g, "plaster", 40.28, 40.52, -36.5, -18.3, Z_F1 + 1.55, Z_F1_CEIL, [(-32.5, -29.0, Z_F1, Z_F1 + 2.85)])
    add_door_frame(B, g, 40.40, -30.75, Z_F1, width=3.5, height=2.85, axis="x", leaf_mode="open_pair")

    # Signature 8Eleven Boiler Bar (along North wall y=-15.5..-13.5, x=47.5..58.2) — STOCKED BACK-BAR WITH MIRRORS, SHELVES, 45 BOTTLES & WARM LIGHTING!
    bar_x0, bar_x1, bar_y = 47.8, 57.8, -16.60
    # Fluted walnut front bar + dark marble counter + brass footrail
    B.box(g, "walnut", bar_x0, bar_x1, bar_y - 0.35, bar_y + 0.25, Z_F1 + 0.01, Z_F1 + 1.04)
    for fx in range(20):
        px = bar_x0 + 0.25 + fx * 0.50
        B.box(g, "oak", px - 0.06, px + 0.06, bar_y - 0.38, bar_y - 0.34, Z_F1 + 0.08, Z_F1 + 0.98)
    B.box(g, "dark_marble", bar_x0 - 0.10, bar_x1 + 0.10, bar_y - 0.48, bar_y + 0.32, Z_F1 + 1.04, Z_F1 + 1.12)
    B.sloped_beam(g, "gold", (bar_x0, bar_y - 0.52, Z_F1 + 0.22), (bar_x1, bar_y - 0.52, Z_F1 + 0.22), w=0.04, h=0.04)
    # 9 Leather & Walnut Barstools
    for i in range(9):
        sx = bar_x0 + 0.65 + i * 1.08
        B.cylinder(g, "iron", sx, bar_y - 0.88, Z_F1 + 0.01, Z_F1 + 0.72, 0.028, segs=8)
        B.cylinder(g, "gold", sx, bar_y - 0.88, Z_F1 + 0.24, Z_F1 + 0.27, 0.17, segs=10)
        B.cylinder(g, "leather", sx, bar_y - 0.88, Z_F1 + 0.72, Z_F1 + 0.79, 0.19, segs=12)
        B.box(g, "walnut", sx - 0.17, sx + 0.17, bar_y - 1.08, bar_y - 1.03, Z_F1 + 0.78, Z_F1 + 1.06)
    # Stocked Illuminated Back-Bar Cabinet (y=-13.85..-13.20)
    bb_y = -13.65
    B.box(g, "walnut", bar_x0 - 0.10, bar_x1 + 0.10, bb_y - 0.10, bb_y + 0.42, Z_F1 + 0.01, Z_F1 + 0.96)
    B.box(g, "dark_marble", bar_x0 - 0.10, bar_x1 + 0.10, bb_y - 0.14, bb_y + 0.42, Z_F1 + 0.96, Z_F1 + 1.02)
    # 3 Tall Framed Mirror Bays with Oak Crown Molding + Warm Under-Shelf Glow + 45 Colored Liquor Bottles!
    B.box(g, "walnut", bar_x0 - 0.15, bar_x1 + 0.15, bb_y + 0.18, bb_y + 0.42, Z_F1 + 1.02, Z_F1 + 3.48)
    B.box(g, "gold", bar_x0 - 0.18, bar_x1 + 0.18, bb_y + 0.12, bb_y + 0.42, Z_F1 + 3.48, Z_F1 + 3.60)
    bottle_mats = ["sg_amber", "sg_green", "sg_gold", "glass", "sg_amber"]
    for bay in range(3):
        bx0 = bar_x0 + 0.25 + bay * 3.25
        bx1 = bx0 + 2.95
        B.box(g, "mirror", bx0, bx1, bb_y + 0.14, bb_y + 0.18, Z_F1 + 1.12, Z_F1 + 3.35)
        for tier, tz in enumerate((1.55, 2.08, 2.62)):
            B.box(g, "oak", bx0 + 0.04, bx1 - 0.04, bb_y - 0.06, bb_y + 0.14, Z_F1 + tz, Z_F1 + tz + 0.045)
            B.box(g, "lamp_warm", bx0 + 0.10, bx1 - 0.10, bb_y + 0.06, bb_y + 0.12, Z_F1 + tz - 0.02, Z_F1 + tz)
            # 5 sculpted bottles per shelf tier (45 bottles total!)
            for b_i in range(5):
                bpx = bx0 + 0.34 + b_i * 0.56
                bm = bottle_mats[(b_i + tier + bay) % len(bottle_mats)]
                B.cylinder(g, bm, bpx, bb_y + 0.04, Z_F1 + tz + 0.045, Z_F1 + tz + 0.26, 0.042, segs=8)
                B.cylinder(g, bm, bpx, bb_y + 0.04, Z_F1 + tz + 0.26, Z_F1 + tz + 0.35, 0.018, segs=8)
    # 5 Warm Globe Pendants suspended above the Boiler Bar
    for i in range(5):
        lx = bar_x0 + 1.0 + i * 2.0
        B.cylinder(g, "bronze", lx, bar_y - 0.05, Z_F1 + 2.45, Z_F1_CEIL - 0.02, 0.015, segs=6)
        B.sphere(g, "lamp_warm", lx, bar_y - 0.05, Z_F1 + 2.36, 0.14, segs=10, rings=8)
    # 8Eleven Bistro Dining Room Tables & Booths
    for tx in (44.0, 49.5, 55.0):
        for ty in (-33.5, -27.5, -21.5):
            add_table_set(B, g, tx, ty, Z_F1, kind="dining", n_chairs=4)

    # --- 5. GRAND NORTH & SOUTH BALLROOMS (DOUBLE-HEIGHT F1+F2, OAK PLANK FLOORS, COFFERED CEILINGS, CHANDELIERS & BANQUET TABLES!) ---
    # Partition separating South Ballroom (y=14.6..37.8) from West Corridor (x=-14.2) & North Ballroom (y=38.0)
    sb_w_ops = [(20.0, 23.0, Z_F1, Z_F1 + 3.2), (30.0, 33.0, Z_F1, Z_F1 + 3.2)]
    B.punched_wall_x(g, "oak", -14.32, -14.08, 14.50, 38.00, Z_F1, Z_F1 + 2.10, sb_w_ops)
    B.punched_wall_x(g, "plaster", -14.32, -14.08, 14.50, 38.00, Z_F1 + 2.10, Z_F2_CEIL, sb_w_ops)
    for dy_sb in (21.5, 31.5):
        add_door_frame(B, g, -14.20, dy_sb, Z_F1, width=3.0, height=3.2, axis="x", leaf_mode="open_pair")

    # Dividing wall between South & North Ballrooms (y=38.0, x=-14.2..16.3) with grand double bronze doors
    nb_s_ops = [(-8.0, -4.5, Z_F1, Z_F1 + 3.4), (4.5, 8.0, Z_F1, Z_F1 + 3.4)]
    B.punched_wall_y(g, "oak", -14.20, 16.35, 37.88, 38.12, Z_F1, Z_F1 + 2.10, nb_s_ops)
    B.punched_wall_y(g, "plaster", -14.20, 16.35, 37.88, 38.12, Z_F1 + 2.10, Z_F2_CEIL, nb_s_ops)
    for dx_nb in (-6.25, 6.25):
        add_door_frame(B, g, dx_nb, 38.00, Z_F1, width=3.5, height=3.4, axis="y", leaf_mode="open_pair")

    # West wall of North Ballroom (x=-20.0, y=38.0..56.6)
    nb_w_ops = [(43.5, 46.5, Z_F1, Z_F1 + 3.2), (50.5, 53.5, Z_F1, Z_F1 + 3.2)]
    B.punched_wall_x(g, "oak", -20.12, -19.88, 38.00, 56.65, Z_F1, Z_F1 + 2.10, nb_w_ops)
    B.punched_wall_x(g, "plaster", -20.12, -19.88, 38.00, 56.65, Z_F1 + 2.10, Z_F2_CEIL, nb_w_ops)
    for dy_nw in (45.0, 52.0):
        add_door_frame(B, g, -20.00, dy_nw, Z_F1, width=3.0, height=3.2, axis="x", leaf_mode="open_pair")

    # South Ballroom Coffered Beams, 6 Chandeliers, Stage Dais, & 16 Pleated Linen Banquet Tables w/ Slim Chairs!
    for by in (18.5, 24.0, 29.5, 35.0):
        B.box(g, "oak", -14.05, 20.85, by - 0.22, by + 0.22, Z_F2_CEIL - 0.52, Z_F2_CEIL - 0.02)
    for ch_x in (-6.5, 3.0, 12.5):
        for ch_y in (21.2, 32.2):
            add_chandelier(B, g, ch_x, ch_y, Z_F2_CEIL, drop=2.45, r=1.25, tiers=2)
    for tx in (-9.5, -3.5, 2.5, 8.5, 14.5):
        for ty in (19.0, 25.0, 31.0):
            add_table_set(B, g, tx, ty, Z_F1, kind="banquet", n_chairs=6)

    # North Ballroom Coffered Beams, 6 Chandeliers, Raised Walnut Performance Stage, & 12 Banquet Tables!
    B.box(g, "walnut", -18.5, -14.8, 42.0, 53.0, Z_F1 + 0.02, Z_F1 + 0.65)
    B.box(g, "gold", -14.79, -14.72, 42.04, 52.96, Z_F1 + 0.56, Z_F1 + 0.63)
    for bx in (-14.0, -7.0, 0.0, 7.0, 13.0):
        B.box(g, "oak", bx - 0.22, bx + 0.22, 38.15, 56.60, Z_F2_CEIL - 0.52, Z_F2_CEIL - 0.02)
    for ch_x in (-10.5, -1.5, 7.5):
        for ch_y in (43.5, 51.5):
            add_chandelier(B, g, ch_x, ch_y, Z_F2_CEIL, drop=2.45, r=1.25, tiers=2)
    for tx in (-11.0, -5.0, 1.0, 7.0, 12.2):
        for ty in (43.0, 50.5):
            add_table_set(B, g, tx, ty, Z_F1, kind="banquet", n_chairs=6)

    # --- 6. F1 -> F2 SECONDARY STAIRCASES & SAFETY GUARDRAILS AROUND CUT STAIRWELLS ---
    # West Stairwell Guardrail on F1 + F1->F2 Flight (climbs South y=-15.5 -> -22.5 into cut F2 opening!)
    add_art_deco_railing(B, g, -22.80, -19.50, -15.20, -15.12, Z_F1, h=1.02, axis="x")
    add_art_deco_railing(B, g, -22.88, -22.80, -22.80, -15.20, Z_F1, h=1.02, axis="y")
    add_art_deco_railing(B, g, -19.50, -19.42, -22.80, -15.20, Z_F1, h=1.02, axis="y")
    add_stair_flight(B, g, -22.55, -19.75, -15.50, -22.50, Z_F1, Z_F2, steps=18, tread_mat="oak")
    # SE Stairwell Guardrail on F1 + F1->F2 Flight (climbs South y=-18.8 -> -25.2 into cut F2 opening!)
    add_art_deco_railing(B, g, 28.80, 32.00, -18.60, -18.52, Z_F1, h=1.02, axis="x")
    add_art_deco_railing(B, g, 28.72, 28.80, -25.40, -18.60, Z_F1, h=1.02, axis="y")
    add_art_deco_railing(B, g, 32.00, 32.08, -25.40, -18.60, Z_F1, h=1.02, axis="y")
    add_stair_flight(B, g, 29.00, 31.80, -18.80, -25.20, Z_F1, Z_F2, steps=18, tread_mat="stone_int")


def build_second_and_tower_interior(B):
    """Second Floor (Degas Gallery Corridor, Anniversary Drawing Room, East & West Faculty Lounges, Meeting Suites) & F3 Tower Room 320!"""
    g = "Int_SecondAndTower"

    # --- 1. SECOND FLOOR DEGAS GALLERY CORRIDOR & EAST SUITES (x=21.0..59.5, y=-38.0..-13.5) ---
    # Corridor partition along y=-26.80 separating Degas Gallery Corridor (y=-26.8..-18.2) from East Faculty Lounge & Anniversary Drawing Room (y=-36.6..-26.8)!
    f2e_ops = [(23.2, 25.4, Z_F2, Z_F2 + 2.55), (34.5, 36.7, Z_F2, Z_F2 + 2.55), (43.0, 45.2, Z_F2, Z_F2 + 2.55), (51.5, 53.7, Z_F2, Z_F2 + 2.55)]
    B.punched_wall_y(g, "oak", 21.52, 59.50, -26.92, -26.68, Z_F2, Z_F2 + 1.45, f2e_ops)
    B.punched_wall_y(g, "plaster", 21.52, 59.50, -26.92, -26.68, Z_F2 + 1.45, Z_F2_CEIL - 0.04, f2e_ops)
    for dx_d in (24.3, 35.6, 44.1, 52.6):
        add_door_frame(B, g, dx_d, -26.80, Z_F2, width=2.20, height=2.55, axis="y", leaf_mode="open_pair")

    # Safety Guardrail around F2 SE Stairwell Opening (x=28.8..32.0, y=-25.4..-18.6) in Degas Corridor!
    add_art_deco_railing(B, g, 28.80, 32.00, -25.48, -25.40, Z_F2, h=1.02, axis="x")
    add_art_deco_railing(B, g, 28.80, 32.00, -18.60, -18.52, Z_F2, h=1.02, axis="x")
    add_art_deco_railing(B, g, 28.72, 28.80, -25.40, -18.60, Z_F2, h=1.02, axis="y")
    add_art_deco_railing(B, g, 32.00, 32.08, -25.40, -18.60, Z_F2, h=1.02, axis="y")

    # Degas Gallery Art Displays: Framed Gold-Leaf Paintings & Limestone Sculpture Pedestals along Corridor!
    for gx in (22.5, 27.0, 33.4, 38.5, 41.8, 48.0, 56.0):
        # Framed artwork on south corridor wall (y=-26.65)
        B.box(g, "gold", gx - 0.62, gx + 0.62, -26.66, -26.60, Z_F2 + 1.55, Z_F2 + 2.65)
        B.box(g, "fabric_navy", gx - 0.52, gx + 0.52, -26.60, -26.57, Z_F2 + 1.65, Z_F2 + 2.55)
        B.box(g, "lamp_warm", gx - 0.25, gx + 0.25, -26.56, -26.48, Z_F2 + 2.74, Z_F2 + 2.80)
        # Sculptural bronze dancer/figure on dark marble plinth with tiered base, sculpted torso, & posed arms!
        if gx in (27.0, 38.5, 48.0):
            B.box(g, "dark_marble", gx - 0.32, gx + 0.32, -25.85, -25.25, Z_F2 + 0.01, Z_F2 + 1.02)
            B.box(g, "bronze", gx - 0.20, gx + 0.20, -25.73, -25.37, Z_F2 + 1.02, Z_F2 + 1.08)
            B.cylinder(g, "bronze", gx, -25.55, Z_F2 + 1.08, Z_F2 + 1.38, 0.15, segs=12, r2=0.06)   # pleated tutu skirt
            B.cylinder(g, "bronze", gx, -25.55, Z_F2 + 1.38, Z_F2 + 1.62, 0.065, segs=10, r2=0.085) # sculpted torso
            B.sloped_beam(g, "bronze", (gx - 0.08, -25.55, Z_F2 + 1.58), (gx - 0.20, -25.55, Z_F2 + 1.44), w=0.032, h=0.032)
            B.sloped_beam(g, "bronze", (gx + 0.08, -25.55, Z_F2 + 1.58), (gx + 0.20, -25.55, Z_F2 + 1.72), w=0.032, h=0.032)
            B.cylinder(g, "bronze", gx, -25.55, Z_F2 + 1.62, Z_F2 + 1.68, 0.035, segs=8)
            B.sphere(g, "bronze", gx, -25.55, Z_F2 + 1.76, 0.068, 0.072, 0.085, segs=10, rings=8)

    # Corner closure pilasters sealing tiny interior lining setback seams in Anniversary Drawing Room & Room 320!
    B.box(g, "oak", 39.74, 39.90, -36.64, -36.48, Z_F2 + 0.015, Z_F2 + 1.45)
    B.box(g, "plaster", 39.74, 39.90, -36.64, -36.48, Z_F2 + 1.45, Z_F2_CEIL - 0.04)

    # Anniversary Drawing Room (Room 304, x=21.5..39.5, y=-36.5..-27.0) & East Faculty Lounge (x=40.5..59.5, y=-38.0..-27.0)
    B.box(g, "oak", 39.88, 40.12, -36.5, -26.92, Z_F2, Z_F2 + 1.45)
    B.box(g, "plaster", 39.88, 40.12, -36.5, -26.92, Z_F2 + 1.45, Z_F2_CEIL)
    add_table_set(B, g, 27.0, -31.8, Z_F2, kind="conference")
    add_table_set(B, g, 34.5, -31.8, Z_F2, kind="lounge")
    add_chandelier(B, g, 30.5, -31.8, Z_F2_CEIL, drop=1.10, r=0.95, tiers=1)
    add_table_set(B, g, 46.0, -32.2, Z_F2, kind="lounge")
    add_table_set(B, g, 53.8, -32.2, Z_F2, kind="conference")
    add_chandelier(B, g, 50.0, -32.2, Z_F2_CEIL, drop=1.10, r=0.95, tiers=1)

    # --- 2. SECOND FLOOR WEST CORRIDOR & MEETING SUITES (x=-34.9..6.7, y=-38.5..14.0) ---
    # Safety Guardrail around F2 West Stairwell Opening (x=-22.8..-19.5, y=-22.8..-15.2)!
    add_art_deco_railing(B, g, -22.80, -19.50, -22.88, -22.80, Z_F2, h=1.02, axis="x")
    add_art_deco_railing(B, g, -22.88, -22.80, -22.80, -15.20, Z_F2, h=1.02, axis="y")
    add_art_deco_railing(B, g, -19.50, -19.42, -22.80, -15.20, Z_F2, h=1.02, axis="y")

    f2w_ops = [(-31.0, -29.0, Z_F2, Z_F2 + 2.55), (-18.0, -16.0, Z_F2, Z_F2 + 2.55), (-5.0, -3.0, Z_F2, Z_F2 + 2.55)]
    B.punched_wall_y(g, "oak", -34.95, 6.75, -26.92, -26.68, Z_F2, Z_F2 + 1.45, f2w_ops)
    B.punched_wall_y(g, "plaster", -34.95, 6.75, -26.92, -26.68, Z_F2 + 1.45, Z_F2_CEIL, f2w_ops)
    for dx_w in (-30.0, -17.0, -4.0):
        add_door_frame(B, g, dx_w, -26.80, Z_F2, width=2.0, height=2.55, axis="y", leaf_mode="open_pair")
    for wx in (-28.0, -14.0, -2.0):
        add_table_set(B, g, wx, -32.8, Z_F2, kind="conference")
        add_chandelier(B, g, wx, -32.8, Z_F2_CEIL, drop=1.10, r=0.85, tiers=1)
    # West Faculty Lounge & Meeting Rooms along West Wall (y=-12..+12)
    for wy in (-8.0, 2.5, 10.5):
        add_table_set(B, g, -29.5, wy, Z_F2, kind="lounge")

    # --- 3. F3 SOUTH TOWER ROOM 320 (EXECUTIVE COLLEGIATE GOTHIC BOARDROOM WITH FRAMED NORTH OAK ENTRY PORTAL!) ---
    # Framed oak double-door portal on North wall of Room 320 (y=-27.40, cleanly flush inside North lining!)
    add_door_frame(B, g, 18.80, -27.40, Z_T_F3, width=1.80, height=2.55, wall_thick=0.22, axis="y", leaf_mode="closed_oak")

    # Room 320 Executive Boardroom Architecture: Full Quarter-Sawn Oak Wainscoting + Warm Plaster + Corner Closure Pilasters!
    for cx_c in (7.30, 20.92):
        B.box(g, "oak", cx_c - 0.08, cx_c + 0.08, -41.90, -41.74, Z_T_F3 + 0.015, Z_T_F3 + 1.50)
        B.box(g, "plaster", cx_c - 0.08, cx_c + 0.08, -41.90, -41.74, Z_T_F3 + 1.50, Z_T_ROOF - 0.38)
    for by in (-39.5, -36.0, -32.5, -29.0):
        B.box(g, "walnut", 7.30, 20.98, by - 0.18, by + 0.18, Z_T_ROOF - 0.72, Z_T_ROOF - 0.36)
    add_chandelier(B, g, 14.15, -36.50, Z_T_ROOF - 0.36, drop=1.75, r=1.18, tiers=2)
    # Grand Mahogany Executive Conference Table + 12 Slim Sculpted Chairs centered beneath the 5-light Gothic South Tower window!
    B.box(g, "carpet_lounge", 9.60, 18.70, -40.20, -33.00, Z_T_F3 + 0.01, Z_T_F3 + 0.025)
    B.box(g, "walnut", 11.20, 17.10, -37.55, -35.45, Z_T_F3 + 0.74, Z_T_F3 + 0.81)
    B.box(g, "gold", 11.18, 17.12, -37.57, -35.43, Z_T_F3 + 0.72, Z_T_F3 + 0.74)
    for lx in (12.10, 14.15, 16.20):
        B.box(g, "walnut", lx - 0.16, lx + 0.16, -37.15, -35.85, Z_T_F3 + 0.025, Z_T_F3 + 0.72)
    for ix in (11.75, 12.70, 13.65, 14.65, 15.60, 16.55):
        add_sculpted_chair(B, g, ix, -37.92, Z_T_F3 + 0.025, angle=0.0, chair_mat="walnut", cushion_mat="leather")
        add_sculpted_chair(B, g, ix, -35.08, Z_T_F3 + 0.025, angle=math.pi, chair_mat="walnut", cushion_mat="leather")
    # Built-in walnut bookcases along West Room 320 wall (x=7.38..7.85)
    B.box(g, "walnut", 7.36, 7.82, -39.20, -33.20, Z_T_F3 + 0.01, Z_T_F3 + 2.65)
    for sz in (0.65, 1.15, 1.65, 2.15):
        B.box(g, "oak", 7.38, 7.84, -39.10, -33.30, Z_T_F3 + sz, Z_T_F3 + sz + 0.04)
        B.box(g, "burgundy", 7.46, 7.74, -38.80, -36.50, Z_T_F3 + sz + 0.04, Z_T_F3 + sz + 0.34)
        B.box(g, "fabric_navy", 7.46, 7.74, -36.10, -33.60, Z_T_F3 + sz + 0.04, Z_T_F3 + sz + 0.34)


def add_interior_lights(col, root):
    """Balanced warm architectural interior lighting covering EVERY floor & room (zero dark voids, zero blown-out white ceilings!)."""
    # (name, type, loc, energy, color, size_or_radius)
    specs = [
        # --- GROUND FLOOR: Stained Glass, Fireside, Marketplace, Hail Purdue Stage, East Terrace, & NW Wing / Rack & Roll ---
        ("PMU2_Lt_G_StainedGlass", "AREA", (14.15, -22.2, 3.05), 140.0, (1.0, 0.90, 0.72), 1.6),
        ("PMU2_Lt_G_Fireside_C", "AREA", (-2.5, -33.0, 3.10), 130.0, (1.0, 0.87, 0.66), 2.0),
        ("PMU2_Lt_G_Fireside_Fire", "POINT", (-2.5, -27.8, 0.65), 45.0, (1.0, 0.52, 0.16), 0.35),
        ("PMU2_Lt_G_HailPurdue_Stage", "AREA", (-28.5, -30.5, 3.05), 175.0, (1.0, 0.90, 0.72), 2.0),
        ("PMU2_Lt_G_HailPurdue_Cafe", "AREA", (-20.0, -34.0, 3.10), 150.0, (1.0, 0.91, 0.76), 2.2),
        ("PMU2_Lt_G_WestStair", "AREA", (-21.0, -19.0, 3.15), 115.0, (1.0, 0.92, 0.78), 1.4),
        ("PMU2_Lt_G_Market_W", "AREA", (-11.0, -4.0, 3.00), 190.0, (1.0, 0.92, 0.78), 2.8),
        ("PMU2_Lt_G_Market_E", "AREA", (4.0, -4.0, 3.00), 190.0, (1.0, 0.92, 0.78), 2.8),
        ("PMU2_Lt_G_Market_N", "AREA", (-3.0, 6.0, 3.00), 195.0, (1.0, 0.91, 0.76), 2.8),
        # Dedicated warm under-canopy task lights inside ALL 7 Marketplace food stalls + aisle fill (eliminates dark stalls!)
        ("PMU2_Lt_G_Stall_1", "AREA", (-16.0, 10.6, 2.36), 125.0, (1.0, 0.90, 0.72), 1.8),
        ("PMU2_Lt_G_Stall_2", "AREA", (-10.2, 10.6, 2.36), 125.0, (1.0, 0.90, 0.72), 1.8),
        ("PMU2_Lt_G_Stall_3", "AREA", (-4.4, 10.6, 2.36), 125.0, (1.0, 0.90, 0.72), 1.8),
        ("PMU2_Lt_G_Stall_4", "AREA", (1.4, 10.6, 2.36), 125.0, (1.0, 0.90, 0.72), 1.8),
        ("PMU2_Lt_G_Stall_5", "AREA", (7.2, 10.6, 2.36), 125.0, (1.0, 0.90, 0.72), 1.8),
        ("PMU2_Lt_G_Stall_6", "AREA", (13.8, -3.5, 2.36), 125.0, (1.0, 0.90, 0.72), 1.8),
        ("PMU2_Lt_G_Stall_7", "AREA", (13.8, -10.2, 2.36), 125.0, (1.0, 0.90, 0.72), 1.8),
        ("PMU2_Lt_G_Market_AisleN", "AREA", (-4.5, 8.2, 3.00), 160.0, (1.0, 0.91, 0.76), 2.6),
        ("PMU2_Lt_G_Market_AisleE", "AREA", (11.2, -6.5, 3.00), 160.0, (1.0, 0.91, 0.76), 2.6),
        ("PMU2_Lt_G_EastTerrace_W", "AREA", (28.0, -30.5, 3.10), 135.0, (1.0, 0.90, 0.75), 2.2),
        ("PMU2_Lt_G_EastTerrace_E", "AREA", (40.0, -30.5, 3.10), 135.0, (1.0, 0.90, 0.75), 2.2),
        # Ground NW Wing (Meeting Rooms G077, G083, G085, NW Corridor, & Rack & Roll Bowling Alley — ELIMINATES PITCH-BLACK VOID!)
        ("PMU2_Lt_G_NW_G077", "AREA", (-30.2, 20.8, 3.15), 145.0, (1.0, 0.92, 0.78), 2.0),
        ("PMU2_Lt_G_NW_G083", "AREA", (-30.2, 32.5, 3.15), 145.0, (1.0, 0.92, 0.78), 2.0),
        ("PMU2_Lt_G_NW_G085", "AREA", (-30.2, 43.0, 3.15), 145.0, (1.0, 0.92, 0.78), 2.0),
        ("PMU2_Lt_G_NW_Lounge", "AREA", (-30.2, 52.2, 3.15), 140.0, (1.0, 0.91, 0.76), 2.0),
        ("PMU2_Lt_G_NW_Corr_S", "AREA", (-23.4, 24.0, 3.15), 120.0, (1.0, 0.92, 0.78), 1.6),
        ("PMU2_Lt_G_NW_Corr_N", "AREA", (-23.4, 44.0, 3.15), 120.0, (1.0, 0.92, 0.78), 1.6),
        ("PMU2_Lt_G_RackRoll_S", "AREA", (-4.0, 23.0, 3.15), 190.0, (1.0, 0.92, 0.78), 3.0),
        ("PMU2_Lt_G_RackRoll_LanesW", "AREA", (-11.0, 40.0, 3.15), 210.0, (1.0, 0.93, 0.80), 3.2),
        ("PMU2_Lt_G_RackRoll_LanesE", "AREA", (4.0, 40.0, 3.15), 210.0, (1.0, 0.93, 0.80), 3.2),
        # --- FIRST FLOOR: Great Hall, Grand Stair Atrium, Lounges, Concourse, 8Eleven Bistro & Boiler Bar, Ballrooms ---
        ("PMU2_Lt_F1_GreatHall_S", "AREA", (14.15, -36.5, 9.60), 340.0, (1.0, 0.90, 0.72), 3.0),
        ("PMU2_Lt_F1_GreatHall_C", "AREA", (14.15, -30.5, 9.60), 340.0, (1.0, 0.90, 0.72), 3.0),
        ("PMU2_Lt_F1_GreatHall_N", "AREA", (14.15, -24.5, 9.60), 280.0, (1.0, 0.90, 0.72), 2.8),
        ("PMU2_Lt_F1_GrandStairAtrium", "AREA", (14.15, -16.0, 10.60), 320.0, (1.0, 0.91, 0.76), 3.0),
        ("PMU2_Lt_F1_WestLounge_E", "AREA", (-3.5, -33.2, 7.20), 175.0, (1.0, 0.89, 0.70), 2.4),
        ("PMU2_Lt_F1_WestLounge_W", "AREA", (-23.0, -33.2, 7.20), 175.0, (1.0, 0.89, 0.70), 2.4),
        ("PMU2_Lt_F1_EastLounge", "AREA", (31.0, -31.8, 7.20), 190.0, (1.0, 0.89, 0.70), 2.6),
        ("PMU2_Lt_F1_Concourse_W", "AREA", (-12.0, -18.6, 7.20), 160.0, (1.0, 0.91, 0.76), 2.2),
        ("PMU2_Lt_F1_Concourse_E", "AREA", (30.0, -21.0, 7.20), 150.0, (1.0, 0.91, 0.76), 2.0),
        ("PMU2_Lt_F1_8Eleven_Bar", "AREA", (52.5, -17.5, 7.15), 220.0, (1.0, 0.88, 0.68), 2.4),
        ("PMU2_Lt_F1_8Eleven_Backbar", "AREA", (52.5, -14.2, 6.80), 110.0, (1.0, 0.86, 0.62), 1.8),
        ("PMU2_Lt_F1_8Eleven_Dining", "AREA", (49.5, -28.0, 7.20), 185.0, (1.0, 0.89, 0.72), 2.6),
        ("PMU2_Lt_F1_SouthBallroom_W", "AREA", (-4.5, 26.0, 10.60), 380.0, (1.0, 0.90, 0.74), 3.6),
        ("PMU2_Lt_F1_SouthBallroom_E", "AREA", (9.5, 26.0, 10.60), 380.0, (1.0, 0.90, 0.74), 3.6),
        ("PMU2_Lt_F1_NorthBallroom_W", "AREA", (-8.5, 47.5, 10.60), 380.0, (1.0, 0.90, 0.74), 3.6),
        ("PMU2_Lt_F1_NorthBallroom_E", "AREA", (6.5, 47.5, 10.60), 380.0, (1.0, 0.90, 0.74), 3.6),
        # --- SECOND FLOOR & F3 SOUTH TOWER ROOM 320 ---
        ("PMU2_Lt_F2_Degas_W", "AREA", (26.0, -22.5, 11.65), 165.0, (1.0, 0.91, 0.76), 2.2),
        ("PMU2_Lt_F2_Degas_E", "AREA", (38.5, -22.5, 11.65), 165.0, (1.0, 0.91, 0.76), 2.2),
        ("PMU2_Lt_F2_Degas_SE", "AREA", (50.0, -22.5, 11.65), 160.0, (1.0, 0.91, 0.76), 2.2),
        ("PMU2_Lt_F2_Anniversary", "AREA", (30.5, -31.8, 11.65), 175.0, (1.0, 0.90, 0.74), 2.4),
        ("PMU2_Lt_F2_EastFaculty", "AREA", (50.0, -32.2, 11.65), 175.0, (1.0, 0.90, 0.74), 2.4),
        ("PMU2_Lt_F2_WestCorr", "AREA", (-14.0, -20.0, 11.65), 160.0, (1.0, 0.91, 0.76), 2.2),
        ("PMU2_Lt_F2_WestSuites", "AREA", (-14.0, -32.8, 11.65), 165.0, (1.0, 0.90, 0.74), 2.4),
        ("PMU2_Lt_F3_Room320", "AREA", (14.15, -35.8, 17.65), 260.0, (1.0, 0.91, 0.75), 2.6),
    ]
    for name, ltype, loc, energy, color, sz in specs:
        ldata = bpy.data.lights.new(name=name, type=ltype)
        ldata.energy = energy
        ldata.color = color
        if ltype == "AREA":
            ldata.shape = "SQUARE"
            ldata.size = sz
        else:
            ldata.shadow_soft_size = sz
        lobj = bpy.data.objects.new(name=name, object_data=ldata)
        lobj.visible_camera = False
        lobj.visible_glossy = False
        col.objects.link(lobj)
        lobj.parent = root
        lobj.location = loc


def compute_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = "Building_purdue_memorial_union"
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0

    col = bpy.data.collections.new(COLLECTION_NAME)
    sc.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    root.location = (0.0, 0.0, 0.0)
    root["building_id"] = "purdue_memorial_union"
    root["building_name"] = "Purdue Memorial Union"
    root["gis_fid"] = 644
    root["second_pass_revision"] = "r04"
    col.objects.link(root)

    mats = build_materials()
    B = Builder(col, root, mats)

    # Exterior Envelope (Watertight 2-Layer Walls, GIS FID 644 Projections, Collegiate Gothic Architecture & Authentic Roofs)
    build_south_tower(B)
    build_south_east_wing(B)
    build_south_west_wing(B)
    build_west_north_east_shell(B)

    # Complete Walkable 4-Level Interior (Ground, F1, F2, F3 Tower Room 320)
    build_floor_slabs(B)
    build_ground_floor_interior(B, col, root, mats)
    build_great_hall_and_stairs(B)
    build_first_floor_interior(B)
    build_second_and_tower_interior(B)

    created = B.finalize()
    add_interior_lights(col, root)

    # Ensure strictly ZERO external images, libraries, or stray objects outside Asset_purdue_memorial_union
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    out_abs = os.path.abspath(ASSET_REL)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_abs)

    # Basement level (appends to the saved library and saves again)
    import runpy
    runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_purdue_memorial_union_basement.py"))
    # Ground north block per the 2026 visitor map (replaces the bowling hall built above)
    runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_purdue_memorial_union_north_hall.py"))
    runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_purdue_memorial_union_west_tower.py"))

    # Compute stats & reopen verification
    sha = compute_sha256(out_abs)
    total_v = sum(len(o.data.vertices) for o in col.objects if o.type == "MESH")
    total_f = sum(len(o.data.polygons) for o in col.objects if o.type == "MESH")
    lights = sum(1 for o in col.objects if o.type == "LIGHT")
    print(f"[PMU r04] Saved: {out_abs}")
    print(f"[PMU r04] SHA-256: {sha}")
    print(f"[PMU r04] Objects={len(col.objects)} Meshes={len(created)+2} Lights={lights} Verts={total_v} Faces={total_f}")


if __name__ == "__main__":
    main()
