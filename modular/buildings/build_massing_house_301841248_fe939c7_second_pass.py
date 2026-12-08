#!/usr/bin/env python3
"""
Second-Pass Museum-Grade Builder — Rank 69: Alpha Xi Delta (Alpha Eta Chapter House)
519 N. University St., West Lafayette, IN 47906 (Purdue GIS FID 788, BLDG_ABBR: SOAXD)

Asset Contract (modular/manifest.json):
- Output:     modular/buildings/massing_house_301841248_fe939c7.blend
- Scene:      Building_massing_house_301841248_fe939c7
- Collection: Asset_massing_house_301841248_fe939c7
- Transform:  Identity in campus world space (all coordinates transformed from exact
              orthogonal local (U, V) frame anchored at GIS v01 = (-297.4690, 242.1261),
              rotated by THETA = -0.4124 deg so all 24 GIS FID 788 footprint vertices match
              within <1 mm).
- Standards:  100% portable procedural PBR + 3 packed RGBA canvas textures, 0 external deps,
              0 true-2D SAT different-material coplanar overlaps, 100% native invisible Cycles
              architectural lighting paired with physical fixtures across 3 full walkable floors.
"""

import bpy
import bmesh
import math
import os
import tempfile
from pathlib import Path
from mathutils import Vector, Matrix

# ==============================================================================
# 1. EXACT GIS FID 788 COORDINATE FRAME & BUILDING METRICS
# ==============================================================================
ASSET_ID = "massing_house_301841248_fe939c7"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
OUT_BLEND = Path(f"modular/buildings/{ASSET_ID}.blend").resolve()

# Anchor at GIS FID 788 v01 (SW corner); +U runs East (-0.4124 deg), +V runs North (+89.5876 deg)
ORIGIN_X = -297.468980
ORIGIN_Y = 242.126085
THETA_RAD = math.radians(-0.4124)
COS_T = math.cos(THETA_RAD)
SIN_T = math.sin(THETA_RAD)

# Exact GIS FID 788 local orthogonal wing coordinates (verified <1 mm to source_fid788.json)
U_SW_W = 0.000
U_NWV_W = 0.354
U_NW_W2 = 3.070
U_SC_W = 3.377
U_NW_W1 = 4.134
U_NWV_E = 5.832
U_SC_E = 7.685
U_C_W = 9.691
U_SW_SPLIT = 10.200   # Split between 3-story SW Rear Addition (U=0..10.20) & SE 2.5F Tudor Dining Wing
U_NE_W = 16.400       # West boundary of NE Full-Brick Pavilion
U_S_E = 20.643        # East wall of South Wing (recessed behind SE patio terrace)
U_LG_BACK = 20.730    # Recessed 1F front loggia French-door wall
U_LG_E = 22.384       # East plane of 3-bay recessed loggia & 2F half-timber wall
U_NE_E = 22.516       # East plane of NE Full-Brick Pavilion
U_EG_E = 23.533       # East plane of Central Projecting Cat-Slide Entry Gable

V_S = 0.000
V_EG_S = 9.489        # South return of Central Entry Gable / North end of SE Patio Terrace
V_S_N = 12.052        # North wall of South Wing / South face of Courtyard
V_EG_N = 15.777       # North edge of Central Entry Gable / South edge of 3-Bay Loggia
V_SC_N = 15.948       # North face of SW Courtyard Stair/Service Block
V_N_S = 21.102        # South wall of North Wing (facing courtyard)
V_NE_S = 21.553       # South edge of NE Brick Pavilion / North edge of 3-Bay Loggia
V_NW_S2 = 22.127
V_NWV_S = 23.476
V_NWV_N = 27.407
V_N = 27.671          # Main North wall

# Vertical levels (m) calibrated to April-2026 Street View & Esri z20 aerial
Z_GRADE = 0.00
Z_FL_1 = 0.55         # Raised 1F slab (matching 4 concrete entry steps)
Z_CEIL_1 = 3.65       # 3.10 m clear 1F ceiling
Z_FL_2 = 3.95         # 2F floor
Z_CEIL_2 = 6.85       # 2.90 m clear 2F ceiling
Z_FL_3 = 7.15         # 3F floor (full 3F in SW/NW wings + dormer/gable suites in East/Courtyard)
Z_CEIL_3 = 9.45       # 2.30 m clear 3F collar-tie ceiling strictly below outer Tudor roofs!
Z_EAVE_FRONT = 6.95   # Main East & Courtyard Tudor roof eave
Z_EAVE_SW3 = 9.85     # Full 3-story SW Rear Addition & SC Stair Block eave
Z_RIDGE_MAIN = 12.15  # Main N-S & E-W steep Tudor shingle ridge
Z_RIDGE_SW3 = 11.45   # Shallow hipped shingle ridge over 3-story SW wing
Z_RIDGE_EG = 11.15    # Central Projecting Entry Gable peak (calibrated to V1!)
Z_RIDGE_NE = 11.65    # NE Brick Pavilion gable peak
Z_RIDGE_NW = 12.05    # NW Full-Brick 3F wing ridge

WALL_T = 0.34         # Exterior masonry wall thickness

# ==============================================================================
# 2. PROCEDURAL PACKED TEXTURES (PIL RGBA -> bpy.data.images.pack())
# ==============================================================================
def _create_packed_textures():
    """Load the 3 pre-generated crisp RGBA textures and pack them directly inside the .blend (0 external deps!)."""
    tex_dir = Path("audit/massing_house_301841248_fe939c7/second_pass/textures").resolve()
    imgs = {}
    for key, fname in [
        ("sign", "AXD_MonumentSign_Tex.png"),
        ("crest", "AXD_Crest_Tex.png"),
        ("composite", "AXD_Composite_Tex.png"),
    ]:
        bi = bpy.data.images.load(str(tex_dir / fname))
        bi.name = Path(fname).stem
        bi.pack()
        imgs[key] = bi
    return imgs


# ==============================================================================
# 3. PORTABLE PROCEDURAL PBR MATERIAL LIBRARY (CALIBRATED FOR NEUTRAL DAYLIGHT)
# ==============================================================================
def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf


def _make_brick_mat(name, col_a, col_b, mortar, scale=3.8, bump_str=0.38, rough=0.86, basketweave=False):
    """Triplanar-safe Object-coordinate running-bond (or basketweave nogging) tapestry brick."""
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    # Combine X+Y horizontally so ALL N/S/E/W walls show crisp horizontal brick courses!
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0 if basketweave else 0.5
    br.squash = 1.0
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.022 if not basketweave else 0.026
    br.inputs["Mortar Smooth"].default_value = 0.12
    br.inputs["Bias"].default_value = -0.08
    br.inputs["Brick Width"].default_value = 0.78 if not basketweave else 0.42
    br.inputs["Row Height"].default_value = 0.27 if not basketweave else 0.36
    br.inputs["Color1"].default_value = (*col_a, 1.0)
    br.inputs["Color2"].default_value = (*col_b, 1.0)
    br.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])

    # Macro weathering noise for rich dark tapestry variation
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.2
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.22
    nt.links.new(br.outputs["Color"], mix.inputs[6])
    nt.links.new(nz.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_hardwood_floor_mat(name):
    """Staggered elongated warm honey-oak strip hardwood flooring (offset=0.5 + wood grain, ZERO grid tiles!)."""
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], comb.inputs["X"])
    nt.links.new(sep.outputs["Y"], comb.inputs["Y"])

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.offset_frequency = 2
    br.squash = 1.0
    br.inputs["Scale"].default_value = 2.4
    br.inputs["Mortar Size"].default_value = 0.008
    br.inputs["Mortar Smooth"].default_value = 0.15
    br.inputs["Bias"].default_value = 0.0
    br.inputs["Brick Width"].default_value = 2.60   # Elongated ~1.1 m oak planks
    br.inputs["Row Height"].default_value = 0.22    # Narrow ~9 cm strip boards
    br.inputs["Color1"].default_value = (0.26, 0.155, 0.078, 1.0)
    br.inputs["Color2"].default_value = (0.175, 0.098, 0.048, 1.0)
    br.inputs["Mortar"].default_value = (0.068, 0.038, 0.018, 1.0)
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])

    # Elongated anisotropic wood grain along plank length
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 15.0, 2.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.4
    nz.inputs["Detail"].default_value = 6.0
    nz.inputs["Roughness"].default_value = 0.55
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.18
    nt.links.new(br.outputs["Color"], mix.inputs[6])
    nt.links.new(nz.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.34
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.42
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.045
    bmp.inputs["Distance"].default_value = 0.003
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_true_mirror_mat(name):
    """Pure Cycles optical silvered mirror shader (Glossy BSDF, Roughness=0.015 -> crisp true reflection!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.76, 0.82, 0.86, 1.0)
    gl.inputs["Roughness"].default_value = 0.012
    nt.links.new(gl.outputs["BSDF"], out.inputs["Surface"])
    return m


def _make_shingle_mat(name):
    """Weathered dark charcoal-brown Tudor asphalt/slate roof shingles calibrated for neutral daylight."""
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 4.6
    br.inputs["Mortar Size"].default_value = 0.025
    br.inputs["Brick Width"].default_value = 0.72
    br.inputs["Row Height"].default_value = 0.34
    # Deep dark weathered brown-charcoal matching April-2026 Street View & Esri aerial under neutral daylight!
    br.inputs["Color1"].default_value = (0.016, 0.012, 0.010, 1.0)
    br.inputs["Color2"].default_value = (0.028, 0.022, 0.018, 1.0)
    br.inputs["Mortar"].default_value = (0.008, 0.006, 0.005, 1.0)
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])

    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.8
    nz.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.28
    nt.links.new(br.outputs["Color"], mix.inputs[6])
    nt.links.new(nz.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.90
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.14

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.42
    bmp.inputs["Distance"].default_value = 0.014
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_wood_mat(name, col_a, col_b, rough=0.48, bump_str=0.06, grain_scale=6.0):
    """Smooth 3D anisotropic organic wood grain (ZERO wave corduroy striping!)."""
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (grain_scale, grain_scale * 0.22, grain_scale * 1.4)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.4
    nz.inputs["Detail"].default_value = 6.0
    nz.inputs["Roughness"].default_value = 0.55
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    nt.links.new(nz.outputs["Fac"], mix.inputs["Factor"])
    mix.inputs[6].default_value = (*col_a, 1.0)
    mix.inputs[7].default_value = (*col_b, 1.0)
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.36
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_stone_mat(name, col_a, col_b, rough=0.84, scale=5.0, bump_str=0.14):
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    nt.links.new(nz.outputs["Fac"], mix.inputs["Factor"])
    mix.inputs[6].default_value = (*col_a, 1.0)
    mix.inputs[7].default_value = (*col_b, 1.0)
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_tile_mat(name, col_a, col_b, grout, scale=3.2, rough=0.28, bump_str=0.12, w_ratio=1.0, h_ratio=1.0, offset=0.0):
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    # Works for horizontal floors (X,Y) and vertical walls (X+Y, Z) cleanly via brick scale
    if offset > 0.01:  # wall subway tile
        add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
        nt.links.new(sep.outputs["X"], add_xy.inputs[0])
        nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
        nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
        nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    else:
        nt.links.new(sep.outputs["X"], comb.inputs["X"])
        nt.links.new(sep.outputs["Y"], comb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = offset
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.018
    br.inputs["Brick Width"].default_value = w_ratio
    br.inputs["Row Height"].default_value = h_ratio
    br.inputs["Color1"].default_value = (*col_a, 1.0)
    br.inputs["Color2"].default_value = (*col_b, 1.0)
    br.inputs["Mortar"].default_value = (*grout, 1.0)
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.005
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_fabric_mat(name, col_a, col_b, rough=0.86, scale=35.0):
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    nt.links.new(nz.outputs["Fac"], mix.inputs["Factor"])
    mix.inputs[6].default_value = (*col_a, 1.0)
    mix.inputs[7].default_value = (*col_b, 1.0)
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.25
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.06
    bmp.inputs["Distance"].default_value = 0.003
    nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_metal_mat(name, col, metallic=0.92, rough=0.28):
    m, nt, bsdf = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    return m


def _make_glass_mat(name, tint=(0.76, 0.84, 0.90), alpha=0.24, rough=0.04, frosted=False):
    """Architectural single-sheet glazing with subtle fresnel reflection (never invisible void!)."""
    m, nt, bsdf = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.36 if frosted else rough
    bsdf.inputs["IOR"].default_value = 1.52
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.65
    if frosted:
        bsdf.inputs["Alpha"].default_value = 0.88
    else:
        # Mix glossy fresnel with transparent so exterior windows have realistic sky reflections!
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        tr.inputs["Color"].default_value = (0.86, 0.90, 0.94, 1.0)
        gl = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Color"].default_value = (*tint, 1.0)
        gl.inputs["Roughness"].default_value = rough
        fr = nt.nodes.new("ShaderNodeLayerWeight")
        fr.inputs["Blend"].default_value = alpha
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(fr.outputs["Facing"], mx.inputs["Fac"])
        nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
        nt.links.new(gl.outputs["BSDF"], mx.inputs[2])
        out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
        nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    return m


def _make_emissive_mat(name, col, strength=14.0):
    m, nt, bsdf = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    bsdf.inputs["Roughness"].default_value = 0.25
    return m


def _make_image_mat(name, img, rough=0.58):
    m, nt, bsdf = _new_mat(name)
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = img
    tx.extension = "EXTEND"
    nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25
    return m


def _make_persian_rug_mat(name):
    """Double-blue, gold & cream bordered procedural Persian parlor rug."""
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])
    # Distance from UV center (0.5, 0.5) for crisp concentric border + medallion!
    dx = nt.nodes.new("ShaderNodeMath"); dx.operation = "SUBTRACT"; dx.inputs[1].default_value = 0.5
    nt.links.new(sep.outputs["X"], dx.inputs[0])
    ax = nt.nodes.new("ShaderNodeMath"); ax.operation = "ABSOLUTE"
    nt.links.new(dx.outputs["Value"], ax.inputs[0])
    dy = nt.nodes.new("ShaderNodeMath"); dy.operation = "SUBTRACT"; dy.inputs[1].default_value = 0.5
    nt.links.new(sep.outputs["Y"], dy.inputs[0])
    ay = nt.nodes.new("ShaderNodeMath"); ay.operation = "ABSOLUTE"
    nt.links.new(dy.outputs["Value"], ay.inputs[0])
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    nt.links.new(ax.outputs["Value"], mx.inputs[0])
    nt.links.new(ay.outputs["Value"], mx.inputs[1])

    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.interpolation = "CONSTANT"
    e = cr.color_ramp.elements
    e[0].position = 0.00; e[0].color = (0.42, 0.30, 0.08, 1.0)   # Center gold medallion
    e[1].position = 0.14; e[1].color = (0.04, 0.09, 0.22, 1.0)   # Deep AXD navy field
    e2 = cr.color_ramp.elements.new(0.36); e2.color = (0.56, 0.48, 0.34, 1.0)  # Cream inner border
    e3 = cr.color_ramp.elements.new(0.41); e3.color = (0.14, 0.28, 0.50, 1.0)  # AXD light blue border
    e4 = cr.color_ramp.elements.new(0.46); e4.color = (0.03, 0.06, 0.16, 1.0)  # Outer dark navy edge
    nt.links.new(mx.outputs["Value"], cr.inputs["Fac"])

    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 55.0
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.18
    nt.links.new(cr.outputs["Color"], mix.inputs[6])
    nt.links.new(nz.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90
    return m


def build_materials(packed_imgs):
    mats = {}
    # Exterior Tudor Revival Materials (calibrated for neutral physical daylight AgX exp=0.0)
    mats["brick"] = _make_brick_mat(
        "AXD_Brick_Tapestry",
        col_a=(0.068, 0.020, 0.014),
        col_b=(0.018, 0.006, 0.005),
        mortar=(0.26, 0.23, 0.19),
        scale=3.8, bump_str=0.40, rough=0.86
    )
    mats["brick_nogging"] = _make_brick_mat(
        "AXD_Brick_Basketweave",
        col_a=(0.064, 0.021, 0.015),
        col_b=(0.028, 0.010, 0.007),
        mortar=(0.28, 0.24, 0.20),
        scale=5.8, bump_str=0.44, rough=0.86, basketweave=True
    )
    mats["stucco"] = _make_stone_mat(
        "AXD_Stucco_Cream",
        col_a=(0.56, 0.51, 0.42),
        col_b=(0.48, 0.44, 0.36),
        rough=0.88, scale=10.0, bump_str=0.15
    )
    mats["timber"] = _make_wood_mat(
        "AXD_Timber_Espresso",
        col_a=(0.020, 0.011, 0.008),
        col_b=(0.012, 0.007, 0.005),
        rough=0.72, bump_str=0.10, grain_scale=5.5
    )
    mats["shingle"] = _make_shingle_mat("AXD_Roof_Shingle")
    mats["flat_roof"] = _make_stone_mat(
        "AXD_FlatRoof_EPDM",
        col_a=(0.11, 0.11, 0.12),
        col_b=(0.08, 0.08, 0.09),
        rough=0.88, scale=4.0, bump_str=0.08
    )
    mats["limestone"] = _make_stone_mat(
        "AXD_Limestone_Indiana",
        col_a=(0.42, 0.38, 0.31),
        col_b=(0.35, 0.31, 0.25),
        rough=0.84, scale=5.5, bump_str=0.14
    )
    mats["concrete"] = _make_stone_mat(
        "AXD_Concrete_Steps",
        col_a=(0.35, 0.34, 0.32),
        col_b=(0.28, 0.27, 0.26),
        rough=0.88, scale=8.0, bump_str=0.16
    )
    mats["patio_stone"] = _make_tile_mat(
        "AXD_Patio_Flagstone",
        col_a=(0.30, 0.28, 0.25),
        col_b=(0.23, 0.22, 0.20),
        grout=(0.14, 0.13, 0.12),
        scale=1.6, rough=0.82, bump_str=0.18
    )
    mats["win_frame"] = _make_wood_mat(
        "AXD_Window_DarkBronze",
        col_a=(0.022, 0.015, 0.012),
        col_b=(0.014, 0.010, 0.008),
        rough=0.52, bump_str=0.04
    )
    mats["glass"] = _make_glass_mat("AXD_Glass_Clear", tint=(0.68, 0.78, 0.86), alpha=0.26, rough=0.04)
    mats["glass_frost"] = _make_glass_mat("AXD_Glass_Frosted", tint=(0.86, 0.89, 0.91), alpha=0.88, rough=0.38, frosted=True)
    mats["gold_metal"] = _make_metal_mat("AXD_Gold_Quill", (0.86, 0.68, 0.24), metallic=0.92, rough=0.22)
    mats["iron"] = _make_metal_mat("AXD_Iron_Black", (0.04, 0.04, 0.045), metallic=0.82, rough=0.42)
    mats["stainless"] = _make_metal_mat("AXD_Stainless", (0.72, 0.74, 0.76), metallic=0.94, rough=0.22)
    mats["brass"] = _make_metal_mat("AXD_Brass", (0.76, 0.58, 0.22), metallic=0.92, rough=0.26)
    mats["hvac_grey"] = _make_stone_mat("AXD_HVAC_Metal", (0.30, 0.32, 0.34), (0.22, 0.24, 0.26), rough=0.50, scale=6.0, bump_str=0.04)
    mats["foliage"] = _make_stone_mat("AXD_Foliage_Boxwood", (0.020, 0.058, 0.014), (0.008, 0.028, 0.006), rough=0.90, scale=26.0, bump_str=0.75)
    mats["foliage_dark"] = _make_stone_mat("AXD_Foliage_Deep", (0.010, 0.036, 0.008), (0.005, 0.018, 0.004), rough=0.92, scale=28.0, bump_str=0.78)
    mats["foliage_light"] = _make_stone_mat("AXD_Foliage_Spring", (0.036, 0.088, 0.018), (0.018, 0.052, 0.010), rough=0.88, scale=24.0, bump_str=0.70)
    mats["flower_gold"] = _make_stone_mat("AXD_Wreath_Yellow", (0.68, 0.56, 0.12), (0.54, 0.42, 0.08), rough=0.78, scale=18.0, bump_str=0.20)
    mats["flower_blue"] = _make_stone_mat("AXD_Wreath_Blue", (0.28, 0.42, 0.68), (0.18, 0.30, 0.54), rough=0.78, scale=18.0, bump_str=0.20)
    mats["door_espresso"] = _make_wood_mat("AXD_EntryDoor_Espresso", (0.026, 0.013, 0.008), (0.014, 0.007, 0.004), rough=0.42, bump_str=0.06, grain_scale=7.0)
    mats["cove_base"] = _make_stone_mat("AXD_Kitchen_CoveBase", (0.055, 0.055, 0.060), (0.040, 0.040, 0.045), rough=0.58, scale=10.0, bump_str=0.04)

    # Interior Architectural & Sorority Finishes (AXD Double-Blue, Gold, Cream Plaster, Rich Oak)
    mats["plaster"] = _make_stone_mat("AXD_Int_Plaster", (0.76, 0.73, 0.67), (0.72, 0.69, 0.63), rough=0.86, scale=8.0, bump_str=0.03)
    mats["plaster_ceil"] = _make_stone_mat("AXD_Int_Ceiling", (0.82, 0.80, 0.76), (0.78, 0.76, 0.72), rough=0.90, scale=8.0, bump_str=0.02)
    mats["oak_dark"] = _make_wood_mat("AXD_Int_OakDark", (0.11, 0.062, 0.034), (0.075, 0.040, 0.022), rough=0.44, bump_str=0.05)
    mats["oak_warm"] = _make_wood_mat("AXD_Int_OakWarm", (0.30, 0.19, 0.10), (0.23, 0.14, 0.072), rough=0.42, bump_str=0.05)
    mats["wood_floor"] = _make_hardwood_floor_mat("AXD_Int_Hardwood")
    mats["foyer_marble"] = _make_tile_mat(
        "AXD_Int_FoyerMarble",
        col_a=(0.76, 0.74, 0.70),
        col_b=(0.18, 0.22, 0.30),
        grout=(0.45, 0.44, 0.42),
        scale=2.2, rough=0.20, bump_str=0.03
    )
    mats["tile_kitchen"] = _make_tile_mat(
        "AXD_Int_KitchenTile",
        col_a=(0.30, 0.28, 0.26),
        col_b=(0.24, 0.22, 0.21),
        grout=(0.16, 0.15, 0.14),
        scale=3.5, rough=0.42, bump_str=0.08
    )
    mats["tile_bath"] = _make_tile_mat(
        "AXD_Int_BathTile",
        col_a=(0.82, 0.83, 0.84),
        col_b=(0.75, 0.77, 0.79),
        grout=(0.56, 0.58, 0.60),
        scale=4.5, rough=0.22, bump_str=0.05
    )
    mats["tile_subway"] = _make_tile_mat(
        "AXD_Int_SubwayTile",
        col_a=(0.84, 0.85, 0.85),
        col_b=(0.78, 0.80, 0.81),
        grout=(0.55, 0.56, 0.58),
        scale=5.0, rough=0.18, bump_str=0.06, w_ratio=0.90, h_ratio=0.38, offset=0.5
    )
    mats["carpet_navy"] = _make_fabric_mat("AXD_Carpet_Navy", (0.042, 0.085, 0.195), (0.028, 0.058, 0.145), rough=0.92, scale=42.0)
    mats["carpet_sky"] = _make_fabric_mat("AXD_Carpet_LightBlue", (0.16, 0.29, 0.44), (0.12, 0.23, 0.36), rough=0.92, scale=42.0)
    mats["carpet_cream"] = _make_fabric_mat("AXD_Carpet_Cream", (0.66, 0.63, 0.56), (0.58, 0.55, 0.49), rough=0.92, scale=42.0)
    mats["fab_navy"] = _make_fabric_mat("AXD_Fab_Navy", (0.055, 0.115, 0.26), (0.038, 0.082, 0.19), rough=0.86)
    mats["fab_sky"] = _make_fabric_mat("AXD_Fab_SkyBlue", (0.24, 0.44, 0.68), (0.18, 0.36, 0.58), rough=0.86)
    mats["fab_gold"] = _make_fabric_mat("AXD_Fab_Gold", (0.62, 0.47, 0.14), (0.50, 0.36, 0.10), rough=0.84)
    mats["fab_rose"] = _make_fabric_mat("AXD_Fab_PinkRose", (0.58, 0.24, 0.33), (0.46, 0.18, 0.26), rough=0.86)
    mats["fab_cream"] = _make_fabric_mat("AXD_Fab_Cream", (0.82, 0.80, 0.75), (0.74, 0.72, 0.67), rough=0.86)
    mats["fab_slate"] = _make_fabric_mat("AXD_Fab_Slate", (0.22, 0.25, 0.30), (0.16, 0.19, 0.24), rough=0.84)
    mats["piano_ebony"] = _make_metal_mat("AXD_Piano_Ebony", (0.022, 0.022, 0.025), metallic=0.05, rough=0.08)
    mats["porcelain"] = _make_stone_mat("AXD_Porcelain", (0.88, 0.88, 0.87), (0.84, 0.84, 0.83), rough=0.14, scale=12.0, bump_str=0.01)
    mats["mirror"] = _make_true_mirror_mat("AXD_Mirror")
    mats["porcelain_bowl"] = _make_stone_mat("AXD_Porcelain_Bowl", (0.76, 0.77, 0.78), (0.70, 0.72, 0.74), rough=0.12, scale=14.0, bump_str=0.01)
    mats["hearth_brick"] = _make_brick_mat(
        "AXD_Hearth_Brick", (0.18, 0.065, 0.038), (0.11, 0.038, 0.022), (0.30, 0.26, 0.22),
        scale=6.0, bump_str=0.35, rough=0.88
    )
    mats["screen_dark"] = _make_metal_mat("AXD_Screen", (0.04, 0.06, 0.10), metallic=0.1, rough=0.14)
    mats["red_knob"] = _make_metal_mat("AXD_RangeKnob_Red", (0.58, 0.04, 0.04), metallic=0.1, rough=0.32)
    mats["lamp_warm"] = _make_emissive_mat("AXD_Lamp_Warm", (1.0, 0.90, 0.72), strength=14.0)
    mats["lamp_ember"] = _make_emissive_mat("AXD_Fire_Ember", (1.0, 0.36, 0.06), strength=12.0)
    mats["lamp_green"] = _make_emissive_mat("AXD_Banker_Emerald", (0.03, 0.36, 0.14), strength=2.6)
    mats["exit_green"] = _make_emissive_mat("AXD_Exit_Sign", (0.08, 0.88, 0.28), strength=8.0)

    # Textured Materials (self-contained packed PIL RGBA!)
    mats["sign_tex"] = _make_image_mat("AXD_MonumentSign_Mat", packed_imgs["sign"], rough=0.78)
    mats["crest_tex"] = _make_image_mat("AXD_Crest_Mat", packed_imgs["crest"], rough=0.56)
    mats["composite_tex"] = _make_image_mat("AXD_Composite_Mat", packed_imgs["composite"], rough=0.45)
    mats["rug_persian"] = _make_persian_rug_mat("AXD_Rug_Persian")

    # Book spine palette
    for bname, col in [
        ("book_navy", (0.05, 0.11, 0.26)),
        ("book_gold", (0.56, 0.42, 0.10)),
        ("book_crimson", (0.36, 0.05, 0.07)),
        ("book_forest", (0.05, 0.22, 0.12)),
        ("book_cream", (0.68, 0.64, 0.54)),
    ]:
        mats[bname] = _make_fabric_mat(f"AXD_{bname}", col, tuple(c * 0.82 for c in col), rough=0.68)

    return mats


# ==============================================================================
# 4. BMESH BANK & LOCAL-TO-WORLD GEOMETRY PRIMITIVES (0 SAT OVERLAP HYGIENE)
# ==============================================================================
def uv_to_world(u, v, z):
    """Transform orthogonal local building (u, v, z) into exact campus world (x, y, z)."""
    return (ORIGIN_X + u * COS_T - v * SIN_T, ORIGIN_Y + u * SIN_T + v * COS_T, z)


class MeshBank:
    """Batches geometry into clean named mesh objects with per-face materials."""
    def __init__(self, mats):
        self.mats = mats
        self.bms = {}          # obj_name -> (bmesh, mat_list, mat_map)

    def get(self, obj_name, mat_key):
        if obj_name not in self.bms:
            bm = bmesh.new()
            bm.loops.layers.uv.new("UVMap")
            self.bms[obj_name] = [bm, [], {}]
        bm, mlist, mmap = self.bms[obj_name]
        if mat_key not in mmap:
            mmap[mat_key] = len(mlist)
            mlist.append(self.mats[mat_key])
        return bm, mmap[mat_key]

    def flush(self, col, root_obj):
        objs = []
        for name, (bm, mlist, _) in self.bms.items():
            # Keep vertices in exact orthogonal local (u, v, z) near origin to eliminate
            # float32 normal quantization at 390 m campus world offset; apply exact campus
            # world placement via object transform so matrix_world is bit-exact!
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            me = bpy.data.meshes.new(name)
            bm.to_mesh(me)
            bm.free()
            for mat in mlist:
                me.materials.append(mat)
            me.update()
            ob = bpy.data.objects.new(name, me)
            ob.location = (ORIGIN_X, ORIGIN_Y, 0.0)
            ob.rotation_euler = (0.0, 0.0, THETA_RAD)
            col.objects.link(ob)
            ob.parent = root_obj
            objs.append(ob)
        return objs


def add_box(bank, obj_name, mat_key, u0, u1, v0, v1, z0, z1):
    if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
        return
    bm, mi = bank.get(obj_name, mat_key)
    vs = [
        bm.verts.new((u0, v0, z0)), bm.verts.new((u1, v0, z0)),
        bm.verts.new((u1, v1, z0)), bm.verts.new((u0, v1, z0)),
        bm.verts.new((u0, v0, z1)), bm.verts.new((u1, v0, z1)),
        bm.verts.new((u1, v1, z1)), bm.verts.new((u0, v1, z1)),
    ]
    faces_idx = [
        (0, 3, 2, 1), (4, 5, 6, 7),
        (0, 1, 5, 4), (2, 3, 7, 6),
        (1, 2, 6, 5), (3, 0, 4, 7),
    ]
    for fidx in faces_idx:
        f = bm.faces.new([vs[i] for i in fidx])
        f.material_index = mi


def add_local_box(bank, obj_name, mat_key, origin_uv, t_uv, n_uv, s0, s1, z0, z1, d0, d1):
    """Box oriented along unit tangent t_uv (s0..s1) and unit outward normal n_uv (d0..d1)."""
    if s1 <= s0 + 1e-5 or d1 <= d0 + 1e-5 or z1 <= z0 + 1e-5:
        return
    bm, mi = bank.get(obj_name, mat_key)
    ou, ov = origin_uv
    tu, tv = t_uv
    nu, nv = n_uv
    def P(s, d, z):
        return (ou + tu * s + nu * d, ov + tv * s + nv * d, z)
    vs = [
        bm.verts.new(P(s0, d0, z0)), bm.verts.new(P(s1, d0, z0)),
        bm.verts.new(P(s1, d1, z0)), bm.verts.new(P(s0, d1, z0)),
        bm.verts.new(P(s0, d0, z1)), bm.verts.new(P(s1, d0, z1)),
        bm.verts.new(P(s1, d1, z1)), bm.verts.new(P(s0, d1, z1)),
    ]
    for fidx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
        f = bm.faces.new([vs[i] for i in fidx])
        f.material_index = mi


def add_quad(bank, obj_name, mat_key, p0, p1, p2, p3, uv=False):
    bm, mi = bank.get(obj_name, mat_key)
    uv_lay = bm.loops.layers.uv.active
    vs = [bm.verts.new(p) for p in (p0, p1, p2, p3)]
    try:
        f = bm.faces.new(vs)
        f.material_index = mi
        if uv and uv_lay is not None:
            uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
            for lp, coord in zip(f.loops, uvs):
                lp[uv_lay].uv = coord
    except ValueError:
        pass


def add_poly(bank, obj_name, mat_key, pts):
    if len(pts) < 3:
        return
    bm, mi = bank.get(obj_name, mat_key)
    vs = [bm.verts.new(p) for p in pts]
    try:
        f = bm.faces.new(vs)
        f.material_index = mi
    except ValueError:
        pass


def add_prism(bank, obj_name, mat_key, poly_2d, z0, z1):
    """Extrude a 2D polygon (in U,V) vertically from z0 to z1."""
    n = len(poly_2d)
    if n < 3 or z1 <= z0 + 1e-5:
        return
    bm, mi = bank.get(obj_name, mat_key)
    vb = [bm.verts.new((u, v, z0)) for (u, v) in poly_2d]
    vt = [bm.verts.new((u, v, z1)) for (u, v) in poly_2d]
    try:
        fb = bm.faces.new(list(reversed(vb))); fb.material_index = mi
    except ValueError:
        pass
    try:
        ft = bm.faces.new(vt); ft.material_index = mi
    except ValueError:
        pass
    for i in range(n):
        j = (i + 1) % n
        try:
            fs = bm.faces.new([vb[i], vb[j], vt[j], vt[i]]); fs.material_index = mi
        except ValueError:
            pass


def add_cyl(bank, obj_name, mat_key, cu, cv, z0, z1, r0, r1, segs=12, smooth=True):
    bm, mi = bank.get(obj_name, mat_key)
    vb, vt = [], []
    for k in range(segs):
        a = 2.0 * math.pi * k / segs
        ca, sa = math.cos(a), math.sin(a)
        vb.append(bm.verts.new((cu + r0 * ca, cv + r0 * sa, z0)))
        vt.append(bm.verts.new((cu + r1 * ca, cv + r1 * sa, z1)))
    for k in range(segs):
        kn = (k + 1) % segs
        f = bm.faces.new([vb[k], vb[kn], vt[kn], vt[k]])
        f.material_index = mi; f.smooth = smooth
    f1 = bm.faces.new(list(reversed(vb))); f1.material_index = mi
    f2 = bm.faces.new(vt); f2.material_index = mi


def add_rod(bank, obj_name, mat_key, p0, p1, r=0.025, segs=8):
    """Smooth cylindrical rod/rail connecting p0 -> p1."""
    bm, mi = bank.get(obj_name, mat_key)
    v0, v1 = Vector(p0), Vector(p1)
    d = v1 - v0
    if d.length < 1e-5:
        return
    ax = d.normalized()
    ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
    u = ax.cross(ref).normalized()
    v = ax.cross(u).normalized()
    r0_vs, r1_vs = [], []
    for k in range(segs):
        a = 2.0 * math.pi * k / segs
        off = (u * math.cos(a) + v * math.sin(a)) * r
        r0_vs.append(bm.verts.new(v0 + off))
        r1_vs.append(bm.verts.new(v1 + off))
    for k in range(segs):
        kn = (k + 1) % segs
        f = bm.faces.new([r0_vs[k], r0_vs[kn], r1_vs[kn], r1_vs[k]])
        f.material_index = mi; f.smooth = True
    f_a = bm.faces.new(list(reversed(r0_vs))); f_a.material_index = mi
    f_b = bm.faces.new(r1_vs); f_b.material_index = mi


def add_ellipsoid(bank, obj_name, mat_key, cu, cv, cz, rx, ry, rz, yaw_deg=0.0, u_seg=12, v_seg=6):
    """Smooth parametric ellipsoid (plush pillows, organic foliage clusters, bowls)."""
    bm, mi = bank.get(obj_name, mat_key)
    a = math.radians(yaw_deg)
    t = (math.cos(a), math.sin(a))
    n = (-math.sin(a), math.cos(a))
    v_bot = bm.verts.new((cu, cv, cz - rz))
    v_top = bm.verts.new((cu, cv, cz + rz))
    rings = []
    for iv in range(1, v_seg):
        phi = -0.5 * math.pi + math.pi * iv / v_seg
        cp, sp = math.cos(phi), math.sin(phi)
        ring = []
        for iu in range(u_seg):
            th = 2.0 * math.pi * iu / u_seg
            lu = rx * cp * math.cos(th)
            lv = ry * cp * math.sin(th)
            lz = cz + rz * sp
            ring.append(bm.verts.new((cu + t[0] * lu + n[0] * lv, cv + t[1] * lu + n[1] * lv, lz)))
        rings.append(ring)
    for iu in range(u_seg):
        inxt = (iu + 1) % u_seg
        for fvs in ((v_bot, rings[0][inxt], rings[0][iu]), (v_top, rings[-1][iu], rings[-1][inxt])):
            try:
                f = bm.faces.new(fvs); f.material_index = mi; f.smooth = True
            except ValueError:
                pass
    for ir in range(len(rings) - 1):
        for iu in range(u_seg):
            inxt = (iu + 1) % u_seg
            try:
                f = bm.faces.new((rings[ir][iu], rings[ir][inxt], rings[ir + 1][inxt], rings[ir + 1][iu]))
                f.material_index = mi; f.smooth = True
            except ValueError:
                pass


# ==============================================================================
# 5. PUNCHED TUDOR WALL & HALF-TIMBERING SYSTEM (0 SAT OVERLAP BY CONSTRUCTION!)
# ==============================================================================
def add_window_unit(bank, o, t, n, sa, sb, za, zb, style="paired", wall_t=WALL_T, frosted=False):
    """Punched Tudor casement/double-hung window or French door with full interior oak casing & 1-sheet glazing (0 SAT even at 400m campus world coords!)."""
    w = sb - sa
    h = zb - za
    mat_fr = "win_frame"
    mat_gl = "glass_frost" if frosted else "glass"
    # Outer dark-bronze frame strictly >=15mm clear of punched opening planes -> 0 SAT!
    fr_t = 0.058
    add_local_box(bank, "Ext_Windows", mat_fr, o, t, n, sa + 0.015, sb - 0.015, zb - fr_t, zb - 0.015, -0.195, -0.045)
    add_local_box(bank, "Ext_Windows", mat_fr, o, t, n, sa + 0.015, sb - 0.015, za + 0.015, za + fr_t, -0.195, -0.045)
    add_local_box(bank, "Ext_Windows", mat_fr, o, t, n, sa + 0.015, sa + fr_t, za + fr_t + 0.002, zb - fr_t - 0.002, -0.195, -0.045)
    add_local_box(bank, "Ext_Windows", mat_fr, o, t, n, sb - fr_t, sb - 0.015, za + fr_t + 0.002, zb - fr_t - 0.002, -0.195, -0.045)

    # Exterior sloped sill & trim strictly >=15mm clear of punched opening planes & outer wall face (0 SAT!)
    if not style.startswith("french") and not style.startswith("door"):
        add_local_box(bank, "Ext_Trim", "win_frame", o, t, n, sa - 0.062, sb + 0.062, za - 0.078, za - 0.015, 0.015, 0.072)
        add_local_box(bank, "Ext_Trim", "win_frame", o, t, n, sa - 0.062, sb + 0.062, zb + 0.015, zb + 0.082, 0.015, 0.062)
        add_local_box(bank, "Ext_Trim", "win_frame", o, t, n, sa - 0.062, sa - 0.015, za - 0.014, zb + 0.014, 0.015, 0.052)
        add_local_box(bank, "Ext_Trim", "win_frame", o, t, n, sb + 0.015, sb + 0.062, za - 0.014, zb + 0.014, 0.015, 0.052)

    # Full-depth interior oak window jambs, sill & casing staggered >=17mm clear of Ext_Windows & plaster (0 SAT!)
    d_in = -wall_t
    add_local_box(bank, "Int_WoodTrim", "oak_dark", o, t, n, sa + 0.032, sb - 0.032, zb - 0.054, zb - 0.032, d_in - 0.014, -0.215)
    add_local_box(bank, "Int_WoodTrim", "oak_dark", o, t, n, sa + 0.032, sb - 0.032, za + 0.032, za + 0.054, d_in - 0.014, -0.215)
    add_local_box(bank, "Int_WoodTrim", "oak_dark", o, t, n, sa + 0.032, sa + 0.054, za + 0.056, zb - 0.056, d_in - 0.014, -0.215)
    add_local_box(bank, "Int_WoodTrim", "oak_dark", o, t, n, sb - 0.054, sb - 0.032, za + 0.056, zb - 0.056, d_in - 0.014, -0.215)
    # Interior casing surround proud into room (d_in-0.034 .. d_in-0.014 -> >=14mm clear of plaster & opening -> 0 SAT!)
    add_local_box(bank, "Int_WoodTrim", "oak_dark", o, t, n, sa - 0.068, sb + 0.068, zb + 0.015, zb + 0.078, d_in - 0.034, d_in - 0.014)
    if not style.startswith("french") and not style.startswith("door"):
        add_local_box(bank, "Int_WoodTrim", "oak_dark", o, t, n, sa - 0.088, sb + 0.088, za - 0.058, za - 0.015, d_in - 0.052, d_in - 0.014)
    add_local_box(bank, "Int_WoodTrim", "oak_dark", o, t, n, sa - 0.068, sa - 0.015, za - 0.014, zb + 0.014, d_in - 0.034, d_in - 0.014)
    add_local_box(bank, "Int_WoodTrim", "oak_dark", o, t, n, sb + 0.015, sb + 0.068, za - 0.014, zb + 0.014, d_in - 0.034, d_in - 0.014)

    # Mullions & muntins
    n_cols = 3 if style == "triple" else (2 if style in ("paired", "french_2") else 1)
    if style == "door_service":
        # Solid lower oak/espresso service door w/ upper 4-lite vision window (>=15mm clear of frame -> 0 SAT!)
        add_local_box(bank, "Ext_Windows", "timber", o, t, n, sa + fr_t + 0.016, sb - fr_t - 0.016, za + fr_t + 0.016, za + 1.08, -0.165, -0.105)
        add_local_box(bank, "Ext_Windows", "timber", o, t, n, sa + fr_t + 0.016, sa + 0.145, za + 1.08, zb - fr_t - 0.016, -0.165, -0.105)
        add_local_box(bank, "Ext_Windows", "timber", o, t, n, sb - 0.145, sb - fr_t - 0.016, za + 1.08, zb - fr_t - 0.016, -0.165, -0.105)
        add_local_box(bank, "Ext_Windows", "brass", o, t, n, sb - 0.12, sb - 0.07, za + 0.94, za + 1.06, -0.088, -0.050)
        sm = 0.5 * (sa + sb); zm = 0.5 * (za + 1.08 + zb - fr_t)
        add_local_box(bank, "Ext_Windows", mat_fr, o, t, n, sm - 0.014, sm + 0.014, za + 1.096, zb - fr_t - 0.016, -0.15, -0.11)
        add_local_box(bank, "Ext_Windows", mat_fr, o, t, n, sa + 0.160, sb - 0.160, zm - 0.014, zm + 0.014, -0.15, -0.11)
        p0 = (o[0] + t[0]*(sa+0.145) + n[0]*(-0.13), o[1] + t[1]*(sa+0.145) + n[1]*(-0.13), za + 1.08)
        p1 = (o[0] + t[0]*(sb-0.145) + n[0]*(-0.13), o[1] + t[1]*(sb-0.145) + n[1]*(-0.13), za + 1.08)
        p2 = (o[0] + t[0]*(sb-0.145) + n[0]*(-0.13), o[1] + t[1]*(sb-0.145) + n[1]*(-0.13), zb - fr_t - 0.016)
        p3 = (o[0] + t[0]*(sa+0.145) + n[0]*(-0.13), o[1] + t[1]*(sa+0.145) + n[1]*(-0.13), zb - fr_t - 0.016)
        add_quad(bank, "Ext_Glass", mat_gl, p0, p1, p2, p3)
        return

    for k in range(1, n_cols):
        sm = sa + k * w / n_cols
        add_local_box(bank, "Ext_Windows", mat_fr, o, t, n, sm - 0.032, sm + 0.032, za + fr_t, zb - fr_t, -0.20, -0.05)
    # Horizontal meeting rail (double-hung / French transoms)
    if style.startswith("french"):
        add_local_box(bank, "Ext_Windows", mat_fr, o, t, n, sa + fr_t, sb - fr_t, za + fr_t, za + 0.28, -0.18, -0.09)
        for z_bar in (za + 0.85, za + 1.45, za + 1.98):
            if z_bar < zb - 0.14:
                add_local_box(bank, "Ext_Windows", mat_fr, o, t, n, sa + fr_t, sb - fr_t, z_bar - 0.014, z_bar + 0.014, -0.16, -0.10)
        # Brass door handles
        sm = 0.5 * (sa + sb)
        add_local_box(bank, "Ext_Windows", "brass", o, t, n, sm - 0.08, sm - 0.05, za + 0.96, za + 1.12, -0.08, -0.04)
        add_local_box(bank, "Ext_Windows", "brass", o, t, n, sm + 0.05, sm + 0.08, za + 0.96, za + 1.12, -0.08, -0.04)
    else:
        zm = za + 0.52 * h
        add_local_box(bank, "Ext_Windows", mat_fr, o, t, n, sa + fr_t, sb - fr_t, zm - 0.018, zm + 0.018, -0.17, -0.09)

    # Single-sheet exterior architectural glazing (1 clean quad per window!)
    d_gl = -0.13
    g_sa, g_sb = sa + fr_t + 0.002, sb - fr_t - 0.002
    g_za = (za + 0.282) if style.startswith("french") else (za + fr_t + 0.002)
    g_zb = zb - fr_t - 0.002
    def GP(s, z):
        return (o[0] + t[0]*s + n[0]*d_gl, o[1] + t[1]*s + n[1]*d_gl, z)
    add_quad(bank, "Ext_Glass", mat_gl, GP(g_sa, g_za), GP(g_sb, g_za), GP(g_sb, g_zb), GP(g_sa, g_zb))


def add_tudor_wall(bank, origin_uv, t_uv, n_uv, length, z0, z1, openings,
                   mat_ext="brick", mat_int="plaster", wall_t=WALL_T,
                   trim_out_start=0.0, trim_out_end=0.0,
                   inset_in_start=0.0, inset_in_end=0.0,
                   plinth=False, half_timber=False, ht_z_split=None,
                   x_brace_start=False, x_brace_end=False):
    """
    Build a punched exterior wall segment with separate outer masonry/stucco leaf (d=-0.20..0.00)
    and interior plaster leaf (d=-wall_t..-0.205 -> 5mm air gap, ZERO diff-mat coplanar overlap!),
    optional limestone plinth/water-table, and crisp proud Tudor half-timbering (+0.010..+0.045 m).
    openings: list of (s0, s1, za, zb, style) or (s0, s1, za, zb, style, frosted)
    """
    o = origin_uv
    t = t_uv
    n = n_uv

    # Partition (s, z) grid cleanly around openings so outer & inner leaves have TRUE punched holes!
    s_cuts = sorted(set([0.0, length] + [v for op in openings for v in (op[0], op[1]) if 0.0 < v < length]))
    z_cuts = sorted(set([z0, z1] + ([ht_z_split] if (ht_z_split and z0 < ht_z_split < z1) else [])
                        + [v for op in openings for v in (op[2], op[3]) if z0 < v < z1]))

    def is_open(sa, sb, za, zb):
        sm, zm = 0.5 * (sa + sb), 0.5 * (za + zb)
        for op in openings:
            if op[0] < sm < op[1] and op[2] < zm < op[3]:
                return True
        return False

    for i in range(len(s_cuts) - 1):
        sa, sb = s_cuts[i], s_cuts[i + 1]
        # Outer leaf trimmed at corners so perpendicular walls NEVER overlap!
        osa = max(sa, trim_out_start)
        osb = min(sb, length - trim_out_end)
        # Inner leaf inset at corners so perpendicular plaster walls meet cleanly with 0 SAT!
        isa = max(sa, inset_in_start)
        isb = min(sb, length - inset_in_end)
        for j in range(len(z_cuts) - 1):
            za, zb = z_cuts[j], z_cuts[j + 1]
            if is_open(sa, sb, za, zb):
                continue
            zm = 0.5 * (za + zb)
            ext_m = mat_ext
            if ht_z_split is not None:
                ext_m = "stucco" if zm > ht_z_split else "brick"
            if osb > osa + 1e-4:
                add_local_box(bank, "Ext_Walls", ext_m, o, t, n, osa, osb, za, zb, -0.20, 0.0)
            if mat_int and isb > isa + 1e-4:
                # 8mm air cavity strictly clear of outer masonry leaf (-0.20..0.0) -> 0 SAT!
                add_local_box(bank, "Int_Walls", mat_int, o, t, n, isa, isb, za, zb, -wall_t, -0.208)

    # Insert all punched window/door assemblies
    for op in openings:
        sa, sb, za, zb, style = op[:5]
        fr = op[5] if len(op) > 5 else False
        if style != "arch_open":
            add_window_unit(bank, o, t, n, sa, sb, za, zb, style=style, wall_t=wall_t, frosted=fr)

    # Raised limestone water-table plinth band at ground (proud +0.015..+0.042, Z=0.04..0.42 -> 0 SAT!)
    if plinth and z0 <= 0.10:
        door_spans = sorted((op[0] - 0.08, op[1] + 0.08) for op in openings if op[2] <= Z_FL_1 + 0.15)
        cur = trim_out_start
        for da, db in door_spans + [(length - trim_out_end, length - trim_out_end)]:
            if da > cur + 0.05:
                add_local_box(bank, "Ext_Trim", "limestone", o, t, n, cur, min(da, length - trim_out_end), 0.04, 0.42, 0.015, 0.042)
            cur = max(cur, db)

    # Crisp proud dark-espresso Tudor half-timbering (+0.015..+0.055 proud of stucco, >=22mm clear of window jambs -> 0 SAT!)
    if half_timber:
        hz0 = ht_z_split if ht_z_split is not None else z0
        hz1 = z1
        s_a = trim_out_start + 0.02
        s_b = length - trim_out_end - 0.02
        if hz1 > hz0 + 0.5 and s_b > s_a + 0.4:
            add_local_box(bank, "Ext_HalfTimber", "timber", o, t, n, s_a, s_b, hz0 - 0.08, hz0 + 0.09, 0.015, 0.056)
            add_local_box(bank, "Ext_HalfTimber", "timber", o, t, n, s_a, s_b, hz1 - 0.15, hz1 - 0.016, 0.015, 0.054)
            win_ops = [op for op in openings if op[3] > hz0 + 0.2 and op[2] < hz1 - 0.1]
            z_sill = hz0 + 0.62
            z_head = hz1 - 0.48
            for z_rail in (z_sill, z_head):
                if hz0 + 0.25 < z_rail < hz1 - 0.22:
                    cur = s_a
                    for op in sorted(win_ops, key=lambda x: x[0]):
                        if op[2] < z_rail + 0.08 and op[3] > z_rail - 0.08:
                            if op[0] - 0.08 > cur + 0.06:
                                add_local_box(bank, "Ext_HalfTimber", "timber", o, t, n, cur, op[0] - 0.08, z_rail - 0.06, z_rail + 0.06, 0.015, 0.048)
                            cur = max(cur, op[1] + 0.08)
                    if s_b > cur + 0.06:
                        add_local_box(bank, "Ext_HalfTimber", "timber", o, t, n, cur, s_b, z_rail - 0.06, z_rail + 0.06, 0.015, 0.048)
            n_bays = max(2, int(round((s_b - s_a) / 1.45)))
            posts = [s_a + 0.08, s_b - 0.08]
            for k in range(1, n_bays):
                ps = s_a + k * (s_b - s_a) / n_bays
                if not any(op[0] - 0.24 < ps < op[1] + 0.24 for op in win_ops):
                    posts.append(ps)
            for op in win_ops:
                posts.append(max(s_a + 0.12, op[0] - 0.15))
                posts.append(min(s_b - 0.12, op[1] + 0.15))
            for ps in sorted(posts):
                add_local_box(bank, "Ext_HalfTimber", "timber", o, t, n, ps - 0.058, ps + 0.058, hz0 + 0.105, hz1 - 0.165, 0.016, 0.050)
            # Signature diagonal Tudor corner braces (SE & SW corners matching April-2026 photos!)
            def add_diag_timber(s_lo, s_hi, z_lo, z_hi):
                p0 = (o[0] + t[0]*s_lo + n[0]*0.028, o[1] + t[1]*s_lo + n[1]*0.028, z_lo)
                p1 = (o[0] + t[0]*s_hi + n[0]*0.028, o[1] + t[1]*s_hi + n[1]*0.028, z_hi)
                v0, v1 = Vector(p0), Vector(p1)
                dv = (v1 - v0).normalized()
                nv = Vector((n[0], n[1], 0.0))
                pv = dv.cross(nv).normalized() * 0.058
                nv_off = nv * 0.016
                bm, mi = bank.get("Ext_HalfTimber", "timber")
                q = [
                    bm.verts.new(v0 - pv - nv_off), bm.verts.new(v1 - pv - nv_off),
                    bm.verts.new(v1 + pv - nv_off), bm.verts.new(v0 + pv - nv_off),
                    bm.verts.new(v0 - pv + nv_off), bm.verts.new(v1 - pv + nv_off),
                    bm.verts.new(v1 + pv + nv_off), bm.verts.new(v0 + pv + nv_off),
                ]
                for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
                    f = bm.faces.new([q[idx] for idx in fi]); f.material_index = mi

            if x_brace_start and s_b - s_a > 1.2:
                add_diag_timber(s_a + 0.16, s_a + 0.92, hz0 + 0.68, hz1 - 0.52)
                add_diag_timber(s_a + 0.92, s_a + 0.16, hz0 + 0.68, hz1 - 0.52)
            if x_brace_end and s_b - s_a > 1.2:
                add_diag_timber(s_b - 0.92, s_b - 0.16, hz0 + 0.68, hz1 - 0.52)
                add_diag_timber(s_b - 0.16, s_b - 0.92, hz0 + 0.68, hz1 - 0.52)


def add_gable_wall(bank, origin_uv, t_uv, n_uv, s_lo, s_hi, s_peak, z_base, z_peak,
                   mat_ext="stucco", mat_int="plaster", wall_t=WALL_T,
                   win_span=None, win_z=None, half_timber=True, cat_slide_lo=None, z_eave_hi=None):
    """
    Build a watertight triangular (or asymmetrical cat-slide!) Tudor gable wall with optional
    punched attic/2F window, proud half-timbering, and crisp timber bargeboards.
    When z_eave_hi > z_base, the s_hi side rises vertically to z_eave_hi before sloping to s_peak (exact AXD Central Entry Gable!).
    """
    o, t, n = origin_uv, t_uv, n_uv
    z_hi_eave = z_eave_hi if z_eave_hi is not None else z_base
    z_lo_eave = cat_slide_lo if cat_slide_lo is not None else z_base

    def P(s, d, z):
        return (o[0] + t[0]*s + n[0]*d, o[1] + t[1]*s + n[1]*d, z)

    def z_roof_at(s):
        if s <= s_peak:
            frac = (s - s_lo) / max(1e-4, s_peak - s_lo)
            return z_lo_eave + frac * (z_peak - z_lo_eave)
        else:
            frac = (s_hi - s) / max(1e-4, s_hi - s_peak)
            return z_hi_eave + frac * (z_peak - z_hi_eave)

    # Outer & inner extruded panels cleanly split around optional window
    if win_span and win_z:
        wa, wb = win_span
        za, zb = win_z
        def add_slice(sa, sb, d_a, d_b, mat_k, obj_n):
            if sb <= sa + 1e-4:
                return
            z_ta, z_tb = z_roof_at(sa), z_roof_at(sb)
            pts_f = [(sa, z_base), (sb, z_base), (sb, z_tb)]
            if sa < s_peak < sb:
                pts_f.append((s_peak, z_peak))
            pts_f.append((sa, z_ta))
            # Remove degenerate near-duplicate vertices
            clean_pts = []
            for pt in pts_f:
                if not clean_pts or math.hypot(pt[0] - clean_pts[-1][0], pt[1] - clean_pts[-1][1]) > 1e-4:
                    clean_pts.append(pt)
            if len(clean_pts) > 1 and math.hypot(clean_pts[0][0] - clean_pts[-1][0], clean_pts[0][1] - clean_pts[-1][1]) <= 1e-4:
                clean_pts.pop()
            if len(clean_pts) < 3:
                return
            bm, mi = bank.get(obj_n, mat_k)
            va = [bm.verts.new(P(s, d_a, z)) for (s, z) in clean_pts]
            vb = [bm.verts.new(P(s, d_b, z)) for (s, z) in clean_pts]
            try:
                f1 = bm.faces.new(list(reversed(va))); f1.material_index = mi
                f2 = bm.faces.new(vb); f2.material_index = mi
            except ValueError:
                pass
            nn = len(clean_pts)
            for k in range(nn):
                kn = (k + 1) % nn
                try:
                    fs = bm.faces.new([va[k], va[kn], vb[kn], vb[k]]); fs.material_index = mi
                except ValueError:
                    pass

        add_slice(s_lo, wa, -0.20, 0.0, mat_ext, "Ext_Walls")
        add_slice(wb, s_hi, -0.20, 0.0, mat_ext, "Ext_Walls")
        if mat_int:
            add_slice(s_lo + 0.34, wa, -wall_t, -0.208, mat_int, "Int_Walls")
            add_slice(wb, s_hi - 0.34, -wall_t, -0.208, mat_int, "Int_Walls")
        # Below window
        if za > z_base + 0.04:
            add_local_box(bank, "Ext_Walls", mat_ext, o, t, n, wa, wb, z_base, za, -0.20, 0.0)
            if mat_int:
                add_local_box(bank, "Int_Walls", mat_int, o, t, n, wa, wb, z_base, za, -wall_t, -0.208)
        # Above window up to gable peak
        pts_up = [(wa, zb), (wb, zb), (wb, z_roof_at(wb))]
        if wa < s_peak < wb:
            pts_up.append((s_peak, z_peak))
        pts_up.append((wa, z_roof_at(wa)))
        for obj_n, mk, da, db in [("Ext_Walls", mat_ext, -0.20, 0.0), ("Int_Walls", mat_int, -wall_t, -0.208)]:
            if not mk: continue
            bm, mi = bank.get(obj_n, mk)
            va = [bm.verts.new(P(s, da, z)) for (s, z) in pts_up]
            vb = [bm.verts.new(P(s, db, z)) for (s, z) in pts_up]
            try:
                f1 = bm.faces.new(list(reversed(va))); f1.material_index = mi
                f2 = bm.faces.new(vb); f2.material_index = mi
            except ValueError:
                pass
            for k in range(len(pts_up)):
                kn = (k + 1) % len(pts_up)
                try:
                    fs = bm.faces.new([va[k], va[kn], vb[kn], vb[k]]); fs.material_index = mi
                except ValueError:
                    pass
        add_window_unit(bank, o, t, n, wa, wb, za, zb, style="paired", wall_t=wall_t)
    else:
        pts_g = [(s_lo, z_base), (s_hi, z_base)]
        if z_hi_eave > z_base + 0.05:
            pts_g.append((s_hi, z_hi_eave))
        pts_g.append((s_peak, z_peak))
        if z_lo_eave > z_base + 0.05:
            pts_g.append((s_lo, z_lo_eave))
        for obj_n, mk, da, db in [("Ext_Walls", mat_ext, -0.20, 0.0), ("Int_Walls", mat_int, -wall_t, -0.208)]:
            if not mk: continue
            bm, mi = bank.get(obj_n, mk)
            va = [bm.verts.new(P(s, da, z)) for (s, z) in pts_g]
            vb = [bm.verts.new(P(s, db, z)) for (s, z) in pts_g]
            try:
                f1 = bm.faces.new(list(reversed(va))); f1.material_index = mi
                f2 = bm.faces.new(vb); f2.material_index = mi
            except ValueError:
                pass
            for k in range(len(pts_g)):
                kn = (k + 1) % len(pts_g)
                try:
                    fs = bm.faces.new([va[k], va[kn], vb[kn], vb[k]]); fs.material_index = mi
                except ValueError:
                    pass

    # Proud Tudor gable half-timbering (+0.015..+0.056 -> 0 SAT!) + bold dark-espresso bargeboards
    if half_timber:
        add_local_box(bank, "Ext_HalfTimber", "timber", o, t, n, s_lo + 0.06, s_hi - 0.06, z_base - 0.06, z_base + 0.10, 0.015, 0.054)
        z_col = (win_z[1] + 0.14) if win_z else (z_base + 0.52 * (z_peak - z_base))
        if z_col < z_peak - 0.45:
            frac_l = (z_col - z_lo_eave) / max(1e-4, z_peak - z_lo_eave)
            s_cl = s_lo + max(0.0, frac_l) * (s_peak - s_lo)
            frac_r = (z_col - z_hi_eave) / max(1e-4, z_peak - z_hi_eave)
            s_cr = s_hi - max(0.0, frac_r) * (s_hi - s_peak)
            if s_cr > s_cl + 0.35:
                add_local_box(bank, "Ext_HalfTimber", "timber", o, t, n, s_cl + 0.12, s_cr - 0.12, z_col - 0.06, z_col + 0.06, 0.015, 0.050)
                add_local_box(bank, "Ext_HalfTimber", "timber", o, t, n, s_peak - 0.058, s_peak + 0.058, z_col + 0.075, z_peak - 0.28, 0.015, 0.050)
        studs = [win_span[0] - 0.15, win_span[1] + 0.15] if win_span else [s_peak]
        if z_hi_eave > z_base + 0.25:
            studs.append(s_hi - 0.08)
        for ps in studs:
            z_top_p = z_roof_at(ps) - 0.26
            if z_top_p > z_base + 0.35:
                add_local_box(bank, "Ext_HalfTimber", "timber", o, t, n, ps - 0.058, ps + 0.058, z_base + 0.115, z_top_p, 0.015, 0.050)

    # Crisp dark-espresso angled Tudor bargeboards along both gable rakes (proud +0.07..+0.27 strictly clear of half-timbering -> 0 SAT!)
    rakes = [((s_lo - 0.24, z_lo_eave - 0.22), (s_peak, z_peak + 0.08))]
    if z_hi_eave > z_base + 0.25:
        rakes.append(((s_hi + 0.18, z_hi_eave - 0.14), (s_peak, z_peak + 0.08)))
    else:
        rakes.append(((s_hi + 0.24, z_hi_eave - 0.22), (s_peak, z_peak + 0.08)))
    for (p_a, p_b) in rakes:
        v0 = Vector(P(p_a[0], 0.17, p_a[1]))
        v1 = Vector(P(p_b[0], 0.17, p_b[1]))
        dv = (v1 - v0).normalized()
        nv = Vector((n[0], n[1], 0.0))
        pv = dv.cross(nv).normalized()
        if pv.z > 0:
            pv = -pv
        th_p = pv * 0.18
        nv_h = nv * 0.10
        bm, mi = bank.get("Ext_RoofTrim", "timber")
        vs = [
            bm.verts.new(v0 - nv_h), bm.verts.new(v1 - nv_h),
            bm.verts.new(v1 + th_p - nv_h), bm.verts.new(v0 + th_p - nv_h),
            bm.verts.new(v0 + nv_h), bm.verts.new(v1 + nv_h),
            bm.verts.new(v1 + th_p + nv_h), bm.verts.new(v0 + th_p + nv_h),
        ]
        for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            f = bm.faces.new([vs[idx] for idx in fi]); f.material_index = mi


def add_sloped_quad_punched(bank, obj_name, mat_key, p_bl, p_br, p_tr, p_tl, holes_st=None):
    """
    Build a planar sloped roof or interior sloped plaster ceiling quad punched cleanly with
    rectangular dormer openings in normalized (s in [0,1] along bottom->top edge, t in [0,1] along left->right edge)!
    """
    if not holes_st:
        add_quad(bank, obj_name, mat_key, p_bl, p_br, p_tr, p_tl)
        return
    p00, p10, p11, p01 = Vector(p_bl), Vector(p_br), Vector(p_tr), Vector(p_tl)
    def Q(s, t):
        # s: 0..1 from bl->br / tl->tr (along eave); t: 0..1 from bl->tl / br->tr (up slope)
        bot = p00.lerp(p10, s)
        top = p01.lerp(p11, s)
        v = bot.lerp(top, t)
        return (v.x, v.y, v.z)
    s_cuts = sorted(set([0.0, 1.0] + [max(0.0, min(1.0, v)) for h in holes_st for v in (h[0], h[1])]))
    t_cuts = sorted(set([0.0, 1.0] + [max(0.0, min(1.0, v)) for h in holes_st for v in (h[2], h[3])]))
    for i in range(len(s_cuts) - 1):
        sa, sb = s_cuts[i], s_cuts[i + 1]
        if sb <= sa + 1e-4: continue
        for j in range(len(t_cuts) - 1):
            ta, tb = t_cuts[j], t_cuts[j + 1]
            if tb <= ta + 1e-4: continue
            sm, tm = 0.5 * (sa + sb), 0.5 * (ta + tb)
            if any(h[0] < sm < h[1] and h[2] < tm < h[3] for h in holes_st):
                continue
            add_quad(bank, obj_name, mat_key, Q(sa, ta), Q(sb, ta), Q(sb, tb), Q(sa, tb))


def add_tudor_dormer(bank, u_face, v_center, z_base, width=1.95, height=1.52, depth=1.65, face="E", roof_slope=0.92,
                     d_knee=None, d_top=None, z_knee=7.90):
    """
    Authentic Alpha Xi Delta flat-faced hipped-cheek Tudor roof dormer (matching April-2026 photos!):
    - Open transparent paired dark-bronze window opening into a REAL recessed plaster-lined 3F dormer alcove
      (ZERO opaque white drywall backing!)
    - Warm cream-stucco triangular side cheeks trimmed along the roof slope + dark timber raking border
    - Dark-brown shingle sloped dormer cap + interior plaster alcove ceiling, cheeks & dark-oak windowsill
    """
    hw = 0.5 * width
    sgn = 1.0 if face in ("E", "N") else -1.0
    if face in ("E", "W"):
        o = (u_face, v_center)
        t = (0.0, 1.0) if face == "E" else (0.0, -1.0)
        n = (sgn, 0.0)
    else:
        o = (v_center, u_face)  # here u_face = V coord, v_center = U center
        t = (-1.0, 0.0) if face == "N" else (1.0, 0.0)
        n = (0.0, sgn)

    # Front dormer surround + punched paired window (0 SAT!)
    add_local_box(bank, "Ext_Dormers", "timber", o, t, n, -hw, hw, z_base, z_base + 0.14, -0.16, 0.04)
    add_local_box(bank, "Ext_Dormers", "timber", o, t, n, -hw, hw, z_base + height - 0.16, z_base + height, -0.16, 0.06)
    add_local_box(bank, "Ext_Dormers", "timber", o, t, n, -hw, -hw + 0.16, z_base + 0.148, z_base + height - 0.168, -0.16, 0.04)
    add_local_box(bank, "Ext_Dormers", "timber", o, t, n, hw - 0.16, hw, z_base + 0.148, z_base + height - 0.168, -0.16, 0.04)
    # Center mullion + horizontal meeting rail + single-sheet transparent glass
    add_local_box(bank, "Ext_Windows", "win_frame", o, t, n, -0.032, 0.032, z_base + 0.148, z_base + height - 0.168, -0.11, -0.01)
    zm = z_base + 0.52 * height
    add_local_box(bank, "Ext_Windows", "win_frame", o, t, n, -hw + 0.168, hw - 0.168, zm - 0.018, zm + 0.018, -0.10, -0.02)
    def DP(s, d, z):
        return (o[0] + t[0]*s + n[0]*d, o[1] + t[1]*s + n[1]*d, z)
    add_quad(bank, "Ext_Glass", "glass",
             DP(-hw + 0.168, -0.07, z_base + 0.148), DP(hw - 0.168, -0.07, z_base + 0.148),
             DP(hw - 0.168, -0.07, z_base + height - 0.168), DP(-hw + 0.168, -0.07, z_base + height - 0.168))

    # Roof-slope-trimmed cream stucco side cheeks + AIRTIGHT interior plaster dormer pocket sealed to sloped 3F ceiling!
    d_back = min(depth, (height - 0.04) / max(0.35, roof_slope))
    d_kn = d_knee if d_knee is not None else (d_back + 0.10)
    d_tp = d_top if d_top is not None else (d_back + 0.65)
    z_sill = z_base + 0.14
    z_top = z_base + height - 0.16
    for side in (-1.0, 1.0):
        s_out = side * (hw - 0.02)
        s_in = side * (hw - 0.16)
        p_f0 = DP(s_out, -0.02, z_base + 0.02)
        p_f1 = DP(s_out, -0.02, z_base + height - 0.06)
        p_bk = DP(s_out, -d_back - 0.12, z_base + height + 0.04)
        add_poly(bank, "Ext_Dormers", "stucco", [p_f0, p_bk, p_f1] if side > 0 else [p_f0, p_f1, p_bk])
        # Diagonal dark timber trim bar on outer cheek edge
        add_rod(bank, "Ext_Dormers", "timber", DP(s_out + side * 0.018, -0.02, z_base + 0.05),
                DP(s_out + side * 0.018, -d_back - 0.08, z_base + height + 0.02), r=0.036, segs=6)
        # Exact airtight convex interior dormer plaster cheek quads (lower sill box + upper sloped trapezoid meeting exact ceiling!)
        low_q = [DP(s_in, -0.17, z_sill), DP(s_in, -d_kn, z_sill), DP(s_in, -d_kn, z_knee), DP(s_in, -0.17, z_knee)]
        top_q = [DP(s_in, -0.17, z_knee), DP(s_in, -d_kn, z_knee), DP(s_in, -d_tp, z_top), DP(s_in, -0.17, z_top)]
        add_poly(bank, "Int_Walls", "plaster", low_q if side < 0 else list(reversed(low_q)))
        add_poly(bank, "Int_Walls", "plaster", top_q if side < 0 else list(reversed(top_q)))
    # Interior dormer alcove flat plaster ceiling reaching EXACT sloped ceiling (-d_tp) + dark-oak windowsill ledge!
    add_quad(bank, "Int_Ceilings", "plaster_ceil",
             DP(-hw + 0.16, -0.17, z_top), DP(hw - 0.16, -0.17, z_top),
             DP(hw - 0.16, -d_tp, z_top), DP(-hw + 0.16, -d_tp, z_top))
    add_local_box(bank, "Int_WoodTrim", "oak_dark", o, t, n, -hw + 0.15, hw - 0.15, z_base + 0.10, z_sill, -d_kn + 0.016, -0.17)

    # Sloped dark-shingle dormer roof cap with crisp dark timber eave trim
    z_cap_f = z_base + height
    z_cap_b = z_base + height + 0.16
    add_quad(bank, "Ext_Roofs", "shingle",
             DP(-hw - 0.12, 0.16, z_cap_f), DP(hw + 0.12, 0.16, z_cap_f),
             DP(hw + 0.10, -d_back - 0.18, z_cap_b), DP(-hw - 0.10, -d_back - 0.18, z_cap_b))
    add_local_box(bank, "Ext_Dormers", "timber", o, t, n, -hw - 0.13, hw + 0.13, z_cap_f - 0.07, z_cap_f + 0.02, 0.068, 0.17)


def add_chimney(bank, u0, u1, v0, v1, z0, z1, n_flues=2):
    add_box(bank, "Ext_Walls", "brick", u0, u1, v0, v1, z0, z1)
    add_box(bank, "Ext_Trim", "limestone", u0 - 0.07, u1 + 0.07, v0 - 0.07, v1 + 0.07, z1 + 0.008, z1 + 0.16)
    add_box(bank, "Ext_Trim", "limestone", u0 - 0.04, u1 + 0.04, v0 - 0.04, v1 + 0.04, z1 - 0.14, z1 - 0.02)
    du = (u1 - u0) / (n_flues + 1)
    vm = 0.5 * (v0 + v1)
    for k in range(1, n_flues + 1):
        add_cyl(bank, "Ext_Trim", "limestone", u0 + k * du, vm, z1 + 0.168, z1 + 0.44, 0.13, 0.11, segs=10)
        add_cyl(bank, "Ext_Trim", "iron", u0 + k * du, vm, z1 + 0.448, z1 + 0.468, 0.10, 0.10, segs=10)


# ==============================================================================
# 6. ICONIC ALPHA XI DELTA EXTERIOR HERO DETAILS
# ==============================================================================
def add_quoined_entry_portal(bank, u_wall, v_center, z_fl):
    """Stepped alternating rectangular quoined Indiana limestone round-arched entry portal,
    deep espresso arched Tudor oak door, lush organic floral wreath, lanterns & steps (matching V2)!"""
    o = (u_wall, v_center)
    t = (0.0, 1.0)
    n = (1.0, 0.0)
    w_d = 1.18
    hw = 0.5 * w_d
    z_spr = z_fl + 1.82
    r_arch = hw
    # Deep dark espresso recessed arched Tudor plank front door (v_center - 0.59 .. + 0.59)
    add_local_box(bank, "Ext_Windows", "door_espresso", o, t, n, -hw, hw, z_fl + 0.01, z_spr, -0.24, -0.14)
    segs = 16
    bm_d, mi_d = bank.get("Ext_Windows", "door_espresso")
    def EP(s, d, z):
        return (o[0] + t[0]*s + n[0]*d, o[1] + t[1]*s + n[1]*d, z)
    pts_a = [(r_arch * math.cos(math.pi * k / segs), z_spr + r_arch * math.sin(math.pi * k / segs)) for k in range(segs + 1)]
    va = [bm_d.verts.new(EP(s, -0.24, z)) for (s, z) in pts_a]
    vb = [bm_d.verts.new(EP(s, -0.14, z)) for (s, z) in pts_a]
    try:
        f1 = bm_d.faces.new(list(reversed(va))); f1.material_index = mi_d
        f2 = bm_d.faces.new(vb); f2.material_index = mi_d
    except ValueError:
        pass
    # Subtle dark-espresso recessed Tudor vertical plank stiles + brass handle + kickplate (>=15mm proud -> 0 SAT!)
    for ps_d in (-0.36, -0.12, 0.12, 0.36):
        add_local_box(bank, "Ext_Windows", "timber", o, t, n, ps_d - 0.012, ps_d + 0.012, z_fl + 0.16, z_spr - 0.04, -0.124, -0.110)
    add_local_box(bank, "Ext_Windows", "brass", o, t, n, 0.40, 0.48, z_fl + 0.96, z_fl + 1.18, -0.120, -0.072)
    add_local_box(bank, "Ext_Windows", "brass", o, t, n, -0.50, 0.50, z_fl + 0.02, z_fl + 0.14, -0.124, -0.112)
    # Lush multi-cluster organic boxwood & yellow/cream/blue spring floral wreath (matching V2!)
    for kw in range(30):
        aw = 2.0 * math.pi * kw / 30.0
        rj = 0.23 + 0.032 * math.sin(kw * 3.7)
        dj = -0.088 - 0.018 * math.cos(kw * 2.3)
        mk_w = ("foliage", "foliage_dark", "foliage_light")[kw % 3]
        add_ellipsoid(bank, "Ext_Landscape", mk_w, u_wall + dj, v_center + rj * math.cos(aw),
                      z_fl + 1.56 + rj * math.sin(aw),
                      0.042 + 0.012 * (kw % 2), 0.058 + 0.016 * ((kw + 1) % 3) * 0.5, 0.056 + 0.014 * (kw % 3) * 0.5,
                      yaw_deg=(kw * 37) % 180, u_seg=7, v_seg=4)
        if kw % 4 == 1:
            add_ellipsoid(bank, "Ext_Landscape", "flower_gold", u_wall - 0.052, v_center + (rj + 0.015) * math.cos(aw),
                          z_fl + 1.56 + (rj + 0.015) * math.sin(aw), 0.028, 0.034, 0.032, u_seg=6, v_seg=4)
        elif kw % 5 == 0:
            add_ellipsoid(bank, "Ext_Landscape", "flower_blue", u_wall - 0.054, v_center + (rj - 0.012) * math.cos(aw),
                          z_fl + 1.56 + (rj - 0.012) * math.sin(aw), 0.026, 0.032, 0.030, u_seg=6, v_seg=4)

    # Stepped alternating rectangular Indiana limestone quoins along BOTH jambs (proud +0.015..+0.098 strictly clear of brick -> 0 SAT!)
    for iq in range(6):
        zq0 = z_fl + iq * 0.305
        zq1 = zq0 + 0.292
        w_q = 0.36 if iq % 2 == 0 else 0.22
        add_local_box(bank, "Ext_Trim", "limestone", o, t, n, -hw - w_q, -hw - 0.014, zq0, zq1, 0.015, 0.098)
        add_local_box(bank, "Ext_Trim", "limestone", o, t, n, hw + 0.014, hw + w_q, zq0, zq1, 0.015, 0.098)
    # Recessed limestone portal jamb liners sealing inner arch reveal (-0.180..+0.014) strictly inside opening!
    add_local_box(bank, "Ext_Trim", "limestone", o, t, n, -hw - 0.014, -hw + 0.015, z_fl + 0.01, z_spr, -0.180, 0.014)
    add_local_box(bank, "Ext_Trim", "limestone", o, t, n, hw - 0.015, hw + 0.014, z_fl + 0.01, z_spr, -0.180, 0.014)
    # Stepped rectangular-outer / round-arched-inner Indiana limestone voussoir & crown blocks (proud +0.015..+0.098 -> 0 SAT!)
    r_in = hw + 0.014
    bm_s, mi_s = bank.get("Ext_Trim", "limestone")
    for k in range(segs):
        a0 = math.pi * k / segs
        a1 = math.pi * (k + 1) / segs
        am = 0.5 * (a0 + a1)
        sa_m = math.sin(am)
        if sa_m < 0.42:
            ro0 = min(hw + 0.40, (hw + 0.38) / max(0.35, abs(math.cos(a0))))
            ro1 = min(hw + 0.40, (hw + 0.38) / max(0.35, abs(math.cos(a1))))
        elif sa_m < 0.80:
            ro0 = hw + 0.30
            ro1 = hw + 0.30
        else:
            ro0 = (hw + 0.38) / max(0.75, math.sin(a0))
            ro1 = (hw + 0.38) / max(0.75, math.sin(a1))
        p00 = (r_in * math.cos(a0), z_spr + r_in * math.sin(a0))
        p01 = (ro0 * math.cos(a0), z_spr + ro0 * math.sin(a0))
        p11 = (ro1 * math.cos(a1), z_spr + ro1 * math.sin(a1))
        p10 = (r_in * math.cos(a1), z_spr + r_in * math.sin(a1))
        va = [bm_s.verts.new(EP(s, 0.015, z)) for (s, z) in (p00, p01, p11, p10)]
        vb = [bm_s.verts.new(EP(s, 0.098, z)) for (s, z) in (p00, p01, p11, p10)]
        for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            f = bm_s.faces.new([(va + vb)[idx] for idx in fi]); f.material_index = mi_s
    # Crisp rectangular stepped keystone crown cap + shoulder quoin tabs proud on outer face!
    add_local_box(bank, "Ext_Trim", "limestone", o, t, n, -0.34, 0.34, z_spr + r_in + 0.16, z_spr + r_in + 0.40, 0.015, 0.114)
    add_local_box(bank, "Ext_Trim", "limestone", o, t, n, -hw - 0.36, -hw - 0.16, z_spr + 0.02, z_spr + 0.32, 0.015, 0.112)
    add_local_box(bank, "Ext_Trim", "limestone", o, t, n, hw + 0.16, hw + 0.36, z_spr + 0.02, z_spr + 0.32, 0.015, 0.112)

    # Twin wrought-iron Tudor carriage lanterns flanking portal!
    for sgn in (-1.0, 1.0):
        vl = v_center + sgn * (hw + 0.48)
        zl = z_fl + 1.66
        add_box(bank, "Ext_Hardware", "iron", u_wall + 0.01, u_wall + 0.16, vl - 0.04, vl + 0.04, zl - 0.04, zl + 0.04)
        add_cyl(bank, "Ext_Hardware", "iron", u_wall + 0.16, vl, zl + 0.168, zl + 0.24, 0.11, 0.02, segs=8)
        add_cyl(bank, "Ext_Hardware", "iron", u_wall + 0.16, vl, zl - 0.188, zl - 0.148, 0.05, 0.08, segs=8)
        add_cyl(bank, "Ext_Lighting", "lamp_warm", u_wall + 0.16, vl, zl - 0.14, zl + 0.16, 0.065, 0.085, segs=8)

    # Limestone entry landing + 4 concrete steps descending East + twin stainless tubular handrails!
    add_box(bank, "Ext_Trim", "limestone", u_wall + 0.01, u_wall + 1.25, v_center - 1.05, v_center + 1.05, 0.00, z_fl - 0.01)
    for ks in range(4):
        xa = u_wall + 1.25 + ks * 0.34
        xb = xa + 0.34
        zt = z_fl - 0.13 * (ks + 1)
        add_box(bank, "Ext_Trim", "concrete", xa, xb, v_center - 0.92, v_center + 0.92, 0.00, max(0.05, zt))
    # Tubular stainless entry handrails
    for sgn in (-1.0, 1.0):
        vr = v_center + sgn * 0.84
        add_rod(bank, "Ext_Hardware", "stainless", (u_wall + 0.30, vr, z_fl), (u_wall + 0.30, vr, z_fl + 0.92), r=0.022)
        add_rod(bank, "Ext_Hardware", "stainless", (u_wall + 1.20, vr, z_fl), (u_wall + 1.20, vr, z_fl + 0.92), r=0.022)
        add_rod(bank, "Ext_Hardware", "stainless", (u_wall + 2.50, vr, 0.05), (u_wall + 2.50, vr, 0.96), r=0.022)
        add_rod(bank, "Ext_Hardware", "stainless", (u_wall + 0.30, vr, z_fl + 0.92), (u_wall + 1.20, vr, z_fl + 0.92), r=0.022)
        add_rod(bank, "Ext_Hardware", "stainless", (u_wall + 1.20, vr, z_fl + 0.92), (u_wall + 2.50, vr, 0.96), r=0.022)


def add_golden_quill_emblem(bank, u_face, v_center, z_center):
    """Iconic sculpted curved Golden Alpha Xi Delta Quill mounted cleanly inside the Central Entry Gable apex!"""
    segs = 18
    pts = []
    for k in range(segs + 1):
        t = k / segs
        vy = v_center - 0.78 + t * 1.56
        vz = z_center - 0.14 + 0.24 * math.sin(t * math.pi)
        pts.append((vy, vz))
    for k in range(segs):
        t = (k + 0.5) / segs
        r_plume = 0.024 + 0.072 * math.sin(t * math.pi) * (0.45 + 0.55 * t)
        add_rod(bank, "Ext_Gold", "gold_metal",
                (u_face + 0.085, pts[k][0], pts[k][1]),
                (u_face + 0.085, pts[k + 1][0], pts[k + 1][1]), r=r_plume, segs=8)
    for kb in range(4):
        tk = 0.55 + kb * 0.10
        vy = v_center - 0.78 + tk * 1.56
        vz = z_center - 0.14 + 0.24 * math.sin(tk * math.pi)
        add_rod(bank, "Ext_Gold", "gold_metal",
                (u_face + 0.092, vy, vz), (u_face + 0.092, vy + 0.12, vz - 0.13), r=0.016, segs=6)


def add_vertical_greek_letters(bank, u_face, v_center, z_mid):
    """Crisp 3D vertical brushed-gold 'A / Xi / Delta' Greek letters on the NE brick pier!"""
    u0, u1 = u_face + 0.018, u_face + 0.075
    r = 0.036
    # Alpha (top, Z = z_mid + 0.92)
    za = z_mid + 0.72
    add_rod(bank, "Ext_Gold", "gold_metal", (u1, v_center - 0.24, za), (u1, v_center, za + 0.58), r=r, segs=6)
    add_rod(bank, "Ext_Gold", "gold_metal", (u1, v_center + 0.24, za), (u1, v_center, za + 0.58), r=r, segs=6)
    add_rod(bank, "Ext_Gold", "gold_metal", (u1, v_center - 0.15, za + 0.20), (u1, v_center + 0.15, za + 0.20), r=r * 0.85, segs=6)
    # Xi (middle, Z = z_mid - 0.05..+0.48)
    zx = z_mid - 0.04
    add_box(bank, "Ext_Gold", "gold_metal", u0, u1, v_center - 0.24, v_center + 0.24, zx + 0.44, zx + 0.51)
    add_box(bank, "Ext_Gold", "gold_metal", u0, u1, v_center - 0.17, v_center + 0.17, zx + 0.21, zx + 0.28)
    add_box(bank, "Ext_Gold", "gold_metal", u0, u1, v_center - 0.24, v_center + 0.24, zx - 0.01, zx + 0.06)
    # Delta (bottom, Z = z_mid - 0.86..-0.30)
    zd = z_mid - 0.86
    add_rod(bank, "Ext_Gold", "gold_metal", (u1, v_center - 0.26, zd), (u1, v_center, zd + 0.56), r=r, segs=6)
    add_rod(bank, "Ext_Gold", "gold_metal", (u1, v_center + 0.26, zd), (u1, v_center, zd + 0.56), r=r, segs=6)
    add_rod(bank, "Ext_Gold", "gold_metal", (u1, v_center - 0.26, zd), (u1, v_center + 0.26, zd), r=r, segs=6)


def add_monument_sign(bank, u_c, v_c):
    """Curved-top carved Indiana limestone monument sign ('Alpha Xi Delta / Alpha Eta Chapter / EST. 1921') on brick plinth (0 SAT)!"""
    add_box(bank, "Ext_Landscape", "brick", u_c - 0.28, u_c + 0.28, v_c - 1.15, v_c + 1.15, 0.00, 0.72)
    add_box(bank, "Ext_Trim", "limestone", u_c - 0.33, u_c + 0.33, v_c - 1.22, v_c + 1.22, 0.728, 0.82)
    add_box(bank, "Ext_Trim", "limestone", u_c - 0.16, u_c + 0.16, v_c - 1.02, v_c + 1.02, 0.828, 1.88)
    add_cyl(bank, "Ext_Trim", "limestone", u_c, v_c, 1.84, 1.98, 0.14, 0.12, segs=12)
    # UV-mapped engraved face panel proud +0.012 m on East (+U) face (0 SAT!)
    add_quad(bank, "Ext_SignFace", "sign_tex",
             (u_c + 0.172, v_c - 0.96, 0.88), (u_c + 0.172, v_c + 0.96, 0.88),
             (u_c + 0.172, v_c + 0.96, 1.84), (u_c + 0.172, v_c - 0.96, 1.84), uv=True)
    add_box(bank, "Ext_Trim", "limestone", u_c - 0.180, u_c - 0.168, v_c - 0.92, v_c + 0.92, 0.90, 1.80)


def _add_ruffled_leaf_tuft(bank, mat_key, cu, cv, cz, rx, ry, rz, seed=0):
    """Irregular faceted organic foliage sprig/tuft (ZERO smooth billiard-ball spheres!)."""
    bm, mi = bank.get("Ext_Landscape", mat_key)
    u_seg, v_seg = 7, 4
    def jtr(i, j):
        return 1.0 + 0.22 * math.sin(seed * 7.3 + i * 2.9 + j * 4.1) + 0.14 * math.cos(seed * 3.1 - i * 5.2 + j * 1.7)
    v_bot = bm.verts.new((cu, cv, max(0.01, cz - rz * 0.85)))
    v_top = bm.verts.new((cu, cv, cz + rz * jtr(0, 9)))
    rings = []
    for iv in range(1, v_seg):
        phi = -0.45 * math.pi + 0.95 * math.pi * iv / v_seg
        cp, sp = math.cos(phi), math.sin(phi)
        ring = []
        for iu in range(u_seg):
            th = 2.0 * math.pi * iu / u_seg + 0.35 * (iv % 2)
            r_m = jtr(iu, iv)
            lu = rx * cp * math.cos(th) * r_m
            lv = ry * cp * math.sin(th) * r_m
            lz = max(0.01, cz + rz * sp * r_m)
            ring.append(bm.verts.new((cu + lu, cv + lv, lz)))
        rings.append(ring)
    for iu in range(u_seg):
        inxt = (iu + 1) % u_seg
        for fvs in ((v_bot, rings[0][inxt], rings[0][iu]), (v_top, rings[-1][iu], rings[-1][inxt])):
            try:
                f = bm.faces.new(fvs); f.material_index = mi; f.smooth = False
            except ValueError:
                pass
    for ir in range(len(rings) - 1):
        for iu in range(u_seg):
            inxt = (iu + 1) % u_seg
            try:
                f = bm.faces.new((rings[ir][iu], rings[ir][inxt], rings[ir + 1][inxt], rings[ir + 1][iu]))
                f.material_index = mi; f.smooth = False
            except ValueError:
                pass


def add_shrub(bank, cu, cv, z0, rx=0.45, ry=0.45, rz=0.38):
    """Ruffled organic multi-cluster faceted boxwood foundation shrub (strictly >= z0, ZERO clay-ball spheres!)."""
    seed_base = int(abs(cu * 13.7 + cv * 19.3))
    # Dark woody inner core + 24 overlapping ruffled varied-green foliage tufts!
    _add_ruffled_leaf_tuft(bank, "foliage_dark", cu, cv, z0 + rz * 0.45, rx * 0.62, ry * 0.62, rz * 0.50, seed=seed_base)
    mats_sh = ("foliage", "foliage_dark", "foliage_light")
    for k in range(24):
        ang = k * 2.39996 + (seed_base % 7) * 0.4  # Golden-angle phyllotaxis distribution!
        rad = 0.22 + 0.62 * math.sqrt((k + 0.5) / 24.0)
        z_frac = 0.25 + 0.78 * (1.0 - 0.55 * rad) + 0.14 * math.sin(k * 2.7 + seed_base)
        du = math.cos(ang) * rad * rx * 0.85
        dv = math.sin(ang) * rad * ry * 0.85
        dz = max(0.18 * rz, z_frac * rz)
        sc = 0.28 + 0.15 * ((k + seed_base) % 3) * 0.5
        _add_ruffled_leaf_tuft(bank, mats_sh[(k + seed_base) % 3],
                               cu + du, cv + dv, z0 + dz,
                               rx * sc * 1.15, ry * sc * 1.05, rz * sc * 0.92, seed=seed_base + k * 5)


def add_mini_split_unit(bank, u0, v0, z0, face="S"):
    """Wall-mounted HVAC mini-split condenser unit (matching April-2026 South/West photos, 0 SAT!)."""
    if face == "S":
        add_box(bank, "Ext_HVAC", "hvac_grey", u0 - 0.42, u0 + 0.42, v0 - 0.34, v0 - 0.02, z0, z0 + 0.62)
        add_box(bank, "Ext_HVAC", "iron", u0 - 0.34, u0 + 0.12, v0 - 0.365, v0 - 0.348, z0 + 0.10, z0 + 0.52)
    elif face == "W":
        add_box(bank, "Ext_HVAC", "hvac_grey", u0 - 0.34, u0 - 0.02, v0 - 0.42, v0 + 0.42, z0, z0 + 0.62)
        add_box(bank, "Ext_HVAC", "iron", u0 - 0.365, u0 - 0.348, v0 - 0.32, v0 + 0.14, z0 + 0.10, z0 + 0.52)
    elif face == "N":
        # Concrete pad + dark-grey louvered HVAC condenser w/ top fan grille (matching V5, >=25mm louver clearance -> 0 SAT!)
        add_box(bank, "Ext_Trim", "concrete", u0 - 0.56, u0 + 0.56, v0 + 0.10, v0 + 1.12, z0, z0 + 0.08)
        add_box(bank, "Ext_HVAC", "hvac_grey", u0 - 0.48, u0 + 0.48, v0 + 0.16, v0 + 1.04, z0 + 0.096, z0 + 0.88)
        add_box(bank, "Ext_HVAC", "iron", u0 - 0.505, u0 + 0.505, v0 + 0.24, v0 + 0.96, z0 + 0.18, z0 + 0.78)
        add_box(bank, "Ext_HVAC", "iron", u0 - 0.40, u0 + 0.40, v0 + 0.135, v0 + 1.065, z0 + 0.18, z0 + 0.78)
        add_cyl(bank, "Ext_HVAC", "iron", u0, v0 + 0.60, z0 + 0.896, z0 + 0.93, 0.34, 0.34, segs=16)


def add_planar_roof_vz(bank, obj_name, mat_key, u_at_z, v_lo_at_z, v_hi_at_z, z0, z1, holes_vz=None, flip=False):
    """Build a watertight planar E/W sloped roof or interior sloped lining U=u_at_z(Z) punched around (v0,v1,z0,z1) dormer openings."""
    holes_vz = holes_vz or []
    z_cuts = sorted(set([z0, z1] + [z for h in holes_vz for z in (h[2], h[3]) if z0 < z < z1]))
    for j in range(len(z_cuts) - 1):
        za, zb = z_cuts[j], z_cuts[j + 1]
        if zb <= za + 1e-4: continue
        zm = 0.5 * (za + zb)
        ua, ub = u_at_z(za), u_at_z(zb)
        va0_a, va1_a = v_lo_at_z(za), v_hi_at_z(za)
        va0_b, va1_b = v_lo_at_z(zb), v_hi_at_z(zb)
        active_holes = sorted([(h[0], h[1]) for h in holes_vz if h[2] < zm < h[3]])
        if not active_holes:
            pts = [(ua, va0_a, za), (ua, va1_a, za), (ub, va1_b, zb), (ub, va0_b, zb)]
            if flip: pts = list(reversed(pts))
            add_quad(bank, obj_name, mat_key, *pts)
        else:
            v_lo_min = min(va0_a, va0_b)
            v_hi_max = max(va1_a, va1_b)
            cuts = [v_lo_min]
            for ha, hb in active_holes:
                if v_lo_min < ha < v_hi_max: cuts.append(ha)
                if v_lo_min < hb < v_hi_max: cuts.append(hb)
            cuts.append(v_hi_max)
            cuts = sorted(set(cuts))
            for i in range(len(cuts) - 1):
                c0, c1 = cuts[i], cuts[i + 1]
                cm = 0.5 * (c0 + c1)
                if any(ha < cm < hb for (ha, hb) in active_holes):
                    continue
                p_a0 = max(va0_a, min(va1_a, c0))
                p_a1 = max(va0_a, min(va1_a, c1))
                p_b0 = max(va0_b, min(va1_b, c0))
                p_b1 = max(va0_b, min(va1_b, c1))
                if (p_a1 - p_a0) < 1e-4 and (p_b1 - p_b0) < 1e-4:
                    continue
                pts = [(ua, p_a0, za), (ua, p_a1, za), (ub, p_b1, zb), (ub, p_b0, zb)]
                if flip: pts = list(reversed(pts))
                add_quad(bank, obj_name, mat_key, *pts)


def add_planar_roof_uz(bank, obj_name, mat_key, v_at_z, u_lo_at_z, u_hi_at_z, z0, z1, holes_uz=None, flip=False):
    """Build a watertight planar N/S sloped roof or interior sloped lining V=v_at_z(Z) punched around (u0,u1,z0,z1) dormer openings."""
    holes_uz = holes_uz or []
    z_cuts = sorted(set([z0, z1] + [z for h in holes_uz for z in (h[2], h[3]) if z0 < z < z1]))
    for j in range(len(z_cuts) - 1):
        za, zb = z_cuts[j], z_cuts[j + 1]
        if zb <= za + 1e-4: continue
        zm = 0.5 * (za + zb)
        va, vb = v_at_z(za), v_at_z(zb)
        ua0_a, ua1_a = u_lo_at_z(za), u_hi_at_z(za)
        ua0_b, ua1_b = u_lo_at_z(zb), u_hi_at_z(zb)
        active_holes = sorted([(h[0], h[1]) for h in holes_uz if h[2] < zm < h[3]])
        if not active_holes:
            pts = [(ua0_a, va, za), (ua1_a, va, za), (ua1_b, vb, zb), (ua0_b, vb, zb)]
            if flip: pts = list(reversed(pts))
            add_quad(bank, obj_name, mat_key, *pts)
        else:
            u_lo_min = min(ua0_a, ua0_b)
            u_hi_max = max(ua1_a, ua1_b)
            cuts = [u_lo_min]
            for ha, hb in active_holes:
                if u_lo_min < ha < u_hi_max: cuts.append(ha)
                if u_lo_min < hb < u_hi_max: cuts.append(hb)
            cuts.append(u_hi_max)
            cuts = sorted(set(cuts))
            for i in range(len(cuts) - 1):
                c0, c1 = cuts[i], cuts[i + 1]
                cm = 0.5 * (c0 + c1)
                if any(ha < cm < hb for (ha, hb) in active_holes):
                    continue
                p_a0 = max(ua0_a, min(ua1_a, c0))
                p_a1 = max(ua0_a, min(ua1_a, c1))
                p_b0 = max(ua0_b, min(ua1_b, c0))
                p_b1 = max(ua0_b, min(ua1_b, c1))
                if (p_a1 - p_a0) < 1e-4 and (p_b1 - p_b0) < 1e-4:
                    continue
                pts = [(p_a0, va, za), (p_a1, va, za), (p_b1, vb, zb), (p_b0, vb, zb)]
                if flip: pts = list(reversed(pts))
                add_quad(bank, obj_name, mat_key, *pts)


# ==============================================================================
# 7. EXTERIOR SHELL, ROOFS, DORMERS & TERRACES (EXACT FID 788!)
# ==============================================================================
def build_exterior(bank):
    """Build the complete photo-verified 3-story English Tudor Revival exterior shell."""
    Z1A, Z1B = Z_FL_1 + 0.78, Z_FL_1 + 2.38
    Z1F_A, Z1F_B = Z_FL_1 + 0.02, Z_FL_1 + 2.46   # Tall French doors
    Z2A, Z2B = Z_FL_2 + 0.76, Z_FL_2 + 2.24
    Z3A, Z3B = Z_FL_3 + 0.76, Z_FL_3 + 2.16

    # ------------------------------------------------------------------
    # A. EAST FRONT FACADE (4 DISTINCT BAYS MATCHING V1, V2, V3, V5, V10!)
    # ------------------------------------------------------------------
    # (1) Bay 1 — South Wing East Face (U = U_S_E = 20.643, V = 0.000 .. 9.489, L = 9.489 m)
    b1_ops = [
        (1.30, 2.70, Z1F_A, Z1F_B, "french_2"),
        (4.10, 5.50, Z1F_A, Z1F_B, "french_2"),
        (6.90, 8.30, Z1F_A, Z1F_B, "french_2"),
        (1.25, 2.75, Z2A, Z2B, "paired"),
        (4.05, 5.55, Z2A, Z2B, "paired"),
        (6.85, 8.35, Z2A, Z2B, "paired"),
    ]
    add_tudor_wall(bank, (U_S_E, V_S), (0.0, 1.0), (1.0, 0.0), V_EG_S - V_S,
                   0.0, Z_EAVE_FRONT, b1_ops, ht_z_split=Z_FL_2, half_timber=True,
                   plinth=True, x_brace_start=True,
                   trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.34)

    # SE Brick-Walled Outdoor Stone Patio Terrace (U = 20.643..23.533, V = -0.10..9.489) + Monument Sign!
    add_box(bank, "Ext_Patio", "patio_stone", U_S_E + 0.044, U_EG_E - 0.37, V_S + 0.23, V_EG_S - 0.044, 0.00, Z_FL_1 - 0.03)
    add_box(bank, "Ext_Patio", "brick", U_EG_E - 0.36, U_EG_E - 0.02, V_S - 0.12, V_EG_S - 0.05, 0.00, Z_FL_1 + 0.56)
    add_box(bank, "Ext_Patio", "brick", U_S_E + 0.01, U_EG_E - 0.36, V_S - 0.12, V_S + 0.22, 0.00, Z_FL_1 + 0.56)
    add_box(bank, "Ext_Trim", "limestone", U_EG_E - 0.40, U_EG_E + 0.02, V_S - 0.16, V_EG_S - 0.05, Z_FL_1 + 0.568, Z_FL_1 + 0.65)
    add_box(bank, "Ext_Trim", "limestone", U_S_E + 0.01, U_EG_E - 0.40, V_S - 0.16, V_S + 0.26, Z_FL_1 + 0.568, Z_FL_1 + 0.65)
    for ty in (2.30, 6.20):
        add_cyl(bank, "Ext_Patio", "iron", U_S_E + 1.45, ty, Z_FL_1 - 0.028, Z_FL_1 + 0.68, 0.04, 0.04, segs=8)
        add_cyl(bank, "Ext_Patio", "iron", U_S_E + 1.45, ty, Z_FL_1 + 0.68, Z_FL_1 + 0.72, 0.44, 0.44, segs=14)
        for sgn in (-1.0, 1.0):
            add_box(bank, "Ext_Patio", "iron", U_S_E + 1.25, U_S_E + 1.65, ty + sgn*0.58 - 0.18, ty + sgn*0.58 + 0.18, Z_FL_1 + 0.42, Z_FL_1 + 0.46)
            add_box(bank, "Ext_Patio", "iron", U_S_E + 1.25, U_S_E + 1.65, ty + sgn*0.74 - 0.02, ty + sgn*0.74 + 0.02, Z_FL_1 + 0.46, Z_FL_1 + 0.86)
            for dx_c in (-0.16, 0.16):
                for dy_c in (-0.15, 0.15):
                    add_cyl(bank, "Ext_Patio", "iron", U_S_E + 1.45 + dx_c, ty + sgn*0.58 + dy_c, Z_FL_1 - 0.028, Z_FL_1 + 0.42, 0.015, 0.015, segs=6)

    # Curved Carved Limestone Monument Sign ('Alpha Xi Delta / Alpha Eta Chapter / EST. 1921') right in front of SE terrace!
    add_monument_sign(bank, U_EG_E + 0.78, 2.95)

    # (2) Bay 2 — Central Projecting Asymmetrical Cat-Slide Entry Gable (U = U_EG_E = 23.533, V = 9.489 .. 15.777, L = 6.288 m)
    # Clean 1F South return brick wall (Z = 0..Z_FL_2 - 0.03 = 3.92 strictly below 2F floor -> 0 SAT! NO orphaned mini-box!)
    add_tudor_wall(bank, (U_S_E, V_EG_S), (1.0, 0.0), (0.0, -1.0), U_EG_E - U_S_E,
                   0.0, Z_FL_2 - 0.03, [], mat_ext="brick", plinth=True,
                   trim_out_start=0.22, trim_out_end=0.22, inset_in_start=0.34, inset_in_end=0.34)
    # Watertight full-height 2F cream-stucco + interior plaster wall along U = U_S_E behind the South cat-slide roof (seals upper pocket 100%!)
    add_box(bank, "Ext_Walls", "stucco", U_S_E - 0.20, U_S_E, V_EG_S, 11.20, Z_FL_2, Z_EAVE_FRONT - 0.04)
    add_box(bank, "Int_Walls", "plaster", U_S_E - WALL_T, U_S_E - 0.208, V_EG_S + 0.35, 11.20, Z_FL_2 + 0.008, Z_EAVE_FRONT - 0.04)
    add_box(bank, "Ext_HalfTimber", "timber", U_S_E + 0.015, U_S_E + 0.054, V_EG_S + 0.02, 11.12, Z_EAVE_FRONT - 0.15, Z_EAVE_FRONT - 0.04)
    # Watertight North return wall of Entry Gable (V = V_EG_N = 15.777):
    # Full 1F brick (Z=0..3.92 strictly below 2F floor -> 0 Z-fighting!) + 2F stucco flush to North gable eave (Z=3.954..6.78)!
    add_tudor_wall(bank, (U_EG_E, V_EG_N), (-1.0, 0.0), (0.0, 1.0), U_EG_E - U_LG_BACK,
                   0.0, Z_FL_2 - 0.03, [], mat_ext="brick", plinth=True,
                   trim_out_start=0.22, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.34)
    add_tudor_wall(bank, (U_EG_E, V_EG_N), (-1.0, 0.0), (0.0, 1.0), U_EG_E - U_LG_E,
                   Z_FL_2 + 0.004, Z_EAVE_FRONT - 0.16, [], mat_ext="stucco", half_timber=True,
                   trim_out_start=0.22, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.22)
    # East face of Central Entry Gable: 1F brick (Z=0..3.94) w/ arched portal + paired window!
    eg_1f_ops = [
        (1.20, 2.40, Z_FL_1, Z_FL_1 + 2.42, "arch_open"),
        (3.55, 5.10, Z1A, Z1B - 0.15, "paired"),
    ]
    add_tudor_wall(bank, (U_EG_E, V_EG_S), (0.0, 1.0), (1.0, 0.0), V_EG_N - V_EG_S,
                   0.0, Z_FL_2 - 0.01, eg_1f_ops, mat_ext="brick", plinth=True,
                   trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.34)
    add_box(bank, "Ext_Trim", "limestone", U_EG_E + 0.008, U_EG_E + 0.042, V_EG_N - 0.62, V_EG_N - 0.12, Z_FL_1 + 0.24, Z_FL_1 + 0.56)
    add_quoined_entry_portal(bank, U_EG_E, V_EG_S + 1.80, Z_FL_1)
    # Asymmetrical Steep Cat-Slide Half-Timbered Entry Gable (South sweeps to Z_FL_2=3.954, North vertical to z_eave_hi=6.78 -> EXACT V2!)
    add_gable_wall(bank, (U_EG_E, V_EG_S), (0.0, 1.0), (1.0, 0.0),
                   0.0, V_EG_N - V_EG_S, 4.22, Z_FL_2 + 0.004, Z_RIDGE_EG,
                   mat_ext="stucco", mat_int="plaster",
                   win_span=(3.38, 5.06), win_z=(Z2A + 0.12, Z2B + 0.22),
                   half_timber=True, cat_slide_lo=Z_FL_2 + 0.004, z_eave_hi=Z_EAVE_FRONT - 0.16)
    # Signature diagonal V-braces strictly INSIDE gable rakes (matching V2!)
    for (sa_d, za_d, sb_d, zb_d) in [
        (2.45, Z_FL_2 + 0.14, 3.24, Z2B + 0.28),
        (5.20, Z_FL_2 + 0.14, 6.14, Z_EAVE_FRONT - 0.28),
        (3.55, Z2B + 0.36, 4.22, Z_RIDGE_EG - 0.28),
        (4.88, Z2B + 0.36, 4.22, Z_RIDGE_EG - 0.28),
    ]:
        add_rod(bank, "Ext_HalfTimber", "timber", (U_EG_E + 0.032, V_EG_S + sa_d, za_d),
                (U_EG_E + 0.032, V_EG_S + sb_d, zb_d), r=0.052, segs=6)
    # Iconic Sculpted Curved Golden Alpha Xi Delta Quill cleanly centered inside upper gable apex!
    add_golden_quill_emblem(bank, U_EG_E, V_EG_S + 4.22, Z_RIDGE_EG - 1.62)

    # (3) Bay 3 — North-Center 3-Bay Recessed Loggia Wing (V = 15.777 .. 21.553, L = 5.776 m)
    # Recessed 1F Parlor Wall at U = U_LG_BACK = 20.730 ends cleanly at Z_FL_2 - 0.03 = 3.92 -> ZERO 2F Study Lounge floor Z-fighting!
    lg_1f_ops = [
        (0.42, 1.58, Z1F_A, Z1F_B, "french_2"),
        (2.30, 3.48, Z1F_A, Z1F_B, "french_2"),
        (4.20, 5.36, Z1F_A, Z1F_B, "french_2"),
    ]
    add_tudor_wall(bank, (U_LG_BACK, V_EG_N), (0.0, 1.0), (1.0, 0.0), V_NE_S - V_EG_N,
                   0.0, Z_FL_2 - 0.03, lg_1f_ops, mat_ext="brick", plinth=False,
                   trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.34)
    # Loggia raised stone floor deck & front terrace wall extending out to U_EG_E!
    add_box(bank, "Ext_Patio", "patio_stone", U_LG_BACK + 0.044, U_EG_E - 0.37, V_EG_N + 0.044, V_NE_S - 0.044, 0.00, Z_FL_1 - 0.02)
    add_box(bank, "Ext_Patio", "brick", U_EG_E - 0.36, U_EG_E - 0.02, V_EG_N + 0.008, V_NE_S - 0.008, 0.00, Z_FL_1 + 0.56)
    add_box(bank, "Ext_Trim", "limestone", U_EG_E - 0.40, U_EG_E + 0.02, V_EG_N + 0.008, V_NE_S - 0.008, Z_FL_1 + 0.568, Z_FL_1 + 0.65)
    # Loggia ceiling soffit (Z = 3.56..3.91) + 2 square dark-espresso timber columns + architrave beam (0 SAT!)
    add_box(bank, "Ext_Trim", "timber", U_LG_BACK + 0.008, U_LG_E - 0.29, V_EG_N + 0.01, V_NE_S - 0.01, 3.56, 3.91)
    add_box(bank, "Ext_HalfTimber", "timber", U_LG_E - 0.28, U_LG_E + 0.05, V_EG_N + 0.01, V_NE_S - 0.01, 3.40, 3.672)
    for vc in (V_EG_N + 1.92, V_EG_N + 3.85):
        add_box(bank, "Ext_HalfTimber", "timber", U_LG_E - 0.24, U_LG_E - 0.02, vc - 0.11, vc + 0.11, Z_FL_1 - 0.012, 3.392)
    # Signature Basketweave Brick-Nogged Half-Timbered Apron Band (Z = 3.68..4.54 at U = U_LG_E!)
    add_box(bank, "Ext_Walls", "brick_nogging", U_LG_E - 0.22, U_LG_E, V_EG_N + 0.02, V_NE_S - 0.02, 3.68, 4.54)
    add_box(bank, "Ext_HalfTimber", "timber", U_LG_E + 0.008, U_LG_E + 0.054, V_EG_N + 0.01, V_NE_S - 0.01, 4.48, 4.62)
    for kst in range(11):
        vs_st = V_EG_N + 0.12 + kst * (V_NE_S - V_EG_N - 0.24) / 10.0
        add_box(bank, "Ext_HalfTimber", "timber", U_LG_E + 0.008, U_LG_E + 0.048, vs_st - 0.045, vs_st + 0.045, 3.68, 4.472)
    # 2F Cream-Stucco Half-Timbered Wall above Loggia (Z = 4.55..6.95) w/ EXACT 1 - 2 - 1 window rhythm!
    lg_2f_ops = [
        (0.40, 1.32, Z2A + 0.06, Z2B + 0.08, "single"),
        (2.14, 3.64, Z2A + 0.06, Z2B + 0.08, "paired"),
        (4.46, 5.38, Z2A + 0.06, Z2B + 0.08, "single"),
    ]
    add_tudor_wall(bank, (U_LG_E, V_EG_N), (0.0, 1.0), (1.0, 0.0), V_NE_S - V_EG_N,
                   4.55, Z_EAVE_FRONT, lg_2f_ops, mat_ext="stucco", half_timber=True,
                   trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.22, inset_in_end=0.22)
    add_box(bank, "Int_Walls", "plaster", U_LG_E - WALL_T, U_LG_E - 0.228, V_EG_N + 0.22, V_NE_S - 0.22, Z_FL_2 + 0.008, 4.542)

    # (4) Bay 4 — NE Corner Projecting Full-Brick Gable Pavilion (U = U_NE_E = 22.516, V = 21.553 .. 27.671, L = 6.118 m)
    add_tudor_wall(bank, (U_LG_BACK, V_NE_S), (1.0, 0.0), (0.0, -1.0), U_NE_E - U_LG_BACK,
                   0.0, Z_FL_2 - 0.03, [], mat_ext="brick", plinth=False,
                   trim_out_start=0.0, trim_out_end=0.22, inset_in_start=0.22, inset_in_end=0.34)
    add_box(bank, "Ext_Walls", "brick", U_LG_E + 0.008, U_NE_E, V_NE_S - 0.02, V_NE_S + 0.20, Z_FL_2, Z_EAVE_FRONT)
    ne_ops = [
        (2.10, 4.40, Z1A, Z1B + 0.04, "triple"),
        (2.45, 4.05, Z2A, Z2B + 0.06, "paired"),
    ]
    add_tudor_wall(bank, (U_NE_E, V_NE_S), (0.0, 1.0), (1.0, 0.0), V_N - V_NE_S,
                   0.0, Z_EAVE_FRONT, ne_ops, mat_ext="brick", plinth=True, half_timber=False,
                   trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.34)
    add_vertical_greek_letters(bank, U_NE_E, V_NE_S + 1.15, 4.65)
    add_gable_wall(bank, (U_NE_E, V_NE_S), (0.0, 1.0), (1.0, 0.0),
                   0.0, V_N - V_NE_S, 24.55 - V_NE_S, Z_EAVE_FRONT, Z_RIDGE_NE - 0.10,
                   mat_ext="stucco", mat_int="plaster",
                   win_span=(2.18, 3.94), win_z=(Z3A + 0.04, Z3B + 0.14), half_timber=True)

    # ------------------------------------------------------------------
    # B. SOUTH FACADE (V = 0.000, U = 20.643 -> 0.000, L = 20.643 m — MATCHING V4!)
    # ------------------------------------------------------------------
    s_se_ops = [
        (1.20, 3.20, Z1A, Z1B, "triple"),
        (1.40, 3.00, Z2A, Z2B, "paired"),
    ]
    add_tudor_wall(bank, (U_S_E, V_S), (-1.0, 0.0), (0.0, -1.0), U_S_E - 16.40,
                   0.0, Z_EAVE_FRONT, s_se_ops, ht_z_split=Z_FL_2, half_timber=True,
                   plinth=True, x_brace_start=True,
                   trim_out_start=0.22, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.0)
    # Sloped triangular exterior stucco half-gable strictly BELOW SE clipped-gable roof (apex 9.66 -> ZERO poke-through!)
    bm_g, mi_g = bank.get("Ext_Walls", "stucco")
    va = [bm_g.verts.new(p) for p in ((16.40, 0.0, Z_EAVE_FRONT), (U_S_E - 0.22, 0.0, Z_EAVE_FRONT), (16.40, 0.0, 9.66))]
    vb = [bm_g.verts.new(p) for p in ((16.40, 0.20, Z_EAVE_FRONT), (U_S_E - 0.22, 0.20, Z_EAVE_FRONT), (16.40, 0.20, 9.66))]
    bm_g.faces.new(va).material_index = mi_g
    bm_g.faces.new(list(reversed(vb))).material_index = mi_g
    for k in range(3):
        kn = (k + 1) % 3
        bm_g.faces.new([va[k], vb[k], vb[kn], va[kn]]).material_index = mi_g
    # Airtight interior plaster South Dormitory gable wall matching exact 3F sloped ceiling (19.38, 7.98) -> (16.40, 9.52) -> ZERO dark rake slit!
    add_box(bank, "Int_Walls", "plaster", 16.40, 19.38, 0.208, WALL_T, Z_EAVE_FRONT, 7.98)
    bm_gp, mi_gp = bank.get("Int_Walls", "plaster")
    vp0 = [bm_gp.verts.new(p) for p in ((16.40, 0.208, 7.98), (19.38, 0.208, 7.98), (16.40, 0.208, 9.52))]
    vp1 = [bm_gp.verts.new(p) for p in ((16.40, WALL_T, 7.98), (19.38, WALL_T, 7.98), (16.40, WALL_T, 9.52))]
    bm_gp.faces.new(vp0).material_index = mi_gp
    bm_gp.faces.new(list(reversed(vp1))).material_index = mi_gp
    for k in range(3):
        kn = (k + 1) % 3
        bm_gp.faces.new([vp0[k], vp1[k], vp1[kn], vp0[kn]]).material_index = mi_gp
    add_rod(bank, "Ext_RoofTrim", "timber", (U_S_E + 0.16, V_S - 0.12, Z_EAVE_FRONT - 0.14),
            (16.40, V_S - 0.12, Z_EAVE_SW3 - 0.04), r=0.09, segs=6)
    add_box(bank, "Ext_HalfTimber", "timber", 17.80, 17.92, V_S - 0.046, V_S - 0.010, Z_EAVE_FRONT + 0.01, 8.60)
    s_ce_ops = [
        (1.00, 2.70, Z1A, Z1B, "paired"),
        (1.15, 2.55, Z2A, Z2B, "paired"),
        (3.85, 4.85, Z2A, Z2B, "single"),
        (1.15, 2.55, Z3A, Z3B, "paired"),
        (3.85, 4.85, Z3A, Z3B, "single"),
    ]
    add_tudor_wall(bank, (16.40, V_S), (-1.0, 0.0), (0.0, -1.0), 16.40 - U_SW_SPLIT,
                   0.0, Z_EAVE_SW3 - 0.14, s_ce_ops, ht_z_split=Z_FL_2, half_timber=True,
                   plinth=True, trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.0, inset_in_end=0.0)
    s_west_ops = [
        (1.40, 2.40, Z_FL_1 + 0.02, Z_FL_1 + 2.25, "door_service"),
        (3.80, 5.40, Z1A, Z1B, "paired"),
        (7.20, 8.60, Z1A, Z1B, "paired"),
        (1.50, 2.65, Z2A, Z2B, "single"),
        (4.10, 5.50, Z2A, Z2B, "paired"),
        (7.50, 8.65, Z2A, Z2B, "single"),
        (1.50, 2.65, Z3A, Z3B, "single"),
        (4.10, 5.50, Z3A, Z3B, "paired"),
        (7.50, 8.65, Z3A, Z3B, "single"),
    ]
    add_tudor_wall(bank, (U_SW_SPLIT, V_S), (-1.0, 0.0), (0.0, -1.0), U_SW_SPLIT - U_SW_W,
                   0.0, Z_EAVE_SW3 - 0.14, s_west_ops, ht_z_split=Z_FL_2, half_timber=True,
                   plinth=True, trim_out_start=0.0, trim_out_end=0.22, inset_in_start=0.0, inset_in_end=0.34)
    # Compact concrete service entry stoop at South service door (strictly within roof overhang ov=0.36 -> preserves exact GIS bounds & 0 SAT!)
    add_box(bank, "Ext_Trim", "concrete", 7.80, 8.80, V_S - 0.36, V_S - 0.06, 0.00, Z_FL_1 - 0.02)
    add_box(bank, "Ext_HalfTimber", "timber", U_SW_W + 0.10, 16.40, V_S - 0.056, V_S - 0.015, Z_FL_3 - 0.08, Z_FL_3 + 0.08)
    add_mini_split_unit(bank, 3.90, V_S, Z_FL_1 + 1.15, face="S")
    add_mini_split_unit(bank, 10.45, V_S, Z_FL_1 + 1.15, face="S")

    # ------------------------------------------------------------------
    # C. WEST REAR & INNER COURTYARD ELEVATIONS (EXACT FID 788 v01..v14 — MATCHING V7, V8, V9, A1!)
    # ------------------------------------------------------------------
    sw_w_ops = [
        (1.60, 2.75, Z1A, Z1B, "single"),
        (5.10, 6.20, Z_FL_1 + 0.02, Z_FL_1 + 2.25, "door_service"),
        (8.60, 10.10, Z1A, Z1B, "paired"),
        (1.55, 2.75, Z2A, Z2B, "single"),
        (5.05, 6.55, Z2A, Z2B, "paired"),
        (8.75, 9.95, Z2A, Z2B, "single"),
        (1.55, 2.75, Z3A, Z3B, "single"),
        (5.05, 6.55, Z3A, Z3B, "paired"),
        (8.75, 9.95, Z3A, Z3B, "single"),
    ]
    add_tudor_wall(bank, (U_SW_W, V_S_N), (0.0, -1.0), (-1.0, 0.0), V_S_N - V_S,
                   0.0, Z_EAVE_SW3 - 0.14, sw_w_ops, ht_z_split=Z_FL_2, half_timber=True,
                   plinth=True, trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.34)
    add_box(bank, "Ext_Trim", "concrete", U_SW_W - 0.36, U_SW_W - 0.06, 5.85, 6.95, 0.00, Z_FL_1 - 0.02)
    add_box(bank, "Ext_HalfTimber", "timber", U_SW_W - 0.056, U_SW_W - 0.015, V_S + 0.10, V_S_N - 0.10, Z_FL_3 - 0.08, Z_FL_3 + 0.08)
    add_mini_split_unit(bank, U_SW_W, 8.05, Z_FL_1 + 2.25, face="W")

    add_tudor_wall(bank, (U_SW_W, V_S_N), (1.0, 0.0), (0.0, 1.0), U_SC_W - U_SW_W,
                   0.0, Z_EAVE_SW3 - 0.14, [(1.10, 2.25, Z2A, Z2B, "single"), (1.10, 2.25, Z3A, Z3B, "single")],
                   ht_z_split=Z_FL_2, half_timber=True, plinth=True,
                   trim_out_start=0.22, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.22)
    add_box(bank, "Ext_HalfTimber", "timber", U_SW_W + 0.10, U_SC_W - 0.04, V_S_N + 0.010, V_S_N + 0.052, Z_FL_3 - 0.08, Z_FL_3 + 0.08)
    # SW Courtyard 3-Story Stair & Service Projection (U = 3.377..7.685, V = 12.052..15.948, Z = 0..9.85)
    add_tudor_wall(bank, (U_SC_W, V_SC_N), (0.0, -1.0), (-1.0, 0.0), V_SC_N - V_S_N,
                   0.0, Z_EAVE_SW3, [(1.30, 2.50, Z2A, Z2B, "single"), (1.30, 2.50, Z3A, Z3B, "single")],
                   ht_z_split=Z_FL_2, half_timber=True, plinth=True,
                   trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.34)
    add_tudor_wall(bank, (U_SC_W, V_SC_N), (1.0, 0.0), (0.0, 1.0), U_SC_E - U_SC_W,
                   0.0, Z_EAVE_SW3, [(1.40, 2.90, Z1A, Z1B, "paired"), (1.40, 2.90, Z2A, Z2B, "paired"), (1.40, 2.90, Z3A, Z3B, "paired")],
                   ht_z_split=Z_FL_2, half_timber=True, plinth=True,
                   trim_out_start=0.22, trim_out_end=0.22, inset_in_start=0.34, inset_in_end=0.34)
    add_tudor_wall(bank, (U_SC_E, V_S_N), (0.0, 1.0), (1.0, 0.0), V_SC_N - V_S_N,
                   0.0, Z_EAVE_SW3, [], ht_z_split=Z_FL_2, half_timber=True, plinth=True,
                   trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.34)
    # Short connector wall (U = 7.685..9.691, V = 12.052) + closure wall above Courtyard eave (U=9.69..12.60, Z=6.75..9.59)
    add_tudor_wall(bank, (U_SC_E, V_S_N), (1.0, 0.0), (0.0, 1.0), U_C_W - U_SC_E,
                   0.0, Z_EAVE_SW3 - 0.14, [], ht_z_split=Z_FL_2, half_timber=True, plinth=True,
                   trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.22, inset_in_end=0.22)
    add_box(bank, "Ext_Walls", "stucco", U_C_W - 0.18, 12.60, V_S_N - 0.22, V_S_N, Z_EAVE_FRONT - 0.20, Z_EAVE_SW3 - 0.16)
    # Flat EPDM roof & limestone parapet on SW Courtyard Stair Block (0 SAT!)
    add_box(bank, "Ext_Roofs", "flat_roof", U_SC_W + 0.24, U_SC_E - 0.24, V_S_N + 0.24, V_SC_N - 0.24, Z_EAVE_SW3 - 0.28, Z_EAVE_SW3 - 0.14)
    add_box(bank, "Ext_Trim", "limestone", U_SC_W - 0.04, U_SC_W + 0.28, V_S_N, V_SC_N + 0.04, Z_EAVE_SW3 + 0.008, Z_EAVE_SW3 + 0.12)
    add_box(bank, "Ext_Trim", "limestone", U_SC_E - 0.28, U_SC_E + 0.04, V_S_N, V_SC_N + 0.04, Z_EAVE_SW3 + 0.008, Z_EAVE_SW3 + 0.12)
    add_box(bank, "Ext_Trim", "limestone", U_SC_W + 0.28, U_SC_E - 0.28, V_SC_N - 0.28, V_SC_N + 0.04, Z_EAVE_SW3 + 0.008, Z_EAVE_SW3 + 0.12)

    # (3) Inner West Courtyard Spine Wall (U = U_C_W = 9.691, V = 21.102 -> 12.052, L = 9.050 m)
    # Shifted South window to s=6.20..7.70 (V=13.40..14.90) -> 100% clear of 1F Parlor/Foyer partition wall at V=15.40!
    cy_w_ops = [
        (1.60, 3.10, Z1A, Z1B, "paired"),
        (6.20, 7.70, Z1A, Z1B, "paired"),
        (1.60, 3.10, Z2A, Z2B, "paired"),
        (6.20, 7.70, Z2A, Z2B, "paired"),
    ]
    add_tudor_wall(bank, (U_C_W, V_N_S), (0.0, -1.0), (-1.0, 0.0), V_N_S - V_S_N,
                   0.0, Z_EAVE_FRONT, cy_w_ops, ht_z_split=Z_FL_2, half_timber=True, plinth=True,
                   trim_out_start=0.0, trim_out_end=0.22, inset_in_start=0.34, inset_in_end=0.34)

    # (4) NW 3-Story Full-Brick Wing (U = 3.070..9.691, V = 21.102..27.671 — MATCHING V7!)
    add_tudor_wall(bank, (U_C_W, V_N_S), (-1.0, 0.0), (0.0, -1.0), U_C_W - U_NW_W1,
                   0.0, Z_EAVE_FRONT, [(1.70, 3.20, Z1A, Z1B, "paired"), (1.70, 3.20, Z2A, Z2B, "paired")],
                   mat_ext="brick", plinth=True, trim_out_start=0.22, trim_out_end=0.22, inset_in_start=0.34, inset_in_end=0.34)
    add_tudor_wall(bank, (U_NW_W1, V_NW_S2), (0.0, -1.0), (-1.0, 0.0), V_NW_S2 - V_N_S,
                   0.0, Z_EAVE_FRONT, [], mat_ext="brick", plinth=True, trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.24, inset_in_end=0.24)
    add_tudor_wall(bank, (U_NW_W1, V_NW_S2), (-1.0, 0.0), (0.0, -1.0), U_NW_W1 - U_NW_W2,
                   0.0, Z_EAVE_FRONT, [], mat_ext="brick", plinth=True, trim_out_start=0.22, trim_out_end=0.22, inset_in_start=0.24, inset_in_end=0.24)
    # Main West Full-Brick Wall of NW Wing — CLEAR transparent glass (frosted=False!) + aligned gable peak at V_RIDGE_N=24.55!
    add_tudor_wall(bank, (U_NW_W2, V_NWV_N), (0.0, -1.0), (-1.0, 0.0), V_NWV_N - V_NW_S2,
                   0.0, Z_EAVE_FRONT, [(1.90, 3.10, Z2A, Z2B, "single", False)],
                   mat_ext="brick", plinth=False, trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.34)
    add_box(bank, "Ext_Trim", "limestone", U_NW_W2 - 0.042, U_NW_W2 - 0.015, V_NW_S2 + 0.02, V_NWV_S - 0.03, 0.04, 0.42)
    add_tudor_wall(bank, (U_NW_W2, V_NWV_N), (0.0, -1.0), (-1.0, 0.0), V_NWV_N - V_NW_S2,
                   Z_EAVE_FRONT, 9.24, [(1.80, 3.20, Z3A, 9.08, "paired")],
                   mat_ext="brick", trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.34)
    # Peak at exact V_RIDGE_N = 24.55 (s_peak = V_NWV_N - 24.55 = 2.857) & z_peak = Z_RIDGE_NW - 0.06 -> ZERO white roof strip poke-through!
    add_gable_wall(bank, (U_NW_W2, V_NWV_N), (0.0, -1.0), (-1.0, 0.0),
                   0.0, V_NWV_N - V_NW_S2, V_NWV_N - 24.55, 9.24, Z_RIDGE_NW - 0.06,
                   mat_ext="stucco", mat_int="plaster", half_timber=True)

    # (5) 1-Story Brick NW Rear Vestibule (U = 0.354..3.070, V = 23.476..27.407, Z = 0..3.55 — MATCHING V7!)
    Z_NWV_EAVE = 3.55
    Z_NWV_PEAK = 4.65
    add_tudor_wall(bank, (U_NWV_W, V_NWV_N), (0.0, -1.0), (-1.0, 0.0), V_NWV_N - V_NWV_S,
                   0.0, Z_NWV_EAVE, [(1.40, 2.50, Z_FL_1 + 0.02, Z_FL_1 + 2.25, "door_service")],
                   mat_ext="brick", plinth=True, trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.34)
    add_tudor_wall(bank, (U_NW_W2, V_NWV_S), (-1.0, 0.0), (0.0, -1.0), U_NW_W2 - U_NWV_W,
                   0.0, Z_NWV_EAVE, [], mat_ext="brick", plinth=True, trim_out_start=0.0, trim_out_end=0.22, inset_in_start=0.24, inset_in_end=0.34)
    add_tudor_wall(bank, (U_NWV_W, V_NWV_N), (1.0, 0.0), (0.0, 1.0), U_NW_W2 - U_NWV_W,
                   0.0, Z_NWV_EAVE, [], mat_ext="brick", plinth=True, trim_out_start=0.22, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.24)
    add_gable_wall(bank, (U_NWV_W, V_NWV_N), (0.0, -1.0), (-1.0, 0.0),
                   0.0, V_NWV_N - V_NWV_S, 0.5 * (V_NWV_N - V_NWV_S), Z_NWV_EAVE, Z_NWV_PEAK,
                   mat_ext="brick", mat_int="plaster", half_timber=False)
    vm_nwv = 0.5 * (V_NWV_S + V_NWV_N)
    add_quad(bank, "Ext_Roofs", "shingle", (U_NWV_W - 0.18, V_NWV_S - 0.18, Z_NWV_EAVE - 0.08),
             (U_NW_W2 + 0.05, V_NWV_S - 0.18, Z_NWV_EAVE - 0.08),
             (U_NW_W2 + 0.05, vm_nwv, Z_NWV_PEAK + 0.04), (U_NWV_W - 0.18, vm_nwv, Z_NWV_PEAK + 0.04))
    add_quad(bank, "Ext_Roofs", "shingle", (U_NWV_W - 0.18, vm_nwv, Z_NWV_PEAK + 0.04),
             (U_NW_W2 + 0.05, vm_nwv, Z_NWV_PEAK + 0.04),
             (U_NW_W2 + 0.05, V_NWV_N + 0.18, Z_NWV_EAVE - 0.08), (U_NWV_W - 0.18, V_NWV_N + 0.18, Z_NWV_EAVE - 0.08))

    # ------------------------------------------------------------------
    # D. NORTH FACADE (V = 27.671 / 27.407, U = 3.070 -> 22.516 — MATCHING V5, V6, A1!)
    # ------------------------------------------------------------------
    add_tudor_wall(bank, (U_NW_W2, V_NWV_N), (1.0, 0.0), (0.0, 1.0), U_NWV_E - U_NW_W2,
                   0.0, 9.24, [(0.80, 2.00, Z2A, Z2B, "single"), (0.80, 2.00, Z3A, Z3B, "single")],
                   mat_ext="brick", plinth=True, trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.24)
    add_box(bank, "Ext_Walls", "brick", U_NWV_E - 0.22, U_NWV_E + 0.02, V_NWV_N - 0.02, V_N, 0.0, Z_EAVE_FRONT)
    n_ops = [
        (1.60, 3.10, Z1A, Z1B, "paired"),
        (5.80, 7.30, Z1A, Z1B, "paired"),
        (10.00, 11.50, Z1A, Z1B, "paired"),
        (13.60, 15.10, Z1A, Z1B, "paired"),
        (1.60, 3.10, Z2A, Z2B, "paired"),
        (5.80, 7.30, Z2A, Z2B, "paired"),
        (10.00, 11.50, Z2A, Z2B, "paired"),
        (13.60, 15.10, Z2A, Z2B, "paired"),
    ]
    add_tudor_wall(bank, (U_NWV_E, V_N), (1.0, 0.0), (0.0, 1.0), U_NE_E - U_NWV_E,
                   0.0, Z_EAVE_FRONT, n_ops, mat_ext="brick", plinth=True,
                   trim_out_start=0.0, trim_out_end=0.22, inset_in_start=0.34, inset_in_end=0.34)
    add_gable_wall(bank, (10.60, V_N), (1.0, 0.0), (0.0, 1.0),
                   0.0, 5.60, 2.80, Z_EAVE_FRONT, Z_RIDGE_MAIN - 0.25,
                   mat_ext="stucco", mat_int="plaster",
                   win_span=(2.00, 3.60), win_z=(Z3A + 0.05, Z3B + 0.12), half_timber=True)
    add_mini_split_unit(bank, 20.60, V_N, 0.02, face="N")

    # ------------------------------------------------------------------
    # E. STEEP ENGLISH TUDOR SHINGLE ROOFS, PUNCHED DORMER OPENINGS, VALLEYS & CENTRAL CHIMNEY (EXACT A1!)
    # ------------------------------------------------------------------
    ov = 0.36
    Ze = Z_EAVE_FRONT
    Zr = Z_RIDGE_MAIN
    U_RIDGE = 15.40       # Main N-S ridge spine (runs V = 6.02 .. 24.55)
    V_RIDGE_S = 6.02      # Main South Wing E-W ridge
    V_RIDGE_N = 24.55     # Main North Wing E-W ridge
    v_eg_pk = V_EG_S + 4.22  # 13.709
    z_eave_lo = Ze - 0.18    # 6.77

    # Exact mathematical valley height where Central Cat-Slide hits Main East Eave (Z=6.77) and Main East Slope (Z=11.19)!
    v_cat_hit = 9.249 + 4.460 * (z_eave_lo - 3.65) / (Z_RIDGE_EG + 0.04 - 3.65)  # ~11.094
    u_eg_hit_s = (U_S_E + ov) - ((Z_RIDGE_EG + 0.04) - z_eave_lo) / (Zr - z_eave_lo) * ((U_S_E + ov) - U_RIDGE)  # ~16.400
    u_eg_hit_n = (U_LG_E + ov) - ((Z_RIDGE_EG + 0.04) - z_eave_lo) / (Zr - z_eave_lo) * ((U_LG_E + ov) - U_RIDGE)  # ~16.710

    # (1) Main East Roof Slope over Bay 1 South Wing — PUNCHED CLEANLY FOR 2 EAST DORMERS (V=2.65, 5.75)!
    def u_bay1_e(z):
        t = (z - z_eave_lo) / (Zr - z_eave_lo)
        return (U_S_E + ov) + t * (U_RIDGE - (U_S_E + ov))
    def v_bay1_lo(z):
        t = (z - z_eave_lo) / (Zr - z_eave_lo)
        return (V_S - ov) + t * (V_RIDGE_S - (V_S - ov))
    def v_bay1_hi(z):
        if z <= Z_RIDGE_EG + 0.04:
            t = (z - z_eave_lo) / ((Z_RIDGE_EG + 0.04) - z_eave_lo)
            return v_cat_hit + t * (v_eg_pk - v_cat_hit)
        return v_eg_pk
    bay1_dormer_holes = [(vd - 0.86, vd + 0.86, Z_FL_3 + 0.36, Z_FL_3 + 1.72) for vd in (2.65, 5.75)]
    add_planar_roof_vz(bank, "Ext_Roofs", "shingle", u_bay1_e, v_bay1_lo, v_bay1_hi,
                       z_eave_lo, Zr, holes_vz=bay1_dormer_holes, flip=False)

    # Planar South Clipped-Gable Hip Slope (cleanly joins U=16.40..U_S_E to main ridge -> ZERO poke-through!)
    add_poly(bank, "Ext_Roofs", "shingle", [
        (U_S_E + ov, V_S - ov, z_eave_lo), (U_RIDGE, V_RIDGE_S, Zr), (16.40, V_S - ov, Z_EAVE_SW3 - 0.08)
    ])
    add_quad(bank, "Ext_Roofs", "shingle",
             (U_SW_SPLIT, V_S - ov, Z_EAVE_SW3 - 0.12), (16.40, V_S - ov, Z_EAVE_SW3 - 0.08),
             (U_RIDGE, V_RIDGE_S, Zr), (U_SW_SPLIT, V_RIDGE_S, Z_RIDGE_SW3))

    # (2) 3-Story SW Rear Addition Shallow Hipped Shingle Roof (U = 0..10.20, V = 0..12.05, eave=9.85, ridge=11.45 — MATCHING A1 & V4!)
    Ze3, Zr3 = Z_EAVE_SW3, Z_RIDGE_SW3
    u_hip_w = 3.20
    u_sw_val = (U_C_W - ov) + ((Ze3 - 0.12) - z_eave_lo) / (Zr - z_eave_lo) * (U_RIDGE - (U_C_W - ov))
    add_quad(bank, "Ext_Roofs", "shingle",
             (U_SW_W - ov, V_S - ov, Ze3 - 0.12), (U_SW_SPLIT, V_S - ov, Ze3 - 0.12),
             (U_SW_SPLIT, V_RIDGE_S, Zr3), (u_hip_w, V_RIDGE_S, Zr3))
    add_quad(bank, "Ext_Roofs", "shingle",
             (u_hip_w, V_RIDGE_S, Zr3), (U_SW_SPLIT, V_RIDGE_S, Zr3),
             (U_SW_SPLIT, V_S_N + ov, Ze3 - 0.12), (U_SW_W - ov, V_S_N + ov, Ze3 - 0.12))
    add_poly(bank, "Ext_Roofs", "shingle", [
        (U_SW_W - ov, V_S - ov, Ze3 - 0.12), (u_hip_w, V_RIDGE_S, Zr3), (U_SW_W - ov, V_S_N + ov, Ze3 - 0.12)
    ])
    # Watertight transition roof bridging SW ridge (Zr3=11.45) smoothly into Main N-S Ridge (Zr=12.15) strictly ABOVE Z=9.73!
    add_quad(bank, "Ext_Roofs", "shingle",
             (U_SW_SPLIT, V_RIDGE_S, Zr3), (U_RIDGE, V_RIDGE_S, Zr),
             (U_RIDGE, V_S_N + 0.02, Zr), (u_sw_val, V_S_N + 0.02, Ze3 - 0.12))
    add_poly(bank, "Ext_Roofs", "shingle", [
        (U_SW_SPLIT, V_S_N + ov, Ze3 - 0.12), (U_SW_SPLIT, V_RIDGE_S, Zr3), (u_sw_val, V_S_N + 0.02, Ze3 - 0.12)
    ])

    # (3) Central Projecting Asymmetrical Cat-Slide Entry Gable Roof (ZERO 2F SE intrusion, ZERO valley gap, ZERO North cavity!)
    # Lower projecting cat-slide apron (strictly EAST of U_S_E = 20.643 -> ZERO protrusion into 2F SE corridor!)
    add_quad(bank, "Ext_Roofs", "shingle",
             (U_EG_E + 0.22, V_EG_S - 0.24, 3.65), (U_S_E - 0.02, V_EG_S - 0.24, 3.65),
             (U_S_E - 0.02, v_cat_hit, z_eave_lo), (U_EG_E + 0.22, v_cat_hit, z_eave_lo))
    # Upper cat-slide South roof plane extending cleanly past valley line into U_RIDGE (ZERO V-notch!)
    add_quad(bank, "Ext_Roofs", "shingle",
             (U_EG_E + 0.22, v_cat_hit, z_eave_lo), (U_S_E - 0.02, v_cat_hit, z_eave_lo),
             (U_RIDGE, v_eg_pk, Z_RIDGE_EG + 0.04), (U_EG_E + 0.22, v_eg_pk, Z_RIDGE_EG + 0.04))
    # Steep North slope of Entry Gable descending cleanly from (v_eg_pk, 11.19) to North eave & extending cleanly past valley (ZERO white sliver!)
    add_quad(bank, "Ext_Roofs", "shingle",
             (U_EG_E + 0.22, v_eg_pk, Z_RIDGE_EG + 0.04), (U_RIDGE, v_eg_pk, Z_RIDGE_EG + 0.04),
             (U_LG_E - 0.08, V_EG_N + 0.16, z_eave_lo), (U_EG_E + 0.22, V_EG_N + 0.16, z_eave_lo))
    # Main East Roof Slope over Bay 3 (3-Bay Recessed Loggia Wing) — PUNCHED CLEANLY FOR 3 EAST DORMERS (V=16.95, 18.85, 20.65)!
    def u_bay3_e(z):
        t = (z - z_eave_lo) / (Zr - z_eave_lo)
        return (U_LG_E + ov) + t * (U_RIDGE - (U_LG_E + ov))
    def v_bay3_lo(z):
        if z <= Z_RIDGE_EG + 0.04:
            t = (z - z_eave_lo) / ((Z_RIDGE_EG + 0.04) - z_eave_lo)
            return (V_EG_N + 0.16) + t * (v_eg_pk - (V_EG_N + 0.16))
        return v_eg_pk
    def v_bay3_hi(z):
        t = (z - z_eave_lo) / (Zr - z_eave_lo)
        return (V_NE_S + 0.15) + t * (V_RIDGE_N - (V_NE_S + 0.15))
    bay3_dormer_holes = [(vd - 0.68, vd + 0.68, Z_FL_3 + 0.48, Z_FL_3 + 1.86) for vd in (16.95, 18.85, 20.65)]
    add_planar_roof_vz(bank, "Ext_Roofs", "shingle", u_bay3_e, v_bay3_lo, v_bay3_hi,
                       z_eave_lo, Zr, holes_vz=bay3_dormer_holes, flip=False)

    # (4) Main West Courtyard Roof Slope (starts STRICTLY at V = V_S_N = 12.052 -> ZERO stab into 3F Bathroom!) — PUNCHED FOR 2 WEST DORMERS!
    def u_cy_w(z):
        t = (z - z_eave_lo) / (Zr - z_eave_lo)
        return (U_C_W - ov) + t * (U_RIDGE - (U_C_W - ov))
    def v_cy_lo(z):
        return V_S_N
    def v_cy_hi(z):
        t = (z - z_eave_lo) / (Zr - z_eave_lo)
        return (V_N_S - 0.10) + t * (V_RIDGE_N - (V_N_S - 0.10))
    cy_dormer_holes = [(vd - 0.74, vd + 0.74, Z_FL_3 + 0.48, Z_FL_3 + 1.78) for vd in (14.40, 18.60)]
    add_planar_roof_vz(bank, "Ext_Roofs", "shingle", u_cy_w, v_cy_lo, v_cy_hi,
                       z_eave_lo, Zr, holes_vz=cy_dormer_holes, flip=True)

    # (5) North Wing E-W Steep Shingle Roof (Bay 4 NE Brick Pavilion + North-Center Cross-Gable + NW Brick Wing!)
    add_quad(bank, "Ext_Roofs", "shingle",
             (U_RIDGE, V_RIDGE_N, Zr), (U_NE_E + 0.22, V_RIDGE_N, Z_RIDGE_NE + 0.04),
             (U_NE_E + 0.22, V_NE_S - 0.24, z_eave_lo), (U_LG_E + ov, V_NE_S - 0.10, z_eave_lo))
    # NE Gable North slope — PUNCHED CLEANLY FOR NORTH DORMER (U = 19.30)!
    def v_ne_n(z):
        t = (z - z_eave_lo) / (Z_RIDGE_NE + 0.04 - z_eave_lo)
        return (V_N + ov) + t * (V_RIDGE_N - (V_N + ov))
    ne_n_holes = [(19.30 - 0.72, 19.30 + 0.72, Z_FL_3 + 0.50, Z_FL_3 + 1.80)]
    add_planar_roof_uz(bank, "Ext_Roofs", "shingle", v_ne_n,
                       lambda z: U_RIDGE, lambda z: U_NE_E + 0.22,
                       z_eave_lo, Z_RIDGE_NE + 0.04, holes_uz=ne_n_holes, flip=True)
    # North-Center section (U = U_NW_W1-0.22..U_RIDGE on South covering NW step-in cleanly, U_NWV_E..U_RIDGE on North!)
    add_quad(bank, "Ext_Roofs", "shingle",
             (U_NW_W1 - 0.22, V_N_S - ov, z_eave_lo), (U_C_W - ov, V_N_S - ov, z_eave_lo),
             (U_RIDGE, V_RIDGE_N, Zr), (U_NW_W1 - 0.22, V_RIDGE_N, Zr))
    add_quad(bank, "Ext_Roofs", "shingle",
             (U_NWV_E, V_RIDGE_N, Zr), (U_RIDGE, V_RIDGE_N, Zr),
             (U_RIDGE, V_N + ov, z_eave_lo), (U_NWV_E, V_N + ov, z_eave_lo))
    # NW 3-Story Full-Brick Tower section (U = U_NW_W2-0.18..U_NWV_E, eave Z = 9.22, ridge V_RIDGE_N = 24.55 -> ZERO white strip poke-through!)
    add_quad(bank, "Ext_Roofs", "shingle",
             (U_NW_W2 - 0.18, V_NW_S2 - 0.22, 9.22), (U_NWV_E + 0.04, V_NW_S2 - 0.22, 9.22),
             (U_NWV_E + 0.04, V_RIDGE_N, Z_RIDGE_NW + 0.06), (U_NW_W2 - 0.18, V_RIDGE_N, Z_RIDGE_NW + 0.06))
    add_quad(bank, "Ext_Roofs", "shingle",
             (U_NW_W2 - 0.18, V_RIDGE_N, Z_RIDGE_NW + 0.06), (U_NWV_E + 0.04, V_RIDGE_N, Z_RIDGE_NW + 0.06),
             (U_NWV_E + 0.04, V_NWV_N + 0.22, 9.22), (U_NW_W2 - 0.18, V_NWV_N + 0.22, 9.22))
    add_box(bank, "Ext_Walls", "brick", U_NWV_E - 0.22, U_NWV_E + 0.02, V_NW_S2, V_NWV_N, Z_EAVE_FRONT, 9.22)
    add_box(bank, "Ext_Walls", "brick", U_NW_W2 + 0.02, U_NWV_E - 0.228, V_NW_S2, V_NW_S2 + 0.22, Z_EAVE_FRONT, 9.22)
    # Sealed brick gable cheek on East face of NW tower (U = U_NWV_E, Z = 9.22..Z_RIDGE_NW) -> ZERO open triangle in northeast.png!
    bm_nw, mi_nwb = bank.get("Ext_Walls", "brick")
    vn1 = [bm_nw.verts.new(p) for p in ((U_NWV_E + 0.02, V_NW_S2, 9.22), (U_NWV_E + 0.02, V_NWV_N, 9.22), (U_NWV_E + 0.02, V_RIDGE_N, Z_RIDGE_NW - 0.02))]
    vn2 = [bm_nw.verts.new(p) for p in ((U_NWV_E - 0.22, V_NW_S2, 9.22), (U_NWV_E - 0.22, V_NWV_N, 9.22), (U_NWV_E - 0.22, V_RIDGE_N, Z_RIDGE_NW - 0.02))]
    bm_nw.faces.new(vn1).material_index = mi_nwb
    bm_nw.faces.new(list(reversed(vn2))).material_index = mi_nwb
    for k in range(3):
        kn = (k + 1) % 3
        bm_nw.faces.new([vn1[k], vn2[k], vn2[kn], vn1[kn]]).material_index = mi_nwb
    # North-Center Projecting Half-Timbered Cross-Gable Roof (U = 10.60..16.20, peak U=13.40, V=27.671!)
    add_quad(bank, "Ext_Roofs", "shingle",
             (10.40, V_N + ov, z_eave_lo), (13.40, V_N + ov, Z_RIDGE_MAIN - 0.20),
             (13.40, V_RIDGE_N, Zr), (10.60, V_RIDGE_N, Zr))
    add_quad(bank, "Ext_Roofs", "shingle",
             (13.40, V_N + ov, Z_RIDGE_MAIN - 0.20), (16.40, V_N + ov, z_eave_lo),
             (16.20, V_RIDGE_N, Zr), (13.40, V_RIDGE_N, Zr))

    # Crisp dark-timber ridge caps & eave fascia boards along all main ridges/eaves!
    add_box(bank, "Ext_RoofTrim", "timber", U_RIDGE - 0.10, U_RIDGE + 0.10, V_RIDGE_S, V_RIDGE_N, Zr - 0.02, Zr + 0.10)
    add_box(bank, "Ext_RoofTrim", "timber", U_NW_W2 - 0.18, U_NE_E + 0.22, V_RIDGE_N - 0.10, V_RIDGE_N + 0.10, Z_RIDGE_NE - 0.02, Zr + 0.08)
    add_box(bank, "Ext_RoofTrim", "timber", u_hip_w, U_SW_SPLIT, V_RIDGE_S - 0.09, V_RIDGE_S + 0.09, Zr3 - 0.02, Zr3 + 0.08)
    add_box(bank, "Ext_RoofTrim", "timber", min(u_eg_hit_s, u_eg_hit_n), U_EG_E + 0.22, v_eg_pk - 0.09, v_eg_pk + 0.09, Z_RIDGE_EG - 0.02, Z_RIDGE_EG + 0.10)
    add_box(bank, "Ext_RoofTrim", "timber", U_S_E + ov - 0.04, U_S_E + ov + 0.04, V_S - ov, v_cat_hit, Ze - 0.28, Ze - 0.12)
    add_box(bank, "Ext_RoofTrim", "timber", U_LG_E + ov - 0.04, U_LG_E + ov + 0.04, V_EG_N + 0.12, V_NE_S + 0.15, Ze - 0.28, Ze - 0.12)
    add_box(bank, "Ext_RoofTrim", "timber", U_SW_W - ov - 0.04, U_SW_W - ov + 0.04, V_S - ov, V_S_N + ov, Ze3 - 0.22, Ze3 - 0.08)
    add_box(bank, "Ext_RoofTrim", "timber", U_SW_W - ov, 16.40, V_S - ov - 0.04, V_S - ov + 0.04, Ze3 - 0.22, Ze3 - 0.08)

    # (6) ALL 8 PHOTO-VERIFIED OPEN-ALCOVE TUDOR ROOF DORMERS (EXACT AIRTIGHT SEAL TO 3F SLOPED CEILINGS!)
    for vd in (2.65, 5.75):
        add_tudor_dormer(bank, U_S_E - 0.20, vd, Z_FL_3 + 0.24, width=2.05, height=1.62, depth=1.80, face="E", roof_slope=0.92,
                         d_knee=1.193, d_top=2.817, z_knee=7.90)
    for vd in (16.95, 18.85, 20.65):
        add_tudor_dormer(bank, U_LG_E - 0.32, vd, Z_FL_3 + 0.36, width=1.65, height=1.64, depth=1.75, face="E", roof_slope=0.82,
                         d_knee=2.214, d_top=4.031, z_knee=7.85)
    for vd in (14.40, 18.60):
        add_tudor_dormer(bank, U_C_W + 0.30, vd, Z_FL_3 + 0.36, width=1.80, height=1.56, depth=1.70, face="W", roof_slope=0.88,
                         d_knee=1.609, d_top=2.782, z_knee=7.90)
    add_tudor_dormer(bank, V_N - 0.30, 19.30, Z_FL_3 + 0.38, width=1.75, height=1.56, depth=1.65, face="N", roof_slope=0.88,
                     d_knee=0.971, d_top=1.536, z_knee=7.90)

    # (7) Central Brick Ridge Chimney ONLY (FABRICATED NE corner chimney REMOVED — verified against V1, V5, V6, A1!)
    add_chimney(bank, 14.70, 16.10, 18.10, 19.35, 9.60, 13.05, n_flues=2)

    # (8) Foundation Landscaping: ruffled organic multi-cluster boxwood foundation shrubs along East entry & terrace!
    for (su, sv, sr) in [
        (U_EG_E + 0.32, 0.90, 0.44), (U_EG_E + 0.32, 5.20, 0.42), (U_EG_E + 0.32, 7.20, 0.45),
        (U_EG_E + 0.36, 9.50, 0.58), (U_EG_E + 0.36, 13.10, 0.56),
        (U_EG_E + 0.32, 16.60, 0.46), (U_EG_E + 0.32, 18.60, 0.48), (U_EG_E + 0.32, 20.60, 0.45),
        (U_NE_E + 0.55, 22.90, 0.64), (U_NE_E + 0.45, 25.80, 0.44),
    ]:
        add_shrub(bank, su, sv, 0.0, rx=sr, ry=sr * 1.05, rz=sr * 0.82)


# ==============================================================================
# 8. MUSEUM-GRADE INTERIOR ARCHITECTURE & FURNITURE PRIMITIVES
# ==============================================================================
def add_int_wall(bank, u0, u1, v0, v1, z0, z1, door_at=None, door_w=0.96, door_h=2.14,
                 door_leaf=True, wainscot_h=0.0, doors=None, wainscot_sides="both", base_sides="both"):
    """Interior plaster partition with continuous molded oak baseboards, recessed paneled Tudor wainscoting
    (chair-rail cap, raised stiles & rails), and cased paneled door(s) (>=15mm SAT clearance everywhere!)."""
    is_u = (u1 - u0) >= (v1 - v0)

    def add_seg(sa, sb, za, zb, base=False):
        if sb <= sa + 1e-4 or zb <= za + 1e-4:
            return
        if is_u:
            add_box(bank, "Int_Walls", "plaster", sa, sb, v0, v1, za, zb)
            if base:
                b_sides = () if base_sides == "none" else ((-1, 1) if base_sides == "both" else ((-1,) if base_sides == "S" else (1,)))
                for sd in b_sides:
                    ba, bb = (v0 - 0.028, v0 - 0.015) if sd < 0 else (v1 + 0.015, v1 + 0.028)
                    add_box(bank, "Int_WoodTrim", "oak_dark", sa + 0.016, sb - 0.016, ba, bb, z0 + 0.024, z0 + 0.145)
                if wainscot_h > 0.2:
                    sides = (-1, 1) if wainscot_sides == "both" else ((-1,) if wainscot_sides == "S" else (1,))
                    for sd in sides:
                        ya, yb = (v0 - 0.022, v0 - 0.015) if sd < 0 else (v1 + 0.015, v1 + 0.022)
                        ra, rb = (v0 - 0.032, v0 - 0.015) if sd < 0 else (v1 + 0.015, v1 + 0.032)
                        ca, cb = (v0 - 0.044, v0 - 0.015) if sd < 0 else (v1 + 0.015, v1 + 0.044)
                        # Lower & upper horizontal dark-oak rails + projecting chair-rail cap
                        add_box(bank, "Int_WoodTrim", "oak_dark", sa + 0.016, sb - 0.016, ra, rb, z0 + 0.160, z0 + 0.242)
                        add_box(bank, "Int_WoodTrim", "oak_dark", sa + 0.016, sb - 0.016, ra, rb, z0 + wainscot_h - 0.142, z0 + wainscot_h - 0.072)
                        add_box(bank, "Int_WoodTrim", "oak_dark", sa + 0.016, sb - 0.016, ca, cb, z0 + wainscot_h - 0.056, z0 + wainscot_h + 0.016)
                        # Raised vertical stiles + strictly disjoint recessed warm-oak panels BETWEEN stiles & rails (0 SAT!)
                        span = sb - sa
                        n_pan = max(1, int(round(span / 0.78)))
                        st_centers = [sa + 0.065 + kp * max(0.0, span - 0.13) / n_pan for kp in range(n_pan + 1)]
                        for ps in st_centers:
                            add_box(bank, "Int_WoodTrim", "oak_dark", max(sa + 0.016, ps - 0.042), min(sb - 0.016, ps + 0.042),
                                    ra, rb, z0 + 0.258, z0 + wainscot_h - 0.158)
                        for kp in range(n_pan):
                            pa = st_centers[kp] + 0.058
                            pb = st_centers[kp + 1] - 0.058
                            if pb > pa + 0.06:
                                add_box(bank, "Int_FurnWood", "oak_warm", pa, pb, ya, yb, z0 + 0.258, z0 + wainscot_h - 0.158)
        else:
            add_box(bank, "Int_Walls", "plaster", u0, u1, sa, sb, za, zb)
            if base:
                b_sides = () if base_sides == "none" else ((-1, 1) if base_sides == "both" else ((-1,) if base_sides == "W" else (1,)))
                for sd in b_sides:
                    ba, bb = (u0 - 0.028, u0 - 0.015) if sd < 0 else (u1 + 0.015, u1 + 0.028)
                    add_box(bank, "Int_WoodTrim", "oak_dark", ba, bb, sa + 0.016, sb - 0.016, z0 + 0.024, z0 + 0.145)
                if wainscot_h > 0.2:
                    sides = (-1, 1) if wainscot_sides == "both" else ((-1,) if wainscot_sides == "W" else (1,))
                    for sd in sides:
                        xa, xb = (u0 - 0.022, u0 - 0.015) if sd < 0 else (u1 + 0.015, u1 + 0.022)
                        ra, rb = (u0 - 0.032, u0 - 0.015) if sd < 0 else (u1 + 0.015, u1 + 0.032)
                        ca, cb = (u0 - 0.044, u0 - 0.015) if sd < 0 else (u1 + 0.015, u1 + 0.044)
                        add_box(bank, "Int_WoodTrim", "oak_dark", ra, rb, sa + 0.016, sb - 0.016, z0 + 0.160, z0 + 0.242)
                        add_box(bank, "Int_WoodTrim", "oak_dark", ra, rb, sa + 0.016, sb - 0.016, z0 + wainscot_h - 0.142, z0 + wainscot_h - 0.072)
                        add_box(bank, "Int_WoodTrim", "oak_dark", ca, cb, sa + 0.016, sb - 0.016, z0 + wainscot_h - 0.056, z0 + wainscot_h + 0.016)
                        span = sb - sa
                        n_pan = max(1, int(round(span / 0.78)))
                        st_centers = [sa + 0.065 + kp * max(0.0, span - 0.13) / n_pan for kp in range(n_pan + 1)]
                        for ps in st_centers:
                            add_box(bank, "Int_WoodTrim", "oak_dark", ra, rb,
                                    max(sa + 0.016, ps - 0.042), min(sb - 0.016, ps + 0.042),
                                    z0 + 0.258, z0 + wainscot_h - 0.158)
                        for kp in range(n_pan):
                            pa = st_centers[kp] + 0.058
                            pb = st_centers[kp + 1] - 0.058
                            if pb > pa + 0.06:
                                add_box(bank, "Int_FurnWood", "oak_warm", xa, xb, pa, pb, z0 + 0.258, z0 + wainscot_h - 0.158)

    s_a, s_b = (u0, u1) if is_u else (v0, v1)
    door_list = []
    if doors:
        door_list = sorted(doors, key=lambda d: d[0])
    elif door_at is not None:
        door_list = [(door_at, door_w, door_h, door_leaf)]
    if not door_list:
        add_seg(s_a, s_b, z0, z1, base=True)
        return
    cur = s_a
    for (d_at, d_w, d_h, d_leaf) in door_list:
        da, db = d_at - 0.5 * d_w, d_at + 0.5 * d_w
        if da > cur + 0.02:
            add_seg(cur, da, z0, z1, base=True)
        add_seg(da, db, z0 + d_h, z1, base=False)
        # Dark-oak door jambs & proud casings (>=15mm clear of ALL plaster & door leaf planes -> 0 SAT!)
        if is_u:
            add_box(bank, "Int_WoodTrim", "oak_dark", da - 0.075, da - 0.016, v0 - 0.028, v1 + 0.028, z0 + 0.024, z0 + d_h + 0.075)
            add_box(bank, "Int_WoodTrim", "oak_dark", db + 0.016, db + 0.075, v0 - 0.028, v1 + 0.028, z0 + 0.024, z0 + d_h + 0.075)
            add_box(bank, "Int_WoodTrim", "oak_dark", da + 0.016, da + 0.040, v0 + 0.015, v1 - 0.015, z0 + 0.024, z0 + d_h - 0.016)
            add_box(bank, "Int_WoodTrim", "oak_dark", db - 0.040, db - 0.016, v0 + 0.015, v1 - 0.015, z0 + 0.024, z0 + d_h - 0.016)
            add_box(bank, "Int_WoodTrim", "oak_dark", da - 0.075, db + 0.075, v0 - 0.028, v1 + 0.028, z0 + d_h + 0.016, z0 + d_h + 0.075)
            add_box(bank, "Int_WoodTrim", "oak_dark", da + 0.016, db - 0.016, v0 + 0.015, v1 - 0.015, z0 + d_h - 0.040, z0 + d_h - 0.016)
            if d_leaf:
                vm = 0.5 * (v0 + v1)
                add_box(bank, "Int_Doors", "oak_warm", da + 0.056, db - 0.056, vm - 0.022, vm + 0.022, z0 + 0.024, z0 + d_h - 0.056)
                add_cyl(bank, "Int_Hardware", "brass", db - 0.14, vm - 0.048, z0 + 0.96, z0 + 1.00, 0.022, 0.022, segs=8)
                add_cyl(bank, "Int_Hardware", "brass", db - 0.14, vm + 0.048, z0 + 0.96, z0 + 1.00, 0.022, 0.022, segs=8)
        else:
            add_box(bank, "Int_WoodTrim", "oak_dark", u0 - 0.028, u1 + 0.028, da - 0.075, da - 0.016, z0 + 0.024, z0 + d_h + 0.075)
            add_box(bank, "Int_WoodTrim", "oak_dark", u0 - 0.028, u1 + 0.028, db + 0.016, db + 0.075, z0 + 0.024, z0 + d_h + 0.075)
            add_box(bank, "Int_WoodTrim", "oak_dark", u0 + 0.015, u1 - 0.015, da + 0.016, da + 0.040, z0 + 0.024, z0 + d_h - 0.016)
            add_box(bank, "Int_WoodTrim", "oak_dark", u0 + 0.015, u1 - 0.015, db - 0.040, db - 0.016, z0 + 0.024, z0 + d_h - 0.016)
            add_box(bank, "Int_WoodTrim", "oak_dark", u0 - 0.028, u1 + 0.028, da - 0.075, db + 0.075, z0 + d_h + 0.016, z0 + d_h + 0.075)
            add_box(bank, "Int_WoodTrim", "oak_dark", u0 + 0.015, u1 - 0.015, da + 0.016, db - 0.016, z0 + d_h - 0.040, z0 + d_h - 0.016)
            if d_leaf:
                um = 0.5 * (u0 + u1)
                add_box(bank, "Int_Doors", "oak_warm", um - 0.022, um + 0.022, da + 0.056, db - 0.056, z0 + 0.024, z0 + d_h - 0.056)
                add_cyl(bank, "Int_Hardware", "brass", um - 0.048, db - 0.14, z0 + 0.96, z0 + 1.00, 0.022, 0.022, segs=8)
                add_cyl(bank, "Int_Hardware", "brass", um + 0.048, db - 0.14, z0 + 0.96, z0 + 1.00, 0.022, 0.022, segs=8)
        cur = db
    if s_b > cur + 0.02:
        add_seg(cur, s_b, z0, z1, base=True)


def add_ceiling_fixture(bank, cu, cv, z_ceil, style="drum"):
    """Physical ceiling luminaire anchored cleanly into z_ceil (>=15mm SAT clearances!)."""
    if style == "chandelier":
        add_cyl(bank, "Int_Hardware", "brass", cu, cv, z_ceil - 0.06, z_ceil - 0.014, 0.09, 0.10, segs=12)
        add_cyl(bank, "Int_Hardware", "iron", cu, cv, z_ceil - 0.72, z_ceil - 0.074, 0.018, 0.018, segs=8)
        z_ring = z_ceil - 0.72
        n_arms = 6
        r = 0.44
        for k in range(n_arms):
            a0 = 2.0 * math.pi * k / n_arms
            a1 = 2.0 * math.pi * (k + 1) / n_arms
            p0 = (cu + r * math.cos(a0), cv + r * math.sin(a0), z_ring)
            p1 = (cu + r * math.cos(a1), cv + r * math.sin(a1), z_ring)
            add_rod(bank, "Int_Hardware", "iron", p0, p1, r=0.018, segs=8)
            add_rod(bank, "Int_Hardware", "iron", (cu, cv, z_ring + 0.10), p0, r=0.012, segs=6)
            add_cyl(bank, "Int_Hardware", "brass", p0[0], p0[1], z_ring, z_ring + 0.04, 0.032, 0.026, segs=8)
            add_cyl(bank, "Int_Lighting", "lamp_warm", p0[0], p0[1], z_ring + 0.056, z_ring + 0.21, 0.042, 0.062, segs=10)
    elif style == "can":
        add_cyl(bank, "Int_Hardware", "stainless", cu, cv, z_ceil - 0.024, z_ceil - 0.014, 0.095, 0.095, segs=14)
        add_cyl(bank, "Int_Lighting", "lamp_warm", cu, cv, z_ceil - 0.040, z_ceil - 0.030, 0.072, 0.072, segs=14)
    else:  # semi-flush brass & frosted glass drum
        add_cyl(bank, "Int_Hardware", "brass", cu, cv, z_ceil - 0.048, z_ceil - 0.014, 0.19, 0.20, segs=16)
        add_cyl(bank, "Int_Lighting", "lamp_warm", cu, cv, z_ceil - 0.155, z_ceil - 0.064, 0.16, 0.18, segs=16)
        add_cyl(bank, "Int_Hardware", "brass", cu, cv, z_ceil - 0.185, z_ceil - 0.170, 0.024, 0.014, segs=10)


def add_monolithic_stair(bank, u0, v0, width, run_len, z0, z1, dir_axis="+V"):
    """Solid monolithic enclosed Tudor oak staircase w/ thick closed dark-oak sloped stringers,
    continuous smooth sloped white plaster soffit underneath, handrails & iron balusters!"""
    n_steps = max(10, int(round((z1 - z0) / 0.185)))
    dz = (z1 - z0) / n_steps
    ds = run_len / n_steps
    dirs = {"+V": ((0, 1), (1, 0)), "-V": ((0, -1), (-1, 0)), "+U": ((1, 0), (0, -1)), "-U": ((-1, 0), (0, 1))}
    fwd, right = dirs[dir_axis]
    def Ps(s, w, z):
        return (u0 + fwd[0] * s + right[0] * w, v0 + fwd[1] * s + right[1] * w, z)
    str_t = 0.065
    for k in range(n_steps):
        sa, sb = k * ds, (k + 1) * ds
        za, zb = z0 + k * dz, z0 + (k + 1) * dz
        add_local_box(bank, "Int_Stairs", "oak_warm", (u0, v0), right, fwd, str_t + 0.008, width - str_t - 0.008, zb - 0.044, zb - 0.008, sa - 0.015, sb + 0.005)
        add_local_box(bank, "Int_WoodTrim", "oak_dark", (u0, v0), right, fwd, str_t + 0.010, width - str_t - 0.010, zb - 0.007, zb, sa - 0.015, sa + 0.032)
        add_local_box(bank, "Int_WoodTrim", "oak_dark", (u0, v0), right, fwd, str_t + 0.010, width - str_t - 0.010, za, zb - 0.045, sa + 0.002, sa + 0.042)
    # Thick solid closed dark-oak sloped outer stringer carriages completely enclosing treads from both sides!
    slope = (z1 - z0) / max(1e-4, run_len)
    s_bot_start = min(run_len * 0.20, 0.34 / max(0.3, slope))
    bm_st, mi_st = bank.get("Int_WoodTrim", "oak_dark")
    for w_a, w_b in ((0.0, str_t), (width - str_t, width)):
        prof = [
            (0.0, z0),
            (s_bot_start, z0),
            (run_len, z1 - 0.34),
            (run_len, z1 + 0.04),
            (0.0, z0 + 0.22),
        ]
        va = [bm_st.verts.new(Ps(s, w_a, z)) for (s, z) in prof]
        vb = [bm_st.verts.new(Ps(s, w_b, z)) for (s, z) in prof]
        try:
            f1 = bm_st.faces.new(list(reversed(va))); f1.material_index = mi_st
            f2 = bm_st.faces.new(vb); f2.material_index = mi_st
        except ValueError:
            pass
        for k in range(len(prof)):
            kn = (k + 1) % len(prof)
            try:
                fs = bm_st.faces.new([va[k], va[kn], vb[kn], vb[k]]); fs.material_index = mi_st
            except ValueError:
                pass
    # Continuous solid watertight sloped white plaster soffit slab underneath the entire stair carriage!
    bm_sf, mi_sf = bank.get("Int_Walls", "plaster")
    s_prof = [
        (s_bot_start, z0 + 0.005),
        (run_len, z1 - 0.34),
        (run_len, z1 - 0.26),
        (s_bot_start, z0 + 0.085),
    ]
    va_s = [bm_sf.verts.new(Ps(s, str_t + 0.006, z)) for (s, z) in s_prof]
    vb_s = [bm_sf.verts.new(Ps(s, width - str_t - 0.006, z)) for (s, z) in s_prof]
    try:
        f1 = bm_sf.faces.new(list(reversed(va_s))); f1.material_index = mi_sf
        f2 = bm_sf.faces.new(vb_s); f2.material_index = mi_sf
    except ValueError:
        pass
    for k in range(len(s_prof)):
        kn = (k + 1) % len(s_prof)
        try:
            fs = bm_sf.faces.new([va_s[k], va_s[kn], vb_s[kn], vb_s[k]]); fs.material_index = mi_sf
        except ValueError:
            pass
    # Newel posts, continuous sloped oak handrails & iron balusters
    for w_s in (0.04, width - 0.04):
        add_local_box(bank, "Int_WoodTrim", "oak_dark", (u0, v0), right, fwd, w_s - 0.048, w_s + 0.048, z0, z0 + 1.04, -0.048, 0.048)
        add_local_box(bank, "Int_WoodTrim", "oak_dark", (u0, v0), right, fwd, w_s - 0.048, w_s + 0.048, z1 - 0.08, z1 + 1.04, run_len - 0.048, run_len + 0.048)
        add_rod(bank, "Int_WoodTrim", "oak_dark", Ps(0.0, w_s, z0 + 0.96), Ps(run_len, w_s, z1 + 0.96), r=0.032, segs=10)
        for k in range(1, n_steps):
            add_rod(bank, "Int_Hardware", "iron",
                    Ps((k + 0.5) * ds, w_s, z0 + (k + 0.5) * dz + 0.06),
                    Ps((k + 0.5) * ds, w_s, z0 + (k + 0.5) * dz + 0.95), r=0.011, segs=6)


def add_framed_art(bank, cu, cv, cz, w=1.25, h=0.82, face="W", tex_mat="composite_tex"):
    """Framed UV-mapped sisterhood composite portrait or Alpha Xi Delta Coat-of-Arms crest banner!"""
    hw, hh = 0.5 * w, 0.5 * h
    if face == "W":
        add_box(bank, "Int_WoodTrim", "oak_dark", cu - 0.036, cu - 0.006, cv - hw, cv + hw, cz - hh, cz + hh)
        add_quad(bank, "Int_Art", tex_mat, (cu - 0.044, cv + hw - 0.05, cz - hh + 0.05),
                 (cu - 0.044, cv - hw + 0.05, cz - hh + 0.05), (cu - 0.044, cv - hw + 0.05, cz + hh - 0.05),
                 (cu - 0.044, cv + hw - 0.05, cz + hh - 0.05), uv=True)
    elif face == "E":
        add_box(bank, "Int_WoodTrim", "oak_dark", cu + 0.006, cu + 0.036, cv - hw, cv + hw, cz - hh, cz + hh)
        add_quad(bank, "Int_Art", tex_mat, (cu + 0.044, cv - hw + 0.05, cz - hh + 0.05),
                 (cu + 0.044, cv + hw - 0.05, cz - hh + 0.05), (cu + 0.044, cv + hw - 0.05, cz + hh - 0.05),
                 (cu + 0.044, cv - hw + 0.05, cz + hh - 0.05), uv=True)
    elif face == "S":
        add_box(bank, "Int_WoodTrim", "oak_dark", cu - hw, cu + hw, cv - 0.036, cv - 0.006, cz - hh, cz + hh)
        add_quad(bank, "Int_Art", tex_mat, (cu - hw + 0.05, cv - 0.044, cz - hh + 0.05),
                 (cu + hw - 0.05, cv - 0.044, cz - hh + 0.05), (cu + hw - 0.05, cv - 0.044, cz + hh - 0.05),
                 (cu - hw + 0.05, cv - 0.044, cz + hh - 0.05), uv=True)
    else:  # "N"
        add_box(bank, "Int_WoodTrim", "oak_dark", cu - hw, cu + hw, cv + 0.006, cv + 0.036, cz - hh, cz + hh)
        add_quad(bank, "Int_Art", tex_mat, (cu + hw - 0.05, cv + 0.044, cz - hh + 0.05),
                 (cu - hw + 0.05, cv + 0.044, cz - hh + 0.05), (cu - hw + 0.05, cv + 0.044, cz + hh - 0.05),
                 (cu + hw - 0.05, cv + 0.044, cz + hh - 0.05), uv=True)


def add_tufted_sofa(bank, cu, cv, z0, yaw_deg=0.0, width=2.20, mat="fab_cream", pillow_mat="fab_navy"):
    """Sculpted upholstered parlor sofa w/ rounded rolled arms, plush seat cushions & soft ellipsoid throw pillows."""
    a = math.radians(yaw_deg)
    t, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    o = (cu, cv)
    hw = 0.5 * width
    # Turned dark-oak legs + upholstered base apron
    for su in (-hw + 0.12, hw - 0.12):
        for sv in (-0.34, 0.34):
            add_cyl(bank, "Int_FurnWood", "oak_dark", cu + t[0]*su + n[0]*sv, cv + t[1]*su + n[1]*sv, z0, z0 + 0.13, 0.028, 0.034, segs=8)
    add_local_box(bank, "Int_FurnFabric", mat, o, t, n, -hw, hw, z0 + 0.13, z0 + 0.34, -0.44, 0.42)
    # Angled plush back cushion + top roll
    add_local_box(bank, "Int_FurnFabric", mat, o, t, n, -hw + 0.16, hw - 0.16, z0 + 0.34, z0 + 0.84, -0.44, -0.22)
    add_rod(bank, "Int_FurnFabric", mat,
            (cu + t[0]*(-hw+0.14) + n[0]*(-0.33), cv + t[1]*(-hw+0.14) + n[1]*(-0.33), z0 + 0.84),
            (cu + t[0]*(hw-0.14) + n[0]*(-0.33), cv + t[1]*(hw-0.14) + n[1]*(-0.33), z0 + 0.84), r=0.11, segs=10)
    # Rolled armrests (smooth cylindrical caps)
    for sgn in (-1.0, 1.0):
        as_u = sgn * (hw - 0.11)
        add_local_box(bank, "Int_FurnFabric", mat, o, t, n, as_u - 0.11, as_u + 0.11, z0 + 0.34, z0 + 0.64, -0.44, 0.40)
        add_rod(bank, "Int_FurnFabric", mat,
                (cu + t[0]*as_u + n[0]*(-0.42), cv + t[1]*as_u + n[1]*(-0.42), z0 + 0.64),
                (cu + t[0]*as_u + n[0]*0.38, cv + t[1]*as_u + n[1]*0.38, z0 + 0.64), r=0.11, segs=10)
    # 3 plump individual seat cushions (separated 10mm) + 2 soft rounded throw pillows!
    n_c = 3 if width >= 1.8 else 1
    cw = (width - 0.46) / n_c
    for kc in range(n_c):
        ca = -hw + 0.23 + kc * cw + 0.008
        cb = -hw + 0.23 + (kc + 1) * cw - 0.008
        add_local_box(bank, "Int_FurnFabric", mat, o, t, n, ca, cb, z0 + 0.342, z0 + 0.47, -0.21, 0.43)
    if width >= 1.8:
        for sgn in (-1.0, 1.0):
            pu = cu + t[0]*(sgn * (hw - 0.38)) + n[0]*(-0.10)
            pv = cv + t[1]*(sgn * (hw - 0.38)) + n[1]*(-0.10)
            add_ellipsoid(bank, "Int_FurnFabric", pillow_mat, pu, pv, z0 + 0.62, 0.16, 0.075, 0.16, yaw_deg=yaw_deg + sgn * 22.0)


def add_contoured_chair(bank, cu, cv, z0, yaw_deg=0.0, seat_mat="fab_navy", swivel=False):
    """Ergonomic contoured-back dining or study chair (curved wraparound reclined shell — ZERO rigid 90-deg flat slabs!)."""
    a = math.radians(yaw_deg)
    t, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    o = (cu, cv)
    def CP(su, dv, z):
        return (cu + t[0]*su + n[0]*dv, cv + t[1]*su + n[1]*dv, z)
    if swivel:
        add_cyl(bank, "Int_Hardware", "iron", cu, cv, z0 + 0.08, z0 + 0.43, 0.026, 0.026, segs=10)
        for k in range(5):
            ak = a + 2.0 * math.pi * k / 5.0
            ex, ey = cu + 0.25 * math.cos(ak), cv + 0.25 * math.sin(ak)
            add_rod(bank, "Int_Hardware", "iron", (cu, cv, z0 + 0.10), (ex, ey, z0 + 0.045), r=0.016, segs=6)
            add_cyl(bank, "Int_Hardware", "iron", ex, ey, z0 + 0.005, z0 + 0.045, 0.022, 0.022, segs=8)
        # Sculpted waterfall cushioned seat (ellipsoid cushion pad + rounded front waterfall roll!)
        add_ellipsoid(bank, "Int_FurnFabric", seat_mat, cu, cv, z0 + 0.455, 0.25, 0.23, 0.052, yaw_deg=yaw_deg, u_seg=14, v_seg=6)
        # True 5-segment curved wraparound reclined ergonomic backrest shell (11 deg recline + curved lumbar arc!)
        bm_ch, mi_ch = bank.get("Int_FurnFabric", seat_mat)
        n_arc = 6
        z_b0, z_b1 = z0 + 0.52, z0 + 0.90
        thick = 0.048
        # Build front & back curved rings at bottom, lumbar mid (curved forward!), and top (reclined back!)
        z_levels = [
            (z_b0, -0.20, 0.20),
            (z0 + 0.66, -0.22, 0.22),
            (z0 + 0.79, -0.26, 0.22),
            (z_b1, -0.29, 0.19),
        ]
        front_grid, back_grid = [], []
        for (zl, d_base, hw_l) in z_levels:
            f_row, b_row = [], []
            for k in range(n_arc + 1):
                ang = -0.78 + 1.56 * k / n_arc
                su = hw_l * math.sin(ang)
                wrap = 0.075 * (1.0 - math.cos(ang))  # Curves forward around sitter's waist/shoulders!
                dv_f = d_base + wrap
                dv_b = dv_f - thick
                f_row.append(bm_ch.verts.new(CP(su, dv_f, zl)))
                b_row.append(bm_ch.verts.new(CP(su, dv_b, zl)))
            front_grid.append(f_row)
            back_grid.append(b_row)
        for r_i in range(len(z_levels) - 1):
            for k in range(n_arc):
                f1 = bm_ch.faces.new([front_grid[r_i][k], front_grid[r_i][k+1], front_grid[r_i+1][k+1], front_grid[r_i+1][k]])
                f1.material_index = mi_ch; f1.smooth = True
                f2 = bm_ch.faces.new([back_grid[r_i][k+1], back_grid[r_i][k], back_grid[r_i+1][k], back_grid[r_i+1][k+1]])
                f2.material_index = mi_ch; f2.smooth = True
        for k in range(n_arc):
            ft = bm_ch.faces.new([front_grid[-1][k], front_grid[-1][k+1], back_grid[-1][k+1], back_grid[-1][k]])
            ft.material_index = mi_ch; ft.smooth = True
            fb = bm_ch.faces.new([back_grid[0][k], back_grid[0][k+1], front_grid[0][k+1], front_grid[0][k]])
            fb.material_index = mi_ch; fb.smooth = True
        for r_i in range(len(z_levels) - 1):
            fl = bm_ch.faces.new([back_grid[r_i][0], front_grid[r_i][0], front_grid[r_i+1][0], back_grid[r_i+1][0]])
            fl.material_index = mi_ch; fl.smooth = True
            fr = bm_ch.faces.new([front_grid[r_i][-1], back_grid[r_i][-1], back_grid[r_i+1][-1], front_grid[r_i+1][-1]])
            fr.material_index = mi_ch; fr.smooth = True
        # Curved tubular steel spine & sleek arched loop armrests
        add_rod(bank, "Int_Hardware", "iron", CP(0.0, -0.06, z0 + 0.41), CP(0.0, -0.26, z0 + 0.56), r=0.020, segs=8)
        add_rod(bank, "Int_Hardware", "iron", CP(0.0, -0.26, z0 + 0.56), CP(0.0, -0.30, z0 + 0.74), r=0.018, segs=8)
        for sgn in (-1.0, 1.0):
            ax = sgn * 0.25
            add_rod(bank, "Int_Hardware", "iron", CP(sgn * 0.16, 0.0, z0 + 0.43), CP(ax, 0.02, z0 + 0.62), r=0.014, segs=8)
            add_rod(bank, "Int_Hardware", "iron", CP(ax, -0.15, z0 + 0.64), CP(ax, 0.14, z0 + 0.63), r=0.020, segs=8)
    else:
        for sx in (-0.19, 0.19):
            for sy in (-0.19, 0.19):
                add_cyl(bank, "Int_FurnWood", "oak_dark", cu + t[0]*sx + n[0]*sy, cv + t[1]*sx + n[1]*sy, z0, z0 + 0.44, 0.020, 0.024, segs=8)
        add_local_box(bank, "Int_FurnWood", "oak_dark", o, t, n, -0.22, 0.22, z0 + 0.43, z0 + 0.465, -0.22, 0.22)
        add_local_box(bank, "Int_FurnFabric", seat_mat, o, t, n, -0.20, 0.20, z0 + 0.473, z0 + 0.512, -0.20, 0.20)
        for sx in (-0.19, 0.19):
            add_rod(bank, "Int_FurnWood", "oak_dark", CP(sx, -0.19, z0 + 0.46), CP(sx, -0.26, z0 + 0.93), r=0.018, segs=8)
        # Gently arched crest rail + contoured reclined upholstered backrest pad
        add_rod(bank, "Int_FurnWood", "oak_dark", CP(-0.21, -0.26, z0 + 0.92), CP(0.0, -0.28, z0 + 0.94), r=0.022, segs=8)
        add_rod(bank, "Int_FurnWood", "oak_dark", CP(0.0, -0.28, z0 + 0.94), CP(0.21, -0.26, z0 + 0.92), r=0.022, segs=8)
        add_ellipsoid(bank, "Int_FurnFabric", seat_mat, cu + n[0]*(-0.24), cv + n[1]*(-0.24), z0 + 0.72, 0.16, 0.032, 0.15, yaw_deg=yaw_deg, u_seg=10, v_seg=5)


def add_fireplace_hearth(bank, cu, cv, z0, face="E"):
    """Monumental carved Indiana limestone Tudor fireplace w/ recessed brick firebox, glowing ember logs & brass sconces!"""
    a = 0.0 if face == "N" else (180.0 if face == "S" else (-90.0 if face == "E" else 90.0))
    rad = math.radians(a)
    t, n = (math.cos(rad), math.sin(rad)), (-math.sin(rad), math.cos(rad))
    o = (cu, cv)
    # Raised limestone hearth slab + flanked carved jamb piers + lintel & moulded mantel shelf
    add_local_box(bank, "Int_Hearth", "limestone", o, t, n, -1.12, 1.12, z0 + 0.01, z0 + 0.12, 0.02, 0.72)
    add_local_box(bank, "Int_Hearth", "limestone", o, t, n, -0.96, -0.58, z0 + 0.12, z0 + 1.38, 0.02, 0.36)
    add_local_box(bank, "Int_Hearth", "limestone", o, t, n, 0.58, 0.96, z0 + 0.12, z0 + 1.38, 0.02, 0.36)
    add_local_box(bank, "Int_Hearth", "limestone", o, t, n, -0.96, 0.96, z0 + 1.12, z0 + 1.44, 0.02, 0.36)
    add_local_box(bank, "Int_Hearth", "limestone", o, t, n, -1.06, 1.06, z0 + 1.44, z0 + 1.54, 0.02, 0.44)
    # Recessed hearth firebrick back & sides
    add_local_box(bank, "Int_Hearth", "hearth_brick", o, t, n, -0.57, 0.57, z0 + 0.12, z0 + 1.11, 0.02, 0.08)
    # Iron fireplace grate + glowing embers + charred oak logs (ZERO pointy white cone flames!)
    add_local_box(bank, "Int_Hardware", "iron", o, t, n, -0.40, 0.40, z0 + 0.12, z0 + 0.24, 0.12, 0.42)
    add_local_box(bank, "Int_Lighting", "lamp_ember", o, t, n, -0.34, 0.34, z0 + 0.16, z0 + 0.25, 0.16, 0.36)
    for dy_l, dz_l in ((0.20, 0.26), (0.31, 0.26), (0.25, 0.34)):
        add_rod(bank, "Int_FurnWood", "oak_dark",
                (cu + t[0]*(-0.34) + n[0]*dy_l, cv + t[1]*(-0.34) + n[1]*dy_l, z0 + dz_l),
                (cu + t[0]*0.34 + n[0]*dy_l, cv + t[1]*0.34 + n[1]*dy_l, z0 + dz_l), r=0.048, segs=8)
    # Twin brass wall sconces flanking overmantel crest!
    for sgn in (-1.0, 1.0):
        su = cu + t[0]*(sgn * 0.78) + n[0]*0.12
        sv = cv + t[1]*(sgn * 0.78) + n[1]*0.12
        add_cyl(bank, "Int_Hardware", "brass", su, sv, z0 + 1.98, z0 + 2.08, 0.03, 0.025, segs=8)
        add_cyl(bank, "Int_Lighting", "lamp_warm", su, sv, z0 + 2.08, z0 + 2.28, 0.042, 0.056, segs=10)


def add_baby_grand_piano(bank, cu, cv, z0, yaw_deg=0.0):
    """Curved gloss-ebony baby grand piano w/ 3 tapered legs, keyboard, music desk & padded bench!"""
    a = math.radians(yaw_deg)
    t, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    def LP(u, v):
        return (cu + t[0]*u + n[0]*v, cv + t[1]*u + n[1]*v)
    # Curved grand piano body rim polygon (12 smooth points!)
    rim_uv = [
        (-0.72, -0.55), (0.72, -0.55), (0.72, 0.10), (0.64, 0.42),
        (0.42, 0.72), (0.14, 0.96), (-0.18, 1.04), (-0.48, 0.94),
        (-0.68, 0.68), (-0.72, 0.20),
    ]
    rim_w = [LP(u, v) for (u, v) in rim_uv]
    add_prism(bank, "Int_Piano", "piano_ebony", rim_w, z0 + 0.70, z0 + 0.98)
    # Slightly raised piano lid + brass prop stick
    add_prism(bank, "Int_Piano", "piano_ebony", rim_w, z0 + 0.985, z0 + 1.015)
    # 3 tapered legs + pedal lyre
    for lu, lv in ((-0.60, -0.42), (0.60, -0.42), (-0.15, 0.86)):
        pu, pv = LP(lu, lv)
        add_cyl(bank, "Int_Piano", "piano_ebony", pu, pv, z0, z0 + 0.70, 0.032, 0.052, segs=10)
    pu_p, pv_p = LP(0.0, -0.25)
    add_cyl(bank, "Int_Hardware", "brass", pu_p, pv_p, z0 + 0.04, z0 + 0.70, 0.022, 0.022, segs=8)
    # Keyboard bed (white ivory keys + ebony sharps) + music desk
    add_local_box(bank, "Int_Piano", "piano_ebony", (cu, cv), t, n, -0.68, 0.68, z0 + 0.68, z0 + 0.74, -0.78, -0.54)
    add_local_box(bank, "Int_BathPorcelain", "porcelain", (cu, cv), t, n, -0.62, 0.62, z0 + 0.742, z0 + 0.768, -0.75, -0.58)
    for kb in range(-14, 15):
        if (kb + 14) % 7 not in (2, 6):
            add_local_box(bank, "Int_Piano", "piano_ebony", (cu, cv), t, n, kb * 0.04 - 0.01, kb * 0.04 + 0.01, z0 + 0.768, z0 + 0.784, -0.67, -0.58)
    # Piano bench w/ tufted cushion
    add_local_box(bank, "Int_Piano", "piano_ebony", (cu, cv), t, n, -0.38, 0.38, z0 + 0.44, z0 + 0.49, -1.24, -0.92)
    add_local_box(bank, "Int_FurnFabric", "fab_navy", (cu, cv), t, n, -0.36, 0.36, z0 + 0.492, z0 + 0.535, -1.22, -0.94)
    for bu in (-0.33, 0.33):
        for bv in (-1.19, -0.97):
            pu, pv = LP(bu, bv)
            add_cyl(bank, "Int_Piano", "piano_ebony", pu, pv, z0, z0 + 0.44, 0.020, 0.026, segs=8)


def add_bookshelf_unit(bank, cu, cv, z0, yaw_deg=0.0, width=1.60, height=2.05):
    """Open-front oak bookcase stocked with varied-height colorful hardcovers, air gaps & brass bookends (0 SAT!)."""
    a = math.radians(yaw_deg)
    t, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    o = (cu, cv)
    hw = 0.5 * width
    add_local_box(bank, "Int_FurnWood", "oak_dark", o, t, n, -hw, hw, z0, z0 + height, -0.18, -0.14)
    add_local_box(bank, "Int_FurnWood", "oak_dark", o, t, n, -hw, -hw + 0.04, z0, z0 + height, -0.14, 0.16)
    add_local_box(bank, "Int_FurnWood", "oak_dark", o, t, n, hw - 0.04, hw, z0, z0 + height, -0.14, 0.16)
    add_local_box(bank, "Int_FurnWood", "oak_dark", o, t, n, -hw - 0.02, hw + 0.02, z0 + height - 0.05, z0 + height + 0.02, -0.16, 0.19)
    bk_mats = ["book_navy", "book_gold", "book_crimson", "book_forest", "book_cream"]
    n_sh = 5
    for ks in range(n_sh):
        zs = z0 + 0.12 + ks * (height - 0.24) / n_sh
        add_local_box(bank, "Int_FurnWood", "oak_dark", o, t, n, -hw + 0.042, hw - 0.042, zs - 0.025, zs, -0.138, 0.155)
        u_cur = -hw + 0.08
        idx = ks * 7
        while u_cur < hw - 0.14:
            if (idx % 9) == 4:
                add_local_box(bank, "Int_Hardware", "brass", o, t, n, u_cur, u_cur + 0.015, zs + 0.008, zs + 0.14, -0.06, 0.08)
                u_cur += 0.16
                idx += 1
                continue
            bw = 0.046 + (idx % 3) * 0.012
            bh = 0.19 + ((idx * 5) % 4) * 0.028
            bd = 0.11 + (idx % 2) * 0.025
            # >=16mm separation between neighboring books & from shelf/back panel -> 0 SAT!
            add_local_box(bank, "Int_Books", bk_mats[idx % len(bk_mats)], o, t, n,
                          u_cur, u_cur + bw - 0.017, zs + 0.015, zs + bh, -0.118, -0.118 + bd)
            u_cur += bw
            idx += 1


def add_banker_lamp(bank, cu, cv, z_top):
    """Classic stepped-brass & curved emerald-glass banker's study lamp!"""
    add_cyl(bank, "Int_Hardware", "brass", cu, cv, z_top + 0.008, z_top + 0.036, 0.075, 0.055, segs=12)
    add_cyl(bank, "Int_Hardware", "brass", cu, cv, z_top + 0.036, z_top + 0.30, 0.014, 0.011, segs=8)
    add_rod(bank, "Int_Lighting", "lamp_green", (cu - 0.095, cv, z_top + 0.31), (cu + 0.095, cv, z_top + 0.31), r=0.052, segs=10)
    add_cyl(bank, "Int_Hardware", "brass", cu - 0.105, cv, z_top + 0.28, z_top + 0.34, 0.012, 0.012, segs=6)
    add_cyl(bank, "Int_Hardware", "brass", cu + 0.105, cv, z_top + 0.28, z_top + 0.34, 0.012, 0.012, segs=6)


def add_bed_unit(bank, cu, cv, z0, yaw_deg=0.0, blanket="fab_navy"):
    """Tudor warm-oak bed w/ headboard, folded duvet, smooth plush ellipsoid pillow & accent throw pillow (0 SAT!)."""
    a = math.radians(yaw_deg)
    t, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    o = (cu, cv)
    for sx in (-0.48, 0.48):
        for sy in (-0.98, 0.98):
            hp = 0.98 if sy < 0 else 0.62
            add_local_box(bank, "Int_FurnWood", "oak_warm", o, t, n, sx - 0.035, sx + 0.035, z0, z0 + hp, sy - 0.035, sy + 0.035)
    add_local_box(bank, "Int_FurnWood", "oak_warm", o, t, n, -0.44, 0.44, z0 + 0.42, z0 + 0.92, -0.995, -0.95)
    add_local_box(bank, "Int_FurnWood", "oak_warm", o, t, n, -0.46, 0.46, z0 + 0.32, z0 + 0.42, -0.94, 0.94)
    # >=18mm clear of wood frame & between fabrics -> 0 SAT!
    add_local_box(bank, "Int_FurnFabric", "fab_cream", o, t, n, -0.415, 0.415, z0 + 0.438, z0 + 0.592, -0.905, 0.895)
    add_local_box(bank, "Int_FurnFabric", blanket, o, t, n, -0.440, 0.440, z0 + 0.460, z0 + 0.618, -0.355, 0.922)
    add_local_box(bank, "Int_FurnFabric", "fab_cream", o, t, n, -0.435, 0.435, z0 + 0.610, z0 + 0.642, -0.525, -0.375)
    pu = cu + n[0] * (-0.70)
    pv = cv + n[1] * (-0.70)
    add_ellipsoid(bank, "Int_FurnFabric", "fab_cream", pu, pv, z0 + 0.66, 0.34, 0.16, 0.072, yaw_deg=yaw_deg)
    # Accent AXD throw pillow resting against sleeping pillow
    pu2 = cu + n[0] * (-0.52)
    pv2 = cv + n[1] * (-0.52)
    add_ellipsoid(bank, "Int_FurnFabric", blanket, pu2, pv2, z0 + 0.67, 0.17, 0.09, 0.085, yaw_deg=yaw_deg + 8.0)


def add_desk_station(bank, cu, cv, z0, yaw_deg=0.0, seat_mat="fab_navy"):
    a = math.radians(yaw_deg)
    t, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    o = (cu, cv)
    add_local_box(bank, "Int_FurnWood", "oak_warm", o, t, n, -0.64, 0.64, z0 + 0.72, z0 + 0.76, -0.32, 0.32)
    add_local_box(bank, "Int_FurnWood", "oak_warm", o, t, n, 0.24, 0.62, z0, z0 + 0.72, -0.30, 0.30)
    add_local_box(bank, "Int_FurnWood", "oak_warm", o, t, n, -0.62, -0.56, z0, z0 + 0.72, -0.30, 0.30)
    # Drawer fronts proud >=8mm clear of pedestal -> 0 SAT!
    for zd in (0.14, 0.34, 0.54):
        add_local_box(bank, "Int_WoodTrim", "oak_dark", o, t, n, 0.27, 0.59, z0 + zd, z0 + zd + 0.14, 0.308, 0.324)
        add_cyl(bank, "Int_Hardware", "brass", cu + t[0]*0.43 + n[0]*0.332, cv + t[1]*0.43 + n[1]*0.332, z0 + zd + 0.055, z0 + zd + 0.085, 0.012, 0.012, segs=8)
    # Monitor, keyboard & desk lamp (>=8mm SAT clearance between frame & screen!)
    add_local_box(bank, "Int_Hardware", "iron", o, t, n, -0.05, 0.05, z0 + 0.768, z0 + 0.88, -0.20, -0.14)
    add_local_box(bank, "Int_Hardware", "iron", o, t, n, -0.26, 0.26, z0 + 0.86, z0 + 1.16, -0.19, -0.15)
    add_local_box(bank, "Int_Screens", "screen_dark", o, t, n, -0.24, 0.24, z0 + 0.88, z0 + 1.14, -0.142, -0.132)
    add_local_box(bank, "Int_Hardware", "iron", o, t, n, -0.19, 0.19, z0 + 0.768, z0 + 0.788, 0.02, 0.15)
    lu, lv = cu + t[0]*(-0.44) + n[0]*(-0.16), cv + t[1]*(-0.44) + n[1]*(-0.16)
    add_cyl(bank, "Int_Hardware", "brass", lu, lv, z0 + 0.768, z0 + 1.04, 0.048, 0.014, segs=10)
    add_cyl(bank, "Int_Lighting", "lamp_warm", lu, lv, z0 + 1.00, z0 + 1.14, 0.085, 0.055, segs=12)
    add_contoured_chair(bank, cu - t[0]*0.12 + n[0]*0.54, cv - t[1]*0.12 + n[1]*0.54, z0, yaw_deg=yaw_deg + 180.0, seat_mat=seat_mat, swivel=True)


def add_bathroom_suite(bank, u0, u1, v0, v1, z0, z_ceil, vanity_side="S", door_u=None):
    """Hero tiled sorority bathroom:
    - Full-perimeter 4-wall glazed ceramic subway-tile wainscot w/ porcelain bullnose cap
    - Shaker-door oak vanity w/ PUNCHED quartz countertop & TRUE 3D hollow recessed porcelain sink basins, chrome drains & curved gooseneck faucets
    - Solid 3D optical silvered mirror (pure glossy reflection) in beveled oak frame + brushed-nickel sconces
    - 2 prominent tiled glass shower enclosures on West half (glass doors, curbs, chrome rain showerheads & valves)
    - 2 floor-pilastered slate-navy toilet stalls on East half + brushed-chrome towel bars w/ folded towels (ZERO bathroom composite!)"""
    add_box(bank, "Int_Floors", "tile_bath", u0 + 0.01, u1 - 0.01, v0 + 0.01, v1 - 0.01, z0 + 0.008, z0 + 0.022)
    add_ceiling_fixture(bank, u0 + 0.30*(u1 - u0), 0.5*(v0 + v1), z_ceil, style="can")
    add_ceiling_fixture(bank, u0 + 0.70*(u1 - u0), 0.5*(v0 + v1), z_ceil, style="can")
    # Full-perimeter 4-wall glazed white subway-tile wainscot + crisp porcelain bullnose cap (z0+0.028 .. z0+1.32)!
    wt_z0, wt_z1 = z0 + 0.028, z0 + 1.32
    # South wall (break cleanly around bathroom door at door_u if present!)
    if door_u is not None:
        if door_u - 0.58 > u0 + 0.06:
            add_box(bank, "Int_BathTile", "tile_subway", u0 + 0.032, door_u - 0.58, v0 + 0.008, v0 + 0.028, wt_z0, wt_z1)
            add_box(bank, "Int_BathPorcelain", "porcelain", u0 + 0.032, door_u - 0.58, v0 + 0.008, v0 + 0.036, wt_z1 + 0.008, wt_z1 + 0.042)
        if u1 - 0.032 > door_u + 0.58:
            add_box(bank, "Int_BathTile", "tile_subway", door_u + 0.58, u1 - 0.032, v0 + 0.008, v0 + 0.028, wt_z0, wt_z1)
            add_box(bank, "Int_BathPorcelain", "porcelain", door_u + 0.58, u1 - 0.032, v0 + 0.008, v0 + 0.036, wt_z1 + 0.008, wt_z1 + 0.042)
    else:
        add_box(bank, "Int_BathTile", "tile_subway", u0 + 0.032, u1 - 0.032, v0 + 0.008, v0 + 0.028, wt_z0, wt_z1)
        add_box(bank, "Int_BathPorcelain", "porcelain", u0 + 0.032, u1 - 0.032, v0 + 0.008, v0 + 0.036, wt_z1 + 0.008, wt_z1 + 0.042)
    # North wall (full shower-height subway tile on West shower zone + wainscot on East stall zone!)
    add_box(bank, "Int_BathTile", "tile_subway", u0 + 0.032, u0 + 2.12, v1 - 0.028, v1 - 0.008, wt_z0, z0 + 2.24)
    add_box(bank, "Int_BathTile", "tile_subway", u0 + 2.13, u1 - 0.032, v1 - 0.028, v1 - 0.008, wt_z0, wt_z1)
    add_box(bank, "Int_BathPorcelain", "porcelain", u0 + 2.13, u1 - 0.032, v1 - 0.036, v1 - 0.008, wt_z1 + 0.008, wt_z1 + 0.042)
    # West wall (full-height shower tile in North shower corner + wainscot across rest!)
    add_box(bank, "Int_BathTile", "tile_subway", u0 + 0.008, u0 + 0.028, v1 - 1.38, v1 - 0.032, wt_z0, z0 + 2.24)
    add_box(bank, "Int_BathTile", "tile_subway", u0 + 0.008, u0 + 0.028, v0 + 0.032, v1 - 1.39, wt_z0, wt_z1)
    add_box(bank, "Int_BathPorcelain", "porcelain", u0 + 0.008, u0 + 0.036, v0 + 0.032, v1 - 1.39, wt_z1 + 0.008, wt_z1 + 0.042)
    # East wall wainscot
    add_box(bank, "Int_BathTile", "tile_subway", u1 - 0.028, u1 - 0.008, v0 + 0.032, v1 - 0.032, wt_z0, wt_z1)
    add_box(bank, "Int_BathPorcelain", "porcelain", u1 - 0.036, u1 - 0.008, v0 + 0.032, v1 - 0.032, wt_z1 + 0.008, wt_z1 + 0.042)

    # Brushed-chrome double towel bar + folded AXD navy & cream towels on West wall (replaces inappropriate composite!)
    tc_v = 0.5 * (v0 + v1) - 0.25
    add_rod(bank, "Int_Hardware", "stainless", (u0 + 0.09, tc_v - 0.42, z0 + 1.56), (u0 + 0.09, tc_v + 0.42, z0 + 1.56), r=0.012, segs=8)
    for dy_tb in (-0.42, 0.42):
        add_rod(bank, "Int_Hardware", "stainless", (u0 + 0.03, tc_v + dy_tb, z0 + 1.56), (u0 + 0.09, tc_v + dy_tb, z0 + 1.56), r=0.014, segs=8)
    add_box(bank, "Int_FurnFabric", "fab_navy", u0 + 0.072, u0 + 0.115, tc_v - 0.34, tc_v - 0.04, z0 + 1.12, z0 + 1.58)
    add_box(bank, "Int_FurnFabric", "fab_cream", u0 + 0.072, u0 + 0.115, tc_v + 0.04, tc_v + 0.34, z0 + 1.16, z0 + 1.58)

    # Multi-sink Shaker-Paneled Oak Vanity along South wall (strictly West of door_u if present: u0+0.12 .. van_u1!)
    van_u0 = u0 + 0.12
    van_u1 = (door_u - 0.64) if (door_u is not None and door_u - 0.64 > u0 + 2.2) else (u1 - 0.14)
    vy0, vy1 = v0 + 0.038, v0 + 0.64
    add_box(bank, "Int_WoodTrim", "oak_dark", van_u0 + 0.01, van_u1 - 0.01, vy0, vy1 - 0.08, z0 + 0.028, z0 + 0.11)
    # Recessed vanity cabinet cavity (stays below z0+0.70 so hollow recessed sink bowls sit cleanly inside!)
    add_box(bank, "Int_FurnWood", "oak_warm", van_u0, van_u1, vy0, vy1, z0 + 0.118, z0 + 0.69)
    # Front/side upper apron box around sink bays (z0+0.69..z0+0.84)
    add_box(bank, "Int_FurnWood", "oak_warm", van_u0, van_u1, vy1 - 0.06, vy1, z0 + 0.69, z0 + 0.84)
    add_box(bank, "Int_FurnWood", "oak_warm", van_u0, van_u0 + 0.06, vy0, vy1 - 0.06, z0 + 0.69, z0 + 0.84)
    add_box(bank, "Int_FurnWood", "oak_warm", van_u1 - 0.06, van_u1, vy0, vy1 - 0.06, z0 + 0.69, z0 + 0.84)
    n_doors = max(4, int((van_u1 - van_u0) / 0.50))
    dw = (van_u1 - van_u0 - 0.04) / n_doors
    for kd in range(n_doors):
        da, db = van_u0 + 0.02 + kd * dw + 0.014, van_u0 + 0.02 + (kd + 1) * dw - 0.014
        # Proud >=8mm clear of cabinet face -> 0 SAT!
        add_box(bank, "Int_FurnWood", "oak_warm", da, db, vy1 + 0.008, vy1 + 0.026, z0 + 0.14, z0 + 0.80)
        add_box(bank, "Int_WoodTrim", "oak_dark", da + 0.035, db - 0.035, vy1 + 0.034, vy1 + 0.042, z0 + 0.18, z0 + 0.76)
        px = db - 0.05 if kd % 2 == 0 else da + 0.05
        add_cyl(bank, "Int_Hardware", "stainless", px, vy1 + 0.058, z0 + 0.62, z0 + 0.72, 0.008, 0.008, segs=8)

    # PUNCHED White Quartz Countertop w/ TRUE 3D HOLLOW RECESSED PORCELAIN SINK BASINS + Chrome Drains + Gooseneck Faucets!
    van_len = van_u1 - van_u0
    n_sinks = 2 if van_len < 3.1 else 3
    su_step = van_len / n_sinks
    z_ct0, z_ct1 = z0 + 0.848, z0 + 0.896
    sy_c = vy0 + 0.34
    hole_hw, hole_hd = 0.23, 0.17
    # Continuous rear faucet deck strip + front apron strip
    add_box(bank, "Int_BathPorcelain", "porcelain", van_u0 - 0.02, van_u1 + 0.02, vy0, sy_c - hole_hd, z_ct0, z_ct1)
    add_box(bank, "Int_BathPorcelain", "porcelain", van_u0 - 0.02, van_u1 + 0.02, sy_c + hole_hd, vy1 + 0.04, z_ct0, z_ct1)
    # Bridge strips strictly BETWEEN & OUTSIDE the punched sink cutouts!
    s_centers = [van_u0 + (ks + 0.5) * su_step for ks in range(n_sinks)]
    cur_u = van_u0 - 0.02
    for sx in s_centers:
        if sx - hole_hw > cur_u + 0.01:
            add_box(bank, "Int_BathPorcelain", "porcelain", cur_u, sx - hole_hw, sy_c - hole_hd, sy_c + hole_hd, z_ct0, z_ct1)
        # TRUE 3D HOLLOW UNDERMOUNT RECESSED PORCELAIN BASIN (16 cm deep below countertop, >=16mm clear of cutout -> 0 SAT!)
        zb_bot = z0 + 0.72
        wt_b = 0.022
        bhw, bhd = hole_hw - 0.016, hole_hd - 0.016
        add_box(bank, "Int_BathPorcelain", "porcelain_bowl", sx - bhw, sx + bhw, sy_c - bhd, sy_c + bhd, zb_bot, zb_bot + 0.024)
        add_box(bank, "Int_BathPorcelain", "porcelain_bowl", sx - bhw, sx - bhw + wt_b, sy_c - bhd, sy_c + bhd, zb_bot + 0.024, z_ct1 + 0.008)
        add_box(bank, "Int_BathPorcelain", "porcelain_bowl", sx + bhw - wt_b, sx + bhw, sy_c - bhd, sy_c + bhd, zb_bot + 0.024, z_ct1 + 0.008)
        add_box(bank, "Int_BathPorcelain", "porcelain_bowl", sx - bhw + wt_b, sx + bhw - wt_b, sy_c - bhd, sy_c - bhd + wt_b, zb_bot + 0.024, z_ct1 + 0.008)
        add_box(bank, "Int_BathPorcelain", "porcelain_bowl", sx - bhw + wt_b, sx + bhw - wt_b, sy_c + bhd - wt_b, sy_c + bhd, zb_bot + 0.024, z_ct1 + 0.008)
        # Recessed chrome drain strainer inside hollow bottom + curved 3-segment gooseneck faucet + hot/cold handles!
        add_cyl(bank, "Int_Hardware", "stainless", sx, sy_c, zb_bot + 0.030, zb_bot + 0.042, 0.030, 0.030, segs=12)
        add_cyl(bank, "Int_Hardware", "iron", sx, sy_c, zb_bot + 0.043, zb_bot + 0.046, 0.016, 0.016, segs=10)
        fy = vy0 + 0.085
        add_cyl(bank, "Int_Hardware", "stainless", sx, fy, z_ct1 + 0.008, z_ct1 + 0.21, 0.015, 0.013, segs=10)
        add_rod(bank, "Int_Hardware", "stainless", (sx, fy, z_ct1 + 0.21), (sx, fy + 0.14, z_ct1 + 0.24), r=0.012, segs=8)
        add_rod(bank, "Int_Hardware", "stainless", (sx, fy + 0.14, z_ct1 + 0.24), (sx, fy + 0.20, z_ct1 + 0.15), r=0.011, segs=8)
        for sgn_h in (-1.0, 1.0):
            add_cyl(bank, "Int_Hardware", "stainless", sx + sgn_h * 0.10, fy, z_ct1 + 0.008, z_ct1 + 0.055, 0.014, 0.012, segs=8)
            add_rod(bank, "Int_Hardware", "stainless", (sx + sgn_h * 0.10, fy, z_ct1 + 0.048), (sx + sgn_h * 0.15, fy, z_ct1 + 0.052), r=0.008, segs=6)
        cur_u = sx + hole_hw
    if van_u1 + 0.02 > cur_u + 0.01:
        add_box(bank, "Int_BathPorcelain", "porcelain", cur_u, van_u1 + 0.02, sy_c - hole_hd, sy_c + hole_hd, z_ct0, z_ct1)

    # Framed SOLID 3D Optical Silvered Vanity Mirror (guaranteed +V outward face normal -> crisp true Cycles reflection!) + sconces!
    m_u0, m_u1 = van_u0 + 0.06, van_u1 - 0.06
    add_box(bank, "Int_WoodTrim", "oak_dark", m_u0, m_u1, v0 + 0.036, v0 + 0.068, z0 + 1.38, z0 + 2.24)
    add_box(bank, "Int_Mirror", "mirror", m_u0 + 0.06, m_u1 - 0.06, v0 + 0.076, v0 + 0.088, z0 + 1.44, z0 + 2.18)
    for sx in s_centers:
        add_cyl(bank, "Int_Hardware", "stainless", sx, v0 + 0.08, z0 + 2.30, z0 + 2.38, 0.04, 0.04, segs=8)
        add_cyl(bank, "Int_Lighting", "lamp_warm", sx, v0 + 0.12, z0 + 2.28, z0 + 2.42, 0.048, 0.055, segs=10)

    # North Wall: 2 PROMINENT TILED GLASS SHOWER ENCLOSURES on West Half (u0+0.04..u0+2.10) + 2 PILASTERED TOILET STALLS on East Half!
    st_y0, st_y1 = v1 - 1.34, v1 - 0.036
    sh_mid = u0 + 1.07
    # Twin Glass-and-Tile Shower Enclosures (prominently visible in probe_07_f2_bath AND mirror reflection!)
    for (sa, sb) in ((u0 + 0.04, sh_mid - 0.03), (sh_mid + 0.03, u0 + 2.10)):
        # Raised white porcelain shower pan + curb + stainless drain
        add_box(bank, "Int_BathPorcelain", "porcelain", sa, sb, st_y0, st_y1, z0 + 0.028, z0 + 0.13)
        add_cyl(bank, "Int_Hardware", "stainless", 0.5*(sa + sb), 0.5*(st_y0 + st_y1), z0 + 0.138, z0 + 0.145, 0.045, 0.045, segs=10)
        # Clear frameless glass shower door & top/side brushed-chrome channels (>=17mm clear of glass -> 0 SAT!)
        add_box(bank, "Int_Hardware", "stainless", sa, sb, st_y0, st_y0 + 0.038, z0 + 2.045, z0 + 2.085)
        add_box(bank, "Int_Hardware", "stainless", sa, sa + 0.026, st_y0, st_y0 + 0.038, z0 + 0.140, z0 + 2.040)
        add_box(bank, "Int_Hardware", "stainless", sb - 0.026, sb, st_y0, st_y0 + 0.038, z0 + 0.140, z0 + 2.040)
        add_quad(bank, "Int_Glass", "glass", (sa + 0.044, st_y0 + 0.020, z0 + 0.155), (sb - 0.044, st_y0 + 0.020, z0 + 0.155),
                 (sb - 0.044, st_y0 + 0.020, z0 + 2.025), (sa + 0.044, st_y0 + 0.020, z0 + 2.025))
        # Vertical chrome shower door pull handle
        add_rod(bank, "Int_Hardware", "stainless", (sb - 0.12, st_y0 - 0.03, z0 + 0.96), (sb - 0.12, st_y0 - 0.03, z0 + 1.32), r=0.011, segs=8)
        # Chrome rain showerhead + angled arm + mixing valve on tiled North wall
        sm = 0.5 * (sa + sb)
        add_cyl(bank, "Int_Hardware", "stainless", sm, v1 - 0.06, z0 + 1.14, z0 + 1.22, 0.052, 0.052, segs=10)
        add_rod(bank, "Int_Hardware", "stainless", (sm, v1 - 0.035, z0 + 2.08), (sm, v1 - 0.28, z0 + 1.98), r=0.013, segs=8)
        add_cyl(bank, "Int_Hardware", "stainless", sm, v1 - 0.29, z0 + 1.94, z0 + 1.98, 0.072, 0.024, segs=12)
    # Tiled divider wall between the two showers & separating showers from toilet stalls
    add_box(bank, "Int_BathTile", "tile_subway", sh_mid - 0.028, sh_mid + 0.028, st_y0 + 0.04, st_y1, z0 + 0.028, z0 + 2.18)
    add_box(bank, "Int_BathTile", "tile_subway", u0 + 2.105, u0 + 2.17, st_y0, st_y1, z0 + 0.028, z0 + 2.20)

    # 2 Floor-Pilastered Slate-Navy Toilet Stalls on East Half (u0 + 2.20 .. u1 - 0.06)
    st_u0 = u0 + 2.20
    n_stalls = 2
    stw = (u1 - 0.06 - st_u0) / n_stalls
    add_box(bank, "Int_Hardware", "stainless", st_u0, u1 - 0.06, st_y0 - 0.02, st_y0 + 0.04, z0 + 2.02, z0 + 2.08)
    for kt in range(n_stalls + 1):
        px = st_u0 + kt * stw
        add_box(bank, "Int_Hardware", "stainless", px - 0.025, px + 0.025, st_y0 - 0.02, st_y0 + 0.08, z0 + 0.028, z0 + 2.02)
        if kt > 0 and kt < n_stalls:
            add_box(bank, "Int_FurnFabric", "fab_slate", px - 0.018, px + 0.018, st_y0 + 0.088, st_y1, z0 + 0.28, z0 + 1.88)
        if kt < n_stalls:
            add_box(bank, "Int_FurnFabric", "fab_slate", px + 0.04, px + stw - 0.06, st_y0, st_y0 + 0.032, z0 + 0.28, z0 + 1.88)
            add_box(bank, "Int_Hardware", "stainless", px + stw - 0.14, px + stw - 0.08, st_y0 - 0.012, st_y0 + 0.042, z0 + 1.02, z0 + 1.07)
            tx = px + 0.5 * stw
            add_box(bank, "Int_BathPorcelain", "porcelain", tx - 0.20, tx + 0.20, v1 - 0.28, v1 - 0.04, z0 + 0.42, z0 + 0.82)
            add_cyl(bank, "Int_BathPorcelain", "porcelain", tx, v1 - 0.46, z0 + 0.028, z0 + 0.42, 0.14, 0.19, segs=12)


def _furnish_suite(bank, u0, u1, v0, v1, z0, z_ceil, bed_side="W", blanket="fab_navy", two_beds=True):
    """Furnish a warm sorority study-bedroom (1 or 2 oak beds w/ plush pillows, study desk, contoured swivel chair, wardrobe, area rug, framed composite, drum fixture)."""
    cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    add_ceiling_fixture(bank, cu, cv, z_ceil, style="drum")
    rw = min(0.95, 0.34 * (u1 - u0))
    rl = min(0.95, 0.34 * (v1 - v0))
    add_box(bank, "Int_Floors", "carpet_navy", cu - rw, cu + rw, cv - rl, cv + rl, z0 + 0.008, z0 + 0.016)
    if bed_side in ("W", "E"):
        bu = (u0 + 1.08) if bed_side == "W" else (u1 - 1.08)
        yw = -90.0 if bed_side == "W" else 90.0
        add_bed_unit(bank, bu, v0 + 0.72, z0 + 0.018, yaw_deg=yw, blanket=blanket)
        if two_beds and (v1 - v0) >= 3.2:
            add_bed_unit(bank, bu, v1 - 0.72, z0 + 0.018, yaw_deg=yw, blanket="fab_sky" if blanket == "fab_navy" else "fab_gold")
        du = (u1 - 0.52) if bed_side == "W" else (u0 + 0.52)
        add_desk_station(bank, du, cv, z0 + 0.018, yaw_deg=90.0 if bed_side == "W" else -90.0, seat_mat=blanket)
        # Detailed oak wardrobe cabinet (>=8mm proud paneled doors -> 0 SAT!)
        add_box(bank, "Int_FurnWood", "oak_warm", du - 0.28, du + 0.28, v0 + 0.14, v0 + 1.02, z0 + 0.018, z0 + 1.92)
        wf = du - 0.300 if bed_side == "W" else du + 0.288
        add_box(bank, "Int_WoodTrim", "oak_dark", wf, wf + 0.012, v0 + 0.18, v0 + 0.56, z0 + 0.12, z0 + 1.84)
        add_box(bank, "Int_WoodTrim", "oak_dark", wf, wf + 0.012, v0 + 0.60, v0 + 0.98, z0 + 0.12, z0 + 1.84)
        add_cyl(bank, "Int_Hardware", "brass", wf + (0.016 if bed_side == "E" else -0.006), v0 + 0.53, z0 + 1.02, z0 + 1.12, 0.010, 0.010, segs=6)
        add_cyl(bank, "Int_Hardware", "brass", wf + (0.016 if bed_side == "E" else -0.006), v0 + 0.63, z0 + 1.02, z0 + 1.12, 0.010, 0.010, segs=6)
        if bed_side == "E":
            add_framed_art(bank, u0 + 0.02, cv, z0 + 1.65, w=1.10, h=0.72, face="E", tex_mat="composite_tex")
    else:
        bv = (v0 + 1.08) if bed_side == "S" else (v1 - 1.08)
        yw = 0.0 if bed_side == "S" else 180.0
        add_bed_unit(bank, u0 + 0.76, bv, z0 + 0.018, yaw_deg=yw, blanket=blanket)
        if two_beds and (u1 - u0) >= 3.2:
            add_bed_unit(bank, u1 - 0.76, bv, z0 + 0.018, yaw_deg=yw, blanket="fab_sky" if blanket == "fab_navy" else "fab_rose")
        dv = (v1 - 0.52) if bed_side == "S" else (v0 + 0.52)
        add_desk_station(bank, cu, dv, z0 + 0.018, yaw_deg=180.0 if bed_side == "S" else 0.0, seat_mat=blanket)


# ==============================================================================
# 9. FLOOR SLABS, CEILINGS & COMPLETE 3-STORY INTERIOR LAYOUTS
# ==============================================================================
def _add_floor_slabs(bank, z_fl, z_ceil, floor_num):
    """Exact FID 788 multi-wing floor & ceiling slabs cleanly aligned to tight Grand Stairwell
    (U = 15.95..18.05, V = 11.70..15.20) & SW Fire Stairwell (0 SAT, ZERO roof poke-through!)."""
    z_bot = 0.02 if floor_num == 1 else (z_fl - 0.24)
    st_u0, st_u1, st_v0, st_v1 = 15.95, 18.05, 11.70, 15.20

    # (1) South Wing floor (U = 0.35..20.29, V = 0.35..11.70)
    add_box(bank, "Int_Floors", "wood_floor", U_SW_W + 0.35, U_S_E - 0.35, V_S + 0.35, st_v0, z_bot, z_fl)
    # (2) SW Courtyard Stair Block floor (U = 3.72..7.34, V = 11.70..15.60)
    if floor_num == 1:
        add_box(bank, "Int_Floors", "wood_floor", U_SC_W + 0.35, U_SC_E - 0.35, st_v0, V_SC_N - 0.35, z_bot, z_fl)
    else:
        add_box(bank, "Int_Floors", "wood_floor", U_SC_W + 0.35, U_SC_E - 0.35, st_v0, 12.60, z_bot, z_fl)
        add_box(bank, "Int_Floors", "wood_floor", U_SC_W + 0.35, 5.10, 12.60, V_SC_N - 0.35, z_bot, z_fl)
    # (3) Central N-S Spine + Entry Gable + Loggia Wing (stops cleanly at v_join = V_N_S + 0.35)
    v_join = V_N_S + 0.35
    if floor_num == 1:
        add_box(bank, "Int_Floors", "wood_floor", U_C_W + 0.35, U_LG_BACK - 0.35, st_v0, v_join, z_bot, z_fl)
        add_box(bank, "Int_Floors", "wood_floor", U_S_E - 0.35, U_EG_E - 0.35, V_EG_S + 0.35, V_EG_N - 0.35, z_bot, z_fl)
    else:
        # Cleanly split around exact Grand Stairwell cutout U = 15.95..18.05, V = 11.70..15.20!
        add_box(bank, "Int_Floors", "wood_floor", U_C_W + 0.35, st_u0, st_v0, v_join, z_bot, z_fl)
        add_box(bank, "Int_Floors", "wood_floor", st_u1, U_LG_E - 0.35, st_v0, v_join, z_bot, z_fl)
        add_box(bank, "Int_Floors", "wood_floor", st_u0, st_u1, st_v1, v_join, z_bot, z_fl)
        if floor_num == 2:
            add_box(bank, "Int_Floors", "wood_floor", U_LG_E - 0.35, U_EG_E - 0.35, V_EG_S + 0.35, V_EG_N - 0.35, z_bot, z_fl)
    # (4) North Wing floor (U = 3.42..22.17, V = 21.45..27.32)
    add_box(bank, "Int_Floors", "wood_floor", U_NW_W1 + 0.35, U_NE_E - 0.35, v_join, V_N - 0.35, z_bot, z_fl)
    add_box(bank, "Int_Floors", "wood_floor", U_NW_W2 + 0.35, U_NW_W1 + 0.35, V_NW_S2 + 0.35, V_NWV_N - 0.35, z_bot, z_fl)
    if floor_num == 1:
        add_box(bank, "Int_Floors", "tile_kitchen", U_NWV_W + 0.35, U_NW_W2 + 0.35, V_NWV_S + 0.35, V_NWV_N - 0.35, z_bot, z_fl)

    # Ceilings (strictly disjoint at vc_join = V_N_S + 0.37, aligned to exact Grand Stairwell cutout!)
    zc0, zc1 = z_ceil, z_ceil + 0.04
    vc_join = V_N_S + 0.37
    if floor_num in (1, 2):
        add_box(bank, "Int_Ceilings", "plaster_ceil", U_SW_W + 0.37, U_S_E - 0.37, V_S + 0.37, st_v0, zc0, zc1)
        add_box(bank, "Int_Ceilings", "plaster_ceil", U_C_W + 0.37, st_u0, st_v0, vc_join, zc0, zc1)
        add_box(bank, "Int_Ceilings", "plaster_ceil", st_u1, (U_LG_BACK if floor_num == 1 else U_LG_E) - 0.37, st_v0, vc_join, zc0, zc1)
        add_box(bank, "Int_Ceilings", "plaster_ceil", st_u0, st_u1, st_v1, vc_join, zc0, zc1)
        # Entry Gable ceiling: on F2 stay strictly north of cat-slide slope (V >= V_EG_S + 2.65 -> ZERO cat-slide poke-through!)
        v_eg_c0 = (V_EG_S + 0.37) if floor_num == 1 else (V_EG_S + 2.65)
        add_box(bank, "Int_Ceilings", "plaster_ceil", U_S_E - 0.37, U_EG_E - 0.37, v_eg_c0, V_EG_N - 0.37, zc0, zc1)
        add_box(bank, "Int_Ceilings", "plaster_ceil", U_NW_W1 + 0.37, U_NE_E - 0.37, vc_join, V_N - 0.37, zc0, zc1)
        add_box(bank, "Int_Ceilings", "plaster_ceil", U_NW_W2 + 0.37, U_NW_W1 + 0.37, V_NW_S2 + 0.37, V_NWV_N - 0.37, zc0, zc1)
    else:
        # 3F Collar-tie attic ceilings STRICTLY >=25 cm BELOW every outer Tudor shingle roof (ZERO poke-through, ZERO diagonal gap!)
        add_box(bank, "Int_Ceilings", "plaster_ceil", U_SW_W + 0.37, U_SW_SPLIT - 0.10, V_S + 0.37, V_S_N - 0.37, zc0, zc1)
        # Continuous seamless 3F Dormitory flat ceiling U = 10.10..16.60 across V = 0.35..11.68 (ZERO black diagonal slit!)
        add_box(bank, "Int_Ceilings", "plaster_ceil", U_SW_SPLIT - 0.10, 16.60, V_S + 0.35, V_S_N - 0.35, zc0, zc1)
        # Central Spine 3F flat ceiling U = 13.40..17.30
        add_box(bank, "Int_Ceilings", "plaster_ceil", 13.40, 17.30, V_S_N - 0.35, vc_join, zc0, zc1)
        # North Wing 3F flat ceiling V = 23.40..25.55
        add_box(bank, "Int_Ceilings", "plaster_ceil", U_NW_W2 + 0.37, U_NE_E - 0.37, 23.40, 25.55, zc0, zc1)
        add_box(bank, "Int_Ceilings", "plaster_ceil", U_SC_W + 0.37, U_SC_E - 0.37, V_S_N - 0.37, V_SC_N - 0.37, zc0, zc1)

        # Clean interior attic knee walls along sloped eaves (hiding low outer roof wedge cleanly!)
        # East Dormitory knee wall at U = 19.25 (Z = 7.15..7.90, strictly >=20cm below outer SE hip & East roof!)
        add_box(bank, "Int_Walls", "plaster", 19.25, 19.38, V_S + 0.35, V_S_N - 0.35, Z_FL_3, 7.90)
        add_box(bank, "Int_WoodTrim", "oak_dark", 19.228, 19.242, V_S + 0.36, V_S_N - 0.36, Z_FL_3 + 0.024, Z_FL_3 + 0.145)
        # Central Spine East knee wall at U = 19.85 (Z = 7.15..7.85) & West knee wall at U = 11.60 (Z = 7.15..7.90)
        add_box(bank, "Int_Walls", "plaster", 19.85, 19.98, 15.40, vc_join, Z_FL_3, 7.85)
        add_box(bank, "Int_Walls", "plaster", 11.47, 11.60, V_S_N - 0.35, vc_join, Z_FL_3, 7.90)
        # North Wing South & North knee walls (V = 22.30 & V = 26.40, strictly inside steep North roof!)
        add_box(bank, "Int_Walls", "plaster", U_NW_W2 + 0.38, 17.50, 22.17, 22.30, Z_FL_3, 7.90)
        add_box(bank, "Int_Walls", "plaster", U_NW_W2 + 0.38, U_NE_E - 0.38, 26.40, 26.53, Z_FL_3, 7.90)

        # Watertight PUNCHED sloped warm-plaster interior attic ceilings connecting knee walls seamlessly to flat ceilings!
        # (1) East Dormitory sloped lining (19.25, 7.90) -> (16.60, 9.45), PUNCHED FOR 2 BAY 1 EAST DORMERS (V=2.65, 5.75)!
        def u_in_b1(z):
            t = (z - 7.90) / (zc0 - 7.90)
            return 19.25 + t * (16.60 - 19.25)
        add_planar_roof_vz(bank, "Int_Ceilings", "plaster_ceil", u_in_b1,
                           lambda z: V_S + 0.35, lambda z: V_S_N - 0.35,
                           7.90, zc0, holes_vz=[(vd - 0.865, vd + 0.865, 7.90, 8.85) for vd in (2.65, 5.75)], flip=True)
        # (2) Bay 3 East sloped lining (19.85, 7.85) -> (17.30, 9.45), PUNCHED FOR 3 BAY 3 EAST DORMERS (V=16.95, 18.85, 20.65)!
        def u_in_b3(z):
            t = (z - 7.85) / (zc0 - 7.85)
            return 19.85 + t * (17.30 - 19.85)
        add_planar_roof_vz(bank, "Int_Ceilings", "plaster_ceil", u_in_b3,
                           lambda z: 15.40, lambda z: vc_join,
                           7.85, zc0, holes_vz=[(vd - 0.665, vd + 0.665, 7.85, 8.99) for vd in (16.95, 18.85, 20.65)], flip=True)
        # (3) West Courtyard sloped lining (11.60, 7.90) -> (13.40, 9.45), PUNCHED FOR 2 WEST DORMERS (V=14.40, 18.60)!
        def u_in_cw(z):
            t = (z - 7.90) / (zc0 - 7.90)
            return 11.60 + t * (13.40 - 11.60)
        add_planar_roof_vz(bank, "Int_Ceilings", "plaster_ceil", u_in_cw,
                           lambda z: V_S_N - 0.35, lambda z: vc_join,
                           7.90, zc0, holes_vz=[(vd - 0.74, vd + 0.74, 7.90, 8.91) for vd in (14.40, 18.60)], flip=False)
        # (4) North Wing North sloped lining (26.40, 7.90) -> (25.55, 9.45), PUNCHED FOR NORTH DORMER (U=19.30)!
        def v_in_nn(z):
            t = (z - 7.90) / (zc0 - 7.90)
            return 26.40 + t * (25.55 - 26.40)
        add_planar_roof_uz(bank, "Int_Ceilings", "plaster_ceil", v_in_nn,
                           lambda z: U_NW_W2 + 0.38, lambda z: U_NE_E - 0.38,
                           7.90, zc0, holes_uz=[(19.30 - 0.715, 19.30 + 0.715, 7.90, 8.93)], flip=False)
        # (5) North Wing South sloped lining (22.30, 7.90) -> (23.40, 9.45), stops strictly at U=17.50 clear of NE valley!
        def v_in_ns(z):
            t = (z - 7.90) / (zc0 - 7.90)
            return 22.30 + t * (23.40 - 22.30)
        add_planar_roof_uz(bank, "Int_Ceilings", "plaster_ceil", v_in_ns,
                           lambda z: U_NW_W2 + 0.38, lambda z: 17.50,
                           7.90, zc0, holes_uz=None, flip=True)


def build_floor_1(bank):
    """Floor 1: Grand Tudor Entry Foyer & Monolithic Enclosed Staircase, Formal Parlor (fireplace & piano),
    NE Study Library, Grand Dining Hall, Fully Furnished Commercial Chapter Kitchen, Chapter Room & SW Egress Stair."""
    z0, zc = Z_FL_1, Z_CEIL_1
    _add_floor_slabs(bank, z0, zc, floor_num=1)

    # ------------------------------------------------------------------
    # A. GRAND TUDOR ENTRY FOYER & ENCLOSED OAK STAIRCASE (U = 15.2..23.1, V = 9.8..15.4)
    # ------------------------------------------------------------------
    add_box(bank, "Int_Floors", "foyer_marble", 15.30, U_EG_E - 0.38, V_EG_S + 0.38, 15.36, z0 + 0.008, z0 + 0.018)
    add_box(bank, "Int_Floors", "carpet_navy", 18.60, 22.80, 10.65, 11.95, z0 + 0.024, z0 + 0.032)  # Welcome runner
    # Welcome oak console table w/ twin lamps + Alpha Eta composite portrait board!
    add_box(bank, "Int_FurnWood", "oak_dark", 20.40, 22.10, 14.95, 15.35, z0 + 0.024, z0 + 0.80)
    add_banker_lamp(bank, 20.75, 15.15, z0 + 0.80)
    add_banker_lamp(bank, 21.75, 15.15, z0 + 0.80)
    add_framed_art(bank, 21.25, 15.40, z0 + 1.72, w=1.45, h=0.92, face="S", tex_mat="composite_tex")
    add_ceiling_fixture(bank, 20.30, 12.60, zc, style="chandelier")
    # Grand Monolithic Enclosed Oak Staircase ascending 1F -> 2F (U = 16.05..17.95, V = 11.15..15.10, +V)
    add_monolithic_stair(bank, 16.05, 11.15, 1.90, 3.95, z0 + 0.02, Z_FL_2, dir_axis="+V")
    # Tight plaster stairwell skirt & dark-oak ceiling fascia hugging EXACT opening U = 15.95..18.05, V = 11.70..15.20 (>=16mm SAT clearance!)
    st_u0, st_u1, st_v0, st_v1 = 15.95, 18.05, 11.70, 15.20
    add_box(bank, "Int_Walls", "plaster", st_u0 + 0.016, st_u0 + 0.046, st_v0 + 0.016, st_v1 - 0.016, zc + 0.016, Z_FL_2 - 0.016)
    add_box(bank, "Int_Walls", "plaster", st_u1 - 0.046, st_u1 - 0.016, st_v0 + 0.016, st_v1 - 0.016, zc + 0.016, Z_FL_2 - 0.016)
    add_box(bank, "Int_Walls", "plaster", st_u0 + 0.048, st_u1 - 0.048, st_v0 + 0.016, st_v0 + 0.046, zc + 0.016, Z_FL_2 - 0.016)
    add_box(bank, "Int_Walls", "plaster", st_u0 + 0.048, st_u1 - 0.048, st_v1 - 0.046, st_v1 - 0.016, zc + 0.016, Z_FL_2 - 0.016)
    add_box(bank, "Int_WoodTrim", "oak_dark", st_u0 - 0.08, st_u1 + 0.08, st_v0 - 0.08, st_v0, zc - 0.080, zc - 0.016)
    add_box(bank, "Int_WoodTrim", "oak_dark", st_u0 - 0.08, st_u1 + 0.08, st_v1, st_v1 + 0.08, zc - 0.080, zc - 0.016)
    add_box(bank, "Int_WoodTrim", "oak_dark", st_u0 - 0.08, st_u0, st_v0, st_v1, zc - 0.080, zc - 0.016)
    add_box(bank, "Int_WoodTrim", "oak_dark", st_u1, st_u1 + 0.08, st_v0, st_v1, zc - 0.080, zc - 0.016)
    # Full plaster corner covers sealing exterior courtyard brick returns inside Foyer & Parlor (strictly inside brick -> ZERO raw brick!)
    add_box(bank, "Int_Walls", "plaster", U_C_W + 0.22, U_C_W + 0.36, V_S_N - 0.38, V_S_N + 0.42, z0, zc - 0.008)
    add_box(bank, "Int_Walls", "plaster", U_C_W + 0.22, U_C_W + 0.36, V_N_S - 0.42, V_N_S + 0.40, z0, zc - 0.008)
    # Partitions separating Foyer from Formal Parlor (North) & Dining Hall (South) + Parlor from Chapter Room (paneled wainscoting!)
    add_int_wall(bank, 10.04, U_LG_BACK - 0.35, 15.40, 15.54, z0, zc, door_at=18.80, door_w=2.40, door_leaf=False, wainscot_h=1.10)
    add_int_wall(bank, 10.23, U_S_E - 0.35, 9.80, 9.94, z0, zc, door_at=18.20, door_w=2.40, door_leaf=False, wainscot_h=1.10)
    add_int_wall(bank, 10.04, 15.52, 21.48, 21.62, z0, zc, door_at=12.80, door_w=1.80, door_leaf=False, wainscot_h=1.10)

    # ------------------------------------------------------------------
    # B. FORMAL PARLOR / CHAPTER LIVING ROOM (U = 10.0..20.4, V = 15.5..21.5 — behind 3-bay recessed loggia!)
    # ------------------------------------------------------------------
    # Coffered dark-oak Tudor ceiling beams terminated cleanly into framing girders CLEAR of fireplace cheek (V=17.50..19.90)!
    add_box(bank, "Int_WoodTrim", "oak_dark", 10.06, U_LG_BACK - 0.36, 15.56, 15.78, zc - 0.24, zc - 0.014)
    add_box(bank, "Int_WoodTrim", "oak_dark", 10.06, U_LG_BACK - 0.36, 21.18, 21.40, zc - 0.24, zc - 0.014)
    # E-W coffered beams at V = 17.20 and V = 20.15 (strictly clear of chimney breast V = 17.50..19.90!)
    for bv in (17.20, 20.15):
        add_box(bank, "Int_WoodTrim", "oak_dark", 10.06, U_LG_BACK - 0.36, bv - 0.11, bv + 0.11, zc - 0.22, zc - 0.014)
    # Full-span N-S structural girders at U = 12.60, 15.22 (cleanly framing chimney East face!), and 17.85
    for bu in (12.60, 15.22, 17.85):
        add_box(bank, "Int_WoodTrim", "oak_dark", bu - 0.10, bu + 0.10, 15.79, 21.17, zc - 0.20, zc - 0.014)
    # Monumental Carved Limestone Fireplace on North-West Chimney Breast (U=14.30..15.10, V=17.50..19.90 -> facing East!)
    add_box(bank, "Int_Walls", "plaster", 14.30, 15.10, 17.50, 19.90, z0, zc - 0.014)
    add_fireplace_hearth(bank, 15.10, 18.70, z0, face="E")
    add_framed_art(bank, 15.11, 18.70, z0 + 2.24, w=1.08, h=1.30, face="E", tex_mat="crest_tex")
    # Bordered Double-Blue & Gold Persian Rug before hearth & French doors!
    add_quad(bank, "Int_Rugs", "rug_persian",
             (15.95, 16.30, z0 + 0.012), (19.65, 16.30, z0 + 0.012),
             (19.65, 20.90, z0 + 0.012), (15.95, 20.90, z0 + 0.012), uv=True)
    # Paired Tailored Cream Tufted Sofas w/ Navy Throw Pillows + Armchair + Oak Coffee Table!
    add_tufted_sofa(bank, 17.80, 16.95, z0 + 0.020, yaw_deg=0.0, width=2.25, mat="fab_cream", pillow_mat="fab_navy")
    add_tufted_sofa(bank, 17.80, 20.30, z0 + 0.020, yaw_deg=180.0, width=2.25, mat="fab_cream", pillow_mat="fab_sky")
    add_tufted_sofa(bank, 19.35, 18.62, z0 + 0.020, yaw_deg=90.0, width=1.15, mat="fab_navy", pillow_mat="fab_gold")
    add_box(bank, "Int_FurnWood", "oak_dark", 17.15, 18.45, 18.12, 19.12, z0 + 0.42, z0 + 0.47)
    for tx in (17.25, 18.35):
        for ty in (18.22, 19.02):
            add_cyl(bank, "Int_FurnWood", "oak_dark", tx, ty, z0 + 0.020, z0 + 0.42, 0.026, 0.032, segs=8)
    add_baby_grand_piano(bank, 12.10, 18.60, z0 + 0.010, yaw_deg=-90.0)
    add_ceiling_fixture(bank, 17.65, 18.60, zc, style="chandelier")
    add_ceiling_fixture(bank, 12.10, 18.60, zc, style="chandelier")

    # ------------------------------------------------------------------
    # C. NE SUNROOM / FORMAL STUDY LIBRARY (U = 15.8..22.1, V = 21.6..27.3 — behind NE triple 1F window!)
    # ------------------------------------------------------------------
    add_int_wall(bank, 15.60, U_LG_BACK - 0.35, 21.48, 21.62, z0, zc, door_at=18.40, door_w=2.00, door_leaf=False, wainscot_h=1.10)
    add_int_wall(bank, 15.54, 15.68, 21.62, V_N - 0.35, z0, zc, door_at=24.40, door_w=1.10, door_leaf=True, wainscot_h=1.10)
    add_box(bank, "Int_Floors", "carpet_navy", 16.50, 21.40, 22.30, 26.60, z0 + 0.008, z0 + 0.016)
    add_bookshelf_unit(bank, 16.00, 22.72, z0 + 0.010, yaw_deg=-90.0, width=1.55, height=2.15)
    add_bookshelf_unit(bank, 16.00, 26.15, z0 + 0.010, yaw_deg=-90.0, width=1.65, height=2.15)
    add_box(bank, "Int_FurnWood", "oak_dark", 18.20, 20.60, 23.60, 25.30, z0 + 0.74, z0 + 0.80)
    for tx in (18.38, 20.42):
        for ty in (23.78, 25.12):
            add_cyl(bank, "Int_FurnWood", "oak_dark", tx, ty, z0 + 0.024, z0 + 0.74, 0.042, 0.052, segs=10)
    add_banker_lamp(bank, 18.80, 24.45, z0 + 0.80)
    add_banker_lamp(bank, 20.00, 24.45, z0 + 0.80)
    for cx in (18.70, 19.40, 20.10):
        add_contoured_chair(bank, cx, 23.18, z0 + 0.024, yaw_deg=0.0, seat_mat="fab_sky")
        add_contoured_chair(bank, cx, 25.72, z0 + 0.024, yaw_deg=180.0, seat_mat="fab_sky")
    add_ceiling_fixture(bank, 19.40, 24.45, zc, style="chandelier")

    # ------------------------------------------------------------------
    # D. GRAND FORMAL DINING HALL (South-East Wing, U = 10.2..20.3, V = 0.35..9.8 — behind 3 SE Patio French doors!)
    # ------------------------------------------------------------------
    # Paneled oak wainscoting & oak baseboard on East (Dining) side ONLY -> Kitchen West side gets sanitary cove base & glazed subway tile!
    add_int_wall(bank, 10.06, 10.20, V_S + 0.35, V_S_N - 0.35, z0, zc, door_at=5.20, door_w=1.35, door_leaf=False, wainscot_h=1.15, wainscot_sides="E", base_sides="E")
    for tu_c in (13.00, 17.20):
        for tv_c in (2.80, 6.80):
            add_box(bank, "Int_FurnWood", "oak_dark", tu_c - 1.55, tu_c + 1.55, tv_c - 0.54, tv_c + 0.54, z0 + 0.74, z0 + 0.79)
            add_box(bank, "Int_FurnFabric", "fab_navy", tu_c - 1.48, tu_c + 1.48, tv_c - 0.16, tv_c + 0.16, z0 + 0.798, z0 + 0.808)
            for lx in (tu_c - 1.32, tu_c + 1.32):
                for ly in (tv_c - 0.42, tv_c + 0.42):
                    add_cyl(bank, "Int_FurnWood", "oak_dark", lx, ly, z0 + 0.010, z0 + 0.74, 0.036, 0.044, segs=8)
            for px in (tu_c - 1.05, tu_c, tu_c + 1.05):
                for sgn in (-1.0, 1.0):
                    add_cyl(bank, "Int_BathPorcelain", "porcelain", px, tv_c + sgn*0.33, z0 + 0.798, z0 + 0.814, 0.12, 0.13, segs=14)
                    add_contoured_chair(bank, px, tv_c + sgn*0.84, z0 + 0.010, yaw_deg=180.0 if sgn > 0 else 0.0, seat_mat="fab_navy")
    add_box(bank, "Int_FurnWood", "oak_dark", 10.26, 10.80, 1.40, 3.80, z0 + 0.010, z0 + 0.88)
    add_framed_art(bank, 10.22, 2.60, z0 + 1.85, w=1.40, h=0.88, face="E", tex_mat="composite_tex")
    add_ceiling_fixture(bank, 13.00, 4.80, zc, style="chandelier")
    add_ceiling_fixture(bank, 17.20, 4.80, zc, style="chandelier")

    # ------------------------------------------------------------------
    # E. FULLY FURNISHED COMMERCIAL CHAPTER KITCHEN & PANTRY (SW Rear Wing, U = 0.35..10.06, V = 0.35..11.70)
    # ------------------------------------------------------------------
    add_box(bank, "Int_Floors", "tile_kitchen", U_SW_W + 0.36, 10.04, V_S + 0.36, V_S_N - 0.36, z0 + 0.008, z0 + 0.022)
    # Continuous sealed North kitchen wall sealing left-wall vertical slit completely (oak base on North stair side ONLY!)
    add_int_wall(bank, 3.10, 10.04, 11.70, 11.84, z0, zc, door_at=4.60, door_w=1.00, door_leaf=True, base_sides="none")
    # Sanitary dark rubber cove baseboards along East & North kitchen walls (>=15mm clear of plaster -> 0 SAT!)
    add_box(bank, "Int_WoodTrim", "cove_base", 10.030, 10.044, 5.95, 11.65, z0 + 0.028, z0 + 0.145)
    add_box(bank, "Int_WoodTrim", "cove_base", 0.38, 4.00, 11.665, 11.682, z0 + 0.028, z0 + 0.145)
    add_box(bank, "Int_WoodTrim", "cove_base", 5.20, 10.01, 11.665, 11.682, z0 + 0.028, z0 + 0.145)
    # Full-width glazed white subway-tile backsplash along East cookline & North dishwashing walls!
    add_box(bank, "Int_BathTile", "tile_subway", 10.02, 10.044, 5.95, 11.65, z0 + 0.88, z0 + 1.92)
    add_box(bank, "Int_BathTile", "tile_subway", 0.42, 3.80, 11.66, 11.682, z0 + 0.88, z0 + 1.92)
    add_box(bank, "Int_BathTile", "tile_subway", 5.30, 10.00, 11.66, 11.682, z0 + 0.88, z0 + 1.92)

    # 6-Burner Commercial Stainless Gas Range w/ Oven Doors, Full 6 Cast-Iron Spider Grates, Red Knobs & Ducted Exhaust Hood!
    rx0, rx1, ry0, ry1 = 8.95, 9.98, 7.00, 9.40
    add_box(bank, "Int_KitchenSteel", "stainless", rx0, rx1, ry0, ry1, z0 + 0.028, z0 + 0.90)
    for oy0, oy1 in ((7.14, 8.10), (8.26, 9.24)):
        add_box(bank, "Int_Hardware", "hvac_grey", rx0 - 0.018, rx0 - 0.008, oy0, oy1, z0 + 0.14, z0 + 0.68)
        add_rod(bank, "Int_Hardware", "stainless", (rx0 - 0.050, oy0 + 0.08, z0 + 0.62), (rx0 - 0.050, oy1 - 0.08, z0 + 0.62), r=0.014, segs=8)
    add_box(bank, "Int_KitchenSteel", "iron", rx0 + 0.05, rx1 - 0.05, ry0 + 0.05, ry1 - 0.05, z0 + 0.908, z0 + 0.935)
    # 6 distinct cast-iron spider grates (2 deep x 3 wide) + inner burner rings!
    for by in (7.42, 8.20, 8.98):
        for bx in (9.24, 9.68):
            add_box(bank, "Int_Hardware", "iron", bx - 0.18, bx + 0.18, by - 0.16, by - 0.13, z0 + 0.938, z0 + 0.968)
            add_box(bank, "Int_Hardware", "iron", bx - 0.18, bx + 0.18, by + 0.13, by + 0.16, z0 + 0.938, z0 + 0.968)
            add_box(bank, "Int_Hardware", "iron", bx - 0.18, bx + 0.18, by - 0.018, by + 0.018, z0 + 0.938, z0 + 0.968)
            add_box(bank, "Int_Hardware", "iron", bx - 0.018, bx + 0.018, by - 0.16, by + 0.16, z0 + 0.938, z0 + 0.968)
            add_cyl(bank, "Int_Hardware", "hvac_grey", bx, by, z0 + 0.938, z0 + 0.955, 0.065, 0.065, segs=12)
        add_cyl(bank, "Int_KitchenSteel", "red_knob", rx0 - 0.02, by - 0.15, z0 + 0.78, z0 + 0.82, 0.024, 0.024, segs=10)
        add_cyl(bank, "Int_KitchenSteel", "red_knob", rx0 - 0.02, by + 0.15, z0 + 0.78, z0 + 0.82, 0.024, 0.024, segs=10)
    # Stainless stockpot w/ lid + cast-iron skillet on front/back burners
    add_cyl(bank, "Int_KitchenSteel", "stainless", 9.46, 7.42, z0 + 0.972, z0 + 1.24, 0.14, 0.14, segs=16)
    add_cyl(bank, "Int_KitchenSteel", "stainless", 9.46, 7.42, z0 + 1.248, z0 + 1.27, 0.148, 0.138, segs=16)
    add_cyl(bank, "Int_Hardware", "iron", 9.24, 8.98, z0 + 0.972, z0 + 1.03, 0.13, 0.14, segs=14)
    # Ducted Stainless Exhaust Hood anchored cleanly into ceiling!
    add_box(bank, "Int_KitchenSteel", "stainless", rx0 - 0.22, rx1 + 0.02, ry0 - 0.16, ry1 + 0.16, z0 + 1.96, z0 + 2.46)
    add_box(bank, "Int_KitchenSteel", "stainless", 9.15, 9.85, 7.75, 8.65, z0 + 2.468, zc - 0.008)

    # FLANKING STAINLESS PREP COUNTERS, APPLIANCES & STOCKED UPPER WALL SHELVING along East Wall (both sides of range!)
    for (cy0, cy1) in ((6.00, 6.94), (9.46, 11.55)):
        add_box(bank, "Int_KitchenSteel", "stainless", 9.05, 9.98, cy0, cy1, z0 + 0.86, z0 + 0.90)
        add_box(bank, "Int_KitchenSteel", "stainless", 9.10, 9.94, cy0 + 0.04, cy1 - 0.04, z0 + 0.24, z0 + 0.27)
        for lx_k in (9.12, 9.92):
            for ly_k in (cy0 + 0.06, cy1 - 0.06):
                add_cyl(bank, "Int_KitchenSteel", "stainless", lx_k, ly_k, z0 + 0.028, z0 + 0.86, 0.024, 0.024, segs=8)
    # Butcher-block cutting board on South prep counter + commercial coffee urn & mixing bowls on North prep counter!
    add_box(bank, "Int_FurnWood", "oak_warm", 9.18, 9.82, 6.18, 6.76, z0 + 0.908, z0 + 0.948)
    add_cyl(bank, "Int_KitchenSteel", "stainless", 9.52, 10.05, z0 + 0.908, z0 + 1.38, 0.16, 0.16, segs=16)  # Commercial coffee urn
    add_cyl(bank, "Int_KitchenSteel", "stainless", 9.52, 10.65, z0 + 0.908, z0 + 1.06, 0.16, 0.11, segs=16)  # Stainless mixing bowl
    add_box(bank, "Int_Hardware", "red_knob", 9.28, 9.74, 11.00, 11.36, z0 + 0.908, z0 + 1.24)  # Commercial red stand mixer!
    # Stocked Upper Stainless Wall Shelves along East Wall (North of Hood, V=9.65..11.50, Z=1.60 & 2.02!)
    for z_sh in (z0 + 1.60, z0 + 2.02):
        add_box(bank, "Int_KitchenSteel", "stainless", 9.48, 9.98, 9.65, 11.50, z_sh, z_sh + 0.035)
    for pv in (9.90, 10.35, 10.85, 11.25):
        add_cyl(bank, "Int_BathPorcelain", "porcelain", 9.72, pv, z0 + 1.643, z0 + 1.84, 0.13, 0.13, segs=14)
        add_cyl(bank, "Int_KitchenSteel", "stainless", 9.72, pv, z0 + 2.063, z0 + 2.26, 0.11, 0.13, segs=14)

    # NORTH WALL COMMERCIAL PREP & DRY-STORAGE RACK (visible right on the left side of probe_05_kitchen!)
    # Commercial Stainless Prep Table & Shelving (U = 5.45..8.85, V = 10.90..11.62)
    add_box(bank, "Int_KitchenSteel", "stainless", 5.50, 8.85, 10.90, 11.62, z0 + 0.86, z0 + 0.90)
    add_box(bank, "Int_KitchenSteel", "stainless", 5.56, 8.79, 10.96, 11.56, z0 + 0.24, z0 + 0.27)
    for lx_k in (5.58, 7.18, 8.78):
        for ly_k in (10.98, 11.54):
            add_cyl(bank, "Int_KitchenSteel", "stainless", lx_k, ly_k, z0 + 0.028, z0 + 0.86, 0.024, 0.024, segs=8)
    # Upper double-tier stainless wall rack stocked w/ plates, bowls, pans & jars above North prep counter!
    for z_sh in (z0 + 1.56, z0 + 1.98):
        add_box(bank, "Int_KitchenSteel", "stainless", 5.60, 8.75, 11.22, 11.62, z_sh, z_sh + 0.035)
    for pu_n in (5.95, 6.55, 7.20, 7.85, 8.40):
        add_cyl(bank, "Int_BathPorcelain", "porcelain", pu_n, 11.42, z0 + 1.603, z0 + 1.80, 0.13, 0.13, segs=14)
        add_cyl(bank, "Int_KitchenSteel", "stainless", pu_n, 11.42, z0 + 2.023, z0 + 2.22, 0.11, 0.13, segs=14)
    # Butcher block, microwave/convection oven & supply canisters on North prep counter
    add_box(bank, "Int_FurnWood", "oak_warm", 5.75, 6.65, 11.02, 11.52, z0 + 0.908, z0 + 0.95)
    add_box(bank, "Int_KitchenSteel", "stainless", 7.15, 7.95, 11.05, 11.55, z0 + 0.908, z0 + 1.32)
    add_box(bank, "Int_Screens", "screen_dark", 7.22, 7.72, 11.03, 11.042, z0 + 0.98, z0 + 1.24)
    for su_c in (8.25, 8.58):
        add_cyl(bank, "Int_BathPorcelain", "porcelain", su_c, 11.30, z0 + 0.908, z0 + 1.18, 0.10, 0.10, segs=12)

    # Commercial Double-Basin Dishwashing Sink & Upper Plate Rack (NW corner, U = 0.65..3.80, V = 10.80..11.62)
    add_box(bank, "Int_KitchenSteel", "stainless", 0.65, 3.80, 10.80, 11.62, z0 + 0.028, z0 + 0.88)
    for s_u in (1.65, 2.75):
        add_box(bank, "Int_Hardware", "hvac_grey", s_u - 0.36, s_u + 0.36, 10.95, 11.48, z0 + 0.888, z0 + 0.900)
        add_cyl(bank, "Int_Hardware", "stainless", s_u, 11.22, z0 + 0.908, z0 + 0.916, 0.032, 0.032, segs=10)
    add_cyl(bank, "Int_Hardware", "stainless", 2.20, 11.52, z0 + 0.888, z0 + 1.44, 0.018, 0.014, segs=8)
    add_rod(bank, "Int_Hardware", "stainless", (2.20, 11.52, z0 + 1.44), (2.20, 11.24, z0 + 1.32), r=0.014, segs=8)
    add_box(bank, "Int_KitchenSteel", "stainless", 0.85, 3.65, 11.24, 11.62, z0 + 1.56, z0 + 1.60)
    for pu in (1.20, 1.85, 2.60, 3.25):
        add_cyl(bank, "Int_BathPorcelain", "porcelain", pu, 11.42, z0 + 1.608, z0 + 1.78, 0.12, 0.12, segs=14)

    # Central Stainless Prep Island w/ Butcher Block, Bowls & Overhead Pot Rack + Twin Commercial Refrigerators!
    add_box(bank, "Int_KitchenSteel", "stainless", 4.20, 7.20, 4.10, 5.40, z0 + 0.86, z0 + 0.92)
    add_box(bank, "Int_KitchenSteel", "stainless", 4.30, 7.10, 4.20, 5.30, z0 + 0.24, z0 + 0.28)
    for ix in (4.30, 7.10):
        for iy in (4.20, 5.30):
            add_cyl(bank, "Int_KitchenSteel", "stainless", ix, iy, z0 + 0.028, z0 + 0.86, 0.026, 0.026, segs=8)
    add_box(bank, "Int_FurnWood", "oak_warm", 4.55, 5.45, 4.35, 5.15, z0 + 0.928, z0 + 0.968)
    add_cyl(bank, "Int_KitchenSteel", "stainless", 6.20, 4.75, z0 + 0.928, z0 + 1.10, 0.18, 0.12, segs=16)
    # Overhead suspended stainless pot rack anchored into ceiling!
    add_box(bank, "Int_Hardware", "iron", 4.65, 6.75, 4.45, 5.05, z0 + 2.26, z0 + 2.30)
    for rx_p in (4.75, 6.65):
        for ry_p in (4.55, 4.95):
            add_rod(bank, "Int_Hardware", "iron", (rx_p, ry_p, z0 + 2.30), (rx_p, ry_p, zc - 0.01), r=0.012, segs=6)
    for hp_u in (5.05, 5.65, 6.25):
        add_cyl(bank, "Int_KitchenSteel", "stainless", hp_u, 4.75, z0 + 2.02, z0 + 2.18, 0.12, 0.13, segs=14)
    for fu in (1.20, 2.75):
        add_box(bank, "Int_KitchenSteel", "stainless", fu, fu + 1.32, 0.44, 1.24, z0 + 0.028, z0 + 2.12)
        add_box(bank, "Int_Hardware", "iron", fu + 0.65, fu + 0.67, 1.248, 1.260, z0 + 0.14, z0 + 2.04)
        add_cyl(bank, "Int_Hardware", "stainless", fu + 0.56, 1.275, z0 + 1.10, z0 + 1.56, 0.012, 0.012, segs=8)
        add_cyl(bank, "Int_Hardware", "stainless", fu + 0.76, 1.275, z0 + 1.10, z0 + 1.56, 0.012, 0.012, segs=8)
    for ku in (2.80, 6.20, 8.40):
        for kv in (3.00, 8.20):
            add_ceiling_fixture(bank, ku, kv, zc, style="can")

    # ------------------------------------------------------------------
    # F. CHAPTER MEETING / RITUAL ROOM (NW Full-Brick Wing, U = 3.5..15.5, V = 21.5..27.3)
    # ------------------------------------------------------------------
    add_box(bank, "Int_Floors", "carpet_navy", 4.20, 15.30, 21.65, 27.15, z0 + 0.008, z0 + 0.018)
    # Plaster corner covers STRICTLY INSIDE exterior brick corners (U >= U_NW_W1 + 0.22 -> ZERO exterior white slab in ext_05!)
    add_box(bank, "Int_Walls", "plaster", U_NW_W1 + 0.22, U_NW_W1 + 0.38, V_N_S + 0.28, V_NW_S2 + 0.38, z0, zc - 0.008)
    add_box(bank, "Int_Walls", "plaster", U_NWV_E + 0.02, U_NWV_E + 0.36, V_NWV_N - 0.38, V_N - 0.28, z0, zc - 0.008)
    add_box(bank, "Int_WoodTrim", "oak_dark", 4.52, 15.48, V_N_S + 0.35, V_N_S + 0.37, z0 + 0.026, z0 + 0.145)
    add_box(bank, "Int_WoodTrim", "oak_dark", 5.88, 15.48, V_N - 0.37, V_N - 0.35, z0 + 0.026, z0 + 0.145)
    # Officer Dais, Lectern & Giant Framed Alpha Xi Delta Coat-of-Arms Crest Banner on West Wall!
    add_box(bank, "Int_FurnWood", "oak_dark", 4.55, 6.25, 22.80, 26.00, z0 + 0.024, z0 + 0.22)
    add_box(bank, "Int_FurnWood", "oak_dark", 5.25, 5.90, 24.05, 24.75, z0 + 0.228, z0 + 1.24)
    add_box(bank, "Int_Hardware", "brass", 5.908, 5.932, 24.22, 24.58, z0 + 0.78, z0 + 1.12)
    add_framed_art(bank, 4.55, 24.40, z0 + 2.05, w=1.25, h=1.50, face="E", tex_mat="crest_tex")
    for bu in (8.20, 10.20, 12.20):
        add_box(bank, "Int_FurnWood", "oak_dark", bu - 0.26, bu + 0.26, 22.40, 26.40, z0 + 0.42, z0 + 0.47)
        add_box(bank, "Int_FurnFabric", "fab_navy", bu - 0.22, bu + 0.22, 22.46, 26.34, z0 + 0.478, z0 + 0.518)
        add_box(bank, "Int_FurnWood", "oak_dark", bu + 0.22, bu + 0.28, 22.40, 26.40, z0 + 0.478, z0 + 0.94)
        for ly in (22.50, 24.40, 26.30):
            add_box(bank, "Int_FurnWood", "oak_dark", bu - 0.24, bu + 0.26, ly - 0.04, ly + 0.04, z0 + 0.024, z0 + 0.42)
    add_ceiling_fixture(bank, 8.80, 24.40, zc, style="chandelier")
    add_ceiling_fixture(bank, 13.00, 24.40, zc, style="chandelier")

    # ------------------------------------------------------------------
    # G. SW REAR FIRE EGRESS STAIRWELL (U = 3.7..7.3, V = 11.8..15.6) + EXIT SIGN!
    # ------------------------------------------------------------------
    add_monolithic_stair(bank, 5.20, 12.15, 1.55, 3.25, z0 + 0.02, Z_FL_2, dir_axis="+V")
    add_box(bank, "Int_Lighting", "exit_green", 4.40, 4.82, 11.61, 11.69, z0 + 2.28, z0 + 2.46)
    add_ceiling_fixture(bank, 5.50, 13.80, zc, style="can")


def build_floor_2(bank):
    """Floor 2: Oak-trimmed C-plan corridor, 10 furnished 2-sister study-bedrooms, Cohesive 2F Study & TV Lounge,
    Entry Gable Reading Nook, Hero Tiled 2F Sorority Bathroom (w/ glass showers!), Grand Stairwell & SW Fire Stair."""
    z0, zc = Z_FL_2, Z_CEIL_2
    _add_floor_slabs(bank, z0, zc, floor_num=2)

    # Disjoint double-blue corridor runners strictly inside hallways (stopped cleanly outside 2F Study Lounge!)
    add_box(bank, "Int_Floors", "carpet_navy", 5.20, 18.80, 5.35, 6.70, z0 + 0.008, z0 + 0.016)
    add_box(bank, "Int_Floors", "carpet_navy", 14.15, 15.45, 6.72, 22.05, z0 + 0.008, z0 + 0.016)
    add_box(bank, "Int_Floors", "carpet_navy", 5.40, 16.00, 22.10, 23.38, z0 + 0.008, z0 + 0.016)

    # Grand Stairwell (2F -> 3F) + COMPLETE 3-sided oak & iron safety balustrade hugging EXACT cutout U=15.95..18.05, V=11.70..15.20!
    st_u0, st_u1, st_v0, st_v1 = 15.95, 18.05, 11.70, 15.20
    add_monolithic_stair(bank, 16.05, 11.15, 1.90, 3.95, z0 + 0.02, Z_FL_3, dir_axis="+V")
    add_box(bank, "Int_WoodTrim", "oak_dark", st_u0 - 0.04, st_u0 + 0.04, st_v0, st_v1 + 0.04, z0 + 0.96, z0 + 1.04)
    add_box(bank, "Int_WoodTrim", "oak_dark", st_u1 - 0.04, st_u1 + 0.04, st_v0, st_v1 + 0.04, z0 + 0.96, z0 + 1.04)
    add_box(bank, "Int_WoodTrim", "oak_dark", st_u0 - 0.04, st_u1 + 0.04, st_v1 - 0.04, st_v1 + 0.04, z0 + 0.96, z0 + 1.04)
    for vy in (11.85, 12.40, 12.95, 13.50, 14.05, 14.60, 15.10):
        add_box(bank, "Int_Hardware", "iron", st_u0 - 0.015, st_u0 + 0.015, vy - 0.014, vy + 0.014, z0 + 0.020, z0 + 0.942)
        add_box(bank, "Int_Hardware", "iron", st_u1 - 0.015, st_u1 + 0.015, vy - 0.014, vy + 0.014, z0 + 0.020, z0 + 0.942)
    for vx in (16.35, 16.80, 17.25, 17.70):
        add_box(bank, "Int_Hardware", "iron", vx - 0.014, vx + 0.014, st_v1 - 0.015, st_v1 + 0.015, z0 + 0.020, z0 + 0.942)
    # SW Rear Stair (2F -> 3F) + guarded enclosure
    add_int_wall(bank, U_SC_W + 0.35, U_SC_E - 0.35, 11.72, 11.86, z0, zc, door_at=4.40, door_w=0.96, door_leaf=True)
    add_monolithic_stair(bank, 5.20, 12.15, 1.55, 3.25, z0 + 0.02, Z_FL_3, dir_axis="+V")
    add_ceiling_fixture(bank, 5.50, 13.80, zc, style="can")

    # South Wing Corridor Walls (V = 5.15 & V = 6.90 w/ doors into BOTH SW Suite AND 2F Bathroom!)
    add_int_wall(bank, U_SW_W + 0.342, 15.60, 5.05, 5.19, z0, zc, door_at=2.60, door_leaf=True)
    add_int_wall(bank, 15.62, U_S_E - 0.38, 5.05, 5.19, z0, zc, door_at=17.60, door_leaf=True)
    add_int_wall(bank, U_SW_W + 0.342, 15.60, 6.86, 7.00, z0, zc, doors=[(2.60, 0.96, 2.14, True), (8.40, 0.96, 2.14, True)])
    for xu in (5.20, 10.20, 15.40):
        add_int_wall(bank, xu - 0.07, xu + 0.07, V_S + 0.342, 5.015, z0, zc)
        add_int_wall(bank, xu - 0.07, xu + 0.07, 7.035, V_S_N - 0.365, z0, zc)
    _furnish_suite(bank, 0.45, 5.10, 0.45, 5.00, z0, zc, bed_side="W", blanket="fab_navy")
    _furnish_suite(bank, 5.30, 10.10, 0.45, 5.00, z0, zc, bed_side="S", blanket="fab_sky")
    _furnish_suite(bank, 10.30, 15.30, 0.45, 5.00, z0, zc, bed_side="S", blanket="fab_gold")
    _furnish_suite(bank, 15.50, U_S_E - 0.40, 0.45, 5.00, z0, zc, bed_side="E", blanket="fab_rose")
    _furnish_suite(bank, 0.45, 5.10, 7.05, 11.60, z0, zc, bed_side="W", blanket="fab_sky")
    # Hero 2F Tiled Sorority Bathroom (U = 5.30..10.10, V = 7.05..11.60 — hollow basins, glossy mirror, 4-wall tile, 2 glass showers, ZERO composite!)
    add_bathroom_suite(bank, 5.30, 10.10, 7.05, 11.60, z0, zc, vanity_side="S", door_u=8.40)

    # Central Spine Corridor Wall (U = 13.95) + Courtyard Suites
    add_int_wall(bank, 13.90, 14.04, 7.00, 21.45, z0, zc, door_at=16.50, door_leaf=True)
    add_int_wall(bank, U_C_W + 0.35, 13.90, 16.40, 16.54, z0, zc)
    _furnish_suite(bank, U_C_W + 0.40, 13.85, 12.10, 16.35, z0, zc, bed_side="W", blanket="fab_navy")
    _furnish_suite(bank, U_C_W + 0.40, 13.85, 16.60, 21.00, z0, zc, bed_side="W", blanket="fab_rose")

    # 2F Entry Gable Reading Nook (U = 18.6..23.1, V = 11.0..15.6) — cleanly separated from Grand Stairwell so ext_02 window is 100% clear!
    add_int_wall(bank, 18.42, 18.56, 11.20, 15.65, z0, zc, door_at=12.40, door_w=1.40, door_leaf=False, wainscot_h=1.05)
    add_int_wall(bank, 18.56, 22.00, 15.65, 15.79, z0, zc, door_at=20.20, door_w=1.80, door_leaf=False, wainscot_h=1.05)
    # Cozy reading bench & side table + lamp inside 2F Entry Gable Alcove (visible cleanly through ext_02 2F gable window!)
    add_box(bank, "Int_Floors", "carpet_sky", 19.20, 22.60, 12.20, 15.10, z0 + 0.008, z0 + 0.016)
    add_tufted_sofa(bank, 20.60, 14.60, z0 + 0.020, yaw_deg=180.0, width=1.85, mat="fab_cream", pillow_mat="fab_gold")
    add_framed_art(bank, 18.58, 14.35, z0 + 1.65, w=1.25, h=0.80, face="E", tex_mat="composite_tex")
    add_ceiling_fixture(bank, 20.80, 13.60, zc, style="drum")

    # COHESIVE 2F STUDY & TV LOUNGE (U = 16.2..22.0, V = 15.8..21.5 — cleanly framed, ZERO floating blue runner strips!)
    add_int_wall(bank, 16.00, 16.14, 15.70, 21.50, z0, zc, door_at=18.60, door_w=2.40, door_leaf=False, wainscot_h=1.05)
    add_int_wall(bank, 16.14, 22.05, 21.48, 21.62, z0, zc, door_at=19.00, door_w=2.20, door_leaf=False, wainscot_h=1.05)
    add_quad(bank, "Int_Rugs", "rug_persian",
             (17.10, 16.40, z0 + 0.010), (21.35, 16.40, z0 + 0.010),
             (21.35, 20.85, z0 + 0.010), (17.10, 20.85, z0 + 0.010), uv=True)
    # Paired cream sofa + navy accent armchair + turned-leg oak coffee table w/ books & tray!
    add_tufted_sofa(bank, 19.40, 17.30, z0 + 0.020, yaw_deg=0.0, width=2.20, mat="fab_cream", pillow_mat="fab_navy")
    add_tufted_sofa(bank, 17.65, 19.35, z0 + 0.020, yaw_deg=-90.0, width=1.18, mat="fab_navy", pillow_mat="fab_gold")
    add_box(bank, "Int_FurnWood", "oak_dark", 18.75, 20.05, 18.45, 19.25, z0 + 0.40, z0 + 0.45)
    for tx in (18.85, 19.95):
        for ty in (18.55, 19.15):
            add_cyl(bank, "Int_FurnWood", "oak_dark", tx, ty, z0 + 0.020, z0 + 0.40, 0.026, 0.032, segs=8)
    add_box(bank, "Int_Books", "book_navy", 19.10, 19.48, 18.72, 18.98, z0 + 0.458, z0 + 0.495)
    add_box(bank, "Int_Books", "book_gold", 19.56, 19.86, 18.76, 18.96, z0 + 0.458, z0 + 0.488)
    # Twin oak end tables flanking sofa w/ warm glowing brass table lamps!
    for eu in (18.02, 20.82):
        add_box(bank, "Int_FurnWood", "oak_dark", eu - 0.24, eu + 0.24, 17.05, 17.55, z0 + 0.56, z0 + 0.60)
        for lx_e in (eu - 0.19, eu + 0.19):
            for ly_e in (17.10, 17.50):
                add_cyl(bank, "Int_FurnWood", "oak_dark", lx_e, ly_e, z0 + 0.020, z0 + 0.56, 0.020, 0.024, segs=8)
        add_cyl(bank, "Int_Hardware", "brass", eu, 17.30, z0 + 0.608, z0 + 0.92, 0.06, 0.02, segs=10)
        add_cyl(bank, "Int_Lighting", "lamp_warm", eu, 17.30, z0 + 0.88, z0 + 1.12, 0.14, 0.09, segs=14)
    # Built-in Oak TV Credenza & Flat-Screen TV on North-East Lounge wall + Stocked Bookcase + Framed AXD Crest!
    add_box(bank, "Int_FurnWood", "oak_dark", 20.20, 21.65, 20.92, 21.40, z0 + 0.020, z0 + 0.64)
    add_box(bank, "Int_Hardware", "iron", 20.38, 21.48, 21.14, 21.20, z0 + 0.72, z0 + 1.44)
    add_box(bank, "Int_Screens", "screen_dark", 20.42, 21.44, 21.12, 21.132, z0 + 0.76, z0 + 1.40)
    add_box(bank, "Int_Hardware", "iron", 20.85, 21.00, 21.12, 21.22, z0 + 0.648, z0 + 0.72)
    add_bookshelf_unit(bank, 16.46, 16.70, z0 + 0.018, yaw_deg=-90.0, width=1.55, height=2.00)
    add_framed_art(bank, 16.16, 20.55, z0 + 1.65, w=0.95, h=1.15, face="E", tex_mat="crest_tex")
    add_ceiling_fixture(bank, 19.30, 18.60, zc, style="chandelier")

    # North Wing 2F Suites (U = 3.5..22.1, V = 21.5..27.3)
    add_int_wall(bank, 4.50, 22.10, 23.62, 23.76, z0, zc, door_at=10.00, door_leaf=True)
    for xu in (9.60, 15.60):
        add_int_wall(bank, xu - 0.07, xu + 0.07, 23.78, V_N - 0.35, z0, zc)
    _furnish_suite(bank, 4.55, 9.50, 23.82, 27.25, z0, zc, bed_side="N", blanket="fab_gold")
    _furnish_suite(bank, 9.70, 15.50, 23.82, 27.25, z0, zc, bed_side="N", blanket="fab_navy")
    _furnish_suite(bank, 15.70, U_NE_E - 0.40, 23.82, 27.25, z0, zc, bed_side="E", blanket="fab_sky")
    for (lu, lv) in ((7.6, 6.0), (13.0, 6.0), (14.8, 12.8), (14.8, 18.6), (14.8, 22.8), (19.0, 22.8)):
        add_ceiling_fixture(bank, lu, lv, zc, style="drum")


def build_floor_3(bank):
    """Floor 3: Full 3rd-story SW & NW residential suites + Sunlit Dormer Attic Dormitory (both sides furnished!) +
    3F Hero Bathroom + 3-sided guarded Grand Stairwell & SW Rear Stairwell landings (ZERO roof clipping!)."""
    z0, zc = Z_FL_3, Z_CEIL_3
    _add_floor_slabs(bank, z0, zc, floor_num=3)

    # Disjoint double-blue 3F corridor runners (SW corridor stops STRICTLY at U=10.18 -> ZERO bleed into Dormitory!)
    add_box(bank, "Int_Floors", "carpet_navy", 5.20, 10.18, 5.35, 6.70, z0 + 0.008, z0 + 0.016)
    add_box(bank, "Int_Floors", "carpet_navy", 14.35, 15.75, 9.50, 22.05, z0 + 0.008, z0 + 0.016)
    add_box(bank, "Int_Floors", "carpet_navy", 5.40, 19.60, 22.35, 23.10, z0 + 0.008, z0 + 0.016)

    # 3-Sided Oak & Iron Guardrail hugging EXACT 3F Grand Stairwell Opening (U = 15.95..18.05, V = 11.70..15.20)
    st_u0, st_u1, st_v0, st_v1 = 15.95, 18.05, 11.70, 15.20
    add_box(bank, "Int_WoodTrim", "oak_dark", st_u0 - 0.04, st_u0 + 0.04, st_v0, st_v1 + 0.04, z0 + 0.96, z0 + 1.04)
    add_box(bank, "Int_WoodTrim", "oak_dark", st_u1 - 0.04, st_u1 + 0.04, st_v0, st_v1 + 0.04, z0 + 0.96, z0 + 1.04)
    add_box(bank, "Int_WoodTrim", "oak_dark", st_u0 - 0.04, st_u1 + 0.04, st_v0 - 0.04, st_v0 + 0.04, z0 + 0.96, z0 + 1.04)
    for vy in (11.85, 12.40, 12.95, 13.50, 14.05, 14.60, 15.10):
        add_box(bank, "Int_Hardware", "iron", st_u0 - 0.015, st_u0 + 0.015, vy - 0.014, vy + 0.014, z0 + 0.014, z0 + 0.96)
        add_box(bank, "Int_Hardware", "iron", st_u1 - 0.015, st_u1 + 0.015, vy - 0.014, vy + 0.014, z0 + 0.014, z0 + 0.96)
    for vx in (16.35, 16.80, 17.25, 17.70):
        add_box(bank, "Int_Hardware", "iron", vx - 0.014, vx + 0.014, st_v0 - 0.015, st_v0 + 0.015, z0 + 0.014, z0 + 0.96)
    # 3F SW Rear Stairwell guardrail + landing
    add_int_wall(bank, U_SC_W + 0.35, U_SC_E - 0.35, 11.72, 11.86, z0, zc, door_at=4.40, door_w=0.96, door_leaf=True)
    add_box(bank, "Int_WoodTrim", "oak_dark", 5.08, 5.18, 12.60, V_SC_N - 0.36, z0 + 0.96, z0 + 1.04)
    add_ceiling_fixture(bank, 5.50, 13.80, zc, style="can")

    # Full-height 3F SW Addition Suites + Hero 3F Bathroom (with real door at U=8.40!)
    add_int_wall(bank, U_SW_W + 0.342, 10.20, 5.05, 5.19, z0, zc, door_at=2.60, door_leaf=True)
    add_int_wall(bank, U_SW_W + 0.342, 10.20, 6.86, 7.00, z0, zc, doors=[(2.60, 0.96, 2.14, True), (8.40, 0.96, 2.14, True)])
    for xu in (5.20, 10.20):
        add_int_wall(bank, xu - 0.07, xu + 0.07, V_S + 0.342, 5.015, z0, zc)
        add_int_wall(bank, xu - 0.07, xu + 0.07, 7.035, V_S_N - 0.365, z0, zc)
    _furnish_suite(bank, 0.45, 5.10, 0.45, 5.00, z0, zc, bed_side="W", blanket="fab_sky")
    _furnish_suite(bank, 5.30, 10.10, 0.45, 5.00, z0, zc, bed_side="S", blanket="fab_rose")
    _furnish_suite(bank, 0.45, 5.10, 7.05, 11.60, z0, zc, bed_side="W", blanket="fab_gold")
    add_bathroom_suite(bank, 5.30, 10.10, 7.05, 11.60, z0, zc, vanity_side="S", door_u=8.40)

    # 3F Sunlit East Dormer Sleeping Dormitory (strictly clear of sloped ceiling, runner & walls; BOTH sides furnished w/ nightstands & lamps!)
    add_box(bank, "Int_Floors", "carpet_navy", 14.30, 16.05, 1.00, 9.48, z0 + 0.008, z0 + 0.016)
    add_box(bank, "Int_WoodTrim", "oak_dark", 10.28, 19.22, V_S + 0.35, V_S + 0.37, z0 + 0.024, z0 + 0.145)
    for bv in (2.40, 5.40, 8.30):
        # West row beds (U = 11.85 -> spans 10.85..12.85, 1.45 m clear of central runner!)
        add_bed_unit(bank, 11.85, bv, z0 + 0.010, yaw_deg=-90.0, blanket="fab_navy")
        # East row beds (U = 17.65 -> spans 16.65..18.65, strictly clear of knee wall at 19.25 & runner at 16.05!)
        add_bed_unit(bank, 17.65, bv, z0 + 0.010, yaw_deg=90.0, blanket="fab_sky")
    # Oak bedside nightstands WITH warm glowing bedside lamps on BOTH West AND East sides!
    for nv in (3.90, 6.85):
        # West nightstand + bedside lamp
        add_box(bank, "Int_FurnWood", "oak_warm", 11.15, 11.68, nv - 0.28, nv + 0.28, z0 + 0.010, z0 + 0.52)
        add_box(bank, "Int_WoodTrim", "oak_dark", 11.12, 11.71, nv - 0.31, nv + 0.31, z0 + 0.528, z0 + 0.56)
        add_cyl(bank, "Int_Hardware", "brass", 11.42, nv, z0 + 0.568, z0 + 0.80, 0.045, 0.018, segs=10)
        add_cyl(bank, "Int_Lighting", "lamp_warm", 11.42, nv, z0 + 0.76, z0 + 0.94, 0.11, 0.07, segs=12)
        # East nightstand + bedside lamp
        add_box(bank, "Int_FurnWood", "oak_warm", 17.85, 18.38, nv - 0.28, nv + 0.28, z0 + 0.010, z0 + 0.52)
        add_box(bank, "Int_WoodTrim", "oak_dark", 17.82, 18.41, nv - 0.31, nv + 0.31, z0 + 0.528, z0 + 0.56)
        add_cyl(bank, "Int_Hardware", "brass", 18.12, nv, z0 + 0.568, z0 + 0.80, 0.045, 0.018, segs=10)
        add_cyl(bank, "Int_Lighting", "lamp_warm", 18.12, nv, z0 + 0.76, z0 + 0.94, 0.11, 0.07, segs=12)
    # Framed Alpha Eta composite on solid South wall pier clear of South 3F windows!
    add_framed_art(bank, 16.35, 0.40, z0 + 1.56, w=1.18, h=0.74, face="N", tex_mat="composite_tex")
    add_ceiling_fixture(bank, 15.18, 3.00, zc, style="drum")
    add_ceiling_fixture(bank, 15.18, 7.40, zc, style="drum")

    # 3F North Wing Dormer & Full-Brick NW Suites (strictly inside 3F North knee walls V = 22.35..26.35!)
    _furnish_suite(bank, 4.20, 9.40, 22.45, 26.25, z0, zc, bed_side="W", blanket="fab_navy")
    _furnish_suite(bank, 10.20, 15.40, 22.45, 26.25, z0, zc, bed_side="N", blanket="fab_gold", two_beds=False)
    _furnish_suite(bank, 16.20, 21.40, 22.45, 26.25, z0, zc, bed_side="E", blanket="fab_sky", two_beds=False)
    for (lu, lv) in ((7.6, 6.0), (14.8, 12.8), (14.8, 18.6), (14.8, 24.4)):
        add_ceiling_fixture(bank, lu, lv, zc, style="drum")


# ==============================================================================
# 10. 100% NATIVE INVISIBLE CYCLES ARCHITECTURAL LIGHTING
# ==============================================================================
def add_native_lights(col, root_obj):
    """Calibrated warm Cycles AREA lights (invisible to camera/glossy/transmission) across every room & floor."""
    specs = [
        # Floor 1 (Z = 3.40)
        ("L_F1_Foyer",       (20.30, 12.60, 3.38), (3.6, 3.6), 280, (1.0, 0.92, 0.78)),
        ("L_F1_Stair",       (17.00, 13.10, 3.38), (2.4, 3.4), 200, (1.0, 0.92, 0.78)),
        ("L_F1_ParlorE",     (17.80, 18.60, 3.36), (4.2, 4.4), 380, (1.0, 0.91, 0.76)),
        ("L_F1_ParlorW",     (12.20, 18.60, 3.36), (3.8, 4.4), 320, (1.0, 0.91, 0.76)),
        ("L_F1_StudyNE",     (19.20, 24.40, 3.36), (4.2, 4.2), 340, (1.0, 0.92, 0.80)),
        ("L_F1_DiningW",     (13.00,  4.80, 3.36), (4.4, 6.0), 420, (1.0, 0.91, 0.76)),
        ("L_F1_DiningE",     (17.20,  4.80, 3.36), (4.4, 6.0), 420, (1.0, 0.91, 0.76)),
        ("L_F1_KitchenS",    ( 4.80,  3.20, 3.40), (6.0, 3.6), 460, (1.0, 0.97, 0.92)),
        ("L_F1_KitchenN",    ( 5.40,  8.40, 3.40), (6.2, 4.2), 480, (1.0, 0.97, 0.92)),
        ("L_F1_ChapterW",    ( 8.60, 24.40, 3.38), (4.4, 4.2), 340, (1.0, 0.91, 0.76)),
        ("L_F1_ChapterE",    (13.00, 24.40, 3.38), (4.2, 4.2), 320, (1.0, 0.91, 0.76)),
        ("L_F1_SWStair",     ( 5.50, 13.80, 3.38), (2.4, 2.8), 180, (1.0, 0.95, 0.88)),
        ("L_F1_NWVest",      ( 1.70, 25.44, 3.28), (1.6, 2.2),  90, (1.0, 0.94, 0.84)),
        # Floor 2 (Z = 6.62)
        ("L_F2_SuiteSW1",    ( 2.80,  2.70, 6.60), (3.2, 3.2), 220, (1.0, 0.93, 0.82)),
        ("L_F2_SuiteS2",     ( 7.70,  2.70, 6.60), (3.4, 3.2), 220, (1.0, 0.93, 0.82)),
        ("L_F2_SuiteS3",     (12.80,  2.70, 6.60), (3.4, 3.2), 220, (1.0, 0.93, 0.82)),
        ("L_F2_SuiteSE4",    (17.90,  2.70, 6.60), (3.4, 3.2), 240, (1.0, 0.93, 0.82)),
        ("L_F2_SuiteSWN",    ( 2.80,  9.30, 6.60), (3.2, 3.2), 220, (1.0, 0.93, 0.82)),
        ("L_F2_Bath2",       ( 7.70,  9.30, 6.62), (3.6, 3.4), 340, (1.0, 0.98, 0.94)),
        ("L_F2_SuiteCW1",    (11.90, 14.20, 6.60), (2.8, 3.0), 210, (1.0, 0.93, 0.82)),
        ("L_F2_SuiteCW2",    (11.90, 18.80, 6.60), (2.8, 3.2), 210, (1.0, 0.93, 0.82)),
        ("L_F2_LoungeE",     (20.30, 18.60, 6.60), (3.4, 4.2), 280, (1.0, 0.92, 0.80)),
        ("L_F2_GableE",      (20.60, 12.80, 6.60), (3.6, 3.8), 260, (1.0, 0.92, 0.80)),
        ("L_F2_SuiteNW",     ( 7.00, 25.50, 6.60), (3.6, 2.8), 220, (1.0, 0.93, 0.82)),
        ("L_F2_SuiteNC",     (12.60, 25.50, 6.60), (3.8, 2.8), 220, (1.0, 0.93, 0.82)),
        ("L_F2_SuiteNE",     (19.00, 25.50, 6.60), (4.0, 2.8), 240, (1.0, 0.93, 0.82)),
        ("L_F2_CorrS",       (11.00,  6.00, 6.60), (8.0, 1.2), 200, (1.0, 0.93, 0.82)),
        ("L_F2_CorrC",       (14.80, 15.60, 6.60), (1.3, 9.0), 220, (1.0, 0.93, 0.82)),
        ("L_F2_SWStair",     ( 5.50, 13.80, 6.60), (2.4, 2.8), 180, (1.0, 0.95, 0.88)),
        # Floor 3 (Z = 9.28 strictly below Z_CEIL_3 = 9.45!)
        ("L_F3_SuiteSW1",    ( 2.80,  2.70, 9.28), (3.2, 3.2), 210, (1.0, 0.93, 0.82)),
        ("L_F3_SuiteS2",     ( 7.70,  2.70, 9.28), (3.4, 3.2), 210, (1.0, 0.93, 0.82)),
        ("L_F3_SuiteSWN",    ( 2.80,  9.30, 9.28), (3.2, 3.2), 210, (1.0, 0.93, 0.82)),
        ("L_F3_Bath3",       ( 7.70,  9.30, 9.28), (3.6, 3.4), 320, (1.0, 0.98, 0.94)),
        ("L_F3_DormS",       (15.20,  3.20, 9.28), (3.6, 3.6), 280, (1.0, 0.93, 0.82)),
        ("L_F3_DormN",       (15.20,  7.40, 9.28), (3.6, 3.4), 260, (1.0, 0.93, 0.82)),
        ("L_F3_CorrC",       (14.80, 15.60, 9.28), (1.4, 8.5), 220, (1.0, 0.93, 0.82)),
        ("L_F3_SuiteNW",     ( 6.80, 24.40, 9.28), (3.8, 2.4), 220, (1.0, 0.93, 0.82)),
        ("L_F3_SuiteNC",     (12.80, 24.40, 9.28), (3.8, 2.4), 220, (1.0, 0.93, 0.82)),
        ("L_F3_SuiteNE",     (18.80, 24.40, 9.28), (3.8, 2.4), 220, (1.0, 0.93, 0.82)),
        ("L_F3_SWStair",     ( 5.50, 13.80, 9.28), (2.4, 2.8), 180, (1.0, 0.95, 0.88)),
    ]
    for name, (lu, lv, lz), (sx, sy), energy, col_rgb in specs:
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = col_rgb
        lo = bpy.data.objects.new(name=name, object_data=ld)
        lo.location = uv_to_world(lu, lv, lz)
        lo.rotation_euler = (0.0, 0.0, THETA_RAD)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        col.objects.link(lo)
        lo.parent = root_obj


# ==============================================================================
# 11. MAIN ENTRY POINT
# ==============================================================================
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = sc
    for old_sc in list(bpy.data.scenes):
        if old_sc != sc:
            bpy.data.scenes.remove(old_sc)

    col = bpy.data.collections.new(COLLECTION_NAME)
    sc.collection.children.link(col)

    root = bpy.data.objects.new(f"AssetRoot_{ASSET_ID}", None)
    root.empty_display_type = "PLAIN_AXES"
    col.objects.link(root)

    packed_imgs = _create_packed_textures()
    mats = build_materials(packed_imgs)
    bank = MeshBank(mats)

    build_exterior(bank)
    build_floor_1(bank)
    build_floor_2(bank)
    build_floor_3(bank)

    mesh_objs = bank.flush(col, root)
    add_native_lights(col, root)

    bpy.ops.file.pack_all()
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    print(f"SAVED {OUT_BLEND}: {len(mesh_objs)} mesh groups, {len(col.all_objects)} total objects in {COLLECTION_NAME}")


if __name__ == "__main__":
    main()
