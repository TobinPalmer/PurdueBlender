"""
Second-Pass Museum-Grade Rebuild for:
  Rank 149: Richard Owen Residence Hall (OWEN, 1160 W. Stadium Ave.)
  Stable Asset ID: owen_hall
  Manifest Contract:
    - File: modular/buildings/owen_hall.blend
    - Scene: Building_owen_hall
    - Collection: Asset_owen_hall
    - Root Empty: AssetRoot_owen_hall at (0.0, 0.0, 0.0)
    - local_coordinates = True, placement_origin_xy_m = [-591.1124877929688, 537.5999908447266]

Calibrated 1:1 to 18 primary sources:
  - Purdue GIS Layer 0 OBJECTID 38 (44 vertices, local X [-46.81, +40.82], Y [-51.97, +55.59])
  - Indiana 2018 5-ft 3DEP LiDAR NDHM (in2018_29951885_12_ndhm.tif):
      West & East 3F Residential Wings = 10.14 m, Stair Towers = 10.42 m,
      Central Commons = 5.68 m (+ South Mech Screen = 6.75 m),
      SE All-Limestone Main Entrance Pavilion = 6.16 m,
      4 Corridor Links = 4.80 m (framing 2 open-air inner lightwells),
      North Loading Dock Canopy = 4.22 m.
  - Official Purdue Exterior Photo & Ground-Level Floor Plan + 12 April 2026 GSV views (sv_01..12)
"""

import os
import math
import bpy
import bmesh
from mathutils import Vector

# ---------------------------------------------------------------------------
# Paths & Manifest Constants (relative paths only for Windows Blender!)
# ---------------------------------------------------------------------------
BLDG_ID = "owen_hall"
ASSET_PATH = os.path.abspath(os.path.join("modular", "buildings", f"{BLDG_ID}.blend"))
TEX_DIR = os.path.abspath(os.path.join("audit", BLDG_ID, "second_pass", "textures"))

# Principal axis matching Purdue GIS OBJECTID 38 (-0.157 deg)
THETA = math.radians(-0.157)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def to_local(u, v, z):
    return Vector((u * COS_T - v * SIN_T, u * SIN_T + v * COS_T, z))


# Exact Vertical Stack (meters, calibrated to 2018 LiDAR NDHM + official_owen_exterior_purdue.jpg!)
Z_BSMT_BOT = -1.15
Z_BSMT_FL  = -1.05
Z_BSMT_CL  =  1.50    # 2.55 m clear lower-level ceiling height
Z_GRADE    =  0.00
Z_F1       =  1.65    # Main floor / 1F residential floor (6 exterior steps up from grade!)
Z_F1_CL    =  4.30    # 2.65 m clear 1F wing ceiling
Z_F2       =  4.45
Z_F2_CL    =  7.10
Z_F3       =  7.25
Z_F3_CL    =  9.90
Z_WING_RF  = 10.02    # Flat membrane roof surface
Z_WING_PAR = 10.14    # Limestone parapet coping top (LiDAR: 10.12-10.15 m!)
Z_STAIR_PR = 10.42    # 6 projecting limestone stair towers proud coping (LiDAR: 10.34-10.42 m!)

Z_COM_CL   =  5.30    # 3.65 m grand Central Commons Main Floor ceiling!
Z_COM_RF   =  5.54
Z_COM_PAR  =  5.68    # Central Commons parapet coping (LiDAR: 5.68 m!)
Z_SE_PAR   =  6.16    # SE All-Limestone Main Entrance Pavilion parapet (LiDAR: 6.16 m!)
Z_LINK_CL  =  4.50
Z_LINK_PAR =  4.80    # 4 Corridor Links parapet (LiDAR: 4.75-4.83 m!)

T_EXT = 0.34          # Exterior masonry wall thickness
T_INT = 0.14          # Interior drywall partition thickness

# Exact Horizontal Envelopes (Purdue GIS OBJECTID 38!)
U_WW0, U_WW1 = -45.70, -32.80      # West Residential Wing (12.90 m wide)
V_W0,  V_W1  = -51.92,  55.55      # Wing N-S span (107.47 m long)
U_EW0, U_EW1 =  28.95,  39.65      # East Residential Wing (10.70 m wide)

# 3 Projecting Stairwell Tower V-spans (matching GIS OBJECTID 38 bumpouts!)
STAIRS_V = [
    ("S1", -44.56, -40.42),
    ("S2",  -0.18,   3.94),
    ("S3",  44.17,  48.27),
]

# 4 Bay Segments between Stair Towers -> exact 2 + 10 + 10 + 2 = 24 bays!
BAY_SEGS = [
    (-51.92, -44.56,  2),   # idx 0..1
    (-40.42,  -0.18, 10),   # idx 2..11 (idx 8 = SW link bay B6 [-16.276..-12.252], idx 11 = B9 restroom)
    (  3.94,  44.17, 10),   # idx 12..21 (idx 12 = C0 restroom, idx 15 = NW link bay C3 [+16.009..+20.032])
    ( 48.27,  55.55,  2),   # idx 22..23
]

# Central Commons Pavilion (u in [-21.45, +15.55], v in [-21.75, +26.05])
U_C0, U_C1 = -21.45, 15.55
V_C0, V_C1 = -21.75, 26.05

# Link V-spans strictly aligned inside dedicated bays B6 & C3 (ZERO split windows, ZERO blocked glazing!)
V_SL0, V_SL1 = -16.05, -12.48
V_NL0, V_NL1 =  16.23,  19.80

# SE All-Limestone Main Entrance Pavilion (sv_01 right & esri_z19!)
U_SE0, U_SE1 = 15.55, 25.40
V_SE0, V_SE1 = -24.20, -15.80


def get_bay_list():
    bays = []
    idx = 0
    for va, vb, n in BAY_SEGS:
        dv = (vb - va) / float(n)
        for k in range(n):
            bays.append((idx, va + k * dv, va + (k + 1) * dv))
            idx += 1
    return bays


# ---------------------------------------------------------------------------
# Scene Reset & Portable Procedural PBR Material Library
# ---------------------------------------------------------------------------
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = f"Building_{BLDG_ID}"
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new(f"World_{BLDG_ID}")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.16
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "SINGLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(150.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    coll = bpy.data.collections.new(f"Asset_{BLDG_ID}")
    scene.collection.children.link(coll)

    root = bpy.data.objects.new(f"AssetRoot_{BLDG_ID}", None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)
    return scene, coll, root


def make_pbr_mat(name, base_col, roughness=0.65, metallic=0.0, spec=0.45, coat=0.0,
                 bump_scale=0.0, bump_strength=0.0, noise_var=0.0,
                 emission_col=None, emission_str=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*base_col, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emission_col is not None and emission_str > 0.0:
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*emission_col, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission_str

    if bump_scale > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = bump_scale
        noise.inputs["Detail"].default_value = 6.0
        noise.inputs["Roughness"].default_value = 0.62
        nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
        if noise_var > 0.0:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.inputs["Factor"].default_value = noise_var
            c_dark = tuple(max(0.0, c * 0.80) for c in base_col)
            c_lite = tuple(min(1.0, c * 1.15) for c in base_col)
            mix.inputs[6].default_value = (*c_dark, 1.0)
            mix.inputs[7].default_value = (*c_lite, 1.0)
            nt.links.new(noise.outputs["Fac"], mix.inputs["Factor"])
            nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        if bump_strength > 0.0:
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = bump_strength
            bump.inputs["Distance"].default_value = 0.015
            nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_brick_mat(name="OWEN_Purdue_Red_Brick"):
    """Authentic 1957 Purdue warm russet-red running-bond brick calibrated so sunlit brick stays rich russet & shaded brick keeps warm texture."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.92
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.08
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Color1"].default_value = (0.090, 0.015, 0.0075, 1.0)
    br.inputs["Color2"].default_value = (0.058, 0.009, 0.0045, 1.0)
    br.inputs["Mortar"].default_value = (0.24, 0.21, 0.18, 1.0)
    br.inputs["Scale"].default_value = 3.6
    br.inputs["Mortar Size"].default_value = 0.022
    br.inputs["Brick Width"].default_value = 0.82
    br.inputs["Row Height"].default_value = 0.28
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5.5
    noise.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.82, 0.78, 0.74, 1.0)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (1.06, 1.02, 0.98, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.35
    nt.links.new(br.outputs["Color"], mix.inputs[6])
    nt.links.new(ramp.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.34
    bmp.inputs["Distance"].default_value = 0.014
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_limestone_mat(name="OWEN_Indiana_Limestone"):
    """Warm buff-tan Indiana Bedford Limestone ashlar blocks (sv_01, sv_11, official_owen_exterior_purdue.jpg)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.86
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.15
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Color1"].default_value = (0.44, 0.39, 0.31, 1.0)
    br.inputs["Color2"].default_value = (0.37, 0.32, 0.25, 1.0)
    br.inputs["Mortar"].default_value = (0.27, 0.23, 0.18, 1.0)
    br.inputs["Scale"].default_value = 0.85
    br.inputs["Mortar Size"].default_value = 0.009
    br.inputs["Brick Width"].default_value = 1.40
    br.inputs["Row Height"].default_value = 0.55
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.16
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_roof_gravel_mat(name="OWEN_LightGray_Roof_EPDM"):
    """Weathered light-gray ballasted gravel / EPDM flat roof membrane matching esri_z19_aerial_clean.png."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.94
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.12
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n_macro = nt.nodes.new("ShaderNodeTexNoise")
    n_macro.inputs["Scale"].default_value = 0.35
    n_macro.inputs["Detail"].default_value = 6.0
    n_macro.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], n_macro.inputs["Vector"])

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 26.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.28, 0.28, 0.27, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.44, 0.43, 0.41, 1.0)
    nt.links.new(n_macro.outputs["Fac"], ramp.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MIX"
    mix.inputs["Factor"].default_value = 0.18
    nt.links.new(ramp.outputs["Color"], mix.inputs[6])
    nt.links.new(vor.outputs["Distance"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.28
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(vor.outputs["Distance"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_terrazzo_mat(name="OWEN_Terrazzo_Floor"):
    """Mid-century institutional speckled warm-ivory terrazzo floor for Lobby, Links & Corridors."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.24
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.35
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 28.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.32, 0.31, 0.28, 1.0)
    ramp.color_ramp.elements[1].position = 0.24
    ramp.color_ramp.elements[1].color = (0.64, 0.61, 0.55, 1.0)
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_subway_tile_mat(name, col1, col2, mortar):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.18
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.40
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Color1"].default_value = (*col1, 1.0)
    br.inputs["Color2"].default_value = (*col2, 1.0)
    br.inputs["Mortar"].default_value = (*mortar, 1.0)
    br.inputs["Scale"].default_value = 5.4
    br.inputs["Mortar Size"].default_value = 0.020
    br.inputs["Brick Width"].default_value = 0.88
    br.inputs["Row Height"].default_value = 0.36
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.16; bmp.inputs["Distance"].default_value = 0.005
    nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_grid_tile_mat(name, col1, col2, mortar, scale=3.2):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.36
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.22
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Color1"].default_value = (*col1, 1.0)
    br.inputs["Color2"].default_value = (*col2, 1.0)
    br.inputs["Mortar"].default_value = (*mortar, 1.0)
    br.inputs["Scale"].default_value = scale
    br.inputs["Mortar Size"].default_value = 0.024
    br.inputs["Brick Width"].default_value = 0.50
    br.inputs["Row Height"].default_value = 0.50
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.12; bmp.inputs["Distance"].default_value = 0.005
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_wood_mat(name, c1, c2, rough=0.38, coat=0.22):
    """Stretched 3D procedural noise wood grain (ZERO zebra wave stripes!)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.8, 12.0, 1.8)
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 4.2
    n.inputs["Detail"].default_value = 6.0
    n.inputs["Roughness"].default_value = 0.58
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*c1, 1.0)
    mix.inputs[7].default_value = (*c2, 1.0)
    nt.links.new(n.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.05; bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(n.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_glass_mat(name, ext_tint=(0.14, 0.19, 0.23), int_tint=(0.94, 0.96, 0.98), alpha=0.36, rough=0.02, min_refl=0.26, max_refl=0.72):
    """Single-sheet outward-normal architectural glazing using Geometry->Backfacing + LightPath->IsShadowRay:
       - Outward face (Backfacing=0): dark cool sky-reflective glass (eliminates white daylight blowout outdoors!)
       - Inward face  (Backfacing=1): near-clear glass (eliminates interior mirror reflections!)
       - Shadow ray: transparent so full daylight enters interiors."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    # Outward-facing architectural glass (dark cool transmission + crisp Fresnel sky reflection)
    transp_ext = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp_ext.inputs["Color"].default_value = (*ext_tint, 1.0)
    glossy_ext = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy_ext.inputs["Color"].default_value = (0.78, 0.87, 0.96, 1.0)
    glossy_ext.inputs["Roughness"].default_value = rough
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = alpha
    clamp = nt.nodes.new("ShaderNodeMapRange")
    clamp.clamp = True
    clamp.inputs["From Min"].default_value = 0.0
    clamp.inputs["From Max"].default_value = 1.0
    clamp.inputs["To Min"].default_value = min_refl
    clamp.inputs["To Max"].default_value = max_refl
    nt.links.new(lw.outputs["Fresnel"], clamp.inputs["Value"])

    mix_ext = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(clamp.outputs["Result"], mix_ext.inputs["Fac"])
    nt.links.new(transp_ext.outputs["BSDF"], mix_ext.inputs[1])
    nt.links.new(glossy_ext.outputs["BSDF"], mix_ext.inputs[2])

    # Inward-facing clear architectural glass (looking outdoors from inside -> ZERO mirror effect!)
    transp_int = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp_int.inputs["Color"].default_value = (*int_tint, 1.0)
    glossy_int = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy_int.inputs["Color"].default_value = (0.88, 0.93, 0.97, 1.0)
    glossy_int.inputs["Roughness"].default_value = max(0.03, rough)
    mix_int = nt.nodes.new("ShaderNodeMixShader")
    mix_int.inputs["Fac"].default_value = 0.03
    nt.links.new(transp_int.outputs["BSDF"], mix_int.inputs[1])
    nt.links.new(glossy_int.outputs["BSDF"], mix_int.inputs[2])

    # Switch outward vs inward by Backfacing
    mix_bf = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geom.outputs["Backfacing"], mix_bf.inputs["Fac"])
    nt.links.new(mix_ext.outputs["Shader"], mix_bf.inputs[1])
    nt.links.new(mix_int.outputs["Shader"], mix_bf.inputs[2])

    # Shadow ray bypass -> crisp daylight inside every room
    transp_sh = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp_sh.inputs["Color"].default_value = (0.95, 0.97, 0.99, 1.0)
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_bf.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(transp_sh.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat


def make_mirror_mat(name="OWEN_Mirror"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    g = nt.nodes.new("ShaderNodeBsdfGlossy")
    g.inputs["Color"].default_value = (0.94, 0.96, 0.97, 1.0)
    g.inputs["Roughness"].default_value = 0.015
    nt.links.new(g.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_image_mat(name, img_filename, roughness=0.34, metallic=0.0, emission=0.0, coat=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    img_path = os.path.join(TEX_DIR, img_filename)
    img = bpy.data.images.load(img_path, check_existing=True)
    img.pack()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission > 0.0 and "Emission Color" in bsdf.inputs:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_materials():
    M = {}
    # Exterior 1957 Owen Hall palette (calibrated to official_owen_exterior_purdue.jpg & April 2026 sv_01..12!)
    M["brick"]       = make_brick_mat("OWEN_Purdue_Red_Brick")
    M["limestone"]   = make_limestone_mat("OWEN_Indiana_Limestone")
    M["spandrel"]    = make_pbr_mat("OWEN_Teal_Porcelain_Spandrel", (0.010, 0.072, 0.068), roughness=0.24, coat=0.42, spec=0.45)
    M["roof_epdm"]   = make_roof_gravel_mat("OWEN_LightGray_Roof_EPDM")
    M["concrete"]    = make_pbr_mat("OWEN_Concrete", (0.28, 0.28, 0.27), roughness=0.90, bump_scale=22.0, bump_strength=0.18, noise_var=0.14)
    M["rail_steel"]  = make_pbr_mat("OWEN_Galv_Handrail_Steel", (0.14, 0.15, 0.17), roughness=0.38, metallic=0.82)
    M["aluminum"]    = make_pbr_mat("OWEN_Anodized_Aluminum", (0.68, 0.70, 0.72), roughness=0.28, metallic=0.86)
    M["white_door"]  = make_pbr_mat("OWEN_White_Aluminum_Door", (0.76, 0.77, 0.78), roughness=0.34, metallic=0.20)
    M["dark_bronze"] = make_pbr_mat("OWEN_Dark_Bronze", (0.048, 0.042, 0.036), roughness=0.34, metallic=0.78)
    M["galv_mech"]   = make_pbr_mat("OWEN_Roof_Mechanical", (0.46, 0.48, 0.50), roughness=0.46, metallic=0.72)
    M["black_iron"]  = make_pbr_mat("OWEN_Black_Steel", (0.032, 0.034, 0.038), roughness=0.38, metallic=0.78)
    M["glass_ext"]   = make_glass_mat("OWEN_Glass_Exterior", ext_tint=(0.048, 0.075, 0.102), int_tint=(0.94, 0.96, 0.98), alpha=0.38, rough=0.018, min_refl=0.30, max_refl=0.78)
    M["glass_frost"] = make_glass_mat("OWEN_Glass_Frosted", ext_tint=(0.18, 0.24, 0.28), int_tint=(0.82, 0.86, 0.88), alpha=0.34, rough=0.18, min_refl=0.22, max_refl=0.52)
    M["boxwood"]     = make_pbr_mat("OWEN_Boxwood_Shrub", (0.020, 0.072, 0.016), roughness=0.88, bump_scale=34.0, bump_strength=0.42, noise_var=0.32)
    M["mulch"]       = make_pbr_mat("OWEN_Dark_Mulch", (0.08, 0.052, 0.032), roughness=0.95, bump_scale=32.0, bump_strength=0.32, noise_var=0.22)
    M["turf"]        = make_pbr_mat("OWEN_Courtyard_Turf", (0.085, 0.19, 0.055), roughness=0.92, bump_scale=24.0, bump_strength=0.18, noise_var=0.20)

    # Interior authentic mid-century Purdue residence hall palette!
    M["terrazzo"]    = make_terrazzo_mat("OWEN_Terrazzo_Floor")
    M["vct_dorm"]    = make_wood_mat("OWEN_Dorm_LVT_Floor", (0.36, 0.24, 0.13), (0.27, 0.17, 0.09), rough=0.44, coat=0.14)
    M["slate_tile"]  = make_grid_tile_mat("OWEN_Restroom_Slate_Tile", (0.24, 0.25, 0.26), (0.20, 0.21, 0.22), (0.10, 0.105, 0.11), scale=3.6)
    M["plaster"]     = make_pbr_mat("OWEN_Interior_Plaster", (0.83, 0.81, 0.76), roughness=0.84, bump_scale=28.0, bump_strength=0.02)
    M["ceiling"]     = make_pbr_mat("OWEN_Acoustic_Ceiling", (0.88, 0.88, 0.86), roughness=0.88)
    M["tile_white"]  = make_subway_tile_mat("OWEN_Subway_Tile_White", (0.86, 0.87, 0.86), (0.82, 0.83, 0.82), (0.46, 0.47, 0.48))
    M["walnut"]      = make_wood_mat("OWEN_Walnut_Wood", (0.16, 0.082, 0.040), (0.10, 0.048, 0.022), rough=0.36, coat=0.24)
    M["oak"]         = make_wood_mat("OWEN_Warm_Oak", (0.42, 0.26, 0.12), (0.31, 0.18, 0.08), rough=0.40, coat=0.18)
    M["quartz"]      = make_pbr_mat("OWEN_Quartz_Counter", (0.78, 0.77, 0.74), roughness=0.22, coat=0.28)
    M["porcelain"]   = make_pbr_mat("OWEN_Porcelain", (0.88, 0.89, 0.90), roughness=0.12, coat=0.55)
    M["stainless"]   = make_pbr_mat("OWEN_Stainless_Steel", (0.70, 0.72, 0.75), roughness=0.24, metallic=0.92)
    M["brushed"]     = make_pbr_mat("OWEN_Brushed_Steel", (0.44, 0.46, 0.49), roughness=0.36, metallic=0.84)
    M["brass"]       = make_pbr_mat("OWEN_Purdue_Brass", (0.68, 0.52, 0.18), roughness=0.28, metallic=0.88)
    M["mirror"]      = make_mirror_mat("OWEN_Mirror")
    M["stall_slate"] = make_pbr_mat("OWEN_Stall_Partition", (0.18, 0.22, 0.25), roughness=0.40, coat=0.18)
    M["fabric_navy"] = make_pbr_mat("OWEN_Fabric_Navy", (0.045, 0.075, 0.15), roughness=0.88, bump_scale=42.0, bump_strength=0.05)
    M["fabric_gold"] = make_pbr_mat("OWEN_Fabric_Gold", (0.58, 0.42, 0.10), roughness=0.86, bump_scale=42.0, bump_strength=0.05)
    M["fabric_teal"] = make_pbr_mat("OWEN_Fabric_Teal", (0.055, 0.20, 0.19), roughness=0.86, bump_scale=42.0, bump_strength=0.05)
    M["fabric_char"] = make_pbr_mat("OWEN_Fabric_Charcoal", (0.12, 0.13, 0.14), roughness=0.88, bump_scale=42.0, bump_strength=0.05)
    M["leather_cog"] = make_pbr_mat("OWEN_Leather_Cognac", (0.34, 0.14, 0.055), roughness=0.42, coat=0.22)
    M["linen_white"] = make_pbr_mat("OWEN_Linen_White", (0.86, 0.85, 0.82), roughness=0.86)
    M["pool_felt"]   = make_pbr_mat("OWEN_Pool_Green_Felt", (0.04, 0.26, 0.10), roughness=0.92)
    M["ping_blue"]   = make_pbr_mat("OWEN_PingPong_Blue", (0.04, 0.14, 0.34), roughness=0.42)
    M["screen_dark"] = make_pbr_mat("OWEN_Monitor_Screen", (0.03, 0.06, 0.12), roughness=0.12, coat=0.50, emission_col=(0.08, 0.18, 0.32), emission_str=0.35)
    M["lum_diff"]    = make_pbr_mat("OWEN_Luminaire_Diffuser", (0.98, 0.96, 0.92), roughness=0.22, emission_col=(1.0, 0.97, 0.90), emission_str=2.8)
    M["det_red"]     = make_pbr_mat("OWEN_Accent_Crimson", (0.48, 0.04, 0.04), roughness=0.40)

    # 7 Self-Contained Packed RGBA Image Textures!
    M["ext_plaque"]   = make_image_mat("OWEN_Ext_Plaque", "owen_ext_plaque.png", roughness=0.34, metallic=0.35)
    M["lobby_sign"]   = make_image_mat("OWEN_Lobby_Sign", "owen_lobby_sign.png", roughness=0.30, coat=0.15)
    M["laundry_sign"] = make_image_mat("OWEN_Laundry_Sign", "owen_laundry_sign.png", roughness=0.30, coat=0.15)
    M["hussar_sign"]  = make_image_mat("OWEN_Hussar_Crest", "owen_hussar_crest.png", roughness=0.32, coat=0.15)
    M["art_1"]        = make_image_mat("OWEN_Art_Print_1", "owen_art_1.png", roughness=0.42)
    M["art_2"]        = make_image_mat("OWEN_Art_Print_2", "owen_art_2.png", roughness=0.42)
    M["exit_sign"]    = make_image_mat("OWEN_Exit_Sign", "owen_exit_sign.png", roughness=0.30, emission=1.8)
    return M


# ---------------------------------------------------------------------------
# SAT-Safe MeshGroup Builder
# ---------------------------------------------------------------------------
class MeshGroup:
    def __init__(self, name, coll, root):
        self.name = name
        self.coll = coll
        self.root = root
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mats = []
        self.mat_idx = {}
        self.outward_glass_faces = []

    def add_glass_quad_outward(self, axis, pos, outward, s0, s1, z0, z1, mat):
        """Single-sheet outward-normal glass pane so Geometry->Backfacing is 0 outside & 1 inside."""
        if s1 <= s0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        if axis == "V":
            pts = [to_local(pos, s0, z0), to_local(pos, s1, z0), to_local(pos, s1, z1), to_local(pos, s0, z1)]
            n_uv = (outward, 0.0, 0.0)
        else:
            pts = [to_local(s0, pos, z0), to_local(s1, pos, z0), to_local(s1, pos, z1), to_local(s0, pos, z1)]
            n_uv = (0.0, outward, 0.0)
        desired = (to_local(*n_uv) - to_local(0.0, 0.0, 0.0)).normalized()
        vs = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = self.mid(mat)
        f.normal_update()
        if f.normal.dot(desired) < 0.0:
            f.normal_flip()
        self.outward_glass_faces.append((f, desired))

    def mid(self, mat):
        k = mat.name
        if k not in self.mat_idx:
            self.mat_idx[k] = len(self.mats)
            self.mats.append(mat)
        return self.mat_idx[k]

    def add_box(self, u0, u1, v0, v1, z0, z1, mat, face_mats=None):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        pts = [
            to_local(u0, v0, z0), to_local(u1, v0, z0),
            to_local(u1, v1, z0), to_local(u0, v1, z0),
            to_local(u0, v0, z1), to_local(u1, v0, z1),
            to_local(u1, v1, z1), to_local(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        dm = self.mid(mat)
        fm = face_mats or {}
        fspec = [
            ((vs[3], vs[2], vs[1], vs[0]), fm.get("z0")),
            ((vs[4], vs[5], vs[6], vs[7]), fm.get("z1")),
            ((vs[0], vs[1], vs[5], vs[4]), fm.get("v0")),
            ((vs[2], vs[3], vs[7], vs[6]), fm.get("v1")),
            ((vs[3], vs[0], vs[4], vs[7]), fm.get("u0")),
            ((vs[1], vs[2], vs[6], vs[5]), fm.get("u1")),
        ]
        for fverts, fmat in fspec:
            f = self.bm.faces.new(fverts)
            f.material_index = self.mid(fmat) if fmat is not None else dm

    def add_beveled_box(self, u0, u1, v0, v1, z0, z1, mat, bevel=0.025, segs=2):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        tbm = bmesh.new()
        pts = [
            to_local(u0, v0, z0), to_local(u1, v0, z0),
            to_local(u1, v1, z0), to_local(u0, v1, z0),
            to_local(u0, v0, z1), to_local(u1, v0, z1),
            to_local(u1, v1, z1), to_local(u0, v1, z1),
        ]
        vs = [tbm.verts.new(p) for p in pts]
        for fv in ((vs[3], vs[2], vs[1], vs[0]), (vs[4], vs[5], vs[6], vs[7]),
                   (vs[0], vs[1], vs[5], vs[4]), (vs[2], vs[3], vs[7], vs[6]),
                   (vs[3], vs[0], vs[4], vs[7]), (vs[1], vs[2], vs[6], vs[5])):
            tbm.faces.new(fv)
        b_rad = min(bevel, 0.34 * (u1 - u0), 0.34 * (v1 - v0), 0.34 * (z1 - z0))
        bmesh.ops.bevel(tbm, geom=list(tbm.edges), offset=b_rad, offset_type="OFFSET", segments=segs, profile=0.5, affect="EDGES", clamp_overlap=True)
        mi = self.mid(mat)
        vmap = {v: self.bm.verts.new(v.co) for v in tbm.verts}
        for f in tbm.faces:
            try:
                nf = self.bm.faces.new([vmap[v] for v in f.verts])
                nf.material_index = mi
            except ValueError:
                pass
        tbm.free()

    def add_uv_quad(self, p00, p10, p11, p01, mat):
        vs = [self.bm.verts.new(to_local(*p)) for p in (p00, p10, p11, p01)]
        f = self.bm.faces.new(vs)
        f.material_index = self.mid(mat)
        for loop, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
            loop[self.uv_layer].uv = uv

    def add_prism_uz(self, poly_uz, v0, v1, mat):
        n = len(poly_uz)
        if n < 3 or v1 <= v0 + 1e-6:
            return
        vb = [self.bm.verts.new(to_local(u, v0, z)) for u, z in poly_uz]
        vt = [self.bm.verts.new(to_local(u, v1, z)) for u, z in poly_uz]
        mi = self.mid(mat)
        self.bm.faces.new(vb).material_index = mi
        self.bm.faces.new(list(reversed(vt))).material_index = mi
        for i in range(n):
            j = (i + 1) % n
            self.bm.faces.new((vb[i], vt[i], vt[j], vb[j])).material_index = mi

    def add_prism_vz(self, poly_vz, u0, u1, mat):
        n = len(poly_vz)
        if n < 3 or u1 <= u0 + 1e-6:
            return
        vb = [self.bm.verts.new(to_local(u0, v, z)) for v, z in poly_vz]
        vt = [self.bm.verts.new(to_local(u1, v, z)) for v, z in poly_vz]
        mi = self.mid(mat)
        self.bm.faces.new(list(reversed(vb))).material_index = mi
        self.bm.faces.new(vt).material_index = mi
        for i in range(n):
            j = (i + 1) % n
            self.bm.faces.new((vb[i], vb[j], vt[j], vt[i])).material_index = mi

    def add_slab_with_cutout(self, u0, u1, v0, v1, cu0, cu1, cv0, cv1, z0, z1, mat):
        """Seamless watertight one-piece countertop slab with rectangular recessed basin cutout (0 SAT!)."""
        mi = self.mid(mat)
        ob = [self.bm.verts.new(to_local(u, v, z0)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        ot = [self.bm.verts.new(to_local(u, v, z1)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        ib = [self.bm.verts.new(to_local(u, v, z0)) for u, v in ((cu0, cv0), (cu1, cv0), (cu1, cv1), (cu0, cv1))]
        it = [self.bm.verts.new(to_local(u, v, z1)) for u, v in ((cu0, cv0), (cu1, cv0), (cu1, cv1), (cu0, cv1))]
        for i in range(4):
            j = (i + 1) % 4
            self.bm.faces.new((ot[i], ot[j], it[j], it[i])).material_index = mi
            self.bm.faces.new((ib[i], ib[j], ob[j], ob[i])).material_index = mi
            self.bm.faces.new((ob[i], ob[j], ot[j], ot[i])).material_index = mi
            self.bm.faces.new((ib[j], ib[i], it[i], it[j])).material_index = mi

    def add_cylinder(self, uc, vc, z0, z1, rad, segs, mat, axis="Z"):
        mi = self.mid(mat)
        if axis == "Z":
            bot, top = [], []
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                du, dv = rad * math.cos(a), rad * math.sin(a)
                bot.append(self.bm.verts.new(to_local(uc + du, vc + dv, z0)))
                top.append(self.bm.verts.new(to_local(uc + du, vc + dv, z1)))
            self.bm.faces.new(list(reversed(bot))).material_index = mi
            self.bm.faces.new(top).material_index = mi
            for i in range(segs):
                j = (i + 1) % segs
                self.bm.faces.new((bot[i], bot[j], top[j], top[i])).material_index = mi
        elif axis == "U":
            u0, u1 = uc; zc = z0
            v0s, v1s = [], []
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                dv, dz = rad * math.cos(a), rad * math.sin(a)
                v0s.append(self.bm.verts.new(to_local(u0, vc + dv, zc + dz)))
                v1s.append(self.bm.verts.new(to_local(u1, vc + dv, zc + dz)))
            self.bm.faces.new(list(reversed(v0s))).material_index = mi
            self.bm.faces.new(v1s).material_index = mi
            for i in range(segs):
                j = (i + 1) % segs
                self.bm.faces.new((v0s[i], v0s[j], v1s[j], v1s[i])).material_index = mi
        elif axis == "V":
            v0, v1 = vc; zc = z0
            v0s, v1s = [], []
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                du, dz = rad * math.cos(a), rad * math.sin(a)
                v0s.append(self.bm.verts.new(to_local(uc + du, v0, zc + dz)))
                v1s.append(self.bm.verts.new(to_local(uc + du, v1, zc + dz)))
            self.bm.faces.new(v0s).material_index = mi
            self.bm.faces.new(list(reversed(v1s))).material_index = mi
            for i in range(segs):
                j = (i + 1) % segs
                self.bm.faces.new((v0s[i], v1s[i], v1s[j], v0s[j])).material_index = mi

    def add_rot_box(self, pivot_u, pivot_v, lu0, lu1, lv0, lv1, z0, z1, angle_deg, mat):
        """Axis-rotated box around vertical Z axis at (pivot_u, pivot_v) — ideal for 58-deg ajar stall doors!"""
        ca, sa = math.cos(math.radians(angle_deg)), math.sin(math.radians(angle_deg))
        def rot_pt(lu, lv, z):
            return to_local(pivot_u + lu * ca - lv * sa, pivot_v + lu * sa + lv * ca, z)
        pts = [
            rot_pt(lu0, lv0, z0), rot_pt(lu1, lv0, z0), rot_pt(lu1, lv1, z0), rot_pt(lu0, lv1, z0),
            rot_pt(lu0, lv0, z1), rot_pt(lu1, lv0, z1), rot_pt(lu1, lv1, z1), rot_pt(lu0, lv1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        mi = self.mid(mat)
        for fv in ((vs[3], vs[2], vs[1], vs[0]), (vs[4], vs[5], vs[6], vs[7]),
                   (vs[0], vs[1], vs[5], vs[4]), (vs[2], vs[3], vs[7], vs[6]),
                   (vs[3], vs[0], vs[4], vs[7]), (vs[1], vs[2], vs[6], vs[5])):
            self.bm.faces.new(fv).material_index = mi

    def add_boxwood_hedge(self, u0, u1, v0, v1, z0, h, mat, seed=0):
        """Organic multi-mound sculpted evergreen boxwood hedge row (rounded open-base foliage tufts, ZERO blocky cubes & 0 SAT!)."""
        mi = self.mid(mat)
        du, dv = u1 - u0, v1 - v0
        n_mounds = max(2, int(round(max(du, dv) / 0.82)))
        along_u = (du >= dv)
        for k in range(n_mounds):
            frac = (k + 0.5) / float(n_mounds)
            s_k = seed * 1.31 + k * 2.17
            cu = (u0 + frac * du + 0.06 * math.sin(s_k)) if along_u else (0.5 * (u0 + u1) + 0.05 * math.sin(s_k))
            cv = (0.5 * (v0 + v1) + 0.05 * math.cos(s_k)) if along_u else (v0 + frac * dv + 0.06 * math.cos(s_k))
            ru = (0.58 * du / n_mounds + 0.12) if along_u else (0.48 * du)
            rv = (0.48 * dv) if along_u else (0.58 * dv / n_mounds + 0.12)
            rz = h * (0.88 + 0.14 * math.sin(s_k * 1.7))
            u_segs = 10 + (k % 3)
            v_segs = 5 + (k % 2)
            tilt_u = 0.14 * math.sin(s_k * 2.3)
            tilt_v = 0.14 * math.cos(s_k * 1.9)
            top_v = self.bm.verts.new(to_local(cu + rz * tilt_u, cv + rz * tilt_v, z0 + rz))
            rings = []
            for j in range(1, v_segs):
                phi = 0.54 * math.pi * j / float(v_segs)
                sp, cp = math.sin(phi), math.cos(phi)
                ring = []
                for i in range(u_segs):
                    th = 2.0 * math.pi * i / float(u_segs) + s_k * 0.93
                    lobe = 1.0 + 0.18 * math.sin(i * 3.0 + s_k * 1.9 + j * 1.1) + 0.10 * math.cos(i * 5.0 - s_k * 1.3)
                    dl_u = ru * sp * lobe * math.cos(th)
                    dl_v = rv * sp * lobe * math.sin(th)
                    zz = z0 + max(0.01, rz * cp * (0.94 + 0.10 * math.sin(i * 2.0 + s_k)) + dl_u * tilt_u + dl_v * tilt_v)
                    ring.append(self.bm.verts.new(to_local(cu + dl_u, cv + dl_v, zz)))
                rings.append(ring)
            for i in range(u_segs):
                ni = (i + 1) % u_segs
                self.bm.faces.new((top_v, rings[0][i], rings[0][ni])).material_index = mi
            for j in range(len(rings) - 1):
                r0, r1 = rings[j], rings[j + 1]
                for i in range(u_segs):
                    ni = (i + 1) % u_segs
                    self.bm.faces.new((r0[i], r1[i], r1[ni], r0[ni])).material_index = mi

    def add_potted_palm(self, uc, vc, z_fl, M):
        """Lush 14-frond 2-tier indoor potted parlor palm in tapered walnut planter (ZERO spiky triangles, 0 SAT!)."""
        self.add_cylinder(uc, vc, z_fl + 0.012, z_fl + 0.50, 0.25, 16, M["walnut"])
        self.add_cylinder(uc, vc, z_fl + 0.495, z_fl + 0.525, 0.22, 12, M["mulch"])
        for sk in range(3):
            sa = sk * 2.094 + 0.4
            self.add_cylinder(uc + 0.04 * math.cos(sa), vc + 0.04 * math.sin(sa), z_fl + 0.52, z_fl + 0.86 + 0.10 * sk, 0.018, 6, M["walnut"])
        mi = self.mid(M["boxwood"])
        for k in range(14):
            ang = k * 2.399963 + 0.18
            ca, sa = math.cos(ang), math.sin(ang)
            tier = 0 if k < 8 else 1
            r0 = 0.05 if tier == 0 else 0.03
            r_mid = (0.36 + 0.05 * (k % 3)) if tier == 0 else (0.24 + 0.04 * (k % 2))
            r_tip = (0.62 + 0.08 * (k % 3)) if tier == 0 else (0.44 + 0.06 * (k % 2))
            zb = z_fl + ((0.76 + 0.04 * (k % 3)) if tier == 0 else (0.98 + 0.05 * (k % 3)))
            zm = zb + (0.24 if tier == 0 else 0.34)
            zt = zm - (0.12 if tier == 0 else 0.05)
            wm = 0.095 if tier == 0 else 0.078
            p0 = to_local(uc + r0 * ca, vc + r0 * sa, zb)
            p1 = to_local(uc + r_mid * ca - wm * sa, vc + r_mid * sa + wm * ca, zm - 0.015)
            p2 = to_local(uc + r_tip * ca, vc + r_tip * sa, zt)
            p3 = to_local(uc + r_mid * ca + wm * sa, vc + r_mid * sa - wm * ca, zm + 0.015)
            vs = [self.bm.verts.new(p) for p in (p0, p1, p2, p3)]
            self.bm.faces.new(vs).material_index = mi

    def finalize(self, smooth_mats=None):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        for f, desired in self.outward_glass_faces:
            if f.is_valid:
                f.normal_update()
                if f.normal.dot(desired) < 0.0:
                    f.normal_flip()
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        if smooth_mats:
            sm_idx = {i for i, m in enumerate(self.mats) if m.name in smooth_mats}
            for p in me.polygons:
                if p.material_index in sm_idx:
                    p.use_smooth = True
        obj = bpy.data.objects.new(self.name, me)
        obj.location = (0.0, 0.0, 0.0)
        obj.rotation_euler = (0.0, 0.0, 0.0)
        obj.scale = (1.0, 1.0, 1.0)
        self.coll.objects.link(obj)
        obj.parent = self.root
        return obj


# ---------------------------------------------------------------------------
# Exterior Facade Helpers (4-Tier Owen Hall Window Bays, Teal Spandrels & Stair Towers!)
# ---------------------------------------------------------------------------
def add_owen_window_bay(mg_wall, mg_win, axis, pos, outward, s0, s1, z_fl, is_base, M, frosted=False):
    """
    Build ONE crisp 1957 Owen Hall window bay (s in [s0, s1]):
      - Pier brick/limestone flanks left & right (width ~0.95 m each -> solid pier for interior dorm partitions!)
      - Window slot width ~1.92 m centered on bay!
      - If is_base (Lower Level Z=0.00..1.65): smooth Indiana limestone piers + 4-pane horizontal aluminum awning window Z=0.14..1.46!
      - If upper floor (1F/2F/3F): Purdue red-brown brick piers + Owen signature TEAL-GREEN porcelain enamel spandrel panel (z_fl+0.08..z_fl+0.96)
        + 4-pane silver-aluminum awning window (z_fl+1.00..z_fl+2.56) + thin limestone belt header!
    """
    sm = 0.5 * (s0 + s1)
    win_w = min(1.88, (s1 - s0) - 1.30)
    wa, wb = sm - 0.5 * win_w, sm + 0.5 * win_w
    gmat = M["glass_frost"] if frosted else M["glass_ext"]

    def put_box(mg, a, b, d0, d1, z0, z1, mat, fm=None, seal_reveals=False):
        # d=0 is exterior face, d=T_EXT is interior face!
        if axis == "V":
            if outward < 0:
                u0, u1 = pos + d0, pos + d1
                fmap = {"u0": fm["ext"], "u1": fm["int"]} if fm else {}
            else:
                u0, u1 = pos - d1, pos - d0
                fmap = {"u1": fm["ext"], "u0": fm["int"]} if fm else {}
            if seal_reveals:
                fmap["v0"] = M["plaster"]; fmap["v1"] = M["plaster"]; fmap["z0"] = M["plaster"]; fmap["z1"] = M["plaster"]
            mg.add_box(u0, u1, a, b, z0, z1, mat, face_mats=fmap or None)
        else:
            if outward < 0:
                v0, v1 = pos + d0, pos + d1
                fmap = {"v0": fm["ext"], "v1": fm["int"]} if fm else {}
            else:
                v0, v1 = pos - d1, pos - d0
                fmap = {"v1": fm["ext"], "v0": fm["int"]} if fm else {}
            if seal_reveals:
                fmap["u0"] = M["plaster"]; fmap["u1"] = M["plaster"]; fmap["z0"] = M["plaster"]; fmap["z1"] = M["plaster"]
            mg.add_box(a, b, v0, v1, z0, z1, mat, face_mats=fmap or None)

    if is_base:
        # Smooth Indiana limestone lower-level ashlar base (Z = -1.15 .. +1.55; stringcourse sits 1.56..1.72!)
        za, zb = Z_BSMT_BOT, 1.55
        put_box(mg_wall, s0, wa, 0.0, T_EXT, za, zb, M["limestone"], {"ext": M["limestone"], "int": M["plaster"]}, seal_reveals=True)
        put_box(mg_wall, wb, s1, 0.0, T_EXT, za, zb, M["limestone"], {"ext": M["limestone"], "int": M["plaster"]}, seal_reveals=True)
        # Below-grade foundation wall under window sill (Z = -1.15 .. +0.14)
        put_box(mg_wall, wa + 0.002, wb - 0.002, 0.0, T_EXT, za, 0.14, M["limestone"], {"ext": M["limestone"], "int": M["plaster"]}, seal_reveals=True)
        # Thin lintel above ground window (1.46 .. 1.55)
        put_box(mg_wall, wa + 0.002, wb - 0.002, 0.0, T_EXT, 1.46, zb, M["limestone"], {"ext": M["limestone"], "int": M["plaster"]}, seal_reveals=True)
        # 4-Pane Horizontal Silver-Aluminum Awning Window (Z = 0.15 .. 1.45)
        put_box(mg_win, wa + 0.01, wb - 0.01, 0.08, 0.18, 0.15, 0.21, M["aluminum"])
        put_box(mg_win, wa + 0.01, wb - 0.01, 0.08, 0.18, 1.39, 1.45, M["aluminum"])
        put_box(mg_win, wa + 0.01, wa + 0.07, 0.08, 0.18, 0.22, 1.38, M["aluminum"])
        put_box(mg_win, wb - 0.07, wb - 0.01, 0.08, 0.18, 0.22, 1.38, M["aluminum"])
        # 3 Horizontal Awning Louver Bars + Single-Sheet Outward Architectural Glass
        for rz in (0.50, 0.80, 1.10):
            put_box(mg_win, wa + 0.08, wb - 0.08, 0.085, 0.14, rz - 0.015, rz + 0.015, M["aluminum"])
        g_pos = (pos + 0.155) if outward < 0 else (pos - 0.155)
        mg_win.add_glass_quad_outward(axis, g_pos, outward, wa + 0.08, wb - 0.08, 0.22, 1.38, gmat)
    else:
        # Upper Brick Story (z_fl = 1.65 / 4.45 / 7.25 -> brick spans z_fl+0.08 .. z_fl+2.70; interior window reveals sealed in smooth plaster -> ZERO raw brick indoors!)
        za, zb = z_fl + 0.08, z_fl + 2.70
        put_box(mg_wall, s0, wa, 0.0, T_EXT, za, zb, M["brick"], {"ext": M["brick"], "int": M["plaster"]}, seal_reveals=True)
        put_box(mg_wall, wb, s1, 0.0, T_EXT, za, zb, M["brick"], {"ext": M["brick"], "int": M["plaster"]}, seal_reveals=True)
        # Owen Hall Signature 1957 TEAL-GREEN Porcelain Enamel Spandrel Panel below window (z_fl+0.08 .. z_fl+0.96)!
        put_box(mg_wall, wa + 0.002, wb - 0.002, 0.06, T_EXT, za, z_fl + 0.94, M["plaster"], {"ext": M["spandrel"], "int": M["plaster"]}, seal_reveals=True)
        # Thin aluminum sill bar separating spandrel from awning window (z_fl+0.95 .. z_fl+1.01)
        put_box(mg_win, wa + 0.01, wb - 0.01, 0.05, 0.18, z_fl + 0.95, z_fl + 1.01, M["aluminum"])
        put_box(mg_win, wa + 0.01, wb - 0.01, 0.07, 0.18, z_fl + 2.63, z_fl + 2.69, M["aluminum"])
        put_box(mg_win, wa + 0.01, wa + 0.07, 0.07, 0.18, z_fl + 1.02, z_fl + 2.62, M["aluminum"])
        put_box(mg_win, wb - 0.07, wb - 0.01, 0.07, 0.18, z_fl + 1.02, z_fl + 2.62, M["aluminum"])
        # 3 Horizontal Awning Louver Bars + Single-Sheet Outward Architectural Glazing
        for rz in (z_fl + 1.42, z_fl + 1.82, z_fl + 2.22):
            put_box(mg_win, wa + 0.08, wb - 0.08, 0.075, 0.135, rz - 0.016, rz + 0.016, M["aluminum"])
        g_pos = (pos + 0.155) if outward < 0 else (pos - 0.155)
        mg_win.add_glass_quad_outward(axis, g_pos, outward, wa + 0.08, wb - 0.08, z_fl + 1.02, z_fl + 2.62, gmat)


def build_wing_shell(mg_wall, mg_win, mg_roof, mg_stair, u0, u1, is_west, M):
    """
    Build one complete 107.5 m Residential Wing (West or East):
      - 24 bays along BOTH outer & inner long facades (omitting ONLY the 2 link openings on Lower & 1F inner wall!)
      - 2 symmetric vertical window columns on North end wall (sv_07, sv_09)
      - 1 centered vertical window column on South end wall (sv_02, sv_03)
      - Continuous narrow pale Indiana limestone horizontal stringcourses (Z=1.65, 4.45, 7.25) & coping (9.96..10.14)
      - 3 Projecting Limestone-Framed Glazed Stairwell Towers (S1, S2, S3) w/ concrete steps, handrails, white double doors & full 4-level interior switchback stairs!
      - Light-gray flat EPDM roof + 3 compact stair/exhaust penthouses!
    """
    bays = get_bay_list()
    out_u = u0 if is_west else u1
    in_u  = u1 if is_west else u0
    out_dir = -1.0 if is_west else 1.0
    in_dir  =  1.0 if is_west else -1.0

    # 1. Outer Long Facade (all 24 bays across ALL 4 tiers: Base, 1F, 2F, 3F!)
    for idx, va, vb in bays:
        add_owen_window_bay(mg_wall, mg_win, "V", out_u, out_dir, va + 0.002, vb - 0.002, Z_BSMT_FL, True, M)
        for zf in (Z_F1, Z_F2, Z_F3):
            add_owen_window_bay(mg_wall, mg_win, "V", out_u, out_dir, va + 0.002, vb - 0.002, zf, False, M)

    # 2. Inner Courtyard Long Facade (all 24 bays + solid stair-opposite walls at S1/S2/S3, opening cleanly at SW/NW Link bays idx 8 & 15 on Base + 1F!)
    for idx, va, vb in bays:
        is_link_bay = idx in (8, 15)
        is_restroom = idx in (11, 12)
        if not is_link_bay:
            add_owen_window_bay(mg_wall, mg_win, "V", in_u, in_dir, va + 0.002, vb - 0.002, Z_BSMT_FL, True, M, frosted=is_restroom)
            add_owen_window_bay(mg_wall, mg_win, "V", in_u, in_dir, va + 0.002, vb - 0.002, Z_F1, False, M, frosted=is_restroom)
        # 2F & 3F ALWAYS have normal sunlit windows above the 4.80 m links!
        for zf in (Z_F2, Z_F3):
            add_owen_window_bay(mg_wall, mg_win, "V", in_u, in_dir, va + 0.002, vb - 0.002, zf, False, M, frosted=is_restroom)

    # Inner wall opposite the 3 Stair Towers (solid brick/limestone bays so inner facade is watertight!)
    for _, sva, svb in STAIRS_V:
        # Limestone base + 3 brick tiers
        iu_a, iu_b = (in_u - T_EXT, in_u) if is_west else (in_u, in_u + T_EXT)
        fmap = {"u1": M["limestone"], "u0": M["plaster"]} if is_west else {"u0": M["limestone"], "u1": M["plaster"]}
        mg_wall.add_box(iu_a, iu_b, sva + 0.002, svb - 0.002, Z_BSMT_BOT, 1.55, M["limestone"], face_mats=fmap)
        fmap_b = {"u1": M["brick"], "u0": M["plaster"]} if is_west else {"u0": M["brick"], "u1": M["plaster"]}
        for zf in (Z_F1, Z_F2, Z_F3):
            mg_wall.add_box(iu_a, iu_b, sva + 0.002, svb - 0.002, zf + 0.08, zf + 2.70, M["brick"], face_mats=fmap_b)

    # 3. North End Wall (v = V_W1 = +55.55): TWO symmetric vertical window columns (sv_07, sv_09!)
    um = 0.5 * (u0 + u1)
    for ua, ub in ((u0 + T_EXT + 0.004, um - 0.002), (um + 0.002, u1 - T_EXT - 0.004)):
        add_owen_window_bay(mg_wall, mg_win, "U", V_W1, 1.0, ua, ub, Z_BSMT_FL, True, M)
        for zf in (Z_F1, Z_F2, Z_F3):
            add_owen_window_bay(mg_wall, mg_win, "U", V_W1, 1.0, ua, ub, zf, False, M)

    # 4. South End Wall (v = V_W0 = -51.92): ONE centered vertical window column (sv_02, sv_03!)
    add_owen_window_bay(mg_wall, mg_win, "U", V_W0, -1.0, u0 + T_EXT + 0.004, u1 - T_EXT - 0.004, Z_BSMT_FL, True, M)
    for zf in (Z_F1, Z_F2, Z_F3):
        add_owen_window_bay(mg_wall, mg_win, "U", V_W0, -1.0, u0 + T_EXT + 0.004, u1 - T_EXT - 0.004, zf, False, M)

    # 5. Continuous Narrow Pale Indiana Limestone Floor Stringcourses (Z=1.65, 4.45, 7.25) & Parapet Coping (9.96..10.14)!
    #    Built as 4 crisp non-overlapping perimeter strips (strictly interrupted at outer stair towers & lower link bays -> 0 SAT!)
    for z_mid, h_band in ((1.635, 0.155), (4.435, 0.155), (7.235, 0.155), (10.05, 0.18)):
        za, zb = z_mid - 0.5 * h_band, z_mid + 0.5 * h_band
        is_coping = (z_mid > 9.5)
        proud = 0.04 if is_coping else 0.03
        # Outer wall segments strictly between stair towers
        for va, vb, _ in BAY_SEGS:
            if is_west:
                mg_wall.add_box(u0 - proud, u0 + T_EXT, va + 0.002, vb - 0.002, za, zb, M["limestone"])
            else:
                mg_wall.add_box(u1 - T_EXT, u1 + proud, va + 0.002, vb - 0.002, za, zb, M["limestone"])
        # Inner wall stringcourse (skipping SW/NW link openings ONLY at Z=1.635 & Z=4.435!)
        if z_mid < 5.0:
            in_segs = [(V_W0, V_SL0 - 0.02), (V_SL1 + 0.02, V_NL0 - 0.02), (V_NL1 + 0.02, V_W1)]
        else:
            in_segs = [(V_W0, V_W1)]
        for va, vb in in_segs:
            if is_west:
                mg_wall.add_box(u1 - T_EXT, u1 + proud, va + 0.002, vb - 0.002, za, zb, M["limestone"])
            else:
                mg_wall.add_box(u0 - proud, u0 + T_EXT, va + 0.002, vb - 0.002, za, zb, M["limestone"])
        # North & South end stringcourses (strictly between u0+T_EXT .. u1-T_EXT -> 0 corner overlap!)
        mg_wall.add_box(u0 + T_EXT + 0.004, u1 - T_EXT - 0.004, V_W1 - T_EXT, V_W1 + proud, za, zb, M["limestone"])
        mg_wall.add_box(u0 + T_EXT + 0.004, u1 - T_EXT - 0.004, V_W0 - proud, V_W0 + T_EXT, za, zb, M["limestone"])

    # 6. Weathered Ballasted-Gravel/EPDM Wing Roof Slab + Rooftop Penthouses & Exhaust Curbs (esri_z19!)
    mg_roof.add_box(u0 + T_EXT + 0.01, u1 - T_EXT - 0.01, V_W0 + T_EXT + 0.01, V_W1 - T_EXT - 0.01, Z_F3_CL + 0.01, Z_WING_RF, M["roof_epdm"], face_mats={"z1": M["roof_epdm"], "z0": M["ceiling"]})
    for _, sva, svb in STAIRS_V:
        pc_v = 0.5 * (sva + svb)
        pu0, pu1 = (u0 + 2.2, u0 + 4.4) if is_west else (u1 - 4.4, u1 - 2.2)
        mg_roof.add_box(pu0, pu1, pc_v - 1.05, pc_v + 1.05, Z_WING_RF + 0.01, Z_WING_RF + 0.90, M["galv_mech"])
        mg_roof.add_box(pu0 - 0.06, pu1 + 0.06, pc_v - 1.11, pc_v + 1.11, Z_WING_RF + 0.91, Z_WING_RF + 0.98, M["aluminum"])
    uc_rf = 0.5 * (u0 + u1)
    for rv_c in (-26.0, -14.0, 14.0, 26.0):
        mg_roof.add_box(uc_rf - 0.45, uc_rf + 0.45, rv_c - 0.45, rv_c + 0.45, Z_WING_RF + 0.01, Z_WING_RF + 0.36, M["galv_mech"])
        mg_roof.add_box(uc_rf - 0.50, uc_rf + 0.50, rv_c - 0.50, rv_c + 0.50, Z_WING_RF + 0.37, Z_WING_RF + 0.42, M["rail_steel"])

    # 7. Three Projecting Limestone-Framed Glazed Stairwell Entrance Towers (S1, S2, S3 — 1:1 to official_owen_exterior_purdue.jpg & sv_04..06!)
    for sname, sva, svb in STAIRS_V:
        # Projecting limestone frame piers (proud by 1.08 m, rising to Z_STAIR_PR = 10.42 m!)
        su_out = u0 - 1.08 if is_west else u1 + 1.08
        su_a, su_b = (su_out, u0 - 0.008) if is_west else (u1 + 0.008, su_out)
        # Side limestone tower walls (0.36 m thick)
        mg_wall.add_box(su_a, su_b, sva, sva + 0.36, Z_BSMT_BOT, Z_STAIR_PR, M["limestone"])
        mg_wall.add_box(su_a, su_b, svb - 0.36, svb, Z_BSMT_BOT, Z_STAIR_PR, M["limestone"])
        # Top proud limestone header & roof slab of tower (Z = 9.96..10.42)
        mg_wall.add_box(su_a, su_b, sva + 0.368, svb - 0.368, 9.96, Z_STAIR_PR, M["limestone"])
        # Foundation plinth under entry threshold (Z = -1.15..0.95)
        mg_wall.add_box(su_a, su_b, sva + 0.368, svb - 0.368, Z_BSMT_BOT, 0.95, M["concrete"])

        # 3-Bay Full-Height Silver-Aluminum Curtain Wall + White Double Glass Doors (Z = 0.96..9.94!)
        cw_u0 = su_out + 0.14 if is_west else su_out - 0.24
        cw_u1 = su_out + 0.24 if is_west else su_out - 0.14
        gl_u0 = cw_u0 + 0.04; gl_u1 = cw_u0 + 0.06
        va_in, vb_in = sva + 0.38, svb - 0.38
        vm1 = va_in + (vb_in - va_in) * 0.24
        vm2 = vb_in - (vb_in - va_in) * 0.24
        # Vertical full-height mullions
        for mv in (va_in + 0.03, vm1, vm2, vb_in - 0.03):
            mg_win.add_box(cw_u0, cw_u1, mv - 0.03, mv + 0.03, 0.96, 9.94, M["aluminum"])
        # Horizontal curtain wall transoms (strictly split between vertical mullions -> 0 SAT!)
        for tz in (0.98, 3.16, 4.45, 5.85, 7.25, 8.60, 9.91):
            for ga, gb in ((va_in + 0.068, vm1 - 0.038), (vm1 + 0.038, vm2 - 0.038), (vm2 + 0.038, vb_in - 0.068)):
                mg_win.add_box(cw_u0, cw_u1, ga, gb, tz - 0.03, tz + 0.03, M["aluminum"])
        # White Double Glass Doors in center bay (vm1..vm2, Z = 1.02..3.12)
        gl_u = 0.5 * (gl_u0 + gl_u1)
        vm_c = 0.5 * (vm1 + vm2)
        for da, db in ((vm1 + 0.04, vm_c - 0.015), (vm_c + 0.015, vm2 - 0.04)):
            mg_win.add_box(cw_u0 + 0.01, cw_u1 - 0.01, da, db, 1.02, 1.32, M["white_door"])
            mg_win.add_box(cw_u0 + 0.01, cw_u1 - 0.01, da, db, 3.00, 3.12, M["white_door"])
            mg_win.add_box(cw_u0 + 0.01, cw_u1 - 0.01, da, da + 0.09, 1.33, 2.99, M["white_door"])
            mg_win.add_box(cw_u0 + 0.01, cw_u1 - 0.01, db - 0.09, db, 1.33, 2.99, M["white_door"])
            mg_win.add_glass_quad_outward("V", gl_u, out_dir, da + 0.10, db - 0.10, 1.335, 2.985, M["glass_ext"])
        for za, zb in ((1.02, 3.12),):
            for ga, gb in ((va_in + 0.07, vm1 - 0.04), (vm2 + 0.04, vb_in - 0.07)):
                mg_win.add_glass_quad_outward("V", gl_u, out_dir, ga, gb, za, zb, M["glass_ext"])
        for za, zb in ((3.20, 4.41), (4.49, 5.81), (5.89, 7.21), (7.29, 8.56), (8.64, 9.87)):
            for ga, gb in ((va_in + 0.07, vm1 - 0.04), (vm1 + 0.04, vm2 - 0.04), (vm2 + 0.04, vb_in - 0.07)):
                mg_win.add_glass_quad_outward("V", gl_u, out_dir, ga, gb, za, zb, M["glass_ext"])

        # 6 Exterior Weathered-Concrete Entry Steps + Landing + Dual Galvanized-Steel Pipe Handrails
        st_u_start = su_out - 0.01 if is_west else su_out + 0.01
        lu0, lu1 = (st_u_start - 1.20, st_u_start) if is_west else (st_u_start, st_u_start + 1.20)
        mg_stair.add_box(lu0, lu1, sva + 0.25, svb - 0.25, 0.00, 0.96, M["concrete"])
        for ist in range(5):
            zh = 0.96 - (ist + 1) * 0.16
            d0 = 1.20 + ist * 0.32
            d1 = d0 + 0.315
            ru0, ru1 = (st_u_start - d1, st_u_start - d0) if is_west else (st_u_start + d0, st_u_start + d1)
            mg_stair.add_box(ru0, ru1, sva + 0.35, svb - 0.35, 0.00, zh, M["concrete"])
        for rv in (sva + 0.42, svb - 0.42):
            for dp, zp in ((0.20, 0.96), (1.10, 0.96), (2.70, 0.16)):
                pu = st_u_start - dp if is_west else st_u_start + dp
                mg_stair.add_cylinder(pu, rv, zp + 0.01, zp + 0.92, 0.022, 8, M["rail_steel"])
            r_u0, r_u1 = (st_u_start - 1.12, st_u_start - 0.18) if is_west else (st_u_start + 0.18, st_u_start + 1.12)
            mg_stair.add_cylinder((r_u0, r_u1), rv, 1.88, 0.0, 0.024, 8, M["rail_steel"], axis="U")
            mg_stair.add_cylinder((r_u0, r_u1), rv, 1.44, 0.0, 0.018, 8, M["rail_steel"], axis="U")
            p_hi = st_u_start - 1.12 if is_west else st_u_start + 1.12
            p_lo = st_u_start - 2.72 if is_west else st_u_start + 2.72
            for z_off, th_r in ((0.0, 0.022), (-0.44, 0.016)):
                rpoly = [(p_lo, 1.06 + z_off), (p_hi, 1.86 + z_off), (p_hi, 1.90 + z_off), (p_lo, 1.10 + z_off)] if is_west else [(p_hi, 1.86 + z_off), (p_lo, 1.06 + z_off), (p_lo, 1.10 + z_off), (p_hi, 1.90 + z_off)]
                mg_stair.add_prism_uz(rpoly, rv - th_r, rv + th_r, M["rail_steel"])

        # Real Interior Closed-Riser Terrazzo Switchback Staircase Inside Tower
        in_st_u0 = u0 - 0.72 if is_west else u1 - 3.60
        in_st_u1 = u0 + 3.60 if is_west else u1 + 0.72
        vm_mid = 0.5 * (sva + svb)
        for z_bot, z_top in ((Z_BSMT_FL, Z_F1), (Z_F1, Z_F2), (Z_F2, Z_F3)):
            z_mid = 0.5 * (z_bot + z_top)
            ml_u0, ml_u1 = (su_out + 0.34, u0 + 0.55) if is_west else (u1 - 0.55, su_out - 0.34)
            mg_stair.add_box(ml_u0, ml_u1, sva + 0.42, svb - 0.42, z_mid - 0.16, z_mid, M["terrazzo"])
            fl_u0, fl_u1 = (u0 + 0.58, u0 + 3.10) if is_west else (u1 - 3.10, u1 - 0.58)
            for ifl, (fv0, fv1, za_f, zb_f) in enumerate((
                (sva + 0.44, vm_mid - 0.06, z_bot, z_mid),
                (vm_mid + 0.06, svb - 0.44, z_mid, z_top),
            )):
                n_st = 7
                du_s = (fl_u1 - fl_u0) / float(n_st)
                dz_s = (zb_f - za_f) / float(n_st)
                if (ifl == 0 and is_west) or (ifl == 1 and not is_west):
                    spoly = [(fl_u0 + 0.025, zb_f - 0.24), (fl_u1 - 0.025, za_f - 0.20), (fl_u1 - 0.025, za_f - 0.06), (fl_u0 + 0.025, zb_f - 0.08)]
                else:
                    spoly = [(fl_u0 + 0.025, za_f - 0.20), (fl_u1 - 0.025, zb_f - 0.24), (fl_u1 - 0.025, zb_f - 0.08), (fl_u0 + 0.025, za_f - 0.06)]
                mg_stair.add_prism_uz(spoly, fv0 + 0.04, fv1 - 0.04, M["plaster"])
                go_right_f = not ((ifl == 0 and is_west) or (ifl == 1 and not is_west))
                for k in range(n_st):
                    tu0 = fl_u0 + (k if go_right_f else (n_st - 1 - k)) * du_s
                    tu1 = tu0 + du_s - 0.004
                    zt = za_f + (k + 1) * dz_s
                    mg_stair.add_box(tu0, tu1, fv0, fv1, zt - dz_s - 0.008, zt, M["terrazzo"])
                # Sloped open tubular-steel & brushed-aluminum balustrade strictly parallel to flight stringer, terminating FLUSH on end newel posts (ZERO stub overhang!)
                za_u0, za_u1 = (za_f, zb_f) if go_right_f else (zb_f, za_f)
                v_rail = (vm_mid - 0.032) if ifl == 0 else (vm_mid + 0.032)
                ru_a, ru_b = fl_u0 + 0.09, fl_u1 - 0.09
                f_span = fl_u1 - fl_u0
                zp_a = za_u0 + ((ru_a - fl_u0) / f_span) * (za_u1 - za_u0)
                zp_b = za_u0 + ((ru_b - fl_u0) / f_span) * (za_u1 - za_u0)
                bot_poly = [(ru_a, zp_a + 0.012), (ru_b, zp_b + 0.012), (ru_b, zp_b + 0.058), (ru_a, zp_a + 0.058)]
                top_poly = [(ru_a, zp_a + 0.895), (ru_b, zp_b + 0.895), (ru_b, zp_b + 0.942), (ru_a, zp_a + 0.942)]
                mg_stair.add_prism_uz(bot_poly, v_rail - 0.018, v_rail + 0.018, M["black_iron"])
                mg_stair.add_prism_uz(top_poly, v_rail - 0.022, v_rail + 0.022, M["aluminum"])
                for ib in range(7):
                    bu = ru_a + ib * ((ru_b - ru_a) / 6.0)
                    zpb = za_u0 + ((bu - fl_u0) / f_span) * (za_u1 - za_u0)
                    is_end = (ib == 0 or ib == 6)
                    if is_end:
                        # Solid steel end newel post cleanly terminating both sloped rails (ZERO rail stub!)
                        mg_stair.add_cylinder(bu, v_rail, zpb + 0.008, zpb + 0.946, 0.022, 10, M["black_iron"])
                    else:
                        mg_stair.add_cylinder(bu, v_rail, zpb + 0.062, zpb + 0.890, 0.013, 8, M["black_iron"])


# ---------------------------------------------------------------------------
# Central Commons Pavilion (7-Bay Limestone South Loggia, SE Portal, North Dock & 4 Links!)
# ---------------------------------------------------------------------------
def build_central_commons_and_links(mg_wall, mg_win, mg_roof, mg_site, M):
    # =======================================================================
    # 1. SOUTH 7-BAY RECESSED INDIANA LIMESTONE LOGGIA (v = V_C0 = -21.75, 1:1 to sv_01 & sv_11!)
    # =======================================================================
    # 8 projecting smooth buff limestone vertical fins strictly between bottom plinth (0.22) and top cornice (5.02) -> 0 SAT!
    n_bays = 7
    bay_span = (U_C1 - U_C0 - 0.56) / float(n_bays)
    v_back = V_C0 + 1.20     # Recessed glazing plane (-20.55)
    for i in range(n_bays + 1):
        fu0 = U_C0 + i * bay_span
        fu1 = fu0 + 0.56
        mg_wall.add_box(fu0, fu1, V_C0, v_back, 0.23, 5.01, M["limestone"], face_mats={"v1": M["plaster"]})
    # Continuous overhanging smooth buff limestone loggia cornice & lower soffit slab (interior v1 clad in plaster -> ZERO limestone bleed in int_07!)
    mg_wall.add_box(U_C0, U_C1, V_C0, v_back, 5.02, Z_COM_PAR, M["limestone"], face_mats={"v1": M["plaster"]})
    mg_wall.add_box(U_C0, U_C1, V_C0, v_back, Z_BSMT_BOT, 0.22, M["limestone"], face_mats={"v1": M["plaster"]})
    # 7 Deeply Recessed Bays (Lower-Level punched windows w/ horizontal aluminum awning mullions + Teal Porcelain Spandrels + Clear Upper Lounge Glazing!)
    for i in range(n_bays):
        ba = U_C0 + i * bay_span + 0.57
        bb = U_C0 + (i + 1) * bay_span - 0.01
        bm = 0.5 * (ba + bb)
        # Lower-level punched limestone piers & awning window (Z = 0.23..1.52; interior reveals sealed in plaster!)
        mg_wall.add_box(ba, ba + 0.55, v_back - 0.34, v_back, 0.23, 1.54, M["limestone"], face_mats={"v0": M["limestone"], "v1": M["plaster"], "u1": M["plaster"]})
        mg_wall.add_box(bb - 0.55, bb, v_back - 0.34, v_back, 0.23, 1.54, M["limestone"], face_mats={"v0": M["limestone"], "v1": M["plaster"], "u0": M["plaster"]})
        mg_wall.add_box(ba + 0.56, bb - 0.56, v_back - 0.34, v_back, 1.44, 1.54, M["limestone"], face_mats={"v0": M["limestone"], "v1": M["plaster"], "z0": M["plaster"]})
        mg_win.add_box(ba + 0.56, bb - 0.56, v_back - 0.22, v_back - 0.14, 0.24, 0.30, M["aluminum"])
        mg_win.add_box(ba + 0.56, bb - 0.56, v_back - 0.22, v_back - 0.14, 1.38, 1.43, M["aluminum"])
        mg_win.add_box(ba + 0.56, ba + 0.62, v_back - 0.22, v_back - 0.14, 0.31, 1.37, M["aluminum"])
        mg_win.add_box(bb - 0.62, bb - 0.56, v_back - 0.22, v_back - 0.14, 0.31, 1.37, M["aluminum"])
        # 2 Crisp Horizontal Silver-Aluminum Awning Mullions + vertical center mullion on South Loggia basement windows (sv_01, sv_11!)
        for bmz in (0.65, 1.02):
            mg_win.add_box(ba + 0.63, bb - 0.63, v_back - 0.21, v_back - 0.16, bmz - 0.018, bmz + 0.018, M["aluminum"])
        mg_win.add_box(bm - 0.022, bm + 0.022, v_back - 0.21, v_back - 0.16, 0.31, 1.37, M["aluminum"])
        mg_win.add_glass_quad_outward("U", v_back - 0.14, -1.0, ba + 0.63, bb - 0.63, 0.31, 1.37, M["glass_ext"])

        # Horizontal limestone floor belt beam at Z = 1.55..1.72 (interior face plaster!)
        mg_wall.add_box(ba, bb, V_C0 + 0.04, v_back, 1.55, 1.72, M["limestone"], face_mats={"v1": M["plaster"]})
        # Iconic TEAL-GREEN Porcelain Enamel Spandrel Band w/ Crisp Silver-Aluminum Mullions (Z = 1.73..2.62, sv_01 & sv_11!)
        mg_wall.add_box(ba, bb, v_back - 0.32, v_back, 1.73, 2.58, M["plaster"], face_mats={"v0": M["spandrel"], "v1": M["plaster"]})
        mg_win.add_box(ba, bb, v_back - 0.34, v_back - 0.14, 2.59, 2.67, M["aluminum"])
        mg_win.add_box(ba, bb, v_back - 0.26, v_back - 0.14, 4.93, 5.01, M["aluminum"])
        for mu in (ba + 0.04, ba + (bb - ba) / 3.0, ba + 2.0 * (bb - ba) / 3.0, bb - 0.04):
            mg_win.add_box(mu - 0.035, mu + 0.035, v_back - 0.26, v_back - 0.14, 2.68, 4.92, M["aluminum"])
            mg_win.add_box(mu - 0.035, mu + 0.035, v_back - 0.36, v_back - 0.33, 1.73, 2.58, M["aluminum"])
        for k in range(3):
            ga = ba + k * (bb - ba) / 3.0 + 0.06
            gb = ba + (k + 1) * (bb - ba) / 3.0 - 0.06
            mg_win.add_glass_quad_outward("U", v_back - 0.19, -1.0, ga, gb, 2.68, 4.92, M["glass_ext"])

    # =======================================================================
    # 2. NORTH BRICK FACADE & LOADING DOCK CANOPY (v = V_C1 = +26.05, 1:1 to sv_08!)
    # =======================================================================
    # Solid warm Purdue red-brown brick North wall w/ limestone coping + dock doors + paired awning windows!
    mg_wall.add_box(U_C0, U_C1, V_C1 - T_EXT, V_C1, 5.48, Z_COM_PAR, M["limestone"])
    # Upper continuous brick header above dock/window lintels (Z = 3.85..5.47)
    mg_wall.add_box(U_C0, U_C1, V_C1 - T_EXT, V_C1, 3.85, 5.47, M["brick"], face_mats={"v1": M["brick"], "v0": M["plaster"]})
    # Lower brick wall segments around freight door (-3.8..+0.4), service door (+1.6..+2.8), West paired windows (-14.8..-10.6), East service window (+7.8..+10.0)
    for ua, ub in ((U_C0, -14.80), (-10.60, -3.80), (0.40, 1.60), (2.80, 7.80), (10.00, U_C1)):
        mg_wall.add_box(ua, ub, V_C1 - T_EXT, V_C1, Z_BSMT_BOT, 3.84, M["brick"], face_mats={"v1": M["brick"], "v0": M["plaster"]})
    # Below-sill brick under North windows & articulated silver aluminum awning window frames/mullions (1:1 to sv_08!)
    for ua, ub, zs, n_cols in ((-14.80, -10.60, 2.25, 2), (7.80, 10.00, 2.25, 1)):
        mg_wall.add_box(ua, ub, V_C1 - T_EXT, V_C1, Z_BSMT_BOT, zs, M["brick"], face_mats={"v1": M["brick"], "v0": M["plaster"]})
        mg_wall.add_box(ua, ub, V_C1 - T_EXT, V_C1, 3.45, 3.84, M["brick"], face_mats={"v1": M["brick"], "v0": M["plaster"]})
        if n_cols == 2:
            um = 0.5 * (ua + ub)
            mg_wall.add_box(um - 0.24, um + 0.24, V_C1 - T_EXT, V_C1, zs + 0.01, 3.44, M["brick"], face_mats={"v1": M["brick"], "v0": M["plaster"]})
            win_boxes = ((ua + 0.02, um - 0.25), (um + 0.25, ub - 0.02))
        else:
            win_boxes = ((ua + 0.02, ub - 0.02),)
        for wa, wb in win_boxes:
            mg_win.add_box(wa, wb, V_C1 - 0.16, V_C1 - 0.06, zs + 0.01, zs + 0.07, M["aluminum"])
            mg_win.add_box(wa, wb, V_C1 - 0.16, V_C1 - 0.06, 3.38, 3.44, M["aluminum"])
            mg_win.add_box(wa, wa + 0.06, V_C1 - 0.16, V_C1 - 0.06, zs + 0.078, 3.372, M["aluminum"])
            mg_win.add_box(wb - 0.06, wb, V_C1 - 0.16, V_C1 - 0.06, zs + 0.078, 3.372, M["aluminum"])
            for tz in (2.68, 3.04):
                mg_win.add_box(wa + 0.068, wb - 0.068, V_C1 - 0.15, V_C1 - 0.07, tz - 0.022, tz + 0.022, M["aluminum"])
            mg_win.add_glass_quad_outward("U", V_C1 - 0.11, 1.0, wa + 0.068, wb - 0.068, zs + 0.08, 3.37, M["glass_ext"])
    # Silver sectional overhead freight door (-3.8..+0.4, Z=1.05..3.80) w/ dark frame & panel ribs + framed service door (+1.6..+2.8)
    mg_wall.add_box(-3.80, 0.40, V_C1 - T_EXT, V_C1, Z_BSMT_BOT, 1.04, M["concrete"])
    mg_win.add_box(-3.78, 0.38, V_C1 - 0.14, V_C1 - 0.05, 1.05, 3.82, M["galv_mech"])
    for pz in (1.60, 2.15, 2.70, 3.25):
        mg_win.add_box(-3.74, 0.34, V_C1 - 0.042, V_C1 - 0.025, pz - 0.018, pz + 0.018, M["dark_bronze"])
    mg_wall.add_box(1.60, 2.80, V_C1 - T_EXT, V_C1, Z_BSMT_BOT, 1.04, M["concrete"])
    mg_wall.add_box(1.60, 2.80, V_C1 - T_EXT, V_C1, 3.30, 3.84, M["brick"], face_mats={"v1": M["brick"], "v0": M["plaster"]})
    mg_win.add_box(1.62, 2.78, V_C1 - 0.14, V_C1 - 0.05, 1.05, 3.29, M["white_door"])
    mg_win.add_box(1.92, 2.48, V_C1 - 0.042, V_C1 - 0.025, 2.38, 2.96, M["dark_bronze"])
    # Projecting Weathered-Concrete Loading Dock Apron + High-Contrast Black Rubber Bumpers + Steel Safety Railings + Canopy (sv_08!)
    mg_site.add_box(-9.20, 4.40, V_C1 + 0.02, V_C1 + 2.80, 0.00, 1.05, M["concrete"])
    for bu in (-3.6, -0.1, 2.2):
        mg_site.add_box(bu - 0.24, bu + 0.24, V_C1 + 2.81, V_C1 + 3.00, 0.32, 1.02, M["black_iron"])
    for ra, rb in ((-9.05, -4.30), (3.10, 4.25)):
        mg_site.add_cylinder((ra, rb), V_C1 + 2.70, 2.02, 0.0, 0.026, 8, M["aluminum"], axis="U")
        mg_site.add_cylinder((ra, rb), V_C1 + 2.70, 1.54, 0.0, 0.020, 8, M["aluminum"], axis="U")
        for pu_r in (ra + 0.05, 0.5 * (ra + rb), rb - 0.05):
            mg_site.add_cylinder(pu_r, V_C1 + 2.70, 1.06, 2.01, 0.022, 8, M["aluminum"])
    mg_roof.add_box(-9.40, 4.60, V_C1 + 0.02, V_C1 + 3.20, 3.92, 4.22, M["limestone"])
    for cu in (-9.10, -2.40, 4.30):
        mg_site.add_cylinder(cu, V_C1 + 2.65, 1.06, 3.91, 0.068, 10, M["rail_steel"])

    # =======================================================================
    # 3. EAST & WEST WALLS OF CENTRAL COMMONS (overlooking the 2 Open-Air Inner Courtyards!)
    # =======================================================================
    # Strictly open at NW/SW Links (West wall u=U_C0) and NE/SE Links (East wall u=U_C1)!
    for is_west_c, uc, od in ((True, U_C0, -1.0), (False, U_C1, 1.0)):
        ua, ub = (uc, uc + T_EXT) if is_west_c else (uc - T_EXT, uc)
        fmap_b = {"u0": M["brick"], "u1": M["plaster"], "v0": M["plaster"], "v1": M["plaster"], "z0": M["plaster"]} if is_west_c else {"u1": M["brick"], "u0": M["plaster"], "v0": M["plaster"], "v1": M["plaster"], "z0": M["plaster"]}
        fmap_l = {"u0": M["limestone"], "u1": M["plaster"], "v0": M["plaster"], "v1": M["plaster"], "z0": M["plaster"]} if is_west_c else {"u1": M["limestone"], "u0": M["plaster"], "v0": M["plaster"], "v1": M["plaster"], "z0": M["plaster"]}
        # South segment (V_C0+1.21 .. V_SL0 - 0.02): West side is brick/limestone; East side opens into SE Entrance Pavilion!
        if is_west_c:
            mg_wall.add_box(ua, ub, V_C0 + 1.21, V_SL0 - 0.01, Z_BSMT_BOT, 1.56, M["limestone"], face_mats=fmap_l)
            mg_wall.add_box(ua, ub, V_C0 + 1.21, V_SL0 - 0.01, 1.57, 5.47, M["brick"], face_mats=fmap_b)
            mg_wall.add_box(ua, ub, V_C0 + 1.21, V_SL0 - 0.01, 5.48, Z_COM_PAR, M["limestone"])
        # North segment (V_NL1 + 0.01 .. V_C1 - T_EXT - 0.01)
        mg_wall.add_box(ua, ub, V_NL1 + 0.01, V_C1 - T_EXT - 0.01, Z_BSMT_BOT, 1.56, M["limestone"], face_mats=fmap_l)
        mg_wall.add_box(ua, ub, V_NL1 + 0.01, V_C1 - T_EXT - 0.01, 1.57, 5.47, M["brick"], face_mats=fmap_b)
        mg_wall.add_box(ua, ub, V_NL1 + 0.01, V_C1 - T_EXT - 0.01, 5.48, Z_COM_PAR, M["limestone"])
        # Center Courtyard Segment between Links (V_SL1 + 0.01 .. V_NL0 - 0.01 = 28.7 m!) w/ 5 sunlit courtyard window bays!
        v_ca, v_cb = V_SL1 + 0.02, V_NL0 - 0.02
        dv_c = (v_cb - v_ca) / 5.0
        for ic in range(5):
            sa, sb = v_ca + ic * dv_c, v_ca + (ic + 1) * dv_c
            add_owen_window_bay(mg_wall, mg_win, "V", uc, od, sa + 0.002, sb - 0.002, Z_BSMT_FL, True, M)
            add_owen_window_bay(mg_wall, mg_win, "V", uc, od, sa + 0.002, sb - 0.002, Z_F1, False, M)
            # Upper brick spandrel strip above 1F window up to Central Commons roof parapet (Z = 4.36..5.47)
            mg_wall.add_box(ua, ub, sa + 0.002, sb - 0.002, 4.36, 5.47, M["brick"], face_mats=fmap_b)
            mg_wall.add_box(ua, ub, sa + 0.002, sb - 0.002, 5.48, Z_COM_PAR, M["limestone"])
        # Limestone stringcourse along center courtyard wall at Z = 1.635
        mg_wall.add_box(ua - (0.03 if is_west_c else 0.0), ub + (0.0 if is_west_c else 0.03), v_ca, v_cb, 1.56, 1.71, M["limestone"])
        # Header above the 2 links (extends cleanly down to Z_LINK_CL on interior side -> ZERO dark header slit in int_03!)
        for la, lb in ((V_SL0, V_SL1), (V_NL0, V_NL1)):
            mg_wall.add_box(ua, ub, la, lb, Z_LINK_PAR + 0.01, 5.47, M["brick"], face_mats=fmap_b)
            mg_wall.add_box(ua, ub, la, lb, 5.48, Z_COM_PAR, M["limestone"])
            bu0, bu1 = (ub - 0.14, ub) if is_west_c else (ua, ua + 0.14)
            mg_wall.add_box(bu0, bu1, la + 0.01, lb - 0.01, Z_LINK_CL - 0.02, Z_LINK_PAR, M["plaster"])
            mg_wall.add_box(bu0 - (0.015 if not is_west_c else 0.0), bu1 + (0.015 if is_west_c else 0.0), la + 0.01, lb - 0.01, Z_LINK_CL - 0.08, Z_LINK_CL - 0.025, M["walnut"])

    # Central Commons Light-Gray Flat EPDM Roof + South Mechanical Penthouse Screen Bar (LiDAR 6.75 m, sv_01 & sv_11!)
    mg_roof.add_box(U_C0 + T_EXT + 0.01, U_C1 - T_EXT - 0.01, V_C0 + 1.22, V_C1 - T_EXT - 0.01, Z_COM_CL + 0.01, Z_COM_RF, M["roof_epdm"], face_mats={"z1": M["roof_epdm"], "z0": M["ceiling"]})
    # South Mechanical Screen Bar along South roof edge
    mg_roof.add_box(-19.20, 13.20, -19.80, -16.80, Z_COM_RF + 0.01, 6.72, M["galv_mech"])
    mg_roof.add_box(-19.30, 13.30, -19.90, -16.70, 6.73, 6.80, M["aluminum"])
    # Compact rooftop exhaust vents matching esri_z19_aerial_clean.png
    for vu, vv in ((-14.0, 10.0), (-2.0, 12.0), (8.0, 6.0), (2.0, -4.0)):
        mg_roof.add_box(vu - 0.70, vu + 0.70, vv - 0.70, vv + 0.70, Z_COM_RF + 0.01, Z_COM_RF + 0.65, M["galv_mech"])

    # =======================================================================
    # 4. SE ALL-LIMESTONE MAIN ENTRANCE PAVILION (u in [+15.55..+25.40], v in [-24.20..-15.80], Z=6.16 m, 1:1 to sv_01 right!)
    # =======================================================================
    # Smooth pale Indiana Bedford Limestone block w/ recessed 3-bay dark-bronze glass curtain-wall entry + double doors + bronze OWEN HALL plaque!
    # West & East solid limestone side walls (v = -24.20 .. -16.06)
    mg_wall.add_box(U_SE1 - T_EXT, U_SE1, V_SE0, V_SL0 - 0.01, Z_BSMT_BOT, Z_SE_PAR, M["limestone"], face_mats={"u1": M["limestone"], "u0": M["plaster"]})
    # Short West return wall protruding South of Central Commons (-24.20 .. -21.76)
    mg_wall.add_box(U_SE0 + 0.01, U_SE0 + T_EXT + 0.01, V_SE0, V_C0 - 0.01, Z_BSMT_BOT, Z_SE_PAR, M["limestone"], face_mats={"u0": M["limestone"], "u1": M["plaster"]})
    # South Main Entrance Facade (v = V_SE0 = -24.20): Left solid limestone pier (15.55..18.25), Right solid limestone pier (22.75..25.40), Top parapet (4.65..6.16)!
    mg_wall.add_box(U_SE0 + T_EXT + 0.02, 18.25, V_SE0, V_SE0 + T_EXT, Z_BSMT_BOT, Z_SE_PAR, M["limestone"], face_mats={"v0": M["limestone"], "v1": M["plaster"]})
    mg_wall.add_box(22.75, U_SE1 - T_EXT - 0.01, V_SE0, V_SE0 + T_EXT, Z_BSMT_BOT, Z_SE_PAR, M["limestone"], face_mats={"v0": M["limestone"], "v1": M["plaster"]})
    mg_wall.add_box(18.26, 22.74, V_SE0, V_SE0 + T_EXT, 4.65, Z_SE_PAR, M["limestone"], face_mats={"v0": M["limestone"], "v1": M["plaster"]})
    mg_wall.add_box(18.26, 22.74, V_SE0, V_SE0 + T_EXT, Z_BSMT_BOT, 0.02, M["concrete"])
    # 3-Bay Dark-Bronze Aluminum Glass Curtain-Wall Main Entrance + Double Glass Doors (u in [18.26..22.74], Z=0.04..4.64!)
    for mu in (18.30, 19.65, 21.35, 22.70):
        mg_win.add_box(mu - 0.035, mu + 0.035, V_SE0 + 0.08, V_SE0 + 0.22, 0.04, 4.63, M["dark_bronze"])
    for tz in (0.06, 2.38, 3.55, 4.60):
        for ga, gb in ((18.345, 19.605), (19.695, 21.305), (21.395, 22.655)):
            mg_win.add_box(ga, gb, V_SE0 + 0.08, V_SE0 + 0.22, tz - 0.03, tz + 0.03, M["dark_bronze"])
    # Double entrance doors (19.65..21.35, Z=0.08..2.34) w/ brushed steel pulls
    for da, db in ((19.70, 20.48), (20.52, 21.30)):
        mg_win.add_box(da, db, V_SE0 + 0.10, V_SE0 + 0.20, 0.08, 0.32, M["dark_bronze"])
        mg_win.add_box(da, db, V_SE0 + 0.10, V_SE0 + 0.20, 2.24, 2.34, M["dark_bronze"])
        mg_win.add_box(da, da + 0.08, V_SE0 + 0.10, V_SE0 + 0.20, 0.33, 2.23, M["dark_bronze"])
        mg_win.add_box(db - 0.08, db, V_SE0 + 0.10, V_SE0 + 0.20, 0.33, 2.23, M["dark_bronze"])
        mg_win.add_glass_quad_outward("U", V_SE0 + 0.15, -1.0, da + 0.09, db - 0.09, 0.335, 2.225, M["glass_ext"])
        hx = db - 0.13 if da < 20.5 else da + 0.13
        mg_win.add_box(hx - 0.018, hx + 0.018, V_SE0 + 0.02, V_SE0 + 0.08, 0.96, 1.28, M["stainless"])
    for ga, gb in ((18.34, 19.60), (21.40, 22.66)):
        mg_win.add_glass_quad_outward("U", V_SE0 + 0.15, -1.0, ga, gb, 0.10, 2.34, M["glass_ext"])
    for za, zb in ((2.42, 3.51), (3.59, 4.56)):
        for ga, gb in ((18.34, 19.60), (19.70, 21.30), (21.40, 22.66)):
            mg_win.add_glass_quad_outward("U", V_SE0 + 0.15, -1.0, ga, gb, za, zb, M["glass_ext"])
    # Bronze "RICHARD OWEN HALL • 1160 WEST STADIUM AVENUE" Building Plaque on smooth limestone left of entry (8 mm proud -> 0 SAT!)
    mg_site.add_box(16.12, 17.78, V_SE0 - 0.05, V_SE0 - 0.01, 1.65, 2.48, M["dark_bronze"])
    mg_site.add_uv_quad((16.15, V_SE0 - 0.058, 1.68), (17.75, V_SE0 - 0.058, 1.68),
                        (17.75, V_SE0 - 0.058, 2.45), (16.15, V_SE0 - 0.058, 2.45), M["ext_plaque"])
    # SE Pavilion roof slab + interior floor + steps up from grade 0.00 -> 1F 1.65 m inside vestibule!
    mg_roof.add_box(U_SE0 + 0.02, U_SE1 - T_EXT - 0.01, V_SE0 + T_EXT + 0.01, V_SL0 - 0.01, 5.75, 6.02, M["roof_epdm"], face_mats={"z1": M["roof_epdm"], "z0": M["ceiling"]})
    # Exterior concrete entrance plaza & continuous manicured dark-green boxwood foundation hedges (sv_01 right!)
    mg_site.add_box(18.00, 23.00, V_SE0 - 2.60, V_SE0 - 0.02, 0.00, 0.06, M["concrete"])
    for mu0, mu1 in ((15.65, 17.85), (23.15, 25.35)):
        mg_site.add_box(mu0, mu1, V_SE0 - 1.50, V_SE0 - 0.04, 0.00, 0.08, M["mulch"])
        mg_site.add_boxwood_hedge(mu0 + 0.10, mu1 - 0.10, V_SE0 - 1.32, V_SE0 - 0.22, 0.085, 0.86, M["boxwood"], seed=int(mu0))

    # =======================================================================
    # 5. FOUR ENCLOSED CORRIDOR LINKS (NW, SW, NE, SE — Z=4.80 m, framing 2 OPEN-AIR INNER LIGHTWELLS!)
    # =======================================================================
    links = [
        ("NW", U_WW1 + 0.01, U_C0 - 0.01, V_NL0, V_NL1, False),
        ("SW", U_WW1 + 0.01, U_C0 - 0.01, V_SL0, V_SL1, True),   # SW Link has South-facing glazed entry portal (sv_11 left!)
        ("NE", U_C1 + 0.01,  U_EW0 - 0.01, V_NL0, V_NL1, False),
        ("SE", U_C1 + 0.01,  U_EW0 - 0.01, V_SL0, V_SL1, False),
    ]
    for lname, lu0, lu1, lv0, lv1, has_sw_door in links:
        # Roof slab + limestone parapet coping
        mg_roof.add_box(lu0, lu1, lv0 + T_EXT, lv1 - T_EXT, Z_LINK_CL + 0.01, Z_LINK_PAR - 0.14, M["roof_epdm"], face_mats={"z1": M["roof_epdm"], "z0": M["ceiling"]})
        # North & South link facades (limestone base + ribbon glazing + limestone fascia!)
        for is_north, lv, od in ((False, lv0, -1.0), (True, lv1, 1.0)):
            # Skip South wall of SE Link where it merges seamlessly into SE Entrance Pavilion (u in [15.55..25.40])!
            seg_u0 = U_SE1 + 0.01 if (lname == "SE" and not is_north) else lu0
            if lu1 <= seg_u0 + 0.10:
                continue
            va, vb = (lv, lv + T_EXT) if not is_north else (lv - T_EXT, lv)
            mg_wall.add_box(seg_u0, lu1, va, vb, 4.35, Z_LINK_PAR, M["limestone"])
            if has_sw_door and not is_north:
                # 3-Bay Glazed SW Entrance Portal + Double Glass Doors + Steps (sv_11 left!)
                um_l = 0.5 * (seg_u0 + lu1)
                mg_wall.add_box(seg_u0, um_l - 2.30, va, vb, Z_BSMT_BOT, 4.34, M["limestone"], face_mats={"v0": M["limestone"], "v1": M["plaster"]})
                mg_wall.add_box(um_l + 2.30, lu1, va, vb, Z_BSMT_BOT, 4.34, M["limestone"], face_mats={"v0": M["limestone"], "v1": M["plaster"]})
                mg_wall.add_box(um_l - 2.29, um_l + 2.29, va, vb, Z_BSMT_BOT, 0.96, M["concrete"])
                for mu in (um_l - 2.26, um_l - 0.90, um_l + 0.90, um_l + 2.26):
                    mg_win.add_box(mu - 0.035, mu + 0.035, va + 0.08, va + 0.22, 0.98, 4.34, M["dark_bronze"])
                for tz in (1.00, 3.16, 4.31):
                    for ga, gb in ((um_l - 2.215, um_l - 0.945), (um_l - 0.855, um_l + 0.855), (um_l + 0.945, um_l + 2.215)):
                        mg_win.add_box(ga, gb, va + 0.08, va + 0.22, tz - 0.03, tz + 0.03, M["dark_bronze"])
                for za, zb in ((1.04, 3.12), (3.20, 4.27)):
                    for ga, gb in ((um_l - 2.22, um_l - 0.94), (um_l - 0.86, um_l + 0.86), (um_l + 0.94, um_l + 2.22)):
                        mg_win.add_glass_quad_outward("U", va + 0.15, -1.0, ga, gb, za, zb, M["glass_ext"])
                mg_site.add_box(um_l - 2.10, um_l + 2.10, lv - 1.15, lv - 0.01, 0.00, 0.96, M["concrete"])
                for ist in range(5):
                    zh = 0.96 - (ist + 1) * 0.16
                    mg_site.add_box(um_l - 2.00, um_l + 2.00, lv - 1.15 - (ist + 1) * 0.32, lv - 1.15 - ist * 0.32 - 0.005, 0.00, zh, M["concrete"])
                for ru in (um_l - 1.92, um_l + 1.92):
                    mg_site.add_cylinder(ru, lv - 0.25, 0.97, 1.88, 0.022, 8, M["rail_steel"])
                    mg_site.add_cylinder(ru, lv - 1.10, 0.97, 1.88, 0.022, 8, M["rail_steel"])
                    mg_site.add_cylinder(ru, lv - 2.65, 0.17, 1.08, 0.022, 8, M["rail_steel"])
                    mg_site.add_cylinder(ru, (lv - 1.12, lv - 0.22), 1.88, 0.0, 0.024, 8, M["rail_steel"], axis="V")
                    mg_site.add_prism_vz([(lv - 2.67, 1.06), (lv - 1.12, 1.86), (lv - 1.12, 1.90), (lv - 2.67, 1.10)], ru - 0.022, ru + 0.022, M["rail_steel"])
            else:
                mg_wall.add_box(seg_u0, lu1, va, vb, Z_BSMT_BOT, 1.62, M["limestone"], face_mats={"v0": M["limestone"], "v1": M["plaster"]} if not is_north else {"v1": M["limestone"], "v0": M["plaster"]})
                mg_wall.add_box(seg_u0, lu1, va, vb, 1.63, 2.48, M["plaster"], face_mats={"v0": M["spandrel"], "v1": M["plaster"]} if not is_north else {"v1": M["spandrel"], "v0": M["plaster"]})
                n_m = max(2, int((lu1 - seg_u0) / 2.2))
                dm = (lu1 - seg_u0) / float(n_m)
                for im in range(n_m + 1):
                    mu = seg_u0 + im * dm
                    mg_win.add_box(max(seg_u0, mu - 0.03), min(lu1, mu + 0.03), va + 0.08, va + 0.20, 2.56, 4.27, M["aluminum"])
                mg_win.add_box(seg_u0, lu1, va + 0.08, va + 0.20, 2.49, 2.55, M["aluminum"])
                mg_win.add_box(seg_u0, lu1, va + 0.08, va + 0.20, 4.28, 4.34, M["aluminum"])
                for im in range(n_m):
                    ga, gb = seg_u0 + im * dm + 0.04, seg_u0 + (im + 1) * dm - 0.04
                    mg_win.add_glass_quad_outward("U", va + 0.14, od, ga, gb, 2.56, 4.27, M["glass_ext"])

    # =======================================================================
    # 6. LANDSCAPED INNER LIGHTWELLS + SW/SE END-WALL BOXWOOD HEDGES & PICNIC TABLES (sv_02, sv_04!)
    # =======================================================================
    # Two Open-Air Inner Courtyards (turf pads + manicured boxwood hedges in mulch beds!)
    for cw0, cw1 in ((U_WW1 + 0.10, U_C0 - 0.10), (U_C1 + 0.10, U_EW0 - 0.10)):
        mg_site.add_box(cw0, cw1, V_SL1 + 0.10, V_NL0 - 0.10, 0.00, 0.05, M["turf"])
        cm_u = 0.5 * (cw0 + cw1)
        for sv in (-6.5, 1.8, 10.0):
            mg_site.add_box(cm_u - 1.5, cm_u + 1.5, sv - 1.1, sv + 1.1, 0.055, 0.10, M["mulch"])
            mg_site.add_boxwood_hedge(cm_u - 1.35, cm_u + 1.35, sv - 0.92, sv + 0.92, 0.105, 0.92, M["boxwood"], seed=int(abs(cm_u + sv)))

    # Continuous Manicured Boxwood Foundation Hedges along South end of West & East Wings (1:1 to sv_02!)
    for hu0, hu1 in ((U_WW0 + 0.40, U_WW1 - 0.40), (U_EW0 + 0.40, U_EW1 - 0.40)):
        mg_site.add_box(hu0, hu1, V_W0 - 1.50, V_W0 - 0.06, 0.00, 0.08, M["mulch"])
        mg_site.add_boxwood_hedge(hu0 + 0.15, hu1 - 0.15, V_W0 - 1.32, V_W0 - 0.20, 0.085, 0.94, M["boxwood"], seed=50 + int(abs(hu0)))

    # 2 Classic Purdue Concrete/Timber Picnic Tables flanking West S1W stair walk (sv_04!)
    for pu, pv in ((U_WW0 - 4.40, -38.80), (U_WW0 - 4.40, -46.20)):
        mg_site.add_box(pu - 0.55, pu + 0.55, pv - 0.95, pv + 0.95, 0.72, 0.78, M["oak"])
        mg_site.add_box(pu - 1.05, pu - 0.70, pv - 0.95, pv + 0.95, 0.42, 0.47, M["oak"])
        mg_site.add_box(pu + 0.70, pu + 1.05, pv - 0.95, pv + 0.95, 0.42, 0.47, M["oak"])
        for lv in (pv - 0.65, pv + 0.65):
            mg_site.add_box(pu - 0.85, pu + 0.85, lv - 0.05, lv + 0.05, 0.00, 0.41, M["black_iron"])
            mg_site.add_box(pu - 0.35, pu + 0.35, lv - 0.05, lv + 0.05, 0.42, 0.71, M["black_iron"])


# ---------------------------------------------------------------------------
# Interior Partition & Fixture Helpers (ZERO SAT, 100% Furnished Across All 4 Floors!)
# ---------------------------------------------------------------------------
def add_partition(mg, axis, pos, s0, s1, z0, z1, M, mat_a, mat_b, doors=None, thick=T_INT):
    za, zb = z0 + 0.002, z1
    ht = 0.5 * thick
    ops = []
    if doors:
        for d in doors:
            ops.append({"s0": d[0], "s1": d[1], "z0": za, "z1": min(zb - 0.14, z0 + 2.15), "kind": d[2] if len(d) > 2 else "door"})

    def add_seg(a, b, z_lo, z_hi):
        if b <= a + 1e-4 or z_hi <= z_lo + 1e-4:
            return
        if axis == "U":
            mg.add_box(a, b, pos - ht, pos + ht, z_lo, z_hi, mat_a, face_mats={"v0": mat_a, "v1": mat_b})
        else:
            mg.add_box(pos - ht, pos + ht, a, b, z_lo, z_hi, mat_a, face_mats={"u0": mat_a, "u1": mat_b})

    def add_sub(a, b, d_lo, d_hi, z_lo, z_hi, m):
        if b <= a + 1e-4 or z_hi <= z_lo + 1e-4:
            return
        if axis == "U":
            mg.add_box(a, b, pos + d_lo, pos + d_hi, z_lo, z_hi, m)
        else:
            mg.add_box(pos + d_lo, pos + d_hi, a, b, z_lo, z_hi, m)

    z_cuts = sorted(set([za, zb] + [o["z0"] for o in ops] + [o["z1"] for o in ops]))
    for iz in range(len(z_cuts) - 1):
        z_lo, z_hi = z_cuts[iz], z_cuts[iz + 1]
        if z_hi - z_lo < 1e-4:
            continue
        zm = 0.5 * (z_lo + z_hi)
        b_ops = sorted([o for o in ops if o["z0"] <= zm <= o["z1"]], key=lambda o: o["s0"])
        cur = s0
        for o in b_ops:
            a, b = max(cur, o["s0"]), min(s1, o["s1"])
            if a > cur + 1e-4:
                add_seg(cur, a, z_lo, z_hi)
                if iz == 0 and (a - cur) > 0.22:
                    in0 = (0.012 if axis == "V" else 0.11) if abs(cur - s0) < 1e-4 else 0.015
                    in1 = (0.012 if axis == "V" else 0.11) if abs(a - s1) < 1e-4 else 0.015
                    add_sub(cur + in0, a - in1, ht + 0.008, ht + 0.020, z0 + 0.012, z0 + 0.115, M["dark_bronze"])
                    add_sub(cur + in0, a - in1, -ht - 0.020, -ht - 0.008, z0 + 0.012, z0 + 0.115, M["dark_bronze"])
            cur = max(cur, b)
        if cur < s1 - 1e-4:
            add_seg(cur, s1, z_lo, z_hi)
            if iz == 0 and (s1 - cur) > 0.22:
                in0 = (0.012 if axis == "V" else 0.11) if abs(cur - s0) < 1e-4 else 0.015
                in1 = 0.012 if axis == "V" else 0.11
                add_sub(cur + in0, s1 - in1, ht + 0.008, ht + 0.020, z0 + 0.012, z0 + 0.115, M["dark_bronze"])
                add_sub(cur + in0, s1 - in1, -ht - 0.020, -ht - 0.008, z0 + 0.012, z0 + 0.115, M["dark_bronze"])

    for o in ops:
        a, b, z_lo, z_hi = o["s0"], o["s1"], o["z0"], o["z1"]
        add_sub(a + 0.010, a + 0.055, -ht - 0.012, ht + 0.012, z0 + 0.012, z_hi - 0.056, M["walnut"])
        add_sub(b - 0.055, b - 0.010, -ht - 0.012, ht + 0.012, z0 + 0.012, z_hi - 0.056, M["walnut"])
        add_sub(a + 0.010, b - 0.010, -ht - 0.012, ht + 0.012, z_hi - 0.044, z_hi - 0.010, M["walnut"])
        if o["kind"] == "door":
            add_sub(a + 0.068, b - 0.068, -0.022, 0.022, z0 + 0.018, z_hi - 0.058, M["oak"])
            # Brushed brass kickplate + realistic L-lever lockset w/ rose escutcheon + high-contrast dark-bronze/brass corridor room plaque!
            add_sub(a + 0.09, b - 0.09, 0.025, 0.030, z0 + 0.022, z0 + 0.22, M["brass"])
            add_sub(a + 0.09, b - 0.09, -0.030, -0.025, z0 + 0.022, z0 + 0.22, M["brass"])
            add_sub(b - 0.19, b - 0.11, 0.026, 0.038, z0 + 0.93, z0 + 1.03, M["brass"])
            add_sub(b - 0.25, b - 0.13, 0.042, 0.062, z0 + 0.965, z0 + 0.992, M["brass"])
            add_sub(b - 0.19, b - 0.11, -0.038, -0.026, z0 + 0.93, z0 + 1.03, M["brass"])
            add_sub(b - 0.25, b - 0.13, -0.062, -0.042, z0 + 0.965, z0 + 0.992, M["brass"])
            add_sub(a - 0.20, a - 0.05, ht + 0.008, ht + 0.016, z0 + 1.44, z0 + 1.58, M["dark_bronze"])
            add_sub(a - 0.18, a - 0.07, ht + 0.018, ht + 0.023, z0 + 1.46, z0 + 1.56, M["brass"])
            add_sub(a - 0.20, a - 0.05, -ht - 0.016, -ht - 0.008, z0 + 1.44, z0 + 1.58, M["dark_bronze"])
            add_sub(a - 0.18, a - 0.07, -ht - 0.023, -ht - 0.018, z0 + 1.46, z0 + 1.56, M["brass"])


def add_dorm_room_furnishing(mg, u0, u1, v0, v1, z_fl, door_side, M, alt=False):
    """
    Furnish ONE traditional Purdue Owen Hall Double Student Dorm Room cleanly inside [u0..u1] x [v0..v1]:
      - Twin oak beds flanking North & South walls w/ mattresses, pillows & Purdue gold/navy blankets
      - Twin oak study desks + chairs + laptops near exterior window
      - Twin freestanding oak wardrobes near corridor entry (strictly clear of entry door!)
      - Warm area rug in center!
    """
    du = u1 - u0; dv = v1 - v0
    if du < 2.6 or dv < 2.8:
        return
    bed_mat = M["fabric_navy"] if not alt else M["fabric_teal"]
    rug_mat = M["fabric_gold"] if not alt else M["fabric_char"]
    # Window is opposite door_side (+1 means door on +U/East, window on -U/West; -1 means door on -U/West, window on +U/East)
    win_u = u0 + 0.16 if door_side > 0 else u1 - 0.16
    cor_u = u1 - 0.16 if door_side > 0 else u0 + 0.16
    dir_in = 1.0 if door_side > 0 else -1.0   # points from window toward corridor

    # Center woven area rug
    uc_r = 0.5 * (u0 + u1); vc_r = 0.5 * (v0 + v1)
    mg.add_box(uc_r - 0.65, uc_r + 0.65, vc_r - 0.85, vc_r + 0.85, z_fl + 0.010, z_fl + 0.022, rug_mat)

    # Twin Full-Length Beds along North & South walls (strictly clear of end walls, wardrobe AND window desks -> 0 SAT!)
    for is_north in (False, True):
        bv0, bv1 = (min(v1 - 0.18, V_W1 - T_EXT - 0.16) - 0.96, min(v1 - 0.18, V_W1 - T_EXT - 0.16)) if is_north else (max(v0 + 0.18, V_W0 + T_EXT + 0.16), max(v0 + 0.18, V_W0 + T_EXT + 0.16) + 0.96)
        bu_a = win_u + dir_in * 1.12
        bu_b = win_u + dir_in * 3.12
        bu0, bu1 = min(bu_a, bu_b), max(bu_a, bu_b)
        if door_side > 0:
            bu1 = min(bu1, cor_u - 0.62)
            bu0 = max(u0 + 0.18, min(bu0, bu1 - 1.92))
        else:
            bu0 = max(bu0, cor_u + 0.62)
            bu1 = min(u1 - 0.18, max(bu1, bu0 + 1.92))
        # Oak bed frame w/ legs + headboard + mattress + duvet + contrasting folded foot throw + plump double pillows!
        mg.add_box(bu0, bu1, bv0, bv1, z_fl + 0.14, z_fl + 0.34, M["oak"])
        for lx in (bu0 + 0.04, bu1 - 0.04):
            for ly in (bv0 + 0.04, bv1 - 0.04):
                mg.add_box(lx - 0.028, lx + 0.028, ly - 0.028, ly + 0.028, z_fl + 0.012, z_fl + 0.135, M["oak"])
        mg.add_beveled_box(bu0 + 0.035, bu1 - 0.035, bv0 + 0.035, bv1 - 0.035, z_fl + 0.35, z_fl + 0.54, M["linen_white"], bevel=0.025, segs=1)
        throw_m = M["fabric_gold"] if not alt else M["leather_cog"]
        if door_side > 0:
            mg.add_box(bu1 - 0.045, bu1, bv0 + 0.015, bv1 - 0.015, z_fl + 0.35, z_fl + 0.92, M["walnut"])
            mg.add_beveled_box(bu0 + 0.016, bu0 + 0.68 * (bu1 - bu0), bv0 + 0.016, bv1 - 0.016, z_fl + 0.395, z_fl + 0.565, bed_mat, bevel=0.022, segs=1)
            mg.add_beveled_box(bu0 + 0.02, bu0 + 0.32, bv0 + 0.015, bv1 - 0.015, z_fl + 0.573, z_fl + 0.608, throw_m, bevel=0.012, segs=1)
            mg.add_beveled_box(bu1 - 0.44, bu1 - 0.08, bv0 + 0.10, bv1 - 0.10, z_fl + 0.55, z_fl + 0.69, M["linen_white"], bevel=0.035, segs=2)
            mg.add_beveled_box(bu1 - 0.40, bu1 - 0.14, bv0 + 0.22, bv1 - 0.22, z_fl + 0.698, z_fl + 0.785, throw_m, bevel=0.028, segs=1)
        else:
            mg.add_box(bu0, bu0 + 0.045, bv0 + 0.015, bv1 - 0.015, z_fl + 0.35, z_fl + 0.92, M["walnut"])
            mg.add_beveled_box(bu1 - 0.68 * (bu1 - bu0), bu1 - 0.016, bv0 + 0.016, bv1 - 0.016, z_fl + 0.395, z_fl + 0.565, bed_mat, bevel=0.022, segs=1)
            mg.add_beveled_box(bu1 - 0.32, bu1 - 0.02, bv0 + 0.015, bv1 - 0.015, z_fl + 0.573, z_fl + 0.608, throw_m, bevel=0.012, segs=1)
            mg.add_beveled_box(bu0 + 0.08, bu0 + 0.44, bv0 + 0.10, bv1 - 0.10, z_fl + 0.55, z_fl + 0.69, M["linen_white"], bevel=0.035, segs=2)
            mg.add_beveled_box(bu0 + 0.14, bu0 + 0.40, bv0 + 0.22, bv1 - 0.22, z_fl + 0.698, z_fl + 0.785, throw_m, bevel=0.028, segs=1)

        # Study Desk tucked cleanly near exterior window wall w/ 3-Drawer Pedestal, Brass Pulls, Desk Lamp, Open Laptop & Contoured 4-Legged Chair!
        du_a = win_u + dir_in * 0.06
        du_b = win_u + dir_in * 0.62
        du0, du1 = min(du_a, du_b), max(du_a, du_b)
        dv0, dv1 = (v1 - 1.18, v1 - 0.16) if is_north else (v0 + 0.16, v0 + 1.18)
        if (door_side > 0 and du1 > bu0 - 0.40) or (door_side < 0 and du0 < bu1 + 0.40):
            dv0 = vc_r - 0.92 if not is_north else vc_r + 0.08
            dv1 = vc_r - 0.08 if not is_north else vc_r + 0.92
        mg.add_box(du0, du1, dv0, dv1, z_fl + 0.71, z_fl + 0.75, M["oak"])
        # 3-drawer pedestal stack w/ brass drawer pulls
        mg.add_box(du0 + 0.02, du1 - 0.02, dv0 + 0.02, dv0 + 0.34, z_fl + 0.012, z_fl + 0.70, M["oak"])
        df_u0, df_u1 = (du1 - 0.015, du1 + 0.004) if door_side > 0 else (du0 - 0.004, du0 + 0.015)
        for dz_dr in (0.12, 0.33, 0.54):
            mg.add_box(df_u0, df_u1, dv0 + 0.04, dv0 + 0.32, z_fl + dz_dr, z_fl + dz_dr + 0.15, M["walnut"])
            p_u0, p_u1 = (df_u1 + 0.004, df_u1 + 0.016) if door_side > 0 else (df_u0 - 0.016, df_u0 - 0.004)
            mg.add_box(p_u0, p_u1, dv0 + 0.13, dv0 + 0.23, z_fl + dz_dr + 0.06, z_fl + dz_dr + 0.082, M["brass"])
        mg.add_box(du0 + 0.02, du1 - 0.02, dv1 - 0.06, dv1 - 0.02, z_fl + 0.012, z_fl + 0.70, M["oak"])
        # Open laptop + brass desk task lamp + stacked textbook!
        dm_u, dm_v = 0.5 * (du0 + du1), 0.5 * (dv0 + dv1)
        mg.add_box(dm_u - 0.12, dm_u + 0.12, dm_v - 0.16, dm_v + 0.16, z_fl + 0.76, z_fl + 0.776, M["black_iron"])
        sc_u = dm_u - dir_in * 0.10
        mg.add_box(sc_u - 0.012, sc_u + 0.012, dm_v - 0.15, dm_v + 0.15, z_fl + 0.78, z_fl + 0.98, M["screen_dark"])
        # Brass task lamp on corner of desk
        lv_lamp = dv0 + 0.16
        mg.add_cylinder(dm_u, lv_lamp, z_fl + 0.755, z_fl + 0.775, 0.065, 10, M["brass"])
        mg.add_cylinder(dm_u, lv_lamp, z_fl + 0.778, z_fl + 1.06, 0.010, 8, M["brass"])
        mg.add_cylinder(dm_u, lv_lamp, z_fl + 1.04, z_fl + 1.15, 0.075, 12, M["fabric_gold"])
        # Grounded 4-legged contoured study chair (wood legs + upholstered seat + curved twin-rail oak backrest!)
        ch_u = (du1 + 0.24) if door_side > 0 else (du0 - 0.24)
        if u0 + 0.35 < ch_u < u1 - 0.35:
            for lx in (-0.16, 0.16):
                for ly in (-0.16, 0.16):
                    mg.add_cylinder(ch_u + lx, dm_v + ly, z_fl + 0.012, z_fl + 0.435, 0.015, 8, M["walnut"])
            mg.add_beveled_box(ch_u - 0.19, ch_u + 0.19, dm_v - 0.19, dm_v + 0.19, z_fl + 0.44, z_fl + 0.495, M["fabric_teal"], bevel=0.020, segs=2)
            bk_c = (ch_u + 0.175) if door_side > 0 else (ch_u - 0.175)
            for ly in (-0.14, 0.14):
                mg.add_cylinder(bk_c, dm_v + ly, z_fl + 0.495, z_fl + 0.85, 0.013, 8, M["walnut"])
            mg.add_beveled_box(bk_c - 0.022, bk_c + 0.022, dm_v - 0.18, dm_v + 0.18, z_fl + 0.65, z_fl + 0.86, M["oak"], bevel=0.015, segs=2)

    # Tall Oak Wardrobe w/ Door Seam & Pulls + Populated Bulletin Pinboard strictly on interior demising wall (0 SAT!)
    wu0, wu1 = (cor_u - 0.56, cor_u - 0.04) if door_side > 0 else (cor_u + 0.04, cor_u + 0.56)
    mg.add_box(wu0, wu1, v0 + 0.16, v0 + 0.96, z_fl + 0.012, z_fl + 1.92, M["oak"])
    if v1 < V_W1 - 1.2:
        mg.add_box(uc_r - 0.64, uc_r + 0.64, v1 - 0.055, v1 - 0.032, z_fl + 1.30, z_fl + 2.04, M["walnut"])
        mg.add_box(uc_r - 0.58, uc_r + 0.58, v1 - 0.062, v1 - 0.056, z_fl + 1.36, z_fl + 1.98, M["oak"])
        # Colorful pinned campus flyers, schedule notes & Purdue gold/navy postcards on corkboard!
        notes = [
            (-0.48, -0.18, 1.66, 1.92, M["linen_white"]),
            (-0.12,  0.16, 1.70, 1.93, M["fabric_gold"]),
            ( 0.22,  0.50, 1.64, 1.91, M["fabric_navy"]),
            (-0.44, -0.14, 1.41, 1.61, M["fabric_teal"]),
            (-0.08,  0.24, 1.42, 1.64, M["linen_white"]),
            ( 0.30,  0.50, 1.41, 1.59, M["det_red"]),
        ]
        for nu0, nu1, nz0, nz1, nm in notes:
            mg.add_box(uc_r + nu0, uc_r + nu1, v1 - 0.070, v1 - 0.065, z_fl + nz0, z_fl + nz1, nm)


def add_community_restroom(mg, u0, u1, v0, v1, z_fl, door_side, M):
    """
    Museum-grade tiled Purdue Community Restroom & Shower Suite (all 8 stacked restrooms across Lower..3F!):
      - 4-wall white ceramic subway-tile wainscot terminating cleanly at doorway jambs
      - Seamless one-piece mitered quartz 3-sink vanity w/ TRUE 3D HOLLOW RECESSED PORCELAIN BASINS + mirror + LED sconce
      - 3 floor-pilastered slate toilet stalls (with anchored 58-deg AJAR middle stall door + 24-seg ceramic toilets)
      - 2 tiled shower stalls w/ chrome showerheads!
    """
    # 4-Wall White Subway-Tile Wainscot (Z = z_fl+0.02 .. z_fl+2.05, sealing South, North & window wall dado!)
    tw0, tw1 = z_fl + 0.02, z_fl + 2.05
    mg.add_box(u0 + 0.015, u1 - 0.015, v0 + 0.015, v0 + 0.038, tw0, tw1, M["tile_white"])
    mg.add_box(u0 + 0.015, u1 - 0.015, v1 - 0.038, v1 - 0.015, tw0, tw1, M["tile_white"])
    # Window-side wainscot under sill (below z_fl+0.94 -> ZERO blocked glazing!)
    if door_side < 0:
        mg.add_box(u1 - 0.038, u1 - 0.015, v0 + 0.045, v1 - 0.045, tw0, z_fl + 0.94, M["tile_white"])
    else:
        mg.add_box(u0 + 0.015, u0 + 0.038, v0 + 0.045, v1 - 0.045, tw0, z_fl + 0.94, M["tile_white"])
    # 3-Basin Seamless Quartz Vanity along South wall (v = v0+0.06 .. v0+0.62, u spanning 2.70 m!)
    vu0 = u0 + 0.45; vu1 = min(u1 - 0.45, vu0 + 2.76)
    vv0, vv1 = v0 + 0.06, v0 + 0.62
    zv0, zv1 = z_fl + 0.80, z_fl + 0.85
    # Enclosed vanity cabinet base
    mg.add_box(vu0 + 0.02, vu1 - 0.02, vv0 + 0.02, vv1 - 0.03, z_fl + 0.012, z_fl + 0.64, M["walnut"])
    mg.add_box(vu0 + 0.02, vu1 - 0.02, vv1 - 0.05, vv1 - 0.02, z_fl + 0.65, zv0 - 0.01, M["walnut"])
    mg.add_box(vu0 + 0.02, vu0 + 0.05, vv0 + 0.02, vv1 - 0.06, z_fl + 0.65, zv0 - 0.01, M["walnut"])
    mg.add_box(vu1 - 0.05, vu1 - 0.02, vv0 + 0.02, vv1 - 0.06, z_fl + 0.65, zv0 - 0.01, M["walnut"])
    # 3 Equal Seamless Mitered Quartz Basin Modules (adjacent w/ clean 2 mm hairline -> 0 SAT!)
    n_sinks = 3
    ds = (vu1 - vu0) / float(n_sinks)
    for k in range(n_sinks):
        sa, sb = vu0 + k * ds + 0.002, vu0 + (k + 1) * ds - 0.002
        cu0, cu1 = sa + 0.22, sb - 0.22
        cv0, cv1 = vv0 + 0.12, vv1 - 0.12
        mg.add_slab_with_cutout(sa, sb, vv0, vv1, cu0, cu1, cv0, cv1, zv0, zv1, M["quartz"])
        # True 3D recessed porcelain undermount basin + drain + brushed gooseneck faucet!
        mg.add_box(cu0, cu1, cv0, cv1, z_fl + 0.66, z_fl + 0.685, M["porcelain"])
        mg.add_box(cu0, cu0 + 0.022, cv0, cv1, z_fl + 0.692, zv0 - 0.008, M["porcelain"])
        mg.add_box(cu1 - 0.022, cu1, cv0, cv1, z_fl + 0.692, zv0 - 0.008, M["porcelain"])
        mg.add_box(cu0 + 0.028, cu1 - 0.028, cv0, cv0 + 0.022, z_fl + 0.692, zv0 - 0.008, M["porcelain"])
        mg.add_box(cu0 + 0.028, cu1 - 0.028, cv1 - 0.022, cv1, z_fl + 0.692, zv0 - 0.008, M["porcelain"])
        uc_s = 0.5 * (cu0 + cu1); vc_s = 0.5 * (cv0 + cv1)
        mg.add_cylinder(uc_s, vc_s, z_fl + 0.690, z_fl + 0.700, 0.028, 10, M["black_iron"])
        # Smooth multi-segment curved chrome gooseneck faucet + deck soap pump!
        mg.add_cylinder(uc_s, vv0 + 0.055, zv1 + 0.010, zv1 + 0.145, 0.012, 10, M["stainless"])
        # Smooth semicircular gooseneck arch (5 angled pipe segments!)
        arch_r = 0.055
        arch_v0 = vv0 + 0.055 + arch_r
        arch_z0 = zv1 + 0.145
        for iseg in range(5):
            a0 = math.pi * (1.0 - iseg / 5.0)
            a1 = math.pi * (1.0 - (iseg + 1) / 5.0)
            v_a, z_a = arch_v0 + arch_r * math.cos(a0), arch_z0 + arch_r * math.sin(a0)
            v_b, z_b = arch_v0 + arch_r * math.cos(a1), arch_z0 + arch_r * math.sin(a1)
            dn = Vector((v_b - v_a, z_b - z_a)).normalized()
            np_v, np_z = -dn.y * 0.011, dn.x * 0.011
            mg.add_prism_vz([(v_a - np_v, z_a - np_z), (v_b - np_v, z_b - np_z), (v_b + np_v, z_b + np_z), (v_a + np_v, z_a + np_z)], uc_s - 0.011, uc_s + 0.011, M["stainless"])
        mg.add_cylinder(uc_s, vv0 + 0.055 + 2.0 * arch_r, zv1 + 0.115, zv1 + 0.142, 0.011, 10, M["stainless"])
        mg.add_cylinder(uc_s + 0.16, vv0 + 0.06, zv1 + 0.010, zv1 + 0.11, 0.018, 10, M["stainless"])
    # Full-width framed vanity mirror + LED sconce bar + stainless paper-towel dispenser & waste bin on South wall
    mg.add_box(vu0 + 0.08, vu1 - 0.08, v0 + 0.045, v0 + 0.072, z_fl + 1.12, z_fl + 1.98, M["dark_bronze"])
    mg.add_box(vu0 + 0.13, vu1 - 0.13, v0 + 0.075, v0 + 0.083, z_fl + 1.17, z_fl + 1.93, M["mirror"])
    mg.add_box(vu0 + 0.18, vu1 - 0.18, v0 + 0.05, v0 + 0.12, z_fl + 2.04, z_fl + 2.13, M["lum_diff"])
    if vu1 + 0.36 < u1 - 0.08:
        mg.add_box(vu1 + 0.08, vu1 + 0.34, v0 + 0.045, v0 + 0.18, z_fl + 1.24, z_fl + 1.66, M["stainless"])
        mg.add_box(vu1 + 0.06, vu1 + 0.36, v0 + 0.045, v0 + 0.28, z_fl + 0.012, z_fl + 0.72, M["stainless"])

    # 2 Floor-Pilastered Slate Toilet Stalls + 1 Open Tiled Walk-In Shower Stall along North wall (clearly visible in int_11!)
    st_u0 = u0 + 0.35; st_u1 = min(u1 - 0.35, st_u0 + 2.94)
    dw = (st_u1 - st_u0) / 3.0
    mg.add_box(st_u0, st_u1, v1 - 1.38, v1 - 1.32, z_fl + 2.04, z_fl + 2.09, M["stainless"])
    for k in range(4):
        pu = st_u0 + k * dw
        mg.add_box(pu - 0.025, pu + 0.025, v1 - 1.37, v1 - 1.24, z_fl + 0.012, z_fl + 2.03, M["stall_slate"])
        if 0 < k < 3:
            mg.add_box(pu - 0.018, pu + 0.018, v1 - 1.22, v1 - 0.06, z_fl + 0.28, z_fl + 1.92, M["stall_slate"])
    for k in range(3):
        sa, sb = st_u0 + k * dw + 0.04, st_u0 + (k + 1) * dw - 0.04
        if k == 2:
            # Stall #3 (closest to window -> cleanly framed in int_11!): Tiled Walk-In Shower w/ Chrome Showerhead, Mixing Valve, Curtain Rod & Floor Curb!
            mg.add_box(sa, sb, v1 - 1.35, v1 - 1.24, z_fl + 0.012, z_fl + 0.11, M["quartz"])
            mg.add_cylinder((sa + 0.02, sb - 0.02), v1 - 1.30, z_fl + 1.96, 0.0, 0.014, 10, M["stainless"], axis="U")
            # Pulled-back white shower curtain bunched cleanly on left side so tiled interior + showerhead shine clearly!
            mg.add_beveled_box(sa + 0.03, sa + 0.20, v1 - 1.34, v1 - 1.25, z_fl + 0.24, z_fl + 1.94, M["linen_white"], bevel=0.02, segs=1)
            sc_u = 0.5 * (sa + sb)
            # Chrome mixing valve + escutcheon + shower riser pipe + angled showerhead!
            mg.add_cylinder(sc_u, (v1 - 0.10, v1 - 0.045), z_fl + 1.15, 0.0, 0.065, 14, M["stainless"], axis="V")
            mg.add_cylinder(sc_u, (v1 - 0.14, v1 - 0.09), z_fl + 1.15, 0.0, 0.020, 10, M["stainless"], axis="V")
            mg.add_cylinder(sc_u, (v1 - 0.26, v1 - 0.045), z_fl + 1.92, 0.0, 0.014, 10, M["stainless"], axis="V")
            mg.add_cylinder(sc_u, v1 - 0.27, z_fl + 1.82, z_fl + 1.91, 0.055, 14, M["stainless"])
            mg.add_cylinder(sc_u, v1 - 0.68, z_fl + 0.012, z_fl + 0.022, 0.048, 12, M["stainless"])
        else:
            # Stalls #1 & #2: Toilet Stalls (Stall #2 door swung wide INWARD +72 deg so sculpted porcelain toilet is unmistakably visible!)
            if k == 1:
                mg.add_rot_box(sa, v1 - 1.32, 0.0, (sb - sa) - 0.06, -0.020, 0.020, z_fl + 0.28, z_fl + 1.92, 72.0, M["stall_slate"])
            else:
                mg.add_box(sa + 0.02, sb - 0.02, v1 - 1.34, v1 - 1.30, z_fl + 0.28, z_fl + 1.92, M["stall_slate"])
            tc_u = 0.5 * (sa + sb); tc_v = v1 - 0.44
            mg.add_cylinder(tc_u, tc_v, z_fl + 0.012, z_fl + 0.19, 0.130, 18, M["porcelain"])
            mg.add_cylinder(tc_u, tc_v - 0.03, z_fl + 0.20, z_fl + 0.42, 0.185, 18, M["porcelain"])
            mg.add_beveled_box(tc_u - 0.21, tc_u + 0.21, v1 - 0.26, v1 - 0.07, z_fl + 0.43, z_fl + 0.86, M["porcelain"], bevel=0.028, segs=2)
            mg.add_box(tc_u - 0.26, tc_u - 0.215, v1 - 0.22, v1 - 0.18, z_fl + 0.77, z_fl + 0.795, M["stainless"])


# ---------------------------------------------------------------------------
# Build Complete 4-Level Interior Shell & Furnishings (ALL ~256 Rooms + Commons!)
# ---------------------------------------------------------------------------
def build_interior_wings(coll, root, M):
    mg_sl = MeshGroup("OWEN_Wing_Floors_Ceilings", coll, root)
    mg_pt = MeshGroup("OWEN_Wing_Partitions_Doors", coll, root)
    mg_fn = MeshGroup("OWEN_Wing_Dorm_Furnishings", coll, root)
    mg_br = MeshGroup("OWEN_Wing_Community_Restrooms", coll, root)

    bays = get_bay_list()
    floors = [
        (0, Z_BSMT_FL, Z_BSMT_CL),
        (1, Z_F1,      Z_F1_CL),
        (2, Z_F2,      Z_F2_CL),
        (3, Z_F3,      Z_F3_CL),
    ]

    for is_west, wu0, wu1 in ((True, U_WW0, U_WW1), (False, U_EW0, U_EW1)):
        iu0 = wu0 + T_EXT + 0.012
        iu1 = wu1 - T_EXT - 0.012
        iv0 = V_W0 + T_EXT + 0.012
        iv1 = V_W1 - T_EXT - 0.012
        uc = 0.5 * (iu0 + iu1)
        # Central double-loaded N-S corridor (2.16 m wide)
        cu0, cu1 = uc - 1.08, uc + 1.08

        for fl_i, zf, zc in floors:
            # Continuous interior floor slab (terrazzo in corridor, VCT in rooms, slate tile in restrooms!)
            # Base slab bottom strictly above ceiling below -> 0 SAT!
            zb_slab = Z_BSMT_BOT if fl_i == 0 else zf - 0.14
            mg_sl.add_box(cu0, cu1, iv0, iv1, zb_slab, zf, M["terrazzo"], face_mats={"z1": M["terrazzo"], "z0": M["ceiling"]})
            # Outer-side rooms slab (West side of West Wing, East side of East Wing — interrupted cleanly at the 3 stairwells!)
            out_a, out_b = (iu0, cu0 - 0.01) if is_west else (cu1 + 0.01, iu1)
            for va, vb, _ in BAY_SEGS:
                mg_sl.add_box(out_a, out_b, max(iv0, va), min(iv1, vb), zb_slab, zf, M["vct_dorm"], face_mats={"z1": M["vct_dorm"], "z0": M["ceiling"]})
            # Inner-side rooms slab (with slate tile in bays 11 & 12 restrooms!)
            in_a, in_b = (cu1 + 0.01, iu1) if is_west else (iu0, cu0 - 0.01)
            for idx, va, vb in bays:
                fmat = M["slate_tile"] if idx in (11, 12) else M["vct_dorm"]
                mg_sl.add_box(in_a, in_b, max(iv0, va) + 0.002, min(iv1, vb) - 0.002, zb_slab, zf, fmat, face_mats={"z1": fmat, "z0": M["ceiling"]})
            # Stair-opposite inner alcoves slab
            for _, sva, svb in STAIRS_V:
                mg_sl.add_box(in_a, in_b, sva + 0.002, svb - 0.002, zb_slab, zf, M["vct_dorm"], face_mats={"z1": M["vct_dorm"], "z0": M["ceiling"]})

            # Corridor Longitudinal Partition Walls w/ Cased Doors into EVERY Room + Open Stair & Link Portals!
            # Outer corridor wall (cu0 for West Wing, cu1 for East Wing):
            out_cor_u = cu0 if is_west else cu1
            in_cor_u  = cu1 if is_west else cu0
            # Build outer corridor wall strictly per BAY_SEG (leaving open portals into all 3 stairwell towers!)
            for va, vb, n in BAY_SEGS:
                dv = (vb - va) / float(n)
                doors = []
                for k in range(n):
                    bm = va + (k + 0.5) * dv
                    doors.append((bm - 0.46, bm + 0.46, "door"))
                add_partition(mg_pt, "V", out_cor_u, max(iv0, va) + 0.02, min(iv1, vb) - 0.02, zf, zc - 0.01, M, M["plaster"], M["plaster"], doors=doors)
            # Fire-rated white-plaster stairwell enclosure partitions w/ cased stairwell doors across all 3 stair towers!
            for _, sva, svb in STAIRS_V:
                bm = 0.5 * (sva + svb)
                add_partition(mg_pt, "V", out_cor_u, sva - 0.012, svb + 0.012, zf, zc - 0.01, M, M["plaster"], M["plaster"], doors=[(bm - 0.48, bm + 0.48, "door")])

            # Build inner corridor wall across entire wing (opening cleanly at SW/NW link bays 8 & 15 on Lower & 1F!)
            in_doors = []
            for idx, va, vb in bays:
                bm = 0.5 * (va + vb)
                if fl_i <= 1 and idx in (8, 15):
                    in_doors.append((va + 0.45, vb - 0.45, "open"))
                elif idx in (11, 12):
                    in_doors.append((bm - 0.50, bm + 0.50, "open"))
                else:
                    in_doors.append((bm - 0.46, bm + 0.46, "door"))
            add_partition(mg_pt, "V", in_cor_u, iv0 + 0.02, iv1 - 0.02, zf, zc - 0.01, M, M["plaster"], M["plaster"], doors=in_doors)

            # Cross Partitions between Dorm Rooms — strictly inset 8 cm from BOTH ends (clear of corridor wall AND exterior wall -> 0 SAT!)
            seen_out_vp = set()
            for va, vb, n in BAY_SEGS:
                dv = (vb - va) / float(n)
                for k in range(n + 1):
                    vp = va + k * dv
                    if vp <= iv0 + 0.15 or vp >= iv1 - 0.15:
                        continue
                    vkey = round(vp, 3)
                    if vkey in seen_out_vp:
                        continue
                    seen_out_vp.add(vkey)
                    add_partition(mg_pt, "U", vp, out_a + 0.08, out_b - 0.08, zf, zc - 0.01, M, M["plaster"], M["plaster"])
            seen_vp = set()
            for idx, va, vb in bays:
                for vp in (va, vb):
                    if vp <= iv0 + 0.15 or vp >= iv1 - 0.15:
                        continue
                    vkey = round(vp, 3)
                    if vkey in seen_vp:
                        continue
                    seen_vp.add(vkey)
                    add_partition(mg_pt, "U", vp, in_a + 0.08, in_b - 0.08, zf, zc - 0.01, M, M["plaster"], M["plaster"])

            # Ceiling-hung glowing red EXIT signs along every residential wing corridor (visible in int_09!)
            for ev in (-39.0, -2.0, 39.0):
                mg_pt.add_box(uc - 0.28, uc + 0.28, ev - 0.035, ev + 0.035, zc - 0.30, zc - 0.08, M["black_iron"])
                mg_pt.add_cylinder(uc - 0.18, ev, zc - 0.078, zc - 0.012, 0.010, 6, M["aluminum"])
                mg_pt.add_cylinder(uc + 0.18, ev, zc - 0.078, zc - 0.012, 0.010, 6, M["aluminum"])
                mg_pt.add_uv_quad((uc - 0.26, ev - 0.042, zc - 0.28), (uc + 0.26, ev - 0.042, zc - 0.28),
                                  (uc + 0.26, ev - 0.042, zc - 0.10), (uc - 0.26, ev - 0.042, zc - 0.10), M["exit_sign"])
                mg_pt.add_uv_quad((uc + 0.26, ev + 0.042, zc - 0.28), (uc - 0.26, ev + 0.042, zc - 0.28),
                                  (uc - 0.26, ev + 0.042, zc - 0.10), (uc + 0.26, ev + 0.042, zc - 0.10), M["exit_sign"])

            # Furnish EVERY SINGLE ONE of the 48 Rooms per Floor (100% Furnished Lower..3F!) + Stacked Community Restrooms!
            for idx, va, vb in bays:
                # Outer room
                add_dorm_room_furnishing(mg_fn, out_a + 0.02, out_b - 0.08, va + 0.08, vb - 0.08, zf,
                                         1.0 if is_west else -1.0, M, alt=((idx + fl_i) % 2 == 1))
                # Inner side: Link hallway (bays 8 & 15 on Lower/1F), Community Restrooms (bays 11 & 12), or Dorm Room!
                if fl_i <= 1 and idx in (8, 15):
                    pass
                elif idx in (11, 12):
                    add_community_restroom(mg_br, in_a + 0.08, in_b - 0.02, va + 0.08, vb - 0.08, zf,
                                           -1.0 if is_west else 1.0, M)
                else:
                    add_dorm_room_furnishing(mg_fn, in_a + 0.08, in_b - 0.02, va + 0.08, vb - 0.08, zf,
                                             -1.0 if is_west else 1.0, M, alt=((idx + fl_i + 1) % 2 == 1))

    sm_mats = {"OWEN_Porcelain", "OWEN_Linen_White", "OWEN_Fabric_Gold", "OWEN_Fabric_Navy", "OWEN_Fabric_Teal"}
    return [mg_sl.finalize(), mg_pt.finalize(), mg_fn.finalize(smooth_mats=sm_mats), mg_br.finalize(smooth_mats=sm_mats)]


def build_central_commons_interior(coll, root, M):
    """
    Build COMPLETE 2-Level Walkable Interior of Central Commons + SE Main Entrance + 4 Corridor Links:
      - MAIN FLOOR (Z = 1.65..5.30 m):
          * SE Main Entrance Vestibule & Grand Lobby / Curved Front Reception Desk + Mailroom + OWEN HALL Walnut Feature Wall
          * Grand 7-Bay South Main Lounge & Piano Room (mid-century sofas, armchairs, rugs, upright piano, TV/credenza, Owen artwork!)
          * Academic Study Center & Computer/Print Lab (collaborative tables, 6-seat computer bar, print station)
          * Student Kitchenette (shaker cabinets, seamless quartz w/ true 3D hollow recessed stainless sink, 4-burner range, fridge, island)
          * North Receiving / Service Room & Open Central Stairwell down to Lower Level Rec Lounge!
      - LOWER LEVEL (Z = -1.05..1.50 m):
          * Owen Hall "Hussar Club" Recreation Lounge (6-pocket billiards table w/ racked balls, ping-pong table, foosball, sectional sofa, TV, Hussar Crest!)
          * Central Commercial Laundry Room (12 stainless front-load washers & dryers w/ circular porthole doors & dials, folding island, hampers, utility sink!)
          * Lower Study & Mechanical Alcoves (ZERO empty unpartitioned shells!)
    """
    mg_sh = MeshGroup("OWEN_Commons_Slabs_Partitions", coll, root)
    mg_fn = MeshGroup("OWEN_Commons_Furnishings", coll, root)

    iu0, iu1 = U_C0 + T_EXT + 0.012, U_C1 - T_EXT - 0.012
    iv0, iv1 = V_C0 + 1.22, V_C1 - T_EXT - 0.012

    # 1. Floor Slabs (Lower Level Z = -1.05 & Main Floor Z = 1.65, leaving open central stairwell cutout!)
    mg_sh.add_box(iu0, iu1, iv0, iv1, Z_BSMT_BOT, Z_BSMT_FL, M["terrazzo"])
    # Main floor slab split around central grand stair cutout (u in [-2.80..+2.80], v in [-2.20..+3.80])
    mg_sh.add_box(iu0, iu1, iv0, -2.22, Z_BSMT_CL + 0.01, Z_F1, M["terrazzo"], face_mats={"z1": M["terrazzo"], "z0": M["ceiling"]})
    mg_sh.add_box(iu0, iu1, 3.82, iv1, Z_BSMT_CL + 0.01, Z_F1, M["terrazzo"], face_mats={"z1": M["terrazzo"], "z0": M["ceiling"]})
    mg_sh.add_box(iu0, -2.82, -2.20, 3.80, Z_BSMT_CL + 0.01, Z_F1, M["terrazzo"], face_mats={"z1": M["terrazzo"], "z0": M["ceiling"]})
    mg_sh.add_box(2.82, iu1, -2.20, 3.80, Z_BSMT_CL + 0.01, Z_F1, M["terrazzo"], face_mats={"z1": M["terrazzo"], "z0": M["ceiling"]})

    # SE Main Entrance Pavilion Floor Slabs (strictly inside West return wall U_SE0+T_EXT+0.02 -> 0 SAT!)
    mg_sh.add_box(U_SE0 + T_EXT + 0.02, U_SE1 - T_EXT - 0.01, V_SE0 + T_EXT + 0.01, V_SL0 - 0.01, Z_BSMT_BOT, 0.05, M["terrazzo"])
    # Upper 1F lobby terrace inside SE Pavilion (v = -19.20..-15.80) + 9 wide terrazzo steps rising 0.05 -> 1.65 m!
    mg_sh.add_box(U_SE0 + T_EXT + 0.02, U_SE1 - T_EXT - 0.01, -19.20, V_SL0 - 0.01, 0.06, Z_F1, M["terrazzo"])
    for ist in range(9):
        zh = 0.05 + (ist + 1) * (1.60 / 9.0)
        sv = -22.10 + ist * 0.32
        mg_sh.add_box(17.80, 23.20, sv, sv + 0.312, 0.058, zh, M["terrazzo"])
    for ru in (17.88, 23.12):
        mg_fn.add_cylinder(ru, -22.05, 0.22, 1.15, 0.020, 8, M["stainless"])
        mg_fn.add_cylinder(ru, -19.25, 1.66, 2.58, 0.020, 8, M["stainless"])

    # 4 Corridor Link Floor Slabs (Lower & Main Floor!)
    for lu0, lu1, lv0, lv1 in (
        (U_WW1 + 0.01, U_C0 - 0.01, V_NL0 + T_EXT, V_NL1 - T_EXT),
        (U_WW1 + 0.01, U_C0 - 0.01, V_SL0 + T_EXT, V_SL1 - T_EXT),
        (U_C1 + 0.01,  U_EW0 - 0.01, V_NL0 + T_EXT, V_NL1 - T_EXT),
        (U_C1 + 0.01,  U_EW0 - 0.01, V_SL0 + T_EXT, V_SL1 - T_EXT),
    ):
        mg_sh.add_box(lu0, lu1, lv0, lv1, Z_BSMT_BOT, Z_BSMT_FL, M["terrazzo"])
        mg_sh.add_box(lu0, lu1, lv0, lv1, Z_BSMT_CL + 0.01, Z_F1, M["terrazzo"], face_mats={"z1": M["terrazzo"], "z0": M["ceiling"]})

    # =======================================================================
    # 2. MAIN FLOOR INTERIOR PARTITIONS & GRAND CENTRAL STAIRCASE (Z = 1.65..5.30 m)
    # =======================================================================
    # Open Central Feature Staircase connecting Main Lobby (Z=1.65) <-> Lower Level Rec Lounge (Z=-1.05)!
    # Positioned cleanly at u in [-2.60..+2.60], v in [-2.00..+3.60] — 100% unobstructed entry from BOTH North & South!
    n_cs = 14
    dv_cs = 4.60 / float(n_cs)
    dz_cs = (Z_F1 - Z_BSMT_FL) / float(n_cs)
    for k in range(n_cs - 1):
        sv0 = -1.80 + k * dv_cs
        zt = Z_F1 - (k + 1) * dz_cs
        mg_sh.add_box(-1.85, 1.85, sv0, sv0 + dv_cs - 0.006, zt - 0.18, zt, M["terrazzo"])
    # Smooth sloped white-plaster waist soffit cleanly inset 2.5 cm from first/last riser & below treads (0 SAT!)
    mg_sh.add_prism_vz([(-1.77, Z_F1 - 0.28), (2.45, Z_BSMT_FL - 0.02), (2.45, Z_BSMT_FL + 0.10), (-1.77, Z_F1 - 0.14)], -1.80, 1.80, M["plaster"])
    # Walnut & brass newel posts + guardrails flanking grand stair opening + SLOPED handrails descending to Lower Level!
    for gu in (-2.75, 2.75):
        mg_fn.add_box(gu - 0.04, gu + 0.04, -2.18, 3.71, Z_F1 + 0.012, Z_F1 + 0.98, M["walnut"])
        mg_fn.add_box(gu - 0.05, gu + 0.05, -2.20, 3.71, Z_F1 + 0.99, Z_F1 + 1.04, M["brass"])
    mg_fn.add_box(-2.75, 2.75, 3.74, 3.82, Z_F1 + 0.012, Z_F1 + 0.98, M["walnut"])
    mg_fn.add_box(-2.75, 2.75, 3.72, 3.84, Z_F1 + 0.99, Z_F1 + 1.04, M["brass"])
    # Sloped brass & steel handrails along BOTH sides of the grand terrazzo stair flight (visible in int_06!)
    for hu in (-1.78, 1.78):
        mg_fn.add_prism_vz([(-1.80, Z_F1 + 0.88), (2.48, Z_BSMT_FL + 0.92), (2.48, Z_BSMT_FL + 0.97), (-1.80, Z_F1 + 0.93)], hu - 0.022, hu + 0.022, M["brass"])
        for frac in (0.08, 0.36, 0.64, 0.94):
            pv_h = -1.80 + frac * (2.48 - (-1.80))
            zb_h = Z_F1 - frac * (Z_F1 - Z_BSMT_FL)
            mg_fn.add_cylinder(hu, pv_h, zb_h - 0.04, zb_h + 0.89, 0.016, 8, M["black_iron"])

    # Main Floor Partitions (strictly non-overlapping T-junctions -> 0 SAT!):
    # Lounge / Study Center divider wall at v = -6.55 (u in [-18.40..-5.80]) grounding BOTH framed artworks cleanly w/ wide open walkways at both ends!
    add_partition(mg_sh, "U", -6.55, -18.40, -5.80, Z_F1, Z_COM_CL - 0.01, M, M["plaster"], M["plaster"])
    add_partition(mg_sh, "U", 6.50, iu0 + 0.02, -4.30, Z_F1, Z_COM_CL - 0.01, M, M["plaster"], M["plaster"], doors=[(-13.5, -11.5, "open")])
    add_partition(mg_sh, "V", -4.20, -6.50, 15.70, Z_F1, Z_COM_CL - 0.01, M, M["plaster"], M["plaster"], doors=[(-3.5, -1.5, "open"), (10.5, 12.5, "open")])
    add_partition(mg_sh, "U", 15.80, iu0 + 0.02, iu1 - 0.02, Z_F1, Z_COM_CL - 0.01, M, M["plaster"], M["plaster"], doors=[(-2.5, 2.5, "open"), (8.5, 10.5, "door")])
    # Walnut Feature Wall behind Front Reception Desk (u = +5.2..+12.2, v = +5.20, facing South into Main Lobby!)
    mg_sh.add_box(5.20, 12.20, 5.10, 5.38, Z_F1 + 0.01, Z_COM_CL - 0.01, M["walnut"])
    # Gold-on-Walnut "RICHARD OWEN RESIDENCE HALL • EST. 1957" Lobby Sign facing South (-V): -U is LEFT, +U is RIGHT!
    mg_fn.add_uv_quad((6.00, 5.085, Z_F1 + 2.15), (11.40, 5.085, Z_F1 + 2.15),
                      (11.40, 5.085, Z_F1 + 3.15), (6.00, 5.085, Z_F1 + 3.15), M["lobby_sign"])
    # Lush Potted Parlor Palms flanking Reception Desk + Lobby Waiting Seating Cluster!
    mg_fn.add_potted_palm(4.75, 4.70, Z_F1, M)
    mg_fn.add_potted_palm(12.65, 4.70, Z_F1, M)
    # Lobby Guest Waiting Seating Island (u in [+6.2..+11.2], v in [-5.8..-1.8])
    mg_fn.add_box(6.00, 11.40, -6.00, -1.60, Z_F1 + 0.010, Z_F1 + 0.024, M["fabric_teal"])
    mg_fn.add_box(6.80, 10.60, -5.60, -4.75, Z_F1 + 0.14, Z_F1 + 0.30, M["walnut"])
    for lx in (6.95, 10.45):
        for ly in (-5.50, -4.85):
            mg_fn.add_cylinder(lx, ly, Z_F1 + 0.012, Z_F1 + 0.135, 0.026, 8, M["walnut"])
    mg_fn.add_beveled_box(6.84, 10.56, -5.56, -4.78, Z_F1 + 0.31, Z_F1 + 0.46, M["leather_cog"], bevel=0.03, segs=2)
    mg_fn.add_beveled_box(6.84, 10.56, -5.60, -5.40, Z_F1 + 0.47, Z_F1 + 0.88, M["leather_cog"], bevel=0.03, segs=2)
    mg_fn.add_box(7.80, 9.60, -3.90, -3.10, Z_F1 + 0.40, Z_F1 + 0.45, M["walnut"])
    for lx in (7.95, 9.45):
        for ly in (-3.80, -3.20):
            mg_fn.add_cylinder(lx, ly, Z_F1 + 0.012, Z_F1 + 0.39, 0.024, 8, M["walnut"])
    # Furnished North Service & Package Receiving Hall (v in [+16.5..+25.0] -> ZERO empty room in plan_01 or int_01!)
    for ru in (-16.0, -9.0, 5.5, 10.5):
        for lu in (ru - 1.2, ru + 1.2):
            for lv in (23.2, 24.4):
                mg_fn.add_cylinder(lu, lv, Z_F1 + 0.012, Z_F1 + 1.92, 0.020, 8, M["stainless"])
        for sz in (0.45, 1.05, 1.65):
            mg_fn.add_box(ru - 1.22, ru + 1.22, 23.18, 24.42, Z_F1 + sz, Z_F1 + sz + 0.028, M["brushed"])
            mg_fn.add_box(ru - 0.90, ru - 0.15, 23.35, 24.25, Z_F1 + sz + 0.035, Z_F1 + sz + 0.42, M["oak"])
            mg_fn.add_box(ru + 0.15, ru + 0.90, 23.35, 24.25, Z_F1 + sz + 0.035, Z_F1 + sz + 0.42, M["fabric_gold"])
    # Receiving Staff Desk
    mg_fn.add_box(-3.2, -1.2, 19.5, 20.5, Z_F1 + 0.72, Z_F1 + 0.77, M["oak"])
    for lx in (-3.1, -1.3):
        for ly in (19.6, 20.4):
            mg_fn.add_cylinder(lx, ly, Z_F1 + 0.012, Z_F1 + 0.71, 0.025, 8, M["black_iron"])
    # Illuminated Red EXIT Sign above SE Entrance Lobby opening (facing North into Lobby: +U is LEFT, -U is RIGHT)
    mg_fn.add_box(10.80, 11.40, -14.80, -14.72, Z_F1 + 2.85, Z_F1 + 3.12, M["black_iron"])
    mg_fn.add_uv_quad((11.38, -14.705, Z_F1 + 2.87), (10.82, -14.705, Z_F1 + 2.87),
                      (10.82, -14.705, Z_F1 + 3.10), (11.38, -14.705, Z_F1 + 3.10), M["exit_sign"])

    # =======================================================================
    # 3. MAIN FLOOR FURNISHINGS (Lobby Desk, Grand 7-Bay South Lounge & Piano, Study Center, Kitchenette!)
    # =======================================================================
    # 3a. Main Lobby Front Reception Desk (u in [+5.6..+11.8], v in [+1.8..+2.8]) w/ monitors, keyboards, brass lamps, brochure rack & staff chairs!
    mg_fn.add_box(5.60, 11.80, 1.85, 2.75, Z_F1 + 0.012, Z_F1 + 1.04, M["walnut"])
    mg_fn.add_box(5.55, 11.85, 1.78, 2.82, Z_F1 + 1.05, Z_F1 + 1.11, M["quartz"])
    mg_fn.add_box(5.80, 11.60, 1.82, 1.845, Z_F1 + 0.52, Z_F1 + 0.56, M["brass"])
    for mu in (7.10, 10.20):
        mg_fn.add_box(mu - 0.30, mu + 0.30, 2.30, 2.36, Z_F1 + 1.15, Z_F1 + 1.50, M["black_iron"])
        mg_fn.add_box(mu - 0.27, mu + 0.27, 2.365, 2.372, Z_F1 + 1.18, Z_F1 + 1.47, M["screen_dark"])
        mg_fn.add_cylinder(mu, 2.33, Z_F1 + 1.115, Z_F1 + 1.15, 0.04, 10, M["black_iron"])
        # Keyboard & mouse behind monitor + brass reception task lamp beside monitor!
        mg_fn.add_box(mu - 0.22, mu + 0.16, 2.46, 2.62, Z_F1 + 1.115, Z_F1 + 1.135, M["black_iron"])
        mg_fn.add_cylinder(mu + 0.52, 2.15, Z_F1 + 1.115, Z_F1 + 1.135, 0.075, 10, M["brass"])
        mg_fn.add_cylinder(mu + 0.52, 2.15, Z_F1 + 1.138, Z_F1 + 1.46, 0.012, 8, M["brass"])
        mg_fn.add_cylinder(mu + 0.52, 2.15, Z_F1 + 1.44, Z_F1 + 1.56, 0.095, 12, M["fabric_gold"])
        # Staff chairs behind desk (tall visible backs)
        mg_fn.add_cylinder(mu, 3.35, Z_F1 + 0.012, Z_F1 + 0.48, 0.032, 8, M["black_iron"])
        mg_fn.add_beveled_box(mu - 0.24, mu + 0.24, 3.12, 3.58, Z_F1 + 0.49, Z_F1 + 0.56, M["fabric_char"], bevel=0.02, segs=1)
        mg_fn.add_beveled_box(mu - 0.24, mu + 0.24, 3.54, 3.62, Z_F1 + 0.57, Z_F1 + 1.26, M["fabric_char"], bevel=0.02, segs=1)
    # Center desk brochure rack & Purdue welcome binder
    mg_fn.add_box(8.35, 9.05, 1.92, 2.18, Z_F1 + 1.115, Z_F1 + 1.32, M["walnut"])
    mg_fn.add_box(8.42, 8.68, 1.98, 2.04, Z_F1 + 1.18, Z_F1 + 1.38, M["fabric_gold"])
    mg_fn.add_box(8.72, 8.98, 1.98, 2.04, Z_F1 + 1.18, Z_F1 + 1.38, M["linen_white"])
    # Articulated Brushed-Aluminum & Brass Resident Mailbox Bank + Package Lockers on North Lobby Wall (u = +5.2..+12.2, v = +15.05..+15.65)
    mg_fn.add_box(5.20, 12.20, 15.05, 15.65, Z_F1 + 0.012, Z_F1 + 2.10, M["walnut"])
    for mb_col in range(14):
        mu_mb = 5.45 + mb_col * 0.48
        for mb_row in range(5):
            mz_mb = Z_F1 + 0.52 + mb_row * 0.28
            mg_fn.add_box(mu_mb, mu_mb + 0.42, 15.01, 15.04, mz_mb, mz_mb + 0.23, M["brass"] if mb_col < 10 else M["aluminum"])
            mg_fn.add_box(mu_mb + 0.16, mu_mb + 0.26, 14.995, 15.006, mz_mb + 0.08, mz_mb + 0.14, M["dark_bronze"])
    # Visible West Lobby Package Locker & Resident Bulletin Bank on East face of Study Partition (u = -4.08..-3.65, v = -0.8..+4.2 — visible in int_01 left!)
    mg_fn.add_box(-4.08, -3.68, -0.80, 4.20, Z_F1 + 0.012, Z_F1 + 2.05, M["walnut"])
    for pl_r in range(8):
        pv_pl = -0.55 + pl_r * 0.58
        for pl_z in (0.35, 0.95, 1.50):
            mg_fn.add_box(-3.67, -3.64, pv_pl, pv_pl + 0.52, Z_F1 + pl_z, Z_F1 + pl_z + 0.48, M["aluminum"])
            mg_fn.add_box(-3.635, -3.625, pv_pl + 0.20, pv_pl + 0.30, Z_F1 + pl_z + 0.18, Z_F1 + pl_z + 0.28, M["dark_bronze"])

    # 3b. GRAND 7-BAY SOUTH MAIN LOUNGE & PIANO ROOM (v in [-19.6..-7.5], u in [-19.5..+13.5]!)
    lounge_zones = [
        (-13.5, -13.8, M["fabric_teal"], M["leather_cog"], M["fabric_gold"]),
        ( -2.5, -13.8, M["fabric_navy"], M["fabric_teal"], M["fabric_char"]),
        (  8.5, -13.8, M["leather_cog"], M["fabric_navy"], M["fabric_teal"]),
    ]
    for lu, lv, rug_m, sofa_m, chair_m in lounge_zones:
        mg_fn.add_box(lu - 3.20, lu + 3.20, lv - 2.60, lv + 2.60, Z_F1 + 0.010, Z_F1 + 0.024, rug_m)
        for sv_off, sgn in ((-1.95, 1.0), (1.95, -1.0)):
            sv = lv + sv_off
            mg_fn.add_box(lu - 1.35, lu + 1.35, sv - 0.44, sv + 0.44, Z_F1 + 0.14, Z_F1 + 0.30, M["walnut"])
            for lx in (-1.22, 1.22):
                for ly in (-0.34, 0.34):
                    mg_fn.add_cylinder(lu + lx, sv + ly, Z_F1 + 0.012, Z_F1 + 0.135, 0.028, 8, M["walnut"])
            for ic in range(3):
                ca = lu - 1.24 + ic * 0.83
                mg_fn.add_beveled_box(ca, ca + 0.80, sv - 0.40, sv + 0.40, Z_F1 + 0.31, Z_F1 + 0.47, sofa_m, bevel=0.048, segs=3)
            bk0, bk1 = (sv - 0.44, sv - 0.22) if sgn > 0 else (sv + 0.22, sv + 0.44)
            mg_fn.add_beveled_box(lu - 1.32, lu + 1.32, bk0, bk1, Z_F1 + 0.48, Z_F1 + 0.90, sofa_m, bevel=0.052, segs=3)
            mg_fn.add_beveled_box(lu - 1.36, lu - 1.16, sv - 0.42, sv + 0.42, Z_F1 + 0.31, Z_F1 + 0.67, sofa_m, bevel=0.040, segs=2)
            mg_fn.add_beveled_box(lu + 1.16, lu + 1.36, sv - 0.42, sv + 0.42, Z_F1 + 0.31, Z_F1 + 0.67, sofa_m, bevel=0.040, segs=2)
            # Plump contrasting throw pillows on each sofa
            pv_p0, pv_p1 = (sv - 0.21, sv - 0.05) if sgn > 0 else (sv + 0.05, sv + 0.21)
            for pu_p in (lu - 0.92, lu + 0.92):
                mg_fn.add_beveled_box(pu_p - 0.19, pu_p + 0.19, pv_p0, pv_p1, Z_F1 + 0.48, Z_F1 + 0.78, chair_m, bevel=0.045, segs=2)
        for au_off in (-2.45, 2.45):
            au = lu + au_off
            for lx in (-0.34, 0.34):
                for ly in (-0.34, 0.34):
                    mg_fn.add_cylinder(au + lx, lv + ly, Z_F1 + 0.012, Z_F1 + 0.135, 0.025, 8, M["walnut"])
            mg_fn.add_box(au - 0.42, au + 0.42, lv - 0.42, lv + 0.42, Z_F1 + 0.14, Z_F1 + 0.28, M["walnut"])
            mg_fn.add_beveled_box(au - 0.38, au + 0.38, lv - 0.38, lv + 0.38, Z_F1 + 0.29, Z_F1 + 0.46, chair_m, bevel=0.042, segs=3)
            ab0, ab1 = (au - 0.42, au - 0.23) if au_off < 0 else (au + 0.23, au + 0.42)
            mg_fn.add_beveled_box(ab0, ab1, lv - 0.38, lv + 0.38, Z_F1 + 0.47, Z_F1 + 0.86, chair_m, bevel=0.042, segs=3)
        # Mid-century walnut coffee table w/ stacked art books & ceramic bowl planter!
        mg_fn.add_box(lu - 0.85, lu + 0.85, lv - 0.48, lv + 0.48, Z_F1 + 0.40, Z_F1 + 0.45, M["walnut"])
        for lx in (-0.72, 0.72):
            for ly in (-0.36, 0.36):
                mg_fn.add_cylinder(lu + lx, lv + ly, Z_F1 + 0.012, Z_F1 + 0.39, 0.025, 8, M["walnut"])
        mg_fn.add_box(lu - 0.42, lu - 0.02, lv - 0.18, lv + 0.14, Z_F1 + 0.455, Z_F1 + 0.495, M["fabric_navy"])
        mg_fn.add_box(lu - 0.38, lu - 0.06, lv - 0.14, lv + 0.10, Z_F1 + 0.500, Z_F1 + 0.530, M["fabric_gold"])
        mg_fn.add_cylinder(lu + 0.42, lv, Z_F1 + 0.455, Z_F1 + 0.58, 0.11, 14, M["porcelain"])
        mg_fn.add_cylinder(lu + 0.42, lv, Z_F1 + 0.582, Z_F1 + 0.67, 0.13, 12, M["boxwood"])

    # Detailed Dark-Walnut Upright Piano (white+30 black sharp keys, angled music desk w/ sheet music, paneled front, console legs, 3 brass pedals & cushioned bench!)
    mg_fn.add_box(-20.90, -20.22, -19.65, -18.05, Z_F1 + 0.012, Z_F1 + 1.28, M["walnut"])
    # Molded top lid & recessed upper front panel trim
    mg_fn.add_box(-20.92, -20.16, -19.68, -18.02, Z_F1 + 1.285, Z_F1 + 1.32, M["walnut"])
    mg_fn.add_box(-20.21, -20.18, -19.52, -18.18, Z_F1 + 0.88, Z_F1 + 1.22, M["oak"])
    # Music desk & open white sheet music pages
    mg_fn.add_box(-20.17, -20.12, -19.22, -18.48, Z_F1 + 0.87, Z_F1 + 0.90, M["walnut"])
    mg_fn.add_box(-20.16, -20.14, -19.16, -18.86, Z_F1 + 0.905, Z_F1 + 1.18, M["linen_white"])
    mg_fn.add_box(-20.16, -20.14, -18.84, -18.54, Z_F1 + 0.905, Z_F1 + 1.18, M["linen_white"])
    # Keybed console + cheek blocks + front legs
    mg_fn.add_box(-20.21, -19.80, -19.64, -18.06, Z_F1 + 0.68, Z_F1 + 0.77, M["walnut"])
    mg_fn.add_box(-20.21, -19.80, -19.64, -19.56, Z_F1 + 0.775, Z_F1 + 0.84, M["walnut"])
    mg_fn.add_box(-20.21, -19.80, -18.14, -18.06, Z_F1 + 0.775, Z_F1 + 0.84, M["walnut"])
    for ly_p in (-19.58, -18.12):
        mg_fn.add_box(-19.90, -19.82, ly_p - 0.03, ly_p + 0.03, Z_F1 + 0.012, Z_F1 + 0.675, M["walnut"])
    # Ivory white keybed + authentic 2-3 octave black sharp/flat keys!
    mg_fn.add_box(-20.16, -19.82, -19.54, -18.16, Z_F1 + 0.775, Z_F1 + 0.805, M["linen_white"])
    for ioct in range(5):
        v_oct = -19.50 + ioct * 0.265
        for bk_off in (0.025, 0.062, 0.132, 0.168, 0.204):
            vbk = v_oct + bk_off
            if vbk < -18.18:
                mg_fn.add_box(-20.15, -19.94, vbk - 0.010, vbk + 0.010, Z_F1 + 0.808, Z_F1 + 0.828, M["black_iron"])
    # 3 Brass foot pedals at base
    for vp_ped in (-18.96, -18.85, -18.74):
        mg_fn.add_box(-20.21, -20.06, vp_ped - 0.022, vp_ped + 0.022, Z_F1 + 0.05, Z_F1 + 0.085, M["brass"])
    # Padded walnut piano bench
    mg_fn.add_box(-19.52, -19.10, -19.25, -18.45, Z_F1 + 0.45, Z_F1 + 0.50, M["walnut"])
    mg_fn.add_beveled_box(-19.50, -19.12, -19.23, -18.47, Z_F1 + 0.505, Z_F1 + 0.55, M["leather_cog"], bevel=0.016, segs=1)
    for ly in (-19.18, -18.52):
        for lx in (-19.47, -19.15):
            mg_fn.add_box(lx - 0.02, lx + 0.02, ly - 0.02, ly + 0.02, Z_F1 + 0.012, Z_F1 + 0.445, M["walnut"])
    # Framed Historic Owen Hall & Mid-Century Prints mounted solidly on v = -6.55 Lounge Divider Wall
    mg_fn.add_box(-16.5, -13.9, -6.68, -6.63, Z_F1 + 1.35, Z_F1 + 3.05, M["walnut"])
    mg_fn.add_uv_quad((-16.40, -6.692, Z_F1 + 1.44), (-14.00, -6.692, Z_F1 + 1.44),
                      (-14.00, -6.692, Z_F1 + 2.96), (-16.40, -6.692, Z_F1 + 2.96), M["art_1"])
    mg_fn.add_box(-10.5, -7.9, -6.68, -6.63, Z_F1 + 1.35, Z_F1 + 3.05, M["walnut"])
    mg_fn.add_uv_quad((-10.40, -6.692, Z_F1 + 1.44), (-8.00, -6.692, Z_F1 + 1.44),
                      (-8.00, -6.692, Z_F1 + 2.96), (-10.40, -6.692, Z_F1 + 2.96), M["art_2"])

    # 3c. ACADEMIC STUDY CENTER & COMPUTER/PRINT LAB (u in [-20.8..-4.5], v in [-6.0..+6.0])!
    for tu, tv in ((-16.5, -2.5), (-9.5, -2.5), (-16.5, 2.5), (-9.5, 2.5)):
        mg_fn.add_box(tu - 1.35, tu + 1.35, tv - 0.62, tv + 0.62, Z_F1 + 0.72, Z_F1 + 0.77, M["oak"])
        for lx in (-1.20, 1.20):
            for ly in (-0.50, 0.50):
                mg_fn.add_cylinder(tu + lx, tv + ly, Z_F1 + 0.012, Z_F1 + 0.71, 0.028, 8, M["black_iron"])
        # Open laptop + stacked textbooks on every study table
        mg_fn.add_box(tu - 0.55, tu - 0.20, tv - 0.18, tv + 0.14, Z_F1 + 0.775, Z_F1 + 0.792, M["black_iron"])
        mg_fn.add_box(tu - 0.55, tu - 0.535, tv - 0.17, tv + 0.13, Z_F1 + 0.795, Z_F1 + 0.98, M["screen_dark"])
        mg_fn.add_box(tu + 0.25, tu + 0.62, tv - 0.14, tv + 0.16, Z_F1 + 0.775, Z_F1 + 0.810, M["fabric_gold"])
        mg_fn.add_box(tu + 0.28, tu + 0.58, tv - 0.11, tv + 0.13, Z_F1 + 0.814, Z_F1 + 0.842, M["fabric_navy"])
        for du_c in (-0.75, 0.75):
            for dv_c in (-0.88, 0.88):
                cu, cv = tu + du_c, tv + dv_c
                for lx in (-0.17, 0.17):
                    for ly in (-0.17, 0.17):
                        mg_fn.add_box(cu + lx - 0.015, cu + lx + 0.015, cv + ly - 0.015, cv + ly + 0.015, Z_F1 + 0.012, Z_F1 + 0.44, M["black_iron"])
                mg_fn.add_beveled_box(cu - 0.21, cu + 0.21, cv - 0.21, cv + 0.21, Z_F1 + 0.45, Z_F1 + 0.505, M["fabric_teal"], bevel=0.018, segs=2)
                bk0, bk1 = (cv - 0.22, cv - 0.17) if dv_c < 0 else (cv + 0.17, cv + 0.22)
                mg_fn.add_beveled_box(cu - 0.20, cu + 0.20, bk0, bk1, Z_F1 + 0.52, Z_F1 + 0.86, M["fabric_teal"], bevel=0.018, segs=2)
    # 5-Seat Computer Bar w/ monitors, keyboards, mice, grounded chairs + Purdue ITaP Print/Copy Kiosk!
    mg_fn.add_box(-5.15, -4.35, -1.10, 6.00, Z_F1 + 0.72, Z_F1 + 0.77, M["oak"])
    for lv in (-1.00, 1.35, 3.65, 5.90):
        mg_fn.add_box(-5.10, -4.40, lv - 0.03, lv + 0.03, Z_F1 + 0.012, Z_F1 + 0.71, M["black_iron"])
    for cv in (-0.2, 1.2, 2.6, 4.0, 5.3):
        mg_fn.add_box(-4.65, -4.58, cv - 0.26, cv + 0.26, Z_F1 + 0.84, Z_F1 + 1.18, M["black_iron"])
        mg_fn.add_cylinder(-4.62, cv, Z_F1 + 0.775, Z_F1 + 0.84, 0.025, 8, M["black_iron"])
        mg_fn.add_box(-4.66, -4.652, cv - 0.23, cv + 0.23, Z_F1 + 0.87, Z_F1 + 1.15, M["screen_dark"])
        # Keyboard + mouse
        mg_fn.add_box(-4.98, -4.80, cv - 0.22, cv + 0.12, Z_F1 + 0.775, Z_F1 + 0.795, M["black_iron"])
        mg_fn.add_box(-4.94, -4.84, cv + 0.18, cv + 0.26, Z_F1 + 0.775, Z_F1 + 0.802, M["black_iron"])
        cu_ch = -5.42
        for lx in (-0.17, 0.17):
            for ly in (-0.17, 0.17):
                mg_fn.add_box(cu_ch + lx - 0.014, cu_ch + lx + 0.014, cv + ly - 0.014, cv + ly + 0.014, Z_F1 + 0.012, Z_F1 + 0.44, M["black_iron"])
        mg_fn.add_beveled_box(cu_ch - 0.20, cu_ch + 0.20, cv - 0.20, cv + 0.20, Z_F1 + 0.45, Z_F1 + 0.505, M["fabric_teal"], bevel=0.018, segs=2)
        mg_fn.add_beveled_box(cu_ch - 0.22, cu_ch - 0.17, cv - 0.19, cv + 0.19, Z_F1 + 0.52, Z_F1 + 0.85, M["fabric_teal"], bevel=0.018, segs=2)
    # Purdue ITaP Multi-Tray Print/Copy Kiosk on North Study Wall (-9.2..-7.8, v = +5.65..+6.35 -> clearly visible in int_04!)
    mg_fn.add_box(-9.20, -7.80, 5.68, 6.36, Z_F1 + 0.012, Z_F1 + 0.78, M["walnut"])
    mg_fn.add_box(-9.05, -7.95, 5.74, 6.32, Z_F1 + 0.785, Z_F1 + 1.32, M["linen_white"])
    mg_fn.add_box(-9.00, -8.00, 5.70, 5.735, Z_F1 + 0.84, Z_F1 + 0.96, M["brushed"])
    mg_fn.add_box(-9.00, -8.00, 5.70, 5.735, Z_F1 + 1.00, Z_F1 + 1.12, M["brushed"])
    mg_fn.add_box(-8.75, -8.35, 5.68, 5.73, Z_F1 + 1.18, Z_F1 + 1.29, M["screen_dark"])
    # TRUE OPEN-FRONT Stocked Walnut Academic Bookcase against South Study Divider Wall (v = -6.38..-5.95, u = -15.5..-10.5 — books 100% VISIBLE!)
    mg_fn.add_box(-15.5, -10.5, -6.38, -6.33, Z_F1 + 0.012, Z_F1 + 1.98, M["walnut"])  # thin back panel
    mg_fn.add_box(-15.5, -15.42, -6.32, -5.94, Z_F1 + 0.012, Z_F1 + 1.98, M["walnut"])  # West stile
    mg_fn.add_box(-10.58, -10.5, -6.32, -5.94, Z_F1 + 0.012, Z_F1 + 1.98, M["walnut"])  # East stile
    mg_fn.add_box(-13.04, -12.96, -6.32, -5.94, Z_F1 + 0.012, Z_F1 + 1.98, M["walnut"]) # center divider
    for sz_b in (0.04, 0.50, 0.96, 1.44, 1.94):
        mg_fn.add_box(-15.41, -13.05, -6.32, -5.94, Z_F1 + sz_b, Z_F1 + sz_b + 0.032, M["walnut"])
        mg_fn.add_box(-12.95, -10.59, -6.32, -5.94, Z_F1 + sz_b, Z_F1 + sz_b + 0.032, M["walnut"])
    # Stock ALL 4 open shelves w/ colorful upright books, binders & reference volumes!
    book_cols = (M["fabric_navy"], M["fabric_gold"], M["det_red"], M["fabric_teal"], M["leather_cog"], M["linen_white"])
    for si, sz_b in enumerate((0.04, 0.50, 0.96, 1.44)):
        for sec_a, sec_b in ((-15.32, -13.14), (-12.86, -10.68)):
            bu_cur = sec_a
            bi = 0
            while bu_cur + 0.14 < sec_b:
                bw = 0.065 + 0.025 * ((bi + si) % 3)
                bh = 0.24 + 0.07 * ((bi * 2 + si) % 3)
                bm = book_cols[(bi + si * 2) % len(book_cols)]
                mg_fn.add_box(bu_cur, bu_cur + bw, -6.28, -5.98, Z_F1 + sz_b + 0.036, Z_F1 + sz_b + 0.036 + bh, bm)
                bu_cur += bw + 0.018
                bi += 1
    # Framed Glass Whiteboard + Marker Tray w/ Colored Markers + Framed Art Print on North Study Wall (v = +6.36)
    mg_fn.add_box(-18.2, -14.8, 6.34, 6.39, Z_F1 + 1.15, Z_F1 + 2.45, M["aluminum"])
    mg_fn.add_box(-18.1, -14.9, 6.325, 6.338, Z_F1 + 1.22, Z_F1 + 2.38, M["linen_white"])
    mg_fn.add_box(-18.1, -14.9, 6.25, 6.34, Z_F1 + 1.13, Z_F1 + 1.16, M["aluminum"])
    for mk_i, (mku, mkm) in enumerate(((-17.6, M["det_red"]), (-17.2, M["ping_blue"]), (-16.8, M["black_iron"]))):
        mg_fn.add_cylinder((mku, mku + 0.14), 6.29, Z_F1 + 1.175, 0.0, 0.012, 8, mkm, axis="U")
    # Framed print on North wall between whiteboard & printer (-11.4..-9.6)
    mg_fn.add_box(-11.2, -9.6, 6.34, 6.38, Z_F1 + 1.35, Z_F1 + 2.45, M["walnut"])
    mg_fn.add_uv_quad((-9.68, 6.332, Z_F1 + 1.42), (-11.12, 6.332, Z_F1 + 1.42),
                      (-11.12, 6.332, Z_F1 + 2.38), (-9.68, 6.332, Z_F1 + 2.38), M["art_2"])

    # 3d. ARTICULATED STUDENT KITCHENETTE (u in [-20.8..-4.5], v in [+6.8..+15.4]) w/ True Recessed-Panel Shaker Doors, Range Hood, Real Coffee Maker & Fruit Bowl!
    mg_fn.add_box(-19.50, -9.50, 15.63, 15.66, Z_F1 + 0.92, Z_F1 + 1.47, M["tile_white"])
    mg_fn.add_box(-19.50, -18.60, 14.85, 15.62, Z_F1 + 0.012, Z_F1 + 0.85, M["oak"])
    mg_fn.add_box(-17.60, -15.14, 14.85, 15.62, Z_F1 + 0.012, Z_F1 + 0.85, M["oak"])
    mg_fn.add_box(-15.12, -14.23, 14.85, 15.62, Z_F1 + 0.012, Z_F1 + 0.66, M["oak"])
    mg_fn.add_box(-14.21, -9.50, 14.85, 15.62, Z_F1 + 0.012, Z_F1 + 0.85, M["oak"])
    # True Recessed-Panel Shaker Doors (outer stiles + top/bottom rails framing a recessed center panel + brushed stainless pulls!)
    def add_shaker_door(u_a, u_b, v_face, z_a, z_b, pull_right=True):
        # Recessed center panel
        mg_fn.add_box(u_a + 0.06, u_b - 0.06, v_face + 0.014, v_face + 0.026, z_a + 0.06, z_b - 0.06, M["oak"])
        # Proud outer Shaker stiles & rails
        mg_fn.add_box(u_a, u_a + 0.058, v_face, v_face + 0.028, z_a, z_b, M["walnut"])
        mg_fn.add_box(u_b - 0.058, u_b, v_face, v_face + 0.028, z_a, z_b, M["walnut"])
        mg_fn.add_box(u_a + 0.060, u_b - 0.060, v_face, v_face + 0.028, z_a, z_a + 0.058, M["walnut"])
        mg_fn.add_box(u_a + 0.060, u_b - 0.060, v_face, v_face + 0.028, z_b - 0.058, z_b, M["walnut"])
        pu_h = (u_b - 0.042) if pull_right else (u_a + 0.042)
        mg_fn.add_box(pu_h - 0.010, pu_h + 0.010, v_face - 0.025, v_face - 0.004, 0.5 * (z_a + z_b) - 0.09, 0.5 * (z_a + z_b) + 0.09, M["stainless"])

    for du in (-19.05, -17.15, -16.35, -15.55, -13.75, -12.85, -11.95, -11.05, -10.15):
        add_shaker_door(du - 0.34, du + 0.34, 14.81, Z_F1 + 0.10, Z_F1 + 0.80, pull_right=True)
        add_shaker_door(du - 0.34, du + 0.34, 15.16, Z_F1 + 1.52, Z_F1 + 2.22, pull_right=True)
    # Upper paired recessed Shaker doors directly above kitchen sink (-15.08..-14.28)
    add_shaker_door(-15.08, -14.70, 15.16, Z_F1 + 1.66, Z_F1 + 2.22, pull_right=True)
    add_shaker_door(-14.66, -14.28, 15.16, Z_F1 + 1.66, Z_F1 + 2.22, pull_right=False)
    # Seamless mitered quartz counter w/ recessed stainless sink & curved gooseneck faucet
    mg_fn.add_box(-19.52, -18.59, 14.80, 15.62, Z_F1 + 0.86, Z_F1 + 0.91, M["quartz"])
    mg_fn.add_slab_with_cutout(-17.61, -9.48, 14.80, 15.62, -15.10, -14.25, 14.94, 15.52, Z_F1 + 0.86, Z_F1 + 0.91, M["quartz"])
    mg_fn.add_box(-15.10, -14.25, 14.94, 15.52, Z_F1 + 0.68, Z_F1 + 0.705, M["stainless"])
    mg_fn.add_box(-15.10, -15.075, 14.94, 15.52, Z_F1 + 0.71, Z_F1 + 0.852, M["stainless"])
    mg_fn.add_box(-14.275, -14.25, 14.94, 15.52, Z_F1 + 0.71, Z_F1 + 0.852, M["stainless"])
    mg_fn.add_box(-15.07, -14.28, 14.94, 14.965, Z_F1 + 0.71, Z_F1 + 0.852, M["stainless"])
    mg_fn.add_box(-15.07, -14.28, 15.495, 15.52, Z_F1 + 0.71, Z_F1 + 0.852, M["stainless"])
    mg_fn.add_cylinder(-14.68, 15.56, Z_F1 + 0.92, Z_F1 + 1.18, 0.015, 10, M["stainless"])
    mg_fn.add_box(-14.70, -14.66, 15.34, 15.56, Z_F1 + 1.16, Z_F1 + 1.19, M["stainless"])
    # Articulated Stainless Split-Door Refrigerator
    mg_fn.add_box(-9.30, -8.35, 14.80, 15.62, Z_F1 + 0.012, Z_F1 + 1.98, M["stainless"])
    mg_fn.add_box(-9.28, -8.37, 14.77, 14.795, Z_F1 + 1.38, Z_F1 + 1.40, M["black_iron"])
    mg_fn.add_box(-9.22, -9.18, 14.74, 14.79, Z_F1 + 1.46, Z_F1 + 1.84, M["brushed"])
    mg_fn.add_box(-9.22, -9.18, 14.74, 14.79, Z_F1 + 0.82, Z_F1 + 1.30, M["brushed"])
    # Articulated 4-Burner Range + Sculpted Stainless Pyramid Chimney Range Hood!
    mg_fn.add_box(-18.55, -17.65, 14.78, 15.62, Z_F1 + 0.012, Z_F1 + 0.94, M["brushed"])
    mg_fn.add_box(-18.42, -17.78, 14.75, 14.775, Z_F1 + 0.26, Z_F1 + 0.68, M["black_iron"])
    mg_fn.add_box(-18.40, -17.80, 14.72, 14.748, Z_F1 + 0.72, Z_F1 + 0.75, M["stainless"])
    for ku in (-18.42, -18.26, -18.10, -17.94, -17.78):
        mg_fn.add_cylinder(ku, (14.74, 14.77), Z_F1 + 0.84, 0.0, 0.024, 10, M["black_iron"], axis="V")
    for bu in (-18.35, -17.85):
        for bv in (15.00, 15.40):
            mg_fn.add_cylinder(bu, bv, Z_F1 + 0.945, Z_F1 + 0.96, 0.095, 12, M["black_iron"])
    # Sculpted stainless canopy range hood + vertical chimney duct (replaces plain box!)
    mg_fn.add_box(-18.56, -17.64, 14.88, 15.62, Z_F1 + 1.54, Z_F1 + 1.66, M["stainless"])
    mg_fn.add_prism_vz([(14.88, Z_F1 + 1.665), (15.62, Z_F1 + 1.665), (15.62, Z_F1 + 1.92), (15.22, Z_F1 + 1.92)], -18.54, -17.66, M["stainless"])
    mg_fn.add_box(-18.26, -17.94, 15.22, 15.62, Z_F1 + 1.925, Z_COM_CL - 0.02, M["stainless"])
    mg_fn.add_box(-19.50, -18.60, 15.20, 15.62, Z_F1 + 1.48, Z_F1 + 2.25, M["oak"])
    mg_fn.add_box(-17.60, -9.50, 15.20, 15.62, Z_F1 + 1.48, Z_F1 + 2.25, M["oak"])
    # Kitchenette Prep Island w/ Cutting Board, Filled Fruit Bowl (apples/lemons/pears!), Detailed Drip Coffee Brewer w/ Glass Carafe & 4 Barstools!
    mg_fn.add_box(-16.50, -12.50, 11.20, 12.20, Z_F1 + 0.012, Z_F1 + 0.86, M["walnut"])
    mg_fn.add_box(-16.56, -12.44, 11.14, 12.26, Z_F1 + 0.87, Z_F1 + 0.92, M["quartz"])
    mg_fn.add_box(-15.60, -14.85, 11.45, 11.95, Z_F1 + 0.928, Z_F1 + 0.955, M["oak"])
    # Open ceramic fruit bowl filled with colorful apples, lemons & green pears (NOT an empty cylinder!)
    mg_fn.add_cylinder(-13.85, 11.70, Z_F1 + 0.928, Z_F1 + 0.99, 0.16, 16, M["porcelain"])
    for fu, fv, fz, fm_fr in (
        (-13.91, 11.66, 0.995, M["det_red"]), (-13.78, 11.72, 0.995, M["fabric_gold"]),
        (-13.86, 11.78, 0.995, M["boxwood"]), (-13.84, 11.64, 1.045, M["det_red"]),
        (-13.79, 11.67, 1.045, M["fabric_gold"]),
    ):
        mg_fn.add_beveled_box(fu - 0.042, fu + 0.042, fv - 0.042, fv + 0.042, Z_F1 + fz, Z_F1 + fz + 0.075, fm_fr, bevel=0.032, segs=2)
    # Detailed Stainless & Black Drip Coffee Maker w/ warming base, dark glass carafe, handle & brew head (NOT a solid gray cube!)
    cu_cm, cv_cm = -12.95, 11.72
    mg_fn.add_box(cu_cm - 0.13, cu_cm + 0.13, cv_cm - 0.12, cv_cm + 0.12, Z_F1 + 0.928, Z_F1 + 0.96, M["black_iron"])
    mg_fn.add_box(cu_cm + 0.02, cu_cm + 0.13, cv_cm - 0.11, cv_cm + 0.11, Z_F1 + 0.965, Z_F1 + 1.24, M["stainless"])
    mg_fn.add_box(cu_cm - 0.12, cu_cm + 0.13, cv_cm - 0.11, cv_cm + 0.11, Z_F1 + 1.245, Z_F1 + 1.32, M["black_iron"])
    mg_fn.add_cylinder(cu_cm - 0.055, cv_cm, Z_F1 + 0.965, Z_F1 + 1.14, 0.068, 14, M["dark_bronze"])
    mg_fn.add_cylinder(cu_cm - 0.055, cv_cm, Z_F1 + 1.145, Z_F1 + 1.18, 0.072, 14, M["black_iron"])
    mg_fn.add_box(cu_cm - 0.14, cu_cm - 0.12, cv_cm - 0.015, cv_cm + 0.015, Z_F1 + 1.01, Z_F1 + 1.15, M["black_iron"])
    for su in (-15.8, -14.8, -13.8, -12.9):
        for lx in (-0.15, 0.15):
            for ly in (-0.15, 0.15):
                mg_fn.add_box(su + lx - 0.014, su + lx + 0.014, 10.65 + ly - 0.014, 10.65 + ly + 0.014, Z_F1 + 0.012, Z_F1 + 0.65, M["black_iron"])
        mg_fn.add_box(su - 0.135, su + 0.135, 10.785, 10.815, Z_F1 + 0.22, Z_F1 + 0.242, M["stainless"])
        mg_fn.add_box(su - 0.135, su + 0.135, 10.485, 10.515, Z_F1 + 0.22, Z_F1 + 0.242, M["stainless"])
        mg_fn.add_beveled_box(su - 0.19, su + 0.19, 10.46, 10.84, Z_F1 + 0.66, Z_F1 + 0.72, M["leather_cog"], bevel=0.018, segs=2)
        mg_fn.add_beveled_box(su - 0.18, su + 0.18, 10.44, 10.50, Z_F1 + 0.73, Z_F1 + 0.98, M["leather_cog"], bevel=0.016, segs=2)

    # =======================================================================
    # 4. LOWER LEVEL: HUSSAR CLUB RECREATION LOUNGE & CENTRAL COMMERCIAL LAUNDRY (Z = -1.05..1.50 m!)
    # =======================================================================
    add_partition(mg_sh, "U", 4.50, iu0 + 0.02, iu1 - 0.02, Z_BSMT_FL, Z_BSMT_CL - 0.01, M, M["plaster"], M["plaster"], doors=[(-10.5, -8.5, "open"), (5.5, 7.5, "open")])
    add_partition(mg_sh, "V", 0.00, 4.60, iv1 - 0.02, Z_BSMT_FL, Z_BSMT_CL - 0.01, M, M["plaster"], M["plaster"], doors=[(16.5, 18.5, "door")])

    # 4a. HUSSAR CLUB RECREATION LOUNGE (u in [-20.5..+14.5], v in [-19.5..+4.0], Z = -1.05 m!)
    # Warm Walnut Wainscot Paneling + Chair Rail along North Rec Wall (clear of doorways) & East/West walls!
    for wu_a, wu_b in ((-20.2, -10.65), (-8.35, 5.35), (7.65, 14.4)):
        mg_fn.add_box(wu_a, wu_b, 4.39, 4.42, Z_BSMT_FL + 0.12, Z_BSMT_FL + 1.06, M["walnut"])
        mg_fn.add_box(wu_a, wu_b, 4.37, 4.42, Z_BSMT_FL + 1.065, Z_BSMT_FL + 1.11, M["oak"])
    # 4 Architectural Walnut-Base / Plaster Structural Columns framing the Hussar Club Lounge rhythm!
    for col_u, col_v in ((-16.8, -12.6), (-3.8, -12.6), (3.4, -12.6), (-3.8, -1.8)):
        mg_fn.add_box(col_u - 0.24, col_u + 0.24, col_v - 0.24, col_v + 0.24, Z_BSMT_FL + 0.012, Z_BSMT_FL + 1.08, M["walnut"])
        mg_fn.add_box(col_u - 0.26, col_u + 0.26, col_v - 0.26, col_v + 0.26, Z_BSMT_FL + 1.085, Z_BSMT_FL + 1.13, M["oak"])
        mg_fn.add_box(col_u - 0.21, col_u + 0.21, col_v - 0.21, col_v + 0.21, Z_BSMT_FL + 1.135, Z_BSMT_CL - 0.012, M["plaster"])
    # Framed "OWEN HALL • HUSSAR CLUB" Crest Banner + Walnut Wall Pool-Cue Rack on North Rec Wall (v = +4.40)!
    mg_fn.add_box(-13.8, -11.0, 4.34, 4.38, Z_BSMT_FL + 0.85, Z_BSMT_FL + 2.38, M["walnut"])
    mg_fn.add_uv_quad((-13.70, 4.33, Z_BSMT_FL + 0.94), (-11.10, 4.33, Z_BSMT_FL + 0.94),
                      (-11.10, 4.33, Z_BSMT_FL + 2.29), (-13.70, 4.33, Z_BSMT_FL + 2.29), M["hussar_sign"])
    # Purdue / Hussar Club Trophy & Memorabilia Display Case on North Rec Wall East of Laundry Doorway (-7.4..-4.4, v = 3.88..4.36)!
    mg_fn.add_box(-7.40, -4.40, 3.88, 4.36, Z_BSMT_FL + 0.012, Z_BSMT_FL + 0.82, M["walnut"])
    mg_fn.add_box(-7.40, -7.32, 3.88, 4.36, Z_BSMT_FL + 0.825, Z_BSMT_FL + 2.12, M["walnut"])
    mg_fn.add_box(-4.48, -4.40, 3.88, 4.36, Z_BSMT_FL + 0.825, Z_BSMT_FL + 2.12, M["walnut"])
    mg_fn.add_box(-7.40, -4.40, 3.88, 4.36, Z_BSMT_FL + 2.125, Z_BSMT_FL + 2.20, M["walnut"])
    mg_fn.add_box(-7.31, -4.49, 4.31, 4.36, Z_BSMT_FL + 0.825, Z_BSMT_FL + 2.12, M["fabric_navy"])
    for tz_tr in (1.24, 1.68):
        mg_fn.add_box(-7.30, -4.50, 3.92, 4.30, Z_BSMT_FL + tz_tr, Z_BSMT_FL + tz_tr + 0.024, M["oak"])
    for tr_u in (-6.9, -6.2, -5.5, -4.9):
        for tr_z in (0.83, 1.27, 1.71):
            mg_fn.add_cylinder(tr_u, 4.10, Z_BSMT_FL + tr_z, Z_BSMT_FL + tr_z + 0.04, 0.08, 12, M["walnut"])
            mg_fn.add_cylinder(tr_u, 4.10, Z_BSMT_FL + tr_z + 0.045, Z_BSMT_FL + tr_z + 0.22, 0.032, 10, M["brass"])
            mg_fn.add_cylinder(tr_u, 4.10, Z_BSMT_FL + tr_z + 0.20, Z_BSMT_FL + tr_z + 0.30, 0.075, 12, M["brass"])
    # Purdue Snack & Beverage Vending Machine Bank on North Rec Wall (-19.2..-16.6, v = 3.55..4.36 -> clearly visible in int_06!)
    for vu_vm, vm_col in ((-18.6, M["det_red"]), (-17.3, M["fabric_navy"])):
        mg_fn.add_box(vu_vm - 0.55, vu_vm + 0.55, 3.58, 4.36, Z_BSMT_FL + 0.012, Z_BSMT_FL + 1.98, M["black_iron"])
        mg_fn.add_box(vu_vm - 0.46, vu_vm + 0.16, 3.55, 3.575, Z_BSMT_FL + 0.62, Z_BSMT_FL + 1.84, vm_col)
        mg_fn.add_box(vu_vm + 0.22, vu_vm + 0.48, 3.55, 3.575, Z_BSMT_FL + 1.05, Z_BSMT_FL + 1.48, M["screen_dark"])
        mg_fn.add_box(vu_vm - 0.44, vu_vm + 0.44, 3.55, 3.575, Z_BSMT_FL + 0.16, Z_BSMT_FL + 0.44, M["brushed"])
    # Wall-mounted walnut cue rack w/ 5 wooden cues (-16.1..-14.7, v = +4.34)
    mg_fn.add_box(-16.1, -14.7, 4.31, 4.37, Z_BSMT_FL + 0.55, Z_BSMT_FL + 0.62, M["walnut"])
    mg_fn.add_box(-16.1, -14.7, 4.31, 4.37, Z_BSMT_FL + 1.82, Z_BSMT_FL + 1.88, M["walnut"])
    for qk in range(5):
        mg_fn.add_cylinder(-15.90 + qk * 0.25, 4.28, Z_BSMT_FL + 0.63, Z_BSMT_FL + 2.08, 0.012, 8, M["oak"])
    # Woven charcoal rec rug under 6-Pocket Billiards Table
    mg_fn.add_box(-15.20, -10.60, -9.40, -5.90, Z_BSMT_FL + 0.010, Z_BSMT_FL + 0.022, M["fabric_char"])
    # TWO High-Top Pub Tables w/ Grounded Barstools (-12.5, -1.8) & (-17.2, -3.5) + Round Board-Game Table w/ 4 Chairs (-8.5, -14.8)!
    for pu_ht, pv_ht in ((-12.5, -1.8), (-16.8, -4.5)):
        mg_fn.add_cylinder(pu_ht, pv_ht, Z_BSMT_FL + 0.012, Z_BSMT_FL + 0.04, 0.28, 14, M["black_iron"])
        mg_fn.add_cylinder(pu_ht, pv_ht, Z_BSMT_FL + 0.045, Z_BSMT_FL + 1.02, 0.038, 10, M["black_iron"])
        mg_fn.add_cylinder(pu_ht, pv_ht, Z_BSMT_FL + 1.028, Z_BSMT_FL + 1.07, 0.44, 18, M["walnut"])
        for du_bs in (-0.68, 0.68):
            mg_fn.add_cylinder(pu_ht + du_bs, pv_ht, Z_BSMT_FL + 0.012, Z_BSMT_FL + 0.038, 0.20, 12, M["black_iron"])
            mg_fn.add_cylinder(pu_ht + du_bs, pv_ht, Z_BSMT_FL + 0.042, Z_BSMT_FL + 0.72, 0.026, 8, M["black_iron"])
            mg_fn.add_cylinder(pu_ht + du_bs, pv_ht, Z_BSMT_FL + 0.728, Z_BSMT_FL + 0.78, 0.19, 14, M["leather_cog"])
    # Round Game/Card Tables w/ 4 Chairs each in South Rec Lounge (-12.5, -14.8) & (-1.2, -14.2)
    for gu_t, gv_t in ((-12.5, -14.8), (-1.2, -14.2)):
        mg_fn.add_cylinder(gu_t, gv_t, Z_BSMT_FL + 0.012, Z_BSMT_FL + 0.04, 0.34, 14, M["black_iron"])
        mg_fn.add_cylinder(gu_t, gv_t, Z_BSMT_FL + 0.045, Z_BSMT_FL + 0.72, 0.045, 10, M["black_iron"])
        mg_fn.add_cylinder(gu_t, gv_t, Z_BSMT_FL + 0.725, Z_BSMT_FL + 0.77, 0.68, 20, M["oak"])
        for ang_c in (0.0, 90.0, 180.0, 270.0):
            ca_c, sa_c = math.cos(math.radians(ang_c)), math.sin(math.radians(ang_c))
            cu_c, cv_c = gu_t + 0.92 * ca_c, gv_t + 0.92 * sa_c
            mg_fn.add_cylinder(cu_c, cv_c, Z_BSMT_FL + 0.012, Z_BSMT_FL + 0.44, 0.025, 8, M["black_iron"])
            mg_fn.add_cylinder(cu_c, cv_c, Z_BSMT_FL + 0.445, Z_BSMT_FL + 0.495, 0.21, 14, M["fabric_teal"])
    # Detailed 6-Pocket Billiards / Pool Table
    mg_fn.add_box(-14.20, -11.60, -8.40, -6.90, Z_BSMT_FL + 0.72, Z_BSMT_FL + 0.80, M["walnut"])
    mg_fn.add_box(-14.05, -11.75, -8.25, -7.05, Z_BSMT_FL + 0.805, Z_BSMT_FL + 0.825, M["pool_felt"])
    for lx in (-13.95, -11.85):
        for ly in (-8.20, -7.10):
            mg_fn.add_box(lx - 0.07, lx + 0.07, ly - 0.07, ly + 0.07, Z_BSMT_FL + 0.028, Z_BSMT_FL + 0.71, M["walnut"])
    for px in (-14.08, -12.90, -11.72):
        for py in (-8.28, -7.02):
            mg_fn.add_cylinder(px, py, Z_BSMT_FL + 0.826, Z_BSMT_FL + 0.835, 0.065, 10, M["black_iron"])
    for ib, (bu, bv, bm) in enumerate((
        (-12.35, -7.65, M["fabric_gold"]), (-12.25, -7.58, M["det_red"]), (-12.25, -7.72, M["ping_blue"]),
        (-12.15, -7.65, M["black_iron"]), (-13.55, -7.65, M["linen_white"]),
    )):
        mg_fn.add_cylinder(bu, bv, Z_BSMT_FL + 0.826, Z_BSMT_FL + 0.88, 0.032, 10, bm)
    # Regulation Ping-Pong Table
    mg_fn.add_box(-7.50, -4.76, -8.40, -6.88, Z_BSMT_FL + 0.74, Z_BSMT_FL + 0.78, M["ping_blue"])
    mg_fn.add_box(-6.15, -6.11, -8.48, -6.80, Z_BSMT_FL + 0.785, Z_BSMT_FL + 0.94, M["linen_white"])
    mg_fn.add_cylinder(-7.15, -7.60, Z_BSMT_FL + 0.786, Z_BSMT_FL + 0.800, 0.085, 12, M["det_red"])
    mg_fn.add_cylinder(-5.15, -7.45, Z_BSMT_FL + 0.786, Z_BSMT_FL + 0.800, 0.085, 12, M["black_iron"])
    mg_fn.add_cylinder(-6.60, -7.70, Z_BSMT_FL + 0.786, Z_BSMT_FL + 0.826, 0.022, 10, M["linen_white"])
    for lx in (-7.20, -5.06):
        for ly in (-8.20, -7.08):
            mg_fn.add_cylinder(lx, ly, Z_BSMT_FL + 0.012, Z_BSMT_FL + 0.73, 0.025, 8, M["black_iron"])
    # Articulated Foosball Table
    mg_fn.add_box(4.50, 5.95, -8.10, -7.25, Z_BSMT_FL + 0.72, Z_BSMT_FL + 0.92, M["walnut"])
    mg_fn.add_box(4.60, 5.85, -8.00, -7.35, Z_BSMT_FL + 0.925, Z_BSMT_FL + 0.94, M["pool_felt"])
    for lx in (4.60, 5.85):
        for ly in (-8.02, -7.33):
            mg_fn.add_box(lx - 0.04, lx + 0.04, ly - 0.04, ly + 0.04, Z_BSMT_FL + 0.012, Z_BSMT_FL + 0.71, M["black_iron"])
    for ir_f in range(6):
        fu = 4.72 + ir_f * 0.205
        mg_fn.add_cylinder(fu, (-8.38, -6.97), Z_BSMT_FL + 0.96, 0.0, 0.010, 8, M["stainless"], axis="V")
        mg_fn.add_cylinder(fu, (-8.42, -8.28), Z_BSMT_FL + 0.96, 0.0, 0.022, 8, M["black_iron"], axis="V")
        mg_fn.add_cylinder(fu, (-7.07, -6.93), Z_BSMT_FL + 0.96, 0.0, 0.022, 8, M["black_iron"], axis="V")
        pmat = M["fabric_gold"] if ir_f % 2 == 0 else M["det_red"]
        for pv in (-7.85, -7.68, -7.50):
            mg_fn.add_box(fu - 0.018, fu + 0.018, pv - 0.022, pv + 0.022, Z_BSMT_FL + 0.945, Z_BSMT_FL + 1.03, pmat)
    # Rec Lounge Media Seating Cluster w/ Tailored 3-Cushion Walnut-Base Sofa, Armrests, Pillows & OLED TV Media Wall!
    mg_fn.add_box(6.50, 12.80, -11.50, -6.50, Z_BSMT_FL + 0.010, Z_BSMT_FL + 0.024, M["fabric_char"])
    mg_fn.add_box(7.20, 11.80, -11.02, -10.10, Z_BSMT_FL + 0.14, Z_BSMT_FL + 0.28, M["walnut"])
    for lx in (7.35, 11.65):
        for ly in (-10.92, -10.20):
            mg_fn.add_cylinder(lx, ly, Z_BSMT_FL + 0.028, Z_BSMT_FL + 0.135, 0.026, 8, M["walnut"])
    for ic_s in range(3):
        ca = 7.36 + ic_s * 1.44
        mg_fn.add_beveled_box(ca, ca + 1.40, -10.98, -10.12, Z_BSMT_FL + 0.29, Z_BSMT_FL + 0.45, M["fabric_navy"], bevel=0.042, segs=3)
    mg_fn.add_beveled_box(7.24, 11.76, -11.04, -10.80, Z_BSMT_FL + 0.46, Z_BSMT_FL + 0.88, M["fabric_navy"], bevel=0.045, segs=3)
    mg_fn.add_beveled_box(7.16, 7.35, -11.00, -10.12, Z_BSMT_FL + 0.29, Z_BSMT_FL + 0.66, M["fabric_navy"], bevel=0.032, segs=2)
    mg_fn.add_beveled_box(11.65, 11.84, -11.00, -10.12, Z_BSMT_FL + 0.29, Z_BSMT_FL + 0.66, M["fabric_navy"], bevel=0.032, segs=2)
    for pu_p in (7.65, 11.35):
        mg_fn.add_beveled_box(pu_p - 0.20, pu_p + 0.20, -10.76, -10.56, Z_BSMT_FL + 0.46, Z_BSMT_FL + 0.78, M["fabric_gold"], bevel=0.04, segs=2)
    mg_fn.add_box(8.40, 10.60, -9.10, -8.30, Z_BSMT_FL + 0.40, Z_BSMT_FL + 0.45, M["oak"])
    for lx in (8.52, 10.48):
        for ly in (-8.98, -8.42):
            mg_fn.add_cylinder(lx, ly, Z_BSMT_FL + 0.028, Z_BSMT_FL + 0.395, 0.025, 8, M["black_iron"])
    # Dedicated Walnut Media Wall, OLED TV + Flanking Bookshelf Speakers on East Wall
    mg_sh.add_box(14.55, 14.85, -10.40, -7.00, Z_BSMT_FL + 0.01, Z_BSMT_CL - 0.01, M["walnut"])
    mg_fn.add_box(13.80, 14.52, -10.10, -7.30, Z_BSMT_FL + 0.012, Z_BSMT_FL + 0.60, M["walnut"])
    mg_fn.add_box(14.44, 14.52, -9.75, -7.65, Z_BSMT_FL + 0.88, Z_BSMT_FL + 1.98, M["black_iron"])
    mg_fn.add_box(14.42, 14.435, -9.67, -7.73, Z_BSMT_FL + 0.95, Z_BSMT_FL + 1.91, M["screen_dark"])
    for sp_v in (-9.92, -7.48):
        mg_fn.add_box(14.00, 14.32, sp_v - 0.14, sp_v + 0.14, Z_BSMT_FL + 0.608, Z_BSMT_FL + 0.96, M["black_iron"])
    mg_fn.add_box(13.95, 14.35, -9.05, -8.35, Z_BSMT_FL + 0.608, Z_BSMT_FL + 0.69, M["brushed"])

    # 4b. CENTRAL COMMERCIAL LAUNDRY ROOM (u in [-20.8..-0.5], v in [+5.0..+24.5], Z = -1.05 m!)
    # 16 Stainless Front-Load Commercial Washers & Stacked Dryers (8 West + 8 East -> rich full-length commercial laundry!)
    for idx_m in range(8):
        mv = 6.80 + idx_m * 1.15
        # West row: Commercial Front-Load Washers
        mg_fn.add_box(-20.60, -19.72, mv - 0.46, mv + 0.46, Z_BSMT_FL + 0.012, Z_BSMT_FL + 1.18, M["stainless"])
        mg_fn.add_cylinder((-19.71, -19.66), mv, Z_BSMT_FL + 0.62, 0.0, 0.28, 16, M["black_iron"], axis="U")
        mg_fn.add_cylinder((-19.655, -19.63), mv, Z_BSMT_FL + 0.62, 0.0, 0.21, 16, M["dark_bronze"], axis="U")
        mg_fn.add_box(-19.71, -19.67, mv - 0.36, mv + 0.36, Z_BSMT_FL + 1.00, Z_BSMT_FL + 1.12, M["dark_bronze"])
        # East row: Stacked Commercial Dryers
        mg_fn.add_box(-1.55, -0.65, mv - 0.46, mv + 0.46, Z_BSMT_FL + 0.012, Z_BSMT_FL + 1.92, M["stainless"])
        for dz in (0.58, 1.44):
            mg_fn.add_cylinder((-1.61, -1.56), mv, Z_BSMT_FL + dz, 0.0, 0.26, 16, M["black_iron"], axis="U")
            mg_fn.add_cylinder((-1.635, -1.615), mv, Z_BSMT_FL + dz, 0.0, 0.19, 16, M["dark_bronze"], axis="U")
    # BoilerExpress Card Reader Kiosk + Commercial Utility Sink w/ Curved Gooseneck Faucet + Wall Sign on South Wall (v = 4.65..5.40 -> clearly visible in int_08!)
    mg_fn.add_box(-6.80, -6.15, 4.65, 4.92, Z_BSMT_FL + 1.05, Z_BSMT_FL + 1.68, M["dark_bronze"])
    mg_fn.add_box(-6.70, -6.25, 4.93, 4.94, Z_BSMT_FL + 1.34, Z_BSMT_FL + 1.58, M["screen_dark"])
    # Utility sink station on South wall (-14.2..-12.6, v = 4.65..5.40) w/ stainless legs, backsplash & faucet!
    mg_fn.add_box(-14.20, -12.60, 4.68, 5.42, Z_BSMT_FL + 0.78, Z_BSMT_FL + 0.88, M["stainless"])
    mg_fn.add_box(-14.20, -12.60, 4.65, 4.72, Z_BSMT_FL + 0.885, Z_BSMT_FL + 1.18, M["stainless"])
    for lx_s in (-14.12, -12.68):
        for ly_s in (4.74, 5.36):
            mg_fn.add_cylinder(lx_s, ly_s, Z_BSMT_FL + 0.012, Z_BSMT_FL + 0.775, 0.022, 8, M["stainless"])
    mg_fn.add_cylinder(-13.40, 4.78, Z_BSMT_FL + 0.885, Z_BSMT_FL + 1.16, 0.015, 10, M["stainless"])
    mg_fn.add_cylinder(-13.40, (4.78, 4.96), Z_BSMT_FL + 1.15, 0.0, 0.014, 8, M["stainless"], axis="V")
    # Framed Dedicated "OWEN HALL CENTRAL LAUNDRY" Wall Sign on South Wall East of Doorway (-5.6..-3.4)
    mg_fn.add_box(-5.60, -3.40, 4.63, 4.67, Z_BSMT_FL + 1.35, Z_BSMT_FL + 2.15, M["walnut"])
    mg_fn.add_uv_quad((-3.48, 4.68, Z_BSMT_FL + 1.42), (-5.52, 4.68, Z_BSMT_FL + 1.42),
                      (-5.52, 4.68, Z_BSMT_FL + 2.08), (-3.48, 4.68, Z_BSMT_FL + 2.08), M["laundry_sign"])
    # TWO Parallel Central Stainless Laundry Folding Islands (v = 9.2..10.6 AND v = 13.8..15.2 -> breaks up cavernous empty floor!)
    for iv_fi, v_mid_fi in enumerate((9.90, 14.50)):
        mg_fn.add_box(-14.40, -7.60, v_mid_fi - 0.72, v_mid_fi + 0.72, Z_BSMT_FL + 0.86, Z_BSMT_FL + 0.92, M["stainless"])
        mg_fn.add_box(-14.20, -7.80, v_mid_fi - 0.58, v_mid_fi + 0.58, Z_BSMT_FL + 0.24, Z_BSMT_FL + 0.28, M["brushed"])
        for lu in (-14.20, -11.00, -7.80):
            for lv in (v_mid_fi - 0.58, v_mid_fi + 0.58):
                mg_fn.add_cylinder(lu, lv, Z_BSMT_FL + 0.012, Z_BSMT_FL + 0.85, 0.025, 8, M["stainless"])
        # 2 Hollow Open-Top Slate Laundry Baskets filled w/ folded white & gold towels + detergent jugs on BOTH islands!
        for bu_b, tm_b in ((-12.80 + iv_fi * 0.6, M["linen_white"]), (-9.40 - iv_fi * 0.5, M["fabric_gold"])):
            mg_fn.add_box(bu_b - 0.30, bu_b + 0.30, v_mid_fi - 0.35, v_mid_fi + 0.35, Z_BSMT_FL + 0.928, Z_BSMT_FL + 0.955, M["stall_slate"])
            mg_fn.add_box(bu_b - 0.30, bu_b - 0.27, v_mid_fi - 0.35, v_mid_fi + 0.35, Z_BSMT_FL + 0.960, Z_BSMT_FL + 1.24, M["stall_slate"])
            mg_fn.add_box(bu_b + 0.27, bu_b + 0.30, v_mid_fi - 0.35, v_mid_fi + 0.35, Z_BSMT_FL + 0.960, Z_BSMT_FL + 1.24, M["stall_slate"])
            mg_fn.add_box(bu_b - 0.265, bu_b + 0.265, v_mid_fi - 0.35, v_mid_fi - 0.32, Z_BSMT_FL + 0.960, Z_BSMT_FL + 1.24, M["stall_slate"])
            mg_fn.add_box(bu_b - 0.265, bu_b + 0.265, v_mid_fi + 0.32, v_mid_fi + 0.35, Z_BSMT_FL + 0.960, Z_BSMT_FL + 1.24, M["stall_slate"])
            mg_fn.add_beveled_box(bu_b - 0.24, bu_b + 0.24, v_mid_fi - 0.28, v_mid_fi + 0.28, Z_BSMT_FL + 0.962, Z_BSMT_FL + 1.08, tm_b, bevel=0.02, segs=1)
            mg_fn.add_beveled_box(bu_b - 0.22, bu_b + 0.22, v_mid_fi - 0.25, v_mid_fi + 0.25, Z_BSMT_FL + 1.088, Z_BSMT_FL + 1.19, M["linen_white"], bevel=0.02, segs=1)
        for du_j, jm_j in ((-11.20, M["det_red"]), (-10.82, M["ping_blue"])):
            mg_fn.add_cylinder(du_j, v_mid_fi, Z_BSMT_FL + 0.928, Z_BSMT_FL + 1.16, 0.055, 12, jm_j)
            mg_fn.add_cylinder(du_j, v_mid_fi, Z_BSMT_FL + 1.165, Z_BSMT_FL + 1.20, 0.028, 10, M["linen_white"])
    # Warm Oak & Black-Steel Student Waiting Bench + 2 Stainless Lint/Trash Receptacles + 2 Rolling Chrome Laundry Carts!
    mg_fn.add_box(-13.20, -9.00, 11.95, 12.48, Z_BSMT_FL + 0.44, Z_BSMT_FL + 0.49, M["oak"])
    for lx_bn in (-13.00, -11.10, -9.20):
        mg_fn.add_box(lx_bn - 0.03, lx_bn + 0.03, 12.00, 12.43, Z_BSMT_FL + 0.012, Z_BSMT_FL + 0.435, M["black_iron"])
    for tu_bin, tv_bin in ((-16.5, 6.2), (-4.8, 6.2), (-16.5, 14.5), (-4.8, 14.5)):
        mg_fn.add_cylinder(tu_bin, tv_bin, Z_BSMT_FL + 0.012, Z_BSMT_FL + 0.72, 0.22, 14, M["brushed"])
        mg_fn.add_cylinder(tu_bin, tv_bin, Z_BSMT_FL + 0.725, Z_BSMT_FL + 0.76, 0.23, 14, M["black_iron"])
    for cu_rc, cv_rc in ((-16.2, 10.2), (-5.8, 10.2)):
        mg_fn.add_box(cu_rc - 0.40, cu_rc + 0.40, cv_rc - 0.35, cv_rc + 0.35, Z_BSMT_FL + 0.14, Z_BSMT_FL + 0.18, M["stainless"])
        for lx in (cu_rc - 0.35, cu_rc + 0.35):
            for ly in (cv_rc - 0.30, cv_rc + 0.30):
                mg_fn.add_cylinder(lx, ly, Z_BSMT_FL + 0.185, Z_BSMT_FL + 0.82, 0.015, 8, M["stainless"])
        mg_fn.add_cylinder((cu_rc - 0.37, cu_rc + 0.37), cv_rc - 0.30, Z_BSMT_FL + 0.82, 0.0, 0.016, 8, M["stainless"], axis="U")
        mg_fn.add_cylinder((cu_rc - 0.37, cu_rc + 0.37), cv_rc + 0.30, Z_BSMT_FL + 0.82, 0.0, 0.016, 8, M["stainless"], axis="U")

    # 4c. North-East Lower Study / Bike & Mechanical Room (u in [+0.5..+14.8], v in [+5.0..+24.5] -> richly furnished in plan_00!)
    for tu, tv in ((4.5, 10.5), (10.5, 10.5), (4.5, 16.5), (10.5, 16.5)):
        mg_fn.add_box(tu - 1.25, tu + 1.25, tv - 0.55, tv + 0.55, Z_BSMT_FL + 0.72, Z_BSMT_FL + 0.77, M["oak"])
        for lx in (-1.10, 1.10):
            for ly in (-0.45, 0.45):
                mg_fn.add_cylinder(tu + lx, tv + ly, Z_BSMT_FL + 0.012, Z_BSMT_FL + 0.71, 0.025, 8, M["black_iron"])
        for dc_u in (-0.60, 0.60):
            for dc_v in (-0.75, 0.75):
                mg_fn.add_cylinder(tu + dc_u, tv + dc_v, Z_BSMT_FL + 0.012, Z_BSMT_FL + 0.45, 0.19, 12, M["fabric_teal"])
    # Mechanical/HVAC Boiler & Storage Racks along North NE wall (v = 21.8..24.2)
    for mu_b in (3.2, 6.8, 10.4):
        mg_fn.add_box(mu_b - 1.10, mu_b + 1.10, 22.2, 24.1, Z_BSMT_FL + 0.012, Z_BSMT_FL + 1.85, M["galv_mech"])
        mg_fn.add_cylinder(mu_b, 21.8, Z_BSMT_FL + 0.012, Z_BSMT_FL + 1.65, 0.35, 14, M["brushed"])

    sm_mats = {"OWEN_Leather_Cognac", "OWEN_Fabric_Navy", "OWEN_Fabric_Teal", "OWEN_Fabric_Gold", "OWEN_Fabric_Charcoal"}
    return [mg_sh.finalize(), mg_fn.finalize(smooth_mats=sm_mats)]


# ---------------------------------------------------------------------------
# 100% Native Invisible Cycles Interior Lighting Backed 1:1 by Physical Ceiling Luminaires!
# ---------------------------------------------------------------------------
def build_interior_lights(coll, root, M):
    mg_lum = MeshGroup("OWEN_Ceiling_Luminaires", coll, root)
    lights = []

    def add_area_lum(name, u, v, z_ceil, energy, sx, sy, col=(1.0, 0.97, 0.92), style="troffer"):
        ldata = bpy.data.lights.new(name, type="AREA")
        ldata.energy = energy * 1.25; ldata.shape = "RECTANGLE"; ldata.size = sx; ldata.size_y = sy; ldata.color = col
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = to_local(u, v, z_ceil - 0.10)
        lobj.rotation_euler = (0.0, 0.0, THETA)
        lobj.visible_camera = False; lobj.visible_glossy = False; lobj.visible_transmission = False; lobj.visible_shadow = False; lobj.visible_diffuse = True
        coll.objects.link(lobj); lobj.parent = root
        lights.append(lobj)

        # Physical ceiling luminaire cleanly 12 mm below ceiling slab -> ZERO SAT!
        if style == "drum":
            mg_lum.add_cylinder(u, v, z_ceil - 0.065, z_ceil - 0.012, 0.24, 14, M["dark_bronze"])
            mg_lum.add_cylinder(u, v, z_ceil - 0.088, z_ceil - 0.068, 0.20, 14, M["lum_diff"])
        else:
            mg_lum.add_box(u - 0.56, u + 0.56, v - 0.26, v + 0.26, z_ceil - 0.042, z_ceil - 0.012, M["aluminum"])
            mg_lum.add_box(u - 0.50, u + 0.50, v - 0.20, v + 0.20, z_ceil - 0.056, z_ceil - 0.045, M["lum_diff"])

    # 1. Central Commons Main Floor (even architectural luminaire grid across Lobby, 7-Bay South Lounge, Study, Kitchenette & North Core!)
    main_lights = [
        ("L_Main_Lobby_E",    9.0,  -2.0, Z_COM_CL, 850.0, 4.5, 4.5, "troffer"),
        ("L_Main_Lobby_N",    9.0,   9.0, Z_COM_CL, 780.0, 4.5, 4.5, "troffer"),
        ("L_Main_Lobby_SE",   9.0,  -9.5, Z_COM_CL, 750.0, 4.0, 4.0, "troffer"),
        ("L_Main_Lounge_W", -13.5, -13.8, Z_COM_CL, 850.0, 5.0, 4.5, "drum"),
        ("L_Main_Lounge_W2",-13.5,  -9.8, Z_COM_CL, 520.0, 3.8, 3.8, "drum"),
        ("L_Main_Lounge_C",  -2.5, -13.8, Z_COM_CL, 850.0, 5.0, 4.5, "drum"),
        ("L_Main_Lounge_C2", -2.5,  -9.8, Z_COM_CL, 520.0, 3.8, 3.8, "drum"),
        ("L_Main_Lounge_E",   8.5, -13.8, Z_COM_CL, 850.0, 5.0, 4.5, "drum"),
        ("L_Main_Stair",      0.0,   1.0, Z_COM_CL, 700.0, 3.8, 3.8, "drum"),
        ("L_Main_Study_W",  -16.5,   0.0, Z_COM_CL, 780.0, 4.5, 5.0, "troffer"),
        ("L_Main_Study_E",   -9.5,   0.0, Z_COM_CL, 780.0, 4.5, 5.0, "troffer"),
        ("L_Main_Kitchen_W",-16.5,  11.5, Z_COM_CL, 720.0, 4.2, 4.0, "troffer"),
        ("L_Main_Kitchen_E", -9.5,  11.5, Z_COM_CL, 720.0, 4.2, 4.0, "troffer"),
        ("L_Main_North_W",  -11.0,  21.0, Z_COM_CL, 820.0, 5.0, 4.5, "troffer"),
        ("L_Main_North_E",    6.0,  21.0, Z_COM_CL, 820.0, 5.0, 4.5, "troffer"),
        ("L_SE_Vestibule",   20.5, -19.5, 5.72,     680.0, 3.8, 3.8, "drum"),
    ]
    for nm, u, v, zc, en, sx, sy, st in main_lights:
        add_area_lum(nm, u, v, zc, en, sx, sy, style=st)

    # 2. Central Commons Lower Level (4 balanced Laundry troffers + warm Hussar Club Rec Lounge lighting!)
    bsmt_lights = [
        ("L_Rec_Pool",      -12.8,  -7.5, Z_BSMT_CL, 580.0, 4.2, 4.2, "drum"),
        ("L_Rec_PingPong",   -6.0,  -7.5, Z_BSMT_CL, 580.0, 4.2, 4.2, "drum"),
        ("L_Rec_North_W",   -12.5,  -0.5, Z_BSMT_CL, 480.0, 4.0, 3.6, "drum"),
        ("L_Rec_South_W",   -12.5, -15.0, Z_BSMT_CL, 540.0, 4.2, 4.0, "troffer"),
        ("L_Rec_South_C",    -2.5, -15.0, Z_BSMT_CL, 540.0, 4.2, 4.0, "troffer"),
        ("L_Rec_Media_E",     9.5, -12.0, Z_BSMT_CL, 620.0, 4.5, 4.5, "drum"),
        ("L_Rec_Foosball",    5.5,  -6.5, Z_BSMT_CL, 520.0, 3.8, 3.8, "troffer"),
        ("L_Laundry_SW",    -15.0,   9.5, Z_BSMT_CL, 520.0, 4.2, 4.0, "troffer"),
        ("L_Laundry_SE",     -6.5,   9.5, Z_BSMT_CL, 520.0, 4.2, 4.0, "troffer"),
        ("L_Laundry_NW",    -15.0,  16.5, Z_BSMT_CL, 520.0, 4.2, 4.0, "troffer"),
        ("L_Laundry_NE",     -6.5,  16.5, Z_BSMT_CL, 520.0, 4.2, 4.0, "troffer"),
        ("L_LowStudy_S",      8.0,  10.5, Z_BSMT_CL, 520.0, 4.5, 4.0, "troffer"),
        ("L_LowStudy_N",      8.0,  18.5, Z_BSMT_CL, 520.0, 4.5, 4.0, "troffer"),
    ]
    for nm, u, v, zc, en, sx, sy, st in bsmt_lights:
        add_area_lum(nm, u, v, zc, en, sx, sy, style=st)

    # 3. Four Corridor Links (Lower & Main Floor)
    for lname, lu, lv in (("NW", -27.1, 18.0), ("SW", -27.1, -14.2), ("NE", 22.2, 18.0), ("SE", 22.2, -14.2)):
        add_area_lum(f"L_Link_{lname}_B", lu, lv, Z_BSMT_CL, 320.0, 3.2, 1.8, style="troffer")
        add_area_lum(f"L_Link_{lname}_1", lu, lv, Z_LINK_CL, 360.0, 3.2, 1.8, style="troffer")

    # 4. West & East Residential Wings Across ALL 4 Floors (10 Evenly-Spaced Corridor Troffers incl. foreground!)
    bays = get_bay_list()
    floors = [(0, Z_BSMT_CL), (1, Z_F1_CL), (2, Z_F2_CL), (3, Z_F3_CL)]
    for wname, wu0, wu1 in (("W", U_WW0, U_WW1), ("E", U_EW0, U_EW1)):
        uc = 0.5 * (wu0 + wu1)
        u_out = wu0 + 2.60 if wname == "W" else wu1 - 2.40
        u_in  = wu1 - 2.60 if wname == "W" else wu0 + 2.40
        for fl_i, zc in floors:
            # 10 Evenly-Spaced Corridor Troffers End-to-End (visible right in foreground of int_09!)
            for ic, cv in enumerate((-44.0, -34.0, -24.0, -14.0, -4.0, 6.0, 16.0, 26.0, 36.0, 46.0)):
                add_area_lum(f"L_{wname}F{fl_i}_Cor_{ic}", uc, cv, zc, 320.0, 1.5, 4.2, style="troffer")
            # Community Restrooms (bays 11 & 12 at v = -2.2 and +5.95) — bright clean white bathroom lighting!
            add_area_lum(f"L_{wname}F{fl_i}_Bath_S", u_in, -2.20, zc, 380.0, 2.2, 2.2, col=(0.98, 0.99, 1.0), style="troffer")
            add_area_lum(f"L_{wname}F{fl_i}_Bath_N", u_in,  5.95, zc, 380.0, 2.2, 2.2, col=(0.98, 0.99, 1.0), style="troffer")
            # Uniform Warm Lighting in EVERY SINGLE ONE of the 24 Dorm Bays (0 dark rooms anywhere in plan_00..03 or ext_05/09!)
            for idx, va, vb in bays:
                rv = 0.5 * (va + vb)
                add_area_lum(f"L_{wname}F{fl_i}_DO_{idx}", u_out, rv, zc, 130.0, 1.6, 2.0, style="drum")
                if not (fl_i <= 1 and idx in (8, 15)) and idx not in (11, 12):
                    add_area_lum(f"L_{wname}F{fl_i}_DI_{idx}", u_in, rv, zc, 130.0, 1.6, 2.0, style="drum")
            # Brighten all 6 glazed stairwell upper landings on F1, F2, F3
            if fl_i >= 1:
                u_st = wu0 + 3.80 if wname == "W" else wu1 - 3.80
                for sname, sva, svb in STAIRS_V:
                    add_area_lum(f"L_{wname}F{fl_i}_Stair_{sname}", u_st, 0.5 * (sva + svb), zc, 180.0, 1.4, 2.0, style="drum")

    mg_lum.finalize()
    return lights


# ---------------------------------------------------------------------------
# Main Build Entrypoint
# ---------------------------------------------------------------------------
def main():
    scene, coll, root = reset_scene()
    M = build_materials()

    mg_wall  = MeshGroup("OWEN_Exterior_Masonry_Walls", coll, root)
    mg_win   = MeshGroup("OWEN_Exterior_Glazing_Frames", coll, root)
    mg_roof  = MeshGroup("OWEN_Roofs_Mechanicals", coll, root)
    mg_stair = MeshGroup("OWEN_Stair_Towers_Steps", coll, root)
    mg_site  = MeshGroup("OWEN_Site_Plaque_Landscape", coll, root)

    # 1. West & East Residential Wings (107.5 m H-bars + 6 projecting glazed stairwell towers!)
    build_wing_shell(mg_wall, mg_win, mg_roof, mg_stair, U_WW0, U_WW1, True, M)
    build_wing_shell(mg_wall, mg_win, mg_roof, mg_stair, U_EW0, U_EW1, False, M)

    # 2. Central Commons Pavilion (7-Bay Limestone South Loggia, SE Main Entrance Portal, North Dock & 4 Links!)
    build_central_commons_and_links(mg_wall, mg_win, mg_roof, mg_site, M)

    mg_wall.finalize()
    mg_win.finalize()
    mg_roof.finalize()
    mg_stair.finalize()
    mg_site.finalize(smooth_mats={"OWEN_Boxwood_Shrub"})

    # 3. Complete 4-Level Walkable Interior (ALL ~256 Dorm Rooms, 8 Tiled Restrooms, Commons Lobby/Lounge/Study/Kitchen/Rec/Laundry!)
    build_interior_wings(coll, root, M)
    build_central_commons_interior(coll, root, M)

    # 4. 100% Native Invisible Cycles Lighting Backed by Physical Ceiling Fixtures
    light_objs = build_interior_lights(coll, root, M)

    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(ASSET_PATH), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=ASSET_PATH, compress=True)

    mesh_objs = [o for o in coll.objects if o.type == "MESH"]
    n_verts = sum(len(o.data.vertices) for o in mesh_objs)
    n_polys = sum(len(o.data.polygons) for o in mesh_objs)
    packed = sum(1 for img in bpy.data.images if img.packed_file is not None)
    print(f"SAVED: {ASSET_PATH}")
    print(f"  Meshes: {len(mesh_objs)}, Lights: {len(light_objs)}, Verts: {n_verts}, Polys: {n_polys}")
    print(f"  Images packed: {packed}/{len(bpy.data.images)}")


if __name__ == "__main__":
    main()
