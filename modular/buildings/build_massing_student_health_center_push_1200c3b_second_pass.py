"""
Reproducible Second-Pass Builder for Purdue University Student Health Center (PUSH)
===================================================================================
Building ID: massing_student_health_center_push_1200c3b | Rank: 43 | GIS FID: 274
Asset:       modular/buildings/massing_student_health_center_push_1200c3b.blend
Collection:  Asset_massing_student_health_center_push_1200c3b
Scene:       Building_massing_student_health_center_push_1200c3b
Address:     601 Stadium Mall Drive, West Lafayette, IN 47907 (Completed 1961)

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --threads 2 \
      --python modular/buildings/build_massing_student_health_center_push_1200c3b_second_pass.py < /dev/null

Preserves exact campus world-space coordinates & identity placement from modular/manifest.json
and GIS FID 274 (-50.656995 deg long-axis orientation around centroid [-205.4075, +330.6139],
flush on grade at Z = 0.0000 m). Grounded in Purdue Today 2020 NE plaza photo, IGIO Spring 2023
orthophoto, Esri World Imagery, 5 April 2026 Google Street View panoramas (SW/NW/SE/ramp), and
Purdue PUSH/CAPS/Radiology/Labcorp service pages.
"""

import os
import math
import json
import hashlib
import bpy
import bmesh
from mathutils import Vector, Matrix

# ---------------------------------------------------------------------------
# Constants & Exact GIS FID 274 Campus World-Space Architectural Frame
# ---------------------------------------------------------------------------
BUILDING_ID = "massing_student_health_center_push_1200c3b"
SCENE_NAME = f"Building_{BUILDING_ID}"
COLLECTION_NAME = f"Asset_{BUILDING_ID}"
ASSET_REL = f"modular/buildings/{BUILDING_ID}.blend"

# Exact GIS FID 274 centroid & NW->SE long-axis rotation (-50.656995 deg)
CX, CY = -205.40750336305015, 330.6138910190393
ROT_DEG = -50.65699509691183
ROT_RAD = math.radians(ROT_DEG)
COS_R = math.cos(ROT_RAD)
SIN_R = math.sin(ROT_RAD)

# Building-aligned orthogonal (u = NW->SE, v = SW->NE) coordinates matching all 13 GIS FID 274 vertices:
U_NW = -34.54       # NW end wall (v05..v06)
U_TW_W = -27.38     # NW Stair/Elevator Tower west edge (v03..v04)
U_TW_E = -19.37     # NW Stair/Elevator Tower east edge (v01..v02)
U_NE_STEP = +16.57  # SE Entrance Wing NE step-out edge (v07..v08)
U_SW_WING = +20.24  # SE Clinic Wing SW edge (v00, v11, v12)
U_MAIN_SE = +28.80  # Upper 3-story Main Block SE end wall (above SE flat roof!)
U_SE = +34.38       # SE 1-story Wing far SE wall (v09..v10)

V_SW_WING = -15.65  # SE Clinic Wing far SW edge (v10..v11)
V_RAMP_S = -5.48    # Covered ramp / loading apron notch (v12)
V_TW_S = -2.93      # NW Stair/Elevator Tower projecting SW face (v02..v03)
V_MAIN_S = -2.28    # Main Block SW face (v00..v01, v04..v05)
V_MAIN_N = +11.77   # Main Block NE Stadium Mall face (v06..v07)
V_ENT_N = +14.11    # SE Entrance Pavilion projecting NE face (v08..v09)

T_EXT = 0.40        # Exterior brick + plaster wall thickness
T_INT = 0.14        # Interior partition thickness
EPS = 0.005         # Strict 5 mm separation -> ZERO diff-material coplanar overlaps!

# Vertical Elevations (flush on grade at Z = 0.000 m; exact 3 full stories over exposed plinth!)
Z_PLINTH = 1.40     # Floor 1 finished elevation in Main Block (exposed basement plinth below!)
FL_H = 3.60         # Floor-to-floor height (1.40 -> 5.00 -> 8.60 -> 12.20 cornice!)
SLAB_T = 0.24
CEIL_H = 2.94       # Clean 2x4 acoustic ceiling height above finished floor
FLOOR_ZS = [Z_PLINTH + i * FL_H for i in range(3)]   # [1.40, 5.00, 8.60]
Z_EAVE = 12.48      # Main block pale limestone cornice top / terracotta hip eave
Z_RIDGE = 15.10     # Main block perimeter terracotta hipped roof ridge
Z_WELL = 14.68      # Recessed central flat dark-EPDM roof well
Z_TW_EAVE = 15.65   # NW Stair/Elevator Tower pale limestone cornice top
Z_TW_PEAK = 17.25   # NW Stair/Elevator Tower 4-sided hipped terracotta apex
Z_SE_FLOOR = 0.56   # SE 1-story Entrance Pavilion floor (4 steps above plaza grade!)
Z_SE_ROOF = 4.92    # SE 1-story Wing flat white EPDM roof
Z_SE_PARA = 5.26    # SE 1-story Wing pale limestone parapet coping top

# Main Block Spine Corridor & Stairwell Bounds (strictly aligned to window piers -> zero clipping!)
V_CORR_S = +3.35
V_CORR_N = +6.15
ST_NW_U0, ST_NW_U1 = U_TW_W + 0.42, U_TW_W + 4.30    # NW Glass-Block Stairwell (-26.96 .. -23.08)
ST_NW_V0, ST_NW_V1 = V_TW_S + 0.42, V_CORR_S - 0.14  # Inside NW projecting tower (-2.51 .. +3.21)
ST_SE_U0, ST_SE_U1 = +21.40, +25.20                  # SE Secondary Stairwell (+21.40 .. +25.20)
ST_SE_V0, ST_SE_V1 = V_MAIN_S + 0.42, V_CORR_S - 0.14


def uv_to_xy(u: float, v: float):
    return (CX + u * COS_R - v * SIN_R, CY + u * SIN_R + v * COS_R)


def xy_to_uv(x: float, y: float):
    dx, dy = x - CX, y - CY
    return (dx * COS_R + dy * SIN_R, -dx * SIN_R + dy * COS_R)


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


def make_emissive_mat(name, rgb, strength=4.2):
    m = bpy.data.materials.new(name)
    _, p = _bsdf(m)
    p.inputs["Base Color"].default_value = (*rgb, 1.0)
    p.inputs["Emission Color"].default_value = (*rgb, 1.0)
    p.inputs["Emission Strength"].default_value = strength
    m.diffuse_color = (*rgb, 1.0)
    return m


def make_brick_mat(name, c1=(0.35, 0.100, 0.052), c2=(0.24, 0.068, 0.036),
                   mortar=(0.44, 0.41, 0.36), rough=0.84, bump=0.18):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.22
    bt.inputs["Row Height"].default_value = 0.072
    bt.inputs["Mortar Size"].default_value = 0.010
    bt.inputs["Mortar Smooth"].default_value = 0.28
    bt.inputs["Color1"].default_value = (*c1, 1.0)
    bt.inputs["Color2"].default_value = (*c2, 1.0)
    bt.inputs["Mortar"].default_value = (*mortar, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.35
    noise.inputs["Detail"].default_value = 5.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.80, 0.76, 0.72, 1.0)
    ramp.color_ramp.elements[1].position = 0.80
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.20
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


def make_limestone_mat(name, base=(0.70, 0.66, 0.57), dark=(0.59, 0.55, 0.47), rough=0.76):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.4
    noise.inputs["Detail"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (*dark, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (*base, 1.0)
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.08
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(noise.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    m.diffuse_color = (*base, 1.0)
    return m


def make_terracotta_tile_mat(name):
    """Ribbed Purdue Spanish/Mission terracotta clay-tile roof matching purdue_push_exterior_2020.jpg!"""
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = 0.68
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.24
    bt.inputs["Row Height"].default_value = 0.36
    bt.inputs["Mortar Size"].default_value = 0.022
    bt.inputs["Mortar Smooth"].default_value = 0.45
    bt.inputs["Color1"].default_value = (0.56, 0.19, 0.10, 1.0)
    bt.inputs["Color2"].default_value = (0.46, 0.145, 0.075, 1.0)
    bt.inputs["Mortar"].default_value = (0.28, 0.085, 0.045, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.32
    bmp.inputs["Distance"].default_value = 0.025
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    m.diffuse_color = (0.52, 0.17, 0.09, 1.0)
    return m


def make_arch_glass_mat(name, tint=(0.82, 0.89, 0.93), alpha=0.18, rough=0.04):
    """Capped-Facing architectural daylight glass + 100% transparent backfaces -> ZERO grazing TIR!"""
    m = bpy.data.materials.new(name)
    nt, _ = _bsdf(m)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (*tint, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (0.88, 0.94, 0.98, 1.0)
    glossy.inputs["Roughness"].default_value = rough
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.24
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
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


def make_glass_block_mat(name):
    """Iconic 1960s translucent 20x20 cm glass-block stairwell window (matches gsv_nw_stadium_ave.jpg!)."""
    m = bpy.data.materials.new(name)
    nt, _ = _bsdf(m)
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = 0.20
    bt.inputs["Row Height"].default_value = 0.20
    bt.inputs["Mortar Size"].default_value = 0.020
    bt.inputs["Mortar Smooth"].default_value = 0.14
    bt.inputs["Color1"].default_value = (0.64, 0.72, 0.70, 1.0)
    bt.inputs["Color2"].default_value = (0.56, 0.65, 0.63, 1.0)
    bt.inputs["Mortar"].default_value = (0.36, 0.37, 0.34, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Roughness"].default_value = 0.16
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.28
    bmp.inputs["Distance"].default_value = 0.014
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.82, 0.88, 0.86, 1.0)
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    mix_sh.inputs["Fac"].default_value = 0.38
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix_s = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(p.outputs["BSDF"], mix_sh.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_s.inputs["Fac"])
    nt.links.new(mix_sh.outputs["Shader"], mix_s.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])
    m.diffuse_color = (0.74, 0.82, 0.80, 0.65)
    return m


def make_acoustic_ceiling_mat(name, tile_rgb=(0.91, 0.90, 0.88), grid_rgb=(0.70, 0.70, 0.68)):
    """2x4 ft (0.61 m x 1.22 m) recessed acoustic T-bar ceiling tile grid."""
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


def make_terrazzo_mat(name, base=(0.80, 0.79, 0.75), fleck=(0.54, 0.52, 0.48), rough=0.26):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 28.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*fleck, 1.0)
    e1 = ramp.color_ramp.elements.new(0.24)
    e1.color = (*base, 1.0)
    ramp.color_ramp.elements[2].position = 1.0
    ramp.color_ramp.elements[2].color = (min(1.0, base[0] + 0.05), min(1.0, base[1] + 0.05), min(1.0, base[2] + 0.05), 1.0)
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    m.diffuse_color = (*base, 1.0)
    return m


def make_tile_mat(name, base=(0.76, 0.77, 0.75), rough=0.30, sz=0.45):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Brick Width"].default_value = sz
    bt.inputs["Row Height"].default_value = sz
    bt.inputs["Mortar Size"].default_value = 0.006
    bt.inputs["Color1"].default_value = (*base, 1.0)
    bt.inputs["Color2"].default_value = (base[0] * 0.95, base[1] * 0.95, base[2] * 0.95, 1.0)
    bt.inputs["Mortar"].default_value = (base[0] * 0.76, base[1] * 0.76, base[2] * 0.76, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    m.diffuse_color = (*base, 1.0)
    return m


def make_xray_screen_mat(name):
    """Procedural glowing blue-black chest X-ray / medical radiograph monitor display!"""
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = 0.10
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "RINGS"
    wave.inputs["Scale"].default_value = 5.5
    wave.inputs["Distortion"].default_value = 2.8
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (0.02, 0.06, 0.12, 1.0)
    e1 = ramp.color_ramp.elements.new(0.55)
    e1.color = (0.28, 0.44, 0.58, 1.0)
    ramp.color_ramp.elements[2].position = 0.92
    ramp.color_ramp.elements[2].color = (0.78, 0.88, 0.94, 1.0)
    nt.links.new(tc.outputs["UV"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 0.85
    m.diffuse_color = (0.18, 0.34, 0.48, 1.0)
    return m


def make_ehr_screen_mat(name):
    """Procedural clinical EHR / check-in desktop workstation display (zero blank white slabs!)."""
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = 0.12
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.0
    bt.inputs["Scale"].default_value = 4.5
    bt.inputs["Brick Width"].default_value = 0.55
    bt.inputs["Row Height"].default_value = 0.18
    bt.inputs["Mortar Size"].default_value = 0.03
    bt.inputs["Color1"].default_value = (0.12, 0.24, 0.38, 1.0)
    bt.inputs["Color2"].default_value = (0.24, 0.42, 0.58, 1.0)
    bt.inputs["Mortar"].default_value = (0.06, 0.11, 0.18, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(bt.outputs["Color"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 0.55
    m.diffuse_color = (0.16, 0.30, 0.46, 1.0)
    return m


# Crisp 5x7 uppercase bitmap font for 100% self-contained packed signage textures (ZERO external deps!)
_FONT5X7 = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "<": ["00010", "00100", "01000", "10000", "01000", "00100", "00010"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


def _create_packed_image(name, w, h, draw_fn):
    buf = [0.0] * (w * h * 4)

    def fill_rect(x0, y0, x1, y1, rgb):
        xa, xb = max(0, int(x0)), min(w, int(x1))
        ya, yb = max(0, int(y0)), min(h, int(y1))
        r, g, b = rgb
        for yy in range(ya, yb):
            row = (h - 1 - yy) * w * 4
            for xx in range(xa, xb):
                idx = row + xx * 4
                buf[idx], buf[idx + 1], buf[idx + 2], buf[idx + 3] = r, g, b, 1.0

    def draw_text(text, cx, y_top, scale, rgb):
        tw = len(text) * 6 * scale - scale
        x0 = int(cx - 0.5 * tw)
        for ci, ch in enumerate(text.upper()):
            glyph = _FONT5X7.get(ch, _FONT5X7[" "])
            gx = x0 + ci * 6 * scale
            for ry, row_s in enumerate(glyph):
                for rx, bit in enumerate(row_s):
                    if bit == "1":
                        fill_rect(gx + rx * scale, y_top + ry * scale,
                                  gx + (rx + 1) * scale, y_top + (ry + 1) * scale, rgb)

    draw_fn(fill_rect, draw_text, w, h)
    img = bpy.data.images.new(name, width=w, height=h, alpha=False)
    img.pixels.foreach_set(buf)
    img.pack()
    return img


def make_packed_image_mat(name, img, rough=0.35, metal=0.0):
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "CLIP"
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], p.inputs["Base Color"])
    m.diffuse_color = (0.7, 0.7, 0.7, 1.0)
    return m


def make_wood_mat(name, c1=(0.56, 0.38, 0.21), c2=(0.43, 0.27, 0.14), rough=0.38):
    """Architectural warm white-oak wood grain shader (100% procedural, realistic subtle wood fibers!)."""
    m = bpy.data.materials.new(name)
    nt, p = _bsdf(m)
    p.inputs["Roughness"].default_value = rough
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.65, 3.8, 0.65)
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 2.4
    wv.inputs["Distortion"].default_value = 2.4
    wv.inputs["Detail"].default_value = 3.5
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.20
    ramp.color_ramp.elements[0].color = (*c2, 1.0)
    ramp.color_ramp.elements[1].position = 0.80
    ramp.color_ramp.elements[1].color = (*c1, 1.0)
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.05
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(wv.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    m.diffuse_color = (*c1, 1.0)
    return m


def _build_packed_graphics():
    # 1) SW Rear Overhead Canopy Sign (matches gsv_nw_stadium_ave.jpg!)
    def _draw_rear(fr, dt, w, h):
        fr(0, 0, w, h, (0.93, 0.91, 0.85))
        fr(8, 8, w - 8, 18, (0.64, 0.48, 0.16))
        fr(8, h - 18, w - 8, h - 8, (0.64, 0.48, 0.16))
        fr(8, 8, 18, h - 8, (0.64, 0.48, 0.16))
        fr(w - 18, 8, w - 8, h - 8, (0.64, 0.48, 0.16))
        dt("PURDUE STUDENT HEALTH", w // 2, 34, 4, (0.16, 0.12, 0.08))
        dt("MAIN ENTRANCE", w // 2, 82, 5, (0.28, 0.18, 0.06))
        dt("<-- FRONT OF BUILDING", w // 2, 138, 4, (0.14, 0.11, 0.08))

    # 2) Main Lobby Navy Wall Gold Plaque Sign
    def _draw_lobby(fr, dt, w, h):
        fr(0, 0, w, h, (0.76, 0.61, 0.24))
        fr(10, 10, w - 10, h - 10, (0.11, 0.17, 0.27))
        fr(16, 16, w - 16, h - 16, (0.78, 0.63, 0.26))
        fr(20, 20, w - 20, h - 20, (0.11, 0.17, 0.27))
        dt("PURDUE UNIVERSITY", w // 2, 34, 5, (0.86, 0.72, 0.34))
        dt("STUDENT HEALTH CENTER", w // 2, 86, 4, (0.95, 0.94, 0.90))

    # 3) On-Site Pharmacy Bulkhead Sign
    def _draw_pharm(fr, dt, w, h):
        fr(0, 0, w, h, (0.11, 0.17, 0.27))
        fr(0, 0, w, 12, (0.80, 0.64, 0.24))
        fr(0, h - 12, w, h, (0.80, 0.64, 0.24))
        dt("PURDUE PHARMACY +", w // 2, 36, 6, (0.96, 0.95, 0.92))

    # 4) Exam Room Clinical Health & Anatomy Poster
    def _draw_chart(fr, dt, w, h):
        fr(0, 0, w, h, (0.96, 0.97, 0.98))
        fr(0, 0, w, 46, (0.12, 0.20, 0.32))
        dt("PURDUE HEALTH SERVICES", w // 2, 12, 3, (0.95, 0.88, 0.58))
        # Left anatomical silhouette + lungs & heart diagram
        fr(42, 68, 190, 232, (0.90, 0.94, 0.97))
        fr(96, 80, 136, 118, (0.72, 0.82, 0.88))   # head
        fr(68, 124, 164, 222, (0.64, 0.78, 0.86))  # torso
        fr(76, 136, 110, 190, (0.28, 0.56, 0.68))  # left lung
        fr(122, 136, 156, 190, (0.28, 0.56, 0.68)) # right lung
        fr(104, 148, 132, 178, (0.76, 0.20, 0.18)) # heart
        # Right clinical wellness info bars & chart
        dt("PREVENTIVE CARE", 345, 70, 2, (0.14, 0.26, 0.38))
        for ri, col in enumerate(((0.16, 0.44, 0.48), (0.22, 0.52, 0.62), (0.74, 0.56, 0.18), (0.26, 0.56, 0.46))):
            yy = 104 + ri * 30
            fr(222, yy, 244, yy + 16, col)
            fr(254, yy + 4, 468 - ri * 24, yy + 12, (0.34, 0.40, 0.46))

    # 5) Calming CAPS Suite 224 Botanical Art Prints (3 variations!)
    def _draw_art(palette):
        def _fn(fr, dt, w, h):
            bg, c1, c2, c3 = palette
            fr(0, 0, w, h, (0.96, 0.95, 0.92))
            fr(18, 18, w - 18, h - 18, bg)
            fr(46, 70, 120, 220, c1)
            fr(110, 48, 195, 220, c2)
            fr(175, 92, 232, 220, c3)
            fr(36, 198, w - 36, 226, (0.86, 0.82, 0.74))
        return _fn

    return {
        "sign_rear": make_packed_image_mat("PUSH_Sign_Rear_Mat", _create_packed_image("PUSH_Sign_Rear_Img", 640, 200, _draw_rear), rough=0.38),
        "sign_lobby": make_packed_image_mat("PUSH_Sign_Lobby_Mat", _create_packed_image("PUSH_Sign_Lobby_Img", 640, 160, _draw_lobby), rough=0.26, metal=0.25),
        "sign_pharmacy": make_packed_image_mat("PUSH_Sign_Pharmacy_Mat", _create_packed_image("PUSH_Sign_Pharmacy_Img", 640, 128, _draw_pharm), rough=0.32),
        "chart_exam": make_packed_image_mat("PUSH_Chart_Exam_Mat", _create_packed_image("PUSH_Chart_Exam_Img", 512, 260, _draw_chart), rough=0.36),
        "art_caps_1": make_packed_image_mat("PUSH_Art_CAPS_1", _create_packed_image("PUSH_Art_CAPS_1_Img", 280, 260, _draw_art(((0.84, 0.89, 0.86), (0.34, 0.52, 0.48), (0.18, 0.40, 0.44), (0.76, 0.62, 0.30)))), rough=0.45),
        "art_caps_2": make_packed_image_mat("PUSH_Art_CAPS_2", _create_packed_image("PUSH_Art_CAPS_2_Img", 280, 260, _draw_art(((0.88, 0.87, 0.82), (0.46, 0.58, 0.52), (0.28, 0.44, 0.48), (0.64, 0.52, 0.34)))), rough=0.45),
        "art_caps_3": make_packed_image_mat("PUSH_Art_CAPS_3", _create_packed_image("PUSH_Art_CAPS_3_Img", 280, 260, _draw_art(((0.84, 0.88, 0.90), (0.24, 0.46, 0.50), (0.44, 0.58, 0.54), (0.78, 0.64, 0.28)))), rough=0.45),
    }


def build_materials():
    mats = {
        "brick": make_brick_mat("PUSH_Brick_Exterior"),
        "limestone": make_limestone_mat("PUSH_Limestone"),
        "limestone_light": make_limestone_mat("PUSH_Limestone_Light", base=(0.80, 0.78, 0.72), dark=(0.71, 0.69, 0.63), rough=0.70),
        "terracotta": make_terracotta_tile_mat("PUSH_Terracotta_Tile"),
        "roof_epdm_dark": make_plain_mat("PUSH_Roof_EPDM_Dark", (0.16, 0.17, 0.18), rough=0.86),
        "roof_epdm_white": make_plain_mat("PUSH_Roof_EPDM_White", (0.76, 0.77, 0.76), rough=0.82),
        "bronze": make_plain_mat("PUSH_Dark_Bronze", (0.10, 0.095, 0.09), rough=0.34, metal=0.68),
        "aluminum": make_plain_mat("PUSH_Brushed_Aluminum", (0.72, 0.74, 0.76), rough=0.28, metal=0.82),
        "white_metal": make_plain_mat("PUSH_White_Metal", (0.88, 0.89, 0.89), rough=0.34, metal=0.35),
        "stainless": make_plain_mat("PUSH_Stainless_Steel", (0.78, 0.80, 0.82), rough=0.22, metal=0.90),
        "glass": make_arch_glass_mat("PUSH_Vision_Glass", tint=(0.84, 0.90, 0.94), alpha=0.18),
        "glass_clear": make_arch_glass_mat("PUSH_Interior_Glass", tint=(0.90, 0.94, 0.96), alpha=0.12),
        "glass_dark": make_plain_mat("PUSH_Basement_Spandrel", (0.06, 0.075, 0.085), rough=0.10, metal=0.20),
        "glass_block": make_glass_block_mat("PUSH_Glass_Block"),
        "plaster": make_plain_mat("PUSH_Plaster_Cream", (0.89, 0.87, 0.83), rough=0.76),
        "accent_sage": make_plain_mat("PUSH_CAPS_Sage_Wall", (0.48, 0.60, 0.56), rough=0.74),
        "accent_navy": make_plain_mat("PUSH_Reception_Navy", (0.12, 0.18, 0.28), rough=0.62),
        "ceiling": make_acoustic_ceiling_mat("PUSH_Acoustic_Ceiling"),
        "baseboard": make_plain_mat("PUSH_Rubber_Baseboard", (0.11, 0.11, 0.12), rough=0.52),
        "terrazzo": make_terrazzo_mat("PUSH_Healthcare_Terrazzo"),
        "clinic_tile": make_tile_mat("PUSH_Clinic_Floor_Tile", base=(0.74, 0.73, 0.69), rough=0.30),
        "lab_tile": make_tile_mat("PUSH_Lab_Floor_Tile", base=(0.66, 0.70, 0.72), rough=0.28),
        "restroom_tile": make_tile_mat("PUSH_Restroom_Tile", base=(0.78, 0.79, 0.78), rough=0.26, sz=0.32),
        "carpet_caps": make_plain_mat("PUSH_CAPS_Carpet", (0.30, 0.36, 0.38), rough=0.92),
        "carpet_admin": make_plain_mat("PUSH_Admin_Carpet", (0.24, 0.27, 0.33), rough=0.92),
        "warm_oak": make_wood_mat("PUSH_Warm_Oak", c1=(0.56, 0.38, 0.21), c2=(0.44, 0.28, 0.15), rough=0.38),
        "oak_panel": make_wood_mat("PUSH_Oak_Panel", c1=(0.48, 0.32, 0.17), c2=(0.37, 0.23, 0.12), rough=0.42),
        "dark_oak": make_wood_mat("PUSH_Dark_Oak", c1=(0.31, 0.18, 0.09), c2=(0.22, 0.12, 0.06), rough=0.36),
        "quartz_white": make_plain_mat("PUSH_Quartz_White", (0.93, 0.93, 0.92), rough=0.18),
        "medical_blue": make_plain_mat("PUSH_Medical_Blue", (0.14, 0.32, 0.48), rough=0.44),
        "teal_fabric": make_plain_mat("PUSH_Lounge_Teal", (0.16, 0.40, 0.44), rough=0.78),
        "warm_grey_fabric": make_plain_mat("PUSH_Lounge_Grey", (0.44, 0.45, 0.44), rough=0.80),
        "chair_fabric": make_plain_mat("PUSH_Chair_Fabric", (0.20, 0.23, 0.27), rough=0.78),
        "black_iron": make_plain_mat("PUSH_Black_Iron", (0.06, 0.06, 0.065), rough=0.40, metal=0.72),
        "safety_yellow": make_plain_mat("PUSH_Safety_Yellow", (0.86, 0.66, 0.06), rough=0.34),
        "safety_red": make_plain_mat("PUSH_Safety_Red", (0.74, 0.10, 0.10), rough=0.36),
        "purdue_gold": make_plain_mat("PUSH_Purdue_Gold", (0.78, 0.61, 0.22), rough=0.25, metal=0.78),
        "whiteboard": make_plain_mat("PUSH_Whiteboard", (0.94, 0.95, 0.96), rough=0.14),
        "foliage_green": make_plain_mat("PUSH_Foliage_Green", (0.14, 0.34, 0.16), rough=0.62),
        "ceramic_white": make_plain_mat("PUSH_Ceramic_Planter", (0.90, 0.89, 0.86), rough=0.24),
        "soil_dark": make_plain_mat("PUSH_Planter_Soil", (0.12, 0.08, 0.05), rough=0.95),
        "xray_screen": make_xray_screen_mat("PUSH_XRay_Screen"),
        "ehr_screen": make_ehr_screen_mat("PUSH_EHR_Screen"),
        "light_troffer": make_emissive_mat("PUSH_Light_Troffer", (1.0, 0.97, 0.90), strength=4.2),
        "exit_sign": make_emissive_mat("PUSH_Exit_Sign_Red", (0.96, 0.12, 0.08), strength=5.5),
    }
    mats.update(_build_packed_graphics())
    return mats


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
        self.custom_uvs = {}

    def uv_quad(self, pts_uvz, uvs, mat_key):
        m = self.mi(mat_key)
        vs = [self._v(u, v, z) for u, v, z in pts_uvz]
        try:
            f = self.bm.faces.new(vs)
            f.material_index = m
            self.custom_uvs[f] = {v: uv for v, uv in zip(vs, uvs)}
        except ValueError:
            pass

    def mi(self, key: str) -> int:
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_list)
            self.mat_list.append(self.mats[key])
        return self.mat_idx[key]

    def _v(self, u: float, v: float, z: float):
        x, y = uv_to_xy(u, v)
        return self.bm.verts.new((x, y, z))

    def poly_uvz(self, pts_uvz, mat_key, smooth=False):
        m = self.mi(mat_key)
        vs = [self._v(u, v, z) for u, v, z in pts_uvz]
        try:
            f = self.bm.faces.new(vs)
            f.material_index = m
            f.smooth = smooth
        except ValueError:
            pass

    def box(self, u0, u1, v0, v1, z0, z1, mat_key):
        if u1 - u0 < 1e-5 or v1 - v0 < 1e-5 or z1 - z0 < 1e-5:
            return
        m = self.mi(mat_key)
        vs = [
            self._v(u0, v0, z0), self._v(u1, v0, z0), self._v(u1, v1, z0), self._v(u0, v1, z0),
            self._v(u0, v0, z1), self._v(u1, v0, z1), self._v(u1, v1, z1), self._v(u0, v1, z1),
        ]
        for idxs in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)):
            try:
                f = self.bm.faces.new([vs[i] for i in idxs])
                f.material_index = m
            except ValueError:
                pass

    def cyl(self, uc, vc, z0, z1, r, segs=20, mat_key="stainless", r_top=None, smooth=True):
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

    def sphere(self, uc, vc, zc, r, segs=12, rings=8, mat_key="stainless"):
        x, y = uv_to_xy(uc, vc)
        m = self.mi(mat_key)
        ret = bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=r,
                                        matrix=Matrix.Translation((x, y, zc)))
        vset = set(ret["verts"])
        for f in self.bm.faces:
            if all(v in vset for v in f.verts):
                f.material_index = m
                f.smooth = True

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

    def stair_flight(self, u0, u1, v_start, v_end, z_start, z_end, n_steps=8, waist=0.20, mat_key="terrazzo"):
        """Monolithic smooth-soffit concrete stair flight along V (zero sawtooth underside gaps!)."""
        m = self.mi(mat_key)
        dv = (v_end - v_start) / n_steps
        dz = (z_end - z_start) / n_steps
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
        prof.append((v_end, max(0.012, z_end - waist)))
        prof.append((v_start, max(0.012, z_start - waist)))
        area2 = sum(prof[i][0] * prof[(i + 1) % len(prof)][1] - prof[(i + 1) % len(prof)][0] * prof[i][1]
                    for i in range(len(prof)))
        if area2 < 0:
            prof.reverse()
        v_left = [self._v(u0, pv, pz) for pv, pz in prof]
        v_right = [self._v(u1, pv, pz) for pv, pz in prof]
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
        for s in range(n_steps):
            vs = v_start + s * dv
            zt = z_start + (s + 1) * dz
            ns_a = min(vs, vs + 0.042 * (1.0 if dv > 0 else -1.0))
            ns_b = max(vs, vs + 0.042 * (1.0 if dv > 0 else -1.0))
            self.box(u0 + 0.02, u1 - 0.02, ns_a, ns_b, zt + 0.002, zt + 0.008, "black_iron")

    def finalize(self, col, root):
        non_custom = [f for f in self.bm.faces if f not in self.custom_uvs]
        bmesh.ops.recalc_face_normals(self.bm, faces=non_custom)
        uv_layer = self.bm.loops.layers.uv.verify()
        for f in self.bm.faces:
            if f in self.custom_uvs:
                uv_map = self.custom_uvs[f]
                for loop in f.loops:
                    loop[uv_layer].uv = uv_map[loop.vert]
                continue
            n = f.normal
            # Rotate normal into building-aligned (u, v, z) so brick courses stay 100% orthogonal!
            nu = abs(n.x * COS_R + n.y * SIN_R)
            nv = abs(-n.x * SIN_R + n.y * COS_R)
            nz = abs(n.z)
            for loop in f.loops:
                co = loop.vert.co
                u, v = xy_to_uv(co.x, co.y)
                if nz >= nu and nz >= nv:
                    loop[uv_layer].uv = (u, v)
                elif nu >= nv:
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
# Reusable Architectural Wall, Window, Limestone Trim & Roof Helpers
# ---------------------------------------------------------------------------
def add_punched_wall_v(mg: MeshGroup, u0, u1, v_out, v_in, z0, z1, openings, mat_ext, mat_int=None, inset_int_ends=0.0):
    """Punched wall along U with +/-4 mm inner-layer separation -> ZERO brick-vs-plaster coplanars!"""
    va, vb = min(v_out, v_in), max(v_out, v_in)
    us = sorted(set([u0, u1] + [x for o in openings for x in (o[0], o[1]) if u0 < x < u1]))
    zs = sorted(set([z0, z1] + [x for o in openings for x in (o[2], o[3]) if z0 < x < z1]))
    split = mat_int is not None and mat_int != mat_ext
    vm = v_out + (0.64 * (v_in - v_out)) if split else v_in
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


def add_punched_wall_u(mg: MeshGroup, v0, v1, u_out, u_in, z0, z1, openings, mat_ext, mat_int=None, inset_int_ends=0.0):
    """Punched wall along V with +/-4 mm inner-layer separation -> ZERO brick-vs-plaster coplanars!"""
    ua, ub = min(u_out, u_in), max(u_out, u_in)
    vs = sorted(set([v0, v1] + [x for o in openings for x in (o[0], o[1]) if v0 < x < v1]))
    zs = sorted(set([z0, z1] + [x for o in openings for x in (o[2], o[3]) if z0 < x < z1]))
    split = mat_int is not None and mat_int != mat_ext
    um = u_out + (0.64 * (u_in - u_out)) if split else u_in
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
                    iva = max(va + 0.004, v0 + inset_int_ends)
                    ivb = min(vb - 0.004, v1 - inset_int_ends)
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


def add_push_window_v(mg: MeshGroup, u0, u1, z0, z1, v_face, in_dir, basement=False):
    """Authentic PUSH window on NE/SW wall: proud 4-sided pale Indiana limestone surround,
    recessed light-aluminum 1-over-1 double-hung sash, flush interior sill, & clear daylight glass!"""
    out_dir = -in_dir
    bw = 0.11 if not basement else 0.085
    # Proud 4-sided pale Indiana limestone surround strictly clear of brick face (+0.006 .. +0.054)
    sa = min(v_face + out_dir * 0.006, v_face + out_dir * 0.054)
    sb = max(v_face + out_dir * 0.006, v_face + out_dir * 0.054)
    mg.box(u0 - bw, u1 + bw, sa, sb, z1 + 0.006, z1 + bw + 0.02, "limestone_light")
    mg.box(u0 - bw, u1 + bw, sa, sb, z0 - bw - 0.01, z0 - 0.006, "limestone_light")
    mg.box(u0 - bw, u0 - 0.006, sa, sb, z0 + 0.006, z1 - 0.006, "limestone_light")
    mg.box(u1 + 0.006, u1 + bw, sa, sb, z0 + 0.006, z1 - 0.006, "limestone_light")

    # Recessed aluminum window frame & 1-over-1 meeting rail strictly inside wall opening
    vf = v_face + in_dir * 0.14
    fa, fb = min(vf, vf + in_dir * 0.08), max(vf, vf + in_dir * 0.08)
    vg = vf + in_dir * 0.04
    ft = 0.045
    mg.box(u0 + 0.008, u0 + ft, fa, fb, z0 + 0.008, z1 - 0.008, "aluminum")
    mg.box(u1 - ft, u1 - 0.008, fa, fb, z0 + 0.008, z1 - 0.008, "aluminum")
    mg.box(u0 + ft + EPS, u1 - ft - EPS, fa, fb, z0 + 0.008, z0 + ft, "aluminum")
    mg.box(u0 + ft + EPS, u1 - ft - EPS, fa, fb, z1 - ft, z1 - 0.008, "aluminum")
    if basement:
        mg.box(u0 + ft + EPS, u1 - ft - EPS, vg - 0.012, vg + 0.012, z0 + ft + EPS, z1 - ft - EPS, "glass_dark")
        zm = 0.5 * (z0 + z1)
        mg.box(u0 + ft + EPS, u1 - ft - EPS, fa, fb, zm - 0.016, zm + 0.016, "aluminum")
    else:
        zm = z0 + 0.50 * (z1 - z0)
        mg.box(u0 + ft + EPS, u1 - ft - EPS, fa + EPS, fb - EPS, zm - 0.022, zm + 0.022, "aluminum")
        mg.box(u0 + ft + EPS, u1 - ft - EPS, vg - 0.003, vg + 0.003, z0 + ft + EPS, zm - 0.024, "glass")
        mg.box(u0 + ft + EPS, u1 - ft - EPS, vg - 0.003, vg + 0.003, zm + 0.024, z1 - ft - EPS, "glass")
        # Flush interior stone sill + 3-sided painted-plaster interior window reveal liners (ZERO raw brick inside!)
        ra = min(vf + in_dir * 0.088, v_face + in_dir * (T_EXT - 0.014))
        rb = max(vf + in_dir * 0.088, v_face + in_dir * (T_EXT - 0.014))
        mg.box(u0 + 0.008, u1 - 0.008, ra, rb, z0 + 0.014, z0 + 0.038, "limestone_light")
        pa = min(vf + in_dir * 0.096, v_face + in_dir * (T_EXT - 0.004))
        pb = max(vf + in_dir * 0.096, v_face + in_dir * (T_EXT - 0.004))
        mg.box(u0 + 0.014, u0 + 0.028, pa, pb, z0 + 0.044, z1 - 0.026, "plaster")
        mg.box(u1 - 0.028, u1 - 0.014, pa, pb, z0 + 0.044, z1 - 0.026, "plaster")
        mg.box(u0 + 0.014, u1 - 0.014, pa, pb, z1 - 0.024, z1 - 0.013, "plaster")


def add_push_window_u(mg: MeshGroup, v0, v1, z0, z1, u_face, in_dir, basement=False):
    """Authentic PUSH window on NW/SE end wall."""
    out_dir = -in_dir
    bw = 0.11 if not basement else 0.085
    sa = min(u_face + out_dir * 0.006, u_face + out_dir * 0.054)
    sb = max(u_face + out_dir * 0.006, u_face + out_dir * 0.054)
    mg.box(sa, sb, v0 - bw, v1 + bw, z1 + 0.006, z1 + bw + 0.02, "limestone_light")
    mg.box(sa, sb, v0 - bw, v1 + bw, z0 - bw - 0.01, z0 - 0.006, "limestone_light")
    mg.box(sa, sb, v0 - bw, v0 - 0.006, z0 + 0.006, z1 - 0.006, "limestone_light")
    mg.box(sa, sb, v1 + 0.006, v1 + bw, z0 + 0.006, z1 - 0.006, "limestone_light")

    uf = u_face + in_dir * 0.14
    fa, fb = min(uf, uf + in_dir * 0.08), max(uf, uf + in_dir * 0.08)
    ug = uf + in_dir * 0.04
    ft = 0.045
    mg.box(fa, fb, v0 + 0.008, v0 + ft, z0 + 0.008, z1 - 0.008, "aluminum")
    mg.box(fa, fb, v1 - ft, v1 - 0.008, z0 + 0.008, z1 - 0.008, "aluminum")
    mg.box(fa, fb, v0 + ft + EPS, v1 - ft - EPS, z0 + 0.008, z0 + ft, "aluminum")
    mg.box(fa, fb, v0 + ft + EPS, v1 - ft - EPS, z1 - ft, z1 - 0.008, "aluminum")
    if basement:
        mg.box(ug - 0.012, ug + 0.012, v0 + ft + EPS, v1 - ft - EPS, z0 + ft + EPS, z1 - ft - EPS, "glass_dark")
        zm = 0.5 * (z0 + z1)
        mg.box(fa, fb, v0 + ft + EPS, v1 - ft - EPS, zm - 0.016, zm + 0.016, "aluminum")
    else:
        zm = z0 + 0.50 * (z1 - z0)
        mg.box(fa + EPS, fb - EPS, v0 + ft + EPS, v1 - ft - EPS, zm - 0.022, zm + 0.022, "aluminum")
        mg.box(ug - 0.003, ug + 0.003, v0 + ft + EPS, v1 - ft - EPS, z0 + ft + EPS, zm - 0.024, "glass")
        mg.box(ug - 0.003, ug + 0.003, v0 + ft + EPS, v1 - ft - EPS, zm + 0.024, z1 - ft - EPS, "glass")
        ra = min(uf + in_dir * 0.088, u_face + in_dir * (T_EXT - 0.014))
        rb = max(uf + in_dir * 0.088, u_face + in_dir * (T_EXT - 0.014))
        mg.box(ra, rb, v0 + 0.008, v1 - 0.008, z0 + 0.014, z0 + 0.038, "limestone_light")
        pa = min(uf + in_dir * 0.096, u_face + in_dir * (T_EXT - 0.004))
        pb = max(uf + in_dir * 0.096, u_face + in_dir * (T_EXT - 0.004))
        mg.box(pa, pb, v0 + 0.014, v0 + 0.028, z0 + 0.044, z1 - 0.026, "plaster")
        mg.box(pa, pb, v1 - 0.028, v1 - 0.014, z0 + 0.044, z1 - 0.026, "plaster")
        mg.box(pa, pb, v0 + 0.014, v1 - 0.014, z1 - 0.024, z1 - 0.013, "plaster")


def add_caduceus_emblem(mg: MeshGroup, uc, v_face, zc, out_dir=+1.0):
    """Iconic 3D Brushed-Silver Medical Caduceus emblem on SE Entrance Wing NE wall (purdue_push_exterior_2020.jpg!)."""
    vp = v_face + out_dir * 0.045
    # Central vertical medical staff + top sphere finial
    mg.cyl(uc, vp, zc - 0.92, zc + 0.88, 0.036, 12, "stainless")
    mg.sphere(uc, vp, zc + 0.94, 0.075, 12, 8, "stainless")
    # Twin sculpted outstretched feathered wings (3 layered curved plumes per side!)
    for side in (-1.0, +1.0):
        mg.beam((uc, vp, zc + 0.72), (uc + side * 0.72, vp, zc + 0.86), 0.035, 0.095, "stainless")
        mg.beam((uc + side * 0.14, vp, zc + 0.62), (uc + side * 0.64, vp, zc + 0.70), 0.032, 0.078, "stainless")
        mg.beam((uc + side * 0.22, vp, zc + 0.52), (uc + side * 0.52, vp, zc + 0.56), 0.028, 0.062, "stainless")
    # Twin intertwined helical serpents spiraling cleanly around the central staff
    n_seg = 16
    for phase in (0.0, math.pi):
        pts = []
        for k in range(n_seg + 1):
            t = k / n_seg
            zz = (zc - 0.78) + t * 1.44
            amp = 0.22 * (0.35 + 0.65 * math.sin(math.pi * t))
            ang = phase + t * 2.5 * math.pi
            pts.append((uc + amp * math.sin(ang), vp + out_dir * (0.022 + 0.014 * math.cos(ang)), zz))
        for k in range(n_seg):
            mg.beam(pts[k], pts[k + 1], 0.032, 0.032, "stainless")


def add_perimeter_hipped_roof(mg: MeshGroup, u0, u1, v0, v1, z_eave, z_ridge, z_well, inset_u=4.6, inset_v=4.4):
    """Exact mitered 4-sided perimeter hipped terracotta clay-tile roof enclosing a recessed dark flat roof well
    with 3 rectangular mechanical shaft openings (matches indiana_2023_push_orthophoto.jpg!)."""
    ov = 0.28  # crisp eave overhang beyond brick walls
    eu0, eu1, ev0, ev1 = u0 - ov, u1 + ov, v0 - ov, v1 + ov
    ru0, ru1, rv0, rv1 = u0 + inset_u, u1 - inset_u, v0 + inset_v, v1 - inset_v
    # 4 mitered outer terracotta slopes (eave -> perimeter ridge ring)
    mg.poly_uvz([(eu0, ev0, z_eave), (eu1, ev0, z_eave), (ru1, rv0, z_ridge), (ru0, rv0, z_ridge)], "terracotta")
    mg.poly_uvz([(eu1, ev1, z_eave), (eu0, ev1, z_eave), (ru0, rv1, z_ridge), (ru1, rv1, z_ridge)], "terracotta")
    mg.poly_uvz([(eu0, ev1, z_eave), (eu0, ev0, z_eave), (ru0, rv0, z_ridge), (ru0, rv1, z_ridge)], "terracotta")
    mg.poly_uvz([(eu1, ev0, z_eave), (eu1, ev1, z_eave), (ru1, rv1, z_ridge), (ru1, rv0, z_ridge)], "terracotta")
    # Closed soffit underside at eave overhang (watertight!)
    mg.box(eu0, eu1, ev0, ev1, z_eave - 0.14, z_eave - 0.006, "limestone_light")
    # Crisp terracotta ridge cap rolls along all 4 perimeter ridges & 4 diagonal hips
    for p0, p1 in (
        ((ru0, rv0, z_ridge + 0.04), (ru1, rv0, z_ridge + 0.04)),
        ((ru0, rv1, z_ridge + 0.04), (ru1, rv1, z_ridge + 0.04)),
        ((ru0, rv0, z_ridge + 0.04), (ru0, rv1, z_ridge + 0.04)),
        ((ru1, rv0, z_ridge + 0.04), (ru1, rv1, z_ridge + 0.04)),
        ((eu0, ev0, z_eave + 0.04), (ru0, rv0, z_ridge + 0.04)),
        ((eu1, ev0, z_eave + 0.04), (ru1, rv0, z_ridge + 0.04)),
        ((eu1, ev1, z_eave + 0.04), (ru1, rv1, z_ridge + 0.04)),
        ((eu0, ev1, z_eave + 0.04), (ru0, rv1, z_ridge + 0.04)),
    ):
        mg.beam(p0, p1, 0.22, 0.16, "terracotta")
    # Inner parapet flashing dropping from ridge ring down to recessed flat dark-EPDM roof well
    mg.box(ru0, ru1, rv0 - 0.10, rv0 + 0.08, z_well, z_ridge - 0.01, "bronze")
    mg.box(ru0, ru1, rv1 - 0.08, rv1 + 0.10, z_well, z_ridge - 0.01, "bronze")
    mg.box(ru0 - 0.10, ru0 + 0.08, rv0 + 0.09, rv1 - 0.09, z_well, z_ridge - 0.01, "bronze")
    mg.box(ru1 - 0.08, ru1 + 0.10, rv0 + 0.09, rv1 - 0.09, z_well, z_ridge - 0.01, "bronze")
    mg.box(ru0 + 0.09, ru1 - 0.09, rv0 + 0.09, rv1 - 0.09, z_well - 0.18, z_well, "roof_epdm_dark")
    # 3 Rectangular Rooftop Mechanical Shaft Openings / Louvered Monitors (indiana_2023_push_orthophoto.jpg!)
    for mu in (-14.5, +4.5, +19.5):
        mg.box(mu - 1.65, mu + 1.65, 4.75 - 1.35, 4.75 + 1.35, z_well + EPS, z_well + 0.72, "aluminum")
        mg.box(mu - 1.45, mu + 1.45, 4.75 - 1.15, 4.75 + 1.15, z_well + 0.726, z_well + 0.80, "bronze")
    # Tall Red-Brick Chimney with Limestone Cap rising through NW roof slope (purdue_push_exterior_2020.jpg!)
    mg.box(-17.8, -16.4, +1.5, +2.8, z_eave - 0.5, z_ridge + 2.15, "brick")
    mg.box(-17.92, -16.28, +1.38, +2.92, z_ridge + 2.156, z_ridge + 2.34, "limestone_light")


def add_hipped_tower_cap(mg: MeshGroup, u0, u1, v0, v1, z_eave, z_peak):
    """4-sided hipped terracotta clay-tile cap on NW Stair/Elevator Tower (gsv_nw_stadium_ave.jpg!)."""
    ov = 0.24
    eu0, eu1, ev0, ev1 = u0 - ov, u1 + ov, v0 - ov, v1 + ov
    uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    ru0, ru1 = uc - 0.9, uc + 0.9
    mg.poly_uvz([(eu0, ev0, z_eave), (eu1, ev0, z_eave), (ru1, vc, z_peak), (ru0, vc, z_peak)], "terracotta")
    mg.poly_uvz([(eu1, ev1, z_eave), (eu0, ev1, z_eave), (ru0, vc, z_peak), (ru1, vc, z_peak)], "terracotta")
    mg.poly_uvz([(eu0, ev1, z_eave), (eu0, ev0, z_eave), (ru0, vc, z_peak)], "terracotta")
    mg.poly_uvz([(eu1, ev0, z_eave), (eu1, ev1, z_eave), (ru1, vc, z_peak)], "terracotta")
    mg.box(eu0, eu1, ev0, ev1, z_eave - 0.14, z_eave - 0.006, "limestone_light")
    mg.beam((ru0, vc, z_peak + 0.03), (ru1, vc, z_peak + 0.03), 0.20, 0.14, "terracotta")


# ---------------------------------------------------------------------------
# Exterior Builder: Main 3-Story Block, NW Glass-Block Tower, Covered Ramp,
# SE 1-Story Flat-Roofed Entrance & Clinic Wing, Caduceus, & Terracotta Roofs
# ---------------------------------------------------------------------------
def build_exterior(mats, col, root):
    mg = MeshGroup("PUSH_Exterior_Shell", mats)

    # Window elevation bands strictly aligned to interior Floors 1, 2, 3 (ZERO slab/ceiling clipping!)
    # Floor 1: 1.40..5.00 -> win 2.30..4.02; Floor 2: 5.00..8.60 -> win 5.90..7.62; Floor 3: 8.60..12.20 -> win 9.50..11.22
    win_bands = [(zf + 0.90, zf + 2.62) for zf in FLOOR_ZS]
    base_win_z = (0.42, 1.18)
    win_w = 1.42

    # --- 1. NE STADIUM MALL MAIN FACADE (v = V_MAIN_N = +11.77, u = U_NW .. U_MAIN_SE) ---
    # 12 bays along u = -34.54 .. +16.57 (Floors 1-3 + Ground) + 4 bays above Entrance Wing (+16.57 .. +28.80, Floors 2-3)!
    ne_ops = []
    ne_wins = []
    for k in range(12):
        uc = (U_NW + 2.05) + k * ((U_NE_STEP - 1.70 - (U_NW + 2.05)) / 11.0)
        wu0, wu1 = uc - 0.5 * win_w, uc + 0.5 * win_w
        ne_ops.append((wu0, wu1, base_win_z[0], base_win_z[1]))
        ne_wins.append((wu0, wu1, base_win_z[0], base_win_z[1], True))
        for za, zb in win_bands:
            ne_ops.append((wu0, wu1, za, zb))
            ne_wins.append((wu0, wu1, za, zb, False))
    for k in range(4):
        uc = (U_NE_STEP + 1.55) + k * ((U_MAIN_SE - 1.55 - (U_NE_STEP + 1.55)) / 3.0)
        wu0, wu1 = uc - 0.5 * win_w, uc + 0.5 * win_w
        for za, zb in win_bands[1:]:   # Floors 2 & 3 rising cleanly above SE Entrance Wing!
            ne_ops.append((wu0, wu1, za, zb))
            ne_wins.append((wu0, wu1, za, zb, False))
    # Wide open full-height Floor 1 Lobby portal connecting SE Entrance Pavilion seamlessly under Floor 2-3 wall!
    ne_ops.append((+17.00, U_MAIN_SE - T_EXT, 0.00, 4.36))

    add_punched_wall_v(mg, U_NW, U_MAIN_SE, V_MAIN_N, V_MAIN_N - T_EXT, 0.00, Z_EAVE - 0.36,
                       ne_ops, "brick", "plaster", inset_int_ends=T_EXT)
    for wu0, wu1, za, zb, is_b in ne_wins:
        add_push_window_v(mg, wu0, wu1, za, zb, V_MAIN_N, -1.0, basement=is_b)

    # --- 2. SW UNIVERSITY ST REAR FACADE (v = V_MAIN_S = -2.28) ---
    # Section A: NW of Tower (U_NW .. U_TW_W): 2 columns x Floors 1-3 + Ground
    sw_a_ops, sw_a_wins = [], []
    for k in range(2):
        uc = (U_NW + 1.85) + k * ((U_TW_W - 1.75 - (U_NW + 1.85)))
        wu0, wu1 = uc - 0.5 * win_w, uc + 0.5 * win_w
        sw_a_ops.append((wu0, wu1, base_win_z[0], base_win_z[1]))
        sw_a_wins.append((wu0, wu1, base_win_z[0], base_win_z[1], True))
        for za, zb in win_bands:
            sw_a_ops.append((wu0, wu1, za, zb))
            sw_a_wins.append((wu0, wu1, za, zb, False))
    add_punched_wall_v(mg, U_NW, U_TW_W, V_MAIN_S, V_MAIN_S + T_EXT, 0.00, Z_EAVE - 0.36,
                       sw_a_ops, "brick", "plaster", inset_int_ends=T_EXT)
    for wu0, wu1, za, zb, is_b in sw_a_wins:
        add_push_window_v(mg, wu0, wu1, za, zb, V_MAIN_S, +1.0, basement=is_b)

    # Section B: Exact 12 evenly spaced SW bays (U_TW_E .. U_SW_WING, gsv_nw_stadium_ave.jpg!)
    sw_b_ops, sw_b_wins = [], []
    for k in range(12):
        uc = (U_TW_E + 1.65) + k * ((U_SW_WING - 1.55 - (U_TW_E + 1.65)) / 11.0)
        wu0, wu1 = uc - 0.5 * win_w, uc + 0.5 * win_w
        if k < 8:
            sw_b_ops.append((wu0, wu1, base_win_z[0], base_win_z[1]))
            sw_b_wins.append((wu0, wu1, base_win_z[0], base_win_z[1], True))
        for za, zb in win_bands:
            sw_b_ops.append((wu0, wu1, za, zb))
            sw_b_wins.append((wu0, wu1, za, zb, False))
    # Main Block Floor 2-3 wall continuing above SE SW Clinic Wing (U_SW_WING .. U_MAIN_SE) with 2 upper bays
    for k in range(2):
        uc = (U_SW_WING + 2.15) + k * ((U_MAIN_SE - 2.15 - (U_SW_WING + 2.15)))
        wu0, wu1 = uc - 0.5 * win_w, uc + 0.5 * win_w
        for za, zb in win_bands[1:]:
            sw_b_ops.append((wu0, wu1, za, zb))
            sw_b_wins.append((wu0, wu1, za, zb, False))
    # Open Floor 1 passage from SW Clinic Wing into Main Block Floor 1 + plaster jacket over SE interior stub!
    sw_b_ops.append((U_SW_WING + 1.2, U_MAIN_SE - 0.42, 1.43, 4.30))
    add_punched_wall_v(mg, U_TW_E, U_MAIN_SE, V_MAIN_S, V_MAIN_S + T_EXT, 0.00, Z_EAVE - 0.36,
                       sw_b_ops, "brick", "plaster", inset_int_ends=T_EXT)
    for wu0, wu1, za, zb, is_b in sw_b_wins:
        add_push_window_v(mg, wu0, wu1, za, zb, V_MAIN_S, +1.0, basement=is_b)

    # --- 3. ICONIC NW PROJECTING STAIR/ELEVATOR TOWER (U_TW_W .. U_TW_E, V_TW_S = -2.93) ---
    # Glass-block vertical stairwell window + attic square louver + Ground Rear Entrance & Glazed Vestibule!
    tw_ops = [
        (U_TW_W + 1.10, U_TW_W + 2.65, 3.85, 10.75),   # Iconic tall vertical glass-block stairwell window!
        (U_TW_W + 1.25, U_TW_W + 2.50, 13.55, 14.70),  # Square attic penthouse louver window!
        (U_TW_W + 0.90, U_TW_W + 3.05, 0.04, 2.55),    # Ground Rear Entrance double doors!
        (U_TW_W + 3.45, U_TW_E - 0.65, 0.04, 2.75),    # Ground Glazed Vestibule opening!
    ]
    add_punched_wall_v(mg, U_TW_W, U_TW_E, V_TW_S, V_TW_S + T_EXT, 0.00, Z_TW_EAVE - 0.32,
                       tw_ops, "brick", "plaster", inset_int_ends=T_EXT)
    # Tower West & East 0.66 m side returns + upper penthouse side/back brick walls above main eave
    for u_s, in_u in ((U_TW_W, +1.0), (U_TW_E, -1.0)):
        mg.box(min(u_s, u_s + in_u * 0.34), max(u_s, u_s + in_u * 0.34), V_TW_S + 0.006, V_MAIN_S - 0.006, 0.00, Z_TW_EAVE - 0.32, "brick")
        mg.box(min(u_s, u_s + in_u * 0.34), max(u_s, u_s + in_u * 0.34), V_MAIN_S, V_MAIN_S + 4.10, Z_EAVE - 0.20, Z_TW_EAVE - 0.32, "brick")
    mg.box(U_TW_W + 0.006, U_TW_E - 0.006, V_MAIN_S + 3.75, V_MAIN_S + 4.10, Z_EAVE - 0.20, Z_TW_EAVE - 0.32, "brick")
    # Tower pale limestone cornice & 4-sided hipped terracotta roof cap!
    mg.box(U_TW_W - 0.10, U_TW_E + 0.10, V_TW_S - 0.10, V_MAIN_S + 4.20, Z_TW_EAVE - 0.315, Z_TW_EAVE, "limestone_light")
    add_hipped_tower_cap(mg, U_TW_W, U_TW_E, V_TW_S, V_MAIN_S + 4.10, Z_TW_EAVE + 0.005, Z_TW_PEAK)
    # Tall Glass-Block Stairwell Window w/ proud 4-sided pale limestone surround (gsv_nw_stadium_ave.jpg!)
    gb_u0, gb_u1, gb_z0, gb_z1 = U_TW_W + 1.10, U_TW_W + 2.65, 3.85, 10.75
    mg.box(gb_u0 - 0.14, gb_u1 + 0.14, V_TW_S - 0.06, V_TW_S - 0.004, gb_z1 + 0.004, gb_z1 + 0.16, "limestone_light")
    mg.box(gb_u0 - 0.14, gb_u1 + 0.14, V_TW_S - 0.06, V_TW_S - 0.004, gb_z0 - 0.16, gb_z0 - 0.004, "limestone_light")
    mg.box(gb_u0 - 0.14, gb_u0 - 0.004, V_TW_S - 0.06, V_TW_S - 0.004, gb_z0, gb_z1, "limestone_light")
    mg.box(gb_u1 + 0.004, gb_u1 + 0.14, V_TW_S - 0.06, V_TW_S - 0.004, gb_z0, gb_z1, "limestone_light")
    mg.box(gb_u0 + EPS, gb_u1 - EPS, V_TW_S + 0.12, V_TW_S + 0.24, gb_z0 + EPS, gb_z1 - EPS, "glass_block")
    # Attic penthouse square louver window
    mg.box(U_TW_W + 1.15, U_TW_W + 2.60, V_TW_S - 0.05, V_TW_S - 0.004, 14.704, 14.82, "limestone_light")
    mg.box(U_TW_W + 1.15, U_TW_W + 2.60, V_TW_S - 0.05, V_TW_S - 0.004, 13.43, 13.546, "limestone_light")
    mg.box(U_TW_W + 1.26, U_TW_W + 2.49, V_TW_S + 0.12, V_TW_S + 0.22, 13.56, 14.69, "bronze")
    # Ground Rear Entrance Canopy, Double Doors, Glazed Aluminum Vestibule, Yellow Bollards & Overhead Sign!
    mg.box(U_TW_W + 0.15, U_TW_E + 0.40, V_TW_S - 2.65, V_TW_S - 0.006, 2.86, 3.12, "aluminum")
    # Recessed double entry doors (left)
    mg.box(U_TW_W + 0.92, U_TW_W + 3.03, V_TW_S + 0.12, V_TW_S + 0.22, 2.46, 2.54, "aluminum")
    for du in (U_TW_W + 0.95, U_TW_W + 1.97, U_TW_W + 3.00):
        mg.box(du - 0.035, du + 0.035, V_TW_S + 0.12, V_TW_S + 0.22, 0.04, 2.455, "aluminum")
    mg.box(U_TW_W + 0.99, U_TW_W + 2.96, V_TW_S + 0.16, V_TW_S + 0.17, 0.25, 2.45, "glass")
    # Glazed vestibule box projecting under canopy (right half) + yellow safety bollards + overhead sign!
    v_vb0, v_vb1 = V_TW_S - 2.35, V_TW_S - 0.02
    u_vb0, u_vb1 = U_TW_W + 3.35, U_TW_E + 0.15
    for mu in (u_vb0, 0.5 * (u_vb0 + u_vb1), u_vb1):
        mg.box(mu - 0.04, mu + 0.04, v_vb0 - 0.04, v_vb0 + 0.04, 0.01, 2.85, "aluminum")
    mg.box(u_vb0 + 0.045, u_vb1 - 0.045, v_vb0 - 0.004, v_vb0 + 0.004, 0.15, 2.84, "glass")
    mg.box(u_vb0 - 0.004, u_vb0 + 0.004, v_vb0 + 0.045, v_vb1 - 0.01, 0.15, 2.84, "glass")
    mg.box(u_vb1 - 0.004, u_vb1 + 0.004, v_vb0 + 0.045, v_vb1 - 0.01, 0.15, 2.84, "glass")
    for bu in (u_vb0 + 0.15, u_vb0 + 1.45, u_vb0 + 2.75, u_vb1 - 0.15):
        mg.cyl(bu, v_vb0 - 0.35, 0.005, 0.92, 0.065, 12, "safety_yellow")
    mg.beam((u_vb0 + 0.15, v_vb0 - 0.35, 0.88), (u_vb1 - 0.15, v_vb0 - 0.35, 0.88), 0.075, 0.075, "safety_yellow")
    # Overhead directional sign box atop rear entrance canopy w/ crisp packed graphic texture (gsv_nw_stadium_ave.jpg!)
    mg.box(U_TW_W + 3.25, U_TW_W + 5.75, V_TW_S - 2.55, V_TW_S - 2.38, 3.13, 4.02, "whiteboard")
    mg.box(U_TW_W + 3.20, U_TW_W + 5.80, V_TW_S - 2.57, V_TW_S - 2.36, 4.024, 4.08, "purdue_gold")
    mg.uv_quad(
        [(U_TW_W + 3.28, V_TW_S - 2.556, 3.16), (U_TW_W + 5.72, V_TW_S - 2.556, 3.16),
         (U_TW_W + 5.72, V_TW_S - 2.556, 3.99), (U_TW_W + 3.28, V_TW_S - 2.556, 3.99)],
        [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)],
        "sign_rear",
    )

    # --- 4. NW END FACADE (U_NW = -34.54, gsv_nw_end_closeup.jpg) & SE UPPER END FACADE (U_MAIN_SE = +28.80) ---
    nw_ops, nw_wins = [], []
    for vc in (+1.20, +8.30):
        wv0, wv1 = vc - 0.5 * win_w, vc + 0.5 * win_w
        nw_ops.append((wv0, wv1, base_win_z[0], base_win_z[1]))
        nw_wins.append((wv0, wv1, base_win_z[0], base_win_z[1], True))
        for za, zb in win_bands:
            nw_ops.append((wv0, wv1, za, zb))
            nw_wins.append((wv0, wv1, za, zb, False))
    add_punched_wall_u(mg, V_MAIN_S + 0.26, V_MAIN_N - 0.26, U_NW, U_NW + T_EXT, 0.00, Z_EAVE - 0.36,
                       nw_ops, "brick", "plaster", inset_int_ends=T_EXT)
    for wv0, wv1, za, zb, is_b in nw_wins:
        add_push_window_u(mg, wv0, wv1, za, zb, U_NW, +1.0, basement=is_b)

    # SE Upper End Wall (U_MAIN_SE = +28.80, Floors 2 & 3 rising above SE flat white roof!)
    se_up_ops, se_up_wins = [], []
    for vc in (+1.60, +7.90):
        wv0, wv1 = vc - 0.5 * win_w, vc + 0.5 * win_w
        for za, zb in win_bands[1:]:
            se_up_ops.append((wv0, wv1, za, zb))
            se_up_wins.append((wv0, wv1, za, zb, False))
    add_punched_wall_u(mg, V_MAIN_S + 0.26, V_MAIN_N - 0.26, U_MAIN_SE, U_MAIN_SE - T_EXT, Z_SE_ROOF + 0.02, Z_EAVE - 0.36,
                       se_up_ops, "brick", "plaster", inset_int_ends=T_EXT)
    for wv0, wv1, za, zb, is_b in se_up_wins:
        add_push_window_u(mg, wv0, wv1, za, zb, U_MAIN_SE, -1.0, basement=is_b)

    # --- 5. FOUR CONTINUOUS PALE INDIANA LIMESTONE HORIZONTAL BELT COURSES & CORNICE ON MAIN BLOCK ---
    for bz0, bz1, proj in ((1.30, 1.44, 0.055), (5.05, 5.20, 0.055), (8.58, 8.74, 0.055), (Z_EAVE - 0.355, Z_EAVE, 0.14)):
        # NE face (skip Z=1.30..5.20 behind SE Entrance Pavilion!)
        u_ne_end = U_NE_STEP - 0.01 if bz1 < 5.30 else U_MAIN_SE + proj
        mg.box(U_NW - proj, u_ne_end, V_MAIN_N + 0.005, V_MAIN_N + proj, bz0, bz1, "limestone_light")
        # SW face (split cleanly around NW Tower)
        u_sw_end = U_SW_WING - 0.01 if bz1 < 5.30 else U_MAIN_SE + proj
        mg.box(U_NW - proj, U_TW_W - 0.005, V_MAIN_S - proj, V_MAIN_S - 0.005, bz0, bz1, "limestone_light")
        mg.box(U_TW_E + 0.005, u_sw_end, V_MAIN_S - proj, V_MAIN_S - 0.005, bz0, bz1, "limestone_light")
        # NW end face
        mg.box(U_NW - proj, U_NW - 0.005, V_MAIN_S - 0.004, V_MAIN_N + 0.004, bz0, bz1, "limestone_light")
        # SE upper end face (Floors 2 & 3 above flat roof)
        if bz0 > Z_SE_ROOF:
            mg.box(U_MAIN_SE + 0.005, U_MAIN_SE + proj, V_MAIN_S - 0.004, V_MAIN_N + 0.004, bz0, bz1, "limestone_light")

    # --- 6. PERIMETER HIPPED TERRACOTTA CLAY-TILE ROOF + RECESSED DARK CENTRAL WELL ---
    add_perimeter_hipped_roof(mg, U_NW, U_MAIN_SE, V_MAIN_S, V_MAIN_N, Z_EAVE + 0.005, Z_RIDGE, Z_WELL)

    # --- 7. EXTENDED CARE COVERED RAMP & BRICK RETAINING WALL ON SW SIDE (gsv_sw_ramp_closeup.jpg!) ---
    # Glazed dark-bronze covered ramp (+8.2..+14.1) transitioning into brick retaining wall (+14.2..+20.24)!
    mg.box(+14.20, U_SW_WING - 0.01, -5.20, -4.88, 0.00, 2.25, "brick")
    mg.box(+14.14, U_SW_WING - 0.01, -5.24, -4.84, 2.256, 2.38, "limestone_light")
    mg.box(+8.20, U_SW_WING - 0.01, -4.85, V_MAIN_S - 0.02, 2.52, 2.74, "bronze")
    mg.box(+8.30, U_SW_WING - 0.02, -4.835, V_MAIN_S - 0.04, 0.008, 0.25, "limestone")
    for ru in (+8.4, +10.3, +12.2, +14.1, +16.2, +18.4):
        mg.box(ru - 0.04, ru + 0.04, -4.84, -4.76, 0.26, 2.51, "bronze")
    mg.box(+8.45, +14.05, -4.81, -4.79, 0.30, 2.50, "glass")
    mg.box(+14.15, +18.35, -4.81, -4.79, 0.30, 2.50, "glass")

    # --- 8. SE 1-STORY FLAT-ROOFED ENTRANCE & CLINIC WING (purdue_push_exterior_2020.jpg + gsv_sw_ramp_closeup.jpg!) ---
    # NE Main Public Entrance Wall (v = V_ENT_N = +14.11, u = U_NE_STEP .. U_SE)
    # 3 Tall Monumental Limestone-Framed Glazed Bays (u = +18.90..+27.60, 100% unobstructed into Lobby!) + Silver Caduceus!
    ent_ops = [
        (+18.90, +21.50, 0.57, 4.42),   # Left tall glazed storefront bay
        (+21.95, +24.55, 0.57, 4.42),   # Center double entrance doors + tall transom bay
        (+25.00, +27.60, 0.57, 4.42),   # Right tall glazed storefront bay
    ]
    add_punched_wall_v(mg, U_NE_STEP, U_SE, V_ENT_N, V_ENT_N - T_EXT, 0.00, Z_SE_PARA - 0.20,
                       ent_ops, "brick", "plaster", inset_int_ends=T_EXT)
    # Monumental Pale Indiana Limestone Framing Piers & Continuous Header around all 3 entrance bays!
    mg.box(+18.45, +28.05, V_ENT_N - 0.12, V_ENT_N + 0.09, 4.426, 4.72, "limestone_light")
    for pu0, pu1 in ((+18.47, +18.89), (+21.51, +21.94), (+24.56, +24.99), (+27.61, +28.03)):
        mg.box(pu0, pu1, V_ENT_N - 0.14, V_ENT_N + 0.08, 0.584, 4.406, "limestone_light")
    # Tall Multi-Pane Dark-Bronze Storefront Sidelights & Center White Double Entrance Doors (purdue_push_exterior_2020.jpg!)
    v_eg = V_ENT_N - 0.20
    for b_idx, (bu0, bu1) in enumerate(((+18.90, +21.50), (+21.95, +24.55), (+25.00, +27.60))):
        bum = 0.5 * (bu0 + bu1)
        mg.box(bu0 + EPS, bu1 - EPS, v_eg - 0.04, v_eg + 0.04, 0.565, 0.64, "bronze")
        mg.box(bu0 + EPS, bu1 - EPS, v_eg - 0.04, v_eg + 0.04, 4.34, 4.415, "bronze")
        mg.box(bu0 + EPS, bu0 + 0.06, v_eg - 0.04, v_eg + 0.04, 0.645, 4.335, "bronze")
        mg.box(bu1 - 0.06, bu1 - EPS, v_eg - 0.04, v_eg + 0.04, 0.645, 4.335, "bronze")
        # Crisp painted-plaster interior jamb & head reveal liners (ZERO raw brick inside storefront reveals!)
        mg.box(bu0 + 0.012, bu0 + 0.028, V_ENT_N - T_EXT + 0.008, v_eg - 0.048, 0.58, 4.394, "plaster")
        mg.box(bu1 - 0.028, bu1 - 0.012, V_ENT_N - T_EXT + 0.008, v_eg - 0.048, 0.58, 4.394, "plaster")
        mg.box(bu0 + 0.030, bu1 - 0.030, V_ENT_N - T_EXT + 0.008, v_eg - 0.048, 4.396, 4.410, "plaster")
        if b_idx == 1:
            # Center double entrance doors (crisp white commercial doors + push bars + tall upper transom!)
            mg.box(bu0 + 0.065, bu1 - 0.065, v_eg - 0.045, v_eg + 0.045, 2.76, 2.86, "white_metal")
            mg.box(bum - 0.03, bum + 0.03, v_eg - 0.04, v_eg + 0.04, 0.645, 2.755, "white_metal")
            mg.box(bum - 0.025, bum + 0.025, v_eg - 0.035, v_eg + 0.035, 2.865, 4.335, "bronze")
            mg.box(bu0 + 0.08, bum - 0.04, v_eg - 0.03, v_eg + 0.03, 0.645, 0.88, "white_metal")
            mg.box(bum + 0.04, bu1 - 0.08, v_eg - 0.03, v_eg + 0.03, 0.645, 0.88, "white_metal")
            mg.box(bu0 + 0.14, bum - 0.10, v_eg - 0.065, v_eg + 0.065, 1.56, 1.62, "stainless")
            mg.box(bum + 0.10, bu1 - 0.14, v_eg - 0.065, v_eg + 0.065, 1.56, 1.62, "stainless")
            mg.box(bu0 + 0.07, bu1 - 0.07, v_eg - 0.003, v_eg + 0.003, 0.885, 4.33, "glass")
        else:
            # Tall 2x3 dark-bronze storefront window bays opening straight into sunlit Main Lobby!
            mg.box(bum - 0.025, bum + 0.025, v_eg - 0.035, v_eg + 0.035, 0.645, 4.335, "bronze")
            for hz in (1.75, 2.86):
                mg.box(bu0 + 0.065, bu1 - 0.065, v_eg - 0.035, v_eg + 0.035, hz - 0.025, hz + 0.025, "bronze")
            mg.box(bu0 + 0.07, bu1 - 0.07, v_eg - 0.003, v_eg + 0.003, 0.65, 4.33, "glass")
    # Broad Pale Concrete Entrance Landing, 4 Plaza Steps, & Crisp White Pipe Handrails (purdue_push_exterior_2020.jpg!)
    for s_i in range(4):
        sz1 = 0.554 - s_i * 0.135
        sz0 = max(0.008, sz1 - 0.135)
        mg.box(+18.15 - s_i * 0.18, +28.35 + s_i * 0.18, V_ENT_N + 0.01, V_ENT_N + 1.50 + s_i * 0.36, sz0, sz1, "limestone_light")
    for hu in (+21.80, +24.70, +27.70):
        mg.beam((hu, V_ENT_N + 1.35, 1.48), (hu, V_ENT_N + 2.65, 0.92), 0.042, 0.042, "white_metal")
        mg.cyl(hu, V_ENT_N + 1.35, 0.565, 1.48, 0.022, 10, "white_metal")
        mg.cyl(hu, V_ENT_N + 2.65, 0.01, 0.92, 0.022, 10, "white_metal")
    # Sculpted 3D Brushed-Silver Medical Caduceus Emblem on SE Entrance Brick Wall!
    add_caduceus_emblem(mg, +32.70, V_ENT_N, 3.05, out_dir=+1.0)

    # SE Entrance Wing NW short return (u = U_NE_STEP, v = V_MAIN_N .. V_ENT_N)
    mg.box(U_NE_STEP, U_NE_STEP + 0.36, V_MAIN_N + 0.006, V_ENT_N - 0.26, 0.00, Z_SE_PARA - 0.20, "brick")

    # SE Far End Wall (u = U_SE = +34.38, v = V_SW_WING .. V_ENT_N, 29.77 m) w/ 4 clinic windows clear above Labcorp bench!
    se_end_ops, se_end_wins = [], []
    for vc in (-12.0, -6.5, -1.0, +4.5):
        wv0, wv1 = vc - 0.5 * win_w, vc + 0.5 * win_w
        se_end_ops.append((wv0, wv1, 2.42, 3.92))
        se_end_wins.append((wv0, wv1, 2.42, 3.92))
    add_punched_wall_u(mg, V_SW_WING + 0.26, V_ENT_N - 0.26, U_SE, U_SE - T_EXT, 0.00, Z_SE_PARA - 0.20,
                       se_end_ops, "brick", "plaster", inset_int_ends=T_EXT)
    for wv0, wv1, za, zb in se_end_wins:
        add_push_window_u(mg, wv0, wv1, za, zb, U_SE, -1.0)

    # SE Wing SW Wall (v = V_SW_WING = -15.65, u = U_SW_WING .. U_SE) w/ 2 clinic windows (gsv_sw_univ_south.jpg!)
    se_sw_ops, se_sw_wins = [], []
    for uc in (+24.5, +29.5):
        wu0, wu1 = uc - 0.5 * win_w, uc + 0.5 * win_w
        se_sw_ops.append((wu0, wu1, 2.42, 3.92))
        se_sw_wins.append((wu0, wu1, 2.42, 3.92))
    add_punched_wall_v(mg, U_SW_WING, U_SE, V_SW_WING, V_SW_WING + T_EXT, 0.00, Z_SE_PARA - 0.20,
                       se_sw_ops, "brick", "plaster", inset_int_ends=T_EXT)
    for wu0, wu1, za, zb in se_sw_wins:
        add_push_window_v(mg, wu0, wu1, za, zb, V_SW_WING, +1.0)

    # SE Wing NW Face facing SW Parking Lot (u = U_SW_WING = +20.24, v = V_SW_WING .. V_MAIN_S, gsv_sw_ramp_closeup.jpg!)
    # 3 limestone-framed clinic windows + projecting flat pale-concrete loading overhang canopy + 3 yellow dock bumpers!
    se_nw_ops, se_nw_wins = [], []
    for vc in (-12.5, -8.8, -5.8):
        wv0, wv1 = vc - 0.68, vc + 0.68
        se_nw_ops.append((wv0, wv1, 1.95, 3.48))
        se_nw_wins.append((wv0, wv1, 1.95, 3.48))
    add_punched_wall_u(mg, V_SW_WING + 0.26, V_MAIN_S - 0.006, U_SW_WING, U_SW_WING + T_EXT, 0.00, Z_SE_PARA - 0.20,
                       se_nw_ops, "brick", "plaster", inset_int_ends=T_EXT)
    for wv0, wv1, za, zb in se_nw_wins:
        add_push_window_u(mg, wv0, wv1, za, zb, U_SW_WING, +1.0)
    # Projecting flat pale-concrete ambulance/loading canopy overhang (gsv_sw_ramp_closeup.jpg!)
    mg.box(U_SW_WING - 3.65, U_SW_WING - 0.006, -10.40, V_MAIN_S - 0.01, 4.18, 4.52, "limestone_light")
    # Loading dock concrete apron + yellow safety edge + 3 dark rubber dock bumpers + low brick screen wall w/ limestone coping!
    mg.box(U_SW_WING - 1.35, U_SW_WING - 0.01, -10.30, -5.60, 0.008, 0.88, "limestone")
    mg.box(U_SW_WING - 1.38, U_SW_WING - 0.025, -10.285, -5.615, 0.886, 1.02, "safety_yellow")
    for dv in (-9.6, -8.0, -6.4):
        mg.box(U_SW_WING - 1.46, U_SW_WING - 1.39, dv - 0.16, dv + 0.16, 0.62, 1.00, "black_iron")
    mg.box(U_SW_WING - 1.85, U_SW_WING - 0.01, -14.80, -14.48, 0.00, 1.76, "brick")
    mg.box(U_SW_WING - 1.85, U_SW_WING - 1.53, -14.47, -10.50, 0.00, 1.76, "brick")
    mg.box(U_SW_WING - 1.90, U_SW_WING - 0.01, -14.85, -14.43, 1.766, 1.87, "limestone_light")
    mg.box(U_SW_WING - 1.90, U_SW_WING - 1.48, -14.42, -10.45, 1.766, 1.87, "limestone_light")

    # SE 1-Story Wing Continuous Pale Limestone Parapet Coping & White EPDM Flat Roof w/ Rooftop RTUs!
    mg.box(U_NE_STEP - 0.06, U_SE + 0.06, V_ENT_N - 0.44, V_ENT_N + 0.06, Z_SE_PARA - 0.195, Z_SE_PARA, "limestone_light")
    mg.box(U_SW_WING - 0.06, U_SE + 0.06, V_SW_WING - 0.06, V_SW_WING + 0.44, Z_SE_PARA - 0.195, Z_SE_PARA, "limestone_light")
    mg.box(U_SE - 0.44, U_SE + 0.06, V_SW_WING + 0.45, V_ENT_N - 0.45, Z_SE_PARA - 0.195, Z_SE_PARA, "limestone_light")
    mg.box(U_SW_WING - 0.06, U_SW_WING + 0.44, V_SW_WING + 0.45, V_MAIN_S - 0.01, Z_SE_PARA - 0.195, Z_SE_PARA, "limestone_light")
    mg.box(U_NE_STEP - 0.06, U_NE_STEP + 0.44, V_MAIN_N + 0.01, V_ENT_N - 0.45, Z_SE_PARA - 0.195, Z_SE_PARA, "limestone_light")
    # Recessed White EPDM Flat Roof Decks cleanly around the upper Main Block (ZERO overlap!)
    mg.box(U_NE_STEP + 0.40, U_SE - 0.40, V_MAIN_N + 0.022, V_ENT_N - 0.40, Z_SE_ROOF - 0.22, Z_SE_ROOF, "roof_epdm_white")
    mg.box(U_MAIN_SE + 0.01, U_SE - 0.40, V_MAIN_S + 0.01, V_MAIN_N, Z_SE_ROOF - 0.22, Z_SE_ROOF, "roof_epdm_white")
    mg.box(U_SW_WING + 0.40, U_SE - 0.40, V_SW_WING + 0.40, V_MAIN_S, Z_SE_ROOF - 0.22, Z_SE_ROOF, "roof_epdm_white")
    # Rooftop HVAC RTU unit & exhaust vents on SE white flat roof (indiana_2023_push_orthophoto.jpg!)
    mg.box(+25.8, +28.4, -10.8, -8.6, Z_SE_ROOF + EPS, Z_SE_ROOF + 1.15, "aluminum")
    mg.box(+26.0, +28.2, -10.6, -8.8, Z_SE_ROOF + 1.156, Z_SE_ROOF + 1.24, "bronze")
    for vu, vv in ((+23.5, -12.2), (+30.5, -6.5), (+31.5, +4.0)):
        mg.cyl(vu, vv, Z_SE_ROOF + EPS, Z_SE_ROOF + 0.65, 0.28, 14, "stainless")

    return mg.finalize(col, root)


# ---------------------------------------------------------------------------
# Reusable Interior Architectural & Healthcare Furnishings Helpers
# (Connected Local-Basis Chairs, Detailed Casework, Zero Coplanar Overlaps!)
# ---------------------------------------------------------------------------
def add_baseboard_v(mg: MeshGroup, u0, u1, v_face, out_dir, z0, openings=(), h=0.115):
    cuts = sorted(set([u0, u1] + [x for o in openings for x in (o[0] - 0.08, o[1] + 0.08) if u0 < x < u1]))
    va = min(v_face + out_dir * 0.004, v_face + out_dir * 0.015)
    vb = max(v_face + out_dir * 0.004, v_face + out_dir * 0.015)
    for i in range(len(cuts) - 1):
        ua, ub = cuts[i], cuts[i + 1]
        uc = 0.5 * (ua + ub)
        if ub - ua > 0.06 and not any((o[0] - 0.08) <= uc <= (o[1] + 0.08) for o in openings):
            mg.box(ua + 0.004, ub - 0.004, va, vb, z0 + 0.025, z0 + h, "baseboard")


def add_baseboard_u(mg: MeshGroup, v0, v1, u_face, out_dir, z0, openings=(), h=0.115):
    cuts = sorted(set([v0, v1] + [x for o in openings for x in (o[0] - 0.08, o[1] + 0.08) if v0 < x < v1]))
    ua = min(u_face + out_dir * 0.004, u_face + out_dir * 0.015)
    ub = max(u_face + out_dir * 0.004, u_face + out_dir * 0.015)
    for i in range(len(cuts) - 1):
        va, vb = cuts[i], cuts[i + 1]
        vc = 0.5 * (va + vb)
        if vb - va > 0.06 and not any((o[0] - 0.08) <= vc <= (o[1] + 0.08) for o in openings):
            mg.box(ua, ub, va + 0.004, vb - 0.004, z0 + 0.025, z0 + h, "baseboard")


def add_corridor_rail_v(mg: MeshGroup, u0, u1, v_face, out_dir, z0, openings=()):
    """Doorway-aware warm oak healthcare bumper handrail (strictly clear of all doors & jambs!)."""
    cuts = sorted(set([u0, u1] + [x for o in openings for x in (o[0] - 0.14, o[1] + 0.14) if u0 < x < u1]))
    va = min(v_face + out_dir * 0.014, v_face + out_dir * 0.058)
    vb = max(v_face + out_dir * 0.014, v_face + out_dir * 0.058)
    for i in range(len(cuts) - 1):
        ua, ub = cuts[i], cuts[i + 1]
        uc = 0.5 * (ua + ub)
        if ub - ua > 0.45 and not any((o[0] - 0.14) <= uc <= (o[1] + 0.14) for o in openings):
            mg.box(ua + 0.04, ub - 0.04, va, vb, z0 + 0.892, z0 + 0.968, "warm_oak")


def add_coffee_table(mg: MeshGroup, u0, u1, v0, v1, z0):
    """Sleek 4-legged warm-oak healthcare lounge coffee table (replaces solid blocks!)."""
    mg.box(u0, u1, v0, v1, z0 + 0.39, z0 + 0.435, "warm_oak")
    mg.box(u0 + 0.06, u1 - 0.06, v0 + 0.06, v1 - 0.06, z0 + 0.34, z0 + 0.388, "dark_oak")
    for lu in (u0 + 0.08, u1 - 0.08):
        for lv in (v0 + 0.08, v1 - 0.08):
            mg.cyl(lu, lv, z0 + 0.006, z0 + 0.388, 0.022, 10, "warm_oak", r_top=0.028)


def add_framed_whiteboard_u(mg: MeshGroup, u_face, out_dir, v0, v1, z0, z1):
    """Framed architectural whiteboard with dark-bronze trim & marker tray."""
    ua = min(u_face + out_dir * 0.014, u_face + out_dir * 0.036)
    ub = max(u_face + out_dir * 0.014, u_face + out_dir * 0.036)
    mg.box(ua, ub, v0, v1, z0, z1, "whiteboard")
    fa = min(u_face + out_dir * 0.010, u_face + out_dir * 0.046)
    fb = max(u_face + out_dir * 0.010, u_face + out_dir * 0.046)
    mg.box(fa, fb, v0 - 0.03, v1 + 0.03, z1 + 0.004, z1 + 0.038, "bronze")
    mg.box(fa, fb, v0 - 0.03, v1 + 0.03, z0 - 0.042, z0 - 0.004, "bronze")
    mg.box(fa, fb, v0 - 0.038, v0 - 0.004, z0, z1, "bronze")
    mg.box(fa, fb, v1 + 0.004, v1 + 0.038, z0, z1, "bronze")
    ta = min(u_face + out_dir * 0.048, u_face + out_dir * 0.11)
    tb = max(u_face + out_dir * 0.048, u_face + out_dir * 0.11)
    mg.box(ta, tb, v0 + 0.25, v1 - 0.25, z0 - 0.036, z0 - 0.012, "stainless")


def add_framed_door_v(mg: MeshGroup, uc, v_wall, zf, w=1.00, h=2.18, plaque=True, vision_lite=True):
    jw = 0.068
    mg.box(uc - 0.5 * w - jw, uc - 0.5 * w - 0.004, v_wall - 0.095, v_wall + 0.095, zf + 0.026, zf + h - 0.006, "bronze")
    mg.box(uc + 0.5 * w + 0.004, uc + 0.5 * w + jw, v_wall - 0.095, v_wall + 0.095, zf + 0.026, zf + h - 0.006, "bronze")
    mg.box(uc - 0.5 * w - jw, uc + 0.5 * w + jw, v_wall - 0.098, v_wall + 0.098, zf + h + 0.006, zf + h + 0.075, "bronze")
    if vision_lite:
        # Flush oak stiles & rails with crisp dark-bronze vision-lite trim (ZERO vertical light slits!)
        mg.box(uc - 0.5 * w + 0.015, uc + 0.120, v_wall - 0.020, v_wall + 0.020, zf + 0.026, zf + h - 0.02, "warm_oak")
        mg.box(uc + 0.300, uc + 0.5 * w - 0.015, v_wall - 0.020, v_wall + 0.020, zf + 0.026, zf + h - 0.02, "warm_oak")
        mg.box(uc + 0.120, uc + 0.300, v_wall - 0.020, v_wall + 0.020, zf + 0.026, zf + 1.18, "warm_oak")
        mg.box(uc + 0.120, uc + 0.300, v_wall - 0.020, v_wall + 0.020, zf + 1.94, zf + h - 0.02, "warm_oak")
        mg.box(uc + 0.120, uc + 0.136, v_wall - 0.026, v_wall + 0.026, zf + 1.182, zf + 1.938, "bronze")
        mg.box(uc + 0.284, uc + 0.300, v_wall - 0.026, v_wall + 0.026, zf + 1.182, zf + 1.938, "bronze")
        mg.box(uc + 0.120, uc + 0.300, v_wall - 0.026, v_wall + 0.026, zf + 1.182, zf + 1.198, "bronze")
        mg.box(uc + 0.120, uc + 0.300, v_wall - 0.026, v_wall + 0.026, zf + 1.922, zf + 1.938, "bronze")
        mg.box(uc + 0.138, uc + 0.282, v_wall - 0.004, v_wall + 0.004, zf + 1.200, zf + 1.920, "glass_clear")
    else:
        mg.box(uc - 0.5 * w + 0.015, uc + 0.5 * w - 0.015, v_wall - 0.020, v_wall + 0.020, zf + 0.026, zf + h - 0.02, "warm_oak")
    mg.box(uc + 0.5 * w - 0.16, uc + 0.5 * w - 0.06, v_wall - 0.055, v_wall + 0.055, zf + 0.96, zf + 1.00, "stainless")
    if plaque:
        side_s = +1.0 if v_wall < 4.7 else -1.0
        px = uc - 0.5 * w - 0.20
        va = min(v_wall + side_s * 0.078, v_wall + side_s * 0.095)
        vb = max(v_wall + side_s * 0.078, v_wall + side_s * 0.095)
        mg.box(px - 0.09, px + 0.09, va, vb, zf + 1.42, zf + 1.56, "accent_navy")
        va2 = min(v_wall + side_s * 0.096, v_wall + side_s * 0.104)
        vb2 = max(v_wall + side_s * 0.096, v_wall + side_s * 0.104)
        mg.box(px - 0.065, px + 0.065, va2, vb2, zf + 1.45, zf + 1.53, "purdue_gold")


def add_framed_door_u(mg: MeshGroup, u_wall, vc, zf, w=1.00, h=2.18, leaf=True):
    jw = 0.068
    mg.box(u_wall - 0.095, u_wall + 0.095, vc - 0.5 * w - jw, vc - 0.5 * w - 0.004, zf + 0.026, zf + h - 0.006, "bronze")
    mg.box(u_wall - 0.095, u_wall + 0.095, vc + 0.5 * w + 0.004, vc + 0.5 * w + jw, zf + 0.026, zf + h - 0.006, "bronze")
    mg.box(u_wall - 0.098, u_wall + 0.098, vc - 0.5 * w - jw, vc + 0.5 * w + jw, zf + h + 0.006, zf + h + 0.075, "bronze")
    if leaf:
        mg.box(u_wall - 0.020, u_wall + 0.020, vc - 0.5 * w + 0.015, vc + 0.5 * w - 0.015, zf + 0.026, zf + h - 0.02, "warm_oak")
        mg.box(u_wall - 0.055, u_wall + 0.055, vc + 0.25, vc + 0.36, zf + 0.96, zf + 1.00, "stainless")


def add_ergo_chair(mg: MeshGroup, uc, vc, z0, face_uv=(0.0, 1.0), seat_mat="chair_fabric"):
    """Connected 5-star caster ergonomic swivel chair with bolted L-shaped backrest spine & T-armrests."""
    ux, uy = face_uv
    ln = math.hypot(ux, uy) or 1.0
    ux, uy = ux / ln, uy / ln
    vx, vy = -uy, ux

    def local_box(du0, du1, dv0, dv1, dz0, dz1, mat_key, shear_u=0.0):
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

    mg.cyl(uc, vc, z0 + 0.08, z0 + 0.42, 0.025, 10, "black_iron")
    for k in range(5):
        ang = 2 * math.pi * k / 5.0
        ca, sa = math.cos(ang), math.sin(ang)
        mg.beam((uc, vc, z0 + 0.10), (uc + 0.24 * ca, vc + 0.24 * sa, z0 + 0.055), 0.028, 0.024, "black_iron")
        mg.cyl(uc + 0.24 * ca, vc + 0.24 * sa, z0 + EPS, z0 + 0.052, 0.020, 8, "black_iron")
    local_box(-0.14, +0.10, -0.10, +0.10, 0.405, 0.448, "black_iron")
    # Sculpted 2-tier waterfall cushioned seat!
    local_box(-0.22, +0.20, -0.22, +0.22, 0.450, 0.492, seat_mat)
    local_box(-0.20, +0.18, -0.20, +0.20, 0.492, 0.514, seat_mat)
    # Bolted L-shaped steel spine connecting seat mechanism cleanly to contoured backrest!
    local_box(-0.27, -0.04, -0.038, +0.038, 0.415, 0.446, "black_iron")
    local_box(-0.28, -0.238, -0.036, +0.036, 0.425, 0.640, "black_iron", -0.022)
    local_box(-0.30, -0.258, -0.040, +0.040, 0.635, 0.855, "black_iron", -0.028)
    local_box(-0.29, -0.25, -0.14, +0.14, 0.64, 0.69, "black_iron")
    # Contoured 3-segment ergonomic backrest (lumbar + mid-back + reclined shoulder crown!)
    local_box(-0.276, -0.250, -0.215, +0.215, 0.555, 0.680, "black_iron", +0.012)
    local_box(-0.249, -0.205, -0.208, +0.208, 0.558, 0.680, seat_mat, +0.012)
    local_box(-0.264, -0.238, -0.212, +0.212, 0.680, 0.825, "black_iron", -0.026)
    local_box(-0.237, -0.194, -0.205, +0.205, 0.680, 0.825, seat_mat, -0.026)
    local_box(-0.290, -0.264, -0.202, +0.202, 0.825, 0.955, "black_iron", -0.032)
    local_box(-0.263, -0.222, -0.194, +0.194, 0.825, 0.948, seat_mat, -0.032)
    for sv in (-1.0, +1.0):
        a0, a1 = (0.04, 0.245) if sv > 0 else (-0.245, -0.04)
        local_box(-0.04, +0.04, a0, a1, 0.420, 0.445, "black_iron")
        local_box(-0.026, +0.026, sv * 0.230 - 0.015, sv * 0.230 + 0.015, 0.435, 0.645, "black_iron")
        local_box(-0.12, +0.14, sv * 0.235 - 0.026, sv * 0.235 + 0.026, 0.648, 0.674, "black_iron")
        local_box(-0.10, +0.12, sv * 0.235 - 0.020, sv * 0.235 + 0.020, 0.674, 0.686, "black_iron")


def add_lounge_armchair(mg: MeshGroup, uc, vc, z0, face_uv=(0.0, 1.0), fab_mat="teal_fabric"):
    """Sculpted modern healthcare waiting-room / CAPS lounge armchair w/ beveled cushions, sloped arms & oak legs!"""
    ux, uy = face_uv
    ln = math.hypot(ux, uy) or 1.0
    ux, uy = ux / ln, uy / ln
    vx, vy = -uy, ux

    def lbox(du0, du1, dv0, dv1, dz0, dz1, mk, shear_u=0.0):
        m = mg.mi(mk)
        pts = [
            (du0, dv0, dz0), (du1, dv0, dz0), (du1, dv1, dz0), (du0, dv1, dz0),
            (du0 + shear_u, dv0, dz1), (du1 + shear_u, dv0, dz1),
            (du1 + shear_u, dv1, dz1), (du0 + shear_u, dv1, dz1),
        ]
        vs = [mg._v(uc + ux * a + vx * b, vc + uy * a + vy * b, z0 + c) for a, b, c in pts]
        for idxs in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)):
            try:
                f = mg.bm.faces.new([vs[i] for i in idxs])
                f.material_index = m
            except ValueError:
                pass

    # 4 splayed tapered solid-oak legs + slim oak under-frame
    for lu in (-0.28, +0.26):
        for lv in (-0.30, +0.30):
            mg.cyl(uc + ux * lu + vx * lv, vc + uy * lu + vy * lv, z0 + EPS, z0 + 0.34, 0.020, 12, "warm_oak", r_top=0.028)
    lbox(-0.31, +0.29, -0.33, +0.33, 0.332, 0.378, "warm_oak")
    # Sculpted 2-tier beveled plush seat cushion (no sharp box slab!)
    lbox(-0.29, +0.29, -0.28, +0.28, 0.382, 0.468, fab_mat)
    lbox(-0.27, +0.27, -0.26, +0.26, 0.468, 0.496, fab_mat)
    # Tapered gently-sloped upholstered armrests with rounded top bolster cap!
    for sv in (-1.0, +1.0):
        va, vb = (0.282, 0.348) if sv > 0 else (-0.348, -0.282)
        va2, vb2 = (0.290, 0.340) if sv > 0 else (-0.340, -0.290)
        lbox(-0.33, +0.24, va, vb, 0.382, 0.625, fab_mat, shear_u=-0.045)
        lbox(-0.35, +0.19, va2, vb2, 0.625, 0.654, fab_mat, shear_u=-0.015)
    # Contoured 2-tier reclined backrest cushion w/ supportive lumbar bolster!
    lbox(-0.33, -0.20, -0.28, +0.28, 0.44, 0.68, fab_mat, shear_u=-0.055)
    lbox(-0.37, -0.25, -0.265, +0.265, 0.68, 0.875, fab_mat, shear_u=-0.055)


def add_potted_plant(mg: MeshGroup, uc, vc, z0, h_scale=1.0):
    """Sculpted ceramic-potted indoor architectural ficus/fern planter for CAPS & Lobby warmth."""
    mg.cyl(uc, vc, z0 + 0.008, z0 + 0.42 * h_scale, 0.16 * h_scale, 16, "ceramic_white", r_top=0.22 * h_scale)
    mg.cyl(uc, vc, z0 + 0.39 * h_scale, z0 + 0.425 * h_scale, 0.195 * h_scale, 16, "soil_dark")
    # Branching woody stems + lush layered foliage crown
    for k in range(7):
        ang = 2.0 * math.pi * k / 7.0 + 0.3
        ca, sa = math.cos(ang), math.sin(ang)
        rad = (0.14 + 0.10 * (k % 2)) * h_scale
        top_z = z0 + (0.95 + 0.18 * (k % 3)) * h_scale
        mg.beam((uc, vc, z0 + 0.41 * h_scale), (uc + rad * ca, vc + rad * sa, top_z), 0.022, 0.022, "dark_oak")
        mg.sphere(uc + rad * ca, vc + rad * sa, top_z + 0.04 * h_scale, (0.14 + 0.03 * (k % 2)) * h_scale, 10, 7, "foliage_green")
    mg.sphere(uc, vc, z0 + 1.18 * h_scale, 0.17 * h_scale, 10, 7, "foliage_green")


def add_exam_table(mg: MeshGroup, uc, vc, z0, along_v=True):
    """Realistic clinical outpatient medical exam table (oak/steel drawer cabinet, upholstered blue top,
    reclining backrest cushion, white exam paper roll, & retractable front footstep!)."""
    if along_v:
        mg.box(uc - 0.34, uc + 0.34, vc - 0.84, vc + 0.84, z0 + EPS, z0 + 0.10, "black_iron")
        mg.box(uc - 0.36, uc + 0.36, vc - 0.86, vc + 0.86, z0 + 0.105, z0 + 0.74, "quartz_white")
        # Side drawer fronts & stainless pulls
        for side_u in (-1.0, +1.0):
            uf = uc + side_u * 0.36
            u0, u1 = min(uf + side_u * 0.004, uf + side_u * 0.018), max(uf + side_u * 0.004, uf + side_u * 0.018)
            for dv0, dv1 in ((-0.74, -0.05), (+0.05, +0.74)):
                mg.box(u0, u1, vc + dv0, vc + dv1, z0 + 0.18, z0 + 0.66, "oak_panel")
                mg.box(min(uf + side_u * 0.020, uf + side_u * 0.032), max(uf + side_u * 0.020, uf + side_u * 0.032),
                       vc + 0.5 * (dv0 + dv1) - 0.08, vc + 0.5 * (dv0 + dv1) + 0.08, z0 + 0.56, z0 + 0.58, "stainless")
        # Padded blue vinyl exam mattress + gently inclined backrest + white sanitary paper roll!
        mg.box(uc - 0.388, uc + 0.388, vc - 0.92, vc + 0.35, z0 + 0.745, z0 + 0.84, "medical_blue")
        mg.beam((uc, vc + 0.34, z0 + 0.80), (uc, vc + 0.92, z0 + 1.18), 0.74, 0.10, "medical_blue")
        mg.beam((uc - 0.28, vc + 0.88, z0 + 1.16), (uc + 0.28, vc + 0.88, z0 + 1.16), 0.10, 0.10, "whiteboard")
        mg.box(uc - 0.26, uc + 0.26, vc - 1.12, vc - 0.86, z0 + 0.14, z0 + 0.20, "black_iron")
    else:
        mg.box(uc - 0.84, uc + 0.84, vc - 0.34, vc + 0.34, z0 + EPS, z0 + 0.10, "black_iron")
        mg.box(uc - 0.86, uc + 0.86, vc - 0.36, vc + 0.36, z0 + 0.105, z0 + 0.74, "quartz_white")
        mg.box(uc - 0.92, uc + 0.35, vc - 0.38, vc + 0.38, z0 + 0.745, z0 + 0.84, "medical_blue")
        mg.beam((uc + 0.34, vc, z0 + 0.80), (uc + 0.92, vc, z0 + 1.18), 0.74, 0.10, "medical_blue")
        mg.beam((uc + 0.88, vc - 0.28, z0 + 1.16), (uc + 0.88, vc + 0.28, z0 + 1.16), 0.10, 0.10, "whiteboard")


def add_medical_sink_cabinet_v(mg: MeshGroup, u0, u1, v_wall, z0, face_v=+1.0):
    """Clinical exam room oak & white-quartz sink counter, gooseneck faucet, upper wall cabinets & glove dispenser."""
    va = v_wall + (0.01 if face_v > 0 else -0.60)
    vb = v_wall + (0.60 if face_v > 0 else -0.01)
    vf = vb if face_v > 0 else va
    uc = 0.5 * (u0 + u1)
    mg.box(u0 + 0.03, u1 - 0.03, va + 0.03, vb - 0.03, z0 + EPS, z0 + 0.09, "black_iron")
    mg.box(u0, u1, va, vb, z0 + 0.095, z0 + 0.86, "warm_oak")
    mg.box(u0 - 0.015, u1 + 0.015, va - 0.015, vb + 0.015, z0 + 0.865, z0 + 0.91, "quartz_white")
    # Recessed lower doors & stainless pulls
    for da, db in ((u0 + 0.05, uc - 0.02), (uc + 0.02, u1 - 0.05)):
        mg.box(da, db, min(vf + face_v * 0.004, vf + face_v * 0.018), max(vf + face_v * 0.004, vf + face_v * 0.018),
               z0 + 0.14, z0 + 0.80, "oak_panel")
        mg.box(0.5 * (da + db) - 0.06, 0.5 * (da + db) + 0.06,
               min(vf + face_v * 0.020, vf + face_v * 0.032), max(vf + face_v * 0.020, vf + face_v * 0.032),
               z0 + 0.70, z0 + 0.72, "stainless")
    # Stainless exam sink basin & gooseneck faucet
    mg.box(uc - 0.24, uc + 0.24, 0.5 * (va + vb) - 0.18, 0.5 * (va + vb) + 0.18, z0 + 0.912, z0 + 0.928, "stainless")
    mg.box(uc - 0.19, uc + 0.19, 0.5 * (va + vb) - 0.13, 0.5 * (va + vb) + 0.13, z0 + 0.929, z0 + 0.934, "black_iron")
    mg.cyl(uc, v_wall + face_v * 0.12, z0 + 0.912, z0 + 1.18, 0.014, 10, "stainless")
    mg.beam((uc, v_wall + face_v * 0.12, z0 + 1.18), (uc, v_wall + face_v * 0.26, z0 + 1.13), 0.022, 0.022, "stainless")
    # Upper wall medical supply cabinets w/ recessed vertical doors & stainless bar pulls + glove dispenser
    uva = v_wall + (0.01 if face_v > 0 else -0.34)
    uvb = v_wall + (0.34 if face_v > 0 else -0.01)
    uvf = uvb if face_v > 0 else uva
    mg.box(u0, u1, uva, uvb, z0 + 1.52, z0 + 2.26, "warm_oak")
    n_up = 4
    du_w = (u1 - u0 - 0.08) / n_up
    for di in range(n_up):
        da = u0 + 0.04 + di * du_w + 0.012
        db = u0 + 0.04 + (di + 1) * du_w - 0.012
        mg.box(da, db, min(uvf + face_v * 0.004, uvf + face_v * 0.018),
               max(uvf + face_v * 0.004, uvf + face_v * 0.018), z0 + 1.56, z0 + 2.22, "oak_panel")
        px = db - 0.06 if (di % 2 == 0) else da + 0.06
        mg.box(px - 0.010, px + 0.010, min(uvf + face_v * 0.020, uvf + face_v * 0.032),
               max(uvf + face_v * 0.020, uvf + face_v * 0.032), z0 + 1.63, z0 + 1.78, "stainless")
    mg.box(u0 + 0.08, u0 + 0.42, min(v_wall + face_v * 0.018, v_wall + face_v * 0.056),
           max(v_wall + face_v * 0.018, v_wall + face_v * 0.056), z0 + 1.05, z0 + 1.42, "white_metal")


def add_doctor_stool(mg: MeshGroup, uc, vc, z0):
    mg.cyl(uc, vc, z0 + 0.07, z0 + 0.48, 0.022, 10, "stainless")
    for k in range(5):
        ang = 2 * math.pi * k / 5.0
        ca, sa = math.cos(ang), math.sin(ang)
        mg.beam((uc, vc, z0 + 0.09), (uc + 0.22 * ca, vc + 0.22 * sa, z0 + 0.05), 0.024, 0.020, "stainless")
        mg.cyl(uc + 0.22 * ca, vc + 0.22 * sa, z0 + EPS, z0 + 0.048, 0.018, 8, "black_iron")
    mg.cyl(uc, vc, z0 + 0.485, z0 + 0.56, 0.19, 18, "medical_blue")


def add_office_desk(mg: MeshGroup, uc, vc, z0, face_v=+1.0, screen_mat="ehr_screen"):
    mg.box(uc - 0.72, uc + 0.72, vc - 0.36, vc + 0.36, z0 + 0.71, z0 + 0.755, "warm_oak")
    mg.box(uc - 0.68, uc - 0.34, vc - 0.32, vc + 0.32, z0 + 0.014, z0 + 0.705, "warm_oak")
    mg.box(uc + 0.34, uc + 0.68, vc - 0.32, vc + 0.32, z0 + 0.014, z0 + 0.705, "warm_oak")
    df_v = vc - face_v * 0.32
    d_in = -face_v
    for pu_a, pu_b in ((uc - 0.65, uc - 0.37), (uc + 0.37, uc + 0.65)):
        puc = 0.5 * (pu_a + pu_b)
        for dz0, dz1 in ((0.06, 0.28), (0.30, 0.49), (0.51, 0.68)):
            mg.box(pu_a, pu_b, min(df_v + d_in * 0.004, df_v + d_in * 0.016),
                   max(df_v + d_in * 0.004, df_v + d_in * 0.016), z0 + dz0, z0 + dz1, "oak_panel")
            zm = z0 + 0.5 * (dz0 + dz1)
            mg.box(puc - 0.055, puc + 0.055, min(df_v + d_in * 0.018, df_v + d_in * 0.028),
                   max(df_v + d_in * 0.018, df_v + d_in * 0.028), zm - 0.008, zm + 0.008, "stainless")
    mv = vc + face_v * 0.14
    mg.box(uc - 0.26, uc + 0.26, mv - 0.018, mv + 0.018, z0 + 0.87, z0 + 1.20, "black_iron")
    mg.box(uc - 0.24, uc + 0.24, min(mv - face_v * 0.022, mv - face_v * 0.019),
           max(mv - face_v * 0.022, mv - face_v * 0.019), z0 + 0.895, z0 + 1.175, screen_mat)
    mg.box(uc - 0.035, uc + 0.035, mv - 0.025, mv + 0.025, z0 + 0.76, z0 + 0.865, "stainless")
    mg.box(uc - 0.20, uc + 0.20, vc - face_v * 0.10 - 0.065, vc - face_v * 0.10 + 0.065, z0 + 0.76, z0 + 0.78, "black_iron")
    add_ergo_chair(mg, uc, vc - face_v * 0.60, z0, face_uv=(0.0, face_v))


def add_conf_table(mg: MeshGroup, uc, vc, z0, len_u=4.40, wid_v=1.55, n_side=4):
    mg.box(uc - 0.5 * len_u + 0.04, uc + 0.5 * len_u - 0.04, vc - 0.5 * wid_v + 0.04, vc + 0.5 * wid_v - 0.04, z0 + 0.695, z0 + 0.735, "dark_oak")
    mg.box(uc - 0.5 * len_u, uc + 0.5 * len_u, vc - 0.5 * wid_v, vc + 0.5 * wid_v, z0 + 0.738, z0 + 0.785, "warm_oak")
    for gu in (-0.25 * len_u, +0.25 * len_u):
        mg.box(uc + gu - 0.14, uc + gu + 0.14, vc - 0.07, vc + 0.07, z0 + 0.786, z0 + 0.794, "black_iron")
    for pu in (uc - 0.32 * len_u, uc + 0.32 * len_u):
        mg.box(pu - 0.06, pu + 0.06, vc - 0.34 * wid_v, vc + 0.34 * wid_v, z0 + EPS, z0 + 0.055, "black_iron")
        mg.cyl(pu, vc - 0.20 * wid_v, z0 + 0.055, z0 + 0.692, 0.048, 12, "stainless")
        mg.cyl(pu, vc + 0.20 * wid_v, z0 + 0.055, z0 + 0.692, 0.048, 12, "stainless")
    for sv in (-1.0, +1.0):
        cv = vc + sv * (0.5 * wid_v + 0.40)
        for k in range(n_side):
            cu = uc - 0.5 * len_u + (k + 0.5) * (len_u / n_side)
            add_ergo_chair(mg, cu, cv, z0, face_uv=(0.0, -sv))


def add_open_shaft_stairwell(mg: MeshGroup, u0, u1, v0, v1, floor_zs, ground_entry_z=None):
    """Monolithic smooth-soffit open-shaft switchback stairwell (ZERO sawtooth gaps or slab clipping!)."""
    um = 0.5 * (u0 + u1)
    v_n_lnd = v1 - 1.25
    v_s_lnd = v0 + 1.15
    span_v = v_n_lnd - v_s_lnd

    # Optional Ground-Entry half-flight (used in NW Glass-Block Stairwell Tower: Z = 0.04 -> F1 1.40!)
    if ground_entry_z is not None:
        mg.box(u0 + EPS, u1 - EPS, v0 + EPS, v1 - EPS, 0.008, ground_entry_z, "terrazzo")
        mg.stair_flight(um + 0.06, u1 - EPS, v_s_lnd, v_n_lnd, ground_entry_z, floor_zs[0], n_steps=7, waist=0.20, mat_key="terrazzo")
        mg.beam((um + 0.09, v_s_lnd, ground_entry_z + 0.92), (um + 0.09, v_n_lnd, floor_zs[0] + 0.92), 0.048, 0.048, "dark_oak")
    else:
        mg.box(u0 + EPS, u1 - EPS, v0 + EPS, v1 - EPS, floor_zs[0] - 0.20, floor_zs[0], "terrazzo")

    for idx, zf in enumerate(floor_zs):
        if idx > 0 or ground_entry_z is not None:
            mg.box(u0 + EPS, u1 - EPS, v_n_lnd, v1 - EPS, zf - 0.20, zf, "terrazzo")
        if idx == len(floor_zs) - 1:
            # Top-floor shaft guardrail protecting open drop!
            mg.box(u0 + 0.06, u1 - 0.06, v_n_lnd - 0.03, v_n_lnd + 0.03, zf + 0.95, zf + 1.02, "dark_oak")
            for k in range(7):
                bu = u0 + 0.14 + (u1 - u0 - 0.28) * (k / 6.0)
                mg.box(bu - 0.015, bu + 0.015, v_n_lnd - 0.015, v_n_lnd + 0.015, zf + EPS, zf + 0.945, "black_iron")
        if idx < len(floor_zs) - 1:
            z_nxt = floor_zs[idx + 1]
            z_mid = 0.5 * (zf + z_nxt)
            mg.box(u0 + EPS, u1 - EPS, v0 + EPS, v_s_lnd, z_mid - 0.20, z_mid, "terrazzo")
            mg.stair_flight(u0 + EPS, um - 0.06, v_n_lnd, v_s_lnd, zf, z_mid, n_steps=8, waist=0.20, mat_key="terrazzo")
            mg.stair_flight(um + 0.06, u1 - EPS, v_s_lnd, v_n_lnd, z_mid, z_nxt, n_steps=8, waist=0.20, mat_key="terrazzo")
            mg.beam((um - 0.09, v_n_lnd, zf + 0.92), (um - 0.09, v_s_lnd, z_mid + 0.92), 0.048, 0.048, "dark_oak")
            mg.beam((um + 0.09, v_s_lnd, z_mid + 0.92), (um + 0.09, v_n_lnd, z_nxt + 0.92), 0.048, 0.048, "dark_oak")
            for k in range(5):
                f = k / 4.0
                bv1, bz1 = v_n_lnd - f * span_v, zf + f * (z_mid - zf)
                mg.box(um - 0.105, um - 0.075, bv1 - 0.014, bv1 + 0.014, bz1 + 0.01, bz1 + 0.90, "black_iron")
                bv2, bz2 = v_s_lnd + f * span_v, z_mid + f * (z_nxt - z_mid)
                mg.box(um + 0.075, um + 0.105, bv2 - 0.014, bv2 + 0.014, bz2 + 0.01, bz2 + 0.90, "black_iron")


# ---------------------------------------------------------------------------
# Interior Part 1: Structural Slabs, 2x4 Acoustic Ceilings, 2 Open-Shaft
# Stairwells (NW Glass-Block Tower + SE), Elevators, Restrooms & Corridors
# ---------------------------------------------------------------------------
def build_interior_core(mats, col, root):
    mg = MeshGroup("PUSH_Interior_Core", mats)
    u_in_w = U_NW + T_EXT
    u_in_e = U_MAIN_SE - T_EXT
    v_in_s = V_MAIN_S + T_EXT
    v_in_n = V_MAIN_N - T_EXT

    # --- 1. MAIN BLOCK 3 WALKABLE FLOOR SLABS & 2x4 ACOUSTIC CEILINGS (CUT OPEN OVER STAIRWELLS!) ---
    for fl, zf in enumerate(FLOOR_ZS):
        zb = zf - SLAB_T + 0.008
        zt = zf
        zc0 = zf + CEIL_H
        zc1 = zf + CEIL_H + 0.042

        # North half + Spine Corridor continuous slab/ceiling (Floor 1 opens cleanly into SE Lobby at u >= +17.12!)
        if fl == 0:
            # Spine Corridor runs full length u_in_w .. u_in_e at Z = 1.40 m
            mg.box(u_in_w + 0.01, u_in_e - 0.01, V_CORR_S, V_CORR_N + 0.13, zb, zt, "terrazzo")
            mg.box(u_in_w + 0.028, u_in_e - 0.028, V_CORR_S - 0.006, V_CORR_N + 0.13, zc0, zc1, "ceiling")
            # North Exam Rooms & Nurses' Triage stop cleanly at u = +17.08 (SE Main Lobby takes +17.12..+33.97 at Z=0.56!)
            mg.box(u_in_w + 0.01, +17.08, V_CORR_N + 0.14, v_in_n - 0.01, zb, zt, "terrazzo")
            mg.box(u_in_w + 0.028, +17.06, V_CORR_N + 0.142, v_in_n - 0.028, zc0, zc1, "ceiling")
        else:
            mg.box(u_in_w + 0.01, u_in_e - 0.01, V_CORR_S, v_in_n - 0.01, zb, zt, "terrazzo")
            mg.box(u_in_w + 0.028, u_in_e - 0.028, V_CORR_S - 0.006, v_in_n - 0.028, zc0, zc1, "ceiling")

        # South half divided cleanly around NW Stairwell & SE Stairwell shafts!
        for ua, ub in ((u_in_w + 0.01, ST_NW_U0 - 0.01), (ST_NW_U1 + 0.01, ST_SE_U0 - 0.01), (ST_SE_U1 + 0.01, u_in_e - 0.01)):
            mg.box(ua, ub, v_in_s + 0.01, V_CORR_S - 0.01, zb, zt, "terrazzo")
            mg.box(ua + 0.018, ub - 0.018, v_in_s + 0.055, V_CORR_S - 0.158, zc0, zc1, "ceiling")

        # Top-floor stairwell shaft ceilings (Floor 3)
        if fl == 2:
            mg.box(ST_NW_U0 + 0.01, ST_NW_U1 - 0.01, ST_NW_V0 + 0.01, ST_NW_V1 - 0.01, zc0, zc1, "ceiling")
            mg.box(ST_SE_U0 + 0.01, ST_SE_U1 - 0.01, ST_SE_V0 + 0.01, ST_SE_V1 - 0.01, zc0, zc1, "ceiling")

        # NW Glass-Block Stairwell enclosure wall on V_CORR_S + East/West partition walls
        zw_bot = zf + 0.032
        zc_w = zf + CEIL_H - 0.008
        add_punched_wall_v(mg, ST_NW_U0, ST_NW_U1, V_CORR_S - 0.14, V_CORR_S, zw_bot, zc_w,
                           [(ST_NW_U0 + 1.35, ST_NW_U0 + 2.45, zf, zf + 2.18)], "plaster")
        add_framed_door_v(mg, ST_NW_U0 + 1.90, V_CORR_S - 0.07, zf, w=1.10, plaque=True)
        mg.box(ST_NW_U0 - 0.14, ST_NW_U0, ST_NW_V0 + 0.01, V_CORR_S - 0.148, zw_bot, zc_w, "plaster")
        mg.box(ST_NW_U1, ST_NW_U1 + 0.14, ST_NW_V0 + 0.01, V_CORR_S - 0.148, zw_bot, zc_w, "plaster")

        # SE Secondary Stairwell enclosure wall on V_CORR_S + East/West partition walls
        add_punched_wall_v(mg, ST_SE_U0, ST_SE_U1, V_CORR_S - 0.14, V_CORR_S, zw_bot, zc_w,
                           [(ST_SE_U0 + 1.35, ST_SE_U0 + 2.45, zf, zf + 2.18)], "plaster")
        add_framed_door_v(mg, ST_SE_U0 + 1.90, V_CORR_S - 0.07, zf, w=1.10, plaque=True)
        mg.box(ST_SE_U0 - 0.14, ST_SE_U0, ST_SE_V0 + 0.01, V_CORR_S - 0.148, zw_bot, zc_w, "plaster")
        mg.box(ST_SE_U1, ST_SE_U1 + 0.14, ST_SE_V0 + 0.01, V_CORR_S - 0.148, zw_bot, zc_w, "plaster")

        # Twin Brushed-Stainless Patient Elevators (u = -23.0 .. -18.8, directly East of NW Stairwell!)
        el_u0, el_u1 = ST_NW_U1 + 0.16, U_TW_E + 0.45
        add_punched_wall_v(mg, el_u0, el_u1, V_CORR_S - 0.14, V_CORR_S, zw_bot, zc_w,
                           [(el_u0 + 0.40, el_u0 + 1.55, zf, zf + 2.20), (el_u1 - 1.55, el_u1 - 0.40, zf, zf + 2.20)], "plaster")
        mg.box(el_u1, el_u1 + 0.14, v_in_s + 0.04, V_CORR_S - 0.148, zw_bot, zc_w, "plaster")
        mg.box(el_u0 + 0.04, el_u1 - 0.04, v_in_s + 0.06, V_CORR_S - 0.18, zf + 0.004, zf + 0.011, "restroom_tile")
        mg.box(el_u0 + 0.50, el_u1 - 0.50, v_in_s + 1.20, V_CORR_S - 1.10, zf + CEIL_H - 0.032, zf + CEIL_H - 0.004, "light_troffer")
        for eu in (el_u0 + 0.975, el_u1 - 0.975):
            mg.box(eu - 0.56, eu + 0.56, V_CORR_S - 0.12, V_CORR_S - 0.04, zf + 0.024, zf + 2.192, "stainless")
            mg.box(eu - 0.014, eu + 0.014, V_CORR_S - 0.038, V_CORR_S - 0.025, zf + 0.026, zf + 2.18, "black_iron")
            mg.box(eu - 0.62, eu + 0.62, V_CORR_S - 0.155, V_CORR_S + 0.02, zf + 2.205, zf + 2.30, "bronze")

        # Men's & Women's Accessible Restrooms (u = +15.0 .. +21.2, South of Spine Corridor)
        rr_u0, rr_u1 = +15.10, ST_SE_U0 - 0.16
        mg.box(rr_u0 + 0.04, rr_u1 - 0.04, v_in_s + 0.06, V_CORR_S - 0.18, zf + 0.004, zf + 0.011, "restroom_tile")
        mg.box(rr_u0 - 0.14, rr_u0, v_in_s + 0.04, V_CORR_S - 0.148, zw_bot, zc_w, "plaster")
        mg.box(0.5 * (rr_u0 + rr_u1) - 0.07, 0.5 * (rr_u0 + rr_u1) + 0.07, v_in_s + 0.04, V_CORR_S - 0.148, zw_bot, zc_w, "plaster")
        add_punched_wall_v(mg, rr_u0, rr_u1, V_CORR_S - 0.14, V_CORR_S, zw_bot, zc_w,
                           [(rr_u0 + 0.85, rr_u0 + 1.85, zf, zf + 2.18), (rr_u1 - 1.85, rr_u1 - 0.85, zf, zf + 2.18)], "plaster")
        add_framed_door_v(mg, rr_u0 + 1.35, V_CORR_S - 0.07, zf, w=1.00, vision_lite=False)
        add_framed_door_v(mg, rr_u1 - 1.35, V_CORR_S - 0.07, zf, w=1.00, vision_lite=False)
        for vu_c in (rr_u0 + 1.50, rr_u1 - 1.50):
            mg.box(vu_c - 0.80, vu_c + 0.80, v_in_s + 0.12, v_in_s + 0.68, zf + 0.78, zf + 0.86, "quartz_white")
            mg.box(vu_c - 0.75, vu_c + 0.75, v_in_s + 0.06, v_in_s + 0.10, zf + 1.06, zf + 1.88, "glass_clear")
            # Restroom privacy stall partition & porcelain toilet fixture
            mg.box(vu_c - 0.025, vu_c + 0.025, V_CORR_S - 1.55, V_CORR_S - 0.22, zf + 0.25, zf + 1.95, "warm_grey_fabric")
            for tu in (vu_c - 0.65, vu_c + 0.65):
                mg.box(tu - 0.18, tu + 0.18, V_CORR_S - 0.68, V_CORR_S - 0.22, zf + 0.02, zf + 0.44, "white_metal")
                mg.box(tu - 0.20, tu + 0.20, V_CORR_S - 0.38, V_CORR_S - 0.22, zf + 0.445, zf + 0.84, "white_metal")

        # Spine Corridor Ceiling Troffers, Red EXIT Signs, & Oak Healthcare Wall Bumper Handrails!
        u_t = u_in_w + 3.0
        while u_t < u_in_e - 2.0:
            mg.box(u_t - 0.60, u_t + 0.60, 4.50, 5.00, zf + CEIL_H - 0.032, zf + CEIL_H - 0.004, "light_troffer")
            u_t += 4.6
        for ex_u in (-24.5, 0.0, +22.5):
            mg.box(ex_u - 0.03, ex_u + 0.03, 4.52, 4.98, zf + CEIL_H - 0.34, zf + CEIL_H - 0.08, "stainless")
            mg.box(ex_u - 0.036, ex_u + 0.036, 4.56, 4.94, zf + CEIL_H - 0.30, zf + CEIL_H - 0.12, "exit_sign")

    # --- 2. BUILD BOTH MONOLITHIC SMOOTH-SOFFIT OPEN-SHAFT STAIRWELLS + FULL-HEIGHT SHAFT PLASTER LINER ---
    add_open_shaft_stairwell(mg, ST_NW_U0, ST_NW_U1, ST_NW_V0, ST_NW_V1, FLOOR_ZS, ground_entry_z=0.052)
    add_open_shaft_stairwell(mg, ST_SE_U0, ST_SE_U1, ST_SE_V0, ST_SE_V1, FLOOR_ZS, ground_entry_z=None)
    # Full-height painted plaster liners on NW Stairwell side shaft walls (seals all brick corners across floor slabs!)
    mg.box(ST_NW_U0 - 0.132, ST_NW_U0 - 0.022, ST_NW_V0 + 0.01, V_CORR_S - 0.155, 0.06, FLOOR_ZS[-1] + CEIL_H - 0.01, "plaster")
    mg.box(ST_NW_U1 + 0.022, ST_NW_U1 + 0.132, ST_NW_V0 + 0.01, V_CORR_S - 0.155, 0.06, FLOOR_ZS[-1] + CEIL_H - 0.01, "plaster")

    # --- 3. UNIFIED SE 1-STORY MAIN ENTRANCE LOBBY (Z = 0.56 m), TALL CEILING (4.35 m),
    #        SE CLINIC/PHARMACY WING (Z = 1.40 m), AND GRAND STEPS + SUPPORTED ADA RAMP! ---
    z_se = Z_SE_FLOOR
    zc_se = 4.35
    # Unified Open Main Entrance Lobby floor (u = +17.12..+33.97, v = +6.30..+13.70, ZERO wall behind any entrance bay!)
    mg.box(+17.12, U_SE - T_EXT - 0.01, V_CORR_N + 0.15, V_ENT_N - T_EXT - 0.01, 0.022, z_se, "terrazzo")
    mg.box(U_NE_STEP + T_EXT + 0.01, +17.11, V_MAIN_N + 0.01, V_ENT_N - T_EXT - 0.01, 0.022, z_se, "terrazzo")
    mg.box(+17.12, U_SE - T_EXT - 0.028, V_CORR_N + 0.15, V_ENT_N - T_EXT - 0.028, zc_se, zc_se + 0.042, "ceiling")
    mg.box(U_NE_STEP + T_EXT + 0.028, +17.11, V_MAIN_N + 0.01, V_ENT_N - T_EXT - 0.028, zc_se, zc_se + 0.042, "ceiling")
    # Two sleek painted-plaster structural columns cleanly tucked behind solid flanking piers (+17.28 & +28.45) + NE corner plaster trims!
    for cu in (+17.28, +28.45):
        mg.box(cu - 0.22, cu + 0.22, V_MAIN_N - 0.42, V_MAIN_N + 0.02, z_se + 0.024, zc_se - 0.008, "plaster")
    mg.box(U_NE_STEP + T_EXT - 0.02, U_NE_STEP + T_EXT + 0.08, V_MAIN_N + 0.02, V_ENT_N - T_EXT + 0.02, z_se + 0.024, zc_se - 0.008, "plaster")
    mg.box(U_SE - T_EXT - 0.08, U_SE - T_EXT + 0.02, V_ENT_N - T_EXT - 0.08, V_ENT_N - T_EXT + 0.02, z_se + 0.024, zc_se - 0.008, "plaster")
    # SE End Wing / Pharmacy Hall (U_MAIN_SE .. U_SE, V_MAIN_S .. V_CORR_N + 0.13) at Z = 1.40 m seamlessly extending Floor 1!
    mg.box(U_MAIN_SE - T_EXT + 0.01, U_SE - T_EXT - 0.01, V_MAIN_S + 0.01, V_CORR_N + 0.13, Z_PLINTH - SLAB_T + 0.008, Z_PLINTH, "terrazzo")
    mg.box(U_MAIN_SE - T_EXT + 0.028, U_SE - T_EXT - 0.028, V_MAIN_S + 0.028, V_CORR_N + 0.13, zc_se, zc_se + 0.042, "ceiling")
    # SW Radiology / Labcorp / Pharmacy Wing (U_SW_WING .. U_SE, V_SW_WING .. V_MAIN_S) at Z = 1.40 m!
    mg.box(U_SW_WING + T_EXT + 0.01, U_SE - T_EXT - 0.01, V_SW_WING + T_EXT + 0.01, V_MAIN_S - 0.01, Z_PLINTH - SLAB_T + 0.008, Z_PLINTH, "terrazzo")
    mg.box(U_SW_WING + T_EXT + 0.028, U_SE - T_EXT - 0.028, V_SW_WING + T_EXT + 0.028, V_MAIN_S - 0.028, zc_se, zc_se + 0.042, "ceiling")
    # Clean plaster jackets wrapping Main Block SW interior brick piers inside Pharmacy & Radiology Control Room (ZERO raw interior brick!)
    mg.box(U_MAIN_SE - 0.46, U_MAIN_SE + 0.04, V_MAIN_S - 0.04, V_MAIN_S + T_EXT + 0.04, Z_PLINTH + 0.032, zc_se - 0.008, "plaster")
    mg.box(U_SW_WING + T_EXT + 0.015, U_SW_WING + 1.24, V_MAIN_S - 0.04, V_MAIN_S + T_EXT + 0.04, Z_PLINTH + 0.032, zc_se - 0.008, "plaster")
    # Interior Monolithic Grand Terrazzo Steps bridging SE Lobby (Z = 0.56) up to Floor 1 Spine Corridor (Z = 1.40)!
    for k in range(5):
        sz1 = z_se + (k + 1) * ((Z_PLINTH - z_se) / 5.0)
        va = V_CORR_N + 0.16 + (4 - k) * 0.34
        vb = va + 0.34
        mg.box(+18.45, +22.75, va, vb, z_se + 0.004, sz1, "terrazzo")
        mg.box(+18.48, +22.72, vb - 0.045, vb - 0.005, sz1 + 0.002, sz1 + 0.008, "black_iron")
    for hu in (+18.55, +22.65):
        mg.beam((hu, V_CORR_N + 1.80, z_se + 0.92), (hu, V_CORR_N + 0.18, Z_PLINTH + 0.92), 0.04, 0.04, "stainless")
        mg.cyl(hu, V_CORR_N + 1.80, z_se + 0.006, z_se + 0.92, 0.020, 10, "stainless")
        mg.cyl(hu, V_CORR_N + 0.99, 0.5 * (z_se + Z_PLINTH) + 0.01, 0.5 * (z_se + Z_PLINTH) + 0.92, 0.020, 10, "stainless")
        mg.cyl(hu, V_CORR_N + 0.18, Z_PLINTH + 0.006, Z_PLINTH + 0.92, 0.020, 10, "stainless")
    # Interior Monolithic ADA Accessibility Ramp (+23.10..+26.40) w/ solid ramp base + supported stainless handrails!
    mg.poly_uvz([(+23.15, V_CORR_N + 2.15, z_se + 0.004), (+26.35, V_CORR_N + 2.15, z_se + 0.004),
                 (+26.35, V_CORR_N + 0.16, Z_PLINTH), (+23.15, V_CORR_N + 0.16, Z_PLINTH)], "terrazzo")
    # Solid plastered retaining knee-walls flanking the ADA ramp & separating elevated Pharmacy hall (+26.45..+33.92)
    mg.box(+23.02, +23.14, V_CORR_N + 0.16, V_CORR_N + 2.15, z_se + 0.024, Z_PLINTH + 0.06, "plaster")
    mg.box(+26.36, +26.48, V_CORR_N + 0.16, V_CORR_N + 2.15, z_se + 0.024, Z_PLINTH + 0.06, "plaster")
    mg.box(+26.50, U_SE - T_EXT - 0.04, V_CORR_N + 0.16, V_CORR_N + 0.29, z_se + 0.024, Z_PLINTH + 0.06, "plaster")
    # Sleek glass-and-stainless balustrade overlooking Main Lobby along elevated Pharmacy/End-Wing edge!
    mg.box(+26.55, U_SE - T_EXT - 0.08, V_CORR_N + 0.21, V_CORR_N + 0.23, Z_PLINTH + 0.07, Z_PLINTH + 0.94, "glass_clear")
    mg.box(+26.52, U_SE - T_EXT - 0.06, V_CORR_N + 0.18, V_CORR_N + 0.26, Z_PLINTH + 0.95, Z_PLINTH + 1.00, "stainless")
    for pu in (+26.60, +28.40, +30.20, +32.00, +33.80):
        mg.cyl(pu, V_CORR_N + 0.22, Z_PLINTH + 0.07, Z_PLINTH + 0.95, 0.018, 10, "stainless")
    for hu in (+23.22, +26.28):
        mg.beam((hu, V_CORR_N + 2.10, z_se + 0.92), (hu, V_CORR_N + 0.18, Z_PLINTH + 0.92), 0.04, 0.04, "stainless")
        mg.cyl(hu, V_CORR_N + 2.10, z_se + 0.006, z_se + 0.92, 0.020, 10, "stainless")
        mg.cyl(hu, V_CORR_N + 1.14, 0.5 * (z_se + Z_PLINTH) + 0.01, 0.5 * (z_se + Z_PLINTH) + 0.92, 0.020, 10, "stainless")
        mg.cyl(hu, V_CORR_N + 0.18, Z_PLINTH + 0.006, Z_PLINTH + 0.92, 0.020, 10, "stainless")

    return mg.finalize(col, root)


# ---------------------------------------------------------------------------
# Interior Part 2: Floor-Specific PUSH Clinical, Lobby, Radiology, Labcorp,
# Pharmacy, CAPS Suite 224, & Administration Spaces (Zero Window Clipping!)
# ---------------------------------------------------------------------------
def build_interior_rooms(mats, col, root):
    mg = MeshGroup("PUSH_Interior_Rooms", mats)
    u_in_w = U_NW + T_EXT
    u_in_e = U_MAIN_SE - T_EXT
    v_in_s = V_MAIN_S + T_EXT
    v_in_n = V_MAIN_N - T_EXT

    # Room bay dividers along Main Block (aligned strictly on brick piers BETWEEN exterior windows -> ZERO clipping!)
    bay_us_n = [u_in_w, -25.0, -15.6, -6.2, +3.2, +12.6, +18.2, u_in_e]
    bay_us_s = [u_in_w, ST_NW_U0 - 0.14, U_TW_E + 0.59, -10.8, -2.2, +6.4, +14.96]

    for fl, zf in enumerate(FLOOR_ZS):
        zw_bot = zf + 0.032
        zc_w = zf + CEIL_H - 0.008

        # 1) North Spine Corridor Wall (V_CORR_N .. V_CORR_N + 0.14)
        n_doors = []
        for bi in range(len(bay_us_n) - 1):
            ua, ub = bay_us_n[bi], bay_us_n[bi + 1]
            uc = 0.5 * (ua + ub)
            if fl == 0 and bi == 6:
                # Wide open lobby transition into Floor 1 Spine Corridor (u = +17.2..+26.6)!
                n_doors.append((+17.20, +26.50, zf, zf + 2.85))
            elif fl == 1 and bi == 4:
                # Wide welcoming glazed CAPS Suite 224 Reception portal!
                n_doors.append((+5.2, +10.4, zf, zf + 2.55))
            elif fl == 1 and bi == 5:
                continue  # CAPS Lounge spans Bays 4 & 5 openly!
            else:
                n_doors.append((uc - 0.50, uc + 0.50, zf, zf + 2.18))
        add_punched_wall_v(mg, u_in_w + EPS, +17.12 if fl == 0 else u_in_e - EPS, V_CORR_N, V_CORR_N + 0.14, zw_bot, zc_w, n_doors, "plaster")
        add_baseboard_v(mg, u_in_w + 0.02, +17.10 if fl == 0 else u_in_e - 0.02, V_CORR_N, -1.0, zf, n_doors)
        add_baseboard_v(mg, u_in_w + 0.02, +17.10 if fl == 0 else u_in_e - 0.02, V_CORR_N + 0.14, +1.0, zf, n_doors)
        # Doorway-aware warm oak healthcare wall bumper handrails along North Corridor Wall!
        add_corridor_rail_v(mg, u_in_w + 0.20, +16.95 if fl == 0 else u_in_e - 0.20, V_CORR_N, -1.0, zf, n_doors)
        for d0, d1, _, _ in n_doors:
            if (d1 - d0) < 1.50:
                add_framed_door_v(mg, 0.5 * (d0 + d1), V_CORR_N + 0.07, zf, w=(d1 - d0), plaque=True)

        # 2) South Spine Corridor Wall (split cleanly around NW Stair, Elevators, Restrooms, SE Stair!)
        s_segs = [(u_in_w + EPS, ST_NW_U0 - 0.145), (U_TW_E + 0.595, +14.955), (ST_SE_U1 + 0.145, u_in_e - EPS)]
        for sa, sb in s_segs:
            s_ds = []
            for bi in range(len(bay_us_s) - 1):
                ua, ub = bay_us_s[bi], bay_us_s[bi + 1]
                uc = 0.5 * (ua + ub)
                if ua >= sa - 0.2 and ub <= sb + 0.2 and (ub - ua) > 2.5:
                    s_ds.append((uc - 0.50, uc + 0.50, zf, zf + 2.18))
            add_punched_wall_v(mg, sa, sb, V_CORR_S - 0.14, V_CORR_S, zw_bot, zc_w, s_ds, "plaster")
            add_baseboard_v(mg, sa + 0.02, sb - 0.02, V_CORR_S, +1.0, zf, s_ds)
            add_baseboard_v(mg, sa + 0.02, sb - 0.02, V_CORR_S - 0.14, -1.0, zf, s_ds)
            add_corridor_rail_v(mg, sa + 0.15, sb - 0.15, V_CORR_S, +1.0, zf, s_ds)
            for d0, d1, _, _ in s_ds:
                add_framed_door_v(mg, 0.5 * (d0 + d1), V_CORR_S - 0.07, zf, w=(d1 - d0), plaque=True)

        # 3) Transverse Bay Partitions on North & South Sides + Baseboards
        for pu in bay_us_n[1:-1]:
            if fl == 1 and pu == +12.6:
                continue  # Keep CAPS Suite 224 Reception & Waiting Lounge ONE wide open space (+3.2..+18.2)!
            pu_eff = +17.10 if (fl == 0 and pu == +18.2) else pu
            z_pbot = Z_SE_FLOOR + 0.032 if (fl == 0 and pu == +18.2) else zw_bot
            mg.box(pu_eff - 0.07, pu_eff + 0.07, V_CORR_N + 0.148, v_in_n - 0.01, z_pbot, zc_w, "plaster")
            add_baseboard_u(mg, V_CORR_N + 0.18, v_in_n - 0.04, pu_eff - 0.07, -1.0, zf)
            add_baseboard_u(mg, V_CORR_N + 0.18, v_in_n - 0.04, pu_eff + 0.07, +1.0, Z_SE_FLOOR if (fl == 0 and pu == +18.2) else zf)
        for pu in (-10.8, -2.2, +6.4):
            mg.box(pu - 0.07, pu + 0.07, v_in_s + 0.01, V_CORR_S - 0.148, zw_bot, zc_w, "plaster")
            add_baseboard_u(mg, v_in_s + 0.04, V_CORR_S - 0.18, pu - 0.07, -1.0, zf)
            add_baseboard_u(mg, v_in_s + 0.04, V_CORR_S - 0.18, pu + 0.07, +1.0, zf)

        # 4) FLOOR-SPECIFIC CLINICAL, CAPS, & ADMIN FURNISHINGS
        if fl == 0:
            # --- FLOOR 1: PRIMARY CARE & URGENT CARE EXAM ROOMS + NURSES' TRIAGE STATION ---
            # North Bays 0..4: Complete Clinical Exam Rooms!
            for bi in range(5):
                ua, ub = bay_us_n[bi] + 0.10, bay_us_n[bi + 1] - 0.10
                uc = 0.5 * (ua + ub)
                mg.box(ua, ub, V_CORR_N + 0.18, v_in_n - 0.05, zf + 0.009, zf + 0.016, "clinic_tile")
                add_exam_table(mg, uc - 1.10, +9.10, zf + 0.014, along_v=True)
                add_doctor_stool(mg, uc + 0.10, +8.70, zf + 0.014)
                add_lounge_armchair(mg, uc + 1.40, +10.20, zf + 0.014, face_uv=(0.0, -1.0), fab_mat="warm_grey_fabric")
                add_medical_sink_cabinet_v(mg, ua + 0.35, uc - 0.72, V_CORR_N + 0.16, zf + 0.014, face_v=+1.0)
                add_office_desk(mg, uc + 1.75, +7.60, zf + 0.014, face_v=+1.0, screen_mat="ehr_screen")
                # Framed Purdue clinical health & anatomy chart (packed graphic!) + matte red biohazard sharps container
                mg.box(ua + 0.012, ua + 0.036, +8.15, +9.65, zf + 1.25, zf + 2.05, "accent_navy")
                mg.uv_quad(
                    [(ua + 0.040, +8.23, zf + 1.32), (ua + 0.040, +9.57, zf + 1.32),
                     (ua + 0.040, +9.57, zf + 1.98), (ua + 0.040, +8.23, zf + 1.98)],
                    [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)],
                    "chart_exam",
                )
                mg.box(ua + 0.015, ua + 0.14, +7.35, +7.65, zf + 1.12, zf + 1.48, "safety_red")
                mg.box(uc - 0.65, uc + 0.65, +8.55, +9.15, zf + CEIL_H - 0.032, zf + CEIL_H - 0.004, "light_troffer")
            # Nurses' Triage Station in North Bay 5 (+12.6..+17.0, right beside Lobby arrival!)
            mg.box(+12.75, +17.00, V_CORR_N + 0.18, v_in_n - 0.05, zf + 0.009, zf + 0.016, "clinic_tile")
            mg.box(+13.20, +16.40, +7.10, +7.75, zf + 0.018, zf + 1.06, "warm_oak")
            mg.box(+13.16, +16.44, +7.06, +7.82, zf + 1.065, zf + 1.12, "quartz_white")
            for nu in (+14.00, +15.65):
                add_office_desk(mg, nu, +8.45, zf + 0.014, face_v=-1.0, screen_mat="ehr_screen")
            mg.box(+14.20, +15.50, +8.60, +9.20, zf + CEIL_H - 0.032, zf + CEIL_H - 0.004, "light_troffer")

            # South Bays (Exam Rooms along University St SW windows + SE Corner Triage Office!)
            for ua, ub in ((u_in_w + 0.10, ST_NW_U0 - 0.24), (U_TW_E + 0.70, -10.90), (-10.70, -2.30), (-2.10, +6.30), (+6.50, +14.85)):
                uc = 0.5 * (ua + ub)
                mg.box(ua, ub, v_in_s + 0.05, V_CORR_S - 0.18, zf + 0.009, zf + 0.016, "clinic_tile")
                add_exam_table(mg, uc - 0.90, +0.45, zf + 0.014, along_v=True)
                add_doctor_stool(mg, uc + 0.25, +0.60, zf + 0.014)
                add_medical_sink_cabinet_v(mg, ua + 0.30, uc - 0.72, V_CORR_S - 0.16, zf + 0.014, face_v=-1.0)
                if (ub - ua) > 7.5:
                    add_office_desk(mg, uc + 1.85, +1.50, zf + 0.014, face_v=-1.0, screen_mat="ehr_screen")
                mg.box(uc - 0.60, uc + 0.60, +0.20, +0.80, zf + CEIL_H - 0.032, zf + CEIL_H - 0.004, "light_troffer")
            # SE Corner Staff / Records Office (East of SE Stairwell!)
            mg.box(ST_SE_U1 + 0.20, u_in_e - 0.10, v_in_s + 0.05, V_CORR_S - 0.18, zf + 0.009, zf + 0.016, "clinic_tile")
            add_office_desk(mg, +26.85, +0.80, zf + 0.014, face_v=-1.0, screen_mat="ehr_screen")
            mg.box(+26.25, +27.45, +0.20, +0.80, zf + CEIL_H - 0.032, zf + CEIL_H - 0.004, "light_troffer")

        elif fl == 1:
            # --- FLOOR 2: CAPS (COUNSELING & PSYCHOLOGICAL SERVICES, SUITE 224) + STUDENT INSURANCE ---
            # CAPS Suite 224 Calming Reception & Waiting Lounge (North Bays 4 & 5: +3.2..+18.2!)
            mg.box(+3.30, +18.10, V_CORR_N + 0.18, v_in_n - 0.05, zf + 0.010, zf + 0.017, "carpet_caps")
            # Warm sage accent wall + vertical oak slat backdrop behind CAPS Reception Desk!
            mg.box(+3.32, +3.38, +6.80, +11.10, zw_bot + 0.008, zc_w - 0.008, "accent_sage")
            for sv in range(12):
                mg.box(+3.39, +3.45, +7.20 + sv * 0.28, +7.32 + sv * 0.28, zf + 0.14, zf + 2.86, "warm_oak")
            # CAPS Check-In Desk
            mg.box(+5.40, +8.80, +9.40, +10.10, zf + 0.018, zf + 1.04, "warm_oak")
            mg.box(+5.36, +8.84, +9.36, +10.16, zf + 1.045, zf + 1.10, "quartz_white")
            add_office_desk(mg, +7.10, +10.65, zf + 0.014, face_v=-1.0, screen_mat="ehr_screen")
            # Calming Waiting Lounge Pods (teal & warm-grey armchairs around 4-legged oak coffee tables!)
            for lu in (+10.50, +12.00, +14.20, +15.70):
                add_lounge_armchair(mg, lu, +10.35, zf + 0.014, face_uv=(0.0, -1.0), fab_mat="teal_fabric")
                add_lounge_armchair(mg, lu, +7.55, zf + 0.014, face_uv=(0.0, +1.0), fab_mat="warm_grey_fabric")
            add_coffee_table(mg, +10.55, +12.05, +8.62, +9.28, zf + 0.014)
            add_coffee_table(mg, +14.25, +15.75, +8.62, +9.28, zf + 0.014)
            # 3 Framed Calming Botanical Art Prints along CAPS Suite 224 left wall + sculpted ceramic potted plants!
            for au, amk in ((+11.30, "art_caps_1"), (+13.60, "art_caps_2"), (+15.90, "art_caps_3")):
                mg.box(au - 0.52, au + 0.52, V_CORR_N + 0.155, V_CORR_N + 0.185, zf + 1.24, zf + 2.16, "warm_oak")
                mg.uv_quad(
                    [(au + 0.46, V_CORR_N + 0.190, zf + 1.30), (au - 0.46, V_CORR_N + 0.190, zf + 1.30),
                     (au - 0.46, V_CORR_N + 0.190, zf + 2.10), (au + 0.46, V_CORR_N + 0.190, zf + 2.10)],
                    [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)],
                    amk,
                )
            add_potted_plant(mg, +4.40, +10.65, zf + 0.014, h_scale=1.05)
            add_potted_plant(mg, +17.45, +10.55, zf + 0.014, h_scale=1.00)
            for tu in (+6.5, +11.2, +15.2):
                mg.box(tu - 0.65, tu + 0.65, +8.60, +9.20, zf + CEIL_H - 0.032, zf + CEIL_H - 0.004, "light_troffer")

            # North Bays 0..3 & 6: Private CAPS Counseling Offices (paired therapy armchairs + side tables + bookshelves!)
            for bi in (0, 1, 2, 3, 6):
                ua, ub = bay_us_n[bi] + 0.10, bay_us_n[bi + 1] - 0.10
                uc = 0.5 * (ua + ub)
                mg.box(ua, ub, V_CORR_N + 0.18, v_in_n - 0.05, zf + 0.010, zf + 0.017, "carpet_caps")
                add_lounge_armchair(mg, uc - 1.25, +9.60, zf + 0.014, face_uv=(+1.0, -0.3), fab_mat="teal_fabric")
                add_lounge_armchair(mg, uc + 0.65, +9.00, zf + 0.014, face_uv=(-1.0, +0.3), fab_mat="warm_grey_fabric")
                mg.box(uc - 0.45, uc - 0.05, +8.95, +9.35, zf + 0.018, zf + 0.54, "warm_oak")
                add_office_desk(mg, uc + 1.85, +7.50, zf + 0.014, face_v=+1.0, screen_mat="ehr_screen")
                mg.box(uc - 0.65, uc + 0.65, +8.55, +9.15, zf + CEIL_H - 0.032, zf + CEIL_H - 0.004, "light_troffer")

            # South Bays: Group Therapy Conference Room + Student Insurance & Counseling Offices!
            for idx_s, (ua, ub) in enumerate(((u_in_w + 0.10, ST_NW_U0 - 0.24), (U_TW_E + 0.70, -10.90), (-10.70, -2.30), (-2.10, +6.30), (+6.50, +14.85), (ST_SE_U1 + 0.20, u_in_e - 0.10))):
                uc = 0.5 * (ua + ub)
                mg.box(ua, ub, v_in_s + 0.05, V_CORR_S - 0.18, zf + 0.010, zf + 0.017, "carpet_caps")
                if idx_s == 2:
                    add_conf_table(mg, uc, +0.45, zf + 0.014, len_u=4.80, wid_v=1.50, n_side=4)
                    add_framed_whiteboard_u(mg, ua, +1.0, -0.90, +1.80, zf + 1.05, zf + 2.25)
                elif idx_s == 5:
                    add_office_desk(mg, uc, +0.85, zf + 0.014, face_v=-1.0)
                    add_lounge_armchair(mg, uc, -0.80, zf + 0.014, face_uv=(0.0, +1.0), fab_mat="teal_fabric")
                else:
                    add_office_desk(mg, uc - 1.10, +0.85, zf + 0.014, face_v=-1.0)
                    add_lounge_armchair(mg, uc + 1.25, +0.20, zf + 0.014, face_uv=(-1.0, 0.0), fab_mat="teal_fabric")
                mg.box(uc - 0.60, uc + 0.60, +0.20, +0.80, zf + CEIL_H - 0.032, zf + CEIL_H - 0.004, "light_troffer")

        else:
            # --- FLOOR 3: SPECIALTY MEDICINE + HEALTH CENTER BOARDROOM & ADMINISTRATION ---
            for bi in range(len(bay_us_n) - 1):
                ua, ub = bay_us_n[bi] + 0.10, bay_us_n[bi + 1] - 0.10
                uc = 0.5 * (ua + ub)
                if bi in (0, 1, 2):
                    # Specialty Medicine Exam Rooms
                    mg.box(ua, ub, V_CORR_N + 0.18, v_in_n - 0.05, zf + 0.009, zf + 0.016, "clinic_tile")
                    add_exam_table(mg, uc - 1.05, +9.10, zf + 0.014, along_v=True)
                    add_doctor_stool(mg, uc + 0.15, +8.70, zf + 0.014)
                    add_medical_sink_cabinet_v(mg, ua + 0.35, uc - 0.72, V_CORR_N + 0.16, zf + 0.014, face_v=+1.0)
                    add_office_desk(mg, uc + 1.75, +7.60, zf + 0.014, face_v=+1.0, screen_mat="ehr_screen")
                elif bi == 3:
                    # Health Center Executive Boardroom / Medical Staff Conference Room!
                    mg.box(ua, ub, V_CORR_N + 0.18, v_in_n - 0.05, zf + 0.014, zf + 0.020, "carpet_admin")
                    add_conf_table(mg, uc, +8.85, zf + 0.014, len_u=5.60, wid_v=1.65, n_side=5)
                    add_framed_whiteboard_u(mg, ua, +1.0, +7.10, +10.60, zf + 1.02, zf + 2.28)
                else:
                    # Medical Director & Administrative Offices
                    mg.box(ua, ub, V_CORR_N + 0.18, v_in_n - 0.05, zf + 0.014, zf + 0.020, "carpet_admin")
                    add_office_desk(mg, uc - 1.20, +8.80, zf + 0.014, face_v=-1.0)
                    if (ub - ua) > 6.0:
                        add_office_desk(mg, uc + 1.60, +8.80, zf + 0.014, face_v=-1.0)
                mg.box(uc - 0.65, uc + 0.65, +8.55, +9.15, zf + CEIL_H - 0.032, zf + CEIL_H - 0.004, "light_troffer")

            for ua, ub in ((u_in_w + 0.10, ST_NW_U0 - 0.24), (U_TW_E + 0.70, -10.90), (-10.70, -2.30), (-2.10, +6.30), (+6.50, +14.85), (ST_SE_U1 + 0.20, u_in_e - 0.10)):
                uc = 0.5 * (ua + ub)
                mg.box(ua, ub, v_in_s + 0.05, V_CORR_S - 0.18, zf + 0.014, zf + 0.020, "carpet_admin")
                if (ub - ua) > 7.5:
                    add_office_desk(mg, uc - 1.15, +0.65, zf + 0.014, face_v=-1.0)
                    add_office_desk(mg, uc + 1.60, +0.65, zf + 0.014, face_v=-1.0)
                else:
                    add_office_desk(mg, uc, +0.65, zf + 0.014, face_v=-1.0)
                mg.box(uc - 0.60, uc + 0.60, +0.20, +0.80, zf + CEIL_H - 0.032, zf + CEIL_H - 0.004, "light_troffer")

    # =========================================================================
    # SE 1-STORY MAIN ENTRANCE LOBBY, RADIOLOGY / X-RAY, LABCORP, & PHARMACY!
    # =========================================================================
    z_l = Z_SE_FLOOR
    zc_se = 4.35
    # 1) UNIFIED SUNLIT MAIN ENTRANCE LOBBY & WELCOME DESK (u = +17.12..+33.9, v = +6.3..+13.7, Z = 0.56 m!)
    # Purdue Navy & Gold Reception backdrop wall (plaque centered cleanly behind Welcome Desk clear of Lobby column!)
    mg.box(+33.78, +33.90, +6.40, +13.715, z_l + 0.036, zc_se - 0.018, "accent_navy")
    mg.box(+33.72, +33.775, +7.20, +10.80, z_l + 2.02, z_l + 2.94, "purdue_gold")
    mg.uv_quad(
        [(+33.715, +10.76, z_l + 2.06), (+33.715, +7.24, z_l + 2.06),
         (+33.715, +7.24, z_l + 2.90), (+33.715, +10.76, z_l + 2.90)],
        [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)],
        "sign_lobby",
    )
    for sv in range(8):
        mg.box(+33.72, +33.77, +11.20 + sv * 0.24, +11.30 + sv * 0.24, z_l + 0.15, zc_se - 0.18, "warm_oak")
    # Curved-feel L-shaped Oak & White-Quartz Main Welcome & Check-In Desk (100% flush on Z = 0.56 m!)
    mg.box(+28.50, +32.20, +8.55, +9.30, z_l + 0.018, z_l + 1.06, "warm_oak")
    mg.box(+28.46, +32.24, +8.50, +9.36, z_l + 1.065, z_l + 1.12, "quartz_white")
    mg.box(+28.50, +29.25, +9.31, +12.10, z_l + 0.018, z_l + 1.06, "warm_oak")
    mg.box(+28.46, +29.30, +9.31, +12.14, z_l + 1.065, z_l + 1.12, "quartz_white")
    for du in (+29.95, +31.55):
        add_office_desk(mg, du, +10.65, z_l + 0.014, face_v=+1.0, screen_mat="ehr_screen")
    add_potted_plant(mg, +32.95, +12.95, z_l + 0.014, h_scale=1.15)
    add_potted_plant(mg, +32.95, +7.25, z_l + 0.014, h_scale=1.10)
    # Sunlit Waiting Lounge Seating Clusters (sculpted teal & warm-grey healthcare armchairs + 4-legged oak coffee tables!)
    for lu, fm in ((+19.3, "teal_fabric"), (+20.8, "warm_grey_fabric"), (+22.3, "teal_fabric"), (+24.6, "warm_grey_fabric"), (+26.1, "teal_fabric")):
        add_lounge_armchair(mg, lu, +11.95, z_l + 0.014, face_uv=(0.0, -1.0), fab_mat=fm)
        add_lounge_armchair(mg, lu, +9.35, z_l + 0.014, face_uv=(0.0, +1.0), fab_mat="warm_grey_fabric" if fm == "teal_fabric" else "teal_fabric")
    add_coffee_table(mg, +19.50, +22.10, +10.30, +10.95, z_l + 0.014)
    add_coffee_table(mg, +24.70, +26.10, +10.30, +10.95, z_l + 0.014)
    # Main Lobby ceiling troffers
    for tu in (+20.2, +25.0, +30.4):
        for tv in (+12.4, +9.2):
            mg.box(tu - 0.65, tu + 0.65, tv - 0.30, tv + 0.30, zc_se - 0.032, zc_se - 0.004, "light_troffer")

    # 2) RADIOLOGY / DIAGNOSTIC X-RAY SUITE (u = +20.7..+28.2, v = -15.2..-5.8, Z = 1.40 m!)
    z_c = Z_PLINTH
    zw_c = z_c + 0.032
    zc_cw = zc_se - 0.008
    # Partition separating Radiology (West) from Clinical Labcorp & Pharmacy (East) at u = +28.20
    add_punched_wall_u(mg, V_SW_WING + T_EXT + 0.02, V_MAIN_S - 0.02, +28.13, +28.27, zw_c, zc_cw,
                       [(-4.60, -3.40, z_c, z_c + 2.20)], "plaster")
    add_framed_door_u(mg, +28.20, -4.00, z_c, w=1.20)
    # Partition separating X-Ray Exam Room (-15.2..-8.4) from Technologist Control Room (-8.4..-2.3) w/ TRANSPARENT LEAD-GLASS WINDOW!
    add_punched_wall_v(mg, U_SW_WING + T_EXT + 0.02, +28.12, -8.48, -8.34, zw_c, zc_cw,
                       [(+22.4, +25.2, z_c + 1.05, z_c + 2.15), (+26.4, +27.5, z_c, z_c + 2.18)], "plaster")
    # 4-bar hollow dark-bronze window frame around clear lead glass (transparent view into X-Ray Control Room!)
    mg.box(+22.41, +25.19, -8.47, -8.35, z_c + 1.054, z_c + 1.11, "bronze")
    mg.box(+22.41, +25.19, -8.47, -8.35, z_c + 2.09, z_c + 2.146, "bronze")
    mg.box(+22.41, +22.47, -8.47, -8.35, z_c + 1.114, z_c + 2.086, "bronze")
    mg.box(+25.13, +25.19, -8.47, -8.35, z_c + 1.114, z_c + 2.086, "bronze")
    mg.box(+22.48, +25.12, -8.415, -8.405, z_c + 1.115, z_c + 2.085, "glass_clear")
    add_framed_door_v(mg, +26.95, -8.41, z_c, w=1.10, plaque=True)
    mg.box(U_SW_WING + T_EXT + 0.06, +28.08, V_SW_WING + T_EXT + 0.06, V_MAIN_S - 0.06, z_c + 0.014, z_c + 0.020, "lab_tile")
    # Radiographic Exam Table + Overhead Ceiling-Rail Digital X-Ray Tube + Vertical Chest Bucky Stand!
    mg.box(+23.20, +25.40, -12.20, -11.30, z_c + EPS, z_c + 0.72, "white_metal")
    mg.box(+23.05, +25.55, -12.30, -11.20, z_c + 0.725, z_c + 0.80, "black_iron")
    # Twin ceiling gantry rails + telescoping column + angled X-ray tube collimator!
    for rv in (-12.50, -11.00):
        mg.box(+21.60, +27.00, rv - 0.05, rv + 0.05, zc_se - 0.14, zc_se - 0.04, "aluminum")
    mg.box(+24.15, +24.45, -12.52, -10.98, zc_se - 0.22, zc_se - 0.145, "aluminum")
    mg.cyl(+24.30, -11.75, z_c + 1.95, zc_se - 0.225, 0.075, 14, "stainless")
    mg.box(+23.95, +24.65, -12.00, -11.50, z_c + 1.72, z_c + 1.96, "white_metal")
    mg.box(+24.15, +24.45, -11.88, -11.62, z_c + 1.56, z_c + 1.715, "black_iron")
    # Vertical Chest Bucky Stand on SW Wall (+24.30, -14.85) + Yellow Radiation Caution Sign
    mg.box(+23.95, +24.65, -15.05, -14.82, z_c + 0.02, z_c + 2.25, "aluminum")
    mg.box(+23.90, +24.70, -14.81, -14.70, z_c + 1.05, z_c + 1.75, "white_metal")
    mg.box(+21.20, +21.75, -8.52, -8.49, z_c + 1.40, z_c + 1.80, "safety_yellow")
    # Technologist X-Ray Control Desk w/ Glowing Chest Radiograph Display (`xray_screen`)!
    add_office_desk(mg, +23.80, -7.25, z_c + 0.014, face_v=-1.0, screen_mat="xray_screen")
    for tu, tv in ((+22.2, -13.4), (+26.4, -13.4), (+24.3, -5.5)):
        mg.box(tu - 0.65, tu + 0.65, tv - 0.30, tv + 0.30, zc_se - 0.032, zc_se - 0.004, "light_troffer")

    # 3) CLINICAL LABORATORY (LABCORP) & ON-SITE PHARMACY (u = +28.3..+33.9, v = -15.2..+5.8, Z = 1.40 m!)
    mg.box(+28.32, U_SE - T_EXT - 0.06, V_SW_WING + T_EXT + 0.06, +5.80, z_c + 0.014, z_c + 0.020, "lab_tile")
    # Clinical Labcorp Diagnostics Bench strictly centered on solid pier (-11.15..-7.35, 100% clear of BOTH exterior windows!)
    mg.box(+32.80, +33.75, -11.15, -7.35, z_c + 0.028, z_c + 0.88, "white_metal")
    mg.box(+32.76, +33.78, -11.19, -7.31, z_c + 0.885, z_c + 0.94, "black_iron")
    # Benchtop Hematology Analyzer & Centrifuges (clear of windows!)
    mg.box(+32.92, +33.62, -10.85, -9.65, z_c + 0.945, z_c + 1.56, "white_metal")
    mg.box(+32.88, +32.918, -10.60, -9.90, z_c + 1.15, z_c + 1.48, "ehr_screen")
    for cv in (-8.75, -7.85):
        mg.cyl(+33.25, cv, z_c + 0.945, z_c + 1.24, 0.22, 16, "white_metal")
        mg.cyl(+33.25, cv, z_c + 1.245, z_c + 1.30, 0.21, 16, "medical_blue")
    # 2 Phlebotomy Blood-Draw Armchairs w/ stainless specimen cart
    for pv in (-12.50, -9.80):
        add_lounge_armchair(mg, +29.80, pv, z_c + 0.014, face_uv=(+1.0, 0.0), fab_mat="medical_blue")
    # On-Site Pharmacy Dispensing Counter, Glass Partition, & Stocked Open 5-Tier Medicine Shelving (v = -2.8..+3.6)!
    mg.box(+29.80, +30.55, -2.80, +3.60, z_c + 0.024, z_c + 1.06, "warm_oak")
    mg.box(+29.75, +30.60, -2.84, +3.64, z_c + 1.065, z_c + 1.12, "quartz_white")
    # Overhead Purdue Navy & Gold Pharmacy Bulkhead Sign w/ crisp packed "PURDUE PHARMACY +" graphic!
    mg.box(+29.85, +30.48, -2.80, +3.60, z_c + 2.38, z_c + 2.86, "accent_navy")
    mg.uv_quad(
        [(+29.842, +3.45, z_c + 2.40), (+29.842, -2.65, z_c + 2.40),
         (+29.842, -2.65, z_c + 2.84), (+29.842, +3.45, z_c + 2.84)],
        [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)],
        "sign_pharmacy",
    )
    for gv in (-2.75, -0.60, +1.50, +3.55):
        mg.cyl(+30.18, gv, z_c + 1.125, z_c + 2.375, 0.024, 10, "stainless")
    mg.box(+30.17, +30.19, -2.70, +3.50, z_c + 1.42, z_c + 2.36, "glass_clear")
    # Open 5-Tier Pharmacy Medicine Shelving stocked with amber/blue/white prescription bottles & bins!
    mg.box(+33.70, +33.80, -2.60, +3.40, z_c + 0.028, z_c + 2.26, "white_metal")
    for sv in (-2.58, -1.10, +0.40, +1.90, +3.36):
        mg.box(+33.14, +33.69, sv - 0.02, sv + 0.02, z_c + 0.028, z_c + 2.26, "white_metal")
    for si, sz in enumerate((0.45, 0.85, 1.25, 1.65, 2.05)):
        mg.box(+33.14, +33.69, -2.56, +3.34, z_c + sz, z_c + sz + 0.032, "white_metal")
        for bi in range(14):
            bv = -2.35 + bi * 0.41
            bmat = ("purdue_gold", "medical_blue", "whiteboard", "teal_fabric")[(si + bi) % 4]
            mg.cyl(+33.36, bv, z_c + sz + 0.036, z_c + sz + 0.22 + (bi % 3) * 0.03, 0.055, 8, bmat)
    for tu, tv in ((+31.2, -11.2), (+31.2, -5.5), (+31.2, +0.8)):
        mg.box(tu - 0.65, tu + 0.65, tv - 0.30, tv + 0.30, zc_se - 0.032, zc_se - 0.004, "light_troffer")

    return mg.finalize(col, root)


# ---------------------------------------------------------------------------
# Built-In Native Architectural Interior Lighting (100% Invisible to Camera/Glossy!)
# ---------------------------------------------------------------------------
def build_native_interior_lights(col, root):
    def add_area(name, uvz, sx, sy, energy, color=(1.0, 0.97, 0.92), spread_deg=135.0):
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

    bay_us_n = [U_NW + T_EXT, -25.0, -15.6, -6.2, +3.2, +12.6, +18.2, U_MAIN_SE - T_EXT]
    for fl, zf in enumerate(FLOOR_ZS):
        zl = zf + CEIL_H - 0.12
        # Spine Corridor banks (2 per floor)
        add_area(f"PUSH_Light_Corr_W_F{fl+1}", (-16.0, 4.75, zl), 32.0, 2.0, 290.0)
        add_area(f"PUSH_Light_Corr_E_F{fl+1}", (+14.0, 4.75, zl), 28.0, 2.0, 270.0)
        # North Bay rooms (1 crisp centered area light inside each room!)
        for bi in range(len(bay_us_n) - 1):
            ua, ub = bay_us_n[bi], bay_us_n[bi + 1]
            add_area(f"PUSH_Light_N_F{fl+1}_B{bi+1}", (0.5 * (ua + ub), 8.85, zl), max(2.8, (ub - ua) - 1.6), 3.8, 260.0)
        # South Bay rooms (incl. SE Corner Office East of SE Stairwell!)
        for idx_s, (ua, ub) in enumerate(((U_NW + T_EXT, ST_NW_U0 - 0.2), (U_TW_E + 0.7, -10.9), (-10.7, -2.3), (-2.1, +6.3), (+6.5, +14.9), (ST_SE_U1 + 0.2, U_MAIN_SE - T_EXT))):
            add_area(f"PUSH_Light_S_F{fl+1}_B{idx_s+1}", (0.5 * (ua + ub), 0.55, zl), max(2.2, (ub - ua) - 1.0), 3.4, 240.0)
        # Elevators & Restrooms (ZERO dark pockets in cutaways!)
        add_area(f"PUSH_Light_Elev_F{fl+1}", (-20.8, 0.6, zl), 2.8, 3.0, 150.0)
        add_area(f"PUSH_Light_Restroom_F{fl+1}", (+18.2, 0.6, zl), 4.6, 3.2, 190.0)
        # Stairwell shaft lights strictly inside open North corridor landing headspaces (ZERO flight clipping!)
        add_area(f"PUSH_Light_StairNW_F{fl+1}", (-25.0, ST_NW_V1 - 0.58, zl), 2.6, 0.85, 220.0)
        add_area(f"PUSH_Light_StairSE_F{fl+1}", (+23.3, ST_SE_V1 - 0.58, zl), 2.4, 0.85, 210.0)

    # SE 1-Story Main Entrance Lobby, Radiology, Labcorp, & Pharmacy native area lights!
    zl_se = 4.35 - 0.14
    add_area("PUSH_Light_MainLobby_W", (+21.8, +10.8, zl_se), 7.5, 4.6, 380.0)
    add_area("PUSH_Light_MainLobby_E", (+30.2, +10.2, zl_se), 6.2, 5.2, 360.0)
    add_area("PUSH_Light_Radiology_Exam", (+24.4, -11.8, zl_se), 5.6, 4.8, 320.0)
    add_area("PUSH_Light_Radiology_Ctrl", (+24.4, -5.5, zl_se), 5.6, 3.6, 250.0)
    add_area("PUSH_Light_Labcorp", (+31.1, -11.2, zl_se), 4.2, 6.2, 300.0)
    add_area("PUSH_Light_Pharmacy", (+31.1, -0.5, zl_se), 4.2, 8.2, 320.0)


# ---------------------------------------------------------------------------
# Main Build, Export, and Verification Routine
# ---------------------------------------------------------------------------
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

    build_exterior(mats, col, root)
    build_interior_core(mats, col, root)
    build_interior_rooms(mats, col, root)
    build_native_interior_lights(col, root)

    col["building_id"] = BUILDING_ID
    col["building_name"] = "Purdue University Student Health Center (PUSH)"
    col["address"] = "601 Stadium Mall Drive, West Lafayette, IN 47907"
    col["gis_feature_id"] = 274
    col["placement_transform"] = "identity; object coordinates retained in campus world space"
    col["second_pass_builder"] = f"modular/buildings/build_{BUILDING_ID}_second_pass.py"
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
        "external_libraries": [lib.filepath for lib in bpy.data.libraries],
        "unpacked_images": [img.name for img in bpy.data.images if not img.packed_file],
    }
    print("BUILD_REPORT:", json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
