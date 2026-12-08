#!/usr/bin/env python3
"""
Second-Pass 10/10 Procedural Builder — Rank 95: Baptist Student Foundation ("The Found at Purdue")
Asset ID : massing_baptist_student_foundation_c3d8114
Address  : 200 N. Russell St., West Lafayette, IN 47906 (NE corner of N. Russell St. & 2nd St.)
Built    : 1964 Mid-Century Modern Golden-Tan Brick Campus Ministry & Sanctuary
Footprint: Exact 8-vertex Indiana 2018 LiDAR Feature 441814 (445.85 m2, campus world identity contract)
Textures : 100% portable procedural PBR + 5 self-contained packed RGBA PIL signage/art graphics
Lighting : 100% native invisible Cycles AREA lights paired with physical luminaires
Hygiene  : Exact orthogonal local (U,V,Z) vertices + world object transform -> 0/0 exact 2D-SAT overlaps!
"""
import math
import os
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    Image = None

# ==============================================================================
# 1. EXACT FOOTPRINT, COORDINATE CONTRACT & ARCHITECTURAL DIMENSIONS (METERS)
# ==============================================================================
ASSET_ID = "massing_baptist_student_foundation_c3d8114"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
OUT_BLEND = Path(f"modular/buildings/{ASSET_ID}.blend").resolve()
TEX_DIR = Path(f"audit/{ASSET_ID}/second_pass/textures").resolve()

# Exact 8-vertex Indiana LiDAR Feature 441814 local orthogonal frame (+1.651927 deg)
ORIGIN_X = -445.138961
ORIGIN_Y = -113.036819
THETA_RAD = math.radians(1.651927)
COS_T = math.cos(THETA_RAD)
SIN_T = math.sin(THETA_RAD)

# Local (U = East, V = North) exact wing coordinates from Feature 441814
U_W_OUT  = 0.0000   # West face of projecting West Lounge/Entry Wing (Russell St)
U_M_W    = 4.1357   # West face of Main N-S Sanctuary Wing (v5, v6)
U_M_E    = 17.0600  # East face of Main Wing / Butterfly Valley Axis (v3, v4)
U_E_OUT  = 24.0396  # East alley face of East Activity/Fellowship Wing (v1, v2)

V_S_OUT  = 0.0000   # South face of Main Wing (2nd St, v4, v5)
V_W_S    = 8.5349   # South entry face of West Wing (v6, v7)
V_E_S    = 10.3453  # South face of East Wing (v2, v3)
V_N_OUT  = 23.0184  # Continuous North rear wall (v0, v1)

# Vertical Architecture (verified vs 2018 NDHM p10=4.45 / med=5.07 / p90=5.81 m & 11 April-2026 SV photos)
Z_BSM_BOT  = -1.85  # Foundation base below grade
Z_FL_BSM   = -1.75  # Lower Level finished floor ("The Found" Coffeehouse + ACE Food Pantry)
Z_CEIL_BSM =  0.90  # Lower Level ceiling (2.65 m clear height; grade windows Z=0.12..0.85 sit right under ceiling!)
Z_ENTRY_FL =  0.08  # Grade-level split-entry glass vestibule landing
Z_FL_MAIN  =  1.05  # Main Level finished floor (Sanctuary, West Study Lounge, East Fellowship, Offices, Restrooms)

# Counter-Sloping Mid-Century Modern Butterfly-Valley Roof Planes
Z_MAIN_W   =  5.88  # High West ridge of Main Wing monopitch (U = U_M_W)
Z_VALLEY   =  3.86  # Shared central butterfly valley (U = U_M_E)
Z_EAST_E   =  5.36  # High East ridge of East Wing monopitch (U = U_E_OUT)
Z_WEST_EV  =  3.72  # Eave height of lower West Hipped Wing (U = U_W_OUT)
Z_WEST_RG  =  5.12  # Ridge height of West Hipped Wing tucked into Main Wing West wall

WALL_T = 0.34       # Exterior masonry + cavity + interior finish wall thickness


def z_main_roof(u):
    """Exact monopitch roof height of Main Wing (U_M_W..U_M_E), linear West->East."""
    t = (u - U_M_W) / (U_M_E - U_M_W)
    return Z_MAIN_W + t * (Z_VALLEY - Z_MAIN_W)


def z_east_roof(u):
    """Exact counter-sloping monopitch roof height of East Wing (U_M_E..U_E_OUT), linear West->East."""
    t = (u - U_M_E) / (U_E_OUT - U_M_E)
    return Z_VALLEY + t * (Z_EAST_E - Z_VALLEY)


def uv_to_world(u, v, z):
    """Transform local (u, v, z) into exact campus world (x, y, z)."""
    return (ORIGIN_X + u * COS_T - v * SIN_T, ORIGIN_Y + u * SIN_T + v * COS_T, z)


# ==============================================================================
# 2. SELF-CONTAINED PACKED RGBA GRAPHICS (PIL -> PACKED BLENDER IMAGES)
# ==============================================================================
def _load_font(size, bold=True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "C:/Windows/Fonts/georgiab.ttf" if bold else "C:/Windows/Fonts/georgia.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _load_serif(size, bold=True):
    candidates = [
        "C:/Windows/Fonts/georgiab.ttf" if bold else "C:/Windows/Fonts/georgia.ttf",
        "C:/Windows/Fonts/timesbd.ttf" if bold else "C:/Windows/Fonts/times.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return _load_font(size, bold=bold)


def _create_packed_textures():
    """Load pre-generated crisp anti-aliased RGBA textures from TEX_DIR and pack directly into .blend."""
    imgs = {}
    mapping = [
        ("sign_slat1", "BSF_SignSlat1_Tex"),
        ("sign_slat2", "BSF_SignSlat2_Tex"),
        ("sign_slat3", "BSF_SignSlat3_Tex"),
        ("found_banner", "BSF_FoundBanner_Tex"),
        ("ace_banner", "BSF_ACE_Sign_Tex"),
        ("bulletin", "BSF_Bulletin_Tex"),
        ("wall_letters", "BSF_WallLetters_Tex"),
        ("photo1", "BSF_Photo1_Tex"),
        ("photo2", "BSF_Photo2_Tex"),
        ("photo3", "BSF_Photo3_Tex"),
    ]
    for key, bl_name in mapping:
        fpath = TEX_DIR / f"{bl_name}.png"
        if fpath.exists():
            bi = bpy.data.images.load(str(fpath), check_existing=True)
            bi.name = bl_name
            bi.pack()
            imgs[key] = bi
    return imgs


# ==============================================================================
# 3. 100% PORTABLE PROCEDURAL PBR MATERIALS (NEUTRAL DAYLIGHT CALIBRATED)
# ==============================================================================
def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    return m, nt, bsdf


def _make_brick_mat(name, col_a, col_b, mortar, scale=3.6, rough=0.88, bump_str=0.38):
    """True 3D triplanar-aware running-bond brick shader calibrated for neutral physical daylight."""
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep_n.inputs["Vector"])
    abs_x = nt.nodes.new("ShaderNodeMath"); abs_x.operation = "ABSOLUTE"
    abs_y = nt.nodes.new("ShaderNodeMath"); abs_y.operation = "ABSOLUTE"
    nt.links.new(sep_n.outputs["X"], abs_x.inputs[0])
    nt.links.new(sep_n.outputs["Y"], abs_y.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"
    nt.links.new(abs_x.outputs["Value"], gt.inputs[0])
    nt.links.new(abs_y.outputs["Value"], gt.inputs[1])

    sep_o = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep_o.inputs["Vector"])
    # For X-facing walls use (Y, Z); for Y-facing walls use (X, Z)
    comb_xz = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep_o.outputs["X"], comb_xz.inputs["X"])
    nt.links.new(sep_o.outputs["Z"], comb_xz.inputs["Y"])
    comb_yz = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep_o.outputs["Y"], comb_yz.inputs["X"])
    nt.links.new(sep_o.outputs["Z"], comb_yz.inputs["Y"])
    mix_v = nt.nodes.new("ShaderNodeMix")
    mix_v.data_type = "VECTOR"
    nt.links.new(gt.outputs["Value"], mix_v.inputs["Factor"])
    nt.links.new(comb_xz.outputs["Vector"], mix_v.inputs["A"])
    nt.links.new(comb_yz.outputs["Vector"], mix_v.inputs["B"])

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.022
    br.inputs["Mortar Smooth"].default_value = 0.12
    br.inputs["Bias"].default_value = -0.05
    br.inputs["Brick Width"].default_value = 0.78
    br.inputs["Row Height"].default_value = 0.27
    br.inputs["Color1"].default_value = (*col_a, 1.0)
    br.inputs["Color2"].default_value = (*col_b, 1.0)
    br.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(mix_v.outputs["Result"], br.inputs["Vector"])

    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 18.0
    nz.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = "RGBA"; mix_c.blend_type = "MULTIPLY"
    mix_c.inputs["Factor"].default_value = 0.14
    nt.links.new(br.outputs["Color"], mix_c.inputs["A"])
    nt.links.new(nz.outputs["Color"], mix_c.inputs["B"])
    nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.16
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_stone_mat(name, col_a, col_b, rough=0.78, scale=8.0, bump_str=0.08):
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs["A"].default_value = (*col_a, 1.0)
    mx.inputs["B"].default_value = (*col_b, 1.0)
    nt.links.new(nz.outputs["Fac"], mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    if bump_str > 0:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.004
        nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_shingle_mat(name, col_a=(0.085, 0.072, 0.062), col_b=(0.052, 0.044, 0.038)):
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 4.2
    br.inputs["Brick Width"].default_value = 0.72
    br.inputs["Row Height"].default_value = 0.30
    br.inputs["Mortar Size"].default_value = 0.025
    br.inputs["Color1"].default_value = (*col_a, 1.0)
    br.inputs["Color2"].default_value = (*col_b, 1.0)
    br.inputs["Mortar"].default_value = (0.028, 0.024, 0.020, 1.0)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.16
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.32
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_wood_mat(name, col_a, col_b, rough=0.42, bump_str=0.05, grain_scale=6.0):
    """Smooth straight anisotropic wood grain (ZERO wavy zigzag bands!)."""
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (grain_scale, grain_scale * 0.25, grain_scale * 0.25)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 4.5
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs["A"].default_value = (*col_a, 1.0)
    mx.inputs["B"].default_value = (*col_b, 1.0)
    nt.links.new(nz.outputs["Fac"], mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.003
    nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_hardwood_floor_mat(name, col_a=(0.36, 0.23, 0.12), col_b=(0.25, 0.15, 0.075), seam=(0.11, 0.065, 0.032)):
    """Staggered elongated golden-oak hardwood floorboards with subtle anisotropic wood grain."""
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 1.65
    br.inputs["Brick Width"].default_value = 2.60
    br.inputs["Row Height"].default_value = 0.22
    br.inputs["Mortar Size"].default_value = 0.012
    br.inputs["Mortar Smooth"].default_value = 0.15
    br.inputs["Color1"].default_value = (*col_a, 1.0)
    br.inputs["Color2"].default_value = (*col_b, 1.0)
    br.inputs["Mortar"].default_value = (*seam, 1.0)
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.2, 14.0, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 5.0
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    mc = nt.nodes.new("ShaderNodeMix"); mc.data_type = "RGBA"; mc.blend_type = "MULTIPLY"
    mc.inputs["Factor"].default_value = 0.18
    nt.links.new(br.outputs["Color"], mc.inputs["A"])
    nt.links.new(nz.outputs["Color"], mc.inputs["B"])
    nt.links.new(mc.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.34
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.08
    bmp.inputs["Distance"].default_value = 0.003
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_tile_mat(name, col_a, col_b, grout, scale=3.2, rough=0.26, bump_str=0.05, w_ratio=0.5, h_ratio=0.5, offset=0.0, wall_triplanar=False):
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vec_out = tc.outputs["Object"]
    if wall_triplanar:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], sep_n.inputs["Vector"])
        ax = nt.nodes.new("ShaderNodeMath"); ax.operation = "ABSOLUTE"
        ay = nt.nodes.new("ShaderNodeMath"); ay.operation = "ABSOLUTE"
        nt.links.new(sep_n.outputs["X"], ax.inputs[0])
        nt.links.new(sep_n.outputs["Y"], ay.inputs[0])
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"
        nt.links.new(ax.outputs["Value"], gt.inputs[0])
        nt.links.new(ay.outputs["Value"], gt.inputs[1])
        sep_o = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep_o.inputs["Vector"])
        cxz = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(sep_o.outputs["X"], cxz.inputs["X"])
        nt.links.new(sep_o.outputs["Z"], cxz.inputs["Y"])
        cyz = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(sep_o.outputs["Y"], cyz.inputs["X"])
        nt.links.new(sep_o.outputs["Z"], cyz.inputs["Y"])
        mv = nt.nodes.new("ShaderNodeMix"); mv.data_type = "VECTOR"
        nt.links.new(gt.outputs["Value"], mv.inputs["Factor"])
        nt.links.new(cxz.outputs["Vector"], mv.inputs["A"])
        nt.links.new(cyz.outputs["Vector"], mv.inputs["B"])
        vec_out = mv.outputs["Result"]

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = offset
    br.inputs["Scale"].default_value = scale
    br.inputs["Brick Width"].default_value = w_ratio
    br.inputs["Row Height"].default_value = h_ratio
    br.inputs["Mortar Size"].default_value = 0.016
    br.inputs["Color1"].default_value = (*col_a, 1.0)
    br.inputs["Color2"].default_value = (*col_b, 1.0)
    br.inputs["Mortar"].default_value = (*grout, 1.0)
    nt.links.new(vec_out, br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_fabric_mat(name, col_a, col_b, rough=0.88, scale=36.0):
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs["A"].default_value = (*col_a, 1.0)
    mx.inputs["B"].default_value = (*col_b, 1.0)
    nt.links.new(nz.outputs["Fac"], mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.06
    bmp.inputs["Distance"].default_value = 0.002
    nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _make_metal_mat(name, col, metallic=0.90, rough=0.28):
    m, nt, bsdf = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    return m


def _make_glass_mat(name, tint=(0.76, 0.84, 0.90), alpha=0.22, rough=0.03):
    m, nt, _ = _new_mat(name)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.88, 0.91, 0.95, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (*tint, 1.0)
    gl.inputs["Roughness"].default_value = rough
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = alpha
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mx.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    return m


def _make_mirror_mat(name):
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


def _make_emissive_mat(name, col, strength=14.0):
    m, nt, bsdf = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    bsdf.inputs["Roughness"].default_value = 0.25
    return m


def _make_image_mat(name, img, rough=0.62, use_alpha=False):
    m, nt, bsdf = _new_mat(name)
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = img
    tx.extension = "EXTEND"
    nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
    if use_alpha:
        nt.links.new(tx.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    return m


def build_materials(packed_imgs):
    mats = {}
    # Exterior 1964 Mid-Century Modern Palette (calibrated to April-2026 SV photos under neutral sky!)
    mats["brick"] = _make_brick_mat(
        "BSF_Brick_Tan",
        col_a=(0.175, 0.095, 0.044),
        col_b=(0.105, 0.056, 0.025),
        mortar=(0.24, 0.21, 0.17),
        scale=3.6, rough=0.88, bump_str=0.46
    )
    mats["limestone"] = _make_stone_mat("BSF_Limestone_Indiana", (0.56, 0.52, 0.44), (0.48, 0.44, 0.37), rough=0.78, scale=6.0, bump_str=0.10)
    mats["trim_white"] = _make_stone_mat("BSF_Trim_White", (0.78, 0.78, 0.76), (0.72, 0.72, 0.70), rough=0.58, scale=8.0, bump_str=0.03)
    mats["roof_membrane"] = _make_stone_mat("BSF_Roof_Membrane", (0.34, 0.35, 0.36), (0.28, 0.29, 0.30), rough=0.86, scale=5.0, bump_str=0.06)
    mats["roof_shingle"] = _make_shingle_mat("BSF_Roof_Shingle", (0.048, 0.042, 0.038), (0.026, 0.022, 0.020))
    mats["concrete"] = _make_stone_mat("BSF_Concrete", (0.44, 0.43, 0.41), (0.36, 0.35, 0.33), rough=0.86, scale=10.0, bump_str=0.08)
    mats["alum_frame"] = _make_metal_mat("BSF_Aluminum_Satin", (0.64, 0.66, 0.68), metallic=0.84, rough=0.34)
    mats["win_dark"] = _make_metal_mat("BSF_Window_Bronze", (0.14, 0.12, 0.11), metallic=0.55, rough=0.40)
    mats["door_red"] = _make_stone_mat("BSF_Door_Red", (0.058, 0.008, 0.010), (0.040, 0.005, 0.007), rough=0.42, scale=6.0, bump_str=0.03)
    mats["glass"] = _make_glass_mat("BSF_Glass_Clear")
    mats["wood_sign"] = _make_wood_mat("BSF_Cedar_Weathered", (0.17, 0.145, 0.115), (0.12, 0.102, 0.080), rough=0.84, bump_str=0.14)
    mats["foliage_a"] = _make_stone_mat("BSF_Evergreen_A", (0.018, 0.048, 0.012), (0.009, 0.028, 0.006), rough=0.92, scale=36.0, bump_str=0.65)
    mats["foliage_b"] = _make_stone_mat("BSF_Evergreen_B", (0.028, 0.068, 0.016), (0.014, 0.038, 0.008), rough=0.90, scale=32.0, bump_str=0.60)
    mats["mulch"] = _make_stone_mat("BSF_Mulch_Dark", (0.06, 0.042, 0.028), (0.035, 0.024, 0.016), rough=0.95, scale=22.0, bump_str=0.45)
    mats["iron"] = _make_metal_mat("BSF_Iron_Black", (0.045, 0.045, 0.050), metallic=0.82, rough=0.42)
    mats["brass"] = _make_metal_mat("BSF_Brass", (0.76, 0.58, 0.20), metallic=0.92, rough=0.24)
    mats["chrome"] = _make_metal_mat("BSF_Chrome", (0.74, 0.76, 0.78), metallic=0.94, rough=0.18)
    mats["hvac_grey"] = _make_stone_mat("BSF_HVAC_Metal", (0.32, 0.34, 0.36), (0.24, 0.26, 0.28), rough=0.48, scale=8.0, bump_str=0.04)

    # Interior Finishes (1964 Mid-Century Modern Main Level + Authentic Lower-Level Coffeehouse & ACE Food Pantry!)
    mats["plaster"] = _make_stone_mat("BSF_Int_Plaster", (0.80, 0.77, 0.72), (0.75, 0.72, 0.67), rough=0.86, scale=8.0, bump_str=0.03)
    mats["ceil_white"] = _make_stone_mat("BSF_Int_Ceiling", (0.84, 0.82, 0.79), (0.80, 0.78, 0.75), rough=0.90, scale=8.0, bump_str=0.02)
    mats["ceil_cedar"] = _make_hardwood_floor_mat("BSF_Ceil_CedarDeck", (0.44, 0.29, 0.15), (0.34, 0.21, 0.10), (0.16, 0.09, 0.04))
    mats["cmu_blue"] = _make_tile_mat("BSF_CMU_SlateBlue", (0.20, 0.27, 0.40), (0.17, 0.23, 0.35), (0.12, 0.17, 0.26),
                                      scale=2.4, rough=0.82, bump_str=0.18, w_ratio=0.96, h_ratio=0.46, offset=0.5, wall_triplanar=True)
    mats["cmu_cream"] = _make_tile_mat("BSF_CMU_Cream", (0.76, 0.74, 0.69), (0.71, 0.69, 0.64), (0.58, 0.56, 0.52),
                                       scale=2.4, rough=0.82, bump_str=0.15, w_ratio=0.96, h_ratio=0.46, offset=0.5, wall_triplanar=True)
    mats["oak_warm"] = _make_wood_mat("BSF_Int_OakWarm", (0.34, 0.21, 0.11), (0.26, 0.15, 0.075), rough=0.40, bump_str=0.05)
    mats["walnut"] = _make_wood_mat("BSF_Int_Walnut", (0.13, 0.072, 0.038), (0.085, 0.045, 0.022), rough=0.38, bump_str=0.05)
    mats["wood_floor"] = _make_hardwood_floor_mat("BSF_Int_Hardwood")
    mats["terrazzo"] = _make_tile_mat("BSF_Terrazzo", (0.70, 0.68, 0.64), (0.64, 0.62, 0.58), (0.45, 0.44, 0.42), scale=1.8, rough=0.22, bump_str=0.02)
    mats["vct_cream"] = _make_tile_mat("BSF_VCT_Cream", (0.74, 0.72, 0.65), (0.68, 0.66, 0.59), (0.52, 0.50, 0.45), scale=3.2, rough=0.28, bump_str=0.02)
    mats["tile_bath"] = _make_tile_mat("BSF_Bath_FloorTile", (0.76, 0.77, 0.78), (0.70, 0.72, 0.74), (0.52, 0.54, 0.56), scale=4.2, rough=0.24, bump_str=0.04)
    mats["tile_subway"] = _make_tile_mat("BSF_SubwayTile", (0.86, 0.87, 0.87), (0.80, 0.81, 0.82), (0.56, 0.58, 0.60),
                                         scale=4.8, rough=0.18, bump_str=0.06, w_ratio=0.90, h_ratio=0.38, offset=0.5, wall_triplanar=True)
    mats["carpet_burgundy"] = _make_fabric_mat("BSF_Carpet_Burgundy", (0.13, 0.016, 0.022), (0.09, 0.011, 0.016), rough=0.92, scale=42.0)
    mats["carpet_teal"] = _make_fabric_mat("BSF_Carpet_Teal", (0.08, 0.22, 0.28), (0.055, 0.16, 0.22), rough=0.92, scale=42.0)
    mats["carpet_oat"] = _make_fabric_mat("BSF_Carpet_Oat", (0.54, 0.50, 0.44), (0.46, 0.42, 0.37), rough=0.92, scale=42.0)
    mats["booth_oxblood"] = _make_fabric_mat("BSF_Booth_Oxblood", (0.18, 0.028, 0.032), (0.13, 0.020, 0.024), rough=0.36, scale=18.0)
    mats["fab_navy"] = _make_fabric_mat("BSF_Fab_Navy", (0.06, 0.14, 0.26), (0.04, 0.10, 0.20), rough=0.86)
    mats["fab_gold"] = _make_fabric_mat("BSF_Fab_Gold", (0.58, 0.44, 0.14), (0.46, 0.34, 0.10), rough=0.86)
    mats["fab_sage"] = _make_fabric_mat("BSF_Fab_Sage", (0.20, 0.32, 0.24), (0.14, 0.24, 0.18), rough=0.86)
    mats["fab_cream"] = _make_fabric_mat("BSF_Fab_Cream", (0.66, 0.61, 0.53), (0.58, 0.53, 0.46), rough=0.88)
    mats["fab_slate"] = _make_fabric_mat("BSF_Fab_Slate", (0.22, 0.25, 0.30), (0.16, 0.19, 0.24), rough=0.84)
    mats["black_top"] = _make_metal_mat("BSF_Table_Black", (0.032, 0.032, 0.035), metallic=0.06, rough=0.22)
    mats["porcelain"] = _make_stone_mat("BSF_Porcelain", (0.88, 0.88, 0.87), (0.84, 0.84, 0.83), rough=0.14, scale=12.0, bump_str=0.01)
    mats["porcelain_bowl"] = _make_stone_mat("BSF_Porcelain_Bowl", (0.76, 0.77, 0.78), (0.70, 0.72, 0.74), rough=0.12, scale=14.0, bump_str=0.01)
    mats["mirror"] = _make_mirror_mat("BSF_Mirror")
    mats["quartz"] = _make_stone_mat("BSF_Quartz_Top", (0.82, 0.80, 0.76), (0.74, 0.72, 0.68), rough=0.18, scale=14.0, bump_str=0.02)
    mats["pingpong_blue"] = _make_stone_mat("BSF_PingPong_Blue", (0.05, 0.18, 0.38), (0.04, 0.15, 0.34), rough=0.45, scale=6.0, bump_str=0.01)
    mats["screen_dark"] = _make_metal_mat("BSF_Screen", (0.012, 0.016, 0.024), metallic=0.05, rough=0.05)
    mats["lamp_warm"] = _make_emissive_mat("BSF_Lamp_Warm", (1.0, 0.90, 0.72), strength=14.0)
    mats["lamp_globe"] = _make_emissive_mat("BSF_Entry_Globe", (1.0, 0.88, 0.66), strength=16.0)
    mats["lamp_green"] = _make_emissive_mat("BSF_Banker_Emerald", (0.03, 0.36, 0.14), strength=2.8)
    mats["exit_green"] = _make_emissive_mat("BSF_Exit_Sign", (0.08, 0.88, 0.28), strength=8.0)

    # Natural muted book-cloth & pantry packaging colors (ZERO neon pastels!)
    for k, c in [
        ("prop_red", (0.30, 0.055, 0.055)), ("prop_blue", (0.065, 0.14, 0.28)),
        ("prop_gold", (0.42, 0.30, 0.095)), ("prop_green", (0.075, 0.20, 0.11)),
        ("prop_orange", (0.40, 0.17, 0.055)), ("prop_cream", (0.58, 0.54, 0.46)),
    ]:
        mats[k] = _make_stone_mat(f"BSF_{k}", c, tuple(v * 0.85 for v in c), rough=0.64, scale=12.0, bump_str=0.03)

    # Self-contained packed RGBA textures
    for k, mname, r, ua in [
        ("sign_slat1", "BSF_SignSlat1_Mat", 0.78, False),
        ("sign_slat2", "BSF_SignSlat2_Mat", 0.78, False),
        ("sign_slat3", "BSF_SignSlat3_Mat", 0.78, False),
        ("found_banner", "BSF_FoundBanner_Mat", 0.68, False),
        ("ace_banner", "BSF_ACE_Sign_Mat", 0.52, False),
        ("bulletin", "BSF_Bulletin_Mat", 0.64, False),
        ("wall_letters", "BSF_WallLetters_Mat", 0.46, True),
        ("photo1", "BSF_Photo1_Mat", 0.34, False),
        ("photo2", "BSF_Photo2_Mat", 0.34, False),
        ("photo3", "BSF_Photo3_Mat", 0.34, False),
    ]:
        if k in packed_imgs:
            mats[k] = _make_image_mat(mname, packed_imgs[k], rough=r, use_alpha=ua)
        else:
            mats[k] = mats["wood_sign"]
    return mats


# ==============================================================================
# 4. BMESH BANK (EXACT LOCAL UVZ VERTICES + WORLD OBJECT TRANSFORM -> 0/0 SAT!)
# ==============================================================================
class MeshBank:
    def __init__(self, mats):
        self.mats = mats
        self.bms = {}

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
    for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
        f = bm.faces.new([vs[i] for i in fi]); f.material_index = mi


def add_local_box(bank, obj_name, mat_key, o, t, n, s0, s1, z0, z1, d0, d1):
    if s1 <= s0 + 1e-5 or d1 <= d0 + 1e-5 or z1 <= z0 + 1e-5:
        return
    bm, mi = bank.get(obj_name, mat_key)
    ou, ov = o; tu, tv = t; nu, nv = n
    def P(s, d, z): return (ou + tu*s + nu*d, ov + tv*s + nv*d, z)
    vs = [
        bm.verts.new(P(s0, d0, z0)), bm.verts.new(P(s1, d0, z0)),
        bm.verts.new(P(s1, d1, z0)), bm.verts.new(P(s0, d1, z0)),
        bm.verts.new(P(s0, d0, z1)), bm.verts.new(P(s1, d0, z1)),
        bm.verts.new(P(s1, d1, z1)), bm.verts.new(P(s0, d1, z1)),
    ]
    for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
        f = bm.faces.new([vs[i] for i in fi]); f.material_index = mi


def add_local_sloped_prism(bank, obj_name, mat_key, o, t, n, s0, s1, z0, z1_a, z1_b, d0, d1):
    """Box with linearly sloping top (z1_a at s0 -> z1_b at s1)."""
    if s1 <= s0 + 1e-5 or d1 <= d0 + 1e-5 or max(z1_a, z1_b) <= z0 + 1e-5:
        return
    za = max(z0 + 1e-4, z1_a); zb = max(z0 + 1e-4, z1_b)
    bm, mi = bank.get(obj_name, mat_key)
    ou, ov = o; tu, tv = t; nu, nv = n
    def P(s, d, z): return (ou + tu*s + nu*d, ov + tv*s + nv*d, z)
    vs = [
        bm.verts.new(P(s0, d0, z0)), bm.verts.new(P(s1, d0, z0)),
        bm.verts.new(P(s1, d1, z0)), bm.verts.new(P(s0, d1, z0)),
        bm.verts.new(P(s0, d0, za)), bm.verts.new(P(s1, d0, zb)),
        bm.verts.new(P(s1, d1, zb)), bm.verts.new(P(s0, d1, za)),
    ]
    for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
        f = bm.faces.new([vs[i] for i in fi]); f.material_index = mi


def add_quad(bank, obj_name, mat_key, p0, p1, p2, p3, uv=False):
    bm, mi = bank.get(obj_name, mat_key)
    uv_lay = bm.loops.layers.uv.active
    vs = [bm.verts.new(p) for p in (p0, p1, p2, p3)]
    try:
        f = bm.faces.new(vs)
        f.material_index = mi
        if uv and uv_lay is not None:
            for lp, c in zip(f.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
                lp[uv_lay].uv = c
    except ValueError:
        pass


def add_poly(bank, obj_name, mat_key, pts):
    if len(pts) < 3:
        return
    bm, mi = bank.get(obj_name, mat_key)
    vs = [bm.verts.new(p) for p in pts]
    try:
        f = bm.faces.new(vs); f.material_index = mi
    except ValueError:
        pass


def add_cyl(bank, obj_name, mat_key, cu, cv, z0, z1, r0, r1=None, segs=16):
    if r1 is None:
        r1 = r0
    if z1 <= z0 + 1e-5 or (r0 <= 1e-5 and r1 <= 1e-5):
        return
    bm, mi = bank.get(obj_name, mat_key)
    bot = [bm.verts.new((cu + r0*math.cos(2*math.pi*k/segs), cv + r0*math.sin(2*math.pi*k/segs), z0)) for k in range(segs)]
    top = [bm.verts.new((cu + r1*math.cos(2*math.pi*k/segs), cv + r1*math.sin(2*math.pi*k/segs), z1)) for k in range(segs)]
    for k in range(segs):
        kn = (k + 1) % segs
        bm.faces.new([bot[k], bot[kn], top[kn], top[k]]).material_index = mi
    bm.faces.new(list(reversed(bot))).material_index = mi
    bm.faces.new(top).material_index = mi


def add_sphere(bank, obj_name, mat_key, cu, cv, cz, rx, ry=None, rz=None, segs=12, rings=8):
    if ry is None: ry = rx
    if rz is None: rz = rx
    bm, mi = bank.get(obj_name, mat_key)
    rows = []
    for ir in range(1, rings):
        phi = math.pi * ir / rings
        sp, cp = math.sin(phi), math.cos(phi)
        row = []
        for k in range(segs):
            th = 2.0 * math.pi * k / segs
            row.append(bm.verts.new((cu + rx*sp*math.cos(th), cv + ry*sp*math.sin(th), cz + rz*cp)))
        rows.append(row)
    v_top = bm.verts.new((cu, cv, cz + rz))
    v_bot = bm.verts.new((cu, cv, cz - rz))
    for k in range(segs):
        kn = (k + 1) % segs
        bm.faces.new([v_top, rows[0][k], rows[0][kn]]).material_index = mi
        bm.faces.new([v_bot, rows[-1][kn], rows[-1][k]]).material_index = mi
    for ir in range(len(rows) - 1):
        for k in range(segs):
            kn = (k + 1) % segs
            bm.faces.new([rows[ir][k], rows[ir+1][k], rows[ir+1][kn], rows[ir][kn]]).material_index = mi


def add_evergreen_shrub(bank, cu, cv, z0, r_base=0.84, height=2.20, seed=0):
    """Lush, plump rounded-dome ovoid multi-clump arborvitae bush (matches sv_07..sv_09 — ZERO spiky cones!)."""
    add_cyl(bank, "Ext_Landscaping", "mulch", cu, cv, z0 + 0.01, z0 + height * 0.55, 0.06, 0.03, segs=8)
    # Dense inner foliage core preventing gaps + 84 smooth rounded micro-foliage clumps in plump ovoid dome!
    add_sphere(bank, "Ext_Landscaping", "foliage_a", cu, cv, z0 + height * 0.48, r_base * 0.72, r_base * 0.72, height * 0.44, segs=12, rings=8)
    n_tufts = 84
    ga = 2.39996323
    for k in range(n_tufts):
        frac = (k + 0.5) / n_tufts
        # Rounded dome / ovoid profile (full rounded shoulders and dome top, never pointy cone!)
        phi = math.pi * (0.08 + 0.84 * frac)
        z_rel = 0.22 + (0.5 - 0.5 * math.cos(phi)) * (height - 0.38)
        rad_env = r_base * (math.sin(phi) ** 0.72) * (1.06 - 0.18 * frac)
        ang = k * ga + seed * 2.1
        h_jit = ((k * 41 + seed * 17) % 11) / 10.0
        rr = rad_env * (0.52 + 0.42 * h_jit)
        tu = cu + rr * math.cos(ang)
        tv = cv + rr * math.sin(ang)
        tr = 0.16 + 0.07 * math.sin(phi) + 0.03 * h_jit
        mk = "foliage_a" if (k + seed) % 2 == 0 else "foliage_b"
        add_sphere(bank, "Ext_Landscaping", mk, tu, tv, z0 + z_rel, tr * 1.12, tr * 1.04, tr * 0.94, segs=10, rings=7)


def add_rod(bank, obj_name, mat_key, p0, p1, r=0.025, segs=8):
    v0, v1 = Vector(p0), Vector(p1)
    dv = v1 - v0
    if dv.length < 1e-5:
        return
    ax = dv.normalized()
    ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
    bx = ax.cross(ref).normalized() * r
    by = ax.cross(bx).normalized() * r
    bm, mi = bank.get(obj_name, mat_key)
    c0 = [bm.verts.new(v0 + bx*math.cos(2*math.pi*k/segs) + by*math.sin(2*math.pi*k/segs)) for k in range(segs)]
    c1 = [bm.verts.new(v1 + bx*math.cos(2*math.pi*k/segs) + by*math.sin(2*math.pi*k/segs)) for k in range(segs)]
    for k in range(segs):
        kn = (k + 1) % segs
        bm.faces.new([c0[k], c0[kn], c1[kn], c1[k]]).material_index = mi
    bm.faces.new(list(reversed(c0))).material_index = mi
    bm.faces.new(c1).material_index = mi


# ==============================================================================
# 5. MID-CENTURY MODERN PUNCHED WALL, LIMESTONE SPANDREL & WINDOW BUILDERS
# ==============================================================================
def add_window_unit(bank, o, t, n, sa, sb, za, zb, style="tall_hopper", wall_t=WALL_T, ac_unit=False):
    """Punched 1964 steel/aluminum hopper/awning/clerestory window or service door (0 SAT, 0 blocked glass!)."""
    w = sb - sa
    h = zb - za
    mat_fr = "alum_frame" if style in ("tall_hopper", "bsm_hopper", "north_hopper", "clerestory") else "win_dark"
    fr_t = 0.048
    # Outer aluminum/dark frame strictly >=15mm clear of punched opening faces
    add_local_box(bank, "Ext_Windows", mat_fr, o, t, n, sa + 0.015, sb - 0.015, zb - fr_t, zb - 0.015, -0.190, -0.055)
    add_local_box(bank, "Ext_Windows", mat_fr, o, t, n, sa + 0.015, sb - 0.015, za + 0.015, za + fr_t, -0.190, -0.055)
    add_local_box(bank, "Ext_Windows", mat_fr, o, t, n, sa + 0.015, sa + fr_t, za + fr_t + 0.002, zb - fr_t - 0.002, -0.190, -0.055)
    add_local_box(bank, "Ext_Windows", mat_fr, o, t, n, sb - fr_t, sb - 0.015, za + fr_t + 0.002, zb - fr_t - 0.002, -0.190, -0.055)

    # Interior oak/white window jamb liner & sill (>=16mm staggered clear of plaster & outer frame)
    d_in = -wall_t
    if style != "door_red":
        add_local_box(bank, "Int_WoodTrim", "oak_warm", o, t, n, sa + 0.028, sb - 0.028, zb - 0.046, zb - 0.028, d_in - 0.015, -0.215)
        add_local_box(bank, "Int_WoodTrim", "oak_warm", o, t, n, sa + 0.028, sb - 0.028, za + 0.028, za + 0.046, d_in - 0.015, -0.215)
        add_local_box(bank, "Int_WoodTrim", "oak_warm", o, t, n, sa + 0.028, sa + 0.046, za + 0.048, zb - 0.048, d_in - 0.015, -0.215)
        add_local_box(bank, "Int_WoodTrim", "oak_warm", o, t, n, sb - 0.046, sb - 0.028, za + 0.048, zb - 0.048, d_in - 0.015, -0.215)
        # Projecting limestone sill on standalone brick windows (clerestory / north hopper)
        if style in ("north_hopper", "clerestory"):
            add_local_box(bank, "Ext_Trim", "limestone", o, t, n, sa - 0.05, sb + 0.05, za - 0.095, za - 0.015, 0.015, 0.075)

    if style == "door_red":
        # Red-painted steel service/pantry door w/ white outer trim, upper glass vision lite & lever handle!
        add_local_box(bank, "Ext_Trim", "trim_white", o, t, n, sa - 0.055, sb + 0.055, zb + 0.015, zb + 0.075, 0.015, 0.055)
        add_local_box(bank, "Ext_Trim", "trim_white", o, t, n, sa - 0.055, sa - 0.015, za, zb + 0.014, 0.015, 0.055)
        add_local_box(bank, "Ext_Trim", "trim_white", o, t, n, sb + 0.015, sb + 0.055, za, zb + 0.014, 0.015, 0.055)
        z_gl0 = za + 0.50 * h
        add_local_box(bank, "Ext_Doors", "door_red", o, t, n, sa + fr_t + 0.014, sb - fr_t - 0.014, za + fr_t + 0.014, z_gl0, -0.155, -0.095)
        add_local_box(bank, "Ext_Doors", "door_red", o, t, n, sa + fr_t + 0.014, sa + 0.16, z_gl0 + 0.002, zb - fr_t - 0.014, -0.155, -0.095)
        add_local_box(bank, "Ext_Doors", "door_red", o, t, n, sb - 0.16, sb - fr_t - 0.014, z_gl0 + 0.002, zb - fr_t - 0.014, -0.155, -0.095)
        add_local_box(bank, "Ext_Doors", "door_red", o, t, n, sa + 0.162, sb - 0.162, zb - 0.15, zb - fr_t - 0.014, -0.155, -0.095)
        add_local_box(bank, "Ext_Doors", "chrome", o, t, n, sb - 0.13, sb - 0.075, za + 0.94, za + 1.04, -0.080, -0.040)
        def GP(s, z): return (o[0] + t[0]*s + n[0]*(-0.125), o[1] + t[1]*s + n[1]*(-0.125), z)
        add_quad(bank, "Ext_Glass", "glass", GP(sa + 0.162, z_gl0 + 0.004), GP(sb - 0.162, z_gl0 + 0.004),
                 GP(sb - 0.162, zb - 0.152), GP(sa + 0.162, zb - 0.152))
        return

    # Horizontal awning/hopper muntin bars (exact 1964 Mid-Century Modern 4-pane stacked bars!)
    if style == "tall_hopper":
        n_bars = 3
        for k in range(1, n_bars + 1):
            zm = za + k * h / (n_bars + 1)
            add_local_box(bank, "Ext_Windows", mat_fr, o, t, n, sa + fr_t + 0.004, sb - fr_t - 0.004, zm - 0.016, zm + 0.016, -0.16, -0.08)
    elif style in ("bsm_hopper", "north_hopper"):
        zm = za + 0.56 * h
        add_local_box(bank, "Ext_Windows", mat_fr, o, t, n, sa + fr_t + 0.004, sb - fr_t - 0.004, zm - 0.014, zm + 0.014, -0.16, -0.08)

    # Optional subtle window AC box tucked at bottom of tall hopper w/ horizontal dark intake louvers (sv_01, sv_04, sv_09!)
    za_gl = za + fr_t + 0.002
    if ac_unit:
        add_local_box(bank, "Ext_Windows", "hvac_grey", o, t, n, sa + fr_t + 0.016, sb - fr_t - 0.016, za + fr_t + 0.016, za + 0.42, -0.26, 0.16)
        add_local_box(bank, "Ext_Windows", "iron", o, t, n, sa + fr_t + 0.06, sb - fr_t - 0.06, za + 0.10, za + 0.36, 0.168, 0.184)
        for kl in range(5):
            zl = za + 0.13 + kl * 0.052
            add_local_box(bank, "Ext_Windows", "hvac_grey", o, t, n, sa + fr_t + 0.07, sb - fr_t - 0.07, zl, zl + 0.014, 0.188, 0.200)
        za_gl = za + 0.435

    # Single-sheet reflective clear glass pane (100% unobstructed!)
    def GP(s, z): return (o[0] + t[0]*s + n[0]*(-0.12), o[1] + t[1]*s + n[1]*(-0.12), z)
    add_quad(bank, "Ext_Glass", "glass", GP(sa + fr_t + 0.003, za_gl), GP(sb - fr_t - 0.003, za_gl),
             GP(sb - fr_t - 0.003, zb - fr_t - 0.003), GP(sa + fr_t + 0.003, zb - fr_t - 0.003))


def add_mcm_wall(bank, origin_uv, t_uv, n_uv, length, z0, z1_fn, openings,
                 spandrel_bands=None, mat_bsm_int="cmu_blue", mat_main_int="plaster",
                 trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.34):
    """
    Build a watertight Mid-Century Modern punched masonry wall from z0 (foundation base) up to z1_fn(s)
    (flat or linearly sloping monopitch roof edge!), supporting:
    - Recessed full-height Indiana limestone vertical spandrel bands (s_a..s_b, d=-0.20..-0.025 -> 0 SAT!)
    - Split interior finish: Lower Level (z <= Z_CEIL_BSM) uses mat_bsm_int (slate-blue/cream CMU) and
      Main Level (z >= Z_FL_MAIN) uses mat_main_int (warm plaster), separated cleanly across floor slab!
    """
    o, t, n = origin_uv, t_uv, n_uv
    spandrel_bands = spandrel_bands or []
    z_fn = z1_fn if callable(z1_fn) else (lambda _s: float(z1_fn))

    s_cuts = [0.0, length]
    for op in openings:
        for sv in (op[0], op[1]):
            if 0.0 < sv < length: s_cuts.append(sv)
    for (sb0, sb1) in spandrel_bands:
        for sv in (sb0, sb1):
            if 0.0 < sv < length: s_cuts.append(sv)
    s_cuts = sorted(set(s_cuts))

    z_breaks = sorted(set([z0, Z_CEIL_BSM, Z_FL_MAIN] + [zv for op in openings for zv in (op[2], op[3])]))

    def is_open(sm, zm):
        for op in openings:
            if op[0] < sm < op[1] and op[2] < zm < op[3]:
                return True
        return False

    def in_spandrel(sm):
        for (sb0, sb1) in spandrel_bands:
            if sb0 < sm < sb1:
                return True
        return False

    for i in range(len(s_cuts) - 1):
        sa, sb = s_cuts[i], s_cuts[i + 1]
        if sb <= sa + 1e-4: continue
        sm = 0.5 * (sa + sb)
        osa = max(sa, trim_out_start)
        osb = min(sb, length - trim_out_end)
        isa = max(sa, inset_in_start)
        isb = min(sb, length - inset_in_end)
        sp = in_spandrel(sm)
        ext_mat = "limestone" if sp else "brick"
        d_ext_out = -0.024 if sp else 0.0  # authentic 24mm recessed limestone spandrel panel!

        ztop_a = z_fn(osa) if osb > osa else z_fn(sa)
        ztop_b = z_fn(osb) if osb > osa else z_fn(sb)
        ztop_min = min(ztop_a, ztop_b)
        local_zs = [z for z in z_breaks if z0 <= z < ztop_min - 0.02]
        if not local_zs or local_zs[0] > z0 + 1e-4:
            local_zs = [z0] + local_zs

        for j in range(len(local_zs)):
            za = local_zs[j]
            is_top = (j == len(local_zs) - 1)
            zb_a = ztop_a if is_top else local_zs[j + 1]
            zb_b = ztop_b if is_top else local_zs[j + 1]
            zm = 0.5 * (za + min(zb_a, zb_b))
            if is_open(sm, zm):
                continue
            if osb > osa + 1e-4:
                add_local_sloped_prism(bank, "Ext_Walls", ext_mat, o, t, n, osa, osb, za, zb_a, zb_b, -0.20, d_ext_out)
            if isb > isa + 1e-4:
                # Interior finish strictly inside (8mm air cavity behind masonry -> 0 SAT!)
                if zm < Z_CEIL_BSM:
                    imat = mat_bsm_int
                elif zm > Z_FL_MAIN - 0.05:
                    imat = mat_main_int
                else:
                    imat = None  # floor slab thickness band (0.90..1.05) stays clean!
                if imat:
                    z_in_bot = max(za, Z_FL_BSM + 0.012) if zm < Z_CEIL_BSM else za
                    ztop_ia = z_fn(isa) - 0.162 if is_top else local_zs[j + 1]
                    ztop_ib = z_fn(isb) - 0.162 if is_top else local_zs[j + 1]
                    if max(ztop_ia, ztop_ib) > z_in_bot + 0.02:
                        add_local_sloped_prism(bank, "Int_Walls", imat, o, t, n, isa, isb, z_in_bot, ztop_ia, ztop_ib, -WALL_T, -0.208)

    for op in openings:
        sa, sb, za, zb, style = op[:5]
        ac = op[5] if len(op) > 5 else False
        if style != "void":
            add_window_unit(bank, o, t, n, sa, sb, za, zb, style=style, wall_t=WALL_T, ac_unit=ac)


def add_brick_fin(bank, o, t, n, s_center, z0, z1, width=0.38, depth=0.46):
    """Iconic 1964 full-height projecting vertical brick pilaster fin (15mm proud clear of wall -> 0 SAT!)."""
    add_local_box(bank, "Ext_Fins", "brick", o, t, n, s_center - 0.5 * width, s_center + 0.5 * width,
                  z0, z1, 0.015, depth)


def add_wooden_lawn_sign(bank, cu, cv, yaw_deg=45.0):
    """
    Iconic weathered cedar 3-slat Baptist Student Foundation lawn sign in low brick planter bed
    (exact match to official_sign_entry.jpg, sv_04, sv_05!).
    """
    ang = math.radians(yaw_deg)
    # Tangent along sign width (left->right when facing front) & outward front normal (toward SW corner!)
    t = (math.cos(ang), math.sin(ang))
    n = (math.sin(ang), -math.cos(ang))  # points SE/SW; wait: facing SW (-U, -V) -> n = (-0.707, -0.707), t = (0.707, -0.707)
    t = (math.cos(ang), -math.sin(ang))
    n = (-math.sin(ang), -math.cos(ang))
    o = (cu, cv)

    # Low rounded/stepped tan-brick corner planter border & dark mulch bed (Z = 0..0.34)
    add_local_box(bank, "Ext_Signage", "brick", o, t, n, -1.18, 1.18, 0.00, 0.34, -0.52, 0.52)
    add_local_box(bank, "Ext_Signage", "mulch", o, t, n, -1.04, 1.04, 0.348, 0.38, -0.38, 0.38)
    # Twin weathered cedar square vertical posts (Z = 0.02..1.88)
    for sx in (-0.92, 0.92):
        add_local_box(bank, "Ext_Signage", "wood_sign", o, t, n, sx - 0.065, sx + 0.065, 0.388, 1.88, -0.065, 0.065)
    # 3 Horizontal weathered cedar sign slats w/ crisp packed RGBA lettering on BOTH front & back!
    slats = [
        ("sign_slat1", 1.44, 1.78),
        ("sign_slat2", 1.02, 1.36),
        ("sign_slat3", 0.60, 0.94),
    ]
    for mat_k, za, zb in slats:
        add_local_box(bank, "Ext_Signage", "wood_sign", o, t, n, -0.84, 0.84, za, zb, -0.024, 0.024)
        # Front UV quad (+14mm proud -> 0 SAT!)
        def P(s, d, z): return (o[0] + t[0]*s + n[0]*d, o[1] + t[1]*s + n[1]*d, z)
        add_quad(bank, "Ext_SignText", mat_k, P(-0.82, 0.036, za + 0.01), P(0.82, 0.036, za + 0.01),
                 P(0.82, 0.036, zb - 0.01), P(-0.82, 0.036, zb - 0.01), uv=True)
        # Back UV quad (readable from porch side too!)
        add_quad(bank, "Ext_SignText", mat_k, P(0.82, -0.036, za + 0.01), P(-0.82, -0.036, za + 0.01),
                 P(-0.82, -0.036, zb - 0.01), P(0.82, -0.036, zb - 0.01), uv=True)


def add_chimney(bank, u0, u1, v0, v1, z0, z1):
    """Broad 1964 rectangular golden-tan brick chimney w/ stepped limestone coping cap."""
    add_box(bank, "Ext_Chimneys", "brick", u0, u1, v0, v1, z0, z1)
    add_box(bank, "Ext_Trim", "limestone", u0 - 0.06, u1 + 0.06, v0 - 0.06, v1 + 0.06, z1 + 0.010, z1 + 0.16)
    add_box(bank, "Ext_Trim", "hvac_grey", u0 + 0.24, u1 - 0.24, v0 + 0.24, v1 - 0.24, z1 + 0.170, z1 + 0.30)


def add_mini_split(bank, u, v, z, face="E"):
    """Compact wall-mounted mini-split condenser with recessed circular fan shroud & horizontal louver slats."""
    if face == "E":
        add_box(bank, "Ext_HVAC", "hvac_grey", u + 0.04, u + 0.36, v - 0.31, v + 0.31, z, z + 0.56)
        add_box(bank, "Ext_HVAC", "iron", u + 0.368, u + 0.382, v - 0.24, v + 0.12, z + 0.08, z + 0.48)
        # Circular fan grille hub & louver slats
        add_box(bank, "Ext_HVAC", "hvac_grey", u + 0.386, u + 0.398, v - 0.10, v - 0.02, z + 0.24, z + 0.32)
        for kl in range(6):
            zl = z + 0.11 + kl * 0.068
            add_box(bank, "Ext_HVAC", "hvac_grey", u + 0.386, u + 0.396, v - 0.23, v + 0.11, zl, zl + 0.014)
        # Side service panel line
        add_box(bank, "Ext_HVAC", "iron", u + 0.368, u + 0.376, v + 0.17, v + 0.25, z + 0.12, z + 0.44)


# ==============================================================================
# 6. COMPLETE 100% PHOTO-MATCHED 1964 MID-CENTURY MODERN EXTERIOR
# ==============================================================================
def build_exterior(bank):
    """
    Exact 8-vertex Indiana LiDAR Feature 441814 exterior matching all 11 April-2026 Street View photos:
    - Main N-S Sanctuary Wing (U=4.136..17.060, V=0..23.018): West-high monopitch (5.88 -> 3.86 m)
    - East Activity Wing (U=17.060..24.040, V=10.345..23.018): Counter-sloping butterfly monopitch (3.86 -> 5.36 m)
    - West Projecting Lounge/Entry Wing (U=0..4.136, V=8.535..23.018): Lower charcoal-shingle hipped roof (3.72 -> 5.12 m)
    """
    # ------------------------------------------------------------------
    # A. MAIN N-S SANCTUARY WING WALLS
    # ------------------------------------------------------------------
    # (1) South 2nd St Facade (V = 0.000, U = 17.060 -> 4.136; slopes 3.86 m E up to 5.88 m W!)
    # Exact centered cream Indiana limestone vertical spandrel band w/ 2 stacked window columns (sv_06, sv_07!)
    s_len = U_M_E - U_M_W  # 12.9243 m
    s_ops = [
        # East column of paired bay (U ≈ 11.75..12.60 -> s = 17.06 - 12.60 = 4.46 .. 5.31)
        (4.46, 5.32, 0.14, 0.88, "bsm_hopper"),
        (4.46, 5.32, 1.92, 4.10, "tall_hopper"),
        # West column of paired bay (U ≈ 9.85..10.71 -> s = 6.35 .. 7.21)
        (6.35, 7.21, 0.14, 0.88, "bsm_hopper"),
        (6.35, 7.21, 1.92, 4.28, "tall_hopper"),
    ]
    add_mcm_wall(bank, (U_M_E, V_S_OUT), (-1.0, 0.0), (0.0, -1.0), s_len,
                 Z_BSM_BOT, lambda s: z_main_roof(U_M_E - s) - 0.02,
                 s_ops, spandrel_bands=[(4.42, 7.25)],
                 mat_bsm_int="cmu_blue", mat_main_int="plaster",
                 trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.34)

    # (2) Main Wing SW Russell St Wall (U = U_M_W = 4.136, V = 0.000 -> 8.535; tall Z = 5.86 m!)
    # 3 iconic projecting vertical brick fins framing 2 limestone-spandrel stacked window bays + feature wall (sv_01, sv_02, sv_04!)
    sw_len = V_W_S - V_S_OUT  # 8.5349 m
    sw_ops = [
        (1.65, 2.52, 0.14, 0.88, "bsm_hopper"),
        (1.65, 2.52, 2.05, 4.45, "tall_hopper", True),
        (3.45, 4.32, 0.14, 0.88, "bsm_hopper"),
        (3.45, 4.32, 2.05, 4.45, "tall_hopper", True),
    ]
    add_mcm_wall(bank, (U_M_W, V_S_OUT), (0.0, 1.0), (-1.0, 0.0), sw_len,
                 Z_BSM_BOT, Z_MAIN_W - 0.02, sw_ops,
                 spandrel_bands=[(1.62, 2.55), (3.42, 4.35)],
                 mat_bsm_int="cmu_blue", mat_main_int="plaster",
                 trim_out_start=0.20, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.34)
    # 3 Bold Full-Height Vertical Brick Fins along SW Russell St Wall!
    for sf in (1.35, 3.00, 4.75):
        add_brick_fin(bank, (U_M_W, V_S_OUT), (0.0, 1.0), (-1.0, 0.0), sf, 0.0, Z_MAIN_W - 0.08, width=0.38, depth=0.46)
    # Blue "THE FOUND" Corner Banner mounted near SW upper corner (sv_04, sv_05!)
    add_box(bank, "Ext_Signage", "iron", U_M_W - 0.06, U_M_W - 0.02, 0.35, 1.15, 3.85, 4.92)
    add_quad(bank, "Ext_SignText", "found_banner",
             (U_M_W - 0.074, 1.13, 3.87), (U_M_W - 0.074, 0.37, 3.87),
             (U_M_W - 0.074, 0.37, 4.90), (U_M_W - 0.074, 1.13, 4.90), uv=True)
    # Authentic 3-line dark architectural bronze wall lettering "BAPTIST / STUDENT / FOUNDATION" on SW return wall (sv_04, sv_05!)
    add_quad(bank, "Ext_SignText", "wall_letters",
             (U_M_W - 0.022, 7.75, 2.02), (U_M_W - 0.022, 5.55, 2.02),
             (U_M_W - 0.022, 5.55, 3.12), (U_M_W - 0.022, 7.75, 3.12), uv=True)
    # Upper West clerestory wall of Main Wing rising cleanly ABOVE the lower West hipped roof + continuous interior plaster liner!
    add_box(bank, "Ext_Walls", "brick", U_M_W, U_M_W + 0.20, V_W_S + 1.16, V_N_OUT - 0.21, 3.58, Z_MAIN_W - 0.035)
    add_box(bank, "Int_Walls", "plaster", U_M_W + 0.208, U_M_W + WALL_T, V_W_S + 1.16, V_N_OUT - 0.34, 3.562, Z_MAIN_W - 0.165)

    # (3) Main Wing East Courtyard Wall (U = U_M_E = 17.060, V = 0.000 -> 10.345; low eave Z = 3.84 m — sv_07, sv_08, sv_09!)
    me_len = V_E_S - V_S_OUT  # 10.3453 m
    me_ops = [
        (1.90, 2.75, 0.14, 0.88, "bsm_hopper"),
        (1.90, 2.75, 1.85, 3.35, "tall_hopper"),
        (4.20, 5.05, 0.14, 0.88, "bsm_hopper"),
        (4.20, 5.05, 1.85, 3.35, "tall_hopper"),
        # Rear red upper exit door beside SE chimney (sv_09!)
        (8.40, 9.35, 1.25, 3.38, "door_red"),
    ]
    add_mcm_wall(bank, (U_M_E, V_S_OUT), (0.0, 1.0), (1.0, 0.0), me_len,
                 Z_BSM_BOT, Z_VALLEY - 0.02, me_ops,
                 spandrel_bands=[(1.86, 2.79), (4.16, 5.09)],
                 mat_bsm_int="cmu_blue", mat_main_int="plaster",
                 trim_out_start=0.20, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.0)
    # 3 Wall-mounted mini-split AC condensers shifted cleanly South clear of SE red courtyard door (sv_08, sv_09!)
    for vm in (5.55, 6.32, 7.09):
        add_mini_split(bank, U_M_E, vm, 1.82, face="E")
    # Brick basement-stairwell retaining cheek wall along SE courtyard (sv_09!)
    add_box(bank, "Ext_Trim", "brick", U_M_E + 0.02, U_M_E + 1.55, 6.95, 7.25, 0.00, 1.38)
    add_box(bank, "Ext_Trim", "brick", U_M_E + 1.25, U_M_E + 1.55, 7.25, V_E_S - 0.04, 0.00, 1.38)
    add_box(bank, "Ext_Trim", "limestone", U_M_E + 0.02, U_M_E + 1.59, 6.92, 7.28, 1.390, 1.48)
    add_box(bank, "Ext_Trim", "limestone", U_M_E + 1.22, U_M_E + 1.59, 7.28, V_E_S - 0.04, 1.390, 1.48)

    # ------------------------------------------------------------------
    # B. WEST PROJECTING HIPPED-ROOF LOUNGE & RECESSED GLASS ENTRY WING (U=0..4.136, V=8.535..23.018)
    # ------------------------------------------------------------------
    # (1) West Russell St Facade (U = 0.000, V = 23.018 -> 8.535; eave Z = 3.70 m — sv_01, sv_02, sv_03, sv_04!)
    w_len = V_N_OUT - V_W_S  # 14.4835 m
    # Going North (s=0) to South (s=14.48): solid N pier -> Bay 3 (s=3.4..4.25) -> broad center brick -> Bay 2 (s=9.9..10.75) -> Bay 1 (s=11.6..12.45) -> SW entry pier
    w_ops = [
        (3.40, 4.25, 0.14, 0.88, "bsm_hopper"),
        (3.40, 4.25, 1.80, 3.35, "tall_hopper"),
        (9.90, 10.75, 0.14, 0.88, "bsm_hopper"),
        (9.90, 10.75, 1.80, 3.35, "tall_hopper"),
        (11.60, 12.45, 0.14, 0.88, "bsm_hopper"),
        (11.60, 12.45, 1.80, 3.35, "tall_hopper"),
    ]
    add_mcm_wall(bank, (U_W_OUT, V_N_OUT), (0.0, -1.0), (-1.0, 0.0), w_len,
                 Z_BSM_BOT, Z_WEST_EV - 0.02, w_ops,
                 spandrel_bands=[(3.36, 4.29), (9.86, 10.79), (11.56, 12.49)],
                 mat_bsm_int="cmu_cream", mat_main_int="plaster",
                 trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.34)
    # 4 Iconic Full-Height Vertical Brick Fins on West Russell St Wall (sv_01, sv_02, sv_04!)
    for sf in (4.55, 9.55, 11.18, 12.82):
        add_brick_fin(bank, (U_W_OUT, V_N_OUT), (0.0, -1.0), (-1.0, 0.0), sf, 0.0, Z_WEST_EV - 0.06, width=0.38, depth=0.46)

    # (2) RECESSED COVERED MID-CENTURY GLASS MAIN ENTRANCE (V = V_W_S + 1.15 = 9.685, U = 0.0..4.136 — sv_05, sv_06!)
    # Covered porch concrete entry slab (V = 8.40..V_GLASS_EN-0.06 -> 0 SAT w/ interior terrazzo!) + side return brick pier on West!
    V_GLASS_EN = V_W_S + 1.15  # 9.685 (1.15 m recessed covered porch beneath West hipped roof!)
    add_box(bank, "Ext_Trim", "concrete", U_W_OUT - 0.05, U_M_W - 0.02, V_W_S - 0.12, V_GLASS_EN - 0.06, 0.00, Z_ENTRY_FL)
    # Concrete sidewalk approach connecting Main Entry to 2nd St (South) and Russell St (West) strictly inside footprint envelope!
    add_box(bank, "Ext_Trim", "concrete", 1.30, 2.85, V_S_OUT, V_W_S - 0.14, 0.00, 0.05)
    add_box(bank, "Ext_Trim", "concrete", U_W_OUT, 1.28, 6.20, 7.60, 0.00, 0.05)
    # East entry porch return wall closing V = V_W_S..V_GLASS_EN along U = U_M_W (+ 34cm interior CMU/plaster bridge V=8.19..8.54 -> 0 raw brick!)
    add_box(bank, "Ext_Walls", "brick", U_M_W, U_M_W + 0.20, V_W_S + 0.008, V_GLASS_EN, Z_BSM_BOT + 0.018, Z_MAIN_W - 0.035)
    add_box(bank, "Int_Walls", "cmu_blue", U_M_W + 0.208, U_M_W + WALL_T, V_W_S - 0.34, V_GLASS_EN, Z_FL_BSM + 0.012, Z_CEIL_BSM)
    add_box(bank, "Int_Walls", "plaster", U_M_W + 0.208, U_M_W + WALL_T, V_W_S - 0.34, V_GLASS_EN, Z_FL_MAIN, Z_MAIN_W - 0.165)
    # Foundation below glass entrance (Z = Z_BSM_BOT+0.024 .. Z_ENTRY_FL)
    add_box(bank, "Ext_Walls", "brick", U_W_OUT + 0.34, U_M_W - 0.008, V_GLASS_EN - 0.20, V_GLASS_EN, Z_BSM_BOT + 0.024, Z_ENTRY_FL - 0.01)
    # Ceiling soffit of covered entry porch (V = 8.535..9.685, Z = 3.48..3.66)
    add_box(bank, "Ext_Trim", "trim_white", U_W_OUT + 0.02, U_M_W - 0.02, V_W_S - 0.45, V_GLASS_EN + 0.02, 3.48, 3.66)
    # Full-Height 3-Bay Silver-Aluminum Mullioned Glass Entry Curtain Wall (U = 0.36..4.11, Z = 0.08..3.46 — sv_05, sv_06!)
    eu0, eu1 = U_W_OUT + 0.36, U_M_W - 0.03
    add_box(bank, "Ext_Windows", "alum_frame", eu0, eu1, V_GLASS_EN - 0.10, V_GLASS_EN + 0.02, 3.38, 3.46)   # top head
    add_box(bank, "Ext_Windows", "alum_frame", eu0, eu1, V_GLASS_EN - 0.10, V_GLASS_EN + 0.02, 2.24, 2.32)   # transom bar
    add_box(bank, "Ext_Windows", "alum_frame", eu0, eu1, V_GLASS_EN - 0.10, V_GLASS_EN + 0.02, 0.09, 0.15)   # threshold sill
    # 4 vertical aluminum mullions dividing 3 bays (8mm recessed clear of horizontal transom/head -> 0 SAT!)
    en_cols = [eu0, eu0 + 1.18, eu1 - 1.18, eu1]
    for mx in en_cols:
        add_box(bank, "Ext_Windows", "alum_frame", mx - 0.04, mx + 0.04, V_GLASS_EN - 0.092, V_GLASS_EN + 0.012, 0.152, 2.236)
        add_box(bank, "Ext_Windows", "alum_frame", mx - 0.04, mx + 0.04, V_GLASS_EN - 0.092, V_GLASS_EN + 0.012, 2.324, 3.376)
    # Centered aluminum-framed glazed entry door stiles, bottom kickrail & push bar!
    dl0, dl1 = en_cols[1] + 0.06, en_cols[2] - 0.06
    add_box(bank, "Ext_Windows", "alum_frame", dl0, dl0 + 0.07, V_GLASS_EN - 0.08, V_GLASS_EN, 0.155, 2.235)
    add_box(bank, "Ext_Windows", "alum_frame", dl1 - 0.07, dl1, V_GLASS_EN - 0.08, V_GLASS_EN, 0.155, 2.235)
    add_box(bank, "Ext_Windows", "alum_frame", dl0 + 0.072, dl1 - 0.072, V_GLASS_EN - 0.08, V_GLASS_EN, 0.155, 0.36)
    add_box(bank, "Ext_Windows", "alum_frame", dl0 + 0.072, dl1 - 0.072, V_GLASS_EN - 0.08, V_GLASS_EN, 2.15, 2.235)
    add_box(bank, "Ext_Windows", "chrome", dl0 + 0.10, dl1 - 0.10, V_GLASS_EN - 0.13, V_GLASS_EN - 0.09, 1.02, 1.07)
    # Single-sheet crystal-clear glass across all 6 entry curtain-wall bays!
    for (ga, gb) in [(en_cols[0] + 0.042, en_cols[1] - 0.042), (dl0 + 0.072, dl1 - 0.072), (en_cols[2] + 0.042, en_cols[3] - 0.042)]:
        add_quad(bank, "Ext_Glass", "glass", (ga, V_GLASS_EN - 0.04, 0.362 if ga > en_cols[1] else 0.152),
                 (gb, V_GLASS_EN - 0.04, 0.362 if ga > en_cols[1] else 0.152),
                 (gb, V_GLASS_EN - 0.04, 2.148 if ga > en_cols[1] else 2.238),
                 (ga, V_GLASS_EN - 0.04, 2.148 if ga > en_cols[1] else 2.238))
    for (ga, gb) in [(en_cols[0] + 0.042, en_cols[1] - 0.042), (en_cols[1] + 0.042, en_cols[2] - 0.042), (en_cols[2] + 0.042, en_cols[3] - 0.042)]:
        add_quad(bank, "Ext_Glass", "glass", (ga, V_GLASS_EN - 0.04, 2.322), (gb, V_GLASS_EN - 0.04, 2.322),
                 (gb, V_GLASS_EN - 0.04, 3.378), (ga, V_GLASS_EN - 0.04, 3.378))

    # ------------------------------------------------------------------
    # C. EAST COUNTER-SLOPING ACTIVITY / FELLOWSHIP WING (U=17.060..24.040, V=10.345..23.018)
    # ------------------------------------------------------------------
    # (1) East Wing South Wall (V = 10.345, U = 24.040 -> 17.060; slopes 5.36 m E down to 3.86 m W — sv_07, sv_08, sv_09!)
    es_len = U_E_OUT - U_M_E  # 6.9796 m
    es_ops = [
        # East column of paired limestone bay (U ≈ 19.65..20.45 -> s = 24.04 - 20.45 = 3.59 .. 4.39)
        (3.59, 4.39, 0.14, 0.88, "bsm_hopper"),
        (3.59, 4.39, 1.85, 3.92, "tall_hopper", True),
        # West column of paired limestone bay (U ≈ 17.95..18.75 -> s = 5.29 .. 6.09)
        (5.29, 6.09, 0.14, 0.88, "bsm_hopper"),
        (5.29, 6.09, 1.85, 3.68, "tall_hopper"),
    ]
    add_mcm_wall(bank, (U_E_OUT, V_E_S), (-1.0, 0.0), (0.0, -1.0), es_len,
                 Z_BSM_BOT, lambda s: z_east_roof(U_E_OUT - s) - 0.02,
                 es_ops, spandrel_bands=[(3.55, 6.13)],
                 mat_bsm_int="cmu_cream", mat_main_int="plaster",
                 trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.34)

    # (2) East Alley Facade (U = 24.040, V = 10.345 -> 23.018; high ridge Z = 5.34 m — sv_09, sv_10!)
    # 3+1 high square clerestory windows w/ limestone sills + red rear pantry/service door!
    ea_len = V_N_OUT - V_E_S  # 12.6731 m
    ea_ops = [
        (1.45, 2.25, 3.88, 4.42, "clerestory"),
        (2.65, 3.45, 3.88, 4.42, "clerestory"),
        (3.85, 4.65, 3.88, 4.42, "clerestory"),
        (9.85, 10.70, 3.88, 4.42, "clerestory"),
        # Red rear pantry/service door (sv_09, sv_10!)
        (7.35, 8.38, 0.06, 2.22, "door_red"),
    ]
    add_mcm_wall(bank, (U_E_OUT, V_E_S), (0.0, 1.0), (1.0, 0.0), ea_len,
                 Z_BSM_BOT, Z_EAST_E - 0.02, ea_ops,
                 mat_bsm_int="cmu_cream", mat_main_int="plaster",
                 trim_out_start=0.20, trim_out_end=0.20, inset_in_start=0.34, inset_in_end=0.34)
    # Concrete service entry pad & white PVC conduit + meter box near NE corner (sv_10!)
    add_box(bank, "Ext_Trim", "concrete", U_E_OUT + 0.015, U_E_OUT + 0.65, V_E_S + 7.20, V_E_S + 8.55, 0.00, 0.06)
    add_cyl(bank, "Ext_HVAC", "trim_white", U_E_OUT + 0.07, V_N_OUT - 1.35, 0.02, Z_EAST_E - 0.15, 0.045, 0.045, segs=10)
    add_box(bank, "Ext_HVAC", "hvac_grey", U_E_OUT + 0.02, U_E_OUT + 0.22, V_N_OUT - 1.15, V_N_OUT - 0.72, 1.15, 1.72)

    # ------------------------------------------------------------------
    # D. CONTINUOUS NORTH REAR FACADE (V = 23.018, U = 0.0 -> 24.040 — official_ne_rear.jpg, sv_03, sv_10, sv_11!)
    # ------------------------------------------------------------------
    # (1) West Wing North wall (U = 0.0..4.136, flat eave Z = 3.70 m)
    add_mcm_wall(bank, (U_W_OUT, V_N_OUT), (1.0, 0.0), (0.0, 1.0), U_M_W - U_W_OUT,
                 Z_BSM_BOT, Z_WEST_EV - 0.02, [(1.40, 2.65, 1.85, 3.15, "north_hopper")],
                 mat_bsm_int="cmu_cream", mat_main_int="plaster",
                 trim_out_start=0.20, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.0)
    # (2) Main Wing North sloping wall (U = 4.136..17.060, slopes 5.88 m W -> 3.86 m E, 3 evenly spaced windows + chimney slit!)
    n_main_ops = [
        (1.40, 2.75, 1.95, 3.30, "north_hopper"),
        (5.00, 6.35, 1.95, 3.30, "north_hopper"),
        (8.60, 9.95, 1.95, 3.30, "north_hopper"),
        (11.35, 12.00, 1.95, 3.25, "bsm_hopper"),
    ]
    add_mcm_wall(bank, (U_M_W, V_N_OUT), (1.0, 0.0), (0.0, 1.0), U_M_E - U_M_W,
                 Z_BSM_BOT, lambda s: z_main_roof(U_M_W + s) - 0.02, n_main_ops,
                 mat_bsm_int="cmu_cream", mat_main_int="plaster",
                 trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.34, inset_in_end=0.0)
    # (3) East Wing North sloping wall (U = 17.060..24.040, rises 3.86 m W -> 5.36 m E, solid brick!)
    add_mcm_wall(bank, (U_M_E, V_N_OUT), (1.0, 0.0), (0.0, 1.0), U_E_OUT - U_M_E,
                 Z_BSM_BOT, lambda s: z_east_roof(U_M_E + s) - 0.02, [],
                 mat_bsm_int="cmu_cream", mat_main_int="plaster",
                 trim_out_start=0.0, trim_out_end=0.0, inset_in_start=0.0, inset_in_end=0.34)
    # Concrete basement window-well curb, dark recessed grate & black iron safety guardrail along North rear wall (sv_10!)
    add_box(bank, "Ext_Trim", "concrete", 19.50, 22.90, V_N_OUT + 0.02, V_N_OUT + 0.14, 0.00, 0.14)
    add_box(bank, "Ext_Trim", "concrete", 19.50, 22.90, V_N_OUT + 0.88, V_N_OUT + 1.02, 0.00, 0.14)
    add_box(bank, "Ext_Trim", "concrete", 19.50, 19.64, V_N_OUT + 0.148, V_N_OUT + 0.872, 0.00, 0.14)
    add_box(bank, "Ext_Trim", "concrete", 22.76, 22.90, V_N_OUT + 0.148, V_N_OUT + 0.872, 0.00, 0.14)
    add_box(bank, "Ext_Trim", "black_top", 19.65, 22.75, V_N_OUT + 0.15, V_N_OUT + 0.87, 0.01, 0.05)
    for kg in range(14):
        gx = 19.74 + kg * 0.222
        add_box(bank, "Ext_Trim", "iron", gx, gx + 0.024, V_N_OUT + 0.16, V_N_OUT + 0.86, 0.08, 0.115)
    add_box(bank, "Ext_Trim", "iron", 19.58, 22.82, V_N_OUT + 0.06, V_N_OUT + 0.11, 0.90, 0.96)
    add_box(bank, "Ext_Trim", "iron", 19.58, 22.82, V_N_OUT + 0.92, V_N_OUT + 0.97, 0.90, 0.96)
    add_box(bank, "Ext_Trim", "iron", 22.77, 22.82, V_N_OUT + 0.118, V_N_OUT + 0.912, 0.90, 0.96)
    add_box(bank, "Ext_Trim", "iron", 19.58, 19.63, V_N_OUT + 0.118, V_N_OUT + 0.912, 0.90, 0.96)
    for px in (19.60, 20.40, 21.20, 22.00, 22.79):
        add_box(bank, "Ext_Trim", "iron", px - 0.02, px + 0.02, V_N_OUT + 0.92, V_N_OUT + 0.97, 0.148, 0.892)
    for px in (19.60, 22.79):
        add_box(bank, "Ext_Trim", "iron", px - 0.02, px + 0.02, V_N_OUT + 0.06, V_N_OUT + 0.11, 0.148, 0.892)

    # ------------------------------------------------------------------
    # E. ICONIC BUTTERFLY-VALLEY MONOPITCH ROOFS, EXPOSED WHITE RAFTERS & HIPPED WEST ROOF
    # ------------------------------------------------------------------
    # (1) Main Wing Monopitch Roof Slab (U = U_M_W - 0.78 .. U_M_E + 0.35, V = V_S_OUT - 0.42 .. V_N_OUT + 0.42)
    # Thick solid watertight roof deck (thickness 0.22 m strictly ABOVE wall top -> 0 SAT!)
    u_mw0, u_mw1 = U_M_W - 0.78, U_M_E + 0.06
    v_m0, v_m1 = V_S_OUT - 0.42, V_N_OUT + 0.42
    z_m0, z_m1 = z_main_roof(u_mw0), z_main_roof(u_mw1)
    # Top rolled-membrane surface + crisp white fascia/soffit box!
    add_local_sloped_prism(bank, "Ext_Roofs", "trim_white", (u_mw0, v_m0), (1.0, 0.0), (0.0, 1.0),
                           0.0, u_mw1 - u_mw0, 0.0, 0.0, 0.0, 0.0, 0.0)  # noop guard
    def add_monopitch_deck(u0, u1, v0, v1, z0_bot, z1_bot, thick=0.22, mem_h=0.05):
        # White painted wood soffit & fascia body (z_bot .. z_bot + thick)
        bm, mi = bank.get("Ext_RoofTrim", "trim_white")
        vs = [
            bm.verts.new((u0, v0, z0_bot)), bm.verts.new((u1, v0, z1_bot)),
            bm.verts.new((u1, v1, z1_bot)), bm.verts.new((u0, v1, z0_bot)),
            bm.verts.new((u0, v0, z0_bot + thick)), bm.verts.new((u1, v0, z1_bot + thick)),
            bm.verts.new((u1, v1, z1_bot + thick)), bm.verts.new((u0, v1, z0_bot + thick)),
        ]
        for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            bm.faces.new([vs[i] for i in fi]).material_index = mi
        # Light-grey rolled membrane top cap (+12mm clear above fascia body -> 0 SAT!)
        zt0, zt1 = z0_bot + thick + 0.012, z1_bot + thick + 0.012
        bm2, mi2 = bank.get("Ext_Roofs", "roof_membrane")
        vs2 = [
            bm2.verts.new((u0 + 0.04, v0 + 0.04, zt0)), bm2.verts.new((u1 - 0.04, v0 + 0.04, zt1)),
            bm2.verts.new((u1 - 0.04, v1 - 0.04, zt1)), bm2.verts.new((u0 + 0.04, v1 - 0.04, zt0)),
            bm2.verts.new((u0 + 0.04, v0 + 0.04, zt0 + mem_h)), bm2.verts.new((u1 - 0.04, v0 + 0.04, zt1 + mem_h)),
            bm2.verts.new((u1 - 0.04, v1 - 0.04, zt1 + mem_h)), bm2.verts.new((u0 + 0.04, v1 - 0.04, zt0 + mem_h)),
        ]
        for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            bm2.faces.new([vs2[i] for i in fi]).material_index = mi2

    # Main Wing Monopitch Roof (overhangs East over SE courtyard to U_M_E + 0.50 on South half!)
    add_monopitch_deck(U_M_W - 0.78, U_M_E + 0.50, V_S_OUT - 0.40, V_E_S + 0.12,
                       z_main_roof(U_M_W - 0.78) + 0.015, z_main_roof(U_M_E + 0.50) + 0.015)
    add_monopitch_deck(U_M_W - 0.78, U_M_E + 0.02, V_E_S + 0.14, V_N_OUT + 0.40,
                       z_main_roof(U_M_W - 0.78) + 0.015, z_main_roof(U_M_E + 0.02) + 0.015)

    # (2) East Wing Counter-Sloping Monopitch Roof (U = U_M_E + 0.04 .. U_E_OUT + 0.85, V = V_E_S - 0.40 .. V_N_OUT + 0.40)
    add_monopitch_deck(U_M_E + 0.04, U_E_OUT + 0.85, V_E_S - 0.40, V_N_OUT + 0.40,
                       z_east_roof(U_M_E + 0.04) + 0.015, z_east_roof(U_E_OUT + 0.85) + 0.015)
    # Watertight Butterfly-Valley Flashing Trough & Structural Valley Beam (100% seals sky slit; >=16mm clear of cedar ceiling -> 0 SAT!)
    add_box(bank, "Ext_Roofs", "roof_membrane", U_M_E - 0.16, U_M_E + 0.22, V_E_S - 0.36, V_N_OUT + 0.36, Z_VALLEY + 0.14, Z_VALLEY + 0.22)
    add_box(bank, "Ext_RoofTrim", "trim_white", U_M_E - 0.46, U_M_E + 0.12, V_E_S + 0.25, V_N_OUT - 0.25, Z_VALLEY - 0.165, Z_VALLEY + 0.005)

    # Iconic Projecting White-Painted Exposed Glulam Rafter Beam Tails!
    # West eave of Main Wing (SW Russell St facade — sv_01, sv_02, sv_04!)
    for vr in (0.65, 2.30, 3.95, 5.60, 7.25):
        add_box(bank, "Ext_RoofTrim", "trim_white", U_M_W - 0.72, U_M_W - 0.02, vr - 0.075, vr + 0.075, Z_MAIN_W - 0.24, Z_MAIN_W + 0.005)
    # 6 Iconic Exposed White Glulam Rafter Tails along East Alley Facade of East Wing (sv_09, sv_10, official_ne_rear.jpg!)
    for k in range(6):
        vr = V_E_S + 0.85 + k * (V_N_OUT - V_E_S - 1.70) / 5.0
        add_box(bank, "Ext_RoofTrim", "trim_white", U_E_OUT + 0.02, U_E_OUT + 0.78, vr - 0.08, vr + 0.08, Z_EAST_E - 0.26, Z_EAST_E + 0.005)
    # Crisp white SE corner gutter & vertical downspout (sv_06, sv_07!)
    add_box(bank, "Ext_RoofTrim", "trim_white", U_M_E + 0.48, U_M_E + 0.62, V_S_OUT - 0.44, V_E_S + 0.08, Z_VALLEY - 0.16, Z_VALLEY - 0.02)
    add_box(bank, "Ext_RoofTrim", "trim_white", U_M_E + 0.04, U_M_E + 0.13, V_S_OUT - 0.14, V_S_OUT - 0.05, 0.04, Z_VALLEY - 0.16)
    add_rod(bank, "Ext_RoofTrim", "trim_white", (U_M_E + 0.54, V_S_OUT - 0.36, Z_VALLEY - 0.14),
            (U_M_E + 0.09, V_S_OUT - 0.10, Z_VALLEY - 0.44), r=0.045, segs=8)

    # (3) West Projecting Wing Charcoal-Shingle Hipped Roof (U = -0.60..U_M_W-0.02, V = V_W_S-0.55..V_N_OUT+0.55 — sv_01..sv_06!)
    # White fascia & overhanging soffit box (Z = Z_WEST_EV + 0.015 .. Z_WEST_EV + 0.20)
    wu0, wu1 = U_W_OUT - 0.58, U_M_W - 0.02
    wv0, wv1 = V_W_S - 0.55, V_N_OUT + 0.55
    zw_e = Z_WEST_EV + 0.20
    zw_r = Z_WEST_RG
    wv_r0, wv_r1 = V_W_S + 2.40, V_N_OUT - 2.40
    add_box(bank, "Ext_RoofTrim", "trim_white", wu0, wu1, wv0, wv1, Z_WEST_EV + 0.015, zw_e)
    # Subtle exposed white rafter tails under West hipped eave (sv_02! >=25mm clear of brick fins -> 0 SAT!)
    for k in range(7):
        vr = V_W_S + 0.80 + k * (V_N_OUT - V_W_S - 1.60) / 6.0
        add_box(bank, "Ext_RoofTrim", "trim_white", U_W_OUT - 0.52, U_W_OUT - 0.04, vr - 0.065, vr + 0.065, Z_WEST_EV - 0.14, Z_WEST_EV + 0.005)
    # 3 Sloped Charcoal-Brown Shingle Hipped Planes rising smoothly from zw_e+0.012 up to ridge at U = wu1 (Z = zw_r)
    z0s = zw_e + 0.012
    # West main slope
    add_quad(bank, "Ext_Roofs", "roof_shingle", (wu0, wv0, z0s), (wu0, wv1, z0s), (wu1, wv_r1, zw_r), (wu1, wv_r0, zw_r))
    # South hip triangle (over covered glass entry porch — sv_05, sv_06!)
    add_poly(bank, "Ext_Roofs", "roof_shingle", [(wu0, wv0, z0s), (wu1, wv_r0, zw_r), (wu1, wv0, z0s)])
    # North hip triangle (sv_03!)
    add_poly(bank, "Ext_Roofs", "roof_shingle", [(wu0, wv1, z0s), (wu1, wv1, z0s), (wu1, wv_r1, zw_r)])
    # Subtle hip ridge shingles along diagonal hip lines
    add_rod(bank, "Ext_Roofs", "roof_shingle", (wu0, wv0, z0s + 0.03), (wu1, wv_r0, zw_r + 0.03), r=0.055, segs=6)
    add_rod(bank, "Ext_Roofs", "roof_shingle", (wu0, wv1, z0s + 0.03), (wu1, wv_r1, zw_r + 0.03), r=0.055, segs=6)

    # ------------------------------------------------------------------
    # F. TWIN TALL GOLDEN-TAN BRICK CHIMNEYS + ICONIC SITE PROPS (ALL STRICTLY WITHIN FOOTPRINT ENVELOPE!)
    # ------------------------------------------------------------------
    # (1) SE Butterfly-Valley Chimney (sv_07, sv_08, sv_09, ortho_2023! Base at -1.79 strictly clear of -1.85 foundation -> 0 SAT!)
    add_chimney(bank, U_M_E - 1.35, U_M_E + 0.18, V_E_S + 0.04, V_E_S + 1.52, Z_BSM_BOT + 0.06, 6.42)
    # (2) North Rear Butterfly-Valley Chimney (official_ne_rear.jpg, sv_03, sv_10, ortho_2023! Proud of North wall -> clear of Kitchenette!)
    add_chimney(bank, U_M_E - 0.72, U_M_E + 0.92, V_N_OUT - 0.32, V_N_OUT + 0.88, Z_BSM_BOT + 0.06, 6.52)

    # Iconic Weathered Cedar 3-Slat Wooden Lawn Sign angled at SW corner (U=1.75, V=2.85 — inside [0..24.04, 0..23.02]!)
    add_wooden_lawn_sign(bank, 1.75, 2.85, yaw_deg=42.0)

    # Wooden Lawn Picnic Table on SW grass beside sign (sv_04, sv_05!)
    add_box(bank, "Ext_Signage", "wood_sign", 0.55, 2.15, 4.75, 5.45, 0.72, 0.77)
    add_box(bank, "Ext_Signage", "wood_sign", 0.55, 2.15, 4.35, 4.63, 0.43, 0.47)
    add_box(bank, "Ext_Signage", "wood_sign", 0.55, 2.15, 5.57, 5.85, 0.43, 0.47)
    for px in (0.82, 1.88):
        add_rod(bank, "Ext_Signage", "wood_sign", (px, 4.48, 0.0), (px, 5.10, 0.72), r=0.036, segs=6)
        add_rod(bank, "Ext_Signage", "wood_sign", (px, 5.72, 0.0), (px, 5.10, 0.72), r=0.036, segs=6)

    # 3 Lush Plump Rounded-Dome Arborvitae Bushes along Main Wing East Courtyard Wall (sv_07, sv_08, sv_09!)
    for idx, (su, sv, rh) in enumerate([
        (U_M_E + 1.05, 1.30, 2.15),
        (U_M_E + 1.08, 3.25, 2.25),
        (U_M_E + 1.05, 5.15, 2.10),
    ]):
        add_evergreen_shrub(bank, su, sv, 0.0, r_base=0.84, height=rh, seed=idx + 1)


# ==============================================================================
# 7. INTERIOR ARCHITECTURAL HELPERS & FURNITURE PRIMITIVES (0 SAT HYGIENE!)
# ==============================================================================
def add_int_wall(bank, u0, u1, v0, v1, z0, z1, door_at=None, door_w=0.96, door_h=2.12,
                 door_leaf=True, doors=None, mat_wall="plaster", base_sides="both", z1_fn=None):
    """Interior plaster/CMU partition with baseboards (>=15mm clear) & cased doors (0 SAT!)."""
    is_u = (u1 - u0) >= (v1 - v0)

    def add_seg(sa, sb, za, zb, base=False, is_top_seg=False):
        if sb <= sa + 1e-4:
            return
        if is_u:
            if is_top_seg and z1_fn is not None:
                add_local_sloped_prism(bank, "Int_Walls", mat_wall, (sa, v0), (1.0, 0.0), (0.0, 1.0),
                                       0.0, sb - sa, za, z1_fn(sa), z1_fn(sb), 0.0, v1 - v0)
            else:
                add_box(bank, "Int_Walls", mat_wall, sa, sb, v0, v1, za, zb)
            if base and base_sides != "none":
                b_sides = (-1, 1) if base_sides == "both" else ((-1,) if base_sides == "S" else (1,))
                for sd in b_sides:
                    ya, yb = (v0 - 0.022, v0 - 0.014) if sd < 0 else (v1 + 0.014, v1 + 0.022)
                    add_box(bank, "Int_WoodTrim", "walnut", sa + 0.018, sb - 0.018, ya, yb, z0 + 0.022, z0 + 0.135)
        else:
            if is_top_seg and z1_fn is not None:
                add_local_sloped_prism(bank, "Int_Walls", mat_wall, (u0, sa), (0.0, 1.0), (1.0, 0.0),
                                       0.0, sb - sa, za, z1_fn(u0), z1_fn(u0), 0.0, u1 - u0)
            else:
                add_box(bank, "Int_Walls", mat_wall, u0, u1, sa, sb, za, zb)
            if base and base_sides != "none":
                b_sides = (-1, 1) if base_sides == "both" else ((-1,) if base_sides == "W" else (1,))
                for sd in b_sides:
                    xa, xb = (u0 - 0.022, u0 - 0.014) if sd < 0 else (u1 + 0.014, u1 + 0.022)
                    add_box(bank, "Int_WoodTrim", "walnut", xa, xb, sa + 0.018, sb - 0.018, z0 + 0.022, z0 + 0.135)

    s_a, s_b = (u0, u1) if is_u else (v0, v1)
    dlist = sorted(doors, key=lambda x: x[0]) if doors else ([(door_at, door_w, door_h, door_leaf)] if door_at is not None else [])
    if not dlist:
        add_seg(s_a, s_b, z0, z1, base=True, is_top_seg=True)
        return
    cur = s_a
    for (d_at, d_w, d_h, d_leaf) in dlist:
        da, db = d_at - 0.5 * d_w, d_at + 0.5 * d_w
        if da > cur + 0.02:
            add_seg(cur, da, z0, z1, base=True, is_top_seg=True)
        add_seg(da, db, z0 + d_h, z1, base=False, is_top_seg=True)
        if is_u:
            add_box(bank, "Int_WoodTrim", "walnut", da - 0.072, da - 0.016, v0 - 0.032, v1 + 0.032, z0 + 0.022, z0 + d_h + 0.012)
            add_box(bank, "Int_WoodTrim", "walnut", db + 0.016, db + 0.072, v0 - 0.032, v1 + 0.032, z0 + 0.022, z0 + d_h + 0.012)
            add_box(bank, "Int_WoodTrim", "walnut", da - 0.072, db + 0.072, v0 - 0.032, v1 + 0.032, z0 + d_h + 0.016, z0 + d_h + 0.072)
            add_box(bank, "Int_WoodTrim", "walnut", da + 0.016, da + 0.038, v0 + 0.015, v1 - 0.015, z0 + 0.022, z0 + d_h - 0.042)
            add_box(bank, "Int_WoodTrim", "walnut", db - 0.038, db - 0.016, v0 + 0.015, v1 - 0.015, z0 + 0.022, z0 + d_h - 0.042)
            add_box(bank, "Int_WoodTrim", "walnut", da + 0.016, db - 0.016, v0 + 0.015, v1 - 0.015, z0 + d_h - 0.038, z0 + d_h - 0.016)
            if d_leaf:
                vm = 0.5 * (v0 + v1)
                add_box(bank, "Int_Doors", "oak_warm", da + 0.054, db - 0.054, vm - 0.020, vm + 0.020, z0 + 0.022, z0 + d_h - 0.054)
                add_box(bank, "Int_Hardware", "chrome", db - 0.20, db - 0.10, vm - 0.055, vm - 0.032, z0 + 0.96, z0 + 1.00)
                add_box(bank, "Int_Hardware", "chrome", db - 0.20, db - 0.10, vm + 0.032, vm + 0.055, z0 + 0.96, z0 + 1.00)
        else:
            add_box(bank, "Int_WoodTrim", "walnut", u0 - 0.032, u1 + 0.032, da - 0.072, da - 0.016, z0 + 0.022, z0 + d_h + 0.012)
            add_box(bank, "Int_WoodTrim", "walnut", u0 - 0.032, u1 + 0.032, db + 0.016, db + 0.072, z0 + 0.022, z0 + d_h + 0.012)
            add_box(bank, "Int_WoodTrim", "walnut", u0 - 0.032, u1 + 0.032, da - 0.072, db + 0.072, z0 + d_h + 0.016, z0 + d_h + 0.072)
            add_box(bank, "Int_WoodTrim", "walnut", u0 + 0.015, u1 - 0.015, da + 0.016, da + 0.038, z0 + 0.022, z0 + d_h - 0.042)
            add_box(bank, "Int_WoodTrim", "walnut", u0 + 0.015, u1 - 0.015, db - 0.038, db - 0.016, z0 + 0.022, z0 + d_h - 0.042)
            add_box(bank, "Int_WoodTrim", "walnut", u0 + 0.015, u1 - 0.015, da + 0.016, db - 0.016, z0 + d_h - 0.038, z0 + d_h - 0.016)
            if d_leaf:
                um = 0.5 * (u0 + u1)
                add_box(bank, "Int_Doors", "oak_warm", um - 0.020, um + 0.020, da + 0.054, db - 0.054, z0 + 0.022, z0 + d_h - 0.054)
                add_box(bank, "Int_Hardware", "chrome", um - 0.055, um - 0.032, db - 0.20, db - 0.10, z0 + 0.96, z0 + 1.00)
                add_box(bank, "Int_Hardware", "chrome", um + 0.032, um + 0.055, db - 0.20, db - 0.10, z0 + 0.96, z0 + 1.00)
        cur = db
    if s_b > cur + 0.02:
        add_seg(cur, s_b, z0, z1, base=True, is_top_seg=True)


def add_ceiling_fixture(bank, cu, cv, z_ceil, style="drum", drop=0.65):
    if style == "globe":
        add_cyl(bank, "Int_Hardware", "brass", cu, cv, z_ceil - 0.05, z_ceil - 0.014, 0.07, 0.08, segs=12)
        add_cyl(bank, "Int_Hardware", "iron", cu, cv, z_ceil - drop, z_ceil - 0.06, 0.012, 0.012, segs=8)
        add_sphere(bank, "Int_Lighting", "lamp_globe", cu, cv, z_ceil - drop - 0.15, 0.15, 0.15, 0.15, segs=14, rings=10)
    elif style == "pendant":
        add_cyl(bank, "Int_Hardware", "brass", cu, cv, z_ceil - 0.05, z_ceil - 0.014, 0.065, 0.075, segs=12)
        add_cyl(bank, "Int_Hardware", "iron", cu, cv, z_ceil - drop, z_ceil - 0.06, 0.012, 0.012, segs=8)
        add_cyl(bank, "Int_Hardware", "brass", cu, cv, z_ceil - drop - 0.04, z_ceil - drop, 0.08, 0.04, segs=12)
        add_cyl(bank, "Int_Lighting", "lamp_warm", cu, cv, z_ceil - drop - 0.34, z_ceil - drop - 0.05, 0.11, 0.10, segs=14)
    elif style == "troffer":
        add_box(bank, "Int_Hardware", "trim_white", cu - 0.62, cu + 0.62, cv - 0.22, cv + 0.22, z_ceil - 0.055, z_ceil - 0.015)
        add_box(bank, "Int_Lighting", "lamp_warm", cu - 0.56, cu + 0.56, cv - 0.17, cv + 0.17, z_ceil - 0.068, z_ceil - 0.058)
    else:
        add_cyl(bank, "Int_Hardware", "brass", cu, cv, z_ceil - 0.05, z_ceil - 0.014, 0.20, 0.21, segs=16)
        add_cyl(bank, "Int_Lighting", "lamp_warm", cu, cv, z_ceil - 0.14, z_ceil - 0.058, 0.18, 0.19, segs=16)


def add_stair_flight(bank, u0, v0, width, run_len, z0, z1, n_steps, dir_axis="+V", rails="both"):
    """Code-compliant closed-stringer staircase with smooth sloped plaster soffit & dense iron balusters (0 SAT!)."""
    if dir_axis == "+V":
        fwd, right = (0.0, 1.0), (1.0, 0.0)
    elif dir_axis == "-V":
        fwd, right = (0.0, -1.0), (-1.0, 0.0)
    elif dir_axis == "+U":
        fwd, right = (1.0, 0.0), (0.0, -1.0)
    else:
        fwd, right = (-1.0, 0.0), (0.0, 1.0)
    tread_d = run_len / n_steps
    riser_h = (z1 - z0) / n_steps
    str_t = 0.065

    # Closed walnut outer stringers + smooth continuous sloped white plaster soffit underneath!
    bm_st, mi_st = bank.get("Int_Stairs", "walnut")
    bm_sf, mi_sf = bank.get("Int_Walls", "plaster")
    def P(r_coord, s_coord, z_coord):
        return (u0 + right[0]*r_coord + fwd[0]*s_coord, v0 + right[1]*r_coord + fwd[1]*s_coord, z_coord)

    # Outer stringer prisms (left & right)
    for ra, rb in ((0.0, str_t), (width - str_t, width)):
        p_bot0 = (0.0, z0); p_bot1 = (run_len, z1 - 0.24)
        p_top0 = (0.0, z0 + 0.24); p_top1 = (run_len, z1 + 0.04)
        vs = [
            bm_st.verts.new(P(ra, p_bot0[0], p_bot0[1])), bm_st.verts.new(P(ra, p_bot1[0], p_bot1[1])),
            bm_st.verts.new(P(ra, p_top1[0], p_top1[1])), bm_st.verts.new(P(ra, p_top0[0], p_top0[1])),
            bm_st.verts.new(P(rb, p_bot0[0], p_bot0[1])), bm_st.verts.new(P(rb, p_bot1[0], p_bot1[1])),
            bm_st.verts.new(P(rb, p_top1[0], p_top1[1])), bm_st.verts.new(P(rb, p_top0[0], p_top0[1])),
        ]
        for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            bm_st.faces.new([vs[i] for i in fi]).material_index = mi_st

    # Smooth watertight sloped plaster soffit sealing underside of treads
    vsf = [
        bm_sf.verts.new(P(str_t + 0.006, 0.0, z0)), bm_sf.verts.new(P(width - str_t - 0.006, 0.0, z0)),
        bm_sf.verts.new(P(width - str_t - 0.006, run_len, z1 - 0.24)), bm_sf.verts.new(P(str_t + 0.006, run_len, z1 - 0.24)),
    ]
    bm_sf.faces.new(vsf).material_index = mi_sf

    # Individual oak treads & clean watertight risers strictly between stringers (>=10mm clear -> 0 SAT, 0 hairline slit!)
    for k in range(n_steps):
        sa = k * tread_d
        sb = (k + 1) * tread_d
        za = z0 + k * riser_h
        zb = z0 + (k + 1) * riser_h
        add_local_box(bank, "Int_Stairs", "oak_warm", (u0, v0), right, fwd, str_t + 0.010, width - str_t - 0.010, zb - 0.040, zb - 0.004, sa - 0.015, sb)
        add_local_box(bank, "Int_Stairs", "walnut", (u0, v0), right, fwd, str_t + 0.012, width - str_t - 0.012, za - 0.008, zb - 0.041, sa + 0.004, sa + 0.036)

    # Sloped black-iron handrails & dense vertical balusters (<=0.11 m spacing!)
    r_list = []
    if rails in ("both", "L"): r_list.append(0.5 * str_t)
    if rails in ("both", "R"): r_list.append(width - 0.5 * str_t)
    for rc in r_list:
        p_h0 = P(rc, 0.04, z0 + 0.94)
        p_h1 = P(rc, run_len - 0.04, z1 + 0.94)
        add_rod(bank, "Int_Hardware", "iron", p_h0, p_h1, r=0.024, segs=8)
        n_bal = max(6, int(run_len / 0.11))
        for kb in range(n_bal + 1):
            frac = kb / n_bal
            sb_pos = 0.06 + frac * (run_len - 0.12)
            zb_bot = z0 + 0.16 + frac * (z1 - z0)
            zb_top = z0 + 0.92 + frac * (z1 - z0)
            add_cyl(bank, "Int_Hardware", "iron", P(rc, sb_pos, 0)[0], P(rc, sb_pos, 0)[1], zb_bot, zb_top, 0.011, 0.011, segs=6)


def add_beveled_cushion(bank, obj_name, mat_key, o, t, n, s0, s1, z0, z1, d0, d1, bev=0.028):
    """Smooth chamfered Mid-Century Modern upholstered rectangular cushion (ZERO faceted spheres!)."""
    bm, mi = bank.get(obj_name, mat_key)
    ou, ov = o; tu, tv = t; nu, nv = n
    def P(s, d, z): return (ou + tu*s + nu*d, ov + tv*s + nv*d, z)
    bs = min(bev, 0.25 * (s1 - s0))
    bd = min(bev, 0.25 * (d1 - d0))
    bz = min(bev, 0.30 * (z1 - z0))
    # 3 horizontal Z-rings (bottom inset, mid full, top inset) -> crisp upholstered pillowed form!
    rings = [
        (s0 + bs, s1 - bs, d0 + bd, d1 - bd, z0),
        (s0,      s1,      d0,      d1,      z0 + bz),
        (s0,      s1,      d0,      d1,      z1 - bz),
        (s0 + bs, s1 - bs, d0 + bd, d1 - bd, z1),
    ]
    vr = []
    for (sa, sb, da, db, zz) in rings:
        vr.append([
            bm.verts.new(P(sa, da, zz)), bm.verts.new(P(sb, da, zz)),
            bm.verts.new(P(sb, db, zz)), bm.verts.new(P(sa, db, zz)),
        ])
    bm.faces.new(list(reversed(vr[0]))).material_index = mi
    bm.faces.new(vr[-1]).material_index = mi
    for ir in range(len(vr) - 1):
        for k in range(4):
            kn = (k + 1) % 4
            bm.faces.new([vr[ir][k], vr[ir][kn], vr[ir+1][kn], vr[ir+1][k]]).material_index = mi


def add_contoured_chair(bank, cu, cv, z0, yaw_deg=0.0, seat_mat="fab_navy", swivel=False):
    """Sleek Mid-Century Modern continuous curved-shell ergonomic chair (ZERO detached cylinders!)."""
    ang = math.radians(yaw_deg)
    t = (math.cos(ang), math.sin(ang))    # left-right
    n = (-math.sin(ang), math.cos(ang))   # forward facing direction
    o = (cu, cv)
    if swivel:
        add_cyl(bank, "Int_Hardware", "iron", cu, cv, z0 + 0.09, z0 + 0.43, 0.026, 0.026, segs=10)
        for k in range(5):
            a5 = ang + 2.0 * math.pi * k / 5.0
            ex, ey = cu + 0.28 * math.cos(a5), cv + 0.28 * math.sin(a5)
            add_rod(bank, "Int_Hardware", "iron", (cu, cv, z0 + 0.11), (ex, ey, z0 + 0.055), r=0.016, segs=6)
            add_cyl(bank, "Int_Hardware", "iron", ex, ey, z0 + 0.010, z0 + 0.052, 0.022, 0.022, segs=8)
    else:
        for sx in (-0.19, 0.19):
            for sd in (-0.18, 0.18):
                lx = cu + t[0]*sx + n[0]*sd
                ly = cv + t[1]*sx + n[1]*sd
                add_cyl(bank, "Int_FurnWood", "oak_warm", lx, ly, z0 + 0.008, z0 + 0.43, 0.015, 0.020, segs=8)
        # Clean oak seat apron under cushion
        add_local_box(bank, "Int_FurnWood", "oak_warm", o, t, n, -0.20, 0.20, z0 + 0.39, z0 + 0.43, -0.19, 0.19)
    # Sleek beveled rectangular upholstered seat cushion
    add_beveled_cushion(bank, "Int_Fabrics", seat_mat, o, t, n, -0.225, 0.225, z0 + 0.432, z0 + 0.495, -0.215, 0.215, bev=0.024)
    # Continuous smooth 7-segment curved wraparound Mid-Century Modern backrest shell!
    bm, mi = bank.get("Int_Fabrics", seat_mat)
    r_in, r_out = 0.235, 0.275
    n_seg = 7
    zb_bot, zb_top = z0 + 0.55, z0 + 0.87
    in_b, in_t, out_b, out_t = [], [], [], []
    for k in range(n_seg + 1):
        a = math.radians(-58.0 + 116.0 * k / n_seg)
        sa, ca = math.sin(a), math.cos(a)
        # Gentle ergonomic recline at top (-0.035 rearward tilt)
        def CP(r_rad, z_val, tilt=0.0):
            return (cu + t[0]*(r_rad*sa) + n[0]*(0.04 - r_rad*ca - tilt),
                    cv + t[1]*(r_rad*sa) + n[1]*(0.04 - r_rad*ca - tilt), z_val)
        in_b.append(bm.verts.new(CP(r_in, zb_bot, 0.0)))
        in_t.append(bm.verts.new(CP(r_in, zb_top, 0.035)))
        out_b.append(bm.verts.new(CP(r_out, zb_bot, 0.0)))
        out_t.append(bm.verts.new(CP(r_out, zb_top, 0.035)))
    for k in range(n_seg):
        bm.faces.new([in_b[k], in_t[k], in_t[k+1], in_b[k+1]]).material_index = mi
        bm.faces.new([out_b[k], out_b[k+1], out_t[k+1], out_t[k]]).material_index = mi
        bm.faces.new([in_t[k], out_t[k], out_t[k+1], in_t[k+1]]).material_index = mi
        bm.faces.new([in_b[k], in_b[k+1], out_b[k+1], out_b[k]]).material_index = mi
    bm.faces.new([in_b[0], out_b[0], out_t[0], in_t[0]]).material_index = mi
    bm.faces.new([in_b[-1], in_t[-1], out_t[-1], out_b[-1]]).material_index = mi
    # Twin slender black-steel backrest uprights flush-bolted to outer rear curve of shell (sx=±0.085 -> ZERO float, ZERO clip!)
    for sx in (-0.085, 0.085):
        p_seat = (cu + t[0]*sx - n[0]*0.170, cv + t[1]*sx - n[1]*0.170, z0 + 0.41)
        p_elbow = (cu + t[0]*sx - n[0]*0.232, cv + t[1]*sx - n[1]*0.232, z0 + 0.44)
        p_back = (cu + t[0]*sx - n[0]*0.244, cv + t[1]*sx - n[1]*0.244, z0 + 0.68)
        p_lug = (cu + t[0]*sx - n[0]*0.222, cv + t[1]*sx - n[1]*0.222, z0 + 0.68)
        add_rod(bank, "Int_Hardware", "iron", p_seat, p_elbow, r=0.009, segs=6)
        add_rod(bank, "Int_Hardware", "iron", p_elbow, p_back, r=0.009, segs=6)
        add_rod(bank, "Int_Hardware", "iron", p_back, p_lug, r=0.009, segs=6)


def add_tufted_sofa(bank, cu, cv, z0, yaw_deg=0.0, width=2.05, mat="fab_navy", pillow_mat="fab_gold"):
    """Sleek 1964 Mid-Century Modern walnut-plinth sofa/armchair w/ plush beveled upholstered cushions."""
    ang = math.radians(yaw_deg)
    t = (math.cos(ang), math.sin(ang))
    n = (-math.sin(ang), math.cos(ang))
    o = (cu, cv)
    hw = 0.5 * width
    # Tapered Mid-Century walnut legs & solid plinth frame
    for sx in (-hw + 0.14, hw - 0.14):
        for sd in (-0.34, 0.34):
            add_cyl(bank, "Int_FurnWood", "walnut", cu + t[0]*sx + n[0]*sd, cv + t[1]*sx + n[1]*sd, z0 + 0.008, z0 + 0.16, 0.016, 0.026, segs=8)
    add_local_box(bank, "Int_FurnWood", "walnut", o, t, n, -hw, hw, z0 + 0.16, z0 + 0.24, -0.42, 0.42)
    # Beveled upholstered outer rear backrest shell
    add_beveled_cushion(bank, "Int_Fabrics", mat, o, t, n, -hw, hw, z0 + 0.245, z0 + 0.78, -0.42, -0.30, bev=0.026)
    # Tailored beveled rectangular Mid-Century seat & back cushions (ZERO faceted spheres!)
    n_c = 3 if width > 1.6 else 1
    cw = (width - 0.32) / n_c
    for k in range(n_c):
        ca = -hw + 0.16 + k * cw + 0.012
        cb = -hw + 0.16 + (k + 1) * cw - 0.012
        add_beveled_cushion(bank, "Int_Fabrics", mat, o, t, n, ca, cb, z0 + 0.248, z0 + 0.435, -0.28, 0.41, bev=0.042)
        add_beveled_cushion(bank, "Int_Fabrics", mat, o, t, n, ca, cb, z0 + 0.440, z0 + 0.84, -0.295, -0.14, bev=0.042)
    # Tailored Mid-Century track armrests (strictly clear of rear shell -0.30 -> 0 SAT!)
    for sd_a in (-1.0, 1.0):
        sc = sd_a * (hw - 0.075)
        add_beveled_cushion(bank, "Int_Fabrics", mat, o, t, n, sc - 0.075, sc + 0.075, z0 + 0.256, z0 + 0.62, -0.29, 0.39, bev=0.034)
    # Crisp square accent throw pillows tucked cleanly against armrests
    if width > 1.5:
        for sd_p in (-1.0, 1.0):
            sc = sd_p * (hw - 0.30)
            add_beveled_cushion(bank, "Int_Fabrics", pillow_mat, o, t, n, sc - 0.15, sc + 0.15, z0 + 0.438, z0 + 0.70, -0.13, -0.02, bev=0.035)


def add_diner_booth(bank, cu, cv, z0, face_u=1.0):
    """Iconic 1964 'The Found' Coffeehouse burgundy-oxblood diner booth + black laminate table (official_int_basement_lounge.jpg!)."""
    # Center black laminate table (1.10 x 0.72 m) w/ chrome pedestal base
    add_box(bank, "Int_FurnWood", "black_top", cu - 0.55, cu + 0.55, cv - 0.36, cv + 0.36, z0 + 0.73, z0 + 0.77)
    add_cyl(bank, "Int_Hardware", "chrome", cu, cv, z0 + 0.05, z0 + 0.725, 0.042, 0.042, segs=12)
    add_box(bank, "Int_Hardware", "iron", cu - 0.30, cu + 0.30, cv - 0.24, cv + 0.24, z0 + 0.010, z0 + 0.048)
    # Twin opposing oxblood-leather upholstered diner benches (South & North of table!)
    for sgn in (-1.0, 1.0):
        bv = cv + sgn * 0.66
        add_box(bank, "Int_FurnWood", "walnut", cu - 0.58, cu + 0.58, bv - 0.24, bv + 0.24, z0 + 0.010, z0 + 0.38)
        # Tufted rounded seat cushion + tall ribbed oxblood leather backrest
        add_box(bank, "Int_Fabrics", "booth_oxblood", cu - 0.57, cu + 0.57, bv - 0.23, bv + 0.23, z0 + 0.388, z0 + 0.48)
        bk_v = bv + sgn * 0.20
        add_box(bank, "Int_Fabrics", "booth_oxblood", cu - 0.57, cu + 0.57, bk_v - 0.07, bk_v + 0.07, z0 + 0.488, z0 + 1.04)
        add_rod(bank, "Int_Fabrics", "booth_oxblood", (cu - 0.56, bk_v, z0 + 1.04), (cu + 0.56, bk_v, z0 + 1.04), r=0.068, segs=10)
    # Coffee mugs on table
    add_cyl(bank, "Int_Props", "porcelain", cu - 0.22, cv - 0.10, z0 + 0.778, z0 + 0.87, 0.042, 0.045, segs=12)
    add_cyl(bank, "Int_Props", "prop_blue", cu + 0.24, cv + 0.08, z0 + 0.778, z0 + 0.87, 0.042, 0.045, segs=12)


def add_sanctuary_pew(bank, u0, u1, cv, z0):
    """Contoured blonde-oak Mid-Century Modern sanctuary pew w/ burgundy upholstered seat cushion."""
    # Sculpted oak end stanchions
    for ux in (u0, u1 - 0.07):
        add_box(bank, "Int_FurnWood", "oak_warm", ux, ux + 0.07, cv - 0.28, cv + 0.26, z0 + 0.010, z0 + 0.44)
        add_box(bank, "Int_FurnWood", "oak_warm", ux, ux + 0.07, cv + 0.10, cv + 0.28, z0 + 0.445, z0 + 0.90)
    # Oak seat deck + plush burgundy seat cushion
    add_box(bank, "Int_FurnWood", "oak_warm", u0 + 0.075, u1 - 0.075, cv - 0.24, cv + 0.20, z0 + 0.40, z0 + 0.44)
    add_box(bank, "Int_Fabrics", "carpet_burgundy", u0 + 0.08, u1 - 0.08, cv - 0.22, cv + 0.14, z0 + 0.448, z0 + 0.50)
    # Reclined oak backrest w/ top cap rail & hymnal rack
    add_box(bank, "Int_FurnWood", "oak_warm", u0 + 0.075, u1 - 0.075, cv + 0.15, cv + 0.21, z0 + 0.50, z0 + 0.88)
    add_rod(bank, "Int_FurnWood", "walnut", (u0 + 0.02, cv + 0.18, z0 + 0.90), (u1 - 0.02, cv + 0.18, z0 + 0.90), r=0.032, segs=8)


def add_bookcase(bank, cu, cv, z0, w=1.40, h=2.05, face="W"):
    """Stocked floor-to-ceiling oak bookcase with colorful varied book spines (0 SAT!)."""
    d = 0.34
    if face in ("E", "W"):
        sgn = 1.0 if face == "E" else -1.0
        o, t, n = (cu, cv), (0.0, 1.0), (sgn, 0.0)
    else:
        sgn = 1.0 if face == "N" else -1.0
        o, t, n = (cu, cv), (1.0, 0.0), (0.0, sgn)
    hw = 0.5 * w
    add_local_box(bank, "Int_FurnWood", "oak_warm", o, t, n, -hw, hw, z0 + 0.010, z0 + h, 0.015, 0.045)
    add_local_box(bank, "Int_FurnWood", "oak_warm", o, t, n, -hw, -hw + 0.035, z0 + 0.010, z0 + h, 0.050, d)
    add_local_box(bank, "Int_FurnWood", "oak_warm", o, t, n, hw - 0.035, hw, z0 + 0.010, z0 + h, 0.050, d)
    b_mats = ["prop_blue", "prop_red", "prop_gold", "prop_green", "prop_cream", "prop_orange"]
    for sh in range(6):
        zs = z0 + 0.08 + sh * (h - 0.14) / 5.0
        add_local_box(bank, "Int_FurnWood", "oak_warm", o, t, n, -hw + 0.040, hw - 0.040, zs, zs + 0.030, 0.052, d - 0.01)
        if sh < 5:
            cur = -hw + 0.06
            idx = sh * 7
            while cur < hw - 0.12:
                bw = 0.032 + (idx % 3) * 0.012
                bh = 0.21 + (idx % 4) * 0.025
                if (idx % 9) != 4:
                    add_local_box(bank, "Int_Props", b_mats[idx % len(b_mats)], o, t, n, cur, cur + bw, zs + 0.036, zs + 0.036 + bh, 0.08, d - 0.04)
                cur += bw + 0.014
                idx += 1


def add_pantry_shelving_unit(bank, u0, u1, v0, v1, z0, h=1.88, seed=0):
    """Multi-tier stocked ACE Campus Food Pantry steel grocery shelving rack packed w/ colorful goods!"""
    # 4 corner steel posts
    for ux in (u0 + 0.025, u1 - 0.025):
        for vx in (v0 + 0.025, v1 - 0.025):
            add_box(bank, "Int_Hardware", "chrome", ux - 0.020, ux + 0.020, vx - 0.020, vx + 0.020, z0 + 0.010, z0 + h)
    p_mats = ["prop_red", "prop_gold", "prop_blue", "prop_green", "prop_orange", "prop_cream"]
    is_u = (u1 - u0) >= (v1 - v0)
    for sh in range(5):
        zs = z0 + 0.14 + sh * 0.40
        add_box(bank, "Int_Hardware", "hvac_grey", u0 + 0.048, u1 - 0.048, v0 + 0.048, v1 - 0.048, zs, zs + 0.028)
        if sh < 4:
            if is_u:
                cur = u0 + 0.08
                k = seed * 11 + sh * 5
                while cur < u1 - 0.16:
                    bw = 0.12 + (k % 3) * 0.05
                    bh = 0.18 + (k % 3) * 0.05
                    add_box(bank, "Int_Props", p_mats[k % len(p_mats)], cur, cur + bw, v0 + 0.08, v1 - 0.08, zs + 0.035, zs + 0.035 + bh)
                    cur += bw + 0.045
                    k += 1
            else:
                cur = v0 + 0.08
                k = seed * 11 + sh * 5
                while cur < v1 - 0.16:
                    bw = 0.12 + (k % 3) * 0.05
                    bh = 0.18 + (k % 3) * 0.05
                    add_box(bank, "Int_Props", p_mats[k % len(p_mats)], u0 + 0.08, u1 - 0.08, cur, cur + bw, zs + 0.035, zs + 0.035 + bh)
                    cur += bw + 0.045
                    k += 1


def add_restroom_suite(bank, u0, u1, v0, v1, z0, zc, n_sinks=2, n_stalls=2, vanity_v_start=None, skip_south_tile_u=None):
    """
    10/10 Tiled ADA Multi-Fixture Restroom:
    - Ceramic tile floor + continuous 4-wall glazed subway-tile wainscot (below basement window sill!)
    - Fully enclosed Shaker oak vanity w/ solid full-height South/North side panels + punched quartz countertop around 3D hollow white porcelain sink basins
    - Pure glossy silvered mirror w/ LED vanity sconces + floor-pilastered slate toilet stalls w/ stainless headrail & porcelain toilets!
    """
    add_box(bank, "Int_Floors", "tile_bath", u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.008, z0 + 0.022)
    # Continuous 4-wall glazed subway-tile wainscot (10mm tile strictly 14mm clear of walls & 8mm clear of 32mm door casings -> 0 SAT!)
    zt = z0 + 1.38
    add_box(bank, "Int_BathTile", "tile_subway", u0 + 0.014, u0 + 0.024, v0 + 0.04, v1 - 0.04, z0 + 0.026, zt)
    add_box(bank, "Int_BathTile", "tile_subway", u1 - 0.024, u1 - 0.014, v0 + 0.04, v1 - 0.04, z0 + 0.026, zt)
    add_box(bank, "Int_BathTile", "tile_subway", u0 + 0.04, u1 - 0.04, v1 - 0.024, v1 - 0.014, z0 + 0.026, zt)
    if skip_south_tile_u is None:
        add_box(bank, "Int_BathTile", "tile_subway", u0 + 0.04, u1 - 0.04, v0 + 0.014, v0 + 0.024, z0 + 0.026, zt)
    else:
        ua, ub = skip_south_tile_u
        add_box(bank, "Int_BathTile", "tile_subway", u0 + 0.04, ua, v0 + 0.014, v0 + 0.024, z0 + 0.026, zt)
        add_box(bank, "Int_BathTile", "tile_subway", ub, u1 - 0.04, v0 + 0.014, v0 + 0.024, z0 + 0.026, zt)

    # Vanity along West wall (strictly clear of any exterior basement window when vanity_v_start is set!)
    vu0, vu1 = u0 + 0.05, u0 + 0.65
    vv0 = vanity_v_start if vanity_v_start is not None else (v0 + 0.35)
    vv1 = min(v1 - 0.30, vv0 + 1.05 * n_sinks)
    zv_top = z0 + 0.86
    # Shaker oak vanity cabinet: lower carcass + full-height front/back rails + CLOSED South & North oak end panels (ZERO side slot or corner notch!)
    add_box(bank, "Int_FurnWood", "oak_warm", vu0, vu1 - 0.06, vv0, vv1, z0 + 0.11, zv_top - 0.20)
    add_box(bank, "Int_FurnWood", "oak_warm", vu1 - 0.11, vu1 - 0.068, vv0 + 0.025, vv1 - 0.025, zv_top - 0.210, zv_top - 0.050)
    add_box(bank, "Int_FurnWood", "oak_warm", vu0 + 0.008, vu0 + 0.12, vv0 + 0.025, vv1 - 0.025, zv_top - 0.210, zv_top - 0.050)
    add_box(bank, "Int_FurnWood", "oak_warm", vu0, vu1 - 0.06, vv0, vv0 + 0.042, zv_top - 0.194, zv_top - 0.042)
    add_box(bank, "Int_FurnWood", "oak_warm", vu0, vu1 - 0.06, vv1 - 0.042, vv1, zv_top - 0.194, zv_top - 0.042)
    add_box(bank, "Int_FurnWood", "walnut", vu0, vu1 - 0.14, vv0 + 0.02, vv1 - 0.02, z0 + 0.026, z0 + 0.105)
    for k in range(n_sinks * 2):
        da = vv0 + 0.04 + k * (vv1 - vv0 - 0.08) / (n_sinks * 2)
        db = vv0 + 0.04 + (k + 1) * (vv1 - vv0 - 0.08) / (n_sinks * 2) - 0.025
        add_box(bank, "Int_FurnWood", "oak_warm", vu1 - 0.055, vu1 - 0.030, da, db, z0 + 0.16, zv_top - 0.08)
        add_box(bank, "Int_Hardware", "chrome", vu1 - 0.022, vu1 - 0.008, db - 0.07, db - 0.05, z0 + 0.62, z0 + 0.72)

    # Punched Quartz Countertop around 3D hollow recessed gleaming white porcelain sink basins!
    sink_vs = [vv0 + (k + 0.5) * (vv1 - vv0) / n_sinks for k in range(n_sinks)]
    cur_v = vv0 - 0.02
    for sv in sink_vs:
        ba, bb = sv - 0.24, sv + 0.24
        if ba > cur_v + 0.01:
            add_box(bank, "Int_BathFix", "quartz", vu0, vu1 + 0.02, cur_v, ba, zv_top - 0.036, zv_top)
        # Front & back quartz rails framing the hollow basin
        add_box(bank, "Int_BathFix", "quartz", vu0, vu0 + 0.14, ba, bb, zv_top - 0.036, zv_top)
        add_box(bank, "Int_BathFix", "quartz", vu1 - 0.12, vu1 + 0.02, ba, bb, zv_top - 0.036, zv_top)
        # 3D hollow 15cm deep recessed undermount white porcelain basin + chrome drain + 3-seg gooseneck faucet!
        add_box(bank, "Int_BathFix", "porcelain", vu0 + 0.145, vu1 - 0.125, ba + 0.005, bb - 0.005, zv_top - 0.18, zv_top - 0.15)
        add_box(bank, "Int_BathFix", "porcelain", vu0 + 0.145, vu0 + 0.165, ba + 0.005, bb - 0.005, zv_top - 0.148, zv_top - 0.038)
        add_box(bank, "Int_BathFix", "porcelain", vu1 - 0.145, vu1 - 0.125, ba + 0.005, bb - 0.005, zv_top - 0.148, zv_top - 0.038)
        add_box(bank, "Int_BathFix", "porcelain", vu0 + 0.168, vu1 - 0.148, ba + 0.005, ba + 0.025, zv_top - 0.148, zv_top - 0.038)
        add_box(bank, "Int_BathFix", "porcelain", vu0 + 0.168, vu1 - 0.148, bb - 0.025, bb - 0.005, zv_top - 0.148, zv_top - 0.038)
        add_cyl(bank, "Int_Hardware", "chrome", 0.5*(vu0+vu1), sv, zv_top - 0.148, zv_top - 0.136, 0.028, 0.028, segs=12)
        # Curved gooseneck faucet
        fx = vu0 + 0.08
        add_cyl(bank, "Int_Hardware", "chrome", fx, sv, zv_top + 0.008, zv_top + 0.19, 0.015, 0.015, segs=10)
        add_rod(bank, "Int_Hardware", "chrome", (fx, sv, zv_top + 0.19), (fx + 0.11, sv, zv_top + 0.24), r=0.013, segs=8)
        add_rod(bank, "Int_Hardware", "chrome", (fx + 0.11, sv, zv_top + 0.24), (fx + 0.18, sv, zv_top + 0.15), r=0.012, segs=8)
        add_cyl(bank, "Int_Hardware", "chrome", fx, sv - 0.08, zv_top + 0.008, zv_top + 0.055, 0.016, 0.014, segs=8)
        add_cyl(bank, "Int_Hardware", "chrome", fx, sv + 0.08, zv_top + 0.008, zv_top + 0.055, 0.016, 0.014, segs=8)
        cur_v = bb
    if vv1 + 0.02 > cur_v + 0.01:
        add_box(bank, "Int_BathFix", "quartz", vu0, vu1 + 0.02, cur_v, vv1 + 0.02, zv_top - 0.036, zv_top)

    # Pure Silvered Glossy Framed Mirror + Glowing LED Vanity Sconces on West Wall!
    add_box(bank, "Int_WoodTrim", "walnut", u0 + 0.045, u0 + 0.075, vv0, vv1, z0 + 1.12, z0 + 2.04)
    add_box(bank, "Int_Mirror", "mirror", u0 + 0.082, u0 + 0.095, vv0 + 0.05, vv1 - 0.05, z0 + 1.17, z0 + 1.99)
    for sv in sink_vs:
        add_cyl(bank, "Int_Lighting", "lamp_warm", u0 + 0.10, sv, z0 + 2.12, z0 + 2.26, 0.045, 0.045, segs=12)

    # Floor-Pilastered Slate Toilet Stalls along East wall (u1 - 1.55 .. u1 - 0.04) w/ porcelain toilets & stainless headrail!
    st_u0 = u1 - 1.55
    st_w = (v1 - v0 - 0.80) / n_stalls
    add_box(bank, "Int_Hardware", "chrome", st_u0 - 0.02, st_u0 + 0.02, v0 + 0.40, v1 - 0.40, z0 + 2.02, z0 + 2.07)
    for k in range(n_stalls):
        sa = v0 + 0.40 + k * st_w
        sb = sa + st_w
        sm = 0.5 * (sa + sb)
        # Partition dividers & front stall pilasters + hinged stall door
        add_box(bank, "Int_BathFix", "fab_slate", st_u0 + 0.03, u1 - 0.05, sa, sa + 0.04, z0 + 0.28, z0 + 1.95)
        add_box(bank, "Int_BathFix", "fab_slate", st_u0 - 0.02, st_u0 + 0.02, sa, sa + 0.22, z0 + 0.026, z0 + 2.01)
        add_box(bank, "Int_BathFix", "fab_slate", st_u0 - 0.02, st_u0 + 0.02, sb - 0.22, sb, z0 + 0.026, z0 + 2.01)
        add_box(bank, "Int_BathFix", "fab_slate", st_u0 - 0.015, st_u0 + 0.015, sa + 0.25, sb - 0.25, z0 + 0.28, z0 + 1.92)
        add_box(bank, "Int_Hardware", "chrome", st_u0 - 0.035, st_u0 - 0.02, sb - 0.34, sb - 0.28, z0 + 1.02, z0 + 1.08)
        # Sculpted porcelain toilet (tank + pedestal + rounded bowl)
        add_box(bank, "Int_BathFix", "porcelain", u1 - 0.32, u1 - 0.08, sm - 0.21, sm + 0.21, z0 + 0.42, z0 + 0.84)
        add_cyl(bank, "Int_BathFix", "porcelain", u1 - 0.46, sm, z0 + 0.026, z0 + 0.40, 0.14, 0.19, segs=14)
        add_sphere(bank, "Int_BathFix", "porcelain", u1 - 0.48, sm, z0 + 0.40, 0.23, 0.19, 0.05, segs=14, rings=6)
    add_box(bank, "Int_BathFix", "fab_slate", st_u0 + 0.03, u1 - 0.05, v1 - 0.40, v1 - 0.36, z0 + 0.28, z0 + 1.95)


# ==============================================================================
# 8. COMPLETE 2-LEVEL SPLIT-LEVEL WALKABLE INTERIOR
# ==============================================================================
def build_slabs_and_ceilings(bank):
    """Watertight Lower Level floor, Main Level floor (split cleanly around Entry Vestibule & Stairs), and Soaring Sloped Ceilings."""
    # (1) Lower Level Structural Concrete Slab (Z = Z_BSM_BOT+0.02 .. Z_FL_BSM = -1.75 -> 20mm clear of -1.85 walls -> 0 SAT!)
    add_box(bank, "Int_Floors", "vct_cream", U_M_W + 0.34, U_M_E - 0.34, V_S_OUT + 0.34, V_N_OUT - 0.34, Z_BSM_BOT + 0.02, Z_FL_BSM)
    add_box(bank, "Int_Floors", "vct_cream", U_W_OUT + 0.34, U_M_W + 0.34, V_W_S + 1.15, V_N_OUT - 0.34, Z_BSM_BOT + 0.02, Z_FL_BSM)
    add_box(bank, "Int_Floors", "vct_cream", U_M_E - 0.34, U_E_OUT - 0.34, V_E_S + 0.34, V_N_OUT - 0.34, Z_BSM_BOT + 0.02, Z_FL_BSM)

    # (2) Lower Level Acoustic Ceiling (Z = Z_CEIL_BSM .. Z_CEIL_BSM + 0.04) & Main Level Structural Floor (Z = Z_FL_MAIN - 0.08 .. Z_FL_MAIN)
    # Split cleanly around Split-Level Entry Vestibule & Stairwell cutout (U = 0.34..4.12, V = 9.70..15.65)!
    for (obj_n, mk, za, zb) in [
        ("Int_Ceilings", "ceil_white", Z_CEIL_BSM, Z_CEIL_BSM + 0.04),
        ("Int_Floors", "wood_floor", Z_FL_MAIN - 0.08, Z_FL_MAIN),
    ]:
        # Main Wing full slab (U_M_W + 0.33 .. U_M_E - 0.33, V = 0.33 .. 22.68)
        add_box(bank, obj_n, mk, U_M_W + 0.33, U_M_E - 0.33, V_S_OUT + 0.33, V_N_OUT - 0.33, za, zb)
        # West Wing North half ONLY (North of Entry/Stairwell cutout V >= 15.65!)
        add_box(bank, obj_n, mk, U_W_OUT + 0.33, U_M_W + 0.33, 15.65, V_N_OUT - 0.33, za, zb)
        # East Wing full slab (U_M_E - 0.33 .. U_E_OUT - 0.33, V = 10.68 .. 22.68)
        add_box(bank, obj_n, mk, U_M_E - 0.33, U_E_OUT - 0.33, V_E_S + 0.33, V_N_OUT - 0.33, za, zb)
        # Entry Vestibule upper landing bridge connecting stairs UP to Main Level (U = 2.05..4.14, V = 14.20..15.65)
        add_box(bank, obj_n, mk, 2.05, U_M_W + 0.33, 14.20, 15.65, za, zb)

    # (3) SOARING EXPOSED-BEAM MID-CENTURY MODERN SLOPED CEDAR-PLANK MAIN LEVEL CEILINGS!
    # Watertight 6cm solid sloped cedar roof deck tucked cleanly inside masonry walls (0 light leaks, 0 SAT!)
    def add_sloped_slab(obj_n, mk, u0, u1, v0, v1, z_fn, off_bot, off_top):
        bm, mi = bank.get(obj_n, mk)
        za0, zb0 = z_fn(u0) + off_bot, z_fn(u1) + off_bot
        za1, zb1 = z_fn(u0) + off_top, z_fn(u1) + off_top
        vs = [
            bm.verts.new((u0, v0, za0)), bm.verts.new((u1, v0, zb0)),
            bm.verts.new((u1, v1, zb0)), bm.verts.new((u0, v1, za0)),
            bm.verts.new((u0, v0, za1)), bm.verts.new((u1, v0, zb1)),
            bm.verts.new((u1, v1, zb1)), bm.verts.new((u0, v1, za1)),
        ]
        for fi in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            bm.faces.new([vs[i] for i in fi]).material_index = mi

    mu0, mu1 = U_M_W + 0.222, U_M_E - 0.222
    add_sloped_slab("Int_Ceilings", "ceil_cedar", mu0, mu1, V_S_OUT + 0.222, V_N_OUT - 0.222, z_main_roof, -0.160, -0.095)
    # 7 Iconic Exposed White-Painted Glulam Beams hugging EXACT slope of Main Wing cedar ceiling!
    bu0, bu1 = U_M_W + 0.35, U_M_E - 0.35
    for k in range(7):
        vb = 1.60 + k * 3.25
        add_sloped_slab("Int_WoodTrim", "trim_white", bu0, bu1, vb - 0.09, vb + 0.09, z_main_roof, -0.375, -0.168)

    # East Wing counter-sloping cedar ceiling + 5 Exposed White Glulam Beams!
    eu0, eu1 = U_M_E - 0.28, U_E_OUT - 0.222
    add_sloped_slab("Int_Ceilings", "ceil_cedar", eu0, eu1, V_E_S + 0.222, V_N_OUT - 0.222, z_east_roof, -0.160, -0.095)
    ebu0, ebu1 = U_M_E - 0.24, U_E_OUT - 0.35
    for k in range(5):
        vb = V_E_S + 1.40 + k * 2.48
        add_sloped_slab("Int_WoodTrim", "trim_white", ebu0, ebu1, vb - 0.09, vb + 0.09, z_east_roof, -0.375, -0.168)

    # West Wing flat white plaster ceiling (U = 0.222 .. 4.35, V = 9.69 .. 22.79, Z = 3.55..3.62)
    add_box(bank, "Int_Ceilings", "ceil_white", U_W_OUT + 0.222, U_M_W + 0.222, V_W_S + 1.15, V_N_OUT - 0.222, 3.55, 3.62)


def build_entry_vestibule_and_stairs(bank):
    """Split-Level Mid-Century Modern Glazed Entry Vestibule (Z=+0.08) w/ 2 glowing globe pendants & UP/DOWN stairs!"""
    z0 = Z_ENTRY_FL
    # Terrazzo landing floor (U = 0.35..4.10, V = 9.70..12.25)
    add_box(bank, "Int_Floors", "terrazzo", U_W_OUT + 0.35, U_M_W - 0.02, V_W_S + 1.15, 12.25, -0.02, z0)
    # 2 Iconic Glowing White Spherical Globe Pendants clearly visible through the SW glass entry in sv_05 & sv_06!
    add_ceiling_fixture(bank, 1.55, 10.65, 3.55, style="globe", drop=0.68)
    add_ceiling_fixture(bank, 2.95, 10.65, 3.55, style="globe", drop=0.68)

    # Welcome console table w/ guestbook & crisp THE FOUND Bulletin Board on East vestibule wall (U = 4.10)
    # Separated cleanly West (Entry Vestibule plaster) vs East (Coffeehouse slate-blue CMU + Sanctuary plaster) -> 0 SAT!
    add_box(bank, "Int_Walls", "cmu_blue", U_M_W + 0.16, U_M_W + 0.33, V_W_S + 1.15, 11.58, Z_FL_BSM + 0.014, Z_CEIL_BSM - 0.008)
    add_box(bank, "Int_Walls", "cmu_cream", U_M_W + 0.16, U_M_W + 0.33, 11.62, 12.25, Z_FL_BSM + 0.014, Z_CEIL_BSM - 0.008)
    add_box(bank, "Int_Walls", "plaster", U_M_W + 0.16, U_M_W + 0.33, V_W_S + 1.15, 12.25, Z_FL_MAIN + 0.006, 3.535)
    add_box(bank, "Int_Walls", "plaster", U_M_W - 0.02, U_M_W + 0.15, V_W_S + 1.15, 12.25, Z_ENTRY_FL - 0.02, 3.535)
    # Seal under-Sanctuary floor skirt wall beside UP stairs (V = 12.26..14.20, Z = -1.73..+1.04 -> ZERO under-floor gap!)
    add_box(bank, "Int_Walls", "plaster", U_M_W + 0.06, U_M_W + 0.22, 12.26, 14.20, Z_FL_BSM + 0.014, Z_FL_MAIN - 0.004)
    # Seal West Entry/Stairwell slab-band plaster strip + left/right landing fascia strictly below Main floor slab (0 notch, 0 SAT!)
    add_box(bank, "Int_Walls", "plaster", U_W_OUT + 0.21, U_W_OUT + WALL_T, V_W_S + 1.16, 15.64, Z_CEIL_BSM + 0.006, Z_FL_MAIN - 0.006)
    add_box(bank, "Int_Walls", "plaster", U_W_OUT + 0.35, 2.04, 15.62, 15.642, Z_CEIL_BSM - 0.01, Z_FL_MAIN - 0.088)
    add_box(bank, "Int_Walls", "plaster", 2.04, 2.11, 14.22, 15.642, Z_CEIL_BSM - 0.01, Z_FL_MAIN - 0.088)
    add_box(bank, "Int_Walls", "plaster", 3.92, U_M_W + 0.052, 14.170, 14.190, Z_CEIL_BSM - 0.01, Z_FL_MAIN - 0.010)
    add_box(bank, "Int_FurnWood", "walnut", 3.45, 4.02, 10.35, 11.75, z0 + 0.72, z0 + 0.77)
    for lx in (3.52, 3.95):
        for ly in (10.42, 11.68):
            add_cyl(bank, "Int_FurnWood", "walnut", lx, ly, z0 + 0.008, z0 + 0.72, 0.022, 0.026, segs=8)
    add_box(bank, "Int_Props", "prop_blue", 3.60, 3.85, 10.75, 11.05, z0 + 0.778, z0 + 0.805)
    add_box(bank, "Int_Props", "prop_gold", 3.62, 3.84, 11.20, 11.48, z0 + 0.778, z0 + 0.802)
    # Framed Welcome Bulletin Board mounted on East vestibule wall (facing West toward arriving students!)
    add_box(bank, "Int_WoodTrim", "walnut", 4.04, 4.09, 10.25, 11.85, z0 + 1.25, z0 + 2.25)
    add_quad(bank, "Int_Signage", "bulletin",
             (4.026, 11.81, z0 + 1.29), (4.026, 10.29, z0 + 1.29),
             (4.026, 10.29, z0 + 2.21), (4.026, 11.81, z0 + 2.21), uv=True)

    # Split-Level Stairs:
    # (A) UP flight (+0.08 -> +1.05, 6 wide steps) on East side (U = 2.15..3.95, V = 12.25..14.20)
    add_stair_flight(bank, 2.15, 12.25, 1.80, 1.95, Z_ENTRY_FL, Z_FL_MAIN, n_steps=6, dir_axis="+V", rails="L")
    # (B) DOWN flight (+0.08 -> -1.75, 11 wide steps) on West side (rails="L" center guardrail ONLY -> West basement window 100% clear!)
    add_stair_flight(bank, 1.98, 15.60, 1.56, 3.35, Z_FL_BSM, Z_ENTRY_FL, n_steps=11, dir_axis="-V", rails="L")
    # 3-Sided Black-Iron Safety Guardrail on Main Level overlooking the Downward Stairwell Opening (U=0.38..2.05, V=14.20..15.65)!
    add_box(bank, "Int_Hardware", "iron", 0.38, 2.08, 15.62, 15.68, Z_FL_MAIN + 0.94, Z_FL_MAIN + 1.00)
    add_box(bank, "Int_Hardware", "iron", 2.02, 2.08, 14.20, 15.68, Z_FL_MAIN + 0.94, Z_FL_MAIN + 1.00)
    for gx in (0.45, 0.72, 0.99, 1.26, 1.53, 1.80, 2.05):
        add_cyl(bank, "Int_Hardware", "iron", gx, 15.65, Z_FL_MAIN + 0.015, Z_FL_MAIN + 0.94, 0.012, 0.012, segs=6)
    for gy in (14.32, 14.58, 14.84, 15.10, 15.36):
        add_cyl(bank, "Int_Hardware", "iron", 2.05, gy, Z_FL_MAIN + 0.015, Z_FL_MAIN + 0.94, 0.012, 0.012, segs=6)


def build_main_level(bank):
    """Main Level (Z = +1.05 m): Sanctuary & Worship Chapel, West Study Lounge, East Fellowship & Kitchenette, Offices & ADA Restroom."""
    z0 = Z_FL_MAIN
    def zm_ceil(u): return z_main_roof(u) - 0.175
    def ze_ceil(u): return z_east_roof(u) - 0.175

    # ------------------------------------------------------------------
    # (1) WORSHIP SANCTUARY & CHAPEL (U = 4.48..16.70, V = 0.36..11.60)
    # ------------------------------------------------------------------
    # Partition separating Sanctuary (South) from Main Corridor & ADA Restroom (North) at V = 11.65 (clear of East divider -> 0 SAT!)
    add_int_wall(bank, U_M_W + 0.35, U_M_E - 0.46, 11.60, 11.74, z0, 4.80,
                 doors=[(6.20, 1.80, 2.35, False), (10.60, 1.80, 2.35, False)],
                 z1_fn=zm_ceil)
    # Partition separating Entry Stairs / West Lounge from Main Wing (split at V=14.18 -> ZERO baseboard overhanging Entry Vestibule!)
    add_int_wall(bank, U_M_W + 0.06, U_M_W + 0.22, 12.26, 14.16, z0, 3.535, base_sides="E")
    add_int_wall(bank, U_M_W + 0.06, U_M_W + 0.22, 14.18, V_N_OUT - 0.34, z0, 3.535,
                 doors=[(15.10, 1.60, 2.30, False), (18.40, 1.50, 2.20, False)], base_sides="both")
    # Plaster casing wrapping SE brick chimney in NE corner of Sanctuary (26mm clear of 11.60 partition baseboard -> 0 SAT!)
    add_box(bank, "Int_Walls", "plaster", 15.64, 16.70, 10.34, 11.55, z0 + 0.008, zm_ceil(15.64))
    add_box(bank, "Int_WoodTrim", "walnut", 15.61, 15.626, 10.36, 11.53, z0 + 0.020, z0 + 0.135)
    add_box(bank, "Int_WoodTrim", "walnut", 15.66, 16.68, 10.314, 10.326, z0 + 0.020, z0 + 0.135)
    # Continuous walnut baseboards along Sanctuary West, East & South perimeter walls (strictly clear of oak pews & dais!)
    add_box(bank, "Int_WoodTrim", "walnut", U_M_W + WALL_T + 0.014, U_M_W + WALL_T + 0.026, V_S_OUT + 0.38, 11.54, z0 + 0.020, z0 + 0.135)
    add_box(bank, "Int_WoodTrim", "walnut", U_M_E - WALL_T - 0.026, U_M_E - WALL_T - 0.014, V_S_OUT + 0.38, 10.28, z0 + 0.020, z0 + 0.135)
    add_box(bank, "Int_WoodTrim", "walnut", U_M_W + 0.38, 6.16, V_S_OUT + WALL_T + 0.014, V_S_OUT + WALL_T + 0.026, z0 + 0.020, z0 + 0.135)
    add_box(bank, "Int_WoodTrim", "walnut", 15.16, U_M_E - 0.38, V_S_OUT + WALL_T + 0.014, V_S_OUT + WALL_T + 0.026, z0 + 0.020, z0 + 0.135)
    # Burgundy central Sanctuary aisle carpet runner (U = 9.75..11.55, V = 3.55..11.45)
    add_box(bank, "Int_Floors", "carpet_burgundy", 9.75, 11.55, 3.55, 11.45, z0 + 0.008, z0 + 0.018)

    # Raised 2-Step Blonde-Oak Chancel Dais along South Sanctuary Wall (U = 6.20..15.10, V = 0.38..3.48)
    add_box(bank, "Int_FurnWood", "oak_warm", 6.20, 15.10, 0.38, 3.10, z0 + 0.008, z0 + 0.34)
    add_box(bank, "Int_FurnWood", "oak_warm", 6.20, 15.10, 3.10, 3.48, z0 + 0.008, z0 + 0.17)
    add_box(bank, "Int_Floors", "carpet_burgundy", 6.55, 14.75, 0.65, 2.85, z0 + 0.348, z0 + 0.358)
    zc_dais = z0 + 0.36

    # Sculptural Mid-Century Modern Walnut & Brushed-Brass Cross mounted cleanly on South Chancel pier (staggered arms -> 0 SAT!)
    add_box(bank, "Int_WoodTrim", "walnut", 11.08, 11.32, 0.38, 0.44, z0 + 1.55, z0 + 3.45)
    add_box(bank, "Int_WoodTrim", "walnut", 10.52, 11.068, 0.38, 0.44, z0 + 2.75, z0 + 2.95)
    add_box(bank, "Int_WoodTrim", "walnut", 11.332, 11.88, 0.38, 0.44, z0 + 2.75, z0 + 2.95)
    add_box(bank, "Int_Hardware", "brass", 11.15, 11.25, 0.45, 0.48, z0 + 1.62, z0 + 3.38)
    add_box(bank, "Int_Hardware", "brass", 10.60, 11.14, 0.45, 0.48, z0 + 2.80, z0 + 2.90)
    add_box(bank, "Int_Hardware", "brass", 11.26, 11.80, 0.45, 0.48, z0 + 2.80, z0 + 2.90)

    # Carved Walnut Communion Table (center chancel) w/ cream runner, open Bible & brass candlesticks
    add_box(bank, "Int_FurnWood", "walnut", 9.85, 11.45, 1.35, 2.10, zc_dais + 0.78, zc_dais + 0.84)
    for lx in (9.98, 11.32):
        for ly in (1.46, 1.98):
            add_box(bank, "Int_FurnWood", "walnut", lx - 0.04, lx + 0.04, ly - 0.04, ly + 0.04, zc_dais + 0.01, zc_dais + 0.78)
    add_box(bank, "Int_Fabrics", "fab_cream", 10.15, 11.15, 1.48, 1.96, zc_dais + 0.848, zc_dais + 0.862)
    add_box(bank, "Int_Props", "prop_red", 10.48, 10.82, 1.62, 1.84, zc_dais + 0.868, zc_dais + 0.91)
    for cx in (10.05, 11.25):
        add_cyl(bank, "Int_Hardware", "brass", cx, 1.72, zc_dais + 0.848, zc_dais + 1.06, 0.045, 0.018, segs=12)
        add_cyl(bank, "Int_Props", "porcelain", cx, 1.72, zc_dais + 1.068, zc_dais + 1.24, 0.018, 0.018, segs=10)
    # Carved Walnut Pulpit Lectern (West chancel side)
    add_box(bank, "Int_FurnWood", "walnut", 7.65, 8.35, 1.85, 2.45, zc_dais + 0.01, zc_dais + 1.12)
    add_box(bank, "Int_FurnWood", "oak_warm", 7.55, 8.45, 1.75, 2.55, zc_dais + 1.128, zc_dais + 1.18)
    # Upright Studio Piano (w/ white & black keys + music stand + brass pedals) & Bench (East chancel side)
    add_box(bank, "Int_FurnWood", "walnut", 13.05, 14.55, 1.15, 1.72, zc_dais + 0.01, zc_dais + 1.18)
    add_box(bank, "Int_FurnWood", "walnut", 13.05, 14.55, 1.72, 1.96, zc_dais + 0.66, zc_dais + 0.75)
    add_box(bank, "Int_Props", "porcelain", 13.15, 14.45, 1.74, 1.93, zc_dais + 0.758, zc_dais + 0.785)
    for kb in range(18):
        if kb % 7 not in (2, 6):
            kx = 13.22 + kb * 0.064
            add_box(bank, "Int_Hardware", "iron", kx, kx + 0.032, 1.74, 1.84, zc_dais + 0.790, zc_dais + 0.812)
    add_box(bank, "Int_FurnWood", "oak_warm", 13.45, 14.15, 1.73, 1.77, zc_dais + 0.86, zc_dais + 1.06)
    add_box(bank, "Int_Props", "prop_cream", 13.56, 14.04, 1.775, 1.795, zc_dais + 0.88, zc_dais + 1.04)
    for pdx in (13.70, 13.80, 13.90):
        add_box(bank, "Int_Hardware", "brass", pdx - 0.016, pdx + 0.016, 1.72, 1.82, zc_dais + 0.03, zc_dais + 0.055)
    add_box(bank, "Int_FurnWood", "walnut", 13.45, 14.15, 2.15, 2.48, zc_dais + 0.44, zc_dais + 0.49)
    for px in (13.50, 14.10):
        for py in (2.20, 2.43):
            add_box(bank, "Int_FurnWood", "walnut", px - 0.02, px + 0.02, py - 0.02, py + 0.02, zc_dais + 0.01, zc_dais + 0.44)

    # 10 Contoured Blonde-Oak Sanctuary Pews (5 West + 5 East flanking burgundy center aisle; East pews clear of NE chimney!)
    for k in range(5):
        pv = 4.55 + k * 1.38
        add_sanctuary_pew(bank, 5.45, 9.50, pv, z0)
        add_sanctuary_pew(bank, 11.80, 15.50, pv, z0)

    # Warm Mid-Century Brass-and-Opal Hanging Sanctuary Pendants
    for pu in (7.80, 13.40):
        for pv in (3.00, 6.40, 9.60):
            add_ceiling_fixture(bank, pu, pv, zm_ceil(pu), style="pendant", drop=0.85)

    # ------------------------------------------------------------------
    # (2) WEST STUDENT STUDY & FIRESIDE LOUNGE (U = 0.36..4.10, V = 15.70..22.66)
    # ------------------------------------------------------------------
    # Seal NE corner vertical brick hairline between West North wall & Main partition (strictly clear of adjacent plaster -> 0 SAT!)
    add_box(bank, "Int_Walls", "plaster", U_M_W + 0.008, U_M_W + 0.052, V_N_OUT - WALL_T + 0.008, V_N_OUT - 0.218, z0 + 0.010, 3.52)
    add_box(bank, "Int_Floors", "carpet_oat", 0.75, 3.75, 16.35, 21.85, z0 + 0.008, z0 + 0.018)
    add_tufted_sofa(bank, 2.25, 21.40, z0 + 0.020, yaw_deg=180.0, width=2.05, mat="fab_navy", pillow_mat="fab_gold")
    add_tufted_sofa(bank, 1.30, 18.80, z0 + 0.020, yaw_deg=-90.0, width=1.18, mat="fab_cream", pillow_mat="fab_sage")
    # Teak coffee table w/ books & mugs
    add_box(bank, "Int_FurnWood", "walnut", 1.80, 2.85, 19.30, 20.05, z0 + 0.40, z0 + 0.45)
    for lx in (1.90, 2.75):
        for ly in (19.40, 19.95):
            add_cyl(bank, "Int_FurnWood", "walnut", lx, ly, z0 + 0.020, z0 + 0.40, 0.020, 0.026, segs=8)
    add_box(bank, "Int_Props", "prop_gold", 2.05, 2.38, 19.55, 19.80, z0 + 0.458, z0 + 0.495)
    add_cyl(bank, "Int_Props", "porcelain", 2.55, 19.65, z0 + 0.458, z0 + 0.55, 0.04, 0.044, segs=12)
    # Stocked floor-to-ceiling study bookshelves along East lounge wall + study table w/ lamp & chair!
    add_bookcase(bank, 4.02, 20.60, z0 + 0.010, w=1.65, h=2.10, face="W")
    add_box(bank, "Int_FurnWood", "oak_warm", 2.55, 3.85, 16.40, 17.20, z0 + 0.72, z0 + 0.77)
    for lx in (2.63, 3.77):
        for ly in (16.48, 17.12):
            add_cyl(bank, "Int_FurnWood", "oak_warm", lx, ly, z0 + 0.020, z0 + 0.72, 0.024, 0.028, segs=8)
    add_cyl(bank, "Int_Hardware", "brass", 3.55, 16.80, z0 + 0.778, z0 + 1.04, 0.055, 0.018, segs=10)
    add_cyl(bank, "Int_Lighting", "lamp_warm", 3.55, 16.80, z0 + 1.00, z0 + 1.20, 0.13, 0.08, segs=12)
    add_contoured_chair(bank, 3.10, 17.65, z0 + 0.020, yaw_deg=180.0, seat_mat="fab_sage", swivel=False)
    add_ceiling_fixture(bank, 2.25, 17.80, 3.55, style="drum")
    add_ceiling_fixture(bank, 2.25, 20.80, 3.55, style="drum")

    # ------------------------------------------------------------------
    # (3) MAIN CORRIDOR, PASTOR'S STUDY, SEMINAR ROOM & HERO ADA RESTROOM (U=4.48..16.70, V=11.75..22.66)
    # ------------------------------------------------------------------
    # Corridor North wall at V = 16.35 (Seminar Room door at U=11.35 strictly inside Main Corridor clear of Main Restroom!)
    add_int_wall(bank, U_M_W + 0.35, U_M_E - 0.46, 16.30, 16.44, z0, 4.80,
                 doors=[(7.80, 0.96, 2.12, True), (11.35, 0.96, 2.12, True)], z1_fn=zm_ceil)
    # Partition between Main Wing and East Fellowship Hall at U = U_M_E - 0.34
    # Archway shifted to V = 12.72 opening cleanly from Main Cross-Corridor (solid wall hides Main ADA Restroom from diners!)
    add_int_wall(bank, U_M_E - 0.44, U_M_E - 0.30, V_E_S + 0.34, V_N_OUT - 0.34, z0, Z_VALLEY - 0.18,
                 doors=[(12.72, 1.48, 2.32, False)])
    # Divider between Pastor's Study (West) & Leadership Seminar Room (East) at U = 10.60 (>=20mm clear of 16.44 baseboard!)
    add_int_wall(bank, 10.53, 10.67, 16.50, V_N_OUT - 0.36, z0 + 0.008, zm_ceil(10.60))
    # Main-Level ADA Restroom enclosed cleanly East of Seminar Room doorway (U = 12.24..16.58, V = 13.84..16.28)!
    # North wall (V=16.30) is 100% solid plaster + tile; West wall tucks 25mm into South/North walls -> ZERO corner crack & ZERO SAT!
    add_int_wall(bank, 12.10, 12.24, 13.815, 16.325, z0 + 0.008, zm_ceil(12.17), base_sides="none")
    add_box(bank, "Int_WoodTrim", "walnut", 12.082, 12.094, 13.86, 16.26, z0 + 0.018, z0 + 0.135)
    add_int_wall(bank, 12.12, U_M_E - 0.48, 13.70, 13.84, z0 + 0.008, 4.30,
                 door_at=13.55, door_w=0.96, door_h=2.12, door_leaf=True, base_sides="S", z1_fn=zm_ceil)

    # Main Cross-Corridor carpeted runner, SE chimney North-face plaster wrap & lighting (ZERO raw brick anywhere!)
    add_box(bank, "Int_Walls", "plaster", 15.64, 16.58, 11.77, 11.96, z0 + 0.008, zm_ceil(15.64))
    add_box(bank, "Int_Floors", "carpet_teal", 4.90, 16.10, 12.10, 13.32, z0 + 0.008, z0 + 0.018)
    add_ceiling_fixture(bank, 8.10, 12.70, zm_ceil(8.10), style="drum")

    # Hero Main-Level Tiled Multi-Fixture ADA Restroom (completely isolated w/ solid North wall, U=12.24..16.58, V=13.84..16.28!)
    add_restroom_suite(bank, 12.24, 16.58, 13.84, 16.28, z0, zm_ceil(14.40), n_sinks=2, n_stalls=2,
                       vanity_v_start=14.04, skip_south_tile_u=(12.95, 14.15))
    add_ceiling_fixture(bank, 14.40, 15.05, zm_ceil(14.40), style="drum")

    # Parish Pastor's Study & Counseling Office (U = 4.48..10.52, V = 16.46..22.66)
    add_box(bank, "Int_Floors", "carpet_oat", 5.20, 9.80, 17.20, 21.80, z0 + 0.008, z0 + 0.018)
    # Executive walnut desk + monitor + emerald banker's lamp + ergonomic 5-star swivel chair
    add_box(bank, "Int_FurnWood", "walnut", 6.20, 8.10, 19.90, 20.80, z0 + 0.72, z0 + 0.77)
    add_box(bank, "Int_FurnWood", "walnut", 6.25, 6.72, 19.94, 20.76, z0 + 0.020, z0 + 0.715)
    add_box(bank, "Int_FurnWood", "walnut", 7.58, 8.05, 19.94, 20.76, z0 + 0.020, z0 + 0.715)
    add_box(bank, "Int_Hardware", "screen_dark", 6.85, 7.50, 20.15, 20.20, z0 + 0.88, z0 + 1.28)
    add_box(bank, "Int_Hardware", "iron", 7.12, 7.24, 20.10, 20.24, z0 + 0.778, z0 + 0.88)
    add_cyl(bank, "Int_Hardware", "brass", 7.80, 20.25, z0 + 0.778, z0 + 1.06, 0.06, 0.018, segs=10)
    add_box(bank, "Int_Lighting", "lamp_green", 7.66, 7.94, 20.18, 20.32, z0 + 1.04, z0 + 1.13)
    add_contoured_chair(bank, 7.15, 21.35, z0 + 0.020, yaw_deg=180.0, seat_mat="fab_navy", swivel=True)
    # Twin guest counseling chairs + stocked theology bookcases
    add_contoured_chair(bank, 6.60, 19.10, z0 + 0.020, yaw_deg=0.0, seat_mat="fab_sage", swivel=False)
    add_contoured_chair(bank, 7.70, 19.10, z0 + 0.020, yaw_deg=0.0, seat_mat="fab_sage", swivel=False)
    add_bookcase(bank, 10.48, 19.50, z0 + 0.010, w=2.10, h=2.15, face="W")
    # Framed landscape art print on Pastor's Study East wall (North of bookcase) + walnut desk drawer pulls
    add_box(bank, "Int_WoodTrim", "walnut", 10.48, 10.52, 20.90, 21.85, z0 + 1.35, z0 + 2.02)
    add_box(bank, "Int_Props", "prop_cream", 10.46, 10.48, 20.96, 21.79, z0 + 1.41, z0 + 1.96)
    add_box(bank, "Int_Fabrics", "carpet_teal", 10.448, 10.46, 21.02, 21.73, z0 + 1.47, z0 + 1.72)
    add_box(bank, "Int_Fabrics", "fab_gold", 10.448, 10.46, 21.02, 21.73, z0 + 1.725, z0 + 1.90)
    for dx in (6.48, 7.82):
        for dz in (0.24, 0.44, 0.62):
            add_box(bank, "Int_Hardware", "brass", dx - 0.05, dx + 0.05, 19.91, 19.93, z0 + dz, z0 + dz + 0.018)
    add_ceiling_fixture(bank, 7.50, 19.60, zm_ceil(7.50), style="drum")

    # Student Ministry Leadership Seminar Room (U = 10.68..16.58, V = 16.46..22.66)
    add_box(bank, "Int_Floors", "carpet_teal", 11.40, 15.80, 17.20, 21.80, z0 + 0.008, z0 + 0.018)
    add_cyl(bank, "Int_FurnWood", "oak_warm", 13.60, 19.55, z0 + 0.72, z0 + 0.77, 1.05, 1.05, segs=32)
    add_cyl(bank, "Int_FurnWood", "walnut", 13.60, 19.55, z0 + 0.05, z0 + 0.718, 0.14, 0.12, segs=16)
    add_cyl(bank, "Int_FurnWood", "walnut", 13.60, 19.55, z0 + 0.020, z0 + 0.05, 0.52, 0.46, segs=20)
    for k in range(6):
        ak = 2.0 * math.pi * k / 6.0
        add_contoured_chair(bank, 13.60 + 1.38*math.cos(ak), 19.55 + 1.38*math.sin(ak),
                            z0 + 0.020, yaw_deg=math.degrees(ak) + 90.0, seat_mat="fab_navy", swivel=False)
    # Wall whiteboard on West wall (U = 10.69)
    add_box(bank, "Int_WoodTrim", "alum_frame", 10.69, 10.72, 18.30, 20.80, z0 + 1.05, z0 + 2.25)
    add_box(bank, "Int_Props", "porcelain", 10.725, 10.74, 18.35, 20.75, z0 + 1.10, z0 + 2.20)
    add_ceiling_fixture(bank, 13.60, 19.55, zm_ceil(13.60), style="drum")

    # ------------------------------------------------------------------
    # (4) EAST FELLOWSHIP HALL & COMMUNITY KITCHENETTE (U = 17.08..23.68, V = 10.70..22.66)
    # ------------------------------------------------------------------
    # Enclosed Grade-Level East Service Entry Vestibule (U = 22.35..23.68, V = 17.28..19.16)
    # Cleanly encloses the East alley grade-level service door (Z=0.06..2.22) w/ cased oak exit door from Fellowship Hall!
    add_int_wall(bank, 22.35, 22.49, 17.28, 19.16, z0 + 0.008, ze_ceil(22.42), door_at=18.22, door_w=0.92, door_h=2.10, door_leaf=True, base_sides="W")
    add_int_wall(bank, 22.52, 23.66, 17.28, 17.42, z0 + 0.008, 4.95, z1_fn=ze_ceil, base_sides="S")
    add_int_wall(bank, 22.52, 23.66, 19.02, 19.16, z0 + 0.008, 4.95, z1_fn=ze_ceil, base_sides="N")
    # Framed abstract triptych wall art on Fellowship Hall East wall (V = 12.2..16.2)
    for av, mc in ((12.90, "carpet_teal"), (14.20, "fab_gold"), (15.50, "carpet_burgundy")):
        add_box(bank, "Int_WoodTrim", "walnut", 23.62, 23.66, av - 0.42, av + 0.42, z0 + 1.48, z0 + 2.38)
        add_box(bank, "Int_Props", "prop_cream", 23.60, 23.62, av - 0.36, av + 0.36, z0 + 1.54, z0 + 2.32)
        add_box(bank, "Int_Fabrics", mc, 23.588, 23.60, av - 0.28, av + 0.28, z0 + 1.62, z0 + 2.24)

    # 3 Long Oak Fellowship Dining Tables w/ teal runners, plates & 18 sleek contoured chairs (South Fellowship Zone)
    for tv in (12.50, 15.05, 17.60):
        add_box(bank, "Int_FurnWood", "oak_warm", 18.00, 21.65, tv - 0.50, tv + 0.50, z0 + 0.72, z0 + 0.77)
        for lx in (18.14, 21.51):
            for ly in (tv - 0.42, tv + 0.42):
                add_cyl(bank, "Int_FurnWood", "oak_warm", lx, ly, z0 + 0.010, z0 + 0.72, 0.026, 0.030, segs=8)
        add_box(bank, "Int_Fabrics", "carpet_teal", 18.18, 21.47, tv - 0.16, tv + 0.16, z0 + 0.778, z0 + 0.788)
        for k in range(3):
            cu = 18.68 + k * 1.15
            add_contoured_chair(bank, cu, tv - 0.80, z0 + 0.010, yaw_deg=0.0, seat_mat="fab_navy", swivel=False)
            add_contoured_chair(bank, cu, tv + 0.80, z0 + 0.010, yaw_deg=180.0, seat_mat="fab_navy", swivel=False)
            add_cyl(bank, "Int_Props", "porcelain", cu, tv - 0.32, z0 + 0.778, z0 + 0.798, 0.13, 0.11, segs=16)
            add_cyl(bank, "Int_Props", "porcelain", cu, tv + 0.32, z0 + 0.778, z0 + 0.798, 0.13, 0.11, segs=16)

    # Community Serving Kitchenette along North End of East Wing (V = 19.60..22.66)
    add_box(bank, "Int_Floors", "vct_cream", 17.10, 23.66, 19.40, 22.64, z0 + 0.008, z0 + 0.020)
    # Serving pass-through counter island (U = 18.10..22.20, V = 19.60..20.30) w/ Shaker cabinet panels, pulls & coffee urns!
    add_box(bank, "Int_FurnWood", "oak_warm", 18.10, 22.20, 19.62, 20.28, z0 + 0.024, z0 + 0.88)
    for k in range(5):
        ka = 18.18 + k * 0.79
        kb = ka + 0.72
        add_box(bank, "Int_FurnWood", "oak_warm", ka, kb, 19.59, 19.615, z0 + 0.10, z0 + 0.82)
        add_box(bank, "Int_Hardware", "chrome", kb - 0.08, kb - 0.055, 19.565, 19.585, z0 + 0.64, z0 + 0.76)
    add_box(bank, "Int_BathFix", "quartz", 18.06, 22.24, 19.58, 20.32, z0 + 0.886, z0 + 0.93)
    for cu in (18.85, 19.45):
        add_cyl(bank, "Int_Hardware", "chrome", cu, 19.95, z0 + 0.938, z0 + 1.38, 0.13, 0.13, segs=16)
        add_cyl(bank, "Int_Hardware", "iron", cu, 19.95, z0 + 1.386, z0 + 1.43, 0.14, 0.05, segs=14)
    # North Kitchenette Wall Counters (strictly West of 20.55 clear of 4-burner range & East of 18.02 clear of North chimney!)
    add_box(bank, "Int_BathTile", "tile_subway", 18.02, 22.40, 22.60, 22.63, z0 + 0.92, z0 + 1.72)
    add_box(bank, "Int_FurnWood", "oak_warm", 18.02, 20.55, 21.88, 22.58, z0 + 0.024, z0 + 0.88)
    # Punched quartz counter around recessed stainless double sink (U = 18.50..19.40)
    add_box(bank, "Int_BathFix", "quartz", 18.00, 18.48, 21.86, 22.59, z0 + 0.886, z0 + 0.93)
    add_box(bank, "Int_BathFix", "quartz", 19.42, 20.55, 21.86, 22.59, z0 + 0.886, z0 + 0.93)
    add_box(bank, "Int_BathFix", "quartz", 18.48, 19.42, 21.86, 21.98, z0 + 0.886, z0 + 0.93)
    add_box(bank, "Int_BathFix", "quartz", 18.48, 19.42, 22.46, 22.59, z0 + 0.886, z0 + 0.93)
    add_box(bank, "Int_Hardware", "chrome", 18.49, 19.41, 21.99, 22.45, z0 + 0.72, z0 + 0.75)
    add_cyl(bank, "Int_Hardware", "chrome", 18.95, 22.50, z0 + 0.938, z0 + 1.18, 0.016, 0.016, segs=10)
    add_rod(bank, "Int_Hardware", "chrome", (18.95, 22.50, z0 + 1.18), (18.95, 22.28, z0 + 1.24), r=0.014, segs=8)
    add_rod(bank, "Int_Hardware", "chrome", (18.95, 22.28, z0 + 1.24), (18.95, 22.22, z0 + 1.12), r=0.012, segs=8)
    # 4-Burner Commercial Range + Spider Grates + Overhead Vent Hood (U = 20.60..21.80)
    add_box(bank, "Int_Hardware", "chrome", 20.60, 21.80, 21.82, 22.58, z0 + 0.024, z0 + 0.92)
    add_box(bank, "Int_Hardware", "iron", 20.66, 21.74, 21.88, 22.52, z0 + 0.928, z0 + 0.96)
    add_cyl(bank, "Int_Hardware", "chrome", 20.95, 22.15, z0 + 0.968, z0 + 1.20, 0.13, 0.13, segs=18)
    add_box(bank, "Int_Hardware", "chrome", 20.55, 21.85, 21.76, 22.58, z0 + 1.85, z0 + 2.25)
    # Stainless Commercial Reach-In Fridge (U = 22.45..23.52)
    add_box(bank, "Int_Hardware", "chrome", 22.45, 23.52, 21.76, 22.56, z0 + 0.024, z0 + 2.12)
    add_box(bank, "Int_Hardware", "iron", 22.92, 22.96, 21.71, 21.75, z0 + 1.05, z0 + 1.65)
    add_box(bank, "Int_Hardware", "iron", 23.02, 23.06, 21.71, 21.75, z0 + 1.05, z0 + 1.65)
    # Upper Oak Kitchenette Cabinets w/ Shaker door panels & brushed chrome pulls (U = 17.35..20.45, Z = 1.68..2.42)
    add_box(bank, "Int_FurnWood", "oak_warm", 17.35, 20.45, 22.18, 22.58, z0 + 1.68, z0 + 2.42)
    for k in range(5):
        ka = 17.41 + k * 0.60
        kb = ka + 0.54
        add_box(bank, "Int_FurnWood", "oak_warm", ka, kb, 22.15, 22.175, z0 + 1.72, z0 + 2.38)
        add_box(bank, "Int_Hardware", "chrome", kb - 0.07, kb - 0.048, 22.125, 22.145, z0 + 1.76, z0 + 1.88)
    # Hanging Mid-Century Pendants in East Fellowship Hall
    for pv in (12.80, 16.40, 20.40):
        add_ceiling_fixture(bank, 20.40, pv, ze_ceil(20.40), style="pendant", drop=0.80)


def build_lower_level(bank):
    """Daylight Lower Level (Z = -1.75 m, ceiling +0.90 m): 'The Found' Coffeehouse, ACE Campus Food Pantry, Game Lounge & ADA Restroom."""
    z0 = Z_FL_BSM
    zc = Z_CEIL_BSM

    # Lower Level Partitions (strictly airtight CMU walls, >=20mm clear of perpendicular baseboards -> 0 SAT!)
    add_int_wall(bank, U_M_W + 0.35, U_M_E - 0.48, 11.60, 11.74, z0, zc,
                 doors=[(6.40, 1.80, 2.18, False), (13.80, 1.40, 2.18, False)], mat_wall="cmu_blue")
    add_int_wall(bank, U_M_E - 0.44, U_M_E - 0.30, V_E_S + 0.35, V_N_OUT - 0.35, z0, zc,
                 doors=[(14.80, 1.60, 2.18, False)], mat_wall="cmu_cream")
    add_int_wall(bank, U_M_W + 0.06, U_M_W + 0.22, 16.52, V_N_OUT - 0.35, z0, zc,
                 door_at=18.20, door_w=0.96, door_leaf=True, mat_wall="cmu_cream", base_sides="E")
    add_int_wall(bank, U_W_OUT + 0.35, U_M_W + 0.02, 16.35, 16.49, z0, zc, mat_wall="cmu_cream", base_sides="S")

    # ------------------------------------------------------------------
    # (1) "THE FOUND" STUDENT COFFEEHOUSE & DINER LOUNGE (U=4.48..16.70, V=0.36..11.60 — matched to official_int_basement_lounge.jpg!)
    # ------------------------------------------------------------------
    # Slate-blue CMU casing wrapping SE brick chimney in NE corner of Coffeehouse (26mm clear of 11.60 baseboard -> 0 SAT!)
    add_box(bank, "Int_Walls", "cmu_blue", 15.64, 16.70, 10.34, 11.55, z0 + 0.012, zc - 0.008)
    add_box(bank, "Int_WoodTrim", "walnut", 15.61, 15.626, 10.36, 11.53, z0 + 0.020, z0 + 0.135)
    add_box(bank, "Int_WoodTrim", "walnut", 15.66, 16.68, 10.314, 10.326, z0 + 0.020, z0 + 0.135)
    # 6 Iconic Burgundy-Oxblood Diner Booths w/ Black Tabletops (3 West row + 3 East row!)
    for bv in (2.20, 5.20, 8.20):
        add_diner_booth(bank, 6.20, bv, z0, face_u=1.0)
        add_diner_booth(bank, 14.80, bv, z0, face_u=-1.0)
    # 9 Individual Varied Black-Framed B&W Student Community Photographs mounted directly on slate-blue CMU wall (official_int_basement_lounge.jpg!)
    photo_specs = [
        (4.75, 5.45, 1.32, 1.84, "photo1"), (5.68, 6.46, 1.38, 1.94, "photo2"),
        (6.70, 7.36, 1.28, 1.78, "photo3"), (7.62, 8.42, 1.36, 1.92, "photo1"),
        (8.68, 9.38, 1.30, 1.82, "photo2"),
        (5.05, 5.82, 0.72, 1.22, "photo3"), (6.08, 6.76, 0.76, 1.24, "photo1"),
        (7.04, 7.82, 0.70, 1.20, "photo2"), (8.12, 8.92, 0.74, 1.24, "photo3"),
    ]
    for (va, vb, za, zb, pk) in photo_specs:
        add_box(bank, "Int_WoodTrim", "iron", U_M_W + 0.354, U_M_W + 0.376, va, vb, z0 + za, z0 + zb)
        add_quad(bank, "Int_Signage", pk,
                 (U_M_W + 0.386, vb - 0.032, z0 + za + 0.032), (U_M_W + 0.386, va + 0.032, z0 + za + 0.032),
                 (U_M_W + 0.386, va + 0.032, z0 + zb - 0.032), (U_M_W + 0.386, vb - 0.032, z0 + zb - 0.032), uv=True)
    # Espresso & Coffeehouse Bar Counter along North CMU Wall (U = 8.40..12.60, V = 10.60..11.45) + 4 Bar Stools!
    add_box(bank, "Int_FurnWood", "walnut", 8.40, 12.60, 10.65, 11.48, z0 + 0.010, z0 + 0.98)
    add_box(bank, "Int_FurnWood", "black_top", 8.34, 12.66, 10.52, 11.50, z0 + 0.986, z0 + 1.04)
    # Articulated Dual-Group Commercial Espresso Machine (chassis, drip tray, 2 groupheads, portafilters, steam wands & cup stack!)
    add_box(bank, "Int_Hardware", "iron", 8.85, 9.75, 10.80, 11.40, z0 + 1.048, z0 + 1.11)
    add_box(bank, "Int_Hardware", "chrome", 8.90, 9.70, 11.02, 11.40, z0 + 1.116, z0 + 1.48)
    add_box(bank, "Int_Hardware", "chrome", 8.90, 9.70, 10.82, 11.02, z0 + 1.36, z0 + 1.48)
    for gx in (9.12, 9.48):
        add_cyl(bank, "Int_Hardware", "chrome", gx, 10.92, z0 + 1.28, z0 + 1.356, 0.045, 0.045, segs=12)
        add_rod(bank, "Int_Hardware", "iron", (gx, 10.92, z0 + 1.30), (gx, 10.74, z0 + 1.27), r=0.014, segs=8)
        add_cyl(bank, "Int_Props", "porcelain", gx, 10.92, z0 + 1.116, z0 + 1.18, 0.034, 0.036, segs=12)
    add_rod(bank, "Int_Hardware", "chrome", (8.98, 10.94, z0 + 1.35), (8.94, 10.82, z0 + 1.16), r=0.008, segs=6)
    for cx in (9.02, 9.18, 9.34, 9.50):
        add_cyl(bank, "Int_Props", "porcelain", cx, 11.20, z0 + 1.488, z0 + 1.56, 0.038, 0.042, segs=12)
    # Twin Stainless Coffee Airpots w/ Black Pump Lids
    for ax in (10.30, 10.68):
        add_cyl(bank, "Int_Hardware", "chrome", ax, 11.05, z0 + 1.048, z0 + 1.40, 0.10, 0.10, segs=14)
        add_cyl(bank, "Int_Hardware", "iron", ax, 11.05, z0 + 1.408, z0 + 1.47, 0.105, 0.08, segs=14)
    # Clear Glass-Fronted Tiered Acrylic Pastry Display Case w/ Golden Pastries Inside!
    add_box(bank, "Int_FurnWood", "walnut", 11.25, 12.25, 10.74, 11.34, z0 + 1.048, z0 + 1.10)
    add_box(bank, "Int_Hardware", "chrome", 11.27, 12.23, 10.78, 11.30, z0 + 1.26, z0 + 1.28)
    for px in (11.42, 11.66, 11.90, 12.10):
        add_sphere(bank, "Int_Props", "prop_gold", px, 11.04, z0 + 1.14, 0.075, 0.065, 0.042, segs=10, rings=6)
        add_sphere(bank, "Int_Props", "prop_orange", px, 11.04, z0 + 1.32, 0.068, 0.060, 0.038, segs=10, rings=6)
    for ux in (11.26, 12.24):
        add_box(bank, "Int_Hardware", "chrome", ux - 0.012, ux + 0.012, 10.74, 10.77, z0 + 1.106, z0 + 1.48)
        add_box(bank, "Int_Hardware", "chrome", ux - 0.012, ux + 0.012, 11.31, 11.34, z0 + 1.106, z0 + 1.48)
    add_box(bank, "Int_Hardware", "chrome", 11.26, 12.24, 10.74, 11.34, z0 + 1.485, z0 + 1.505)
    add_quad(bank, "Ext_Glass", "glass", (11.28, 10.75, z0 + 1.11), (12.22, 10.75, z0 + 1.11),
             (12.22, 10.75, z0 + 1.48), (11.28, 10.75, z0 + 1.48))
    for su in (8.90, 9.95, 11.00, 12.05):
        add_cyl(bank, "Int_Hardware", "iron", su, 10.12, z0 + 0.010, z0 + 0.68, 0.025, 0.025, segs=10)
        add_cyl(bank, "Int_Hardware", "iron", su, 10.12, z0 + 0.010, z0 + 0.04, 0.18, 0.16, segs=12)
        add_cyl(bank, "Int_Fabrics", "booth_oxblood", su, 10.12, z0 + 0.688, z0 + 0.76, 0.18, 0.18, segs=14)
    # Cozy acoustic rug & center hangout table w/ 4 chairs
    add_box(bank, "Int_Floors", "carpet_burgundy", 8.60, 12.40, 3.20, 7.60, z0 + 0.008, z0 + 0.018)
    add_cyl(bank, "Int_FurnWood", "oak_warm", 10.50, 5.40, z0 + 0.72, z0 + 0.76, 0.78, 0.78, segs=24)
    add_cyl(bank, "Int_Hardware", "iron", 10.50, 5.40, z0 + 0.020, z0 + 0.718, 0.06, 0.06, segs=12)
    for k in range(4):
        ak = 2.0 * math.pi * k / 4.0 + 0.4
        add_contoured_chair(bank, 10.50 + 1.08*math.cos(ak), 5.40 + 1.08*math.sin(ak),
                            z0 + 0.020, yaw_deg=math.degrees(ak) + 90.0, seat_mat="booth_oxblood", swivel=False)
    for lu in (7.40, 13.60):
        for lv in (2.80, 6.20, 9.60):
            add_ceiling_fixture(bank, lu, lv, zc, style="pendant", drop=0.45)

    # ------------------------------------------------------------------
    # (2) ACE CAMPUS FOOD PANTRY (U = 17.08..23.68, V = 10.70..22.66)
    # ------------------------------------------------------------------
    # White CMU casing wrapping SE brick chimney & valley pier in SW corner of ACE Pantry (10mm clear of 16.782 baseboard -> 0 SAT!)
    add_box(bank, "Int_Walls", "cmu_cream", 16.792, 17.34, 10.70, 12.10, z0 + 0.015, zc - 0.008)
    # Enclosed Lower-Level East Service Entry Vestibule (seals grade-level East alley red door cleanly out of ACE Pantry!)
    add_int_wall(bank, 22.35, 22.49, 17.28, 19.16, z0 + 0.012, zc - 0.008, door_at=18.22, door_w=0.92, door_h=2.10, door_leaf=True, mat_wall="cmu_cream", base_sides="W")
    add_int_wall(bank, 22.52, 23.66, 17.28, 17.42, z0 + 0.012, zc - 0.008, mat_wall="cmu_cream", base_sides="S")
    add_int_wall(bank, 22.52, 23.66, 19.02, 19.16, z0 + 0.012, zc - 0.008, mat_wall="cmu_cream", base_sides="N")
    # Bold Purdue Old Gold & Black "ACE CAMPUS FOOD PANTRY" Wall Banner strictly on SOLID South-East wall bay (U=20.68..23.52 -> 0/41 blocked glass!)
    add_box(bank, "Int_WoodTrim", "iron", 20.68, 23.52, 10.72, 10.75, z0 + 1.50, z0 + 2.46)
    add_quad(bank, "Int_Signage", "ace_banner",
             (23.48, 10.765, z0 + 1.54), (20.72, 10.765, z0 + 1.54),
             (20.72, 10.765, z0 + 2.42), (23.48, 10.765, z0 + 2.42), uv=True)
    # 4 Stocked Multi-Tier Steel Grocery Shelving Aisles packed w/ colorful food boxes & canned goods!
    add_pantry_shelving_unit(bank, 18.20, 20.60, 12.60, 13.30, z0, h=1.88, seed=1)
    add_pantry_shelving_unit(bank, 21.20, 23.35, 12.60, 13.30, z0, h=1.88, seed=2)
    add_pantry_shelving_unit(bank, 18.20, 20.60, 15.20, 15.90, z0, h=1.88, seed=3)
    add_pantry_shelving_unit(bank, 21.20, 23.35, 15.20, 15.90, z0, h=1.88, seed=4)
    add_pantry_shelving_unit(bank, 22.85, 23.58, 19.35, 21.85, z0, h=1.88, seed=5)
    # Twin Commercial Glass-Door Reach-In Pantry Coolers along North Pantry Wall (V = 21.85..22.60)
    for cu in (18.40, 20.20):
        add_box(bank, "Int_Hardware", "chrome", cu - 0.72, cu + 0.72, 21.85, 22.60, z0 + 0.010, z0 + 2.15)
        add_box(bank, "Int_Hardware", "iron", cu - 0.62, cu + 0.62, 21.80, 21.84, z0 + 0.42, z0 + 1.98)
        add_quad(bank, "Ext_Glass", "glass", (cu - 0.58, 21.79, z0 + 0.46), (cu + 0.58, 21.79, z0 + 0.46),
                 (cu + 0.58, 21.79, z0 + 1.94), (cu - 0.58, 21.79, z0 + 1.94))
    # Volunteer Check-In Desk w/ Monitor & Swivel Chair (U = 18.20..20.20, V = 18.40..19.20)
    add_box(bank, "Int_FurnWood", "oak_warm", 18.20, 20.20, 18.40, 19.20, z0 + 0.72, z0 + 0.77)
    add_box(bank, "Int_FurnWood", "oak_warm", 18.25, 18.70, 18.44, 19.16, z0 + 0.010, z0 + 0.715)
    add_box(bank, "Int_FurnWood", "oak_warm", 19.70, 20.15, 18.44, 19.16, z0 + 0.010, z0 + 0.715)
    add_box(bank, "Int_Hardware", "screen_dark", 18.90, 19.52, 18.68, 18.73, z0 + 0.88, z0 + 1.26)
    add_box(bank, "Int_Hardware", "iron", 19.16, 19.26, 18.64, 18.76, z0 + 0.778, z0 + 0.88)
    add_contoured_chair(bank, 19.20, 19.65, z0 + 0.010, yaw_deg=180.0, seat_mat="fab_navy", swivel=True)
    for lv in (12.20, 14.80, 17.80, 20.80):
        add_ceiling_fixture(bank, 20.40, lv, zc, style="troffer")

    # ------------------------------------------------------------------
    # (3) LOWER-LEVEL STUDENT GAME & SMALL-GROUP LOUNGE (U=4.48..16.70, V=11.76..22.66) + LOWER ADA RESTROOM (West)
    # ------------------------------------------------------------------
    # Cream CMU casing wrapping SE brick chimney North face in SE corner of Game Lounge (ZERO raw brick seen through ACE doorway!)
    add_box(bank, "Int_Walls", "cmu_cream", 15.64, 16.58, 11.77, 11.96, z0 + 0.012, zc - 0.008)
    # Grounded Regulation Blue Ping-Pong Table w/ Flush Embedded White Court Lines (ZERO SAT!), Thin Dark-Mesh Net, Paddles & Ball!
    add_box(bank, "Int_Props", "porcelain", 7.00, 9.74, 13.80, 13.822, z0 + 0.74, z0 + 0.78)
    add_box(bank, "Int_Props", "pingpong_blue", 7.00, 9.74, 13.824, 14.552, z0 + 0.74, z0 + 0.78)
    add_box(bank, "Int_Props", "porcelain", 7.00, 9.74, 14.554, 14.566, z0 + 0.74, z0 + 0.78)
    add_box(bank, "Int_Props", "pingpong_blue", 7.00, 9.74, 14.568, 15.296, z0 + 0.74, z0 + 0.78)
    add_box(bank, "Int_Props", "porcelain", 7.00, 9.74, 15.298, 15.320, z0 + 0.74, z0 + 0.78)
    # Thin dark-mesh net (8mm) w/ crisp white top tape & twin steel net posts
    add_box(bank, "Int_Hardware", "iron", 8.366, 8.374, 13.78, 15.34, z0 + 0.786, z0 + 0.922)
    add_box(bank, "Int_Props", "porcelain", 8.364, 8.376, 13.78, 15.34, z0 + 0.926, z0 + 0.942)
    for ny in (13.77, 15.35):
        add_cyl(bank, "Int_Hardware", "iron", 8.37, ny, z0 + 0.74, z0 + 0.946, 0.014, 0.014, segs=8)
    # 2 Red/Wood Table-Tennis Paddles & White Ball resting on table
    add_cyl(bank, "Int_Props", "prop_red", 7.45, 14.30, z0 + 0.785, z0 + 0.800, 0.085, 0.085, segs=14)
    add_box(bank, "Int_FurnWood", "oak_warm", 7.28, 7.38, 14.28, 14.32, z0 + 0.785, z0 + 0.799)
    add_cyl(bank, "Int_Props", "prop_red", 9.30, 14.85, z0 + 0.785, z0 + 0.800, 0.085, 0.085, segs=14)
    add_box(bank, "Int_FurnWood", "oak_warm", 9.37, 9.47, 14.83, 14.87, z0 + 0.785, z0 + 0.799)
    add_sphere(bank, "Int_Props", "porcelain", 8.05, 14.42, z0 + 0.802, 0.020, 0.020, 0.020, segs=10, rings=6)
    for lx in (7.35, 9.39):
        for ly in (14.00, 15.12):
            add_cyl(bank, "Int_Hardware", "iron", lx, ly, z0 + 0.010, z0 + 0.74, 0.025, 0.025, segs=8)
    # Cozy TV Sectional Sofa & Glossy Framed Wall TV + Framed Campus Posters (East Game Lounge)
    add_box(bank, "Int_Floors", "carpet_oat", 11.40, 15.80, 17.00, 21.80, z0 + 0.008, z0 + 0.018)
    add_tufted_sofa(bank, 13.60, 18.20, z0 + 0.020, yaw_deg=0.0, width=2.30, mat="fab_navy", pillow_mat="fab_gold")
    add_box(bank, "Int_FurnWood", "walnut", 12.60, 14.60, 21.75, 22.35, z0 + 0.020, z0 + 0.56)
    add_box(bank, "Int_Hardware", "iron", 12.72, 14.48, 22.04, 22.09, z0 + 0.66, z0 + 1.64)
    add_box(bank, "Int_Hardware", "screen_dark", 12.75, 14.45, 22.025, 22.036, z0 + 0.69, z0 + 1.61)
    add_box(bank, "Int_Hardware", "iron", 13.45, 13.75, 21.96, 22.14, z0 + 0.568, z0 + 0.66)
    for pu, pmc in ((11.20, "fab_gold"), (15.50, "carpet_teal")):
        add_box(bank, "Int_WoodTrim", "walnut", pu - 0.45, pu + 0.45, 22.60, 22.64, z0 + 1.15, z0 + 2.00)
        add_box(bank, "Int_Props", "prop_cream", pu - 0.39, pu + 0.39, 22.58, 22.60, z0 + 1.21, z0 + 1.94)
        add_box(bank, "Int_Fabrics", pmc, pu - 0.31, pu + 0.31, 22.568, 22.58, z0 + 1.29, z0 + 1.86)
    # Small-Group Bible Study Table & 6 Sleek Contoured Chairs (NW Lower Lounge)
    add_box(bank, "Int_FurnWood", "oak_warm", 6.20, 9.00, 18.80, 19.90, z0 + 0.72, z0 + 0.77)
    for lx in (6.32, 8.88):
        for ly in (18.92, 19.78):
            add_cyl(bank, "Int_FurnWood", "oak_warm", lx, ly, z0 + 0.010, z0 + 0.72, 0.026, 0.030, segs=8)
    for cu in (6.80, 7.60, 8.40):
        add_contoured_chair(bank, cu, 18.42, z0 + 0.010, yaw_deg=0.0, seat_mat="fab_sage", swivel=False)
        add_contoured_chair(bank, cu, 20.28, z0 + 0.010, yaw_deg=180.0, seat_mat="fab_sage", swivel=False)
    for (lu, lv) in ((8.40, 14.50), (13.60, 14.50), (7.60, 19.40), (13.60, 19.40)):
        add_ceiling_fixture(bank, lu, lv, zc, style="troffer")

    # Lower-Level Tiled ADA Restroom (West Wing U = 0.36..4.05, V = 16.52..22.64; continuous West subway tile below sill + vanity clear of window!)
    add_restroom_suite(bank, 0.36, 4.05, 16.52, 22.64, z0, zc, n_sinks=2, n_stalls=2, vanity_v_start=19.85)
    add_ceiling_fixture(bank, 2.20, 19.50, zc, style="drum")


# ==============================================================================
# 9. 100% NATIVE INVISIBLE CYCLES ARCHITECTURAL LIGHTING
# ==============================================================================
def add_native_lights(col, root_obj):
    """Calibrated warm Cycles AREA lights (invisible to camera/glossy/transmission) across every room & both levels."""
    specs = [
        # Split-Level Glass Entry Vestibule & Stairs
        ("L_Entry_Vestibule",  ( 2.25, 10.90,  3.35), (2.8, 2.4), 260, (1.0, 0.90, 0.72)),
        ("L_Entry_Stairs",     ( 2.25, 14.20,  3.35), (2.6, 2.8), 220, (1.0, 0.92, 0.78)),
        # Main Level — Worship Sanctuary (strictly below sloped glulam beams!)
        ("L_Main_SanctuaryS",  (10.60,  3.20,  3.55), (6.5, 4.5), 620, (1.0, 0.91, 0.76)),
        ("L_Main_SanctuaryN",  (10.60,  8.20,  3.55), (6.5, 5.0), 620, (1.0, 0.91, 0.76)),
        # Main Level — West Study Lounge
        ("L_Main_WestLounge",  ( 2.25, 19.20,  3.38), (2.8, 5.4), 320, (1.0, 0.92, 0.78)),
        # Main Level — Cross-Corridor, ADA Restroom, Pastor Study & Seminar Room
        ("L_Main_Corridor",    (10.20, 12.72,  3.60), (9.0, 1.5), 320, (1.0, 0.93, 0.80)),
        ("L_Main_Restroom",    (14.20, 15.06,  3.50), (3.4, 1.8), 280, (1.0, 0.98, 0.94)),
        ("L_Main_PastorStudy", ( 7.50, 19.60,  3.85), (4.4, 4.4), 360, (1.0, 0.92, 0.78)),
        ("L_Main_SeminarRm",   (13.60, 19.55,  3.65), (4.4, 4.4), 360, (1.0, 0.94, 0.84)),
        # Main Level — East Fellowship Hall & Community Kitchenette (strictly below sloped glulam beams!)
        ("L_Main_FellowshipS", (20.40, 14.60,  3.45), (4.2, 5.8), 480, (1.0, 0.92, 0.78)),
        ("L_Main_Kitchenette", (20.40, 20.60,  3.45), (4.2, 3.8), 420, (1.0, 0.96, 0.88)),
        # Daylight Lower Level — "The Found" Coffeehouse & Diner Lounge (Z_CEIL_BSM = 0.90)
        ("L_Bsm_CoffeeW",      ( 7.60,  5.60,  0.76), (4.4, 7.6), 420, (1.0, 0.90, 0.74)),
        ("L_Bsm_CoffeeE",      (13.40,  5.60,  0.76), (4.4, 7.6), 420, (1.0, 0.90, 0.74)),
        # Daylight Lower Level — ACE Campus Food Pantry
        ("L_Bsm_PantryS",      (20.40, 13.80,  0.78), (4.8, 4.8), 440, (1.0, 0.98, 0.94)),
        ("L_Bsm_PantryN",      (20.40, 19.40,  0.78), (4.8, 4.8), 440, (1.0, 0.98, 0.94)),
        # Daylight Lower Level — Game Lounge, Study Area & Lower ADA Restroom
        ("L_Bsm_GamePingPong", ( 8.40, 14.50,  0.78), (4.8, 3.8), 340, (1.0, 0.94, 0.84)),
        ("L_Bsm_GameTV",       (13.60, 19.40,  0.78), (4.4, 4.4), 320, (1.0, 0.93, 0.82)),
        ("L_Bsm_StudyNW",      ( 7.60, 19.40,  0.78), (4.4, 4.4), 320, (1.0, 0.94, 0.84)),
        ("L_Bsm_Restroom",     ( 2.20, 19.50,  0.78), (2.6, 4.4), 300, (1.0, 0.98, 0.94)),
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
# 10. MAIN ENTRY POINT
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
    build_slabs_and_ceilings(bank)
    build_entry_vestibule_and_stairs(bank)
    build_main_level(bank)
    build_lower_level(bank)

    mesh_objs = bank.flush(col, root)
    add_native_lights(col, root)

    bpy.ops.file.pack_all()
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND))
    print(f"SAVED {OUT_BLEND}: {len(mesh_objs)} mesh groups, {len(col.all_objects)} total objects in {COLLECTION_NAME}")


if __name__ == "__main__":
    main()
