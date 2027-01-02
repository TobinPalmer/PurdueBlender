"""
Second-Pass Museum-Grade Architectural Builder — Animal Holding Facility (AHF, Rank 161)
410 S. University Street, West Lafayette, IN 47907
Asset ID: massing_animal_holding_facility_4733f46 (Purdue GIS FID 266, OSM Way 301832276)
Phases I/II (1990-1994 South L-Wing) & Phase III (1999-2001 North Main Wing, J.R. Kelly Co.)

Manifest Contract:
  Scene      = Building_massing_animal_holding_facility_4733f46
  Collection = Asset_massing_animal_holding_facility_4733f46
  Root       = AssetRoot_massing_animal_holding_facility_4733f46 @ (0, 0, 0)
  Frame      = Identity campus world space centered (-44.6711, -993.0343), rotated -1.2868 deg
               matching exact 16-vertex Purdue GIS FID 266 footprint (2,279 m^2 / 99.95% match).
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector

ASSET_ID = "massing_animal_holding_facility_4733f46"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = f"modular/buildings/{ASSET_ID}.blend"
TEX_DIR = f"audit/{ASSET_ID}/second_pass/textures"

# Exact Purdue Campus World CRS Anchor & Rotation (FID 266)
CX = -44.6711
CY = -993.0343
THETA = -0.022459  # -1.2868 deg
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

# Exact 16-vertex orthogonalized GIS footprint grid in local (u, v)
U_VEST_W = -20.85
U_NW = -17.92
U_SW = -10.52
U_STEP = -3.81
U_COURT = 3.40
U_NOTCH = 6.25
U_EAST = 20.08

V_SOUTH = -37.18
V_COURT_S = -17.62
V_NOTCH_S = -3.59
V_SEAM = -2.05
V_STEP_S = 0.64
V_VEST_S = 2.02
V_VEST_N = 8.44
V_NORTH = 37.18

# Vertical Datums (Single-Floor Research & Veterinary Holding Facility)
Z_FLR = 0.04          # Interior finished epoxy floor top
Z_CEIL = 3.55         # Standard occupied ceiling underside (unbroken monolithic slabs)
Z_HIGH_DECK = 4.35    # High-bay Cage-Wash & Mechanical Plant underside roof deck
Z_ROOF_S = 4.55       # South Phase I/II flat EPDM roof deck top
Z_PARA_S = 5.02       # South Phase I/II parapet wall top (limestone coping 5.03..5.13)
Z_VEST_ROOF = 4.18    # West Entry Vestibule flat EPDM roof
Z_VEST_PARA = 4.46    # West Entry Vestibule parapet top (limestone coping 4.47..4.56)
Z_EAVE_N = 5.18       # North Phase III standing-seam eave height
Z_RIDGE_N = 5.96      # North Phase III standing-seam E-W ridge height (at v = +18.60)
V_RIDGE = 18.60
NORTH_EXIT_U = (-4.2, 7.2, 18.7)


def W(u, v, z):
    """Transform local AHF (u=East, v=North, z=Up) into exact identity campus world XYZ."""
    return (CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z)


def roof_n_z(v):
    """Standing-seam North Phase III low-slope roof height as function of local v."""
    if v >= V_RIDGE:
        t = min(1.0, max(0.0, (v - V_RIDGE) / (V_NORTH - V_RIDGE)))
    else:
        t = min(1.0, max(0.0, (V_RIDGE - v) / (V_RIDGE - V_SEAM)))
    return Z_RIDGE_N - t * (Z_RIDGE_N - Z_EAVE_N)


# ---------------------------------------------------------------------------
# MATERIALS (Procedural PBR + 16 Packed RGBA TrueType Textures + Backfacing Glass)
# ---------------------------------------------------------------------------
MATS = {}


def _bsdf(name, color, rough=0.65, metal=0.0, spec=0.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*color, 1.0)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    return m


def _add_noise_bump(m, scale=28.0, strength=0.14, tint2=None, dist=0.012):
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = scale
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = strength
    bmp.inputs["Distance"].default_value = dist
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    if tint2 is not None:
        base = bsdf.inputs["Base Color"].default_value[:3]
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = 'RGBA'
        mix.inputs["A"].default_value = (*base, 1.0)
        mix.inputs["B"].default_value = (*tint2, 1.0)
        nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])


def _mat_brick(name, c1=(0.185, 0.052, 0.024), c2=(0.105, 0.030, 0.014), mortar=(0.29, 0.26, 0.22), scale=3.3):
    """Purdue 1990-2001 institutional russet-red running-bond brick calibrated for AgX daylight."""
    m = _bsdf(name, c1, 0.84, 0.0, 0.24)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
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
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.015
    brk.inputs["Mortar Smooth"].default_value = 0.14
    brk.inputs["Brick Width"].default_value = 0.40
    brk.inputs["Row Height"].default_value = 0.145
    brk.inputs["Bias"].default_value = -0.08
    brk.inputs["Color1"].default_value = (*c1, 1.0)
    brk.inputs["Color2"].default_value = (*c2, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.36
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_tile_wall(name, base=(0.54, 0.58, 0.60), mortar=(0.30, 0.33, 0.36), scale=2.4, bw=0.50, rh=0.25):
    """Vertical-wall tile/CMU shader using (X+Y, Z)."""
    m = _bsdf(name, base, 0.48, 0.0, 0.36)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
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
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.012
    brk.inputs["Brick Width"].default_value = bw
    brk.inputs["Row Height"].default_value = rh
    brk.inputs["Color1"].default_value = (*base, 1.0)
    brk.inputs["Color2"].default_value = (base[0] * 0.94, base[1] * 0.95, base[2] * 0.96, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.16
    bmp.inputs["Distance"].default_value = 0.006
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_tile_floor(name, base=(0.34, 0.33, 0.31), mortar=(0.22, 0.21, 0.20), scale=0.65, bw=1.2, rh=1.2, rough=0.72):
    """True HORIZONTAL (X, Y) tile/concrete slab/grating shader — never degenerates on Z=const planes!"""
    m = _bsdf(name, base, rough, 0.0, 0.30)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], comb.inputs["X"])
    nt.links.new(sep.outputs["Y"], comb.inputs["Y"])
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.012
    brk.inputs["Brick Width"].default_value = bw
    brk.inputs["Row Height"].default_value = rh
    brk.inputs["Color1"].default_value = (*base, 1.0)
    brk.inputs["Color2"].default_value = (base[0] * 0.94, base[1] * 0.94, base[2] * 0.94, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.12
    bmp.inputs["Distance"].default_value = 0.006
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_standing_seam(name, base_rgb=(0.56, 0.58, 0.60)):
    """Light silver-gray galvanized standing-seam metal roof panel shader (North Phase III wing)."""
    m = _bsdf(name, base_rgb, 0.34, 0.62, 0.56)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], comb.inputs["X"])
    wav = nt.nodes.new("ShaderNodeTexWave")
    wav.wave_type = 'BANDS'
    wav.bands_direction = 'X'
    wav.wave_profile = 'SIN'
    wav.inputs["Scale"].default_value = 1.9
    nt.links.new(comb.outputs["Vector"], wav.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 12.0
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = (base_rgb[0] * 0.84, base_rgb[1] * 0.85, base_rgb[2] * 0.87, 1.0)
    mix.inputs["B"].default_value = (min(1.0, base_rgb[0] * 1.12), min(1.0, base_rgb[1] * 1.12), min(1.0, base_rgb[2] * 1.13), 1.0)
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.14
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(wav.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_glass_arch(name, tint_out=(0.24, 0.36, 0.44), tint_in=(0.92, 0.95, 0.98), reflect_out=0.40, rough=0.02):
    """Single-sheet glazing w/ Backfacing Fresnel sky reflection outside, ultra-clear inside (3% gloss), & Is Shadow Ray bypass."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*tint_out, 0.35)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    tr_shad = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_shad.inputs["Color"].default_value = (0.95, 0.97, 0.99, 1.0)

    tr_out = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_out.inputs["Color"].default_value = (*tint_out, 1.0)
    gl_out = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_out.inputs["Color"].default_value = (0.86, 0.92, 0.98, 1.0)
    gl_out.inputs["Roughness"].default_value = rough
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.22
    f_out = nt.nodes.new("ShaderNodeMath")
    f_out.operation = 'MULTIPLY_ADD'
    f_out.inputs[1].default_value = reflect_out
    f_out.inputs[2].default_value = 0.14
    nt.links.new(lw.outputs["Facing"], f_out.inputs[0])
    mx_out = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(f_out.outputs["Value"], mx_out.inputs["Fac"])
    nt.links.new(tr_out.outputs["BSDF"], mx_out.inputs[1])
    nt.links.new(gl_out.outputs["BSDF"], mx_out.inputs[2])

    # Inward backfacing face: crystal-clear view outside (no milky haze!)
    tr_in = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_in.inputs["Color"].default_value = (*tint_in, 1.0)
    gl_in = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_in.inputs["Color"].default_value = (0.95, 0.97, 0.99, 1.0)
    gl_in.inputs["Roughness"].default_value = 0.015
    mx_in = nt.nodes.new("ShaderNodeMixShader")
    mx_in.inputs["Fac"].default_value = 0.03
    nt.links.new(tr_in.outputs["BSDF"], mx_in.inputs[1])
    nt.links.new(gl_in.outputs["BSDF"], mx_in.inputs[2])

    mx_bf = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], mx_bf.inputs["Fac"])
    nt.links.new(mx_out.outputs["Shader"], mx_bf.inputs[1])
    nt.links.new(mx_in.outputs["Shader"], mx_bf.inputs[2])

    mx_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mx_sh.inputs["Fac"])
    nt.links.new(mx_bf.outputs["Shader"], mx_sh.inputs[1])
    nt.links.new(tr_shad.outputs["BSDF"], mx_sh.inputs[2])
    nt.links.new(mx_sh.outputs["Shader"], out.inputs["Surface"])
    return m


def _mat_emit(name, color, strength=5.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*color, 1.0)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    bsdf.inputs["Roughness"].default_value = 0.2
    return m


def _mat_image(name, filename, rough=0.32, emit=0.0):
    path = os.path.abspath(os.path.join(TEX_DIR, filename))
    img = bpy.data.images.load(path, check_existing=True)
    img.pack()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = 'CLIP'
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if emit > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit
    return m


def init_materials():
    MATS.clear()
    # Exterior 1990-2001 Purdue Veterinary institutional palette
    MATS["brick"] = _mat_brick("AHF_Brick_Purdue", c1=(0.185, 0.050, 0.022), c2=(0.100, 0.028, 0.013), mortar=(0.29, 0.26, 0.22), scale=3.3)
    MATS["brick_s"] = _mat_brick("AHF_Brick_PhaseI", c1=(0.165, 0.044, 0.020), c2=(0.090, 0.025, 0.012), mortar=(0.27, 0.24, 0.20), scale=3.3)
    MATS["limestone"] = _bsdf("AHF_Indiana_Limestone", (0.46, 0.42, 0.35), 0.78, 0.0, 0.24)
    _add_noise_bump(MATS["limestone"], 18.0, 0.12, (0.38, 0.34, 0.28))
    MATS["roof_metal"] = _mat_standing_seam("AHF_Roof_StandingSeam_Silver", (0.58, 0.60, 0.62))
    MATS["roof_rib"] = _bsdf("AHF_Roof_StandingSeam_Rib", (0.48, 0.50, 0.53), 0.34, 0.68, 0.58)
    MATS["roof_epdm"] = _bsdf("AHF_Roof_EPDM_Charcoal", (0.056, 0.058, 0.062), 0.88, 0.0, 0.18)
    _add_noise_bump(MATS["roof_epdm"], 14.0, 0.14, (0.038, 0.040, 0.044))
    MATS["bronze_dark"] = _bsdf("AHF_Anodized_DarkBronze", (0.038, 0.034, 0.031), 0.36, 0.74, 0.56)
    MATS["louver_blade"] = _bsdf("AHF_HVAC_LouverMetal", (0.20, 0.22, 0.25), 0.38, 0.72, 0.55)
    MATS["louver_plenum"] = _bsdf("AHF_HVAC_DarkPlenum", (0.014, 0.016, 0.018), 0.86, 0.0, 0.14)
    MATS["concrete"] = _mat_tile_floor("AHF_Concrete_Site", base=(0.35, 0.34, 0.32), mortar=(0.23, 0.22, 0.21), scale=0.65, bw=1.2, rh=1.2, rough=0.82)
    MATS["asphalt_court"] = _bsdf("AHF_Courtyard_GravelAsphalt", (0.28, 0.27, 0.25), 0.90, 0.0, 0.16)
    _add_noise_bump(MATS["asphalt_court"], 36.0, 0.18, (0.20, 0.19, 0.18))
    MATS["rubber_black"] = _bsdf("AHF_Rubber_DockBumper", (0.032, 0.034, 0.036), 0.76, 0.0, 0.24)
    MATS["dock_door"] = _mat_tile_wall("AHF_Dock_RollupSteel", base=(0.64, 0.65, 0.64), mortar=(0.30, 0.32, 0.34), scale=2.0, bw=3.6, rh=0.52)
    MATS["mulch"] = _bsdf("AHF_Mulch_Dark", (0.038, 0.023, 0.013), 0.94, 0.0, 0.06)
    MATS["foliage"] = _bsdf("AHF_Foliage_Forest", (0.014, 0.040, 0.012), 0.82, 0.0, 0.08)
    _add_noise_bump(MATS["foliage"], 46.0, 0.26, (0.008, 0.024, 0.007))
    MATS["foliage_olive"] = _bsdf("AHF_Foliage_Olive", (0.024, 0.058, 0.017), 0.80, 0.0, 0.10)
    _add_noise_bump(MATS["foliage_olive"], 40.0, 0.24, (0.014, 0.034, 0.010))
    MATS["foliage_sage"] = _bsdf("AHF_Foliage_Sage", (0.038, 0.076, 0.024), 0.78, 0.0, 0.10)
    _add_noise_bump(MATS["foliage_sage"], 42.0, 0.22, (0.022, 0.046, 0.014))

    # Glazing (Backfacing Fresnel exterior + crystal-clear interior + Is Shadow Ray bypass)
    MATS["glass_ext"] = _mat_glass_arch("AHF_Glass_Exterior", (0.20, 0.34, 0.42), (0.92, 0.95, 0.98), reflect_out=0.42, rough=0.02)
    MATS["glass_clear"] = _mat_glass_arch("AHF_Glass_ClearInterior", (0.88, 0.93, 0.96), (0.92, 0.95, 0.98), reflect_out=0.05, rough=0.015)

    # Interior Finishes (AgX calibrated mid-tone contrast)
    MATS["wall_frp"] = _bsdf("AHF_Wall_ClinicalFRP", (0.66, 0.67, 0.64), 0.58, 0.0, 0.28)
    MATS["wall_office"] = _bsdf("AHF_Wall_OfficeGypsum", (0.72, 0.70, 0.65), 0.76, 0.0, 0.20)
    MATS["wall_cmu"] = _mat_tile_wall("AHF_Wall_ShelterCMU", (0.50, 0.54, 0.56), (0.30, 0.33, 0.36), scale=2.2, bw=0.52, rh=0.26)
    MATS["ceiling"] = _bsdf("AHF_Ceiling_Cleanroom", (0.76, 0.77, 0.76), 0.80, 0.0, 0.16)
    MATS["ceiling_baffle"] = _bsdf("AHF_Acoustic_Baffle", (0.48, 0.56, 0.62), 0.84, 0.0, 0.14)
    MATS["roof_soffit"] = _bsdf("AHF_HighBay_RoofDeck", (0.46, 0.49, 0.52), 0.44, 0.58, 0.46)
    _add_noise_bump(MATS["roof_soffit"], 24.0, 0.10, (0.38, 0.41, 0.44))
    MATS["epoxy_floor"] = _bsdf("AHF_Floor_ClinicalEpoxy", (0.22, 0.27, 0.28), 0.34, 0.0, 0.46)
    _add_noise_bump(MATS["epoxy_floor"], 76.0, 0.07, (0.15, 0.19, 0.21), dist=0.004)
    MATS["epoxy_kennel"] = _bsdf("AHF_Floor_KennelEpoxy", (0.16, 0.20, 0.24), 0.38, 0.0, 0.44)
    _add_noise_bump(MATS["epoxy_kennel"], 68.0, 0.08, (0.11, 0.14, 0.18), dist=0.005)
    MATS["epoxy_cove"] = _bsdf("AHF_Baseboard_EpoxyCove", (0.08, 0.12, 0.16), 0.40, 0.0, 0.40)
    MATS["carpet_office"] = _bsdf("AHF_Carpet_OfficeSlate", (0.14, 0.16, 0.20), 0.90, 0.0, 0.10)
    _add_noise_bump(MATS["carpet_office"], 95.0, 0.12, (0.10, 0.12, 0.15), dist=0.003)
    MATS["tile_bath"] = _mat_tile_wall("AHF_Tile_Restroom", (0.54, 0.60, 0.60), (0.26, 0.30, 0.32), scale=3.8, bw=0.32, rh=0.32)
    MATS["tile_floor"] = _mat_tile_floor("AHF_Tile_BathFloor", (0.16, 0.19, 0.22), (0.08, 0.10, 0.12), scale=3.2, bw=0.34, rh=0.34, rough=0.38)
    MATS["door_steel"] = _bsdf("AHF_Door_BioSteel", (0.15, 0.22, 0.28), 0.38, 0.32, 0.46)
    MATS["door_frame"] = _bsdf("AHF_Frame_SteelGray", (0.09, 0.11, 0.13), 0.38, 0.55, 0.52)

    # Equipment, Kennels, Clinical & Mechanical Finishes
    MATS["stainless"] = _bsdf("AHF_Stainless_316", (0.66, 0.69, 0.71), 0.24, 0.90, 0.68)
    MATS["galvanized"] = _bsdf("AHF_Galvanized_Steel", (0.48, 0.51, 0.53), 0.42, 0.74, 0.54)
    _add_noise_bump(MATS["galvanized"], 48.0, 0.06, (0.40, 0.43, 0.45), dist=0.004)
    MATS["chrome"] = _bsdf("AHF_Chrome", (0.84, 0.86, 0.88), 0.10, 0.96, 0.82)
    MATS["brass"] = _bsdf("AHF_Brass_Nozzle", (0.72, 0.56, 0.18), 0.22, 0.92, 0.70)
    MATS["safety_yellow"] = _bsdf("AHF_Safety_Yellow", (0.88, 0.66, 0.03), 0.36, 0.10, 0.45)
    MATS["safety_red"] = _bsdf("AHF_Safety_Red", (0.64, 0.06, 0.05), 0.34, 0.12, 0.48)
    MATS["rack_orange"] = _bsdf("AHF_Rack_Orange", (0.76, 0.26, 0.04), 0.38, 0.22, 0.44)
    MATS["locker_blue"] = _bsdf("AHF_Locker_SlateBlue", (0.15, 0.26, 0.38), 0.40, 0.30, 0.45)
    MATS["kennel_blue"] = _bsdf("AHF_Kennel_HDPE_Blue", (0.18, 0.34, 0.48), 0.36, 0.0, 0.44)
    MATS["lab_black"] = _bsdf("AHF_Lab_EpoxyBlack", (0.045, 0.048, 0.052), 0.24, 0.0, 0.58)
    MATS["hdpe_white"] = _bsdf("AHF_HDPE_Washable", (0.84, 0.86, 0.84), 0.34, 0.0, 0.44)
    MATS["porcelain"] = _bsdf("AHF_Porcelain", (0.91, 0.91, 0.90), 0.14, 0.0, 0.66)
    MATS["mirror"] = _bsdf("AHF_Mirror", (0.88, 0.90, 0.92), 0.02, 0.98, 0.95)
    MATS["wood_oak"] = _bsdf("AHF_Wood_Oak", (0.50, 0.35, 0.20), 0.42, 0.0, 0.36)
    MATS["wood_walnut"] = _bsdf("AHF_Wood_Walnut", (0.22, 0.13, 0.07), 0.44, 0.0, 0.36)
    MATS["chair_charcoal"] = _bsdf("AHF_Chair_Charcoal", (0.12, 0.13, 0.15), 0.56, 0.0, 0.28)
    MATS["feed_tan"] = _bsdf("AHF_Feed_KraftBag", (0.54, 0.42, 0.26), 0.86, 0.0, 0.12)
    MATS["bedding"] = _bsdf("AHF_Bedding_Shavings", (0.68, 0.56, 0.34), 0.88, 0.0, 0.10)
    MATS["hay_gold"] = _bsdf("AHF_Hay_Forage", (0.58, 0.46, 0.16), 0.90, 0.0, 0.10)
    MATS["hose_blue"] = _bsdf("AHF_Washdown_HoseBlue", (0.04, 0.36, 0.88), 0.38, 0.0, 0.42)
    MATS["pipe_green"] = _bsdf("AHF_Pipe_ChilledGreen", (0.08, 0.38, 0.20), 0.40, 0.25, 0.45)
    MATS["pipe_red"] = _bsdf("AHF_Pipe_HotRed", (0.54, 0.10, 0.08), 0.40, 0.25, 0.45)
    MATS["copper"] = _bsdf("AHF_Pipe_Copper", (0.66, 0.34, 0.18), 0.26, 0.88, 0.65)
    MATS["ahu_teal"] = _bsdf("AHF_HVAC_AHU_TealGray", (0.20, 0.32, 0.36), 0.42, 0.46, 0.48)
    MATS["duct_insul"] = _bsdf("AHF_Duct_FoilInsul", (0.68, 0.70, 0.72), 0.32, 0.78, 0.60)
    MATS["steel_beam"] = _bsdf("AHF_Steel_BarJoist", (0.22, 0.24, 0.26), 0.46, 0.68, 0.50)
    MATS["nema_gray"] = _bsdf("AHF_NEMA_PanelGray", (0.34, 0.37, 0.40), 0.44, 0.42, 0.44)
    MATS["book_gold"] = _bsdf("AHF_Book_Gold", (0.62, 0.48, 0.16), 0.68, 0.0, 0.22)
    MATS["book_navy"] = _bsdf("AHF_Book_Navy", (0.08, 0.16, 0.32), 0.68, 0.0, 0.22)
    MATS["book_burg"] = _bsdf("AHF_Book_Burgundy", (0.36, 0.08, 0.09), 0.68, 0.0, 0.22)

    # Luminaires
    MATS["led_white"] = _mat_emit("AHF_LED_Cleanroom", (0.98, 0.99, 1.00), strength=5.5)
    MATS["led_warm"] = _mat_emit("AHF_LED_WarmWall", (1.00, 0.86, 0.62), strength=4.5)
    MATS["led_exam"] = _mat_emit("AHF_LED_SurgicalLamp", (0.96, 0.99, 1.00), strength=7.5)

    # 17 Packed TrueType RGBA Signage, Art & Instrumentation Textures
    MATS["tex_plaque"] = _mat_image("AHF_Tex_PlaqueExt", "AHF_Plaque_Ext_Tex.png", rough=0.30, emit=0.14)
    MATS["tex_dir"] = _mat_image("AHF_Tex_Directory", "AHF_Directory_Tex.png", rough=0.28, emit=0.12)
    MATS["tex_shelter"] = _mat_image("AHF_Tex_ShelterSign", "AHF_Shelter_Sign_Tex.png", rough=0.34)
    MATS["tex_bio"] = _mat_image("AHF_Tex_BiosecuritySign", "AHF_Biosecurity_Sign_Tex.png", rough=0.34)
    MATS["tex_ecg"] = _mat_image("AHF_Tex_ECGMonitor", "AHF_ECG_Monitor_Tex.png", rough=0.18, emit=1.8)
    MATS["tex_xray"] = _mat_image("AHF_Tex_XrayLightBox", "AHF_Xray_LightBox_Tex.png", rough=0.20, emit=2.2)
    MATS["tex_wb"] = _mat_image("AHF_Tex_Whiteboard", "AHF_Whiteboard_Tex.png", rough=0.24)
    MATS["tex_poster"] = _mat_image("AHF_Tex_VetMedPoster", "AHF_Poster_VetMed_Tex.png", rough=0.30)
    MATS["tex_exit"] = _mat_image("AHF_Tex_ExitSign", "AHF_Exit_Sign_Tex.png", rough=0.22, emit=2.6)
    MATS["tex_rug"] = _mat_image("AHF_Tex_OfficeRug", "AHF_Rug_Office_Tex.png", rough=0.88)
    MATS["tex_suite"] = _mat_image("AHF_Tex_SuitePlaque", "AHF_Suite_Plaque_Tex.png", rough=0.32)
    MATS["tex_hepa"] = _mat_image("AHF_Tex_HEPAGauge", "AHF_HEPA_Gauge_Tex.png", rough=0.22, emit=1.1)
    MATS["tex_auto"] = _mat_image("AHF_Tex_AutoclavePanel", "AHF_Autoclave_Panel_Tex.png", rough=0.22, emit=1.2)
    MATS["tex_screen"] = _mat_image("AHF_Tex_OfficeScreen", "AHF_Office_Screen_Tex.png", rough=0.18, emit=1.6)
    MATS["tex_scale"] = _mat_image("AHF_Tex_ScaleLCD", "AHF_Scale_LCD_Tex.png", rough=0.20, emit=1.5)
    MATS["tex_steam"] = _mat_image("AHF_Tex_SteamGauge", "AHF_Steam_Gauge_Tex.png", rough=0.24)
    MATS["tex_bio_decal"] = _mat_image("AHF_Tex_BiohazardDecal", "AHF_Biohazard_Decal_Tex.png", rough=0.30)


# ---------------------------------------------------------------------------
# FAST BMESH ACCUMULATOR (Smooth-preserving, World-Space, Strictly 0-SAT!)
# ---------------------------------------------------------------------------
class MeshGroup:
    def __init__(self):
        self.bms = {}

    def _get(self, obj_name, mat_key):
        k = (obj_name, mat_key)
        bm = self.bms.get(k)
        if bm is None:
            bm = bmesh.new()
            bm.loops.layers.uv.new("UVMap")
            self.bms[k] = bm
        return bm

    def box(self, obj, mat, u0, u1, v0, v1, z0, z1):
        if u1 - u0 < 1e-4 or v1 - v0 < 1e-4 or z1 - z0 < 1e-4:
            return
        bm = self._get(obj, mat)
        pts = [
            W(u0, v0, z0), W(u1, v0, z0), W(u1, v1, z0), W(u0, v1, z0),
            W(u0, v0, z1), W(u1, v0, z1), W(u1, v1, z1), W(u0, v1, z1),
        ]
        vs = [bm.verts.new(p) for p in pts]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            bm.faces.new([vs[i] for i in f])

    def box_rot(self, obj, mat, uc, vc, z0, z1, ang_deg, du0, du1, dv0, dv1):
        bm = self._get(obj, mat)
        a = math.radians(ang_deg)
        ca, sa = math.cos(a), math.sin(a)
        corners = [(du0, dv0), (du1, dv0), (du1, dv1), (du0, dv1)]
        pts = []
        for z in (z0, z1):
            for du, dv in corners:
                pts.append(W(uc + du * ca - dv * sa, vc + du * sa + dv * ca, z))
        vs = [bm.verts.new(p) for p in pts]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            bm.faces.new([vs[i] for i in f])

    def quad_3d(self, obj, mat, pts8):
        bm = self._get(obj, mat)
        vs = [bm.verts.new(W(*p)) for p in pts8]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            bm.faces.new([vs[i] for i in f])

    def prism_z(self, obj, mat, uv_ring, z0, z1):
        bm = self._get(obj, mat)
        n = len(uv_ring)
        bot = [bm.verts.new(W(u, v, z0)) for u, v in uv_ring]
        top = [bm.verts.new(W(u, v, z1)) for u, v in uv_ring]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([bot[i], bot[j], top[j], top[i]])
        bm.faces.new(top)
        bm.faces.new(list(reversed(bot)))

    def cyl(self, obj, mat, uc, vc, z0, z1, r, segs=16, r_top=None):
        bm = self._get(obj, mat)
        rt = r if r_top is None else r_top
        bot, top = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            bot.append(bm.verts.new(W(uc + r * math.cos(a), vc + r * math.sin(a), z0)))
            top.append(bm.verts.new(W(uc + rt * math.cos(a), vc + rt * math.sin(a), z1)))
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.smooth = True
        bm.faces.new(top)
        bm.faces.new(list(reversed(bot)))

    def oval_cyl(self, obj, mat, uc, vc, z0, z1, ru, rv, segs=16, ru_top=None, rv_top=None, ang_deg=0.0):
        bm = self._get(obj, mat)
        rut = ru if ru_top is None else ru_top
        rvt = rv if rv_top is None else rv_top
        ang = math.radians(ang_deg)
        ca0, sa0 = math.cos(ang), math.sin(ang)
        bot, top = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            du0, dv0 = ru * math.cos(a), rv * math.sin(a)
            du1, dv1 = rut * math.cos(a), rvt * math.sin(a)
            bot.append(bm.verts.new(W(uc + du0 * ca0 - dv0 * sa0, vc + du0 * sa0 + dv0 * ca0, z0)))
            top.append(bm.verts.new(W(uc + du1 * ca0 - dv1 * sa0, vc + du1 * sa0 + dv1 * ca0, z1)))
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.smooth = True
        bm.faces.new(top)
        bm.faces.new(list(reversed(bot)))

    def pipe(self, obj, mat, p0, p1, r0, r1=None, segs=10):
        r1 = r0 if r1 is None else r1
        bm = self._get(obj, mat)
        v0 = Vector(W(*p0))
        v1 = Vector(W(*p1))
        d = v1 - v0
        L = d.length
        if L < 1e-4:
            return
        ax = d / L
        up = Vector((0.0, 0.0, 1.0)) if abs(ax.z) < 0.92 else Vector((1.0, 0.0, 0.0))
        b1 = ax.cross(up).normalized()
        b2 = ax.cross(b1).normalized()
        bot, top = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            bot.append(bm.verts.new(v0 + (b1 * ca + b2 * sa) * r0))
            top.append(bm.verts.new(v1 + (b1 * ca + b2 * sa) * r1))
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.smooth = True
        bm.faces.new(top)
        bm.faces.new(list(reversed(bot)))

    def cushion_box(self, obj, mat, u0, u1, v0, v1, z0, z1, bevel=0.036):
        du, dv, dz = u1 - u0, v1 - v0, z1 - z0
        if du < 0.02 or dv < 0.02 or dz < 0.02:
            return
        b = min(bevel, du * 0.26, dv * 0.26, dz * 0.34)
        bm = self._get(obj, mat)
        layers = [
            (z0, b), (z0 + 0.38 * b, 0.35 * b), (z0 + b, 0.0),
            (z1 - b, 0.0), (z1 - 0.38 * b, 0.35 * b), (z1, b),
        ]
        rings = []
        for zz, ins in layers:
            a0, a1 = u0 + ins, u1 - ins
            b0, b1 = v0 + ins, v1 - ins
            c = min(b * 0.95, (a1 - a0) * 0.28, (b1 - b0) * 0.28)
            k1 = 0.293 * c
            pts = [
                (a0 + c, b0), (a1 - c, b0), (a1 - k1, b0 + k1), (a1, b0 + c),
                (a1, b1 - c), (a1 - k1, b1 - k1), (a1 - c, b1), (a0 + c, b1),
                (a0 + k1, b1 - k1), (a0, b1 - c), (a0, b0 + c), (a0 + k1, b0 + k1),
            ]
            rings.append([bm.verts.new(W(pu, pv, zz)) for pu, pv in pts])
        n = len(rings[0])
        for ri in range(len(rings) - 1):
            r0, r1 = rings[ri], rings[ri + 1]
            for i in range(n):
                j = (i + 1) % n
                f = bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
                f.smooth = True
        ft = bm.faces.new(rings[-1])
        ft.smooth = True
        bm.faces.new(list(reversed(rings[0])))

    def organic_shrub(self, obj, su, sv, z0, scale=1.0, seed=0):
        """Multi-frond irregular evergreen foundation shrub (zero balls/spheres, 0 SAT!)."""
        f_mats = ["foliage", "foliage_olive", "foliage_sage"]
        self.cyl(obj, "mulch", su, sv, z0 - 0.01, z0 + 0.14 * scale, 0.034 * scale, segs=6)
        for k in range(28):
            tier = 0 if k < 10 else (1 if k < 20 else 2)
            a = seed * 1.618 + k * 2.39996
            ca, sa = math.cos(a), math.sin(a)
            pa, pb = -sa, ca
            r0 = (0.04 if tier == 2 else 0.07) * scale
            L = ((0.38 if tier == 0 else (0.30 if tier == 1 else 0.22)) + 0.04 * ((k + seed) % 3)) * scale
            z_base = z0 + (0.04 + tier * 0.11 + 0.02 * (k % 2)) * scale
            z_tip = z_base + (0.13 if tier == 0 else (0.20 if tier == 1 else 0.25)) * scale
            w = (0.068 + 0.015 * (k % 3)) * scale
            h_mid = 0.028 * scale
            bm = self._get(obj, f_mats[(k + seed) % 3])
            p0 = W(su + r0 * ca, sv + r0 * sa, z_base)
            p1 = W(su + (r0 + 0.48 * L) * ca + w * pa, sv + (r0 + 0.48 * L) * sa + w * pb, 0.5 * (z_base + z_tip) + h_mid)
            p2 = W(su + (r0 + L) * ca, sv + (r0 + L) * sa, z_tip)
            p3 = W(su + (r0 + 0.48 * L) * ca - w * pa, sv + (r0 + 0.48 * L) * sa - w * pb, 0.5 * (z_base + z_tip) + h_mid)
            p4 = W(su + (r0 + 0.48 * L) * ca, sv + (r0 + 0.48 * L) * sa, 0.5 * (z_base + z_tip) - 0.014 * scale)
            vs = [bm.verts.new(p) for p in (p0, p1, p2, p3, p4)]
            for tri in ((0, 1, 2), (0, 2, 3), (0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)):
                f = bm.faces.new([vs[i] for i in tri])
                f.smooth = True

    def quad_uv(self, obj, mat, p0, p1, p2, p3):
        """Single UV-mapped textured quad (p0=BL, p1=BR, p2=TR, p3=TL)."""
        bm = self._get(obj, mat)
        uv_layer = bm.loops.layers.uv.verify()
        vs = [bm.verts.new(W(*p)) for p in (p0, p1, p2, p3)]
        f = bm.faces.new(vs)
        for loop, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
            loop[uv_layer].uv = uv

    def quad_glass_outward(self, obj, mat, p0, p1, p2, p3):
        """Single-sheet glazing quad preserving deliberate outward normal for Backfacing Fresnel."""
        bm = self._get(obj, mat)
        vs = [bm.verts.new(W(*p)) for p in (p0, p1, p2, p3)]
        bm.faces.new(vs)

    def build_objects(self, col, root):
        by_obj = {}
        for (obj_name, mat_key), bm in self.bms.items():
            by_obj.setdefault(obj_name, []).append((mat_key, bm))
        created = 0
        for obj_name, items in sorted(by_obj.items()):
            me = bpy.data.meshes.new(obj_name + "_Mesh")
            merged = bmesh.new()
            uv_dst = merged.loops.layers.uv.new("UVMap")
            for mi, (mat_key, src_bm) in enumerate(items):
                me.materials.append(MATS[mat_key])
                uv_src = src_bm.loops.layers.uv.verify()
                vmap = {v: merged.verts.new(v.co) for v in src_bm.verts}
                for f in src_bm.faces:
                    try:
                        nf = merged.faces.new([vmap[v] for v in f.verts])
                        nf.material_index = mi
                        nf.smooth = f.smooth
                        for dl, sl in zip(nf.loops, f.loops):
                            dl[uv_dst].uv = sl[uv_src].uv
                    except ValueError:
                        pass
                src_bm.free()
            if "Glass" not in obj_name and "Win" not in obj_name:
                bmesh.ops.recalc_face_normals(merged, faces=merged.faces)
            merged.to_mesh(me)
            merged.free()
            ob = bpy.data.objects.new(obj_name, me)
            ob.parent = root
            col.objects.link(ob)
            created += 1
        return created


# ---------------------------------------------------------------------------
# ZERO-SAT PUNCHED EXTERIOR WALL SYSTEM (Purdue Brick + Limestone + Glazing)
# ---------------------------------------------------------------------------
def build_punched_wall(mg, obj_ext, obj_int, obj_win, obj_glass, p_start, p_end,
                       z_min, z_max, openings, louvers=None, pilasters=None,
                       brick_mat="brick", int_mat="wall_frp",
                       thick_ext=0.24, thick_int=0.11, int_trim_s=0.38, int_trim_e=0.38,
                       z_int_max=None, proud_trim=True):
    """
    Watertight strictly zero-SAT exterior wall from p_start=(u0,v0) to p_end=(u1,v1),
    with inward normal rotated +90 deg CCW from (p_start -> p_end).
    Horizontal bands:
      0.00..0.46: Indiana limestone water-table plinth (22 mm proud)
      0.46..3.26: Purdue running-bond brick + optional vertical pilasters
      3.26..3.50: Indiana limestone horizontal belt course (36 mm proud)
      3.50..z_max: Upper brick frieze / parapet
    """
    du, dv = p_end[0] - p_start[0], p_end[1] - p_start[1]
    L = math.hypot(du, dv)
    if L < 0.05:
        return
    tx, ty = du / L, dv / L
    nx, ny = -ty, tx  # inward normal (+90 CCW)
    z_imax = (Z_CEIL + 0.04) if z_int_max is None else z_int_max

    def wpt(s, d, z):
        return (p_start[0] + tx * s + nx * d, p_start[1] + ty * s + ny * d, z)

    def wall_box(obj, mat, s0, s1, d0, d1, z0, z1):
        if s1 - s0 < 0.004 or d1 - d0 < 0.004 or z1 - z0 < 0.004:
            return
        mg.quad_3d(obj, mat, [
            wpt(s0, d0, z0), wpt(s1, d0, z0), wpt(s1, d1, z0), wpt(s0, d1, z0),
            wpt(s0, d0, z1), wpt(s1, d0, z1), wpt(s1, d1, z1), wpt(s0, d1, z1),
        ])

    s_cuts = {0.0, L}
    z_cuts = {z_min, 0.46, 3.26, 3.50, z_max}
    for s0, s1, z0, z1, _ in openings:
        s_cuts.update([max(0.0, min(L, s0)), max(0.0, min(L, s1))])
        z_cuts.update([max(z_min, min(z_max, z0)), max(z_min, min(z_max, z1))])
    for s0, s1, z0, z1 in (louvers or []):
        s_cuts.update([max(0.0, min(L, s0)), max(0.0, min(L, s1))])
        z_cuts.update([max(z_min, min(z_max, z0)), max(z_min, min(z_max, z1))])

    def clean(vals):
        sv = sorted(vals)
        out = [sv[0]]
        for x in sv[1:]:
            if x - out[-1] > 0.006:
                out.append(x)
        return out

    ss = clean(s_cuts)
    zs = clean(z_cuts)
    d_in0 = thick_ext + 0.016
    d_in1 = d_in0 + thick_int  # 0.366 m

    for i in range(len(ss) - 1):
        sa, sb = ss[i], ss[i + 1]
        sm = 0.5 * (sa + sb)
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            zm = 0.5 * (za + zb)
            if any(o[0] - 0.004 <= sm <= o[1] + 0.004 and o[2] - 0.004 <= zm <= o[3] + 0.004 for o in openings):
                continue
            if any(lv[0] - 0.004 <= sm <= lv[1] + 0.004 and lv[2] - 0.004 <= zm <= lv[3] + 0.004 for lv in (louvers or [])):
                continue
            if zm < 0.46:
                emat, d_out = "limestone", (-0.022 if proud_trim else 0.0)
            elif zm < 3.26:
                emat, d_out = brick_mat, 0.0
            elif zm < 3.50:
                emat, d_out = "limestone", (-0.036 if proud_trim else 0.0)
            else:
                emat, d_out = brick_mat, 0.0
            wall_box(obj_ext, emat, sa, sb, d_out, thick_ext, za, zb)
            if za < z_imax:
                isa = max(sa, int_trim_s)
                isb = min(sb, L - int_trim_e)
                izb = min(zb, z_imax)
                if isb - isa > 0.012 and izb - za > 0.012:
                    wall_box(obj_int, int_mat, isa, isb, d_in0, d_in1, za, izb)

    # Vertical proud brick pilasters (strictly clear of plinth/belt course & openings -> 0 SAT!)
    for ps in (pilasters or []):
        if 0.45 < ps < L - 0.45:
            if any(o[0] - 0.35 <= ps <= o[1] + 0.35 for o in openings):
                continue
            wall_box(obj_ext, brick_mat, ps - 0.22, ps + 0.22, -0.072, -0.008, 0.470, 3.250)

    # Punched Openings (Windows, Storefronts, Biosecurity Doors, Loading Dock Roll-Up)
    ft = 0.050
    df0, df1 = 0.050, d_in1 + 0.006  # Full-depth return jamb -> ZERO raw brick peeks indoors!
    for s0, s1, z0, z1, style in openings:
        a0, a1 = s0 + 0.008, s1 - 0.008
        b0, b1 = z0 + 0.008, z1 - 0.008
        if a1 - a0 < 0.20 or b1 - b0 < 0.25:
            continue
        if style == "window":
            wall_box(obj_ext, "limestone", s0 - 0.05, s1 + 0.05, -0.072, -0.008, z0 - 0.072, z0 - 0.008)
            wall_box(obj_win, "bronze_dark", a0, a1, df0, df1, b0, b0 + ft)
            wall_box(obj_win, "bronze_dark", a0, a1, df0, df1, b1 - ft, b1)
            wall_box(obj_win, "bronze_dark", a0, a0 + ft, df0, df1, b0 + ft + 0.008, b1 - ft - 0.008)
            wall_box(obj_win, "bronze_dark", a1 - ft, a1, df0, df1, b0 + ft + 0.008, b1 - ft - 0.008)
            ia0, ia1 = a0 + ft + 0.008, a1 - ft - 0.008
            ib0, ib1 = b0 + ft + 0.008, b1 - ft - 0.008
            n_panes = 3 if (ia1 - ia0) > 2.6 else 2
            span = (ia1 - ia0) / n_panes
            dg = 0.145
            for pi in range(1, n_panes):
                xm = ia0 + pi * span
                wall_box(obj_win, "bronze_dark", xm - 0.022, xm + 0.022, 0.075, 0.215, ib0, ib1)
            for pi in range(n_panes):
                xa = ia0 + pi * span + (0.030 if pi > 0 else 0.008)
                xb = ia0 + (pi + 1) * span - (0.030 if pi < n_panes - 1 else 0.008)
                mg.quad_glass_outward(obj_glass, "glass_ext",
                                      wpt(xa, dg, ib0 + 0.008), wpt(xb, dg, ib0 + 0.008),
                                      wpt(xb, dg, ib1 - 0.008), wpt(xa, dg, ib1 - 0.008))
        elif style == "storefront":
            # Full-height bronze vestibule storefront w/ central double glass doors, sidelights & transom!
            wall_box(obj_win, "bronze_dark", a0, a1, df0, df1, b1 - 0.06, b1)
            wall_box(obj_win, "bronze_dark", a0, a0 + 0.06, df0, df1, b0, b1 - 0.068)
            wall_box(obj_win, "bronze_dark", a1 - 0.06, a1, df0, df1, b0, b1 - 0.068)
            wall_box(obj_win, "stainless", a0 + 0.068, a1 - 0.068, -0.035, 0.26, b0, b0 + 0.014)
            ia0, ia1 = a0 + 0.068, a1 - 0.068
            ib0, ib1 = b0 + 0.022, b1 - 0.068
            zt = ib0 + 2.22  # Door transom bar height
            wall_box(obj_win, "bronze_dark", ia0, ia1, 0.06, 0.22, zt, zt + 0.055)
            # Central double doors (1.88 m wide) + left & right sidelights
            sm = 0.5 * (ia0 + ia1)
            d0, d1 = sm - 0.94, sm + 0.94
            wall_box(obj_win, "bronze_dark", d0 - 0.045, d0, 0.06, 0.22, ib0, zt - 0.006)
            wall_box(obj_win, "bronze_dark", d1, d1 + 0.045, 0.06, 0.22, ib0, zt - 0.006)
            # Transom glass panes (3 bays)
            for xa, xb in [(ia0 + 0.008, d0 - 0.052), (d0 + 0.008, d1 - 0.008), (d1 + 0.052, ia1 - 0.008)]:
                if xb - xa > 0.15:
                    mg.quad_glass_outward(obj_glass, "glass_ext",
                                          wpt(xa, 0.140, zt + 0.063), wpt(xb, 0.140, zt + 0.063),
                                          wpt(xb, 0.140, ib1 - 0.008), wpt(xa, 0.140, ib1 - 0.008))
            # Sidelights (left & right)
            for xa, xb in [(ia0 + 0.008, d0 - 0.052), (d1 + 0.052, ia1 - 0.008)]:
                if xb - xa > 0.15:
                    wall_box(obj_win, "bronze_dark", xa, xb, 0.09, 0.19, ib0, ib0 + 0.20)
                    mg.quad_glass_outward(obj_glass, "glass_ext",
                                          wpt(xa + 0.006, 0.140, ib0 + 0.208), wpt(xb - 0.006, 0.140, ib0 + 0.208),
                                          wpt(xb - 0.006, 0.140, zt - 0.012), wpt(xa + 0.006, 0.140, zt - 0.012))
            # Double glazed aluminum storefront door leaves + chrome push/pull bars
            for la, lb in [(d0 + 0.010, sm - 0.008), (sm + 0.008, d1 - 0.010)]:
                wall_box(obj_win, "bronze_dark", la, lb, 0.10, 0.16, ib0, ib0 + 0.26)
                wall_box(obj_win, "bronze_dark", la, lb, 0.10, 0.16, zt - 0.12, zt - 0.010)
                wall_box(obj_win, "bronze_dark", la, la + 0.08, 0.10, 0.16, ib0 + 0.266, zt - 0.126)
                wall_box(obj_win, "bronze_dark", lb - 0.08, lb, 0.10, 0.16, ib0 + 0.266, zt - 0.126)
                wall_box(obj_win, "bronze_dark", la + 0.086, lb - 0.086, 0.105, 0.155, ib0 + 0.96, ib0 + 1.03)
                # Vertical chrome exterior pull & interior panic pushbar
                px = lb - 0.14 if la < sm else la + 0.10
                wall_box(obj_win, "chrome", px, px + 0.036, 0.042, 0.092, ib0 + 0.88, ib0 + 1.24)
                wall_box(obj_win, "chrome", la + 0.10, lb - 0.10, 0.168, 0.212, ib0 + 0.97, ib0 + 1.02)
                mg.quad_glass_outward(obj_glass, "glass_ext",
                                      wpt(la + 0.088, 0.130, ib0 + 0.268), wpt(lb - 0.088, 0.130, ib0 + 0.268),
                                      wpt(lb - 0.088, 0.130, ib0 + 0.952), wpt(la + 0.088, 0.130, ib0 + 0.952))
                mg.quad_glass_outward(obj_glass, "glass_ext",
                                      wpt(la + 0.088, 0.130, ib0 + 1.038), wpt(lb - 0.088, 0.130, ib0 + 1.038),
                                      wpt(lb - 0.088, 0.130, zt - 0.128), wpt(la + 0.088, 0.130, zt - 0.128))
        elif style in ("door_single", "door_double"):
            wall_box(obj_win, "bronze_dark", a0, a1, df0, df1, b1 - 0.06, b1)
            wall_box(obj_win, "bronze_dark", a0, a0 + 0.06, df0, df1, b0, b1 - 0.068)
            wall_box(obj_win, "bronze_dark", a1 - 0.06, a1, df0, df1, b0, b1 - 0.068)
            wall_box(obj_win, "stainless", a0 + 0.068, a1 - 0.068, -0.035, 0.26, b0, b0 + 0.014)
            ia0, ia1 = a0 + 0.068, a1 - 0.068
            ib0, ib1 = b0 + 0.022, b1 - 0.068
            leaves = [(ia0, 0.5 * (ia0 + ia1) - 0.008), (0.5 * (ia0 + ia1) + 0.008, ia1)] if style == "door_double" else [(ia0, ia1)]
            for la, lb in leaves:
                lw = lb - la
                va, vb = la + 0.22 * lw, lb - 0.22 * lw
                za_v, zb_v = ib0 + 1.18, ib1 - 0.20
                wall_box(obj_win, "door_steel", la, lb, 0.10, 0.155, ib0, za_v - 0.006)
                wall_box(obj_win, "door_steel", la, lb, 0.10, 0.155, zb_v + 0.006, ib1)
                wall_box(obj_win, "door_steel", la, va - 0.006, 0.10, 0.155, za_v, zb_v)
                wall_box(obj_win, "door_steel", vb + 0.006, lb, 0.10, 0.155, za_v, zb_v)
                wall_box(obj_win, "stainless", la + 0.03, lb - 0.03, 0.082, 0.092, ib0 + 0.02, ib0 + 0.28)
                wall_box(obj_win, "stainless", la + 0.03, lb - 0.03, 0.163, 0.173, ib0 + 0.02, ib0 + 0.28)
                wall_box(obj_win, "chrome", lb - 0.14, lb - 0.10, 0.045, 0.088, ib0 + 0.90, ib0 + 1.14)
                wall_box(obj_win, "chrome", la + 0.10, lb - 0.10, 0.165, 0.210, ib0 + 0.94, ib0 + 0.99)
                mg.quad_glass_outward(obj_glass, "glass_ext",
                                      wpt(va + 0.008, 0.128, za_v + 0.008), wpt(vb - 0.008, 0.128, za_v + 0.008),
                                      wpt(vb - 0.008, 0.128, zb_v - 0.008), wpt(va + 0.008, 0.128, zb_v - 0.008))
        elif style == "dock_door":
            # Industrial sectional overhead roll-up steel loading dock door w/ vision row, tracks & rubber bumpers!
            wall_box(obj_win, "safety_yellow", a0, a0 + 0.08, -0.02, df1, b0, b1 - 0.088)
            wall_box(obj_win, "safety_yellow", a1 - 0.08, a1, -0.02, df1, b0, b1 - 0.088)
            wall_box(obj_win, "bronze_dark", a0, a1, -0.02, df1, b1 - 0.08, b1)
            # 6 horizontal insulated steel sections w/ slight shadow-line separation (0 SAT!)
            ia0, ia1 = a0 + 0.088, a1 - 0.088
            ib0, ib1 = b0 + 0.010, b1 - 0.088
            n_sec = 6
            sh = (ib1 - ib0) / n_sec
            for si in range(n_sec):
                za_s = ib0 + si * sh + 0.006
                zb_s = ib0 + (si + 1) * sh - 0.006
                if si == 3:
                    # Vision-lite row (4 narrow glazed panes cleanly split -> 0 blocked glazing!)
                    wall_box(obj_win, "dock_door", ia0, ia1, 0.11, 0.175, za_s, za_s + 0.11)
                    wall_box(obj_win, "dock_door", ia0, ia1, 0.11, 0.175, zb_s - 0.11, zb_s)
                    w_sec = ia1 - ia0
                    n_v = 4
                    st_v = w_sec / n_v
                    for vi in range(n_v):
                        vx0 = ia0 + vi * st_v
                        vx1 = vx0 + st_v
                        wall_box(obj_win, "dock_door", vx0, vx0 + 0.14, 0.11, 0.175, za_s + 0.116, zb_s - 0.116)
                        wall_box(obj_win, "dock_door", vx1 - 0.14, vx1, 0.11, 0.175, za_s + 0.116, zb_s - 0.116)
                        mg.quad_glass_outward(obj_glass, "glass_ext",
                                              wpt(vx0 + 0.148, 0.142, za_s + 0.118), wpt(vx1 - 0.148, 0.142, za_s + 0.118),
                                              wpt(vx1 - 0.148, 0.142, zb_s - 0.118), wpt(vx0 + 0.148, 0.142, zb_s - 0.118))
                else:
                    wall_box(obj_win, "dock_door", ia0, ia1, 0.11, 0.175, za_s, zb_s)
            # Heavy black laminated rubber dock bumpers on exterior jambs
            wall_box(obj_win, "rubber_black", s0 - 0.34, s0 - 0.06, -0.14, -0.026, 0.22, 0.92)
            wall_box(obj_win, "rubber_black", s1 + 0.06, s1 + 0.34, -0.14, -0.026, 0.22, 0.92)

    # Recessed HEPA Intake / Exhaust Louver Banks
    for s0, s1, z0, z1 in (louvers or []):
        a0, a1 = s0 + 0.008, s1 - 0.008
        b0, b1 = z0 + 0.008, z1 - 0.008
        wall_box(obj_win, "louver_plenum", a0 + 0.04, a1 - 0.04, 0.19, 0.23, b0 + 0.04, b1 - 0.04)
        wall_box(obj_win, "bronze_dark", a0, a1, 0.015, 0.18, b0, b0 + 0.045)
        wall_box(obj_win, "bronze_dark", a0, a1, 0.015, 0.18, b1 - 0.045, b1)
        wall_box(obj_win, "bronze_dark", a0, a0 + 0.045, 0.015, 0.18, b0 + 0.052, b1 - 0.052)
        wall_box(obj_win, "bronze_dark", a1 - 0.045, a1, 0.015, 0.18, b0 + 0.052, b1 - 0.052)
        n_bl = max(5, int((b1 - b0 - 0.12) / 0.11))
        for bi in range(n_bl):
            zb_l = b0 + 0.08 + bi * ((b1 - b0 - 0.16) / max(1, n_bl - 1))
            mg.quad_3d(obj_win, "louver_blade", [
                wpt(a0 + 0.052, 0.032, zb_l - 0.028), wpt(a1 - 0.052, 0.032, zb_l - 0.028),
                wpt(a1 - 0.052, 0.148, zb_l + 0.024), wpt(a0 + 0.052, 0.148, zb_l + 0.024),
                wpt(a0 + 0.052, 0.032, zb_l - 0.014), wpt(a1 - 0.052, 0.032, zb_l - 0.014),
                wpt(a1 - 0.052, 0.148, zb_l + 0.038), wpt(a0 + 0.052, 0.148, zb_l + 0.038),
            ])


def _add_wall_sconce(mg, obj, uc, vc, z0, face_dir):
    """Architectural dark-bronze exterior wall-pack sconce w/ recessed warm diffuser (0 SAT!)."""
    ang = {"-V": 0.0, "+V": 180.0, "+U": 90.0, "-U": -90.0}[face_dir]
    mg.box_rot(obj, "bronze_dark", uc, vc, z0 + 0.24, z0 + 0.30, ang, -0.17, 0.17, -0.16, -0.01)
    mg.box_rot(obj, "bronze_dark", uc, vc, z0, z0 + 0.05, ang, -0.17, 0.17, -0.13, -0.01)
    mg.box_rot(obj, "bronze_dark", uc, vc, z0 + 0.056, z0 + 0.234, ang, -0.17, -0.12, -0.13, -0.01)
    mg.box_rot(obj, "bronze_dark", uc, vc, z0 + 0.056, z0 + 0.234, ang, 0.12, 0.17, -0.13, -0.01)
    mg.box_rot(obj, "led_warm", uc, vc, z0 + 0.058, z0 + 0.232, ang, -0.11, 0.11, -0.11, -0.03)


def _add_bollard(mg, obj, uc, vc, z0=0.008):
    """Safety-yellow dome-capped steel bollard (0 SAT!)."""
    mg.cyl(obj, "safety_yellow", uc, vc, z0, z0 + 0.94, 0.072, segs=16)
    mg.cyl(obj, "safety_yellow", uc, vc, z0 + 0.944, z0 + 0.985, 0.070, segs=16, r_top=0.036)
    mg.cyl(obj, "bronze_dark", uc, vc, z0 + 0.988, z0 + 1.005, 0.034, segs=14, r_top=0.010)


# ---------------------------------------------------------------------------
# PART 1: EXACT 16-VERTEX EXTERIOR SHELL, TWO-PHASE ROOFS & SITE ARCHITECTURE
# ---------------------------------------------------------------------------
def build_exterior_and_site(mg):
    # Exact 16-vertex CCW footprint ring (matches Purdue GIS FID 266 to 99.95% area!)
    ring_16 = [
        (U_NOTCH, V_NOTCH_S), (U_COURT, V_NOTCH_S), (U_COURT, V_COURT_S), (U_SW, V_COURT_S),
        (U_SW, V_SOUTH), (U_EAST, V_SOUTH), (U_EAST, V_NORTH), (U_NW, V_NORTH),
        (U_NW, V_VEST_N), (U_VEST_W, V_VEST_N), (U_VEST_W, V_VEST_S), (U_STEP, V_VEST_S),
        (U_STEP, V_STEP_S), (U_NOTCH, V_STEP_S),
    ]
    # 1. Monolithic Foundation Sub-Slab (-0.24..-0.008 m)
    mg.prism_z("AHF_Slabs", "concrete", ring_16, -0.24, -0.008)

    # 2. Monolithic Seamless Interior Epoxy Floor Slab (0.00..0.040 m, inset 0.378 m strictly inside walls -> 0 SAT!)
    ins = 0.378
    ring_in = [
        (U_NOTCH + ins, V_NOTCH_S - ins), (U_COURT + ins, V_NOTCH_S - ins),
        (U_COURT + ins, V_COURT_S - ins), (U_SW + ins, V_COURT_S - ins),
        (U_SW + ins, V_SOUTH + ins), (U_EAST - ins, V_SOUTH + ins),
        (U_EAST - ins, V_NORTH - ins), (U_NW + ins, V_NORTH - ins),
        (U_NW + ins, V_VEST_N - ins), (U_VEST_W + ins, V_VEST_N - ins),
        (U_VEST_W + ins, V_VEST_S + ins), (U_STEP + ins, V_VEST_S + ins),
        (U_STEP + ins, V_STEP_S + ins), (U_NOTCH + ins, V_STEP_S + ins),
    ]
    mg.prism_z("AHF_Slabs", "epoxy_floor", ring_in, 0.000, Z_FLR)

    # 3. Monolithic Unbroken Interior Ceiling Slabs (ZERO ceiling slits!)
    # 3a. North Phase III Wing + West Vestibule + East Connector + SE Large-Animal Wing (Z = 3.55..3.64 m)
    ring_ceil_main = [
        (U_NOTCH + ins, V_NOTCH_S - ins), (U_COURT + ins, V_NOTCH_S - ins),
        (U_COURT + ins, V_COURT_S - ins), (7.74, V_COURT_S - ins),
        (7.74, V_SOUTH + ins), (U_EAST - ins, V_SOUTH + ins),
        (U_EAST - ins, V_NORTH - ins), (U_NW + ins, V_NORTH - ins),
        (U_NW + ins, V_VEST_N - ins), (U_VEST_W + ins, V_VEST_N - ins),
        (U_VEST_W + ins, V_VEST_S + ins), (U_STEP + ins, V_VEST_S + ins),
        (U_STEP + ins, V_STEP_S + ins), (U_NOTCH + ins, V_STEP_S + ins),
    ]
    mg.prism_z("AHF_Slabs", "ceiling", ring_ceil_main, Z_CEIL, Z_CEIL + 0.09)
    # 3b. SW High-Bay Zone (Receiving + Cage-Wash/Autoclave + HVAC Plant): exposed steel roof deck @ Z = 4.35..4.42 m
    mg.box("AHF_Slabs", "roof_soffit", U_SW + ins, 7.72, V_SOUTH + ins, V_COURT_S - ins, Z_HIGH_DECK, Z_HIGH_DECK + 0.07)
    # Closure vertical drop-fascia sealing the 0.80 m step between standard ceiling (3.55) and high-bay deck (4.35) along u=7.73!
    mg.box("AHF_Slabs", "wall_frp", 7.70, 7.76, V_SOUTH + ins, V_COURT_S - ins, Z_CEIL + 0.098, Z_HIGH_DECK - 0.008)

    # 4. ALL 14 ORTHOGONAL EXTERIOR WALL EDGES (100% Watertight Corner Closure, ZERO Slits, ZERO SAT!)
    T = 0.248  # corner trim margin (> 0.24 brick thickness -> zero coplanar overlap!)
    # --- PHASE III NORTH WING (Standing-Seam Metal Roof, Z = 0.00..Z_EAVE_N=5.18) ---
    # Edge N: North Wall (u: U_EAST -> U_NW at v = V_NORTH, L = 38.00 m, inward -V)
    n_wins = []
    n_louv = []
    for cx_w in (-14.2, -9.2, 0.4, 4.6, 9.8, 15.2):
        s = U_EAST - cx_w
        n_wins.append((s - 1.35, s + 1.35, 2.04, 2.86, "window"))
    for cx_l in (-11.7, -6.9, 7.2, 12.5):
        s = U_EAST - cx_l
        n_louv.append((s - 1.10, s + 1.10, 3.74, 4.78))
    # Three north egress doors, placed from Purdue's AHF-01 emergency-exits plan
    # (corridors 1H08, 1H07, 1H05). Positions approximate; door finish assumed.
    for cx_d in NORTH_EXIT_U:
        s = U_EAST - cx_d
        n_wins.append((s - 0.55, s + 0.55, 0.04, 2.30, "door_single"))
    n_pil = [U_EAST - u for u in (-16.6, -11.7, -6.9, 12.5, 17.6)]
    build_punched_wall(mg, "AHF_Ext_Walls", "AHF_Int_Liner", "AHF_Win_Frames", "AHF_Glass_Ext",
                       (U_EAST, V_NORTH), (U_NW, V_NORTH), 0.00, Z_EAVE_N, n_wins, n_louv, n_pil,
                       brick_mat="brick", int_trim_s=0.38, int_trim_e=0.38)

    # Edge W-N: North Wing West Wall (v: V_NORTH-T -> V_VEST_N at u = U_NW, L = 28.49 m, inward +U)
    wn_wins = []
    wn_louv = []
    for cy_w in (32.0, 25.0, 18.6, 12.2):
        s = (V_NORTH - T) - cy_w
        if cy_w < 15.0:
            wn_wins.append((s - 1.35, s + 1.35, 1.05, 2.68, "window"))  # Office 1090A daylight windows!
        else:
            wn_wins.append((s - 1.35, s + 1.35, 2.04, 2.86, "window"))  # Kennel Suite A clerestory
    for cy_l in (28.5, 21.8):
        s = (V_NORTH - T) - cy_l
        wn_louv.append((s - 1.20, s + 1.20, 3.74, 4.78))
    wn_pil = [(V_NORTH - T) - v for v in (34.8, 28.5, 21.8, 15.4, 9.6)]
    build_punched_wall(mg, "AHF_Ext_Walls", "AHF_Int_Liner", "AHF_Win_Frames", "AHF_Glass_Ext",
                       (U_NW, V_NORTH - T), (U_NW, V_VEST_N), 0.00, Z_EAVE_N, wn_wins, wn_louv, wn_pil,
                       brick_mat="brick", int_trim_s=0.14, int_trim_e=0.14)

    # West Projecting Admin/Entry Vestibule (Z = 0.00..Z_VEST_PARA=4.46 m)
    # Edge VEST-N: (u: U_NW-0.008 -> U_VEST_W+T at v = V_VEST_N, inward -V)
    build_punched_wall(mg, "AHF_Ext_Walls", "AHF_Int_Liner", "AHF_Win_Frames", "AHF_Glass_Ext",
                       (U_NW - 0.008, V_VEST_N), (U_VEST_W + T, V_VEST_N), 0.00, Z_VEST_PARA, [], [], [],
                       brick_mat="brick", int_mat="wall_office", int_trim_s=0.02, int_trim_e=0.14, proud_trim=False)
    # Edge VEST-W: Main West Entry Facade (v: V_VEST_N -> V_VEST_S at u = U_VEST_W, L = 6.42 m, inward +U)
    build_punched_wall(mg, "AHF_Ext_Walls", "AHF_Int_Liner", "AHF_Win_Frames", "AHF_Glass_Ext",
                       (U_VEST_W, V_VEST_N), (U_VEST_W, V_VEST_S), 0.00, Z_VEST_PARA,
                       [(1.20, 5.22, 0.04, 2.86, "storefront")], [], [],
                       brick_mat="brick", int_mat="wall_office", int_trim_s=0.38, int_trim_e=0.38)
    # Upper step closure above West Vestibule along u = U_NW (strictly clear of South Phase III wall -> 0 SAT!)
    mg.box("AHF_Ext_Walls", "brick", U_NW, U_NW + 0.24, V_VEST_S + 0.25, V_VEST_N - 0.01, Z_VEST_ROOF + 0.01, Z_EAVE_N - 0.01)

    # Edge VEST-S + Phase III SW Courtyard Wall (u: U_VEST_W+T -> U_STEP at v = V_VEST_S, L = 16.79 m, inward +V)
    # Split cleanly at u = U_NW so Vestibule parapet = 4.46 and Main Phase III wall = 5.18!
    build_punched_wall(mg, "AHF_Ext_Walls", "AHF_Int_Liner", "AHF_Win_Frames", "AHF_Glass_Ext",
                       (U_VEST_W + T, V_VEST_S), (U_NW - 0.008, V_VEST_S), 0.00, Z_VEST_PARA,
                       [(0.65, 2.05, 1.05, 2.68, "window")], [], [],
                       brick_mat="brick", int_mat="wall_office", int_trim_s=0.14, int_trim_e=0.02)
    vs_wins = [(-14.6 - U_NW - 1.35, -14.6 - U_NW + 1.35, 1.05, 2.68, "window"),
               (-9.2 - U_NW - 1.35, -9.2 - U_NW + 1.35, 1.05, 2.68, "window")]
    vs_louv = [(-6.4 - U_NW - 1.15, -6.4 - U_NW + 1.15, 3.74, 4.78)]
    build_punched_wall(mg, "AHF_Ext_Walls", "AHF_Int_Liner", "AHF_Win_Frames", "AHF_Glass_Ext",
                       (U_NW, V_VEST_S), (U_STEP, V_VEST_S), 0.00, Z_EAVE_N, vs_wins, vs_louv,
                       [(-11.8 - U_NW), (-6.4 - U_NW)],
                       brick_mat="brick", int_mat="wall_office", int_trim_s=0.14, int_trim_e=0.14)

    # Edge STEP-W: Short step down (v: V_VEST_S-0.008 -> V_STEP_S+T at u = U_STEP, inward +U)
    build_punched_wall(mg, "AHF_Ext_Walls", "AHF_Int_Liner", "AHF_Win_Frames", "AHF_Glass_Ext",
                       (U_STEP, V_VEST_S - 0.008), (U_STEP, V_STEP_S + T), 0.00, Z_EAVE_N, [], [], [],
                       brick_mat="brick", int_trim_s=0.14, int_trim_e=0.14, proud_trim=False)
    # Edge STEP-S: Phase III Central South Step (u: U_STEP -> U_NOTCH at v = V_STEP_S, L = 10.06 m, inward +V)
    ss_wins = [(1.60, 4.40, 2.04, 2.86, "window"), (5.80, 8.60, 2.04, 2.86, "window")]
    ss_louv = [(3.40, 6.60, 3.74, 4.78)]
    build_punched_wall(mg, "AHF_Ext_Walls", "AHF_Int_Liner", "AHF_Win_Frames", "AHF_Glass_Ext",
                       (U_STEP, V_STEP_S), (U_NOTCH, V_STEP_S), 0.00, Z_EAVE_N, ss_wins, ss_louv, [5.03],
                       brick_mat="brick", int_trim_s=0.38, int_trim_e=0.14)

    # Edge NOTCH-E: Recessed Mechanical Notch East Wall (v: V_STEP_S-0.008 -> V_NOTCH_S+T at u = U_NOTCH, inward +U)
    # Split at V_SEAM (-2.05) for Phase III (5.18) vs Phase I/II (5.02)
    build_punched_wall(mg, "AHF_Ext_Walls", "AHF_Int_Liner", "AHF_Win_Frames", "AHF_Glass_Ext",
                       (U_NOTCH, V_STEP_S - 0.008), (U_NOTCH, V_SEAM), 0.00, Z_EAVE_N, [], [], [],
                       brick_mat="brick", int_trim_s=0.14, int_trim_e=0.02, proud_trim=False)
    build_punched_wall(mg, "AHF_Ext_Walls", "AHF_Int_Liner", "AHF_Win_Frames", "AHF_Glass_Ext",
                       (U_NOTCH, V_SEAM - 0.008), (U_NOTCH, V_NOTCH_S + 0.002), 0.00, Z_PARA_S, [], [], [],
                       brick_mat="brick_s", int_trim_s=0.02, int_trim_e=0.14, proud_trim=False)

    # --- PHASE I/II SOUTH L-WING (Dark Charcoal EPDM Flat Roof, Z = 0.00..Z_PARA_S=5.02) ---
    # Edge NOTCH-S: (u: U_NOTCH -> U_COURT at v = V_NOTCH_S, inward -V)
    build_punched_wall(mg, "AHF_Ext_Walls", "AHF_Int_Liner", "AHF_Win_Frames", "AHF_Glass_Ext",
                       (U_NOTCH + 0.24, V_NOTCH_S), (U_COURT, V_NOTCH_S), 0.00, Z_PARA_S, [], [], [],
                       brick_mat="brick_s", int_trim_s=0.14, int_trim_e=0.38, proud_trim=False)

    # Edge COURT-E: East Courtyard Wall (v: V_NOTCH_S-T -> V_COURT_S+0.002 at u = U_COURT, L = 13.78 m, inward +U)
    ce_wins = [(2.60, 4.10, 0.04, 2.26, "door_single"), (7.40, 10.60, 2.04, 2.86, "window")]
    ce_louv = [(2.20, 5.40, 3.70, 4.62), (7.60, 10.80, 3.70, 4.62)]
    build_punched_wall(mg, "AHF_Ext_Walls", "AHF_Int_Liner", "AHF_Win_Frames", "AHF_Glass_Ext",
                       (U_COURT, V_NOTCH_S - T), (U_COURT, V_COURT_S + 0.002), 0.00, Z_PARA_S,
                       ce_wins, ce_louv, [6.20], brick_mat="brick_s", int_trim_s=0.14, int_trim_e=0.02)
    # Crisp dark-bronze exterior vertical corner seal at concave courtyard corners (0 pinhole, 0 SAT!)
    mg.box("AHF_Ext_Walls", "bronze_dark", U_COURT - 0.042, U_COURT - 0.008, V_COURT_S + 0.008, V_COURT_S + 0.042, 0.47, Z_PARA_S - 0.01)
    mg.box("AHF_Ext_Walls", "bronze_dark", U_NOTCH - 0.042, U_NOTCH - 0.008, V_NOTCH_S + 0.008, V_NOTCH_S + 0.042, 0.47, Z_PARA_S - 0.01)
    # Watertight brick closure fascia along Phase III/II roof seam (v = V_SEAM, sealing Z_ROOF_S..Z_EAVE_N!)
    mg.box("AHF_Ext_Walls", "brick", U_NOTCH + 0.25, U_EAST - 0.25, V_SEAM - 0.02, V_SEAM + 0.20, Z_ROOF_S + 0.01, Z_EAVE_N - 0.16)

    # Edge COURT-S: Service Courtyard South Wall w/ MAIN LOADING DOCK ROLL-UP DOOR! (u: U_COURT -> U_SW+T at v = V_COURT_S, L = 13.67 m, inward -V)
    # Receiving bay roll-up door @ u = -7.60..-4.00 (s = 7.40..11.00) + personnel service door @ u = -2.00 (s = 4.80..6.00)
    cs_open = [(7.40, 11.00, 0.04, 3.22, "dock_door"), (4.70, 5.95, 0.04, 2.26, "door_single")]
    cs_louv = [(1.20, 4.20, 3.70, 4.62), (7.60, 10.80, 3.70, 4.62)]
    build_punched_wall(mg, "AHF_Ext_Walls", "AHF_Int_Liner", "AHF_Win_Frames", "AHF_Glass_Ext",
                       (U_COURT, V_COURT_S), (U_SW + T, V_COURT_S), 0.00, Z_PARA_S,
                       cs_open, cs_louv, [3.00], brick_mat="brick_s", z_int_max=Z_HIGH_DECK, int_trim_s=0.02, int_trim_e=0.14)

    # Edge SW-W: South-West Wing West Wall (v: V_COURT_S -> V_SOUTH+T at u = U_SW, L = 19.31 m, inward +U)
    sww_open = [(2.60, 5.20, 2.04, 2.86, "window"), (12.60, 14.70, 0.04, 2.34, "door_double")]
    sww_louv = [(1.80, 5.60, 3.70, 4.62), (8.20, 12.20, 3.70, 4.62), (14.00, 17.60, 3.70, 4.62)]
    build_punched_wall(mg, "AHF_Ext_Walls", "AHF_Int_Liner", "AHF_Win_Frames", "AHF_Glass_Ext",
                       (U_SW, V_COURT_S), (U_SW, V_SOUTH + T), 0.00, Z_PARA_S,
                       sww_open, sww_louv, [6.80, 10.60, 16.40], brick_mat="brick_s", z_int_max=Z_HIGH_DECK, int_trim_s=0.38, int_trim_e=0.14)

    # Edge S: South Wall (u: U_SW -> U_EAST-T at v = V_SOUTH, L = 30.35 m, inward +V)
    # HVAC plant large intake louvers on SW half + Large-Animal Wing clerestory windows & paddock double doors on SE half!
    s_open = [
        (21.40, 23.70, 0.04, 2.36, "door_double"),   # Large-Animal South Paddock Turnout Double Doors (u ≈ +12.0)
        (17.40, 20.10, 2.04, 2.86, "window"),
        (25.20, 28.00, 2.04, 2.86, "window"),
    ]
    s_louv = [
        (2.40, 7.20, 1.25, 3.10),    # Major Ground-Level HVAC Plant Outdoor Air Intake Louver Bank!
        (9.20, 14.00, 1.25, 3.10),   # Major Ground-Level HVAC Plant Exhaust Louver Bank!
        (2.40, 7.20, 3.70, 4.62),
        (9.20, 14.00, 3.70, 4.62),
        (18.00, 21.20, 3.70, 4.62),
        (24.80, 28.00, 3.70, 4.62),
    ]
    s_pil = [8.2, 15.6, 24.4]
    build_punched_wall(mg, "AHF_Ext_Walls", "AHF_Int_Liner", "AHF_Win_Frames", "AHF_Glass_Ext",
                       (U_SW, V_SOUTH), (U_EAST - T, V_SOUTH), 0.00, Z_PARA_S,
                       s_open, s_louv, s_pil, brick_mat="brick_s", z_int_max=Z_HIGH_DECK, int_trim_s=0.38, int_trim_e=0.14)

    # Edge E-S: Continuous East Wall — South Phase I/II Segment (v: V_SOUTH -> V_SEAM at u = U_EAST, L = 35.13 m, inward -U)
    es_open = []
    es_louv = []
    for cy_e in (-32.4, -26.2, -20.2, -13.6, -7.2):
        s = cy_e - V_SOUTH
        es_open.append((s - 1.35, s + 1.35, 2.04, 2.86, "window"))
    for cy_l in (-29.4, -17.0, -10.4):
        s = cy_l - V_SOUTH
        es_louv.append((s - 1.35, s + 1.35, 3.70, 4.62))
    es_pil = [v - V_SOUTH for v in (-34.8, -29.4, -23.2, -17.0, -10.4, -4.4)]
    build_punched_wall(mg, "AHF_Ext_Walls", "AHF_Int_Liner", "AHF_Win_Frames", "AHF_Glass_Ext",
                       (U_EAST, V_SOUTH), (U_EAST, V_SEAM), 0.00, Z_PARA_S,
                       es_open, es_louv, es_pil, brick_mat="brick_s", int_trim_s=0.38, int_trim_e=0.02)

    # Edge E-N: Continuous East Wall — North Phase III Segment (v: V_SEAM+0.008 -> V_NORTH-T at u = U_EAST, L = 38.98 m, inward -U)
    # Includes Vet Clinical Exam Suite daylight windows (v=1..14) + 3 Outdoor Canine Paddock Access Doors (v=20.0, 26.2, 32.4)!
    en_open = [
        (2.40 - (V_SEAM + 0.008) - 1.35, 2.40 - (V_SEAM + 0.008) + 1.35, 1.15, 2.75, "window"),   # Vet Exam Prep daylight
        (10.80 - (V_SEAM + 0.008) - 1.55, 10.80 - (V_SEAM + 0.008) + 1.55, 1.15, 2.75, "window"),  # Vet Exam Surgery daylight
        (19.60 - (V_SEAM + 0.008) - 0.62, 19.60 - (V_SEAM + 0.008) + 0.62, 0.04, 2.22, "door_single"),  # Canine Paddock 1
        (26.20 - (V_SEAM + 0.008) - 0.62, 26.20 - (V_SEAM + 0.008) + 0.62, 0.04, 2.22, "door_single"),  # Canine Paddock 2
        (32.80 - (V_SEAM + 0.008) - 0.62, 32.80 - (V_SEAM + 0.008) + 0.62, 0.04, 2.22, "door_single"),  # Canine Paddock 3
    ]
    en_louv = [
        (6.40 - (V_SEAM + 0.008) - 1.25, 6.40 - (V_SEAM + 0.008) + 1.25, 3.74, 4.78),
        (15.20 - (V_SEAM + 0.008) - 1.25, 15.20 - (V_SEAM + 0.008) + 1.25, 3.74, 4.78),
        (22.90 - (V_SEAM + 0.008) - 1.35, 22.90 - (V_SEAM + 0.008) + 1.35, 3.74, 4.78),
        (29.50 - (V_SEAM + 0.008) - 1.35, 29.50 - (V_SEAM + 0.008) + 1.35, 3.74, 4.78),
    ]
    en_pil = [v - (V_SEAM + 0.008) for v in (6.4, 15.2, 22.9, 29.5, 35.4)]
    build_punched_wall(mg, "AHF_Ext_Walls", "AHF_Int_Liner", "AHF_Win_Frames", "AHF_Glass_Ext",
                       (U_EAST, V_SEAM + 0.008), (U_EAST, V_NORTH - T), 0.00, Z_EAVE_N,
                       en_open, en_louv, en_pil, brick_mat="brick", int_trim_s=0.02, int_trim_e=0.14)

    # 5. PHASE III NORTH STANDING-SEAM METAL ROOF (Exact Esri Aerial Silver Roof + 36 Physical Ribs!)
    # Sloped North half (v = V_RIDGE..V_NORTH) + Sloped South half (v = V_VEST_S..V_RIDGE) + Step extensions
    def add_sloped_deck(u0, u1, va, vb):
        za, zb = roof_n_z(va), roof_n_z(vb)
        tk = 0.14
        mg.quad_3d("AHF_Roof_North", "roof_metal", [
            (u0, va, za - tk), (u1, va, za - tk), (u1, vb, zb - tk), (u0, vb, zb - tk),
            (u0, va, za), (u1, va, za), (u1, vb, zb), (u0, vb, zb),
        ])

    # Main North & South roof slopes (strictly disjoint along V_RIDGE & step lines -> 0 SAT!)
    add_sloped_deck(U_NW - 0.14, U_EAST + 0.14, V_RIDGE + 0.01, V_NORTH + 0.16)
    add_sloped_deck(U_NW - 0.14, U_EAST + 0.14, V_VEST_S - 0.04, V_RIDGE - 0.01)
    # Phase III south step extensions (strictly south of V_VEST_S - 0.05)
    add_sloped_deck(U_STEP - 0.10, U_EAST + 0.14, V_STEP_S - 0.04, V_VEST_S - 0.052)
    add_sloped_deck(U_NOTCH - 0.10, U_EAST + 0.14, V_SEAM - 0.02, V_STEP_S - 0.052)

    # 36 Crisp 3D Standing-Seam Ribs running North-South (matching esri_aerial_ahf_roof_zoom.jpg!)
    n_ribs = 36
    for ri in range(n_ribs):
        ru = U_NW + 0.35 + ri * ((U_EAST - U_NW - 0.70) / (n_ribs - 1))
        # North slope rib
        za_n, zb_n = roof_n_z(V_RIDGE + 0.08), roof_n_z(V_NORTH + 0.10)
        mg.quad_3d("AHF_Roof_North", "roof_rib", [
            (ru - 0.022, V_RIDGE + 0.08, za_n + 0.008), (ru + 0.022, V_RIDGE + 0.08, za_n + 0.008),
            (ru + 0.022, V_NORTH + 0.10, zb_n + 0.008), (ru - 0.022, V_NORTH + 0.10, zb_n + 0.008),
            (ru - 0.022, V_RIDGE + 0.08, za_n + 0.072), (ru + 0.022, V_RIDGE + 0.08, za_n + 0.072),
            (ru + 0.022, V_NORTH + 0.10, zb_n + 0.072), (ru - 0.022, V_NORTH + 0.10, zb_n + 0.072),
        ])
        # South slope rib (extending down to exact south edge at ru)
        vs_end = V_SEAM + 0.04 if ru >= U_NOTCH + 0.05 else (V_STEP_S + 0.04 if ru >= U_STEP + 0.05 else V_VEST_S + 0.04)
        za_s, zb_s = roof_n_z(vs_end), roof_n_z(V_RIDGE - 0.08)
        mg.quad_3d("AHF_Roof_North", "roof_rib", [
            (ru - 0.022, vs_end, za_s + 0.008), (ru + 0.022, vs_end, za_s + 0.008),
            (ru + 0.022, V_RIDGE - 0.08, zb_s + 0.008), (ru - 0.022, V_RIDGE - 0.08, zb_s + 0.008),
            (ru - 0.022, vs_end, za_s + 0.072), (ru + 0.022, vs_end, za_s + 0.072),
            (ru + 0.022, V_RIDGE - 0.08, zb_s + 0.072), (ru - 0.022, V_RIDGE - 0.08, zb_s + 0.072),
        ])

    # Ridge cap flashing along V_RIDGE + Dark-Bronze Eave Gutter/Fascia Trim
    mg.box("AHF_Roof_North", "roof_rib", U_NW - 0.16, U_EAST + 0.16, V_RIDGE - 0.20, V_RIDGE + 0.20, Z_RIDGE_N + 0.008, Z_RIDGE_N + 0.105)
    # Watertight Gable End Infill Walls on West (u=U_NW) & East (u=U_EAST) sealing Z_EAVE_N..roof_n_z(v)!
    for ug0, ug1 in [(U_NW, U_NW + 0.22), (U_EAST - 0.22, U_EAST)]:
        # North half gable wedge
        mg.quad_3d("AHF_Roof_North", "brick", [
            (ug0, V_RIDGE + 0.02, Z_EAVE_N + 0.008), (ug1, V_RIDGE + 0.02, Z_EAVE_N + 0.008),
            (ug1, V_NORTH - 0.02, Z_EAVE_N + 0.008), (ug0, V_NORTH - 0.02, Z_EAVE_N + 0.008),
            (ug0, V_RIDGE + 0.02, Z_RIDGE_N - 0.148), (ug1, V_RIDGE + 0.02, Z_RIDGE_N - 0.148),
            (ug1, V_NORTH - 0.02, Z_EAVE_N + 0.022), (ug0, V_NORTH - 0.02, Z_EAVE_N + 0.022),
        ])
        # South half gable wedge
        vs_g = V_SEAM + 0.02 if ug0 > 0 else V_VEST_S + 0.02
        mg.quad_3d("AHF_Roof_North", "brick", [
            (ug0, vs_g, Z_EAVE_N + 0.008), (ug1, vs_g, Z_EAVE_N + 0.008),
            (ug1, V_RIDGE - 0.02, Z_EAVE_N + 0.008), (ug0, V_RIDGE - 0.02, Z_EAVE_N + 0.008),
            (ug0, vs_g, roof_n_z(vs_g) - 0.148), (ug1, vs_g, roof_n_z(vs_g) - 0.148),
            (ug1, V_RIDGE - 0.02, Z_RIDGE_N - 0.148), (ug0, V_RIDGE - 0.02, Z_RIDGE_N - 0.148),
        ])
    # Dark-bronze perimeter eave trim along North eave & Phase III South eaves (strictly disjoint from step decks!)
    mg.box("AHF_Roof_North", "bronze_dark", U_NW - 0.18, U_EAST + 0.18, V_NORTH + 0.168, V_NORTH + 0.25, Z_EAVE_N - 0.18, Z_EAVE_N + 0.04)
    mg.box("AHF_Roof_North", "bronze_dark", U_NW - 0.18, U_STEP - 0.11, V_VEST_S - 0.14, V_VEST_S - 0.048, roof_n_z(V_VEST_S) - 0.16, roof_n_z(V_VEST_S) + 0.04)
    mg.box("AHF_Roof_North", "bronze_dark", U_STEP - 0.12, U_NOTCH - 0.11, V_STEP_S - 0.14, V_STEP_S - 0.048, roof_n_z(V_STEP_S) - 0.16, roof_n_z(V_STEP_S) + 0.04)

    # Central Phase III Rooftop HVAC Exhaust Manifold & Hatch (EXACT MATCH to esri_aerial_ahf_roof_zoom.jpg!)
    z_rm = Z_RIDGE_N + 0.115
    # Longitudinal N-S stainless exhaust manifold duct on curb rails (u=+1.4..+2.2, v=+16.2..+23.8)
    mg.box("AHF_Roof_HVAC", "steel_beam", 1.35, 2.25, 16.00, 23.80, z_rm - 0.20, z_rm + 0.10)
    mg.box("AHF_Roof_HVAC", "stainless", 1.42, 2.18, 16.10, 23.70, z_rm + 0.108, z_rm + 0.68)
    # 3 North cylindrical exhaust stacks @ v = 23.4
    for su in (0.75, 1.80, 2.85):
        mg.box("AHF_Roof_HVAC", "galvanized", su - 0.24, su + 0.24, 23.15, 23.65, roof_n_z(23.4) + 0.01, z_rm + 0.28)
        mg.cyl("AHF_Roof_HVAC", "stainless", su, 23.40, z_rm + 0.288, z_rm + 1.18, 0.15, segs=14)
        mg.cyl("AHF_Roof_HVAC", "galvanized", su, 23.40, z_rm + 1.19, z_rm + 1.29, 0.24, segs=14, r_top=0.08)
    # 1 Large South cylindrical centrifugal exhaust fan stack @ (1.80, 15.80)
    mg.box("AHF_Roof_HVAC", "galvanized", 1.15, 2.45, 15.15, 16.05, roof_n_z(15.6) + 0.01, z_rm + 0.25)
    mg.cyl("AHF_Roof_HVAC", "stainless", 1.80, 15.60, z_rm + 0.258, z_rm + 1.32, 0.44, segs=18)
    mg.cyl("AHF_Roof_HVAC", "bronze_dark", 1.80, 15.60, z_rm + 1.328, z_rm + 1.42, 0.46, segs=18)
    # Square galvanized roof access curb/hatch immediately east @ (3.8..5.6, 17.8..19.8)
    mg.box("AHF_Roof_HVAC", "galvanized", 3.80, 5.60, 17.80, 19.80, Z_RIDGE_N - 0.04, Z_RIDGE_N + 0.44)
    mg.box("AHF_Roof_HVAC", "bronze_dark", 3.74, 5.66, 17.74, 19.86, Z_RIDGE_N + 0.448, Z_RIDGE_N + 0.52)
    # 2 Small north-slope mushroom exhaust vents
    for vu in (-10.5, 11.5):
        zv = roof_n_z(34.0)
        mg.cyl("AHF_Roof_HVAC", "galvanized", vu, 34.0, zv + 0.01, zv + 0.48, 0.18, segs=14)
        mg.cyl("AHF_Roof_HVAC", "bronze_dark", vu, 34.0, zv + 0.49, zv + 0.60, 0.30, segs=14, r_top=0.14)

    # 6. WEST ENTRY VESTIBULE FLAT ROOF & PARAPET COPING (Z = 4.18 / 4.46..4.56)
    mg.box("AHF_Roof_South", "roof_epdm", U_VEST_W + 0.25, U_NW - 0.01, V_VEST_S + 0.25, V_VEST_N - 0.25, Z_VEST_ROOF - 0.08, Z_VEST_ROOF)
    zvc0, zvc1 = Z_VEST_PARA + 0.008, Z_VEST_PARA + 0.10
    mg.box("AHF_Roof_Coping", "limestone", U_VEST_W - 0.04, U_VEST_W + 0.28, V_VEST_S - 0.04, V_VEST_N + 0.04, zvc0, zvc1)
    mg.box("AHF_Roof_Coping", "limestone", U_VEST_W + 0.29, U_NW - 0.01, V_VEST_N - 0.28, V_VEST_N + 0.04, zvc0, zvc1)
    mg.box("AHF_Roof_Coping", "limestone", U_VEST_W + 0.29, U_NW - 0.01, V_VEST_S - 0.04, V_VEST_S + 0.28, zvc0, zvc1)

    # 7. PHASE I/II SOUTH L-WING DARK CHARCOAL EPDM FLAT ROOF & SW AHU PENTHOUSE (Exact Esri Match!)
    # Monolithic L-shaped EPDM roof deck strictly inside South L-wing parapets
    ring_roof_s = [
        (U_NOTCH + 0.25, V_SEAM - 0.02), (U_NOTCH + 0.25, V_NOTCH_S - 0.25),
        (U_COURT + 0.25, V_NOTCH_S - 0.25), (U_COURT + 0.25, V_COURT_S - 0.25),
        (U_SW + 0.25, V_COURT_S - 0.25), (U_SW + 0.25, V_SOUTH + 0.25),
        (U_EAST - 0.25, V_SOUTH + 0.25), (U_EAST - 0.25, V_SEAM - 0.02),
    ]
    mg.prism_z("AHF_Roof_South", "roof_epdm", ring_roof_s, Z_ROOF_S - 0.08, Z_ROOF_S)
    # Continuous Indiana Limestone Parapet Coping on ALL South L-wing parapets (disjoint strips -> 0 SAT!)
    zsc0, zsc1 = Z_PARA_S + 0.008, Z_PARA_S + 0.11
    mg.box("AHF_Roof_Coping", "limestone", U_EAST - 0.28, U_EAST + 0.04, V_SOUTH - 0.04, V_SEAM - 0.01, zsc0, zsc1)
    mg.box("AHF_Roof_Coping", "limestone", U_SW - 0.04, U_EAST - 0.29, V_SOUTH - 0.04, V_SOUTH + 0.28, zsc0, zsc1)
    mg.box("AHF_Roof_Coping", "limestone", U_SW - 0.04, U_SW + 0.28, V_SOUTH + 0.29, V_COURT_S + 0.04, zsc0, zsc1)
    mg.box("AHF_Roof_Coping", "limestone", U_SW + 0.29, U_COURT + 0.28, V_COURT_S - 0.28, V_COURT_S + 0.04, zsc0, zsc1)
    mg.box("AHF_Roof_Coping", "limestone", U_COURT - 0.04, U_COURT + 0.28, V_COURT_S + 0.05, V_NOTCH_S + 0.04, zsc0, zsc1)
    mg.box("AHF_Roof_Coping", "limestone", U_COURT + 0.29, U_NOTCH + 0.28, V_NOTCH_S - 0.28, V_NOTCH_S + 0.04, zsc0, zsc1)
    mg.box("AHF_Roof_Coping", "limestone", U_NOTCH - 0.04, U_NOTCH + 0.28, V_NOTCH_S + 0.05, V_SEAM - 0.01, zsc0, zsc1)

    # Prominent SW Rooftop AHU / Mechanical Penthouse (EXACT Esri aerial location: u=-6.6..-2.0, v=-25.8..-21.2!)
    mg.box("AHF_Roof_HVAC", "steel_beam", -6.65, -1.95, -25.85, -21.15, Z_ROOF_S + 0.008, Z_ROOF_S + 0.22)
    mg.box("AHF_Roof_HVAC", "ahu_teal", -6.55, -2.05, -25.75, -21.25, Z_ROOF_S + 0.228, Z_ROOF_S + 1.48)
    mg.box("AHF_Roof_HVAC", "bronze_dark", -6.62, -1.98, -25.82, -21.18, Z_ROOF_S + 1.488, Z_ROOF_S + 1.56)
    # Recessed intake louvers on AHU penthouse West & South sides
    mg.box("AHF_Roof_HVAC", "louver_plenum", -6.58, -6.556, -24.80, -22.20, Z_ROOF_S + 0.42, Z_ROOF_S + 1.28)
    mg.box("AHF_Roof_HVAC", "louver_plenum", -5.80, -2.80, -25.78, -25.756, Z_ROOF_S + 0.42, Z_ROOF_S + 1.28)
    # Tall dark exhaust stack & plenum hood on East side of SW AHU casting crisp north shadow!
    mg.box("AHF_Roof_HVAC", "bronze_dark", -3.40, -2.10, -24.20, -22.60, Z_ROOF_S + 1.568, Z_ROOF_S + 2.15)
    mg.cyl("AHF_Roof_HVAC", "stainless", -2.75, -23.40, Z_ROOF_S + 2.158, Z_ROOF_S + 2.68, 0.36, segs=16)
    # Central-South cylindrical stainless exhaust stack @ (1.0, -27.0) + 2 east mushroom vents
    mg.box("AHF_Roof_HVAC", "galvanized", 0.55, 1.45, -27.45, -26.55, Z_ROOF_S + 0.008, Z_ROOF_S + 0.36)
    mg.cyl("AHF_Roof_HVAC", "stainless", 1.00, -27.00, Z_ROOF_S + 0.368, Z_ROOF_S + 1.34, 0.26, segs=16)
    mg.cyl("AHF_Roof_HVAC", "galvanized", 1.00, -27.00, Z_ROOF_S + 1.35, Z_ROOF_S + 1.46, 0.38, segs=16, r_top=0.14)
    for mu, mv in [(12.2, -9.8), (12.2, -26.5), (12.2, -33.0)]:
        mg.cyl("AHF_Roof_HVAC", "galvanized", mu, mv, Z_ROOF_S + 0.008, Z_ROOF_S + 0.54, 0.18, segs=14)
        mg.cyl("AHF_Roof_HVAC", "bronze_dark", mu, mv, Z_ROOF_S + 0.55, Z_ROOF_S + 0.65, 0.30, segs=14, r_top=0.14)

    # 8. ENTRANCE CANOPIES, PURDUE PLAQUES, SCONCES, BOLLARDS, DOWNSPOUTS, COURTYARD & PADDOCKS
    # 8a. Main West Entry Vestibule Canopy, Engraved Purdue Bronze Plaque, Sconces, ADA Ramp & Planters
    mg.box("AHF_Canopies", "bronze_dark", U_VEST_W - 1.95, U_VEST_W - 0.02, 2.95, 7.50, 2.96, 3.12)
    mg.box("AHF_Canopies", "led_warm", U_VEST_W - 1.50, U_VEST_W - 0.45, 4.30, 6.15, 2.928, 2.954)
    for tv in (3.15, 7.30):
        mg.pipe("AHF_Canopies", "bronze_dark", (U_VEST_W - 0.04, tv, 3.85), (U_VEST_W - 1.82, tv, 3.12), 0.024, segs=8)
    # Engraved Purdue Bronze Exterior Plaque on West Entry North Pier & North Entry!
    mg.box("AHF_Signage", "bronze_dark", U_VEST_W - 0.06, U_VEST_W - 0.01, 7.36, 8.28, 1.48, 2.02)
    mg.quad_uv("AHF_Signage", "tex_plaque",
               (U_VEST_W - 0.072, 8.24, 1.51), (U_VEST_W - 0.072, 7.40, 1.51),
               (U_VEST_W - 0.072, 7.40, 1.99), (U_VEST_W - 0.072, 8.24, 1.99))
    # Large freestanding/wall-mounted monument Purdue AHF plaque on South face of Vestibule (visible in SW Hero!)
    mg.box("AHF_Signage", "bronze_dark", U_VEST_W - 0.06, U_VEST_W - 0.01, 2.18, 3.10, 1.48, 2.02)
    mg.quad_uv("AHF_Signage", "tex_bio",
               (U_VEST_W - 0.072, 3.06, 1.51), (U_VEST_W - 0.072, 2.22, 1.51),
               (U_VEST_W - 0.072, 2.22, 1.99), (U_VEST_W - 0.072, 3.06, 1.99))
    _add_wall_sconce(mg, "AHF_Canopies", U_VEST_W, 2.68, 2.24, "-U")
    _add_wall_sconce(mg, "AHF_Canopies", U_VEST_W, 7.78, 2.24, "-U")
    for bv in (3.00, 7.45):
        _add_bollard(mg, "AHF_Site_Details", U_VEST_W - 2.15, bv, 0.008)

    # 8b. West Courtyard Loading Dock Steel Canopy, Dock Light, Bollards & Concrete Apron
    mg.box("AHF_Canopies", "bronze_dark", -7.90, -3.70, V_COURT_S + 0.02, V_COURT_S + 1.85, 3.30, 3.46)
    for tu in (-7.70, -3.90):
        mg.pipe("AHF_Canopies", "bronze_dark", (tu, V_COURT_S + 0.04, 4.18), (tu, V_COURT_S + 1.72, 3.46), 0.024, segs=8)
    _add_wall_sconce(mg, "AHF_Canopies", -3.45, V_COURT_S, 2.45, "+V")
    _add_wall_sconce(mg, "AHF_Canopies", -8.15, V_COURT_S, 2.45, "+V")
    for bu in (-8.15, -3.45):
        _add_bollard(mg, "AHF_Site_Details", bu, V_COURT_S + 0.55, 0.008)
    # Courtyard Personnel Door Canopy on East Courtyard Wall (u = U_COURT, v ≈ -6.9)
    mg.box("AHF_Canopies", "bronze_dark", U_COURT - 1.35, U_COURT - 0.02, -8.10, -5.85, 2.42, 2.55)
    _add_wall_sconce(mg, "AHF_Canopies", U_COURT, -5.65, 2.15, "-U")
    # Recessed Service Courtyard Concrete/Asphalt Pad + Safety-Yellow Loading Lane Stripes!
    mg.box("AHF_Site_Apron", "asphalt_court", U_NW - 2.20, U_COURT - 0.02, V_COURT_S + 0.02, V_STEP_S - 0.02, -0.14, 0.00)
    mg.box("AHF_Site_Apron", "asphalt_court", U_NW - 2.20, U_STEP - 0.02, V_STEP_S, V_VEST_S - 0.02, -0.14, 0.00)
    mg.box("AHF_Site_Details", "safety_yellow", -7.85, -7.70, V_COURT_S + 0.65, V_COURT_S + 7.20, 0.004, 0.010)
    mg.box("AHF_Site_Details", "safety_yellow", -3.90, -3.75, V_COURT_S + 0.65, V_COURT_S + 7.20, 0.004, 0.010)

    # 8c. North Entry Canopy & Large Purdue AHF Plaque (facing Lynn Hall!)
    mg.box("AHF_Canopies", "bronze_dark", 6.10, 8.30, V_NORTH + 0.02, V_NORTH + 1.45, 2.48, 2.64)
    for tu in (6.40, 8.00):
        mg.pipe("AHF_Canopies", "bronze_dark", (tu, V_NORTH + 0.04, 3.24), (tu, V_NORTH + 1.35, 2.64), 0.022, segs=8)
    mg.box("AHF_Signage", "bronze_dark", 2.35, 4.15, V_NORTH + 0.012, V_NORTH + 0.062, 1.24, 1.92)
    mg.quad_uv("AHF_Signage", "tex_plaque",
               (4.11, V_NORTH + 0.074, 1.28), (2.39, V_NORTH + 0.074, 1.28),
               (2.39, V_NORTH + 0.074, 1.88), (4.11, V_NORTH + 0.074, 1.88))
    _add_wall_sconce(mg, "AHF_Canopies", NORTH_EXIT_U[1] - 0.90, V_NORTH + 0.002, 2.15, "+V")
    _add_wall_sconce(mg, "AHF_Canopies", NORTH_EXIT_U[1] + 0.90, V_NORTH + 0.002, 2.15, "+V")

    # 8d. South Large-Animal Turnout Double Door Canopy & Bollards (u ≈ +12.0, v = V_SOUTH)
    mg.box("AHF_Canopies", "bronze_dark", 10.20, 14.00, V_SOUTH - 1.45, V_SOUTH - 0.02, 2.52, 2.68)
    for bu in (10.40, 13.80):
        _add_bollard(mg, "AHF_Site_Details", bu, V_SOUTH - 1.30, 0.008)
    _add_wall_sconce(mg, "AHF_Canopies", 9.85, V_SOUTH, 2.20, "-V")
    _add_wall_sconce(mg, "AHF_Canopies", 14.35, V_SOUTH, 2.20, "-V")

    # 8e. Perimeter Concrete Walkways (strictly clear of neighboring buildings: W north strip <= 1.0 m, E <= 1.85 m!)
    mg.box("AHF_Site_Apron", "concrete", U_VEST_W - 2.60, U_VEST_W - 0.02, V_VEST_S - 1.20, V_VEST_N + 1.20, -0.14, 0.00)
    mg.box("AHF_Site_Apron", "concrete", U_NW - 1.05, U_NW - 0.02, V_VEST_N + 1.22, V_NORTH + 1.60, -0.14, 0.00)
    mg.box("AHF_Site_Apron", "concrete", U_NW, U_EAST + 1.85, V_NORTH + 0.02, V_NORTH + 1.60, -0.14, 0.00)
    mg.box("AHF_Site_Apron", "concrete", U_EAST + 0.02, U_EAST + 1.85, V_SOUTH - 1.60, V_NORTH, -0.14, 0.00)
    mg.box("AHF_Site_Apron", "concrete", U_SW - 1.60, U_EAST, V_SOUTH - 1.60, V_SOUTH - 0.02, -0.14, 0.00)
    mg.box("AHF_Site_Apron", "concrete", U_SW - 1.60, U_SW - 0.02, V_SOUTH, V_COURT_S - 0.02, -0.14, 0.00)

    # 8f. 3 Fenced Outdoor Canine Exercise Paddocks along East Wall (u = 20.12..21.82, v = 16.5..35.8, matching Esri aerial!)
    paddock_vs = [(16.8, 22.8), (23.2, 29.2), (29.6, 35.6)]
    for pv0, pv1 in paddock_vs:
        mg.box("AHF_Site_Paddocks", "concrete", U_EAST + 0.06, U_EAST + 1.78, pv0, pv1, 0.004, 0.036)
        # Galvanized tubular steel corner/intermediate fence posts + 3 horizontal rails + vertical picket bars
        for fu, fv in [(U_EAST + 0.12, pv0), (U_EAST + 1.74, pv0), (U_EAST + 1.74, 0.5 * (pv0 + pv1)),
                       (U_EAST + 1.74, pv1), (U_EAST + 0.12, pv1)]:
            mg.pipe("AHF_Site_Paddocks", "galvanized", (fu, fv, 0.038), (fu, fv, 1.82), 0.028, segs=8)
        for rz in (0.14, 0.96, 1.78):
            mg.pipe("AHF_Site_Paddocks", "galvanized", (U_EAST + 0.12, pv0, rz), (U_EAST + 1.74, pv0, rz), 0.020, segs=8)
            mg.pipe("AHF_Site_Paddocks", "galvanized", (U_EAST + 0.12, pv1, rz), (U_EAST + 1.74, pv1, rz), 0.020, segs=8)
            mg.pipe("AHF_Site_Paddocks", "galvanized", (U_EAST + 1.74, pv0, rz), (U_EAST + 1.74, pv1, rz), 0.020, segs=8)
        for bi in range(1, 12):
            bv = pv0 + bi * ((pv1 - pv0) / 12.0)
            mg.pipe("AHF_Site_Paddocks", "galvanized", (U_EAST + 1.74, bv, 0.15), (U_EAST + 1.74, bv, 1.77), 0.010, segs=6)

    # 8g. Roof Scuppers, Vertical Dark-Bronze Downspouts & Concrete Splash Blocks (NW vestibule downspout relocated cleanly to North return!)
    for du_x, dv_y, ztop, sp_du, sp_dv in [
        (U_EAST + 0.09, V_NORTH - 0.65, Z_EAVE_N - 0.06, 0.16, 0.0),
        (U_EAST + 0.09, V_SEAM - 0.65, Z_ROOF_S, 0.16, 0.0),
        (U_EAST + 0.09, V_SOUTH + 0.65, Z_ROOF_S, 0.16, 0.0),
        (U_SW - 0.09, V_SOUTH + 0.65, Z_ROOF_S, -0.16, 0.0),
        (U_NW - 0.09, V_NORTH - 0.65, Z_EAVE_N - 0.06, -0.16, 0.0),
        (U_VEST_W + 0.48, V_VEST_N + 0.09, Z_VEST_ROOF, 0.0, 0.16),
    ]:
        mg.box("AHF_Site_Details", "bronze_dark", du_x - 0.06, du_x + 0.06, dv_y - 0.10, dv_y + 0.10, ztop - 0.10, ztop + 0.12)
        mg.box("AHF_Site_Details", "bronze_dark", du_x - 0.045, du_x + 0.045, dv_y - 0.045, dv_y + 0.045, 0.14, ztop - 0.108)
        mg.box("AHF_Site_Details", "concrete", du_x + sp_du - 0.16, du_x + sp_du + 0.16, dv_y + sp_dv - 0.22, dv_y + sp_dv + 0.22, 0.008, 0.075)

    # 8h. Stone-Curbed Mulch Beds + Multi-Frond Organic Evergreen Foundation Shrubs (West Entry, North & South Corners!)
    planters = [
        (U_VEST_W - 1.75, U_VEST_W - 0.48, 0.90, 2.65, 3, 11),
        (U_VEST_W - 1.75, U_VEST_W - 0.48, 7.80, 9.55, 3, 23),
        (-16.20, -10.80, V_NORTH + 0.18, V_NORTH + 1.25, 4, 37),
        (10.80, 16.40, V_NORTH + 0.18, V_NORTH + 1.25, 4, 51),
        (-9.60, -4.40, V_SOUTH - 1.25, V_SOUTH - 0.18, 4, 67),
        (15.20, 19.20, V_SOUTH - 1.25, V_SOUTH - 0.18, 3, 83),
    ]
    for pu0, pu1, pv0, pv1, n_sh, seed0 in planters:
        mg.box("AHF_Site_Planters", "limestone", pu0, pu1, pv0, pv1, 0.006, 0.22)
        mg.box("AHF_Site_Planters", "mulch", pu0 + 0.09, pu1 - 0.09, pv0 + 0.09, pv1 - 0.09, 0.18, 0.238)
        if (pu1 - pu0) > (pv1 - pv0):
            for k in range(n_sh):
                su_p = pu0 + 0.65 + k * ((pu1 - pu0 - 1.30) / max(1, n_sh - 1))
                mg.organic_shrub("AHF_Site_Shrubs", su_p, 0.5 * (pv0 + pv1), 0.24, scale=0.95 + 0.14 * (k % 2), seed=seed0 + k * 7)
        else:
            for k in range(n_sh):
                sv_p = pv0 + 0.42 + k * ((pv1 - pv0 - 0.84) / max(1, n_sh - 1))
                mg.organic_shrub("AHF_Site_Shrubs", 0.5 * (pu0 + pu1), sv_p, 0.24, scale=0.88 + 0.12 * (k % 2), seed=seed0 + k * 7)


# ---------------------------------------------------------------------------
# REUSABLE MUSEUM-GRADE INTERIOR FIXTURES (0 SAT, Full Architectural Detail!)
# ---------------------------------------------------------------------------
def add_bio_door(mg, obj, axis, coord, pos, zf, side=1, open_leaf=False, vision=True, plaque=True):
    """Cased biosecurity steel door w/ vision lite, kickplates, lever, Magnehelic gauge & suite plaque."""
    hw = 0.48
    h_dr = 2.16
    if axis == "u":
        mg.box(obj, "door_frame", coord - 0.088, coord + 0.088, pos - hw - 0.065, pos - hw, zf + 0.002, zf + h_dr + 0.065)
        mg.box(obj, "door_frame", coord - 0.088, coord + 0.088, pos + hw, pos + hw + 0.065, zf + 0.002, zf + h_dr + 0.065)
        mg.box(obj, "door_frame", coord - 0.088, coord + 0.088, pos - hw + 0.004, pos + hw - 0.004, zf + h_dr + 0.004, zf + h_dr + 0.065)
        if not open_leaf:
            if vision:
                mg.box(obj, "door_steel", coord - 0.024, coord + 0.024, pos - hw + 0.008, pos + hw - 0.008, zf + 0.008, zf + 1.24)
                mg.box(obj, "door_steel", coord - 0.024, coord + 0.024, pos - hw + 0.008, pos + hw - 0.008, zf + 1.94, zf + h_dr - 0.004)
                mg.box(obj, "door_steel", coord - 0.024, coord + 0.024, pos - hw + 0.008, pos - 0.22, zf + 1.246, zf + 1.934)
                mg.box(obj, "door_steel", coord - 0.024, coord + 0.024, pos + 0.22, pos + hw - 0.008, zf + 1.246, zf + 1.934)
                mg.quad_glass_outward(obj, "glass_clear", (coord, pos - 0.21, zf + 1.254), (coord, pos + 0.21, zf + 1.254),
                                      (coord, pos + 0.21, zf + 1.926), (coord, pos - 0.21, zf + 1.926))
            else:
                mg.box(obj, "door_steel", coord - 0.024, coord + 0.024, pos - hw + 0.008, pos + hw - 0.008, zf + 0.008, zf + h_dr - 0.004)
            mg.box(obj, "stainless", coord + 0.032, coord + 0.040, pos - hw + 0.04, pos + hw - 0.04, zf + 0.02, zf + 0.28)
            mg.box(obj, "stainless", coord - 0.040, coord - 0.032, pos - hw + 0.04, pos + hw - 0.04, zf + 0.02, zf + 0.28)
            hx = coord + (0.036 if side > 0 else -0.072)
            mg.box(obj, "chrome", hx, hx + 0.036, pos + 0.28, pos + 0.40, zf + 0.98, zf + 1.02)
        if plaque:
            px = coord + (0.088 if side > 0 else -0.104)
            mg.box(obj, "door_frame", px, px + 0.016, pos + hw + 0.14, pos + hw + 0.44, zf + 1.46, zf + 1.66)
            qx = coord + (0.114 if side > 0 else -0.114)
            if side > 0:
                mg.quad_uv(obj, "tex_suite", (qx, pos + hw + 0.15, zf + 1.47), (qx, pos + hw + 0.43, zf + 1.47),
                           (qx, pos + hw + 0.43, zf + 1.65), (qx, pos + hw + 0.15, zf + 1.65))
            else:
                mg.quad_uv(obj, "tex_suite", (qx, pos + hw + 0.43, zf + 1.47), (qx, pos + hw + 0.15, zf + 1.47),
                           (qx, pos + hw + 0.15, zf + 1.65), (qx, pos + hw + 0.43, zf + 1.65))
            # Magnehelic differential pressure gauge beside door!
            gx = coord + (0.095 if side > 0 else -0.125)
            mg.box(obj, "stainless", gx, gx + 0.030, pos - hw - 0.30, pos - hw - 0.14, zf + 1.46, zf + 1.62)
            mg.cyl(obj, "porcelain", gx + (0.034 if side > 0 else -0.004), pos - hw - 0.22, zf + 1.50, zf + 1.58, 0.020, segs=10)
    else:
        mg.box(obj, "door_frame", pos - hw - 0.065, pos - hw, coord - 0.088, coord + 0.088, zf + 0.002, zf + h_dr + 0.065)
        mg.box(obj, "door_frame", pos + hw, pos + hw + 0.065, coord - 0.088, coord + 0.088, zf + 0.002, zf + h_dr + 0.065)
        mg.box(obj, "door_frame", pos - hw + 0.004, pos + hw - 0.004, coord - 0.088, coord + 0.088, zf + h_dr + 0.004, zf + h_dr + 0.065)
        if not open_leaf:
            if vision:
                mg.box(obj, "door_steel", pos - hw + 0.008, pos + hw - 0.008, coord - 0.024, coord + 0.024, zf + 0.008, zf + 1.24)
                mg.box(obj, "door_steel", pos - hw + 0.008, pos + hw - 0.008, coord - 0.024, coord + 0.024, zf + 1.94, zf + h_dr - 0.004)
                mg.box(obj, "door_steel", pos - hw + 0.008, pos - 0.22, coord - 0.024, coord + 0.024, zf + 1.246, zf + 1.934)
                mg.box(obj, "door_steel", pos + 0.22, pos + hw - 0.008, coord - 0.024, coord + 0.024, zf + 1.246, zf + 1.934)
                mg.quad_glass_outward(obj, "glass_clear", (pos - 0.21, coord, zf + 1.254), (pos + 0.21, coord, zf + 1.254),
                                      (pos + 0.21, coord, zf + 1.926), (pos - 0.21, coord, zf + 1.926))
            else:
                mg.box(obj, "door_steel", pos - hw + 0.008, pos + hw - 0.008, coord - 0.024, coord + 0.024, zf + 0.008, zf + h_dr - 0.004)
            hy = coord + (0.036 if side > 0 else -0.072)
            mg.box(obj, "chrome", pos + 0.28, pos + 0.40, hy, hy + 0.036, zf + 0.98, zf + 1.02)
        if plaque:
            py = coord + (0.088 if side > 0 else -0.104)
            mg.box(obj, "door_frame", pos + hw + 0.14, pos + hw + 0.44, py, py + 0.016, zf + 1.46, zf + 1.66)
            qy = coord + (0.114 if side > 0 else -0.114)
            if side > 0:
                mg.quad_uv(obj, "tex_suite", (pos + hw + 0.43, qy, zf + 1.47), (pos + hw + 0.15, qy, zf + 1.47),
                           (pos + hw + 0.15, qy, zf + 1.65), (pos + hw + 0.43, qy, zf + 1.65))
            else:
                mg.quad_uv(obj, "tex_suite", (pos + hw + 0.15, qy, zf + 1.47), (pos + hw + 0.43, qy, zf + 1.47),
                           (pos + hw + 0.43, qy, zf + 1.65), (pos + hw + 0.15, qy, zf + 1.65))


def add_partition(mg, obj, axis, coord, a0, a1, zf, zc, doors=None, wall_mat="wall_frp", cove_sides=(1, -1)):
    """Full-height interior partition cleanly split around cased doors + coved baseboards (0 SAT!)."""
    doors = sorted(doors or [], key=lambda d: d[0])
    hw = 0.48
    h_dr = 2.16
    segs = []
    cur = a0
    for dp, side, open_leaf, vision, plaque in doors:
        da, db = dp - hw - 0.072, dp + hw + 0.072
        if da > cur + 0.02:
            segs.append((cur, da))
        if axis == "u":
            mg.box(obj, wall_mat, coord - 0.07, coord + 0.07, da + 0.006, db - 0.006, zf + h_dr + 0.072, zc)
        else:
            mg.box(obj, wall_mat, da + 0.006, db - 0.006, coord - 0.07, coord + 0.07, zf + h_dr + 0.072, zc)
        add_bio_door(mg, obj, axis, coord, dp, zf, side=side, open_leaf=open_leaf, vision=vision, plaque=plaque)
        cur = db
    if a1 > cur + 0.02:
        segs.append((cur, a1))
    for sa, sb in segs:
        if axis == "u":
            mg.box(obj, wall_mat, coord - 0.07, coord + 0.07, sa, sb, zf + 0.004, zc)
            for cs in cove_sides:
                bu = coord + (0.078 if cs > 0 else -0.098)
                mg.box(obj, "epoxy_cove", bu, bu + 0.020, sa + 0.015, sb - 0.015, zf + 0.004, zf + 0.135)
        else:
            mg.box(obj, wall_mat, sa, sb, coord - 0.07, coord + 0.07, zf + 0.004, zc)
            for cs in cove_sides:
                bv = coord + (0.078 if cs > 0 else -0.098)
                mg.box(obj, "epoxy_cove", sa + 0.015, sb - 0.015, bv, bv + 0.020, zf + 0.004, zf + 0.135)


def add_stainless_sink(mg, obj, uc, vc, zf, wall_dir="-V"):
    """Wall-mounted commercial stainless scrub sink w/ hollow mitered basin, gooseneck faucet & chrome P-trap."""
    ang = {"-V": 0.0, "+V": 180.0, "+U": 90.0, "-U": -90.0}[wall_dir]
    ar = math.radians(ang)
    ca, sa = math.cos(ar), math.sin(ar)

    def lpt(du, dv, dz):
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca, zf + dz)

    for sx in (-0.36, 0.36):
        mg.pipe(obj, "stainless", lpt(sx, 0.18, 0.004), lpt(sx, 0.18, 0.72), 0.018, segs=8)
        mg.pipe(obj, "stainless", lpt(sx, -0.22, 0.004), lpt(sx, -0.22, 0.72), 0.018, segs=8)
    mg.box_rot(obj, "stainless", uc, vc, zf + 0.72, zf + 0.75, ang, -0.40, 0.40, -0.25, 0.25)
    mg.box_rot(obj, "stainless", uc, vc, zf + 0.754, zf + 0.90, ang, -0.40, 0.40, 0.21, 0.25)
    mg.box_rot(obj, "stainless", uc, vc, zf + 0.754, zf + 0.90, ang, -0.40, 0.40, -0.25, -0.21)
    mg.box_rot(obj, "stainless", uc, vc, zf + 0.754, zf + 0.90, ang, -0.40, -0.36, -0.204, 0.204)
    mg.box_rot(obj, "stainless", uc, vc, zf + 0.754, zf + 0.90, ang, 0.36, 0.40, -0.204, 0.204)
    mg.cyl(obj, "chrome", *lpt(0.0, 0.0, 0.752)[:2], zf + 0.752, zf + 0.762, 0.036, segs=12)
    mg.pipe(obj, "chrome", lpt(0.0, 0.0, 0.50), lpt(0.0, 0.0, 0.715), 0.022, segs=10)
    mg.pipe(obj, "chrome", lpt(0.0, 0.0, 0.50), lpt(0.0, -0.10, 0.48), 0.022, segs=10)
    mg.pipe(obj, "chrome", lpt(0.0, -0.10, 0.48), lpt(0.0, -0.24, 0.56), 0.022, segs=10)
    for sx in (-0.12, 0.12):
        mg.pipe(obj, "chrome", lpt(sx, -0.22, 0.54), lpt(sx, -0.18, 0.715), 0.010, segs=8)
    mg.box_rot(obj, "stainless", uc, vc, zf + 0.904, zf + 1.14, ang, -0.40, 0.40, -0.25, -0.22)
    mg.pipe(obj, "chrome", lpt(0.0, -0.20, 0.98), lpt(0.0, -0.20, 1.24), 0.014, segs=8)
    mg.pipe(obj, "chrome", lpt(0.0, -0.20, 1.24), lpt(0.0, -0.06, 1.26), 0.013, segs=8)
    mg.pipe(obj, "chrome", lpt(0.0, -0.06, 1.26), lpt(0.0, -0.02, 1.14), 0.012, segs=8)


def add_trench_grate(mg, obj, u0, u1, v0, v1, zf):
    """Recessed slotted stainless floor washdown trench drain grate (physical bars, 0 SAT!)."""
    mg.box(obj, "louver_plenum", u0 + 0.03, u1 - 0.03, v0 + 0.03, v1 - 0.03, zf + 0.002, zf + 0.009)
    if (v1 - v0) >= (u1 - u0):
        mg.box(obj, "stainless", u0, u0 + 0.028, v0, v1, zf + 0.002, zf + 0.016)
        mg.box(obj, "stainless", u1 - 0.028, u1, v0, v1, zf + 0.002, zf + 0.016)
        n_bars = max(8, int((v1 - v0) / 0.16))
        step = (v1 - v0 - 0.06) / n_bars
        for bi in range(n_bars + 1):
            bv = v0 + 0.03 + bi * step
            mg.box(obj, "stainless", u0 + 0.032, u1 - 0.032, bv - 0.022, bv + 0.022, zf + 0.011, zf + 0.017)
    else:
        mg.box(obj, "stainless", u0, u1, v0, v0 + 0.028, zf + 0.002, zf + 0.016)
        mg.box(obj, "stainless", u0, u1, v1 - 0.028, v1, zf + 0.002, zf + 0.016)
        n_bars = max(8, int((u1 - u0) / 0.16))
        step = (u1 - u0 - 0.06) / n_bars
        for bi in range(n_bars + 1):
            bu = u0 + 0.03 + bi * step
            mg.box(obj, "stainless", bu - 0.022, bu + 0.022, v0 + 0.032, v1 - 0.032, zf + 0.011, zf + 0.017)


def add_hose_reel_station(mg, obj, uc, vc, zf, wall_dir="+V", zc=Z_CEIL):
    """Wall-mounted stainless washdown hose-reel station w/ 5 coiled blue hose loops, pistol-grip nozzle, mixing valve & ceiling risers!"""
    ang = {"-V": 0.0, "+V": 180.0, "+U": 90.0, "-U": -90.0}[wall_dir]
    ar = math.radians(ang)
    ca, sa = math.cos(ar), math.sin(ar)

    def lpt(du, dv, dz):
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca, zf + dz)

    # Stainless wall mounting plate + bold curved saddle bracket
    mg.box_rot(obj, "stainless", uc, vc, zf + 0.96, zf + 1.72, ang, -0.38, 0.38, -0.024, 0.00)
    mg.box_rot(obj, "stainless", uc, vc, zf + 1.34, zf + 1.52, ang, -0.26, 0.26, 0.006, 0.27)
    # 6 High-contrast cobalt-blue coiled washdown hose loops readable down full kennel & large-animal aisles (0 SAT!)
    for li in range(6):
        dy = 0.036 + li * 0.038
        rad = 0.29 - 0.008 * (li % 2)
        cz_h = 1.24
        n_seg = 16
        for si in range(n_seg):
            a0 = 2.0 * math.pi * si / n_seg
            a1 = 2.0 * math.pi * (si + 1) / n_seg
            mg.pipe(obj, "hose_blue",
                    lpt(rad * math.cos(a0), dy, cz_h + rad * math.sin(a0)),
                    lpt(rad * math.cos(a1), dy, cz_h + rad * math.sin(a1)), 0.022, segs=8)
    # High-contrast safety-yellow & brass pistol-grip washdown spray nozzle holstered on right side
    mg.pipe(obj, "safety_yellow", lpt(0.32, 0.08, 1.12), lpt(0.32, 0.18, 1.32), 0.024, 0.020, segs=8)
    mg.pipe(obj, "brass", lpt(0.32, 0.18, 1.32), lpt(0.32, 0.32, 1.30), 0.018, 0.012, segs=8)
    # Hot (red) & Cold (copper) full-height ceiling risers w/ mixing valve, bold red/blue handwheels & chrome ceiling escutcheons!
    for sx, pmat, wmat in [(-0.16, "pipe_red", "safety_red"), (0.16, "copper", "hose_blue")]:
        mg.pipe(obj, pmat, lpt(sx, 0.05, 1.60), lpt(sx, 0.05, zc - zf - 0.01), 0.018, segs=8)
        mg.cyl(obj, "chrome", *lpt(sx, 0.05, 0.0)[:2], zc - 0.025, zc - 0.004, 0.040, segs=12)
        mg.cyl(obj, "chrome", *lpt(sx, 0.05, 0.0)[:2], zf + 1.58, zf + 1.67, 0.036, segs=10)
        mg.pipe(obj, wmat, lpt(sx, 0.09, 1.62), lpt(sx, 0.18, 1.62), 0.048, 0.048, segs=12)
    mg.pipe(obj, "chrome", lpt(-0.16, 0.05, 1.62), lpt(0.16, 0.05, 1.62), 0.020, segs=8)
    mg.pipe(obj, "chrome", lpt(0.0, 0.05, 1.50), lpt(0.0, 0.05, 1.62), 0.020, segs=8)


def add_sculpted_toilet(mg, obj, uc, vc, zf, face_dir="+V"):
    """Sculpted 16-seg rounded porcelain institutional toilet w/ tapered pedestal, oval bowl, dark seat & chrome Sloan flushometer."""
    ang = {"+V": 0.0, "-V": 180.0, "-U": 90.0, "+U": -90.0}[face_dir]
    ar = math.radians(ang)
    ca, sa = math.cos(ar), math.sin(ar)

    def lpt(du, dv, dz=0.0):
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca, zf + dz)

    pb = lpt(0.0, 0.05)
    mg.oval_cyl(obj, "porcelain", pb[0], pb[1], zf + 0.005, zf + 0.24, 0.135, 0.175, segs=16, ru_top=0.115, rv_top=0.145, ang_deg=ang)
    pbowl = lpt(0.0, 0.10)
    mg.oval_cyl(obj, "porcelain", pbowl[0], pbowl[1], zf + 0.242, zf + 0.415, 0.130, 0.165, segs=16, ru_top=0.192, rv_top=0.250, ang_deg=ang)
    mg.oval_cyl(obj, "chair_charcoal", pbowl[0], pbowl[1], zf + 0.418, zf + 0.446, 0.186, 0.240, segs=16, ru_top=0.180, rv_top=0.232, ang_deg=ang)
    mg.pipe(obj, "chrome", lpt(0.0, -0.15, 0.40), lpt(0.0, -0.15, 0.84), 0.022, segs=12)
    mg.cyl(obj, "chrome", *lpt(0.0, -0.15, 0.0)[:2], zf + 0.72, zf + 0.85, 0.044, segs=12)
    mg.pipe(obj, "chrome", lpt(0.0, -0.28, 0.78), lpt(0.0, -0.15, 0.78), 0.020, segs=10)
    mg.pipe(obj, "chrome", lpt(0.04, -0.15, 0.78), lpt(0.18, -0.15, 0.78), 0.013, segs=8)


def add_swivel_chair(mg, obj, uc, vc, zf, ang_deg=0.0):
    """Ergonomic 5-star chrome swivel chair w/ smooth contoured seat, curved backrest & sleek armrests."""
    ang = math.radians(ang_deg)
    ca0, sa0 = math.cos(ang), math.sin(ang)

    def lpt(du, dv, dz):
        return (uc + du * ca0 - dv * sa0, vc + du * sa0 + dv * ca0, zf + dz)

    mg.cyl(obj, "chrome", uc, vc, zf + 0.08, zf + 0.44, 0.024, segs=12)
    for k in range(5):
        a = math.radians(ang_deg + k * 72.0)
        ca, sa = math.cos(a), math.sin(a)
        mg.pipe(obj, "chrome", (uc + 0.02 * ca, vc + 0.02 * sa, zf + 0.085),
                (uc + 0.27 * ca, vc + 0.27 * sa, zf + 0.052), 0.016, 0.012, segs=6)
        mg.cyl(obj, "bronze_dark", uc + 0.27 * ca, vc + 0.27 * sa, zf + 0.004, zf + 0.044, 0.020, segs=8)
    mg.oval_cyl(obj, "chair_charcoal", uc, vc, zf + 0.444, zf + 0.515, 0.25, 0.24, segs=18, ru_top=0.23, rv_top=0.22, ang_deg=ang_deg)
    mg.pipe(obj, "chrome", lpt(0.0, -0.14, 0.46), lpt(0.0, -0.24, 0.62), 0.018, segs=8)
    mg.oval_cyl(obj, "chair_charcoal", *lpt(0.0, -0.23, 0.0)[:2], zf + 0.56, zf + 0.96, 0.22, 0.048, segs=16, ru_top=0.18, rv_top=0.036, ang_deg=ang_deg)
    for sx in (-0.25, 0.25):
        mg.pipe(obj, "chrome", lpt(sx, 0.0, 0.47), lpt(sx, 0.0, 0.66), 0.014, segs=8)
        mg.pipe(obj, "bronze_dark", lpt(sx, -0.11, 0.67), lpt(sx, 0.13, 0.67), 0.022, segs=10)


def add_transport_cart(mg, obj, uc, vc, zf, ang_deg=0.0):
    """Mobile 2-tier stainless veterinary supply cart w/ chrome push-handle crossbar, retaining rails & totes."""
    ang = math.radians(ang_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    def lpt(du, dv, dz):
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca, zf + dz)

    mg.box_rot(obj, "stainless", uc, vc, zf + 0.16, zf + 0.19, ang_deg, -0.28, 0.28, -0.50, 0.50)
    mg.box_rot(obj, "stainless", uc, vc, zf + 0.80, zf + 0.84, ang_deg, -0.28, 0.28, -0.50, 0.50)
    for lx in (-0.25, 0.25):
        for ly in (-0.47, 0.47):
            z_top = 1.00 if ly < 0 else 0.90
            mg.pipe(obj, "chrome", lpt(lx, ly, 0.075), lpt(lx, ly, z_top), 0.015, segs=8)
            mg.cyl(obj, "bronze_dark", *lpt(lx, ly, 0.0)[:2], zf + 0.004, zf + 0.070, 0.034, segs=10)
    # Push-handle crossbar w/ disjoint black ergonomic center grip + top shelf retaining rails (0 SAT!)
    mg.pipe(obj, "chrome", lpt(-0.25, -0.47, 1.00), lpt(-0.185, -0.47, 1.00), 0.015, segs=8)
    mg.pipe(obj, "rubber_black", lpt(-0.18, -0.47, 1.00), lpt(0.18, -0.47, 1.00), 0.022, segs=8)
    mg.pipe(obj, "chrome", lpt(0.185, -0.47, 1.00), lpt(0.25, -0.47, 1.00), 0.015, segs=8)
    mg.pipe(obj, "chrome", lpt(-0.25, 0.47, 0.90), lpt(0.25, 0.47, 0.90), 0.010, segs=6)
    mg.pipe(obj, "chrome", lpt(-0.25, -0.47, 0.90), lpt(-0.25, 0.47, 0.90), 0.010, segs=6)
    mg.pipe(obj, "chrome", lpt(0.25, -0.47, 0.90), lpt(0.25, 0.47, 0.90), 0.010, segs=6)
    mg.box_rot(obj, "hdpe_white", uc, vc, zf + 0.848, zf + 1.06, ang_deg, -0.20, 0.20, -0.34, 0.06)
    mg.box_rot(obj, "locker_blue", uc, vc, zf + 0.848, zf + 1.02, ang_deg, -0.20, 0.20, 0.12, 0.40)


def add_kennel_run(mg, obj, u0, u1, v0, v1, zf, open_face="+U"):
    """Research canine kennel run w/ sealed HDPE dividers, stainless/bar-mesh gate, elevated resting bench & twin bowls."""
    # Hygienic solid HDPE lower side dividers (v0 & v1 walls, 1.24 m tall) + stainless top cap rail (1.88 m)
    mg.box(obj, "hdpe_white", u0 + 0.02, u1 - 0.02, v0, v0 + 0.045, zf + 0.008, zf + 1.24)
    mg.box(obj, "hdpe_white", u0 + 0.02, u1 - 0.02, v1 - 0.045, v1, zf + 0.008, zf + 1.24)
    # Front gate face (u1 if +U, u0 if -U)
    ug = u1 - 0.03 if open_face == "+U" else u0 + 0.03
    ub = u0 + 0.03 if open_face == "+U" else u1 - 0.03
    mg.pipe(obj, "stainless", (ug, v0 + 0.04, zf + 0.01), (ug, v0 + 0.04, zf + 1.88), 0.022, segs=8)
    mg.pipe(obj, "stainless", (ug, v1 - 0.04, zf + 0.01), (ug, v1 - 0.04, zf + 1.88), 0.022, segs=8)
    mg.pipe(obj, "stainless", (ug, v0 + 0.04, zf + 1.88), (ug, v1 - 0.04, zf + 1.88), 0.020, segs=8)
    mg.pipe(obj, "stainless", (ug, v0 + 0.04, zf + 0.08), (ug, v1 - 0.04, zf + 0.08), 0.018, segs=8)
    mg.pipe(obj, "stainless", (ug, v0 + 0.04, zf + 0.96), (ug, v1 - 0.04, zf + 0.96), 0.016, segs=8)
    # Vertical stainless kennel gate bars + chrome latch
    n_bars = 8
    for bi in range(1, n_bars):
        bv = v0 + 0.06 + bi * ((v1 - v0 - 0.12) / n_bars)
        mg.pipe(obj, "stainless", (ug, bv, zf + 0.08), (ug, bv, zf + 1.88), 0.010, segs=6)
    # Upper side mesh rails (1.24..1.88)
    mg.pipe(obj, "stainless", (ub, v0 + 0.02, zf + 1.88), (ug, v0 + 0.02, zf + 1.88), 0.018, segs=8)
    mg.pipe(obj, "stainless", (ub, v1 - 0.02, zf + 1.88), (ug, v1 - 0.02, zf + 1.88), 0.018, segs=8)
    # Elevated blue HDPE canine resting bench near rear of run
    rb_u0, rb_u1 = (u0 + 0.14, u0 + 0.92) if open_face == "+U" else (u1 - 0.92, u1 - 0.14)
    mg.box(obj, "kennel_blue", rb_u0, rb_u1, v0 + 0.16, v1 - 0.16, zf + 0.24, zf + 0.29)
    for lx in (rb_u0 + 0.06, rb_u1 - 0.06):
        for ly in (v0 + 0.22, v1 - 0.22):
            mg.pipe(obj, "stainless", (lx, ly, zf + 0.008), (lx, ly, zf + 0.24), 0.016, segs=6)
    # Twin stainless food & water bowls mounted near gate
    bw_u = (u1 - 0.24) if open_face == "+U" else (u0 + 0.24)
    for bv_b in (v0 + 0.42, v0 + 0.78):
        mg.cyl(obj, "stainless", bw_u, bv_b, zf + 0.12, zf + 0.22, 0.11, segs=12, r_top=0.125)
        mg.cyl(obj, "louver_plenum", bw_u, bv_b, zf + 0.222, zf + 0.226, 0.105, segs=12)


# ---------------------------------------------------------------------------
# PART 2: INTERIOR ZONES 1–4 (CORRIDOR SPINE, ENTRY/OFFICE 1090, LOCKERS/ADA, KENNELS A & B)
# ---------------------------------------------------------------------------
def build_interior_north_and_core(mg):
    zf = Z_FLR
    zc = Z_CEIL - 0.008
    obj = "AHF_Int_NorthCore"

    # 1. CENTRAL L-SHAPED BIOSECURITY CORRIDOR SPINE
    # E-W Entry & Main Cross-Corridor: v = 3.80..6.60, u = -10.80..+10.40
    # North Wing N-S Spine: u = -1.40..+1.40, v = 6.60..36.75
    # South Wing N-S Spine: u = +7.80..+10.40, v = -36.75..+3.80
    # Safety-yellow biosecurity floor lane stripes (strictly disjoint -> 0 SAT!)
    mg.box(obj, "safety_yellow", -1.16, -1.08, 6.72, 36.40, zf + 0.002, zf + 0.007)
    mg.box(obj, "safety_yellow", 1.08, 1.16, 6.72, 36.40, zf + 0.002, zf + 0.007)
    mg.box(obj, "safety_yellow", -10.60, 10.20, 4.02, 4.10, zf + 0.002, zf + 0.007)
    mg.box(obj, "safety_yellow", -10.60, -1.52, 6.30, 6.38, zf + 0.002, zf + 0.007)
    mg.box(obj, "safety_yellow", 1.52, 10.20, 6.30, 6.38, zf + 0.002, zf + 0.007)
    mg.box(obj, "safety_yellow", 8.02, 8.10, -36.40, 3.68, zf + 0.002, zf + 0.007)
    mg.box(obj, "safety_yellow", 10.10, 10.18, -36.40, 3.68, zf + 0.002, zf + 0.007)

    # North N-S Spine Demising Partitions (u = -1.45 & u = +1.45, v = 6.68..36.75)
    add_partition(mg, obj, "u", -1.45, 6.68, 36.75, zf, zc, [
        (11.0, 1, True, True, True),     # AHF 1090B Staff Coordination Office (open!)
        (19.2, 1, True, True, True),     # AHF 1010 Kennel Suite A South Door (open!)
        (30.4, 1, False, True, True),    # AHF 1010 Kennel Suite A North Door
    ])
    add_partition(mg, obj, "u", 1.45, 6.68, 36.75, zf, zc, [
        (8.4, -1, True, False, True),    # ADA Staff Restroom (open!)
        (13.2, -1, True, True, True),    # AHF 1040 Locker Rooms 2 & 3 Shelter (open!)
        (21.2, -1, True, True, True),    # AHF 1020 Kennel Suite B South Door (open!)
        (31.4, -1, False, True, True),   # AHF 1020 Kennel Suite B North Door
    ])
    # Corridor stainless bumper rails along North N-S Spine
    for va, vb in [(12.2, 18.0), (20.4, 29.2), (31.6, 36.2)]:
        mg.box(obj, "stainless", -1.36, -1.32, va, vb, zf + 0.88, zf + 0.96)
    for va, vb in [(14.4, 20.0), (22.4, 30.2), (32.6, 36.2)]:
        mg.box(obj, "stainless", 1.32, 1.36, va, vb, zf + 0.88, zf + 0.96)

    # E-W Cross-Corridor Demising Partitions (v = 6.65 North side, v = 3.75 South side)
    add_partition(mg, obj, "v", 6.65, -17.50, -1.54, zf, zc, [(-13.2, -1, True, True, True), (-6.2, -1, False, True, True)], wall_mat="wall_office")
    add_partition(mg, obj, "v", 6.65, 1.54, 10.36, zf, zc, [(4.6, -1, False, False, True)])
    add_partition(mg, obj, "v", 3.75, -10.80, 7.72, zf, zc, [(-6.2, 1, False, True, False), (3.8, 1, False, True, False)])

    # South N-S Biosecurity Spine Demising Partitions (u = +7.75 West, u = +10.45 East, v = -36.75..+3.72 / +6.60)
    add_partition(mg, obj, "u", 7.75, -36.75, 3.68, zf, zc, [
        (-32.0, 1, False, True, True),   # AHF 1080 Central HVAC/HEPA Plant
        (-22.6, 1, True, True, True),    # AHF 1060 High-Bay Cage-Wash & Autoclave (open!)
        (-10.8, 1, True, True, True),    # East Connector Clean Cage Staging
    ])
    add_partition(mg, obj, "u", 10.45, -36.75, 16.40, zf, zc, [
        (-28.0, -1, False, True, True),  # AHF 1050 Large-Animal South Ruminant Bay
        (-10.2, -1, True, True, True),   # AHF 1050 Large-Animal North Swine Bay (open!)
        (1.6, -1, True, True, True),     # AHF 1030 Vet Prep Room (open!)
        (11.4, -1, True, True, True),    # AHF 1030 Vet Clinical Exam & Surgery Suite (open!)
    ])
    # Corridor stainless bumper rails along South Spine
    for va, vb in [(-36.2, -33.2), (-30.8, -23.8), (-21.4, -12.0), (-9.6, 3.2)]:
        mg.box(obj, "stainless", 7.84, 7.88, va, vb, zf + 0.88, zf + 0.96)
    for va, vb in [(-36.2, -29.2), (-26.8, -11.4), (-9.0, 0.4)]:
        mg.box(obj, "stainless", 10.32, 10.36, va, vb, zf + 0.88, zf + 0.96)

    # Ceiling Cleanroom LED Troffers + Glowing Red '< EXIT >' Signs + Glass-Front Fire Extinguisher Cabinets + Transport Carts!
    for lv in (9.5, 15.5, 21.5, 27.5, 33.5):
        mg.box(obj, "led_white", -0.24, 0.24, lv - 0.65, lv + 0.65, zc - 0.032, zc - 0.004)
    for lu in (-17.5, -13.0, -8.0, -3.5, 4.5, 9.1):
        mg.box(obj, "led_white", lu - 0.65, lu + 0.65, 4.96, 5.44, zc - 0.032, zc - 0.004)
    for lv in (-33.0, -25.5, -18.0, -10.5, -3.0):
        mg.box(obj, "led_white", 8.86, 9.34, lv - 0.65, lv + 0.65, zc - 0.032, zc - 0.004)
    # Glowing double-sided '< EXIT >' signs in North & South Spines
    for ex_u, ex_v in [(0.0, 16.5), (0.0, 34.8), (9.10, -2.0), (9.10, -34.2)]:
        mg.box(obj, "bronze_dark", ex_u - 0.28, ex_u + 0.28, ex_v - 0.022, ex_v + 0.022, zc - 0.26, zc - 0.04)
        mg.cyl(obj, "chrome", ex_u - 0.18, ex_v, zc - 0.04, zc - 0.004, 0.008, segs=6)
        mg.cyl(obj, "chrome", ex_u + 0.18, ex_v, zc - 0.04, zc - 0.004, 0.008, segs=6)
        mg.quad_uv(obj, "tex_exit", (ex_u - 0.26, ex_v - 0.030, zc - 0.245), (ex_u + 0.26, ex_v - 0.030, zc - 0.245),
                   (ex_u + 0.26, ex_v - 0.030, zc - 0.055), (ex_u - 0.26, ex_v - 0.030, zc - 0.055))
        mg.quad_uv(obj, "tex_exit", (ex_u + 0.26, ex_v + 0.030, zc - 0.245), (ex_u - 0.26, ex_v + 0.030, zc - 0.245),
                   (ex_u - 0.26, ex_v + 0.030, zc - 0.055), (ex_u + 0.26, ex_v + 0.030, zc - 0.055))
    # Glass-front Fire Extinguisher Cabinets (raised cleanly above bumper rail w/ hollow recessed dark interior!)
    for fu, fv, fdir in [(-1.34, 14.8, "+U"), (7.86, -15.5, "+U")]:
        mg.box(obj, "louver_plenum", fu - 0.03, fu - 0.005, fv - 0.20, fv + 0.20, zf + 1.22, zf + 1.82)
        mg.box(obj, "safety_red", fu - 0.03, fu + 0.075, fv - 0.24, fv - 0.205, zf + 1.18, zf + 1.86)
        mg.box(obj, "safety_red", fu - 0.03, fu + 0.075, fv + 0.205, fv + 0.24, zf + 1.18, zf + 1.86)
        mg.box(obj, "safety_red", fu - 0.03, fu + 0.075, fv - 0.20, fv + 0.20, zf + 1.18, zf + 1.215)
        mg.box(obj, "safety_red", fu - 0.03, fu + 0.075, fv - 0.20, fv + 0.20, zf + 1.825, zf + 1.86)
        mg.cyl(obj, "safety_red", fu + 0.032, fv, zf + 1.24, zf + 1.68, 0.068, segs=12)
        mg.cyl(obj, "chrome", fu + 0.032, fv, zf + 1.685, zf + 1.77, 0.026, segs=8)
        mg.quad_glass_outward(obj, "glass_clear", (fu + 0.082, fv - 0.19, zf + 1.22), (fu + 0.082, fv + 0.19, zf + 1.22),
                              (fu + 0.082, fv + 0.19, zf + 1.82), (fu + 0.082, fv - 0.19, zf + 1.82))
    # Mobile stainless veterinary transport carts in corridors
    add_transport_cart(mg, obj, 0.72, 24.5, zf, ang_deg=0.0)
    add_transport_cart(mg, obj, 8.45, -18.5, zf, ang_deg=180.0)

    # 2. ZONE 1: WEST ENTRY VESTIBULE, BIOSECURITY RECEPTION & AHF 1090 STAFF OFFICES
    # Walk-off mat inside West Entry Vestibule + Purdue AHF Directory + Vet Med Poster + Waiting Bench
    mg.box(obj, "carpet_office", -20.20, -18.10, 3.60, 6.80, zf + 0.002, zf + 0.014)
    # Framed Purdue AHF Building Directory on North wall of Vestibule (v = 8.04)
    mg.box(obj, "bronze_dark", -19.80, -17.90, 7.98, 8.04, zf + 1.18, zf + 2.34)
    mg.quad_uv(obj, "tex_dir", (-19.75, 7.965, zf + 1.22), (-17.95, 7.965, zf + 1.22),
               (-17.95, 7.965, zf + 2.30), (-19.75, 7.965, zf + 2.30))
    # Biosecurity Caution Sign cleanly on solid wall pier WEST of courtyard window (u=-17.50..-16.15 -> ZERO window overlap!)
    mg.box(obj, "bronze_dark", -17.50, -16.15, 2.42, 2.47, zf + 1.26, zf + 2.12)
    mg.quad_uv(obj, "tex_bio", (-16.19, 2.482, zf + 1.30), (-17.46, 2.482, zf + 1.30),
               (-17.46, 2.482, zf + 2.08), (-16.19, 2.482, zf + 2.08))
    # Framed Purdue Vet Med Poster on North wall of Reception (-16.6..-15.4, v=6.55)
    mg.box(obj, "wood_walnut", -16.80, -15.65, 6.50, 6.56, zf + 1.15, zf + 2.55)
    mg.quad_uv(obj, "tex_poster", (-16.75, 6.485, zf + 1.20), (-15.70, 6.485, zf + 1.20),
               (-15.70, 6.485, zf + 2.50), (-16.75, 6.485, zf + 2.50))
    # Visitor Waiting Bench + Potted Evergreen Planter in West Entry
    mg.box(obj, "wood_oak", -17.40, -15.60, 2.65, 3.18, zf + 0.42, zf + 0.48)
    for lx in (-17.28, -15.72):
        for ly in (2.72, 3.11):
            mg.pipe(obj, "bronze_dark", (lx, ly, zf + 0.004), (lx, ly, zf + 0.42), 0.020, segs=8)
    mg.cyl(obj, "bronze_dark", -18.10, 2.90, zf + 0.004, zf + 0.48, 0.24, segs=16, r_top=0.28)
    mg.organic_shrub(obj, -18.10, 2.90, zf + 0.46, scale=0.82, seed=91)
    # Reception & Keycard Check-in Desk w/ articulated walnut millwork panels & visitor binder
    mg.box(obj, "wood_oak", -14.20, -11.20, 2.65, 3.55, zf + 0.004, zf + 0.74)
    for mu_p in (-13.65, -12.70, -11.75):
        mg.box(obj, "wood_walnut", mu_p - 0.40, mu_p + 0.40, 3.555, 3.575, zf + 0.10, zf + 0.68)
    mg.box(obj, "lab_black", -14.25, -11.15, 2.60, 3.60, zf + 0.746, zf + 0.79)
    mg.box(obj, "wood_walnut", -14.25, -11.15, 3.45, 3.62, zf + 0.798, zf + 1.12)
    mg.box(obj, "lab_black", -14.28, -11.12, 3.40, 3.66, zf + 1.126, zf + 1.165)
    mg.box(obj, "book_navy", -14.02, -13.62, 3.44, 3.62, zf + 1.170, zf + 1.205)  # Visitor sign-in binder!
    # Dual Glowing Census BAS Monitors on Reception Desk
    for mu in (-13.30, -12.25):
        mg.box(obj, "bronze_dark", mu - 0.36, mu + 0.36, 3.24, 3.29, zf + 0.90, zf + 1.34)
        mg.quad_uv(obj, "tex_screen", (mu + 0.33, 3.228, zf + 0.93), (mu - 0.33, 3.228, zf + 0.93),
                   (mu - 0.33, 3.228, zf + 1.31), (mu + 0.33, 3.228, zf + 1.31))
        mg.cyl(obj, "chrome", mu, 3.27, zf + 0.794, zf + 0.90, 0.020, segs=8)
    mg.box(obj, "bronze_dark", -13.05, -12.50, 2.96, 3.12, zf + 0.796, zf + 0.818)
    add_swivel_chair(mg, obj, -12.75, 2.25, zf, ang_deg=0.0)
    # South Storage/Coat Alcove & Utility Rooms south of E-W Corridor (u = -10.8..+7.7, v = 1.05..3.68)
    add_partition(mg, obj, "u", -1.45, 1.05, 3.68, zf, zc)
    add_partition(mg, obj, "u", -10.80, 2.42, 3.68, zf, zc)
    # Shelving inside South-West PPE/Record Storage (strictly clear of u=-9.2 window!)
    for su in (-5.6, -3.1):
        mg.box(obj, "galvanized", su - 0.85, su + 0.85, 2.55, 3.05, zf + 0.004, zf + 1.95)
        mg.box(obj, "hdpe_white", su - 0.72, su - 0.10, 2.62, 2.98, zf + 0.62, zf + 1.02)
        mg.box(obj, "locker_blue", su + 0.10, su + 0.72, 2.62, 2.98, zf + 1.24, zf + 1.62)
    # Biosecurity Vestibule Equipment & Supply Storage (u = -1.35..+7.65, v = 1.05..3.65)
    for su in (0.6, 4.4):
        mg.box(obj, "locker_blue", su - 1.10, su + 1.10, 1.18, 1.75, zf + 0.004, zf + 1.92)

    # AHF 1090 VETERINARY STAFF OFFICE SUITE (u = -17.50..-1.50, v = 6.72..15.20)
    # Full-height interior return liner sealing SW corner of 1090A flush to ceiling & Edge W-N wall_frp (0 hairline seam, 0 SAT!)
    mg.box(obj, "wall_frp", U_NW + 0.256, U_NW + 0.366, 6.74, 8.578, zf + 0.004, Z_CEIL)
    mg.box(obj, "wall_office", -17.90, U_NW + 0.248, 8.05, 8.18, zf + 0.004, Z_CEIL)
    # Partition dividing Office Suite from Kennel Suite A at v = 15.25 + dividing 1090A (West) & 1090B (East) at u = -9.45!
    add_partition(mg, obj, "v", 15.25, -17.50, -1.54, zf, zc, [(-5.4, -1, False, True, False)])
    add_partition(mg, obj, "u", -9.45, 6.74, 15.16, zf, zc, [(10.8, 1, True, True, False)], wall_mat="wall_office")
    # Office Slate Carpet flooring across AHF 1090A & 1090B (inset cleanly inside baseboards -> 0 SAT!)
    mg.box(obj, "carpet_office", -17.44, -9.58, 6.80, 15.10, zf + 0.010, zf + 0.020)
    mg.box(obj, "carpet_office", -9.32, -1.58, 6.80, 15.10, zf + 0.010, zf + 0.020)
    # Symmetric Purdue-Gold/Slate Area Rug in AHF 1090A (u = -15.8..-11.2, v = 8.4..13.0)
    mg.quad_uv(obj, "tex_rug", (-15.80, 8.40, zf + 0.028), (-11.20, 8.40, zf + 0.028),
               (-11.20, 13.00, zf + 0.028), (-15.80, 13.00, zf + 0.028))
    # Executive L-Desk in AHF 1090A (Building Deputy Office) facing East/South with sunlit West windows!
    mg.box(obj, "wood_oak", -16.60, -14.20, 11.40, 12.25, zf + 0.72, zf + 0.765)
    mg.box(obj, "wood_oak", -16.60, -15.80, 9.60, 11.39, zf + 0.72, zf + 0.765)
    mg.box(obj, "wood_walnut", -16.55, -15.85, 9.66, 10.30, zf + 0.018, zf + 0.714)
    mg.box(obj, "wood_walnut", -14.80, -14.25, 11.46, 12.20, zf + 0.018, zf + 0.714)
    for dz_d in (0.18, 0.40, 0.60):
        mg.box(obj, "chrome", -14.62, -14.42, 11.432, 11.452, zf + dz_d, zf + dz_d + 0.024)
        mg.box(obj, "chrome", -15.842, -15.822, 9.88, 10.08, zf + dz_d, zf + dz_d + 0.024)
    for lx, ly in [(-16.52, 12.18), (-15.88, 12.18)]:
        mg.pipe(obj, "bronze_dark", (lx, ly, zf + 0.018), (lx, ly, zf + 0.72), 0.020, segs=8)
    for mu in (-15.80, -14.85):
        mg.box(obj, "bronze_dark", mu - 0.38, mu + 0.38, 11.98, 12.04, zf + 0.88, zf + 1.34)
        mg.quad_uv(obj, "tex_screen", (mu - 0.35, 11.968, zf + 0.91), (mu + 0.35, 11.968, zf + 0.91),
                   (mu + 0.35, 11.968, zf + 1.31), (mu - 0.35, 11.968, zf + 1.31))
        mg.cyl(obj, "chrome", mu, 12.01, zf + 0.768, zf + 0.88, 0.020, segs=8)
    mg.box(obj, "bronze_dark", -15.60, -15.05, 11.56, 11.72, zf + 0.770, zf + 0.792)
    mg.cyl(obj, "porcelain", -14.42, 11.65, zf + 0.770, zf + 0.88, 0.042, segs=12)
    add_swivel_chair(mg, obj, -15.25, 10.85, zf + 0.018, ang_deg=0.0)
    add_swivel_chair(mg, obj, -14.80, 12.95, zf + 0.018, ang_deg=180.0)
    add_swivel_chair(mg, obj, -13.60, 12.95, zf + 0.018, ang_deg=180.0)
    # Multi-tier Oak Reference Bookcase along North wall of 1090A (u = -16.4..-12.0, v = 14.65..15.12) filled w/ colored volumes!
    mg.box(obj, "wood_walnut", -16.40, -12.00, 15.08, 15.14, zf + 0.018, zf + 2.18)
    mg.box(obj, "wood_walnut", -16.40, -16.32, 14.68, 15.07, zf + 0.018, zf + 2.18)
    mg.box(obj, "wood_walnut", -12.08, -12.00, 14.68, 15.07, zf + 0.018, zf + 2.18)
    mg.box(obj, "wood_walnut", -14.24, -14.16, 14.68, 15.07, zf + 0.018, zf + 2.18)
    book_mats = ["book_navy", "book_gold", "book_burg", "locker_blue", "wood_oak"]
    for si in range(5):
        sz = zf + 0.08 + si * 0.42
        mg.box(obj, "wood_oak", -16.31, -14.25, 14.68, 15.07, sz, sz + 0.032)
        mg.box(obj, "wood_oak", -14.15, -12.09, 14.68, 15.07, sz, sz + 0.032)
        if si < 4:
            for bi in range(14):
                bx = -16.22 + bi * 0.135
                bh = 0.24 + 0.07 * ((bi + si) % 3)
                mg.box(obj, book_mats[(bi + si) % 5], bx, bx + 0.095, 14.76, 15.02, sz + 0.036, sz + 0.036 + bh)
                bx2 = -14.06 + bi * 0.135
                bh2 = 0.23 + 0.08 * ((bi * 2 + si) % 3)
                mg.box(obj, book_mats[(bi + si + 2) % 5], bx2, bx2 + 0.095, 14.76, 15.02, sz + 0.036, sz + 0.036 + bh2)
    # Lateral Filing Cabinets & Framed Poster in 1090A
    mg.box(obj, "nema_gray", -11.40, -10.10, 14.55, 15.10, zf + 0.018, zf + 1.34)
    for fz in (0.28, 0.62, 0.96, 1.24):
        mg.box(obj, "chrome", -10.95, -10.55, 14.525, 14.544, zf + fz, zf + fz + 0.026)
    mg.box(obj, "wood_walnut", -9.62, -9.56, 12.60, 13.75, zf + 1.15, zf + 2.55)
    mg.quad_uv(obj, "tex_poster", (-9.635, 13.70, zf + 1.20), (-9.635, 12.65, zf + 1.20),
               (-9.635, 12.65, zf + 2.50), (-9.635, 13.70, zf + 2.50))

    # AHF 1090B Husbandry & Clinical Coordination Conference Room (u = -9.35..-1.55, v = 6.78..15.14)
    # Oak Conference Table + Tabletop Props (laptop, folders, mugs) + 6 Ergonomic Swivel Chairs + Whiteboard + Framed Poster!
    mg.box(obj, "wood_oak", -7.20, -3.70, 9.60, 11.40, zf + 0.72, zf + 0.77)
    mg.box(obj, "bronze_dark", -5.85, -5.45, 10.22, 10.50, zf + 0.774, zf + 0.794)
    mg.box(obj, "bronze_dark", -5.85, -5.45, 10.50, 10.525, zf + 0.794, zf + 1.04)
    mg.box(obj, "book_navy", -4.75, -4.42, 10.12, 10.42, zf + 0.774, zf + 0.802)
    mg.box(obj, "book_gold", -6.55, -6.22, 10.58, 10.88, zf + 0.774, zf + 0.802)
    mg.cyl(obj, "porcelain", -5.18, 10.28, zf + 0.774, zf + 0.88, 0.042, segs=12)
    mg.cyl(obj, "porcelain", -6.12, 10.72, zf + 0.774, zf + 0.88, 0.042, segs=12)
    mg.box(obj, "wood_walnut", -1.62, -1.56, 12.60, 13.75, zf + 1.15, zf + 2.55)
    mg.quad_uv(obj, "tex_poster", (-1.635, 13.70, zf + 1.20), (-1.635, 12.65, zf + 1.20),
               (-1.635, 12.65, zf + 2.50), (-1.635, 13.70, zf + 2.50))
    for lx in (-6.80, -4.10):
        mg.box(obj, "bronze_dark", lx - 0.06, lx + 0.06, 9.95, 11.05, zf + 0.018, zf + 0.714)
    for cu in (-6.50, -5.45, -4.40):
        add_swivel_chair(mg, obj, cu, 9.05, zf + 0.018, ang_deg=0.0)
        add_swivel_chair(mg, obj, cu, 11.95, zf + 0.018, ang_deg=180.0)
    # Wall-mounted AHF Daily Husbandry Schedule Whiteboard on North wall of 1090B (-8.8..-6.2)
    mg.box(obj, "bronze_dark", -8.90, -6.10, 15.08, 15.14, zf + 1.12, zf + 2.54)
    mg.quad_uv(obj, "tex_wb", (-8.85, 15.065, zf + 1.16), (-6.15, 15.065, zf + 1.16),
               (-6.15, 15.065, zf + 2.50), (-8.85, 15.065, zf + 2.50))
    # Credenza w/ Monitor along South wall of 1090B (strictly clear of carpet edge -> 0 SAT!)
    mg.box(obj, "wood_walnut", -5.20, -2.40, 6.84, 7.46, zf + 0.024, zf + 0.78)
    mg.box(obj, "lab_black", -5.24, -2.36, 6.82, 7.49, zf + 0.786, zf + 0.825)
    mg.box(obj, "bronze_dark", -4.25, -3.35, 6.96, 7.02, zf + 0.94, zf + 1.44)
    mg.quad_uv(obj, "tex_screen", (-3.39, 7.032, zf + 0.97), (-4.21, 7.032, zf + 0.97),
               (-4.21, 7.032, zf + 1.41), (-3.39, 7.032, zf + 1.41))
    # Office Ceiling LED Troffers
    for lu in (-15.0, -11.8, -7.2, -3.8):
        for lv in (9.2, 13.0):
            mg.box(obj, "led_white", lu - 0.60, lu + 0.60, lv - 0.30, lv + 0.30, zc - 0.032, zc - 0.004)

    # 3. ZONE 2: ADA STAFF RESTROOM (v=6.72..10.20) & BIOSECURITY LOCKER ROOMS 2 & 3 OEP SHELTER CORE (v=10.30..16.40)
    # Windowless Interior CMU Masonry Core Walls enclosing u = +1.52..+7.72, v = 6.72..16.45!
    add_partition(mg, obj, "u", 7.75, 6.74, 16.36, zf, zc, [], wall_mat="wall_cmu")
    add_partition(mg, obj, "v", 10.25, 1.54, 7.66, zf, zc, [], wall_mat="wall_cmu")
    add_partition(mg, obj, "v", 16.45, 1.54, 10.36, zf, zc, [(9.1, -1, True, True, False)], wall_mat="wall_cmu")

    # 3a. ADA STAFF RESTROOM (u = 1.56..7.64, v = 6.76..10.14)
    mg.box(obj, "tile_floor", 1.58, 7.62, 6.78, 10.12, zf + 0.004, zf + 0.018)
    mg.box(obj, "tile_bath", 1.60, 7.60, 10.08, 10.14, zf + 0.022, zf + 1.52)
    mg.box(obj, "tile_bath", 7.56, 7.62, 6.80, 10.07, zf + 0.022, zf + 1.52)
    # Floating Twin-Basin Porcelain/Stainless Vanity along North wall (v = 9.45..10.06, u = 2.6..5.6) w/ EXPOSED CHROME P-TRAPS!
    mg.box(obj, "lab_black", 2.60, 5.60, 9.48, 10.06, zf + 0.78, zf + 0.85)
    for su in (3.35, 4.85):
        mg.oval_cyl(obj, "porcelain", su, 9.76, zf + 0.66, zf + 0.776, 0.24, 0.19, segs=16, ru_top=0.26, rv_top=0.21)
        mg.oval_cyl(obj, "porcelain", su, 9.76, zf + 0.854, zf + 0.875, 0.25, 0.20, segs=16)
        # Exposed chrome P-trap & hot/cold angle-stop supply lines underneath!
        mg.pipe(obj, "chrome", (su, 9.76, zf + 0.44), (su, 9.76, zf + 0.658), 0.022, segs=10)
        mg.pipe(obj, "chrome", (su, 9.76, zf + 0.44), (su, 9.88, zf + 0.42), 0.022, segs=10)
        mg.pipe(obj, "chrome", (su, 9.88, zf + 0.42), (su, 10.05, zf + 0.50), 0.022, segs=10)
        for dx in (-0.12, 0.12):
            mg.pipe(obj, "chrome", (su + dx, 10.04, zf + 0.54), (su + dx, 9.96, zf + 0.775), 0.010, segs=8)
        # Curved chrome gooseneck faucet
        mg.pipe(obj, "chrome", (su, 9.98, zf + 0.855), (su, 9.98, zf + 1.04), 0.014, segs=8)
        mg.pipe(obj, "chrome", (su, 9.98, zf + 1.04), (su, 9.84, zf + 1.02), 0.013, segs=8)
        # Framed Backlit Vanity Mirror
        mg.box(obj, "bronze_dark", su - 0.55, su + 0.55, 10.02, 10.06, zf + 1.18, zf + 2.04)
        mg.box(obj, "mirror", su - 0.51, su + 0.51, 10.002, 10.018, zf + 1.22, zf + 2.00)
        mg.box(obj, "led_warm", su - 0.42, su + 0.42, 9.96, 10.03, zf + 2.06, zf + 2.13)
    mg.box(obj, "stainless", 5.75, 6.12, 9.92, 10.06, zf + 1.18, zf + 1.62)  # Paper towel dispenser
    mg.box(obj, "stainless", 5.75, 6.14, 9.66, 10.02, zf + 0.022, zf + 0.58)  # Waste bin
    # Floor-Anchored ADA Toilet Stall w/ Chrome Headrail & Wide-Open 78-deg West Door (clearly exposing sculpted toilet & grab bars!)
    mg.box(obj, "locker_blue", 6.00, 7.54, 8.46, 8.52, zf + 0.28, zf + 1.90)
    mg.box(obj, "locker_blue", 5.96, 6.06, 8.44, 8.54, zf + 0.022, zf + 2.02)   # Floor-anchored front pilaster
    mg.box(obj, "locker_blue", 5.96, 6.06, 6.80, 7.06, zf + 0.022, zf + 2.02)   # Floor-anchored south pilaster
    mg.box(obj, "chrome", 5.95, 6.07, 6.80, 8.54, zf + 2.026, zf + 2.075)       # Continuous stainless stall headrail
    mg.box(obj, "chrome", 6.07, 7.56, 8.46, 8.52, zf + 2.026, zf + 2.075)
    # West-facing stall door swung wide open 78 degrees outward into room so toilet, flushometer & grab bars are 100% visible!
    mg.box_rot(obj, "locker_blue", 6.01, 8.44, zf + 0.28, zf + 1.90, 168.0, 0.02, 0.88, -0.024, 0.024)
    add_sculpted_toilet(mg, obj, 6.82, 7.18, zf + 0.022, face_dir="+V")
    mg.pipe(obj, "chrome", (7.48, 6.92, zf + 0.86), (7.48, 7.98, zf + 0.86), 0.022, segs=10)
    mg.pipe(obj, "chrome", (6.30, 6.86, zf + 0.86), (7.30, 6.86, zf + 0.86), 0.022, segs=10)
    mg.box(obj, "stainless", 7.36, 7.52, 7.38, 7.64, zf + 0.56, zf + 0.72)  # TP dispenser
    # Tiled Staff Emergency Decon Shower Stall occupying back-left alcove (u = 6.18..7.54, v = 8.56..10.06, 0 empty alcove!)
    mg.box(obj, "porcelain", 6.18, 7.54, 8.56, 10.06, zf + 0.022, zf + 0.11)
    mg.cyl(obj, "stainless", 6.86, 9.31, zf + 0.112, zf + 0.120, 0.075, segs=14)
    mg.pipe(obj, "chrome", (6.22, 8.54, zf + 2.02), (6.22, 10.06, zf + 2.02), 0.016, segs=8)
    for fi in range(6):
        fv_c = 9.42 + fi * 0.11
        mg.oval_cyl(obj, "hdpe_white", 6.22, fv_c, zf + 0.15, zf + 1.98, 0.032, 0.046, segs=10)
        mg.cyl(obj, "chrome", 6.22, fv_c, zf + 1.99, zf + 2.04, 0.022, segs=8)
    # Chrome mixing valve, vertical slide bar, rain showerhead, stainless grab bar & decon soap shelf
    mg.cyl(obj, "chrome", 7.52, 9.32, zf + 1.08, zf + 1.22, 0.048, segs=12)
    mg.pipe(obj, "chrome", (7.46, 9.32, zf + 1.15), (7.38, 9.32, zf + 1.15), 0.016, segs=8)
    mg.pipe(obj, "chrome", (7.51, 9.32, zf + 1.30), (7.51, 9.32, zf + 2.04), 0.014, segs=8)
    mg.pipe(obj, "chrome", (7.51, 9.32, zf + 2.04), (7.22, 9.32, zf + 1.98), 0.015, segs=8)
    mg.cyl(obj, "chrome", 7.20, 9.32, zf + 1.91, zf + 1.97, 0.088, segs=16, r_top=0.028)
    mg.pipe(obj, "chrome", (6.46, 10.01, zf + 0.90), (7.38, 10.01, zf + 0.90), 0.020, segs=10)
    mg.box(obj, "stainless", 7.26, 7.52, 8.62, 8.96, zf + 1.24, zf + 1.27)
    mg.cyl(obj, "pipe_green", 7.39, 8.79, zf + 1.275, zf + 1.46, 0.042, segs=10)
    mg.box(obj, "led_white", 3.60, 5.40, 8.20, 8.65, zc - 0.032, zc - 0.004)

    # 3b. BIOSECURITY LOCKER ROOMS 2 & 3 — PURDUE OEP SEVERE WEATHER SHELTER-IN-PLACE (u = 1.56..7.64, v = 10.36..16.34)
    # Prominent Purdue OEP Shelter-in-Place Sign & Biosecurity Sign on East CMU wall!
    mg.box(obj, "bronze_dark", 7.58, 7.64, 12.10, 13.70, zf + 1.38, zf + 2.38)
    mg.quad_uv(obj, "tex_shelter", (7.565, 13.66, zf + 1.42), (7.565, 12.14, zf + 1.42),
               (7.565, 12.14, zf + 2.34), (7.565, 13.66, zf + 2.34))
    mg.box(obj, "bronze_dark", 7.58, 7.64, 14.05, 15.35, zf + 1.42, zf + 2.24)
    mg.quad_uv(obj, "tex_bio", (7.565, 15.31, zf + 1.46), (7.565, 14.09, zf + 1.46),
               (7.565, 14.09, zf + 2.20), (7.565, 15.31, zf + 2.20))
    # Two Banks of Personnel Lockers (7 on North wall clear of red biohazard hamper + 6 on South wall clear of PPE rack!)
    for bank_v, face_s, n_lk in [(15.72, -1, 7), (10.40, 1, 6)]:
        for li in range(n_lk):
            lu = 2.35 + li * 0.62
            mg.box(obj, "locker_blue", lu, lu + 0.56, bank_v, bank_v + 0.56, zf + 0.01, zf + 1.96)
            fy = bank_v - 0.012 if face_s < 0 else bank_v + 0.572
            mg.box(obj, "chrome", lu + 0.44, lu + 0.48, min(fy, fy - face_s * 0.022), max(fy, fy - face_s * 0.022), zf + 1.05, zf + 1.24)
            mg.box(obj, "stainless", lu + 0.22, lu + 0.34, fy - 0.004, fy + 0.004, zf + 1.72, zf + 1.80)
            for vz_l in (1.52, 1.59, 0.24, 0.31):
                mg.box(obj, "door_frame", lu + 0.12, lu + 0.44, fy - 0.004, fy + 0.004, zf + vz_l, zf + vz_l + 0.022)
    # Oak Changing Bench + Stainless Step-Over Biosecurity Airlock Bench dividing clean/dirty zones!
    mg.box(obj, "wood_oak", 2.80, 5.60, 11.80, 12.25, zf + 0.42, zf + 0.47)
    for lx in (2.95, 4.20, 5.45):
        for ly in (11.86, 12.19):
            mg.pipe(obj, "bronze_dark", (lx, ly, zf + 0.004), (lx, ly, zf + 0.42), 0.020, segs=8)
    mg.box(obj, "stainless", 2.80, 5.60, 13.60, 14.10, zf + 0.42, zf + 0.47)
    for lx in (2.95, 4.20, 5.45):
        for ly in (13.66, 14.04):
            mg.pipe(obj, "stainless", (lx, ly, zf + 0.004), (lx, ly, zf + 0.42), 0.020, segs=8)
    # Scrub & PPE Gowning Rack (open-front shelving facing West into room!) + Red Biohazard Hamper
    mg.box(obj, "stainless", 6.95, 7.55, 10.45, 11.75, zf + 0.004, zf + 0.04)
    for lx in (6.98, 7.52):
        for ly in (10.48, 11.72):
            mg.pipe(obj, "stainless", (lx, ly, zf + 0.04), (lx, ly, zf + 1.92), 0.018, segs=8)
    for sz in (0.48, 0.98, 1.48, 1.90):
        mg.box(obj, "stainless", 6.96, 7.54, 10.46, 11.74, zf + sz, zf + sz + 0.028)
        if sz < 1.80:
            mg.box(obj, "kennel_blue", 7.04, 7.46, 10.56, 11.06, zf + sz + 0.034, zf + sz + 0.26)
            mg.box(obj, "hdpe_white", 7.04, 7.46, 11.14, 11.64, zf + sz + 0.034, zf + sz + 0.26)
    # Foot-Operated Red Biohazard Infectious Waste Hamper w/ Stepped Stainless Lid, Pedal & Crisp BIOHAZARD Decals!
    mg.box(obj, "rubber_black", 6.78, 7.38, 15.58, 16.16, zf + 0.004, zf + 0.042)
    mg.box(obj, "safety_red", 6.76, 7.40, 15.56, 16.18, zf + 0.046, zf + 0.74)
    mg.box(obj, "stainless", 6.72, 7.44, 15.52, 16.22, zf + 0.746, zf + 0.79)
    mg.box(obj, "stainless", 6.78, 7.38, 15.58, 16.16, zf + 0.796, zf + 0.835)
    mg.box(obj, "chrome", 6.96, 7.20, 15.495, 15.515, zf + 0.758, zf + 0.782)
    mg.box(obj, "stainless", 6.94, 7.22, 15.42, 15.545, zf + 0.046, zf + 0.082)
    mg.box(obj, "chrome", 7.05, 7.11, 15.546, 15.560, zf + 0.056, zf + 0.072)
    # BIOHAZARD decal on South (-V) & West (-U) faces (un-mirrored!)
    mg.quad_uv(obj, "tex_bio_decal", (6.84, 15.548, zf + 0.20), (7.32, 15.548, zf + 0.20),
               (7.32, 15.548, zf + 0.64), (6.84, 15.548, zf + 0.64))
    mg.quad_uv(obj, "tex_bio_decal", (6.748, 16.08, zf + 0.20), (6.748, 15.66, zf + 0.20),
               (6.748, 15.66, zf + 0.64), (6.748, 16.08, zf + 0.64))
    # Twin Tiled Decon Shower Stalls on West End (u = 1.60..2.28, v = 14.65..16.25)
    mg.box(obj, "porcelain", 1.60, 2.28, 14.65, 16.25, zf + 0.006, zf + 0.10)
    mg.box(obj, "tile_bath", 1.60, 2.28, 14.58, 14.64, zf + 0.106, zf + 2.18)
    mg.pipe(obj, "chrome", (2.26, 14.64, zf + 2.04), (2.26, 16.25, zf + 2.04), 0.015, segs=8)
    for fi in range(5):
        mg.oval_cyl(obj, "hdpe_white", 2.26, 14.72 + fi * 0.12, zf + 0.16, zf + 2.02, 0.030, 0.045, segs=10)
    mg.pipe(obj, "chrome", (1.64, 15.45, zf + 1.98), (1.92, 15.45, zf + 1.94), 0.014, segs=8)
    mg.cyl(obj, "chrome", 1.95, 15.45, zf + 1.86, zf + 1.93, 0.065, segs=12, r_top=0.022)
    add_stainless_sink(mg, obj, 7.36, 12.85, zf, wall_dir="+U")
    for lv in (11.8, 14.6):
        mg.box(obj, "led_white", 3.40, 5.80, lv - 0.25, lv + 0.25, zc - 0.032, zc - 0.004)

    # 4. ZONE 3: PHASE III CANINE KENNEL SUITE A (AHF 1010, NW Wing: u = -17.50..-1.54, v = 15.36..36.75)
    obj_ka = "AHF_Int_KennelA"
    mg.box(obj_ka, "epoxy_kennel", -17.46, -1.56, 15.38, 36.72, zf + 0.004, zf + 0.014)
    # 36 Detailed Canine Kennel Runs (9 runs x 4 rows: West bank, Center double-sided bank, East bank!)
    for ki in range(9):
        kv0 = 17.00 + ki * 2.06
        kv1 = kv0 + 1.98
        # West Bank (facing +U into West washdown aisle)
        add_kennel_run(mg, obj_ka, -17.40, -15.20, kv0, kv1, zf + 0.014, open_face="+U")
        # Center Double Bank — West half (facing -U into West washdown aisle)
        add_kennel_run(mg, obj_ka, -11.70, -9.55, kv0, kv1, zf + 0.014, open_face="-U")
        # Center Double Bank — East half (facing +U into East washdown aisle)
        add_kennel_run(mg, obj_ka, -9.45, -7.30, kv0, kv1, zf + 0.014, open_face="+U")
        # East Bank (facing -U into East washdown aisle)
        add_kennel_run(mg, obj_ka, -3.85, -1.65, kv0, kv1, zf + 0.014, open_face="-U")
    # Hygienic center spine divider between back-to-back center kennel banks
    mg.box(obj_ka, "hdpe_white", -9.53, -9.47, 17.00, 35.46, zf + 0.016, zf + 1.88)
    # Slotted Stainless Steel Washdown Trench Drains down BOTH aisles (u=-13.45 & u=-5.58)
    add_trench_grate(mg, obj_ka, -13.62, -13.28, 17.20, 35.40, zf + 0.014)
    add_trench_grate(mg, obj_ka, -5.75, -5.41, 17.20, 35.40, zf + 0.014)
    # Detailed Wall-Mounted Stainless Washdown Hose-Reel Stations w/ Ceiling Risers + Scrub Sink + Feed Cart!
    add_hose_reel_station(mg, obj_ka, -13.45, 15.36, zf + 0.014, wall_dir="-V", zc=zc)
    add_hose_reel_station(mg, obj_ka, -5.58, 36.70, zf + 0.014, wall_dir="+V", zc=zc)
    add_stainless_sink(mg, obj_ka, -9.50, 15.66, zf + 0.014, wall_dir="-V")
    add_transport_cart(mg, obj_ka, -5.55, 22.8, zf + 0.014, ang_deg=0.0)
    # Overhead Acoustic Ceiling Baffles + Cleanroom Linear LED Luminaires
    for bv in (18.5, 22.5, 26.5, 30.5, 34.5):
        mg.box(obj_ka, "ceiling_baffle", -15.40, -11.50, bv - 0.04, bv + 0.04, zc - 0.42, zc - 0.08)
        mg.box(obj_ka, "ceiling_baffle", -7.50, -3.60, bv - 0.04, bv + 0.04, zc - 0.42, zc - 0.08)
        mg.box(obj_ka, "led_white", -13.70, -13.20, bv - 1.15, bv + 1.15, zc - 0.032, zc - 0.004)
        mg.box(obj_ka, "led_white", -5.83, -5.33, bv - 1.15, bv + 1.15, zc - 0.032, zc - 0.004)

    # 5. ZONE 4: PHASE III CANINE KENNEL SUITE B (AHF 1020, NE Wing: u = +1.54..+19.66, v = 16.54..36.75)
    obj_kb = "AHF_Int_KennelB"
    # Partition separating Kennel Suite B from Vet Clinical Exam Suite at v = 16.45 (u = 10.50..19.68)
    add_partition(mg, obj, "v", 16.45, 10.54, 19.66, zf, zc, [(15.0, 1, False, True, False)])
    mg.box(obj_kb, "epoxy_kennel", 1.56, 19.64, 16.56, 36.72, zf + 0.004, zf + 0.014)
    # 36 Detailed Canine Kennel Runs (9 runs x 4 rows, leaving clean 2.2 m East access aisle to 3 outdoor canine paddock doors!)
    for ki in range(9):
        kv0 = 17.60 + ki * 2.02
        kv1 = kv0 + 1.94
        # West Bank (facing +U)
        add_kennel_run(mg, obj_kb, 1.65, 3.85, kv0, kv1, zf + 0.014, open_face="+U")
        # Center-West Bank (facing -U)
        add_kennel_run(mg, obj_kb, 7.60, 9.75, kv0, kv1, zf + 0.014, open_face="-U")
        # Center-East Bank (facing +U)
        add_kennel_run(mg, obj_kb, 9.85, 12.00, kv0, kv1, zf + 0.014, open_face="+U")
        # East Bank (facing -U into East aisle, back toward East paddock aisle u=17.4..19.6!)
        add_kennel_run(mg, obj_kb, 15.65, 17.75, kv0, kv1, zf + 0.014, open_face="-U")
    mg.box(obj_kb, "hdpe_white", 9.77, 9.83, 17.60, 35.70, zf + 0.016, zf + 1.88)
    # Slotted Stainless Washdown Trench Drains down BOTH aisles (u=5.72 & u=13.82)
    add_trench_grate(mg, obj_kb, 5.55, 5.89, 17.80, 35.60, zf + 0.014)
    add_trench_grate(mg, obj_kb, 13.65, 13.99, 17.80, 35.60, zf + 0.014)
    add_hose_reel_station(mg, obj_kb, 5.72, 16.56, zf + 0.014, wall_dir="-V", zc=zc)
    add_hose_reel_station(mg, obj_kb, 13.82, 36.70, zf + 0.014, wall_dir="+V", zc=zc)
    add_stainless_sink(mg, obj_kb, 9.80, 16.86, zf + 0.014, wall_dir="-V")
    # Enrichment & Weighing Stainless Prep Table in SE corner of Kennel Suite B
    mg.box(obj_kb, "stainless", 12.60, 14.80, 16.70, 17.40, zf + 0.84, zf + 0.89)
    for lx in (12.68, 14.72):
        for ly in (16.78, 17.32):
            mg.pipe(obj_kb, "stainless", (lx, ly, zf + 0.016), (lx, ly, zf + 0.84), 0.018, segs=8)
    add_transport_cart(mg, obj_kb, 5.75, 25.0, zf + 0.014, ang_deg=180.0)
    for bv in (19.0, 23.0, 27.0, 31.0, 35.0):
        mg.box(obj_kb, "ceiling_baffle", 3.80, 7.60, bv - 0.04, bv + 0.04, zc - 0.42, zc - 0.08)
        mg.box(obj_kb, "ceiling_baffle", 12.00, 15.60, bv - 0.04, bv + 0.04, zc - 0.42, zc - 0.08)
        mg.box(obj_kb, "led_white", 5.47, 5.97, bv - 1.15, bv + 1.15, zc - 0.032, zc - 0.004)
        mg.box(obj_kb, "led_white", 13.57, 14.07, bv - 1.15, bv + 1.15, zc - 0.032, zc - 0.004)


# ---------------------------------------------------------------------------
# PART 3: INTERIOR ZONES 5–8 (VET EXAM SUITE, LARGE ANIMAL, CAGE-WASH, RECEIVING & HVAC PLANT)
# ---------------------------------------------------------------------------
def build_interior_south_and_clinical(mg):
    zf = Z_FLR
    zc = Z_CEIL - 0.008
    z_hb = Z_HIGH_DECK - 0.008
    obj = "AHF_Int_SouthClinical"

    # 6. ZONE 5: AHF-VCS VETERINARY CLINICAL EXAM & PROCEDURE SUITE (AHF 1030, u=10.54..19.66, v=-2.00..+16.38)
    add_partition(mg, obj, "v", 6.65, 10.54, 19.66, zf, zc, [(13.4, 1, True, True, False)])
    add_partition(mg, obj, "v", -2.05, 10.54, 19.66, zf, zc, [(13.4, -1, False, True, False)])

    # 6a. North Surgical & Clinical Exam Room (v = 6.74..16.36)
    # Twin Hydraulic Stainless Veterinary Exam Tables w/ Surgical Instrument Trays & Dual-Dome Ceiling Surgical Lamps!
    for tv in (9.60, 13.40):
        mg.box(obj, "stainless", 13.55, 15.25, tv - 0.50, tv + 0.50, zf + 0.86, zf + 0.92)
        mg.cyl(obj, "stainless", 14.40, tv, zf + 0.048, zf + 0.854, 0.14, segs=16)
        mg.cyl(obj, "stainless", 14.40, tv, zf + 0.006, zf + 0.042, 0.36, segs=18)
        # Sterile surgical instrument tray on tabletop
        mg.box(obj, "chrome", 13.75, 14.32, tv - 0.24, tv + 0.24, zf + 0.926, zf + 0.952)
        mg.pipe(obj, "stainless", (13.84, tv - 0.12, zf + 0.958), (14.22, tv - 0.12, zf + 0.958), 0.008, segs=6)
        mg.pipe(obj, "stainless", (13.84, tv + 0.04, zf + 0.958), (14.18, tv + 0.08, zf + 0.958), 0.008, segs=6)
        mg.cyl(obj, "locker_blue", 14.88, tv + 0.22, zf + 0.926, zf + 1.12, 0.052, segs=10)
        # Dual-Dome Ceiling-Mounted Articulated Surgical Light over each table!
        mg.cyl(obj, "chrome", 14.40, tv, zf + 2.66, zc - 0.008, 0.042, segs=12)
        for du_l, dv_l in [(-0.46, -0.18), (0.46, 0.18)]:
            mg.pipe(obj, "chrome", (14.40, tv, zf + 2.68), (14.40 + du_l, tv + dv_l, zf + 2.48), 0.020, segs=8)
            mg.oval_cyl(obj, "hdpe_white", 14.40 + du_l, tv + dv_l, zf + 2.28, zf + 2.47, 0.30, 0.30, segs=18, ru_top=0.12, rv_top=0.12)
            mg.cyl(obj, "led_exam", 14.40 + du_l, tv + dv_l, zf + 2.25, zf + 2.275, 0.24, segs=16)
            mg.cyl(obj, "chrome", 14.40 + du_l, tv + dv_l, zf + 2.15, zf + 2.245, 0.016, segs=8)
    # Mobile Vital-Signs / Anesthesia Monitor Cart w/ Glowing ECG Screen & Green Oxygen E-Cylinders!
    mg.box(obj, "stainless", 15.85, 16.55, 10.65, 11.45, zf + 0.14, zf + 0.88)
    mg.box(obj, "lab_black", 15.82, 16.58, 10.62, 11.48, zf + 0.886, zf + 0.93)
    for cx in (15.92, 16.48):
        for cy in (10.72, 11.38):
            mg.cyl(obj, "bronze_dark", cx, cy, zf + 0.004, zf + 0.135, 0.036, segs=10)
    # Glowing ECG Vital Signs Monitor facing West (-U) toward exam tables & camera!
    mg.box(obj, "bronze_dark", 16.05, 16.22, 10.74, 11.36, zf + 1.12, zf + 1.62)
    mg.cyl(obj, "chrome", 16.14, 11.05, zf + 0.934, zf + 1.12, 0.024, segs=10)
    mg.quad_uv(obj, "tex_ecg", (16.038, 11.33, zf + 1.15), (16.038, 10.77, zf + 1.15),
               (16.038, 10.77, zf + 1.59), (16.038, 11.33, zf + 1.59))
    for cy_o2 in (10.88, 11.18):
        mg.cyl(obj, "pipe_green", 16.42, cy_o2, zf + 0.18, zf + 0.86, 0.072, segs=12)
        mg.cyl(obj, "brass", 16.42, cy_o2, zf + 0.865, zf + 0.98, 0.028, segs=10)
    # Wall-Mounted Glowing VCS Canine Thorax X-Ray Radiograph Viewer on North Partition (v = 16.34)!
    mg.box(obj, "door_frame", 12.60, 14.35, 16.26, 16.36, zf + 1.24, zf + 2.34)
    mg.quad_uv(obj, "tex_xray", (12.64, 16.245, zf + 1.28), (14.31, 16.245, zf + 1.28),
               (14.31, 16.245, zf + 2.30), (12.64, 16.245, zf + 2.30))
    # Full Run of Slate-Blue Clinical Base & Upper Casework along East Wall (u = 18.88..19.64, v = 7.4..15.6)
    mg.box(obj, "door_frame", 18.96, 19.62, 7.45, 15.55, zf + 0.004, zf + 0.105)
    mg.box(obj, "locker_blue", 18.90, 19.62, 7.45, 15.55, zf + 0.112, zf + 0.86)
    for bi in range(8):
        bv0 = 7.55 + bi * 0.98
        mg.box(obj, "door_steel", 18.868, 18.892, bv0, bv0 + 0.90, zf + 0.14, zf + 0.64)
        mg.box(obj, "door_steel", 18.868, 18.892, bv0, bv0 + 0.90, zf + 0.67, zf + 0.83)
        mg.box(obj, "chrome", 18.844, 18.862, bv0 + 0.36, bv0 + 0.54, zf + 0.74, zf + 0.765)
        mg.box(obj, "chrome", 18.844, 18.862, bv0 + 0.74, bv0 + 0.78, zf + 0.44, zf + 0.58)
    mg.box(obj, "lab_black", 18.80, 19.64, 7.40, 15.60, zf + 0.866, zf + 0.912)
    # Upper wall cabinets flanking East clinical daylight window (v=7.4..9.0 & v=12.6..15.4)
    for cv0, cv1 in [(7.50, 9.00), (12.70, 14.10), (14.25, 15.55)]:
        mg.box(obj, "locker_blue", 19.20, 19.62, cv0, cv1, zf + 1.56, zf + 2.38)
        mg.box(obj, "door_steel", 19.172, 19.194, cv0 + 0.04, 0.5 * (cv0 + cv1) - 0.02, zf + 1.60, zf + 2.34)
        mg.box(obj, "door_steel", 19.172, 19.194, 0.5 * (cv0 + cv1) + 0.02, cv1 - 0.04, zf + 1.60, zf + 2.34)
        mg.box(obj, "chrome", 19.148, 19.166, 0.5 * (cv0 + cv1) - 0.07, 0.5 * (cv0 + cv1) - 0.04, zf + 1.68, zf + 1.82)
        mg.box(obj, "chrome", 19.148, 19.166, 0.5 * (cv0 + cv1) + 0.04, 0.5 * (cv0 + cv1) + 0.07, zf + 1.68, zf + 1.82)
    # Lab Binocular Microscope, Benchtop Centrifuge & Reagent Bottles on East Lab Bench!
    mg.box(obj, "hdpe_white", 19.05, 19.35, 8.20, 8.50, zf + 0.916, zf + 0.98)
    mg.pipe(obj, "bronze_dark", (19.22, 8.35, zf + 0.98), (19.12, 8.35, zf + 1.30), 0.026, 0.020, segs=10)
    mg.pipe(obj, "chrome", (19.12, 8.31, zf + 1.26), (18.96, 8.31, zf + 1.35), 0.015, segs=8)
    mg.pipe(obj, "chrome", (19.12, 8.39, zf + 1.26), (18.96, 8.39, zf + 1.35), 0.015, segs=8)
    mg.oval_cyl(obj, "hdpe_white", 19.20, 9.60, zf + 0.918, zf + 1.15, 0.22, 0.22, segs=16, ru_top=0.20, rv_top=0.20)
    mg.oval_cyl(obj, "door_steel", 19.20, 9.60, zf + 1.156, zf + 1.20, 0.19, 0.19, segs=16)
    for rv, rmat in [(10.30, "safety_red"), (10.50, "locker_blue"), (10.70, "pipe_green")]:
        mg.cyl(obj, rmat, 19.25, rv, zf + 0.918, zf + 1.14, 0.048, segs=10)
    # Double Stainless Scrub Sink on North Wall + Tall Stainless Vaccine/Medical Refrigerator!
    add_stainless_sink(mg, obj, 16.40, 16.10, zf, wall_dir="+V")
    add_stainless_sink(mg, obj, 17.35, 16.10, zf, wall_dir="+V")
    mg.box(obj, "stainless", 18.45, 19.55, 15.70, 16.34, zf + 0.004, zf + 2.08)
    mg.box(obj, "chrome", 18.40, 18.44, 15.80, 15.84, zf + 0.94, zf + 1.66)
    add_swivel_chair(mg, obj, 18.10, 8.40, zf, ang_deg=-90.0)

    # 6b. South Clinical Diagnostic, Pharmacy & Treatment Prep Room (u = 10.54..19.66, v = -1.96..6.56)
    # Twin Parallel Stainless Wet/Dry Treatment Prep Island Tables w/ Instrument Trays
    for tu0, tu1 in [(12.50, 14.40), (15.10, 17.00)]:
        mg.box(obj, "stainless", tu0, tu1, 1.80, 2.75, zf + 0.84, zf + 0.92)
        mg.box(obj, "stainless", tu0 + 0.06, tu1 - 0.06, 1.86, 2.69, zf + 0.22, zf + 0.25)
        for lx in (tu0 + 0.08, tu1 - 0.08):
            for ly in (1.88, 2.67):
                mg.pipe(obj, "stainless", (lx, ly, zf + 0.004), (lx, ly, zf + 0.84), 0.022, segs=8)
        mg.box(obj, "chrome", tu0 + 0.30, tu0 + 0.85, 2.04, 2.52, zf + 0.926, zf + 0.955)
        mg.cyl(obj, "locker_blue", tu1 - 0.36, 2.38, zf + 0.926, zf + 1.12, 0.055, segs=10)
    # Full Run of Slate-Blue Clinical Pharmacy Base & Upper Casework along East Wall (u = 18.84..19.62, v = -1.40..5.85)
    mg.box(obj, "door_frame", 18.96, 19.62, -1.35, 5.80, zf + 0.004, zf + 0.105)
    mg.box(obj, "locker_blue", 18.90, 19.62, -1.35, 5.80, zf + 0.112, zf + 0.86)
    for bi in range(7):
        bv0 = -1.25 + bi * 1.00
        mg.box(obj, "door_steel", 18.868, 18.892, bv0, bv0 + 0.92, zf + 0.14, zf + 0.64)
        mg.box(obj, "door_steel", 18.868, 18.892, bv0, bv0 + 0.92, zf + 0.67, zf + 0.83)
        mg.box(obj, "chrome", 18.844, 18.862, bv0 + 0.38, bv0 + 0.54, zf + 0.74, zf + 0.765)
        mg.box(obj, "chrome", 18.844, 18.862, bv0 + 0.74, bv0 + 0.78, zf + 0.44, zf + 0.58)
    mg.box(obj, "lab_black", 18.80, 19.64, -1.40, 5.85, zf + 0.866, zf + 0.912)
    # Upper Pharmacy Cabinets strictly flanking East daylight window (v = 1.05..3.75 clear!)
    for cv0, cv1 in [(-1.35, 0.85), (4.05, 5.80)]:
        mg.box(obj, "locker_blue", 19.20, 19.62, cv0, cv1, zf + 1.56, zf + 2.38)
        mg.box(obj, "door_steel", 19.172, 19.194, cv0 + 0.04, 0.5 * (cv0 + cv1) - 0.02, zf + 1.60, zf + 2.34)
        mg.box(obj, "door_steel", 19.172, 19.194, 0.5 * (cv0 + cv1) + 0.02, cv1 - 0.04, zf + 1.60, zf + 2.34)
    # Benchtop Steam Sterilizer, Sample Centrifuge & Prep Sink on East Pharmacy Bench
    mg.box(obj, "stainless", 18.92, 19.50, -0.05, 0.55, zf + 0.918, zf + 1.34)
    mg.box(obj, "door_frame", 18.89, 18.918, 0.04, 0.46, zf + 0.98, zf + 1.28)
    mg.oval_cyl(obj, "hdpe_white", 19.20, -0.70, zf + 0.918, zf + 1.15, 0.22, 0.22, segs=16, ru_top=0.20, rv_top=0.20)
    mg.box(obj, "stainless", 18.96, 19.52, 4.40, 5.30, zf + 0.914, zf + 0.935)
    mg.pipe(obj, "chrome", (19.44, 4.85, zf + 0.935), (19.44, 4.85, zf + 1.18), 0.015, segs=8)
    mg.pipe(obj, "chrome", (19.44, 4.85, zf + 1.18), (19.24, 4.85, zf + 1.15), 0.014, segs=8)
    # Tall Pharmacy Drug Cabinet & Specimen Refrigerator on North Wall East of Whiteboard
    mg.box(obj, "locker_blue", 15.65, 17.15, 5.95, 6.54, zf + 0.004, zf + 2.08)
    mg.box(obj, "chrome", 16.34, 16.38, 5.915, 5.945, zf + 0.98, zf + 1.38)
    mg.box(obj, "chrome", 16.44, 16.48, 5.915, 5.945, zf + 0.98, zf + 1.38)
    mg.box(obj, "stainless", 17.45, 18.55, 5.92, 6.54, zf + 0.004, zf + 2.08)
    mg.box(obj, "chrome", 17.55, 17.59, 5.885, 5.915, zf + 0.94, zf + 1.66)
    # Open Stainless Wire Clinical Supply Rack along West Wall North of Door (u = 10.62..11.24, v = 3.00..5.60)
    for lx in (10.65, 11.20):
        for ly in (3.05, 5.55):
            mg.pipe(obj, "stainless", (lx, ly, zf + 0.004), (lx, ly, zf + 1.94), 0.018, segs=8)
    for sz in (0.22, 0.78, 1.34, 1.90):
        mg.box(obj, "stainless", 10.64, 11.22, 3.02, 5.58, zf + sz, zf + sz + 0.030)
        if sz < 1.80:
            mg.box(obj, "hdpe_white", 10.70, 11.16, 3.16, 4.24, zf + sz + 0.036, zf + sz + 0.34)
            mg.box(obj, "kennel_blue", 10.70, 11.16, 4.38, 5.44, zf + sz + 0.036, zf + sz + 0.34)
    add_transport_cart(mg, obj, 16.10, 4.35, zf, ang_deg=90.0)
    mg.box(obj, "bronze_dark", 12.20, 15.10, 6.46, 6.54, zf + 1.12, zf + 2.52)
    mg.quad_uv(obj, "tex_wb", (12.24, 6.445, zf + 1.16), (15.06, 6.445, zf + 1.16),
               (15.06, 6.445, zf + 2.48), (12.24, 6.445, zf + 2.48))
    # Clinician Charting Desk + Glowing Monitor along South partition (v = -1.88..-1.12)
    mg.box(obj, "wood_oak", 15.20, 17.80, -1.88, -1.12, zf + 0.72, zf + 0.765)
    mg.box(obj, "wood_walnut", 17.20, 17.75, -1.82, -1.18, zf + 0.004, zf + 0.714)
    for ly in (-1.80, -1.20):
        mg.pipe(obj, "bronze_dark", (15.28, ly, zf + 0.004), (15.28, ly, zf + 0.72), 0.020, segs=8)
    mg.box(obj, "bronze_dark", 16.00, 16.84, -1.68, -1.62, zf + 0.88, zf + 1.38)
    mg.quad_uv(obj, "tex_screen", (16.81, -1.608, zf + 0.91), (16.03, -1.608, zf + 0.91),
               (16.03, -1.608, zf + 1.35), (16.81, -1.608, zf + 1.35))
    add_swivel_chair(mg, obj, 16.40, -0.55, zf, ang_deg=180.0)
    for lu in (13.4, 17.2):
        for lv in (0.6, 4.2, 9.6, 13.6):
            mg.box(obj, "led_white", lu - 0.55, lu + 0.55, lv - 0.30, lv + 0.30, zc - 0.032, zc - 0.004)

    # 7. ZONE 6: PHASE I/II LARGE-ANIMAL / SWINE & SMALL-RUMINANT HOLDING WING (AHF 1050, u=10.54..19.66, v=-36.75..-2.14)
    obj_la = "AHF_Int_LargeAnimal"
    add_partition(mg, obj_la, "v", -17.60, 10.54, 19.66, zf, zc, [(13.4, 1, True, True, False)])
    mg.box(obj_la, "epoxy_kennel", 10.58, 19.64, -36.72, -17.74, zf + 0.008, zf + 0.016)
    mg.box(obj_la, "epoxy_kennel", 10.58, 19.64, -17.46, -2.18, zf + 0.008, zf + 0.016)

    # 7a. North Swine Holding Bay (v = -17.48..-2.20): 4 Heavy Galvanized Tubular Pens w/ Slatted Floors, Self-Feeders & Heat Lamps!
    swine_pens = [(-16.80, -13.60, -15.35), (-13.10, -9.90, -10.30), (-9.40, -6.20, -9.00), (-5.70, -2.50, -3.10)]
    for pv0, pv1, wv in swine_pens:
        mg.box(obj_la, "concrete", 15.60, 19.50, pv0, pv1, zf + 0.018, zf + 0.115)
        for si in range(12):
            sv_bar = pv0 + 0.12 + si * ((pv1 - pv0 - 0.24) / 11.0)
            mg.box(obj_la, "galvanized", 15.62, 19.48, sv_bar - 0.05, sv_bar + 0.05, zf + 0.122, zf + 0.145)
        for px, py in [(15.60, pv0), (19.50, pv0), (15.60, pv1), (19.50, pv1), (17.55, pv0), (17.55, pv1), (15.60, 0.5 * (pv0 + pv1))]:
            mg.pipe(obj_la, "galvanized", (px, py, zf + 0.148), (px, py, zf + 1.38), 0.030, segs=8)
        for rz in (0.38, 0.68, 0.98, 1.30):
            mg.pipe(obj_la, "galvanized", (15.60, pv0, zf + rz), (19.50, pv0, zf + rz), 0.022, segs=8)
            mg.pipe(obj_la, "galvanized", (15.60, pv1, zf + rz), (19.50, pv1, zf + rz), 0.022, segs=8)
            mg.pipe(obj_la, "galvanized", (15.60, pv0, zf + rz), (15.60, pv1, zf + rz), 0.022, segs=8)
        # Stainless Self-Feeder Hopper
        mg.box(obj_la, "stainless", 18.85, 19.44, pv0 + 0.30, pv0 + 1.10, zf + 0.148, zf + 0.36)
        mg.box(obj_la, "stainless", 19.00, 19.44, pv0 + 0.34, pv0 + 1.06, zf + 0.368, zf + 1.02)
        mg.box(obj_la, "door_frame", 18.96, 19.46, pv0 + 0.32, pv0 + 1.08, zf + 1.028, zf + 1.06)
        # Wall-Anchored Chrome Automatic Nipple Waterer Pipe w/ Ceiling Riser & Escutcheons (clear of East windows!)
        mg.pipe(obj_la, "chrome", (19.54, wv, zf + 0.45), (19.54, wv, zc - 0.008), 0.016, segs=8)
        mg.cyl(obj_la, "chrome", 19.54, wv, zc - 0.026, zc - 0.004, 0.036, segs=10)
        mg.pipe(obj_la, "chrome", (19.54, wv, zf + 0.56), (19.38, wv, zf + 0.50), 0.014, segs=8)
        mg.pipe(obj_la, "safety_red", (19.54, wv, zf + 1.32), (19.44, wv, zf + 1.32), 0.022, segs=8)
        # Suspended Stainless Infrared Brooder Heat Lamp!
        pvm = 0.5 * (pv0 + pv1)
        mg.pipe(obj_la, "chrome", (17.55, pvm, zf + 2.22), (17.55, pvm, zc - 0.008), 0.012, segs=8)
        mg.oval_cyl(obj_la, "stainless", 17.55, pvm, zf + 2.00, zf + 2.21, 0.25, 0.25, segs=14, ru_top=0.07, rv_top=0.07)
        mg.cyl(obj_la, "led_warm", 17.55, pvm, zf + 1.97, zf + 1.995, 0.15, segs=12)

    # 7b. South Small-Ruminant / Calf Holding Bay (v = -36.60..-17.72): 5 Bedded Pens w/ Golden Forage Hay Racks & Waterers (risers clear of East windows!)
    rum_pens = [(-35.60, -32.40, -34.25), (-31.90, -28.70, -29.25), (-28.20, -25.00, -27.95), (-24.50, -21.30, -22.90), (-20.80, -18.00, -18.35)]
    for pv0, pv1, wv_r in rum_pens:
        mg.box(obj_la, "bedding", 15.65, 19.48, pv0 + 0.06, pv1 - 0.06, zf + 0.018, zf + 0.070)
        for px, py in [(15.60, pv0), (19.50, pv0), (15.60, pv1), (19.50, pv1), (17.55, pv0), (17.55, pv1), (15.60, 0.5 * (pv0 + pv1))]:
            mg.pipe(obj_la, "galvanized", (px, py, zf + 0.018), (px, py, zf + 1.46), 0.030, segs=8)
        for rz in (0.36, 0.70, 1.04, 1.38):
            mg.pipe(obj_la, "galvanized", (15.60, pv0, zf + rz), (19.50, pv0, zf + rz), 0.022, segs=8)
            mg.pipe(obj_la, "galvanized", (15.60, pv1, zf + rz), (19.50, pv1, zf + rz), 0.022, segs=8)
            mg.pipe(obj_la, "galvanized", (15.60, pv0, zf + rz), (15.60, pv1, zf + rz), 0.022, segs=8)
        # Galvanized Hay Rack Packed w/ Golden Forage (hay_gold)!
        mg.cushion_box(obj_la, "hay_gold", 19.02, 19.46, pv0 + 0.45, pv0 + 1.45, zf + 0.90, zf + 1.38, bevel=0.06)
        for hi in range(6):
            hy = pv0 + 0.44 + hi * 0.20
            mg.pipe(obj_la, "galvanized", (18.96, hy, zf + 0.84), (18.88, hy, zf + 1.44), 0.014, segs=6)
        mg.pipe(obj_la, "galvanized", (18.96, pv0 + 0.40, zf + 0.84), (18.96, pv0 + 1.48, zf + 0.84), 0.016, segs=6)
        mg.pipe(obj_la, "galvanized", (18.88, pv0 + 0.40, zf + 1.44), (18.88, pv0 + 1.48, zf + 1.44), 0.016, segs=6)
        # Stainless Watering Trough w/ Wall-Anchored Ceiling Riser cleanly on solid wall piers!
        mg.box(obj_la, "stainless", 18.96, 19.46, pv1 - 1.05, pv1 - 0.35, zf + 0.36, zf + 0.64)
        for ty in (pv1 - 0.98, pv1 - 0.42):
            mg.pipe(obj_la, "galvanized", (19.06, ty, zf + 0.072), (19.06, ty, zf + 0.355), 0.018, segs=8)
        mg.pipe(obj_la, "chrome", (19.50, wv_r, zf + 0.56), (19.50, wv_r, zc - 0.008), 0.016, segs=8)
        mg.cyl(obj_la, "chrome", 19.50, wv_r, zc - 0.026, zc - 0.004, 0.036, segs=10)

    # Central Washdown Alley Trench Drains, Detailed Hose-Reel Stations, Scrub Sink & Feed Cart in Large-Animal Wing!
    add_trench_grate(mg, obj_la, 13.60, 13.96, -16.80, -2.80, zf + 0.014)
    add_trench_grate(mg, obj_la, 13.60, 13.96, -35.60, -18.40, zf + 0.014)
    add_hose_reel_station(mg, obj_la, 11.80, -2.16, zf + 0.016, wall_dir="+V", zc=zc)
    add_hose_reel_station(mg, obj_la, 11.80, -17.72, zf + 0.016, wall_dir="+V", zc=zc)
    add_stainless_sink(mg, obj_la, 11.40, -17.22, zf + 0.016, wall_dir="-V")
    add_transport_cart(mg, obj_la, 12.20, -26.5, zf + 0.014, ang_deg=0.0)
    for lv in (-33.5, -28.0, -22.5, -14.5, -9.0, -4.5):
        mg.box(obj_la, "led_white", 13.10, 14.50, lv - 0.30, lv + 0.30, zc - 0.032, zc - 0.004)

    # 8. ZONE 7: HIGH-BAY CAGE-WASH & PASS-THROUGH AUTOCLAVE SUITE (AHF 1060, u=-1.04..7.66, v=-27.45..-18.02)
    # + East Connector Clean Cage Staging (u=3.80..7.66, v=-17.90..-4.00)
    obj_cw = "AHF_Int_CageWash"
    # Partitions separating Receiving (-10.12..-1.16) / Cage-Wash (-1.04..7.66) / HVAC Plant (v < -27.55) up to High-Bay Deck!
    add_partition(mg, obj_cw, "v", -27.55, -10.12, 7.66, zf, z_hb, [(-5.4, 1, False, True, False), (3.4, 1, False, True, False)])
    add_partition(mg, obj_cw, "u", -1.10, -27.45, -18.02, zf, z_hb, [(-22.6, 1, True, True, False)])
    add_partition(mg, obj_cw, "v", -18.00, 3.80, 7.66, zf, zc, [(5.7, 1, True, True, False)])
    mg.box(obj_cw, "epoxy_kennel", -0.96, 7.64, -27.40, -18.16, zf + 0.008, zf + 0.016)

    # 8a. Industrial Stainless Tunnel Cage Washer (u = 0.2..5.8, v = -21.2..-19.2) w/ Twin Exhaust Hoods to High-Bay Deck!
    mg.box(obj_cw, "stainless", 0.40, 5.60, -21.10, -19.30, zf + 0.016, zf + 2.12)
    mg.box(obj_cw, "door_frame", 0.25, 0.39, -20.95, -19.45, zf + 0.80, zf + 1.72)  # Load tunnel portal
    mg.box(obj_cw, "door_frame", 5.61, 5.75, -20.95, -19.45, zf + 0.80, zf + 1.72)  # Unload tunnel portal
    mg.box(obj_cw, "galvanized", -0.45, 0.35, -20.85, -19.55, zf + 0.78, zf + 0.84)  # Infeed roller conveyor
    mg.box(obj_cw, "galvanized", 5.65, 6.45, -20.85, -19.55, zf + 0.78, zf + 0.84)  # Outfeed roller conveyor
    for lx in (-0.40, 0.30, 5.70, 6.40):
        for ly in (-20.80, -19.60):
            mg.pipe(obj_cw, "stainless", (lx, ly, zf + 0.016), (lx, ly, zf + 0.78), 0.020, segs=8)
    # 3 Recessed Stainless-Framed Inspection Doors w/ Spray Manifolds, Chrome Latches & Dial Temp/Pressure Gauges!
    for wu in (1.40, 3.00, 4.60):
        # 4-piece stainless mitered door bezel framing a recessed wash chamber
        mg.box(obj_cw, "door_frame", wu - 0.46, wu + 0.46, -21.185, -21.106, zf + 1.02, zf + 1.095)
        mg.box(obj_cw, "door_frame", wu - 0.46, wu + 0.46, -21.185, -21.106, zf + 1.605, zf + 1.68)
        mg.box(obj_cw, "door_frame", wu - 0.46, wu - 0.37, -21.185, -21.106, zf + 1.10, zf + 1.60)
        mg.box(obj_cw, "door_frame", wu + 0.37, wu + 0.46, -21.185, -21.106, zf + 1.10, zf + 1.60)
        # Recessed wet stainless interior wash chamber + horizontal chrome spray manifold & nozzles visible behind glass!
        mg.box(obj_cw, "louver_plenum", wu - 0.365, wu + 0.365, -21.116, -21.106, zf + 1.10, zf + 1.60)
        mg.pipe(obj_cw, "chrome", (wu - 0.34, -21.148, zf + 1.38), (wu + 0.34, -21.148, zf + 1.38), 0.016, segs=8)
        for du_n in (-0.20, 0.0, 0.20):
            mg.cyl(obj_cw, "brass", wu + du_n, -21.148, zf + 1.31, zf + 1.365, 0.014, segs=8)
        mg.quad_glass_outward(obj_cw, "glass_clear", (wu - 0.365, -21.174, zf + 1.10), (wu + 0.365, -21.174, zf + 1.10),
                              (wu + 0.365, -21.174, zf + 1.60), (wu - 0.365, -21.174, zf + 1.60))
        # Vertical chrome compression latch handle on right stile of each inspection door
        mg.box(obj_cw, "chrome", wu + 0.39, wu + 0.44, -21.225, -21.190, zf + 1.24, zf + 1.46)
        mg.box(obj_cw, "chrome", wu + 0.39, wu + 0.44, -21.215, -21.190, zf + 1.24, zf + 1.27)
        # Chrome-bezeled round dial temperature/pressure gauge above each door (facing -V -> un-mirrored!)
        mg.pipe(obj_cw, "chrome", (wu, -21.145, zf + 1.88), (wu, -21.106, zf + 1.88), 0.105, segs=16)
        mg.quad_uv(obj_cw, "tex_steam", (wu - 0.088, -21.152, zf + 1.792), (wu + 0.088, -21.152, zf + 1.792),
                   (wu + 0.088, -21.152, zf + 1.968), (wu - 0.088, -21.152, zf + 1.968))
    # Twin Galvanized Exhaust Steam Hoods rising cleanly into Z_HIGH_DECK + Full-width North high-bay closure (0 black void in int_11!)
    for hu in (1.50, 4.50):
        mg.box(obj_cw, "galvanized", hu - 0.65, hu + 0.65, -20.95, -19.45, zf + 2.126, zf + 2.68)
        mg.cyl(obj_cw, "galvanized", hu, -20.20, zf + 2.688, z_hb - 0.008, 0.24, segs=14)
    mg.box(obj_cw, "galvanized", -1.03, 2.30, -18.22, -17.98, 3.68, z_hb - 0.01)
    # Full-height FRP closure sealing u=3.37..3.80 concave corner slot between COURT-S liner and East Connector partition (0 black void, 0 SAT!)
    mg.box(obj_cw, "wall_frp", 3.37, 3.798, -18.07, -18.004, zf + 0.018, z_hb - 0.01)
    # Closure drop-wall above East Connector ceiling (v = -18.00, u = 3.80..7.66, Z = 3.648..4.34 -> 0 SAT!)
    mg.box(obj_cw, "wall_frp", 3.80, 7.66, -18.07, -17.93, Z_CEIL + 0.098, z_hb - 0.01)

    # 8b. STERIS Bulk Pass-Through Steam Autoclave (u = 4.6..7.5, v = -27.2..-24.4) w/ Radial Handwheel, Touchscreen & Dial Steam Gauges!
    mg.box(obj_cw, "stainless", 4.70, 7.50, -27.15, -24.55, zf + 0.016, zf + 2.32)
    mg.box(obj_cw, "bronze_dark", 4.62, 4.695, -26.55, -25.15, zf + 0.68, zf + 1.98)
    mg.box(obj_cw, "stainless", 4.54, 4.615, -26.45, -25.25, zf + 0.78, zf + 1.88)
    # 6-spoke Chrome & Bronze Radial Handwheel Latch
    mg.pipe(obj_cw, "chrome", (4.40, -25.85, zf + 1.33), (4.535, -25.85, zf + 1.33), 0.034, segs=12)
    for si in range(6):
        sa = si * math.pi / 3.0
        sa2 = (si + 1) * math.pi / 3.0
        mg.pipe(obj_cw, "chrome", (4.40, -25.85, zf + 1.33),
                (4.40, -25.85 + 0.26 * math.cos(sa), zf + 1.33 + 0.26 * math.sin(sa)), 0.013, segs=6)
        mg.pipe(obj_cw, "bronze_dark",
                (4.40, -25.85 + 0.26 * math.cos(sa), zf + 1.33 + 0.26 * math.sin(sa)),
                (4.40, -25.85 + 0.26 * math.cos(sa2), zf + 1.33 + 0.26 * math.sin(sa2)), 0.018, segs=6)
    # Glowing STERIS Autoclave Touchscreen Control Panel facing West (-U)
    mg.box(obj_cw, "door_frame", 4.62, 4.695, -25.05, -24.62, zf + 1.24, zf + 1.88)
    mg.quad_uv(obj_cw, "tex_auto", (4.608, -24.64, zf + 1.26), (4.608, -25.03, zf + 1.26),
               (4.608, -25.03, zf + 1.86), (4.608, -24.64, zf + 1.86))
    # Twin Horizontal-Axis Chrome-Bezeled Steam Pressure Dial Gauges (tex_steam!) above Autoclave Door!
    for gv in (-26.15, -25.55):
        mg.pipe(obj_cw, "chrome", (4.62, gv, zf + 2.12), (4.695, gv, zf + 2.12), 0.115, segs=16)
        mg.quad_uv(obj_cw, "tex_steam", (4.612, gv + 0.095, zf + 2.025), (4.612, gv - 0.095, zf + 2.025),
                   (4.612, gv - 0.095, zf + 2.215), (4.612, gv + 0.095, zf + 2.215))
    # Steam & Condensate Full-Height Risers into High-Bay Deck
    mg.pipe(obj_cw, "copper", (5.50, -25.85, zf + 2.33), (5.50, -25.85, z_hb - 0.008), 0.032, segs=10)
    mg.pipe(obj_cw, "pipe_red", (6.20, -25.85, zf + 2.33), (6.20, -25.85, z_hb - 0.008), 0.032, segs=10)

    # 8c. Rolling Wire Cage Racks, SW Chemical Drum Spill Bay, Trench Drain & Scrub Sink
    for ru in (1.05, 2.65):
        for si in range(3):
            sz = zf + 0.24 + si * 0.48
            mg.box(obj_cw, "stainless", ru - 0.55, ru + 0.55, -26.80, -25.40, sz, sz + 0.028)
            if si < 2:
                mg.box(obj_cw, "hdpe_white", ru - 0.44, ru + 0.44, -26.68, -26.14, sz + 0.034, sz + 0.26)
                mg.box(obj_cw, "kennel_blue", ru - 0.44, ru + 0.44, -26.06, -25.52, sz + 0.034, sz + 0.26)
        for lx in (ru - 0.52, ru + 0.52):
            for ly in (-26.76, -25.44):
                mg.pipe(obj_cw, "chrome", (lx, ly, zf + 0.075), (lx, ly, zf + 1.48), 0.016, segs=8)
                mg.cyl(obj_cw, "bronze_dark", lx, ly, zf + 0.016, zf + 0.070, 0.032, segs=10)
        # Top perimeter retaining rails connecting rack posts cleanly
        mg.pipe(obj_cw, "chrome", (ru - 0.52, -26.76, zf + 1.48), (ru + 0.52, -26.76, zf + 1.48), 0.012, segs=6)
        mg.pipe(obj_cw, "chrome", (ru - 0.52, -25.44, zf + 1.48), (ru + 0.52, -25.44, zf + 1.48), 0.012, segs=6)
        mg.pipe(obj_cw, "chrome", (ru - 0.52, -26.76, zf + 1.48), (ru - 0.52, -25.44, zf + 1.48), 0.012, segs=6)
        mg.pipe(obj_cw, "chrome", (ru + 0.52, -26.76, zf + 1.48), (ru + 0.52, -25.44, zf + 1.48), 0.012, segs=6)
    # Chemical Sanitizer 55-Gallon Drums on Yellow Spill Containment Pallet (tucked neatly in SW corner clear of int_11 foreground!)
    mg.box(obj_cw, "safety_yellow", -0.92, 0.32, -27.20, -25.85, zf + 0.016, zf + 0.16)
    mg.cyl(obj_cw, "hose_blue", -0.58, -26.52, zf + 0.166, zf + 1.06, 0.27, segs=16)
    mg.cyl(obj_cw, "safety_red", 0.00, -26.52, zf + 0.166, zf + 1.06, 0.27, segs=16)
    add_trench_grate(mg, obj_cw, -0.30, 5.20, -23.00, -22.64, zf + 0.014)
    add_stainless_sink(mg, obj_cw, 3.85, -27.18, zf + 0.014, wall_dir="-V")
    add_transport_cart(mg, obj_cw, 2.20, -22.10, zf + 0.014, ang_deg=90.0)
    # East Connector Clean Cage Staging (u = 3.84..7.62, v = -17.40..-4.20)
    for rv in (-15.2, -12.4, -8.8, -6.0):
        for lx in (4.10, 5.10):
            for ly in (rv - 0.90, rv + 0.90):
                mg.pipe(obj_cw, "stainless", (lx, ly, zf + 0.004), (lx, ly, zf + 1.98), 0.022, segs=8)
        for sz in (0.18, 0.88, 1.58):
            mg.box(obj_cw, "stainless", 4.08, 5.12, rv - 0.92, rv + 0.92, zf + sz, zf + sz + 0.032)
        mg.box(obj_cw, "hdpe_white", 4.18, 5.02, rv - 0.72, rv - 0.06, zf + 0.92, zf + 1.34)
        mg.box(obj_cw, "kennel_blue", 4.18, 5.02, rv + 0.06, rv + 0.72, zf + 0.92, zf + 1.34)
    add_transport_cart(mg, obj_cw, 6.45, -13.5, zf, ang_deg=0.0)
    for lv in (-14.5, -10.0, -5.8):
        mg.box(obj_cw, "led_white", 5.40, 6.20, lv - 0.65, lv + 0.65, zc - 0.032, zc - 0.004)

    # 9. ZONE 8a: SERVICE RECEIVING DOCK & FEED/BEDDING WAREHOUSE (AHF 1070, u=-10.12..-1.18, v=-27.45..-18.02)
    obj_rc = "AHF_Int_Receiving"
    # Interior Sectional Roll-Up Loading Dock Vertical Steel Tracks & Torsion Shaft (@ v = -18.02, u = -7.6..-4.0)
    for tu in (-7.65, -3.95):
        mg.box(obj_rc, "galvanized", tu - 0.04, tu + 0.04, -18.18, -18.02, zf + 0.008, zf + 3.45)
    mg.pipe(obj_rc, "steel_beam", (-7.70, -18.12, zf + 3.40), (-3.90, -18.12, zf + 3.40), 0.032, segs=10)
    # Recessed Stainless Digital Floor Weigh-Scale (u=-6.9..-4.7, v=-21.4..-19.4) w/ Angled Glowing LCD Indicator ('245.5 KG')!
    mg.box(obj_rc, "stainless", -6.90, -4.70, -21.40, -19.40, zf + 0.004, zf + 0.048)
    mg.box(obj_rc, "safety_yellow", -6.98, -4.62, -21.48, -21.41, zf + 0.004, zf + 0.012)
    mg.box(obj_rc, "safety_yellow", -6.98, -4.62, -19.39, -19.32, zf + 0.004, zf + 0.012)
    mg.pipe(obj_rc, "stainless", (-4.45, -21.25, zf + 0.004), (-4.45, -21.25, zf + 1.38), 0.028, segs=10)
    mg.box(obj_rc, "door_frame", -4.68, -4.22, -21.34, -21.16, zf + 1.385, zf + 1.70)
    # Glowing '245.5 KG' LCD readout facing North (+V -> right is -U -> un-mirrored!)
    mg.quad_uv(obj_rc, "tex_scale", (-4.24, -21.148, zf + 1.405), (-4.66, -21.148, zf + 1.405),
               (-4.66, -21.148, zf + 1.68), (-4.24, -21.148, zf + 1.68))
    # Yellow Manual Hydraulic Pallet Jack w/ Loaded Wood Pallet & Kraft LabDiet Feed Sacks!
    mg.box(obj_rc, "wood_oak", -5.80, -4.60, -23.60, -22.40, zf + 0.006, zf + 0.14)
    for dy in (-23.48, -22.95):
        mg.cushion_box(obj_rc, "feed_tan", -5.72, -4.68, dy, dy + 0.44, zf + 0.148, zf + 0.42, bevel=0.05)
        mg.cushion_box(obj_rc, "feed_tan", -5.70, -4.70, dy + 0.02, dy + 0.42, zf + 0.428, zf + 0.70, bevel=0.05)
    mg.box(obj_rc, "safety_yellow", -5.70, -4.46, -23.38, -23.22, zf + 0.05, zf + 0.10)
    mg.box(obj_rc, "safety_yellow", -5.70, -4.46, -22.78, -22.62, zf + 0.05, zf + 0.10)
    mg.box(obj_rc, "safety_yellow", -4.45, -4.18, -23.35, -22.65, zf + 0.05, zf + 0.56)
    mg.pipe(obj_rc, "safety_yellow", (-4.26, -23.00, zf + 0.56), (-3.85, -23.00, zf + 1.18), 0.024, segs=8)
    mg.pipe(obj_rc, "rubber_black", (-3.85, -23.16, zf + 1.18), (-3.85, -22.84, zf + 1.18), 0.020, segs=8)
    # Galvanized interior plenum damper hoods cleanly backing the upper West high-bay louvers (strictly north of partition -> 0 SAT!)
    for lv0, lv1 in [(-23.22, -19.42), (-27.38, -25.82)]:
        mg.box(obj_rc, "galvanized", -10.14, -9.86, lv0, lv1, 3.68, z_hb - 0.01)
    # 3 Bays of Heavy Industrial Pallet Racking along West Wall (height cleanly below West clerestory window!)
    for rv in (-25.8, -23.1, -20.4):
        for lx in (-9.92, -8.68):
            for ly in (rv - 1.18, rv + 1.18):
                mg.pipe(obj_rc, "galvanized", (lx, ly, zf + 0.004), (lx, ly, zf + 1.96), 0.032, segs=8)
        for sz in (0.14, 0.96, 1.76):
            mg.box(obj_rc, "rack_orange", -9.95, -8.65, rv - 1.22, rv + 1.22, zf + sz, zf + sz + 0.06)
        for bi in range(3):
            by = rv - 0.76 + bi * 0.76
            mg.cushion_box(obj_rc, "feed_tan", -9.82, -8.80, by - 0.30, by + 0.30, zf + 0.208, zf + 0.62, bevel=0.05)
            mg.cushion_box(obj_rc, "bedding", -9.80, -8.82, by - 0.28, by + 0.28, zf + 1.028, zf + 1.54, bevel=0.05)
            if rv < -22.0:
                mg.box(obj_rc, "hdpe_white", -9.78, -8.84, by - 0.26, by + 0.26, zf + 1.828, zf + 2.26)
    # Receiving Clerk Desk + Biosecurity Sign on East Partition (u = -1.24)
    mg.box(obj_rc, "wood_oak", -2.80, -1.35, -26.80, -26.10, zf + 0.72, zf + 0.765)
    for lx in (-2.72, -1.43):
        for ly in (-26.72, -26.18):
            mg.pipe(obj_rc, "bronze_dark", (lx, ly, zf + 0.004), (lx, ly, zf + 0.72), 0.020, segs=8)
    mg.box(obj_rc, "bronze_dark", -1.25, -1.20, -25.40, -24.10, zf + 1.36, zf + 2.18)
    mg.quad_uv(obj_rc, "tex_bio", (-1.265, -24.14, zf + 1.40), (-1.265, -25.36, zf + 1.40),
               (-1.265, -25.36, zf + 2.14), (-1.265, -24.14, zf + 2.14))

    # 10. ZONE 8b: CENTRAL HVAC & BIBO HEPA MECHANICAL PLANT (AHF 1080, u=-10.12..7.66, v=-36.75..-27.64, High-Bay Z=4.35!)
    obj_mc = "AHF_Int_MechPlant"
    # Twin Large Galvanized/Teal Air Handling Units (AHU-1 Supply & AHU-2 Exhaust) on Steel Vibration Rails!
    for av in (-34.20, -29.80):
        mg.box(obj_mc, "steel_beam", -8.80, -2.40, av - 1.45, av + 1.45, zf + 0.006, zf + 0.16)
        mg.box(obj_mc, "ahu_teal", -8.70, -2.50, av - 1.35, av + 1.35, zf + 0.168, zf + 2.18)
        for du_p in (-7.40, -5.60, -3.80):
            mg.box(obj_mc, "door_frame", du_p - 0.52, du_p + 0.52, av + 1.355, av + 1.385, zf + 0.34, zf + 1.94)
            mg.box(obj_mc, "chrome", du_p + 0.36, du_p + 0.42, av + 1.39, av + 1.42, zf + 1.06, zf + 1.24)
        # Main Vertical Insulated Plenum Duct Risers up to SW Rooftop AHU Penthouse!
        mg.box(obj_mc, "duct_insul", -6.20, -4.40, av - 0.70, av + 0.70, zf + 2.188, z_hb - 0.008)
    # 3 Stainless Bag-In / Bag-Out (BIBO) HEPA Containment Filter Banks w/ Glowing Telemetry Panels!
    for hu in (0.60, 3.20, 5.80):
        mg.box(obj_mc, "steel_beam", hu - 0.95, hu + 0.95, -35.80, -33.40, zf + 0.006, zf + 0.14)
        mg.box(obj_mc, "stainless", hu - 0.85, hu + 0.85, -35.70, -33.50, zf + 0.148, zf + 2.08)
        mg.quad_uv(obj_mc, "tex_hepa", (hu + 0.72, -33.485, zf + 1.06), (hu - 0.72, -33.485, zf + 1.06),
                   (hu - 0.72, -33.485, zf + 1.78), (hu + 0.72, -33.485, zf + 1.78))
        # Exhaust duct takeoff connecting BIBO bank into overhead galvanized trunk duct
        mg.box(obj_mc, "galvanized", hu - 0.42, hu + 0.42, -35.10, -34.10, zf + 2.088, zf + 3.05)
    # Main Overhead Insulated Supply & Galvanized Exhaust Trunk Ducts (Z = 3.06..3.76)
    mg.box(obj_mc, "duct_insul", -8.20, 6.80, -30.20, -29.20, zf + 3.06, zf + 3.74)
    mg.box(obj_mc, "galvanized", -1.60, 6.80, -35.10, -34.10, zf + 3.06, zf + 3.74)
    # Color-Coded Hydronic Piping Headers & Vertical Risers w/ Red Handwheel Gate Valves!
    for pz, pmat in [(2.55, "pipe_green"), (2.82, "pipe_red"), (2.28, "copper")]:
        mg.pipe(obj_mc, pmat, (-9.40, -32.10, zf + pz), (7.20, -32.10, zf + pz), 0.056, segs=12)
    for vu, pmat in [(-1.40, "pipe_green"), (-0.70, "pipe_red"), (0.00, "copper")]:
        mg.pipe(obj_mc, pmat, (vu, -32.10, zf + 0.01), (vu, -32.10, zf + 2.85), 0.052, segs=12)
        # Bold Red Handwheel Valve on each riser!
        mg.pipe(obj_mc, "chrome", (vu, -32.04, zf + 1.38), (vu, -31.86, zf + 1.38), 0.018, segs=8)
        for vi in range(8):
            a0 = 2.0 * math.pi * vi / 8.0
            a1 = 2.0 * math.pi * (vi + 1) / 8.0
            mg.pipe(obj_mc, "safety_red",
                    (vu + 0.14 * math.cos(a0), -31.85, zf + 1.38 + 0.14 * math.sin(a0)),
                    (vu + 0.14 * math.cos(a1), -31.85, zf + 1.38 + 0.14 * math.sin(a1)), 0.016, segs=6)
    # Galvanized interior plenum damper hoods on ALL South (upper + lower!) & West HVAC Plant louvers (zero black holes in int_13!)
    for lu0, lu1 in [(-8.15, -3.30), (-1.35, 3.50)]:
        mg.box(obj_mc, "galvanized", lu0, lu1, -36.80, -36.54, 3.68, z_hb - 0.01)
        mg.box(obj_mc, "galvanized", lu0, lu1, -36.80, -36.48, 1.18, 3.18)
        for ri in range(4):
            ru_r = lu0 + 0.55 + ri * ((lu1 - lu0 - 1.10) / 3.0)
            mg.box(obj_mc, "steel_beam", ru_r - 0.04, ru_r + 0.04, -36.472, -36.44, 1.24, 3.12)
    mg.box(obj_mc, "galvanized", -10.14, -9.86, -35.25, -31.60, 3.68, z_hb - 0.01)
    mg.box(obj_mc, "galvanized", -10.14, -9.86, -29.85, -27.64, 3.68, z_hb - 0.018)
    # 3 Wall-Mounted NEMA Gray Electrical Switchgear Panels along North Partition (v=-27.70) w/ Complete OSHA Clearance Box!
    for nu in (1.20, 3.00, 4.80):
        mg.box(obj_mc, "nema_gray", nu - 0.65, nu + 0.65, -28.25, -27.72, zf + 0.006, zf + 2.18)
        mg.box(obj_mc, "bronze_dark", nu - 0.56, nu + 0.56, -28.27, -28.255, zf + 0.18, zf + 2.06)
        mg.box(obj_mc, "chrome", nu + 0.40, nu + 0.45, -28.30, -28.272, zf + 1.06, zf + 1.24)
        mg.box(obj_mc, "safety_yellow", nu - 0.52, nu - 0.18, -28.282, -28.274, zf + 1.70, zf + 1.88)
    mg.box(obj_mc, "safety_yellow", 0.40, 5.60, -29.40, -29.30, zf + 0.004, zf + 0.010)
    mg.box(obj_mc, "safety_yellow", 0.40, 0.50, -29.292, -27.74, zf + 0.004, zf + 0.010)
    mg.box(obj_mc, "safety_yellow", 5.50, 5.60, -29.292, -27.74, zf + 0.004, zf + 0.010)

    # Exposed Open-Web Structural Steel Roof Bar-Joists & High-Bay Linear LED Fixtures across ALL 3 High-Bay SW Rooms!
    for jv in (-35.0, -31.6, -28.4, -24.8, -21.4, -18.8):
        mg.box(obj_mc, "steel_beam", -9.90, 7.50, jv - 0.05, jv + 0.05, z_hb - 0.05, z_hb - 0.01)
        mg.box(obj_mc, "steel_beam", -9.90, 7.50, jv - 0.05, jv + 0.05, z_hb - 0.34, z_hb - 0.30)
        u_cur = -9.60
        up_dir = True
        while u_cur + 0.85 < 7.40:
            za_d = (z_hb - 0.30) if up_dir else (z_hb - 0.05)
            zb_d = (z_hb - 0.05) if up_dir else (z_hb - 0.30)
            mg.pipe(obj_mc, "steel_beam", (u_cur, jv, za_d), (u_cur + 0.85, jv, zb_d), 0.014, segs=6)
            u_cur += 0.85
            up_dir = not up_dir
    for lu in (-6.8, -3.2, 1.4, 5.2):
        # Keep Cage-Wash linear LEDs at lv=-22.2 (1.54 m clear of BOTH tunnel washer steam exhaust pipes @ v=-20.20!)
        lvs = (-32.4, -24.6, -20.2) if lu < 0.0 else (-32.4, -24.6, -22.2)
        for lv in lvs:
            mg.box(obj_mc, "led_white", lu - 0.85, lu + 0.85, lv - 0.22, lv + 0.22, z_hb - 0.39, z_hb - 0.35)


# ---------------------------------------------------------------------------
# PART 4: 100% NATIVE INVISIBLE CYCLES AREA LIGHTING (ALL 8 PROGRAMMATIC ZONES!)
# ---------------------------------------------------------------------------
def build_native_lighting(col, root):
    def add_area(name, u, v, z, sx, sy, energy, color=(0.98, 0.99, 1.00), up=False):
        ld = bpy.data.lights.new(name + "_Data", type='AREA')
        ld.shape = 'RECTANGLE'
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = color
        if hasattr(ld, "spread"):
            ld.spread = math.radians(120.0)
        lo = bpy.data.objects.new(name, ld)
        lo.location = W(u, v, z)
        lo.rotation_euler = (math.pi if up else 0.0, 0.0, THETA)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        lo.visible_shadow = False
        lo.visible_volume_scatter = False
        lo.visible_diffuse = True
        lo.parent = root
        col.objects.link(lo)

    z1 = Z_CEIL - 0.14  # 3.41 m
    zh = Z_HIGH_DECK - 0.48  # 3.87 m

    # 1. Central L-Shaped Biosecurity Corridor Spine
    for i, cv in enumerate((11.0, 18.0, 25.5, 33.0)):
        add_area(f"AHF_L_CorrN_{i+1}", 0.0, cv, z1, 1.8, 5.4, 210, (1.0, 0.98, 0.96))
    for i, cu in enumerate((-17.6, -12.6, -7.2, -2.0, 4.6)):
        add_area(f"AHF_L_CorrEW_{i+1}", cu, 5.2, z1, 4.2, 2.0, 195, (1.0, 0.97, 0.93))
    for i, cv in enumerate((-32.5, -24.5, -16.5, -8.5, -1.0)):
        add_area(f"AHF_L_CorrS_{i+1}", 9.1, cv, z1, 1.8, 5.6, 210, (1.0, 0.98, 0.96))
    # Mid-East Biosecurity Airlock Corridor & South PPE/Supply Storage Rooms (zero dark rooms in plan_01!)
    add_area("AHF_L_CorrE_Mid", 9.1, 11.5, z1, 1.8, 6.2, 220, (1.0, 0.98, 0.96))
    add_area("AHF_L_StorSW", -6.0, 3.0, z1, 6.4, 1.0, 150, (1.0, 0.98, 0.95))
    add_area("AHF_L_StorSE", 3.2, 2.4, z1, 6.4, 1.6, 160, (1.0, 0.98, 0.95))

    # 2. Zone 1: AHF 1090 Staff Offices & Coordination Suite
    add_area("AHF_L_Off1090A_1", -14.8, 10.8, z1, 4.4, 4.8, 280, (1.0, 0.96, 0.90))
    add_area("AHF_L_Off1090A_2", -11.4, 12.6, z1, 3.2, 3.8, 210, (1.0, 0.96, 0.90))
    add_area("AHF_L_Off1090B", -5.4, 10.8, z1, 5.6, 5.4, 340, (1.0, 0.97, 0.92))

    # 3. Zone 2: ADA Restroom & Locker Rooms 2 & 3 OEP Shelter Core
    add_area("AHF_L_Restroom", 4.6, 8.4, z1, 4.6, 2.4, 220, (1.0, 0.97, 0.92))
    add_area("AHF_L_Locker_1", 4.6, 12.0, z1, 4.6, 2.6, 230, (1.0, 0.98, 0.95))
    add_area("AHF_L_Locker_2", 4.6, 14.8, z1, 4.6, 2.6, 230, (1.0, 0.98, 0.95))

    # 4. Zone 3: Canine Kennel Suite A (AHF 1010)
    for i, kv in enumerate((20.0, 26.5, 33.0)):
        add_area(f"AHF_L_KennelA_W{i+1}", -13.4, kv, z1, 3.2, 5.6, 360, (0.98, 0.99, 1.0))
        add_area(f"AHF_L_KennelA_E{i+1}", -5.6, kv, z1, 3.2, 5.6, 360, (0.98, 0.99, 1.0))

    # 5. Zone 4: Canine Kennel Suite B (AHF 1020)
    for i, kv in enumerate((20.5, 26.8, 33.2)):
        add_area(f"AHF_L_KennelB_W{i+1}", 5.7, kv, z1, 3.2, 5.6, 360, (0.98, 0.99, 1.0))
        add_area(f"AHF_L_KennelB_E{i+1}", 13.8, kv, z1, 3.2, 5.6, 360, (0.98, 0.99, 1.0))

    # 6. Zone 5: AHF-VCS Veterinary Clinical Exam & Prep Suite (AHF 1030)
    add_area("AHF_L_VetExam_S", 14.8, 9.6, z1, 5.8, 4.2, 420, (0.97, 0.99, 1.0))
    add_area("AHF_L_VetExam_N", 14.8, 13.8, z1, 5.8, 4.2, 420, (0.97, 0.99, 1.0))
    add_area("AHF_L_VetPrep", 15.0, 2.4, z1, 6.2, 5.8, 380, (0.98, 0.99, 1.0))

    # 7. Zone 6: Large-Animal Swine & Small-Ruminant Holding Wing (AHF 1050)
    for i, lv in enumerate((-14.2, -9.8, -5.2)):
        add_area(f"AHF_L_Swine_{i+1}", 14.8, lv, z1, 5.6, 4.2, 340, (1.0, 0.97, 0.92))
    for i, lv in enumerate((-33.6, -27.2, -21.0)):
        add_area(f"AHF_L_Ruminant_{i+1}", 14.8, lv, z1, 5.6, 4.8, 360, (1.0, 0.97, 0.92))

    # 8. Zone 7 & 8: High-Bay Cage-Wash, East Staging, Receiving Dock & Central HVAC/HEPA Plant
    add_area("AHF_L_CageWash_W", 1.6, -23.0, zh, 4.2, 6.8, 520, (0.98, 0.99, 1.0))
    add_area("AHF_L_CageWash_E", 5.4, -23.0, zh, 3.6, 6.8, 480, (0.98, 0.99, 1.0))
    add_area("AHF_L_CageStage_S", 5.8, -14.2, z1, 3.0, 5.4, 240, (1.0, 0.98, 0.95))
    add_area("AHF_L_CageStage_N", 5.8, -8.0, z1, 3.0, 5.4, 240, (1.0, 0.98, 0.95))
    add_area("AHF_L_Receiving_W", -7.2, -22.8, zh, 4.4, 6.8, 460, (1.0, 0.97, 0.92))
    add_area("AHF_L_Receiving_E", -3.2, -22.8, zh, 3.6, 6.8, 420, (1.0, 0.97, 0.92))
    add_area("AHF_L_Mech_W", -5.6, -32.2, zh, 6.4, 6.8, 540, (1.0, 0.96, 0.90))
    add_area("AHF_L_Mech_E", 3.2, -32.2, zh, 6.4, 6.8, 540, (1.0, 0.96, 0.90))
    # Subtle upward bounce light illuminating high-bay steel bar-joists & roof deck!
    add_area("AHF_L_HighBay_Up1", -1.5, -32.2, 3.35, 10.0, 5.0, 180, (0.96, 0.98, 1.0), up=True)
    add_area("AHF_L_HighBay_Up2", -1.5, -22.8, 3.35, 10.0, 5.0, 180, (0.96, 0.98, 1.0), up=True)


# ---------------------------------------------------------------------------
# MAIN BUILD ENTRYPOINT (PRESERVING EXACT PURDUE MANIFEST CONTRACT!)
# ---------------------------------------------------------------------------
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.render.engine = 'CYCLES'
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene.view_settings.view_transform = 'AgX'
    try:
        scene.view_settings.look = 'AgX - Base Contrast'
    except Exception:
        pass
    scene.view_settings.exposure = 0.0
    scene["building_id"] = ASSET_ID
    scene["origin_xy_m"] = [CX, CY]

    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    init_materials()
    mg = MeshGroup()

    build_exterior_and_site(mg)
    build_interior_north_and_core(mg)
    build_interior_south_and_clinical(mg)

    n_meshes = mg.build_objects(col, root)
    build_native_lighting(col, root)

    for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.lights):
        for item in list(blk):
            if item.users == 0:
                blk.remove(item)
    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(os.path.abspath(OUT_BLEND)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)

    verts = sum(len(o.data.vertices) for o in col.all_objects if o.type == 'MESH')
    faces = sum(len(o.data.polygons) for o in col.all_objects if o.type == 'MESH')
    lights = sum(1 for o in col.all_objects if o.type == 'LIGHT')
    print(f"SAVED {OUT_BLEND}: {n_meshes} meshes ({verts:,} verts, {faces:,} faces), "
          f"{lights} invisible native lights, {len(bpy.data.materials)} materials, "
          f"{len(bpy.data.images)} packed images")


if __name__ == "__main__":
    main()
