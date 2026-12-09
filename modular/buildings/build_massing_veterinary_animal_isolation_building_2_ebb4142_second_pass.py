"""
Second-Pass Architectural Builder — Veterinary Animal Isolation Building 2 (VA2, Rank 155)
400 S. University Street, West Lafayette, IN 47907
Asset ID: massing_veterinary_animal_isolation_building_2_ebb4142 (Purdue GIS FID 942, Built 1958)

Contract:
  Scene      = Building_massing_veterinary_animal_isolation_building_2_ebb4142
  Collection = Asset_massing_veterinary_animal_isolation_building_2_ebb4142
  Root       = AssetRoot_massing_veterinary_animal_isolation_building_2_ebb4142 @ (0, 0, 0)
  Frame      = Asset-local coordinates anchored at GIS bbox center (-201.17001685170442, -948.4519000771968),
               matching Placement_massing_veterinary_animal_isolation_building_2_ebb4142 in purdue_campus_master.blend.
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector

ASSET_ID = "massing_veterinary_animal_isolation_building_2_ebb4142"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = f"modular/buildings/{ASSET_ID}.blend"
TEX_DIR = f"audit/{ASSET_ID}/second_pass/textures"

ANCHOR_XY = (-201.17001685170442, -948.4519000771968)
# Exact rotation aligning local (u, v) axes to Purdue GIS FID 942 12-vertex footprint (< 1 mm error!)
THETA = -0.02208793  # -1.265545 deg
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

U_HALF = 6.4473      # Total E-W width = 12.8946 m
V_HALF = 19.0493     # Total N-S length = 38.0986 m
U_ALC = 2.8430       # Recessed end alcove half-width = 2.8430 m (5.686 m wide)
V_ALC = 18.4905      # Recessed end alcove v-plane (0.559 m recess from ±19.0493 m)

# Vertical Datum (Two-floor facility w/ zero basement per Purdue OEP: 1F Occupied + 2F HVAC Interstitial)
Z_F1 = 0.00          # Level 1 epoxy floor top = 0.04 m
Z_C1 = 3.28          # Level 1 occupied ceiling underside
Z_F2 = 3.54          # Level 2 walkable HVAC interstitial deck top (0.24 m structural slab)
Z_ROOF = 5.25        # Flat roof membrane deck top
Z_PARA = 5.54        # Parapet wall top (coping 5.54..5.63 m)


def uvz(u, v, z):
    return (u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z)


# ---------------------------------------------------------------------------
# MATERIALS (Procedural PBR + Packed TrueType RGBA + Backfacing/Fresnel Glass)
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


def _mat_brick(name, c1=(0.24, 0.072, 0.036), c2=(0.14, 0.044, 0.024), mortar=(0.34, 0.31, 0.27), scale=3.4):
    """Authentic 1958 Purdue institutional running-bond russet brick."""
    m = _bsdf(name, c1, 0.85, 0.0, 0.24)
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
    brk.inputs["Bias"].default_value = -0.10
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


def _mat_corrugated_metal(name, base_rgb, vertical=True, freq=5.2):
    """Crisp vertical ribbed architectural insulated metal panel for 2F mechanical interstitial."""
    m = _bsdf(name, base_rgb, 0.38, 0.52, 0.58)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    wav = nt.nodes.new("ShaderNodeTexWave")
    wav.wave_type = 'BANDS'
    wav.bands_direction = 'X'
    wav.wave_profile = 'SAW'
    wav.inputs["Scale"].default_value = freq
    wav.inputs["Distortion"].default_value = 0.0
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    if vertical:
        add_xy = nt.nodes.new("ShaderNodeMath")
        add_xy.operation = 'ADD'
        nt.links.new(sep.outputs["X"], add_xy.inputs[0])
        nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
        nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    else:
        nt.links.new(sep.outputs["Z"], comb.inputs["X"])
    nt.links.new(comb.outputs["Vector"], wav.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = (base_rgb[0] * 0.42, base_rgb[1] * 0.43, base_rgb[2] * 0.45, 1.0)
    mix.inputs["B"].default_value = (min(1.0, base_rgb[0] * 1.38), min(1.0, base_rgb[1] * 1.38), min(1.0, base_rgb[2] * 1.42), 1.0)
    nt.links.new(wav.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.56
    bmp.inputs["Distance"].default_value = 0.025
    nt.links.new(wav.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_glass_arch(name, tint_out=(0.36, 0.48, 0.56), tint_in=(0.86, 0.92, 0.96), reflect_out=0.34, rough=0.03):
    """Architectural thin-sheet glazing w/ Backfacing Fresnel sky-reflectance outside, clear inside, & Is Shadow Ray bypass."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*tint_out, 0.35)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    tr_shad = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_shad.inputs["Color"].default_value = (0.94, 0.96, 0.98, 1.0)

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

    tr_in = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_in.inputs["Color"].default_value = (*tint_in, 1.0)
    gl_in = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl_in.inputs["Color"].default_value = (0.94, 0.96, 0.98, 1.0)
    gl_in.inputs["Roughness"].default_value = rough
    mx_in = nt.nodes.new("ShaderNodeMixShader")
    mx_in.inputs["Fac"].default_value = 0.06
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


def _mat_tile(name, base=(0.74, 0.77, 0.78), mortar=(0.48, 0.50, 0.52), scale=2.8, bw=0.45, rh=0.22):
    m = _bsdf(name, base, 0.34, 0.0, 0.45)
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
    brk.inputs["Color2"].default_value = (base[0] * 0.94, base[1] * 0.94, base[2] * 0.95, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.14
    bmp.inputs["Distance"].default_value = 0.006
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_catwalk_grating(name, bar_rgb=(0.48, 0.51, 0.54), slot_rgb=(0.045, 0.050, 0.056)):
    """True horizontal (X, Y) procedural galvanized industrial bar-grating PBR shader (zero mirror gloss!)."""
    m = _bsdf(name, bar_rgb, 0.50, 0.76, 0.48)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, -THETA)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(mp.outputs["Vector"], sep.inputs["Vector"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], comb.inputs["X"])
    nt.links.new(sep.outputs["Y"], comb.inputs["Y"])

    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Scale"].default_value = 11.5
    brk.inputs["Brick Width"].default_value = 0.42
    brk.inputs["Row Height"].default_value = 0.14
    brk.inputs["Mortar Size"].default_value = 0.052
    brk.inputs["Mortar Smooth"].default_value = 0.02
    brk.inputs["Color1"].default_value = (*slot_rgb, 1.0)
    brk.inputs["Color2"].default_value = (slot_rgb[0] * 0.85, slot_rgb[1] * 0.85, slot_rgb[2] * 0.90, 1.0)
    brk.inputs["Mortar"].default_value = (*bar_rgb, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])

    # Subtle galvanized spangle noise across bars
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 42.0
    ns.inputs["Detail"].default_value = 6.0
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = 'RGBA'
    mix_col.inputs["Factor"].default_value = 0.18
    nt.links.new(brk.outputs["Color"], mix_col.inputs["A"])
    nt.links.new(ns.outputs["Color"], mix_col.inputs["B"])
    nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])

    # Roughness: matte slots (0.85) vs brushed galvanized steel bars (0.48)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = 0.86
    mr.inputs["To Max"].default_value = 0.48
    nt.links.new(brk.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    # Metallic: dark void slots (0.05) vs galvanized steel bars (0.78)
    mm = nt.nodes.new("ShaderNodeMapRange")
    mm.inputs["From Min"].default_value = 0.0
    mm.inputs["From Max"].default_value = 1.0
    mm.inputs["To Min"].default_value = 0.05
    mm.inputs["To Max"].default_value = 0.78
    nt.links.new(brk.outputs["Fac"], mm.inputs["Value"])
    nt.links.new(mm.outputs["Result"], bsdf.inputs["Metallic"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.65
    bmp.inputs["Distance"].default_value = 0.018
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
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


def _mat_image(name, filename, rough=0.35, emit=0.0):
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
    # Exterior 1958 Purdue Veterinary institutional palette (calibrated for AgX daylight richness!)
    MATS["brick"] = _mat_brick("VA2_Brick_Purdue1958", c1=(0.175, 0.046, 0.020), c2=(0.095, 0.026, 0.012), mortar=(0.28, 0.25, 0.21), scale=3.4)
    MATS["limestone"] = _bsdf("VA2_Indiana_Limestone", (0.44, 0.40, 0.33), 0.78, 0.0, 0.24)
    _add_noise_bump(MATS["limestone"], 18.0, 0.12, (0.36, 0.32, 0.26))
    MATS["metal_frieze"] = _mat_corrugated_metal("VA2_Metal_InterstitialFrieze", (0.18, 0.20, 0.23), vertical=True, freq=5.2)
    MATS["bronze_dark"] = _bsdf("VA2_Anodized_DarkBronze", (0.036, 0.032, 0.030), 0.36, 0.74, 0.56)
    MATS["louver_blade"] = _bsdf("VA2_HVAC_LouverMetal", (0.20, 0.22, 0.25), 0.38, 0.72, 0.55)
    MATS["louver_plenum"] = _bsdf("VA2_HVAC_DarkPlenum", (0.014, 0.016, 0.018), 0.85, 0.0, 0.15)
    MATS["roof_epdm"] = _bsdf("VA2_Roof_EPDM_Charcoal", (0.052, 0.055, 0.060), 0.86, 0.0, 0.18)
    _add_noise_bump(MATS["roof_epdm"], 14.0, 0.12, (0.036, 0.039, 0.043))
    MATS["roof_apron"] = _bsdf("VA2_Roof_OuterApron", (0.36, 0.37, 0.35), 0.84, 0.0, 0.20)
    _add_noise_bump(MATS["roof_apron"], 20.0, 0.10, (0.29, 0.30, 0.28))
    MATS["concrete"] = _mat_tile("VA2_Concrete_Site", base=(0.33, 0.32, 0.30), mortar=(0.21, 0.20, 0.19), scale=0.65, bw=1.2, rh=1.2)
    MATS["concrete_deck"] = _bsdf("VA2_Interstitial_Concrete", (0.24, 0.25, 0.25), 0.82, 0.0, 0.20)
    _add_noise_bump(MATS["concrete_deck"], 24.0, 0.14, (0.18, 0.19, 0.19))
    MATS["catwalk_grate"] = _mat_catwalk_grating("VA2_Catwalk_BarGrating")
    MATS["roof_soffit"] = _mat_corrugated_metal("VA2_Interstitial_RoofDeck", (0.44, 0.46, 0.48), vertical=False, freq=8.0)
    MATS["mulch"] = _bsdf("VA2_Mulch_Dark", (0.036, 0.022, 0.012), 0.94, 0.0, 0.06)
    MATS["foliage"] = _bsdf("VA2_Foliage_Forest", (0.012, 0.038, 0.011), 0.82, 0.0, 0.08)
    _add_noise_bump(MATS["foliage"], 46.0, 0.26, (0.007, 0.022, 0.006))
    MATS["foliage_olive"] = _bsdf("VA2_Foliage_Olive", (0.022, 0.056, 0.016), 0.80, 0.0, 0.10)
    _add_noise_bump(MATS["foliage_olive"], 40.0, 0.24, (0.012, 0.032, 0.009))
    MATS["foliage_sage"] = _bsdf("VA2_Foliage_Sage", (0.036, 0.074, 0.022), 0.78, 0.0, 0.10)
    _add_noise_bump(MATS["foliage_sage"], 42.0, 0.22, (0.020, 0.044, 0.012))

    # Glazing (Backfacing Fresnel sky-reflective exterior + crystal-clear interior + Is Shadow Ray bypass!)
    MATS["glass_ext"] = _mat_glass_arch("VA2_Glass_Exterior", (0.20, 0.34, 0.42), (0.86, 0.92, 0.96), reflect_out=0.44, rough=0.03)
    MATS["glass_clear"] = _mat_glass_arch("VA2_Glass_ClearInterior", (0.84, 0.90, 0.94), (0.88, 0.93, 0.96), reflect_out=0.06, rough=0.02)

    # Interior Clinical, Biosecurity & Mechanical Finishes (grounded mid-tone contrast under AgX!)
    MATS["wall_frp"] = _bsdf("VA2_Wall_ClinicalFRP", (0.64, 0.65, 0.62), 0.62, 0.0, 0.28)
    MATS["wall_cmu"] = _mat_tile("VA2_Wall_ShelterCMU", (0.50, 0.54, 0.56), (0.30, 0.33, 0.36), scale=2.2, bw=0.52, rh=0.26)
    MATS["ceiling"] = _bsdf("VA2_Ceiling_SealedCleanroom", (0.72, 0.73, 0.72), 0.78, 0.0, 0.18)
    MATS["epoxy_floor"] = _bsdf("VA2_Floor_ClinicalEpoxy", (0.20, 0.25, 0.25), 0.34, 0.0, 0.46)
    _add_noise_bump(MATS["epoxy_floor"], 72.0, 0.07, (0.14, 0.18, 0.19), dist=0.004)
    MATS["epoxy_pen"] = _bsdf("VA2_Floor_WashdownEpoxy", (0.14, 0.17, 0.20), 0.38, 0.0, 0.44)
    _add_noise_bump(MATS["epoxy_pen"], 64.0, 0.09, (0.10, 0.12, 0.15), dist=0.005)
    MATS["epoxy_cove"] = _bsdf("VA2_Baseboard_EpoxyCove", (0.08, 0.12, 0.16), 0.40, 0.0, 0.40)
    MATS["tile_bath"] = _mat_tile("VA2_Tile_Restroom", (0.50, 0.56, 0.56), (0.24, 0.28, 0.30), scale=3.8, bw=0.32, rh=0.32)
    MATS["tile_floor"] = _bsdf("VA2_Tile_BathFloor", (0.15, 0.18, 0.21), 0.36, 0.0, 0.44)
    MATS["door_steel"] = _bsdf("VA2_Door_BioSteel", (0.14, 0.21, 0.26), 0.40, 0.30, 0.46)
    MATS["door_frame"] = _bsdf("VA2_Frame_SteelGray", (0.09, 0.11, 0.13), 0.38, 0.55, 0.52)

    # Equipment, Containment, Pens & Mechanical Piping
    MATS["stainless"] = _bsdf("VA2_Stainless_316", (0.64, 0.67, 0.69), 0.24, 0.90, 0.68)
    MATS["galvanized"] = _bsdf("VA2_Galvanized_Steel", (0.46, 0.49, 0.50), 0.42, 0.74, 0.54)
    _add_noise_bump(MATS["galvanized"], 48.0, 0.06, (0.38, 0.41, 0.43), dist=0.004)
    MATS["chrome"] = _bsdf("VA2_Chrome", (0.82, 0.84, 0.86), 0.10, 0.96, 0.82)
    MATS["safety_yellow"] = _bsdf("VA2_Safety_Yellow", (0.88, 0.66, 0.03), 0.36, 0.10, 0.45)
    MATS["safety_red"] = _bsdf("VA2_Safety_Red", (0.64, 0.06, 0.05), 0.34, 0.12, 0.48)
    MATS["locker_blue"] = _bsdf("VA2_Locker_SlateBlue", (0.14, 0.24, 0.36), 0.40, 0.30, 0.45)
    MATS["lab_black"] = _bsdf("VA2_Lab_EpoxyBlack", (0.045, 0.048, 0.052), 0.24, 0.0, 0.58)
    MATS["hdpe_white"] = _bsdf("VA2_HDPE_Washable", (0.84, 0.85, 0.82), 0.36, 0.0, 0.44)
    MATS["porcelain"] = _bsdf("VA2_Porcelain", (0.91, 0.91, 0.90), 0.14, 0.0, 0.66)
    MATS["mirror"] = _bsdf("VA2_Mirror", (0.88, 0.90, 0.92), 0.02, 0.98, 0.95)
    MATS["bench_oak"] = _bsdf("VA2_Wood_Oak", (0.50, 0.36, 0.22), 0.42, 0.0, 0.36)
    MATS["chair_charcoal"] = _bsdf("VA2_Chair_Charcoal", (0.12, 0.13, 0.15), 0.56, 0.0, 0.28)
    MATS["feed_tan"] = _bsdf("VA2_Feed_KraftBag", (0.54, 0.42, 0.26), 0.86, 0.0, 0.12)
    MATS["bedding"] = _bsdf("VA2_Bedding_Shavings", (0.68, 0.56, 0.34), 0.88, 0.0, 0.10)
    MATS["hay_gold"] = _bsdf("VA2_Hay_Forage", (0.58, 0.46, 0.16), 0.90, 0.0, 0.10)
    MATS["hose_blue"] = _bsdf("VA2_Washdown_HoseBlue", (0.06, 0.28, 0.62), 0.44, 0.0, 0.35)
    MATS["pipe_green"] = _bsdf("VA2_Pipe_ChilledGreen", (0.08, 0.36, 0.20), 0.42, 0.25, 0.45)
    MATS["pipe_red"] = _bsdf("VA2_Pipe_HotRed", (0.52, 0.10, 0.08), 0.42, 0.25, 0.45)
    MATS["copper"] = _bsdf("VA2_Pipe_Copper", (0.64, 0.32, 0.18), 0.28, 0.88, 0.65)
    MATS["ahu_blue"] = _bsdf("VA2_HVAC_AHU_TealGray", (0.22, 0.32, 0.36), 0.44, 0.45, 0.48)
    MATS["duct_insul"] = _bsdf("VA2_Duct_FoilInsul", (0.68, 0.70, 0.72), 0.32, 0.78, 0.60)
    MATS["steel_beam"] = _bsdf("VA2_Steel_BarJoist", (0.20, 0.22, 0.24), 0.46, 0.68, 0.50)

    # Luminaires
    MATS["led_white"] = _mat_emit("VA2_LED_Cleanroom", (0.98, 0.98, 1.00), strength=5.5)
    MATS["led_warm"] = _mat_emit("VA2_LED_WarmWall", (1.00, 0.88, 0.64), strength=4.5)
    MATS["led_exam"] = _mat_emit("VA2_LED_SurgicalLamp", (0.96, 0.99, 1.00), strength=7.0)

    # Packed TrueType RGBA Signage & Instrumentation Textures
    MATS["tex_plaque"] = _mat_image("VA2_Tex_ExteriorPlaque", "tex_va2_exterior_plaque.png", rough=0.32, emit=0.12)
    MATS["tex_bsl2"] = _mat_image("VA2_Tex_BSL2Sign", "tex_va2_bsl2_sign.png", rough=0.35)
    MATS["tex_shelter"] = _mat_image("VA2_Tex_ShelterSign", "tex_va2_shelter_sign.png", rough=0.35)
    MATS["tex_exit"] = _mat_image("VA2_Tex_ExitSign", "tex_va2_exit_sign.png", rough=0.22, emit=2.8)
    MATS["tex_wb"] = _mat_image("VA2_Tex_Whiteboard", "tex_va2_whiteboard.png", rough=0.25)
    MATS["tex_bas"] = _mat_image("VA2_Tex_BASMonitor", "tex_va2_bas_monitor.png", rough=0.18, emit=1.6)
    MATS["tex_auto"] = _mat_image("VA2_Tex_AutoclavePanel", "tex_va2_autoclave_panel.png", rough=0.26, emit=0.85)
    MATS["tex_hepa"] = _mat_image("VA2_Tex_HEPAGauge", "tex_va2_hepa_gauge.png", rough=0.34)
    MATS["tex_suite"] = _mat_image("VA2_Tex_SuitePlaque", "tex_va2_suite_plaque.png", rough=0.35)
    MATS["tex_scale"] = _mat_image("VA2_Tex_ScaleLCD", "tex_va2_scale_lcd.png", rough=0.18, emit=1.05)
    MATS["tex_bio"] = _mat_image("VA2_Tex_BioDecal", "tex_va2_bio_decal.png", rough=0.34)
    MATS["tex_gauge"] = _mat_image("VA2_Tex_SteamGauge", "tex_va2_steam_gauge.png", rough=0.22)


# ---------------------------------------------------------------------------
# FAST BMESH ACCUMULATOR (Smooth-preserving, compact, strictly zero-SAT!)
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
            uvz(u0, v0, z0), uvz(u1, v0, z0), uvz(u1, v1, z0), uvz(u0, v1, z0),
            uvz(u0, v0, z1), uvz(u1, v0, z1), uvz(u1, v1, z1), uvz(u0, v1, z1),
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
                pts.append(uvz(uc + du * ca - dv * sa, vc + du * sa + dv * ca, z))
        vs = [bm.verts.new(p) for p in pts]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            bm.faces.new([vs[i] for i in f])

    def quad_3d(self, obj, mat, pts8):
        bm = self._get(obj, mat)
        vs = [bm.verts.new(uvz(*p)) for p in pts8]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            bm.faces.new([vs[i] for i in f])

    def prism_z(self, obj, mat, uv_ring, z0, z1):
        bm = self._get(obj, mat)
        n = len(uv_ring)
        bot = [bm.verts.new(uvz(u, v, z0)) for u, v in uv_ring]
        top = [bm.verts.new(uvz(u, v, z1)) for u, v in uv_ring]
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
            bot.append(bm.verts.new(uvz(uc + r * math.cos(a), vc + r * math.sin(a), z0)))
            top.append(bm.verts.new(uvz(uc + rt * math.cos(a), vc + rt * math.sin(a), z1)))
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
            bot.append(bm.verts.new(uvz(uc + du0 * ca0 - dv0 * sa0, vc + du0 * sa0 + dv0 * ca0, z0)))
            top.append(bm.verts.new(uvz(uc + du1 * ca0 - dv1 * sa0, vc + du1 * sa0 + dv1 * ca0, z1)))
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.smooth = True
        bm.faces.new(top)
        bm.faces.new(list(reversed(bot)))

    def pipe(self, obj, mat, p0, p1, r0, r1=None, segs=10):
        """Smooth tapered or uniform 3D cylinder/pipe between local (u,v,z) p0 and p1."""
        r1 = r0 if r1 is None else r1
        bm = self._get(obj, mat)
        v0 = Vector(uvz(*p0))
        v1 = Vector(uvz(*p1))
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
            rings.append([bm.verts.new(uvz(pu, pv, zz)) for pu, pv in pts])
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
        """Multi-frond irregular dark evergreen yew/boxwood foundation shrub (zero balls/spheres, 0 SAT!)."""
        f_mats = ["foliage", "foliage_olive", "foliage_sage"]
        self.cyl(obj, "mulch", su, sv, z0 - 0.01, z0 + 0.14 * scale, 0.032 * scale, segs=6)
        for k in range(26):
            tier = 0 if k < 10 else (1 if k < 20 else 2)
            a = seed * 1.618 + k * 2.39996
            ca, sa = math.cos(a), math.sin(a)
            pa, pb = -sa, ca
            r0 = (0.04 if tier == 2 else 0.07) * scale
            L = ((0.36 if tier == 0 else (0.28 if tier == 1 else 0.20)) + 0.04 * ((k + seed) % 3)) * scale
            z_base = z0 + (0.04 + tier * 0.10 + 0.02 * (k % 2)) * scale
            z_tip = z_base + (0.12 if tier == 0 else (0.19 if tier == 1 else 0.23)) * scale
            w = (0.065 + 0.015 * (k % 3)) * scale
            h_mid = 0.026 * scale
            bm = self._get(obj, f_mats[(k + seed) % 3])
            p0 = uvz(su + r0 * ca, sv + r0 * sa, z_base)
            p1 = uvz(su + (r0 + 0.48 * L) * ca + w * pa, sv + (r0 + 0.48 * L) * sa + w * pb, 0.5 * (z_base + z_tip) + h_mid)
            p2 = uvz(su + (r0 + L) * ca, sv + (r0 + L) * sa, z_tip)
            p3 = uvz(su + (r0 + 0.48 * L) * ca - w * pa, sv + (r0 + 0.48 * L) * sa - w * pb, 0.5 * (z_base + z_tip) + h_mid)
            p4 = uvz(su + (r0 + 0.48 * L) * ca, sv + (r0 + 0.48 * L) * sa, 0.5 * (z_base + z_tip) - 0.014 * scale)
            vs = [bm.verts.new(p) for p in (p0, p1, p2, p3, p4)]
            for tri in ((0, 1, 2), (0, 2, 3), (0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)):
                f = bm.faces.new([vs[i] for i in tri])
                f.smooth = True

    def quad_uv(self, obj, mat, p0, p1, p2, p3):
        """Single UV-mapped textured quad (p0=BL, p1=BR, p2=TR, p3=TL)."""
        bm = self._get(obj, mat)
        uv_layer = bm.loops.layers.uv.verify()
        vs = [bm.verts.new(uvz(*p)) for p in (p0, p1, p2, p3)]
        f = bm.faces.new(vs)
        for loop, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
            loop[uv_layer].uv = uv

    def disc_uv(self, obj, mat, center, right_vec, up_vec, r, segs=18):
        """Circular UV-mapped textured disc (for round dial gauges; right_vec x up_vec = outward normal)."""
        bm = self._get(obj, mat)
        uv_layer = bm.loops.layers.uv.verify()
        cu, cv, cz = center
        ru, rv, rz = right_vec
        uu, uv_y, uz = up_vec
        vs = []
        uvs = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            p = (cu + r * (ca * ru + sa * uu), cv + r * (ca * rv + sa * uv_y), cz + r * (ca * rz + sa * uz))
            vs.append(bm.verts.new(uvz(*p)))
            uvs.append((0.5 + 0.48 * ca, 0.5 + 0.48 * sa))
        f = bm.faces.new(vs)
        for loop, uv in zip(f.loops, uvs):
            loop[uv_layer].uv = uv

    def quad_glass_outward(self, obj, mat, p0, p1, p2, p3):
        """Single-sheet glazing quad with guaranteed outward normal (for Backfacing Fresnel shader!)."""
        bm = self._get(obj, mat)
        vs = [bm.verts.new(uvz(*p)) for p in (p0, p1, p2, p3)]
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
            # Preserve deliberate outward glass normals on single-sheet glazing objects!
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
# ZERO-SAT PUNCHED EXTERIOR WALL SYSTEM (1958 Purdue Brick + Limestone + Interstitial)
# ---------------------------------------------------------------------------
def build_punched_wall(mg, obj_ext, obj_int, obj_win, obj_glass, p_start, p_end,
                       z_min, z_max, openings, louvers=None,
                       thick_ext=0.22, thick_int=0.11, int_trim_s=0.38, int_trim_e=0.38, proud_trim=True):
    """
    Watertight strictly zero-SAT exterior wall from p_start=(u0,v0) to p_end=(u1,v1),
    with inward normal rotated +90 deg CCW from (p_start -> p_end).
    Horizontal architectural bands:
      0.00..0.42: Indiana limestone water-table plinth
      0.42..3.38: Purdue 1958 running-bond russet brick
      3.38..3.52: Indiana limestone belt course (35 mm proud!)
      3.52..5.25: Vertical ribbed pewter architectural metal 2F mechanical interstitial
      5.25..5.54: Parapet wall (pewter metal outer, limestone coping above)
    """
    du, dv = p_end[0] - p_start[0], p_end[1] - p_start[1]
    L = math.hypot(du, dv)
    if L < 0.05:
        return
    tx, ty = du / L, dv / L
    nx, ny = -ty, tx  # inward normal (+90 CCW)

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
    z_cuts = {z_min, 0.42, 3.38, 3.52, 5.25, z_max}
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
    d_in0 = thick_ext + 0.014
    d_in1 = d_in0 + thick_int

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
            if zm < 0.42:
                emat, d_out = "limestone", (-0.020 if proud_trim else 0.0)
            elif zm < 3.38:
                emat, d_out = "brick", 0.0
            elif zm < 3.52:
                emat, d_out = "limestone", (-0.036 if proud_trim else 0.0)
            else:
                emat, d_out = "metal_frieze", 0.0
            wall_box(obj_ext, emat, sa, sb, d_out, thick_ext, za, zb)
            # Washable interior FRP liner on 1F (0.04..3.28) and concrete/metal interstitial liner on 2F (3.54..5.20)
            if za < Z_ROOF - 0.05:
                isa = max(sa, int_trim_s)
                isb = min(sb, L - int_trim_e)
                izb = min(zb, Z_ROOF - 0.05)
                if isb - isa > 0.01 and izb - za > 0.01:
                    imat = "wall_frp" if zm < 3.38 else "concrete_deck"
                    wall_box(obj_int, imat, isa, isb, d_in0, d_in1, za, izb)

    # Punched windows & exterior doors (full-depth interior return jambs -> ZERO raw brick peeks indoors!)
    ft = 0.048
    df0, df1 = 0.055, 0.348
    for s0, s1, z0, z1, style in openings:
        a0, a1 = s0 + 0.008, s1 - 0.008
        b0, b1 = z0 + 0.008, z1 - 0.008
        if a1 - a0 < 0.20 or b1 - b0 < 0.25:
            continue
        if style == "window":
            wall_box(obj_ext, "limestone", s0 - 0.04, s1 + 0.04, -0.068, -0.008, z0 - 0.068, z0 - 0.008)
            wall_box(obj_win, "bronze_dark", a0, a1, df0, df1, b0, b0 + ft)
            wall_box(obj_win, "bronze_dark", a0, a1, df0, df1, b1 - ft, b1)
            wall_box(obj_win, "bronze_dark", a0, a0 + ft, df0, df1, b0 + ft + 0.008, b1 - ft - 0.008)
            wall_box(obj_win, "bronze_dark", a1 - ft, a1, df0, df1, b0 + ft + 0.008, b1 - ft - 0.008)
            ia0, ia1 = a0 + ft + 0.008, a1 - ft - 0.008
            ib0, ib1 = b0 + ft + 0.008, b1 - ft - 0.008
            smid = 0.5 * (ia0 + ia1)
            wall_box(obj_win, "bronze_dark", smid - 0.022, smid + 0.022, 0.075, 0.205, ib0, ib1)
            dg = 0.135
            for xa, xb in [(ia0 + 0.008, smid - 0.030), (smid + 0.030, ia1 - 0.008)]:
                mg.quad_glass_outward(obj_glass, "glass_ext",
                                      wpt(xa, dg, ib0 + 0.008), wpt(xb, dg, ib0 + 0.008),
                                      wpt(xb, dg, ib1 - 0.008), wpt(xa, dg, ib1 - 0.008))
        elif style in ("door_single", "door_double"):
            wall_box(obj_win, "bronze_dark", a0, a1, df0, df1, b1 - 0.06, b1)
            wall_box(obj_win, "bronze_dark", a0, a0 + 0.06, df0, df1, b0, b1 - 0.068)
            wall_box(obj_win, "bronze_dark", a1 - 0.06, a1, df0, df1, b0, b1 - 0.068)
            wall_box(obj_win, "stainless", a0 + 0.068, a1 - 0.068, -0.035, 0.240, b0, b0 + 0.014)
            ia0, ia1 = a0 + 0.068, a1 - 0.068
            ib0, ib1 = b0 + 0.022, b1 - 0.068
            leaves = [(ia0, 0.5 * (ia0 + ia1) - 0.008), (0.5 * (ia0 + ia1) + 0.008, ia1)] if style == "door_double" else [(ia0, ia1)]
            for la, lb in leaves:
                lw = lb - la
                # Door leaf split cleanly around upper vision lite (la+0.20..lb-0.20, ib0+1.15..ib1-0.22)!
                va, vb = la + 0.22 * lw, lb - 0.22 * lw
                za_v, zb_v = ib0 + 1.18, ib1 - 0.20
                wall_box(obj_win, "door_steel", la, lb, 0.10, 0.155, ib0, za_v - 0.006)
                wall_box(obj_win, "door_steel", la, lb, 0.10, 0.155, zb_v + 0.006, ib1)
                wall_box(obj_win, "door_steel", la, va - 0.006, 0.10, 0.155, za_v, zb_v)
                wall_box(obj_win, "door_steel", vb + 0.006, lb, 0.10, 0.155, za_v, zb_v)
                # Stainless kickplate (outside & inside) + vertical chrome pull handle outside + horizontal panic bar inside!
                wall_box(obj_win, "stainless", la + 0.03, lb - 0.03, 0.082, 0.092, ib0 + 0.02, ib0 + 0.28)
                wall_box(obj_win, "stainless", la + 0.03, lb - 0.03, 0.163, 0.173, ib0 + 0.02, ib0 + 0.28)
                wall_box(obj_win, "chrome", lb - 0.14, lb - 0.10, 0.045, 0.088, ib0 + 0.90, ib0 + 1.14)
                wall_box(obj_win, "chrome", la + 0.10, lb - 0.10, 0.165, 0.210, ib0 + 0.94, ib0 + 0.99)
                # Single-sheet vision-lite glass w/ outward normal
                mg.quad_glass_outward(obj_glass, "glass_ext",
                                      wpt(va + 0.008, 0.128, za_v + 0.008), wpt(vb - 0.008, 0.128, za_v + 0.008),
                                      wpt(vb - 0.008, 0.128, zb_v - 0.008), wpt(va + 0.008, 0.128, zb_v - 0.008))

    # Recessed 2F Interstitial Mechanical Intake/Exhaust Louver Banks
    for s0, s1, z0, z1 in (louvers or []):
        a0, a1 = s0 + 0.008, s1 - 0.008
        b0, b1 = z0 + 0.008, z1 - 0.008
        # Dark acoustic plenum backing + perimeter anodized bronze louver frame
        wall_box(obj_win, "louver_plenum", a0 + 0.04, a1 - 0.04, 0.18, 0.22, b0 + 0.04, b1 - 0.04)
        wall_box(obj_win, "bronze_dark", a0, a1, 0.015, 0.175, b0, b0 + 0.045)
        wall_box(obj_win, "bronze_dark", a0, a1, 0.015, 0.175, b1 - 0.045, b1)
        wall_box(obj_win, "bronze_dark", a0, a0 + 0.045, 0.015, 0.175, b0 + 0.052, b1 - 0.052)
        wall_box(obj_win, "bronze_dark", a1 - 0.045, a1, 0.015, 0.175, b0 + 0.052, b1 - 0.052)
        # Sloped horizontal rain-shedding aluminum louver blades
        n_bl = max(5, int((b1 - b0 - 0.14) / 0.115))
        for bi in range(n_bl):
            zb_l = b0 + 0.09 + bi * ((b1 - b0 - 0.18) / max(1, n_bl - 1))
            mg.quad_3d(obj_win, "louver_blade", [
                wpt(a0 + 0.052, 0.035, zb_l - 0.030), wpt(a1 - 0.052, 0.035, zb_l - 0.030),
                wpt(a1 - 0.052, 0.145, zb_l + 0.025), wpt(a0 + 0.052, 0.145, zb_l + 0.025),
                wpt(a0 + 0.052, 0.035, zb_l - 0.016), wpt(a1 - 0.052, 0.035, zb_l - 0.016),
                wpt(a1 - 0.052, 0.145, zb_l + 0.039), wpt(a0 + 0.052, 0.145, zb_l + 0.039),
            ])


# ---------------------------------------------------------------------------
# PART 1: EXACT 12-VERTEX EXTERIOR SHELL, ROOFSCAPE & SITE
# ---------------------------------------------------------------------------
def build_exterior_and_site(mg):
    # Exact 12-vertex CCW footprint ring in (u, v)
    ring_12 = [
        (-U_HALF, -V_HALF), (-U_ALC, -V_HALF), (-U_ALC, -V_ALC), (U_ALC, -V_ALC),
        (U_ALC, -V_HALF), (U_HALF, -V_HALF), (U_HALF, V_HALF), (U_ALC, V_HALF),
        (U_ALC, V_ALC), (-U_ALC, V_ALC), (-U_ALC, V_HALF), (-U_HALF, V_HALF),
    ]
    # 1. Foundation concrete sub-slab (-0.22..0.00) strictly inside footprint
    mg.prism_z("VA2_Slabs", "concrete", ring_12, -0.22, -0.005)
    # 2. Level 1 structural epoxy floor slab (0.00..0.04, strictly inset 0.36 m inside exterior walls -> 0 SAT!)
    u_in, v_in = U_HALF - 0.36, V_ALC - 0.36
    mg.box("VA2_Slabs", "epoxy_floor", -u_in, u_in, -v_in, v_in, 0.00, 0.040)
    # Alcove projecting corner interior floor pockets
    for su in (-1, 1):
        u0, u1 = (U_ALC + 0.36, u_in) if su > 0 else (-u_in, -U_ALC - 0.36)
        mg.box("VA2_Slabs", "epoxy_floor", u0, u1, -V_HALF + 0.36, -v_in - 0.01, 0.00, 0.040)
        mg.box("VA2_Slabs", "epoxy_floor", u0, u1, v_in + 0.01, V_HALF - 0.36, 0.00, 0.040)

    # 3. Level 2 Walkable Interstitial Mechanical Deck (Z = 3.29..3.54) — monolithic unbroken C-slab carved ONLY at NE stair shaft (u=+3.67..+u_c, v=+12.95..+17.47)!
    u_c, v_c = U_HALF - 0.348, V_ALC - 0.348
    slab_ring_l2 = [
        (-u_c, -v_c),
        (u_c, -v_c),
        (u_c, 12.95),
        (3.67, 12.95),
        (3.67, 17.47),
        (u_c, 17.47),
        (u_c, v_c),
        (-u_c, v_c),
    ]
    mg.prism_z("VA2_Slabs", "concrete_deck", slab_ring_l2, Z_C1 + 0.01, Z_F2)
    # Level 1 sealed cleanroom ceiling finish underside (3.270..3.282 — monolithic unbroken C-slab reaching right to wall liners -> ZERO ceiling slit anywhere!)
    ceil_ring_l1 = [
        (-u_c, -v_c),
        (u_c, -v_c),
        (u_c, 12.94),
        (3.66, 12.94),
        (3.66, 17.48),
        (u_c, 17.48),
        (u_c, v_c),
        (-u_c, v_c),
    ]
    mg.prism_z("VA2_Slabs", "ceiling", ceil_ring_l1, Z_C1 - 0.010, Z_C1 + 0.002)
    # Level 2 Interstitial Bright Galvanized Corrugated Metal Roof Deck Soffit (visible & lit in int_12!)
    mg.box("VA2_Roof", "roof_soffit", -u_in + 0.02, u_in - 0.02, -v_in + 0.02, v_in - 0.02, Z_ROOF - 0.100, Z_ROOF - 0.078)

    # 4. Flat Roof Deck (Z = 5.18..5.25) matching Esri aerial two-tone dark EPDM center + light outer aprons!
    mg.box("VA2_Roof", "roof_epdm", -4.55, 4.55, -v_in, v_in, Z_ROOF - 0.07, Z_ROOF)
    mg.box("VA2_Roof", "roof_apron", -u_in, -4.57, -V_HALF + 0.36, V_HALF - 0.36, Z_ROOF - 0.07, Z_ROOF + 0.012)
    mg.box("VA2_Roof", "roof_apron", 4.57, u_in, -V_HALF + 0.36, V_HALF - 0.36, Z_ROOF - 0.07, Z_ROOF + 0.012)
    mg.box("VA2_Roof", "roof_apron", -4.55, -U_ALC - 0.36, -V_HALF + 0.36, -v_in - 0.01, Z_ROOF - 0.07, Z_ROOF + 0.012)
    mg.box("VA2_Roof", "roof_apron", U_ALC + 0.36, 4.55, -V_HALF + 0.36, -v_in - 0.01, Z_ROOF - 0.07, Z_ROOF + 0.012)
    mg.box("VA2_Roof", "roof_apron", -4.55, -U_ALC - 0.36, v_in + 0.01, V_HALF - 0.36, Z_ROOF - 0.07, Z_ROOF + 0.012)
    mg.box("VA2_Roof", "roof_apron", U_ALC + 0.36, 4.55, v_in + 0.01, V_HALF - 0.36, Z_ROOF - 0.07, Z_ROOF + 0.012)

    # 5. Exterior Punched Walls along ALL 12 GIS Edges (trimmed cleanly at corners -> ZERO SAT!)
    # Long West wall: (-U_HALF, +V_HALF) -> (-U_HALF, -V_HALF) (inward +U)
    L_long = 2.0 * V_HALF
    w_wins = []
    w_louvers = []
    for cy in (-15.4, -9.4, -3.0, 3.4, 9.8, 15.2):
        s = V_HALF - cy
        w_wins.append((s - 1.15, s + 1.15, 2.02, 2.78, "window"))
        w_louvers.append((s - 1.75, s + 1.75, 3.74, 4.94))
    build_punched_wall(mg, "VA2_Ext_Walls", "VA2_Int_Liner", "VA2_Win_Frames", "VA2_Glass_Ext",
                       (-U_HALF, V_HALF), (-U_HALF, -V_HALF), 0.00, Z_PARA, w_wins, w_louvers)

    # Long East wall: (+U_HALF, -V_HALF) -> (+U_HALF, +V_HALF) (inward -U)
    # Includes East Staff Entry Door at v = -15.4 (facing parking lot!) + 5 clerestory window bays
    e_wins = [(V_HALF - 15.4 - 0.62, V_HALF - 15.4 + 0.62, 0.04, 2.26, "door_single")]
    e_louvers = []
    for cy in (-9.4, -3.0, 3.4, 9.8, 15.2):
        s = cy + V_HALF
        e_wins.append((s - 1.15, s + 1.15, 2.02, 2.78, "window"))
        e_louvers.append((s - 1.75, s + 1.75, 3.74, 4.94))
    e_louvers.append((V_HALF - 15.4 - 1.50, V_HALF - 15.4 + 1.50, 3.74, 4.94))
    build_punched_wall(mg, "VA2_Ext_Walls", "VA2_Int_Liner", "VA2_Win_Frames", "VA2_Glass_Ext",
                       (U_HALF, -V_HALF), (U_HALF, V_HALF), 0.00, Z_PARA, e_wins, e_louvers)

    # South End (5 edges: 100% WATERTIGHT corner closure w/ ZERO slits & ZERO SAT!)
    # SW pier (v=-V_HALF, inward +V): u from -U_HALF+0.23 to -U_ALC
    build_punched_wall(mg, "VA2_Ext_Walls", "VA2_Int_Liner", "VA2_Win_Frames", "VA2_Glass_Ext",
                       (-U_HALF + 0.23, -V_HALF), (-U_ALC, -V_HALF), 0.00, Z_PARA, [], [], int_trim_s=0.14, int_trim_e=0.25)
    # Alcove W return (u=-U_ALC, inward -U -> u in [-U_ALC-0.22, -U_ALC]): spans -V_HALF+0.23 to -V_ALC+0.22 sealing recessed wall!
    build_punched_wall(mg, "VA2_Ext_Walls", "VA2_Int_Liner", "VA2_Win_Frames", "VA2_Glass_Ext",
                       (-U_ALC, -V_HALF + 0.23), (-U_ALC, -V_ALC + 0.22), 0.00, Z_PARA, [], [], int_trim_s=0.35, int_trim_e=0.35, proud_trim=False)
    # Recessed South Staff Entry Alcove Wall (L = 5.67 m, spans -U_ALC+0.008..+U_ALC-0.008 -> ZERO corner slit!)
    L_alc = 2.0 * U_ALC - 0.016
    build_punched_wall(mg, "VA2_Ext_Walls", "VA2_Int_Liner", "VA2_Win_Frames", "VA2_Glass_Ext",
                       (-U_ALC + 0.008, -V_ALC), (U_ALC - 0.008, -V_ALC), 0.00, Z_PARA,
                       [(0.5 * L_alc - 1.05, 0.5 * L_alc + 1.05, 0.04, 2.28, "door_double")],
                       [(0.5 * L_alc - 1.60, 0.5 * L_alc + 1.60, 3.74, 4.94)],
                       int_trim_s=0.02, int_trim_e=0.02)
    # Alcove E return (u=+U_ALC, inward +U -> u in [+U_ALC, +U_ALC+0.22]): spans -V_ALC+0.22 to -V_HALF+0.23!
    build_punched_wall(mg, "VA2_Ext_Walls", "VA2_Int_Liner", "VA2_Win_Frames", "VA2_Glass_Ext",
                       (U_ALC, -V_ALC + 0.22), (U_ALC, -V_HALF + 0.23), 0.00, Z_PARA, [], [], int_trim_s=0.35, int_trim_e=0.35, proud_trim=False)
    # SE pier (v=-V_HALF, inward +V): u from +U_ALC to +U_HALF-0.23
    build_punched_wall(mg, "VA2_Ext_Walls", "VA2_Int_Liner", "VA2_Win_Frames", "VA2_Glass_Ext",
                       (U_ALC, -V_HALF), (U_HALF - 0.23, -V_HALF), 0.00, Z_PARA, [], [], int_trim_s=0.25, int_trim_e=0.14)

    # North End (5 edges: 100% WATERTIGHT corner closure w/ ZERO slits & ZERO SAT!)
    build_punched_wall(mg, "VA2_Ext_Walls", "VA2_Int_Liner", "VA2_Win_Frames", "VA2_Glass_Ext",
                       (U_HALF - 0.23, V_HALF), (U_ALC, V_HALF), 0.00, Z_PARA, [], [], int_trim_s=0.14, int_trim_e=0.25)
    build_punched_wall(mg, "VA2_Ext_Walls", "VA2_Int_Liner", "VA2_Win_Frames", "VA2_Glass_Ext",
                       (U_ALC, V_HALF - 0.23), (U_ALC, V_ALC - 0.22), 0.00, Z_PARA, [], [], int_trim_s=0.35, int_trim_e=0.35, proud_trim=False)
    # Recessed North Biosecurity Receiving Bay Wall (full width -U_ALC+0.008..+U_ALC-0.008 -> ZERO corner slit!)
    build_punched_wall(mg, "VA2_Ext_Walls", "VA2_Int_Liner", "VA2_Win_Frames", "VA2_Glass_Ext",
                       (U_ALC - 0.008, V_ALC), (-U_ALC + 0.008, V_ALC), 0.00, Z_PARA,
                       [(0.5 * L_alc - 1.20, 0.5 * L_alc + 1.20, 0.04, 2.38, "door_double")],
                       [(0.5 * L_alc - 1.60, 0.5 * L_alc + 1.60, 3.74, 4.94)],
                       int_trim_s=0.02, int_trim_e=0.02)
    build_punched_wall(mg, "VA2_Ext_Walls", "VA2_Int_Liner", "VA2_Win_Frames", "VA2_Glass_Ext",
                       (-U_ALC, V_ALC - 0.22), (-U_ALC, V_HALF - 0.23), 0.00, Z_PARA, [], [], int_trim_s=0.35, int_trim_e=0.35, proud_trim=False)
    build_punched_wall(mg, "VA2_Ext_Walls", "VA2_Int_Liner", "VA2_Win_Frames", "VA2_Glass_Ext",
                       (-U_ALC, V_HALF), (-U_HALF + 0.23, V_HALF), 0.00, Z_PARA, [], [], int_trim_s=0.25, int_trim_e=0.14)

    # 6. Continuous Indiana Limestone Parapet Coping Capping All 12 Edges (Z = 5.55..5.65, strictly disjoint strips!)
    zc0, zc1 = Z_PARA + 0.008, Z_PARA + 0.11
    mg.box("VA2_Roof_Coping", "limestone", -U_HALF - 0.04, -U_HALF + 0.26, -V_HALF - 0.04, V_HALF + 0.04, zc0, zc1)
    mg.box("VA2_Roof_Coping", "limestone", U_HALF - 0.26, U_HALF + 0.04, -V_HALF - 0.04, V_HALF + 0.04, zc0, zc1)
    for sv in (-1, 1):
        va_e = (V_HALF - 0.26, V_HALF + 0.04) if sv > 0 else (-V_HALF - 0.04, -V_HALF + 0.26)
        mg.box("VA2_Roof_Coping", "limestone", -U_HALF + 0.28, -U_ALC + 0.04, va_e[0], va_e[1], zc0, zc1)
        mg.box("VA2_Roof_Coping", "limestone", U_ALC - 0.04, U_HALF - 0.28, va_e[0], va_e[1], zc0, zc1)
        vb_e = (V_ALC - 0.26, V_ALC + 0.04) if sv > 0 else (-V_ALC - 0.04, -V_ALC + 0.26)
        mg.box("VA2_Roof_Coping", "limestone", -U_ALC - 0.02, U_ALC + 0.02, vb_e[0], vb_e[1], zc0, zc1)
        vr_0, vr_1 = (V_ALC + 0.05, V_HALF - 0.28) if sv > 0 else (-V_HALF + 0.28, -V_ALC - 0.05)
        mg.box("VA2_Roof_Coping", "limestone", -U_ALC - 0.04, -U_ALC + 0.24, vr_0, vr_1, zc0, zc1)
        mg.box("VA2_Roof_Coping", "limestone", U_ALC - 0.24, U_ALC + 0.04, vr_0, vr_1, zc0, zc1)

    # 7. Rooftop Mechanical Equipment matching Esri Aerial (`esri_world_imagery_va2_2026-10-26.jpg`!)
    # Prominent NW corner rooftop HVAC condensing chiller unit (u=-4.1..-1.5, v=+12.8..+16.6)
    mg.box("VA2_Roof_HVAC", "steel_beam", -4.10, -1.50, 12.80, 16.60, Z_ROOF + 0.01, Z_ROOF + 0.22)
    mg.box("VA2_Roof_HVAC", "galvanized", -4.05, -1.55, 12.85, 16.55, Z_ROOF + 0.228, Z_ROOF + 1.38)
    mg.box("VA2_Roof_HVAC", "bronze_dark", -4.12, -1.48, 12.78, 16.62, Z_ROOF + 1.388, Z_ROOF + 1.46)
    for fv in (13.85, 15.55):
        mg.cyl("VA2_Roof_HVAC", "bronze_dark", -2.80, fv, Z_ROOF + 1.468, Z_ROOF + 1.600, 0.62, segs=18)
        mg.cyl("VA2_Roof_HVAC", "louver_plenum", -2.80, fv, Z_ROOF + 1.608, Z_ROOF + 1.622, 0.54, segs=16)
        mg.box("VA2_Roof_HVAC", "galvanized", -3.28, -2.32, fv - 0.05, fv + 0.05, Z_ROOF + 1.630, Z_ROOF + 1.652)
        mg.box("VA2_Roof_HVAC", "galvanized", -2.85, -2.75, fv - 0.48, fv - 0.06, Z_ROOF + 1.630, Z_ROOF + 1.652)
        mg.box("VA2_Roof_HVAC", "galvanized", -2.85, -2.75, fv + 0.06, fv + 0.48, Z_ROOF + 1.630, Z_ROOF + 1.652)
    # Centerline row of 5 HEPA biosecurity exhaust stacks & weather caps (matching Esri aerial!)
    for ev in (-12.5, -6.2, 0.2, 6.6, 12.2):
        mg.box("VA2_Roof_HVAC", "galvanized", -0.42, 0.42, ev - 0.42, ev + 0.42, Z_ROOF + 0.01, Z_ROOF + 0.36)
        mg.cyl("VA2_Roof_HVAC", "stainless", 0.0, ev, Z_ROOF + 0.368, Z_ROOF + 1.12, 0.22, segs=16)
        mg.cyl("VA2_Roof_HVAC", "galvanized", 0.0, ev, Z_ROOF + 1.14, Z_ROOF + 1.24, 0.34, segs=16, r_top=0.12)
    # East roof gooseneck fresh-air intake vents + Roof access hatch w/ yellow safety rail near SE/NE
    for gv in (-14.0, -4.0, 5.0, 14.0):
        mg.cyl("VA2_Roof_HVAC", "galvanized", 2.8, gv, Z_ROOF + 0.01, Z_ROOF + 0.58, 0.16, segs=14)
        mg.cyl("VA2_Roof_HVAC", "bronze_dark", 2.8, gv, Z_ROOF + 0.59, Z_ROOF + 0.68, 0.26, segs=14, r_top=0.14)
    # Roof Access Hatch (above NE interstitial stair!) w/ safety-yellow grab rail
    mg.box("VA2_Roof_HVAC", "galvanized", 3.95, 5.15, 14.50, 15.80, Z_ROOF + 0.016, Z_ROOF + 0.28)
    mg.box("VA2_Roof_HVAC", "bronze_dark", 3.90, 5.20, 14.45, 15.85, Z_ROOF + 0.288, Z_ROOF + 0.36)
    for pu, pv in [(3.85, 14.40), (3.85, 15.90), (5.25, 14.40), (5.25, 15.90)]:
        mg.cyl("VA2_Roof_HVAC", "safety_yellow", pu, pv, Z_ROOF + 0.016, Z_ROOF + 1.06, 0.022, segs=8)
    mg.pipe("VA2_Roof_HVAC", "safety_yellow", (3.85, 14.40, Z_ROOF + 1.05), (3.85, 15.90, Z_ROOF + 1.05), 0.022, segs=8)
    mg.pipe("VA2_Roof_HVAC", "safety_yellow", (5.25, 14.40, Z_ROOF + 1.05), (5.25, 15.90, Z_ROOF + 1.05), 0.022, segs=8)
    mg.pipe("VA2_Roof_HVAC", "safety_yellow", (3.85, 15.90, Z_ROOF + 1.05), (5.25, 15.90, Z_ROOF + 1.05), 0.022, segs=8)

    # 8. Entry Canopies, Signage Plaques, Downspouts, Bollards, Stoops & Site Apron
    # South Staff Entry Canopy + Exterior Purdue VA2 Plaque + Wall Sconces
    mg.box("VA2_Canopies", "bronze_dark", -2.70, 2.70, -V_HALF - 0.85, -V_ALC - 0.02, 2.52, 2.68)
    mg.box("VA2_Canopies", "bronze_dark", -2.55, -2.47, -V_HALF - 0.72, -V_HALF - 0.64, 0.04, 2.51)
    mg.box("VA2_Canopies", "bronze_dark", 2.47, 2.55, -V_HALF - 0.72, -V_HALF - 0.64, 0.04, 2.51)
    mg.box("VA2_Signage", "bronze_dark", -5.45, -3.55, -V_HALF - 0.06, -V_HALF - 0.01, 1.48, 2.20)
    mg.quad_uv("VA2_Signage", "tex_plaque", (-5.40, -V_HALF - 0.072, 1.52), (-3.60, -V_HALF - 0.072, 1.52),
               (-3.60, -V_HALF - 0.072, 2.16), (-5.40, -V_HALF - 0.072, 2.16))
    mg.box("VA2_Signage", "bronze_dark", 1.35, 2.25, -V_ALC - 0.06, -V_ALC - 0.01, 1.32, 1.92)
    mg.quad_uv("VA2_Signage", "tex_bsl2", (1.38, -V_ALC - 0.072, 1.35), (2.22, -V_ALC - 0.072, 1.35),
               (2.22, -V_ALC - 0.072, 1.89), (1.38, -V_ALC - 0.072, 1.89))

    # North Receiving Canopy + Plaque + Safety Bollards + Washdown Hose Station
    mg.box("VA2_Canopies", "bronze_dark", -2.70, 2.70, V_ALC + 0.02, V_HALF + 1.05, 2.68, 2.86)
    mg.box("VA2_Canopies", "bronze_dark", -2.55, -2.47, V_HALF + 0.88, V_HALF + 0.96, 0.04, 2.67)
    mg.box("VA2_Canopies", "bronze_dark", 2.47, 2.55, V_HALF + 0.88, V_HALF + 0.96, 0.04, 2.67)
    mg.box("VA2_Signage", "bronze_dark", 3.55, 5.45, V_HALF + 0.01, V_HALF + 0.06, 1.48, 2.20)
    mg.quad_uv("VA2_Signage", "tex_plaque", (5.40, V_HALF + 0.072, 1.52), (3.60, V_HALF + 0.072, 1.52),
               (3.60, V_HALF + 0.072, 2.16), (5.40, V_HALF + 0.072, 2.16))
    for bu in (-1.65, 1.65):
        mg.cyl("VA2_Site_Details", "safety_yellow", bu, V_HALF + 0.65, 0.005, 1.02, 0.075, segs=14)
        mg.cyl("VA2_Site_Details", "bronze_dark", bu, V_HALF + 0.65, 1.024, 1.06, 0.072, segs=14, r_top=0.04)

    # East Staff Entry Canopy, Plaque, Wall Sconce, Concrete Stoop & Safety Bollards (v = -15.4)
    mg.box("VA2_Canopies", "bronze_dark", U_HALF + 0.02, U_HALF + 1.35, -16.55, -14.25, 2.42, 2.56)
    mg.pipe("VA2_Canopies", "bronze_dark", (U_HALF + 0.04, -16.45, 3.15), (U_HALF + 1.25, -16.45, 2.56), 0.022, segs=8)
    mg.pipe("VA2_Canopies", "bronze_dark", (U_HALF + 0.04, -14.35, 3.15), (U_HALF + 1.25, -14.35, 2.56), 0.022, segs=8)
    mg.box("VA2_Signage", "bronze_dark", U_HALF + 0.01, U_HALF + 0.06, -13.90, -12.30, 1.46, 2.08)
    mg.quad_uv("VA2_Signage", "tex_plaque", (U_HALF + 0.072, -13.86, 1.50), (U_HALF + 0.072, -12.34, 1.50),
               (U_HALF + 0.072, -12.34, 2.04), (U_HALF + 0.072, -13.86, 2.04))
    # Architectural Dark-Bronze Wall-Pack Sconce Housing w/ recessed warm diffuser + Dome-Capped Yellow Bollards!
    mg.box("VA2_Canopies", "bronze_dark", U_HALF + 0.01, U_HALF + 0.16, -14.62, -14.28, 2.26, 2.32)
    mg.box("VA2_Canopies", "bronze_dark", U_HALF + 0.01, U_HALF + 0.13, -14.62, -14.28, 2.02, 2.07)
    mg.box("VA2_Canopies", "bronze_dark", U_HALF + 0.01, U_HALF + 0.13, -14.62, -14.57, 2.076, 2.254)
    mg.box("VA2_Canopies", "bronze_dark", U_HALF + 0.01, U_HALF + 0.13, -14.33, -14.28, 2.076, 2.254)
    mg.box("VA2_Canopies", "led_warm", U_HALF + 0.03, U_HALF + 0.11, -14.56, -14.34, 2.078, 2.252)
    for bv in (-16.65, -14.15):
        mg.cyl("VA2_Site_Details", "safety_yellow", U_HALF + 1.55, bv, 0.008, 0.94, 0.072, segs=16)
        mg.cyl("VA2_Site_Details", "safety_yellow", U_HALF + 1.55, bv, 0.944, 0.985, 0.070, segs=16, r_top=0.036)
        mg.cyl("VA2_Site_Details", "bronze_dark", U_HALF + 1.55, bv, 0.988, 1.005, 0.034, segs=14, r_top=0.010)
    # 4 Corner Exterior Dark-Bronze Roof Scuppers & Vertical Downspouts + Splash Blocks (strictly clear of plinth!)
    for su in (-1, 1):
        for sv in (-1, 1):
            du_x = su * (U_HALF + 0.09)
            dv_y = sv * (V_HALF - 0.55)
            mg.box("VA2_Site_Details", "bronze_dark", du_x - 0.07, du_x + 0.07, dv_y - 0.14, dv_y + 0.14, Z_ROOF - 0.10, Z_ROOF + 0.12)
            mg.box("VA2_Site_Details", "bronze_dark", du_x - 0.05, du_x + 0.05, dv_y - 0.05, dv_y + 0.05, 0.16, Z_ROOF - 0.108)
            sp_x = su * (U_HALF + 0.24)
            mg.box("VA2_Site_Details", "concrete", sp_x - 0.16, sp_x + 0.16, dv_y - 0.30, dv_y + 0.30, 0.012, 0.085)
    # Concrete Perimeter Walkways (strictly disjoint from building footprint -> 0 SAT!)
    mg.box("VA2_Site_Apron", "concrete", U_HALF + 0.02, U_HALF + 2.40, -V_HALF - 2.20, V_HALF + 2.20, -0.14, 0.00)
    mg.box("VA2_Site_Apron", "concrete", -U_HALF - 1.60, -U_HALF - 0.02, -V_HALF - 2.20, V_HALF + 2.20, -0.14, 0.00)
    mg.box("VA2_Site_Apron", "concrete", -U_HALF, U_HALF, -V_HALF - 2.20, -V_HALF - 0.02, -0.14, 0.00)
    mg.box("VA2_Site_Apron", "concrete", -U_ALC + 0.02, U_ALC - 0.02, -V_HALF - 0.01, -V_ALC - 0.02, -0.14, 0.02)
    mg.box("VA2_Site_Apron", "concrete", -U_HALF, U_HALF, V_HALF + 0.02, V_HALF + 2.20, -0.14, 0.00)
    mg.box("VA2_Site_Apron", "concrete", -U_ALC + 0.02, U_ALC - 0.02, V_ALC + 0.02, V_HALF + 0.01, -0.14, 0.02)

    # Low Stone-Curbed Mulch Beds + Smooth Subdivided Organic Evergreen Foundation Shrubs at End Bays
    for su in (-1, 1):
        for sv in (-1, 1):
            u0, u1 = (U_ALC + 0.35, U_HALF - 0.35) if su > 0 else (-U_HALF + 0.35, -U_ALC - 0.35)
            v0, v1 = (V_HALF + 0.18, V_HALF + 1.25) if sv > 0 else (-V_HALF - 1.25, -V_HALF - 0.18)
            mg.box("VA2_Site_Planters", "limestone", u0, u1, v0, v1, 0.006, 0.22)
            mg.box("VA2_Site_Planters", "mulch", u0 + 0.10, u1 - 0.10, v0 + 0.10, v1 - 0.10, 0.18, 0.238)
            for k in range(3):
                su_p = u0 + 0.55 + k * ((u1 - u0 - 1.10) / 2.0)
                mg.organic_shrub("VA2_Site_Shrubs", su_p, 0.5 * (v0 + v1), 0.24, scale=0.95 + 0.12 * (k % 2), seed=k * 7 + (su + 2) * 3 + (sv + 2))


# ---------------------------------------------------------------------------
# INTERIOR HELPER FIXTURES (Cased Biosecurity Doors, Toilets, Sinks, Swivel Chairs)
# ---------------------------------------------------------------------------
def add_bio_door(mg, obj, axis, coord, pos, zf, side=1, open_leaf=False, vision=True, plaque=True):
    """Cased biosecurity steel door w/ glazed vision lite, kickplates, lever, Magnehelic pressure gauge & plaque (0 SAT!)."""
    hw = 0.48
    h_dr = 2.14
    if axis == "u":
        mg.box(obj, "door_frame", coord - 0.088, coord + 0.088, pos - hw - 0.065, pos - hw, zf + 0.002, zf + h_dr + 0.065)
        mg.box(obj, "door_frame", coord - 0.088, coord + 0.088, pos + hw, pos + hw + 0.065, zf + 0.002, zf + h_dr + 0.065)
        mg.box(obj, "door_frame", coord - 0.088, coord + 0.088, pos - hw + 0.004, pos + hw - 0.004, zf + h_dr + 0.004, zf + h_dr + 0.065)
        if not open_leaf:
            if vision:
                mg.box(obj, "door_steel", coord - 0.024, coord + 0.024, pos - hw + 0.008, pos + hw - 0.008, zf + 0.008, zf + 1.24)
                mg.box(obj, "door_steel", coord - 0.024, coord + 0.024, pos - hw + 0.008, pos + hw - 0.008, zf + 1.92, zf + h_dr - 0.004)
                mg.box(obj, "door_steel", coord - 0.024, coord + 0.024, pos - hw + 0.008, pos - 0.22, zf + 1.246, zf + 1.914)
                mg.box(obj, "door_steel", coord - 0.024, coord + 0.024, pos + 0.22, pos + hw - 0.008, zf + 1.246, zf + 1.914)
                mg.quad_glass_outward(obj, "glass_clear", (coord, pos - 0.21, zf + 1.254), (coord, pos + 0.21, zf + 1.254),
                                      (coord, pos + 0.21, zf + 1.906), (coord, pos - 0.21, zf + 1.906))
            else:
                mg.box(obj, "door_steel", coord - 0.024, coord + 0.024, pos - hw + 0.008, pos + hw - 0.008, zf + 0.008, zf + h_dr - 0.004)
            # Stainless kickplates + chrome lever handle
            mg.box(obj, "stainless", coord + 0.032, coord + 0.040, pos - hw + 0.04, pos + hw - 0.04, zf + 0.02, zf + 0.28)
            mg.box(obj, "stainless", coord - 0.040, coord - 0.032, pos - hw + 0.04, pos + hw - 0.04, zf + 0.02, zf + 0.28)
            hx = coord + (0.036 if side > 0 else -0.072)
            mg.box(obj, "chrome", hx, hx + 0.036, pos + 0.28, pos + 0.40, zf + 0.98, zf + 1.02)
        if plaque:
            px = coord + (0.088 if side > 0 else -0.104)
            mg.box(obj, "door_frame", px, px + 0.016, pos + hw + 0.14, pos + hw + 0.42, zf + 1.46, zf + 1.64)
            qx = coord + (0.114 if side > 0 else -0.114)
            if side > 0:
                mg.quad_uv(obj, "tex_suite", (qx, pos + hw + 0.15, zf + 1.47), (qx, pos + hw + 0.41, zf + 1.47),
                           (qx, pos + hw + 0.41, zf + 1.63), (qx, pos + hw + 0.15, zf + 1.63))
            else:
                mg.quad_uv(obj, "tex_suite", (qx, pos + hw + 0.41, zf + 1.47), (qx, pos + hw + 0.15, zf + 1.47),
                           (qx, pos + hw + 0.15, zf + 1.63), (qx, pos + hw + 0.41, zf + 1.63))
            # Magnehelic room differential pressure gauge beside door!
            gx = coord + (0.095 if side > 0 else -0.125)
            mg.box(obj, "stainless", gx, gx + 0.030, pos - hw - 0.30, pos - hw - 0.14, zf + 1.46, zf + 1.62)
            mg.cyl(obj, "porcelain", gx + (0.034 if side > 0 else -0.004), pos - hw - 0.22, zf + 1.50, zf + 1.58, 0.018, segs=10)
    else:
        mg.box(obj, "door_frame", pos - hw - 0.065, pos - hw, coord - 0.088, coord + 0.088, zf + 0.002, zf + h_dr + 0.065)
        mg.box(obj, "door_frame", pos + hw, pos + hw + 0.065, coord - 0.088, coord + 0.088, zf + 0.002, zf + h_dr + 0.065)
        mg.box(obj, "door_frame", pos - hw + 0.004, pos + hw - 0.004, coord - 0.088, coord + 0.088, zf + h_dr + 0.004, zf + h_dr + 0.065)
        if not open_leaf:
            if vision:
                mg.box(obj, "door_steel", pos - hw + 0.008, pos + hw - 0.008, coord - 0.024, coord + 0.024, zf + 0.008, zf + 1.24)
                mg.box(obj, "door_steel", pos - hw + 0.008, pos + hw - 0.008, coord - 0.024, coord + 0.024, zf + 1.92, zf + h_dr - 0.004)
                mg.box(obj, "door_steel", pos - hw + 0.008, pos - 0.22, coord - 0.024, coord + 0.024, zf + 1.246, zf + 1.914)
                mg.box(obj, "door_steel", pos + 0.22, pos + hw - 0.008, coord - 0.024, coord + 0.024, zf + 1.246, zf + 1.914)
                mg.quad_glass_outward(obj, "glass_clear", (pos - 0.21, coord, zf + 1.254), (pos + 0.21, coord, zf + 1.254),
                                      (pos + 0.21, coord, zf + 1.906), (pos - 0.21, coord, zf + 1.906))
            else:
                mg.box(obj, "door_steel", pos - hw + 0.008, pos + hw - 0.008, coord - 0.024, coord + 0.024, zf + 0.008, zf + h_dr - 0.004)
            hy = coord + (0.036 if side > 0 else -0.072)
            mg.box(obj, "chrome", pos + 0.28, pos + 0.40, hy, hy + 0.036, zf + 0.98, zf + 1.02)


def add_partition(mg, obj, axis, coord, a0, a1, zf, zc, doors=None, wall_mat="wall_frp", cove_sides=(1, -1)):
    """Full-height clinical drywall/CMU partition cleanly split around cased biosecurity doors + coved baseboards (0 SAT!)."""
    doors = sorted(doors or [], key=lambda d: d[0])
    hw = 0.48
    h_dr = 2.14
    segs = []
    cur = a0
    for dp, side, open_leaf, vision, plaque in doors:
        da, db = dp - hw - 0.066, dp + hw + 0.066
        if da > cur + 0.02:
            segs.append((cur, da))
        # Header above door (0.5 mm clearance -> zero visible header cracks, opposite normals -> 0 SAT!)
        if axis == "u":
            mg.box(obj, wall_mat, coord - 0.07, coord + 0.07, da + 0.0005, db - 0.0005, zf + h_dr + 0.066, zc)
        else:
            mg.box(obj, wall_mat, da + 0.0005, db - 0.0005, coord - 0.07, coord + 0.07, zf + h_dr + 0.066, zc)
        add_bio_door(mg, obj, axis, coord, dp, zf, side=side, open_leaf=open_leaf, vision=vision, plaque=plaque)
        cur = db
    if a1 > cur + 0.02:
        segs.append((cur, a1))
    for sa, sb in segs:
        if axis == "u":
            mg.box(obj, wall_mat, coord - 0.07, coord + 0.07, sa, sb, zf + 0.004, zc)
            for cs in cove_sides:
                bu = coord + (0.078 if cs > 0 else -0.098)
                if sb - sa > 0.08:
                    mg.box(obj, "epoxy_cove", bu, bu + 0.020, sa + 0.032, sb - 0.032, zf + 0.004, zf + 0.135)
        else:
            mg.box(obj, wall_mat, sa, sb, coord - 0.07, coord + 0.07, zf + 0.004, zc)
            for cs in cove_sides:
                bv = coord + (0.078 if cs > 0 else -0.098)
                if sb - sa > 0.08:
                    mg.box(obj, "epoxy_cove", sa + 0.032, sb - 0.032, bv, bv + 0.020, zf + 0.004, zf + 0.135)


def add_washdown_hose_station(mg, obj, uw, vw, zf, wall_dir="+V", zc=3.268):
    """
    Wall-mounted veterinary ABSL-2 stainless steel washdown hose reel station w/
    curved saddle bracket, 5 distinct coiled blue hose loops, brass/stainless spray nozzle
    in wall holster, hot/cold mixing valve w/ red & blue handwheels, and full-height
    ceiling supply risers w/ chrome ceiling escutcheons & pipe clamps (0 SAT!).
    wall_dir: direction INTO the wall from the room ('+V', '-V', '-U', '+U').
    """
    # Local frame: +dv points INTO the room (away from wall), +du is right along wall face
    # ang rotates local (du, dv) to world (u, v):
    #   wall_dir='+V' -> room is -V -> local +dv = (0, -1), local +du = (-1, 0) -> ang = 180 deg
    #   wall_dir='-V' -> room is +V -> local +dv = (0, +1), local +du = (+1, 0) -> ang = 0 deg
    #   wall_dir='-U' -> room is +U -> local +dv = (+1, 0), local +du = (0, -1) -> ang = -90 deg
    #   wall_dir='+U' -> room is -U -> local +dv = (-1, 0), local +du = (0, +1) -> ang = +90 deg
    ang = {"-V": 0.0, "+V": 180.0, "-U": -90.0, "+U": 90.0}[wall_dir]
    ar = math.radians(ang)
    ca, sa = math.cos(ar), math.sin(ar)

    def lpt(du, dv, dz):
        return (uw + du * ca - dv * sa, vw + du * sa + dv * ca, zf + dz)

    # 1. Heavy-gauge brushed stainless wall mounting backplate + 4 corner chrome bolts (dv = 0.008..0.024)
    mg.box_rot(obj, "stainless", uw, vw, zf + 1.02, zf + 1.56, ang, -0.22, 0.22, 0.008, 0.024)
    for bu in (-0.18, 0.18):
        for bz in (1.06, 1.52):
            mg.pipe(obj, "chrome", lpt(bu, 0.025, bz), lpt(bu, 0.036, bz), 0.010, segs=6)

    # 2. Stainless steel hose-rack reel saddle cheeks & central horizontal hub drum (dv = 0.026..0.22)
    mg.box_rot(obj, "stainless", uw, vw, zf + 1.32, zf + 1.46, ang, -0.14, 0.14, 0.026, 0.215)
    mg.box_rot(obj, "stainless", uw, vw, zf + 1.24, zf + 1.52, ang, -0.16, -0.135, 0.026, 0.235)
    mg.box_rot(obj, "stainless", uw, vw, zf + 1.24, zf + 1.52, ang, 0.135, 0.16, 0.026, 0.235)
    mg.pipe(obj, "chrome", lpt(-0.17, 0.125, 1.39), lpt(0.17, 0.125, 1.39), 0.020, segs=10)

    # 3. 5 Distinct Coiled Blue Washdown Hose Torus/Loops draped over saddle (clear open center!)
    n_seg = 16
    for li in range(5):
        dv_ring = 0.056 + li * 0.034
        ru_loop = 0.205 + (li % 2) * 0.008
        rz_loop = 0.235 + (li % 2) * 0.008
        cz_loop = 1.255
        for k in range(n_seg):
            a0 = 2.0 * math.pi * k / n_seg
            a1 = 2.0 * math.pi * (k + 1) / n_seg
            p0 = lpt(ru_loop * math.cos(a0), dv_ring, cz_loop + rz_loop * math.sin(a0))
            p1 = lpt(ru_loop * math.cos(a1), dv_ring, cz_loop + rz_loop * math.sin(a1))
            mg.pipe(obj, "hose_blue", p0, p1, 0.017, segs=8)

    # 4. Hanging blue hose tail -> Brass/Stainless Pistol-Grip Washdown Spray Nozzle in wall holster!
    mg.pipe(obj, "hose_blue", lpt(0.205, 0.19, 1.22), lpt(0.285, 0.11, 1.02), 0.016, segs=8)
    mg.pipe(obj, "hose_blue", lpt(0.285, 0.11, 1.02), lpt(0.285, 0.075, 1.14), 0.016, segs=8)
    # Stainless wall holster clip
    mg.box_rot(obj, "stainless", uw, vw, zf + 1.12, zf + 1.26, ang, 0.24, 0.33, 0.008, 0.028)
    mg.box_rot(obj, "stainless", uw, vw, zf + 1.14, zf + 1.24, ang, 0.24, 0.33, 0.029, 0.088)
    # Pistol-grip nozzle body (stainless/copper barrel + dark-bronze rubber guard + chrome trigger)
    mg.pipe(obj, "stainless", lpt(0.285, 0.075, 1.14), lpt(0.285, 0.075, 1.28), 0.018, segs=10)
    mg.pipe(obj, "copper", lpt(0.285, 0.075, 1.28), lpt(0.285, 0.165, 1.31), 0.018, 0.014, segs=10)
    mg.pipe(obj, "bronze_dark", lpt(0.285, 0.165, 1.31), lpt(0.285, 0.195, 1.32), 0.022, 0.018, segs=10)
    mg.pipe(obj, "chrome", lpt(0.285, 0.095, 1.18), lpt(0.285, 0.135, 1.26), 0.008, segs=6)

    # 5. Hot/Cold Mixing Valve Assembly above reel + Full-Height Ceiling Supply Risers & Escutcheons!
    # Chrome mixing tee body + central outlet whip down into hose saddle
    mg.box_rot(obj, "stainless", uw, vw, zf + 1.66, zf + 1.76, ang, -0.18, 0.18, 0.010, 0.075)
    mg.pipe(obj, "chrome", lpt(-0.18, 0.062, 1.71), lpt(0.18, 0.062, 1.71), 0.020, segs=10)
    mg.pipe(obj, "chrome", lpt(0.0, 0.062, 1.70), lpt(0.0, 0.080, 1.50), 0.018, segs=10)
    # Red (Hot) & Blue (Cold) valve handwheels on left/right of mixing tee
    mg.pipe(obj, "pipe_red", lpt(0.14, 0.068, 1.71), lpt(0.14, 0.118, 1.71), 0.036, segs=12)
    mg.pipe(obj, "hose_blue", lpt(-0.14, 0.068, 1.71), lpt(-0.14, 0.118, 1.71), 0.036, segs=12)
    # Full-height Cold (copper) and Hot (pipe_red) risers cleanly up to ceiling (zc - 0.008) + chrome ceiling escutcheons + wall clamps!
    z_top = zc - zf - 0.006
    for du_p, pmat in [(-0.18, "copper"), (0.18, "pipe_red")]:
        mg.pipe(obj, pmat, lpt(du_p, 0.056, 1.71), lpt(du_p, 0.056, z_top), 0.016, segs=10)
        # Ceiling escutcheon flange collar
        mg.pipe(obj, "chrome", lpt(du_p, 0.056, z_top - 0.022), lpt(du_p, 0.056, z_top), 0.040, segs=12)
        # Wall stand-off pipe clamp brackets at z = 2.25 & 2.85
        for cz_c in (2.25, 2.85):
            if zf + cz_c < zc - 0.15:
                mg.box_rot(obj, "stainless", uw, vw, zf + cz_c - 0.018, zf + cz_c + 0.018, ang, du_p - 0.032, du_p + 0.032, 0.008, 0.068)


def add_stainless_sink(mg, obj, uc, vc, zf, wall_dir="-V"):
    """Wall-mounted commercial stainless scrub/handwash sink w/ seamless mitered hollow basin, gooseneck faucet & chrome P-trap!"""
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
    """Recessed slotted stainless biosecurity floor washdown trench drain grate (zero flat gray ribbons, 0 SAT!)."""
    mg.box(obj, "louver_plenum", u0 + 0.03, u1 - 0.03, v0 + 0.03, v1 - 0.03, zf + 0.002, zf + 0.009)
    mg.box(obj, "stainless", u0, u0 + 0.028, v0, v1, zf + 0.002, zf + 0.016)
    mg.box(obj, "stainless", u1 - 0.028, u1, v0, v1, zf + 0.002, zf + 0.016)
    n_bars = max(8, int((v1 - v0) / 0.14))
    step = (v1 - v0 - 0.06) / n_bars
    for bi in range(n_bars + 1):
        bv = v0 + 0.03 + bi * step
        mg.box(obj, "stainless", u0 + 0.032, u1 - 0.032, bv - 0.022, bv + 0.022, zf + 0.011, zf + 0.017)


def add_sculpted_toilet(mg, obj, uc, vc, zf, face_dir="+V"):
    """Sculpted 16-seg rounded porcelain institutional toilet w/ tapered pedestal, oval bowl, contrasting dark seat & bold chrome Sloan flushometer."""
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
    """Ergonomic lab/office 5-star chrome swivel chair w/ smooth cushioned seat, curved contoured backrest & armrests."""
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


# ---------------------------------------------------------------------------
# PART 2: LEVEL 1 COMPLETE OCCUPIED VETERINARY BIOSAFETY & ISOLATION INTERIOR
# ---------------------------------------------------------------------------
def build_level1_interior(mg):
    zf = 0.040
    zc = Z_C1 - 0.012
    obj = "VA2_Int_L1"
    u_w = U_HALF - 0.36   # 6.087 m
    v_n = V_ALC - 0.36    # 18.13 m

    # Continuous Perimeter Coved Baseboards along West & East exterior wall liners (0 SAT!)
    mg.box(obj, "epoxy_cove", -u_w + 0.009, -u_w + 0.027, -v_n + 0.04, v_n - 0.04, zf + 0.002, zf + 0.135)
    mg.box(obj, "epoxy_cove", u_w - 0.027, u_w - 0.009, -14.55, v_n - 0.04, zf + 0.002, zf + 0.135)
    mg.box(obj, "epoxy_cove", u_w - 0.027, u_w - 0.009, -v_n + 0.04, -16.25, zf + 0.002, zf + 0.135)

    # 1. CENTRAL BIOSECURITY SERVICE CORRIDOR (u = -1.18 .. +1.18, v = -12.6 .. +12.6)
    # Crisp safety-yellow floor biosecurity lane stripes + stainless steel corridor bumper rails!
    mg.box(obj, "safety_yellow", -1.04, -0.96, -12.40, 12.40, zf + 0.002, zf + 0.007)
    mg.box(obj, "safety_yellow", 0.96, 1.04, -12.40, 12.40, zf + 0.002, zf + 0.007)
    # West & East Corridor Demising Partitions w/ Cased Vision-Lite Biosecurity Doors to ALL 6 Isolation Suites!
    add_partition(mg, obj, "u", -1.25, -12.529, 12.529, zf, zc, [
        (-9.4, 1, False, True, True),   # ISO 101 Poultry Isolators
        (-3.0, 1, True, True, True),    # ISO 102 Rodent IVC (open door for sightline!)
        (3.4, 1, False, True, True),    # ISO 103 Swine Washdown Pens
        (9.6, 1, False, True, True),    # Feed & Clean Supply Storage
    ])
    add_partition(mg, obj, "u", 1.25, -12.529, 12.529, zf, zc, [
        (-9.4, -1, True, True, True),   # ISO 104 Vet Prep / Diagnostic Lab (open!)
        (-3.0, -1, False, True, True),  # ISO 105 Small Ruminant Pens
        (3.4, -1, False, True, True),   # ISO 106 Autoclave / Cage-Wash
        (9.6, -1, False, True, True),   # Clinician BAS Office
    ])
    # Corridor Stainless Wall Bumper Rails (between door casings, Z=0.88..0.96)
    for su in (-1, 1):
        rx = su * (1.16 if su > 0 else 1.16)
        r0, r1 = (1.13, 1.17) if su > 0 else (-1.17, -1.13)
        for va, vb in [(-12.4, -10.1), (-8.5, -3.9), (-2.1, 2.5), (4.3, 8.7), (10.5, 12.4)]:
            mg.box(obj, "stainless", r0, r1, va, vb, zf + 0.88, zf + 0.96)
    # Ceiling Vapor-Tight Cleanroom LED Troffers + Glowing Green '< EXIT >' Signs at North & South Corridor Ends!
    for lv in (-10.0, -5.0, 0.0, 5.0, 10.0):
        mg.box(obj, "led_white", -0.22, 0.22, lv - 0.65, lv + 0.65, zc - 0.035, zc - 0.004)
    for ev_x in (-11.6, 11.6):
        mg.box(obj, "bronze_dark", -0.30, 0.30, ev_x - 0.022, ev_x + 0.022, zc - 0.25, zc - 0.04)
        mg.cyl(obj, "chrome", -0.20, ev_x, zc - 0.04, zc - 0.004, 0.008, segs=6)
        mg.cyl(obj, "chrome", 0.20, ev_x, zc - 0.04, zc - 0.004, 0.008, segs=6)
        mg.quad_uv(obj, "tex_exit", (-0.28, ev_x - 0.032, zc - 0.235), (0.28, ev_x - 0.032, zc - 0.235),
                   (0.28, ev_x - 0.032, zc - 0.055), (-0.28, ev_x - 0.032, zc - 0.055))
        mg.quad_uv(obj, "tex_exit", (0.28, ev_x + 0.032, zc - 0.235), (-0.28, ev_x + 0.032, zc - 0.235),
                   (-0.28, ev_x + 0.032, zc - 0.055), (0.28, ev_x + 0.032, zc - 0.055))
    # Mobile Stainless Veterinary Supply Cart parked neatly along East side of corridor (v = -0.2)
    mg.box(obj, "stainless", 0.42, 0.96, -0.65, 0.35, zf + 0.16, zf + 0.19)
    mg.box(obj, "stainless", 0.42, 0.96, -0.65, 0.35, zf + 0.80, zf + 0.84)
    for cx in (0.46, 0.92):
        for cy in (-0.61, 0.31):
            mg.pipe(obj, "chrome", (cx, cy, zf + 0.08), (cx, cy, zf + 0.96), 0.015, segs=8)
            mg.cyl(obj, "bronze_dark", cx, cy, zf + 0.004, zf + 0.075, 0.036, segs=10)
    mg.pipe(obj, "chrome", (0.46, -0.61, zf + 0.96), (0.92, -0.61, zf + 0.96), 0.016, segs=8)
    mg.pipe(obj, "chrome", (0.46, 0.31, zf + 0.96), (0.92, 0.31, zf + 0.96), 0.016, segs=8)
    mg.box(obj, "hdpe_white", 0.48, 0.88, -0.52, -0.04, zf + 0.845, zf + 1.06)
    mg.box(obj, "locker_blue", 0.48, 0.88, 0.02, 0.28, zf + 0.845, zf + 1.02)

    # Cross Partitions separating South Zone (-12.6), Isolation Suites (-6.2, +0.2, +6.6), & North Zone (+12.6) — monolithic seamless walls (0 SAT!)
    for cv_y, d_side, outer_cs, inner_cs in [(-12.60, 1, -1, 1), (12.60, -1, 1, -1)]:
        add_partition(mg, obj, "v", cv_y, -u_w + 0.001, u_w - 0.001, zf, zc, [(0.0, d_side, True, True, False)], cove_sides=(outer_cs,))
        bv_in = cv_y + (0.078 if inner_cs > 0 else -0.098)
        for ba, bb in [(-u_w + 0.035, -1.352), (-1.148, -0.562), (0.562, 1.148), (1.352, u_w - 0.035)]:
            mg.box(obj, "epoxy_cove", ba, bb, bv_in, bv_in + 0.020, zf + 0.004, zf + 0.135)
    for vy in (-6.20, 0.20, 6.60):
        add_partition(mg, obj, "v", vy, -u_w + 0.001, -1.321, zf, zc)
        add_partition(mg, obj, "v", vy, 1.321, u_w - 0.001, zf, zc)

    # 2. SOUTH ZONE (v = -18.1 .. -12.6): Vestibule, Gowning/Shower Airlock (West) & OEP Shelter-in-Place Restroom (East)!
    add_partition(mg, obj, "u", -1.45, -v_n + 0.002, -12.671, zf, zc, [(-15.4, 1, True, True, False)])
    add_partition(mg, obj, "u", 1.45, -v_n + 0.002, -12.671, zf, zc, [(-15.4, -1, True, False, False)], wall_mat="wall_cmu")
    # South Vestibule BSL-2 Sign + Fire Extinguisher Cabinet + Wall Bench
    mg.box(obj, "door_frame", -1.35, -1.32, -14.20, -13.10, zf + 1.32, zf + 2.02)
    mg.quad_uv(obj, "tex_bsl2", (-1.305, -14.16, zf + 1.35), (-1.305, -13.14, zf + 1.35),
               (-1.305, -13.14, zf + 1.99), (-1.305, -14.16, zf + 1.99))
    mg.box(obj, "safety_red", 1.28, 1.36, -13.95, -13.55, zf + 0.92, zf + 1.62)
    mg.box(obj, "led_white", -0.45, 0.45, -15.65, -15.15, zc - 0.035, zc - 0.004)
    # West Biosecurity Gowning & Shower-In/Out Airlock (u = -6.08 .. -1.55, v = -18.1 .. -12.7)
    mg.box(obj, "wall_frp", -u_w + 0.002, -U_ALC + 0.026, -V_ALC + 0.234, -V_ALC + 0.344, zf + 0.012, zc)
    for li in range(5):
        lu = -5.60 + li * 0.62
        mg.box(obj, "locker_blue", lu, lu + 0.56, -18.02, -17.46, zf + 0.02, zf + 1.94)
        mg.box(obj, "chrome", lu + 0.44, lu + 0.48, -17.445, -17.415, zf + 1.05, zf + 1.22)
        mg.box(obj, "stainless", lu + 0.22, lu + 0.34, -17.452, -17.442, zf + 1.72, zf + 1.80)
        for vz in (1.56, 1.62, 0.22, 0.28):
            mg.box(obj, "door_frame", lu + 0.12, lu + 0.44, -17.454, -17.444, zf + vz, zf + vz + 0.024)
    mg.box(obj, "safety_red", -2.35, -1.78, -17.96, -17.44, zf + 0.04, zf + 0.74)
    mg.quad_uv(obj, "tex_bio", (-1.87, -17.432, zf + 0.24), (-2.26, -17.432, zf + 0.24),
               (-2.26, -17.432, zf + 0.63), (-1.87, -17.432, zf + 0.63))
    mg.box(obj, "stainless", -2.38, -1.75, -17.98, -17.42, zf + 0.748, zf + 0.79)
    mg.box(obj, "safety_red", -2.30, -1.83, -17.92, -17.48, zf + 0.798, zf + 0.85)
    mg.box(obj, "chrome", -2.18, -1.95, -17.42, -17.34, zf + 0.03, zf + 0.07)
    mg.box(obj, "door_frame", -u_w + 0.02, -u_w + 0.05, -16.45, -15.45, zf + 1.18, zf + 1.78)
    mg.quad_uv(obj, "tex_bsl2", (-u_w + 0.062, -16.42, zf + 1.21), (-u_w + 0.062, -15.48, zf + 1.21),
               (-u_w + 0.062, -15.48, zf + 1.75), (-u_w + 0.062, -16.42, zf + 1.75))
    mg.box(obj, "stainless", -3.95, -3.50, -16.80, -13.80, zf + 0.42, zf + 0.47)
    for by in (-16.65, -15.30, -13.95):
        for bx in (-3.90, -3.55):
            mg.pipe(obj, "stainless", (bx, by, zf + 0.004), (bx, by, zf + 0.42), 0.020, segs=8)
    add_stainless_sink(mg, obj, -2.55, -12.98, zf, wall_dir="+V")
    mg.box(obj, "door_frame", -3.00, -2.10, -12.75, -12.71, zf + 1.28, zf + 2.02)
    mg.box(obj, "mirror", -2.96, -2.14, -12.768, -12.754, zf + 1.32, zf + 1.98)
    mg.box(obj, "hdpe_white", -5.85, -4.60, -12.88, -12.71, zf + 1.25, zf + 1.72)
    mg.box(obj, "porcelain", -6.02, -4.85, -14.20, -12.80, zf + 0.006, zf + 0.12)
    mg.box(obj, "tile_bath", -6.02, -5.96, -14.20, -12.80, zf + 0.126, zf + 2.22)
    mg.box(obj, "tile_bath", -5.95, -4.85, -14.22, -14.16, zf + 0.126, zf + 2.22)
    mg.pipe(obj, "chrome", (-4.88, -14.16, zf + 2.08), (-4.88, -12.76, zf + 2.08), 0.016, segs=8)
    for fi in range(5):
        fy = -14.10 + fi * 0.11
        mg.oval_cyl(obj, "hdpe_white", -4.88, fy, zf + 0.18, zf + 2.05, 0.032, 0.048, segs=10)
    mg.cyl(obj, "chrome", -5.95, -13.50, zf + 1.12, zf + 1.24, 0.036, segs=10)
    mg.pipe(obj, "chrome", (-5.94, -13.50, zf + 2.02), (-5.65, -13.50, zf + 1.98), 0.014, segs=8)
    mg.cyl(obj, "chrome", -5.62, -13.50, zf + 1.90, zf + 1.97, 0.068, segs=12, r_top=0.024)
    mg.box(obj, "led_white", -4.60, -2.60, -15.60, -15.10, zc - 0.035, zc - 0.004)

    # East OEP Designated Shelter-in-Place Staff Restroom & Entry Vestibule
    add_partition(mg, obj, "v", -15.95, 1.545, u_w - 0.001, zf, zc, [(3.2, 1, True, False, False)], wall_mat="wall_cmu", cove_sides=(1,))
    mg.box(obj, "wall_cmu", 2.80, u_w - 0.04, -v_n - 0.04, -v_n + 0.02, zf + 0.012, zc)
    mg.box(obj, "wall_cmu", 1.56, 2.79, -v_n + 0.01, -v_n + 0.04, zf + 1.46, zc)
    mg.box(obj, "door_frame", 3.95, 4.95, -15.86, -15.82, zf + 1.38, zf + 1.98)
    mg.quad_uv(obj, "tex_shelter", (3.98, -15.805, zf + 1.41), (4.92, -15.805, zf + 1.41),
               (4.92, -15.805, zf + 1.95), (3.98, -15.805, zf + 1.95))
    mg.box(obj, "tile_floor", 1.64, u_w - 0.04, -v_n + 0.12, -16.06, zf + 0.008, zf + 0.020)
    mg.box(obj, "tile_bath", 1.56, 1.62, -v_n + 0.12, -16.06, zf + 0.026, zf + 1.45)
    mg.box(obj, "tile_bath", 1.64, u_w - 0.04, -v_n + 0.05, -v_n + 0.11, zf + 0.026, zf + 1.45)
    add_sculpted_toilet(mg, obj, 2.35, -17.62, zf + 0.022, face_dir="+V")
    mg.pipe(obj, "chrome", (1.69, -17.90, zf + 0.86), (1.69, -16.92, zf + 0.86), 0.024, segs=12)
    mg.pipe(obj, "chrome", (1.88, -17.96, zf + 0.86), (2.82, -17.96, zf + 0.86), 0.024, segs=12)
    mg.box(obj, "stainless", 1.64, 1.78, -17.30, -17.05, zf + 0.56, zf + 0.72)
    add_stainless_sink(mg, obj, 4.55, -17.74, zf + 0.022, wall_dir="-V")
    mg.box(obj, "door_frame", 4.05, 5.05, -18.02, -17.98, zf + 1.24, zf + 2.02)
    mg.box(obj, "mirror", 4.10, 5.00, -17.972, -17.958, zf + 1.28, zf + 1.98)
    mg.box(obj, "led_warm", 4.18, 4.92, -17.96, -17.88, zf + 2.06, zf + 2.13)
    mg.box(obj, "stainless", 5.20, 5.56, -18.02, -17.88, zf + 1.18, zf + 1.62)
    mg.box(obj, "stainless", 5.22, 5.58, -17.98, -17.62, zf + 0.024, zf + 0.58)
    mg.box(obj, "safety_red", 3.25, 3.68, -18.02, -17.88, zf + 1.26, zf + 1.64)
    mg.box(obj, "porcelain", 3.43, 3.50, -17.872, -17.862, zf + 1.34, zf + 1.56)
    mg.box(obj, "porcelain", 3.35, 3.42, -17.872, -17.862, zf + 1.42, zf + 1.48)
    mg.box(obj, "porcelain", 3.51, 3.58, -17.872, -17.862, zf + 1.42, zf + 1.48)
    mg.box(obj, "chrome", 3.65, 3.69, -17.98, -17.90, zf + 1.42, zf + 1.48)
    mg.box(obj, "led_white", 2.90, 4.50, -17.25, -16.85, zc - 0.035, zc - 0.004)
    mg.box(obj, "led_white", 2.90, 4.50, -14.50, -14.10, zc - 0.035, zc - 0.004)

    # 3. SUITE ISO 101 (SW) — POULTRY NEGATIVE-PRESSURE ISOLATOR ROOM
    mg.box(obj, "epoxy_pen", -6.02, -1.42, -12.44, -6.36, zf + 0.004, zf + 0.014)
    for iv in (-11.2, -9.4, -7.6):
        mg.box(obj, "stainless", -5.75, -4.45, iv - 0.68, iv + 0.68, zf + 0.78, zf + 0.85)
        for lx in (-5.68, -4.52):
            for ly in (iv - 0.62, iv + 0.62):
                mg.pipe(obj, "stainless", (lx, ly, zf + 0.016), (lx, ly, zf + 0.78), 0.020, segs=8)
        mg.box(obj, "stainless", -5.75, -5.68, iv - 0.66, iv + 0.66, zf + 0.858, zf + 1.812)
        mg.box(obj, "stainless", -5.67, -4.45, iv - 0.66, iv - 0.60, zf + 0.858, zf + 1.812)
        mg.box(obj, "stainless", -5.67, -4.45, iv + 0.60, iv + 0.66, zf + 0.858, zf + 1.812)
        mg.box(obj, "stainless", -5.75, -4.45, iv - 0.66, iv + 0.66, zf + 1.820, zf + 1.90)
        mg.box(obj, "bedding", -5.64, -4.52, iv - 0.56, iv + 0.56, zf + 0.858, zf + 0.92)
        mg.cyl(obj, "safety_red", -5.15, iv - 0.22, zf + 0.926, zf + 1.16, 0.11, segs=12, r_top=0.05)
        mg.box(obj, "stainless", -5.48, -4.85, iv + 0.14, iv + 0.44, zf + 0.926, zf + 1.04)
        mg.quad_glass_outward(obj, "glass_clear", (-4.46, iv - 0.59, zf + 0.86), (-4.46, iv + 0.59, zf + 0.86),
                              (-4.46, iv + 0.59, zf + 1.81), (-4.46, iv - 0.59, zf + 1.81))
        for gv in (iv - 0.28, iv + 0.28):
            for gi in range(8):
                a0 = 2.0 * math.pi * gi / 8.0
                a1 = 2.0 * math.pi * (gi + 1) / 8.0
                mg.pipe(obj, "bronze_dark", (-4.42, gv + 0.095 * math.cos(a0), zf + 1.24 + 0.095 * math.sin(a0)),
                        (-4.42, gv + 0.095 * math.cos(a1), zf + 1.24 + 0.095 * math.sin(a1)), 0.016, segs=6)
            mg.pipe(obj, "chair_charcoal", (-4.48, gv, zf + 1.22), (-4.78, gv, zf + 1.08), 0.068, 0.036, segs=10)
        mg.cyl(obj, "galvanized", -5.10, iv, zf + 1.908, zc - 0.01, 0.075, segs=12)
    add_trench_grate(mg, obj, -3.45, -3.15, -11.80, -7.00, zf + 0.014)
    add_stainless_sink(mg, obj, -2.55, -6.62, zf + 0.014, wall_dir="+V")
    mg.box(obj, "safety_red", -2.10, -1.62, -7.10, -6.58, zf + 0.016, zf + 0.64)
    mg.box(obj, "stainless", -2.12, -1.60, -7.12, -6.56, zf + 0.648, zf + 0.69)
    mg.box(obj, "door_frame", -4.15, -3.25, -6.36, -6.32, zf + 1.38, zf + 1.98)
    mg.quad_uv(obj, "tex_bsl2", (-4.12, -6.375, zf + 1.41), (-3.28, -6.375, zf + 1.41),
               (-3.28, -6.375, zf + 1.95), (-4.12, -6.375, zf + 1.95))
    mg.box(obj, "stainless", -3.20, -2.00, -12.30, -11.55, zf + 0.82, zf + 0.87)
    for lx in (-3.14, -2.06):
        for ly in (-12.24, -11.61):
            mg.pipe(obj, "stainless", (lx, ly, zf + 0.016), (lx, ly, zf + 0.82), 0.018, segs=8)
    mg.box(obj, "locker_blue", -3.05, -2.55, -12.18, -11.72, zf + 0.878, zf + 1.06)
    mg.box(obj, "led_white", -4.40, -3.00, -9.85, -8.95, zc - 0.035, zc - 0.004)

    # 4. SUITE ISO 102 (W-Mid, u = -6.08 .. -1.35, v = -6.1 .. +0.1) — RODENT IVC RACKS & CLASS II BIOSAFETY CABINET
    # 2 Multi-Tier Individually Ventilated Cage (IVC) Rack Towers along West wall (v = -5.4..-3.2 & -2.6..-0.4)
    for rv in (-4.45, -1.75):
        for lx in (-5.75, -5.05):
            for ly in (rv - 0.90, rv + 0.90):
                mg.pipe(obj, "stainless", (lx, ly, zf + 0.01), (lx, ly, zf + 1.96), 0.022, segs=8)
        for ti in range(5):
            tz = zf + 0.24 + ti * 0.36
            mg.box(obj, "stainless", -5.76, -5.04, rv - 0.92, rv + 0.92, tz, tz + 0.025)
            # 4 clear polycarbonate micro-isolator rodent cages per shelf w/ bedding & blue water bottles!
            for ci in range(4):
                cy = rv - 0.68 + ci * 0.45
                mg.box(obj, "bedding", -5.66, -5.14, cy - 0.16, cy + 0.16, tz + 0.028, tz + 0.075)
                mg.box(obj, "hdpe_white", -5.68, -5.12, cy - 0.17, cy + 0.17, tz + 0.19, tz + 0.23)
                mg.cyl(obj, "hose_blue", -5.18, cy, tz + 0.09, tz + 0.20, 0.035, segs=10)
        mg.cyl(obj, "galvanized", -5.40, rv, zf + 1.965, zc - 0.01, 0.085, segs=12)
    # Class II Biosafety Cabinet (BSC) Hollow Work Chamber Hood along South partition (v = -6.05..-5.25, u = -3.85..-2.05)!
    mg.box(obj, "stainless", -3.85, -2.05, -6.05, -5.25, zf + 0.80, zf + 0.88)      # lower work deck
    mg.box(obj, "hdpe_white", -3.85, -2.05, -6.05, -5.95, zf + 0.888, zf + 1.75)    # rear interior panel
    mg.box(obj, "hdpe_white", -3.85, -3.76, -5.94, -5.25, zf + 0.888, zf + 1.75)    # left cheek
    mg.box(obj, "hdpe_white", -2.14, -2.05, -5.94, -5.25, zf + 0.888, zf + 1.75)    # right cheek
    mg.box(obj, "hdpe_white", -3.85, -2.05, -6.05, -5.25, zf + 1.758, zf + 2.18)    # upper HEPA plenum hood
    mg.box(obj, "led_white", -3.65, -2.25, -5.85, -5.45, zf + 1.718, zf + 1.750)    # work-chamber light
    mg.box(obj, "hdpe_white", -3.55, -3.30, -5.82, -5.58, zf + 0.888, zf + 0.94)
    mg.pipe(obj, "bronze_dark", (-3.42, -5.74, zf + 0.94), (-3.42, -5.66, zf + 1.24), 0.022, 0.018, segs=8)
    mg.pipe(obj, "chrome", (-3.42, -5.66, zf + 1.20), (-3.42, -5.54, zf + 1.28), 0.014, segs=8)
    mg.box(obj, "safety_red", -2.55, -2.28, -5.86, -5.60, zf + 0.888, zf + 1.16)
    mg.box(obj, "locker_blue", -3.10, -2.72, -5.80, -5.52, zf + 0.888, zf + 1.02)
    mg.box(obj, "chrome", -3.72, -2.18, -5.24, -5.21, zf + 1.11, zf + 1.135)
    mg.box(obj, "door_frame", -3.25, -2.65, -5.245, -5.235, zf + 1.88, zf + 2.06)
    mg.quad_glass_outward(obj, "glass_clear", (-3.74, -5.23, zf + 1.14), (-2.16, -5.23, zf + 1.14),
                          (-2.16, -5.28, zf + 1.74), (-3.74, -5.28, zf + 1.74))
    for lx in (-3.80, -2.10):
        for ly in (-5.98, -5.32):
            mg.pipe(obj, "door_frame", (lx, ly, zf + 0.004), (lx, ly, zf + 0.80), 0.024, segs=8)
    add_swivel_chair(mg, obj, -2.95, -4.65, zf, ang_deg=180.0)
    add_stainless_sink(mg, obj, -2.65, -0.18, zf, wall_dir="+V")
    mg.box(obj, "led_white", -4.40, -2.80, -3.45, -2.55, zc - 0.035, zc - 0.004)

    # 5. SUITE ISO 103 (W-North) — SWINE ISOLATION & WASHDOWN PENS
    mg.box(obj, "epoxy_pen", -6.02, -1.42, 0.36, 6.44, zf + 0.004, zf + 0.014)
    for pv0, pv1 in [(0.55, 3.05), (3.75, 6.25)]:
        mg.box(obj, "concrete_deck", -5.88, -3.38, pv0, pv1, zf + 0.018, zf + 0.115)
        for si in range(11):
            sv_bar = pv0 + 0.10 + si * ((pv1 - pv0 - 0.20) / 10.0)
            mg.box(obj, "galvanized", -5.86, -3.40, sv_bar - 0.045, sv_bar + 0.045, zf + 0.122, zf + 0.145)
        for px, py in [(-5.88, pv0), (-3.38, pv0), (-5.88, pv1), (-3.38, pv1), (-4.63, pv0), (-4.63, pv1), (-3.38, 0.5 * (pv0 + pv1))]:
            mg.pipe(obj, "galvanized", (px, py, zf + 0.148), (px, py, zf + 1.32), 0.028, segs=8)
        for rz in (0.38, 0.66, 0.94, 1.24):
            mg.pipe(obj, "galvanized", (-5.88, pv0, zf + rz), (-3.38, pv0, zf + rz), 0.020, segs=8)
            mg.pipe(obj, "galvanized", (-5.88, pv1, zf + rz), (-3.38, pv1, zf + rz), 0.020, segs=8)
            mg.pipe(obj, "galvanized", (-3.38, pv0, zf + rz), (-3.38, pv1, zf + rz), 0.020, segs=8)
        mg.box(obj, "stainless", -5.82, -5.25, pv0 + 0.25, pv0 + 0.95, zf + 0.148, zf + 0.34)
        mg.box(obj, "stainless", -5.82, -5.42, pv0 + 0.28, pv0 + 0.92, zf + 0.348, zf + 0.96)
        mg.box(obj, "door_frame", -5.84, -5.38, pv0 + 0.26, pv0 + 0.94, zf + 0.968, zf + 1.00)
        # Swine pen nipple waterer riser cleanly anchored into West wall w/ chrome escutcheon flange, clamp & brass tip!
        wv = pv1 - 0.55
        mg.pipe(obj, "chrome", (-5.88, wv, zf + 0.46), (-5.88, wv, zf + 1.44), 0.016, segs=8)
        mg.pipe(obj, "chrome", (-6.078, wv, zf + 1.44), (-5.88, wv, zf + 1.44), 0.016, segs=8)
        mg.pipe(obj, "chrome", (-6.082, wv, zf + 1.44), (-6.058, wv, zf + 1.44), 0.042, segs=12)
        mg.pipe(obj, "pipe_red", (-5.96, wv, zf + 1.44), (-5.96, wv, zf + 1.52), 0.010, segs=6)
        mg.box(obj, "stainless", -6.078, -5.86, wv - 0.025, wv + 0.025, zf + 0.86, zf + 0.90)
        mg.pipe(obj, "copper", (-5.88, wv, zf + 0.54), (-5.73, wv, zf + 0.49), 0.014, 0.010, segs=8)
        pvm = 0.5 * (pv0 + pv1)
        mg.pipe(obj, "chrome", (-4.65, pvm, zf + 2.18), (-4.65, pvm, zc - 0.01), 0.012, segs=8)
        mg.oval_cyl(obj, "stainless", -4.65, pvm, zf + 1.98, zf + 2.17, 0.24, 0.24, segs=14, ru_top=0.07, rv_top=0.07)
        mg.cyl(obj, "led_warm", -4.65, pvm, zf + 1.95, zf + 1.975, 0.14, segs=12)
    add_trench_grate(mg, obj, -2.90, -2.55, 0.80, 6.00, zf + 0.014)
    add_washdown_hose_station(mg, obj, -4.55, 6.525, zf, wall_dir="+V", zc=zc)
    add_stainless_sink(mg, obj, -2.40, 0.64, zf + 0.014, wall_dir="-V")
    mg.box(obj, "led_white", -4.40, -2.80, 2.95, 3.85, zc - 0.035, zc - 0.004)

    # 6. SUITE ISO 104 (E-South) — VETERINARY PREP, EXAM & DIAGNOSTIC LAB
    mg.box(obj, "stainless", 2.95, 4.45, -10.05, -9.05, zf + 0.86, zf + 0.92)
    mg.box(obj, "chrome", 3.12, 3.68, -9.86, -9.42, zf + 0.928, zf + 0.955)
    mg.pipe(obj, "stainless", (3.20, -9.74, zf + 0.962), (3.56, -9.74, zf + 0.962), 0.008, segs=6)
    mg.pipe(obj, "stainless", (3.20, -9.62, zf + 0.962), (3.52, -9.58, zf + 0.962), 0.008, segs=6)
    mg.cyl(obj, "locker_blue", 4.10, -9.35, zf + 0.928, zf + 1.12, 0.055, segs=10)
    mg.cyl(obj, "stainless", 3.70, -9.55, zf + 0.052, zf + 0.854, 0.14, segs=16)
    mg.cyl(obj, "stainless", 3.70, -9.55, zf + 0.008, zf + 0.045, 0.36, segs=18)
    mg.cyl(obj, "chrome", 3.70, -9.55, zf + 2.52, zc - 0.01, 0.035, segs=12)
    mg.oval_cyl(obj, "hdpe_white", 3.70, -9.55, zf + 2.30, zf + 2.51, 0.34, 0.34, segs=18, ru_top=0.14, rv_top=0.14)
    mg.cyl(obj, "led_exam", 3.70, -9.55, zf + 2.27, zf + 2.295, 0.28, segs=16)
    mg.box(obj, "door_frame", 1.88, 5.92, -12.42, -11.84, zf + 0.004, zf + 0.105)
    mg.box(obj, "locker_blue", 1.85, 5.95, -12.42, -11.77, zf + 0.112, zf + 0.86)
    for bi in range(5):
        bu0 = 1.90 + bi * 0.80
        mg.box(obj, "door_steel", bu0, bu0 + 0.74, -11.762, -11.740, zf + 0.14, zf + 0.64)
        mg.box(obj, "door_steel", bu0, bu0 + 0.74, -11.762, -11.740, zf + 0.67, zf + 0.83)
        mg.box(obj, "chrome", bu0 + 0.30, bu0 + 0.44, -11.732, -11.712, zf + 0.74, zf + 0.765)
        mg.box(obj, "chrome", bu0 + 0.62, bu0 + 0.66, -11.732, -11.712, zf + 0.44, zf + 0.58)
    mg.box(obj, "lab_black", 1.82, 5.98, -12.44, -11.70, zf + 0.866, zf + 0.912)
    for cu0, cu1 in [(1.95, 3.15), (3.30, 4.50), (4.65, 5.85)]:
        mg.box(obj, "locker_blue", cu0, cu1, -12.42, -12.02, zf + 1.56, zf + 2.38)
        mg.box(obj, "door_steel", cu0 + 0.04, 0.5 * (cu0 + cu1) - 0.02, -12.012, -11.992, zf + 1.60, zf + 2.34)
        mg.box(obj, "door_steel", 0.5 * (cu0 + cu1) + 0.02, cu1 - 0.04, -12.012, -11.992, zf + 1.60, zf + 2.34)
        mg.box(obj, "chrome", 0.5 * (cu0 + cu1) - 0.07, 0.5 * (cu0 + cu1) - 0.04, -11.986, -11.968, zf + 1.68, zf + 1.82)
        mg.box(obj, "chrome", 0.5 * (cu0 + cu1) + 0.04, 0.5 * (cu0 + cu1) + 0.07, -11.986, -11.968, zf + 1.68, zf + 1.82)
    mg.box(obj, "door_frame", 5.40, 5.98, -11.65, -7.80, zf + 0.004, zf + 0.105)
    mg.box(obj, "locker_blue", 5.34, 5.98, -11.65, -7.80, zf + 0.112, zf + 0.86)
    for bi in range(4):
        bv0 = -11.55 + bi * 0.92
        mg.box(obj, "door_steel", 5.308, 5.332, bv0, bv0 + 0.84, zf + 0.14, zf + 0.64)
        mg.box(obj, "door_steel", 5.308, 5.332, bv0, bv0 + 0.84, zf + 0.67, zf + 0.83)
        mg.box(obj, "chrome", 5.285, 5.302, bv0 + 0.34, bv0 + 0.50, zf + 0.74, zf + 0.765)
    mg.box(obj, "lab_black", 5.26, 6.00, -11.68, -7.76, zf + 0.866, zf + 0.912)
    mg.box(obj, "hdpe_white", 2.55, 2.85, -12.18, -11.90, zf + 0.916, zf + 0.98)
    mg.box(obj, "bronze_dark", 2.60, 2.80, -12.06, -11.90, zf + 1.04, zf + 1.07)
    mg.pipe(obj, "bronze_dark", (2.70, -12.10, zf + 0.98), (2.70, -12.00, zf + 1.30), 0.026, 0.020, segs=10)
    mg.pipe(obj, "chrome", (2.66, -12.00, zf + 1.26), (2.66, -11.85, zf + 1.35), 0.015, segs=8)
    mg.pipe(obj, "chrome", (2.74, -12.00, zf + 1.26), (2.74, -11.85, zf + 1.35), 0.015, segs=8)
    mg.oval_cyl(obj, "hdpe_white", 3.65, -12.05, zf + 0.918, zf + 1.15, 0.22, 0.20, segs=16, ru_top=0.20, rv_top=0.18)
    mg.oval_cyl(obj, "door_steel", 3.65, -12.05, zf + 1.156, zf + 1.20, 0.19, 0.17, segs=16)
    mg.box(obj, "bronze_dark", 3.55, 3.75, -11.86, -11.84, zf + 0.96, zf + 1.08)
    for ru, rmat in [(4.45, "safety_red"), (4.62, "locker_blue"), (4.79, "pipe_green")]:
        mg.cyl(obj, rmat, ru, -12.10, zf + 0.918, zf + 1.12, 0.045, segs=10)
    mg.box(obj, "stainless", 4.95, 5.95, -7.25, -6.36, zf + 0.004, zf + 2.02)
    mg.box(obj, "chrome", 4.90, 4.94, -7.15, -7.11, zf + 0.92, zf + 1.62)
    mg.box(obj, "bronze_dark", 2.05, 4.55, -6.36, -6.32, zf + 1.14, zf + 2.26)
    mg.quad_uv(obj, "tex_wb", (2.09, -6.375, zf + 1.18), (4.51, -6.375, zf + 1.18),
               (4.51, -6.375, zf + 2.22), (2.09, -6.375, zf + 2.22))
    add_stainless_sink(mg, obj, 5.64, -8.50, zf, wall_dir="+U")
    add_swivel_chair(mg, obj, 3.15, -11.15, zf, ang_deg=180.0)
    mg.box(obj, "led_white", 2.80, 4.60, -9.85, -8.95, zc - 0.035, zc - 0.004)

    # 7. SUITE ISO 105 (E-Mid) — SMALL RUMINANT (SHEEP/GOAT) ISOLATION PENS
    mg.box(obj, "epoxy_pen", 1.42, 6.02, -6.04, 0.04, zf + 0.004, zf + 0.014)
    for pv0, pv1 in [(-5.85, -3.35), (-2.65, -0.15)]:
        mg.box(obj, "bedding", 3.45, 5.88, pv0 + 0.06, pv1 - 0.06, zf + 0.016, zf + 0.065)
        for px, py in [(3.38, pv0), (5.92, pv0), (3.38, pv1), (5.92, pv1), (4.65, pv0), (4.65, pv1), (3.38, 0.5 * (pv0 + pv1))]:
            mg.pipe(obj, "galvanized", (px, py, zf + 0.016), (px, py, zf + 1.42), 0.028, segs=8)
        for rz in (0.36, 0.68, 1.00, 1.34):
            mg.pipe(obj, "galvanized", (3.38, pv0, zf + rz), (5.92, pv0, zf + rz), 0.020, segs=8)
            mg.pipe(obj, "galvanized", (3.38, pv1, zf + rz), (5.92, pv1, zf + rz), 0.020, segs=8)
            mg.pipe(obj, "galvanized", (3.38, pv0, zf + rz), (3.38, pv1, zf + rz), 0.020, segs=8)
        mg.cushion_box(obj, "hay_gold", 5.46, 5.88, pv0 + 0.52, pv0 + 1.38, zf + 0.90, zf + 1.32, bevel=0.06)
        for hi in range(6):
            hy = pv0 + 0.50 + hi * 0.18
            mg.pipe(obj, "galvanized", (5.42, hy, zf + 0.84), (5.36, hy, zf + 1.38), 0.014, segs=6)
        mg.pipe(obj, "galvanized", (5.42, pv0 + 0.48, zf + 0.84), (5.42, pv0 + 1.42, zf + 0.84), 0.016, segs=6)
        mg.pipe(obj, "galvanized", (5.36, pv0 + 0.48, zf + 1.38), (5.36, pv0 + 1.42, zf + 1.38), 0.016, segs=6)
        mg.pipe(obj, "galvanized", (5.42, pv0 + 0.48, zf + 0.84), (5.88, pv0 + 0.48, zf + 0.84), 0.016, segs=6)
        mg.pipe(obj, "galvanized", (5.42, pv0 + 1.42, zf + 0.84), (5.88, pv0 + 1.42, zf + 0.84), 0.016, segs=6)
        mg.box(obj, "stainless", 5.42, 5.88, pv1 - 0.95, pv1 - 0.30, zf + 0.36, zf + 0.62)
        for ty in (pv1 - 0.88, pv1 - 0.37):
            mg.pipe(obj, "galvanized", (5.52, ty, zf + 0.068), (5.52, ty, zf + 0.355), 0.018, segs=8)
        # Ruminant pen waterer supply pipe cleanly anchored into East wall w/ chrome escutcheon flange & shutoff valve!
        wv = pv1 - 0.62
        mg.pipe(obj, "chrome", (5.84, wv, zf + 0.63), (5.84, wv, zf + 1.44), 0.016, segs=8)
        mg.pipe(obj, "chrome", (5.84, wv, zf + 1.44), (6.078, wv, zf + 1.44), 0.016, segs=8)
        mg.pipe(obj, "chrome", (6.058, wv, zf + 1.44), (6.082, wv, zf + 1.44), 0.042, segs=12)
        mg.pipe(obj, "pipe_red", (5.94, wv, zf + 1.44), (5.94, wv, zf + 1.52), 0.010, segs=6)
        mg.box(obj, "stainless", 5.82, 6.078, wv - 0.025, wv + 0.025, zf + 0.98, zf + 1.02)
    add_trench_grate(mg, obj, 2.55, 2.90, -5.60, -0.40, zf + 0.014)
    add_washdown_hose_station(mg, obj, 4.10, 0.125, zf, wall_dir="+V", zc=zc)
    add_stainless_sink(mg, obj, 2.35, -0.22, zf + 0.014, wall_dir="+V")
    mg.box(obj, "led_white", 2.80, 4.40, -3.45, -2.55, zc - 0.035, zc - 0.004)

    # 8. SUITE ISO 106 (E-North) — STERILIZATION, AUTOCLAVE & CAGE-WASH ROOM
    mg.box(obj, "epoxy_pen", 1.42, 6.02, 0.36, 6.44, zf + 0.004, zf + 0.014)
    mg.box(obj, "stainless", 4.35, 5.95, 1.15, 3.15, zf + 0.016, zf + 2.18)
    mg.box(obj, "bronze_dark", 4.29, 4.345, 1.36, 2.54, zf + 0.66, zf + 1.90)
    mg.box(obj, "stainless", 4.22, 4.285, 1.44, 2.46, zf + 0.74, zf + 1.82)
    mg.pipe(obj, "chrome", (4.10, 1.95, zf + 1.28), (4.215, 1.95, zf + 1.28), 0.032, segs=12)
    for si in range(6):
        sa = si * math.pi / 3.0
        sa2 = (si + 1) * math.pi / 3.0
        mg.pipe(obj, "chrome", (4.10, 1.95, zf + 1.28), (4.10, 1.95 + 0.24 * math.cos(sa), zf + 1.28 + 0.24 * math.sin(sa)), 0.012, segs=6)
        mg.pipe(obj, "bronze_dark", (4.10, 1.95 + 0.24 * math.cos(sa), zf + 1.28 + 0.24 * math.sin(sa)),
                (4.10, 1.95 + 0.24 * math.cos(sa2), zf + 1.28 + 0.24 * math.sin(sa2)), 0.016, segs=6)
    mg.quad_uv(obj, "tex_auto", (4.335, 3.08, zf + 1.34), (4.335, 2.58, zf + 1.34),
               (4.335, 2.58, zf + 1.84), (4.335, 3.08, zf + 1.84))
    mg.pipe(obj, "copper", (4.85, 1.75, zf + 2.19), (4.85, 1.75, zc - 0.01), 0.028, segs=10)
    mg.pipe(obj, "pipe_red", (5.25, 2.45, zf + 2.19), (5.25, 2.45, zc - 0.01), 0.028, segs=10)
    # Twin horizontal-axis stainless-bezeled steam pressure/temperature dial gauges above autoclave door!
    for gv in (1.75, 2.15):
        mg.pipe(obj, "chrome", (4.32, gv, zf + 1.90), (4.32, gv, zf + 1.965), 0.014, segs=8)
        mg.pipe(obj, "bronze_dark", (4.348, gv, zf + 2.04), (4.296, gv, zf + 2.04), 0.078, segs=18)
        mg.pipe(obj, "chrome", (4.296, gv, zf + 2.04), (4.286, gv, zf + 2.04), 0.080, segs=18)
        mg.disc_uv(obj, "tex_gauge", (4.279, gv, zf + 2.04), (0.0, -1.0, 0.0), (0.0, 0.0, 1.0), 0.072, segs=18)
    mg.box(obj, "stainless", 4.25, 5.92, 4.00, 6.05, zf + 0.016, zf + 2.04)
    mg.box(obj, "door_frame", 4.20, 4.245, 4.35, 5.70, zf + 0.72, zf + 1.65)
    mg.cyl(obj, "galvanized", 5.08, 5.02, zf + 2.045, zc - 0.01, 0.16, segs=14)
    for si in range(3):
        sz = zf + 0.22 + si * 0.44
        mg.box(obj, "stainless", 2.65, 3.55, 3.70, 4.65, sz, sz + 0.026)
        if si < 2:
            mg.box(obj, "hdpe_white", 2.75, 3.45, 3.82, 4.18, sz + 0.032, sz + 0.24)
            mg.box(obj, "hdpe_white", 2.75, 3.45, 4.24, 4.56, sz + 0.032, sz + 0.24)
    # Rolling stainless cart posts: far-end capped at retaining rail, push-end connected w/ chrome push-handle crossbar + rubber grip!
    for lx in (2.68, 3.52):
        z_post_top = zf + 1.36 if lx < 3.0 else zf + 1.24
        for ly in (3.73, 4.62):
            mg.pipe(obj, "chrome", (lx, ly, zf + 0.08), (lx, ly, z_post_top), 0.016, segs=8)
            mg.cyl(obj, "bronze_dark", lx, ly, zf + 0.018, zf + 0.075, 0.032, segs=10)
            mg.cyl(obj, "bronze_dark", lx, ly, z_post_top + 0.002, z_post_top + 0.016, 0.018, segs=8)
    # Push-handle crossbar at push end (lx = 2.68) cleanly split around ergonomic black grip sleeve (0 SAT!)
    mg.pipe(obj, "chrome", (2.68, 3.73, zf + 1.355), (2.68, 3.91, zf + 1.355), 0.017, segs=10)
    mg.pipe(obj, "bronze_dark", (2.68, 3.915, zf + 1.355), (2.68, 4.435, zf + 1.355), 0.022, segs=10)
    mg.pipe(obj, "chrome", (2.68, 4.44, zf + 1.355), (2.68, 4.62, zf + 1.355), 0.017, segs=10)
    # Top-shelf perimeter retaining guard rails connecting all 4 corner posts cleanly
    mg.pipe(obj, "chrome", (3.52, 3.73, zf + 1.22), (3.52, 4.62, zf + 1.22), 0.013, segs=8)
    mg.pipe(obj, "chrome", (2.68, 3.73, zf + 1.22), (3.52, 3.73, zf + 1.22), 0.013, segs=8)
    mg.pipe(obj, "chrome", (2.68, 4.62, zf + 1.22), (3.52, 4.62, zf + 1.22), 0.013, segs=8)
    add_stainless_sink(mg, obj, 2.45, 0.64, zf + 0.014, wall_dir="-V")
    mg.box(obj, "led_white", 2.80, 4.40, 2.95, 3.85, zc - 0.035, zc - 0.004)

    # 9. NORTH ZONE: Feed/Bedding Storage (W), Receiving Airlock (Center), Clinician BAS Office & Interstitial Stair (E)
    add_partition(mg, obj, "u", -1.45, 12.671, v_n - 0.002, zf, zc, [(15.2, 1, True, False, False)])
    add_partition(mg, obj, "u", 2.45, 12.671, v_n - 0.002, zf, zc, [(15.2, -1, True, True, False)])
    for rv in (8.2, 10.8, 14.4, 16.8):
        for lx in (-5.80, -4.65):
            for ly in (rv - 1.05, rv + 1.05):
                mg.pipe(obj, "galvanized", (lx, ly, zf + 0.004), (lx, ly, zf + 2.15), 0.028, segs=8)
        for sz in (0.14, 0.96, 1.78):
            mg.box(obj, "galvanized", -5.82, -4.63, rv - 1.08, rv + 1.08, zf + sz, zf + sz + 0.04)
        for bi in range(3):
            by = rv - 0.68 + bi * 0.68
            mg.cushion_box(obj, "feed_tan", -5.68, -4.80, by - 0.26, by + 0.26, zf + 0.185, zf + 0.56, bevel=0.05)
            mg.box(obj, "hdpe_white", -5.66, -4.82, by - 0.24, by + 0.24, zf + 1.005, zf + 1.54)
    mg.box(obj, "led_white", -4.40, -2.80, 9.20, 10.10, zc - 0.035, zc - 0.004)
    mg.box(obj, "led_white", -4.40, -2.80, 15.00, 15.90, zc - 0.035, zc - 0.004)

    # North Biosecurity Receiving Airlock
    mg.box(obj, "stainless", -0.65, 1.45, 14.20, 16.60, zf + 0.004, zf + 0.045)
    mg.box(obj, "safety_yellow", -0.72, 1.52, 14.13, 14.20, zf + 0.004, zf + 0.012)
    mg.box(obj, "safety_yellow", -0.72, 1.52, 16.60, 16.67, zf + 0.004, zf + 0.012)
    mg.pipe(obj, "stainless", (-0.82, 14.35, zf + 0.006), (-0.82, 14.35, zf + 1.38), 0.026, segs=10)
    # Angled digital platform weigh-scale indicator head facing (+U, +V) across scale w/ crisp packed '0.0 KG / TARE' LCD!
    sc_u, sc_v = -0.82, 14.35
    mg.box_rot(obj, "door_frame", sc_u, sc_v, zf + 1.385, zf + 1.655, -45.0, -0.205, 0.205, -0.065, 0.065)
    c45 = math.sqrt(0.5)
    def sc_pt(du, dv, dz):
        return (sc_u + du * c45 + dv * c45, sc_v - du * c45 + dv * c45, zf + dz)
    mg.quad_uv(obj, "tex_scale", sc_pt(0.184, 0.072, 1.405), sc_pt(-0.184, 0.072, 1.405),
               sc_pt(-0.184, 0.072, 1.635), sc_pt(0.184, 0.072, 1.635))
    mg.box(obj, "bench_oak", -1.28, -0.40, 12.88, 13.86, zf + 0.006, zf + 0.12)
    mg.cushion_box(obj, "feed_tan", -1.22, -0.46, 12.94, 13.38, zf + 0.128, zf + 0.42, bevel=0.05)
    mg.cushion_box(obj, "feed_tan", -1.22, -0.46, 13.42, 13.82, zf + 0.128, zf + 0.42, bevel=0.05)
    mg.cushion_box(obj, "feed_tan", -1.18, -0.50, 13.10, 13.68, zf + 0.428, zf + 0.72, bevel=0.05)
    mg.box(obj, "stainless", -1.36, -0.92, 16.02, 16.58, zf + 1.06, zf + 1.10)
    mg.box(obj, "bench_oak", -1.28, -1.00, 16.12, 16.46, zf + 1.108, zf + 1.125)
    add_washdown_hose_station(mg, obj, -1.375, 17.74, zf, wall_dir="-U", zc=zc)
    mg.box(obj, "door_frame", -1.36, -1.33, 16.10, 17.05, zf + 1.42, zf + 2.02)
    mg.quad_uv(obj, "tex_bsl2", (-1.322, 16.13, zf + 1.45), (-1.322, 17.02, zf + 1.45),
               (-1.322, 17.02, zf + 1.99), (-1.322, 16.13, zf + 1.99))
    add_stainless_sink(mg, obj, -1.12, 16.95, zf, wall_dir="-U")
    mg.box(obj, "led_white", -0.10, 0.90, 15.00, 15.80, zc - 0.035, zc - 0.004)

    # Clinician / Biosecurity Monitoring Office
    mg.box(obj, "bench_oak", 3.60, 5.85, 9.10, 9.85, zf + 0.72, zf + 0.765)
    mg.box(obj, "door_frame", 5.32, 5.80, 9.16, 9.80, zf + 0.006, zf + 0.714)
    for dz in (0.16, 0.38, 0.58):
        mg.box(obj, "chrome", 5.48, 5.64, 9.146, 9.156, zf + dz, zf + dz + 0.024)
    for lx in (3.68,):
        for ly in (9.18, 9.77):
            mg.pipe(obj, "bronze_dark", (lx, ly, zf + 0.004), (lx, ly, zf + 0.72), 0.020, segs=8)
    for mu in (4.22, 5.18):
        mg.box(obj, "bronze_dark", mu - 0.42, mu + 0.42, 9.60, 9.66, zf + 0.88, zf + 1.36)
        mg.quad_uv(obj, "tex_bas", (mu - 0.39, 9.588, zf + 0.91), (mu + 0.39, 9.588, zf + 0.91),
                   (mu + 0.39, 9.588, zf + 1.33), (mu - 0.39, 9.588, zf + 1.33))
        mg.cyl(obj, "chrome", mu, 9.64, zf + 0.768, zf + 0.88, 0.022, segs=8)
    mg.box(obj, "bronze_dark", 4.42, 4.90, 9.22, 9.38, zf + 0.772, zf + 0.794)
    mg.oval_cyl(obj, "bronze_dark", 5.05, 9.30, zf + 0.772, zf + 0.802, 0.038, 0.056, segs=10)
    mg.box(obj, "door_frame", 5.34, 5.62, 9.22, 9.42, zf + 0.772, zf + 0.84)
    mg.box(obj, "bronze_dark", 5.36, 5.43, 9.22, 9.42, zf + 0.845, zf + 0.88)
    mg.box(obj, "locker_blue", 3.72, 4.08, 9.20, 9.48, zf + 0.772, zf + 0.818)
    mg.box(obj, "safety_red", 3.74, 4.06, 9.22, 9.46, zf + 0.824, zf + 0.862)
    mg.cyl(obj, "porcelain", 5.70, 9.30, zf + 0.772, zf + 0.88, 0.042, segs=12)
    add_swivel_chair(mg, obj, 4.70, 8.55, zf, ang_deg=0.0)
    mg.box(obj, "locker_blue", 5.20, 5.92, 11.65, 12.35, zf + 0.004, zf + 1.32)
    for fz in (0.28, 0.60, 0.92, 1.20):
        mg.box(obj, "chrome", 5.182, 5.196, 11.92, 12.08, zf + fz, zf + fz + 0.028)
    mg.box(obj, "bronze_dark", 2.05, 4.55, 12.46, 12.50, zf + 1.14, zf + 2.26)
    mg.quad_uv(obj, "tex_wb", (2.09, 12.445, zf + 1.18), (4.51, 12.445, zf + 1.18),
               (4.51, 12.445, zf + 2.22), (2.09, 12.445, zf + 2.22))
    mg.box(obj, "led_white", 2.80, 4.60, 9.20, 10.10, zc - 0.035, zc - 0.004)

    # NE Mechanical Access Stairwell rising cleanly from 1F (Z=0.04) to 2F Interstitial (Z=3.54) (u=+3.75..+5.95, v=+13.0..+17.4)!
    obj_st = "VA2_Interstitial_Stair"
    n_st = 14
    va_st, vb_st = 13.30, 17.20
    # Monolithic smooth sloped steel stringer/soffit carriage
    mg.quad_3d(obj_st, "steel_beam", [
        (4.15, va_st, zf + 0.01), (5.55, va_st, zf + 0.01), (5.55, vb_st, Z_F2 - 0.16), (4.15, vb_st, Z_F2 - 0.16),
        (4.15, va_st, zf + 0.14), (5.55, va_st, zf + 0.14), (5.55, vb_st, Z_F2 - 0.02), (4.15, vb_st, Z_F2 - 0.02),
    ])
    for si in range(n_st):
        t0, t1 = si / n_st, (si + 1) / n_st
        sv0 = va_st + t0 * (vb_st - va_st)
        sv1 = va_st + t1 * (vb_st - va_st)
        sz0 = zf + t0 * (Z_F2 - zf)
        sz1 = zf + t1 * (Z_F2 - zf)
        mg.box(obj_st, "galvanized", 4.18, 5.52, sv0 + 0.008, sv1 - 0.008, sz0 + 0.08, sz1)
    # Bilateral safety-yellow tubular steel handrails anchored cleanly onto first & last tread posts
    for ru in (4.22, 5.48):
        p0_r = (ru, va_st + 0.14, zf + 1.08)
        p1_r = (ru, vb_st - 0.14, Z_F2 + 0.92)
        mg.pipe(obj_st, "safety_yellow", p0_r, p1_r, 0.022, segs=8)
        for bi in (0, 4, 9, 13):
            tm = (bi + 0.5) / n_st
            bv = va_st + tm * (vb_st - va_st)
            bz0 = zf + ((bi + 1) / n_st) * (Z_F2 - zf) + 0.006
            bz1 = zf + 1.08 + tm * (Z_F2 + 0.92 - (zf + 1.08))
            mg.pipe(obj_st, "safety_yellow", (ru, bv, bz0), (ru, bv, bz1), 0.018, segs=8)


# ---------------------------------------------------------------------------
# PART 3: LEVEL 2 WALKABLE MECHANICAL HVAC INTERSTITIAL SPACE (Z = 3.54..5.18 m)
# ---------------------------------------------------------------------------
def build_level2_interstitial(mg):
    zf = Z_F2
    obj = "VA2_Int_L2_Interstitial"

    # 1. Central Physical Galvanized Bar-Grating Mechanical Catwalk w/ Safety-Yellow Toe-Boards, End Rails & Pipe Handrails!
    # Lower dark shadow-pan sub-deck + galvanized side stringers + 5 longitudinal bearing bars + physical transverse grating bars!
    mg.box(obj, "louver_plenum", -0.775, 0.775, -16.80, 16.80, zf + 0.008, zf + 0.032)
    mg.box(obj, "galvanized", -0.820, -0.785, -16.80, 16.80, zf + 0.008, zf + 0.064)
    mg.box(obj, "galvanized", 0.785, 0.820, -16.80, 16.80, zf + 0.008, zf + 0.064)
    for lu in (-0.60, -0.30, 0.0, 0.30, 0.60):
        mg.box(obj, "galvanized", lu - 0.012, lu + 0.012, -16.78, 16.78, zf + 0.039, zf + 0.049)
    n_gbars = 224
    for gi in range(n_gbars + 1):
        gv = -16.72 + gi * (33.44 / n_gbars)
        mg.box(obj, "catwalk_grate", -0.775, 0.775, gv - 0.024, gv + 0.024, zf + 0.056, zf + 0.066)
    for su in (-0.80, 0.80):
        tx0, tx1 = (su - 0.02, su) if su < 0 else (su, su + 0.02)
        mg.box(obj, "safety_yellow", tx0, tx1, -16.75, 16.75, zf + 0.072, zf + 0.168)
    for su in (-0.78, 0.78):
        mg.pipe(obj, "safety_yellow", (su, -16.70, zf + 1.02), (su, 16.70, zf + 1.02), 0.020, segs=8)
        mg.pipe(obj, "safety_yellow", (su, -16.70, zf + 0.56), (su, 16.70, zf + 0.56), 0.016, segs=8)
        for pv in range(-16, 17, 4):
            mg.pipe(obj, "safety_yellow", (su, float(pv), zf + 0.072), (su, float(pv), zf + 1.03), 0.020, segs=8)
    # End-of-catwalk safety-yellow barrier rails & kickplates at North & South ends (v = ±16.70)
    for ev_cat in (-16.70, 16.70):
        mg.pipe(obj, "safety_yellow", (-0.78, ev_cat, zf + 1.02), (0.78, ev_cat, zf + 1.02), 0.020, segs=8)
        mg.pipe(obj, "safety_yellow", (-0.78, ev_cat, zf + 0.56), (0.78, ev_cat, zf + 0.56), 0.016, segs=8)
        mg.box(obj, "safety_yellow", -0.77, 0.77, ev_cat - 0.012, ev_cat + 0.012, zf + 0.072, zf + 0.168)
    mg.pipe(obj, "safety_yellow", (3.60, 12.95, zf + 1.02), (3.60, 17.45, zf + 1.02), 0.020, segs=8)
    mg.pipe(obj, "safety_yellow", (3.60, 12.95, zf + 1.02), (5.85, 12.95, zf + 1.02), 0.020, segs=8)
    for pu, pv in [(3.60, 12.95), (3.60, 15.20), (3.60, 17.45), (5.85, 12.95)]:
        mg.pipe(obj, "safety_yellow", (pu, pv, zf + 0.008), (pu, pv, zf + 1.03), 0.020, segs=8)

    # 1b. Interior Galvanized Mechanical Louver Plenum Baffles & Damper Hoods at North & South End Louver Bays (eliminates black void in int_12, strictly interior!)
    for sv in (-1, 1):
        # Backing baffle plate strictly inside louver opening (u = -1.58..1.58, z = 3.76..4.92, clearing exterior louver_plenum by >= 20 mm!)
        vb0, vb1 = (V_ALC - 0.250, V_ALC - 0.232) if sv > 0 else (-V_ALC + 0.232, -V_ALC + 0.250)
        mg.box(obj, "galvanized", -1.58, 1.58, vb0, vb1, 3.76, 4.92)
        # Galvanized sheet-metal interior damper plenum collar frame projecting into L2 (strictly inward of VA2_Int_Liner at ±18.1465!)
        vc0, vc1 = (17.90, 18.132) if sv > 0 else (-18.132, -17.90)
        mg.box(obj, "galvanized", -1.68, 1.68, vc0, vc1, 3.68, 3.75)
        mg.box(obj, "galvanized", -1.68, 1.68, vc0, vc1, 4.93, 5.00)
        mg.box(obj, "galvanized", -1.68, -1.60, vc0, vc1, 3.758, 4.922)
        mg.box(obj, "galvanized", 1.60, 1.68, vc0, vc1, 3.758, 4.922)
        # 7 bright horizontal galvanized acoustic damper blades + vertical actuator bar inside plenum hood
        for bi in range(7):
            zb_d = 3.86 + bi * 0.165
            mg.box(obj, "stainless", -1.58, 1.58, vc0 + 0.03, vc1 - 0.03, zb_d - 0.016, zb_d + 0.016)
        v_bar = vc0 + 0.016 if sv > 0 else vc1 - 0.016
        mg.pipe(obj, "chrome", (0.0, v_bar, 3.78), (0.0, v_bar, 4.90), 0.014, segs=8)
        mg.pipe(obj, "chrome", (-0.82, v_bar, 3.78), (-0.82, v_bar, 4.90), 0.012, segs=8)
        mg.pipe(obj, "chrome", (0.82, v_bar, 3.78), (0.82, v_bar, 4.90), 0.012, segs=8)

    # 2. Twin Large Air Handling Units (AHU-1 Supply @ South-West, AHU-2 Exhaust @ North-West)
    for av, lbl in [(-11.8, "AHU1"), (9.2, "AHU2")]:
        mg.box(obj, "steel_beam", -5.35, -1.65, av - 2.20, av + 2.20, zf + 0.008, zf + 0.14)
        mg.box(obj, "ahu_blue", -5.25, -1.75, av - 2.10, av + 2.10, zf + 0.148, zf + 1.38)
        for pv_p in (av - 1.25, av + 0.15, av + 1.35):
            mg.box(obj, "door_frame", -1.74, -1.70, pv_p - 0.42, pv_p + 0.42, zf + 0.24, zf + 1.18)
            mg.box(obj, "chrome", -1.69, -1.66, pv_p + 0.28, pv_p + 0.34, zf + 0.68, zf + 0.82)
        mg.quad_uv(obj, "tex_hepa", (-1.685, av - 0.65, zf + 0.66), (-1.685, av + 0.65, zf + 0.66),
                   (-1.685, av + 0.65, zf + 1.22), (-1.685, av - 0.65, zf + 1.22))

    # 3. Bag-In / Bag-Out (BIBO) Stainless HEPA Containment Filter Banks
    for hv in (-9.6, -2.8, 3.8):
        mg.box(obj, "steel_beam", 1.90, 4.90, hv - 1.40, hv + 1.40, zf + 0.008, zf + 0.12)
        mg.box(obj, "stainless", 2.00, 4.80, hv - 1.30, hv + 1.30, zf + 0.128, zf + 1.34)
        mg.quad_uv(obj, "tex_hepa", (1.985, hv + 0.75, zf + 0.60), (1.985, hv - 0.75, zf + 0.60),
                   (1.985, hv - 0.75, zf + 1.24), (1.985, hv + 0.75, zf + 1.24))

    # 4. Main Supply/Exhaust Trunk Ducts + Raised Overhead Process Pipes on Galvanized Trapeze Hangers!
    mg.box(obj, "duct_insul", -3.85, -2.65, -9.50, 7.00, zf + 0.72, zf + 1.34)
    mg.box(obj, "galvanized", 4.92, 5.72, -14.80, 10.60, zf + 0.48, zf + 1.12)
    for hv in (-9.6, -2.8, 3.8):
        mg.box(obj, "galvanized", 4.81, 4.91, hv - 0.35, hv + 0.35, zf + 0.56, zf + 1.04)
    for dv in (-8.6, -2.5, 3.4):
        mg.cyl(obj, "duct_insul", -3.25, dv, zf + 0.01, zf + 0.71, 0.22, segs=14)
        mg.cyl(obj, "galvanized", 5.32, dv, zf + 0.01, zf + 0.47, 0.22, segs=14)
    mg.pipe(obj, "pipe_green", (-1.18, -16.5, zf + 1.40), (-1.18, 16.5, zf + 1.40), 0.048, segs=10)
    mg.pipe(obj, "pipe_red", (-1.42, -16.5, zf + 1.40), (-1.42, 16.5, zf + 1.40), 0.048, segs=10)
    mg.pipe(obj, "copper", (1.24, -16.5, zf + 1.40), (1.24, 16.5, zf + 1.40), 0.036, segs=10)
    for tv in range(-14, 15, 4):
        mg.box(obj, "galvanized", -1.56, -1.04, tv - 0.03, tv + 0.03, zf + 1.31, zf + 1.345)
        mg.pipe(obj, "galvanized", (-1.52, float(tv), zf + 1.35), (-1.52, float(tv), Z_ROOF - 0.11), 0.010, segs=6)
        mg.pipe(obj, "galvanized", (-1.08, float(tv), zf + 1.35), (-1.08, float(tv), Z_ROOF - 0.11), 0.010, segs=6)
        mg.box(obj, "galvanized", 1.06, 1.42, tv - 0.03, tv + 0.03, zf + 1.32, zf + 1.355)
        mg.pipe(obj, "galvanized", (1.10, float(tv), zf + 1.36), (1.10, float(tv), Z_ROOF - 0.11), 0.010, segs=6)
        mg.pipe(obj, "galvanized", (1.38, float(tv), zf + 1.36), (1.38, float(tv), Z_ROOF - 0.11), 0.010, segs=6)

    # 5. Open-Web Structural Steel Roof Bar-Joists (top/bottom chords + diagonal struts) & Strip Lights!
    for jv in range(-16, 17, 4):
        ju_max = 3.55 if jv >= 13 else 5.85
        mg.box(obj, "steel_beam", -5.85, ju_max, jv - 0.045, jv + 0.045, Z_ROOF - 0.145, Z_ROOF - 0.108)
        mg.box(obj, "steel_beam", -5.85, ju_max, jv - 0.045, jv + 0.045, Z_ROOF - 0.305, Z_ROOF - 0.270)
        u_cur = -5.60
        up_dir = True
        while u_cur + 0.65 < ju_max:
            za_d = (Z_ROOF - 0.270) if up_dir else (Z_ROOF - 0.145)
            zb_d = (Z_ROOF - 0.145) if up_dir else (Z_ROOF - 0.270)
            mg.pipe(obj, "steel_beam", (u_cur, float(jv), za_d), (u_cur + 0.65, float(jv), zb_d), 0.014, segs=6)
            u_cur += 0.65
            up_dir = not up_dir
    for lv in (-14.0, -10.0, -6.0, -2.0, 2.0, 6.0, 10.0, 14.0):
        mg.box(obj, "led_white", -0.18, 0.18, lv - 0.75, lv + 0.75, Z_ROOF - 0.15, Z_ROOF - 0.11)
    for lv in (-17.0, 17.0):
        mg.box(obj, "led_white", -0.18, 0.18, lv - 0.55, lv + 0.55, Z_ROOF - 0.15, Z_ROOF - 0.11)


# ---------------------------------------------------------------------------
# PART 4: 100% NATIVE INVISIBLE CYCLES AREA LIGHTING (ALL 1F & 2F SPACES!)
# ---------------------------------------------------------------------------
def build_native_lighting(col, root):
    def add_area(name, u, v, z, sx, sy, energy, color=(0.98, 0.98, 1.00), up=False):
        ld = bpy.data.lights.new(name + "_Data", type='AREA')
        ld.shape = 'RECTANGLE'
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = uvz(u, v, z)
        lo.rotation_euler = (math.pi if up else 0.0, 0.0, THETA)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        lo.parent = root
        col.objects.link(lo)

    # Level 1 Occupied Rooms (Z = 3.12 m, cleanly below 3.28 m cleanroom ceiling — balanced AgX clinical lighting!)
    z1 = 3.12
    # Central Corridor (strictly inside u = -1.1..+1.1 -> zero wall-top bleed!)
    for i, cv in enumerate((-9.5, -3.2, 3.2, 9.5)):
        add_area(f"VA2_L1_Corr_{i + 1}", 0.0, cv, z1, 1.4, 4.8, 125, (1.0, 0.98, 0.96))
    # South Zone (Vestibule, Gowning Airlock, East Entry & Shelter Restroom)
    add_area("VA2_L1_SouthVest", 0.0, -15.4, z1, 1.8, 3.6, 130, (1.0, 0.96, 0.90))
    add_area("VA2_L1_Gowning", -3.7, -15.4, z1, 3.2, 3.8, 195, (1.0, 0.98, 0.96))
    add_area("VA2_L1_EastEntry", 3.7, -14.3, z1, 3.0, 2.4, 135, (1.0, 0.96, 0.90))
    add_area("VA2_L1_ShelterBath", 3.7, -17.1, z1, 3.0, 1.4, 120, (1.0, 0.97, 0.92))
    # 6 Isolation Suites (ISO 101..106)
    for tag, su, sv, eng in [
        ("ISO101_Poultry", -3.7, -9.4, 210),
        ("ISO102_Rodent", -3.7, -3.0, 210),
        ("ISO103_Swine", -3.7, 3.4, 210),
        ("ISO104_VetLab", 3.7, -9.4, 240),
        ("ISO105_Ruminant", 3.7, -3.0, 210),
        ("ISO106_Autoclave", 3.7, 3.4, 210),
    ]:
        add_area(f"VA2_L1_{tag}", su, sv, z1, 3.4, 4.4, eng, (1.0, 0.98, 0.96))
    # North Zone (Feed Storage, Receiving Airlock, Clinician BAS Office, Interstitial Stair)
    add_area("VA2_L1_StorageS", -3.7, 9.6, z1, 3.2, 4.2, 185, (1.0, 0.98, 0.95))
    add_area("VA2_L1_StorageN", -3.7, 15.4, z1, 3.2, 3.8, 180, (1.0, 0.98, 0.95))
    add_area("VA2_L1_Receiving", 0.5, 15.4, z1, 2.8, 3.8, 175, (1.0, 0.98, 0.95))
    add_area("VA2_L1_Office", 3.7, 9.6, z1, 3.2, 4.2, 190, (1.0, 0.96, 0.90))
    add_area("VA2_L1_Stair_Low", 4.7, 15.2, 2.75, 2.2, 3.8, 220, (1.0, 0.98, 0.94))
    add_area("VA2_L1_Stair", 4.8, 15.4, 4.85, 1.8, 3.2, 165, (1.0, 0.97, 0.92))

    # Level 2 Walkable HVAC Interstitial (downward task + upward corrugated deck bounce lighting!)
    z2 = 4.84
    for i, iv in enumerate((-14.0, -7.0, 0.0, 7.0, 14.0)):
        add_area(f"VA2_L2_Interstitial_C{i + 1}", 0.0, iv, z2, 2.4, 4.8, 175, (1.0, 0.96, 0.88))
        add_area(f"VA2_L2_Interstitial_Up{i + 1}", 0.0, iv, 4.35, 3.2, 5.0, 110, (0.96, 0.98, 1.00), up=True)
        add_area(f"VA2_L2_Interstitial_W{i + 1}", -3.6, iv, z2, 2.6, 4.4, 130, (1.0, 0.95, 0.86))
        add_area(f"VA2_L2_Interstitial_E{i + 1}", 3.6, iv, z2, 2.6, 4.4, 130, (1.0, 0.95, 0.86))
    # Subtle end-bay fill lighting illuminating North & South galvanized louver plenum baffles in int_12!
    add_area("VA2_L2_Interstitial_NEnd", 0.0, 16.9, 4.78, 2.4, 1.8, 155, (1.0, 0.96, 0.90))
    add_area("VA2_L2_Interstitial_SEnd", 0.0, -16.9, 4.78, 2.4, 1.8, 155, (1.0, 0.96, 0.90))


# ---------------------------------------------------------------------------
# MAIN BUILD ENTRYPOINT
# ---------------------------------------------------------------------------
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.render.engine = 'CYCLES'
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0
    scene["building_id"] = ASSET_ID
    scene["origin_xy_m"] = list(ANCHOR_XY)

    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    init_materials()
    mg = MeshGroup()

    build_exterior_and_site(mg)
    build_level1_interior(mg)
    build_level2_interstitial(mg)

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
    print(f"SAVED {OUT_BLEND}: {n_meshes} meshes ({verts:,} verts, {faces:,} faces), {lights} invisible native lights, {len(bpy.data.materials)} materials, {len(bpy.data.images)} packed images")


if __name__ == "__main__":
    main()
