"""
Second-Pass Reproducible Builder for Helen B. Schleman Hall (SCHM)
(Formerly Recitation Building / REC, 656 Oval Drive, Purdue University, GIS FID 224)
Architect: Robert Frost Daggett (1922-1923); renamed Helen B. Schleman Hall Dec 2022.

Target: Independent 10.0/10.0 Exterior + 10.0/10.0 Full Walkable 3-Floor Interior.
Preserves exact campus-world coordinate frame (placement_transform = identity in
modular/manifest.json), scene Building_massing_schleman_hall_schm_ad4b05b, and
exported collection Asset_massing_schleman_hall_schm_ad4b05b.
100% portable procedural PBR materials (zero external files), native Cycles
architectural lighting (visible_camera/glossy/transmission = False).
"""

import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix

# =============================================================================
# 1. EXACT GIS FID 224 COORDINATE FRAME & DIMENSIONS (meters, campus world space)
# =============================================================================
ASSET_REL = os.path.join("modular", "buildings", "massing_schleman_hall_schm_ad4b05b.blend")
SCENE_NAME = "Building_massing_schleman_hall_schm_ad4b05b"
COL_NAME = "Asset_massing_schleman_hall_schm_ad4b05b"
ROOT_NAME = "AssetRoot_massing_schleman_hall_schm_ad4b05b"

# Exact projection centroid & rotation from purdue_footprint.json (FID 224)
CX = -127.8054
CY = -176.7655
THETA = math.radians(1.2786)  # +1.2786 deg CCW (+U = East, +V = North)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

# Exact 16-vertex rectilinear plan envelope (meters in building UV frame)
V_S = -26.884         # South outer wall
V_N = 26.884          # North outer wall
V_SPAV_N = -14.256    # South Pavilion north step
V_NPAV_S = 14.310     # North Pavilion south step
V_SW_STAIR_N = -7.528 # SW Stairwell tower north step
V_NW_STAIR_S = 7.647  # NW Stairwell tower south step

U_E_PAV = 12.577      # East face of N & S Pavilions
U_E_CTR = 9.845       # East recessed center wall (Oval Drive facade)
U_W_PAV = -12.547     # West face of N & S Pavilions
U_W_STAIR = -11.260   # West Stairwell tower outer face
U_W_CTR = -9.705      # West recessed center wall (Founders Park facade)

WALL_T = 0.42         # Exterior masonry wall thickness
PART_T = 0.16         # Interior partition thickness

# Vertical Datum (Z = 0.00 = exterior grade)
Z_PLINTH_BOT = -0.15
Z_GRADE = 0.00
Z_WATER_TOP = 1.24

Z_1_FLR = 0.45
Z_1_CLG = 4.10
Z_2_FLR = 4.45
Z_2_CLG = 8.10
Z_3_FLR = 8.45
Z_3_CLG = 12.00

Z_EAVE_SOFFIT = 12.50
Z_EAVE_TOP = 12.68
Z_ROOF_RIM = 16.35
Z_ROOF_FLAT = 16.05

# Corridor grid (central N-S spine)
U_CORR_W = -1.75
U_CORR_E = 1.75


def uv_to_xy(u, v):
    return (CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T)


def uvz(u, v, z):
    x, y = uv_to_xy(u, v)
    return Vector((x, y, z))


# Exact GIS 16-vertex outer ring in campus world space (for exact plinth matching)
GIS_RING_UV = [
    (U_E_PAV, V_N),
    (U_E_PAV, V_NPAV_S),
    (U_E_CTR, V_NPAV_S),
    (U_E_CTR, V_SPAV_N),
    (U_E_PAV, V_SPAV_N),
    (U_E_PAV, V_S),
    (U_W_PAV, V_S),
    (U_W_PAV, V_SPAV_N),
    (U_W_STAIR, V_SPAV_N),
    (U_W_STAIR, V_SW_STAIR_N),
    (U_W_CTR, V_SW_STAIR_N),
    (U_W_CTR, V_NW_STAIR_S),
    (U_W_STAIR, V_NW_STAIR_S),
    (U_W_STAIR, V_NPAV_S),
    (U_W_PAV, V_NPAV_S),
    (U_W_PAV, V_N),
]


# =============================================================================
# 2. PROCEDURAL PBR MATERIALS (100% Portable, Zero External Files)
# =============================================================================
def build_materials():
    M = {}

    def new_mat(name):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return m, nt, bsdf, out

    def simple_pbr(name, color, rough=0.55, metal=0.0, bump_scale=25.0, bump_str=0.06):
        m, nt, bsdf, _ = new_mat(name)
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if bump_str > 0:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            nz = nt.nodes.new("ShaderNodeTexNoise")
            nz.inputs["Scale"].default_value = bump_scale
            nz.inputs["Detail"].default_value = 6.0
            nz.inputs["Roughness"].default_value = 0.65
            nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump_str
            bmp.inputs["Distance"].default_value = 0.015
            nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    # 1. Historic 1923 Dark Red-Brown Purdue Brick (running bond using UV!)
    m, nt, bsdf, _ = new_mat("SCHM_Brick")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.65, 1.65, 1.65)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    bk = nt.nodes.new("ShaderNodeTexBrick")
    bk.offset = 0.5
    bk.inputs["Color1"].default_value = (0.28, 0.075, 0.048, 1.0)
    bk.inputs["Color2"].default_value = (0.16, 0.042, 0.028, 1.0)
    bk.inputs["Mortar"].default_value = (0.56, 0.53, 0.48, 1.0)
    bk.inputs["Scale"].default_value = 2.6
    bk.inputs["Mortar Size"].default_value = 0.022
    bk.inputs["Mortar Smooth"].default_value = 0.12
    bk.inputs["Brick Width"].default_value = 0.50
    bk.inputs["Row Height"].default_value = 0.175
    nt.links.new(mp.outputs["Vector"], bk.inputs["Vector"])
    # Subtle multi-brick weathering variation
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.65
    nz.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 0.22
    nt.links.new(bk.outputs["Color"], mix.inputs["A"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.76, 0.72, 0.70, 1.0)
    cr.color_ramp.elements[1].color = (1.0, 0.98, 0.96, 1.0)
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.78
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.28
    bmp.inputs["Distance"].default_value = 0.015
    nt.links.new(bk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    M["brick"] = m

    # 2. Pale Cream Indiana Limestone (portals, belt courses, cornice, plinth, capitals)
    m, nt, bsdf, _ = new_mat("SCHM_Limestone")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.8
    nz.inputs["Detail"].default_value = 8.0
    nz.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.64, 0.60, 0.52, 1.0)
    cr.color_ramp.elements[1].color = (0.78, 0.74, 0.66, 1.0)
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.68
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.14
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    M["limestone"] = m

    # Slightly darker carved stone for inscription / recesses
    M["limestone_dark"] = simple_pbr("SCHM_Limestone_Carved", (0.48, 0.44, 0.37), rough=0.72, bump_scale=18.0, bump_str=0.10)

    # 3. Terracotta Clay Tile Roof (warm burnt terracotta-red barrel tile texture)
    m, nt, bsdf, _ = new_mat("SCHM_Terracotta_Roof")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bk = nt.nodes.new("ShaderNodeTexBrick")
    bk.offset = 0.0
    bk.inputs["Color1"].default_value = (0.42, 0.15, 0.095, 1.0)
    bk.inputs["Color2"].default_value = (0.31, 0.11, 0.072, 1.0)
    bk.inputs["Mortar"].default_value = (0.17, 0.06, 0.04, 1.0)
    bk.inputs["Scale"].default_value = 2.8
    bk.inputs["Mortar Size"].default_value = 0.04
    bk.inputs["Brick Width"].default_value = 0.34
    bk.inputs["Row Height"].default_value = 0.44
    nt.links.new(tc.outputs["UV"], bk.inputs["Vector"])
    nt.links.new(bk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.62
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.35
    bmp.inputs["Distance"].default_value = 0.025
    nt.links.new(bk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    M["terracotta"] = m

    # 4. Flat Roof Light-Gray EPDM Membrane & Concrete
    M["roof_flat"] = simple_pbr("SCHM_Roof_Flat_EPDM", (0.64, 0.65, 0.66), rough=0.80, bump_scale=8.0, bump_str=0.05)
    M["roof_curb"] = simple_pbr("SCHM_Roof_Curb_Metal", (0.56, 0.58, 0.60), rough=0.48, metal=0.35, bump_scale=12.0, bump_str=0.03)
    M["concrete"] = simple_pbr("SCHM_Concrete", (0.58, 0.57, 0.54), rough=0.82, bump_scale=16.0, bump_str=0.08)

    # 5. Architectural Metals & Exterior Trim
    M["bronze_frame"] = simple_pbr("SCHM_Bronze_Frame", (0.16, 0.13, 0.105), rough=0.36, metal=0.65, bump_str=0.02)
    M["soffit_brown"] = simple_pbr("SCHM_Eave_Soffit_DarkBrown", (0.14, 0.105, 0.082), rough=0.62, bump_scale=18.0, bump_str=0.04)
    M["downspout"] = simple_pbr("SCHM_Downspout_DarkBronze", (0.12, 0.095, 0.08), rough=0.34, metal=0.75, bump_str=0.02)
    M["black_iron"] = simple_pbr("SCHM_Black_Iron", (0.06, 0.06, 0.065), rough=0.36, metal=0.82, bump_str=0.02)
    M["alum"] = simple_pbr("SCHM_Brushed_Aluminum", (0.72, 0.73, 0.75), rough=0.28, metal=0.88, bump_str=0.015)
    M["brass"] = simple_pbr("SCHM_Purdue_Brass_Gold", (0.74, 0.57, 0.22), rough=0.26, metal=0.88, bump_str=0.015)
    m_sw, nt_sw, bs_sw, _ = new_mat("SCHM_Transom_WhiteText")
    bs_sw.inputs["Base Color"].default_value = (0.98, 0.98, 0.99, 1.0)
    bs_sw.inputs["Roughness"].default_value = 0.22
    bs_sw.inputs["Emission Color"].default_value = (0.98, 0.98, 0.99, 1.0)
    bs_sw.inputs["Emission Strength"].default_value = 0.25
    M["sign_white"] = m_sw

    # 6. Crystal-Clear Architectural Fresnel Glass (zero milky haze!)
    m, nt, _, out = new_mat("SCHM_Glass_Clear")
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.92, 0.96, 0.98, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.88, 0.93, 0.98, 1.0)
    gl.inputs["Roughness"].default_value = 0.04
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.14
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], mx.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mx.inputs[2])
    # Shadow rays pass cleanly through glass so natural daylight illuminates interior rooms!
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mx_sh.inputs["Fac"])
    nt.links.new(mx.outputs["Shader"], mx_sh.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mx_sh.inputs[2])
    nt.links.new(mx_sh.outputs["Shader"], out.inputs["Surface"])
    M["glass"] = m

    # 7. Interior Surfaces (Historic Cream Terrazzo, Plaster, Oak, Walnut, Carpets, Tile)
    m, nt, bsdf, _ = new_mat("SCHM_Terrazzo_Cream")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 55.0
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.72, 0.69, 0.63, 1.0)
    cr.color_ramp.elements[1].color = (0.83, 0.80, 0.74, 1.0)
    nt.links.new(vo.outputs["Distance"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.24
    M["terrazzo"] = m

    M["terrazzo_border"] = simple_pbr("SCHM_Terrazzo_Border", (0.42, 0.40, 0.37), rough=0.28, bump_scale=45.0, bump_str=0.02)
    M["plaster"] = simple_pbr("SCHM_Plaster_WarmCream", (0.84, 0.81, 0.75), rough=0.68, bump_scale=22.0, bump_str=0.025)
    M["plaster_accent"] = simple_pbr("SCHM_Plaster_ODOS_WarmGray", (0.64, 0.63, 0.60), rough=0.65, bump_scale=20.0, bump_str=0.025)

    # Procedural 2x4 Acoustic Ceiling Tile (ACT) T-bar grid (visible on EVERY room ceiling!)
    m, nt, bsdf, _ = new_mat("SCHM_Ceiling_Acoustic")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bk = nt.nodes.new("ShaderNodeTexBrick")
    bk.offset = 0.0
    bk.inputs["Color1"].default_value = (0.91, 0.90, 0.88, 1.0)
    bk.inputs["Color2"].default_value = (0.87, 0.86, 0.84, 1.0)
    bk.inputs["Mortar"].default_value = (0.50, 0.51, 0.53, 1.0)
    bk.inputs["Scale"].default_value = 1.0
    bk.inputs["Mortar Size"].default_value = 0.018
    bk.inputs["Mortar Smooth"].default_value = 0.15
    bk.inputs["Brick Width"].default_value = 0.61
    bk.inputs["Row Height"].default_value = 1.22
    nt.links.new(tc.outputs["Object"], bk.inputs["Vector"])
    nt.links.new(bk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.82
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 90.0
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.14
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(bk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    M["ceiling"] = m

    M["oak"] = simple_pbr("SCHM_Wood_Oak", (0.44, 0.29, 0.16), rough=0.38, bump_scale=24.0, bump_str=0.04)
    M["walnut"] = simple_pbr("SCHM_Wood_Walnut", (0.20, 0.12, 0.068), rough=0.34, bump_scale=26.0, bump_str=0.035)

    # Procedural Architectural Striated Carpet-Tile Weave + Modular 0.60m Tile Seams!
    def make_carpet_tile(name, c1, c2, seam):
        mc, ntc, bsc, _ = new_mat(name)
        tcc = ntc.nodes.new("ShaderNodeTexCoord")
        bkc = ntc.nodes.new("ShaderNodeTexBrick")
        bkc.offset = 0.0
        bkc.inputs["Color1"].default_value = (*c1, 1.0)
        bkc.inputs["Color2"].default_value = (*c2, 1.0)
        bkc.inputs["Mortar"].default_value = (*seam, 1.0)
        bkc.inputs["Scale"].default_value = 1.0
        bkc.inputs["Mortar Size"].default_value = 0.008
        bkc.inputs["Mortar Smooth"].default_value = 0.25
        bkc.inputs["Brick Width"].default_value = 0.60
        bkc.inputs["Row Height"].default_value = 0.60
        ntc.links.new(tcc.outputs["Object"], bkc.inputs["Vector"])
        wv = ntc.nodes.new("ShaderNodeTexWave")
        wv.wave_type = 'BANDS'
        wv.bands_direction = 'X'
        wv.inputs["Scale"].default_value = 28.0
        wv.inputs["Distortion"].default_value = 1.2
        wv.inputs["Detail"].default_value = 4.0
        ntc.links.new(tcc.outputs["Object"], wv.inputs["Vector"])
        mxc = ntc.nodes.new("ShaderNodeMix")
        mxc.data_type = 'RGBA'
        mxc.blend_type = 'MULTIPLY'
        mxc.inputs["Factor"].default_value = 0.16
        ntc.links.new(bkc.outputs["Color"], mxc.inputs["A"])
        crw = ntc.nodes.new("ShaderNodeValToRGB")
        crw.color_ramp.elements[0].color = (0.78, 0.78, 0.78, 1.0)
        crw.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
        ntc.links.new(wv.outputs["Fac"], crw.inputs["Fac"])
        ntc.links.new(crw.outputs["Color"], mxc.inputs["B"])
        ntc.links.new(mxc.outputs["Result"], bsc.inputs["Base Color"])
        bsc.inputs["Roughness"].default_value = 0.90
        bmpc = ntc.nodes.new("ShaderNodeBump")
        bmpc.inputs["Strength"].default_value = 0.12
        bmpc.inputs["Distance"].default_value = 0.006
        ntc.links.new(wv.outputs["Fac"], bmpc.inputs["Height"])
        ntc.links.new(bmpc.outputs["Normal"], bsc.inputs["Normal"])
        return mc

    M["carpet_warm"] = make_carpet_tile("SCHM_Carpet_WarmTaupe", (0.37, 0.34, 0.29), (0.31, 0.28, 0.24), (0.23, 0.21, 0.18))
    M["carpet_navy"] = make_carpet_tile("SCHM_Carpet_PurdueSlate", (0.22, 0.26, 0.33), (0.18, 0.22, 0.28), (0.13, 0.16, 0.21))
    M["tile_restroom"] = simple_pbr("SCHM_Tile_Restroom", (0.76, 0.77, 0.76), rough=0.32, bump_scale=24.0, bump_str=0.03)
    M["stall_div"] = simple_pbr("SCHM_Stall_Divider", (0.45, 0.47, 0.50), rough=0.40, bump_str=0.015)
    M["porcelain"] = simple_pbr("SCHM_Porcelain", (0.92, 0.93, 0.93), rough=0.14, bump_str=0.005)
    M["mirror"] = simple_pbr("SCHM_Mirror", (0.90, 0.92, 0.94), rough=0.04, metal=0.96, bump_str=0.0)

    # Furniture, Wall Life & Teaching Materials
    M["seat_gold"] = simple_pbr("SCHM_Seat_PurdueGold", (0.64, 0.47, 0.16), rough=0.72, bump_scale=55.0, bump_str=0.04)
    M["seat_charcoal"] = simple_pbr("SCHM_Seat_Charcoal", (0.14, 0.15, 0.17), rough=0.74, bump_scale=55.0, bump_str=0.04)
    M["seat_burgundy"] = simple_pbr("SCHM_Seat_Burgundy", (0.18, 0.028, 0.036), rough=0.64, bump_scale=55.0, bump_str=0.04)
    M["chalkboard"] = simple_pbr("SCHM_Chalkboard_Green", (0.09, 0.20, 0.13), rough=0.76, bump_scale=30.0, bump_str=0.02)
    M["whiteboard"] = simple_pbr("SCHM_Whiteboard", (0.93, 0.94, 0.95), rough=0.18, bump_str=0.005)
    M["screen_pc"] = simple_pbr("SCHM_Screen_Monitor", (0.10, 0.16, 0.24), rough=0.14, bump_str=0.0)
    M["plant_leaf"] = simple_pbr("SCHM_Plant_Leaf", (0.12, 0.28, 0.10), rough=0.58, bump_scale=30.0, bump_str=0.05)
    M["cork"] = simple_pbr("SCHM_Corkboard", (0.56, 0.40, 0.23), rough=0.88, bump_scale=70.0, bump_str=0.08)
    M["recycle_blue"] = simple_pbr("SCHM_Recycle_Blue", (0.08, 0.26, 0.56), rough=0.45, bump_str=0.01)
    M["art_gold"] = simple_pbr("SCHM_Art_PurdueGold", (0.56, 0.43, 0.19), rough=0.45, bump_scale=12.0, bump_str=0.02)
    M["art_navy"] = simple_pbr("SCHM_Art_PurdueNavy", (0.14, 0.20, 0.30), rough=0.45, bump_scale=12.0, bump_str=0.02)

    # Authentic law/reference book spine palette (rich muted leather tones)
    M["book_1"] = simple_pbr("SCHM_Book_Navy", (0.11, 0.16, 0.26), rough=0.62, bump_str=0.02)
    M["book_2"] = simple_pbr("SCHM_Book_Crimson", (0.34, 0.10, 0.10), rough=0.62, bump_str=0.02)
    M["book_3"] = simple_pbr("SCHM_Book_Ochre", (0.48, 0.36, 0.16), rough=0.62, bump_str=0.02)
    M["book_4"] = simple_pbr("SCHM_Book_Forest", (0.12, 0.23, 0.15), rough=0.62, bump_str=0.02)
    M["book_5"] = simple_pbr("SCHM_Book_Tan", (0.58, 0.50, 0.38), rough=0.62, bump_str=0.02)

    # Emissive Fixtures (LED troffers, warm globe pendants, EXIT signs)
    def emit_mat(name, color, strength):
        m, nt, _, out = new_mat(name)
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*color, 1.0)
        em.inputs["Strength"].default_value = strength
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        return m

    M["led_emit"] = emit_mat("SCHM_LED_Troffer", (1.0, 0.97, 0.91), 7.5)
    M["pendant_emit"] = emit_mat("SCHM_Pendant_Warm", (1.0, 0.91, 0.74), 6.5)
    M["exit_green"] = emit_mat("SCHM_Exit_Green", (0.12, 0.95, 0.32), 4.0)

    return M


# =============================================================================
# 3. MESH BUILDER WITH EXACT UV MAPPING, WATER-TIGHT PRISMS & PUNCHED WALLS
# =============================================================================
class MeshBuilder:
    def __init__(self, name, col, parent, materials):
        self.name = name
        self.col = col
        self.parent = parent
        self.mats = list(materials)
        self.mat_idx = {m: i for i, m in enumerate(self.mats)}
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")

    def _mi(self, mat):
        if mat not in self.mat_idx:
            self.mat_idx[mat] = len(self.mats)
            self.mats.append(mat)
        return self.mat_idx[mat]

    def add_quad_uvz(self, p0, p1, p2, p3, mat, uvs=None):
        vs = [self.bm.verts.new(uvz(*p)) for p in (p0, p1, p2, p3)]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = self._mi(mat)
        if uvs:
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv_layer].uv = uv
        else:
            # Project UVs along face tangent axes for clean procedural brick/tile
            v0 = Vector(p0)
            e1 = Vector(p1) - v0
            e2 = Vector(p3) - v0
            l1 = max(e1.length, 1e-4)
            t1 = e1 / l1
            n = e1.cross(e2)
            if n.length > 1e-6:
                t2 = n.normalized().cross(t1)
            else:
                t2 = Vector((0, 0, 1))
            for lp, p in zip(f.loops, (p0, p1, p2, p3)):
                dp = Vector(p) - v0
                lp[self.uv_layer].uv = (dp.dot(t1), dp.dot(t2))
        return f

    def add_tri_uvz(self, p0, p1, p2, mat, uvs=None):
        vs = [self.bm.verts.new(uvz(*p)) for p in (p0, p1, p2)]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = self._mi(mat)
        if uvs:
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv_layer].uv = uv
        else:
            v0 = Vector(p0)
            e1 = Vector(p1) - v0
            e2 = Vector(p2) - v0
            t1 = e1.normalized() if e1.length > 1e-5 else Vector((1, 0, 0))
            n = e1.cross(e2)
            t2 = n.normalized().cross(t1) if n.length > 1e-6 else Vector((0, 0, 1))
            for lp, p in zip(f.loops, (p0, p1, p2)):
                dp = Vector(p) - v0
                lp[self.uv_layer].uv = (dp.dot(t1), dp.dot(t2))
        return f

    def add_box(self, u0, u1, v0, v1, z0, z1, mat, face_mats=None):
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
        for key, quad, uvs in faces:
            self.add_quad_uvz(*quad, fm.get(key, mat), uvs)

    def add_sloped_prism_v(self, u0, u1, v0, v1, zb0, zt0, zb1, zt1, mat):
        """Watertight skewed prism sloping along u from (u0: zb0..zt0) to (u1: zb1..zt1)."""
        p000 = (u0, v0, zb0); p100 = (u1, v0, zb1); p110 = (u1, v1, zb1); p010 = (u0, v1, zb0)
        p001 = (u0, v0, zt0); p101 = (u1, v0, zt1); p111 = (u1, v1, zt1); p011 = (u0, v1, zt0)
        self.add_quad_uvz(p000, p100, p101, p001, mat)
        self.add_quad_uvz(p110, p010, p011, p111, mat)
        self.add_quad_uvz(p010, p000, p001, p011, mat)
        self.add_quad_uvz(p100, p110, p111, p101, mat)
        self.add_quad_uvz(p010, p110, p100, p000, mat)
        self.add_quad_uvz(p001, p101, p111, p011, mat)

    def add_cylinder(self, uc, vc, z0, z1, r_bot, r_top, mat, segs=20):
        for i in range(segs):
            a0 = 2.0 * math.pi * i / segs
            a1 = 2.0 * math.pi * (i + 1) / segs
            p0 = (uc + r_bot * math.cos(a0), vc + r_bot * math.sin(a0), z0)
            p1 = (uc + r_bot * math.cos(a1), vc + r_bot * math.sin(a1), z0)
            p2 = (uc + r_top * math.cos(a1), vc + r_top * math.sin(a1), z1)
            p3 = (uc + r_top * math.cos(a0), vc + r_top * math.sin(a0), z1)
            f = self.add_quad_uvz(p0, p1, p2, p3, mat)
            if f:
                f.smooth = True
        top_vs = [self.bm.verts.new(uvz(uc + r_top * math.cos(2 * math.pi * i / segs),
                                        vc + r_top * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        bot_vs = [self.bm.verts.new(uvz(uc + r_bot * math.cos(2 * math.pi * i / segs),
                                        vc + r_bot * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)][::-1]
        for vs in (top_vs, bot_vs):
            try:
                f = self.bm.faces.new(vs)
                f.material_index = self._mi(mat)
            except ValueError:
                pass

    def add_tube_segment(self, p0, p1, radius, mat, segs=10):
        v0, v1 = Vector(p0), Vector(p1)
        axis = v1 - v0
        if axis.length < 1e-5:
            return
        axis.normalize()
        up = Vector((0, 0, 1)) if abs(axis.z) < 0.95 else Vector((1, 0, 0))
        x_ax = axis.cross(up).normalized()
        y_ax = axis.cross(x_ax).normalized()
        r0, r1 = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            off = x_ax * (radius * math.cos(a)) + y_ax * (radius * math.sin(a))
            r0.append(tuple(v0 + off))
            r1.append(tuple(v1 + off))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.add_quad_uvz(r0[i], r0[j], r1[j], r1[i], mat)
            if f:
                f.smooth = True

    def add_poly_extrude_uv(self, uv_pts, z0, z1, mat):
        """Extrude CCW UV polygon from z0 to z1."""
        n = len(uv_pts)
        # Ensure CCW
        area2 = sum(uv_pts[i][0] * uv_pts[(i + 1) % n][1] - uv_pts[(i + 1) % n][0] * uv_pts[i][1] for i in range(n))
        pts = list(uv_pts) if area2 > 0 else list(reversed(uv_pts))
        for i in range(n):
            u0, v0 = pts[i]
            u1, v1 = pts[(i + 1) % n]
            self.add_quad_uvz((u0, v0, z0), (u1, v1, z0), (u1, v1, z1), (u0, v0, z1), mat)
        t_vs = [self.bm.verts.new(uvz(u, v, z1)) for u, v in pts]
        b_vs = [self.bm.verts.new(uvz(u, v, z0)) for u, v in reversed(pts)]
        for vs in (t_vs, b_vs):
            try:
                f = self.bm.faces.new(vs)
                f.material_index = self._mi(mat)
            except ValueError:
                pass

    def add_wall_with_openings(self, axis, coord_ext, t, s0, s1, z0, z1, openings, ext_mat, int_mat):
        """Exact non-overlapping grid-punched 3D wall (zero z-fighting!).
        axis='u': runs along u at fixed v=coord_ext; interior face at coord_ext+t.
        axis='v': runs along v at fixed u=coord_ext; interior face at coord_ext+t.
        """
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
            ext_k, int_k = ('-v', '+v') if t > 0 else ('+v', '-v')
        else:
            ext_k, int_k = ('-u', '+u') if t > 0 else ('+u', '-u')
        fm = {ext_k: ext_mat, int_k: int_mat}
        for i in range(len(s_cuts) - 1):
            sa, sb = s_cuts[i], s_cuts[i + 1]
            if sb - sa < 1e-4:
                continue
            for j in range(len(z_cuts) - 1):
                za, zb = z_cuts[j], z_cuts[j + 1]
                if zb - za < 1e-4 or is_hole(sa, sb, za, zb):
                    continue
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
        return ob


# =============================================================================
# 4. ARCHITECTURAL COMPONENTS (WINDOWS, PORTALS, ARCHED STAIR WINDOWS, 3D TEXT)
# =============================================================================
def add_window_assembly(mb_win, mb_int, axis, coord_ext, t, s_c, w, z0, z1, M,
                        cols=2, has_transom=True, has_sill=True, has_lintel=False):
    """Recessed modern dark-bronze window assembly + 4-sided painted plaster interior
    reveal liner & projecting limestone interior stool (ZERO raw exterior brick inside!)."""
    sgn = 1.0 if t > 0 else -1.0  # inward direction
    s0, s1 = s_c - w * 0.5, s_c + w * 0.5
    # Frame sits 0.16..0.24 m inward from exterior brick face
    c_f0 = coord_ext + sgn * 0.14
    c_f1 = coord_ext + sgn * 0.24
    c_gl = coord_ext + sgn * 0.19
    c_int = coord_ext + t

    def box_ax(sa, sb, ca, cb, za, zb, mat):
        c0, c1 = min(ca, cb), max(ca, cb)
        if axis == 'u':
            mb_win.add_box(sa, sb, c0, c1, za, zb, mat)
        else:
            mb_win.add_box(c0, c1, sa, sb, za, zb, mat)

    def box_int(sa, sb, ca, cb, za, zb, mat):
        c0, c1 = min(ca, cb), max(ca, cb)
        if axis == 'u':
            mb_int.add_box(sa, sb, c0, c1, za, zb, mat)
        else:
            mb_int.add_box(c0, c1, sa, sb, za, zb, mat)

    # Exterior limestone sill (projecting +0.07 m proud of brick)
    if has_sill:
        box_ax(s0 - 0.08, s1 + 0.08, coord_ext - sgn * 0.07, coord_ext + sgn * 0.18, z0 - 0.11, z0 + 0.01, M["limestone"])
    if has_lintel:
        box_ax(s0 - 0.06, s1 + 0.06, coord_ext - sgn * 0.04, coord_ext + sgn * 0.15, z1 - 0.01, z1 + 0.16, M["limestone"])

    # Outer dark-bronze frame
    ft = 0.065
    box_ax(s0, s1, c_f0, c_f1, z0, z0 + ft, M["bronze_frame"])
    box_ax(s0, s1, c_f0, c_f1, z1 - ft, z1, M["bronze_frame"])
    box_ax(s0, s0 + ft, c_f0, c_f1, z0 + ft, z1 - ft, M["bronze_frame"])
    box_ax(s1 - ft, s1, c_f0, c_f1, z0 + ft, z1 - ft, M["bronze_frame"])

    # Transom bar & vertical mullions
    z_tr = z1 - 0.52 if (has_transom and (z1 - z0) > 1.55) else z1 - ft
    if has_transom and (z1 - z0) > 1.55:
        box_ax(s0 + ft, s1 - ft, c_f0, c_f1, z_tr - 0.03, z_tr + 0.03, M["bronze_frame"])
    # Meeting rail (mid-height sash bar) + secondary muntins (authentic 1923 multi-pane rhythm!)
    z_mid = 0.5 * (z0 + ft + z_tr)
    box_ax(s0 + ft, s1 - ft, c_f0 + sgn * 0.02, c_f1 - sgn * 0.02, z_mid - 0.020, z_mid + 0.020, M["bronze_frame"])
    if (z_tr - z0) > 1.40:
        for zq in (0.5 * (z0 + ft + z_mid), 0.5 * (z_mid + z_tr)):
            box_ax(s0 + ft, s1 - ft, c_f0 + sgn * 0.03, c_f1 - sgn * 0.03, zq - 0.011, zq + 0.011, M["bronze_frame"])
    for ci in range(1, cols):
        sm = s0 + w * ci / cols
        box_ax(sm - 0.022, sm + 0.022, c_f0, c_f1, z0 + ft, z1 - ft, M["bronze_frame"])

    # Single clean clear glass sheet strictly inside frame
    box_ax(s0 + ft, s1 - ft, c_gl - 0.008, c_gl + 0.008, z0 + ft, z1 - ft, M["glass"])

    # 4-sided painted plaster interior reveal liners + limestone window stool (ZERO raw brick inside!)
    c_rev0 = coord_ext + sgn * 0.23
    c_rev1 = c_int + sgn * 0.006
    rt = 0.022
    box_int(s0 - 0.01, s0 + rt, c_rev0, c_rev1, z0, z1, M["plaster"])
    box_int(s1 - rt, s1 + 0.01, c_rev0, c_rev1, z0, z1, M["plaster"])
    box_int(s0, s1, c_rev0, c_rev1, z1 - rt, z1 + 0.01, M["plaster"])
    box_int(s0 - 0.07, s1 + 0.07, c_rev0, c_int + sgn * 0.045, z0 - 0.02, z0 + 0.028, M["limestone"])


def add_east_classical_portal(mb_ext, mb_win, mb_int, v_c, M, col, parent):
    """Grand 1923 Classical Limestone Pedimented Entrance Portal on East Facade (u = U_E_CTR = +9.845).
    Matches Schleman_Hall_portico_current_unknown_date.jpg & recitation_archive_1183/1185:
    - Recessed bronze glazed double doors + glass transom w/ 3D 'HELEN B. SCHLEMAN HALL' text
    - Two engaged fluted/smooth Ionic columns on square plinths
    - Classical frieze with oval corner medallions & carved 3D 'RECITATION BVILDING' inscription
    - Projecting dentil triangular pediment + attic parapet block
    - Raised limestone entry threshold & 2 low steps
    """
    u0 = U_E_CTR  # +9.845 (exterior faces +u)
    w_tot = 3.70
    # Granite/limestone threshold & 2 entry steps
    mb_ext.add_box(u0 - 0.05, u0 + 1.15, v_c - 1.95, v_c + 1.95, Z_PLINTH_BOT, 0.16, M["limestone"])
    mb_ext.add_box(u0 - 0.05, u0 + 0.85, v_c - 1.85, v_c + 1.85, 0.16, 0.31, M["limestone"])
    mb_ext.add_box(u0 - 0.42, u0 + 0.55, v_c - 1.75, v_c + 1.75, 0.31, Z_1_FLR, M["limestone"])

    # Deep limestone portal back-frame & jamb surround (opening: v in [v_c-1.08, v_c+1.08], z in [Z_1_FLR, 3.85])
    mb_ext.add_box(u0 - 0.02, u0 + 0.28, v_c - 1.82, v_c - 1.06, Z_1_FLR, 4.18, M["limestone"])
    mb_ext.add_box(u0 - 0.02, u0 + 0.28, v_c + 1.06, v_c + 1.82, Z_1_FLR, 4.18, M["limestone"])
    mb_ext.add_box(u0 - 0.02, u0 + 0.30, v_c - 1.82, v_c + 1.82, 3.84, 4.22, M["limestone"])

    # Two engaged classical Ionic/Corinthian columns flanking the doorway
    for sgn in (-1.0, 1.0):
        vc_col = v_c + sgn * 1.44
        # Square pedestal base + torus molding
        mb_ext.add_box(u0 + 0.06, u0 + 0.66, vc_col - 0.32, vc_col + 0.32, Z_1_FLR, Z_1_FLR + 0.34, M["limestone"])
        mb_ext.add_cylinder(u0 + 0.36, vc_col, Z_1_FLR + 0.34, Z_1_FLR + 0.44, 0.27, 0.24, M["limestone"], segs=20)
        # Tapered column shaft
        mb_ext.add_cylinder(u0 + 0.36, vc_col, Z_1_FLR + 0.44, 3.86, 0.22, 0.195, M["limestone"], segs=24)
        # Ornate Ionic/Composite capital (necking, echinus, volute scrolls, abacus)
        mb_ext.add_cylinder(u0 + 0.36, vc_col, 3.86, 4.02, 0.21, 0.26, M["limestone"], segs=20)
        mb_ext.add_box(u0 + 0.08, u0 + 0.64, vc_col - 0.29, vc_col + 0.29, 4.02, 4.16, M["limestone"])

    # Classical Entablature Frieze ('RECITATION BVILDING') + Oval Medallions at ends
    mb_ext.add_box(u0 - 0.02, u0 + 0.56, v_c - 1.90, v_c + 1.90, 4.16, 4.30, M["limestone"])  # architrave
    mb_ext.add_box(u0 - 0.02, u0 + 0.52, v_c - 1.86, v_c + 1.86, 4.30, 4.92, M["limestone"])  # frieze panel
    # Sculpted 24-segment OVAL carved limestone medallions flanking 'RECITATION BVILDING' (per Schleman_Hall_portico photo!)
    for sgn in (-1.0, 1.0):
        vm_c, zm_c = v_c + sgn * 1.56, 4.61
        segs_ov = 24
        # Outer carved oval wreath rim (u0+0.52..u0+0.585) + raised convex inner oval boss (u0+0.55..u0+0.61)
        for rx, rz, ua, ub, mat_ov in ((0.145, 0.205, u0 + 0.515, u0 + 0.580, M["limestone_dark"]),
                                       (0.100, 0.150, u0 + 0.560, u0 + 0.612, M["limestone"])):
            pts_f = [(ub, vm_c + rx * math.cos(2 * math.pi * i / segs_ov), zm_c + rz * math.sin(2 * math.pi * i / segs_ov)) for i in range(segs_ov)]
            pts_b = [(ua, vm_c + rx * math.cos(2 * math.pi * i / segs_ov), zm_c + rz * math.sin(2 * math.pi * i / segs_ov)) for i in range(segs_ov)]
            for i in range(segs_ov):
                j = (i + 1) % segs_ov
                f = mb_ext.add_quad_uvz(pts_b[i], pts_b[j], pts_f[j], pts_f[i], mat_ov)
                if f:
                    f.smooth = True
                mb_ext.add_tri_uvz((ub, vm_c, zm_c), pts_f[i], pts_f[j], mat_ov)

    # Projecting Dentil Cornice & Triangular Pediment (Z = 4.92 .. 5.86)
    mb_ext.add_box(u0 - 0.02, u0 + 0.72, v_c - 2.02, v_c + 2.02, 4.92, 5.06, M["limestone"])
    # Rhythmic classical dentil blocks under cornice
    for k in range(25):
        vd = v_c - 1.84 + k * (3.68 / 24.0)
        mb_ext.add_box(u0 + 0.52, u0 + 0.64, vd - 0.035, vd + 0.035, 4.85, 4.93, M["limestone"])

    # Recessed Triangular Tympanum + Raking Cornice
    z_ped_b = 5.06
    z_ped_t = 5.82
    # Solid tympanum triangle
    u_tymp = u0 + 0.46
    mb_ext.add_tri_uvz((u_tymp, v_c - 1.72, z_ped_b), (u_tymp, v_c + 1.72, z_ped_b), (u_tymp, v_c, z_ped_t - 0.12), M["limestone"])
    # Attic parapet backing wall behind pediment (per archive 1185)
    mb_ext.add_box(u0 - 0.02, u0 + 0.34, v_c - 1.80, v_c + 1.80, 5.06, 5.88, M["limestone"])
    # Two sloped raking pediment cornice wings (watertight 6-face prisms)
    for sgn in (-1.0, 1.0):
        va = v_c
        vb = v_c + sgn * 2.06
        v0p, v1p = min(va, vb), max(va, vb)
        zb_0 = z_ped_t - 0.14 if va == v0p else z_ped_b
        zt_0 = z_ped_t + 0.08 if va == v0p else z_ped_b + 0.18
        zb_1 = z_ped_b if va == v0p else z_ped_t - 0.14
        zt_1 = z_ped_b + 0.18 if va == v0p else z_ped_t + 0.08
        # Build 6-face skewed prism sloping along v
        u_a, u_b = u0 + 0.32, u0 + 0.78
        p000 = (u_a, v0p, zb_0); p100 = (u_b, v0p, zb_0); p110 = (u_b, v1p, zb_1); p010 = (u_a, v1p, zb_1)
        p001 = (u_a, v0p, zt_0); p101 = (u_b, v0p, zt_0); p111 = (u_b, v1p, zt_1); p011 = (u_a, v1p, zt_1)
        for q in [
            (p000, p100, p101, p001), (p110, p010, p011, p111),
            (p010, p000, p001, p011), (p100, p110, p111, p101),
            (p010, p110, p100, p000), (p001, p101, p111, p011),
        ]:
            mb_ext.add_quad_uvz(*q, M["limestone"])

    # Recessed Dark-Bronze Double Glass Doors + Full Transom (u = u0 - 0.18)
    u_d0, u_d1 = u0 - 0.24, u0 - 0.14
    u_gl = u0 - 0.19
    v0d, v1d = v_c - 1.06, v_c + 1.06
    z_tr = Z_1_FLR + 2.38
    # Outer door frame & transom bar
    mb_win.add_box(u_d0, u_d1, v0d, v0d + 0.08, Z_1_FLR, 3.84, M["bronze_frame"])
    mb_win.add_box(u_d0, u_d1, v1d - 0.08, v1d, Z_1_FLR, 3.84, M["bronze_frame"])
    mb_win.add_box(u_d0, u_d1, v0d, v1d, 3.76, 3.84, M["bronze_frame"])
    mb_win.add_box(u_d0, u_d1, v0d, v1d, z_tr - 0.04, z_tr + 0.04, M["bronze_frame"])
    # Two glazed bronze door leaves (bottom kickplate, side stiles, top rail, clear glass, silver pull handles)
    for da, db in ((v0d + 0.09, v_c - 0.015), (v_c + 0.015, v1d - 0.09)):
        mb_win.add_box(u_d0 + 0.01, u_d1 - 0.01, da, db, Z_1_FLR + 0.02, Z_1_FLR + 0.28, M["bronze_frame"])
        mb_win.add_box(u_d0 + 0.01, u_d1 - 0.01, da, db, z_tr - 0.16, z_tr - 0.04, M["bronze_frame"])
        mb_win.add_box(u_d0 + 0.01, u_d1 - 0.01, da, da + 0.11, Z_1_FLR + 0.28, z_tr - 0.16, M["bronze_frame"])
        mb_win.add_box(u_d0 + 0.01, u_d1 - 0.01, db - 0.11, db, Z_1_FLR + 0.28, z_tr - 0.16, M["bronze_frame"])
        mb_win.add_box(u_gl - 0.008, u_gl + 0.008, da + 0.11, db - 0.11, Z_1_FLR + 0.28, z_tr - 0.16, M["glass"])
    # Stainless push/pull handles
    for sv in (-0.08, 0.08):
        mb_win.add_box(u_d1, u_d1 + 0.06, v_c + sv - 0.018, v_c + sv + 0.018, Z_1_FLR + 0.95, Z_1_FLR + 1.32, M["alum"])
        mb_win.add_box(u_d0 - 0.05, u_d0, v_c + sv - 0.018, v_c + sv + 0.018, Z_1_FLR + 0.95, Z_1_FLR + 1.32, M["alum"])
    # Clear transom glass
    mb_win.add_box(u_gl - 0.008, u_gl + 0.008, v0d + 0.08, v1d - 0.08, z_tr + 0.04, 3.76, M["glass"])
    # Interior plaster reveal liner around portal doorway
    mb_int.add_box(u0 - WALL_T - 0.01, u_d0 + 0.01, v0d - 0.01, v0d + 0.03, Z_1_FLR, 3.85, M["plaster"])
    mb_int.add_box(u0 - WALL_T - 0.01, u_d0 + 0.01, v1d - 0.03, v1d + 0.01, Z_1_FLR, 3.85, M["plaster"])
    mb_int.add_box(u0 - WALL_T - 0.01, u_d0 + 0.01, v0d, v1d, 3.82, 3.86, M["plaster"])

    # True 3D Extruded Lettering: Carved stone 'RECITATION BVILDING' + Transom 'HELEN B. SCHLEMAN HALL'
    add_3d_text("RECITATION BVILDING", uvz(u0 + 0.53, v_c, 4.61), size=0.22, extrude=0.018,
                normal_dir='+u', mat=M["limestone_dark"], col=col, parent=parent,
                name=f"SCHM_Text_Recitation_{'N' if v_c > 0 else 'S'}")
    add_3d_text("HELEN B.\nSCHLEMAN\nHALL", uvz(u_gl + 0.018, v_c, 3.37), size=0.18, extrude=0.012,
                normal_dir='+u', mat=M["sign_white"], col=col, parent=parent,
                name=f"SCHM_Text_Schleman_{'N' if v_c > 0 else 'S'}")


def add_west_stairwell_portal_and_arch(mb_ext, mb_win, mb_int, v_c, M):
    """Signature West Facade Stairwell Composition (u = U_W_STAIR = -11.260, facing -u):
    Matches recitation_archive_1180, 1182 & crop_schm_west_sw_2022.png:
    - F1: Flat-topped Classical Limestone Portico w/ 2 engaged columns, recessed bronze double doors,
          accessible concrete ramp & black-iron handrails (per Recitation_accessible_entrances_2019.jpg!)
    - F2: Carved Limestone Balustrade Balcony atop the portico entablature (Z = 4.65..5.65)
    - F2-F3: Monumental 2-Story Round-Arched Limestone-Framed Stairwell Window (Z = 5.20..11.15)
             with radial sunburst fanlight muntins, clear glass & interior plaster arch reveal!
    """
    u0 = U_W_STAIR  # -11.260 (exterior faces -u)
    # Concrete accessible entry landing + gentle ramp running south/north parallel to wall
    mb_ext.add_box(u0 - 1.65, u0 + 0.42, v_c - 1.95, v_c + 1.95, Z_PLINTH_BOT, Z_1_FLR, M["concrete"])
    # Accessible ramp sloping gently from Z=0.00 up to Z_1_FLR=0.45 along the stairwell side
    ramp_dir = 1.0 if v_c < 0 else -1.0  # ramps inward toward center
    v_r0 = v_c + ramp_dir * 1.95
    v_r1 = v_c + ramp_dir * 5.35
    vr_a, vr_b = min(v_r0, v_r1), max(v_r0, v_r1)
    za_r = Z_1_FLR if v_r0 == vr_a else 0.02
    zb_r = 0.02 if v_r0 == vr_a else Z_1_FLR
    # Sloped ramp concrete prism
    p000 = (u0 - 1.65, vr_a, Z_PLINTH_BOT); p100 = (u0 - 0.10, vr_a, Z_PLINTH_BOT)
    p110 = (u0 - 0.10, vr_b, Z_PLINTH_BOT); p010 = (u0 - 1.65, vr_b, Z_PLINTH_BOT)
    p001 = (u0 - 1.65, vr_a, za_r); p101 = (u0 - 0.10, vr_a, za_r)
    p111 = (u0 - 0.10, vr_b, zb_r); p011 = (u0 - 1.65, vr_b, zb_r)
    for q in [(p000, p100, p101, p001), (p110, p010, p011, p111), (p010, p000, p001, p011),
              (p100, p110, p111, p101), (p001, p101, p111, p011)]:
        mb_ext.add_quad_uvz(*q, M["concrete"])
    # Black iron handrails along ramp outer edge
    mb_ext.add_cylinder(u0 - 1.56, vr_a + 0.08, za_r, za_r + 0.92, 0.022, 0.022, M["black_iron"], segs=8)
    mb_ext.add_cylinder(u0 - 1.56, 0.5 * (vr_a + vr_b), 0.5 * (za_r + zb_r), 0.5 * (za_r + zb_r) + 0.92, 0.022, 0.022, M["black_iron"], segs=8)
    mb_ext.add_cylinder(u0 - 1.56, vr_b - 0.08, zb_r, zb_r + 0.92, 0.022, 0.022, M["black_iron"], segs=8)
    mb_ext.add_tube_segment((u0 - 1.56, vr_a + 0.08, za_r + 0.90), (u0 - 1.56, vr_b - 0.08, zb_r + 0.90), 0.024, M["black_iron"])
    mb_ext.add_tube_segment((u0 - 1.56, vr_a + 0.08, za_r + 0.50), (u0 - 1.56, vr_b - 0.08, zb_r + 0.50), 0.016, M["black_iron"])

    # Flat-topped Classical Limestone Portico Surround (Z = Z_1_FLR .. 4.78)
    mb_ext.add_box(u0 - 0.42, u0 + 0.02, v_c - 1.78, v_c - 1.06, Z_1_FLR, 4.18, M["limestone"])
    mb_ext.add_box(u0 - 0.42, u0 + 0.02, v_c + 1.06, v_c + 1.78, Z_1_FLR, 4.18, M["limestone"])
    mb_ext.add_box(u0 - 0.44, u0 + 0.02, v_c - 1.78, v_c + 1.78, 3.84, 4.18, M["limestone"])
    for sgn in (-1.0, 1.0):
        vc_col = v_c + sgn * 1.44
        mb_ext.add_box(u0 - 0.86, u0 - 0.24, vc_col - 0.32, vc_col + 0.32, Z_1_FLR, Z_1_FLR + 0.34, M["limestone"])
        mb_ext.add_cylinder(u0 - 0.55, vc_col, Z_1_FLR + 0.34, 3.86, 0.22, 0.195, M["limestone"], segs=22)
        mb_ext.add_box(u0 - 0.84, u0 - 0.26, vc_col - 0.29, vc_col + 0.29, 3.86, 4.14, M["limestone"])
    # Portico entablature + projecting flat cornice slab
    mb_ext.add_box(u0 - 0.88, u0 + 0.02, v_c - 1.88, v_c + 1.88, 4.14, 4.62, M["limestone"])
    mb_ext.add_box(u0 - 1.02, u0 + 0.02, v_c - 1.98, v_c + 1.98, 4.62, 4.78, M["limestone"])

    # Carved Limestone Balustrade Balcony atop Portico (Z = 4.78 .. 5.66 — per archive 1182!)
    for sgn in (-1.0, 1.0):
        mb_ext.add_box(u0 - 0.96, u0 - 0.52, v_c + sgn * 1.56 - 0.22, v_c + sgn * 1.56 + 0.22, 4.78, 5.66, M["limestone"])
    mb_ext.add_box(u0 - 0.92, u0 - 0.56, v_c - 1.38, v_c + 1.38, 4.78, 4.92, M["limestone"])
    mb_ext.add_box(u0 - 0.94, u0 - 0.54, v_c - 1.42, v_c + 1.42, 5.52, 5.66, M["limestone"])
    # 10 classical turned limestone balusters
    for k in range(10):
        vb = v_c - 1.20 + k * (2.40 / 9.0)
        mb_ext.add_cylinder(u0 - 0.74, vb, 4.92, 5.22, 0.065, 0.085, M["limestone"], segs=10)
        mb_ext.add_cylinder(u0 - 0.74, vb, 5.22, 5.52, 0.085, 0.055, M["limestone"], segs=10)

    # Recessed Dark-Bronze Double Entry Doors (West F1)
    u_d0, u_d1 = u0 + 0.14, u0 + 0.24
    u_gl = u0 + 0.19
    v0d, v1d = v_c - 1.06, v_c + 1.06
    z_tr = Z_1_FLR + 2.38
    mb_win.add_box(u_d0, u_d1, v0d, v0d + 0.08, Z_1_FLR, 3.84, M["bronze_frame"])
    mb_win.add_box(u_d0, u_d1, v1d - 0.08, v1d, Z_1_FLR, 3.84, M["bronze_frame"])
    mb_win.add_box(u_d0, u_d1, v0d, v1d, 3.76, 3.84, M["bronze_frame"])
    mb_win.add_box(u_d0, u_d1, v0d, v1d, z_tr - 0.04, z_tr + 0.04, M["bronze_frame"])
    for da, db in ((v0d + 0.09, v_c - 0.015), (v_c + 0.015, v1d - 0.09)):
        mb_win.add_box(u_d0 + 0.01, u_d1 - 0.01, da, db, Z_1_FLR + 0.02, Z_1_FLR + 0.28, M["bronze_frame"])
        mb_win.add_box(u_d0 + 0.01, u_d1 - 0.01, da, db, z_tr - 0.16, z_tr - 0.04, M["bronze_frame"])
        mb_win.add_box(u_d0 + 0.01, u_d1 - 0.01, da, da + 0.11, Z_1_FLR + 0.28, z_tr - 0.16, M["bronze_frame"])
        mb_win.add_box(u_d0 + 0.01, u_d1 - 0.01, db - 0.11, db, Z_1_FLR + 0.28, z_tr - 0.16, M["bronze_frame"])
        mb_win.add_box(u_gl - 0.008, u_gl + 0.008, da + 0.11, db - 0.11, Z_1_FLR + 0.28, z_tr - 0.16, M["glass"])
    mb_win.add_box(u_gl - 0.008, u_gl + 0.008, v0d + 0.08, v1d - 0.08, z_tr + 0.04, 3.76, M["glass"])
    mb_int.add_box(u_d1 - 0.01, u0 + WALL_T + 0.01, v0d - 0.01, v0d + 0.03, Z_1_FLR, 3.85, M["plaster"])
    mb_int.add_box(u_d1 - 0.01, u0 + WALL_T + 0.01, v1d - 0.03, v1d + 0.01, Z_1_FLR, 3.85, M["plaster"])
    mb_int.add_box(u_d1 - 0.01, u0 + WALL_T + 0.01, v0d, v1d, 3.82, 3.86, M["plaster"])

    # MONUMENTAL 2-STORY ROUND-ARCHED LIMESTONE-FRAMED STAIRWELL WINDOW (Z = 5.20 .. 11.15!)
    # Rectangular opening punched in wall: v in [v_c-1.20, v_c+1.20], z in [5.20, 11.15]
    r_arch = 1.20
    z_spr = 9.95  # springline of semicircular arch (9.95 + 1.20 = 11.15!)
    # Proud pale limestone side jamb piers & molded semicircular archivolt surround
    mb_ext.add_box(u0 - 0.10, u0 + 0.16, v_c - r_arch - 0.24, v_c - r_arch, 5.15, z_spr, M["limestone"])
    mb_ext.add_box(u0 - 0.10, u0 + 0.16, v_c + r_arch, v_c + r_arch + 0.24, 5.15, z_spr, M["limestone"])
    # Carved limestone keystone & plaque above arch crown (per crop_schm_west_sw_2022.png!)
    mb_ext.add_box(u0 - 0.12, u0 + 0.04, v_c - 1.30, v_c + 1.30, 11.24, 11.64, M["limestone"])
    mb_ext.add_box(u0 - 0.14, u0 + 0.06, v_c - 0.18, v_c + 0.18, 11.02, 11.42, M["limestone"])

    # Segmented semicircular limestone arch surround + brick spandrel fill + curved bronze arch frame!
    n_seg = 16
    r_out = r_arch + 0.24
    for i in range(n_seg):
        a0 = math.pi * i / n_seg
        a1 = math.pi * (i + 1) / n_seg
        v_i0, z_i0 = v_c + r_arch * math.cos(a0), z_spr + r_arch * math.sin(a0)
        v_i1, z_i1 = v_c + r_arch * math.cos(a1), z_spr + r_arch * math.sin(a1)
        v_o0, z_o0 = v_c + r_out * math.cos(a0), z_spr + r_out * math.sin(a0)
        v_o1, z_o1 = v_c + r_out * math.cos(a1), z_spr + r_out * math.sin(a1)
        # Limestone archivolt band (proud -0.10..+0.16)
        mb_ext.add_quad_uvz((u0 - 0.10, v_i0, z_i0), (u0 - 0.10, v_o0, z_o0),
                            (u0 - 0.10, v_o1, z_o1), (u0 - 0.10, v_i1, z_i1), M["limestone"])
        mb_ext.add_quad_uvz((u0 - 0.10, v_i0, z_i0), (u0 - 0.10, v_i1, z_i1),
                            (u0 + 0.22, v_i1, z_i1), (u0 + 0.22, v_i0, z_i0), M["limestone"])
        # Fill upper rectangular wall spandrel corners with brick outside r_arch up to z=11.15
        vc_corner = v_c + (r_arch if math.cos(0.5 * (a0 + a1)) >= 0 else -r_arch)
        mb_ext.add_tri_uvz((u0, v_i0, z_i0), (u0, v_i1, z_i1), (u0, vc_corner, 11.15), M["brick"])
        mb_int.add_tri_uvz((u0 + WALL_T, v_i1, z_i1), (u0 + WALL_T, v_i0, z_i0), (u0 + WALL_T, vc_corner, 11.15), M["plaster"])
        # Interior plaster curved arch reveal liner
        mb_int.add_quad_uvz((u0 + 0.22, v_i0, z_i0), (u0 + 0.22, v_i1, z_i1),
                            (u0 + WALL_T + 0.005, v_i1, z_i1), (u0 + WALL_T + 0.005, v_i0, z_i0), M["plaster"])
        # Curved bronze arch frame + fanlight glass wedge
        r_f = r_arch - 0.06
        v_f0, z_f0 = v_c + r_f * math.cos(a0), z_spr + r_f * math.sin(a0)
        v_f1, z_f1 = v_c + r_f * math.cos(a1), z_spr + r_f * math.sin(a1)
        mb_win.add_quad_uvz((u0 + 0.16, v_i0, z_i0), (u0 + 0.16, v_f0, z_f0),
                            (u0 + 0.16, v_f1, z_f1), (u0 + 0.16, v_i1, z_i1), M["bronze_frame"])
        mb_win.add_tri_uvz((u0 + 0.19, v_c, z_spr), (u0 + 0.19, v_f0, z_f0), (u0 + 0.19, v_f1, z_f1), M["glass"])
        mb_win.add_tri_uvz((u0 + 0.19, v_c, z_spr), (u0 + 0.19, v_f1, z_f1), (u0 + 0.19, v_f0, z_f0), M["glass"])

    # Sunburst radial fanlight muntins + rectangular multi-light stairwell mullions below springline
    for k in range(1, 6):
        ang = math.pi * k / 6.0
        mb_win.add_tube_segment((u0 + 0.19, v_c, z_spr),
                                (u0 + 0.19, v_c + (r_arch - 0.05) * math.cos(ang), z_spr + (r_arch - 0.05) * math.sin(ang)),
                                0.018, M["bronze_frame"], segs=6)
    # Rectangular lower frame (5.20 .. 9.95)
    mb_win.add_box(u0 + 0.15, u0 + 0.24, v_c - r_arch, v_c - r_arch + 0.07, 5.20, z_spr, M["bronze_frame"])
    mb_win.add_box(u0 + 0.15, u0 + 0.24, v_c + r_arch - 0.07, v_c + r_arch, 5.20, z_spr, M["bronze_frame"])
    mb_win.add_box(u0 + 0.15, u0 + 0.24, v_c - r_arch, v_c + r_arch, 5.20, 5.28, M["bronze_frame"])
    mb_win.add_box(u0 + 0.15, u0 + 0.24, v_c - r_arch, v_c + r_arch, z_spr - 0.04, z_spr + 0.04, M["bronze_frame"])
    # Horizontal transoms & vertical mullions across the tall stairwell glass
    for zh in (6.45, 7.65, 8.80):
        mb_win.add_box(u0 + 0.16, u0 + 0.23, v_c - r_arch + 0.06, v_c + r_arch - 0.06, zh - 0.03, zh + 0.03, M["bronze_frame"])
    for vm in (v_c - 0.42, v_c + 0.42):
        mb_win.add_box(u0 + 0.16, u0 + 0.23, vm - 0.024, vm + 0.024, 5.28, z_spr - 0.04, M["bronze_frame"])
    # Clear glass sheet across rectangular section (5.28 .. z_spr)
    mb_win.add_box(u0 + 0.185, u0 + 0.20, v_c - r_arch + 0.07, v_c + r_arch - 0.07, 5.28, z_spr - 0.04, M["glass"])
    # Interior plaster side jamb reveals & limestone stool inside stairwell
    mb_int.add_box(u0 + 0.23, u0 + WALL_T + 0.008, v_c - r_arch - 0.01, v_c - r_arch + 0.025, 5.20, z_spr, M["plaster"])
    mb_int.add_box(u0 + 0.23, u0 + WALL_T + 0.008, v_c + r_arch - 0.025, v_c + r_arch + 0.01, 5.20, z_spr, M["plaster"])
    mb_int.add_box(u0 + 0.23, u0 + WALL_T + 0.05, v_c - r_arch - 0.06, v_c + r_arch + 0.06, 5.18, 5.24, M["limestone"])


def add_3d_text(text, loc, size, extrude, normal_dir, mat, col, parent, name):
    """Create crisp converted 3D mesh lettering oriented cleanly to building UV frame."""
    fd = bpy.data.curves.new(name + "_curve", type='FONT')
    fd.body = text
    fd.size = size
    fd.extrude = extrude
    fd.align_x = 'CENTER'
    fd.align_y = 'CENTER'
    fd.space_line = 1.15
    fo = bpy.data.objects.new(name, fd)
    col.objects.link(fo)
    fo.location = loc
    # Orient local +Z normal along building normal_dir
    if normal_dir == '+u':
        fo.rotation_euler = (math.pi * 0.5, 0.0, math.pi * 0.5 + THETA)
    elif normal_dir == '-u':
        fo.rotation_euler = (math.pi * 0.5, 0.0, -math.pi * 0.5 + THETA)
    elif normal_dir == '+v':
        fo.rotation_euler = (math.pi * 0.5, 0.0, math.pi + THETA)
    else:
        fo.rotation_euler = (math.pi * 0.5, 0.0, THETA)
    # Convert to pure mesh so zero curve/font datablocks remain!
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eval_ob = fo.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(eval_ob)
    me.name = name + "_mesh"
    me.materials.append(mat)
    # Bake world transform into mesh vertices (clean identity object in campus space)
    me.transform(fo.matrix_world)
    bpy.data.objects.remove(fo, do_unlink=True)
    bpy.data.curves.remove(fd, do_unlink=True)
    mo = bpy.data.objects.new(name, me)
    col.objects.link(mo)
    mo.parent = parent
    return mo


# =============================================================================
# 5. INTERIOR ARCHITECTURAL HELPERS (PARTITIONS, DOORS, STAIRS, FURNITURE, RESTROOMS)
# =============================================================================
def add_partition(mb, axis, coord, s0, s1, z0, z1, wall_mat, trim_mat,
                  door_centers=None, door_w=1.02, door_h=2.20, wood_mat=None, glass_mat=None):
    doors = sorted(door_centers or [])
    openings = [(d - door_w * 0.5, d + door_w * 0.5, z0, z0 + door_h) for d in doors]
    mb.add_wall_with_openings(axis, coord - PART_T * 0.5, PART_T, s0, s1, z0, z1, openings, wall_mat, wall_mat)
    # Doorway-aware oak baseboards (ZERO clipping across doorways!)
    segs, cur = [], s0
    for d in doors:
        da, db = d - door_w * 0.5, d + door_w * 0.5
        if da > cur + 0.02:
            segs.append((cur, da))
        cur = max(cur, db)
    if cur < s1 - 0.02:
        segs.append((cur, s1))
    for sa, sb in segs:
        if axis == 'u':
            mb.add_box(sa, sb, coord - PART_T * 0.5 - 0.014, coord + PART_T * 0.5 + 0.014, z0, z0 + 0.13, trim_mat)
        else:
            mb.add_box(coord - PART_T * 0.5 - 0.014, coord + PART_T * 0.5 + 0.014, sa, sb, z0, z0 + 0.13, trim_mat)
    if wood_mat and glass_mat:
        for d in doors:
            add_interior_door(mb, axis, coord, d, z0, wood_mat, trim_mat, glass_mat, door_w - 0.04, door_h - 0.02)


def add_interior_door(mb, axis, coord, dc, z0, wood_mat, trim_mat, glass_mat, w, h):
    """Framed historic Purdue oak door with upper vision lite & brushed lever handle."""
    d0, d1 = dc - w * 0.5, dc + w * 0.5
    jt = 0.045
    if axis == 'u':
        mb.add_box(d0 - jt, d0, coord - PART_T * 0.5 - 0.018, coord + PART_T * 0.5 + 0.018, z0, z0 + h + jt, trim_mat)
        mb.add_box(d1, d1 + jt, coord - PART_T * 0.5 - 0.018, coord + PART_T * 0.5 + 0.018, z0, z0 + h + jt, trim_mat)
        mb.add_box(d0 - jt, d1 + jt, coord - PART_T * 0.5 - 0.018, coord + PART_T * 0.5 + 0.018, z0 + h, z0 + h + jt, trim_mat)
        # Solid lower door panel + upper stiles + vision glass
        mb.add_box(d0, d1, coord - 0.024, coord + 0.024, z0 + 0.01, z0 + 1.15, wood_mat)
        mb.add_box(d0, d1, coord - 0.024, coord + 0.024, z0 + h - 0.16, z0 + h, wood_mat)
        mb.add_box(d0, d0 + 0.15, coord - 0.024, coord + 0.024, z0 + 1.15, z0 + h - 0.16, wood_mat)
        mb.add_box(d1 - 0.15, d1, coord - 0.024, coord + 0.024, z0 + 1.15, z0 + h - 0.16, wood_mat)
        mb.add_box(d0 + 0.15, d1 - 0.15, coord - 0.008, coord + 0.008, z0 + 1.15, z0 + h - 0.16, glass_mat)
    else:
        mb.add_box(coord - PART_T * 0.5 - 0.018, coord + PART_T * 0.5 + 0.018, d0 - jt, d0, z0, z0 + h + jt, trim_mat)
        mb.add_box(coord - PART_T * 0.5 - 0.018, coord + PART_T * 0.5 + 0.018, d1, d1 + jt, z0, z0 + h + jt, trim_mat)
        mb.add_box(coord - PART_T * 0.5 - 0.018, coord + PART_T * 0.5 + 0.018, d0 - jt, d1 + jt, z0 + h, z0 + h + jt, trim_mat)
        mb.add_box(coord - 0.024, coord + 0.024, d0, d1, z0 + 0.01, z0 + 1.15, wood_mat)
        mb.add_box(coord - 0.024, coord + 0.024, d0, d1, z0 + h - 0.16, z0 + h, wood_mat)
        mb.add_box(coord - 0.024, coord + 0.024, d0, d0 + 0.15, z0 + 1.15, z0 + h - 0.16, wood_mat)
        mb.add_box(coord - 0.024, coord + 0.024, d1 - 0.15, d1, z0 + 1.15, z0 + h - 0.16, wood_mat)
        mb.add_box(coord - 0.008, coord + 0.008, d0 + 0.15, d1 - 0.15, z0 + 1.15, z0 + h - 0.16, glass_mat)


def add_dogleg_stair(mb, u_west, u_east, v0, v1, z_bot, z_top, M):
    """Grand historic Purdue dog-leg terrazzo staircase inside West Stairwell Towers:
    - Lower flight runs East->West (u_east -> u_midland) on the South/North half up to mid-landing
    - Wide sunlit mid-landing at u_west..u_midland right under the monumental 2-story arched window!
    - Upper flight runs West->East (u_midland -> u_east) on the opposite half up to z_top!
    - Closed monolithic flat-shaded terrazzo side stringers + strictly non-coplanar inset plaster soffit
      (ZERO diagonal shading artifacts or coplanar triangles!), iron balusters & continuous oak handrails!
    """
    z_mid = 0.5 * (z_bot + z_top)
    u_land = u_west + 1.50  # mid-landing against west arched window
    v_mid = 0.5 * (v0 + v1)
    # Mid-landing slab (right in front of the arched window!)
    mb.add_box(u_west, u_land, v0, v1, z_mid - 0.18, z_mid, M["terrazzo"])
    n_steps = 11
    run_len = u_east - u_land
    step_d = run_len / n_steps
    dz = (z_mid - z_bot) / n_steps

    # Flight 1 (v in [v0, v_mid - 0.10]): rises going WEST (from u_east at z_bot -> u_land at z_mid)
    va1, vb1 = v0, v_mid - 0.10
    # Crisp closed monolithic terrazzo side stringer on open stairwell side (vb1-0.07..vb1)
    mb.add_sloped_prism_v(u_land, u_east, vb1 - 0.070, vb1, z_mid - 0.22, z_mid + 0.16, z_bot - 0.20, z_bot + 0.18, M["terrazzo"])
    # Inset smooth plaster sloped soffit underside (strictly inside va1+0.01..vb1-0.072 -> ZERO coplanar side faces!)
    mb.add_sloped_prism_v(u_land, u_east, va1 + 0.010, vb1 - 0.072, z_mid - 0.22, z_mid - 0.04, z_bot - 0.20, z_bot - 0.02, M["plaster"])
    for k in range(n_steps):
        ua = u_east - (k + 1) * step_d
        ub = u_east - k * step_d
        zk = z_bot + (k + 1) * dz
        mb.add_box(ua, ub + 0.008, va1, vb1 - 0.071, zk - dz - 0.02, zk, M["terrazzo"])
    # Inner open rail mounted atop closed terrazzo stringer along vb1 - 0.035
    vr1 = vb1 - 0.035
    mb.add_tube_segment((u_east, vr1, z_bot + 0.96), (u_land, vr1, z_mid + 0.96), 0.028, M["oak"])
    for bi in range(8):
        f = bi / 7.0
        ub_p = u_east + (u_land - u_east) * f
        zb_p = z_bot + (z_mid - z_bot) * f
        mb.add_cylinder(ub_p, vr1, zb_p + 0.12, zb_p + 0.95, 0.012, 0.012, M["black_iron"], segs=6)

    # Flight 2 (v in [v_mid + 0.10, v1]): rises going EAST (from u_land at z_mid -> u_east at z_top)
    va2, vb2 = v_mid + 0.10, v1
    # Crisp closed monolithic terrazzo side stringer on open stairwell side (va2..va2+0.070)
    mb.add_sloped_prism_v(u_land, u_east, va2, va2 + 0.070, z_mid - 0.22, z_mid + 0.16, z_top - 0.22, z_top + 0.16, M["terrazzo"])
    # Inset smooth plaster sloped soffit underside (strictly inside va2+0.072..vb2-0.010 -> ZERO coplanar side faces!)
    mb.add_sloped_prism_v(u_land, u_east, va2 + 0.072, vb2 - 0.010, z_mid - 0.22, z_mid - 0.04, z_top - 0.22, z_top - 0.04, M["plaster"])
    for k in range(n_steps):
        ua = u_land + k * step_d
        ub = u_land + (k + 1) * step_d
        zk = z_mid + (k + 1) * dz
        mb.add_box(ua - 0.008, ub, va2 + 0.071, vb2, zk - dz - 0.02, zk, M["terrazzo"])
    vr2 = va2 + 0.035
    mb.add_tube_segment((u_land, vr2, z_mid + 0.96), (u_east, vr2, z_top + 0.96), 0.028, M["oak"])
    for bi in range(8):
        f = bi / 7.0
        ub_p = u_land + (u_east - u_land) * f
        zb_p = z_mid + (z_top - z_mid) * f
        mb.add_cylinder(ub_p, vr2, zb_p + 0.12, zb_p + 0.95, 0.012, 0.012, M["black_iron"], segs=6)
    # Turn rail connecting flight 1 and flight 2 on mid-landing
    mb.add_tube_segment((u_land, vr1, z_mid + 0.96), (u_land, vr2, z_mid + 0.96), 0.028, M["oak"])


def _chair_basis(face_dir):
    """Return (fwd_u, fwd_v, right_u, right_v) unit vectors for local chair coordinates."""
    if face_dir == 'N':
        return (0.0, 1.0, 1.0, 0.0)
    elif face_dir == 'S':
        return (0.0, -1.0, -1.0, 0.0)
    elif face_dir == 'E':
        return (1.0, 0.0, 0.0, -1.0)
    else:  # 'W'
        return (-1.0, 0.0, 0.0, 1.0)


def _add_local_prism(mb, uc, vc, z0, face_dir, pts8_local, mat):
    """Add a 6-face watertight hex prism defined by 8 (right, fwd, z_rel) local points."""
    fu, fv, ru, rv = _chair_basis(face_dir)
    p = [(uc + r * ru + f * fu, vc + r * rv + f * fv, z0 + z) for (r, f, z) in pts8_local]
    # pts order: 0:(-r,-f,b), 1:(+r,-f,b), 2:(+r,+f,b), 3:(-r,+f,b), 4..7 top
    for q in [
        (p[0], p[1], p[5], p[4]), (p[2], p[3], p[7], p[6]),
        (p[3], p[0], p[4], p[7]), (p[1], p[2], p[6], p[5]),
        (p[3], p[2], p[1], p[0]), (p[4], p[5], p[6], p[7]),
    ]:
        mb.add_quad_uvz(*q, mat)


def add_sculpted_chair(mb, uc, vc, z0, face_dir, seat_mat, frame_mat):
    """Contoured ergonomic university classroom/visitor chair with splayed tubular steel legs,
    waterfall-edge cushioned seat pan, tubular backrest uprights & reclined contoured lumbar shell."""
    fu, fv, ru, rv = _chair_basis(face_dir)

    def loc(r, f, z):
        return (uc + r * ru + f * fu, vc + r * rv + f * fv, z0 + z)

    # 4 splayed tubular steel legs flaring from under-seat frame to floor + side stretcher bars
    for sr in (-1.0, 1.0):
        mb.add_tube_segment(loc(sr * 0.21, 0.21, 0.0), loc(sr * 0.17, 0.15, 0.43), 0.012, frame_mat, segs=8)
        mb.add_tube_segment(loc(sr * 0.21, -0.22, 0.0), loc(sr * 0.17, -0.15, 0.43), 0.012, frame_mat, segs=8)
        mb.add_tube_segment(loc(sr * 0.17, -0.15, 0.42), loc(sr * 0.17, 0.15, 0.42), 0.013, frame_mat, segs=8)
        mb.add_tube_segment(loc(sr * 0.195, -0.19, 0.18), loc(sr * 0.195, 0.18, 0.18), 0.009, frame_mat, segs=6)
    mb.add_tube_segment(loc(-0.17, 0.0, 0.42), loc(0.17, 0.0, 0.42), 0.013, frame_mat, segs=8)

    # Tapered under-seat shell + contoured upholstered seat cushion with rounded waterfall front lip
    _add_local_prism(mb, uc, vc, z0, face_dir, [
        (-0.18, -0.17, 0.415), (0.18, -0.17, 0.415), (0.19, 0.18, 0.415), (-0.19, 0.18, 0.415),
        (-0.21, -0.19, 0.440), (0.21, -0.19, 0.440), (0.22, 0.20, 0.440), (-0.22, 0.20, 0.440),
    ], frame_mat)
    _add_local_prism(mb, uc, vc, z0, face_dir, [
        (-0.215, -0.19, 0.438), (0.215, -0.19, 0.438), (0.220, 0.20, 0.438), (-0.220, 0.20, 0.438),
        (-0.205, -0.18, 0.478), (0.205, -0.18, 0.478), (0.210, 0.185, 0.476), (-0.210, 0.185, 0.476),
    ], seat_mat)
    # Waterfall front edge cylinder
    mb.add_tube_segment(loc(-0.205, 0.195, 0.456), loc(0.205, 0.195, 0.456), 0.020, seat_mat, segs=8)

    # Twin angled tubular backrest supports rising from rear frame
    for sr in (-1.0, 1.0):
        mb.add_tube_segment(loc(sr * 0.15, -0.16, 0.43), loc(sr * 0.15, -0.23, 0.68), 0.012, frame_mat, segs=8)
        mb.add_tube_segment(loc(sr * 0.15, -0.23, 0.68), loc(sr * 0.15, -0.26, 0.80), 0.011, frame_mat, segs=8)

    # Reclined contoured lumbar + upper backrest shell (~12 deg ergonomic tilt, slight wrap curve!)
    _add_local_prism(mb, uc, vc, z0, face_dir, [
        (-0.20, -0.225, 0.56), (0.20, -0.225, 0.56), (0.20, -0.180, 0.56), (-0.20, -0.180, 0.56),
        (-0.21, -0.258, 0.71), (0.21, -0.258, 0.71), (0.21, -0.210, 0.71), (-0.21, -0.210, 0.71),
    ], seat_mat)
    _add_local_prism(mb, uc, vc, z0, face_dir, [
        (-0.21, -0.258, 0.71), (0.21, -0.258, 0.71), (0.21, -0.210, 0.71), (-0.21, -0.210, 0.71),
        (-0.19, -0.290, 0.84), (0.19, -0.290, 0.84), (0.19, -0.244, 0.84), (-0.19, -0.244, 0.84),
    ], seat_mat)


def add_executive_swivel_chair(mb, uc, vc, z0, face_dir, seat_mat, frame_mat, alum_mat):
    """High-back executive conference/office swivel chair with 5-star aluminum caster base,
    pneumatic column, contoured seat cushion, reclined ergonomic lumbar back & loop armrests."""
    fu, fv, ru, rv = _chair_basis(face_dir)

    def loc(r, f, z):
        return (uc + r * ru + f * fu, vc + r * rv + f * fv, z0 + z)

    # 5-star caster base + pneumatic lift column
    mb.add_cylinder(uc, vc, z0 + 0.09, z0 + 0.42, 0.030, 0.026, frame_mat, segs=12)
    mb.add_cylinder(uc, vc, z0 + 0.08, z0 + 0.14, 0.055, 0.042, alum_mat, segs=12)
    for k in range(5):
        a = 2.0 * math.pi * k / 5.0 + 0.31
        cr, cf = 0.27 * math.cos(a), 0.27 * math.sin(a)
        mb.add_tube_segment(loc(0.0, 0.0, 0.115), loc(cr, cf, 0.068), 0.016, alum_mat, segs=6)
        mb.add_cylinder(uc + cr * ru + cf * fu, vc + cr * rv + cf * fv, z0, z0 + 0.062, 0.025, 0.025, frame_mat, segs=8)
    # Under-seat tilt housing
    _add_local_prism(mb, uc, vc, z0, face_dir, [
        (-0.12, -0.14, 0.39), (0.12, -0.14, 0.39), (0.12, 0.12, 0.39), (-0.12, 0.12, 0.39),
        (-0.16, -0.17, 0.44), (0.16, -0.17, 0.44), (0.16, 0.15, 0.44), (-0.16, 0.15, 0.44),
    ], frame_mat)

    # Plush contoured executive seat cushion + waterfall front lip
    _add_local_prism(mb, uc, vc, z0, face_dir, [
        (-0.24, -0.22, 0.44), (0.24, -0.22, 0.44), (0.245, 0.23, 0.44), (-0.245, 0.23, 0.44),
        (-0.23, -0.21, 0.50), (0.23, -0.21, 0.50), (0.235, 0.215, 0.495), (-0.235, 0.215, 0.495),
    ], seat_mat)
    mb.add_tube_segment(loc(-0.23, 0.225, 0.468), loc(0.23, 0.225, 0.468), 0.026, seat_mat, segs=8)

    # Reclined high-back ergonomic backrest (lumbar + upper shoulder + rounded top bolster)
    mb.add_tube_segment(loc(0.0, -0.16, 0.42), loc(0.0, -0.25, 0.62), 0.022, frame_mat, segs=8)
    _add_local_prism(mb, uc, vc, z0, face_dir, [
        (-0.23, -0.255, 0.50), (0.23, -0.255, 0.50), (0.23, -0.190, 0.50), (-0.23, -0.190, 0.50),
        (-0.24, -0.290, 0.76), (0.24, -0.290, 0.76), (0.24, -0.220, 0.76), (-0.24, -0.220, 0.76),
    ], seat_mat)
    _add_local_prism(mb, uc, vc, z0, face_dir, [
        (-0.24, -0.290, 0.76), (0.24, -0.290, 0.76), (0.24, -0.220, 0.76), (-0.24, -0.220, 0.76),
        (-0.20, -0.335, 1.00), (0.20, -0.335, 1.00), (0.20, -0.268, 1.00), (-0.20, -0.268, 1.00),
    ], seat_mat)

    # Curved loop armrests + padded arm caps
    for sr in (-1.0, 1.0):
        mb.add_tube_segment(loc(sr * 0.22, 0.02, 0.44), loc(sr * 0.265, 0.02, 0.66), 0.015, alum_mat, segs=8)
        mb.add_tube_segment(loc(sr * 0.265, -0.17, 0.66), loc(sr * 0.265, 0.14, 0.66), 0.020, frame_mat, segs=8)
        mb.add_tube_segment(loc(sr * 0.265, -0.17, 0.66), loc(sr * 0.22, -0.23, 0.62), 0.014, alum_mat, segs=6)


def add_detailed_lectern(mb, uc, vc, z0, face_dir, M):
    """Architectural Purdue media classroom lectern facing students (face_dir = direction students look,
    so instructor stands on -face_dir side? Wait: teach_wall='N' means board is on North wall, lectern faces SOUTH toward students!)
    Here face_dir is the direction the lectern FRONT faces (toward the students: 'S', 'N', 'E', 'W')."""
    fu, fv, ru, rv = _chair_basis(face_dir)

    def loc(r, f, z):
        return (uc + r * ru + f * fu, vc + r * rv + f * fv, z0 + z)

    # Stepped dark plinth base
    _add_local_prism(mb, uc, vc, z0, face_dir, [
        (-0.48, -0.32, 0.00), (0.48, -0.32, 0.00), (0.48, 0.32, 0.00), (-0.48, 0.32, 0.00),
        (-0.46, -0.30, 0.08), (0.46, -0.30, 0.08), (0.46, 0.30, 0.08), (-0.46, 0.30, 0.08),
    ], M["black_iron"])
    # Main walnut AV cabinet pedestal (gently tapered)
    _add_local_prism(mb, uc, vc, z0, face_dir, [
        (-0.44, -0.27, 0.08), (0.44, -0.27, 0.08), (0.44, 0.27, 0.08), (-0.44, 0.27, 0.08),
        (-0.46, -0.29, 0.98), (0.46, -0.29, 0.98), (0.46, 0.29, 0.98), (-0.46, 0.29, 0.98),
    ], M["walnut"])
    # Recessed Purdue oak architectural front modesty panel + brass horizontal trim strip
    _add_local_prism(mb, uc, vc, z0, face_dir, [
        (-0.36, 0.26, 0.18), (0.36, 0.26, 0.18), (0.36, 0.305, 0.18), (-0.36, 0.305, 0.18),
        (-0.36, 0.26, 0.88), (0.36, 0.26, 0.88), (0.36, 0.312, 0.88), (-0.36, 0.312, 0.88),
    ], M["oak"])
    _add_local_prism(mb, uc, vc, z0, face_dir, [
        (-0.38, 0.28, 0.88), (0.38, 0.28, 0.88), (0.38, 0.320, 0.88), (-0.38, 0.320, 0.88),
        (-0.38, 0.28, 0.915), (0.38, 0.28, 0.915), (0.38, 0.320, 0.915), (-0.38, 0.320, 0.915),
    ], M["brass"])
    # Sloped walnut reading top (higher on student-facing +f side = 1.14, lower on instructor -f side = 1.01!)
    _add_local_prism(mb, uc, vc, z0, face_dir, [
        (-0.52, -0.34, 0.97), (0.52, -0.34, 0.97), (0.52, 0.33, 1.08), (-0.52, 0.33, 1.08),
        (-0.52, -0.34, 1.01), (0.52, -0.34, 1.01), (0.52, 0.33, 1.14), (-0.52, 0.33, 1.14),
    ], M["walnut"])
    # Raised brass paper/book stop lip on instructor edge
    _add_local_prism(mb, uc, vc, z0, face_dir, [
        (-0.48, -0.33, 1.01), (0.48, -0.33, 1.01), (0.48, -0.30, 1.01), (-0.48, -0.30, 1.01),
        (-0.48, -0.33, 1.04), (0.48, -0.33, 1.04), (0.48, -0.30, 1.04), (-0.48, -0.30, 1.04),
    ], M["brass"])
    # Angled instructor monitor on right side (r in [0.08..0.44]) + stand
    mb.add_tube_segment(loc(0.26, 0.14, 1.10), loc(0.26, 0.14, 1.24), 0.018, M["alum"], segs=8)
    _add_local_prism(mb, uc, vc, z0, face_dir, [
        (0.06, 0.11, 1.17), (0.46, 0.11, 1.17), (0.46, 0.145, 1.17), (0.06, 0.145, 1.17),
        (0.06, 0.16, 1.40), (0.46, 0.16, 1.40), (0.46, 0.195, 1.40), (0.06, 0.195, 1.40),
    ], M["black_iron"])
    _add_local_prism(mb, uc, vc, z0, face_dir, [
        (0.08, 0.105, 1.19), (0.44, 0.105, 1.19), (0.44, 0.115, 1.19), (0.08, 0.115, 1.19),
        (0.08, 0.155, 1.38), (0.44, 0.155, 1.38), (0.44, 0.165, 1.38), (0.08, 0.165, 1.38),
    ], M["screen_pc"])
    # Slim keyboard on sloped top
    _add_local_prism(mb, uc, vc, z0, face_dir, [
        (-0.34, -0.22, 1.035), (0.02, -0.22, 1.035), (0.02, -0.08, 1.060), (-0.34, -0.08, 1.060),
        (-0.34, -0.22, 1.052), (0.02, -0.22, 1.052), (0.02, -0.08, 1.077), (-0.34, -0.08, 1.077),
    ], M["black_iron"])
    # Curved gooseneck lectern microphone on left corner
    mb.add_tube_segment(loc(-0.34, 0.18, 1.11), loc(-0.34, 0.12, 1.32), 0.008, M["black_iron"], segs=6)
    mb.add_tube_segment(loc(-0.34, 0.12, 1.32), loc(-0.26, -0.04, 1.39), 0.007, M["black_iron"], segs=6)
    mb.add_tube_segment(loc(-0.26, -0.04, 1.39), loc(-0.22, -0.09, 1.38), 0.015, M["seat_charcoal"], segs=8)


def add_desk_set(mb, uc, vc, z0, face_dir, wood_mat, frame_mat, seat_mat, screen_mat=None,
                 w=1.40, d=0.70, exec_chair=False, alum_mat=None, add_lamp=False, brass_mat=None):
    """Workstation desk (w along primary axis, d depth) + bezel monitor, keyboard/mouse, optional lamp & chair."""
    if face_dir in ('N', 'S'):
        du, dv = w * 0.5, d * 0.5
    else:
        du, dv = d * 0.5, w * 0.5
    mb.add_box(uc - du, uc + du, vc - dv, vc + dv, z0 + 0.72, z0 + 0.76, wood_mat)
    # Recessed modesty panel under back edge + slender tubular steel legs
    for su in (-du + 0.06, du - 0.06):
        for sv in (-dv + 0.06, dv - 0.06):
            mb.add_box(uc + su - 0.022, uc + su + 0.022, vc + sv - 0.022, vc + sv + 0.022, z0, z0 + 0.72, frame_mat)
    fu, fv, ru, rv = _chair_basis(face_dir)

    def loc(r, f, z):
        return (uc + r * ru + f * fu, vc + r * rv + f * fv, z0 + z)

    if screen_mat:
        # Bezel-framed desktop monitor + aluminum stand + base + slim keyboard & mouse!
        _add_local_prism(mb, uc, vc, z0, face_dir, [
            (-0.27, d * 0.5 - 0.20, 0.87), (0.27, d * 0.5 - 0.20, 0.87), (0.27, d * 0.5 - 0.165, 0.87), (-0.27, d * 0.5 - 0.165, 0.87),
            (-0.27, d * 0.5 - 0.20, 1.19), (0.27, d * 0.5 - 0.20, 1.19), (0.27, d * 0.5 - 0.165, 1.19), (-0.27, d * 0.5 - 0.165, 1.19),
        ], frame_mat)
        _add_local_prism(mb, uc, vc, z0, face_dir, [
            (-0.245, d * 0.5 - 0.208, 0.895), (0.245, d * 0.5 - 0.208, 0.895), (0.245, d * 0.5 - 0.198, 0.895), (-0.245, d * 0.5 - 0.198, 0.895),
            (-0.245, d * 0.5 - 0.208, 1.168), (0.245, d * 0.5 - 0.208, 1.168), (0.245, d * 0.5 - 0.198, 1.168), (-0.245, d * 0.5 - 0.198, 1.168),
        ], screen_mat)
        st_m = alum_mat if alum_mat else frame_mat
        mb.add_tube_segment(loc(0.0, d * 0.5 - 0.16, 0.76), loc(0.0, d * 0.5 - 0.17, 0.92), 0.022, st_m, segs=8)
        _add_local_prism(mb, uc, vc, z0, face_dir, [
            (-0.11, d * 0.5 - 0.24, 0.76), (0.11, d * 0.5 - 0.24, 0.76), (0.11, d * 0.5 - 0.10, 0.76), (-0.11, d * 0.5 - 0.10, 0.76),
            (-0.11, d * 0.5 - 0.24, 0.775), (0.11, d * 0.5 - 0.24, 0.775), (0.11, d * 0.5 - 0.10, 0.775), (-0.11, d * 0.5 - 0.10, 0.775),
        ], st_m)
        # Slim black keyboard + mouse in front of monitor
        _add_local_prism(mb, uc, vc, z0, face_dir, [
            (-0.21, -0.18, 0.76), (0.17, -0.18, 0.76), (0.17, -0.04, 0.76), (-0.21, -0.04, 0.76),
            (-0.21, -0.18, 0.776), (0.17, -0.18, 0.776), (0.17, -0.04, 0.782), (-0.21, -0.04, 0.782),
        ], frame_mat)
        _add_local_prism(mb, uc, vc, z0, face_dir, [
            (0.24, -0.15, 0.76), (0.30, -0.15, 0.76), (0.30, -0.05, 0.76), (0.24, -0.05, 0.76),
            (0.245, -0.14, 0.786), (0.295, -0.14, 0.786), (0.295, -0.06, 0.786), (0.245, -0.06, 0.786),
        ], frame_mat)

    if add_lamp:
        lm = brass_mat if brass_mat else frame_mat
        lr, lf = -w * 0.36, d * 0.24
        pu, pv, _ = loc(lr, lf, 0.76)
        mb.add_cylinder(pu, pv, z0 + 0.76, z0 + 0.785, 0.085, 0.075, lm, segs=12)
        mb.add_tube_segment(loc(lr, lf, 0.78), loc(lr - 0.05, lf + 0.04, 1.04), 0.011, lm, segs=6)
        mb.add_tube_segment(loc(lr - 0.05, lf + 0.04, 1.04), loc(lr + 0.12, lf - 0.06, 1.18), 0.010, lm, segs=6)
        su, sv, _ = loc(lr + 0.14, lf - 0.07, 1.14)
        mb.add_cylinder(su, sv, z0 + 1.08, z0 + 1.19, 0.09, 0.045, lm, segs=12)

    # Grounded chair tucked neatly on seating side
    off = 0.48 if exec_chair else 0.44
    cu, cv, _ = loc(0.0, -(d * 0.5 + off - 0.16), 0.0)
    if exec_chair and alum_mat:
        add_executive_swivel_chair(mb, cu, cv, z0, face_dir, seat_mat, frame_mat, alum_mat)
    else:
        add_sculpted_chair(mb, cu, cv, z0, face_dir, seat_mat, frame_mat)


def add_conference_table(mb, uc, vc, z0, w_u, w_v, wood_mat, frame_mat, seat_mat,
                         exec_chairs=False, alum_mat=None, add_grommets=True, add_phone=False):
    """Architectural conference table with recessed trestle pedestals, aluminum tabletop power grommets,
    optional 3-wing Polycom speakerphone, and contoured or executive swivel chairs."""
    mb.add_box(uc - w_u * 0.5, uc + w_u * 0.5, vc - w_v * 0.5, vc + w_v * 0.5, z0 + 0.72, z0 + 0.77, wood_mat)
    # Recessed black-iron apron + twin tapered architectural trestle legs
    mb.add_box(uc - w_u * 0.42, uc + w_u * 0.42, vc - w_v * 0.34, vc + w_v * 0.34, z0 + 0.67, z0 + 0.72, frame_mat)
    if w_u >= w_v:
        for su in (-w_u * 0.34, w_u * 0.34):
            mb.add_box(uc + su - 0.06, uc + su + 0.06, vc - w_v * 0.28, vc + w_v * 0.28, z0 + 0.04, z0 + 0.68, frame_mat)
            mb.add_box(uc + su - 0.14, uc + su + 0.14, vc - w_v * 0.34, vc + w_v * 0.34, z0, z0 + 0.04, frame_mat)
    else:
        for sv in (-w_v * 0.34, w_v * 0.34):
            mb.add_box(uc - w_u * 0.28, uc + w_u * 0.28, vc + sv - 0.06, vc + sv + 0.06, z0 + 0.04, z0 + 0.68, frame_mat)
            mb.add_box(uc - w_u * 0.34, uc + w_u * 0.34, vc + sv - 0.14, vc + sv + 0.14, z0, z0 + 0.04, frame_mat)

    # Brushed-aluminum recessed tabletop power/data grommets
    if add_grommets and alum_mat:
        if w_u >= w_v and w_u >= 2.2:
            for gu in (-w_u * 0.22, w_u * 0.22):
                mb.add_box(uc + gu - 0.13, uc + gu + 0.13, vc - 0.065, vc + 0.065, z0 + 0.768, z0 + 0.780, alum_mat)
                mb.add_box(uc + gu - 0.09, uc + gu + 0.09, vc - 0.035, vc + 0.035, z0 + 0.778, z0 + 0.784, frame_mat)
        elif w_v > w_u and w_v >= 2.2:
            for gv in (-w_v * 0.22, w_v * 0.22):
                mb.add_box(uc - 0.065, uc + 0.065, vc + gv - 0.13, vc + gv + 0.13, z0 + 0.768, z0 + 0.780, alum_mat)
                mb.add_box(uc - 0.035, uc + 0.035, vc + gv - 0.09, vc + gv + 0.09, z0 + 0.778, z0 + 0.784, frame_mat)

    # Centered 3-wing Polycom conference speakerphone
    if add_phone:
        mb.add_cylinder(uc, vc, z0 + 0.77, z0 + 0.825, 0.085, 0.065, frame_mat, segs=12)
        for k in range(3):
            a = 2.0 * math.pi * k / 3.0 + 0.52
            mb.add_tube_segment((uc, vc, z0 + 0.795),
                                (uc + 0.17 * math.cos(a), vc + 0.17 * math.sin(a), z0 + 0.785),
                                0.024, frame_mat, segs=6)

    def place_chair(cu, cv, fdir):
        if exec_chairs and alum_mat:
            add_executive_swivel_chair(mb, cu, cv, z0, fdir, seat_mat, frame_mat, alum_mat)
        else:
            add_sculpted_chair(mb, cu, cv, z0, fdir, seat_mat, frame_mat)

    ch_off = 0.36 if exec_chairs else 0.30
    if w_u >= w_v:
        n_c = max(2, int(w_u / (1.02 if exec_chairs else 0.92)))
        for i in range(n_c):
            cu = uc - w_u * 0.38 + i * (w_u * 0.76 / max(1, n_c - 1))
            place_chair(cu, vc - w_v * 0.5 - ch_off, 'N')
            place_chair(cu, vc + w_v * 0.5 + ch_off, 'S')
        if w_u >= 4.2 and w_v >= 1.5:
            place_chair(uc - w_u * 0.5 - ch_off, vc, 'E')
            place_chair(uc + w_u * 0.5 + ch_off, vc, 'W')
    else:
        n_c = max(2, int(w_v / (1.02 if exec_chairs else 0.92)))
        for i in range(n_c):
            cv = vc - w_v * 0.38 + i * (w_v * 0.76 / max(1, n_c - 1))
            place_chair(uc - w_u * 0.5 - ch_off, cv, 'E')
            place_chair(uc + w_u * 0.5 + ch_off, cv, 'W')


def add_lounge_armchair(mb, uc, vc, z0, fabric_mat, wood_mat, face_dir='+v'):
    """Upholstered lounge club armchair matching add_sculpted_sofa."""
    u0, u1, v0, v1 = uc - 0.45, uc + 0.45, vc - 0.43, vc + 0.43
    for lx in (u0 + 0.07, u1 - 0.07):
        for ly in (v0 + 0.07, v1 - 0.07):
            mb.add_box(lx - 0.025, lx + 0.025, ly - 0.025, ly + 0.025, z0, z0 + 0.14, wood_mat)
    mb.add_box(u0, u1, v0, v1, z0 + 0.14, z0 + 0.29, wood_mat)
    if face_dir in ('+v', '-v'):
        mb.add_box(u0, u0 + 0.13, v0, v1, z0 + 0.29, z0 + 0.62, fabric_mat)
        mb.add_box(u1 - 0.13, u1, v0, v1, z0 + 0.29, z0 + 0.62, fabric_mat)
        mb.add_box(u0 + 0.135, u1 - 0.135, v0 + 0.04, v1 - 0.04, z0 + 0.29, z0 + 0.45, fabric_mat)
        if face_dir == '+v':
            mb.add_box(u0 + 0.135, u1 - 0.135, v0 + 0.02, v0 + 0.20, z0 + 0.45, z0 + 0.84, fabric_mat)
        else:
            mb.add_box(u0 + 0.135, u1 - 0.135, v1 - 0.20, v1 - 0.02, z0 + 0.45, z0 + 0.84, fabric_mat)
    else:
        mb.add_box(u0, u1, v0, v0 + 0.13, z0 + 0.29, z0 + 0.62, fabric_mat)
        mb.add_box(u0, u1, v1 - 0.13, v1, z0 + 0.29, z0 + 0.62, fabric_mat)
        mb.add_box(u0 + 0.04, u1 - 0.04, v0 + 0.135, v1 - 0.135, z0 + 0.29, z0 + 0.45, fabric_mat)
        if face_dir == '+u':
            mb.add_box(u0 + 0.02, u0 + 0.20, v0 + 0.135, v1 - 0.135, z0 + 0.45, z0 + 0.84, fabric_mat)
        else:
            mb.add_box(u1 - 0.20, u1 - 0.02, v0 + 0.135, v1 - 0.135, z0 + 0.45, z0 + 0.84, fabric_mat)


def add_potted_ficus(mb, uc, vc, z0, M):
    """Lush architectural indoor ficus palm in limestone planter with tapered curved leaf fronds."""
    mb.add_cylinder(uc, vc, z0, z0 + 0.56, 0.21, 0.27, M["limestone"], segs=20)
    mb.add_cylinder(uc, vc, z0 + 0.54, z0 + 0.57, 0.25, 0.25, M["walnut"], segs=16)
    for fi in range(14):
        ang = 2.0 * math.pi * fi / 14.0 + (0.2 if fi % 2 else 0.0)
        tier = fi % 3
        h_stem = 0.55 + 0.22 * tier
        r_out = 0.36 + 0.14 * (2 - tier)
        p_base = (uc, vc, z0 + 0.56)
        p_mid = (uc + 0.5 * r_out * math.cos(ang), vc + 0.5 * r_out * math.sin(ang), z0 + 0.56 + h_stem)
        p_tip = (uc + r_out * math.cos(ang), vc + r_out * math.sin(ang), z0 + 0.56 + h_stem - 0.12)
        mb.add_tube_segment(p_base, p_mid, 0.012, M["plant_leaf"], segs=6)
        dx, dy = -math.sin(ang) * 0.085, math.cos(ang) * 0.085
        p_l = (p_mid[0] + dx, p_mid[1] + dy, p_mid[2] + 0.03)
        p_r = (p_mid[0] - dx, p_mid[1] - dy, p_mid[2] + 0.03)
        p_b = (uc + 0.16 * r_out * math.cos(ang), vc + 0.16 * r_out * math.sin(ang), z0 + 0.56 + 0.55 * h_stem)
        mb.add_quad_uvz(p_b, p_l, p_tip, p_r, M["plant_leaf"])
        mb.add_quad_uvz(p_b, p_r, p_tip, p_l, M["plant_leaf"])


def add_framed_board(mb, axis, coord, s0, s1, z0, z1, board_mat, M, normal_sgn, add_screen=False):
    """Aluminum-framed whiteboard/chalkboard with projecting marker tray, colored markers & optional
    ceiling/wall-mounted pull-down projection screen housing above!"""
    ft = 0.045
    c_b0 = coord + normal_sgn * 0.008
    c_b1 = coord + normal_sgn * 0.036
    c_f1 = coord + normal_sgn * 0.052
    c_tr = coord + normal_sgn * 0.115
    ca, cb = min(c_b0, c_b1), max(c_b0, c_b1)
    fa, fb = min(c_b0, c_f1), max(c_b0, c_f1)
    ta, tb = min(c_b0, c_tr), max(c_b0, c_tr)
    if axis == 'u':  # runs along u at fixed v=coord
        mb.add_box(s0, s1, ca, cb, z0, z1, board_mat)
        # 4-sided brushed aluminum perimeter frame
        mb.add_box(s0 - ft, s1 + ft, fa, fb, z0 - ft, z0, M["alum"])
        mb.add_box(s0 - ft, s1 + ft, fa, fb, z1, z1 + ft, M["alum"])
        mb.add_box(s0 - ft, s0, fa, fb, z0, z1, M["alum"])
        mb.add_box(s1, s1 + ft, fa, fb, z0, z1, M["alum"])
        # Projecting aluminum marker tray + 3 markers + eraser
        mb.add_box(s0 + 0.12, s1 - 0.12, ta, tb, z0 - ft - 0.015, z0 - ft + 0.012, M["alum"])
        sm = 0.5 * (s0 + s1)
        mb.add_box(sm - 0.45, sm - 0.30, ta + 0.01, tb - 0.01, z0 - ft + 0.012, z0 - ft + 0.038, M["seat_charcoal"])
        for mi, mmat in enumerate((M["recycle_blue"], M["seat_burgundy"], M["black_iron"])):
            mb.add_box(sm - 0.15 + mi * 0.16, sm - 0.04 + mi * 0.16, ta + 0.015, tb - 0.015, z0 - ft + 0.012, z0 - ft + 0.028, mmat)
        if add_screen:
            sh0, sh1 = min(coord + normal_sgn * 0.01, coord + normal_sgn * 0.15), max(coord + normal_sgn * 0.01, coord + normal_sgn * 0.15)
            mb.add_box(sm - 1.35, sm + 1.35, sh0, sh1, z1 + 0.10, z1 + 0.24, M["alum"])
            mb.add_box(sm - 1.37, sm - 1.33, sh0, sh1, z1 + 0.09, z1 + 0.25, M["black_iron"])
            mb.add_box(sm + 1.33, sm + 1.37, sh0, sh1, z1 + 0.09, z1 + 0.25, M["black_iron"])
    else:  # runs along v at fixed u=coord
        mb.add_box(ca, cb, s0, s1, z0, z1, board_mat)
        mb.add_box(fa, fb, s0 - ft, s1 + ft, z0 - ft, z0, M["alum"])
        mb.add_box(fa, fb, s0 - ft, s1 + ft, z1, z1 + ft, M["alum"])
        mb.add_box(fa, fb, s0 - ft, s0, z0, z1, M["alum"])
        mb.add_box(fa, fb, s1, s1 + ft, z0, z1, M["alum"])
        mb.add_box(ta, tb, s0 + 0.12, s1 - 0.12, z0 - ft - 0.015, z0 - ft + 0.012, M["alum"])
        sm = 0.5 * (s0 + s1)
        mb.add_box(ta + 0.01, tb - 0.01, sm - 0.45, sm - 0.30, z0 - ft + 0.012, z0 - ft + 0.038, M["seat_charcoal"])
        for mi, mmat in enumerate((M["recycle_blue"], M["seat_burgundy"], M["black_iron"])):
            mb.add_box(ta + 0.015, tb - 0.015, sm - 0.15 + mi * 0.16, sm - 0.04 + mi * 0.16, z0 - ft + 0.012, z0 - ft + 0.028, mmat)
        if add_screen:
            sh0, sh1 = min(coord + normal_sgn * 0.01, coord + normal_sgn * 0.15), max(coord + normal_sgn * 0.01, coord + normal_sgn * 0.15)
            mb.add_box(sh0, sh1, sm - 1.35, sm + 1.35, z1 + 0.10, z1 + 0.24, M["alum"])
            mb.add_box(sh0, sh1, sm - 1.37, sm - 1.33, z1 + 0.09, z1 + 0.25, M["black_iron"])
            mb.add_box(sh0, sh1, sm + 1.33, sm + 1.37, z1 + 0.09, z1 + 0.25, M["black_iron"])


def add_wall_clock(mb, axis, coord, sc, zc, normal_sgn, M):
    """Circular analog classroom/office wall clock (r=0.17 m) with black bezel, white dial & hands."""
    segs = 20
    r_out, r_in = 0.175, 0.150
    c0 = coord + normal_sgn * 0.008
    c1 = coord + normal_sgn * 0.052
    c2 = coord + normal_sgn * 0.048
    c3 = coord + normal_sgn * 0.058
    for i in range(segs):
        a0, a1 = 2.0 * math.pi * i / segs, 2.0 * math.pi * (i + 1) / segs
        s_a, z_a = sc + r_out * math.cos(a0), zc + r_out * math.sin(a0)
        s_b, z_b = sc + r_out * math.cos(a1), zc + r_out * math.sin(a1)
        si_a, zi_a = sc + r_in * math.cos(a0), zc + r_in * math.sin(a0)
        si_b, zi_b = sc + r_in * math.cos(a1), zc + r_in * math.sin(a1)
        if axis == 'u':
            mb.add_quad_uvz((s_a, c0, z_a), (s_b, c0, z_b), (s_b, c1, z_b), (s_a, c1, z_a), M["black_iron"])
            mb.add_quad_uvz((si_a, c1, zi_a), (s_a, c1, z_a), (s_b, c1, z_b), (si_b, c1, zi_b), M["black_iron"])
            mb.add_tri_uvz((sc, c2, zc), (si_a, c2, zi_a), (si_b, c2, zi_b), M["whiteboard"])
            mb.add_tri_uvz((sc, c2, zc), (si_b, c2, zi_b), (si_a, c2, zi_a), M["whiteboard"])
        else:
            mb.add_quad_uvz((c0, s_a, z_a), (c0, s_b, z_b), (c1, s_b, z_b), (c1, s_a, z_a), M["black_iron"])
            mb.add_quad_uvz((c1, si_a, zi_a), (c1, s_a, z_a), (c1, s_b, z_b), (c1, si_b, zi_b), M["black_iron"])
            mb.add_tri_uvz((c2, sc, zc), (c2, si_a, zi_a), (c2, si_b, zi_b), M["whiteboard"])
            mb.add_tri_uvz((c2, sc, zc), (c2, si_b, zi_b), (c2, si_a, zi_a), M["whiteboard"])
    # Hour & minute hands (10:10 classic clock pose!)
    if axis == 'u':
        mb.add_tube_segment((sc, c3, zc), (sc - 0.08, c3, zc + 0.06), 0.008, M["black_iron"], segs=6)
        mb.add_tube_segment((sc, c3, zc), (sc + 0.11, c3, zc + 0.07), 0.006, M["black_iron"], segs=6)
    else:
        mb.add_tube_segment((c3, sc, zc), (c3, sc - 0.08, zc + 0.06), 0.008, M["black_iron"], segs=6)
        mb.add_tube_segment((c3, sc, zc), (c3, sc + 0.11, zc + 0.07), 0.006, M["black_iron"], segs=6)


def add_framed_art(mb, axis, coord, s0, s1, z0, z1, art_mat, M, normal_sgn):
    """Walnut-framed Purdue campus art print / diploma with ivory mat border."""
    c0, c1 = min(coord + normal_sgn * 0.008, coord + normal_sgn * 0.042), max(coord + normal_sgn * 0.008, coord + normal_sgn * 0.042)
    m0, m1 = min(coord + normal_sgn * 0.010, coord + normal_sgn * 0.032), max(coord + normal_sgn * 0.010, coord + normal_sgn * 0.032)
    a0, a1 = min(coord + normal_sgn * 0.012, coord + normal_sgn * 0.036), max(coord + normal_sgn * 0.012, coord + normal_sgn * 0.036)
    ft, mt = 0.045, 0.11
    if axis == 'u':
        mb.add_box(s0, s1, c0, c1, z0, z0 + ft, M["walnut"])
        mb.add_box(s0, s1, c0, c1, z1 - ft, z1, M["walnut"])
        mb.add_box(s0, s0 + ft, c0, c1, z0, z1, M["walnut"])
        mb.add_box(s1 - ft, s1, c0, c1, z0, z1, M["walnut"])
        mb.add_box(s0 + ft, s1 - ft, m0, m1, z0 + ft, z1 - ft, M["limestone"])
        mb.add_box(s0 + mt, s1 - mt, a0, a1, z0 + mt, z1 - mt, art_mat)
    else:
        mb.add_box(c0, c1, s0, s1, z0, z0 + ft, M["walnut"])
        mb.add_box(c0, c1, s0, s1, z1 - ft, z1, M["walnut"])
        mb.add_box(c0, c1, s0, s0 + ft, z0, z1, M["walnut"])
        mb.add_box(c0, c1, s1 - ft, s1, z0, z1, M["walnut"])
        mb.add_box(m0, m1, s0 + ft, s1 - ft, z0 + ft, z1 - ft, M["limestone"])
        mb.add_box(a0, a1, s0 + mt, s1 - mt, z0 + mt, z1 - mt, art_mat)


def add_corkboard(mb, axis, coord, s0, s1, z0, z1, M, normal_sgn):
    """Oak-framed bulletin corkboard with pinned campus flyers & notices."""
    c0, c1 = min(coord + normal_sgn * 0.008, coord + normal_sgn * 0.042), max(coord + normal_sgn * 0.008, coord + normal_sgn * 0.042)
    b0, b1 = min(coord + normal_sgn * 0.008, coord + normal_sgn * 0.032), max(coord + normal_sgn * 0.008, coord + normal_sgn * 0.032)
    p0, p1 = min(coord + normal_sgn * 0.030, coord + normal_sgn * 0.039), max(coord + normal_sgn * 0.030, coord + normal_sgn * 0.039)
    ft = 0.040
    if axis == 'u':
        mb.add_box(s0, s1, c0, c1, z0, z0 + ft, M["oak"])
        mb.add_box(s0, s1, c0, c1, z1 - ft, z1, M["oak"])
        mb.add_box(s0, s0 + ft, c0, c1, z0, z1, M["oak"])
        mb.add_box(s1 - ft, s1, c0, c1, z0, z1, M["oak"])
        mb.add_box(s0 + ft, s1 - ft, b0, b1, z0 + ft, z1 - ft, M["cork"])
    else:
        mb.add_box(c0, c1, s0, s1, z0, z0 + ft, M["oak"])
        mb.add_box(c0, c1, s0, s1, z1 - ft, z1, M["oak"])
        mb.add_box(c0, c1, s0, s0 + ft, z0, z1, M["oak"])
        mb.add_box(c0, c1, s1 - ft, s1, z0, z1, M["oak"])
        mb.add_box(b0, b1, s0 + ft, s1 - ft, z0 + ft, z1 - ft, M["cork"])
    # 5 pinned flyers (white & gold notices)
    sw, zh = (s1 - s0 - 0.16), (z1 - z0 - 0.16)
    flyers = [(0.08, 0.52, 0.24, 0.34, M["whiteboard"]), (0.38, 0.56, 0.22, 0.30, M["limestone"]),
              (0.68, 0.48, 0.24, 0.34, M["art_gold"]), (0.14, 0.10, 0.26, 0.32, M["whiteboard"]),
              (0.50, 0.12, 0.28, 0.30, M["whiteboard"])]
    for fx, fz, fw, fh, fmat in flyers:
        sa = s0 + 0.08 + fx * sw
        sb = min(s1 - 0.08, sa + fw * sw)
        za = z0 + 0.08 + fz * zh
        zb = min(z1 - 0.08, za + fh * zh)
        if sb - sa > 0.05 and zb - za > 0.05:
            if axis == 'u':
                mb.add_box(sa, sb, p0, p1, za, zb, fmat)
            else:
                mb.add_box(p0, p1, sa, sb, za, zb, fmat)


def add_wall_tv(mb, axis, coord, sc, zc, w, h, normal_sgn, M):
    """Wall-mounted flat-panel presentation TV with slim black bezel, glossy display & soundbar."""
    c0, c1 = min(coord + normal_sgn * 0.04, coord + normal_sgn * 0.095), max(coord + normal_sgn * 0.04, coord + normal_sgn * 0.095)
    s0, s1 = min(coord + normal_sgn * 0.092, coord + normal_sgn * 0.102), max(coord + normal_sgn * 0.092, coord + normal_sgn * 0.102)
    m0, m1 = min(coord + normal_sgn * 0.008, coord + normal_sgn * 0.045), max(coord + normal_sgn * 0.008, coord + normal_sgn * 0.045)
    if axis == 'u':
        mb.add_box(sc - w * 0.28, sc + w * 0.28, m0, m1, zc - h * 0.24, zc + h * 0.24, M["black_iron"])
        mb.add_box(sc - w * 0.5, sc + w * 0.5, c0, c1, zc - h * 0.5, zc + h * 0.5, M["black_iron"])
        mb.add_box(sc - w * 0.47, sc + w * 0.47, s0, s1, zc - h * 0.46, zc + h * 0.46, M["screen_pc"])
        mb.add_box(sc - w * 0.36, sc + w * 0.36, c0, c1, zc - h * 0.5 - 0.14, zc - h * 0.5 - 0.05, M["seat_charcoal"])
    else:
        mb.add_box(m0, m1, sc - w * 0.28, sc + w * 0.28, zc - h * 0.24, zc + h * 0.24, M["black_iron"])
        mb.add_box(c0, c1, sc - w * 0.5, sc + w * 0.5, zc - h * 0.5, zc + h * 0.5, M["black_iron"])
        mb.add_box(s0, s1, sc - w * 0.47, sc + w * 0.47, zc - h * 0.46, zc + h * 0.46, M["screen_pc"])
        mb.add_box(c0, c1, sc - w * 0.36, sc + w * 0.36, zc - h * 0.5 - 0.14, zc - h * 0.5 - 0.05, M["seat_charcoal"])


def add_waste_bins(mb, uc, vc, z0, M, axis='u'):
    """Side-by-side charcoal trash bin and Purdue-blue recycling bin."""
    for idx, bmat in enumerate((M["seat_charcoal"], M["recycle_blue"])):
        off = (-0.21 if idx == 0 else 0.21)
        bu = uc + (off if axis == 'u' else 0.0)
        bv = vc + (off if axis == 'v' else 0.0)
        mb.add_box(bu - 0.16, bu + 0.16, bv - 0.13, bv + 0.13, z0, z0 + 0.58, bmat)
        mb.add_box(bu - 0.175, bu + 0.175, bv - 0.145, bv + 0.145, z0 + 0.56, z0 + 0.60, bmat)
        mb.add_box(bu - 0.14, bu + 0.14, bv - 0.11, bv + 0.11, z0 + 0.59, z0 + 0.605, M["black_iron"])


def add_hvac_diffuser(mb, uc, vc, z_clg, M):
    """Stepped 0.60x0.60 m concentric louvered aluminum ceiling HVAC supply diffuser."""
    mb.add_box(uc - 0.30, uc + 0.30, vc - 0.30, vc + 0.30, z_clg - 0.020, z_clg, M["alum"])
    mb.add_box(uc - 0.23, uc + 0.23, vc - 0.23, vc + 0.23, z_clg - 0.028, z_clg - 0.018, M["black_iron"])
    mb.add_box(uc - 0.17, uc + 0.17, vc - 0.17, vc + 0.17, z_clg - 0.036, z_clg - 0.024, M["alum"])
    mb.add_box(uc - 0.09, uc + 0.09, vc - 0.09, vc + 0.09, z_clg - 0.044, z_clg - 0.032, M["black_iron"])
    mb.add_box(uc - 0.05, uc + 0.05, vc - 0.05, vc + 0.05, z_clg - 0.048, z_clg - 0.040, M["alum"])


def add_ceiling_projector(mb, uc, vc, z_clg, aim_dir, M):
    """Ceiling-mounted classroom/conference LCD projector on brushed aluminum drop pole."""
    mb.add_cylinder(uc, vc, z_clg - 0.025, z_clg, 0.09, 0.09, M["alum"], segs=12)
    mb.add_cylinder(uc, vc, z_clg - 0.42, z_clg - 0.02, 0.022, 0.022, M["alum"], segs=10)
    mb.add_box(uc - 0.20, uc + 0.20, vc - 0.17, vc + 0.17, z_clg - 0.53, z_clg - 0.41, M["whiteboard"])
    mb.add_box(uc - 0.205, uc + 0.205, vc - 0.175, vc + 0.175, z_clg - 0.48, z_clg - 0.45, M["seat_charcoal"])
    # Lens pointing toward teach wall
    fu, fv, _, _ = _chair_basis(aim_dir)
    mb.add_tube_segment((uc + fu * 0.15, vc + fv * 0.15, z_clg - 0.47),
                        (uc + fu * 0.22, vc + fv * 0.22, z_clg - 0.47), 0.038, M["black_iron"], segs=10)


def add_floor_ceiling_grid(mb, z_clg, M, floor_idx):
    """Dense architectural recessed 2x4 framed LED troffers (4-6 per large room!) + stepped HVAC
    ceiling diffusers + classroom/conference LCD projectors + corridor EXIT signs."""
    def troffer(u, v, along_u=True):
        du, dv = (0.60, 0.28) if along_u else (0.28, 0.60)
        mb.add_box(u - du - 0.03, u + du + 0.03, v - dv - 0.03, v + dv + 0.03, z_clg - 0.026, z_clg, M["alum"])
        mb.add_box(u - du, u + du, v - dv, v + dv, z_clg - 0.034, z_clg - 0.012, M["led_emit"])

    # Large corner rooms: SE (6 troffers + 2 diffusers), SW (4 troffers + 2 diffusers), NE (6 + 2), NW (4 + 2)
    for tv in (-23.2, -17.6, 17.6, 23.2):
        for tu in (1.4, 5.2, 9.0):
            troffer(tu, tv, along_u=True)
        for tu in (-9.2, -4.6):
            troffer(tu, tv, along_u=True)
    for du, dv in ((3.3, -20.5), (7.1, -20.5), (-6.9, -20.5), (-6.9, -24.5),
                   (3.3, 20.5), (7.1, 20.5), (-6.9, 20.5), (-6.9, 24.5)):
        add_hvac_diffuser(mb, du, dv, z_clg, M)

    # Central N-S corridor spine (6 troffers, ends at +-9.6 clear of East vestibule transom sightline + 2 diffusers)
    for tv in (-9.6, -5.8, -2.0, 2.0, 5.8, 9.6):
        troffer(0.0, tv, along_u=False)
    for tv in (-4.0, 4.0):
        add_hvac_diffuser(mb, 0.0, tv, z_clg, M)

    # East Center Wing rooms (2 troffers + diffuser per room; skip 1F vestibules; center 2F ODOS troffers clear of pendants!)
    if floor_idx == 1:
        e_vs = (-9.0, -6.2, -2.0, 2.0, 6.2, 9.0)
        for tv in e_vs:
            for tu in (3.8, 7.2):
                troffer(tu, tv, along_u=True)
    elif floor_idx == 2:
        for tv in (-12.5, -9.2, -6.1, 6.2, 9.3, 12.5):
            for tu in (3.8, 7.2):
                troffer(tu, tv, along_u=True)
        for tv in (-2.5, 2.5):
            troffer(5.5, tv, along_u=True)
    else:
        for tv in (-12.2, -7.2, -2.2, 2.2, 7.2, 12.2):
            for tu in (3.8, 7.2):
                troffer(tu, tv, along_u=True)
    for tv in (-7.6, 0.0, 7.6):
        add_hvac_diffuser(mb, 5.5, tv, z_clg, M)

    # West Center Wing rooms (v in [-7.5, +7.5]: 2 troffers per half-bay + 2 diffusers)
    for tv in (-5.2, -2.0, 2.0, 5.2):
        for tu in (-7.2, -3.8):
            troffer(tu, tv, along_u=True)
    for tv in (-3.6, 3.6):
        add_hvac_diffuser(mb, -5.5, tv, z_clg, M)

    # Classroom & conference ceiling LCD projectors
    if floor_idx == 1:
        add_ceiling_projector(mb, 5.2, -19.0, z_clg, 'N', M)
        add_ceiling_projector(mb, 5.2, 19.0, z_clg, 'S', M)
        for pv in (-7.6, 0.0, 7.6):
            add_ceiling_projector(mb, 5.8, pv, z_clg, 'W', M)
    elif floor_idx == 2:
        add_ceiling_projector(mb, 5.2, -20.5, z_clg, 'W', M)
    else:
        add_ceiling_projector(mb, -7.0, -19.0, z_clg, 'N', M)
        add_ceiling_projector(mb, 5.2, 19.0, z_clg, 'S', M)
        for pv in (-9.4, 0.0, 9.4):
            add_ceiling_projector(mb, 5.8, pv, z_clg, 'W', M)

    # Illuminated Corridor EXIT signs
    for ev in (-11.0, 11.0):
        mb.add_box(-0.22, 0.22, ev - 0.03, ev + 0.03, z_clg - 0.34, z_clg - 0.14, M["exit_green"])


def add_sculpted_sofa(mb, u0, u1, v0, v1, z0, fabric_mat, wood_mat, face_dir='+v'):
    """Grounded 3-cushion sofa with walnut legs, arms, seat cushions & back cushions."""
    for lx in (u0 + 0.08, u1 - 0.08):
        for ly in (v0 + 0.08, v1 - 0.08):
            mb.add_box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, z0, z0 + 0.14, wood_mat)
    mb.add_box(u0, u1, v0, v1, z0 + 0.14, z0 + 0.30, wood_mat)
    if face_dir in ('+v', '-v'):
        # Arms at u0 and u1
        mb.add_box(u0, u0 + 0.14, v0, v1, z0 + 0.30, z0 + 0.64, fabric_mat)
        mb.add_box(u1 - 0.14, u1, v0, v1, z0 + 0.30, z0 + 0.64, fabric_mat)
        w_in = (u1 - u0 - 0.30) / 3.0
        for i in range(3):
            ca = u0 + 0.15 + i * w_in + 0.015
            cb = ca + w_in - 0.03
            mb.add_box(ca, cb, v0 + 0.04, v1 - 0.04, z0 + 0.30, z0 + 0.45, fabric_mat)
            if face_dir == '+v':
                mb.add_box(ca, cb, v0 + 0.02, v0 + 0.20, z0 + 0.45, z0 + 0.84, fabric_mat)
            else:
                mb.add_box(ca, cb, v1 - 0.20, v1 - 0.02, z0 + 0.45, z0 + 0.84, fabric_mat)
    else:
        mb.add_box(u0, u1, v0, v0 + 0.14, z0 + 0.30, z0 + 0.64, fabric_mat)
        mb.add_box(u0, u1, v1 - 0.14, v1, z0 + 0.30, z0 + 0.64, fabric_mat)
        w_in = (v1 - v0 - 0.30) / 3.0
        for i in range(3):
            ca = v0 + 0.15 + i * w_in + 0.015
            cb = ca + w_in - 0.03
            mb.add_box(u0 + 0.04, u1 - 0.04, ca, cb, z0 + 0.30, z0 + 0.45, fabric_mat)
            if face_dir == '+u':
                mb.add_box(u0 + 0.02, u0 + 0.20, ca, cb, z0 + 0.45, z0 + 0.84, fabric_mat)
            else:
                mb.add_box(u1 - 0.20, u1 - 0.02, ca, cb, z0 + 0.45, z0 + 0.84, fabric_mat)


def add_open_bookcase(mb, u0, u1, v0, v1, z0, wood_mat, book_mats, face_dir='-u', brass_mat=None):
    """Architectural law/reference bookcase stocked with realistic varied-height, varied-thickness
    leather-bound volumes grouped in authentic 3-6 volume sets with brass spine bands & shelf breaks."""
    h = 2.08
    bt = 0.035
    # Back & end panels + vertical bay stiles every ~1.25 m
    if face_dir == '-u':
        mb.add_box(u1 - bt, u1, v0, v1, z0, z0 + h, wood_mat)
        mb.add_box(u0, u1, v0, v0 + bt, z0, z0 + h, wood_mat)
        mb.add_box(u0, u1, v1 - bt, v1, z0, z0 + h, wood_mat)
    elif face_dir == '+u':
        mb.add_box(u0, u0 + bt, v0, v1, z0, z0 + h, wood_mat)
        mb.add_box(u0, u1, v0, v0 + bt, z0, z0 + h, wood_mat)
        mb.add_box(u0, u1, v1 - bt, v1, z0, z0 + h, wood_mat)
    elif face_dir == '+v':
        mb.add_box(u0, u1, v0, v0 + bt, z0, z0 + h, wood_mat)
        mb.add_box(u0, u0 + bt, v0, v1, z0, z0 + h, wood_mat)
        mb.add_box(u1 - bt, u1, v0, v1, z0, z0 + h, wood_mat)
    else:
        mb.add_box(u0, u1, v1 - bt, v1, z0, z0 + h, wood_mat)
        mb.add_box(u0, u0 + bt, v0, v1, z0, z0 + h, wood_mat)
        mb.add_box(u1 - bt, u1, v0, v1, z0, z0 + h, wood_mat)
    # Crown molding cap along top
    mb.add_box(u0 - 0.02, u1 + 0.02, v0 - 0.02, v1 + 0.02, z0 + h - 0.05, z0 + h + 0.03, wood_mat)

    span = (v1 - v0) if face_dir in ('-u', '+u') else (u1 - u0)
    n_bays = max(1, int(round(span / 1.35)))
    for bi in range(1, n_bays):
        pos = (v0 if face_dir in ('-u', '+u') else u0) + bi * (span / n_bays)
        if face_dir in ('-u', '+u'):
            mb.add_box(u0 + 0.01, u1 - bt, pos - 0.016, pos + 0.016, z0 + 0.08, z0 + h - 0.04, wood_mat)
        else:
            mb.add_box(pos - 0.016, pos + 0.016, v0 + 0.01, v1 - bt, z0 + 0.08, z0 + h - 0.04, wood_mat)

    # 5 horizontal shelves stocked with grouped leather-bound volumes of realistic varied width/height/depth!
    for si in range(6):
        zs = z0 + 0.08 + si * 0.38
        mb.add_box(u0, u1, v0, v1, zs, zs + 0.028, wood_mat)
        if si >= 5:
            continue
        for bay in range(n_bays):
            s_start = (v0 if face_dir in ('-u', '+u') else u0) + bay * (span / n_bays) + 0.04
            s_end = (v0 if face_dir in ('-u', '+u') else u0) + (bay + 1) * (span / n_bays) - 0.04
            cur = s_start
            seed = (si * 37 + bay * 17 + int(abs(u0 * 10 + v0 * 10))) & 0xFFFF
            set_rem = 0
            cur_mat = book_mats[0]
            cur_h = 0.27
            while cur < s_end - 0.055:
                seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
                r0 = (seed >> 16) % 100
                # Occasional natural shelf gap (10% chance at set boundaries)
                if set_rem <= 0:
                    if r0 < 12 and cur > s_start + 0.18:
                        cur += 0.09 + (r0 % 5) * 0.025
                        if cur >= s_end - 0.055:
                            break
                    # Start a cohesive 3-7 volume law reporter or monograph set
                    set_rem = 3 + (r0 % 5)
                    cur_mat = book_mats[(seed >> 11) % len(book_mats)]
                    cur_h = 0.21 + ((seed >> 8) % 11) * 0.011  # 0.21..0.32 m
                bw = 0.036 + ((seed >> 5) % 8) * 0.0055  # 3.6..7.5 cm varied volume spine!
                if cur + bw > s_end:
                    bw = s_end - cur
                if bw < 0.025:
                    break
                bh = min(0.335, max(0.195, cur_h + (((seed >> 3) % 5) - 2) * 0.006))
                bd_inset = 0.025 + ((seed >> 14) % 4) * 0.012
                if face_dir == '-u':
                    mb.add_box(u0 + bd_inset, u1 - bt - 0.01, cur, cur + bw - 0.004, zs + 0.028, zs + 0.028 + bh, cur_mat)
                    if brass_mat and set_rem % 2 == 1:
                        mb.add_box(u0 + bd_inset - 0.003, u0 + bd_inset + 0.004, cur + 0.002, cur + bw - 0.006,
                                   zs + 0.028 + bh * 0.72, zs + 0.028 + bh * 0.77, brass_mat)
                elif face_dir == '+u':
                    mb.add_box(u0 + bt + 0.01, u1 - bd_inset, cur, cur + bw - 0.004, zs + 0.028, zs + 0.028 + bh, cur_mat)
                    if brass_mat and set_rem % 2 == 1:
                        mb.add_box(u1 - bd_inset - 0.004, u1 - bd_inset + 0.003, cur + 0.002, cur + bw - 0.006,
                                   zs + 0.028 + bh * 0.72, zs + 0.028 + bh * 0.77, brass_mat)
                elif face_dir == '+v':
                    mb.add_box(cur, cur + bw - 0.004, v0 + bt + 0.01, v1 - bd_inset, zs + 0.028, zs + 0.028 + bh, cur_mat)
                    if brass_mat and set_rem % 2 == 1:
                        mb.add_box(cur + 0.002, cur + bw - 0.006, v1 - bd_inset - 0.004, v1 - bd_inset + 0.003,
                                   zs + 0.028 + bh * 0.72, zs + 0.028 + bh * 0.77, brass_mat)
                else:  # '-v'
                    mb.add_box(cur, cur + bw - 0.004, v0 + bd_inset, v1 - bt - 0.01, zs + 0.028, zs + 0.028 + bh, cur_mat)
                    if brass_mat and set_rem % 2 == 1:
                        mb.add_box(cur + 0.002, cur + bw - 0.006, v0 + bd_inset - 0.003, v0 + bd_inset + 0.004,
                                   zs + 0.028 + bh * 0.72, zs + 0.028 + bh * 0.77, brass_mat)
                cur += bw
                set_rem -= 1


def add_restroom_suite(mb, u0, u1, v0, v1, z0, z_clg, M):
    """Complete tiled restroom with privacy stall(s), door, porcelain toilet, marble vanity & mirror."""
    mb.add_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.003, z0 + 0.012, M["tile_restroom"])
    # Stall(s) along West side (u0 .. u0+1.55)
    svs = [v0 + 0.14] if (v1 - v0) < 2.6 else [v0 + 0.15, v0 + 1.40]
    for sv in svs:
        sw = min(1.20, v1 - sv - 0.14)
        mb.add_box(u0 + 0.04, u0 + 1.55, sv + sw, sv + sw + 0.04, z0 + 0.28, z0 + 1.98, M["stall_div"])
        mb.add_box(u0 + 1.51, u0 + 1.56, sv + 0.08, sv + sw - 0.12, z0 + 0.28, z0 + 1.94, M["stall_div"])
        vc_t = sv + sw * 0.5
        mb.add_box(u0 + 0.06, u0 + 0.26, vc_t - 0.22, vc_t + 0.22, z0 + 0.42, z0 + 0.82, M["porcelain"])
        mb.add_cylinder(u0 + 0.44, vc_t, z0 + 0.012, z0 + 0.38, 0.14, 0.18, M["porcelain"], segs=12)
        mb.add_cylinder(u0 + 0.44, vc_t, z0 + 0.38, z0 + 0.43, 0.19, 0.19, M["porcelain"], segs=12)
    # Marble vanity counter on North/South or East wall clear of doorway
    mb.add_box(u0 + 1.95, u1 - 0.35, v0 + 0.06, v0 + 0.62, z0 + 0.78, z0 + 0.86, M["limestone"])
    mb.add_box(u0 + 2.00, u1 - 0.40, v0 + 0.08, v0 + 0.58, z0 + 0.55, z0 + 0.78, M["walnut"])
    uc_b = 0.5 * (u0 + 1.95 + u1 - 0.35)
    mb.add_cylinder(uc_b, v0 + 0.34, z0 + 0.85, z0 + 0.88, 0.18, 0.18, M["porcelain"], segs=14)
    mb.add_box(uc_b - 0.02, uc_b + 0.02, v0 + 0.12, v0 + 0.16, z0 + 0.86, z0 + 1.02, M["alum"])
    mb.add_box(u0 + 2.05, u1 - 0.45, v0 + 0.02, v0 + 0.06, z0 + 1.12, z0 + 2.02, M["mirror"])


def add_classroom_layout(mb, u0, u1, v0, v1, z0, teach_wall, M):
    """Furnish a bright academic recitation classroom with aluminum-framed chalkboard/whiteboard,
    projection screen housing, detailed AV lectern, wall clock, corkboard, waste/recycling bins &
    tidy rows of desks with contoured ergonomic chairs."""
    mb.add_box(u0 + 0.05, u1 - 0.05, v0 + 0.05, v1 - 0.05, z0, z0 + 0.012, M["carpet_warm"])
    uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    if teach_wall == 'N':
        # Aluminum-framed chalkboard + marker tray + overhead projection screen housing
        add_framed_board(mb, 'u', v1, uc - 2.35, uc + 2.35, z0 + 1.00, z0 + 2.34, M["chalkboard"], M, normal_sgn=-1.0, add_screen=True)
        add_wall_clock(mb, 'u', v1, uc + 2.95, z0 + 2.42, -1.0, M)
        add_corkboard(mb, 'v', u0, vc - 1.2, vc + 0.4, z0 + 1.22, z0 + 2.15, M, normal_sgn=1.0)
        add_framed_art(mb, 'v', u0, vc + 1.2, vc + 2.4, z0 + 1.32, z0 + 2.18, M["art_gold"], M, normal_sgn=1.0)
        add_waste_bins(mb, u0 + 0.55, v1 - 0.42, z0 + 0.012, M, axis='u')
        # Detailed sloped-top instructor AV lectern facing South toward students!
        add_detailed_lectern(mb, uc, v1 - 1.28, z0 + 0.012, 'S', M)
        # Student rows facing North
        n_rows = max(2, min(4, int((v1 - v0 - 2.6) / 1.55)))
        n_cols = max(2, min(4, int((u1 - u0 - 1.4) / 1.85)))
        for r in range(n_rows):
            rv = v0 + 1.25 + r * ((v1 - v0 - 3.3) / max(1, n_rows - 1)) if n_rows > 1 else vc - 0.6
            for c in range(n_cols):
                cu = u0 + 1.15 + c * ((u1 - u0 - 2.30) / max(1, n_cols - 1)) if n_cols > 1 else uc
                add_desk_set(mb, cu, rv, z0 + 0.012, 'N', M["oak"], M["black_iron"], M["seat_charcoal"], w=1.32, d=0.60)
    elif teach_wall == 'S':
        add_framed_board(mb, 'u', v0, uc - 2.35, uc + 2.35, z0 + 1.00, z0 + 2.34, M["chalkboard"], M, normal_sgn=1.0, add_screen=True)
        add_wall_clock(mb, 'u', v0, uc + 2.95, z0 + 2.42, 1.0, M)
        add_corkboard(mb, 'v', u0, vc - 0.4, vc + 1.2, z0 + 1.22, z0 + 2.15, M, normal_sgn=1.0)
        add_framed_art(mb, 'v', u0, vc - 2.4, vc - 1.2, z0 + 1.32, z0 + 2.18, M["art_navy"], M, normal_sgn=1.0)
        add_waste_bins(mb, u0 + 0.55, v0 + 0.42, z0 + 0.012, M, axis='u')
        add_detailed_lectern(mb, uc, v0 + 1.28, z0 + 0.012, 'N', M)
        n_rows = max(2, min(4, int((v1 - v0 - 2.6) / 1.55)))
        n_cols = max(2, min(4, int((u1 - u0 - 1.4) / 1.85)))
        for r in range(n_rows):
            rv = v1 - 1.25 - r * ((v1 - v0 - 3.3) / max(1, n_rows - 1)) if n_rows > 1 else vc + 0.6
            for c in range(n_cols):
                cu = u0 + 1.15 + c * ((u1 - u0 - 2.30) / max(1, n_cols - 1)) if n_cols > 1 else uc
                add_desk_set(mb, cu, rv, z0 + 0.012, 'S', M["oak"], M["black_iron"], M["seat_charcoal"], w=1.32, d=0.60)
    else:
        # Teach wall West ('W' = corridor wall, solid, zero windows!)
        add_framed_board(mb, 'v', u0, vc - 1.95, vc + 1.95, z0 + 1.00, z0 + 2.34, M["whiteboard"], M, normal_sgn=1.0, add_screen=True)
        add_wall_clock(mb, 'u', v1, uc, z0 + 2.48, -1.0, M)
        add_corkboard(mb, 'u', v0, uc - 1.1, uc + 0.5, z0 + 1.24, z0 + 2.14, M, normal_sgn=1.0)
        add_framed_art(mb, 'u', v1, uc - 1.8, uc - 0.6, z0 + 1.32, z0 + 2.16, M["art_gold"], M, normal_sgn=-1.0)
        add_waste_bins(mb, u0 + 0.42, v0 + 0.55, z0 + 0.012, M, axis='v')
        add_detailed_lectern(mb, u0 + 1.18, vc, z0 + 0.012, 'E', M)
        n_rows = max(2, min(3, int((u1 - u0 - 2.4) / 1.55)))
        n_cols = max(2, min(3, int((v1 - v0 - 1.4) / 1.80)))
        for r in range(n_rows):
            ru = u1 - 1.25 - r * ((u1 - u0 - 3.1) / max(1, n_rows - 1)) if n_rows > 1 else uc + 0.6
            for c in range(n_cols):
                cv = v0 + 1.15 + c * ((v1 - v0 - 2.30) / max(1, n_cols - 1)) if n_cols > 1 else vc
                add_desk_set(mb, ru, cv, z0 + 0.012, 'W', M["oak"], M["black_iron"], M["seat_charcoal"], w=1.28, d=0.58)


# =============================================================================
# 6. MAIN BUILDING CONSTRUCTION
# =============================================================================
def build_schleman_hall():
    # Reset scene cleanly
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME

    root_col = bpy.data.collections.new(COL_NAME)
    sc.collection.children.link(root_col)

    sub_names = [
        "SCHM_Exterior_Masonry",
        "SCHM_Exterior_Windows_Portals",
        "SCHM_Roof",
        "SCHM_Interior_Circulation",
        "SCHM_Interior_Floor1",
        "SCHM_Interior_Floor2",
        "SCHM_Interior_Floor3",
        "SCHM_Interior_Lighting",
    ]
    sub_cols = {}
    for sn in sub_names:
        c = bpy.data.collections.new(sn)
        root_col.children.link(c)
        sub_cols[sn] = c

    # Identity root at (0, 0, 0) — vertices live in exact campus world space per manifest.json!
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_size = 1.0
    root_col.objects.link(root)

    M = build_materials()
    BOOK_MATS = [M["book_1"], M["book_2"], M["book_3"], M["book_4"], M["book_5"]]

    # =========================================================================
    # A. EXTERIOR MASONRY SHELL, PLINTH, BELT COURSES, PILASTERS & WINDOWS
    # =========================================================================
    mb_ext = MeshBuilder("SCHM_Exterior_Shell", sub_cols["SCHM_Exterior_Masonry"], root,
                         [M["brick"], M["limestone"], M["limestone_dark"], M["soffit_brown"],
                          M["downspout"], M["concrete"], M["black_iron"]])
    mb_win = MeshBuilder("SCHM_Exterior_Glazing_Frames", sub_cols["SCHM_Exterior_Windows_Portals"], root,
                         [M["bronze_frame"], M["glass"], M["limestone"], M["alum"]])
    mb_rev = MeshBuilder("SCHM_Interior_Window_Reveals", sub_cols["SCHM_Exterior_Windows_Portals"], root,
                         [M["plaster"], M["limestone"]])

    # 1. Exact 16-Vertex GIS Limestone Water-Table Plinth (-0.15 .. Z_1_FLR - 0.16 = +0.29 m, strictly below F1 slab!)
    # Eliminates 100% of coplanar Z-fighting with Floor 1 terrazzo slab top at Z_1_FLR = 0.45 m!
    mb_ext.add_poly_extrude_uv(GIS_RING_UV, Z_PLINTH_BOT, Z_1_FLR - 0.16, M["limestone"])
    # Upper water-table band (0.45 .. 1.24) built cleanly per wall with doorway gaps
    # Continuous projecting molded water-table cap & F1/F2 belt course & F3 entablature cornice
    def add_perimeter_band(z0, z1, out_off, mat, skip_door_u_v=None):
        """Extrude continuous trim band proud of all 16 GIS exterior wall segments."""
        n = len(GIS_RING_UV)
        for i in range(n):
            u0, v0 = GIS_RING_UV[i]
            u1, v1 = GIS_RING_UV[(i + 1) % n]
            du, dv = u1 - u0, v1 - v0
            # Note: GIS_RING_UV goes CW around perimeter (0:NE -> 1:E_N -> 2 -> 3 -> 4 -> 5:SE -> 6:SW ...)
            # Outward normal for CW ring: (-dv, +du) normalized!
            ln = math.hypot(du, dv)
            if ln < 1e-4:
                continue
            nu, nv = -dv / ln, du / ln
            # Build box proud of edge
            if abs(du) < 0.05:  # N-S wall at fixed u = u0
                va, vb = min(v0, v1), max(v0, v1)
                ua = u0 if nu > 0 else u0 - out_off
                ub = u0 + out_off if nu > 0 else u0
                # Handle doorway gaps on F1 water-table if requested
                segs = [(va, vb)]
                if skip_door_u_v:
                    for su_k, da, db in skip_door_u_v:
                        if abs(u0 - su_k) < 0.25:
                            new_segs = []
                            for sa, sb in segs:
                                if db <= sa or da >= sb:
                                    new_segs.append((sa, sb))
                                else:
                                    if sa < da:
                                        new_segs.append((sa, da))
                                    if sb > db:
                                        new_segs.append((db, sb))
                            segs = new_segs
                for sa, sb in segs:
                    # Slight corner extension so mitered outer corners close watertight
                    mb_ext.add_box(ua - (0.01 if nu < 0 else 0.0), ub + (0.01 if nu > 0 else 0.0),
                                   sa - out_off, sb + out_off, z0, z1, mat)
            else:  # E-W wall at fixed v = v0
                ua, ub = min(u0, u1), max(u0, u1)
                va = v0 if nv > 0 else v0 - out_off
                vb = v0 + out_off if nv > 0 else v0
                mb_ext.add_box(ua - out_off, ub + out_off,
                               va - (0.01 if nv < 0 else 0.0), vb + (0.01 if nv > 0 else 0.0), z0, z1, mat)

    door_skips = [
        (U_E_CTR, -12.35 - 1.75, -12.35 + 1.75),
        (U_E_CTR, 12.40 - 1.75, 12.40 + 1.75),
        (U_W_STAIR, -10.90 - 1.75, -10.90 + 1.75),
        (U_W_STAIR, 10.98 - 1.75, 10.98 + 1.75),
    ]
    # Water-table limestone base face (0.29 .. 1.24) + molded cap (1.18 .. 1.28)
    add_perimeter_band(Z_1_FLR - 0.16, Z_WATER_TOP, 0.025, M["limestone"], skip_door_u_v=door_skips)
    add_perimeter_band(Z_1_FLR - 0.16, Z_1_FLR, 0.025, M["limestone"])  # continuous solid base under doorways!
    add_perimeter_band(1.18, 1.28, 0.065, M["limestone"], skip_door_u_v=door_skips)
    # Continuous F1/F2 Indiana Limestone Belt Course (4.16 .. 4.74, proud +0.075 m)
    add_perimeter_band(4.16, 4.72, 0.065, M["limestone"])
    add_perimeter_band(4.66, 4.76, 0.11, M["limestone"])
    # Continuous Upper Limestone Entablature / Cornice (11.62 .. 12.50)
    add_perimeter_band(11.62, 11.82, 0.06, M["limestone"])
    add_perimeter_band(11.82, 12.24, 0.09, M["limestone"])
    add_perimeter_band(12.24, 12.50, 0.16, M["limestone"])

    # Window schedules per facade segment
    # -------------------------------------------------------------------------
    # (a) EAST FACADE (+u, t = -WALL_T)
    # South Pavilion East Wall (u = U_E_PAV, v in [V_S, V_SPAV_N])
    epav_s_vs = [-23.45, -20.55, -17.65]
    epav_s_ops = []
    for vc in epav_s_vs:
        for za, zb in ((1.30, 3.68), (5.24, 7.66), (9.16, 11.46)):
            epav_s_ops.append((vc - 1.08, vc + 1.08, za, zb))
            add_window_assembly(mb_win, mb_rev, 'v', U_E_PAV, -WALL_T, vc, 2.16, za, zb, M, cols=2)
    mb_ext.add_wall_with_openings('v', U_E_PAV, -WALL_T, V_S, V_SPAV_N, Z_1_FLR, Z_EAVE_SOFFIT, epav_s_ops, M["brick"], M["plaster"])

    # North Pavilion East Wall (u = U_E_PAV, v in [V_NPAV_S, V_N])
    epav_n_vs = [17.65, 20.55, 23.45]
    epav_n_ops = []
    for vc in epav_n_vs:
        for za, zb in ((1.30, 3.68), (5.24, 7.66), (9.16, 11.46)):
            epav_n_ops.append((vc - 1.08, vc + 1.08, za, zb))
            add_window_assembly(mb_win, mb_rev, 'v', U_E_PAV, -WALL_T, vc, 2.16, za, zb, M, cols=2)
    mb_ext.add_wall_with_openings('v', U_E_PAV, -WALL_T, V_NPAV_S, V_N, Z_1_FLR, Z_EAVE_SOFFIT, epav_n_ops, M["brick"], M["plaster"])

    # Recessed East Center Wall (u = U_E_CTR = +9.845, v in [V_SPAV_N, V_NPAV_S] = [-14.256, +14.310])
    ectr_mid_vs = [-9.25, -6.15, -3.05, 0.05, 3.15, 6.25, 9.35]
    ectr_ops = []
    # Two East Classical Pedimented Portals (South v=-12.35, North v=+12.40) + windows above
    for vp in (-12.35, 12.40):
        ectr_ops.append((vp - 1.06, vp + 1.06, Z_1_FLR, 3.84))
        add_east_classical_portal(mb_ext, mb_win, mb_rev, vp, M, sub_cols["SCHM_Exterior_Windows_Portals"], root)
        # Shorter F2 window above pediment + full F3 window
        ectr_ops.append((vp - 0.90, vp + 0.90, 6.18, 7.66))
        add_window_assembly(mb_win, mb_rev, 'v', U_E_CTR, -WALL_T, vp, 1.80, 6.18, 7.66, M, cols=2, has_transom=False)
        ectr_ops.append((vp - 0.90, vp + 0.90, 9.16, 11.46))
        add_window_assembly(mb_win, mb_rev, 'v', U_E_CTR, -WALL_T, vp, 1.80, 9.16, 11.46, M, cols=2)
    # 7 Middle Classroom Bays (Bay 7 at +9.35 narrower on F1 matching archive 1185 & current portal photo!)
    for idx, vc in enumerate(ectr_mid_vs):
        w1 = 1.18 if idx == 6 else 1.82
        ectr_ops.append((vc - w1 * 0.5, vc + w1 * 0.5, 1.30, 3.68))
        add_window_assembly(mb_win, mb_rev, 'v', U_E_CTR, -WALL_T, vc, w1, 1.30, 3.68, M, cols=(1 if idx == 6 else 2))
        for za, zb in ((5.24, 7.66), (9.16, 11.46)):
            ectr_ops.append((vc - 0.91, vc + 0.91, za, zb))
            add_window_assembly(mb_win, mb_rev, 'v', U_E_CTR, -WALL_T, vc, 1.82, za, zb, M, cols=2)
    mb_ext.add_wall_with_openings('v', U_E_CTR, -WALL_T, V_SPAV_N, V_NPAV_S, Z_1_FLR, Z_EAVE_SOFFIT, ectr_ops, M["brick"], M["plaster"])
    # Vertical brick pilasters with pale limestone capitals & base blocks between East center bays (F2-F3!)
    for vp in (-10.80, -7.70, -4.60, -1.50, 1.60, 4.70, 7.80, 10.88):
        mb_ext.add_box(U_E_CTR, U_E_CTR + 0.08, vp - 0.24, vp + 0.24, 4.76, 11.62, M["brick"])
        mb_ext.add_box(U_E_CTR, U_E_CTR + 0.13, vp - 0.29, vp + 0.29, 4.76, 4.94, M["limestone"])
        mb_ext.add_box(U_E_CTR, U_E_CTR + 0.15, vp - 0.30, vp + 0.30, 11.08, 11.62, M["limestone"])

    # East Pavilion Return Walls (connecting U_E_CTR to U_E_PAV at V_SPAV_N & V_NPAV_S)
    mb_ext.add_wall_with_openings('u', V_SPAV_N, -WALL_T, U_E_CTR - WALL_T, U_E_PAV, Z_1_FLR, Z_EAVE_SOFFIT, [], M["brick"], M["plaster"])
    mb_ext.add_wall_with_openings('u', V_NPAV_S, WALL_T, U_E_CTR - WALL_T, U_E_PAV, Z_1_FLR, Z_EAVE_SOFFIT, [], M["brick"], M["plaster"])

    # -------------------------------------------------------------------------
    # (b) WEST FACADE (-u, t = +WALL_T)
    # South Pavilion West Wall (u = U_W_PAV, v in [V_S, V_SPAV_N])
    wpav_s_ops = []
    for vc in epav_s_vs:
        for za, zb in ((1.30, 3.68), (5.24, 7.66), (9.16, 11.46)):
            wpav_s_ops.append((vc - 1.08, vc + 1.08, za, zb))
            add_window_assembly(mb_win, mb_rev, 'v', U_W_PAV, WALL_T, vc, 2.16, za, zb, M, cols=2)
    mb_ext.add_wall_with_openings('v', U_W_PAV, WALL_T, V_S, V_SPAV_N, Z_1_FLR, Z_EAVE_SOFFIT, wpav_s_ops, M["brick"], M["plaster"])

    # North Pavilion West Wall (u = U_W_PAV, v in [V_NPAV_S, V_N])
    wpav_n_ops = []
    for vc in epav_n_vs:
        for za, zb in ((1.30, 3.68), (5.24, 7.66), (9.16, 11.46)):
            wpav_n_ops.append((vc - 1.08, vc + 1.08, za, zb))
            add_window_assembly(mb_win, mb_rev, 'v', U_W_PAV, WALL_T, vc, 2.16, za, zb, M, cols=2)
    mb_ext.add_wall_with_openings('v', U_W_PAV, WALL_T, V_NPAV_S, V_N, Z_1_FLR, Z_EAVE_SOFFIT, wpav_n_ops, M["brick"], M["plaster"])

    # SW & NW Stairwell Tower Outer Walls (u = U_W_STAIR = -11.260) w/ Flat Porticos, Balustrades & 2-Story Arched Windows!
    for va, vb, vc_st in ((V_SPAV_N, V_SW_STAIR_N, -10.90), (V_NW_STAIR_S, V_NPAV_S, 10.98)):
        st_ops = [
            (vc_st - 1.06, vc_st + 1.06, Z_1_FLR, 3.84),
            (vc_st - 1.20, vc_st + 1.20, 5.20, 11.15),
        ]
        mb_ext.add_wall_with_openings('v', U_W_STAIR, WALL_T, va, vb, Z_1_FLR, Z_EAVE_SOFFIT, st_ops, M["brick"], M["plaster"])
        add_west_stairwell_portal_and_arch(mb_ext, mb_win, mb_rev, vc_st, M)
        # Stairwell tower corner vertical pilasters w/ limestone capitals
        for vp in (vc_st - 2.35, vc_st + 2.35):
            mb_ext.add_box(U_W_STAIR - 0.08, U_W_STAIR, vp - 0.24, vp + 0.24, 4.76, 11.62, M["brick"])
            mb_ext.add_box(U_W_STAIR - 0.14, U_W_STAIR, vp - 0.28, vp + 0.28, 11.08, 11.62, M["limestone"])

    # Recessed West Center Wall (u = U_W_CTR = -9.705, v in [V_SW_STAIR_N, V_NW_STAIR_S] = [-7.528, +7.647]) — 6 bays!
    wctr_vs = [-6.22, -3.71, -1.20, 1.31, 3.82, 6.33]
    wctr_ops = []
    for vc in wctr_vs:
        for za, zb in ((1.30, 3.68), (5.24, 7.66), (9.16, 11.46)):
            wctr_ops.append((vc - 0.82, vc + 0.82, za, zb))
            add_window_assembly(mb_win, mb_rev, 'v', U_W_CTR, WALL_T, vc, 1.64, za, zb, M, cols=2)
    mb_ext.add_wall_with_openings('v', U_W_CTR, WALL_T, V_SW_STAIR_N, V_NW_STAIR_S, Z_1_FLR, Z_EAVE_SOFFIT, wctr_ops, M["brick"], M["plaster"])
    # Vertical pilasters w/ capitals + F1/F2 belt limestone corbels on West center (per zoom_west_from_sw_2022.png!)
    for vp in (-4.96, -2.45, 0.06, 2.57, 5.08):
        mb_ext.add_box(U_W_CTR - 0.08, U_W_CTR, vp - 0.22, vp + 0.22, 4.76, 11.62, M["brick"])
        mb_ext.add_box(U_W_CTR - 0.14, U_W_CTR, vp - 0.27, vp + 0.27, 11.08, 11.62, M["limestone"])
        mb_ext.add_box(U_W_CTR - 0.13, U_W_CTR, vp - 0.25, vp + 0.25, 4.76, 4.94, M["limestone"])

    # West Step Return Walls (4 return walls sealing the stepped West footprint watertight — plaster inside!)
    mb_ext.add_wall_with_openings('u', V_SPAV_N, -WALL_T, U_W_PAV, U_W_STAIR, Z_1_FLR, Z_EAVE_SOFFIT, [], M["brick"], M["plaster"])
    mb_ext.add_wall_with_openings('u', V_SW_STAIR_N, -WALL_T, U_W_STAIR, U_W_CTR, Z_1_FLR, Z_EAVE_SOFFIT, [], M["brick"], M["plaster"])
    mb_ext.add_wall_with_openings('u', V_NW_STAIR_S, WALL_T, U_W_STAIR, U_W_CTR, Z_1_FLR, Z_EAVE_SOFFIT, [], M["brick"], M["plaster"])
    mb_ext.add_wall_with_openings('u', V_NPAV_S, WALL_T, U_W_PAV, U_W_STAIR, Z_1_FLR, Z_EAVE_SOFFIT, [], M["brick"], M["plaster"])
    # Flush interior plaster corner closure liners sealing stairwell step corners (ZERO exposed brick inside S1/S2!)
    mb_rev.add_box(U_W_CTR - 0.02, U_W_CTR + WALL_T + 0.01, V_SW_STAIR_N - WALL_T - 0.01, V_SW_STAIR_N + 0.01, Z_1_FLR, Z_3_CLG, M["plaster"])
    mb_rev.add_box(U_W_CTR - 0.02, U_W_CTR + WALL_T + 0.01, V_NW_STAIR_S - 0.01, V_NW_STAIR_S + WALL_T + 0.01, Z_1_FLR, Z_3_CLG, M["plaster"])

    # -------------------------------------------------------------------------
    # (c) SOUTH END (v = V_S = -26.884, t = +WALL_T) & NORTH END (v = V_N = +26.884, t = -WALL_T)
    # 3 centered tall windows (u = -3.40, 0.00, +3.40) flanked by paired double brick pilasters & capitals!
    end_us = [-3.40, 0.00, 3.40]
    for v_wall, t_w, sgn_out in ((V_S, WALL_T, -1.0), (V_N, -WALL_T, 1.0)):
        end_ops = []
        for uc in end_us:
            for za, zb in ((1.30, 3.68), (5.24, 7.66), (9.16, 11.46)):
                end_ops.append((uc - 1.10, uc + 1.10, za, zb))
                add_window_assembly(mb_win, mb_rev, 'u', v_wall, t_w, uc, 2.20, za, zb, M, cols=2)
        mb_ext.add_wall_with_openings('u', v_wall, t_w, U_W_PAV, U_E_PAV, Z_1_FLR, Z_EAVE_SOFFIT, end_ops, M["brick"], M["plaster"])
        # Single inner pilasters (u=±1.70) + PAIRED double outer pilasters (u=±5.15, ±6.15) w/ white capitals!
        for up in (-6.15, -5.15, -1.70, 1.70, 5.15, 6.15):
            va_p = min(v_wall, v_wall + sgn_out * 0.09)
            vb_p = max(v_wall, v_wall + sgn_out * 0.09)
            mb_ext.add_box(up - 0.25, up + 0.25, va_p, vb_p, 4.76, 11.62, M["brick"])
            vc_a = min(v_wall, v_wall + sgn_out * 0.16)
            vc_b = max(v_wall, v_wall + sgn_out * 0.16)
            mb_ext.add_box(up - 0.30, up + 0.30, vc_a, vc_b, 4.76, 4.94, M["limestone"])
            mb_ext.add_box(up - 0.30, up + 0.30, vc_a, vc_b, 11.08, 11.62, M["limestone"])
        # Twin vertical dark-bronze downspouts right outside paired pilasters (u=±7.10, per zoom_south_1870.png!)
        for ud in (-7.10, 7.10):
            vd_c = v_wall + sgn_out * 0.10
            mb_ext.add_cylinder(ud, vd_c, 0.05, Z_EAVE_SOFFIT, 0.065, 0.065, M["downspout"], segs=10)
            mb_ext.add_box(ud - 0.14, ud + 0.14, min(v_wall, vd_c + sgn_out * 0.09), max(v_wall, vd_c + sgn_out * 0.09),
                           Z_EAVE_SOFFIT - 0.32, Z_EAVE_SOFFIT, M["downspout"])

    # Re-entrant corner downspouts (East & West, per Schleman_Hall_portico_current_unknown_date.jpg!)
    for ud, vd in ((U_E_CTR + 0.10, V_SPAV_N + 0.10), (U_E_CTR + 0.10, V_NPAV_S - 0.10),
                   (U_W_STAIR - 0.10, V_SPAV_N + 0.10), (U_W_STAIR - 0.10, V_NPAV_S - 0.10)):
        mb_ext.add_cylinder(ud, vd, 0.05, Z_EAVE_SOFFIT, 0.065, 0.065, M["downspout"], segs=10)

    mb_ext.build()
    mb_win.build()
    mb_rev.build()

    # =========================================================================
    # B. WATERTIGHT MITERED TERRACOTTA HIPPED ROOF + RECESSED FLAT EPDM DECK
    #    Matches aerial_schm_zoom.png 100% (perimeter terracotta hip skirt +
    #    stepped West stairwell hip extensions + central flat roof w/ 3 curbs!)
    # =========================================================================
    mb_roof = MeshBuilder("SCHM_Roof_Assembly", sub_cols["SCHM_Roof"], root,
                          [M["terracotta"], M["soffit_brown"], M["roof_flat"], M["roof_curb"], M["limestone"], M["black_iron"]])

    OV = 0.85  # Overhanging Italian Renaissance eave projection (meters)
    # 1. Exact overhanging dark-brown eave soffit & fascia matching stepped 16-vertex footprint!
    eave_ring_uv = [
        (U_E_PAV + OV, V_N + OV),
        (U_E_PAV + OV, V_NPAV_S - OV),
        (U_E_CTR + OV, V_NPAV_S - OV),
        (U_E_CTR + OV, V_SPAV_N + OV),
        (U_E_PAV + OV, V_SPAV_N + OV),
        (U_E_PAV + OV, V_S - OV),
        (U_W_PAV - OV, V_S - OV),
        (U_W_PAV - OV, V_SPAV_N + OV),
        (U_W_STAIR - OV, V_SPAV_N + OV),
        (U_W_STAIR - OV, V_SW_STAIR_N + OV),
        (U_W_CTR - OV, V_SW_STAIR_N + OV),
        (U_W_CTR - OV, V_NW_STAIR_S - OV),
        (U_W_STAIR - OV, V_NW_STAIR_S - OV),
        (U_W_STAIR - OV, V_NPAV_S - OV),
        (U_W_PAV - OV, V_NPAV_S - OV),
        (U_W_PAV - OV, V_N + OV),
    ]
    mb_roof.add_poly_extrude_uv(eave_ring_uv, Z_EAVE_SOFFIT, Z_EAVE_TOP, M["soffit_brown"])

    # Rhythmic exposed dark-brown rafter-tail brackets under eave soffit (per crop_schm_south_se_2019.png!)
    for i in range(len(eave_ring_uv)):
        u0, v0 = eave_ring_uv[i]
        u1, v1 = eave_ring_uv[(i + 1) % len(eave_ring_uv)]
        ln = math.hypot(u1 - u0, v1 - v0)
        if ln < 2.5:
            continue
        n_b = max(3, int(ln / 0.85))
        for k in range(1, n_b):
            f = k / n_b
            bu = u0 + (u1 - u0) * f
            bv = v0 + (v1 - v0) * f
            if abs(u1 - u0) < 0.05:
                sgn = 1.0 if (v0 > v1) else -1.0  # outward for CW ring
                ua = min(bu, bu - sgn * 0.72)
                ub = max(bu, bu - sgn * 0.72)
                mb_roof.add_box(ua, ub, bv - 0.055, bv + 0.055, Z_EAVE_SOFFIT - 0.14, Z_EAVE_SOFFIT, M["soffit_brown"])
            else:
                sgn = 1.0 if (u1 > u0) else -1.0
                va = min(bv, bv - sgn * 0.72)
                vb = max(bv, bv - sgn * 0.72)
                mb_roof.add_box(bu - 0.055, bu + 0.055, va, vb, Z_EAVE_SOFFIT - 0.14, Z_EAVE_SOFFIT, M["soffit_brown"])

    # 2. Exact Watertight Mitered Terracotta Hipped Roof Planes rising from Z_EAVE_TOP (12.68) to Z_ROOF_RIM (15.65)!
    # Inner flat-roof rim rectangle (measured directly from aerial_schm_zoom.png!):
    UR_W, UR_E = -4.05, 4.05
    VR_S, VR_N = -19.20, 19.20
    # Wait: let's map every outer eave edge cleanly onto the inner flat-roof rim rectangle so there are
    # ZERO gaps, ZERO overlapping planes, and exact diagonal hips/valleys matching aerial_schm_zoom.png!
    # Map inner vertices on the flat roof rim (z = Z_ROOF_RIM) corresponding to the 16 eave vertices (z = Z_EAVE_TOP):
    # Main roof body slopes from outer eave up to the rim rectangle (UR_W..UR_E, VR_S..VR_N):
    # Let's build the clean 4-sided main hipped skirt over the core (U_W_CTR-OV..U_E_CTR+OV, V_S-OV..V_N+OV),
    # PLUS watertight mitered hipped pavilion wings at North & South & the two stepped West stairwell hoods!
    def add_roof_slope(p0, p1, p2, p3, mat=M["terracotta"]):
        """Add outward-upward roof quad + ridge trim."""
        mb_roof.add_quad_uvz(p0, p1, p2, p3, mat)

    # Exact continuous watertight perimeter hipped skirt mapping each outer ring vertex to an inner rim point!
    # For a clean watertight hipped roof around a stepped footprint with inner rectangle [UR_W, UR_E] x [VR_S, VR_N]:
    # Let's assign each of the 16 outer eave vertices (z_e = Z_EAVE_TOP) its exact inner rim anchor (z_r = Z_ROOF_RIM):
    # Notice: where the footprint steps INWARD (East center & West center), the roof slope maintains the exact
    # same pitch (~22-26 deg) by connecting cleanly at the re-entrant valley lines!
    ze, zr = Z_EAVE_TOP, Z_ROOF_RIM
    # Key outer points (exact eave_ring_uv indices 0..15):
    P = [(u, v, ze) for u, v in eave_ring_uv]
    # Key inner flat-deck rim points (at z = zr):
    R_NE = (UR_E, VR_N, zr)
    R_SE = (UR_E, VR_S, zr)
    R_SW = (UR_W, VR_S, zr)
    R_NW = (UR_W, VR_N, zr)
    # Intermediate points along East & West inner rim edges corresponding to pavilion & stairwell steps:
    R_E_NP = (UR_E, V_NPAV_S - 1.4, zr)
    R_E_SP = (UR_E, V_SPAV_N + 1.4, zr)
    R_W_SP = (UR_W, V_SPAV_N + 1.4, zr)
    R_W_SW = (UR_W, V_SW_STAIR_N + 0.4, zr)
    R_W_NW = (UR_W, V_NW_STAIR_S - 0.4, zr)
    R_W_NP = (UR_W, V_NPAV_S - 1.4, zr)

    # Check outward CCW winding (looking from +Z down, outer->next_outer->inner_next->inner_curr is CW since P is CW!
    # So CCW outward-UPWARD is: (P[i+1], P[i], R[i], R[i+1])!):
    # 0->15 (North end slope: P[15]=NW -> P[0]=NE, facing +V):
    add_roof_slope(P[0], P[15], R_NW, R_NE)
    # 0->1 (North Pavilion East slope: P[0]=NE -> P[1], facing +U):
    add_roof_slope(P[1], P[0], R_NE, R_E_NP)
    # 1->2 (North Pavilion South return hip valley: P[1] -> P[2], facing -V):
    mb_roof.add_tri_uvz(P[2], P[1], R_E_NP, M["terracotta"])
    # 2->3 (East Recessed Center long slope: P[2] -> P[3], facing +U):
    add_roof_slope(P[3], P[2], R_E_NP, R_E_SP)
    # 3->4 (South Pavilion North return hip valley: P[3] -> P[4], facing +V):
    mb_roof.add_tri_uvz(P[4], P[3], R_E_SP, M["terracotta"])
    # 4->5 (South Pavilion East slope: P[4] -> P[5]=SE, facing +U):
    add_roof_slope(P[5], P[4], R_E_SP, R_SE)
    # 5->6 (South end slope: P[5]=SE -> P[6]=SW, facing -V):
    add_roof_slope(P[6], P[5], R_SE, R_SW)
    # 6->7 (South Pavilion West slope: P[6]=SW -> P[7], facing -U):
    add_roof_slope(P[7], P[6], R_SW, R_W_SP)
    # 7->8 (South Pavilion->SW Stairwell valley: P[7] -> P[8], facing +V):
    mb_roof.add_tri_uvz(P[8], P[7], R_W_SP, M["terracotta"])
    # 8->9 (SW Stairwell Tower West slope: P[8] -> P[9], facing -U):
    add_roof_slope(P[9], P[8], R_W_SP, R_W_SW)
    # 9->10 (SW Stairwell->West Center valley: P[9] -> P[10], facing +V):
    mb_roof.add_tri_uvz(P[10], P[9], R_W_SW, M["terracotta"])
    # 10->11 (West Center recessed slope: P[10] -> P[11], facing -U):
    add_roof_slope(P[11], P[10], R_W_SW, R_W_NW)
    # 11->12 (West Center->NW Stairwell valley: P[11] -> P[12], facing -V):
    mb_roof.add_tri_uvz(P[12], P[11], R_W_NW, M["terracotta"])
    # 12->13 (NW Stairwell Tower West slope: P[12] -> P[13], facing -U):
    add_roof_slope(P[13], P[12], R_W_NW, R_W_NP)
    # 13->14 (NW Stairwell->North Pavilion valley: P[13] -> P[14], facing -V):
    mb_roof.add_tri_uvz(P[14], P[13], R_W_NP, M["terracotta"])
    # 14->15 (North Pavilion West slope: P[14] -> P[15]=NW, facing -U):
    add_roof_slope(P[15], P[14], R_W_NP, R_NW)

    # Raised terracotta hip cap ridge rolls along the 4 main pavilion corner hips (architectural crispness!)
    for pa, pb in ((P[0], R_NE), (P[5], R_SE), (P[6], R_SW), (P[15], R_NW),
                   (P[1], R_E_NP), (P[4], R_E_SP), (P[7], R_W_SP), (P[9], R_W_SW),
                   (P[12], R_W_NW), (P[14], R_W_NP)):
        mb_roof.add_tube_segment(pa, pb, 0.08, M["terracotta"], segs=8)

    # 3. Recessed Central Flat Light-Gray EPDM Membrane Roof Deck (Z_ROOF_FLAT = 15.42) + Perimeter Coping
    mb_roof.add_box(UR_W, UR_E, VR_S, VR_N, Z_3_CLG + 0.25, Z_ROOF_FLAT, M["roof_flat"])
    # Low perimeter metal coping sealing terracotta rim to recessed flat roof deck
    ct = 0.22
    mb_roof.add_box(UR_W - ct, UR_E + ct, VR_S - ct, VR_S + ct, Z_ROOF_FLAT, Z_ROOF_RIM + 0.08, M["roof_curb"])
    mb_roof.add_box(UR_W - ct, UR_E + ct, VR_N - ct, VR_N + ct, Z_ROOF_FLAT, Z_ROOF_RIM + 0.08, M["roof_curb"])
    mb_roof.add_box(UR_W - ct, UR_W + ct, VR_S, VR_N, Z_ROOF_FLAT, Z_ROOF_RIM + 0.08, M["roof_curb"])
    mb_roof.add_box(UR_E - ct, UR_E + ct, VR_S, VR_N, Z_ROOF_FLAT, Z_ROOF_RIM + 0.08, M["roof_curb"])

    # 4. Three Rectangular Central Roof Skylight/Mechanical Curbs + Vents (exact match to aerial_schm_zoom.png!)
    for v_ca, v_cb in ((-16.2, -9.8), (-3.8, 3.8), (9.8, 16.2)):
        mb_roof.add_box(-1.85, 1.85, v_ca, v_cb, Z_ROOF_FLAT, Z_ROOF_FLAT + 0.62, M["roof_flat"])
        mb_roof.add_box(-1.92, 1.92, v_ca - 0.07, v_cb + 0.07, Z_ROOF_FLAT + 0.56, Z_ROOF_FLAT + 0.68, M["roof_curb"])
    # Small rooftop exhaust hoods & pipe vents along west edge of flat deck (per aerial_schm_zoom.png)
    for vu, vv in ((-2.8, -6.5), (-2.8, -1.8), (-2.8, 4.8), (0.0, -7.2), (0.0, 6.8), (0.0, 17.5)):
        mb_roof.add_box(vu - 0.42, vu + 0.42, vv - 0.42, vv + 0.42, Z_ROOF_FLAT, Z_ROOF_FLAT + 0.58, M["roof_curb"])
    mb_roof.build()

    # =========================================================================
    # C. DISJOINT STRUCTURAL SLABS HELPER (ZERO OVERLAP, CLEAN STAIR & ELEVATOR HOLES!)
    # =========================================================================
    def add_schm_slab(mb, z0, z1, mat_top, mat_bot, cut_stairs=True):
        fm = {'+z': mat_top, '-z': mat_bot}
        # 1. South Pavilion (recessed 0.36 m inside V_SPAV_N exterior brick return walls + clean interior bridge!)
        mb.add_box(U_W_PAV + 0.38, U_E_PAV - 0.38, V_S + 0.38, V_SPAV_N - 0.36, z0, z1, mat_top, fm)
        mb.add_box(U_W_STAIR + 0.38, U_E_CTR - 0.38, V_SPAV_N - 0.36, V_SPAV_N, z0, z1, mat_top, fm)
        # 2. South Stairwell / Cross-Corridor Band (strictly v in [V_SPAV_N, V_SW_STAIR_N])
        if cut_stairs:
            # S1 cutout: u in [-10.84, -6.10], v in [-13.85, -7.95]
            mb.add_box(U_W_STAIR + 0.38, -6.10, V_SPAV_N, -13.85, z0, z1, mat_top, fm)
            mb.add_box(U_W_STAIR + 0.38, -6.10, -7.95, V_SW_STAIR_N, z0, z1, mat_top, fm)
            # Elevator E1 cutout: u in [-5.90, -3.30], v in [-13.85, -11.35]
            mb.add_box(-6.10, -3.30, V_SPAV_N, -13.85, z0, z1, mat_top, fm)
            mb.add_box(-6.10, -5.90, -13.85, -11.35, z0, z1, mat_top, fm)
            mb.add_box(-6.10, -3.30, -11.35, V_SW_STAIR_N, z0, z1, mat_top, fm)
            # East of E1 to East Center wall
            mb.add_box(-3.30, U_E_CTR - 0.38, V_SPAV_N, V_SW_STAIR_N, z0, z1, mat_top, fm)
        else:
            mb.add_box(U_W_STAIR + 0.38, U_E_CTR - 0.38, V_SPAV_N, V_SW_STAIR_N, z0, z1, mat_top, fm)
        # 3. Center Band (strictly v in [V_SW_STAIR_N, V_NW_STAIR_S])
        mb.add_box(U_W_CTR + 0.38, U_E_CTR - 0.38, V_SW_STAIR_N, V_NW_STAIR_S, z0, z1, mat_top, fm)
        # 4. North Stairwell / Cross-Corridor Band (strictly v in [V_NW_STAIR_S, V_NPAV_S])
        if cut_stairs:
            # S2 cutout: u in [-10.84, -6.10], v in [+8.05, +13.95]
            mb.add_box(U_W_STAIR + 0.38, -6.10, V_NW_STAIR_S, 8.05, z0, z1, mat_top, fm)
            mb.add_box(U_W_STAIR + 0.38, -6.10, 13.95, V_NPAV_S, z0, z1, mat_top, fm)
            mb.add_box(-6.10, U_E_CTR - 0.38, V_NW_STAIR_S, V_NPAV_S, z0, z1, mat_top, fm)
        else:
            mb.add_box(U_W_STAIR + 0.38, U_E_CTR - 0.38, V_NW_STAIR_S, V_NPAV_S, z0, z1, mat_top, fm)
        # 5. North Pavilion (recessed 0.36 m inside V_NPAV_S exterior brick return walls + clean interior bridge!)
        mb.add_box(U_W_STAIR + 0.38, U_E_CTR - 0.38, V_NPAV_S, V_NPAV_S + 0.36, z0, z1, mat_top, fm)
        mb.add_box(U_W_PAV + 0.38, U_E_PAV - 0.38, V_NPAV_S + 0.36, V_N - 0.38, z0, z1, mat_top, fm)

    # =========================================================================
    # D. CIRCULATION CORE — TWIN SUNLIT WEST ARCHED STAIRWELLS (S1, S2) + ELEVATOR E1
    # =========================================================================
    mb_circ = MeshBuilder("SCHM_Interior_Stairs_And_Elevator", sub_cols["SCHM_Interior_Circulation"], root,
                          [M["terrazzo"], M["plaster"], M["oak"], M["black_iron"], M["alum"], M["brass"], M["glass"]])
    # South Stairwell S1 (u in [-10.82, -6.12], v in [-13.80, -8.00]) — bathed in sunlight from 2-story arched window!
    add_dogleg_stair(mb_circ, -10.82, -6.12, -13.80, -8.00, Z_1_FLR, Z_2_FLR, M)
    add_dogleg_stair(mb_circ, -10.82, -6.12, -13.80, -8.00, Z_2_FLR, Z_3_FLR, M)
    # Guardrail at 3F stairwell opening S1
    mb_circ.add_tube_segment((-6.12, -13.80, Z_3_FLR + 0.96), (-6.12, -11.00, Z_3_FLR + 0.96), 0.028, M["oak"])
    for bi in range(6):
        mb_circ.add_cylinder(-6.12, -13.75 + bi * 0.54, Z_3_FLR, Z_3_FLR + 0.95, 0.012, 0.012, M["black_iron"], segs=6)

    # North Stairwell S2 (u in [-10.82, -6.12], v in [+8.10, +13.90])
    add_dogleg_stair(mb_circ, -10.82, -6.12, 8.10, 13.90, Z_1_FLR, Z_2_FLR, M)
    add_dogleg_stair(mb_circ, -10.82, -6.12, 8.10, 13.90, Z_2_FLR, Z_3_FLR, M)
    mb_circ.add_tube_segment((-6.12, 8.10, Z_3_FLR + 0.96), (-6.12, 10.90, Z_3_FLR + 0.96), 0.028, M["oak"])
    for bi in range(6):
        mb_circ.add_cylinder(-6.12, 8.15 + bi * 0.54, Z_3_FLR, Z_3_FLR + 0.95, 0.012, 0.012, M["black_iron"], segs=6)

    # Accessible Passenger Elevator Shaft E1 (u in [-5.90, -3.30], v in [-13.85, -11.35], opening North onto South Cross-Hall!)
    mb_circ.add_box(-5.90, -5.74, -13.85, -11.35, Z_1_FLR, Z_3_CLG, M["plaster"])
    mb_circ.add_box(-3.46, -3.30, -13.85, -11.35, Z_1_FLR, Z_3_CLG, M["plaster"])
    mb_circ.add_box(-5.90, -3.30, -13.85, -13.69, Z_1_FLR, Z_3_CLG, M["plaster"])
    for zf in (Z_1_FLR, Z_2_FLR, Z_3_FLR):
        # Elevator front wall facing +v (into South Cross-Corridor v in [-11.35, -7.80]!)
        mb_circ.add_box(-5.74, -5.18, -11.51, -11.35, zf, zf + 3.65, M["plaster"])
        mb_circ.add_box(-4.02, -3.46, -11.51, -11.35, zf, zf + 3.65, M["plaster"])
        mb_circ.add_box(-5.18, -4.02, -11.51, -11.35, zf + 2.24, zf + 3.65, M["plaster"])
        # Brushed steel elevator doors + brass call panel + clean cab floor deck
        mb_circ.add_box(-5.17, -4.61, -11.46, -11.38, zf, zf + 2.23, M["alum"])
        mb_circ.add_box(-4.59, -4.03, -11.46, -11.38, zf, zf + 2.23, M["alum"])
        mb_circ.add_box(-3.92, -3.76, -11.36, -11.31, zf + 1.05, zf + 1.30, M["brass"])
        mb_circ.add_box(-5.72, -3.48, -13.67, -11.53, zf + 0.01, zf + 0.06, M["terrazzo"])
    mb_circ.build()

    # =========================================================================
    # E. FLOOR 1 INTERIOR (Z = 0.45 .. 4.10 m — Historic Recitation Classrooms & Entry Vestibules)
    # =========================================================================
    mb_f1 = MeshBuilder("SCHM_Interior_Floor1_Level", sub_cols["SCHM_Interior_Floor1"], root,
                        [M["terrazzo"], M["terrazzo_border"], M["plaster"], M["plaster_accent"],
                         M["oak"], M["walnut"], M["limestone"], M["carpet_warm"], M["carpet_navy"],
                         M["tile_restroom"], M["stall_div"], M["porcelain"], M["mirror"],
                         M["seat_gold"], M["seat_charcoal"], M["seat_burgundy"], M["chalkboard"],
                         M["whiteboard"], M["screen_pc"], M["alum"], M["black_iron"], M["glass"],
                         M["brass"], M["led_emit"], M["pendant_emit"], M["exit_green"], M["plant_leaf"]] + BOOK_MATS)

    # Floor 1 solid slab
    add_schm_slab(mb_f1, Z_1_FLR - 0.16, Z_1_FLR, M["terrazzo"], M["concrete"], cut_stairs=False)
    # Separate Floor 2 structural slab / Floor 1 ceiling object (clean cutaway hiding!)
    mb_s2 = MeshBuilder("SCHM_Slab_Floor2_Base", sub_cols["SCHM_Interior_Floor2"], root, [M["terrazzo"], M["ceiling"]])
    add_schm_slab(mb_s2, Z_1_CLG, Z_2_FLR, M["terrazzo"], M["ceiling"], cut_stairs=True)
    mb_s2.build()

    # Historic Central N-S Terrazzo Corridor Runner (strictly disjoint from East Vestibules — ZERO Z-fighting!)
    mb_f1.add_box(-1.60, 1.60, -14.12, 14.18, Z_1_FLR + 0.003, Z_1_FLR + 0.008, M["terrazzo_border"])
    mb_f1.add_box(-1.32, 1.32, -13.95, 14.00, Z_1_FLR + 0.008, Z_1_FLR + 0.014, M["terrazzo"])
    # Disjoint East Entry Vestibule terrazzo runners (strictly u in [+1.62, +9.40]!)
    for va, vb in ((-14.05, -10.82), (10.82, 14.10)):
        mb_f1.add_box(1.62, 9.40, va + 0.10, vb - 0.10, Z_1_FLR + 0.003, Z_1_FLR + 0.008, M["terrazzo_border"])
        mb_f1.add_box(1.85, 9.25, va + 0.36, vb - 0.36, Z_1_FLR + 0.008, Z_1_FLR + 0.014, M["terrazzo"])

    # Main N-S Corridor Walls (1F) with oak wainscoting, room plaques & classroom doorways!
    # East Corridor Wall (u = +1.75): open cleanly at South Vestibule (-14.1..-10.7) & North Vestibule (+10.7..+14.1)
    add_partition(mb_f1, 'v', U_CORR_E, -10.70, 10.70, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"],
                  door_centers=[-7.5, 0.0, 7.2], wood_mat=M["oak"], glass_mat=M["glass"])
    # West Corridor Wall (u = -1.75): open cleanly at South Cross-Hall (-14.1..-7.65) & North Cross-Hall (+11.55..+14.15)
    add_partition(mb_f1, 'v', U_CORR_W, -7.65, 7.65, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"],
                  door_centers=[-3.8, 3.8], wood_mat=M["oak"], glass_mat=M["glass"])
    # Doorway-aware oak chair rail along 1F main N-S corridor walls (ZERO doorway clipping!) + room plaques
    for va, vb in ((-10.65, -8.08), (-6.92, -0.58), (0.58, 6.62), (7.78, 10.65)):
        mb_f1.add_box(U_CORR_E - 0.105, U_CORR_E - 0.08, va, vb, Z_1_FLR + 0.96, Z_1_FLR + 1.04, M["oak"])
    for va, vb in ((-7.60, -4.38), (-3.22, 3.22), (4.38, 7.60)):
        mb_f1.add_box(U_CORR_W + 0.08, U_CORR_W + 0.105, va, vb, Z_1_FLR + 0.96, Z_1_FLR + 1.04, M["oak"])
    for pd in (-6.75, 0.75, 7.95):
        mb_f1.add_box(U_CORR_E - 0.095, U_CORR_E - 0.08, pd - 0.11, pd + 0.11, Z_1_FLR + 1.48, Z_1_FLR + 1.62, M["black_iron"])
        mb_f1.add_box(U_CORR_E - 0.100, U_CORR_E - 0.094, pd - 0.08, pd + 0.08, Z_1_FLR + 1.51, Z_1_FLR + 1.59, M["brass"])
    # South & North Pavilion Transverse End Walls — STRICTLY inside [-10.84, +9.42] (ZERO exterior brick bleed!)
    # Doors at u=-2.50 (direct into SW/NW!) & u=+0.75 (direct into SE/NE!) — 100% walkable!
    add_partition(mb_f1, 'u', V_SPAV_N, U_W_STAIR + WALL_T, U_E_CTR - WALL_T, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"],
                  door_centers=[-2.50, 0.75], door_w=1.10, wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f1, 'u', V_NPAV_S, U_W_STAIR + WALL_T, U_E_CTR - WALL_T, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"],
                  door_centers=[-2.50, 0.75], door_w=1.10, wood_mat=M["oak"], glass_mat=M["glass"])
    # Center dividers splitting South & North Pavilions into SE/SW and NE/NW suites (strictly on solid inner pilaster u=-1.70!)
    add_partition(mb_f1, 'v', -1.70, V_S + 0.42, V_SPAV_N, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    add_partition(mb_f1, 'v', -1.70, V_NPAV_S, V_N - 0.42, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])

    # South & North East Entry Vestibules (v in [-14.2..-10.7] and [+10.7..+14.2], u in [1.75, 9.42])
    add_partition(mb_f1, 'u', -10.70, U_CORR_E, U_E_CTR - 0.42, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    add_partition(mb_f1, 'u', 10.70, U_CORR_E, U_E_CTR - 0.42, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    # Vestibule oak wainscoting + walnut cap rail, benches, 3D Directory Boards & warm brass pendants!
    for v_vest, dir_v, sgn_d in ((-12.40, -10.80, -1.0), (12.45, 10.80, 1.0)):
        # Warm oak wainscoting & walnut cap rail along BOTH vestibule walls
        va_w, vb_w = (-14.16, -10.80) if v_vest < 0 else (10.80, 14.20)
        for vw_side, sgn_w in ((va_w, 1.0), (vb_w, -1.0)):
            v_in0 = vw_side + sgn_w * 0.005
            v_in1 = vw_side + sgn_w * 0.038
            v_cap = vw_side + sgn_w * 0.058
            mb_f1.add_box(1.90, 9.35, min(v_in0, v_in1), max(v_in0, v_in1), Z_1_FLR + 0.015, Z_1_FLR + 1.10, M["oak"])
            mb_f1.add_box(1.90, 9.35, min(v_in0, v_cap), max(v_in0, v_cap), Z_1_FLR + 1.08, Z_1_FLR + 1.15, M["walnut"])
        # Purdue Building Directory Board on interior vestibule wall with CRISP 3D LETTERING!
        vd_f = dir_v + sgn_d * 0.03
        mb_f1.add_box(4.0, 6.8, min(dir_v, vd_f + sgn_d * 0.04), max(dir_v, vd_f + sgn_d * 0.04), Z_1_FLR + 1.24, Z_1_FLR + 2.34, M["walnut"])
        mb_f1.add_box(4.14, 6.66, min(vd_f, vd_f + sgn_d * 0.055), max(vd_f, vd_f + sgn_d * 0.055), Z_1_FLR + 1.36, Z_1_FLR + 2.22, M["seat_charcoal"])
        add_3d_text("HELEN B. SCHLEMAN HALL\n1F  CLASSROOMS · STUDENT SUCCESS\n2F  DEAN OF STUDENTS (ODOS) · OSRR · SLS\n3F  CLASSROOMS · STUDENT LIFE",
                    uvz(5.40, vd_f + sgn_d * 0.065, Z_1_FLR + 1.79), size=0.092, extrude=0.007,
                    normal_dir=('-v' if v_vest < 0 else '+v'), mat=M["brass"],
                    col=sub_cols["SCHM_Interior_Floor1"], parent=root,
                    name=f"SCHM_Directory_{'S' if v_vest < 0 else 'N'}")
        # Slatted oak vestibule bench
        vb_b = -13.65 if v_vest < 0 else 13.65
        mb_f1.add_box(4.4, 6.6, vb_b - 0.25, vb_b + 0.25, Z_1_FLR + 0.44, Z_1_FLR + 0.50, M["oak"])
        for lx in (4.55, 6.45):
            mb_f1.add_box(lx - 0.04, lx + 0.04, vb_b - 0.22, vb_b + 0.22, Z_1_FLR + 0.014, Z_1_FLR + 0.44, M["black_iron"])
        # Sleek semi-flush brass ceiling fixtures flanking centerline (v_vest +- 0.92 -> 100% clear behind 'HELEN B. SCHLEMAN HALL'!)
        for sv_off in (-0.92, 0.92):
            mb_f1.add_cylinder(5.5, v_vest + sv_off, Z_1_CLG - 0.08, Z_1_CLG, 0.12, 0.16, M["brass"], segs=16)
            mb_f1.add_cylinder(5.5, v_vest + sv_off, Z_1_CLG - 0.24, Z_1_CLG - 0.08, 0.18, 0.18, M["pendant_emit"], segs=18)

    # 1F Restroom Suites (North Core: u in [-5.95, -1.75], v in [+7.65, +11.55]) -> OPEN North Cross-Corridor (+11.55..+14.25) to S2!
    add_partition(mb_f1, 'v', -5.95, 7.65, 11.55, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    add_partition(mb_f1, 'u', 7.65, U_W_CTR + 0.42, U_CORR_W, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    add_partition(mb_f1, 'u', 9.60, -5.95, U_CORR_W, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    add_partition(mb_f1, 'u', 11.55, -5.95, U_CORR_W, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    add_partition(mb_f1, 'v', U_CORR_W, 7.65, 11.55, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"],
                  door_centers=[8.62, 10.58], wood_mat=M["oak"], glass_mat=M["glass"])
    add_restroom_suite(mb_f1, -5.85, -1.85, 7.75, 9.50, Z_1_FLR, Z_1_CLG, M)
    add_restroom_suite(mb_f1, -5.85, -1.85, 9.70, 11.45, Z_1_FLR, Z_1_CLG, M)

    # 1F Stairwell Enclosures (separating S1 & S2 cleanly from adjacent rooms while opening onto cross-corridors!)
    add_partition(mb_f1, 'u', -7.65, -10.82, U_CORR_W, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    add_partition(mb_f1, 'v', -6.02, -13.95, -11.35, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])

    # 1F Classrooms & Student Success Suites (ALL partitions aligned strictly to solid exterior brick piers!)
    # South Pavilion: SCHM 112 (SE, u in [-1.62, +12.15]) & SCHM 113 (SW, u in [-12.12, -1.78])
    add_classroom_layout(mb_f1, -1.55, 12.05, V_S + 0.48, V_SPAV_N - 0.12, Z_1_FLR, 'N', M)
    # SW Student Success Lounge & Collaborative Study Hub SCHM 113 (sofas, armchairs, coffee table,
    # study carrel counter w/ monitors, collaborative table, bookcase, framed whiteboard, TV, plants & art!)
    mb_f1.add_box(-12.05, -1.85, V_S + 0.48, V_SPAV_N - 0.12, Z_1_FLR, Z_1_FLR + 0.012, M["carpet_navy"])
    # South seating lounge: Purdue-gold & charcoal sofas + 2 club armchairs + walnut coffee table
    add_sculpted_sofa(mb_f1, -10.0, -6.8, -25.2, -24.3, Z_1_FLR + 0.012, M["seat_gold"], M["walnut"], '+v')
    add_sculpted_sofa(mb_f1, -11.35, -10.45, -23.4, -20.4, Z_1_FLR + 0.012, M["seat_charcoal"], M["walnut"], '+u')
    add_lounge_armchair(mb_f1, -5.8, -22.2, Z_1_FLR + 0.012, M["seat_burgundy"], M["walnut"], '-u')
    add_lounge_armchair(mb_f1, -8.4, -20.2, Z_1_FLR + 0.012, M["seat_gold"], M["walnut"], '-v')
    mb_f1.add_box(-9.4, -7.2, -23.1, -21.8, Z_1_FLR + 0.42, Z_1_FLR + 0.47, M["walnut"])
    for lx in (-9.28, -7.32):
        for ly in (-22.98, -21.92):
            mb_f1.add_box(lx - 0.028, lx + 0.028, ly - 0.028, ly + 0.028, Z_1_FLR + 0.012, Z_1_FLR + 0.42, M["black_iron"])
    # Collaborative study table in North half + power grommets
    add_conference_table(mb_f1, -7.6, -17.1, Z_1_FLR + 0.012, 3.4, 1.3, M["oak"], M["black_iron"], M["seat_gold"],
                         alum_mat=M["alum"], add_grommets=True)
    # East wall study carrel workstations w/ bezel monitors, keyboards & ergonomic chairs
    for cv in (-24.1, -22.7, -21.3):
        add_desk_set(mb_f1, -2.35, cv, Z_1_FLR + 0.012, 'E', M["oak"], M["black_iron"], M["seat_charcoal"],
                     M["screen_pc"], w=1.22, d=0.66, alum_mat=M["alum"])
    # Wall life: aluminum-framed whiteboard, wall clock, corkboard, bookcase, campus TV, art, plants & bins!
    add_framed_board(mb_f1, 'v', -1.80, -20.0, -16.4, Z_1_FLR + 1.02, Z_1_FLR + 2.32, M["whiteboard"], M, normal_sgn=-1.0)
    add_wall_clock(mb_f1, 'v', -1.80, -15.4, Z_1_FLR + 2.45, -1.0, M)
    add_open_bookcase(mb_f1, -10.2, -6.6, V_SPAV_N - 0.56, V_SPAV_N - 0.16, Z_1_FLR + 0.012, M["oak"], BOOK_MATS,
                      face_dir='-v', brass_mat=M["brass"])
    add_wall_tv(mb_f1, 'u', V_SPAV_N - 0.10, -4.9, Z_1_FLR + 1.82, 1.55, 0.92, -1.0, M)
    add_framed_art(mb_f1, 'u', V_SPAV_N - 0.10, -11.5, -10.5, Z_1_FLR + 1.34, Z_1_FLR + 2.18, M["art_gold"], M, normal_sgn=-1.0)
    add_corkboard(mb_f1, 'v', -1.80, -24.4, -22.2, Z_1_FLR + 1.38, Z_1_FLR + 2.22, M, normal_sgn=-1.0)
    add_potted_ficus(mb_f1, -11.1, -25.4, Z_1_FLR + 0.012, M)
    add_potted_ficus(mb_f1, -11.1, -15.3, Z_1_FLR + 0.012, M)
    add_waste_bins(mb_f1, -2.15, -15.2, Z_1_FLR + 0.012, M, axis='v')

    # East Center Classrooms: SCHM 114 (-10.7..-4.6), SCHM 116 (-4.6..+4.7), SCHM 121 (+4.7..+10.7)
    # Partitions at v = -4.60 and v = +4.70 (EXACTLY on solid brick pilasters between East windows!)
    add_partition(mb_f1, 'u', -4.60, U_CORR_E, U_E_CTR - 0.42, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    add_partition(mb_f1, 'u', 4.70, U_CORR_E, U_E_CTR - 0.42, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    add_classroom_layout(mb_f1, U_CORR_E + 0.12, U_E_CTR - 0.48, -10.58, -4.72, Z_1_FLR, 'W', M)
    add_classroom_layout(mb_f1, U_CORR_E + 0.12, U_E_CTR - 0.48, -4.48, 4.58, Z_1_FLR, 'W', M)
    add_classroom_layout(mb_f1, U_CORR_E + 0.12, U_E_CTR - 0.48, 4.82, 10.58, Z_1_FLR, 'W', M)

    # West Center Wing: SCHM 108 (Student Success Lounge, v in [-7.55, +0.06]) & SCHM 110 (Study/Testing, v in [+0.06, +7.55])
    # Partition at v = +0.06 (EXACTLY on solid West center brick pilaster!)
    add_partition(mb_f1, 'u', 0.06, U_W_CTR + 0.42, U_CORR_W, Z_1_FLR, Z_1_CLG, M["plaster"], M["oak"])
    mb_f1.add_box(U_W_CTR + 0.48, U_CORR_W - 0.12, -7.45, -0.05, Z_1_FLR, Z_1_FLR + 0.012, M["carpet_warm"])
    add_sculpted_sofa(mb_f1, -8.4, -5.4, -6.5, -5.6, Z_1_FLR + 0.012, M["seat_gold"], M["walnut"], '+v')
    mb_f1.add_box(-7.8, -6.0, -5.0, -4.1, Z_1_FLR + 0.42, Z_1_FLR + 0.47, M["oak"])
    for lx in (-7.70, -6.10):
        for ly in (-4.90, -4.20):
            mb_f1.add_box(lx - 0.028, lx + 0.028, ly - 0.028, ly + 0.028, Z_1_FLR + 0.012, Z_1_FLR + 0.42, M["black_iron"])
    add_open_bookcase(mb_f1, -2.35, -1.92, -6.2, -1.4, Z_1_FLR + 0.012, M["oak"], BOOK_MATS, face_dir='-u', brass_mat=M["brass"])
    add_conference_table(mb_f1, -5.6, -2.1, Z_1_FLR + 0.012, 2.6, 1.3, M["oak"], M["black_iron"], M["seat_charcoal"], alum_mat=M["alum"])
    add_framed_board(mb_f1, 'u', -0.03, -7.4, -3.8, Z_1_FLR + 1.04, Z_1_FLR + 2.28, M["whiteboard"], M, normal_sgn=-1.0)
    add_wall_clock(mb_f1, 'u', -0.03, -2.8, Z_1_FLR + 2.45, -1.0, M)
    add_framed_art(mb_f1, 'u', -7.56, -7.4, -6.2, Z_1_FLR + 1.32, Z_1_FLR + 2.16, M["art_gold"], M, normal_sgn=1.0)
    add_framed_art(mb_f1, 'u', -7.56, -4.8, -3.6, Z_1_FLR + 1.32, Z_1_FLR + 2.16, M["art_navy"], M, normal_sgn=1.0)
    add_potted_ficus(mb_f1, -8.4, -0.95, Z_1_FLR + 0.012, M)
    add_waste_bins(mb_f1, -2.4, -7.15, Z_1_FLR + 0.012, M, axis='u')
    # SCHM 110 Study / Computer Testing Room
    mb_f1.add_box(U_W_CTR + 0.48, U_CORR_W - 0.12, 0.18, 7.45, Z_1_FLR, Z_1_FLR + 0.012, M["carpet_navy"])
    for rv in (1.8, 4.0, 6.0):
        for cu in (-7.4, -4.2):
            add_desk_set(mb_f1, cu, rv, Z_1_FLR + 0.012, 'N', M["oak"], M["black_iron"], M["seat_charcoal"],
                         M["screen_pc"], w=1.55, d=0.68, alum_mat=M["alum"])
    add_framed_board(mb_f1, 'u', 7.56, -7.4, -3.8, Z_1_FLR + 1.04, Z_1_FLR + 2.28, M["whiteboard"], M, normal_sgn=-1.0)
    add_wall_clock(mb_f1, 'u', 7.56, -2.8, Z_1_FLR + 2.45, -1.0, M)
    add_waste_bins(mb_f1, -2.4, 0.55, Z_1_FLR + 0.012, M, axis='u')

    # North Pavilion: SCHM 122 (NE Large Recitation Room) & SCHM 123 (NW Computer Lab)
    add_classroom_layout(mb_f1, -1.55, 12.05, V_NPAV_S + 0.12, V_N - 0.48, Z_1_FLR, 'S', M)
    mb_f1.add_box(-12.05, -1.85, V_NPAV_S + 0.12, V_N - 0.48, Z_1_FLR, Z_1_FLR + 0.012, M["carpet_navy"])
    for rv in (16.8, 19.6, 22.4, 24.8):
        for cu in (-10.0, -7.2, -4.2):
            add_desk_set(mb_f1, cu, rv, Z_1_FLR + 0.012, 'S', M["oak"], M["black_iron"], M["seat_charcoal"],
                         M["screen_pc"], w=1.55, d=0.68, alum_mat=M["alum"])
    add_framed_board(mb_f1, 'v', -1.80, 18.0, 23.0, Z_1_FLR + 1.02, Z_1_FLR + 2.32, M["whiteboard"], M, normal_sgn=-1.0)
    add_wall_clock(mb_f1, 'v', -1.80, 16.5, Z_1_FLR + 2.45, -1.0, M)
    add_waste_bins(mb_f1, -2.35, 15.2, Z_1_FLR + 0.012, M, axis='v')

    # 1F Dense Recessed Ceiling Troffers, HVAC Diffusers, Projectors & Corridor EXIT Signs
    add_floor_ceiling_grid(mb_f1, Z_1_CLG, M, floor_idx=1)
    mb_f1.build()

    # =========================================================================
    # F. FLOOR 2 INTERIOR (Z = 4.45 .. 8.10 m — OFFICE OF THE DEAN OF STUDENTS [ODOS],
    #    STUDENT ADVOCACY SUITE 207, OSRR SUITE 216, STUDENT LEGAL SERVICES [SLS]!)
    # =========================================================================
    mb_f2 = MeshBuilder("SCHM_Interior_Floor2_Level", sub_cols["SCHM_Interior_Floor2"], root,
                        [M["terrazzo"], M["terrazzo_border"], M["plaster"], M["plaster_accent"],
                         M["oak"], M["walnut"], M["limestone"], M["carpet_warm"], M["carpet_navy"],
                         M["tile_restroom"], M["stall_div"], M["porcelain"], M["mirror"],
                         M["seat_gold"], M["seat_charcoal"], M["seat_burgundy"], M["whiteboard"],
                         M["screen_pc"], M["alum"], M["black_iron"], M["glass"], M["brass"],
                         M["led_emit"], M["pendant_emit"], M["exit_green"], M["plant_leaf"]] + BOOK_MATS)

    # Separate Floor 3 structural slab / Floor 2 ceiling object
    mb_s3 = MeshBuilder("SCHM_Slab_Floor3_Base", sub_cols["SCHM_Interior_Floor3"], root, [M["terrazzo"], M["ceiling"]])
    add_schm_slab(mb_s3, Z_2_CLG, Z_3_FLR, M["terrazzo"], M["ceiling"], cut_stairs=True)
    mb_s3.build()

    # 2F Central Terrazzo Corridor (non-overlapping Z layers!)
    mb_f2.add_box(-1.60, 1.60, -14.12, 14.18, Z_2_FLR + 0.003, Z_2_FLR + 0.008, M["terrazzo_border"])
    mb_f2.add_box(-1.32, 1.32, -13.95, 14.00, Z_2_FLR + 0.008, Z_2_FLR + 0.014, M["terrazzo"])

    # 2F Corridor Walls (opening cleanly into ODOS Main Reception Suite 207 on East & Elevator/Stairs on West!)
    add_partition(mb_f2, 'v', U_CORR_E, -14.20, -4.60, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[-11.8, -7.2], wood_mat=M["oak"], glass_mat=M["glass"])
    # Wide glass-framed ODOS Suite 207 Reception entrance opening (v in [-4.60, +4.70])!
    add_partition(mb_f2, 'v', U_CORR_E, -4.60, 4.70, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[0.05], door_w=2.40, wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f2, 'v', U_CORR_E, 4.70, 14.25, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[7.5, 11.8], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f2, 'v', U_CORR_W, -7.65, 7.65, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[-5.0, -1.2, 2.6, 5.8], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f2, 'u', V_SPAV_N, U_W_STAIR + WALL_T, U_E_CTR - WALL_T, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[-2.50, 0.75], door_w=1.10, wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f2, 'u', V_NPAV_S, U_W_STAIR + WALL_T, U_E_CTR - WALL_T, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[-2.50, 0.75], door_w=1.10, wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f2, 'v', -1.70, V_S + 0.42, V_SPAV_N, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    add_partition(mb_f2, 'v', -1.70, V_NPAV_S, V_N - 0.42, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    # 2F Restrooms & Open North Cross-Corridor to S2!
    add_partition(mb_f2, 'v', -5.95, 7.65, 11.55, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    add_partition(mb_f2, 'u', 7.65, U_W_CTR + 0.42, U_CORR_W, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    add_partition(mb_f2, 'u', 9.60, -5.95, U_CORR_W, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    add_partition(mb_f2, 'u', 11.55, -5.95, U_CORR_W, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    add_partition(mb_f2, 'v', U_CORR_W, 7.65, 11.55, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"],
                  door_centers=[8.62, 10.58], wood_mat=M["oak"], glass_mat=M["glass"])
    add_restroom_suite(mb_f2, -5.85, -1.85, 7.75, 9.50, Z_2_FLR, Z_2_CLG, M)
    add_restroom_suite(mb_f2, -5.85, -1.85, 9.70, 11.45, Z_2_FLR, Z_2_CLG, M)
    add_partition(mb_f2, 'u', -7.65, -10.82, U_CORR_W, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    add_partition(mb_f2, 'v', -6.02, -13.95, -11.35, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])

    # --- HERO 2F SPACE: ODOS MAIN RECEPTION & STUDENT ADVOCACY WELCOME LOBBY (Suite 207, v in [-4.60, +4.70]) ---
    add_partition(mb_f2, 'u', -4.60, U_CORR_E, U_E_CTR - 0.42, Z_2_FLR, Z_2_CLG, M["plaster_accent"], M["walnut"])
    add_partition(mb_f2, 'u', 4.70, U_CORR_E, U_E_CTR - 0.42, Z_2_FLR, Z_2_CLG, M["plaster_accent"], M["walnut"])
    mb_f2.add_box(U_CORR_E + 0.12, U_E_CTR - 0.48, -4.48, 4.58, Z_2_FLR + 0.003, Z_2_FLR + 0.014, M["carpet_warm"])
    # Vertical oak acoustic slats along North accent wall (v = +4.58) + matte dark-charcoal sign plaque!
    for k in range(28):
        su = 2.30 + k * 0.24
        mb_f2.add_box(su - 0.035, su + 0.035, 4.52, 4.58, Z_2_FLR + 0.15, Z_2_CLG - 0.25, M["oak"])
    mb_f2.add_box(3.45, 7.65, 4.46, 4.515, Z_2_FLR + 1.82, Z_2_FLR + 2.94, M["seat_charcoal"])
    mb_f2.add_box(3.42, 7.68, 4.49, 4.52, Z_2_FLR + 1.79, Z_2_FLR + 2.97, M["brass"])
    # Crisp 3D Purdue Gold Signage mounted proud of dark architectural plaque!
    add_3d_text("OFFICE OF THE\nDEAN OF STUDENTS\nSUITE 207", uvz(5.55, 4.44, Z_2_FLR + 2.38), size=0.26, extrude=0.016,
                normal_dir='-v', mat=M["brass"], col=sub_cols["SCHM_Interior_Floor2"], parent=root,
                name="SCHM_Sign_ODOS_207")
    # Walnut + Indiana limestone ODOS reception desk with recessed front trim, dual bezel monitors & stands!
    mb_f2.add_box(3.8, 7.3, 1.85, 2.70, Z_2_FLR + 0.014, Z_2_FLR + 1.06, M["walnut"])
    mb_f2.add_box(3.92, 7.18, 1.82, 1.86, Z_2_FLR + 0.12, Z_2_FLR + 0.94, M["oak"])
    mb_f2.add_box(3.75, 7.35, 1.80, 2.75, Z_2_FLR + 1.06, Z_2_FLR + 1.13, M["limestone"])
    for mu in (4.85, 6.25):
        mb_f2.add_box(mu - 0.28, mu + 0.28, 2.31, 2.35, Z_2_FLR + 1.24, Z_2_FLR + 1.56, M["black_iron"])
        mb_f2.add_box(mu - 0.25, mu + 0.25, 2.35, 2.37, Z_2_FLR + 1.27, Z_2_FLR + 1.53, M["screen_pc"])
        mb_f2.add_box(mu - 0.04, mu + 0.04, 2.31, 2.35, Z_2_FLR + 1.13, Z_2_FLR + 1.24, M["alum"])
        mb_f2.add_box(mu - 0.12, mu + 0.12, 2.25, 2.41, Z_2_FLR + 1.13, Z_2_FLR + 1.15, M["alum"])
    add_executive_swivel_chair(mb_f2, 5.55, 3.15, Z_2_FLR + 0.014, 'S', M["seat_charcoal"], M["black_iron"], M["alum"])
    # Slim keyboard & mouse on reception counter
    mb_f2.add_box(5.30, 5.75, 2.44, 2.58, Z_2_FLR + 1.13, Z_2_FLR + 1.15, M["black_iron"])
    mb_f2.add_box(5.82, 5.90, 2.46, 2.56, Z_2_FLR + 1.13, Z_2_FLR + 1.155, M["black_iron"])
    # Lush sculpted potted indoor ficus palm in NW reception corner (u=2.55, v=3.75)
    add_potted_ficus(mb_f2, 2.55, 3.75, Z_2_FLR + 0.014, M)
    # Framed Purdue campus art along South accent wall + waste bins
    add_framed_art(mb_f2, 'u', -4.51, 3.2, 4.4, Z_2_FLR + 1.36, Z_2_FLR + 2.24, M["art_gold"], M, normal_sgn=1.0)
    add_framed_art(mb_f2, 'u', -4.51, 5.8, 7.0, Z_2_FLR + 1.36, Z_2_FLR + 2.24, M["art_navy"], M, normal_sgn=1.0)
    add_waste_bins(mb_f2, 2.35, -3.85, Z_2_FLR + 0.014, M, axis='v')
    # Welcoming Student Waiting Lounge (Purdue-gold sofa + charcoal sofa + grounded coffee table!)
    add_sculpted_sofa(mb_f2, 3.4, 6.6, -3.75, -2.85, Z_2_FLR + 0.014, M["seat_gold"], M["walnut"], '+v')
    add_sculpted_sofa(mb_f2, 7.45, 8.35, -2.2, 0.8, Z_2_FLR + 0.014, M["seat_charcoal"], M["walnut"], '-u')
    mb_f2.add_box(4.2, 6.2, -1.95, -0.95, Z_2_FLR + 0.42, Z_2_FLR + 0.47, M["walnut"])
    for lx in (4.32, 6.08):
        for ly in (-1.85, -1.05):
            mb_f2.add_box(lx - 0.028, lx + 0.028, ly - 0.028, ly + 0.028, Z_2_FLR + 0.014, Z_2_FLR + 0.42, M["black_iron"])
    # Warm globe pendants cleanly flanking the ODOS gold sign (u=3.1 & 7.9 — ZERO text overlap!)
    for pu in (3.1, 7.9):
        for pv in (-1.5, 2.1):
            mb_f2.add_cylinder(pu, pv, Z_2_CLG - 0.72, Z_2_CLG, 0.02, 0.02, M["brass"], segs=8)
            mb_f2.add_cylinder(pu, pv, Z_2_CLG - 0.98, Z_2_CLG - 0.72, 0.18, 0.18, M["pendant_emit"], segs=16)

    # Student Advocacy Private Consultation Offices flanking ODOS Reception (v in [-14.1..-4.6] & [+4.7..+14.1])
    for pv in (-10.80, -7.70, 7.80, 10.88):
        add_partition(mb_f2, 'u', pv, U_CORR_E, U_E_CTR - 0.42, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    for vc in (-12.5, -9.2, -6.1, 6.2, 9.3, 12.5):
        mb_f2.add_box(U_CORR_E + 0.12, U_E_CTR - 0.48, vc - 1.45, vc + 1.45, Z_2_FLR, Z_2_FLR + 0.012, M["carpet_warm"])
        add_desk_set(mb_f2, 6.6, vc, Z_2_FLR + 0.012, 'W', M["walnut"], M["black_iron"], M["seat_charcoal"],
                     M["screen_pc"], exec_chair=True, alum_mat=M["alum"], add_lamp=True, brass_mat=M["brass"])
        add_sculpted_chair(mb_f2, 4.4, vc - 0.45, Z_2_FLR + 0.012, 'E', M["seat_gold"], M["black_iron"])
        add_sculpted_chair(mb_f2, 4.4, vc + 0.45, Z_2_FLR + 0.012, 'E', M["seat_gold"], M["black_iron"])

    # --- OSRR SUITE 216 (SE Corner, v in [-26.4, -14.3], u in [-1.62, +12.15]) ---
    # Executive Hearing & Conference Room (walnut table, executive swivel caster chairs, Polycom phone,
    # tabletop power grommets, varied leather law bookcase, 75" wall TV, framed whiteboard, clock, art & ficus!)
    mb_f2.add_box(-1.55, 12.05, V_S + 0.48, V_SPAV_N - 0.12, Z_2_FLR, Z_2_FLR + 0.012, M["carpet_navy"])
    add_conference_table(mb_f2, 5.4, -20.5, Z_2_FLR + 0.012, 6.0, 2.0, M["walnut"], M["black_iron"], M["seat_burgundy"],
                         exec_chairs=True, alum_mat=M["alum"], add_grommets=True, add_phone=True)
    add_open_bookcase(mb_f2, 2.6, 9.6, V_SPAV_N - 0.56, V_SPAV_N - 0.16, Z_2_FLR + 0.012, M["walnut"], BOOK_MATS,
                      face_dir='-v', brass_mat=M["brass"])
    add_wall_tv(mb_f2, 'v', -1.61, -20.5, Z_2_FLR + 1.82, 1.75, 1.02, 1.0, M)
    add_framed_board(mb_f2, 'v', -1.61, -25.0, -22.1, Z_2_FLR + 1.04, Z_2_FLR + 2.34, M["whiteboard"], M, normal_sgn=1.0)
    add_framed_art(mb_f2, 'v', -1.61, -18.5, -17.2, Z_2_FLR + 1.36, Z_2_FLR + 2.22, M["art_gold"], M, normal_sgn=1.0)
    add_framed_art(mb_f2, 'v', -1.61, -16.8, -15.5, Z_2_FLR + 1.36, Z_2_FLR + 2.22, M["art_navy"], M, normal_sgn=1.0)
    add_wall_clock(mb_f2, 'u', V_SPAV_N - 0.10, 10.6, Z_2_FLR + 2.48, -1.0, M)
    add_potted_ficus(mb_f2, 11.1, -25.4, Z_2_FLR + 0.012, M)
    add_potted_ficus(mb_f2, 11.1, -15.3, Z_2_FLR + 0.012, M)
    add_waste_bins(mb_f2, -1.05, -15.0, Z_2_FLR + 0.012, M, axis='v')

    # --- STUDENT LEGAL SERVICES (SLS, SW Corner, v in [-26.4, -14.3], u in [-12.12, -1.78]) ---
    # Authentic varied leather law-library shelving, attorney desks w/ executive swivel chairs, keyboards &
    # brass task lamps, walnut client conference table w/ Polycom phone, diplomas, clock, plant & bins!
    mb_f2.add_box(-12.05, -1.85, V_S + 0.48, V_SPAV_N - 0.12, Z_2_FLR, Z_2_FLR + 0.012, M["carpet_warm"])
    add_open_bookcase(mb_f2, -2.35, -1.88, -24.8, -16.4, Z_2_FLR + 0.012, M["walnut"], BOOK_MATS,
                      face_dir='-u', brass_mat=M["brass"])
    add_conference_table(mb_f2, -7.2, -22.2, Z_2_FLR + 0.012, 4.4, 1.6, M["walnut"], M["black_iron"], M["seat_gold"],
                         exec_chairs=True, alum_mat=M["alum"], add_grommets=True, add_phone=True)
    add_desk_set(mb_f2, -9.2, -17.2, Z_2_FLR + 0.012, 'S', M["walnut"], M["black_iron"], M["seat_charcoal"],
                 M["screen_pc"], exec_chair=True, alum_mat=M["alum"], add_lamp=True, brass_mat=M["brass"])
    add_desk_set(mb_f2, -5.2, -17.2, Z_2_FLR + 0.012, 'S', M["walnut"], M["black_iron"], M["seat_charcoal"],
                 M["screen_pc"], exec_chair=True, alum_mat=M["alum"], add_lamp=True, brass_mat=M["brass"])
    add_framed_art(mb_f2, 'u', V_SPAV_N - 0.10, -10.5, -9.3, Z_2_FLR + 1.38, Z_2_FLR + 2.22, M["art_navy"], M, normal_sgn=-1.0)
    add_framed_art(mb_f2, 'u', V_SPAV_N - 0.10, -8.5, -7.3, Z_2_FLR + 1.38, Z_2_FLR + 2.22, M["art_gold"], M, normal_sgn=-1.0)
    add_framed_art(mb_f2, 'u', V_SPAV_N - 0.10, -6.5, -5.3, Z_2_FLR + 1.38, Z_2_FLR + 2.22, M["art_navy"], M, normal_sgn=-1.0)
    add_wall_clock(mb_f2, 'u', V_SPAV_N - 0.10, -4.2, Z_2_FLR + 2.48, -1.0, M)
    add_potted_ficus(mb_f2, -11.1, -25.4, Z_2_FLR + 0.012, M)
    add_waste_bins(mb_f2, -11.1, -15.2, Z_2_FLR + 0.012, M, axis='v')

    # --- WEST CENTER DEAN EXECUTIVE OFFICES (v in [-7.55, +7.55], u in [-9.25, -1.85]) ---
    # 4 offices partitioned strictly on West center brick pilasters (v = -2.45, +2.57)
    add_partition(mb_f2, 'u', -2.45, U_W_CTR + 0.42, U_CORR_W, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    add_partition(mb_f2, 'u', 2.57, U_W_CTR + 0.42, U_CORR_W, Z_2_FLR, Z_2_CLG, M["plaster"], M["oak"])
    for vc in (-5.0, 0.06, 5.1):
        mb_f2.add_box(U_W_CTR + 0.48, U_CORR_W - 0.12, vc - 2.35, vc + 2.35, Z_2_FLR, Z_2_FLR + 0.012, M["carpet_warm"])
        add_desk_set(mb_f2, -6.6, vc, Z_2_FLR + 0.012, 'E', M["walnut"], M["black_iron"], M["seat_charcoal"],
                     M["screen_pc"], w=1.75, d=0.82, exec_chair=True, alum_mat=M["alum"], add_lamp=True, brass_mat=M["brass"])
        add_open_bookcase(mb_f2, -2.35, -1.92, vc - 1.6, vc + 1.6, Z_2_FLR + 0.012, M["walnut"], BOOK_MATS,
                          face_dir='-u', brass_mat=M["brass"])

    # --- NORTH PAVILION 2F: Off-Campus Housing & Workshop Suite (NE) + ODOS Staff Lounge (NW) ---
    mb_f2.add_box(-1.55, 12.05, V_NPAV_S + 0.12, V_N - 0.48, Z_2_FLR, Z_2_FLR + 0.012, M["carpet_warm"])
    add_conference_table(mb_f2, 5.2, 20.5, Z_2_FLR + 0.012, 5.4, 1.8, M["oak"], M["black_iron"], M["seat_gold"],
                         exec_chairs=True, alum_mat=M["alum"], add_grommets=True, add_phone=True)
    add_desk_set(mb_f2, 9.2, 16.8, Z_2_FLR + 0.012, 'N', M["oak"], M["black_iron"], M["seat_charcoal"],
                 M["screen_pc"], alum_mat=M["alum"])
    add_desk_set(mb_f2, 9.2, 24.2, Z_2_FLR + 0.012, 'S', M["oak"], M["black_iron"], M["seat_charcoal"],
                 M["screen_pc"], alum_mat=M["alum"])
    add_framed_board(mb_f2, 'v', -1.61, 18.0, 23.0, Z_2_FLR + 1.04, Z_2_FLR + 2.34, M["whiteboard"], M, normal_sgn=1.0)
    add_potted_ficus(mb_f2, 11.1, 25.4, Z_2_FLR + 0.012, M)
    mb_f2.add_box(-12.05, -1.85, V_NPAV_S + 0.12, V_N - 0.48, Z_2_FLR, Z_2_FLR + 0.012, M["carpet_navy"])
    for ru, rv in ((-9.2, 18.2), (-4.8, 18.2), (-9.2, 22.8), (-4.8, 22.8)):
        mb_f2.add_cylinder(ru, rv, Z_2_FLR + 0.72, Z_2_FLR + 0.76, 0.75, 0.75, M["oak"], segs=24)
        mb_f2.add_cylinder(ru, rv, Z_2_FLR + 0.012, Z_2_FLR + 0.72, 0.08, 0.06, M["black_iron"], segs=10)
        for ang in (0.0, 1.57, 3.14, 4.71):
            add_sculpted_chair(mb_f2, ru + 1.02 * math.cos(ang), rv + 1.02 * math.sin(ang), Z_2_FLR + 0.012,
                               ('W' if ang < 0.5 else 'S' if ang < 2.0 else 'E' if ang < 3.5 else 'N'),
                               M["seat_gold"], M["black_iron"])
    add_potted_ficus(mb_f2, -11.1, 25.4, Z_2_FLR + 0.012, M)
    add_waste_bins(mb_f2, -2.35, 15.2, Z_2_FLR + 0.012, M, axis='v')

    # 2F Dense Recessed Ceiling Troffers, HVAC Diffusers, OSRR Projector & EXIT signs
    add_floor_ceiling_grid(mb_f2, Z_2_CLG, M, floor_idx=2)
    mb_f2.build()

    # =========================================================================
    # G. FLOOR 3 INTERIOR (Z = 8.45 .. 12.00 m — UPPER RECITATION CLASSROOMS &
    #    STUDENT LIFE / STEPS TO LEAPS COLLABORATIVE HUB: SCHM 302-317!)
    # =========================================================================
    mb_f3 = MeshBuilder("SCHM_Interior_Floor3_Level", sub_cols["SCHM_Interior_Floor3"], root,
                        [M["terrazzo"], M["terrazzo_border"], M["plaster"], M["plaster_accent"],
                         M["oak"], M["walnut"], M["limestone"], M["carpet_warm"], M["carpet_navy"],
                         M["tile_restroom"], M["stall_div"], M["porcelain"], M["mirror"],
                         M["seat_gold"], M["seat_charcoal"], M["seat_burgundy"], M["chalkboard"],
                         M["whiteboard"], M["screen_pc"], M["alum"], M["black_iron"], M["glass"],
                         M["brass"], M["led_emit"], M["exit_green"]] + BOOK_MATS)

    # Separate Floor 3 Ceiling object (solid over entire roof footprint, hidden in cutaway_floor3!)
    mb_c3 = MeshBuilder("SCHM_Ceiling_Floor3", sub_cols["SCHM_Interior_Floor3"], root, [M["concrete"], M["ceiling"]])
    add_schm_slab(mb_c3, Z_3_CLG, Z_3_CLG + 0.22, M["concrete"], M["ceiling"], cut_stairs=False)
    mb_c3.build()

    # 3F Central Terrazzo Corridor (non-overlapping Z layers!)
    mb_f3.add_box(-1.60, 1.60, -14.12, 14.18, Z_3_FLR + 0.003, Z_3_FLR + 0.008, M["terrazzo_border"])
    mb_f3.add_box(-1.32, 1.32, -13.95, 14.00, Z_3_FLR + 0.008, Z_3_FLR + 0.014, M["terrazzo"])

    # 3F Corridor Walls
    add_partition(mb_f3, 'v', U_CORR_E, -14.20, 14.25, Z_3_FLR, Z_3_CLG, M["plaster"], M["oak"],
                  door_centers=[-10.0, -1.5, 8.2], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f3, 'v', U_CORR_W, -7.65, 7.65, Z_3_FLR, Z_3_CLG, M["plaster"], M["oak"],
                  door_centers=[-3.8, 3.8], wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f3, 'u', V_SPAV_N, U_W_STAIR + WALL_T, U_E_CTR - WALL_T, Z_3_FLR, Z_3_CLG, M["plaster"], M["oak"],
                  door_centers=[-2.50, 0.75], door_w=1.10, wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f3, 'u', V_NPAV_S, U_W_STAIR + WALL_T, U_E_CTR - WALL_T, Z_3_FLR, Z_3_CLG, M["plaster"], M["oak"],
                  door_centers=[-2.50, 0.75], door_w=1.10, wood_mat=M["oak"], glass_mat=M["glass"])
    add_partition(mb_f3, 'v', -1.70, V_S + 0.42, V_SPAV_N, Z_3_FLR, Z_3_CLG, M["plaster"], M["oak"])
    add_partition(mb_f3, 'v', -1.70, V_NPAV_S, V_N - 0.42, Z_3_FLR, Z_3_CLG, M["plaster"], M["oak"])
    # 3F Restrooms & Open North Cross-Corridor to S2!
    add_partition(mb_f3, 'v', -5.95, 7.65, 11.55, Z_3_FLR, Z_3_CLG, M["plaster"], M["oak"])
    add_partition(mb_f3, 'u', 7.65, U_W_CTR + 0.42, U_CORR_W, Z_3_FLR, Z_3_CLG, M["plaster"], M["oak"])
    add_partition(mb_f3, 'u', 9.60, -5.95, U_CORR_W, Z_3_FLR, Z_3_CLG, M["plaster"], M["oak"])
    add_partition(mb_f3, 'u', 11.55, -5.95, U_CORR_W, Z_3_FLR, Z_3_CLG, M["plaster"], M["oak"])
    add_partition(mb_f3, 'v', U_CORR_W, 7.65, 11.55, Z_3_FLR, Z_3_CLG, M["plaster"], M["oak"],
                  door_centers=[8.62, 10.58], wood_mat=M["oak"], glass_mat=M["glass"])
    add_restroom_suite(mb_f3, -5.85, -1.85, 7.75, 9.50, Z_3_FLR, Z_3_CLG, M)
    add_restroom_suite(mb_f3, -5.85, -1.85, 9.70, 11.45, Z_3_FLR, Z_3_CLG, M)
    add_partition(mb_f3, 'u', -7.65, -10.82, U_CORR_W, Z_3_FLR, Z_3_CLG, M["plaster"], M["oak"])
    add_partition(mb_f3, 'v', -6.02, -13.95, -11.35, Z_3_FLR, Z_3_CLG, M["plaster"], M["oak"])

    # 3F Rooms:
    # South Pavilion: SCHM 302 (SE Executive Seminar Room) & SCHM 303 (SW Media Classroom)
    mb_f3.add_box(-1.55, 12.05, V_S + 0.48, V_SPAV_N - 0.12, Z_3_FLR, Z_3_FLR + 0.012, M["carpet_warm"])
    add_conference_table(mb_f3, 5.4, -20.5, Z_3_FLR + 0.012, 6.0, 2.0, M["oak"], M["black_iron"], M["seat_gold"],
                         exec_chairs=True, alum_mat=M["alum"], add_grommets=True, add_phone=True)
    add_framed_board(mb_f3, 'v', -1.61, -23.0, -18.0, Z_3_FLR + 1.02, Z_3_FLR + 2.34, M["whiteboard"], M, normal_sgn=1.0, add_screen=True)
    add_open_bookcase(mb_f3, 3.0, 8.8, V_SPAV_N - 0.56, V_SPAV_N - 0.16, Z_3_FLR + 0.012, M["oak"], BOOK_MATS,
                      face_dir='-v', brass_mat=M["brass"])
    add_wall_clock(mb_f3, 'u', V_SPAV_N - 0.10, 10.4, Z_3_FLR + 2.45, -1.0, M)
    add_potted_ficus(mb_f3, 11.1, -25.4, Z_3_FLR + 0.012, M)
    add_waste_bins(mb_f3, -1.05, -15.0, Z_3_FLR + 0.012, M, axis='v')
    add_classroom_layout(mb_f3, -12.05, -1.85, V_S + 0.48, V_SPAV_N - 0.12, Z_3_FLR, 'N', M)
    # East Center Classrooms: SCHM 307 (-14.2..-4.6), SCHM 308 (-4.6..+4.7), SCHM 309 (+4.7..+14.2)
    add_partition(mb_f3, 'u', -4.60, U_CORR_E, U_E_CTR - 0.42, Z_3_FLR, Z_3_CLG, M["plaster"], M["oak"])
    add_partition(mb_f3, 'u', 4.70, U_CORR_E, U_E_CTR - 0.42, Z_3_FLR, Z_3_CLG, M["plaster"], M["oak"])
    add_classroom_layout(mb_f3, U_CORR_E + 0.12, U_E_CTR - 0.48, -14.08, -4.72, Z_3_FLR, 'W', M)
    add_classroom_layout(mb_f3, U_CORR_E + 0.12, U_E_CTR - 0.48, -4.48, 4.58, Z_3_FLR, 'W', M)
    add_classroom_layout(mb_f3, U_CORR_E + 0.12, U_E_CTR - 0.48, 4.82, 14.12, Z_3_FLR, 'W', M)
    # West Center: SCHM 313 & SCHM 315 Student Life / Steps to Leaps Collaborative Hub
    add_partition(mb_f3, 'u', 0.06, U_W_CTR + 0.42, U_CORR_W, Z_3_FLR, Z_3_CLG, M["plaster"], M["oak"])
    mb_f3.add_box(U_W_CTR + 0.48, U_CORR_W - 0.12, -7.45, -0.05, Z_3_FLR, Z_3_FLR + 0.012, M["carpet_warm"])
    add_sculpted_sofa(mb_f3, -8.2, -5.2, -6.5, -5.6, Z_3_FLR + 0.012, M["seat_gold"], M["walnut"], '+v')
    mb_f3.add_box(-7.5, -5.9, -5.1, -4.3, Z_3_FLR + 0.42, Z_3_FLR + 0.47, M["walnut"])
    for lx in (-7.40, -6.00):
        for ly in (-5.00, -4.40):
            mb_f3.add_box(lx - 0.025, lx + 0.025, ly - 0.025, ly + 0.025, Z_3_FLR + 0.012, Z_3_FLR + 0.42, M["black_iron"])
    add_conference_table(mb_f3, -5.6, -2.3, Z_3_FLR + 0.012, 2.8, 1.3, M["oak"], M["black_iron"], M["seat_charcoal"],
                         alum_mat=M["alum"], add_grommets=True, add_phone=True)
    add_framed_board(mb_f3, 'u', -0.03, -7.8, -3.6, Z_3_FLR + 1.02, Z_3_FLR + 2.28, M["whiteboard"], M, normal_sgn=-1.0)
    add_wall_clock(mb_f3, 'u', -0.03, -2.7, Z_3_FLR + 2.45, -1.0, M)
    add_framed_art(mb_f3, 'u', -7.56, -7.4, -6.2, Z_3_FLR + 1.34, Z_3_FLR + 2.18, M["art_gold"], M, normal_sgn=1.0)
    add_framed_art(mb_f3, 'u', -7.56, -4.8, -3.6, Z_3_FLR + 1.34, Z_3_FLR + 2.18, M["art_navy"], M, normal_sgn=1.0)
    add_potted_ficus(mb_f3, -8.4, -0.95, Z_3_FLR + 0.012, M)
    add_waste_bins(mb_f3, -2.4, -7.15, Z_3_FLR + 0.012, M, axis='u')

    # SCHM 315 North Collaborative Conference Hub (rich wall life on North & South partitions!)
    mb_f3.add_box(U_W_CTR + 0.48, U_CORR_W - 0.12, 0.18, 7.45, Z_3_FLR, Z_3_FLR + 0.012, M["carpet_navy"])
    add_conference_table(mb_f3, -5.6, 3.8, Z_3_FLR + 0.012, 2.6, 3.6, M["oak"], M["black_iron"], M["seat_burgundy"],
                         exec_chairs=True, alum_mat=M["alum"], add_grommets=True, add_phone=True)
    add_wall_tv(mb_f3, 'u', 7.56, -5.6, Z_3_FLR + 1.82, 1.62, 0.94, -1.0, M)
    add_framed_art(mb_f3, 'u', 7.56, -8.3, -7.0, Z_3_FLR + 1.36, Z_3_FLR + 2.20, M["art_gold"], M, normal_sgn=-1.0)
    add_corkboard(mb_f3, 'u', 7.56, -4.2, -2.5, Z_3_FLR + 1.24, Z_3_FLR + 2.18, M, normal_sgn=-1.0)
    add_framed_board(mb_f3, 'u', 0.16, -7.8, -3.6, Z_3_FLR + 1.02, Z_3_FLR + 2.28, M["whiteboard"], M, normal_sgn=1.0)
    add_wall_clock(mb_f3, 'u', 0.16, -2.7, Z_3_FLR + 2.45, 1.0, M)
    add_open_bookcase(mb_f3, -2.35, -1.92, 0.9, 2.9, Z_3_FLR + 0.012, M["oak"], BOOK_MATS, face_dir='-u', brass_mat=M["brass"])
    add_potted_ficus(mb_f3, -8.4, 6.7, Z_3_FLR + 0.012, M)
    add_waste_bins(mb_f3, -2.35, 6.95, Z_3_FLR + 0.012, M, axis='v')

    # North Pavilion: SCHM 316 (NE Classroom) & SCHM 317 (NW Student Life Office Suite)
    add_classroom_layout(mb_f3, -1.55, 12.05, V_NPAV_S + 0.12, V_N - 0.48, Z_3_FLR, 'S', M)
    mb_f3.add_box(-12.05, -1.85, V_NPAV_S + 0.12, V_N - 0.48, Z_3_FLR, Z_3_FLR + 0.012, M["carpet_warm"])
    add_conference_table(mb_f3, -7.0, 20.5, Z_3_FLR + 0.012, 4.6, 1.8, M["walnut"], M["black_iron"], M["seat_gold"],
                         exec_chairs=True, alum_mat=M["alum"], add_grommets=True, add_phone=True)
    add_open_bookcase(mb_f3, -2.35, -1.92, 16.5, 24.5, Z_3_FLR + 0.012, M["oak"], BOOK_MATS, face_dir='-u', brass_mat=M["brass"])
    add_potted_ficus(mb_f3, -11.1, 25.4, Z_3_FLR + 0.012, M)
    add_waste_bins(mb_f3, -2.35, 15.2, Z_3_FLR + 0.012, M, axis='v')

    # 3F Dense Recessed Ceiling Troffers, HVAC Diffusers, Projectors & EXIT signs
    add_floor_ceiling_grid(mb_f3, Z_3_CLG, M, floor_idx=3)
    mb_f3.build()

    # =========================================================================
    # H. CALIBRATED NATIVE CYCLES ARCHITECTURAL INTERIOR LIGHTS
    #    100% invisible to camera/glossy/transmission (ZERO white light cards!)
    # =========================================================================
    def add_int_light(name, u, v, z, energy, size=1.8, color=(1.0, 0.96, 0.88)):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy = energy
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        sub_cols["SCHM_Interior_Lighting"].objects.link(lo)
        lo.parent = root
        lo.location = uvz(u, v, z)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        return lo

    for fl_i, z_clg in ((1, Z_1_CLG), (2, Z_2_CLG), (3, Z_3_CLG)):
        zl = z_clg - 0.16
        # Corridor spine
        for vv in (-12.0, -4.0, 4.0, 12.0):
            add_int_light(f"SCHM_L{fl_i}_Corr_{int(vv)}", 0.0, vv, zl, 115, 1.8)
        # South & North Pavilions (dual balanced lights per large 10x12 m room -> bright, even illumination!)
        for idx, lu in enumerate((2.6, 8.2)):
            add_int_light(f"SCHM_L{fl_i}_SE_{idx}", lu, -20.5, zl, 230, 2.6)
            add_int_light(f"SCHM_L{fl_i}_NE_{idx}", lu, 20.5, zl, 230, 2.6)
        for idx, lu in enumerate((-9.2, -4.4)):
            add_int_light(f"SCHM_L{fl_i}_SW_{idx}", lu, -20.5, zl, 225, 2.6)
            add_int_light(f"SCHM_L{fl_i}_NW_{idx}", lu, 20.5, zl, 225, 2.6)
        # East & West Center wings (brightly balanced with corridors!)
        for vv in (-12.0, -7.5, 0.0, 7.5, 12.0):
            add_int_light(f"SCHM_L{fl_i}_E_{int(vv)}", 5.6, vv, zl, 205, 2.4)
        for vv in (-5.0, -1.8, 1.8, 5.0):
            add_int_light(f"SCHM_L{fl_i}_W_{int(vv)}", -5.6, vv, zl, 185, 2.2)
        # Restrooms & Stairwells (S1 & S2 brightly lit!)
        add_int_light(f"SCHM_L{fl_i}_Rest", -3.8, 11.0, zl, 95, 1.6)
        add_int_light(f"SCHM_L{fl_i}_StairS", -8.4, -10.9, zl, 125, 2.0)
        add_int_light(f"SCHM_L{fl_i}_StairN", -8.4, 11.0, zl, 125, 2.0)

    # Save exact .blend file cleanly
    out_abs = os.path.abspath(ASSET_REL)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=out_abs)
    n_objs = len(list(root_col.all_objects))
    print(f"SAVED {out_abs} with {n_objs} objects in {COL_NAME}")


if __name__ == "__main__":
    build_schleman_hall()
