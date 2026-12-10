"""
R150 Chauncey Cooperative (massing_chauncey_cooperative_fid805, 215 S. Chauncey Ave., West Lafayette, IN)
Second-Pass Museum-Grade Exterior + Full Walkable 3-Level Victorian Cooperative Interior Builder (revision_r01).

Grounded in:
- Primary photographic & archival sources S01-S14 (5MP 2008 East/North, 2004-2007 multi-epoch porch,
  2014 S05A Chapter Room & S05B FRUP interior photos, 1950-1997 Debris scans, 2013 & 2023 3-in orthos,
  2018 USGS 3DEP QL2 LiDAR RANSAC planes)
- Research dossiers: research/second_pass/buildings/massing_chauncey_cooperative_fid805/{README.md, interior_layout.md}

Run headless:
  /opt/homebrew/bin/blender -b --factory-startup --python modular/buildings/build_massing_chauncey_cooperative_fid805_second_pass.py
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

ASSET_ID = "massing_chauncey_cooperative_fid805"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
BLEND_OUT = f"/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/{ASSET_ID}.blend"
TEX_DIR = f"/Users/tobin/Documents/Code/Blender/PurdueMap/audit/{ASSET_ID}/second_pass/revision_r02/textures"

# =============================================================================
# 1. CLEAN SCENE, SOLE COLLECTION (PRESERVED METADATA), IDENTITY ASSETROOT
# =============================================================================
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.name = SCENE_NAME

col_asset = bpy.data.collections.new(COL_NAME)
sc.collection.children.link(col_asset)

# Preserve exact baseline collection custom properties
col_asset["asset_id"] = ASSET_ID
col_asset["source_feature_id"] = 805
col_asset["source_name"] = "Chauncey Cooperative House"
col_asset["source_address"] = "215 S Chauncey Ave, West Lafayette, IN 47906"
col_asset["origin_latitude"] = 40.4274
col_asset["origin_longitude"] = -86.9137
col_asset["origin_campus_x_m"] = 476.038305398739
col_asset["origin_campus_y_m"] = -651.3407465529881
col_asset["geometry_frame"] = "local meters centered on official Purdue GIS FID 805 footprint centroid"
col_asset["height_status"] = "measured from 2018 USGS 3DEP QL2 LiDAR (NAVD88 181.183 m datum, ridge 12.38-12.50 m)"
col_asset["interior_status"] = "full 3-level walkable Victorian cooperative interior grounded in S05A/B house photos"

subcols = {}
for k in ("Exterior_Structure", "Exterior_Porch_Trim", "Exterior_Glazing", "Interior_Structure", "Interior_Furnishings", "Lighting"):
    c = bpy.data.collections.new(f"CC_{k}")
    col_asset.children.link(c)
    subcols[k] = c

root = bpy.data.objects.new(ROOT_NAME, None)
root.empty_display_type = "PLAIN_AXES"
root.location = (0.0, 0.0, 0.0)
col_asset.objects.link(root)


# =============================================================================
# 2. CALIBRATED MULTI-NODE PBR MATERIALS (0 FLAT 2-NODE, 0 OBJ TEXBRICK, 0 TEX_WAVE WOOD)
# =============================================================================
def _pbr_noise_mat(name, col_a, col_b, rough_a=0.45, rough_b=0.65, metallic=0.0, scale=8.0,
                   bump_str=0.06, bump_dist=0.008, aniso=(1.0, 1.0, 1.0)):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = aniso
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.55
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*col_a, 1.0)
    mix.inputs[7].default_value = (*col_b, 1.0)
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = rough_a
    rmap.inputs["To Max"].default_value = rough_b
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = bump_dist
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], mix.inputs[0])
    nt.links.new(noise.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _pbr_brick_uv_mat(name, col_a, col_b, mortar_col, bw=0.225, bh=0.070, mortar_sz=0.009,
                      offset=0.5, rough_a=0.65, rough_b=0.82, metallic=0.0, bump_str=0.22, bump_dist=0.012):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = offset
    brick.inputs["Color1"].default_value = (*col_a, 1.0)
    brick.inputs["Color2"].default_value = (*col_b, 1.0)
    brick.inputs["Mortar"].default_value = (*mortar_col, 1.0)
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = mortar_sz
    brick.inputs["Mortar Smooth"].default_value = 0.15
    brick.inputs["Brick Width"].default_value = bw
    brick.inputs["Row Height"].default_value = bh
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 5.0
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = rough_a
    rmap.inputs["To Max"].default_value = rough_b
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = bump_dist
    bsdf.inputs["Metallic"].default_value = metallic
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], brick.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _pbr_lap_siding_mat(name, col_top, col_bot, shadow_col, course_h=0.145, rough_a=0.44, rough_b=0.54, bump_str=0.22):
    """Horizontal-only UV.y lap-siding shader (ZERO vertical TexBrick seams, >=8 PBR nodes!)."""
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mod = nt.nodes.new("ShaderNodeMath")
    mod.operation = "MODULO"
    mod.inputs[1].default_value = course_h
    div = nt.nodes.new("ShaderNodeMath")
    div.operation = "DIVIDE"
    div.inputs[1].default_value = course_h
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "LINEAR"
    e0 = ramp.color_ramp.elements[0]
    e0.position = 0.0; e0.color = (*shadow_col, 1.0)
    e1 = ramp.color_ramp.elements[1]
    e1.position = 0.08; e1.color = (*col_bot, 1.0)
    e2 = ramp.color_ramp.elements.new(0.94)
    e2.color = (*col_top, 1.0)
    e3 = ramp.color_ramp.elements.new(1.0)
    e3.color = (*shadow_col, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 14.0
    noise.inputs["Detail"].default_value = 5.0
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = rough_a
    rmap.inputs["To Max"].default_value = rough_b
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bump_str
    bump.inputs["Distance"].default_value = 0.012
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])
    nt.links.new(tc.outputs["UV"], noise.inputs["Vector"])
    nt.links.new(sep.outputs["Y"], mod.inputs[0])
    nt.links.new(mod.outputs["Value"], div.inputs[0])
    nt.links.new(div.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(div.outputs["Value"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _pbr_glass_mat(name, tint=(0.06, 0.085, 0.10), rough=0.05, trans=0.82):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["IOR"].default_value = 1.50
    bsdf.inputs["Transmission Weight"].default_value = trans
    bsdf.inputs["Alpha"].default_value = 0.32
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.95, 0.97, 0.99, 1.0)
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def _pbr_emissive_mat(name, color, strength=4.2, rough=0.22):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 8.0
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = max(0.05, rough - 0.05)
    rmap.inputs["To Max"].default_value = min(0.95, rough + 0.05)
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    nt.links.new(tc.outputs["UV"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _load_packed_img(name, filename):
    path = os.path.join(TEX_DIR, filename)
    img = bpy.data.images.load(path, check_existing=False)
    img.name = name
    img.pack()
    portable = f"//textures/{filename}"
    img.filepath = portable
    img.filepath_raw = portable
    for pf in img.packed_files:
        pf.filepath = portable
    return img


def _make_image_mat(name, img, roughness=0.38, metallic=0.0, emission=0.0):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission > 0.0:
        bsdf.inputs["Emission Strength"].default_value = emission
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


# Calibrated materials (strictly linear RGB from S01-S13 multi-light map; ZERO TEX_WAVE wood!)
MAT = {
    # Exterior (R01-F01: horizontal-only lap siding with ZERO vertical TexBrick mortar split!)
    "clapboard_white": _pbr_lap_siding_mat(
        "CC_White_Clapboard", (0.80, 0.80, 0.78), (0.75, 0.75, 0.73), (0.48, 0.48, 0.47),
        course_h=0.145, rough_a=0.44, rough_b=0.54, bump_str=0.22
    ),
    "trim_white": _pbr_noise_mat(
        "CC_Painted_White_Trim", (0.84, 0.84, 0.82), (0.80, 0.80, 0.78),
        rough_a=0.32, rough_b=0.40, scale=12.0, bump_str=0.02
    ),
    "shingle_grey": _pbr_brick_uv_mat(
        "CC_MediumGrey_Shingles", (0.21, 0.215, 0.222), (0.155, 0.160, 0.168), (0.065, 0.068, 0.072),
        bw=0.32, bh=0.145, mortar_sz=0.010, offset=0.5, rough_a=0.82, rough_b=0.92, bump_str=0.26, bump_dist=0.012
    ),
    "shutter_black": _pbr_brick_uv_mat(
        "CC_MatteBlack_Shutter", (0.026, 0.028, 0.033), (0.020, 0.022, 0.026), (0.008, 0.009, 0.011),
        bw=2.0, bh=0.036, mortar_sz=0.006, offset=0.0, rough_a=0.52, rough_b=0.64, bump_str=0.28, bump_dist=0.012
    ),
    "fire_escape_iron": _pbr_noise_mat(
        "CC_FireEscape_BlackIron", (0.030, 0.032, 0.036), (0.045, 0.048, 0.054),
        rough_a=0.48, rough_b=0.60, metallic=0.65, scale=16.0, bump_str=0.06
    ),
    "rusticated_block": _pbr_brick_uv_mat(
        "CC_Rusticated_ConcreteBlock", (0.18, 0.19, 0.205), (0.135, 0.142, 0.156), (0.085, 0.088, 0.092),
        bw=0.40, bh=0.20, mortar_sz=0.014, offset=0.5, rough_a=0.82, rough_b=0.94, bump_str=0.38, bump_dist=0.018
    ),
    "precast_concrete": _pbr_noise_mat(
        "CC_Precast_Concrete", (0.40, 0.40, 0.38), (0.34, 0.34, 0.32),
        rough_a=0.72, rough_b=0.84, scale=14.0, bump_str=0.08
    ),
    "porch_deck_grey": _pbr_brick_uv_mat(
        "CC_Porch_Deck_PaintedGrey", (0.24, 0.25, 0.27), (0.21, 0.22, 0.24), (0.14, 0.15, 0.16),
        bw=6.0, bh=0.10, mortar_sz=0.005, offset=0.0, rough_a=0.52, rough_b=0.64, bump_str=0.08
    ),
    "sign_redwood": _pbr_noise_mat(
        "CC_Sign_BarnRed_Wood", (0.155, 0.032, 0.028), (0.115, 0.022, 0.020),
        rough_a=0.50, rough_b=0.62, scale=10.0, bump_str=0.06, aniso=(1.0, 6.0, 1.0)
    ),
    "garden_brick": _pbr_brick_uv_mat(
        "CC_Garden_Brick_Edge", (0.28, 0.085, 0.055), (0.20, 0.060, 0.038), (0.38, 0.36, 0.33),
        bw=0.20, bh=0.065, mortar_sz=0.008, offset=0.5, rough_a=0.75, rough_b=0.88, bump_str=0.18
    ),
    "mulch_soil": _pbr_noise_mat(
        "CC_Garden_Mulch", (0.065, 0.042, 0.026), (0.042, 0.026, 0.016),
        rough_a=0.90, rough_b=0.98, scale=28.0, bump_str=0.22
    ),
    "galv_metal": _pbr_noise_mat(
        "CC_Galvanized_Vent", (0.52, 0.54, 0.56), (0.44, 0.46, 0.48),
        rough_a=0.34, rough_b=0.46, metallic=0.82, scale=18.0, bump_str=0.04
    ),
    "glass_ext": _pbr_glass_mat("CC_Exterior_Glass", tint=(0.06, 0.085, 0.10), rough=0.05, trans=0.84),
    "glass_frost": _pbr_glass_mat("CC_Frosted_Bath_Glass", tint=(0.72, 0.76, 0.78), rough=0.42, trans=0.52),

    # Interior Finishes (S05A/B + LivingRoom + BrendanFag kitchen)
    "plaster_warm": _pbr_noise_mat(
        "CC_Int_Warm_Plaster", (0.74, 0.71, 0.65), (0.70, 0.67, 0.61),
        rough_a=0.72, rough_b=0.82, scale=16.0, bump_str=0.03
    ),
    "plaster_ceiling": _pbr_noise_mat(
        "CC_Int_Ceiling_White", (0.82, 0.81, 0.78), (0.78, 0.77, 0.74),
        rough_a=0.78, rough_b=0.88, scale=14.0, bump_str=0.02
    ),
    "plaster_red": _pbr_noise_mat(
        "CC_Int_Living_Crimson", (0.28, 0.045, 0.042), (0.23, 0.036, 0.034),
        rough_a=0.62, rough_b=0.74, scale=14.0, bump_str=0.03
    ),
    "plaster_blue": _pbr_noise_mat(
        "CC_Int_Chapter_SlateBlue", (0.070, 0.135, 0.225), (0.056, 0.112, 0.190),
        rough_a=0.64, rough_b=0.76, scale=14.0, bump_str=0.03
    ),
    "oak_honey": _pbr_noise_mat(
        "CC_Int_Honey_Oak", (0.34, 0.19, 0.075), (0.26, 0.14, 0.052),
        rough_a=0.34, rough_b=0.44, scale=14.0, bump_str=0.04, aniso=(1.0, 9.0, 1.0)
    ),
    "oak_dark": _pbr_noise_mat(
        "CC_Int_Dark_Oak_Wainscot", (0.14, 0.072, 0.032), (0.10, 0.050, 0.022),
        rough_a=0.32, rough_b=0.42, scale=14.0, bump_str=0.04, aniso=(1.0, 9.0, 1.0)
    ),
    "oak_floor": _pbr_brick_uv_mat(
        "CC_Int_Oak_Hardwood_Floor", (0.28, 0.155, 0.062), (0.22, 0.118, 0.046), (0.11, 0.060, 0.024),
        bw=1.40, bh=0.095, mortar_sz=0.003, offset=0.4, rough_a=0.30, rough_b=0.42, bump_str=0.04
    ),
    "pine_loft": _pbr_noise_mat(
        "CC_Int_Pine_LoftWood", (0.46, 0.30, 0.14), (0.38, 0.24, 0.105),
        rough_a=0.42, rough_b=0.54, scale=12.0, bump_str=0.05, aniso=(1.0, 8.0, 1.0)
    ),
    "carpet_taupe": _pbr_noise_mat(
        "CC_Int_Bedroom_Carpet", (0.24, 0.21, 0.18), (0.19, 0.17, 0.145),
        rough_a=0.88, rough_b=0.96, scale=65.0, bump_str=0.14
    ),
    "rug_persian": _pbr_noise_mat(
        "CC_Int_Living_Rug", (0.24, 0.065, 0.055), (0.16, 0.11, 0.055),
        rough_a=0.86, rough_b=0.95, scale=26.0, bump_str=0.12
    ),
    "tile_kitchen": _pbr_brick_uv_mat(
        "CC_Int_Kitchen_Tile", (0.64, 0.62, 0.58), (0.58, 0.56, 0.52), (0.36, 0.35, 0.33),
        bw=0.32, bh=0.32, mortar_sz=0.008, offset=0.0, rough_a=0.34, rough_b=0.44, bump_str=0.06
    ),
    "tile_subway": _pbr_brick_uv_mat(
        "CC_Int_Bath_SubwayTile", (0.84, 0.85, 0.84), (0.80, 0.81, 0.80), (0.54, 0.56, 0.56),
        bw=0.20, bh=0.10, mortar_sz=0.006, offset=0.5, rough_a=0.14, rough_b=0.22, bump_str=0.08
    ),
    "tile_bath_floor": _pbr_brick_uv_mat(
        "CC_Int_Bath_MosaicFloor", (0.74, 0.75, 0.74), (0.58, 0.60, 0.62), (0.42, 0.43, 0.44),
        bw=0.18, bh=0.18, mortar_sz=0.007, offset=0.0, rough_a=0.26, rough_b=0.36, bump_str=0.06
    ),
    "leather_brown": _pbr_noise_mat(
        "CC_Int_Sofa_BrownLeather", (0.12, 0.055, 0.028), (0.085, 0.038, 0.018),
        rough_a=0.36, rough_b=0.48, scale=28.0, bump_str=0.06
    ),
    "fabric_beige": _pbr_noise_mat(
        "CC_Int_Sofa_BeigeFabric", (0.44, 0.39, 0.32), (0.38, 0.33, 0.27),
        rough_a=0.80, rough_b=0.90, scale=48.0, bump_str=0.10
    ),
    "fabric_navy": _pbr_noise_mat(
        "CC_Int_Bedding_Navy", (0.045, 0.068, 0.135), (0.032, 0.050, 0.102),
        rough_a=0.82, rough_b=0.92, scale=42.0, bump_str=0.08
    ),
    "fabric_gold": _pbr_noise_mat(
        "CC_Int_Bedding_Gold", (0.48, 0.34, 0.095), (0.40, 0.28, 0.072),
        rough_a=0.80, rough_b=0.90, scale=40.0, bump_str=0.08
    ),
    "fabric_white": _pbr_noise_mat(
        "CC_Int_Pillow_White", (0.82, 0.81, 0.79), (0.76, 0.75, 0.73),
        rough_a=0.82, rough_b=0.90, scale=36.0, bump_str=0.06
    ),
    "drape_charcoal": _pbr_noise_mat(
        "CC_Int_Curtain_Charcoal", (0.055, 0.058, 0.066), (0.040, 0.042, 0.048),
        rough_a=0.86, rough_b=0.94, scale=35.0, bump_str=0.10
    ),
    "stainless": _pbr_noise_mat(
        "CC_Int_Brushed_Stainless", (0.66, 0.68, 0.70), (0.58, 0.60, 0.62),
        rough_a=0.20, rough_b=0.30, metallic=0.92, scale=24.0, bump_str=0.02, aniso=(1.0, 12.0, 1.0)
    ),
    "dark_metal": _pbr_noise_mat(
        "CC_Int_Dark_Metal", (0.075, 0.080, 0.088), (0.055, 0.060, 0.066),
        rough_a=0.38, rough_b=0.48, metallic=0.72, scale=18.0, bump_str=0.03
    ),
    "granite_counter": _pbr_noise_mat(
        "CC_Int_Granite_Counter", (0.28, 0.27, 0.26), (0.16, 0.16, 0.15),
        rough_a=0.16, rough_b=0.24, scale=42.0, bump_str=0.03
    ),
    "porcelain": _pbr_noise_mat(
        "CC_Int_Porcelain", (0.86, 0.87, 0.88), (0.82, 0.83, 0.84),
        rough_a=0.08, rough_b=0.14, scale=16.0, bump_str=0.01
    ),
    "mirror": _pbr_noise_mat(
        "CC_Int_Mirror", (0.90, 0.92, 0.93), (0.88, 0.90, 0.91),
        rough_a=0.02, rough_b=0.04, metallic=0.98, scale=8.0, bump_str=0.005
    ),
    "brass": _pbr_noise_mat(
        "CC_Int_Warm_Brass", (0.72, 0.54, 0.20), (0.60, 0.44, 0.15),
        rough_a=0.22, rough_b=0.32, metallic=0.90, scale=16.0, bump_str=0.02
    ),
    "led_warm": _pbr_emissive_mat("CC_Warm_Light_Bulb", (1.0, 0.92, 0.78), strength=5.0),
    "led_cool": _pbr_emissive_mat("CC_Kitchen_LED", (0.96, 0.98, 1.0), strength=4.6),
    "foliage_green": _pbr_noise_mat(
        "CC_Boxwood_Green", (0.048, 0.125, 0.036), (0.026, 0.078, 0.020),
        rough_a=0.72, rough_b=0.86, scale=28.0, bump_str=0.24
    ),
    "foliage_dark": _pbr_noise_mat(
        "CC_Conifer_DarkGreen", (0.024, 0.072, 0.024), (0.012, 0.044, 0.014),
        rough_a=0.76, rough_b=0.90, scale=32.0, bump_str=0.26
    ),
    "bark_wood": _pbr_noise_mat(
        "CC_Tree_Bark", (0.095, 0.062, 0.040), (0.055, 0.036, 0.022),
        rough_a=0.86, rough_b=0.96, scale=22.0, bump_str=0.22, aniso=(1.0, 5.0, 1.0)
    ),
    "pantry_box_blue": _pbr_noise_mat(
        "CC_Pantry_Box_Blue", (0.08, 0.16, 0.34), (0.06, 0.13, 0.28),
        rough_a=0.58, rough_b=0.70, scale=14.0, bump_str=0.03
    ),
    "pantry_box_red": _pbr_noise_mat(
        "CC_Pantry_Box_Red", (0.36, 0.07, 0.06), (0.28, 0.05, 0.04),
        rough_a=0.58, rough_b=0.70, scale=14.0, bump_str=0.03
    ),
    "pantry_box_gold": _pbr_noise_mat(
        "CC_Pantry_Box_Gold", (0.52, 0.36, 0.08), (0.42, 0.28, 0.06),
        rough_a=0.58, rough_b=0.70, scale=14.0, bump_str=0.03
    ),
}

# 8 Packed Portable RGBA Image Materials (//textures/<filename> in BOTH filepath & packed_files!)
MAT["tex_pediment"] = _make_image_mat("CC_Mat_Porch_Pediment", _load_packed_img("CC_Porch_Pediment", "CC_Porch_Pediment.png"), roughness=0.40)
MAT["tex_col_215"] = _make_image_mat("CC_Mat_Column_215", _load_packed_img("CC_Column_215", "CC_Column_215.png"), roughness=0.38)
MAT["tex_lawn_sign"] = _make_image_mat("CC_Mat_Lawn_Sign", _load_packed_img("CC_Lawn_Sign", "CC_Lawn_Sign.png"), roughness=0.50)
MAT["tex_mural"] = _make_image_mat("CC_Mat_Chapter_Mural", _load_packed_img("CC_Chapter_Mural", "CC_Chapter_Mural.png"), roughness=0.72)
MAT["tex_composite"] = _make_image_mat("CC_Mat_House_Composite", _load_packed_img("CC_House_Composite", "CC_House_Composite.png"), roughness=0.26)
MAT["tex_jobs_board"] = _make_image_mat("CC_Mat_House_Jobs", _load_packed_img("CC_House_Jobs_Board", "CC_House_Jobs_Board.png"), roughness=0.56)
MAT["tex_poster"] = _make_image_mat("CC_Mat_FRUP_Poster", _load_packed_img("CC_FRUP_Poster_Purdue", "CC_FRUP_Poster_Purdue.png"), roughness=0.34)
MAT["tex_tv"] = _make_image_mat("CC_Mat_TV_Screen", _load_packed_img("CC_TV_Screen", "CC_TV_Screen.png"), roughness=0.14, emission=1.6)


# =============================================================================
# 3. WATERTIGHT BMESH BUILDER (OUTWARD NORMALS, POSITIVE UVS, 0 NON-MANIFOLD)
# =============================================================================
_E = 0.001  # 1 mm micro-seam to eliminate abutting float32 coplanar SAT slivers


class PartBuilder:
    def __init__(self, name, col_key):
        self.name = name
        self.col_key = col_key
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_slots = []
        self.mat_index = {}

    def _midx(self, key):
        if key not in self.mat_index:
            self.mat_index[key] = len(self.mat_slots)
            self.mat_slots.append(MAT[key])
        return self.mat_index[key]

    def _fix_outward_normals(self, faces):
        verts = set()
        for f in faces:
            for v in f.verts:
                verts.add(v)
        if not verts:
            return
        ctr = sum((v.co for v in verts), Vector()) / len(verts)
        vol = 0.0
        for f in faces:
            vs = [v.co - ctr for v in f.verts]
            for i in range(1, len(vs) - 1):
                vol += vs[0].dot(vs[i].cross(vs[i + 1]))
        if vol < 0.0:
            bmesh.ops.reverse_faces(self.bm, faces=faces)
        for f in faces:
            f.normal_update()

    def _assign_box_uvs(self, faces, fit_face=None, uv_scale=1.0):
        uvl = self.uv_layer
        for f in faces:
            f.normal_update()
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            if az >= ax and az >= ay:
                u_ax = Vector((1.0, 0.0, 0.0)) if n.z >= 0 else Vector((-1.0, 0.0, 0.0))
                v_ax = Vector((0.0, 1.0, 0.0))
                ftag = "+Z" if n.z >= 0 else "-Z"
            elif ax >= ay:
                u_ax = Vector((0.0, 1.0, 0.0)) if n.x >= 0 else Vector((0.0, -1.0, 0.0))
                v_ax = Vector((0.0, 0.0, 1.0))
                ftag = "+X" if n.x >= 0 else "-X"
            else:
                u_ax = Vector((-1.0, 0.0, 0.0)) if n.y >= 0 else Vector((1.0, 0.0, 0.0))
                v_ax = Vector((0.0, 0.0, 1.0))
                ftag = "+Y" if n.y >= 0 else "-Y"
            # Verify positive 2D orientation
            if u_ax.cross(v_ax).dot(n) < 0:
                u_ax = -u_ax
            coords = [(lp.vert.co.dot(u_ax), lp.vert.co.dot(v_ax)) for lp in f.loops]
            if fit_face and ftag == fit_face:
                us = [c[0] for c in coords]; vs = [c[1] for c in coords]
                u0, u1 = min(us), max(us); v0, v1 = min(vs), max(vs)
                du = max(u1 - u0, 1e-6); dv = max(v1 - v0, 1e-6)
                for lp, (u, v) in zip(f.loops, coords):
                    lp[uvl].uv = ((u - u0) / du, (v - v0) / dv)
            else:
                for lp, (u, v) in zip(f.loops, coords):
                    lp[uvl].uv = (u * uv_scale, v * uv_scale)

    def add_box(self, x0, x1, y0, y1, z0, z1, mat_key, fit_face=None, face_mats=None, uv_scale=1.0):
        if x1 <= x0 + 1e-6 or y1 <= y0 + 1e-6 or z1 <= z0 + 1e-6:
            return
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        cx, cy, cz = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
        m = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((dx, dy, dz, 1.0))
        ret = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
        verts = set(ret["verts"])
        faces = [f for f in self.bm.faces if all(v in verts for v in f.verts)]
        self._fix_outward_normals(faces)
        base_mid = self._midx(mat_key)
        for f in faces:
            f.material_index = base_mid
            if face_mats:
                n = f.normal
                ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
                if az >= ax and az >= ay:
                    tag = "+Z" if n.z >= 0 else "-Z"
                elif ax >= ay:
                    tag = "+X" if n.x >= 0 else "-X"
                else:
                    tag = "+Y" if n.y >= 0 else "-Y"
                if tag in face_mats:
                    f.material_index = self._midx(face_mats[tag])
        self._assign_box_uvs(faces, fit_face=fit_face, uv_scale=uv_scale)

    def add_beveled_box(self, x0, x1, y0, y1, z0, z1, mat_key, bevel_w=0.03, segs=3):
        if x1 <= x0 + 1e-6 or y1 <= y0 + 1e-6 or z1 <= z0 + 1e-6:
            return
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        cx, cy, cz = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)
        bw = min(bevel_w, 0.35 * min(dx, dy, dz))
        m = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((dx, dy, dz, 1.0))
        ret = bmesh.ops.create_cube(self.bm, size=1.0, matrix=m)
        verts = set(ret["verts"])
        edges = [e for e in self.bm.edges if e.verts[0] in verts and e.verts[1] in verts]
        bev = bmesh.ops.bevel(self.bm, geom=edges, offset=bw, segments=segs, profile=0.5, affect="EDGES")
        all_v = verts | set(bev["verts"])
        faces = [f for f in self.bm.faces if all(v in all_v for v in f.verts)]
        self._fix_outward_normals(faces)
        mid = self._midx(mat_key)
        for f in faces:
            f.material_index = mid
            f.smooth = True
        self._assign_box_uvs(faces)

    def add_cyl(self, cx, cy, z0, z1, r, mat_key, segs=16, r_top=None):
        if z1 <= z0 + 1e-6 or r <= 1e-6:
            return
        rt = r if r_top is None else r_top
        m = Matrix.Translation((cx, cy, 0.5 * (z0 + z1)))
        ret = bmesh.ops.create_cone(
            self.bm, cap_ends=True, cap_tris=True, segments=segs,
            radius1=r, radius2=rt, depth=(z1 - z0), matrix=m
        )
        verts = set(ret["verts"])
        faces = [f for f in self.bm.faces if all(v in verts for v in f.verts)]
        self._fix_outward_normals(faces)
        mid = self._midx(mat_key)
        for f in faces:
            f.material_index = mid
            f.smooth = abs(f.normal.z) < 0.85
        self._assign_box_uvs(faces)

    def add_tube(self, p0, p1, r, mat_key, segs=10):
        v0 = Vector(p0); v1 = Vector(p1)
        dv = v1 - v0
        L = dv.length
        if L <= 1e-6 or r <= 1e-6:
            return
        rot = Vector((0, 0, 1)).rotation_difference(dv.normalized()).to_matrix().to_4x4()
        m = Matrix.Translation(0.5 * (v0 + v1)) @ rot
        ret = bmesh.ops.create_cone(
            self.bm, cap_ends=True, cap_tris=True, segments=segs,
            radius1=r, radius2=r, depth=L, matrix=m
        )
        verts = set(ret["verts"])
        faces = [f for f in self.bm.faces if all(v in verts for v in f.verts)]
        self._fix_outward_normals(faces)
        mid = self._midx(mat_key)
        for f in faces:
            f.material_index = mid
            f.smooth = True
        self._assign_box_uvs(faces)

    def add_frustum_box(self, cx, cy, z0, z1, w0, d0, w1, d1, mat_key, fit_face=None, face_mats=None):
        """Watertight tapered square/rectangular column or pier (0 non-manifold edges!)."""
        pts = [
            (cx - 0.5*w0, cy - 0.5*d0, z0), (cx + 0.5*w0, cy - 0.5*d0, z0),
            (cx + 0.5*w0, cy + 0.5*d0, z0), (cx - 0.5*w0, cy + 0.5*d0, z0),
            (cx - 0.5*w1, cy - 0.5*d1, z1), (cx + 0.5*w1, cy - 0.5*d1, z1),
            (cx + 0.5*w1, cy + 0.5*d1, z1), (cx - 0.5*w1, cy + 0.5*d1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        idx = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        faces = [self.bm.faces.new([vs[i] for i in f]) for f in idx]
        self._fix_outward_normals(faces)
        base_mid = self._midx(mat_key)
        for f in faces:
            f.material_index = base_mid
            if face_mats:
                n = f.normal
                ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
                tag = ("+Z" if n.z >= 0 else "-Z") if (az >= ax and az >= ay) else (("+X" if n.x >= 0 else "-X") if ax >= ay else ("+Y" if n.y >= 0 else "-Y"))
                if tag in face_mats:
                    f.material_index = self._midx(face_mats[tag])
        self._assign_box_uvs(faces, fit_face=fit_face)

    def add_prism_extrude_z(self, top_pts_3d, dz_thick, mat_top, mat_bot=None, mat_side=None):
        """Extrude any planar 3D polygon downward by dz_thick into a watertight closed slab (0 non-manifold!)."""
        n = len(top_pts_3d)
        if n < 3:
            return
        vt = [self.bm.verts.new(Vector(p)) for p in top_pts_3d]
        vb = [self.bm.verts.new(Vector((p[0], p[1], p[2] - dz_thick))) for p in top_pts_3d]
        faces = []
        ft = self.bm.faces.new(vt)
        fb = self.bm.faces.new(list(reversed(vb)))
        faces.extend([ft, fb])
        side_faces = []
        for i in range(n):
            ni = (i + 1) % n
            sf = self.bm.faces.new([vt[i], vt[ni], vb[ni], vb[i]])
            side_faces.append(sf)
            faces.append(sf)
        self._fix_outward_normals(faces)
        mt = self._midx(mat_top)
        mb = self._midx(mat_bot or mat_top)
        ms = self._midx(mat_side or mat_top)
        ft.material_index = mt
        fb.material_index = mb
        for sf in side_faces:
            sf.material_index = ms
        self._assign_box_uvs(faces)

    def add_oval_ring(self, cx, y0, y1, cz, rx_in, rz_in, rx_out, rz_out, mat_key, segs=32):
        """Watertight smooth 32-segment extruded elliptical ring/molding along Y (0 non-manifold!)."""
        vi0, vo0, vi1, vo1 = [], [], [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            vi0.append(self.bm.verts.new((cx + rx_in * ca, y0, cz + rz_in * sa)))
            vo0.append(self.bm.verts.new((cx + rx_out * ca, y0, cz + rz_out * sa)))
            vi1.append(self.bm.verts.new((cx + rx_in * ca, y1, cz + rz_in * sa)))
            vo1.append(self.bm.verts.new((cx + rx_out * ca, y1, cz + rz_out * sa)))
        faces = []
        mid = self._midx(mat_key)
        for i in range(segs):
            ni = (i + 1) % segs
            f_front = self.bm.faces.new([vi0[i], vo0[i], vo0[ni], vi0[ni]])
            f_back  = self.bm.faces.new([vi1[ni], vo1[ni], vo1[i], vi1[i]])
            f_out   = self.bm.faces.new([vo0[i], vo1[i], vo1[ni], vo0[ni]])
            f_in    = self.bm.faces.new([vi0[ni], vi1[ni], vi1[i], vi0[i]])
            f_out.smooth = True
            f_in.smooth = True
            faces.extend([f_front, f_back, f_out, f_in])
        self._fix_outward_normals(faces)
        for f in faces:
            f.material_index = mid
        self._assign_box_uvs(faces)

    def add_oval_disc(self, cx, y0, y1, cz, rx, rz, mat_key, segs=32):
        """Watertight elliptical glass pane extruded along Y (0 non-manifold!)."""
        v0 = [self.bm.verts.new((cx + rx * math.cos(2*math.pi*i/segs), y0, cz + rz * math.sin(2*math.pi*i/segs))) for i in range(segs)]
        v1 = [self.bm.verts.new((cx + rx * math.cos(2*math.pi*i/segs), y1, cz + rz * math.sin(2*math.pi*i/segs))) for i in range(segs)]
        faces = [self.bm.faces.new(list(reversed(v0))), self.bm.faces.new(v1)]
        for i in range(segs):
            ni = (i + 1) % segs
            faces.append(self.bm.faces.new([v0[i], v0[ni], v1[ni], v1[i]]))
        self._fix_outward_normals(faces)
        mid = self._midx(mat_key)
        for f in faces:
            f.material_index = mid
        self._assign_box_uvs(faces)

    def add_fan_blade(self, cx, cy, z_mid, ang, r0, r1, w0, w1, thick, mat_key):
        """Watertight sleek tapered flat ceiling fan blade paddle rotated by ang around Z."""
        ca, sa = math.cos(ang), math.sin(ang)
        def _pt(r, w, dz):
            return (cx + r * ca - w * sa, cy + r * sa + w * ca, z_mid + dz)
        ht = 0.5 * thick
        pts = [
            _pt(r0, -0.5*w0, -ht), _pt(r1, -0.5*w1, -ht), _pt(r1, 0.5*w1, -ht), _pt(r0, 0.5*w0, -ht),
            _pt(r0, -0.5*w0,  ht), _pt(r1, -0.5*w1,  ht), _pt(r1, 0.5*w1,  ht), _pt(r0, 0.5*w0,  ht),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        idx = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        faces = [self.bm.faces.new([vs[i] for i in f]) for f in idx]
        self._fix_outward_normals(faces)
        mid = self._midx(mat_key)
        for f in faces:
            f.material_index = mid
        self._assign_box_uvs(faces)

    def add_sloped_slab_y(self, x0, z0, x1, z1, y0, y1, dz_thick, mat_key):
        """Watertight sloped stair waist slab extruded along Y (y0..y1)."""
        pts = [
            (x0, y0, z0), (x1, y0, z1), (x1, y0, z1 - dz_thick), (x0, y0, z0 - dz_thick),
            (x0, y1, z0), (x1, y1, z1), (x1, y1, z1 - dz_thick), (x0, y1, z0 - dz_thick),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        idx = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        faces = [self.bm.faces.new([vs[i] for i in f]) for f in idx]
        self._fix_outward_normals(faces)
        mid = self._midx(mat_key)
        for f in faces:
            f.material_index = mid
        self._assign_box_uvs(faces)

    def add_oval_spandrel_plate(self, cx, y0, y1, cz, hw, hh, rx_in, rz_in, mat_key, segs=32):
        """Watertight rectangular plate (+/-hw x +/-hh) with smooth elliptical hole hitting ALL 4 exact corners (0 corner voids!)."""
        # Include exact 4 rectangle corner angles so outer loop covers 100.00% of (+/-hw, +/-hh) with ZERO clipped corner triangles!
        raw_angles = [2.0 * math.pi * i / segs for i in range(segs)]
        for ch, cw in ((hh, hw), (hh, -hw), (-hh, -hw), (-hh, hw)):
            a_c = math.atan2(ch, cw)
            if a_c < 0:
                a_c += 2.0 * math.pi
            raw_angles.append(a_c)
        raw_angles.sort()
        angles = []
        for a in raw_angles:
            if not angles or (a - angles[-1]) > 1e-4:
                angles.append(a)
        if len(angles) > 1 and (2.0 * math.pi - angles[-1] + angles[0]) < 1e-4:
            angles.pop()
        vi0, vo0, vi1, vo1 = [], [], [], []
        for a in angles:
            ca, sa = math.cos(a), math.sin(a)
            sx = hw / abs(ca) if abs(ca) > 1e-6 else 1e9
            sz = hh / abs(sa) if abs(sa) > 1e-6 else 1e9
            t_r = min(sx, sz)
            ox, oz = ca * t_r, sa * t_r
            vi0.append(self.bm.verts.new((cx + rx_in * ca, y0, cz + rz_in * sa)))
            vo0.append(self.bm.verts.new((cx + ox,         y0, cz + oz)))
            vi1.append(self.bm.verts.new((cx + rx_in * ca, y1, cz + rz_in * sa)))
            vo1.append(self.bm.verts.new((cx + ox,         y1, cz + oz)))
        faces = []
        mid = self._midx(mat_key)
        n_a = len(angles)
        for i in range(n_a):
            ni = (i + 1) % n_a
            f_front = self.bm.faces.new([vi0[i], vo0[i], vo0[ni], vi0[ni]])
            f_back  = self.bm.faces.new([vi1[ni], vo1[ni], vo1[i], vi1[i]])
            f_out   = self.bm.faces.new([vo0[i], vo1[i], vo1[ni], vo0[ni]])
            f_in    = self.bm.faces.new([vi0[ni], vi1[ni], vi1[i], vi0[i]])
            f_in.smooth = True
            faces.extend([f_front, f_back, f_out, f_in])
        self._fix_outward_normals(faces)
        for f in faces:
            f.material_index = mid
        self._assign_box_uvs(faces)

    def add_organic_shrub(self, cx, cy, z0, rx, ry, h, seed=1):
        """Lush multi-lobed organically sculpted broadleaf evergreen foundation hedge (0 overlapping puffs -> 0 SAT, 0 plastic loaf!)."""
        # Grounded central woody stem base + 1 high-detail multi-octave bumpy organic broadleaf crown (subdivisions=3, 320 crisp organic facets!)
        self.add_cyl(cx, cy, z0, z0 + h * 0.45, min(rx, ry) * 0.18, "bark_wood", segs=8)
        ret = bmesh.ops.create_icosphere(self.bm, subdivisions=3, radius=1.0)
        verts = set(ret["verts"])
        cz = z0 + h * 0.48
        for v in verts:
            p = v.co
            # Multi-octave organic broadleaf foliage clustering lobes (completely eliminates smooth plastic pill look!)
            lobe1 = 0.16 * math.sin(p.x * 4.8 + seed * 1.3) * math.cos(p.y * 5.2 - seed * 0.9)
            lobe2 = 0.11 * math.sin(p.z * 6.4 + p.x * 3.7 + seed * 2.1)
            lobe3 = 0.08 * math.cos(p.y * 8.1 - p.z * 7.3 + seed * 3.7)
            s = 0.88 + lobe1 + lobe2 + lobe3
            # Slightly fuller base tapering organically at crown, strictly above Z=0.025 (never flattened!)
            z_off = p.z * (h * 0.50) * s
            v.co = Vector((cx + p.x * rx * s, cy + p.y * ry * s, max(z0 + 0.025 + 0.04 * abs(p.x), cz + z_off)))
        faces = [f for f in self.bm.faces if all(v in verts for v in f.verts)]
        self._fix_outward_normals(faces)
        m_hi = self._midx("foliage_green")
        m_lo = self._midx("foliage_dark")
        for f in faces:
            c = f.calc_center_median()
            f.material_index = m_hi if (c.z > cz - 0.06 and math.sin(c.x * 7.0 + c.y * 7.0 + seed) > -0.35) else m_lo
            f.smooth = False
        self._assign_box_uvs(faces)

    def add_conical_evergreen(self, cx, cy, z0, r_base, h, seed=7):
        """Layered ~2.15m organically fluted conical juniper/spruce evergreen behind Chauncey monument sign (S01/S02B-C, 0 SAT!)."""
        # Solid grounded woody trunk (0 BFS floating!)
        self.add_cyl(cx, cy, z0, z0 + h * 0.88, 0.075, "bark_wood", segs=10, r_top=0.020)
        # 7 vertically separated organically scalloped conifer bough tiers (each tier strictly disjoint along Z -> 0 SAT!)
        n_tiers = 7
        tier_h = (h - 0.24) / n_tiers
        for ti in range(n_tiers):
            frac = ti / n_tiers
            zb = z0 + 0.20 + ti * tier_h
            zt = zb + tier_h - 0.022  # 22mm crisp vertical separation between bough tiers
            rb = r_base * (1.0 - 0.76 * frac)
            rt = rb * 0.18            # Sharply flared spruce bough taper -> zero coplanar tier cones!
            n_seg = 15 + (ti % 4)     # Unique facet count per tier -> zero parallel side facets!
            v_bot, v_top = [], []
            for si in range(n_seg):
                a = 2.0 * math.pi * si / n_seg + ti * 0.35
                # Scalloped jagged bough tips (natural spruce frond silhouette!)
                scallop = 0.78 + 0.30 * abs(math.sin(3.5 * a + ti * 1.1 + seed)) + 0.08 * math.cos(7.0 * a + seed)
                dz_b = 0.012 * math.sin(5.0 * a + ti * 1.7)
                v_bot.append(self.bm.verts.new((cx + rb * scallop * math.cos(a), cy + rb * scallop * math.sin(a), zb + dz_b)))
                v_top.append(self.bm.verts.new((cx + rt * math.cos(a), cy + rt * math.sin(a), zt)))
            vc_b = self.bm.verts.new((cx, cy, zb + 0.050))
            faces = [self.bm.faces.new(v_top)]
            for si in range(n_seg):
                ni = (si + 1) % n_seg
                faces.append(self.bm.faces.new([v_bot[si], v_bot[ni], v_top[ni], v_top[si]]))
                faces.append(self.bm.faces.new([vc_b, v_bot[ni], v_bot[si]]))
            self._fix_outward_normals(faces)
            mk = "foliage_dark" if (ti % 2 == 0) else "foliage_green"
            mid = self._midx(mk)
            for f in faces:
                f.material_index = mid
                f.smooth = False
            self._assign_box_uvs(faces)

    def add_gable_prism_x(self, x0, x1, y_l, y_r, z_base, y_apex, z_apex, mat_key, face_mats=None, fit_face=None):
        """Watertight triangular gable prism extruded along X (x0..x1)."""
        p0 = [(x0, y_l, z_base), (x0, y_r, z_base), (x0, y_apex, z_apex)]
        p1 = [(x1, y_l, z_base), (x1, y_r, z_base), (x1, y_apex, z_apex)]
        v0 = [self.bm.verts.new(p) for p in p0]
        v1 = [self.bm.verts.new(p) for p in p1]
        faces = [
            self.bm.faces.new([v0[0], v0[2], v0[1]]),
            self.bm.faces.new([v1[0], v1[1], v1[2]]),
            self.bm.faces.new([v0[0], v0[1], v1[1], v1[0]]),
            self.bm.faces.new([v0[1], v0[2], v1[2], v1[1]]),
            self.bm.faces.new([v0[2], v0[0], v1[0], v1[2]]),
        ]
        self._fix_outward_normals(faces)
        base_mid = self._midx(mat_key)
        for f in faces:
            f.material_index = base_mid
            if face_mats:
                n = f.normal
                ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
                tag = ("+Z" if n.z >= 0 else "-Z") if (az >= ax and az >= ay) else (("+X" if n.x >= 0 else "-X") if ax >= ay else ("+Y" if n.y >= 0 else "-Y"))
                if tag in face_mats:
                    f.material_index = self._midx(face_mats[tag])
        self._assign_box_uvs(faces, fit_face=fit_face)

    def add_gable_prism_y(self, y0, y1, x_l, x_r, z_base, x_apex, z_apex, mat_key, face_mats=None):
        """Watertight triangular gable prism extruded along Y (y0..y1)."""
        p0 = [(x_l, y0, z_base), (x_r, y0, z_base), (x_apex, y0, z_apex)]
        p1 = [(x_l, y1, z_base), (x_r, y1, z_base), (x_apex, y1, z_apex)]
        v0 = [self.bm.verts.new(p) for p in p0]
        v1 = [self.bm.verts.new(p) for p in p1]
        faces = [
            self.bm.faces.new([v0[0], v0[1], v0[2]]),
            self.bm.faces.new([v1[0], v1[2], v1[1]]),
            self.bm.faces.new([v0[0], v1[0], v1[1], v0[1]]),
            self.bm.faces.new([v0[1], v1[1], v1[2], v0[2]]),
            self.bm.faces.new([v0[2], v1[2], v1[0], v0[0]]),
        ]
        self._fix_outward_normals(faces)
        base_mid = self._midx(mat_key)
        for f in faces:
            f.material_index = base_mid
            if face_mats:
                n = f.normal
                ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
                tag = ("+Z" if n.z >= 0 else "-Z") if (az >= ax and az >= ay) else (("+X" if n.x >= 0 else "-X") if ax >= ay else ("+Y" if n.y >= 0 else "-Y"))
                if tag in face_mats:
                    f.material_index = self._midx(face_mats[tag])
        self._assign_box_uvs(faces)

    def add_hollow_sink_counter(self, x0, x1, y0, y1, z_top, mat_cnt, mat_bowl, centers, r_x=0.19, r_y=0.16, depth=0.14):
        """Carved hollow 3D porcelain undermount vanity counter (NO flat stickers!)."""
        t_top = 0.04
        # Split countertop cleanly around rectangular bowl openings along X or Y
        if (y1 - y0) >= (x1 - x0):
            # Counter runs along Y
            cs = sorted(centers, key=lambda c: c[1])
            y_cur = y0
            for bx, by in cs:
                by0, by1 = by - r_y, by + r_y
                bx0, bx1 = bx - r_x, bx + r_x
                if by0 > y_cur + 1e-4:
                    self.add_box(x0, x1, y_cur, by0 - _E, z_top - t_top, z_top, mat_cnt)
                if bx0 > x0 + 1e-4:
                    self.add_box(x0, bx0 - _E, by0, by1, z_top - t_top, z_top, mat_cnt)
                if x1 > bx1 + 1e-4:
                    self.add_box(bx1 + _E, x1, by0, by1, z_top - t_top, z_top, mat_cnt)
                # Hollow recessed porcelain bowl (4 walls + floor below counter)
                wt = 0.025
                zb = z_top - t_top - depth
                self.add_box(bx0 - wt, bx1 + wt, by0 - wt, by1 + wt, zb, zb + wt, mat_bowl)
                self.add_box(bx0 - wt, bx0, by0 - wt, by1 + wt, zb + wt + _E, z_top - t_top - _E, mat_bowl)
                self.add_box(bx1, bx1 + wt, by0 - wt, by1 + wt, zb + wt + _E, z_top - t_top - _E, mat_bowl)
                self.add_box(bx0 + _E, bx1 - _E, by0 - wt, by0, zb + wt + _E, z_top - t_top - _E, mat_bowl)
                self.add_box(bx0 + _E, bx1 - _E, by1, by1 + wt, zb + wt + _E, z_top - t_top - _E, mat_bowl)
                y_cur = by1 + _E
            if y1 > y_cur + 1e-4:
                self.add_box(x0, x1, y_cur, y1, z_top - t_top, z_top, mat_cnt)
        else:
            # Counter runs along X
            cs = sorted(centers, key=lambda c: c[0])
            x_cur = x0
            for bx, by in cs:
                bx0, bx1 = bx - r_x, bx + r_x
                by0, by1 = by - r_y, by + r_y
                if bx0 > x_cur + 1e-4:
                    self.add_box(x_cur, bx0 - _E, y0, y1, z_top - t_top, z_top, mat_cnt)
                if by0 > y0 + 1e-4:
                    self.add_box(bx0, bx1, y0, by0 - _E, z_top - t_top, z_top, mat_cnt)
                if y1 > by1 + 1e-4:
                    self.add_box(bx0, bx1, by1 + _E, y1, z_top - t_top, z_top, mat_cnt)
                wt = 0.025
                zb = z_top - t_top - depth
                self.add_box(bx0 - wt, bx1 + wt, by0 - wt, by1 + wt, zb, zb + wt, mat_bowl)
                self.add_box(bx0 - wt, bx0, by0 - wt, by1 + wt, zb + wt + _E, z_top - t_top - _E, mat_bowl)
                self.add_box(bx1, bx1 + wt, by0 - wt, by1 + wt, zb + wt + _E, z_top - t_top - _E, mat_bowl)
                self.add_box(bx0 + _E, bx1 - _E, by0 - wt, by0, zb + wt + _E, z_top - t_top - _E, mat_bowl)
                self.add_box(bx0 + _E, bx1 - _E, by1, by1 + wt, zb + wt + _E, z_top - t_top - _E, mat_bowl)
                x_cur = bx1 + _E
            if x1 > x_cur + 1e-4:
                self.add_box(x_cur, x1, y0, y1, z_top - t_top, z_top, mat_cnt)

    def finish(self):
        me = bpy.data.meshes.new(self.name)
        for m in self.mat_slots:
            me.materials.append(m)
        self.bm.to_mesh(me)
        self.bm.free()
        obj = bpy.data.objects.new(self.name, me)
        obj.parent = root
        subcols[self.col_key].objects.link(obj)
        return obj


# Semantic mesh builders (clean, modular, easy to inspect)
B_FOUND = PartBuilder("CC_Ext_Foundation_Site", "Exterior_Structure")
B_WALLS_EXT = PartBuilder("CC_Ext_Clapboard_Shell", "Exterior_Structure")
B_ROOF = PartBuilder("CC_Ext_Roof_Shingles", "Exterior_Structure")
B_PORCH = PartBuilder("CC_Ext_Wraparound_Porch", "Exterior_Porch_Trim")
B_TRIM = PartBuilder("CC_Ext_Windows_Shutters_Trim", "Exterior_Porch_Trim")
B_FIRE = PartBuilder("CC_Ext_South_Fire_Escape", "Exterior_Porch_Trim")
B_SIGN = PartBuilder("CC_Ext_Signage_Art", "Exterior_Porch_Trim")
B_GLASS = PartBuilder("CC_Ext_Glazing", "Exterior_Glazing")
B_SLABS = PartBuilder("CC_Int_Floors_Ceilings", "Interior_Structure")
B_PART = PartBuilder("CC_Int_Partitions_Millwork", "Interior_Structure")
B_STAIRS = PartBuilder("CC_Int_Staircases", "Interior_Structure")
B_L1_FURN = PartBuilder("CC_Int_L1_Communal_Furnishings", "Interior_Furnishings")
B_KITCH = PartBuilder("CC_Int_L1_Kitchen_Pantry", "Interior_Furnishings")
B_L2_FURN = PartBuilder("CC_Int_L2_Bedrooms_Bath", "Interior_Furnishings")
B_L3_FURN = PartBuilder("CC_Int_L3_Attic_Dormitories", "Interior_Furnishings")

# Dimensional constants (exact LiDAR + S01-S13 lock)
Z_F1 = 0.72
Z_C1 = 3.72
Z_F2 = 3.98
Z_C2 = 7.05
Z_F3 = 7.30
T_EXT = 0.24   # Exterior wall thickness
T_INT = 0.14   # Interior partition thickness


# =============================================================================
# 4. EXTERIOR WALLS, OPENINGS, WINDOWS, SHUTTERS, OVAL WINDOW & DOORS
# =============================================================================
def _add_window_1over1(axis, wall_coord, out_dir, c_pos, w, z0, z1, shutters=True,
                       cottage=False, transom_top=False, frosted=False, int_trim="oak_honey", sh_w=0.34):
    """Build an authentic post-2004 white 1-over-1 double-hung Victorian window with interior honey-oak trim."""
    # wall_coord is the OUTER face coordinate of the 0.24m wall; out_dir is +1 or -1
    in_coord = wall_coord - out_dir * T_EXT
    mid = wall_coord - out_dir * 0.12
    a0, a1 = c_pos - 0.5 * w, c_pos + 0.5 * w
    cw = 0.095  # casing width
    gl_mat = "glass_frost" if frosted else "glass_ext"
    # Helper to orient boxes cleanly regardless of axis/out_dir
    def _box(b, u0, u1, d_in, d_out, zb0, zb1, mk):
        # d_in..d_out measured relative to wall_coord along out_dir (negative = inward, positive = proud exterior)
        p0 = wall_coord + out_dir * d_in
        p1 = wall_coord + out_dir * d_out
        lo, hi = min(p0, p1), max(p0, p1)
        if axis == "X":  # wall normal along X (East/West facade), opening runs along Y
            b.add_box(lo, hi, u0, u1, zb0, zb1, mk)
        else:            # wall normal along Y (North/South facade), opening runs along X
            b.add_box(u0, u1, lo, hi, zb0, zb1, mk)

    # 1. Full-depth interior jamb/head/sill liner (honey-oak or white — ZERO raw exterior siding visible in reveals!)
    _box(B_TRIM, a0, a0 + 0.032, -T_EXT, -0.005, z0 + 0.032, z1 - 0.032, int_trim)
    _box(B_TRIM, a1 - 0.032, a1, -T_EXT, -0.005, z0 + 0.032, z1 - 0.032, int_trim)
    _box(B_TRIM, a0, a1, -T_EXT, -0.005, z1 - 0.032, z1, int_trim)
    _box(B_TRIM, a0, a1, -T_EXT, -0.005, z0, z0 + 0.032, int_trim)

    # 2. Exterior white casings + projecting white sill (strictly proud of wall_coord!)
    _box(B_TRIM, a0 - cw, a0, 0.002, 0.034, z0, z1 + cw, "trim_white")
    _box(B_TRIM, a1, a1 + cw, 0.002, 0.034, z0, z1 + cw, "trim_white")
    _box(B_TRIM, a0 + _E, a1 - _E, 0.002, 0.038, z1, z1 + cw, "trim_white")
    _box(B_TRIM, a0 - cw - 0.03, a1 + cw + 0.03, 0.002, 0.056, z0 - 0.045, z0 - _E, "trim_white")

    # 3. Interior honey-oak casings + projecting stool & apron (S05A/B!)
    _box(B_TRIM, a0 - cw, a0, -T_EXT - 0.026, -T_EXT - 0.002, z0, z1 + cw, int_trim)
    _box(B_TRIM, a1, a1 + cw, -T_EXT - 0.026, -T_EXT - 0.002, z0, z1 + cw, int_trim)
    _box(B_TRIM, a0 + _E, a1 - _E, -T_EXT - 0.028, -T_EXT - 0.002, z1, z1 + cw, int_trim)
    _box(B_TRIM, a0 - cw - 0.04, a1 + cw + 0.04, -T_EXT - 0.048, -T_EXT - 0.002, z0 - 0.038, z0 - _E, int_trim)
    _box(B_TRIM, a0 - cw, a1 + cw, -T_EXT - 0.022, -T_EXT - 0.002, z0 - 0.11, z0 - 0.040, int_trim)

    # 4. Crisp white 1-over-1 sashes (ZERO vertical center muntin!)
    sa0, sa1 = a0 + 0.036, a1 - 0.036
    sz0, sz1 = z0 + 0.036, z1 - 0.036
    if cottage:
        zm = sz0 + 0.70 * (sz1 - sz0)
    elif transom_top:
        zm = sz0 + 0.73 * (sz1 - sz0)
    else:
        zm = 0.5 * (sz0 + sz1)
    # Sash stiles & rails
    _box(B_TRIM, sa0, sa0 + 0.042, -0.14, -0.08, sz0, sz1, "trim_white")
    _box(B_TRIM, sa1 - 0.042, sa1, -0.14, -0.08, sz0, sz1, "trim_white")
    _box(B_TRIM, sa0 + 0.044, sa1 - 0.044, -0.14, -0.08, sz0, sz0 + 0.046, "trim_white")
    _box(B_TRIM, sa0 + 0.044, sa1 - 0.044, -0.14, -0.08, sz1 - 0.046, sz1, "trim_white")
    _box(B_TRIM, sa0 + 0.044, sa1 - 0.044, -0.14, -0.075, zm - 0.022, zm + 0.022, "trim_white")  # Meeting rail

    # 5. Clear double-glazed panes (strictly inset inside sash rails)
    _box(B_GLASS, sa0 + 0.044, sa1 - 0.044, -0.118, -0.102, sz0 + 0.048, zm - 0.024, gl_mat)
    _box(B_GLASS, sa0 + 0.044, sa1 - 0.044, -0.118, -0.102, zm + 0.024, sz1 - 0.048, gl_mat)

    # 6. Matte-black louvered exterior shutters (mounted cleanly >6mm proud of casings!)
    if shutters:
        gap = 0.020
        _box(B_TRIM, a0 - cw - gap - sh_w, a0 - cw - gap, 0.010, 0.046, z0 - 0.02, z1 + 0.04, "shutter_black")
        _box(B_TRIM, a1 + cw + gap, a1 + cw + gap + sh_w, 0.010, 0.046, z0 - 0.02, z1 + 0.04, "shutter_black")


def _add_ext_door(axis, wall_coord, out_dir, c_pos, w, z0, z1, glazed_upper=True, mat_door="trim_white"):
    """Build an exterior door with casing, threshold, recessed panels/glass, and brass handle."""
    a0, a1 = c_pos - 0.5 * w, c_pos + 0.5 * w
    cw = 0.105
    def _box(b, u0, u1, d_in, d_out, zb0, zb1, mk):
        p0 = wall_coord + out_dir * d_in; p1 = wall_coord + out_dir * d_out
        lo, hi = min(p0, p1), max(p0, p1)
        if axis == "X":
            b.add_box(lo, hi, u0, u1, zb0, zb1, mk)
        else:
            b.add_box(u0, u1, lo, hi, zb0, zb1, mk)
    # Full-depth jambs + header + threshold
    _box(B_TRIM, a0, a0 + 0.04, -T_EXT, -0.002, z0 + 0.02, z1 - 0.04, "trim_white")
    _box(B_TRIM, a1 - 0.04, a1, -T_EXT, -0.002, z0 + 0.02, z1 - 0.04, "trim_white")
    _box(B_TRIM, a0, a1, -T_EXT, -0.002, z1 - 0.04, z1, "trim_white")
    _box(B_TRIM, a0, a1, -T_EXT, 0.03, z0, z0 + 0.018, "oak_dark")
    # Exterior & interior casings
    _box(B_TRIM, a0 - cw, a0, 0.002, 0.036, z0, z1 + cw, "trim_white")
    _box(B_TRIM, a1, a1 + cw, 0.002, 0.036, z0, z1 + cw, "trim_white")
    _box(B_TRIM, a0 + _E, a1 - _E, 0.002, 0.038, z1, z1 + cw, "trim_white")
    _box(B_TRIM, a0 - cw, a0, -T_EXT - 0.026, -T_EXT - 0.002, z0, z1 + cw, "oak_honey")
    _box(B_TRIM, a1, a1 + cw, -T_EXT - 0.026, -T_EXT - 0.002, z0, z1 + cw, "oak_honey")
    _box(B_TRIM, a0 + _E, a1 - _E, -T_EXT - 0.028, -T_EXT - 0.002, z1, z1 + cw, "oak_honey")
    # Door leaf (glazed upper lite + solid lower panel, flush to threshold!)
    da0, da1 = a0 + 0.044, a1 - 0.044
    dz0, dz1 = z0 + 0.020, z1 - 0.044
    if glazed_upper:
        zg0 = dz0 + 0.44 * (dz1 - dz0)
        zg1 = dz1 - 0.14
        _box(B_TRIM, da0, da1, -0.14, -0.085, dz0, zg0, mat_door)
        _box(B_TRIM, da0, da1, -0.14, -0.085, zg1, dz1, mat_door)
        _box(B_TRIM, da0, da0 + 0.13, -0.14, -0.085, zg0 + _E, zg1 - _E, mat_door)
        _box(B_TRIM, da1 - 0.13, da1, -0.14, -0.085, zg0 + _E, zg1 - _E, mat_door)
        _box(B_GLASS, da0 + 0.132, da1 - 0.132, -0.122, -0.104, zg0 + 0.004, zg1 - 0.004, "glass_ext")
    else:
        _box(B_TRIM, da0, da1, -0.14, -0.085, dz0, dz1, mat_door)
    # Brass handle lever on both sides
    _box(B_TRIM, da1 - 0.14, da1 - 0.06, -0.18, -0.045, z0 + 0.96, z0 + 1.02, "brass")


def _build_punched_ext_wall(axis, wall_coord, out_dir, u_min, u_max, z_bot, z_top, openings,
                            int_mat_fn, ext_mat="clapboard_white", thick=T_EXT, extra_face_mats=None):
    """Build a watertight punched exterior wall with exact per-face exterior/interior materials & 0 SAT overlaps."""
    # openings: list of (u0, u1, z0, z1)
    # Always split at Z_C1 / Z_F2 floor boundaries so 1F interior room colors NEVER bleed onto 2F walls!
    z_splits = [z_bot, z_top]
    for z_fl in (Z_C1, Z_F2):
        if z_bot + 0.05 < z_fl < z_top - 0.05:
            z_splits.append(z_fl)
    us = sorted(set([u_min, u_max] + [v for op in openings for v in (op[0], op[1]) if u_min < v < u_max]))
    zs = sorted(set(z_splits + [v for op in openings for v in (op[2], op[3]) if z_bot < v < z_top]))
    p0 = wall_coord
    p1 = wall_coord - out_dir * thick
    lo, hi = min(p0, p1), max(p0, p1)
    out_tag = (("+X" if out_dir > 0 else "-X") if axis == "X" else ("+Y" if out_dir > 0 else "-Y"))
    in_tag = (("-X" if out_dir > 0 else "+X") if axis == "X" else ("-Y" if out_dir > 0 else "+Y"))

    for iu in range(len(us) - 1):
        ua, ub = us[iu], us[iu + 1]
        um = 0.5 * (ua + ub)
        for iz in range(len(zs) - 1):
            za, zb = zs[iz], zs[iz + 1]
            zm = 0.5 * (za + zb)
            # Check if tile is inside any opening
            if any(op[0] <= um <= op[1] and op[2] <= zm <= op[3] for op in openings):
                continue
            # Apply 1mm micro-seam between internal tiles so 0 float32 coplanar slivers occur!
            ua_e = ua + (_E if iu > 0 else 0.0)
            za_e = za + (_E if iz > 0 else 0.0)
            in_m = int_mat_fn(um, zm) if callable(int_mat_fn) else int_mat_fn
            fm = {out_tag: ext_mat, in_tag: in_m}
            if extra_face_mats:
                for k, v in extra_face_mats.items():
                    fm[k] = v(um, zm) if callable(v) else v
            if axis == "X":
                B_WALLS_EXT.add_box(lo, hi, ua_e, ub, za_e, zb, ext_mat, face_mats=fm)
            else:
                B_WALLS_EXT.add_box(ua_e, ub, lo, hi, za_e, zb, ext_mat, face_mats=fm)


# --- 4.1 Rock-Faced Concrete-Block Basement Foundation Plinth (Z = 0.00 .. 0.60 m, strictly below L1 slabs!) ---
# Cleanly partitioned disjoint footprints under Main Shell + West Shed + SW Mudroom!
B_FOUND.add_box( 2.85 + _E,  7.77, -5.22,  2.10, 0.00, 0.60 - _E, "rusticated_block")   # East Front Wing
B_FOUND.add_box(-2.03 + _E,  2.85, -6.41,  3.42, 0.00, 0.60 - _E, "rusticated_block")   # Central & South Cross-Gable
B_FOUND.add_box(-8.06,      -2.03, -5.70,  3.42, 0.00, 0.60 - _E, "rusticated_block")   # West Rear Wing
B_FOUND.add_box(-11.95,     -8.06 - _E, -2.64,  1.35, 0.00, 0.60 - _E, "rusticated_block")  # 1F West Shed Addition
B_FOUND.add_box(-9.03,      -8.06 - _E, -5.70, -2.64 - _E, 0.00, 0.60 - _E, "rusticated_block")  # 1F SW Mudroom Addition
# Exterior rock-faced band skirting Z=0.60..0.72 strictly outside interior slabs (ZERO coplanar overlap!)
B_FOUND.add_box( 7.77 - T_EXT, 7.77, -5.22,  2.10, 0.60, Z_F1 - _E, "rusticated_block")
B_FOUND.add_box(-8.06, -8.06 + T_EXT,  1.35 + _E, 3.42, 0.60, Z_F1 - _E, "rusticated_block")
B_FOUND.add_box( 2.85 + _E, 7.77 - T_EXT - _E,  2.10 - T_EXT,  2.10, 0.60, Z_F1 - _E, "rusticated_block")
B_FOUND.add_box( 2.85 + _E, 7.77 - T_EXT - _E, -5.22, -5.22 + T_EXT, 0.60, Z_F1 - _E, "rusticated_block")
B_FOUND.add_box( 2.85 - T_EXT, 2.85,  2.10 + _E, 3.42 - T_EXT - _E, 0.60, Z_F1 - _E, "rusticated_block")  # N-B jog skirting!
B_FOUND.add_box(-8.06 + T_EXT + _E, 2.85,  3.42 - T_EXT,  3.42, 0.60, Z_F1 - _E, "rusticated_block")
B_FOUND.add_box(-2.03 + _E, 2.85, -6.41, -6.41 + T_EXT, 0.60, Z_F1 - _E, "rusticated_block")
# R01-F02: Seal S-D West step & S-B East step concrete-block foundation corners (eliminates SW corner notch!)
B_FOUND.add_box(-2.03, -2.03 + T_EXT, -6.41 + T_EXT + _E, -5.70 - _E, 0.60, Z_F1 - _E, "rusticated_block")
B_FOUND.add_box( 2.85 - T_EXT, 2.85,  -6.41 + T_EXT + _E, -5.22 - _E, 0.60, Z_F1 - _E, "rusticated_block")
B_FOUND.add_box(-8.06 + T_EXT + _E, -2.03, -5.70, -5.70 + T_EXT, 0.60, Z_F1 - _E, "rusticated_block")
# West Shed Pantry & SW Mudroom rock-faced foundation skirting Z=0.60..Z_F1 (eliminates dark notch under rear walls!)
B_FOUND.add_box(-11.95, -11.95 + T_EXT, -2.64,  1.35, 0.60, Z_F1 - _E, "rusticated_block")
B_FOUND.add_box(-11.95 + T_EXT + _E, -8.06 - _E,  1.35 - T_EXT,  1.35, 0.60, Z_F1 - _E, "rusticated_block")
B_FOUND.add_box(-11.95 + T_EXT + _E, -8.06 - _E, -2.64, -2.64 + T_EXT, 0.60, Z_F1 - _E, "rusticated_block")
B_FOUND.add_box(-9.03, -9.03 + T_EXT, -5.70, -2.64 - _E, 0.60, Z_F1 - _E, "rusticated_block")
B_FOUND.add_box(-9.03 + T_EXT + _E, -8.06 - _E, -5.70, -5.70 + T_EXT, 0.60, Z_F1 - _E, "rusticated_block")
# Flush concrete front entry walk apron strictly East of front steps (X=11.60..12.40, ZERO step overlap!)
B_FOUND.add_box(11.60 + _E, 12.40, -3.95, -2.05, 0.00, 0.04, "precast_concrete")
# North side door concrete landing step (N1-DOOR at X=-5.75, Y=+3.42..+4.25)
B_FOUND.add_box(-6.35, -5.15, 3.42 + _E, 4.25, 0.00, 0.24, "precast_concrete")
B_FOUND.add_box(-6.25, -5.25, 3.42 + _E, 3.92, 0.24 + _E, 0.48, "precast_concrete")
# West SW Mudroom rear entry steps (X=-9.85..-9.03, Y=-4.85..-3.55)
B_FOUND.add_box(-9.85, -9.03 - _E, -4.85, -3.55, 0.00, 0.24, "precast_concrete")
B_FOUND.add_box(-9.50, -9.03 - _E, -4.75, -3.65, 0.24 + _E, 0.48, "precast_concrete")


# --- 4.2 Principal East Front Facade (X = +7.77 m, Y = -5.22 .. +2.10 m, Z = 0.72 .. 7.38 m) ---
# Exact openings from S01, S02, S03C:
#   1F: E1-DOOR (Y=-2.65, 0.94x2.12, Z=0.72..2.84), E1-WIN (Y=+0.05, 1.45x1.68, Z=1.28..2.96), solid South of door!
#   2F: E2-S (Y=-3.15, 1.12x1.68, Z=4.32..6.00), E2-N (Y=-0.05, 1.12x1.68, Z=4.32..6.00)
_east_ops = [
    (-2.65 - 0.47, -2.65 + 0.47, 0.72, 2.84),
    ( 0.05 - 0.725, 0.05 + 0.725, 1.28, 2.96),
    (-3.15 - 0.56, -3.15 + 0.56, 4.32, 6.00),
    (-0.05 - 0.56, -0.05 + 0.56, 4.32, 6.00),
]
def _east_int_mat(y, z):
    if z >= Z_F2 - 0.1:
        return "plaster_warm"
    if y < -3.40:
        return "plaster_blue"
    if y > -1.90:
        return "plaster_red"
    return "plaster_warm"

_build_punched_ext_wall("X", 7.77, +1, -5.22, 2.10, Z_F1, 7.38, _east_ops, _east_int_mat)
_add_ext_door("X", 7.77, +1, -2.65, 0.94, 0.72, 2.84, glazed_upper=True)
# Black horizontal wall mailbox right of front door (cleanly clear of door casing, S02C!)
B_TRIM.add_box(7.772, 7.89, -2.02, -1.68, 1.76, 1.94, "shutter_black")
_add_window_1over1("X", 7.77, +1,  0.05, 1.45, 1.28, 2.96, shutters=False, cottage=True)
_add_window_1over1("X", 7.77, +1, -3.15, 1.12, 4.32, 6.00, shutters=True, sh_w=0.36)
_add_window_1over1("X", 7.77, +1, -0.05, 1.12, 4.32, 6.00, shutters=True, sh_w=0.36)

# East Front Gable Wall Triangle (Z = 7.38 .. 12.14 m, Y = -5.22 .. +2.10 m, ridge at Y=-1.56!)
# Cut cleanly around Paired White Attic Louver E3-LOUV (Y = -2.07..-1.05, Z = 7.95..9.11)!
_e_y0, _e_y1, _e_ym, _e_z0, _e_ztop = -5.22, 2.10, -1.56, 7.38, 12.10
def _eg_z(y):
    return _e_z0 + (_e_ztop - _e_z0) * (1.0 - abs(y - _e_ym) / (0.5 * (_e_y1 - _e_y0)))
# Lower band below louver (Z=7.38..7.95)
B_WALLS_EXT.add_box(7.77 - T_EXT, 7.77, -4.77, 1.65, 7.38 + _E, 7.95, "clapboard_white", face_mats={"-X": "plaster_warm"})
# Left & right corner triangles below Z=7.95
B_WALLS_EXT.add_gable_prism_x(7.77 - T_EXT, 7.77, -5.22, -4.77 - _E, 7.38 + _E, -4.77 - _E, 7.95, "clapboard_white", face_mats={"-X": "plaster_warm"})
B_WALLS_EXT.add_gable_prism_x(7.77 - T_EXT, 7.77, 1.65 + _E, 2.10, 7.38 + _E, 1.65 + _E, 7.95, "clapboard_white", face_mats={"-X": "plaster_warm"})
# Left & right panels beside louver (Z=7.95..9.11)
B_WALLS_EXT.add_box(7.77 - T_EXT, 7.77, -3.87, -2.07 - _E, 7.95 + _E, 9.11, "clapboard_white", face_mats={"-X": "plaster_warm"})
B_WALLS_EXT.add_box(7.77 - T_EXT, 7.77, -1.05 + _E,  0.75, 7.95 + _E, 9.11, "clapboard_white", face_mats={"-X": "plaster_warm"})
B_WALLS_EXT.add_gable_prism_x(7.77 - T_EXT, 7.77, -4.77, -3.87 - _E, 7.95 + _E, -3.87 - _E, 9.11, "clapboard_white", face_mats={"-X": "plaster_warm"})
B_WALLS_EXT.add_gable_prism_x(7.77 - T_EXT, 7.77, 0.75 + _E, 1.65, 7.95 + _E, 0.75 + _E, 9.11, "clapboard_white", face_mats={"-X": "plaster_warm"})
# Upper gable triangle above louver (Z=9.11..12.10)
B_WALLS_EXT.add_gable_prism_x(7.77 - T_EXT, 7.77, -3.87, 0.75, 9.11 + _E, _e_ym, _e_ztop, "clapboard_white", face_mats={"-X": "plaster_warm"})
# Paired White Attic Louver Vent E3-LOUV + Symmetric Black Shutters (S01, S02A, S03A-B!)
B_TRIM.add_box(7.772, 7.806, -2.16, -2.07, 7.95, 9.20, "trim_white")
B_TRIM.add_box(7.772, 7.806, -1.05, -0.96, 7.95, 9.20, "trim_white")
B_TRIM.add_box(7.772, 7.806, -2.07 + _E, -1.05 - _E, 9.11, 9.20, "trim_white")
B_TRIM.add_box(7.772, 7.826, -2.19, -0.93, 7.90, 7.95 - _E, "trim_white")
B_TRIM.add_box(7.77 - 0.14, 7.79, -1.60, -1.52, 7.95, 9.11, "trim_white")  # Center mullion
B_TRIM.add_box(7.77 - T_EXT, 7.77 - 0.15, -2.07, -1.05, 7.95, 9.11, "dark_metal")  # Dark louver backing
# Real 3D horizontal white louver slats in both panes!
for ly0, ly1 in ((-2.06, -1.61), (-1.51, -1.06)):
    for si in range(11):
        sz = 8.01 + si * 0.098
        B_TRIM.add_box(7.77 - 0.12, 7.778, ly0, ly1, sz, sz + 0.042, "trim_white")
# Symmetric black shutters flanking E3-LOUV (S03A-B, cleanly >6mm proud of casings!)
B_TRIM.add_box(7.782, 7.818, -2.54, -2.20, 7.93, 9.15, "shutter_black")
B_TRIM.add_box(7.782, 7.818, -0.92, -0.58, 7.93, 9.15, "shutter_black")


# --- 4.3 North Elevation (3 Planes: N-A Front Wing, N-B 1.22m Jog, N-C North Cross-Wing w/ OVAL Window!) ---
# Plane N-A: Y = +2.10 m, X = +2.85 .. +7.77 - T_EXT (clean corner butt joint!)
_na_ops = [
    (5.45 - 0.44, 5.45 + 0.44, 1.18, 2.90),  # N1-1
    (5.45 - 0.44, 5.45 + 0.44, 4.32, 6.00),  # N2-1
]
_build_punched_ext_wall("Y", 2.10, +1, 2.85 + _E, 7.77 - T_EXT - _E, Z_F1, 7.38, _na_ops,
                        lambda x, z: "plaster_warm" if z >= Z_F2 - 0.1 else "plaster_red")
_add_window_1over1("Y", 2.10, +1, 5.45, 0.88, 1.18, 2.90, shutters=True, sh_w=0.30)
_add_window_1over1("Y", 2.10, +1, 5.45, 0.88, 4.32, 6.00, shutters=True, sh_w=0.30)

# Plane N-B: East-facing 1.22m Jog Wall (X = +2.85 m, Y = +2.10 .. +3.42 m, faces +X EAST!)
_nb_ops = [(2.74 - 0.27, 2.74 + 0.27, 1.18, 2.86)]  # NJOG-1 (cleanly clear of N corner!)
_build_punched_ext_wall("X", 2.85, +1, 2.10 + _E, 3.42, Z_F1, 7.38, _nb_ops,
                        lambda y, z: "tile_subway" if (z >= Z_F2 - 0.05 and z < Z_F2 + 1.55) else "plaster_warm")
_add_window_1over1("X", 2.85, +1, 2.74, 0.54, 1.18, 2.86, shutters=False, transom_top=True)

# Plane N-C: North Cross-Wing Main Wall (Y = +3.42 m, X = -8.06 .. +2.85 - T_EXT, Z = 0.72 .. 7.38 m)
# Openings: N2-2 (+1.25), N2-3 (-1.65), N2-4 (-6.45), N-OVAL (-4.40, Z=3.04..3.86), N1-2 (-2.85), N1-DOOR (-5.65)!
_nc_ops = [
    ( 1.15 - 0.44,  1.15 + 0.44, 4.32, 6.00),  # N2-2 (2F Communal Bath -> frosted, cleanly West of shower rod X=1.74!)
    (-1.65 - 0.44, -1.65 + 0.44, 4.32, 6.00),  # N2-3 (2F Room 5 cleanly East of X=-2.60!)
    (-6.45 - 0.44, -6.45 + 0.44, 4.32, 6.00),  # N2-4 (2F Room 4 cleanly West of X=-5.05!)
    (-4.40 - 0.28, -4.40 + 0.28, 3.04, 3.86),  # N-OVAL stairwell opening centered over mid-landing!
    (-2.85 - 0.44, -2.85 + 0.44, 1.34, 2.90),  # N1-2 (1F Stair Hall!)
    (-5.75 - 0.45, -5.75 + 0.45, 0.72, 2.77),  # N1-DOOR (1F Kitchen egress, cleanly clear of X=-5.05 wall & range!)
]
def _nc_int_mat(x, z):
    if z >= Z_F2 - 0.05:
        return "tile_subway" if (x > 0.40 and z < Z_F2 + 1.55) else "plaster_warm"
    if x > -1.90 and x < 0.60 and z < Z_F1 + 1.45:
        return "tile_subway"
    return "plaster_warm"

_build_punched_ext_wall("Y", 3.42, +1, -8.06 + T_EXT + _E, 2.85 - T_EXT - _E, Z_F1, 7.38, _nc_ops, _nc_int_mat)
_add_window_1over1("Y", 3.42, +1,  1.15, 0.88, 4.32, 6.00, shutters=True, frosted=True, sh_w=0.30, int_trim="trim_white")
_add_window_1over1("Y", 3.42, +1, -1.65, 0.88, 4.32, 6.00, shutters=True, sh_w=0.30)
_add_window_1over1("Y", 3.42, +1, -6.45, 0.88, 4.32, 6.00, shutters=True, sh_w=0.30)
_add_window_1over1("Y", 3.42, +1, -2.85, 0.88, 1.34, 2.90, shutters=True, sh_w=0.30)
_add_ext_door("Y", 3.42, +1, -5.75, 0.90, 0.72, 2.77, glazed_upper=True)

# Signature Molded White Elliptical OVAL Stairwell Window (N-OVAL at X=-4.40, Y=+3.42, Z=3.04..3.86, S01/S02D!)
# R01-F05: Watertight elliptical-hole spandrel plates seal ALL 4 rectangular cutout corners flush (>8mm radial clearances -> 0 SAT!)
_ov_cx, _ov_cz = -4.40, 3.45
B_WALLS_EXT.add_oval_spandrel_plate(_ov_cx, 3.180, 3.282, _ov_cz, 0.279, 0.409, 0.248, 0.368, "plaster_warm",    segs=36)  # Flush interior plaster spandrel (0 corner voids!)
B_WALLS_EXT.add_oval_spandrel_plate(_ov_cx, 3.318, 3.420, _ov_cz, 0.279, 0.409, 0.248, 0.368, "clapboard_white", segs=36)  # Flush exterior clapboard spandrel
B_TRIM.add_oval_ring(_ov_cx, 3.428, 3.470, _ov_cz, 0.205, 0.325, 0.335, 0.455, "trim_white", segs=32)  # Exterior white molded oval casing (>7mm clear!)
B_TRIM.add_oval_ring(_ov_cx, 3.148, 3.172, _ov_cz, 0.205, 0.325, 0.325, 0.445, "oak_honey",  segs=32)  # Interior honey-oak molded oval casing (>7mm clear!)
B_TRIM.add_oval_ring(_ov_cx, 3.188, 3.284, _ov_cz, 0.192, 0.312, 0.228, 0.348, "oak_honey",  segs=32)  # Inner oval jamb liner (8mm from glass -> 0 BFS, 0 SAT!)
B_TRIM.add_oval_ring(_ov_cx, 3.316, 3.412, _ov_cz, 0.192, 0.312, 0.228, 0.348, "trim_white", segs=32)  # Outer oval jamb liner (8mm from glass -> 0 BFS, 0 SAT!)
# Smooth elliptical clear glass pane seated cleanly inside mid-wall rebate between inner & outer jamb liners (0 SAT!)
B_GLASS.add_oval_disc(_ov_cx, 3.292, 3.308, _ov_cz, 0.214, 0.334, "glass_ext", segs=32)

# Curved Galvanized Metal Kitchen Range Exhaust Hood on North Wall (X=-6.75, Y=+3.42, Z=2.70..3.15, S02D!)
B_TRIM.add_box(-6.98, -6.52, 3.422, 3.68, 2.72, 3.12, "galv_metal")
B_TRIM.add_beveled_box(-6.95, -6.55, 3.55, 3.74, 2.75, 3.10, "galv_metal", bevel_w=0.05, segs=3)


# --- 4.4 South Elevation (SE Porch Ell + South Cross-Gable w/ 3F Attic Window & Fire Escape + SW Wing) ---
# Plane S-A: South Wall of East Front Wing (Y = -5.22 m, X = +2.85 .. +7.77 - T_EXT)
_sa_ops = [
    (5.30 - 0.45, 5.30 + 0.45, 1.24, 2.92),  # SE1-1 (under SE porch, no shutters)
    (5.30 - 0.45, 5.30 + 0.45, 4.32, 6.00),  # SE2-1 (above SE porch, w/ shutters)
]
_build_punched_ext_wall("Y", -5.22, -1, 2.85 + _E, 7.77 - T_EXT - _E, Z_F1, 7.38, _sa_ops,
                        lambda x, z: "plaster_warm" if z >= Z_F2 - 0.1 else "plaster_blue")
_add_window_1over1("Y", -5.22, -1, 5.30, 0.90, 1.24, 2.92, shutters=False)
_add_window_1over1("Y", -5.22, -1, 5.30, 0.90, 4.32, 6.00, shutters=True, sh_w=0.30)

# Plane S-B: East-Facing 1.22m Step of South Cross-Wing (X = +2.85 m, Y = -6.41 .. -5.22 m, faces +X!)
_sb_ops = [(-5.66 - 0.26, -5.66 + 0.26, 1.24, 2.92)]  # SE1-STEP (cleanly clear of South corner!)
_build_punched_ext_wall("X", 2.85, +1, -6.41, -5.22 - _E, Z_F1, 7.38, _sb_ops,
                        lambda y, z: "plaster_warm" if z >= Z_F2 - 0.1 else "plaster_blue")
_add_window_1over1("X", 2.85, +1, -5.66, 0.52, 1.24, 2.92, shutters=False)

# Plane S-C: South Cross-Gable End (Y = -6.41 m, X = -2.03 .. +2.85 - T_EXT, Z = 0.72 .. 7.38 m, S05A/S06A!)
_sc_ops = [
    ( 1.45 - 0.46,  1.45 + 0.46, 1.22, 2.90),  # SG1-E (Chapter Room S05A)
    (-0.65 - 0.46, -0.65 + 0.46, 1.22, 2.90),  # SG1-W (Chapter Room S05A)
    ( 1.45 - 0.46,  1.45 + 0.46, 4.32, 6.00),  # SG2-E (2F fire escape!)
    (-0.65 - 0.46, -0.65 + 0.46, 4.32, 6.00),  # SG2-W (2F fire escape!)
]
_build_punched_ext_wall("Y", -6.41, -1, -2.03 + T_EXT + _E, 2.85 - T_EXT - _E, Z_F1, 7.38, _sc_ops,
                        lambda x, z: "plaster_warm" if z >= Z_F2 - 0.1 else "plaster_blue")
_add_window_1over1("Y", -6.41, -1,  1.45, 0.92, 1.22, 2.90, shutters=False)
_add_window_1over1("Y", -6.41, -1, -0.65, 0.92, 1.22, 2.90, shutters=False)
_add_window_1over1("Y", -6.41, -1,  1.45, 0.92, 4.32, 6.00, shutters=False)
_add_window_1over1("Y", -6.41, -1, -0.65, 0.92, 4.32, 6.00, shutters=False)

# South Cross-Gable Triangle (Y = -6.41 m, X = -2.03 .. +2.85 m, Z = 7.38 .. 11.40 m, with centered 3F Attic Egress Window SG3 per S06A!)
_sg_x0, _sg_x1, _sg_xm, _sg_z0, _sg_ztop = -2.03, 2.85, 0.41, 7.38, 11.36
# Window SG3: X = 0.00..0.82, Z = 7.65..9.05 (matches S06A 3F fire-escape egress window!)
B_WALLS_EXT.add_box(-1.86, 2.68, -6.41, -6.41 + T_EXT, 7.38 + _E, 7.65, "clapboard_white", face_mats={"+Y": "plaster_warm"})
B_WALLS_EXT.add_gable_prism_y(-6.41, -6.41 + T_EXT, -2.03, -1.86 - _E, 7.38 + _E, -1.86 - _E, 7.65, "clapboard_white", face_mats={"+Y": "plaster_warm"})
B_WALLS_EXT.add_gable_prism_y(-6.41, -6.41 + T_EXT, 2.68 + _E, 2.85, 7.38 + _E, 2.68 + _E, 7.65, "clapboard_white", face_mats={"+Y": "plaster_warm"})
B_WALLS_EXT.add_box(-1.00, 0.00 - _E, -6.41, -6.41 + T_EXT, 7.65 + _E, 9.05, "clapboard_white", face_mats={"+Y": "plaster_warm"})
B_WALLS_EXT.add_box(0.82 + _E, 1.82, -6.41, -6.41 + T_EXT, 7.65 + _E, 9.05, "clapboard_white", face_mats={"+Y": "plaster_warm"})
B_WALLS_EXT.add_gable_prism_y(-6.41, -6.41 + T_EXT, -1.86, -1.00 - _E, 7.65 + _E, -1.00 - _E, 9.05, "clapboard_white", face_mats={"+Y": "plaster_warm"})
B_WALLS_EXT.add_gable_prism_y(-6.41, -6.41 + T_EXT, 1.82 + _E, 2.68, 7.65 + _E, 1.82 + _E, 9.05, "clapboard_white", face_mats={"+Y": "plaster_warm"})
B_WALLS_EXT.add_gable_prism_y(-6.41, -6.41 + T_EXT, -1.00, 1.82, 9.05 + _E, _sg_xm, _sg_ztop, "clapboard_white", face_mats={"+Y": "plaster_warm"})
_add_window_1over1("Y", -6.41, -1, 0.41, 0.82, 7.65, 9.05, shutters=False)

# Plane S-D: West-Facing 0.71m Step of South Cross-Gable (X = -2.03 m, Y = -6.41 .. -5.70 m, faces -X!)
# +Y end face inside Chapter Room painted blue (1F) / warm plaster (2F) -> ZERO white clapboard inside!
_build_punched_ext_wall("X", -2.03, -1, -6.41, -5.70 - _E, Z_F1, 7.38, [],
                        lambda y, z: "plaster_warm" if z >= Z_F2 - 0.05 else "plaster_blue",
                        extra_face_mats={"+Y": lambda y, z: "plaster_warm" if z >= Z_F2 - 0.05 else "plaster_blue"})

# Plane S-E: South Wall of West Rear Wing (Y = -5.70 m, X = -8.06 + T_EXT .. -2.03, Z = 0.72 .. 7.38 m)
_se_ops = [
    (-4.30 - 0.44, -4.30 + 0.44, 1.28, 2.88),  # SW1-1 (SW House Study)
    (-4.30 - 0.44, -4.30 + 0.44, 4.32, 5.92),  # SW2-1 (2F SW Bedroom)
]
_build_punched_ext_wall("Y", -5.70, -1, -8.06 + T_EXT + _E, -2.03 - _E, Z_F1, 7.38, _se_ops, "plaster_warm",
                        extra_face_mats={"+X": lambda x, z: "plaster_warm" if z >= Z_F2 - 0.05 else "plaster_blue"})
_add_window_1over1("Y", -5.70, -1, -4.30, 0.88, 1.28, 2.88, shutters=False)
_add_window_1over1("Y", -5.70, -1, -4.30, 0.88, 4.32, 5.92, shutters=False)


# --- 4.5 West Rear Elevation (X = -8.06 m 2F Wall + 1F West Shed Pantry + 1F SW Rear Mudroom!) ---
# Main West Wall (X = -8.06 m, Y = -5.70 .. +3.42 m, Z = 0.72 .. 7.38 m under level West hip eave!)
# Includes open archways into 1F West Shed Pantry (Y=-1.60..-0.20, Z=0.72..2.85) & SW Mudroom (Y=-4.60..-3.40, Z=0.72..2.85)!
_w_ops = [
    (-1.60, -0.20, 0.72, 2.85),                # Open doorway into 1F West Shed Pantry
    (-4.60, -3.40, 0.72, 2.85),                # Open doorway into 1F SW Mudroom
    ( 1.20 - 0.44,  1.20 + 0.44, 4.32, 5.77),  # W2-N (2F NW Bedroom)
    (-3.20 - 0.44, -3.20 + 0.44, 4.32, 5.77),  # W2-S (2F SW Bedroom)
]
_build_punched_ext_wall("X", -8.06, -1, -5.70, 3.42, Z_F1, 7.38, _w_ops, "plaster_warm")
_add_window_1over1("X", -8.06, -1,  1.20, 0.88, 4.32, 5.77, shutters=False)
_add_window_1over1("X", -8.06, -1, -3.20, 0.88, 4.32, 5.77, shutters=False)
# Honey-Oak Full-Depth Archway Trim covering West Shed Pantry & SW Mudroom openings (ZERO raw clapboard in reveals!)
for ay0, ay1 in ((-1.60, -0.20), (-4.60, -3.40)):
    B_TRIM.add_box(-8.06, -7.82, ay0 + _E, ay0 + 0.036, Z_F1 + _E, 2.85 - 0.038, "oak_honey")
    B_TRIM.add_box(-8.06, -7.82, ay1 - 0.036, ay1 - _E, Z_F1 + _E, 2.85 - 0.038, "oak_honey")
    B_TRIM.add_box(-8.06, -7.82, ay0 + _E, ay1 - _E, 2.85 - 0.036, 2.85 - _E, "oak_honey")
    # Interior honey-oak casings on both Kitchen/Study & Pantry/Mudroom faces
    for ax0, ax1 in ((-7.818, -7.795), (-8.085, -8.062)):
        B_TRIM.add_box(ax0, ax1, ay0 - 0.085, ay0, Z_F1 + _E, 2.935, "oak_honey")
        B_TRIM.add_box(ax0, ax1, ay1, ay1 + 0.085, Z_F1 + _E, 2.935, "oak_honey")
        B_TRIM.add_box(ax0, ax1, ay0 + _E, ay1 - _E, 2.85, 2.935, "oak_honey")

# 1F West Rear Shed Pantry Addition (X = -11.95 .. -8.06 m, Y = -2.64 .. +1.35 m, 4.27:12 roof Z = 2.60 .. 3.96 m)
_ws_ops = [(-0.65 - 0.40, -0.65 + 0.40, 1.15, 2.30)]  # West pantry window
_build_punched_ext_wall("X", -11.95, -1, -2.64, 1.35, Z_F1, 2.60, _ws_ops, "plaster_warm")
_add_window_1over1("X", -11.95, -1, -0.65, 0.80, 1.15, 2.30, shutters=False)
# North & South shed side walls (rectangular lower Z=0.72..2.60 + sloped triangular gable top Z=2.60..3.96!)
_build_punched_ext_wall("Y",  1.35, +1, -11.95 + T_EXT + _E, -8.06 - _E, Z_F1, 2.60, [], "plaster_warm")
_build_punched_ext_wall("Y", -2.64, -1, -11.95 + T_EXT + _E, -8.06 - _E, Z_F1, 2.60, [], "plaster_warm")
B_WALLS_EXT.add_gable_prism_y(1.35 - T_EXT, 1.35, -11.95, -8.06 - _E, 2.60 + _E, -8.06 - _E, 3.96, "clapboard_white", face_mats={"-Y": "plaster_warm"})
B_WALLS_EXT.add_gable_prism_y(-2.64, -2.64 + T_EXT, -11.95, -8.06 - _E, 2.60 + _E, -8.06 - _E, 3.96, "clapboard_white", face_mats={"+Y": "plaster_warm"})
# 1F West Shed 4.27:12 Sloped Shingle Roof + White 0.75x0.75m Skylight Curb (S09, 8mm clear of West wall!)
_ws_roof_pts = [(-12.15, -2.80, 2.58), (-8.068, -2.80, 4.02), (-8.068, 1.50, 4.02), (-12.15, 1.50, 2.58)]
B_ROOF.add_prism_extrude_z(_ws_roof_pts, 0.18, "shingle_grey", mat_bot="plaster_ceiling", mat_side="trim_white")
# Skylight curb centered at (-9.50, -0.50) sitting cleanly on sloped roof (z ~ 3.50 m)
B_TRIM.add_box(-9.88, -9.12, -0.88, -0.12, 3.30, 3.68, "trim_white")
B_GLASS.add_box(-9.80, -9.20, -0.80, -0.20, 3.68 + _E, 3.72, "glass_ext")

# 1F SW Rear Entry / Mudroom (X = -9.03 .. -8.06 m, Y = -5.70 .. -2.64 m, 2.31:12 roof Z = 3.62 .. 3.96 m)
_swm_ops = [(-4.20 - 0.46, -4.20 + 0.46, 0.72, 2.77)]  # West parking-lot rear egress door!
_build_punched_ext_wall("X", -9.03, -1, -5.70, -2.64 - _E, Z_F1, 3.62, _swm_ops, "plaster_warm")
_add_ext_door("X", -9.03, -1, -4.20, 0.92, 0.72, 2.77, glazed_upper=True)
_build_punched_ext_wall("Y", -5.70, -1, -9.03 + T_EXT + _E, -8.06 - _E, Z_F1, 3.62, [], "plaster_warm")
B_WALLS_EXT.add_gable_prism_y(-5.70, -5.70 + T_EXT, -9.03, -8.06 - _E, 3.62 + _E, -8.06 - _E, 3.90, "clapboard_white", face_mats={"+Y": "plaster_warm"})
_swm_roof_pts = [(-9.22, -5.88, 3.58), (-8.068, -5.88, 3.96), (-8.068, -2.82, 3.96), (-9.22, -2.82, 3.58)]
B_ROOF.add_prism_extrude_z(_swm_roof_pts, 0.16, "shingle_grey", mat_bot="plaster_ceiling", mat_side="trim_white")


# =============================================================================
# 5. EXACT ANALYTIC WATERTIGHT 4-WAY CROSS-GABLE / CROSS-HIP ROOF (S09, S13)
# =============================================================================
# 8mm ridge/hip micro-gap covered cleanly by ridge caps -> ZERO coplanar prism-side SAT!
_RT = 0.24
_RG = 0.008

# 1. East Front Wing South Slope (R01-F03: mat_side="shingle_grey" eliminates white valley wedges!)
_p_es = [
    ( 3.19, -5.56,  7.38),
    ( 8.16, -5.56,  7.38),
    ( 8.16, -1.56 - _RG, 12.38),
    ( 0.42 + _RG, -1.56 - _RG, 12.38),
    ( 0.42 + _RG, -2.224, 11.55),
]
B_ROOF.add_prism_extrude_z(_p_es, _RT, "shingle_grey", mat_bot="plaster_ceiling", mat_side="shingle_grey")

# 2. West Rear Wing South Slope (100% planar, level horizontal eave at Z=7.38 matching S06/S09!)
B_ROOF.add_prism_extrude_z(
    [(-8.38, -6.04, 7.38), (-2.35, -6.04, 7.38), (0.42 - _RG, -2.304, 11.55),
     (0.42 - _RG, -1.56 - _RG, 12.38), (-3.00 + _RG, -1.56 - _RG, 12.38)],
    _RT, "shingle_grey", mat_bot="plaster_ceiling", mat_side="shingle_grey"
)

# 3. South Cross-Gable East & West Slopes (exact V-valley join at (+0.42, -2.224/-2.304, 11.55)!)
B_ROOF.add_prism_extrude_z(
    [(3.19, -6.80, 7.38), (3.19, -5.56 - _RG, 7.38), (0.42 + _RG, -2.224 - _RG, 11.55), (0.42 + _RG, -6.80, 11.55)],
    _RT, "shingle_grey", mat_bot="plaster_ceiling", mat_side="shingle_grey"
)
B_ROOF.add_prism_extrude_z(
    [(-2.35, -6.04 - _RG, 7.38), (-2.35, -6.80, 7.38), (0.42 - _RG, -6.80, 11.55), (0.42 - _RG, -2.304 - _RG, 11.55)],
    _RT, "shingle_grey", mat_bot="plaster_ceiling", mat_side="shingle_grey"
)

# 4. East Front Wing North Slope
B_ROOF.add_prism_extrude_z(
    [(8.16, -1.56 + _RG, 12.38), (8.16, 2.44, 7.38), (3.19, 2.44, 7.38), (1.60 + _RG, -1.56 + _RG, 12.38)],
    _RT, "shingle_grey", mat_bot="plaster_ceiling", mat_side="shingle_grey"
)

# 5. NE Hip Triangular Cheek above 1.22m Jog Wall (clean dark-shingle valley seam, ZERO protruding white wedge!)
B_ROOF.add_prism_extrude_z(
    [(3.19, 2.44 + _RG, 7.38), (3.19, 3.74, 7.38), (1.60, -1.56 + _RG, 12.38)],
    _RT, "shingle_grey", mat_bot="plaster_ceiling", mat_side="shingle_grey"
)

# 6. North Cross-Wing Main Hip Slope (100% planar, level horizontal eave at Z=7.38 across full North elevation!)
B_ROOF.add_prism_extrude_z(
    [(3.19 - _RG, 3.74, 7.38), (-8.38 + _RG, 3.74, 7.38), (-3.00 + _RG, -1.56 + _RG, 12.38), (1.60 - _RG, -1.56 + _RG, 12.38)],
    _RT, "shingle_grey", mat_bot="plaster_ceiling", mat_side="shingle_grey"
)

# 7. West Rear Hip Slope (100% planar triangle meeting level Z=7.38 West eave!)
B_ROOF.add_prism_extrude_z(
    [(-8.38, 3.74 - _RG, 7.38), (-8.38, -6.04 + _RG, 7.38), (-3.00 - _RG, -1.56, 12.38)],
    _RT, "shingle_grey", mat_bot="plaster_ceiling", mat_side="shingle_grey"
)

# 8. Crisp Ridge Caps (trimmed cleanly at hip junctions!), White Gable Rakes, Boxed Eave Returns, Gutters & Vent Pipe!
B_ROOF.add_box(-3.00, 8.16, -1.64, -1.48, 12.38 + _E, 12.46, "shingle_grey")        # Main E-W Ridge Cap (trimmed!)
B_ROOF.add_box( 0.34, 0.50, -6.80, -2.32, 11.55 + _E, 11.62, "shingle_grey")        # South Cross-Gable Ridge Cap (trimmed clear of main ridge!)
# Dark-metal valley flashing seated flush along NE valley crease (R01-F03!)
B_ROOF.add_tube((1.60, -1.56, 12.35), (3.19, 2.44, 7.36), 0.045, "dark_metal", segs=8)
# Crisp white gable raking fascia trims strictly along outer East & South gable roof edges (clean Victorian bargeboards!)
B_TRIM.add_prism_extrude_z([(8.162, -5.56, 7.38), (8.192, -5.56, 7.38), (8.192, -1.56 - _E, 12.38), (8.162, -1.56 - _E, 12.38)], _RT, "trim_white")
B_TRIM.add_prism_extrude_z([(8.162, -1.56 + _E, 12.38), (8.192, -1.56 + _E, 12.38), (8.192, 2.44, 7.38), (8.162, 2.44, 7.38)], _RT, "trim_white")
B_TRIM.add_prism_extrude_z([(3.19, -6.832, 7.38), (3.19, -6.802, 7.38), (0.42 + _E, -6.802, 11.55), (0.42 + _E, -6.832, 11.55)], _RT, "trim_white")
B_TRIM.add_prism_extrude_z([(-2.35, -6.802, 7.38), (-2.35, -6.832, 7.38), (0.42 - _E, -6.832, 11.55), (0.42 - _E, -6.802, 11.55)], _RT, "trim_white")
# Interior honey-oak ridge beam sealing the 8mm ridge micro-gap cleanly from inside 3F Attic!
B_PART.add_box(-2.90, 7.77 - T_EXT, -1.65, -1.47, 11.96, 12.14 - _E, "oak_honey")
# Boxed Gable Eave Returns (0.38m short Victorian returns at base of East & South gables, S01/S02A/S06A!)
B_TRIM.add_box(7.778, 8.18,  2.06,  2.46, 7.12, 7.36, "trim_white")
B_TRIM.add_box(7.778, 8.18, -5.58, -5.18, 7.12, 7.36, "trim_white")
B_TRIM.add_box( 2.78, 3.20, -6.82, -6.418, 7.12, 7.36, "trim_white")
B_TRIM.add_box(-2.36, -1.96, -6.82, -6.418, 7.12, 7.36, "trim_white")
# Continuous Level White Aluminum Eave Gutters (8mm proud of roof fascia -> 0 SAT!) & Grounded Downspouts
B_TRIM.add_box( 3.22,  8.14,  2.448,  2.58, 7.16, 7.34, "trim_white")   # North Front Wing gutter
B_TRIM.add_box(-8.36,  3.18,  3.748,  3.88, 7.16, 7.34, "trim_white")   # North Cross-Wing level gutter
B_TRIM.add_box( 3.22,  8.14, -5.70,  -5.568, 7.16, 7.34, "trim_white")  # South Front Wing gutter
B_TRIM.add_box(-8.36, -2.36, -6.17,  -6.048, 7.16, 7.34, "trim_white")  # South West Wing level gutter
B_TRIM.add_box(-8.51, -8.388, -6.02,  3.72, 7.16, 7.34, "trim_white")   # West Hip level gutter
# Downspouts grounded cleanly to grade (Z = 0.00..7.16, clear of porch balustrades & eave returns!)
B_TRIM.add_box( 7.62,  7.72,  2.108,  2.20, 0.00, 7.16, "trim_white")   # NE corner downspout (S02C!)
B_TRIM.add_box( 3.04,  3.14, -6.40,  -6.30, 0.00, 7.16, "trim_white")   # SE Cross-Gable downspout (S06A!)
B_TRIM.add_box(-8.16, -8.068, 3.30,   3.40, 0.00, 7.16, "trim_white")   # NW rear downspout
# Post-Summer-2014 Rooftop Dark Plumbing Vent Pipe at (X=+0.50, Y=+0.80, starts at Z=10.12 strictly inside roof slab -> hidden from 3F attic!)
B_ROOF.add_cyl(0.50, 0.80, 10.12, 10.58, 0.07, "dark_metal", segs=12)


# =============================================================================
# 6. L-SHAPED VICTORIAN WRAPAROUND PORCH, STEPS, SWING & LAWN MONUMENT SIGN
# =============================================================================
# 6 Rusticated Rock-Faced Concrete-Block Piers (0.48 x 0.48 m, Z=0.00..1.30 + precast cap 1.30..1.38)
_piers = [
    ("SE",  10.14, -7.65),
    ("ES",  10.14, -4.25),
    ("EN",  10.14, -1.75),  # Column 3 carries vertical "2 1 5" numerals!
    ("NE",  10.14,  1.40),
    ("SM",   6.40, -7.65),
    ("SW",   2.86, -7.65),
]
for tag, px, py in _piers:
    B_PORCH.add_box(px - 0.24, px + 0.24, py - 0.24, py + 0.24, 0.00, 1.30, "rusticated_block")
    B_PORCH.add_box(px - 0.27, px + 0.27, py - 0.27, py + 0.27, 1.30 + _E, 1.38, "precast_concrete")
    # Square Tapered White Wood Column (base plinth + tapered shaft + capital, Z=1.38..2.92)
    B_PORCH.add_box(px - 0.14, px + 0.14, py - 0.14, py + 0.14, 1.38 + _E, 1.48, "trim_white")
    B_PORCH.add_frustum_box(px, py, 1.48 + _E, 2.82, 0.25, 0.25, 0.20, 0.20, "trim_white")
    B_PORCH.add_box(px - 0.13, px + 0.13, py - 0.13, py + 0.13, 2.82 + _E, 2.92, "trim_white")
    if tag == "EN":
        # Vertical "2 1 5" black serif house-number plaque flush on East face of Column 3 (S02B/C!)
        B_SIGN.add_box(px + 0.112, px + 0.126, py - 0.075, py + 0.075, 2.08, 2.66, "tex_col_215", fit_face="+X")


def _add_checkerboard_balustrade_y(x_mid, y0, y1):
    """2-course pierced checkerboard rock-faced concrete-block balustrade along Y + smooth precast coping!"""
    # Base solid block skirt (Z = 0.00 .. 0.52)
    B_PORCH.add_box(x_mid - 0.15, x_mid + 0.15, y0, y1, 0.00, 0.52, "rusticated_block")
    # Course 1 (Z = 0.52 .. 0.85) & Course 2 (Z = 0.85 .. 1.18): alternating solid 0.24m blocks strictly below mortar bed!
    span = y1 - y0
    pitch = 0.42
    n_u = max(1, int(span / pitch))
    step = span / n_u
    for row, (za, zb) in enumerate(((0.52 + _E, 0.85), (0.85 + _E, 1.18))):
        z_blk_top = zb - 0.036
        for i in range(n_u):
            ya = y0 + i * step + (0.0 if row == 0 else 0.10)
            yb = ya + min(0.24, step - 0.14)
            ya_c = max(y0, ya); yb_c = min(y1, yb)
            if yb_c > ya_c + 0.05:
                B_PORCH.add_box(x_mid - 0.14, x_mid + 0.14, ya_c, yb_c, za, z_blk_top, "rusticated_block")
        # Thin mortar horizontal bed divider strictly ABOVE blocks (ZERO overlap, 0 floating!)
        B_PORCH.add_box(x_mid - 0.14, x_mid + 0.14, y0, y1, z_blk_top + _E, zb, "precast_concrete")
    # Continuous smooth precast concrete coping slab (Z = 1.18 .. 1.32, S08C!)
    B_PORCH.add_box(x_mid - 0.18, x_mid + 0.18, y0, y1, 1.18 + _E, 1.32, "precast_concrete")


def _add_checkerboard_balustrade_x(y_mid, x0, x1):
    """2-course pierced checkerboard rock-faced concrete-block balustrade along X + smooth precast coping!"""
    B_PORCH.add_box(x0, x1, y_mid - 0.15, y_mid + 0.15, 0.00, 0.52, "rusticated_block")
    span = x1 - x0
    pitch = 0.42
    n_u = max(1, int(span / pitch))
    step = span / n_u
    for row, (za, zb) in enumerate(((0.52 + _E, 0.85), (0.85 + _E, 1.18))):
        z_blk_top = zb - 0.036
        for i in range(n_u):
            xa = x0 + i * step + (0.0 if row == 0 else 0.10)
            xb = xa + min(0.24, step - 0.14)
            xa_c = max(x0, xa); xb_c = min(x1, xb)
            if xb_c > xa_c + 0.05:
                B_PORCH.add_box(xa_c, xb_c, y_mid - 0.14, y_mid + 0.14, za, z_blk_top, "rusticated_block")
        B_PORCH.add_box(x0, x1, y_mid - 0.14, y_mid + 0.14, z_blk_top + _E, zb, "precast_concrete")
    B_PORCH.add_box(x0, x1, y_mid - 0.18, y_mid + 0.18, 1.18 + _E, 1.32, "precast_concrete")


# East Balustrade runs (South of steps, North of steps, and North end return to East house wall!)
_add_checkerboard_balustrade_y(10.14, -7.40, -4.50)
_add_checkerboard_balustrade_y(10.14, -1.50,  1.15)
_add_checkerboard_balustrade_x( 1.40,  7.78,  9.89)
# South SE Wraparound Balustrade runs (East span, West span, and West return to South Cross-Gable corner!)
_add_checkerboard_balustrade_x(-7.65,  6.65,  9.89)
_add_checkerboard_balustrade_x(-7.65,  3.11,  6.15)
_add_checkerboard_balustrade_y( 2.86, -7.40, -6.42)

# Porch Deck Planks (Z = 0.62 .. 0.72, strictly disjoint L-shape inside balustrade!)
B_PORCH.add_box(7.77 + _E, 10.00, -7.50,  1.25, 0.62, Z_F1, "porch_deck_grey")
B_PORCH.add_box(3.00,      7.77,  -7.50, -5.22 - _E, 0.62, Z_F1, "porch_deck_grey")
# Porch Foundation Skirt under deck (Z=0.01..0.61 -> 0 coplanar Z=0.00 overlap w/ piers, 10mm < 18mm grounded!)
B_PORCH.add_box(7.78, 9.88, -7.38,  1.15, 0.01, 0.61, "rusticated_block")
B_PORCH.add_box(3.12, 7.77, -7.38, -5.24, 0.01, 0.61, "rusticated_block")

# 5 Concrete Front Steps (X = 10.00 .. 11.60, Y = -3.98 .. -2.02) + White 2x4 Wood Handrails & Diagonal Knee Braces (S02B, S03C!)
for si in range(5):
    sx0 = 10.00 + si * 0.32
    sx1 = 10.00 + (si + 1) * 0.32 - _E
    sz1 = Z_F1 - si * (Z_F1 - 0.14) / 4.0
    B_PORCH.add_box(sx0, sx1, -3.98, -2.02, 0.00, sz1, "precast_concrete")
for hy in (-4.06, -1.94):
    # Bottom newel post strictly outside step edges (-3.98..-2.02) -> ZERO SAT!
    B_PORCH.add_box(11.48, 11.58, hy - 0.045, hy + 0.045, 0.00, 0.92, "trim_white")
    B_PORCH.add_box(10.22, 11.52, hy - 0.035, hy + 0.035, 0.04, 0.12, "trim_white")
    B_PORCH.add_tube((10.14, hy, 1.56), (11.53, hy, 0.88), 0.034, "trim_white", segs=8)
    B_PORCH.add_tube((10.95, hy, 0.12), (10.35, hy, 1.44), 0.026, "trim_white", segs=8)

# Open Victorian Vertical-Spindle Frieze (Z = 2.92 .. 3.30, real open sky/daylight gaps, S02B, S03C, S08B-C!)
# East run (Y = -7.65 .. +1.40) + North return (X = 7.77 .. 10.14) + South SE run (X = 2.86 .. 10.14) + West return (Y = -7.65 .. -6.41)
def _add_spindle_frieze_y(x_mid, y0, y1):
    B_PORCH.add_box(x_mid - 0.08, x_mid + 0.08, y0, y1, 2.92 + _E, 2.98, "trim_white")
    B_PORCH.add_box(x_mid - 0.08, x_mid + 0.08, y0, y1, 3.24, 3.30, "trim_white")
    n_sp = int((y1 - y0) / 0.105)
    for i in range(1, n_sp):
        sy = y0 + i * (y1 - y0) / n_sp
        B_PORCH.add_box(x_mid - 0.016, x_mid + 0.016, sy - 0.016, sy + 0.016, 2.98 + _E, 3.24 - _E, "trim_white")

def _add_spindle_frieze_x(y_mid, x0, x1):
    B_PORCH.add_box(x0, x1, y_mid - 0.08, y_mid + 0.08, 2.92 + _E, 2.98, "trim_white")
    B_PORCH.add_box(x0, x1, y_mid - 0.08, y_mid + 0.08, 3.24, 3.30, "trim_white")
    n_sp = int((x1 - x0) / 0.105)
    for i in range(1, n_sp):
        sx = x0 + i * (x1 - x0) / n_sp
        B_PORCH.add_box(sx - 0.016, sx + 0.016, y_mid - 0.016, y_mid + 0.016, 2.98 + _E, 3.24 - _E, "trim_white")

_add_spindle_frieze_y(10.14, -7.56,  1.38)
_add_spindle_frieze_x( 1.40,  7.78, 10.05)
_add_spindle_frieze_x(-7.65,  2.95, 10.05)
_add_spindle_frieze_y( 2.86, -7.56, -6.42)

# Porch Ceiling Soffit (Z = 3.24 .. 3.30) + L-Shaped Hipped Shingle Porch Roof (3.96:12, Z = 3.30 -> 4.05 m!)
B_PORCH.add_box(7.77 + _E, 10.05, -7.56,  1.31, 3.24, 3.30, "trim_white")
B_PORCH.add_box(2.95,      7.77,  -7.56, -5.23, 3.24, 3.30, "trim_white")
# East hipped porch roof slope (8mm clear of East wall -> ZERO SAT!)
B_ROOF.add_prism_extrude_z(
    [(7.778, -5.22, 4.08), (10.42, -7.92, 3.30), (10.42, 1.66, 3.30), (7.778, 1.66, 4.08)],
    0.12, "shingle_grey", mat_bot="trim_white", mat_side="trim_white"
)
# South SE wraparound porch roof slope
B_ROOF.add_prism_extrude_z(
    [(2.858, -5.228, 4.08), (2.858, -7.92, 3.30), (10.42 - _RG, -7.92, 3.30), (7.77, -5.228, 4.08)],
    0.12, "shingle_grey", mat_bot="trim_white", mat_side="trim_white"
)
# Porch North & SE West end cheek closures (cleanly inset 22mm clear of porch roof X=2.858 -> 0 SAT!)
B_PORCH.add_gable_prism_y(1.36, 1.48, 7.788, 10.14, 3.30 + _E, 7.788, 4.02, "clapboard_white")
B_PORCH.add_gable_prism_x(2.88, 2.98, -7.65, -5.24, 3.30 + _E, -5.24, 4.00, "clapboard_white")

# Triangular East "CHAUNCEY" Porch Gable Pediment centered over steps (Y = -4.35..-1.65, apex Z = 4.08 m flush w/ porch roof ridge, S02B!)
B_PORCH.add_gable_prism_x(10.06, 10.22, -4.35, -1.65, 3.30 + _E, -3.00, 4.08, "trim_white")
# Flush thin bold "CHAUNCEY" signboard plaque seated cleanly across tympanum (R01-F01 bold S02B lettering!)
B_SIGN.add_box(10.221, 10.227, -3.86, -2.14, 3.34, 3.74, "tex_pediment", fit_face="+X")
# Pediment pitched shingle roof (exact horizontal ridge at Z=4.08 dying flush into East porch roof at X=7.79 -> ZERO fin/poke-through!)
B_ROOF.add_prism_extrude_z(
    [(7.79, -3.00 - _RG, 4.08), (10.44, -3.00 - _RG, 4.08), (10.44, -4.46, 3.34)],
    0.09, "shingle_grey", mat_bot="trim_white", mat_side="trim_white"
)
B_ROOF.add_prism_extrude_z(
    [(7.79, -3.00 + _RG, 4.08), (10.44, -1.54, 3.34), (10.44, -3.00 + _RG, 4.08)],
    0.09, "shingle_grey", mat_bot="trim_white", mat_side="trim_white"
)
# Hanging Black Porch Swing on North Porch Side (X=8.75, Y=+0.15, S03C!)
B_PORCH.add_box(8.45, 9.00, -0.50, 0.80, 1.22, 1.28, "shutter_black")        # Swing seat
B_PORCH.add_box(8.45, 8.51, -0.45, 0.75, 1.28 + _E, 1.78, "shutter_black")   # Swing backrest strictly between armrests!
for sy in (-0.48, 0.78):
    B_PORCH.add_box(8.51 + _E, 9.00, sy - 0.025, sy + 0.025, 1.28 + _E, 1.54, "shutter_black")  # Armrests
    B_PORCH.add_tube((8.72, sy, 1.54), (8.72, sy, 3.24), 0.010, "fire_escape_iron", segs=8)  # Suspension chains to soffit!

# Barn-Red 2-Post "CHAUNCEY COOPERATIVE EST. 1937" Front-Lawn Monument Sign (X=+11.65, Y=+0.15, S01, S02B-C!)
# Low brick-edged mulch flowerbed grounded at Z=0.00..0.09 m
B_PORCH.add_box(11.20, 12.10, -0.78, 1.08, 0.00, 0.09, "garden_brick")
B_PORCH.add_box(11.28, 12.02, -0.70, 1.00, 0.09 + _E, 0.13, "mulch_soil")
# Two chamfered reddish-brown 0.18x0.18m wood posts seated cleanly on top of mulch bed (Z=0.13..1.02, 0 SAT!)
for sy in (-0.49, 0.79):
    B_PORCH.add_beveled_box(11.56, 11.74, sy - 0.09, sy + 0.09, 0.13 + _E, 1.02, "sign_redwood", bevel_w=0.015, segs=2)
# Signboard body + packed RGBA front & back faces (visible from S. Chauncey Ave AND house!)
B_PORCH.add_box(11.60, 11.70, -0.40, 0.70, 0.24, 0.94, "sign_redwood")
B_SIGN.add_box(11.702, 11.716, -0.39, 0.69, 0.25, 0.93, "tex_lawn_sign", fit_face="+X")
B_SIGN.add_box(11.584, 11.598, -0.39, 0.69, 0.25, 0.93, "tex_lawn_sign", fit_face="-X")

# R01-F01: Organic Multi-Cluster Broadleaf Foundation Hedges + Layered ~2.15m Conical Evergreen Juniper/Spruce (S01/S02B-C!)
B_PORCH.add_organic_shrub(10.72, -5.85, 0.00, 0.44, 1.12, 0.68, seed=11)     # SE front porch broadleaf hedge
B_PORCH.add_organic_shrub( 5.45,  2.62, 0.00, 0.98, 0.44, 0.72, seed=23)     # North N1-1 broadleaf hedge
B_PORCH.add_conical_evergreen(10.78, -0.15, 0.00, 0.60, 2.15, seed=7)        # Prominent ~2.15m conical evergreen behind monument sign!


# =============================================================================
# 7. ATTACHED 3-STORY BLACK STEEL SOUTH FIRE ESCAPE (S06A, S09!)
# =============================================================================
# 2F Balcony outside SG2-W & SG2-E (X = -1.90..+1.90, Y = -6.98..-6.42, deck Z = 4.22 m)
B_FIRE.add_box(-1.90, 1.90, -6.98, -6.42, 4.18, 4.24, "fire_escape_iron")
# Wall-mounted diagonal steel support brackets under 2F & 3F balconies (0 floating!)
for bx in (-1.75, 0.00, 1.75):
    B_FIRE.add_tube((bx, -6.41, 3.60), (bx, -6.94, 4.18), 0.022, "fire_escape_iron", segs=8)
# 2F Balcony posts, top rail & X-braced iron railing (S06A!)
for px in (-1.88, -0.62, 0.62, 1.88):
    B_FIRE.add_box(px - 0.02, px + 0.02, -6.98, -6.94, 4.24 + _E, 5.18, "fire_escape_iron")
B_FIRE.add_box(-1.90, 1.90, -6.98, -6.94, 5.18 + _E, 5.22, "fire_escape_iron")
B_FIRE.add_box(-1.90, -1.86, -6.94, -6.42, 5.18 + _E, 5.22, "fire_escape_iron")
B_FIRE.add_box( 1.86,  1.90, -6.94, -6.42, 5.18 + _E, 5.22, "fire_escape_iron")
for xa, xb in ((-1.86, -0.64), (-0.60, 0.60), (0.64, 1.86)):
    B_FIRE.add_tube((xa, -6.96, 4.26), (xb, -6.96, 5.16), 0.012, "fire_escape_iron", segs=6)
    B_FIRE.add_tube((xb, -6.96, 4.26), (xa, -6.96, 5.16), 0.012, "fire_escape_iron", segs=6)

# 3F Attic Balcony outside SG3 (X = -0.35..+1.20, Y = -6.98..-6.42, deck Z = 7.48 m, S06A!)
B_FIRE.add_box(-0.35, 1.20, -6.98, -6.42, 7.44, 7.50, "fire_escape_iron")
for bx in (-0.25, 1.10):
    B_FIRE.add_tube((bx, -6.41, 6.90), (bx, -6.94, 7.44), 0.022, "fire_escape_iron", segs=8)
for px in (-0.33, 0.42, 1.18):
    B_FIRE.add_box(px - 0.02, px + 0.02, -6.98, -6.94, 7.50 + _E, 8.42, "fire_escape_iron")
B_FIRE.add_box(-0.35, 1.20, -6.98, -6.94, 8.42 + _E, 8.46, "fire_escape_iron")
B_FIRE.add_box(-0.35, -0.31, -6.94, -6.42, 8.42 + _E, 8.46, "fire_escape_iron")
B_FIRE.add_box( 1.16,  1.20, -6.94, -6.42, 8.42 + _E, 8.46, "fire_escape_iron")
B_FIRE.add_tube((-0.31, -6.96, 7.52), (1.16, -6.96, 8.40), 0.012, "fire_escape_iron", segs=6)
B_FIRE.add_tube(( 1.16, -6.96, 7.52), (-0.31, -6.96, 8.40), 0.012, "fire_escape_iron", segs=6)

# Diagonal Steel Fire-Escape Stair Flight connecting 3F Balcony -> 2F Balcony (X = -0.30 -> -1.75, Z = 7.48 -> 4.24, S06A!)
for fy in (-6.94, -6.46):
    B_FIRE.add_tube((-0.30, fy, 7.46), (-1.75, fy, 4.24), 0.028, "fire_escape_iron", segs=8)
    B_FIRE.add_tube((-0.30, fy, 8.38), (-1.75, fy, 5.18), 0.018, "fire_escape_iron", segs=8)
    B_FIRE.add_tube((-0.30, fy, 7.46), (-0.30, fy, 8.38), 0.016, "fire_escape_iron", segs=6)  # Top rail post
    B_FIRE.add_tube((-1.75, fy, 4.24), (-1.75, fy, 5.18), 0.016, "fire_escape_iron", segs=6)  # Bottom rail post
for ti in range(11):
    t = (ti + 0.5) / 11.0
    tx = -0.30 + t * (-1.45)
    tz = 7.46 + t * (-3.22)
    B_FIRE.add_box(tx - 0.09, tx + 0.09, -6.92, -6.48, tz - 0.015, tz + 0.015, "fire_escape_iron")
# R01-F02: Grounded lower steel stair flight descending cleanly from 2F balcony to grade concrete landing pad (Z = 0.00..0.08 m!)
B_FOUND.add_box(-0.98, 0.08, -7.12, -6.41 - _E, 0.00, 0.08, "precast_concrete")  # Grade concrete landing pad!
for fy in (-6.94, -6.46):
    # Full-length stringer grounded onto landing pad (Z=0.08) & full-length handrail + mid-rail + 4 vertical stanchions!
    B_FIRE.add_tube((1.75, fy, 4.20), (-0.55, fy, 0.08), 0.028, "fire_escape_iron", segs=8)
    B_FIRE.add_tube((1.75, fy, 5.14), (-0.55, fy, 1.02), 0.018, "fire_escape_iron", segs=8)
    B_FIRE.add_tube((1.75, fy, 4.68), (-0.55, fy, 0.56), 0.012, "fire_escape_iron", segs=6)
    for st_t in (0.04, 0.36, 0.68, 1.00):
        sx = 1.75 + st_t * (-2.30)
        sz_b = 4.20 + st_t * (-4.12)
        sz_t = 5.14 + st_t * (-4.12)
        B_FIRE.add_tube((sx, fy, max(0.155, sz_b)), (sx, fy, sz_t), 0.016, "fire_escape_iron", segs=6)
    # Ground anchor foot plate seated cleanly above landing pad (0 SAT w/ stanchion & pad!)
    B_FIRE.add_box(-0.62, -0.48, fy - 0.04, fy + 0.04, 0.088, 0.145, "fire_escape_iron")
for ti in range(14):
    t = (ti + 0.5) / 14.0
    tx = 1.75 + t * (-2.30)
    tz = 4.20 + t * (-4.12)
    B_FIRE.add_box(tx - 0.09, tx + 0.09, -6.92, -6.48, tz - 0.015, tz + 0.015, "fire_escape_iron")


# =============================================================================
# 8. INTERIOR SLABS, PARTITIONS, BASEBOARDS, WAINSCOT, DOORS & STAIRCASES
# =============================================================================
# Exact inner wall boundary coordinates (strictly inside T_EXT = 0.24 m exterior walls!)
XI_E = 7.77 - T_EXT      # +7.53
XI_W = -8.06 + T_EXT     # -7.82
YI_NF = 2.10 - T_EXT     # +1.86 (East Front Wing North inner)
YI_SF = -5.22 + T_EXT    # -4.98 (East Front Wing South inner)
YI_NC = 3.42 - T_EXT     # +3.18 (North Cross-Wing inner)
YI_SC = -6.41 + T_EXT    # -6.17 (South Cross-Gable inner)
YI_SR = -5.70 + T_EXT    # -5.46 (West Rear South inner)

# --- 8.1 Level 1 Finished Floor Slabs (Z = 0.60 .. 0.72, strictly disjoint w/ 1mm seams) ---
# East Front Wing: Foyer, Red Living Room & SE Chapter Room
B_SLABS.add_box( 2.85 + _E, XI_E, YI_SF,     YI_NF,     0.60, Z_F1, "oak_floor")
# South Cross-Gable Chapter/Dining Room (split cleanly around S-D & S-B step walls -> 0 SAT w/ foundation skirting!)
B_SLABS.add_box(-1.79 + _E, 2.61, YI_SC,    -5.70,      0.60, Z_F1, "oak_floor")
B_SLABS.add_box(-2.03 + _E, 2.61, -5.70 + _E,-5.22,     0.60, Z_F1, "oak_floor")
B_SLABS.add_box(-2.03 + _E, 2.85, -5.22 + _E,-3.40,     0.60, Z_F1, "oak_floor")
# Central Hall + South Hall (X=-2.03..+2.85, Y=-3.40..+1.30)
B_SLABS.add_box(-2.03 + _E, 2.85, -3.40 + _E, 1.30,     0.60, Z_F1, "oak_floor")
# 1F Half Bath (X=-1.90..+0.60, Y=+1.30..+3.18) + NE Jog Hall (X=+0.60..+2.61, Y=+1.30..+3.18)
B_SLABS.add_box(-2.03 + _E, 0.60,  1.30 + _E, YI_NC,    0.60, Z_F1, "tile_bath_floor")
B_SLABS.add_box( 0.60 + _E, 2.61,  1.30 + _E, YI_NC,    0.60, Z_F1, "oak_floor")
# 1F SW Study / House Library (X=-7.82..-2.03, Y=-5.46..-2.60)
B_SLABS.add_box(XI_W, -2.03, YI_SR, -2.60,              0.60, Z_F1, "oak_floor")
# 1F Commercial Cooperative Kitchen & Stair Base (X=-7.82..-2.03, Y=-2.60..+3.18)
B_SLABS.add_box(XI_W, -2.03, -2.60 + _E, YI_NC,         0.60, Z_F1, "tile_kitchen")
# 1F West Shed Pantry & SW Rear Mudroom Slabs (strictly West of X=-8.06 + doorway threshold fills!)
B_SLABS.add_box(-11.71, -8.06 - _E, -2.40, 1.11,        0.60, Z_F1, "tile_kitchen")
B_SLABS.add_box(-8.06,  XI_W - _E,  -1.60, -0.20,       0.60, Z_F1, "tile_kitchen")
B_SLABS.add_box(-8.79,  -8.06 - _E, -5.46, -2.88,       0.60, Z_F1, "tile_bath_floor")
B_SLABS.add_box(-8.06,  XI_W - _E,  -4.60, -3.40,       0.60, Z_F1, "tile_bath_floor")

# --- 8.2 Level 2 Structural Floor Slabs (Z = 3.72 .. 3.98; CUT OUT around N-OVAL Stairwell & strictly inside step walls!) ---
B_SLABS.add_box( 2.85 + _E, XI_E, YI_SF,      YI_NF,    Z_C1, Z_F2, "carpet_taupe", face_mats={"-Z": "plaster_ceiling"})  # FRUP
B_SLABS.add_box(-1.79 + _E, 2.61, YI_SC,     -5.22,     Z_C1, Z_F2, "carpet_taupe", face_mats={"-Z": "plaster_ceiling"})  # Room 2 South Bay (strictly inside step walls!)
# R01-F06: Seal SW Chapter Room ceiling corner step at X=-2.03..-1.79, Y=-5.46..-5.22 (0 dark ceiling notch!)
B_SLABS.add_box(-2.03 + _E, -1.79, -5.46,    -5.22,     Z_C1, Z_F2, "carpet_taupe", face_mats={"-Z": "plaster_ceiling"})
B_SLABS.add_box(-2.03 + _E, 2.85, -5.22 + _E,-2.00,     Z_C1, Z_F2, "carpet_taupe", face_mats={"-Z": "plaster_ceiling"})  # Room 2 North Half
B_SLABS.add_box(-2.03 + _E, 2.85, -2.00 + _E, 0.10,     Z_C1, Z_F2, "oak_floor",    face_mats={"-Z": "plaster_ceiling"})  # 2F Central Hall
B_SLABS.add_box( 0.40 + _E, 2.61,  0.10 + _E, YI_NC,    Z_C1, Z_F2, "tile_bath_floor", face_mats={"-Z": "plaster_ceiling"})  # 2F Communal Bath
B_SLABS.add_box(-2.60 + _E, 0.40,  0.10 + _E, YI_NC,    Z_C1, Z_F2, "carpet_taupe", face_mats={"-Z": "plaster_ceiling"})  # Room 5 North Center
B_SLABS.add_box(XI_W, -2.03, YI_SR,          -2.00,     Z_C1, Z_F2, "carpet_taupe", face_mats={"-Z": "plaster_ceiling"})  # Room 3 SW
B_SLABS.add_box(XI_W, -5.05, -2.00 + _E,      YI_NC,    Z_C1, Z_F2, "carpet_taupe", face_mats={"-Z": "plaster_ceiling"})  # Room 4 NW (100% uniform carpet!)
B_SLABS.add_box(-5.05 + _E, -2.60, -2.00 + _E, 1.40,    Z_C1, Z_F2, "oak_floor",    face_mats={"-Z": "plaster_ceiling"})  # 2F West Hall outside stair
B_SLABS.add_box(-2.60 + _E, -2.03, -2.00 + _E, 0.10,    Z_C1, Z_F2, "oak_floor",    face_mats={"-Z": "plaster_ceiling"})  # Central Hall West
# Note: X=-5.05..-2.60, Y=+1.40..+3.18 is COMPLETELY OPEN stairwell framing N-OVAL (Z=3.04..3.86)!

# --- 8.3 Level 3 Walk-Up Attic Structural Floor Slabs (Z = 7.05 .. 7.30; CUT OUT around 2F->3F Stair X=-2.90..-0.40, Y=-1.85..-0.65!) ---
# Strictly inset inside sloped roof planes so ZERO ceiling/floor pokes through exterior shingles!
B_SLABS.add_box( 0.50 + _E, XI_E, -4.90,      1.80,     Z_C2, Z_F3, "oak_floor", face_mats={"-Z": "plaster_ceiling"})     # Room 6 East Attic
B_SLABS.add_box(-1.80,      2.60, -6.10,     -4.90 - _E,Z_C2, Z_F3, "carpet_taupe", face_mats={"-Z": "plaster_ceiling"})  # Room 7 South Cross-Gable
B_SLABS.add_box(-1.80,      0.50, -4.90,     -1.90,     Z_C2, Z_F3, "carpet_taupe", face_mats={"-Z": "plaster_ceiling"})  # Room 7 North Half
B_SLABS.add_box(-7.50,     -1.80 - _E, -5.20, 2.80,     Z_C2, Z_F3, "oak_floor", face_mats={"-Z": "plaster_ceiling"})     # 2F West Wing Ceiling/Attic Deck
B_SLABS.add_box(-1.80,      0.50 - _E, -0.60, 2.80,     Z_C2, Z_F3, "oak_floor", face_mats={"-Z": "plaster_ceiling"})     # 2F North Wing Ceiling/Attic Deck
B_SLABS.add_box( 0.50 + _E, 2.55,       1.80 + _E, 2.80,Z_C2, Z_F3, "oak_floor", face_mats={"-Z": "plaster_ceiling"})     # 2F NE Bath Ceiling Deck
B_SLABS.add_box(-0.38,      0.50, -1.90 + _E, -0.60 - _E, Z_C2, Z_F3, "oak_floor", face_mats={"-Z": "plaster_ceiling"})   # Attic Stair Top Landing
# Thin ceiling filler strips over outer 2F perimeter strips below eaves (prevents any sky leak on 2F!)
B_SLABS.add_box(-7.82,      2.61,  2.80 + _E, YI_NC,    Z_C2, Z_C2 + 0.12, "plaster_ceiling")
B_SLABS.add_box(-7.82,     -7.50 - _E, YI_SR, 2.80,     Z_C2, Z_C2 + 0.12, "plaster_ceiling")
B_SLABS.add_box(-7.50,     -1.80 - _E, YI_SR, -5.20 - _E, Z_C2, Z_C2 + 0.12, "plaster_ceiling")


def _int_wall(axis, fixed_mid, a0, a1, z0, z1, mat_a="plaster_warm", mat_b=None,
              door_c=None, door_w=0.92, door_h=2.12, add_leaf=True, ajar=False, mat_door="oak_honey", baseboard=True):
    """Build an interior partition wall with optional cased doorway, paneled oak door & inset corner-clear baseboards!"""
    ht = 0.5 * T_INT
    mb = mat_b or mat_a
    bi = 0.12  # 12cm baseboard inset from partition ends so perpendicular T/L walls NEVER overlap!
    if axis == "X":  # Wall runs along X at Y=fixed_mid (faces -Y and +Y)
        y0, y1 = fixed_mid - ht, fixed_mid + ht
        fm = {"-Y": mat_a, "+Y": mb}
        if door_c is None:
            B_PART.add_box(a0, a1, y0, y1, z0, z1, mat_a, face_mats=fm)
            if baseboard and (a1 - a0) > 2 * bi + 0.05:
                B_PART.add_box(a0 + bi, a1 - bi, y0 - 0.018, y0 - _E, z0 + _E, z0 + 0.14, "oak_honey")
                B_PART.add_box(a0 + bi, a1 - bi, y1 + _E, y1 + 0.018, z0 + _E, z0 + 0.14, "oak_honey")
        else:
            d0, d1 = door_c - 0.5 * door_w, door_c + 0.5 * door_w
            dz = min(z0 + door_h, z1 - 0.06)
            if d0 > a0 + 0.02:
                B_PART.add_box(a0, d0, y0, y1, z0, z1, mat_a, face_mats=fm)
                if baseboard and (d0 - a0) > bi + 0.12:
                    B_PART.add_box(a0 + bi, d0 - 0.08, y0 - 0.018, y0 - _E, z0 + _E, z0 + 0.14, "oak_honey")
                    B_PART.add_box(a0 + bi, d0 - 0.08, y1 + _E, y1 + 0.018, z0 + _E, z0 + 0.14, "oak_honey")
            if a1 > d1 + 0.02:
                B_PART.add_box(d1, a1, y0, y1, z0, z1, mat_a, face_mats=fm)
                if baseboard and (a1 - d1) > bi + 0.12:
                    B_PART.add_box(d1 + 0.08, a1 - bi, y0 - 0.018, y0 - _E, z0 + _E, z0 + 0.14, "oak_honey")
                    B_PART.add_box(d1 + 0.08, a1 - bi, y1 + _E, y1 + 0.018, z0 + _E, z0 + 0.14, "oak_honey")
            if z1 > dz + 0.02:
                B_PART.add_box(d0 + _E, d1 - _E, y0, y1, dz, z1, mat_a, face_mats=fm)
            # Cased honey-oak doorway jambs & header (strictly stacked, ZERO coplanar overlap!)
            B_PART.add_box(d0 + _E, d0 + 0.04, y0 - 0.018, y1 + 0.018, z0 + _E, dz - 0.042, "oak_honey")
            B_PART.add_box(d1 - 0.04, d1 - _E, y0 - 0.018, y1 + 0.018, z0 + _E, dz - 0.042, "oak_honey")
            B_PART.add_box(d0 - 0.06, d1 + 0.06, y0 - 0.018, y1 + 0.018, dz - 0.04, dz + 0.05, "oak_honey")
            if add_leaf:
                # R01-F06: Authentic 2-panel Victorian shaker interior door w/ recessed panels & brass escutcheon + lever!
                la0, la1 = d0 + 0.045, d1 - 0.045
                lz0, lz1 = z0 + _E, dz - 0.045
                B_PART.add_box(la0, la1, fixed_mid - 0.020, fixed_mid + 0.020, lz0, lz1, mat_door)
                for sgn in (-1, 1):
                    py0 = fixed_mid + (0.021 if sgn > 0 else -0.030)
                    py1 = fixed_mid + (0.030 if sgn > 0 else -0.021)
                    # Outer stile & rail shaker surround frames around upper & lower recessed panels
                    B_PART.add_box(la0 + 0.02, la0 + 0.11, py0, py1, lz0 + 0.02, lz1 - 0.02, "oak_dark")
                    B_PART.add_box(la1 - 0.11, la1 - 0.02, py0, py1, lz0 + 0.02, lz1 - 0.02, "oak_dark")
                    B_PART.add_box(la0 + 0.11 + _E, la1 - 0.11 - _E, py0, py1, lz0 + 0.02, lz0 + 0.16, "oak_dark")
                    B_PART.add_box(la0 + 0.11 + _E, la1 - 0.11 - _E, py0, py1, lz0 + 0.88, lz0 + 1.02, "oak_dark")
                    B_PART.add_box(la0 + 0.11 + _E, la1 - 0.11 - _E, py0, py1, lz1 - 0.14, lz1 - 0.02, "oak_dark")
                    # Brass backplate escutcheon + side lever handle strictly proud (0 SAT!)
                    ep0 = fixed_mid + (0.031 if sgn > 0 else -0.038)
                    ep1 = fixed_mid + (0.038 if sgn > 0 else -0.031)
                    B_PART.add_box(d1 - 0.135, d1 - 0.085, ep0, ep1, z0 + 0.88, z0 + 1.03, "brass")
                    hl0 = fixed_mid + (0.040 if sgn > 0 else -0.066)
                    hl1 = fixed_mid + (0.066 if sgn > 0 else -0.040)
                    B_PART.add_box(d1 - 0.15, d1 - 0.08, hl0, hl1, z0 + 0.94, z0 + 0.975, "brass")
    else:  # Wall runs along Y at X=fixed_mid (faces -X and +X)
        x0, x1 = fixed_mid - ht, fixed_mid + ht
        fm = {"-X": mat_a, "+X": mb}
        if door_c is None:
            B_PART.add_box(x0, x1, a0, a1, z0, z1, mat_a, face_mats=fm)
            if baseboard and (a1 - a0) > 2 * bi + 0.05:
                B_PART.add_box(x0 - 0.018, x0 - _E, a0 + bi, a1 - bi, z0 + _E, z0 + 0.14, "oak_honey")
                B_PART.add_box(x1 + _E, x1 + 0.018, a0 + bi, a1 - bi, z0 + _E, z0 + 0.14, "oak_honey")
        else:
            d0, d1 = door_c - 0.5 * door_w, door_c + 0.5 * door_w
            dz = min(z0 + door_h, z1 - 0.06)
            if d0 > a0 + 0.02:
                B_PART.add_box(x0, x1, a0, d0, z0, z1, mat_a, face_mats=fm)
                if baseboard and (d0 - a0) > bi + 0.12:
                    B_PART.add_box(x0 - 0.018, x0 - _E, a0 + bi, d0 - 0.08, z0 + _E, z0 + 0.14, "oak_honey")
                    B_PART.add_box(x1 + _E, x1 + 0.018, a0 + bi, d0 - 0.08, z0 + _E, z0 + 0.14, "oak_honey")
            if a1 > d1 + 0.02:
                B_PART.add_box(x0, x1, d1, a1, z0, z1, mat_a, face_mats=fm)
                if baseboard and (a1 - d1) > bi + 0.12:
                    B_PART.add_box(x0 - 0.018, x0 - _E, d1 + 0.08, a1 - bi, z0 + _E, z0 + 0.14, "oak_honey")
                    B_PART.add_box(x1 + _E, x1 + 0.018, d1 + 0.08, a1 - bi, z0 + _E, z0 + 0.14, "oak_honey")
            if z1 > dz + 0.02:
                B_PART.add_box(x0, x1, d0 + _E, d1 - _E, dz, z1, mat_a, face_mats=fm)
            B_PART.add_box(x0 - 0.018, x1 + 0.018, d0 + _E, d0 + 0.04, z0 + _E, dz - 0.042, "oak_honey")
            B_PART.add_box(x0 - 0.018, x1 + 0.018, d1 - 0.04, d1 - _E, z0 + _E, dz - 0.042, "oak_honey")
            B_PART.add_box(x0 - 0.018, x1 + 0.018, d0 - 0.06, d1 + 0.06, dz - 0.04, dz + 0.05, "oak_honey")
            if add_leaf:
                # R01-F06: Authentic 2-panel Victorian shaker interior door w/ recessed panels & brass escutcheon + lever!
                la0, la1 = d0 + 0.045, d1 - 0.045
                lz0, lz1 = z0 + _E, dz - 0.045
                B_PART.add_box(fixed_mid - 0.020, fixed_mid + 0.020, la0, la1, lz0, lz1, mat_door)
                for sgn in (-1, 1):
                    px0 = fixed_mid + (0.021 if sgn > 0 else -0.030)
                    px1 = fixed_mid + (0.030 if sgn > 0 else -0.021)
                    B_PART.add_box(px0, px1, la0 + 0.02, la0 + 0.11, lz0 + 0.02, lz1 - 0.02, "oak_dark")
                    B_PART.add_box(px0, px1, la1 - 0.11, la1 - 0.02, lz0 + 0.02, lz1 - 0.02, "oak_dark")
                    B_PART.add_box(px0, px1, la0 + 0.11 + _E, la1 - 0.11 - _E, lz0 + 0.02, lz0 + 0.16, "oak_dark")
                    B_PART.add_box(px0, px1, la0 + 0.11 + _E, la1 - 0.11 - _E, lz0 + 0.88, lz0 + 1.02, "oak_dark")
                    B_PART.add_box(px0, px1, la0 + 0.11 + _E, la1 - 0.11 - _E, lz1 - 0.14, lz1 - 0.02, "oak_dark")
                    ep0 = fixed_mid + (0.031 if sgn > 0 else -0.038)
                    ep1 = fixed_mid + (0.038 if sgn > 0 else -0.031)
                    B_PART.add_box(ep0, ep1, d1 - 0.135, d1 - 0.085, z0 + 0.88, z0 + 1.03, "brass")
                    hl0 = fixed_mid + (0.040 if sgn > 0 else -0.066)
                    hl1 = fixed_mid + (0.066 if sgn > 0 else -0.040)
                    B_PART.add_box(hl0, hl1, d1 - 0.15, d1 - 0.08, z0 + 0.94, z0 + 0.975, "brass")


# --- 8.4 Level 1 Interior Partitions, Wainscoting & Perimeter Baseboards (Z = 0.72 .. 3.72) ---
# Foyer <-> Red Living Room wide cased archway (Y = -1.90, X = +2.85..+7.53)
_int_wall("X", -1.90, 2.93, XI_E - _E, Z_F1, Z_C1, "plaster_warm", "plaster_red", door_c=5.20, door_w=1.80, door_h=2.45, add_leaf=False)
# Foyer <-> Blue Chapter/Dining Room wide cased archway (Y = -3.40, X = +2.85..+7.53)
_int_wall("X", -3.40, 2.93, XI_E - _E, Z_F1, Z_C1, "plaster_blue", "plaster_warm", door_c=5.20, door_w=1.80, door_h=2.45, add_leaf=False)
# Hall <-> Chapter Room (Y = -3.40, X = -1.93..+2.85, cleanly clear of X=-2.03 East baseboard!)
_int_wall("X", -3.40, -1.93, 2.85, Z_F1, Z_C1, "plaster_blue", "plaster_warm", door_c=1.65, door_w=1.35, door_h=2.35, add_leaf=False)
# Red Living Room West wall (X = +2.85, Y = -1.82..+1.85) w/ doorway to central hall
_int_wall("Y",  2.85, -1.82, YI_NF - _E, Z_F1, Z_C1, "plaster_warm", "plaster_red", door_c=0.10, door_w=1.30, door_h=2.35, add_leaf=False)
# 1F Half Bath enclosure (X = -1.95..+0.60, Y = +1.30..+3.18)
_int_wall("X",  1.30, -1.95, 0.53, Z_F1, Z_C1, "plaster_warm", "tile_subway", door_c=-0.55, door_w=0.82, door_h=2.10, add_leaf=True)
_int_wall("Y",  0.60,  1.38, YI_NC - _E, Z_F1, Z_C1, "tile_subway", "plaster_warm")
_int_wall("Y", -2.03,  1.38, YI_NC - _E, Z_F1, Z_C1, "plaster_warm", "tile_subway")
# Kitchen / Hall separation (X = -2.03, Y = -2.60..+1.22) w/ wide doorway to hall/dining
_int_wall("Y", -2.03, -2.52,  1.22, Z_F1, Z_C1, "plaster_warm", "plaster_warm", door_c=-0.80, door_w=1.20, door_h=2.30, add_leaf=False)
# Chapter Room / SW Study separation (X = -2.03, Y = -5.45..-2.68) w/ oak pocket doorway
_int_wall("Y", -2.03, YI_SR + _E, -2.68, Z_F1, Z_C1, "plaster_warm", "plaster_blue", door_c=-4.10, door_w=1.10, door_h=2.25, add_leaf=False)
# Kitchen / SW Study wall (Y = -2.60, X = -7.81..-2.11) w/ connecting doorway
_int_wall("X", -2.60, XI_W + _E, -2.11, Z_F1, Z_C1, "plaster_warm", "plaster_warm", door_c=-3.40, door_w=0.92, door_h=2.12, add_leaf=False)
# 1F Stair Hall / Kitchen separation partition (X = -5.05, Y = +1.42..+3.17, cleanly separates Stair from Kitchen & N1-DOOR!)
_int_wall("Y", -5.05,  1.42, YI_NC - _E, Z_F1, Z_C1, "plaster_warm", "plaster_warm")
# Chapter Room SW corner return furring at X=-1.95..-1.79, Y=-5.70..-5.46 (zero clapboard edge visible in Chapter Room!)
B_PART.add_box(-1.95, -1.79 - _E, -5.70 + _E, -5.46 - _E, Z_F1 + _E, Z_C1 - _E, "plaster_blue")
B_PART.add_box(-1.95, -1.79 - _E, -5.70 + _E, -5.46 - _E, Z_F2 + _E, Z_C2 - _E, "plaster_warm")

# Signature Dark-Oak Wood Wainscoting w/ Recessed Raised-Rail Paneling inside 1F Red Living Room (Z = 0.72..1.64!)
B_PART.add_box(2.94, 2.97, -1.78, -0.60, Z_F1 + _E, 1.58, "oak_dark")
B_PART.add_box(2.94, 2.97,  0.80,  1.80, Z_F1 + _E, 1.58, "oak_dark")
B_PART.add_box(3.00, 4.82, YI_NF - 0.03, YI_NF - _E, Z_F1 + _E, 1.58, "oak_dark")
B_PART.add_box(6.08, XI_E - 0.05, YI_NF - 0.03, YI_NF - _E, Z_F1 + _E, 1.58, "oak_dark")
B_PART.add_box(XI_E - 0.03, XI_E - _E, -1.78, -0.86, Z_F1 + _E, 1.58, "oak_dark")
B_PART.add_box(XI_E - 0.03, XI_E - _E,  0.96,  1.80, Z_F1 + _E, 1.58, "oak_dark")
# Moulded dark-oak chair rail caps across ALL Living Room wainscot runs + vertical stile battens!
B_PART.add_box(2.94, 2.995, -1.78, -0.60, 1.58 + _E, 1.64, "oak_dark")
B_PART.add_box(2.94, 2.995,  0.80,  1.80, 1.58 + _E, 1.64, "oak_dark")
B_PART.add_box(3.00, 4.82, YI_NF - 0.055, YI_NF - _E, 1.58 + _E, 1.64, "oak_dark")
B_PART.add_box(6.08, XI_E - 0.05, YI_NF - 0.055, YI_NF - _E, 1.58 + _E, 1.64, "oak_dark")
for st_x in (3.15, 3.65, 4.15, 4.65, 6.25, 6.80, 7.35):
    B_PART.add_box(st_x - 0.03, st_x + 0.03, YI_NF - 0.044, YI_NF - 0.032, Z_F1 + 0.14, 1.56, "oak_honey")
for st_y in (-1.62, -1.18, -0.74, 0.96, 1.38, 1.72):
    B_PART.add_box(2.972, 2.984, st_y - 0.03, st_y + 0.03, Z_F1 + 0.14, 1.56, "oak_honey")

# Continuous Honey-Oak Perimeter Baseboards cleanly inset from corners & door casings (including 2F FRUP North & East!)
for fl_z in (Z_F1, Z_F2):
    B_PART.add_box(XI_E - 0.022, XI_E - _E, YI_SF + 0.06, -3.52, fl_z + _E, fl_z + 0.14, "oak_honey")
    B_PART.add_box(-1.75, 2.55, YI_SC + _E, YI_SC + 0.022, fl_z + _E, fl_z + 0.14, "oak_honey")
    B_PART.add_box(2.98, XI_E - 0.06, YI_SF + _E, YI_SF + 0.022, fl_z + _E, fl_z + 0.14, "oak_honey")
    B_PART.add_box(XI_W + 0.06, -2.16, YI_SR + _E, YI_SR + 0.022, fl_z + _E, fl_z + 0.14, "oak_honey")
# 2F FRUP North & East honey-oak perimeter baseboards (S05B!)
B_PART.add_box(2.98, XI_E - 0.06, YI_NF - 0.022, YI_NF - _E, Z_F2 + _E, Z_F2 + 0.14, "oak_honey")
B_PART.add_box(XI_E - 0.022, XI_E - _E, -3.45, YI_NF - 0.06, Z_F2 + _E, Z_F2 + 0.14, "oak_honey")


# --- 8.5 Level 2 Interior Partitions (5 Member Bedrooms + Communal Men's Bath + Hallway, Z = 3.98 .. 7.05) ---
# FRUP (Room 1) West wall (X = +2.85, Y = -4.96..+1.84) w/ paneled oak entry door
_int_wall("Y",  2.85, YI_SF + _E, YI_NF - _E, Z_F2, Z_C2, "plaster_warm", "plaster_warm", door_c=-1.10, door_w=0.90, door_h=2.12, add_leaf=True)
# Room 2 (South Cross-Gable) North wall (Y = -2.00, X = -1.95..+2.75, cleanly clear of X=2.85 West baseboard!)
_int_wall("X", -2.00, -1.95, 2.75, Z_F2, Z_C2, "plaster_warm", "plaster_warm", door_c=0.80, door_w=0.90, door_h=2.12, add_leaf=True)
# Room 2 / Room 3 divider (X = -2.03, Y = -5.45..-2.08)
_int_wall("Y", -2.03, YI_SR + _E, -2.08, Z_F2, Z_C2, "plaster_warm", "plaster_warm")
# Room 3 (SW Bedroom) North wall (Y = -2.00, X = -7.81..-2.11) w/ door
_int_wall("X", -2.00, XI_W + _E, -2.11, Z_F2, Z_C2, "plaster_warm", "plaster_warm", door_c=-3.40, door_w=0.90, door_h=2.12, add_leaf=True)
# Room 4 (NW Bedroom) East wall (X = -5.05, Y = -1.90..+3.17, aligned vertically w/ 1F Kitchen/Stair wall!)
_int_wall("Y", -5.05, -1.90, YI_NC - _E, Z_F2, Z_C2, "plaster_warm", "plaster_warm", door_c=-0.70, door_w=0.90, door_h=2.12, add_leaf=True)
# Room 5 (North Center Bedroom) West wall (X = -2.60, Y = +0.18..+3.17) & South wall (Y = +0.10, X = -2.52..+0.32)
_int_wall("Y", -2.60,  0.18, YI_NC - _E, Z_F2, Z_C2, "plaster_warm", "plaster_warm")
_int_wall("X",  0.10, -2.52,  0.32,      Z_F2, Z_C2, "plaster_warm", "plaster_warm", door_c=-1.10, door_w=0.90, door_h=2.12, add_leaf=True)
# 2F Communal Men's Bathroom (X = +0.40..+2.61, Y = +0.10..+3.18): West wall & South entry wall w/ door
_int_wall("Y",  0.40,  0.18, YI_NC - _E, Z_F2, Z_C2, "plaster_warm", "tile_subway")
_int_wall("X",  0.10,  0.48,  2.75,      Z_F2, Z_C2, "plaster_warm", "tile_subway", door_c=1.60, door_w=0.90, door_h=2.12, add_leaf=True)
# Enclosed 2F->3F Attic Stair Partition (South side Y = -1.92, North side Y = -0.58, X = -2.90..-0.40)
_int_wall("X", -0.58, -2.90, -0.40, Z_F2, Z_C2, "plaster_warm", "plaster_warm")


# --- 8.6 Level 3 Attic Knee Walls, Perimeter Eave Seal & Full-Width Sloped-Shoulder Partition (Z = 7.30 .. 12.14) ---
# East Attic Knee walls tucked cleanly under 15.5:12 roof slopes (height 1.35 m -> Z = 7.30 .. 8.65 m) + oak cap & baseboards!
B_PART.add_box( 0.62,  7.50, -4.15, -4.03, Z_F3, 8.65, "plaster_warm")
B_PART.add_box( 0.62,  7.50,  0.90,  1.02, Z_F3, 8.65, "plaster_warm")
B_PART.add_box( 0.62,  7.50, -4.16, -4.01, 8.65 + _E, 8.70, "oak_honey")
B_PART.add_box( 0.62,  7.50,  0.89,  1.04, 8.65 + _E, 8.70, "oak_honey")
B_PART.add_box( 0.66,  7.46, -4.028, -4.008, Z_F3 + _E, Z_F3 + 0.14, "oak_honey")
B_PART.add_box( 0.66,  7.46,  0.878,  0.898, Z_F3 + _E, Z_F3 + 0.14, "oak_honey")
# R01-F05: Continuous 3F West, North & South Perimeter Attic Knee Walls strictly INSIDE sloped roof planes (0 poke-through, 0 daylight slit!)
# At X=-7.12, West hip roof top Z=8.55; at Y=+2.38, North roof top Z=8.66; at Y=-4.85, South roof top Z=8.71 -> Z_top=8.32 stays >=23cm INSIDE shingles!
B_PART.add_box(-7.15, -7.01, -4.88,  2.42, Z_F3, 8.32, "plaster_warm")     # West attic hall knee wall (strictly inside West hip!)
B_PART.add_box(-7.01 + _E, 0.48,  2.28,  2.42, Z_F3, 8.32, "plaster_warm")  # North attic hall knee wall (strictly inside North hip!)
B_PART.add_box(-7.01 + _E, -1.82, -4.88, -4.74, Z_F3, 8.32, "plaster_warm")  # SW attic hall knee wall (strictly inside South hip!)
# Oak baseboards + warm ceiling globe in illuminated 3F West Attic Stairwell Hall!
B_PART.add_box(-7.008, -6.988, -4.72, 2.26, Z_F3 + _E, Z_F3 + 0.14, "oak_honey")
B_PART.add_box(-6.94,   0.42,  2.258, 2.278, Z_F3 + _E, Z_F3 + 0.14, "oak_honey")
B_PART.add_box(-6.94,  -1.88, -4.738, -4.718, Z_F3 + _E, Z_F3 + 0.14, "oak_honey")
B_L3_FURN.add_cyl(-2.80, -1.56, 11.75, 11.95, 0.10, "brass", segs=14)
B_L3_FURN.add_cyl(-2.80, -1.56, 11.55, 11.75 - _E, 0.14, "led_warm", segs=16, r_top=0.06)
# R01-F05: Full-Width Sloped-Shoulder Partition dividing East Attic Dorm (Room 6) from South/West Attic (ZERO notched shoulders or light wedge!)
# Center doorway wall strictly within soffit span Y=-3.68..+0.56 up to Z=9.48
_int_wall("Y",  0.55, -3.68,  0.56, Z_F3, 9.48, "plaster_warm", "plaster_warm", door_c=-1.56, door_w=1.20, door_h=2.10, add_leaf=False)
# Lower left/right wings Y=-4.03..-3.68 and Y=+0.56..+0.90 up to knee-wall height Z=8.65 + matching sloped shoulder triangles up to Z=9.48!
B_PART.add_box(0.48, 0.62, -4.03, -3.68 - _E, Z_F3, 8.65, "plaster_warm")
B_PART.add_box(0.48, 0.62,  0.56 + _E,  0.90, Z_F3, 8.65, "plaster_warm")
B_PART.add_gable_prism_x(0.48, 0.62, -4.18, -3.68 - _E, 8.65 + _E, -3.68 - _E, 9.48, "plaster_warm")
B_PART.add_gable_prism_x(0.48, 0.62,  0.56 + _E,  1.06, 8.65 + _E,  0.56 + _E, 9.48, "plaster_warm")
# Matching upper triangular gable closure above X=0.55 wall tucked cleanly into sloped cathedral roof soffit (Z=9.48..12.14!)
B_PART.add_gable_prism_x(0.48, 0.62, -3.72, 0.60, 9.48 + _E, -1.56, 12.14, "plaster_warm")
# Warm brass pendant chandelier over central 3F attic study table
B_L3_FURN.add_cyl(4.20, -1.56, 10.65, 11.95, 0.016, "brass", segs=10)
B_L3_FURN.add_cyl(4.20, -1.56, 10.50, 10.65 - _E, 0.24, "led_warm", segs=16, r_top=0.10)


# --- 8.7 Grand Victorian Oak Switchback Staircase (1F -> 2F framing N-OVAL!) & 2F -> 3F Attic Stair ---
# 1F -> 2F Switchback Stair (X = -4.96 .. -2.68, Y = +1.34 .. +3.16, R01-F05 closed outer stringers + flush landing newel!):
#   Mid-Landing along North Wall (X=-4.96..-3.90, Y=+1.34..+3.16 -> outer landing newel at Y=1.40 sits 100% FLUSH on landing!)
B_STAIRS.add_box(-4.96, -3.90, 1.34, 3.16, 2.22, 2.35, "oak_honey")
#   Finished solid oak paneled landing support posts grounded to 1F floor (0 floating!)
for px in (-4.90, -3.96):
    for py in (1.40, 3.10):
        B_STAIRS.add_box(px - 0.05, px + 0.05, py - 0.05, py + 0.05, Z_F1, 2.22 - _E, "oak_dark")
#   Lower Flight (South half Y=+1.46..+2.24, rises East-to-West X=-2.68 -> -3.90, Z=0.72 -> 2.35, 8 treads + smooth waist + CLOSED outer stringer!)
B_STAIRS.add_sloped_slab_y(-2.688, Z_F1 + 0.04, -3.892, 2.21, 1.468, 2.232, 0.14, "oak_dark")
B_STAIRS.add_sloped_slab_y(-2.78,  Z_F1 + 0.22, -3.892, 2.35, 1.362, 1.448, 0.26, "oak_dark")  # Closed outer stringer seating balusters flush!
for i in range(8):
    xa = -2.68 - (i + 1) * (1.22 / 8.0)
    xb = -2.68 - i * (1.22 / 8.0) - _E
    zb = Z_F1 + (i + 1) * (2.35 - Z_F1) / 8.0
    za = Z_F1 + _E if i == 0 else (zb - 0.21)
    B_STAIRS.add_box(xa, xb, 1.46, 2.24, za, zb, "oak_honey")
#   Upper Flight (North half Y=+2.34..+3.14, rises West-to-East X=-3.90 -> -2.68, Z=2.35 -> 3.98, 8 treads + smooth waist + CLOSED outer stringer!)
B_STAIRS.add_sloped_slab_y(-3.892, 2.21, -2.688, Z_F2 - 0.12, 2.348, 3.132, 0.14, "oak_dark")
B_STAIRS.add_sloped_slab_y(-3.892, 2.42, -2.78,  Z_F2 + 0.04, 2.248, 2.326, 0.26, "oak_dark")  # Closed outer stringer seating upper balusters flush!
for i in range(8):
    xa = -3.90 + i * (1.22 / 8.0) + _E
    xb = -3.90 + (i + 1) * (1.22 / 8.0)
    zb = 2.35 + (i + 1) * (Z_F2 - 2.35) / 8.0
    za = zb - 0.21
    B_STAIRS.add_box(xa, xb, 2.34, 3.14, za, zb, "oak_honey")
#   Victorian Turned Oak Capped Newel Posts (flush on landing corner & cleanly clear of X=-2.60 partition!)
for nx, ny, nz0, nz1 in (
    (-2.78, 1.40, Z_F1, Z_F1 + 1.04),
    (-3.90, 1.40, 2.35 + _E, 3.38),
    (-3.90, 2.29, 2.35 + _E, 3.38),
    (-2.78, 2.29, Z_F2 + _E, Z_F2 + 1.04),
):
    B_STAIRS.add_box(nx - 0.055, nx + 0.055, ny - 0.055, ny + 0.055, nz0, nz1, "oak_dark")
    B_STAIRS.add_beveled_box(nx - 0.070, nx + 0.070, ny - 0.070, ny + 0.070, nz1 + _E, nz1 + 0.045, "oak_dark", bevel_w=0.014, segs=2)
#   Sloped Handrails strictly terminating INTO newel posts + 8 vertical oak balusters seated strictly ON TOP of closed outer stringers!
B_STAIRS.add_tube((-2.78, 1.40, Z_F1 + 0.96), (-3.90, 1.40, 3.30), 0.028, "oak_dark", segs=10)
B_STAIRS.add_tube((-3.90, 2.29, 3.30), (-2.78, 2.29, Z_F2 + 0.96), 0.028, "oak_dark", segs=10)
B_STAIRS.add_tube((-3.90, 1.45, 3.30), (-3.90, 2.24, 3.30), 0.026, "oak_dark", segs=10)
for bi in range(1, 9):
    t = bi / 9.0
    bx = -2.78 - t * 1.12
    # Exact stringer top Z along lower flight: Z(x) = (Z_F1+0.22) + ((-2.72 - bx)/(3.90-2.72)) * (2.35 - (Z_F1+0.22))
    s_lo = (Z_F1 + 0.22) + ((-2.72 - bx) / 1.18) * (2.35 - (Z_F1 + 0.22))
    bz_hi = (Z_F1 + 0.96) + t * (3.30 - (Z_F1 + 0.96))
    B_STAIRS.add_box(bx - 0.014, bx + 0.014, 1.386, 1.414, s_lo - 0.01, bz_hi - 0.02, "oak_honey")
    bx2 = -3.90 + t * 1.12
    s_hi = 2.42 + ((bx2 - (-3.90)) / 1.18) * ((Z_F2 + 0.04) - 2.42)
    bz2_hi = 3.30 + t * ((Z_F2 + 0.96) - 3.30)
    B_STAIRS.add_box(bx2 - 0.014, bx2 + 0.014, 2.276, 2.304, s_hi - 0.01, bz2_hi - 0.02, "oak_honey")
#   2F Stairwell Perimeter Oak Guardrail (strictly clear of X=-5.05 & X=-2.60 partition baseboards!)
B_STAIRS.add_box(-4.92, -2.84, 1.36, 1.42, Z_F2 + 0.96, Z_F2 + 1.02, "oak_dark")
B_STAIRS.add_box(-4.92, -2.84, 1.37, 1.41, Z_F2 + _E, Z_F2 + 0.04, "oak_dark")
for bi in range(16):
    bx = -4.88 + bi * (2.00 / 15.0)
    B_STAIRS.add_box(bx - 0.015, bx + 0.015, 1.375, 1.405, Z_F2 + 0.04 + _E, Z_F2 + 0.96 - _E, "oak_honey")

# 2F -> 3F Attic Staircase (X = -2.85 -> -0.40, Y = -1.84 .. -0.68, Z = 3.98 -> 7.30, 14 treads)
for i in range(14):
    xa = -2.85 + i * (2.45 / 14.0) + _E
    xb = -2.85 + (i + 1) * (2.45 / 14.0)
    zb = Z_F2 + (i + 1) * (Z_F3 - Z_F2) / 14.0
    za = Z_F2 + _E if i == 0 else (zb - 0.24)
    B_STAIRS.add_box(xa, xb, -1.84, -0.68, za, zb, "oak_honey")
for sy in (-1.80, -0.72):
    B_STAIRS.add_tube((-2.85, sy, Z_F2 + 0.08), (-0.38, sy, Z_F3 - 0.04), 0.055, "oak_dark", segs=8)
    B_STAIRS.add_tube((-2.78, sy, Z_F2 + 0.98), (-0.40, sy, Z_F3 + 0.98), 0.028, "oak_dark", segs=8)
    B_STAIRS.add_tube((-2.78, sy, Z_F2 + 0.24), (-2.78, sy, Z_F2 + 0.98), 0.026, "oak_dark", segs=8)  # Seated on tread 0!
    B_STAIRS.add_tube((-0.40, sy, Z_F3 - 0.04), (-0.40, sy, Z_F3 + 0.98), 0.026, "oak_dark", segs=8)
# 3F Attic Stairwell Guardrail (clean disjoint corner butt joint at X=-2.84!)
B_STAIRS.add_box(-2.83, -0.40, -0.64, -0.58, Z_F3 + 0.94, Z_F3 + 1.00, "oak_dark")
B_STAIRS.add_box(-2.90, -2.84, -1.88, -0.58, Z_F3 + 0.94, Z_F3 + 1.00, "oak_dark")
for bi in range(14):
    bx = -2.80 + bi * (2.36 / 13.0)
    B_STAIRS.add_box(bx - 0.015, bx + 0.015, -0.625, -0.595, Z_F3 + _E, Z_F3 + 0.94 - _E, "oak_honey")
for bi in range(7):
    by = -1.84 + bi * (1.20 / 6.0)
    B_STAIRS.add_box(-2.885, -2.855, by - 0.015, by + 0.015, Z_F3 + _E, Z_F3 + 0.94 - _E, "oak_honey")


# =============================================================================
# 9. MUSEUM-GRADE FURNISHINGS, LOFT BEDS, KITCHEN, BATHROOMS & SIGNAGE ART
# =============================================================================
def _add_plush_sofa(b, cx, cy, z0, length=2.05, depth=0.86, yaw=0.0, mat_fab="leather_brown"):
    """Smooth convex profile=0.5 beveled plush 3-seat Victorian/lounge sofa (0 sharp blocks!)."""
    # Build in local space and rotate cleanly (axis-aligned yaw in {0, 90, 180, -90} degrees)
    # Local: X = width along sofa, Y = depth (-depth/2 back -> +depth/2 front)
    def _t(lx0, lx1, ly0, ly1):
        c, s = round(math.cos(yaw)), round(math.sin(yaw))
        pts = [(cx + c*x - s*y, cy + s*x + c*y) for x in (lx0, lx1) for y in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
    hw, hd = 0.5 * length, 0.5 * depth
    # 4 oak feet grounded at z0
    for sx in (-hw + 0.12, hw - 0.12):
        for sy in (-hd + 0.12, hd - 0.12):
            x0, x1, y0, y1 = _t(sx - 0.04, sx + 0.04, sy - 0.04, sy + 0.04)
            b.add_box(x0, x1, y0, y1, z0, z0 + 0.12, "oak_dark")
    # Base plinth
    x0, x1, y0, y1 = _t(-hw, hw, -hd, hd)
    b.add_beveled_box(x0, x1, y0, y1, z0 + 0.12 + _E, z0 + 0.28, mat_fab, bevel_w=0.03, segs=3)
    # 3 plump seat cushions (strictly disjoint w/ 6mm tuft seam)
    cw = (length - 0.34) / 3.0
    for i in range(3):
        lx0 = -hw + 0.17 + i * cw + 0.004
        lx1 = lx0 + cw - 0.008
        x0, x1, y0, y1 = _t(lx0, lx1, -hd + 0.22, hd - 0.01)
        b.add_beveled_box(x0, x1, y0, y1, z0 + 0.28 + _E, z0 + 0.45, mat_fab, bevel_w=0.045, segs=3)
    # Rounded plush armrests
    for sx in (-1, 1):
        lx0 = (-hw) if sx < 0 else (hw - 0.16)
        lx1 = (-hw + 0.16) if sx < 0 else hw
        x0, x1, y0, y1 = _t(lx0, lx1, -hd, hd - 0.04)
        b.add_beveled_box(x0, x1, y0, y1, z0 + 0.28 + _E, z0 + 0.64, mat_fab, bevel_w=0.045, segs=3)
    # Clean single-silhouette upholstered backrest flush behind cushions (NO twin-bolster gap!)
    x0, x1, y0, y1 = _t(-hw + 0.165, hw - 0.165, -hd, -hd + 0.215)
    b.add_beveled_box(x0, x1, y0, y1, z0 + 0.28 + _E, z0 + 0.84, mat_fab, bevel_w=0.055, segs=3)


def _add_chair(b, cx, cy, z0, yaw=0.0, mat_seat="oak_honey", mat_leg="dark_metal"):
    """Contoured beveled dining/study chair grounded cleanly at z0."""
    def _t(lx0, lx1, ly0, ly1):
        c, s = round(math.cos(yaw)), round(math.sin(yaw))
        pts = [(cx + c*x - s*y, cy + s*x + c*y) for x in (lx0, lx1) for y in (ly0, ly1)]
        return min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
    for sx in (-0.18, 0.18):
        for sy in (-0.18, 0.18):
            x0, x1, y0, y1 = _t(sx - 0.018, sx + 0.018, sy - 0.018, sy + 0.018)
            b.add_box(x0, x1, y0, y1, z0, z0 + 0.44, mat_leg)
    x0, x1, y0, y1 = _t(-0.22, 0.22, -0.22, 0.22)
    b.add_beveled_box(x0, x1, y0, y1, z0 + 0.44 + _E, z0 + 0.49, mat_seat, bevel_w=0.015, segs=2)
    for sx in (-0.17, 0.17):
        x0, x1, y0, y1 = _t(sx - 0.016, sx + 0.016, -0.21, -0.17)
        b.add_box(x0, x1, y0, y1, z0 + 0.49 + _E, z0 + 0.62 - _E, mat_leg)
    x0, x1, y0, y1 = _t(-0.21, 0.21, -0.22, -0.16)
    b.add_beveled_box(x0, x1, y0, y1, z0 + 0.62, z0 + 0.88, mat_seat, bevel_w=0.015, segs=2)


def _add_toilet(b, cx, cy, z0, face_dir="+Y"):
    """Smooth 24-segment commercial porcelain toilet with contoured bowl, tank, seat ring & chrome flush lever!"""
    b.add_cyl(cx, cy, z0, z0 + 0.22, 0.12, "porcelain", segs=24, r_top=0.14)
    b.add_cyl(cx, cy, z0 + 0.22 + _E, z0 + 0.40, 0.14, "porcelain", segs=24, r_top=0.19)
    b.add_cyl(cx, cy, z0 + 0.40 + _E, z0 + 0.43, 0.195, "porcelain", segs=24, r_top=0.195)
    dx, dy = {"+Y": (0, -0.24), "-Y": (0, 0.24), "+X": (-0.24, 0), "-X": (0.24, 0)}[face_dir]
    if abs(dy) > 0:
        b.add_beveled_box(cx - 0.21, cx + 0.21, cy + dy - 0.09, cy + dy + 0.09, z0 + 0.36, z0 + 0.80, "porcelain", bevel_w=0.02, segs=2)
        b.add_box(cx + 0.12, cx + 0.24, cy + dy - 0.11, cy + dy - 0.07, z0 + 0.72, z0 + 0.75, "stainless")
    else:
        b.add_beveled_box(cx + dx - 0.09, cx + dx + 0.09, cy - 0.21, cy + 0.21, z0 + 0.36, z0 + 0.80, "porcelain", bevel_w=0.02, segs=2)
        b.add_box(cx + dx - 0.11, cx + dx - 0.07, cy + 0.12, cy + 0.24, z0 + 0.72, z0 + 0.75, "stainless")


def _add_ceiling_fan(b, cx, cy, z_ceil):
    """Authentic Victorian/FRUP 5-blade flat-paddle white ceiling fan w/ brass downrod & 3-bulb light kit (S05B!)"""
    b.add_cyl(cx, cy, z_ceil - 0.06, z_ceil, 0.09, "trim_white", segs=16)
    b.add_cyl(cx, cy, z_ceil - 0.28, z_ceil - 0.06 - _E, 0.018, "brass", segs=12)
    b.add_cyl(cx, cy, z_ceil - 0.38, z_ceil - 0.28 - _E, 0.14, "trim_white", segs=20)
    # 5 sleek tapered flat white wood fan paddles radially spaced 72 deg (1.4cm thin!)
    for bi in range(5):
        ang = math.radians(bi * 72.0 + 18.0)
        b.add_fan_blade(cx, cy, z_ceil - 0.33, ang, 0.13, 0.60, 0.085, 0.140, 0.014, "trim_white")
    # 3 glowing warm tulip globes beneath hub
    for gi in range(3):
        ang = math.radians(gi * 120.0)
        gx = cx + 0.11 * math.cos(ang); gy = cy + 0.11 * math.sin(ang)
        b.add_cyl(gx, gy, z_ceil - 0.48, z_ceil - 0.38 - _E, 0.042, "led_warm", segs=12, r_top=0.022)


def _add_loft_bed_desk(b, x0, x1, y0, y1, z0, mat_bed="fabric_navy", desk_under=True, ceiling_high=True):
    """Signature Chauncey Cooperative custom natural-wood loft bed with under-loft study desk & ladder (S05B!)."""
    z_deck = z0 + (1.68 if ceiling_high else 0.44)
    # 4 sturdy 9x9cm pine corner posts grounded at z0
    for px in (x0 + 0.045, x1 - 0.045):
        for py in (y0 + 0.045, y1 - 0.045):
            b.add_box(px - 0.045, px + 0.045, py - 0.045, py + 0.045, z0, z_deck + 0.38, "pine_loft")
    # Perimeter frame rails & slatted deck
    b.add_box(x0 + 0.09 + _E, x1 - 0.09 - _E, y0, y0 + 0.05, z_deck - 0.14, z_deck, "pine_loft")
    b.add_box(x0 + 0.09 + _E, x1 - 0.09 - _E, y1 - 0.05, y1, z_deck - 0.14, z_deck, "pine_loft")
    b.add_box(x0, x0 + 0.05, y0 + 0.09 + _E, y1 - 0.09 - _E, z_deck - 0.14, z_deck, "pine_loft")
    b.add_box(x1 - 0.05, x1, y0 + 0.09 + _E, y1 - 0.09 - _E, z_deck - 0.14, z_deck, "pine_loft")
    b.add_box(x0 + 0.05 + _E, x1 - 0.05 - _E, y0 + 0.05 + _E, y1 - 0.05 - _E, z_deck - 0.07, z_deck - 0.01, "pine_loft")
    # Smooth beveled mattress + plump white pillow
    b.add_beveled_box(x0 + 0.08, x1 - 0.08, y0 + 0.08, y1 - 0.08, z_deck - 0.01 + _E, z_deck + 0.22, mat_bed, bevel_w=0.04, segs=3)
    if (x1 - x0) >= (y1 - y0):
        b.add_beveled_box(x0 + 0.14, x0 + 0.56, y0 + 0.18, y1 - 0.18, z_deck + 0.22 + _E, z_deck + 0.34, "fabric_white", bevel_w=0.03, segs=2)
    else:
        b.add_beveled_box(x0 + 0.18, x1 - 0.18, y0 + 0.14, y0 + 0.56, z_deck + 0.22 + _E, z_deck + 0.34, "fabric_white", bevel_w=0.03, segs=2)
    # Upper safety guardrail + ladder rungs + under-loft study desk & chair (for lofted beds!)
    if ceiling_high:
        b.add_box(x0 + 0.09 + _E, x1 - 0.09 - _E, y0 + 0.01, y0 + 0.04, z_deck + 0.28, z_deck + 0.35, "pine_loft")
        b.add_box(x0 + 0.09 + _E, x1 - 0.09 - _E, y1 - 0.04, y1 - 0.01, z_deck + 0.28, z_deck + 0.35, "pine_loft")
        # Ladder rungs on x0 end
        for ri in range(5):
            rz = z0 + 0.30 + ri * 0.32
            b.add_box(x0 + 0.02, x0 + 0.06, y0 + 0.10, y0 + 0.55, rz, rz + 0.035, "pine_loft")
        if desk_under:
            dx0, dx1 = x0 + 0.45, x1 - 0.16
            dy0, dy1 = y0 + 0.14, y1 - 0.14
            b.add_box(dx0, dx1, dy0, dy1, z0 + 0.72, z0 + 0.76, "oak_honey")
            for lx in (dx0 + 0.04, dx1 - 0.04):
                for ly in (dy0 + 0.04, dy1 - 0.04):
                    b.add_box(lx - 0.025, lx + 0.025, ly - 0.025, ly + 0.025, z0, z0 + 0.72 - _E, "dark_metal")
            # Laptop / monitor on desk
            mx, my = 0.5 * (dx0 + dx1), 0.5 * (dy0 + dy1)
            b.add_box(mx - 0.18, mx + 0.18, my - 0.12, my + 0.12, z0 + 0.76 + _E, z0 + 0.78, "dark_metal")
            b.add_box(mx - 0.17, mx + 0.17, my + 0.08, my + 0.11, z0 + 0.78 + _E, z0 + 1.02, "dark_metal")


# --- 9.1 LEVEL 1 FURNISHINGS (Red Living Room, Blue Chapter Room S05A, Foyer, Central Hall, Kitchen, Study, Half Bath) ---
# A. 1F Red-Walled Living Room (R01-F04: BOTH West X=2.85 & South Y=-1.90 archways 100% OPEN walkable!)
B_L1_FURN.add_box(4.25, 6.95, -1.20, 1.20, Z_F1 + 0.008, Z_F1 + 0.020, "rug_persian")  # Persian area rug
_add_plush_sofa(B_L1_FURN, 5.40,  1.32, Z_F1, length=2.05, depth=0.84, yaw=math.pi, mat_fab="leather_brown")      # North sofa facing South
_add_plush_sofa(B_L1_FURN, 6.94,  0.02, Z_F1, length=1.95, depth=0.84, yaw=0.5*math.pi, mat_fab="leather_brown")  # East sofa facing West (clears West arch!)
_add_plush_sofa(B_L1_FURN, 3.60,  1.32, Z_F1, length=0.92, depth=0.84, yaw=math.pi, mat_fab="leather_brown")      # Club armchair strictly North of West arch!
# Solid oak coffee table centered on rug cleanly clear of West & South entry circulation
B_L1_FURN.add_beveled_box(4.85, 6.00, -0.45, 0.35, Z_F1 + 0.42, Z_F1 + 0.47, "oak_dark", bevel_w=0.012, segs=2)
for lx in (4.94, 5.91):
    for ly in (-0.36, 0.26):
        B_L1_FURN.add_box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, Z_F1 + 0.021, Z_F1 + 0.42 - _E, "oak_dark")
# Framed House Composite over North Living Room wall (X=3.55..4.45, clear of N1-1 window X=5.01..5.89!)
B_L1_FURN.add_box(3.55, 4.45, YI_NF - 0.038, YI_NF - _E, 1.88, 2.66, "oak_dark")
B_SIGN.add_box(3.60, 4.40, YI_NF - 0.048, YI_NF - 0.040, 1.93, 2.61, "tex_composite", fit_face="-Y")
# Oak Media Credenza & Widescreen TV on West wall South pier (strictly South of West archway Y=-0.55..+0.75!)
B_L1_FURN.add_box(3.02, 3.52, -1.72, -0.78, Z_F1, Z_F1 + 0.62, "oak_dark")
B_L1_FURN.add_box(3.18, 3.32, -1.54, -0.96, Z_F1 + 0.62 + _E, Z_F1 + 0.68, "dark_metal")
B_L1_FURN.add_box(3.21, 3.29, -1.64, -0.86, Z_F1 + 0.68 + _E, Z_F1 + 1.28, "dark_metal")
B_SIGN.add_box(3.292, 3.304, -1.61, -0.89, Z_F1 + 0.71, Z_F1 + 1.25, "tex_tv", fit_face="+X")
_add_ceiling_fan(B_L1_FURN, 5.35, 0.00, Z_C1)

# B. 1F Entry Foyer & Furnished 1F Central Hall (R01-F04: Persian runner, oak hall console w/ lamp & mirror, NE hall bench & coat hooks!)
B_L1_FURN.add_box(3.15, 4.15, -3.26, -2.86, Z_F1 + 0.42, Z_F1 + 0.46, "oak_honey")
for lx in (3.22, 4.08):
    for ly in (-3.22, -2.90):
        B_L1_FURN.add_box(lx - 0.025, lx + 0.025, ly - 0.025, ly + 0.025, Z_F1, Z_F1 + 0.42 - _E, "oak_dark")
# Central Hall woven Persian runner rug + oak console table w/ brass table lamp + framed hall mirror!
B_L1_FURN.add_box(-1.15, 2.35, -1.55, -0.25, Z_F1 + 0.008, Z_F1 + 0.018, "rug_persian")
B_L1_FURN.add_box(-1.55, -0.15, -3.28, -2.84, Z_F1 + 0.76, Z_F1 + 0.80, "oak_dark")
for lx in (-1.48, -0.22):
    for ly in (-3.22, -2.90):
        B_L1_FURN.add_box(lx - 0.025, lx + 0.025, ly - 0.025, ly + 0.025, Z_F1, Z_F1 + 0.76 - _E, "oak_dark")
B_L1_FURN.add_cyl(-0.85, -3.06, Z_F1 + 0.80 + _E, Z_F1 + 1.12, 0.045, "brass", segs=12, r_top=0.025)
B_L1_FURN.add_cyl(-0.85, -3.06, Z_F1 + 1.12 + _E, Z_F1 + 1.34, 0.14, "led_warm", segs=16, r_top=0.09)
B_L1_FURN.add_box(-1.35, -0.35, -3.32, -3.29, Z_F1 + 1.38, Z_F1 + 2.16, "oak_dark")
B_L1_FURN.add_box(-1.30, -0.40, -3.288, -3.278, Z_F1 + 1.43, Z_F1 + 2.11, "mirror")
# NE Central Hall coat bench + brass coat-hook rail (X=+0.80..+2.30, Y=+2.68..+3.14)
B_L1_FURN.add_box(0.85, 2.25, 2.70, 3.12, Z_F1 + 0.44, Z_F1 + 0.48, "oak_honey")
for lx in (0.92, 2.18):
    for ly in (2.75, 3.07):
        B_L1_FURN.add_box(lx - 0.025, lx + 0.025, ly - 0.025, ly + 0.025, Z_F1, Z_F1 + 0.44 - _E, "oak_dark")
B_L1_FURN.add_box(0.85, 2.25, 3.14, 3.17, Z_F1 + 1.52, Z_F1 + 1.66, "oak_dark")
for hx in (1.02, 1.32, 1.62, 1.92, 2.10):
    B_L1_FURN.add_box(hx - 0.014, hx + 0.014, 3.10, 3.138, Z_F1 + 1.56, Z_F1 + 1.62, "brass")
# Ceiling foyer warm globe fixture
B_L1_FURN.add_cyl(5.20, -2.65, Z_C1 - 0.06, Z_C1, 0.12, "brass", segs=16)
B_L1_FURN.add_cyl(5.20, -2.65, Z_C1 - 0.24, Z_C1 - 0.06 - _E, 0.10, "led_warm", segs=16, r_top=0.06)

# C. 1F Blue-Paneled Chapter & Dining Room (S05A! X=-1.95..+7.50, Y=-6.15..-3.48)
# R01-F06: Flush 3mm matte painted wall mural (6.5mm clear of -3.47 wall for 0 SAT at 6mm, plaster_blue thin edges -> ZERO shadow/bleed!)
B_SIGN.add_box(-1.60, 0.80, -3.4795, -3.4765, 1.95, 2.85, "plaster_blue", face_mats={"-Y": "tex_mural"}, fit_face="-Y")
# Framed Vintage House Composite Portrait centered between South windows SG1-E & SG1-W (X=+0.40, Y=-6.15, S05A!)
B_L1_FURN.add_box(-0.08, 0.88, YI_SC + _E, YI_SC + 0.036, 1.85, 2.62, "oak_dark")
B_SIGN.add_box(-0.03, 0.83, YI_SC + 0.038, YI_SC + 0.048, 1.90, 2.57, "tex_composite", fit_face="+Y")
# Cooperative "CHAUNCEY HOUSE JOBS" Weekly Duty Board on West Chapter Wall (cleanly North of SW furring Y=-5.46!)
B_L1_FURN.add_box(-1.95, -1.91, -5.42, -4.68, 1.65, 2.42, "oak_honey")
B_SIGN.add_box(-1.908, -1.898, -5.38, -4.72, 1.70, 2.37, "tex_jobs_board", fit_face="+X")
# Twin Long Honey-Oak Cooperative Dining / Chapter Tables seating 14 members (cleanly clear of legs, walls & SE1-1!)
for tx, ty, tw, td, n_side, co in ((0.45, -4.85, 3.20, 1.00, 4, 0.22), (5.10, -4.22, 2.40, 0.72, 3, 0.12)):
    B_L1_FURN.add_beveled_box(tx - 0.5*tw, tx + 0.5*tw, ty - 0.5*td, ty + 0.5*td, Z_F1 + 0.72, Z_F1 + 0.77, "oak_honey", bevel_w=0.015, segs=2)
    for lx in (tx - 0.5*tw + 0.12, tx + 0.5*tw - 0.12):
        for ly in (ty - 0.5*td + 0.10, ty + 0.5*td - 0.10):
            B_L1_FURN.add_box(lx - 0.035, lx + 0.035, ly - 0.035, ly + 0.035, Z_F1, Z_F1 + 0.72 - _E, "oak_dark")
    for ci in range(n_side):
        cx_c = (tx - 0.5*tw + 0.52) + ci * ((tw - 1.04) / max(1, n_side - 1))
        _add_chair(B_L1_FURN, cx_c, ty - 0.5*td - co, Z_F1, yaw=0.0, mat_seat="oak_honey", mat_leg="dark_metal")
        _add_chair(B_L1_FURN, cx_c, ty + 0.5*td + co, Z_F1, yaw=math.pi, mat_seat="oak_honey", mat_leg="dark_metal")
# Oak Sideboard Buffet along East wall of Chapter Room (X=+6.95..+7.50, Y=-4.85..-3.65)
B_L1_FURN.add_box(6.95, 7.49, -4.85, -3.65, Z_F1, Z_F1 + 0.86, "oak_dark")
B_L1_FURN.add_box(6.93, 7.50, -4.87, -3.63, Z_F1 + 0.86 + _E, Z_F1 + 0.90, "oak_honey")
# Warm brass pendant chandeliers over both chapter/dining tables!
for px, py in ((0.45, -4.85), (5.00, -4.22)):
    B_L1_FURN.add_cyl(px, py, Z_C1 - 0.55, Z_C1, 0.016, "brass", segs=10)
    B_L1_FURN.add_cyl(px, py, Z_C1 - 0.68, Z_C1 - 0.55 - _E, 0.22, "led_warm", segs=16, r_top=0.10)

# D. 1F Commercial Cooperative Kitchen (X=-7.80..-5.15, Y=-2.50..+3.16, cleanly separated from Stair Hall!) & West Shed Pantry!
# North Wall Commercial 6-Burner Stainless Gas Range (strictly West of N1-DOOR X=-6.20!) + Overhead Range Hood
B_KITCH.add_box(-7.32, -6.32, 2.42, 3.16, Z_F1, Z_F1 + 0.90, "stainless")  # Commercial range body
# Oven door frame, handle & burner control knobs on South face of range (Y=2.40..2.42)
B_KITCH.add_box(-7.22, -6.42, 2.39, 2.418, Z_F1 + 0.14, Z_F1 + 0.66, "dark_metal")
B_KITCH.add_box(-7.15, -6.49, 2.35, 2.388, Z_F1 + 0.58, Z_F1 + 0.62, "stainless")
for kx in (-7.18, -7.00, -6.82, -6.64, -6.46):
    B_KITCH.add_cyl(kx, 2.395, Z_F1 + 0.78, Z_F1 + 0.82, 0.022, "dark_metal", segs=10)
for bx in (-7.14, -6.82, -6.50):
    for by in (2.60, 2.95):
        B_KITCH.add_cyl(bx, by, Z_F1 + 0.90 + _E, Z_F1 + 0.93, 0.11, "dark_metal", segs=14)  # 6 cast-iron burners
# Brushed stainless range hood mounted to ceiling/North wall directly opposite exterior exhaust at X=-6.75!
B_KITCH.add_box(-7.36, -6.28, 2.34, 3.16, Z_F1 + 1.98, Z_F1 + 2.45, "stainless")
B_KITCH.add_box(-7.00, -6.60, 2.65, 3.16, Z_F1 + 2.45 + _E, Z_C1, "stainless")
# West Wall Oak Shaker Cabinets & Hollowed 3D Stainless Commercial Dishwashing Sink (X=-7.82..-7.15, Y=+0.15..+2.34, clear of range!)
B_KITCH.add_box(XI_W, -7.15, 0.15, 2.34, Z_F1, Z_F1 + 0.64, "oak_honey")  # Lower cabinet body cleanly below hollow bowls!
B_KITCH.add_box(-7.20, -7.15, 0.15, 2.34, Z_F1 + 0.64 + _E, Z_F1 + 0.85, "oak_honey")  # Front shaker apron hiding bowls!
B_KITCH.add_hollow_sink_counter(XI_W, -7.12, 0.15, 2.34, Z_F1 + 0.90, "granite_counter", "stainless", [(-7.46, 1.15), (-7.46, 1.75)], r_x=0.20, r_y=0.22, depth=0.18)
B_KITCH.add_cyl(-7.70, 1.45, Z_F1 + 0.90 + _E, Z_F1 + 1.24, 0.018, "stainless", segs=12)
B_KITCH.add_box(-7.70, -7.45, 1.43, 1.47, Z_F1 + 1.24 + _E, Z_F1 + 1.28, "stainless")
# Lower shaker cabinet door frames & brushed stainless pulls (East face X=-7.15)
for dy0, dy1 in ((0.20, 0.70), (0.74, 1.24), (1.28, 1.78), (1.82, 2.30)):
    B_KITCH.add_box(-7.148, -7.132, dy0, dy1, Z_F1 + 0.10, Z_F1 + 0.80, "oak_dark")
    B_KITCH.add_box(-7.130, -7.116, dy0 + 0.05, dy1 - 0.05, Z_F1 + 0.15, Z_F1 + 0.75, "oak_honey")
    B_KITCH.add_box(-7.114, -7.094, dy1 - 0.08, dy1 - 0.06, Z_F1 + 0.58, Z_F1 + 0.72, "stainless")
# Upper oak shaker wall cabinets strictly FLUSH against XI_W = -7.82 w/ crown trim & door frames (0 floating!)
B_KITCH.add_box(XI_W, -7.42, 0.18, 1.04, Z_F1 + 1.55, Z_F1 + 2.38, "oak_honey")
B_KITCH.add_box(XI_W, -7.39, 0.16, 1.06, Z_F1 + 2.38 + _E, Z_F1 + 2.44, "oak_dark")  # Upper crown trim
for dy0, dy1 in ((0.22, 0.60), (0.64, 1.00)):
    B_KITCH.add_box(-7.418, -7.402, dy0, dy1, Z_F1 + 1.60, Z_F1 + 2.34, "oak_dark")
    B_KITCH.add_box(-7.400, -7.386, dy0 + 0.04, dy1 - 0.04, Z_F1 + 1.64, Z_F1 + 2.30, "oak_honey")
    B_KITCH.add_box(-7.384, -7.364, dy0 + 0.06, dy0 + 0.08, Z_F1 + 1.66, Z_F1 + 1.78, "stainless")
# Double Stainless Commercial Refrigerator / Freezer (South kitchen wall X=-7.45..-5.85, Y=-2.50..-1.72)
B_KITCH.add_box(-7.45, -5.85, -2.50, -1.72, Z_F1, Z_F1 + 2.08, "stainless")
for hx in (-6.72, -6.58):
    B_KITCH.add_box(hx - 0.015, hx + 0.015, -1.718, -1.66, Z_F1 + 0.82, Z_F1 + 1.48, "dark_metal")
# R01-F04: Articulated Butcher-Block Cooperative Prep Island w/ recessed toe-kick, shaker doors/drawers, pulls & prep props!
B_KITCH.add_box(-5.82, -4.18, -0.62, 0.12, Z_F1, Z_F1 + 0.10, "oak_dark")                  # Recessed toe-kick
B_KITCH.add_box(-5.88, -4.12, -0.68, 0.18, Z_F1 + 0.10 + _E, Z_F1 + 0.86, "oak_honey")     # Island cabinet body
# Articulated shaker doors & top drawers with brushed stainless bar pulls on South & North island faces (0 SAT!)
for sy_f, sgn in ((-0.68, -1), (0.18, +1)):
    f0 = sy_f + (0.002 if sgn > 0 else -0.014)
    f1 = sy_f + (0.014 if sgn > 0 else -0.002)
    m0 = sy_f + (0.016 if sgn > 0 else -0.026)
    m1 = sy_f + (0.026 if sgn > 0 else -0.016)
    p0 = sy_f + (0.028 if sgn > 0 else -0.042)
    p1 = sy_f + (0.042 if sgn > 0 else -0.028)
    for ix0, ix1 in ((-5.82, -5.28), (-5.24, -4.70), (-4.66, -4.18)):
        # Top shaker drawer + horizontal pull
        B_KITCH.add_box(ix0, ix1, f0, f1, Z_F1 + 0.68, Z_F1 + 0.83, "oak_dark")
        B_KITCH.add_box(ix0 + 0.04, ix1 - 0.04, p0, p1, Z_F1 + 0.745, Z_F1 + 0.765, "stainless")
        # Lower shaker door frame + proud honey panel + vertical pull (strictly disjoint along Y!)
        B_KITCH.add_box(ix0, ix1, f0, f1, Z_F1 + 0.13, Z_F1 + 0.65, "oak_dark")
        B_KITCH.add_box(ix0 + 0.045, ix1 - 0.045, m0, m1, Z_F1 + 0.18, Z_F1 + 0.60, "oak_honey")
        B_KITCH.add_box(ix1 - 0.08, ix1 - 0.06, p0, p1, Z_F1 + 0.44, Z_F1 + 0.58, "stainless")
# End-panel shaker trim on East & West island faces (strictly disjoint along X!)
for ex_f, sgn in ((-4.12, +1), (-5.88, -1)):
    e0 = ex_f + (0.002 if sgn > 0 else -0.014)
    e1 = ex_f + (0.014 if sgn > 0 else -0.002)
    em0 = ex_f + (0.016 if sgn > 0 else -0.026)
    em1 = ex_f + (0.026 if sgn > 0 else -0.016)
    B_KITCH.add_box(e0, e1, -0.62, 0.12, Z_F1 + 0.14, Z_F1 + 0.82, "oak_dark")
    B_KITCH.add_box(em0, em1, -0.55, 0.05, Z_F1 + 0.20, Z_F1 + 0.76, "oak_honey")
# Generous overhanging beveled butcher-block countertop + cutting board & stainless prep bowl
B_KITCH.add_beveled_box(-5.98, -4.02, -0.78, 0.28, Z_F1 + 0.86 + _E, Z_F1 + 0.92, "pine_loft", bevel_w=0.014, segs=2)
B_KITCH.add_beveled_box(-5.45, -4.95, -0.45, -0.10, Z_F1 + 0.92 + _E, Z_F1 + 0.95, "oak_dark", bevel_w=0.008, segs=2)
B_KITCH.add_cyl(-4.52, -0.25, Z_F1 + 0.92 + _E, Z_F1 + 1.06, 0.11, "stainless", segs=16, r_top=0.15)
# Kitchen ceiling cool LED troffers
for lx in (-6.20, -4.20):
    B_KITCH.add_box(lx - 0.65, lx + 0.65, -0.60, -0.35, Z_C1 - 0.06, Z_C1, "led_cool")
# R01-F04: Stocked 1F West Shed Dry-Goods Pantry Shelving visibly flanking West Pantry window through archway!
B_KITCH.add_box(-11.60, -10.30, -2.30, -1.60, Z_F1, Z_F1 + 0.88, "trim_white")  # Chest freezer
for sy in (0.65, -2.10):
    for sx in (-10.10, -8.50):
        B_KITCH.add_box(sx - 0.025, sx + 0.025, sy - 0.20, sy + 0.20, Z_F1, Z_F1 + 1.85, "dark_metal")
    for shz in (0.35, 0.85, 1.35, 1.76):
        B_KITCH.add_box(-10.15, -8.45, sy - 0.23, sy + 0.23, Z_F1 + shz, Z_F1 + shz + 0.03, "pine_loft")
# Prominent stocked dry-goods shelving rack flanking West Pantry window (strictly below 2.75m West shed roof slope -> 0 roof poke-through!)
for py0, py1 in ((-1.48, -1.08), (-0.20, 0.55)):
    for py_p in (py0 + 0.03, py1 - 0.03):
        for px_p in (-11.64, -11.24):
            B_KITCH.add_box(px_p - 0.02, px_p + 0.02, py_p - 0.02, py_p + 0.02, Z_F1, Z_F1 + 1.56, "dark_metal")
    for si, shz in enumerate((0.34, 0.74, 1.14, 1.48)):
        B_KITCH.add_box(-11.67, -11.21, py0, py1, Z_F1 + shz, Z_F1 + shz + 0.03, "pine_loft")
        # Stocked colorful dry-goods boxes & stainless canisters seated cleanly on shelves (max Z = 2.45m < 2.68m shed soffit!)
        b_mats = ("pantry_box_blue", "pantry_box_red", "pantry_box_gold", "stainless")
        bm_k = b_mats[si % len(b_mats)]
        B_KITCH.add_box(-11.58, -11.28, py0 + 0.06, py0 + 0.24, Z_F1 + shz + 0.03 + _E, Z_F1 + shz + 0.25, bm_k)
        if (py1 - py0) > 0.55:
            B_KITCH.add_box(-11.58, -11.28, py0 + 0.30, py0 + 0.50, Z_F1 + shz + 0.03 + _E, Z_F1 + shz + 0.22, b_mats[(si + 1) % len(b_mats)])
            B_KITCH.add_cyl(-11.42, py1 - 0.14, Z_F1 + shz + 0.03 + _E, Z_F1 + shz + 0.22, 0.075, "stainless", segs=12)

# E. 1F SW House Study / Library & Rear Mudroom (X=-7.78..-2.12, Y=-5.42..-2.70)
B_L1_FURN.add_beveled_box(-5.55, -3.65, -4.65, -3.65, Z_F1 + 0.72, Z_F1 + 0.77, "oak_honey", bevel_w=0.012, segs=2)
for lx in (-5.45, -3.75):
    for ly in (-4.55, -3.75):
        B_L1_FURN.add_box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, Z_F1, Z_F1 + 0.72 - _E, "oak_dark")
for cx_s in (-5.05, -4.15):
    _add_chair(B_L1_FURN, cx_s, -4.90, Z_F1, yaw=0.0, mat_seat="oak_honey")
    _add_chair(B_L1_FURN, cx_s, -3.40, Z_F1, yaw=math.pi, mat_seat="oak_honey")
# Built-in Oak Bookcase along North Study Wall (X=-7.40..-5.80, Y=-2.74..-3.12)
B_L1_FURN.add_box(-7.40, -5.80, -3.08, -2.70, Z_F1, Z_F1 + 2.05, "oak_dark")
for shz in (0.45, 0.90, 1.35, 1.80):
    B_L1_FURN.add_box(-7.34, -5.86, -3.10, -2.74, Z_F1 + shz, Z_F1 + shz + 0.03, "oak_honey")
# Rear SW Mudroom Coat Bench & Lockers (X=-8.75..-8.12, Y=-5.40..-4.75)
B_L1_FURN.add_box(-8.74, -8.12, -5.40, -4.88, Z_F1, Z_F1 + 0.46, "oak_honey")

# F. 1F Half Bath (X=-1.94..+0.52, Y=+1.38..+3.16)
B_L1_FURN.add_box(-1.85, -0.75, 2.58, 3.16, Z_F1, Z_F1 + 0.62, "oak_honey")
B_L1_FURN.add_box(-1.85, -0.75, 2.58, 2.63, Z_F1 + 0.62 + _E, Z_F1 + 0.79, "oak_honey")
B_L1_FURN.add_hollow_sink_counter(-1.85, -0.75, 2.58, 3.16, Z_F1 + 0.84, "granite_counter", "porcelain", [(-1.30, 2.86)], r_x=0.20, r_y=0.16, depth=0.14)
B_L1_FURN.add_cyl(-1.30, 3.08, Z_F1 + 0.84 + _E, Z_F1 + 0.98, 0.016, "stainless", segs=12)
B_L1_FURN.add_box(-1.315, -1.285, 2.90, 3.08, Z_F1 + 0.98 + _E, Z_F1 + 1.01, "stainless")
B_L1_FURN.add_box(-1.72, -0.88, 3.14, 3.165, Z_F1 + 1.10, Z_F1 + 1.98, "mirror")
_add_toilet(B_L1_FURN, 0.05, 2.72, Z_F1, face_dir="-Y")


# --- 9.2 LEVEL 2 FURNISHINGS (FRUP S05B + Member Rooms 2-5 + 2F Communal Men's Bathroom!) ---
# A. Room 1: "Front Room Upper" (FRUP, X=+2.95..+7.50, Y=-4.95..+1.82, R01-F06 North loft shifted clear of N2-1 window trim!)
_add_loft_bed_desk(B_L2_FURN, 2.98, 4.86,  0.76,  1.80, Z_F2, mat_bed="fabric_navy", desk_under=True, ceiling_high=True)   # North loft bed (5.5cm clear of N2-1 casing!)
_add_loft_bed_desk(B_L2_FURN, 3.15, 5.15, -4.90, -3.85, Z_F2, mat_bed="fabric_gold", desk_under=True, ceiling_high=True)   # South loft bed
_add_chair(B_L2_FURN, 4.10,  0.40, Z_F2, yaw=0.0, mat_seat="drape_charcoal")
_add_chair(B_L2_FURN, 4.35, -3.50, Z_F2, yaw=math.pi, mat_seat="drape_charcoal")
# Dark privacy drape valence hanging beneath North loft edge (exact S05B detail!)
B_L2_FURN.add_box(3.08, 4.76, 0.73, 0.76, Z_F2 + 1.25, Z_F2 + 1.54, "drape_charcoal")
# Beige plush sofa along South-center wall facing TV + mini-fridge (S05B!)
_add_plush_sofa(B_L2_FURN, 6.25, -2.20, Z_F2, length=1.95, depth=0.84, yaw=0.0, mat_fab="fabric_beige")
# Entertainment TV & Mini-Fridge Console on North wall (X=5.75..7.35, Y=+1.28..+1.80)
B_L2_FURN.add_box(5.95, 6.55, 1.28, 1.80, Z_F2, Z_F2 + 0.82, "dark_metal")   # Dorm mini-fridge
B_L2_FURN.add_box(5.96, 6.54, 1.26, 1.278, Z_F2 + 0.56, Z_F2 + 0.58, "stainless")  # Freezer door seam
B_L2_FURN.add_box(6.46, 6.49, 1.24, 1.278, Z_F2 + 0.34, Z_F2 + 0.52, "stainless")  # Mini-fridge handle
B_L2_FURN.add_box(6.60, 7.35, 1.28, 1.80, Z_F2, Z_F2 + 0.56, "oak_dark")     # TV stand
B_L2_FURN.add_box(6.64, 6.96, 1.262, 1.278, Z_F2 + 0.08, Z_F2 + 0.48, "oak_honey")
B_L2_FURN.add_box(7.00, 7.31, 1.262, 1.278, Z_F2 + 0.08, Z_F2 + 0.48, "oak_honey")
B_L2_FURN.add_box(6.66, 7.28, 1.48, 1.56, Z_F2 + 0.56 + _E, Z_F2 + 1.06, "dark_metal")
B_SIGN.add_box(6.68, 7.26, 1.466, 1.478, Z_F2 + 0.59, Z_F2 + 1.03, "tex_tv", fit_face="-Y")
# Framed Purdue Boilermakers / Chauncey Posters on East wall & North wall (visible in S05B shot!)
B_L2_FURN.add_box(XI_E - 0.032, XI_E - _E, -1.96, -1.24, Z_F2 + 1.38, Z_F2 + 2.26, "oak_dark")
B_SIGN.add_box(XI_E - 0.042, XI_E - 0.034, -1.92, -1.28, Z_F2 + 1.42, Z_F2 + 2.22, "tex_poster", fit_face="-X")
B_L2_FURN.add_box(6.10, 6.82, YI_NF - 0.032, YI_NF - _E, Z_F2 + 1.38, Z_F2 + 2.26, "oak_dark")
B_SIGN.add_box(6.14, 6.78, YI_NF - 0.042, YI_NF - 0.034, Z_F2 + 1.42, Z_F2 + 2.22, "tex_poster", fit_face="-Y")
# Authentic 5-blade flat-paddle white ceiling fan w/ 3-bulb light kit (S05B!)
_add_ceiling_fan(B_L2_FURN, 5.45, -1.55, Z_C2)

# B. Room 2 (South Cross-Gable Member Room, X=-1.94..+2.76, Y=-6.14..-2.10, egress to 2F Fire Escape!)
_add_loft_bed_desk(B_L2_FURN, -1.85, -0.80, -4.85, -2.85, Z_F2, mat_bed="fabric_navy", desk_under=True, ceiling_high=True)
_add_loft_bed_desk(B_L2_FURN,  1.65,  2.70, -4.85, -2.85, Z_F2, mat_bed="fabric_gold", desk_under=True, ceiling_high=True)
_add_chair(B_L2_FURN, -0.45, -3.85, Z_F2, yaw=-0.5*math.pi, mat_seat="drape_charcoal")
_add_chair(B_L2_FURN,  1.30, -3.85, Z_F2, yaw= 0.5*math.pi, mat_seat="drape_charcoal")
B_L2_FURN.add_box(0.05, 0.85, -2.56, -2.10, Z_F2, Z_F2 + 0.92, "oak_honey")  # Shared dresser
_add_ceiling_fan(B_L2_FURN, 0.42, -4.15, Z_C2)

# C. Room 3 (SW Member Room, X=-7.78..-2.12, Y=-5.42..-2.10)
_add_loft_bed_desk(B_L2_FURN, -7.65, -5.65, -5.35, -4.30, Z_F2, mat_bed="fabric_navy", desk_under=True, ceiling_high=True)
_add_loft_bed_desk(B_L2_FURN, -4.10, -2.20, -3.20, -2.15, Z_F2, mat_bed="fabric_gold", desk_under=True, ceiling_high=True)
_add_chair(B_L2_FURN, -6.55, -3.90, Z_F2, yaw=math.pi, mat_seat="drape_charcoal")
_add_chair(B_L2_FURN, -3.15, -3.55, Z_F2, yaw=0.0, mat_seat="drape_charcoal")
_add_ceiling_fan(B_L2_FURN, -5.00, -3.75, Z_C2)

# D. Room 4 (NW Member Room, X=-7.78..-5.70, Y=-1.90..+3.14)
_add_loft_bed_desk(B_L2_FURN, -7.65, -6.60, 0.95, 2.95, Z_F2, mat_bed="fabric_navy", desk_under=True, ceiling_high=True)
_add_chair(B_L2_FURN, -6.25, 1.95, Z_F2, yaw=-0.5*math.pi, mat_seat="drape_charcoal")
B_L2_FURN.add_box(-7.74, -7.24, -1.45, -0.45, Z_F2, Z_F2 + 0.92, "oak_honey")  # Dresser
B_L2_FURN.add_cyl(-6.75, 0.40, Z_C2 - 0.16, Z_C2, 0.14, "led_warm", segs=16)

# E. Room 5 (North Center Member Room, X=-2.50..+0.30, Y=+0.20..+3.14)
_add_loft_bed_desk(B_L2_FURN, -2.44, -0.44, 1.95, 3.00, Z_F2, mat_bed="fabric_gold", desk_under=True, ceiling_high=True)
_add_chair(B_L2_FURN, -1.44, 1.55, Z_F2, yaw=0.0, mat_seat="drape_charcoal")
B_L2_FURN.add_box(-0.26, 0.28, 0.55, 1.55, Z_F2, Z_F2 + 0.92, "oak_honey")
B_L2_FURN.add_cyl(-1.10, 1.65, Z_C2 - 0.16, Z_C2, 0.14, "led_warm", segs=16)

# F. 2F Communal Men's Bathroom (X=+0.48..+2.58, Y=+0.18..+3.16, directly under rooftop plumbing stack!)
# 3-Basin Granite Vanity along West wall (X=+0.48..+1.06, Y=+0.30..+2.95) w/ 3 hollowed 3D porcelain sinks!
_sinks_2f = [(0.76, 0.75), (0.76, 1.62), (0.76, 2.48)]
B_L2_FURN.add_hollow_sink_counter(0.48, 1.06, 0.30, 2.95, Z_F2 + 0.85, "granite_counter", "porcelain", _sinks_2f, r_x=0.17, r_y=0.20, depth=0.14)
# Closed oak vanity base below bowls + dark-oak shaker cabinet doors & chrome pulls!
B_L2_FURN.add_box(0.50, 1.04, 0.30, 2.95, Z_F2, Z_F2 + 0.63, "oak_honey")
B_L2_FURN.add_box(0.99, 1.04, 0.30, 2.95, Z_F2 + 0.63 + _E, Z_F2 + 0.80, "oak_honey")
for dy0, dy1 in ((0.35, 0.72), (0.76, 1.13), (1.22, 1.59), (1.63, 2.00), (2.09, 2.46), (2.50, 2.88)):
    B_L2_FURN.add_box(1.042, 1.056, dy0, dy1, Z_F2 + 0.10, Z_F2 + 0.75, "oak_dark")
    B_L2_FURN.add_box(1.058, 1.074, dy1 - 0.08, dy1 - 0.06, Z_F2 + 0.56, Z_F2 + 0.70, "stainless")
for sx, sy in _sinks_2f:
    # R01-F06: Stainless gooseneck faucet + compact wall soap pump cleanly BELOW mirror bottom (Z_F2+1.14)!
    B_L2_FURN.add_cyl(0.56, sy, Z_F2 + 0.85 + _E, Z_F2 + 1.00, 0.015, "stainless", segs=12)
    B_L2_FURN.add_box(0.56, 0.74, sy - 0.014, sy + 0.014, Z_F2 + 1.00 + _E, Z_F2 + 1.03, "stainless")
    B_L2_FURN.add_beveled_box(0.474, 0.555, sy + 0.25, sy + 0.32, Z_F2 + 0.94, Z_F2 + 1.07, "stainless", bevel_w=0.008, segs=2)
# Wide vanity mirror cleanly terminating at Y=2.84 (10cm clear of paper-towel dispenser!) + beveled towel dispenser at Y=2.94..3.12!
B_L2_FURN.add_box(0.482, 0.504, 0.35, 2.84, Z_F2 + 1.14, Z_F2 + 2.08, "mirror")
B_L2_FURN.add_beveled_box(0.482, 0.575, 2.94, 3.12, Z_F2 + 1.02, Z_F2 + 1.46, "stainless", bevel_w=0.010, segs=2)
# East Side: 1 Privacy Toilet Stall (Y=+0.30..+1.35) + 1 Tiled Walk-In Shower Stall (Y=+1.42..+3.16, X=1.74 clear of N2-2 casing!)
B_L2_FURN.add_box(1.55, 2.58, 1.32, 1.36, Z_F2 + 0.24, Z_F2 + 1.96, "trim_white")  # Stall divider
B_L2_FURN.add_box(1.55, 1.68, 1.32, 1.36, Z_F2, Z_F2 + 0.24 - _E, "stainless")    # Floor-grounded pilaster
B_L2_FURN.add_box(1.55, 2.58, 0.30, 0.34, Z_F2 + 0.24, Z_F2 + 1.96, "trim_white")
B_L2_FURN.add_box(1.55, 1.68, 0.30, 0.34, Z_F2, Z_F2 + 0.24 - _E, "stainless")
# Hinged stall door leaf w/ twin chrome barrel hinges & latch
B_L2_FURN.add_box(1.56, 1.60, 0.355, 1.305, Z_F2 + 0.26, Z_F2 + 1.94, "trim_white")
for hz in (Z_F2 + 0.55, Z_F2 + 1.62):
    B_L2_FURN.add_box(1.56, 1.60, 0.34 + _E, 0.355 - _E, hz, hz + 0.08, "stainless")
_add_toilet(B_L2_FURN, 2.15, 0.82, Z_F2, face_dir="-X")
# Walk-in shower curb, chrome showerhead arm & shower curtain rod strictly East of N2-2 casing (X=1.74 > 1.69!)
B_L2_FURN.add_box(1.70, 2.60, 1.40, 1.48, Z_F2, Z_F2 + 0.14, "porcelain")
B_L2_FURN.add_box(1.70, 1.78, 1.48 + _E, 3.16, Z_F2, Z_F2 + 0.14, "porcelain")
B_L2_FURN.add_tube((1.74, 1.36, Z_F2 + 1.94), (1.74, 3.18, Z_F2 + 1.94), 0.015, "stainless", segs=10)
B_L2_FURN.add_tube((2.61, 2.20, Z_F2 + 2.02), (2.42, 2.20, Z_F2 + 1.98), 0.014, "stainless", segs=10)
B_L2_FURN.add_cyl(2.42, 2.20, Z_F2 + 1.92, Z_F2 + 1.99, 0.048, "stainless", segs=14, r_top=0.020)
B_L2_FURN.add_box(1.25, 1.75, 1.15, 2.15, Z_C2 - 0.06, Z_C2, "led_cool")  # Bathroom ceiling fixture


# --- 9.3 LEVEL 3 WALK-UP ATTIC DORMITORIES (Room 6 East & Room 7 South, Z = 7.30 .. 11.40) ---
# Room 6: East Attic Dormitory (4 custom oak cooperative bunks & study desks strictly East of X=+2.20!)
_add_loft_bed_desk(B_L3_FURN, 2.30, 4.30, -3.70, -2.70, Z_F3, mat_bed="fabric_navy", desk_under=False, ceiling_high=False)
_add_loft_bed_desk(B_L3_FURN, 4.80, 6.80, -3.70, -2.70, Z_F3, mat_bed="fabric_gold", desk_under=False, ceiling_high=False)
_add_loft_bed_desk(B_L3_FURN, 2.30, 4.30, -0.30,  0.70, Z_F3, mat_bed="fabric_gold", desk_under=False, ceiling_high=False)
_add_loft_bed_desk(B_L3_FURN, 4.80, 6.80, -0.30,  0.70, Z_F3, mat_bed="fabric_navy", desk_under=False, ceiling_high=False)
# Central attic study table + 4 chairs
B_L3_FURN.add_beveled_box(3.30, 5.10, -2.05, -1.10, Z_F3 + 0.72, Z_F3 + 0.76, "oak_honey", bevel_w=0.012, segs=2)
for lx in (3.40, 5.00):
    for ly in (-1.96, -1.19):
        B_L3_FURN.add_box(lx - 0.025, lx + 0.025, ly - 0.025, ly + 0.025, Z_F3, Z_F3 + 0.72 - _E, "oak_dark")
for cx_a in (3.80, 4.60):
    _add_chair(B_L3_FURN, cx_a, -2.28, Z_F3, yaw=0.0, mat_seat="oak_honey")
    _add_chair(B_L3_FURN, cx_a, -0.88, Z_F3, yaw=math.pi, mat_seat="oak_honey")

# Room 7: South Attic Study & Fire-Escape Dormitory (strictly South of knee wall Y=-4.15!)
_add_loft_bed_desk(B_L3_FURN, -1.60, -0.60, -5.95, -4.25, Z_F3, mat_bed="fabric_navy", desk_under=False, ceiling_high=False)
_add_loft_bed_desk(B_L3_FURN,  1.20,  2.20, -5.95, -4.25, Z_F3, mat_bed="fabric_gold", desk_under=False, ceiling_high=False)
B_L3_FURN.add_box(-0.30, 0.90, -5.60, -4.30, Z_F3 + 0.008, Z_F3 + 0.020, "rug_persian")


# =============================================================================
# 10. RAY-INVISIBLE WARM INTERIOR AREA LIGHTS & FINAL CLEAN EXPORT
# =============================================================================
def _add_area_light(name, loc, sx, sy, energy, color=(1.0, 0.92, 0.80)):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    lo.parent = root
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    subcols["Lighting"].objects.link(lo)
    return lo


# Level 1 Interior Lights (warm Victorian residential + crisp kitchen/bath)
_add_area_light("CC_L1_Living_Light",   ( 5.20,  0.00, 3.45), 2.8, 2.2, 260.0, (1.0, 0.91, 0.78))
_add_area_light("CC_L1_Foyer_Light",    ( 5.20, -2.65, 3.45), 2.2, 1.1, 140.0, (1.0, 0.92, 0.80))
_add_area_light("CC_L1_ChapterW_Light", ( 0.45, -4.85, 3.45), 3.2, 1.8, 280.0, (1.0, 0.92, 0.80))
_add_area_light("CC_L1_ChapterE_Light", ( 5.00, -4.22, 3.45), 2.4, 1.2, 190.0, (1.0, 0.92, 0.80))
_add_area_light("CC_L1_Kitchen_Light",  (-5.00,  0.40, 3.55), 3.6, 2.8, 360.0, (0.97, 0.98, 1.0))
_add_area_light("CC_L1_Pantry_Light",   (-9.80, -0.60, 2.60), 2.0, 1.8, 140.0, (0.98, 0.98, 1.0))
_add_area_light("CC_L1_Study_Light",    (-4.60, -4.05, 3.45), 2.6, 1.8, 190.0, (1.0, 0.92, 0.80))
_add_area_light("CC_L1_Hall_Light",     ( 0.40, -0.90, 3.45), 2.8, 2.0, 170.0, (1.0, 0.92, 0.80))
_add_area_light("CC_L1_HalfBath_Light", (-0.70,  2.25, 3.50), 1.4, 1.0, 130.0, (0.98, 0.98, 1.0))
_add_area_light("CC_L1_Stair_Light",    (-4.25,  2.30, 6.60), 1.8, 1.2, 190.0, (1.0, 0.93, 0.82))
# Level 2 Interior Lights
_add_area_light("CC_L2_FRUP_Light",     ( 5.30, -1.55, 6.75), 3.2, 3.6, 320.0, (1.0, 0.92, 0.80))
_add_area_light("CC_L2_Room2_Light",    ( 0.42, -4.15, 6.75), 2.8, 2.4, 230.0, (1.0, 0.92, 0.80))
_add_area_light("CC_L2_Room3_Light",    (-5.00, -3.75, 6.75), 3.0, 2.2, 220.0, (1.0, 0.92, 0.80))
_add_area_light("CC_L2_Room4_Light",    (-6.75,  0.50, 6.30), 1.5, 2.4, 160.0, (1.0, 0.92, 0.80))
_add_area_light("CC_L2_Room5_Light",    (-1.30,  1.65, 6.75), 2.0, 1.8, 170.0, (1.0, 0.92, 0.80))
_add_area_light("CC_L2_Bath_Light",     ( 1.45,  1.65, 6.80), 1.4, 2.0,  85.0, (0.98, 0.97, 0.95))
_add_area_light("CC_L2_Hall_Light",     ( 0.40, -1.00, 6.75), 2.4, 1.4, 150.0, (1.0, 0.92, 0.80))
# Level 3 Attic Dormitory Lights (R01-F05: added warm illuminated 3F West Stairwell Hall light!)
_add_area_light("CC_L3_EastDorm_Light", ( 4.00, -1.56, 9.80), 3.6, 2.0, 280.0, (1.0, 0.92, 0.80))
_add_area_light("CC_L3_SouthDorm_Light",( 0.40, -4.20, 9.60), 2.4, 2.0, 220.0, (1.0, 0.92, 0.80))
_add_area_light("CC_L3_WestHall_Light", (-2.80, -1.56, 9.60), 2.8, 2.2, 240.0, (1.0, 0.92, 0.80))

# Finalize all semantic mesh builders
builders = [B_FOUND, B_WALLS_EXT, B_ROOF, B_PORCH, B_TRIM, B_FIRE, B_SIGN, B_GLASS,
            B_SLABS, B_PART, B_STAIRS, B_L1_FURN, B_KITCH, B_L2_FURN, B_L3_FURN]
objs = [b.finish() for b in builders]

bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
print(f"[CHAUNCEY] Built {len(objs)} semantic mesh objects + 19 invisible AREA lights -> {BLEND_OUT}")
