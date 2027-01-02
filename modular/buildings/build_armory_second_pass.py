"""Second-pass reproducible builder for Purdue University Armory (AR, 812 Third St) — r05.

Constructs BOTH the complete exterior and full walkable multi-floor interior
strictly inside the verified Purdue GIS footprint (50.876 m E-W x 88.612 m N-S)
with ZERO coplanar z-fighting, ZERO door/slab/window clipping, built-in native
interior lighting, readable 3D 'PURDUE / ROTC' signage, multi-pane headhouse
muntins, silver-louvered clerestory monitor, finished wainscoted corridors,
code-compliant clear stairwells, and sculpted architectural furnishings.

Run from repo root:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
    --background --threads 2 --python modular/buildings/build_armory_second_pass.py < /dev/null
"""
from __future__ import annotations

import hashlib
import json
import math
import os

import bmesh
import bpy
from mathutils import Vector

# ---------------------------------------------------------------------------
# Verified GIS & Architectural Dimensions (local meters: X east, Y north, Z up)
# ---------------------------------------------------------------------------
ASSET_REL = "modular/buildings/armory.blend"
COLLECTION_NAME = "Asset_armory"
SCENE_NAME = "Building_armory"
BUILDING_ID = "armory"

X0 = -35.235137
X1 = 15.640792
Y0 = -43.967259
Y1 = 44.644985
W = X1 - X0                # 50.8759 m
L = Y1 - Y0                # 88.6122 m
CX = 0.5 * (X0 + X1)       # -9.7972 m
HALF_W = 0.5 * W           # 25.4380 m

# Structural divisions
HH_DEPTH = 13.80           # South 2-story headhouse depth (N-S)
Y_HH = Y0 + HH_DEPTH       # -30.1673 m
DH_LEN = Y1 - Y_HH         # 74.8122 m (9 bays @ 8.20 m + 0.506 m end margins)
N_DH_BAYS = 9
DH_BAY_W = 8.20
DH_Y_START = Y_HH + 0.5 * (DH_LEN - N_DH_BAYS * DH_BAY_W)
T_WALL = 0.50
EPS = 0.004                # 4 mm separation guard eliminating all coplanar face z-fighting

# Vertical levels (calibrated from Apr 2026 & Aug 2019 Street View + Archives)
Z_GROUND = 0.00
Z_DH_FLOOR = 0.04
Z_PLINTH_DH = 1.15
Z_PLINTH_HH = 1.45
Z_L1_FLOOR = 1.00
Z_L1_CEIL = 4.68
Z_L1_SLAB_BOT = 4.72
Z_L2_FLOOR = 5.00
Z_L2_CEIL = 9.20
Z_HH_ROOF = 9.55
Z_HH_PARAPET = 10.45
Z_HH_PIER_TOP = 11.10

Z_DH_EAVE = 5.25
Z_DH_RIDGE = 16.80
ROOF_SLOPE = (Z_DH_RIDGE - Z_DH_EAVE) / HALF_W   # ~0.4540 (24.4 deg)
Z_GABLE_PEAK = 18.50

# Clerestory monitor
MON_HALF_W = 6.70          # 13.40 m wide
MON_Y0 = -22.00
MON_Y1 = 36.00
Z_MON_BASE = Z_DH_EAVE + (HALF_W - MON_HALF_W) * ROOF_SLOPE  # ~13.76 m
Z_MON_EAVE = 16.20
Z_MON_RIDGE = 17.55

# Headhouse South 9-bay layout (4 + 1 center + 4)
ENTRY_CLEAR_W = 5.40
CENTER_PIER_W = 1.40
CORNER_PIER_W = 1.55
MID_PIER_W = 0.92
_SIDE_SPAN = HALF_W - 0.5 * ENTRY_CLEAR_W - CENTER_PIER_W - CORNER_PIER_W
_SIDE_BAY_CLEAR = (_SIDE_SPAN - 3.0 * MID_PIER_W) / 4.0
_SIDE_BAY_PITCH = _SIDE_BAY_CLEAR + MID_PIER_W

SOUTH_BAYS = []
for _i in range(4):
    _bx0 = X0 + CORNER_PIER_W + _i * _SIDE_BAY_PITCH
    SOUTH_BAYS.append((_bx0, _bx0 + _SIDE_BAY_CLEAR))
SOUTH_BAYS.append((CX - 0.5 * ENTRY_CLEAR_W, CX + 0.5 * ENTRY_CLEAR_W))
for _i in range(4):
    _bx0 = CX + 0.5 * ENTRY_CLEAR_W + CENTER_PIER_W + _i * _SIDE_BAY_PITCH
    SOUTH_BAYS.append((_bx0, _bx0 + _SIDE_BAY_CLEAR))

SOUTH_PIER_XS = [
    SOUTH_BAYS[0][1] + 0.5 * MID_PIER_W,
    SOUTH_BAYS[1][1] + 0.5 * MID_PIER_W,
    SOUTH_BAYS[2][1] + 0.5 * MID_PIER_W,
    SOUTH_BAYS[3][1] + 0.5 * CENTER_PIER_W,
    SOUTH_BAYS[4][1] + 0.5 * CENTER_PIER_W,
    SOUTH_BAYS[5][1] + 0.5 * MID_PIER_W,
    SOUTH_BAYS[6][1] + 0.5 * MID_PIER_W,
    SOUTH_BAYS[7][1] + 0.5 * MID_PIER_W,
]

# Headhouse East & West side return 3-bay layout
SIDE_HH_BAY_W = 2.65
SIDE_HH_BAY_Y = [
    Y0 + 3.05,
    Y0 + 6.90,
    Y0 + 10.75,
]


def roof_z_at(x: float) -> float:
    return Z_DH_RIDGE - abs(x - CX) * ROOF_SLOPE


# ---------------------------------------------------------------------------
# Procedural Portable PBR Materials (Zero External Image Dependencies)
# ---------------------------------------------------------------------------
def _bsdf(mat):
    nt = mat.node_tree
    return nt, nt.nodes.get("Principled BSDF")


def make_plain_mat(name, rgb, rough=0.6, metal=0.0, spec=0.5):
    m = bpy.data.materials.new(name)
    _, p = _bsdf(m)
    p.inputs["Base Color"].default_value = (*rgb, 1.0)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in p.inputs:
        p.inputs["Specular IOR Level"].default_value = spec
    m.diffuse_color = (*rgb, 1.0)
    return m


def make_brick_mat(name, c1=(0.30, 0.088, 0.055), c2=(0.19, 0.052, 0.032),
                   mortar=(0.36, 0.33, 0.29), rough=0.84, bump=0.14, mortar_smooth=0.22):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.22
    bt.inputs["Row Height"].default_value = 0.075
    bt.inputs["Mortar Size"].default_value = 0.010
    bt.inputs["Mortar Smooth"].default_value = mortar_smooth
    bt.inputs["Color1"].default_value = (*c1, 1.0)
    bt.inputs["Color2"].default_value = (*c2, 1.0)
    bt.inputs["Mortar"].default_value = (*mortar, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.35
    noise.inputs["Detail"].default_value = 5.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.22
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.76, 0.72, 0.68, 1.0)
    ramp.color_ramp.elements[1].position = 0.80
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], mix.inputs["A"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.014
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    m.diffuse_color = (*c1, 1.0)
    return m


def make_limestone_mat(name, base=(0.66, 0.61, 0.51), dark=(0.50, 0.46, 0.38), rough=0.76):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.85
    bt.inputs["Row Height"].default_value = 0.42
    bt.inputs["Mortar Size"].default_value = 0.008
    bt.inputs["Color1"].default_value = (*base, 1.0)
    bt.inputs["Color2"].default_value = (*dark, 1.0)
    bt.inputs["Mortar"].default_value = (0.42, 0.39, 0.34, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.8
    noise.inputs["Detail"].default_value = 6.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MIX"
    mix.inputs["Factor"].default_value = 0.18
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], mix.inputs["A"])
    nt.links.new(noise.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.08
    bmp.inputs["Distance"].default_value = 0.01
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    m.diffuse_color = (*base, 1.0)
    return m


def make_clay_tile_mat(name, c1=(0.35, 0.145, 0.105), c2=(0.27, 0.11, 0.082)):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = 0.68
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.24
    bt.inputs["Row Height"].default_value = 0.34
    bt.inputs["Mortar Size"].default_value = 0.018
    bt.inputs["Color1"].default_value = (*c1, 1.0)
    bt.inputs["Color2"].default_value = (*c2, 1.0)
    bt.inputs["Mortar"].default_value = (0.14, 0.055, 0.042, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.22
    bmp.inputs["Distance"].default_value = 0.025
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    m.diffuse_color = (*c1, 1.0)
    return m


def make_standing_seam_mat(name, rgb=(0.64, 0.66, 0.68)):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = 0.40
    p.inputs["Metallic"].default_value = 0.55
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 2.8
    wave.inputs["Distortion"].default_value = 0.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (rgb[0] * 0.78, rgb[1] * 0.78, rgb[2] * 0.78, 1.0)
    ramp.color_ramp.elements[1].position = 0.14
    ramp.color_ramp.elements[1].color = (*rgb, 1.0)
    nt.links.new(tc.outputs["UV"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.16
    nt.links.new(wave.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    m.diffuse_color = (*rgb, 1.0)
    return m


def make_arch_glass_mat(name, tint=(0.76, 0.84, 0.88), alpha=0.26, rough=0.05):
    m = bpy.data.materials.new(name)
    nt, _ = _bsdf(m)
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (*tint, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (0.88, 0.93, 0.98, 1.0)
    glossy.inputs["Roughness"].default_value = rough
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = alpha
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix_cam = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], mix_sh.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_cam.inputs["Fac"])
    nt.links.new(mix_sh.outputs["Shader"], mix_cam.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_cam.inputs[2])
    nt.links.new(mix_cam.outputs["Shader"], out.inputs["Surface"])
    m.diffuse_color = (0.14, 0.22, 0.28, 0.45)
    return m


def make_monitor_translucent_mat(name):
    """Light frosted silver-grey translucent clerestory cladding (matches gsv_east_mid.jpg
    bright silver-grey louvered/ribbed look from outside while streaming daylight inside!)."""
    m = bpy.data.materials.new(name)
    nt, _ = _bsdf(m)
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.90, 0.93, 0.96, 1.0)
    diff = nt.nodes.new("ShaderNodeBsdfPrincipled")
    diff.inputs["Base Color"].default_value = (0.68, 0.71, 0.74, 1.0)
    diff.inputs["Roughness"].default_value = 0.36
    diff.inputs["Metallic"].default_value = 0.28
    mix_vis = nt.nodes.new("ShaderNodeMixShader")
    mix_vis.inputs["Fac"].default_value = 0.72
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(transp.outputs["BSDF"], mix_vis.inputs[1])
    nt.links.new(diff.outputs["BSDF"], mix_vis.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_vis.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    m.diffuse_color = (0.68, 0.71, 0.74, 0.75)
    return m


def make_concrete_floor_mat(name, base=(0.37, 0.35, 0.32), rough=0.46):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 4.10
    bt.inputs["Row Height"].default_value = 4.10
    bt.inputs["Mortar Size"].default_value = 0.014
    bt.inputs["Color1"].default_value = (*base, 1.0)
    bt.inputs["Color2"].default_value = (base[0] * 0.94, base[1] * 0.94, base[2] * 0.94, 1.0)
    bt.inputs["Mortar"].default_value = (0.26, 0.25, 0.23, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.6
    noise.inputs["Detail"].default_value = 5.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.12
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], mix.inputs["A"])
    nt.links.new(noise.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
    m.diffuse_color = (*base, 1.0)
    return m


def make_terrazzo_mat(name, base=(0.74, 0.71, 0.65)):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = 0.24
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 28.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.42, 0.39, 0.34, 1.0)
    e1 = ramp.color_ramp.elements.new(0.28)
    e1.color = (*base, 1.0)
    ramp.color_ramp.elements[2].position = 1.0
    ramp.color_ramp.elements[2].color = (0.82, 0.79, 0.73, 1.0)
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    m.diffuse_color = (*base, 1.0)
    return m


def make_emissive_mat(name, rgb=(1.0, 0.95, 0.85), strength=5.0):
    m = bpy.data.materials.new(name)
    _, p = _bsdf(m)
    p.inputs["Base Color"].default_value = (*rgb, 1.0)
    p.inputs["Emission Color"].default_value = (*rgb, 1.0)
    p.inputs["Emission Strength"].default_value = strength
    m.diffuse_color = (*rgb, 1.0)
    return m


def build_materials():
    return {
        "brick": make_brick_mat("AR_Brick_Exterior"),
        "brick_infill": make_brick_mat(
            "AR_Brick_Infill", c1=(0.27, 0.082, 0.052), c2=(0.20, 0.058, 0.036),
            mortar=(0.34, 0.31, 0.28), rough=0.86, bump=0.14, mortar_smooth=0.30
        ),
        # Softened mortar_smooth=0.65 eliminates procedural brick moire on huge interior gable walls!
        "brick_int": make_brick_mat(
            "AR_Brick_Interior", c1=(0.27, 0.095, 0.060), c2=(0.21, 0.072, 0.045),
            mortar=(0.33, 0.28, 0.24), rough=0.82, bump=0.06, mortar_smooth=0.65
        ),
        "limestone": make_limestone_mat("AR_Bedford_Limestone"),
        "limestone_carved": make_limestone_mat(
            "AR_Limestone_Carved", base=(0.72, 0.67, 0.57), dark=(0.60, 0.56, 0.47), rough=0.72
        ),
        "clay_tile": make_clay_tile_mat("AR_Clay_Roof_Tile"),
        "monitor_metal": make_standing_seam_mat("AR_Monitor_StandingSeam"),
        "monitor_louver_glass": make_monitor_translucent_mat("AR_Monitor_Clerestory_Glass"),
        "roof_membrane": make_plain_mat("AR_Headhouse_Membrane", (0.58, 0.58, 0.56), rough=0.88),
        "dark_bronze": make_plain_mat("AR_Dark_Bronze_Metal", (0.09, 0.08, 0.075), rough=0.38, metal=0.65),
        "black_iron": make_plain_mat("AR_Wrought_Iron", (0.05, 0.05, 0.055), rough=0.40, metal=0.78),
        "cream_sash": make_plain_mat("AR_Cream_Window_Sash", (0.86, 0.84, 0.78), rough=0.38),
        "glass": make_arch_glass_mat("AR_Architectural_Glass", tint=(0.78, 0.86, 0.90), alpha=0.24),
        "glass_dark": make_arch_glass_mat("AR_DrillHall_Glass", tint=(0.64, 0.72, 0.76), alpha=0.30),
        "concrete": make_plain_mat("AR_Concrete", (0.56, 0.54, 0.50), rough=0.82),
        "drill_floor": make_concrete_floor_mat("AR_Drill_Floor_Concrete", base=(0.38, 0.36, 0.33), rough=0.46),
        "steel_truss": make_plain_mat("AR_Steel_Truss_Grey", (0.30, 0.32, 0.35), rough=0.42, metal=0.76),
        "roof_deck_int": make_plain_mat("AR_Roof_Deck_Interior", (0.50, 0.48, 0.45), rough=0.74),
        "terrazzo": make_terrazzo_mat("AR_Lobby_Terrazzo"),
        "tile_restroom": make_concrete_floor_mat("AR_Restroom_Tile", base=(0.76, 0.75, 0.72), rough=0.28),
        "plaster": make_plain_mat("AR_Interior_Plaster", (0.84, 0.81, 0.75), rough=0.76),
        "ceiling_tile": make_plain_mat("AR_Acoustic_Ceiling", (0.88, 0.87, 0.84), rough=0.84),
        "oak": make_plain_mat("AR_Dark_Oak_Wood", (0.24, 0.13, 0.065), rough=0.38),
        "maple": make_plain_mat("AR_Light_Wood_Desk", (0.52, 0.36, 0.20), rough=0.42),
        "purdue_gold": make_plain_mat("AR_Purdue_Gold", (0.78, 0.61, 0.22), rough=0.26, metal=0.72),
        "brass": make_plain_mat("AR_Brass_Trim", (0.76, 0.58, 0.20), rough=0.24, metal=0.88),
        "aluminum": make_plain_mat("AR_Brushed_Aluminum", (0.74, 0.76, 0.78), rough=0.30, metal=0.85),
        "navy_blue": make_plain_mat("AR_Navy_Blue", (0.06, 0.12, 0.28), rough=0.65),
        "army_green": make_plain_mat("AR_Army_Green", (0.12, 0.22, 0.11), rough=0.68),
        "crimson": make_plain_mat("AR_Crimson_Banner", (0.48, 0.07, 0.08), rough=0.65),
        "af_blue": make_plain_mat("AR_AF_Blue", (0.09, 0.20, 0.42), rough=0.65),
        "leather": make_plain_mat("AR_Leather_Chair", (0.18, 0.09, 0.055), rough=0.40),
        "whiteboard": make_plain_mat("AR_Whiteboard", (0.93, 0.94, 0.95), rough=0.14),
        "banner_gold": make_plain_mat("AR_Banner_Gold", (0.80, 0.65, 0.24), rough=0.55),
        "banner_black": make_plain_mat("AR_Banner_Black", (0.06, 0.06, 0.07), rough=0.62),
        "door_tan": make_plain_mat("AR_Overhead_Door_Tan", (0.58, 0.52, 0.44), rough=0.58),
        "light_warm": make_emissive_mat("AR_Light_Warm", (1.0, 0.93, 0.80), strength=4.5),
        "light_sconce": make_emissive_mat("AR_Light_Sconce", (1.0, 0.88, 0.65), strength=2.2),
        "light_highbay": make_emissive_mat("AR_Light_HighBay", (0.98, 0.97, 0.94), strength=32.0),
        "exit_sign": make_emissive_mat("AR_Exit_Sign_Red", (0.95, 0.12, 0.08), strength=6.0),
    }


# ---------------------------------------------------------------------------
# Fast BMesh Builder Helpers (with True Meter Box UVs & Clean Geometry)
# ---------------------------------------------------------------------------
class MeshGroup:
    def __init__(self, name: str, mats_dict: dict):
        self.name = name
        self.mats_dict = mats_dict
        self.bm = bmesh.new()
        self.mat_list = []
        self.mat_idx = {}

    def mi(self, key: str) -> int:
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_list)
            self.mat_list.append(self.mats_dict[key])
        return self.mat_idx[key]

    def box(self, x0, x1, y0, y1, z0, z1, mat_key):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        idx = self.mi(mat_key)
        v = [
            self.bm.verts.new((x0, y0, z0)),
            self.bm.verts.new((x1, y0, z0)),
            self.bm.verts.new((x1, y1, z0)),
            self.bm.verts.new((x0, y1, z0)),
            self.bm.verts.new((x0, y0, z1)),
            self.bm.verts.new((x1, y0, z1)),
            self.bm.verts.new((x1, y1, z1)),
            self.bm.verts.new((x0, y1, z1)),
        ]
        for fv in (
            (v[0], v[3], v[2], v[1]),
            (v[4], v[5], v[6], v[7]),
            (v[0], v[1], v[5], v[4]),
            (v[2], v[3], v[7], v[6]),
            (v[1], v[2], v[6], v[5]),
            (v[3], v[0], v[4], v[7]),
        ):
            f = self.bm.faces.new(fv)
            f.material_index = idx

    def prism_xz(self, pts_xz, y0, y1, mat_key):
        if y1 <= y0 + 1e-5 or len(pts_xz) < 3:
            return
        idx = self.mi(mat_key)
        n = len(pts_xz)
        area = sum(pts_xz[i][0] * pts_xz[(i + 1) % n][1] - pts_xz[(i + 1) % n][0] * pts_xz[i][1] for i in range(n))
        if abs(area) < 1e-6:
            return
        if area < 0:
            pts_xz = list(reversed(pts_xz))
        v0 = [self.bm.verts.new((x, y0, z)) for x, z in pts_xz]
        v1 = [self.bm.verts.new((x, y1, z)) for x, z in pts_xz]
        f0 = self.bm.faces.new(v0); f0.material_index = idx
        f1 = self.bm.faces.new(list(reversed(v1))); f1.material_index = idx
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new((v0[j], v0[i], v1[i], v1[j]))
            f.material_index = idx

    def prism_yz(self, pts_yz, x0, x1, mat_key):
        if x1 <= x0 + 1e-5 or len(pts_yz) < 3:
            return
        idx = self.mi(mat_key)
        n = len(pts_yz)
        area = sum(pts_yz[i][0] * pts_yz[(i + 1) % n][1] - pts_yz[(i + 1) % n][0] * pts_yz[i][1] for i in range(n))
        if abs(area) < 1e-6:
            return
        if area < 0:
            pts_yz = list(reversed(pts_yz))
        v0 = [self.bm.verts.new((x0, y, z)) for y, z in pts_yz]
        v1 = [self.bm.verts.new((x1, y, z)) for y, z in pts_yz]
        f0 = self.bm.faces.new(list(reversed(v0))); f0.material_index = idx
        f1 = self.bm.faces.new(v1); f1.material_index = idx
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new((v0[i], v0[j], v1[j], v1[i]))
            f.material_index = idx

    def beam(self, p0, p1, w, h, mat_key, trim_ends=0.0):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        L_seg = d.length
        if L_seg < 2 * trim_ends + 1e-4:
            return
        t = d / L_seg
        if trim_ends > 0.0:
            p0 = p0 + t * trim_ends
            p1 = p1 - t * trim_ends
        up = Vector((0, 0, 1)) if abs(t.z) < 0.95 else Vector((0, 1, 0))
        s = t.cross(up).normalized() * (0.5 * w)
        u = s.cross(t).normalized() * (0.5 * h)
        idx = self.mi(mat_key)
        c0 = [p0 - s - u, p0 + s - u, p0 + s + u, p0 - s + u]
        c1 = [p1 - s - u, p1 + s - u, p1 + s + u, p1 - s + u]
        v0 = [self.bm.verts.new(p) for p in c0]
        v1 = [self.bm.verts.new(p) for p in c1]
        for fv in (
            (v0[0], v0[3], v0[2], v0[1]),
            (v1[0], v1[1], v1[2], v1[3]),
            (v0[0], v0[1], v1[1], v1[0]),
            (v0[1], v0[2], v1[2], v1[1]),
            (v0[2], v0[3], v1[3], v1[2]),
            (v0[3], v0[0], v1[0], v1[3]),
        ):
            f = self.bm.faces.new(fv)
            f.material_index = idx

    def cyl(self, cx, cy, z0, z1, r_bot, segs, mat_key, r_top=None):
        if r_top is None:
            r_top = r_bot
        idx = self.mi(mat_key)
        bot = [self.bm.verts.new((cx + r_bot * math.cos(2 * math.pi * i / segs),
                                  cy + r_bot * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        top = [self.bm.verts.new((cx + r_top * math.cos(2 * math.pi * i / segs),
                                  cy + r_top * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        fb = self.bm.faces.new(list(reversed(bot))); fb.material_index = idx
        ft = self.bm.faces.new(top); ft.material_index = idx
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new((bot[i], bot[j], top[j], top[i]))
            f.material_index = idx

    def torus_ring(self, cx, cy, cz, R, r_tube, segs_major=36, segs_minor=12, mat_key="brass"):
        """Smooth circular brass ring (for historic chandelier, zero faceted octagon look!)."""
        idx = self.mi(mat_key)
        rings = []
        for i in range(segs_major):
            a = 2 * math.pi * i / segs_major
            ca, sa = math.cos(a), math.sin(a)
            ring = []
            for j in range(segs_minor):
                b = 2 * math.pi * j / segs_minor
                cb, sb = math.cos(b), math.sin(b)
                rr = R + r_tube * cb
                ring.append(self.bm.verts.new((cx + rr * ca, cy + rr * sa, cz + r_tube * sb)))
            rings.append(ring)
        for i in range(segs_major):
            ni = (i + 1) % segs_major
            for j in range(segs_minor):
                nj = (j + 1) % segs_minor
                f = self.bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))
                f.material_index = idx

    def quad(self, p0, p1, p2, p3, mat_key):
        idx = self.mi(mat_key)
        vs = [self.bm.verts.new(p) for p in (p0, p1, p2, p3)]
        f = self.bm.faces.new(vs)
        f.material_index = idx

    def draped_flag(self, fx, fy, z0, pole_h, mat_key, yaw_deg=0.0):
        """Graceful angled & pleated ceremonial flag on finialed brass pole & weighted base."""
        # Weighted stepped circular brass base
        self.cyl(fx, fy, z0, z0 + 0.05, 0.22, 20, "brass", r_top=0.19)
        self.cyl(fx, fy, z0 + 0.05, z0 + 0.12, 0.15, 16, "brass", r_top=0.08)
        # Brass pole + spear/globe finial
        self.cyl(fx, fy, z0 + 0.12, z0 + pole_h - 0.14, 0.024, 12, "brass")
        self.cyl(fx, fy, z0 + pole_h - 0.14, z0 + pole_h - 0.06, 0.045, 12, "purdue_gold", r_top=0.045)
        self.cyl(fx, fy, z0 + pole_h - 0.06, z0 + pole_h + 0.08, 0.042, 12, "purdue_gold", r_top=0.004)
        # Draped wavy hanging cloth (5 pleated strips hanging gracefully downward along pole!)
        ang = math.radians(yaw_deg)
        ux, uy = math.cos(ang), math.sin(ang)
        vx, vy = -uy, ux
        idx = self.mi(mat_key)
        n_u, n_v = 7, 5
        grid = []
        for iu in range(n_u):
            tu = iu / (n_u - 1)   # 0 = top-hoist near finial, 1 = outer fly hanging down
            row = []
            for iv in range(n_v):
                tv = iv / (n_v - 1)   # 0 = top edge, 1 = bottom hem
                # Flag drapes naturally downward as tu increases, with soft vertical pleats
                dist_out = 0.04 + 0.58 * tu * (0.55 + 0.45 * tv)
                z_drop = 0.38 * (tu ** 1.25) + 1.25 * tv
                pleat = 0.055 * math.sin(tu * math.pi * 2.5) * (0.25 + 0.75 * tv)
                px = fx + ux * dist_out + vx * pleat
                py = fy + uy * dist_out + vy * pleat
                pz = z0 + pole_h - 0.22 - z_drop
                row.append(self.bm.verts.new((px, py, pz)))
            grid.append(row)
        # Double-sided thin cloth with gold fringe bottom
        idx_g = self.mi("banner_gold")
        for iu in range(n_u - 1):
            for iv in range(n_v - 1):
                m_use = idx_g if iv == n_v - 2 else idx
                f = self.bm.faces.new((grid[iu][iv], grid[iu + 1][iv], grid[iu + 1][iv + 1], grid[iu][iv + 1]))
                f.material_index = m_use

    def finalize(self, col, parent=None):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        uv_layer = self.bm.loops.layers.uv.verify()
        for f in self.bm.faces:
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for lp in f.loops:
                co = lp.vert.co
                if az >= ax and az >= ay:
                    lp[uv_layer].uv = (co.y, co.x)
                elif ay >= ax:
                    lp[uv_layer].uv = (co.x, co.z)
                else:
                    lp[uv_layer].uv = (co.y, co.z)
        me = bpy.data.meshes.new(self.name + "_Mesh")
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        col.objects.link(ob)
        if parent is not None:
            ob.parent = parent
        return ob


def seg_arch_pts(cx, half_w, z_spring, z_crown, segs=12):
    rise = z_crown - z_spring
    if rise <= 1e-4:
        return [(cx - half_w, z_spring), (cx + half_w, z_spring)]
    R = (half_w * half_w + rise * rise) / (2.0 * rise)
    zc = z_crown - R
    ang_max = math.asin(min(0.999, half_w / R))
    return [(cx + R * math.sin(-ang_max + 2.0 * ang_max * (i / segs)),
             zc + R * math.cos(-ang_max + 2.0 * ang_max * (i / segs))) for i in range(segs + 1)]


def add_punched_wall_y(mg: MeshGroup, x0, x1, y_out, y_in, z0, z1, openings, mat_key):
    ya, yb = min(y_out, y_in), max(y_out, y_in)
    xs = sorted(set([x0, x1] + [v for o in openings for v in (o[0], o[1]) if x0 < v < x1]))
    zs = sorted(set([z0, z1] + [v for o in openings for v in (o[2], o[3]) if z0 < v < z1]))
    for i in range(len(xs) - 1):
        xa, xb = xs[i], xs[i + 1]
        xc = 0.5 * (xa + xb)
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            zc = 0.5 * (za + zb)
            if not any(o[0] <= xc <= o[1] and o[2] <= zc <= o[3] for o in openings):
                mg.box(xa, xb, ya, yb, za, zb, mat_key)


def add_punched_wall_x(mg: MeshGroup, y0, y1, x_out, x_in, z0, z1, openings, mat_key):
    xa, xb = min(x_out, x_in), max(x_out, x_in)
    ys = sorted(set([y0, y1] + [v for o in openings for v in (o[0], o[1]) if y0 < v < y1]))
    zs = sorted(set([z0, z1] + [v for o in openings for v in (o[2], o[3]) if z0 < v < z1]))
    for i in range(len(ys) - 1):
        ya, yb = ys[i], ys[i + 1]
        yc = 0.5 * (ya + yb)
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            zc = 0.5 * (za + zb)
            if not any(o[0] <= yc <= o[1] and o[2] <= zc <= o[3] for o in openings):
                mg.box(xa, xb, ya, yb, za, zb, mat_key)


# ---------------------------------------------------------------------------
# Zero-Overlap Detailed Multi-Pane Window Units (EXT-2 + Zero Sash Coplanars!)
# ---------------------------------------------------------------------------
def add_window_unit_y(mg: MeshGroup, x0, x1, y_face, inward_dir, z0, z1,
                      cols=3, rows=2, sub_cols=2, sash_mat="cream_sash", glass_mat="glass",
                      arched=False, z_spring=None, sill=True, head_trim=True):
    w = x1 - x0
    cx = 0.5 * (x0 + x1)
    y_frame = y_face + inward_dir * 0.14
    y_glass = y_face + inward_dir * 0.21
    ft = 0.062
    fy0, fy1 = min(y_frame, y_frame + inward_dir * 0.11), max(y_frame, y_frame + inward_dir * 0.11)

    # Non-overlapping limestone sill protruding strictly outside wall face
    if sill:
        sy_out = y_face - inward_dir * 0.085
        sy_in = y_face - inward_dir * EPS
        mg.box(x0 - 0.08, x1 + 0.08, min(sy_out, sy_in), max(sy_out, sy_in), z0 - 0.11, z0 + 0.01, "limestone")
        # Interior sill stool cleanly inside opening without touching exterior brick face
        mg.box(x0 + EPS, x1 - EPS, min(y_face + inward_dir * 0.02, y_face + inward_dir * (T_WALL - 0.02)),
               max(y_face + inward_dir * 0.02, y_face + inward_dir * (T_WALL - 0.02)), z0, z0 + 0.025, "limestone")

    z_bot_clear = z0 + (0.028 if sill else 0.0)

    if not arched:
        # Non-overlapping frame: sill & head run full width; jambs & mullions run strictly between them!
        mg.box(x0 + EPS, x1 - EPS, fy0, fy1, z_bot_clear, z_bot_clear + ft, sash_mat)
        mg.box(x0 + EPS, x1 - EPS, fy0, fy1, z1 - ft, z1 - EPS, sash_mat)
        mg.box(x0 + EPS, x0 + ft, fy0, fy1, z_bot_clear + ft + EPS, z1 - ft - EPS, sash_mat)
        mg.box(x1 - ft, x1 - EPS, fy0, fy1, z_bot_clear + ft + EPS, z1 - ft - EPS, sash_mat)
        # Main vertical mullions (strictly between top & bottom frame bars)
        for c in range(1, cols):
            mx = x0 + w * (c / cols)
            mg.box(mx - 0.042, mx + 0.042, fy0 + EPS, fy1 - EPS, z_bot_clear + ft + EPS, z1 - ft - EPS, sash_mat)
        # Fine sub-muntins offset cleanly in depth from main mullions -> ZERO sash overlap!
        gy0, gy1 = y_glass - 0.016, y_glass - 0.004
        for c in range(cols):
            ux0 = x0 + w * (c / cols)
            ux1 = x0 + w * ((c + 1) / cols)
            for sc_i in range(1, sub_cols):
                um = ux0 + (ux1 - ux0) * (sc_i / sub_cols)
                mg.box(um - 0.014, um + 0.014, gy0, gy1, z_bot_clear + ft + EPS, z1 - ft - EPS, sash_mat)
        # Horizontal rails offset cleanly on opposite side of glass plane -> ZERO muntin cross-overlap!
        hy0, hy1 = y_glass + 0.004, y_glass + 0.018
        for r in range(1, rows * 2):
            mz = z_bot_clear + (z1 - z_bot_clear) * (r / (rows * 2))
            bar_h = 0.028 if r == rows else 0.013
            mg.box(x0 + ft + EPS, x1 - ft - EPS, hy0, hy1, mz - bar_h, mz + bar_h, sash_mat)
        # Single glazing sheet centered cleanly between muntin planes
        mg.box(x0 + ft, x1 - ft, y_glass - 0.003, y_glass + 0.003, z_bot_clear + ft, z1 - ft, glass_mat)
        if head_trim:
            ht0 = y_face - inward_dir * 0.032
            ht1 = y_face - inward_dir * EPS
            mg.box(x0 - 0.05, x1 + 0.05, min(ht0, ht1), max(ht0, ht1), z1 + EPS, z1 + 0.16, "brick")
    else:
        zs = z_spring if z_spring is not None else (z1 - 0.45)
        pts = seg_arch_pts(cx, 0.5 * w, zs, z1, segs=14)
        # Fill brick spandrel corners strictly inside [x0+EPS..x1-EPS] & [y_face+EPS..y_in-EPS]
        ya = min(y_face + inward_dir * EPS, y_face + inward_dir * (T_WALL - EPS))
        yb = max(y_face + inward_dir * EPS, y_face + inward_dir * (T_WALL - EPS))
        sp_l = [(x0 + EPS, z1 - EPS)] + [p for p in pts if p[0] <= cx] + [(cx, z1 - EPS)]
        sp_r = [(cx, z1 - EPS)] + [p for p in pts if p[0] >= cx] + [(x1 - EPS, z1 - EPS)]
        mg.prism_xz(sp_l, ya, yb, "brick")
        mg.prism_xz(sp_r, ya, yb, "brick")
        # Projecting brick arch hood STRICTLY OUTSIDE wall face (no overlap with wall or keystone!)
        hy_out = y_face - inward_dir * 0.06
        hy_in = y_face - inward_dir * EPS
        outer_pts = seg_arch_pts(cx, 0.5 * w + 0.13, zs + 0.04, z1 + 0.21, segs=14)
        mg.prism_xz(pts + list(reversed(outer_pts)), min(hy_out, hy_in), max(hy_out, hy_in), "brick")
        # Limestone keystone & impost blocks proud of brick hood -> ZERO coplanar overlap!
        ky_out = y_face - inward_dir * 0.095
        ky_in = y_face - inward_dir * 0.062
        mg.box(cx - 0.14, cx + 0.14, min(ky_out, ky_in), max(ky_out, ky_in), z1 - 0.03, z1 + 0.25, "limestone")
        for sx in (x0 - 0.13, x1 - 0.01):
            mg.box(sx, sx + 0.14, min(ky_out, ky_in), max(ky_out, ky_in), zs - 0.09, zs + 0.10, "limestone")
        # Non-overlapping frame jambs, sill, arched head (inset 5mm inside brick spandrel -> ZERO brick/sash coplanar!)
        mg.box(x0 + 0.006, x1 - 0.006, fy0, fy1, z_bot_clear, z_bot_clear + ft, sash_mat)
        mg.box(x0 + 0.006, x0 + ft, fy0, fy1, z_bot_clear + ft + EPS, zs - 0.006, sash_mat)
        mg.box(x1 - ft, x1 - 0.006, fy0, fy1, z_bot_clear + ft + EPS, zs - 0.006, sash_mat)
        outer_sash = seg_arch_pts(cx, 0.5 * w - 0.006, zs - 0.006, z1 - 0.006, segs=14)
        inner_arch = seg_arch_pts(cx, 0.5 * w - ft, zs - 0.01, z1 - ft, segs=14)
        mg.prism_xz(outer_sash + list(reversed(inner_arch)), fy0, fy1, sash_mat)
        for c in range(1, cols):
            mx = x0 + w * (c / cols)
            mz_top = zs + (z1 - zs) * math.sin(math.pi * (c / cols)) - ft - EPS
            mg.box(mx - 0.038, mx + 0.038, fy0 + EPS, fy1 - EPS, z_bot_clear + ft + EPS, mz_top, sash_mat)
        # Sub-muntins & horizontal rails on separated depth planes
        for r in range(1, rows + 1):
            mz = z_bot_clear + (zs - z_bot_clear) * (r / (rows + 0.35))
            mg.box(x0 + ft + EPS, x1 - ft - EPS, y_glass + 0.004, y_glass + 0.018, mz - 0.020, mz + 0.020, sash_mat)
        glass_poly = [(x0 + ft, z_bot_clear + ft), (x1 - ft, z_bot_clear + ft)] + list(reversed(inner_arch))
        mg.prism_xz(glass_poly, y_glass - 0.003, y_glass + 0.003, glass_mat)


def add_window_unit_x(mg: MeshGroup, y0, y1, x_face, inward_dir, z0, z1,
                      cols=2, rows=2, sub_cols=1, sash_mat="cream_sash", glass_mat="glass",
                      arched=False, z_spring=None, sill=True):
    """Detailed recessed multi-pane window unit on West (inward_dir=+1) or East (inward_dir=-1) wall."""
    w = y1 - y0
    cy = 0.5 * (y0 + y1)
    x_frame = x_face + inward_dir * 0.14
    x_glass = x_face + inward_dir * 0.21
    ft = 0.058
    fx0, fx1 = min(x_frame, x_frame + inward_dir * 0.11), max(x_frame, x_frame + inward_dir * 0.11)

    if sill:
        sx_out = x_face - inward_dir * 0.085
        sx_in = x_face - inward_dir * EPS
        mg.box(min(sx_out, sx_in), max(sx_out, sx_in), y0 - 0.08, y1 + 0.08, z0 - 0.10, z0 + 0.01, "limestone")
        mg.box(min(x_face + inward_dir * 0.02, x_face + inward_dir * (T_WALL - 0.02)),
               max(x_face + inward_dir * 0.02, x_face + inward_dir * (T_WALL - 0.02)),
               y0 + EPS, y1 - EPS, z0, z0 + 0.025, "limestone")

    z_bot_clear = z0 + (0.028 if sill else 0.0)

    if not arched:
        mg.box(fx0, fx1, y0 + EPS, y1 - EPS, z_bot_clear, z_bot_clear + ft, sash_mat)
        mg.box(fx0, fx1, y0 + EPS, y1 - EPS, z1 - ft, z1 - EPS, sash_mat)
        mg.box(fx0, fx1, y0 + EPS, y0 + ft, z_bot_clear + ft + EPS, z1 - ft - EPS, sash_mat)
        mg.box(fx0, fx1, y1 - ft, y1 - EPS, z_bot_clear + ft + EPS, z1 - ft - EPS, sash_mat)
        for c in range(1, cols):
            my = y0 + w * (c / cols)
            mg.box(fx0 + EPS, fx1 - EPS, my - 0.034, my + 0.034, z_bot_clear + ft + EPS, z1 - ft - EPS, sash_mat)
        # Fine vertical sub-muntins (EXT-2: authentic multi-pane grids on East/West Floor 1 windows!)
        if sub_cols > 1:
            for c in range(cols):
                uy0 = y0 + w * (c / cols)
                uy1 = y0 + w * ((c + 1) / cols)
                for sc_i in range(1, sub_cols):
                    um = uy0 + (uy1 - uy0) * (sc_i / sub_cols)
                    mg.box(x_glass - 0.016, x_glass - 0.004, um - 0.012, um + 0.012,
                           z_bot_clear + ft + EPS, z1 - ft - EPS, sash_mat)
        # Horizontal rails offset cleanly on opposite side of glass plane
        for r in range(1, rows):
            mz = z_bot_clear + (z1 - z_bot_clear) * (r / rows)
            mg.box(x_glass + 0.004, x_glass + 0.018, y0 + ft + EPS, y1 - ft - EPS, mz - 0.016, mz + 0.016, sash_mat)
        mg.box(x_glass - 0.003, x_glass + 0.003, y0 + ft, y1 - ft, z_bot_clear + ft, z1 - ft, glass_mat)
    else:
        zs = z_spring if z_spring is not None else (z1 - 0.45)
        pts = seg_arch_pts(cy, 0.5 * w, zs, z1, segs=12)
        xa = min(x_face + inward_dir * EPS, x_face + inward_dir * (T_WALL - EPS))
        xb = max(x_face + inward_dir * EPS, x_face + inward_dir * (T_WALL - EPS))
        sp_l = [(y0 + EPS, z1 - EPS)] + [p for p in pts if p[0] <= cy] + [(cy, z1 - EPS)]
        sp_r = [(cy, z1 - EPS)] + [p for p in pts if p[0] >= cy] + [(y1 - EPS, z1 - EPS)]
        mg.prism_yz(sp_l, xa, xb, "brick")
        mg.prism_yz(sp_r, xa, xb, "brick")
        hx_out = x_face - inward_dir * 0.055
        hx_in = x_face - inward_dir * EPS
        outer_pts = seg_arch_pts(cy, 0.5 * w + 0.12, zs + 0.03, z1 + 0.20, segs=12)
        mg.prism_yz(pts + list(reversed(outer_pts)), min(hx_out, hx_in), max(hx_out, hx_in), "brick")
        # Keystone & impost blocks strictly proud of hood
        kx_out = x_face - inward_dir * 0.09
        kx_in = x_face - inward_dir * 0.058
        mg.box(min(kx_out, kx_in), max(kx_out, kx_in), cy - 0.11, cy + 0.11, z1 - 0.03, z1 + 0.23, "limestone")
        for sy in (y0 - 0.11, y1 - 0.01):
            mg.box(min(kx_out, kx_in), max(kx_out, kx_in), sy, sy + 0.12, zs - 0.08, zs + 0.09, "limestone")
        # Frame + full multi-pane arched muntin grid (inset 6mm inside brick spandrel -> ZERO brick/sash coplanar!)
        mg.box(fx0, fx1, y0 + 0.006, y1 - 0.006, z_bot_clear, z_bot_clear + ft, sash_mat)
        mg.box(fx0, fx1, y0 + 0.006, y0 + ft, z_bot_clear + ft + EPS, zs - 0.006, sash_mat)
        mg.box(fx0, fx1, y1 - ft, y1 - 0.006, z_bot_clear + ft + EPS, zs - 0.006, sash_mat)
        outer_sash = seg_arch_pts(cy, 0.5 * w - 0.006, zs - 0.006, z1 - 0.006, segs=12)
        inner_arch = seg_arch_pts(cy, 0.5 * w - ft, zs - 0.01, z1 - ft, segs=12)
        mg.prism_yz(outer_sash + list(reversed(inner_arch)), fx0, fx1, sash_mat)
        rise = z1 - zs
        R = (0.25 * w * w + rise * rise) / (2.0 * rise)
        zc_a = z1 - R
        for c in range(1, cols):
            my = y0 + w * (c / cols)
            dy = my - cy
            mz_top = zc_a + math.sqrt(max(0.0, R * R - dy * dy)) - ft - EPS
            mt = 0.034 if c == cols // 2 else 0.016
            mg.box(fx0 + EPS, fx1 - EPS, my - mt, my + mt, z_bot_clear + ft + EPS, mz_top, sash_mat)
        for r in range(1, rows + 1):
            mz = z_bot_clear + (zs - z_bot_clear) * (r / (rows + 0.25))
            mg.box(x_glass + 0.004, x_glass + 0.018, y0 + ft + EPS, y1 - ft - EPS, mz - 0.015, mz + 0.015, sash_mat)
        glass_poly = [(y0 + ft, z_bot_clear + ft), (y1 - ft, z_bot_clear + ft)] + list(reversed(inner_arch))
        mg.prism_yz(glass_poly, x_glass - 0.003, x_glass + 0.003, glass_mat)


# ---------------------------------------------------------------------------
# Crisp 3D Block Vector Letters for 'PURDUE' / 'ROTC' Sign (INT-3!)
# ---------------------------------------------------------------------------
_LETTER_STROKES = {
    "P": [(0, 0, 0, 1), (0, 1, 0.85, 1), (0.85, 1, 0.85, 0.52), (0, 0.52, 0.85, 0.52)],
    "U": [(0, 1, 0, 0), (0, 0, 0.85, 0), (0.85, 0, 0.85, 1)],
    "R": [(0, 0, 0, 1), (0, 1, 0.85, 1), (0.85, 1, 0.85, 0.52), (0, 0.52, 0.85, 0.52), (0.35, 0.52, 0.88, 0)],
    "D": [(0, 0, 0, 1), (0, 1, 0.65, 1), (0.65, 1, 0.88, 0.72), (0.88, 0.72, 0.88, 0.28),
          (0.88, 0.28, 0.65, 0), (0.65, 0, 0, 0)],
    "E": [(0, 0, 0, 1), (0, 1, 0.85, 1), (0, 0.52, 0.72, 0.52), (0, 0, 0.85, 0)],
    "O": [(0, 0, 0, 1), (0, 1, 0.85, 1), (0.85, 1, 0.85, 0), (0.85, 0, 0, 0)],
    "T": [(0, 1, 0.90, 1), (0.45, 1, 0.45, 0)],
    "C": [(0.85, 1, 0, 1), (0, 1, 0, 0), (0, 0, 0.85, 0)],
}


def add_block_text_xz(mg: MeshGroup, text: str, cx: float, y_pos: float, z_bot: float,
                      char_w: float, char_h: float, spacing: float, stroke: float, depth: float,
                      mat_key: str, flip_x: bool = False):
    """Build crisp 3D block vector lettering on an XZ plane.
    When flip_x=True, lays out right-to-left along -X (mirroring each glyph horizontally)
    so text mounted behind the North window reads left-to-right from OUTSIDE looking South."""
    total_w = len(text) * char_w + max(0, len(text) - 1) * spacing
    x_cur = (cx + 0.5 * total_w - char_w) if flip_x else (cx - 0.5 * total_w)
    for ch in text:
        strokes = _LETTER_STROKES.get(ch, [])
        for si, (u0, v0, u1, v1) in enumerate(strokes):
            # Offset each stroke by tiny 2 mm in Y so intersecting strokes have zero coplanar overlap!
            yo = y_pos + (si - 1.5) * 0.002
            uu0 = (1.0 - u0) if flip_x else u0
            uu1 = (1.0 - u1) if flip_x else u1
            p0 = (x_cur + uu0 * char_w, yo, z_bot + v0 * char_h)
            p1 = (x_cur + uu1 * char_w, yo, z_bot + v1 * char_h)
            mg.beam(p0, p1, depth, stroke, mat_key)
        x_cur += -(char_w + spacing) if flip_x else (char_w + spacing)


# ---------------------------------------------------------------------------
# Exterior Part 1: South 2-Story Headhouse (Zero Coplanars, Full Muntins, Sculpted Cartouches)
# ---------------------------------------------------------------------------
def add_sculpted_cartouche(mg: MeshGroup, u_c, z_bot, z_top, face_coord, out_dir, axis="Y"):
    """3-tier classical Bedford limestone relief cartouche (strictly non-overlapping layers!)."""
    zc = 0.5 * (z_bot + z_top)
    # Tier 1: outer molded frame backing (+0.005 .. +0.055 proud of pier face)
    # Tier 2: inner stepped heraldic tablet (+0.058 .. +0.100)
    # Tier 3: center carved crest boss & top/bottom scroll moldings (+0.103 .. +0.140)
    layers = [
        (0.006, 0.055, 0.52, 0.78, "limestone"),
        (0.058, 0.100, 0.38, 0.56, "limestone_carved"),
        (0.103, 0.138, 0.18, 0.28, "limestone_carved"),
    ]
    for d0, d1, hu, hz, mkey in layers:
        c0 = face_coord + out_dir * d0
        c1 = face_coord + out_dir * d1
        ca, cb = min(c0, c1), max(c0, c1)
        if axis == "Y":
            mg.box(u_c - hu, u_c + hu, ca, cb, zc - hz, zc + hz, mkey)
        else:
            mg.box(ca, cb, u_c - hu, u_c + hu, zc - hz, zc + hz, mkey)
    # Top & bottom horizontal carved scroll bars on Tier 2
    for dz in (-0.64, +0.64):
        c0 = face_coord + out_dir * 0.058
        c1 = face_coord + out_dir * 0.115
        ca, cb = min(c0, c1), max(c0, c1)
        if axis == "Y":
            mg.box(u_c - 0.46, u_c + 0.46, ca, cb, zc + dz - 0.06, zc + dz + 0.06, "limestone_carved")
        else:
            mg.box(ca, cb, u_c - 0.46, u_c + 0.46, zc + dz - 0.06, zc + dz + 0.06, "limestone_carved")


def build_exterior_headhouse(mats, col, root):
    mg = MeshGroup("Armory_Exterior_Headhouse", mats)

    # --- 1. SOUTH FRONTAGE WALL (Y = Y0 .. Y0 + T_WALL) ---
    south_openings = [
        (CX - 2.00, CX + 2.00, 0.00, 3.85),
        (CX - 1.85, CX + 1.85, 5.15, 8.05),
    ]
    for i, (bx0, bx1) in enumerate(SOUTH_BAYS):
        if i == 4:
            continue
        wx0, wx1 = bx0 + 0.28, bx1 - 0.28
        south_openings.append((wx0, wx1, 1.90, 4.35))
        south_openings.append((wx0, wx1, 5.75, 8.05))

    # Main brick shell strictly ABOVE limestone plinth (Z_PLINTH_HH .. Z_HH_PARAPET - 0.14)
    add_punched_wall_y(mg, X0, X1, Y0, Y0 + T_WALL, Z_PLINTH_HH, Z_HH_PARAPET - 0.14, south_openings, "brick")
    # Limestone plinth base strictly Z = 0.00 .. Z_PLINTH_HH (cleanly punched at entry)
    add_punched_wall_y(mg, X0, X1, Y0 - 0.07, Y0 + T_WALL, 0.00, Z_PLINTH_HH - EPS,
                       [(CX - 2.00, CX + 2.00, 0.00, Z_PLINTH_HH)], "limestone")
    # Watertable cap molding proud of plinth (strictly between outer corners and portal, no overlap!)
    mg.box(X0 + CORNER_PIER_W + EPS, CX - 2.66, Y0 - 0.115, Y0 - 0.072, Z_PLINTH_HH - 0.10, Z_PLINTH_HH + 0.03, "limestone")
    mg.box(CX + 2.66, X1 - CORNER_PIER_W - EPS, Y0 - 0.115, Y0 - 0.072, Z_PLINTH_HH - 0.10, Z_PLINTH_HH + 0.03, "limestone")

    # Recessed barred basement half-windows in limestone plinth under each flanking bay
    for i, (bx0, bx1) in enumerate(SOUTH_BAYS):
        if i == 4:
            continue
        bc = 0.5 * (bx0 + bx1)
        for dx in (-1.05, 0.0, 1.05):
            mg.box(bc + dx - 0.36, bc + dx + 0.36, Y0 - 0.095, Y0 - 0.072, 0.28, 1.05, "dark_bronze")
            mg.box(bc + dx - 0.30, bc + dx + 0.30, Y0 - 0.102, Y0 - 0.097, 0.34, 0.99, "glass_dark")
            for bar in (-0.15, 0.0, 0.15):
                mg.box(bc + dx + bar - 0.014, bc + dx + bar + 0.014, Y0 - 0.112, Y0 - 0.104, 0.30, 1.03, "cream_sash")

    # Flanking 8 bays: windows + limestone diamond spandrel medallions
    for i, (bx0, bx1) in enumerate(SOUTH_BAYS):
        if i == 4:
            continue
        wx0, wx1 = bx0 + 0.28, bx1 - 0.28
        bc = 0.5 * (bx0 + bx1)
        add_window_unit_y(mg, wx0, wx1, Y0, +1, 1.90, 4.35, cols=3, rows=2, sub_cols=2,
                          sash_mat="cream_sash", glass_mat="glass", arched=False)
        add_window_unit_y(mg, wx0, wx1, Y0, +1, 5.75, 8.05, cols=3, rows=2, sub_cols=2,
                          sash_mat="cream_sash", glass_mat="glass", arched=True, z_spring=7.45)
        dia = [(bc, 4.65), (bc + 0.26, 4.95), (bc, 5.25), (bc - 0.26, 4.95)]
        mg.prism_xz(dia, Y0 - 0.055, Y0 - EPS, "limestone_carved")

    # Continuous Floor 2 sill band strictly between flanking pilasters (ZERO coplanar overlap!)
    for i, (bx0, bx1) in enumerate(SOUTH_BAYS):
        if i == 4:
            continue
        mg.box(bx0 + EPS, bx1 - EPS, Y0 - 0.09, Y0 - EPS, 5.63, 5.75, "limestone")

    # --- CENTRAL ENTRANCE PORTAL & 2ND-FLOOR BALCONY (Bay 4) ---
    mg.box(CX - 2.65, CX - 2.00 - EPS, Y0 - 0.24, Y0 - EPS, 0.00, 3.85 - EPS, "limestone")
    mg.box(CX + 2.00 + EPS, CX + 2.65, Y0 - 0.24, Y0 - EPS, 0.00, 3.85 - EPS, "limestone")
    p_arch = seg_arch_pts(CX, 2.00, 3.25, 3.85, segs=14)
    sp_l = [(CX - 2.00 + EPS, 3.85 - EPS)] + [p for p in p_arch if p[0] <= CX] + [(CX, 3.85 - EPS)]
    sp_r = [(CX, 3.85 - EPS)] + [p for p in p_arch if p[0] >= CX] + [(CX + 2.00 - EPS, 3.85 - EPS)]
    mg.prism_xz(sp_l, Y0 - 0.20, Y0 + T_WALL - EPS, "limestone")
    mg.prism_xz(sp_r, Y0 - 0.20, Y0 + T_WALL - EPS, "limestone")
    mg.box(CX - 2.74, CX + 2.74, Y0 - 0.30, Y0 - EPS, 3.85, 4.55 - EPS, "limestone_carved")
    mg.box(CX - 2.86, CX + 2.86, Y0 - 0.38, Y0 - EPS, 4.55, 4.82 - EPS, "limestone")
    # Carved portal keystone & brackets supporting the 2nd-floor balcony (proud of entablature!)
    mg.box(CX - 0.22, CX + 0.22, Y0 - 0.34, Y0 - 0.304, 3.74, 4.32, "limestone_carved")
    for bx in (CX - 2.25, CX - 0.90, CX + 0.90, CX + 2.25):
        mg.box(bx - 0.14, bx + 0.14, Y0 - 0.65, Y0 - 0.304, 4.45, 4.81, "limestone_carved")
    # 2nd-floor balcony deck & wrought-iron balustrade
    mg.box(CX - 2.55, CX + 2.55, Y0 - 0.92, Y0 - EPS, 4.82, 5.02, "limestone")
    mg.box(CX - 2.48, CX + 2.48, Y0 - 0.88, Y0 - 0.80, 5.03, 5.08, "black_iron")
    mg.box(CX - 2.48, CX + 2.48, Y0 - 0.88, Y0 - 0.80, 5.95, 6.02, "black_iron")
    for sx in (CX - 2.48, CX + 2.48):
        mg.box(sx - 0.04, sx + 0.04, Y0 - 0.79, Y0 - 0.02, 5.95, 6.02, "black_iron")
        mg.box(sx - 0.04, sx + 0.04, Y0 - 0.79, Y0 - 0.02, 5.03, 5.08, "black_iron")
        mg.box(sx - 0.045, sx + 0.045, Y0 - 0.89, Y0 - 0.79, 5.025, 6.08, "black_iron")
    for k in range(1, 20):
        px = CX - 2.35 + k * (4.70 / 20.0)
        mg.box(px - 0.015, px + 0.015, Y0 - 0.86, Y0 - 0.82, 5.085, 5.945, "black_iron")
    # Refined historic iron-framed wall sconces flanking main portal (EXT-5: toned-down warm amber!)
    for lx in (CX - 2.32, CX + 2.32):
        # Mounting backplate & wrought-iron cage
        mg.box(lx - 0.06, lx + 0.06, Y0 - 0.27, Y0 - 0.244, 2.38, 2.74, "black_iron")
        mg.box(lx - 0.09, lx + 0.09, Y0 - 0.40, Y0 - 0.275, 2.66, 2.72, "black_iron")
        mg.box(lx - 0.09, lx + 0.09, Y0 - 0.40, Y0 - 0.275, 2.36, 2.41, "black_iron")
        mg.box(lx - 0.065, lx + 0.065, Y0 - 0.375, Y0 - 0.295, 2.415, 2.655, "light_sconce")
        for sx_c in (-0.082, 0.082):
            mg.box(lx + sx_c - 0.01, lx + sx_c + 0.01, Y0 - 0.395, Y0 - 0.375, 2.415, 2.655, "black_iron")
    # 2nd-floor central arched French doors/window behind balcony
    add_window_unit_y(mg, CX - 1.85, CX + 1.85, Y0, +1, 5.15, 8.05, cols=3, rows=2, sub_cols=2,
                      sash_mat="cream_sash", glass_mat="glass", arched=True, z_spring=7.40, sill=False)

    # Recessed entry porch vestibule walls & glazed bronze double doors
    y_door = Y0 + 1.55
    mg.box(CX - 2.15, CX - 2.00, Y0 + T_WALL + EPS, y_door + 0.08, 0.04, 3.64, "limestone")
    mg.box(CX + 2.00, CX + 2.15, Y0 + T_WALL + EPS, y_door + 0.08, 0.04, 3.64, "limestone")
    mg.box(CX - 2.05, CX + 2.05, Y0 + T_WALL + EPS, y_door + 0.08, 3.65, 3.85, "plaster")
    mg.box(CX - 1.98, CX + 1.98, y_door - 0.06, y_door + 0.06, 2.45, 2.57, "dark_bronze")
    for dx in (-1.98, -1.10, -0.04, 0.04, 1.10, 1.98):
        mg.box(CX + dx - 0.038, CX + dx + 0.038, y_door - 0.055, y_door + 0.055, 0.04, 2.445, "dark_bronze")
        mg.box(CX + dx - 0.038, CX + dx + 0.038, y_door - 0.055, y_door + 0.055, 2.575, 3.64, "dark_bronze")
    mg.box(CX - 1.05, CX - 0.08, y_door - 0.03, y_door + 0.03, 0.04, 0.35, "dark_bronze")
    mg.box(CX + 0.08, CX + 1.05, y_door - 0.03, y_door + 0.03, 0.04, 0.35, "dark_bronze")
    mg.box(CX - 1.05, CX - 0.08, y_door - 0.045, y_door + 0.045, 1.02, 1.09, "brass")
    mg.box(CX + 0.08, CX + 1.05, y_door - 0.045, y_door + 0.045, 1.02, 1.09, "brass")
    mg.box(CX - 1.93, CX + 1.93, y_door - 0.004, y_door + 0.004, 0.36, 3.62, "glass")

    # --- SOUTH FRONTAGE PILASTERS, ENTABLATURE, FRIEZE PANELS (ZERO CORNER DOTS!), BOSSES, CARTOUCHES ---
    # Stringcourse, cornice, and parapet coping run STRICTLY between the 4 major piers -> ZERO corner slots!
    south_spans = [
        (X0 + CORNER_PIER_W + EPS, SOUTH_PIER_XS[3] - 0.5 * CENTER_PIER_W - EPS),
        (SOUTH_PIER_XS[3] + 0.5 * CENTER_PIER_W + EPS, SOUTH_PIER_XS[4] - 0.5 * CENTER_PIER_W - EPS),
        (SOUTH_PIER_XS[4] + 0.5 * CENTER_PIER_W + EPS, X1 - CORNER_PIER_W - EPS),
    ]
    for sa, sb in south_spans:
        mg.box(sa, sb, Y0 - 0.145, Y0 - 0.008, 8.45, 8.65, "limestone")
        mg.box(sa, sb, Y0 - 0.20, Y0 - 0.008, 9.55, 9.85, "limestone")
        mg.box(sa, sb, Y0 - 0.09, Y0 + T_WALL + 0.05, Z_HH_PARAPET - 0.14, Z_HH_PARAPET + 0.04, "limestone")

    # Recessed frieze panels bordered by strictly NON-OVERLAPPING limestone strips (EXT-5: zero black corner dots!)
    for bx0, bx1 in SOUTH_BAYS:
        px0, px1 = bx0 + 0.22, bx1 - 0.22
        mg.box(px0, px1, Y0 - 0.06, Y0 - EPS, 8.78, 8.85, "limestone")
        mg.box(px0, px1, Y0 - 0.06, Y0 - EPS, 9.35, 9.42, "limestone")
        mg.box(px0, px0 + 0.07, Y0 - 0.06, Y0 - EPS, 8.85 + EPS, 9.35 - EPS, "limestone")
        mg.box(px1 - 0.07, px1, Y0 - 0.06, Y0 - EPS, 8.85 + EPS, 9.35 - EPS, "limestone")

    # Intermediate brick pilasters + square limestone bosses + 2 center major cartouche piers
    for idx, px in enumerate(SOUTH_PIER_XS):
        is_major = idx in (3, 4)
        pw = CENTER_PIER_W if is_major else MID_PIER_W
        proj = 0.22 if is_major else 0.115
        if is_major:
            mg.box(px - 0.5 * pw, px + 0.5 * pw, Y0 - proj, Y0 - EPS, Z_PLINTH_HH, Z_HH_PIER_TOP - 0.18, "brick")
            mg.box(px - 0.5 * pw, px + 0.5 * pw, Y0 + EPS, Y0 + T_WALL - EPS, Z_HH_PARAPET - 0.14, Z_HH_PIER_TOP - 0.18, "brick")
            mg.box(px - 0.5 * pw - 0.03, px + 0.5 * pw + 0.03, Y0 - proj - 0.035, Y0 - 0.074, 0.00, Z_PLINTH_HH - EPS, "limestone")
            mg.box(px - 0.5 * pw - 0.07, px + 0.5 * pw + 0.07, Y0 - proj - 0.07, Y0 + T_WALL + 0.06,
                   Z_HH_PIER_TOP - 0.18, Z_HH_PIER_TOP + 0.06, "limestone")
            add_sculpted_cartouche(mg, px, 8.85, 10.45, Y0 - proj, -1.0, axis="Y")
        else:
            # Split intermediate pilaster strictly between watertable, stringcourse (8.45..8.65), and cornice (9.55..9.85)!
            mg.box(px - 0.5 * pw, px + 0.5 * pw, Y0 - proj, Y0 - EPS, Z_PLINTH_HH + 0.035, 8.445, "brick")
            mg.box(px - 0.5 * pw, px + 0.5 * pw, Y0 - proj, Y0 - EPS, 8.655, 9.545, "brick")
            mg.box(px - 0.5 * pw, px + 0.5 * pw, Y0 - proj, Y0 - EPS, 9.855, Z_HH_PARAPET - 0.145, "brick")
            mg.box(px - 0.5 * pw - 0.03, px + 0.5 * pw + 0.03, Y0 - proj - 0.035, Y0 - 0.12, 0.00, Z_PLINTH_HH - EPS, "limestone")
            mg.box(px - 0.28, px + 0.28, Y0 - proj - 0.055, Y0 - proj - EPS, 8.82, 9.38, "limestone_carved")

    # 4 Corner pavilion piers (SW, SE, NW-headhouse, NE-headhouse) strictly outside interior dividing wall!
    for cx_p, cy_p, sx, sy in (
        (X0, Y0, -1, -1), (X1, Y0, +1, -1),
        (X0, Y_HH, -1, +1), (X1, Y_HH, +1, +1),
    ):
        pxa = cx_p - (0.22 if sx < 0 else CORNER_PIER_W)
        pxb = cx_p + (0.22 if sx > 0 else CORNER_PIER_W)
        pya = cy_p - (0.22 if sy < 0 else 1.45)
        pyb = cy_p + (-EPS if sy > 0 else 1.45)
        mg.box(pxa, pxb, pya, pyb, Z_PLINTH_HH, Z_HH_PIER_TOP - 0.18, "brick")
        mg.box(pxa - 0.035, pxb + 0.035, pya - 0.035, pyb + (0.035 if sy < 0 else -EPS), 0.00, Z_PLINTH_HH - EPS, "limestone")
        mg.box(pxa - 0.07, pxb + 0.07, pya - 0.07, pyb + 0.07, Z_HH_PIER_TOP - 0.18, Z_HH_PIER_TOP + 0.06, "limestone")
        if sy < 0:
            add_sculpted_cartouche(mg, 0.5 * (pxa + pxb), 8.85, 10.45, pya, -1.0, axis="Y")
        pcy = 0.5 * (pya + pyb)
        if sx < 0:
            add_sculpted_cartouche(mg, pcy, 8.85, 10.45, pxa, -1.0, axis="X")
        else:
            add_sculpted_cartouche(mg, pcy, 8.85, 10.45, pxb, +1.0, axis="X")

    # --- 2. WEST & EAST 3-BAY HEADHOUSE RETURNS (Y = Y0 + 1.45 .. Y_HH - 1.45 between corner piers!) ---
    for x_face, in_dir in ((X0, +1), (X1, -1)):
        side_openings = []
        for by in SIDE_HH_BAY_Y:
            side_openings.append((by - 0.5 * SIDE_HH_BAY_W, by + 0.5 * SIDE_HH_BAY_W, 2.40, 3.95))
            side_openings.append((by - 0.5 * SIDE_HH_BAY_W, by + 0.5 * SIDE_HH_BAY_W, 5.75, 7.45))
        y_sa, y_sb = Y0 + 1.45 + EPS, Y_HH - 1.45 - EPS
        add_punched_wall_x(mg, y_sa, y_sb, x_face, x_face + in_dir * T_WALL, Z_PLINTH_HH, Z_HH_PARAPET - 0.14, side_openings, "brick")
        px0 = min(x_face - in_dir * 0.07, x_face + in_dir * T_WALL)
        px1 = max(x_face - in_dir * 0.07, x_face + in_dir * T_WALL)
        mg.box(px0, px1, y_sa, y_sb, 0.00, Z_PLINTH_HH - EPS, "limestone")
        # Horizontal stone trim strictly between corner piers -> ZERO black corner slots (EXT-5)!
        for z_a, z_b, proj_d in (
            (Z_PLINTH_HH - 0.10, Z_PLINTH_HH + 0.03, 0.115),
            (5.63, 5.75, 0.09),
            (8.45, 8.65, 0.14),
            (9.55, 9.85, 0.195),
            (Z_HH_PARAPET - 0.14, Z_HH_PARAPET + 0.04, 0.09),
        ):
            tx0 = min(x_face - in_dir * proj_d, x_face - in_dir * (0.072 if z_b < 2.0 else EPS))
            tx1 = max(x_face - in_dir * proj_d, x_face - in_dir * (0.072 if z_b < 2.0 else EPS))
            if z_a > 10.0:
                tx0 = min(x_face - in_dir * proj_d, x_face + in_dir * (T_WALL + 0.05))
                tx1 = max(x_face - in_dir * proj_d, x_face + in_dir * (T_WALL + 0.05))
            mg.box(tx0, tx1, y_sa, y_sb, z_a, z_b, "limestone")

        # 3 bays of full multi-pane windows (EXT-2!) + frieze panels + barred basement windows
        for bi, by in enumerate(SIDE_HH_BAY_Y):
            wy0, wy1 = by - 0.5 * SIDE_HH_BAY_W, by + 0.5 * SIDE_HH_BAY_W
            add_window_unit_x(mg, wy0, wy1, x_face, in_dir, 2.40, 3.95, cols=2, rows=3, sub_cols=3,
                              sash_mat="cream_sash", glass_mat="glass", arched=False)
            add_window_unit_x(mg, wy0, wy1, x_face, in_dir, 5.75, 7.45, cols=4, rows=2, sub_cols=1,
                              sash_mat="cream_sash", glass_mat="glass", arched=True, z_spring=6.92)
            # Non-overlapping frieze border panel
            fx0 = min(x_face - in_dir * 0.055, x_face - in_dir * EPS)
            fx1 = max(x_face - in_dir * 0.055, x_face - in_dir * EPS)
            mg.box(fx0, fx1, wy0, wy1, 8.78, 8.85, "limestone")
            mg.box(fx0, fx1, wy0, wy1, 9.35, 9.42, "limestone")
            mg.box(fx0, fx1, wy0, wy0 + 0.06, 8.85 + EPS, 9.35 - EPS, "limestone")
            mg.box(fx0, fx1, wy1 - 0.06, wy1, 8.85 + EPS, 9.35 - EPS, "limestone")
            # Basement barred windows proud of limestone plinth (no overlap!)
            bx0 = min(x_face - in_dir * 0.095, x_face - in_dir * 0.072)
            bx1 = max(x_face - in_dir * 0.095, x_face - in_dir * 0.072)
            gx0 = min(x_face - in_dir * 0.103, x_face - in_dir * 0.097)
            gx1 = max(x_face - in_dir * 0.103, x_face - in_dir * 0.097)
            if bi != 1:
                for dy in (-0.65, 0.65):
                    mg.box(bx0, bx1, by + dy - 0.42, by + dy + 0.42, 0.25, 1.15, "dark_bronze")
                    mg.box(gx0, gx1, by + dy - 0.36, by + dy + 0.36, 0.32, 1.08, "glass_dark")
                    for bar in (-0.18, 0.0, 0.18):
                        mg.box(min(x_face - in_dir * 0.112, x_face - in_dir * 0.105),
                               max(x_face - in_dir * 0.112, x_face - in_dir * 0.105),
                               by + dy + bar - 0.014, by + dy + bar + 0.014, 0.30, 1.10, "cream_sash")
            else:
                mg.box(bx0, bx1, by - 0.55, by + 0.55, 0.72, 1.15, "dark_bronze")

        # 2 intermediate side pilasters + limestone frieze bosses
        for py in (0.5 * (SIDE_HH_BAY_Y[0] + SIDE_HH_BAY_Y[1]), 0.5 * (SIDE_HH_BAY_Y[1] + SIDE_HH_BAY_Y[2])):
            pxa = min(x_face - in_dir * 0.115, x_face - in_dir * EPS)
            pxb = max(x_face - in_dir * 0.115, x_face - in_dir * EPS)
            mg.box(pxa, pxb, py - 0.42, py + 0.42, Z_PLINTH_HH, Z_HH_PARAPET - 0.145, "brick")
            mg.box(min(x_face - in_dir * 0.175, x_face - in_dir * 0.12),
                   max(x_face - in_dir * 0.175, x_face - in_dir * 0.12),
                   py - 0.26, py + 0.26, 8.82, 9.38, "limestone_carved")

    # --- 3. HEADHOUSE FLAT MEMBRANE ROOF, NORTH PARAPET CAP & ROOF ACCESS HATCH ---
    mg.box(X0 + T_WALL + EPS, X1 - T_WALL - EPS, Y0 + T_WALL + EPS, Y_HH - EPS, Z_L2_CEIL + 0.05, Z_HH_ROOF, "roof_membrane")
    mg.box(X0 + CORNER_PIER_W + EPS, X1 - CORNER_PIER_W - EPS, Y_HH, Y_HH + T_WALL, Z_HH_ROOF, 10.30 - EPS, "brick")
    mg.box(X0 + CORNER_PIER_W + EPS, CX - 15.85, Y_HH - 0.08, Y_HH + T_WALL + 0.06, 10.30, Z_HH_PARAPET + 0.04, "limestone")
    mg.box(CX + 15.85, X1 - CORNER_PIER_W - EPS, Y_HH - 0.08, Y_HH + T_WALL + 0.06, 10.30, Z_HH_PARAPET + 0.04, "limestone")
    # Roof hatch + 2 small vent curbs
    mg.box(CX + 5.5, CX + 7.2, Y0 + 5.8, Y0 + 7.4, Z_HH_ROOF + EPS, Z_HH_ROOF + 0.65, "monitor_metal")
    mg.box(CX - 9.0, CX - 8.1, Y0 + 6.5, Y0 + 7.4, Z_HH_ROOF + EPS, Z_HH_ROOF + 0.55, "monitor_metal")
    mg.box(CX - 17.5, CX - 16.7, Y0 + 6.2, Y0 + 7.0, Z_HH_ROOF + EPS, Z_HH_ROOF + 0.48, "monitor_metal")

    # --- 4. SOUTH MAIN ENTRANCE LIMESTONE THRESHOLD PAD ---
    mg.box(CX - 2.60, CX + 2.60, Y0 - 0.85, Y0 - EPS, 0.00, 0.04, "limestone")

    return mg.finalize(col, root)


# ---------------------------------------------------------------------------
# Exterior Part 2: Drill Hall Long Walls, Stepped Gables (EXT-3), Clay Roof & Monitor
# ---------------------------------------------------------------------------
def build_stepped_gable_wall(mg: MeshGroup, y_out, y_in, is_north: bool):
    ya, yb = min(y_out, y_in), max(y_out, y_in)
    out_dir = +1.0 if is_north else -1.0

    half_prof = [
        (0.0, Z_GABLE_PEAK),
        (2.45, Z_GABLE_PEAK),
        (2.45, Z_GABLE_PEAK - 0.72),
        (3.65, Z_GABLE_PEAK - 0.72),
        (3.65, Z_DH_RIDGE - 3.65 * ROOF_SLOPE + 0.78),
        (HALF_W - 2.60, Z_DH_EAVE + 2.60 * ROOF_SLOPE + 0.78),
        (HALF_W - 2.60, 7.65),
        (HALF_W - 1.45, 7.65),
        (HALF_W - 1.45, 7.20),
        (HALF_W, 7.20),
    ]
    full_top = [(CX - u, z) for u, z in reversed(half_prof[1:])] + [(CX + u, z) for u, z in half_prof]

    if is_north:
        win_hw, win_z0, win_zspring, win_zcrown = 10.00, 6.20, 9.00, 12.60
        door_hw, door_zspring, door_zcrown = 1.95, 2.85, 4.10
    else:
        win_hw, win_z0, win_zspring, win_zcrown = 9.80, 10.30, 10.85, 13.75

    if is_north:
        north_ground_openings = [
            (CX - door_hw, CX + door_hw, 0.00, door_zcrown),
            (CX + 2.95, CX + 4.05, 0.00, 2.30),
        ]
        add_punched_wall_y(mg, X0, X1, y_out + 0.07, y_in, 0.00, Z_PLINTH_DH - EPS, north_ground_openings, "limestone")
        # Watertable cap strictly outside plinth (zero overlap with door surrounds!)
        mg.box(X0 - 0.06, CX - door_hw - 0.29, y_out + 0.072, y_out + 0.115, Z_PLINTH_DH - 0.10, Z_PLINTH_DH + 0.02, "limestone")
        mg.box(CX + door_hw + 0.29, CX + 2.94, y_out + 0.072, y_out + 0.115, Z_PLINTH_DH - 0.10, Z_PLINTH_DH + 0.02, "limestone")
        mg.box(CX + 4.06, X1 + 0.06, y_out + 0.072, y_out + 0.115, Z_PLINTH_DH - 0.10, Z_PLINTH_DH + 0.02, "limestone")
        add_punched_wall_y(mg, X0, X1, ya, yb, Z_PLINTH_DH, win_z0 - EPS, north_ground_openings, "brick")
        # Arched ground service portal spandrel + proud molded limestone arch surround
        d_arch = seg_arch_pts(CX, door_hw, door_zspring, door_zcrown, segs=12)
        mg.prism_xz([(CX - door_hw + EPS, door_zcrown - EPS)] + [p for p in d_arch if p[0] <= CX] + [(CX, door_zcrown - EPS)], ya + EPS, yb - EPS, "brick")
        mg.prism_xz([(CX, door_zcrown - EPS)] + [p for p in d_arch if p[0] >= CX] + [(CX + door_hw - EPS, door_zcrown - EPS)], ya + EPS, yb - EPS, "brick")
        d_arch_out = seg_arch_pts(CX, door_hw + 0.28, door_zspring, door_zcrown + 0.30, segs=12)
        mg.prism_xz(d_arch + list(reversed(d_arch_out)), y_out + EPS, y_out + 0.10, "limestone")
        for sx in (CX - door_hw - 0.28, CX + door_hw):
            mg.box(sx, sx + 0.28, y_out + EPS, y_out + 0.10, 0.00, door_zspring - EPS, "limestone")
        y_oh = y_out - 0.24
        mg.box(CX - door_hw + 0.04, CX + door_hw - 0.04, y_oh - 0.04, y_oh + 0.04, 0.00, door_zspring + 0.85, "door_tan")
        for rz in (0.65, 1.30, 1.95, 2.60, 3.20):
            mg.box(CX - door_hw + 0.05, CX + door_hw - 0.05, y_oh + 0.042, y_oh + 0.068, rz - 0.02, rz + 0.02, "dark_bronze")
        mg.box(CX + 2.96, CX + 4.04, y_out - 0.18, y_out - 0.08, 0.00, 2.29, "dark_bronze")
        mg.box(CX + 2.90, CX + 4.10, y_out + EPS, y_out + 0.06, 2.30, 2.46, "limestone")

    arch_pts = seg_arch_pts(CX, win_hw, win_zspring, win_zcrown, segs=24)

    def clip_above(x_a, x_b, z_min):
        pts = [(x_a, z_min), (x_b, z_min)]
        top_seg = []
        for k in range(len(full_top) - 1):
            p0, p1 = full_top[k], full_top[k + 1]
            if p1[0] < x_a or p0[0] > x_b:
                continue
            xa_c = max(x_a, min(p0[0], p1[0]))
            xb_c = min(x_b, max(p0[0], p1[0]))
            if abs(p1[0] - p0[0]) < 1e-5:
                top_seg.extend([p0, p1])
            else:
                za_c = p0[1] + (p1[1] - p0[1]) * ((xa_c - p0[0]) / (p1[0] - p0[0]))
                zb_c = p0[1] + (p1[1] - p0[1]) * ((xb_c - p0[0]) / (p1[0] - p0[0]))
                top_seg.extend([(xa_c, za_c), (xb_c, zb_c)])
        clean = []
        for p in top_seg:
            if not clean or math.hypot(p[0] - clean[-1][0], p[1] - clean[-1][1]) > 0.02:
                clean.append((p[0], max(z_min + 0.05, p[1])))
        return pts + list(reversed(clean))

    if is_north:
        mg.prism_xz(clip_above(X0, CX - win_hw - EPS, win_z0), ya, yb, "brick")
        mg.prism_xz(clip_above(CX + win_hw + EPS, X1, win_z0), ya, yb, "brick")
    else:
        dx_meet = min(HALF_W, (Z_DH_RIDGE + 0.78 - win_z0) / ROOF_SLOPE)
        mg.prism_xz(clip_above(CX - dx_meet, CX - win_hw - EPS, win_z0), ya, yb, "brick")
        mg.prism_xz(clip_above(CX + win_hw + EPS, CX + dx_meet, win_z0), ya, yb, "brick")

    top_center = []
    for k in range(len(full_top) - 1):
        p0, p1 = full_top[k], full_top[k + 1]
        if p1[0] < CX - win_hw or p0[0] > CX + win_hw:
            continue
        xa_c = max(CX - win_hw, min(p0[0], p1[0]))
        xb_c = min(CX + win_hw, max(p0[0], p1[0]))
        if abs(p1[0] - p0[0]) < 1e-5:
            top_center.extend([p0, p1])
        else:
            za_c = p0[1] + (p1[1] - p0[1]) * ((xa_c - p0[0]) / (p1[0] - p0[0]))
            zb_c = p0[1] + (p1[1] - p0[1]) * ((xb_c - p0[0]) / (p1[0] - p0[0]))
            top_center.extend([(xa_c, za_c), (xb_c, zb_c)])
    clean_top = []
    for p in top_center:
        if not clean_top or math.hypot(p[0] - clean_top[-1][0], p[1] - clean_top[-1][1]) > 0.02:
            clean_top.append(p)
    mg.prism_xz(arch_pts + list(reversed(clean_top)), ya, yb, "brick")

    # --- LIMESTONE RAKING COPING + SIGNATURE PARALLEL INSET LIMESTONE STRINGCOURSE (EXT-3!) ---
    # Explicit per-segment quads & vertical risers eliminate all polygon folds at vertical step edges!
    coping_pts = full_top if is_north else [p for p in full_top if p[1] >= Z_HH_PARAPET - 0.15]

    def add_stepped_band(pts, dz_bot, dz_top, y_a, y_b, v_thick, on_high_side: bool, mat_key="limestone"):
        for k in range(len(pts) - 1):
            x0, z0 = pts[k]
            x1, z1 = pts[k + 1]
            if abs(x1 - x0) > 1e-4:
                # Horizontal or raking segment: clean 4-vertex quad prism extruded in Y
                xa_s = min(x0, x1) + EPS
                xb_s = max(x0, x1) - EPS
                za_s = z0 if x0 < x1 else z1
                zb_s = z1 if x0 < x1 else z0
                poly = [(xa_s, za_s + dz_bot), (xb_s, zb_s + dz_bot),
                        (xb_s, zb_s + dz_top), (xa_s, za_s + dz_top)]
                mg.prism_xz(poly, y_a, y_b, mat_key)
            else:
                # Vertical step riser at x = x0 between z_lo and z_hi
                z_lo, z_hi = min(z0, z1), max(z0, z1)
                dir_drop = +1.0 if z1 < z0 else -1.0  # +1 means lower brick is to +X, higher brick to -X
                if on_high_side:
                    # Inset stringcourse vertical connector sits flush on the higher-brick face
                    vx0 = min(x0, x0 - dir_drop * v_thick)
                    vx1 = max(x0, x0 - dir_drop * v_thick)
                    mg.box(vx0, vx1, y_a, y_b, z_lo + dz_bot, z_hi + dz_bot - EPS, mat_key)
                else:
                    # Main coping slim vertical fascia return on the step cheek
                    vx0 = min(x0, x0 + dir_drop * v_thick)
                    vx1 = max(x0, x0 + dir_drop * v_thick)
                    mg.box(vx0, vx1, y_a, y_b, z_lo + dz_top + EPS, z_hi + dz_top, mat_key)

    # 1) Main raking & stepped limestone coping strictly ABOVE brick top edge (dz = +0.005 .. +0.24)
    add_stepped_band(coping_pts, +0.005, +0.24, ya - 0.09, yb + 0.09, v_thick=0.065, on_high_side=False)
    # 2) Signature second parallel inset limestone stringcourse (~0.48 m below coping, proud 0.065 m on outer face!)
    band_ya = min(y_out + out_dir * 0.006, y_out + out_dir * 0.072)
    band_yb = max(y_out + out_dir * 0.006, y_out + out_dir * 0.072)
    add_stepped_band(coping_pts, -0.62, -0.44, band_ya, band_yb, v_thick=0.18, on_high_side=True)

    # --- HUGE SEGMENTAL-ARCHED MULTI-PANE WINDOW (PUNCHED & TRANSPARENT, ZERO COPLANARS!) ---
    sash_m = "dark_bronze" if is_north else "cream_sash"
    glass_m = "glass_dark" if is_north else "glass"
    y_wf = y_out - out_dir * 0.20
    y_wg = y_out - out_dir * 0.27

    # Proud limestone sill & arched surround (strictly outside brick face!)
    mg.box(CX - win_hw - 0.25, CX + win_hw + 0.25,
           min(y_out + out_dir * EPS, y_out + out_dir * 0.10), max(y_out + out_dir * EPS, y_out + out_dir * 0.10),
           win_z0 - 0.18, win_z0 + 0.01, "limestone")
    mg.box(CX - win_hw + EPS, CX + win_hw - EPS, ya + EPS, yb - EPS, win_z0, win_z0 + 0.03, "limestone")
    outer_arch = seg_arch_pts(CX, win_hw + 0.26, win_zspring, win_zcrown + 0.28, segs=24)
    mg.prism_xz(arch_pts + list(reversed(outer_arch)),
                min(y_out + out_dir * EPS, y_out + out_dir * 0.07),
                max(y_out + out_dir * EPS, y_out + out_dir * 0.07), "limestone")
    inner_arch = seg_arch_pts(CX, win_hw - 0.12, win_zspring, win_zcrown - 0.12, segs=24)
    mg.prism_xz(arch_pts + list(reversed(inner_arch)), y_wf - 0.055, y_wf + 0.055, sash_m)
    mg.box(CX - win_hw + EPS, CX + win_hw - EPS, y_wf - 0.055, y_wf + 0.055, win_z0 + 0.035, win_z0 + 0.13, sash_m)
    mg.box(CX - win_hw + EPS, CX - win_hw + 0.12, y_wf - 0.055, y_wf + 0.055, win_z0 + 0.135, win_zspring - EPS, sash_m)
    mg.box(CX + win_hw - 0.12, CX + win_hw - EPS, y_wf - 0.055, y_wf + 0.055, win_z0 + 0.135, win_zspring - EPS, sash_m)
    n_bays = 10
    rise = win_zcrown - win_zspring
    R = (win_hw * win_hw + rise * rise) / (2.0 * rise)
    zc_arch = win_zcrown - R
    for k in range(1, n_bays):
        mx = CX - win_hw + 2.0 * win_hw * (k / n_bays)
        dx = mx - CX
        z_top = zc_arch + math.sqrt(max(0.0, R * R - dx * dx)) - 0.125
        mt = 0.062 if k in (2, 5, 8) else 0.038
        mg.box(mx - mt, mx + mt, y_wf - 0.048, y_wf + 0.048, win_z0 + 0.135, z_top, sash_m)
    n_rows = 4 if is_north else 2
    if is_north:
        # Small-pane steel sash, per gsv_nw_northface.jpg: one heavy transom, fine muntins.
        def top_at(mx):
            return zc_arch + math.sqrt(max(0.0, R * R - (mx - CX) ** 2)) - 0.125
        mid_z = win_z0 + (win_zcrown - win_z0) * (2 / (n_rows + 0.25))
        hw_mid = win_hw - 0.125
        if mid_z > win_zspring:
            hw_mid = math.sqrt(R * R - (mid_z - zc_arch) ** 2) - 0.125
        mg.box(CX - hw_mid, CX + hw_mid, y_wg + 0.008, y_wg + 0.060, mid_z - 0.075, mid_z + 0.075, sash_m)
        for k in range(n_bays):
            for j in (1, 2):
                mx = CX - win_hw + 2.0 * win_hw * ((k + j / 3) / n_bays)
                mg.box(mx - 0.011, mx + 0.011, y_wg + 0.006, y_wg + 0.022, win_z0 + 0.135, top_at(mx), sash_m)
        mz = win_z0 + 0.52
        while mz < win_zcrown - 0.35:
            if abs(mz - mid_z) > 0.18:
                hw_r = win_hw - 0.125
                if mz > win_zspring:
                    hw_r = min(hw_r, math.sqrt(max(0.0, R * R - (mz - zc_arch) ** 2)) - 0.125)
                mg.box(CX - hw_r, CX + hw_r, y_wg + 0.006, y_wg + 0.018, mz - 0.009, mz + 0.009, sash_m)
            mz += 0.39
    for r in range(1, n_rows if not is_north else 1):
        mz = win_z0 + (win_zcrown - win_z0) * (r / (n_rows + 0.25))
        hw_r = (win_hw - 0.125) if mz <= win_zspring else max(0.2, math.sqrt(max(0.0, R * R - (mz - zc_arch) ** 2)) - 0.125)
        mg.box(CX - hw_r, CX + hw_r, y_wg + 0.008, y_wg + 0.038, mz - 0.036, mz + 0.036, sash_m)
    g_poly = [(CX - win_hw + 0.12, win_z0 + 0.13), (CX + win_hw - 0.12, win_z0 + 0.13)] + list(reversed(inner_arch))
    mg.prism_xz(g_poly, y_wg - 0.004, y_wg + 0.004, glass_m)


def build_exterior_drill_hall(mats, col, root):
    mg = MeshGroup("Armory_Exterior_DrillHall", mats)

    dh_bays = [(DH_Y_START + i * DH_BAY_W, DH_Y_START + (i + 1) * DH_BAY_W) for i in range(N_DH_BAYS)]

    # --- 1. WEST DRILL HALL LONG WALL (X = X0, facing N University St) ---
    b0c = 0.5 * (dh_bays[0][0] + dh_bays[0][1])
    b4c = 0.5 * (dh_bays[4][0] + dh_bays[4][1])
    west_openings = [
        (b0c - 2.30, b0c + 2.30, 3.45, 4.55),   # Bay 0 glazed transom
        (b0c - 1.05, b0c + 1.05, 0.85, 3.05),   # Bay 0 exit double door
        (b4c - 1.25, b4c + 1.25, 0.14, 2.35),   # Bay 4 recessed bricked-in full doorway (EXT-4!)
    ]
    add_punched_wall_x(mg, Y_HH + T_WALL, Y1 - T_WALL, X0, X0 + T_WALL, Z_PLINTH_DH, Z_DH_EAVE, west_openings, "brick")
    add_punched_wall_x(mg, Y_HH + T_WALL, Y1 - T_WALL, X0 - 0.08, X0 + T_WALL, 0.00, Z_PLINTH_DH - EPS,
                       [(b0c - 1.05, b0c + 1.05, 0.85, Z_PLINTH_DH),
                        (b4c - 1.25, b4c + 1.25, 0.14, Z_PLINTH_DH)], "limestone")
    # West watertable cap strictly cut at Bay 0 stoop & Bay 4 bricked-in doorway AND proud of plinth!
    for seg_y0, seg_y1 in (
        (Y_HH + T_WALL + EPS, b0c - 1.06),
        (b0c + 1.06, b4c - 1.26),
        (b4c + 1.26, Y1 - T_WALL - EPS),
    ):
        mg.box(X0 - 0.12, X0 - 0.082, seg_y0, seg_y1, Z_PLINTH_DH - 0.09, Z_PLINTH_DH + 0.03, "limestone")

    # Bay 0 glazed 6-pane ribbon window
    add_window_unit_x(mg, b0c - 2.30, b0c + 2.30, X0, +1, 3.45, 4.55, cols=6, rows=1,
                      sash_mat="dark_bronze", glass_mat="glass_dark", arched=False)
    # Bay 0 recessed double exit door + pulls + centered overhead light fixture + BOTH north & south steps (EXT-4!)
    mg.box(X0 + 0.14, X0 + 0.24, b0c - 1.03, b0c + 1.03, 0.85, 3.03, "dark_bronze")
    mg.box(X0 + 0.11, X0 + 0.138, b0c - 0.02, b0c + 0.02, 0.85, 3.03, "black_iron")
    # Vertical bronze/steel door pull handles
    for dy_h in (-0.12, +0.12):
        mg.box(X0 + 0.08, X0 + 0.135, b0c + dy_h - 0.018, b0c + dy_h + 0.018, 1.72, 2.02, "aluminum")
    # Centered exterior wall light fixture right above Bay 0 exit doors (gsv_west_mid_south.jpg!)
    mg.box(X0 - 0.09, X0 - EPS, b0c - 0.18, b0c + 0.18, 3.12, 3.30, "dark_bronze")
    mg.box(X0 - 0.105, X0 - 0.092, b0c - 0.14, b0c + 0.14, 3.15, 3.27, "light_sconce")
    # Concrete stoop platform + 5 steps descending NORTH AND 5 steps descending SOUTH (gsv_west_mid_south.jpg!)
    mg.box(X0 - 1.45, X0 - 0.082, b0c - 1.35, b0c + 1.35, 0.00, 0.85, "concrete")
    for st in range(5):
        sz1 = max(0.12, 0.85 - (st + 1) * 0.15)
        # North flight
        sy0 = b0c + 1.35 + st * 0.30
        mg.box(X0 - 1.45, X0 - 0.085, sy0, sy0 + 0.295, 0.00, sz1, "concrete")
        # South flight
        sy1 = b0c - 1.35 - st * 0.30
        mg.box(X0 - 1.45, X0 - 0.085, sy1 - 0.295, sy1, 0.00, sz1, "concrete")
    # Black tubular steel handrails on platform + BOTH stair flights
    mg.box(X0 - 1.40, X0 - 1.34, b0c - 1.30, b0c + 1.30, 1.75, 1.81, "black_iron")
    mg.box(X0 - 1.40, X0 - 1.34, b0c - 1.30, b0c + 1.30, 1.30, 1.35, "black_iron")
    for ry in (b0c - 1.28, b0c, b0c + 1.28):
        mg.box(X0 - 1.40, X0 - 1.34, ry - 0.025, ry + 0.025, 0.855, 1.745, "black_iron")
    for dir_s in (-1.0, +1.0):
        mg.beam((X0 - 1.37, b0c + dir_s * 1.30, 1.78), (X0 - 1.37, b0c + dir_s * 2.85, 0.95), 0.048, 0.048, "black_iron")
        mg.box(X0 - 1.40, X0 - 1.34, b0c + dir_s * 2.85 - 0.025, b0c + dir_s * 2.85 + 0.025, 0.00, 0.96, "black_iron")

    # Bay 4 (Bay 5 from south) FULL-HEIGHT ~2.2 m RECESSED BRICKED-IN DOORWAY (EXT-4, gsv_west_2026_yaw90.jpg!)
    mg.box(X0 + 0.14, X0 + T_WALL, b4c - 1.25, b4c + 1.25, 0.14, 2.35, "brick_infill")
    mg.box(X0 - 0.08, X0 + 0.135, b4c - 1.25, b4c + 1.25, 0.00, 0.14 - EPS, "limestone")
    # Recessed header soldier brick proud of infill
    mg.box(X0 - 0.025, X0 - EPS, b4c - 1.34, b4c + 1.34, 2.35 + EPS, 2.58, "brick")

    # Bays 1..8 on West wall: recessed bricked-in ribbon openings (EXT-4: ZERO top-corner notches!)
    for i in range(1, N_DH_BAYS):
        byc = 0.5 * (dh_bays[i][0] + dh_bays[i][1])
        mg.box(X0 - 0.11, X0 - EPS, byc - 2.38, byc + 2.38, 3.33, 3.455, "limestone")
        # Infill recessed brick slightly proud of wall plane; frame jambs stop STRICTLY at Z=4.54 -> ZERO corner notches!
        mg.box(X0 - 0.032, X0 - EPS, byc - 2.295, byc + 2.295, 3.46, 4.535, "brick_infill")
        mg.box(X0 - 0.068, X0 - EPS, byc - 2.42, byc - 2.30, 3.46, 4.538, "brick")
        mg.box(X0 - 0.068, X0 - EPS, byc + 2.30, byc + 2.42, 3.46, 4.538, "brick")
        mg.box(X0 - 0.068, X0 - EPS, byc - 2.42, byc + 2.42, 4.542, 4.66, "brick")
        if i in (1, 2, 3):
            # Clean ROTC commemorative banners strictly proud of brick_infill
            mg.box(X0 - 0.052, X0 - 0.036, byc - 2.22, byc + 2.22, 3.50, 4.50, "banner_black")
            mg.box(X0 - 0.058, X0 - 0.054, byc - 2.18, byc + 2.18, 3.53, 3.58, "purdue_gold")
            mg.box(X0 - 0.058, X0 - 0.054, byc - 2.18, byc + 2.18, 4.42, 4.47, "purdue_gold")
            mg.box(X0 - 0.058, X0 - 0.054, byc - 1.85, byc - 1.05, 3.68, 4.32, "navy_blue")
            mg.box(X0 - 0.062, X0 - 0.059, byc - 1.62, byc - 1.28, 3.82, 4.18, "purdue_gold")

    # --- 2. EAST DRILL HALL LONG WALL (X = X1, EXT-1: watertable CUT cleanly at Bay 5 & Bay 6 doors!) ---
    east_openings = []
    for i in range(N_DH_BAYS):
        byc = 0.5 * (dh_bays[i][0] + dh_bays[i][1])
        east_openings.append((byc - 2.35, byc + 2.35, 3.45, 4.55))
    b4c_e = 0.5 * (dh_bays[4][0] + dh_bays[4][1])
    b5c_e = 0.5 * (dh_bays[5][0] + dh_bays[5][1])
    east_openings.append((b4c_e - 1.35, b4c_e + 1.35, 0.00, 2.45))
    east_openings.append((b5c_e - 0.65, b5c_e + 0.65, 0.00, 2.25))

    add_punched_wall_x(mg, Y_HH + T_WALL, Y1 - T_WALL, X1, X1 - T_WALL, Z_PLINTH_DH, Z_DH_EAVE, east_openings, "brick")
    add_punched_wall_x(mg, Y_HH + T_WALL, Y1 - T_WALL, X1 + 0.08, X1 - T_WALL, 0.00, Z_PLINTH_DH - EPS,
                       [(b4c_e - 1.35, b4c_e + 1.35, 0.00, Z_PLINTH_DH),
                        (b5c_e - 0.65, b5c_e + 0.65, 0.00, Z_PLINTH_DH)], "limestone")
    # EXT-1 FIX: East watertable cap split cleanly into 3 segments around BOTH Bay 5 & Bay 6 doors!!
    for seg_y0, seg_y1 in (
        (Y_HH + T_WALL + EPS, b4c_e - 1.36),
        (b4c_e + 1.36, b5c_e - 0.66),
        (b5c_e + 0.66, Y1 - T_WALL - EPS),
    ):
        mg.box(X1 + 0.082, X1 + 0.12, seg_y0, seg_y1, Z_PLINTH_DH - 0.09, Z_PLINTH_DH + 0.03, "limestone")

    for i in range(N_DH_BAYS):
        byc = 0.5 * (dh_bays[i][0] + dh_bays[i][1])
        add_window_unit_x(mg, byc - 2.35, byc + 2.35, X1, -1, 3.45, 4.55, cols=6, rows=1,
                          sash_mat="dark_bronze", glass_mat="glass_dark", arched=False)
    # East double exit doors (Bay 5) & utility door (Bay 6) with clean recessed reveals & lintels
    mg.box(X1 - 0.24, X1 - 0.14, b4c_e - 1.32, b4c_e + 1.32, 0.00, 2.43, "dark_bronze")
    mg.box(X1 - 0.136, X1 - 0.126, b4c_e - 1.15, b4c_e - 0.10, 1.15, 2.25, "glass_dark")
    mg.box(X1 - 0.136, X1 - 0.126, b4c_e + 0.10, b4c_e + 1.15, 1.15, 2.25, "glass_dark")
    mg.box(X1 - 0.135, X1 - 0.10, b4c_e - 0.02, b4c_e + 0.02, 0.00, 2.43, "black_iron")
    mg.box(X1 + EPS, X1 + 0.10, b4c_e - 1.45, b4c_e + 1.45, 2.45, 2.61, "limestone")
    mg.box(X1 - 0.22, X1 - 0.14, b5c_e - 0.62, b5c_e + 0.62, 0.00, 2.23, "concrete")
    mg.box(X1 - 0.135, X1 - 0.11, b5c_e + 0.42, b5c_e + 0.48, 0.98, 1.12, "dark_bronze")
    mg.box(X1 + EPS, X1 + 0.10, b5c_e - 0.72, b5c_e + 0.72, 2.25, 2.40, "limestone")

    # --- 3. EXTERIOR PILASTERS, LIMESTONE CAPITALS, GUTTERS, DOWNSPOUTS & SNOW GUARDS ---
    for x_face, out_s in ((X0, -1.0), (X1, +1.0)):
        gx0 = min(x_face + out_s * 0.30, x_face + out_s * EPS)
        gx1 = max(x_face + out_s * 0.30, x_face + out_s * EPS)
        mg.box(gx0, gx1, Y_HH + 0.48, Y1 - 0.52, Z_DH_EAVE - 0.14, Z_DH_EAVE + 0.12, "dark_bronze")
        sg_x = x_face - out_s * 0.35
        mg.box(sg_x - 0.03, sg_x + 0.03, Y_HH + 0.55, Y1 - 0.55, Z_DH_EAVE + 0.28, Z_DH_EAVE + 0.36, "black_iron")
        for i in range(N_DH_BAYS + 1):
            py = DH_Y_START + i * DH_BAY_W
            # Brick pilaster STRICTLY between plinth top and limestone capital bottom (ZERO overlap!)
            pxa = min(x_face + out_s * 0.24, x_face + out_s * EPS)
            pxb = max(x_face + out_s * 0.24, x_face + out_s * EPS)
            mg.box(pxa, pxb, py - 0.48, py + 0.48, Z_PLINTH_DH + 0.035, Z_DH_EAVE - 0.445, "brick")
            # Stepped limestone plinth base under pilaster strictly proud of wall plinth!
            mg.box(min(x_face + out_s * 0.30, x_face + out_s * 0.125),
                   max(x_face + out_s * 0.30, x_face + out_s * 0.125),
                   py - 0.54, py + 0.54, 0.00, Z_PLINTH_DH + 0.03, "limestone")
            # Chamfered limestone pilaster capital strictly above brick pilaster & below gutter!
            mg.box(min(x_face + out_s * 0.29, x_face + out_s * EPS),
                   max(x_face + out_s * 0.29, x_face + out_s * EPS),
                   py - 0.52, py + 0.52, Z_DH_EAVE - 0.44, Z_DH_EAVE - 0.145, "limestone")
            if 1 <= i <= N_DH_BAYS - 1 and i in (1, 2, 4, 5, 7, 8):
                ds_y = py + 0.62
                ds_x = x_face + out_s * 0.19
                mg.box(ds_x - 0.055, ds_x + 0.055, ds_y - 0.055, ds_y + 0.055, 0.96, Z_DH_EAVE - 0.145, "dark_bronze")
                mg.box(ds_x - 0.072, ds_x + 0.072, ds_y - 0.072, ds_y + 0.072, 0.00, 0.955, "steel_truss")

    # --- 4. NORTH & SOUTH STEPPED BRICK GABLES ---
    build_stepped_gable_wall(mg, Y1, Y1 - T_WALL, is_north=True)
    build_stepped_gable_wall(mg, Y_HH, Y_HH + T_WALL, is_north=False)

    # --- 5. TERRACOTTA CLAY-TILE GABLE ROOF (CUT OPEN UNDER CLERESTORY MONITOR!) ---
    roof_t = 0.22

    def add_roof_slope_panel(xa, xb, ya, yb):
        if xb <= xa or yb <= ya:
            return
        za, zb = roof_z_at(xa), roof_z_at(xb)
        mg.quad((xa, ya, za), (xb, ya, zb), (xb, yb, zb), (xa, yb, za), "clay_tile")
        mg.quad((xa, ya, za - roof_t), (xa, yb, za - roof_t), (xb, yb, zb - roof_t), (xb, ya, zb - roof_t), "roof_deck_int")
        mg.quad((xa, ya, za - roof_t), (xb, ya, zb - roof_t), (xb, ya, zb), (xa, ya, za), "brick")
        mg.quad((xa, yb, za), (xb, yb, zb), (xb, yb, zb - roof_t), (xa, yb, za - roof_t), "brick")

    x_eave_w, x_eave_e = X0 - 0.26, X1 + 0.26
    x_mon_w, x_mon_e = CX - MON_HALF_W, CX + MON_HALF_W
    add_roof_slope_panel(x_eave_w, x_mon_w, Y_HH + T_WALL + EPS, Y1 - T_WALL - EPS)
    add_roof_slope_panel(x_mon_e, x_eave_e, Y_HH + T_WALL + EPS, Y1 - T_WALL - EPS)
    add_roof_slope_panel(x_mon_w, CX, Y_HH + T_WALL + EPS, MON_Y0 - EPS)
    add_roof_slope_panel(CX, x_mon_e, Y_HH + T_WALL + EPS, MON_Y0 - EPS)
    add_roof_slope_panel(x_mon_w, CX, MON_Y1 + EPS, Y1 - T_WALL - EPS)
    add_roof_slope_panel(CX, x_mon_e, MON_Y1 + EPS, Y1 - T_WALL - EPS)

    # --- 6. RAISED SILVER CLERESTORY MONITOR (EXT-5: bright silver-grey ribbed/louvered exterior!) ---
    for mx, out_s in ((x_mon_w, -1.0), (x_mon_e, +1.0)):
        mg.box(mx - 0.13, mx + 0.13, MON_Y0, MON_Y1, Z_MON_BASE - 0.25, Z_MON_BASE + 0.45, "monitor_metal")
        mg.box(mx - 0.15, mx + 0.15, MON_Y0, MON_Y1, Z_MON_EAVE - 0.28, Z_MON_EAVE + 0.06, "monitor_metal")
        n_m = 29
        for k in range(n_m + 1):
            my = MON_Y0 + (MON_Y1 - MON_Y0) * (k / n_m)
            mg.box(mx - 0.08, mx + 0.08, my - 0.05, my + 0.05, Z_MON_BASE + 0.455, Z_MON_EAVE - 0.285, "monitor_metal")
        # Fine horizontal light-silver louver fins on exterior face (reads light silver-grey per gsv_east_mid.jpg!)
        lx0 = min(mx + out_s * 0.085, mx + out_s * 0.145)
        lx1 = max(mx + out_s * 0.085, mx + out_s * 0.145)
        for rz in range(5):
            lz = Z_MON_BASE + 0.62 + rz * 0.34
            mg.box(lx0, lx1, MON_Y0 + 0.10, MON_Y1 - 0.10, lz - 0.025, lz + 0.025, "monitor_metal")
        # Translucent bright frosted silver clerestory cladding strictly recessed in Z from mullions -> ZERO coplanars!
        mg.box(mx - 0.008, mx + 0.008, MON_Y0 + 0.08, MON_Y1 - 0.08, Z_MON_BASE + 0.464, Z_MON_EAVE - 0.294, "monitor_louver_glass")

    mon_end_poly = [
        (x_mon_w, Z_MON_BASE), (x_mon_e, Z_MON_BASE),
        (x_mon_e, Z_MON_EAVE), (CX, Z_MON_RIDGE), (x_mon_w, Z_MON_EAVE),
    ]
    mg.prism_xz(mon_end_poly, MON_Y0 - 0.16, MON_Y0 - EPS, "monitor_metal")
    mg.prism_xz(mon_end_poly, MON_Y1 + EPS, MON_Y1 + 0.16, "monitor_metal")

    def add_mon_roof(xa, xb, za, zb):
        mg.quad((xa, MON_Y0 - 0.30, za), (xb, MON_Y0 - 0.30, zb),
                (xb, MON_Y1 + 0.30, zb), (xa, MON_Y1 + 0.30, za), "monitor_metal")
        mg.quad((xa, MON_Y0 - 0.30, za - 0.18), (xa, MON_Y1 + 0.30, za - 0.18),
                (xb, MON_Y1 + 0.30, zb - 0.18), (xb, MON_Y0 - 0.30, zb - 0.18), "roof_deck_int")
    add_mon_roof(x_mon_w - 0.35, CX, Z_MON_EAVE - 0.07, Z_MON_RIDGE)
    add_mon_roof(CX, x_mon_e + 0.35, Z_MON_RIDGE, Z_MON_EAVE - 0.07)

    # 5 Metal Ridge Ventilator Hoods along monitor peak
    for k in range(5):
        vy = MON_Y0 + 6.5 + k * 11.2
        mg.box(CX - 0.42, CX + 0.42, vy - 2.20, vy + 2.20, Z_MON_RIDGE + EPS, Z_MON_RIDGE + 0.46, "monitor_metal")
        mg.box(CX - 0.54, CX + 0.54, vy - 2.32, vy + 2.32, Z_MON_RIDGE + 0.465, Z_MON_RIDGE + 0.58, "dark_bronze")

    return mg.finalize(col, root)


# ---------------------------------------------------------------------------
# Interior Part 1: Iconic Vaulted Drill Hall (Zero Coplanars, Readable Text, Draped Flags)
# ---------------------------------------------------------------------------
def build_interior_drill_hall(mats, col, root):
    mg = MeshGroup("Armory_Interior_DrillHall", mats)

    x_in_w = X0 + T_WALL
    x_in_e = X1 - T_WALL
    y_in_s = Y_HH + T_WALL
    y_in_n = Y1 - T_WALL

    # --- 1. DRILL FLOOR SLAB (Z = 0.00..0.04 m) ---
    mg.box(x_in_w + EPS, x_in_e - EPS, y_in_s + EPS, y_in_n - EPS, 0.00, Z_DH_FLOOR, "drill_floor")
    # Perimeter dark rubber baseboard strictly BETWEEN piers -> ZERO concrete/bronze overlap!
    pier_ys = [DH_Y_START + i * DH_BAY_W for i in range(N_DH_BAYS + 1)]
    for i in range(N_DH_BAYS):
        by0_bb, by1_bb = pier_ys[i] + 0.51, pier_ys[i + 1] - 0.51
        mg.box(x_in_w + 0.008, x_in_w + 0.044, by0_bb, by1_bb, Z_DH_FLOOR + 0.008, 0.16, "dark_bronze")
        mg.box(x_in_e - 0.044, x_in_e - 0.008, by0_bb, by1_bb, Z_DH_FLOOR + 0.008, 0.16, "dark_bronze")
    mg.box(x_in_w + 0.048, CX - 1.98, y_in_n - 0.044, y_in_n - 0.008, Z_DH_FLOOR + 0.008, 0.16, "dark_bronze")
    mg.box(CX + 4.08, x_in_e - 0.048, y_in_n - 0.044, y_in_n - 0.008, Z_DH_FLOOR + 0.008, 0.16, "dark_bronze")

    # Ceremonial drill deck perimeter border lines (strictly non-overlapping segments -> ZERO gold coplanars!)
    cy_dh = 0.5 * (y_in_s + y_in_n) + 2.0
    bw, bl = 18.0, 28.0
    t_line = 0.14
    mg.box(CX - bw, CX + bw, cy_dh - bl, cy_dh - bl + t_line, Z_DH_FLOOR + EPS, Z_DH_FLOOR + 0.009, "banner_gold")
    mg.box(CX - bw, CX + bw, cy_dh + bl - t_line, cy_dh + bl, Z_DH_FLOOR + EPS, Z_DH_FLOOR + 0.009, "banner_gold")
    mg.box(CX - bw, CX - bw + t_line, cy_dh - bl + t_line + EPS, cy_dh + bl - t_line - EPS, Z_DH_FLOOR + EPS, Z_DH_FLOOR + 0.009, "banner_gold")
    mg.box(CX + bw - t_line, CX + bw, cy_dh - bl + t_line + EPS, cy_dh + bl - t_line - EPS, Z_DH_FLOOR + EPS, Z_DH_FLOOR + 0.009, "banner_gold")
    # Center line split cleanly around center medallion
    mg.box(CX - bw + t_line + EPS, CX - 3.65, cy_dh - 0.07, cy_dh + 0.07, Z_DH_FLOOR + EPS, Z_DH_FLOOR + 0.009, "banner_gold")
    mg.box(CX + 3.65, CX + bw - t_line - EPS, cy_dh - 0.07, cy_dh + 0.07, Z_DH_FLOOR + EPS, Z_DH_FLOOR + 0.009, "banner_gold")

    # Center circular Purdue ROTC floor seal (stepped Z heights -> zero coplanar!)
    mg.cyl(CX, cy_dh, Z_DH_FLOOR + EPS, Z_DH_FLOOR + 0.008, 3.60, 40, "banner_black")
    mg.cyl(CX, cy_dh, Z_DH_FLOOR + 0.009, Z_DH_FLOOR + 0.013, 3.25, 40, "banner_gold")
    mg.cyl(CX, cy_dh, Z_DH_FLOOR + 0.014, Z_DH_FLOOR + 0.018, 2.75, 40, "banner_black")
    # Non-overlapping 'P' monogram
    z_p0, z_p1 = Z_DH_FLOOR + 0.019, Z_DH_FLOOR + 0.024
    mg.box(CX - 0.90, CX - 0.35, cy_dh - 1.35, cy_dh + 1.35, z_p0, z_p1, "purdue_gold")
    mg.box(CX - 0.345, CX + 0.95, cy_dh + 0.80, cy_dh + 1.35, z_p0, z_p1, "purdue_gold")
    mg.box(CX - 0.345, CX + 0.95, cy_dh - 0.15, cy_dh + 0.35, z_p0, z_p1, "purdue_gold")
    mg.box(CX + 0.45, CX + 0.95, cy_dh + 0.355, cy_dh + 0.795, z_p0, z_p1, "purdue_gold")

    # --- 2. SOUTH DRILL HALL DIVIDING WALL (Y = Y_HH .. Y_HH + T_WALL, Z = 0..Z_HH_ROOF=9.55) ---
    div_openings = [
        (CX - 2.20, CX + 2.20, 0.00, 3.65),
        (X0 + 3.40, X0 + 5.10, 0.00, 2.35),
        (X1 - 5.10, X1 - 3.40, 0.00, 2.35),
        (CX - 2.60, CX + 2.60, 5.00, 7.70),
        (CX - 11.40, CX - 6.80, 5.90, 7.55),
        (CX + 6.80, CX + 11.40, 5.90, 7.55),
    ]
    add_punched_wall_y(mg, X0 + T_WALL + EPS, X1 - T_WALL - EPS, Y_HH, Y_HH + T_WALL, 0.00, Z_HH_ROOF - EPS, div_openings, "brick_int")

    # Finished dark-bronze double panic exit doors in East & West stairwell portals
    for sx0, sx1 in ((X0 + 3.40, X0 + 5.10), (X1 - 5.10, X1 - 3.40)):
        sxc = 0.5 * (sx0 + sx1)
        mg.box(sx0 + EPS, sx1 - EPS, Y_HH + 0.18, Y_HH + 0.32, Z_DH_FLOOR + EPS, 2.32, "dark_bronze")
        mg.box(sxc - 0.022, sxc + 0.022, Y_HH + 0.325, Y_HH + 0.35, Z_DH_FLOOR + EPS, 2.32, "black_iron")
        mg.box(sx0 + 0.12, sxc - 0.08, Y_HH + 0.325, Y_HH + 0.38, 1.00, 1.08, "brass")
        mg.box(sxc + 0.08, sx1 - 0.12, Y_HH + 0.325, Y_HH + 0.38, 1.00, 1.08, "brass")

    # Level 1 central lobby-to-drill-hall transition stairs (Z=1.00 -> Z_DH_FLOOR)
    for st in range(6):
        sy0 = y_in_s + EPS + st * 0.34
        sz1 = Z_L1_FLOOR - st * ((Z_L1_FLOOR - Z_DH_FLOOR) / 6.0)
        mg.box(CX - 2.50, CX + 2.50, sy0, sy0 + 0.335, Z_DH_FLOOR + EPS, sz1, "terrazzo")
    for sx in (CX - 2.45, CX + 2.45):
        mg.beam((sx, y_in_s + 0.08, 1.92), (sx, y_in_s + 2.02, 0.94), 0.052, 0.052, "brass")
        mg.box(sx - 0.028, sx + 0.028, y_in_s + 0.05, y_in_s + 0.11, 1.005, 1.89, "black_iron")
        mg.box(sx - 0.028, sx + 0.028, y_in_s + 1.99, y_in_s + 2.05, Z_DH_FLOOR + EPS, 0.91, "black_iron")
    # Framed oak glazed double doors at Lobby -> Drill Hall portal (non-overlapping members!)
    mg.box(CX - 2.195, CX + 2.195, Y_HH + 0.15, Y_HH + 0.35, 3.20, 3.30, "oak")
    for dx in (-2.15, -1.25, 1.25, 2.15):
        mg.box(CX + dx - 0.045, CX + dx + 0.045, Y_HH + 0.15, Y_HH + 0.35, 1.005, 3.195, "oak")
        mg.box(CX + dx - 0.045, CX + dx + 0.045, Y_HH + 0.15, Y_HH + 0.35, 3.305, 3.645, "oak")
    mg.box(CX - 2.10, CX - 1.30, Y_HH + 0.245, Y_HH + 0.255, 1.05, 3.19, "glass")
    mg.box(CX + 1.30, CX + 2.10, Y_HH + 0.245, Y_HH + 0.255, 1.05, 3.19, "glass")
    mg.box(CX - 2.10, CX + 2.10, Y_HH + 0.245, Y_HH + 0.255, 3.31, 3.63, "glass")

    # Level 2 glazed balcony access doors & flanking observation windows
    mg.box(CX - 2.595, CX + 2.595, Y_HH + 0.15, Y_HH + 0.35, 7.20, 7.30, "oak")
    for dx in (-2.55, -1.40, 1.40, 2.55):
        mg.box(CX + dx - 0.045, CX + dx + 0.045, Y_HH + 0.15, Y_HH + 0.35, 5.01, 7.195, "oak")
        mg.box(CX + dx - 0.045, CX + dx + 0.045, Y_HH + 0.15, Y_HH + 0.35, 7.305, 7.695, "oak")
    mg.box(CX - 2.50, CX + 2.50, Y_HH + 0.245, Y_HH + 0.255, 5.05, 7.19, "glass")
    mg.box(CX - 2.50, CX + 2.50, Y_HH + 0.245, Y_HH + 0.255, 7.31, 7.68, "glass")
    for wx0, wx1 in ((CX - 11.40, CX - 6.80), (CX + 6.80, CX + 11.40)):
        add_window_unit_y(mg, wx0, wx1, Y_HH + T_WALL, -1, 5.90, 7.55, cols=3, rows=1, sub_cols=1,
                          sash_mat="oak", glass_mat="glass", arched=False, sill=False, head_trim=False)

    # --- 3. SOUTH MEZZANINE / VIEWING BALCONY (Z = 5.00 m) ---
    balc_y0 = y_in_s + EPS
    balc_y1 = y_in_s + 3.55
    balc_x0 = CX - 16.50
    balc_x1 = CX + 16.50
    mg.box(balc_x0, balc_x1, balc_y0, balc_y1 - 0.145, Z_L2_FLOOR - 0.32, Z_L2_FLOOR, "concrete")
    mg.box(balc_x0 - 0.08, balc_x1 + 0.08, balc_y1 - 0.14, balc_y1 + 0.04, Z_L2_FLOOR - 0.42, Z_L2_FLOOR + 0.03, "steel_truss")
    for k in range(7):
        bx = balc_x0 + 0.45 + k * ((balc_x1 - balc_x0 - 0.90) / 6.0)
        mg.beam((bx, balc_y0 + 0.05, Z_L2_FLOOR - 1.85), (bx, balc_y1 - 0.16, Z_L2_FLOOR - 0.36), 0.18, 0.22, "steel_truss")
        mg.beam((bx, balc_y0 + 0.05, Z_L2_FLOOR - 0.36), (bx, balc_y1 - 0.15, Z_L2_FLOOR - 0.36), 0.16, 0.16, "steel_truss", trim_ends=0.05)
    # Dark iron balustrade + oak handrail (strictly non-overlapping!)
    mg.box(balc_x0, balc_x1, balc_y1 - 0.08, balc_y1, Z_L2_FLOOR + 1.03, Z_L2_FLOOR + 1.11, "oak")
    mg.box(balc_x0 + 0.085, balc_x1 - 0.085, balc_y1 - 0.055, balc_y1 - 0.015, Z_L2_FLOOR + 0.08, Z_L2_FLOOR + 0.13, "black_iron")
    mg.box(balc_x0, balc_x0 + 0.08, balc_y0, balc_y1 - 0.085, Z_L2_FLOOR + 1.03, Z_L2_FLOOR + 1.11, "oak")
    mg.box(balc_x1 - 0.08, balc_x1, balc_y0, balc_y1 - 0.085, Z_L2_FLOOR + 1.03, Z_L2_FLOOR + 1.11, "oak")
    n_bal = 88
    for k in range(n_bal + 1):
        px = balc_x0 + 0.04 + (balc_x1 - balc_x0 - 0.08) * (k / n_bal)
        pt = 0.030 if k % 11 == 0 else 0.013
        mg.box(px - pt, px + pt, balc_y1 - 0.05, balc_y1 - 0.02, Z_L2_FLOOR + 0.135, Z_L2_FLOOR + 1.025, "black_iron")
    for sx in (balc_x0 + 0.04, balc_x1 - 0.04):
        for k in range(10):
            py = balc_y0 + 0.12 + (balc_y1 - balc_y0 - 0.28) * (k / 9.0)
            mg.box(sx - 0.014, sx + 0.014, py - 0.014, py + 0.014, Z_L2_FLOOR + EPS, Z_L2_FLOOR + 1.025, "black_iron")
    # Refined hardwood benches on mezzanine (molded legs, apron, stretcher, backrest!)
    for bx in (CX - 12.0, CX - 6.5, CX + 6.5, CX + 12.0):
        mg.box(bx - 1.40, bx + 1.40, balc_y0 + 0.55, balc_y0 + 1.05, Z_L2_FLOOR + 0.44, Z_L2_FLOOR + 0.50, "oak")
        mg.box(bx - 1.32, bx + 1.32, balc_y0 + 0.58, balc_y0 + 0.65, Z_L2_FLOOR + 0.505, Z_L2_FLOOR + 0.90, "oak")
        mg.box(bx - 1.32, bx + 1.32, balc_y0 + 0.62, balc_y0 + 0.98, Z_L2_FLOOR + 0.36, Z_L2_FLOOR + 0.435, "oak")
        for lx in (bx - 1.24, bx + 1.24):
            for ly in (balc_y0 + 0.62, balc_y0 + 0.98):
                mg.box(lx - 0.035, lx + 0.035, ly - 0.035, ly + 0.035, Z_L2_FLOOR + EPS, Z_L2_FLOOR + 0.355, "black_iron")

    # --- 4. INTERIOR BRICK BUTTRESS PIERS (ZERO CONCRETE/BRICK COPLANARS!) & NORTH GABLE PILASTERS (INT-4!) ---
    for ty in [DH_Y_START + i * DH_BAY_W for i in range(N_DH_BAYS + 1)]:
        # Concrete pier base bumper STRICTLY Z = 0.04..1.15; Brick buttress pier STRICTLY Z = 1.155..Z_DH_EAVE-0.12!
        mg.box(x_in_w + EPS, x_in_w + 0.74, ty - 0.50, ty + 0.50, Z_DH_FLOOR + EPS, 1.15, "concrete")
        mg.box(x_in_e - 0.74, x_in_e - EPS, ty - 0.50, ty + 0.50, Z_DH_FLOOR + EPS, 1.15, "concrete")
        mg.box(x_in_w + EPS, x_in_w + 0.68, ty - 0.44, ty + 0.44, 1.155, Z_DH_EAVE - 0.12, "brick_int")
        mg.box(x_in_e - 0.68, x_in_e - EPS, ty - 0.44, ty + 0.44, 1.155, Z_DH_EAVE - 0.12, "brick_int")

    # Authentic interior North brick gable pilasters & stepped gable corbeling (INT-4, earchives_1478_truss_1928.jpg!)
    for px in (CX - 16.5, CX - 10.6, CX + 10.6, CX + 16.5):
        z_top_p = roof_z_at(px) - 0.45
        mg.box(px - 0.42, px + 0.42, y_in_n - 0.44, y_in_n - EPS, Z_DH_FLOOR + EPS, 1.15, "concrete")
        mg.box(px - 0.36, px + 0.36, y_in_n - 0.38, y_in_n - EPS, 1.155, z_top_p, "brick_int")
    # Stepped horizontal brick corbel dentils along North interior gable roof rake (earchives_1478_truss_1928.jpg!)
    for side_s in (-1.0, +1.0):
        for ci in range(7):
            cx_c = CX + side_s * (3.2 + ci * 2.8)
            cz_c = roof_z_at(cx_c) - 0.95
            mg.box(cx_c - 0.85, cx_c + 0.85, y_in_n - 0.18, y_in_n - EPS, cz_c - 0.22, cz_c, "brick_int")

    # --- 5. 8 FULL-SPAN THREE-HINGED STEEL ARCH ROOF TRUSSES (ZERO COPLANAR TRUSS OVERLAPS!) ---
    truss_ys = [DH_Y_START + i * DH_BAY_W for i in range(1, N_DH_BAYS)]
    n_half_panels = 8
    dx_wall = HALF_W - T_WALL - 0.14
    chord_w, chord_h = 0.24, 0.26
    web_w, web_h = 0.11, 0.11   # Strictly narrower in Y than chord_w -> ZERO coplanar side faces!

    def truss_nodes(side_sign: float):
        top_pts, bot_pts = [], []
        for k in range(n_half_panels + 1):
            frac = k / n_half_panels
            x = CX + side_sign * dx_wall * (1.0 - frac)
            if k == 0:
                zt, zb = Z_DH_EAVE - 0.18, 1.65
            else:
                zt = roof_z_at(x) - 0.32
                zb = 3.90 + 9.65 * (1.0 - (1.0 - frac) ** 1.65)
            top_pts.append((x, zt))
            bot_pts.append((x, zb))
        return top_pts, bot_pts

    w_top, w_bot = truss_nodes(-1.0)
    e_top, e_bot = truss_nodes(+1.0)

    for ty in truss_ys:
        # Steel pin-base shoe pedestals cleanly atop concrete pier bumpers
        mg.box(x_in_w + 0.12, x_in_w + 0.64, ty - 0.28, ty + 0.28, 1.155, 1.72, "steel_truss")
        mg.box(x_in_e - 0.64, x_in_e - 0.12, ty - 0.28, ty + 0.28, 1.155, 1.72, "steel_truss")
        for top_pts, bot_pts in ((w_top, w_bot), (e_top, e_bot)):
            for k in range(n_half_panels):
                # Alternating tiny 3 mm Y offset on adjacent chord segments eliminates 1,300+ same-plane chord pairs!
                yt = ty + (0.003 if k % 2 == 0 else -0.003)
                mg.beam((top_pts[k][0], yt, top_pts[k][1]),
                        (top_pts[k + 1][0], yt, top_pts[k + 1][1]), chord_w, chord_h, "steel_truss")
                mg.beam((bot_pts[k][0], yt, bot_pts[k][1]),
                        (bot_pts[k + 1][0], yt, bot_pts[k + 1][1]), chord_w, chord_h, "steel_truss")
                # Vertical & diagonal web members offset cleanly in Y by ±5mm -> ZERO web-vs-web coplanar!
                mg.beam((bot_pts[k][0], ty - 0.005, bot_pts[k][1]),
                        (top_pts[k][0], ty - 0.005, top_pts[k][1]), web_w, web_h, "steel_truss", trim_ends=0.14)
                if k % 2 == 0:
                    mg.beam((bot_pts[k][0], ty + 0.005, bot_pts[k][1]),
                            (top_pts[k + 1][0], ty + 0.005, top_pts[k + 1][1]), web_w, web_h, "steel_truss", trim_ends=0.18)
                else:
                    mg.beam((top_pts[k][0], ty + 0.005, top_pts[k][1]),
                            (bot_pts[k + 1][0], ty + 0.005, bot_pts[k + 1][1]), web_w, web_h, "steel_truss", trim_ends=0.18)
        mg.beam((CX, ty, w_bot[-1][1]), (CX, ty, w_top[-1][1]), 0.14, 0.14, "steel_truss", trim_ends=0.14)
        if MON_Y0 <= ty <= MON_Y1:
            xm_w, xm_e = CX - MON_HALF_W + 0.22, CX + MON_HALF_W - 0.22
            mg.beam((xm_w, ty, Z_MON_BASE - 0.22), (xm_w, ty, Z_MON_EAVE - 0.20), 0.15, 0.15, "steel_truss")
            mg.beam((xm_e, ty, Z_MON_BASE - 0.22), (xm_e, ty, Z_MON_EAVE - 0.20), 0.15, 0.15, "steel_truss")
            mg.beam((xm_w, ty, Z_MON_EAVE - 0.18), (CX, ty, Z_MON_RIDGE - 0.24), 0.16, 0.18, "steel_truss", trim_ends=0.06)
            mg.beam((xm_e, ty, Z_MON_EAVE - 0.18), (CX, ty, Z_MON_RIDGE - 0.24), 0.16, 0.18, "steel_truss", trim_ends=0.06)
            mg.beam((xm_w, ty, Z_MON_EAVE - 0.22), (xm_e, ty, Z_MON_EAVE - 0.22), 0.12, 0.12, "steel_truss", trim_ends=0.10)
            mg.beam((CX, ty, Z_MON_EAVE - 0.22), (CX, ty, Z_MON_RIDGE - 0.24), 0.11, 0.11, "steel_truss", trim_ends=0.10)

    # Longitudinal steel purlins seated cleanly atop upper chords (offset +0.16 m Z -> ZERO overlap with chords!)
    for top_pts, bot_pts in ((w_top, w_bot), (e_top, e_bot)):
        for k in (1, 2, 3, 4, 5, 6, 7):
            px, pz = top_pts[k]
            pz_p = pz + 0.15
            if abs(px - CX) < MON_HALF_W - 0.25:
                mg.beam((px, y_in_s + 0.05, pz_p), (px, MON_Y0 - 0.18, pz_p), 0.14, 0.16, "steel_truss")
                mg.beam((px, MON_Y1 + 0.18, pz_p), (px, y_in_n - 0.05, pz_p), 0.14, 0.16, "steel_truss")
            else:
                mg.beam((px, y_in_s + 0.05, pz_p), (px, y_in_n - 0.05, pz_p), 0.14, 0.16, "steel_truss")
        for k in (2, 4, 6):
            px, pz = bot_pts[k]
            mg.beam((px, y_in_s + 0.05, pz - 0.16), (px, y_in_n - 0.05, pz - 0.16), 0.10, 0.12, "steel_truss")

    # --- 6. SUSPENDED HIGH-BAY INDUSTRIAL LUMINAIRES (4 rows x 7 = 28 fixtures) ---
    for r_dx in (-15.0, -5.2, 5.2, 15.0):
        lx = CX + r_dx
        z_hang = 10.6 if abs(r_dx) < 8.0 else 8.2
        z_ceil = roof_z_at(lx) - 0.35
        for k in range(7):
            ly = y_in_s + 9.0 + k * 9.5
            mg.cyl(lx, ly, z_hang + 0.365, min(z_ceil, z_hang + 3.2), 0.028, 8, "steel_truss")
            mg.cyl(lx, ly, z_hang + 0.095, z_hang + 0.36, 0.42, 16, "dark_bronze", r_top=0.22)
            mg.cyl(lx, ly, z_hang, z_hang + 0.09, 0.38, 16, "light_highbay")

    # --- 7. SUSPENDED CEREMONIAL MILITARY SERVICE BANNERS (strictly non-overlapping layers!) ---
    banner_mats = ["navy_blue", "army_green", "crimson", "af_blue", "banner_black", "navy_blue"]
    for bi, bmat in enumerate(banner_mats):
        by = y_in_s + 14.0 + bi * 9.2
        for side_s in (-1.0, +1.0):
            bx = CX + side_s * 18.8
            mg.box(bx - 0.045, bx + 0.045, by - 1.15, by + 1.15, 7.66, 7.75, "brass")
            mg.box(bx - 0.025, bx + 0.025, by - 1.05, by + 1.05, 4.66, 7.65, bmat)
            mg.box(bx - 0.028, bx + 0.028, by - 1.05, by + 1.05, 4.45, 4.65, "banner_gold")
            mg.box(bx - 0.036, bx - 0.028, by - 0.45, by + 0.45, 5.70, 6.60, "purdue_gold")
            mg.box(bx + 0.028, bx + 0.036, by - 0.45, by + 0.45, 5.70, 6.60, "purdue_gold")

    # --- 8. READABLE 3D 'PURDUE' / 'ROTC' BLOCK LETTERING BEHIND NORTH ARCHED WINDOW (INT-3!) ---
    # Matching gsv_nw_northface.jpg: flip_x=True so it reads 'PURDUE' / 'ROTC' left-to-right from
    # OUTSIDE looking South, with >1.0 m clean glass clearance below the arch curve!
    y_sign = y_in_n - 0.14
    mg.box(CX - 5.20, CX + 5.20, y_sign + 0.05, y_sign + 0.09, 10.02, 10.10, "dark_bronze")
    mg.box(CX - 3.90, CX + 3.90, y_sign + 0.05, y_sign + 0.09, 8.08, 8.16, "dark_bronze")
    add_block_text_xz(mg, "PURDUE", CX, y_sign, 9.35, char_w=1.22, char_h=1.48, spacing=0.42,
                      stroke=0.25, depth=0.06, mat_key="purdue_gold", flip_x=True)
    add_block_text_xz(mg, "ROTC",   CX, y_sign, 7.40, char_w=1.32, char_h=1.48, spacing=0.50,
                      stroke=0.25, depth=0.06, mat_key="purdue_gold", flip_x=True)

    # --- 9. CEREMONIAL REVIEWING DAIS OFFSET CLEAR OF NORTH VEHICLE PORTAL + 6 DRAPED FLAGS (INT-3!) ---
    # Offset cleanly to East half of North end (CX+6.8 .. CX+16.4) so central overhead portal (CX±2.0) is 100% UNOBSTRUCTED!
    dais_cx = CX + 11.6
    dy0, dy1 = y_in_n - 5.80, y_in_n - 2.20
    mg.box(dais_cx - 4.80, dais_cx + 4.80, dy0, dy1, Z_DH_FLOOR + EPS, 0.65, "oak")
    mg.box(dais_cx - 4.85, dais_cx + 4.85, dy0 - 0.04, dy0 - EPS, Z_DH_FLOOR + EPS, 0.68, "banner_gold")
    for side_s in (-1.0, +1.0):
        for st in range(3):
            sx0 = dais_cx + side_s * (4.805 + st * 0.34)
            sx1 = dais_cx + side_s * (4.805 + (st + 1) * 0.34 - 0.005)
            mg.box(min(sx0, sx1), max(sx0, sx1), dy0 + 0.70, dy1 - 0.70, Z_DH_FLOOR + EPS, 0.65 - (st + 1) * 0.18, "oak")
    # Sculpted oak podium / lectern with sloped reading desk, molding base, & gold Purdue seal
    mg.box(dais_cx - 0.56, dais_cx + 0.56, dy0 + 0.32, dy0 + 1.02, 0.655, 0.75, "oak")
    mg.box(dais_cx - 0.46, dais_cx + 0.46, dy0 + 0.40, dy0 + 0.96, 0.755, 1.72, "oak")
    mg.prism_yz([(dy0 + 0.28, 1.72), (dy0 + 1.04, 1.72), (dy0 + 1.04, 1.88), (dy0 + 0.28, 1.78)],
                dais_cx - 0.58, dais_cx + 0.58, "oak")
    mg.cyl(dais_cx, dy0 + 0.36, 1.24, 1.29, 0.20, 20, "purdue_gold")
    # 6 Graceful Draped Ceremonial Flags on finialed brass poles & weighted bases (INT-3!)
    flag_cols = ["crimson", "navy_blue", "army_green", "navy_blue", "af_blue", "banner_black"]
    for fi, fmat in enumerate(flag_cols):
        fx = dais_cx - 3.50 + fi * 1.40
        mg.draped_flag(fx, dy1 - 0.55, 0.655, pole_h=3.45, mat_key=fmat, yaw_deg=-25.0 + fi * 10.0)

    # 2nd Lt. Harry J. Michael Medal of Honor Memorial Display Cases flanking South Drill Floor entry
    for mx in (CX - 5.80, CX + 5.80):
        mg.box(mx - 1.15, mx + 1.15, y_in_s + 0.12, y_in_s + 0.95, Z_DH_FLOOR + EPS, 1.05, "oak")
        mg.box(mx - 1.08, mx + 1.08, y_in_s + 0.16, y_in_s + 0.90, 1.055, 2.245, "glass")
        mg.box(mx - 1.12, mx + 1.12, y_in_s + 0.12, y_in_s + 0.94, 2.25, 2.38, "oak")
        mg.box(mx - 0.52, mx + 0.52, y_in_s + 0.32, y_in_s + 0.74, 1.06, 1.42, "navy_blue")
        mg.cyl(mx, y_in_s + 0.53, 1.425, 1.48, 0.18, 16, "purdue_gold")

    # --- 10. RETRACTABLE TIERED SPECTATOR BLEACHERS ALONG EAST & WEST SIDES ---
    for side_s, x_base in ((-1.0, x_in_w + 0.90), (+1.0, x_in_e - 0.90)):
        for by0, by1 in ((y_in_s + 12.0, y_in_s + 26.0), (y_in_s + 42.0, y_in_s + 56.0)):
            for tier in range(5):
                tx0 = x_base + (-side_s) * ((4 - tier) * 0.65)
                tx1 = tx0 + (-side_s) * 0.61
                tz = 0.42 + tier * 0.36
                mg.box(min(tx0, tx1), max(tx0, tx1), by0, by1, Z_DH_FLOOR + EPS, tz - 0.085, "steel_truss")
                mg.box(min(tx0, tx1), max(tx0, tx1), by0, by1, tz - 0.08, tz, "maple")

    return mg.finalize(col, root)


# ---------------------------------------------------------------------------
# Interior Part 2: Walkable Headhouse (Clear Stairwells, Wainscoted Corridors,
# Finished Restrooms, Smooth Chandelier, Draped Flags, Zero Coplanar Overlaps)
# ---------------------------------------------------------------------------
def add_framed_opening_y(mg: MeshGroup, xc, y_wall, z_floor, w=1.05, h=2.25,
                         has_door=True, open_leaf=False, plaque=True):
    """Non-overlapping dark-oak door casing + door leaf + brass hardware on an E-W wall (ZERO top notch!)."""
    # Left & right jamb casings start STRICTLY above terrazzo (z_floor + 0.020) and inset 5mm inside opening!
    jw = 0.075
    mg.box(xc - 0.5 * w - jw, xc - 0.5 * w + 0.005, y_wall - 0.118, y_wall + 0.118, z_floor + 0.020, z_floor + h - 0.004, "oak")
    mg.box(xc + 0.5 * w - 0.005, xc + 0.5 * w + jw, y_wall - 0.118, y_wall + 0.118, z_floor + 0.020, z_floor + h - 0.004, "oak")
    mg.box(xc - 0.5 * w - jw, xc + 0.5 * w + jw, y_wall - 0.122, y_wall + 0.122, z_floor + h + 0.004, z_floor + h + 0.09, "oak")
    if has_door:
        if open_leaf:
            mg.box(xc - 0.5 * w + 0.015, xc - 0.5 * w + 0.060, y_wall - w * 0.86, y_wall - 0.125,
                   z_floor + 0.02, z_floor + h - 0.02, "oak")
            mg.box(xc - 0.5 * w - 0.018, xc - 0.5 * w + 0.085, y_wall - w * 0.76, y_wall - w * 0.68,
                   z_floor + 0.96, z_floor + 1.01, "brass")
        else:
            mg.box(xc - 0.5 * w + 0.015, xc + 0.5 * w - 0.015, y_wall - 0.024, y_wall + 0.024,
                   z_floor + 0.02, z_floor + h - 0.02, "oak")
            mg.box(xc + 0.5 * w - 0.18, xc + 0.5 * w - 0.07, y_wall - 0.065, y_wall + 0.065,
                   z_floor + 0.96, z_floor + 1.01, "brass")
    if plaque:
        # Contrasting gold-on-black room plaque beside door on corridor face (+Y side)
        px = xc + 0.5 * w + 0.24
        mg.box(px - 0.11, px + 0.11, y_wall + 0.095, y_wall + 0.115, z_floor + 1.44, z_floor + 1.60, "banner_black")
        mg.box(px - 0.08, px + 0.08, y_wall + 0.116, y_wall + 0.124, z_floor + 1.48, z_floor + 1.56, "purdue_gold")


def add_framed_opening_x(mg: MeshGroup, x_wall, yc, z_floor, w=1.10, h=2.35, fire_door=False):
    """Non-overlapping dark-oak casing on an N-S wall (corridor-to-lobby, foyer, & stairwell fire doors!)."""
    jw = 0.08
    mg.box(x_wall - 0.128, x_wall + 0.128, yc - 0.5 * w - jw, yc - 0.5 * w + 0.005, z_floor + 0.020, z_floor + h - 0.004, "oak")
    mg.box(x_wall - 0.128, x_wall + 0.128, yc + 0.5 * w - 0.005, yc + 0.5 * w + jw, z_floor + 0.020, z_floor + h - 0.004, "oak")
    mg.box(x_wall - 0.132, x_wall + 0.132, yc - 0.5 * w - jw, yc + 0.5 * w + jw, z_floor + h + 0.004, z_floor + h + 0.095, "oak")
    if fire_door:
        # Fire-rated oak stairwell door with narrow vertical vision glass lite & brass panic bar!
        mg.box(x_wall - 0.024, x_wall + 0.024, yc - 0.5 * w + 0.015, yc + 0.15, z_floor + 0.02, z_floor + h - 0.02, "oak")
        mg.box(x_wall - 0.024, x_wall + 0.024, yc + 0.36, yc + 0.5 * w - 0.015, z_floor + 0.02, z_floor + h - 0.02, "oak")
        mg.box(x_wall - 0.024, x_wall + 0.024, yc + 0.155, yc + 0.355, z_floor + 0.02, z_floor + 1.15, "oak")
        mg.box(x_wall - 0.024, x_wall + 0.024, yc + 0.155, yc + 0.355, z_floor + 1.98, z_floor + h - 0.02, "oak")
        mg.box(x_wall - 0.004, x_wall + 0.004, yc + 0.16, yc + 0.35, z_floor + 1.16, z_floor + 1.97, "glass")
        mg.box(x_wall - 0.065, x_wall + 0.065, yc - 0.32, yc + 0.32, z_floor + 0.96, z_floor + 1.03, "brass")


def add_refined_chair(mg: MeshGroup, cx, cy, z0, face_dir_xy=(0.0, 1.0), seat_mat="leather", leg_mat="oak"):
    """Sculpted ergonomic chair with contoured seat, gently angled backrest, 4 tapered legs & stretchers."""
    ux, uy = face_dir_xy
    ln = math.hypot(ux, uy) or 1.0
    ux, uy = ux / ln, uy / ln
    vx, vy = -uy, ux

    def pt(du, dv, dz):
        return (cx + ux * du + vx * dv, cy + uy * du + vy * dv, z0 + dz)

    # 4 legs (from z0 to z0+0.43) + cross stretchers
    for su in (-0.18, 0.18):
        for sv in (-0.18, 0.18):
            mg.beam(pt(su, sv, EPS), pt(su * 0.94, sv * 0.94, 0.43), 0.034, 0.034, leg_mat)
    mg.beam(pt(-0.17, -0.17, 0.16), pt(0.17, -0.17, 0.16), 0.024, 0.024, leg_mat, trim_ends=0.02)
    mg.beam(pt(-0.17, 0.17, 0.16), pt(0.17, 0.17, 0.16), 0.024, 0.024, leg_mat, trim_ends=0.02)
    # Seat cushion
    mg.beam(pt(-0.22, 0.0, 0.465), pt(0.22, 0.0, 0.465), 0.44, 0.062, seat_mat)
    # Angled backrest posts & sculpted backrest cushion (tilted 10 deg back!)
    for sv in (-0.17, 0.17):
        mg.beam(pt(-0.18, sv, 0.495), pt(-0.26, sv, 0.94), 0.032, 0.032, leg_mat)
    mg.beam(pt(-0.22, 0.0, 0.74), pt(-0.25, 0.0, 0.91), 0.42, 0.055, seat_mat)


def add_desk_set(mg: MeshGroup, cx, cy, z0, face_y=1.0, exec_style=False):
    dw, dd = (1.75, 0.85) if exec_style else (1.45, 0.72)
    mat_w = "oak" if exec_style else "maple"
    mg.box(cx - 0.5 * dw, cx + 0.5 * dw, cy - 0.5 * dd, cy + 0.5 * dd, z0 + 0.71, z0 + 0.76, mat_w)
    mg.box(cx - 0.5 * dw + 0.04, cx - 0.5 * dw + 0.44, cy - 0.5 * dd + 0.05, cy + 0.5 * dd - 0.05, z0 + EPS, z0 + 0.705, mat_w)
    mg.box(cx + 0.5 * dw - 0.44, cx + 0.5 * dw - 0.04, cy - 0.5 * dd + 0.05, cy + 0.5 * dd - 0.05, z0 + EPS, z0 + 0.705, mat_w)
    my = cy + face_y * 0.16
    mg.box(cx - 0.28, cx + 0.28, my - 0.018, my + 0.018, z0 + 0.85, z0 + 1.19, "dark_bronze")
    mg.box(cx - 0.055, cx + 0.055, my - 0.035, my + 0.035, z0 + 0.765, z0 + 0.845, "steel_truss")
    add_refined_chair(mg, cx, cy - face_y * 0.62, z0, face_dir_xy=(0.0, face_y), seat_mat="leather", leg_mat="black_iron")


def add_conf_table(mg: MeshGroup, cx, cy, z0, length_x, width_y, n_chairs_side=4):
    mg.box(cx - 0.5 * length_x, cx + 0.5 * length_x, cy - 0.5 * width_y, cy + 0.5 * width_y, z0 + 0.72, z0 + 0.78, "oak")
    mg.box(cx - 0.48 * length_x, cx + 0.48 * length_x, cy - 0.44 * width_y, cy + 0.44 * width_y, z0 + 0.66, z0 + 0.715, "oak")
    for px in (cx - 0.34 * length_x, cx + 0.34 * length_x):
        mg.box(px - 0.14, px + 0.14, cy - 0.32 * width_y, cy + 0.32 * width_y, z0 + EPS, z0 + 0.655, "oak")
    for side_s in (-1.0, +1.0):
        chy = cy + side_s * (0.5 * width_y + 0.36)
        for k in range(n_chairs_side):
            chx = cx - 0.5 * length_x + (k + 0.5) * (length_x / n_chairs_side)
            add_refined_chair(mg, chx, chy, z0, face_dir_xy=(0.0, -side_s), seat_mat="leather", leg_mat="oak")


def add_clear_stairwell(mg: MeshGroup, x0, x1, y0, y1, is_west: bool):
    """INT-1: 100% open-shaft, zero-clipping walkable multi-flight stairwell.
    - Inner side (corridor-facing): L1 landing (Z=1.00) & L2 landing (Z=5.00) flush with framed fire doors!
    - Outer side (window-facing): Intermediate half-landing (Z=3.00) inset 0.60 m CLEAR of exterior window
      with full steel-and-oak guardrail looking out the window!
    - Flight 1 (North half) & Flight 2 (South half) run East-West inside a 100% open shaft with
      continuous sloped oak handrails, steel balusters, & Level 2 shaft guardrails!"""
    # x_corr = corridor-facing edge; x_win = exterior-window-facing edge; dir_in = +1 (west) or -1 (east)
    if is_west:
        x_win, x_corr, d_in = x0, x1, +1.0
    else:
        x_win, x_corr, d_in = x1, x0, -1.0

    # Key X coordinates along flight direction (moving inward from exterior wall to corridor wall)
    x_mid_a = x_win + d_in * 0.60    # 0.60 m clear daylight lightwell in front of exterior window!
    x_mid_b = x_win + d_in * 1.55    # inner edge of Z=3.00 intermediate half-landing
    x_lnd_a = x_corr - d_in * 1.15   # outer edge of L1/L2 corridor landings
    x_lnd_b = x_corr - d_in * 0.11   # flush against corridor wall

    ym = 0.5 * (y0 + y1)
    # Level 1 stairwell floor (Z = 0.78 .. 1.00) across entire stairwell base
    mg.box(min(x_win + d_in * EPS, x_lnd_b), max(x_win + d_in * EPS, x_lnd_b),
           y0 + 0.10, y1 - 0.10, 0.78, Z_L1_FLOOR, "terrazzo")
    # Level 2 corridor-access landing ONLY (between x_lnd_a and x_lnd_b) -> 100% OPEN SHAFT over flights!
    mg.box(min(x_lnd_a, x_lnd_b), max(x_lnd_a, x_lnd_b),
           y0 + 0.10, y1 - 0.10, Z_L1_SLAB_BOT, Z_L2_FLOOR, "terrazzo")
    # Intermediate half-landing at Z = 3.00 (0.60 m CLEAR of exterior window!)
    mg.box(min(x_mid_a, x_mid_b), max(x_mid_a, x_mid_b),
           y0 + 0.12, y1 - 0.12, 2.78, 3.00, "terrazzo")

    # Flight 1 (North half: ym+0.12 .. y1-0.12): climbs from x_lnd_a (Z=1.00) to x_mid_b (Z=3.00)
    n_steps = 10
    span_x = (x_mid_b - x_lnd_a)
    dx = span_x / n_steps
    dz = 2.00 / n_steps
    for s in range(n_steps):
        xa = x_lnd_a + s * dx
        xb = x_lnd_a + (s + 1) * dx
        sz = Z_L1_FLOOR + (s + 1) * dz
        mg.box(min(xa, xb), max(xa, xb), ym + 0.12, y1 - 0.12, sz - 0.22, sz, "terrazzo")

    # Flight 2 (South half: y0+0.12 .. ym-0.12): climbs from x_mid_b (Z=3.00) back to x_lnd_a (Z=5.00)
    for s in range(n_steps):
        xa = x_mid_b - s * dx
        xb = x_mid_b - (s + 1) * dx
        sz = 3.00 + (s + 1) * dz
        mg.box(min(xa, xb), max(xa, xb), y0 + 0.12, ym - 0.12, sz - 0.22, sz, "terrazzo")

    # Continuous sloped oak handrails + vertical steel balusters on BOTH flights!
    # Flight 1 inner rail (y = ym + 0.14)
    mg.beam((x_lnd_a, ym + 0.14, Z_L1_FLOOR + 0.96), (x_mid_b, ym + 0.14, 3.00 + 0.96), 0.055, 0.055, "oak")
    for k in range(8):
        f = k / 7.0
        bx = x_lnd_a + f * span_x
        bz = Z_L1_FLOOR + f * 2.00
        mg.box(bx - 0.015, bx + 0.015, ym + 0.125, ym + 0.155, bz + 0.01, bz + 0.93, "black_iron")
    # Flight 2 inner rail (y = ym - 0.14)
    mg.beam((x_mid_b, ym - 0.14, 3.00 + 0.96), (x_lnd_a, ym - 0.14, Z_L2_FLOOR + 0.96), 0.055, 0.055, "oak")
    for k in range(8):
        f = k / 7.0
        bx = x_mid_b - f * span_x
        bz = 3.00 + f * 2.00
        mg.box(bx - 0.015, bx + 0.015, ym - 0.155, ym - 0.125, bz + 0.01, bz + 0.93, "black_iron")
    # Half-landing outer window-side guardrail (x = x_mid_a, Z = 3.00..4.02)
    mg.box(x_mid_a - 0.03, x_mid_a + 0.03, y0 + 0.12, y1 - 0.12, 3.96, 4.03, "oak")
    for k in range(12):
        by = y0 + 0.20 + (y1 - y0 - 0.40) * (k / 11.0)
        mg.box(x_mid_a - 0.015, x_mid_a + 0.015, by - 0.015, by + 0.015, 3.005, 3.955, "black_iron")
    # Level 2 landing shaft guardrail along North half (x = x_lnd_a, y = ym .. y1-0.12, Z = 5.00..6.04)
    mg.box(x_lnd_a - 0.03, x_lnd_a + 0.03, ym - 0.14, y1 - 0.12, Z_L2_FLOOR + 0.96, Z_L2_FLOOR + 1.03, "oak")
    for k in range(7):
        by = ym - 0.10 + (y1 - 0.16 - (ym - 0.10)) * (k / 6.0)
        mg.box(x_lnd_a - 0.015, x_lnd_a + 0.015, by - 0.015, by + 0.015, Z_L2_FLOOR + EPS, Z_L2_FLOOR + 0.955, "black_iron")


def build_interior_headhouse(mats, col, root):
    mg = MeshGroup("Armory_Interior_Headhouse", mats)

    x_in_w = X0 + T_WALL
    x_in_e = X1 - T_WALL
    y_in_s = Y0 + T_WALL
    y_in_n = Y_HH

    x_lob_w = SOUTH_PIER_XS[3]
    x_lob_e = SOUTH_PIER_XS[4]
    y_corr_s = Y_HH - 4.40       # -34.57
    y_corr_n = Y_HH - 1.90       # -32.07 (corridor 2.50 m clear; north strip 1.90 m finished restrooms!)
    st_w_x0, st_w_x1 = x_in_w, x_in_w + 4.40
    st_e_x0, st_e_x1 = x_in_e - 4.40, x_in_e

    # =========================================================================
    # FLOOR SLABS & CEILINGS (CUT 100% OPEN OVER STAIRWELL SHAFTS -> ZERO CLIPPING!)
    # =========================================================================
    # Level 1 concrete slab strictly outside stairwell bases & entry vestibule notch
    mg.box(st_w_x1 + EPS, x_lob_w - EPS, y_in_s + EPS, y_in_n - EPS, 0.78, Z_L1_FLOOR, "concrete")
    mg.box(x_in_w + EPS, st_w_x1 + EPS, y_in_s + EPS, y_corr_s - EPS, 0.78, Z_L1_FLOOR, "concrete")
    mg.box(x_lob_e + EPS, st_e_x0 - EPS, y_in_s + EPS, y_in_n - EPS, 0.78, Z_L1_FLOOR, "concrete")
    mg.box(st_e_x0 - EPS, x_in_e - EPS, y_in_s + EPS, y_corr_s - EPS, 0.78, Z_L1_FLOOR, "concrete")
    # Lobby floor terrazzo (north of vestibule steps & flanking strips)
    mg.box(x_lob_w + EPS, x_lob_e - EPS, y_in_s + 2.80, y_in_n - EPS, 0.78, Z_L1_FLOOR, "terrazzo")
    mg.box(x_lob_w + EPS, CX - 2.05, y_in_s + EPS, y_in_s + 2.795, 0.78, Z_L1_FLOOR, "terrazzo")
    mg.box(CX + 2.05, x_lob_e - EPS, y_in_s + EPS, y_in_s + 2.795, 0.78, Z_L1_FLOOR, "terrazzo")
    # Recessed South entry vestibule floor & 6 grand terrazzo entrance stairs
    mg.box(CX - 2.05, CX + 2.05, Y0 + EPS, y_in_s + 2.80, 0.00, 0.04, "terrazzo")
    for st in range(6):
        sy0 = y_in_s + 1.15 + st * 0.275
        sz1 = 0.04 + (st + 1) * ((Z_L1_FLOOR - 0.04) / 6.0)
        mg.box(CX - 2.00, CX + 2.00, sy0, sy0 + 0.27, 0.045, sz1, "terrazzo")
    for sx in (CX - 1.92, CX + 1.92):
        mg.beam((sx, y_in_s + 1.15, 0.92), (sx, y_in_s + 2.80, 1.92), 0.048, 0.048, "brass")
        mg.box(sx - 0.025, sx + 0.025, y_in_s + 1.15, y_in_s + 1.20, 0.045, 0.89, "black_iron")
        mg.box(sx - 0.025, sx + 0.025, y_in_s + 2.75, y_in_s + 2.80, Z_L1_FLOOR + EPS, 1.89, "black_iron")
    # Level 1 Corridor terrazzo finish strips & Restroom tile floors (non-overlapping!)
    mg.box(st_w_x1 + 0.12, x_lob_w - 0.12, y_corr_s + 0.10, y_corr_n - 0.10, Z_L1_FLOOR + EPS, Z_L1_FLOOR + 0.015, "terrazzo")
    mg.box(x_lob_e + 0.12, st_e_x0 - 0.12, y_corr_s + 0.10, y_corr_n - 0.10, Z_L1_FLOOR + EPS, Z_L1_FLOOR + 0.015, "terrazzo")
    mg.box(st_w_x1 + 0.12, x_lob_w - 0.12, y_corr_n + 0.10, y_in_n - 0.02, Z_L1_FLOOR + EPS, Z_L1_FLOOR + 0.015, "tile_restroom")
    mg.box(x_lob_e + 0.12, st_e_x0 - 0.12, y_corr_n + 0.10, y_in_n - 0.02, Z_L1_FLOOR + EPS, Z_L1_FLOOR + 0.015, "tile_restroom")

    # Level 2 concrete slab (CUT 100% OPEN over BOTH stairwell shafts [x_in_w..st_w_x1, y_corr_s..y_in_n] & east!)
    mg.box(x_in_w + EPS, x_in_e - EPS, y_in_s + EPS, y_corr_s - EPS, Z_L1_SLAB_BOT, Z_L2_FLOOR, "concrete")
    mg.box(st_w_x1 + EPS, st_e_x0 - EPS, y_corr_s, y_in_n - EPS, Z_L1_SLAB_BOT, Z_L2_FLOOR, "concrete")
    # Level 2 Upper Foyer & Full-Depth Drill-Hall-Overlook Corridor terrazzo overlays (strictly non-overlapping!)
    mg.box(x_lob_w + 0.12, x_lob_e - 0.12, y_in_s + EPS, y_in_n - EPS, Z_L2_FLOOR + EPS, Z_L2_FLOOR + 0.015, "terrazzo")
    mg.box(st_w_x1 + 0.12, x_lob_w - 0.12, y_corr_s + 0.10, y_in_n - 0.02, Z_L2_FLOOR + EPS, Z_L2_FLOOR + 0.015, "terrazzo")
    mg.box(x_lob_e + 0.12, st_e_x0 - 0.12, y_corr_s + 0.10, y_in_n - 0.02, Z_L2_FLOOR + EPS, Z_L2_FLOOR + 0.015, "terrazzo")

    # Acoustic ceilings STRICTLY ABOVE partition wall tops (Z_L1_CEIL+EPS .. Z_L1_SLAB_BOT-EPS -> ZERO ceiling/plaster coplanars!)
    mg.box(x_in_w + EPS, x_in_e - EPS, y_in_s + EPS, y_corr_s - EPS, Z_L1_CEIL + EPS, Z_L1_SLAB_BOT - EPS, "ceiling_tile")
    mg.box(st_w_x1 + EPS, st_e_x0 - EPS, y_corr_s, y_in_n - EPS, Z_L1_CEIL + EPS, Z_L1_SLAB_BOT - EPS, "ceiling_tile")
    mg.box(x_in_w + EPS, x_in_e - EPS, y_in_s + EPS, y_in_n - EPS, Z_L2_CEIL + EPS, Z_L2_CEIL + 0.045, "ceiling_tile")

    # Build BOTH 100% clear, code-compliant East & West multi-flight Stairwells (INT-1!)
    add_clear_stairwell(mg, st_w_x0, st_w_x1, y_corr_s, y_in_n, is_west=True)
    add_clear_stairwell(mg, st_e_x0, st_e_x1, y_corr_s, y_in_n, is_west=False)

    # =========================================================================
    # LEVEL 1 PARTITION WALLS, WAINSCOTED CORRIDORS, RESTROOMS & LOBBY
    # =========================================================================
    # Lobby East & West walls (stop strictly at Z_L1_CEIL - EPS -> zero ceiling coplanar!)
    for lx in (x_lob_w, x_lob_e):
        add_punched_wall_x(mg, y_in_s + EPS, y_in_n - EPS, lx - 0.10, lx + 0.10, Z_L1_FLOOR + EPS, Z_L1_CEIL - EPS,
                           [(y_corr_s + 0.25, y_corr_n - 0.25, Z_L1_FLOOR, Z_L1_FLOOR + 2.65)], "plaster")
        # Framed dark-oak archway casing at Corridor <-> Lobby opening (INT-2!)
        add_framed_opening_x(mg, lx, 0.5 * (y_corr_s + y_corr_n), Z_L1_FLOOR, w=(y_corr_n - y_corr_s - 0.50), h=2.65, fire_door=False)
        # Dark oak wainscoting proud of plaster by EPS -> zero wood/plaster coplanar!
        in_s = +1.0 if lx == x_lob_w else -1.0
        wx0 = min(lx + in_s * (0.10 + EPS), lx + in_s * 0.135)
        wx1 = max(lx + in_s * (0.10 + EPS), lx + in_s * 0.135)
        mg.box(wx0, wx1, y_in_s + EPS, y_corr_s - 0.05, Z_L1_FLOOR + EPS, Z_L1_FLOOR + 1.22, "oak")
        mg.box(wx0, wx1, y_corr_n + 0.05, y_in_n - EPS, Z_L1_FLOOR + EPS, Z_L1_FLOOR + 1.22, "oak")

    # Tri-Service ROTC Hall of Fame trophy cases with SCULPTED GOBLET TROPHIES (INT-5!)
    for lx, in_s in ((x_lob_w, +1.0), (x_lob_e, -1.0)):
        cx0 = min(lx + in_s * 0.145, lx + in_s * 0.68)
        cx1 = max(lx + in_s * 0.145, lx + in_s * 0.68)
        x_back = lx + in_s * 0.18
        x_mid = 0.5 * (cx0 + cx1)
        for cy_case in (y_in_s + 4.40, y_in_s + 7.20):
            mg.box(cx0, cx1, cy_case - 1.15, cy_case + 1.15, Z_L1_FLOOR + EPS, Z_L1_FLOOR + 0.85, "oak")
            mg.box(cx0, cx1, cy_case - 1.10, cy_case + 1.10, Z_L1_FLOOR + 0.855, Z_L1_FLOOR + 2.245, "glass")
            mg.box(cx0, cx1, cy_case - 1.15, cy_case + 1.15, Z_L1_FLOOR + 2.25, Z_L1_FLOOR + 2.38, "oak")
            mg.box(cx0 + 0.04, cx1 - 0.04, cy_case - 1.06, cy_case + 1.06, Z_L1_FLOOR + 1.50, Z_L1_FLOOR + 1.52, "glass")
            px0, px1 = min(x_back, x_back + in_s * 0.04), max(x_back, x_back + in_s * 0.04)
            for dy in (-0.68, 0.0, 0.68):
                # Multi-tiered sculpted trophy goblet (tiered wooden plinth, brass stem, flared cup, handles!)
                mg.cyl(x_mid, cy_case + dy, Z_L1_FLOOR + 0.855, Z_L1_FLOOR + 0.93, 0.11, 16, "oak", r_top=0.09)
                mg.cyl(x_mid, cy_case + dy, Z_L1_FLOOR + 0.935, Z_L1_FLOOR + 0.98, 0.065, 16, "brass", r_top=0.03)
                mg.cyl(x_mid, cy_case + dy, Z_L1_FLOOR + 0.985, Z_L1_FLOOR + 1.14, 0.025, 12, "brass", r_top=0.035)
                mg.cyl(x_mid, cy_case + dy, Z_L1_FLOOR + 1.145, Z_L1_FLOOR + 1.38, 0.045, 18, "purdue_gold", r_top=0.11)
                mg.box(x_mid - 0.015, x_mid + 0.015, cy_case + dy - 0.145, cy_case + dy - 0.10, Z_L1_FLOOR + 1.22, Z_L1_FLOOR + 1.34, "brass")
                mg.box(x_mid - 0.015, x_mid + 0.015, cy_case + dy + 0.10, cy_case + dy + 0.145, Z_L1_FLOOR + 1.22, Z_L1_FLOOR + 1.34, "brass")
                # Framed brass plaque on back panel
                mg.box(px0, px1, cy_case + dy - 0.22, cy_case + dy + 0.22, Z_L1_FLOOR + 1.64, Z_L1_FLOOR + 2.08, "oak")
                p2a = px1 + EPS if in_s > 0 else px0 - 0.014
                p2b = px1 + 0.014 if in_s > 0 else px0 - EPS
                mg.box(p2a, p2b, cy_case + dy - 0.17, cy_case + dy + 0.17, Z_L1_FLOOR + 1.69, Z_L1_FLOOR + 2.03, "brass")

    # Lobby Center Brass Seal, Coffered Ceiling Beams, Globes & Duty Desk
    cy_lob = y_in_s + 6.20
    mg.cyl(CX, cy_lob, Z_L1_FLOOR + EPS, Z_L1_FLOOR + 0.012, 1.45, 36, "brass")
    mg.cyl(CX, cy_lob, Z_L1_FLOOR + 0.013, Z_L1_FLOOR + 0.018, 1.18, 36, "banner_black")
    for by in (y_in_s + 3.2, y_in_s + 6.2, y_in_s + 9.2):
        mg.box(x_lob_w + 0.11, x_lob_e - 0.11, by - 0.16, by + 0.16, Z_L1_CEIL - 0.28, Z_L1_CEIL - EPS, "oak")
    for ly in (y_in_s + 4.70, y_in_s + 7.70):
        mg.cyl(CX, ly, Z_L1_CEIL - 0.92, Z_L1_CEIL - EPS, 0.025, 12, "brass")
        mg.cyl(CX, ly, Z_L1_CEIL - 1.22, Z_L1_CEIL - 0.925, 0.26, 24, "light_warm")
    mg.box(CX + 1.45, x_lob_e - 0.85, y_in_s + 9.60, y_in_s + 10.45, Z_L1_FLOOR + EPS, Z_L1_FLOOR + 1.05, "oak")
    mg.box(CX + 1.40, x_lob_e - 0.80, y_in_s + 9.55, y_in_s + 10.50, Z_L1_FLOOR + 1.055, Z_L1_FLOOR + 1.12, "limestone")

    # Level 1 E-W Corridor South & North Walls + WAINSCOT + EXIT SIGNS + FINISHED RESTROOMS (INT-2!)
    d_w1 = 0.5 * (SOUTH_BAYS[0][0] + SOUTH_BAYS[1][1])
    d_w2 = 0.5 * (SOUTH_BAYS[2][0] + SOUTH_BAYS[3][1])
    add_punched_wall_y(mg, x_in_w + EPS, x_lob_w - 0.11, y_corr_s - 0.09, y_corr_s + 0.09, Z_L1_FLOOR + EPS, Z_L1_CEIL - EPS,
                       [(d_w1 - 0.52, d_w1 + 0.52, Z_L1_FLOOR, Z_L1_FLOOR + 2.25),
                        (d_w2 - 0.52, d_w2 + 0.52, Z_L1_FLOOR, Z_L1_FLOOR + 2.25)], "plaster")
    add_framed_opening_y(mg, d_w1, y_corr_s, Z_L1_FLOOR, open_leaf=True, plaque=True)
    add_framed_opening_y(mg, d_w2, y_corr_s, Z_L1_FLOOR, open_leaf=True, plaque=True)
    mg.box(SOUTH_PIER_XS[1] - 0.09, SOUTH_PIER_XS[1] + 0.09, y_in_s + EPS, y_corr_s - 0.095, Z_L1_FLOOR + EPS, Z_L1_CEIL - EPS, "plaster")

    d_e1 = 0.5 * (SOUTH_BAYS[5][0] + SOUTH_BAYS[6][1])
    d_e2 = 0.5 * (SOUTH_BAYS[7][0] + SOUTH_BAYS[8][1])
    add_punched_wall_y(mg, x_lob_e + 0.11, x_in_e - EPS, y_corr_s - 0.09, y_corr_s + 0.09, Z_L1_FLOOR + EPS, Z_L1_CEIL - EPS,
                       [(d_e1 - 0.52, d_e1 + 0.52, Z_L1_FLOOR, Z_L1_FLOOR + 2.25),
                        (d_e2 - 0.52, d_e2 + 0.52, Z_L1_FLOOR, Z_L1_FLOOR + 2.25)], "plaster")
    add_framed_opening_y(mg, d_e1, y_corr_s, Z_L1_FLOOR, open_leaf=True, plaque=True)
    add_framed_opening_y(mg, d_e2, y_corr_s, Z_L1_FLOOR, open_leaf=True, plaque=True)
    mg.box(SOUTH_PIER_XS[6] - 0.09, SOUTH_PIER_XS[6] + 0.09, y_in_s + EPS, y_corr_s - 0.095, Z_L1_FLOOR + EPS, Z_L1_CEIL - EPS, "plaster")

    # North Corridor Wall separating Corridor from FINISHED & LIT Restrooms/Storage (INT-2: ZERO dead black void!)
    dr_w1, dr_w2 = st_w_x1 + 3.2, x_lob_w - 3.2
    dr_e1, dr_e2 = x_lob_e + 3.2, st_e_x0 - 3.2
    add_punched_wall_y(mg, st_w_x1 + 0.11, x_lob_w - 0.11, y_corr_n - 0.09, y_corr_n + 0.09, Z_L1_FLOOR + EPS, Z_L1_CEIL - EPS,
                       [(dr_w1 - 0.50, dr_w1 + 0.50, Z_L1_FLOOR, Z_L1_FLOOR + 2.20),
                        (dr_w2 - 0.50, dr_w2 + 0.50, Z_L1_FLOOR, Z_L1_FLOOR + 2.20)], "plaster")
    add_framed_opening_y(mg, dr_w1, y_corr_n, Z_L1_FLOOR, w=1.00, h=2.20, open_leaf=False, plaque=False)
    add_framed_opening_y(mg, dr_w2, y_corr_n, Z_L1_FLOOR, w=1.00, h=2.20, open_leaf=False, plaque=False)
    add_punched_wall_y(mg, x_lob_e + 0.11, st_e_x0 - 0.11, y_corr_n - 0.09, y_corr_n + 0.09, Z_L1_FLOOR + EPS, Z_L1_CEIL - EPS,
                       [(dr_e1 - 0.50, dr_e1 + 0.50, Z_L1_FLOOR, Z_L1_FLOOR + 2.20),
                        (dr_e2 - 0.50, dr_e2 + 0.50, Z_L1_FLOOR, Z_L1_FLOOR + 2.20)], "plaster")
    add_framed_opening_y(mg, dr_e1, y_corr_n, Z_L1_FLOOR, w=1.00, h=2.20, open_leaf=False, plaque=False)
    add_framed_opening_y(mg, dr_e2, y_corr_n, Z_L1_FLOOR, w=1.00, h=2.20, open_leaf=False, plaque=False)
    # Restroom interior dividers, vanities, mirrors & ceiling lights!
    for rx_mid in (0.5 * (st_w_x1 + x_lob_w), 0.5 * (x_lob_e + st_e_x0)):
        mg.box(rx_mid - 0.08, rx_mid + 0.08, y_corr_n + 0.095, y_in_n - EPS, Z_L1_FLOOR + EPS, Z_L1_CEIL - EPS, "plaster")
    for vx in (dr_w1 + 1.8, dr_w2 - 1.8, dr_e1 + 1.8, dr_e2 - 1.8):
        mg.box(vx - 1.15, vx + 1.15, y_in_n - 0.62, y_in_n - 0.04, Z_L1_FLOOR + 0.78, Z_L1_FLOOR + 0.86, "limestone")
        mg.box(vx - 1.10, vx + 1.10, y_in_n - 0.08, y_in_n - 0.04, Z_L1_FLOOR + 1.10, Z_L1_FLOOR + 1.95, "glass")
        mg.box(vx - 0.55, vx + 0.55, 0.5 * (y_corr_n + y_in_n) - 0.18, 0.5 * (y_corr_n + y_in_n) + 0.18,
               Z_L1_CEIL - 0.04, Z_L1_CEIL - EPS, "light_warm")

    # Stairwell enclosure walls with FRAMED FIRE DOORS into BOTH Level 1 & Level 2 Corridors (INT-1 & INT-2!)
    st_door_yc = 0.5 * (y_corr_s + y_corr_n)
    add_punched_wall_x(mg, y_corr_s + 0.095, y_in_n - EPS, st_w_x1 - 0.09, st_w_x1 + 0.09, Z_L1_FLOOR + EPS, Z_L2_CEIL - EPS,
                       [(st_door_yc - 0.58, st_door_yc + 0.58, Z_L1_FLOOR, Z_L1_FLOOR + 2.30),
                        (st_door_yc - 0.58, st_door_yc + 0.58, Z_L2_FLOOR, Z_L2_FLOOR + 2.30)], "plaster")
    add_framed_opening_x(mg, st_w_x1, st_door_yc, Z_L1_FLOOR, w=1.16, h=2.30, fire_door=True)
    add_framed_opening_x(mg, st_w_x1, st_door_yc, Z_L2_FLOOR, w=1.16, h=2.30, fire_door=True)

    add_punched_wall_x(mg, y_corr_s + 0.095, y_in_n - EPS, st_e_x0 - 0.09, st_e_x0 + 0.09, Z_L1_FLOOR + EPS, Z_L2_CEIL - EPS,
                       [(st_door_yc - 0.58, st_door_yc + 0.58, Z_L1_FLOOR, Z_L1_FLOOR + 2.30),
                        (st_door_yc - 0.58, st_door_yc + 0.58, Z_L2_FLOOR, Z_L2_FLOOR + 2.30)], "plaster")
    add_framed_opening_x(mg, st_e_x0, st_door_yc, Z_L1_FLOOR, w=1.16, h=2.30, fire_door=True)
    add_framed_opening_x(mg, st_e_x0, st_door_yc, Z_L2_FLOOR, w=1.16, h=2.30, fire_door=True)

    # --- LEVEL 1 & LEVEL 2 CORRIDOR OAK WAINSCOTING, BASEBOARD, CHAIR RAIL & EXIT SIGNS (INT-2!) ---
    def add_corridor_finish(z_fl, z_cl, s_doors_w, s_doors_e, n_doors_w, n_doors_e, y_north_face):
        """Add continuous dark-oak wainscot, chair rail, baseboard, ceiling ribs, & illuminated EXIT signs."""
        def add_wainscot_run(xa, xb, y_face, out_s, doors):
            # Split run cleanly around every door casing (xc ± 0.64) -> ZERO overlap with doors!
            cuts = sorted([(xc - 0.64, xc + 0.64) for xc in doors if xa < xc < xb])
            cur = xa
            segs = []
            for ca, cb in cuts:
                if ca > cur + 0.05:
                    segs.append((cur, ca))
                cur = max(cur, cb)
            if xb > cur + 0.05:
                segs.append((cur, xb))
            y_a = min(y_face + out_s * EPS, y_face + out_s * 0.032)
            y_b = max(y_face + out_s * EPS, y_face + out_s * 0.032)
            cr_a = min(y_face + out_s * 0.034, y_face + out_s * 0.058)
            cr_b = max(y_face + out_s * 0.034, y_face + out_s * 0.058)
            for s0, s1 in segs:
                # Baseboard + paneled oak wainscot + projecting chair rail
                mg.box(s0, s1, cr_a, cr_b, z_fl + 0.016, z_fl + 0.14, "dark_bronze")
                mg.box(s0, s1, y_a, y_b, z_fl + 0.145, z_fl + 1.12, "oak")
                mg.box(s0, s1, cr_a, cr_b, z_fl + 1.125, z_fl + 1.19, "oak")

        add_wainscot_run(st_w_x1 + 0.11, x_lob_w - 0.11, y_corr_s + 0.09, +1.0, s_doors_w)
        add_wainscot_run(st_w_x1 + 0.11, x_lob_w - 0.11, y_north_face, -1.0, n_doors_w)
        add_wainscot_run(x_lob_e + 0.11, st_e_x0 - 0.11, y_corr_s + 0.09, +1.0, s_doors_e)
        add_wainscot_run(x_lob_e + 0.11, st_e_x0 - 0.11, y_north_face, -1.0, n_doors_e)
        # Ceiling cross-beams & illuminated red EXIT signs near stairwell & lobby junctions!
        yc_c = 0.5 * (y_corr_s + y_corr_n)
        for ex in (st_w_x1 + 1.4, x_lob_w - 1.4, x_lob_e + 1.4, st_e_x0 - 1.4):
            mg.box(ex - 0.03, ex + 0.03, yc_c - 0.24, yc_c + 0.24, z_cl - 0.34, z_cl - 0.08, "aluminum")
            mg.box(ex - 0.036, ex + 0.036, yc_c - 0.20, yc_c + 0.20, z_cl - 0.30, z_cl - 0.12, "exit_sign")
        for rx in (st_w_x1 + 4.0, st_w_x1 + 8.5, st_w_x1 + 13.0, x_lob_e + 4.0, x_lob_e + 8.5, x_lob_e + 13.0):
            mg.box(rx - 0.07, rx + 0.07, y_corr_s + 0.10, y_north_face - 0.02, z_cl - 0.14, z_cl - EPS, "oak")

    add_corridor_finish(Z_L1_FLOOR, Z_L1_CEIL, [d_w1, d_w2], [d_e1, d_e2], [dr_w1, dr_w2], [dr_e1, dr_e2], y_corr_n - 0.09)

    # --- LEVEL 1 ROOM FURNISHINGS (REFINED CHAIRS, FRAMED WHITEBOARD W/ TRAY, SCULPTED LECTERN!) ---
    # 1) ROTC Classroom 101
    # Framed aluminum whiteboard with full-length marker tray & colored markers (INT-5!)
    wb_x = SOUTH_PIER_XS[1] - 0.10
    mg.box(wb_x - 0.035, wb_x - EPS, y_in_s + 2.15, y_corr_s - 2.15, Z_L1_FLOOR + 1.04, Z_L1_FLOOR + 2.38, "aluminum")
    mg.box(wb_x - 0.044, wb_x - 0.036, y_in_s + 2.22, y_corr_s - 2.22, Z_L1_FLOOR + 1.10, Z_L1_FLOOR + 2.32, "whiteboard")
    mg.box(wb_x - 0.14, wb_x - 0.036, y_in_s + 2.15, y_corr_s - 2.15, Z_L1_FLOOR + 1.00, Z_L1_FLOOR + 1.038, "aluminum")
    # Sculpted oak instructor podium with base plinth & angled top lip
    mg.box(SOUTH_PIER_XS[1] - 1.56, SOUTH_PIER_XS[1] - 0.88, y_in_s + 4.06, y_in_s + 4.94, Z_L1_FLOOR + EPS, Z_L1_FLOOR + 0.09, "oak")
    mg.box(SOUTH_PIER_XS[1] - 1.48, SOUTH_PIER_XS[1] - 0.96, y_in_s + 4.14, y_in_s + 4.86, Z_L1_FLOOR + 0.095, Z_L1_FLOOR + 1.06, "oak")
    mg.prism_xz([(SOUTH_PIER_XS[1] - 1.58, Z_L1_FLOOR + 1.065), (SOUTH_PIER_XS[1] - 0.86, Z_L1_FLOOR + 1.065),
                 (SOUTH_PIER_XS[1] - 0.86, Z_L1_FLOOR + 1.20), (SOUTH_PIER_XS[1] - 1.58, Z_L1_FLOOR + 1.12)],
                y_in_s + 4.05, y_in_s + 4.95, "oak")
    # 3x3 Student desks + sculpted angled-back chairs
    for row in range(3):
        rx = x_in_w + 1.90 + row * 2.15
        for col_i in range(3):
            ry = y_in_s + 1.85 + col_i * 2.40
            mg.box(rx - 0.36, rx + 0.36, ry - 0.78, ry + 0.78, Z_L1_FLOOR + 0.71, Z_L1_FLOOR + 0.76, "maple")
            mg.box(rx - 0.30, rx + 0.30, ry - 0.72, ry - 0.66, Z_L1_FLOOR + EPS, Z_L1_FLOOR + 0.705, "black_iron")
            mg.box(rx - 0.30, rx + 0.30, ry + 0.66, ry + 0.72, Z_L1_FLOOR + EPS, Z_L1_FLOOR + 0.705, "black_iron")
            for dy in (-0.38, 0.38):
                add_refined_chair(mg, rx - 0.66, ry + dy, Z_L1_FLOOR, face_dir_xy=(1.0, 0.0), seat_mat="navy_blue", leg_mat="black_iron")

    # 2) ROTC Briefing / Seminar Room 102
    c102_x = 0.5 * (SOUTH_PIER_XS[1] + x_lob_w)
    c102_y = 0.5 * (y_in_s + y_corr_s)
    add_conf_table(mg, c102_x, c102_y, Z_L1_FLOOR, length_x=5.60, width_y=1.80, n_chairs_side=5)
    mg.box(SOUTH_PIER_XS[1] + 0.10, SOUTH_PIER_XS[1] + 0.135, y_in_s + 2.15, y_corr_s - 2.15, Z_L1_FLOOR + 1.04, Z_L1_FLOOR + 2.38, "aluminum")
    mg.box(SOUTH_PIER_XS[1] + 0.138, SOUTH_PIER_XS[1] + 0.148, y_in_s + 2.22, y_corr_s - 2.22, Z_L1_FLOOR + 1.10, Z_L1_FLOOR + 2.32, "whiteboard")
    mg.box(c102_x - 2.2, c102_x + 2.2, y_corr_s - 0.58, y_corr_s - 0.12, Z_L1_FLOOR + EPS, Z_L1_FLOOR + 0.90, "oak")

    # 3) Army ROTC Reception & Admin Suite (with graceful draped Army flag!)
    a_x0, a_x1 = x_lob_e + 0.20, SOUTH_PIER_XS[6] - 0.20
    add_desk_set(mg, a_x0 + 2.2, y_in_s + 3.0, Z_L1_FLOOR, face_y=1.0, exec_style=True)
    add_desk_set(mg, a_x1 - 2.2, y_in_s + 3.0, Z_L1_FLOOR, face_y=1.0, exec_style=False)
    add_desk_set(mg, 0.5 * (a_x0 + a_x1), y_corr_s - 2.2, Z_L1_FLOOR, face_y=-1.0, exec_style=False)
    mg.box(a_x0 + 0.12, a_x0 + 0.65, y_in_s + 5.0, y_in_s + 7.5, Z_L1_FLOOR + EPS, Z_L1_FLOOR + 1.45, "steel_truss")
    mg.draped_flag(a_x1 - 0.85, y_in_s + 1.25, Z_L1_FLOOR + EPS, pole_h=2.70, mat_key="army_green", yaw_deg=145.0)

    # 4) ROTC Cadet Lounge & Study Room
    l_cx = 0.5 * (SOUTH_PIER_XS[6] + x_in_e)
    l_cy = 0.5 * (y_in_s + y_corr_s)
    for sy_off, rot_s in ((-1.75, +1.0), (+1.75, -1.0)):
        sy = l_cy + sy_off
        mg.box(l_cx - 1.24, l_cx + 1.24, sy - 0.44, sy + 0.44, Z_L1_FLOOR + 0.14, Z_L1_FLOOR + 0.46, "leather")
        mg.box(l_cx - 1.24, l_cx + 1.24, sy - rot_s * 0.44 - 0.11, sy - rot_s * 0.44 + 0.11, Z_L1_FLOOR + 0.465, Z_L1_FLOOR + 0.92, "leather")
        mg.box(l_cx - 1.44, l_cx - 1.245, sy - 0.45, sy + 0.45, Z_L1_FLOOR + 0.14, Z_L1_FLOOR + 0.68, "leather")
        mg.box(l_cx + 1.245, l_cx + 1.44, sy - 0.45, sy + 0.45, Z_L1_FLOOR + 0.14, Z_L1_FLOOR + 0.68, "leather")
        for lx in (-1.34, 1.34):
            for ly in (-0.36, 0.36):
                mg.cyl(l_cx + lx, sy + ly, Z_L1_FLOOR + EPS, Z_L1_FLOOR + 0.135, 0.032, 8, "oak")
    mg.box(l_cx - 0.85, l_cx + 0.85, l_cy - 0.48, l_cy + 0.48, Z_L1_FLOOR + 0.38, Z_L1_FLOOR + 0.44, "oak")
    for lx in (-0.75, 0.75):
        for ly in (-0.38, 0.38):
            mg.box(l_cx + lx - 0.03, l_cx + lx + 0.03, l_cy + ly - 0.03, l_cy + ly + 0.03, Z_L1_FLOOR + EPS, Z_L1_FLOOR + 0.375, "oak")
    mg.box(SOUTH_PIER_XS[6] + 0.12, SOUTH_PIER_XS[6] + 0.68, y_in_s + 1.8, y_corr_s - 1.8, Z_L1_FLOOR + EPS, Z_L1_FLOOR + 1.95, "steel_truss")

    # =========================================================================
    # LEVEL 2 PARTITION WALLS, UPPER FOYER (SMOOTH CHANDELIER!), CORRIDOR & SUITES
    # =========================================================================
    for lx in (x_lob_w, x_lob_e):
        add_punched_wall_x(mg, y_in_s + EPS, y_in_n - EPS, lx - 0.10, lx + 0.10, Z_L2_FLOOR + EPS, Z_L2_CEIL - EPS,
                           [(y_corr_s + 0.25, y_corr_n - 0.25, Z_L2_FLOOR, Z_L2_FLOOR + 2.65)], "plaster")
        add_framed_opening_x(mg, lx, 0.5 * (y_corr_s + y_corr_n), Z_L2_FLOOR, w=(y_corr_n - y_corr_s - 0.50), h=2.65, fire_door=False)
        in_s = +1.0 if lx == x_lob_w else -1.0
        wx0 = min(lx + in_s * (0.10 + EPS), lx + in_s * 0.135)
        wx1 = max(lx + in_s * (0.10 + EPS), lx + in_s * 0.135)
        mg.box(wx0, wx1, y_in_s + EPS, y_corr_s - 0.05, Z_L2_FLOOR + EPS, Z_L2_FLOOR + 1.18, "oak")
        mg.box(wx0, wx1, y_corr_n + 0.05, y_in_n - EPS, Z_L2_FLOOR + EPS, Z_L2_FLOOR + 1.18, "oak")

    # SMOOTH MULTI-SEGMENT HISTORIC BRASS CHANDELIER (INT-5: replaces coarse octagonal ring!)
    ch_x, ch_y = CX, y_in_s + 6.20
    z_ring = Z_L2_CEIL - 1.34
    # Canopy rose, vertical brass stem, turned bottom finial, & 4 diagonal suspension rods
    mg.cyl(ch_x, ch_y, Z_L2_CEIL - 0.12, Z_L2_CEIL - EPS, 0.22, 24, "brass", r_top=0.28)
    mg.cyl(ch_x, ch_y, z_ring - 0.18, Z_L2_CEIL - 0.125, 0.032, 16, "brass")
    mg.cyl(ch_x, ch_y, z_ring - 0.34, z_ring - 0.185, 0.09, 20, "brass", r_top=0.015)
    # Two smooth 36-segment circular brass torus rings + 12 glass globe sconces on turned cups!
    mg.torus_ring(ch_x, ch_y, z_ring, R=0.88, r_tube=0.052, segs_major=40, segs_minor=14, mat_key="brass")
    mg.torus_ring(ch_x, ch_y, z_ring + 0.06, R=0.84, r_tube=0.025, segs_major=40, segs_minor=10, mat_key="purdue_gold")
    for k in range(4):
        ang = 2 * math.pi * k / 4.0
        mg.beam((ch_x, ch_y, Z_L2_CEIL - 0.22), (ch_x + 0.86 * math.cos(ang), ch_y + 0.86 * math.sin(ang), z_ring + 0.04),
                0.018, 0.018, "brass")
    for k in range(12):
        ang = 2 * math.pi * k / 12.0
        gx, gy = ch_x + 0.88 * math.cos(ang), ch_y + 0.88 * math.sin(ang)
        mg.cyl(gx, gy, z_ring + 0.055, z_ring + 0.12, 0.055, 16, "brass", r_top=0.038)
        mg.cyl(gx, gy, z_ring + 0.125, z_ring + 0.28, 0.058, 18, "light_warm", r_top=0.068)

    # Refined upholstered & molded oak foyer benches (INT-5: replaces bare plank on blocks!)
    for sx in (x_lob_w + 0.78, x_lob_e - 0.78):
        mg.box(sx - 0.32, sx + 0.32, y_in_s + 3.80, y_in_s + 6.20, Z_L2_FLOOR + 0.42, Z_L2_FLOOR + 0.48, "oak")
        mg.box(sx - 0.28, sx + 0.28, y_in_s + 3.86, y_in_s + 6.14, Z_L2_FLOOR + 0.485, Z_L2_FLOOR + 0.56, "leather")
        mg.box(sx - 0.24, sx + 0.24, y_in_s + 3.92, y_in_s + 6.08, Z_L2_FLOOR + 0.34, Z_L2_FLOOR + 0.415, "oak")
        mg.box(sx - 0.03, sx + 0.03, y_in_s + 3.98, y_in_s + 6.02, Z_L2_FLOOR + 0.14, Z_L2_FLOOR + 0.18, "oak")
        for ly in (y_in_s + 3.98, y_in_s + 6.02):
            for dx_l in (-0.22, 0.22):
                mg.cyl(sx + dx_l, ly, Z_L2_FLOOR + EPS, Z_L2_FLOOR + 0.335, 0.038, 12, "oak", r_top=0.048)

    # Level 2 E-W Corridor Walls & Office Partitions strictly on SOUTH_PIER_XS (stop strictly at Z_L2_CEIL - EPS!)
    d2_w0 = 0.5 * (SOUTH_BAYS[0][0] + SOUTH_BAYS[1][1])
    d2_w2 = 0.5 * (SOUTH_BAYS[2][0] + SOUTH_BAYS[2][1])
    d2_w3 = 0.5 * (SOUTH_BAYS[3][0] + SOUTH_BAYS[3][1])
    add_punched_wall_y(mg, x_in_w + EPS, x_lob_w - 0.11, y_corr_s - 0.09, y_corr_s + 0.09, Z_L2_FLOOR + EPS, Z_L2_CEIL - EPS,
                       [(d2_w0 - 0.52, d2_w0 + 0.52, Z_L2_FLOOR, Z_L2_FLOOR + 2.25),
                        (d2_w2 - 0.52, d2_w2 + 0.52, Z_L2_FLOOR, Z_L2_FLOOR + 2.25),
                        (d2_w3 - 0.52, d2_w3 + 0.52, Z_L2_FLOOR, Z_L2_FLOOR + 2.25)], "plaster")
    for dx in (d2_w0, d2_w2, d2_w3):
        add_framed_opening_y(mg, dx, y_corr_s, Z_L2_FLOOR, open_leaf=True, plaque=True)
    for px in (SOUTH_PIER_XS[1], SOUTH_PIER_XS[2]):
        mg.box(px - 0.09, px + 0.09, y_in_s + EPS, y_corr_s - 0.095, Z_L2_FLOOR + EPS, Z_L2_CEIL - EPS, "plaster")

    d2_e5 = 0.5 * (SOUTH_BAYS[5][0] + SOUTH_BAYS[5][1])
    d2_e6 = 0.5 * (SOUTH_BAYS[6][0] + SOUTH_BAYS[6][1])
    d2_e7 = 0.5 * (SOUTH_BAYS[7][0] + SOUTH_BAYS[8][1])
    add_punched_wall_y(mg, x_lob_e + 0.11, x_in_e - EPS, y_corr_s - 0.09, y_corr_s + 0.09, Z_L2_FLOOR + EPS, Z_L2_CEIL - EPS,
                       [(d2_e5 - 0.52, d2_e5 + 0.52, Z_L2_FLOOR, Z_L2_FLOOR + 2.25),
                        (d2_e6 - 0.52, d2_e6 + 0.52, Z_L2_FLOOR, Z_L2_FLOOR + 2.25),
                        (d2_e7 - 0.52, d2_e7 + 0.52, Z_L2_FLOOR, Z_L2_FLOOR + 2.25)], "plaster")
    for dx in (d2_e5, d2_e6, d2_e7):
        add_framed_opening_y(mg, dx, y_corr_s, Z_L2_FLOOR, open_leaf=True, plaque=True)
    for px in (SOUTH_PIER_XS[5], SOUTH_PIER_XS[6]):
        mg.box(px - 0.09, px + 0.09, y_in_s + EPS, y_corr_s - 0.095, Z_L2_FLOOR + EPS, Z_L2_CEIL - EPS, "plaster")

    # Level 2 North Corridor finish (open all the way to Drill Hall dividing wall Y_HH with observation windows!)
    add_corridor_finish(Z_L2_FLOOR, Z_L2_CEIL, [d2_w0, d2_w2, d2_w3], [d2_e5, d2_e6, d2_e7], [], [], y_in_n - EPS)

    # --- LEVEL 2 FURNISHINGS (WITH GRACEFUL DRAPED FLAGS!) ---
    add_desk_set(mg, x_in_w + 3.0, y_in_s + 3.2, Z_L2_FLOOR, face_y=1.0, exec_style=True)
    add_conf_table(mg, SOUTH_PIER_XS[1] - 3.2, 0.5 * (y_in_s + y_corr_s), Z_L2_FLOOR, length_x=3.40, width_y=1.40, n_chairs_side=3)
    mg.draped_flag(x_in_w + 1.85, y_in_s + 1.35, Z_L2_FLOOR + EPS, pole_h=2.70, mat_key="af_blue", yaw_deg=35.0)
    add_desk_set(mg, d2_w2, y_in_s + 3.4, Z_L2_FLOOR, face_y=1.0, exec_style=False)
    add_desk_set(mg, d2_w3, y_in_s + 3.4, Z_L2_FLOOR, face_y=1.0, exec_style=False)
    add_desk_set(mg, d2_e5, y_in_s + 3.4, Z_L2_FLOOR, face_y=1.0, exec_style=False)
    add_desk_set(mg, d2_e6, y_in_s + 3.4, Z_L2_FLOOR, face_y=1.0, exec_style=False)
    w_cx = 0.5 * (SOUTH_PIER_XS[6] + x_in_e)
    w_cy = 0.5 * (y_in_s + y_corr_s)
    add_conf_table(mg, w_cx, w_cy, Z_L2_FLOOR, length_x=5.80, width_y=1.80, n_chairs_side=5)
    mg.box(SOUTH_PIER_XS[6] + 0.12, SOUTH_PIER_XS[6] + 0.62, y_in_s + 2.0, y_corr_s - 2.0, Z_L2_FLOOR + EPS, Z_L2_FLOOR + 2.05, "oak")
    mg.draped_flag(x_in_e - 1.85, y_in_s + 1.35, Z_L2_FLOOR + EPS, pole_h=2.70, mat_key="navy_blue", yaw_deg=145.0)

    # --- RECESSED CEILING LED TROFFERS & RADIATORS UNDER SOUTH WINDOWS (ZERO CEILING OVERLAP!) ---
    for z_fl, z_cl in ((Z_L1_FLOOR, Z_L1_CEIL), (Z_L2_FLOOR, Z_L2_CEIL)):
        yc_c = 0.5 * (y_corr_s + y_corr_n)
        for lx in (X0 + 8.0, X0 + 13.5, X0 + 19.0, CX + 6.0, CX + 11.5, CX + 17.0):
            mg.box(lx - 0.55, lx + 0.55, yc_c - 0.22, yc_c + 0.22, z_cl - 0.035, z_cl - EPS, "light_warm")
        for i, (bx0, bx1) in enumerate(SOUTH_BAYS):
            if i == 4:
                continue
            bc = 0.5 * (bx0 + bx1)
            for ly in (y_in_s + 2.4, y_in_s + 6.0):
                mg.box(bc - 0.58, bc + 0.58, ly - 0.26, ly + 0.26, z_cl - 0.035, z_cl - EPS, "light_warm")
            mg.box(bc - 0.95, bc + 0.95, y_in_s + 0.06, y_in_s + 0.26, z_fl + 0.08, z_fl + 0.68, "steel_truss")

    return mg.finalize(col, root)


# ---------------------------------------------------------------------------
# Built-In Native Architectural Interior Lighting (INT-4: well-lit right out of .blend!)
# ---------------------------------------------------------------------------
def build_native_interior_lights(col, root):
    def add_area(name, loc, sx, sy, energy, color=(1.0, 0.95, 0.88), spread_deg=115.0):
        ld = bpy.data.lights.new(name + "_Data", "AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = color
        if hasattr(ld, "spread"):
            ld.spread = math.radians(spread_deg)
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        col.objects.link(lo)
        lo.parent = root
        return lo

    # Drill Hall high-bay banks (6 balanced downward banks -> rich, natural vaulted illumination!)
    for idx, ly in enumerate((-21.0, -9.0, 3.0, 15.0, 27.0, 37.5)):
        add_area(f"Armory_Light_DH_{idx+1}", (CX, ly, 10.3), 24.0, 8.0, 3000.0, (0.98, 0.96, 0.91), 125.0)
    # Mezzanine Balcony wash
    add_area("Armory_Light_Mezzanine", (CX, Y_HH + 2.4, 8.4), 22.0, 2.5, 720.0, (1.0, 0.94, 0.86), 115.0)
    # Headhouse Main Lobby & Level 2 Upper Foyer (balanced so exterior South windows show natural interior depth!)
    add_area("Armory_Light_Lobby_L1", (CX, Y0 + 6.8, Z_L1_CEIL - 0.12), 4.8, 7.2, 280.0, (1.0, 0.93, 0.83), 120.0)
    add_area("Armory_Light_Foyer_L2", (CX, Y0 + 6.8, Z_L2_CEIL - 0.12), 4.8, 7.2, 300.0, (1.0, 0.93, 0.83), 120.0)
    # Corridors, Stairwells, & Classrooms/Offices on both levels
    y_corr_mid = 0.5 * ((Y_HH - 4.40) + (Y_HH - 1.90))
    for lvl, z_l in ((1, Z_L1_CEIL - 0.12), (2, Z_L2_CEIL - 0.12)):
        for side_lbl, lx in (("W", -21.5), ("E", 2.0)):
            add_area(f"Armory_Light_Corr_{side_lbl}_L{lvl}", (lx, y_corr_mid, z_l), 13.0, 1.8, 240.0, (1.0, 0.94, 0.86), 120.0)
        for ri, rx in enumerate((-29.5, -19.8, 0.2, 9.8)):
            add_area(f"Armory_Light_Room_{ri+1}_L{lvl}", (rx, Y0 + 4.8, z_l), 6.0, 5.0, 165.0, (1.0, 0.95, 0.88), 120.0)
    # Stairwell top shaft downlights & Level 1 Restroom lights
    add_area("Armory_Light_Stair_W", (X0 + 2.7, Y_HH - 2.2, Z_L2_CEIL - 0.15), 2.4, 2.4, 340.0, (1.0, 0.95, 0.88), 130.0)
    add_area("Armory_Light_Stair_E", (X1 - 2.7, Y_HH - 2.2, Z_L2_CEIL - 0.15), 2.4, 2.4, 340.0, (1.0, 0.95, 0.88), 130.0)
    add_area("Armory_Light_Restroom_W", (-21.5, Y_HH - 0.95, Z_L1_CEIL - 0.12), 11.0, 1.2, 200.0, (1.0, 0.96, 0.90), 120.0)
    add_area("Armory_Light_Restroom_E", (2.0, Y_HH - 0.95, Z_L1_CEIL - 0.12), 11.0, 1.2, 200.0, (1.0, 0.96, 0.90), 120.0)


# ---------------------------------------------------------------------------
# Main Build, Export, and Verification Routine
# ---------------------------------------------------------------------------
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME

    col = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(f"AssetRoot_{BUILDING_ID}", None)
    root.empty_display_type = "PLAIN_AXES"
    col.objects.link(root)

    mats = build_materials()

    build_exterior_headhouse(mats, col, root)
    build_exterior_drill_hall(mats, col, root)
    build_interior_drill_hall(mats, col, root)
    build_interior_headhouse(mats, col, root)
    build_native_interior_lights(col, root)

    col["building_id"] = BUILDING_ID
    col["building_name"] = "Armory (AR)"
    col["address"] = "812 Third Street, West Lafayette, IN 47907"
    col["architect"] = "Robert Frost Daggett (1918; 1928 roof monitor rebuild)"
    col["second_pass_builder"] = "modular/buildings/build_armory_second_pass.py"
    col["gis_bounds_local_m"] = json.dumps([[X0, X1], [Y0, Y1]])
    col["interior_included"] = True

    bpy.ops.file.pack_all()
    out_path = os.path.abspath(ASSET_REL)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_path, compress=True)

    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_faces = 0
    mesh_count = 0
    light_count = 0
    for ob in col.all_objects:
        if ob.type == "MESH":
            mesh_count += 1
            total_verts += len(ob.data.vertices)
            total_faces += len(ob.data.polygons)
            oe = ob.evaluated_get(dg)
            for c in oe.bound_box:
                w = oe.matrix_world @ Vector(c)
                mn = Vector(map(min, mn, w))
                mx = Vector(map(max, mx, w))
        elif ob.type == "LIGHT":
            light_count += 1

    h = hashlib.sha256()
    with open(out_path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)

    report = {
        "asset": ASSET_REL,
        "sha256": h.hexdigest(),
        "scene": scene.name,
        "collection": col.name,
        "object_count": len(col.all_objects),
        "mesh_count": mesh_count,
        "light_count": light_count,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "bounds_min": [round(v, 4) for v in mn],
        "bounds_max": [round(v, 4) for v in mx],
        "size_m": [round(v, 4) for v in (mx - mn)],
        "gis_target_size_m": [round(W, 4), round(L, 4)],
        "external_libraries": [lib.filepath for lib in bpy.data.libraries],
        "unpacked_images": [img.name for img in bpy.data.images if not img.packed_file],
    }
    print("BUILD_REPORT:", json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
