"""
Second-Pass Architectural Builder — Campus Edge on Pierce (Rank 145)
134 Pierce Street, West Lafayette, IN 47906
Asset ID: massing_campus_edge_343e3d8 (Indiana GIS OBJECTID 407824 / OSM Way 886359911)
Contract:
  Scene      = Building_massing_campus_edge_343e3d8
  Collection = Asset_massing_campus_edge_343e3d8
  Root       = AssetRoot_massing_campus_edge_343e3d8 @ (0, 0, 0)
  World Space: Identity campus world space anchored at SW = (392.0808, -579.3571), +0.5828 deg CCW.
Architecture:
  11-story backwards-E high-rise student apartment community (2018, American Campus Communities):
  - 3-story podium (L1..L3, Z = 0.00..9.05 m) w/ recessed SW & SE corner porticos on monumental
    cylindrical charcoal columns beneath warm ochre-yellow soffits + 1.0 m cantilevered flashed brick beam
  - Two elevated L4 (Z = 10.05 m) West-facing amenity courtyards:
      * North Courtyard: turquoise swimming pool w/ transparent acrylic infinity-edge overlooking Pierce St.,
        yellow-tiled waterfall hot tub, 12 yellow sun loungers, fire-bowl bench, wood-slat TV wall
      * South Courtyard: cedar deck + concrete BBQ plaza, industrial steel-beam pergola w/ Edison lights,
        concrete linear fire pit, royal-blue sectionals, lime Adirondack chairs, BBQ bar & ping-pong table
  - 8-story continuous backwards-E upper tower (L4..L11, Z = 10.05..35.60 m, parapet 36.45 m):
    unbroken East spine + 3 West wings + diagonal North chamfer + projecting black steel-and-glass balconies
  - Complete 11-level walkable native-lit interiors (L1 Lobby + Fitness Center + Yoga/Sauna + Townhomes,
    L4 Academic Success Center/Clubhouse opening directly onto Pool Deck, L2..L11 furnished apartments,
    double-loaded corridors, twin elevator lobbies & twin 4-sided enclosed switchback stairwells).
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector

ASSET_ID = "massing_campus_edge_343e3d8"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = f"modular/buildings/{ASSET_ID}.blend"
TEX_DIR = f"audit/{ASSET_ID}/second_pass/textures"

# Exact local campus world frame from Indiana 2018 GIS OBJECTID 407824
SW_X, SW_Y = 392.0808, -579.3571
THETA = math.radians(0.5828)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

W_U = 40.08
V_NORTH_W = 92.01
V_NORTH_E = 75.07
NORTH_SLOPE = (V_NORTH_E - V_NORTH_W) / W_U  # -0.422655


def v_north(u):
    return V_NORTH_W + NORTH_SLOPE * u


def uvz(u, v, z):
    return (SW_X + u * COS_T - v * SIN_T, SW_Y + u * SIN_T + v * COS_T, z)


# Exact 11-story floor elevations calibrated to 2018 Indiana 3DEP LiDAR NDHM
# Podium L1..L3 + 1.0 m cantilevered brick beam -> L4 courtyard deck @ Z = 10.05 m (NDHM 9.85..10.30 m)
# Tower L4..L11 -> Roof membrane @ Z = 35.60 m, Parapet @ Z = 36.45 m (NDHM 35.90..36.27 m)
FLOOR_Z = [
    0.00,   # L1 (index 0)
    3.50,   # L2 (index 1)
    6.35,   # L3 (index 2)
    10.05,  # L4 Courtyard & Amenity Level (index 3)
    13.55,  # L5 (index 4)
    16.70,  # L6 (index 5)
    19.85,  # L7 (index 6)
    23.00,  # L8 (index 7)
    26.15,  # L9 (index 8)
    29.30,  # L10 (index 9)
    32.45,  # L11 (index 10)
]
Z_ROOF = 35.60
Z_PARAPET = 36.45
SLAB_T = 0.20

# Backwards-E wing boundaries in local (u, v)
U_SPINE = 22.00      # East spine u = 22.00 .. 40.08
V_SW_N = 17.60       # South wing v = 0.00 .. 17.60
V_MW_S = 31.60       # South courtyard v = 17.60 .. 31.60
V_MW_N = 47.40       # Middle wing v = 31.60 .. 47.40
V_NW_S = 64.60       # North courtyard v = 47.40 .. 64.60; North wing v = 64.60 .. v_north(u)


# ---------------------------------------------------------------------------
# MATERIALS (Procedural PBR + Packed TrueType RGBA + Thin-Sheet Non-TIR Glass)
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


def _add_noise_bump(m, scale=28.0, strength=0.14, tint2=None):
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = scale
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = strength
    bmp.inputs["Distance"].default_value = 0.012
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


def _mat_ironspot_brick(name):
    """Iconic Campus Edge flashed russet-red ironspot brick w/ dark charcoal accent bricks (sv_06_2019)."""
    m = _bsdf(name, (0.28, 0.095, 0.052), 0.86, 0.0, 0.24)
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
    brk.inputs["Scale"].default_value = 3.2
    brk.inputs["Mortar Size"].default_value = 0.015
    brk.inputs["Mortar Smooth"].default_value = 0.12
    brk.inputs["Brick Width"].default_value = 0.38
    brk.inputs["Row Height"].default_value = 0.14
    brk.inputs["Bias"].default_value = -0.22
    brk.inputs["Color1"].default_value = (0.145, 0.036, 0.016, 1.0)
    brk.inputs["Color2"].default_value = (0.018, 0.012, 0.010, 1.0)  # deep flashed ironspot charcoal bricks!
    brk.inputs["Mortar"].default_value = (0.055, 0.048, 0.042, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.38
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_corrugated_metal(name, base_rgb, vertical=False, freq=5.2):
    """Crisp architectural corrugated box-rib pewter/charcoal metal siding (horizontal on towers, vertical on podium)."""
    m = _bsdf(name, base_rgb, 0.40, 0.48, 0.58)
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
    mix.inputs["A"].default_value = (base_rgb[0] * 0.24, base_rgb[1] * 0.25, base_rgb[2] * 0.28, 1.0)
    mix.inputs["B"].default_value = (min(1.0, base_rgb[0] * 1.65), min(1.0, base_rgb[1] * 1.65), min(1.0, base_rgb[2] * 1.72), 1.0)
    nt.links.new(wav.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    rmap = nt.nodes.new("ShaderNodeMapRange")
    rmap.inputs["To Min"].default_value = 0.56
    rmap.inputs["To Max"].default_value = 0.28
    nt.links.new(wav.outputs["Fac"], rmap.inputs["Value"])
    nt.links.new(rmap.outputs["Result"], bsdf.inputs["Roughness"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.68
    bmp.inputs["Distance"].default_value = 0.032
    nt.links.new(wav.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_glass_thin(name, tint=(0.68, 0.78, 0.86), trans_w=0.82, rough=0.05, min_gloss=0.08):
    """Thin-sheet non-TIR glazing (Transparent + Glossy Fresnel mix — zero IOR refraction blackout!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*tint, 0.35)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (*tint, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.92, 0.96, 1.0, 1.0)
    gl.inputs["Roughness"].default_value = rough
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.16
    mx = nt.nodes.new("ShaderNodeMixShader")
    add_n = nt.nodes.new("ShaderNodeMath")
    add_n.operation = 'MULTIPLY_ADD'
    add_n.inputs[1].default_value = 1.0 - trans_w
    add_n.inputs[2].default_value = min_gloss
    nt.links.new(lw.outputs["Facing"], add_n.inputs[0])
    nt.links.new(add_n.outputs["Value"], mx.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    return m


def _mat_wood_plank(name, c1, c2, mortar, scale=2.2, rough=0.42):
    m = _bsdf(name, c1, rough, 0.0, 0.42)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.37
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Mortar Size"].default_value = 0.008
    brk.inputs["Mortar Smooth"].default_value = 0.25
    brk.inputs["Brick Width"].default_value = 1.40
    brk.inputs["Row Height"].default_value = 0.18
    brk.inputs["Color1"].default_value = (*c1, 1.0)
    brk.inputs["Color2"].default_value = (*c2, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.08
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_subway_tile(name, base=(0.86, 0.87, 0.88), mortar=(0.56, 0.58, 0.60)):
    m = _bsdf(name, base, 0.24, 0.0, 0.65)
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
    brk.inputs["Scale"].default_value = 4.2
    brk.inputs["Mortar Size"].default_value = 0.015
    brk.inputs["Brick Width"].default_value = 0.44
    brk.inputs["Row Height"].default_value = 0.18
    brk.inputs["Color1"].default_value = (*base, 1.0)
    brk.inputs["Color2"].default_value = (base[0] * 0.96, base[1] * 0.96, base[2] * 0.96, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.12
    bmp.inputs["Distance"].default_value = 0.005
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def _mat_checker_tile(name, c1=(0.82, 0.78, 0.71), c2=(0.66, 0.61, 0.54)):
    m = _bsdf(name, c1, 0.35, 0.0, 0.48)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 1.65
    chk.inputs["Color1"].default_value = (*c1, 1.0)
    chk.inputs["Color2"].default_value = (*c2, 1.0)
    nt.links.new(tc.outputs["Object"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])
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


def _mat_image(name, filename, rough=0.45, emit=0.0):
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
    # Exterior cladding & structure (rich AgX-calibrated photo-true dark pewter, deep russet ironspot brick & ochre gold!)
    MATS["brick"] = _mat_ironspot_brick("CE_Brick_Flashed")
    MATS["metal_horiz"] = _mat_corrugated_metal("CE_Metal_Horiz_Pewter", (0.062, 0.066, 0.074), vertical=False, freq=5.2)
    MATS["metal_vert"] = _mat_corrugated_metal("CE_Metal_Vert_Podium", (0.052, 0.056, 0.064), vertical=True, freq=4.6)
    MATS["spandrel"] = _bsdf("CE_Spandrel_Charcoal", (0.020, 0.022, 0.026), 0.40, 0.40, 0.55)
    MATS["soffit_gold"] = _bsdf("CE_Soffit_OchreGold", (0.50, 0.28, 0.040), 0.62, 0.0, 0.25)
    MATS["column_dark"] = _bsdf("CE_Column_CharcoalConcrete", (0.048, 0.052, 0.058), 0.72, 0.0, 0.22)
    _add_noise_bump(MATS["column_dark"], 24.0, 0.08, (0.035, 0.038, 0.044))
    MATS["frame_black"] = _bsdf("CE_Frame_BlackAlum", (0.018, 0.020, 0.024), 0.34, 0.72, 0.55)
    MATS["roof_tpo"] = _bsdf("CE_Roof_TPO_White", (0.60, 0.61, 0.62), 0.86, 0.0, 0.18)
    _add_noise_bump(MATS["roof_tpo"], 12.0, 0.06, (0.52, 0.53, 0.54))
    MATS["hvac_gray"] = _bsdf("CE_HVAC_Galvanized", (0.36, 0.38, 0.40), 0.48, 0.55, 0.45)
    MATS["concrete"] = _bsdf("CE_Concrete_Site", (0.38, 0.37, 0.35), 0.84, 0.0, 0.18)
    _add_noise_bump(MATS["concrete"], 22.0, 0.12, (0.30, 0.29, 0.27))
    MATS["sidewalk"] = _bsdf("CE_Sidewalk", (0.44, 0.43, 0.40), 0.88, 0.0, 0.15)
    MATS["mulch"] = _bsdf("CE_Mulch", (0.048, 0.028, 0.016), 0.94, 0.0, 0.06)
    MATS["foliage"] = _bsdf("CE_Shrub_Foliage", (0.022, 0.064, 0.018), 0.82, 0.0, 0.10)
    _add_noise_bump(MATS["foliage"], 42.0, 0.24, (0.012, 0.036, 0.010))
    MATS["bark"] = _bsdf("CE_Tree_Bark", (0.09, 0.062, 0.040), 0.90, 0.0, 0.08)
    _add_noise_bump(MATS["bark"], 36.0, 0.28, (0.055, 0.038, 0.024))
    MATS["foliage_olive"] = _bsdf("CE_Foliage_Olive", (0.068, 0.132, 0.042), 0.78, 0.0, 0.14)
    _add_noise_bump(MATS["foliage_olive"], 34.0, 0.20, (0.032, 0.072, 0.020))
    MATS["foliage_sage"] = _bsdf("CE_Foliage_Sage", (0.112, 0.185, 0.058), 0.76, 0.0, 0.14)
    _add_noise_bump(MATS["foliage_sage"], 38.0, 0.20, (0.064, 0.118, 0.034))

    # Glazing (thin-sheet non-TIR!)
    MATS["glass_ext"] = _mat_glass_thin("CE_Glass_Ext", (0.66, 0.76, 0.84), trans_w=0.80, rough=0.04)
    MATS["glass_clear"] = _mat_glass_thin("CE_Glass_Clear", (0.84, 0.90, 0.94), trans_w=0.88, rough=0.03)
    MATS["glass_pool"] = _mat_glass_thin("CE_Glass_PoolEdge", (0.14, 0.56, 0.84), trans_w=0.96, rough=0.02, min_gloss=0.025)

    # Courtyards (Pool + Social Deck)
    MATS["pool_water"] = _bsdf("CE_Pool_Water", (0.04, 0.50, 0.76), 0.06, 0.0, 0.88)
    _add_noise_bump(MATS["pool_water"], 18.0, 0.05, (0.09, 0.62, 0.86))
    MATS["pool_water_glow"] = _bsdf("CE_Pool_Water_AcrylicGlow", (0.004, 0.14, 0.40), 0.14, 0.0, 0.14)
    _add_noise_bump(MATS["pool_water_glow"], 8.5, 0.10, (0.012, 0.30, 0.64))
    _pwg = MATS["pool_water_glow"].node_tree.nodes.get("Principled BSDF")
    _pwg.inputs["Emission Color"].default_value = (0.008, 0.24, 0.58, 1.0)
    _pwg.inputs["Emission Strength"].default_value = 0.18
    MATS["pool_tile_aqua"] = _mat_subway_tile("CE_Pool_AquaTile", (0.14, 0.62, 0.84), (0.08, 0.40, 0.58))
    MATS["pool_tile_yellow"] = _mat_subway_tile("CE_HotTub_YellowTile", (0.86, 0.72, 0.06), (0.65, 0.54, 0.05))
    MATS["pool_coping"] = _bsdf("CE_Pool_CopingDark", (0.09, 0.10, 0.12), 0.55, 0.0, 0.35)
    MATS["lounger_yellow"] = _bsdf("CE_Lounger_Yellow", (0.92, 0.74, 0.04), 0.45, 0.0, 0.35)
    MATS["cedar_deck"] = _mat_wood_plank("CE_Cedar_Deck", (0.34, 0.21, 0.11), (0.25, 0.15, 0.075), (0.06, 0.04, 0.02), scale=1.8, rough=0.68)
    MATS["outdoor_blue"] = _bsdf("CE_Outdoor_RoyalBlue", (0.04, 0.14, 0.58), 0.78, 0.0, 0.15)
    MATS["outdoor_lime"] = _bsdf("CE_Outdoor_LimeGreen", (0.28, 0.52, 0.07), 0.52, 0.0, 0.28)
    MATS["outdoor_orange"] = _bsdf("CE_Outdoor_Orange", (0.82, 0.34, 0.04), 0.44, 0.10, 0.40)
    MATS["outdoor_teal"] = _bsdf("CE_Outdoor_Teal", (0.08, 0.42, 0.46), 0.50, 0.05, 0.32)
    MATS["pingpong_top"] = _bsdf("CE_PingPong_BlueTop", (0.14, 0.24, 0.46), 0.32, 0.0, 0.48)
    MATS["fire_ember"] = _mat_emit("CE_Fire_Ember", (1.0, 0.42, 0.08), strength=7.5)

    # Interior architectural finishes
    MATS["drywall"] = _bsdf("CE_Drywall_OffWhite", (0.78, 0.77, 0.74), 0.84, 0.0, 0.15)
    MATS["drywall_gray"] = _bsdf("CE_Drywall_CoolGray", (0.56, 0.59, 0.61), 0.82, 0.0, 0.16)
    MATS["ceiling"] = _bsdf("CE_Ceiling_White", (0.82, 0.82, 0.80), 0.88, 0.0, 0.12)
    MATS["ceil_teal"] = _bsdf("CE_Clubhouse_TealCeil", (0.08, 0.16, 0.20), 0.65, 0.0, 0.22)
    MATS["flr_oak"] = _mat_wood_plank("CE_Floor_LightOak", (0.48, 0.35, 0.22), (0.38, 0.27, 0.16), (0.20, 0.14, 0.08), scale=2.4, rough=0.38)
    MATS["flr_checker"] = _mat_checker_tile("CE_Floor_ClubChecker")
    MATS["flr_gym"] = _bsdf("CE_Floor_GymRubber", (0.38, 0.36, 0.32), 0.86, 0.0, 0.14)
    _add_noise_bump(MATS["flr_gym"], 64.0, 0.14, (0.28, 0.26, 0.23))
    MATS["carpet_corr"] = _bsdf("CE_Carpet_Corridor", (0.18, 0.20, 0.24), 0.92, 0.0, 0.08)
    _add_noise_bump(MATS["carpet_corr"], 55.0, 0.10, (0.13, 0.15, 0.18))
    MATS["tile_bath"] = _bsdf("CE_Tile_BathGray", (0.36, 0.37, 0.38), 0.36, 0.0, 0.45)
    MATS["subway_tile"] = _mat_subway_tile("CE_Subway_White")
    MATS["wood_walnut"] = _bsdf("CE_Wood_Walnut", (0.17, 0.095, 0.048), 0.42, 0.0, 0.38)
    MATS["wood_oak"] = _bsdf("CE_Wood_LightOak", (0.56, 0.44, 0.30), 0.44, 0.0, 0.35)
    MATS["cab_white"] = _bsdf("CE_Cabinet_GlossWhite", (0.86, 0.86, 0.85), 0.22, 0.0, 0.58)
    MATS["quartz"] = _bsdf("CE_Quartz_White", (0.84, 0.83, 0.80), 0.18, 0.0, 0.62)
    MATS["stainless"] = _bsdf("CE_Stainless", (0.64, 0.66, 0.68), 0.26, 0.88, 0.65)
    MATS["chrome"] = _bsdf("CE_Chrome", (0.80, 0.82, 0.85), 0.12, 0.96, 0.80)
    MATS["brass"] = _bsdf("CE_Brass", (0.74, 0.56, 0.20), 0.26, 0.88, 0.65)
    MATS["mirror"] = _bsdf("CE_Mirror", (0.88, 0.90, 0.92), 0.02, 0.98, 0.95)
    MATS["porcelain"] = _bsdf("CE_Porcelain", (0.90, 0.90, 0.89), 0.14, 0.0, 0.65)
    MATS["door_dark"] = _bsdf("CE_Door_Espresso", (0.065, 0.055, 0.052), 0.42, 0.0, 0.36)

    # Furniture fabrics
    MATS["sofa_charcoal"] = _bsdf("CE_Sofa_CharcoalLeather", (0.14, 0.14, 0.15), 0.48, 0.0, 0.35)
    MATS["sofa_brown"] = _bsdf("CE_Sofa_VelvetBrown", (0.18, 0.10, 0.06), 0.78, 0.0, 0.14)
    MATS["sofa_cognac"] = _bsdf("CE_Chair_Cognac", (0.34, 0.16, 0.08), 0.52, 0.0, 0.32)
    MATS["pillow_teal"] = _bsdf("CE_Pillow_Teal", (0.10, 0.34, 0.36), 0.82, 0.0, 0.12)
    MATS["bed_red"] = _bsdf("CE_Bed_SwissRed", (0.58, 0.08, 0.07), 0.84, 0.0, 0.10)
    MATS["bed_teal"] = _bsdf("CE_Bed_TealWhite", (0.10, 0.44, 0.46), 0.84, 0.0, 0.10)
    MATS["bed_navy"] = _bsdf("CE_Bed_Navy", (0.08, 0.14, 0.28), 0.84, 0.0, 0.10)
    MATS["bed_throw"] = _bsdf("CE_Bed_Throw", (0.76, 0.70, 0.60), 0.88, 0.0, 0.08)
    MATS["pillow_white"] = _bsdf("CE_Pillow_White", (0.88, 0.88, 0.86), 0.85, 0.0, 0.10)
    MATS["gym_pad"] = _bsdf("CE_Gym_SlatePad", (0.14, 0.18, 0.24), 0.55, 0.0, 0.28)
    MATS["gym_screen"] = _mat_emit("CE_Gym_Screen", (0.12, 0.48, 0.78), strength=1.5)
    MATS["sauna_cedar"] = _bsdf("CE_Sauna_Cedar", (0.48, 0.30, 0.15), 0.62, 0.0, 0.22)
    MATS["pot_ceramic"] = _bsdf("CE_Pot_Ceramic", (0.76, 0.74, 0.70), 0.42, 0.0, 0.40)
    MATS["lamp_shade"] = _mat_emit("CE_Lamp_ShadeWarm", (0.98, 0.88, 0.70), strength=1.8)
    MATS["net_mesh"] = _bsdf("CE_PingPong_Net", (0.18, 0.20, 0.24), 0.72, 0.0, 0.18)

    # Luminaires
    MATS["led_white"] = _mat_emit("CE_LED_White", (1.0, 0.96, 0.88), strength=5.5)
    MATS["led_gold"] = _mat_emit("CE_LED_GymGold", (1.0, 0.84, 0.26), strength=6.0)
    MATS["led_warm"] = _mat_emit("CE_LED_EdisonWarm", (1.0, 0.82, 0.48), strength=7.0)

    # Packed TrueType RGBA textures
    MATS["tex_sign"] = _mat_image("CE_Tex_SignFascia", "tex_ce_sign_fascia.png", rough=0.35, emit=0.35)
    MATS["tex_badge"] = _mat_image("CE_Tex_BadgeSE", "tex_ce_badge_se.png", rough=0.35, emit=0.15)
    MATS["tex_lobby"] = _mat_image("CE_Tex_LobbyBrand", "tex_ce_lobby_brand.png", rough=0.32, emit=0.25)
    MATS["tex_pool_rules"] = _mat_image("CE_Tex_PoolRules", "tex_ce_pool_rules.png", rough=0.45)
    MATS["tex_wb"] = _mat_image("CE_Tex_Whiteboard", "tex_ce_whiteboard.png", rough=0.25)
    MATS["tex_tv"] = _mat_image("CE_Tex_TV_Sports", "tex_ce_tv_sports.png", rough=0.18, emit=1.6)
    MATS["tex_art_geo"] = _mat_image("CE_Tex_ArtGeo", "tex_ce_art_geo.png", rough=0.45)
    MATS["tex_art_purdue"] = _mat_image("CE_Tex_ArtPurdue", "tex_ce_art_purdue.png", rough=0.45)
    MATS["tex_rug"] = _mat_image("CE_Tex_RugGeo", "tex_ce_rug_geo.png", rough=0.92)
    MATS["tex_exit"] = _mat_image("CE_Tex_ExitSign", "tex_ce_exit_sign.png", rough=0.22, emit=2.8)


# ---------------------------------------------------------------------------
# FAST BMESH ACCUMULATOR (Grouped by object + material -> compact high-FPS scene!)
# ---------------------------------------------------------------------------
class MeshGroup:
    def __init__(self):
        self.bms = {}  # (obj_name, mat_key) -> bmesh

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

    def prism_z(self, obj, mat, uv_ring, z0, z1):
        """Extrude a CCW 2D (u,v) polygon vertically from z0 to z1."""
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

    def sphere_bush(self, obj, mat, uc, vc, z0, rx, ry, rz, subdiv=3):
        """Strictly convex organic smooth-shaded shrub/tree canopy (0 self-SAT!)."""
        bm = self._get(obj, mat)
        ret = bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
        vset = set(ret["verts"])
        for v in ret["verts"]:
            x, y, z = v.co.x, v.co.y, v.co.z
            tz = 0.5 * (z + 1.0)
            zz = z0 + rz * (tz ** 0.78)
            wx, wy, wz = uvz(uc + x * rx, vc + y * ry, zz)
            v.co = Vector((wx, wy, wz))
        for f in bm.faces:
            if all(v in vset for v in f.verts):
                f.smooth = True

    def tapered_limb(self, obj, mat, p0, p1, r0, r1, segs=7):
        """3D tapered cylindrical limb/strut from local (u,v,z) p0 to p1 (zero self-SAT!)."""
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

    def oval_cyl(self, obj, mat, uc, vc, z0, z1, ru, rv, segs=16, ru_top=None, rv_top=None, ang_deg=0.0):
        """Smooth vertical elliptical cylinder/frustum for sculpted toilet bowls, pedestals, round ottomans & pots."""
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

    def cushion_box(self, obj, mat, u0, u1, v0, v1, z0, z1, bevel=0.042):
        """Plush multi-step smooth-rounded cushion/pillow/sofa/mattress box (zero flat origami facets, zero SAT!)."""
        du, dv, dz = u1 - u0, v1 - v0, z1 - z0
        if du < 0.02 or dv < 0.02 or dz < 0.02:
            return
        b = min(bevel, du * 0.26, dv * 0.26, dz * 0.34)
        bm = self._get(obj, mat)
        # 6-layer quarter-ellipse rounded vertical profile (2 smooth bevel steps bottom & top + plump top!)
        layers = [
            (z0,            b),
            (z0 + 0.38 * b, 0.35 * b),
            (z0 + b,        0.0),
            (z1 - b,        0.0),
            (z1 - 0.38 * b, 0.35 * b),
            (z1,            b),
        ]
        rings = []
        for zz, ins in layers:
            a0, a1 = u0 + ins, u1 - ins
            b0, b1 = v0 + ins, v1 - ins
            c = min(b * 0.95, (a1 - a0) * 0.28, (b1 - b0) * 0.28)
            # 12-vertex smooth rounded rectangle per layer (3 points per quarter-arc corner)
            k1 = 0.293 * c
            pts = [
                (a0 + c,  b0),      (a1 - c,  b0),
                (a1 - k1, b0 + k1), (a1,      b0 + c),
                (a1,      b1 - c),  (a1 - k1, b1 - k1),
                (a1 - c,  b1),      (a0 + c,  b1),
                (a0 + k1, b1 - k1), (a0,      b1 - c),
                (a0,      b0 + c),  (a0 + k1, b0 + k1),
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

    def rug_pad(self, obj, mat, u0, u1, v0, v1, z0, z1):
        """Grounded 3D area rug w/ UV-mapped top face & clean bevel-free side edges (zero floating shadow gap!)."""
        bm = self._get(obj, mat)
        uv_layer = bm.loops.layers.uv.verify()
        pts = [
            uvz(u0, v0, z0), uvz(u1, v0, z0), uvz(u1, v1, z0), uvz(u0, v1, z0),
            uvz(u0, v0, z1), uvz(u1, v0, z1), uvz(u1, v1, z1), uvz(u0, v1, z1),
        ]
        vs = [bm.verts.new(p) for p in pts]
        ft = bm.faces.new([vs[4], vs[5], vs[6], vs[7]])
        for loop, uv in zip(ft.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
            loop[uv_layer].uv = uv
        for fidx in ((0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            sf = bm.faces.new([vs[i] for i in fidx])
            for loop in sf.loops:
                loop[uv_layer].uv = (0.02, 0.02)

    def leaf_spray(self, obj, mat, uc, vc, zc, rx, ry, rz, yaw_deg=0.0, pitch_deg=14.0):
        """Smooth-shaded subdivided organic ruffled foliage cluster (subdiv=2, scalloped leaf contour, zero low-poly facets!)."""
        bm = self._get(obj, mat)
        ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        vset = set(ret["verts"])
        yaw = math.radians(yaw_deg)
        pit = math.radians(pitch_deg)
        cy, sy = math.cos(yaw), math.sin(yaw)
        cp, sp = math.cos(pit), math.sin(pit)
        for v in ret["verts"]:
            x0, y0, z0 = v.co.x, v.co.y, v.co.z
            ang = math.atan2(y0, x0)
            # Gentle multi-lobe organic leaf-tuft undulation (never a rigid sphere, never sharp crystal!)
            lobe = 1.0 + 0.16 * math.sin(3.0 * ang + yaw) * (1.0 - 0.5 * abs(z0)) + 0.10 * math.cos(5.0 * ang - 2.0 * z0)
            lx = x0 * rx * lobe
            ly = y0 * ry * lobe
            lz = z0 * rz * (0.85 if z0 < 0 else 1.08)
            y1 = ly * cp - lz * sp
            z1 = ly * sp + lz * cp
            u = uc + lx * cy - y1 * sy
            vv = vc + lx * sy + y1 * cy
            v.co = Vector(uvz(u, vv, zc + z1))
        for f in bm.faces:
            if all(v in vset for v in f.verts):
                f.smooth = True

    def organic_tree(self, obj, tu, tv, z0, seed=0):
        """Architectural multi-branch deciduous street tree w/ forked limbs & lush organic layered crown (zero lollipops!)."""
        ang0 = seed * 1.37
        lean_u = 0.05 * math.cos(ang0)
        lean_v = 0.05 * math.sin(ang0)
        p_base = (tu, tv, z0)
        p_fork = (tu + lean_u, tv + lean_v, z0 + 1.95)
        self.tapered_limb(obj, "bark", p_base, p_fork, 0.105, 0.064, segs=8)

        f_mats = ["foliage", "foliage_olive", "foliage_sage"]
        tips = []
        for bi in range(5):
            ba = ang0 + bi * (2.0 * math.pi / 5.0) + 0.18 * math.sin(seed + bi * 2.1)
            reach = 0.72 + 0.24 * ((bi + seed) % 3) * 0.5
            h_top = z0 + 2.85 + 0.42 * ((bi * 2 + seed) % 3) * 0.5
            p_mid = (p_fork[0] + reach * math.cos(ba), p_fork[1] + reach * math.sin(ba), h_top)
            p_st = (p_fork[0] + 0.04 * math.cos(ba), p_fork[1] + 0.04 * math.sin(ba), p_fork[2] - 0.08 + 0.04 * bi)
            self.tapered_limb(obj, "bark", p_st, p_mid, 0.040, 0.020, segs=6)
            tips.append((p_mid, ba, bi))
            for ti, sgn in enumerate((-1.0, 1.0)):
                ta = ba + sgn * 0.52
                treach = 0.44 + 0.16 * ((bi + ti + seed) % 2)
                p_tip = (p_mid[0] + treach * math.cos(ta), p_mid[1] + treach * math.sin(ta),
                         p_mid[2] + 0.52 + 0.28 * ti)
                self.tapered_limb(obj, "bark", p_mid, p_tip, 0.018, 0.009, segs=5)
                tips.append((p_tip, ta, bi * 2 + ti + 5))

        p_top = (p_fork[0] - 0.06 * lean_u, p_fork[1] + 0.06 * lean_v, z0 + 4.15)
        self.tapered_limb(obj, "bark", (p_fork[0], p_fork[1], p_fork[2] + 0.05), p_top, 0.036, 0.014, segs=6)
        tips.append((p_top, ang0, 17))
        tips.append(((p_fork[0] + 0.18, p_fork[1] - 0.12, z0 + 3.65), ang0 + 1.2, 18))
        tips.append(((p_fork[0] - 0.18, p_fork[1] + 0.16, z0 + 3.55), ang0 + 3.4, 19))

        # 54 lush, compact, smooth-shaded organic leaf tufts building a natural upright deciduous street-tree crown!
        for idx, (pt, ba, tag) in enumerate(tips):
            for ki in range(3):
                off_a = ba + ki * 2.094 + 0.7 * seed
                rad = 0.14 + 0.16 * (ki % 2)
                su = pt[0] + rad * math.cos(off_a)
                sv = pt[1] + rad * math.sin(off_a)
                sz = pt[2] + 0.22 * (ki - 1) + 0.10 * math.sin(idx * 1.9 + seed)
                rx = 0.28 + 0.10 * ((idx + ki + seed) % 3) * 0.5
                ry = 0.25 + 0.09 * ((idx * 2 + ki) % 3) * 0.5
                rz = 0.24 + 0.10 * ((idx + seed) % 3) * 0.5
                fmat = f_mats[(idx + ki + seed) % 3]
                self.leaf_spray(obj, fmat, su, sv, sz, rx, ry, rz,
                                yaw_deg=(off_a * 57.3) % 360.0,
                                pitch_deg=18.0 + 18.0 * ((idx + ki) % 3 - 1))

    def leafy_shrub(self, obj, su, sv, z0, scale=1.0, seed=0):
        """Natural multi-frond planter boxwood & ornamental grass clump (smooth organic foliage, zero SAT!)."""
        f_mats = ["foliage", "foliage_olive", "foliage_sage"]
        for k in range(5):
            a = seed * 1.1 + k * 1.2566
            r_off = 0.11 * scale * (0.65 + 0.35 * (k % 2))
            du = r_off * math.cos(a)
            dv = r_off * math.sin(a)
            dz = (0.14 + 0.024 * k + 0.07 * ((k + seed) % 3) * 0.5) * scale
            rx = (0.21 + 0.06 * (k % 2)) * scale
            ry = (0.16 + 0.05 * ((k + 1) % 2)) * scale
            rz = (0.15 + 0.05 * ((k + seed) % 3) * 0.5) * scale
            self.leaf_spray(obj, f_mats[(k + seed) % 3], su + du, sv + dv, z0 + dz,
                            rx, ry, rz, yaw_deg=(a * 57.3) % 360.0, pitch_deg=18.0 + 11.0 * (k % 3))

    def quad_3d(self, obj, mat, pts8):
        """Arbitrary 8-corner hexahedron in local (u,v,z) coords (bot 0..3 CCW, top 4..7 CCW)."""
        bm = self._get(obj, mat)
        vs = [bm.verts.new(uvz(*p)) for p in pts8]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            bm.faces.new([vs[i] for i in f])

    def quad_uv(self, obj, mat, p0, p1, p2, p3):
        """Single UV-mapped textured quad (p0=BL, p1=BR, p2=TR, p3=TL)."""
        bm = self._get(obj, mat)
        uv_layer = bm.loops.layers.uv.verify()
        vs = [bm.verts.new(uvz(*p)) for p in (p0, p1, p2, p3)]
        f = bm.faces.new(vs)
        for loop, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
            loop[uv_layer].uv = uv

    def build_objects(self, col, root):
        # Merge materials into per-object meshes (drastically fewer objects, fast Cycles BVH!)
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
                vmap = {}
                for v in src_bm.verts:
                    vmap[v] = merged.verts.new(v.co)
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
            bmesh.ops.recalc_face_normals(merged, faces=merged.faces)
            merged.to_mesh(me)
            merged.free()
            ob = bpy.data.objects.new(obj_name, me)
            ob.parent = root
            col.objects.link(ob)
            created += 1
        return created


# ---------------------------------------------------------------------------
# ZERO-SAT PUNCHED WALL + WINDOW GRID SYSTEM (Axis-Aligned & Diagonal)
# ---------------------------------------------------------------------------
def build_punched_wall(mg, obj_ext, obj_int, obj_win, p_start, p_end, thick_ext, thick_int,
                       z_min, z_max, default_mat, openings, mat_zones=None, spandrel_cols=None,
                       int_trim_s=0.38, int_trim_e=0.38):
    """
    Build a watertight, strictly zero-SAT exterior wall from p_start=(u0,v0) to p_end=(u1,v1)
    with inward normal rotated +90 deg CCW from (p_start -> p_end).
    - Outer cladding occupies depth d in [0.0, thick_ext]
    - Inner drywall liner occupies depth d in [thick_ext + 0.014, thick_ext + 0.014 + thick_int]
      and trims [int_trim_s, L - int_trim_e] at ends so perpendicular corners NEVER SAT!
    """
    du = p_end[0] - p_start[0]
    dv = p_end[1] - p_start[1]
    L = math.hypot(du, dv)
    if L < 0.05:
        return
    tx, ty = du / L, dv / L      # tangent along wall
    nx, ny = -ty, tx             # inward normal (+90 deg CCW)

    def wall_box(obj, mat, s0, s1, d0, d1, z0, z1):
        if s1 - s0 < 0.005 or d1 - d0 < 0.004 or z1 - z0 < 0.005:
            return
        u00 = p_start[0] + tx * s0 + nx * d0
        v00 = p_start[1] + ty * s0 + ny * d0
        u10 = p_start[0] + tx * s1 + nx * d0
        v10 = p_start[1] + ty * s1 + ny * d0
        u11 = p_start[0] + tx * s1 + nx * d1
        v11 = p_start[1] + ty * s1 + ny * d1
        u01 = p_start[0] + tx * s0 + nx * d1
        v01 = p_start[1] + ty * s0 + ny * d1
        pts8 = [
            (u00, v00, z0), (u10, v10, z0), (u11, v11, z0), (u01, v01, z0),
            (u00, v00, z1), (u10, v10, z1), (u11, v11, z1), (u01, v01, z1),
        ]
        mg.quad_3d(obj, mat, pts8)

    # Collect grid cuts along s and z from openings, mat_zones & spandrel_cols
    s_cuts = {0.0, L}
    z_cuts = {z_min, z_max}
    for s0, s1, z0, z1, _ in openings:
        s_cuts.add(max(0.0, min(L, s0)))
        s_cuts.add(max(0.0, min(L, s1)))
        z_cuts.add(max(z_min, min(z_max, z0)))
        z_cuts.add(max(z_min, min(z_max, z1)))
    for s0, s1, z0, z1, _ in (mat_zones or []):
        s_cuts.add(max(0.0, min(L, s0)))
        s_cuts.add(max(0.0, min(L, s1)))
        z_cuts.add(max(z_min, min(z_max, z0)))
        z_cuts.add(max(z_min, min(z_max, z1)))
    for s0, s1, z0, z1 in (spandrel_cols or []):
        s_cuts.add(max(0.0, min(L, s0)))
        s_cuts.add(max(0.0, min(L, s1)))
        z_cuts.add(max(z_min, min(z_max, z0)))
        z_cuts.add(max(z_min, min(z_max, z1)))

    def clean_cuts(vals):
        sv = sorted(vals)
        out = [sv[0]]
        for x in sv[1:]:
            if x - out[-1] > 0.008:
                out.append(x)
        return out

    ss = clean_cuts(s_cuts)
    zs = clean_cuts(z_cuts)

    d_in0 = thick_ext + 0.014
    d_in1 = d_in0 + thick_int

    for i in range(len(ss) - 1):
        sa, sb = ss[i], ss[i + 1]
        sm = 0.5 * (sa + sb)
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            zm = 0.5 * (za + zb)
            is_open = False
            for o in openings:
                if o[0] - 0.004 <= sm <= o[1] + 0.004 and o[2] - 0.004 <= zm <= o[3] + 0.004:
                    is_open = True
                    break
            if is_open:
                continue
            emat = default_mat
            for mz in (mat_zones or []):
                if mz[0] - 0.004 <= sm <= mz[1] + 0.004 and mz[2] - 0.004 <= zm <= mz[3] + 0.004:
                    emat = mz[4]
            for sc in (spandrel_cols or []):
                if sc[0] - 0.004 <= sm <= sc[1] + 0.004 and sc[2] - 0.004 <= zm <= sc[3] + 0.004:
                    emat = "spandrel"
            wall_box(obj_ext, emat, sa, sb, 0.0, thick_ext, za, zb)
            if thick_int > 0.005 and za < Z_ROOF - 0.24:
                isa = max(sa, int_trim_s)
                isb = min(sb, L - int_trim_e)
                izb = min(zb, Z_ROOF - 0.23)
                if isb - isa > 0.01 and izb - za > 0.01:
                    wall_box(obj_int, "drywall", isa, isb, d_in0, d_in1, za, izb)

    # Populate punched openings with crisp recessed black aluminum frames, mullions & thin-sheet glass
    # (All bars inset 8 mm from punched wall edges & glass inset 8 mm from frames -> ZERO SAT & ZERO blocked glazing!)
    ft = 0.048
    df0, df1 = 0.065, 0.220
    dg0, dg1 = 0.136, 0.148
    for s0, s1, z0, z1, style in openings:
        a0, a1 = s0 + 0.008, s1 - 0.008
        b0, b1 = z0 + 0.008, z1 - 0.008
        if a1 - a0 < 0.20 or b1 - b0 < 0.25:
            continue
        wall_box(obj_win, "frame_black", a0, a1, df0, df1, b0, b0 + ft)
        wall_box(obj_win, "frame_black", a0, a1, df0, df1, b1 - ft, b1)
        wall_box(obj_win, "frame_black", a0, a0 + ft, df0, df1, b0 + ft + 0.008, b1 - ft - 0.008)
        wall_box(obj_win, "frame_black", a1 - ft, a1, df0, df1, b0 + ft + 0.008, b1 - ft - 0.008)
        ia0, ia1 = a0 + ft + 0.008, a1 - ft - 0.008
        ib0, ib1 = b0 + ft + 0.008, b1 - ft - 0.008
        w_in, h_in = ia1 - ia0, ib1 - ib0
        if style == "tall" and w_in > 1.35:
            smid = 0.5 * (ia0 + ia1)
            ztr = ib0 + 0.68 * h_in
            wall_box(obj_win, "frame_black", smid - 0.022, smid + 0.022, df0 + 0.01, df1 - 0.01, ib0, ib1)
            wall_box(obj_win, "frame_black", ia0, smid - 0.030, df0 + 0.01, df1 - 0.01, ztr - 0.018, ztr + 0.018)
            wall_box(obj_win, "frame_black", smid + 0.030, ia1, df0 + 0.01, df1 - 0.01, ztr - 0.018, ztr + 0.018)
            for xa, xb in [(ia0, smid - 0.030), (smid + 0.030, ia1)]:
                wall_box(obj_win, "glass_ext", xa + 0.008, xb - 0.008, dg0, dg1, ib0 + 0.008, ztr - 0.026)
                wall_box(obj_win, "glass_ext", xa + 0.008, xb - 0.008, dg0, dg1, ztr + 0.026, ib1 - 0.008)
        elif style == "door" and w_in > 1.10:
            smid = 0.5 * (ia0 + ia1)
            ztr = ib0 + 0.78 * h_in
            wall_box(obj_win, "frame_black", smid - 0.024, smid + 0.024, df0 + 0.01, df1 - 0.01, ib0, ib1)
            wall_box(obj_win, "frame_black", ia0, smid - 0.032, df0 + 0.01, df1 - 0.01, ztr - 0.018, ztr + 0.018)
            wall_box(obj_win, "frame_black", smid + 0.032, ia1, df0 + 0.01, df1 - 0.01, ztr - 0.018, ztr + 0.018)
            for xa, xb in [(ia0, smid - 0.032), (smid + 0.032, ia1)]:
                wall_box(obj_win, "glass_ext", xa + 0.008, xb - 0.008, dg0, dg1, ib0 + 0.008, ztr - 0.026)
                wall_box(obj_win, "glass_ext", xa + 0.008, xb - 0.008, dg0, dg1, ztr + 0.026, ib1 - 0.008)
        elif w_in > 1.45:
            smid = 0.5 * (ia0 + ia1)
            ztr = ib0 + 0.66 * h_in
            wall_box(obj_win, "frame_black", smid - 0.020, smid + 0.020, df0 + 0.01, df1 - 0.01, ib0, ib1)
            wall_box(obj_win, "frame_black", ia0, smid - 0.028, df0 + 0.01, df1 - 0.01, ztr - 0.016, ztr + 0.016)
            wall_box(obj_win, "frame_black", smid + 0.028, ia1, df0 + 0.01, df1 - 0.01, ztr - 0.016, ztr + 0.016)
            for xa, xb in [(ia0, smid - 0.028), (smid + 0.028, ia1)]:
                wall_box(obj_win, "glass_ext", xa + 0.008, xb - 0.008, dg0, dg1, ib0 + 0.008, ztr - 0.024)
                wall_box(obj_win, "glass_ext", xa + 0.008, xb - 0.008, dg0, dg1, ztr + 0.024, ib1 - 0.008)
        else:
            ztr = ib0 + 0.64 * h_in
            wall_box(obj_win, "frame_black", ia0, ia1, df0 + 0.01, df1 - 0.01, ztr - 0.016, ztr + 0.016)
            wall_box(obj_win, "glass_ext", ia0 + 0.008, ia1 - 0.008, dg0, dg1, ib0 + 0.008, ztr - 0.024)
            wall_box(obj_win, "glass_ext", ia0 + 0.008, ia1 - 0.008, dg0, dg1, ztr + 0.024, ib1 - 0.008)


def add_balcony(mg, obj, p_start, p_end, s0, s1, z_flr, depth=1.35):
    """Projecting black-steel balcony deck + clear glass balustrade strictly 8 mm proud outside exterior wall (0 SAT!)."""
    du = p_end[0] - p_start[0]
    dv = p_end[1] - p_start[1]
    L = math.hypot(du, dv)
    tx, ty = du / L, dv / L
    # Outward normal = (ty, -tx)
    ox, oy = ty, -tx

    def b_box(mat, a0, a1, out0, out1, z0, z1):
        u00 = p_start[0] + tx * a0 + ox * out0
        v00 = p_start[1] + ty * a0 + oy * out0
        u10 = p_start[0] + tx * a1 + ox * out0
        v10 = p_start[1] + ty * a1 + oy * out0
        u11 = p_start[0] + tx * a1 + ox * out1
        v11 = p_start[1] + ty * a1 + oy * out1
        u01 = p_start[0] + tx * a0 + ox * out1
        v01 = p_start[1] + ty * a0 + oy * out1
        mg.quad_3d(obj, mat, [
            (u00, v00, z0), (u10, v10, z0), (u11, v11, z0), (u01, v01, z0),
            (u00, v00, z1), (u10, v10, z1), (u11, v11, z1), (u01, v01, z1),
        ])

    # Steel fascia slab (starts 8 mm outside exterior wall!)
    b_box("frame_black", s0, s1, 0.008, depth, z_flr - 0.24, z_flr + 0.02)
    # Top black steel rail + corner/end posts
    b_box("frame_black", s0, s1, depth - 0.045, depth, z_flr + 1.04, z_flr + 1.09)
    b_box("frame_black", s0, s0 + 0.045, 0.012, depth - 0.05, z_flr + 1.04, z_flr + 1.09)
    b_box("frame_black", s1 - 0.045, s1, 0.012, depth - 0.05, z_flr + 1.04, z_flr + 1.09)
    for sp in (s0 + 0.02, 0.5 * (s0 + s1), s1 - 0.02):
        b_box("frame_black", sp - 0.02, sp + 0.02, depth - 0.045, depth, z_flr + 0.025, z_flr + 1.035)
    # Clear thin-sheet glass balustrade panels (front + sides)
    sm = 0.5 * (s0 + s1)
    b_box("glass_clear", s0 + 0.048, sm - 0.026, depth - 0.028, depth - 0.016, z_flr + 0.04, z_flr + 1.03)
    b_box("glass_clear", sm + 0.026, s1 - 0.048, depth - 0.028, depth - 0.016, z_flr + 0.04, z_flr + 1.03)
    b_box("glass_clear", s0 + 0.016, s0 + 0.028, 0.03, depth - 0.052, z_flr + 0.04, z_flr + 1.03)
    b_box("glass_clear", s1 - 0.028, s1 - 0.016, 0.03, depth - 0.052, z_flr + 0.04, z_flr + 1.03)


# ---------------------------------------------------------------------------
# PART 1: COMPLETE 11-STORY EXTERIOR SHELL, CANTILEVERS, COURTYARDS & ROOF
# ---------------------------------------------------------------------------
def build_exterior_and_structure(mg):
    """Build exact backwards-E 11-story Campus Edge on Pierce shell + structural slabs + roof + streetscape."""
    # -----------------------------------------------------------------------
    # A. STRUCTURAL SLABS (L1..L3 full podium; L4..L11 backwards-E tower; Roof Z=35.60)
    #    Inset 0.37 m inside exterior walls -> ZERO SAT with walls!
    # -----------------------------------------------------------------------
    # Ground slab L1 (Z = -0.22..0.00) strictly inside recessed podium interior shell (ZERO wall-to-slab SAT!)
    mg.box("CE_Slabs_Podium", "concrete", 6.58, 33.42, 0.74, 6.20, -0.22, 0.00)
    mg.box("CE_Slabs_Podium", "concrete", 2.90, 39.70, 6.21, 74.68, -0.22, 0.00)
    mg.prism_z("CE_Slabs_Podium", "concrete", [
        (2.90, 74.70), (39.70, 74.70), (39.70, v_north(39.70) - 0.44), (2.90, v_north(2.90) - 0.44)
    ], -0.22, 0.00)

    # Podium floors L2 (Z=3.50) & L3 (Z=6.35)
    for zf in (FLOOR_Z[1], FLOOR_Z[2]):
        mg.box("CE_Slabs_Podium", "concrete", 6.58, 33.42, 0.74, 6.20, zf - SLAB_T, zf - 0.018)
        mg.box("CE_Slabs_Podium", "concrete", 2.90, 39.70, 6.21, 74.68, zf - SLAB_T, zf - 0.018)
        mg.prism_z("CE_Slabs_Podium", "concrete", [
            (2.90, 74.70), (39.70, 74.70), (39.70, v_north(39.70) - 0.44), (2.90, v_north(2.90) - 0.44)
        ], zf - SLAB_T, zf - 0.018)

    # L4 Transfer Deck & Cantilevered Brick Beam (Z = 9.05..10.05 m)
    # Strictly inset behind dark corrugated podium parapet (u >= 2.76) across BOTH West courtyards
    # so ZERO pale concrete fascia leaks beneath courtyards (matches sv_01_2019 & sv_03_west_mid_pierce!)
    # 1. Under South Wing (v=0.37..V_SW_N-0.38, strictly behind West, South & Courtyard-Return brick beams!)
    mg.box("CE_Transfer_Deck", "concrete", 0.37, 39.71, 0.37, V_SW_N - 0.38, 9.10, 10.03)
    # 2. Under South Social Courtyard (v=V_SW_N-0.36..V_MW_S+0.36, starts cleanly behind u=2.52..2.74 metal parapet!)
    mg.box("CE_Transfer_Deck", "concrete", 2.76, 39.71, V_SW_N - 0.36, V_MW_S + 0.36, 9.10, 10.03)
    # 3. Under Middle Wing (v=V_MW_S+0.38..V_MW_N-0.38, strictly behind West & Courtyard-Return brick beams!)
    mg.box("CE_Transfer_Deck", "concrete", 0.37, 39.71, V_MW_S + 0.38, V_MW_N - 0.38, 9.10, 10.03)
    # 4. Under North Pool Courtyard (v=V_MW_N-0.36..V_NW_S+0.36, starts behind u=2.52..2.74 parapet & carved around recessed pool!)
    mg.box("CE_Transfer_Deck", "concrete", 2.76, 39.71, V_MW_N - 0.36, 49.96, 9.10, 10.03)
    mg.box("CE_Transfer_Deck", "concrete", 12.84, 39.71, 49.97, 61.43, 9.10, 10.03)
    mg.box("CE_Transfer_Deck", "concrete", 2.76, 39.71, 61.44, V_NW_S + 0.36, 9.10, 10.03)
    mg.box("CE_Transfer_Deck", "concrete", 2.76, 12.82, 49.98, 61.42, 9.06, 9.22)      # Recessed pool basin structural floor!
    # 5. Under North Wing (v=V_NW_S+0.38..v_north(u)-0.42, hidden behind West, Courtyard-Return & Diagonal North brick beams!)
    mg.box("CE_Transfer_Deck", "concrete", 0.37, 39.71, V_NW_S + 0.38, 74.70, 9.10, 10.03)
    mg.prism_z("CE_Transfer_Deck", "concrete", [
        (0.37, 74.71), (39.71, 74.71), (39.71, v_north(39.71) - 0.42), (0.37, v_north(0.37) - 0.42)
    ], 9.10, 10.03)
    # Warm Ochre-Yellow Cantilevered Soffits strictly inside brick spandrel beams (u>=0.37, v>=0.37 -> ZERO SAT!)
    mg.box("CE_Soffits_Gold", "soffit_gold", 0.37, 6.18, 0.37, 6.18, 9.04, 9.09)
    mg.box("CE_Soffits_Gold", "soffit_gold", 33.82, W_U - 0.37, 0.37, 6.18, 9.04, 9.09)
    mg.box("CE_Soffits_Gold", "soffit_gold", 0.37, 2.51, 6.20, V_SW_N - 0.38, 9.04, 9.09)
    mg.box("CE_Soffits_Gold", "soffit_gold", 0.37, 2.51, V_MW_S + 0.38, V_MW_N - 0.38, 9.04, 9.09)
    mg.prism_z("CE_Soffits_Gold", "soffit_gold", [
        (0.37, V_NW_S + 0.38), (2.51, V_NW_S + 0.38),
        (2.51, v_north(2.51) - 0.42), (0.37, v_north(0.37) - 0.42)
    ], 9.04, 9.09)

    # Iconic 1.0 m Cantilevered Flashed Brick Spandrel Beams wrapping all 3 West wings, Courtyard Returns, South & NW Diagonal overhang!
    mg.box("CE_Brick_Beams", "brick", 0.00, 0.36, 0.00, V_SW_N, 9.05, 10.04)
    mg.box("CE_Brick_Beams", "brick", 0.00, 0.36, V_MW_S, V_MW_N, 9.05, 10.04)
    mg.box("CE_Brick_Beams", "brick", 0.00, 0.36, V_NW_S, V_NORTH_W, 9.05, 10.04)
    # 4 Courtyard-facing brick cantilever return beams (closes ALL 4 wing overhangs cleanly in red brick -> ZERO exposed concrete ends!)
    mg.box("CE_Brick_Beams", "brick", 0.37, 2.51, V_SW_N - 0.36, V_SW_N, 9.05, 10.04)
    mg.box("CE_Brick_Beams", "brick", 0.37, 2.51, V_MW_S, V_MW_S + 0.36, 9.05, 10.04)
    mg.box("CE_Brick_Beams", "brick", 0.37, 2.51, V_MW_N - 0.36, V_MW_N, 9.05, 10.04)
    mg.box("CE_Brick_Beams", "brick", 0.37, 2.51, V_NW_S, V_NW_S + 0.36, 9.05, 10.04)
    mg.box("CE_Brick_Beams", "brick", 0.37, W_U, 0.00, 0.36, 9.05, 10.04)              # Full South Wood St. beam!
    mg.box("CE_Brick_Beams", "brick", W_U - 0.36, W_U, 0.37, 6.20, 9.05, 10.04)        # SE corner return beam!
    # Diagonal NW cantilevered brick beam closing North overhang cleanly (u=0.38..2.74 -> matches sv_05 & sv_09, 0 SAT!)
    mg.prism_z("CE_Brick_Beams", "brick", [
        (0.38, v_north(0.38) - 0.38), (2.74, v_north(2.74) - 0.38),
        (2.74, v_north(2.74)), (0.38, v_north(0.38))
    ], 9.05, 10.04)

    # Two Monumental Cylindrical Charcoal Concrete Columns supporting SW & SE cantilevers (sv_01_2019, sv_07_2019!)
    # SW Column on flashed red-brick pedestal base (u=1.40, v=1.40)
    mg.box("CE_Columns", "brick", 0.88, 1.92, 0.88, 1.92, 0.00, 3.35)
    mg.box("CE_Columns", "spandrel", 0.85, 1.95, 0.85, 1.95, 3.36, 3.48)
    mg.cyl("CE_Columns", "column_dark", 1.40, 1.40, 3.49, 9.035, 0.42, segs=22)
    # SE Full-Height Cylindrical Column (u=38.60, v=1.40)
    mg.cyl("CE_Columns", "column_dark", 38.60, 1.40, 0.00, 9.035, 0.44, segs=22)

    # Backwards-E Tower Structural Slabs for L5..L11 + Roof (Z = 35.60)
    # Built as 4 strictly disjoint sub-slabs leaving BOTH West Courtyards & BOTH Stairwell Shafts open!
    # Stairwell Shafts: S_South u=23.2..29.6, v=10.1..14.1 | S_North u=23.2..29.6, v=73.5..77.5
    e_roof_slabs = [(FLOOR_Z[i], FLOOR_Z[i] - SLAB_T, FLOOR_Z[i] - 0.018, "concrete") for i in range(4, 11)]
    e_roof_slabs.append((Z_ROOF, Z_ROOF - 0.22, Z_ROOF, "roof_tpo"))
    for z_lvl, z0, z1, smat in e_roof_slabs:
        obj = "CE_Roof_Deck" if smat == "roof_tpo" else "CE_Slabs_Tower"
        # 1. South Wing (u=0.37..21.98, v=0.37..17.22)
        mg.box(obj, smat, 0.37, 21.98, 0.37, V_SW_N - 0.37, z0, z1)
        # 2. Middle Wing (u=0.37..21.98, v=31.97..47.02)
        mg.box(obj, smat, 0.37, 21.98, V_MW_S + 0.37, V_MW_N - 0.37, z0, z1)
        # 3. North Wing (u=0.37..21.98, v=64.97..v_north(u)-0.40)
        mg.prism_z(obj, smat, [
            (0.37, V_NW_S + 0.37), (21.98, V_NW_S + 0.37),
            (21.98, v_north(21.98) - 0.40), (0.37, v_north(0.37) - 0.40)
        ], z0, z1)
        # 4. Unbroken East Spine (u=22.38..39.71 -> strictly clear of courtyard walls u=22.00..22.36!)
        if smat == "roof_tpo":
            mg.prism_z(obj, smat, [
                (22.38, 0.37), (39.71, 0.37),
                (39.71, v_north(39.71) - 0.44), (22.38, v_north(22.38) - 0.44)
            ], z0, z1)
            # Seamless TPO roof bridge strips connecting West wings (u=21.98) to East spine (u=22.38) inside wings ONLY!
            mg.box(obj, smat, 21.99, 22.37, 0.37, V_SW_N - 0.37, z0, z1)
            mg.box(obj, smat, 21.99, 22.37, V_MW_S + 0.37, V_MW_N - 0.37, z0, z1)
            mg.prism_z(obj, smat, [
                (21.99, V_NW_S + 0.37), (22.37, V_NW_S + 0.37),
                (22.37, v_north(22.37) - 0.44), (21.99, v_north(21.99) - 0.44)
            ], z0, z1)
        else:
            # East of stairwells (u=29.68..39.71)
            mg.prism_z(obj, smat, [
                (29.68, 0.37), (39.71, 0.37),
                (39.71, v_north(39.71) - 0.44), (29.68, v_north(29.68) - 0.44)
            ], z0, z1)
            # Spine West half (u=22.38..29.66) split cleanly around S_South (v=10.1..14.1) & S_North (v=73.5..77.5)
            mg.box(obj, smat, 22.38, 29.66, 0.37, 10.05, z0, z1)
            mg.box(obj, smat, 22.38, 29.66, 14.15, 73.45, z0, z1)
            mg.prism_z(obj, smat, [
                (22.38, 77.55), (29.66, 77.55),
                (29.66, v_north(29.66) - 0.44), (22.38, v_north(22.38) - 0.44)
            ], z0, z1)

    # -----------------------------------------------------------------------
    # B. 3-STORY PODIUM EXTERIOR WALLS (Z = 0.00..9.04 m / 10.04 m in courtyards)
    # -----------------------------------------------------------------------
    # 1. West Podium Wall along Pierce St. (u = 2.52, v = 6.20 .. 90.80 -> inset 2.52 m under overhanging wings!)
    #    Wall goes from (2.52, 90.80) -> (2.52, 6.20) so inward normal points +U (East)!
    wp_ops = []
    wp_mats = []
    # Brick piers along Pierce St. podium every ~7.5 m (sv_01_2019!)
    for pv in [6.4, 14.5, 22.5, 30.5, 38.5, 46.5, 55.0, 64.0, 72.5, 81.5, 89.2]:
        s_p = 90.80 - pv
        wp_mats.append((max(0.0, s_p - 0.75), min(84.60, s_p + 0.75), 0.00, 9.04, "brick"))
    # Ground-floor L1 storefront glazing (Lobby v=48..63, Fitness Center v=31..46, Townhomes v=7..30 & 65..89)
    for vb0, vb1, style in [
        (7.8, 13.0, "door"), (16.0, 21.0, "door"), (24.0, 29.0, "door"),
        (32.0, 37.2, "tall"), (40.0, 45.2, "tall"),                      # Fitness Center panoramic glazing!
        (48.2, 53.6, "door"), (56.4, 62.4, "tall"),                      # Main Lobby & Entry Doors!
        (65.6, 71.0, "door"), (74.0, 80.0, "door"), (83.0, 87.8, "door"),
    ]:
        s0, s1 = 90.80 - vb1, 90.80 - vb0
        wp_ops.append((s0, s1, 0.15, 3.05, style))
        # L2 & L3 paired podium windows
        if not (47.4 <= 0.5 * (vb0 + vb1) <= 64.6):
            # L2 windows everywhere; L3 windows outside pool wall
            wp_ops.append((s0 + 0.35, s1 - 0.35, 4.35, 5.95, "std"))
            wp_ops.append((s0 + 0.35, s1 - 0.35, 7.15, 8.75, "std"))
        else:
            wp_ops.append((s0 + 0.35, s1 - 0.35, 4.35, 5.95, "std"))
    build_punched_wall(mg, "CE_Ext_Podium", "CE_Int_WallShell", "CE_Win_Podium",
                       (2.52, 90.80), (2.52, 6.20), 0.22, 0.12, 0.00, 9.04,
                       "metal_vert", wp_ops, mat_zones=wp_mats)
    # Gray vertical corrugated metal podium parapet across BOTH West Courtyard edges
    # Trimmed strictly 20 mm clear of CE_Pool_Rails posts (50.00..50.07 & 61.33..61.40 -> ZERO SAT!)
    mg.box("CE_Ext_Podium", "metal_vert", 2.52, 2.74, V_SW_N + 0.01, V_MW_S - 0.01, 9.05, 10.04)
    mg.box("CE_Ext_Podium", "metal_vert", 2.52, 2.74, V_MW_N + 0.01, 49.98, 9.05, 10.04)
    mg.box("CE_Ext_Podium", "metal_vert", 2.52, 2.74, 61.42, V_NW_S - 0.01, 9.05, 10.04)
    mg.box("CE_Ext_Podium", "metal_vert", 2.52, 2.74, 50.08, 61.32, 9.05, 9.22)
    # Iconic continuous black-steel canopies along Pierce St. above L1 storefront (sv_01_2019!)
    for cv0, cv1 in [(7.2, 29.8), (31.4, 46.0), (47.6, 63.2), (65.0, 88.6)]:
        mg.box("CE_Canopies", "frame_black", 1.15, 2.51, cv0, cv1, 3.16, 3.34)
    # Recessed SW Portico L1..L3 Walls (strictly trimmed 0.24 m clear of adjacent podium corners -> 0 SAT!)
    build_punched_wall(mg, "CE_Ext_Podium", "CE_Int_WallShell", "CE_Win_Podium",
                       (6.20, 5.96), (6.20, 0.60), 0.22, 0.12, 0.00, 9.04,
                       "metal_vert", [
                           (1.0, 4.2, 0.15, 3.00, "door"),
                           (1.2, 4.0, 4.35, 5.95, "std"),
                           (1.2, 4.0, 7.15, 8.75, "std"),
                       ], mat_zones=[(0.0, 0.8, 0.0, 9.04, "brick"), (4.6, 5.36, 0.0, 9.04, "brick")])
    build_punched_wall(mg, "CE_Ext_Podium", "CE_Int_WallShell", "CE_Win_Podium",
                       (2.76, 6.20), (6.44, 6.20), 0.22, 0.12, 0.00, 9.04,
                       "metal_vert", [(0.6, 2.6, 0.15, 3.00, "tall")])

    # 2. South Wood St. Podium Wall (v = 0.36, u = 6.20 .. 33.80 — exact match to sv_06_2019!)
    sp_ops, sp_mats = [], []
    for su in [0.0, 7.2, 14.4, 21.6, 26.8]:
        sp_mats.append((su, min(27.60, su + 1.35), 0.00, 9.04, "brick"))
    for bu0 in [1.8, 9.0, 16.2, 23.0]:
        bu1 = min(26.4, bu0 + 4.8)
        sp_ops.append((bu0, bu1, 0.15, 2.95, "door"))
        sp_ops.append((bu0 + 0.2, bu1 - 0.2, 4.25, 5.95, "std"))
        sp_ops.append((bu0 + 0.2, bu1 - 0.2, 7.05, 8.75, "std"))
    build_punched_wall(mg, "CE_Ext_Podium", "CE_Int_WallShell", "CE_Win_Podium",
                       (6.20, 0.36), (33.80, 0.36), 0.22, 0.12, 0.00, 9.04,
                       "metal_vert", sp_ops, mat_zones=sp_mats)
    for bu0 in [8.0, 15.2, 22.4, 29.2]:
        mg.box("CE_Canopies", "frame_black", bu0, bu0 + 2.6, -0.55, 0.35, 3.05, 3.22)
    # Recessed SE Portico Walls (trimmed 0.24 m clear of South & East podium corners!)
    build_punched_wall(mg, "CE_Ext_Podium", "CE_Int_WallShell", "CE_Win_Podium",
                       (33.80, 0.60), (33.80, 5.96), 0.22, 0.12, 0.00, 9.04,
                       "metal_vert", [(1.2, 4.2, 0.15, 2.95, "door"), (1.4, 4.0, 4.25, 5.95, "std")],
                       mat_zones=[(0.0, 0.9, 0.0, 9.04, "brick")])
    build_punched_wall(mg, "CE_Ext_Podium", "CE_Int_WallShell", "CE_Win_Podium",
                       (33.56, 6.20), (39.84, 6.20), 0.22, 0.12, 0.00, 9.04,
                       "metal_vert", [(1.2, 4.6, 4.25, 5.95, "std"), (1.2, 4.6, 7.05, 8.75, "std")],
                       mat_zones=[(0.0, 1.0, 0.0, 9.04, "brick")])

    # 3. East Podium Wall (u = 40.08, v = 6.20 .. 75.07, inward normal -U West)
    ep_ops = []
    for ev in range(10, 72, 6):
        s = ev - 6.20
        ep_ops.append((s, s + 2.6, 4.25, 5.95, "std"))
        ep_ops.append((s, s + 2.6, 7.05, 8.75, "std"))
    build_punched_wall(mg, "CE_Ext_Podium", "CE_Int_WallShell", "CE_Win_Podium",
                       (W_U, 6.20), (W_U, V_NORTH_E), 0.22, 0.12, 0.00, 10.04,
                       "brick", ep_ops)

    # 4. Diagonal North Podium Wall (aligned cleanly to v_north(u) & trimmed clear of East/West podium walls -> 0 SAT!)
    np_p0 = (W_U - 0.40, v_north(W_U - 0.40))
    np_p1 = (2.78, v_north(2.78))
    np_len = math.hypot(np_p1[0] - np_p0[0], np_p1[1] - np_p0[1])
    np_ops = []
    for k in range(5):
        s0 = 3.2 + k * 7.0
        if s0 + 2.4 < np_len - 2.0:
            np_ops.append((s0, s0 + 2.4, 4.25, 5.95, "std"))
            np_ops.append((s0, s0 + 2.4, 7.05, 8.75, "std"))
    build_punched_wall(mg, "CE_Ext_Podium", "CE_Int_WallShell", "CE_Win_Podium",
                       np_p0, np_p1, 0.22, 0.12, 0.00, 10.04,
                       "brick", np_ops, int_trim_s=0.55, int_trim_e=0.55)

    # -----------------------------------------------------------------------
    # C. 8-STORY BACKWARDS-E UPPER TOWER WALLS (L4..L11, Z = 10.05..36.45 m)
    # -----------------------------------------------------------------------
    def tower_windows(s_bays, style_fn=None, floors=range(3, 11)):
        """Generate crisp aligned window openings + vertical dark spandrel ribbons across L4..L11."""
        ops, spans = [], []
        for bi, (s0, s1) in enumerate(s_bays):
            spans.append((s0, s1, 10.05, Z_ROOF))
            for fi in floors:
                zf = FLOOR_Z[fi]
                st = style_fn(bi, fi) if style_fn else "std"
                if st == "tall":
                    ops.append((s0, s1, zf + 0.35, zf + (3.15 if fi == 3 else 2.75), "tall"))
                elif st == "door":
                    ops.append((s0, s1, zf + 0.08, zf + (2.75 if fi == 3 else 2.55), "door"))
                else:
                    ops.append((s0, s1, zf + 0.85, zf + (3.05 if fi == 3 else 2.70), "std"))
        return ops, spans

    # C1. SOUTH WING WEST FACADE (u = 0.00, v = 17.60 -> 0.00, L = 17.60 m, iconic sv_01_2019 foreground!)
    #     Left (North) edge: full-height flashed red-brick corner band (s=0..2.2); right (SW corner): floor-to-ceiling tall corner glass!
    sw_w_bays = [(2.6, 4.1), (5.5, 7.0), (8.4, 9.9), (11.3, 12.8), (14.1, 17.2)]
    sw_w_ops, sw_w_sp = tower_windows(sw_w_bays, lambda bi, fi: "tall" if bi == 4 else "std")
    build_punched_wall(mg, "CE_Ext_TowerW", "CE_Int_WallShell", "CE_Win_Tower",
                       (0.0, V_SW_N), (0.0, 0.0), 0.22, 0.12, 10.05, Z_PARAPET,
                       "metal_horiz", sw_w_ops,
                       mat_zones=[(0.0, 2.20, 10.05, Z_PARAPET, "brick")],
                       spandrel_cols=sw_w_sp)

    # C2. MIDDLE WING WEST FACADE (u = 0.00, v = 47.40 -> 31.60, L = 15.80 m)
    mw_w_bays = [(2.4, 3.9), (5.3, 6.8), (8.2, 9.7), (11.1, 12.6), (13.4, 15.4)]
    mw_w_ops, mw_w_sp = tower_windows(mw_w_bays, lambda bi, fi: "tall" if bi == 4 else "std")
    build_punched_wall(mg, "CE_Ext_TowerW", "CE_Int_WallShell", "CE_Win_Tower",
                       (0.0, V_MW_N), (0.0, V_MW_S), 0.22, 0.12, 10.05, Z_PARAPET,
                       "metal_horiz", mw_w_ops,
                       mat_zones=[(0.0, 2.00, 10.05, Z_PARAPET, "brick")],
                       spandrel_cols=mw_w_sp)

    # C3. NORTH WING WEST FACADE (u = 0.00, v = 92.01 -> 64.60, L = 27.41 m)
    #     Iconic lower-half flashed red-brick wrap (L4..L8) on South half of North wing (sv_01_2019, sv_05!)
    nw_w_bays = [(0.8, 3.8), (4.8, 6.5), (7.6, 10.2), (11.4, 14.0), (15.2, 17.0), (18.4, 20.2), (21.6, 23.4), (24.4, 26.2)]
    nw_w_ops, nw_w_sp = tower_windows(nw_w_bays, lambda bi, fi: "tall" if bi == 0 else "std")
    build_punched_wall(mg, "CE_Ext_TowerW", "CE_Int_WallShell", "CE_Win_Tower",
                       (0.0, V_NORTH_W), (0.0, V_NW_S), 0.22, 0.12, 10.05, Z_PARAPET,
                       "metal_horiz", nw_w_ops,
                       mat_zones=[(24.8, 27.41, 10.05, Z_PARAPET, "brick"), (16.0, 27.41, 10.05, 26.20, "brick")],
                       spandrel_cols=nw_w_sp)

    # C4. SOUTH WOOD STREET FACADE (trimmed 0.23 m inside West & East N-S walls -> ZERO corner SAT!)
    s_bays = [(0.6, 3.6), (4.8, 7.4), (8.6, 11.2), (12.6, 14.4), (16.2, 19.4),
              (21.2, 24.2), (25.8, 27.8), (29.6, 32.6), (34.2, 36.2), (37.2, 39.0)]
    s_ops, s_sp = tower_windows(s_bays, lambda bi, fi: "tall" if bi == 0 else ("door" if bi in (4, 7) else "std"))
    build_punched_wall(mg, "CE_Ext_TowerS", "CE_Int_WallShell", "CE_Win_Tower",
                       (0.23, 0.0), (W_U - 0.23, 0.0), 0.22, 0.12, 10.05, Z_PARAPET,
                       "metal_horiz", s_ops,
                       mat_zones=[(20.4, W_U - 0.46, 10.05, 26.20, "brick"), (36.6, W_U - 0.46, 10.05, 29.40, "brick")],
                       spandrel_cols=s_sp)
    for fi in range(3, 11):
        add_balcony(mg, "CE_Balconies", (0.23, 0.0), (W_U - 0.23, 0.0), 15.8, 19.8, FLOOR_Z[fi], depth=1.40)
        add_balcony(mg, "CE_Balconies", (0.23, 0.0), (W_U - 0.23, 0.0), 29.2, 33.2, FLOOR_Z[fi], depth=1.40)

    # C5. UNBROKEN FULL-HEIGHT EAST SPINE FACADE (u = 40.08, v = 0.00 -> 75.07)
    e_bays = [(2.0, 4.2), (6.0, 8.6), (10.6, 13.6), (15.4, 18.0), (19.8, 22.8),
              (24.8, 27.8), (29.8, 32.4), (34.4, 37.4), (39.4, 42.0), (44.0, 47.0),
              (49.0, 52.0), (54.0, 56.8), (58.8, 61.8), (63.8, 66.8), (68.8, 72.0)]
    e_ops, e_sp = tower_windows(e_bays, lambda bi, fi: "door" if bi in (4, 9, 12) else "std")
    build_punched_wall(mg, "CE_Ext_TowerE", "CE_Int_WallShell", "CE_Win_Tower",
                       (W_U, 0.0), (W_U, V_NORTH_E), 0.22, 0.12, 10.05, Z_PARAPET,
                       "metal_horiz", e_ops,
                       mat_zones=[
                           (0.0, 12.0, 10.05, 29.40, "brick"),
                           (18.0, 38.0, 10.05, 24.50, "brick"),
                           (52.0, 75.07, 10.05, 24.50, "brick"),
                       ],
                       spandrel_cols=e_sp)
    for fi in range(3, 11):
        add_balcony(mg, "CE_Balconies", (W_U, 0.0), (W_U, V_NORTH_E), 19.4, 23.2, FLOOR_Z[fi], depth=1.35)
        add_balcony(mg, "CE_Balconies", (W_U, 0.0), (W_U, V_NORTH_E), 43.6, 47.4, FLOOR_Z[fi], depth=1.35)
        add_balcony(mg, "CE_Balconies", (W_U, 0.0), (W_U, V_NORTH_E), 58.4, 62.2, FLOOR_Z[fi], depth=1.35)

    # C6. DIAGONAL NORTH FACADE (trimmed 0.42 m clear of East & West N-S walls -> ZERO corner SAT!)
    n_p0 = (W_U - 0.42, v_north(W_U - 0.42))
    n_p1 = (0.42, v_north(0.42))
    n_bays = [(2.0, 5.0), (6.8, 10.0), (12.0, 15.0), (17.0, 19.8), (22.2, 24.8),
              (27.0, 29.6), (31.8, 34.6), (36.6, 39.2), (39.6, 41.8)]
    n_ops, n_sp = tower_windows(n_bays, lambda bi, fi: "tall" if bi == 8 else ("door" if bi == 1 else "std"))
    build_punched_wall(mg, "CE_Ext_TowerN", "CE_Int_WallShell", "CE_Win_Tower",
                       n_p0, n_p1, 0.22, 0.12, 10.05, Z_PARAPET,
                       "metal_horiz", n_ops,
                       mat_zones=[(0.0, 33.5, 10.05, 29.40, "brick")],
                       spandrel_cols=n_sp, int_trim_s=0.60, int_trim_e=0.60)
    for fi in range(3, 11):
        add_balcony(mg, "CE_Balconies", n_p0, n_p1, 6.4, 10.4, FLOOR_Z[fi], depth=1.35)

    # C7. COURTYARD INNER FACADES (strictly disjoint corners: E-W stops at U_SPINE-0.01; N-S runs V_MW_S-0.01..V_SW_N+0.01 -> ZERO SAT!)
    sc_s_bays = [(1.8, 4.6), (6.2, 9.0), (10.8, 13.6), (15.2, 18.0)]
    sc_s_ops, sc_s_sp = tower_windows(sc_s_bays, lambda bi, fi: "door" if bi in (1, 2) else "std")
    build_punched_wall(mg, "CE_Ext_Courtyards", "CE_Int_WallShell", "CE_Win_Tower",
                       (U_SPINE - 0.01, V_SW_N), (0.23, V_SW_N), 0.22, 0.12, 10.05, Z_PARAPET,
                       "metal_horiz", sc_s_ops,
                       mat_zones=[(15.3, 21.75, 10.05, Z_PARAPET, "brick")],
                       spandrel_cols=sc_s_sp, int_trim_s=0.45, int_trim_e=0.45)
    sc_e_bays = [(1.8, 4.6), (5.8, 8.6), (9.8, 12.4)]
    sc_e_ops, sc_e_sp = tower_windows(sc_e_bays, lambda bi, fi: "door" if fi == 3 or bi == 1 else "std")
    build_punched_wall(mg, "CE_Ext_Courtyards", "CE_Int_WallShell", "CE_Win_Tower",
                       (U_SPINE, V_MW_S - 0.01), (U_SPINE, V_SW_N + 0.01), 0.22, 0.12, 10.05, Z_PARAPET,
                       "metal_horiz", sc_e_ops, spandrel_cols=sc_e_sp, int_trim_s=0.45, int_trim_e=0.45)
    sc_n_bays = [(3.2, 6.0), (7.8, 10.6), (12.4, 15.2), (17.0, 19.8)]
    sc_n_ops, sc_n_sp = tower_windows(sc_n_bays, lambda bi, fi: "door" if bi in (1, 2) else "std")
    build_punched_wall(mg, "CE_Ext_Courtyards", "CE_Int_WallShell", "CE_Win_Tower",
                       (0.23, V_MW_S), (U_SPINE - 0.01, V_MW_S), 0.22, 0.12, 10.05, Z_PARAPET,
                       "metal_horiz", sc_n_ops,
                       mat_zones=[(0.0, 6.2, 10.05, Z_PARAPET, "brick")],
                       spandrel_cols=sc_n_sp, int_trim_s=0.45, int_trim_e=0.45)
    for fi in range(4, 11):
        add_balcony(mg, "CE_Balconies", (U_SPINE, V_MW_S - 0.01), (U_SPINE, V_SW_N + 0.01), 5.6, 9.2, FLOOR_Z[fi], depth=1.15)
        add_balcony(mg, "CE_Balconies", (0.23, V_MW_S), (U_SPINE - 0.01, V_MW_S), 7.4, 11.0, FLOOR_Z[fi], depth=1.15)

    # --- North Pool Courtyard (v = 47.40 .. 64.60, u = 0.23 .. 21.99) ---
    nc_s_bays = [(1.8, 4.6), (6.2, 9.0), (10.8, 13.6), (15.2, 18.0)]
    nc_s_ops, nc_s_sp = tower_windows(nc_s_bays, lambda bi, fi: "door" if bi == 1 else "std")
    build_punched_wall(mg, "CE_Ext_Courtyards", "CE_Int_WallShell", "CE_Win_Tower",
                       (U_SPINE - 0.01, V_MW_N), (0.23, V_MW_N), 0.22, 0.12, 10.05, Z_PARAPET,
                       "metal_horiz", nc_s_ops,
                       mat_zones=[(15.3, 21.75, 10.05, Z_PARAPET, "brick")],
                       spandrel_cols=nc_s_sp, int_trim_s=0.45, int_trim_e=0.45)
    nc_e_bays = [(1.8, 5.0), (6.4, 10.8), (12.2, 15.2)]
    nc_e_ops, nc_e_sp = tower_windows(nc_e_bays, lambda bi, fi: "door" if fi == 3 or bi == 1 else "std")
    build_punched_wall(mg, "CE_Ext_Courtyards", "CE_Int_WallShell", "CE_Win_Tower",
                       (U_SPINE, V_NW_S - 0.01), (U_SPINE, V_MW_N + 0.01), 0.22, 0.12, 10.05, Z_PARAPET,
                       "metal_horiz", nc_e_ops, spandrel_cols=nc_e_sp, int_trim_s=0.45, int_trim_e=0.45)
    nc_n_bays = [(3.2, 6.0), (7.8, 10.6), (12.4, 15.2), (17.0, 19.8)]
    nc_n_ops, nc_n_sp = tower_windows(nc_n_bays, lambda bi, fi: "std", floors=range(4, 11))
    build_punched_wall(mg, "CE_Ext_Courtyards", "CE_Int_WallShell", "CE_Win_Tower",
                       (0.23, V_NW_S), (U_SPINE - 0.01, V_NW_S), 0.22, 0.12, 10.05, Z_PARAPET,
                       "metal_horiz", nc_n_ops,
                       mat_zones=[(0.0, 11.8, 10.05, 29.40, "brick")],
                       spandrel_cols=nc_n_sp, int_trim_s=0.45, int_trim_e=0.45)
    for fi in range(4, 11):
        add_balcony(mg, "CE_Balconies", (U_SPINE, V_NW_S - 0.01), (U_SPINE, V_MW_N + 0.01), 6.2, 11.4, FLOOR_Z[fi], depth=1.15)
        add_balcony(mg, "CE_Balconies", (0.23, V_NW_S), (U_SPINE - 0.01, V_NW_S), 12.0, 15.6, FLOOR_Z[fi], depth=1.15)

    # -----------------------------------------------------------------------
    # D. ARCHITECTURAL SIGNAGE, ROOF COPING, PENTHOUSES & HVAC CLUSTERS
    # -----------------------------------------------------------------------
    # Iconic "CAMPUS EDGE ON PIERCE" fascia signs at SW corner (facing West & South) and NW corner (facing West)
    mg.box("CE_Signage", "frame_black", -0.08, -0.01, 0.80, 4.90, 9.18, 9.96)
    mg.quad_uv("CE_Signage", "tex_sign", (-0.09, 4.82, 9.22), (-0.09, 0.88, 9.22), (-0.09, 0.88, 9.92), (-0.09, 4.82, 9.92))
    mg.box("CE_Signage", "frame_black", 0.80, 4.90, -0.08, -0.01, 9.18, 9.96)
    mg.quad_uv("CE_Signage", "tex_sign", (0.88, -0.09, 9.22), (4.82, -0.09, 9.22), (4.82, -0.09, 9.92), (0.88, -0.09, 9.92))
    mg.box("CE_Signage", "frame_black", -0.08, -0.01, 86.20, 90.40, 9.18, 9.96)
    mg.quad_uv("CE_Signage", "tex_sign", (-0.09, 90.32, 9.22), (-0.09, 86.28, 9.22), (-0.09, 86.28, 9.92), (-0.09, 90.32, 9.92))
    # Signature 4-square graphic badge at top SE parapet corner (sv_07_2019!)
    mg.box("CE_Signage", "frame_black", W_U + 0.01, W_U + 0.07, 0.80, 2.60, 34.40, 36.15)
    mg.quad_uv("CE_Signage", "tex_badge", (W_U + 0.08, 0.86, 34.46), (W_U + 0.08, 2.54, 34.46),
               (W_U + 0.08, 2.54, 36.09), (W_U + 0.08, 0.86, 36.09))

    # Crisp dark charcoal metal parapet coping capping the entire backwards-E roofline (Z = 36.46..36.56)
    mg.box("CE_Roof_Coping", "frame_black", -0.04, 0.38, -0.04, V_SW_N + 0.04, Z_PARAPET + 0.008, Z_PARAPET + 0.11)
    mg.box("CE_Roof_Coping", "frame_black", -0.04, 0.38, V_MW_S - 0.04, V_MW_N + 0.04, Z_PARAPET + 0.008, Z_PARAPET + 0.11)
    mg.box("CE_Roof_Coping", "frame_black", -0.04, 0.38, V_NW_S - 0.04, V_NORTH_W + 0.04, Z_PARAPET + 0.008, Z_PARAPET + 0.11)
    mg.box("CE_Roof_Coping", "frame_black", 0.40, W_U + 0.04, -0.04, 0.38, Z_PARAPET + 0.008, Z_PARAPET + 0.11)
    mg.box("CE_Roof_Coping", "frame_black", W_U - 0.38, W_U + 0.04, 0.40, V_NORTH_E + 0.04, Z_PARAPET + 0.008, Z_PARAPET + 0.11)
    mg.box("CE_Roof_Coping", "frame_black", 0.40, U_SPINE + 0.04, V_SW_N - 0.38, V_SW_N + 0.04, Z_PARAPET + 0.008, Z_PARAPET + 0.11)
    mg.box("CE_Roof_Coping", "frame_black", 0.40, U_SPINE + 0.04, V_MW_S - 0.04, V_MW_S + 0.38, Z_PARAPET + 0.008, Z_PARAPET + 0.11)
    mg.box("CE_Roof_Coping", "frame_black", 0.40, U_SPINE + 0.04, V_MW_N - 0.38, V_MW_N + 0.04, Z_PARAPET + 0.008, Z_PARAPET + 0.11)
    mg.box("CE_Roof_Coping", "frame_black", 0.40, U_SPINE + 0.04, V_NW_S - 0.04, V_NW_S + 0.38, Z_PARAPET + 0.008, Z_PARAPET + 0.11)
    mg.box("CE_Roof_Coping", "frame_black", U_SPINE - 0.04, U_SPINE + 0.38, V_SW_N + 0.06, V_MW_S - 0.06, Z_PARAPET + 0.008, Z_PARAPET + 0.11)
    mg.box("CE_Roof_Coping", "frame_black", U_SPINE - 0.04, U_SPINE + 0.38, V_MW_N + 0.06, V_NW_S - 0.06, Z_PARAPET + 0.008, Z_PARAPET + 0.11)
    # Diagonal North parapet coping strip (from (W_U, V_NORTH_E) -> (0.0, V_NORTH_W))
    mg.quad_3d("CE_Roof_Coping", "frame_black", [
        (0.40, v_north(0.40) - 0.36, Z_PARAPET + 0.008), (W_U - 0.40, v_north(W_U - 0.40) - 0.36, Z_PARAPET + 0.008),
        (W_U - 0.40, v_north(W_U - 0.40) + 0.04, Z_PARAPET + 0.008), (0.40, v_north(0.40) + 0.04, Z_PARAPET + 0.008),
        (0.40, v_north(0.40) - 0.36, Z_PARAPET + 0.11), (W_U - 0.40, v_north(W_U - 0.40) - 0.36, Z_PARAPET + 0.11),
        (W_U - 0.40, v_north(W_U - 0.40) + 0.04, Z_PARAPET + 0.11), (0.40, v_north(0.40) + 0.04, Z_PARAPET + 0.11),
    ])

    # North & South Stair/Elevator Mechanical Roof Penthouses (sv_05, sv_09, NDHM 39.67 m!)
    mg.box("CE_Roof_Penthouses", "metal_horiz", 8.2, 17.6, 75.0, 81.8, Z_ROOF + 0.01, 38.65)
    mg.box("CE_Roof_Penthouses", "frame_black", 8.15, 17.65, 74.95, 81.85, 38.66, 38.80)
    mg.box("CE_Roof_Penthouses", "metal_horiz", 22.8, 29.8, 9.8, 14.4, Z_ROOF + 0.01, 38.30)
    mg.box("CE_Roof_Penthouses", "frame_black", 22.75, 29.85, 9.75, 14.45, 38.31, 38.45)

    # Neatly grouped Rooftop HVAC Condenser Racks matching orthophoto_uv_grid.png!
    hvac_clusters = [
        (5.5, 9.5, 4, 2), (14.5, 8.5, 3, 2), (31.0, 10.0, 4, 2), (31.0, 24.0, 4, 2),
        (5.5, 39.5, 4, 2), (14.5, 39.5, 4, 2), (31.0, 41.0, 4, 2), (31.0, 56.0, 4, 2),
        (31.0, 68.0, 3, 2), (7.5, 71.0, 4, 2), (18.5, 71.5, 3, 2), (26.5, 74.0, 3, 2),
    ]
    for cu, cv, nx, ny in hvac_clusters:
        for ix in range(nx):
            for iy in range(ny):
                ux = cu + (ix - 0.5 * (nx - 1)) * 1.35
                vy = cv + (iy - 0.5 * (ny - 1)) * 1.25
                mg.box("CE_Roof_HVAC", "hvac_gray", ux - 0.45, ux + 0.45, vy - 0.42, vy + 0.42, Z_ROOF + 0.02, Z_ROOF + 0.96)
                mg.box("CE_Roof_HVAC", "frame_black", ux - 0.36, ux + 0.36, vy - 0.33, vy + 0.33, Z_ROOF + 0.965, Z_ROOF + 1.00)

    # -----------------------------------------------------------------------
    # E. STREETSCAPE: SIDEWALK APRON, CONCRETE PLANTERS, SHRUBS & ORNAMENTAL TREES (sv_01_2019!)
    # -----------------------------------------------------------------------
    # Concrete sidewalk apron strictly outside footprint (Z = -0.14..0.00)
    mg.box("CE_Site_Apron", "sidewalk", -3.20, 42.60, -3.20, -0.02, -0.14, 0.00)
    mg.box("CE_Site_Apron", "sidewalk", -3.20, 2.50, -0.01, 93.80, -0.14, 0.00)
    mg.box("CE_Site_Apron", "sidewalk", 40.10, 42.60, -0.01, 76.50, -0.14, 0.00)
    # Cast-in-place board-formed concrete sidewalk planters at SW corner + along Pierce St. & Wood St. (sv_01_2019!)
    planters = [
        (-0.85, 2.35, -0.95, 0.70, 0.68),    # SW corner signature planter!
        (3.20, 6.20, -0.95, 0.25, 0.58),
        (11.5, 14.5, -0.95, 0.25, 0.48),
        (19.0, 22.0, -0.95, 0.25, 0.48),
        (27.0, 30.0, -0.95, 0.25, 0.48),
        (34.5, 38.0, -0.95, 0.25, 0.48),
        (-0.85, 1.85, 14.2, 17.6, 0.52),     # Pierce St. concrete planters
        (-0.85, 1.85, 28.8, 32.0, 0.52),
        (-0.85, 1.85, 45.8, 48.8, 0.52),
        (-0.85, 1.85, 63.0, 66.2, 0.52),
        (-0.85, 1.85, 79.0, 82.5, 0.52),
    ]
    for pidx, (pu0, pu1, pv0, pv1, ph) in enumerate(planters):
        mg.box("CE_Site_Planters", "concrete", pu0, pu1, pv0, pv1, 0.005, ph)
        mg.box("CE_Site_Planters", "mulch", pu0 + 0.14, pu1 - 0.14, pv0 + 0.14, pv1 - 0.14, ph - 0.06, ph + 0.015)
        # Lush organic multi-frond boxwood & ornamental grass plantings (zero smooth spheres!)
        span = max(pu1 - pu0, pv1 - pv0) - 0.45
        nsh = max(5, int(span / 0.48))
        for si in range(nsh):
            t = (si + 0.5) / nsh
            j_lat = 0.12 * math.sin(si * 2.3 + pidx * 1.7)
            if (pu1 - pu0) >= (pv1 - pv0):
                su = pu0 + 0.28 + t * (pu1 - pu0 - 0.56)
                sv = 0.5 * (pv0 + pv1) + j_lat
            else:
                su = 0.5 * (pu0 + pu1) + j_lat
                sv = pv0 + 0.28 + t * (pv1 - pv0 - 0.56)
            sc = 0.85 + 0.28 * ((si + pidx) % 3) * 0.5
            mg.leafy_shrub("CE_Site_Shrubs", su, sv, ph + 0.015, scale=sc, seed=si * 5 + pidx * 13)
    # Multi-branch deciduous street trees along Pierce St. & Wood St. (forked limbs + airy layered fronds, ZERO lollipops!)
    for idx_t, (tu, tv) in enumerate([(-1.6, 8.5), (-1.6, 25.0), (-1.6, 42.0), (-1.6, 60.0), (-1.6, 76.0),
                                      (9.5, -1.8), (24.5, -1.8), (36.5, -1.8)]):
        mg.organic_tree("CE_Site_Trees", tu, tv, 0.005, seed=idx_t + 1)
    # Black steel bike racks near SW Pierce St. entry (sv_01_2019!)
    for ri in range(5):
        rv = 7.6 + ri * 0.75
        mg.box("CE_Site_Bikes", "frame_black", -0.60, 0.25, rv - 0.02, rv + 0.02, 0.74, 0.78)
        mg.cyl("CE_Site_Bikes", "frame_black", -0.58, rv, 0.005, 0.74, 0.022, segs=8)
        mg.cyl("CE_Site_Bikes", "frame_black", 0.23, rv, 0.005, 0.74, 0.022, segs=8)


# ---------------------------------------------------------------------------
# PART 2: ELEVATED L4 COURTYARDS (NORTH POOL DECK + SOUTH SOCIAL DECK)
# ---------------------------------------------------------------------------
def build_l4_courtyards(mg):
    """Signature L4 (Z = 10.05 m) elevated West-facing courtyards matching official_gallery_08..11 & sv_03!"""
    zd = FLOOR_Z[3]  # 10.05 m

    # === 1. NORTH SWIMMING POOL COURTYARD (u = 2.52..21.98, v = 47.45..64.55 — RECESSED IN-GROUND POOL!) ===
    # Concrete pool deck surround around recessed pool basin (pool basin: u=2.75..12.80, v=50.00..61.40)
    mg.box("CE_Pool_Deck", "sidewalk", 2.75, 21.92, 47.45, 49.98, zd - 0.015, zd + 0.04)
    mg.box("CE_Pool_Deck", "sidewalk", 2.75, 21.92, 61.42, 64.54, zd - 0.015, zd + 0.04)
    mg.box("CE_Pool_Deck", "sidewalk", 12.82, 21.92, 49.99, 61.41, zd - 0.015, zd + 0.04)
    # Dark slate coping rim flush around recessed pool perimeter (zd+0.045..zd+0.11)
    mg.box("CE_Pool_Deck", "pool_coping", 2.75, 13.08, 49.68, 50.00, zd + 0.045, zd + 0.11)
    mg.box("CE_Pool_Deck", "pool_coping", 2.75, 13.08, 61.40, 61.72, zd + 0.045, zd + 0.11)
    mg.box("CE_Pool_Deck", "pool_coping", 12.80, 13.10, 50.01, 61.39, zd + 0.045, zd + 0.11)
    # RECESSED IN-GROUND SWIMMING POOL LINER & LUMINOUS WATER (Z = 9.23..9.98 — official_gallery_08 & sv_03!)
    # Aqua mosaic tile liner inside recessed pool basin (strictly clear of water, transfer deck & coping -> 0 SAT!)
    mg.box("CE_Pool_Deck", "pool_tile_aqua", 2.78, 12.78, 50.02, 61.38, 9.230, 9.248)
    mg.box("CE_Pool_Deck", "pool_tile_aqua", 12.74, 12.80, 50.02, 61.38, 9.254, zd - 0.01)
    mg.box("CE_Pool_Deck", "pool_tile_aqua", 2.78, 12.73, 50.00, 50.04, 9.254, zd - 0.01)
    mg.box("CE_Pool_Deck", "pool_tile_aqua", 2.78, 12.73, 61.36, 61.40, 9.254, zd - 0.01)
    # Luminous deep-sapphire/turquoise vertical water volume directly behind West acrylic infinity window (matches sv_03!)
    mg.box("CE_Pool_Water", "pool_water_glow", 2.66, 2.74, 50.08, 61.32, 9.25, zd - 0.08)
    # Rippled turquoise top pool water surface (clear of underwater steps & hot tub!)
    mg.box("CE_Pool_Water", "pool_water", 2.79, 12.73, 50.05, 61.35, zd - 0.14, zd - 0.07)
    # 3 Submerged white-tiled entry steps along SE corner of pool (v=50.1..53.5)
    for si in range(3):
        su0 = 12.40 - si * 0.34
        mg.box("CE_Pool_Steps", "porcelain", su0, su0 + 0.32, 50.10, 53.50, 9.255, zd - 0.25 - si * 0.22)
    # ICONIC TRANSPARENT ACRYLIC INFINITY-EDGE WINDOW OVERLOOKING PIERCE STREET (sealed bottom sill + corner posts = ZERO notches, ZERO SAT!)
    mg.box("CE_Pool_GlassWall", "glass_pool", 2.58, 2.60, 50.08, 61.32, 9.246, zd + 0.07)
    mg.box("CE_Pool_GlassWall", "glass_clear", 2.60, 2.62, 50.08, 61.32, zd + 0.09, zd + 1.15)
    mg.box("CE_Pool_Rails", "frame_black", 2.53, 2.73, 49.99, 50.07, 9.05, zd + 1.22)
    mg.box("CE_Pool_Rails", "frame_black", 2.53, 2.73, 61.33, 61.41, 9.05, zd + 1.22)
    mg.box("CE_Pool_Rails", "frame_black", 2.53, 2.73, 50.08, 61.32, 9.228, 9.242)
    # Pierce St. glass safety guardrail flanking pool window
    for gv0, gv1 in [(47.50, 49.98), (61.42, 64.50)]:
        mg.box("CE_Pool_Rails", "frame_black", 2.58, 2.66, gv0, gv1, zd + 1.15, zd + 1.21)
        mg.box("CE_Pool_Rails", "glass_clear", 2.60, 2.62, gv0 + 0.04, gv1 - 0.04, zd + 0.06, zd + 1.14)
        for gp in (gv0 + 0.04, gv1 - 0.04):
            mg.box("CE_Pool_Rails", "frame_black", 2.58, 2.66, gp - 0.025, gp + 0.025, zd + 0.05, zd + 1.145)
    # Raised Iconic YELLOW-TILED WATERFALL HOT TUB projecting cleanly above pool water (zd-0.06..zd+0.54, official_gallery_08!)
    mg.box("CE_Pool_HotTub", "pool_tile_yellow", 9.40, 12.60, 54.00, 57.40, zd - 0.06, zd + 0.54)
    mg.box("CE_Pool_HotTub", "pool_water", 9.68, 12.32, 54.28, 57.12, zd + 0.545, zd + 0.58)
    # Waterfall spillover sheet cascading from hot tub west lip into main pool
    mg.box("CE_Pool_HotTub", "glass_clear", 9.24, 9.38, 55.10, 56.30, zd - 0.05, zd + 0.52)
    # Stainless steel pool entry handrails + hot tub ladder rails
    for rv in (51.8, 59.2):
        mg.cyl("CE_Pool_Rails", "chrome", 13.00, rv, zd + 0.12, zd + 0.98, 0.022, segs=10)
        mg.cyl("CE_Pool_Rails", "chrome", 12.10, rv, zd - 0.20, zd + 0.98, 0.022, segs=10)
        mg.tapered_limb("CE_Pool_Rails", "chrome", (12.10, rv, zd + 0.98), (13.00, rv, zd + 0.98), 0.022, 0.022, segs=10)
    # 12 Sleek Reclined Bright-Yellow Chaise Loungers (angled 35-deg backrests + slim frames + black side tables, official_gallery_08!)
    for idx_l, lu in enumerate([4.2, 5.6, 7.0, 8.4, 9.8, 11.2, 13.8, 15.2]):
        # Flat seat deck (v=62.10..63.30) + sleek sloped reclined backrest (v=63.32..63.92, z=+0.38..+0.88!)
        mg.box("CE_Pool_Loungers", "lounger_yellow", lu - 0.34, lu + 0.34, 62.10, 63.32, zd + 0.32, zd + 0.37)
        mg.quad_3d("CE_Pool_Loungers", "lounger_yellow", [
            (lu - 0.34, 63.33, zd + 0.33), (lu + 0.34, 63.33, zd + 0.33),
            (lu + 0.34, 63.88, zd + 0.84), (lu - 0.34, 63.88, zd + 0.84),
            (lu - 0.34, 63.33, zd + 0.38), (lu + 0.34, 63.33, zd + 0.38),
            (lu + 0.34, 63.88, zd + 0.89), (lu - 0.34, 63.88, zd + 0.89),
        ])
        for lx in (lu - 0.31, lu + 0.31):
            mg.tapered_limb("CE_Pool_Loungers", "lounger_yellow", (lx, 62.18, zd + 0.045), (lx, 62.24, zd + 0.315), 0.020, 0.020, segs=6)
            mg.tapered_limb("CE_Pool_Loungers", "lounger_yellow", (lx, 63.30, zd + 0.045), (lx, 63.26, zd + 0.315), 0.020, 0.020, segs=6)
            mg.tapered_limb("CE_Pool_Loungers", "lounger_yellow", (lx, 63.75, zd + 0.045), (lx, 63.68, zd + 0.62), 0.018, 0.018, segs=6)
        if idx_l % 2 == 0 and idx_l < 6:
            tu_s = lu + 0.70
            mg.cyl("CE_Pool_Loungers", "frame_black", tu_s, 62.85, zd + 0.38, zd + 0.42, 0.22, segs=12)
            mg.cyl("CE_Pool_Loungers", "frame_black", tu_s, 62.85, zd + 0.045, zd + 0.378, 0.025, segs=8)
    for lv in [51.2, 52.8, 58.6, 60.2]:
        mg.box("CE_Pool_Loungers", "lounger_yellow", 14.20, 15.42, lv - 0.34, lv + 0.34, zd + 0.32, zd + 0.37)
        mg.quad_3d("CE_Pool_Loungers", "lounger_yellow", [
            (15.43, lv - 0.34, zd + 0.33), (15.98, lv - 0.34, zd + 0.84),
            (15.98, lv + 0.34, zd + 0.84), (15.43, lv + 0.34, zd + 0.33),
            (15.43, lv - 0.34, zd + 0.38), (15.98, lv - 0.34, zd + 0.89),
            (15.98, lv + 0.34, zd + 0.89), (15.43, lv + 0.34, zd + 0.38),
        ])
        for ly in (lv - 0.31, lv + 0.31):
            mg.tapered_limb("CE_Pool_Loungers", "lounger_yellow", (14.28, ly, zd + 0.045), (14.34, ly, zd + 0.315), 0.020, 0.020, segs=6)
            mg.tapered_limb("CE_Pool_Loungers", "lounger_yellow", (15.40, ly, zd + 0.045), (15.36, ly, zd + 0.315), 0.020, 0.020, segs=6)
            mg.tapered_limb("CE_Pool_Loungers", "lounger_yellow", (15.85, ly, zd + 0.045), (15.78, ly, zd + 0.62), 0.018, 0.018, segs=6)
    # Circular Concrete Fire-Bowl Seating Bench in SE Pool Plaza (u=17.8, v=54.5, official_gallery_08!)
    mg.cyl("CE_Pool_Deck", "concrete", 17.8, 54.5, zd + 0.045, zd + 0.88, 1.35, segs=22)
    mg.cyl("CE_Pool_Deck", "fire_ember", 17.8, 54.5, zd + 0.885, zd + 0.93, 0.72, segs=18)
    # Pool Rules Board mounted on North red-brick pool wall (v=64.54, official_gallery_08!)
    mg.box("CE_Pool_Rules", "frame_black", 6.2, 9.2, 64.48, 64.55, zd + 1.35, zd + 2.65)
    mg.quad_uv("CE_Pool_Rules", "tex_pool_rules", (6.26, 64.465, zd + 1.40), (9.14, 64.465, zd + 1.40),
               (9.14, 64.465, zd + 2.60), (6.26, 64.465, zd + 2.60))
    # Horizontal Cedar Wood-Slat Privacy Screen + 2 Outdoor TVs along South edge of Pool Deck (v=48.10!)
    for sz in [zd + 0.15 + i * 0.14 for i in range(13)]:
        mg.box("CE_Pool_Screen", "cedar_deck", 13.4, 21.4, 48.05, 48.12, sz, sz + 0.08)
    for tvu in (15.6, 19.2):
        mg.box("CE_Pool_Screen", "frame_black", tvu - 0.85, tvu + 0.85, 48.14, 48.20, zd + 1.05, zd + 2.02)
        mg.quad_uv("CE_Pool_Screen", "tex_tv", (tvu + 0.80, 48.215, zd + 1.10), (tvu - 0.80, 48.215, zd + 1.10),
                   (tvu - 0.80, 48.215, zd + 1.97), (tvu + 0.80, 48.215, zd + 1.97))
    # Black gooseneck pole lamps on Pool Deck
    for pu, pv in [(13.5, 62.6), (17.8, 60.5), (17.8, 50.0)]:
        mg.cyl("CE_Pool_Lamps", "frame_black", pu, pv, zd + 0.045, zd + 3.20, 0.055, segs=10)
        mg.cyl("CE_Pool_Lamps", "led_warm", pu, pv, zd + 3.05, zd + 3.22, 0.14, segs=12)

    # === 2. SOUTH SOCIAL COURTYARD DECK (u = 2.75..21.92, v = 17.65..31.55 — official_gallery_09..11!) ===
    # Concrete BBQ/Ping-Pong West half (u=2.75..10.50) + Warm Cedar Wood Deck East half (u=10.52..21.92)
    mg.box("CE_Soc_Deck", "sidewalk", 2.75, 10.50, 17.65, 31.55, zd - 0.015, zd + 0.04)
    mg.box("CE_Soc_Deck", "cedar_deck", 10.52, 21.92, 17.65, 31.55, zd - 0.015, zd + 0.045)
    # Pierce St. glass guardrail along West edge (u=2.62, v=17.65..31.55)
    mg.box("CE_Soc_Rails", "frame_black", 2.58, 2.66, 17.68, 31.52, zd + 1.15, zd + 1.21)
    for k in range(6):
        ga = 17.70 + k * 2.30
        gb = min(31.50, ga + 2.26)
        mg.box("CE_Soc_Rails", "frame_black", 2.58, 2.66, ga - 0.02, ga + 0.02, zd + 0.05, zd + 1.145)
        mg.box("CE_Soc_Rails", "glass_clear", 2.60, 2.62, ga + 0.03, gb - 0.03, zd + 0.06, zd + 1.14)
    mg.box("CE_Soc_Rails", "frame_black", 2.58, 2.66, 31.48, 31.52, zd + 0.05, zd + 1.145)

    # Iconic Industrial Steel-Beam Pergola w/ Warm Glowing String Lights (strictly tiered posts -> N-S girders -> E-W rafters = ZERO SAT!)
    for pu in (11.2, 16.0, 20.8):
        for pv in (20.0, 30.15):
            mg.box("CE_Soc_Pergola", "frame_black", pu - 0.08, pu + 0.08, pv - 0.08, pv + 0.08, zd + 0.05, zd + 3.112)
    for pu in (11.2, 16.0, 20.8):
        mg.box("CE_Soc_Pergola", "frame_black", pu - 0.075, pu + 0.075, 19.90, 30.25, zd + 3.120, zd + 3.275)
    for pv in (20.0, 23.4, 26.8, 30.15):
        mg.box("CE_Soc_Pergola", "frame_black", 11.08, 20.92, pv - 0.055, pv + 0.055, zd + 3.285, zd + 3.410)
        for lu in [12.0 + i * 1.4 for i in range(7)]:
            mg.cyl("CE_Soc_Pergola", "led_warm", lu, pv, zd + 3.04, zd + 3.16, 0.042, segs=8)

    # Horizontal Cedar Wood-Slat Privacy Screen + 3 Outdoor Flat-Screen TVs along North edge (v=30.60, official_gallery_11!)
    for sz in [zd + 0.15 + i * 0.14 for i in range(13)]:
        mg.box("CE_Soc_Screen", "cedar_deck", 11.2, 21.4, 30.56, 30.63, sz, sz + 0.08)
    for tvu in (13.0, 16.2, 19.4):
        mg.box("CE_Soc_Screen", "frame_black", tvu - 0.85, tvu + 0.85, 30.46, 30.52, zd + 1.05, zd + 2.02)
        mg.quad_uv("CE_Soc_Screen", "tex_tv", (tvu - 0.80, 30.445, zd + 1.10), (tvu + 0.80, 30.445, zd + 1.10),
                   (tvu + 0.80, 30.445, zd + 1.97), (tvu - 0.80, 30.445, zd + 1.97))

    # Long Concrete Linear Fire-Pit Table w/ Glowing Embers + Plush Royal-Blue Sectionals & Slatted Lime Adirondack Chairs!
    mg.box("CE_Soc_FirePit", "concrete", 13.6, 18.6, 25.0, 26.2, zd + 0.05, zd + 0.72)
    mg.box("CE_Soc_FirePit", "frame_black", 13.95, 18.25, 25.32, 25.88, zd + 0.724, zd + 0.745)
    mg.box("CE_Soc_FirePit", "fire_ember", 14.08, 18.12, 25.42, 25.78, zd + 0.750, zd + 0.79)
    # Cushioned Royal-Blue Outdoor Sectionals w/ 3 beveled seat cushions, back cushions, armrests & accent pillows!
    for su in (13.2, 16.2, 19.2):
        mg.box("CE_Soc_Furn", "frame_black", su - 1.16, su + 1.16, 28.90, 29.96, zd + 0.05, zd + 0.22)
        for ci in range(3):
            ca = su - 1.06 + ci * 0.71
            mg.cushion_box("CE_Soc_Furn", "outdoor_blue", ca, ca + 0.69, 28.90, 29.84, zd + 0.228, zd + 0.44, bevel=0.042)
            mg.cushion_box("CE_Soc_Furn", "outdoor_blue", ca + 0.01, ca + 0.68, 29.66, 29.94, zd + 0.448, zd + 0.88, bevel=0.045)
        mg.cushion_box("CE_Soc_Furn", "outdoor_blue", su - 1.16, su - 1.07, 28.92, 29.94, zd + 0.228, zd + 0.64, bevel=0.030)
        mg.cushion_box("CE_Soc_Furn", "outdoor_blue", su + 1.07, su + 1.16, 28.92, 29.94, zd + 0.228, zd + 0.64, bevel=0.030)
        mg.cushion_box("CE_Soc_Furn", "outdoor_orange", su - 1.00, su - 0.66, 29.38, 29.64, zd + 0.448, zd + 0.76, bevel=0.045)
        mg.cushion_box("CE_Soc_Furn", "outdoor_lime", su + 0.66, su + 1.00, 29.38, 29.64, zd + 0.448, zd + 0.76, bevel=0.045)
    # Reclined Slatted Lime-Green Adirondack Lounge Chairs + Rounded Cylindrical Gray Ottomans south of Fire Pit
    for cu in (13.6, 15.4, 17.2, 19.0):
        # Sloped Adirondack seat + reclined 30-deg slatted backrest + wide flat paddle armrests + angled legs
        mg.quad_3d("CE_Soc_Furn", "outdoor_lime", [
            (cu - 0.30, 22.84, zd + 0.26), (cu + 0.30, 22.84, zd + 0.26),
            (cu + 0.30, 23.48, zd + 0.38), (cu - 0.30, 23.48, zd + 0.38),
            (cu - 0.30, 22.84, zd + 0.31), (cu + 0.30, 22.84, zd + 0.31),
            (cu + 0.30, 23.48, zd + 0.43), (cu - 0.30, 23.48, zd + 0.43),
        ])
        for si in range(4):
            sx0 = cu - 0.26 + si * 0.14
            mg.quad_3d("CE_Soc_Furn", "outdoor_lime", [
                (sx0, 22.82, zd + 0.32), (sx0 + 0.10, 22.82, zd + 0.32),
                (sx0 + 0.10, 22.48, zd + 0.94), (sx0, 22.48, zd + 0.94),
                (sx0, 22.86, zd + 0.32), (sx0 + 0.10, 22.86, zd + 0.32),
                (sx0 + 0.10, 22.52, zd + 0.94), (sx0, 22.52, zd + 0.94),
            ])
        for ax in (cu - 0.35, cu + 0.35):
            mg.box("CE_Soc_Furn", "outdoor_lime", ax - 0.06, ax + 0.06, 22.70, 23.52, zd + 0.56, zd + 0.60)
            mg.tapered_limb("CE_Soc_Furn", "outdoor_lime", (ax, 23.42, zd + 0.05), (ax, 23.42, zd + 0.555), 0.028, 0.025, segs=6)
            mg.tapered_limb("CE_Soc_Furn", "outdoor_lime", (ax, 22.74, zd + 0.05), (ax, 22.84, zd + 0.555), 0.028, 0.025, segs=6)
    for pu, pv in [(14.6, 24.1), (16.4, 24.1), (18.2, 24.1)]:
        mg.oval_cyl("CE_Soc_Furn", "drywall_gray", pu, pv, zd + 0.05, zd + 0.43, 0.28, 0.28, segs=16, ru_top=0.26, rv_top=0.26)

    # Built-in Detailed Stainless BBQ Grill Bar + Orange & Teal Slatted Bar Stools (u=4.0..8.6, v=27.2..28.8, official_gallery_10!)
    mg.box("CE_Soc_BBQ", "wood_walnut", 4.0, 8.6, 27.4, 28.4, zd + 0.045, zd + 1.02)
    mg.box("CE_Soc_BBQ", "quartz", 3.92, 8.68, 27.30, 28.50, zd + 1.025, zd + 1.08)
    # Detailed stainless steel built-in BBQ grill: firebox, dark control fascia + 4 chrome knobs, sloped hood + chrome handle!
    mg.box("CE_Soc_BBQ", "stainless", 5.60, 7.00, 27.44, 28.36, zd + 1.085, zd + 1.24)
    mg.box("CE_Soc_BBQ", "frame_black", 5.66, 6.94, 27.40, 27.435, zd + 1.11, zd + 1.21)
    for ki in range(4):
        mg.cyl("CE_Soc_BBQ", "chrome", 5.82 + ki * 0.30, 27.38, zd + 1.14, zd + 1.18, 0.025, segs=8)
    mg.quad_3d("CE_Soc_BBQ", "stainless", [
        (5.60, 27.44, zd + 1.246), (7.00, 27.44, zd + 1.246), (7.00, 28.36, zd + 1.246), (5.60, 28.36, zd + 1.246),
        (5.64, 27.64, zd + 1.54), (6.96, 27.64, zd + 1.54), (6.96, 28.36, zd + 1.54), (5.64, 28.36, zd + 1.54),
    ])
    mg.tapered_limb("CE_Soc_BBQ", "chrome", (5.82, 27.46, zd + 1.36), (6.78, 27.46, zd + 1.36), 0.016, 0.016, segs=8)
    for bi, bu in enumerate([4.5, 5.4, 6.3, 7.2, 8.1]):
        bmat = "outdoor_orange" if bi % 2 == 0 else "outdoor_teal"
        mg.cushion_box("CE_Soc_BBQ", bmat, bu - 0.20, bu + 0.20, 26.60, 27.00, zd + 0.72, zd + 0.77, bevel=0.018)
        mg.box("CE_Soc_BBQ", bmat, bu - 0.19, bu + 0.19, 26.58, 26.63, zd + 0.88, zd + 1.02)
        for lx in (bu - 0.17, bu + 0.17):
            mg.tapered_limb("CE_Soc_BBQ", bmat, (lx, 26.62, zd + 0.045), (lx, 26.61, zd + 1.02), 0.014, 0.013, segs=6)
            mg.tapered_limb("CE_Soc_BBQ", bmat, (lx, 26.98, zd + 0.045), (lx, 26.96, zd + 0.718), 0.014, 0.013, segs=6)

    # Iconic Cornilleau Orange-Truss Blue Outdoor Ping-Pong Table w/ Slim Mesh Net & Paddles (official_gallery_10!)
    mg.box("CE_Soc_PingPong", "pingpong_top", 5.20, 7.94, 21.20, 22.72, zd + 0.74, zd + 0.785)
    mg.box("CE_Soc_PingPong", "pillow_white", 5.22, 7.92, 21.95, 21.97, zd + 0.788, zd + 0.793)  # crisp center court line
    # Slim translucent-feel dark mesh net (14 mm thin!) w/ white top tape & black edge posts
    mg.box("CE_Soc_PingPong", "net_mesh", 6.563, 6.577, 21.14, 22.78, zd + 0.792, zd + 0.920)
    mg.box("CE_Soc_PingPong", "pillow_white", 6.561, 6.579, 21.14, 22.78, zd + 0.924, zd + 0.946)
    for py in (21.13, 22.79):
        mg.cyl("CE_Soc_PingPong", "frame_black", 6.57, py, zd + 0.788, zd + 0.955, 0.014, segs=8)
    # 2 Ping-pong paddles & ball resting on blue deck
    mg.cyl("CE_Soc_PingPong", "bed_red", 5.65, 21.75, zd + 0.790, zd + 0.806, 0.085, segs=12)
    mg.box("CE_Soc_PingPong", "wood_oak", 5.52, 5.60, 21.73, 21.77, zd + 0.790, zd + 0.804)
    mg.cyl("CE_Soc_PingPong", "frame_black", 7.42, 22.22, zd + 0.790, zd + 0.806, 0.085, segs=12)
    mg.box("CE_Soc_PingPong", "wood_oak", 7.47, 7.55, 22.20, 22.24, zd + 0.790, zd + 0.804)
    # Signature angled Cornilleau orange V-truss base legs
    mg.box("CE_Soc_PingPong", "outdoor_orange", 5.45, 7.69, 21.46, 21.54, zd + 0.045, zd + 0.105)
    mg.box("CE_Soc_PingPong", "outdoor_orange", 5.45, 7.69, 22.38, 22.46, zd + 0.045, zd + 0.105)
    for ly in (21.50, 22.42):
        mg.tapered_limb("CE_Soc_PingPong", "outdoor_orange", (5.52, ly, zd + 0.11), (6.15, ly, zd + 0.735), 0.028, 0.026, segs=6)
        mg.tapered_limb("CE_Soc_PingPong", "outdoor_orange", (6.57, ly, zd + 0.11), (5.85, ly, zd + 0.735), 0.028, 0.026, segs=6)
        mg.tapered_limb("CE_Soc_PingPong", "outdoor_orange", (6.57, ly, zd + 0.11), (7.29, ly, zd + 0.735), 0.028, 0.026, segs=6)
        mg.tapered_limb("CE_Soc_PingPong", "outdoor_orange", (7.62, ly, zd + 0.11), (6.99, ly, zd + 0.735), 0.028, 0.026, segs=6)


# ---------------------------------------------------------------------------
# PART 3: COMPLETE 11-LEVEL WALKABLE INTERIORS (L1..L11)
#         Matched 1:1 to Official Campus Edge Photos (official_gallery_01..18)
# ---------------------------------------------------------------------------
def add_cased_door(mg, obj, axis, coord, pos, zf, side=1, open_leaf=False):
    """3-sided dark walnut casing + espresso door leaf + chrome/brass lever handle (0 SAT!).
    axis='u': wall at u=coord, door centered at v=pos (thickness +/-0.075).
    axis='v': wall at v=coord, door centered at u=pos.
    """
    hw = 0.45
    h_dr = 2.12
    if axis == "u":
        mg.box(obj, "wood_walnut", coord - 0.088, coord + 0.088, pos - hw - 0.07, pos - hw, zf + 0.004, zf + h_dr + 0.07)
        mg.box(obj, "wood_walnut", coord - 0.088, coord + 0.088, pos + hw, pos + hw + 0.07, zf + 0.004, zf + h_dr + 0.07)
        mg.box(obj, "wood_walnut", coord - 0.088, coord + 0.088, pos - hw + 0.004, pos + hw - 0.004, zf + h_dr + 0.004, zf + h_dr + 0.07)
        if not open_leaf:
            mg.box(obj, "door_dark", coord - 0.022, coord + 0.022, pos - hw + 0.008, pos + hw - 0.008, zf + 0.012, zf + h_dr - 0.004)
            hx0 = coord + (0.032 if side > 0 else -0.068)
            mg.box(obj, "brass", hx0, hx0 + 0.036, pos + 0.28, pos + 0.39, zf + 0.96, zf + 1.00)
            px = coord + (0.096 if side > 0 else -0.108)
            mg.box(obj, "frame_black", px, px + 0.012, pos + hw + 0.11, pos + hw + 0.27, zf + 1.46, zf + 1.61)
            px2 = coord + (0.110 if side > 0 else -0.118)
            mg.box(obj, "brass", px2, px2 + 0.008, pos + hw + 0.13, pos + hw + 0.25, zf + 1.48, zf + 1.59)
    else:
        mg.box(obj, "wood_walnut", pos - hw - 0.07, pos - hw, coord - 0.088, coord + 0.088, zf + 0.004, zf + h_dr + 0.07)
        mg.box(obj, "wood_walnut", pos + hw, pos + hw + 0.07, coord - 0.088, coord + 0.088, zf + 0.004, zf + h_dr + 0.07)
        mg.box(obj, "wood_walnut", pos - hw + 0.004, pos + hw - 0.004, coord - 0.088, coord + 0.088, zf + h_dr + 0.004, zf + h_dr + 0.07)
        if not open_leaf:
            mg.box(obj, "door_dark", pos - hw + 0.008, pos + hw - 0.008, coord - 0.022, coord + 0.022, zf + 0.012, zf + h_dr - 0.004)
            hy0 = coord + (0.032 if side > 0 else -0.068)
            mg.box(obj, "brass", pos + 0.28, pos + 0.39, hy0, hy0 + 0.036, zf + 0.96, zf + 1.00)
            py = coord + (0.096 if side > 0 else -0.108)
            mg.box(obj, "frame_black", pos + hw + 0.11, pos + hw + 0.27, py, py + 0.012, zf + 1.46, zf + 1.61)
            py2 = coord + (0.110 if side > 0 else -0.118)
            mg.box(obj, "brass", pos + hw + 0.13, pos + hw + 0.25, py2, py2 + 0.008, zf + 1.48, zf + 1.59)


def add_partition_with_door(mg, obj, axis, coord, a0, a1, zf, zc, door_pos, side=1, open_leaf=False, baseboard_side=0):
    """Full-height seamless drywall partition cleanly joined 2 mm clear of walnut casing jambs & header (0 SAT, 0 dark seam cracks!)."""
    hw = 0.45
    h_dr = 2.12
    da, db = door_pos - hw - 0.072, door_pos + hw + 0.072
    if axis == "u":
        if da - a0 > 0.05:
            mg.box(obj, "drywall", coord - 0.07, coord + 0.07, a0, da, zf + 0.022, zc)
            if baseboard_side != 0 and da - a0 > 0.16:
                bu0 = coord + (0.078 if baseboard_side > 0 else -0.098)
                mg.box(obj, "wood_walnut", bu0, bu0 + 0.020, a0 + 0.02, da - 0.01, zf + 0.024, zf + 0.145)
        if a1 - db > 0.05:
            mg.box(obj, "drywall", coord - 0.07, coord + 0.07, db, a1, zf + 0.022, zc)
            if baseboard_side != 0 and a1 - db > 0.16:
                bu0 = coord + (0.078 if baseboard_side > 0 else -0.098)
                mg.box(obj, "wood_walnut", bu0, bu0 + 0.020, db + 0.01, a1 - 0.02, zf + 0.024, zf + 0.145)
        mg.box(obj, "drywall", coord - 0.07, coord + 0.07, da + 0.002, db - 0.002, zf + h_dr + 0.072, zc)
    else:
        if da - a0 > 0.05:
            mg.box(obj, "drywall", a0, da, coord - 0.07, coord + 0.07, zf + 0.022, zc)
        if a1 - db > 0.05:
            mg.box(obj, "drywall", db, a1, coord - 0.07, coord + 0.07, zf + 0.022, zc)
        mg.box(obj, "drywall", da + 0.002, db - 0.002, coord - 0.07, coord + 0.07, zf + h_dr + 0.072, zc)
    add_cased_door(mg, obj, axis, coord, door_pos, zf + 0.018, side=side, open_leaf=open_leaf)


def add_swivel_chair(mg, obj, uc, vc, zf, ang_deg=0.0):
    """Ergonomic executive desk chair w/ 5-star chrome caster base, contoured cushioned seat, tilted ribbed backrest & armrests (official_gallery_15!)."""
    ang = math.radians(ang_deg)
    ca0, sa0 = math.cos(ang), math.sin(ang)

    def lpt(du, dv, dz):
        return (uc + du * ca0 - dv * sa0, vc + du * sa0 + dv * ca0, zf + dz)

    mg.cyl(obj, "chrome", uc, vc, zf + 0.08, zf + 0.435, 0.024, segs=12)
    mg.cyl(obj, "frame_black", uc, vc, zf + 0.39, zf + 0.435, 0.055, segs=10)
    for k in range(5):
        a = ang_deg + k * 72.0
        ar = math.radians(a)
        ca, sa = math.cos(ar), math.sin(ar)
        mg.tapered_limb(obj, "chrome", (uc + 0.02 * ca, vc + 0.02 * sa, zf + 0.085),
                        (uc + 0.27 * ca, vc + 0.27 * sa, zf + 0.052), 0.018, 0.014, segs=6)
        mg.cyl(obj, "frame_black", uc + 0.27 * ca, vc + 0.27 * sa, zf + 0.004, zf + 0.044, 0.022, segs=8)
    # Contoured seat + reclined ribbed leather backrest + chrome loop armrests
    mg.box_rot(obj, "sofa_charcoal", uc, vc, zf + 0.440, zf + 0.505, ang_deg, -0.24, 0.24, -0.22, 0.22)
    mg.quad_3d(obj, "sofa_charcoal", [
        lpt(-0.22, -0.19, 0.51), lpt(0.22, -0.19, 0.51), lpt(0.22, -0.14, 0.51), lpt(-0.22, -0.14, 0.51),
        lpt(-0.21, -0.27, 0.96), lpt(0.21, -0.27, 0.96), lpt(0.21, -0.22, 0.96), lpt(-0.21, -0.22, 0.96),
    ])
    for sx in (-0.24, 0.24):
        mg.tapered_limb(obj, "chrome", lpt(sx, -0.14, 0.48), lpt(sx, -0.14, 0.68), 0.012, 0.012, segs=6)
        mg.tapered_limb(obj, "chrome", lpt(sx, 0.14, 0.48), lpt(sx, 0.14, 0.68), 0.012, 0.012, segs=6)
        mg.tapered_limb(obj, "frame_black", lpt(sx, -0.16, 0.685), lpt(sx, 0.16, 0.685), 0.018, 0.018, segs=6)


def add_recessed_bath_vanity(mg, obj, uc, vc, zf, wall_dir="-V"):
    """Light-oak bathroom vanity w/ quartz top, TRUE 3D HOLLOW PURE-WHITE PORCELAIN SINK, gooseneck chrome faucet & framed mirror."""
    ang = {"-V": 0.0, "+V": 180.0, "+U": 90.0, "-U": -90.0}[wall_dir]
    ar = math.radians(ang)
    ca0, sa0 = math.cos(ar), math.sin(ar)

    def lpt(du, dv, dz):
        return (uc + du * ca0 - dv * sa0, vc + du * sa0 + dv * ca0, zf + dz)

    # Cabinet body split cleanly BELOW & BESIDE recessed porcelain sink cutout (seamless flush front & sides!)
    mg.box_rot(obj, "wood_oak", uc, vc, zf + 0.006, zf + 0.66, ang, -0.58, 0.58, -0.26, 0.24)
    mg.box_rot(obj, "wood_oak", uc, vc, zf + 0.662, zf + 0.820, ang, -0.58, -0.238, -0.26, 0.24)
    mg.box_rot(obj, "wood_oak", uc, vc, zf + 0.662, zf + 0.820, ang, 0.238, 0.58, -0.26, 0.24)
    mg.box_rot(obj, "wood_oak", uc, vc, zf + 0.662, zf + 0.820, ang, -0.237, 0.237, 0.162, 0.24)
    mg.box_rot(obj, "chrome", uc, vc, zf + 0.46, zf + 0.66, ang, -0.06, -0.04, 0.248, 0.278)
    mg.box_rot(obj, "chrome", uc, vc, zf + 0.46, zf + 0.66, ang, 0.04, 0.06, 0.248, 0.278)
    # MONOLITHIC SEAMLESS QUARTZ COUNTERTOP RING strictly surrounding recessed sink cutout (ZERO countertop crack seams!)
    bm_q = mg._get(obj, "quartz")
    zb_q, zt_q = zf + 0.822, zf + 0.865
    outer_uv = [(-0.60, -0.28), (0.60, -0.28), (0.60, 0.28), (-0.60, 0.28)]
    inner_uv = [(-0.235, -0.15), (0.235, -0.15), (0.235, 0.16), (-0.235, 0.16)]
    ob = [bm_q.verts.new(uvz(*lpt(x, y, zb_q - zf))) for x, y in outer_uv]
    ot = [bm_q.verts.new(uvz(*lpt(x, y, zt_q - zf))) for x, y in outer_uv]
    ib = [bm_q.verts.new(uvz(*lpt(x, y, zb_q - zf))) for x, y in inner_uv]
    it = [bm_q.verts.new(uvz(*lpt(x, y, zt_q - zf))) for x, y in inner_uv]
    for i in range(4):
        j = (i + 1) % 4
        bm_q.faces.new([ot[i], ot[j], it[j], it[i]])  # continuous mitered top surface
        bm_q.faces.new([ob[j], ob[i], ib[i], ib[j]])  # continuous bottom surface
        bm_q.faces.new([ob[i], ob[j], ot[j], ot[i]])  # outer rim
        bm_q.faces.new([ib[j], ib[i], it[i], it[j]])  # inner sink cutout rim
    # Recessed pure-white porcelain basin floor, 4 inner walls & chrome drain!
    mg.box_rot(obj, "porcelain", uc, vc, zf + 0.675, zf + 0.70, ang, -0.23, 0.23, -0.145, 0.155)
    mg.box_rot(obj, "porcelain", uc, vc, zf + 0.704, zf + 0.820, ang, -0.23, -0.205, -0.145, 0.155)
    mg.box_rot(obj, "porcelain", uc, vc, zf + 0.704, zf + 0.820, ang, 0.205, 0.23, -0.145, 0.155)
    mg.box_rot(obj, "porcelain", uc, vc, zf + 0.704, zf + 0.820, ang, -0.203, 0.203, -0.145, -0.125)
    mg.box_rot(obj, "porcelain", uc, vc, zf + 0.704, zf + 0.820, ang, -0.203, 0.203, 0.135, 0.155)
    mg.cyl(obj, "chrome", uc, vc, zf + 0.704, zf + 0.712, 0.032, segs=12)
    # Backsplash, curved gooseneck chrome faucet, soap bottle, walnut-framed mirror & vanity light bar
    mg.box_rot(obj, "quartz", uc, vc, zf + 0.872, zf + 0.96, ang, -0.60, 0.60, -0.28, -0.25)
    mg.tapered_limb(obj, "chrome", lpt(0.0, -0.20, 0.87), lpt(0.0, -0.20, 1.03), 0.018, 0.014, segs=8)
    mg.tapered_limb(obj, "chrome", lpt(0.0, -0.20, 1.03), lpt(0.0, -0.11, 1.06), 0.013, 0.012, segs=8)
    mg.tapered_limb(obj, "chrome", lpt(0.0, -0.11, 1.06), lpt(0.0, -0.05, 0.99), 0.012, 0.011, segs=8)
    p_soap = lpt(0.36, -0.06, 0.87)
    mg.cyl(obj, "pot_ceramic", p_soap[0], p_soap[1], p_soap[2], p_soap[2] + 0.14, 0.034, segs=10)
    mg.box_rot(obj, "wood_walnut", uc, vc, zf + 1.12, zf + 2.02, ang, -0.52, 0.52, -0.28, -0.24)
    mg.box_rot(obj, "mirror", uc, vc, zf + 1.16, zf + 1.98, ang, -0.48, 0.48, -0.232, -0.218)
    mg.box_rot(obj, "led_white", uc, vc, zf + 2.06, zf + 2.16, ang, -0.36, 0.36, -0.26, -0.16)


def add_toilet(mg, obj, uc, vc, zf, face_dir="+V"):
    """Sculpted rounded two-piece ceramic toilet w/ tapered pedestal, 16-seg oval bowl, rounded seat/lid, tank & chrome flush lever (0 SAT!)."""
    ang = {"+V": 0.0, "-V": 180.0, "-U": 90.0, "+U": -90.0}[face_dir]
    ar = math.radians(ang)
    ca, sa = math.cos(ar), math.sin(ar)

    def lpt(du, dv):
        return (uc + du * ca - dv * sa, vc + du * sa + dv * ca)

    # Tapered rounded porcelain pedestal foot + sculpted oval bowl + rounded toilet seat & closed lid
    pb = lpt(0.0, 0.05)
    mg.oval_cyl(obj, "porcelain", pb[0], pb[1], zf + 0.005, zf + 0.24, 0.135, 0.175, segs=16, ru_top=0.115, rv_top=0.145, ang_deg=ang)
    pbowl = lpt(0.0, 0.09)
    mg.oval_cyl(obj, "porcelain", pbowl[0], pbowl[1], zf + 0.242, zf + 0.405, 0.130, 0.165, segs=16, ru_top=0.190, rv_top=0.245, ang_deg=ang)
    mg.oval_cyl(obj, "porcelain", pbowl[0], pbowl[1], zf + 0.408, zf + 0.440, 0.184, 0.238, segs=16, ru_top=0.176, rv_top=0.228, ang_deg=ang)
    # Contoured porcelain cistern tank + beveled lid + chrome flush handle on left side
    mg.box_rot(obj, "porcelain", uc, vc, zf + 0.37, zf + 0.77, ang, -0.20, 0.20, -0.30, -0.13)
    mg.box_rot(obj, "porcelain", uc, vc, zf + 0.774, zf + 0.805, ang, -0.215, 0.215, -0.31, -0.12)
    mg.box_rot(obj, "chrome", uc, vc, zf + 0.70, zf + 0.725, ang, -0.235, -0.202, -0.175, -0.155)


def add_potted_plant(mg, obj, uc, vc, zf, scale=1.0, seed=0):
    """Ceramic floor planter pot + mulch + leafy fiddle-leaf/ornamental indoor plant (zero spheres, zero SAT!)."""
    mg.oval_cyl(obj, "pot_ceramic", uc, vc, zf + 0.004, zf + 0.42 * scale, 0.18 * scale, 0.18 * scale, segs=14,
                ru_top=0.22 * scale, rv_top=0.22 * scale)
    mg.cyl(obj, "mulch", uc, vc, zf + 0.425 * scale, zf + 0.445 * scale, 0.19 * scale, segs=12)
    mg.tapered_limb(obj, "bark", (uc, vc, zf + 0.44 * scale), (uc, vc, zf + 0.92 * scale), 0.022 * scale, 0.012 * scale, segs=6)
    mg.leafy_shrub(obj, uc, vc, zf + 0.68 * scale, scale=1.15 * scale, seed=seed)


def build_stairwells_and_elevators(mg):
    """Twin 4-sided enclosed fire-rated switchback stairwells (S_South & S_North) rising L1 -> L11
    with closed risers, smooth full-width sloped concrete waist soffits, anchored black-steel handrails & LED lights,
    plus twin high-speed stainless elevator banks across ALL 11 levels!"""
    for tag, u0, u1, v0, v1 in [
        ("S_South", 23.25, 29.55, 10.12, 14.08),
        ("S_North", 23.25, 29.55, 73.52, 77.48),
    ]:
        obj = f"CE_Stair_{tag}"
        # 4-sided stairwell fire-wall enclosure rising cleanly from z=0.04 (above L1 floor finishes -> 0 SAT!)
        mg.box(obj, "drywall", u0 - 0.12, u0, v0 - 0.08, v1 + 0.08, 0.040, Z_ROOF - 0.22)
        mg.box(obj, "drywall", u0 + 0.01, u1 - 0.01, v0 - 0.12, v0, 0.040, Z_ROOF - 0.22)
        mg.box(obj, "drywall", u0 + 0.01, u1 - 0.01, v1, v1 + 0.12, 0.040, Z_ROOF - 0.22)
        vm = 0.5 * (v0 + v1)
        uf0, uf1 = u0 + 1.35, u1 - 1.45
        for fi in range(len(FLOOR_Z)):
            zf = FLOOR_Z[fi]
            zc = (FLOOR_Z[fi + 1] - SLAB_T - 0.006) if fi + 1 < len(FLOOR_Z) else (Z_ROOF - 0.225)
            # East fire-wall w/ cased door opening onto corridor (starts above L1 carpet 0.040 on fi==0 -> 0 SAT!)
            add_partition_with_door(mg, obj, "u", u1 + 0.04, v0 + 0.01, v1 - 0.01, zf + (0.020 if fi == 0 else 0.0), zc, v0 + 0.95, side=1, open_leaf=(fi in (0, 3)))
            # Stairwell floor landing at East end (skip fi==0 -> ground slab IS landing; 0 SAT!) + landing ceiling LED clear of handrails!
            if fi > 0:
                mg.box(obj, "concrete", uf1 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, zf - 0.18, zf)
            mg.box(obj, "led_white", u1 - 1.10, u1 - 0.30, vm - 0.42, vm + 0.42, zc - 0.03, zc - 0.005)
            if fi + 1 >= len(FLOOR_Z):
                continue
            zt = FLOOR_Z[fi + 1]
            zm = 0.5 * (zf + zt)
            # Mid-landing at West end (u0..uf0-0.02)
            mg.box(obj, "concrete", u0 + 0.02, uf0 - 0.02, v0 + 0.02, v1 - 0.02, zm - 0.18, zm)
            # Flight 1 (South half: East -> West) & Flight 2 (North half: West -> East)
            for fl_v0, fl_v1, ua, ub, za, zb, rail_v, wall_v in [
                (v0 + 0.06, vm - 0.10, uf1, uf0, zf, zm, vm - 0.14, v0 + 0.10),
                (vm + 0.10, v1 - 0.06, uf0, uf1, zm, zt, vm + 0.14, v1 - 0.10),
            ]:
                # Monolithic full-width smooth sloped concrete waist soffit (ZERO underside stepped seam stripes!)
                sgn = 1.0 if ub > ua else -1.0
                ua_w, ub_w = ua + sgn * 0.025, ub - sgn * 0.025
                if ub < ua:
                    pts8 = [
                        (ub_w, fl_v0, zb - 0.22), (ua_w, fl_v0, za - 0.22), (ua_w, fl_v1, za - 0.22), (ub_w, fl_v1, zb - 0.22),
                        (ub_w, fl_v0, zb - 0.04), (ua_w, fl_v0, za - 0.04), (ua_w, fl_v1, za - 0.04), (ub_w, fl_v1, zb - 0.04),
                    ]
                else:
                    pts8 = [
                        (ua_w, fl_v0, za - 0.22), (ub_w, fl_v0, zb - 0.22), (ub_w, fl_v1, zb - 0.22), (ua_w, fl_v1, za - 0.22),
                        (ua_w, fl_v0, za - 0.04), (ub_w, fl_v0, zb - 0.04), (ub_w, fl_v1, zb - 0.04), (ua_w, fl_v1, za - 0.04),
                    ]
                mg.quad_3d(obj, "concrete", pts8)
                n_st = 9
                for si in range(n_st):
                    t0, t1 = si / n_st, (si + 1) / n_st
                    sa, sb = ua + t0 * (ub - ua), ua + t1 * (ub - ua)
                    sz0 = za + t0 * (zb - za)
                    sz1 = za + t1 * (zb - za)
                    u_lo, u_hi = min(sa, sb) + 0.008, max(sa, sb) - 0.008
                    # Seated cleanly ABOVE waist soffit & 10 mm inset from flight side edges -> 0 underside bleed, 0 SAT!
                    mg.box(obj, "concrete", u_lo, u_hi, fl_v0 + 0.010, fl_v1 - 0.010, sz0 - 0.030, sz1)
                # Bilateral sloped black-steel handrails terminating EXACTLY onto first & last newel posts (ZERO mid-air cantilever!)
                t_a, t_b = 0.5 / n_st, (n_st - 0.5) / n_st
                ua_r, ub_r = ua + t_a * (ub - ua), ua + t_b * (ub - ua)
                za_r, zb_r = za + t_a * (zb - za), za + t_b * (zb - za)
                for rv in (rail_v, wall_v):
                    if ub < ua:
                        rp = [(ub_r - 0.018, rv - 0.02, zb_r + 0.90), (ua_r + 0.018, rv - 0.02, za_r + 0.90),
                              (ua_r + 0.018, rv + 0.02, za_r + 0.90), (ub_r - 0.018, rv + 0.02, zb_r + 0.90),
                              (ub_r - 0.018, rv - 0.02, zb_r + 0.95), (ua_r + 0.018, rv - 0.02, za_r + 0.95),
                              (ua_r + 0.018, rv + 0.02, za_r + 0.95), (ub_r - 0.018, rv + 0.02, zb_r + 0.95)]
                    else:
                        rp = [(ua_r - 0.018, rv - 0.02, za_r + 0.90), (ub_r + 0.018, rv - 0.02, zb_r + 0.90),
                              (ub_r + 0.018, rv + 0.02, zb_r + 0.90), (ua_r - 0.018, rv + 0.02, za_r + 0.90),
                              (ua_r - 0.018, rv - 0.02, za_r + 0.95), (ub_r + 0.018, rv - 0.02, zb_r + 0.95),
                              (ub_r + 0.018, rv + 0.02, zb_r + 0.95), (ua_r - 0.018, rv + 0.02, za_r + 0.95)]
                    mg.quad_3d(obj, "frame_black", rp)
                # Anchored newel posts + balusters centered cleanly ON TOP of each step tread (ZERO riser SAT!)
                for bi in range(n_st):
                    t_mid = (bi + 0.5) / n_st
                    bu = ua + t_mid * (ub - ua)
                    bz_tread = za + ((bi + 1) / n_st) * (zb - za)
                    bz_rail = za + t_mid * (zb - za) + 0.892
                    hw_p = 0.018 if bi in (0, n_st - 1) else 0.012
                    mg.box(obj, "frame_black", bu - hw_p, bu + hw_p, rail_v - hw_p, rail_v + hw_p, bz_tread + 0.012, bz_rail)

    # Twin High-Speed Stainless Elevator Shaft & Doors on ALL 11 Floors (starts above floor finish -> 0 SAT!)
    mg.box("CE_Elevators", "drywall", 26.20, 29.58, 41.20, 46.80, 0.040, Z_ROOF - 0.22)
    for fi, zf in enumerate(FLOOR_Z):
        for ev in (42.6, 45.4):
            mg.box("CE_Elevators", "stainless", 29.588, 29.628, ev - 0.65, ev - 0.01, zf + 0.038, zf + 2.18)
            mg.box("CE_Elevators", "stainless", 29.588, 29.628, ev + 0.01, ev + 0.65, zf + 0.038, zf + 2.18)
            mg.box("CE_Elevators", "frame_black", 29.582, 29.635, ev - 0.72, ev + 0.72, zf + 2.185, zf + 2.28)
            mg.box("CE_Elevators", "led_gold", 29.638, 29.650, ev - 0.14, ev + 0.14, zf + 2.20, zf + 2.26)
        mg.box("CE_Elevators", "stainless", 29.585, 29.615, 43.92, 44.08, zf + 1.05, zf + 1.28)


def build_floor1_amenities(mg):
    """Level 1 (Z = 0.00..3.30 m):
    - Main Pierce St. Leasing Lobby & Parcel Mailroom (u=2.9..29.6, v=47.5..64.5)
    - 24-Hour Fitness Center w/ Angular Yellow-Gold Ceiling LED Strips, Columns, Mirror Wall,
      Treadmills, Strength Machines, Dumbbells + Yoga Studio & Cedar Sauna (v=29.0..47.3, official_gallery_12!)
    - Ground-Floor Walk-Up Townhomes (v=0.8..28.8 & v=64.8..89.5) + East Spine Resident Bike Room & Lounge!"""
    zf = 0.00
    zc = FLOOR_Z[1] - SLAB_T - 0.006  # 3.294 m
    obj = "CE_Int_L1"

    # Finish floors across full L1 interior (strictly non-overlapping!)
    mg.box(obj, "flr_checker", 2.90, 29.60, 47.45, 64.55, 0.004, 0.018)    # Main Lobby
    mg.box(obj, "flr_gym", 2.90, 29.60, 29.00, 47.42, 0.004, 0.018)        # 24-Hr Fitness Center
    mg.box(obj, "flr_oak", 2.90, 29.60, 6.60, 28.96, 0.004, 0.018)         # South Townhomes
    mg.box(obj, "flr_oak", 6.56, 33.44, 0.74, 6.58, 0.004, 0.018)          # South Wood St. Townhomes
    mg.box(obj, "flr_oak", 2.90, 29.60, 64.58, 74.60, 0.004, 0.018)        # North Townhomes
    mg.box(obj, "flr_oak", 29.64, 39.65, 6.60, 74.60, 0.004, 0.018)        # East Spine Corridor & Units
    mg.box(obj, "carpet_corr", 29.64, 32.10, 6.60, 74.60, 0.020, 0.032)    # L1 Spine Corridor

    # Major L1 Demising Partitions (with cased doorways -> 100% walkable!)
    add_partition_with_door(mg, obj, "v", 47.44, 2.90, 26.15, zf, zc, 16.0, side=1, open_leaf=True)
    add_partition_with_door(mg, obj, "v", 29.00, 2.90, 29.55, zf, zc, 22.0, side=1)
    add_partition_with_door(mg, obj, "v", 64.56, 2.90, 29.55, zf, zc, 22.0, side=-1)

    # --- A. MAIN LEASING LOBBY (u=2.9..29.5, v=47.5..64.5) ---
    # Reception desk w/ dual monitors, warm desk lamp & 2 staff swivel chairs + glowing "CAMPUS EDGE ON PIERCE" branding wall
    mg.box(obj, "wood_walnut", 11.4, 12.2, 53.0, 59.0, 0.02, 1.04)
    mg.box(obj, "quartz", 11.30, 12.30, 52.90, 59.10, 1.045, 1.10)
    for mv in (54.4, 57.6):
        mg.box(obj, "frame_black", 11.68, 11.74, mv - 0.30, mv + 0.30, 1.18, 1.54)
        mg.box(obj, "gym_screen", 11.745, 11.755, mv - 0.27, mv + 0.27, 1.21, 1.51)
        mg.cyl(obj, "chrome", 11.72, mv, 1.105, 1.18, 0.022, segs=8)
        add_swivel_chair(mg, obj, 12.95, mv, 0.020, ang_deg=90.0)
    mg.cyl(obj, "brass", 11.80, 56.0, 1.105, 1.44, 0.016, segs=8)
    mg.oval_cyl(obj, "lamp_shade", 11.80, 56.0, 1.40, 1.62, 0.14, 0.14, segs=14, ru_top=0.10, rv_top=0.10)
    mg.box(obj, "wood_walnut", 14.4, 14.65, 52.4, 59.6, 0.02, zc)
    mg.quad_uv(obj, "tex_lobby", (14.38, 58.8, 1.25), (14.38, 53.2, 1.25), (14.38, 53.2, 2.85), (14.38, 58.8, 2.85))
    # Lush indoor ceramic-potted plants flanking the walnut branding wall
    add_potted_plant(mg, obj, 13.7, 51.4, 0.020, scale=1.25, seed=1)
    add_potted_plant(mg, obj, 13.7, 60.6, 0.020, scale=1.25, seed=2)
    # Lobby Lounge Seating Group (plush smooth-rounded tufted brown velvet sofas, cognac accent chair & grounded woven rug!)
    mg.rug_pad(obj, "tex_rug", 5.0, 10.0, 50.8, 59.2, 0.019, 0.027)
    # Framed architectural Purdue & modern art gallery along bare North Lobby wall (v=64.42) & East background wall (u=29.50)
    mg.box(obj, "wood_walnut", 4.6, 12.6, 64.42, 64.46, 0.15, 1.10)   # warm walnut lower wall paneling on bare left Lobby wall
    for au, amat in [(6.2, "tex_art_purdue"), (8.6, "tex_art_geo"), (11.0, "tex_art_purdue")]:
        mg.box(obj, "frame_black", au - 0.85, au + 0.85, 64.42, 64.46, 1.32, 2.38)
        mg.quad_uv(obj, amat, (au + 0.80, 64.406, 1.37), (au - 0.80, 64.406, 1.37), (au - 0.80, 64.406, 2.33), (au + 0.80, 64.406, 2.33))
    for av, amat in [(51.6, "tex_art_geo"), (58.8, "tex_art_purdue")]:
        mg.box(obj, "frame_black", 29.48, 29.52, av - 0.85, av + 0.85, 1.28, 2.34)
        mg.quad_uv(obj, amat, (29.466, av + 0.80, 1.33), (29.466, av - 0.80, 1.33), (29.466, av - 0.80, 2.29), (29.466, av + 0.80, 2.29))
    for sv in (52.4, 57.6):
        for lx in (6.30, 8.70):
            for ly in (sv - 0.42, sv + 0.42):
                mg.cyl(obj, "wood_walnut", lx, ly, 0.038, 0.14, 0.022, segs=8)
        mg.box(obj, "sofa_brown", 6.20, 8.80, sv - 0.48, sv + 0.48, 0.145, 0.28)
        for ci in range(3):
            ca = 6.38 + ci * 0.75
            mg.cushion_box(obj, "sofa_brown", ca, ca + 0.73, sv - 0.44, sv + 0.44, 0.286, 0.45, bevel=0.042)
            mg.cushion_box(obj, "sofa_brown", ca + 0.01, ca + 0.72, sv + (0.28 if sv > 55 else -0.48), sv + (0.48 if sv > 55 else -0.28), 0.456, 0.88, bevel=0.046)
        mg.cushion_box(obj, "sofa_brown", 6.16, 6.36, sv - 0.48, sv + 0.48, 0.286, 0.66, bevel=0.040)
        mg.cushion_box(obj, "sofa_brown", 8.64, 8.84, sv - 0.48, sv + 0.48, 0.286, 0.66, bevel=0.040)
        mg.cushion_box(obj, "pillow_teal", 6.42, 6.78, sv + (0.08 if sv > 55 else -0.26), sv + (0.26 if sv > 55 else -0.08), 0.456, 0.76, bevel=0.048)
        mg.cushion_box(obj, "pillow_teal", 8.22, 8.58, sv + (0.08 if sv > 55 else -0.26), sv + (0.26 if sv > 55 else -0.08), 0.456, 0.76, bevel=0.048)
    # Sculpted cognac leather accent armchair at West end of lobby lounge + oak coffee table w/ tray & books
    for lx in (5.20, 5.84):
        for ly in (54.62, 55.38):
            mg.cyl(obj, "wood_walnut", lx, ly, 0.038, 0.15, 0.022, segs=10)
    mg.cushion_box(obj, "sofa_cognac", 5.12, 5.92, 54.56, 55.44, 0.156, 0.44, bevel=0.042)
    mg.cushion_box(obj, "sofa_cognac", 5.10, 5.34, 54.70, 55.30, 0.448, 0.86, bevel=0.046)
    mg.cushion_box(obj, "sofa_cognac", 5.12, 5.92, 54.52, 54.68, 0.448, 0.66, bevel=0.036)
    mg.cushion_box(obj, "sofa_cognac", 5.12, 5.92, 55.32, 55.48, 0.448, 0.66, bevel=0.036)
    mg.box(obj, "wood_oak", 6.8, 8.2, 54.4, 55.6, 0.38, 0.43)
    mg.box(obj, "bed_navy", 7.10, 7.52, 54.78, 55.12, 0.435, 0.475)
    mg.box(obj, "bed_throw", 7.14, 7.48, 54.82, 55.08, 0.480, 0.512)
    mg.cyl(obj, "pot_ceramic", 7.82, 55.02, 0.435, 0.55, 0.08, segs=12)
    mg.leafy_shrub(obj, 7.82, 55.02, 0.54, scale=0.42, seed=9)
    for lx in (6.9, 8.1):
        for ly in (54.5, 55.5):
            mg.cyl(obj, "frame_black", lx, ly, 0.038, 0.378, 0.018, segs=8)
    # East Lobby waiting credenza, lounge bench & framed Purdue art (fills right side of int_06 cleanly!)
    mg.box(obj, "wood_walnut", 18.0, 23.2, 48.05, 48.62, 0.14, 0.78)
    for lx in (18.2, 23.0):
        for ly in (48.14, 48.54):
            mg.cyl(obj, "frame_black", lx, ly, 0.022, 0.138, 0.020, segs=8)
    mg.box(obj, "frame_black", 18.8, 20.3, 47.62, 47.66, 1.25, 2.25)
    mg.quad_uv(obj, "tex_art_purdue", (18.86, 47.674, 1.30), (20.24, 47.674, 1.30), (20.24, 47.674, 2.20), (18.86, 47.674, 2.20))
    mg.box(obj, "frame_black", 20.9, 22.4, 47.62, 47.66, 1.25, 2.25)
    mg.quad_uv(obj, "tex_art_geo", (20.96, 47.674, 1.30), (22.34, 47.674, 1.30), (22.34, 47.674, 2.20), (20.96, 47.674, 2.20))
    mg.cushion_box(obj, "sofa_cognac", 18.6, 22.6, 54.8, 55.8, 0.22, 0.46, bevel=0.045)
    for lx in (18.8, 22.4):
        for ly in (54.92, 55.68):
            mg.cyl(obj, "wood_walnut", lx, ly, 0.022, 0.218, 0.024, segs=8)
    # Amazon Parcel Lockers & Mailboxes along North Lobby Wall (v=63.6)
    for pi, pu in enumerate([16.5, 18.2, 19.9, 21.6, 23.3]):
        mg.box(obj, "spandrel" if pi % 2 == 0 else "stainless", pu - 0.75, pu + 0.75, 63.65, 64.38, 0.02, 2.15)
    # Lobby ceiling linear LEDs
    for lu in (7.5, 16.5, 24.0):
        for lv in (51.5, 56.0, 60.5):
            mg.box(obj, "led_white", lu - 0.9, lu + 0.9, lv - 0.12, lv + 0.12, zc - 0.03, zc - 0.004)
    # Lobby baseboards
    mg.box(obj, "wood_walnut", 2.95, 29.40, 64.44, 64.48, 0.02, 0.14)
    mg.box(obj, "wood_walnut", 2.95, 15.40, 47.52, 47.56, 0.02, 0.14)

    # --- B. 24-HOUR FITNESS CENTER (u=2.9..29.5, v=29.1..47.3, official_gallery_12!) ---
    # Light-gray structural columns resting cleanly ON walnut plinths (0 SAT!)
    for cu in (9.5, 16.5, 23.0):
        for cv in (34.5, 42.0):
            mg.box(obj, "wood_walnut", cu - 0.335, cu + 0.335, cv - 0.335, cv + 0.335, 0.022, 0.13)
            mg.box(obj, "drywall_gray", cu - 0.32, cu + 0.32, cv - 0.32, cv + 0.32, 0.138, zc)
    # Signature architectural yellow-gold LED light grid cleanly aligned PARALLEL between column bays (ZERO column clashes!)
    for lv in (31.6, 37.0, 39.6, 44.8):
        mg.box(obj, "led_gold", 4.0, 25.0, lv - 0.07, lv + 0.07, zc - 0.05, zc - 0.005)
    for lu in (6.4, 13.0, 19.6):
        mg.box(obj, "led_gold", lu - 0.07, lu + 0.07, 37.12, 39.48, zc - 0.05, zc - 0.005)
    # Full-height Fitness Mirror Wall along North Gym wall (v=47.32, official_gallery_12!)
    mg.box(obj, "mirror", 4.2, 14.8, 47.32, 47.36, 0.45, 2.75)
    mg.box(obj, "frame_black", 4.15, 14.85, 47.31, 47.36, 0.40, 0.45)
    # Row of 7 Commercial Treadmills w/ running belt, motor hood, angled tubular rails & glowing console screen (official_gallery_12!)
    for ti in range(7):
        tv = 31.8 + ti * 1.95
        mg.box(obj, "frame_black", 4.30, 6.28, tv - 0.42, tv + 0.42, 0.02, 0.16)
        mg.box(obj, "spandrel", 4.65, 6.20, tv - 0.30, tv + 0.30, 0.164, 0.185)   # dark running belt (clear of motor shroud!)
        mg.box(obj, "stainless", 4.28, 4.62, tv - 0.38, tv + 0.38, 0.164, 0.34)    # front motor shroud
        for sy in (tv - 0.36, tv + 0.36):
            mg.tapered_limb(obj, "stainless", (4.42, sy, 0.28), (4.60, sy, 1.24), 0.028, 0.024, segs=8)
            mg.tapered_limb(obj, "frame_black", (4.60, sy, 1.06), (5.25, sy, 0.96), 0.022, 0.020, segs=8)
        mg.quad_3d(obj, "frame_black", [
            (4.42, tv - 0.38, 1.18), (4.76, tv - 0.38, 1.38), (4.76, tv + 0.38, 1.38), (4.42, tv + 0.38, 1.18),
            (4.36, tv - 0.38, 1.24), (4.70, tv - 0.38, 1.44), (4.70, tv + 0.38, 1.44), (4.36, tv + 0.38, 1.24),
        ])
        mg.quad_3d(obj, "gym_screen", [
            (4.50, tv - 0.24, 1.25), (4.72, tv - 0.24, 1.38), (4.72, tv + 0.24, 1.38), (4.50, tv + 0.24, 1.25),
            (4.52, tv - 0.24, 1.26), (4.74, tv - 0.24, 1.39), (4.74, tv + 0.24, 1.39), (4.52, tv + 0.24, 1.26),
        ])
    # Open-Frame Commercial Strength Training Machines (slim curved steel uprights, chrome guide rods, stacked weight plates, angled benches!)
    for su, sv in [(11.5, 33.5), (11.5, 37.5), (11.5, 41.5), (14.5, 35.5), (14.5, 40.5)]:
        # Base steel runners
        mg.box(obj, "frame_black", su - 0.56, su + 0.56, sv - 0.42, sv - 0.34, 0.02, 0.08)
        mg.box(obj, "frame_black", su - 0.56, su + 0.56, sv + 0.34, sv + 0.42, 0.02, 0.08)
        mg.box(obj, "frame_black", su + 0.20, su + 0.56, sv - 0.34, sv + 0.34, 0.02, 0.08)
        # Open-frame vertical weight tower (2 slim side uprights + top pulley bar + chrome guide rods + 8 stacked plates!)
        mg.tapered_limb(obj, "frame_black", (su + 0.46, sv - 0.34, 0.08), (su + 0.46, sv - 0.34, 1.88), 0.036, 0.032, segs=8)
        mg.tapered_limb(obj, "frame_black", (su + 0.46, sv + 0.34, 0.08), (su + 0.46, sv + 0.34, 1.88), 0.036, 0.032, segs=8)
        mg.box(obj, "frame_black", su + 0.22, su + 0.52, sv - 0.36, sv + 0.36, 1.86, 1.94)
        mg.cyl(obj, "chrome", su + 0.42, sv - 0.14, 0.085, 1.855, 0.014, segs=8)
        mg.cyl(obj, "chrome", su + 0.42, sv + 0.14, 0.085, 1.855, 0.014, segs=8)
        for wi in range(8):
            wz0 = 0.14 + wi * 0.115
            mg.box(obj, "spandrel", su + 0.30, su + 0.52, sv - 0.24, sv + 0.24, wz0, wz0 + 0.090)
        mg.cyl(obj, "lounger_yellow", su + 0.28, sv, 0.62, 0.65, 0.020, segs=8)
        # Angled press arms + contoured slate-blue seat & angled backrest + cylindrical foam leg rollers
        mg.tapered_limb(obj, "frame_black", (su + 0.22, sv - 0.28, 1.62), (su - 0.18, sv - 0.32, 1.12), 0.024, 0.020, segs=6)
        mg.tapered_limb(obj, "frame_black", (su + 0.22, sv + 0.28, 1.62), (su - 0.18, sv + 0.32, 1.12), 0.024, 0.020, segs=6)
        mg.tapered_limb(obj, "frame_black", (su - 0.26, sv, 0.08), (su - 0.26, sv, 0.44), 0.034, 0.030, segs=8)
        mg.cushion_box(obj, "gym_pad", su - 0.46, su + 0.04, sv - 0.22, sv + 0.22, 0.445, 0.525, bevel=0.028)
        mg.quad_3d(obj, "gym_pad", [
            (su - 0.44, sv - 0.18, 0.53), (su - 0.36, sv - 0.18, 0.53), (su - 0.36, sv + 0.18, 0.53), (su - 0.44, sv + 0.18, 0.53),
            (su - 0.56, sv - 0.16, 1.08), (su - 0.48, sv - 0.16, 1.08), (su - 0.48, sv + 0.16, 1.08), (su - 0.56, sv + 0.16, 1.08),
        ])
        mg.tapered_limb(obj, "gym_pad", (su + 0.08, sv - 0.22, 0.36), (su + 0.08, sv + 0.22, 0.36), 0.048, 0.048, segs=10)
    # 2 Freestanding Adjustable Incline Weight Benches in Gym foreground (official_gallery_12!)
    for bu, bv in [(8.0, 32.8), (8.0, 37.8)]:
        mg.box(obj, "frame_black", bu - 0.62, bu + 0.62, bv - 0.24, bv + 0.24, 0.022, 0.07)
        mg.tapered_limb(obj, "frame_black", (bu - 0.45, bv, 0.07), (bu - 0.45, bv, 0.44), 0.028, 0.024, segs=8)
        mg.tapered_limb(obj, "frame_black", (bu + 0.35, bv, 0.07), (bu + 0.24, bv, 0.60), 0.028, 0.024, segs=8)
        mg.cushion_box(obj, "gym_pad", bu - 0.58, bu - 0.06, bv - 0.17, bv + 0.17, 0.445, 0.52, bevel=0.026)
        mg.quad_3d(obj, "gym_pad", [
            (bu - 0.04, bv - 0.16, 0.45), (bu + 0.04, bv - 0.16, 0.45), (bu + 0.04, bv + 0.16, 0.45), (bu - 0.04, bv + 0.16, 0.45),
            (bu + 0.46, bv - 0.15, 1.06), (bu + 0.54, bv - 0.15, 1.06), (bu + 0.54, bv + 0.15, 1.06), (bu + 0.46, bv + 0.15, 1.06),
        ])
    # 2-Tier Angled Dumbbell Racks w/ Real Twin-Hex Chrome-Handle Dumbbells (South wall + visible center-north aisle for int_07!)
    for rack_u0, rack_u1, rack_v in [(10.0, 16.5, 29.70), (11.2, 14.8, 44.20)]:
        n_db = int((rack_u1 - rack_u0 - 0.4) / 0.56)
        for rx in (rack_u0 + 0.1, 0.5 * (rack_u0 + rack_u1), rack_u1 - 0.1):
            mg.box(obj, "frame_black", rx - 0.04, rx + 0.04, rack_v - 0.32, rack_v + 0.32, 0.022, 0.84)
        mg.box(obj, "frame_black", rack_u0, rack_u1, rack_v - 0.28, rack_v + 0.28, 0.42, 0.47)
        mg.box(obj, "frame_black", rack_u0, rack_u1, rack_v - 0.24, rack_v + 0.24, 0.80, 0.85)
        for di in range(n_db):
            du = rack_u0 + 0.35 + di * 0.56
            for rz, dr in [(0.55, 0.075), (0.93, 0.060)]:
                mg.tapered_limb(obj, "chrome", (du, rack_v - 0.16, rz), (du, rack_v + 0.16, rz), 0.016, 0.016, segs=8)
                mg.tapered_limb(obj, "frame_black", (du, rack_v - 0.22, rz), (du, rack_v - 0.12, rz), dr, dr, segs=8)
                mg.tapered_limb(obj, "frame_black", (du, rack_v + 0.12, rz), (du, rack_v + 0.22, rz), dr, dr, segs=8)
    # Cedar Sauna & Yoga/Cycling Alcove (u=19.2..25.8, v=29.2..39.5)
    mg.box(obj, "sauna_cedar", 20.0, 25.4, 29.2, 33.5, 0.02, 2.55)
    mg.box(obj, "sauna_cedar", 20.4, 25.0, 29.6, 30.8, 0.45, 0.55)
    mg.box(obj, "wood_walnut", 2.95, 21.40, 29.08, 29.12, 0.02, 0.14)

    # --- C. FULLY PARTITIONED & FURNISHED L1 WALK-UP TOWNHOMES (South & North) + L1 EAST SPINE ---
    # South Walk-Up Townhomes (v=6.6..28.9) — 3 complete furnished suites matching Pierce St. storefront doors!
    for idx_t, (tva, tvb) in enumerate([(6.65, 14.0), (14.0, 21.5), (21.5, 28.90)]):
        if idx_t > 0:
            mg.box(obj, "drywall", 2.95, 23.10, tva - 0.07, tva + 0.07, 0.022, zc)
        add_showcase_apartment(mg, obj, 3.05, 13.80, tva + 0.10, tvb - 0.10, zf, zc, detailed=True, bed_mat=["bed_red", "bed_teal", "bed_navy"][idx_t], add_floor=False)
        add_showcase_apartment(mg, obj, 14.00, 23.00, tva + 0.10, tvb - 0.10, zf, zc, detailed=False, bed_mat=["bed_navy", "bed_red", "bed_teal"][idx_t], add_floor=False)
    # South Wood St. Townhomes (v=0.8..6.5)
    mg.box(obj, "drywall", 19.95, 20.09, 0.80, 6.50, 0.022, zc)
    add_showcase_apartment(mg, obj, 6.65, 19.85, 0.85, 6.45, zf, zc, detailed=False, bed_mat="bed_teal", add_floor=False)
    add_showcase_apartment(mg, obj, 20.20, 33.30, 0.85, 6.45, zf, zc, detailed=False, bed_mat="bed_red", add_floor=False)
    # North Walk-Up Townhomes (v=64.65..81.8) — 2 complete furnished suites!
    mg.box(obj, "drywall", 2.95, 23.10, 74.66, 74.80, 0.022, zc)
    add_showcase_apartment(mg, obj, 3.05, 14.50, 64.75, 74.52, zf, zc, detailed=True, bed_mat="bed_navy", add_floor=False)
    add_showcase_apartment(mg, obj, 14.70, 23.00, 64.75, 74.52, zf, zc, detailed=False, bed_mat="bed_red", add_floor=False)
    add_showcase_apartment(mg, obj, 3.05, 15.00, 74.90, 81.80, zf, zc, detailed=False, bed_mat="bed_teal", add_floor=True)
    # Partitioned L1 East Spine Amenity & Leasing Suites (Leasing Office, Bike Room, Mail/Package, Resident Suites!)
    for ev_a, ev_b, edp, role in [
        (7.6, 20.0, 13.5, "suite"), (20.0, 32.0, 26.0, "suite"),
        (32.0, 46.0, 39.0, "bikes"), (46.0, 60.0, 53.0, "office"), (60.0, 73.4, 66.5, "suite"),
    ]:
        add_partition_with_door(mg, obj, "u", 32.18, ev_a + 0.02, ev_b - 0.02, 0.02, zc, edp, side=-1)
        mg.box(obj, "drywall", 32.28, 39.62, ev_b - 0.07, ev_b + 0.07, 0.038, zc)
        vm = 0.5 * (ev_a + ev_b)
        mg.box(obj, "led_white", 35.2, 36.6, vm - 0.24, vm + 0.24, zc - 0.03, zc - 0.005)
        if role == "bikes":
            mg.box(obj, "flr_gym", 32.35, 39.50, ev_a + 0.15, ev_b - 0.15, 0.020, 0.028)
            for bv in range(34, 45, 2):
                mg.box(obj, "frame_black", 34.5, 38.2, bv - 0.04, bv + 0.04, 0.032, 0.85)
        elif role == "office":
            mg.rug_pad(obj, "tex_rug", 34.2, 38.4, 48.2, 57.6, 0.019, 0.027)
            for dv in (49.5, 55.5):
                mg.box(obj, "wood_oak", 35.0, 37.6, dv - 0.55, dv + 0.55, 0.72, 0.76)
                for lx in (35.1, 37.5):
                    for ly in (dv - 0.45, dv + 0.45):
                        mg.cyl(obj, "frame_black", lx, ly, 0.030, 0.718, 0.018, segs=8)
                add_swivel_chair(mg, obj, 36.3, dv - 0.95, 0.030, ang_deg=0.0)
                add_swivel_chair(mg, obj, 35.7, dv + 0.92, 0.030, ang_deg=180.0)
                add_swivel_chair(mg, obj, 36.9, dv + 0.92, 0.030, ang_deg=180.0)
            add_potted_plant(mg, obj, 38.8, 47.4, 0.020, scale=1.0, seed=11)
        else:
            add_showcase_apartment(mg, obj, 32.32, 39.52, ev_a + 0.12, ev_b - 0.12, zf, zc,
                                   detailed=True, bed_mat="bed_navy" if ev_a < 15 else ("bed_teal" if ev_a < 30 else "bed_red"), add_floor=False)
    # Corridor LED strips on L1
    for lv in range(10, 72, 8):
        mg.box(obj, "led_white", 30.6, 31.1, lv - 0.6, lv + 0.6, zc - 0.03, zc - 0.005)


def build_l4_clubhouse_academic_center(mg):
    """Signature Level 4 Academic Success Center & Clubhouse (u=22.4..39.6, v=47.5..64.5, Z=10.05..13.35 m)
    Opening directly onto the North Swimming Pool Courtyard — exact match to official_gallery_01.jpg!"""
    zf = FLOOR_Z[3]  # 10.05 m
    zc = FLOOR_Z[4] - SLAB_T - 0.006  # 13.344 m
    obj = "CE_Int_L4_Clubhouse"

    # Checkered cream/beige tile floor across full Clubhouse (official_gallery_01!)
    mg.box(obj, "flr_checker", 22.38, 39.65, 47.48, 64.52, zf + 0.004, zf + 0.020)
    # Iconic DARK-TEAL COFFERED CEILING w/ non-overlapping grid beams & exposed warm Edison bulbs (official_gallery_01!)
    mg.box(obj, "ceil_teal", 22.38, 39.65, 47.48, 64.52, zc - 0.03, zc)
    bu_list = [24.0, 26.8, 29.6, 32.4, 35.2, 38.0]
    for bu in bu_list:
        mg.box(obj, "ceil_teal", bu - 0.08, bu + 0.08, 47.66, 64.42, zc - 0.16, zc - 0.038)
    for bv in [49.5, 52.5, 55.5, 58.5, 61.5]:
        u_segs = [22.45] + [x for bu in bu_list for x in (bu - 0.09, bu + 0.09)] + [39.55]
        for k in range(0, len(u_segs), 2):
            mg.box(obj, "ceil_teal", u_segs[k], u_segs[k + 1], bv - 0.08, bv + 0.08, zc - 0.16, zc - 0.038)
    for bu in [25.4, 28.2, 31.0, 33.8, 36.6]:
        for bv in [51.0, 54.0, 57.0, 60.0, 63.0]:
            mg.cyl(obj, "led_warm", bu, bv, zc - 0.24, zc - 0.04, 0.055, segs=10)

    # Signature FLUTED WALNUT STUDY-POD WALL w/ 4 Glass-Fronted Study Rooms along South/East side (official_gallery_01!)
    # Placed at u = 32.20 facing West into the main Clubhouse lounge (pods occupy u = 32.35..39.55, v = 48.0..64.0)
    mg.box(obj, "wood_walnut", 32.15, 32.35, 47.65, 64.43, zf + 2.42, zc - 0.17)  # upper walnut frieze
    mg.box(obj, "brass", 32.13, 32.15, 47.65, 64.43, zf + 2.72, zf + 2.78)        # twin gold accent pinstripe!
    mg.box(obj, "brass", 32.13, 32.15, 47.65, 64.43, zf + 2.84, zf + 2.90)
    for pi, pv in enumerate([49.8, 53.8, 57.8, 61.8]):
        # Walnut piers flanking each 2.8 m wide glass study pod
        mg.box(obj, "wood_walnut", 32.15, 32.35, pv - 2.0, pv - 1.38, zf + 0.022, zf + 2.41)
        mg.box(obj, "wood_walnut", 32.15, 32.35, pv + 1.38, pv + 2.0, zf + 0.022, zf + 2.41)
        # Brushed aluminum surround frame + clear glass front & open entry door
        mg.box(obj, "stainless", 32.14, 32.36, pv - 1.37, pv - 1.29, zf + 0.022, zf + 2.41)
        mg.box(obj, "stainless", 32.14, 32.36, pv + 1.29, pv + 1.37, zf + 0.022, zf + 2.41)
        mg.box(obj, "stainless", 32.14, 32.36, pv - 1.28, pv + 1.28, zf + 2.33, zf + 2.41)
        mg.box(obj, "glass_clear", 32.24, 32.255, pv - 1.28, pv + 0.45, zf + 0.04, zf + 2.32)
        # Demising wall between pods + subway tile & whiteboard inside each study pod!
        mg.box(obj, "drywall", 32.38, 39.55, pv - 2.04, pv - 1.92, zf + 0.022, zc - 0.17)
        mg.box(obj, "wood_oak", 35.0, 37.6, pv - 0.55, pv + 0.55, zf + 0.72, zf + 0.77)
        for lx in (35.15, 37.45):
            for ly in (pv - 0.45, pv + 0.45):
                mg.cyl(obj, "frame_black", lx, ly, zf + 0.022, zf + 0.718, 0.02, segs=8)
        for cx in (35.5, 37.0):
            add_swivel_chair(mg, obj, cx, pv - 0.92, zf + 0.022, ang_deg=0.0)
            add_swivel_chair(mg, obj, cx, pv + 0.92, zf + 0.022, ang_deg=180.0)
        # Study room whiteboard on South divider wall of each pod (visible through glass in official_gallery_01!)
        mg.box(obj, "frame_black", 33.4, 36.2, pv - 1.90, pv - 1.85, zf + 1.05, zf + 2.25)
        mg.quad_uv(obj, "tex_wb", (36.14, pv - 1.835, zf + 1.10), (33.46, pv - 1.835, zf + 1.10),
                   (33.46, pv - 1.835, zf + 2.20), (36.14, pv - 1.835, zf + 2.20))

    # Full-height Clubhouse North & South Enclosing Walls (ZERO sky leaking behind sports TV in int_05, 0 SAT!)
    add_partition_with_door(mg, obj, "v", 64.52, 22.40, 39.58, zf, zc - 0.04, 30.80, side=-1, open_leaf=True)
    add_partition_with_door(mg, obj, "v", 47.56, 22.40, 39.58, zf, zc - 0.04, 30.80, side=1, open_leaf=True)

    # Clubhouse Central Lounge Seating Group (Plush channel-tufted brown velvet sofa w/ teal pillows + sculpted cognac armchairs!)
    # Vertical fluted walnut architectural ribs along study-pod wall piers (official_gallery_01!)
    for pv in [49.8, 53.8, 57.8, 61.8]:
        for rv_o in (-1.85, -1.68, -1.52, 1.52, 1.68, 1.85):
            mg.box(obj, "wood_walnut", 32.11, 32.14, pv + rv_o - 0.02, pv + rv_o + 0.02, zf + 0.024, zf + 2.40)
    for lx in (25.12, 28.28):
        for ly in (57.90, 58.84):
            mg.cyl(obj, "wood_walnut", lx, ly, zf + 0.025, zf + 0.14, 0.022, segs=8)
    mg.box(obj, "sofa_brown", 25.00, 28.40, 57.82, 58.92, zf + 0.145, zf + 0.28)
    for ci in range(3):
        ca = 25.24 + ci * 0.98
        mg.cushion_box(obj, "sofa_brown", ca, ca + 0.95, 57.84, 58.80, zf + 0.286, zf + 0.46, bevel=0.046)
        mg.cushion_box(obj, "sofa_brown", ca + 0.01, ca + 0.94, 58.62, 58.95, zf + 0.466, zf + 0.94, bevel=0.050)
    mg.cushion_box(obj, "sofa_brown", 24.96, 25.22, 57.82, 58.92, zf + 0.286, zf + 0.72, bevel=0.048)
    mg.cushion_box(obj, "sofa_brown", 28.18, 28.44, 57.82, 58.92, zf + 0.286, zf + 0.72, bevel=0.048)
    for pu in (25.55, 26.02, 27.38, 27.85):
        mg.cushion_box(obj, "pillow_teal", pu - 0.20, pu + 0.20, 58.36, 58.60, zf + 0.466, zf + 0.80, bevel=0.048)
    # Twin sculpted cognac leather club chairs w/ walnut legs & contoured armrests + oak coffee table & round side table
    for cu in (25.6, 27.8):
        for lx in (cu - 0.42, cu + 0.42):
            for ly in (54.46, 55.26):
                mg.cyl(obj, "wood_walnut", lx, ly, zf + 0.025, zf + 0.15, 0.022, segs=8)
        mg.cushion_box(obj, "sofa_cognac", cu - 0.46, cu + 0.46, 54.40, 55.32, zf + 0.155, zf + 0.44, bevel=0.042)
        mg.cushion_box(obj, "sofa_cognac", cu - 0.48, cu - 0.33, 54.40, 55.32, zf + 0.446, zf + 0.68, bevel=0.036)
        mg.cushion_box(obj, "sofa_cognac", cu + 0.33, cu + 0.48, 54.40, 55.32, zf + 0.446, zf + 0.68, bevel=0.036)
        mg.cushion_box(obj, "sofa_cognac", cu - 0.32, cu + 0.32, 54.38, 54.60, zf + 0.446, zf + 0.88, bevel=0.046)
    mg.box(obj, "wood_oak", 25.8, 27.6, 56.0, 57.1, zf + 0.40, zf + 0.455)
    mg.box(obj, "bed_navy", 26.10, 26.52, 56.36, 56.72, zf + 0.460, zf + 0.495)
    mg.cyl(obj, "pot_ceramic", 27.15, 56.55, zf + 0.460, zf + 0.56, 0.08, segs=12)
    mg.leafy_shrub(obj, 27.15, 56.55, zf + 0.55, scale=0.40, seed=4)
    mg.cyl(obj, "quartz", 26.70, 55.45, zf + 0.52, zf + 0.55, 0.24, segs=16)
    mg.cyl(obj, "frame_black", 26.70, 55.45, zf + 0.025, zf + 0.518, 0.018, segs=8)
    for lx in (25.95, 27.45):
        for ly in (56.15, 56.95):
            mg.cyl(obj, "frame_black", lx, ly, zf + 0.025, zf + 0.398, 0.022, segs=8)
    # Potted floor plants framing the clubhouse lounge
    add_potted_plant(mg, obj, 23.6, 63.4, zf + 0.022, scale=1.20, seed=5)
    add_potted_plant(mg, obj, 29.4, 63.4, zf + 0.022, scale=1.15, seed=6)
    # Big-Screen Sports TV mounted on North Clubhouse Wall (v=64.42)
    mg.box(obj, "frame_black", 25.4, 28.2, 64.36, 64.43, zf + 1.15, zf + 2.65)
    mg.quad_uv(obj, "tex_tv", (25.48, 64.345, zf + 1.22), (28.12, 64.345, zf + 1.22),
               (28.12, 64.345, zf + 2.58), (25.48, 64.345, zf + 2.58))
    mg.box(obj, "wood_walnut", 23.8, 24.1, 49.0, 53.5, zf + 0.025, zf + 2.55)
    mg.box(obj, "wood_walnut", 22.45, 29.50, 64.38, 64.43, zf + 0.025, zf + 0.14)


def add_showcase_apartment(mg, obj, u0, u1, v0, v1, zf, zc, detailed=True, bed_mat="bed_red", add_floor=True):
    """Furnish an interior apartment bay matching official_gallery_13..18:
    - Light-oak wood-plank flooring + baseboards
    - Modern two-tone kitchen (gloss-white upper cabinets, light-oak lower cabinets, quartz counter,
      TRUE 3D recessed stainless sink w/ faucet, stainless fridge, range/oven, microwave)
    - Wood-and-black-steel dining island w/ bar stools
    - Charcoal leather sectional sofa + geometric rug + coffee table + framed chevron wall art
    - Bedroom w/ platform bed, pillows, study desk + 5-star swivel chair
    - En-suite tiled bath w/ light-oak vanity, recessed oval sink, mirror, toilet & subway-tiled shower!"""
    w_u = u1 - u0
    w_v = v1 - v0
    if w_u < 3.4 or w_v < 3.6:
        return
    # Light-oak floor running cleanly up to perimeter baseboards (strictly clear of drywall & baseboards -> ZERO slits, ZERO SAT!)
    if add_floor:
        mg.box(obj, "flr_oak", u0 + 0.002, u1 - 0.002, v0 + 0.002, v1 - 0.002, zf + 0.004, zf + 0.018)
    # Ceiling drum lights (backed by native AREA lighting!)
    um, vm = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    mg.cyl(obj, "led_white", u0 + 0.30 * w_u, vm, zc - 0.08, zc - 0.005, 0.22, segs=16)
    mg.cyl(obj, "led_white", u0 + 0.72 * w_u, vm, zc - 0.08, zc - 0.005, 0.22, segs=16)

    # Kitchen along v = v1 - 0.12 (interior side, never blocking exterior windows!)
    ku0 = u0 + 0.45
    kv = v1 - 0.78
    if w_u >= 5.2:
        # Stainless Refrigerator w/ freezer/fridge split & vertical chrome handles (official_gallery_13/14!)
        mg.box(obj, "stainless", ku0, ku0 + 0.85, kv, v1 - 0.12, zf + 0.022, zf + 1.85)
        mg.box(obj, "frame_black", ku0 + 0.01, ku0 + 0.84, kv - 0.014, kv - 0.004, zf + 1.32, zf + 1.335)
        mg.box(obj, "chrome", ku0 + 0.73, ku0 + 0.76, kv - 0.055, kv - 0.012, zf + 1.38, zf + 1.76)
        mg.box(obj, "chrome", ku0 + 0.73, ku0 + 0.76, kv - 0.055, kv - 0.012, zf + 0.84, zf + 1.26)
        # Subway-tile kitchen backsplash behind quartz counter (official_gallery_14!)
        mg.box(obj, "subway_tile", ku0 + 0.88, ku0 + 3.62, v1 - 0.132, v1 - 0.102, zf + 0.938, zf + 1.472)
        # Light-oak lower cabinets (w/ chrome pulls) & quartz counter split cleanly around Stainless Range (ZERO overlap!)
        mg.box(obj, "wood_oak", ku0 + 0.90, ku0 + 2.38, kv, v1 - 0.14, zf + 0.022, zf + 0.88)
        mg.box(obj, "quartz", ku0 + 0.88, ku0 + 2.38, kv - 0.03, v1 - 0.136, zf + 0.888, zf + 0.932)
        mg.box(obj, "wood_oak", ku0 + 3.18, ku0 + 3.60, kv, v1 - 0.14, zf + 0.022, zf + 0.88)
        mg.box(obj, "quartz", ku0 + 3.18, ku0 + 3.62, kv - 0.03, v1 - 0.136, zf + 0.888, zf + 0.932)
        for pu_k in (ku0 + 1.25, ku0 + 1.95, ku0 + 3.38):
            mg.box(obj, "chrome", pu_k - 0.10, pu_k + 0.10, kv - 0.034, kv - 0.012, zf + 0.74, zf + 0.765)
            mg.box(obj, "chrome", pu_k - 0.10, pu_k + 0.10, kv - 0.034, kv - 0.012, zf + 0.44, zf + 0.465)
        # Detailed Stainless Range/Oven: black glass oven window, chrome handle, backsplash control panel w/ 4 knobs & 4 burner grates!
        mg.box(obj, "stainless", ku0 + 2.40, ku0 + 3.16, kv - 0.02, v1 - 0.14, zf + 0.022, zf + 0.94)
        mg.box(obj, "frame_black", ku0 + 2.48, ku0 + 3.08, kv - 0.044, kv - 0.030, zf + 0.24, zf + 0.68)
        mg.box(obj, "chrome", ku0 + 2.50, ku0 + 3.06, kv - 0.070, kv - 0.048, zf + 0.72, zf + 0.75)
        mg.box(obj, "stainless", ku0 + 2.40, ku0 + 3.16, v1 - 0.22, v1 - 0.14, zf + 0.946, zf + 1.12)
        mg.box(obj, "frame_black", ku0 + 2.44, ku0 + 3.12, v1 - 0.236, v1 - 0.224, zf + 0.97, zf + 1.09)
        for ki_r in range(4):
            mg.cyl(obj, "chrome", ku0 + 2.52 + ki_r * 0.17, v1 - 0.248, zf + 1.01, zf + 1.045, 0.018, segs=8)
        mg.box(obj, "frame_black", ku0 + 2.46, ku0 + 3.10, kv + 0.04, v1 - 0.24, zf + 0.944, zf + 0.960)
        for bx in (ku0 + 2.62, ku0 + 2.94):
            for by in (kv + 0.16, kv + 0.40):
                mg.cyl(obj, "spandrel", bx, by, zf + 0.962, zf + 0.974, 0.085, segs=12)
        # White Gloss Upper Cabinets w/ chrome pulls + Detailed Stainless Over-Range Microwave (glass door, handle, keypad, LED clock!)
        mg.box(obj, "cab_white", ku0 + 0.90, ku0 + 2.38, kv + 0.24, v1 - 0.12, zf + 1.48, zf + 2.38)
        mg.box(obj, "cab_white", ku0 + 3.18, ku0 + 3.60, kv + 0.24, v1 - 0.12, zf + 1.48, zf + 2.38)
        mg.box(obj, "cab_white", ku0 + 2.40, ku0 + 3.16, kv + 0.24, v1 - 0.12, zf + 1.90, zf + 2.38)
        for pu_u in (ku0 + 1.56, ku0 + 1.72, ku0 + 3.26):
            mg.box(obj, "chrome", pu_u - 0.012, pu_u + 0.012, kv + 0.205, kv + 0.232, zf + 1.56, zf + 1.78)
        mg.box(obj, "stainless", ku0 + 2.40, ku0 + 3.16, kv + 0.18, v1 - 0.14, zf + 1.48, zf + 1.88)
        mg.box(obj, "frame_black", ku0 + 2.45, ku0 + 2.93, kv + 0.160, kv + 0.172, zf + 1.53, zf + 1.82)
        mg.box(obj, "chrome", ku0 + 2.95, ku0 + 2.98, kv + 0.136, kv + 0.172, zf + 1.54, zf + 1.80)
        mg.box(obj, "spandrel", ku0 + 3.00, ku0 + 3.13, kv + 0.160, kv + 0.172, zf + 1.53, zf + 1.82)
        mg.box(obj, "led_white", ku0 + 3.02, ku0 + 3.11, kv + 0.144, kv + 0.152, zf + 1.74, zf + 1.79)
        # Recessed stainless sink detail (faucet + basin)
        mg.box(obj, "stainless", ku0 + 1.35, ku0 + 1.95, kv + 0.12, v1 - 0.22, zf + 0.940, zf + 0.952)
        mg.cyl(obj, "chrome", ku0 + 1.65, v1 - 0.18, zf + 0.945, zf + 1.24, 0.014, segs=8)
        if detailed:
            # Wood-and-black-steel dining island + 2 4-legged slatted bar stools (official_gallery_13/14!)
            iu0, iu1 = ku0 + 1.15, ku0 + 2.85
            iv0, iv1 = kv - 1.55, kv - 0.90
            mg.box(obj, "wood_oak", iu0, iu1, iv0, iv1, zf + 0.86, zf + 0.92)
            for lx in (iu0 + 0.06, iu1 - 0.06):
                for ly in (iv0 + 0.06, iv1 - 0.06):
                    mg.box(obj, "frame_black", lx - 0.025, lx + 0.025, ly - 0.025, ly + 0.025, zf + 0.02, zf + 0.858)
            for sx in (iu0 + 0.45, iu1 - 0.45):
                mg.cushion_box(obj, "sofa_charcoal", sx - 0.18, sx + 0.18, iv0 - 0.36, iv0 - 0.04, zf + 0.62, zf + 0.68, bevel=0.018)
                mg.box(obj, "frame_black", sx - 0.17, sx + 0.17, iv0 - 0.38, iv0 - 0.34, zf + 0.685, zf + 0.88)
                for slx in (sx - 0.15, sx + 0.15):
                    for sly in (iv0 - 0.34, iv0 - 0.06):
                        mg.cyl(obj, "frame_black", slx, sly, zf + 0.02, zf + 0.618, 0.013, segs=6)

    # Living Area (Plush beveled charcoal leather sectional w/ cushions, accent pillows, decor coffee table & rug!)
    lu = u0 + 0.28 * w_u
    lv = v0 + 0.34 * w_v
    mg.box(obj, "sofa_charcoal", lu - 1.05, lu + 1.05, lv - 0.45, lv + 0.45, zf + 0.036, zf + 0.24)
    for ci in range(3):
        ca = lu - 0.91 + ci * 0.61
        mg.cushion_box(obj, "sofa_charcoal", ca, ca + 0.59, lv - 0.38, lv + 0.45, zf + 0.246, zf + 0.44, bevel=0.040)
        mg.cushion_box(obj, "sofa_charcoal", ca + 0.01, ca + 0.58, lv - 0.46, lv - 0.24, zf + 0.446, zf + 0.84, bevel=0.044)
    mg.cushion_box(obj, "sofa_charcoal", lu - 1.08, lu - 0.92, lv - 0.45, lv + 0.45, zf + 0.246, zf + 0.66, bevel=0.036)
    mg.cushion_box(obj, "sofa_charcoal", lu + 0.92, lu + 1.08, lv - 0.45, lv + 0.45, zf + 0.246, zf + 0.66, bevel=0.036)
    if detailed:
        mg.cushion_box(obj, "pillow_teal", lu - 0.88, lu - 0.56, lv - 0.22, lv - 0.04, zf + 0.446, zf + 0.72, bevel=0.045)
        mg.cushion_box(obj, "bed_navy", lu + 0.56, lu + 0.88, lv - 0.22, lv - 0.04, zf + 0.446, zf + 0.72, bevel=0.045)
    mg.box(obj, "wood_oak", lu - 0.62, lu + 0.62, lv + 0.72, lv + 1.24, zf + 0.38, zf + 0.43)
    for lx in (lu - 0.56, lu + 0.56):
        for ly in (lv + 0.78, lv + 1.18):
            mg.box(obj, "frame_black", lx - 0.02, lx + 0.02, ly - 0.02, ly + 0.02, zf + 0.036, zf + 0.376)
    if detailed:
        mg.box(obj, "bed_navy", lu - 0.36, lu - 0.04, lv + 0.86, lv + 1.12, zf + 0.435, zf + 0.470)
        mg.cyl(obj, "pot_ceramic", lu + 0.26, lv + 0.98, zf + 0.435, zf + 0.53, 0.065, segs=12)
        mg.leafy_shrub(obj, lu + 0.26, lv + 0.98, zf + 0.52, scale=0.34, seed=7)
        mg.rug_pad(obj, "tex_rug", lu - 1.25, lu + 1.25, lv - 0.10, lv + 1.55, zf + 0.019, zf + 0.027)
        # Continuous dark walnut interior baseboards along unit perimeter (8+ mm clear of floor edges -> ZERO SAT, ZERO slits!)
        if v0 > 0.35:
            mg.box(obj, "wood_walnut", u0 + 0.04, u1 - 0.04, v0 + 0.010, v0 + 0.026, zf + 0.022, zf + 0.135)
        if u0 > 0.35:
            mg.box(obj, "wood_walnut", u0 + 0.010, u0 + 0.026, v0 + 0.04, v1 - 0.04, zf + 0.022, zf + 0.135)
        if w_u >= 5.2 and (u1 - (ku0 + 3.70)) > 0.40:
            b_n_end = (u1 - 2.85) if (w_u >= 7.0 and w_v >= 6.0) else (u1 - 0.06)
            if b_n_end - (ku0 + 3.72) > 0.30:
                mg.box(obj, "wood_walnut", ku0 + 3.72, b_n_end, v1 - 0.026, v1 - 0.010, zf + 0.022, zf + 0.135)
        # Framed chevron art prints on South interior wall (14 mm proud of black frame -> 0 SAT!)
        if v0 > 1.0:
            mg.box(obj, "frame_black", lu - 0.90, lu - 0.12, v0 + 0.02, v0 + 0.06, zf + 1.15, zf + 2.05)
            mg.quad_uv(obj, "tex_art_geo", (lu - 0.86, v0 + 0.074, zf + 1.19), (lu - 0.16, v0 + 0.074, zf + 1.19),
                       (lu - 0.16, v0 + 0.074, zf + 2.01), (lu - 0.86, v0 + 0.074, zf + 2.01))
            mg.box(obj, "frame_black", lu + 0.12, lu + 0.90, v0 + 0.02, v0 + 0.06, zf + 1.15, zf + 2.05)
            mg.quad_uv(obj, "tex_art_purdue", (lu + 0.16, v0 + 0.074, zf + 1.19), (lu + 0.86, v0 + 0.074, zf + 1.19),
                       (lu + 0.86, v0 + 0.074, zf + 2.01), (lu + 0.16, v0 + 0.074, zf + 2.01))

    # Bedroom Area (Headboard, plush beveled mattress, folded throw blanket, rounded pillows, nightstand w/ warm lamp, desk w/ laptop!)
    bu = u0 + 0.74 * w_u
    bv = v0 + 0.32 * w_v
    if detailed and w_u >= 7.0 and w_v >= 6.0:
        bv = min(bv, v1 - 4.10)
    mg.box(obj, "wood_oak", bu - 0.75, bu + 0.75, bv - 0.96, bv + 0.96, zf + 0.030, zf + 0.34)
    mg.box(obj, "wood_walnut", bu - 0.78, bu + 0.78, bv - 1.04, bv - 0.97, zf + 0.030, zf + 1.24)  # crisp walnut headboard!
    mg.cushion_box(obj, bed_mat, bu - 0.72, bu + 0.72, bv - 0.92, bv + 0.92, zf + 0.346, zf + 0.58, bevel=0.055)
    mg.cushion_box(obj, "bed_throw", bu - 0.73, bu + 0.73, bv + 0.36, bv + 0.90, zf + 0.565, zf + 0.625, bevel=0.025)
    mg.cushion_box(obj, "pillow_white", bu - 0.60, bu - 0.05, bv - 0.90, bv - 0.48, zf + 0.585, zf + 0.74, bevel=0.060)
    mg.cushion_box(obj, "pillow_white", bu + 0.05, bu + 0.60, bv - 0.90, bv - 0.48, zf + 0.585, zf + 0.74, bevel=0.060)
    if detailed:
        mg.cushion_box(obj, "pillow_teal", bu - 0.24, bu + 0.24, bv - 0.50, bv - 0.28, zf + 0.585, zf + 0.78, bevel=0.055)
        # Bedside nightstand + warm glowing table lamp (official_gallery_15!)
        if bu - 1.38 > u0 + 0.30:
            nu = bu - 1.12
            mg.box(obj, "wood_walnut", nu - 0.24, nu + 0.24, bv - 0.98, bv - 0.54, zf + 0.030, zf + 0.56)
            mg.cyl(obj, "wood_oak", nu, bv - 0.76, zf + 0.565, zf + 0.76, 0.055, segs=10, r_top=0.028)
            mg.oval_cyl(obj, "lamp_shade", nu, bv - 0.76, zf + 0.74, zf + 0.96, 0.13, 0.13, segs=14, ru_top=0.11, rv_top=0.11)
    # Study desk + ergonomic 5-star swivel chair strictly South of bath wall (clean clearance from foot of bed!)
    dv_desk = min(bv + 1.66, v1 - 3.24) if (detailed and w_u >= 7.0 and w_v >= 6.0) else (bv + 1.62)
    mg.box(obj, "wood_oak", bu - 0.65, bu + 0.65, dv_desk - 0.28, dv_desk + 0.28, zf + 0.72, zf + 0.76)
    for lx in (bu - 0.60, bu + 0.60):
        for ly in (dv_desk - 0.23, dv_desk + 0.23):
            mg.box(obj, "frame_black", lx - 0.02, lx + 0.02, ly - 0.02, ly + 0.02, zf + 0.030, zf + 0.718)
    if detailed:
        # Open laptop + desk lamp on study desk
        mg.box(obj, "stainless", bu - 0.18, bu + 0.18, dv_desk - 0.12, dv_desk + 0.12, zf + 0.764, zf + 0.780)
        mg.quad_3d(obj, "frame_black", [
            (bu - 0.18, dv_desk + 0.11, zf + 0.780), (bu + 0.18, dv_desk + 0.11, zf + 0.780),
            (bu + 0.18, dv_desk + 0.13, zf + 0.780), (bu - 0.18, dv_desk + 0.13, zf + 0.780),
            (bu - 0.18, dv_desk + 0.17, zf + 1.00), (bu + 0.18, dv_desk + 0.17, zf + 1.00),
            (bu + 0.18, dv_desk + 0.19, zf + 1.00), (bu - 0.18, dv_desk + 0.19, zf + 1.00),
        ])
        add_swivel_chair(mg, obj, bu - 0.16, dv_desk - 0.48, zf + 0.030, ang_deg=170.0)
        # Framed Purdue & geometric art prints on East interior demising wall above bed (when u1 < 39.0!)
        if u1 < 39.0 and w_v >= 6.0:
            mg.box(obj, "frame_black", u1 - 0.14, u1 - 0.10, bv - 0.90, bv - 0.12, zf + 1.20, zf + 2.05)
            mg.quad_uv(obj, "tex_art_purdue", (u1 - 0.154, bv - 0.16, zf + 1.24), (u1 - 0.154, bv - 0.86, zf + 1.24),
                       (u1 - 0.154, bv - 0.86, zf + 2.01), (u1 - 0.154, bv - 0.16, zf + 2.01))
            mg.box(obj, "frame_black", u1 - 0.14, u1 - 0.10, bv + 0.12, bv + 0.90, zf + 1.20, zf + 2.05)
            mg.quad_uv(obj, "tex_art_geo", (u1 - 0.154, bv + 0.86, zf + 1.24), (u1 - 0.154, bv + 0.16, zf + 1.24),
                       (u1 - 0.154, bv + 0.16, zf + 2.01), (u1 - 0.154, bv + 0.86, zf + 2.01))
            mg.box(obj, "wood_walnut", u1 - 0.13, u1 - 0.11, v0 + 0.14, v1 - 3.05, zf + 0.024, zf + 0.135)
        # En-suite Bathroom corner alcove (SEALED flush tile floor, cove baseboards, sculpted toilet, seamless vanity & shower valve/drain!)
        if w_u >= 7.0 and w_v >= 6.0:
            bu0, bv0 = u1 - 2.65, v1 - 2.85
            mg.box(obj, "tile_bath", bu0 + 0.004, u1 - 0.010, bv0 + 0.004, v1 - 0.010, zf + 0.022, zf + 0.034)
            # Continuous light-gray porcelain tile baseboards along South & East bath walls (seals behind toilet in int_10!)
            mg.box(obj, "tile_bath", bu0 + 0.015, u1 - 0.032, bv0 + 0.014, bv0 + 0.030, zf + 0.038, zf + 0.138)
            mg.box(obj, "tile_bath", u1 - 0.030, u1 - 0.018, bv0 + 0.034, v1 - 1.26, zf + 0.038, zf + 0.138)
            add_partition_with_door(mg, obj, "u", bu0 - 0.08, bv0 + 0.002, v1 - 0.10, zf, zc, bv0 + 0.95, side=-1, open_leaf=True)
            mg.box(obj, "drywall", bu0 - 0.15, u1 - 0.01, bv0 - 0.12, bv0, zf + 0.022, zc)
            mg.cyl(obj, "led_white", bu0 + 1.25, bv0 + 1.40, zc - 0.07, zc - 0.005, 0.20, segs=16)
            add_recessed_bath_vanity(mg, obj, bu0 + 0.85, bv0 + 0.34, zf + 0.038, wall_dir="-V")
            add_toilet(mg, obj, u1 - 0.52, bv0 + 0.65, zf + 0.038, face_dir="+V")
            # Chrome wall towel bar + folded white bath towel on East wall beside toilet
            mg.tapered_limb(obj, "chrome", (u1 - 0.14, bv0 + 1.05, zf + 1.24), (u1 - 0.14, bv0 + 1.55, zf + 1.24), 0.012, 0.012, segs=8)
            mg.cushion_box(obj, "pillow_white", u1 - 0.17, u1 - 0.11, bv0 + 1.12, bv0 + 1.48, zf + 0.82, zf + 1.26, bevel=0.016)
            # Subway-tiled walk-in shower w/ porcelain pan, chrome drain, East mixing valve, shower arm, head & glass screen!
            mg.box(obj, "porcelain", u1 - 1.30, u1 - 0.04, v1 - 1.25, v1 - 0.04, zf + 0.038, zf + 0.14)
            mg.cyl(obj, "chrome", u1 - 0.72, v1 - 0.70, zf + 0.144, zf + 0.154, 0.052, segs=14)
            mg.box(obj, "subway_tile", u1 - 1.30, u1 - 0.10, v1 - 0.08, v1 - 0.03, zf + 0.148, zf + 2.25)
            mg.box(obj, "subway_tile", u1 - 0.08, u1 - 0.03, v1 - 1.25, v1 - 0.03, zf + 0.148, zf + 2.25)
            # Chrome shower mixing valve escutcheon + lever + chrome rain showerhead visible on East shower wall!
            mg.cyl(obj, "chrome", u1 - 0.12, v1 - 0.66, zf + 1.12, zf + 1.24, 0.068, segs=14)
            mg.tapered_limb(obj, "chrome", (u1 - 0.18, v1 - 0.66, zf + 1.18), (u1 - 0.12, v1 - 0.66, zf + 1.18), 0.016, 0.016, segs=8)
            mg.tapered_limb(obj, "chrome", (u1 - 0.09, v1 - 0.66, zf + 2.00), (u1 - 0.34, v1 - 0.66, zf + 1.98), 0.014, 0.014, segs=8)
            mg.cyl(obj, "chrome", u1 - 0.36, v1 - 0.66, zf + 1.90, zf + 1.97, 0.072, segs=14, r_top=0.025)
            mg.box(obj, "glass_clear", u1 - 1.30, u1 - 1.285, v1 - 1.25, v1 - 0.45, zf + 0.148, zf + 2.15)


def build_residential_floors_l2_to_l11(mg):
    """Build complete double-loaded E-shaped corridors, cased unit doors, demising partitions & furnished
    apartments across ALL 10 upper residential floors (L2..L11) — ZERO empty shells or dark caves!"""
    bed_mats = ["bed_red", "bed_teal", "bed_navy"]

    for fi in range(1, 11):  # L2 (index 1) .. L11 (index 10)
        zf = FLOOR_Z[fi]
        if fi == 2:
            zc = 9.080  # L4 transfer deck slab bottom sits at Z = 9.10 m (clean 20 mm clearance -> 0 SAT!)
        elif fi + 1 < len(FLOOR_Z):
            zc = FLOOR_Z[fi + 1] - SLAB_T - 0.006
        else:
            zc = Z_ROOF - 0.225
        obj = f"CE_Int_L{fi + 1}"
        detailed = fi in (3, 4, 7, 10)  # Showcase high-detail suites on L4, L5, L8, L11!

        # 1. Continuous Double-Loaded Carpeted Backwards-E Corridors (split around L4 Clubhouse v=47.45..64.55 -> 0 SAT!)
        if fi == 3:
            mg.box(obj, "carpet_corr", 29.70, 31.95, 7.60, 47.42, zf + 0.004, zf + 0.018)
            mg.box(obj, "carpet_corr", 29.70, 31.95, 64.58, 73.45, zf + 0.004, zf + 0.018)
        else:
            mg.box(obj, "carpet_corr", 29.70, 31.95, 7.60, 73.45, zf + 0.004, zf + 0.018)
        # 3 West Wing Spur Corridors (u=7.40..29.68)
        spur_vs = [(7.60, 9.80), (38.40, 40.60), (71.20, 73.40)]
        for va, vb in spur_vs:
            mg.box(obj, "carpet_corr", 7.40, 29.68, va, vb, zf + 0.004, zf + 0.018)
        # Corridor Ceiling Linear LEDs + Illuminated Ceiling-Hung '< EXIT >' Signs (int_11!)
        for lv in range(12, 72, 7):
            if fi == 3 and 47.0 <= lv <= 65.0:
                continue
            mg.box(obj, "led_white", 30.65, 31.00, lv - 0.65, lv + 0.65, zc - 0.03, zc - 0.005)
        for ev_x in (26.5, 44.5, 62.5):
            if fi == 3 and 47.0 <= ev_x <= 65.0:
                continue
            mg.box(obj, "frame_black", 30.52, 31.12, ev_x - 0.022, ev_x + 0.022, zc - 0.26, zc - 0.04)
            mg.cyl(obj, "chrome", 30.62, ev_x, zc - 0.04, zc - 0.004, 0.008, segs=6)
            mg.cyl(obj, "chrome", 31.02, ev_x, zc - 0.04, zc - 0.004, 0.008, segs=6)
            mg.quad_uv(obj, "tex_exit", (30.54, ev_x - 0.032, zc - 0.245), (31.10, ev_x - 0.032, zc - 0.245),
                       (31.10, ev_x - 0.032, zc - 0.055), (30.54, ev_x - 0.032, zc - 0.055))
            mg.quad_uv(obj, "tex_exit", (31.10, ev_x + 0.032, zc - 0.245), (30.54, ev_x + 0.032, zc - 0.245),
                       (30.54, ev_x + 0.032, zc - 0.055), (31.10, ev_x + 0.032, zc - 0.055))
        # Finished carpet floors in Central Elevator Lobby & North/South Core Vestibules (eliminates dark core patches in plan_01b..04!)
        mg.box(obj, "carpet_corr", 22.45, 29.55, 14.22, 17.52, zf + 0.004, zf + 0.018)
        mg.box(obj, "carpet_corr", 22.45, 26.12, 40.72, 47.32, zf + 0.004, zf + 0.018)
        mg.box(obj, "carpet_corr", 22.45, 29.55, 64.62, 71.08, zf + 0.004, zf + 0.018)
        for va, vb in spur_vs:
            vm = 0.5 * (va + vb)
            for lu in (10.5, 16.5, 22.5, 27.5):
                mg.box(obj, "led_white", lu - 0.65, lu + 0.65, vm - 0.16, vm + 0.16, zc - 0.03, zc - 0.005)

        # 2. Spine Corridor Walls w/ Cased Espresso Unit Doors on BOTH sides!
        # East side of Spine Corridor (u=32.02) — skip Clubhouse zone on L4 (v=47.5..64.5)
        east_segs = [
            (7.60, 17.50, 12.5), (17.50, 27.50, 22.5), (27.50, 37.50, 32.5),
            (37.50, 47.40, 42.5), (47.40, 56.00, 51.5), (56.00, 64.60, 60.5), (64.60, 73.45, 69.0),
        ]
        for idx, (va, vb, dp) in enumerate(east_segs):
            if fi == 3 and 47.4 <= dp <= 64.6:
                continue  # L4 Academic Success Center has fluted walnut glass pod wall instead!
            add_partition_with_door(mg, obj, "u", 32.02, va + 0.01, vb - 0.01, zf, zc, dp, side=-1, baseboard_side=-1)
            # East Spine Apartment Suite (u=32.12..39.62, v=va..vb)
            mg.box(obj, "drywall", 32.12, 39.62, vb - 0.07, vb + 0.07, zf + 0.022, zc)
            add_showcase_apartment(mg, obj, 32.15, 39.60, va + 0.10, vb - 0.10, zf, zc,
                                   detailed=detailed, bed_mat=bed_mats[(fi + idx) % 3])

        # West side of Spine Corridor (u=29.62) across Courtyard stretches
        for idx, (va, vb, dp) in enumerate([(17.60, 31.50, 24.5), (47.45, 64.50, 56.0)]):
            if fi == 3 and dp > 47.0:
                continue  # L4 Poolside Academic Success Center opens right across Spine!
            add_partition_with_door(mg, obj, "u", 29.62, va + 0.01, vb - 0.01, zf, zc, dp, side=1, open_leaf=(fi < 3), baseboard_side=1)
            if fi >= 3:
                # Spine West Courtyard-facing suites (u=22.42..29.52)
                add_showcase_apartment(mg, obj, 22.45, 29.50, va + 0.15, vb - 0.15, zf, zc,
                                       detailed=detailed, bed_mat=bed_mats[(fi + idx + 1) % 3])
            else:
                # FULL PODIUM APARTMENTS ON L2 & L3 (fills central podium zones u=2.95..29.52 — ZERO empty dark caves!)
                vm_p = 0.5 * (va + vb)
                # Horizontal spur corridor connecting East Spine (u=29.6) to West Pierce St. podium units (u=10.5)
                mg.box(obj, "carpet_corr", 10.50, 29.52, vm_p - 0.95, vm_p + 0.95, zf + 0.004, zf + 0.018)
                for lu_c in (13.0, 19.0, 25.0):
                    mg.box(obj, "led_white", lu_c - 0.65, lu_c + 0.65, vm_p - 0.15, vm_p + 0.15, zc - 0.03, zc - 0.005)
                # Enclosing N & S walls flanking podium central zone (separating cleanly from South/Middle/North wings!)
                mg.box(obj, "drywall", 2.95, 29.52, va - 0.06, va + 0.06, zf + 0.022, zc)
                mg.box(obj, "drywall", 2.95, 29.52, vb - 0.06, vb + 0.06, zf + 0.022, zc)
                # 4 fully partitioned & furnished Podium Suites (West-S, East-S, West-N, East-N)
                for su0, su1, jdx in [(2.96, 15.80, 0), (15.80, 29.48, 1)]:
                    sdp = 0.5 * (max(su0, 10.8) + su1)
                    add_partition_with_door(mg, obj, "v", vm_p - 1.02, su0 + 0.02, su1 - 0.02, zf, zc, sdp, side=1)
                    add_partition_with_door(mg, obj, "v", vm_p + 1.02, su0 + 0.02, su1 - 0.02, zf, zc, sdp, side=-1)
                    if jdx == 0:
                        mg.box(obj, "drywall", su1 - 0.06, su1 + 0.06, va + 0.08, vm_p - 1.12, zf + 0.022, zc)
                        mg.box(obj, "drywall", su1 - 0.06, su1 + 0.06, vm_p + 1.12, vb - 0.08, zf + 0.022, zc)
                    add_showcase_apartment(mg, obj, su0 + 0.10, su1 - 0.10, va + 0.10, vm_p - 1.12, zf, zc,
                                           detailed=(fi == 1), bed_mat=bed_mats[(fi + idx + jdx) % 3])
                    add_showcase_apartment(mg, obj, su0 + 0.10, su1 - 0.10, vm_p + 1.12, vb - 0.10, zf, zc,
                                           detailed=(fi == 1), bed_mat=bed_mats[(fi + idx + jdx + 1) % 3])

        # 3. Three West Wing Apartments (South, Middle, North wings!)
        u_start = 6.60 if fi < 3 else 0.45
        if fi < 3:
            # West-edge podium suite in South Wing (u=2.98..6.42, v=6.64..17.40) — strictly clear of SW portico drywall (v=6.554)!
            mg.box(obj, "drywall", 6.44, 6.56, 6.62, 17.44, zf + 0.022, zc)
            add_showcase_apartment(mg, obj, 2.98, 6.40, 6.64, 17.36, zf, zc, detailed=False, bed_mat=bed_mats[fi % 3])
        for su0, su1, idx in [(u_start, 11.2, 0), (11.2, 20.8, 1), (20.8, 29.5, 2)]:
            dp = 0.5 * (su0 + su1)
            if su1 - su0 > 4.2:
                add_partition_with_door(mg, obj, "v", 7.52, su0 + 0.01, su1 - 0.01, zf, zc, dp, side=1)
                mg.box(obj, "drywall", su1 - 0.07, su1 + 0.07, 0.45 if fi >= 3 else 6.60, 7.42, zf + 0.022, zc)
                add_showcase_apartment(mg, obj, su0 + 0.12, su1 - 0.12, 0.45 if fi >= 3 else 0.78, 7.42, zf, zc,
                                       detailed=detailed and (idx == 0), bed_mat=bed_mats[(fi + idx) % 3])
            if su1 < 23.0 and su1 - su0 > 4.2:
                add_partition_with_door(mg, obj, "v", 9.88, su0 + 0.01, su1 - 0.01, zf, zc, dp, side=-1)
                mg.box(obj, "drywall", su1 - 0.07, su1 + 0.07, 9.98, V_SW_N - 0.42, zf + 0.022, zc)
                add_showcase_apartment(mg, obj, su0 + 0.12, su1 - 0.12, 9.98, V_SW_N - 0.45, zf, zc,
                                       detailed=False, bed_mat=bed_mats[(fi + idx + 1) % 3])

        # Middle Wing (v=32.0..47.0)
        u_m0 = 2.95 if fi < 3 else 0.45
        for su0, su1, idx in [(u_m0, 12.0, 0), (12.0, 22.0, 1)]:
            dp = 0.5 * (su0 + su1)
            add_partition_with_door(mg, obj, "v", 38.32, su0 + 0.01, su1 - 0.01, zf, zc, dp, side=1)
            add_partition_with_door(mg, obj, "v", 40.68, su0 + 0.01, su1 - 0.01, zf, zc, dp, side=-1)
            mg.box(obj, "drywall", su1 - 0.07, su1 + 0.07, 32.05, 38.22, zf + 0.022, zc)
            mg.box(obj, "drywall", su1 - 0.07, su1 + 0.07, 40.78, 46.95, zf + 0.022, zc)
            add_showcase_apartment(mg, obj, su0 + 0.12, su1 - 0.12, 32.08, 38.22, zf, zc,
                                   detailed=False, bed_mat=bed_mats[(fi + idx) % 3])
            add_showcase_apartment(mg, obj, su0 + 0.12, su1 - 0.12, 40.78, 46.92, zf, zc,
                                   detailed=detailed and (idx == 0), bed_mat=bed_mats[(fi + idx + 2) % 3])

        # North Wing (v=65.0..v_north(u))
        for su0, su1, idx in [(u_m0, 12.0, 0), (12.0, 22.0, 1)]:
            dp = 0.5 * (su0 + su1)
            add_partition_with_door(mg, obj, "v", 71.12, su0 + 0.01, su1 - 0.01, zf, zc, dp, side=1)
            add_partition_with_door(mg, obj, "v", 73.48, su0 + 0.01, su1 - 0.01, zf, zc, dp, side=-1)
            mg.box(obj, "drywall", su1 - 0.07, su1 + 0.07, 65.05, 71.02, zf + 0.022, zc)
            v_ntop = v_north(su1) - 0.55
            mg.box(obj, "drywall", su1 - 0.07, su1 + 0.07, 73.58, v_ntop, zf + 0.022, zc)
            add_showcase_apartment(mg, obj, su0 + 0.12, su1 - 0.12, 65.08, 71.02, zf, zc,
                                   detailed=False, bed_mat=bed_mats[(fi + idx + 1) % 3])
            add_showcase_apartment(mg, obj, su0 + 0.12, su1 - 0.12, 73.58, v_ntop - 0.15, zf, zc,
                                   detailed=detailed and (idx == 0), bed_mat=bed_mats[(fi + idx) % 3])


# ---------------------------------------------------------------------------
# PART 4: 100% NATIVE INVISIBLE CYCLES AREA LIGHTING ACROSS ALL 11 LEVELS
# ---------------------------------------------------------------------------
def build_native_lighting(col, root):
    """Bright, warm, invisible native Cycles AREA lights across ALL 11 floors (L1..L11) — ZERO dark caves!"""
    def add_area(name, u, v, z, sx, sy, energy, color=(1.0, 0.94, 0.86)):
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

    # L1 Amenities (Lobby, Fitness Center, ALL Townhomes, Spine Corridor + Bright L1 East Spine Suites — tuned for AgX 0.0!)
    add_area("L1_Lobby_W",    8.0,  55.5, 3.10, 4.5, 6.0, 780)
    add_area("L1_Lobby_E",    20.0, 56.0, 3.10, 5.0, 6.0, 740)
    add_area("L1_Fitness_W",  8.0,  38.5, 3.10, 4.5, 8.0, 840, (1.0, 0.95, 0.82))
    add_area("L1_Fitness_E",  18.0, 38.5, 3.10, 5.0, 8.0, 760, (1.0, 0.95, 0.82))
    for rid, ru, rv in [
        ("STH_1W", 8.5, 10.3), ("STH_1E", 18.5, 10.3), ("STH_2W", 8.5, 17.8), ("STH_2E", 18.5, 17.8),
        ("STH_3W", 8.5, 25.2), ("STH_3E", 18.5, 25.2), ("WTH_W", 13.0, 3.6), ("WTH_E", 26.5, 3.6),
        ("NTH_1W", 8.5, 69.0), ("NTH_1E", 18.8, 69.0), ("NTH_2W", 9.0, 77.5),
    ]:
        add_area(f"L1_{rid}", ru, rv, 3.10, 4.2, 4.2, 560)
    add_area("L1_East_S",     36.0, 14.0, 3.10, 4.5, 6.0, 620)
    add_area("L1_East_S2",    36.0, 26.5, 3.10, 4.5, 6.0, 620)
    add_area("L1_East_Mid",   36.0, 39.0, 3.10, 4.5, 6.0, 620)
    add_area("L1_East_Off",   36.0, 53.0, 3.10, 4.5, 6.0, 640)
    add_area("L1_East_N",     36.0, 67.0, 3.10, 4.5, 6.0, 620)
    add_area("L1_Corr_S",     30.8, 22.0, 3.10, 1.8, 8.0, 480)
    add_area("L1_Corr_Mid",   30.8, 39.0, 3.10, 1.8, 8.0, 480)
    add_area("L1_Corr_N",     30.8, 56.0, 3.10, 1.8, 8.0, 480)

    # L4 Signature Academic Success Center & Clubhouse (warm bright Edison glow at neutral AgX 0.0!)
    add_area("L4_Club_Main",  27.5, 56.0, 13.05, 5.5, 9.0, 1050, (1.0, 0.92, 0.78))
    add_area("L4_Club_Pods",  36.0, 56.0, 13.05, 4.0, 10.0, 850, (1.0, 0.95, 0.88))

    # EVERY SINGLE ROOM on ALL 10 upper residential floors L2..L11 illuminated cleanly — ZERO dark caves on L2/L3/L6/L7/L9/L10!
    for fi in range(1, 11):
        zf = FLOOR_Z[fi]
        if fi == 2:
            zl = 8.940  # Strictly below L4 transfer deck slab bottom (Z = 9.10 m) so ALL L3 lights shine cleanly!
        elif fi + 1 < len(FLOOR_Z):
            zl = FLOOR_Z[fi + 1] - SLAB_T - 0.14
        else:
            zl = Z_ROOF - 0.34
        tag = f"L{fi + 1}"
        add_area(f"{tag}_Corr_S",   30.8, 22.0, zl, 1.8, 10.0, 480)
        add_area(f"{tag}_Corr_Mid", 30.8, 39.0, zl, 1.8, 10.0, 480)
        add_area(f"{tag}_Corr_N",   30.8, 56.0, zl, 1.8, 10.0, 480)
        add_area(f"{tag}_Stair_S",  26.4, 12.1, zl, 2.2, 1.8, 360)
        add_area(f"{tag}_Stair_N",  26.4, 75.5, zl, 2.2, 1.8, 360)
        add_area(f"{tag}_Apt_SW",    8.8 if fi < 3 else 6.0,  4.0, zl, 4.0, 3.8, 600)
        if fi in (3, 4, 7, 10):
            add_area(f"{tag}_Bath_SW", 9.8, 5.8, zl, 1.4, 1.4, 380)
        add_area(f"{tag}_Apt_SM",   16.0,  4.0, zl, 4.5, 3.8, 540)
        add_area(f"{tag}_Apt_MW",    6.5, 43.5, zl, 4.5, 3.8, 540)
        add_area(f"{tag}_Apt_NW",    6.5, 78.0, zl, 4.5, 3.8, 540)
        add_area(f"{tag}_Apt_ES",   35.8, 22.0, zl, 4.0, 6.0, 540)
        if fi != 3:
            add_area(f"{tag}_Apt_EN", 35.8, 56.0, zl, 4.0, 6.0, 540)
        # Full room-by-room illumination on EVERY floor L2..L11 + Central Core Vestibules (ZERO dark patches in plan_01b..04!)
        for rid, ru, rv in [
            ("SW_N",  8.8 if fi < 3 else 6.0, 13.5), ("SM_N", 16.0, 13.5), ("SE_S", 25.0,  4.0),
            ("MW_S",  6.5, 35.0), ("MM_S", 16.8, 35.0), ("MM_N", 16.8, 43.5),
            ("NW_S",  6.5, 68.0), ("NM_S", 16.8, 68.0), ("NM_N", 16.8, 78.0),
            ("ES_1", 35.8, 12.5), ("ES_3", 35.8, 32.5), ("ES_4", 35.8, 42.5), ("ES_7", 35.8, 69.0),
            ("Core_S", 26.0, 15.8), ("Core_M", 24.3, 44.0), ("Core_N", 26.0, 68.0),
        ]:
            add_area(f"{tag}_Rm_{rid}", ru, rv, zl, 3.6, 3.2, 480)
        if fi < 3:
            # Illuminate ALL L2 & L3 central podium suites + SW West-edge suite (corridor lights strictly inside corridor -> 0 wall-top bleed!)
            for rid, ru, rv, sx, sy in [
                ("P_SW_Edge", 4.8, 12.0, 2.6, 5.0),
                ("P_S1W", 9.4, 20.6, 4.0, 3.2), ("P_S1E", 22.6, 20.6, 4.0, 3.2),
                ("P_S2W", 9.4, 28.4, 4.0, 3.2), ("P_S2E", 22.6, 28.4, 4.0, 3.2),
                ("P_N1W", 9.4, 51.2, 4.0, 3.4), ("P_N1E", 22.6, 51.2, 4.0, 3.4),
                ("P_N2W", 9.4, 60.8, 4.0, 3.4), ("P_N2E", 22.6, 60.8, 4.0, 3.4),
                ("P_CorrS", 19.5, 24.55, 6.0, 1.3), ("P_CorrN", 19.5, 56.0, 6.0, 1.3),
            ]:
                add_area(f"{tag}_Rm_{rid}", ru, rv, zl, sx, sy, 520)
        else:
            add_area(f"{tag}_Rm_CW_S", 26.0, 24.5, zl, 3.8, 4.2, 480)
            if fi != 3:
                add_area(f"{tag}_Rm_CW_N", 26.0, 56.0, zl, 3.8, 5.0, 480)
                add_area(f"{tag}_Rm_ES_5", 35.8, 51.5, zl, 3.8, 4.0, 480)
                add_area(f"{tag}_Rm_ES_6", 35.8, 60.5, zl, 3.8, 4.0, 480)


# ---------------------------------------------------------------------------
# MAIN BUILD ENTRYPOINT
# ---------------------------------------------------------------------------
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.render.engine = 'CYCLES'

    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    init_materials()
    mg = MeshGroup()

    build_exterior_and_structure(mg)
    build_l4_courtyards(mg)
    build_stairwells_and_elevators(mg)
    build_floor1_amenities(mg)
    build_l4_clubhouse_academic_center(mg)
    build_residential_floors_l2_to_l11(mg)

    n_meshes = mg.build_objects(col, root)
    build_native_lighting(col, root)

    # Remove any unused data blocks & pack all textures
    for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.lights):
        for item in list(blk):
            if item.users == 0:
                blk.remove(item)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)

    verts = sum(len(o.data.vertices) for o in col.all_objects if o.type == 'MESH')
    faces = sum(len(o.data.polygons) for o in col.all_objects if o.type == 'MESH')
    lights = sum(1 for o in col.all_objects if o.type == 'LIGHT')
    print(f"SAVED {OUT_BLEND}: {n_meshes} meshes ({verts:,} verts, {faces:,} faces), {lights} invisible native lights, {len(bpy.data.materials)} materials, {len(bpy.data.images)} packed images")


if __name__ == "__main__":
    main()
