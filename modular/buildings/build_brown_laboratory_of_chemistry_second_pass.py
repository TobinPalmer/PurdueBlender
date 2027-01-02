"""
Reproducible Second-Pass Builder for Herbert C. Brown Laboratory of Chemistry (BRWN)
====================================================================================
Building ID: brown_laboratory_of_chemistry | Rank: 23 | GIS FID: 247
Asset:       modular/buildings/brown_laboratory_of_chemistry.blend
Collection:  Asset_brown_laboratory_of_chemistry
Scene:       Building_brown_laboratory_of_chemistry
Architect:   Scholer Corporation (Walter Scholer & Associates), 1970-1973

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
      --python modular/buildings/build_brown_laboratory_of_chemistry_second_pass.py < /dev/null

Verified real-world architecture (multi-viewpoint GSV + Esri World Imagery + Purdue Chemistry
official photos + 6 official Purdue Chemistry floor plans):
  - Exact GIS FID 247 local footprint rotated +0.49207 deg CCW around origin (145.5986824, -90.6512413)
  - 5 above-grade stories seated cleanly at Z = 0.00 m (FL_H = 3.85 m, Main Roof = 19.25 m,
    Vertical-jointed Precast Parapet = 20.80 m, Sculpted Concrete Pier Crowns = 22.25 m,
    Central Raised Mechanical Penthouse = 23.60 m)
  - 10 sculpted twin-cheek central-spine precast concrete exhaust piers (5 North + 5 South)
  - 6 main lab bays x 4 continuous 5-story vertical dark-bronze window/spandrel ribbons on N & S
  - Symmetric Brutalist precast concrete North & South Main Entrance Porticos (4 concave-fluted piers,
    3 open entry bays, flanking 5-slot vertical concrete arcade screens, white cylindrical pier sconces)
  - West Wetherill Bridge Connector on Floors 2-4 ONLY (pale precast concrete vertical-fin curtain wall
    with 8 west + 3 east vertical slots) over open Ground-floor pedestrian breezeway on 4 concrete pilotis
  - East Stairwell/Lab Wing with 3 east + 2 north + 2 south vertical window slots, East ground entrance
    canopy/vestibule, and low brick cryogen tank enclosure
  - 8 symmetric rooftop fume-hood exhaust fan houses (4 N-S pairs) with 48 vertical stainless stacks
  - Complete walkable 5-floor interior traced from brwn-1..brwn-5 official Purdue Chemistry floor plans:
    double-loaded spine corridors, 3 open-shaft switchback stairwells (H/J/K) with zero slab clipping,
    3 elevators (E/F/G), finished restrooms (43/45), Nobel Laureate Herbert C. Brown lobby showcase,
    Floor 2 Main Office/Procurement/Copy Center in bridge, Floor 3 Bruker Ascend 500 NMR Instrument
    Facility + Simpson Laser Lab + Analytical Teaching Labs, Floor 4 Bridge Conference Room 4100 +
    Organic Offices + Science IT, Floor 5 Inorganic Conference + Research Labs, all with fume hoods,
    epoxy island benches, reagent racks, glassware, stools, ergonomic chairs, & native Cycles lighting.
"""

import os
import math
import json
import hashlib
import bpy
import bmesh
from mathutils import Vector, Matrix

# ---------------------------------------------------------------------------
# Constants & Exact GIS FID 247 Architectural Frame (Local Meters)
# ---------------------------------------------------------------------------
BUILDING_ID = "brown_laboratory_of_chemistry"
SCENE_NAME = f"Building_{BUILDING_ID}"
COLLECTION_NAME = f"Asset_{BUILDING_ID}"
ASSET_REL = f"modular/buildings/{BUILDING_ID}.blend"

ORIGIN_XY = (145.5986824, -90.6512413)
ROT_DEG = 0.49207
ROT_RAD = math.radians(ROT_DEG)
COS_R = math.cos(ROT_RAD)
SIN_R = math.sin(ROT_RAD)

# Building-aligned (u, v) coordinates (derived directly from GIS FID 247 56-vertex ring)
U_BR_W = -56.08       # West face of Wetherill Bridge Connector
U_WS_W = -37.06       # West face of West Stairwell Step-In / East end of Bridge
U_MAIN_W = -32.92     # West end of Main 6-bay Lab Block
U_MAIN_E = +48.80     # East end of Main 6-bay Lab Block
U_ES_E = +56.05       # East face of East Stairwell/Lab Wing

V_BR_S, V_BR_N = -8.28, +8.27
V_WS_S, V_WS_N = -9.23, +9.11
V_MAIN_S, V_MAIN_N = -16.45, +16.35
V_ES_S, V_ES_N = -9.14, +9.19

T_EXT = 0.42          # Exterior masonry / concrete wall thickness
T_INT = 0.16          # Interior partition wall thickness
EPS = 0.005           # Strict coplanar separation (5 mm -> ZERO Z-fighting!)

# 5 Projecting Precast Concrete Exhaust Piers (both North & South)
PIERS_U = [
    (-19.40, -16.33),  # Pier 1
    (-6.52,  -3.38),   # Pier 2
    (+6.45,  +9.66),   # Pier 3
    (+19.45, +22.64),  # Pier 4
    (+32.35, +35.67),  # Pier 5
]
# 6 Main Laboratory Bays between/outside piers
BAYS_U = [
    (U_MAIN_W, PIERS_U[0][0]),      # Bay 1: -32.92 .. -19.40 (13.52 m)
    (PIERS_U[0][1], PIERS_U[1][0]), # Bay 2: -16.33 ..  -6.52 ( 9.81 m)
    (PIERS_U[1][1], PIERS_U[2][0]), # Bay 3:  -3.38 ..  +6.45 ( 9.83 m)
    (PIERS_U[2][1], PIERS_U[3][0]), # Bay 4:  +9.66 .. +19.45 ( 9.79 m)
    (PIERS_U[3][1], PIERS_U[4][0]), # Bay 5: +22.64 .. +32.35 ( 9.71 m)
    (PIERS_U[4][1], U_MAIN_E),      # Bay 6: +35.67 .. +48.80 (13.13 m)
]

# Vertical Floor Elevations (5 occupied above-grade floors, FL_H = 3.85 m -> 19.25 m roof)
FL_H = 3.85
SLAB_T = 0.28
CEIL_H = 3.05         # Acoustic drop ceiling height above finished floor (plenum 3.05..3.57)
FLOOR_ZS = [i * FL_H for i in range(5)]  # [0.00, 3.85, 7.70, 11.55, 15.40]
Z_ROOF = 5 * FL_H                        # 19.25 m
Z_PARAPET = 20.80                        # 1.55 m vertical-panelled precast parapet fascia
Z_PIER_SH = 21.95                        # Concrete exhaust pier shoulder top
Z_PIER_CR = 22.25                        # Concrete exhaust pier central spine crown
Z_PENT_TOP = 23.60                       # Central raised mechanical penthouse roof
Z_BR_ROOF = 4 * FL_H                     # 15.40 m (Floors 2, 3, 4 bridge top)
Z_BR_PARA = 16.45                        # Bridge precast parapet top

# Spine Corridor & Stairwell Bounds (aligned with official brwn-1..5 plans)
V_CORR_S = -1.55
V_CORR_N = +1.55
ST_W_U0, ST_W_U1 = U_WS_W + T_EXT, U_MAIN_W + 0.05   # West Stairwell H (-36.64 .. -32.87)
ST_W_V0, ST_W_V1 = V_WS_S + T_EXT, V_CORR_S - 0.08   # South half of West wing (-8.81 .. -1.63)
ST_C_U0, ST_C_U1 = +2.35, +5.15                      # Center Stairwell J (+2.35 .. +5.15)
ST_C_V0, ST_C_V1 = -6.20, V_CORR_S - 0.08            # Directly south of corridor (-6.20 .. -1.63)
ST_E_U0, ST_E_U1 = +51.90, U_ES_E - T_EXT            # East Stairwell K (+51.90 .. +55.63)
ST_E_V0, ST_E_V1 = V_ES_S + T_EXT, V_CORR_S - 0.08   # South half of East wing (-8.72 .. -1.63)


def uv_to_xy(u: float, v: float):
    return (u * COS_R - v * SIN_R, u * SIN_R + v * COS_R)


# ---------------------------------------------------------------------------
# Portable Procedural PBR Materials (100% Image-Free, Physically Grounded)
# ---------------------------------------------------------------------------
def _bsdf(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf is None:
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return nt, bsdf


def make_plain_mat(name, rgb, rough=0.65, metal=0.0):
    m = bpy.data.materials.new(name)
    _, p = _bsdf(m)
    p.inputs["Base Color"].default_value = (*rgb, 1.0)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*rgb, 1.0)
    return m


def make_emissive_mat(name, rgb, strength=4.5):
    m = bpy.data.materials.new(name)
    _, p = _bsdf(m)
    p.inputs["Base Color"].default_value = (*rgb, 1.0)
    p.inputs["Emission Color"].default_value = (*rgb, 1.0)
    p.inputs["Emission Strength"].default_value = strength
    m.diffuse_color = (*rgb, 1.0)
    return m


def make_brick_mat(name, c1=(0.31, 0.115, 0.072), c2=(0.22, 0.078, 0.048),
                   mortar=(0.44, 0.41, 0.37), rough=0.84, bump=0.16):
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
    bt.inputs["Mortar Smooth"].default_value = 0.30
    bt.inputs["Color1"].default_value = (*c1, 1.0)
    bt.inputs["Color2"].default_value = (*c2, 1.0)
    bt.inputs["Mortar"].default_value = (*mortar, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.32
    noise.inputs["Detail"].default_value = 5.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.78, 0.74, 0.70, 1.0)
    ramp.color_ramp.elements[1].position = 0.80
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.22
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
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


def make_precast_concrete_mat(name, base=(0.68, 0.67, 0.63), dark=(0.56, 0.55, 0.52), rough=0.78):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.6
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.65
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (*dark, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (*base, 1.0)
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.09
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(noise.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    m.diffuse_color = (*base, 1.0)
    return m


def make_cmu_wall_mat(name, base=(0.82, 0.79, 0.73)):
    """Painted light-cream CMU concrete block interior walls grounded in Purdue Chemistry lab photos."""
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = 0.74
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.40
    bt.inputs["Row Height"].default_value = 0.20
    bt.inputs["Mortar Size"].default_value = 0.009
    bt.inputs["Mortar Smooth"].default_value = 0.55
    bt.inputs["Color1"].default_value = (*base, 1.0)
    bt.inputs["Color2"].default_value = (base[0] * 0.96, base[1] * 0.96, base[2] * 0.96, 1.0)
    bt.inputs["Mortar"].default_value = (base[0] * 0.85, base[1] * 0.85, base[2] * 0.85, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.05
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    m.diffuse_color = (*base, 1.0)
    return m


def make_terrazzo_mat(name, base=(0.76, 0.74, 0.69), fleck=(0.48, 0.45, 0.40), rough=0.28):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 26.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*fleck, 1.0)
    e1 = ramp.color_ramp.elements.new(0.26)
    e1.color = (*base, 1.0)
    ramp.color_ramp.elements[2].position = 1.0
    ramp.color_ramp.elements[2].color = (min(1.0, base[0] + 0.07), min(1.0, base[1] + 0.07), min(1.0, base[2] + 0.06), 1.0)
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    m.diffuse_color = (*base, 1.0)
    return m


def make_lab_tile_mat(name, base=(0.56, 0.46, 0.38), rough=0.34):
    """Warm speckled VCT / chemical-resistant lab floor tile grounded in Purdue NMR facility photo."""
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.45
    bt.inputs["Row Height"].default_value = 0.45
    bt.inputs["Mortar Size"].default_value = 0.006
    bt.inputs["Color1"].default_value = (*base, 1.0)
    bt.inputs["Color2"].default_value = (base[0] * 0.93, base[1] * 0.93, base[2] * 0.93, 1.0)
    bt.inputs["Mortar"].default_value = (base[0] * 0.72, base[1] * 0.72, base[2] * 0.72, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    m.diffuse_color = (*base, 1.0)
    return m


def make_arch_glass_mat(name, tint=(0.84, 0.90, 0.94), alpha=0.16, rough=0.04):
    """Architectural daylight-transmitting glass: capped LayerWeight Facing reflection (max 18%)
    and 100% transparent backfaces -> ZERO Total Internal Reflection at grazing angles!"""
    m = bpy.data.materials.new(name)
    nt, _ = _bsdf(m)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (*tint, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (0.88, 0.93, 0.98, 1.0)
    glossy.inputs["Roughness"].default_value = rough
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.25
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = 0.04
    mr.inputs["To Max"].default_value = alpha
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    lp = nt.nodes.new("ShaderNodeLightPath")
    math_or = nt.nodes.new("ShaderNodeMath")
    math_or.operation = "MAXIMUM"
    mix_cam = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix_sh.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], math_or.inputs[0])
    nt.links.new(geom.outputs["Backfacing"], math_or.inputs[1])
    nt.links.new(math_or.outputs["Value"], mix_cam.inputs["Fac"])
    nt.links.new(mix_sh.outputs["Shader"], mix_cam.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_cam.inputs[2])
    nt.links.new(mix_cam.outputs["Shader"], out.inputs["Surface"])
    m.diffuse_color = (0.14, 0.24, 0.30, 0.35)
    return m


def make_lab_glassware_mat(name, tint=(0.76, 0.88, 0.96), spec_tint=(0.94, 0.98, 1.0)):
    """Translucent scientific borosilicate glass for Erlenmeyer flasks, beakers, & reagent bottles."""
    m = bpy.data.materials.new(name)
    nt, _ = _bsdf(m)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (*tint, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (*spec_tint, 1.0)
    glossy.inputs["Roughness"].default_value = 0.05
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.32
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["To Min"].default_value = 0.14
    mr.inputs["To Max"].default_value = 0.65
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix_cam = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix_sh.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_cam.inputs["Fac"])
    nt.links.new(mix_sh.outputs["Shader"], mix_cam.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_cam.inputs[2])
    nt.links.new(mix_cam.outputs["Shader"], out.inputs["Surface"])
    m.diffuse_color = (*tint, 0.5)
    return m


def make_acoustic_ceiling_mat(name, tile_rgb=(0.90, 0.89, 0.86), grid_rgb=(0.68, 0.68, 0.66)):
    """2x4 ft (0.61 m x 1.22 m) recessed acoustic T-bar ceiling tile grid using UV coordinates."""
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = 0.85
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 1.22
    bt.inputs["Row Height"].default_value = 0.61
    bt.inputs["Mortar Size"].default_value = 0.022
    bt.inputs["Mortar Smooth"].default_value = 0.12
    bt.inputs["Color1"].default_value = (*tile_rgb, 1.0)
    bt.inputs["Color2"].default_value = (tile_rgb[0] * 0.97, tile_rgb[1] * 0.97, tile_rgb[2] * 0.97, 1.0)
    bt.inputs["Mortar"].default_value = (*grid_rgb, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.08
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    m.diffuse_color = (*tile_rgb, 1.0)
    return m


def make_breadboard_mat(name):
    """Brushed stainless optical breadboard with dark tapped-hole 5 cm matrix pattern."""
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = 0.28
    p.inputs["Metallic"].default_value = 0.86
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 18.0
    vor.inputs["Randomness"].default_value = 0.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.14
    ramp.color_ramp.elements[0].color = (0.12, 0.13, 0.14, 1.0)
    ramp.color_ramp.elements[1].position = 0.22
    ramp.color_ramp.elements[1].color = (0.74, 0.76, 0.78, 1.0)
    nt.links.new(tc.outputs["UV"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    m.diffuse_color = (0.72, 0.74, 0.76, 1.0)
    return m


def make_nmr_screen_mat(name):
    """Procedural Bruker TopSpin NMR spectrum display (navy header, grid, sharp blue/cyan peaks)."""
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = 0.15
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 9.0
    wave.inputs["Distortion"].default_value = 4.5
    wave.inputs["Detail"].default_value = 4.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.12
    ramp.color_ramp.elements[0].color = (0.04, 0.14, 0.34, 1.0)
    e1 = ramp.color_ramp.elements.new(0.32)
    e1.color = (0.12, 0.44, 0.72, 1.0)
    e2 = ramp.color_ramp.elements.new(0.45)
    e2.color = (0.82, 0.88, 0.93, 1.0)
    ramp.color_ramp.elements[3].position = 0.92
    ramp.color_ramp.elements[3].color = (0.10, 0.22, 0.44, 1.0)
    nt.links.new(tc.outputs["UV"], wave.inputs["Vector"])
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 0.65
    m.diffuse_color = (0.20, 0.40, 0.62, 1.0)
    return m


def make_office_screen_mat(name):
    """Subtle realistic dark-mode / scientific desktop workstation screen (not a blank white slab!)."""
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = 0.12
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 4.5
    bt.inputs["Brick Width"].default_value = 0.6
    bt.inputs["Row Height"].default_value = 0.18
    bt.inputs["Mortar Size"].default_value = 0.03
    bt.inputs["Color1"].default_value = (0.14, 0.24, 0.38, 1.0)
    bt.inputs["Color2"].default_value = (0.22, 0.36, 0.52, 1.0)
    bt.inputs["Mortar"].default_value = (0.06, 0.10, 0.16, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(bt.outputs["Color"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 0.45
    m.diffuse_color = (0.16, 0.28, 0.42, 1.0)
    return m


def make_spandrel_glass_mat(name):
    """Dark bronze-charcoal reflective opaque spandrel glass matching Brown's vertical ribbons."""
    m = bpy.data.materials.new(name)
    _, p = _bsdf(m)
    p.inputs["Base Color"].default_value = (0.045, 0.052, 0.062, 1.0)
    p.inputs["Roughness"].default_value = 0.08
    p.inputs["Metallic"].default_value = 0.18
    if "Coat Weight" in p.inputs:
        p.inputs["Coat Weight"].default_value = 0.85
        p.inputs["Coat Roughness"].default_value = 0.04
    m.diffuse_color = (0.05, 0.06, 0.07, 1.0)
    return m


def make_roof_gravel_mat(name):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = 0.92
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.4
    noise.inputs["Detail"].default_value = 8.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.34, 0.34, 0.33, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.48, 0.48, 0.46, 1.0)
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    m.diffuse_color = (0.42, 0.42, 0.40, 1.0)
    return m


def build_materials():
    return {
        "brick": make_brick_mat("BRWN_Brick_Exterior"),
        "precast": make_precast_concrete_mat("BRWN_Precast_Concrete"),
        "precast_light": make_precast_concrete_mat("BRWN_Precast_Light", base=(0.74, 0.73, 0.69), dark=(0.64, 0.63, 0.59), rough=0.72),
        "concrete_dark": make_precast_concrete_mat("BRWN_Concrete_Base", base=(0.48, 0.47, 0.45), dark=(0.38, 0.37, 0.35), rough=0.85),
        "bronze": make_plain_mat("BRWN_Dark_Bronze", (0.08, 0.072, 0.065), rough=0.34, metal=0.72),
        "glass": make_arch_glass_mat("BRWN_Vision_Glass", tint=(0.82, 0.88, 0.92), alpha=0.18),
        "glass_clear": make_arch_glass_mat("BRWN_Interior_Glass", tint=(0.90, 0.94, 0.96), alpha=0.12),
        "spandrel": make_spandrel_glass_mat("BRWN_Spandrel_Glass"),
        "roof_gravel": make_roof_gravel_mat("BRWN_Roof_Gravel"),
        "roof_pad": make_plain_mat("BRWN_Roof_WalkPad", (0.20, 0.21, 0.22), rough=0.86),
        "metal_roof": make_plain_mat("BRWN_Mechanical_Metal", (0.52, 0.54, 0.56), rough=0.44, metal=0.62),
        "stainless": make_plain_mat("BRWN_Stainless_Steel", (0.76, 0.78, 0.80), rough=0.24, metal=0.90),
        "breadboard": make_breadboard_mat("BRWN_Optical_Breadboard"),
        "cryo_white": make_plain_mat("BRWN_CryoTank_White", (0.88, 0.88, 0.86), rough=0.34, metal=0.15),
        "cmu_wall": make_cmu_wall_mat("BRWN_Int_CMU_Wall"),
        "plaster": make_plain_mat("BRWN_Int_Plaster", (0.86, 0.84, 0.80), rough=0.76),
        "ceiling": make_acoustic_ceiling_mat("BRWN_Acoustic_Ceiling"),
        "baseboard": make_plain_mat("BRWN_Rubber_Baseboard", (0.10, 0.10, 0.105), rough=0.52),
        "terrazzo": make_terrazzo_mat("BRWN_Corridor_Terrazzo"),
        "lab_tile": make_lab_tile_mat("BRWN_Lab_Floor_Tile", base=(0.56, 0.49, 0.42)),
        "nmr_tile": make_lab_tile_mat("BRWN_NMR_Floor_Tile", base=(0.48, 0.36, 0.28), rough=0.26),
        "restroom_tile": make_lab_tile_mat("BRWN_Restroom_Tile", base=(0.74, 0.75, 0.74), rough=0.28),
        "carpet_office": make_plain_mat("BRWN_Office_Carpet", (0.22, 0.26, 0.32), rough=0.92),
        "epoxy_black": make_plain_mat("BRWN_Lab_Epoxy_Black", (0.06, 0.065, 0.07), rough=0.22),
        "oak_casework": make_plain_mat("BRWN_Lab_Oak_Casework", (0.44, 0.28, 0.14), rough=0.40),
        "oak_panel": make_plain_mat("BRWN_Lab_Oak_Panel", (0.37, 0.23, 0.11), rough=0.42),
        "dark_oak": make_plain_mat("BRWN_Dark_Oak_Door", (0.26, 0.14, 0.07), rough=0.38),
        "steel_cabinet": make_plain_mat("BRWN_Lab_Steel_Cabinet", (0.56, 0.59, 0.61), rough=0.42, metal=0.45),
        "hood_cream": make_plain_mat("BRWN_FumeHood_Body", (0.84, 0.82, 0.78), rough=0.36, metal=0.20),
        "nmr_cream": make_plain_mat("BRWN_NMR_Cryostat_Cream", (0.88, 0.86, 0.80), rough=0.26, metal=0.12),
        "safety_yellow": make_plain_mat("BRWN_Safety_Yellow", (0.84, 0.64, 0.06), rough=0.36),
        "safety_blue": make_plain_mat("BRWN_Safety_Blue", (0.08, 0.24, 0.56), rough=0.38),
        "safety_red": make_plain_mat("BRWN_Safety_Red", (0.72, 0.08, 0.08), rough=0.36),
        "safety_green": make_plain_mat("BRWN_Safety_Green", (0.08, 0.46, 0.18), rough=0.34),
        "purdue_gold": make_plain_mat("BRWN_Purdue_Gold", (0.78, 0.61, 0.22), rough=0.25, metal=0.78),
        "black_iron": make_plain_mat("BRWN_Black_Iron", (0.06, 0.06, 0.065), rough=0.42, metal=0.75),
        "chair_fabric": make_plain_mat("BRWN_Chair_Fabric", (0.18, 0.20, 0.23), rough=0.78),
        "leather": make_plain_mat("BRWN_Chair_Leather", (0.16, 0.15, 0.16), rough=0.44),
        "whiteboard": make_plain_mat("BRWN_Whiteboard", (0.94, 0.95, 0.96), rough=0.14),
        "screen_ui": make_office_screen_mat("BRWN_Instrument_Screen"),
        "screen_nmr": make_nmr_screen_mat("BRWN_NMR_Spectrum_UI"),
        "laser_beam": make_emissive_mat("BRWN_Laser_Beam_532nm", (0.12, 0.96, 0.36), strength=7.0),
        "light_troffer": make_emissive_mat("BRWN_Light_Troffer", (1.0, 0.96, 0.88), strength=4.2),
        "light_sconce": make_emissive_mat("BRWN_Exterior_Sconce", (0.98, 0.95, 0.88), strength=2.2),
        "light_soffit": make_emissive_mat("BRWN_Bridge_Soffit_Light", (1.0, 0.94, 0.82), strength=1.5),
        "exit_sign": make_emissive_mat("BRWN_Exit_Sign_Red", (0.96, 0.12, 0.08), strength=5.5),
        "glassware_clear": make_lab_glassware_mat("BRWN_Glassware_Clear", tint=(0.86, 0.92, 0.96)),
        "glassware_blue": make_lab_glassware_mat("BRWN_Glassware_Reagent", tint=(0.45, 0.72, 0.92)),
        "glassware_amber": make_lab_glassware_mat("BRWN_Glassware_Amber", tint=(0.78, 0.44, 0.16)),
        "glassware_green": make_lab_glassware_mat("BRWN_Glassware_Green", tint=(0.38, 0.80, 0.56)),
    }


# ---------------------------------------------------------------------------
# Fast BMesh Helper Operating Directly in Building-Aligned (u, v, z) Frame!
# ---------------------------------------------------------------------------
class MeshGroup:
    def __init__(self, name: str, mats: dict):
        self.name = name
        self.mats = mats
        self.bm = bmesh.new()
        self.mat_list = []
        self.mat_idx = {}

    def mi(self, key: str) -> int:
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_list)
            self.mat_list.append(self.mats[key])
        return self.mat_idx[key]

    def _v(self, u: float, v: float, z: float):
        x, y = uv_to_xy(u, v)
        return self.bm.verts.new((x, y, z))

    def box(self, u0, u1, v0, v1, z0, z1, mat_key):
        if u1 - u0 < 1e-5 or v1 - v0 < 1e-5 or z1 - z0 < 1e-5:
            return
        m = self.mi(mat_key)
        vs = [
            self._v(u0, v0, z0), self._v(u1, v0, z0), self._v(u1, v1, z0), self._v(u0, v1, z0),
            self._v(u0, v0, z1), self._v(u1, v0, z1), self._v(u1, v1, z1), self._v(u0, v1, z1),
        ]
        faces = [
            (0, 3, 2, 1), (4, 5, 6, 7),
            (0, 1, 5, 4), (2, 3, 7, 6),
            (0, 4, 7, 3), (1, 2, 6, 5),
        ]
        for idxs in faces:
            try:
                f = self.bm.faces.new([vs[i] for i in idxs])
                f.material_index = m
            except ValueError:
                pass

    def cyl(self, uc, vc, z0, z1, r, segs=24, mat_key="stainless", r_top=None, smooth=True):
        rt = r if r_top is None else r_top
        if z1 - z0 < 1e-5:
            return
        m = self.mi(mat_key)
        bot = [self._v(uc + r * math.cos(2 * math.pi * k / segs),
                       vc + r * math.sin(2 * math.pi * k / segs), z0) for k in range(segs)]
        top = [self._v(uc + rt * math.cos(2 * math.pi * k / segs),
                       vc + rt * math.sin(2 * math.pi * k / segs), z1) for k in range(segs)]
        try:
            f0 = self.bm.faces.new(list(reversed(bot)))
            f0.material_index = m
        except ValueError:
            pass
        try:
            f1 = self.bm.faces.new(top)
            f1.material_index = m
        except ValueError:
            pass
        for k in range(segs):
            kn = (k + 1) % segs
            try:
                fs = self.bm.faces.new([bot[k], bot[kn], top[kn], top[k]])
                fs.material_index = m
                fs.smooth = smooth
            except ValueError:
                pass

    def sphere(self, uc, vc, zc, r, segs=12, rings=8, mat_key="purdue_gold"):
        x, y = uv_to_xy(uc, vc)
        m = self.mi(mat_key)
        ret = bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=r,
                                        matrix=Matrix.Translation((x, y, zc)))
        vset = set(ret["verts"])
        for f in self.bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = m
                f.smooth = True

    def cyl_u(self, u0, u1, vc, zc, r, segs=24, mat_key="cryo_white", domed=True):
        """Horizontal cylinder along building U-axis with optional rounded dished ends (for LN2 tank)."""
        if u1 - u0 < 1e-4:
            return
        m = self.mi(mat_key)
        rings_u = [u0, u1]
        rings_r = [r, r]
        if domed:
            dr = min(0.45 * r, 0.25 * (u1 - u0))
            rings_u = [u0 - dr, u0 - 0.65 * dr, u0, u1, u1 + 0.65 * dr, u1 + dr]
            rings_r = [0.18 * r, 0.76 * r, r, r, 0.76 * r, 0.18 * r]
        rings = []
        for ru, rr in zip(rings_u, rings_r):
            rings.append([
                self._v(ru, vc + rr * math.cos(2 * math.pi * k / segs),
                        zc + rr * math.sin(2 * math.pi * k / segs))
                for k in range(segs)
            ])
        for ri in range(len(rings) - 1):
            a, b = rings[ri], rings[ri + 1]
            for k in range(segs):
                kn = (k + 1) % segs
                try:
                    fs = self.bm.faces.new([a[k], b[k], b[kn], a[kn]])
                    fs.material_index = m
                    fs.smooth = True
                except ValueError:
                    pass
        for cap_ring, rev in ((rings[0], True), (rings[-1], False)):
            try:
                fc = self.bm.faces.new(list(reversed(cap_ring)) if rev else cap_ring)
                fc.material_index = m
            except ValueError:
                pass

    def stair_flight(self, u0, u1, v_start, v_end, z_start, z_end, n_steps=9, waist=0.22, mat_key="terrazzo"):
        """Monolithic smooth-soffit concrete stair flight along V (zero sawtooth underside gaps!)."""
        m = self.mi(mat_key)
        dv = (v_end - v_start) / n_steps
        dz = (z_end - z_start) / n_steps
        # Build closed 2D profile in (v, z) extruded from u0 to u1:
        # Top profile steps up from (v_start, z_start) -> (v_end, z_end),
        # bottom profile returns along ONE smooth straight sloped soffit line!
        prof = []
        for s in range(n_steps):
            vs = v_start + s * dv
            ve = v_start + (s + 1) * dv
            zb = z_start + s * dz
            zt = z_start + (s + 1) * dz
            prof.append((vs, zb))
            prof.append((vs, zt))
            if s == n_steps - 1:
                prof.append((ve, zt))
        # Smooth sloped underside soffit connecting top landing underside cleanly to bottom landing underside!
        prof.append((v_end, max(0.008, z_end - waist)))
        prof.append((v_start, max(0.008, z_start - waist)))
        # Ensure consistent counter-clockwise winding in (v, z)
        area2 = sum(prof[i][0] * prof[(i + 1) % len(prof)][1] - prof[(i + 1) % len(prof)][0] * prof[i][1]
                    for i in range(len(prof)))
        if area2 < 0:
            prof.reverse()
        v_left = [self._v(u0, pv, pz) for pv, pz in prof]
        v_right = [self._v(u1, pv, pz) for pv, pz in prof]
        # Side cheeks (smooth solid stringers!)
        try:
            f_l = self.bm.faces.new(list(reversed(v_left)))
            f_l.material_index = m
        except ValueError:
            pass
        try:
            f_r = self.bm.faces.new(v_right)
            f_r.material_index = m
        except ValueError:
            pass
        n = len(prof)
        for i in range(n):
            inext = (i + 1) % n
            try:
                fs = self.bm.faces.new([v_left[i], v_left[inext], v_right[inext], v_right[i]])
                fs.material_index = m
            except ValueError:
                pass
        # Dark non-slip tread nosing strips on each step
        for s in range(n_steps):
            vs = v_start + s * dv
            zt = z_start + (s + 1) * dz
            ns_a = min(vs, vs + 0.045 * (1.0 if dv > 0 else -1.0))
            ns_b = max(vs, vs + 0.045 * (1.0 if dv > 0 else -1.0))
            self.box(u0 + 0.02, u1 - 0.02, ns_a, ns_b, zt + 0.002, zt + 0.008, "black_iron")

    def beam(self, p0_uvz, p1_uvz, width, height, mat_key, trim_ends=0.0):
        a = Vector(p0_uvz)
        b = Vector(p1_uvz)
        d = b - a
        ln = d.length
        if ln < 1e-4 + 2.0 * trim_ends:
            return
        dn = d / ln
        a = a + dn * trim_ends
        b = b - dn * trim_ends
        up = Vector((0, 0, 1)) if abs(dn.z) < 0.92 else Vector((1, 0, 0))
        side = dn.cross(up).normalized()
        up2 = side.cross(dn).normalized()
        hw, hh = 0.5 * width, 0.5 * height
        c0 = [a - side * hw - up2 * hh, a + side * hw - up2 * hh,
              a + side * hw + up2 * hh, a - side * hw + up2 * hh]
        c1 = [b - side * hw - up2 * hh, b + side * hw - up2 * hh,
              b + side * hw + up2 * hh, b - side * hw + up2 * hh]
        vs = [self._v(p.x, p.y, p.z) for p in (c0 + c1)]
        m = self.mi(mat_key)
        for idxs in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)):
            try:
                f = self.bm.faces.new([vs[i] for i in idxs])
                f.material_index = m
            except ValueError:
                pass

    def finalize(self, col, root):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        uv_layer = self.bm.loops.layers.uv.verify()
        for f in self.bm.faces:
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for loop in f.loops:
                co = loop.vert.co
                # Rotate back into building (u, v) for crisp orthogonal brick/CMU UVs!
                u = co.x * COS_R + co.y * SIN_R
                v = -co.x * SIN_R + co.y * COS_R
                if az >= ax and az >= ay:
                    loop[uv_layer].uv = (u, v)
                elif ax >= ay:
                    loop[uv_layer].uv = (v, co.z)
                else:
                    loop[uv_layer].uv = (u, co.z)
        me = bpy.data.meshes.new(self.name + "_Mesh")
        self.bm.to_mesh(me)
        self.bm.free()
        for mat in self.mat_list:
            me.materials.append(mat)
        ob = bpy.data.objects.new(self.name, me)
        col.objects.link(ob)
        ob.parent = root
        return ob


# ---------------------------------------------------------------------------
# Reusable Architectural Building-Block Helpers (Punched Walls & Ribbons)
# ---------------------------------------------------------------------------
def add_punched_wall_v(mg: MeshGroup, u0, u1, v_out, v_in, z0, z1, openings, mat_ext, mat_int=None, inset_int_ends=0.0):
    """Punched E-W wall with optional split exterior/interior finish.
    inset_int_ends trims inner CMU strictly inside exterior corners; +/-4 mm Z-offset eliminates brick-vs-CMU coplanars."""
    va, vb = min(v_out, v_in), max(v_out, v_in)
    us = sorted(set([u0, u1] + [x for o in openings for x in (o[0], o[1]) if u0 < x < u1]))
    zs = sorted(set([z0, z1] + [x for o in openings for x in (o[2], o[3]) if z0 < x < z1]))
    split = mat_int is not None and mat_int != mat_ext
    vm = v_out + (0.65 * (v_in - v_out)) if split else v_in
    for i in range(len(us) - 1):
        ua, ub = us[i], us[i + 1]
        uc = 0.5 * (ua + ub)
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            zc = 0.5 * (za + zb)
            if not any(o[0] <= uc <= o[1] and o[2] <= zc <= o[3] for o in openings):
                if not split:
                    mg.box(ua, ub, va, vb, za, zb, mat_ext)
                else:
                    iu0 = max(ua + 0.004, u0 + inset_int_ends)
                    iu1 = min(ub - 0.004, u1 - inset_int_ends)
                    iza = za + 0.004 if (zb - za) > 0.02 else za
                    izb = zb - 0.004 if (zb - za) > 0.02 else zb
                    if v_in > v_out:
                        mg.box(ua, ub, v_out, vm - EPS, za, zb, mat_ext)
                        if iu1 > iu0 + 0.01 and izb > iza + 0.005:
                            mg.box(iu0, iu1, vm, v_in, iza, izb, mat_int)
                    else:
                        mg.box(ua, ub, vm + EPS, v_out, za, zb, mat_ext)
                        if iu1 > iu0 + 0.01 and izb > iza + 0.005:
                            mg.box(iu0, iu1, v_in, vm, iza, izb, mat_int)


def add_punched_wall_u(mg: MeshGroup, v0, v1, u_out, u_in, z0, z1, openings, mat_ext, mat_int=None):
    """Punched N-S wall with optional split exterior/interior finish (+/-4 mm separation -> zero coplanars)."""
    ua, ub = min(u_out, u_in), max(u_out, u_in)
    vs = sorted(set([v0, v1] + [x for o in openings for x in (o[0], o[1]) if v0 < x < v1]))
    zs = sorted(set([z0, z1] + [x for o in openings for x in (o[2], o[3]) if z0 < x < z1]))
    split = mat_int is not None and mat_int != mat_ext
    um = u_out + (0.65 * (u_in - u_out)) if split else u_in
    for i in range(len(vs) - 1):
        va, vb = vs[i], vs[i + 1]
        vc = 0.5 * (va + vb)
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            zc = 0.5 * (za + zb)
            if not any(o[0] <= vc <= o[1] and o[2] <= zc <= o[3] for o in openings):
                if not split:
                    mg.box(ua, ub, va, vb, za, zb, mat_ext)
                else:
                    iva, ivb = va + 0.004, vb - 0.004
                    iza = za + 0.004 if (zb - za) > 0.02 else za
                    izb = zb - 0.004 if (zb - za) > 0.02 else zb
                    if u_in > u_out:
                        mg.box(u_out, um - EPS, va, vb, za, zb, mat_ext)
                        if ivb > iva + 0.01 and izb > iza + 0.005:
                            mg.box(um, u_in, iva, ivb, iza, izb, mat_int)
                    else:
                        mg.box(um + EPS, u_out, va, vb, za, zb, mat_ext)
                        if ivb > iva + 0.01 and izb > iza + 0.005:
                            mg.box(u_in, um, iva, ivb, iza, izb, mat_int)


def add_vertical_window_ribbon_v(mg: MeshGroup, u0, u1, v_face, inward_dir, floors=(0, 1, 2, 3, 4),
                                 z_bot_start=0.55, z_top_end=Z_ROOF - 0.04, recess=0.16,
                                 slim_sill=False, interior_kneewall=False):
    """Continuous multi-story dark-bronze vertical window & spandrel ribbon on North/South face.
    Alternates clear daylight vision glass (with crisp upper transom bar) & dark reflective spandrel glass
    strictly aligned to floor slabs & ceilings -> ZERO slab/ceiling clipping across windows!"""
    vf = v_face + inward_dir * recess
    fa, fb = min(vf, vf + inward_dir * 0.09), max(vf, vf + inward_dir * 0.09)
    vg = vf + inward_dir * 0.045
    ft = 0.046

    # Continuous vertical anodized bronze jamb frames (strictly inside opening -> zero brick overlap!)
    mg.box(u0 + EPS, u0 + ft, fa, fb, z_bot_start, z_top_end, "bronze")
    mg.box(u1 - ft, u1 - EPS, fa, fb, z_bot_start, z_top_end, "bronze")
    # Bottom sill & top head frame bars
    mg.box(u0 + ft + EPS, u1 - ft - EPS, fa, fb, z_bot_start, z_bot_start + ft, "bronze")
    mg.box(u0 + ft + EPS, u1 - ft - EPS, fa, fb, z_top_end - ft, z_top_end, "bronze")

    # Flush interior sill strictly inside reveal depth (no protruding awkward white shelves!)
    sill_end = (recess + 0.22) if slim_sill else (T_EXT - 0.04)
    va_rev = min(vf + inward_dir * 0.096, v_face + inward_dir * sill_end)
    vb_rev = max(vf + inward_dir * 0.096, v_face + inward_dir * sill_end)
    ka_rev = min(vf + inward_dir * 0.11, v_face + inward_dir * (T_EXT - 0.02))
    kb_rev = max(vf + inward_dir * 0.11, v_face + inward_dir * (T_EXT - 0.02))

    z_cur = z_bot_start + ft + EPS
    for fl in floors:
        zf = FLOOR_ZS[fl]
        zw0 = max(z_cur, zf + 0.90)
        zw1 = min(z_top_end - ft - EPS, zf + 2.94)
        # Opaque dark-bronze spandrel panel below vision glass (covers floor slab & lower wall!)
        if zw0 > z_cur + 0.04:
            mg.box(u0 + ft + EPS, u1 - ft - EPS, vg - 0.015, vg + 0.015, z_cur, zw0 - 0.042, "spandrel")
            mg.box(u0 + ft + EPS, u1 - ft - EPS, fa, fb, zw0 - 0.040, zw0, "bronze")
        # Optional clean interior painted plaster kneewall behind exterior spandrel glass (for Wetherill Bridge!)
        if interior_kneewall and zw0 > zf + 0.15:
            mg.box(u0 + EPS, u1 - EPS, ka_rev, kb_rev, zf + 0.028, zw0 - 0.032, "plaster")
        # Clear vision glass with authentic upper transom bar (matches gsv_north_west_bay.jpg!)
        if zw1 > zw0 + 0.30:
            zt_bar = zw0 + 0.68 * (zw1 - zw0)
            mg.box(u0 + ft + EPS, u1 - ft - EPS, vg - 0.003, vg + 0.003, zw0 + EPS, zt_bar - 0.018, "glass")
            mg.box(u0 + ft + EPS, u1 - ft - EPS, fa + EPS, fb - EPS, zt_bar - 0.016, zt_bar + 0.016, "bronze")
            mg.box(u0 + ft + EPS, u1 - ft - EPS, vg - 0.003, vg + 0.003, zt_bar + 0.018, zw1 - EPS, "glass")
            # Flush dark-bronze / stone sill cap cleanly within window reveal
            mg.box(u0 + EPS, u1 - EPS, va_rev, vb_rev, zw0 - 0.026, zw0 + 0.004, "precast_light")
            mg.box(u0 + ft + EPS, u1 - ft - EPS, fa, fb, zw1, zw1 + 0.040, "bronze")
        z_cur = zw1 + 0.042
    # Top spandrel above highest floor's vision pane up to roof parapet
    if z_top_end - ft - EPS > z_cur + 0.03:
        mg.box(u0 + ft + EPS, u1 - ft - EPS, vg - 0.015, vg + 0.015, z_cur, z_top_end - ft - EPS, "spandrel")


def add_vertical_window_ribbon_u(mg: MeshGroup, v0, v1, u_face, inward_dir, floors=(0, 1, 2, 3, 4),
                                 z_bot_start=0.55, z_top_end=Z_ROOF - 0.04, recess=0.16):
    """Continuous multi-story dark-bronze vertical window & spandrel ribbon on East/West face."""
    uf = u_face + inward_dir * recess
    fa, fb = min(uf, uf + inward_dir * 0.09), max(uf, uf + inward_dir * 0.09)
    ug = uf + inward_dir * 0.045
    ft = 0.048

    mg.box(fa, fb, v0 + EPS, v0 + ft, z_bot_start, z_top_end, "bronze")
    mg.box(fa, fb, v1 - ft, v1 - EPS, z_bot_start, z_top_end, "bronze")
    mg.box(fa, fb, v0 + ft + EPS, v1 - ft - EPS, z_bot_start, z_bot_start + ft, "bronze")
    mg.box(fa, fb, v0 + ft + EPS, v1 - ft - EPS, z_top_end - ft, z_top_end, "bronze")

    ua_rev = min(uf + inward_dir * 0.095, u_face + inward_dir * (T_EXT - EPS))
    ub_rev = max(uf + inward_dir * 0.095, u_face + inward_dir * (T_EXT - EPS))

    z_cur = z_bot_start + ft + EPS
    for fl in floors:
        zf = FLOOR_ZS[fl]
        zw0 = max(z_cur, zf + 0.92)
        zw1 = min(z_top_end - ft - EPS, zf + 2.94)
        if zw0 > z_cur + 0.04:
            mg.box(ug - 0.015, ug + 0.015, v0 + ft + EPS, v1 - ft - EPS, z_cur, zw0 - 0.042, "spandrel")
            mg.box(fa, fb, v0 + ft + EPS, v1 - ft - EPS, zw0 - 0.040, zw0, "bronze")
        if zw1 > zw0 + 0.30:
            zt_bar = zw0 + 0.68 * (zw1 - zw0)
            mg.box(ug - 0.003, ug + 0.003, v0 + ft + EPS, v1 - ft - EPS, zw0 + EPS, zt_bar - 0.018, "glass")
            mg.box(fa + EPS, fb - EPS, v0 + ft + EPS, v1 - ft - EPS, zt_bar - 0.016, zt_bar + 0.016, "bronze")
            mg.box(ug - 0.003, ug + 0.003, v0 + ft + EPS, v1 - ft - EPS, zt_bar + 0.018, zw1 - EPS, "glass")
            mg.box(ua_rev, ub_rev, v0 + EPS, v1 - EPS, zw0 - 0.03, zw0 + 0.01, "plaster")
            mg.box(fa, fb, v0 + ft + EPS, v1 - ft - EPS, zw1, zw1 + 0.040, "bronze")
        z_cur = zw1 + 0.042
    if z_top_end - ft - EPS > z_cur + 0.03:
        mg.box(ug - 0.015, ug + 0.015, v0 + ft + EPS, v1 - ft - EPS, z_cur, z_top_end - ft - EPS, "spandrel")


def add_panelled_parapet_v(mg: MeshGroup, u0, u1, v_out, inward_dir, z0=Z_ROOF, z1=Z_PARAPET):
    """Vertical-panelled pale precast concrete parapet fascia with recessed 0.60 m vertical joint grooves!"""
    # Continuous concrete backing parapet wall (inset 12 mm from inner wall face -> ZERO CMU coplanars!)
    va = min(v_out + inward_dir * 0.045, v_out + inward_dir * (T_EXT - 0.012))
    vb = max(v_out + inward_dir * 0.045, v_out + inward_dir * (T_EXT - 0.012))
    mg.box(u0, u1, va, vb, z0, z1, "precast")
    # Proud individual vertical precast concrete panels separated by 4 cm dark reveal grooves
    pa = min(v_out - inward_dir * 0.025, v_out + inward_dir * 0.040)
    pb = max(v_out - inward_dir * 0.025, v_out + inward_dir * 0.040)
    span = u1 - u0
    n_pan = max(2, int(round(span / 0.62)))
    pw = span / n_pan
    for k in range(n_pan):
        pu0 = u0 + k * pw + 0.022
        pu1 = u0 + (k + 1) * pw - 0.022
        if pu1 > pu0 + 0.05:
            mg.box(pu0, pu1, pa, pb, z0 + EPS, z1 - EPS, "precast_light")
    # Dark bronze metal coping flashing strictly atop parapet
    ca = min(v_out - inward_dir * 0.045, v_out + inward_dir * (T_EXT + 0.04))
    cb = max(v_out - inward_dir * 0.045, v_out + inward_dir * (T_EXT + 0.04))
    mg.box(u0, u1, ca, cb, z1 + EPS, z1 + 0.08, "bronze")


def add_panelled_parapet_u(mg: MeshGroup, v0, v1, u_out, inward_dir, z0=Z_ROOF, z1=Z_PARAPET):
    ua = min(u_out + inward_dir * 0.045, u_out + inward_dir * (T_EXT - 0.012))
    ub = max(u_out + inward_dir * 0.045, u_out + inward_dir * (T_EXT - 0.012))
    mg.box(ua, ub, v0, v1, z0, z1, "precast")
    pa = min(u_out - inward_dir * 0.025, u_out + inward_dir * 0.040)
    pb = max(u_out - inward_dir * 0.025, u_out + inward_dir * 0.040)
    span = v1 - v0
    n_pan = max(2, int(round(span / 0.62)))
    pw = span / n_pan
    for k in range(n_pan):
        pv0 = v0 + k * pw + 0.022
        pv1 = v0 + (k + 1) * pw - 0.022
        if pv1 > pv0 + 0.05:
            mg.box(pa, pb, pv0, pv1, z0 + EPS, z1 - EPS, "precast_light")
    ca = min(u_out - inward_dir * 0.045, u_out + inward_dir * (T_EXT + 0.04))
    cb = max(u_out - inward_dir * 0.045, u_out + inward_dir * (T_EXT + 0.04))
    mg.box(ca, cb, v0, v1, z1 + EPS, z1 + 0.08, "bronze")


# ---------------------------------------------------------------------------
# Crisp 3D Block Vector Lettering for Entrance Fascia Signage
# ---------------------------------------------------------------------------
_STROKES = {
    "A": [(0,0,0.45,1),(0.9,0,0.45,1),(0.2,0.35,0.7,0.35)],
    "B": [(0,0,0,1),(0,1,0.75,1),(0.75,1,0.75,0.52),(0,0.52,0.8,0.52),(0.8,0.52,0.8,0),(0,0,0.8,0)],
    "C": [(0.85,1,0,1),(0,1,0,0),(0,0,0.85,0)],
    "E": [(0,0,0,1),(0,1,0.82,1),(0,0.52,0.7,0.52),(0,0,0.82,0)],
    "F": [(0,0,0,1),(0,1,0.82,1),(0,0.52,0.7,0.52)],
    "H": [(0,0,0,1),(0.85,0,0.85,1),(0,0.52,0.85,0.52)],
    "I": [(0.42,0,0.42,1),(0.1,1,0.74,1),(0.1,0,0.74,0)],
    "L": [(0,1,0,0),(0,0,0.8,0)],
    "M": [(0,0,0,1),(0,1,0.45,0.35),(0.9,1,0.45,0.35),(0.9,0,0.9,1)],
    "N": [(0,0,0,1),(0,1,0.85,0),(0.85,0,0.85,1)],
    "O": [(0,0,0,1),(0,1,0.85,1),(0.85,1,0.85,0),(0.85,0,0,0)],
    "R": [(0,0,0,1),(0,1,0.8,1),(0.8,1,0.8,0.52),(0,0.52,0.8,0.52),(0.35,0.52,0.85,0)],
    "S": [(0.82,1,0,1),(0,1,0,0.52),(0,0.52,0.82,0.52),(0.82,0.52,0.82,0),(0.82,0,0,0)],
    "T": [(0,1,0.88,1),(0.44,1,0.44,0)],
    "W": [(0,1,0.22,0),(0.22,0,0.45,0.6),(0.45,0.6,0.68,0),(0.68,0,0.9,1)],
    "Y": [(0,1,0.44,0.48),(0.88,1,0.44,0.48),(0.44,0.48,0.44,0)],
    ".": [(0.35,0,0.55,0.12)],
    " ": [],
}


def add_sign_text_v(mg: MeshGroup, text: str, uc: float, v_pos: float, z_bot: float,
                    cw=0.14, ch=0.22, sp=0.05, stroke=0.032, depth=0.025, mat_key="bronze", flip_u=False):
    tot = len(text) * cw + max(0, len(text) - 1) * sp
    u_cur = (uc + 0.5 * tot - cw) if flip_u else (uc - 0.5 * tot)
    for ch_s in text:
        for si, (a0, b0, a1, b1) in enumerate(_STROKES.get(ch_s, [])):
            vo = v_pos + (si - 1.5) * 0.0015
            ua0 = (1.0 - a0) if flip_u else a0
            ua1 = (1.0 - a1) if flip_u else a1
            mg.beam((u_cur + ua0 * cw, vo, z_bot + b0 * ch),
                    (u_cur + ua1 * cw, vo, z_bot + b1 * ch), depth, stroke, mat_key)
        u_cur += -(cw + sp) if flip_u else (cw + sp)


# ---------------------------------------------------------------------------
# Exterior Part 1: Main 6-Bay Brick Shell, 10 Sculpted Concrete Piers,
# Symmetric North & South Brutalist Entrance Porticos, Parapets, & End Wings
# ---------------------------------------------------------------------------
def build_exterior_main(mats, col, root):
    mg = MeshGroup("BRWN_Exterior_Main", mats)

    # --- 1. NORTH & SOUTH MAIN 6-BAY FACADES (V_MAIN_N = +16.35, V_MAIN_S = -16.45) ---
    # Compute exact 4 vertical window strips per bay (6 bays x 4 = 24 strips per face!)
    win_w = 0.88
    for is_north in (True, False):
        v_face = V_MAIN_N if is_north else V_MAIN_S
        in_dir = -1.0 if is_north else +1.0
        out_dir = -in_dir

        openings = []
        ribbon_specs = []
        for bi, (bu0, bu1) in enumerate(BAYS_U):
            span = bu1 - bu0
            # Keep crisp brick cheeks (~1.12 m inner bays to allow 0.44 m pier-flanking recessed slots!)
            m_l = 2.25 if bi == 0 else 1.12
            m_r = 2.25 if bi == 5 else 1.12
            usable = span - m_l - m_r
            for k in range(4):
                uc = bu0 + m_l + (k + 0.5) * (usable / 4.0)
                wu0, wu1 = uc - 0.5 * win_w, uc + 0.5 * win_w
                is_portico_bay = (bi in (2, 3))
                z_start = 3.90 if is_portico_bay else 0.55
                fls = (1, 2, 3, 4) if is_portico_bay else (0, 1, 2, 3, 4)
                openings.append((wu0, wu1, z_start, Z_ROOF - 0.04))
                ribbon_specs.append((wu0, wu1, fls, z_start, 0.16))

        # EXT-3: Signature full-height recessed dark-bronze glazing/spandrel slots tucked directly flanking
        # BOTH sides of ALL 10 projecting precast concrete exhaust piers (matches brown_exterior_1999.jpg!)
        for pi_idx, (pu0, pu1) in enumerate(PIERS_U):
            for side_s, su0, su1 in ((-1.0, pu0 - 0.46, pu0 - 0.02), (+1.0, pu1 + 0.02, pu1 + 0.46)):
                in_portico_zone = (pi_idx == 1 and side_s > 0) or (pi_idx == 2) or (pi_idx == 3 and side_s < 0)
                z_st = 3.90 if in_portico_zone else 0.55
                fls_p = (1, 2, 3, 4) if in_portico_zone else (0, 1, 2, 3, 4)
                openings.append((su0, su1, z_st, Z_ROOF - 0.04))
                ribbon_specs.append((su0, su1, fls_p, z_st, 0.22))

        # EXT-2: Ground-floor main entry doors + INDIVIDUAL narrow brick-framed arcade screen windows!
        # Restores solid red-brick masonry piers behind every concrete arcade pier (zero gaping brickless hole!)
        openings.append((+1.98, +4.02, 0.04, 2.98))    # Center portico glazed double doors + sidelights
        openings.append((+4.72, +5.48, 0.90, 2.75))    # Right portico bay brick-framed window (gsv_north_entrance.jpg)
        base_ops = [(+1.98, +4.02, 0.00, 0.45)]
        arcade_specs = [
            (-3.26, -0.44, 3),    # Balanced 3-slot West flanking concrete screen (Bay 3 West)
            (+9.72, +19.35, 5),   # Balanced 5-slot East flanking concrete screen (Bay 4)
        ]
        arcade_win_specs = []
        for scr_u0, scr_u1, n_slots in arcade_specs:
            sw = (scr_u1 - scr_u0) / n_slots
            for fi in range(n_slots):
                slot_c = scr_u0 + (fi + 0.5) * sw
                half_w = min(0.36, 0.34 * sw)
                aw0, aw1 = slot_c - half_w, slot_c + half_w
                openings.append((aw0, aw1, 0.55, 2.92))
                arcade_win_specs.append((aw0, aw1))

        # Main punched wall: exterior warm red-brown brick wraps corners; inner CMU strictly inset!
        add_punched_wall_v(mg, U_MAIN_W, U_MAIN_E, v_face, v_face + in_dir * T_EXT,
                           0.422, Z_ROOF - EPS, openings, "brick", "cmu_wall", inset_int_ends=T_EXT)
        add_punched_wall_v(mg, U_MAIN_W, U_MAIN_E, v_face + out_dir * 0.02, v_face + in_dir * T_EXT,
                           0.00, 0.414, base_ops, "concrete_dark", "cmu_wall", inset_int_ends=T_EXT)

        # Install all main + pier-flanking vertical dark-bronze window & spandrel ribbons!
        for wu0, wu1, fls, z_start, rec in ribbon_specs:
            add_vertical_window_ribbon_v(mg, wu0, wu1, v_face, in_dir, floors=fls,
                                         z_bot_start=z_start, z_top_end=Z_ROOF - 0.04, recess=rec)
        # Install individual dark-bronze window frames & clear glazing in each Ground-Floor arcade brick opening!
        for aw0, aw1 in arcade_win_specs:
            add_vertical_window_ribbon_v(mg, aw0, aw1, v_face, in_dir, floors=(0,),
                                         z_bot_start=0.55, z_top_end=2.92, recess=0.16)
        # Right portico bay window frame & glazing
        add_vertical_window_ribbon_v(mg, +4.72, +5.48, v_face, in_dir, floors=(0,),
                                     z_bot_start=0.90, z_top_end=2.75, recess=0.16)

        # Panelled precast concrete roof parapet strictly BETWEEN the 5 concrete piers (zero overlap!)
        for bu0, bu1 in BAYS_U:
            add_panelled_parapet_v(mg, bu0 + EPS, bu1 - EPS, v_face, in_dir, Z_ROOF, Z_PARAPET)

        # --- 2. 5 SCULPTED TWIN-CHEEK CENTRAL-SPINE PRECAST CONCRETE EXHAUST PIERS ---
        for pu0, pu1 in PIERS_U:
            puc = 0.5 * (pu0 + pu1)
            # Base solid concrete pier shaft projecting 1.18 m proud of brick wall (z0=0.004 avoids base curb coplanar!)
            va_p = min(v_face + out_dir * 0.028, v_face + out_dir * 1.18)
            vb_p = max(v_face + out_dir * 0.028, v_face + out_dir * 1.18)
            mg.box(pu0, pu1, va_p, vb_p, 0.004, Z_PIER_SH, "precast")
            # Central sculpted protruding vertical spine (0.48 m wide, proud +0.26 m, rising to Z_PIER_CR = 22.25 m!)
            sa_p = min(v_face + out_dir * 1.188, v_face + out_dir * 1.44)
            sb_p = max(v_face + out_dir * 1.188, v_face + out_dir * 1.44)
            mg.box(puc - 0.24, puc + 0.24, sa_p, sb_p, 0.010, Z_PIER_CR, "precast_light")
            # Stepped concave-feel transition cheeks flanking the central spine (proud +0.11 m!)
            ca_p = min(v_face + out_dir * 1.188, v_face + out_dir * 1.29)
            cb_p = max(v_face + out_dir * 1.188, v_face + out_dir * 1.29)
            mg.box(puc - 0.56, puc - 0.248, ca_p, cb_p, 0.010, Z_PIER_SH + 0.14, "precast")
            mg.box(puc + 0.248, puc + 0.56, ca_p, cb_p, 0.010, Z_PIER_SH + 0.14, "precast")
            # Horizontal precast concrete panel reveal bands at each floor level (matches gsv_north_west_bay.jpg!)
            for zf in FLOOR_ZS[1:] + [Z_ROOF]:
                mg.box(pu0 + 0.04, puc - 0.57,
                       min(v_face + out_dir * 1.188, v_face + out_dir * 1.208),
                       max(v_face + out_dir * 1.188, v_face + out_dir * 1.208),
                       zf - 0.025, zf + 0.025, "concrete_dark")
                mg.box(puc + 0.57, pu1 - 0.04,
                       min(v_face + out_dir * 1.188, v_face + out_dir * 1.208),
                       max(v_face + out_dir * 1.188, v_face + out_dir * 1.208),
                       zf - 0.025, zf + 0.025, "concrete_dark")
            # Top dark-bronze metal coping cap on pier shoulders & crown
            mg.box(pu0 - 0.02, pu1 + 0.02, va_p, vb_p, Z_PIER_SH + EPS, Z_PIER_SH + 0.06, "bronze")
            mg.box(puc - 0.26, puc + 0.26, sa_p, sb_p, Z_PIER_CR + EPS, Z_PIER_CR + 0.06, "bronze")

        # --- 3. SYMMETRIC BRUTALIST PRECAST CONCRETE NORTH & SOUTH MAIN ENTRANCE PORTICOS ---
        # Blank pale precast beams matching gsv_north_entrance.jpg & purdue_chem_brown_ext.jpg (NO unverified text!)
        v_p_out = v_face + out_dir * 2.15
        portico_piers_u = [-0.15, +1.95, +4.05, +6.15]
        for ppu in portico_piers_u:
            mg.box(ppu - 0.27, ppu + 0.27, min(v_face + out_dir * 0.028, v_p_out), max(v_face + out_dir * 0.028, v_p_out),
                   0.004, 4.15, "precast")
            mg.box(ppu - 0.10, ppu + 0.10,
                   min(v_p_out + out_dir * 0.008, v_p_out + out_dir * 0.16),
                   max(v_p_out + out_dir * 0.008, v_p_out + out_dir * 0.16),
                   0.010, 4.22, "precast_light")
            mg.cyl(ppu, v_p_out + out_dir * 0.24, 2.05, 2.68, 0.075, 16, "light_sconce")
            mg.box(ppu - 0.06, ppu + 0.06,
                   min(v_p_out + out_dir * 0.168, v_p_out + out_dir * 0.22),
                   max(v_p_out + out_dir * 0.168, v_p_out + out_dir * 0.22),
                   2.14, 2.58, "bronze")
        for k in range(3):
            ua_b = portico_piers_u[k] + 0.278
            ub_b = portico_piers_u[k + 1] - 0.278
            mg.box(ua_b, ub_b, min(v_face + out_dir * 0.028, v_p_out - out_dir * 0.06),
                   max(v_face + out_dir * 0.028, v_p_out - out_dir * 0.06), 3.05, 3.88, "precast_light")
        mg.box(portico_piers_u[0] - 0.55, portico_piers_u[-1] + 0.55,
               min(v_p_out + out_dir * 0.17, v_p_out + out_dir * 1.15),
               max(v_p_out + out_dir * 0.17, v_p_out + out_dir * 1.15), 0.004, 0.044, "precast")

        # Flanking Brutalist precast concrete arcade screens (West: 3-slot; East: balanced 5-slot!)
        for scr_u0, scr_u1, n_slots in arcade_specs:
            v_sc_out = v_face + out_dir * 1.22
            mg.box(scr_u0, scr_u1, min(v_face + out_dir * 0.028, v_sc_out), max(v_face + out_dir * 0.028, v_sc_out),
                   2.98, 3.84, "precast")
            mg.box(scr_u0, scr_u1, min(v_face + out_dir * 0.028, v_sc_out), max(v_face + out_dir * 0.028, v_sc_out),
                   0.004, 0.40, "precast")
            sw = (scr_u1 - scr_u0) / n_slots
            for fi in range(n_slots + 1):
                fu = scr_u0 + fi * sw
                fw = 0.17 if (0 < fi < n_slots) else 0.15
                u_pa = max(scr_u0 + 0.006, fu - fw)
                u_pb = min(scr_u1 - 0.006, fu + fw)
                mg.box(u_pa, u_pb, min(v_face + out_dir * 0.22, v_sc_out + out_dir * 0.08),
                       max(v_face + out_dir * 0.22, v_sc_out + out_dir * 0.08), 0.408, 2.972, "precast_light")

        # Recessed Dark-Bronze Glazed Double Entrance Doors + Sidelights in Center Portal Bay (u = +1.98 .. +4.02)
        v_ed = v_face + in_dir * 0.18
        mg.box(+1.985, +4.015, v_ed - 0.05, v_ed + 0.05, 2.28, 2.38, "bronze")
        mg.box(+1.985, +4.015, v_ed - 0.05, v_ed + 0.05, 2.91, 2.975, "bronze")
        for du in (+2.02, +2.44, +2.98, +3.02, +3.56, +3.98):
            mg.box(du - 0.030, du + 0.030, v_ed - 0.045, v_ed + 0.045, 0.045, 2.275, "bronze")
            mg.box(du - 0.030, du + 0.030, v_ed - 0.045, v_ed + 0.045, 2.385, 2.905, "bronze")
        mg.box(+2.48, +2.94, v_ed - 0.025, v_ed + 0.025, 0.045, 0.28, "bronze")
        mg.box(+3.06, +3.52, v_ed - 0.025, v_ed + 0.025, 0.045, 0.28, "bronze")
        mg.box(+2.50, +2.92, v_ed - 0.06, v_ed + 0.06, 1.00, 1.06, "stainless")
        mg.box(+3.08, +3.50, v_ed - 0.06, v_ed + 0.06, 1.00, 1.06, "stainless")
        mg.box(+2.04, +3.96, v_ed - 0.003, v_ed + 0.003, 0.285, 2.90, "glass")

    # --- 4. MAIN BLOCK WEST & EAST STEP-BACK RETURN WALLS (BRICK WRAPS CORNERS CLEANLY!) ---
    for va, vb in ((V_WS_N, V_MAIN_N - 0.275), (V_MAIN_S + 0.275, V_WS_S)):
        mg.box(U_MAIN_W, U_MAIN_W + 0.27, va, vb, 0.422, Z_ROOF - EPS, "brick")
        mg.box(U_MAIN_W + 0.278, U_MAIN_W + T_EXT - 0.006, max(va + 0.004, V_MAIN_S + T_EXT), min(vb - 0.004, V_MAIN_N - T_EXT), 0.426, Z_ROOF - 0.010, "cmu_wall")
        mg.box(U_MAIN_W - 0.02, U_MAIN_W + T_EXT - 0.014, va + 0.004, vb - 0.004, 0.00, 0.414, "concrete_dark")
        add_panelled_parapet_u(mg, va, vb, U_MAIN_W, +1.0, Z_ROOF, Z_PARAPET)

    for va, vb in ((V_ES_N, V_MAIN_N - 0.275), (V_MAIN_S + 0.275, V_ES_S)):
        mg.box(U_MAIN_E - 0.27, U_MAIN_E, va, vb, 0.422, Z_ROOF - EPS, "brick")
        mg.box(U_MAIN_E - T_EXT + 0.006, U_MAIN_E - 0.278, max(va + 0.004, V_MAIN_S + T_EXT), min(vb - 0.004, V_MAIN_N - T_EXT), 0.426, Z_ROOF - 0.010, "cmu_wall")
        mg.box(U_MAIN_E - T_EXT + 0.014, U_MAIN_E + 0.02, va + 0.004, vb - 0.004, 0.00, 0.414, "concrete_dark")
        add_panelled_parapet_u(mg, va, vb, U_MAIN_E, -1.0, Z_ROOF, Z_PARAPET)

    # --- 5. WEST STAIRWELL STEP-IN WING (PUNCHED ONLY AT CORRIDOR -> STAIRWELL H 100% ENCLOSED!) ---
    ws_west_openings = [
        (V_CORR_S - 0.10, V_CORR_N + 0.10, 0.04, 2.85),
    ] + [(V_CORR_S, V_CORR_N, FLOOR_ZS[fl] + 0.008, FLOOR_ZS[fl] + 2.75) for fl in (1, 2, 3)]
    add_punched_wall_u(mg, V_WS_S + 0.275, V_WS_N - 0.275, U_WS_W, U_WS_W + T_EXT, 0.422, Z_ROOF - EPS, ws_west_openings, "brick", "cmu_wall")
    add_punched_wall_u(mg, V_WS_S + 0.275, V_WS_N - 0.275, U_WS_W - 0.02, U_WS_W + T_EXT, 0.00, 0.414, [(V_CORR_S - 0.10, V_CORR_N + 0.10, 0.00, 0.45)], "concrete_dark", "cmu_wall")
    mg.box(U_WS_W + 0.14, U_WS_W + 0.22, V_CORR_S - 0.08, V_CORR_N + 0.08, 2.30, 2.38, "bronze")
    for dv in (-1.55, -0.78, -0.03, +0.03, +0.78, +1.55):
        mg.box(U_WS_W + 0.15, U_WS_W + 0.21, dv - 0.032, dv + 0.032, 0.045, 2.84, "bronze")
    mg.box(U_WS_W + 0.175, U_WS_W + 0.185, -1.50, +1.50, 0.25, 2.82, "glass")
    for v_ws, in_d in ((V_WS_N, -1.0), (V_WS_S, +1.0)):
        mg.box(U_WS_W, U_MAIN_W - EPS, min(v_ws, v_ws + in_d * 0.27), max(v_ws, v_ws + in_d * 0.27), 0.422, Z_ROOF - EPS, "brick")
        mg.box(U_WS_W + T_EXT + 0.004, U_MAIN_W - 0.010, min(v_ws + in_d * 0.278, v_ws + in_d * T_EXT), max(v_ws + in_d * 0.278, v_ws + in_d * T_EXT), 0.426, Z_ROOF - 0.010, "cmu_wall")
        mg.box(U_WS_W, U_MAIN_W - EPS, min(v_ws - in_d * 0.02, v_ws + in_d * T_EXT), max(v_ws - in_d * 0.02, v_ws + in_d * T_EXT), 0.00, 0.414, "concrete_dark")
        add_panelled_parapet_v(mg, U_WS_W, U_MAIN_W - EPS, v_ws, in_d, Z_ROOF, Z_PARAPET)
    add_panelled_parapet_u(mg, V_WS_S + 0.275, V_WS_N - 0.275, U_WS_W, +1.0, Z_ROOF, Z_PARAPET)

    # --- 6. EAST STAIRWELL / LAB WING (BRICK WRAPS CORNERS CLEANLY -> ZERO WHITE SLIVERS!) ---
    es_e_openings = [
        (-1.60, +1.60, 0.04, 2.95),
    ]
    es_e_wins = [(+2.30, +3.18), (+4.55, +5.43), (+6.80, +7.68)]
    for wv0, wv1 in es_e_wins:
        es_e_openings.append((wv0, wv1, 0.55, Z_ROOF - 0.04))
    add_punched_wall_u(mg, V_ES_S + 0.275, V_ES_N - 0.275, U_ES_E, U_ES_E - T_EXT, 0.42, Z_ROOF - EPS, es_e_openings, "brick", "cmu_wall")
    add_punched_wall_u(mg, V_ES_S + 0.275, V_ES_N - 0.275, U_ES_E + 0.02, U_ES_E - T_EXT, 0.00, 0.414, [(-1.60, +1.60, 0.00, 0.45)], "concrete_dark", "cmu_wall")
    for wv0, wv1 in es_e_wins:
        add_vertical_window_ribbon_u(mg, wv0, wv1, U_ES_E, -1.0, floors=(0, 1, 2, 3, 4))
    add_panelled_parapet_u(mg, V_ES_S + 0.275, V_ES_N - 0.275, U_ES_E, -1.0, Z_ROOF, Z_PARAPET)
    # East Ground Entrance Precast Concrete Canopy Hood & Glazed Double Doors (gsv_east_wing_close.jpg!)
    mg.box(U_ES_E + EPS, U_ES_E + 1.75, -2.05, +2.05, 3.02, 3.62, "precast_light")
    mg.box(U_ES_E + EPS, U_ES_E + 1.65, -2.05, -1.72, 0.00, 3.015, "precast")
    mg.box(U_ES_E + EPS, U_ES_E + 1.65, +1.72, +2.05, 0.00, 3.015, "precast")
    mg.box(U_ES_E + EPS, U_ES_E + 2.20, -2.15, +2.15, 0.00, 0.04, "precast")
    mg.box(U_ES_E - 0.22, U_ES_E - 0.14, -1.58, +1.58, 2.30, 2.38, "bronze")
    for dv in (-1.56, -0.78, -0.03, +0.03, +0.78, +1.56):
        mg.box(U_ES_E - 0.21, U_ES_E - 0.15, dv - 0.032, dv + 0.032, 0.045, 2.94, "bronze")
    mg.box(U_ES_E - 0.185, U_ES_E - 0.175, -1.52, +1.52, 0.26, 2.92, "glass")

    # East Wing North & South returns: 2 full-height vertical window ribbons each (inset CMU at outer East corner!)
    for v_es, in_d in ((V_ES_N, -1.0), (V_ES_S, +1.0)):
        es_ns_wins = [(+50.35, +51.23), (+53.15, +54.03)]
        es_ns_ops = [(wu0, wu1, 0.55, Z_ROOF - 0.04) for wu0, wu1 in es_ns_wins]
        add_punched_wall_v(mg, U_MAIN_E + EPS, U_ES_E, v_es, v_es + in_d * T_EXT, 0.42, Z_ROOF - EPS, es_ns_ops, "brick", "cmu_wall", inset_int_ends=T_EXT)
        add_punched_wall_v(mg, U_MAIN_E + EPS, U_ES_E, v_es - in_d * 0.02, v_es + in_d * T_EXT, 0.00, 0.414, [], "concrete_dark", "cmu_wall", inset_int_ends=T_EXT)
        for wu0, wu1 in es_ns_wins:
            add_vertical_window_ribbon_v(mg, wu0, wu1, v_es, in_d, floors=(0, 1, 2, 3, 4))
        add_panelled_parapet_v(mg, U_MAIN_E + EPS, U_ES_E, v_es, in_d, Z_ROOF, Z_PARAPET)

    # Low Brick Liquid-Nitrogen / Cryogen Service Yard Enclosure at NE Corner (gsv_east_wing_close.jpg!)
    mg.box(+49.20, +55.60, V_ES_N + 3.40, V_ES_N + 3.72, 0.004, 2.05, "brick")
    mg.box(+55.28, +55.60, V_ES_N + 0.10, V_ES_N + 3.394, 0.004, 2.05, "brick")
    mg.box(+49.20, +49.52, V_ES_N + 0.10, V_ES_N + 3.394, 0.004, 2.05, "brick")
    mg.box(+49.16, +55.64, V_ES_N + 3.36, V_ES_N + 3.76, 2.056, 2.16, "precast")
    # EXT-3: Smooth white horizontal cylindrical LN2 storage tank peeking above brick enclosure (gsv_east_wing_close.jpg!)
    mg.cyl_u(+50.25, +54.55, V_ES_N + 1.85, 1.72, 0.94, segs=28, mat_key="cryo_white", domed=True)
    for su in (+50.85, +53.95):
        mg.box(su - 0.16, su + 0.16, V_ES_N + 1.15, V_ES_N + 2.55, 0.004, 0.92, "concrete_dark")
    # Stainless cryogen vent manifold piping along tank shoulder
    mg.cyl(+50.10, V_ES_N + 1.85, 1.65, 2.58, 0.045, 12, "stainless")
    mg.beam((+50.10, V_ES_N + 1.85, 2.56), (+54.40, V_ES_N + 1.85, 2.56), 0.06, 0.06, "stainless")

    return mg.finalize(col, root)


# ---------------------------------------------------------------------------
# Exterior Part 2: West Wetherill Bridge Connector (Precast Concrete Fins,
# Floors 2-4 over Open Ground Breezeway) + Rooftop Penthouse & 8 Exhaust Houses
# ---------------------------------------------------------------------------
def build_exterior_bridge_and_roof(mats, col, root):
    mg = MeshGroup("BRWN_Exterior_Bridge_Roof", mats)

    # --- 1. WEST WETHERILL BRIDGE CONNECTOR (U = -56.08 .. -37.06, V = -8.28 .. +8.27) ---
    # EXT-1: Exact symmetric real layout from gsv_nw_oblique.jpg & gsv_west_bridge_up.jpg:
    #   [0.50m W end] | [3 W glazed slots] | [W sculpted pier down to grade!] |
    #   [8 center glazed slots] | [E sculpted pier down to grade!] | [3 E glazed slots] | [0.36m E end]
    u_w_pier_a, u_w_pier_b = -52.22, -51.10   # West pier aligned straight down to West pilotis!
    u_e_pier_a, u_e_pier_b = -41.90, -40.78   # East pier aligned straight down to East pilotis!

    # Smooth pale precast concrete breezeway underside soffit strictly BELOW Floor 2 terrazzo slab
    # (z = 3.51 .. 3.555 vs terrazzo z = 3.57 .. 3.85 -> ZERO pitch-black coplanar Z-fighting!)
    z_sof_bot = FL_H - SLAB_T - 0.060
    z_sof_top = FL_H - SLAB_T - 0.012
    mg.box(U_BR_W + 0.006, U_WS_W - 0.006, V_BR_S + 0.006, V_BR_N - 0.006, z_sof_bot, z_sof_top, "precast_light")
    # Subtle bronze-trimmed recessed breezeway soffit downlights (2 rows x 3, warm non-stark glow!)
    for lu in (-50.5, -46.5, -42.5):
        for lv in (-3.0, +3.0):
            mg.box(lu - 0.24, lu + 0.24, lv - 0.24, lv + 0.24, z_sof_bot - 0.018, z_sof_bot - 0.004, "bronze")
            mg.box(lu - 0.18, lu + 0.18, lv - 0.18, lv + 0.18, z_sof_bot - 0.022, z_sof_bot - 0.016, "light_soffit")

    # Pier-aligned pale precast concrete pilotis columns descending straight to grade (Z = 0.004)!
    for pu0, pu1 in ((u_w_pier_a, u_w_pier_b), (u_e_pier_a, u_e_pier_b)):
        puc = 0.5 * (pu0 + pu1)
        for is_north in (True, False):
            v_face = V_BR_N if is_north else V_BR_S
            in_d = -1.0 if is_north else +1.0
            out_d = -in_d
            # Sculpted full-height pier dropping from Z_BR_PARA+0.28 ALL THE WAY DOWN to grade Z=0.004!
            va_p = min(v_face + out_d * 0.34, v_face + in_d * 0.62)
            vb_p = max(v_face + out_d * 0.34, v_face + in_d * 0.62)
            mg.box(pu0, pu1, va_p, vb_p, 0.004, Z_BR_PARA + 0.28, "precast")
            # Subtle vertical center relief rib matching Brown Lab's sculpted concrete language
            ra_p = min(v_face + out_d * 0.348, v_face + out_d * 0.44)
            rb_p = max(v_face + out_d * 0.348, v_face + out_d * 0.44)
            mg.box(puc - 0.14, puc + 0.14, ra_p, rb_p, 0.010, Z_BR_PARA + 0.34, "precast_light")

    # Floors 2, 3, 4 Precast Concrete Vertical-Fin Curtain Walls (BOTH North & South faces!)
    bridge_sections = [
        (U_BR_W + 0.50, u_w_pier_a, 3),      # 3 West glazed slots (gsv_west_bridge_up.jpg!)
        (u_w_pier_b,    u_e_pier_a, 8),      # 8 Center glazed slots (gsv_nw_oblique.jpg!)
        (u_e_pier_b,    U_WS_W - 0.36, 3),   # 3 East glazed slots (gsv_nw_oblique.jpg!)
    ]
    for is_north in (True, False):
        v_face = V_BR_N if is_north else V_BR_S
        in_dir = -1.0 if is_north else +1.0
        out_dir = -in_dir

        # End structural precast concrete piers at Wetherill & Brown junctions
        for pu0, pu1 in ((U_BR_W, U_BR_W + 0.494), (U_WS_W - 0.354, U_WS_W - EPS)):
            mg.box(pu0, pu1, min(v_face + out_dir * 0.14, v_face + in_dir * T_EXT),
                   max(v_face + out_dir * 0.14, v_face + in_dir * T_EXT),
                   z_sof_top + 0.006, Z_BR_PARA, "precast")

        # Continuous base spandrel fascia & top roof parapet fascia STRICTLY BETWEEN piers (zero overlap!)
        for sec_u0, sec_u1, n_sl in bridge_sections:
            mg.box(sec_u0 + 0.006, sec_u1 - 0.006,
                   min(v_face, v_face + in_dir * (T_EXT - 0.006)),
                   max(v_face, v_face + in_dir * (T_EXT - 0.006)),
                   FL_H - 0.08, FL_H + 0.58, "precast_light")
            mg.box(sec_u0 + 0.006, sec_u1 - 0.006,
                   min(v_face, v_face + in_dir * (T_EXT - 0.006)),
                   max(v_face, v_face + in_dir * (T_EXT - 0.006)),
                   Z_BR_ROOF - 0.26, Z_BR_PARA - 0.006, "precast_light")
            mg.box(sec_u0 + 0.006, sec_u1 - 0.006,
                   min(v_face - in_dir * 0.04, v_face + in_dir * (T_EXT + 0.04)),
                   max(v_face - in_dir * 0.04, v_face + in_dir * (T_EXT + 0.04)),
                   Z_BR_PARA + EPS, Z_BR_PARA + 0.07, "bronze")

            sw = (sec_u1 - sec_u0) / n_sl
            fin_hw = 0.105
            for k in range(n_sl):
                su0 = sec_u0 + k * sw + (fin_hw if k > 0 else 0.008)
                su1 = sec_u0 + (k + 1) * sw - (fin_hw if k < n_sl - 1 else 0.008)
                # Continuous 3-story dark-bronze daylight vision + spandrel glass ribbon (Floors 2, 3, 4)!
                # interior_kneewall=True gives clean painted plaster below sill inside Offices/Conf 4100!
                add_vertical_window_ribbon_v(mg, su0, su1, v_face, in_dir, floors=(1, 2, 3),
                                             z_bot_start=FL_H + 0.586, z_top_end=Z_BR_ROOF - 0.266,
                                             recess=0.10, slim_sill=True, interior_kneewall=True)
            # Crisp slim projecting vertical precast concrete fins separating every slot!
            for k in range(1, n_sl):
                fu = sec_u0 + k * sw
                mg.box(fu - fin_hw + 0.004, fu + fin_hw - 0.004,
                       min(v_face + out_dir * 0.24, v_face + in_dir * (T_EXT - 0.012)),
                       max(v_face + out_dir * 0.24, v_face + in_dir * (T_EXT - 0.012)),
                       FL_H + 0.586, Z_BR_ROOF - 0.266, "precast_light")

    # West end of Bridge (meeting Wetherill cleanly at U_BR_W = -56.08 with full bronze connector door frames!)
    br_west_ops = [(V_CORR_S, V_CORR_N, FLOOR_ZS[fl] + 0.02, FLOOR_ZS[fl] + 2.55) for fl in (1, 2, 3)]
    add_punched_wall_u(mg, V_BR_S + T_EXT + 0.008, V_BR_N - T_EXT - 0.008, U_BR_W, U_BR_W + 0.26, FL_H, Z_BR_PARA, br_west_ops, "precast", "plaster")
    for fl in (1, 2, 3):
        zf = FLOOR_ZS[fl]
        mg.box(U_BR_W + 0.05, U_BR_W + 0.18, V_CORR_S + EPS, V_CORR_N - EPS, zf + 2.15, zf + 2.24, "bronze")
        mg.box(U_BR_W + 0.05, U_BR_W + 0.18, V_CORR_S + EPS, V_CORR_N - EPS, zf + 2.48, zf + 2.55, "bronze")
        for dv in (V_CORR_S + 0.04, -0.78, -0.03, +0.03, +0.78, V_CORR_N - 0.04):
            mg.box(U_BR_W + 0.06, U_BR_W + 0.17, dv - 0.032, dv + 0.032, zf + 0.02, zf + 2.54, "bronze")
        mg.box(U_BR_W + 0.11, U_BR_W + 0.12, V_CORR_S + 0.06, V_CORR_N - 0.06, zf + 0.03, zf + 2.52, "glass")

    # Flat EPDM/Gravel Bridge Roof (Z = Z_BR_ROOF = 15.40 m) + dark walkway pad
    mg.box(U_BR_W + 0.26, U_WS_W - EPS, V_BR_S + T_EXT, V_BR_N - T_EXT, Z_BR_ROOF - SLAB_T, Z_BR_ROOF, "roof_gravel")
    mg.box(U_BR_W + 1.5, U_WS_W - 1.2, -0.8, +0.8, Z_BR_ROOF + 0.008, Z_BR_ROOF + 0.028, "roof_pad")

    # --- 2. MAIN ROOF FIELD (Z = 19.25 m), CENTRAL PENTHOUSE, & 8 EXHAUST FAN HOUSES ---
    # Main Block + East/West Step-in flat gravel roof decks
    mg.box(U_MAIN_W + T_EXT, U_MAIN_E - T_EXT, V_MAIN_S + T_EXT, V_MAIN_N - T_EXT, Z_ROOF - SLAB_T, Z_ROOF, "roof_gravel")
    mg.box(U_WS_W + T_EXT, U_MAIN_W + T_EXT - EPS, V_WS_S + T_EXT, V_WS_N - T_EXT, Z_ROOF - SLAB_T, Z_ROOF, "roof_gravel")
    mg.box(U_MAIN_E - T_EXT + EPS, U_ES_E - T_EXT, V_ES_S + T_EXT, V_ES_N - T_EXT, Z_ROOF - SLAB_T, Z_ROOF, "roof_gravel")

    # Rooftop dark maintenance walkway pads matching aerial H-grid (esri_aerial_brwn_zoom.png!)
    mg.box(U_MAIN_W + 3.0, U_MAIN_E - 3.0, -0.75, +0.75, Z_ROOF + 0.010, Z_ROOF + 0.030, "roof_pad")
    for wu in (-21.0, +33.0):
        mg.box(wu - 0.65, wu + 0.65, V_MAIN_S + 2.5, V_MAIN_N - 2.5, Z_ROOF + 0.034, Z_ROOF + 0.052, "roof_pad")

    # Central Raised Mechanical Penthouse (u = -4.2 .. +19.2 [23.4 m], v = -5.8 .. +5.8 [11.6 m], Z = 19.26 .. 23.60 m!)
    pu0, pu1, pv0, pv1 = -4.20, +19.20, -5.80, +5.80
    mg.box(pu0, pu1, pv0, pv1, Z_ROOF + EPS, Z_PENT_TOP - 0.16, "precast")
    mg.box(pu0 - 0.06, pu1 + 0.06, pv0 - 0.06, pv1 + 0.06, Z_PENT_TOP - 0.155, Z_PENT_TOP, "precast_light")
    mg.box(pu0 + 0.18, pu1 - 0.18, pv0 + 0.18, pv1 - 0.18, Z_PENT_TOP + EPS, Z_PENT_TOP + 0.04, "roof_gravel")
    # Penthouse dark mechanical intake louver banks on North, South, East, & West faces!
    for lu in (-1.0, +4.5, +10.0, +15.5):
        mg.box(lu - 1.45, lu + 1.45, pv1 + EPS, pv1 + 0.06, Z_ROOF + 0.90, Z_PENT_TOP - 0.70, "bronze")
        mg.box(lu - 1.45, lu + 1.45, pv0 - 0.06, pv0 - EPS, Z_ROOF + 0.90, Z_PENT_TOP - 0.70, "bronze")
    # Penthouse central ridge equipment beam & hatch
    mg.box(pu0 + 4.0, pu1 - 4.0, -0.55, +0.55, Z_PENT_TOP + 0.045, Z_PENT_TOP + 0.48, "metal_roof")

    # 8 Symmetric Rooftop Fume-Hood Exhaust Fan Houses (4 N-S pairs!) + 48 Vertical Stainless Exhaust Stacks!
    # Exact aerial positions from esri_aerial_brwn_zoom.png:
    fan_us = [-29.60, -6.50, +21.30, +44.80]
    for fu in fan_us:
        for side_v in (-1.0, +1.0):
            fv = side_v * 11.35
            # Raised sheet-metal fan plenum housing (3.8 m E-W x 5.2 m N-S x 2.25 m tall)
            mg.box(fu - 1.90, fu + 1.90, fv - 2.60, fv + 2.60, Z_ROOF + EPS, Z_ROOF + 2.25, "metal_roof")
            mg.box(fu - 1.98, fu + 1.98, fv - 2.68, fv + 2.68, Z_ROOF + 2.255, Z_ROOF + 2.38, "precast_light")
            # 6 Vertical stainless-steel laboratory fume-hood exhaust stacks flanking each fan house (3 W + 3 E)
            for su in (fu - 2.45, fu + 2.45):
                for dv in (-1.65, 0.0, +1.65):
                    mg.cyl(su, fv + dv, Z_ROOF + EPS, Z_ROOF + 3.45, 0.24, 14, "stainless")
                    mg.cyl(su, fv + dv, Z_ROOF + 3.455, Z_ROOF + 3.68, 0.34, 14, "metal_roof", r_top=0.06)

    return mg.finalize(col, root)


# ---------------------------------------------------------------------------
# Reusable Interior Architectural & Lab Furnishings Helpers (Zero Blocky Cubes!)
# ---------------------------------------------------------------------------
def add_framed_door_v(mg: MeshGroup, uc, v_wall, zf, w=1.05, h=2.24, plaque=True, vision_lite=True):
    """Non-overlapping framed lab/office door with vertical glass vision lite, steel lever, & room plaque."""
    jw = 0.075
    mg.box(uc - 0.5 * w - jw, uc - 0.5 * w - 0.004, v_wall - 0.105, v_wall + 0.105, zf + 0.024, zf + h - 0.006, "bronze")
    mg.box(uc + 0.5 * w + 0.004, uc + 0.5 * w + jw, v_wall - 0.105, v_wall + 0.105, zf + 0.024, zf + h - 0.006, "bronze")
    mg.box(uc - 0.5 * w - jw, uc + 0.5 * w + jw, v_wall - 0.108, v_wall + 0.108, zf + h + 0.006, zf + h + 0.085, "bronze")
    # Solid oak door leaf with crisp narrow vertical lab vision window
    if vision_lite:
        mg.box(uc - 0.5 * w + 0.015, uc + 0.14, v_wall - 0.022, v_wall + 0.022, zf + 0.02, zf + h - 0.02, "dark_oak")
        mg.box(uc + 0.34, uc + 0.5 * w - 0.015, v_wall - 0.022, v_wall + 0.022, zf + 0.02, zf + h - 0.02, "dark_oak")
        mg.box(uc + 0.145, uc + 0.335, v_wall - 0.022, v_wall + 0.022, zf + 0.02, zf + 1.18, "dark_oak")
        mg.box(uc + 0.145, uc + 0.335, v_wall - 0.022, v_wall + 0.022, zf + 1.98, zf + h - 0.02, "dark_oak")
        mg.box(uc + 0.15, uc + 0.33, v_wall - 0.004, v_wall + 0.004, zf + 1.185, zf + 1.975, "glass_clear")
    else:
        mg.box(uc - 0.5 * w + 0.015, uc + 0.5 * w - 0.015, v_wall - 0.022, v_wall + 0.022, zf + 0.02, zf + h - 0.02, "dark_oak")
    # Stainless door lever handle
    mg.box(uc + 0.5 * w - 0.18, uc + 0.5 * w - 0.07, v_wall - 0.06, v_wall + 0.06, zf + 0.96, zf + 1.00, "stainless")
    if plaque:
        # Gold-on-black Purdue room plaque facing corridor
        side_s = +1.0 if v_wall < 0 else -1.0
        px = uc - 0.5 * w - 0.22
        va = min(v_wall + side_s * 0.085, v_wall + side_s * 0.102)
        vb = max(v_wall + side_s * 0.085, v_wall + side_s * 0.102)
        mg.box(px - 0.10, px + 0.10, va, vb, zf + 1.44, zf + 1.58, "black_iron")
        va2 = min(v_wall + side_s * 0.103, v_wall + side_s * 0.110)
        vb2 = max(v_wall + side_s * 0.103, v_wall + side_s * 0.110)
        mg.box(px - 0.075, px + 0.075, va2, vb2, zf + 1.47, zf + 1.55, "purdue_gold")


def add_framed_door_u(mg: MeshGroup, u_wall, vc, zf, w=1.12, h=2.24, fire_door=True):
    jw = 0.075
    mg.box(u_wall - 0.105, u_wall + 0.105, vc - 0.5 * w - jw, vc - 0.5 * w - 0.004, zf + 0.024, zf + h - 0.006, "bronze")
    mg.box(u_wall - 0.105, u_wall + 0.105, vc + 0.5 * w + 0.004, vc + 0.5 * w + jw, zf + 0.024, zf + h - 0.006, "bronze")
    mg.box(u_wall - 0.108, u_wall + 0.108, vc - 0.5 * w - jw, vc + 0.5 * w + jw, zf + h + 0.006, zf + h + 0.085, "bronze")
    if fire_door:
        mg.box(u_wall - 0.022, u_wall + 0.022, vc - 0.5 * w + 0.015, vc + 0.14, zf + 0.02, zf + h - 0.02, "dark_oak")
        mg.box(u_wall - 0.022, u_wall + 0.022, vc + 0.34, vc + 0.5 * w - 0.015, zf + 0.02, zf + h - 0.02, "dark_oak")
        mg.box(u_wall - 0.022, u_wall + 0.022, vc + 0.145, vc + 0.335, zf + 0.02, zf + 1.18, "dark_oak")
        mg.box(u_wall - 0.022, u_wall + 0.022, vc + 0.145, vc + 0.335, zf + 1.98, zf + h - 0.02, "dark_oak")
        mg.box(u_wall - 0.004, u_wall + 0.004, vc + 0.15, vc + 0.33, zf + 1.185, zf + 1.975, "glass_clear")
        mg.box(u_wall - 0.06, u_wall + 0.06, vc - 0.32, vc + 0.32, zf + 0.96, zf + 1.02, "stainless")


def add_ergo_chair(mg: MeshGroup, uc, vc, z0, face_uv=(0.0, 1.0), seat_mat="chair_fabric"):
    """INT-1: Grounded 5-star caster ergonomic swivel chair with SOLID CONNECTED L-shaped steel backrest
    spine, contoured seat + waterfall front, lumbar-to-shoulder curved backrest, & connected T-armrests!
    Uses explicit local horizontal basis (fwd, right, up) — ZERO detached/flipped backrest slabs!"""
    ux, uy = face_uv
    ln = math.hypot(ux, uy) or 1.0
    ux, uy = ux / ln, uy / ln
    vx, vy = -uy, ux

    def local_box(du0, du1, dv0, dv1, dz0, dz1, mat_key, shear_u=0.0):
        """Extruded oriented box in chair local (fwd=du, right=dv, up=dz) frame with optional backrest recline shear."""
        m = mg.mi(mat_key)
        c_pts = [
            (du0, dv0, dz0), (du1, dv0, dz0), (du1, dv1, dz0), (du0, dv1, dz0),
            (du0 + shear_u, dv0, dz1), (du1 + shear_u, dv0, dz1),
            (du1 + shear_u, dv1, dz1), (du0 + shear_u, dv1, dz1),
        ]
        vs = [mg._v(uc + ux * a + vx * b, vc + uy * a + vy * b, z0 + c) for a, b, c in c_pts]
        for idxs in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)):
            try:
                f = mg.bm.faces.new([vs[i] for i in idxs])
                f.material_index = m
            except ValueError:
                pass

    # 1. 5-star rolling base, dual-wheel casters, & pneumatic gas lift cylinder
    mg.cyl(uc, vc, z0 + 0.08, z0 + 0.42, 0.026, 12, "black_iron")
    mg.cyl(uc, vc, z0 + 0.07, z0 + 0.12, 0.048, 12, "black_iron")
    for k in range(5):
        ang = 2 * math.pi * k / 5.0
        ca, sa = math.cos(ang), math.sin(ang)
        mg.beam((uc, vc, z0 + 0.10), (uc + 0.25 * ca, vc + 0.25 * sa, z0 + 0.055), 0.030, 0.024, "black_iron")
        mg.cyl(uc + 0.25 * ca, vc + 0.25 * sa, z0 + EPS, z0 + 0.052, 0.022, 8, "black_iron")

    # 2. Under-seat tilt control housing + contoured seat cushion w/ rounded waterfall front lip
    local_box(-0.14, +0.10, -0.10, +0.10, 0.405, 0.448, "black_iron")
    local_box(-0.22, +0.21, -0.23, +0.23, 0.450, 0.506, seat_mat)
    local_box(+0.20, +0.25, -0.225, +0.225, 0.442, 0.494, seat_mat, shear_u=-0.015)

    # 3. SOLID CONNECTED L-SHAPED STEEL BACKREST SPINE (bolted from under-seat housing up into backrest shell!)
    local_box(-0.275, -0.04, -0.040, +0.040, 0.415, 0.446, "black_iron")            # Horizontal under-seat spine bar
    local_box(-0.285, -0.240, -0.038, +0.038, 0.425, 0.640, "black_iron", -0.022)   # Lower rising curved J-bar
    local_box(-0.305, -0.262, -0.042, +0.042, 0.635, 0.855, "black_iron", -0.028)   # Upper backrest mounting spine
    # Horizontal lumbar mounting bracket gripping the backrest shell solidly
    local_box(-0.295, -0.255, -0.15, +0.15, 0.640, 0.695, "black_iron")

    # 4. Contoured two-segment ergonomic backrest (dark plastic outer shell + upholstered inner cushion)
    # Lower lumbar zone (dz = 0.56 .. 0.76)
    local_box(-0.282, -0.256, -0.225, +0.225, 0.560, 0.760, "black_iron", -0.018)
    local_box(-0.255, -0.214, -0.220, +0.220, 0.565, 0.760, seat_mat, -0.018)
    # Upper thoracic zone (dz = 0.758 .. 0.965, gently reclined)
    local_box(-0.300, -0.274, -0.218, +0.218, 0.758, 0.965, "black_iron", -0.032)
    local_box(-0.273, -0.232, -0.212, +0.212, 0.758, 0.960, seat_mat, -0.032)

    # 5. Connected T-armrests bolted under the seat mechanism
    for sv in (-1.0, +1.0):
        a0, a1 = (0.04, 0.255) if sv > 0 else (-0.255, -0.04)
        local_box(-0.04, +0.04, a0, a1, 0.420, 0.445, "black_iron")
        local_box(-0.03, +0.03, sv * 0.235 - 0.018, sv * 0.235 + 0.018, 0.435, 0.650, "black_iron")
        local_box(-0.12, +0.15, sv * 0.240 - 0.028, sv * 0.240 + 0.028, 0.652, 0.684, "leather")


def add_glass_flask(mg: MeshGroup, uc, vc, z0, style="erlenmeyer", mat_key="glassware_clear", scale=1.0):
    """Multi-part translucent borosilicate lab glassware (Erlenmeyer flask, beaker, or reagent bottle)."""
    s = scale
    if style == "erlenmeyer":
        mg.cyl(uc, vc, z0 + 0.002, z0 + 0.115 * s, 0.048 * s, 14, mat_key, r_top=0.016 * s)
        mg.cyl(uc, vc, z0 + 0.115 * s, z0 + 0.165 * s, 0.016 * s, 12, mat_key, r_top=0.016 * s)
        mg.cyl(uc, vc, z0 + 0.165 * s, z0 + 0.174 * s, 0.020 * s, 12, mat_key, r_top=0.020 * s)
    elif style == "beaker":
        mg.cyl(uc, vc, z0 + 0.002, z0 + 0.125 * s, 0.038 * s, 14, mat_key, r_top=0.039 * s)
        mg.cyl(uc, vc, z0 + 0.125 * s, z0 + 0.133 * s, 0.042 * s, 14, mat_key, r_top=0.042 * s)
    else:  # reagent bottle with screw cap
        mg.cyl(uc, vc, z0 + 0.002, z0 + 0.115 * s, 0.036 * s, 14, mat_key, r_top=0.036 * s)
        mg.cyl(uc, vc, z0 + 0.115 * s, z0 + 0.145 * s, 0.036 * s, 12, mat_key, r_top=0.015 * s)
        mg.cyl(uc, vc, z0 + 0.145 * s, z0 + 0.172 * s, 0.017 * s, 12, "black_iron", r_top=0.017 * s)


def add_lab_stool(mg: MeshGroup, uc, vc, z0):
    """4-legged steel chemistry laboratory stool with circular footring & dark molded seat."""
    for k in range(4):
        ang = math.pi * (0.25 + 0.5 * k)
        ca, sa = math.cos(ang), math.sin(ang)
        mg.beam((uc + 0.21 * ca, vc + 0.21 * sa, z0 + EPS),
                (uc + 0.14 * ca, vc + 0.14 * sa, z0 + 0.62), 0.024, 0.024, "stainless")
    mg.cyl(uc, vc, z0 + 0.22, z0 + 0.245, 0.185, 16, "black_iron")
    mg.cyl(uc, vc, z0 + 0.625, z0 + 0.68, 0.18, 18, "leather")


def add_fume_hood(mg: MeshGroup, uc, vc, z0, face_u=+1.0, width_v=1.80, depth_u=0.88):
    """INT-4: Detailed vented Purdue chemistry fume hood with double chemical base cabinet doors,
    handles, hazard labels, black epoxy deck, interior white baffle, bright task light, airflow display,
    transparent sliding glass sash with stainless airfoil handle, translucent glassware, & exhaust duct!"""
    ua, ub = uc - 0.5 * depth_u, uc + 0.5 * depth_u
    va, vb = vc - 0.5 * width_v, vc + 0.5 * width_v
    # Base chemical storage cabinet + recessed toe-kick + double doors & stainless handles
    mg.box(ua + 0.04, ub - 0.04, va + 0.02, vb - 0.02, z0 + EPS, z0 + 0.10, "black_iron")
    mg.box(ua, ub, va, vb, z0 + 0.105, z0 + 0.88, "steel_cabinet")
    f_front = ub if face_u > 0 else ua
    df = +1.0 if face_u > 0 else -1.0
    for d_va, d_vb in ((va + 0.05, vc - 0.02), (vc + 0.02, vb - 0.05)):
        mg.box(min(f_front + df * 0.004, f_front + df * 0.020), max(f_front + df * 0.004, f_front + df * 0.020),
               d_va, d_vb, z0 + 0.15, z0 + 0.83, "hood_cream")
        hu = f_front + df * 0.032
        hv = (vc - 0.09) if d_vb < vc else (vc + 0.09)
        mg.box(hu - 0.010, hu + 0.010, hv - 0.012, hv + 0.012, z0 + 0.66, z0 + 0.79, "stainless")
    # Small yellow flammable warning badge on lower cabinet door
    mg.box(min(f_front + df * 0.022, f_front + df * 0.028), max(f_front + df * 0.022, f_front + df * 0.028),
           va + 0.24, va + 0.44, z0 + 0.42, z0 + 0.58, "safety_yellow")
    # Black epoxy workdeck (0.885..0.935)
    mg.box(ua - 0.02, ub + 0.02, va - 0.02, vb + 0.02, z0 + 0.885, z0 + 0.935, "epoxy_black")
    # Hood side cheeks, interior white baffle wall, & upper exhaust fascia header (Z = 0.94 .. 2.38)
    mg.box(ua, ub, va, va + 0.12, z0 + 0.94, z0 + 2.38, "hood_cream")
    mg.box(ua, ub, vb - 0.12, vb, z0 + 0.94, z0 + 2.38, "hood_cream")
    if face_u > 0:
        mg.box(ua, ua + 0.14, va + 0.125, vb - 0.125, z0 + 0.94, z0 + 2.38, "hood_cream")
        mg.box(ua + 0.145, ua + 0.17, va + 0.16, vb - 0.16, z0 + 1.12, z0 + 2.15, "whiteboard")
        mg.box(ub - 0.16, ub, va + 0.125, vb - 0.125, z0 + 1.92, z0 + 2.38, "hood_cream")
        mg.box(ub + 0.004, ub + 0.022, va + 0.02, va + 0.10, z0 + 1.65, z0 + 1.82, "screen_ui")
        mg.box(ub - 0.075, ub - 0.068, va + 0.13, vb - 0.13, z0 + 1.44, z0 + 1.915, "glass_clear")
        mg.box(ub - 0.095, ub - 0.055, va + 0.13, vb - 0.13, z0 + 1.40, z0 + 1.438, "stainless")
    else:
        mg.box(ub - 0.14, ub, va + 0.125, vb - 0.125, z0 + 0.94, z0 + 2.38, "hood_cream")
        mg.box(ub - 0.17, ub - 0.145, va + 0.16, vb - 0.16, z0 + 1.12, z0 + 2.15, "whiteboard")
        mg.box(ua, ua + 0.16, va + 0.125, vb - 0.125, z0 + 1.92, z0 + 2.38, "hood_cream")
        mg.box(ua - 0.022, ua - 0.004, va + 0.02, va + 0.10, z0 + 1.65, z0 + 1.82, "screen_ui")
        mg.box(ua + 0.068, ua + 0.075, va + 0.13, vb - 0.13, z0 + 1.44, z0 + 1.915, "glass_clear")
        mg.box(ua + 0.055, ua + 0.095, va + 0.13, vb - 0.13, z0 + 1.40, z0 + 1.438, "stainless")
    # Hood ceiling + bright interior fume-hood fluorescent strip + exhaust plenum duct rising cleanly below ceiling!
    mg.box(ua, ub, va, vb, z0 + 2.385, z0 + 2.48, "hood_cream")
    mg.box(uc - 0.15, uc + 0.15, va + 0.22, vb - 0.22, z0 + 2.32, z0 + 2.38, "light_troffer")
    mg.box(uc - 0.24, uc + 0.24, vc - 0.42, vc + 0.42, z0 + 2.485, z0 + CEIL_H - 0.026, "stainless")
    # Translucent borosilicate flasks & reagent bottles inside hood
    add_glass_flask(mg, uc, vc - 0.36, z0 + 0.938, "erlenmeyer", "glassware_clear", 1.15)
    add_glass_flask(mg, uc, vc - 0.05, z0 + 0.938, "beaker", "glassware_blue", 1.10)
    add_glass_flask(mg, uc, vc + 0.30, z0 + 0.938, "bottle", "glassware_amber", 1.20)


def add_safety_cabinet(mg: MeshGroup, u0, u1, v0, v1, z0, mat_key="safety_yellow", face_u=-1.0):
    """Detailed yellow flammable / blue corrosive lab safety cabinet with double doors, pulls, & hazard sign."""
    mg.box(u0, u1, v0, v1, z0 + 0.009, z0 + 1.65, mat_key)
    vm = 0.5 * (v0 + v1)
    uf = u0 if face_u < 0 else u1
    df = -1.0 if face_u < 0 else +1.0
    # Subtle door seam & dark recessed handles
    mg.box(min(uf + df * 0.004, uf + df * 0.012), max(uf + df * 0.004, uf + df * 0.012),
           vm - 0.010, vm + 0.010, z0 + 0.08, z0 + 1.58, "black_iron")
    for hv in (vm - 0.09, vm + 0.09):
        mg.box(min(uf + df * 0.004, uf + df * 0.028), max(uf + df * 0.004, uf + df * 0.028),
               hv - 0.014, hv + 0.014, z0 + 0.85, z0 + 1.02, "stainless")
    # Red/white flammable or corrosive label plaque
    mg.box(min(uf + df * 0.004, uf + df * 0.014), max(uf + df * 0.004, uf + df * 0.014),
           vm - 0.24, vm + 0.24, z0 + 1.18, z0 + 1.42, "whiteboard")
    mg.box(min(uf + df * 0.015, uf + df * 0.020), max(uf + df * 0.015, uf + df * 0.020),
           vm - 0.18, vm + 0.18, z0 + 1.24, z0 + 1.36, "safety_red")


def add_eyewash_station(mg: MeshGroup, uw, vw, z0, face_u=-1.0):
    """Wall-mounted stainless/green emergency safety shower & eyewash station."""
    df = -1.0 if face_u < 0 else +1.0
    mg.cyl(uw + df * 0.18, vw, z0 + 0.02, z0 + 2.28, 0.022, 10, "safety_green")
    mg.cyl(uw + df * 0.34, vw, z0 + 2.18, z0 + 2.28, 0.11, 14, "safety_yellow", r_top=0.04)
    mg.cyl(uw + df * 0.28, vw, z0 + 0.96, z0 + 1.04, 0.15, 14, "safety_yellow", r_top=0.16)
    mg.box(min(uw + df * 0.01, uw + df * 0.03), max(uw + df * 0.01, uw + df * 0.03),
           vw - 0.16, vw + 0.16, z0 + 1.48, z0 + 1.76, "safety_green")


def add_lab_island_bench(mg: MeshGroup, uc, vc, z0, length_v=5.40, width_u=1.45, with_stools=True):
    """INT-4: Detailed double-sided Purdue chemistry island lab bench with recessed oak cabinet doors,
    stacked drawers, stainless pulls, knee spaces, black epoxy top, 2-tier reagent rack, translucent
    borosilicate glassware (Erlenmeyers, beakers, amber/blue bottles), recessed cup-sink & gooseneck faucet!"""
    ua, ub = uc - 0.5 * width_u, uc + 0.5 * width_u
    va, vb = vc - 0.5 * length_v, vc + 0.5 * length_v
    # Recessed black toe-kick + core oak carcass + black epoxy resin countertop w/ subtle overhang
    mg.box(ua + 0.09, ub - 0.09, va + 0.06, vb - 0.06, z0 + EPS, z0 + 0.10, "black_iron")
    mg.box(ua + 0.05, ub - 0.05, va + 0.04, vb - 0.04, z0 + 0.105, z0 + 0.88, "oak_casework")
    mg.box(ua, ub, va, vb, z0 + 0.885, z0 + 0.94, "epoxy_black")

    # Detailed oak drawer fronts, cabinet doors, & stainless pulls along BOTH long faces!
    n_bays = max(4, int(round((length_v - 0.30) / 0.85)))
    bay_len = (length_v - 0.24) / n_bays
    for side_u in (-1.0, +1.0):
        u_face = (ub - 0.05) if side_u > 0 else (ua + 0.05)
        u_p0 = min(u_face + side_u * 0.004, u_face + side_u * 0.024)
        u_p1 = max(u_face + side_u * 0.004, u_face + side_u * 0.024)
        u_h0 = min(u_face + side_u * 0.026, u_face + side_u * 0.042)
        u_h1 = max(u_face + side_u * 0.026, u_face + side_u * 0.042)
        for bi in range(n_bays):
            bva = va + 0.12 + bi * bay_len + 0.022
            bvb = va + 0.12 + (bi + 1) * bay_len - 0.022
            bvc = 0.5 * (bva + bvb)
            if bi == n_bays // 2:
                # Recessed knee-space apron drawer (dark shadow recess below single top drawer)
                mg.box(u_p0, u_p1, bva, bvb, z0 + 0.72, z0 + 0.855, "oak_panel")
                mg.box(u_h0, u_h1, bvc - 0.09, bvc + 0.09, z0 + 0.78, z0 + 0.80, "stainless")
                mg.box(min(u_face + side_u * 0.002, u_face + side_u * 0.010),
                       max(u_face + side_u * 0.002, u_face + side_u * 0.010),
                       bva, bvb, z0 + 0.11, z0 + 0.70, "black_iron")
            elif bi % 2 == 0:
                # Top drawer + double lower cabinet doors with stainless pulls
                mg.box(u_p0, u_p1, bva, bvb, z0 + 0.72, z0 + 0.855, "oak_panel")
                mg.box(u_h0, u_h1, bvc - 0.09, bvc + 0.09, z0 + 0.78, z0 + 0.80, "stainless")
                mg.box(u_p0, u_p1, bva, bvc - 0.012, z0 + 0.13, z0 + 0.695, "oak_panel")
                mg.box(u_p0, u_p1, bvc + 0.012, bvb, z0 + 0.13, z0 + 0.695, "oak_panel")
                mg.box(u_h0, u_h1, bvc - 0.075, bvc - 0.055, z0 + 0.54, z0 + 0.65, "stainless")
                mg.box(u_h0, u_h1, bvc + 0.055, bvc + 0.075, z0 + 0.54, z0 + 0.65, "stainless")
            else:
                # 4-tier lab glassware drawer stack with crisp horizontal stainless pulls
                for dz0, dz1 in ((0.13, 0.29), (0.31, 0.47), (0.49, 0.67), (0.69, 0.855)):
                    mg.box(u_p0, u_p1, bva, bvb, z0 + dz0, z0 + dz1, "oak_panel")
                    zm = z0 + 0.5 * (dz0 + dz1)
                    mg.box(u_h0, u_h1, bvc - 0.09, bvc + 0.09, zm - 0.010, zm + 0.010, "stainless")

    # Central elevated 2-tier steel/epoxy reagent shelf rack (stops short of end sink!)
    ra_v, rb_v = va + 0.55, vb - 0.95
    for sv in (ra_v + 0.10, 0.5 * (ra_v + rb_v), rb_v - 0.10):
        mg.box(uc - 0.03, uc + 0.03, sv - 0.03, sv + 0.03, z0 + 0.945, z0 + 1.56, "stainless")
    mg.box(uc - 0.22, uc + 0.22, ra_v, rb_v, z0 + 1.24, z0 + 1.275, "epoxy_black")
    mg.box(uc - 0.22, uc + 0.22, ra_v, rb_v, z0 + 1.54, z0 + 1.575, "epoxy_black")
    # Translucent borosilicate Erlenmeyer flasks, beakers, & reagent bottles on shelves AND worktop!
    styles = ("erlenmeyer", "beaker", "bottle")
    gmats = ("glassware_clear", "glassware_amber", "glassware_blue", "glassware_green")
    for k in range(5):
        bv = ra_v + 0.28 + k * ((rb_v - ra_v - 0.56) / 4.0)
        add_glass_flask(mg, uc - 0.10, bv, z0 + 1.278, styles[k % 3], gmats[k % 4], 0.98)
        add_glass_flask(mg, uc + 0.09, bv + 0.10, z0 + 1.578, styles[(k + 1) % 3], gmats[(k + 2) % 4], 0.94)
        if k in (1, 3):
            add_glass_flask(mg, uc - 0.36, bv + 0.18, z0 + 0.942, "erlenmeyer", "glassware_clear", 1.05)
            add_glass_flask(mg, uc + 0.38, bv - 0.14, z0 + 0.942, "beaker", "glassware_blue", 0.95)
    # End cup-sink basin, stainless rim, & curved gooseneck stainless laboratory faucet + turret valves
    mg.box(uc - 0.28, uc + 0.28, vb - 0.68, vb - 0.16, z0 + 0.942, z0 + 0.962, "stainless")
    mg.box(uc - 0.22, uc + 0.22, vb - 0.62, vb - 0.22, z0 + 0.963, z0 + 0.968, "black_iron")
    mg.cyl(uc, vb - 0.74, z0 + 0.942, z0 + 1.26, 0.018, 10, "stainless")
    mg.beam((uc, vb - 0.74, z0 + 1.26), (uc, vb - 0.64, z0 + 1.32), 0.024, 0.024, "stainless")
    mg.beam((uc, vb - 0.64, z0 + 1.32), (uc, vb - 0.52, z0 + 1.20), 0.022, 0.022, "stainless")
    if with_stools:
        for side_u in (-1.0, +1.0):
            for dv in (-1.60, 0.0, +1.60):
                add_lab_stool(mg, uc + side_u * (0.5 * width_u + 0.38), vc + dv, z0)


def add_nmr_cryostat(mg: MeshGroup, uc, vc, z0):
    """INT-4: Realistic Bruker Ascend 500 MHz Superconducting NMR Spectrometer Cryostat (grounded in
    purdue_chem_facilities4.jpg!): cream-white cylindrical dewar on 3 vibration-isolation legs,
    top cryogenic turret stacks, curved draped catenary stanchion chains, & 4-icon magnetic hazard placard!"""
    for k in range(3):
        ang = 2 * math.pi * k / 3.0 + 0.3
        lx, ly = uc + 0.42 * math.cos(ang), vc + 0.42 * math.sin(ang)
        mg.cyl(lx, ly, z0 + EPS, z0 + 0.62, 0.065, 12, "black_iron")
        mg.cyl(lx, ly, z0 + EPS, z0 + 0.08, 0.11, 12, "stainless")
    # Main cream-white cryostat vessel (32-seg smooth cylinder!) + stainless trim rings + yellow magnet decal
    mg.cyl(uc, vc, z0 + 0.62, z0 + 1.88, 0.52, 32, "nmr_cream")
    mg.cyl(uc, vc, z0 + 0.628, z0 + 0.70, 0.535, 32, "stainless")
    mg.cyl(uc, vc, z0 + 1.82, z0 + 1.872, 0.535, 32, "stainless")
    mg.cyl(uc, vc, z0 + 1.90, z0 + 2.02, 0.50, 32, "nmr_cream", r_top=0.34)
    # Subtle Bruker badge & yellow warning triangle on cryostat front (-V)
    mg.box(uc - 0.12, uc + 0.12, vc - 0.532, vc - 0.520, z0 + 1.48, z0 + 1.56, "safety_blue")
    mg.box(uc + 0.16, uc + 0.28, vc - 0.515, vc - 0.500, z0 + 0.80, z0 + 0.92, "safety_yellow")
    # Central upper sample bore & dual cryogenic fill turrets (Bruker Ascend signature!)
    mg.cyl(uc, vc, z0 + 2.02, z0 + 2.48, 0.085, 16, "stainless")
    for du in (-0.24, +0.24):
        mg.cyl(uc + du, vc, z0 + 1.98, z0 + 2.42, 0.048, 14, "black_iron")
        mg.cyl(uc + du, vc, z0 + 2.42, z0 + 2.52, 0.056, 14, "safety_red")
    # Floor 5-Gauss magnetic-field safety stanchion posts (4 corners) + GRACEFULLY DRAPED CATENARY CHAINS!
    rad_s = 1.15
    posts = [(uc - rad_s, vc - rad_s), (uc + rad_s, vc - rad_s),
             (uc + rad_s, vc + rad_s), (uc - rad_s, vc + rad_s)]
    for pu, pv in posts:
        mg.cyl(pu, pv, z0 + EPS, z0 + 0.06, 0.11, 12, "black_iron")
        mg.cyl(pu, pv, z0 + 0.06, z0 + 0.92, 0.028, 10, "black_iron")
    n_seg = 8
    sag = 0.22
    for k in range(4):
        p0, p1 = posts[k], posts[(k + 1) % 4]
        for s in range(n_seg):
            t0, t1 = s / n_seg, (s + 1) / n_seg
            u0_c = p0[0] + (p1[0] - p0[0]) * t0
            v0_c = p0[1] + (p1[1] - p0[1]) * t0
            z0_c = z0 + 0.86 - sag * 4.0 * t0 * (1.0 - t0)
            u1_c = p0[0] + (p1[0] - p0[0]) * t1
            v1_c = p0[1] + (p1[1] - p0[1]) * t1
            z1_c = z0 + 0.86 - sag * 4.0 * t1 * (1.0 - t1)
            mg.beam((u0_c, v0_c, z0_c), (u1_c, v1_c, z1_c), 0.024, 0.024, "whiteboard" if s % 2 == 0 else "precast_light")
    # Authentic 4-icon Strong Magnetic Field Prohibition Placard mounted on South (-V) stanchion (purdue_chem_facilities4.jpg!)
    mg.box(uc - 0.36, uc + 0.36, vc - rad_s - 0.015, vc - rad_s + 0.015, z0 + 0.52, z0 + 1.00, "whiteboard")
    # 2x2 grid of red prohibition rings + diagonal red slash + dark center icons
    for ix, du_i in enumerate((-0.14, +0.14)):
        for iz, dz_i in enumerate((0.86, 0.65)):
            ic_u, ic_z = uc + du_i, z0 + dz_i
            vf_p = vc - rad_s - 0.018
            # Red circular border approximated by 8 crisp segments around center icon
            r_ic = 0.072
            for seg in range(8):
                a0 = 2 * math.pi * seg / 8.0
                a1 = 2 * math.pi * (seg + 1) / 8.0
                mg.beam((ic_u + r_ic * math.cos(a0), vf_p, ic_z + r_ic * math.sin(a0)),
                        (ic_u + r_ic * math.cos(a1), vf_p, ic_z + r_ic * math.sin(a1)), 0.008, 0.016, "safety_red")
            mg.beam((ic_u - 0.052, vf_p - 0.003, ic_z + 0.052),
                    (ic_u + 0.052, vf_p - 0.003, ic_z - 0.052), 0.008, 0.015, "safety_red")
            mg.box(ic_u - 0.030, ic_u + 0.030, vf_p - 0.001, vf_p + 0.003, ic_z - 0.025, ic_z + 0.025, "black_iron")


def add_office_desk(mg: MeshGroup, uc, vc, z0, face_v=+1.0, screen_mat="screen_ui"):
    """Office desk with paneled oak drawers & silver pulls, realistic UI monitor, keyboard, & connected ergo chair."""
    mg.box(uc - 0.78, uc + 0.78, vc - 0.38, vc + 0.38, z0 + 0.71, z0 + 0.76, "oak_casework")
    mg.box(uc - 0.74, uc - 0.36, vc - 0.34, vc + 0.34, z0 + EPS, z0 + 0.705, "oak_casework")
    mg.box(uc + 0.36, uc + 0.74, vc - 0.34, vc + 0.34, z0 + EPS, z0 + 0.705, "oak_casework")
    # Recessed drawer fronts & brushed steel pulls on both pedestals facing the chair!
    df_v = vc - face_v * 0.34
    d_in = -face_v
    for pu_a, pu_b in ((uc - 0.71, uc - 0.39), (uc + 0.39, uc + 0.71)):
        puc = 0.5 * (pu_a + pu_b)
        for dz0, dz1 in ((0.06, 0.28), (0.30, 0.49), (0.51, 0.68)):
            mg.box(pu_a, pu_b, min(df_v + d_in * 0.004, df_v + d_in * 0.018),
                   max(df_v + d_in * 0.004, df_v + d_in * 0.018), z0 + dz0, z0 + dz1, "oak_panel")
            zm = z0 + 0.5 * (dz0 + dz1)
            mg.box(puc - 0.06, puc + 0.06, min(df_v + d_in * 0.020, df_v + d_in * 0.032),
                   max(df_v + d_in * 0.020, df_v + d_in * 0.032), zm - 0.008, zm + 0.008, "stainless")
    mv = vc + face_v * 0.16
    mg.box(uc - 0.28, uc + 0.28, mv - 0.02, mv + 0.02, z0 + 0.88, z0 + 1.22, "black_iron")
    mg.box(uc - 0.255, uc + 0.255, min(mv - face_v * 0.025, mv - face_v * 0.021),
           max(mv - face_v * 0.025, mv - face_v * 0.021), z0 + 0.905, z0 + 1.195, screen_mat)
    mg.box(uc - 0.04, uc + 0.04, mv - 0.03, mv + 0.03, z0 + 0.765, z0 + 0.875, "stainless")
    mg.box(uc - 0.22, uc + 0.22, vc - face_v * 0.12 - 0.07, vc - face_v * 0.12 + 0.07, z0 + 0.765, z0 + 0.785, "black_iron")
    add_ergo_chair(mg, uc, vc - face_v * 0.64, z0, face_uv=(0.0, face_v))


def add_credenza_v(mg: MeshGroup, u0, u1, v_wall, z0, face_v=+1.0):
    """INT-3: Detailed paneled oak office credenza/bookcase with recessed toe-kick, doors, shelves & pulls."""
    va = v_wall + (0.01 if face_v > 0 else -0.52)
    vb = v_wall + (0.52 if face_v > 0 else -0.01)
    v_front = vb if face_v > 0 else va
    # Recessed toe-kick, oak carcass, & slightly overhanging laminated counter top
    mg.box(u0 + 0.04, u1 - 0.04, va + 0.04, vb - 0.04, z0 + EPS, z0 + 0.09, "black_iron")
    mg.box(u0, u1, va, vb, z0 + 0.095, z0 + 0.88, "oak_casework")
    mg.box(u0 - 0.02, u1 + 0.02, va - 0.015, vb + 0.015, z0 + 0.885, z0 + 0.935, "dark_oak")
    # Individual recessed cabinet doors & brushed steel pulls along front face
    n_doors = max(3, int(round((u1 - u0) / 0.72)))
    dw = (u1 - u0 - 0.12) / n_doors
    for k in range(n_doors):
        da = u0 + 0.06 + k * dw + 0.016
        db = u0 + 0.06 + (k + 1) * dw - 0.016
        dc = 0.5 * (da + db)
        mg.box(da, db, min(v_front + face_v * 0.004, v_front + face_v * 0.020),
               max(v_front + face_v * 0.004, v_front + face_v * 0.020), z0 + 0.12, z0 + 0.84, "oak_panel")
        mg.box(dc - 0.055, dc + 0.055, min(v_front + face_v * 0.022, v_front + face_v * 0.036),
               max(v_front + face_v * 0.022, v_front + face_v * 0.036), z0 + 0.74, z0 + 0.76, "stainless")
    # Neat stack of binders/reference volumes sitting on credenza top
    for k, bm in enumerate(("safety_blue", "safety_red", "dark_oak", "safety_blue", "black_iron")):
        bu = u0 + 0.45 + k * 0.09
        if bu + 0.08 < u1 - 0.30:
            mg.box(bu, bu + 0.065, va + 0.12, vb - 0.10, z0 + 0.94, z0 + 1.24, bm)


def add_conf_table(mg: MeshGroup, uc, vc, z0, len_u=5.20, wid_v=1.65, n_side=5):
    """INT-3: Architectural chamfered oak conference table with sleek twin brushed-steel pedestals,
    center AV/power grommets, & connected ergonomic swivel chairs."""
    # Layered oak table top with dark underside apron
    mg.box(uc - 0.5 * len_u + 0.04, uc + 0.5 * len_u - 0.04, vc - 0.5 * wid_v + 0.04, vc + 0.5 * wid_v - 0.04, z0 + 0.695, z0 + 0.735, "dark_oak")
    mg.box(uc - 0.5 * len_u, uc + 0.5 * len_u, vc - 0.5 * wid_v, vc + 0.5 * wid_v, z0 + 0.738, z0 + 0.785, "oak_casework")
    # Recessed black AV/power grommet trays down table centerline
    for gu in (-0.24 * len_u, 0.0, +0.24 * len_u):
        mg.box(uc + gu - 0.16, uc + gu + 0.16, vc - 0.08, vc + 0.08, z0 + 0.786, z0 + 0.794, "black_iron")
    # Sleek architectural tubular steel & dark-bronze T-pedestals (replaces bulky black slab!)
    n_ped = 3 if len_u > 6.5 else 2
    for pi in range(n_ped):
        pu = uc - 0.34 * len_u + pi * (0.68 * len_u / max(1, n_ped - 1))
        mg.box(pu - 0.06, pu + 0.06, vc - 0.36 * wid_v, vc + 0.36 * wid_v, z0 + EPS, z0 + 0.055, "black_iron")
        mg.cyl(pu, vc - 0.22 * wid_v, z0 + 0.055, z0 + 0.692, 0.052, 14, "stainless")
        mg.cyl(pu, vc + 0.22 * wid_v, z0 + 0.055, z0 + 0.692, 0.052, 14, "stainless")
        mg.box(pu - 0.04, pu + 0.04, vc - 0.22 * wid_v, vc + 0.22 * wid_v, z0 + 0.22, z0 + 0.27, "black_iron")
    for sv in (-1.0, +1.0):
        cv = vc + sv * (0.5 * wid_v + 0.42)
        for k in range(n_side):
            cu = uc - 0.5 * len_u + (k + 0.5) * (len_u / n_side)
            add_ergo_chair(mg, cu, cv, z0, face_uv=(0.0, -sv))


def add_open_shaft_stairwell(mg: MeshGroup, u0, u1, v0, v1, n_floors=5):
    """INT-2: 100% open-shaft walkable 5-story switchback stairwell with MONOLITHIC SMOOTH SLOPED
    concrete stair soffits sealed flush to CMU walls (ZERO sawtooth underside gaps or notches!)."""
    um = 0.5 * (u0 + u1)
    v_n_lnd = v1 - 1.25   # Corridor-side landing edge
    v_s_lnd = v0 + 1.15   # South half-landing edge
    span_v = v_n_lnd - v_s_lnd

    # Ground-floor stairwell base slab (Z = 0.008..0.040, strictly clear of concrete curb Z=0.00!)
    mg.box(u0 + EPS, u1 - EPS, v0 + EPS, v1 - EPS, 0.008, 0.04, "terrazzo")

    for fl in range(n_floors):
        zf = FLOOR_ZS[fl]
        zf_s = 0.04 if fl == 0 else zf
        if fl > 0:
            mg.box(u0 + EPS, u1 - EPS, v_n_lnd, v1 - EPS, zf - 0.22, zf, "terrazzo")
            if fl == n_floors - 1:
                mg.box(u0 + 0.06, u1 - 0.06, v_n_lnd - 0.03, v_n_lnd + 0.03, zf + 0.96, zf + 1.03, "dark_oak")
                for k in range(8):
                    bu = u0 + 0.12 + (u1 - u0 - 0.24) * (k / 7.0)
                    mg.box(bu - 0.015, bu + 0.015, v_n_lnd - 0.015, v_n_lnd + 0.015, zf + EPS, zf + 0.955, "black_iron")
        if fl < n_floors - 1:
            z_mid = zf + 0.5 * FL_H
            z_nxt = FLOOR_ZS[fl + 1]
            # Intermediate South half-landing sealed cleanly flush to CMU walls (only 5 mm coplanar gap!)
            mg.box(u0 + EPS, u1 - EPS, v0 + EPS, v_s_lnd, z_mid - 0.22, z_mid, "terrazzo")
            # Monolithic smooth-soffit Flight 1 (West half: u0+EPS .. um-0.06): climbs v_n_lnd (zf_s) -> v_s_lnd (z_mid)
            mg.stair_flight(u0 + EPS, um - 0.06, v_n_lnd, v_s_lnd, zf_s, z_mid, n_steps=9, waist=0.22, mat_key="terrazzo")
            # Monolithic smooth-soffit Flight 2 (East half: um+0.06 .. u1-EPS): climbs v_s_lnd (z_mid) -> v_n_lnd (z_nxt)
            mg.stair_flight(um + 0.06, u1 - EPS, v_s_lnd, v_n_lnd, z_mid, z_nxt, n_steps=9, waist=0.22, mat_key="terrazzo")
            # Continuous sloped oak handrails & vertical steel balusters on BOTH flights!
            mg.beam((um - 0.09, v_n_lnd, zf_s + 0.94), (um - 0.09, v_s_lnd, z_mid + 0.94), 0.05, 0.05, "dark_oak")
            mg.beam((um + 0.09, v_s_lnd, z_mid + 0.94), (um + 0.09, v_n_lnd, z_nxt + 0.94), 0.05, 0.05, "dark_oak")
            for k in range(6):
                f = k / 5.0
                bv1 = v_n_lnd - f * span_v
                bz1 = zf_s + f * (z_mid - zf_s)
                mg.box(um - 0.105, um - 0.075, bv1 - 0.015, bv1 + 0.015, bz1 + 0.01, bz1 + 0.91, "black_iron")
                bv2 = v_s_lnd + f * span_v
                bz2 = z_mid + f * (z_nxt - z_mid)
                mg.box(um + 0.075, um + 0.105, bv2 - 0.015, bv2 + 0.015, bz2 + 0.01, bz2 + 0.91, "black_iron")


# ---------------------------------------------------------------------------
# Interior Part 1: Structural Floor Slabs, Ceilings, Spine Corridors,
# 3 Open-Shaft Stairwells (H/J/K), 3 Elevators (E/F/G), & Restrooms (43/45)
# ---------------------------------------------------------------------------
def build_interior_core(mats, col, root):
    mg = MeshGroup("BRWN_Interior_Core", mats)

    u_in_w = U_MAIN_W + T_EXT
    u_in_e = U_MAIN_E - T_EXT
    v_in_s = V_MAIN_S + T_EXT
    v_in_n = V_MAIN_N - T_EXT

    # --- 1. ALL 5 FLOOR SLABS & ACOUSTIC CEILINGS (CUT 100% OPEN OVER ALL 3 STAIRWELL SHAFTS!) ---
    for fl in range(5):
        zf = FLOOR_ZS[fl]
        zb = 0.008 if fl == 0 else (zf - SLAB_T + 0.008)
        zt = 0.04 if fl == 0 else zf
        zc0 = zf + CEIL_H
        zc1 = zf + CEIL_H + 0.045

        # Main block divided cleanly around Center Stairwell J (inset ceiling 2.8cm inside slab -> ZERO edge coplanars!)
        mg.box(u_in_w + 0.01, u_in_e - 0.01, V_CORR_S, v_in_n - 0.01, zb, zt, "terrazzo")
        mg.box(u_in_w + 0.028, u_in_e - 0.028, V_CORR_S + 0.01, v_in_n - 0.028, zc0, zc1, "ceiling")
        mg.box(u_in_w + 0.01, ST_C_U0 - 0.01, v_in_s + 0.01, V_CORR_S - 0.01, zb, zt, "terrazzo")
        mg.box(ST_C_U1 + 0.01, u_in_e - 0.01, v_in_s + 0.01, V_CORR_S - 0.01, zb, zt, "terrazzo")
        mg.box(ST_C_U0, ST_C_U1, v_in_s + 0.01, ST_C_V0 - 0.01, zb, zt, "terrazzo")
        mg.box(u_in_w + 0.028, ST_C_U0 - 0.028, v_in_s + 0.028, V_CORR_S - 0.028, zc0, zc1, "ceiling")
        mg.box(ST_C_U1 + 0.028, u_in_e - 0.028, v_in_s + 0.028, V_CORR_S - 0.028, zc0, zc1, "ceiling")
        mg.box(ST_C_U0 + 0.018, ST_C_U1 - 0.018, v_in_s + 0.028, ST_C_V0 - 0.028, zc0, zc1, "ceiling")

        # West Stairwell Wing (North half solid floor/ceiling; South half is OPEN Stairwell H shaft!)
        mg.box(U_WS_W + T_EXT + 0.01, u_in_w - 0.01, V_CORR_S, V_WS_N - T_EXT - 0.01, zb, zt, "terrazzo")
        mg.box(U_WS_W + T_EXT + 0.028, u_in_w - 0.028, V_CORR_S + 0.01, V_WS_N - T_EXT - 0.028, zc0, zc1, "ceiling")

        # East Stairwell Wing (North half + west of Stairwell K solid; East South half is OPEN Stairwell K shaft!)
        mg.box(u_in_e + 0.01, U_ES_E - T_EXT - 0.01, V_CORR_S, V_ES_N - T_EXT - 0.01, zb, zt, "terrazzo")
        mg.box(u_in_e + 0.01, ST_E_U0 - 0.01, V_ES_S + T_EXT + 0.01, V_CORR_S - 0.01, zb, zt, "terrazzo")
        mg.box(u_in_e + 0.028, U_ES_E - T_EXT - 0.028, V_CORR_S + 0.01, V_ES_N - T_EXT - 0.028, zc0, zc1, "ceiling")
        mg.box(u_in_e + 0.028, ST_E_U0 - 0.028, V_ES_S + T_EXT + 0.028, V_CORR_S - 0.028, zc0, zc1, "ceiling")

        # Wetherill Bridge Connector Floors 2, 3, 4 ONLY! (strictly clear of exterior soffit!)
        if fl in (1, 2, 3):
            mg.box(U_BR_W + 0.27, U_WS_W + T_EXT - 0.01, V_BR_S + T_EXT + 0.01, V_BR_N - T_EXT - 0.01, zb, zt, "terrazzo")
            mg.box(U_BR_W + 0.29, U_WS_W + T_EXT - 0.028, V_BR_S + T_EXT + 0.028, V_BR_N - T_EXT - 0.028, zc0, zc1, "ceiling")

        # Top-floor stairwell shaft ceilings (at Z_F5 + CEIL_H so roof plenum is cleanly sealed!)
        if fl == 4:
            mg.box(ST_W_U0 + 0.01, ST_W_U1 - 0.01, ST_W_V0 + 0.01, ST_W_V1 - 0.01, zc0, zc1, "ceiling")
            mg.box(ST_C_U0 + 0.01, ST_C_U1 - 0.01, ST_C_V0 + 0.01, ST_C_V1 - 0.01, zc0, zc1, "ceiling")
            mg.box(ST_E_U0 + 0.01, ST_E_U1 - 0.01, ST_E_V0 + 0.01, ST_E_V1 - 0.01, zc0, zc1, "ceiling")

    # --- 2. BUILD ALL 3 OPEN-SHAFT 5-STORY WALKABLE STAIRWELLS (H, J, K) ---
    add_open_shaft_stairwell(mg, ST_W_U0, ST_W_U1, ST_W_V0, ST_W_V1, n_floors=5)
    add_open_shaft_stairwell(mg, ST_C_U0, ST_C_U1, ST_C_V0, ST_C_V1, n_floors=5)
    add_open_shaft_stairwell(mg, ST_E_U0, ST_E_U1, ST_E_V0, ST_E_V1, n_floors=5)

    # --- 3. STAIRWELL ENCLOSURES, 3 ELEVATORS (E/F/G), RESTROOMS (43/45), & SPINE CORRIDORS ---
    for fl in range(5):
        zf = FLOOR_ZS[fl]
        zf_top = zf + (0.04 if fl == 0 else 0.0)
        zw_bot = zf_top + 0.022    # Strictly above baseboard (0.017) & tiles (0.014) -> ZERO CMU coplanars!
        zc = zf + CEIL_H - 0.008

        # Stairwell H (West) north wall on V_CORR_S
        add_punched_wall_v(mg, ST_W_U0, ST_W_U1, V_CORR_S - 0.16, V_CORR_S, zw_bot, zc,
                           [(-35.20, -34.08, zf_top, zf_top + 2.24)], "cmu_wall")
        add_framed_door_v(mg, -34.64, V_CORR_S - 0.08, zf_top, w=1.12, plaque=True)
        mg.box(ST_W_U1 - 0.16, ST_W_U1, ST_W_V0, V_CORR_S - 0.168, zw_bot, zc, "cmu_wall")

        # Center Stair J enclosure (u = +2.35 .. +5.15, v = -6.20 .. -1.63)
        add_punched_wall_v(mg, ST_C_U0, ST_C_U1, V_CORR_S - 0.16, V_CORR_S, zw_bot, zc,
                           [(+3.18, +4.30, zf_top, zf_top + 2.24)], "cmu_wall")
        add_framed_door_v(mg, +3.74, V_CORR_S - 0.08, zf_top, w=1.12, plaque=True)
        mg.box(ST_C_U0 - 0.16, ST_C_U0, ST_C_V0, V_CORR_S - 0.168, zw_bot, zc, "cmu_wall")
        mg.box(ST_C_U1, ST_C_U1 + 0.16, ST_C_V0, V_CORR_S - 0.168, zw_bot, zc, "cmu_wall")
        mg.box(ST_C_U0 - 0.16, ST_C_U1 + 0.16, ST_C_V0 - 0.16, ST_C_V0 - 0.006, zw_bot, zc, "cmu_wall")

        # East Stair K enclosure (u = +51.90 .. +55.63, v = -8.72 .. -1.63)
        add_punched_wall_v(mg, ST_E_U0, ST_E_U1, V_CORR_S - 0.16, V_CORR_S, zw_bot, zc,
                           [(+53.15, +54.27, zf_top, zf_top + 2.24)], "cmu_wall")
        add_framed_door_v(mg, +53.71, V_CORR_S - 0.08, zf_top, w=1.12, plaque=True)
        mg.box(ST_E_U0 - 0.16, ST_E_U0, ST_E_V0, V_CORR_S - 0.168, zw_bot, zc, "cmu_wall")

        # 2 Passenger Elevators (E & F: u = -2.40 .. +2.345 -> SEALS 4 cm Lobby dark sliver cleanly!)
        add_punched_wall_v(mg, -2.40, ST_C_U0 - 0.006, V_CORR_S - 0.16, V_CORR_S, zw_bot, zc,
                           [(-1.75, -0.55, zf_top, zf_top + 2.24), (+0.45, +1.65, zf_top, zf_top + 2.24)], "cmu_wall")
        mg.box(-2.56, -2.40, -4.20, V_CORR_S - 0.168, zw_bot, zc, "cmu_wall")
        mg.box(-2.56, ST_C_U0 - 0.168, -4.36, -4.20, zw_bot, zc, "cmu_wall")
        # Finished stainless cab floor & illuminated cab ceiling inside Elevators E/F
        mg.box(-2.36, +2.14, -4.16, V_CORR_S - 0.20, zf_top + 0.004, zf_top + 0.014, "restroom_tile")
        mg.box(-1.80, +1.70, -3.50, -2.30, zf + CEIL_H - 0.032, zf + CEIL_H - 0.008, "light_troffer")
        for eu in (-1.15, +1.05):
            mg.box(eu - 0.60, eu + 0.60, V_CORR_S - 0.14, V_CORR_S - 0.04, zf_top + 0.022, zf_top + 2.24, "stainless")
            mg.box(eu - 0.015, eu + 0.015, V_CORR_S - 0.038, V_CORR_S - 0.025, zf_top + 0.024, zf_top + 2.22, "black_iron")
            mg.box(eu - 0.65, eu + 0.65, V_CORR_S - 0.168, V_CORR_S + 0.02, zf_top + 2.245, zf_top + 2.34, "bronze")
        mg.box(-0.14, +0.04, V_CORR_S + EPS, V_CORR_S + 0.025, zf_top + 1.12, zf_top + 1.38, "stainless")

        # 1 Freight Elevator (G: u = +8.80 .. +11.60, v = -4.60 .. -1.63) with finished cab interior!
        add_punched_wall_v(mg, +8.80, +11.60, V_CORR_S - 0.16, V_CORR_S, zw_bot, zc,
                           [(+9.45, +10.95, zf_top, zf_top + 2.32)], "cmu_wall")
        mg.box(+8.64, +8.80, -4.60, V_CORR_S - 0.168, zw_bot, zc, "cmu_wall")
        mg.box(+11.60, +11.76, -4.60, V_CORR_S - 0.168, zw_bot, zc, "cmu_wall")
        mg.box(+8.64, +11.76, -4.76, -4.606, zw_bot, zc, "cmu_wall")
        mg.box(+8.84, +11.56, -4.56, V_CORR_S - 0.20, zf_top + 0.004, zf_top + 0.014, "restroom_tile")
        mg.box(+9.40, +11.00, -3.70, -2.50, zf + CEIL_H - 0.032, zf + CEIL_H - 0.008, "light_troffer")
        mg.box(+9.48, +10.92, V_CORR_S - 0.14, V_CORR_S - 0.04, zf_top + 0.022, zf_top + 2.32, "stainless")
        mg.box(+10.18, +10.22, V_CORR_S - 0.038, V_CORR_S - 0.025, zf_top + 0.024, zf_top + 2.30, "black_iron")

        # Restrooms (43 Men's / 45 Women's: u = -2.40 .. +2.15, v = -8.60 .. -4.36)
        mg.box(-2.38, +2.15, -8.48, -4.40, zf_top + 0.004, zf_top + 0.014, "restroom_tile")
        mg.box(-2.56, +2.18, -8.66, -8.50, zw_bot, zc, "cmu_wall")
        mg.box(-0.20, -0.04, -8.48, -4.38, zw_bot, zc, "cmu_wall")
        add_punched_wall_u(mg, -8.48, -4.38, -2.56, -2.40, zw_bot, zc,
                           [(-7.80, -6.80, zf_top, zf_top + 2.20), (-5.80, -4.80, zf_top, zf_top + 2.20)], "cmu_wall")
        add_framed_door_u(mg, -2.48, -7.30, zf_top, w=1.00, fire_door=False)
        add_framed_door_u(mg, -2.48, -5.30, zf_top, w=1.00, fire_door=False)
        for rv_m in (-7.90, -5.10):
            mg.box(+0.40, +2.05, rv_m - 0.30, rv_m + 0.30, zf_top + 0.78, zf_top + 0.86, "precast_light")
            mg.box(+0.45, +2.00, rv_m + 0.25, rv_m + 0.29, zf_top + 1.08, zf_top + 1.92, "glass_clear")

        # --- SPINE CORRIDOR CEILING TROFFERS, EXIT SIGNS ---
        u_c0 = (U_BR_W + 1.5) if fl in (1, 2, 3) else (U_WS_W + 1.5)
        u_c1 = U_ES_E - 1.5
        u_t = u_c0 + 2.0
        while u_t < u_c1 - 1.5:
            mg.box(u_t - 0.65, u_t + 0.65, -0.22, +0.22, zf + CEIL_H - 0.032, zf + CEIL_H - 0.008, "light_troffer")
            u_t += 4.5
        for ex_u in (-31.5, +0.5, +47.5):
            mg.box(ex_u - 0.03, ex_u + 0.03, -0.24, +0.24, zf + CEIL_H - 0.34, zf + CEIL_H - 0.08, "stainless")
            mg.box(ex_u - 0.036, ex_u + 0.036, -0.20, +0.20, zf + CEIL_H - 0.30, zf + CEIL_H - 0.12, "exit_sign")

    return mg.finalize(col, root)


def add_baseboard_v(mg: MeshGroup, u0, u1, v_face, out_dir, z0, openings=(), h=0.115):
    """INT-5: Dark rubber cove baseboard along an E-W wall face, cleanly trimmed around every doorway!"""
    cuts = sorted(set([u0, u1] + [x for o in openings for x in (o[0] - 0.08, o[1] + 0.08) if u0 < x < u1]))
    va = min(v_face + out_dir * 0.004, v_face + out_dir * 0.015)
    vb = max(v_face + out_dir * 0.004, v_face + out_dir * 0.015)
    for i in range(len(cuts) - 1):
        ua, ub = cuts[i], cuts[i + 1]
        uc = 0.5 * (ua + ub)
        if ub - ua > 0.06 and not any((o[0] - 0.08) <= uc <= (o[1] + 0.08) for o in openings):
            mg.box(ua + 0.004, ub - 0.004, va, vb, z0 + 0.017, z0 + h, "baseboard")


def add_baseboard_u(mg: MeshGroup, v0, v1, u_face, out_dir, z0, h=0.115):
    """INT-5: Dark rubber cove baseboard along an N-S wall face."""
    ua = min(u_face + out_dir * 0.004, u_face + out_dir * 0.015)
    ub = max(u_face + out_dir * 0.004, u_face + out_dir * 0.015)
    if v1 - v0 > 0.08:
        mg.box(ua, ub, v0 + 0.004, v1 - 0.004, z0 + 0.017, z0 + h, "baseboard")


# ---------------------------------------------------------------------------
# Interior Part 2: Floor-Specific Partitions & Grounded Chemistry Labs,
# Nobel Showcase Lobby, Main Office, Bruker NMR Facility, Laser Lab, & Conference Rooms
# ---------------------------------------------------------------------------
def build_interior_rooms(mats, col, root):
    mg = MeshGroup("BRWN_Interior_Rooms", mats)

    u_in_w = U_MAIN_W + T_EXT
    u_in_e = U_MAIN_E - T_EXT
    v_in_s = V_MAIN_S + T_EXT
    v_in_n = V_MAIN_N - T_EXT

    # Bay partition lines (aligned strictly on the 5 concrete exhaust pier centers -> ZERO window clipping!)
    pier_cs = [0.5 * (a + b) for a, b in PIERS_U]  # [-17.865, -4.950, +8.055, +21.045, +34.010]
    bay_edges = [u_in_w] + pier_cs + [u_in_e]      # 6 bays per side (North & South)!

    # --- BUILD ALL 5 FLOORS (F01..F05) WITH FLOOR-SPECIFIC PROGRAM FROM OFFICIAL PLANS ---
    for fl in range(5):
        zf = FLOOR_ZS[fl]
        zf_top = zf + (0.04 if fl == 0 else 0.0)
        zw_bot = zf_top + 0.022    # Strictly above baseboard (0.017) & tiles (0.014) -> ZERO CMU coplanars!
        zc = zf + CEIL_H - 0.008

        # 1) Corridor North Wall & Corridor South Wall
        n_doors = []
        s_doors = []
        for bi in range(6):
            ba, bb = bay_edges[bi], bay_edges[bi + 1]
            bc = 0.5 * (ba + bb)
            if fl == 0 and bi == 2:
                n_doors.append((+2.20, +6.80, zf_top, zf_top + 2.75))  # Open archway into North Main Lobby
                s_doors.append((+5.50, +7.80, zf_top, zf_top + 2.75))  # Open archway into South Main Lobby
                n_doors.append((-2.80, -1.75, zf_top, zf_top + 2.24))  # General Chem 1142 door
            else:
                n_doors.append((bc - 0.52, bc + 0.52, zf_top, zf_top + 2.24))
                if bi == 2:
                    s_doors.append((-4.30, -3.25, zf_top, zf_top + 2.24))
                elif bi == 3:
                    s_doors.append((+14.80, +15.85, zf_top, zf_top + 2.24))
                else:
                    s_doors.append((bc - 0.52, bc + 0.52, zf_top, zf_top + 2.24))

        all_n_doors = n_doors + [(-35.40, -34.35, zf_top, zf_top + 2.24), (+51.00, +52.05, zf_top, zf_top + 2.24)]
        add_punched_wall_v(mg, U_WS_W + T_EXT + EPS, U_ES_E - T_EXT - EPS, V_CORR_N, V_CORR_N + 0.16,
                           zw_bot, zc, all_n_doors, "cmu_wall")
        # Dark rubber cove baseboards along North corridor wall (both corridor side & lab/lobby side!)
        add_baseboard_v(mg, U_WS_W + T_EXT + 0.02, U_ES_E - T_EXT - 0.02, V_CORR_N, -1.0, zf_top, all_n_doors)
        add_baseboard_v(mg, U_WS_W + T_EXT + 0.02, U_ES_E - T_EXT - 0.02, V_CORR_N + 0.16, +1.0, zf_top, all_n_doors)
        for d0, d1, _, dh in all_n_doors:
            if (d1 - d0) < 1.50:
                add_framed_door_v(mg, 0.5 * (d0 + d1), V_CORR_N + 0.08, zf_top, w=(d1 - d0), plaque=True)
        # West Wing North Room (1106..5120)
        mg.box(U_WS_W + T_EXT + 0.06, u_in_w - 0.10, V_CORR_N + 0.20, V_WS_N - T_EXT - 0.05, zf_top + 0.004, zf_top + 0.014, "lab_tile")
        mg.box(U_WS_W + T_EXT + 0.12, U_WS_W + T_EXT + 0.92, +3.00, +7.60, zf_top + 0.018, zf_top + 0.88, "steel_cabinet")
        mg.box(U_WS_W + T_EXT + 0.10, U_WS_W + T_EXT + 0.95, +2.96, +7.64, zf_top + 0.885, zf_top + 0.94, "epoxy_black")
        mg.box(-35.30, -34.30, +5.00, +5.60, zf + CEIL_H - 0.032, zf + CEIL_H - 0.008, "light_troffer")
        add_office_desk(mg, -34.10, +6.60, zf_top + 0.014, face_v=-1.0)
        mg.box(u_in_w - 0.08, u_in_w + 0.08, V_CORR_N + 0.168, V_WS_N - T_EXT - 0.01, zw_bot, zc, "cmu_wall")

        # South corridor wall + baseboards
        s_segs = [
            (u_in_w + EPS, -2.565),
            (+5.32, +8.635),
            (+11.765, ST_E_U0 - 0.165),
        ]
        for sa, sb in s_segs:
            sub_ds = [d for d in s_doors if d[0] >= sa and d[1] <= sb]
            add_punched_wall_v(mg, sa, sb, V_CORR_S - 0.16, V_CORR_S, zw_bot, zc, sub_ds, "cmu_wall")
            add_baseboard_v(mg, sa + 0.02, sb - 0.02, V_CORR_S, +1.0, zf_top, sub_ds)
            add_baseboard_v(mg, sa + 0.02, sb - 0.02, V_CORR_S - 0.16, -1.0, zf_top, sub_ds)
            for d0, d1, _, dh in sub_ds:
                if (d1 - d0) < 1.50:
                    add_framed_door_v(mg, 0.5 * (d0 + d1), V_CORR_S - 0.08, zf_top, w=(d1 - d0), plaque=True)

        # Transverse bay dividing walls + dark rubber cove baseboards on BOTH sides!
        for pc in pier_cs:
            mg.box(pc - 0.08, pc + 0.08, V_CORR_N + 0.168, v_in_n - 0.01, zw_bot, zc, "cmu_wall")
            add_baseboard_u(mg, V_CORR_N + 0.20, v_in_n - 0.06, pc - 0.08, -1.0, zf_top)
            add_baseboard_u(mg, V_CORR_N + 0.20, v_in_n - 0.06, pc + 0.08, +1.0, zf_top)
            v_s_top = (V_CORR_S - 0.168)
            mg.box(pc - 0.08, pc + 0.08, v_in_s + 0.01, v_s_top, zw_bot, zc, "cmu_wall")
            add_baseboard_u(mg, v_in_s + 0.06, v_s_top - 0.04, pc - 0.08, -1.0, zf_top)
            add_baseboard_u(mg, v_in_s + 0.06, v_s_top - 0.04, pc + 0.08, +1.0, zf_top)

        # --- FLOOR-SPECIFIC SIGNATURE ROOMS & LABS ---
        # A) FLOOR 1 NORTH & SOUTH MAIN ENTRANCE LOBBIES (1199Q/C & 1199B) WITH NOBEL SHOWCASE!
        if fl == 0:
            mg.box(+0.92, +1.08, V_CORR_N + 0.168, v_in_n - 0.01, zw_bot, zc, "cmu_wall")
            add_baseboard_u(mg, V_CORR_N + 0.20, v_in_n - 0.06, +1.08, +1.0, zf_top)
            # Framed dark-bronze architectural casing around Lobby -> Corridor wide opening (+2.20..+6.80)!
            mg.box(+2.12, +2.194, V_CORR_N - 0.03, V_CORR_N + 0.19, zf_top + 0.024, zf_top + 2.744, "bronze")
            mg.box(+6.806, +6.88, V_CORR_N - 0.03, V_CORR_N + 0.19, zf_top + 0.024, zf_top + 2.744, "bronze")
            mg.box(+2.12, +6.88, V_CORR_N - 0.035, V_CORR_N + 0.195, zf_top + 2.756, zf_top + 2.86, "bronze")
            for lv_t in (+4.5, +8.5, +12.5):
                mg.box(+4.00, +5.00, lv_t - 0.35, lv_t + 0.35, zf + CEIL_H - 0.032, zf + CEIL_H - 0.004, "light_troffer")
            # INT-5: Upgraded Illuminated Herbert C. Brown 1979 Nobel Prize Display Case on East Lobby Wall!
            mg.box(+7.37, +7.94, +5.22, +9.38, zf_top + 0.016, zf_top + 0.10, "baseboard")
            mg.box(+7.35, +7.94, +5.20, +9.40, zf_top + 0.105, zf_top + 0.92, "dark_oak")
            # Recessed wood trim panels along front of showcase cabinet
            for pv0, pv1 in ((5.35, 6.55), (6.70, 7.90), (8.05, 9.25)):
                mg.box(+7.33, +7.348, pv0, pv1, zf_top + 0.18, zf_top + 0.84, "oak_panel")
            # Back linen/cream interior panel + dark-oak framed 1979 Nobel Portrait/Citation + Gold Medal!
            mg.box(+7.88, +7.93, +5.26, +9.34, zf_top + 0.925, zf_top + 2.34, "plaster")
            mg.box(+7.84, +7.878, +5.55, +6.45, zf_top + 1.38, zf_top + 2.12, "dark_oak")
            mg.box(+7.825, +7.839, +5.63, +6.37, zf_top + 1.46, zf_top + 2.04, "purdue_gold")
            mg.box(+7.84, +7.878, +8.15, +9.05, zf_top + 1.38, zf_top + 2.12, "dark_oak")
            mg.box(+7.825, +7.839, +8.23, +8.97, zf_top + 1.46, zf_top + 2.04, "whiteboard")
            # Sculpted 3D Hydroboration Borane Molecule (B2H6) in center
            mg.cyl(+7.62, +7.30, zf_top + 0.93, zf_top + 1.32, 0.04, 12, "stainless")
            mg.sphere(+7.62, +6.98, zf_top + 1.58, 0.13, 14, 10, "purdue_gold")
            mg.sphere(+7.62, +7.62, zf_top + 1.58, 0.13, 14, 10, "purdue_gold")
            mg.beam((+7.62, +6.98, zf_top + 1.58), (+7.62, +7.62, zf_top + 1.58), 0.036, 0.036, "stainless")
            for dv_h, dz_h in ((-0.30, +0.25), (-0.30, -0.21), (+0.30, +0.25), (+0.30, -0.21)):
                mg.sphere(+7.62, +7.30 + dv_h, zf_top + 1.58 + dz_h, 0.082, 10, 8, "safety_blue")
                mg.beam((+7.62, +7.30 + (0.32 if dv_h > 0 else -0.32), zf_top + 1.58),
                        (+7.62, +7.30 + dv_h, zf_top + 1.58 + dz_h), 0.026, 0.026, "stainless")
            # Translucent historic borosilicate flasks & gilded Nobel medallion inside case!
            add_glass_flask(mg, +7.62, +5.85, zf_top + 0.925, "erlenmeyer", "glassware_clear", 1.35)
            add_glass_flask(mg, +7.62, +6.25, zf_top + 0.925, "beaker", "glassware_blue", 1.15)
            add_glass_flask(mg, +7.62, +8.45, zf_top + 0.925, "bottle", "glassware_amber", 1.30)
            add_glass_flask(mg, +7.62, +8.85, zf_top + 0.925, "erlenmeyer", "glassware_green", 1.25)
            # Clear glass showcase enclosure + header & internal LED light bar
            mg.box(+7.37, +7.38, +5.26, +9.34, zf_top + 0.925, zf_top + 2.34, "glass_clear")
            mg.box(+7.35, +7.94, +5.20, +9.40, zf_top + 2.345, zf_top + 2.48, "dark_oak")
            mg.box(+7.55, +7.75, +5.50, +9.10, zf_top + 2.30, zf_top + 2.34, "light_troffer")
            # Framed Gold Nobel Citation Plaque on West Lobby Wall + Sculpted oak/leather lobby bench
            mg.box(+1.09, +1.14, +6.20, +8.40, zf_top + 1.25, zf_top + 2.15, "dark_oak")
            mg.box(+1.145, +1.16, +6.32, +8.28, zf_top + 1.36, zf_top + 2.04, "purdue_gold")
            mg.box(+1.32, +1.96, +3.60, +5.80, zf_top + 0.40, zf_top + 0.46, "dark_oak")
            mg.box(+1.36, +1.92, +3.66, +5.74, zf_top + 0.465, zf_top + 0.54, "leather")
            mg.box(+1.61, +1.67, +3.78, +5.62, zf_top + 0.14, zf_top + 0.18, "dark_oak")
            for lv in (+3.78, +5.62):
                for du_l in (+1.42, +1.86):
                    mg.cyl(du_l, lv, zf_top + EPS, zf_top + 0.395, 0.035, 12, "dark_oak", r_top=0.044)

            # General Chemistry Suite (1142/1144)
            mg.box(-4.82, +0.88, V_CORR_N + 0.20, v_in_n - 0.05, zf_top + 0.004, zf_top + 0.014, "carpet_office")
            add_conf_table(mg, -2.00, +8.80, zf_top + 0.014, len_u=4.00, wid_v=1.50, n_side=4)
            add_office_desk(mg, -2.00, +4.20, zf_top + 0.014, face_v=-1.0)
            mg.box(+0.86, +0.91, +6.40, +11.20, zf_top + 1.05, zf_top + 2.25, "whiteboard")
            add_office_desk(mg, +14.5, +12.5, zf_top + 0.014, face_v=-1.0)
            add_office_desk(mg, +14.5, +6.5, zf_top + 0.014, face_v=+1.0)

        # B) FLOOR 3 CENTRAL INSTRUMENT FACILITY (3154, Bay 4 North — BRUKER ASCEND 500 NMR!)
        if fl == 2:
            mg.box(pier_cs[2] + 0.12, pier_cs[3] - 0.12, V_CORR_N + 0.20, v_in_n - 0.05, zf_top + 0.004, zf_top + 0.014, "nmr_tile")
            for nu in (+11.20, +14.60, +18.00):
                add_nmr_cryostat(mg, nu, +11.20, zf_top + 0.014)
                # Dedicated Bruker operator workstation desk with realistic NMR spectrum UI!
                add_office_desk(mg, nu, +5.40, zf_top + 0.014, face_v=+1.0, screen_mat="screen_nmr")
                # Bruker Avance III HD RF console tower beside each magnet
                mg.box(nu + 0.92, nu + 1.38, +6.80, +7.45, zf_top + 0.018, zf_top + 1.18, "steel_cabinet")
                mg.box(nu + 0.96, nu + 1.34, +6.77, +6.798, zf_top + 0.72, zf_top + 1.10, "black_iron")
            for dv in (+3.40, +4.35):
                mg.cyl(+20.30, dv, zf_top + 0.018, zf_top + 1.38, 0.28, 18, "stainless")
                mg.cyl(+20.30, dv, zf_top + 1.385, zf_top + 1.56, 0.08, 12, "black_iron")
            mg.box(+8.35, +9.15, +3.20, +7.60, zf_top + 0.018, zf_top + 0.88, "steel_cabinet")
            mg.box(+8.32, +9.18, +3.16, +7.64, zf_top + 0.885, zf_top + 0.94, "epoxy_black")

        # C) ALL REMAINING MAIN-BLOCK RESEARCH & TEACHING CHEMISTRY LABS (BAYS 1..6, NORTH & SOUTH)
        for bi in range(6):
            ba, bb = bay_edges[bi] + 0.12, bay_edges[bi + 1] - 0.12
            bc = 0.5 * (ba + bb)

            # --- NORTH BAY ---
            skip_n = (fl == 0 and bi == 2) or (fl == 2 and bi == 3)
            if not skip_n:
                mg.box(ba, bb, V_CORR_N + 0.20, v_in_n - 0.05, zf_top + 0.004, zf_top + 0.014, "lab_tile")
                if (bb - ba) > 10.8:
                    add_lab_island_bench(mg, bc - 2.65, +8.80, zf_top + 0.014, length_v=6.40)
                    add_lab_island_bench(mg, bc + 2.65, +8.80, zf_top + 0.014, length_v=6.40)
                else:
                    add_lab_island_bench(mg, bc, +8.80, zf_top + 0.014, length_v=6.40)
                # INT-4: Banks of 2-3 brightly lit vented fume hoods + yellow/blue safety cabinets & eyewash!
                add_fume_hood(mg, ba + 0.46, +5.60, zf_top + 0.014, face_u=+1.0)
                add_fume_hood(mg, ba + 0.46, +7.60, zf_top + 0.014, face_u=+1.0)
                add_fume_hood(mg, ba + 0.46, +11.80, zf_top + 0.014, face_u=+1.0)
                add_fume_hood(mg, bb - 0.46, +11.80, zf_top + 0.014, face_u=-1.0)
                add_fume_hood(mg, bb - 0.46, +9.80, zf_top + 0.014, face_u=-1.0)
                add_safety_cabinet(mg, bb - 0.62, bb - 0.04, +3.40, +4.55, zf_top + 0.014, "safety_yellow", face_u=-1.0)
                add_safety_cabinet(mg, bb - 0.62, bb - 0.04, +4.75, +5.90, zf_top + 0.014, "safety_blue", face_u=-1.0)
                add_eyewash_station(mg, bb - 0.04, +6.65, zf_top + 0.014, face_u=-1.0)
                mg.box(bc - 2.20, bc - 0.85, V_CORR_N + 0.17, V_CORR_N + 0.21, zf_top + 1.05, zf_top + 2.20, "whiteboard")

            # --- SOUTH BAY ---
            if bi == 2:
                if fl > 0:
                    mg.box(ba, bb, v_in_s + 0.05, -8.72, zf_top + 0.004, zf_top + 0.014, "lab_tile")
                    add_lab_island_bench(mg, bc, -12.40, zf_top + 0.014, length_v=4.60, with_stools=True)
            else:
                v_s_hi = (-4.88 if bi == 3 else V_CORR_S - 0.20)
                mg.box(ba, bb, v_in_s + 0.05, v_s_hi, zf_top + 0.004, zf_top + 0.014, "lab_tile")
                vc_s = 0.5 * (v_in_s + v_s_hi)
                len_s = min(6.20, (v_s_hi - v_in_s) - 3.60)
                if (bb - ba) > 10.8:
                    add_lab_island_bench(mg, bc - 2.65, vc_s, zf_top + 0.014, length_v=len_s)
                    add_lab_island_bench(mg, bc + 2.65, vc_s, zf_top + 0.014, length_v=len_s)
                else:
                    add_lab_island_bench(mg, bc, vc_s, zf_top + 0.014, length_v=len_s)
                add_fume_hood(mg, ba + 0.46, vc_s - 1.10, zf_top + 0.014, face_u=+1.0)
                add_fume_hood(mg, ba + 0.46, vc_s + 0.90, zf_top + 0.014, face_u=+1.0)
                add_fume_hood(mg, bb - 0.46, vc_s - 1.10, zf_top + 0.014, face_u=-1.0)
                add_safety_cabinet(mg, bb - 0.62, bb - 0.04, v_in_s + 0.60, v_in_s + 1.75, zf_top + 0.014, "safety_blue", face_u=-1.0)
                add_safety_cabinet(mg, bb - 0.62, bb - 0.04, v_in_s + 1.95, v_in_s + 3.10, zf_top + 0.014, "safety_yellow", face_u=-1.0)
                add_eyewash_station(mg, bb - 0.04, v_in_s + 3.85, zf_top + 0.014, face_u=-1.0)

        # D) EAST WING LAB / SIMPSON LASER LAB / SCIENCE IT / EMERITUS SUITE
        mg.box(u_in_e + 0.06, U_ES_E - T_EXT - 0.05, V_CORR_N + 0.20, V_ES_N - T_EXT - 0.05, zf_top + 0.004, zf_top + 0.014, "lab_tile")
        mg.box(+51.60, +52.90, +4.90, +5.50, zf + CEIL_H - 0.032, zf + CEIL_H - 0.008, "light_troffer")
        if fl == 2:
            # INT-4: Floor 3 Simpson Laser Lab (3184) — Pneumatic breadboard optical table, detailed laser cavity,
            # 10 precision mirror/lens mounts, glowing 532 nm emerald beam path, sample chamber, & electronics rack!
            mg.box(+50.20, +54.20, +3.70, +5.70, zf_top + 0.80, zf_top + 0.96, "epoxy_black")
            mg.box(+50.24, +54.16, +3.74, +5.66, zf_top + 0.962, zf_top + 0.985, "breadboard")
            for lu in (+50.55, +53.85):
                for lv in (+4.00, +5.40):
                    mg.cyl(lu, lv, zf_top + 0.018, zf_top + 0.795, 0.085, 14, "stainless")
                    mg.cyl(lu, lv, zf_top + 0.018, zf_top + 0.09, 0.13, 14, "black_iron")
            # Anodized black Ti:Sapphire / Nd:YAG laser head + ventilation louvers + red warning stripe + aperture
            mg.box(+50.45, +51.68, +4.35, +4.95, zf_top + 0.988, zf_top + 1.24, "black_iron")
            mg.box(+50.50, +51.62, +4.33, +4.97, zf_top + 1.18, zf_top + 1.215, "safety_red")
            mg.box(+50.56, +51.54, +4.40, +4.90, zf_top + 1.242, zf_top + 1.265, "stainless")
            mg.cyl(+51.72, +4.65, zf_top + 1.07, zf_top + 1.15, 0.048, 14, "stainless")
            # 8 Kinematic mirror/lens optical post assemblies + beam splitter + glowing 532 nm laser beam!
            z_bm = zf_top + 1.14
            opt_pts = [
                (+52.20, +4.65, "lens"), (+52.85, +4.65, "mirror"), (+53.75, +4.65, "mirror"),
                (+53.75, +5.30, "mirror"), (+52.85, +5.30, "lens"), (+52.10, +5.30, "mirror"),
                (+51.50, +5.30, "lens"), (+52.85, +4.10, "mirror"),
            ]
            for mu, mv, otype in opt_pts:
                mg.cyl(mu, mv, zf_top + 0.988, zf_top + 1.018, 0.056, 14, "black_iron")
                mg.cyl(mu, mv, zf_top + 1.018, z_bm - 0.02, 0.015, 10, "stainless")
                if otype == "mirror":
                    mg.box(mu - 0.048, mu + 0.048, mv - 0.030, mv + 0.030, z_bm - 0.055, z_bm + 0.055, "black_iron")
                    mg.box(mu - 0.032, mu + 0.032, mv - 0.036, mv + 0.036, z_bm - 0.038, z_bm + 0.038, "purdue_gold")
                else:
                    mg.cyl(mu, mv, z_bm - 0.055, z_bm + 0.055, 0.046, 14, "black_iron")
                    mg.cyl(mu, mv, z_bm - 0.038, z_bm + 0.038, 0.034, 14, "glassware_blue")
            # Glowing 532 nm emerald green laser beam connecting laser aperture -> optics -> sample chamber!
            beam_path = [(+51.72, +4.65), (+53.75, +4.65), (+53.75, +5.30), (+50.85, +5.30)]
            for k in range(len(beam_path) - 1):
                p0, p1 = beam_path[k], beam_path[k + 1]
                mg.beam((p0[0], p0[1], z_bm), (p1[0], p1[1], z_bm), 0.010, 0.010, "laser_beam")
            mg.beam((+52.85, +4.65, z_bm), (+52.85, +4.10, z_bm), 0.008, 0.008, "laser_beam")
            # Stainless vacuum sample/detector chamber with glass top viewport flange
            mg.cyl(+50.85, +5.30, zf_top + 0.988, zf_top + 1.30, 0.16, 20, "stainless")
            mg.cyl(+50.85, +5.30, zf_top + 1.302, zf_top + 1.34, 0.18, 20, "black_iron")
            mg.cyl(+50.85, +5.30, zf_top + 1.342, zf_top + 1.352, 0.11, 16, "glassware_blue")
            # 19-inch Laser Power Supply & Oscilloscope Electronics Rack along West Wall (u = +49.0..+49.65)
            mg.box(+49.00, +49.68, +3.60, +4.55, zf_top + 0.018, zf_top + 2.02, "black_iron")
            mg.box(+49.682, +49.70, +3.72, +4.43, zf_top + 1.32, zf_top + 1.82, "screen_nmr")
            for rz in (0.35, 0.65, 0.95):
                mg.box(+49.682, +49.71, +3.68, +4.47, zf_top + rz, zf_top + rz + 0.22, "steel_cabinet")
                mg.box(+49.712, +49.725, +4.30, +4.38, zf_top + rz + 0.08, zf_top + rz + 0.14, "laser_beam")
            add_office_desk(mg, +52.20, +7.20, zf_top + 0.014, face_v=-1.0, screen_mat="screen_nmr")
        elif fl == 3:
            for ru in (+49.60, +50.65, +51.70):
                mg.box(ru - 0.38, ru + 0.38, +7.40, +8.40, zf_top + 0.018, zf_top + 2.15, "black_iron")
            add_office_desk(mg, +53.50, +4.80, zf_top + 0.014, face_v=+1.0)
        else:
            add_office_desk(mg, +51.20, +5.50, zf_top + 0.014, face_v=+1.0)
            add_office_desk(mg, +53.80, +5.50, zf_top + 0.014, face_v=+1.0)

        # E) WEST WETHERILL BRIDGE CONNECTOR INTERIORS (FLOORS 2, 3, 4 ONLY — SUNLIT PRECAST FIN WINDOWS!)
        if fl in (1, 2, 3):
            br_n_ds = [(-49.5, -48.4, zf_top, zf_top + 2.24), (-41.2, -40.1, zf_top, zf_top + 2.24)]
            br_s_ds = [(-50.5, -49.4, zf_top, zf_top + 2.24), (-43.2, -42.1, zf_top, zf_top + 2.24)]
            add_punched_wall_v(mg, U_BR_W + 0.28, U_WS_W + EPS, V_CORR_N, V_CORR_N + 0.16, zw_bot, zc, br_n_ds, "plaster")
            add_punched_wall_v(mg, U_BR_W + 0.28, U_WS_W + EPS, V_CORR_S - 0.16, V_CORR_S, zw_bot, zc, br_s_ds, "plaster")
            # Dark rubber cove baseboards along Bridge corridor & office walls!
            add_baseboard_v(mg, U_BR_W + 0.30, U_WS_W - 0.14, V_CORR_N + 0.16, +1.0, zf_top, br_n_ds)
            add_baseboard_v(mg, U_BR_W + 0.30, U_WS_W - 0.14, V_CORR_N, -1.0, zf_top, br_n_ds)
            add_baseboard_v(mg, U_BR_W + 0.30, U_WS_W - 0.14, V_CORR_S - 0.16, -1.0, zf_top, br_s_ds)
            add_baseboard_v(mg, U_BR_W + 0.30, U_WS_W - 0.14, V_CORR_S, +1.0, zf_top, br_s_ds)
            add_baseboard_v(mg, U_BR_W + 0.30, U_WS_W - 0.14, V_BR_N - T_EXT, -1.0, zf_top)
            add_baseboard_v(mg, U_BR_W + 0.30, U_WS_W - 0.14, V_BR_S + T_EXT, +1.0, zf_top)
            for du in (-48.95, -40.65):
                add_framed_door_v(mg, du, V_CORR_N + 0.08, zf_top, w=1.10, plaque=True)
            for du in (-49.95, -42.65):
                add_framed_door_v(mg, du, V_CORR_S - 0.08, zf_top, w=1.10, plaque=True)
            # Clean East end plaster walls closing Bridge rooms cleanly at U_WS_W (-37.06)!
            mg.box(U_WS_W - 0.12, U_WS_W - 0.010, V_CORR_N + 0.168, V_BR_N - T_EXT - 0.014, zw_bot + 0.004, zc - 0.004, "plaster")
            mg.box(U_WS_W - 0.12, U_WS_W - 0.010, V_BR_S + T_EXT + 0.014, V_CORR_S - 0.168, zw_bot + 0.004, zc - 0.004, "plaster")
            add_baseboard_u(mg, V_CORR_N + 0.20, V_BR_N - T_EXT - 0.05, U_WS_W - 0.12, -1.0, zf_top)
            add_baseboard_u(mg, V_BR_S + T_EXT + 0.05, V_CORR_S - 0.20, U_WS_W - 0.12, -1.0, zf_top)

            # Carpeted administrative/conference floors inside Bridge Connector (0.004..0.014 -> zero wall coplanars!)
            mg.box(U_BR_W + 0.32, U_WS_W - 0.14, V_CORR_N + 0.20, V_BR_N - T_EXT - 0.05, zf_top + 0.004, zf_top + 0.014, "carpet_office")
            mg.box(U_BR_W + 0.32, U_WS_W - 0.14, V_BR_S + T_EXT + 0.05, V_CORR_S - 0.20, zf_top + 0.004, zf_top + 0.014, "carpet_office")

            if fl == 1:
                # Floor 2: Chemistry Main Office (2100 North) & Procurement/Copy Center (2105/2107 South)!
                for ou in (-52.5, -47.5, -42.5):
                    add_office_desk(mg, ou, +4.80, zf_top + 0.014, face_v=-1.0)
                    add_office_desk(mg, ou, -4.80, zf_top + 0.014, face_v=+1.0)
                # INT-3: Detailed paneled oak credenzas with cabinet doors, pulls, & chemistry binders!
                add_credenza_v(mg, -54.8, -50.2, V_CORR_N + 0.18, zf_top + 0.014, face_v=+1.0)
                add_credenza_v(mg, -46.8, -42.2, V_CORR_N + 0.18, zf_top + 0.014, face_v=+1.0)
                mg.box(-54.8, -53.2, -7.2, -6.2, zf_top + 0.018, zf_top + 1.08, "steel_cabinet")
            elif fl == 2:
                add_lab_island_bench(mg, -47.5, +4.80, zf_top + 0.014, length_v=3.80)
                for ou in (-52.0, -47.0, -42.0):
                    add_office_desk(mg, ou, -4.80, zf_top + 0.014, face_v=+1.0)
            elif fl == 3:
                # Floor 4: Sunlit Bridge Large Conference Room (4100 North) & Organic Faculty Offices (4103 A-E South)!
                add_conf_table(mg, -47.2, +4.85, zf_top + 0.014, len_u=8.60, wid_v=1.80, n_side=7)
                # Framed aluminum whiteboard with full marker tray, dry-erase markers & eraser on East plaster wall!
                mg.box(U_WS_W - 0.16, U_WS_W - 0.125, +2.50, +7.20, zf_top + 1.02, zf_top + 2.38, "stainless")
                mg.box(U_WS_W - 0.172, U_WS_W - 0.162, +2.58, +7.12, zf_top + 1.08, zf_top + 2.32, "whiteboard")
                mg.box(U_WS_W - 0.28, U_WS_W - 0.162, +2.50, +7.20, zf_top + 0.98, zf_top + 1.02, "stainless")
                for k_m, mm_k in enumerate(("safety_blue", "safety_red", "safety_green", "black_iron")):
                    mg.cyl(U_WS_W - 0.22, +3.60 + k_m * 0.18, zf_top + 1.022, zf_top + 1.045, 0.012, 8, mm_k)
                mg.box(U_WS_W - 0.25, U_WS_W - 0.19, +4.45, +4.65, zf_top + 1.022, zf_top + 1.065, "black_iron")
                # Sculpted oak presentation lectern (base plinth + column + angled reading desk + lip)
                mg.box(U_WS_W - 1.52, U_WS_W - 1.00, +4.48, +5.22, zf_top + 0.018, zf_top + 0.08, "black_iron")
                mg.box(U_WS_W - 1.44, U_WS_W - 1.08, +4.56, +5.14, zf_top + 0.085, zf_top + 1.04, "dark_oak")
                mg.box(U_WS_W - 1.58, U_WS_W - 0.96, +4.42, +5.28, zf_top + 1.045, zf_top + 1.12, "oak_casework")
                for k, ou in enumerate((-53.5, -50.1, -46.7, -43.3, -39.9)):
                    if k > 0:
                        mg.box(ou - 1.78, ou - 1.66, V_BR_S + T_EXT + 0.01, V_CORR_S - 0.17, zw_bot, zc, "plaster")
                    add_office_desk(mg, ou, -4.90, zf_top + 0.014, face_v=+1.0)

        # --- RECESSED CEILING TROFFERS IN ALL LABS & BRIDGE ROOMS ---
        for bi in range(6):
            bc = 0.5 * (bay_edges[bi] + bay_edges[bi + 1])
            for tv in (-12.5, -7.5, +6.0, +11.5):
                if bi == 2 and -8.6 < tv < -1.5:
                    continue
                mg.box(bc - 0.65, bc + 0.65, tv - 0.26, tv + 0.26, zf + CEIL_H - 0.032, zf + CEIL_H - 0.004, "light_troffer")
        if fl in (1, 2, 3):
            for bu in (-52.0, -46.5, -41.0):
                for bv in (-4.8, +4.8):
                    mg.box(bu - 0.65, bu + 0.65, bv - 0.26, bv + 0.26, zf + CEIL_H - 0.032, zf + CEIL_H - 0.004, "light_troffer")

    return mg.finalize(col, root)


# ---------------------------------------------------------------------------
# Built-In Native Architectural Interior Lighting (100% Invisible to Camera/Glossy!)
# ---------------------------------------------------------------------------
def build_native_interior_lights(col, root):
    def add_area(name, uvz, sx, sy, energy, color=(1.0, 0.96, 0.90), spread_deg=135.0):
        ld = bpy.data.lights.new(name + "_Data", "AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = color
        if hasattr(ld, "spread"):
            ld.spread = math.radians(spread_deg)
        lo = bpy.data.objects.new(name, ld)
        x, y = uv_to_xy(uvz[0], uvz[1])
        lo.location = (x, y, uvz[2])
        lo.rotation_euler = (0.0, 0.0, ROT_RAD)
        lo.visible_camera = False
        lo.visible_glossy = False
        col.objects.link(lo)
        lo.parent = root
        return lo

    pier_cs = [0.5 * (a + b) for a, b in PIERS_U]
    bay_cs = [0.5 * (a + b) for a, b in zip([U_MAIN_W + T_EXT] + pier_cs, pier_cs + [U_MAIN_E - T_EXT])]
    for fl in range(5):
        zl = FLOOR_ZS[fl] + CEIL_H - 0.12
        # 2 long spine corridor banks per floor
        add_area(f"BRWN_Light_Corr_W_F{fl+1}", (-12.0, 0.0, zl), 36.0, 2.2, 360.0)
        add_area(f"BRWN_Light_Corr_E_F{fl+1}", (+28.0, 0.0, zl), 36.0, 2.2, 360.0)
        # 2 well-distributed lights per main lab bay (front + back fume-hood aisle -> zero dim corners!)
        for bi, bc in enumerate(bay_cs):
            if fl == 0 and bi == 2:
                add_area("BRWN_Light_NorthLobby_F1", (+4.5, +8.8, zl), 5.6, 8.8, 420.0)
            else:
                en_n = 340.0 if (fl == 2 and bi == 3) else 290.0
                add_area(f"BRWN_Light_N_A_F{fl+1}_B{bi+1}", (bc, +6.2, zl), 6.8, 4.4, en_n)
                add_area(f"BRWN_Light_N_B_F{fl+1}_B{bi+1}", (bc, +12.2, zl), 6.8, 4.4, en_n)
            if bi != 2 or fl > 0:
                if bi == 2:
                    add_area(f"BRWN_Light_S_F{fl+1}_B{bi+1}", (bc, -12.2, zl), 6.4, 5.2, 340.0)
                else:
                    add_area(f"BRWN_Light_S_A_F{fl+1}_B{bi+1}", (bc, -6.2, zl), 6.8, 4.2, 260.0)
                    add_area(f"BRWN_Light_S_B_F{fl+1}_B{bi+1}", (bc, -12.4, zl), 6.8, 4.4, 280.0)
        if fl == 0:
            add_area("BRWN_Light_GenChem_F1", (-2.0, +8.8, zl), 4.6, 7.6, 360.0)
            add_area("BRWN_Light_SouthLobby_F1", (+3.0, -12.2, zl), 5.0, 5.4, 360.0)
        # Restrooms, West Room, East Wing Lab, East Stairwell Lobby, & Elevator Cabs (ZERO dark pockets in cutaways!)
        add_area(f"BRWN_Light_Restroom_F{fl+1}", (-0.1, -6.4, zl), 3.6, 3.2, 220.0)
        add_area(f"BRWN_Light_WestRoom_F{fl+1}", (-34.8, +5.2, zl), 2.8, 4.8, 250.0)
        add_area(f"BRWN_Light_East_F{fl+1}", (+52.2, +5.2, zl), 5.2, 5.2, 320.0)
        add_area(f"BRWN_Light_EastStairLobby_F{fl+1}", (+50.3, -5.2, zl), 2.4, 5.0, 220.0)
        add_area(f"BRWN_Light_ElevG_F{fl+1}", (+10.2, -3.1, zl), 2.0, 2.0, 140.0)
        add_area(f"BRWN_Light_ElevEF_F{fl+1}", (-0.1, -2.9, zl), 3.6, 1.8, 160.0)
        # Wetherill Bridge bright interior lights on Floors 2, 3, 4
        if fl in (1, 2, 3):
            add_area(f"BRWN_Light_Bridge_N_F{fl+1}", (-46.5, +4.8, zl), 15.0, 4.4, 420.0)
            add_area(f"BRWN_Light_Bridge_S_F{fl+1}", (-46.5, -4.8, zl), 15.0, 4.4, 420.0)

    # INT-2: Stairwell shaft lights placed STRICTLY inside open North landing headspaces (v1 - 0.62)
    # so they NEVER intersect any stair flight (eliminating the glowing white 4th-step sliver completely!)
    for st_lbl, su, sv_head in (("W", -34.8, ST_W_V1 - 0.60), ("C", +3.75, ST_C_V1 - 0.60), ("E", +53.8, ST_E_V1 - 0.60)):
        for fl in (0, 2, 4):
            add_area(f"BRWN_Light_Stair_{st_lbl}_F{fl+1}", (su, sv_head, FLOOR_ZS[fl] + CEIL_H - 0.14), 2.0, 0.9, 240.0)


# ---------------------------------------------------------------------------
# Main Build, Export, and Verification Routine
# ---------------------------------------------------------------------------
def darken_exterior_ribbon_glass(obj):
    """Street photos (gsv_north_entrance.jpg) show dark reflective strips, not pale panes.
    Only the outward pane face changes, so daylight shadows and views from inside do not."""
    base = obj.data.materials["BRWN_Vision_Glass"]
    glass = base.copy()
    glass.name = "BRWN_Ribbon_Glass_Exterior"
    nt = glass.node_tree
    dark = nt.nodes.new("ShaderNodeBsdfTransparent")
    dark.inputs["Color"].default_value = (0.20, 0.24, 0.29, 1.0)
    nt.links.new(dark.outputs["BSDF"], nt.nodes["Mix Shader"].inputs[1])
    mr = nt.nodes["Map Range"]
    mr.inputs["To Min"].default_value = 0.12
    mr.inputs["To Max"].default_value = 0.45
    glass.diffuse_color = (0.07, 0.10, 0.14, 0.8)
    slot = obj.data.materials.find("BRWN_Vision_Glass")
    obj.data.materials.append(glass)
    rot = obj.matrix_world.to_3x3()
    for poly in obj.data.polygons:
        normal = (rot @ poly.normal).normalized()
        centre = obj.matrix_world @ poly.center
        outward = abs(normal.z) < 0.5 and normal.x * centre.x + normal.y * centre.y > 0
        if poly.material_index == slot and outward and poly.area > 0.1:
            poly.material_index = len(obj.data.materials) - 1


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    col = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(f"AssetRoot_{BUILDING_ID}", None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    col.objects.link(root)

    mats = build_materials()

    build_exterior_main(mats, col, root)
    build_exterior_bridge_and_roof(mats, col, root)
    build_interior_core(mats, col, root)
    build_interior_rooms(mats, col, root)
    build_native_interior_lights(col, root)

    col["building_id"] = BUILDING_ID
    col["building_name"] = "Herbert C. Brown Laboratory of Chemistry (BRWN)"
    col["address"] = "560 Oval Drive / 425 Central Drive, West Lafayette, IN 47907"
    col["architect"] = "Scholer Corporation (Walter Scholer & Associates), 1970-1973"
    col["placement_origin_xy_m"] = list(ORIGIN_XY)
    col["rotation_deg_ccw"] = ROT_DEG
    col["gis_feature_id"] = 247
    col["second_pass_builder"] = f"modular/buildings/build_{BUILDING_ID}_second_pass.py"
    col["interior_included"] = True

    bpy.ops.file.pack_all()
    out_path = os.path.abspath(ASSET_REL)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    darken_exterior_ribbon_glass(bpy.data.objects["BRWN_Exterior_Main"])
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
        "external_libraries": [lib.filepath for lib in bpy.data.libraries],
        "unpacked_images": [img.name for img in bpy.data.images if not img.packed_file],
    }
    print("BUILD_REPORT:", json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
