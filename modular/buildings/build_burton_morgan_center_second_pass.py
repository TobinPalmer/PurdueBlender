"""
Second-Pass Museum-Grade Architectural Builder:
  Rank 157: Burton D. Morgan Center for Entrepreneurship (MRGN, 1201 Mitch Daniels Blvd.)
  Asset ID: burton_morgan_center
  Architect: Goody Clancy & Associates (completed April 2004, BSA Design Excellence Honor Award 2005)
  Manifest Contract:
    - File: modular/buildings/burton_morgan_center.blend
    - Scene: Scene
    - Collection: Asset_burton_morgan_center
    - Root Empty: AssetRoot_burton_morgan_center at (0.0, 0.0, 0.0)
    - local_coordinates = True, placement_origin_xy_m = [-775.751, -404.568]

Calibrated 1:1 to Purdue GIS FID 80 (76-vertex dual-axis ring, F02=15 ft / R=28 ft / Extrution=38 ft)
and 6 official Goody Clancy / Purdue architectural photographs:
  - Sloped pale-sage aluminum West wing (Z=10.65m tapering to 8.35m North) w/ 3 protruding taupe bays,
    West cantilevered entry canopy & low red-brick garden screen wall w/ limestone cap
  - SW 2-story glass curtain-wall pavilion framed in warm champagne-taupe aluminum panels w/ 7 deep
    vertical West aluminum fins & broad South horizontal aluminum brise-soleil sunshades
  - Sculptural battered brushed-aluminum & 7-bay clerestory rooftop glass monitor (Z=11.65m = 38.2 ft)
  - East Purdue red-brick volumes split by recessed 2-story glazed main entrance & iconic V-folded
    butterfly cantilevered steel canopy on single blue-gray steel column, plus 2-story ribbon windows
  - Full walkable 2-story 31,000 sq ft interior: Monitor-lit 2-story Atrium w/ monumental steel-oak stair
    & 2F glass mezzanine bridge, Morgan Café & Lounge, SE Pitch Boardroom, 78-seat tiered Room 121
    Lecture Hall, Innovation Realization Lab, glass-fronted Incubator/Foundry offices, 2F Executive
    Commons, New Ventures Seminar Studio & stacked multi-stall ADA Restrooms.
"""
from __future__ import annotations
import os
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

ASSET_ID = "burton_morgan_center"
BLEND_PATH = os.path.abspath(os.path.join("modular", "buildings", f"{ASSET_ID}.blend"))
TEX_DIR = os.path.abspath(os.path.join("audit", ASSET_ID, "second_pass", "textures"))

# ==============================================================================
# 1. EXACT DUAL-AXIS COORDINATE FRAMES (PURDUE GIS FID 80 LOCAL METERS)
# ==============================================================================
P_SW_X, P_SW_Y = -11.487, -29.185
P_SE_X, P_SE_Y =  11.901, -26.350
_DX_S = P_SE_X - P_SW_X
_DY_S = P_SE_Y - P_SW_Y
LEN_S = math.hypot(_DX_S, _DY_S)      # 23.559 m
COS_S = _DX_S / LEN_S                 # 0.99274
SIN_S = _DY_S / LEN_S                 # 0.12034
THETA_S = math.atan2(SIN_S, COS_S)    # +0.12063 rad (+6.912 deg)

V8_X, V8_Y = 12.695, -15.202
V7_X, V7_Y =  7.647,  24.731
_DX_E = V7_X - V8_X
_DY_E = V7_Y - V8_Y
LEN_E = math.hypot(_DX_E, _DY_E)      # 40.251 m
TE_X, TE_Y = _DX_E / LEN_E, _DY_E / LEN_E
NE_X, NE_Y = TE_Y, -TE_X              # (+0.9921, +0.1254)


def s_to_local(us: float, vs: float, z: float) -> Vector:
    return Vector((
        P_SW_X + us * COS_S - vs * SIN_S,
        P_SW_Y + us * SIN_S + vs * COS_S,
        z,
    ))


def e_to_local(s_along: float, inward: float, z: float) -> Vector:
    return Vector((
        V8_X + s_along * TE_X - inward * NE_X,
        V8_Y + s_along * TE_Y - inward * NE_Y,
        z,
    ))


# Vertical datum (meters, calibrated to GIS F02=15 ft, R=28 ft, Extrution=38 ft)
Z_GRADE   =  0.00
Z_F1      =  0.12
Z_F1_CL   =  4.10
Z_F2      =  4.55     # 14.93 ft (~ GIS F02=15 ft)
Z_F2_CL   =  8.05
Z_RF_S    =  8.32
Z_PAR_S   =  8.65     # 28.38 ft (~ GIS R=28 ft)
Z_MON_TOP = 11.65     # 38.22 ft (~ GIS Extrution=38 ft)


def z_east_parapet(s: float) -> float:
    t = max(0.0, min(1.0, s / LEN_E))
    return 9.05 + t * (8.25 - 9.05)


# ==============================================================================
# 2. MATERIAL LIBRARY (PACKED RGBA TEXTURES + BACKFACING ARCHITECTURAL GLASS)
# ==============================================================================
MATS: dict[str, bpy.types.Material] = {}


def _new_mat(name: str):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    MATS[name] = m
    return m, nt, bsdf, out


def _simple_mat(name: str, rgb: tuple[float, float, float], rough=0.65, metal=0.0, spec=0.35):
    m, _, bsdf, _ = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    return m


def _emissive_mat(name: str, rgb: tuple[float, float, float], strength: float):
    m, _, bsdf, _ = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.25
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*rgb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength
    return m


def _image_mat(name: str, filename: str, rough=0.38, spec=0.30, emit_strength=0.0):
    m, nt, bsdf, _ = _new_mat(name)
    path = os.path.join(TEX_DIR, filename)
    img = bpy.data.images.load(path, check_existing=True)
    img.name = name
    img.pack()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = "CLIP"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    if emit_strength > 0.0 and "Emission Color" in bsdf.inputs:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    return m


def build_materials():
    # 1. Purdue Warm Russet-Red Running-Bond Brick (calibrated deep red in bright sun & shadow!)
    m, nt, bsdf, _ = _new_mat("MRGN_RedBrick")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Color1"].default_value = (0.115, 0.026, 0.014, 1.0)
    brk.inputs["Color2"].default_value = (0.175, 0.044, 0.022, 1.0)
    brk.inputs["Mortar"].default_value = (0.240, 0.222, 0.195, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.012
    brk.inputs["Mortar Smooth"].default_value = 0.15
    brk.inputs["Brick Width"].default_value = 0.24
    brk.inputs["Row Height"].default_value = 0.072
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 14.0
    noise.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.16
    nt.links.new(brk.outputs["Color"], mix.inputs["A"])
    nt.links.new(noise.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.12
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.30
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    # 2. Pale Sage-Silver Architectural Aluminum Composite Panel (West sloped wing)
    m, nt, bsdf, _ = _new_mat("MRGN_SageMetal")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.430, 0.470, 0.442, 1.0)
    brk.inputs["Color2"].default_value = (0.398, 0.438, 0.412, 1.0)
    brk.inputs["Mortar"].default_value = (0.140, 0.155, 0.148, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.016
    brk.inputs["Mortar Smooth"].default_value = 0.08
    brk.inputs["Brick Width"].default_value = 2.40
    brk.inputs["Row Height"].default_value = 0.62
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.46
    bsdf.inputs["Roughness"].default_value = 0.38
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.22
    bmp.inputs["Distance"].default_value = 0.006
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    # 3. Warm Champagne-Taupe Composite Metal Panel (SW glass pavilion frame & 3 West bays)
    m, nt, bsdf, _ = _new_mat("MRGN_TaupePanel")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.370, 0.342, 0.300, 1.0)
    brk.inputs["Color2"].default_value = (0.345, 0.318, 0.280, 1.0)
    brk.inputs["Mortar"].default_value = (0.120, 0.114, 0.105, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.014
    brk.inputs["Brick Width"].default_value = 1.60
    brk.inputs["Row Height"].default_value = 0.85
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.32
    bsdf.inputs["Roughness"].default_value = 0.42
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.18
    bmp.inputs["Distance"].default_value = 0.005
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    # 4. Horizontal Ribbed Brushed Silver Aluminum (Rooftop Monitor Cladding)
    m, nt, bsdf, _ = _new_mat("MRGN_MonitorMetal")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.470, 0.490, 0.510, 1.0)
    brk.inputs["Color2"].default_value = (0.430, 0.450, 0.470, 1.0)
    brk.inputs["Mortar"].default_value = (0.150, 0.160, 0.172, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.018
    brk.inputs["Brick Width"].default_value = 3.20
    brk.inputs["Row Height"].default_value = 0.36
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.65
    bsdf.inputs["Roughness"].default_value = 0.30
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.25
    bmp.inputs["Distance"].default_value = 0.007
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    # 5. Architectural Exterior Glass (Backfacing + Fresnel sky tint outside, near-clear inside, shadow bypass!)
    m, nt, _, _ = _new_mat("MRGN_Glass_Ext")
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.28
    gloss_out = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss_out.inputs["Color"].default_value = (0.38, 0.55, 0.66, 1.0)
    gloss_out.inputs["Roughness"].default_value = 0.04
    trans_out = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans_out.inputs["Color"].default_value = (0.30, 0.44, 0.48, 1.0)
    ramp = nt.nodes.new("ShaderNodeMath")
    ramp.operation = "MAXIMUM"
    ramp.inputs[1].default_value = 0.30
    nt.links.new(lw.outputs["Fresnel"], ramp.inputs[0])
    mix_out = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ramp.outputs["Value"], mix_out.inputs["Fac"])
    nt.links.new(trans_out.outputs["BSDF"], mix_out.inputs[1])
    nt.links.new(gloss_out.outputs["BSDF"], mix_out.inputs[2])
    trans_in = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans_in.inputs["Color"].default_value = (0.88, 0.92, 0.94, 1.0)
    gloss_in = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss_in.inputs["Color"].default_value = (0.86, 0.90, 0.94, 1.0)
    gloss_in.inputs["Roughness"].default_value = 0.05
    mix_in = nt.nodes.new("ShaderNodeMixShader")
    mix_in.inputs["Fac"].default_value = 0.04
    nt.links.new(trans_in.outputs["BSDF"], mix_in.inputs[1])
    nt.links.new(gloss_in.outputs["BSDF"], mix_in.inputs[2])
    mix_bf = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geom.outputs["Backfacing"], mix_bf.inputs["Fac"])
    nt.links.new(mix_out.outputs["Shader"], mix_bf.inputs[1])
    nt.links.new(mix_in.outputs["Shader"], mix_bf.inputs[2])
    trans_sh = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans_sh.inputs["Color"].default_value = (0.94, 0.96, 0.97, 1.0)
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_bf.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(trans_sh.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])

    # 6. Interior Glass Partition / Balustrade
    m, nt, _, _ = _new_mat("MRGN_Glass_Int")
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.84, 0.92, 0.91, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.82, 0.90, 0.92, 1.0)
    gloss.inputs["Roughness"].default_value = 0.04
    mix1 = nt.nodes.new("ShaderNodeMixShader")
    mix1.inputs["Fac"].default_value = 0.12
    nt.links.new(trans.outputs["BSDF"], mix1.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix1.inputs[2])
    mix2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix2.inputs["Fac"])
    nt.links.new(mix1.outputs["Shader"], mix2.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix2.inputs[2])
    nt.links.new(mix2.outputs["Shader"], out.inputs["Surface"])

    # 7. Exterior Metals, Roof, Site & Architectural Accents
    _simple_mat("MRGN_AnodizedAlum", (0.58, 0.60, 0.62), rough=0.28, metal=0.82)
    _simple_mat("MRGN_DarkZinc",     (0.18, 0.20, 0.22), rough=0.40, metal=0.62)
    _simple_mat("MRGN_BlueSteel",    (0.15, 0.25, 0.29), rough=0.36, metal=0.72)
    _simple_mat("MRGN_Spandrel",     (0.14, 0.20, 0.22), rough=0.22, metal=0.28)
    _simple_mat("MRGN_Limestone",    (0.56, 0.53, 0.46), rough=0.78, metal=0.0, spec=0.20)
    _simple_mat("MRGN_Mulch",        (0.055, 0.036, 0.024), rough=0.95, metal=0.0, spec=0.08)

    # Scored concrete sidewalk with expansion joint grid
    m, nt, bsdf, _ = _new_mat("MRGN_Sidewalk")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.45, 0.44, 0.41, 1.0)
    brk.inputs["Color2"].default_value = (0.42, 0.41, 0.39, 1.0)
    brk.inputs["Mortar"].default_value = (0.24, 0.23, 0.22, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.012
    brk.inputs["Brick Width"].default_value = 1.80
    brk.inputs["Row Height"].default_value = 1.80
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88

    # Weathered light-grey TPO/EPDM roof membrane (calibrated to Esri aerial orthophoto!)
    m, nt, bsdf, _ = _new_mat("MRGN_RoofMembrane")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 3.2; n.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs["A"].default_value = (0.52, 0.53, 0.51, 1.0)
    mx.inputs["B"].default_value = (0.64, 0.65, 0.63, 1.0)
    nt.links.new(n.outputs["Fac"], mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86

    # Lush lawn turf
    m, nt, bsdf, _ = _new_mat("MRGN_Lawn")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 1.6; n.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs["A"].default_value = (0.068, 0.145, 0.036, 1.0)
    mx.inputs["B"].default_value = (0.105, 0.195, 0.052, 1.0)
    nt.links.new(n.outputs["Fac"], mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.92

    # Organic matte variegated foliage green
    m, nt, bsdf, _ = _new_mat("MRGN_Foliage")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 16.0; n.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs["A"].default_value = (0.036, 0.095, 0.025, 1.0)
    mx.inputs["B"].default_value = (0.078, 0.155, 0.044, 1.0)
    nt.links.new(n.outputs["Fac"], mx.inputs["Factor"])
    nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88

    # 8. Interior Architectural Finishes
    _simple_mat("MRGN_WallWhite",    (0.76, 0.75, 0.72), rough=0.80, spec=0.18)
    _simple_mat("MRGN_WallWarmGray", (0.58, 0.56, 0.52), rough=0.80, spec=0.18)
    _simple_mat("MRGN_WallAccent",   (0.18, 0.24, 0.29), rough=0.76, spec=0.20)
    _simple_mat("MRGN_CeilingWhite", (0.82, 0.82, 0.80), rough=0.86, spec=0.12)
    _simple_mat("MRGN_Baseboard",    (0.16, 0.17, 0.19), rough=0.52, spec=0.28)

    # Terrazzo floor w/ brass grid strips
    m, nt, bsdf, _ = _new_mat("MRGN_Terrazzo")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.58, 0.56, 0.51, 1.0)
    brk.inputs["Color2"].default_value = (0.54, 0.52, 0.48, 1.0)
    brk.inputs["Mortar"].default_value = (0.42, 0.36, 0.24, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.007
    brk.inputs["Brick Width"].default_value = 1.60
    brk.inputs["Row Height"].default_value = 1.60
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.26
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.48

    # Warm White-Oak Wood Planks
    m, nt, bsdf, _ = _new_mat("MRGN_OakWood")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.35
    brk.inputs["Color1"].default_value = (0.42, 0.28, 0.14, 1.0)
    brk.inputs["Color2"].default_value = (0.35, 0.22, 0.11, 1.0)
    brk.inputs["Mortar"].default_value = (0.18, 0.11, 0.05, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.005
    brk.inputs["Brick Width"].default_value = 1.40
    brk.inputs["Row Height"].default_value = 0.15
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.42

    # Architectural Carpet Tile
    m, nt, bsdf, _ = _new_mat("MRGN_CarpetSlate")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.15, 0.18, 0.22, 1.0)
    brk.inputs["Color2"].default_value = (0.18, 0.21, 0.25, 1.0)
    brk.inputs["Mortar"].default_value = (0.11, 0.13, 0.16, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.008
    brk.inputs["Brick Width"].default_value = 0.60
    brk.inputs["Row Height"].default_value = 0.60
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.94

    # Ceramic Restroom Tile
    m, nt, bsdf, _ = _new_mat("MRGN_RestroomTile")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Color1"].default_value = (0.56, 0.58, 0.60, 1.0)
    brk.inputs["Color2"].default_value = (0.52, 0.54, 0.56, 1.0)
    brk.inputs["Mortar"].default_value = (0.28, 0.30, 0.32, 1.0)
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.010
    brk.inputs["Brick Width"].default_value = 0.32
    brk.inputs["Row Height"].default_value = 0.32
    nt.links.new(tc.outputs["Object"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.32

    # 9. Furniture, Equipment, Metals & Fixtures
    _simple_mat("MRGN_Walnut",       (0.14, 0.075, 0.036), rough=0.38, spec=0.40)
    _simple_mat("MRGN_Maple",        (0.56, 0.40, 0.22),   rough=0.42, spec=0.34)
    _simple_mat("MRGN_QuartzWhite",  (0.82, 0.81, 0.78),   rough=0.20, spec=0.48)
    _simple_mat("MRGN_Charcoal",     (0.08, 0.085, 0.095), rough=0.48, spec=0.32)
    _simple_mat("MRGN_BrushedSteel", (0.64, 0.66, 0.68),   rough=0.24, metal=0.90)
    _simple_mat("MRGN_PurdueGold",   (0.68, 0.54, 0.28),   rough=0.28, metal=0.82)
    _simple_mat("MRGN_SeatNavy",     (0.08, 0.14, 0.24),   rough=0.86, spec=0.14)
    _simple_mat("MRGN_SeatTeal",     (0.10, 0.28, 0.32),   rough=0.84, spec=0.14)
    _simple_mat("MRGN_SeatOchre",    (0.58, 0.38, 0.10),   rough=0.84, spec=0.14)
    _simple_mat("MRGN_SofaStone",    (0.46, 0.44, 0.41),   rough=0.88, spec=0.12)
    _simple_mat("MRGN_Porcelain",    (0.88, 0.89, 0.90),   rough=0.14, spec=0.55)
    _simple_mat("MRGN_Mirror",       (0.86, 0.88, 0.90),   rough=0.02, metal=0.98)
    _simple_mat("MRGN_ScreenDark",   (0.03, 0.035, 0.045), rough=0.14, spec=0.55)
    _simple_mat("MRGN_BookBlue",     (0.10, 0.20, 0.38),   rough=0.72)
    _simple_mat("MRGN_BookRed",      (0.44, 0.10, 0.08),   rough=0.72)
    _simple_mat("MRGN_BookGold",     (0.64, 0.48, 0.14),   rough=0.72)
    _simple_mat("MRGN_PastryWarm",   (0.54, 0.32, 0.14),   rough=0.78)
    _simple_mat("MRGN_HVACGray",     (0.36, 0.38, 0.40),   rough=0.52, metal=0.45)

    _emissive_mat("MRGN_LEDWarm",    (1.00, 0.94, 0.84), 6.5)
    _emissive_mat("MRGN_LEDNeutral", (0.98, 0.98, 1.00), 6.0)

    # 10. 8 Packed High-Res RGBA Textures
    _image_mat("MRGN_Sign_Exterior",   "MRGN_Sign_Exterior.png",   rough=0.32, spec=0.40)
    _image_mat("MRGN_Lobby_Dedication","MRGN_Lobby_Dedication.png",rough=0.36, spec=0.28)
    _image_mat("MRGN_Directory_Tex",   "MRGN_Directory_Tex.png",   rough=0.30, spec=0.36, emit_strength=0.18)
    _image_mat("MRGN_Lecture_Screen",  "MRGN_Lecture_Screen.png",  rough=0.22, spec=0.25, emit_strength=0.85)
    _image_mat("MRGN_Pitch_Screen",    "MRGN_Pitch_Screen.png",    rough=0.22, spec=0.25, emit_strength=0.18)
    _image_mat("MRGN_Cafe_Menu",       "MRGN_Cafe_Menu.png",       rough=0.34, spec=0.25, emit_strength=0.20)
    _image_mat("MRGN_Whiteboard_Tex",  "MRGN_Whiteboard_Tex.png",  rough=0.26, spec=0.38)
    _image_mat("MRGN_Rug_Tex",         "MRGN_Rug_Tex.png",         rough=0.94, spec=0.08)


# ==============================================================================
# 3. CLEAN BMESH BUILDER WITH METRIC UVs, ORGANIC FRONDS & SMOOTH CUSHIONS
# ==============================================================================
class MeshGroup:
    def __init__(self, name: str):
        self.name = name
        self.bms: dict[str, bmesh.types.BMesh] = {}

    def _bm(self, mat_name: str) -> bmesh.types.BMesh:
        if mat_name not in self.bms:
            self.bms[mat_name] = bmesh.new()
        return self.bms[mat_name]

    def add_quad(self, p0: Vector, p1: Vector, p2: Vector, p3: Vector, mat_name: str,
                 uvs: list[tuple[float, float]] | None = None, smooth: bool = False):
        bm = self._bm(mat_name)
        vs = [bm.verts.new(p) for p in (p0, p1, p2, p3)]
        try:
            f = bm.faces.new(vs)
        except ValueError:
            return
        f.smooth = smooth
        uv_layer = bm.loops.layers.uv.verify()
        if uvs is not None:
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv
        else:
            u_vec = (p1 - p0)
            u_dir = u_vec.normalized() if u_vec.length > 1e-6 else Vector((1, 0, 0))
            n = (p1 - p0).cross(p3 - p0)
            v_dir = n.normalized().cross(u_dir).normalized() if n.length > 1e-6 else Vector((0, 0, 1))
            for loop in f.loops:
                d = loop.vert.co - p0
                loop[uv_layer].uv = (d.dot(u_dir), d.dot(v_dir))

    def add_poly(self, pts: list[Vector], mat_name: str, smooth: bool = False):
        if len(pts) < 3:
            return
        bm = self._bm(mat_name)
        vs = [bm.verts.new(p) for p in pts]
        try:
            f = bm.faces.new(vs)
        except ValueError:
            return
        f.smooth = smooth
        uv_layer = bm.loops.layers.uv.verify()
        p0 = pts[0]
        u_dir = (pts[1] - p0).normalized() if (pts[1] - p0).length > 1e-6 else Vector((1, 0, 0))
        n = f.normal.normalized() if f.normal.length > 1e-6 else Vector((0, 0, 1))
        v_dir = n.cross(u_dir).normalized()
        for loop in f.loops:
            d = loop.vert.co - p0
            loop[uv_layer].uv = (d.dot(u_dir), d.dot(v_dir))

    def add_box_world(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float,
                      mat_name: str, face_mats: dict[int, str] | None = None):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        v000 = Vector((x0, y0, z0)); v100 = Vector((x1, y0, z0))
        v110 = Vector((x1, y1, z0)); v010 = Vector((x0, y1, z0))
        v001 = Vector((x0, y0, z1)); v101 = Vector((x1, y0, z1))
        v111 = Vector((x1, y1, z1)); v011 = Vector((x0, y1, z1))
        faces = [
            (0, (v000, v010, v110, v100)),
            (1, (v001, v101, v111, v011)),
            (2, (v000, v100, v101, v001)),
            (3, (v110, v010, v011, v111)),
            (4, (v010, v000, v001, v011)),
            (5, (v100, v110, v111, v101)),
        ]
        for fi, quad in faces:
            mn = face_mats.get(fi, mat_name) if face_mats else mat_name
            if mn is not None:
                self.add_quad(*quad, mn)

    def add_box_s(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                  mat_name: str, face_mats: dict[int, str] | None = None):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        v000 = s_to_local(u0, v0, z0); v100 = s_to_local(u1, v0, z0)
        v110 = s_to_local(u1, v1, z0); v010 = s_to_local(u0, v1, z0)
        v001 = s_to_local(u0, v0, z1); v101 = s_to_local(u1, v0, z1)
        v111 = s_to_local(u1, v1, z1); v011 = s_to_local(u0, v1, z1)
        faces = [
            (0, (v000, v010, v110, v100)),
            (1, (v001, v101, v111, v011)),
            (2, (v000, v100, v101, v001)),
            (3, (v110, v010, v011, v111)),
            (4, (v010, v000, v001, v011)),
            (5, (v100, v110, v111, v101)),
        ]
        for fi, quad in faces:
            mn = face_mats.get(fi, mat_name) if face_mats else mat_name
            if mn is not None:
                self.add_quad(*quad, mn)

    def add_box_e(self, s0: float, s1: float, in0: float, in1: float, z0: float, z1: float,
                  mat_name: str, face_mats: dict[int, str] | None = None):
        if s1 <= s0 + 1e-5 or in1 <= in0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        v000 = e_to_local(s0, in1, z0); v100 = e_to_local(s0, in0, z0)
        v110 = e_to_local(s1, in0, z0); v010 = e_to_local(s1, in1, z0)
        v001 = e_to_local(s0, in1, z1); v101 = e_to_local(s0, in0, z1)
        v111 = e_to_local(s1, in0, z1); v011 = e_to_local(s1, in1, z1)
        faces = [
            (0, (v000, v010, v110, v100)),
            (1, (v001, v101, v111, v011)),
            (2, (v000, v100, v101, v001)),
            (3, (v110, v010, v011, v111)),
            (4, (v010, v000, v001, v011)),
            (5, (v100, v110, v111, v101)),
        ]
        for fi, quad in faces:
            mn = face_mats.get(fi, mat_name) if face_mats else mat_name
            if mn is not None:
                self.add_quad(*quad, mn)

    def add_prism_xy(self, ring_xy: list[tuple[float, float]], z0: float, z1: float,
                     mat_name: str, top_mat: str | None = None, bot_mat: str | None = None,
                     side_mat: str | None = None):
        if len(ring_xy) < 3 or z1 <= z0 + 1e-5:
            return
        area = sum(ring_xy[i][0] * ring_xy[(i + 1) % len(ring_xy)][1] -
                   ring_xy[(i + 1) % len(ring_xy)][0] * ring_xy[i][1] for i in range(len(ring_xy)))
        pts = list(ring_xy) if area >= 0 else list(reversed(ring_xy))
        self.add_poly([Vector((x, y, z1)) for x, y in pts], top_mat or mat_name)
        self.add_poly([Vector((x, y, z0)) for x, y in reversed(pts)], bot_mat or mat_name)
        sm = side_mat or mat_name
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            self.add_quad(
                Vector((x0, y0, z0)), Vector((x1, y1, z0)),
                Vector((x1, y1, z1)), Vector((x0, y0, z1)),
                sm,
            )

    def add_cyl(self, cx: float, cy: float, z0: float, z1: float, r: float, mat_name: str, segs: int = 24):
        bm = self._bm(mat_name)
        bot = [bm.verts.new(Vector((cx + r * math.cos(2 * math.pi * i / segs),
                                    cy + r * math.sin(2 * math.pi * i / segs), z0))) for i in range(segs)]
        top = [bm.verts.new(Vector((cx + r * math.cos(2 * math.pi * i / segs),
                                    cy + r * math.sin(2 * math.pi * i / segs), z1))) for i in range(segs)]
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new([bot[i], bot[j], top[j], top[i]])
            f.smooth = True
        bm.faces.new(list(reversed(bot))).smooth = False
        bm.faces.new(top).smooth = False

    def add_rounded_cushion_s(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                              mat_name: str, bevel: float = 0.045):
        bm = self._bm(mat_name)
        uc, vc, zc = 0.5 * (u0 + u1), 0.5 * (v0 + v1), 0.5 * (z0 + z1)
        su, sv, sz = max(0.02, u1 - u0), max(0.02, v1 - v0), max(0.02, z1 - z0)
        b_eff = min(bevel, su * 0.35, sv * 0.35, sz * 0.35)
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        bmesh.ops.scale(tmp, vec=(su, sv, sz), verts=tmp.verts)
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=b_eff, segments=3, affect="EDGES", clamp_overlap=True)
        vmap = {}
        for v in tmp.verts:
            p = s_to_local(uc + v.co.x, vc + v.co.y, zc + v.co.z)
            vmap[v] = bm.verts.new(p)
        for f in tmp.faces:
            try:
                nf = bm.faces.new([vmap[v] for v in f.verts])
                nf.smooth = True
            except ValueError:
                pass
        tmp.free()

    def add_organic_shrub(self, cx: float, cy: float, z0: float, rad: float, height: float,
                          mat_name: str = "MRGN_Foliage", seed: int = 0):
        bm = self._bm(mat_name)
        n_fronds = 16
        for k in range(n_fronds):
            ring = k // 8
            ang = seed * 1.7 + k * (2.0 * math.pi / 8.0) + ring * 0.42
            ca, sa = math.cos(ang), math.sin(ang)
            r_reach = rad * (1.05 - 0.32 * ring)
            h_tip = height * (0.68 + 0.36 * ring)
            w_mid = rad * 0.24
            p0 = Vector((cx + 0.08 * rad * ca, cy + 0.08 * rad * sa, z0 + 0.04 + 0.14 * ring * height))
            p1 = Vector((cx + 0.48 * r_reach * ca, cy + 0.48 * r_reach * sa, z0 + 0.62 * h_tip))
            p2 = Vector((cx + 0.86 * r_reach * ca, cy + 0.86 * r_reach * sa, z0 + 0.96 * h_tip))
            p3 = Vector((cx + 1.08 * r_reach * ca, cy + 1.08 * r_reach * sa, z0 + 0.82 * h_tip))
            perp = Vector((-sa, ca, 0.0))
            pts = [
                p0 - perp * (0.30 * w_mid), p0 + perp * (0.30 * w_mid),
                p1 + perp * (1.00 * w_mid), p1 - perp * (1.00 * w_mid),
                p2 - perp * (0.65 * w_mid), p2 + perp * (0.65 * w_mid),
            ]
            v0l, v0r, v1r, v1l, v2l, v2r = [bm.verts.new(p) for p in pts]
            vt = bm.verts.new(p3)
            for face_vs in ([v0l, v0r, v1r, v1l], [v1l, v1r, v2r, v2l], [v2l, v2r, vt]):
                try:
                    f = bm.faces.new(face_vs)
                    f.smooth = True
                except ValueError:
                    pass

    def finalize(self, coll: bpy.types.Collection, root_obj: bpy.types.Object) -> list[bpy.types.Object]:
        objs = []
        for mat_name, bm in self.bms.items():
            if len(bm.faces) == 0:
                bm.free()
                continue
            bm.normal_update()
            mesh = bpy.data.meshes.new(f"{self.name}_{mat_name}")
            bm.to_mesh(mesh)
            bm.free()
            mesh.materials.append(MATS[mat_name])
            obj = bpy.data.objects.new(f"{self.name}_{mat_name}", mesh)
            coll.objects.link(obj)
            obj.parent = root_obj
            objs.append(obj)
        return objs


def add_wall_with_openings_world(g: MeshGroup, axis: str, c0: float, c1: float,
                                 span0: float, span1: float, z0: float, z1: float,
                                 openings: list[tuple[float, float, float, float]],
                                 mat_ext: str, mat_int: str, mat_jamb: str = "MRGN_AnodizedAlum",
                                 ext_side: int = 0):
    ops = sorted(openings, key=lambda o: o[0])
    xs = sorted(set([span0, span1] + [v for o in ops for v in (o[0], o[1])]))
    for a, b in zip(xs[:-1], xs[1:]):
        if b <= a + 1e-4:
            continue
        mid = 0.5 * (a + b)
        band_ops = sorted([o for o in ops if o[0] <= mid <= o[1]], key=lambda o: o[2])
        zs = [z0]
        for o in band_ops:
            zs.extend([o[2], o[3]])
        zs.append(z1)
        for k in range(0, len(zs) - 1, 2):
            za, zb = zs[k], zs[k + 1]
            if zb <= za + 1e-4:
                continue
            if axis == "X":
                fm = {4: mat_ext if ext_side < 0 else mat_int,
                      5: mat_ext if ext_side > 0 else mat_int,
                      0: mat_jamb, 1: mat_jamb, 2: mat_jamb, 3: mat_jamb}
                g.add_box_world(c0, c1, a, b, za, zb, mat_ext, face_mats=fm)
            else:
                fm = {2: mat_ext if ext_side < 0 else mat_int,
                      3: mat_ext if ext_side > 0 else mat_int,
                      0: mat_jamb, 1: mat_jamb, 4: mat_jamb, 5: mat_jamb}
                g.add_box_world(a, b, c0, c1, za, zb, mat_ext, face_mats=fm)


def add_wall_with_openings_s(g: MeshGroup, axis: str, c0: float, c1: float,
                             span0: float, span1: float, z0: float, z1: float,
                             openings: list[tuple[float, float, float, float]],
                             mat_ext: str, mat_int: str, mat_jamb: str = "MRGN_AnodizedAlum",
                             ext_side: int = -1):
    ops = sorted(openings, key=lambda o: o[0])
    xs = sorted(set([span0, span1] + [v for o in ops for v in (o[0], o[1])]))
    for a, b in zip(xs[:-1], xs[1:]):
        if b <= a + 1e-4:
            continue
        mid = 0.5 * (a + b)
        band_ops = sorted([o for o in ops if o[0] <= mid <= o[1]], key=lambda o: o[2])
        zs = [z0]
        for o in band_ops:
            zs.extend([o[2], o[3]])
        zs.append(z1)
        for k in range(0, len(zs) - 1, 2):
            za, zb = zs[k], zs[k + 1]
            if zb <= za + 1e-4:
                continue
            if axis == "U":
                fm = {4: mat_ext if ext_side < 0 else mat_int,
                      5: mat_ext if ext_side > 0 else mat_int,
                      0: mat_jamb, 1: mat_jamb, 2: mat_jamb, 3: mat_jamb}
                g.add_box_s(c0, c1, a, b, za, zb, mat_ext, face_mats=fm)
            else:
                fm = {2: mat_ext if ext_side < 0 else mat_int,
                      3: mat_ext if ext_side > 0 else mat_int,
                      0: mat_jamb, 1: mat_jamb, 4: mat_jamb, 5: mat_jamb}
                g.add_box_s(a, b, c0, c1, za, zb, mat_ext, face_mats=fm)


def add_wall_with_openings_e(g: MeshGroup, in0: float, in1: float,
                             s0: float, s1: float, z0: float, z1_fn,
                             openings: list[tuple[float, float, float, float]],
                             mat_ext: str, mat_int: str, mat_jamb: str = "MRGN_DarkZinc"):
    ops = sorted(openings, key=lambda o: o[0])
    ss = sorted(set([s0, s1] + [v for o in ops for v in (o[0], o[1])]))
    for a, b in zip(ss[:-1], ss[1:]):
        if b <= a + 1e-4:
            continue
        mid = 0.5 * (a + b)
        z_top_a = z1_fn(a)
        z_top_b = z1_fn(b)
        band_ops = sorted([o for o in ops if o[0] <= mid <= o[1]], key=lambda o: o[2])
        zs = [z0]
        for o in band_ops:
            zs.extend([o[2], o[3]])
        for k in range(0, len(zs) - 1, 2):
            za, zb = zs[k], zs[k + 1]
            if zb <= za + 1e-4:
                continue
            fm = {5: mat_ext, 4: mat_int, 0: mat_jamb, 1: mat_jamb, 2: mat_jamb, 3: mat_jamb}
            g.add_box_e(a, b, in0, in1, za, zb, mat_ext, face_mats=fm)
        z_base = zs[-1]
        if min(z_top_a, z_top_b) > z_base + 1e-4:
            p00 = e_to_local(a, in1, z_base); p10 = e_to_local(a, in0, z_base)
            p11 = e_to_local(b, in0, z_base); p01 = e_to_local(b, in1, z_base)
            q00 = e_to_local(a, in1, z_top_a); q10 = e_to_local(a, in0, z_top_a)
            q11 = e_to_local(b, in0, z_top_b); q01 = e_to_local(b, in1, z_top_b)
            g.add_quad(p10, p11, q11, q10, mat_ext)
            g.add_quad(p01, p00, q00, q01, mat_int)
            g.add_quad(q00, q10, q11, q01, mat_jamb)
            g.add_quad(p00, p01, p11, p10, mat_jamb)
            g.add_quad(p00, p10, q10, q00, mat_jamb)
            g.add_quad(p11, p01, q01, q11, mat_jamb)


def add_single_glass_s(g_glass: MeshGroup, axis: str, pos: float,
                       a0: float, a1: float, z0: float, z1: float, ext_side: int):
    if axis == "V":
        p00 = s_to_local(a0, pos, z0); p10 = s_to_local(a1, pos, z0)
        p11 = s_to_local(a1, pos, z1); p01 = s_to_local(a0, pos, z1)
        if ext_side < 0:
            g_glass.add_quad(p00, p10, p11, p01, "MRGN_Glass_Ext")
        else:
            g_glass.add_quad(p10, p00, p01, p11, "MRGN_Glass_Ext")
    else:
        p00 = s_to_local(pos, a0, z0); p10 = s_to_local(pos, a1, z0)
        p11 = s_to_local(pos, a1, z1); p01 = s_to_local(pos, a0, z1)
        if ext_side < 0:
            g_glass.add_quad(p10, p00, p01, p11, "MRGN_Glass_Ext")
        else:
            g_glass.add_quad(p00, p10, p11, p01, "MRGN_Glass_Ext")


def add_single_glass_world(g_glass: MeshGroup, axis: str, pos: float,
                           a0: float, a1: float, z0: float, z1: float, ext_side: int):
    if axis == "X":
        p00 = Vector((pos, a0, z0)); p10 = Vector((pos, a1, z0))
        p11 = Vector((pos, a1, z1)); p01 = Vector((pos, a0, z1))
        if ext_side < 0:
            g_glass.add_quad(p10, p00, p01, p11, "MRGN_Glass_Ext")
        else:
            g_glass.add_quad(p00, p10, p11, p01, "MRGN_Glass_Ext")
    else:
        p00 = Vector((a0, pos, z0)); p10 = Vector((a1, pos, z0))
        p11 = Vector((a1, pos, z1)); p01 = Vector((a0, pos, z1))
        if ext_side < 0:
            g_glass.add_quad(p00, p10, p11, p01, "MRGN_Glass_Ext")
        else:
            g_glass.add_quad(p10, p00, p01, p11, "MRGN_Glass_Ext")


def add_single_glass_e(g_glass: MeshGroup, inward: float, s0: float, s1: float, z0: float, z1: float):
    p00 = e_to_local(s0, inward, z0); p10 = e_to_local(s1, inward, z0)
    p11 = e_to_local(s1, inward, z1); p01 = e_to_local(s0, inward, z1)
    g_glass.add_quad(p00, p10, p11, p01, "MRGN_Glass_Ext")


# ==============================================================================
# 4. EXTERIOR SHELL: SOUTH PAVILION, MONITOR, EAST BRICK, WEST SLOPED METAL
# ==============================================================================
def build_exterior_shell(g_ext: MeshGroup, g_trim: MeshGroup, g_glass: MeshGroup, g_site: MeshGroup):
    # --- A. COMPACT SITE HARDSCAPE, LAWN PAD, WALKWAYS & WEST BRICK SCREEN WALL ---
    g_site.add_box_world(-15.80, 16.50, -32.60, 31.60, -0.24, -0.02, "MRGN_Lawn")
    g_site.add_box_s(22.80, 27.60, 8.80, 15.60, -0.012, 0.04, "MRGN_Sidewalk")
    g_site.add_box_s(-2.40, 25.00, -2.20, -0.04, -0.012, 0.035, "MRGN_Sidewalk")
    g_site.add_box_world(-14.60, -11.78, -20.00, -10.40, -0.012, 0.04, "MRGN_Sidewalk")
    g_site.add_box_world(-11.50, 5.20, 29.22, 31.10, -0.012, 0.035, "MRGN_Sidewalk")

    # Signature Low Red-Brick West Garden Screen Wall w/ Limestone Coping (clean straight E-W per 2004 photo, 511as193c & Esri aerial!)
    g_ext.add_box_world(-15.75, -11.82, -14.70, -14.30, 0.00, 1.56, "MRGN_RedBrick")
    g_trim.add_box_world(-15.80, -11.80, -14.75, -14.25, 1.568, 1.66, "MRGN_Limestone")

    # Mulched landscape beds & organic multi-frond shrubs
    g_site.add_box_s(17.60, 23.40, -1.90, -0.15, 0.042, 0.088, "MRGN_Mulch")
    for idx, us in enumerate((18.5, 20.1, 21.8, 22.8)):
        pt = s_to_local(us, -1.05, 0.088)
        g_site.add_organic_shrub(pt.x, pt.y, pt.z, 0.64, 0.72, seed=idx + 1)
    g_site.add_box_world(-14.10, -12.00, 5.20, 15.50, -0.012, 0.06, "MRGN_Mulch")
    for idx, y in enumerate((6.8, 9.2, 11.8, 14.0)):
        g_site.add_organic_shrub(-13.05, y, 0.06, 0.72, 0.84, seed=idx + 10)

    # Architectural Purdue Monument Sign near SE Discovery Mall approach
    g_trim.add_box_s(24.00, 24.30, 5.60, 8.20, 0.00, 0.35, "MRGN_Limestone")
    g_trim.add_box_s(24.04, 24.26, 5.72, 8.08, 0.358, 1.38, "MRGN_DarkZinc")
    g_trim.add_quad(
        s_to_local(24.272, 5.80, 0.44), s_to_local(24.272, 8.00, 0.44),
        s_to_local(24.272, 8.00, 1.30), s_to_local(24.272, 5.80, 1.30),
        "MRGN_Sign_Exterior", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    g_trim.add_quad(
        s_to_local(24.028, 8.00, 0.44), s_to_local(24.028, 5.80, 0.44),
        s_to_local(24.028, 5.80, 1.30), s_to_local(24.028, 8.00, 1.30),
        "MRGN_Sign_Exterior", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )

    # --- B. SOUTH PAVILION (S-FRAME: Us=0..23.56, Vs=0..9.86, Z=0..8.65) ---
    g_ext.add_box_s(0.00, 0.85, 0.00, 0.34, 0.00, Z_PAR_S, "MRGN_TaupePanel")
    g_ext.add_box_s(8.05, 8.55, 0.00, 0.34, 0.00, Z_PAR_S, "MRGN_TaupePanel")
    g_ext.add_box_s(15.75, 16.40, 0.00, 0.34, 0.00, Z_PAR_S, "MRGN_TaupePanel")
    g_ext.add_box_s(0.86, 8.04, 0.00, 0.34, 0.00, 0.24, "MRGN_TaupePanel")
    g_ext.add_box_s(8.56, 15.74, 0.00, 0.34, 0.00, 0.24, "MRGN_TaupePanel")
    g_ext.add_box_s(0.86, 8.04, 0.00, 0.34, 4.02, 4.62, "MRGN_TaupePanel")
    g_ext.add_box_s(8.56, 15.74, 0.00, 0.34, 4.02, 4.62, "MRGN_TaupePanel")
    g_ext.add_box_s(0.86, 8.04, 0.00, 0.34, 7.98, Z_PAR_S, "MRGN_TaupePanel")
    g_ext.add_box_s(8.56, 15.74, 0.00, 0.34, 7.98, Z_PAR_S, "MRGN_TaupePanel")

    for bank_u0, bank_u1 in [(0.86, 8.04), (8.56, 15.74)]:
        bw = (bank_u1 - bank_u0) / 3.0
        for z_bot, z_top in [(0.25, 4.01), (4.63, 7.97)]:
            z_tr = z_top - 0.82
            g_trim.add_box_s(bank_u0 + 0.04, bank_u1 - 0.04, -0.58, 0.02, z_tr - 0.03, z_tr + 0.03, "MRGN_AnodizedAlum")
            for k in range(3):
                u_a = bank_u0 + k * bw
                u_b = u_a + bw
                if k > 0:
                    g_trim.add_box_s(u_a - 0.045, u_a + 0.045, 0.04, 0.26, z_bot, z_top, "MRGN_AnodizedAlum")
                g_trim.add_box_s(u_a + 0.052, u_b - 0.052, 0.06, 0.22, z_tr - 0.045, z_tr + 0.045, "MRGN_AnodizedAlum")
                add_single_glass_s(g_glass, "V", 0.14, u_a + 0.055, u_b - 0.055, z_bot + 0.02, z_tr - 0.055, ext_side=-1)
                add_single_glass_s(g_glass, "V", 0.14, u_a + 0.055, u_b - 0.055, z_tr + 0.055, z_top - 0.02, ext_side=-1)
                g_trim.add_box_s(u_a + 0.06, u_a + 0.11, -0.54, 0.02, z_tr - 0.10, z_tr - 0.038, "MRGN_DarkZinc")

    g_ext.add_box_s(16.41, 17.44, 0.10, 0.34, 7.98, Z_PAR_S, "MRGN_DarkZinc")
    g_ext.add_box_s(16.41, 17.44, 0.10, 0.34, 4.02, 4.62, "MRGN_DarkZinc")
    g_trim.add_box_s(16.42, 17.43, 0.12, 0.28, 2.38, 2.48, "MRGN_AnodizedAlum")
    g_trim.add_box_s(16.44, 16.52, 0.14, 0.24, 0.12, 2.37, "MRGN_AnodizedAlum")
    g_trim.add_box_s(17.33, 17.41, 0.14, 0.24, 0.12, 2.37, "MRGN_AnodizedAlum")
    add_single_glass_s(g_glass, "V", 0.19, 16.53, 17.32, 0.25, 2.36, ext_side=-1)
    add_single_glass_s(g_glass, "V", 0.19, 16.46, 17.39, 2.49, 4.00, ext_side=-1)
    add_single_glass_s(g_glass, "V", 0.19, 16.46, 17.39, 4.64, 7.96, ext_side=-1)

    add_wall_with_openings_s(
        g_ext, "V", 0.00, 0.36, 17.45, 23.56, 0.00, Z_PAR_S - 0.16,
        openings=[(22.70, 23.24, 0.30, 3.95), (22.70, 23.24, 4.65, 7.90)],
        mat_ext="MRGN_RedBrick", mat_int="MRGN_WallWhite", mat_jamb="MRGN_DarkZinc", ext_side=-1,
    )
    g_trim.add_box_s(17.45, 23.56, -0.02, 0.38, Z_PAR_S - 0.15, Z_PAR_S + 0.04, "MRGN_DarkZinc")
    for z0, z1 in [(0.31, 3.94), (4.66, 7.89)]:
        add_single_glass_s(g_glass, "V", 0.18, 22.73, 23.21, z0, z1, ext_side=-1)

    # SW Glass Pavilion West Face: 7 narrow bays w/ deep projecting aluminum solar fins!
    g_ext.add_box_s(0.00, 0.34, 0.35, 0.92, 0.00, Z_PAR_S, "MRGN_TaupePanel")
    g_ext.add_box_s(0.00, 0.34, 9.28, 9.86, 0.00, Z_PAR_S, "MRGN_TaupePanel")
    g_ext.add_box_s(0.00, 0.34, 0.93, 9.27, 0.00, 0.24, "MRGN_TaupePanel")
    g_ext.add_box_s(0.00, 0.34, 0.93, 9.27, 4.02, 4.62, "MRGN_TaupePanel")
    g_ext.add_box_s(0.00, 0.34, 0.93, 9.27, 7.98, Z_PAR_S, "MRGN_TaupePanel")
    n_wfins = 7
    v_w0, v_w1 = 0.93, 9.27
    dw = (v_w1 - v_w0) / n_wfins
    for k in range(n_wfins + 1):
        vk = v_w0 + k * dw
        g_trim.add_box_s(-0.34, 0.28, vk - 0.04, vk + 0.04, 0.248, 7.972, "MRGN_AnodizedAlum")
    for k in range(n_wfins):
        va = v_w0 + k * dw + 0.048
        vb = v_w0 + (k + 1) * dw - 0.048
        for z_bot, z_top in [(0.25, 4.01), (4.63, 7.97)]:
            z_tr = z_top - 0.82
            g_trim.add_box_s(0.04, 0.24, va, vb, z_tr - 0.035, z_tr + 0.035, "MRGN_AnodizedAlum")
            add_single_glass_s(g_glass, "U", 0.14, va, vb, z_bot + 0.02, z_tr - 0.042, ext_side=-1)
            add_single_glass_s(g_glass, "U", 0.14, va, vb, z_tr + 0.042, z_top - 0.02, ext_side=-1)

    g_ext.add_box_s(0.35, 1.64, 9.52, 9.86, 0.00, Z_PAR_S, "MRGN_TaupePanel")

    g_ext.add_box_s(23.20, 23.56, 0.37, 6.50, 0.00, Z_PAR_S - 0.16, "MRGN_RedBrick",
                    face_mats={5: "MRGN_RedBrick", 4: "MRGN_WallWhite", 0: "MRGN_DarkZinc",
                               1: "MRGN_DarkZinc", 2: "MRGN_RedBrick", 3: "MRGN_RedBrick"})
    g_trim.add_box_s(23.18, 23.58, 0.37, 6.52, Z_PAR_S - 0.15, Z_PAR_S + 0.04, "MRGN_DarkZinc")
    g_trim.add_box_s(23.58, 23.82, 5.10, 5.52, 5.10, Z_PAR_S - 0.20, "MRGN_BlueSteel")
    g_ext.add_box_s(22.48, 23.56, 6.51, 6.86, 0.00, Z_PAR_S - 0.16, "MRGN_RedBrick",
                    face_mats={3: "MRGN_RedBrick", 2: "MRGN_WallWhite", 4: "MRGN_WallWhite",
                               5: "MRGN_RedBrick", 0: "MRGN_DarkZinc", 1: "MRGN_DarkZinc"})
    g_trim.add_box_s(22.46, 23.58, 6.51, 6.88, Z_PAR_S - 0.15, Z_PAR_S + 0.04, "MRGN_DarkZinc")
    g_ext.add_box_s(22.48, 22.84, 6.87, 9.86, 0.00, Z_PAR_S - 0.16, "MRGN_RedBrick",
                    face_mats={5: "MRGN_RedBrick", 4: "MRGN_WallWhite", 0: "MRGN_DarkZinc",
                               1: "MRGN_DarkZinc", 2: "MRGN_RedBrick", 3: "MRGN_RedBrick"})
    g_trim.add_box_s(22.46, 22.86, 6.87, 9.88, Z_PAR_S - 0.15, Z_PAR_S + 0.04, "MRGN_DarkZinc")

    # --- C. CENTRAL ATRIUM RECESSED ENTRANCES & SCULPTURAL CANOPIES (Vs=9.86..14.30) ---
    add_wall_with_openings_s(
        g_ext, "U", 1.65, 1.98, 9.86, 14.30, 0.00, Z_PAR_S,
        openings=[(10.60, 13.40, 0.12, 2.75), (10.60, 13.40, 4.65, 7.65)],
        mat_ext="MRGN_MonitorMetal", mat_int="MRGN_WallWhite", mat_jamb="MRGN_AnodizedAlum", ext_side=-1,
    )
    g_trim.add_box_s(1.70, 1.90, 11.96, 12.04, 0.12, 2.75, "MRGN_AnodizedAlum")
    g_trim.add_box_s(1.72, 1.88, 10.62, 11.95, 2.35, 2.43, "MRGN_AnodizedAlum")
    g_trim.add_box_s(1.72, 1.88, 12.05, 13.38, 2.35, 2.43, "MRGN_AnodizedAlum")
    add_single_glass_s(g_glass, "U", 1.80, 10.64, 11.94, 0.20, 2.34, ext_side=-1)
    add_single_glass_s(g_glass, "U", 1.80, 12.06, 13.36, 0.20, 2.34, ext_side=-1)
    add_single_glass_s(g_glass, "U", 1.80, 10.64, 11.94, 2.44, 2.74, ext_side=-1)
    add_single_glass_s(g_glass, "U", 1.80, 12.06, 13.36, 2.44, 2.74, ext_side=-1)
    add_single_glass_s(g_glass, "U", 1.80, 10.64, 13.36, 4.66, 7.64, ext_side=-1)

    g_ext.add_box_s(22.48, 22.82, 9.89, 14.35, 7.98, Z_PAR_S, "MRGN_DarkZinc")
    for vk in (10.95, 12.10, 13.25):
        g_trim.add_box_s(22.52, 22.78, vk - 0.04, vk + 0.04, 0.12, 7.97, "MRGN_AnodizedAlum")
    v_eb = [9.90, 10.91, 12.06, 13.21, 14.31]
    for va, vb in zip(v_eb[:-1], v_eb[1:]):
        va2, vb2 = va + 0.05, vb - 0.05
        g_trim.add_box_s(22.54, 22.76, va2, vb2, 3.85, 4.18, "MRGN_AnodizedAlum")
        g_trim.add_box_s(22.54, 22.76, va2, vb2, 2.45, 2.55, "MRGN_AnodizedAlum")
        g_trim.add_box_s(22.54, 22.76, va2, vb2, 6.85, 6.95, "MRGN_AnodizedAlum")
        add_single_glass_s(g_glass, "U", 22.65, va2, vb2, 0.16, 2.44, ext_side=+1)
        add_single_glass_s(g_glass, "U", 22.65, va2, vb2, 2.56, 3.84, ext_side=+1)
        add_single_glass_s(g_glass, "U", 22.65, va2, vb2, 4.19, 6.84, ext_side=+1)
        add_single_glass_s(g_glass, "U", 22.65, va2, vb2, 6.96, 7.96, ext_side=+1)
    g_trim.add_box_s(22.80, 22.86, 11.88, 11.94, 0.90, 1.55, "MRGN_BrushedSteel")
    g_trim.add_box_s(22.80, 22.86, 12.26, 12.32, 0.90, 1.55, "MRGN_BrushedSteel")

    # Iconic Sculptural East V-Folded Butterfly Entrance Canopy
    g_trim.add_box_s(25.80, 26.14, 11.20, 11.54, 0.045, 3.64, "MRGN_BlueSteel")
    c_u0, c_u1 = 22.88, 26.55
    p_sv0 = s_to_local(c_u0, 11.37, 3.56); p_sv1 = s_to_local(c_u1, 11.37, 3.65)
    p_so1 = s_to_local(c_u1,  9.55, 4.22); p_so0 = s_to_local(c_u0,  9.55, 3.92)
    t_can = Vector((0, 0, 0.22))
    g_trim.add_quad(p_sv0, p_sv1, p_so1, p_so0, "MRGN_AnodizedAlum")
    g_trim.add_quad(p_sv0 + t_can, p_so0 + t_can, p_so1 + t_can, p_sv1 + t_can, "MRGN_DarkZinc")
    g_trim.add_quad(p_sv1, p_sv1 + t_can, p_so1 + t_can, p_so1, "MRGN_AnodizedAlum")
    g_trim.add_quad(p_so0, p_so1, p_so1 + t_can, p_so0 + t_can, "MRGN_AnodizedAlum")
    p_no1 = s_to_local(c_u1, 14.85, 4.55); p_no0 = s_to_local(c_u0, 14.85, 4.18)
    g_trim.add_quad(p_sv0, p_no0, p_no1, p_sv1, "MRGN_AnodizedAlum")
    g_trim.add_quad(p_sv0 + t_can, p_sv1 + t_can, p_no1 + t_can, p_no0 + t_can, "MRGN_DarkZinc")
    g_trim.add_quad(p_sv1, p_no1, p_no1 + t_can, p_sv1 + t_can, "MRGN_AnodizedAlum")
    g_trim.add_quad(p_no0, p_no0 + t_can, p_no1 + t_can, p_no1, "MRGN_AnodizedAlum")
    # Sleek recessed circular LED downlight pucks tucked cleanly under the canopy soffit (no hanging slab!)
    for u_dl in (23.85, 24.95):
        p_dl = s_to_local(u_dl, 12.15, 3.82)
        g_trim.add_cyl(p_dl.x, p_dl.y, 3.80, 3.83, 0.14, "MRGN_DarkZinc", segs=16)
        g_trim.add_cyl(p_dl.x, p_dl.y, 3.788, 3.802, 0.11, "MRGN_LEDWarm", segs=16)

    g_ext.add_box_s(22.48, 25.18, 14.37, 14.72, 0.00, 9.00, "MRGN_RedBrick",
                    face_mats={2: "MRGN_RedBrick", 3: "MRGN_WallWhite", 0: "MRGN_DarkZinc",
                               1: "MRGN_DarkZinc", 4: "MRGN_WallWhite", 5: "MRGN_RedBrick"})
    g_trim.add_box_s(22.46, 25.20, 14.35, 14.74, 9.01, 9.16, "MRGN_DarkZinc")
    # Recessed limestone cornerstone dedication plaque on north brick pier (schooldesigns_511as193d-1.jpg!)
    g_trim.add_box_e(0.35, 1.55, -0.03, 0.02, 0.92, 1.38, "MRGN_Limestone")

    # --- D. SIGNATURE ROOFTOP GLASS MONITOR / CLERESTORY LANTERN (Z=8.66..11.65 m) ---
    # Watertight interior drywall parapet curb sealing Z=8.06..8.64 on N & S monitor edges (West wall already reaches Z_PAR_S!)
    g_ext.add_box_s(1.99, 22.55, 9.65, 9.95, Z_F2_CL + 0.015, Z_PAR_S - 0.01, "MRGN_WallWhite",
                    face_mats={2: "MRGN_DarkZinc", 3: "MRGN_WallWhite", 0: "MRGN_CeilingWhite",
                               1: "MRGN_DarkZinc", 4: "MRGN_WallWhite", 5: "MRGN_WallWhite"})
    g_ext.add_box_s(1.99, 22.55, 13.95, 14.25, Z_F2_CL + 0.015, Z_PAR_S - 0.01, "MRGN_WallWhite",
                    face_mats={3: "MRGN_DarkZinc", 2: "MRGN_WallWhite", 0: "MRGN_CeilingWhite",
                               1: "MRGN_DarkZinc", 4: "MRGN_WallWhite", 5: "MRGN_WallWhite"})
    add_wall_with_openings_s(
        g_ext, "U", 1.65, 1.98, 9.65, 14.25, Z_PAR_S + 0.015, Z_MON_TOP - 0.16,
        openings=[(10.85, 12.25, 9.45, 10.95)],
        mat_ext="MRGN_MonitorMetal", mat_int="MRGN_WallWhite", mat_jamb="MRGN_AnodizedAlum", ext_side=-1,
    )
    add_single_glass_s(g_glass, "U", 1.80, 10.87, 12.23, 9.47, 10.93, ext_side=-1)
    g_ext.add_box_s(1.99, 8.25, 9.65, 9.95, Z_PAR_S + 0.015, Z_MON_TOP - 0.16, "MRGN_MonitorMetal",
                    face_mats={2: "MRGN_MonitorMetal", 3: "MRGN_WallWhite", 0: "MRGN_DarkZinc",
                               1: "MRGN_DarkZinc", 4: "MRGN_MonitorMetal", 5: "MRGN_MonitorMetal"})
    g_ext.add_box_s(1.99, 22.55, 13.95, 14.25, Z_PAR_S + 0.015, 11.10, "MRGN_MonitorMetal",
                    face_mats={3: "MRGN_MonitorMetal", 2: "MRGN_WallWhite", 0: "MRGN_DarkZinc",
                               1: "MRGN_DarkZinc", 4: "MRGN_MonitorMetal", 5: "MRGN_MonitorMetal"})
    n_mbays = 7
    mu0, mu1 = 8.28, 22.50
    dm = (mu1 - mu0) / n_mbays
    g_trim.add_box_s(mu0, mu1, 9.65, 9.95, Z_PAR_S + 0.015, Z_PAR_S + 0.16, "MRGN_AnodizedAlum")
    g_trim.add_box_s(mu0, mu1, 9.65, 9.95, 11.32, 11.49, "MRGN_AnodizedAlum")
    for k in range(n_mbays + 1):
        uk = mu0 + k * dm
        g_trim.add_box_s(uk - 0.045, uk + 0.045, 9.66, 9.94, Z_PAR_S + 0.168, 11.312, "MRGN_AnodizedAlum")
    for k in range(n_mbays):
        ua = mu0 + k * dm + 0.052
        ub = mu0 + (k + 1) * dm - 0.052
        add_single_glass_s(g_glass, "V", 9.80, ua, ub, Z_PAR_S + 0.17, 11.31, ext_side=-1)
    g_trim.add_box_s(22.40, 22.62, 9.96, 13.94, Z_PAR_S + 0.015, Z_PAR_S + 0.16, "MRGN_AnodizedAlum")
    g_trim.add_box_s(22.40, 22.62, 9.96, 13.94, 11.12, 11.30, "MRGN_AnodizedAlum")
    g_trim.add_box_s(22.42, 22.60, 11.20, 11.30, Z_PAR_S + 0.168, 11.112, "MRGN_AnodizedAlum")
    g_trim.add_box_s(22.42, 22.60, 12.55, 12.65, Z_PAR_S + 0.168, 11.112, "MRGN_AnodizedAlum")
    for va, vb in [(9.98, 11.19), (11.31, 12.54), (12.66, 13.92)]:
        add_single_glass_s(g_glass, "U", 22.52, va, vb, Z_PAR_S + 0.17, 11.11, ext_side=+1)
    r_p0 = s_to_local(1.58, 9.56, 11.50); r_p1 = s_to_local(22.66, 9.56, 11.50)
    r_p2 = s_to_local(22.66, 14.34, 11.12); r_p3 = s_to_local(1.58, 14.34, 11.12)
    rt = Vector((0, 0, 0.16))
    g_trim.add_quad(r_p0 + rt, r_p1 + rt, r_p2 + rt, r_p3 + rt, "MRGN_MonitorMetal")
    g_trim.add_quad(r_p0, r_p3, r_p2, r_p1, "MRGN_CeilingWhite")
    g_trim.add_quad(r_p0, r_p1, r_p1 + rt, r_p0 + rt, "MRGN_AnodizedAlum")
    g_trim.add_quad(r_p2, r_p3, r_p3 + rt, r_p2 + rt, "MRGN_AnodizedAlum")
    g_trim.add_quad(r_p3, r_p0, r_p0 + rt, r_p3 + rt, "MRGN_AnodizedAlum")
    g_trim.add_quad(r_p1, r_p2, r_p2 + rt, r_p1 + rt, "MRGN_AnodizedAlum")

    # --- E. LONG WEST SLOPED PALE-SAGE METAL WING ---
    # Watertight corner closure pier bridging West Atrium wall (v=14.30) to West sloped wall (y=-14.66), z=0.015 avoids grade SAT
    g_ext.add_box_world(-11.74, -11.42, -14.82, -14.68, 0.015, 8.25, "MRGN_SageMetal",
                        face_mats={4: "MRGN_SageMetal", 5: "MRGN_WallWhite", 2: "MRGN_SageMetal",
                                   3: "MRGN_WallWhite", 0: "MRGN_DarkZinc", 1: "MRGN_DarkZinc"})
    w_openings = [
        (-13.45, -12.55, 4.95, 6.95),
        (-8.65, -7.85, 0.85, 3.15), (-8.65, -7.85, 4.95, 7.05),
        (-1.00, -0.20, 0.85, 3.15), (-1.00, -0.20, 4.95, 7.05),
        ( 6.60,  7.40, 0.85, 3.15), ( 6.60,  7.40, 4.95, 7.05),
        (14.00, 15.80, 1.00, 3.45), (14.00, 15.80, 5.00, 7.30),
        (19.00, 20.80, 1.00, 3.45), (19.00, 20.80, 5.00, 7.30),
    ]
    add_wall_with_openings_world(
        g_ext, "X", -11.74, -11.40, -14.66, 25.20, 0.00, 8.25,
        openings=w_openings, mat_ext="MRGN_SageMetal", mat_int="MRGN_WallWhite",
        mat_jamb="MRGN_AnodizedAlum", ext_side=-1,
    )
    y_ws, y_wn = -14.66, 25.20
    z_ws, z_wn = 10.65, 8.35
    g_ext.add_quad(Vector((-11.74, y_wn, 8.26)), Vector((-11.74, y_ws, 8.26)),
                   Vector((-11.74, y_ws, z_ws)), Vector((-11.74, y_wn, z_wn)), "MRGN_SageMetal")
    g_ext.add_quad(Vector((-11.40, y_ws, 8.26)), Vector((-11.40, y_wn, 8.26)),
                   Vector((-11.40, y_wn, z_wn)), Vector((-11.40, y_ws, z_ws)), "MRGN_DarkZinc")
    g_trim.add_quad(Vector((-11.78, y_ws, z_ws)), Vector((-11.38, y_ws, z_ws)),
                    Vector((-11.38, y_wn, z_wn)), Vector((-11.78, y_wn, z_wn)), "MRGN_AnodizedAlum")
    g_ext.add_quad(Vector((-11.74, y_ws, 8.26)), Vector((-11.40, y_ws, 8.26)),
                   Vector((-11.40, y_ws, z_ws)), Vector((-11.74, y_ws, z_ws)), "MRGN_SageMetal")
    g_ext.add_quad(Vector((-11.40, y_wn, 8.26)), Vector((-11.74, y_wn, 8.26)),
                   Vector((-11.74, y_wn, z_wn)), Vector((-11.40, y_wn, z_wn)), "MRGN_SageMetal")

    bay_spans = [(-9.45, -4.57), (-1.80, 3.08), (5.80, 10.68)]
    for (wy0, wy1, wz0, wz1) in w_openings:
        in_bay = any(by0 <= 0.5 * (wy0 + wy1) <= by1 for by0, by1 in bay_spans)
        x_gl = -12.18 if in_bay else -11.58
        g_trim.add_box_world(x_gl - 0.06, x_gl + 0.06, wy0 + 0.01, wy1 - 0.01, wz0 + 0.008, wz0 + 0.045, "MRGN_AnodizedAlum")
        g_trim.add_box_world(x_gl - 0.06, x_gl + 0.06, wy0 + 0.01, wy1 - 0.01, wz1 - 0.045, wz1 - 0.008, "MRGN_AnodizedAlum")
        g_trim.add_box_world(x_gl - 0.06, x_gl + 0.06, wy0 + 0.008, wy0 + 0.048, wz0 + 0.048, wz1 - 0.048, "MRGN_AnodizedAlum")
        g_trim.add_box_world(x_gl - 0.06, x_gl + 0.06, wy1 - 0.048, wy1 - 0.008, wz0 + 0.048, wz1 - 0.048, "MRGN_AnodizedAlum")
        if (wy1 - wy0) > 1.3:
            ym = 0.5 * (wy0 + wy1)
            g_trim.add_box_world(x_gl - 0.05, x_gl + 0.05, ym - 0.025, ym + 0.025, wz0 + 0.048, wz1 - 0.048, "MRGN_AnodizedAlum")
            add_single_glass_world(g_glass, "X", x_gl, wy0 + 0.052, ym - 0.030, wz0 + 0.050, wz1 - 0.050, ext_side=-1)
            add_single_glass_world(g_glass, "X", x_gl, ym + 0.030, wy1 - 0.052, wz0 + 0.050, wz1 - 0.050, ext_side=-1)
        else:
            add_single_glass_world(g_glass, "X", x_gl, wy0 + 0.052, wy1 - 0.052, wz0 + 0.050, wz1 - 0.050, ext_side=-1)

    for (by0, by1) in bay_spans:
        w_y0, w_y1 = by0 + 0.80, by0 + 1.60
        add_wall_with_openings_world(
            g_ext, "X", -12.35, -11.76, by0, by1, 0.00, 7.62,
            openings=[(w_y0, w_y1, 0.85, 3.15), (w_y0, w_y1, 4.95, 7.05)],
            mat_ext="MRGN_TaupePanel", mat_int="MRGN_WallWhite", mat_jamb="MRGN_DarkZinc", ext_side=-1,
        )
        g_trim.add_box_world(-12.46, -11.76, by1 + 0.012, by1 + 0.16, 0.00, 7.72, "MRGN_DarkZinc")
        g_trim.add_box_world(-12.38, -11.76, by0 - 0.02, by1 + 0.01, 7.628, 7.74, "MRGN_AnodizedAlum")

    g_trim.add_box_world(-14.35, -11.76, -15.85, -11.40, 3.82, 4.14, "MRGN_TaupePanel",
                         face_mats={0: "MRGN_AnodizedAlum", 1: "MRGN_DarkZinc", 2: "MRGN_TaupePanel",
                                    3: "MRGN_TaupePanel", 4: "MRGN_TaupePanel", 5: "MRGN_TaupePanel"})
    g_trim.add_cyl(-13.85, -15.35, 0.045, 3.81, 0.11, "MRGN_DarkZinc", segs=20)
    g_trim.add_box_world(-13.80, -12.30, -14.80, -12.40, 3.775, 3.81, "MRGN_LEDWarm")

    g_ext.add_box_world(-11.74, -11.40, 25.215, 29.18, 0.00, 8.25, "MRGN_RedBrick",
                        face_mats={4: "MRGN_RedBrick", 5: "MRGN_WallWhite", 0: "MRGN_DarkZinc",
                                   1: "MRGN_DarkZinc", 2: "MRGN_RedBrick", 3: "MRGN_RedBrick"})
    g_trim.add_box_world(-11.78, -11.36, 25.215, 29.20, 8.26, 8.42, "MRGN_DarkZinc")

    # --- F. LONG EAST PURDUE RED-BRICK WING (v8 -> v7, s=0..40.25 m) ---
    # Continuous 2-story ribbon window openings so dark-grey spandrel band shows cleanly (per schooldesigns_511as193b-1.jpg!)
    e_openings = [
        ( 2.40,  4.20, 0.90, 3.45), ( 2.40,  4.20, 4.95, 7.45),
        ( 6.40, 22.60, 0.70, 7.65),
        (25.20, 34.20, 0.70, 7.65),
        (36.40, 38.00, 4.95, 7.25),
    ]
    add_wall_with_openings_e(
        g_ext, 0.00, 0.36, 0.00, LEN_E, 0.00, lambda s: z_east_parapet(s) - 0.16,
        openings=e_openings, mat_ext="MRGN_RedBrick", mat_int="MRGN_WallWhite", mat_jamb="MRGN_DarkZinc",
    )
    e_p0 = e_to_local(0.0, 0.38, z_east_parapet(0.0) - 0.15)
    e_p1 = e_to_local(0.0, -0.02, z_east_parapet(0.0) - 0.15)
    e_p2 = e_to_local(LEN_E, -0.02, z_east_parapet(LEN_E) - 0.15)
    e_p3 = e_to_local(LEN_E, 0.38, z_east_parapet(LEN_E) - 0.15)
    et = Vector((0, 0, 0.19))
    g_trim.add_quad(e_p1, e_p2, e_p2 + et, e_p1 + et, "MRGN_DarkZinc")
    g_trim.add_quad(e_p0 + et, e_p1 + et, e_p2 + et, e_p3 + et, "MRGN_DarkZinc")
    g_trim.add_quad(e_p3, e_p0, e_p0 + et, e_p3 + et, "MRGN_DarkZinc")

    for rs0, rs1, nbays in [(6.40, 22.60, 6), (25.20, 34.20, 3)]:
        dw_e = (rs1 - rs0) / nbays
        for k in range(nbays + 1):
            sk = rs0 + k * dw_e
            g_trim.add_box_e(sk - 0.04, sk + 0.04, 0.04, 0.24, 0.70, 7.65, "MRGN_AnodizedAlum")
        for k in range(nbays):
            sa = rs0 + k * dw_e + 0.048
            sb = rs0 + (k + 1) * dw_e - 0.048
            g_trim.add_box_e(sa, sb, 0.08, 0.18, 3.96, 4.84, "MRGN_Spandrel")
            g_trim.add_box_e(sa, sb, 0.06, 0.20, 3.12, 3.19, "MRGN_AnodizedAlum")
            g_trim.add_box_e(sa, sb, 0.06, 0.20, 6.82, 6.89, "MRGN_AnodizedAlum")
            add_single_glass_e(g_glass, 0.16, sa, sb, 0.72, 3.11)
            add_single_glass_e(g_glass, 0.16, sa, sb, 3.20, 3.94)
            add_single_glass_e(g_glass, 0.16, sa, sb, 4.86, 6.81)
            add_single_glass_e(g_glass, 0.16, sa, sb, 6.90, 7.64)
    for (es0, es1, ez0, ez1) in [(2.40, 4.20, 0.90, 3.45), (2.40, 4.20, 4.95, 7.45), (36.40, 38.00, 4.95, 7.25)]:
        add_single_glass_e(g_glass, 0.18, es0 + 0.04, es1 - 0.04, ez0 + 0.045, ez1 - 0.045)
        g_trim.add_box_e(es0 + 0.01, es1 - 0.01, 0.04, 0.26, ez0 + 0.008, ez0 + 0.04, "MRGN_AnodizedAlum")
        g_trim.add_box_e(es0 + 0.01, es1 - 0.01, 0.04, 0.26, ez1 - 0.04, ez1 - 0.008, "MRGN_AnodizedAlum")

    # --- G. NORTH STEPPED END ELEVATION (GIS v0..v7) ---
    n_openings = [
        (-8.80, -6.80, 1.00, 3.30), (-8.80, -6.80, 5.00, 7.20),
        (-3.20, -1.20, 0.12, 2.50),
        ( 1.20,  3.20, 1.00, 3.30), ( 1.20,  3.20, 5.00, 7.20),
    ]
    add_wall_with_openings_world(
        g_ext, "Y", 28.82, 29.18, -11.39, 5.10, 0.00, 8.25,
        openings=n_openings, mat_ext="MRGN_RedBrick", mat_int="MRGN_WallWhite",
        mat_jamb="MRGN_DarkZinc", ext_side=+1,
    )
    g_trim.add_box_world(-11.35, 5.14, 28.80, 29.22, 8.26, 8.42, "MRGN_DarkZinc")
    for (nx0, nx1, nz0, nz1) in n_openings:
        # Crisp anodized aluminum perimeter frame + center divider for all North windows & service double door!
        g_trim.add_box_world(nx0 + 0.01, nx1 - 0.01, 28.92, 29.08, nz0 + 0.008, nz0 + 0.055, "MRGN_AnodizedAlum")
        g_trim.add_box_world(nx0 + 0.01, nx1 - 0.01, 28.92, 29.08, nz1 - 0.055, nz1 - 0.008, "MRGN_AnodizedAlum")
        g_trim.add_box_world(nx0 + 0.008, nx0 + 0.058, 28.92, 29.08, nz0 + 0.058, nz1 - 0.058, "MRGN_AnodizedAlum")
        g_trim.add_box_world(nx1 - 0.058, nx1 - 0.008, 28.92, 29.08, nz0 + 0.058, nz1 - 0.058, "MRGN_AnodizedAlum")
        xm = 0.5 * (nx0 + nx1)
        g_trim.add_box_world(xm - 0.028, xm + 0.028, 28.93, 29.07, nz0 + 0.058, nz1 - 0.058, "MRGN_AnodizedAlum")
        if nz0 < 0.5:
            # Double service entry door w/ kickplates, transom bar & brushed-steel pulls
            g_trim.add_box_world(nx0 + 0.062, xm - 0.032, 28.95, 29.05, nz0 + 0.058, nz0 + 0.34, "MRGN_DarkZinc")
            g_trim.add_box_world(xm + 0.032, nx1 - 0.062, 28.95, 29.05, nz0 + 0.058, nz0 + 0.34, "MRGN_DarkZinc")
            g_trim.add_box_world(nx0 + 0.062, xm - 0.032, 28.94, 29.06, 2.12, 2.18, "MRGN_AnodizedAlum")
            g_trim.add_box_world(xm + 0.032, nx1 - 0.062, 28.94, 29.06, 2.12, 2.18, "MRGN_AnodizedAlum")
            add_single_glass_world(g_glass, "Y", 29.00, nx0 + 0.064, xm - 0.034, nz0 + 0.35, 2.11, ext_side=+1)
            add_single_glass_world(g_glass, "Y", 29.00, xm + 0.034, nx1 - 0.064, nz0 + 0.35, 2.11, ext_side=+1)
            add_single_glass_world(g_glass, "Y", 29.00, nx0 + 0.064, xm - 0.034, 2.19, nz1 - 0.06, ext_side=+1)
            add_single_glass_world(g_glass, "Y", 29.00, xm + 0.034, nx1 - 0.064, 2.19, nz1 - 0.06, ext_side=+1)
            g_trim.add_box_world(xm - 0.14, xm - 0.10, 29.10, 29.15, 0.96, 1.48, "MRGN_BrushedSteel")
            g_trim.add_box_world(xm + 0.10, xm + 0.14, 29.10, 29.15, 0.96, 1.48, "MRGN_BrushedSteel")
        else:
            add_single_glass_world(g_glass, "Y", 29.00, nx0 + 0.062, xm - 0.032, nz0 + 0.060, nz1 - 0.060, ext_side=+1)
            add_single_glass_world(g_glass, "Y", 29.00, xm + 0.032, nx1 - 0.062, nz0 + 0.060, nz1 - 0.060, ext_side=+1)
    g_trim.add_box_world(-3.55, -0.85, 29.20, 30.35, 2.68, 2.86, "MRGN_DarkZinc")
    g_trim.add_cyl(-3.65, 29.65, 0.038, 0.98, 0.08, "MRGN_DarkZinc", segs=16)
    g_trim.add_cyl(-0.75, 29.65, 0.038, 0.98, 0.08, "MRGN_DarkZinc", segs=16)
    g_ext.add_box_world(5.11, 5.46, 24.48, 29.18, 0.00, 8.25, "MRGN_RedBrick",
                        face_mats={5: "MRGN_RedBrick", 4: "MRGN_WallWhite", 0: "MRGN_DarkZinc",
                                   1: "MRGN_DarkZinc", 2: "MRGN_RedBrick", 3: "MRGN_RedBrick"})
    g_trim.add_box_world(5.15, 5.50, 24.46, 29.20, 8.26, 8.42, "MRGN_DarkZinc")
    g_ext.add_box_world(5.47, 7.26, 24.48, 24.84, 0.00, 8.25, "MRGN_RedBrick",
                        face_mats={3: "MRGN_RedBrick", 2: "MRGN_WallWhite", 0: "MRGN_DarkZinc",
                                   1: "MRGN_DarkZinc", 4: "MRGN_RedBrick", 5: "MRGN_RedBrick"})
    g_trim.add_box_world(5.51, 7.26, 24.46, 24.86, 8.26, 8.42, "MRGN_DarkZinc")

    # --- H. ROOF DECKS, SLOPED WEST MECHANICAL ROOF & LOW-PROFILE ROOF DETAILS (ESRI AERIAL!) ---
    g_ext.add_box_s(0.36, 23.18, 0.36, 9.50, Z_F2_CL + 0.015, Z_RF_S, "MRGN_RoofMembrane",
                    face_mats={1: "MRGN_RoofMembrane", 0: "MRGN_CeilingWhite", 2: "MRGN_DarkZinc",
                               3: "MRGN_DarkZinc", 4: "MRGN_DarkZinc", 5: "MRGN_DarkZinc"})
    p_nw_rf = s_to_local(1.85, 14.74, 0.0)
    p_ne_rf = s_to_local(25.10, 14.74, 0.0)
    north_roof_ring = [
        (p_nw_rf.x, p_nw_rf.y),
        (p_ne_rf.x, p_ne_rf.y),
        (7.24,      24.46),
        (5.09,      24.46),
        (5.08,      28.80),
        (-11.38,    28.80),
    ]
    g_ext.add_prism_xy(north_roof_ring, Z_F2_CL + 0.015, Z_RF_S, "MRGN_RoofMembrane",
                       top_mat="MRGN_RoofMembrane", bot_mat="MRGN_CeilingWhite", side_mat="MRGN_DarkZinc")
    g_ext.add_box_s(1.99, 22.46, 14.26, 14.68, Z_F2_CL + 0.015, Z_RF_S, "MRGN_RoofMembrane",
                    face_mats={1: "MRGN_RoofMembrane", 0: "MRGN_CeilingWhite", 2: "MRGN_DarkZinc",
                               3: "MRGN_DarkZinc", 4: "MRGN_DarkZinc", 5: "MRGN_DarkZinc"})

    # Clean Sloped Light-Grey West Wing Roof Volume (angled south edge strictly north of monitor wall v=14.25!)
    x_wr0, x_wr1 = -11.38, 0.85
    y_wr0_w, y_wr0_e = -14.62, -13.10
    y_wr1 = 25.15
    z_wr_s_w, z_wr_s_e = 10.60, 10.52
    z_wr_n = 8.38
    z_wr_b = Z_RF_S + 0.02
    g_ext.add_quad(Vector((x_wr0, y_wr0_w, z_wr_s_w)), Vector((x_wr1, y_wr0_e, z_wr_s_e)),
                   Vector((x_wr1, y_wr1, z_wr_n)), Vector((x_wr0, y_wr1, z_wr_n)), "MRGN_RoofMembrane")
    # East vertical return of sloped west attic (sage panel step-down to east flat roof)
    g_ext.add_quad(Vector((x_wr1, y_wr0_e, z_wr_b)), Vector((x_wr1, y_wr1, z_wr_b)),
                   Vector((x_wr1, y_wr1, z_wr_n)), Vector((x_wr1, y_wr0_e, z_wr_s_e)), "MRGN_SageMetal")
    # South vertical gable end strictly behind monitor north wall (never pokes into atrium!)
    g_ext.add_quad(Vector((x_wr0, y_wr0_w, z_wr_b)), Vector((x_wr1, y_wr0_e, z_wr_b)),
                   Vector((x_wr1, y_wr0_e, z_wr_s_e)), Vector((x_wr0, y_wr0_w, z_wr_s_w)), "MRGN_SageMetal")
    # Coping trim along east edge of sloped west roof
    g_trim.add_quad(Vector((x_wr1 - 0.14, y_wr0_e, z_wr_s_e + 0.02)), Vector((x_wr1 + 0.04, y_wr0_e, z_wr_s_e + 0.02)),
                    Vector((x_wr1 + 0.04, y_wr1, z_wr_n + 0.02)), Vector((x_wr1 - 0.14, y_wr1, z_wr_n + 0.02)), "MRGN_AnodizedAlum")
    # Low-profile rooftop access hatch & exhaust vents on flat north/east roof (per Esri aerial)
    g_trim.add_box_world(-4.50, -3.10, 25.80, 27.00, Z_RF_S + 0.02, 8.86, "MRGN_DarkZinc")
    for vx, vy in [(3.8, 2.5), (3.2, 11.5), (2.6, 19.5)]:
        g_trim.add_cyl(vx, vy, Z_RF_S + 0.02, 8.82, 0.28, "MRGN_BrushedSteel", segs=18)
        g_trim.add_cyl(vx, vy, 8.83, 8.92, 0.36, "MRGN_HVACGray", segs=18)


# ==============================================================================
# 5. INTERIOR STRUCTURE: FLOORS, PARTITIONS, ATRIUM STAIR & MEZZANINE BRIDGE
# ==============================================================================
def build_interior_structure(g_int: MeshGroup, g_glass_int: MeshGroup, g_trim: MeshGroup):
    # Cleanly inset 1F Terrazzo slabs (bottom z=0.015 > 0.00, never overlapping exterior walls!)
    g_int.add_box_s(0.36, 23.18, 0.36, 6.48, 0.015, Z_F1, "MRGN_Terrazzo")
    g_int.add_box_s(0.36, 22.46, 6.49, 9.84, 0.015, Z_F1, "MRGN_Terrazzo")
    g_int.add_box_s(2.00, 22.46, 9.85, 14.34, 0.015, Z_F1, "MRGN_Terrazzo")
    g_int.add_box_s(16.64, 23.08, 0.44, 9.30, Z_F1 + 0.010, Z_F1 + 0.024, "MRGN_OakWood")

    p_nw_seam = s_to_local(1.98, 14.38, 0.0)
    p_ne_seam = s_to_local(25.10, 14.38, 0.0)
    f1_north_ring = [
        (p_nw_seam.x, p_nw_seam.y),
        (p_ne_seam.x, p_ne_seam.y),
        (7.24,   24.46),
        (5.09,   24.46),
        (5.08,   28.80),
        (-11.38, 28.80),
    ]
    g_int.add_prism_xy(f1_north_ring, 0.015, Z_F1, "MRGN_Terrazzo")
    g_int.add_box_world(-11.32, 1.12, 5.80, 17.90, Z_F1 + 0.010, Z_F1 + 0.024, "MRGN_OakWood")
    g_int.add_box_world(-11.32, 0.78, 18.28, 28.70, Z_F1 + 0.010, Z_F1 + 0.024, "MRGN_RestroomTile")

    # 2F Floor Slabs & Crisp White-Fascia Atrium Mezzanine Bridge (matches purdue_interior_2006.jpg!)
    g_int.add_box_s(0.36, 23.18, 0.36, 6.48, Z_F1_CL + 0.015, Z_F2, "MRGN_OakWood",
                    face_mats={1: "MRGN_OakWood", 0: "MRGN_CeilingWhite", 2: "MRGN_WallWhite",
                               3: "MRGN_WallWhite", 4: "MRGN_WallWhite", 5: "MRGN_WallWhite"})
    g_int.add_box_s(0.36, 22.46, 6.49, 9.48, Z_F1_CL + 0.015, Z_F2, "MRGN_OakWood",
                    face_mats={1: "MRGN_OakWood", 0: "MRGN_CeilingWhite", 2: "MRGN_WallWhite",
                               3: "MRGN_WallWhite", 4: "MRGN_WallWhite", 5: "MRGN_WallWhite"})
    g_int.add_box_s(2.00, 22.44, 11.12, 13.18, Z_F2 - 0.34, Z_F2, "MRGN_OakWood",
                    face_mats={1: "MRGN_OakWood", 0: "MRGN_CeilingWhite", 2: "MRGN_WallWhite",
                               3: "MRGN_WallWhite", 4: "MRGN_WallWhite", 5: "MRGN_WallWhite"})
    g_int.add_box_s(2.00, 6.40, 9.50, 11.10, Z_F2 - 0.34, Z_F2, "MRGN_OakWood",
                    face_mats={1: "MRGN_OakWood", 0: "MRGN_CeilingWhite", 2: "MRGN_WallWhite",
                               3: "MRGN_WallWhite", 4: "MRGN_WallWhite", 5: "MRGN_WallWhite"})
    g_int.add_box_s(17.40, 22.44, 9.50, 11.10, Z_F2 - 0.34, Z_F2, "MRGN_OakWood",
                    face_mats={1: "MRGN_OakWood", 0: "MRGN_CeilingWhite", 2: "MRGN_WallWhite",
                               3: "MRGN_WallWhite", 4: "MRGN_WallWhite", 5: "MRGN_WallWhite"})
    g_int.add_box_s(15.20, 22.44, 13.20, 14.34, Z_F2 - 0.34, Z_F2, "MRGN_OakWood",
                    face_mats={1: "MRGN_OakWood", 0: "MRGN_CeilingWhite", 2: "MRGN_WallWhite",
                               3: "MRGN_WallWhite", 4: "MRGN_WallWhite", 5: "MRGN_WallWhite"})

    # Atrium Mezzanine Balustrades
    g_trim.add_box_s(6.44, 17.36, 11.14, 11.20, Z_F2 + 0.01, Z_F2 + 0.07, "MRGN_BrushedSteel")
    g_trim.add_box_s(6.44, 17.36, 11.14, 11.20, Z_F2 + 1.02, Z_F2 + 1.08, "MRGN_OakWood")
    for k in range(7):
        uk = 6.48 + k * (10.84 / 6.0)
        g_trim.add_box_s(uk - 0.025, uk + 0.025, 11.14, 11.20, Z_F2 + 0.078, Z_F2 + 1.012, "MRGN_BrushedSteel")
        if k < 6:
            ub = 6.48 + (k + 1) * (10.84 / 6.0)
            g_glass_int.add_quad(
                s_to_local(uk + 0.03, 11.17, Z_F2 + 0.08), s_to_local(ub - 0.03, 11.17, Z_F2 + 0.08),
                s_to_local(ub - 0.03, 11.17, Z_F2 + 1.01), s_to_local(uk + 0.03, 11.17, Z_F2 + 1.01),
                "MRGN_Glass_Int",
            )
    g_trim.add_box_s(2.05, 15.15, 13.10, 13.16, Z_F2 + 0.01, Z_F2 + 0.07, "MRGN_BrushedSteel")
    g_trim.add_box_s(2.05, 15.15, 13.10, 13.16, Z_F2 + 1.02, Z_F2 + 1.08, "MRGN_OakWood")
    for k in range(8):
        uk = 2.09 + k * (13.02 / 7.0)
        g_trim.add_box_s(uk - 0.025, uk + 0.025, 13.10, 13.16, Z_F2 + 0.078, Z_F2 + 1.012, "MRGN_BrushedSteel")
        if k < 7:
            ub = 2.09 + (k + 1) * (13.02 / 7.0)
            g_glass_int.add_quad(
                s_to_local(uk + 0.03, 13.13, Z_F2 + 0.08), s_to_local(ub - 0.03, 13.13, Z_F2 + 0.08),
                s_to_local(ub - 0.03, 13.13, Z_F2 + 1.01), s_to_local(uk + 0.03, 13.13, Z_F2 + 1.01),
                "MRGN_Glass_Int",
            )

    p_e_in_s = e_to_local(3.40, 0.40, 0.0)
    p_e_in_n = e_to_local(LEN_E - 0.25, 0.40, 0.0)
    f2_east_ring = [
        ( 1.32, p_ne_seam.y + 0.02),
        (p_e_in_s.x, p_e_in_s.y),
        (p_e_in_n.x, p_e_in_n.y),
        ( 5.09, 24.46),
        ( 5.08, 28.80),
        ( 1.32, 28.80),
    ]
    g_int.add_prism_xy(f2_east_ring, Z_F1_CL + 0.015, Z_F2, "MRGN_CarpetSlate",
                       top_mat="MRGN_CarpetSlate", bot_mat="MRGN_CeilingWhite", side_mat="MRGN_WallWhite")
    g_int.add_box_world(-11.36, 1.28, 5.58, 28.80, Z_F1_CL + 0.015, Z_F2, "MRGN_CarpetSlate",
                        face_mats={1: "MRGN_CarpetSlate", 0: "MRGN_CeilingWhite", 2: "MRGN_WallWhite",
                                   3: "MRGN_WallWhite", 4: "MRGN_WallWhite", 5: "MRGN_WallWhite"})
    g_int.add_box_world(-11.30, 0.78, 18.28, 28.70, Z_F2 + 0.010, Z_F2 + 0.024, "MRGN_RestroomTile")

    # Monumental Steel-and-Oak Atrium Feature Staircase
    n_steps = 22
    u_st_top, u_st_bot = 6.45, 13.45
    v_st0, v_st1 = 9.65, 11.05
    du = (u_st_bot - u_st_top) / n_steps
    dz = (Z_F2 - Z_F1) / n_steps
    for vs_str in (v_st0 + 0.08, v_st1 - 0.16):
        p_t0 = s_to_local(u_st_top, vs_str, Z_F2 - 0.28)
        p_b0 = s_to_local(u_st_bot, vs_str, Z_F1 + 0.01)
        p_t1 = s_to_local(u_st_top, vs_str, Z_F2 - 0.08)
        p_b1 = s_to_local(u_st_bot, vs_str, Z_F1 + 0.24)
        v_off = Vector((-SIN_S * 0.08, COS_S * 0.08, 0.0))
        g_trim.add_quad(p_b0, p_t0, p_t1, p_b1, "MRGN_BlueSteel")
        g_trim.add_quad(p_t0 + v_off, p_b0 + v_off, p_b1 + v_off, p_t1 + v_off, "MRGN_BlueSteel")
        g_trim.add_quad(p_b1, p_t1, p_t1 + v_off, p_b1 + v_off, "MRGN_BlueSteel")
        g_trim.add_quad(p_t0, p_b0, p_b0 + v_off, p_t0 + v_off, "MRGN_BlueSteel")
    for i in range(n_steps):
        ua = u_st_top + i * du + 0.010
        ub = ua + du - 0.020
        zt = Z_F2 - i * dz
        g_int.add_box_s(ua, ub, v_st0, v_st1, zt - 0.072, zt, "MRGN_OakWood")
    h_t0 = s_to_local(u_st_top, 11.02, Z_F2 + 1.02); h_b0 = s_to_local(u_st_bot, 11.02, Z_F1 + 1.02)
    h_t1 = s_to_local(u_st_top, 11.02, Z_F2 + 1.08); h_b1 = s_to_local(u_st_bot, 11.02, Z_F1 + 1.08)
    hv = Vector((-SIN_S * 0.05, COS_S * 0.05, 0.0))
    g_trim.add_quad(h_b0, h_t0, h_t1, h_b1, "MRGN_OakWood")
    g_trim.add_quad(h_t0 + hv, h_b0 + hv, h_b1 + hv, h_t1 + hv, "MRGN_OakWood")
    g_trim.add_quad(h_b1, h_t1, h_t1 + hv, h_b1 + hv, "MRGN_OakWood")
    for i in (0, 5, 11, 16, 21):
        ui = u_st_top + (i + 0.5) * du
        zi = Z_F2 - i * dz
        g_trim.add_box_s(ui - 0.024, ui + 0.024, 11.00, 11.05, zi + 0.008, zi + 1.01, "MRGN_BrushedSteel")
    g_glass_int.add_quad(
        s_to_local(u_st_bot - 0.15, 11.03, Z_F1 + 0.25),
        s_to_local(u_st_top + 0.15, 11.03, Z_F2 + 0.08),
        s_to_local(u_st_top + 0.15, 11.03, Z_F2 + 0.99),
        s_to_local(u_st_bot - 0.15, 11.03, Z_F1 + 0.99),
        "MRGN_Glass_Int",
    )

    # Interior Partitions
    for z_fl, z_cl in [(Z_F1, Z_F1_CL), (Z_F2, Z_F2_CL)]:
        add_wall_with_openings_s(
            g_int, "U", 16.45, 16.60, 0.38, 9.46, z_fl + 0.028, z_cl - 0.015,
            openings=[(1.60, 5.80, z_fl + 0.85, z_cl - 0.50), (6.50, 7.80, z_fl + 0.028, z_fl + 2.35)],
            mat_ext="MRGN_WallWhite", mat_int="MRGN_WallWhite", mat_jamb="MRGN_AnodizedAlum",
        )
        g_glass_int.add_quad(
            s_to_local(16.52, 1.64, z_fl + 0.87), s_to_local(16.52, 5.76, z_fl + 0.87),
            s_to_local(16.52, 5.76, z_cl - 0.52), s_to_local(16.52, 1.64, z_cl - 0.52), "MRGN_Glass_Int",
        )
        add_wall_with_openings_s(
            g_int, "V", 9.34, 9.48, 16.62, 22.44, z_fl + 0.028, z_cl - 0.015,
            openings=[(17.80, 21.20, z_fl + 0.90, z_cl - 0.50)],
            mat_ext="MRGN_WallWhite", mat_int="MRGN_WallWhite", mat_jamb="MRGN_AnodizedAlum",
        )
        g_glass_int.add_quad(
            s_to_local(17.84, 9.41, z_fl + 0.92), s_to_local(21.16, 9.41, z_fl + 0.92),
            s_to_local(21.16, 9.41, z_cl - 0.52), s_to_local(17.84, 9.41, z_cl - 0.52), "MRGN_Glass_Int",
        )

    add_wall_with_openings_world(
        g_int, "Y", -12.80, -12.64, -11.35, 1.28, Z_F1 + 0.015, Z_F2_CL - 0.015,
        openings=[(-1.80, 0.20, Z_F1 + 0.015, Z_F1 + 2.45)],
        mat_ext="MRGN_WallWarmGray", mat_int="MRGN_WallAccent", mat_jamb="MRGN_Walnut", ext_side=-1,
    )
    for k in range(28):
        xk = -10.80 + k * 0.30
        if -5.55 <= xk <= -3.75:
            continue
        g_int.add_box_world(xk - 0.035, xk + 0.035, -12.89, -12.815, Z_F1 + 0.25, Z_F2_CL - 0.35, "MRGN_OakWood")

    add_wall_with_openings_world(
        g_int, "X", 1.15, 1.29, -12.62, 5.55, Z_F1 + 0.015, Z_F2_CL - 0.015,
        openings=[(-9.80, -8.20, Z_F1 + 0.015, Z_F1 + 2.35), (2.20, 3.80, Z_F1 + 1.05, Z_F1 + 3.35)],
        mat_ext="MRGN_WallWhite", mat_int="MRGN_WallWarmGray", mat_jamb="MRGN_Walnut", ext_side=+1,
    )
    g_int.add_box_world(-11.35, 1.13, 5.42, 5.56, Z_F1 + 0.015, Z_F2_CL - 0.015, "MRGN_WallWarmGray")

    for z_fl, z_cl in [(Z_F1, Z_F1_CL), (Z_F2, Z_F2_CL)]:
        add_wall_with_openings_world(
            g_int, "X", 1.15, 1.29, 5.58, 18.08, z_fl + 0.028, z_cl - 0.015,
            openings=[(7.00, 11.40, z_fl + 0.85, z_cl - 0.50), (12.40, 14.00, z_fl + 0.028, z_fl + 2.35),
                      (14.80, 17.40, z_fl + 0.85, z_cl - 0.50)],
            mat_ext="MRGN_WallWhite", mat_int="MRGN_WallWhite", mat_jamb="MRGN_AnodizedAlum",
        )
        for ya, yb in [(7.04, 11.36), (14.84, 17.36)]:
            g_glass_int.add_quad(Vector((1.22, ya, z_fl + 0.87)), Vector((1.22, yb, z_fl + 0.87)),
                                 Vector((1.22, yb, z_cl - 0.52)), Vector((1.22, ya, z_cl - 0.52)), "MRGN_Glass_Int")

    for z_fl, z_cl in [(Z_F1, Z_F1_CL), (Z_F2, Z_F2_CL)]:
        add_wall_with_openings_world(
            g_int, "Y", 18.10, 18.24, -11.35, 3.40, z_fl + 0.028, z_cl - 0.015,
            openings=[(-7.20, -6.10, z_fl + 0.028, z_fl + 2.30), (-1.40, -0.30, z_fl + 0.028, z_fl + 2.30),
                      (1.80, 3.00, z_fl + 0.028, z_fl + 2.30)],
            mat_ext="MRGN_WallWhite", mat_int="MRGN_WallWhite", mat_jamb="MRGN_Walnut",
        )
        g_int.add_box_world(-4.80, -4.66, 18.26, 28.75, z_fl + 0.028, z_cl - 0.015, "MRGN_WallWhite")
        g_int.add_box_world(0.80, 0.94, 18.26, 28.75, z_fl + 0.028, z_cl - 0.015, "MRGN_WallWhite")

    for z_fl, z_cl in [(Z_F1, Z_F1_CL), (Z_F2, Z_F2_CL)]:
        suite_bounds = [4.0, 10.2, 16.4, 22.6, 28.8, 34.8]
        for sa, sb in zip(suite_bounds[:-1], suite_bounds[1:]):
            g_int.add_box_e(sa - 0.06, sa + 0.06, 0.38, 4.64, z_fl + 0.015, z_cl - 0.015, "MRGN_WallWhite")
            g_trim.add_box_e(sa + 0.08, sb - 0.08, 4.66, 4.78, z_cl - 0.45, z_cl - 0.015, "MRGN_AnodizedAlum")
            g_trim.add_box_e(sa + 1.46, sb - 0.08, 4.66, 4.78, z_fl + 0.015, z_fl + 0.85, "MRGN_WallWhite")
            g_trim.add_box_e(sa + 1.38, sa + 1.45, 4.66, 4.78, z_fl + 0.015, z_cl - 0.46, "MRGN_AnodizedAlum")
            g_glass_int.add_quad(
                e_to_local(sa + 1.48, 4.72, z_fl + 0.86), e_to_local(sb - 0.10, 4.72, z_fl + 0.86),
                e_to_local(sb - 0.10, 4.72, z_cl - 0.46), e_to_local(sa + 1.48, 4.72, z_cl - 0.46), "MRGN_Glass_Int",
            )
        g_int.add_box_e(34.74, 34.86, 0.38, 4.64, z_fl + 0.015, z_cl - 0.015, "MRGN_WallWhite")

    g_trim.add_box_s(17.50, 23.10, 0.37, 0.40, Z_F1 + 0.028, Z_F1 + 0.15, "MRGN_Baseboard")
    g_trim.add_box_s(16.62, 22.42, 9.30, 9.33, Z_F1 + 0.028, Z_F1 + 0.15, "MRGN_Baseboard")


# ==============================================================================
# 6. HIGH-CRAFT FURNITURE HELPERS
# ==============================================================================
def add_modern_sofa_s(g: MeshGroup, u_c: float, v_c: float, z0: float, facing: str,
                      length: float = 2.20, mat_fabric: str = "MRGN_SofaStone", mat_pillow: str = "MRGN_SeatTeal"):
    d = 0.88
    if facing in ("N", "S"):
        u0, u1 = u_c - length / 2, u_c + length / 2
        v0, v1 = v_c - d / 2, v_c + d / 2
        for lu in (u0 + 0.08, u1 - 0.12):
            for lv in (v0 + 0.08, v1 - 0.12):
                g.add_box_s(lu, lu + 0.04, lv, lv + 0.04, z0 + 0.008, z0 + 0.16, "MRGN_BrushedSteel")
        g.add_rounded_cushion_s(u0, u1, v0, v1, z0 + 0.16, z0 + 0.30, mat_fabric, bevel=0.03)
        cw = (length - 0.30) / 3.0
        for i in range(3):
            ca = u0 + 0.15 + i * cw + 0.012
            cb = ca + cw - 0.024
            g.add_rounded_cushion_s(ca, cb, v0 + 0.04, v1 - 0.04, z0 + 0.305, z0 + 0.45, mat_fabric, bevel=0.045)
        g.add_rounded_cushion_s(u0, u0 + 0.14, v0, v1, z0 + 0.305, z0 + 0.65, mat_fabric, bevel=0.04)
        g.add_rounded_cushion_s(u1 - 0.14, u1, v0, v1, z0 + 0.305, z0 + 0.65, mat_fabric, bevel=0.04)
        bv0, bv1 = (v0, v0 + 0.19) if facing == "N" else (v1 - 0.19, v1)
        g.add_rounded_cushion_s(u0 + 0.145, u1 - 0.145, bv0, bv1, z0 + 0.455, z0 + 0.85, mat_fabric, bevel=0.05)
        pv = v0 + 0.28 if facing == "N" else v1 - 0.28
        for pu in (u0 + 0.38, u1 - 0.38):
            g.add_rounded_cushion_s(pu - 0.19, pu + 0.19, pv - 0.075, pv + 0.075, z0 + 0.46, z0 + 0.76, mat_pillow, bevel=0.055)
    else:
        u0, u1 = u_c - d / 2, u_c + d / 2
        v0, v1 = v_c - length / 2, v_c + length / 2
        for lu in (u0 + 0.08, u1 - 0.12):
            for lv in (v0 + 0.08, v1 - 0.12):
                g.add_box_s(lu, lu + 0.04, lv, lv + 0.04, z0 + 0.008, z0 + 0.16, "MRGN_BrushedSteel")
        g.add_rounded_cushion_s(u0, u1, v0, v1, z0 + 0.16, z0 + 0.30, mat_fabric, bevel=0.03)
        cw = (length - 0.30) / 3.0
        for i in range(3):
            ca = v0 + 0.15 + i * cw + 0.012
            cb = ca + cw - 0.024
            g.add_rounded_cushion_s(u0 + 0.04, u1 - 0.04, ca, cb, z0 + 0.305, z0 + 0.45, mat_fabric, bevel=0.045)
        g.add_rounded_cushion_s(u0, u1, v0, v0 + 0.14, z0 + 0.305, z0 + 0.65, mat_fabric, bevel=0.04)
        g.add_rounded_cushion_s(u0, u1, v1 - 0.14, v1, z0 + 0.305, z0 + 0.65, mat_fabric, bevel=0.04)
        bu0, bu1 = (u0, u0 + 0.19) if facing == "E" else (u1 - 0.19, u1)
        g.add_rounded_cushion_s(bu0, bu1, v0 + 0.145, v1 - 0.145, z0 + 0.455, z0 + 0.85, mat_fabric, bevel=0.05)
        pu = u0 + 0.28 if facing == "E" else u1 - 0.28
        for pv in (v0 + 0.38, v1 - 0.38):
            g.add_rounded_cushion_s(pu - 0.075, pu + 0.075, pv - 0.19, pv + 0.19, z0 + 0.46, z0 + 0.76, mat_pillow, bevel=0.055)


def add_office_chair(g: MeshGroup, cx: float, cy: float, z0: float, yaw: float = 0.0,
                     mat_seat: str = "MRGN_Charcoal"):
    ca, sa = math.cos(yaw), math.sin(yaw)
    def pt(lx, ly, lz):
        return Vector((cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z0 + lz))
    def rbox(x0, x1, y0, y1, zb, zt, mat):
        v000 = pt(x0, y0, zb); v100 = pt(x1, y0, zb); v110 = pt(x1, y1, zb); v010 = pt(x0, y1, zb)
        v001 = pt(x0, y0, zt); v101 = pt(x1, y0, zt); v111 = pt(x1, y1, zt); v011 = pt(x0, y1, zt)
        g.add_quad(v000, v010, v110, v100, mat)
        g.add_quad(v001, v101, v111, v011, mat)
        g.add_quad(v000, v100, v101, v001, mat)
        g.add_quad(v110, v010, v011, v111, mat)
        g.add_quad(v010, v000, v001, v011, mat)
        g.add_quad(v100, v110, v111, v101, mat)
    g.add_cyl(cx, cy, z0 + 0.05, z0 + 0.44, 0.028, "MRGN_BrushedSteel", segs=14)
    # Clean non-overlapping 5-star radial caster base (0 SAT overlaps!)
    g.add_cyl(cx, cy, z0 + 0.032, z0 + 0.078, 0.044, "MRGN_Charcoal", segs=14)
    for k in range(5):
        ang = yaw + k * (2 * math.pi / 5)
        ck, sk = math.cos(ang), math.sin(ang)
        px, py = -sk, ck
        r0, r1, hw = 0.046, 0.245, 0.015
        za, zb = z0 + 0.035, z0 + 0.068
        p00 = Vector((cx + r0 * ck - hw * px, cy + r0 * sk - hw * py, za))
        p10 = Vector((cx + r1 * ck - hw * px, cy + r1 * sk - hw * py, za))
        p11 = Vector((cx + r1 * ck + hw * px, cy + r1 * sk + hw * py, za))
        p01 = Vector((cx + r0 * ck + hw * px, cy + r0 * sk + hw * py, za))
        q00 = Vector((p00.x, p00.y, zb)); q10 = Vector((p10.x, p10.y, zb))
        q11 = Vector((p11.x, p11.y, zb)); q01 = Vector((p01.x, p01.y, zb))
        g.add_quad(p00, p01, p11, p10, "MRGN_Charcoal")
        g.add_quad(q00, q10, q11, q01, "MRGN_Charcoal")
        g.add_quad(p00, p10, q10, q00, "MRGN_Charcoal")
        g.add_quad(p11, p01, q01, q11, "MRGN_Charcoal")
        g.add_quad(p10, p11, q11, q10, "MRGN_Charcoal")
        g.add_cyl(cx + 0.23 * ck, cy + 0.23 * sk, z0 + 0.008, z0 + 0.033, 0.018, "MRGN_Charcoal", segs=10)
    bm = g._bm(mat_seat)
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    bmesh.ops.scale(tmp, vec=(0.48, 0.46, 0.08), verts=tmp.verts)
    bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=0.025, segments=2, affect="EDGES", clamp_overlap=True)
    vmap = {v: bm.verts.new(pt(v.co.x, v.co.y, 0.48 + v.co.z)) for v in tmp.verts}
    for f in tmp.faces:
        try:
            nf = bm.faces.new([vmap[v] for v in f.verts]); nf.smooth = True
        except ValueError:
            pass
    tmp.free()
    n_arc = 5
    for i in range(n_arc):
        t0, t1 = -1.0 + 2.0 * i / n_arc, -1.0 + 2.0 * (i + 1) / n_arc
        x0, y0 = 0.23 * t0, -0.22 + 0.05 * (t0 * t0)
        x1, y1 = 0.23 * t1, -0.22 + 0.05 * (t1 * t1)
        p00 = pt(x0, y0, 0.54); p10 = pt(x1, y1, 0.54)
        p11 = pt(x1, y1 - 0.04, 0.96); p01 = pt(x0, y0 - 0.04, 0.96)
        off = pt(0, -0.045, 0) - pt(0, 0, 0)
        g.add_quad(p00, p10, p11, p01, mat_seat, smooth=True)
        g.add_quad(p10 + off, p00 + off, p01 + off, p11 + off, mat_seat, smooth=True)
        g.add_quad(p01, p11, p11 + off, p01 + off, mat_seat, smooth=True)
    # Sleek modern T-armrests (brushed-steel stems + slim ergonomic pads, replacing solid blocky slabs!)
    g.add_cyl(pt(-0.245, -0.02, 0.0).x, pt(-0.245, -0.02, 0.0).y, z0 + 0.50, z0 + 0.655, 0.015, "MRGN_BrushedSteel", 10)
    g.add_cyl(pt( 0.245, -0.02, 0.0).x, pt( 0.245, -0.02, 0.0).y, z0 + 0.50, z0 + 0.655, 0.015, "MRGN_BrushedSteel", 10)
    rbox(-0.275, -0.215, -0.15, 0.13, 0.658, 0.688, "MRGN_Charcoal")
    rbox( 0.215,  0.275, -0.15, 0.13, 0.658, 0.688, "MRGN_Charcoal")


def add_potted_plant(g: MeshGroup, cx: float, cy: float, z0: float, height: float = 1.25, seed: int = 0):
    g.add_cyl(cx, cy, z0 + 0.008, z0 + 0.42, 0.22, "MRGN_Charcoal", segs=20)
    g.add_cyl(cx, cy, z0 + 0.36, z0 + 0.434, 0.19, "MRGN_Mulch", segs=16)
    g.add_organic_shrub(cx, cy, z0 + 0.40, 0.42, height - 0.36, "MRGN_Foliage", seed=seed)


# ==============================================================================
# 7. INTERIOR FURNISHING ACROSS ALL SIGNATURE SPACES (1F & 2F)
# ==============================================================================
def build_interior_furnishings(g_furn: MeshGroup, g_trim: MeshGroup, g_glass_int: MeshGroup):
    # --- 1F ATRIUM & WELCOME DESK ---
    g_furn.add_box_s(15.00, 18.20, 11.40, 12.35, Z_F1 + 0.01, Z_F1 + 0.96, "MRGN_OakWood")
    g_furn.add_box_s(14.95, 18.25, 11.35, 12.42, Z_F1 + 0.968, Z_F1 + 1.04, "MRGN_QuartzWhite")
    g_furn.add_box_s(15.30, 17.90, 11.27, 11.385, Z_F1 + 0.25, Z_F1 + 0.88, "MRGN_WallAccent")
    g_furn.add_box_s(16.10, 16.95, 11.88, 11.94, Z_F1 + 1.15, Z_F1 + 1.62, "MRGN_ScreenDark")
    g_furn.add_box_s(16.46, 16.58, 11.88, 11.98, Z_F1 + 1.048, Z_F1 + 1.148, "MRGN_BrushedSteel")
    p_rec = s_to_local(16.60, 12.85, Z_F1)
    add_office_chair(g_furn, p_rec.x, p_rec.y, Z_F1, yaw=THETA_S + math.pi, mat_seat="MRGN_SeatNavy")

    # Framed Burton D. Morgan Portrait & Dedication Tribute Plaque (faces South -Y into Atrium, reads L->R!)
    g_furn.add_box_world(-5.40, -3.90, -12.95, -12.89, Z_F1 + 1.10, Z_F1 + 3.05, "MRGN_Walnut")
    g_furn.add_quad(
        Vector((-5.32, -12.962, Z_F1 + 1.18)), Vector((-3.98, -12.962, Z_F1 + 1.18)),
        Vector((-3.98, -12.962, Z_F1 + 2.97)), Vector((-5.32, -12.962, Z_F1 + 2.97)),
        "MRGN_Lobby_Dedication", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    # Illuminated Building Directory Board (faces North +Vs into Atrium, u: 22.17->21.18 reads L->R!)
    g_furn.add_box_s(21.10, 22.25, 9.50, 9.56, Z_F1 + 0.90, Z_F1 + 2.45, "MRGN_DarkZinc")
    g_furn.add_quad(
        s_to_local(22.17, 9.572, Z_F1 + 0.98), s_to_local(21.18, 9.572, Z_F1 + 0.98),
        s_to_local(21.18, 9.572, Z_F1 + 2.37), s_to_local(22.17, 9.572, Z_F1 + 2.37),
        "MRGN_Directory_Tex", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    g_furn.add_box_s(3.40, 5.80, 11.80, 12.45, Z_F1 + 0.36, Z_F1 + 0.46, "MRGN_OakWood")
    g_furn.add_box_s(3.55, 3.70, 11.85, 12.40, Z_F1 + 0.01, Z_F1 + 0.352, "MRGN_BrushedSteel")
    g_furn.add_box_s(5.50, 5.65, 11.85, 12.40, Z_F1 + 0.01, Z_F1 + 0.352, "MRGN_BrushedSteel")
    for idx, (up, vp) in enumerate([(2.65, 10.40), (2.65, 13.50), (20.40, 10.30), (20.40, 13.70)]):
        pt = s_to_local(up, vp, Z_F1)
        add_potted_plant(g_furn, pt.x, pt.y, Z_F1, height=1.35, seed=idx + 20)

    # --- 1F SW GLASS PAVILION: MORGAN CAFÉ & LOUNGE ---
    g_furn.add_quad(
        s_to_local(1.40, 1.40, Z_F1 + 0.012), s_to_local(7.60, 1.40, Z_F1 + 0.012),
        s_to_local(7.60, 5.80, Z_F1 + 0.012), s_to_local(1.40, 5.80, Z_F1 + 0.012),
        "MRGN_Rug_Tex", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    add_modern_sofa_s(g_furn, 4.50, 2.25, Z_F1 + 0.014, "N", 2.35, "MRGN_SofaStone", "MRGN_SeatTeal")
    add_modern_sofa_s(g_furn, 4.50, 4.95, Z_F1 + 0.014, "S", 2.35, "MRGN_SofaStone", "MRGN_SeatOchre")
    add_modern_sofa_s(g_furn, 2.15, 3.60, Z_F1 + 0.014, "E", 1.55, "MRGN_SeatNavy", "MRGN_SeatOchre")
    g_furn.add_box_s(3.75, 5.25, 3.15, 4.05, Z_F1 + 0.36, Z_F1 + 0.42, "MRGN_Walnut")
    for lu in (3.85, 5.10):
        for lv in (3.22, 3.94):
            g_furn.add_box_s(lu, lu + 0.05, lv, lv + 0.05, Z_F1 + 0.016, Z_F1 + 0.354, "MRGN_BrushedSteel")
    g_furn.add_box_s(4.00, 4.35, 3.40, 3.72, Z_F1 + 0.428, Z_F1 + 0.46, "MRGN_BookGold")
    g_furn.add_box_s(4.05, 4.32, 3.44, 3.68, Z_F1 + 0.468, Z_F1 + 0.495, "MRGN_BookBlue")

    g_furn.add_box_s(10.40, 15.80, 7.20, 8.10, Z_F1 + 0.01, Z_F1 + 0.94, "MRGN_Walnut")
    g_furn.add_box_s(10.34, 15.86, 7.14, 8.16, Z_F1 + 0.948, Z_F1 + 1.02, "MRGN_QuartzWhite")
    g_furn.add_box_s(10.60, 15.60, 8.75, 9.40, Z_F1 + 0.01, Z_F1 + 0.90, "MRGN_Charcoal")
    g_furn.add_box_s(10.58, 15.62, 8.72, 9.42, Z_F1 + 0.908, Z_F1 + 0.96, "MRGN_QuartzWhite")
    g_furn.add_box_s(11.30, 12.25, 8.85, 9.32, Z_F1 + 0.968, Z_F1 + 1.52, "MRGN_BrushedSteel")
    g_furn.add_box_s(11.42, 12.12, 8.79, 8.84, Z_F1 + 1.18, Z_F1 + 1.46, "MRGN_Charcoal")
    p_gr = s_to_local(12.65, 9.05, 0)
    g_furn.add_cyl(p_gr.x, p_gr.y, Z_F1 + 0.968, Z_F1 + 1.44, 0.11, "MRGN_Charcoal", 16)
    g_furn.add_box_s(11.00, 12.60, 7.35, 7.95, Z_F1 + 1.028, Z_F1 + 1.12, "MRGN_BrushedSteel")
    for px_u in (11.35, 11.80, 12.25):
        g_furn.add_box_s(px_u - 0.12, px_u + 0.12, 7.50, 7.80, Z_F1 + 1.128, Z_F1 + 1.24, "MRGN_PastryWarm")
    g_glass_int.add_quad(
        s_to_local(11.00, 7.35, Z_F1 + 1.13), s_to_local(12.60, 7.35, Z_F1 + 1.13),
        s_to_local(12.60, 7.35, Z_F1 + 1.62), s_to_local(11.00, 7.35, Z_F1 + 1.62), "MRGN_Glass_Int",
    )
    g_trim.add_box_s(11.00, 12.60, 7.34, 7.96, Z_F1 + 1.622, Z_F1 + 1.66, "MRGN_BrushedSteel")
    g_furn.add_box_s(14.10, 14.55, 7.50, 7.82, Z_F1 + 1.028, Z_F1 + 1.38, "MRGN_Charcoal")
    g_furn.add_box_s(11.40, 14.80, 9.24, 9.34, Z_F1 + 2.25, Z_F1 + 3.45, "MRGN_Charcoal")
    # Two brushed-steel ceiling suspension rods anchoring the café menu board to the ceiling (no floating board!)
    g_trim.add_box_s(11.82, 11.88, 9.26, 9.32, Z_F1 + 3.458, Z_F1_CL - 0.015, "MRGN_BrushedSteel")
    g_trim.add_box_s(14.32, 14.38, 9.26, 9.32, Z_F1 + 3.458, Z_F1_CL - 0.015, "MRGN_BrushedSteel")
    g_furn.add_quad(
        s_to_local(11.48, 9.228, Z_F1 + 2.32), s_to_local(14.72, 9.228, Z_F1 + 2.32),
        s_to_local(14.72, 9.228, Z_F1 + 3.38), s_to_local(11.48, 9.228, Z_F1 + 3.38),
        "MRGN_Cafe_Menu", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    for (bu, bv) in [(9.4, 2.3), (12.1, 2.3), (14.6, 2.3), (10.6, 4.9), (13.6, 4.9)]:
        pt = s_to_local(bu, bv, Z_F1)
        g_furn.add_cyl(pt.x, pt.y, Z_F1 + 0.01, Z_F1 + 0.05, 0.28, "MRGN_Charcoal", 20)
        g_furn.add_cyl(pt.x, pt.y, Z_F1 + 0.055, Z_F1 + 0.72, 0.045, "MRGN_BrushedSteel", 14)
        g_furn.add_cyl(pt.x, pt.y, Z_F1 + 0.725, Z_F1 + 0.76, 0.48, "MRGN_Maple", 24)
        for ang_off in (0.0, math.pi * 0.67, math.pi * 1.33):
            cp = s_to_local(bu + 0.74 * math.cos(ang_off), bv + 0.74 * math.sin(ang_off), Z_F1)
            add_office_chair(g_furn, cp.x, cp.y, Z_F1, yaw=THETA_S + ang_off + math.pi * 0.5, mat_seat="MRGN_SeatTeal")

    # --- 1F SE BOARDROOM & STARTUP PITCH SUITE ---
    g_furn.add_box_s(18.70, 21.10, 2.30, 7.10, Z_F1 + 0.72, Z_F1 + 0.78, "MRGN_Walnut")
    g_furn.add_box_s(19.20, 20.60, 2.80, 3.15, Z_F1 + 0.028, Z_F1 + 0.712, "MRGN_Charcoal")
    g_furn.add_box_s(19.20, 20.60, 6.25, 6.60, Z_F1 + 0.028, Z_F1 + 0.712, "MRGN_Charcoal")
    for cv in (2.85, 3.80, 4.75, 5.70, 6.65):
        pL = s_to_local(18.15, cv, Z_F1); pR = s_to_local(21.65, cv, Z_F1)
        add_office_chair(g_furn, pL.x, pL.y, Z_F1 + 0.025, yaw=THETA_S - math.pi / 2, mat_seat="MRGN_Charcoal")
        add_office_chair(g_furn, pR.x, pR.y, Z_F1 + 0.025, yaw=THETA_S + math.pi / 2, mat_seat="MRGN_Charcoal")
    g_furn.add_box_s(18.25, 21.55, 0.42, 0.48, Z_F1 + 1.15, Z_F1 + 2.85, "MRGN_Charcoal")
    g_furn.add_quad(
        s_to_local(21.48, 0.492, Z_F1 + 1.22), s_to_local(18.32, 0.492, Z_F1 + 1.22),
        s_to_local(18.32, 0.492, Z_F1 + 2.78), s_to_local(21.48, 0.492, Z_F1 + 2.78),
        "MRGN_Pitch_Screen", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    g_furn.add_box_s(22.45, 23.08, 2.20, 6.60, Z_F1 + 0.028, Z_F1 + 0.80, "MRGN_Walnut")
    g_furn.add_box_s(22.42, 23.10, 2.18, 6.62, Z_F1 + 0.808, Z_F1 + 0.85, "MRGN_QuartzWhite")
    # Boardroom oak acoustic wall panels above credenza + tabletop conference hub & notebooks
    for k in range(3):
        vp0 = 2.50 + k * 1.40
        g_furn.add_box_s(23.10, 23.16, vp0, vp0 + 1.15, Z_F1 + 1.25, Z_F1 + 2.95, "MRGN_Maple")
    p_hub = s_to_local(19.90, 4.70, Z_F1 + 0.788)
    g_furn.add_cyl(p_hub.x, p_hub.y, Z_F1 + 0.788, Z_F1 + 0.825, 0.14, "MRGN_Charcoal", 18)
    for nv in (3.20, 5.60):
        g_furn.add_box_s(18.95, 19.35, nv, nv + 0.28, Z_F1 + 0.788, Z_F1 + 0.806, "MRGN_BookBlue")
        g_furn.add_box_s(20.45, 20.85, nv + 0.20, nv + 0.48, Z_F1 + 0.788, Z_F1 + 0.806, "MRGN_BookGold")

    # --- 1F MRGN ROOM 121 — 78-SEAT TIERED LECTURE HALL ---
    g_furn.add_box_world(-11.20, 1.05, -12.50, -8.20, Z_F1 + 0.012, Z_F1 + 0.30, "MRGN_OakWood")
    # Dual projection screens strictly west of the east doorway (x=-1.80..0.20) — zero doorway overlap!
    for sx0, sx1 in [(-10.40, -6.55), (-5.95, -2.10)]:
        g_furn.add_box_world(sx0, sx1, -12.60, -12.54, Z_F1 + 1.50, Z_F1 + 3.85, "MRGN_Charcoal")
        g_furn.add_quad(
            Vector((sx1 - 0.08, -12.528, Z_F1 + 1.58)), Vector((sx0 + 0.08, -12.528, Z_F1 + 1.58)),
            Vector((sx0 + 0.08, -12.528, Z_F1 + 3.77)), Vector((sx1 - 0.08, -12.528, Z_F1 + 3.77)),
            "MRGN_Lecture_Screen", [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    g_furn.add_box_world(-6.85, -5.65, -10.10, -9.45, Z_F1 + 0.308, Z_F1 + 1.38, "MRGN_Walnut")
    g_furn.add_box_world(-6.90, -5.60, -10.15, -9.40, Z_F1 + 1.388, Z_F1 + 1.45, "MRGN_OakWood")
    g_furn.add_box_world(-6.55, -6.00, -9.95, -9.60, Z_F1 + 1.458, Z_F1 + 1.50, "MRGN_ScreenDark")

    for r in range(6):
        yt0 = -6.60 + r * 1.75
        yt1 = yt0 + 1.735
        z_t = Z_F1 + 0.015 + r * 0.24
        if r > 0:
            g_furn.add_box_world(-11.28, 1.08, yt0, yt1, Z_F1 + 0.012, z_t, "MRGN_CarpetSlate")
        else:
            g_furn.add_box_world(-11.28, 1.08, yt0, yt1, Z_F1 + 0.010, Z_F1 + 0.024, "MRGN_CarpetSlate")
        for bx0, bx1 in [(-10.85, -7.85), (-6.75, -2.25), (-1.15, 0.85)]:
            g_furn.add_box_world(bx0, bx1, yt0 + 0.14, yt0 + 0.56, z_t + 0.72, z_t + 0.76, "MRGN_Maple")
            g_furn.add_box_world(bx0, bx1, yt0 + 0.14, yt0 + 0.18, z_t + 0.012, z_t + 0.712, "MRGN_Walnut")
        seat_xs = [-10.45, -9.70, -8.95, -8.20,   -6.35, -5.60, -4.85, -4.10, -3.35, -2.60,   -0.80, -0.05, 0.60]
        sy = yt0 + 1.05
        for sx in seat_xs:
            g_furn.add_box_world(sx - 0.05, sx + 0.05, sy - 0.05, sy + 0.05, z_t + 0.012, z_t + 0.44, "MRGN_Charcoal")
            g_furn.add_box_world(sx - 0.24, sx + 0.24, sy - 0.22, sy + 0.22, z_t + 0.445, z_t + 0.52, "MRGN_SeatNavy")
            g_furn.add_box_world(sx - 0.23, sx + 0.23, sy + 0.16, sy + 0.24, z_t + 0.528, z_t + 1.02, "MRGN_SeatNavy")
            g_furn.add_box_world(sx - 0.27, sx - 0.245, sy - 0.16, sy + 0.16, z_t + 0.528, z_t + 0.68, "MRGN_Maple")
            g_furn.add_box_world(sx + 0.245, sx + 0.27, sy - 0.16, sy + 0.16, z_t + 0.528, z_t + 0.68, "MRGN_Maple")
    for by in (-9.8, -6.4, -3.0, 0.4, 3.6):
        g_furn.add_box_world(1.06, 1.13, by - 1.25, by + 1.25, Z_F1 + 1.80, Z_F2_CL - 1.20, "MRGN_Maple")
    for cy in (-9.5, -5.0, -0.5, 3.2):
        g_furn.add_box_world(-10.20, 0.20, cy - 1.40, cy + 1.40, Z_F2_CL - 0.65, Z_F2_CL - 0.52, "MRGN_Maple")
        g_furn.add_box_world(-9.60, -0.40, cy - 0.12, cy + 0.12, Z_F2_CL - 0.685, Z_F2_CL - 0.658, "MRGN_LEDWarm")

    # --- 1F INNOVATION REALIZATION LAB (NW Y=5.6..18.0) ---
    for bx, by in [(-8.6, 8.8), (-3.4, 8.8), (-8.6, 14.2), (-3.4, 14.2)]:
        g_furn.add_box_world(bx - 1.45, bx + 1.45, by - 0.65, by + 0.65, Z_F1 + 0.84, Z_F1 + 0.90, "MRGN_Maple")
        for lx in (bx - 1.35, bx + 1.28):
            for ly in (by - 0.58, by + 0.52):
                g_furn.add_box_world(lx, lx + 0.06, ly, ly + 0.06, Z_F1 + 0.028, Z_F1 + 0.832, "MRGN_Charcoal")
        # Detailed open-frame & glass-enclosed 3D Printer (replaces blank cube!)
        px0, px1, py0, py1 = bx - 1.12, bx - 0.56, by - 0.26, by + 0.26
        g_furn.add_box_world(px0, px1, py0, py1, Z_F1 + 0.908, Z_F1 + 0.975, "MRGN_Charcoal")
        g_furn.add_box_world(px0, px1, py0, py1, Z_F1 + 1.39, Z_F1 + 1.435, "MRGN_Charcoal")
        for fx in (px0, px1 - 0.04):
            for fy in (py0, py1 - 0.04):
                g_furn.add_box_world(fx, fx + 0.04, fy, fy + 0.04, Z_F1 + 0.982, Z_F1 + 1.384, "MRGN_BrushedSteel")
        # Heated print bed, prototype part & dual X-gantry extruder rails inside frame
        g_furn.add_box_world(px0 + 0.09, px1 - 0.09, py0 + 0.09, py1 - 0.09, Z_F1 + 0.982, Z_F1 + 1.015, "MRGN_AnodizedAlum")
        g_furn.add_box_world(px0 + 0.20, px1 - 0.20, py0 + 0.18, py1 - 0.18, Z_F1 + 1.022, Z_F1 + 1.12, "MRGN_SeatTeal")
        g_furn.add_box_world(px0 + 0.05, px1 - 0.05, by - 0.025, by + 0.025, Z_F1 + 1.24, Z_F1 + 1.275, "MRGN_BrushedSteel")
        g_furn.add_box_world(px0 + 0.23, px0 + 0.34, by - 0.055, by + 0.055, Z_F1 + 1.14, Z_F1 + 1.235, "MRGN_Charcoal")
        # Filament spool on side + green status LED
        g_furn.add_cyl(px0 - 0.06, by, Z_F1 + 1.12, Z_F1 + 1.28, 0.09, "MRGN_PurdueGold", 16)
        g_furn.add_box_world(px0 + 0.04, px0 + 0.22, py1 + 0.005, py1 + 0.02, Z_F1 + 0.92, Z_F1 + 0.96, "MRGN_LEDNeutral")
        # Translucent front/back glass panels of 3D printer enclosure
        g_glass_int.add_quad(
            Vector((px0 + 0.045, py1 - 0.02, Z_F1 + 0.99)), Vector((px1 - 0.045, py1 - 0.02, Z_F1 + 0.99)),
            Vector((px1 - 0.045, py1 - 0.02, Z_F1 + 1.38)), Vector((px0 + 0.045, py1 - 0.02, Z_F1 + 1.38)), "MRGN_Glass_Int",
        )
        # CAD Workstation Monitor w/ illuminated pitch/CAD display + keyboard & mouse + lab bin
        g_furn.add_box_world(bx + 0.20, bx + 0.96, by - 0.035, by + 0.035, Z_F1 + 1.04, Z_F1 + 1.46, "MRGN_Charcoal")
        g_furn.add_quad(
            Vector((bx + 0.92, by + 0.042, Z_F1 + 1.07)), Vector((bx + 0.24, by + 0.042, Z_F1 + 1.07)),
            Vector((bx + 0.24, by + 0.042, Z_F1 + 1.43)), Vector((bx + 0.92, by + 0.042, Z_F1 + 1.43)),
            "MRGN_Pitch_Screen", [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        g_furn.add_box_world(bx + 0.54, bx + 0.62, by - 0.04, by + 0.04, Z_F1 + 0.925, Z_F1 + 1.032, "MRGN_BrushedSteel")
        g_furn.add_box_world(bx + 0.44, bx + 0.72, by - 0.12, by + 0.12, Z_F1 + 0.908, Z_F1 + 0.922, "MRGN_Charcoal")
        g_furn.add_box_world(bx + 0.32, bx + 0.76, by + 0.22, by + 0.38, Z_F1 + 0.908, Z_F1 + 0.926, "MRGN_Charcoal")
        g_furn.add_box_world(bx + 0.84, bx + 0.94, by + 0.26, by + 0.36, Z_F1 + 0.908, Z_F1 + 0.928, "MRGN_Charcoal")
        g_furn.add_box_world(bx - 0.32, bx + 0.06, by - 0.20, by + 0.08, Z_F1 + 0.908, Z_F1 + 0.985, "MRGN_BookBlue")
        for sx in (bx - 0.80, bx + 0.80):
            for sy in (by - 1.05, by + 1.05):
                g_furn.add_cyl(sx, sy, Z_F1 + 0.028, Z_F1 + 0.58, 0.035, "MRGN_BrushedSteel", 12)
                g_furn.add_cyl(sx, sy, Z_F1 + 0.585, Z_F1 + 0.64, 0.19, "MRGN_SeatOchre", 20)
    # Wall storage shelving & baseboard along West wall of Innovation Lab
    g_furn.add_box_world(-11.34, -10.80, 9.20, 13.40, Z_F1 + 0.028, Z_F1 + 0.92, "MRGN_Charcoal")
    g_furn.add_box_world(-11.34, -10.76, 9.18, 13.42, Z_F1 + 0.928, Z_F1 + 0.97, "MRGN_Maple")
    for z_sh in (1.55, 2.05):
        g_furn.add_box_world(-11.36, -11.02, 9.40, 13.20, Z_F1 + z_sh, Z_F1 + z_sh + 0.04, "MRGN_Maple")
    for bx_s, col_s in [(9.8, "MRGN_BookBlue"), (10.6, "MRGN_SeatOchre"), (11.6, "MRGN_BookRed"), (12.4, "MRGN_BookGold")]:
        g_furn.add_box_world(-11.30, -11.06, bx_s, bx_s + 0.45, Z_F1 + 1.598, Z_F1 + 1.84, col_s)
    g_trim.add_box_world(-11.38, 1.12, 5.57, 5.60, Z_F1 + 0.028, Z_F1 + 0.14, "MRGN_Baseboard")
    g_furn.add_box_world(-8.40, -2.40, 5.58, 5.64, Z_F1 + 1.00, Z_F1 + 2.55, "MRGN_AnodizedAlum")
    g_furn.add_quad(
        Vector((-2.48, 5.652, Z_F1 + 1.06)), Vector((-8.32, 5.652, Z_F1 + 1.06)),
        Vector((-8.32, 5.652, Z_F1 + 2.49)), Vector((-2.48, 5.652, Z_F1 + 2.49)),
        "MRGN_Whiteboard_Tex", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )

    # --- 1F & 2F EAST CORRIDOR ARCHITECTURAL MAPLE PANELING W/ WALNUT REVEALS (matches purdue_interior_2006.jpg!) ---
    for z_fl in (Z_F1, Z_F2):
        # Continuous baseboard along west wall of East Corridor (X = 1.29), cleanly clear of atrium corner!
        g_trim.add_box_world(1.30, 1.33, -11.95, 18.00, z_fl + 0.015, z_fl + 0.14, "MRGN_Baseboard")
        # Blonde maple architectural wall panels w/ dark walnut horizontal reveal strips (cleanly south of Y=2.20 window!)
        for py_c in (-10.8, -7.8, -4.8, -1.8):
            g_furn.add_box_world(1.30, 1.345, py_c, py_c + 2.40, z_fl + 0.16, z_fl + 3.40, "MRGN_Maple")
            for zr in (1.15, 2.25):
                g_furn.add_box_world(1.348, 1.362, py_c, py_c + 2.40, z_fl + zr, z_fl + zr + 0.04, "MRGN_Walnut")
        # Potted plants softening corridor sightline
        add_potted_plant(g_furn, 1.75, 16.50, z_fl, height=1.22, seed=40 + int(z_fl))

    # --- 1F & 2F EAST GLASS-FRONTED INCUBATOR / FOUNDRY OFFICE SUITES ---
    for z_fl, seat_m in [(Z_F1, "MRGN_SeatNavy"), (Z_F2, "MRGN_SeatTeal")]:
        for sm in (7.1, 13.3, 19.5, 25.7, 31.8):
            g_furn.add_box_e(sm - 1.10, sm + 1.10, 1.35, 2.25, z_fl + 0.72, z_fl + 0.77, "MRGN_Maple")
            g_furn.add_box_e(sm - 1.08, sm - 0.98, 1.40, 2.20, z_fl + 0.012, z_fl + 0.712, "MRGN_Charcoal")
            g_furn.add_box_e(sm + 0.98, sm + 1.08, 1.40, 2.20, z_fl + 0.012, z_fl + 0.712, "MRGN_Charcoal")
            g_furn.add_box_e(sm - 0.55, sm + 0.05, 1.68, 1.74, z_fl + 0.88, z_fl + 1.28, "MRGN_ScreenDark")
            g_furn.add_box_e(sm + 0.12, sm + 0.72, 1.68, 1.74, z_fl + 0.88, z_fl + 1.28, "MRGN_ScreenDark")
            pc = e_to_local(sm, 2.75, z_fl)
            add_office_chair(g_furn, pc.x, pc.y, z_fl, yaw=THETA_S - math.pi / 2, mat_seat=seat_m)
            pg = e_to_local(sm - 0.65, 0.85, z_fl)
            add_office_chair(g_furn, pg.x, pg.y, z_fl, yaw=THETA_S + math.pi / 2, mat_seat="MRGN_SofaStone")
            g_furn.add_box_e(sm + 2.20, sm + 2.70, 0.65, 2.45, z_fl + 0.020, z_fl + 1.85, "MRGN_Walnut")

    # --- 2F SW GLASS PAVILION: DISCOVERY PARK VENTURE COMMONS ---
    g_furn.add_quad(
        s_to_local(1.60, 1.60, Z_F2 + 0.012), s_to_local(8.20, 1.60, Z_F2 + 0.012),
        s_to_local(8.20, 6.20, Z_F2 + 0.012), s_to_local(1.60, 6.20, Z_F2 + 0.012),
        "MRGN_Rug_Tex", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    add_modern_sofa_s(g_furn, 4.90, 2.40, Z_F2 + 0.014, "N", 2.45, "MRGN_SeatNavy", "MRGN_SeatOchre")
    add_modern_sofa_s(g_furn, 4.90, 5.40, Z_F2 + 0.014, "S", 2.45, "MRGN_SofaStone", "MRGN_SeatTeal")
    add_modern_sofa_s(g_furn, 2.25, 3.90, Z_F2 + 0.014, "E", 1.75, "MRGN_SofaStone", "MRGN_SeatOchre")
    g_furn.add_box_s(4.10, 5.70, 3.45, 4.35, Z_F2 + 0.36, Z_F2 + 0.42, "MRGN_Walnut")
    for lu in (4.20, 5.55):
        for lv in (3.52, 4.24):
            g_furn.add_box_s(lu, lu + 0.05, lv, lv + 0.05, Z_F2 + 0.016, Z_F2 + 0.354, "MRGN_BrushedSteel")
    g_furn.add_box_s(10.60, 14.60, 3.10, 4.90, Z_F2 + 0.72, Z_F2 + 0.78, "MRGN_Maple")
    g_furn.add_box_s(11.10, 11.40, 3.40, 4.60, Z_F2 + 0.012, Z_F2 + 0.712, "MRGN_Charcoal")
    g_furn.add_box_s(13.80, 14.10, 3.40, 4.60, Z_F2 + 0.012, Z_F2 + 0.712, "MRGN_Charcoal")
    for cu in (11.35, 12.60, 13.85):
        pS = s_to_local(cu, 2.55, Z_F2); pN = s_to_local(cu, 5.45, Z_F2)
        add_office_chair(g_furn, pS.x, pS.y, Z_F2, yaw=THETA_S, mat_seat="MRGN_SeatTeal")
        add_office_chair(g_furn, pN.x, pN.y, Z_F2, yaw=THETA_S + math.pi, mat_seat="MRGN_SeatTeal")
    for k in range(18):
        uk = 0.85 + k * 0.85
        g_furn.add_box_s(uk - 0.04, uk + 0.04, 0.55, 9.20, Z_F2_CL - 0.22, Z_F2_CL - 0.04, "MRGN_OakWood")

    # --- 2F SE PURDUE FOUNDRY EXECUTIVE SUITE ---
    g_furn.add_box_s(18.70, 21.10, 2.60, 6.80, Z_F2 + 0.72, Z_F2 + 0.78, "MRGN_Walnut")
    g_furn.add_box_s(19.20, 20.60, 3.10, 3.40, Z_F2 + 0.012, Z_F2 + 0.712, "MRGN_Charcoal")
    g_furn.add_box_s(19.20, 20.60, 6.00, 6.30, Z_F2 + 0.012, Z_F2 + 0.712, "MRGN_Charcoal")
    for cv in (3.20, 4.25, 5.30, 6.35):
        pL = s_to_local(18.15, cv, Z_F2); pR = s_to_local(21.65, cv, Z_F2)
        add_office_chair(g_furn, pL.x, pL.y, Z_F2, yaw=THETA_S - math.pi / 2, mat_seat="MRGN_SeatNavy")
        add_office_chair(g_furn, pR.x, pR.y, Z_F2, yaw=THETA_S + math.pi / 2, mat_seat="MRGN_SeatNavy")
    g_furn.add_box_s(18.30, 21.50, 0.42, 0.48, Z_F2 + 1.10, Z_F2 + 2.75, "MRGN_Charcoal")
    g_furn.add_quad(
        s_to_local(21.42, 0.492, Z_F2 + 1.17), s_to_local(18.38, 0.492, Z_F2 + 1.17),
        s_to_local(18.38, 0.492, Z_F2 + 2.68), s_to_local(21.42, 0.492, Z_F2 + 2.68),
        "MRGN_Pitch_Screen", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )

    # --- 2F NW NEW VENTURES SEMINAR STUDIO ---
    g_furn.add_box_world(-9.20, -8.30, 7.60, 15.80, Z_F2 + 0.72, Z_F2 + 0.77, "MRGN_Maple")
    g_furn.add_box_world(-2.80, -1.90, 7.60, 15.80, Z_F2 + 0.72, Z_F2 + 0.77, "MRGN_Maple")
    g_furn.add_box_world(-8.28, -2.82, 14.90, 15.80, Z_F2 + 0.72, Z_F2 + 0.77, "MRGN_Maple")
    for ly in (7.80, 11.60, 15.40):
        g_furn.add_box_world(-8.90, -8.60, ly, ly + 0.12, Z_F2 + 0.012, Z_F2 + 0.712, "MRGN_Charcoal")
        g_furn.add_box_world(-2.50, -2.20, ly, ly + 0.12, Z_F2 + 0.012, Z_F2 + 0.712, "MRGN_Charcoal")
    for cy in (8.6, 10.2, 11.8, 13.4, 15.0):
        add_office_chair(g_furn, -9.75, cy, Z_F2, yaw=-math.pi / 2, mat_seat="MRGN_SeatOchre")
        add_office_chair(g_furn, -1.35, cy, Z_F2, yaw= math.pi / 2, mat_seat="MRGN_SeatOchre")
    for cx in (-7.2, -5.5, -3.8):
        add_office_chair(g_furn, cx, 16.35, Z_F2, yaw=math.pi, mat_seat="MRGN_SeatOchre")
    g_furn.add_box_world(-8.20, -3.00, 5.58, 5.64, Z_F2 + 1.00, Z_F2 + 2.85, "MRGN_Charcoal")
    g_furn.add_quad(
        Vector((-3.08, 5.652, Z_F2 + 1.08)), Vector((-8.12, 5.652, Z_F2 + 1.08)),
        Vector((-8.12, 5.652, Z_F2 + 2.77)), Vector((-3.08, 5.652, Z_F2 + 2.77)),
        "MRGN_Pitch_Screen", [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    # 2F Seminar Studio whiteboard, baseboard & tabletop laptops/notebooks
    g_trim.add_box_world(-11.34, 1.12, 5.57, 5.60, Z_F2 + 0.015, Z_F2 + 0.14, "MRGN_Baseboard")
    for ly_nb in (8.6, 11.8, 14.4):
        g_furn.add_box_world(-8.95, -8.55, ly_nb - 0.16, ly_nb + 0.16, Z_F2 + 0.778, Z_F2 + 0.796, "MRGN_Charcoal")
        g_furn.add_box_world(-2.55, -2.15, ly_nb - 0.16, ly_nb + 0.16, Z_F2 + 0.778, Z_F2 + 0.796, "MRGN_BookBlue")
    add_potted_plant(g_furn, -10.50, 6.40, Z_F2, height=1.25, seed=55)

    # --- 1F & 2F STACKED ADA MULTI-STALL RESTROOMS ---
    for z_fl, z_cl in [(Z_F1 + 0.025, Z_F1_CL), (Z_F2 + 0.025, Z_F2_CL)]:
        for rx_van, rx_st0, rx_st1 in [(-11.30, -6.90, -4.84), (-4.60, -1.40, 0.76)]:
            g_furn.add_box_world(rx_van, rx_van + 0.62, 20.95, 26.85, z_fl + 0.74, z_fl + 0.86, "MRGN_QuartzWhite")
            g_furn.add_box_world(rx_van + 0.04, rx_van + 0.56, 21.00, 26.80, z_fl + 0.01, z_fl + 0.732, "MRGN_WallWarmGray")
            for sy in (21.85, 23.85, 25.85):
                g_furn.add_box_world(rx_van + 0.14, rx_van + 0.50, sy - 0.28, sy + 0.28, z_fl + 0.868, z_fl + 0.892, "MRGN_Porcelain")
                g_furn.add_cyl(rx_van + 0.12, sy, z_fl + 0.868, z_fl + 1.04, 0.018, "MRGN_BrushedSteel", 12)
                g_furn.add_box_world(rx_van + 0.12, rx_van + 0.28, sy - 0.016, sy + 0.016, z_fl + 1.02, z_fl + 1.05, "MRGN_BrushedSteel")
                g_furn.add_cyl(rx_van + 0.14, sy + 0.44, z_fl + 0.868, z_fl + 0.99, 0.032, "MRGN_BrushedSteel", 12)
            # Wall-mounted stainless paper-towel dispenser & waste receptacle beside vanity
            g_furn.add_box_world(rx_van + 0.01, rx_van + 0.16, 27.10, 27.52, z_fl + 1.18, z_fl + 1.66, "MRGN_BrushedSteel")
            g_furn.add_box_world(rx_van + 0.04, rx_van + 0.34, 27.08, 27.54, z_fl + 0.01, z_fl + 0.68, "MRGN_Charcoal")
            g_furn.add_box_world(rx_van + 0.01, rx_van + 0.05, 21.00, 26.80, z_fl + 1.12, z_fl + 2.28, "MRGN_AnodizedAlum")
            g_furn.add_quad(
                Vector((rx_van + 0.060, 21.06, z_fl + 1.18)), Vector((rx_van + 0.060, 26.74, z_fl + 1.18)),
                Vector((rx_van + 0.060, 26.74, z_fl + 2.22)), Vector((rx_van + 0.060, 21.06, z_fl + 2.22)),
                "MRGN_Mirror",
            )
            for k, sy in enumerate((21.10, 23.40, 25.80)):
                if k > 0:
                    g_furn.add_box_world(rx_st0, rx_st1, sy - 1.15, sy - 1.11, z_fl + 0.30, z_fl + 2.08, "MRGN_WallAccent")
                g_furn.add_box_world(rx_st0, rx_st0 + 0.05, sy - 1.10, sy - 0.72, z_fl + 0.01, z_fl + 2.15, "MRGN_WallAccent")
                if k != 1:
                    g_furn.add_box_world(rx_st0, rx_st0 + 0.04, sy - 0.70, sy + 0.72, z_fl + 0.30, z_fl + 2.08, "MRGN_WallAccent")
                else:
                    g_furn.add_box_world(rx_st0 + 0.07, rx_st0 + 0.86, sy - 0.72, sy - 0.68, z_fl + 0.30, z_fl + 2.08, "MRGN_WallAccent")
                tx = rx_st1 - 0.42
                g_furn.add_cyl(tx, sy, z_fl + 0.008, z_fl + 0.40, 0.16, "MRGN_Porcelain", 18)
                g_furn.add_cyl(tx - 0.06, sy, z_fl + 0.36, z_fl + 0.44, 0.21, "MRGN_Porcelain", 18)
                g_furn.add_box_world(rx_st1 - 0.22, rx_st1 - 0.04, sy - 0.22, sy + 0.22, z_fl + 0.42, z_fl + 0.88, "MRGN_Porcelain")
                g_furn.add_cyl(rx_st1 - 0.10, sy, z_fl + 0.885, z_fl + 1.02, 0.022, "MRGN_BrushedSteel", 12)
            g_furn.add_box_world(rx_st0 - 0.01, rx_st0 + 0.06, 19.95, 27.10, z_fl + 2.16, z_fl + 2.21, "MRGN_BrushedSteel")

    # --- LINEAR ARCHITECTURAL LED CEILING FIXTURES ---
    for z_fix in (Z_F1_CL - 0.08, Z_F2_CL - 0.32):
        for u_f in (3.0, 6.2, 10.5, 13.8):
            g_trim.add_box_s(u_f - 0.08, u_f + 0.08, 1.80, 7.60, z_fix, z_fix + 0.045, "MRGN_LEDWarm")
        for u_f in (18.6, 21.2):
            g_trim.add_box_s(u_f - 0.12, u_f + 0.12, 2.20, 7.00, z_fix, z_fix + 0.04, "MRGN_LEDNeutral")
    g_trim.add_box_s(4.00, 21.00, 10.40, 10.65, 11.00, 11.05, "MRGN_LEDWarm")
    g_trim.add_box_s(4.00, 21.00, 13.10, 13.35, 10.95, 11.00, "MRGN_LEDWarm")
    for z_fix in (Z_F1_CL - 0.045, Z_F2_CL - 0.045):
        for lx in (-8.5, -3.5):
            for ly in (8.8, 14.2):
                g_trim.add_box_world(lx - 0.65, lx + 0.65, ly - 0.30, ly + 0.30, z_fix, z_fix + 0.028, "MRGN_LEDNeutral")
        for sm in (7.1, 13.3, 19.5, 25.7, 31.8):
            g_trim.add_box_e(sm - 0.65, sm + 0.65, 1.90, 2.40, z_fix, z_fix + 0.028, "MRGN_LEDNeutral")
            g_trim.add_box_e(sm - 0.55, sm + 0.55, 5.45, 5.85, z_fix, z_fix + 0.028, "MRGN_LEDNeutral")
        for rx in (-8.2, -2.0):
            for ry in (21.5, 25.5):
                g_trim.add_box_world(rx - 0.55, rx + 0.55, ry - 0.25, ry + 0.25, z_fix, z_fix + 0.028, "MRGN_LEDNeutral")


# ==============================================================================
# 8. 100% NATIVE INVISIBLE CYCLES INTERIOR LIGHTING (ZERO BAD VISIBLE LIGHTS!)
# ==============================================================================
def add_native_lights(coll: bpy.types.Collection, root_obj: bpy.types.Object):
    def add_area(name: str, loc: Vector, energy: float, sx: float, sy: float,
                 rgb=(1.0, 0.96, 0.90), rot_z: float = 0.0):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.color = rgb
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = (0.0, 0.0, rot_z)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        lo.visible_diffuse = True
        coll.objects.link(lo)
        lo.parent = root_obj

    for idx, us in enumerate((5.5, 11.5, 17.5)):
        add_area(f"L_Atrium_Monitor_{idx}", s_to_local(us, 11.80, 10.65), 620.0, 4.2, 2.2, (1.0, 0.92, 0.80), THETA_S)
        add_area(f"L_Atrium_1F_{idx}",      s_to_local(us, 11.80, 3.85),  360.0, 3.6, 2.0, (1.0, 0.95, 0.88), THETA_S)
    for lvl, z_l in [("1F", 3.85), ("2F", 7.60)]:
        for idx, (us, vs) in enumerate([(4.5, 3.5), (4.5, 7.0), (11.5, 3.5), (12.8, 7.2)]):
            add_area(f"L_Pav_{lvl}_{idx}", s_to_local(us, vs, z_l), 320.0, 2.8, 2.2, (1.0, 0.95, 0.88), THETA_S)
    for lvl, z_l in [("1F", 3.85), ("2F", 7.75)]:
        add_area(f"L_SE_{lvl}_A", s_to_local(19.9, 3.4, z_l), 280.0, 2.6, 2.4, (0.98, 0.97, 0.95), THETA_S)
        add_area(f"L_SE_{lvl}_B", s_to_local(19.9, 6.4, z_l), 280.0, 2.6, 2.4, (0.98, 0.97, 0.95), THETA_S)
    for idx, ly in enumerate((-9.5, -5.0, -0.5, 3.2)):
        add_area(f"L_Lect_{idx}", Vector((-5.0, ly, 7.20)), 520.0, 7.5, 2.2, (1.0, 0.95, 0.87), 0.0)
    for lvl, z_l in [("1F", 3.85), ("2F", 7.75)]:
        for idx, (lx, ly) in enumerate([(-8.4, 8.8), (-3.4, 8.8), (-8.4, 14.2), (-3.4, 14.2)]):
            add_area(f"L_NW_{lvl}_{idx}", Vector((lx, ly, z_l)), 290.0, 2.4, 2.0, (0.98, 0.98, 1.0), 0.0)
    for lvl, z_l in [("1F", 3.85), ("2F", 7.75)]:
        for idx, sm in enumerate((7.1, 13.3, 19.5, 25.7, 31.8)):
            add_area(f"L_EastOff_{lvl}_{idx}",  e_to_local(sm, 2.20, z_l), 220.0, 2.4, 1.8, (0.98, 0.97, 0.95), THETA_S)
            add_area(f"L_EastCorr_{lvl}_{idx}", e_to_local(sm, 5.65, z_l), 180.0, 2.2, 1.2, (0.98, 0.97, 0.95), THETA_S)
    for lvl, z_l in [("1F", 3.85), ("2F", 7.75)]:
        for idx, (rx, ry) in enumerate([(-8.2, 23.4), (-2.0, 23.4)]):
            add_area(f"L_Bath_{lvl}_{idx}", Vector((rx, ry, z_l)), 240.0, 2.2, 3.2, (0.98, 0.99, 1.0), 0.0)


# ==============================================================================
# 9. MAIN BUILD & SAVE (CLEAN MANIFEST CONTRACT, ZERO LEAKS, ALL TEXTURES PACKED)
# ==============================================================================
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes[0] if bpy.data.scenes else bpy.data.scenes.new("Scene")
    scene.name = "Scene"
    bpy.context.window.scene = scene

    coll = bpy.data.collections.new(f"Asset_{ASSET_ID}")
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(f"AssetRoot_{ASSET_ID}", None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    build_materials()

    g_ext = MeshGroup("MRGN_Ext")
    g_trim = MeshGroup("MRGN_Trim")
    g_glass = MeshGroup("MRGN_Glass")
    g_site = MeshGroup("MRGN_Site")
    g_int = MeshGroup("MRGN_Int")
    g_glass_int = MeshGroup("MRGN_GlassInt")
    g_furn = MeshGroup("MRGN_Furn")

    build_exterior_shell(g_ext, g_trim, g_glass, g_site)
    build_interior_structure(g_int, g_glass_int, g_trim)
    build_interior_furnishings(g_furn, g_trim, g_glass_int)

    for grp in (g_ext, g_trim, g_glass, g_site, g_int, g_glass_int, g_furn):
        grp.finalize(coll, root)

    add_native_lights(coll, root)

    bpy.ops.file.pack_all()
    for obj in list(bpy.data.objects):
        if obj.type in ("CAMERA", "FONT"):
            bpy.data.objects.remove(obj, do_unlink=True)

    os.makedirs(os.path.dirname(BLEND_PATH), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    verts = sum(len(o.data.vertices) for o in meshes)
    faces = sum(len(o.data.polygons) for o in meshes)
    print(f"SAVED {BLEND_PATH}: {len(meshes)} meshes, {verts} verts, {faces} faces, "
          f"{len(lights)} lights, {len(bpy.data.materials)} mats, {len(bpy.data.images)} packed images.")


if __name__ == "__main__":
    main()
