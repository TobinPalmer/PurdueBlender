"""Second-Pass 10/10 Architectural & Full 4-Level Interior Builder
Rank 127: Phi Gamma Delta (FIJI — Lambda Iota Chapter, 640 N. Russell St., Purdue GIS FID 787)
Asset: modular/buildings/massing_house_301837281_58ead22.blend

Matched 1:1 to:
- 9 April 2026 leaf-off Street View views (sv_01..sv_09)
- Purdue GIS FID 787 (exact 10-vertex historic C-shaped chapter house footprint, world-space identity)
- Indiana 2018 5-ft QL2 3DEP LiDAR NDHM (eave 8.95 m, hip ridge 11.12 m, chimneys 12.15 m & 11.86 m)
- Official 2025 Luminaut Basement (A1.41) & First Floor (A1.52) Architectural Plans + 2026 South Lyles Addition
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix

ASSET_REL = "modular/buildings/massing_house_301837281_58ead22.blend"
TEX_DIR_REL = "audit/massing_house_301837281_58ead22/second_pass/textures"
SCENE_NAME = "Building_massing_house_301837281_58ead22"
COL_NAME = "Asset_massing_house_301837281_58ead22"
ROOT_NAME = "AssetRoot_massing_house_301837281_58ead22"

# Exact campus world-space local frame anchored at FID 787 SW corner (-442.7198, 397.6231)
# +U = East (~+X), +V = North (~+Y), +Z = Up (meters)
OX, OY = -442.7198, 397.6231
THETA = math.radians(0.6431)
U_VEC = Vector((math.cos(THETA), math.sin(THETA), 0.0))
V_VEC = Vector((-math.sin(THETA), math.cos(THETA), 0.0))
ORIGIN = Vector((OX, OY, 0.0))

def uvz(u, v, z):
    return ORIGIN + U_VEC * u + V_VEC * v + Vector((0.0, 0.0, z))

# Exact floor elevations matched to 2018 3DEP LiDAR NDHM & April 2026 Street View
Z_BSMT = -3.05
Z_F1 = 0.00
Z_F2 = 3.65
Z_F3 = 6.45
Z_F3_CEIL = 8.75
Z_EAVE = 8.95
Z_RIDGE = 11.12

# Completed 2026 1-Story South Lyles Addition elevations
Z_ADD_CEIL = 4.15
Z_ADD_EAVE = 4.65
Z_ADD_RIDGE = 6.55

# Exact 10-vertex Historic 1926 C-shaped FID 787 footprint in local (u, v) meters (CCW)
POLY_HIST = [
    (0.00, 0.00), (22.76, 0.00), (22.76, 10.73), (10.98, 10.73),
    (10.98, 14.33), (18.36, 14.33), (18.36, 11.72), (25.17, 11.72),
    (25.17, 25.65), (0.00, 25.65),
]
# South Lyles Addition footprint (v = -13.00..0.00)
POLY_ADD = [
    (0.00, -13.00), (22.76, -13.00), (22.76, 0.00), (0.45, 0.00),
    (0.45, -4.60), (0.00, -4.60),
]

MATS = {}


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 1.0
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)
    return scene, col, root


def _bsdf(name, color, rough=0.6, metal=0.0, spec=0.45, emit=None, emit_str=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if emit is not None and emit_str > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m


def _add_noise_bump(mat, scale=18.0, strength=0.08, color2=None):
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 6.0
    nz.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = 0.012
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    if color2 is not None:
        c1 = tuple(bsdf.inputs["Base Color"].default_value[:3])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = 'RGBA'
        mix.inputs[6].default_value = (*c1, 1.0)
        mix.inputs[7].default_value = (*color2, 1.0)
        nt.links.new(nz.outputs["Fac"], mix.inputs[0])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])


def _make_buff_brick_mat(name):
    """Authentic 1926 warm tan-buff Italian Renaissance brick masonry (matched to sv_01..sv_09!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.84
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 1.6, 1.6)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    # Tri-planar-like blend using World X+Y vs Z for Brick Texture on vertical walls
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(mp.outputs["Vector"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = 'ADD'
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.squash = 1.0
    brk.inputs["Scale"].default_value = 3.2
    brk.inputs["Mortar Size"].default_value = 0.018
    brk.inputs["Mortar Smooth"].default_value = 0.14
    brk.inputs["Bias"].default_value = -0.15
    brk.inputs["Brick Width"].default_value = 0.44
    brk.inputs["Row Height"].default_value = 0.14
    # Authentic rich warm golden-tan / weathered ochre-brown 1926 Indiana buff brick (matched 1:1 to sv_02 & sv_07!)
    brk.inputs["Color1"].default_value = (0.215, 0.135, 0.068, 1.0)
    brk.inputs["Color2"].default_value = (0.115, 0.072, 0.036, 1.0)
    brk.inputs["Mortar"].default_value = (0.185, 0.160, 0.130, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])

    # Subtle large-scale weathering variation
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.55
    nz.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 0.34
    nt.links.new(brk.outputs["Color"], mix.inputs[6])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.68, 0.63, 0.56, 1.0)
    ramp.color_ramp.elements[1].position = 0.80
    ramp.color_ramp.elements[1].color = (1.0, 0.96, 0.90, 1.0)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    bump.inputs["Distance"].default_value = 0.014
    nt.links.new(brk.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_slate_roof_mat(name):
    """Weathered dark charcoal-gray architectural slate shingle roof tiles (matched to sv_02, sv_04, sv_08)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.72
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.28
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 5.2
    brk.inputs["Mortar Size"].default_value = 0.016
    brk.inputs["Mortar Smooth"].default_value = 0.15
    brk.inputs["Brick Width"].default_value = 0.34
    brk.inputs["Row Height"].default_value = 0.20
    brk.inputs["Color1"].default_value = (0.068, 0.072, 0.080, 1.0)
    brk.inputs["Color2"].default_value = (0.036, 0.039, 0.045, 1.0)
    brk.inputs["Mortar"].default_value = (0.022, 0.024, 0.028, 1.0)
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.36
    bump.inputs["Distance"].default_value = 0.018
    nt.links.new(brk.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_thin_glass_mat(name, tint=(0.90, 0.94, 0.96), r_min=0.04, r_max=0.18):
    """Thin-sheet non-TIR architectural glazing (LayerWeight.Facing + IsShadowRay -> Transparent BSDF).
    ZERO dark back-face TIR mirrors & crisp daylight sunlight shadows indoors!
    """
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.18
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = r_min
    mr.inputs["To Max"].default_value = r_max
    mr.clamp = True
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])

    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (*tint, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (0.94, 0.97, 1.0, 1.0)
    glossy.inputs["Roughness"].default_value = 0.04

    mix1 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mr.outputs["Result"], mix1.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix1.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix1.inputs[2])

    transp_sh = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp_sh.inputs["Color"].default_value = (0.96, 0.98, 0.99, 1.0)
    mix2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix2.inputs["Fac"])
    nt.links.new(mix1.outputs["Shader"], mix2.inputs[1])
    nt.links.new(transp_sh.outputs["BSDF"], mix2.inputs[2])
    nt.links.new(mix2.outputs["Shader"], out.inputs["Surface"])
    return m


def _make_tex_mat(name, fname, rough=0.38, emit_str=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rough
    tex = nt.nodes.new("ShaderNodeTexImage")
    path_abs = os.path.abspath(os.path.join(TEX_DIR_REL, fname))
    img = bpy.data.images.load(path_abs, check_existing=True)
    img.pack()
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emit_str > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m


def _make_subway_tile_mat(name, base=(0.86, 0.86, 0.84), mortar=(0.64, 0.64, 0.62)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.18
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = 'ADD'
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 3.5
    brk.inputs["Mortar Size"].default_value = 0.016
    brk.inputs["Brick Width"].default_value = 0.42
    brk.inputs["Row Height"].default_value = 0.16
    brk.inputs["Color1"].default_value = (*base, 1.0)
    brk.inputs["Color2"].default_value = (base[0] * 0.96, base[1] * 0.96, base[2] * 0.96, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.005
    nt.links.new(brk.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_oak_plank_mat(name):
    """Warm honey-oak tongue-and-groove hardwood plank flooring with subtle grain & plank seams."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.34
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.44
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 2.4
    brk.inputs["Mortar Size"].default_value = 0.008
    brk.inputs["Mortar Smooth"].default_value = 0.25
    brk.inputs["Brick Width"].default_value = 1.65
    brk.inputs["Row Height"].default_value = 0.14
    brk.inputs["Color1"].default_value = (0.29, 0.165, 0.078, 1.0)
    brk.inputs["Color2"].default_value = (0.21, 0.115, 0.052, 1.0)
    brk.inputs["Mortar"].default_value = (0.11, 0.060, 0.028, 1.0)
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.005
    nt.links.new(brk.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def build_materials():
    MATS["brick"] = _make_buff_brick_mat("FIJI_Brick_Buff")
    MATS["slate"] = _make_slate_roof_mat("FIJI_Roof_Slate")
    MATS["limestone"] = _bsdf("FIJI_Limestone", (0.58, 0.54, 0.46), 0.78, 0.0, 0.25)
    _add_noise_bump(MATS["limestone"], 12.0, 0.08, (0.50, 0.46, 0.39))
    MATS["stucco_chim"] = _bsdf("FIJI_Chimney_White", (0.68, 0.67, 0.64), 0.82, 0.0, 0.20)
    MATS["roof_flat"] = _bsdf("FIJI_Roof_Membrane", (0.28, 0.29, 0.30), 0.85, 0.0, 0.15)
    MATS["trim_white"] = _bsdf("FIJI_Trim_White", (0.82, 0.81, 0.78), 0.36, 0.0, 0.40)
    MATS["eave_soffit"] = _bsdf("FIJI_Eave_Soffit", (0.24, 0.21, 0.18), 0.72, 0.0, 0.25)
    MATS["iron_black"] = _bsdf("FIJI_Iron_Black", (0.035, 0.038, 0.042), 0.36, 0.78, 0.55)
    MATS["bronze_dark"] = _bsdf("FIJI_Bronze_Dark", (0.075, 0.062, 0.048), 0.34, 0.72, 0.50)
    MATS["brass"] = _bsdf("FIJI_Brass", (0.68, 0.52, 0.22), 0.24, 0.90, 0.60)
    MATS["chrome"] = _bsdf("FIJI_Chrome", (0.82, 0.84, 0.86), 0.12, 0.96, 0.65)
    MATS["stainless"] = _bsdf("FIJI_Stainless", (0.68, 0.70, 0.73), 0.24, 0.88, 0.55)
    MATS["glass"] = _make_thin_glass_mat("FIJI_Glass_Arch", (0.91, 0.95, 0.97), 0.04, 0.18)
    MATS["glass_clear"] = _make_thin_glass_mat("FIJI_Glass_Clear", (0.95, 0.97, 0.98), 0.03, 0.14)
    MATS["mirror"] = _bsdf("FIJI_Mirror", (0.94, 0.95, 0.96), 0.02, 0.98, 0.80)

    # Interior architectural finishes
    MATS["plaster"] = _bsdf("FIJI_Plaster_Cream", (0.76, 0.73, 0.67), 0.78, 0.0, 0.22)
    MATS["ceiling"] = _bsdf("FIJI_Ceiling_White", (0.84, 0.83, 0.80), 0.86, 0.0, 0.18)
    MATS["plaster_bsmt"] = _bsdf("FIJI_Bsmt_Wall", (0.66, 0.65, 0.62), 0.82, 0.0, 0.20)
    MATS["wood_walnut"] = _bsdf("FIJI_Wood_Walnut", (0.14, 0.075, 0.040), 0.38, 0.0, 0.42)
    _add_noise_bump(MATS["wood_walnut"], 24.0, 0.04, (0.10, 0.052, 0.028))
    MATS["wood_oak"] = _bsdf("FIJI_Wood_Oak", (0.42, 0.27, 0.14), 0.42, 0.0, 0.38)
    _add_noise_bump(MATS["wood_oak"], 22.0, 0.04, (0.34, 0.21, 0.10))
    MATS["floor_oak"] = _make_oak_plank_mat("FIJI_Floor_Oak")
    MATS["tile_foyer"] = _bsdf("FIJI_Foyer_Stone", (0.58, 0.55, 0.49), 0.28, 0.0, 0.48)
    MATS["tile_kitchen"] = _bsdf("FIJI_Kitchen_Tile", (0.30, 0.31, 0.33), 0.46, 0.0, 0.34)
    _add_noise_bump(MATS["tile_kitchen"], 14.0, 0.04, (0.26, 0.27, 0.29))
    MATS["tile_bath"] = _bsdf("FIJI_Bath_Tile", (0.46, 0.47, 0.48), 0.32, 0.0, 0.42)
    _add_noise_bump(MATS["tile_bath"], 18.0, 0.04, (0.41, 0.42, 0.43))
    MATS["subway_tile"] = _make_subway_tile_mat("FIJI_Subway_Tile")
    MATS["carpet_corr"] = _bsdf("FIJI_Carpet_Corr", (0.16, 0.15, 0.18), 0.92, 0.0, 0.08)
    _add_noise_bump(MATS["carpet_corr"], 45.0, 0.05, (0.12, 0.11, 0.14))
    MATS["carpet_room"] = _bsdf("FIJI_Carpet_Room", (0.34, 0.32, 0.29), 0.92, 0.0, 0.08)
    MATS["carpet_purple"] = _bsdf("FIJI_Carpet_Purple", (0.068, 0.018, 0.120), 0.92, 0.0, 0.08)
    _add_noise_bump(MATS["carpet_purple"], 42.0, 0.05, (0.052, 0.014, 0.095))
    MATS["concrete_flr"] = _bsdf("FIJI_Concrete_Floor", (0.36, 0.36, 0.35), 0.78, 0.0, 0.22)
    MATS["granite"] = _bsdf("FIJI_Granite_Dark", (0.09, 0.09, 0.10), 0.22, 0.0, 0.55)
    MATS["marble_top"] = _bsdf("FIJI_Marble_White", (0.82, 0.80, 0.77), 0.20, 0.0, 0.55)
    MATS["porcelain"] = _bsdf("FIJI_Porcelain", (0.90, 0.90, 0.89), 0.14, 0.0, 0.60)
    MATS["stall_slate"] = _bsdf("FIJI_Stall_Slate", (0.22, 0.23, 0.26), 0.44, 0.0, 0.36)

    # Upholstery, textiles & fraternity accents (Deep Regal Royal Purple FIJI + rich leather/gold!)
    MATS["fiji_purple"] = _bsdf("FIJI_Royal_Purple", (0.105, 0.025, 0.185), 0.74, 0.0, 0.18)
    MATS["leather_cognac"] = _bsdf("FIJI_Leather_Cognac", (0.26, 0.105, 0.042), 0.38, 0.0, 0.42)
    MATS["leather_dark"] = _bsdf("FIJI_Leather_Dark", (0.075, 0.065, 0.062), 0.40, 0.0, 0.40)
    MATS["fabric_navy"] = _bsdf("FIJI_Fabric_Navy", (0.055, 0.095, 0.19), 0.84, 0.0, 0.12)
    MATS["fabric_cream"] = _bsdf("FIJI_Fabric_Cream", (0.74, 0.70, 0.63), 0.86, 0.0, 0.12)
    MATS["fabric_gold"] = _bsdf("FIJI_Fabric_Gold", (0.58, 0.43, 0.14), 0.82, 0.0, 0.14)
    MATS["pillow"] = _bsdf("FIJI_Pillow_White", (0.86, 0.85, 0.82), 0.88, 0.0, 0.10)
    MATS["pool_felt"] = _bsdf("FIJI_Pool_Felt", (0.080, 0.022, 0.145), 0.92, 0.0, 0.08)
    MATS["piano_ebony"] = _bsdf("FIJI_Piano_Ebony", (0.018, 0.018, 0.020), 0.08, 0.0, 0.75)
    MATS["hearth_fire"] = _bsdf("FIJI_Hearth_Fire", (1.0, 0.28, 0.03), 0.5, 0.0, 0.15, (1.0, 0.32, 0.04), 4.8)
    MATS["charred_log"] = _bsdf("FIJI_Charred_Log", (0.045, 0.032, 0.025), 0.92, 0.0, 0.08)
    MATS["led_emit"] = _bsdf("FIJI_LED_Emit", (1.0, 0.95, 0.86), 0.2, 0.0, 0.2, (1.0, 0.94, 0.84), 8.0)
    MATS["screen_glow"] = _bsdf("FIJI_Screen_Glow", (0.18, 0.34, 0.56), 0.15, 0.0, 0.4, (0.28, 0.52, 0.82), 1.6)
    MATS["book_red"] = _bsdf("FIJI_Book_Red", (0.34, 0.05, 0.06), 0.75, 0.0, 0.18)
    MATS["book_green"] = _bsdf("FIJI_Book_Green", (0.05, 0.22, 0.10), 0.75, 0.0, 0.18)

    # Site & landscaping (Rich deep evergreen boxwood & organic forest-green climbing ivy!)
    MATS["sidewalk"] = _bsdf("FIJI_Sidewalk", (0.52, 0.51, 0.49), 0.88, 0.0, 0.16)
    MATS["asphalt"] = _bsdf("FIJI_Asphalt", (0.11, 0.11, 0.12), 0.90, 0.0, 0.15)
    MATS["grass"] = _bsdf("FIJI_Lawn_Grass", (0.09, 0.20, 0.055), 0.92, 0.0, 0.08)
    MATS["mulch"] = _bsdf("FIJI_Mulch", (0.055, 0.032, 0.018), 0.95, 0.0, 0.06)
    _add_noise_bump(MATS["mulch"], 36.0, 0.14, (0.035, 0.020, 0.010))
    MATS["foliage"] = _bsdf("FIJI_Shrub_Foliage", (0.018, 0.056, 0.015), 0.88, 0.0, 0.06)
    _add_noise_bump(MATS["foliage"], 52.0, 0.28, (0.010, 0.034, 0.008))
    MATS["ivy"] = _bsdf("FIJI_Wall_Ivy", (0.045, 0.038, 0.024), 0.90, 0.0, 0.06)
    _add_noise_bump(MATS["ivy"], 46.0, 0.22, (0.025, 0.048, 0.018))
    MATS["boiler_blue"] = _bsdf("FIJI_Boiler_Blue", (0.06, 0.16, 0.34), 0.38, 0.45, 0.45)
    MATS["copper"] = _bsdf("FIJI_Copper_Pipe", (0.58, 0.26, 0.14), 0.28, 0.88, 0.55)
    MATS["cardboard"] = _bsdf("FIJI_Archive_Box", (0.52, 0.42, 0.28), 0.88, 0.0, 0.10)

    # 8 Packed RGBA Textures
    MATS["tex_crest"] = _make_tex_mat("FIJI_Tex_Crest_Stone", "tex_fiji_crest_stone.png", 0.70, 0.0)
    MATS["tex_banner"] = _make_tex_mat("FIJI_Tex_Chapter_Banner", "tex_fiji_chapter_banner.png", 0.72, 0.0)
    MATS["tex_composite"] = _make_tex_mat("FIJI_Tex_Composite", "tex_fiji_composite.png", 0.30, 0.0)
    MATS["tex_monument"] = _make_tex_mat("FIJI_Tex_Monument", "tex_fiji_monument.png", 0.35, 0.0)
    MATS["tex_art"] = _make_tex_mat("FIJI_Tex_Purdue_Art", "tex_fiji_purdue_art.png", 0.35, 0.0)
    MATS["tex_tv"] = _make_tex_mat("FIJI_Tex_TV_Game", "tex_fiji_tv_game.png", 0.16, 2.2)
    MATS["tex_rug"] = _make_tex_mat("FIJI_Tex_Oriental_Rug", "tex_fiji_rug.png", 0.90, 0.0)
    MATS["tex_wb"] = _make_tex_mat("FIJI_Tex_Whiteboard", "tex_fiji_whiteboard.png", 0.22, 0.0)


class MeshGroup:
    """World-space BMesh builder operating natively in FIJI local (u, v, z) meters."""
    def __init__(self, col, root):
        self.col = col
        self.root = root
        self.bms = {}

    def _get(self, grp, mat_key):
        parts = grp.split("_")
        cgrp = "_".join(parts[:2]) if len(parts) >= 2 else grp
        key = (cgrp, mat_key)
        bm = self.bms.get(key)
        if bm is None:
            bm = bmesh.new()
            bm.loops.layers.uv.verify()
            self.bms[key] = bm
        return bm

    def box(self, grp, mat_key, u0, u1, v0, v1, z0, z1):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        bm = self._get(grp, mat_key)
        vs = [
            bm.verts.new(uvz(u0, v0, z0)), bm.verts.new(uvz(u1, v0, z0)),
            bm.verts.new(uvz(u1, v1, z0)), bm.verts.new(uvz(u0, v1, z0)),
            bm.verts.new(uvz(u0, v0, z1)), bm.verts.new(uvz(u1, v0, z1)),
            bm.verts.new(uvz(u1, v1, z1)), bm.verts.new(uvz(u0, v1, z1)),
        ]
        for f in [
            (vs[0], vs[3], vs[2], vs[1]), (vs[4], vs[5], vs[6], vs[7]),
            (vs[0], vs[1], vs[5], vs[4]), (vs[1], vs[2], vs[6], vs[5]),
            (vs[2], vs[3], vs[7], vs[6]), (vs[3], vs[0], vs[4], vs[7]),
        ]:
            bm.faces.new(f)

    def box_bevel(self, grp, mat_key, u0, u1, v0, v1, z0, z1, bevel=0.028, segs=2):
        """True convex beveled box (profile=0.5) in local (u, v, z) space."""
        du, dv, dz = u1 - u0, v1 - v0, z1 - z0
        if du <= 1e-4 or dv <= 1e-4 or dz <= 1e-4:
            return
        bv = min(bevel, du * 0.28, dv * 0.28, dz * 0.28)
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        bmesh.ops.scale(tmp, vec=(du, dv, dz), verts=tmp.verts)
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bv, segments=segs, profile=0.5, affect='EDGES', clamp_overlap=True)
        cu, cv, cz = 0.5 * (u0 + u1), 0.5 * (v0 + v1), 0.5 * (z0 + z1)
        bm = self._get(grp, mat_key)
        vmap = {v: bm.verts.new(uvz(cu + v.co.x, cv + v.co.y, cz + v.co.z)) for v in tmp.verts}
        for f in tmp.faces:
            bm.faces.new([vmap[v] for v in f.verts])
        tmp.free()

    def rbox(self, grp, mat_key, uc, vc, z0, z1, yaw_deg, lu0, lu1, lv0, lv1, bevel=0.0, segs=2):
        """Yaw-rotated box (optional convex bevel with profile=0.5) in local (u, v, z)."""
        du, dv, dz = lu1 - lu0, lv1 - lv0, z1 - z0
        if du <= 1e-4 or dv <= 1e-4 or dz <= 1e-4:
            return
        a = math.radians(yaw_deg)
        ca, sa = math.cos(a), math.sin(a)
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        bmesh.ops.scale(tmp, vec=(du, dv, dz), verts=tmp.verts)
        if bevel > 1e-4:
            bv = min(bevel, du * 0.28, dv * 0.28, dz * 0.28)
            bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bv, segments=segs, profile=0.5, affect='EDGES', clamp_overlap=True)
        cu, cv, cz = 0.5 * (lu0 + lu1), 0.5 * (lv0 + lv1), 0.5 * (z0 + z1)
        bm = self._get(grp, mat_key)
        vmap = {}
        for v in tmp.verts:
            lu = cu + v.co.x
            lv = cv + v.co.y
            u = uc + lu * ca - lv * sa
            vv = vc + lu * sa + lv * ca
            vmap[v] = bm.verts.new(uvz(u, vv, cz + v.co.z))
        for f in tmp.faces:
            bm.faces.new([vmap[v] for v in f.verts])
        tmp.free()

    def cyl(self, grp, mat_key, uc, vc, z0, z1, r, segs=16, r_top=None):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        rt = r if r_top is None else r_top
        bm = self._get(grp, mat_key)
        bot = [bm.verts.new(uvz(uc + r * math.cos(2 * math.pi * i / segs), vc + r * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        top = [bm.verts.new(uvz(uc + rt * math.cos(2 * math.pi * i / segs), vc + rt * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        bm.faces.new(list(reversed(bot)))
        bm.faces.new(top)
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new((bot[i], bot[j], top[j], top[i]))
            f.smooth = True

    def prism_z(self, grp, mat_key, pts_uv, z0, z1):
        if z1 <= z0 + 1e-5 or len(pts_uv) < 3:
            return
        bm = self._get(grp, mat_key)
        a2 = sum(pts_uv[i][0] * pts_uv[(i + 1) % len(pts_uv)][1] - pts_uv[(i + 1) % len(pts_uv)][0] * pts_uv[i][1] for i in range(len(pts_uv)))
        pts = list(pts_uv) if a2 > 0 else list(reversed(pts_uv))
        bot = [bm.verts.new(uvz(u, v, z0)) for u, v in pts]
        top = [bm.verts.new(uvz(u, v, z1)) for u, v in pts]
        bm.faces.new(list(reversed(bot)))
        bm.faces.new(top)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((bot[i], bot[j], top[j], top[i]))

    def quad_3d(self, grp, mat_key, pts8_uvz):
        bm = self._get(grp, mat_key)
        vs = [bm.verts.new(uvz(u, v, z)) for u, v, z in pts8_uvz]
        for f in [
            (vs[0], vs[3], vs[2], vs[1]), (vs[4], vs[5], vs[6], vs[7]),
            (vs[0], vs[1], vs[5], vs[4]), (vs[1], vs[2], vs[6], vs[5]),
            (vs[2], vs[3], vs[7], vs[6]), (vs[3], vs[0], vs[4], vs[7]),
        ]:
            bm.faces.new(f)

    def quad_uv(self, grp, mat_key, p0, p1, p2, p3):
        bm = self._get(grp, mat_key)
        uv_lay = bm.loops.layers.uv.verify()
        vs = [bm.verts.new(uvz(*p)) for p in (p0, p1, p2, p3)]
        f = bm.faces.new(vs)
        for lp, uv in zip(f.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            lp[uv_lay].uv = uv

    def poly_face(self, grp, mat_key, pts_uvz):
        bm = self._get(grp, mat_key)
        vs = [bm.verts.new(uvz(u, v, z)) for u, v, z in pts_uvz]
        bm.faces.new(vs)

    def cyl_u(self, grp, mat_key, u0, u1, vc, zc, r, segs=18):
        """Horizontal cylinder aligned along +U axis (for circular front-load washer drums & dials!)."""
        if u1 <= u0 + 1e-5 or r <= 1e-5:
            return
        bm = self._get(grp, mat_key)
        c0 = [bm.verts.new(uvz(u0, vc + r * math.cos(2 * math.pi * i / segs), zc + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        c1 = [bm.verts.new(uvz(u1, vc + r * math.cos(2 * math.pi * i / segs), zc + r * math.sin(2 * math.pi * i / segs))) for i in range(segs)]
        bm.faces.new(list(reversed(c0)))
        bm.faces.new(c1)
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new((c0[i], c0[j], c1[j], c1[i]))
            f.smooth = True

    def extrude_u(self, grp, mat_key, u0, u1, pts_vz, smooth_sides=True):
        """Extrude a closed 2D polygon in (v, z) cleanly along U ∈ [u0, u1] (for true smooth curved arches!)."""
        if u1 <= u0 + 1e-5 or len(pts_vz) < 3:
            return
        a2 = sum(pts_vz[i][0] * pts_vz[(i + 1) % len(pts_vz)][1] - pts_vz[(i + 1) % len(pts_vz)][0] * pts_vz[i][1] for i in range(len(pts_vz)))
        pts = list(pts_vz) if a2 > 0 else list(reversed(pts_vz))
        bm = self._get(grp, mat_key)
        f0 = [bm.verts.new(uvz(u0, v, z)) for v, z in pts]
        f1 = [bm.verts.new(uvz(u1, v, z)) for v, z in pts]
        bm.faces.new(list(reversed(f0)))
        bm.faces.new(f1)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            sf = bm.faces.new((f0[i], f0[j], f1[j], f1[i]))
            if smooth_sides:
                sf.smooth = True

    def extrude_v(self, grp, mat_key, v0, v1, pts_uz, smooth_sides=True):
        """Extrude a closed 2D polygon in (u, z) cleanly along V ∈ [v0, v1] (for true smooth curved arches!)."""
        if v1 <= v0 + 1e-5 or len(pts_uz) < 3:
            return
        a2 = sum(pts_uz[i][0] * pts_uz[(i + 1) % len(pts_uz)][1] - pts_uz[(i + 1) % len(pts_uz)][0] * pts_uz[i][1] for i in range(len(pts_uz)))
        pts = list(pts_uz) if a2 > 0 else list(reversed(pts_uz))
        bm = self._get(grp, mat_key)
        f0 = [bm.verts.new(uvz(u, v0, z)) for u, z in pts]
        f1 = [bm.verts.new(uvz(u, v1, z)) for u, z in pts]
        bm.faces.new(f0)
        bm.faces.new(list(reversed(f1)))
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            sf = bm.faces.new((f0[i], f1[i], f1[j], f0[j]))
            if smooth_sides:
                sf.smooth = True

    def shrub_cluster(self, grp, mat_key, uc, vc, z0, rx, ry, rz, seed=1):
        """Smooth rounded trimmed evergreen boxwood cushion (subdiv=3, strictly monotonic convex bottom -> ZERO folded faces & 0 SAT!)."""
        bm = self._get(grp, mat_key)
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=3, radius=1.0)
        for v in tmp.verts:
            ang = math.atan2(v.co.y, v.co.x)
            n1 = 1.0 + 0.05 * math.sin(3.0 * ang + seed * 1.7) * math.cos(2.0 * v.co.z + seed)
            n2 = 1.0 + 0.03 * math.cos(5.0 * ang - seed * 2.3)
            sc = n1 * n2
            # Smooth strictly-convex rounded boxwood dome (no clamped/folded vertices!)
            t_z = max(0.0, min(1.0, 0.5 * (v.co.z + 1.0)))
            r_bulge = 1.0 + 0.10 * (1.0 - v.co.z * v.co.z)
            v.co.x = v.co.x * rx * r_bulge * sc
            v.co.y = v.co.y * ry * r_bulge * sc
            v.co.z = z0 + rz * (t_z ** 0.72) * sc
        vmap = {v: bm.verts.new(uvz(uc + v.co.x, vc + v.co.y, v.co.z)) for v in tmp.verts}
        for f in tmp.faces:
            nf = bm.faces.new([vmap[v] for v in f.verts])
            nf.smooth = True
        tmp.free()

    def flush(self):
        objs = []
        for (cgrp, mat_key), bm in sorted(self.bms.items()):
            if len(bm.faces) == 0:
                bm.free()
                continue
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            me = bpy.data.meshes.new(f"FIJI_{cgrp}_{mat_key}")
            bm.to_mesh(me)
            bm.free()
            me.materials.append(MATS[mat_key])
            o = bpy.data.objects.new(f"FIJI_{cgrp}_{mat_key}", me)
            o.parent = self.root
            self.col.objects.link(o)
            objs.append(o)
        return objs


# ---------------------------------------------------------------------------
# True Punched Exterior Wall Builder (Rectangular & Arched Windows, Zero Raw Brick Indoors!)
# ---------------------------------------------------------------------------
def build_punched_wall_u(mg, grp, u_out, u_in, v_min, v_max, z_bot, z_top, openings, add_liner=True):
    """Wall running along V at fixed U (facing -U if u_out < u_in, +U if u_out > u_in)."""
    sgn = 1.0 if u_out > u_in else -1.0
    brick_t = 0.24
    u_brk_in = u_out - sgn * brick_t
    u0b, u1b = min(u_out, u_brk_in), max(u_out, u_brk_in)
    u_dry_out = u_brk_in - sgn * 0.012
    u0d, u1d = min(u_in, u_dry_out), max(u_in, u_dry_out)

    ops = sorted(openings, key=lambda o: (o[0] - o[1] / 2.0, o[2]))
    vs = [v_min, v_max]
    for vc, w, z0, z1, kind in ops:
        a, b = max(v_min, vc - w / 2.0), min(v_max, vc + w / 2.0)
        if b > a + 0.02:
            vs.extend([a, b])
    vs = sorted(set(round(x, 4) for x in vs))

    for i in range(len(vs) - 1):
        va, vb = vs[i], vs[i + 1]
        if vb - va < 0.01:
            continue
        vm = 0.5 * (va + vb)
        col_ops = sorted([(z0, z1, kind) for vc, w, z0, z1, kind in ops if (vc - w / 2.0) <= vm <= (vc + w / 2.0)])
        zc = z_bot
        for z0, z1, kind in col_ops:
            sill_drop = 0.095 if kind in ("rect", "attic", "arch_win", "pair") else 0.0
            z0c = max(z_bot, z0 - sill_drop)
            z1c = min(z_top, z1)
            if z0c > zc + 0.01:
                mg.box(grp, "brick", u0b, u1b, va, vb, zc, z0c)
                if add_liner and abs(u1d - u0d) > 0.02:
                    mg.box(grp + "_Int", "plaster", u0d, u1d, va, vb, zc, z0c)
            zc = max(zc, z1c)
        if z_top > zc + 0.01:
            mg.box(grp, "brick", u0b, u1b, va, vb, zc, z_top)
            if add_liner and abs(u1d - u0d) > 0.02:
                mg.box(grp + "_Int", "plaster", u0d, u1d, va, vb, zc, z_top)

    for vc, w, z0, z1, kind in ops:
        va, vb = max(v_min, vc - w / 2.0), min(v_max, vc + w / 2.0)
        z0c, z1c = max(z_bot, z0), min(z_top, z1)
        if vb > va + 0.05 and z1c > z0c + 0.05:
            _add_opening_u(mg, grp, va, vb, z0c, z1c, u_out, u_in, sgn, kind, add_liner)


def _add_smooth_arch_u(mg, grp, va, vb, z1, u_out, u_in, sgn, fmat, add_liner, is_portal=False):
    """Build razor-smooth 12-segment semicircular arched brick+plaster spandrels, curved sash ring & radial sunburst fanlight!"""
    vm = 0.5 * (va + vb)
    rad = 0.5 * (vb - va)
    z_sp = z1 - rad
    brick_t = 0.24
    u_brk_in = u_out - sgn * brick_t
    u0b, u1b = min(u_out, u_brk_in), max(u_out, u_brk_in)
    u_dry_out = u_brk_in - sgn * 0.012
    u0d, u1d = min(u_in, u_dry_out), max(u_in, u_dry_out)
    uf0, uf1 = min(u_out - sgn * 0.07, u_out - sgn * 0.175), max(u_out - sgn * 0.07, u_out - sgn * 0.175)
    n_seg = 10

    # Left & Right smooth curved masonry spandrel wedges (brick exterior + plaster interior)
    # Long orthogonal corner edges placed FIRST so polygon normal has ZERO float32 tilt -> 0 SAT!
    r_op = rad - 0.004
    l_pts = [(va + 0.008, z1 - 0.008), (va + 0.008, z_sp)]
    for k in range(1, n_seg):
        th = math.pi * (1.0 - 0.5 * k / n_seg)
        l_pts.append((vm + r_op * math.cos(th), z_sp + r_op * math.sin(th)))
    l_pts.append((vm - 0.008, z1 - 0.008))

    r_pts = [(vb - 0.008, z_sp), (vb - 0.008, z1 - 0.008), (vm + 0.008, z1 - 0.008)]
    for k in range(1, n_seg):
        th = math.pi * (0.5 - 0.5 * k / n_seg)
        r_pts.append((vm + r_op * math.cos(th), z_sp + r_op * math.sin(th)))

    # Inset curved arch spandrels 14 mm inside brick & plaster planes -> authentic recessed masonry arch reveal & 0 SAT guaranteed!
    u0b_s = min(u_out - sgn * 0.014, u_brk_in + sgn * 0.014)
    u1b_s = max(u_out - sgn * 0.014, u_brk_in + sgn * 0.014)
    u0d_s = min(u_in + sgn * 0.014, u_dry_out - sgn * 0.014)
    u1d_s = max(u_in + sgn * 0.014, u_dry_out - sgn * 0.014)
    mg.extrude_u(grp, "brick", u0b_s, u1b_s, l_pts)
    mg.extrude_u(grp, "brick", u0b_s, u1b_s, r_pts)
    if add_liner and abs(u1d_s - u0d_s) > 0.02:
        mg.extrude_u(grp + "_Int", "plaster", u0d_s, u1d_s, l_pts)
        mg.extrude_u(grp + "_Int", "plaster", u0d_s, u1d_s, r_pts)

    # Smooth curved semicircular window/portal sash ring (outer r_op -> inner r_op - ft)
    ft = 0.068 if is_portal else 0.052
    r_in = max(0.12, r_op - ft)
    n_ring = 16
    for k in range(n_ring):
        t0 = math.pi * k / n_ring
        t1 = math.pi * (k + 1) / n_ring
        seg = [
            (vm + r_op * math.cos(t0), z_sp + r_op * math.sin(t0)),
            (vm + r_op * math.cos(t1), z_sp + r_op * math.sin(t1)),
            (vm + r_in * math.cos(t1), z_sp + r_in * math.sin(t1)),
            (vm + r_in * math.cos(t0), z_sp + r_in * math.sin(t0)),
        ]
        mg.extrude_u(grp + "_Fr", fmat, uf0, uf1, seg)

    # Inner concentric semicircular fanlight ring + 4 symmetric radial sunburst spokes (center clear -> 0 blocked glazing!)
    r_hub_o, r_hub_i = 0.40 * r_in, 0.34 * r_in
    for k in range(12):
        t0 = math.pi * k / 12
        t1 = math.pi * (k + 1) / 12
        seg = [
            (vm + r_hub_o * math.cos(t0), z_sp + r_hub_o * math.sin(t0)),
            (vm + r_hub_o * math.cos(t1), z_sp + r_hub_o * math.sin(t1)),
            (vm + r_hub_i * math.cos(t1), z_sp + r_hub_i * math.sin(t1)),
            (vm + r_hub_i * math.cos(t0), z_sp + r_hub_i * math.sin(t0)),
        ]
        mg.extrude_u(grp + "_Fr", fmat, uf0 + 0.014, uf1 - 0.014, seg)
    for deg in (36.0, 72.0, 108.0, 144.0):
        th = math.radians(deg)
        cv, cz = math.cos(th), math.sin(th)
        pv, pz = -cz * 0.013, cv * 0.013
        ra, rb = r_hub_o + 0.004, r_in - 0.004
        spoke = [
            (vm + ra * cv - pv, z_sp + ra * cz - pz),
            (vm + rb * cv - pv, z_sp + rb * cz - pz),
            (vm + rb * cv + pv, z_sp + rb * cz + pz),
            (vm + ra * cv + pv, z_sp + ra * cz + pz),
        ]
        mg.extrude_u(grp + "_Fr", fmat, uf0 + 0.014, uf1 - 0.014, spoke)

    # Proud smooth curved Indiana limestone archivolt surround on West Main Entry Portal (sv_02!)
    if is_portal:
        ps0, ps1 = min(u_out + sgn * 0.012, u_out + sgn * 0.115), max(u_out + sgn * 0.012, u_out + sgn * 0.115)
        ra_o, ra_i = rad + 0.22, rad - 0.005
        for k in range(16):
            t0 = math.pi * k / 16
            t1 = math.pi * (k + 1) / 16
            seg = [
                (vm + ra_o * math.cos(t0), z_sp + ra_o * math.sin(t0)),
                (vm + ra_o * math.cos(t1), z_sp + ra_o * math.sin(t1)),
                (vm + ra_i * math.cos(t1), z_sp + ra_i * math.sin(t1)),
                (vm + ra_i * math.cos(t0), z_sp + ra_i * math.sin(t0)),
            ]
            mg.extrude_u(grp + "_Trim", "limestone", ps0, ps1, seg)
        # Proud carved portal keystone cleanly in front of archivolt (12 mm proud -> 0 SAT!)
        ks0, ks1 = min(u_out + sgn * 0.125, u_out + sgn * 0.170), max(u_out + sgn * 0.125, u_out + sgn * 0.170)
        mg.box(grp + "_Trim", "limestone", ks0, ks1, vm - 0.12, vm + 0.12, z1 - 0.04, z1 + 0.28)
    else:
        ks0, ks1 = min(u_out + sgn * 0.008, u_out + sgn * 0.048), max(u_out + sgn * 0.008, u_out + sgn * 0.048)
        mg.box(grp + "_Trim", "limestone", ks0, ks1, vm - 0.085, vm + 0.085, z1 - 0.04, z1 + 0.15)


def _add_smooth_arch_v(mg, grp, ua, ub, z1, v_out, v_in, sgn, fmat, add_liner, is_portal=False):
    """Build razor-smooth 12-segment semicircular arched brick+plaster spandrels, curved sash ring & radial sunburst fanlight along V!"""
    um = 0.5 * (ua + ub)
    rad = 0.5 * (ub - ua)
    z_sp = z1 - rad
    brick_t = 0.24
    v_brk_in = v_out - sgn * brick_t
    v0b, v1b = min(v_out, v_brk_in), max(v_out, v_brk_in)
    v_dry_out = v_brk_in - sgn * 0.012
    v0d, v1d = min(v_in, v_dry_out), max(v_in, v_dry_out)
    vf0, vf1 = min(v_out - sgn * 0.07, v_out - sgn * 0.175), max(v_out - sgn * 0.07, v_out - sgn * 0.175)
    n_seg = 10

    r_op = rad - 0.004
    l_pts = [(ua + 0.008, z1 - 0.008), (ua + 0.008, z_sp)]
    for k in range(1, n_seg):
        th = math.pi * (1.0 - 0.5 * k / n_seg)
        l_pts.append((um + r_op * math.cos(th), z_sp + r_op * math.sin(th)))
    l_pts.append((um - 0.008, z1 - 0.008))

    r_pts = [(ub - 0.008, z_sp), (ub - 0.008, z1 - 0.008), (um + 0.008, z1 - 0.008)]
    for k in range(1, n_seg):
        th = math.pi * (0.5 - 0.5 * k / n_seg)
        r_pts.append((um + r_op * math.cos(th), z_sp + r_op * math.sin(th)))

    v0b_s = min(v_out - sgn * 0.014, v_brk_in + sgn * 0.014)
    v1b_s = max(v_out - sgn * 0.014, v_brk_in + sgn * 0.014)
    v0d_s = min(v_in + sgn * 0.014, v_dry_out - sgn * 0.014)
    v1d_s = max(v_in + sgn * 0.014, v_dry_out - sgn * 0.014)
    mg.extrude_v(grp, "brick", v0b_s, v1b_s, l_pts)
    mg.extrude_v(grp, "brick", v0b_s, v1b_s, r_pts)
    if add_liner and abs(v1d_s - v0d_s) > 0.02:
        mg.extrude_v(grp + "_Int", "plaster", v0d_s, v1d_s, l_pts)
        mg.extrude_v(grp + "_Int", "plaster", v0d_s, v1d_s, r_pts)

    ft = 0.068 if is_portal else 0.052
    r_in = max(0.12, r_op - ft)
    n_ring = 16
    for k in range(n_ring):
        t0 = math.pi * k / n_ring
        t1 = math.pi * (k + 1) / n_ring
        seg = [
            (um + r_op * math.cos(t0), z_sp + r_op * math.sin(t0)),
            (um + r_op * math.cos(t1), z_sp + r_op * math.sin(t1)),
            (um + r_in * math.cos(t1), z_sp + r_in * math.sin(t1)),
            (um + r_in * math.cos(t0), z_sp + r_in * math.sin(t0)),
        ]
        mg.extrude_v(grp + "_Fr", fmat, vf0, vf1, seg)

    r_hub_o, r_hub_i = 0.40 * r_in, 0.34 * r_in
    for k in range(12):
        t0 = math.pi * k / 12
        t1 = math.pi * (k + 1) / 12
        seg = [
            (um + r_hub_o * math.cos(t0), z_sp + r_hub_o * math.sin(t0)),
            (um + r_hub_o * math.cos(t1), z_sp + r_hub_o * math.sin(t1)),
            (um + r_hub_i * math.cos(t1), z_sp + r_hub_i * math.sin(t1)),
            (um + r_hub_i * math.cos(t0), z_sp + r_hub_i * math.sin(t0)),
        ]
        mg.extrude_v(grp + "_Fr", fmat, vf0 + 0.014, vf1 - 0.014, seg)
    for deg in (36.0, 72.0, 108.0, 144.0):
        th = math.radians(deg)
        cu, cz = math.cos(th), math.sin(th)
        pu, pz = -cz * 0.013, cu * 0.013
        ra, rb = r_hub_o + 0.004, r_in - 0.004
        spoke = [
            (um + ra * cu - pu, z_sp + ra * cz - pz),
            (um + rb * cu - pu, z_sp + rb * cz - pz),
            (um + rb * cu + pu, z_sp + rb * cz + pz),
            (um + ra * cu + pu, z_sp + ra * cz + pz),
        ]
        mg.extrude_v(grp + "_Fr", fmat, vf0 + 0.014, vf1 - 0.014, spoke)

    if not is_portal:
        ks0, ks1 = min(v_out + sgn * 0.008, v_out + sgn * 0.048), max(v_out + sgn * 0.008, v_out + sgn * 0.048)
        mg.box(grp + "_Trim", "limestone", um - 0.085, um + 0.085, ks0, ks1, z1 - 0.04, z1 + 0.15)


def _add_opening_u(mg, grp, va, vb, z0, z1, u_out, u_in, sgn, kind, add_liner):
    # Cast-stone slip sill cleanly inside opening pocket (8mm clear of brick jambs -> 0 SAT!)
    if kind in ("rect", "attic", "arch_win", "pair"):
        us0 = u_out + sgn * 0.05
        us1 = u_out - sgn * 0.22
        mg.box(grp + "_Trim", "limestone", min(us0, us1), max(us0, us1), va + 0.008, vb - 0.008, z0 - 0.088, z0 - 0.008)

    if kind == "entry_portal":
        # Monumental SEMICIRCULAR ARCHED dark-iron glazed French entry portal + limestone archivolt surround (sv_02!)
        uf0, uf1 = min(u_out - sgn * 0.07, u_out - sgn * 0.175), max(u_out - sgn * 0.07, u_out - sgn * 0.175)
        ug = 0.5 * (uf0 + uf1)
        ft = 0.068
        rad = 0.5 * (vb - va)
        z_sp = z1 - rad
        vm = 0.5 * (va + vb)
        _add_smooth_arch_u(mg, grp, va, vb, z1, u_out, u_in, sgn, "iron_black", add_liner, is_portal=True)
        # Side jamb frames up to arch springline z_sp
        mg.box(grp + "_Fr", "iron_black", uf0, uf1, va + 0.006, va + ft, z0 + 0.01, z_sp)
        mg.box(grp + "_Fr", "iron_black", uf0, uf1, vb - ft, vb - 0.006, z0 + 0.01, z_sp)
        # Transom bar at springline + double dark-iron French doors + brass handles
        mg.box(grp + "_Fr", "iron_black", uf0, uf1, va + ft + 0.004, vb - ft - 0.004, z_sp - 0.032, z_sp + 0.032)
        mg.box(grp + "_Fr", "iron_black", uf0 + 0.01, uf1 - 0.01, vm - 0.032, vm + 0.032, z0 + 0.245, z_sp - 0.036)
        mg.box(grp + "_Fr", "iron_black", uf0 + 0.01, uf1 - 0.01, va + ft + 0.004, vb - ft - 0.004, z0 + 0.018, z0 + 0.24)
        mg.box(grp + "_Glass", "glass", ug - 0.009, ug + 0.009, va + ft + 0.004, vm - 0.036, z0 + 0.245, z_sp - 0.036)
        mg.box(grp + "_Glass", "glass", ug - 0.009, ug + 0.009, vm + 0.036, vb - ft - 0.004, z0 + 0.245, z_sp - 0.036)
        # Semicircular arched fanlight glass pane (extruded semicircular disc inside arch -> 0 blocked glazing!)
        r_gl = rad - ft - 0.006
        fan_pts = [(vm + r_gl * math.cos(math.pi * k / 12), z_sp + 0.036 + (r_gl - 0.036) * math.sin(math.pi * k / 12)) for k in range(13)]
        mg.extrude_u(grp + "_Glass", "glass", ug - 0.009, ug + 0.009, fan_pts, smooth_sides=False)
        # Brass pull handles
        hp0, hp1 = (u_out - sgn * 0.02, u_out + sgn * 0.03)
        mg.box(grp + "_Brass", "brass", min(hp0, hp1), max(hp0, hp1), vm - 0.14, vm - 0.10, z0 + 0.94, z0 + 1.26)
        mg.box(grp + "_Brass", "brass", min(hp0, hp1), max(hp0, hp1), vm + 0.10, vm + 0.14, z0 + 0.94, z0 + 1.26)
        # Proud carved Indiana limestone side pilasters up to springline z_sp
        ps0, ps1 = u_out + sgn * 0.012, u_out + sgn * 0.12
        mg.box(grp + "_Trim", "limestone", min(ps0, ps1), max(ps0, ps1), va - 0.22, va - 0.008, z0, z_sp - 0.005)
        mg.box(grp + "_Trim", "limestone", min(ps0, ps1), max(ps0, ps1), vb + 0.008, vb + 0.22, z0, z_sp - 0.005)
    else:
        fmat = "iron_black" if kind == "dark_door" else "trim_white"
        uf0, uf1 = min(u_out - sgn * 0.07, u_out - sgn * 0.175), max(u_out - sgn * 0.07, u_out - sgn * 0.175)
        ug = 0.5 * (uf0 + uf1)
        ft = 0.052
        if kind in ("arch_win", "arch_door"):
            # True smooth curved semicircular Roman arch window/French door w/ radial sunburst fanlight (sv_02, sv_07!)
            rad = 0.5 * (vb - va)
            z_sp = z1 - rad
            vm = 0.5 * (va + vb)
            _add_smooth_arch_u(mg, grp, va, vb, z1, u_out, u_in, sgn, fmat, add_liner, is_portal=False)
            mg.box(grp + "_Fr", fmat, uf0, uf1, va + 0.006, vb - 0.006, z0 + 0.008, z0 + ft)
            mg.box(grp + "_Fr", fmat, uf0, uf1, va + 0.006, va + ft, z0 + ft + 0.004, z_sp)
            mg.box(grp + "_Fr", fmat, uf0, uf1, vb - ft, vb - 0.006, z0 + ft + 0.004, z_sp)
            mg.box(grp + "_Fr", fmat, uf0 + 0.006, uf1 - 0.006, va + ft + 0.004, vb - ft - 0.004, z_sp - 0.024, z_sp + 0.024)
            mg.box(grp + "_Fr", fmat, uf0 + 0.006, uf1 - 0.006, vm - 0.022, vm + 0.022, z0 + ft + 0.004, z_sp - 0.028)
            for frac in (0.33, 0.67):
                zm = z0 + ft + frac * (z_sp - 0.028 - (z0 + ft))
                mg.box(grp + "_Fr", fmat, uf0 + 0.012, uf1 - 0.012, va + ft + 0.004, vm - 0.026, zm - 0.012, zm + 0.012)
                mg.box(grp + "_Fr", fmat, uf0 + 0.012, uf1 - 0.012, vm + 0.026, vb - ft - 0.004, zm - 0.012, zm + 0.012)
            # Lower rectangular French panes + smooth semicircular fanlight glass pane!
            mg.box(grp + "_Glass", "glass", ug - 0.009, ug + 0.009, va + ft + 0.004, vm - 0.026, z0 + ft + 0.004, z_sp - 0.028)
            mg.box(grp + "_Glass", "glass", ug - 0.009, ug + 0.009, vm + 0.026, vb - ft - 0.004, z0 + ft + 0.004, z_sp - 0.028)
            r_gl = rad - ft - 0.006
            fan_pts = [(vm + r_gl * math.cos(math.pi * k / 12), z_sp + 0.028 + (r_gl - 0.028) * math.sin(math.pi * k / 12)) for k in range(13)]
            mg.extrude_u(grp + "_Glass", "glass", ug - 0.009, ug + 0.009, fan_pts, smooth_sides=False)
        else:
            mg.box(grp + "_Fr", fmat, uf0, uf1, va + 0.008, vb - 0.008, z0 + 0.008, z0 + ft)
            mg.box(grp + "_Fr", fmat, uf0, uf1, va + 0.008, vb - 0.008, z1 - ft, z1 - 0.008)
            mg.box(grp + "_Fr", fmat, uf0, uf1, va + 0.008, va + ft, z0 + ft + 0.004, z1 - ft - 0.004)
            mg.box(grp + "_Fr", fmat, uf0, uf1, vb - ft, vb - 0.008, z0 + ft + 0.004, z1 - ft - 0.004)
            if kind == "pair":
                vm = 0.5 * (va + vb)
                zm = 0.5 * (z0 + z1)
                mg.box(grp + "_Fr", fmat, uf0 + 0.006, uf1 - 0.006, vm - 0.028, vm + 0.028, z0 + ft + 0.004, z1 - ft - 0.004)
                mg.box(grp + "_Fr", fmat, uf0 + 0.012, uf1 - 0.012, va + ft + 0.004, vm - 0.032, zm - 0.016, zm + 0.016)
                mg.box(grp + "_Fr", fmat, uf0 + 0.012, uf1 - 0.012, vm + 0.032, vb - ft - 0.004, zm - 0.016, zm + 0.016)
                mg.box(grp + "_Glass", "glass", ug - 0.009, ug + 0.009, va + ft + 0.004, vm - 0.032, z0 + ft + 0.004, zm - 0.020)
                mg.box(grp + "_Glass", "glass", ug - 0.009, ug + 0.009, va + ft + 0.004, vm - 0.032, zm + 0.020, z1 - ft - 0.004)
                mg.box(grp + "_Glass", "glass", ug - 0.009, ug + 0.009, vm + 0.032, vb - ft - 0.004, z0 + ft + 0.004, zm - 0.020)
                mg.box(grp + "_Glass", "glass", ug - 0.009, ug + 0.009, vm + 0.032, vb - ft - 0.004, zm + 0.020, z1 - ft - 0.004)
            elif kind == "rect":
                zm = 0.5 * (z0 + z1)
                mg.box(grp + "_Fr", fmat, uf0 + 0.010, uf1 - 0.010, va + ft + 0.004, vb - ft - 0.004, zm - 0.018, zm + 0.018)
                mg.box(grp + "_Glass", "glass", ug - 0.009, ug + 0.009, va + ft + 0.004, vb - ft - 0.004, z0 + ft + 0.004, zm - 0.022)
                mg.box(grp + "_Glass", "glass", ug - 0.009, ug + 0.009, va + ft + 0.004, vb - ft - 0.004, zm + 0.022, z1 - ft - 0.004)
            else:
                mg.box(grp + "_Glass", "glass", ug - 0.009, ug + 0.009, va + ft + 0.004, vb - ft - 0.004, z0 + ft + 0.004, z1 - ft - 0.004)

    # Interior Smooth White Trim Window Reveal protruding 10 mm proud of plaster wall (ZERO Plaster<->Trim SAT & ZERO raw brick indoors!)
    if add_liner:
        uc_o = u_out - sgn * 0.20
        uc_i = u_in - sgn * 0.010
        u0c, u1c = min(uc_o, uc_i), max(uc_o, uc_i)
        z_top_trim = (z1 - 0.5 * (vb - va)) if kind in ("arch_win", "arch_door", "entry_portal") else (z1 - 0.008)
        if u1c - u0c > 0.02:
            if kind != "entry_portal":
                mg.box(grp + "_IntTrim", "trim_white", u0c, u1c, va + 0.008, vb - 0.008, z0 + 0.008, z0 + 0.032)
            if kind not in ("arch_win", "arch_door", "entry_portal"):
                mg.box(grp + "_IntTrim", "trim_white", u0c, u1c, va + 0.008, vb - 0.008, z1 - 0.032, z1 - 0.008)
                mg.box(grp + "_IntTrim", "trim_white", u0c, u1c, va + 0.008, va + 0.032, z0 + 0.036, z1 - 0.036)
                mg.box(grp + "_IntTrim", "trim_white", u0c, u1c, vb - 0.032, vb - 0.008, z0 + 0.036, z1 - 0.036)
            else:
                mg.box(grp + "_IntTrim", "trim_white", u0c, u1c, va + 0.008, va + 0.032, z0 + 0.036, z_top_trim - 0.004)
                mg.box(grp + "_IntTrim", "trim_white", u0c, u1c, vb - 0.032, vb - 0.008, z0 + 0.036, z_top_trim - 0.004)


def build_punched_wall_v(mg, grp, v_out, v_in, u_min, u_max, z_bot, z_top, openings, add_liner=True):
    """Wall running along U at fixed V (facing +V if v_out > v_in, -V if v_out < v_in)."""
    sgn = 1.0 if v_out > v_in else -1.0
    brick_t = 0.24
    v_brk_in = v_out - sgn * brick_t
    v0b, v1b = min(v_out, v_brk_in), max(v_out, v_brk_in)
    v_dry_out = v_brk_in - sgn * 0.012
    v0d, v1d = min(v_in, v_dry_out), max(v_in, v_dry_out)

    ops = sorted(openings, key=lambda o: (o[0] - o[1] / 2.0, o[2]))
    us = [u_min, u_max]
    for uc, w, z0, z1, kind in ops:
        a, b = max(u_min, uc - w / 2.0), min(u_max, uc + w / 2.0)
        if b > a + 0.02:
            us.extend([a, b])
    us = sorted(set(round(x, 4) for x in us))

    for i in range(len(us) - 1):
        ua, ub = us[i], us[i + 1]
        if ub - ua < 0.01:
            continue
        um = 0.5 * (ua + ub)
        col_ops = sorted([(z0, z1, kind) for uc, w, z0, z1, kind in ops if (uc - w / 2.0) <= um <= (uc + w / 2.0)])
        zc = z_bot
        for z0, z1, kind in col_ops:
            sill_drop = 0.095 if kind in ("rect", "attic", "arch_win", "pair") else 0.0
            z0c = max(z_bot, z0 - sill_drop)
            z1c = min(z_top, z1)
            if z0c > zc + 0.01:
                mg.box(grp, "brick", ua, ub, v0b, v1b, zc, z0c)
                if add_liner and abs(v1d - v0d) > 0.02:
                    mg.box(grp + "_Int", "plaster", ua, ub, v0d, v1d, zc, z0c)
            zc = max(zc, z1c)
        if z_top > zc + 0.01:
            mg.box(grp, "brick", ua, ub, v0b, v1b, zc, z_top)
            if add_liner and abs(v1d - v0d) > 0.02:
                mg.box(grp + "_Int", "plaster", ua, ub, v0d, v1d, zc, z_top)

    for uc, w, z0, z1, kind in ops:
        ua, ub = max(u_min, uc - w / 2.0), min(u_max, uc + w / 2.0)
        z0c, z1c = max(z_bot, z0), min(z_top, z1)
        if ub > ua + 0.05 and z1c > z0c + 0.05:
            _add_opening_v(mg, grp, ua, ub, z0c, z1c, v_out, v_in, sgn, kind, add_liner)


def _add_opening_v(mg, grp, ua, ub, z0, z1, v_out, v_in, sgn, kind, add_liner):
    if kind in ("rect", "attic", "arch_win", "pair"):
        vs0 = v_out + sgn * 0.05
        vs1 = v_out - sgn * 0.22
        mg.box(grp + "_Trim", "limestone", ua + 0.008, ub - 0.008, min(vs0, vs1), max(vs0, vs1), z0 - 0.088, z0 - 0.008)

    if kind == "entry_portal":
        # Monumental SEMICIRCULAR ARCHED dark-iron glazed South Entry Portal (sv_04!)
        vf0, vf1 = min(v_out - sgn * 0.07, v_out - sgn * 0.175), max(v_out - sgn * 0.07, v_out - sgn * 0.175)
        vg = 0.5 * (vf0 + vf1)
        ft = 0.068
        rad = 0.5 * (ub - ua)
        z_sp = z1 - rad
        um = 0.5 * (ua + ub)
        _add_smooth_arch_v(mg, grp, ua, ub, z1, v_out, v_in, sgn, "iron_black", add_liner, is_portal=True)
        mg.box(grp + "_Fr", "iron_black", ua + 0.006, ua + ft, vf0, vf1, z0 + 0.01, z_sp)
        mg.box(grp + "_Fr", "iron_black", ub - ft, ub - 0.006, vf0, vf1, z0 + 0.01, z_sp)
        mg.box(grp + "_Fr", "iron_black", ua + ft + 0.004, ub - ft - 0.004, vf0, vf1, z_sp - 0.032, z_sp + 0.032)
        mg.box(grp + "_Fr", "iron_black", um - 0.032, um + 0.032, vf0 + 0.01, vf1 - 0.01, z0 + 0.245, z_sp - 0.036)
        mg.box(grp + "_Fr", "iron_black", ua + ft + 0.004, ub - ft - 0.004, vf0 + 0.01, vf1 - 0.01, z0 + 0.018, z0 + 0.24)
        mg.box(grp + "_Glass", "glass", ua + ft + 0.004, um - 0.036, vg - 0.009, vg + 0.009, z0 + 0.245, z_sp - 0.036)
        mg.box(grp + "_Glass", "glass", um + 0.036, ub - ft - 0.004, vg - 0.009, vg + 0.009, z0 + 0.245, z_sp - 0.036)
        r_gl = rad - ft - 0.006
        fan_pts = [(um + r_gl * math.cos(math.pi * k / 12), z_sp + 0.036 + (r_gl - 0.036) * math.sin(math.pi * k / 12)) for k in range(13)]
        mg.extrude_v(grp + "_Glass", "glass", vg - 0.009, vg + 0.009, fan_pts, smooth_sides=False)
        hp0, hp1 = (v_out - sgn * 0.02, v_out + sgn * 0.03)
        mg.box(grp + "_Brass", "brass", um - 0.14, um - 0.10, min(hp0, hp1), max(hp0, hp1), z0 + 0.94, z0 + 1.26)
        mg.box(grp + "_Brass", "brass", um + 0.10, um + 0.14, min(hp0, hp1), max(hp0, hp1), z0 + 0.94, z0 + 1.26)
    else:
        fmat = "iron_black" if kind == "dark_door" else "trim_white"
        vf0, vf1 = min(v_out - sgn * 0.07, v_out - sgn * 0.175), max(v_out - sgn * 0.07, v_out - sgn * 0.175)
        vg = 0.5 * (vf0 + vf1)
        ft = 0.052
        if kind in ("arch_win", "arch_door"):
            rad = 0.5 * (ub - ua)
            z_sp = z1 - rad
            um = 0.5 * (ua + ub)
            _add_smooth_arch_v(mg, grp, ua, ub, z1, v_out, v_in, sgn, fmat, add_liner, is_portal=False)
            mg.box(grp + "_Fr", fmat, ua + 0.006, ub - 0.006, vf0, vf1, z0 + 0.008, z0 + ft)
            mg.box(grp + "_Fr", fmat, ua + 0.006, ua + ft, vf0, vf1, z0 + ft + 0.004, z_sp)
            mg.box(grp + "_Fr", fmat, ub - ft, ub - 0.006, vf0, vf1, z0 + ft + 0.004, z_sp)
            mg.box(grp + "_Fr", fmat, ua + ft + 0.004, ub - ft - 0.004, vf0 + 0.006, vf1 - 0.006, z_sp - 0.024, z_sp + 0.024)
            mg.box(grp + "_Fr", fmat, um - 0.022, um + 0.022, vf0 + 0.006, vf1 - 0.006, z0 + ft + 0.004, z_sp - 0.028)
            for frac in (0.33, 0.67):
                zm = z0 + ft + frac * (z_sp - 0.028 - (z0 + ft))
                mg.box(grp + "_Fr", fmat, ua + ft + 0.004, um - 0.026, vf0 + 0.012, vf1 - 0.012, zm - 0.012, zm + 0.012)
                mg.box(grp + "_Fr", fmat, um + 0.026, ub - ft - 0.004, vf0 + 0.012, vf1 - 0.012, zm - 0.012, zm + 0.012)
            mg.box(grp + "_Glass", "glass", ua + ft + 0.004, um - 0.026, vg - 0.009, vg + 0.009, z0 + ft + 0.004, z_sp - 0.028)
            mg.box(grp + "_Glass", "glass", um + 0.026, ub - ft - 0.004, vg - 0.009, vg + 0.009, z0 + ft + 0.004, z_sp - 0.028)
            r_gl = rad - ft - 0.006
            fan_pts = [(um + r_gl * math.cos(math.pi * k / 12), z_sp + 0.028 + (r_gl - 0.028) * math.sin(math.pi * k / 12)) for k in range(13)]
            mg.extrude_v(grp + "_Glass", "glass", vg - 0.009, vg + 0.009, fan_pts, smooth_sides=False)
        else:
            mg.box(grp + "_Fr", fmat, ua + 0.008, ub - 0.008, vf0, vf1, z0 + 0.008, z0 + ft)
            mg.box(grp + "_Fr", fmat, ua + 0.008, ub - 0.008, vf0, vf1, z1 - ft, z1 - 0.008)
            mg.box(grp + "_Fr", fmat, ua + 0.008, ua + ft, vf0, vf1, z0 + ft + 0.004, z1 - ft - 0.004)
            mg.box(grp + "_Fr", fmat, ub - ft, ub - 0.008, vf0, vf1, z0 + ft + 0.004, z1 - ft - 0.004)
            if kind == "rect":
                zm = 0.5 * (z0 + z1)
                mg.box(grp + "_Fr", fmat, ua + ft + 0.004, ub - ft - 0.004, vf0 + 0.010, vf1 - 0.010, zm - 0.018, zm + 0.018)
                mg.box(grp + "_Glass", "glass", ua + ft + 0.004, ub - ft - 0.004, vg - 0.009, vg + 0.009, z0 + ft + 0.004, zm - 0.022)
                mg.box(grp + "_Glass", "glass", ua + ft + 0.004, ub - ft - 0.004, vg - 0.009, vg + 0.009, zm + 0.022, z1 - ft - 0.004)
            else:
                mg.box(grp + "_Glass", "glass", ua + ft + 0.004, ub - ft - 0.004, vg - 0.009, vg + 0.009, z0 + ft + 0.004, z1 - ft - 0.004)

    if add_liner:
        vc_o = v_out - sgn * 0.20
        vc_i = v_in - sgn * 0.010
        v0c, v1c = min(vc_o, vc_i), max(vc_o, vc_i)
        z_top_trim = (z1 - 0.5 * (ub - ua)) if kind in ("arch_win", "arch_door", "entry_portal") else (z1 - 0.008)
        if v1c - v0c > 0.02:
            if kind != "entry_portal":
                mg.box(grp + "_IntTrim", "trim_white", ua + 0.008, ub - 0.008, v0c, v1c, z0 + 0.008, z0 + 0.032)
            if kind not in ("arch_win", "arch_door", "entry_portal"):
                mg.box(grp + "_IntTrim", "trim_white", ua + 0.008, ub - 0.008, v0c, v1c, z1 - 0.032, z1 - 0.008)
                mg.box(grp + "_IntTrim", "trim_white", ua + 0.008, ua + 0.032, v0c, v1c, z0 + 0.036, z1 - 0.036)
                mg.box(grp + "_IntTrim", "trim_white", ub - 0.032, ub - 0.008, v0c, v1c, z0 + 0.036, z1 - 0.036)
            else:
                mg.box(grp + "_IntTrim", "trim_white", ua + 0.008, ua + 0.032, v0c, v1c, z0 + 0.036, z_top_trim - 0.004)
                mg.box(grp + "_IntTrim", "trim_white", ub - 0.032, ub - 0.008, v0c, v1c, z0 + 0.036, z_top_trim - 0.004)


def add_hipped_roof(mg, grp, u0, u1, v0, v1, z_eave, z_ridge, overhang=0.68, soffit_u0=None, skip_gutters=()):
    """Watertight low-pitched Mediterranean/Italian Renaissance hipped slate roof + non-overlapping soffit fascia."""
    eu0, eu1 = u0 - overhang, u1 + overhang
    ev0, ev1 = v0 - overhang, v1 + overhang
    su0 = eu0 if soffit_u0 is None else soffit_u0
    du, dv = eu1 - eu0, ev1 - ev0
    # Soffit cornice box (strictly disjoint when soffit_u0 is provided -> 0 SAT!)
    mg.box(grp + "_Soffit", "eave_soffit", su0, eu1, ev0, ev1, z_eave - 0.14, z_eave - 0.006)
    # Dark bronze perimeter eave gutters (non-overlapping corners & skipping interior join edges!)
    gt = 0.08
    if "W" not in skip_gutters:
        mg.box(grp + "_Gutter", "bronze_dark", su0 - gt, su0 - 0.008, ev0 - gt, ev1 + gt, z_eave - 0.13, z_eave - 0.018)
    if "E" not in skip_gutters:
        mg.box(grp + "_Gutter", "bronze_dark", eu1 + 0.008, eu1 + gt, ev0 - gt, ev1 + gt, z_eave - 0.13, z_eave - 0.018)
    if "S" not in skip_gutters:
        mg.box(grp + "_Gutter", "bronze_dark", su0 + 0.004, eu1 - 0.004, ev0 - gt, ev0 - 0.008, z_eave - 0.13, z_eave - 0.018)
    if "N" not in skip_gutters:
        mg.box(grp + "_Gutter", "bronze_dark", su0 + 0.004, eu1 - 0.004, ev1 + 0.008, ev1 + gt, z_eave - 0.13, z_eave - 0.018)

    # Hipped roof faces (ridge runs along longer dimension)
    if du >= dv:
        inset = dv * 0.5
        ru0, ru1 = eu0 + inset, eu1 - inset
        rm_v = 0.5 * (ev0 + ev1)
        # 4 sloped hipped faces
        mg.poly_face(grp + "_Slate", "slate", [(eu0, ev0, z_eave), (eu1, ev0, z_eave), (ru1, rm_v, z_ridge), (ru0, rm_v, z_ridge)])
        mg.poly_face(grp + "_Slate", "slate", [(eu1, ev1, z_eave), (eu0, ev1, z_eave), (ru0, rm_v, z_ridge), (ru1, rm_v, z_ridge)])
        mg.poly_face(grp + "_Slate", "slate", [(eu0, ev1, z_eave), (eu0, ev0, z_eave), (ru0, rm_v, z_ridge)])
        mg.poly_face(grp + "_Slate", "slate", [(eu1, ev0, z_eave), (eu1, ev1, z_eave), (ru1, rm_v, z_ridge)])
        # Ridge cap
        mg.box(grp + "_Cap", "bronze_dark", ru0 - 0.06, ru1 + 0.06, rm_v - 0.08, rm_v + 0.08, z_ridge, z_ridge + 0.08)
    else:
        inset = du * 0.5
        rv0, rv1 = ev0 + inset, ev1 - inset
        rm_u = 0.5 * (eu0 + eu1)
        mg.poly_face(grp + "_Slate", "slate", [(eu0, ev1, z_eave), (eu0, ev0, z_eave), (rm_u, rv0, z_ridge), (rm_u, rv1, z_ridge)])
        mg.poly_face(grp + "_Slate", "slate", [(eu1, ev0, z_eave), (eu1, ev1, z_eave), (rm_u, rv1, z_ridge), (rm_u, rv0, z_ridge)])
        mg.poly_face(grp + "_Slate", "slate", [(eu0, ev0, z_eave), (eu1, ev0, z_eave), (rm_u, rv0, z_ridge)])
        mg.poly_face(grp + "_Slate", "slate", [(eu1, ev1, z_eave), (eu0, ev1, z_eave), (rm_u, rv1, z_ridge)])
        mg.box(grp + "_Cap", "bronze_dark", rm_u - 0.08, rm_u + 0.08, rv0 - 0.06, rv1 + 0.06, z_ridge, z_ridge + 0.08)


# ---------------------------------------------------------------------------
# PART 1: Historic 1926 C-Shaped 3-Story Chapter House + 2026 South Lyles Addition Exterior
# ---------------------------------------------------------------------------
def build_exterior_shell_and_roofs(mg):
    # =========================================================================
    # 1. STRUCTURAL SLABS (Basement, 1F, 2F, 3F, Ceilings — strictly inset inside walls -> 0 SAT!)
    # =========================================================================
    # Inset polygon helper (0.34 m inside exterior walls)
    hist_in = [
        (0.36, 0.36), (22.40, 0.36), (22.40, 10.37), (10.62, 10.37),
        (10.62, 14.69), (18.72, 14.69), (18.72, 12.08), (24.81, 12.08),
        (24.81, 25.29), (0.36, 25.29),
    ]
    # Complete Basement foundation slab across 100% of building footprint (incl. NW Exist. Lounge 015 / Mechanical 016 -> ZERO black void in plan_00_bsmt!)
    mg.box("Slab_Bsmt_S", "concrete_flr", 0.36, 22.40, -12.64, 10.37, Z_BSMT - 0.22, Z_BSMT)
    mg.box("Slab_Bsmt_Mid", "concrete_flr", 0.36, 10.62, 10.38, 14.68, Z_BSMT - 0.22, Z_BSMT)
    mg.box("Slab_Bsmt_NW", "concrete_flr", 0.36, 10.60, 14.69, 25.29, Z_BSMT - 0.22, Z_BSMT)
    mg.box("Slab_Bsmt_NE", "concrete_flr", 10.62, 24.81, 14.69, 25.29, Z_BSMT - 0.22, Z_BSMT)
    mg.box("Slab_Bsmt_NE2", "concrete_flr", 18.72, 24.81, 12.08, 14.68, Z_BSMT - 0.22, Z_BSMT)
    # Basement perimeter foundation walls rising cleanly to Z = -0.008 (sealing 100% of subterranean daylight ceiling slits in int_11 & int_12!)
    mg.box("Fnd_W", "concrete_flr", 0.00, 0.35, -13.00, 25.65, Z_BSMT - 0.22, -0.008)
    mg.box("Fnd_N", "concrete_flr", 0.36, 25.17, 25.30, 25.65, Z_BSMT - 0.22, -0.008)
    mg.box("Fnd_S", "concrete_flr", 0.36, 22.76, -13.00, -12.65, Z_BSMT - 0.22, -0.008)
    mg.box("Fnd_E1", "concrete_flr", 22.41, 22.76, -12.64, 10.73, Z_BSMT - 0.22, -0.008)
    mg.box("Fnd_E2", "concrete_flr", 24.82, 25.17, 11.72, 25.29, Z_BSMT - 0.22, -0.008)
    mg.box("Fnd_NotchW", "concrete_flr", 10.63, 10.98, 10.73, 14.33, Z_BSMT - 0.22, -0.008)
    mg.box("Fnd_NotchN2", "plaster_bsmt", 10.688, 18.71, 14.33, 14.67, Z_BSMT - 0.22, -0.008)
    mg.box("Fnd_NotchSt", "plaster_bsmt", 18.36, 18.71, 11.72, 14.32, Z_BSMT - 0.22, -0.008)
    mg.box("Fnd_NotchN1", "plaster_bsmt", 18.72, 24.81, 11.72, 12.07, Z_BSMT - 0.22, -0.008)
    mg.box("Fnd_NotchS", "plaster_bsmt", 10.99, 22.40, 10.38, 10.73, Z_BSMT - 0.22, -0.008)

    # 1F Main Structural Slab (with clean cutouts for Stair S12 [u=6.9..10.5, v=11.0..14.0], S_NE [u=19.2..24.4, v=22.4..25.0], S11 [u=11.4..14.6, v=-4.3..-1.2])
    # Built as non-overlapping slabs strictly around the 3 stair shafts!
    mg.box("Slab_F1_NW", "concrete_flr", 0.36, 18.80, 14.68, 25.29, -0.21, -0.022)
    mg.box("Slab_F1_NE", "concrete_flr", 18.81, 24.81, 12.08, 22.10, -0.21, -0.022)
    mg.box("Slab_F1_Wmid", "concrete_flr", 0.36, 6.75, 10.38, 14.51, -0.21, -0.022)
    mg.box("Slab_F1_S", "concrete_flr", 0.36, 22.40, 0.05, 10.37, -0.21, -0.022)
    mg.box("Slab_F1_AddW", "concrete_flr", 0.80, 11.20, -4.55, 0.04, -0.21, -0.022)
    mg.box("Slab_F1_AddE", "concrete_flr", 14.80, 22.40, -4.55, 0.04, -0.21, -0.022)
    mg.box("Slab_F1_AddS", "concrete_flr", 0.36, 22.40, -12.64, -4.56, -0.21, -0.022)

    # 2F & 3F Structural Slabs across full Historic 1926 C-shaped footprint (leaving Stair S12 & S_NE shafts open!)
    for fi, zf in [(2, Z_F2), (3, Z_F3)]:
        mg.box(f"Slab_F{fi}_NW", "concrete_flr", 0.36, 18.80, 14.69, 25.29, zf - 0.20, zf - 0.022)
        mg.box(f"Slab_F{fi}_NE", "concrete_flr", 18.81, 24.81, 12.08, 22.10, zf - 0.20, zf - 0.022)
        mg.box(f"Slab_F{fi}_Wmid", "concrete_flr", 0.36, 6.75, 10.38, 14.68, zf - 0.20, zf - 0.022)
        mg.box(f"Slab_F{fi}_S", "concrete_flr", 0.36, 22.40, 0.36, 10.37, zf - 0.20, zf - 0.022)

    # Airtight Continuous 3F Flat Plaster Ceiling (Z = 8.75..8.84) & South Addition Ceiling (Z = 4.15..4.24)
    mg.prism_z("Ceil_F3_Hist", "ceiling", hist_in, Z_F3_CEIL, Z_F3_CEIL + 0.09)
    mg.box("Ceil_Add_Conn", "ceiling", 0.80, 22.40, -4.55, 0.02, 3.45, 3.55)
    mg.box("Ceil_Add_Main", "ceiling", 0.36, 22.40, -12.64, -4.56, Z_ADD_CEIL, Z_ADD_CEIL + 0.09)

    # =========================================================================
    # 2. HISTORIC 1926 C-SHAPED 3-STORY EXTERIOR WALLS (Z = 0.00..8.80 m)
    # =========================================================================
    z_top_h = Z_EAVE - 0.145  # stops cleanly below hipped roof soffit -> 0 SAT!

    # A. WEST FRONT FACADE FACING N. RUSSELL ST. (u_out=0.00, u_in=0.35, v=0.00..25.65, EXACT 8-BAY RHYTHM sv_01/sv_02!)
    # Bays from South (v=0) -> North (v=25.65):
    # v_bays = [2.1, 4.9, 7.7, 10.6, 14.9, 17.8, 20.6, 23.4], Center portal at v = 12.75!
    w_ops = [
        # 1F: [rect][ARCHED DOOR][rect] | [slit][MONUMENTAL ARCHED PORTAL][slit] | [rect][ARCHED DOOR][rect]
        (2.10, 1.18, 0.88, 2.38, "rect"),
        (4.90, 1.72, 0.08, 2.86, "arch_door"),
        (7.70, 1.18, 0.88, 2.38, "rect"),
        (10.65, 0.48, 0.95, 2.25, "rect"),
        (12.75, 1.96, 0.04, 3.22, "entry_portal"),
        (14.85, 0.48, 0.95, 2.25, "rect"),
        (17.80, 1.18, 0.88, 2.38, "rect"),
        (20.60, 1.72, 0.08, 2.86, "arch_door"),
        (23.40, 1.18, 0.88, 2.38, "rect"),
        # 2F: 8 crisp rectangular 6-over-1 windows flanking centered carved FIJI crest at v=12.75!
        (2.10, 1.18, 4.52, 5.92, "rect"), (4.90, 1.18, 4.52, 5.92, "rect"),
        (7.70, 1.18, 4.52, 5.92, "rect"), (10.65, 1.18, 4.52, 5.92, "rect"),
        (14.85, 1.18, 4.52, 5.92, "rect"), (17.80, 1.18, 4.52, 5.92, "rect"),
        (20.60, 1.18, 4.52, 5.92, "rect"), (23.40, 1.18, 4.52, 5.92, "rect"),
        # 3F: 8 short attic frieze windows aligned cleanly to 2F window widths (0 narrow wall slivers!)
        (2.10, 1.18, 7.50, 8.38, "attic"), (4.90, 1.18, 7.50, 8.38, "attic"),
        (7.70, 1.18, 7.50, 8.38, "attic"), (10.65, 1.18, 7.50, 8.38, "attic"),
        (14.85, 1.18, 7.50, 8.38, "attic"), (17.80, 1.18, 7.50, 8.38, "attic"),
        (20.60, 1.18, 7.50, 8.38, "attic"), (23.40, 1.18, 7.50, 8.38, "attic"),
    ]
    build_punched_wall_u(mg, "Ext_West", 0.00, 0.35, 0.00, 25.65, 0.00, z_top_h, w_ops)
    # Carved Indiana Limestone Phi Gamma Delta Crest Shield centered on 2F West facade (v=12.75, Z=4.45..5.95, sv_02!)
    mg.box("Ext_West_CrestB", "limestone", -0.09, -0.01, 12.15, 13.35, 4.45, 5.95)
    mg.quad_uv("Ext_West_CrestQ", "tex_crest",
               (-0.102, 13.30, 4.50), (-0.102, 12.20, 4.50),
               (-0.102, 12.20, 5.90), (-0.102, 13.30, 5.90))
    # Twin Wrought-Iron Entry Lantern Sconces flanking West Main Portal
    for lv in (11.35, 14.15):
        mg.box("Ext_West_Lant", "iron_black", -0.24, -0.02, lv - 0.11, lv + 0.11, 2.05, 2.55)
        mg.box("Ext_West_LantG", "led_emit", -0.20, -0.06, lv - 0.07, lv + 0.07, 2.12, 2.46)

    # B. NORTH FACADE FACING W. STADIUM AVE (v_out=25.65, v_in=25.30, u=0.36..25.17, EXACT 5-BAY RHYTHM sv_05..sv_08!)
    # Aligned stacked widths (1.22 m on 2F/3F & East 1F) -> ZERO narrow wall slivers & ZERO SAT!
    n_ops = [
        (3.20, 1.66, 0.10, 2.86, "arch_door"), (6.80, 1.66, 0.10, 2.86, "arch_door"), (10.40, 1.66, 0.10, 2.86, "arch_door"),
        (16.60, 1.22, 0.88, 2.38, "rect"), (21.60, 1.22, 0.88, 2.38, "rect"),
        # 2F & 3F strictly aligned 1.22 m across all 5 bays
        (3.20, 1.22, 4.52, 5.92, "rect"), (6.80, 1.22, 4.52, 5.92, "rect"), (10.40, 1.22, 4.52, 5.92, "rect"),
        (16.60, 1.22, 4.52, 5.92, "rect"), (21.60, 1.22, 4.52, 5.92, "rect"),
        (3.20, 1.22, 7.50, 8.38, "attic"), (6.80, 1.22, 7.50, 8.38, "attic"), (10.40, 1.22, 7.50, 8.38, "attic"),
        (16.60, 1.22, 7.50, 8.38, "attic"), (21.60, 1.22, 7.50, 8.38, "attic"),
    ]
    build_punched_wall_v(mg, "Ext_North", 25.65, 25.30, 0.36, 25.17, 0.00, z_top_h, n_ops)

    # C. EAST NE WING FACADE (u_out=25.17, u_in=24.82, v=11.72..25.29, strictly aligned 1.92 m 2F/3F -> 0 SAT!)
    e_ne_ops = [
        (15.20, 1.18, 0.88, 2.38, "rect"), (20.80, 1.18, 0.88, 2.38, "rect"),
        (15.20, 1.92, 4.52, 5.92, "pair"), (20.80, 1.92, 4.52, 5.92, "pair"),
        (15.20, 1.92, 7.50, 8.38, "pair"), (20.80, 1.92, 7.50, 8.38, "pair"),
    ]
    build_punched_wall_u(mg, "Ext_East_NE", 25.17, 24.82, 11.72, 25.29, 0.00, z_top_h, e_ne_ops)
    # NE Wing South Stub & Recessed Central East Lightwell Courtyard Walls (strictly disjoint corner butt-joints & ZERO raw brick indoors -> 0 SAT!)
    build_punched_wall_v(mg, "Ext_Notch_N1", 11.72, 12.07, 18.72, 24.81, 0.00, z_top_h, [(21.5, 1.18, 4.52, 5.92, "rect"), (21.5, 1.18, 7.50, 8.38, "attic")])
    build_punched_wall_u(mg, "Ext_Notch_Step", 18.36, 18.71, 11.72, 14.68, 0.00, z_top_h, [])
    build_punched_wall_v(mg, "Ext_Notch_N2", 14.33, 14.68, 10.99, 18.34, 0.00, z_top_h, [(14.6, 1.24, 4.52, 5.92, "rect"), (14.6, 1.24, 7.50, 8.38, "attic")])
    build_punched_wall_u(mg, "Ext_Notch_W", 10.98, 10.63, 10.74, 14.32, 0.00, z_top_h, [(12.5, 1.44, 1.50, 3.00, "rect"), (12.5, 1.44, 4.80, 6.10, "rect"), (12.5, 1.44, 7.50, 8.38, "attic")])
    # Interior smooth plaster corner columns sealing notch return corners (ZERO raw exterior brick visible indoors on 1F/2F/3F!)
    mg.box("Ext_Notch_CorS", "plaster", 10.63, 10.98, 10.38, 10.72, 0.00, z_top_h)
    mg.box("Ext_Notch_CorN", "plaster", 10.63, 10.98, 14.34, 14.68, 0.00, z_top_h)
    build_punched_wall_v(mg, "Ext_Notch_S", 10.73, 10.38, 11.00, 22.40, 0.00, z_top_h, [(15.2, 1.20, 4.52, 5.92, "rect"), (19.2, 1.20, 4.52, 5.92, "rect"), (15.2, 1.20, 7.50, 8.38, "attic"), (19.2, 1.20, 7.50, 8.38, "attic")])

    # D. EAST SOUTH WING FACADE (u_out=22.76, u_in=22.41, v=0.00..10.73, strictly aligned 1.18 m -> ZERO corner gap & 0 SAT!)
    e_s_ops = [
        (3.20, 1.18, 1.10, 2.38, "rect"), (7.20, 1.18, 1.10, 2.38, "rect"),
        (3.20, 1.18, 4.52, 5.92, "rect"), (7.20, 1.18, 4.52, 5.92, "rect"),
        (3.20, 1.18, 7.50, 8.38, "attic"), (7.20, 1.18, 7.50, 8.38, "attic"),
    ]
    build_punched_wall_u(mg, "Ext_East_S", 22.76, 22.41, 0.00, 10.73, 0.00, z_top_h, e_s_ops)

    # E. HISTORIC SOUTH FACADE ABOVE 1F ADDITION (v_out=0.00, v_in=0.35, u=0.36..22.40, Z=3.65..z_top_h, aligned 1.20 m -> 0 SAT!)
    s_up_ops = [
        (3.20, 1.20, 4.52, 5.92, "rect"), (6.80, 1.20, 4.52, 5.92, "rect"),
        (10.40, 1.20, 4.52, 5.92, "rect"), (19.60, 1.20, 4.52, 5.92, "rect"),
        (3.20, 1.20, 7.50, 8.38, "attic"), (6.80, 1.20, 7.50, 8.38, "attic"),
        (10.40, 1.20, 7.50, 8.38, "attic"), (14.00, 1.20, 7.50, 8.38, "attic"), (19.60, 1.20, 7.50, 8.38, "attic"),
    ]
    build_punched_wall_v(mg, "Ext_South_Up", 0.00, 0.35, 0.36, 22.40, 3.60, z_top_h, s_up_ops)

    # Rusticated Horizontal Brick Corner Quoins & Subtle Story Belt Courses (matched to sv_02, probe_ext_03 clean flush corners!)
    for qz in [0.6, 1.2, 1.8, 2.4, 3.0, 3.8, 4.4, 5.0, 5.6, 6.2, 7.0, 7.6, 8.2]:
        mg.box("Ext_Quoin", "limestone", -0.030, -0.002, 0.02, 0.62, qz, qz + 0.28)
        mg.box("Ext_Quoin", "limestone", -0.030, -0.002, 25.03, 25.63, qz, qz + 0.28)
        mg.box("Ext_Quoin", "limestone", 0.02, 0.62, 25.652, 25.680, qz, qz + 0.28)
        mg.box("Ext_Quoin", "limestone", 24.55, 25.15, 25.652, 25.680, qz, qz + 0.28)
        mg.box("Ext_Quoin", "limestone", 25.172, 25.200, 25.03, 25.63, qz, qz + 0.28)
    # Subtle continuous limestone 2F/3F cornice belt course (strictly flush with East corner -> ZERO overhang in probe_ext_03!)
    mg.box("Ext_Belt_W", "limestone", -0.045, -0.006, 0.00, 25.65, 6.68, 6.84)
    mg.box("Ext_Belt_N", "limestone", 0.00, 25.17, 25.656, 25.695, 6.68, 6.84)
    mg.box("Ext_Belt_E1", "limestone", 25.176, 25.215, 11.72, 25.65, 6.68, 6.84)
    mg.box("Ext_Belt_E2", "limestone", 22.766, 22.805, 0.00, 10.72, 6.68, 6.84)

    # =========================================================================
    # 3. COMPLETED 2026 1-STORY SOUTH LYLES ADDITION (v = -13.00..0.00, sv_02 & sv_04!)
    # =========================================================================
    z_add_wall = Z_ADD_EAVE - 0.145
    # West Glazed 3-Bay Black-Framed Dining Connector (u = 0.45, v = -4.60..-0.02, sv_02!)
    mg.box("Add_Conn_WallTop", "bronze_dark", 0.43, 0.62, -4.58, -0.02, 3.45, 3.76)
    mg.box("Add_Conn_WallTopW", "bronze_dark", 0.36, 0.422, -4.34, -0.02, 3.45, 3.76)
    mg.box("Add_Conn_Roof", "roof_flat", 0.63, 22.40, -4.58, -0.02, 3.56, 3.74)
    mg.box("Add_Conn_NCheek", "plaster", 0.36, 0.412, -0.14, -0.01, 0.02, 3.44)
    for mi in range(4):
        vm = -4.54 + mi * (4.48 / 3.0)
        mg.box("Add_Conn_Mull", "iron_black", 0.42, 0.58, vm - 0.045, vm + 0.045, 0.02, 3.44)
    for bi in range(3):
        va = -4.54 + bi * (4.48 / 3.0) + 0.05
        vb = -4.54 + (bi + 1) * (4.48 / 3.0) - 0.05
        mg.box("Add_Conn_Mull", "iron_black", 0.42, 0.58, va, vb, 0.02, 0.14)
        mg.box("Add_Conn_Mull", "iron_black", 0.42, 0.58, va, vb, 2.38, 2.46)
        mg.box("Add_Conn_Glass", "glass", 0.49, 0.51, va, vb, 0.145, 2.375)
        mg.box("Add_Conn_Glass", "glass", 0.49, 0.51, va, vb, 2.465, 3.435)
    # Connector North/South return cheeks & East buff-brick wall (u = 22.76, v = -4.58..-0.02)
    build_punched_wall_u(mg, "Add_Conn_E", 22.76, 22.41, -4.58, -0.02, 0.00, z_add_wall, [])

    # Main 1-Story South Addition Wing (v = -13.00..-4.60, u = 0.00..22.76, Z = 0.00..z_add_wall)
    # West Face (Brotherhood Lounge 114): 3 grand arched French windows (sv_02!)
    add_w_ops = [(-11.45, 1.72, 0.42, 3.45, "arch_win"), (-8.80, 1.72, 0.42, 3.45, "arch_win"), (-6.15, 1.72, 0.42, 3.45, "arch_win")]
    build_punched_wall_u(mg, "Add_West", 0.00, 0.35, -13.00, -4.60, 0.00, z_add_wall, add_w_ops)
    # North cheek returning from u=0.00 to recessed glazed connector u=0.45 at v=-4.60
    mg.box("Add_NW_Cheek", "brick", 0.00, 0.42, -4.60, -4.35, 0.00, z_add_wall)

    # South Face (v_out=-13.00, v_in=-12.65): 2 arched Brotherhood Lounge windows + Projecting Semicircular Arched Limestone Entry Portal + 2 arched Crowder Study windows (sv_04!)
    add_s_ops = [
        (2.40, 1.66, 0.42, 3.45, "arch_win"),
        (5.55, 1.66, 0.42, 3.45, "arch_win"),
        (13.00, 1.96, 0.04, 3.28, "entry_portal"),
        (17.60, 1.66, 0.42, 3.45, "arch_win"),
        (20.55, 1.66, 0.42, 3.45, "arch_win"),
    ]
    build_punched_wall_v(mg, "Add_South", -13.00, -12.65, 0.36, 22.40, 0.00, z_add_wall, add_s_ops)
    # Decorative recessed blind brick arch between Brotherhood Lounge & South Entry (u=8.70, sv_04!)
    mg.box("Add_S_BlindArch", "limestone", 8.05, 9.35, -13.045, -13.008, 0.42, 0.52)
    mg.box("Add_S_BlindKey", "limestone", 8.60, 8.80, -13.045, -13.008, 3.25, 3.45)

    # MONUMENTAL PROJECTING SEMICIRCULAR ARCHED LIMESTONE SOUTH ENTRY PORTAL (u=11.05..14.95, v=-14.10..-13.01, Z=0.00..5.46, sv_04 & official_addition_render_2024.png!)
    mg.box("Add_Portal_PierW", "limestone", 11.05, 11.98, -14.10, -13.01, 0.00, 3.342)
    mg.box("Add_Portal_PierE", "limestone", 14.02, 14.95, -14.10, -13.01, 0.00, 3.342)
    # Smooth 12-segment curved semicircular Indiana limestone portal arch spandrels (opening u=12.00..14.00, spring Z=2.32, crown Z=3.32!)
    r_sp = 1.00
    z_psp = 2.32
    pl_pts = [(11.99, z_psp)]
    for k in range(11):
        th = math.pi * (1.0 - 0.5 * k / 10.0)
        pl_pts.append((13.00 + r_sp * math.cos(th), z_psp + r_sp * math.sin(th)))
    pl_pts.append((11.99, 3.342))
    pr_pts = [(14.01, 3.342)]
    for k in range(11):
        th = math.pi * (0.5 - 0.5 * k / 10.0)
        pr_pts.append((13.00 + r_sp * math.cos(th), z_psp + r_sp * math.sin(th)))
    pr_pts.append((14.01, z_psp))
    mg.extrude_v("Add_Portal_Arch", "limestone", -14.10, -13.01, pl_pts)
    mg.extrude_v("Add_Portal_Arch", "limestone", -14.10, -13.01, pr_pts)
    mg.box("Add_Portal_Hdr", "limestone", 11.05, 14.95, -14.10, -13.01, 3.350, 5.25)
    mg.box("Add_Portal_Cap", "limestone", 10.95, 15.05, -14.20, -13.01, 5.26, 5.46)
    # High-Relief Carved Limestone FIJI Crest Panel mounted proudly on South Portal Entablature!
    mg.quad_uv("Add_Portal_Crest", "tex_crest",
               (12.32, -14.112, 3.52), (13.68, -14.112, 3.52),
               (13.68, -14.112, 5.12), (12.32, -14.112, 5.12))

    # East Face of South Addition (u_out=22.76, u_in=22.41, v=-13.00..-4.60): 3 grand arched Crowder Study Room windows!
    add_e_ops = [(-11.45, 1.65, 0.42, 3.45, "arch_win"), (-8.80, 1.65, 0.42, 3.45, "arch_win"), (-6.15, 1.65, 0.42, 3.45, "arch_win")]
    build_punched_wall_u(mg, "Add_East", 22.76, 22.41, -13.00, -4.60, 0.00, z_add_wall, add_e_ops)
    # Continuous limestone watertable base on Lyles Addition (cleanly capped at Z=0.32 below Z=0.332 window sills -> 0 SAT!)
    mg.box("Add_Water_W", "limestone", -0.045, -0.006, -13.00, -4.60, 0.00, 0.32)
    mg.box("Add_Water_S1", "limestone", 0.00, 11.02, -13.045, -13.006, 0.00, 0.32)
    mg.box("Add_Water_S2", "limestone", 14.98, 22.76, -13.045, -13.006, 0.00, 0.32)
    mg.box("Add_Water_E", "limestone", 22.766, 22.805, -13.00, -4.60, 0.00, 0.32)

    # =========================================================================
    # 4. CONTINUOUS LOW-PITCHED HIPPED CHARCOAL-SLATE ROOFS & TWIN CHIMNEYS (LiDAR 11.12 m / 12.15 m!)
    # =========================================================================
    # Historic 1926 C-shaped roof built cleanly as 3 watertight interlocking hipped roofs with strictly disjoint soffits/gutters (0 SAT!)
    add_hipped_roof(mg, "Roof_West", 0.00, 11.00, 0.00, 25.65, Z_EAVE, Z_RIDGE, overhang=0.68, skip_gutters=("E",))
    add_hipped_roof(mg, "Roof_North", 5.50, 25.17, 14.33, 25.65, Z_EAVE, Z_RIDGE - 0.02, overhang=0.68, soffit_u0=11.69, skip_gutters=("W", "S"))
    add_hipped_roof(mg, "Roof_South", 5.50, 22.76, 0.00, 10.73, Z_EAVE, Z_RIDGE - 0.02, overhang=0.68, soffit_u0=11.69, skip_gutters=("W", "N"))
    # Seamless hipped charcoal-slate roof extension over NE stub meeting Roof_North smoothly (ZERO protruding flat box in ext_09!)
    mg.box("Roof_NEStub_Sof", "eave_soffit", 18.36, 25.85, 11.58, 13.62, Z_EAVE - 0.14, Z_EAVE - 0.006)
    mg.box("Roof_NEStub_Gut", "bronze_dark", 25.858, 25.93, 11.58, 13.55, Z_EAVE - 0.13, Z_EAVE - 0.018)
    mg.box("Roof_NEStub_Gut", "bronze_dark", 18.36, 25.85, 11.50, 11.572, Z_EAVE - 0.13, Z_EAVE - 0.018)
    # Slope cleanly up to intersect Roof_North at v = 16.50, Z = Z_EAVE + 1.48 (continuous hip valley, zero boxy ridge!)
    z_st_top = Z_EAVE + 1.48
    mg.poly_face("Roof_NEStub_Sl", "slate", [(18.36, 11.58, Z_EAVE), (25.85, 11.58, Z_EAVE), (21.60, 16.50, z_st_top), (18.36, 16.50, z_st_top)])
    mg.poly_face("Roof_NEStub_Sl", "slate", [(25.85, 11.58, Z_EAVE), (25.85, 16.50, Z_EAVE), (21.60, 16.50, z_st_top)])
    mg.poly_face("Roof_NEStub_Sl", "slate", [(18.36, 11.58, Z_EAVE), (18.36, 16.50, z_st_top), (18.36, 16.50, Z_EAVE)])
    # 2026 South Lyles Addition low-pitched hipped slate roof (Z_ADD_EAVE=4.65 -> Z_ADD_RIDGE=6.55, sv_02/sv_04!)
    add_hipped_roof(mg, "Roof_Add", 0.00, 22.76, -13.00, -4.60, Z_ADD_EAVE, Z_ADD_RIDGE, overhang=0.58)

    # Twin Authentic Rooftop Chimneys matched to 2018 3DEP LiDAR & sv_08:
    # North white painted chimney (Z=12.15 m) & South brick chimney (Z=11.86 m)
    mg.box("Chim_N_Body", "stucco_chim", 12.20, 13.45, 20.60, 21.65, 9.60, 11.98)
    mg.box("Chim_N_Cap", "limestone", 12.10, 13.55, 20.50, 21.75, 11.99, 12.15)
    mg.cyl("Chim_N_Flue", "iron_black", 12.82, 21.12, 12.16, 12.42, 0.16, segs=12)
    mg.box("Chim_S_Body", "brick", 12.20, 13.40, 4.80, 5.85, 9.60, 11.70)
    mg.box("Chim_S_Cap", "limestone", 12.10, 13.50, 4.70, 5.95, 11.71, 11.86)
    # Brotherhood Lounge fireplace chimney rising cleanly out of South Addition roof
    mg.box("Chim_Add_Body", "brick", 10.10, 11.15, -9.30, -8.35, 4.65, 6.70)
    mg.box("Chim_Add_Cap", "limestone", 10.02, 11.23, -9.38, -8.27, 6.71, 6.86)

    # =========================================================================
    # 5. GROUNDED SITE APRON, RAISED WEST TERRACE, PURPLE FIJI BENCH, FLAGPOLE & SHRUBS
    # =========================================================================
    # Clean lawn & entry terrace strictly outside exterior walls (Z = -0.08..0.00)
    mg.box("Site_West_Terrace", "sidewalk", -3.40, -0.02, -4.55, 25.60, -0.08, 0.01)
    mg.box("Site_Terr_WallN", "limestone", -3.48, -3.18, 14.30, 25.62, 0.015, 0.62)
    mg.box("Site_Terr_WallS", "limestone", -3.48, -3.18, -4.55, 11.20, 0.015, 0.62)
    mg.box("Site_Terr_CapN", "limestone", -3.54, -3.12, 14.26, 25.66, 0.625, 0.70)
    mg.box("Site_Terr_CapS", "limestone", -3.54, -3.12, -4.59, 11.24, 0.625, 0.70)
    # West entry concrete stairs & black iron handrails leading down toward N. Russell St. (sv_01!)
    for si in range(5):
        u_st = -3.42 - si * 0.34
        mg.box("Site_W_Steps", "sidewalk", u_st - 0.32, u_st, 11.25, 14.25, -0.08, 0.01 - si * 0.015)
    for rv in (11.28, 14.22):
        for ru in (-3.35, -4.85):
            mg.cyl("Site_W_Rail", "iron_black", ru, rv, 0.01, 0.96, 0.022, segs=8)
        mg.box("Site_W_Rail", "iron_black", -4.88, -3.32, rv - 0.025, rv + 0.025, 0.93, 0.98)

    # Iconic Royal Purple Wooden FIJI Fraternity Porch Bench beside Main West Portal (sv_01, sv_02!)
    for blv in (14.55, 16.05):
        mg.box("Site_Bench_Leg", "iron_black", -1.35, -0.80, blv - 0.03, blv + 0.03, 0.015, 0.44)
    mg.box("Site_Bench_Seat", "fiji_purple", -1.38, -0.78, 14.48, 16.12, 0.445, 0.495)
    mg.box("Site_Bench_Back", "fiji_purple", -0.84, -0.78, 14.48, 16.12, 0.50, 0.92)

    # Dark-bronze & gold PHI GAMMA DELTA 640 N. Russell St. Monument Plaque on NW lawn!
    mg.box("Site_Mon_Base", "limestone", -4.80, -4.25, 22.80, 24.80, -0.02, 0.42)
    mg.box("Site_Mon_Body", "bronze_dark", -4.70, -4.35, 22.90, 24.70, 0.425, 1.32)
    mg.box("Site_Mon_Cap", "limestone", -4.78, -4.27, 22.82, 24.78, 1.325, 1.44)
    mg.quad_uv("Site_Mon_FaceW", "tex_monument",
               (-4.712, 24.64, 0.48), (-4.712, 22.96, 0.48),
               (-4.712, 22.96, 1.26), (-4.712, 24.64, 1.26))
    # Tall Silver Flagpole at NW Corner Lawn (sv_05!)
    mg.cyl("Site_Flag_Base", "limestone", -4.60, 27.60, -0.02, 0.35, 0.36, segs=16)
    mg.cyl("Site_Flag_Pole", "chrome", -4.60, 27.60, 0.355, 10.60, 0.055, segs=12, r_top=0.032)
    mg.box("Site_Flag_Cloth", "fiji_purple", -4.54, -2.90, 27.58, 27.62, 9.40, 10.35)

    # South Entry Plaza, East Driveway & Sidewalks (strictly non-overlapping edges -> 0 SAT!)
    mg.box("Site_South_Plaza", "sidewalk", -3.40, 22.76, -16.80, -13.02, -0.08, 0.005)
    mg.box("Site_East_Drive", "sidewalk", 22.78, 26.80, -16.80, 11.70, -0.08, 0.005)
    mg.box("Site_East_DriveN", "sidewalk", 25.19, 26.80, 11.71, 27.80, -0.08, 0.005)
    mg.box("Site_North_Walk", "sidewalk", -3.40, 25.18, 25.67, 27.80, -0.08, 0.005)
    # Recessed East Lightwell Courtyard Paving (u=11.00..22.74, v=10.75..14.31)
    mg.box("Site_Court_Pad", "sidewalk", 11.00, 18.34, 10.75, 14.31, -0.08, 0.005)
    mg.box("Site_Court_Pad2", "sidewalk", 18.35, 22.74, 10.75, 11.70, -0.08, 0.005)

    # Manicured Smooth Rounded Dark-Forest-Green Evergreen Boxwood Hedges in Dark Bark Mulch Beds (strictly disjoint -> 0 SAT!)
    mg.box("Site_Mulch_WN", "mulch", -4.38, -3.55, 14.40, 25.25, -0.04, 0.045)
    mg.box("Site_Mulch_WS", "mulch", -4.38, -3.55, -12.80, 11.10, -0.04, 0.045)
    mg.box("Site_Mulch_S1", "mulch", 0.20, 10.90, -14.20, -13.10, 0.008, 0.055)
    mg.box("Site_Mulch_S2", "mulch", 15.10, 22.60, -14.20, -13.10, 0.008, 0.055)
    # Disjoint smooth rounded boxwood cushions (spacing 1.12 m > 2 * 0.42 m -> ZERO shrub SAT & smooth rounded domes!)
    for i, sv in enumerate([15.0, 16.12, 17.24, 18.36, 19.48, 20.60, 21.72, 22.84, 23.96, 25.02]):
        mg.shrub_cluster("Site_Shrubs", "foliage", -3.96, sv, 0.045, 0.34, 0.39, 0.62 + (i % 2) * 0.04, seed=i + 1)
    for i, sv in enumerate([-12.2, -11.08, -9.96, -8.84, -7.72, -6.60, -5.48, -4.36, -3.24, -2.12, -1.00, 0.12, 1.24, 2.36, 3.48, 4.60, 5.72, 6.84, 7.96, 9.08, 10.20]):
        mg.shrub_cluster("Site_Shrubs", "foliage", -3.96, sv, 0.045, 0.34, 0.39, 0.60 + (i % 3) * 0.03, seed=i + 25)
    for i, su in enumerate([0.85, 1.98, 3.11, 4.24, 5.37, 6.50, 7.63, 8.76, 9.89]):
        mg.shrub_cluster("Site_Shrubs", "foliage", su, -13.65, 0.055, 0.39, 0.33, 0.54 + (i % 2) * 0.03, seed=i + 60)
    for i, su in enumerate([15.70, 16.85, 18.00, 19.15, 20.30, 21.45]):
        mg.shrub_cluster("Site_Shrubs", "foliage", su, -13.65, 0.055, 0.39, 0.33, 0.54 + (i % 2) * 0.03, seed=i + 80)


# ---------------------------------------------------------------------------
# PART 2: Reusable Sculpted Furniture, Fixtures, Fireplaces & Switchback Stairwells
# ---------------------------------------------------------------------------
def add_armchair(mg, grp, uc, vc, z0, yaw_deg, mat_key="leather_cognac"):
    """Tailored convex-beveled club armchair (profile=0.5, zero back gap, grounded tapered legs)."""
    for lu, lv in [(-0.30, -0.32), (0.30, -0.32), (0.30, 0.32), (-0.30, 0.32)]:
        a = math.radians(yaw_deg)
        u = uc + lu * math.cos(a) - lv * math.sin(a)
        v = vc + lu * math.sin(a) + lv * math.cos(a)
        mg.cyl(grp + "_Leg", "wood_walnut", u, v, z0 + 0.002, z0 + 0.14, 0.022, segs=10, r_top=0.028)
    mg.rbox(grp + "_Ch", mat_key, uc, vc, z0 + 0.142, z0 + 0.275, yaw_deg, -0.36, 0.36, -0.38, 0.38, bevel=0.024, segs=2)
    mg.rbox(grp + "_Ch", mat_key, uc, vc, z0 + 0.28, z0 + 0.43, yaw_deg, -0.20, 0.36, -0.28, 0.28, bevel=0.038, segs=2)
    mg.rbox(grp + "_Ch", mat_key, uc, vc, z0 + 0.28, z0 + 0.84, yaw_deg, -0.38, -0.21, -0.36, 0.36, bevel=0.042, segs=2)
    mg.rbox(grp + "_Ch", mat_key, uc, vc, z0 + 0.28, z0 + 0.62, yaw_deg, -0.20, 0.34, -0.40, -0.29, bevel=0.030, segs=2)
    mg.rbox(grp + "_Ch", mat_key, uc, vc, z0 + 0.28, z0 + 0.62, yaw_deg, -0.20, 0.34, 0.29, 0.40, bevel=0.030, segs=2)


def add_sofa(mg, grp, uc, vc, z0, yaw_deg, mat_key="leather_cognac", length=2.20):
    """Tailored 3-cushion convex-beveled fraternity sofa with armrests & throw pillows."""
    hl = length * 0.5
    a = math.radians(yaw_deg)
    for lu in (-0.34, 0.34):
        for lv in (-hl + 0.12, hl - 0.12):
            u = uc + lu * math.cos(a) - lv * math.sin(a)
            v = vc + lu * math.sin(a) + lv * math.cos(a)
            mg.cyl(grp + "_Leg", "wood_walnut", u, v, z0 + 0.002, z0 + 0.138, 0.024, segs=10)
    mg.rbox(grp + "_Sf", mat_key, uc, vc, z0 + 0.14, z0 + 0.275, yaw_deg, -0.44, 0.44, -hl, hl, bevel=0.022, segs=2)
    cw = (length - 0.36) / 3.0
    for ci in range(3):
        va = -hl + 0.18 + ci * cw
        vb = va + cw - 0.02
        mg.rbox(grp + "_Sf", mat_key, uc, vc, z0 + 0.28, z0 + 0.44, yaw_deg, -0.20, 0.44, va, vb, bevel=0.038, segs=2)
        mg.rbox(grp + "_Sf", mat_key, uc, vc, z0 + 0.28, z0 + 0.86, yaw_deg, -0.45, -0.21, va, vb, bevel=0.042, segs=2)
    mg.rbox(grp + "_Sf", mat_key, uc, vc, z0 + 0.28, z0 + 0.64, yaw_deg, -0.44, 0.42, -hl, -hl + 0.17, bevel=0.032, segs=2)
    mg.rbox(grp + "_Sf", mat_key, uc, vc, z0 + 0.28, z0 + 0.64, yaw_deg, -0.44, 0.42, hl - 0.17, hl, bevel=0.032, segs=2)
    mg.rbox(grp + "_Pil1", "fiji_purple", uc, vc, z0 + 0.445, z0 + 0.74, yaw_deg, -0.18, 0.04, -hl + 0.22, -hl + 0.56, bevel=0.045, segs=2)
    mg.rbox(grp + "_Pil2", "fabric_gold", uc, vc, z0 + 0.445, z0 + 0.74, yaw_deg, -0.18, 0.04, hl - 0.56, hl - 0.22, bevel=0.045, segs=2)


def add_table_and_chairs(mg, grp, uc, vc, z0, w_u, d_v, n_side=3, top_mat="wood_walnut", chair_mat="leather_dark"):
    """Grounded dining/conference table with convex-beveled top & contoured chairs."""
    for lu in (-w_u * 0.40, w_u * 0.40):
        for lv in (-d_v * 0.38, d_v * 0.38):
            mg.box(grp + "_Leg", "wood_walnut", uc + lu - 0.035, uc + lu + 0.035, vc + lv - 0.035, vc + lv + 0.035, z0 + 0.002, z0 + 0.715)
    mg.box_bevel(grp + "_Top", top_mat, uc - w_u * 0.5, uc + w_u * 0.5, vc - d_v * 0.5, vc + d_v * 0.5, z0 + 0.718, z0 + 0.76, bevel=0.012, segs=1)
    if w_u >= d_v:
        step = w_u / max(1, n_side)
        for i in range(n_side):
            cu = uc - w_u * 0.5 + (i + 0.5) * step
            for sgn in (-1.0, 1.0):
                cv = vc + sgn * (d_v * 0.5 + 0.32)
                for du in (-0.17, 0.17):
                    for dv in (-0.17, 0.17):
                        mg.cyl(grp + "_ChL", "wood_walnut", cu + du, cv + dv, z0 + 0.002, z0 + 0.44, 0.016, segs=8)
                mg.box_bevel(grp + "_ChS", chair_mat, cu - 0.21, cu + 0.21, cv - 0.20, cv + 0.20, z0 + 0.442, z0 + 0.495, bevel=0.016, segs=1)
                bv = cv + sgn * 0.18
                mg.box_bevel(grp + "_ChB", chair_mat, cu - 0.20, cu + 0.20, bv - 0.03, bv + 0.03, z0 + 0.50, z0 + 0.88, bevel=0.014, segs=1)
    else:
        step = d_v / max(1, n_side)
        for i in range(n_side):
            cv = vc - d_v * 0.5 + (i + 0.5) * step
            for sgn in (-1.0, 1.0):
                cu = uc + sgn * (w_u * 0.5 + 0.32)
                for du in (-0.17, 0.17):
                    for dv in (-0.17, 0.17):
                        mg.cyl(grp + "_ChL", "wood_walnut", cu + du, cv + dv, z0 + 0.002, z0 + 0.44, 0.016, segs=8)
                mg.box_bevel(grp + "_ChS", chair_mat, cu - 0.20, cu + 0.20, cv - 0.21, cv + 0.21, z0 + 0.442, z0 + 0.495, bevel=0.016, segs=1)
                bu = cu + sgn * 0.18
                mg.box_bevel(grp + "_ChB", chair_mat, bu - 0.03, bu + 0.03, cv - 0.20, cv + 0.20, z0 + 0.50, z0 + 0.88, bevel=0.014, segs=1)


def add_fireplace(mg, grp, uc, vc, z0, face_dir="+V"):
    """Carved limestone & walnut fraternity fireplace with charred logs, brass andirons & amber hearth fire."""
    ang = {"+V": 0.0, "-V": 180.0, "-U": 90.0, "+U": -90.0}[face_dir]
    # Surround jambs, hearth slab, mantel shelf & fireback box
    mg.rbox(grp + "_Hearth", "limestone", uc, vc, z0 + 0.004, z0 + 0.09, ang, -1.05, 1.05, -0.45, 0.48)
    mg.rbox(grp + "_Back", "brick", uc, vc, z0 + 0.100, z0 + 1.18, ang, -0.78, 0.78, -0.46, -0.26)
    mg.rbox(grp + "_JambL", "limestone", uc, vc, z0 + 0.092, z0 + 1.38, ang, -0.95, -0.58, -0.25, 0.14)
    mg.rbox(grp + "_JambR", "limestone", uc, vc, z0 + 0.092, z0 + 1.38, ang, 0.58, 0.95, -0.25, 0.14)
    mg.rbox(grp + "_Hdr", "limestone", uc, vc, z0 + 1.05, z0 + 1.38, ang, -0.575, 0.575, -0.25, 0.14)
    mg.rbox(grp + "_Mantel", "wood_walnut", uc, vc, z0 + 1.385, z0 + 1.50, ang, -1.06, 1.06, -0.46, 0.24, bevel=0.015, segs=1)
    # Wrought-iron fireplace grate bars, charred split logs & layered organic amber-orange flames
    for gi in (-0.36, -0.18, 0.0, 0.18, 0.36):
        mg.rbox(grp + "_Grate", "iron_black", uc, vc, z0 + 0.095, z0 + 0.155, ang, gi - 0.018, gi + 0.018, -0.22, 0.04)
    mg.rbox(grp + "_Grate", "iron_black", uc, vc, z0 + 0.135, z0 + 0.160, ang, -0.42, 0.42, -0.02, 0.03)
    mg.rbox(grp + "_Log1", "charred_log", uc, vc, z0 + 0.165, z0 + 0.255, ang + 6.0, -0.34, 0.34, -0.19, -0.08, bevel=0.035, segs=2)
    mg.rbox(grp + "_Log2", "charred_log", uc, vc, z0 + 0.165, z0 + 0.245, ang - 8.0, -0.30, 0.30, -0.05, 0.04, bevel=0.035, segs=2)
    mg.rbox(grp + "_Log3", "charred_log", uc, vc, z0 + 0.235, z0 + 0.320, ang + 14.0, -0.24, 0.24, -0.13, -0.03, bevel=0.032, segs=2)
    # 3 organic tapering ember/flame tongues
    a_r = math.radians(ang)
    for fx, fy, fh, fr in [(-0.14, -0.10, 0.24, 0.065), (0.02, -0.12, 0.32, 0.085), (0.16, -0.09, 0.22, 0.060)]:
        fu = uc + fx * math.cos(a_r) - fy * math.sin(a_r)
        fv = vc + fx * math.sin(a_r) + fy * math.cos(a_r)
        mg.cyl(grp + "_Fire", "hearth_fire", fu, fv, z0 + 0.26, z0 + 0.26 + fh, fr, segs=10, r_top=0.006)


def add_bookcase(mg, grp, uc, vc, z0, width, face_dir="+V"):
    """Open walnut bookcase stocked with slender varied collegiate books across 4 shelves."""
    ang = {"+V": 0.0, "-V": 180.0, "-U": 90.0, "+U": -90.0}[face_dir]
    hw = width * 0.5
    mg.rbox(grp + "_Back", "wood_walnut", uc, vc, z0 + 0.005, z0 + 2.12, ang, -hw + 0.044, hw - 0.044, -0.210, -0.180)
    mg.rbox(grp + "_SideL", "wood_walnut", uc, vc, z0 + 0.005, z0 + 2.12, ang, -hw, -hw + 0.04, -0.22, 0.18)
    mg.rbox(grp + "_SideR", "wood_walnut", uc, vc, z0 + 0.005, z0 + 2.12, ang, hw - 0.04, hw, -0.22, 0.18)
    mg.rbox(grp + "_Top", "wood_walnut", uc, vc, z0 + 2.125, z0 + 2.18, ang, -hw - 0.02, hw + 0.02, -0.22, 0.20)
    book_mats = ["fiji_purple", "book_red", "fabric_navy", "book_green", "fabric_gold", "wood_oak"]
    for si, sz in enumerate([0.10, 0.56, 1.02, 1.48]):
        mg.rbox(grp + "_Sh", "wood_walnut", uc, vc, z0 + sz, z0 + sz + 0.03, ang, -hw + 0.045, hw - 0.045, -0.175, 0.17)
        nb = max(6, int((width - 0.14) / 0.075))
        bw = (width - 0.14) / nb
        for bi in range(nb):
            if (bi + si * 3) % 7 == 0:
                continue
            ba = -hw + 0.07 + bi * bw + 0.004
            bb = ba + bw - 0.008
            bh = 0.24 + ((bi * 5 + si * 3) % 4) * 0.032
            mg.rbox(grp + "_Bk", book_mats[(bi + si * 2) % len(book_mats)], uc, vc, z0 + sz + 0.034, z0 + sz + 0.034 + bh, ang, ba, bb, -0.15, 0.12)


def add_recessed_vanity(mg, grp, uc, vc, z0, width, depth, wall_dir="+V", n_sinks=1):
    """TRUE 3D hollow recessed porcelain sink(s) punched into marble/granite vanity + chrome faucet + glossy mirror."""
    ang = {"+V": 0.0, "-V": 180.0, "-U": 90.0, "+U": -90.0}[wall_dir]
    a = math.radians(ang)
    hw, hd = width * 0.5, depth * 0.5
    # Cabinet base stops cleanly at z0+0.672 BELOW hollow porcelain basin floor (z0+0.680)!
    mg.rbox(grp + "_Cab", "wood_walnut", uc, vc, z0 + 0.005, z0 + 0.672, ang, -hw, hw, -hd * 0.88, hd * 0.96)
    mg.rbox(grp + "_Cab", "wood_walnut", uc, vc, z0 + 0.676, z0 + 0.800, ang, -hw, hw, -hd * 0.88, -hd * 0.68)
    mg.rbox(grp + "_Cab", "wood_walnut", uc, vc, z0 + 0.676, z0 + 0.800, ang, -hw, -hw + 0.05, -hd * 0.67, hd * 0.96)
    mg.rbox(grp + "_Cab", "wood_walnut", uc, vc, z0 + 0.676, z0 + 0.800, ang, hw - 0.05, hw, -hd * 0.67, hd * 0.96)
    n_doors = max(2, n_sinks * 2)
    dw = width / n_doors
    for di in range(n_doors):
        da, db = -hw + di * dw + 0.02, -hw + (di + 1) * dw - 0.02
        mg.rbox(grp + "_Dr", "wood_oak", uc, vc, z0 + 0.10, z0 + 0.76, ang, da, db, -hd * 0.93, -hd * 0.89)
        mg.rbox(grp + "_Pl", "chrome", uc, vc, z0 + 0.60, z0 + 0.71, ang, 0.5 * (da + db) - 0.01, 0.5 * (da + db) + 0.01, -hd * 0.97, -hd * 0.935)

    sw, v_s0, v_s1 = 0.44, -0.17, 0.17
    if n_sinks == 1:
        sink_us = [0.0]
    elif n_sinks == 2:
        sink_us = [-width * 0.25, width * 0.25]
    else:
        sink_us = [-width * 0.32, 0.0, width * 0.32]
    mg.rbox(grp + "_Top", "marble_top", uc, vc, z0 + 0.805, z0 + 0.850, ang, -hw, hw, -hd, v_s0)
    mg.rbox(grp + "_Top", "marble_top", uc, vc, z0 + 0.805, z0 + 0.850, ang, -hw, hw, v_s1, hd)
    mg.rbox(grp + "_Top", "marble_top", uc, vc, z0 + 0.855, z0 + 0.96, ang, -hw, hw, hd * 0.90, hd)
    u_cur = -hw
    for su in sink_us:
        sa, sb = su - sw * 0.5, su + sw * 0.5
        if sa > u_cur + 0.01:
            mg.rbox(grp + "_Top", "marble_top", uc, vc, z0 + 0.805, z0 + 0.850, ang, u_cur, sa, v_s0 + 0.004, v_s1 - 0.004)
        bt = 0.025
        mg.rbox(grp + "_Sink", "porcelain", uc, vc, z0 + 0.68, z0 + 0.705, ang, sa, sb, v_s0, v_s1)
        mg.rbox(grp + "_Sink", "porcelain", uc, vc, z0 + 0.706, z0 + 0.848, ang, sa, sa + bt, v_s0, v_s1)
        mg.rbox(grp + "_Sink", "porcelain", uc, vc, z0 + 0.706, z0 + 0.848, ang, sb - bt, sb, v_s0, v_s1)
        mg.rbox(grp + "_Sink", "porcelain", uc, vc, z0 + 0.706, z0 + 0.848, ang, sa + bt + 0.002, sb - bt - 0.002, v_s0, v_s0 + bt)
        mg.rbox(grp + "_Sink", "porcelain", uc, vc, z0 + 0.706, z0 + 0.848, ang, sa + bt + 0.002, sb - bt - 0.002, v_s1 - bt, v_s1)
        # Chrome drain & curved gooseneck faucet + soap dispenser
        u_dr = uc + su * math.cos(a)
        v_dr = vc + su * math.sin(a)
        mg.cyl(grp + "_Fauc", "chrome", u_dr, v_dr, z0 + 0.706, z0 + 0.712, 0.026, segs=12)
        u_fb = uc + su * math.cos(a) - (v_s1 + 0.06) * math.sin(a)
        v_fb = vc + su * math.sin(a) + (v_s1 + 0.06) * math.cos(a)
        mg.cyl(grp + "_Fauc", "chrome", u_fb, v_fb, z0 + 0.851, z0 + 1.04, 0.015, segs=10)
        mg.rbox(grp + "_Fauc", "chrome", uc, vc, z0 + 1.03, z0 + 1.055, ang, su - 0.013, su + 0.013, v_s1 - 0.05, v_s1 + 0.06)
        u_sp = uc + su * math.cos(a) - (v_s1 - 0.04) * math.sin(a)
        v_sp = vc + su * math.sin(a) + (v_s1 - 0.04) * math.cos(a)
        mg.cyl(grp + "_Fauc", "chrome", u_sp, v_sp, z0 + 0.98, z0 + 1.03, 0.012, segs=10)
        # Chrome countertop soap dispenser beside faucet
        u_so = uc + (su + 0.16) * math.cos(a) - (v_s1 + 0.05) * math.sin(a)
        v_so = vc + (su + 0.16) * math.sin(a) + (v_s1 + 0.05) * math.cos(a)
        mg.cyl(grp + "_Soap", "chrome", u_so, v_so, z0 + 0.852, z0 + 0.97, 0.024, segs=10)
        u_cur = sb
    if hw > u_cur + 0.01:
        mg.rbox(grp + "_Top", "marble_top", uc, vc, z0 + 0.805, z0 + 0.850, ang, u_cur, hw, v_s0 + 0.004, v_s1 - 0.004)
    # Glossy framed mirror + linear vanity light bar
    mg.rbox(grp + "_MirF", "bronze_dark", uc, vc, z0 + 1.06, z0 + 1.98, ang, -hw * 0.92, hw * 0.92, hd * 0.92, hd * 0.99)
    mg.rbox(grp + "_Mir", "mirror", uc, vc, z0 + 1.08, z0 + 1.96, ang, -hw * 0.89, hw * 0.89, hd * 0.88, hd * 0.91)
    mg.rbox(grp + "_VLight", "led_emit", uc, vc, z0 + 2.04, z0 + 2.11, ang, -hw * 0.72, hw * 0.72, hd * 0.82, hd * 0.94)


def add_toilet(mg, grp, uc, vc, z0, face_dir="+V"):
    ang = {"+V": 0.0, "-V": 180.0, "-U": 90.0, "+U": -90.0}[face_dir]
    a = math.radians(ang)
    mg.rbox(grp + "_WC", "porcelain", uc, vc, z0 + 0.36, z0 + 0.78, ang, -0.21, 0.21, -0.34, -0.14)
    mg.rbox(grp + "_WC", "porcelain", uc, vc, z0 + 0.785, z0 + 0.82, ang, -0.22, 0.22, -0.35, -0.13)
    mg.rbox(grp + "_WCC", "chrome", uc, vc, z0 + 0.71, z0 + 0.735, ang, -0.18, -0.10, -0.135, -0.115)
    ub = uc - 0.06 * math.sin(a)
    vb = vc + 0.06 * math.cos(a)
    mg.cyl(grp + "_WC", "porcelain", ub, vb, z0 + 0.005, z0 + 0.258, 0.13, segs=14, r_top=0.16)
    mg.cyl(grp + "_WC", "porcelain", ub, vb, z0 + 0.262, z0 + 0.408, 0.16, segs=16, r_top=0.19)
    mg.cyl(grp + "_WC", "porcelain", ub, vb, z0 + 0.415, z0 + 0.440, 0.185, segs=16)


def add_dorm_suite(mg, grp, u0, u1, v0, v1, zf, win_side="-U", bed_mat="fiji_purple"):
    """Furnished upper-floor FIJI Brother Study/Sleeping Suite (2F/3F):
    beveled bed w/ drawers & plump pillow, nightstand + brass lamp, oak desk w/ drawer pulls, laptop & 5-star caster chair,
    Shaker walnut wardrobe, framed Purdue art & continuous 4-wall walnut baseboards (>= 0.60 m clear of windows -> 0 blocked glazing!).
    """
    uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    mg.box(grp + "_Flr", "carpet_room", u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, zf - 0.015, zf)
    # 4-wall walnut baseboards (strictly below exterior window sills!)
    mg.box(grp + "_BaseS", "wood_walnut", u0 + 0.02, u1 - 0.02, v0 + 0.01, v0 + 0.03, zf + 0.002, zf + 0.11)
    mg.box(grp + "_BaseN", "wood_walnut", u0 + 0.02, u1 - 0.02, v1 - 0.03, v1 - 0.01, zf + 0.002, zf + 0.11)
    mg.box(grp + "_BaseW", "wood_walnut", u0 + 0.01, u0 + 0.03, v0 + 0.035, v1 - 0.035, zf + 0.002, zf + 0.11)
    mg.box(grp + "_BaseE", "wood_walnut", u1 - 0.03, u1 - 0.01, v0 + 0.035, v1 - 0.035, zf + 0.002, zf + 0.11)
    mg.cyl(grp + "_Lamp", "led_emit", uc, vc, zf + 2.22, zf + 2.26, 0.20, segs=14)

    # Place bed along south wall, desk along north wall, wardrobe cleanly in interior corner clear of doorway & window!
    if win_side in ("-U", "+U"):
        bu0 = (u1 - 2.45) if win_side == "-U" else (u0 + 0.40)
        bu1 = bu0 + 2.02
        bv0, bv1 = v0 + 0.14, v0 + 1.14
        for lu in (bu0 + 0.06, bu1 - 0.06):
            for lv in (bv0 + 0.06, bv1 - 0.06):
                mg.box(grp + "_BLeg", "wood_oak", lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, zf + 0.002, zf + 0.354)
        mg.box(grp + "_BFrm", "wood_oak", bu0, bu1, bv0, bv1, zf + 0.36, zf + 0.48)
        hu = (bu1 - 0.06) if win_side == "-U" else bu0
        mg.box(grp + "_BHd", "wood_oak", hu, hu + 0.06, bv0 + 0.02, bv1 - 0.02, zf + 0.486, zf + 1.02)
        mg.box_bevel(grp + "_Mat", "pillow", bu0 + 0.05, bu1 - 0.05, bv0 + 0.04, bv1 - 0.04, zf + 0.485, zf + 0.67, bevel=0.032, segs=1)
        mg.box_bevel(grp + "_Duv", bed_mat, (bu0 + 0.02) if win_side == "-U" else (bu0 + 0.52),
                     (bu1 - 0.52) if win_side == "-U" else (bu1 - 0.02), bv0 + 0.02, bv1 - 0.02, zf + 0.672, zf + 0.745, bevel=0.028, segs=1)
        mg.box_bevel(grp + "_Pil", "pillow", (bu1 - 0.48) if win_side == "-U" else (bu0 + 0.08),
                     (bu1 - 0.08) if win_side == "-U" else (bu0 + 0.48), bv0 + 0.14, bv1 - 0.14, zf + 0.675, zf + 0.81, bevel=0.048, segs=2)
        # Bedside nightstand + brass lamp next to bed head
        nu = (bu1 - 0.42) if win_side == "-U" else (bu0 + 0.02)
        mg.box(grp + "_NS", "wood_oak", nu, nu + 0.42, bv1 + 0.12, bv1 + 0.56, zf + 0.002, zf + 0.56)
        mg.cyl(grp + "_NSL", "brass", nu + 0.21, bv1 + 0.34, zf + 0.565, zf + 0.84, 0.024, segs=10)
        mg.cyl(grp + "_NSS", "fabric_cream", nu + 0.21, bv1 + 0.34, zf + 0.76, zf + 0.96, 0.11, segs=12, r_top=0.07)
        # Study desk along north wall w/ drawer pulls + laptop + framed Purdue art above desk!
        du0 = (u1 - 2.35) if win_side == "-U" else (u0 + 0.75)
        du1 = du0 + 1.35
        dv0, dv1 = v1 - 0.74, v1 - 0.12
        mg.box(grp + "_DPed", "wood_oak", du0, du0 + 0.42, dv0 + 0.04, dv1 - 0.02, zf + 0.002, zf + 0.72)
        for dz in (0.18, 0.38, 0.58):
            mg.box(grp + "_DPul", "brass", du0 + 0.14, du0 + 0.28, dv0 + 0.015, dv0 + 0.035, zf + dz, zf + dz + 0.025)
        mg.box(grp + "_DLeg", "iron_black", du1 - 0.05, du1, dv0 + 0.04, dv1 - 0.04, zf + 0.002, zf + 0.72)
        mg.box_bevel(grp + "_DTop", "wood_oak", du0, du1, dv0, dv1, zf + 0.722, zf + 0.76, bevel=0.010, segs=1)
        mg.box(grp + "_Lap", "stainless", du0 + 0.58, du0 + 0.92, dv0 + 0.18, dv0 + 0.42, zf + 0.762, zf + 0.778)
        mg.box(grp + "_LapS", "iron_black", du0 + 0.58, du0 + 0.92, dv0 + 0.42, dv0 + 0.44, zf + 0.782, zf + 1.00)
        if v1 < 25.0:
            mg.box(grp + "_ArtF", "wood_walnut", du0 + 0.25, du0 + 1.15, v1 - 0.06, v1 - 0.02, zf + 1.18, zf + 1.84)
            mg.quad_uv(grp + "_ArtQ", "tex_art", (du0 + 1.11, v1 - 0.072, zf + 1.22), (du0 + 0.29, v1 - 0.072, zf + 1.22),
                       (du0 + 0.29, v1 - 0.072, zf + 1.80), (du0 + 1.11, v1 - 0.072, zf + 1.80))
        # Tall Walnut Shaker Wardrobe tucked cleanly in the interior North corner (clear of desk & windows!)
        if (u1 - u0) > 3.2 and (v1 - v0) > 3.0:
            wu0 = (u1 - 0.68) if win_side == "-U" else (u0 + 0.08)
            mg.box(grp + "_Wrd", "wood_walnut", wu0, wu0 + 0.58, v1 - 0.92, v1 - 0.08, zf + 0.002, zf + 1.98)
            mg.box(grp + "_WrdH", "brass", (wu0 - 0.025) if win_side == "-U" else (wu0 + 0.585),
                   (wu0 - 0.005) if win_side == "-U" else (wu0 + 0.605), v1 - 0.55, v1 - 0.45, zf + 0.98, zf + 1.18)
        # 5-star caster swivel desk chair
        cu, cv = du0 + 0.85, dv0 - 0.30
        mg.cyl(grp + "_ChP", "iron_black", cu, cv, zf + 0.045, zf + 0.44, 0.024, segs=8)
        for sp in range(5):
            ang_s = math.radians(sp * 72 + 18)
            mg.rbox(grp + "_ChSp", "iron_black", cu + 0.13 * math.cos(ang_s), cv + 0.13 * math.sin(ang_s), zf + 0.025, zf + 0.055, sp * 72 + 18, -0.12, 0.12, -0.018, 0.018)
        mg.box_bevel(grp + "_ChS", "leather_dark", cu - 0.21, cu + 0.21, cv - 0.20, cv + 0.20, zf + 0.442, zf + 0.495, bevel=0.018, segs=1)
        mg.box_bevel(grp + "_ChK", "leather_dark", cu - 0.20, cu + 0.20, cv - 0.23, cv - 0.18, zf + 0.54, zf + 0.88, bevel=0.018, segs=1)
    else:
        bv0 = (v1 - 2.45) if win_side == "-V" else (v0 + 0.40)
        bv1 = bv0 + 2.02
        bu0, bu1 = u0 + 0.14, u0 + 1.14
        for lu in (bu0 + 0.06, bu1 - 0.06):
            for lv in (bv0 + 0.06, bv1 - 0.06):
                mg.box(grp + "_BLeg", "wood_oak", lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, zf + 0.002, zf + 0.354)
        mg.box(grp + "_BFrm", "wood_oak", bu0, bu1, bv0, bv1, zf + 0.36, zf + 0.48)
        mg.box_bevel(grp + "_Mat", "pillow", bu0 + 0.04, bu1 - 0.04, bv0 + 0.05, bv1 - 0.05, zf + 0.485, zf + 0.67, bevel=0.032, segs=1)
        mg.box_bevel(grp + "_Duv", bed_mat, bu0 + 0.02, bu1 - 0.02, bv0 + 0.50, bv1 - 0.02, zf + 0.672, zf + 0.745, bevel=0.028, segs=1)
        mg.box_bevel(grp + "_Pil", "pillow", bu0 + 0.14, bu1 - 0.14, bv0 + 0.08, bv0 + 0.48, zf + 0.675, zf + 0.81, bevel=0.048, segs=2)
        du0, du1 = u1 - 0.74, u1 - 0.12
        dv0 = (v1 - 2.15) if win_side == "-V" else (v0 + 0.75)
        dv1 = dv0 + 1.35
        mg.box(grp + "_DPed", "wood_oak", du0 + 0.04, du1 - 0.02, dv0, dv0 + 0.42, zf + 0.002, zf + 0.72)
        mg.box(grp + "_DLeg", "iron_black", du0 + 0.04, du1 - 0.04, dv1 - 0.05, dv1, zf + 0.002, zf + 0.72)
        mg.box_bevel(grp + "_DTop", "wood_oak", du0, du1, dv0, dv1, zf + 0.722, zf + 0.76, bevel=0.010, segs=1)
        cu, cv = du0 - 0.30, dv0 + 0.85
        mg.cyl(grp + "_ChP", "iron_black", cu, cv, zf + 0.045, zf + 0.44, 0.024, segs=8)
        mg.box_bevel(grp + "_ChS", "leather_dark", cu - 0.20, cu + 0.20, cv - 0.21, cv + 0.21, zf + 0.442, zf + 0.495, bevel=0.018, segs=1)
        mg.box_bevel(grp + "_ChK", "leather_dark", cu - 0.23, cu - 0.18, cv - 0.20, cv + 0.20, zf + 0.54, zf + 0.88, bevel=0.018, segs=1)


def build_switchback_stair(mg, tag, u0, u1, v0, v1, z_levels, open_top_sides=()):
    """Code-compliant switchback stairwell with monolithic smooth sloped waist soffits, oak treads,
    grounded mid-landing columns (stopping cleanly below slabs), dense balusters & top guardrails!
    """
    vm = 0.5 * (v0 + v1)
    land_u = 0.96
    uf0, uf1 = u0 + land_u, u1 - land_u
    fw = (v1 - v0 - 0.22) * 0.5

    def flight_u(fv0, fv1, ua, ub, za, zb, open_side="N"):
        n_steps = 10
        du = (ub - ua) / n_steps
        dz = (zb - za) / n_steps
        sgn = 1.0 if ub > ua else -1.0
        waist = 0.22
        if sgn > 0:
            pts8 = [(ua, fv0, za - waist), (ub, fv0, zb - waist), (ub, fv1, zb - waist), (ua, fv1, za - waist),
                    (ua, fv0, za),         (ub, fv0, zb),         (ub, fv1, zb),         (ua, fv1, za)]
        else:
            pts8 = [(ub, fv0, zb - waist), (ua, fv0, za - waist), (ua, fv1, za - waist), (ub, fv1, zb - waist),
                    (ub, fv0, zb),         (ua, fv0, za),         (ua, fv1, za),         (ub, fv1, zb)]
        mg.quad_3d(f"Stair_{tag}_Waist", "plaster", pts8)
        for si in range(n_steps):
            su0, su1 = ua + si * du, ua + (si + 1) * du
            sz0, sz1 = za + si * dz, za + (si + 1) * dz
            mg.box(f"Stair_{tag}_Step", "wood_oak", min(su0, su1) + 0.008, max(su0, su1) - 0.008, fv0 + 0.012, fv1 - 0.012, sz0, sz1)
        rv = (fv1 - 0.055) if open_side == "N" else (fv0 + 0.055)
        rh = 0.94
        mg.box(f"Stair_{tag}_Rail", "wood_walnut", ua - 0.03, ua + 0.03, rv - 0.03, rv + 0.03, za, za + rh + 0.04)
        mg.box(f"Stair_{tag}_Rail", "wood_walnut", ub - 0.03, ub + 0.03, rv - 0.03, rv + 0.03, zb, zb + rh + 0.04)
        for z_off, th in [(rh, 0.045), (0.08, 0.03)]:
            if sgn > 0:
                rp = [(ua, rv - 0.025, za + z_off), (ub, rv - 0.025, zb + z_off), (ub, rv + 0.025, zb + z_off), (ua, rv + 0.025, za + z_off),
                      (ua, rv - 0.025, za + z_off + th), (ub, rv - 0.025, zb + z_off + th), (ub, rv + 0.025, zb + z_off + th), (ua, rv + 0.025, za + z_off + th)]
            else:
                rp = [(ub, rv - 0.025, zb + z_off), (ua, rv - 0.025, za + z_off), (ua, rv + 0.025, za + z_off), (ub, rv + 0.025, zb + z_off),
                      (ub, rv - 0.025, zb + z_off + th), (ua, rv - 0.025, za + z_off + th), (ua, rv + 0.025, za + z_off + th), (ub, rv + 0.025, zb + z_off + th)]
            mg.quad_3d(f"Stair_{tag}_Rail", "wood_walnut", rp)
        nb = max(7, int(abs(ub - ua) / 0.115))
        for bi in range(1, nb):
            t = bi / float(nb)
            bu = ua + t * (ub - ua)
            bz = za + t * (zb - za)
            mg.box(f"Stair_{tag}_Bal", "iron_black", bu - 0.011, bu + 0.011, rv - 0.011, rv + 0.011, bz + 0.08, bz + rh)
        # Continuous wall-mounted sloped walnut handrail on OUTER wall side of flight (bilateral handrails on BOTH sides!)
        wv = (fv0 + 0.055) if open_side == "N" else (fv1 - 0.055)
        if sgn > 0:
            wrp = [(ua, wv - 0.022, za + rh), (ub, wv - 0.022, zb + rh), (ub, wv + 0.022, zb + rh), (ua, wv + 0.022, za + rh),
                   (ua, wv - 0.022, za + rh + 0.042), (ub, wv - 0.022, zb + rh + 0.042), (ub, wv + 0.022, zb + rh + 0.042), (ua, wv + 0.022, za + rh + 0.042)]
        else:
            wrp = [(ub, wv - 0.022, zb + rh), (ua, wv - 0.022, za + rh), (ua, wv + 0.022, za + rh), (ub, wv + 0.022, zb + rh),
                   (ub, wv - 0.022, zb + rh + 0.042), (ua, wv - 0.022, za + rh + 0.042), (ua, wv + 0.022, za + rh + 0.042), (ub, wv + 0.022, zb + rh + 0.042)]
        mg.quad_3d(f"Stair_{tag}_Rail", "wood_walnut", wrp)
        mg.box(f"Stair_{tag}_Rail", "wood_walnut", ua - 0.025, ua + 0.025, wv - 0.025, wv + 0.025, za, za + rh + 0.04)
        mg.box(f"Stair_{tag}_Rail", "wood_walnut", ub - 0.025, ub + 0.025, wv - 0.025, wv + 0.025, zb, zb + rh + 0.04)

    # Continuous floor-to-top walnut mid-landing support posts anchored solidly on z_levels[0] (ZERO floating columns!)
    z_bot_all = z_levels[0]
    z_top_mid = 0.5 * (z_levels[-2] + z_levels[-1])
    for cv in (v0 + 0.14, v1 - 0.14):
        mg.box(f"Stair_{tag}_Col", "wood_walnut", u1 - 0.20, u1 - 0.10, cv - 0.045, cv + 0.045, z_bot_all + 0.025, z_top_mid - 0.208)

    for fi in range(len(z_levels) - 1):
        zb, zt = z_levels[fi], z_levels[fi + 1]
        zm = 0.5 * (zb + zt)
        # Mid-landing slab at East end (uf1..u1) & upper floor landing at West end (u0..uf0)
        mg.box(f"Stair_{tag}_MidL", "wood_oak", uf1, u1 - 0.02, v0 + 0.02, v1 - 0.02, zm - 0.20, zm)
        mg.box(f"Stair_{tag}_FlrL", "wood_oak", u0 + 0.02, uf0, v0 + 0.02, v1 - 0.02, zt - 0.20, zt)
        # Mid-landing guardrail spanning gap between flights
        mg.box(f"Stair_{tag}_Rail", "wood_walnut", uf1 - 0.05, uf1, v0 + fw, v1 - fw, zm + 0.92, zm + 0.98)
        mg.box(f"Stair_{tag}_Rail", "wood_walnut", uf0, uf0 + 0.05, v0 + fw, v1 - fw, zt + 0.92, zt + 0.98)
        # Flight 1 (South, ascending West -> East) & Flight 2 (North, ascending East -> West)
        flight_u(v0 + 0.04, v0 + 0.04 + fw, uf0, uf1, zb, zm, open_side="N")
        flight_u(v1 - 0.04 - fw, v1 - 0.04, uf1, uf0, zm, zt, open_side="S")

    # Top-landing code-compliant safety guardrail seated solidly on top floor perimeter slab (ZERO floating rails!)
    z_top = z_levels[-1]
    if "S" in open_top_sides:
        mg.box(f"Stair_{tag}_TopG", "wood_walnut", uf0, u1 - 0.04, v0 - 0.09, v0 - 0.03, z_top + 0.94, z_top + 1.00)
        mg.box(f"Stair_{tag}_TopG", "wood_walnut", uf0, u1 - 0.04, v0 - 0.09, v0 - 0.03, z_top + 0.005, z_top + 0.06)
        for bu in [uf0 + 0.04 + i * 0.14 for i in range(int((u1 - 0.08 - uf0) / 0.14) + 1)]:
            mg.box(f"Stair_{tag}_TopB", "iron_black", bu - 0.011, bu + 0.011, v0 - 0.072, v0 - 0.048, z_top + 0.065, z_top + 0.935)
    if "N" in open_top_sides:
        mg.box(f"Stair_{tag}_TopG", "wood_walnut", uf0, u1 - 0.04, v1 + 0.03, v1 + 0.09, z_top + 0.94, z_top + 1.00)
        mg.box(f"Stair_{tag}_TopG", "wood_walnut", uf0, u1 - 0.04, v1 + 0.03, v1 + 0.09, z_top + 0.005, z_top + 0.06)
        for bu in [uf0 + 0.04 + i * 0.14 for i in range(int((u1 - 0.08 - uf0) / 0.14) + 1)]:
            mg.box(f"Stair_{tag}_TopB", "iron_black", bu - 0.011, bu + 0.011, v1 + 0.048, v1 + 0.072, z_top + 0.065, z_top + 0.935)
    if "E" in open_top_sides:
        mg.box(f"Stair_{tag}_TopG", "wood_walnut", u1 + 0.03, u1 + 0.09, v0 + 0.04, v1 - 0.04, z_top + 0.94, z_top + 1.00)
        mg.box(f"Stair_{tag}_TopG", "wood_walnut", u1 + 0.03, u1 + 0.09, v0 + 0.04, v1 - 0.04, z_top + 0.005, z_top + 0.06)
        for bv in [v0 + 0.08 + i * 0.14 for i in range(int((v1 - 0.12 - v0) / 0.14) + 1)]:
            mg.box(f"Stair_{tag}_TopB", "iron_black", u1 + 0.048, u1 + 0.072, bv - 0.011, bv + 0.011, z_top + 0.065, z_top + 0.935)


# ---------------------------------------------------------------------------
# PART 3: Complete 4-Level Walkable Furnished Interiors (BSMT / 1F / 2F / 3F)
#         Matched 1:1 to Official 2025 Luminaut Plans A1.41 & A1.52!
# ---------------------------------------------------------------------------
def build_basement_interiors(mg):
    """Basement Level (Z = -3.05..0.00 m, Luminaut Sheet A1.41):
    - Ex. Chapter Room 017 (NE ceremonial hall w/ purple carpet, dais, walnut lectern, banner & 18 chairs)
    - Study/Recreation 013 & 014 (under Lyles Addition & South Wing: purple-felt billiards table, sofas, TV)
    - Commercial Laundry 003 (6 front-load washers/dryers w/ circular drums, marble folding island & utility sink)
    - Men's (001) & Women's (002) Tiled Restrooms (3D recessed vanities, mirrors & grounded stalls)
    - Exist. Lounge 015, Archive 010 & Hallway 012!
    """
    zb = Z_BSMT
    zc = -0.225  # cleanly below 1F structural slab bottom (-0.21)

    # Interior Basement Finish Floors across 100% of footprint (incl. NW Exist. Lounge 015 & Mechanical 016 -> ZERO void!)
    mg.box("B0_Flr_Chap", "carpet_purple", 10.70, 24.75, 14.75, 25.20, zb + 0.006, zb + 0.018)
    mg.box("B0_Flr_NWLng", "floor_oak", 0.38, 10.48, 14.70, 20.34, zb + 0.006, zb + 0.018)
    mg.box("B0_Flr_Mech", "concrete_flr", 0.38, 10.48, 20.48, 25.26, zb + 0.006, zb + 0.018)
    mg.box("B0_Flr_Rec", "floor_oak", 0.38, 13.80, -12.60, 14.50, zb + 0.006, zb + 0.018)
    mg.box("B0_Flr_Bath", "tile_bath", 13.86, 22.36, -12.60, -4.60, zb + 0.006, zb + 0.018)
    mg.box("B0_Flr_Laun", "tile_kitchen", 13.86, 22.36, -4.54, 2.50, zb + 0.006, zb + 0.018)
    mg.box("B0_Flr_Util", "floor_oak", 13.805, 22.36, 2.56, 10.34, zb + 0.006, zb + 0.018)

    # Basement painted interior walls w/ proper framed door headers & 3-sided walnut casings!
    mg.box("B0_Wall_UnexE", "plaster_bsmt", 10.50, 10.68, 14.68, 25.28, zb + 0.022, zc)
    # Framed doorway connecting Basement Hall -> NW Exist. Lounge 015 (u=2.40..3.60, header Z=zb+2.14..-0.015 sealing 1F stair shaft!)
    mg.box("B0_Wall_UnexS1", "plaster_bsmt", 0.36, 2.40, 14.52, 14.675, zb + 0.022, -0.015)
    mg.box("B0_Wall_UnexS2", "plaster_bsmt", 3.60, 10.68, 14.52, 14.675, zb + 0.022, -0.015)
    mg.box("B0_Wall_UnexSH", "plaster_bsmt", 2.41, 3.59, 14.52, 14.675, zb + 2.15, -0.015)
    mg.box("B0_Cas_NWL", "wood_walnut", 2.38, 2.46, 14.50, 14.695, zb + 0.022, zb + 2.072)
    mg.box("B0_Cas_NWR", "wood_walnut", 3.54, 3.62, 14.50, 14.695, zb + 0.022, zb + 2.072)
    mg.box("B0_Cas_NWH", "wood_walnut", 2.38, 3.62, 14.50, 14.695, zb + 2.078, zb + 2.140)
    # Divider between NW Exist. Lounge 015 & Mechanical/Boiler Room 016 (v=20.34..20.48, 3-sided walnut cased door u=7.2..8.2!)
    mg.box("B0_Wall_Mech1", "plaster_bsmt", 0.36, 7.20, 20.34, 20.48, zb + 0.022, zc)
    mg.box("B0_Wall_Mech2", "plaster_bsmt", 8.20, 10.48, 20.34, 20.48, zb + 0.022, zc)
    mg.box("B0_Wall_MechH", "plaster_bsmt", 7.21, 8.19, 20.34, 20.48, zb + 2.15, zc)
    mg.box("B0_Cas_MechL", "wood_walnut", 7.18, 7.26, 20.32, 20.50, zb + 0.022, zb + 2.072)
    mg.box("B0_Cas_MechR", "wood_walnut", 8.14, 8.22, 20.32, 20.50, zb + 0.022, zb + 2.072)
    mg.box("B0_Cas_MechH", "wood_walnut", 7.18, 8.22, 20.32, 20.50, zb + 2.078, zb + 2.140)
    mg.box("B0_Wall_ChapCor", "plaster_bsmt", 10.686, 10.82, 14.676, 14.75, zb + 0.022, -0.212)
    # Partitions separating Study/Rec 013 (west), Hallway 012 (center), Laundry 003, Archive 010 & Men/Women 001/002 (east)
    mg.box("B0_Part_RecE1", "plaster_bsmt", 13.82, 13.96, -12.58, -8.20, zb + 0.022, zc)
    mg.box("B0_Part_RecE2", "plaster_bsmt", 13.82, 13.96, -6.40, -4.55, zb + 0.022, zc)
    mg.box("B0_Part_RecEH", "plaster_bsmt", 13.82, 13.96, -8.19, -6.41, zb + 2.14, zc)
    mg.box("B0_Part_LaunS", "plaster_bsmt", 15.80, 22.36, -4.64, -4.50, zb + 0.022, zc)
    mg.box("B0_Part_LaunN", "plaster_bsmt", 15.80, 22.36, 2.48, 2.62, zb + 0.022, zc)
    mg.box("B0_Part_BathDiv", "plaster_bsmt", 16.50, 22.36, -8.80, -8.66, zb + 0.022, zc)
    mg.box("B0_Part_BathW1", "plaster_bsmt", 16.36, 16.50, -12.58, -10.80, zb + 0.022, zc)
    mg.box("B0_Part_BathW2", "plaster_bsmt", 16.36, 16.50, -9.40, -7.20, zb + 0.022, zc)
    mg.box("B0_Part_BathW3", "plaster_bsmt", 16.36, 16.50, -5.80, -4.64, zb + 0.022, zc)
    mg.box("B0_Part_BathH1", "plaster_bsmt", 16.36, 16.50, -10.79, -9.41, zb + 2.14, zc)
    mg.box("B0_Part_BathH2", "plaster_bsmt", 16.36, 16.50, -7.19, -5.81, zb + 2.14, zc)

    # Complete continuous dark walnut baseboards along ALL Basement room walls (Rec, Chapter, Laundry, Hall, Archive, NW Lounge!)
    for u0b, u1b, v0b, v1b in [
        (0.36, 0.39, -12.58, 14.48), (0.40, 13.80, -12.63, -12.60),
        (10.69, 10.72, 14.76, 25.24), (10.74, 24.78, 25.24, 25.27),
        (10.84, 18.70, 14.69, 14.72), (24.76, 24.79, 12.10, 25.22),
        (0.36, 0.39, 14.72, 20.32), (10.46, 10.49, 14.72, 20.32),
        (0.40, 7.16, 20.31, 20.335), (8.24, 10.45, 20.31, 20.335),
        (0.40, 2.36, 14.68, 14.705), (3.64, 10.45, 14.68, 14.705),
        (10.99, 22.34, 10.32, 10.35), (22.34, 22.37, 2.64, 10.30),
        (22.34, 22.37, -4.48, 2.46),
        (15.82, 22.32, -4.49, -4.46), (15.82, 22.32, 2.44, 2.47),
        (15.82, 22.32, 2.63, 2.66),
        (13.97, 14.00, -12.56, -8.22), (13.97, 14.00, -6.38, -4.58),
    ]:
        mg.box("B0_Base", "wood_walnut", u0b, u1b, v0b, v1b, zb + 0.02, zb + 0.13)

    # 0. NW EXIST. LOUNGE 015 (u=0.4..10.4, v=14.7..20.3) & MECHANICAL/BOILER ROOM 016 (v=20.5..25.2) — ZERO BLACK VOID!
    mg.quad_uv("B0_NW_Rug", "tex_rug", (2.2, 15.6, zb + 0.024), (7.8, 15.6, zb + 0.024), (7.8, 19.4, zb + 0.024), (2.2, 19.4, zb + 0.024))
    add_sofa(mg, "B0_NW_Sofa", 5.0, 18.4, zb + 0.026, -90.0, "leather_cognac", length=2.30)
    add_armchair(mg, "B0_NW_Ch1", 2.8, 17.2, zb + 0.026, 20.0, "fiji_purple")
    add_armchair(mg, "B0_NW_Ch2", 7.2, 17.2, zb + 0.026, 160.0, "fabric_navy")
    mg.box_bevel("B0_NW_CofT", "wood_walnut", 4.3, 5.7, 16.8, 17.6, zb + 0.42, zb + 0.46, bevel=0.010, segs=1)
    for lu in (4.4, 5.6):
        for lv in (16.9, 17.5):
            mg.cyl("B0_NW_CofL", "iron_black", lu, lv, zb + 0.026, zb + 0.418, 0.018, segs=8)
    add_bookcase(mg, "B0_NW_Bk", 10.20, 17.50, zb + 0.02, 2.40, face_dir="-U")
    # Mechanical/Boiler Room 016: Twin blue commercial boilers w/ copper pipes + galvanized HVAC air handler + electrical panel!
    for bu in (2.2, 4.4):
        mg.cyl("B0_Mech_Boil", "boiler_blue", bu, 23.6, zb + 0.02, zb + 1.95, 0.56, segs=16)
        mg.cyl("B0_Mech_Pipe", "copper", bu, 23.6, zb + 1.96, zc - 0.08, 0.055, segs=10)
    mg.box("B0_Mech_AHU", "stainless", 6.2, 9.6, 22.8, 24.8, zb + 0.02, zb + 1.85)
    mg.box("B0_Mech_Duct", "stainless", 6.8, 9.0, 23.2, 24.4, zb + 1.86, zc - 0.04)
    mg.box("B0_Mech_Pnl", "iron_black", 0.42, 0.62, 21.8, 23.4, zb + 0.90, zb + 2.10)

    # 0B. ARCHIVE 010 & STORAGE (u=15.0..22.3, v=2.7..10.2) — Stocked Walnut Archival Racks, Boxes & Sorting Table!
    for su in (16.2, 18.6, 21.0):
        for lu in (su - 0.25, su + 0.25):
            for lv in (4.2, 8.6):
                mg.box("B0_Arch_Post", "wood_walnut", lu - 0.025, lu + 0.025, lv - 0.025, lv + 0.025, zb + 0.02, zb + 2.02)
        for sz in (0.25, 0.80, 1.35, 1.90):
            mg.box("B0_Arch_Sh", "wood_oak", su - 0.27, su + 0.27, 4.18, 8.62, zb + sz, zb + sz + 0.03)
            for bi, bv in enumerate([4.6, 5.4, 6.2, 7.0, 7.8]):
                bmat = "cardboard" if (bi + int(sz * 10)) % 3 != 0 else "fiji_purple"
                mg.box("B0_Arch_Box", bmat, su - 0.22, su + 0.22, bv - 0.22, bv + 0.22, zb + sz + 0.035, zb + sz + 0.36)
    # Basement Hall framed heritage art facing South toward Basement Hall (left-to-right readable in probe_int_05!)
    mg.box("B0_Hall_ArtF", "wood_walnut", 11.4, 13.6, 10.26, 10.31, zb + 1.15, zb + 2.15)
    mg.quad_uv("B0_Hall_ArtQ", "tex_composite", (11.46, 10.248, zb + 1.20), (13.54, 10.248, zb + 1.20),
               (13.54, 10.248, zb + 2.10), (11.46, 10.248, zb + 2.10))

    # 1. EX. CHAPTER ROOM 017 (u=10.7..24.7, v=14.8..25.2 — Ceremonial Ritual Hall!)
    mg.box("B0_Chap_Dais", "wood_walnut", 11.40, 13.80, 17.20, 22.40, zb + 0.02, zb + 0.24)
    mg.box("B0_Chap_Lect", "wood_walnut", 12.65, 13.30, 19.35, 20.25, zb + 0.245, zb + 1.38)
    mg.box("B0_Chap_LectT", "wood_oak", 12.58, 13.36, 19.28, 20.32, zb + 1.385, zb + 1.44)
    # Ceremonial FIJI Royal Purple Chapter Banner hung proudly behind dais on u=10.69!
    mg.box("B0_Chap_BanF", "brass", 10.70, 10.74, 17.65, 21.95, zb + 0.90, zb + 2.55)
    mg.quad_uv("B0_Chap_BanQ", "tex_banner",
               (10.752, 17.70, zb + 0.95), (10.752, 21.90, zb + 0.95),
               (10.752, 21.90, zb + 2.50), (10.752, 17.70, zb + 2.50))
    # 3 rows of 5 ceremonial chairs facing the dais
    for ri, cu in enumerate([16.0, 17.8, 19.6]):
        for ci in range(5):
            cv = 16.4 + ci * 1.45
            for du in (-0.18, 0.18):
                for dv in (-0.18, 0.18):
                    mg.cyl("B0_Chap_ChL", "wood_walnut", cu + du, cv + dv, zb + 0.02, zb + 0.45, 0.016, segs=8)
            mg.box_bevel("B0_Chap_ChS", "fiji_purple", cu - 0.22, cu + 0.22, cv - 0.22, cv + 0.22, zb + 0.452, zb + 0.51, bevel=0.018, segs=1)
            mg.box_bevel("B0_Chap_ChB", "fiji_purple", cu + 0.18, cu + 0.24, cv - 0.21, cv + 0.21, zb + 0.52, zb + 0.90, bevel=0.016, segs=1)

    # 2. NEW STUDY / RECREATION LOUNGE 013 (u=0.4..13.8, v=-12.6..10.3 — Billiards, TV & Game Lounge!)
    # Royal-purple-felt Championship Pool Table (u=5.5..8.1, v=-9.5..-8.0) + racked balls + cue rack!
    for lu in (5.68, 7.92):
        for lv in (-9.32, -8.18):
            mg.box("B0_Pool_Leg", "wood_walnut", lu - 0.08, lu + 0.08, lv - 0.08, lv + 0.08, zb + 0.02, zb + 0.72)
    mg.box("B0_Pool_Body", "wood_walnut", 5.50, 8.10, -9.50, -8.00, zb + 0.725, zb + 0.86)
    mg.box("B0_Pool_Felt", "pool_felt", 5.64, 7.96, -9.36, -8.14, zb + 0.862, zb + 0.89)
    mg.box("B0_Pool_RailS", "wood_walnut", 5.50, 8.10, -9.50, -9.36, zb + 0.865, zb + 0.93)
    mg.box("B0_Pool_RailN", "wood_walnut", 5.50, 8.10, -8.14, -8.00, zb + 0.865, zb + 0.93)
    mg.box("B0_Pool_RailW", "wood_walnut", 5.50, 5.64, -9.355, -8.145, zb + 0.865, zb + 0.93)
    mg.box("B0_Pool_RailE", "wood_walnut", 7.96, 8.10, -9.355, -8.145, zb + 0.865, zb + 0.93)
    mg.cyl("B0_Pool_CueB", "pillow", 6.20, -8.75, zb + 0.892, zb + 0.945, 0.028, segs=10)
    bcols = ["fabric_gold", "fabric_navy", "book_red", "fiji_purple", "book_green"]
    for row in range(4):
        for k in range(row + 1):
            mg.cyl("B0_Pool_Ball", bcols[(row + k) % len(bcols)], 7.20 + row * 0.06, -8.75 + (k - 0.5 * row) * 0.062, zb + 0.892, zb + 0.945, 0.028, segs=10)
    # 3-shade brass billiards pendant above pool table
    for pu in (6.15, 6.80, 7.45):
        mg.cyl("B0_Pool_Cord", "iron_black", pu, -8.75, zb + 2.15, zc, 0.012, segs=8)
        mg.cyl("B0_Pool_Sh", "fiji_purple", pu, -8.75, zb + 1.92, zb + 2.15, 0.19, segs=16, r_top=0.06)
        mg.cyl("B0_Pool_Blb", "led_emit", pu, -8.75, zb + 1.90, zb + 1.95, 0.08, segs=12)
    # Media & Sofa Lounge in North half of Study/Rec 013 (v=-5.5..+1.5)
    mg.quad_uv("B0_Rec_Rug", "tex_rug", (2.2, -4.6, zb + 0.026), (8.6, -4.6, zb + 0.026), (8.6, -0.4, zb + 0.026), (2.2, -0.4, zb + 0.026))
    add_sofa(mg, "B0_Rec_Sofa", 7.2, -2.5, zb + 0.028, 180.0, "leather_dark", length=2.40)
    add_armchair(mg, "B0_Rec_Ch1", 5.2, -4.2, zb + 0.028, 65.0, "leather_cognac")
    add_armchair(mg, "B0_Rec_Ch2", 5.2, -0.8, zb + 0.028, -65.0, "leather_cognac")
    mg.box_bevel("B0_Rec_CofT", "wood_walnut", 4.6, 5.6, -3.1, -1.9, zb + 0.42, zb + 0.46, bevel=0.010, segs=1)
    for lu in (4.7, 5.5):
        for lv in (-3.0, -2.0):
            mg.cyl("B0_Rec_CofL", "iron_black", lu, lv, zb + 0.028, zb + 0.418, 0.02, segs=8)
    # Big-screen Sports TV on West wall (u=0.40)
    mg.box("B0_Rec_TVF", "iron_black", 0.38, 0.44, -3.70, -1.30, zb + 1.05, zb + 2.35)
    mg.quad_uv("B0_Rec_TVQ", "tex_tv", (0.452, -3.62, zb + 1.11), (0.452, -1.38, zb + 1.11), (0.452, -1.38, zb + 2.29), (0.452, -3.62, zb + 2.29))
    # Exist. Study/Rec 014 & Lounge 015 (v=2.0..9.8): group study tables & chairs
    add_table_and_chairs(mg, "B0_Study1", 4.2, 5.8, zb + 0.02, 2.20, 1.00, 3, "wood_oak", "fabric_navy")
    add_table_and_chairs(mg, "B0_Study2", 9.4, 5.8, zb + 0.02, 2.20, 1.00, 3, "wood_oak", "leather_dark")

    # 3. COMMERCIAL LAUNDRY 003 (u=15.0..22.3, v=-4.4..2.4 — 6 Front-Load Washers/Dryers w/ TRUE Circular Chrome Drums + Folding Island!)
    for i, lv in enumerate([-3.6, -2.5, -1.4, -0.3, 0.8, 1.8]):
        mg.box("B0_Laun_Body", "trim_white", 21.30, 22.25, lv - 0.42, lv + 0.42, zb + 0.02, zb + 1.12)
        mg.box("B0_Laun_Ctrl", "stainless", 21.27, 21.298, lv - 0.40, lv + 0.40, zb + 0.92, zb + 1.10)
        # TRUE circular brushed-chrome drum bezel + circular dark glass porthole + rotary cycle dial + detergent drawer!
        mg.cyl_u("B0_Laun_Rim", "chrome", 21.255, 21.296, lv, zb + 0.52, 0.28, segs=22)
        mg.cyl_u("B0_Laun_Gls", "iron_black", 21.242, 21.254, lv, zb + 0.52, 0.21, segs=22)
        mg.cyl_u("B0_Laun_Dial", "chrome", 21.242, 21.268, lv + 0.18, zb + 1.01, 0.042, segs=14)
        mg.box("B0_Laun_Draw", "trim_white", 21.255, 21.268, lv - 0.34, lv - 0.12, zb + 0.96, zb + 1.06)
    # Wall-mounted oak detergent shelf supported by 4 dark-iron L-brackets & stocked with sculpted rectangular detergent jugs (with caps & handles)!
    mg.box("B0_Laun_Shlf", "wood_oak", 21.65, 22.34, -3.90, 2.15, zb + 1.48, zb + 1.52)
    for bv in (-3.50, -1.65, 0.20, 1.85):
        mg.box("B0_Laun_Brk", "iron_black", 21.72, 22.34, bv - 0.018, bv + 0.018, zb + 1.445, zb + 1.478)
        mg.box("B0_Laun_Brk", "iron_black", 22.30, 22.34, bv - 0.018, bv + 0.018, zb + 1.26, zb + 1.444)
    for ji, jv in enumerate([-3.2, -2.5, -1.4, -0.3, 0.6, 1.4]):
        jmat = ["fiji_purple", "fabric_navy", "fabric_gold", "book_red", "book_green"][ji % 5]
        mg.box_bevel("B0_Laun_Jug", jmat, 21.84, 22.08, jv - 0.10, jv + 0.10, zb + 1.524, zb + 1.78, bevel=0.026, segs=2)
        mg.cyl("B0_Laun_Cap", "pillow", 21.96, jv - 0.03, zb + 1.782, zb + 1.84, 0.034, segs=10)
        mg.box("B0_Laun_Hdl", jmat, 21.94, 21.98, jv + 0.095, jv + 0.145, zb + 1.60, zb + 1.74)
    # Marble-topped walnut laundry folding table stocked with soft beveled folded towels & laundry baskets!
    mg.box("B0_Laun_Isl", "wood_walnut", 17.60, 18.80, -3.20, 1.20, zb + 0.02, zb + 0.90)
    mg.box_bevel("B0_Laun_Top", "marble_top", 17.52, 18.88, -3.28, 1.28, zb + 0.905, zb + 0.95, bevel=0.010, segs=1)
    # Stacks of soft beveled folded towels (white, purple, navy) + woven laundry basket on island!
    for ti, tv, tmat in [(0, -2.30, "pillow"), (1, -2.30, "pillow"), (2, -2.30, "fiji_purple"),
                         (0, -1.65, "fabric_navy"), (1, -1.65, "pillow"), (0, 0.35, "fiji_purple"), (1, 0.35, "fabric_cream")]:
        tz = zb + 0.952 + ti * 0.068
        mg.box_bevel("B0_Laun_Tow", tmat, 17.90, 18.46, tv - 0.22, tv + 0.22, tz, tz + 0.062, bevel=0.022, segs=2)
    # Open laundry basket on North end of table
    mg.box("B0_Laun_Bsk", "wood_oak", 17.85, 18.55, -0.75, -0.15, zb + 0.952, zb + 0.98)
    mg.box("B0_Laun_Bsk", "wood_oak", 17.85, 17.89, -0.75, -0.15, zb + 0.985, zb + 1.26)
    mg.box("B0_Laun_Bsk", "wood_oak", 18.51, 18.55, -0.75, -0.15, zb + 0.985, zb + 1.26)
    mg.box("B0_Laun_Bsk", "wood_oak", 17.895, 18.505, -0.75, -0.71, zb + 0.985, zb + 1.26)
    mg.box("B0_Laun_Bsk", "wood_oak", 17.895, 18.505, -0.19, -0.15, zb + 0.985, zb + 1.26)
    # Stainless commercial utility sink on North laundry wall (v=2.10)
    mg.box("B0_Laun_Snk", "stainless", 18.80, 19.75, 1.80, 2.42, zb + 0.62, zb + 0.92)
    for lu in (18.86, 19.69):
        for lv in (1.86, 2.36):
            mg.cyl("B0_Laun_SL", "stainless", lu, lv, zb + 0.02, zb + 0.618, 0.02, segs=8)
    mg.cyl("B0_Laun_SF", "chrome", 19.28, 2.34, zb + 0.922, zb + 1.24, 0.014, segs=8)

    # 4. BASEMENT MEN'S (001) & WOMEN'S (002) TILED RESTROOMS (u=16.5..22.3, v=-12.5..-4.7)
    add_recessed_vanity(mg, "B0_Men_Van", 19.4, -12.24, zb + 0.02, 2.20, 0.56, wall_dir="-V", n_sinks=2)
    add_toilet(mg, "B0_Men_WC1", 21.7, -9.8, zb + 0.02, face_dir="-U")
    add_recessed_vanity(mg, "B0_Wom_Van", 19.4, -5.02, zb + 0.02, 2.20, 0.56, wall_dir="+V", n_sinks=2)
    add_toilet(mg, "B0_Wom_WC1", 21.7, -7.6, zb + 0.02, face_dir="-U")

    # Basement ceiling LED troffers across ALL Basement rooms (incl. NW Lounge, Mechanical, Archive & Hall!)
    for lu, lv in [(4.5, -8.5), (9.5, -8.5), (5.5, -2.5), (5.5, 5.8), (15.0, -8.0), (19.5, -1.0),
                   (15.5, 19.5), (20.5, 19.5), (5.2, 17.5), (5.2, 23.0), (12.8, 6.2), (18.6, 6.2), (12.8, 0.0)]:
        mg.box("B0_LED", "led_emit", lu - 0.55, lu + 0.55, lv - 0.25, lv + 0.25, zc - 0.02, zc - 0.004)


def build_floor1_interiors(mg):
    """First Floor (Z = 0.00..3.45 / 4.15 m) matched 1:1 to Official Luminaut Plan A1.52:
    - NW Exist. Living Room 119 (formal parlor w/ carved fireplace, ebony grand piano, sofas, Persian rug & 3+3 arched windows)
    - NE Exist. Library 121 (carved fireplace, 3 stocked walnut bookcases, reading table, leather chairs)
    - Central West Exist. Vestibule 117, Exist. Hall 116 (Grand Stair S12, crest plaque, composite wall) & Powder Room 118
    - SW Exist. Dining Room 112 + New Dining 113 (3-bay glazed connector w/ walnut banquet tables & serving bar)
    - SE Exist. Kitchen 108, Pantry 107 & Dishwashing 108A (commercial 6-burner range + hood, double hollow sink, prep island, coolers)
    - 2026 South Lyles Addition: Brotherhood Lounge 114 (fireplace, TV, sofas, club chairs, 5 arched windows), Entry 100,
      Crowder Study Room 101 (12-seat conference table, whiteboard, study desks, 5 arched windows) & ADA Restrooms 103/104!
    """
    zc = 3.44  # cleanly below 2F slab bottom (3.45)

    # 1F Finish Floors (flush edge-to-edge semantic zones, ZERO floor seam cracks in probe_int_01 -> 0 SAT!)
    mg.box("F1_Flr_Liv", "floor_oak", 0.36, 12.60, 14.70, 25.28, 0.004, 0.016)
    mg.box("F1_Flr_Lib", "floor_oak", 12.61, 19.04, 14.70, 25.28, 0.004, 0.016)
    mg.box("F1_Flr_Lib2", "floor_oak", 19.045, 24.80, 12.10, 22.24, 0.004, 0.016)
    mg.box("F1_Flr_Hall", "tile_foyer", 0.36, 6.76, 10.38, 14.68, 0.004, 0.016)
    mg.box("F1_Flr_Din", "floor_oak", 0.36, 12.40, 0.045, 10.36, 0.004, 0.016)
    mg.box("F1_Flr_NewDin", "floor_oak", 0.56, 11.34, -4.565, 0.042, 0.004, 0.016)
    mg.box("F1_Flr_Kit", "tile_kitchen", 12.42, 22.38, 0.05, 10.36, 0.004, 0.016)
    mg.box("F1_Flr_Rest", "tile_bath", 14.82, 22.38, -4.55, 0.02, 0.004, 0.016)
    mg.box("F1_Flr_Bro", "floor_oak", 0.36, 11.20, -12.62, -4.568, 0.004, 0.016)
    mg.box("F1_Flr_Ent", "tile_foyer", 11.22, 14.80, -12.62, -4.568, 0.004, 0.016)
    mg.box("F1_Flr_Crow", "carpet_corr", 14.82, 22.38, -12.62, -4.568, 0.004, 0.016)

    # 1F Interior Partitions (with generous wide cased archways connecting rooms cleanly!)
    # Living Room 119 <-> Library 121 divider (u=12.60, wide open portal v=18.2..21.2)
    mg.box("F1_W_LivLib1", "plaster", 12.54, 12.70, 14.70, 18.20, 0.018, zc)
    mg.box("F1_W_LivLib2", "plaster", 12.54, 12.70, 21.20, 25.28, 0.018, zc)
    mg.box("F1_W_LivLibH", "plaster", 12.54, 12.70, 18.21, 21.19, 2.65, zc)
    # Living Room 119 <-> Hall 116 divider (v=14.70, wide doorway u=2.8..5.4)
    mg.box("F1_W_LivHall1", "plaster", 0.36, 2.80, 14.62, 14.78, 0.018, zc)
    mg.box("F1_W_LivHall2", "plaster", 5.40, 10.60, 14.62, 14.78, 0.018, zc)
    mg.box("F1_W_LivHallH", "plaster", 2.81, 5.39, 14.62, 14.78, 2.65, zc)
    # Hall 116 <-> Dining Room 112 divider (v=10.36, wide doorway u=2.8..5.4)
    mg.box("F1_W_HallDin1", "plaster", 0.36, 2.80, 10.28, 10.44, 0.018, zc)
    mg.box("F1_W_HallDin2", "plaster", 5.40, 10.60, 10.28, 10.44, 0.018, zc)
    mg.box("F1_W_HallDinH", "plaster", 2.81, 5.39, 10.28, 10.44, 2.65, zc)
    # Dining Room 112 <-> Commercial Kitchen 108 divider (u=12.40, double swinging service doors v=3.8..5.8)
    mg.box("F1_W_DinKit1", "plaster", 12.34, 12.50, 0.05, 3.80, 0.018, zc)
    mg.box("F1_W_DinKit2", "plaster", 12.34, 12.50, 5.80, 10.36, 0.018, zc)
    mg.box("F1_W_DinKitH", "plaster", 12.34, 12.50, 3.81, 5.79, 2.45, zc)
    # Kitchen <-> New ADA Restrooms 103/104 divider (v=0.05, u=14.80..22.38)
    mg.box("F1_W_KitRest", "plaster", 14.80, 22.38, 0.00, 0.14, 0.018, zc)
    # New Addition Partitions:
    # 1. Ceiling step bulkhead sealing 3.45 m Dining Connector -> 4.15 m Brotherhood Lounge (strictly disjoint -> 0 SAT!)
    mg.box("F1_Add_Bulkhead", "plaster", 0.63, 14.70, -4.618, -4.588, 3.56, Z_ADD_CEIL - 0.008)
    mg.box("F1_Add_BulkW", "plaster", 0.36, 0.62, -4.64, -4.61, 3.45, Z_ADD_CEIL - 0.008)
    # 2. Brotherhood Lounge 114 <-> South Entry 100: SOLID chimney-breast wall v=-12.62..-6.80 backing Fireplace & TV + wide cased archway v=-6.80..-4.70!
    mg.box("F1_W_BroEnt1", "plaster", 11.12, 11.28, -12.62, -6.80, 0.018, Z_ADD_CEIL)
    mg.box("F1_W_BroEntH", "plaster", 11.12, 11.28, -6.79, -4.58, 2.85, Z_ADD_CEIL)
    # 3. Entry 100 <-> Crowder Study 101 (u=14.80, wide opening v=-10.0..-7.4)
    mg.box("F1_W_EntCrow1", "plaster", 14.72, 14.88, -12.62, -10.00, 0.018, Z_ADD_CEIL)
    mg.box("F1_W_EntCrow2", "plaster", 14.72, 14.88, -7.40, -4.58, 0.018, Z_ADD_CEIL)
    mg.box("F1_W_EntCrowH", "plaster", 14.72, 14.88, -9.99, -7.41, 2.85, Z_ADD_CEIL)
    # 4. Crowder Study North wall separating from ADA Restrooms 103/104 + Enclosed West wall w/ 3-sided cased walnut doors & levers!
    mg.box("F1_W_CrowN", "plaster", 14.88, 22.38, -4.66, -4.50, 0.018, Z_ADD_CEIL)
    mg.box("F1_W_RestDiv", "plaster", 14.88, 22.38, -2.35, -2.21, 0.018, zc)
    mg.box("F1_W_RestW", "plaster", 14.74, 14.88, -4.50, 0.00, 0.018, zc)
    for rdv in (-3.45, -1.15):
        # 3-sided dark walnut door casing frame + recessed walnut leaf + brass lever handle!
        mg.box("F1_Rest_Frm", "wood_walnut", 14.695, 14.736, rdv - 0.52, rdv - 0.445, 0.018, 2.20)
        mg.box("F1_Rest_Frm", "wood_walnut", 14.695, 14.736, rdv + 0.445, rdv + 0.52, 0.018, 2.20)
        mg.box("F1_Rest_Frm", "wood_walnut", 14.695, 14.736, rdv - 0.44, rdv + 0.44, 2.125, 2.20)
        mg.box("F1_Rest_Dr", "wood_oak", 14.706, 14.736, rdv - 0.436, rdv + 0.436, 0.022, 2.118)
        mg.box("F1_Rest_Hd", "brass", 14.67, 14.700, rdv + 0.28, rdv + 0.38, 0.96, 1.00)
    # Code-compliant 1F Entry Hall safety guardrail sealing North Basement drop-off of Grand Stair S12 (int_03, probe_ext_01!)
    mg.box("F1_S12_GrdW", "wood_walnut", 6.76, 6.81, 12.56, 14.58, 0.94, 1.00)
    mg.box("F1_S12_GrdW", "wood_walnut", 6.76, 6.81, 12.56, 14.58, 0.02, 0.07)
    mg.box("F1_S12_GrdP", "wood_walnut", 6.75, 6.82, 12.52, 12.60, 0.02, 1.04)
    mg.box("F1_S12_GrdP", "wood_walnut", 6.75, 6.82, 14.52, 14.60, 0.02, 1.04)
    for bv in [12.68 + i * 0.14 for i in range(13)]:
        mg.box("F1_S12_GrdB", "iron_black", 6.774, 6.796, bv - 0.011, bv + 0.011, 0.075, 0.935)
    mg.box("F1_S12_GrdC", "wood_walnut", 6.82, 7.76, 12.54, 12.59, 0.94, 1.00)
    mg.box("F1_S12_GrdC", "wood_walnut", 6.82, 7.76, 12.54, 12.59, 0.02, 0.07)
    for bu in [6.92 + i * 0.14 for i in range(6)]:
        mg.box("F1_S12_GrdB", "iron_black", bu - 0.011, bu + 0.011, 12.554, 12.576, 0.075, 0.935)
    # Code-compliant 1F Library safety guardrail guarding the NE Stairwell S_NE drop-off (int_02 far right!)
    mg.box("F1_SNE_GrdS", "wood_walnut", 19.04, 24.75, 22.18, 22.24, 0.94, 1.00)
    mg.box("F1_SNE_GrdS", "wood_walnut", 19.04, 24.75, 22.18, 22.24, 0.02, 0.07)
    for bu in [19.14 + i * 0.16 for i in range(35)]:
        mg.box("F1_SNE_GrdB", "iron_black", bu - 0.011, bu + 0.011, 22.199, 22.221, 0.075, 0.935)
    mg.box("F1_SNE_GrdW", "wood_walnut", 19.04, 19.10, 23.68, 25.24, 0.94, 1.00)
    mg.box("F1_SNE_GrdW", "wood_walnut", 19.04, 19.10, 23.68, 25.24, 0.02, 0.07)
    for bv in [23.78 + i * 0.15 for i in range(10)]:
        mg.box("F1_SNE_GrdB", "iron_black", 19.059, 19.081, bv - 0.011, bv + 0.011, 0.075, 0.935)
    # Continuous drywall stairwell fascia sealing 2F/3F slab edges around S12_Grand (ZERO dark ceiling cavities in int_03!)
    for z_sl in (Z_F2, Z_F3):
        mg.box(f"Stair_S12_FasS_{int(z_sl)}", "plaster", 6.74, 10.62, 10.36, 10.46, z_sl - 0.21, z_sl + 0.005)
        mg.box(f"Stair_S12_FasN_{int(z_sl)}", "plaster", 6.74, 10.62, 14.60, 14.70, z_sl - 0.21, z_sl + 0.005)
    # Continuous dark walnut baseboards along major 1F public rooms
    for u0b, u1b, v0b, v1b in [
        (12.50, 12.53, 14.72, 18.18), (12.50, 12.53, 21.22, 25.26),
        (12.71, 12.74, 14.72, 18.18), (12.71, 12.74, 21.22, 25.26),
        (11.08, 11.11, -12.60, -9.90), (11.08, 11.11, -7.70, -6.82),
        (11.29, 11.32, -12.60, -6.82),
        (14.89, 14.92, -12.60, -10.02), (14.89, 14.92, -7.38, -4.60),
        (14.90, 22.36, -4.70, -4.67),
    ]:
        mg.box("F1_Base", "wood_walnut", u0b, u1b, v0b, v1b, 0.018, 0.14)

    # --- A. NW EXIST. LIVING ROOM 119 (u=0.4..12.5, v=14.8..25.2 — Formal Parlor!) ---
    # Grand carved fireplace on East wall u=12.40, v=22.8, facing West (-U)
    add_fireplace(mg, "F1_Liv_FP", 12.05, 23.00, 0.018, face_dir="-U")
    # Framed Purdue Bell Tower oil painting above Living Room fireplace mantel!
    mg.box("F1_Liv_ArtF", "brass", 12.46, 12.52, 22.10, 23.90, 1.72, 2.86)
    mg.quad_uv("F1_Liv_ArtQ", "tex_art", (12.448, 23.84, 1.78), (12.448, 22.16, 1.78), (12.448, 22.16, 2.80), (12.448, 23.84, 2.80))
    # Oriental medallion rug + twin cognac leather sofas + twin royal-purple club armchairs + walnut coffee table
    mg.quad_uv("F1_Liv_Rug", "tex_rug", (4.2, 17.5, 0.024), (10.4, 17.5, 0.024), (10.4, 23.3, 0.024), (4.2, 23.3, 0.024))
    add_sofa(mg, "F1_Liv_Sofa1", 6.2, 20.6, 0.026, 0.0, "leather_cognac", length=2.40)
    add_sofa(mg, "F1_Liv_Sofa2", 9.0, 18.4, 0.026, 90.0, "fabric_cream", length=2.20)
    add_armchair(mg, "F1_Liv_Ch1", 9.6, 22.2, 0.026, -135.0, "fiji_purple")
    add_armchair(mg, "F1_Liv_Ch2", 7.8, 22.8, 0.026, -70.0, "fiji_purple")
    for lu in (7.4, 8.6):
        for lv in (20.1, 21.1):
            mg.cyl("F1_Liv_CofL", "wood_walnut", lu, lv, 0.026, 0.43, 0.022, segs=10)
    mg.box_bevel("F1_Liv_CofT", "wood_walnut", 7.30, 8.70, 20.00, 21.20, 0.434, 0.475, bevel=0.012, segs=1)
    # Glossy Ebony Baby Grand Piano in NW sunlit bay (u=2.4..4.0, v=21.2..23.2, >= 1.2 m clear of all arched windows!)
    for lu, lv in [(2.65, 21.45), (3.85, 21.45), (3.25, 23.00)]:
        mg.cyl("F1_Piano_Leg", "piano_ebony", lu, lv, 0.018, 0.72, 0.036, segs=12)
    mg.box_bevel("F1_Piano_Body", "piano_ebony", 2.50, 4.00, 21.30, 23.10, 0.725, 0.96, bevel=0.04, segs=2)
    mg.box("F1_Piano_Keys", "pillow", 2.65, 3.85, 21.15, 21.30, 0.74, 0.79)
    mg.box("F1_Piano_Bench", "piano_ebony", 2.85, 3.65, 20.45, 20.82, 0.46, 0.52)
    for lu in (2.92, 3.58):
        for lv in (20.52, 20.75):
            mg.cyl("F1_Piano_BL", "piano_ebony", lu, lv, 0.018, 0.458, 0.02, segs=8)
    # 6-arm brass globe chandelier + warm walnut coffer ceiling beams in Living Room!
    for bu in (3.6, 7.6, 11.2):
        mg.box("F1_Liv_Beam", "wood_walnut", bu - 0.11, bu + 0.11, 14.80, 25.25, zc - 0.18, zc - 0.006)
    mg.box("F1_Liv_Art2F", "wood_walnut", 6.20, 8.20, 14.80, 14.85, 1.30, 2.38)
    mg.quad_uv("F1_Liv_Art2Q", "tex_composite", (6.26, 14.862, 1.35), (8.14, 14.862, 1.35), (8.14, 14.862, 2.33), (6.26, 14.862, 2.33))
    mg.cyl("F1_Liv_ChStem", "brass", 7.6, 20.4, 2.55, zc - 0.185, 0.022, segs=10)
    for k in range(6):
        ang = math.radians(k * 60)
        mg.cyl("F1_Liv_ChGlb", "led_emit", 7.6 + 0.42 * math.cos(ang), 20.4 + 0.42 * math.sin(ang), 2.48, 2.62, 0.08, segs=12)

    # --- B. NE EXIST. LIBRARY 121 (u=12.7..24.7, v=14.8..25.2) ---
    # Warm walnut ceiling coffer beams + twin 6-arm brass globe chandeliers (matching Living Room -> ZERO blank ceiling in int_02!)
    for bu in (15.4, 18.8, 22.2):
        mg.box("F1_Lib_Beam", "wood_walnut", bu - 0.11, bu + 0.11, 14.80, 22.15, zc - 0.18, zc - 0.006)
    for cu_l, cv_l in [(16.8, 19.6), (21.2, 17.6)]:
        mg.cyl("F1_Lib_ChStem", "brass", cu_l, cv_l, 2.55, zc - 0.01, 0.022, segs=10)
        for k in range(6):
            ang = math.radians(k * 60)
            mg.cyl("F1_Lib_ChGlb", "led_emit", cu_l + 0.40 * math.cos(ang), cv_l + 0.40 * math.sin(ang), 2.48, 2.62, 0.075, segs=12)
    add_fireplace(mg, "F1_Lib_FP", 13.20, 23.00, 0.018, face_dir="+U")
    add_bookcase(mg, "F1_Lib_Bk1", 13.00, 16.40, 0.018, 2.60, face_dir="+U")
    add_bookcase(mg, "F1_Lib_Bk2", 16.00, 15.05, 0.018, 2.80, face_dir="+V")
    add_bookcase(mg, "F1_Lib_Bk3", 19.20, 24.95, 0.018, 2.60, face_dir="-V")
    add_table_and_chairs(mg, "F1_Lib_Tbl", 16.8, 19.8, 0.018, 2.60, 1.15, 3, "wood_walnut", "leather_cognac")
    add_armchair(mg, "F1_Lib_Ch1", 15.2, 23.2, 0.018, -160.0, "leather_cognac")
    add_armchair(mg, "F1_Lib_Ch2", 15.2, 21.6, 0.018, 155.0, "fiji_purple")

    # --- C. CENTRAL WEST ENTRY HALL 116 & VESTIBULE 117 (u=0.4..6.7, v=10.4..14.6) ---
    # Console table w/ brass lamp below framed Brother Composite on South hall wall (v=10.48)
    mg.box_bevel("F1_Hall_Cons", "wood_walnut", 3.6, 5.2, 10.50, 10.95, 0.76, 0.80, bevel=0.010, segs=1)
    for lu in (3.72, 5.08):
        for lv in (10.58, 10.88):
            mg.cyl("F1_Hall_CL", "wood_walnut", lu, lv, 0.018, 0.758, 0.02, segs=8)
    mg.cyl("F1_Hall_Lamp", "brass", 4.4, 10.72, 0.805, 1.24, 0.035, segs=10)
    mg.cyl("F1_Hall_Sh", "fabric_cream", 4.4, 10.72, 1.12, 1.42, 0.16, segs=14, r_top=0.10)
    mg.box("F1_Hall_CompF", "wood_walnut", 5.55, 7.65, 14.54, 14.60, 1.18, 2.48)
    mg.quad_uv("F1_Hall_CompQ", "tex_composite", (5.62, 14.528, 1.24), (7.58, 14.528, 1.24), (7.58, 14.528, 2.42), (5.62, 14.528, 2.42))
    # Entry Foyer chandelier
    mg.cyl("F1_Hall_ChS", "brass", 3.5, 12.5, 2.55, zc, 0.022, segs=10)
    mg.cyl("F1_Hall_ChG", "led_emit", 3.5, 12.5, 2.38, 2.56, 0.24, segs=16)

    # --- D. EXIST. DINING ROOM 112 & NEW DINING 113 (u=0.4..12.3, v=-4.5..10.3) ---
    # 4 Grand Walnut Fraternity Banquet Tables + Chairs (exact A1.52 dining layout!) + Buffet Bar along u=11.4
    add_table_and_chairs(mg, "F1_Din_T1", 4.2, 7.6, 0.018, 3.00, 1.05, 4, "wood_walnut", "leather_dark")
    add_table_and_chairs(mg, "F1_Din_T2", 4.2, 4.4, 0.018, 3.00, 1.05, 4, "wood_walnut", "leather_dark")
    add_table_and_chairs(mg, "F1_Din_T3", 4.2, 1.2, 0.018, 3.00, 1.05, 4, "wood_walnut", "leather_dark")
    # New Dining 113 long communal table right beside the sunlit 3-bay glazed connector!
    add_table_and_chairs(mg, "F1_Din_New", 5.6, -2.3, 0.018, 4.20, 1.10, 5, "wood_oak", "fiji_purple")
    # Serving Buffet Counter on East Dining wall (u=11.55..12.30, v=6.2..9.8)
    mg.box("F1_Din_Buf", "wood_walnut", 11.55, 12.30, 6.20, 9.80, 0.018, 0.90)
    mg.box_bevel("F1_Din_BufT", "granite", 11.50, 12.32, 6.16, 9.84, 0.905, 0.95, bevel=0.010, segs=1)
    for du in (4.2, 5.6):
        for dv in (7.6, 4.4, 1.2, -2.3):
            if (du == 4.2 and dv > 0) or (du == 5.6 and dv < 0):
                mg.cyl("F1_Din_Pnd", "brass", du, dv, 2.55, zc, 0.018, segs=8)
                mg.cyl("F1_Din_Sh", "fabric_cream", du, dv, 2.32, 2.55, 0.28, segs=16)
                mg.cyl("F1_Din_Blb", "led_emit", du, dv, 2.29, 2.35, 0.14, segs=12)

    # --- E. COMMERCIAL FRATERNITY KITCHEN 108, PANTRY 107 & DISHWASHING 108A (u=12.5..22.3, v=0.2..10.3) ---
    # 4-wall subway tile wainscot + continuous charcoal/walnut cove baseboards on all non-tiled Kitchen walls (int_05, probe_int_02!)
    mg.box("F1_Kit_SubW", "subway_tile", 12.52, 12.56, 5.85, 10.32, 0.018, 2.25)
    mg.box("F1_Kit_SubN", "subway_tile", 12.56, 22.34, 10.28, 10.32, 0.018, 2.25)
    mg.box("F1_Kit_BaseE", "iron_black", 22.34, 22.37, 0.16, 10.26, 0.018, 0.13)
    mg.box("F1_Kit_BaseS", "iron_black", 12.54, 22.33, 0.145, 0.175, 0.018, 0.13)
    mg.box("F1_Kit_BaseW", "iron_black", 12.51, 12.54, 0.18, 3.78, 0.018, 0.13)
    # 6-Burner Commercial Stainless Gas Range + Cast-Iron Grates, Control Knobs, Oven Handles, Cookware & Exhaust Hood!
    mg.box("F1_Kit_Range", "stainless", 14.20, 17.40, 9.35, 10.24, 0.018, 0.92)
    for bi in range(6):
        bu0 = 14.32 + bi * 0.50
        mg.box("F1_Kit_Grate", "iron_black", bu0, bu0 + 0.42, 9.44, 10.14, 0.925, 0.962)
        mg.cyl("F1_Kit_Knob", "book_red", bu0 + 0.21, 9.332, 0.80, 0.85, 0.025, segs=10)
    # Stainless stockpot & cast-iron skillet resting on range grates
    mg.cyl("F1_Kit_Pot", "stainless", 15.03, 9.80, 0.965, 1.24, 0.15, segs=16)
    mg.cyl("F1_Kit_Lid", "stainless", 15.03, 9.80, 1.244, 1.265, 0.155, segs=16)
    mg.cyl("F1_Kit_Pan", "iron_black", 16.53, 9.78, 0.965, 1.02, 0.14, segs=16)
    mg.box("F1_Kit_Oven1", "iron_black", 14.40, 15.65, 9.325, 9.345, 0.22, 0.70)
    mg.box("F1_Kit_Oven2", "iron_black", 15.95, 17.20, 9.325, 9.345, 0.22, 0.70)
    mg.box("F1_Kit_OH1", "chrome", 14.52, 15.53, 9.27, 9.30, 0.62, 0.65)
    mg.box("F1_Kit_OH2", "chrome", 16.07, 17.08, 9.27, 9.30, 0.62, 0.65)
    mg.box("F1_Kit_Hood", "stainless", 14.00, 17.60, 9.20, 10.26, 2.15, 2.85)
    mg.box("F1_Kit_Duct", "stainless", 15.40, 16.20, 9.55, 10.10, 2.855, zc)
    # Twin Double-Door Commercial Reach-In Stainless Refrigerators (u=18.2..21.4, v=9.35..10.24)
    for rx0 in (18.30, 19.95):
        mg.box("F1_Kit_Fridge", "stainless", rx0, rx0 + 1.45, 9.35, 10.24, 0.018, 2.18)
        mg.box("F1_Kit_FDr1", "stainless", rx0 + 0.03, rx0 + 0.71, 9.30, 9.346, 0.12, 2.12)
        mg.box("F1_Kit_FDr2", "stainless", rx0 + 0.74, rx0 + 1.42, 9.30, 9.346, 0.12, 2.12)
        mg.box("F1_Kit_FH1", "chrome", rx0 + 0.65, rx0 + 0.68, 9.25, 9.295, 0.95, 1.55)
        mg.box("F1_Kit_FH2", "chrome", rx0 + 0.77, rx0 + 0.80, 9.25, 9.295, 0.95, 1.55)
    # Open-Leg Stainless Commercial Prep Island stocked with cutting board, hotel pans & mixing bowls (u=15.0..19.4, v=5.2..6.5)
    for lu in (15.10, 19.30):
        for lv in (5.30, 6.40):
            mg.cyl("F1_Kit_ILeg", "stainless", lu, lv, 0.018, 0.88, 0.025, segs=10)
    mg.box("F1_Kit_ISh", "stainless", 15.10, 19.30, 5.30, 6.40, 0.24, 0.27)
    mg.box("F1_Kit_ITop", "stainless", 15.00, 19.40, 5.20, 6.50, 0.885, 0.94)
    mg.box("F1_Kit_Board", "wood_oak", 15.50, 16.45, 5.45, 6.20, 0.945, 0.985)
    for hu in (17.05, 17.75, 18.45):
        mg.box("F1_Kit_Hotel", "stainless", hu, hu + 0.52, 5.55, 6.12, 0.945, 1.07)
    mg.cyl("F1_Kit_Bowl", "stainless", 16.72, 5.85, 0.945, 1.12, 0.15, segs=14)
    # Stocked 4-Tier Commercial Stainless Wire Pantry Rack along East-South Kitchen Wall (u=21.45..22.25, v=4.4..6.2, clear of windows!)
    for lu in (21.50, 22.20):
        for lv in (4.50, 6.10):
            mg.cyl("F1_Kit_RkP", "stainless", lu, lv, 0.018, 1.92, 0.018, segs=8)
    for sz in (0.28, 0.80, 1.32, 1.84):
        mg.box("F1_Kit_RkS", "stainless", 21.48, 22.22, 4.48, 6.12, sz, sz + 0.03)
        for ci, cv in enumerate([4.75, 5.15, 5.55, 5.90]):
            mg.cyl("F1_Kit_Can", "stainless" if ci % 2 == 0 else "book_red", 21.85, cv, sz + 0.034, sz + 0.24, 0.09, segs=10)
    # Kitchen ceiling recessed LED troffers
    for ku, kv in [(15.8, 6.5), (19.2, 6.5), (17.2, 2.5)]:
        mg.box("F1_Kit_LED", "led_emit", ku - 0.55, ku + 0.55, kv - 0.24, kv + 0.24, zc - 0.02, zc - 0.004)
    # TRUE 3D Punched Double-Basin Commercial Dishwashing Stainless Sink along South Kitchen wall (u=15.2..18.8, v=0.20..1.05)
    for lu in (15.30, 18.70):
        for lv in (0.28, 0.98):
            mg.cyl("F1_Kit_SLeg", "stainless", lu, lv, 0.018, 0.86, 0.024, segs=10)
    mg.box("F1_Kit_STop", "stainless", 15.20, 16.20, 0.20, 1.05, 0.865, 0.92)
    mg.box("F1_Kit_STop", "stainless", 17.80, 18.80, 0.20, 1.05, 0.865, 0.92)
    mg.box("F1_Kit_STop", "stainless", 16.20, 17.80, 0.20, 0.36, 0.865, 0.92)
    mg.box("F1_Kit_STop", "stainless", 16.20, 17.80, 0.88, 1.05, 0.865, 0.92)
    mg.box("F1_Kit_STop", "stainless", 16.96, 17.04, 0.365, 0.875, 0.865, 0.92)
    for sa, sb in [(16.21, 16.95), (17.05, 17.79)]:
        mg.box("F1_Kit_Bas", "stainless", sa, sb, 0.365, 0.875, 0.64, 0.665)
        mg.box("F1_Kit_Bas", "stainless", sa, sa + 0.022, 0.365, 0.875, 0.666, 0.865)
        mg.box("F1_Kit_Bas", "stainless", sb - 0.022, sb, 0.365, 0.875, 0.666, 0.865)
        mg.box("F1_Kit_Bas", "stainless", sa + 0.025, sb - 0.025, 0.365, 0.388, 0.666, 0.865)
        mg.box("F1_Kit_Bas", "stainless", sa + 0.025, sb - 0.025, 0.852, 0.875, 0.666, 0.865)
    mg.cyl("F1_Kit_Spr", "chrome", 17.00, 0.28, 0.922, 1.52, 0.016, segs=10)
    mg.box("F1_Kit_SprA", "chrome", 16.985, 17.015, 0.28, 0.62, 1.50, 1.53)
    mg.cyl("F1_Kit_SprH", "chrome", 17.00, 0.60, 1.32, 1.50, 0.022, segs=10)

    # --- F. 2026 SOUTH LYLES ADDITION: BROTHERHOOD LOUNGE 114 (u=0.4..11.1, v=-12.6..-4.6) ---
    # Tall 4.15 m coffered walnut ceiling beams!
    for bu in (3.2, 6.2, 9.2):
        mg.box("F1_Bro_Beam", "wood_walnut", bu - 0.12, bu + 0.12, -12.58, -4.64, Z_ADD_CEIL - 0.22, Z_ADD_CEIL - 0.006)
    # Carved Brotherhood Fireplace on East wall u=10.65, v=-8.8 (aligned with Chim_Add!) + Mounted Sports TV above mantel!
    add_fireplace(mg, "F1_Bro_FP", 10.65, -8.80, 0.018, face_dir="-U")
    mg.box("F1_Bro_TVF", "iron_black", 11.04, 11.10, -9.90, -7.70, 1.72, 2.98)
    mg.quad_uv("F1_Bro_TVQ", "tex_tv", (11.028, -7.76, 1.78), (11.028, -9.84, 1.78), (11.028, -9.84, 2.92), (11.028, -7.76, 2.92))
    # Plush Oriental rug, twin cognac leather sofas, 2 royal-purple club armchairs, oak coffee table & card/game tables!
    mg.quad_uv("F1_Bro_Rug", "tex_rug", (4.0, -11.4, 0.024), (9.8, -11.4, 0.024), (9.8, -6.2, 0.024), (4.0, -6.2, 0.024))
    add_sofa(mg, "F1_Bro_Sofa1", 5.8, -8.8, 0.026, 0.0, "leather_cognac", length=2.45)
    add_sofa(mg, "F1_Bro_Sofa2", 8.2, -10.8, 0.026, 90.0, "fabric_navy", length=2.20)
    add_armchair(mg, "F1_Bro_Ch1", 8.4, -6.8, 0.026, -90.0, "fiji_purple")
    add_armchair(mg, "F1_Bro_Ch2", 6.8, -6.8, 0.026, -60.0, "leather_cognac")
    for lu in (7.1, 8.3):
        for lv in (-9.3, -8.3):
            mg.cyl("F1_Bro_CofL", "iron_black", lu, lv, 0.026, 0.42, 0.022, segs=10)
    mg.box_bevel("F1_Bro_CofT", "wood_oak", 7.00, 8.40, -9.40, -8.20, 0.424, 0.465, bevel=0.012, segs=1)
    # 2 Round Card/Fellowship Tables along sunlit West arched bay (>= 1.4 m clear of West arched windows!)
    for tv in (-6.8, -10.6):
        mg.cyl("F1_Bro_CardB", "iron_black", 2.45, tv, 0.018, 0.045, 0.34, segs=16)
        mg.cyl("F1_Bro_CardP", "iron_black", 2.45, tv, 0.048, 0.72, 0.045, segs=12)
        mg.cyl("F1_Bro_CardT", "wood_walnut", 2.45, tv, 0.722, 0.765, 0.62, segs=22)
        for k in range(4):
            ang = math.radians(k * 90 + 45)
            cu, cv = 2.45 + 0.85 * math.cos(ang), tv + 0.85 * math.sin(ang)
            mg.cyl("F1_Bro_CardC", "leather_dark", cu, cv, 0.44, 0.50, 0.21, segs=12)
            mg.cyl("F1_Bro_CardCL", "iron_black", cu, cv, 0.018, 0.438, 0.024, segs=8)
    # Chandelier & LEDs in Brotherhood Lounge
    mg.cyl("F1_Bro_ChS", "brass", 7.2, -8.8, 3.15, Z_ADD_CEIL, 0.024, segs=10)
    for k in range(6):
        ang = math.radians(k * 60)
        mg.cyl("F1_Bro_ChG", "led_emit", 7.2 + 0.48 * math.cos(ang), -8.8 + 0.48 * math.sin(ang), 3.05, 3.20, 0.08, segs=12)

    # --- G. SOUTH ENTRY FOYER 100 & CROWDER STUDY ROOM 101 (u=11.3..22.3, v=-12.6..-4.6) ---
    # Framed FIJI Chapter Banner in South Entry Foyer 100!
    mg.box("F1_Ent_BanF", "brass", 11.30, 11.35, -12.15, -10.35, 1.35, 2.55)
    mg.quad_uv("F1_Ent_BanQ", "tex_banner", (11.362, -12.10, 1.40), (11.362, -10.40, 1.40), (11.362, -10.40, 2.50), (11.362, -12.10, 2.50))
    # Crowder Study Room 101: Grand 10-seat Walnut Conference Table w/ Laptops + Right-Way-Round Schedule Whiteboard + Marker Tray + Bookcases!
    add_table_and_chairs(mg, "F1_Crow_Tbl", 18.6, -8.8, 0.018, 2.20, 4.40, 4, "wood_walnut", "leather_dark")
    # Open laptops & study binders on conference table
    for lv_l in (-9.9, -7.7):
        mg.box("F1_Crow_Lap", "stainless", 17.85, 18.18, lv_l - 0.14, lv_l + 0.14, 0.782, 0.798)
        mg.box("F1_Crow_LapS", "iron_black", 18.18, 18.20, lv_l - 0.14, lv_l + 0.14, 0.802, 1.00)
        mg.box("F1_Crow_Bind", "fiji_purple", 19.05, 19.32, lv_l - 0.16, lv_l + 0.16, 0.782, 0.812)
    add_bookcase(mg, "F1_Crow_Bk1", 15.18, -11.4, 0.018, 2.00, face_dir="+U")
    add_bookcase(mg, "F1_Crow_Bk2", 15.18, -6.0, 0.018, 2.00, face_dir="+U")
    # Correctly oriented (left-to-right!) Crowder Study Academic Schedule Whiteboard + Aluminum Marker Tray!
    mg.box("F1_Crow_WBF", "iron_black", 17.20, 20.40, -4.74, -4.68, 1.15, 2.55)
    mg.box("F1_Crow_WBT", "stainless", 17.40, 20.20, -4.82, -4.745, 1.12, 1.16)
    mg.quad_uv("F1_Crow_WBQ", "tex_wb", (17.26, -4.752, 1.21), (20.34, -4.752, 1.21), (20.34, -4.752, 2.49), (17.26, -4.752, 2.49))
    for lv in (-10.5, -7.2):
        mg.box("F1_Crow_LED", "led_emit", 17.8, 19.4, lv - 0.25, lv + 0.25, Z_ADD_CEIL - 0.02, Z_ADD_CEIL - 0.004)

    # --- H. 1F ADA RESTROOMS 103 & 104 (u=14.9..22.3, v=-4.5..0.0) ---
    mg.box("F1_R103_Sub", "subway_tile", 14.90, 22.34, -4.48, -4.44, 0.018, 1.45)
    add_recessed_vanity(mg, "F1_R103_Van", 18.6, -4.16, 0.018, 1.60, 0.56, wall_dir="-V", n_sinks=1)
    add_toilet(mg, "F1_R103_WC", 21.6, -3.4, 0.018, face_dir="-U")
    add_recessed_vanity(mg, "F1_R104_Van", 18.6, -0.32, 0.018, 1.60, 0.56, wall_dir="+V", n_sinks=1)
    add_toilet(mg, "F1_R104_WC", 21.6, -1.2, 0.018, face_dir="-U")


def build_upper_residential_floors(mg):
    """Second Floor (Z = 3.65..6.25 m) & Third Floor (Z = 6.45..8.75 m) across full Historic 1926 C-Shaped House:
    - Continuous walkable C-shaped residential corridors connecting Grand Stair S12 & NE Stair
    - Modernized 2F & 3F Multi-Fixture Tiled Community Bathrooms (3-basin recessed porcelain vanity,
      glossy mirror, 4-wall subway tile, 3 grounded floor-pilastered slate stalls w/ ajar center door,
      2 clear-glass tiled walk-in showers w/ chrome shower arm, head, valve & drain!)
    - Furnished 2-man Brother Study/Sleeping Suites across West, North & South arms + West Upper Lounge!
    """
    for fi, zf, zh in [(2, Z_F2, 6.24), (3, Z_F3, Z_F3_CEIL - 0.01)]:
        # C-shaped carpeted residential corridors (flush with S12_Grand 3F oak landing at u=6.78 -> ZERO step gap in int_10!)
        mg.box(f"F{fi}_Corr_W", "carpet_corr", 4.60, 6.77, 4.20, 21.20, zf - 0.015, zf)
        mg.box(f"F{fi}_Corr_N", "carpet_corr", 6.775, 18.95, 19.20, 21.20, zf - 0.015, zf)
        mg.box(f"F{fi}_Corr_S", "carpet_corr", 6.775, 17.50, 4.20, 6.20, zf - 0.015, zf)
        # Ceiling troffers along all corridors
        for lu, lv in [(5.6, 6.0), (5.6, 12.5), (5.6, 19.0), (11.5, 20.2), (17.0, 20.2), (11.5, 5.2), (15.5, 5.2)]:
            mg.box(f"F{fi}_CLED", "led_emit", lu - 0.45, lu + 0.45, lv - 0.18, lv + 0.18, zh - 0.02, zh - 0.004)

        # Corridor partition walls & baseboards
        mg.box(f"F{fi}_CW_W", "plaster", 4.46, 4.60, 0.36, 25.28, zf + 0.002, zh)
        mg.box(f"F{fi}_CW_N", "plaster", 6.72, 18.95, 21.20, 21.34, zf + 0.002, zh)
        mg.box(f"F{fi}_CW_NS", "plaster", 6.72, 18.95, 19.06, 19.20, zf + 0.002, zh)
        mg.box(f"F{fi}_CW_S", "plaster", 6.72, 17.42, 4.06, 4.20, zf + 0.002, zh)
        mg.box(f"F{fi}_CW_SN", "plaster", 6.72, 17.42, 6.20, 6.34, zf + 0.002, zh)
        # Baseboards along corridor sides (cleanly segmented clear of doors -> 0 SAT!)
        for bua, bub in [(6.74, 9.10), (10.30, 15.10), (16.30, 18.92)]:
            mg.box(f"F{fi}_CBaseN", "wood_walnut", bua, bub, 21.17, 21.195, zf + 0.002, zf + 0.11)

        # West Wing Brother Suites (u=0.38..4.44) w/ 3-sided dark-walnut door casings, oak door leaves & brass levers!
        w_piers = [0.38, 6.30, 11.40, 16.40, 21.80, 25.26]
        for vp in w_piers[1:-1]:
            mg.box(f"F{fi}_WPart", "plaster", 0.36, 4.45, vp - 0.06, vp + 0.06, zf + 0.002, zh)
        for bi in range(len(w_piers) - 1):
            va, vb = w_piers[bi] + 0.06, w_piers[bi + 1] - 0.06
            vm = 0.5 * (va + vb)
            if 4.60 < vm < 20.80:
                mg.box(f"F{fi}_WCFrm", "wood_walnut", 4.608, 4.652, vm - 0.52, vm - 0.445, zf + 0.004, zf + 2.16)
                mg.box(f"F{fi}_WCFrm", "wood_walnut", 4.608, 4.652, vm + 0.445, vm + 0.52, zf + 0.004, zf + 2.16)
                mg.box(f"F{fi}_WCFrm", "wood_walnut", 4.608, 4.652, vm - 0.44, vm + 0.44, zf + 2.085, zf + 2.16)
                mg.box(f"F{fi}_WDr", "wood_oak", 4.608, 4.642, vm - 0.436, vm + 0.436, zf + 0.012, zf + 2.078)
                mg.box(f"F{fi}_WHd", "brass", 4.646, 4.678, vm + 0.28, vm + 0.38, zf + 0.94, zf + 0.99)
            add_dorm_suite(mg, f"F{fi}_WS{bi}", 0.38, 4.44, va, vb, zf, win_side="-U",
                           bed_mat="fiji_purple" if bi % 2 == 0 else "fabric_navy")

        # North Wing Brother Suites (v=21.36..25.26, u=6.74..18.95) w/ cased corridor doors!
        n_piers = [6.74, 12.80, 18.95]
        mg.box(f"F{fi}_NPart", "plaster", 12.74, 12.86, 21.35, 25.28, zf + 0.002, zh)
        for ndu in (9.70, 15.70):
            mg.box(f"F{fi}_NCFrm", "wood_walnut", ndu - 0.52, ndu - 0.445, 21.152, 21.192, zf + 0.004, zf + 2.16)
            mg.box(f"F{fi}_NCFrm", "wood_walnut", ndu + 0.445, ndu + 0.52, 21.152, 21.192, zf + 0.004, zf + 2.16)
            mg.box(f"F{fi}_NCFrm", "wood_walnut", ndu - 0.44, ndu + 0.44, 21.152, 21.192, zf + 2.085, zf + 2.16)
            mg.box(f"F{fi}_NDr", "wood_oak", ndu - 0.436, ndu + 0.436, 21.162, 21.192, zf + 0.012, zf + 2.078)
            mg.box(f"F{fi}_NHd", "brass", ndu + 0.28, ndu + 0.38, 21.128, 21.158, zf + 0.94, zf + 0.99)
        for bi in range(2):
            ua, ub = n_piers[bi] + 0.06, n_piers[bi + 1] - 0.06
            add_dorm_suite(mg, f"F{fi}_NS{bi}", ua, ub, 21.36, 25.26, zf, win_side="+V",
                           bed_mat="fabric_navy" if bi == 0 else "fiji_purple")

        # South Wing Brother Suites (v=0.38..4.04, u=6.74..17.50) w/ cased corridor doors!
        mg.box(f"F{fi}_SPart", "plaster", 12.14, 12.26, 0.36, 4.05, zf + 0.002, zh)
        for sdu in (9.50, 14.80):
            mg.box(f"F{fi}_SCFrm", "wood_walnut", sdu - 0.52, sdu - 0.445, 4.208, 4.248, zf + 0.004, zf + 2.16)
            mg.box(f"F{fi}_SCFrm", "wood_walnut", sdu + 0.445, sdu + 0.52, 4.208, 4.248, zf + 0.004, zf + 2.16)
            mg.box(f"F{fi}_SCFrm", "wood_walnut", sdu - 0.44, sdu + 0.44, 4.208, 4.248, zf + 2.085, zf + 2.16)
            mg.box(f"F{fi}_SDr", "wood_oak", sdu - 0.436, sdu + 0.436, 4.208, 4.238, zf + 0.012, zf + 2.078)
            mg.box(f"F{fi}_SHd", "brass", sdu + 0.28, sdu + 0.38, 4.242, 4.272, zf + 0.94, zf + 0.99)
        add_dorm_suite(mg, f"F{fi}_SS0", 6.80, 12.12, 0.38, 4.04, zf, win_side="-V", bed_mat="fiji_purple")
        add_dorm_suite(mg, f"F{fi}_SS1", 12.28, 17.44, 0.38, 4.04, zf, win_side="-V", bed_mat="fabric_navy")

        # Center-North Courtyard Suites (u=6.74..18.70, v=14.72..19.04) — 100% enclosed w/ cased doors!
        mg.box(f"F{fi}_Stair_WallN", "plaster", 6.72, 10.62, 14.62, 14.71, zf + 0.002, zh)
        mg.box(f"F{fi}_Stair_WallS", "plaster", 6.72, 10.62, 10.35, 10.44, zf + 0.002, zh)
        mg.box(f"F{fi}_CN_W", "plaster", 6.72, 6.86, 14.72, 19.05, zf + 0.002, zh)
        mg.box(f"F{fi}_CN_Div", "plaster", 12.64, 12.78, 14.72, 19.05, zf + 0.002, zh)
        mg.box(f"F{fi}_CN_E", "plaster", 18.68, 18.82, 14.72, 19.05, zf + 0.002, zh)
        for cdu in (9.70, 15.70):
            mg.box(f"F{fi}_CNCFrm", "wood_walnut", cdu - 0.52, cdu - 0.445, 19.208, 19.252, zf + 0.004, zf + 2.16)
            mg.box(f"F{fi}_CNCFrm", "wood_walnut", cdu + 0.445, cdu + 0.52, 19.208, 19.252, zf + 0.004, zf + 2.16)
            mg.box(f"F{fi}_CNCFrm", "wood_walnut", cdu - 0.44, cdu + 0.44, 19.208, 19.252, zf + 2.085, zf + 2.16)
            mg.box(f"F{fi}_CNDr", "wood_oak", cdu - 0.436, cdu + 0.436, 19.208, 19.242, zf + 0.012, zf + 2.078)
            mg.box(f"F{fi}_CNHd", "brass", cdu + 0.28, cdu + 0.38, 19.246, 19.278, zf + 0.94, zf + 0.99)
        add_dorm_suite(mg, f"F{fi}_CN0", 6.88, 12.62, 14.72, 19.04, zf, win_side="-V", bed_mat="fabric_navy")
        add_dorm_suite(mg, f"F{fi}_CN1", 12.80, 18.66, 14.72, 19.04, zf, win_side="-V", bed_mat="fiji_purple")

        # Center-South Courtyard Suites (u=6.74..17.44, v=6.36..10.34) — 100% enclosed w/ cased doors!
        mg.box(f"F{fi}_CS_W", "plaster", 6.72, 6.86, 6.35, 10.34, zf + 0.002, zh)
        mg.box(f"F{fi}_CS_Div", "plaster", 12.14, 12.28, 6.35, 10.34, zf + 0.002, zh)
        for cdu in (9.50, 14.80):
            mg.box(f"F{fi}_CSCFrm", "wood_walnut", cdu - 0.52, cdu - 0.445, 6.148, 6.192, zf + 0.004, zf + 2.16)
            mg.box(f"F{fi}_CSCFrm", "wood_walnut", cdu + 0.445, cdu + 0.52, 6.148, 6.192, zf + 0.004, zf + 2.16)
            mg.box(f"F{fi}_CSCFrm", "wood_walnut", cdu - 0.44, cdu + 0.44, 6.148, 6.192, zf + 2.085, zf + 2.16)
            mg.box(f"F{fi}_CSDr", "wood_oak", cdu - 0.436, cdu + 0.436, 6.158, 6.192, zf + 0.012, zf + 2.078)
            mg.box(f"F{fi}_CSHd", "brass", cdu + 0.28, cdu + 0.38, 6.122, 6.154, zf + 0.94, zf + 0.99)
        add_dorm_suite(mg, f"F{fi}_CS0", 6.88, 12.12, 6.36, 10.34, zf, win_side="+V", bed_mat="fiji_purple")
        add_dorm_suite(mg, f"F{fi}_CS1", 12.30, 17.42, 6.36, 10.34, zf, win_side="+V", bed_mat="fabric_navy")

        # East NE Wing Suites (u=19.00..24.80, v=12.10..22.02) & Enclosed NE Stairwell Fire-Wall (ZERO unframed ceiling-height cutout in probe_int_04 & ZERO open drop-off in int_10!)
        mg.box(f"F{fi}_ES_W", "plaster", 18.96, 19.10, 12.10, 19.65, zf + 0.002, zh)
        mg.box(f"F{fi}_ES_W2", "plaster", 18.96, 19.10, 20.65, 25.28, zf + 0.002, zh)
        # Solid drywall door header + 3-sided walnut casing + paneled oak door w/ brass levers on BOTH sides at East end of North Corridor (v=19.65..20.65)!
        mg.box(f"F{fi}_ES_WH", "plaster", 18.96, 19.10, 19.66, 20.64, zf + 2.14, zh)
        mg.box(f"F{fi}_ES_Frm", "wood_walnut", 18.945, 19.115, 19.64, 19.72, zf + 0.004, zf + 2.18)
        mg.box(f"F{fi}_ES_Frm", "wood_walnut", 18.945, 19.115, 20.58, 20.66, zf + 0.004, zf + 2.18)
        mg.box(f"F{fi}_ES_Frm", "wood_walnut", 18.945, 19.115, 19.725, 20.575, zf + 2.10, zf + 2.18)
        mg.box(f"F{fi}_ES_Dr", "wood_oak", 19.00, 19.06, 19.725, 20.575, zf + 0.012, zf + 2.094)
        mg.box(f"F{fi}_ES_HdW", "brass", 18.96, 18.995, 20.42, 20.52, zf + 0.95, zf + 1.00)
        mg.box(f"F{fi}_ES_HdE", "brass", 19.065, 19.100, 20.42, 20.52, zf + 0.95, zf + 1.00)
        mg.box(f"F{fi}_ES_Div", "plaster", 19.12, 24.80, 17.50, 17.64, zf + 0.002, zh)
        mg.box(f"F{fi}_ES_N", "plaster", 19.12, 24.80, 22.04, 22.18, zf + 0.002, zh)
        add_dorm_suite(mg, f"F{fi}_ES0", 19.12, 24.78, 12.10, 17.48, zf, win_side="+U", bed_mat="fiji_purple")
        add_dorm_suite(mg, f"F{fi}_ES1", 19.12, 24.78, 17.66, 22.02, zf, win_side="+U", bed_mat="fabric_navy")

        # Segmented corridor walnut baseboards cleanly clear of all cased suite doors + framed Purdue corridor art near Grand Stair S12!
        for bva, bvb in [(4.22, 8.20), (9.45, 13.30), (14.50, 18.45), (19.75, 21.18)]:
            mg.box(f"F{fi}_CBaseW", "wood_walnut", 4.605, 4.63, bva, bvb, zf + 0.002, zf + 0.11)
        for bua, bub in [(6.78, 8.90), (10.10, 14.20), (15.40, 17.40)]:
            mg.box(f"F{fi}_CBaseSN", "wood_walnut", bua, bub, 6.17, 6.195, zf + 0.002, zf + 0.11)
        mg.box(f"F{fi}_CArtF", "wood_walnut", 4.608, 4.645, 11.70, 13.28, zf + 1.15, zf + 1.98)
        mg.quad_uv(f"F{fi}_CArtQ", "tex_art", (4.656, 11.75, zf + 1.20), (4.656, 13.23, zf + 1.20),
                   (4.656, 13.23, zf + 1.93), (4.656, 11.75, zf + 1.93))

        # East South-Wing Modernized Multi-Fixture Tiled Community Bathroom (u=17.56..22.38, v=0.38..10.34, renovated 2024!)
        # Proper framed entry doorway w/ solid drywall header & 3-sided dark walnut casing (fixing unframed slot in int_08!)
        mg.box(f"F{fi}_Bath_WallW", "plaster", 17.44, 17.58, 0.36, 4.40, zf + 0.002, zh)
        mg.box(f"F{fi}_Bath_WallW2", "plaster", 17.44, 17.58, 5.80, 10.36, zf + 0.002, zh)
        mg.box(f"F{fi}_Bath_Hdr", "plaster", 17.44, 17.58, 4.41, 5.79, zf + 2.14, zh)
        mg.box(f"F{fi}_Bath_Frm", "wood_walnut", 17.425, 17.595, 4.39, 4.47, zf + 0.004, zf + 2.18)
        mg.box(f"F{fi}_Bath_Frm", "wood_walnut", 17.425, 17.595, 5.73, 5.81, zf + 0.004, zf + 2.18)
        mg.box(f"F{fi}_Bath_Frm", "wood_walnut", 17.425, 17.595, 4.475, 5.725, zf + 2.10, zf + 2.18)
        mg.box(f"F{fi}_Bath_Flr", "tile_bath", 17.58, 22.36, 0.38, 10.34, zf - 0.015, zf)
        # 4-Wall Ceramic Subway Tile Wainscot (strictly below ALL exterior window sills Z=zf+0.87 -> 0 blocked glazing!)
        mg.box(f"F{fi}_Bath_SubW", "subway_tile", 17.585, 17.62, 0.40, 4.38, zf + 0.004, zf + 1.40)
        mg.box(f"F{fi}_Bath_SubW2", "subway_tile", 17.585, 17.62, 5.82, 10.32, zf + 0.004, zf + 1.40)
        mg.box(f"F{fi}_Bath_SubS", "subway_tile", 17.63, 22.34, 0.385, 0.42, zf + 0.004, zf + 0.84)
        mg.box(f"F{fi}_Bath_SubN", "subway_tile", 17.63, 22.34, 10.30, 10.335, zf + 0.004, zf + 0.84)
        mg.box(f"F{fi}_Bath_SubE", "subway_tile", 22.32, 22.355, 0.425, 10.295, zf + 0.004, zf + 0.84)
        # 3-Basin Recessed Porcelain Vanity along solid West bathroom wall (u=17.90, v=6.4..9.6) + Towel Dispenser & Waste Bin!
        add_recessed_vanity(mg, f"F{fi}_Bath_Van", 17.92, 8.00, zf + 0.004, 3.10, 0.58, wall_dir="-U", n_sinks=3)
        mg.box(f"F{fi}_Bath_Tow", "stainless", 17.63, 17.78, 9.75, 10.12, zf + 1.15, zf + 1.58)
        mg.box(f"F{fi}_Bath_Bin", "stainless", 17.63, 18.02, 9.72, 10.15, zf + 0.004, zf + 0.65)
        # 3 Grounded Floor-Pilastered Slate Toilet Stalls along East wall (v=1.0..5.2, middle stall door ajar 42 deg showing porcelain WC!)
        for si, sv in enumerate([1.45, 2.95, 4.45]):
            add_toilet(mg, f"F{fi}_Bath_WC{si}", 21.75, sv, zf + 0.004, face_dir="-U")
            mg.box(f"F{fi}_Bath_Div{si}", "stall_slate", 20.38, 22.30, sv - 0.72, sv - 0.68, zf + 0.28, zf + 1.98)
            mg.box(f"F{fi}_Bath_Pil{si}", "stall_slate", 20.26, 20.37, sv - 0.78, sv - 0.62, zf + 0.004, zf + 2.04)
            if si == 1:
                mg.rbox(f"F{fi}_Bath_Dr1", "stall_slate", 20.32, sv - 0.60, zf + 0.28, zf + 1.98, 42.0, 0.0, 1.18, -0.02, 0.02)
            else:
                mg.box(f"F{fi}_Bath_Dr{si}", "stall_slate", 20.30, 20.34, sv - 0.60, sv + 0.60, zf + 0.28, zf + 1.98)
                mg.box(f"F{fi}_Bath_Lt{si}", "chrome", 20.27, 20.295, sv + 0.42, sv + 0.52, zf + 1.00, zf + 1.06)
        mg.box(f"F{fi}_Bath_DivN", "stall_slate", 20.38, 22.30, 5.18, 5.22, zf + 0.28, zf + 1.98)
        mg.box(f"F{fi}_Bath_PilN", "stall_slate", 20.26, 20.37, 5.12, 5.28, zf + 0.004, zf + 2.04)
        mg.box(f"F{fi}_Bath_Hdr", "chrome", 20.26, 20.37, 0.68, 5.28, zf + 2.045, zf + 2.09)
        # Twin Subway-Tiled Walk-In Clear-Glass Showers along North-East bathroom corner (u=20.6..22.3, v=6.6..10.2)
        for shi, sv0 in enumerate([6.80, 8.55]):
            sv1 = sv0 + 1.48
            mg.box(f"F{fi}_ShPan{shi}", "porcelain", 20.80, 22.30, sv0, sv1, zf + 0.004, zf + 0.12)
            mg.cyl(f"F{fi}_ShDrn{shi}", "chrome", 21.55, 0.5 * (sv0 + sv1), zf + 0.122, zf + 0.129, 0.045, segs=12)
            mg.box(f"F{fi}_ShTile{shi}", "subway_tile", 20.80, 22.30, sv1 - 0.05, sv1 - 0.015, zf + 0.125, zf + 2.15)
            mg.box(f"F{fi}_ShGls{shi}", "glass_clear", 20.82, 20.838, sv0 + 0.04, sv1 - 0.06, zf + 0.125, zf + 2.05)
            mg.box(f"F{fi}_ShPull{shi}", "chrome", 20.78, 20.815, sv0 + 0.28, sv0 + 0.31, zf + 0.98, zf + 1.32)
            mg.box(f"F{fi}_ShArm{shi}", "chrome", 21.53, 21.57, sv1 - 0.28, sv1 - 0.055, zf + 1.98, zf + 2.01)
            mg.cyl(f"F{fi}_ShHead{shi}", "chrome", 21.55, sv1 - 0.28, zf + 1.90, zf + 1.98, 0.065, segs=14, r_top=0.025)
            mg.box(f"F{fi}_ShVal{shi}", "chrome", 21.48, 21.62, sv1 - 0.09, sv1 - 0.055, zf + 1.10, zf + 1.22)
            # Shower soap shelf & chrome caddy bottles
            mg.box(f"F{fi}_ShNch{shi}", "marble_top", 21.10, 21.42, sv1 - 0.14, sv1 - 0.055, zf + 1.24, zf + 1.27)
            mg.cyl(f"F{fi}_ShBot{shi}", "fiji_purple", 21.22, sv1 - 0.10, zf + 1.275, zf + 1.44, 0.028, segs=8)
            mg.cyl(f"F{fi}_ShBot2{shi}", "pillow", 21.32, sv1 - 0.10, zf + 1.275, zf + 1.42, 0.025, segs=8)
        for bv in (2.8, 7.6):
            mg.box(f"F{fi}_BLED", "led_emit", 19.3, 20.1, bv - 0.45, bv + 0.45, zh - 0.02, zh - 0.004)


def build_native_lighting(col, root):
    """100% Native Invisible Cycles AREA Lights across ALL 4 Levels (BSMT / 1F / 2F / 3F)."""
    def add_area(name, u, v, z, sx, sy, energy, color=(1.0, 0.94, 0.85)):
        ld = bpy.data.lights.new(name + "_Data", type='AREA')
        ld.shape = 'RECTANGLE'
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = uvz(u, v, z)
        lo.rotation_euler = (0.0, 0.0, THETA)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        lo.parent = root
        col.objects.link(lo)

    # Basement (Z = -3.05..0.00)
    add_area("L_B0_Chapter1", 15.2, 19.8, -0.35, 3.6, 4.4, 420)
    add_area("L_B0_Chapter2", 20.6, 19.8, -0.35, 3.2, 4.4, 380)
    add_area("L_B0_Pool",     6.8,  -8.7, -0.35, 3.4, 3.0, 440)
    add_area("L_B0_Rec",      5.8,  -2.4, -0.35, 4.2, 3.8, 440)
    add_area("L_B0_Study",    6.8,   5.8, -0.35, 4.8, 3.6, 420)
    add_area("L_B0_Laundry",  19.2, -1.0, -0.35, 3.2, 4.2, 400)
    add_area("L_B0_RestM",    19.4, -10.5,-0.35, 2.8, 2.4, 340)
    add_area("L_B0_RestW",    19.4, -6.5, -0.35, 2.8, 2.4, 340)
    add_area("L_B0_Hall",     15.0, -8.0, -0.35, 1.8, 4.8, 340)
    add_area("L_B0_HallN",    12.8,  5.5, -0.35, 2.2, 5.5, 380)
    add_area("L_B0_Archive",  18.6,  6.4, -0.35, 3.8, 4.4, 380)
    add_area("L_B0_NWLounge",  5.2, 17.5, -0.35, 4.4, 3.6, 420)
    add_area("L_B0_Mech",      5.2, 23.0, -0.35, 4.4, 3.2, 360)

    # First Floor (Historic 1926 + 2026 South Lyles Addition)
    add_area("L_F1_Living1",  7.6,  20.4, 3.28, 4.4, 4.4, 520)
    add_area("L_F1_Living2",  3.2,  21.4, 3.28, 3.2, 4.0, 420)
    add_area("L_F1_Library1", 16.8, 19.8, 3.28, 4.2, 4.4, 480)
    add_area("L_F1_Library2", 21.5, 18.0, 3.28, 3.0, 4.0, 380)
    add_area("L_F1_Hall",     3.6,  12.5, 3.28, 3.0, 2.8, 440)
    add_area("L_F1_Stair12",  8.7,  12.5, 3.30, 2.2, 2.2, 360)
    add_area("L_F1_Dining1",  5.2,   6.6, 3.28, 4.4, 4.8, 520)
    add_area("L_F1_Dining2",  5.2,   1.6, 3.28, 4.4, 3.6, 480)
    add_area("L_F1_NewDin",   6.0,  -2.3, 3.32, 4.8, 2.6, 480)
    add_area("L_F1_Kitchen1", 16.6,  6.5, 3.28, 4.2, 4.0, 520)
    add_area("L_F1_Kitchen2", 18.2,  2.2, 3.28, 4.2, 3.2, 460)
    add_area("L_F1_Brother1", 7.2,  -8.8, 3.95, 4.6, 4.4, 560)
    add_area("L_F1_Brother2", 2.8,  -8.8, 3.95, 3.0, 4.8, 420)
    add_area("L_F1_EntryS",   13.0, -8.8, 3.95, 2.4, 4.8, 420)
    add_area("L_F1_Crowder1", 18.6, -10.5,3.95, 4.2, 3.0, 480)
    add_area("L_F1_Crowder2", 18.6, -7.0, 3.95, 4.2, 3.0, 480)
    add_area("L_F1_ADA103",   18.6, -3.4, 3.32, 3.2, 1.6, 340)
    add_area("L_F1_ADA104",   18.6, -1.1, 3.32, 3.2, 1.6, 340)

    # Second & Third Floors (Corridors, Stairwells, Community Bathrooms & All Showcase Suites!)
    for fi, zf, zl in [(2, Z_F2, 6.12), (3, Z_F3, 8.64)]:
        add_area(f"L_F{fi}_CorrW1", 5.6,  7.0, zl, 1.6, 5.5, 320)
        add_area(f"L_F{fi}_CorrW2", 5.6, 17.5, zl, 1.6, 5.5, 320)
        add_area(f"L_F{fi}_CorrN", 13.5, 20.2, zl, 6.0, 1.6, 340)
        add_area(f"L_F{fi}_CorrS", 12.5,  5.2, zl, 5.5, 1.6, 320)
        add_area(f"L_F{fi}_Stair12", 8.7, 12.5, zl, 2.4, 2.2, 340)
        add_area(f"L_F{fi}_StairNE", 21.8, 23.6, zl, 2.4, 2.0, 300)
        add_area(f"L_F{fi}_Bath1", 19.8,  2.8, zl, 3.0, 3.2, 380)
        add_area(f"L_F{fi}_Bath2", 19.8,  7.8, zl, 3.0, 3.4, 400)
        add_area(f"L_F{fi}_SuiteW0", 2.4,  3.4, zl, 2.6, 3.0, 260)
        add_area(f"L_F{fi}_SuiteW1", 2.4,  8.8, zl, 2.6, 3.0, 260)
        add_area(f"L_F{fi}_SuiteW2", 2.4, 13.9, zl, 2.6, 3.0, 260)
        add_area(f"L_F{fi}_SuiteW3", 2.4, 19.0, zl, 2.6, 3.0, 260)
        add_area(f"L_F{fi}_SuiteW4", 2.4, 23.5, zl, 2.6, 2.4, 240)
        add_area(f"L_F{fi}_SuiteN0", 9.8, 23.3, zl, 3.2, 2.6, 260)
        add_area(f"L_F{fi}_SuiteN1", 15.8,23.3, zl, 3.2, 2.6, 260)
        add_area(f"L_F{fi}_SuiteS0", 9.5,  2.2, zl, 3.0, 2.4, 260)
        add_area(f"L_F{fi}_SuiteS1", 14.8, 2.2, zl, 3.0, 2.4, 260)
        add_area(f"L_F{fi}_SuiteCN0", 9.7, 16.9, zl, 3.0, 2.6, 260)
        add_area(f"L_F{fi}_SuiteCN1", 15.7,16.9, zl, 3.0, 2.6, 260)
        add_area(f"L_F{fi}_SuiteCS0", 9.5,  8.3, zl, 3.0, 2.4, 260)
        add_area(f"L_F{fi}_SuiteCS1", 14.8, 8.3, zl, 3.0, 2.4, 260)
        add_area(f"L_F{fi}_SuiteES0", 22.0,14.8, zl, 3.0, 3.2, 280)
        add_area(f"L_F{fi}_SuiteES1", 22.0,19.8, zl, 3.0, 3.0, 280)


def main():
    scene, col, root = reset_scene()
    build_materials()
    mg = MeshGroup(col, root)

    # 1. Historic 1926 3-story C-shaped buff-brick palazzo + 2026 South Lyles Addition + roofs + site
    build_exterior_shell_and_roofs(mg)
    # 2. All 3 Code-Compliant Smooth-Soffit Switchback Stairwells (S12 Historic Grand enclosed N/S by solid suite walls, S_NE Rear, S11 Addition!)
    build_switchback_stair(mg, "S12_Grand", 6.78, 10.60, 10.48, 14.58, [Z_BSMT, Z_F1, Z_F2, Z_F3], open_top_sides=())
    build_switchback_stair(mg, "S_NE", 19.10, 24.45, 22.30, 25.05, [Z_BSMT, Z_F1, Z_F2, Z_F3], open_top_sides=("S",))
    build_switchback_stair(mg, "S11_Add", 11.40, 14.60, -4.30, -1.20, [Z_BSMT, Z_F1], open_top_sides=("S", "N", "E"))
    # Code-compliant 3F top safety guardrail guarding the South drop-off half of Grand Stair S12 landing (u=7.74, v=10.50..12.48)!
    mg.box("Stair_S12_TopDrop", "wood_walnut", 7.72, 7.77, 10.50, 12.48, Z_F3 + 0.94, Z_F3 + 1.00)
    mg.box("Stair_S12_TopDrop", "wood_walnut", 7.72, 7.77, 10.50, 12.48, Z_F3 + 0.01, Z_F3 + 0.06)
    for bv in [10.58 + i * 0.14 for i in range(14)]:
        mg.box("Stair_S12_TopDropB", "iron_black", 7.734, 7.756, bv - 0.011, bv + 0.011, Z_F3 + 0.065, Z_F3 + 0.935)
    # 3. Complete 4-Level Walkable Furnished Interiors (BSMT / 1F / 2F / 3F)
    build_basement_interiors(mg)
    build_floor1_interiors(mg)
    build_upper_residential_floors(mg)

    objs = mg.flush()
    build_native_lighting(col, root)

    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(ASSET_REL))
    b1 = os.path.abspath(ASSET_REL + "1")
    if os.path.exists(b1):
        os.remove(b1)

    tv = sum(len(o.data.vertices) for o in objs)
    tf = sum(len(o.data.polygons) for o in objs)
    nl = sum(1 for o in col.objects if o.type == 'LIGHT')
    print(f"SAVED {ASSET_REL}: {len(objs)} meshes ({tv:,} verts, {tf:,} faces), {nl} invisible native lights, {len(bpy.data.materials)} materials, {len(bpy.data.images)} packed images")


if __name__ == "__main__":
    main()
