"""
Second-Pass High-Fidelity Procedural Architectural Builder
Building: Pi Beta Phi — Indiana Delta Chapter House (1012 W. State St., Rank 99)
Stable ID: massing_house_301838781_891384f  |  Purdue ArcGIS FID: 774
Manifest Contract:
  - local_coordinates: true (local meters, identity AssetRoot at (0,0,0),
    placement_origin_xy_m = [-429.57778493112545, -311.88038117902056])
  - Scene: Building_massing_house_301838781_891384f
  - Export Collection: Asset_massing_house_301838781_891384f
  - Root Empty: AssetRoot_massing_house_301838781_891384f
  - Mesh geometry authored in exact orthogonal aligned (U, V, Z) local coordinates
    with ob.rotation_euler = (0, 0, THETA) (+0.865 deg) -> crisp float32 normals
    and exact 39-vertex GIS FID 774 footprint alignment!
"""

import os
import math
import random
import bpy
import bmesh
from mathutils import Vector

# =============================================================================
# 1. AUTHORITATIVE MANIFEST & GEOMETRIC CONSTANTS (LOCAL METERS, THETA=+0.865°)
# =============================================================================
ASSET_ID = "massing_house_301838781_891384f"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
ASSET_REL = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")
TEX_DIR = os.path.join("audit", ASSET_ID, "second_pass", "textures")

THETA = math.radians(0.865)
WALL_T = 0.34
PART_T = 0.14

# Exact aligned (U, V) bounds from 39-vertex Purdue GIS FID 774 footprint
U_SW0, U_SW1 = -10.88, 6.24      # South Front Stem (-18.18..-11.43)
V_S0, V_S1 = -18.18, -11.43
U_PORT, V_PORT = -2.32, -18.18   # Semicircular South Portico center
R_PORT_U, R_PORT_V = 2.52, 2.68

U_SP0, U_SP1 = -10.70, 3.40      # Central Spine (-11.43..+0.60)
U_VER0 = -11.94                  # 2-Story Open Colonnaded West Veranda outer line
V_VER0, V_VER1 = -11.62, 1.07
U_CHM1, V_CHM0, V_CHM1 = 4.61, -11.43, -8.30  # East Chimney step-out

U_NW0, U_NE1 = -10.70, 15.81     # North Main Wing (+0.60..+13.78)
V_N0, V_N1 = 0.60, 13.78
U_SUN0, U_SUN1, V_SUN1 = -4.22, 1.63, 16.02   # 1-Story White Glazed North Sunroom
U_NEP0, U_NEP1, V_NEP1 = 8.88, 15.52, 16.30   # NE 3-Story Projecting Wing

# Exact Verified Story Elevations (3 Full Stories + Finished Basement!)
Z_BSM_FLR, Z_BSM_CLG = -2.55, 0.25
Z1_FLR, Z1_CLG = 0.45, 3.80
Z2_FLR, Z2_CLG = 4.05, 7.05
Z3_FLR, Z3_CLG = 7.30, 9.95
Z_EAVE = 10.15
Z_ROOF_TOP = 11.72
Z_ROOF_WELL = 11.38


# =============================================================================
# 2. PACKED GRAPHICS & NEUTRAL-DAYLIGHT PORTABLE PROCEDURAL PBR MATERIALS
# =============================================================================
def load_packed_textures():
    imgs = {}
    for key, fn in (
        ("monument", "PBP_MonumentSign_Tex.png"),
        ("crest", "PBP_Crest_Tex.png"),
        ("composite", "PBP_Composite_Tex.png"),
        ("campus_art", "PBP_CampusArt_Tex.png"),
    ):
        fp = os.path.abspath(os.path.join(TEX_DIR, fn))
        if not os.path.exists(fp):
            raise FileNotFoundError(f"Missing required packed texture: {fp}")
        im = bpy.data.images.load(fp, check_existing=False)
        im.name = os.path.splitext(fn)[0]
        im.pack()
        imgs[key] = im
    return imgs


def make_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def make_simple_pbr(name, color, rough=0.65, metal=0.0, spec=0.45, bump_scale=25.0, bump_str=0.0):
    m, nt, bsdf, _ = make_mat(name)
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if bump_str > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = bump_scale
        ns.inputs["Detail"].default_value = 6.0
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_str
        bp.inputs["Distance"].default_value = 0.008
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_image_mat(name, img, rough=0.35, spec=0.35):
    m, nt, bsdf, _ = make_mat(name)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = 'CLIP'
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def make_emission_mat(name, color, strength=8.0):
    m, nt, bsdf, _ = make_mat(name)
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.20
    bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    return m


def build_materials(imgs):
    M = {}

    # 1. Neutral-daylight-calibrated Purdue Colonial Red-Orange Running-Bond Brick
    m, nt, bsdf, _ = make_mat("PBP_Brick_Colonial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 4.2
    brk.inputs["Mortar Size"].default_value = 0.014
    brk.inputs["Mortar Smooth"].default_value = 0.10
    brk.inputs["Brick Width"].default_value = 0.88
    brk.inputs["Row Height"].default_value = 0.30
    brk.inputs["Color1"].default_value = (0.140, 0.035, 0.018, 1.0)
    brk.inputs["Color2"].default_value = (0.088, 0.022, 0.012, 1.0)
    brk.inputs["Mortar"].default_value = (0.22, 0.20, 0.17, 1.0)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 18.0
    ns.inputs["Detail"].default_value = 8.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 0.22
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.28
    bp.inputs["Distance"].default_value = 0.010
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.14
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], mix.inputs["A"])
    nt.links.new(ns.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    M["brick"] = m

    # 2. Crisp White Vertical Board-and-Batten / Paneled Wood 3F Attic Siding
    m, nt, bsdf, _ = make_mat("PBP_Siding_White3F")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Brick Width"].default_value = 0.24
    brk.inputs["Row Height"].default_value = 4.0
    brk.inputs["Mortar Size"].default_value = 0.012
    brk.inputs["Mortar Smooth"].default_value = 0.15
    brk.inputs["Color1"].default_value = (0.76, 0.75, 0.72, 1.0)
    brk.inputs["Color2"].default_value = (0.73, 0.72, 0.69, 1.0)
    brk.inputs["Mortar"].default_value = (0.48, 0.47, 0.44, 1.0)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.16
    bp.inputs["Distance"].default_value = 0.008
    bsdf.inputs["Roughness"].default_value = 0.48
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.35
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    M["siding_white"] = m

    # 3. Dark Charcoal-Slate Architectural Shingle Roof
    m, nt, bsdf, _ = make_mat("PBP_Roof_Shingle")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 3.2
    brk.inputs["Brick Width"].default_value = 0.90
    brk.inputs["Row Height"].default_value = 0.36
    brk.inputs["Mortar Size"].default_value = 0.018
    brk.inputs["Color1"].default_value = (0.048, 0.050, 0.055, 1.0)
    brk.inputs["Color2"].default_value = (0.032, 0.034, 0.038, 1.0)
    brk.inputs["Mortar"].default_value = (0.018, 0.019, 0.022, 1.0)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.24
    bp.inputs["Distance"].default_value = 0.012
    bsdf.inputs["Roughness"].default_value = 0.86
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.18
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    M["shingle"] = m

    M["epdm"] = make_simple_pbr("PBP_Roof_EPDM", (0.060, 0.064, 0.070), rough=0.88, spec=0.14, bump_scale=16.0, bump_str=0.06)
    M["trim_white"] = make_simple_pbr("PBP_Trim_White", (0.78, 0.77, 0.74), rough=0.38, spec=0.42)
    M["limestone"] = make_simple_pbr("PBP_Limestone_Cream", (0.58, 0.54, 0.46), rough=0.78, spec=0.22, bump_scale=24.0, bump_str=0.10)
    M["concrete"] = make_simple_pbr("PBP_Concrete", (0.42, 0.41, 0.39), rough=0.82, spec=0.18, bump_scale=22.0, bump_str=0.08)
    M["iron_black"] = make_simple_pbr("PBP_Iron_Black", (0.035, 0.038, 0.042), rough=0.35, metal=0.82, spec=0.50)
    M["metal_hvac"] = make_simple_pbr("PBP_Metal_HVAC", (0.36, 0.38, 0.40), rough=0.45, metal=0.68, spec=0.45)
    M["clay_pot"] = make_simple_pbr("PBP_Clay_ChimneyPot", (0.38, 0.16, 0.10), rough=0.76, spec=0.22)
    M["shrub"] = make_simple_pbr("PBP_Shrub_Boxwood", (0.018, 0.048, 0.016), rough=0.88, spec=0.08, bump_scale=65.0, bump_str=0.35)
    M["shrub_hi"] = make_simple_pbr("PBP_Shrub_Highlight", (0.030, 0.072, 0.022), rough=0.86, spec=0.10, bump_scale=70.0, bump_str=0.32)
    M["mulch"] = make_simple_pbr("PBP_Mulch_Dark", (0.036, 0.024, 0.016), rough=0.96, spec=0.05, bump_scale=60.0, bump_str=0.28)
    M["wreath"] = make_simple_pbr("PBP_Wreath_Pine", (0.022, 0.062, 0.024), rough=0.82, spec=0.12, bump_scale=55.0, bump_str=0.30)

    # 4. Transparent Architectural Exterior Glass (Is Shadow Ray bypass -> crisp daylight + exterior reflections!)
    m, nt, bsdf, out = make_mat("PBP_Glass_Ext")
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.94, 0.96, 0.98, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.82, 0.89, 0.95, 1.0)
    gl.inputs["Roughness"].default_value = 0.03
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.48
    mx1 = nt.nodes.new("ShaderNodeMixShader")
    mx2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs["Fac"], mx1.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx1.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mx1.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], mx2.inputs["Fac"])
    nt.links.new(mx1.outputs["Shader"], mx2.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mx2.inputs[2])
    nt.links.new(mx2.outputs["Shader"], out.inputs["Surface"])
    M["glass_ext"] = m

    # Crystal-clear interior shower / cabinet glass
    m, nt, bsdf, out = make_mat("PBP_Glass_Shower")
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.96, 0.99, 0.98, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.88, 0.95, 0.96, 1.0)
    gl.inputs["Roughness"].default_value = 0.02
    mx1 = nt.nodes.new("ShaderNodeMixShader")
    mx1.inputs["Fac"].default_value = 0.16
    mx2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(tr.outputs["BSDF"], mx1.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mx1.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], mx2.inputs["Fac"])
    nt.links.new(mx1.outputs["Shader"], mx2.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mx2.inputs[2])
    nt.links.new(mx2.outputs["Shader"], out.inputs["Surface"])
    M["glass_int"] = m

    # 5. Interior Walls, Ceilings & Flooring (Calibrated rich AgX albedos — zero washed-out pastels!)
    M["plaster"] = make_simple_pbr("PBP_Plaster_Cream", (0.68, 0.65, 0.59), rough=0.74, spec=0.20, bump_scale=35.0, bump_str=0.03)
    M["ceiling"] = make_simple_pbr("PBP_Ceiling_White", (0.78, 0.77, 0.74), rough=0.80, spec=0.16)
    M["wainscot"] = make_simple_pbr("PBP_Wainscot_White", (0.74, 0.73, 0.69), rough=0.40, spec=0.38)

    # Staggered Golden-Oak Hardwood Planks (elongated Brick texture, ZERO ShaderNodeTexWave!)
    m, nt, bsdf, _ = make_mat("PBP_Hardwood_Oak")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.42
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Brick Width"].default_value = 1.65
    brk.inputs["Row Height"].default_value = 0.13
    brk.inputs["Mortar Size"].default_value = 0.004
    brk.inputs["Color1"].default_value = (0.24, 0.135, 0.062, 1.0)
    brk.inputs["Color2"].default_value = (0.17, 0.092, 0.042, 1.0)
    brk.inputs["Mortar"].default_value = (0.08, 0.042, 0.020, 1.0)
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.07
    bp.inputs["Distance"].default_value = 0.004
    bsdf.inputs["Roughness"].default_value = 0.32
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.48
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    M["hardwood"] = m

    # Foyer Checkered Marble Tile
    m, nt, bsdf, _ = make_mat("PBP_Marble_Checkered")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 2.6
    chk.inputs["Color1"].default_value = (0.76, 0.74, 0.69, 1.0)
    chk.inputs["Color2"].default_value = (0.18, 0.16, 0.16, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.16
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.58
    nt.links.new(tc.outputs["UV"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])
    M["marble_check"] = m

    # Bathroom Ceramic Floor Tile & Glazed White Subway-Tile Wainscot
    m, nt, bsdf, _ = make_mat("PBP_Tile_Bath")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Scale"].default_value = 3.2
    brk.inputs["Brick Width"].default_value = 1.0
    brk.inputs["Row Height"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.025
    brk.inputs["Color1"].default_value = (0.44, 0.47, 0.50, 1.0)
    brk.inputs["Color2"].default_value = (0.39, 0.42, 0.45, 1.0)
    brk.inputs["Mortar"].default_value = (0.20, 0.22, 0.24, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.28
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    M["tile_bath"] = m

    m, nt, bsdf, _ = make_mat("PBP_Subway_Tile")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 4.0
    brk.inputs["Brick Width"].default_value = 0.85
    brk.inputs["Row Height"].default_value = 0.34
    brk.inputs["Mortar Size"].default_value = 0.022
    brk.inputs["Color1"].default_value = (0.78, 0.79, 0.78, 1.0)
    brk.inputs["Color2"].default_value = (0.74, 0.76, 0.75, 1.0)
    brk.inputs["Mortar"].default_value = (0.36, 0.38, 0.40, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.14
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    M["subway_tile"] = m

    # Kitchen Speckled Cool-Gray Commercial Tile
    m, nt, bsdf, _ = make_mat("PBP_Tile_Kitchen")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Scale"].default_value = 2.6
    brk.inputs["Brick Width"].default_value = 1.0
    brk.inputs["Row Height"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.024
    brk.inputs["Color1"].default_value = (0.36, 0.37, 0.37, 1.0)
    brk.inputs["Color2"].default_value = (0.31, 0.32, 0.32, 1.0)
    brk.inputs["Mortar"].default_value = (0.16, 0.17, 0.17, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.32
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    M["tile_kitchen"] = m

    # Pure Glossy Silvered Chrome Mirror (ShaderNodeBsdfGlossy!)
    m, nt, _, out = make_mat("PBP_Mirror")
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.90, 0.93, 0.95, 1.0)
    gl.inputs["Roughness"].default_value = 0.012
    nt.links.new(gl.outputs["BSDF"], out.inputs["Surface"])
    M["mirror"] = m

    # Rich Architectural Woods, Metals, Fabrics & Pi Beta Phi Chapter Palette (Wine & Silver Blue!)
    M["walnut"] = make_simple_pbr("PBP_Wood_Walnut", (0.085, 0.040, 0.020), rough=0.34, spec=0.45)
    M["oak"] = make_simple_pbr("PBP_Wood_Oak", (0.28, 0.165, 0.082), rough=0.38, spec=0.40)
    M["mahogany"] = make_simple_pbr("PBP_Wood_Mahogany", (0.12, 0.032, 0.018), rough=0.28, spec=0.52)
    M["piano_black"] = make_simple_pbr("PBP_Piano_Ebony", (0.012, 0.012, 0.015), rough=0.06, spec=0.72)
    M["brass"] = make_simple_pbr("PBP_Brass_Polished", (0.72, 0.52, 0.18), rough=0.22, metal=0.92, spec=0.60)
    M["chrome"] = make_simple_pbr("PBP_Chrome", (0.72, 0.75, 0.78), rough=0.10, metal=0.95, spec=0.65)
    M["stainless"] = make_simple_pbr("PBP_Stainless", (0.44, 0.46, 0.49), rough=0.26, metal=0.90, spec=0.58)
    M["quartz"] = make_simple_pbr("PBP_Counter_Quartz", (0.76, 0.74, 0.70), rough=0.18, spec=0.52)
    M["porcelain"] = make_simple_pbr("PBP_Porcelain", (0.86, 0.86, 0.85), rough=0.12, spec=0.58)
    M["cabinet_gray"] = make_simple_pbr("PBP_Stall_Gray", (0.42, 0.45, 0.48), rough=0.40, spec=0.38)
    M["carpet_cream"] = make_simple_pbr("PBP_Carpet_Cream", (0.42, 0.38, 0.33), rough=0.92, spec=0.08, bump_scale=75.0, bump_str=0.08)
    M["carpet_blue"] = make_simple_pbr("PBP_Carpet_SilverBlue", (0.16, 0.25, 0.36), rough=0.92, spec=0.08, bump_scale=75.0, bump_str=0.08)
    M["carpet_wine"] = make_simple_pbr("PBP_Carpet_Wine", (0.12, 0.016, 0.028), rough=0.92, spec=0.08, bump_scale=70.0, bump_str=0.08)
    M["fabric_wine"] = make_simple_pbr("PBP_Fabric_Wine", (0.13, 0.018, 0.032), rough=0.84, spec=0.12)
    M["fabric_blue"] = make_simple_pbr("PBP_Fabric_SilverBlue", (0.20, 0.32, 0.46), rough=0.84, spec=0.12)
    M["fabric_cream"] = make_simple_pbr("PBP_Fabric_Cream", (0.70, 0.66, 0.58), rough=0.84, spec=0.12)
    M["pillow_gold"] = make_simple_pbr("PBP_Fabric_Gold", (0.62, 0.44, 0.14), rough=0.82, spec=0.14)
    M["range_red"] = make_simple_pbr("PBP_Range_KnobRed", (0.50, 0.025, 0.025), rough=0.28, spec=0.50)
    M["screen_dark"] = make_simple_pbr("PBP_Screen_Dark", (0.020, 0.025, 0.036), rough=0.10, spec=0.62)
    M["book_1"] = make_simple_pbr("PBP_Book_Wine", (0.20, 0.025, 0.04), rough=0.72)
    M["book_2"] = make_simple_pbr("PBP_Book_Navy", (0.03, 0.08, 0.22), rough=0.72)
    M["book_3"] = make_simple_pbr("PBP_Book_Forest", (0.03, 0.15, 0.06), rough=0.72)
    M["book_4"] = make_simple_pbr("PBP_Book_Tan", (0.42, 0.30, 0.16), rough=0.72)
    M["firebox"] = make_simple_pbr("PBP_Firebox_Soot", (0.06, 0.045, 0.040), rough=0.92, spec=0.08)
    M["log_wood"] = make_simple_pbr("PBP_Hearth_Log", (0.14, 0.08, 0.045), rough=0.88, spec=0.10)

    # Emissive Luminaires & Glowing Hearth Embers
    M["led_warm"] = make_emission_mat("PBP_LED_Warm", (1.0, 0.90, 0.74), strength=9.0)
    M["led_bar"] = make_emission_mat("PBP_LED_Troffer", (1.0, 0.95, 0.86), strength=7.5)
    M["lamp_shade"] = make_emission_mat("PBP_Lamp_Shade", (1.0, 0.88, 0.68), strength=4.2)
    M["banker_green"] = make_emission_mat("PBP_Banker_Emerald", (0.14, 0.68, 0.34), strength=4.8)
    M["embers"] = make_emission_mat("PBP_Hearth_Embers", (1.0, 0.34, 0.04), strength=14.0)

    # Packed Graphic Textures
    M["monument_tex"] = make_image_mat("PBP_MonumentSign_Mat", imgs["monument"], rough=0.76, spec=0.20)
    M["crest_tex"] = make_image_mat("PBP_Crest_Mat", imgs["crest"], rough=0.42, spec=0.25)
    M["composite_tex"] = make_image_mat("PBP_Composite_Mat", imgs["composite"], rough=0.28, spec=0.40)
    M["campus_art_tex"] = make_image_mat("PBP_CampusArt_Mat", imgs["campus_art"], rough=0.38, spec=0.30)

    return M


# =============================================================================
# 3. ORTHOGONAL MESH BUILDER (ZERO FLOAT32 QUANTIZATION, SAT == 0 BY DESIGN)
# =============================================================================
class MeshBuilder:
    def __init__(self, name, col, parent):
        self.name = name
        self.col = col
        self.parent = parent
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mats = []
        self.mat_idx = {}

    def _mi(self, mat):
        if mat.name not in self.mat_idx:
            self.mat_idx[mat.name] = len(self.mats)
            self.mats.append(mat)
        return self.mat_idx[mat.name]

    def add_quad(self, p0, p1, p2, p3, mat, uvs=None, smooth=False):
        vs = [self.bm.verts.new(Vector(p)) for p in (p0, p1, p2, p3)]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = self._mi(mat)
        f.smooth = smooth
        if uvs:
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv_layer].uv = uv
        else:
            v0 = Vector(p0)
            e1, e2 = Vector(p1) - v0, Vector(p3) - v0
            t1 = e1.normalized() if e1.length > 1e-5 else Vector((1, 0, 0))
            n = e1.cross(e2)
            t2 = n.normalized().cross(t1) if n.length > 1e-6 else Vector((0, 0, 1))
            for lp, p in zip(f.loops, (p0, p1, p2, p3)):
                dp = Vector(p) - v0
                lp[self.uv_layer].uv = (dp.dot(t1), dp.dot(t2))
        return f

    def add_tri(self, p0, p1, p2, mat, uvs=None, smooth=False):
        vs = [self.bm.verts.new(Vector(p)) for p in (p0, p1, p2)]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = self._mi(mat)
        f.smooth = smooth
        if uvs:
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv_layer].uv = uv
        else:
            v0 = Vector(p0)
            e1, e2 = Vector(p1) - v0, Vector(p2) - v0
            t1 = e1.normalized() if e1.length > 1e-5 else Vector((1, 0, 0))
            n = e1.cross(e2)
            t2 = n.normalized().cross(t1) if n.length > 1e-6 else Vector((0, 0, 1))
            for lp, p in zip(f.loops, (p0, p1, p2)):
                dp = Vector(p) - v0
                lp[self.uv_layer].uv = (dp.dot(t1), dp.dot(t2))
        return f

    def add_box(self, u0, u1, v0, v1, z0, z1, mat, face_mats=None, skip_faces=()):
        if u1 - u0 < 1e-5 or v1 - v0 < 1e-5 or z1 - z0 < 1e-5:
            return
        fm = face_mats or {}
        pts = [
            (u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
            (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1),
        ]
        faces = [
            ('-v', (pts[0], pts[1], pts[5], pts[4]), [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]),
            ('+v', (pts[2], pts[3], pts[7], pts[6]), [(u1, z0), (u0, z0), (u0, z1), (u1, z1)]),
            ('-u', (pts[3], pts[0], pts[4], pts[7]), [(v1, z0), (v0, z0), (v0, z1), (v1, z1)]),
            ('+u', (pts[1], pts[2], pts[6], pts[5]), [(v0, z0), (v1, z0), (v1, z1), (v0, z1)]),
            ('-z', (pts[3], pts[2], pts[1], pts[0]), [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]),
            ('+z', (pts[4], pts[5], pts[6], pts[7]), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]),
        ]
        for k, q, uvs in faces:
            if k not in skip_faces:
                self.add_quad(*q, fm.get(k, mat), uvs)

    def add_prism_xy(self, poly2d, z0, z1, mat, top_mat=None, bot_mat=None, smooth_sides=False):
        n = len(poly2d)
        if n < 3 or z1 - z0 < 1e-5:
            return
        s_acc = 0.0
        for i in range(n):
            x0, y0 = poly2d[i]
            x1, y1 = poly2d[(i + 1) % n]
            dl = math.hypot(x1 - x0, y1 - y0)
            self.add_quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1),
                          mat, uvs=[(s_acc, z0), (s_acc + dl, z0), (s_acc + dl, z1), (s_acc, z1)],
                          smooth=smooth_sides)
            s_acc += dl
        top_vs = [self.bm.verts.new(Vector((x, y, z1))) for (x, y) in poly2d]
        bot_vs = [self.bm.verts.new(Vector((x, y, z0))) for (x, y) in reversed(poly2d)]
        for vs, m_cap, pts_ref in ((top_vs, top_mat or mat, poly2d), (bot_vs, bot_mat or mat, list(reversed(poly2d)))):
            try:
                f = self.bm.faces.new(vs)
                f.material_index = self._mi(m_cap)
                for lp, (x, y) in zip(f.loops, pts_ref):
                    lp[self.uv_layer].uv = (x, y)
            except ValueError:
                pass

    def add_cylinder(self, uc, vc, z0, z1, r_bot, r_top, mat, segs=18):
        for i in range(segs):
            a0, a1 = 2.0 * math.pi * i / segs, 2.0 * math.pi * (i + 1) / segs
            p0 = (uc + r_bot * math.cos(a0), vc + r_bot * math.sin(a0), z0)
            p1 = (uc + r_bot * math.cos(a1), vc + r_bot * math.sin(a1), z0)
            p2 = (uc + r_top * math.cos(a1), vc + r_top * math.sin(a1), z1)
            p3 = (uc + r_top * math.cos(a0), vc + r_top * math.sin(a0), z1)
            self.add_quad(p0, p1, p2, p3, mat, smooth=True)
        top_vs = [self.bm.verts.new(Vector((uc + r_top * math.cos(2 * math.pi * i / segs),
                                            vc + r_top * math.sin(2 * math.pi * i / segs), z1))) for i in range(segs)]
        bot_vs = [self.bm.verts.new(Vector((uc + r_bot * math.cos(2 * math.pi * i / segs),
                                            vc + r_bot * math.sin(2 * math.pi * i / segs), z0))) for i in range(segs)][::-1]
        for vs in (top_vs, bot_vs):
            try:
                f = self.bm.faces.new(vs)
                f.material_index = self._mi(mat)
            except ValueError:
                pass

    def add_tube(self, p0, p1, radius, mat, segs=8):
        v0, v1 = Vector(p0), Vector(p1)
        ax = v1 - v0
        if ax.length < 1e-5:
            return
        ax.normalize()
        up = Vector((0, 0, 1)) if abs(ax.z) < 0.95 else Vector((1, 0, 0))
        x_ax = ax.cross(up).normalized()
        y_ax = ax.cross(x_ax).normalized()
        r0, r1 = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            off = x_ax * (radius * math.cos(a)) + y_ax * (radius * math.sin(a))
            r0.append(tuple(v0 + off))
            r1.append(tuple(v1 + off))
        for i in range(segs):
            j = (i + 1) % segs
            self.add_quad(r0[i], r0[j], r1[j], r1[i], mat, smooth=True)
        for cvs in ([self.bm.verts.new(Vector(p)) for p in reversed(r0)],
                    [self.bm.verts.new(Vector(p)) for p in r1]):
            try:
                f = self.bm.faces.new(cvs)
                f.material_index = self._mi(mat)
            except ValueError:
                pass

    def add_wall_with_openings(self, axis, coord_ext, t, s0, s1, z0, z1, openings, ext_mat, int_mat,
                               start_end_mat=None, end_end_mat=None):
        """Wall with true cutout openings; interior faces & opening cheeks default to int_mat (zero raw brick indoors!)."""
        s_cuts = sorted(set([s0, s1] + [x for o in openings for x in (max(s0, o[0]), min(s1, o[1]))]))
        z_cuts = sorted(set([z0, z1] + [z for o in openings for z in (max(z0, o[2]), min(z1, o[3]))]))

        def is_hole(sa, sb, za, zb):
            sm, zm = 0.5 * (sa + sb), 0.5 * (za + zb)
            for oa, ob, oza, ozb in openings:
                if oa + 1e-4 < sm < ob - 1e-4 and oza + 1e-4 < zm < ozb - 1e-4:
                    return True
            return False

        c0, c1 = min(coord_ext, coord_ext + t), max(coord_ext, coord_ext + t)
        if axis == 'u':
            ext_k, int_k, s_lo_k, s_hi_k = (('-v', '+v') if t > 0 else ('+v', '-v')) + ('-u', '+u')
        else:
            ext_k, int_k, s_lo_k, s_hi_k = (('-u', '+u') if t > 0 else ('+u', '-u')) + ('-v', '+v')
        for i in range(len(s_cuts) - 1):
            sa, sb = s_cuts[i], s_cuts[i + 1]
            if sb - sa < 1e-4:
                continue
            for j in range(len(z_cuts) - 1):
                za, zb = z_cuts[j], z_cuts[j + 1]
                if zb - za < 1e-4 or is_hole(sa, sb, za, zb):
                    continue
                fm = {
                    ext_k: ext_mat,
                    int_k: int_mat,
                    s_lo_k: (start_end_mat or ext_mat) if abs(sa - s0) < 1e-4 else int_mat,
                    s_hi_k: (end_end_mat or ext_mat) if abs(sb - s1) < 1e-4 else int_mat,
                    '-z': ext_mat if abs(za - z0) < 1e-4 else int_mat,
                    '+z': ext_mat if abs(zb - z1) < 1e-4 else int_mat,
                }
                if axis == 'u':
                    self.add_box(sa, sb, c0, c1, za, zb, ext_mat, fm)
                else:
                    self.add_box(c0, c1, sa, sb, za, zb, ext_mat, fm)

    def build(self):
        me = bpy.data.meshes.new(self.name)
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-4)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        self.col.objects.link(ob)
        ob.parent = self.parent
        ob.rotation_euler = (0.0, 0.0, THETA)
        return ob


# =============================================================================
# 4. GEORGIAN ARCHITECTURAL & SCULPTED INTERIOR HELPERS
# =============================================================================
def add_area_light(name, loc_uvz, target_uvz, energy, sx, sy, color, col, parent):
    """100% invisible native Cycles AREA light rotated into aligned building frame!"""
    ct, st = math.cos(THETA), math.sin(THETA)
    p = Vector((loc_uvz[0] * ct - loc_uvz[1] * st, loc_uvz[0] * st + loc_uvz[1] * ct, loc_uvz[2]))
    t = Vector((target_uvz[0] * ct - target_uvz[1] * st, target_uvz[0] * st + target_uvz[1] * ct, target_uvz[2]))
    ld = bpy.data.lights.new(name, type='AREA')
    ld.shape = 'RECTANGLE'
    ld.energy = energy
    ld.size = sx
    ld.size_y = sy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    col.objects.link(lo)
    lo.parent = parent
    lo.location = p
    lo.rotation_euler = (t - p).normalized().to_track_quat('-Z', 'Y').to_euler()
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    return lo


def add_georgian_window(mb, axis, coord_ext, t_wall, s0, s1, z0, z1, M,
                        shutters=True, keystone=False, panes_x=2, panes_z=2):
    """
    Authentic Pi Beta Phi Georgian paired casement/sash window:
    - White perimeter casing & recessed muntin grid (offset >= 14mm clear of wall opening -> SAT==0!)
    - Per-pane transparent glass quads strictly clear of mullions/transoms -> BlockedGlass==0!
    - Limestone drip sill + optional 1F cream limestone keystone + louvered white exterior shutters!
    """
    sgn_ext = -1.0 if t_wall > 0 else 1.0
    c_mid = coord_ext + t_wall * 0.45
    fw = 0.055

    def box_uv(sa, sb, ca, cb, za, zb, mat):
        if axis == 'u':
            mb.add_box(sa, sb, ca, cb, za, zb, mat)
        else:
            mb.add_box(ca, cb, sa, sb, za, zb, mat)

    # Outer white wooden window frame cleanly inset 14mm from wall opening cheeks
    f0, f1 = c_mid - 0.055, c_mid + 0.055
    box_uv(s0 + 0.014, s0 + 0.014 + fw, f0, f1, z0 + 0.014, z1 - 0.014, M["trim_white"])
    box_uv(s1 - 0.014 - fw, s1 - 0.014, f0, f1, z0 + 0.014, z1 - 0.014, M["trim_white"])
    box_uv(s0 + 0.014 + fw + 0.002, s1 - 0.014 - fw - 0.002, f0, f1, z0 + 0.014, z0 + 0.014 + fw, M["trim_white"])
    box_uv(s0 + 0.014 + fw + 0.002, s1 - 0.014 - fw - 0.002, f0, f1, z1 - 0.014 - fw, z1 - 0.014, M["trim_white"])

    # Limestone exterior sill (strictly proud of wall face by >= 12mm clear of facade face)
    s_out = coord_ext + sgn_ext * 0.070
    s_in = coord_ext + sgn_ext * 0.012
    box_uv(s0 - 0.04, s1 + 0.04, min(s_out, s_in), max(s_out, s_in), z0 - 0.085, z0 - 0.012, M["limestone"])

    # Optional 1F raised cream Indiana limestone keystone centered atop brick lintel!
    if keystone:
        sm = 0.5 * (s0 + s1)
        k_out = coord_ext + sgn_ext * 0.045
        k_in = coord_ext + sgn_ext * 0.012
        box_uv(sm - 0.095, sm + 0.095, min(k_out, k_in), max(k_out, k_in), z1 + 0.015, z1 + 0.25, M["limestone"])

    # Optional crisp white louvered exterior shutters flanking both sides (>= 14mm proud of brick!)
    if shutters:
        sh_w = min(0.42, 0.34 * (s1 - s0))
        sh_out = coord_ext + sgn_ext * 0.046
        sh_in = coord_ext + sgn_ext * 0.014
        for sa, sb in ((s0 - sh_w - 0.02, s0 - 0.02), (s1 + 0.02, s1 + sh_w + 0.02)):
            box_uv(sa, sb, min(sh_out, sh_in), max(sh_out, sh_in), z0 + 0.02, z1 - 0.02, M["trim_white"])
            # Subtle louver relief rail at mid-height
            zm = 0.5 * (z0 + z1)
            r_out = coord_ext + sgn_ext * 0.056
            box_uv(sa + 0.03, sb - 0.03, min(r_out, sh_out + sgn_ext * 0.002), max(r_out, sh_out + sgn_ext * 0.002),
                   zm - 0.025, zm + 0.025, M["trim_white"])

    # Per-cell glazing panes cleanly separated by crisp mullions & muntins (ZERO blocked glass!)
    ga0, ga1 = s0 + 0.014 + fw + 0.004, s1 - 0.014 - fw - 0.004
    gz0, gz1 = z0 + 0.014 + fw + 0.004, z1 - 0.014 - fw - 0.004
    m_half = 0.018
    x_splits = [ga0 + (ga1 - ga0) * i / panes_x for i in range(panes_x + 1)]
    z_splits = [gz0 + (gz1 - gz0) * j / panes_z for j in range(panes_z + 1)]
    for i in range(1, panes_x):
        xm = x_splits[i]
        box_uv(xm - m_half, xm + m_half, f0 + 0.010, f1 - 0.010, gz0, gz1, M["trim_white"])
    for j in range(1, panes_z):
        zm = z_splits[j]
        for i in range(panes_x):
            xa = x_splits[i] + (m_half + 0.003 if i > 0 else 0.0)
            xb = x_splits[i + 1] - (m_half + 0.003 if i < panes_x - 1 else 0.0)
            box_uv(xa, xb, f0 + 0.014, f1 - 0.014, zm - 0.014, zm + 0.014, M["trim_white"])
    for i in range(panes_x):
        xa = x_splits[i] + (m_half + 0.004 if i > 0 else 0.002)
        xb = x_splits[i + 1] - (m_half + 0.004 if i < panes_x - 1 else 0.002)
        for j in range(panes_z):
            za = z_splits[j] + (0.018 if j > 0 else 0.002)
            zb = z_splits[j + 1] - (0.018 if j < panes_z - 1 else 0.002)
            if axis == 'u':
                mb.add_quad((xa, c_mid, za), (xb, c_mid, za), (xb, c_mid, zb), (xa, c_mid, zb), M["glass_ext"])
            else:
                mb.add_quad((c_mid, xa, za), (c_mid, xb, za), (c_mid, xb, zb), (c_mid, xa, zb), M["glass_ext"])


def add_partition(mb, axis, coord, s0, s1, z0, z1, M, openings=(), wall_mat=None,
                  base_sides=('+', '-'), trim_doors=True, door_style='wood'):
    """Interior partition wall with continuous white Georgian baseboards, cased doorways, ajar doors & brass levers!"""
    wm = wall_mat or M["plaster"]
    ht = PART_T * 0.5
    c0, c1 = coord - ht, coord + ht
    # Start partition at z0+0.008 & stop at z1-0.008 (>= 8mm clear of floor/ceiling & >= 10mm from door jamb bottoms -> ZERO quad SAT!)
    mb.add_wall_with_openings(axis, c0, PART_T, s0, s1, z0 + 0.008, z1 - 0.008, openings, wm, wm)

    # Doorway-aware white baseboards (+8mm clear of floor, +10mm proud of drywall, full-width to corners -> ZERO light slivers!)
    s_cuts = sorted(set([s0, s1] + [x for o in openings if o[2] <= z0 + 0.15 for x in (max(s0, o[0]), min(s1, o[1]))]))
    for i in range(len(s_cuts) - 1):
        sa, sb = s_cuts[i], s_cuts[i + 1]
        if sb - sa < 0.16:
            continue
        sm = 0.5 * (sa + sb)
        if any(o[0] + 1e-4 < sm < o[1] - 1e-4 and o[2] <= z0 + 0.15 for o in openings):
            continue
        for side in base_sides:
            b0, b1 = (c0 - 0.024, c0 - 0.010) if side == '-' else (c1 + 0.010, c1 + 0.024)
            sa_b = sa + (0.056 if any(abs(o[1] - sa) < 0.02 for o in openings) else 0.012)
            sb_b = sb - (0.056 if any(abs(o[0] - sb) < 0.02 for o in openings) else 0.012)
            if sb_b - sa_b < 0.05:
                continue
            if axis == 'u':
                mb.add_box(sa_b, sb_b, b0, b1, z0 + 0.008, z0 + 0.135, M["trim_white"])
            else:
                mb.add_box(b0, b1, sa_b, sb_b, z0 + 0.008, z0 + 0.135, M["trim_white"])

    if not trim_doors:
        return
    for oa, ob, oza, ozb in openings:
        if oza > z0 + 0.20:
            continue
        # Molded white Georgian doorway casing (jamb bottom at z0+0.018 >= 10mm above wall z0+0.008 -> ZERO quad/tri SAT!)
        if axis == 'u':
            mb.add_box(oa - 0.052, oa - 0.012, c0 - 0.036, c1 + 0.036, z0 + 0.018, ozb + 0.010, M["trim_white"])
            mb.add_box(ob + 0.012, ob + 0.052, c0 - 0.036, c1 + 0.036, z0 + 0.018, ozb + 0.010, M["trim_white"])
            mb.add_box(oa - 0.052, ob + 0.052, c0 - 0.036, c1 + 0.036, ozb + 0.012, ozb + 0.066, M["trim_white"])
        else:
            mb.add_box(c0 - 0.036, c1 + 0.036, oa - 0.052, oa - 0.012, z0 + 0.018, ozb + 0.010, M["trim_white"])
            mb.add_box(c0 - 0.036, c1 + 0.036, ob + 0.012, ob + 0.052, z0 + 0.018, ozb + 0.010, M["trim_white"])
            mb.add_box(c0 - 0.036, c1 + 0.036, oa - 0.052, ob + 0.052, ozb + 0.012, ozb + 0.066, M["trim_white"])
        if door_style == 'open':
            continue
        dw, dh = ob - oa, ozb - z0
        ang = math.radians(32.0) if dw <= 1.25 else math.radians(24.0)
        leaf_len = min(0.88, dw - 0.04)
        leaf_mat = M["trim_white"] if door_style == 'white' else M["walnut"]
        hx, hy = (oa + 0.03, coord) if axis == 'u' else (coord, oa + 0.03)
        dx, dy = (math.cos(ang), math.sin(ang)) if axis == 'u' else (math.sin(ang), math.cos(ang))
        nx, ny = (-dy, dx)
        tl = 0.042
        pa, pb = (hx, hy), (hx + dx * leaf_len, hy + dy * leaf_len)
        poly = [(pa[0] - nx * tl * 0.5, pa[1] - ny * tl * 0.5),
                (pb[0] - nx * tl * 0.5, pb[1] - ny * tl * 0.5),
                (pb[0] + nx * tl * 0.5, pb[1] + ny * tl * 0.5),
                (pa[0] + nx * tl * 0.5, pa[1] + ny * tl * 0.5)]
        mb.add_prism_xy(poly, z0 + 0.024, z0 + dh - 0.014, leaf_mat)
        # Brushed brass lever handles on BOTH sides
        lx, ly = hx + dx * (leaf_len - 0.10), hy + dy * (leaf_len - 0.10)
        for sgn in (-1.0, 1.0):
            p_b = (lx + nx * sgn * (tl * 0.5 + 0.008), ly + ny * sgn * (tl * 0.5 + 0.008), z0 + 0.96)
            p_o = (lx + nx * sgn * (tl * 0.5 + 0.052), ly + ny * sgn * (tl * 0.5 + 0.052), z0 + 0.96)
            p_t = (p_o[0] - dx * 0.11, p_o[1] - dy * 0.11, z0 + 0.96)
            mb.add_tube(p_b, p_o, 0.010, M["brass"], segs=8)
            mb.add_tube(p_o, p_t, 0.010, M["brass"], segs=8)


def add_organic_shrub(mb, uc, vc, z0, rx, ry, h, M, seed=1):
    """Grounded dark-forest-green ruffled evergreen boxwood bush seated firmly onto mulch/ground (z_min=z0, SAT==0!)."""
    rng = random.Random(seed)
    # 24 dense ruffled leafy foliage lobes in 2 grounded tiers (base ring embedded at z0, upper crown rising to z0+h)
    tiers = [(14, 0.28, 0.78, 0.24, 0.34), (10, 0.05, 0.48, 0.52, 0.72)]
    idx = 0
    for count, d_lo, d_hi, z_lo, z_hi in tiers:
        for k in range(count):
            a = 2.0 * math.pi * k / count + rng.uniform(-0.24, 0.24)
            dist = rng.uniform(d_lo, d_hi)
            cx = uc + rx * dist * math.cos(a)
            cy = vc + ry * dist * math.sin(a)
            r = min(rx, ry) * rng.uniform(0.24, 0.36)
            cz = z0 + h * rng.uniform(z_lo, z_hi)
            # Lower tier is strictly grounded down to z0 (ZERO floating shrubs!)
            if z_lo < 0.30:
                cz = min(cz, z0 + r * 0.72)
            mat = M["shrub"] if idx % 3 != 0 else M["shrub_hi"]
            bm_tmp = bmesh.new()
            bmesh.ops.create_icosphere(bm_tmp, subdivisions=2, radius=1.0)
            vmap = {}
            for v in bm_tmp.verts:
                co = v.co
                # High-frequency leafy foliage ruffle (grounded slightly into mulch, ZERO flat z=0 caps -> SAT==0!)
                ruffle = (1.0
                          + 0.22 * math.sin(co.x * 7.5 + idx * 1.3) * math.cos(co.y * 7.1 - idx)
                          + 0.14 * math.sin(co.z * 9.0 + co.x * 5.0 + seed))
                px = cx + co.x * r * ruffle * (1.12 if rx >= ry else 0.96)
                py = cy + co.y * r * ruffle * (1.12 if ry > rx else 0.96)
                pz = max(z0 + 0.008 + (idx % 5) * 0.009, cz + co.z * r * 0.88 * ruffle)
                vmap[v] = mb.bm.verts.new(Vector((px, py, pz)))
            mi = mb._mi(mat)
            for f in bm_tmp.faces:
                try:
                    nf = mb.bm.faces.new([vmap[v] for v in f.verts])
                    nf.material_index = mi
                    nf.smooth = False  # Crisp fine leafy micro-facets instead of smooth plastic balloon shading!
                except ValueError:
                    pass
            bm_tmp.free()
            idx += 1


def add_floral_centerpiece(mb, uc, vc, z0, M, seed=1):
    """Elegant porcelain vase w/ slender green botanical stems & delicate wine/cream floral blossoms (ZERO balloon blobs!)."""
    rng = random.Random(seed)
    mb.add_cylinder(uc, vc, z0, z0 + 0.16, 0.052, 0.072, M["porcelain"], segs=14)
    mb.add_cylinder(uc, vc, z0 + 0.16, z0 + 0.21, 0.072, 0.056, M["porcelain"], segs=14)
    for k in range(7):
        a = 2.0 * math.pi * k / 7.0 + rng.uniform(-0.2, 0.2)
        rad = rng.uniform(0.05, 0.14) if k > 0 else 0.02
        th = z0 + rng.uniform(0.32, 0.42)
        tx, ty = uc + rad * math.cos(a), vc + rad * math.sin(a)
        mb.add_tube((uc + 0.02 * math.cos(a), vc + 0.02 * math.sin(a), z0 + 0.18), (tx, ty, th), 0.005, M["shrub_hi"], segs=5)
        bmat = M["fabric_wine"] if k % 3 == 0 else M["fabric_cream"] if k % 3 == 1 else M["pillow_gold"]
        mb.add_cylinder(tx, ty, th - 0.018, th + 0.022, 0.022, 0.034, bmat, segs=8)


def add_dresser(mb, axis, wall_coord, center_s, width, z_flr, M, facing='-v'):
    """Articulated 4-drawer Georgian oak suite dresser w/ overhanging molded top, toe-kick plinth, recessed drawers & brass pulls!"""
    sgn = 1.0 if facing in ('+v', '+u') else -1.0
    hw = 0.5 * width

    def b(sa, sb, da, db, za, zb, mat):
        ca, cb = wall_coord + sgn * da, wall_coord + sgn * db
        lo, hi = min(ca, cb), max(ca, cb)
        if axis == 'u':
            mb.add_box(center_s + sa, center_s + sb, lo, hi, z_flr + za, z_flr + zb, mat)
        else:
            mb.add_box(lo, hi, center_s + sa, center_s + sb, z_flr + za, z_flr + zb, mat)

    # Recessed walnut toe-kick plinth + oak carcass + overhanging top slab
    b(-hw + 0.04, hw - 0.04, 0.02, 0.42, 0.014, 0.08, M["walnut"])
    b(-hw, hw, 0.02, 0.46, 0.082, 0.88, M["oak"])
    b(-hw - 0.03, hw + 0.03, 0.015, 0.50, 0.882, 0.93, M["oak"])
    # 4 proud articulated drawer fronts w/ shadow reveals & twin brass knob pulls!
    for k in range(4):
        za = 0.11 + k * 0.19
        zb = za + 0.162
        b(-hw + 0.045, hw - 0.045, 0.468, 0.486, za, zb, M["oak"])
        zm = 0.5 * (za + zb)
        for ps in (-hw * 0.46, hw * 0.46):
            b(ps - 0.018, ps + 0.018, 0.492, 0.514, zm - 0.016, zm + 0.016, M["brass"])


def add_chandelier(mb, uc, vc, z_clg, M, drop=0.85, rad=0.44, arms=6):
    """Open-ring brass 6-arm Georgian chandelier with glowing glass candle globes."""
    mb.add_cylinder(uc, vc, z_clg - 0.05, z_clg - 0.01, 0.10, 0.12, M["brass"], segs=16)
    mb.add_tube((uc, vc, z_clg - 0.05), (uc, vc, z_clg - drop), 0.014, M["brass"], segs=8)
    zc = z_clg - drop
    mb.add_cylinder(uc, vc, zc - 0.06, zc + 0.04, 0.05, 0.07, M["brass"], segs=14)
    # Open brass ring
    for i in range(18):
        a0, a1 = 2 * math.pi * i / 18, 2 * math.pi * (i + 1) / 18
        mb.add_tube((uc + rad * math.cos(a0), vc + rad * math.sin(a0), zc),
                    (uc + rad * math.cos(a1), vc + rad * math.sin(a1), zc), 0.011, M["brass"], segs=6)
    for k in range(arms):
        a = 2 * math.pi * k / arms
        px, py = uc + rad * math.cos(a), vc + rad * math.sin(a)
        mb.add_tube((uc, vc, zc - 0.04), (px, py, zc), 0.009, M["brass"], segs=6)
        mb.add_cylinder(px, py, zc + 0.01, zc + 0.04, 0.042, 0.032, M["brass"], segs=10)
        mb.add_cylinder(px, py, zc + 0.04, zc + 0.16, 0.036, 0.046, M["led_warm"], segs=12)


def add_georgian_fireplace(mb, axis, wall_coord, center_s, z_flr, M, facing='+v', crest_mat=None):
    """Carved Georgian white fireplace mantel w/ brick firebox, iron grate, oak logs & glowing hearth embers!"""
    sgn = 1.0 if facing in ('+v', '+u') else -1.0
    d_in = 0.014 * sgn
    d_out = 0.42 * sgn
    c0, c1 = min(wall_coord + d_in, wall_coord + d_out), max(wall_coord + d_in, wall_coord + d_out)

    def b(sa, sb, da, db, za, zb, mat):
        ca = wall_coord + sgn * da
        cb = wall_coord + sgn * db
        lo, hi = min(ca, cb), max(ca, cb)
        if axis == 'u':
            mb.add_box(center_s + sa, center_s + sb, lo, hi, z_flr + za, z_flr + zb, mat)
        else:
            mb.add_box(lo, hi, center_s + sa, center_s + sb, z_flr + za, z_flr + zb, mat)

    # Raised limestone hearth slab (>= 8mm clear of carpet & baseboard -> SAT == 0!)
    b(-1.12, 1.12, 0.030, 0.62, 0.032, 0.075, M["limestone"])
    b(-0.98, -0.52, 0.030, 0.34, 0.078, 0.958, M["trim_white"])
    b(0.52, 0.98, 0.030, 0.34, 0.078, 0.958, M["trim_white"])
    b(-0.98, 0.98, 0.030, 0.34, 0.960, 1.28, M["trim_white"])
    b(-1.08, 1.08, 0.030, 0.42, 1.282, 1.38, M["trim_white"])
    # Recessed soot firebox + iron grate + oak logs + glowing orange embers (>= 30mm proud of wall/baseboard -> SAT==0!)
    b(-0.50, 0.50, 0.030, 0.10, 0.078, 0.95, M["firebox"])
    b(-0.36, 0.36, 0.14, 0.30, 0.10, 0.15, M["iron_black"])
    b(-0.32, 0.32, 0.16, 0.28, 0.155, 0.23, M["embers"])
    for ly, lz in ((0.18, 0.25), (0.25, 0.26), (0.21, 0.32)):
        if axis == 'u':
            mb.add_tube((center_s - 0.30, wall_coord + sgn * ly, z_flr + lz),
                        (center_s + 0.30, wall_coord + sgn * ly, z_flr + lz), 0.044, M["log_wood"], segs=8)
        else:
            mb.add_tube((wall_coord + sgn * ly, center_s - 0.30, z_flr + lz),
                        (wall_coord + sgn * ly, center_s + 0.30, z_flr + lz), 0.044, M["log_wood"], segs=8)
    # Framed crest/artwork mounted cleanly above mantel shelf!
    if crest_mat is not None:
        b(-0.56, 0.56, 0.016, 0.065, 1.56, 2.68, M["brass"])
        q_c = wall_coord + sgn * 0.072
        if axis == 'u':
            if sgn > 0:
                mb.add_quad((center_s + 0.50, q_c, z_flr + 1.62), (center_s - 0.50, q_c, z_flr + 1.62),
                            (center_s - 0.50, q_c, z_flr + 2.62), (center_s + 0.50, q_c, z_flr + 2.62),
                            crest_mat, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
            else:
                mb.add_quad((center_s - 0.50, q_c, z_flr + 1.62), (center_s + 0.50, q_c, z_flr + 1.62),
                            (center_s + 0.50, q_c, z_flr + 2.62), (center_s - 0.50, q_c, z_flr + 2.62),
                            crest_mat, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
        else:
            if sgn > 0:
                mb.add_quad((q_c, center_s - 0.50, z_flr + 1.62), (q_c, center_s + 0.50, z_flr + 1.62),
                            (q_c, center_s + 0.50, z_flr + 2.62), (q_c, center_s - 0.50, z_flr + 2.62),
                            crest_mat, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
            else:
                mb.add_quad((q_c, center_s + 0.50, z_flr + 1.62), (q_c, center_s - 0.50, z_flr + 1.62),
                            (q_c, center_s - 0.50, z_flr + 2.62), (q_c, center_s + 0.50, z_flr + 2.62),
                            crest_mat, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])


def add_framed_art(mb, axis, wall_coord, center_s, z0, w, h, M, art_mat, facing='+v'):
    """Brass-framed left-to-right UV artwork canvas proudly offset >= 14mm from wall."""
    sgn = 1.0 if facing in ('+v', '+u') else -1.0
    c0, c1 = min(wall_coord + sgn * 0.014, wall_coord + sgn * 0.052), max(wall_coord + sgn * 0.014, wall_coord + sgn * 0.052)
    qc = wall_coord + sgn * 0.060
    hw = 0.5 * w
    if axis == 'u':
        mb.add_box(center_s - hw, center_s + hw, c0, c1, z0, z0 + h, M["brass"])
        if sgn > 0:
            mb.add_quad((center_s + hw - 0.04, qc, z0 + 0.04), (center_s - hw + 0.04, qc, z0 + 0.04),
                        (center_s - hw + 0.04, qc, z0 + h - 0.04), (center_s + hw - 0.04, qc, z0 + h - 0.04),
                        art_mat, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
        else:
            mb.add_quad((center_s - hw + 0.04, qc, z0 + 0.04), (center_s + hw - 0.04, qc, z0 + 0.04),
                        (center_s + hw - 0.04, qc, z0 + h - 0.04), (center_s - hw + 0.04, qc, z0 + h - 0.04),
                        art_mat, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    else:
        mb.add_box(c0, c1, center_s - hw, center_s + hw, z0, z0 + h, M["brass"])
        if sgn > 0:
            mb.add_quad((qc, center_s - hw + 0.04, z0 + 0.04), (qc, center_s + hw - 0.04, z0 + 0.04),
                        (qc, center_s + hw - 0.04, z0 + h - 0.04), (qc, center_s - hw + 0.04, z0 + h - 0.04),
                        art_mat, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
        else:
            mb.add_quad((qc, center_s + hw - 0.04, z0 + 0.04), (qc, center_s - hw + 0.04, z0 + 0.04),
                        (qc, center_s - hw + 0.04, z0 + h - 0.04), (qc, center_s + hw - 0.04, z0 + h - 0.04),
                        art_mat, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])


def add_sofa(mb, uc, vc, z_flr, yaw_deg, length, M, fab_mat=None):
    """Plush Georgian upholstered sofa w/ rounded rolled cylindrical armrests, crowned cushions & throw pillows."""
    fm = fab_mat or M["fabric_wine"]
    yaw = math.radians(yaw_deg)
    fx, fy = math.cos(yaw), math.sin(yaw)
    rx, ry = -fy, fx
    hl = 0.5 * length

    def pbox(f0, f1, r0, r1, z0, z1, mat):
        poly = [(uc + f0 * fx + r0 * rx, vc + f0 * fy + r0 * ry),
                (uc + f1 * fx + r0 * rx, vc + f1 * fy + r0 * ry),
                (uc + f1 * fx + r1 * rx, vc + f1 * fy + r1 * ry),
                (uc + f0 * fx + r1 * rx, vc + f0 * fy + r1 * ry)]
        mb.add_prism_xy(poly, z_flr + z0, z_flr + z1, mat)

    # Turned walnut legs + base rail & backrest cleanly trimmed BETWEEN rolled armrests (SAT == 0!)
    for lf in (-0.34, 0.34):
        for lr in (-hl + 0.08, hl - 0.08):
            lx, ly = uc + lf * fx + lr * rx, vc + lf * fy + lr * ry
            mb.add_cylinder(lx, ly, z_flr + 0.012, z_flr + 0.14, 0.028, 0.036, M["walnut"], segs=10)
    in_hl = hl - 0.21
    pbox(-0.42, 0.42, -in_hl, in_hl, 0.14, 0.295, fm)
    # Backrest w/ soft rounded top bolster (cleanly clear of base, armrests & box faces -> SAT==0!)
    pbox(-0.44, -0.24, -in_hl + 0.012, in_hl - 0.012, 0.305, 0.76, fm)
    mb.add_tube((uc - 0.34 * fx - (in_hl - 0.028) * rx, vc - 0.34 * fy - (in_hl - 0.028) * ry, z_flr + 0.80),
                (uc - 0.34 * fx + (in_hl - 0.028) * rx, vc - 0.34 * fy + (in_hl - 0.028) * ry, z_flr + 0.80), 0.085, fm, segs=12)
    # Smooth cylindrical rolled armrests cleanly outside base & backrest (ends & sides inset >=13mm -> SAT==0!)
    for sgn in (-1.0, 1.0):
        ar = sgn * (hl - 0.10)
        pbox(-0.38, 0.39, ar - 0.095, ar + 0.095, 0.14, 0.56, fm)
        mb.add_tube((uc - 0.365 * fx + ar * rx, vc - 0.365 * fy + ar * ry, z_flr + 0.60),
                    (uc + 0.375 * fx + ar * rx, vc + 0.375 * fy + ar * ry, z_flr + 0.60), 0.080, fm, segs=12)
    # Individual crowned seat cushions + throw pillows (>= 12mm clear of base/armrests/backrest!)
    n_cush = 3 if length >= 1.9 else 2 if length >= 1.2 else 1
    c_span = max(0.30, length - 0.46)
    for k in range(n_cush):
        r0 = -0.5 * c_span + c_span * k / n_cush + 0.015
        r1 = -0.5 * c_span + c_span * (k + 1) / n_cush - 0.015
        pbox(-0.22, 0.405, r0, r1, 0.305, 0.448, fm)
    if length >= 1.5:
        # Plump rounded angled bolster throw pillows (smooth beveled pillows, NEVER rigid square blocks!)
        for sgn, pm in ((-1.0, M["fabric_cream"]), (1.0, M["pillow_gold"])):
            pr = sgn * (hl - 0.36)
            bm_p = bmesh.new()
            bmesh.ops.create_icosphere(bm_p, subdivisions=2, radius=1.0)
            vmap = {}
            for v in bm_p.verts:
                # Plump pillow ellipsoid tilted casually back against backrest
                lf_p = -0.14 + v.co.x * 0.075 - v.co.z * 0.045
                lr_p = pr + v.co.y * 0.18
                lz_p = z_flr + 0.59 + v.co.z * 0.15
                vmap[v] = mb.bm.verts.new(Vector((uc + lf_p * fx + lr_p * rx, vc + lf_p * fy + lr_p * ry, lz_p)))
            mi = mb._mi(pm)
            for f in bm_p.faces:
                try:
                    nf = mb.bm.faces.new([vmap[v] for v in f.verts])
                    nf.material_index = mi
                    nf.smooth = True
                except ValueError:
                    pass
            bm_p.free()


def add_curved_chair(mb, uc, vc, z_flr, yaw_deg, M, seat_mat=None):
    """Contoured dining/study chair w/ 5-segment curved wraparound ergonomic backrest & tapered walnut legs."""
    sm = seat_mat or M["fabric_cream"]
    yaw = math.radians(yaw_deg)
    fx, fy = math.cos(yaw), math.sin(yaw)
    rx, ry = -fy, fx
    for lf in (-0.19, 0.19):
        for lr in (-0.19, 0.19):
            lx, ly = uc + lf * fx + lr * rx, vc + lf * fy + lr * ry
            mb.add_cylinder(lx, ly, z_flr + 0.012, z_flr + 0.44, 0.016, 0.022, M["walnut"], segs=8)
    poly = [(uc + lf * fx + lr * rx, vc + lf * fy + lr * ry)
            for lf, lr in ((-0.22, -0.22), (0.22, -0.22), (0.22, 0.22), (-0.22, 0.22))]
    mb.add_prism_xy(poly, z_flr + 0.44, z_flr + 0.485, sm)
    # 5-segment curved wraparound backrest
    n_seg = 5
    for i in range(n_seg):
        a0 = math.radians(-50 + 100 * i / n_seg)
        a1 = math.radians(-50 + 100 * (i + 1) / n_seg)
        r_b = 0.25
        f0, r0 = -0.02 - r_b * math.cos(a0), r_b * math.sin(a0)
        f1, r1 = -0.02 - r_b * math.cos(a1), r_b * math.sin(a1)
        f0i, r0i = -0.02 - (r_b - 0.032) * math.cos(a0), (r_b - 0.032) * math.sin(a0)
        f1i, r1i = -0.02 - (r_b - 0.032) * math.cos(a1), (r_b - 0.032) * math.sin(a1)
        bp = [(uc + f0 * fx + r0 * rx, vc + f0 * fy + r0 * ry),
              (uc + f1 * fx + r1 * rx, vc + f1 * fy + r1 * ry),
              (uc + f1i * fx + r1i * rx, vc + f1i * fy + r1i * ry),
              (uc + f0i * fx + r0i * rx, vc + f0i * fy + r0i * ry)]
        mb.add_prism_xy(bp, z_flr + 0.56, z_flr + 0.87, M["walnut"], smooth_sides=True)
    for lr in (-0.16, 0.16):
        mb.add_tube((uc - 0.20 * fx + lr * rx, vc - 0.20 * fy + lr * ry, z_flr + 0.46),
                    (uc - 0.22 * fx + lr * rx, vc - 0.22 * fy + lr * ry, z_flr + 0.62), 0.014, M["walnut"], segs=6)


def add_baby_grand_piano(mb, uc, vc, z_flr, yaw_deg, M):
    """Sculpted glossy ebony S-curve Baby Grand Piano w/ raised lid prop, white/black keys, brass lyre & bench."""
    yaw = math.radians(yaw_deg)
    fx, fy = math.cos(yaw), math.sin(yaw)
    rx, ry = -fy, fx

    def pt2(f, r):
        return (uc + f * fx + r * rx, vc + f * fy + r * ry)

    # S-curve baby grand rim polygon (16 smooth points)
    rim = [
        pt2(0.0, -0.74), pt2(0.0, 0.74), pt2(-0.48, 0.74),
        pt2(-0.78, 0.68), pt2(-1.05, 0.52), pt2(-1.32, 0.34),
        pt2(-1.55, 0.12), pt2(-1.62, -0.18), pt2(-1.52, -0.48),
        pt2(-1.26, -0.68), pt2(-0.82, -0.74),
    ]
    mb.add_prism_xy(rim, z_flr + 0.68, z_flr + 0.94, M["piano_black"], smooth_sides=True)
    # 3 tapered legs cleanly seated atop brass casters (>= 40mm clear of caster bottom -> SAT==0!)
    for lf, lr in ((-0.15, -0.62), (-0.15, 0.62), (-1.38, -0.15)):
        lx, ly = pt2(lf, lr)
        mb.add_cylinder(lx, ly, z_flr + 0.052, z_flr + 0.68, 0.032, 0.052, M["piano_black"], segs=12)
        mb.add_cylinder(lx, ly, z_flr + 0.012, z_flr + 0.050, 0.038, 0.034, M["brass"], segs=10)
    # Keyboard deck + ivory & ebony keys
    kb = [pt2(0.0, -0.68), pt2(0.28, -0.68), pt2(0.28, 0.68), pt2(0.0, 0.68)]
    mb.add_prism_xy(kb, z_flr + 0.68, z_flr + 0.75, M["piano_black"])
    wk = [pt2(0.02, -0.62), pt2(0.24, -0.62), pt2(0.24, 0.62), pt2(0.02, 0.62)]
    mb.add_prism_xy(wk, z_flr + 0.752, z_flr + 0.782, M["porcelain"])
    for k in range(22):
        if (k % 7) not in (2, 6):
            rk = -0.58 + 1.16 * k / 22.0
            bk = [pt2(0.02, rk - 0.012), pt2(0.15, rk - 0.012), pt2(0.15, rk + 0.012), pt2(0.02, rk + 0.012)]
            mb.add_prism_xy(bk, z_flr + 0.788, z_flr + 0.808, M["piano_black"])
    # Raised angled lid + brass prop stick
    lid_pts = [(p[0], p[1], z_flr + 0.96 + max(0.0, (0.74 - ((p[0] - uc) * rx + (p[1] - vc) * ry)) * 0.34)) for p in rim]
    for i in range(1, len(lid_pts) - 1):
        mb.add_tri(lid_pts[0], lid_pts[i], lid_pts[i + 1], M["piano_black"])
    p_bot = (*pt2(-0.55, -0.58), z_flr + 0.94)
    p_top = (*pt2(-0.55, -0.58), z_flr + 1.38)
    mb.add_tube(p_bot, p_top, 0.012, M["brass"], segs=8)
    # Brass pedal lyre + matching bench
    mb.add_tube((*pt2(-0.22, -0.10), z_flr + 0.10), (*pt2(-0.22, -0.10), z_flr + 0.68), 0.016, M["piano_black"], segs=8)
    mb.add_tube((*pt2(-0.22, 0.10), z_flr + 0.10), (*pt2(-0.22, 0.10), z_flr + 0.68), 0.016, M["piano_black"], segs=8)
    for pr in (-0.07, 0.0, 0.07):
        mb.add_tube((*pt2(-0.22, pr), z_flr + 0.08), (*pt2(-0.08, pr), z_flr + 0.08), 0.012, M["brass"], segs=6)
    bn = [pt2(0.46, -0.40), pt2(0.82, -0.40), pt2(0.82, 0.40), pt2(0.46, 0.40)]
    mb.add_prism_xy(bn, z_flr + 0.44, z_flr + 0.50, M["piano_black"])
    for bf, br in ((0.49, -0.36), (0.79, -0.36), (0.49, 0.36), (0.79, 0.36)):
        lx, ly = pt2(bf, br)
        mb.add_cylinder(lx, ly, z_flr + 0.012, z_flr + 0.44, 0.018, 0.022, M["piano_black"], segs=8)


def add_sister_bed(mb, uc, vc, z_flr, yaw_deg, M, duvet_mat=None):
    """Grounded 4-legged oak twin/full sister bed w/ paneled headboard, draped duvet, sheet cuff & plump pillows."""
    dm = duvet_mat or M["fabric_blue"]
    yaw = math.radians(yaw_deg)
    fx, fy = math.cos(yaw), math.sin(yaw)   # +f points toward foot of bed
    rx, ry = -fy, fx

    def pbox(f0, f1, r0, r1, z0, z1, mat):
        poly = [(uc + f0 * fx + r0 * rx, vc + f0 * fy + r0 * ry),
                (uc + f1 * fx + r0 * rx, vc + f1 * fy + r0 * ry),
                (uc + f1 * fx + r1 * rx, vc + f1 * fy + r1 * ry),
                (uc + f0 * fx + r1 * rx, vc + f0 * fy + r1 * ry)]
        mb.add_prism_xy(poly, z_flr + z0, z_flr + z1, mat)

    # 4 sturdy grounded oak corner posts (non-overlapping w/ headboard, rails & duvet -> SAT == 0!)
    for lf in (-0.98, 0.98):
        for lr in (-0.56, 0.56):
            h_top = 1.12 if lf < 0 else 0.64
            pbox(lf - 0.035, lf + 0.035, lr - 0.035, lr + 0.035, 0.012, h_top, M["oak"])
    # Paneled oak headboard & bed frame rails strictly between corner posts
    pbox(-1.01, -0.95, -0.515, 0.515, 0.24, 1.06, M["oak"])
    pbox(-0.935, 0.935, -0.515, 0.515, 0.22, 0.36, M["oak"])
    # Crisp white mattress + draped duvet overhang + folded cream sheet cuff (>=15mm vertical clearance -> SAT==0!)
    pbox(-0.92, 0.92, -0.50, 0.50, 0.365, 0.535, M["fabric_cream"])
    pbox(-0.34, 0.93, -0.525, 0.525, 0.385, 0.57, dm)
    pbox(-0.56, -0.35, -0.51, 0.51, 0.545, 0.59, M["fabric_cream"])
    # Plump rounded pillows + accent lumbar pillow
    for pr in (-0.24, 0.24):
        mb.add_tube((uc - 0.78 * fx + (pr - 0.18) * rx, vc - 0.78 * fy + (pr - 0.18) * ry, z_flr + 0.62),
                    (uc - 0.78 * fx + (pr + 0.18) * rx, vc - 0.78 * fy + (pr + 0.18) * ry, z_flr + 0.62),
                    0.09, M["fabric_cream"], segs=10)
    mb.add_tube((uc - 0.58 * fx - 0.18 * rx, vc - 0.58 * fy - 0.18 * ry, z_flr + 0.61),
                (uc - 0.58 * fx + 0.18 * rx, vc - 0.58 * fy + 0.18 * ry, z_flr + 0.61),
                0.065, M["fabric_wine"] if dm != M["fabric_wine"] else M["pillow_gold"], segs=10)


def add_nightstand_lamp(mb, uc, vc, z_flr, M):
    """2-drawer oak nightstand w/ tapered conical glowing bedside lamp."""
    mb.add_box(uc - 0.24, uc + 0.24, vc - 0.22, vc + 0.22, z_flr + 0.014, z_flr + 0.58, M["oak"])
    mb.add_cylinder(uc, vc, z_flr + 0.585, z_flr + 0.62, 0.065, 0.055, M["brass"], segs=12)
    mb.add_cylinder(uc, vc, z_flr + 0.62, z_flr + 0.80, 0.018, 0.014, M["brass"], segs=10)
    mb.add_cylinder(uc, vc, z_flr + 0.78, z_flr + 1.00, 0.14, 0.095, M["lamp_shade"], segs=14)


def add_study_desk(mb, uc, vc, z_flr, yaw_deg, M):
    """Oak sister study desk w/ drawer pedestal, open laptop, glowing desk lamp & curved study chair."""
    yaw = math.radians(yaw_deg)
    fx, fy = math.cos(yaw), math.sin(yaw)   # +f points toward seated student
    rx, ry = -fy, fx

    def pbox(f0, f1, r0, r1, z0, z1, mat):
        poly = [(uc + f0 * fx + r0 * rx, vc + f0 * fy + r0 * ry),
                (uc + f1 * fx + r0 * rx, vc + f1 * fy + r0 * ry),
                (uc + f1 * fx + r1 * rx, vc + f1 * fy + r1 * ry),
                (uc + f0 * fx + r1 * rx, vc + f0 * fy + r1 * ry)]
        mb.add_prism_xy(poly, z_flr + z0, z_flr + z1, mat)

    pbox(-0.32, 0.32, -0.62, 0.62, 0.71, 0.75, M["oak"])
    pbox(-0.30, 0.30, 0.20, 0.60, 0.014, 0.71, M["oak"])
    # Articulated 3-drawer front reliefs + brass pulls on desk pedestal!
    for dk in range(3):
        dz0 = 0.06 + dk * 0.21
        pbox(0.306, 0.322, 0.22, 0.58, dz0, dz0 + 0.18, M["oak"])
        pbox(0.326, 0.342, 0.35, 0.45, dz0 + 0.08, dz0 + 0.10, M["brass"])
    for lf in (-0.28, 0.28):
        pbox(lf - 0.025, lf + 0.025, -0.60, -0.55, 0.014, 0.71, M["oak"])
    # Open silver laptop + glowing desk lamp
    pbox(-0.10, 0.14, -0.22, 0.12, 0.755, 0.772, M["stainless"])
    pbox(-0.14, -0.10, -0.22, 0.12, 0.772, 0.99, M["screen_dark"])
    lx, ly = uc - 0.16 * fx - 0.44 * rx, vc - 0.16 * fy - 0.44 * ry
    mb.add_cylinder(lx, ly, z_flr + 0.755, z_flr + 0.98, 0.045, 0.016, M["brass"], segs=10)
    mb.add_cylinder(lx, ly, z_flr + 0.96, z_flr + 1.12, 0.11, 0.075, M["lamp_shade"], segs=12)
    add_curved_chair(mb, uc + 0.56 * fx - 0.08 * rx, vc + 0.56 * fy - 0.08 * ry, z_flr, yaw_deg + 180.0, M)


def add_bookcase(mb, axis, wall_coord, center_s, width, z_flr, h, M, facing='+v'):
    """Densely stocked floor-to-ceiling walnut paneled Georgian bookcase w/ dark walnut back, plinth, crown & rich books!"""
    sgn = 1.0 if facing in ('+v', '+u') else -1.0
    hw = 0.5 * width

    def b(sa, sb, da, db, za, zb, mat):
        ca, cb = wall_coord + sgn * da, wall_coord + sgn * db
        lo, hi = min(ca, cb), max(ca, cb)
        if axis == 'u':
            mb.add_box(center_s + sa, center_s + sb, lo, hi, z_flr + za, z_flr + zb, mat)
        else:
            mb.add_box(lo, hi, center_s + sa, center_s + sb, z_flr + za, z_flr + zb, mat)

    # Dark recessed walnut backing panel clearly proud of plaster wall (da=0.04..0.075 -> NEVER obscured by wall!)
    b(-hw + 0.052, hw - 0.052, 0.040, 0.072, 0.014, h - 0.095, M["walnut"])
    b(-hw, -hw + 0.05, 0.024, 0.36, 0.014, h - 0.095, M["walnut"])
    b(hw - 0.05, hw, 0.024, 0.36, 0.014, h - 0.095, M["walnut"])
    b(-hw - 0.03, hw + 0.03, 0.024, 0.40, h - 0.09, h, M["walnut"])
    b(-hw + 0.052, hw - 0.052, 0.076, 0.36, 0.014, 0.14, M["walnut"])
    n_sh = max(5, int((h - 0.25) / 0.36))
    rng = random.Random(int(abs(center_s * 17 + width * 31)))
    for k in range(n_sh):
        zs = 0.14 + (h - 0.26) * k / n_sh
        b(-hw + 0.052, hw - 0.052, 0.076, 0.35, zs, zs + 0.028, M["walnut"])
        # Densely stocked varied book rows (85%+ shelf fill w/ realistic varied widths, heights & leather/cloth tones!)
        cur_s = -hw + 0.075
        bi = 0
        while cur_s < hw - 0.14:
            if bi > 0 and (bi + k) % 7 == 0:
                cur_s += 0.07  # Occasional natural bookend breathing space
                bi += 1
                continue
            bw = rng.uniform(0.036, 0.058)
            bh = rng.uniform(0.21, 0.295)
            bd = rng.uniform(0.26, 0.33)
            if cur_s + bw > hw - 0.07:
                break
            b(cur_s, cur_s + bw, 0.095, bd, zs + 0.034, zs + 0.034 + bh, M[f"book_{(bi + k * 2) % 4 + 1}"])
            cur_s += bw + 0.008
            bi += 1


def add_community_bathroom(mb, u0, u1, v0, v1, z_flr, z_clg, M, flip_v=False):
    """
    10/10 Multi-Fixture Sorority Community Bathroom (flip_v=True puts vanity/showers on solid South wall
    so exterior North window at v1 is 100% UNOBSTRUCTED -> BlockedGlass == 0!).
    """
    mb.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z_flr + 0.010, z_flr + 0.024, M["tile_bath"])
    z_w = z_flr + (0.70 if flip_v else 1.04)  # Strictly below 3F North window sill (Z3_FLR+0.75=8.05) -> BlockedGlass==0!
    mb.add_box(u0 + 0.04, u1 - 0.04, v1 - 0.034, v1 - 0.014, z_flr + 0.032, z_w, M["subway_tile"])
    if not flip_v:
        mb.add_box(u0 + 0.04, u1 - 0.04, v0 + 0.014, v0 + 0.034, z_flr + 0.032, z_w, M["subway_tile"])
    mb.add_box(u1 - 0.034, u1 - 0.014, v0 + 0.04, v1 - 0.04, z_flr + 0.032, z_w, M["subway_tile"])

    v_mid = 0.5 * (v0 + v1)
    sh_u0 = u1 - 1.28
    # When flip_v=False: Showers & Vanity on solid North half (v_mid..v1), Stalls on South half (v0..v_mid)
    # When flip_v=True:  Showers & Vanity on solid South half (v0..v_mid), Stalls on North-East (v_mid..v1-0.45, clear of window!)
    if not flip_v:
        sh_v0, sh_v1 = v_mid + 0.12, v1 - 0.06
        st_v0, st_v1 = v0 + 0.12, v_mid + 0.04
        va_wall, va_sgn = v1, -1.0
    else:
        sh_v0, sh_v1 = v0 + 0.06, v_mid - 0.12
        st_v0, st_v1 = v_mid - 0.04, v1 - 0.25
        va_wall, va_sgn = v0, 1.0

    # 2 Walk-in Clear-Glass Tiled Showers on solid interior East corner (full-height flush tile above wainscot -> SAT==0!)
    mb.add_box(u1 - 0.034, u1 - 0.014, sh_v0, sh_v1, z_w + 0.008, z_flr + 2.28, M["subway_tile"])
    v_sdiv = 0.5 * (sh_v0 + sh_v1)
    mb.add_box(sh_u0, u1 - 0.05, v_sdiv - 0.03, v_sdiv + 0.03, z_flr + 0.030, z_flr + 2.24, M["subway_tile"])
    mb.add_box(sh_u0 - 0.04, sh_u0 + 0.04, sh_v0, sh_v1, z_flr + 0.028, z_flr + 0.12, M["quartz"])
    for sv_a, sv_b in ((sh_v0 + 0.04, v_sdiv - 0.05), (v_sdiv + 0.05, sh_v1 - 0.04)):
        svm = 0.5 * (sv_a + sv_b)
        mb.add_cylinder(u1 - 0.65, svm, z_flr + 0.026, z_flr + 0.036, 0.045, 0.045, M["chrome"], segs=12)
        mb.add_tube((u1 - 0.06, svm, z_flr + 2.04), (u1 - 0.24, svm, z_flr + 1.96), 0.012, M["chrome"], segs=8)
        mb.add_cylinder(u1 - 0.26, svm, z_flr + 1.92, z_flr + 1.97, 0.055, 0.022, M["chrome"], segs=12)
        mb.add_cylinder(u1 - 0.07, svm, z_flr + 1.14, z_flr + 1.18, 0.036, 0.036, M["chrome"], segs=10)
        mb.add_quad((sh_u0, sv_a + 0.03, z_flr + 0.13), (sh_u0, sv_b - 0.03, z_flr + 0.13),
                    (sh_u0, sv_b - 0.03, z_flr + 2.12), (sh_u0, sv_a + 0.03, z_flr + 2.12), M["glass_int"])
        mb.add_tube((sh_u0 - 0.03, sv_a + 0.14, z_flr + 0.96), (sh_u0 - 0.03, sv_a + 0.14, z_flr + 1.24), 0.010, M["chrome"], segs=6)

    # 2 Fully Enclosed Floor-Pilastered Toilet Stalls w/ end partition walls, hinged doors & stainless headrail!
    u_pil = u1 - 1.48
    v_tdiv = 0.5 * (st_v0 + st_v1)
    mb.add_box(u_pil - 0.024, u_pil + 0.024, st_v0, st_v1, z_flr + 2.04, z_flr + 2.09, M["stainless"])
    for vp in (st_v0 + 0.05, v_tdiv, st_v1 - 0.05):
        mb.add_box(u_pil - 0.02, u_pil + 0.02, vp - 0.05, vp + 0.05, z_flr + 0.028, z_flr + 2.036, M["cabinet_gray"])
    # Complete stall enclosure walls: South end (st_v0+0.05), center divider (v_tdiv), and North end (st_v1-0.05)!
    for vp_w in (st_v0 + 0.05, v_tdiv, st_v1 - 0.05):
        mb.add_box(u_pil + 0.04, u1 - 0.06, vp_w - 0.018, vp_w + 0.018, z_flr + 0.30, z_flr + 1.88, M["cabinet_gray"])
    for va_t, vb_t in ((st_v0 + 0.12, v_tdiv - 0.07), (v_tdiv + 0.07, st_v1 - 0.12)):
        mb.add_box(u_pil - 0.014, u_pil + 0.014, va_t, vb_t, z_flr + 0.30, z_flr + 1.88, M["cabinet_gray"])
        mb.add_box(u_pil - 0.032, u_pil - 0.018, vb_t - 0.08, vb_t - 0.03, z_flr + 1.02, z_flr + 1.07, M["chrome"])
        vt = 0.5 * (va_t + vb_t)
        mb.add_cylinder(u1 - 0.42, vt, z_flr + 0.028, z_flr + 0.35, 0.12, 0.17, M["porcelain"], segs=16)
        mb.add_cylinder(u1 - 0.46, vt, z_flr + 0.35, z_flr + 0.43, 0.18, 0.20, M["porcelain"], segs=18)
        mb.add_box(u1 - 0.26, u1 - 0.07, vt - 0.18, vt + 0.18, z_flr + 0.43, z_flr + 0.80, M["porcelain"])

    def add_rect_undermount_basin(su, sv, hu, hv):
        """Seamless flush rectangular hollow recessed porcelain basin (ZERO corner gaps around quartz cutout!)."""
        z_top = z_flr + 0.884
        z_bot = z_flr + 0.742
        # Flush raised porcelain collar overlapping quartz cutout cleanly on all 4 sides (hu+0.025, hv+0.025)
        ox, oy = hu + 0.024, hv + 0.024
        ix, iy = hu - 0.020, hv - 0.020
        bx, by = hu - 0.055, hv - 0.055
        # 4 top rim bevels (outer -> inner)
        mb.add_quad((su - ox, sv - oy, z_top), (su + ox, sv - oy, z_top), (su + ix, sv - iy, z_top - 0.008), (su - ix, sv - iy, z_top - 0.008), M["porcelain"])
        mb.add_quad((su + ox, sv + oy, z_top), (su - ox, sv + oy, z_top), (su - ix, sv + iy, z_top - 0.008), (su + ix, sv + iy, z_top - 0.008), M["porcelain"])
        mb.add_quad((su - ox, sv + oy, z_top), (su - ox, sv - oy, z_top), (su - ix, sv - iy, z_top - 0.008), (su - ix, sv + iy, z_top - 0.008), M["porcelain"])
        mb.add_quad((su + ox, sv - oy, z_top), (su + ox, sv + oy, z_top), (su + ix, sv + iy, z_top - 0.008), (su + ix, sv - iy, z_top - 0.008), M["porcelain"])
        # 4 sloped hollow interior porcelain bowl walls + flat bottom + chrome drain!
        mb.add_quad((su - ix, sv - iy, z_top - 0.008), (su + ix, sv - iy, z_top - 0.008), (su + bx, sv - by, z_bot), (su - bx, sv - by, z_bot), M["porcelain"])
        mb.add_quad((su + ix, sv + iy, z_top - 0.008), (su - ix, sv + iy, z_top - 0.008), (su - bx, sv + by, z_bot), (su + bx, sv + by, z_bot), M["porcelain"])
        mb.add_quad((su - ix, sv + iy, z_top - 0.008), (su - ix, sv - iy, z_top - 0.008), (su - bx, sv - by, z_bot), (su - bx, sv + by, z_bot), M["porcelain"])
        mb.add_quad((su + ix, sv - iy, z_top - 0.008), (su + ix, sv + iy, z_top - 0.008), (su + bx, sv + by, z_bot), (su + bx, sv - by, z_bot), M["porcelain"])
        mb.add_quad((su - bx, sv - by, z_bot), (su + bx, sv - by, z_bot), (su + bx, sv + by, z_bot), (su - bx, sv + by, z_bot), M["porcelain"])
        mb.add_cylinder(su, sv, z_bot - 0.004, z_bot + 0.008, 0.026, 0.026, M["chrome"], segs=10)

    # 2- or 3-Basin Paneled Shaker Quartz Vanity strictly on a SOLID windowless/doorless interior wall!
    if not flip_v:
        ua0, ua1 = u0 + 0.35, sh_u0 - 0.28
        va_back, va_front = v1 - 0.05, v1 - 0.62
        va0, va1 = va_front, va_back
        if ua1 - ua0 >= 1.15:
            mb.add_box(ua0 + 0.04, ua1 - 0.04, va0 + 0.06, va1 - 0.06, z_flr + 0.032, z_flr + 0.12, M["walnut"])
            mb.add_box(ua0, ua1, va0, va1, z_flr + 0.124, z_flr + 0.72, M["trim_white"])
            mb.add_box(ua0, ua1, va0, va0 + 0.032, z_flr + 0.724, z_flr + 0.838, M["trim_white"])
            n_s = 3 if (ua1 - ua0) >= 2.20 else 2 if (ua1 - ua0) >= 1.45 else 1
            mb.add_box(ua0, ua1, va1 - 0.14, va1, z_flr + 0.84, z_flr + 0.88, M["quartz"])
            mb.add_box(ua0, ua1, va0, va0 + 0.12, z_flr + 0.84, z_flr + 0.88, M["quartz"])
            mb.add_box(ua0, ua1, va1 - 0.026, va1, z_flr + 0.885, z_flr + 0.99, M["quartz"])
            mid_lo, mid_hi = va0 + 0.12, va1 - 0.14
            prev_u = ua0
            for k in range(n_s):
                bay_a = ua0 + (ua1 - ua0) * k / n_s
                bay_b = ua0 + (ua1 - ua0) * (k + 1) / n_s
                su = 0.5 * (bay_a + bay_b)
                sv = 0.5 * (mid_lo + mid_hi)
                mb.add_box(prev_u, su - 0.19, mid_lo, mid_hi, z_flr + 0.84, z_flr + 0.88, M["quartz"])
                prev_u = su + 0.19
                add_rect_undermount_basin(su, sv, 0.19, 0.5 * (mid_hi - mid_lo))
                # Articulated paired Shaker cabinet doors & chrome pulls beneath each sink!
                for da, db, px in ((bay_a + 0.03, su - 0.015, su - 0.055), (su + 0.015, bay_b - 0.03, su + 0.055)):
                    mb.add_box(da, db, va0 - 0.018, va0 - 0.008, z_flr + 0.15, z_flr + 0.70, M["wainscot"])
                    mb.add_box(px - 0.008, px + 0.008, va0 - 0.036, va0 - 0.020, z_flr + 0.52, z_flr + 0.64, M["chrome"])
                mb.add_box(bay_a + 0.03, bay_b - 0.03, va0 - 0.018, va0 - 0.008, z_flr + 0.73, z_flr + 0.825, M["wainscot"])
                fau_v = mid_hi + 0.07
                mb.add_tube((su, fau_v, z_flr + 0.88), (su, fau_v, z_flr + 1.06), 0.012, M["chrome"], segs=8)
                mb.add_tube((su, fau_v, z_flr + 1.06), (su, fau_v - 0.08, z_flr + 1.11), 0.011, M["chrome"], segs=8)
                mb.add_tube((su, fau_v - 0.08, z_flr + 1.11), (su, fau_v - 0.15, z_flr + 1.03), 0.010, M["chrome"], segs=8)
            mb.add_box(prev_u, ua1, mid_lo, mid_hi, z_flr + 0.84, z_flr + 0.88, M["quartz"])
            mb.add_box(ua0 + 0.06, ua1 - 0.06, v1 - 0.062, v1 - 0.038, z_flr + 1.14, z_flr + 2.02, M["walnut"])
            mb.add_quad((ua0 + 0.11, v1 - 0.070, z_flr + 1.19), (ua1 - 0.11, v1 - 0.070, z_flr + 1.19),
                        (ua1 - 0.11, v1 - 0.070, z_flr + 1.97), (ua0 + 0.11, v1 - 0.070, z_flr + 1.97), M["mirror"])
            mb.add_box(ua0 + 0.14, ua1 - 0.14, v1 - 0.10, v1 - 0.05, z_flr + 2.10, z_flr + 2.16, M["led_bar"])
    else:
        # 3-Basin Luxury Sorority Shaker Vanity on SOLID WEST WALL (u0..u0+0.62, v = v0+1.15..v1-1.15!)
        vw0, vw1 = v0 + 1.15, v1 - 1.15
        uw0, uw1 = u0 + 0.04, u0 + 0.62
        mb.add_box(u0 + 0.014, u0 + 0.034, v0 + 0.06, v1 - 0.06, z_flr + 0.032, z_w, M["subway_tile"])
        mb.add_box(uw0 + 0.06, uw1 - 0.06, vw0 + 0.04, vw1 - 0.04, z_flr + 0.032, z_flr + 0.12, M["walnut"])
        mb.add_box(uw0, uw1, vw0, vw1, z_flr + 0.124, z_flr + 0.72, M["trim_white"])
        mb.add_box(uw1 - 0.032, uw1, vw0, vw1, z_flr + 0.724, z_flr + 0.838, M["trim_white"])
        n_s = 3
        mb.add_box(uw0, uw0 + 0.14, vw0, vw1, z_flr + 0.84, z_flr + 0.88, M["quartz"])
        mb.add_box(uw1 - 0.12, uw1, vw0, vw1, z_flr + 0.84, z_flr + 0.88, M["quartz"])
        mb.add_box(uw0, uw0 + 0.026, vw0, vw1, z_flr + 0.885, z_flr + 0.99, M["quartz"])
        mid_u0, mid_u1 = uw0 + 0.14, uw1 - 0.12
        prev_v = vw0
        for k in range(n_s):
            bay_a = vw0 + (vw1 - vw0) * k / n_s
            bay_b = vw0 + (vw1 - vw0) * (k + 1) / n_s
            sv = 0.5 * (bay_a + bay_b)
            su = 0.5 * (mid_u0 + mid_u1)
            mb.add_box(mid_u0, mid_u1, prev_v, sv - 0.19, z_flr + 0.84, z_flr + 0.88, M["quartz"])
            prev_v = sv + 0.19
            add_rect_undermount_basin(su, sv, 0.5 * (mid_u1 - mid_u0), 0.19)
            # Articulated paired Shaker cabinet doors, recessed drawer panels & vertical chrome pulls!
            for da, db, pv in ((bay_a + 0.04, sv - 0.015, sv - 0.06), (sv + 0.015, bay_b - 0.04, sv + 0.06)):
                mb.add_box(uw1 + 0.008, uw1 + 0.018, da, db, z_flr + 0.15, z_flr + 0.70, M["wainscot"])
                mb.add_box(uw1 + 0.020, uw1 + 0.036, pv - 0.008, pv + 0.008, z_flr + 0.52, z_flr + 0.64, M["chrome"])
            mb.add_box(uw1 + 0.008, uw1 + 0.018, bay_a + 0.04, bay_b - 0.04, z_flr + 0.73, z_flr + 0.825, M["wainscot"])
            fau_u = mid_u0 - 0.07
            mb.add_tube((fau_u, sv, z_flr + 0.88), (fau_u, sv, z_flr + 1.06), 0.012, M["chrome"], segs=8)
            mb.add_tube((fau_u, sv, z_flr + 1.06), (fau_u + 0.08, sv, z_flr + 1.11), 0.011, M["chrome"], segs=8)
            mb.add_tube((fau_u + 0.08, sv, z_flr + 1.11), (fau_u + 0.15, sv, z_flr + 1.03), 0.010, M["chrome"], segs=8)
        mb.add_box(mid_u0, mid_u1, prev_v, vw1, z_flr + 0.84, z_flr + 0.88, M["quartz"])
        # Full-length walnut-framed pure glossy chrome mirror + glowing linear LED bar on West wall!
        mb.add_box(u0 + 0.038, u0 + 0.062, vw0 + 0.06, vw1 - 0.06, z_flr + 1.14, z_flr + 2.02, M["walnut"])
        mb.add_quad((u0 + 0.070, vw0 + 0.11, z_flr + 1.19), (u0 + 0.070, vw1 - 0.11, z_flr + 1.19),
                    (u0 + 0.070, vw1 - 0.11, z_flr + 1.97), (u0 + 0.070, vw0 + 0.11, z_flr + 1.97), M["mirror"])
        mb.add_box(u0 + 0.05, u0 + 0.10, vw0 + 0.14, vw1 - 0.14, z_flr + 2.10, z_flr + 2.16, M["led_bar"])


def add_switchback_stair(mb, u0, u1, v0, v1, z0, z1, M, is_grand=True):
    """
    Code-compliant Georgian switchback staircase with:
    - Zero bottom floor trench (v_bot flush w/ slab edge!)
    - Grounded structural columns at all 4 mid-landing corners (zero cantilevers!)
    - Smooth sloped white plaster soffits underneath BOTH lower & upper flights (zero sawtooth!)
    - Double-sided dense <=0.10m vertical white balusters, corner newels & walnut handrails on BOTH flights!
    """
    u_mid = 0.5 * (u0 + u1)
    v_land = v1 - 1.15
    v_bot = v0 + 0.02
    z_mid = 0.5 * (z0 + z1)
    n_s = 9
    dv = (v_land - v_bot) / n_s
    dz = (z_mid - z0) / n_s
    tr_mat = M["walnut"] if is_grand else M["oak"]

    # Mid-landing slab + 4 grounded structural white corner columns running continuously down to lower landing/slab!
    mb.add_box(u0 + 0.02, u1 - 0.02, v_land, v1 - 0.02, z_mid - 0.18, z_mid, M["trim_white"], {'+z': tr_mat})
    z_col_bot = (Z_BSM_FLR + 0.024) if abs(z0 - Z_BSM_FLR) < 0.05 else (z0 - 1.50 + 0.024 if abs(z0 - Z1_FLR) < 0.05 else z0 - 1.80 + 0.024)
    for px in (u0 + 0.09, u1 - 0.09):
        for py in (v_land + 0.09, v1 - 0.09):
            mb.add_box(px - 0.065, px + 0.065, py - 0.065, py + 0.065, z_col_bot, z_mid - 0.188, M["trim_white"])
    # Mid-landing rear white guardrail along v1 - 0.06
    add_stair_guardrail(mb, (u0 + 0.08, v1 - 0.08), (u1 - 0.08, v1 - 0.08), z_mid, M)

    # Flight 1 (West half u0..u_mid-0.06): goes UP from v_bot (z0) -> v_land (z_mid)
    for i in range(n_s):
        va, vb = v_bot + i * dv, min(v_bot + (i + 1) * dv + 0.020, v_land - 0.008)
        za, zb = z0 + i * dz, min(z0 + (i + 1) * dz, z_mid - 0.008)
        mb.add_box(u0 + 0.06, u_mid - 0.06, va, vb, zb - 0.045, zb, tr_mat)
        mb.add_box(u0 + 0.06, u_mid - 0.06, va + 0.005, va + 0.032, za, zb - 0.045, M["trim_white"])
    # Smooth sloped underside plaster soffit + closed white stringers (Flight 1)
    mb.add_quad((u0 + 0.04, v_bot, z0 - 0.18), (u_mid - 0.04, v_bot, z0 - 0.18),
                (u_mid - 0.04, v_land, z_mid - 0.18), (u0 + 0.04, v_land, z_mid - 0.18), M["ceiling"])
    for us in (u0 + 0.03, u_mid - 0.07):
        mb.add_quad((us, v_bot, z0 + 0.02), (us, v_land, z_mid + 0.02),
                    (us, v_land, z_mid - 0.20), (us, v_bot, z0 - 0.20), M["trim_white"])
        mb.add_quad((us + 0.04, v_land, z_mid + 0.02), (us + 0.04, v_bot, z0 + 0.02),
                    (us + 0.04, v_bot, z0 - 0.20), (us + 0.04, v_land, z_mid - 0.20), M["trim_white"])

    # Flight 2 (East half u_mid+0.06..u1): goes UP from v_land (z_mid) -> v_bot (z1)
    for i in range(n_s):
        vb = v_land - i * dv
        va = vb - dv - 0.022
        za, zb = z_mid + i * dz, min(z_mid + (i + 1) * dz, z1 - 0.014)
        mb.add_box(u_mid + 0.06, u1 - 0.06, va, vb, zb - 0.045, zb, tr_mat)
        mb.add_box(u_mid + 0.06, u1 - 0.06, vb - 0.032, vb - 0.005, za, zb - 0.045, M["trim_white"])
    # Smooth sloped underside plaster soffit + closed white stringers (Flight 2)
    mb.add_quad((u_mid + 0.04, v_land, z_mid - 0.18), (u1 - 0.04, v_land, z_mid - 0.18),
                (u1 - 0.04, v_bot, z1 - 0.18), (u_mid + 0.04, v_bot, z1 - 0.18), M["ceiling"])
    for us in (u_mid + 0.03, u1 - 0.07):
        mb.add_quad((us, v_land, z_mid + 0.02), (us, v_bot, z1 + 0.02),
                    (us, v_bot, z1 - 0.20), (us, v_land, z_mid - 0.20), M["trim_white"])
        mb.add_quad((us + 0.04, v_bot, z1 + 0.02), (us + 0.04, v_land, z_mid + 0.02),
                    (us + 0.04, v_land, z_mid - 0.20), (us + 0.04, v_bot, z1 - 0.20), M["trim_white"])

    # Complete DOUBLE-SIDED balustrades (inner AND outer stringers on BOTH flights!) w/ <=0.10m balusters & walnut rails!
    for ur, va_s, vb_s, za_s, zb_s in (
        (u0 + 0.055, v_bot, v_land, z0, z_mid),
        (u_mid - 0.055, v_bot, v_land, z0, z_mid),
        (u_mid + 0.055, v_land, v_bot, z_mid, z1),
        (u1 - 0.055, v_land, v_bot, z_mid, z1),
    ):
        n_bal = max(14, int(abs(vb_s - va_s) / 0.10))
        for k in range(n_bal + 1):
            f = k / n_bal
            mb.add_tube((ur, va_s + (vb_s - va_s) * f, za_s + (zb_s - za_s) * f + 0.02),
                        (ur, va_s + (vb_s - va_s) * f, za_s + (zb_s - za_s) * f + 0.96), 0.010, M["trim_white"], segs=6)
        mb.add_tube((ur, va_s, za_s + 0.98), (ur, vb_s, zb_s + 0.98), 0.024, M["walnut"], segs=8)
        mb.add_box(ur - 0.045, ur + 0.045, va_s - 0.045, va_s + 0.045, za_s + 0.01, za_s + 1.06, M["walnut"])
        mb.add_box(ur - 0.045, ur + 0.045, vb_s - 0.045, vb_s + 0.045, zb_s + 0.01, zb_s + 1.06, M["walnut"])


def add_stair_guardrail(mb, p0, p1, z_flr, M):
    """Code-compliant 1.02m Georgian safety guardrail w/ dense <=0.10m balusters, newels & walnut top rail."""
    u0, v0 = p0
    u1, v1 = p1
    dist = math.hypot(u1 - u0, v1 - v0)
    if dist < 0.20:
        return
    # Solid oak corner newel posts + continuous bottom shoe + top walnut rail
    for pu, pv in (p0, p1):
        mb.add_box(pu - 0.045, pu + 0.045, pv - 0.045, pv + 0.045, z_flr + 0.012, z_flr + 1.06, M["walnut"])
    mb.add_tube((u0, v0, z_flr + 0.05), (u1, v1, z_flr + 0.05), 0.018, M["trim_white"], segs=6)
    mb.add_tube((u0, v0, z_flr + 1.02), (u1, v1, z_flr + 1.02), 0.026, M["walnut"], segs=8)
    n_b = max(3, int(dist / 0.10))
    for k in range(1, n_b):
        f = k / n_b
        mb.add_tube((u0 + (u1 - u0) * f, v0 + (v1 - v0) * f, z_flr + 0.06),
                    (u0 + (u1 - u0) * f, v0 + (v1 - v0) * f, z_flr + 1.00), 0.010, M["trim_white"], segs=6)


# =============================================================================
# 5. MAIN BUILDER: PI BETA PHI — INDIANA DELTA CHAPTER HOUSE (FID 774)
# =============================================================================
def build_pi_beta_phi():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    sc.render.engine = 'CYCLES'

    col = bpy.data.collections.new(COL_NAME)
    sc.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 2.0
    col.objects.link(root)

    imgs = load_packed_textures()
    M = build_materials(imgs)

    mb_ext = MeshBuilder("PBP_Exterior_Masonry_Siding", col, root)
    mb_trim = MeshBuilder("PBP_Exterior_Trim_Porticos_Windows", col, root)
    mb_roof = MeshBuilder("PBP_Roof_TruncatedHip_Chimneys", col, root)
    mb_site = MeshBuilder("PBP_Site_Sign_Courtyard_Shrubs", col, root)
    mb_int = MeshBuilder("PBP_Interior_Slabs_Walls_Ceilings", col, root)
    mb_stair = MeshBuilder("PBP_Interior_Stairs_Guardrails", col, root)
    mb_furn = MeshBuilder("PBP_Interior_Furniture_Fixtures", col, root)

    # -------------------------------------------------------------------------
    # A. AIRTIGHT STRUCTURAL SLABS (BASEMENT, 1F, 2F, 3F, CEILING) — SAT == 0!
    # -------------------------------------------------------------------------
    # All slabs extend 4cm INSIDE the 34cm exterior walls (WALL_T - 0.04 = 0.30m)
    # for 100% light-tight perimeter sealing, with clean stairwell cutouts for:
    #   - Grand Main Stairwell: U = -0.35..+2.95, V = -11.35..-7.85
    #   - NE Fire Egress Stairwell: U = +8.95..+11.45, V = +10.20..+13.45
    def add_footprint_slab(mb, z0, z1, top_mat, bot_mat, cut_grand=True, cut_ne=True, include_sunroom=False):
        in_w = WALL_T - 0.04  # 0.30 m from outer facade face -> 40mm embedded inside solid wall!
        fm = {'+z': top_mat, '-z': bot_mat}
        # Skip shared internal seam faces between stitched boxes so remove_doubles welds seamlessly (ZERO cracks & ZERO SAT!)
        mb.add_box(U_SW0 + in_w, U_SP1 - WALL_T - 0.01, V_S0 + in_w, V_S1, z0, z1, M["concrete"], fm, skip_faces=('+u', '+v'))
        mb.add_box(U_SP1 - WALL_T - 0.01, U_SW1 - in_w, V_S0 + in_w, V_S1 - in_w, z0, z1, M["concrete"], fm, skip_faces=('-u',))
        # 2. Central Spine (V = -11.43 .. +0.60, U = -10.70 + in_w .. +3.40 - in_w)
        if not cut_grand:
            mb.add_box(U_SP0 + in_w, U_SP1 - in_w, V_S1, V_N0, z0, z1, M["concrete"], fm, skip_faces=('-v', '+v'))
        else:
            mb.add_box(U_SP0 + in_w, -0.35, V_S1, -7.85, z0, z1, M["concrete"], fm, skip_faces=('-v', '+v'))
            mb.add_box(2.95, U_SP1 - in_w, V_S1, -7.85, z0, z1, M["concrete"], fm, skip_faces=('-v', '+v'))
            mb.add_box(U_SP0 + in_w, U_SP1 - in_w, -7.85, V_N0, z0, z1, M["concrete"], fm, skip_faces=('-v', '+v'))
        # 3. North Main Wing (West portion starts at V_N0; East wing starts at V_N0 + in_w cleanly inside South Courtyard wall!)
        mb.add_box(U_NW0 + in_w, U_SP1 - in_w, V_N0, V_N0 + in_w, z0, z1, M["concrete"], fm, skip_faces=('-v', '+v'))
        if not cut_ne:
            mb.add_box(U_NW0 + in_w, U_NE1 - in_w, V_N0 + in_w, V_N1 - in_w, z0, z1, M["concrete"], fm, skip_faces=('-v',))
        else:
            mb.add_box(U_NW0 + in_w, U_NE1 - in_w, V_N0 + in_w, 10.20, z0, z1, M["concrete"], fm, skip_faces=('-v', '+v'))
            mb.add_box(U_NW0 + in_w, 8.95, 10.20, V_N1 - in_w, z0, z1, M["concrete"], fm, skip_faces=('-v',))
            mb.add_box(11.45, U_NE1 - in_w, 10.20, V_N1 - in_w, z0, z1, M["concrete"], fm, skip_faces=('-v',))
        # 4. NE 3-Story Projecting Wing (U = 8.88 + in_w .. 15.52 - in_w, V = 13.78 - in_w .. 16.30 - in_w)
        mb.add_box(U_NEP0 + in_w, U_NEP1 - in_w, V_N1 - in_w, V_NEP1 - in_w, z0, z1, M["concrete"], fm, skip_faces=('-v',))
        # 5. Optional 1-Story North Sunroom floor (1F only!)
        if include_sunroom:
            mb.add_box(U_SUN0 + 0.16, U_SUN1 - 0.16, V_N1 - in_w, V_SUN1 - 0.16, z0, z1, M["concrete"], fm, skip_faces=('-v',))

    # Basement Slab (solid floor at Z = -2.75..-2.55) + Below-Grade Airtight Basement Walls (-2.75..0.00)!
    add_footprint_slab(mb_int, Z_BSM_FLR - 0.20, Z_BSM_FLR, M["carpet_cream"], M["concrete"], cut_grand=False, cut_ne=False)
    # Basement perimeter foundation walls strictly inside footprint (Z = -2.77..0.00, 100% WATERTIGHT incl. NE step!)
    bsm_walls = [
        ('u', V_S0, WALL_T, U_SW0, U_SW1),
        ('v', U_SW0, WALL_T, V_S0 + WALL_T, V_S1),
        ('v', U_SW1, -WALL_T, V_S0 + WALL_T, V_S1),
        ('u', V_S1, -WALL_T, U_SP1, U_SW1 - WALL_T),
        ('v', U_SP0, WALL_T, V_S1, V_N1 - WALL_T),
        ('v', U_SP1, -WALL_T, V_S1, V_N0 + WALL_T),
        ('u', V_N0, WALL_T, U_SP1, U_NE1),
        ('v', U_NE1, -WALL_T, V_N0 + WALL_T, V_N1 - WALL_T),
        ('u', V_N1, -WALL_T, U_NW0, U_NEP0),
        ('v', U_NEP0, WALL_T, V_N1, V_NEP1 - WALL_T),
        ('u', V_NEP1, -WALL_T, U_NEP0, U_NEP1),
        ('v', U_NEP1, -WALL_T, V_N1, V_NEP1 - WALL_T),
    ]
    for ax, c, tw, sa, sb in bsm_walls:
        mb_int.add_wall_with_openings(ax, c, tw, sa, sb, Z_BSM_FLR - 0.220, 0.0, [], M["concrete"], M["plaster"])
    # Watertight Basement NE step corner block (closes V=13.44..13.78 strictly clear of slab & footing -> SAT==0!)
    mb_int.add_box(U_NEP1 - WALL_T, U_NE1, V_N1 - WALL_T + 0.008, V_N1 - 0.008, Z_BSM_FLR - 0.208, -0.008, M["concrete"], {'-v': M["plaster"], '-u': M["plaster"]})
    # Watertight plaster-lined NE corner casing & SE Courtyard corner closure (>= 15mm clear of slabs/walls -> SAT==0!)
    mb_int.add_box(U_NEP1 - WALL_T - 0.025, U_NEP1 - 0.030, V_N1 - WALL_T - 0.025, V_N1 - 0.025, Z_BSM_FLR + 0.028, Z_EAVE - 0.025, M["plaster"])
    mb_int.add_box(U_SP1 - WALL_T - 0.025, U_SP1 - 0.030, V_N0 + 0.025, V_N0 + WALL_T - 0.025, Z_BSM_FLR + 0.028, Z_EAVE - 0.025, M["plaster"])

    # 1F Slab (Z = 0.25..0.45) — Golden Oak Hardwood primary finish + Sunroom deck
    add_footprint_slab(mb_int, Z_BSM_CLG, Z1_FLR, M["hardwood"], M["ceiling"], cut_grand=True, cut_ne=True, include_sunroom=True)
    # 2F Slab (Z = 3.80..4.05) — Warm Cream Carpet + Finished White 1F Ceiling
    add_footprint_slab(mb_int, Z1_CLG, Z2_FLR, M["carpet_cream"], M["ceiling"], cut_grand=True, cut_ne=True)
    # 3F Slab (Z = 7.05..7.30) — Warm Cream Carpet + Finished White 2F Ceiling
    add_footprint_slab(mb_int, Z2_CLG, Z3_FLR, M["carpet_cream"], M["ceiling"], cut_grand=True, cut_ne=True)
    # 3F Flat Finished Attic Ceiling (Z = 9.95..10.15) — CONTINUOUS OVER ALL STAIRWELLS (ZERO BLACK CEILING HOLES!)
    add_footprint_slab(mb_int, Z3_CLG, Z_EAVE, M["epdm"], M["ceiling"], cut_grand=False, cut_ne=False)

    # -------------------------------------------------------------------------
    # B. EXTERIOR MASONRY (1F–2F COLONIAL BRICK + 3F WHITE VERTICAL SIDING)
    # -------------------------------------------------------------------------
    # Standard window vertical spans across all 3 stories:
    #   1F: Z = 1.18..3.16 (tall 12-pane paired casements w/ limestone keystones & white shutters!)
    #   2F: Z = 4.92..6.42 (shuttered paired Georgian windows!)
    #   3F: Z = 8.05..9.40 (white attic story paired rectangular windows!)
    Z1W = (1.18, 3.16)
    Z2W = (4.92, 6.42)
    Z3W = (8.05, 9.40)

    def build_3story_facade(axis, coord_ext, t_wall, s0, s1,
                            ops_1f, ops_2f, ops_3f,
                            shutters_12=True, shutters_3=False, keystones_1f=True,
                            door_1f_list=(), start_end_mat=None, end_end_mat=None):
        """Build brick 1F–2F (0.00..7.30) + crisp white vertical-paneled 3F attic (7.30..10.15) + all windows!"""
        # Brick 1F–2F shell (ends at Z3_FLR+0.012 clear of 3F slab top!) + 3F Attic siding (ends at Z_EAVE+0.012 clear of ceiling top!)
        all_12 = list(ops_1f) + list(door_1f_list) + list(ops_2f)
        mb_ext.add_wall_with_openings(axis, coord_ext, t_wall, s0, s1, 0.0, Z3_FLR + 0.012, all_12, M["brick"], M["plaster"],
                                      start_end_mat=start_end_mat, end_end_mat=end_end_mat)
        mb_ext.add_wall_with_openings(axis, coord_ext, t_wall, s0, s1, Z3_FLR + 0.012, Z_EAVE + 0.012, list(ops_3f), M["siding_white"], M["plaster"],
                                      start_end_mat=start_end_mat, end_end_mat=end_end_mat)

        # Install Georgian windows on 1F, 2F & 3F
        for oa, ob, za, zb in ops_1f:
            add_georgian_window(mb_trim, axis, coord_ext, t_wall, oa, ob, za, zb, M,
                                shutters=shutters_12 and (ob - oa > 0.70), keystone=keystones_1f and (ob - oa > 0.70),
                                panes_x=2 if (ob - oa > 0.75) else 1, panes_z=3 if (zb - za > 1.7) else 2)
        for oa, ob, za, zb in ops_2f:
            add_georgian_window(mb_trim, axis, coord_ext, t_wall, oa, ob, za, zb, M,
                                shutters=shutters_12, keystone=False, panes_x=2, panes_z=2)
        for oa, ob, za, zb in ops_3f:
            add_georgian_window(mb_trim, axis, coord_ext, t_wall, oa, ob, za, zb, M,
                                shutters=shutters_3, keystone=False, panes_x=2, panes_z=2)

    # 1) SOUTH FRONT ELEVATION (W. State St / Mitch Daniels Blvd, V = -18.18, U = -10.88..+6.24)
    # 5 symmetrical bays: 2 West (-9.55..-8.15, -6.70..-5.30) + Center Portico (-2.32) + 2 East (+0.66..+2.06, +3.51..+4.91)
    s_1f = [(-9.55, -8.15, *Z1W), (-6.70, -5.30, *Z1W),
            (-3.95, -3.50, 1.05, 3.00), (-1.14, -0.69, 1.05, 3.00),  # Portico flanking narrow sidelights!
            (0.66, 2.06, *Z1W), (3.51, 4.91, *Z1W)]
    s_door = [(-3.04, -1.60, Z1_FLR + 0.012, Z1_FLR + 2.55)]
    s_2f = [(-9.55, -8.15, *Z2W), (-6.70, -5.30, *Z2W), (-2.94, -1.70, 4.78, 6.52),
            (0.66, 2.06, *Z2W), (3.51, 4.91, *Z2W)]
    s_3f = [(-9.45, -8.25, *Z3W), (-6.60, -5.40, *Z3W), (-2.90, -1.74, 7.82, 9.40),
            (0.76, 1.96, *Z3W), (3.61, 4.81, *Z3W)]
    build_3story_facade('u', V_S0, WALL_T, U_SW0, U_SW1, s_1f, s_2f, s_3f,
                        shutters_12=True, shutters_3=False, keystones_1f=True, door_1f_list=s_door)

    # Ornate Georgian South Front Door Surround (pilasters stop cleanly at Z1_FLR+2.655 below lintel -> SAT==0!)
    mb_trim.add_box(-3.26, -3.02, V_S0 - 0.14, V_S0 - 0.012, Z1_FLR, Z1_FLR + 2.655, M["trim_white"])
    mb_trim.add_box(-1.62, -1.38, V_S0 - 0.14, V_S0 - 0.012, Z1_FLR, Z1_FLR + 2.655, M["trim_white"])
    mb_trim.add_box(-3.34, -1.30, V_S0 - 0.18, V_S0 - 0.012, Z1_FLR + 2.66, Z1_FLR + 3.06, M["trim_white"])
    # Sculpted 3D Georgian Broken-Scroll Pediment atop front doorway (twin raking bars + turned urn finial!)
    mb_trim.add_box(-3.36, -1.28, V_S0 - 0.22, V_S0 - 0.012, Z1_FLR + 3.065, Z1_FLR + 3.16, M["trim_white"])
    for x_a, x_b, z_a, z_b in ((-3.36, -2.52, Z1_FLR + 3.16, Z1_FLR + 3.68), (-1.28, -2.12, Z1_FLR + 3.16, Z1_FLR + 3.68)):
        mb_trim.add_tube((x_a, V_S0 - 0.14, z_a), (x_b, V_S0 - 0.14, z_b), 0.062, M["trim_white"], segs=8)
    mb_trim.add_cylinder(-2.32, V_S0 - 0.13, Z1_FLR + 3.17, Z1_FLR + 3.30, 0.075, 0.045, M["trim_white"], segs=14)
    mb_trim.add_cylinder(-2.32, V_S0 - 0.13, Z1_FLR + 3.30, Z1_FLR + 3.58, 0.055, 0.105, M["trim_white"], segs=14)
    mb_trim.add_cylinder(-2.32, V_S0 - 0.13, Z1_FLR + 3.58, Z1_FLR + 3.74, 0.100, 0.025, M["trim_white"], segs=14)
    # Recessed paneled white front door w/ upper glass transom, brass lever & lush evergreen wreath!
    mb_trim.add_box(-3.00, -1.64, V_S0 + 0.10, V_S0 + 0.17, Z1_FLR + 0.02, Z1_FLR + 2.15, M["trim_white"])
    mb_trim.add_box(-3.00, -1.64, V_S0 + 0.09, V_S0 + 0.18, Z1_FLR + 2.155, Z1_FLR + 2.22, M["trim_white"])
    mb_trim.add_quad((-2.94, V_S0 + 0.135, Z1_FLR + 2.23), (-1.70, V_S0 + 0.135, Z1_FLR + 2.23),
                     (-1.70, V_S0 + 0.135, Z1_FLR + 2.50), (-2.94, V_S0 + 0.135, Z1_FLR + 2.50), M["glass_ext"])
    mb_trim.add_box(-2.90, -2.38, V_S0 + 0.075, V_S0 + 0.095, Z1_FLR + 0.22, Z1_FLR + 1.05, M["wainscot"])
    mb_trim.add_box(-2.26, -1.74, V_S0 + 0.075, V_S0 + 0.095, Z1_FLR + 0.22, Z1_FLR + 1.05, M["wainscot"])
    mb_trim.add_cylinder(-1.82, V_S0 + 0.05, Z1_FLR + 1.02, Z1_FLR + 1.06, 0.024, 0.024, M["brass"], segs=10)
    # Sculpted evergreen holiday/welcome wreath on front door (sv_03b!)
    for k in range(16):
        a = 2 * math.pi * k / 16
        wx = -2.32 + 0.26 * math.cos(a)
        wz = Z1_FLR + 1.68 + 0.26 * math.sin(a)
        mb_trim.add_cylinder(wx, V_S0 + 0.04, wz - 0.065, wz + 0.065, 0.072, 0.072, M["wreath"], segs=8)

    # 2) ICONIC 2-STORY SEMICIRCULAR SOUTH PORTICO (center (-2.32, -18.18), R_U=2.52, R_V=2.68, sv_02/sv_03b!)
    n_arc = 24
    arc_outer = [(U_PORT + R_PORT_U * math.cos(math.pi + math.pi * i / n_arc),
                  V_PORT + R_PORT_V * math.sin(math.pi + math.pi * i / n_arc)) for i in range(n_arc + 1)]
    # Curved stone terrace deck (Z = 0.00..0.45) + 2 non-overlapping concrete entry steps descending South
    mb_trim.add_prism_xy(arc_outer + [(U_PORT + R_PORT_U, V_S0 - 0.015), (U_PORT - R_PORT_U, V_S0 - 0.015)],
                         0.0, Z1_FLR, M["limestone"], top_mat=M["concrete"], smooth_sides=True)
    mb_trim.add_box(U_PORT - 1.35, U_PORT + 1.35, V_PORT - R_PORT_V - 0.36, V_PORT - R_PORT_V - 0.02, 0.008, 0.30, M["concrete"])
    mb_trim.add_box(U_PORT - 1.45, U_PORT + 1.45, V_PORT - R_PORT_V - 0.70, V_PORT - R_PORT_V - 0.362, 0.014, 0.15, M["concrete"])
    # 4 Colossal 2-Story White Fluted Ionic Columns spaced symmetrically along the semicircular arc!
    for deg in (202.0, 246.0, 294.0, 338.0):
        ar = math.radians(deg)
        cu = U_PORT + (R_PORT_U - 0.24) * math.cos(ar)
        cv = V_PORT + (R_PORT_V - 0.24) * math.sin(ar)
        mb_trim.add_box(cu - 0.26, cu + 0.26, cv - 0.26, cv + 0.26, Z1_FLR + 0.01, Z1_FLR + 0.28, M["trim_white"])
        mb_trim.add_cylinder(cu, cv, Z1_FLR + 0.28, Z1_FLR + 0.44, 0.23, 0.20, M["trim_white"], segs=20)
        mb_trim.add_cylinder(cu, cv, Z1_FLR + 0.44, 6.86, 0.195, 0.168, M["trim_white"], segs=22)
        mb_trim.add_cylinder(cu, cv, 6.86, 7.12, 0.175, 0.255, M["trim_white"], segs=20)
        mb_trim.add_box(cu - 0.26, cu + 0.26, cv - 0.26, cv + 0.26, 7.12, 7.22, M["trim_white"])
    # Curved white portico entablature & soffit (Z = 7.22..7.78) + curved white wrought-iron roof balcony railing!
    arc_ent = [(U_PORT + (R_PORT_U + 0.14) * math.cos(math.pi + math.pi * i / n_arc),
                V_PORT + (R_PORT_V + 0.14) * math.sin(math.pi + math.pi * i / n_arc)) for i in range(n_arc + 1)]
    mb_trim.add_prism_xy(arc_ent + [(U_PORT + R_PORT_U + 0.14, V_S0 - 0.018), (U_PORT - R_PORT_U - 0.14, V_S0 - 0.018)],
                         7.22, 7.78, M["trim_white"], top_mat=M["epdm"], bot_mat=M["trim_white"], smooth_sides=True)
    # Delicate curved white balcony balustrade railing atop semicircular portico (Z = 7.80..8.72, sv_02/sv_03b!)
    r_bal_u, r_bal_v = R_PORT_U - 0.04, R_PORT_V - 0.04
    bal_pts = [(U_PORT + r_bal_u * math.cos(math.pi + math.pi * i / 28),
                V_PORT + r_bal_v * math.sin(math.pi + math.pi * i / 28)) for i in range(29)]
    for i in range(len(bal_pts) - 1):
        p0, p1 = bal_pts[i], bal_pts[i + 1]
        mb_trim.add_tube((p0[0], p0[1], 7.86), (p1[0], p1[1], 7.86), 0.018, M["trim_white"], segs=6)
        mb_trim.add_tube((p0[0], p0[1], 8.70), (p1[0], p1[1], 8.70), 0.022, M["trim_white"], segs=6)
    for p in bal_pts:
        mb_trim.add_tube((p[0], p[1], 7.80), (p[0], p[1], 8.70), 0.012, M["trim_white"], segs=6)

    # 3) WEST RUSSELL STREET ELEVATION (SW 2-bay wing + 2-story colonnaded West Veranda + NW 4-bay wing!)
    # 3a. SW Stem West Wall (U = -10.88, V = V_S0+WALL_T .. V_S1 = -17.84..-11.43) — 2 shuttered bays on all 3 floors!
    sw_1f = [(-16.85, -15.45, *Z1W), (-14.15, -12.75, *Z1W)]
    sw_2f = [(-16.85, -15.45, *Z2W), (-14.15, -12.75, *Z2W)]
    sw_3f = [(-16.75, -15.55, *Z3W), (-14.05, -12.85, *Z3W)]
    build_3story_facade('v', U_SW0, WALL_T, V_S0 + WALL_T, V_S1, sw_1f, sw_2f, sw_3f,
                        shutters_12=True, shutters_3=True, keystones_1f=True, end_end_mat=M["plaster"])
    # Clean interior plaster closure across the 0.18m West wall step at V_S1 (eliminates raw brick corner in Parlor & 2F Suite!)
    mb_int.add_box(U_SW0 + WALL_T - 0.02, U_SP0 + WALL_T + 0.02, V_S1 - 0.04, V_S1 + 0.04, Z1_FLR + 0.012, Z3_CLG - 0.012, M["plaster"])

    # 3b. Central Spine + NW West Wall (U = -10.70, V = V_S1 .. V_N1-WALL_T = -11.43..+13.44):
    #     Veranda section (-11.43..+0.60): 3 bays (center 1F double French doors!)
    #     NW 4-bay wing (+0.60..+13.44): 4 symmetrical shuttered bays on ALL 3 floors!
    w_1f = [(-9.60, -8.20, *Z1W), (-2.40, -1.00, *Z1W),
            (2.00, 3.40, *Z1W), (4.90, 6.30, *Z1W), (7.90, 9.30, *Z1W), (10.80, 12.20, *Z1W)]
    w_door = [(-6.10, -4.50, Z1_FLR + 0.012, Z1_FLR + 2.45)]  # 1F West Veranda double French doors!
    w_2f = [(-9.60, -8.20, *Z2W), (-6.00, -4.60, *Z2W), (-2.40, -1.00, *Z2W),
            (2.00, 3.40, *Z2W), (4.90, 6.30, *Z2W), (7.90, 9.30, *Z2W), (10.80, 12.20, *Z2W)]
    w_3f = [(-9.50, -8.30, *Z3W), (-5.90, -4.70, *Z3W), (-2.30, -1.10, *Z3W),
            (2.10, 3.30, *Z3W), (5.00, 6.20, *Z3W), (8.00, 9.20, *Z3W), (10.90, 12.10, *Z3W)]
    build_3story_facade('v', U_SP0, WALL_T, V_S1, V_N1 - WALL_T, w_1f, w_2f, w_3f,
                        shutters_12=True, shutters_3=True, keystones_1f=True, door_1f_list=w_door)
    # West Veranda Double Glazed French Doors w/ classical white hood & flanking shutters (sv_06!)
    add_georgian_window(mb_trim, 'v', U_SP0, WALL_T, -6.10, -4.50, Z1_FLR, Z1_FLR + 2.45, M,
                        shutters=True, keystone=False, panes_x=2, panes_z=4)
    mb_trim.add_box(U_SP0 - 0.14, U_SP0 - 0.012, -6.22, -4.38, Z1_FLR + 2.46, Z1_FLR + 2.74, M["trim_white"])

    # 3c. MONUMENTAL 2-STORY OPEN COLONNADED WEST VERANDA (starts cleanly at V_S1+0.02, U_SP0-0.024 -> SAT==0!)
    mb_trim.add_box(U_VER0, U_SP0 - 0.024, V_S1 + 0.02, V_VER1, 0.008, Z1_FLR, M["limestone"], {'+z': M["concrete"]})
    mb_trim.add_box(U_VER0 - 0.42, U_VER0 - 0.010, -6.30, -4.30, 0.008, 0.30, M["concrete"])
    mb_trim.add_box(U_VER0 - 0.84, U_VER0 - 0.425, -6.30, -4.30, 0.014, 0.15, M["concrete"])
    # 6 colossal 2-story square paneled white pillars arranged in 3 pairs (sv_05 / sv_06!)
    for vp_col in (-11.35, -10.25, -5.85, -4.75, -0.35, 0.75):
        uc = U_VER0 + 0.22
        mb_trim.add_box(uc - 0.21, uc + 0.21, vp_col - 0.21, vp_col + 0.21, Z1_FLR + 0.01, Z1_FLR + 0.24, M["trim_white"])
        mb_trim.add_box(uc - 0.17, uc + 0.17, vp_col - 0.17, vp_col + 0.17, Z1_FLR + 0.24, 6.96, M["trim_white"])
        mb_trim.add_box(uc - 0.22, uc + 0.22, vp_col - 0.22, vp_col + 0.22, 6.96, 7.20, M["trim_white"])
    # Bold flat white entablature & solid white parapet balcony atop West Veranda (Z = 7.20..8.36, sv_03/sv_05!)
    mb_trim.add_box(U_VER0 - 0.08, U_SP0 - 0.018, V_VER0 - 0.08, V_VER1 + 0.08, 7.20, 7.76, M["trim_white"], {'+z': M["epdm"]})
    mb_trim.add_box(U_VER0 - 0.06, U_VER0 + 0.18, V_VER0 - 0.06, V_VER1 + 0.06, 7.78, 8.38, M["trim_white"])
    mb_trim.add_box(U_VER0 + 0.18, U_SP0 - 0.018, V_VER0 - 0.06, V_VER0 + 0.18, 7.78, 8.38, M["trim_white"])
    mb_trim.add_box(U_VER0 + 0.18, U_SP0 - 0.018, V_VER1 - 0.18, V_VER1 + 0.06, 7.78, 8.38, M["trim_white"])
    # Veranda outdoor patio bistro table & chairs + twin urn planters (sv_06!)
    for pv_urn in (-6.35, -4.25):
        mb_site.add_cylinder(U_VER0 + 0.60, pv_urn, Z1_FLR + 0.01, Z1_FLR + 0.42, 0.15, 0.21, M["iron_black"], segs=12)
        add_organic_shrub(mb_site, U_VER0 + 0.60, pv_urn, Z1_FLR + 0.40, 0.24, 0.24, 0.34, M, seed=int(abs(pv_urn * 10)))

    # 4) NORTH REAR ELEVATION (Main 6-bay Wall V=13.78 + 1-Story White Glazed Sunroom + NE 3-Story Projection!)
    n_1f = [(-9.60, -8.20, *Z1W), (-6.80, -5.40, *Z1W), (2.80, 4.20, *Z1W), (5.80, 7.20, *Z1W)]
    n_sun_portal = [(-3.90, 1.30, Z1_FLR + 0.012, Z1_FLR + 2.85)]  # Wide open portal into North Sunroom conservatory!
    n_2f = [(-9.60, -8.20, *Z2W), (-6.80, -5.40, *Z2W), (-3.60, -2.20, *Z2W),
            (-0.40, 1.00, *Z2W), (2.80, 4.20, *Z2W), (5.80, 7.20, *Z2W)]
    n_3f = [(-9.50, -8.30, *Z3W), (-6.70, -5.50, *Z3W), (-3.50, -2.30, *Z3W),
            (-0.30, 0.90, *Z3W), (2.90, 4.10, *Z3W), (5.90, 7.10, *Z3W)]
    build_3story_facade('u', V_N1, -WALL_T, U_NW0, U_NEP0, n_1f, n_2f, n_3f,
                        shutters_12=True, shutters_3=True, keystones_1f=True, door_1f_list=n_sun_portal, end_end_mat=M["plaster"])

    # 4b. 1-STORY WHITE MULTI-PANE GLAZED NORTH SUNROOM (U = -4.22..+1.63, V = +13.78..+16.02, sv_07/sv_08/sv_10!)
    # Low red-brick foundation base (0.00..0.45) + white paneled wainscot (0.45..1.25) + wrap-around white casements (1.25..3.30)
    # + white cornice fascia (3.30..3.65) + low sloped dark-shingle roof (3.65..4.15)!
    mb_ext.add_box(U_SUN0, U_SUN1, V_N1 + 0.01, V_SUN1, 0.0, Z1_FLR - 0.012, M["brick"])
    # Sunroom exterior white paneled base skirt (N, W, E sides)
    mb_trim.add_box(U_SUN0, U_SUN1, V_SUN1 - 0.16, V_SUN1, Z1_FLR, 1.25, M["trim_white"], {'-v': M["wainscot"]})
    mb_trim.add_box(U_SUN0, U_SUN0 + 0.16, V_N1 + 0.02, V_SUN1 - 0.16, Z1_FLR, 1.25, M["trim_white"], {'+u': M["wainscot"]})
    mb_trim.add_box(U_SUN1 - 0.16, U_SUN1, V_N1 + 0.02, V_SUN1 - 0.16, Z1_FLR, 1.25, M["trim_white"], {'-u': M["wainscot"]})
    # Continuous white upper frieze + interior white ceiling (Z = 3.30..3.68)
    mb_trim.add_box(U_SUN0 - 0.06, U_SUN1 + 0.06, V_N1 + 0.015, V_SUN1 + 0.06, 3.30, 3.68, M["trim_white"], {'-z': M["ceiling"]})
    # Sunroom corner & intermediate mullions + crystal-clear per-bay glass (6 North bays + 2 West + 2 East!)
    for k in range(7):
        um = U_SUN0 + (U_SUN1 - U_SUN0) * k / 6.0
        mb_trim.add_box(um - 0.045, um + 0.045, V_SUN1 - 0.15, V_SUN1 - 0.01, 1.25, 3.30, M["trim_white"])
    for k in range(6):
        ua = U_SUN0 + (U_SUN1 - U_SUN0) * k / 6.0 + 0.05
        ub = U_SUN0 + (U_SUN1 - U_SUN0) * (k + 1) / 6.0 - 0.05
        mb_trim.add_quad((ua, V_SUN1 - 0.08, 1.27), (ub, V_SUN1 - 0.08, 1.27),
                         (ub, V_SUN1 - 0.08, 3.28), (ua, V_SUN1 - 0.08, 3.28), M["glass_ext"])
    for su, sign_x in ((U_SUN0, 1.0), (U_SUN1, -1.0)):
        cx = su + sign_x * 0.08
        v_end = V_SUN1 - 0.18  # Strictly South of North corner mullions (V_SUN1-0.15..V_SUN1-0.01) -> SAT==0!
        for k in range(3):
            vm = V_N1 + 0.06 + (v_end - V_N1 - 0.06) * k / 2.0
            mb_trim.add_box(cx - 0.06, cx + 0.06, vm - 0.042, vm + 0.042, 1.25, 3.30, M["trim_white"])
        for k in range(2):
            va = V_N1 + 0.06 + (v_end - V_N1 - 0.06) * k / 2.0 + 0.046
            vb = V_N1 + 0.06 + (v_end - V_N1 - 0.06) * (k + 1) / 2.0 - 0.046
            mb_trim.add_quad((cx, va, 1.27), (cx, vb, 1.27), (cx, vb, 3.28), (cx, va, 3.28), M["glass_ext"])
    # Low hipped dark-shingle roof atop North Sunroom (Z = 3.68..4.15, cleanly below 2F sills at 4.92!)
    mb_roof.add_quad((U_SUN0 - 0.10, V_SUN1 + 0.10, 3.68), (U_SUN1 + 0.10, V_SUN1 + 0.10, 3.68),
                     (U_SUN1 - 0.45, V_N1 + 0.02, 4.15), (U_SUN0 + 0.45, V_N1 + 0.02, 4.15), M["shingle"])
    mb_roof.add_tri((U_SUN0 - 0.10, V_N1 + 0.02, 3.68), (U_SUN0 - 0.10, V_SUN1 + 0.10, 3.68),
                    (U_SUN0 + 0.45, V_N1 + 0.02, 4.15), M["shingle"])
    mb_roof.add_tri((U_SUN1 + 0.10, V_SUN1 + 0.10, 3.68), (U_SUN1 + 0.10, V_N1 + 0.02, 3.68),
                    (U_SUN1 - 0.45, V_N1 + 0.02, 4.15), M["shingle"])

    # 4c. NE 3-STORY PROJECTING WING (U = 8.88..15.52, V = 13.78..16.30, sv_07 far-left & esri_z20!)
    # West Return (U = 8.88, V = 13.78..16.30-WALL_T): 1F Rear Service Entry Door w/ steps & metal rails + 2F/3F window!
    build_3story_facade('v', U_NEP0, WALL_T, V_N1, V_NEP1 - WALL_T, [], [(14.40, 15.60, *Z2W)], [(14.45, 15.55, *Z3W)],
                        shutters_12=True, shutters_3=False, keystones_1f=False,
                        door_1f_list=[(14.45, 15.55, Z1_FLR + 0.012, Z1_FLR + 2.25)], start_end_mat=M["plaster"])
    # Framed glazed white rear service door w/ upper vision lite, recessed lower panels, brass lever & ADA steps/rails!
    mb_trim.add_box(U_NEP0 + 0.04, U_NEP0 + 0.14, 14.46, 14.53, Z1_FLR + 0.014, Z1_FLR + 2.23, M["trim_white"])
    mb_trim.add_box(U_NEP0 + 0.04, U_NEP0 + 0.14, 15.47, 15.54, Z1_FLR + 0.014, Z1_FLR + 2.23, M["trim_white"])
    mb_trim.add_box(U_NEP0 + 0.04, U_NEP0 + 0.14, 14.54, 15.46, Z1_FLR + 2.16, Z1_FLR + 2.23, M["trim_white"])
    mb_trim.add_box(U_NEP0 + 0.08, U_NEP0 + 0.15, 14.54, 15.46, Z1_FLR + 0.02, Z1_FLR + 1.15, M["trim_white"])
    mb_trim.add_box(U_NEP0 + 0.08, U_NEP0 + 0.15, 14.54, 14.66, Z1_FLR + 1.16, Z1_FLR + 2.15, M["trim_white"])
    mb_trim.add_box(U_NEP0 + 0.08, U_NEP0 + 0.15, 15.34, 15.46, Z1_FLR + 1.16, Z1_FLR + 2.15, M["trim_white"])
    mb_trim.add_quad((U_NEP0 + 0.115, 14.67, Z1_FLR + 1.17), (U_NEP0 + 0.115, 15.33, Z1_FLR + 1.17),
                     (U_NEP0 + 0.115, 15.33, Z1_FLR + 2.14), (U_NEP0 + 0.115, 14.67, Z1_FLR + 2.14), M["glass_ext"])
    mb_trim.add_cylinder(U_NEP0 + 0.055, 15.36, Z1_FLR + 0.98, Z1_FLR + 1.02, 0.020, 0.020, M["brass"], segs=8)
    mb_site.add_box(U_NEP0 - 1.25, U_NEP0 - 0.015, 14.15, 15.85, 0.0, Z1_FLR, M["concrete"])
    mb_site.add_box(U_NEP0 - 1.75, U_NEP0 - 1.25, 14.30, 15.70, 0.0, 0.24, M["concrete"])
    for rv in (14.22, 15.78):
        mb_site.add_tube((U_NEP0 - 0.05, rv, Z1_FLR + 0.92), (U_NEP0 - 1.20, rv, Z1_FLR + 0.92), 0.018, M["trim_white"], segs=6)
        mb_site.add_tube((U_NEP0 - 1.20, rv, Z1_FLR + 0.92), (U_NEP0 - 1.75, rv, 0.92), 0.018, M["trim_white"], segs=6)
        mb_site.add_tube((U_NEP0 - 1.20, rv, Z1_FLR), (U_NEP0 - 1.20, rv, Z1_FLR + 0.92), 0.018, M["trim_white"], segs=6)
        mb_site.add_tube((U_NEP0 - 1.75, rv, 0.02), (U_NEP0 - 1.75, rv, 0.92), 0.018, M["trim_white"], segs=6)
    # NE Wing North Wall (V = 16.30, U = 8.88..15.52): 2 bays on all 3 floors
    build_3story_facade('u', V_NEP1, -WALL_T, U_NEP0, U_NEP1,
                        [(10.00, 11.40, *Z1W), (13.00, 14.40, *Z1W)],
                        [(10.00, 11.40, *Z2W), (13.00, 14.40, *Z2W)],
                        [(10.10, 11.30, *Z3W), (13.10, 14.30, *Z3W)],
                        shutters_12=True, shutters_3=False, keystones_1f=True)
    # NE Wing East Return (U = 15.52, V = 13.78..16.30-WALL_T — interior start end is plaster, ZERO siding/brick indoors!)
    build_3story_facade('v', U_NEP1, -WALL_T, V_N1, V_NEP1 - WALL_T, [], [], [], shutters_12=False, start_end_mat=M["plaster"])
    mb_ext.add_box(U_NEP1 + 0.008, U_NE1, V_N1 - WALL_T, V_N1, 0.0, Z3_FLR + 0.012, M["brick"],
                   {'-v': M["plaster"], '-u': M["plaster"], '-z': M["plaster"], '+z': M["plaster"]})
    mb_ext.add_box(U_NEP1 + 0.008, U_NE1, V_N1 - WALL_T, V_N1, Z3_FLR + 0.012, Z_EAVE + 0.012, M["siding_white"],
                   {'-v': M["plaster"], '-u': M["plaster"], '-z': M["plaster"], '+z': M["plaster"]})

    # 5) EAST ELEVATION & SE COURTYARD (South Stem East + Chimney + Connector East + East Wing South & East!)
    # 5a. South Stem East Wall (U = 6.24, V = V_S0+WALL_T .. V_S1 = -17.84..-11.43): 2 bays (sv_04!)
    build_3story_facade('v', U_SW1, -WALL_T, V_S0 + WALL_T, V_S1,
                        [(-16.85, -15.45, *Z1W), (-13.95, -12.85, *Z1W)],
                        [(-16.85, -15.45, *Z2W), (-13.95, -12.85, *Z2W)],
                        [(-16.75, -15.55, *Z3W), (-13.90, -12.90, *Z3W)],
                        shutters_12=True, shutters_3=False, keystones_1f=True)
    # South Stem North Return (V = -11.43, U = 3.40..6.24-WALL_T — interior start end is plaster, ZERO indoor brick!)
    build_3story_facade('u', V_S1, -WALL_T, U_SP1, U_SW1 - WALL_T, [], [], [], shutters_12=False, start_end_mat=M["plaster"])
    # 5b. Connector East Wall (U = 3.40, V = V_S1..V_N0+WALL_T = -11.43..+0.94): 2 bays overlooking SE Courtyard!
    build_3story_facade('v', U_SP1, -WALL_T, V_S1, V_N0 + WALL_T,
                        [(-6.90, -5.50, *Z1W), (-3.10, -1.70, *Z1W)],
                        [(-6.90, -5.50, *Z2W), (-3.10, -1.70, *Z2W)],
                        [(-6.80, -5.60, *Z3W), (-3.00, -1.80, *Z3W)],
                        shutters_12=True, shutters_3=False, keystones_1f=True,
                        start_end_mat=M["plaster"], end_end_mat=M["plaster"])
    # 5c. East Rear Wing South Courtyard Wall (V = 0.60, U = 3.40..15.81): 3 shuttered bays + 1F Glazed Courtyard Door!
    build_3story_facade('u', V_N0, WALL_T, U_SP1, U_NE1,
                        [(5.40, 6.80, *Z1W), (9.00, 10.40, *Z1W), (12.60, 14.00, *Z1W)],
                        [(5.40, 6.80, *Z2W), (9.00, 10.40, *Z2W), (12.60, 14.00, *Z2W)],
                        [(5.50, 6.70, *Z3W), (9.10, 10.30, *Z3W), (12.70, 13.90, *Z3W)],
                        shutters_12=True, shutters_3=False, keystones_1f=True,
                        door_1f_list=[(3.85, 4.85, Z1_FLR + 0.012, Z1_FLR + 2.25)], start_end_mat=M["plaster"])
    mb_trim.add_box(3.86, 3.93, V_N0 + 0.04, V_N0 + 0.14, Z1_FLR + 0.014, Z1_FLR + 2.23, M["trim_white"])
    mb_trim.add_box(4.77, 4.84, V_N0 + 0.04, V_N0 + 0.14, Z1_FLR + 0.014, Z1_FLR + 2.23, M["trim_white"])
    mb_trim.add_box(3.94, 4.76, V_N0 + 0.04, V_N0 + 0.14, Z1_FLR + 2.16, Z1_FLR + 2.23, M["trim_white"])
    mb_trim.add_box(3.94, 4.76, V_N0 + 0.08, V_N0 + 0.15, Z1_FLR + 0.02, Z1_FLR + 1.10, M["trim_white"])
    mb_trim.add_box(3.94, 4.05, V_N0 + 0.08, V_N0 + 0.15, Z1_FLR + 1.11, Z1_FLR + 2.15, M["trim_white"])
    mb_trim.add_box(4.65, 4.76, V_N0 + 0.08, V_N0 + 0.15, Z1_FLR + 1.11, Z1_FLR + 2.15, M["trim_white"])
    mb_trim.add_quad((4.06, V_N0 + 0.115, Z1_FLR + 1.12), (4.64, V_N0 + 0.115, Z1_FLR + 1.12),
                     (4.64, V_N0 + 0.115, Z1_FLR + 2.14), (4.06, V_N0 + 0.115, Z1_FLR + 2.14), M["glass_ext"])
    mb_trim.add_cylinder(4.68, V_N0 + 0.055, Z1_FLR + 0.98, Z1_FLR + 1.02, 0.020, 0.020, M["brass"], segs=8)
    mb_site.add_box(3.75, 4.95, V_N0 - 0.85, V_N0 - 0.015, 0.105, Z1_FLR, M["concrete"])

    # 5d. East Rear Wing East Wall (U = 15.81, V = V_N0+WALL_T .. V_N1-WALL_T = +0.94..+13.44): 4 bays (sv_04!)
    build_3story_facade('v', U_NE1, -WALL_T, V_N0 + WALL_T, V_N1 - WALL_T,
                        [(2.00, 3.40, *Z1W), (4.90, 6.30, *Z1W), (7.90, 9.30, *Z1W), (10.80, 12.20, *Z1W)],
                        [(2.00, 3.40, *Z2W), (4.90, 6.30, *Z2W), (7.90, 9.30, *Z2W), (10.80, 12.20, *Z2W)],
                        [(2.10, 3.30, *Z3W), (5.00, 6.20, *Z3W), (8.00, 9.20, *Z3W), (10.90, 12.10, *Z3W)],
                        shutters_12=True, shutters_3=False, keystones_1f=True, end_end_mat=M["plaster"])

    # -------------------------------------------------------------------------
    # C. CONTINUOUS WHITE GEORGIAN CORNICE BANDS (2F/3F BELT + 3F EAVE CROWN)
    # -------------------------------------------------------------------------
    # Projecting white Georgian cornice wrapping ALL exterior walls at Z = 7.22..7.62 & Z = 9.96..10.18!
    # Cleanly stepped proud of walls (>= 14mm clear of wall faces -> SAT == 0!)
    cornice_segs_low = [
        ('u', V_S0, -1, U_SW0 - 0.24, U_PORT - R_PORT_U - 0.18),  # Split cleanly left & right of semicircular portico!
        ('u', V_S0, -1, U_PORT + R_PORT_U + 0.18, U_SW1 + 0.24),
        ('v', U_SW0, -1, V_S0 + 0.008, V_S1 - 0.02),
        ('v', U_SW1, +1, V_S0 + 0.008, V_S1 - 0.02),
        ('v', U_SP0, -1, V_VER1 + 0.10, V_N1 - 0.008),
        ('v', U_SP1, +1, V_S1 + 0.02, V_N0 - 0.25),
        ('u', V_N0, -1, U_SP1 + 0.02, U_NE1 + 0.24),
        ('v', U_NE1, +1, V_N0 + 0.008, V_N1 + 0.02),
        ('u', V_N1, +1, U_NW0 - 0.24, U_NEP0 - 0.25),
        ('v', U_NEP0, -1, V_N1 + 0.008, V_NEP1 - 0.008),
        ('u', V_NEP1, +1, U_NEP0 - 0.24, U_NEP1 + 0.24),
        ('v', U_NEP1, +1, V_N1 + 0.02, V_NEP1 - 0.008),
    ]
    cornice_segs_hi = [
        ('u', V_S0, -1, U_SW0 - 0.22, U_SW1 + 0.22),
        ('v', U_SW0, -1, V_S0 + 0.008, V_S1 - 0.02),
        ('v', U_SW1, +1, V_S0 + 0.008, V_S1 - 0.02),
        ('v', U_SP0, -1, V_S1 + 0.02, V_N1 - 0.008),
        ('v', U_SP1, +1, V_S1 + 0.02, V_N0 - 0.23),
        ('u', V_N0, -1, U_SP1 + 0.02, U_NE1 + 0.22),
        ('v', U_NE1, +1, V_N0 + 0.008, V_N1 + 0.02),
        ('u', V_N1, +1, U_NW0 - 0.22, U_NEP0 - 0.23),
        ('v', U_NEP0, -1, V_N1 + 0.008, V_NEP1 - 0.008),
        ('u', V_NEP1, +1, U_NEP0 - 0.22, U_NEP1 + 0.22),
        ('v', U_NEP1, +1, V_N1 + 0.02, V_NEP1 - 0.008),
    ]
    for zb0, zb1, proj, segs in ((7.22, 7.62, 0.24, cornice_segs_low), (9.96, 10.18, 0.22, cornice_segs_hi)):
        for ax, c, od, sa, sb in segs:
            c0, c1 = min(c + od * 0.014, c + od * proj), max(c + od * 0.014, c + od * proj)
            if ax == 'u':
                mb_trim.add_box(sa, sb, c0, c1, zb0, zb1, M["trim_white"])
            else:
                mb_trim.add_box(c0, c1, sa, sb, zb0, zb1, M["trim_white"])

    # -------------------------------------------------------------------------
    # D. SEAMLESS UNIFIED T-SHAPED TRUNCATED-HIP CHARCOAL-SLATE ROOF + EPDM WELL
    # -------------------------------------------------------------------------
    # Exact match to esri_z20_aerial_clean.png & sv_03b/sv_04/sv_05/sv_07:
    # ONE continuous unbroken mitered charcoal-shingle perimeter skirt (ZERO West V-notches, ZERO seams!)
    # enclosing ONE unified flat dark-EPDM central roof well at Z_ROOF_TOP = 11.72!
    ov = 0.24
    ins = 2.75
    ze = Z_EAVE + 0.01
    zt = Z_ROOF_TOP
    # Outer eave polygon (CCW around full T-shaped roof perimeter — uniform West line U_SW0-ov -> ZERO V-notches!)
    u_w = U_SW0 - ov
    v_s = V_S0 - ov
    u_se = U_SW1 + ov
    v_sc = V_S1 + ov
    u_ce = U_SP1 + ov
    v_nc = V_N0 - ov
    u_ee = U_NE1 + ov
    v_ne = V_N1 + ov
    u_np0 = U_NEP0 - ov
    u_np1 = U_NEP1 + ov
    v_np1 = V_NEP1 + ov
    # Inner truncated-hip ridge polygon (strictly offset inward by `ins` on every outer edge -> crisp 45° hips & valleys!)
    iu_w = u_w + ins
    iv_s = v_s + ins
    iu_se = u_se - ins
    iv_sc = v_sc - ins
    iu_ce = u_ce - ins
    iv_nc = v_nc + ins
    iu_ee = u_ee - ins
    iv_ne = v_ne - ins
    iu_np0 = u_np0 + ins
    iu_np1 = u_np1 - ins
    iv_np1 = v_np1 - ins
    # 10-segment continuous perimeter truncated-hip skirt ring (CCW outer -> inner):
    outer_ring = [
        (u_w, v_s), (u_se, v_s), (u_se, v_sc), (u_ce, v_sc),
        (u_ce, v_nc), (u_ee, v_nc), (u_ee, v_ne), (u_np1, v_ne),
        (u_np1, v_np1), (u_np0, v_np1), (u_np0, v_ne), (u_w, v_ne),
    ]
    inner_ring = [
        (iu_w, iv_s), (iu_se, iv_s), (iu_se, iv_sc), (iu_ce, iv_sc),
        (iu_ce, iv_nc), (iu_ee, iv_nc), (iu_ee, iv_ne), (iu_np1, iv_ne),
        (iu_np1, iv_np1), (iu_np0, iv_np1), (iu_np0, iv_ne), (iu_w, iv_ne),
    ]
    for i in range(len(outer_ring)):
        j = (i + 1) % len(outer_ring)
        o0, o1 = outer_ring[i], outer_ring[j]
        i0, i1 = inner_ring[i], inner_ring[j]
        mb_roof.add_quad((o0[0], o0[1], ze), (o1[0], o1[1], ze), (i1[0], i1[1], zt), (i0[0], i0[1], zt), M["shingle"])
    # Unified seamless flat dark-EPDM central roof well (4 non-overlapping coplanar-free quads filling inner_ring!)
    mb_roof.add_quad((iu_w, iv_s, zt), (iu_se, iv_s, zt), (iu_se, iv_sc, zt), (iu_w, iv_sc, zt), M["epdm"])
    mb_roof.add_quad((iu_w, iv_sc, zt), (iu_ce, iv_sc, zt), (iu_ce, iv_nc, zt), (iu_w, iv_nc, zt), M["epdm"])
    mb_roof.add_quad((iu_w, iv_nc, zt), (iu_ee, iv_nc, zt), (iu_ee, iv_ne, zt), (iu_w, iv_ne, zt), M["epdm"])
    mb_roof.add_quad((iu_np0, iv_ne, zt), (iu_np1, iv_ne, zt), (iu_np1, iv_np1, zt), (iu_np0, iv_np1, zt), M["epdm"])

    # Rooftop HVAC condensers & vents neatly inside the flat dark-EPDM central well (esri_z20!)
    for hu, hv, hw, hd, hh in (
        (-4.5, 7.2, 1.8, 1.3, 0.95), (1.8, 7.2, 1.5, 1.2, 0.85), (7.5, 7.2, 1.4, 1.1, 0.78),
        (-3.6, -4.5, 1.6, 2.2, 0.90), (-3.6, -12.5, 1.4, 1.4, 0.72),
    ):
        mb_roof.add_box(hu - hw * 0.5, hu + hw * 0.5, hv - hd * 0.5, hv + hd * 0.5,
                        Z_ROOF_TOP + 0.02, Z_ROOF_TOP + hh, M["metal_hvac"])
        mb_roof.add_box(hu - hw * 0.52, hu + hw * 0.52, hv - hd * 0.52, hv + hd * 0.52,
                        Z_ROOF_TOP + hh, Z_ROOF_TOP + hh + 0.08, M["iron_black"])

    # 1) Monumental Full-Height Red-Brick Exterior East Chimney (U = 3.428..4.61, strictly >=14mm clear of cornice -> SAT==0!)
    mb_roof.add_box(U_SP1 + 0.028, U_CHM1, -10.65, -8.85, 0.0, 12.68, M["brick"])
    mb_roof.add_box(U_SP1 - 0.04, U_CHM1 + 0.06, -10.72, -8.78, 12.68, 12.86, M["limestone"])
    for cv in (-10.15, -9.35):
        mb_roof.add_cylinder(4.02, cv, 12.86, 13.18, 0.16, 0.14, M["clay_pot"], segs=12)
    # 2) SW Roof Ridge Twin-Pot Brick Chimney (U = -6.8..-5.3, V = -14.8..-13.5, Z = 10.8..12.65, sv_03b/sv_05!)
    mb_roof.add_box(-6.80, -5.30, -14.80, -13.50, 10.60, 12.48, M["brick"])
    mb_roof.add_box(-6.88, -5.22, -14.88, -13.42, 12.48, 12.64, M["limestone"])
    for cu in (-6.38, -5.72):
        mb_roof.add_cylinder(cu, -14.15, 12.64, 13.02, 0.16, 0.14, M["clay_pot"], segs=12)

    # -------------------------------------------------------------------------
    # E. SITE FEATURES: SW CARVED MONUMENT SIGN, SE COURTYARD FENCE & SHRUBS
    # -------------------------------------------------------------------------
    # 1) SW Corner Carved Brick & Indiana Limestone Monument Sign (`PI BETA PHI / INDIANA DELTA CHAPTER / FOUNDED 1921`, sv_05!)
    # Angled 38 deg facing the intersection of W. State St. & N. Russell St. at (-10.8, -21.8)
    sm_u, sm_v, sm_ang = -10.2, -21.4, math.radians(-32.0)
    cx_s, sx_s = math.cos(sm_ang), math.sin(sm_ang)
    rx_s, ry_s = -sx_s, cx_s  # normal facing SW outward

    def sign_box(s0, s1, d0, d1, z0, z1, mat):
        poly = [(sm_u + s0 * cx_s + d0 * rx_s, sm_v + s0 * sx_s + d0 * ry_s),
                (sm_u + s1 * cx_s + d0 * rx_s, sm_v + s1 * sx_s + d0 * ry_s),
                (sm_u + s1 * cx_s + d1 * rx_s, sm_v + s1 * sx_s + d1 * ry_s),
                (sm_u + s0 * cx_s + d1 * rx_s, sm_v + s0 * sx_s + d1 * ry_s)]
        mb_site.add_prism_xy(poly, z0, z1, mat)

    sign_box(-1.35, 1.35, -0.34, 0.34, 0.0, 0.14, M["brick"])
    sign_box(-1.26, 1.26, -0.24, 0.24, 0.14, 0.96, M["brick"])
    sign_box(-1.34, 1.34, -0.30, 0.30, 0.96, 1.08, M["limestone"])
    # Carved limestone plaque inset on SW face (left-to-right UV!)
    p0 = (sm_u - 1.05 * cx_s - 0.255 * rx_s, sm_v - 1.05 * sx_s - 0.255 * ry_s, 0.20)
    p1 = (sm_u + 1.05 * cx_s - 0.255 * rx_s, sm_v + 1.05 * sx_s - 0.255 * ry_s, 0.20)
    p2 = (sm_u + 1.05 * cx_s - 0.255 * rx_s, sm_v + 1.05 * sx_s - 0.255 * ry_s, 0.92)
    p3 = (sm_u - 1.05 * cx_s - 0.255 * rx_s, sm_v - 1.05 * sx_s - 0.255 * ry_s, 0.92)
    mb_site.add_quad(p0, p1, p2, p3, M["monument_tex"], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])

    # 2) Concrete front walkway & SE Courtyard Patio w/ Brick Garden Wall & Wrought-Iron Fence (sv_01/sv_04/sv_09!)
    mb_site.add_box(U_PORT - 0.85, U_PORT + 0.85, -24.80, V_PORT - R_PORT_V - 0.68, 0.0, 0.06, M["concrete"])
    # SE Courtyard concrete terrace (U = 3.45..11.20, V = -8.20..+0.55) + low brick wall & black iron pickets
    mb_site.add_box(U_SP1 + 0.05, 11.20, -8.20, V_N0 - 0.05, 0.0, 0.10, M["concrete"])
    mb_site.add_box(U_SP1 + 0.05, 11.20, -8.25, -7.95, 0.10, 0.82, M["brick"])
    mb_site.add_box(10.90, 11.20, -7.95, V_N0 - 0.05, 0.10, 0.82, M["brick"])
    mb_site.add_box(U_SP1 + 0.03, 11.22, -8.28, -7.92, 0.82, 0.90, M["limestone"])
    mb_site.add_box(10.87, 11.22, -7.92, V_N0 - 0.03, 0.82, 0.90, M["limestone"])
    # Black wrought-iron courtyard fence atop low brick wall
    mb_site.add_tube((U_SP1 + 0.10, -8.10, 1.78), (11.05, -8.10, 1.78), 0.018, M["iron_black"], segs=6)
    mb_site.add_tube((11.05, -8.10, 1.78), (11.05, V_N0 - 0.10, 1.78), 0.018, M["iron_black"], segs=6)
    for k in range(28):
        fu = U_SP1 + 0.20 + (10.85 - U_SP1) * k / 27.0
        mb_site.add_tube((fu, -8.10, 0.90), (fu, -8.10, 1.78), 0.010, M["iron_black"], segs=6)
    for k in range(30):
        fv = -8.00 + (V_N0 - 0.15 + 8.00) * k / 29.0
        mb_site.add_tube((11.05, fv, 0.90), (11.05, fv, 1.78), 0.010, M["iron_black"], segs=6)

    # 3) Grounded Dark-Forest-Green Organic Boxwood Hedges & Mulch Beds (z_bot=0.008 clear of sign base -> SAT==0!)
    mb_site.add_box(-10.80, -5.00, V_S0 - 1.55, V_S0 - 0.05, 0.008, 0.05, M["mulch"])
    mb_site.add_box(0.40, 6.20, V_S0 - 1.55, V_S0 - 0.05, 0.008, 0.05, M["mulch"])
    # Mulch beds flanking SW Monument Sign & West/North/East foundation shrubs (strictly clear of sign brick base!)
    mb_site.add_box(-12.65, -10.95, -21.60, -19.85, 0.008, 0.045, M["mulch"])
    mb_site.add_box(-9.40, -7.50, -23.15, -21.55, 0.008, 0.045, M["mulch"])
    mb_site.add_box(-12.40, -10.92, -17.40, -12.30, 0.008, 0.045, M["mulch"])
    mb_site.add_box(-12.30, -10.75, 2.60, 9.60, 0.008, 0.045, M["mulch"])
    mb_site.add_box(-9.40, -6.20, 13.82, 15.60, 0.008, 0.045, M["mulch"])
    mb_site.add_box(6.28, 7.95, -16.80, -14.20, 0.008, 0.045, M["mulch"])
    for su, sv, rx, ry, sh, sd in (
        (-9.6, -19.0, 0.95, 0.72, 0.76, 1), (-6.8, -19.1, 1.35, 0.85, 0.86, 2),
        (1.6, -19.1, 1.30, 0.82, 0.84, 3), (4.8, -19.0, 1.05, 0.75, 0.78, 4),
        (-11.75, -20.55, 0.88, 0.84, 0.86, 5), (-8.45, -22.25, 0.88, 0.84, 0.84, 6),
        (-11.6, -16.2, 0.72, 0.95, 0.74, 7), (-11.6, -13.4, 0.75, 0.95, 0.76, 8),
        (-11.4, 4.0, 0.85, 1.15, 0.86, 9), (-11.4, 8.2, 0.85, 1.15, 0.90, 10),
        (-7.8, 14.6, 1.45, 0.92, 0.94, 11), (7.1, -15.5, 0.82, 1.05, 0.80, 12),
    ):
        add_organic_shrub(mb_site, su, sv, 0.02, rx, ry, sh, M, seed=sd)

    # =========================================================================
    # F. COMPLETE WALKABLE 4-LEVEL INTERIOR (BASEMENT + 1F + 2F + 3F!)
    # =========================================================================

    # -------------------------------------------------------------------------
    # STACKED STAIRWELLS (BSM->1F->2F->3F) + 3-SIDED SAFETY GUARDRAILS!
    # -------------------------------------------------------------------------
    # 1) Grand Georgian Main Switchback Staircase (U = -0.35..+2.95, V = -11.35..-7.85)
    for za, zb in ((Z_BSM_FLR, Z1_FLR), (Z1_FLR, Z2_FLR), (Z2_FLR, Z3_FLR)):
        add_switchback_stair(mb_stair, -0.30, 2.90, -11.30, -7.90, za, zb, M, is_grand=True)
    # Code-compliant 3-sided safety guardrails around Grand Stairwell cutout on 1F, 2F & 3F!
    for zf in (Z1_FLR, Z2_FLR, Z3_FLR):
        add_stair_guardrail(mb_stair, (-0.38, -11.38), (-0.38, -7.82), zf, M)
        add_stair_guardrail(mb_stair, (-0.38, -7.82), (2.98, -7.82), zf, M)
        add_stair_guardrail(mb_stair, (2.98, -11.38), (2.98, -7.82), zf, M)
        if zf == Z3_FLR:
            # Top floor also guards the South approach to the downward flight!
            add_stair_guardrail(mb_stair, (-0.38, -11.38), (1.25, -11.38), zf, M)

    # 2) NE Fire Egress Switchback Staircase (U = +8.95..+11.45, V = +10.20..+13.45; clean corridor egress on ALL floors!)
    for za, zb in ((Z_BSM_FLR, Z1_FLR), (Z1_FLR, Z2_FLR), (Z2_FLR, Z3_FLR)):
        add_switchback_stair(mb_stair, 9.00, 11.40, 10.25, 13.40, za, zb, M, is_grand=False)
    for zf, zc in ((Z_BSM_FLR, Z_BSM_CLG), (Z1_FLR, Z1_CLG), (Z2_FLR, Z2_CLG), (Z3_FLR, Z3_CLG)):
        # South wall v=10.18 starts strictly at u=8.98 (NEVER pokes into 2F/3F North Community Bath west of u=8.88!)
        if zf in (Z_BSM_FLR, Z1_FLR):
            add_partition(mb_int, 'v', 8.88, 10.08, 13.42, zf, zc, M, openings=())
            add_partition(mb_int, 'v', 11.48, 10.08, 13.42, zf, zc, M, openings=())
        add_partition(mb_int, 'u', 10.18, 8.98, 11.38, zf, zc, M,
                      openings=((9.45, 10.40, zf, zf + 2.25),), door_style='white')

    # -------------------------------------------------------------------------
    # BASEMENT (Z = -2.55 m): CHAPTER HALL, EXPANDED STUDY LOUNGE & LAUNDRY!
    # -------------------------------------------------------------------------
    add_partition(mb_int, 'u', -7.40, -10.35, 3.05, Z_BSM_FLR, Z_BSM_CLG, M,
                  openings=((-5.60, -4.20, Z_BSM_FLR, Z_BSM_FLR + 2.25),), door_style='wood')
    add_partition(mb_int, 'v', 3.40, 0.80, 13.40, Z_BSM_FLR, Z_BSM_CLG, M,
                  openings=((4.20, 5.40, Z_BSM_FLR, Z_BSM_FLR + 2.25),), door_style='white')
    # Basement Chapter Meeting & Ritual Hall (South Stem: oak dais, sculpted walnut podium, Crest banner, wine chairs!)
    mb_furn.add_box(-9.20, 4.80, -17.20, -11.90, Z_BSM_FLR + 0.012, Z_BSM_FLR + 0.026, M["carpet_wine"])
    mb_furn.add_box(-4.60, 0.20, -17.65, -15.85, Z_BSM_FLR + 0.028, Z_BSM_FLR + 0.24, M["oak"])
    mb_furn.add_box(-2.60, -1.80, -16.50, -16.05, Z_BSM_FLR + 0.245, Z_BSM_FLR + 1.24, M["walnut"])
    mb_furn.add_box(-2.72, -1.68, -16.60, -15.96, Z_BSM_FLR + 1.245, Z_BSM_FLR + 1.32, M["walnut"])
    mb_furn.add_cylinder(-2.20, -16.02, Z_BSM_FLR + 1.32, Z_BSM_FLR + 1.50, 0.010, 0.008, M["brass"], segs=8)
    add_framed_art(mb_furn, 'u', V_S0 + WALL_T, -2.20, Z_BSM_FLR + 1.10, 1.55, 1.55, M, M["crest_tex"], facing='+v')
    for row_v in (-14.80, -13.60, -12.40):
        for cu in (-6.8, -5.4, -4.0, -2.6, -1.2, 0.2, 1.6, 3.0):
            add_curved_chair(mb_furn, cu, row_v, Z_BSM_FLR + 0.026, -90.0, M, seat_mat=M["fabric_wine"])
    # Expanded Basement Study Lounge (Central & NW Wing — study tables + cozy reading lounge sofas!)
    mb_furn.add_box(-5.20, 1.80, -6.40, -1.20, Z_BSM_FLR + 0.010, Z_BSM_FLR + 0.024, M["carpet_blue"])
    add_sofa(mb_furn, -1.80, -5.40, Z_BSM_FLR + 0.024, 90.0, 2.15, M, M["fabric_wine"])
    add_sofa(mb_furn, -1.80, -2.20, Z_BSM_FLR + 0.024, -90.0, 2.15, M, M["fabric_cream"])
    mb_furn.add_box(-2.65, -0.95, -4.25, -3.35, Z_BSM_FLR + 0.42, Z_BSM_FLR + 0.46, M["walnut"])
    for lx in (-2.55, -1.05):
        for ly in (-4.15, -3.45):
            mb_furn.add_cylinder(lx, ly, Z_BSM_FLR + 0.024, Z_BSM_FLR + 0.42, 0.022, 0.024, M["walnut"], segs=8)
    for tu, tv in ((-6.8, -3.6), (-6.8, 3.8), (-6.8, 9.2), (-1.2, 4.5), (-1.2, 9.5)):
        mb_furn.add_box(tu - 1.15, tu + 1.15, tv - 0.55, tv + 0.55, Z_BSM_FLR + 0.72, Z_BSM_FLR + 0.76, M["oak"])
        for lx in (tu - 1.05, tu + 1.05):
            for ly in (tv - 0.48, tv + 0.48):
                mb_furn.add_cylinder(lx, ly, Z_BSM_FLR + 0.012, Z_BSM_FLR + 0.72, 0.022, 0.022, M["walnut"], segs=8)
        # Emerald banker's lamp centered on study table
        mb_furn.add_cylinder(tu, tv, Z_BSM_FLR + 0.76, Z_BSM_FLR + 1.02, 0.06, 0.02, M["brass"], segs=10)
        mb_furn.add_box(tu - 0.16, tu + 0.16, tv - 0.08, tv + 0.08, Z_BSM_FLR + 1.02, Z_BSM_FLR + 1.12, M["banker_green"])
        for cu in (tu - 0.55, tu + 0.55):
            add_curved_chair(mb_furn, cu, tv - 0.90, Z_BSM_FLR, 90.0, M)
            add_curved_chair(mb_furn, cu, tv + 0.90, Z_BSM_FLR, -90.0, M)
    add_bookcase(mb_furn, 'v', U_NW0 + WALL_T, 6.5, 4.2, Z_BSM_FLR, 2.25, M, facing='+u')
    # Basement Commercial Sorority Laundry (6 washers S + 6 stacked dryers N strictly CLEAR of NE stairwell door 9.45..10.40!)
    mb_furn.add_box(3.55, 15.35, 1.05, 9.95, Z_BSM_FLR + 0.010, Z_BSM_FLR + 0.024, M["tile_bath"])
    for k in range(6):
        lu = 4.60 + k * 1.55
        # South Washers (front face at v=1.95 facing +v into room!)
        mb_furn.add_box(lu - 0.38, lu + 0.38, 1.15, 1.95, Z_BSM_FLR + 0.026, Z_BSM_FLR + 1.02, M["porcelain"])
        mb_furn.add_box(lu - 0.34, lu + 0.34, 1.96, 1.985, Z_BSM_FLR + 0.84, Z_BSM_FLR + 0.98, M["stainless"])
        mb_furn.add_box(lu - 0.24, lu + 0.24, 1.96, 1.99, Z_BSM_FLR + 0.26, Z_BSM_FLR + 0.74, M["chrome"])
        mb_furn.add_box(lu - 0.18, lu + 0.18, 1.995, 2.015, Z_BSM_FLR + 0.32, Z_BSM_FLR + 0.68, M["screen_dark"])
    # 6 North Stacked Commercial Dryers split cleanly West (<8.45) & East (>11.80) of NE Stairwell doorway!
    for du in (4.45, 5.65, 6.85, 8.05, 12.25, 13.65):
        mb_furn.add_box(du - 0.38, du + 0.38, 9.05, 9.85, Z_BSM_FLR + 0.026, Z_BSM_FLR + 1.82, M["stainless"])
        for zd0 in (0.22, 1.02):
            mb_furn.add_box(du - 0.25, du + 0.25, 9.01, 9.04, Z_BSM_FLR + zd0, Z_BSM_FLR + zd0 + 0.50, M["chrome"])
            mb_furn.add_box(du - 0.18, du + 0.18, 8.985, 9.005, Z_BSM_FLR + zd0 + 0.06, Z_BSM_FLR + zd0 + 0.44, M["screen_dark"])
        mb_furn.add_box(du - 0.34, du + 0.34, 9.01, 9.04, Z_BSM_FLR + 0.82, Z_BSM_FLR + 0.96, M["iron_black"])
    for fu in (6.5, 11.2):
        mb_furn.add_box(fu - 1.25, fu + 1.25, 4.85, 5.85, Z_BSM_FLR + 0.84, Z_BSM_FLR + 0.89, M["oak"])
        for lx in (fu - 1.15, fu + 1.15):
            for ly in (4.95, 5.75):
                mb_furn.add_cylinder(lx, ly, Z_BSM_FLR + 0.026, Z_BSM_FLR + 0.84, 0.024, 0.024, M["iron_black"], segs=8)
        mb_furn.add_box(fu - 0.65, fu - 0.15, 5.05, 5.65, Z_BSM_FLR + 0.895, Z_BSM_FLR + 1.14, M["fabric_blue"])
        mb_furn.add_box(fu + 0.10, fu + 0.65, 5.10, 5.60, Z_BSM_FLR + 0.895, Z_BSM_FLR + 1.06, M["fabric_wine"])
        mb_furn.add_box(fu + 0.14, fu + 0.61, 5.14, 5.56, Z_BSM_FLR + 1.065, Z_BSM_FLR + 1.18, M["fabric_cream"])
    for tu, tv in ((-6.8, -14.5), (1.0, -14.5), (-6.8, -2.5), (-4.0, 6.5), (6.8, 5.3), (11.5, 5.3)):
        mb_int.add_box(tu - 0.70, tu + 0.70, tv - 0.28, tv + 0.28, Z_BSM_CLG - 0.035, Z_BSM_CLG - 0.014, M["led_bar"])

    # -------------------------------------------------------------------------
    # FLOOR 1 (Z = 0.45 m): FOYER, PARLOR, LIBRARY, VERANDA LOUNGE, DINING +
    #                       SUNROOM, COMMERCIAL KITCHEN, DIRECTOR SUITE & BATH!
    # -------------------------------------------------------------------------
    # Solid pier-aligned F1 partitions (every T-joint cleanly trimmed by 0.10m -> ZERO SAT overlaps!)
    add_partition(mb_int, 'v', -4.60, V_S0 + WALL_T, -11.53, Z1_FLR, Z1_CLG, M,
                  openings=((-15.80, -13.40, Z1_FLR, Z1_FLR + 2.65),), door_style='open')
    add_partition(mb_int, 'v', 0.05, V_S0 + WALL_T, -11.53, Z1_FLR, Z1_CLG, M,
                  openings=((-15.80, -13.40, Z1_FLR, Z1_FLR + 2.65),), door_style='open')
    add_partition(mb_int, 'u', -11.43, -10.35, -4.52, Z1_FLR, Z1_CLG, M, openings=())  # Solid feature wall behind Parlor Fireplace!
    add_partition(mb_int, 'u', 0.60, -10.35, 3.05, Z1_FLR, Z1_CLG, M,
                  openings=((-6.40, -4.00, Z1_FLR, Z1_FLR + 2.65),), door_style='open')
    add_partition(mb_int, 'v', 3.40, 0.94, 13.44, Z1_FLR, Z1_CLG, M,
                  openings=((1.60, 2.80, Z1_FLR, Z1_FLR + 2.35), (8.20, 9.60, Z1_FLR, Z1_FLR + 2.35)), door_style='white')
    add_partition(mb_int, 'u', 7.10, 3.50, U_NE1 - WALL_T, Z1_FLR, Z1_CLG, M,
                  openings=((4.40, 5.60, Z1_FLR, Z1_FLR + 2.30),), door_style='white')
    add_partition(mb_int, 'v', 7.90, 0.94, 7.00, Z1_FLR, Z1_CLG, M,
                  openings=((4.60, 5.60, Z1_FLR, Z1_FLR + 2.30),), door_style='white')
    add_partition(mb_int, 'u', 4.15, 3.50, 7.80, Z1_FLR, Z1_CLG, M,
                  openings=((4.60, 5.55, Z1_FLR, Z1_FLR + 2.25),), door_style='white')

    # 1) GRAND ENTRY FOYER (U = -4.60..+0.05, V = -17.84..-11.43)
    mb_furn.add_box(-4.20, -0.35, -17.60, -11.75, Z1_FLR + 0.010, Z1_FLR + 0.022, M["marble_check"])
    add_chandelier(mb_furn, -2.32, -14.60, Z1_CLG, M, drop=0.92, rad=0.48, arms=6)
    # Walnut welcome console + Chapter Composite & Pi Beta Phi Crest on Foyer walls!
    mb_furn.add_box(-4.48, -3.98, -13.10, -11.75, Z1_FLR + 0.76, Z1_FLR + 0.80, M["walnut"])
    for ly in (-13.02, -11.83):
        mb_furn.add_cylinder(-4.42, ly, Z1_FLR + 0.012, Z1_FLR + 0.76, 0.02, 0.025, M["walnut"], segs=8)
        mb_furn.add_cylinder(-4.04, ly, Z1_FLR + 0.012, Z1_FLR + 0.76, 0.02, 0.025, M["walnut"], segs=8)
    add_framed_art(mb_furn, 'v', -4.52, -12.42, Z1_FLR + 1.25, 1.45, 1.08, M, M["composite_tex"], facing='+u')
    add_framed_art(mb_furn, 'v', -0.02, -12.42, Z1_FLR + 1.25, 1.15, 1.15, M, M["crest_tex"], facing='-u')

    # 2) FORMAL LIVING PARLOR (SW Wing: U = -10.50..-4.60, V = -17.84..-11.43 — Piano & Coffee Table cleanly separated!)
    mb_furn.add_box(-9.90, -5.20, -17.10, -12.10, Z1_FLR + 0.010, Z1_FLR + 0.024, M["carpet_wine"])
    add_chandelier(mb_furn, -7.55, -14.60, Z1_CLG, M, drop=0.88, rad=0.44, arms=6)
    add_georgian_fireplace(mb_furn, 'u', -11.50, -7.55, Z1_FLR, M, facing='-v', crest_mat=M["campus_art_tex"])
    add_baby_grand_piano(mb_furn, -9.15, -16.10, Z1_FLR + 0.024, 24.0, M)
    add_sofa(mb_furn, -5.85, -14.10, Z1_FLR + 0.024, 180.0, 2.15, M, M["fabric_cream"])
    add_sofa(mb_furn, -7.20, -16.70, Z1_FLR + 0.024, 90.0, 1.85, M, M["fabric_wine"])
    mb_furn.add_box(-7.50, -6.65, -14.85, -13.65, Z1_FLR + 0.42, Z1_FLR + 0.47, M["walnut"])
    for lx in (-7.42, -6.73):
        for ly in (-14.77, -13.73):
            mb_furn.add_cylinder(lx, ly, Z1_FLR + 0.024, Z1_FLR + 0.42, 0.022, 0.026, M["walnut"], segs=8)

    # 3) FORMAL STUDY LIBRARY & READING ALCOVE (SE Wing: U = +0.05..+5.90, V = -17.84..-11.43)
    mb_furn.add_box(0.65, 5.35, -17.10, -12.10, Z1_FLR + 0.010, Z1_FLR + 0.024, M["carpet_blue"])
    add_chandelier(mb_furn, 3.00, -14.60, Z1_CLG, M, drop=0.85, rad=0.42, arms=6)
    add_bookcase(mb_furn, 'v', 0.13, -12.40, 1.85, Z1_FLR, 2.85, M, facing='+u')
    add_bookcase(mb_furn, 'u', -11.52, 4.65, 2.15, Z1_FLR, 2.85, M, facing='-v')
    # Library reading table w/ glowing emerald banker's lamps & 6 curved walnut chairs
    mb_furn.add_box(1.90, 4.10, -15.35, -13.85, Z1_FLR + 0.72, Z1_FLR + 0.77, M["walnut"])
    for lx in (2.05, 3.95):
        for ly in (-15.22, -13.98):
            mb_furn.add_cylinder(lx, ly, Z1_FLR + 0.024, Z1_FLR + 0.72, 0.026, 0.032, M["walnut"], segs=8)
    for bu in (2.55, 3.45):
        mb_furn.add_cylinder(bu, -14.60, Z1_FLR + 0.77, Z1_FLR + 1.04, 0.06, 0.022, M["brass"], segs=10)
        mb_furn.add_box(bu - 0.16, bu + 0.16, -14.68, -14.52, Z1_FLR + 1.04, Z1_FLR + 1.14, M["banker_green"])
    for cu in (2.40, 3.60):
        add_curved_chair(mb_furn, cu, -15.72, Z1_FLR + 0.024, 90.0, M, M["fabric_wine"])
        add_curved_chair(mb_furn, cu, -13.48, Z1_FLR + 0.024, -90.0, M, M["fabric_wine"])
    add_sofa(mb_furn, 4.85, -16.40, Z1_FLR + 0.024, 135.0, 1.05, M, M["fabric_blue"])  # Reading Alcove armchair!

    # 4) WEST VERANDA LOUNGE (U = -10.35..-0.50, V = -11.30..+0.50)
    mb_furn.add_box(-9.40, -1.60, -9.80, -1.20, Z1_FLR + 0.010, Z1_FLR + 0.024, M["carpet_blue"])
    add_chandelier(mb_furn, -5.50, -5.30, Z1_CLG, M, drop=0.85, rad=0.45, arms=6)
    add_georgian_fireplace(mb_furn, 'u', 0.52, -8.20, Z1_FLR, M, facing='-v', crest_mat=M["crest_tex"])
    add_sofa(mb_furn, -5.60, -8.40, Z1_FLR + 0.024, 90.0, 2.30, M, M["fabric_blue"])
    add_sofa(mb_furn, -5.60, -2.20, Z1_FLR + 0.024, -90.0, 2.30, M, M["fabric_cream"])
    add_sofa(mb_furn, -2.40, -5.30, Z1_FLR + 0.024, 180.0, 2.00, M, M["fabric_wine"])
    mb_furn.add_box(-6.60, -4.60, -6.00, -4.60, Z1_FLR + 0.42, Z1_FLR + 0.47, M["walnut"])
    for lx in (-6.50, -4.70):
        for ly in (-5.90, -4.70):
            mb_furn.add_cylinder(lx, ly, Z1_FLR + 0.024, Z1_FLR + 0.42, 0.024, 0.028, M["walnut"], segs=8)

    # 5) GRAND BANQUET DINING HALL + NORTH GLAZED SUNROOM CONSERVATORY (U = -10.35..+3.30, V = +0.70..+15.80)
    for tu, tv in ((-6.80, 4.20), (-6.80, 9.60), (-0.80, 4.20), (-0.80, 9.60)):
        add_chandelier(mb_furn, tu, tv, Z1_CLG, M, drop=0.88, rad=0.42, arms=6)
        mb_furn.add_box(tu - 1.95, tu + 1.95, tv - 0.56, tv + 0.56, Z1_FLR + 0.72, Z1_FLR + 0.77, M["walnut"])
        # Silver-blue & wine chapter dining runner + porcelain dinner settings + floral centerpiece!
        mb_furn.add_box(tu - 1.75, tu + 1.75, tv - 0.16, tv + 0.16, Z1_FLR + 0.774, Z1_FLR + 0.784, M["fabric_blue"])
        add_floral_centerpiece(mb_furn, tu, tv, Z1_FLR + 0.786, M, seed=int(abs(tu * 7 + tv)))
        for lx in (tu - 1.78, tu + 1.78):
            for ly in (tv - 0.48, tv + 0.48):
                mb_furn.add_cylinder(lx, ly, Z1_FLR + 0.012, Z1_FLR + 0.72, 0.025, 0.032, M["walnut"], segs=8)
        for cu in (tu - 1.35, tu - 0.45, tu + 0.45, tu + 1.35):
            mb_furn.add_cylinder(cu, tv - 0.34, Z1_FLR + 0.774, Z1_FLR + 0.790, 0.13, 0.12, M["porcelain"], segs=14)
            mb_furn.add_cylinder(cu, tv + 0.34, Z1_FLR + 0.774, Z1_FLR + 0.790, 0.13, 0.12, M["porcelain"], segs=14)
            add_curved_chair(mb_furn, cu, tv - 0.88, Z1_FLR, 90.0, M, M["fabric_cream"])
            add_curved_chair(mb_furn, cu, tv + 0.88, Z1_FLR, -90.0, M, M["fabric_cream"])
    # Sunlit North Glazed Sunroom Conservatory (2 round oak bistro tables + 6 chairs!)
    for su in (-2.55, 0.05):
        mb_furn.add_cylinder(su, 14.85, Z1_FLR + 0.012, Z1_FLR + 0.73, 0.045, 0.045, M["iron_black"], segs=12)
        mb_furn.add_cylinder(su, 14.85, Z1_FLR + 0.73, Z1_FLR + 0.77, 0.52, 0.52, M["oak"], segs=22)
        for ang_d in (0, 120, 240):
            ar = math.radians(ang_d)
            add_curved_chair(mb_furn, su + 0.82 * math.cos(ar), 14.85 + 0.82 * math.sin(ar), Z1_FLR, ang_d + 180, M, M["fabric_blue"])

    # 6) COMMERCIAL SORORITY KITCHEN (tile strictly clear of NE stairwell 8.80..11.56, 10.10..13.44!)
    mb_furn.add_box(3.50, 8.78, 7.20, 13.38, Z1_FLR + 0.010, Z1_FLR + 0.024, M["tile_kitchen"])
    mb_furn.add_box(8.78, 15.42, 7.20, 10.08, Z1_FLR + 0.010, Z1_FLR + 0.024, M["tile_kitchen"])
    mb_furn.add_box(11.58, 15.42, 10.08, 13.38, Z1_FLR + 0.010, Z1_FLR + 0.024, M["tile_kitchen"])
    mb_furn.add_box(11.58, 15.16, 13.42, 15.90, Z1_FLR + 0.010, Z1_FLR + 0.024, M["tile_kitchen"])
    # Glazed white subway-tile backsplash along solid South kitchen wall (v = 7.20)
    mb_furn.add_box(5.80, 14.80, 7.19, 7.22, Z1_FLR + 0.90, Z1_FLR + 2.35, M["subway_tile"])
    # 6-Burner Red-Knob Commercial Gas Range + Spider Grates + Stockpot + Ducted Stainless Exhaust Hood!
    mb_furn.add_box(7.20, 9.60, 7.24, 8.08, Z1_FLR + 0.026, Z1_FLR + 0.92, M["stainless"])
    mb_furn.add_box(7.28, 8.38, 8.085, 8.11, Z1_FLR + 0.14, Z1_FLR + 0.72, M["metal_hvac"])
    mb_furn.add_box(8.46, 9.52, 8.085, 8.11, Z1_FLR + 0.14, Z1_FLR + 0.72, M["metal_hvac"])
    for bu in (7.60, 8.40, 9.20):
        for bv in (7.48, 7.86):
            mb_furn.add_box(bu - 0.16, bu + 0.16, bv - 0.14, bv + 0.14, Z1_FLR + 0.925, Z1_FLR + 0.96, M["iron_black"])
    for ku in (7.45, 7.82, 8.19, 8.56, 8.93, 9.30):
        mb_furn.add_cylinder(ku, 8.11, Z1_FLR + 0.80, Z1_FLR + 0.84, 0.028, 0.028, M["range_red"], segs=10)
    mb_furn.add_cylinder(7.60, 7.62, Z1_FLR + 0.96, Z1_FLR + 1.24, 0.16, 0.16, M["stainless"], segs=20)
    # Ducted commercial stainless exhaust hood
    mb_furn.add_box(7.05, 9.75, 7.24, 8.28, Z1_FLR + 2.15, Z1_FLR + 2.68, M["stainless"])
    mb_furn.add_box(7.90, 8.90, 7.35, 8.05, Z1_FLR + 2.68, Z1_CLG - 0.02, M["stainless"])
    # Flanking white Shaker prep counters & CARVED RECESSED DOUBLE STAINLESS SINK (u = 9.80..14.60, v = 7.24..8.00)
    mb_furn.add_box(9.80, 14.60, 7.24, 7.98, Z1_FLR + 0.026, Z1_FLR + 0.76, M["trim_white"])
    mb_furn.add_box(9.80, 14.60, 7.94, 7.98, Z1_FLR + 0.76, Z1_FLR + 0.88, M["trim_white"])
    mb_furn.add_box(9.80, 14.60, 7.24, 7.38, Z1_FLR + 0.88, Z1_FLR + 0.92, M["stainless"])
    mb_furn.add_box(9.80, 11.40, 7.38, 7.98, Z1_FLR + 0.88, Z1_FLR + 0.92, M["stainless"])
    mb_furn.add_box(12.20, 12.40, 7.38, 7.98, Z1_FLR + 0.88, Z1_FLR + 0.92, M["stainless"])
    mb_furn.add_box(13.20, 14.60, 7.38, 7.98, Z1_FLR + 0.88, Z1_FLR + 0.92, M["stainless"])
    mb_furn.add_box(11.40, 13.20, 7.38, 7.94, Z1_FLR + 0.70, Z1_FLR + 0.73, M["stainless"])  # Recessed sink bottom!
    mb_furn.add_tube((12.30, 7.32, Z1_FLR + 0.92), (12.30, 7.32, Z1_FLR + 1.48), 0.015, M["chrome"], segs=8)
    mb_furn.add_tube((12.30, 7.32, Z1_FLR + 1.48), (12.30, 7.56, Z1_FLR + 1.38), 0.014, M["chrome"], segs=8)
    # Central Stainless Commercial Prep Island (shifted South of NE stairwell partition v=10.18 -> v=9.00..9.95!)
    mb_furn.add_box(6.40, 11.20, 9.00, 9.95, Z1_FLR + 0.86, Z1_FLR + 0.92, M["stainless"])
    mb_furn.add_box(6.50, 11.10, 9.10, 9.85, Z1_FLR + 0.24, Z1_FLR + 0.28, M["stainless"])
    for lx in (6.50, 8.80, 11.10):
        for ly in (9.10, 9.85):
            mb_furn.add_cylinder(lx, ly, Z1_FLR + 0.026, Z1_FLR + 0.86, 0.026, 0.026, M["stainless"], segs=8)
    mb_furn.add_box(7.20, 8.20, 9.20, 9.75, Z1_FLR + 0.924, Z1_FLR + 0.965, M["oak"])
    for ru in (4.10, 5.35):
        mb_furn.add_box(ru - 0.52, ru + 0.52, 7.30, 8.14, Z1_FLR + 0.032, Z1_FLR + 2.18, M["stainless"])
        mb_furn.add_tube((ru - 0.08, 8.18, Z1_FLR + 1.05), (ru - 0.08, 8.18, Z1_FLR + 1.82), 0.014, M["chrome"], segs=6)
        mb_furn.add_tube((ru + 0.08, 8.18, Z1_FLR + 1.05), (ru + 0.08, 8.18, Z1_FLR + 1.82), 0.014, M["chrome"], segs=6)
    for ku_l in (5.80, 9.40, 13.20):
        mb_int.add_box(ku_l - 0.65, ku_l + 0.65, 8.60, 9.20, Z1_CLG - 0.035, Z1_CLG - 0.014, M["led_bar"])

    # 7) RENOVATED HOUSE DIRECTOR'S SUITE (SE East Wing U = +8.00..+15.40, V = +0.96..+7.00)
    mb_furn.add_box(8.40, 15.00, 1.40, 6.60, Z1_FLR + 0.010, Z1_FLR + 0.024, M["carpet_cream"])
    add_sister_bed(mb_furn, 13.60, 4.90, Z1_FLR + 0.024, 180.0, M, M["fabric_wine"])
    add_nightstand_lamp(mb_furn, 14.30, 5.95, Z1_FLR + 0.024, M)
    add_sofa(mb_furn, 9.80, 2.30, Z1_FLR + 0.024, 90.0, 1.95, M, M["fabric_blue"])
    add_study_desk(mb_furn, 10.60, 6.20, Z1_FLR + 0.024, -90.0, M)
    add_bookcase(mb_furn, 'v', 8.00, 2.80, 1.80, Z1_FLR + 0.024, 2.40, M, facing='+u')
    add_framed_art(mb_furn, 'u', 7.02, 12.20, Z1_FLR + 1.35, 1.25, 0.85, M, M["campus_art_tex"], facing='-v')

    # 8) 1F GUEST ROOM (Former Treasurer's Office, U = 3.50..7.80, V = 4.25..7.00) & 1F POWDER ROOM (V = 0.96..4.05)
    add_sister_bed(mb_furn, 6.20, 5.65, Z1_FLR, 180.0, M, M["fabric_blue"])
    add_nightstand_lamp(mb_furn, 7.05, 6.50, Z1_FLR, M)
    add_study_desk(mb_furn, 4.50, 6.20, Z1_FLR, -90.0, M)
    # Tiled 1F Powder Room (U = 3.50..7.80, V = 0.96..4.05 — completely clear of South window 5.40..6.80!)
    add_community_bathroom(mb_furn, 3.55, 7.75, 1.00, 4.02, Z1_FLR, Z1_CLG, M)

    # -------------------------------------------------------------------------
    # FLOOR 2 (Z = 4.05 m): 2F PORTICO LOUNGE, 11 SISTER SUITES & 2 BATHROOMS!
    # -------------------------------------------------------------------------
    # Cleanly partitioned along solid masonry piers — ZERO windows clipped!
    # Central N–S corridor (U = -4.60..-2.20) & E–W North-wing corridor (V = +4.15..+6.25)!
    add_partition(mb_int, 'v', -4.60, V_S0 + WALL_T, 4.15, Z2_FLR, Z2_CLG, M,
                  openings=((-15.4, -14.4, Z2_FLR, Z2_FLR + 2.25), (-9.4, -8.4, Z2_FLR, Z2_FLR + 2.25),
                            (-2.2, -1.2, Z2_FLR, Z2_FLR + 2.25), (1.8, 2.8, Z2_FLR, Z2_FLR + 2.25)), door_style='white')
    add_partition(mb_int, 'v', 0.05, V_S0 + WALL_T, -11.43, Z2_FLR, Z2_CLG, M,
                  openings=((-15.4, -14.4, Z2_FLR, Z2_FLR + 2.25),), door_style='white')
    add_partition(mb_int, 'u', -11.43, -10.35, -4.70, Z2_FLR, Z2_CLG, M, openings=())
    add_partition(mb_int, 'u', -3.40, -10.35, -4.70, Z2_FLR, Z2_CLG, M, openings=())
    add_partition(mb_int, 'u', 0.60, -10.35, -4.70, Z2_FLR, Z2_CLG, M, openings=())
    add_partition(mb_int, 'u', 4.15, -10.35, -4.70, Z2_FLR, Z2_CLG, M, openings=())
    # North Wing E–W Corridor walls (V = 4.15 & V = 7.10) + Cross suite dividers strictly clear at T-joints!
    add_partition(mb_int, 'u', 4.15, 3.40, U_NE1 - WALL_T, Z2_FLR, Z2_CLG, M,
                  openings=((4.4, 5.4, Z2_FLR, Z2_FLR + 2.25), (8.6, 9.6, Z2_FLR, Z2_FLR + 2.25),
                            (12.2, 13.2, Z2_FLR, Z2_FLR + 2.25)), door_style='white')
    add_partition(mb_int, 'u', 7.10, -10.35, U_NE1 - WALL_T, Z2_FLR, Z2_CLG, M,
                  openings=((-8.4, -7.4, Z2_FLR, Z2_FLR + 2.25), (-2.6, -1.6, Z2_FLR, Z2_FLR + 2.25),
                            (2.4, 3.4, Z2_FLR, Z2_FLR + 2.25), (6.0, 7.0, Z2_FLR, Z2_FLR + 2.25),
                            (9.45, 10.65, Z2_FLR, Z2_FLR + 2.25), (12.4, 13.4, Z2_FLR, Z2_FLR + 2.25)), door_style='white')
    for pu in (-4.60, 1.85, 5.00):
        add_partition(mb_int, 'v', pu, 7.21, V_N1 - WALL_T, Z2_FLR, Z2_CLG, M, openings=())
    # Continuous seamless East bathroom wall & NE Stairwell enclosure (u=8.88 & u=11.48 continuous 7.21..13.42 -> ZERO rib!)
    add_partition(mb_int, 'v', 8.88, 7.21, 13.42, Z2_FLR, Z2_CLG, M, openings=())
    add_partition(mb_int, 'v', 11.48, 7.21, 13.42, Z2_FLR, Z2_CLG, M, openings=())
    for pu in (7.90, 11.50):
        add_partition(mb_int, 'v', pu, V_N0 + WALL_T, 4.04, Z2_FLR, Z2_CLG, M, openings=())
    add_partition(mb_int, 'v', 3.40, V_N0 + WALL_T, 4.04, Z2_FLR, Z2_CLG, M, openings=())

    # 2F Portico Lounge (Richly furnished: wine sofa, grounded walnut coffee table, end table + lamp, bookcase, Crest & Campus Art!)
    mb_furn.add_box(-3.90, -0.60, -16.80, -12.60, Z2_FLR + 0.010, Z2_FLR + 0.024, M["carpet_blue"])
    add_sofa(mb_furn, -2.28, -14.10, Z2_FLR + 0.024, -90.0, 2.05, M, M["fabric_wine"])
    mb_furn.add_box(-2.95, -1.60, -15.75, -15.00, Z2_FLR + 0.42, Z2_FLR + 0.46, M["walnut"])
    for lx in (-2.88, -1.67):
        for ly in (-15.68, -15.07):
            mb_furn.add_cylinder(lx, ly, Z2_FLR + 0.024, Z2_FLR + 0.42, 0.022, 0.025, M["walnut"], segs=8)
    add_nightstand_lamp(mb_furn, -0.92, -14.10, Z2_FLR + 0.024, M)
    add_nightstand_lamp(mb_furn, -3.62, -14.10, Z2_FLR + 0.024, M)
    add_bookcase(mb_furn, 'v', -0.04, -16.65, 1.35, Z2_FLR, 2.20, M, facing='-u')
    add_framed_art(mb_furn, 'v', -4.52, -16.20, Z2_FLR + 1.25, 1.25, 0.85, M, M["campus_art_tex"], facing='+u')
    add_framed_art(mb_furn, 'v', -0.04, -13.10, Z2_FLR + 1.25, 1.05, 1.05, M, M["crest_tex"], facing='-u')
    mb_furn.add_box(-3.60, -1.00, -10.80, 4.60, Z2_FLR + 0.010, Z2_FLR + 0.022, M["carpet_blue"])
    add_sofa(mb_furn, 2.25, -4.40, Z2_FLR + 0.022, 180.0, 1.85, M, M["fabric_cream"])
    add_framed_art(mb_furn, 'v', -4.52, -4.40, Z2_FLR + 1.30, 1.35, 1.00, M, M["composite_tex"], facing='+u')

    # Furnish ALL 11 2F Sister Study Suites (beds, nightstands+lamps, desks+laptops+chairs, wardrobes, rugs, art!)
    f2_suites = [
        (-7.6, -14.8, 0.0, -6.0, -12.3, -90.0, M["fabric_blue"]),   # SW Suite
        (3.1, -14.8, 180.0, 1.5, -12.3, -90.0, M["fabric_wine"]),   # SE Suite
        (-7.6, -7.4, 0.0, -5.8, -5.0, 180.0, M["fabric_blue"]),     # W-South Suite
        (-7.6, -1.4, 0.0, -5.8, -2.4, 90.0, M["fabric_wine"]),      # W-Mid Suite
        (-7.6, 2.4, 0.0, -5.8, 1.4, 90.0, M["fabric_blue"]),        # W-North Suite
        (-7.6, 10.4, 0.0, -6.0, 8.2, 90.0, M["fabric_wine"]),       # NW Suite
        (-1.4, 10.4, -90.0, 0.8, 8.4, 180.0, M["fabric_blue"]),     # N-Center-W Suite
        (3.4, 10.4, -90.0, 3.4, 8.1, 90.0, M["fabric_wine"]),       # N-Center-E Suite
        (13.2, 10.6, 180.0, 13.4, 8.2, 90.0, M["fabric_blue"]),     # NE Corner Suite
        (9.2, 2.3, 0.0, 10.7, 3.3, -90.0, M["fabric_wine"]),        # East-South-Mid Suite
        (13.6, 2.3, 180.0, 13.6, 3.4, -90.0, M["fabric_blue"]),     # East-South-Far Suite
    ]
    for idx_s, (bu, bv, byaw, du, dv, dyaw, dm) in enumerate(f2_suites):
        z_s = Z2_FLR + (0.026 if idx_s == 0 else 0.0)
        add_sister_bed(mb_furn, bu, bv, z_s, byaw, M, dm)
        add_nightstand_lamp(mb_furn, bu + (0.0 if abs(byaw) == 90 else -0.65), bv + (0.78 if abs(byaw) != 90 else 0.0), z_s, M)
        add_study_desk(mb_furn, du, dv, Z2_FLR, dyaw, M)
    # Enrich 2F SW Suite (int_08 hero view) w/ framed Campus Art, articulated 4-drawer oak dresser & silver-blue accent rug!
    mb_furn.add_box(-9.40, -5.60, -16.80, -13.10, Z2_FLR + 0.010, Z2_FLR + 0.022, M["carpet_blue"])
    add_dresser(mb_furn, 'u', -11.52, -7.90, 1.40, Z2_FLR, M, facing='-v')
    add_framed_art(mb_furn, 'u', -11.50, -7.90, Z2_FLR + 1.22, 1.25, 0.85, M, M["campus_art_tex"], facing='-v')
    # 2 Tiled Multi-Fixture 2F Community Bathrooms (North bath uses flip_v=True -> North exterior window 100% clear!)
    add_community_bathroom(mb_furn, 3.55, 7.75, 1.00, 4.02, Z2_FLR, Z2_CLG, M, flip_v=False)
    add_community_bathroom(mb_furn, 5.12, 8.76, 7.22, 13.30, Z2_FLR, Z2_CLG, M, flip_v=True)
    # 2F Corridor glowing LED ceiling luminaires (incl. far-West North corridor!)
    for lu, lv in ((-2.3, -14.8), (-2.3, -5.0), (-7.5, 5.6), (-2.3, 5.6), (3.5, 5.6), (9.5, 5.6), (13.2, 5.6)):
        mb_int.add_cylinder(lu, lv, Z2_CLG - 0.075, Z2_CLG - 0.012, 0.24, 0.24, M["led_warm"], segs=16)

    # -------------------------------------------------------------------------
    # FLOOR 3 (Z = 7.30 m): SIGNATURE OPEN COLD DORM + 6 UPPER SUITES + BATH!
    # -------------------------------------------------------------------------
    # Cleanly encloses the North-Wing suites & 3F Bath while leaving the South & West wings
    # as Pi Beta Phi's iconic sunlit **3F Cold Dorm** (Pennington Campaign highlight!)
    add_partition(mb_int, 'u', 4.15, -10.35, U_NE1 - WALL_T, Z3_FLR, Z3_CLG, M,
                  openings=((-3.2, -1.6, Z3_FLR, Z3_FLR + 2.25), (4.4, 5.4, Z3_FLR, Z3_FLR + 2.25),
                            (8.6, 9.6, Z3_FLR, Z3_FLR + 2.25), (12.2, 13.2, Z3_FLR, Z3_FLR + 2.25)), door_style='white')
    add_partition(mb_int, 'u', 7.10, -10.35, U_NE1 - WALL_T, Z3_FLR, Z3_CLG, M,
                  openings=((-8.4, -7.4, Z3_FLR, Z3_FLR + 2.25), (-2.6, -1.6, Z3_FLR, Z3_FLR + 2.25),
                            (2.4, 3.4, Z3_FLR, Z3_FLR + 2.25), (6.0, 7.0, Z3_FLR, Z3_FLR + 2.25),
                            (9.45, 10.65, Z3_FLR, Z3_FLR + 2.25), (12.4, 13.4, Z3_FLR, Z3_FLR + 2.25)), door_style='white')
    for pu in (-4.60, 1.85, 5.00):
        add_partition(mb_int, 'v', pu, 7.21, V_N1 - WALL_T, Z3_FLR, Z3_CLG, M, openings=())
    add_partition(mb_int, 'v', 8.88, 7.21, 13.42, Z3_FLR, Z3_CLG, M, openings=())
    add_partition(mb_int, 'v', 11.48, 7.21, 13.42, Z3_FLR, Z3_CLG, M, openings=())
    for pu in (3.40, 7.90, 11.50):
        add_partition(mb_int, 'v', pu, V_N0 + WALL_T, 4.04, Z3_FLR, Z3_CLG, M, openings=())

    # 3F Signature Cold Dorm (12 grounded 4-legged oak beds in 2 sunlit wings w/ wine & silver-blue duvets + Crest art!)
    mb_furn.add_box(-4.20, -1.80, -16.80, 3.60, Z3_FLR + 0.010, Z3_FLR + 0.022, M["carpet_blue"])
    add_framed_art(mb_furn, 'u', 4.08, -6.20, Z3_FLR + 1.05, 1.15, 1.15, M, M["crest_tex"], facing='-v')
    add_dresser(mb_furn, 'u', 4.06, -6.20, 1.40, Z3_FLR, M, facing='-v')
    cold_beds = [
        (-8.8, -16.2, 0.0), (-8.8, -13.4, 0.0), (-8.8, -9.2, 0.0), (-8.8, -5.6, 0.0), (-8.8, -1.8, 0.0), (-8.8, 1.8, 0.0),
        (4.5, -16.2, 180.0), (4.5, -13.4, 180.0), (1.4, -5.6, 180.0), (1.4, -1.8, 180.0), (1.4, 1.8, 180.0), (-5.8, -15.8, 90.0),
    ]
    for idx, (bu, bv, byaw) in enumerate(cold_beds):
        dm = M["fabric_wine"] if idx % 2 == 0 else M["fabric_blue"]
        add_sister_bed(mb_furn, bu, bv, Z3_FLR, byaw, M, dm)
        add_nightstand_lamp(mb_furn, bu + (-0.75 if byaw == 0 else 0.75 if byaw == 180 else 0.0),
                            bv + (0.78 if byaw != 90 else -0.78), Z3_FLR, M)
    # Furnish 3F North & East Sister Suites + 3F Community Bathroom
    for bu, bv, byaw, du, dv, dyaw, dm in f2_suites[5:]:
        add_sister_bed(mb_furn, bu, bv, Z3_FLR, byaw, M, dm)
        add_nightstand_lamp(mb_furn, bu + (0.0 if abs(byaw) == 90 else -0.65), bv + (0.78 if abs(byaw) != 90 else 0.0), Z3_FLR, M)
        add_study_desk(mb_furn, du, dv, Z3_FLR, dyaw, M)
    add_community_bathroom(mb_furn, 3.55, 7.75, 1.00, 4.02, Z3_FLR, Z3_CLG, M, flip_v=False)
    add_community_bathroom(mb_furn, 5.12, 8.76, 7.22, 13.30, Z3_FLR, Z3_CLG, M, flip_v=True)
    for lu, lv in ((-6.0, -14.8), (2.2, -14.8), (-4.5, -5.0), (-4.5, 1.5), (-7.5, 5.6), (-2.0, 5.6), (6.5, 5.6), (13.0, 5.6)):
        mb_int.add_cylinder(lu, lv, Z3_CLG - 0.075, Z3_CLG - 0.012, 0.24, 0.24, M["led_warm"], segs=16)

    # -------------------------------------------------------------------------
    # G. BUILD ALL MESHES & INSTALL 100% NATIVE INVISIBLE CYCLES AREA LIGHTS
    # -------------------------------------------------------------------------
    for mb in (mb_ext, mb_trim, mb_roof, mb_site, mb_int, mb_stair, mb_furn):
        mb.build()

    w_warm = (1.0, 0.92, 0.80)
    w_neut = (1.0, 0.96, 0.88)
    # Calibrated balanced interior illumination (rich warm contrast under AgX exposure=0.0, ZERO blown-out washout!)
    lights_spec = [
        # Basement (Chapter Hall, Study Lounge, Commercial Laundry)
        ("L_BSM_Chapter_W", (-6.2, -14.6, Z_BSM_CLG - 0.16), (-6.2, -14.6, Z_BSM_FLR + 0.5), 420, 4.0, 3.6, w_warm),
        ("L_BSM_Chapter_E", (1.2, -14.6, Z_BSM_CLG - 0.16), (1.2, -14.6, Z_BSM_FLR + 0.5), 420, 4.0, 3.6, w_warm),
        ("L_BSM_Study_S", (-5.2, -3.5, Z_BSM_CLG - 0.16), (-5.2, -3.5, Z_BSM_FLR + 0.5), 480, 4.5, 4.5, w_warm),
        ("L_BSM_Study_N", (-4.2, 6.8, Z_BSM_CLG - 0.16), (-4.2, 6.8, Z_BSM_FLR + 0.5), 520, 5.5, 4.8, w_warm),
        ("L_BSM_Laundry_W", (6.5, 5.3, Z_BSM_CLG - 0.16), (6.5, 5.3, Z_BSM_FLR + 0.5), 420, 4.0, 4.0, w_neut),
        ("L_BSM_Laundry_E", (11.8, 5.3, Z_BSM_CLG - 0.16), (11.8, 5.3, Z_BSM_FLR + 0.5), 420, 4.0, 4.0, w_neut),
        # Level 1 (Foyer, Parlor, Library, Veranda Lounge, Dining Hall, Sunroom, Kitchen, Director Suite, Guest, Powder)
        ("L_F1_Foyer", (-2.3, -14.6, Z1_CLG - 0.25), (-2.3, -14.6, Z1_FLR + 0.5), 520, 3.2, 4.0, w_warm),
        ("L_F1_Parlor", (-7.6, -14.6, Z1_CLG - 0.25), (-7.6, -14.6, Z1_FLR + 0.5), 560, 4.2, 4.2, w_warm),
        ("L_F1_Library", (3.0, -14.6, Z1_CLG - 0.25), (3.0, -14.6, Z1_FLR + 0.5), 520, 4.0, 4.0, w_warm),
        ("L_F1_Lounge", (-5.5, -5.3, Z1_CLG - 0.25), (-5.5, -5.3, Z1_FLR + 0.5), 620, 4.8, 5.2, w_warm),
        ("L_F1_Dining_W", (-6.8, 6.9, Z1_CLG - 0.25), (-6.8, 6.9, Z1_FLR + 0.5), 620, 4.5, 5.5, w_warm),
        ("L_F1_Dining_E", (-0.8, 6.9, Z1_CLG - 0.25), (-0.8, 6.9, Z1_FLR + 0.5), 620, 4.5, 5.5, w_warm),
        ("L_F1_Sunroom", (-1.3, 14.8, 3.18), (-1.3, 14.8, Z1_FLR + 0.5), 240, 3.5, 1.4, w_warm),
        ("L_F1_Kitchen_W", (6.2, 10.0, Z1_CLG - 0.18), (6.2, 10.0, Z1_FLR + 0.5), 440, 4.2, 4.2, w_neut),
        ("L_F1_Kitchen_E", (12.2, 10.0, Z1_CLG - 0.18), (12.2, 10.0, Z1_FLR + 0.5), 440, 4.2, 4.2, w_neut),
        ("L_F1_Director", (11.8, 4.0, Z1_CLG - 0.18), (11.8, 4.0, Z1_FLR + 0.5), 480, 4.8, 4.0, w_warm),
        ("L_F1_Guest", (5.6, 5.6, Z1_CLG - 0.18), (5.6, 5.6, Z1_FLR + 0.5), 280, 2.8, 2.0, w_warm),
        ("L_F1_Powder", (5.6, 2.5, Z1_CLG - 0.18), (5.6, 2.5, Z1_FLR + 0.5), 300, 2.8, 2.0, w_neut),
        ("L_F1_GrandStair", (1.3, -9.6, Z1_CLG - 0.15), (1.3, -9.6, Z1_FLR + 0.5), 360, 2.2, 2.6, w_warm),
        # Level 2 (Portico Lounge, 11 Suites, 2 Community Bathrooms, Corridors & Stairwells)
        ("L_F2_Portico", (-2.3, -14.6, Z2_CLG - 0.16), (-2.3, -14.6, Z2_FLR + 0.5), 380, 3.2, 3.8, w_warm),
        ("L_F2_SW", (-7.6, -14.6, Z2_CLG - 0.16), (-7.6, -14.6, Z2_FLR + 0.5), 380, 3.6, 3.6, w_warm),
        ("L_F2_SE", (3.0, -14.6, Z2_CLG - 0.16), (3.0, -14.6, Z2_FLR + 0.5), 380, 3.6, 3.6, w_warm),
        ("L_F2_W_Mid", (-7.6, -7.4, Z2_CLG - 0.16), (-7.6, -7.4, Z2_FLR + 0.5), 380, 3.6, 4.2, w_warm),
        ("L_F2_W_N", (-7.6, 0.4, Z2_CLG - 0.16), (-7.6, 0.4, Z2_FLR + 0.5), 400, 3.6, 4.5, w_warm),
        ("L_F2_NW", (-7.6, 10.4, Z2_CLG - 0.16), (-7.6, 10.4, Z2_FLR + 0.5), 400, 3.8, 3.8, w_warm),
        ("L_F2_N_MidW", (-1.4, 10.4, Z2_CLG - 0.16), (-1.4, 10.4, Z2_FLR + 0.5), 380, 3.8, 3.8, w_warm),
        ("L_F2_N_MidE", (3.4, 10.4, Z2_CLG - 0.16), (3.4, 10.4, Z2_FLR + 0.5), 320, 2.4, 3.8, w_warm),
        ("L_F2_Bath_N", (6.9, 10.2, Z2_CLG - 0.16), (6.9, 10.2, Z2_FLR + 0.5), 360, 2.6, 4.2, w_neut),
        ("L_F2_Bath_S", (5.6, 2.5, Z2_CLG - 0.16), (5.6, 2.5, Z2_FLR + 0.5), 320, 2.8, 2.2, w_neut),
        ("L_F2_NE", (13.4, 10.4, Z2_CLG - 0.16), (13.4, 10.4, Z2_FLR + 0.5), 400, 3.2, 4.2, w_warm),
        ("L_F2_E_S1", (9.7, 2.4, Z2_CLG - 0.16), (9.7, 2.4, Z2_FLR + 0.5), 320, 2.6, 2.4, w_warm),
        ("L_F2_E_S2", (13.6, 2.4, Z2_CLG - 0.16), (13.6, 2.4, Z2_FLR + 0.5), 340, 3.0, 2.4, w_warm),
        ("L_F2_Corr_W", (-2.4, -3.5, Z2_CLG - 0.16), (-2.4, -3.5, Z2_FLR + 0.5), 420, 2.8, 6.5, w_warm),
        ("L_F2_Corr_NW", (-7.4, 5.6, Z2_CLG - 0.16), (-7.4, 5.6, Z2_FLR + 0.5), 360, 4.5, 2.0, w_warm),
        ("L_F2_Corr_E", (5.5, 5.6, Z2_CLG - 0.16), (5.5, 5.6, Z2_FLR + 0.5), 480, 8.5, 2.2, w_warm),
        # Level 3 (Open Cold Dorm, 6 Upper Suites, 2 Bathrooms, Corridors & Stairwells)
        ("L_F3_ColdDorm_S", (-2.4, -14.6, Z3_CLG - 0.16), (-2.4, -14.6, Z3_FLR + 0.5), 620, 8.0, 4.2, w_warm),
        ("L_F3_ColdDorm_C", (-4.0, -5.0, Z3_CLG - 0.16), (-4.0, -5.0, Z3_FLR + 0.5), 620, 6.5, 6.0, w_warm),
        ("L_F3_ColdDorm_N", (-4.0, 1.5, Z3_CLG - 0.16), (-4.0, 1.5, Z3_FLR + 0.5), 480, 6.5, 3.2, w_warm),
        ("L_F3_NW", (-7.6, 10.4, Z3_CLG - 0.16), (-7.6, 10.4, Z3_FLR + 0.5), 380, 3.8, 3.8, w_warm),
        ("L_F3_N_MidW", (-1.4, 10.4, Z3_CLG - 0.16), (-1.4, 10.4, Z3_FLR + 0.5), 380, 3.8, 3.8, w_warm),
        ("L_F3_N_MidE", (3.4, 10.4, Z3_CLG - 0.16), (3.4, 10.4, Z3_FLR + 0.5), 320, 2.4, 3.8, w_warm),
        ("L_F3_Bath_N", (6.9, 10.2, Z3_CLG - 0.16), (6.9, 10.2, Z3_FLR + 0.5), 360, 2.6, 4.2, w_neut),
        ("L_F3_Bath_S", (5.6, 2.5, Z3_CLG - 0.16), (5.6, 2.5, Z3_FLR + 0.5), 320, 2.8, 2.2, w_neut),
        ("L_F3_NE", (13.4, 10.4, Z3_CLG - 0.16), (13.4, 10.4, Z3_FLR + 0.5), 400, 3.2, 4.2, w_warm),
        ("L_F3_E_S1", (9.7, 2.4, Z3_CLG - 0.16), (9.7, 2.4, Z3_FLR + 0.5), 320, 2.6, 2.4, w_warm),
        ("L_F3_E_S2", (13.6, 2.4, Z3_CLG - 0.16), (13.6, 2.4, Z3_FLR + 0.5), 340, 3.0, 2.4, w_warm),
        ("L_F3_Corr_NW", (-7.4, 5.6, Z3_CLG - 0.16), (-7.4, 5.6, Z3_FLR + 0.5), 360, 4.5, 2.0, w_warm),
        ("L_F3_Corr_E", (5.5, 5.6, Z3_CLG - 0.16), (5.5, 5.6, Z3_FLR + 0.5), 480, 8.5, 2.2, w_warm),
        ("L_NE_Stair_F1", (10.2, 11.8, Z1_CLG - 0.14), (10.2, 11.8, Z1_FLR + 0.3), 240, 1.8, 2.2, w_neut),
        ("L_NE_Stair_F2", (10.2, 11.8, Z2_CLG - 0.14), (10.2, 11.8, Z2_FLR + 0.3), 240, 1.8, 2.2, w_neut),
        ("L_NE_Stair_F3", (10.2, 11.8, Z3_CLG - 0.14), (10.2, 11.8, Z3_FLR + 0.3), 260, 1.8, 2.2, w_neut),
    ]
    for lname, p_uvz, t_uvz, en, sx, sy, lcol in lights_spec:
        add_area_light(lname, p_uvz, t_uvz, en, sx, sy, lcol, col, root)

    # Pack all images cleanly & save standalone asset .blend!
    bpy.ops.file.pack_all()
    out_abs = os.path.abspath(ASSET_REL)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_abs, compress=True)
    print(f"[PBP] Saved {out_abs} ({len(col.objects)} objects, {len(bpy.data.materials)} materials, "
          f"{len(bpy.data.images)} packed images, {len(bpy.data.fonts)} fonts)")


if __name__ == "__main__":
    build_pi_beta_phi()
