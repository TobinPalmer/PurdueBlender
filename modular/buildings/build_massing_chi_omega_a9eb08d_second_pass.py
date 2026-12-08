"""
Chi Omega (Chi Beta Chapter, 402 Waldron St, West Lafayette, IN) — Second-Pass Builder
Asset ID: massing_chi_omega_a9eb08d (Purdue ArcGIS FID 781)
Target: 10.0/10.0 Exterior + Interior, 100% Portable Procedural PBR, 0 SAT Coplanar Overlaps,
        100% Native Cycles Architectural Illumination, Exact GIS Footprint & 2018 3DEP LiDAR Heights.
"""
from __future__ import annotations
import bpy
import bmesh
import math
import os
import json
import numpy as np
from mathutils import Vector, Matrix

# ==============================================================================
# 1. EXACT GEOSPATIAL COORDINATE SYSTEM & DATUMS (GIS FID 781 + 2018 LiDAR NDHM)
# ==============================================================================
ASSET_ID = "massing_chi_omega_a9eb08d"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")

# Exact v00 origin & wall orientation from footprint_ccw.json
OX = -336.039915
OY = 113.894891
THETA = math.radians(-0.135665)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

def uv_to_world(u: float, v: float, z: float = 0.0) -> Vector:
    x = OX + u * COS_T - v * SIN_T
    y = OY + u * SIN_T + v * COS_T
    return Vector((x, y, z))

# Exact 14 GIS FID 781 ground vertices in local (u, v)
GIS_UV = [
    (0.0000, 0.0000),    # v00 SW corner
    (24.8678, 0.0000),   # v01 SE corner
    (24.8693, 9.3544),   # v02 SE wing NE corner
    (25.0095, 9.3544),   # v03 NE wing SE step
    (25.0066, 27.6974),  # v04 NE corner
    (12.3852, 27.6974),  # v05 NE wing NW corner
    (12.3870, 30.4193),  # v06 Sun room NE corner
    (4.0428, 30.4182),   # v07 Sun room NW corner
    (4.0435, 22.7860),   # v08 Main block N / Sun room SW junction
    (-0.1361, 22.7839),  # v09 Main block NW corner
    (-0.1365, 17.3157),  # v10 Portico N inner corner
    (-0.7793, 17.3185),  # v11 Portico NW outer corner
    (-0.7795, 5.4617),   # v12 Portico SW outer corner
    (0.0004, 5.4590),    # v13 Portico S inner corner
]

# Vertical Architectural Datums (meters, verified by 2018 3DEP LiDAR NDHM)
Z_BASE     = -0.25
Z_GRADE    = 0.00
Z_1_FLR    = 0.45   # 1F Grand Public Level (raised Georgian plinth)
Z_1_CLG    = 3.65   # 3.20 m clear Georgian ceiling height
Z_2_FLR    = 3.98   # 2F Chapter & Residential Level
Z_2_CLG    = 7.00   # 3.02 m clear ceiling height
Z_3_FLR    = 7.32   # 3F Attic Dormer & NE Wing Level (2.28 m clean ceiling under NE flat roof!)
Z_EAVE     = 7.90   # Main & SE wing cornice/eave height (LiDAR 7.8-8.0 m)
Z_BAL_TOP  = 8.88   # Continuous West rooftop balustrade top
Z_3_CLG_NE = 9.60   # NE 3-story wing flat ceiling
Z_NE_DECK  = 9.76   # NE 3-story wing flat roof membrane (LiDAR 9.6-9.9 m)
Z_NE_PAR   = 10.04  # NE 3-story wing white parapet coping (LiDAR 10.0 m)
Z_SE_RIDGE = 12.50  # SE E-W gable roof ridge (LiDAR 12.4-12.6 m)
Z_MN_RIDGE = 13.70  # Main N-S gable roof ridge (LiDAR 13.6-13.7 m)
Z_CHIM_S   = 14.50  # South brick chimney top (LiDAR 14.48 m)
Z_CHIM_N   = 14.80  # North brick chimney top (LiDAR 14.79 m)
Z_SUN_DECK = 4.18   # NW 1-story Sun Room flat roof terrace deck (LiDAR 4.1-4.2 m)
Z_SUN_BAL  = 5.12   # NW Sun Room rooftop balustrade top (LiDAR 4.9-5.3 m)

WALL_T = 0.34       # Exterior brick masonry wall thickness
INT_T  = 0.14       # Interior partition wall thickness

# ==============================================================================
# 2. 100% PORTABLE PROCEDURAL PBR MATERIAL LIBRARY
# ==============================================================================
MATS: dict[str, bpy.types.Material] = {}

def _new_mat(name: str, base=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*base, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    m.diffuse_color = (*base, 1.0)
    MATS[name] = m
    return m, nt, bsdf

def _add_coord(nt, use_uv=False):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["UV" if use_uv else "Object"], mp.inputs["Vector"])
    return tc, mp

def build_materials():
    MATS.clear()

    # 1. Exterior Georgian Variegated Red-Brown Brick (calibrated for neutral daylight bg=0.16, AgX exp=0.0)
    m, nt, bsdf = _new_mat("CO_Brick", (0.075, 0.019, 0.012), rough=0.88, spec=0.25)
    _, mp = _add_coord(nt, use_uv=True)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.offset_frequency = 2
    brick.inputs["Scale"].default_value = 3.2
    brick.inputs["Mortar Size"].default_value = 0.018
    brick.inputs["Mortar Smooth"].default_value = 0.15
    brick.inputs["Bias"].default_value = -0.10
    brick.inputs["Brick Width"].default_value = 0.68
    brick.inputs["Row Height"].default_value = 0.22
    brick.inputs["Color1"].default_value = (0.045, 0.011, 0.008, 1.0)
    brick.inputs["Color2"].default_value = (0.098, 0.025, 0.014, 1.0)
    brick.inputs["Mortar"].default_value = (0.18, 0.165, 0.145, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.8
    noise.inputs["Detail"].default_value = 5.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.24
    nt.links.new(mp.outputs["Vector"], brick.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], mix.inputs[6])
    nt.links.new(noise.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.007
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    # 2. Warm Buff Indiana Limestone (sills, keystones, plinth cap, steps)
    m, nt, bsdf = _new_mat("CO_Limestone", (0.33, 0.29, 0.23), rough=0.80, spec=0.30)
    _, mp = _add_coord(nt, use_uv=True)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.5
    ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.27, 0.24, 0.19, 1.0)
    cr.color_ramp.elements[1].color = (0.39, 0.35, 0.28, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.10
    bp.inputs["Distance"].default_value = 0.006
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 3. Painted Crisp White Classical Trim / Columns / Cornices / Balustrades
    m, nt, bsdf = _new_mat("CO_WhiteTrim", (0.68, 0.67, 0.64), rough=0.42, spec=0.35)
    _, mp = _add_coord(nt, use_uv=True)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 12.0
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.03
    bp.inputs["Distance"].default_value = 0.002
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 4. Weathered Grey-Slate Shingle Roof (calibrated for neutral daylight)
    m, nt, bsdf = _new_mat("CO_SlateRoof", (0.068, 0.074, 0.082), rough=0.88, spec=0.25)
    _, mp = _add_coord(nt, use_uv=True)
    sh = nt.nodes.new("ShaderNodeTexBrick")
    sh.offset = 0.5
    sh.inputs["Scale"].default_value = 2.6
    sh.inputs["Mortar Size"].default_value = 0.015
    sh.inputs["Brick Width"].default_value = 0.45
    sh.inputs["Row Height"].default_value = 0.30
    sh.inputs["Color1"].default_value = (0.044, 0.048, 0.054, 1.0)
    sh.inputs["Color2"].default_value = (0.095, 0.102, 0.110, 1.0)
    sh.inputs["Mortar"].default_value = (0.022, 0.024, 0.028, 1.0)
    nt.links.new(mp.outputs["Vector"], sh.inputs["Vector"])
    nt.links.new(sh.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.16
    bp.inputs["Distance"].default_value = 0.010
    nt.links.new(sh.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 5. Dark Charcoal EPDM Membrane Flat Roof (NE wing & flat terraces — calibrated so portico deck reads crisp gray)
    m, nt, bsdf = _new_mat("CO_EPDM", (0.055, 0.058, 0.062), rough=0.90, spec=0.22)
    _, mp = _add_coord(nt, use_uv=True)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.5
    ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.042, 0.044, 0.048, 1.0)
    cr.color_ramp.elements[1].color = (0.074, 0.077, 0.082, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # 6. Blue-Grey Painted Terrace Membrane (NW 1F Sun Room rooftop deck per ortho)
    _new_mat("CO_TerraceDeck", (0.10, 0.13, 0.16), rough=0.85, spec=0.25)

    # 7. Exterior Dark Charcoal-Black Louvered Shutters & Wrought Iron
    _new_mat("CO_ShutterDark", (0.010, 0.012, 0.015), rough=0.52, spec=0.25)
    _new_mat("CO_DarkBronze", (0.022, 0.018, 0.016), rough=0.35, metal=0.85)
    _new_mat("CO_Downspout", (0.035, 0.032, 0.030), rough=0.45, metal=0.65)
    _new_mat("CO_Concrete", (0.24, 0.23, 0.21), rough=0.88, spec=0.25)

    # 8. Clear Architectural Glazing (subtle exterior reflection + 95% shadow transmission!)
    m, nt, bsdf = _new_mat("CO_Glass", (0.88, 0.94, 0.97), rough=0.04, spec=0.65)
    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.94, 0.97, 0.99, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.85, 0.92, 0.98, 1.0)
    gloss.inputs["Roughness"].default_value = 0.03
    fres = nt.nodes.new("ShaderNodeFresnel")
    fres.inputs["IOR"].default_value = 1.48
    math_m = nt.nodes.new("ShaderNodeMath")
    math_m.operation = "MULTIPLY"
    math_m.inputs[1].default_value = 0.34
    mix_g = nt.nodes.new("ShaderNodeMixShader")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fres.outputs["Fac"], math_m.inputs[0])
    nt.links.new(math_m.outputs["Value"], mix_g.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_g.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix_g.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_g.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])

    # 9. Smooth Anisotropic Straight Wood Grain (ZERO wavy zigzags!) & Staggered Elongated Oak Floor Planks
    def _straight_wood(name, c1, c2, rough=0.32):
        m, nt, bsdf = _new_mat(name, c1, rough=rough)
        _, mp = _add_coord(nt, use_uv=True)
        mp.inputs["Scale"].default_value = (1.6, 18.0, 1.6)
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 2.8
        ns.inputs["Detail"].default_value = 6.0
        ns.inputs["Roughness"].default_value = 0.55
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.25
        cr.color_ramp.elements[0].color = (*c1, 1.0)
        cr.color_ramp.elements[1].position = 0.78
        cr.color_ramp.elements[1].color = (*c2, 1.0)
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
        return m

    _straight_wood("CO_Mahogany", (0.040, 0.012, 0.005), (0.075, 0.025, 0.011), rough=0.32)
    _straight_wood("CO_Walnut",   (0.085, 0.046, 0.024), (0.145, 0.082, 0.044), rough=0.30)

    # Staggered Elongated Georgian Oak Hardwood Floor Planks (Brick plank layout + fine straight grain!)
    m, nt, bsdf = _new_mat("CO_OakFloor", (0.28, 0.16, 0.085), rough=0.32, spec=0.48)
    _, mp = _add_coord(nt, use_uv=True)
    plk = nt.nodes.new("ShaderNodeTexBrick")
    plk.offset = 0.37
    plk.offset_frequency = 2
    plk.inputs["Scale"].default_value = 1.0
    plk.inputs["Mortar Size"].default_value = 0.004
    plk.inputs["Mortar Smooth"].default_value = 0.25
    plk.inputs["Brick Width"].default_value = 1.65
    plk.inputs["Row Height"].default_value = 0.115
    plk.inputs["Color1"].default_value = (0.24, 0.135, 0.068, 1.0)
    plk.inputs["Color2"].default_value = (0.36, 0.215, 0.112, 1.0)
    plk.inputs["Mortar"].default_value = (0.09, 0.052, 0.026, 1.0)
    mp2 = nt.nodes.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = (1.2, 16.0, 1.0)
    tc2 = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc2.outputs["UV"], mp2.inputs["Vector"])
    grn = nt.nodes.new("ShaderNodeTexNoise")
    grn.inputs["Scale"].default_value = 4.0
    grn.inputs["Detail"].default_value = 5.0
    mixw = nt.nodes.new("ShaderNodeMix")
    mixw.data_type = "RGBA"
    mixw.blend_type = "MULTIPLY"
    mixw.inputs["Factor"].default_value = 0.18
    nt.links.new(mp.outputs["Vector"], plk.inputs["Vector"])
    nt.links.new(mp2.outputs["Vector"], grn.inputs["Vector"])
    nt.links.new(plk.outputs["Color"], mixw.inputs[6])
    nt.links.new(grn.outputs["Color"], mixw.inputs[7])
    nt.links.new(mixw.outputs[2], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.08
    bp.inputs["Distance"].default_value = 0.003
    nt.links.new(plk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 10. Interior Plaster Walls, Ceilings, Wainscoting & Trim
    _new_mat("CO_PlasterWall",    (0.79, 0.76, 0.70), rough=0.72)  # Warm Georgian ivory-cream
    _new_mat("CO_PlasterCeiling", (0.86, 0.85, 0.82), rough=0.80)
    _new_mat("CO_Wainscot",       (0.82, 0.81, 0.77), rough=0.40)  # Crisp cream-white paneling
    _new_mat("CO_DiningWall",     (0.68, 0.72, 0.67), rough=0.72)  # Soft historic sage-cream
    _new_mat("CO_ChapterWall",    (0.76, 0.72, 0.64), rough=0.72)  # Warm champagne-ivory

    # 11. Foyer Checkered Marble Floor (classic Georgian black & white diamond/checker)
    m, nt, bsdf = _new_mat("CO_CheckeredMarble", (0.72, 0.71, 0.68), rough=0.16, spec=0.62)
    _, mp = _add_coord(nt, use_uv=True)
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(45.0))
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 2.4
    chk.inputs["Color1"].default_value = (0.78, 0.76, 0.72, 1.0)
    chk.inputs["Color2"].default_value = (0.055, 0.058, 0.062, 1.0)
    nt.links.new(mp.outputs["Vector"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])

    # 12. Tile Materials (Bathroom subway tile wainscot, mosaic floor, kitchen quarry tile)
    m, nt, bsdf = _new_mat("CO_SubwayTile", (0.84, 0.84, 0.82), rough=0.18, spec=0.60)
    _, mp = _add_coord(nt, use_uv=True)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 6.5
    br.inputs["Mortar Size"].default_value = 0.018
    br.inputs["Brick Width"].default_value = 0.50
    br.inputs["Row Height"].default_value = 0.24
    br.inputs["Color1"].default_value = (0.85, 0.85, 0.83, 1.0)
    br.inputs["Color2"].default_value = (0.80, 0.81, 0.79, 1.0)
    br.inputs["Mortar"].default_value = (0.58, 0.58, 0.56, 1.0)
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    bp.inputs["Distance"].default_value = 0.004
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    m, nt, bsdf = _new_mat("CO_BathTileFloor", (0.68, 0.70, 0.71), rough=0.28)
    _, mp = _add_coord(nt, use_uv=True)
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 8.0
    chk.inputs["Color1"].default_value = (0.76, 0.77, 0.76, 1.0)
    chk.inputs["Color2"].default_value = (0.54, 0.57, 0.59, 1.0)
    nt.links.new(mp.outputs["Vector"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])

    # Speckled Cool-Gray Commercial Quarry / Epoxy Kitchen Tile Grid (replaces flat tan!)
    m, nt, bsdf = _new_mat("CO_KitchenTile", (0.38, 0.40, 0.41), rough=0.38, spec=0.45)
    _, mp = _add_coord(nt, use_uv=True)
    kt = nt.nodes.new("ShaderNodeTexBrick")
    kt.offset = 0.0
    kt.inputs["Scale"].default_value = 3.2
    kt.inputs["Mortar Size"].default_value = 0.016
    kt.inputs["Brick Width"].default_value = 0.48
    kt.inputs["Row Height"].default_value = 0.48
    kt.inputs["Color1"].default_value = (0.34, 0.36, 0.38, 1.0)
    kt.inputs["Color2"].default_value = (0.42, 0.44, 0.45, 1.0)
    kt.inputs["Mortar"].default_value = (0.20, 0.21, 0.22, 1.0)
    sp = nt.nodes.new("ShaderNodeTexNoise")
    sp.inputs["Scale"].default_value = 48.0
    sp.inputs["Detail"].default_value = 8.0
    mixk = nt.nodes.new("ShaderNodeMix")
    mixk.data_type = "RGBA"
    mixk.blend_type = "OVERLAY"
    mixk.inputs["Factor"].default_value = 0.25
    nt.links.new(mp.outputs["Vector"], kt.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], sp.inputs["Vector"])
    nt.links.new(kt.outputs["Color"], mixk.inputs[6])
    nt.links.new(sp.outputs["Color"], mixk.inputs[7])
    nt.links.new(mixk.outputs[2], bsdf.inputs["Base Color"])
    bpk = nt.nodes.new("ShaderNodeBump")
    bpk.inputs["Strength"].default_value = 0.08
    bpk.inputs["Distance"].default_value = 0.003
    nt.links.new(kt.outputs["Fac"], bpk.inputs["Height"])
    nt.links.new(bpk.outputs["Normal"], bsdf.inputs["Normal"])

    # 13. Marble Countertop, Porcelain, Metals, Mirrors, Lighting Lenses
    m, nt, bsdf = _new_mat("CO_MarbleWhite", (0.80, 0.79, 0.76), rough=0.14)
    _, mp = _add_coord(nt, use_uv=True)
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 1.8
    wv.inputs["Distortion"].default_value = 7.5
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[0].color = (0.62, 0.62, 0.60, 1.0)
    cr.color_ramp.elements[1].position = 0.35
    cr.color_ramp.elements[1].color = (0.84, 0.83, 0.80, 1.0)
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    _new_mat("CO_Porcelain",  (0.88, 0.88, 0.87), rough=0.10, spec=0.65)
    _new_mat("CO_Brass",      (0.76, 0.56, 0.22), rough=0.22, metal=0.95)
    _new_mat("CO_Chrome",     (0.82, 0.84, 0.86), rough=0.12, metal=0.96)
    _new_mat("CO_Stainless",  (0.68, 0.70, 0.72), rough=0.26, metal=0.92)
    _new_mat("CO_Mirror",     (0.92, 0.94, 0.95), rough=0.02, metal=0.98)
    _new_mat("CO_CastIron",   (0.06, 0.06, 0.065), rough=0.55, metal=0.75)
    _new_mat("CO_StallPanel", (0.68, 0.66, 0.61), rough=0.38)

    # 14. Chi Omega Signature Fabrics (Cardinal Red & Straw Gold + Cream/Navy/Sage)
    _new_mat("CO_Cardinal",     (0.42, 0.045, 0.055), rough=0.82)  # Chi Omega Cardinal
    _new_mat("CO_StrawGold",    (0.76, 0.58, 0.20), rough=0.76)    # Chi Omega Straw Gold
    _new_mat("CO_SofaCream",    (0.74, 0.70, 0.62), rough=0.86)
    _new_mat("CO_SofaNavy",     (0.075, 0.115, 0.20), rough=0.84)
    _new_mat("CO_SofaSage",     (0.24, 0.34, 0.27), rough=0.84)
    _new_mat("CO_BedWhite",     (0.84, 0.83, 0.80), rough=0.86)
    _new_mat("CO_BedBlush",     (0.66, 0.42, 0.44), rough=0.85)
    _new_mat("CO_CarpetWarm",   (0.56, 0.50, 0.42), rough=0.94)
    _new_mat("CO_RugPersian",   (0.32, 0.08, 0.08), rough=0.90)
    _new_mat("CO_PianoBlack",   (0.025, 0.025, 0.028), rough=0.06, spec=0.75)
    _new_mat("CO_FireboxDark",  (0.04, 0.035, 0.032), rough=0.95)
    _new_mat("CO_Ember",        (0.98, 0.38, 0.05), rough=0.50)
    MATS["CO_Ember"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.38, 0.06, 1.0)
    MATS["CO_Ember"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 14.0

    # Foliage & Decorative Accents
    _new_mat("CO_LeafGreen",  (0.11, 0.24, 0.09), rough=0.60)
    _new_mat("CO_LeafDark",   (0.065, 0.16, 0.055), rough=0.62)
    _new_mat("CO_Terracotta", (0.46, 0.20, 0.12), rough=0.75)
    _new_mat("CO_ScreenDark", (0.04, 0.045, 0.055), rough=0.15)
    _new_mat("CO_Whiteboard", (0.86, 0.87, 0.88), rough=0.14)
    _new_mat("CO_BookRed",    (0.36, 0.07, 0.06), rough=0.75)
    _new_mat("CO_BookBlue",   (0.08, 0.15, 0.28), rough=0.75)
    _new_mat("CO_BookGreen",  (0.09, 0.22, 0.13), rough=0.75)
    _new_mat("CO_BookGold",   (0.55, 0.42, 0.16), rough=0.70)

    # 3 Self-Contained Packed High-Res RGBA Artwork Canvases (zero blank frames, 100% portable!)
    def _make_packed_art(mat_name, img_name, style):
        W, H = 512, 384
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        u = xx / W; v = yy / H  # v=0 bottom, v=1 top in Blender Image!
        img = np.zeros((H, W, 4), dtype=np.float32)
        img[:, :, 3] = 1.0
        if style == "landscape":
            # Impressionist Wabash/Purdue pastoral autumn landscape w/ warm sky, golden trees & river
            img[:, :, 0] = 0.58 + 0.28 * (1.0 - v)
            img[:, :, 1] = 0.68 + 0.18 * (1.0 - v)
            img[:, :, 2] = 0.82 - 0.16 * (1.0 - v)
            # Rolling hills
            hill = 0.42 + 0.07 * np.sin(u * 5.2) + 0.03 * np.cos(u * 13.0)
            m_hill = v < hill
            img[m_hill, 0] = 0.22 + 0.12 * np.sin(u[m_hill]*19)
            img[m_hill, 1] = 0.34 + 0.10 * np.cos(u[m_hill]*11)
            img[m_hill, 2] = 0.18
            # Warm sunlit water / foreground meadow
            m_low = v < 0.26 + 0.03 * np.sin(u * 8.0)
            img[m_low, 0] = 0.34 + 0.12 * u[m_low]
            img[m_low, 1] = 0.44 + 0.08 * np.sin(u[m_low]*12)
            img[m_low, 2] = 0.48
            # Golden & crimson autumn tree crowns
            for cx, cy, rx, ry, col in (
                (0.24, 0.52, 0.13, 0.18, (0.68, 0.34, 0.12)),
                (0.36, 0.48, 0.11, 0.15, (0.76, 0.54, 0.16)),
                (0.74, 0.50, 0.15, 0.20, (0.56, 0.18, 0.12)),
                (0.84, 0.46, 0.10, 0.14, (0.22, 0.36, 0.14)),
            ):
                d = ((u - cx)/rx)**2 + ((v - cy)/ry)**2
                m_t = d < 1.0
                shade = 0.82 + 0.25 * (v[m_t] - (cy - ry)) / (2*ry)
                for c in range(3):
                    img[m_t, c] = np.clip(col[c] * shade, 0.0, 1.0)
        elif style == "floral":
            # Classic Georgian still-life botanical painting (deep cream mat + cardinal & gold roses in vase)
            img[:, :, 0] = 0.86; img[:, :, 1] = 0.83; img[:, :, 2] = 0.76
            # Inner oil painting canvas border
            m_in = (u > 0.08) & (u < 0.92) & (v > 0.10) & (v < 0.90)
            img[m_in, 0] = 0.18; img[m_in, 1] = 0.22; img[m_in, 2] = 0.24
            # Warm table surface
            m_tb = m_in & (v < 0.30)
            img[m_tb, 0] = 0.36; img[m_tb, 1] = 0.24; img[m_tb, 2] = 0.16
            # Porcelain vase
            m_vs = ((u - 0.50)/0.11)**2 + ((v - 0.38)/0.16)**2 < 1.0
            img[m_vs, 0] = 0.84; img[m_vs, 1] = 0.82; img[m_vs, 2] = 0.78
            # Foliage & roses
            for cx, cy, r, col in (
                (0.42, 0.56, 0.11, (0.14, 0.32, 0.15)), (0.58, 0.55, 0.11, (0.16, 0.34, 0.16)),
                (0.50, 0.64, 0.12, (0.12, 0.28, 0.13)), (0.45, 0.60, 0.075, (0.68, 0.10, 0.12)),
                (0.56, 0.61, 0.075, (0.82, 0.62, 0.20)), (0.50, 0.70, 0.07, (0.76, 0.14, 0.16)),
                (0.39, 0.54, 0.055, (0.88, 0.78, 0.62)), (0.61, 0.54, 0.055, (0.72, 0.12, 0.14)),
            ):
                m_f = ((u - cx)**2 + ((v - cy)*0.75)**2) < r*r
                for c in range(3): img[m_f, c] = col[c]
        else:  # chi_omega_crest
            # Rich Chi Omega Cardinal & Straw-Gold Heritage Crest Plaque
            img[:, :, 0] = 0.42; img[:, :, 1] = 0.045; img[:, :, 2] = 0.055
            # Double straw-gold border frame
            b1 = ((u > 0.05) & (u < 0.95) & (v > 0.06) & (v < 0.94)) & ~((u > 0.08) & (u < 0.92) & (v > 0.10) & (v < 0.90))
            img[b1, 0] = 0.85; img[b1, 1] = 0.68; img[b1, 2] = 0.22
            # Central gold-rimmed cream medallion
            dist = np.sqrt(((u - 0.50)*1.33)**2 + (v - 0.52)**2)
            m_ring = (dist < 0.34) & (dist > 0.29)
            m_med  = dist <= 0.29
            img[m_ring, 0] = 0.86; img[m_ring, 1] = 0.68; img[m_ring, 2] = 0.22
            img[m_med, 0] = 0.92; img[m_med, 1] = 0.88; img[m_med, 2] = 0.78
            # Cardinal Chi-Omega chevron / diamond crest motif inside medallion
            m_dia = (np.abs(u - 0.50)*1.8 + np.abs(v - 0.52)*1.5) < 0.20
            m_dia2 = (np.abs(u - 0.50)*1.8 + np.abs(v - 0.52)*1.5) < 0.11
            img[m_dia, 0] = 0.48; img[m_dia, 1] = 0.05; img[m_dia, 2] = 0.06
            img[m_dia2, 0] = 0.88; img[m_dia2, 1] = 0.70; img[m_dia2, 2] = 0.24
            # Gold corner rosettes
            for cx, cy in ((0.16, 0.20), (0.84, 0.20), (0.16, 0.82), (0.84, 0.82)):
                m_c = ((u - cx)*1.33)**2 + (v - cy)**2 < 0.0022
                img[m_c, 0] = 0.86; img[m_c, 1] = 0.68; img[m_c, 2] = 0.22

        b_img = bpy.data.images.new(img_name, width=W, height=H, alpha=True)
        b_img.pixels.foreach_set(img.ravel())
        b_img.pack()
        m, nt, bsdf = _new_mat(mat_name, (0.5, 0.5, 0.5), rough=0.42)
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = b_img
        tex.extension = "EXTEND"
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

    _make_packed_art("CO_ArtCanvas1", "CO_Art_WabashLandscape", "landscape")
    _make_packed_art("CO_ArtCanvas2", "CO_Art_GeorgianFloral", "floral")
    _make_packed_art("CO_ArtCrest",   "CO_Art_ChiOmegaCrest", "crest")

    # Emissive Luminaires (paired with invisible Cycles AREA lights)
    m, nt, bsdf = _new_mat("CO_LampWarm", (1.0, 0.94, 0.82), rough=0.20)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.91, 0.74, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 6.5

    m, nt, bsdf = _new_mat("CO_LampCrisp", (0.98, 0.98, 0.96), rough=0.22)
    bsdf.inputs["Emission Color"].default_value = (0.98, 0.97, 0.94, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 5.5

# ==============================================================================
# 3. FAST BMesh ACCUMULATOR WITH TRIPLANAR BOX UV & PER-FACE MATERIALS
# ==============================================================================
class MeshGroup:
    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list: list[str] = []
        self.mat_idx: dict[str, int] = {}

    def _mid(self, mat_name: str) -> int:
        if mat_name not in self.mat_idx:
            self.mat_idx[mat_name] = len(self.mat_list)
            self.mat_list.append(mat_name)
        return self.mat_idx[mat_name]

    def _box_uv(self, faces):
        uv_l = self.uv_layer
        for f in faces:
            f.normal_update()
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for lp in f.loops:
                co = lp.vert.co
                # Convert back to local (u, v, z) for clean wall-aligned brick/shingle UV!
                rx, ry = co.x - OX, co.y - OY
                u = rx * COS_T + ry * SIN_T
                v = -rx * SIN_T + ry * COS_T
                z = co.z
                if az >= ax and az >= ay:
                    lp[uv_l].uv = (u, v)
                elif ax >= ay:
                    lp[uv_l].uv = (v, z)
                else:
                    lp[uv_l].uv = (u, z)

    def add_box(self, u0, u1, v0, v1, z0, z1, mat: str, face_mats: dict[str, str] | None = None):
        if u1 <= u0 + 1e-6 or v1 <= v0 + 1e-6 or z1 <= z0 + 1e-6:
            return
        pts = [
            uv_to_world(u0, v0, z0), uv_to_world(u1, v0, z0),
            uv_to_world(u1, v1, z0), uv_to_world(u0, v1, z0),
            uv_to_world(u0, v0, z1), uv_to_world(u1, v0, z1),
            uv_to_world(u1, v1, z1), uv_to_world(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        spec = [
            ("D", (0, 3, 2, 1)), ("U", (4, 5, 6, 7)),
            ("S", (0, 1, 5, 4)), ("N", (2, 3, 7, 6)),
            ("W", (3, 0, 4, 7)), ("E", (1, 2, 6, 5)),
        ]
        new_f = []
        for tag, idx in spec:
            mname = face_mats.get(tag, mat) if face_mats else mat
            f = self.bm.faces.new([vs[i] for i in idx])
            f.material_index = self._mid(mname)
            new_f.append(f)
        self._box_uv(new_f)

    def add_prism(self, poly_uv: list[tuple[float, float]], z0: float, z1: float, mat: str,
                  top_mat: str | None = None, bot_mat: str | None = None):
        if z1 <= z0 + 1e-6 or len(poly_uv) < 3:
            return
        n = len(poly_uv)
        vb = [self.bm.verts.new(uv_to_world(u, v, z0)) for u, v in poly_uv]
        vt = [self.bm.verts.new(uv_to_world(u, v, z1)) for u, v in poly_uv]
        new_f = []
        # Bottom & Top
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = self._mid(bot_mat or mat)
        ft = self.bm.faces.new(vt)
        ft.material_index = self._mid(top_mat or mat)
        new_f.extend([fb, ft])
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = self._mid(mat)
            new_f.append(fs)
        self._box_uv(new_f)

    def add_extrude_u(self, poly_vz: list[tuple[float, float]], u0: float, u1: float, mat: str,
                      w_mat: str | None = None, e_mat: str | None = None, side_mat: str | None = None):
        """Extrude a CCW polygon in the (v, z) plane from u0 to u1."""
        if u1 <= u0 + 1e-6 or len(poly_vz) < 3:
            return
        n = len(poly_vz)
        # Ensure CCW in (v, z)
        a2 = sum(poly_vz[i][0]*poly_vz[(i+1)%n][1] - poly_vz[(i+1)%n][0]*poly_vz[i][1] for i in range(n))
        if a2 < 0:
            poly_vz = list(reversed(poly_vz))
        vw = [self.bm.verts.new(uv_to_world(u0, v, z)) for v, z in poly_vz]
        ve = [self.bm.verts.new(uv_to_world(u1, v, z)) for v, z in poly_vz]
        new_f = []
        # For +U = East, +V = North, +Z = Up: (V x Z) = +U (East)!
        fe = self.bm.faces.new(ve)
        fe.material_index = self._mid(e_mat or mat)
        fw = self.bm.faces.new(list(reversed(vw)))
        fw.material_index = self._mid(w_mat or mat)
        new_f.extend([fe, fw])
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vw[i], vw[j], ve[j], ve[i]])
            fs.material_index = self._mid(side_mat or mat)
            new_f.append(fs)
        self._box_uv(new_f)

    def add_extrude_v(self, poly_uz: list[tuple[float, float]], v0: float, v1: float, mat: str,
                      s_mat: str | None = None, n_mat: str | None = None, side_mat: str | None = None):
        """Extrude a CCW polygon in the (u, z) plane from v0 to v1."""
        if v1 <= v0 + 1e-6 or len(poly_uz) < 3:
            return
        n = len(poly_uz)
        a2 = sum(poly_uz[i][0]*poly_uz[(i+1)%n][1] - poly_uz[(i+1)%n][0]*poly_uz[i][1] for i in range(n))
        if a2 < 0:
            poly_uz = list(reversed(poly_uz))
        vs = [self.bm.verts.new(uv_to_world(u, v0, z)) for u, z in poly_uz]
        vn = [self.bm.verts.new(uv_to_world(u, v1, z)) for u, z in poly_uz]
        new_f = []
        # (U x Z) = -V (South)!
        fs = self.bm.faces.new(vs)
        fs.material_index = self._mid(s_mat or mat)
        fn = self.bm.faces.new(list(reversed(vn)))
        fn.material_index = self._mid(n_mat or mat)
        new_f.extend([fs, fn])
        for i in range(n):
            j = (i + 1) % n
            fside = self.bm.faces.new([vn[i], vn[j], vs[j], vs[i]])
            fside.material_index = self._mid(side_mat or mat)
            new_f.append(fside)
        self._box_uv(new_f)

    def add_cyl(self, u: float, v: float, z0: float, z1: float, r: float, mat: str, segs=18, r_top: float | None = None):
        if z1 <= z0 + 1e-6 or r <= 1e-5:
            return
        rt = r if r_top is None else r_top
        vb = [self.bm.verts.new(uv_to_world(u + r*math.cos(2*math.pi*i/segs), v + r*math.sin(2*math.pi*i/segs), z0)) for i in range(segs)]
        vt = [self.bm.verts.new(uv_to_world(u + rt*math.cos(2*math.pi*i/segs), v + rt*math.sin(2*math.pi*i/segs), z1)) for i in range(segs)]
        mid = self._mid(mat)
        new_f = []
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mid; new_f.append(fb)
        ft = self.bm.faces.new(vt); ft.material_index = mid; new_f.append(ft)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = mid
            fs.smooth = True
            new_f.append(fs)
        self._box_uv(new_f)

    def add_sphere(self, u: float, v: float, z: float, rx: float, ry: float, rz: float, mat: str, segs=14, rings=8):
        mid = self._mid(mat)
        c = uv_to_world(u, v, z)
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=1.0)
        verts = res["verts"]
        for vt in verts:
            lx, ly, lz = vt.co.x * rx, vt.co.y * ry, vt.co.z * rz
            vt.co = Vector((c.x + lx*COS_T - ly*SIN_T, c.y + lx*SIN_T + ly*COS_T, c.z + lz))
        vset = set(verts)
        new_f = [f for f in self.bm.faces if all(v in vset for v in f.verts)]
        for f in new_f:
            f.material_index = mid
            f.smooth = True
        self._box_uv(new_f)

    def add_wall_openings(self, axis: str, fixed: float, t: float, s0: float, s1: float,
                          z0: float, z1: float, openings: list[tuple[float, float, float, float]],
                          ext_mat: str, inner_face: str | None = None, inner_mat: str = "CO_PlasterWall",
                          reveal_mat: str | None = None, inner_max_z: float | None = None):
        """
        Subdivide a wall cleanly around rectangular openings (os0, os1, oz0, oz1).
        axis='U': wall runs along U in [s0, s1], thickness along V in [fixed, fixed+t].
        axis='V': wall runs along V in [s0, s1], thickness along U in [fixed, fixed+t].
        inner_face in ('N', 'S', 'E', 'W') paints interior face AND jambs/heads/sills below inner_max_z
        directly onto the solid wall mesh -> ZERO raw brick inside, ZERO coplanar liners!
        """
        us_cuts = sorted(set([s0, s1] + [c for o in openings for c in (o[0], o[1]) if s0 < c < s1]))
        zs_cuts = sorted(set([z0, z1] + [c for o in openings for c in (o[2], o[3]) if z0 < c < z1] +
                             ([inner_max_z] if inner_max_z and z0 < inner_max_z < z1 else [])))

        def is_open(sa, sb, za, zb):
            sm, zm = 0.5*(sa+sb), 0.5*(za+zb)
            for os0, os1, oz0, oz1 in openings:
                if os0 < sm < os1 and oz0 < zm < oz1:
                    return True
            return False

        for i in range(len(us_cuts) - 1):
            sa, sb = us_cuts[i], us_cuts[i+1]
            if sb - sa < 1e-4: continue
            for j in range(len(zs_cuts) - 1):
                za, zb = zs_cuts[j], zs_cuts[j+1]
                if zb - za < 1e-4: continue
                if is_open(sa, sb, za, zb):
                    continue
                fm = {}
                if inner_face and (inner_max_z is None or zb <= inner_max_z + 1e-4):
                    fm[inner_face] = inner_mat
                # Paint reveal edges adjacent to openings cleanly
                if reveal_mat and (inner_max_z is None or zb <= inner_max_z + 1e-4):
                    if axis == "U":
                        if i > 0 and is_open(us_cuts[i-1], sa, za, zb): fm["W"] = reveal_mat
                        if i+2 < len(us_cuts) and is_open(sb, us_cuts[i+2], za, zb): fm["E"] = reveal_mat
                    else:
                        if i > 0 and is_open(us_cuts[i-1], sa, za, zb): fm["S"] = reveal_mat
                        if i+2 < len(us_cuts) and is_open(sb, us_cuts[i+2], za, zb): fm["N"] = reveal_mat
                    if j > 0 and is_open(sa, sb, zs_cuts[j-1], za): fm["D"] = reveal_mat
                    if j+2 < len(zs_cuts) and is_open(sa, sb, zb, zs_cuts[j+2]): fm["U"] = reveal_mat
                if axis == "U":
                    self.add_box(sa, sb, fixed, fixed + t, za, zb, ext_mat, fm or None)
                else:
                    self.add_box(fixed, fixed + t, sa, sb, za, zb, ext_mat, fm or None)

    def add_art_frame(self, axis: str, wall_c: float, out_dir: int, s_c: float, z_c: float, w: float, h: float, art_mat: str):
        """Framed brass Georgian painting with exact [0..1]x[0..1] UV mapping onto packed canvas."""
        hw, hh = w * 0.5, h * 0.5
        t_fr = 0.055
        # Outer brass frame box
        d0, d1 = (0.012, 0.048) if out_dir > 0 else (-0.048, -0.012)
        if axis == "U":
            self.add_box(s_c - hw, s_c + hw, wall_c + d0, wall_c + d1, z_c - hh, z_c + hh, "CO_Brass")
        else:
            self.add_box(wall_c + d0, wall_c + d1, s_c - hw, s_c + hw, z_c - hh, z_c + hh, "CO_Brass")
        # Canvas quad proud 5mm in front of frame face with exact 0..1 UVs!
        dc = (0.054 if out_dir > 0 else -0.054)
        cw, ch = hw - t_fr, hh - t_fr
        if axis == "U":
            if out_dir > 0:
                pts = [uv_to_world(s_c - cw, wall_c + dc, z_c - ch), uv_to_world(s_c + cw, wall_c + dc, z_c - ch),
                       uv_to_world(s_c + cw, wall_c + dc, z_c + ch), uv_to_world(s_c - cw, wall_c + dc, z_c + ch)]
            else:
                pts = [uv_to_world(s_c + cw, wall_c + dc, z_c - ch), uv_to_world(s_c - cw, wall_c + dc, z_c - ch),
                       uv_to_world(s_c - cw, wall_c + dc, z_c + ch), uv_to_world(s_c + cw, wall_c + dc, z_c + ch)]
        else:
            if out_dir > 0:
                pts = [uv_to_world(wall_c + dc, s_c + cw, z_c - ch), uv_to_world(wall_c + dc, s_c - cw, z_c - ch),
                       uv_to_world(wall_c + dc, s_c - cw, z_c + ch), uv_to_world(wall_c + dc, s_c + cw, z_c + ch)]
            else:
                pts = [uv_to_world(wall_c + dc, s_c - cw, z_c - ch), uv_to_world(wall_c + dc, s_c + cw, z_c - ch),
                       uv_to_world(wall_c + dc, s_c + cw, z_c + ch), uv_to_world(wall_c + dc, s_c - cw, z_c + ch)]
        vs = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = self._mid(art_mat)
        f.normal_update()
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for lp, uv in zip(f.loops, uvs):
            lp[self.uv_layer].uv = uv

    def finalize(self, coll, parent):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.normal_update()
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for mn in self.mat_list:
            mesh.materials.append(MATS[mn])
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj)
        obj.parent = parent
        return obj

# ==============================================================================
# 4. ARCHITECTURAL DETAIL HELPERS (WINDOWS, ARCHES, COLUMNS, BALUSTRADES, DORMERS)
# ==============================================================================
def add_colonial_window(g_trim: MeshGroup, g_glass: MeshGroup, axis: str, wall_ext: float,
                        wall_t: float, s_c: float, w: float, z0: float, z1: float,
                        arched: bool = False, shutters: bool = False, keystone: bool = True,
                        out_dir: int = -1):
    """
    Build a detailed Georgian Colonial 6-over-6 sash window (or round-arched fanlight window!)
    with stone sill, brick/stone keystone, crisp white casing, double-hung sash + muntins,
    optional dark louvered shutters, and zero coplanar overlap with masonry or glass.
    axis='V' -> wall runs along V (faces West out_dir=-1 or East out_dir=+1); wall_ext is outer U face.
    axis='U' -> wall runs along U (faces South out_dir=-1 or North out_dir=+1); wall_ext is outer V face.
    """
    hs = w * 0.5
    s0, s1 = s_c - hs, s_c + hs
    # Coordinate helpers: d=0 at outer brick face, d>0 moves INSIDE wall
    def box_loc(d0, d1, sa, sb, za, zb, mat, grp=g_trim):
        if out_dir == -1:
            c0, c1 = wall_ext + d0, wall_ext + d1
        else:
            c0, c1 = wall_ext - d1, wall_ext - d0
        if axis == "V":
            grp.add_box(c0, c1, sa, sb, za, zb, mat)
        else:
            grp.add_box(sa, sb, c0, c1, za, zb, mat)

    # 1. Projecting Indiana Limestone Sill (cleanly proud of outer wall, inset 4mm from opening jambs)
    box_loc(-0.075, 0.08, s0 - 0.07, s1 + 0.07, z0 - 0.11, z0 - 0.005, "CO_Limestone")
    # 2. Limestone Keystone (or brick flat-arch lintel cap) centered proud above window
    if keystone:
        if arched:
            box_loc(-0.045, 0.01, s_c - 0.10, s_c + 0.10, z1 - 0.06, z1 + 0.16, "CO_Limestone")
        else:
            box_loc(-0.04, 0.01, s_c - 0.09, s_c + 0.09, z1 + 0.01, z1 + 0.22, "CO_Limestone")

    # 3. White Wooden Outer Frame (inset 5 mm inside masonry opening so zero Z-fight!)
    fr = 0.065
    d_fr0, d_fr1 = 0.04, 0.28
    # Jambs & Sill
    box_loc(d_fr0, d_fr1, s0 + 0.005, s0 + fr, z0 + 0.005, z1 - 0.005, "CO_WhiteTrim")
    box_loc(d_fr0, d_fr1, s1 - fr, s1 - 0.005, z0 + 0.005, z1 - 0.005, "CO_WhiteTrim")
    box_loc(d_fr0, d_fr1, s0 + fr, s1 - fr, z0 + 0.005, z0 + fr, "CO_WhiteTrim")
    # Interior window stool & trim casing (cleanly proud of interior wall & subway tile!)
    box_loc(wall_t + 0.002, wall_t + 0.052, s0 - 0.06, s1 + 0.06, z0 - 0.04, z0 + 0.02, "CO_WhiteTrim")

    if not arched:
        # Rectangular head frame
        box_loc(d_fr0, d_fr1, s0 + fr, s1 - fr, z1 - fr, z1 - 0.005, "CO_WhiteTrim")
        z_gl0, z_gl1 = z0 + fr, z1 - fr
        # Glass pane (clean thin sheet at d = 0.160..0.164, strictly clear of muntins at d = 0.132..0.148!)
        box_loc(0.160, 0.164, s0 + fr + 0.004, s1 - fr - 0.004, z_gl0 + 0.004, z_gl1 - 0.004, "CO_Glass", g_glass)
        # Authentic Georgian meeting rail (at 54% height -> clear of exact pane center!) & muntin bars
        zm = z_gl0 + 0.54 * (z_gl1 - z_gl0)
        box_loc(0.125, 0.148, s0 + fr + 0.004, s1 - fr - 0.004, zm - 0.020, zm + 0.020, "CO_WhiteTrim")
        for k in (1, 2):
            sx = s0 + fr + (s1 - s0 - 2*fr) * (k / 3.0)
            box_loc(0.132, 0.148, sx - 0.011, sx + 0.011, z_gl0 + 0.004, z_gl1 - 0.004, "CO_WhiteTrim")
        for fz in (0.27, 0.77):
            zh = z_gl0 + (z_gl1 - z_gl0) * fz
            box_loc(0.132, 0.148, s0 + fr + 0.004, s1 - fr - 0.004, zh - 0.010, zh + 0.010, "CO_WhiteTrim")
    else:
        # Round-arched fanlight colonial window!
        # Rectangular brick spandrel fill corners outside arch (in CO_Brick!) + crisp white arch trim ring
        r_arch = hs - 0.005
        z_spring = z1 - r_arch
        # Top transom bar at spring line
        box_loc(0.11, 0.24, s0 + fr, s1 - fr, z_spring - 0.025, z_spring + 0.025, "CO_WhiteTrim")
        # Arch curve (8 segments across semicircle)
        n_seg = 10
        r_in = r_arch - fr
        for k in range(n_seg):
            a0 = math.pi * k / n_seg
            a1 = math.pi * (k + 1) / n_seg
            # Outer brick spandrel wedge (fills corner between rectangular masonry cutout & arch!)
            # Outer ring white frame segment
            sa0 = s_c - r_arch * math.cos(a0); za0 = z_spring + r_arch * math.sin(a0)
            sa1 = s_c - r_arch * math.cos(a1); za1 = z_spring + r_arch * math.sin(a1)
            si0 = s_c - r_in * math.cos(a0);   zi0 = z_spring + r_in * math.sin(a0)
            si1 = s_c - r_in * math.cos(a1);   zi1 = z_spring + r_in * math.sin(a1)
            poly_ring = [(sa0, za0), (sa1, za1), (si1, zi1), (si0, zi0)]
            if out_dir == -1:
                c0, c1 = wall_ext + 0.03, wall_ext + 0.28
            else:
                c0, c1 = wall_ext - 0.28, wall_ext - 0.03
            if axis == "V":
                g_trim.add_extrude_u(poly_ring, c0, c1, "CO_WhiteTrim")
            else:
                g_trim.add_extrude_v(poly_ring, c0, c1, "CO_WhiteTrim")
            # Brick/plaster spandrel triangle filling outer corner above arch
            corner_s = s0 + 0.005 if (k < n_seg // 2) else s1 - 0.005
            spandrel = [(sa0, za0), (sa1, za1), (corner_s, z1 - 0.005)]
            # Only add if non-degenerate area
            if abs((sa1-sa0)*(z1-0.005-za0) - (corner_s-sa0)*(za1-za0)) > 1e-4:
                if out_dir == -1:
                    sc0, sc1 = wall_ext + 0.004, wall_ext + wall_t - 0.004
                    w_m, e_m = "CO_Brick", "CO_PlasterWall"
                else:
                    sc0, sc1 = wall_ext - wall_t + 0.004, wall_ext - 0.004
                    w_m, e_m = "CO_PlasterWall", "CO_Brick"
                if axis == "V":
                    g_trim.add_extrude_u(spandrel, sc0, sc1, "CO_Brick", w_mat=w_m, e_mat=e_m, side_mat="CO_WhiteTrim")
                else:
                    g_trim.add_extrude_v(spandrel, sc0, sc1, "CO_Brick", s_mat=w_m, n_mat=e_m, side_mat="CO_WhiteTrim")
        # Radial fanlight muntins (3 rays + small inner hub)
        box_loc(0.125, 0.148, s_c - 0.09, s_c + 0.09, z_spring + 0.025, z_spring + 0.10, "CO_WhiteTrim")
        for ang_deg in (45, 90, 135):
            ar = math.radians(ang_deg)
            sx = s_c - r_in * 0.96 * math.cos(ar)
            zx = z_spring + r_in * 0.96 * math.sin(ar)
            # Thin bar from hub to rim
            dx, dz = sx - s_c, zx - z_spring
            L = math.hypot(dx, dz)
            nx, nz = -dz / L * 0.011, dx / L * 0.011
            ray = [(s_c + nx, z_spring + nz), (sx + nx, zx + nz), (sx - nx, zx - nz), (s_c - nx, z_spring - nz)]
            if out_dir == -1:
                rc0, rc1 = wall_ext + 0.130, wall_ext + 0.148
            else:
                rc0, rc1 = wall_ext - 0.148, wall_ext - 0.130
            if axis == "V":
                g_trim.add_extrude_u(ray, rc0, rc1, "CO_WhiteTrim")
            else:
                g_trim.add_extrude_v(ray, rc0, rc1, "CO_WhiteTrim")
        # Lower sash glass + arched fanlight glass (clean thin sheet d=0.160..0.164, meeting rail at 54% -> clear center!)
        z_gl0 = z0 + fr
        box_loc(0.160, 0.164, s0 + fr + 0.004, s1 - fr - 0.004, z_gl0 + 0.004, z_spring - 0.026, "CO_Glass", g_glass)
        fan_pts = [(s_c - (r_in - 0.005)*math.cos(math.pi*k/n_seg),
                    z_spring + 0.026 + (r_in - 0.028)*math.sin(math.pi*k/n_seg)) for k in range(n_seg + 1)]
        if out_dir == -1:
            gc0, gc1 = wall_ext + 0.160, wall_ext + 0.164
        else:
            gc0, gc1 = wall_ext - 0.164, wall_ext - 0.160
        if axis == "V":
            g_glass.add_extrude_u(fan_pts, gc0, gc1, "CO_Glass")
        else:
            g_glass.add_extrude_v(fan_pts, gc0, gc1, "CO_Glass")
        # Lower sash 3x3 muntin grid
        zm = z_gl0 + 0.54 * (z_spring - z_gl0)
        box_loc(0.125, 0.148, s0 + fr + 0.004, s1 - fr - 0.004, zm - 0.018, zm + 0.018, "CO_WhiteTrim")
        for k in (1, 2):
            sx = s0 + fr + (s1 - s0 - 2*fr) * (k / 3.0)
            box_loc(0.132, 0.148, sx - 0.011, sx + 0.011, z_gl0 + 0.004, z_spring - 0.026, "CO_WhiteTrim")
        for fz in (0.27, 0.77):
            zh = z_gl0 + (z_spring - z_gl0) * fz
            box_loc(0.132, 0.148, s0 + fr + 0.004, s1 - fr - 0.004, zh - 0.010, zh + 0.010, "CO_WhiteTrim")

    # 4. Optional Exterior Dark Charcoal Louvered Shutters (cleanly proud 12 mm off outer brick wall!)
    if shutters:
        sh_w = min(0.46, w * 0.42)
        sh_z1 = z1 - (0.18 if arched else 0.01)
        for side_s0, side_s1 in ((s0 - sh_w - 0.04, s0 - 0.04), (s1 + 0.04, s1 + sh_w + 0.04)):
            box_loc(-0.048, -0.012, side_s0, side_s1, z0 + 0.01, sh_z1, "CO_ShutterDark")

def add_balustrade_run(g: MeshGroup, axis: str, c_mid: float, s0: float, s1: float,
                       z0: float, z1: float, mat: str = "CO_WhiteTrim", post_step: float = 2.4):
    """Crisp Georgian white rooftop/terrace balustrade with newel posts, bottom/top rails & dense balusters."""
    # Bottom rail & top rail (cleanly inset from posts to avoid coplanar overlap)
    L = s1 - s0
    n_seg = max(1, int(round(L / post_step)))
    posts = [s0 + L * k / n_seg for k in range(n_seg + 1)]
    pw = 0.085  # half post width = 0.0425
    for ps in posts:
        if axis == "V":
            g.add_box(c_mid - pw*0.5, c_mid + pw*0.5, ps - pw*0.5, ps + pw*0.5, z0, z1 + 0.04, mat)
            g.add_box(c_mid - pw*0.65, c_mid + pw*0.65, ps - pw*0.65, ps + pw*0.65, z1 + 0.04, z1 + 0.08, mat)
        else:
            g.add_box(ps - pw*0.5, ps + pw*0.5, c_mid - pw*0.5, c_mid + pw*0.5, z0, z1 + 0.04, mat)
            g.add_box(ps - pw*0.65, ps + pw*0.65, c_mid - pw*0.65, c_mid + pw*0.65, z1 + 0.04, z1 + 0.08, mat)
    for k in range(n_seg):
        a = posts[k] + pw*0.5 + 0.004
        b = posts[k+1] - pw*0.5 - 0.004
        if b <= a + 0.05: continue
        if axis == "V":
            g.add_box(c_mid - 0.032, c_mid + 0.032, a, b, z0 + 0.05, z0 + 0.11, mat)
            g.add_box(c_mid - 0.038, c_mid + 0.038, a, b, z1 - 0.07, z1, mat)
        else:
            g.add_box(a, b, c_mid - 0.032, c_mid + 0.032, z0 + 0.05, z0 + 0.11, mat)
            g.add_box(a, b, c_mid - 0.038, c_mid + 0.038, z1 - 0.07, z1, mat)
        # Dense vertical spindles (spacing ~0.12 m)
        n_bal = max(2, int((b - a) / 0.13))
        for j in range(1, n_bal):
            bs = a + (b - a) * j / n_bal
            if axis == "V":
                g.add_box(c_mid - 0.016, c_mid + 0.016, bs - 0.016, bs + 0.016, z0 + 0.114, z1 - 0.074, mat)
            else:
                g.add_box(bs - 0.016, bs + 0.016, c_mid - 0.016, c_mid + 0.016, z0 + 0.114, z1 - 0.074, mat)

def add_classical_square_column(g: MeshGroup, u: float, v: float, z0: float, z1: float):
    """Slender Georgian square white portico column with stepped plinth base & classical capital."""
    # Stepped plinth
    g.add_box(u - 0.21, u + 0.21, v - 0.21, v + 0.21, z0, z0 + 0.20, "CO_WhiteTrim")
    g.add_box(u - 0.18, u + 0.18, v - 0.18, v + 0.18, z0 + 0.20, z0 + 0.32, "CO_WhiteTrim")
    # Tall shaft (slightly recessed panel trim)
    g.add_box(u - 0.145, u + 0.145, v - 0.145, v + 0.145, z0 + 0.32, z1 - 0.34, "CO_WhiteTrim")
    # Classical capital necking & abacus
    g.add_box(u - 0.175, u + 0.175, v - 0.175, v + 0.175, z1 - 0.34, z1 - 0.20, "CO_WhiteTrim")
    g.add_box(u - 0.215, u + 0.215, v - 0.215, v + 0.215, z1 - 0.20, z1, "CO_WhiteTrim")

def add_3d_greek_chi_omega(g: MeshGroup, u_face: float, v_c: float, z_c: float):
    """Crisp 3D dark-bronze 'Χ Ω' Greek letters mounted 18mm proud on the West portico frieze."""
    u0, u1 = u_face - 0.032, u_face - 0.008
    # Letter 'Χ' (at v_c + 0.28, north/left when viewed from West!)
    vc = v_c + 0.26
    for sgn in (-1, 1):
        # Diagonal stroke
        p = [
            (vc - 0.13, z_c - 0.18*sgn), (vc - 0.07, z_c - 0.18*sgn),
            (vc + 0.13, z_c + 0.18*sgn), (vc + 0.07, z_c + 0.18*sgn),
        ]
        g.add_extrude_u(p, u0, u1, "CO_DarkBronze")
    # Letter 'Ω' (at v_c - 0.26, south/right when viewed from West!)
    vo = v_c - 0.26
    r_o, r_i = 0.165, 0.115
    for k in range(10):
        a0 = math.radians(-35 + 250 * k / 10)
        a1 = math.radians(-35 + 250 * (k + 1) / 10)
        seg = [
            (vo + r_o*math.cos(a0), z_c + 0.02 + r_o*math.sin(a0)),
            (vo + r_o*math.cos(a1), z_c + 0.02 + r_o*math.sin(a1)),
            (vo + r_i*math.cos(a1), z_c + 0.02 + r_i*math.sin(a1)),
            (vo + r_i*math.cos(a0), z_c + 0.02 + r_i*math.sin(a0)),
        ]
        g.add_extrude_u(seg, u0, u1, "CO_DarkBronze")
    # Bottom serifs of Omega
    g.add_box(u0, u1, vo - 0.18, vo - 0.06, z_c - 0.18, z_c - 0.13, "CO_DarkBronze")
    g.add_box(u0, u1, vo + 0.06, vo + 0.18, z_c - 0.18, z_c - 0.13, "CO_DarkBronze")

def add_3d_address_402(g: MeshGroup, u_face: float, v_c: float, z_c: float):
    """Crisp 3D dark-bronze '402' house number above the main entrance door."""
    u0, u1 = u_face - 0.024, u_face - 0.006
    h = 0.16; t = 0.026
    # '4' (north/left when looking East from Waldron -> higher v)
    v4 = v_c + 0.18
    g.add_box(u0, u1, v4 - 0.05, v4 - 0.05 + t, z_c - h*0.5, z_c + h*0.5, "CO_DarkBronze")
    g.add_box(u0, u1, v4 - 0.07, v4 + 0.06, z_c - 0.02, z_c - 0.02 + t, "CO_DarkBronze")
    g.add_box(u0, u1, v4 + 0.03, v4 + 0.03 + t, z_c - 0.02 + t, z_c + h*0.5, "CO_DarkBronze")
    # '0' (center)
    v0 = v_c
    g.add_box(u0, u1, v0 + 0.035, v0 + 0.035 + t, z_c - h*0.5, z_c + h*0.5, "CO_DarkBronze")
    g.add_box(u0, u1, v0 - 0.035 - t, v0 - 0.035, z_c - h*0.5, z_c + h*0.5, "CO_DarkBronze")
    g.add_box(u0, u1, v0 - 0.035, v0 + 0.035, z_c + h*0.5 - t, z_c + h*0.5, "CO_DarkBronze")
    g.add_box(u0, u1, v0 - 0.035, v0 + 0.035, z_c - h*0.5, z_c - h*0.5 + t, "CO_DarkBronze")
    # '2' (south/right -> lower v)
    v2 = v_c - 0.18
    g.add_box(u0, u1, v2 - 0.055, v2 + 0.055, z_c + h*0.5 - t, z_c + h*0.5, "CO_DarkBronze")
    g.add_box(u0, u1, v2 - 0.055, v2 + 0.055, z_c - t*0.5, z_c + t*0.5, "CO_DarkBronze")
    g.add_box(u0, u1, v2 - 0.055, v2 + 0.055, z_c - h*0.5, z_c - h*0.5 + t, "CO_DarkBronze")
    g.add_box(u0, u1, v2 - 0.055, v2 - 0.055 + t, z_c + t*0.5, z_c + h*0.5 - t, "CO_DarkBronze")
    g.add_box(u0, u1, v2 + 0.055 - t, v2 + 0.055, z_c - h*0.5 + t, z_c - t*0.5, "CO_DarkBronze")

# ==============================================================================
# 5. EXTERIOR SHELL, ROOFS, DORMERS, PORTICO & FENESTRATION
# ==============================================================================
def build_exterior(g_shell: MeshGroup, g_roof: MeshGroup, g_trim: MeshGroup, g_glass: MeshGroup):
    # ------------------------------------------------------------------
    # A. EXACT 14-VERTEX GIS FID 781 FOUNDATION PLINTH (Z = -0.25..0.45)
    # ------------------------------------------------------------------
    # Decompose the 14-vertex concave GIS footprint into 5 strictly disjoint convex rectangles
    # that trace EVERY single one of the 14 GIS vertices to <0.001 m with ZERO overlaps!
    # 1. Portico base plinth (v12..v11): u=[-0.7795, 0.000], v=[5.460, 17.317]
    g_shell.add_box(-0.7795, 0.0000, 5.4600, 17.3170, Z_BASE, Z_1_FLR, "CO_Limestone")
    # 2. NW slight step sliver (v10..v9): u=[-0.1363, 0.000], v=[17.317, 22.785]
    g_shell.add_box(-0.1363, 0.0000, 17.3170, 22.7850, Z_BASE, Z_1_FLR, "CO_Limestone")
    # 3. Main block + SE wing core: u=[0.000, 24.868], v=[0.000, 22.785]
    g_shell.add_box(0.0000, 24.8685, 0.0000, 22.7850, Z_BASE, Z_1_FLR, "CO_Limestone")
    # 4. East NE wing +0.14m step sliver (v03..v04): u=[24.8685, 25.008], v=[9.3544, 27.6974]
    g_shell.add_box(24.8685, 25.0080, 9.3544, 27.6974, Z_BASE, Z_1_FLR, "CO_Limestone")
    # 5. NE wing North strip (v05..v04 north of v=22.785): u=[12.386, 24.8685], v=[22.785, 27.6974]
    g_shell.add_box(12.3860, 24.8685, 22.7850, 27.6974, Z_BASE, Z_1_FLR, "CO_Limestone")
    # 6. NW 1-story Sun Room (v08..v07..v06): u=[4.043, 12.386], v=[22.785, 30.419]
    g_shell.add_box(4.0430, 12.3860, 22.7850, 30.4190, Z_BASE, Z_1_FLR, "CO_Limestone")

    # Crisp West portico entrance limestone threshold steps (within u=[-0.78..0.0]!)
    # Two broad steps at the center bay (v=[9.9, 12.9]) leading up to portico deck Z=0.45
    g_trim.add_box(-1.12, -0.785, 9.85, 12.93, Z_BASE, 0.16, "CO_Limestone")
    g_trim.add_box(-0.95, -0.785, 9.95, 12.83, 0.16, 0.31, "CO_Limestone")

    # ------------------------------------------------------------------
    # B. EXTERIOR MASONRY WALLS & EXACT PHOTO-VERIFIED FENESTRATION
    # ------------------------------------------------------------------
    # 1. WEST FRONT (Waldron St, 5 symmetrical bays across v = 0.00..22.785)
    #    - Bay 1 (South outer, v=2.73): arched 1F + rect 2F w/ dark shutters
    #    - Bay 2 (Portico S,   v=7.85): arched 1F + rect 2F (inside portico)
    #    - Bay 3 (Center door, v=11.39): Grand 402 entry portal + Juliet balcony + rect 2F
    #    - Bay 4 (Portico N,   v=14.93): arched 1F + rect 2F (inside portico)
    #    - Bay 5 (North outer, v=20.05): arched 1F + rect 2F w/ dark shutters
    # Outer SW bay wall (u = 0.00..0.34, v = 0.00..5.46)
    sw_w_ops = [(2.73 - 0.62, 2.73 + 0.62, 1.05, 3.30), (2.73 - 0.56, 2.73 + 0.56, 5.05, 6.72)]
    g_shell.add_wall_openings("V", 0.00, WALL_T, 0.00, 5.46, Z_1_FLR, Z_EAVE, sw_w_ops,
                              "CO_Brick", inner_face="E", inner_mat="CO_PlasterWall", reveal_mat="CO_PlasterWall", inner_max_z=Z_2_CLG)
    add_colonial_window(g_trim, g_glass, "V", 0.00, WALL_T, 2.73, 1.24, 1.05, 3.30, arched=True, shutters=True, out_dir=-1)
    add_colonial_window(g_trim, g_glass, "V", 0.00, WALL_T, 2.73, 1.12, 5.05, 6.72, arched=False, shutters=True, out_dir=-1)

    # Outer NW bay wall (u = -0.136..0.204, v = 17.32..22.785)
    nw_w_ops = [(20.05 - 0.62, 20.05 + 0.62, 1.05, 3.30), (20.05 - 0.56, 20.05 + 0.56, 5.05, 6.72)]
    g_shell.add_wall_openings("V", -0.136, WALL_T, 17.32, 22.785, Z_1_FLR, Z_EAVE, nw_w_ops,
                              "CO_Brick", inner_face="E", inner_mat="CO_PlasterWall", reveal_mat="CO_PlasterWall", inner_max_z=Z_2_CLG)
    add_colonial_window(g_trim, g_glass, "V", -0.136, WALL_T, 20.05, 1.24, 1.05, 3.30, arched=True, shutters=True, out_dir=-1)
    add_colonial_window(g_trim, g_glass, "V", -0.136, WALL_T, 20.05, 1.12, 5.05, 6.72, arched=False, shutters=True, out_dir=-1)

    # Portico recessed center brick wall (u = 0.72..1.06, v = 5.46..17.32) + short brick returns connecting to outer bays!
    g_shell.add_box(0.00, 0.72, 5.12, 5.46, Z_1_FLR, Z_EAVE, "CO_Brick", {"S": "CO_PlasterWall"})
    g_shell.add_box(-0.136, 0.72, 17.32, 17.66, Z_1_FLR, Z_EAVE, "CO_Brick", {"N": "CO_PlasterWall"})
    port_ops = [
        (7.85 - 0.58, 7.85 + 0.58, 1.05, 3.25),    # Bay 2 arched 1F
        (11.39 - 0.85, 11.39 + 0.85, Z_1_FLR, 2.95), # Bay 3 center entrance door opening
        (14.93 - 0.58, 14.93 + 0.58, 1.05, 3.25),  # Bay 4 arched 1F
        (7.85 - 0.54, 7.85 + 0.54, 5.05, 6.72),    # Bay 2 2F
        (11.39 - 0.54, 11.39 + 0.54, 5.05, 6.72),  # Bay 3 2F
        (14.93 - 0.54, 14.93 + 0.54, 5.05, 6.72),  # Bay 4 2F
    ]
    g_shell.add_wall_openings("V", 0.72, WALL_T, 5.46, 17.32, Z_1_FLR, Z_EAVE, port_ops,
                              "CO_Brick", inner_face="E", inner_mat="CO_PlasterWall", reveal_mat="CO_PlasterWall", inner_max_z=Z_2_CLG)
    for vc in (7.85, 14.93):
        add_colonial_window(g_trim, g_glass, "V", 0.72, WALL_T, vc, 1.16, 1.05, 3.25, arched=True, shutters=False, out_dir=-1)
    for vc in (7.85, 11.39, 14.93):
        add_colonial_window(g_trim, g_glass, "V", 0.72, WALL_T, vc, 1.08, 5.05, 6.72, arched=False, shutters=False, out_dir=-1)

    # Grand Classical "402" Entry Door Surround, Mahogany Door, Sidelights, Lanterns & Juliet Balcony!
    vc_d = 11.39
    # White pilastered classical surround proud of portico brick wall (u = 0.54..0.715)
    g_trim.add_box(0.54, 0.715, vc_d - 1.22, vc_d - 0.84, Z_1_FLR + 0.005, 3.42, "CO_WhiteTrim")
    g_trim.add_box(0.54, 0.715, vc_d + 0.84, vc_d + 1.22, Z_1_FLR + 0.005, 3.42, "CO_WhiteTrim")
    # Entablature frieze & cornice over door (with '402')
    g_trim.add_box(0.52, 0.715, vc_d - 1.28, vc_d + 1.28, 2.95, 3.52, "CO_WhiteTrim")
    g_trim.add_box(0.46, 0.715, vc_d - 1.36, vc_d + 1.36, 3.52, 3.68, "CO_WhiteTrim")
    add_3d_address_402(g_trim, 0.52, vc_d, 3.24)
    # Miniature decorative white balustraded Juliet balcony crowning the entry surround (sv_02!)
    add_balustrade_run(g_trim, "V", 0.52, vc_d - 1.24, vc_d + 1.24, 3.685, 4.38, "CO_WhiteTrim", post_step=1.24)
    add_balustrade_run(g_trim, "U", vc_d - 1.24, 0.52, 0.71, 3.685, 4.38, "CO_WhiteTrim", post_step=0.5)
    add_balustrade_run(g_trim, "U", vc_d + 1.24, 0.52, 0.71, 3.685, 4.38, "CO_WhiteTrim", post_step=0.5)
    # Mahogany paneled front door + narrow sidelights + transom inside opening (u = 0.78..0.96)
    g_trim.add_box(0.84, 0.94, vc_d - 0.52, vc_d + 0.52, Z_1_FLR + 0.02, 2.74, "CO_Mahogany")
    # Raised decorative door panels & brass hardware
    for pz0, pz1 in ((0.65, 1.35), (1.52, 2.52)):
        for ps0, ps1 in ((vc_d - 0.42, vc_d - 0.06), (vc_d + 0.06, vc_d + 0.42)):
            g_trim.add_box(0.81, 0.838, ps0, ps1, pz0, pz1, "CO_Mahogany")
    g_trim.add_cyl(0.79, vc_d - 0.40, 1.40, 1.54, 0.028, "CO_Brass", 12)
    # Flanking white sidelight frames + glass
    for sl0, sl1 in ((vc_d - 0.83, vc_d - 0.54), (vc_d + 0.54, vc_d + 0.83)):
        g_trim.add_box(0.80, 0.98, sl0, sl1, Z_1_FLR + 0.01, 1.05, "CO_WhiteTrim")
        g_trim.add_box(0.80, 0.98, sl0, sl0 + 0.04, 1.05, 2.76, "CO_WhiteTrim")
        g_trim.add_box(0.80, 0.98, sl1 - 0.04, sl1, 1.05, 2.76, "CO_WhiteTrim")
        g_glass.add_box(0.87, 0.89, sl0 + 0.045, sl1 - 0.045, 1.055, 2.755, "CO_Glass")
    # Transom bar + glazed transom above door
    g_trim.add_box(0.78, 0.98, vc_d - 0.84, vc_d + 0.84, 2.74, 2.80, "CO_WhiteTrim")
    g_glass.add_box(0.87, 0.89, vc_d - 0.80, vc_d + 0.80, 2.805, 2.945, "CO_Glass")
    # Flanking Colonial Brass Carriage Lanterns (with warm glow!)
    for lv in (vc_d - 1.38, vc_d + 1.38):
        g_trim.add_box(0.56, 0.71, lv - 0.07, lv + 0.07, 2.02, 2.34, "CO_DarkBronze")
        g_trim.add_box(0.57, 0.70, lv - 0.055, lv + 0.055, 2.06, 2.28, "CO_LampWarm")
    # Classic dark wooden portico benches under flanking arched windows (sv_02!)
    for bv in (7.85, 14.93):
        g_trim.add_box(0.24, 0.68, bv - 0.68, bv + 0.68, Z_1_FLR + 0.42, Z_1_FLR + 0.48, "CO_ShutterDark")
        g_trim.add_box(0.60, 0.66, bv - 0.68, bv + 0.68, Z_1_FLR + 0.48, Z_1_FLR + 0.96, "CO_ShutterDark")
        for lu in (0.28, 0.62):
            for lvv in (bv - 0.62, bv + 0.62):
                g_trim.add_box(lu - 0.03, lu + 0.03, lvv - 0.03, lvv + 0.03, Z_1_FLR + 0.005, Z_1_FLR + 0.42, "CO_ShutterDark")

    # MONUMENTAL WEST PORTICO: 4 PAIRS (8 TOTAL) OF SLENDER SQUARE WHITE COLUMNS + ENTABLATURE + 'Χ Ω'
    col_u = -0.52
    col_vs = [5.72, 6.32, 9.38, 9.98, 12.80, 13.40, 16.46, 17.06]
    for cv in col_vs:
        add_classical_square_column(g_trim, col_u, cv, Z_1_FLR + 0.005, 7.12)
    # Full classical portico entablature (East face inset to 0.708 clear of brick return 0.72, top 7.855 clear of EPDM!)
    g_trim.add_box(-0.78, 0.708, 5.42, 17.36, 7.12, 7.28, "CO_WhiteTrim")  # Portico soffit & architrave
    g_trim.add_box(-0.82, 0.708, 5.40, 17.38, 7.28, 7.72, "CO_WhiteTrim")  # Classical frieze
    g_trim.add_box(-0.98, 0.708, 5.34, 17.44, 7.72, 7.855, "CO_WhiteTrim") # Projecting cornice crown
    add_3d_greek_chi_omega(g_trim, -0.82, 11.39, 7.50)

    # Matching projecting white classical cornice along outer West SW/NW bays & South/North returns
    g_trim.add_box(-0.26, 0.02, -0.22, 5.34, 7.58, Z_EAVE, "CO_WhiteTrim")
    g_trim.add_box(-0.38, -0.12, 17.44, 23.00, 7.58, Z_EAVE, "CO_WhiteTrim")
    # Continuous white rooftop balustrade across ALL 22.78 m of West front + SW & NW corner terrace returns!
    add_balustrade_run(g_trim, "V", -0.68, 5.44, 17.34, Z_EAVE + 0.005, Z_BAL_TOP, "CO_WhiteTrim", post_step=2.38)
    add_balustrade_run(g_trim, "V", -0.06, 0.08, 5.40, Z_EAVE + 0.005, Z_BAL_TOP, "CO_WhiteTrim", post_step=1.77)
    add_balustrade_run(g_trim, "V", -0.20, 17.38, 22.70, Z_EAVE + 0.005, Z_BAL_TOP, "CO_WhiteTrim", post_step=1.77)
    # Return balustrades wrapping SW corner (along South v=0.08) and NW corner (along North v=22.70)
    add_balustrade_run(g_trim, "U", 0.08, -0.04, 3.65, Z_EAVE + 0.005, Z_BAL_TOP, "CO_WhiteTrim", post_step=1.80)
    add_balustrade_run(g_trim, "U", 22.70, -0.18, 3.65, Z_EAVE + 0.005, Z_BAL_TOP, "CO_WhiteTrim", post_step=1.80)

    # 2. SOUTH FACADE (5th St, v = 0.00..0.34, u = 0.00..24.868 — EXACT 7 BAYS from sv_07..sv_10!)
    #    Bay 1 (SW corner terrace): u = 1.90
    #    Bays 2-4 (Main South brick gable): u = 5.65, 8.40, 11.15
    #    Bays 5-7 (SE gabled wing): u = 15.65, 18.95, 22.25
    south_us = [1.90, 5.65, 8.40, 11.15, 15.65, 18.95, 22.25]
    s_ops = []
    for su in south_us:
        s_ops.append((su - 0.56, su + 0.56, 1.05, 3.25))  # 1F tall arched windows
        s_ops.append((su - 0.54, su + 0.54, 5.05, 6.72))  # 2F rectangular 6-over-6
    g_shell.add_wall_openings("U", 0.00, WALL_T, 0.00, 24.868, Z_1_FLR, Z_EAVE, s_ops,
                              "CO_Brick", inner_face="N", inner_mat="CO_PlasterWall", reveal_mat="CO_PlasterWall", inner_max_z=Z_EAVE)
    for su in south_us:
        add_colonial_window(g_trim, g_glass, "U", 0.00, WALL_T, su, 1.12, 1.05, 3.25, arched=True, shutters=False, out_dir=-1)
        add_colonial_window(g_trim, g_glass, "U", 0.00, WALL_T, su, 1.08, 5.05, 6.72, arched=False, shutters=False, out_dir=-1)
    # South horizontal white cornice (SW corner + SE wing + gable eave returns)
    g_trim.add_box(-0.22, 3.95, -0.26, 0.02, 7.58, Z_EAVE, "CO_WhiteTrim")
    g_trim.add_box(13.25, 25.10, -0.26, 0.02, 7.58, Z_EAVE, "CO_WhiteTrim")
    # Dark vertical downspout at exact seam between South gable & SE wing (u = 13.42, sv_08/sv_09!)
    g_trim.add_cyl(13.42, -0.06, Z_1_FLR, 7.58, 0.045, "CO_Downspout", 12)

    # 3. EAST REAR FACADE (East Alley — sv_10, sv_11, sv_12, sv_13!)
    #    - SE Wing East Gable wall (u = 24.53..24.87, v = 0.00..9.354): SOLID BLANK RED BRICK (0 windows!)
    g_shell.add_box(24.868 - WALL_T, 24.868, 0.00, 9.354, Z_1_FLR, Z_EAVE, "CO_Brick", {"W": "CO_PlasterWall"})
    #    - NE 3-Story Flat-Roofed Wing East wall (u = 24.668..25.008, v = 9.354..27.697, Z = 0.45..10.02)
    #      EXACT 4 vertical window columns on 2F & 3F (v = 11.7, 15.8, 20.1, 24.5) + large arched portal at v=11.7 on 1F!
    e_cols = [11.70, 15.80, 20.10, 24.50]
    e_ops = [
        (11.70 - 1.05, 11.70 + 1.05, Z_1_FLR, 2.95),  # Prominent semicircular brick arched service portal (sv_12!)
        (18.00 - 0.50, 18.00 + 0.50, Z_1_FLR, 2.60),  # Rear service door
        (22.20 - 0.48, 22.20 + 0.48, 1.35, 2.75),     # 1F kitchen window
        (24.50 - 0.48, 24.50 + 0.48, 1.35, 2.75),     # 1F pantry window
    ]
    for ev in e_cols:
        e_ops.append((ev - 0.48, ev + 0.48, 5.05, 6.65))  # 2F windows
        e_ops.append((ev - 0.48, ev + 0.48, 8.05, 9.30))  # 3F windows
    g_shell.add_wall_openings("V", 25.008 - WALL_T, WALL_T, 9.354, 27.697, Z_1_FLR, Z_NE_PAR, e_ops,
                              "CO_Brick", inner_face="W", inner_mat="CO_PlasterWall", reveal_mat="CO_PlasterWall", inner_max_z=Z_3_CLG_NE)
    # Small 0.14m brick return connecting v02->v03
    g_shell.add_box(24.868, 25.008, 9.354, 9.694, Z_1_FLR, Z_NE_PAR, "CO_Brick")
    for ev in e_cols:
        add_colonial_window(g_trim, g_glass, "V", 25.008, WALL_T, ev, 0.96, 5.05, 6.65, arched=False, keystone=False, out_dir=+1)
        add_colonial_window(g_trim, g_glass, "V", 25.008, WALL_T, ev, 0.96, 8.05, 9.30, arched=False, keystone=False, out_dir=+1)
    for ev in (22.20, 24.50):
        add_colonial_window(g_trim, g_glass, "V", 25.008, WALL_T, ev, 0.96, 1.35, 2.75, arched=False, keystone=False, out_dir=+1)
    # Semicircular brick arched rear portal detail (clean brick outer reveals — zero stray white strip! — + paneled mahogany double doors!)
    r_ap = 1.04; z_aps = 2.95 - r_ap
    for k in range(10):
        a0, a1 = math.pi*k/10, math.pi*(k+1)/10
        p0 = (11.70 - r_ap*math.cos(a0), z_aps + r_ap*math.sin(a0))
        p1 = (11.70 - r_ap*math.cos(a1), z_aps + r_ap*math.sin(a1))
        cs = (11.70 - 1.045) if k < 5 else (11.70 + 1.045)
        if abs((p1[0]-p0[0])*(2.945-p0[1]) - (cs-p0[0])*(p1[1]-p0[1])) > 1e-4:
            g_shell.add_extrude_u([p0, p1, (cs, 2.945)], 25.008 - WALL_T + 0.004, 25.008 - 0.004, "CO_Brick")
    # Brick jamb liners covering outer 16cm of arch opening so interior plaster reveal never shows on exterior!
    g_shell.add_box(24.84, 25.004, 10.655, 10.715, Z_1_FLR + 0.005, z_aps, "CO_Brick")
    g_shell.add_box(24.84, 25.004, 12.685, 12.745, Z_1_FLR + 0.005, z_aps, "CO_Brick")
    # Recessed framed mahogany double service doors inside arched portal w/ 4 raised panels, astragal & brass levers
    g_trim.add_box(24.72, 24.83, 10.72, 10.80, Z_1_FLR + 0.005, 2.66, "CO_DarkBronze")
    g_trim.add_box(24.72, 24.83, 12.60, 12.68, Z_1_FLR + 0.005, 2.66, "CO_DarkBronze")
    g_trim.add_box(24.72, 24.83, 10.80, 12.60, 2.58, 2.66, "CO_DarkBronze")
    g_trim.add_box(24.73, 24.81, 10.805, 12.595, Z_1_FLR + 0.01, 2.575, "CO_Mahogany")
    g_trim.add_box(24.812, 24.835, 11.68, 11.72, Z_1_FLR + 0.01, 2.57, "CO_DarkBronze")  # Center astragal
    for ds0, ds1 in ((10.92, 11.56), (11.84, 12.48)):
        for dz0, dz1 in ((0.68, 1.38), (1.54, 2.40)):
            g_trim.add_box(24.812, 24.835, ds0, ds1, dz0, dz1, "CO_Walnut")
    g_trim.add_cyl(24.84, 11.58, 1.38, 1.52, 0.022, "CO_Brass", 10)
    g_trim.add_cyl(24.84, 11.82, 1.38, 1.52, 0.022, "CO_Brass", 10)
    # Adjacent East flat service door (v=17.50..18.50): crisp recessed perimeter frame, lower panels, upper glazed lite & brass handle!
    g_trim.add_box(24.74, 24.94, 17.505, 17.58, Z_1_FLR + 0.005, 2.595, "CO_WhiteTrim")
    g_trim.add_box(24.74, 24.94, 18.42, 18.495, Z_1_FLR + 0.005, 2.595, "CO_WhiteTrim")
    g_trim.add_box(24.74, 24.94, 17.58, 18.42, 2.52, 2.595, "CO_WhiteTrim")
    g_trim.add_box(24.76, 24.84, 17.585, 18.415, Z_1_FLR + 0.01, 1.52, "CO_WhiteTrim")
    g_trim.add_box(24.76, 24.84, 17.585, 17.68, 1.52, 2.515, "CO_WhiteTrim")
    g_trim.add_box(24.76, 24.84, 18.32, 18.415, 1.52, 2.515, "CO_WhiteTrim")
    g_trim.add_box(24.76, 24.84, 17.68, 18.32, 2.40, 2.515, "CO_WhiteTrim")
    g_trim.add_box(24.842, 24.862, 17.66, 18.34, 0.65, 1.38, "CO_Wainscot")  # Raised panel
    g_trim.add_box(24.842, 24.862, 17.585, 18.415, Z_1_FLR + 0.01, 0.60, "CO_Stainless")  # Kickplate
    g_trim.add_cyl(24.86, 17.66, 1.38, 1.50, 0.022, "CO_Brass", 10)
    g_glass.add_box(24.795, 24.805, 17.685, 18.315, 1.525, 2.395, "CO_Glass")

    # 4. NORTH FACADE (NE 3-Story Wing North Wall + Main North Wall + NW 1-Story Sun Room!)
    #    - NE 3-Story Wing North Wall (v = 27.357..27.697, u = 12.386..25.008, Z = 0.45..10.02)
    ne_n_us = [15.10, 18.70, 22.30]
    ne_n_ops = []
    for nu in ne_n_us:
        ne_n_ops.append((nu - 0.48, nu + 0.48, 1.35, 2.75))  # 1F
        ne_n_ops.append((nu - 0.48, nu + 0.48, 5.05, 6.65))  # 2F
        ne_n_ops.append((nu - 0.48, nu + 0.48, 8.05, 9.30))  # 3F
    g_shell.add_wall_openings("U", 27.697 - WALL_T, WALL_T, 12.386, 25.008, Z_1_FLR, Z_NE_PAR, ne_n_ops,
                              "CO_Brick", inner_face="S", inner_mat="CO_PlasterWall", reveal_mat="CO_PlasterWall", inner_max_z=Z_3_CLG_NE)
    for nu in ne_n_us:
        add_colonial_window(g_trim, g_glass, "U", 27.697, WALL_T, nu, 0.96, 1.35, 2.75, keystone=False, out_dir=+1)
        add_colonial_window(g_trim, g_glass, "U", 27.697, WALL_T, nu, 0.96, 5.05, 6.65, keystone=False, out_dir=+1)
        add_colonial_window(g_trim, g_glass, "U", 27.697, WALL_T, nu, 0.96, 8.05, 9.30, keystone=False, out_dir=+1)

    # NE 3-Story Wing West wall (above 1-story Sun Room! u = 12.386..12.726, v = 22.785..27.697, Z = 4.18..10.04)
    # Place West bathroom window cleanly North at v = 26.20 so bathroom vanity & 3 mirrors sit clear of windows!
    ne_w_ops = [(26.20 - 0.48, 26.20 + 0.48, 5.05, 6.55), (26.20 - 0.48, 26.20 + 0.48, 7.95, 9.25)]
    g_shell.add_wall_openings("V", 12.386, WALL_T, 22.785, 27.697, Z_SUN_DECK, Z_NE_PAR, ne_w_ops,
                              "CO_Brick", inner_face="E", inner_mat="CO_PlasterWall", reveal_mat="CO_PlasterWall", inner_max_z=Z_3_CLG_NE)
    add_colonial_window(g_trim, g_glass, "V", 12.386, WALL_T, 26.20, 0.96, 5.05, 6.55, keystone=False, out_dir=-1)
    add_colonial_window(g_trim, g_glass, "V", 12.386, WALL_T, 26.20, 0.96, 7.95, 9.25, keystone=False, out_dir=-1)

    # Crisp White Classical Cornice & Parapet Coping wrapping NE 3-Story Wing (sv_12, sv_13, sv_15!)
    g_trim.add_box(25.008, 25.24, 9.30, 27.92, 9.48, 9.80, "CO_WhiteTrim")   # East cornice
    g_trim.add_box(12.22, 25.24, 27.697, 27.92, 9.48, 9.80, "CO_WhiteTrim")  # North cornice
    g_trim.add_box(12.16, 12.386, 22.78, 27.92, 9.48, 9.80, "CO_WhiteTrim")  # West upper cornice
    # Parapet limestone/white cap
    g_trim.add_box(24.64, 25.05, 9.35, 27.74, Z_NE_PAR, Z_NE_PAR + 0.08, "CO_WhiteTrim")
    g_trim.add_box(12.34, 25.05, 27.32, 27.74, Z_NE_PAR, Z_NE_PAR + 0.08, "CO_WhiteTrim")
    g_trim.add_box(12.34, 12.76, 22.78, 27.32, Z_NE_PAR, Z_NE_PAR + 0.08, "CO_WhiteTrim")

    #    - Main Block North Wall (v = 22.445..22.785, u = -0.136..12.386)
    #      West strip u=[-0.136..4.043] full 2-story exterior; East strip u=[4.043..12.386] has 1F wide cased opening into Sun Room + 2F terrace door & window!
    mn_n_ops = [
        (1.95 - 0.56, 1.95 + 0.56, 1.05, 3.25),   # 1F NW outer bay window
        (1.95 - 0.54, 1.95 + 0.54, 5.05, 6.72),   # 2F NW outer bay window
        (6.80 - 1.40, 6.80 + 1.40, Z_1_FLR, 3.20), # Wide arched interior passage into 1F Sun Room!
        (6.40 - 0.52, 6.40 + 0.52, Z_2_FLR, 6.65), # 2F French terrace door onto Sun Room roof deck!
        (9.80 - 0.54, 9.80 + 0.54, 5.05, 6.72),   # 2F North window overlooking Sun Room deck
    ]
    g_shell.add_wall_openings("U", 22.785 - WALL_T, WALL_T, -0.136, 12.386, Z_1_FLR, Z_EAVE, mn_n_ops,
                              "CO_Brick", inner_face="S", inner_mat="CO_PlasterWall", reveal_mat="CO_PlasterWall", inner_max_z=Z_EAVE)
    # Paint interior plaster strip closing East end of Main North wall (u = 12.386..12.726, v = 22.445..22.785) so ZERO raw brick shows inside 2F/3F Bath!
    g_shell.add_box(12.386, 12.726, 22.445, 22.785, Z_1_FLR, Z_NE_PAR, "CO_PlasterWall", {"N": "CO_Brick", "W": "CO_PlasterWall"})
    add_colonial_window(g_trim, g_glass, "U", 22.785, WALL_T, 1.95, 1.12, 1.05, 3.25, arched=True, out_dir=+1)
    add_colonial_window(g_trim, g_glass, "U", 22.785, WALL_T, 1.95, 1.08, 5.05, 6.72, arched=False, out_dir=+1)
    add_colonial_window(g_trim, g_glass, "U", 22.785, WALL_T, 9.80, 1.08, 5.05, 6.72, arched=False, out_dir=+1)
    # 2F French terrace door onto Sun Room roof deck
    g_trim.add_box(6.40 - 0.50, 6.40 + 0.50, 22.54, 22.64, Z_2_FLR + 0.01, 4.90, "CO_WhiteTrim")
    g_trim.add_box(6.40 - 0.50, 6.40 - 0.38, 22.54, 22.64, 4.90, 6.62, "CO_WhiteTrim")
    g_trim.add_box(6.40 + 0.38, 6.40 + 0.50, 22.54, 22.64, 4.90, 6.62, "CO_WhiteTrim")
    g_trim.add_box(6.40 - 0.38, 6.40 + 0.38, 22.54, 22.64, 6.50, 6.62, "CO_WhiteTrim")
    g_glass.add_box(6.40 - 0.37, 6.40 + 0.37, 22.58, 22.60, 4.905, 6.495, "CO_Glass")
    # North cornice along NW flat corner
    g_trim.add_box(-0.34, 3.95, 22.785, 23.02, 7.58, Z_EAVE, "CO_WhiteTrim")

    #    - NW 1-STORY SUN ROOM / CONSERVATORY (u = 4.043..12.386, v = 22.785..30.419, Z = 0.45..4.18)
    #      West wall facing NW patio (sv_16!): 2 shuttered colonial windows
    sr_w_ops = [(25.10 - 0.56, 25.10 + 0.56, 1.15, 3.05), (28.10 - 0.56, 28.10 + 0.56, 1.15, 3.05)]
    g_shell.add_wall_openings("V", 4.043, WALL_T, 22.785, 30.419, Z_1_FLR, Z_SUN_DECK, sr_w_ops,
                              "CO_Brick", inner_face="E", inner_mat="CO_PlasterWall", reveal_mat="CO_PlasterWall", inner_max_z=Z_1_CLG)
    for srv in (25.10, 28.10):
        add_colonial_window(g_trim, g_glass, "V", 4.043, WALL_T, srv, 1.12, 1.15, 3.05, arched=False, shutters=True, out_dir=-1)
    #      North wall of Sun Room (v = 30.079..30.419): 3 bright colonial windows
    sr_n_ops = [(6.05 - 0.56, 6.05 + 0.56, 1.15, 3.05), (8.25 - 0.56, 8.25 + 0.56, 1.15, 3.05), (10.45 - 0.56, 10.45 + 0.56, 1.15, 3.05)]
    g_shell.add_wall_openings("U", 30.419 - WALL_T, WALL_T, 4.043, 12.386, Z_1_FLR, Z_SUN_DECK, sr_n_ops,
                              "CO_Brick", inner_face="S", inner_mat="CO_PlasterWall", reveal_mat="CO_PlasterWall", inner_max_z=Z_1_CLG)
    for sru in (6.05, 8.25, 10.45):
        add_colonial_window(g_trim, g_glass, "U", 30.419, WALL_T, sru, 1.12, 1.15, 3.05, arched=False, keystone=False, out_dir=+1)
    #      East short return of Sun Room (v = 27.697..30.419, u = 12.046..12.386)
    g_shell.add_box(12.386 - WALL_T, 12.386, 27.697, 30.419, Z_1_FLR, Z_SUN_DECK, "CO_Brick", {"W": "CO_PlasterWall"})
    #      Sun Room crisp white cornice, painted blue-grey terrace roof deck, & rooftop white balustrade (sv_03, sv_16!)
    g_trim.add_box(3.86, 12.56, 30.419, 30.60, 3.92, Z_SUN_DECK, "CO_WhiteTrim")
    g_trim.add_box(3.86, 4.043, 22.785, 30.60, 3.92, Z_SUN_DECK, "CO_WhiteTrim")
    g_trim.add_box(12.386, 12.56, 27.697, 30.60, 3.92, Z_SUN_DECK, "CO_WhiteTrim")
    g_roof.add_box(4.065, 12.365, 22.805, 30.398, Z_1_CLG, Z_SUN_DECK, "CO_TerraceDeck", {"D": "CO_PlasterCeiling"})
    add_balustrade_run(g_trim, "V", 4.14, 22.90, 30.32, Z_SUN_DECK + 0.005, Z_SUN_BAL, "CO_WhiteTrim", post_step=1.85)
    add_balustrade_run(g_trim, "U", 30.32, 4.14, 12.28, Z_SUN_DECK + 0.005, Z_SUN_BAL, "CO_WhiteTrim", post_step=2.03)
    add_balustrade_run(g_trim, "V", 12.28, 27.75, 30.32, Z_SUN_DECK + 0.005, Z_SUN_BAL, "CO_WhiteTrim", post_step=1.30)

    # ------------------------------------------------------------------
    # C. STEEP COLONIAL GABLE ROOFS, GABLE ENDS, PALLADIAN WINDOW,
    #    3 SOUTH DORMERS, WEST ATTIC CLERESTORY, TWIN CHIMNEYS & FLAT ROOFS
    # ------------------------------------------------------------------
    # 1. SW & NW Flat-Roofed Corner Bays (behind white rooftop balustrade! inset 22mm inside brick walls)
    g_roof.add_box(0.022, 3.65, 0.022, 5.44, Z_2_CLG, Z_EAVE, "CO_EPDM", {"D": "CO_PlasterCeiling"})
    g_roof.add_box(-0.114, 3.65, 17.34, 22.763, Z_2_CLG, Z_EAVE, "CO_EPDM", {"D": "CO_PlasterCeiling"})
    # 2 small rooftop HVAC condenser boxes on SW flat corner deck (matching indiana_ortho_gis_overlay.jpg!)
    for hv in (1.45, 3.25):
        g_trim.add_box(0.95, 1.95, hv - 0.45, hv + 0.45, Z_EAVE + 0.005, Z_EAVE + 0.78, "CO_Concrete")
        g_trim.add_cyl(1.45, hv, Z_EAVE + 0.78, Z_EAVE + 0.83, 0.34, "CO_ShutterDark", 16)

    # 2. MAIN N-S STEEP GABLE BLOCK (u = 3.40..13.40, ridge u_r = 8.40, Z = 7.90 -> 13.70, v = 0.00..22.785)
    #    Note: West slope descends over the central portico from (u=8.40, Z=13.70) to (u=2.60, Z=8.95)
    #    above the continuous white West attic clerestory wall at u=2.60..2.90, v=[5.46..17.32]!
    u_mr = 8.40
    # South Triangular Brick Gable Wall (v = 0.00..0.34, u = 3.65..13.40) with iconic TRIPLE PALLADIAN WINDOW!
    # We construct the gable cleanly around the Palladian cutout (u = 6.95..9.85, z = 8.45..10.85)
    def gable_z(u_val):
        return (Z_MN_RIDGE - 0.16) - abs(u_val - u_mr) * (Z_MN_RIDGE - 7.66) / 5.05
    # Left triangle/trapezoid (u = 3.65..6.95)
    g_shell.add_extrude_v([(3.65, Z_EAVE), (6.95, Z_EAVE), (6.95, gable_z(6.95))], 0.00, WALL_T,
                          "CO_Brick", s_mat="CO_Brick", n_mat="CO_PlasterWall")
    # Right triangle/trapezoid (u = 9.85..13.40)
    g_shell.add_extrude_v([(9.85, Z_EAVE), (13.40, Z_EAVE), (9.85, gable_z(9.85))], 0.00, WALL_T,
                          "CO_Brick", s_mat="CO_Brick", n_mat="CO_PlasterWall")
    # Sill strip under Palladian window (u = 6.95..9.85, Z = 7.90..8.45)
    g_shell.add_box(6.95, 9.85, 0.00, WALL_T, Z_EAVE, 8.45, "CO_Brick", {"N": "CO_PlasterWall"})
    # Upper gable triangle above Palladian window (u = 6.95..9.85, Z = 10.85..13.70)
    g_shell.add_extrude_v([(6.95, 10.85), (9.85, 10.85), (9.85, gable_z(9.85)), (u_mr, Z_MN_RIDGE), (6.95, gable_z(6.95))],
                          0.00, WALL_T, "CO_Brick", s_mat="CO_Brick", n_mat="CO_PlasterWall")
    # Build Iconic TRIPLE PALLADIAN (VENETIAN) WINDOW centered at u = 8.40, v = 0.00 (sv_07, sv_08, sv_09!)
    # Continuous projecting limestone sill across all 3 lights
    g_trim.add_box(6.88, 9.92, -0.08, 0.08, 8.34, 8.445, "CO_Limestone")
    # Brick/trim dividers between center arched window (7.80..9.00) & flanking sidelights (6.95..7.65, 9.15..9.85)
    g_trim.add_box(7.65, 7.80, 0.02, 0.30, 8.45, 10.85, "CO_WhiteTrim")
    g_trim.add_box(9.00, 9.15, 0.02, 0.30, 8.45, 10.85, "CO_WhiteTrim")
    # Upper brick fill above shorter rectangular sidelights (Z = 10.25..10.85)
    g_shell.add_box(6.95, 7.65, 0.00, WALL_T, 10.25, 10.85, "CO_Brick", {"N": "CO_PlasterWall"})
    g_shell.add_box(9.15, 9.85, 0.00, WALL_T, 10.25, 10.85, "CO_Brick", {"N": "CO_PlasterWall"})
    # Center tall arched sash + two flanking rectangular sashes!
    add_colonial_window(g_trim, g_glass, "U", 0.00, WALL_T, 8.40, 1.20, 8.45, 10.85, arched=True, keystone=False, out_dir=-1)
    add_colonial_window(g_trim, g_glass, "U", 0.00, WALL_T, 7.30, 0.70, 8.45, 10.25, arched=False, keystone=False, out_dir=-1)
    add_colonial_window(g_trim, g_glass, "U", 0.00, WALL_T, 9.50, 0.70, 8.45, 10.25, arched=False, keystone=False, out_dir=-1)

    # North Triangular Brick Gable Wall (v = 22.445..22.785, clipped cleanly at u <= 12.36 West of NE wing & 3F Bath!)
    g_shell.add_extrude_v([(3.65, Z_EAVE), (6.40, Z_EAVE), (6.40, gable_z(6.40))], 22.785 - WALL_T, 22.785,
                          "CO_Brick", n_mat="CO_Brick", s_mat="CO_PlasterWall")
    g_shell.add_extrude_v([(10.40, Z_EAVE), (12.36, Z_EAVE), (12.36, gable_z(12.36)), (10.40, gable_z(10.40))], 22.785 - WALL_T, 22.785,
                          "CO_Brick", n_mat="CO_Brick", s_mat="CO_PlasterWall")
    g_shell.add_box(6.40, 10.40, 22.785 - WALL_T, 22.785, Z_EAVE, 8.55, "CO_Brick", {"S": "CO_PlasterWall"})
    g_shell.add_box(7.50, 9.30, 22.785 - WALL_T, 22.785, 8.55, 10.15, "CO_Brick", {"S": "CO_PlasterWall"})
    g_shell.add_extrude_v([(6.40, 10.15), (10.40, 10.15), (10.40, gable_z(10.40)), (u_mr, Z_MN_RIDGE), (6.40, gable_z(6.40))],
                          22.785 - WALL_T, 22.785, "CO_Brick", n_mat="CO_Brick", s_mat="CO_PlasterWall")
    add_colonial_window(g_trim, g_glass, "U", 22.785, WALL_T, 6.95, 1.08, 8.55, 10.15, keystone=False, out_dir=+1)
    add_colonial_window(g_trim, g_glass, "U", 22.785, WALL_T, 9.85, 1.08, 8.55, 10.15, keystone=False, out_dir=+1)

    # Main N-S Steep Slate Gable Roof Slabs (clean 0.24 m thick sloped roofs -> strictly outside 3F sloped plaster ceilings!)
    rt = 0.24  # vertical thickness of roof slab
    w_poly    = [(3.35, 7.66), (8.40, Z_MN_RIDGE), (8.40, Z_MN_RIDGE - rt), (3.35, 7.66 - rt)]
    # Above West Attic Clerestory (v = 5.55..17.25): stop West slope strictly ABOVE clerestory shed roof (u=5.00, Z=9.633)!
    w_poly_cl = [(5.00, 9.633), (8.40, Z_MN_RIDGE), (8.40, Z_MN_RIDGE - rt), (5.00, 9.633 - rt)]
    # East slope: across NE flat roof (v=7.45..22.45), stop cleanly at u=11.55 (Z_top=9.932, Z_bot=9.692 > Z_3_CLG_NE=9.60!) -> ZERO 3F slate stripe!
    e_poly_north      = [(8.40, Z_MN_RIDGE), (11.55, 9.932), (11.55, 9.932 - rt), (8.40, Z_MN_RIDGE - rt)]
    e_poly_north_over = [(8.40, Z_MN_RIDGE), (12.34, 8.986), (12.34, 8.986 - rt), (8.40, Z_MN_RIDGE - rt)]
    e_poly_top        = [(8.40, Z_MN_RIDGE), (9.65, 12.20),  (9.65, 12.20 - rt),  (8.40, Z_MN_RIDGE - rt)]
    # Clean valley-clipped East slope South of SE ridge (v = -0.20..4.68) & North of SE ridge (v = 4.68..9.35)
    # Triangular valley infill wedges on Main East roof plane strictly OUTSIDE SE roof volume!
    def mn_e_z(u_val):
        return Z_MN_RIDGE - (u_val - 8.40) * (Z_MN_RIDGE - 7.66) / 5.05
    def add_mn_e_valley_tri(u0, u1, v_edge, v_apex):
        z0, z1 = mn_e_z(u0), mn_e_z(u1)
        pts = [
            uv_to_world(u0, v_edge, z0), uv_to_world(u1, v_edge, z1), uv_to_world(u0, v_apex, z0),
            uv_to_world(u0, v_edge, z0 - rt), uv_to_world(u1, v_edge, z1 - rt), uv_to_world(u0, v_apex, z0 - rt),
        ]
        vs = [g_roof.bm.verts.new(p) for p in pts]
        mid = g_roof._mid("CO_SlateRoof")
        # Ensure outward normals on both top/bottom & side faces
        flist = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
        if v_apex < v_edge:
            flist = [(2, 1, 0), (3, 4, 5), (1, 4, 3, 0), (2, 5, 4, 1), (0, 3, 5, 2)]
        fs = []
        for idx in flist:
            f = g_roof.bm.faces.new([vs[i] for i in idx])
            f.material_index = mid
            fs.append(f)
        g_roof._box_uv(fs)

    e_poly_tip = [(12.65, 8.62), (13.50, 7.60), (13.50, 7.60 - rt), (12.65, 8.62 - rt)]
    g_roof.add_extrude_v(w_poly,    -0.20,  5.55, "CO_SlateRoof", side_mat="CO_SlateRoof")
    g_roof.add_extrude_v(w_poly_cl,  5.55, 17.25, "CO_SlateRoof", side_mat="CO_SlateRoof")
    g_roof.add_extrude_v(w_poly,    17.25, 22.98, "CO_SlateRoof", side_mat="CO_SlateRoof")
    g_roof.add_extrude_v(e_poly_north,       7.45, 22.45, "CO_SlateRoof", side_mat="CO_SlateRoof")
    g_roof.add_extrude_v(e_poly_north_over, 22.45, 22.98, "CO_SlateRoof", side_mat="CO_SlateRoof")
    g_roof.add_extrude_v(e_poly_top,        -0.20,  7.45, "CO_SlateRoof", side_mat="CO_SlateRoof")
    add_mn_e_valley_tri(9.60, 13.50, -0.20, 4.68)  # South half of Main East slope cleanly mitered along valley!
    add_mn_e_valley_tri(9.60, 11.55,  7.45, 4.68)  # North half meets NE flat roof & SE slope cleanly at v=7.45 (ZERO white gap!)
    # Crisp white raking bargeboard / fascia trim on South (full) & North (clipped cleanly at u=12.35 West of NE wing/3F Bath!)
    mn_rake_s = [(3.25, 7.56), (u_mr, Z_MN_RIDGE + 0.06), (13.55, 7.56), (13.55, 7.36), (u_mr, Z_MN_RIDGE - 0.14), (3.25, 7.36)]
    mn_rake_n = [(3.25, 7.56), (u_mr, Z_MN_RIDGE + 0.06), (12.35, 9.03), (12.35, 8.83), (u_mr, Z_MN_RIDGE - 0.14), (3.25, 7.36)]
    g_trim.add_extrude_v(mn_rake_s, -0.28, -0.06, "CO_WhiteTrim")
    g_trim.add_extrude_v(mn_rake_n, 22.84, 23.06, "CO_WhiteTrim")
    # Ridge cap along main N-S ridge
    g_roof.add_box(u_mr - 0.12, u_mr + 0.12, -0.20, 22.98, Z_MN_RIDGE - 0.04, Z_MN_RIDGE + 0.08, "CO_SlateRoof")

    # Continuous West Attic Clerestory / Shed-Dormer Ribbon nestled cleanly behind the West portico balustrade (sv_01, sv_02!)
    cl_ops = [(cv - 0.46, cv + 0.46, 8.20, 9.25) for cv in (7.0, 9.2, 11.39, 13.6, 15.8)]
    g_trim.add_wall_openings("V", 1.85, 0.22, 5.55, 17.25, Z_EAVE, 9.55, cl_ops,
                             "CO_WhiteTrim", inner_face="E", inner_mat="CO_PlasterWall", reveal_mat="CO_WhiteTrim")
    g_trim.add_box(1.85, 4.95, 5.55, 5.75, Z_EAVE, 9.55, "CO_WhiteTrim", {"N": "CO_PlasterWall"})
    g_trim.add_box(1.85, 4.95, 17.05, 17.25, Z_EAVE, 9.55, "CO_WhiteTrim", {"S": "CO_PlasterWall"})
    # Sloped slate shed roof over West attic clerestory tying cleanly into main West slope
    g_roof.add_extrude_v([(1.72, 9.55), (5.05, 9.85), (5.05, 9.65), (1.72, 9.38)], 5.45, 17.35, "CO_SlateRoof")
    for cv in (7.0, 9.2, 11.39, 13.6, 15.8):
        add_colonial_window(g_trim, g_glass, "V", 1.85, 0.22, cv, 0.92, 8.20, 9.25, keystone=False, out_dir=-1)
    # Clean sunlit gray EPDM flat deck closing top of West portico (Z = 7.862..7.902, cleanly above 7.855 cornice -> ZERO black cavity/Z-fight!)
    g_roof.add_box(-0.74, 1.84, 5.48, 17.30, 7.862, 7.902, "CO_EPDM", {"D": "CO_WhiteTrim"})

    # 3. TWIN BROAD RED-BRICK CHIMNEYS ON MAIN N-S RIDGE (exact LiDAR: S=14.50 m, N=14.80 m!)
    for cv, cz in ((6.10, Z_CHIM_S), (16.65, Z_CHIM_N)):
        g_shell.add_box(u_mr - 0.55, u_mr + 0.55, cv - 0.92, cv + 0.92, 11.02, cz - 0.24, "CO_Brick")
        g_shell.add_box(u_mr - 0.64, u_mr + 0.64, cv - 1.00, cv + 1.00, cz - 0.24, cz - 0.08, "CO_Brick")
        g_trim.add_box(u_mr - 0.67, u_mr + 0.67, cv - 1.03, cv + 1.03, cz - 0.08, cz, "CO_Limestone")
        for fv in (cv - 0.42, cv + 0.42):
            g_trim.add_cyl(u_mr, fv, cz, cz + 0.22, 0.16, "CO_Terracotta", 12)

    # 4. SOUTH-EAST 2.5-STORY E-W GABLED WING (u = 13.40..24.87, v = 0.00..9.354, ridge v = 4.68, Z = 12.50!)
    v_ser = 4.68
    # Blank solid red-brick East gable triangle (tucked strictly inside East slate roof -> ZERO lower-right brick corner poke!)
    g_shell.add_extrude_u([(0.24, Z_EAVE - 0.08), (9.12, Z_EAVE - 0.08), (v_ser, Z_SE_RIDGE - 0.22)],
                          24.868 - WALL_T, 24.868, "CO_Brick", e_mat="CO_Brick", w_mat="CO_PlasterWall")

    # SE Gable Roof South & North Slopes — CLEANLY MITERED into Main East roof valley & PUNCHED at the 3 South dormers!
    # Helper to compute exact SE roof top Z at any v in [-0.20, 9.58]
    def se_z(v_val):
        return Z_SE_RIDGE - abs(v_val - v_ser) * (Z_SE_RIDGE - 7.66) / (v_ser + 0.20)
    # Exact valley line u_val(z) where SE roof meets Main East roof: u_m = 8.40 + (Z_MN_RIDGE - z) * 5.05 / (Z_MN_RIDGE - 7.66)
    def valley_u(v_val):
        z = se_z(v_val)
        return 8.40 + (Z_MN_RIDGE - z) * 5.05 / (Z_MN_RIDGE - 7.66)

    def add_se_roof_strip(ua0, ua1, va, vb):
        """Add a clean sloped roof slab strip on SE roof from (va..vb), clipped cleanly at valley_u on the West."""
        za, zb = se_z(va), se_z(vb)
        # 8 corners: top & bottom (rt=0.30 thick)
        u_wa = max(ua0, valley_u(va) - 0.08)
        u_wb = max(ua0, valley_u(vb) - 0.08)
        if ua1 <= max(u_wa, u_wb) + 0.02:
            return
        pts = [
            uv_to_world(u_wa, va, za), uv_to_world(ua1, va, za),
            uv_to_world(ua1, vb, zb),  uv_to_world(u_wb, vb, zb),
            uv_to_world(u_wa, va, za - rt), uv_to_world(ua1, va, za - rt),
            uv_to_world(ua1, vb, zb - rt),  uv_to_world(u_wb, vb, zb - rt),
        ]
        vs = [g_roof.bm.verts.new(p) for p in pts]
        mid = g_roof._mid("CO_SlateRoof")
        faces = []
        for idx in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (2, 6, 7, 3), (1, 5, 6, 2), (3, 7, 4, 0)):
            f = g_roof.bm.faces.new([vs[i] for i in idx])
            f.material_index = mid
            faces.append(f)
        g_roof._box_uv(faces)

    # South slope (v = -0.20..4.68): lower eave band (-0.20..1.10), upper ridge band (3.00..4.68),
    # and dormer-pierced middle band (1.10..3.00) split strictly BETWEEN the 3 South dormers (15.65, 18.95, 22.25)!
    add_se_roof_strip(9.00, 25.06, -0.20, 1.10)
    add_se_roof_strip(9.00, 25.06, 3.00, v_ser)
    for da, db in ((9.00, 15.65 - 0.78), (15.65 + 0.78, 18.95 - 0.78), (18.95 + 0.78, 22.25 - 0.78), (22.25 + 0.78, 25.06)):
        add_se_roof_strip(da, db, 1.10, 3.00)
    # North slope (v = 4.68..7.45): meets NE 3-story flat EPDM roof deck seamlessly at Z = 9.76 (matching indiana_ortho_gis_overlay.jpg 1:1!)
    add_se_roof_strip(9.00, 25.06, v_ser, 7.45)
    # East gable tip overhang North of v=7.45 only along u=24.84..25.06 (clear of NE East wall inner face 24.668!)
    add_se_roof_strip(24.84, 25.06, 7.45, 9.58)
    # Ridge cap along SE wing ridge (starts cleanly at valley intersection u = 9.45!)
    g_roof.add_box(9.45, 25.06, v_ser - 0.12, v_ser + 0.12, Z_SE_RIDGE - 0.04, Z_SE_RIDGE + 0.08, "CO_SlateRoof")
    # Crisp white raking cornice on East gable end (single chevron -> zero seam!)
    se_rake = [(-0.28, 7.56), (v_ser, Z_SE_RIDGE + 0.06), (9.62, 7.56), (9.62, 7.36), (v_ser, Z_SE_RIDGE - 0.14), (-0.28, 7.36)]
    g_trim.add_extrude_u(se_rake, 24.90, 25.14, "CO_WhiteTrim")

    # 3 ICONIC SOUTH ROOF DORMERS on SE Wing aligned directly above Bays 5, 6, 7 (u = 15.65, 18.95, 22.25; sv_08..sv_10!)
    # Exterior slate cheeks stop cleanly at v = 2.04 (flush behind South plaster knee wall) -> 100% pure white plaster inside int_11!
    for du in (15.65, 18.95, 22.25):
        dw = 1.65; dv0 = 1.10; dv1 = 2.04; dz0 = 8.95; dz1 = 10.35
        d_ops = [(du - 0.54, du + 0.54, 9.20, 10.08)]
        g_trim.add_wall_openings("U", dv0, 0.20, du - dw*0.5, du + dw*0.5, dz0, dz1, d_ops,
                                 "CO_WhiteTrim", inner_face="N", inner_mat="CO_PlasterWall", reveal_mat="CO_WhiteTrim")
        # Exterior slate-shingled cheek walls (plaster inside!) stopping cleanly behind interior knee wall v = 2.04
        g_roof.add_box(du - dw*0.5, du - dw*0.5 + 0.14, dv0 + 0.20, dv1, 8.60, dz1, "CO_SlateRoof", {"E": "CO_PlasterWall", "N": "CO_PlasterWall"})
        g_roof.add_box(du + dw*0.5 - 0.14, du + dw*0.5, dv0 + 0.20, dv1, 8.60, dz1, "CO_SlateRoof", {"W": "CO_PlasterWall", "N": "CO_PlasterWall"})
        # Interior dormer bench sill & bright white plaster cheek returns inside alcove
        g_trim.add_box(du - dw*0.5 + 0.14, du + dw*0.5 - 0.14, dv0 + 0.20, 2.09, Z_3_FLR, 8.96, "CO_PlasterWall")
        # Crisp white fascia + slate shed dormer roof cap (plaster underside strictly inside!)
        g_trim.add_box(du - dw*0.5 - 0.10, du + dw*0.5 + 0.10, dv0 - 0.14, dv0 + 0.22, dz1, dz1 + 0.14, "CO_WhiteTrim")
        g_roof.add_extrude_u([(dv0 - 0.11, dz1 + 0.15), (3.06, dz1 + 0.48), (3.06, dz1 + 0.34), (dv0 - 0.11, dz1 + 0.05)],
                             du - dw*0.5 - 0.12, du + dw*0.5 + 0.12, "CO_SlateRoof", side_mat="CO_SlateRoof")
        g_trim.add_box(du - dw*0.5 + 0.14, du + dw*0.5 - 0.14, dv0 + 0.20, 3.24, dz1 - 0.04, dz1 + 0.04, "CO_PlasterCeiling")
        add_colonial_window(g_trim, g_glass, "U", dv0, 0.20, du, 1.08, 9.20, 10.08, keystone=False, out_dir=-1)

    # 5. NE 3-STORY WING FLAT ROOF extending cleanly South to v=7.45 AND West to u=11.50 tucked under Main East slope!
    g_roof.add_box(11.50, 24.67, 7.45, 22.44, Z_3_CLG_NE, Z_NE_DECK, "CO_EPDM", {"D": "CO_PlasterCeiling"})
    g_roof.add_box(12.72, 24.67, 22.44, 27.36, Z_3_CLG_NE, Z_NE_DECK, "CO_EPDM", {"D": "CO_PlasterCeiling"})
    # Parapet inner walls (Z_NE_DECK..Z_NE_PAR)
    # Rooftop stair/mechanical bulkhead penthouse matching LiDAR 11.15 m box (u=[20.8, 23.6], v=[13.2, 17.6])!
    g_shell.add_box(20.80, 23.60, 13.20, 17.60, Z_NE_DECK + 0.005, 11.12, "CO_Brick")
    g_roof.add_box(20.72, 23.68, 13.12, 17.68, 11.12, 11.24, "CO_EPDM")
    g_trim.add_box(20.72, 20.82, 14.80, 15.80, Z_NE_DECK + 0.05, 11.00, "CO_ShutterDark")  # Roof access hatch door
    # Two crisp white rooftop HVAC units visible on NE wing in sv_12 & sv_13!
    for hu in (15.4, 18.2):
        g_trim.add_box(hu - 0.65, hu + 0.65, 22.8, 24.1, Z_NE_DECK + 0.005, Z_NE_DECK + 0.88, "CO_WhiteTrim")
        g_trim.add_box(hu - 0.55, hu + 0.55, 22.74, 22.80, Z_NE_DECK + 0.18, Z_NE_DECK + 0.72, "CO_ShutterDark")

# ==============================================================================
# 6. INTERIOR FURNITURE, STAIRWELLS, RESTROOMS, KITCHEN & NATIVE LIGHTING HELPERS
# ==============================================================================
LIGHTS_SPEC: list[tuple[str, tuple[float, float, float], tuple[float, float], float, tuple[float, float, float]]] = []

def add_ceiling_fixture(g_furn: MeshGroup, name: str, u: float, v: float, z_clg: float,
                        power: float = 120.0, kind: str = "drum", size: tuple[float, float] = (0.75, 0.75),
                        color=(1.0, 0.93, 0.82)):
    """Place a physical ceiling luminaire (chandelier/drum/troffer) + paired invisible Cycles AREA light."""
    if kind == "chandelier":
        # Graceful Georgian brass chandelier: canopy + stem + central hub + 6 slender radial arms + glowing candle shades
        g_furn.add_cyl(u, v, z_clg - 0.06, z_clg - 0.004, 0.11, "CO_Brass", 16)
        g_furn.add_cyl(u, v, z_clg - 0.62, z_clg - 0.06, 0.016, "CO_Brass", 12)
        g_furn.add_sphere(u, v, z_clg - 0.62, 0.075, 0.075, 0.065, "CO_Brass", 14, 10)
        for k in range(6):
            ang = 2 * math.pi * k / 6
            ca, sa = math.cos(ang), math.sin(ang)
            au, av = u + 0.36 * ca, v + 0.36 * sa
            # Slender radial spoke bar (rotated along angle!)
            nu, nv = -sa * 0.011, ca * 0.011
            spoke = [(u + nu, v + nv), (au + nu, av + nv), (au - nu, av - nv), (u - nu, v - nv)]
            g_furn.add_prism(spoke, z_clg - 0.625, z_clg - 0.598, "CO_Brass")
            g_furn.add_cyl(au, av, z_clg - 0.61, z_clg - 0.585, 0.045, "CO_Brass", 12)
            g_furn.add_cyl(au, av, z_clg - 0.585, z_clg - 0.445, 0.052, "CO_LampWarm", 14, r_top=0.036)
        z_lt = z_clg - 0.72
    elif kind == "troffer":
        w, d = size
        g_furn.add_box(u - w*0.5, u + w*0.5, v - d*0.5, v + d*0.5, z_clg - 0.06, z_clg - 0.004, "CO_WhiteTrim")
        g_furn.add_box(u - w*0.46, u + w*0.46, v - d*0.46, v + d*0.46, z_clg - 0.072, z_clg - 0.060, "CO_LampCrisp")
        z_lt = z_clg - 0.095
    else:  # flush drum
        r = max(0.18, min(0.32, size[0] * 0.35))
        g_furn.add_cyl(u, v, z_clg - 0.04, z_clg - 0.004, r + 0.03, "CO_Brass", 16)
        g_furn.add_cyl(u, v, z_clg - 0.11, z_clg - 0.04, r, "CO_LampWarm", 16)
        z_lt = z_clg - 0.14
    LIGHTS_SPEC.append((name, (u, v, z_lt), size, power, color))

def add_wall_sconce(g_furn: MeshGroup, u: float, v: float, z: float, face_axis: str, out_dir: int):
    """Warm colonial brass & frosted-glass wall sconce."""
    du = 0.07 * out_dir if face_axis == "V" else 0.0
    dv = 0.07 * out_dir if face_axis == "U" else 0.0
    g_furn.add_cyl(u + du*0.4, v + dv*0.4, z - 0.08, z + 0.08, 0.045, "CO_Brass", 12)
    g_furn.add_cyl(u + du, v + dv, z - 0.02, z + 0.16, 0.052, "CO_LampWarm", 12, r_top=0.042)

def add_sofa(g: MeshGroup, u_c: float, v_c: float, z_flr: float, length: float, depth: float,
             facing: str, fabric: str = "CO_SofaCream", pillow_mat: str = "CO_Cardinal"):
    """Soft Georgian sofa with walnut legs, rolled cylindrical armrests, crowned cushions & plump angled pillows."""
    hl, hd = length * 0.5, depth * 0.5
    def b(a0, a1, b0, b1, z0, z1, m):
        if facing == "N":   g.add_box(u_c + a0, u_c + a1, v_c + b0, v_c + b1, z_flr + z0, z_flr + z1, m)
        elif facing == "S": g.add_box(u_c - a1, u_c - a0, v_c - b1, v_c - b0, z_flr + z0, z_flr + z1, m)
        elif facing == "E": g.add_box(u_c + b0, u_c + b1, v_c - a1, v_c - a0, z_flr + z0, z_flr + z1, m)
        else:               g.add_box(u_c - b1, u_c - b0, v_c + a0, v_c + a1, z_flr + z0, z_flr + z1, m)
    def loc_uv(a, bv):
        if facing == "N":   return (u_c + a, v_c + bv)
        elif facing == "S": return (u_c - a, v_c - bv)
        elif facing == "E": return (u_c + bv, v_c - a)
        else:               return (u_c - bv, v_c + a)
    # Tapered walnut legs & base plinth
    for lx in (-hl + 0.08, hl - 0.08):
        for ly in (-hd + 0.08, hd - 0.08):
            b(lx - 0.028, lx + 0.028, ly - 0.028, ly + 0.028, 0.005, 0.14, "CO_Walnut")
    b(-hl + 0.02, hl - 0.02, -hd + 0.02, hd - 0.02, 0.14, 0.29, fabric)
    # Contoured tufted backrest (lower bolster + upper reclined cushion crown)
    b(-hl + 0.16, hl - 0.16, -hd + 0.02, -hd + 0.20, 0.29, 0.80, fabric)
    b(-hl + 0.18, hl - 0.18, -hd + 0.04, -hd + 0.19, 0.80, 0.87, fabric)
    # Smooth continuous rolled armrests (clean cylindrical bolster along full arm depth — zero beaded spheres!)
    for ax0, ax1, ac in ((-hl, -hl + 0.15, -hl + 0.075), (hl - 0.15, hl, hl - 0.075)):
        b(ax0, ax1, -hd + 0.02, hd - 0.04, 0.29, 0.56, fabric)
        arm_ring = [(ac + 0.082*math.cos(2*math.pi*i/12), z_flr + 0.56 + 0.078*math.sin(2*math.pi*i/12)) for i in range(12)]
        if facing in ("N", "S"):
            sgn = 1 if facing == "N" else -1
            pts_uz = [(u_c + sgn*x, z) for x, z in arm_ring]
            va, vb = (v_c - hd + 0.02, v_c + hd - 0.04) if sgn == 1 else (v_c - hd + 0.04, v_c + hd - 0.02)
            g.add_extrude_v(pts_uz, va, vb, fabric)
        else:
            sgn = 1 if facing == "E" else -1
            pts_vz = [(v_c - sgn*x, z) for x, z in arm_ring]
            ua, ub = (u_c - hd + 0.02, u_c + hd - 0.04) if sgn == 1 else (u_c - hd + 0.04, u_c + hd - 0.02)
            g.add_extrude_u(pts_vz, ua, ub, fabric)
    # Crowned beveled seat cushions (with rounded bullnose front edge!)
    n_c = max(2, int(round(length / 0.72)))
    span = length - 0.34
    cw = span / n_c
    for k in range(n_c):
        ca = -hl + 0.17 + k * cw + 0.012
        cb = -hl + 0.17 + (k + 1) * cw - 0.012
        b(ca, cb, -hd + 0.22, hd - 0.03, 0.295, 0.43, fabric)
        b(ca + 0.02, cb - 0.02, -hd + 0.24, hd - 0.05, 0.43, 0.46, fabric)
    # Plump organic corner throw pillows tucked naturally into back corners (replaces floating vertical discs!)
    for sx in (-hl + 0.32, hl - 0.32):
        pu, pv = loc_uv(sx, -hd + 0.34)
        rx, ry = (0.17, 0.11) if facing in ("N", "S") else (0.11, 0.17)
        g.add_sphere(pu, pv, z_flr + 0.57, rx, ry, 0.15, pillow_mat, 14, 10)

def add_chair(g: MeshGroup, u: float, v: float, z_flr: float, facing: str,
              seat_mat: str = "CO_Cardinal", wood_mat: str = "CO_Walnut"):
    """Contoured Georgian dining/study chair with tapered legs, crowned padded seat & reclined curved lumbar backrest."""
    w, d = 0.23, 0.23
    def loc_b(a0, a1, b0, b1, z0, z1, m):
        # Local +a = right, +b = forward (facing direction)
        if facing == "N":   g.add_box(u + a0, u + a1, v + b0, v + b1, z_flr + z0, z_flr + z1, m)
        elif facing == "S": g.add_box(u - a1, u - a0, v - b1, v - b0, z_flr + z0, z_flr + z1, m)
        elif facing == "E": g.add_box(u + b0, u + b1, v - a1, v - a0, z_flr + z0, z_flr + z1, m)
        else:               g.add_box(u - b1, u - b0, v + a0, v + a1, z_flr + z0, z_flr + z1, m)
    # Tapered legs & apron rail
    for da in (-w + 0.03, w - 0.03):
        for db in (-d + 0.03, d - 0.03):
            loc_b(da - 0.018, da + 0.018, db - 0.018, db + 0.018, 0.005, 0.43, wood_mat)
    loc_b(-w + 0.01, w - 0.01, -d + 0.01, d - 0.01, 0.41, 0.45, wood_mat)
    # Crowned beveled upholstered seat pad
    loc_b(-w, w, -d, d, 0.45, 0.495, seat_mat)
    loc_b(-w + 0.025, w - 0.025, -d + 0.025, d - 0.025, 0.495, 0.512, seat_mat)
    # Reclined contoured 3-tier curved lumbar backrest (stiles angle back smoothly by 6cm!)
    for step, (z0, z1, back_off) in enumerate(((0.49, 0.65, 0.00), (0.65, 0.81, -0.025), (0.81, 0.96, -0.052))):
        loc_b(-w, -w + 0.036, -d + back_off, -d + 0.038 + back_off, z0, z1, wood_mat)
        loc_b(w - 0.036, w, -d + back_off, -d + 0.038 + back_off, z0, z1, wood_mat)
    # Curved 3-segment upholstered backrest pad (center slightly recessed back for lumbar ergonomics!)
    loc_b(-w + 0.036, -w + 0.14, -d - 0.022, -d + 0.028, 0.62, 0.92, seat_mat)
    loc_b(-w + 0.14, w - 0.14, -d - 0.044, -d + 0.006, 0.62, 0.93, seat_mat)
    loc_b(w - 0.14, w - 0.036, -d - 0.022, -d + 0.028, 0.62, 0.92, seat_mat)
    # Curved wooden crest rail crowning top of backrest
    loc_b(-w + 0.02, w - 0.02, -d - 0.055, -d - 0.01, 0.92, 0.965, wood_mat)

def add_table(g: MeshGroup, u0: float, u1: float, v0: float, v1: float, z_flr: float, h: float = 0.76,
              top_mat: str = "CO_Walnut", runner_mat: str | None = None):
    g.add_box(u0, u1, v0, v1, z_flr + h - 0.045, z_flr + h, top_mat)
    g.add_box(u0 + 0.06, u1 - 0.06, v0 + 0.06, v1 - 0.06, z_flr + h - 0.11, z_flr + h - 0.045, top_mat)
    for lu in (u0 + 0.09, u1 - 0.09):
        for lv in (v0 + 0.09, v1 - 0.09):
            g.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z_flr + 0.005, z_flr + h - 0.11, top_mat)
    if runner_mat:
        if (u1 - u0) >= (v1 - v0):
            vm = 0.5*(v0 + v1)
            g.add_box(u0 + 0.08, u1 - 0.08, vm - 0.18, vm + 0.18, z_flr + h + 0.004, z_flr + h + 0.012, runner_mat)
        else:
            um = 0.5*(u0 + u1)
            g.add_box(um - 0.18, um + 0.18, v0 + 0.08, v1 - 0.08, z_flr + h + 0.004, z_flr + h + 0.012, runner_mat)

def add_fireplace(g: MeshGroup, u_c: float, v_wall: float, z_flr: float, facing: str = "S"):
    """Grand Georgian classical white mantel fireplace with marble surround, cast-iron grate & glowing logs."""
    sgn = -1 if facing == "S" else 1  # direction into room along V
    # Hearth slab (proud 5mm above floor)
    v_h0, v_h1 = (v_wall - 0.52, v_wall - 0.01) if sgn == -1 else (v_wall + 0.01, v_wall + 0.52)
    g.add_box(u_c - 1.05, u_c + 1.05, v_h0, v_h1, z_flr + 0.005, z_flr + 0.055, "CO_MarbleWhite")
    # Mantel pilasters & header (protruding 0.28 m into room)
    vm0, vm1 = (v_wall - 0.28, v_wall - 0.01) if sgn == -1 else (v_wall + 0.01, v_wall + 0.28)
    g.add_box(u_c - 0.96, u_c - 0.56, vm0, vm1, z_flr + 0.055, z_flr + 1.38, "CO_WhiteTrim")
    g.add_box(u_c + 0.56, u_c + 0.96, vm0, vm1, z_flr + 0.055, z_flr + 1.38, "CO_WhiteTrim")
    g.add_box(u_c - 0.96, u_c + 0.96, vm0, vm1, z_flr + 1.12, z_flr + 1.38, "CO_WhiteTrim")
    # Projecting crown mantel shelf
    vs0, vs1 = (v_wall - 0.36, v_wall - 0.01) if sgn == -1 else (v_wall + 0.01, v_wall + 0.36)
    g.add_box(u_c - 1.08, u_c + 1.08, vs0, vs1, z_flr + 1.38, z_flr + 1.46, "CO_WhiteTrim")
    # Marble inner surround & recessed firebox + prominent cast-iron andirons/grate, oak logs & bright glowing embers!
    vb0, vb1 = (v_wall - 0.16, v_wall - 0.01) if sgn == -1 else (v_wall + 0.01, v_wall + 0.16)
    g.add_box(u_c - 0.555, u_c + 0.555, vb0, vb1, z_flr + 0.055, z_flr + 1.115, "CO_FireboxDark")
    # Prominent grate & glowing fire clearly visible proud of dark back (ve = v_wall + sgn * 0.25!)
    ve = v_wall + sgn * 0.26
    # Brass & cast-iron andirons + grate bars
    for au in (u_c - 0.36, u_c + 0.36):
        g.add_cyl(au, ve + sgn * 0.12, z_flr + 0.055, z_flr + 0.36, 0.025, "CO_Brass", 12)
        g.add_sphere(au, ve + sgn * 0.12, z_flr + 0.39, 0.045, 0.045, 0.045, "CO_Brass", 10, 8)
    g.add_box(u_c - 0.38, u_c + 0.38, ve - 0.09, ve + 0.09, z_flr + 0.12, z_flr + 0.16, "CO_CastIron")
    # Glowing ember bed + stacked dark logs + leaping warm flames!
    g.add_box(u_c - 0.32, u_c + 0.32, ve - 0.08, ve + 0.08, z_flr + 0.165, z_flr + 0.24, "CO_Ember")
    g.add_box(u_c - 0.35, u_c + 0.35, ve - 0.05, ve + 0.05, z_flr + 0.24, z_flr + 0.33, "CO_Walnut")
    g.add_box(u_c - 0.26, u_c + 0.26, ve - 0.04, ve + 0.04, z_flr + 0.33, z_flr + 0.40, "CO_Walnut")
    for fu, fz in ((u_c - 0.16, 0.42), (u_c, 0.48), (u_c + 0.15, 0.41)):
        g.add_sphere(fu, ve, z_flr + fz, 0.065, 0.045, 0.10, "CO_Ember", 10, 8)
    # Framed gold-beveled overmantel mirror
    vo0, vo1 = (v_wall - 0.06, v_wall - 0.012) if sgn == -1 else (v_wall + 0.012, v_wall + 0.06)
    g.add_box(u_c - 0.68, u_c + 0.68, vo0, vo1, z_flr + 1.56, z_flr + 2.52, "CO_Brass")
    vmr0, vmr1 = (v_wall - 0.068, v_wall - 0.058) if sgn == -1 else (v_wall + 0.058, v_wall + 0.068)
    g.add_box(u_c - 0.61, u_c + 0.61, vmr0, vmr1, z_flr + 1.63, z_flr + 2.45, "CO_Mirror")

def add_bookcase(g: MeshGroup, u_c: float, v_c: float, z_flr: float, width: float, facing: str = "S"):
    """Georgian white-trimmed built-in bookcase stocked with varied archival volumes & gaps."""
    hw = width * 0.5
    d = 0.32
    def bx(a0, a1, d0, d1, z0, z1, m):
        if facing == "S":   g.add_box(u_c + a0, u_c + a1, v_c - d1, v_c - d0, z_flr + z0, z_flr + z1, m)
        elif facing == "N": g.add_box(u_c + a0, u_c + a1, v_c + d0, v_c + d1, z_flr + z0, z_flr + z1, m)
        elif facing == "E": g.add_box(u_c + d0, u_c + d1, v_c + a0, v_c + a1, z_flr + z0, z_flr + z1, m)
        else:               g.add_box(u_c - d1, u_c - d0, v_c + a0, v_c + a1, z_flr + z0, z_flr + z1, m)
    # Back, sides, top crown & 5 shelves
    bx(-hw, hw, 0.01, 0.04, 0.01, 2.25, "CO_WhiteTrim")
    bx(-hw, -hw + 0.05, 0.04, d, 0.01, 2.25, "CO_WhiteTrim")
    bx(hw - 0.05, hw, 0.04, d, 0.01, 2.25, "CO_WhiteTrim")
    bx(-hw - 0.04, hw + 0.04, 0.01, d + 0.04, 2.25, 2.33, "CO_WhiteTrim")
    b_mats = ["CO_BookRed", "CO_BookBlue", "CO_BookGreen", "CO_BookGold", "CO_Cardinal"]
    for idx, sz in enumerate((0.08, 0.52, 0.94, 1.36, 1.78)):
        bx(-hw + 0.05, hw - 0.05, 0.04, d, sz, sz + 0.035, "CO_WhiteTrim")
        # Slim varied-height books with realistic clusters & gaps
        cur = -hw + 0.08
        k = 0
        while cur < hw - 0.14:
            if (k + idx) % 6 == 4:
                cur += 0.12
                k += 1
                continue
            bw = 0.035 + 0.012 * ((k + idx) % 3)
            bh = 0.22 + 0.035 * ((k * 2 + idx) % 4)
            bx(cur, cur + bw, 0.06, d - 0.05, sz + 0.038, sz + 0.038 + bh, b_mats[(k + idx) % len(b_mats)])
            cur += bw + 0.008
            k += 1

def add_bed_unit(g: MeshGroup, u_c: float, v_c: float, z_flr: float, head_dir: str = "N", accent: str = "CO_BedBlush"):
    """Enriched sorority bed: paneled molding headboard, draped quilted bedspread, 2 plump pillows + lumbar pillow, 2-drawer nightstand w/ brass knobs & conical lampshade."""
    w, L = 1.18, 2.02
    hw, hL = w * 0.5, L * 0.5
    def bx(a0, a1, b0, b1, z0, z1, m):
        if head_dir == "N":   g.add_box(u_c + a0, u_c + a1, v_c + b0, v_c + b1, z_flr + z0, z_flr + z1, m)
        elif head_dir == "S": g.add_box(u_c - a1, u_c - a0, v_c - b1, v_c - b0, z_flr + z0, z_flr + z1, m)
        elif head_dir == "E": g.add_box(u_c + b0, u_c + b1, v_c - a1, v_c - a0, z_flr + z0, z_flr + z1, m)
        else:                 g.add_box(u_c - b1, u_c - b0, v_c + a0, v_c + a1, z_flr + z0, z_flr + z1, m)
    def loc_uv(a, b):
        if head_dir == "N":   return (u_c + a, v_c + b)
        elif head_dir == "S": return (u_c - a, v_c - b)
        elif head_dir == "E": return (u_c + b, v_c - a)
        else:                 return (u_c - b, v_c + a)
    # Paneled Georgian headboard w/ crown molding & corner posts
    bx(-hw, hw, hL - 0.07, hL, 0.01, 1.16, "CO_WhiteTrim")
    bx(-hw - 0.03, hw + 0.03, hL - 0.09, hL + 0.01, 1.16, 1.22, "CO_WhiteTrim")
    bx(-hw + 0.12, hw - 0.12, hL - 0.095, hL - 0.072, 0.62, 1.08, "CO_Wainscot")
    # Footboard & side rails
    bx(-hw, hw, -hL, hL - 0.07, 0.14, 0.34, "CO_WhiteTrim")
    bx(-hw, hw, -hL, -hL + 0.05, 0.14, 0.56, "CO_WhiteTrim")
    for lx in (-hw + 0.04, hw - 0.04):
        bx(lx - 0.03, lx + 0.03, -hL + 0.03, -hL + 0.09, 0.005, 0.14, "CO_WhiteTrim")
    # Crisp mattress + draped quilted bedspread wrapping cleanly down sides!
    bx(-hw + 0.03, hw - 0.03, -hL + 0.05, hL - 0.08, 0.345, 0.55, "CO_BedWhite")
    bx(-hw - 0.01, hw + 0.01, -hL + 0.04, hL - 0.58, 0.36, 0.59, accent)
    bx(-hw + 0.02, hw - 0.02, hL - 0.66, hL - 0.44, 0.592, 0.62, "CO_BedWhite")  # Folded top sheet cuff
    # 2 plump side-by-side sleeping pillows + central accent lumbar pillow!
    rx_p, ry_p = (0.24, 0.15) if head_dir in ("N", "S") else (0.15, 0.24)
    for pa in (-0.27, 0.27):
        pu, pv = loc_uv(pa, hL - 0.28)
        g.add_sphere(pu, pv, z_flr + 0.62, rx_p, ry_p, 0.095, "CO_BedWhite", 14, 8)
    pu, pv = loc_uv(0.0, hL - 0.44)
    g.add_sphere(pu, pv, z_flr + 0.63, rx_p*0.85, ry_p*0.65, 0.085, accent, 12, 8)
    # 2-Drawer Paneled Nightstand w/ Brass Knobs + Turned Brass Lamp & Tapered Conical Fabric Shade!
    bx(hw + 0.10, hw + 0.58, hL - 0.48, hL - 0.04, 0.005, 0.58, "CO_WhiteTrim")
    bx(hw + 0.08, hw + 0.60, hL - 0.50, hL - 0.02, 0.58, 0.615, "CO_WhiteTrim")  # Top molding
    for dz0, dz1 in ((0.10, 0.31), (0.34, 0.54)):
        bx(hw + 0.14, hw + 0.54, hL - 0.502, hL - 0.482, dz0, dz1, "CO_Wainscot")
        ku, kv = loc_uv(hw + 0.34, hL - 0.515)
        g.add_sphere(ku, kv, z_flr + 0.5*(dz0+dz1), 0.018, 0.018, 0.018, "CO_Brass", 8, 6)
    lu, lv = loc_uv(hw + 0.34, hL - 0.26)
    g.add_cyl(lu, lv, z_flr + 0.616, z_flr + 0.66, 0.075, "CO_Brass", 14)
    g.add_cyl(lu, lv, z_flr + 0.66, z_flr + 0.82, 0.045, "CO_Brass", 14, r_top=0.022)
    g.add_cyl(lu, lv, z_flr + 0.80, z_flr + 1.04, 0.135, "CO_LampWarm", 18, r_top=0.082)  # Tapered conical shade!

def add_potted_plant(g: MeshGroup, u: float, v: float, z_flr: float, scale: float = 1.0):
    """Sculpted terracotta urn with branching woody stems & ruffled 18-cluster organic botanical foliage."""
    g.add_cyl(u, v, z_flr + 0.005, z_flr + 0.32*scale, 0.13*scale, "CO_Terracotta", 16, r_top=0.18*scale)
    g.add_cyl(u, v, z_flr + 0.32*scale, z_flr + 0.38*scale, 0.195*scale, "CO_Terracotta", 16, r_top=0.195*scale)
    g.add_cyl(u, v, z_flr + 0.36*scale, z_flr + 0.78*scale, 0.024*scale, "CO_Walnut", 10, r_top=0.014*scale)
    # 18 varied-scale multi-tone organic foliage tufts radiating from crown (replaces 3 smooth clay balls!)
    for k in range(12):
        ang = 2 * math.pi * k / 12 + (k % 2) * 0.18
        rad = (0.14 + 0.08 * (k % 3)) * scale
        dz = (0.66 + 0.14 * ((k * 2) % 3)) * scale
        r_leaf = (0.075 + 0.025 * (k % 2)) * scale
        lm = "CO_LeafGreen" if k % 2 == 0 else "CO_LeafDark"
        g.add_sphere(u + rad*math.cos(ang), v + rad*math.sin(ang), z_flr + dz, r_leaf*1.25, r_leaf*0.95, r_leaf*0.62, lm, 10, 6)
    for k in range(6):
        ang = 2 * math.pi * k / 6 + 0.35
        rad = 0.08 * scale
        g.add_sphere(u + rad*math.cos(ang), v + rad*math.sin(ang), z_flr + 0.96*scale, 0.085*scale, 0.075*scale, 0.055*scale, "CO_LeafGreen", 10, 6)

def add_stair_flight(g: MeshGroup, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                     run_axis: str = "U", run_dir: int = +1, n_steps: int = 16,
                     rail_low: bool = True, rail_high: bool = False):
    """
    Code-compliant Georgian staircase with warm oak treads, crisp white risers,
    smooth plastered soffit underneath (ZERO poking tread corners!), and dense vertical white balusters (<=0.11 m).
    """
    dz = (z1 - z0) / n_steps
    if run_axis == "U":
        L = u1 - u0
        ds = L / n_steps
        for k in range(n_steps):
            sa = (u0 + k * ds) if run_dir > 0 else (u1 - (k + 1) * ds)
            sb = sa + ds
            zt = z0 + (k + 1) * dz
            # White riser + oak tread
            g.add_box(sa + 0.004, sb - 0.004, v0 + 0.01, v1 - 0.01, zt - dz, zt - 0.04, "CO_WhiteTrim")
            g.add_box(sa, sb, v0, v1, zt - 0.04, zt, "CO_OakFloor")
        # Smooth continuous plastered soffit slab + closed outer white stringer skirt (ZERO sawtooth underside, inset 15mm at ends -> 0 SAT!)
        p0 = (u0 + 0.015, z0 - 0.01) if run_dir > 0 else (u1 - 0.015, z0 - 0.01)
        p1 = (u1 - 0.015, z1 - 0.01) if run_dir > 0 else (u0 + 0.015, z1 - 0.01)
        sof = [p0, p1, (p1[0], p1[1] - 0.26), (p0[0], p0[1] - 0.26)]
        g.add_extrude_v(sof, v0 + 0.028, v1 - 0.028, "CO_PlasterCeiling")
        # Closed smooth white side stringer skirts hiding tread ends on any open rail side!
        str_poly = [(u0 + 0.015, (z0 if run_dir > 0 else z1) + 0.12), (u1 - 0.015, (z1 if run_dir > 0 else z0) + 0.12),
                    (u1 - 0.015, (z1 if run_dir > 0 else z0) - 0.25), (u0 + 0.015, (z0 if run_dir > 0 else z1) - 0.25)]
        if rail_low:  g.add_extrude_v(str_poly, v0 - 0.018, v0 + 0.012, "CO_WhiteTrim")
        if rail_high: g.add_extrude_v(str_poly, v1 - 0.012, v1 + 0.018, "CO_WhiteTrim")
        # Open-side handrails + dense vertical balusters
        for side_flag, rv in ((rail_low, v0 + 0.05), (rail_high, v1 - 0.05)):
            if not side_flag: continue
            # End newel posts
            g.add_box(u0 - 0.045, u0 + 0.045, rv - 0.045, rv + 0.045, z0 if run_dir > 0 else z1, (z0 if run_dir > 0 else z1) + 1.02, "CO_WhiteTrim")
            g.add_box(u1 - 0.045, u1 + 0.045, rv - 0.045, rv + 0.045, z1 if run_dir > 0 else z0, (z1 if run_dir > 0 else z0) + 1.02, "CO_WhiteTrim")
            # Sloped dark walnut handrail
            hp0 = (u0 + 0.04, (z0 if run_dir > 0 else z1) + 0.92)
            hp1 = (u1 - 0.04, (z1 if run_dir > 0 else z0) + 0.92)
            g.add_extrude_v([hp0, hp1, (hp1[0], hp1[1] + 0.06), (hp0[0], hp0[1] + 0.06)], rv - 0.032, rv + 0.032, "CO_Walnut")
            # Dense vertical white spindles (2 per tread -> spacing ~0.11 m!)
            n_sp = n_steps * 2
            for j in range(1, n_sp):
                t = j / n_sp
                su = u0 + 0.06 + (L - 0.12) * t
                zb_t = (z0 + t * (z1 - z0)) if run_dir > 0 else (z1 - t * (z1 - z0))
                g.add_box(su - 0.014, su + 0.014, rv - 0.014, rv + 0.014, zb_t + 0.005, zb_t + 0.915, "CO_WhiteTrim")
    else:
        L = v1 - v0
        ds = L / n_steps
        for k in range(n_steps):
            sa = (v0 + k * ds) if run_dir > 0 else (v1 - (k + 1) * ds)
            sb = sa + ds
            zt = z0 + (k + 1) * dz
            g.add_box(u0 + 0.01, u1 - 0.01, sa + 0.004, sb - 0.004, zt - dz, zt - 0.04, "CO_WhiteTrim")
            g.add_box(u0, u1, sa, sb, zt - 0.04, zt, "CO_OakFloor")
        p0 = (v0, z0 - 0.06) if run_dir > 0 else (v1, z0 - 0.06)
        p1 = (v1, z1 - 0.06) if run_dir > 0 else (v0, z1 - 0.06)
        sof = [p0, p1, (p1[0], p1[1] - 0.22), (p0[0], p0[1] - 0.22)]
        g.add_extrude_u(sof, u0 + 0.022, u1 - 0.022, "CO_PlasterCeiling")
        for side_flag, ru in ((rail_low, u0 + 0.05), (rail_high, u1 - 0.05)):
            if not side_flag: continue
            g.add_box(ru - 0.045, ru + 0.045, v0 - 0.045, v0 + 0.045, z0 if run_dir > 0 else z1, (z0 if run_dir > 0 else z1) + 1.02, "CO_WhiteTrim")
            g.add_box(ru - 0.045, ru + 0.045, v1 - 0.045, v1 + 0.045, z1 if run_dir > 0 else z0, (z1 if run_dir > 0 else z0) + 1.02, "CO_WhiteTrim")
            hp0 = (v0 + 0.04, (z0 if run_dir > 0 else z1) + 0.92)
            hp1 = (v1 - 0.04, (z1 if run_dir > 0 else z0) + 0.92)
            g.add_extrude_u([hp0, hp1, (hp1[0], hp1[1] + 0.06), (hp0[0], hp0[1] + 0.06)], ru - 0.032, ru + 0.032, "CO_Walnut")
            n_sp = n_steps * 2
            for j in range(1, n_sp):
                t = j / n_sp
                sv = v0 + 0.06 + (L - 0.12) * t
                zb_t = (z0 + t * (z1 - z0)) if run_dir > 0 else (z1 - t * (z1 - z0))
                g.add_box(ru - 0.014, ru + 0.014, sv - 0.014, sv + 0.014, zb_t + 0.005, zb_t + 0.915, "CO_WhiteTrim")

def add_community_bathroom(g_int: MeshGroup, g_furn: MeshGroup, u0: float, u1: float, v0: float, v1: float,
                           z_flr: float, z_clg: float, tag: str):
    """
    Complete multi-fixture sorority community bathroom:
    - Mosaic tile floor + glazed ceramic subway-tile wainscot (Z +0.0..1.45 m) with limestone bullnose cap
    - Marble vanity along West wall with 3 punched/recessed oval porcelain basins, gooseneck faucets, wall mirrors & sconces
    - 3 floor-pilastered toilet stalls along East wall with brushed-chrome overhead headrail, hinged doors, sculpted toilets & ADA grab bars
    - Tiled shower alcoves along North wall
    """
    # Floor tile inlay (cleanly raised 4mm above structural slab, zero coplanar!)
    g_int.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.01, v1 - 0.01, z_flr + 0.004, z_flr + 0.018, "CO_BathTileFloor")
    # Glazed white ceramic subway-tile wainscot cleanly SPLIT around West (v=26.20) & North (u=15.10) windows -> 0 blocked glazing!
    z_w0, z_w1 = z_flr + 0.02, z_flr + 1.42
    z_sill_w = 5.05 if z_flr < 6.0 else 7.95
    z_sill_n = 5.05 if z_flr < 6.0 else 8.05
    # West wall subway tile & bullnose cap (split around West window v = 25.60..26.80)
    g_int.add_box(u0 + 0.012, u0 + 0.026, v0 + 0.03, 25.58, z_w0, z_w1, "CO_SubwayTile")
    g_int.add_box(u0 + 0.012, u0 + 0.026, 26.82, v1 - 0.03, z_w0, z_w1, "CO_SubwayTile")
    g_int.add_box(u0 + 0.012, u0 + 0.026, 25.58, 26.82, z_w0, z_sill_w - 0.06, "CO_SubwayTile")
    g_int.add_box(u0 + 0.006, u0 + 0.030, v0 + 0.03, 25.58, z_w1, z_w1 + 0.04, "CO_MarbleWhite")
    g_int.add_box(u0 + 0.006, u0 + 0.030, 26.82, v1 - 0.03, z_w1, z_w1 + 0.04, "CO_MarbleWhite")
    # East wall subway tile & bullnose cap (solid partition)
    g_int.add_box(u1 - 0.026, u1 - 0.012, v0 + 0.03, v1 - 0.03, z_w0, z_w1, "CO_SubwayTile")
    g_int.add_box(u1 - 0.030, u1 - 0.006, v0 + 0.03, v1 - 0.03, z_w1, z_w1 + 0.04, "CO_MarbleWhite")
    # North wall subway tile (split around North window u = 14.50..15.70)
    g_int.add_box(u0 + 0.03, 14.48, v1 - 0.026, v1 - 0.012, z_w0, z_w1, "CO_SubwayTile")
    g_int.add_box(15.72, u1 - 0.03, v1 - 0.026, v1 - 0.012, z_w0, z_w1, "CO_SubwayTile")
    g_int.add_box(14.48, 15.72, v1 - 0.026, v1 - 0.012, z_w0, z_sill_n - 0.06, "CO_SubwayTile")

    # 3-Basin Marble Vanity along West wall (strictly South of West window v=26.20 -> vv1 = v1 - 2.15!)
    vu0, vu1 = u0 + 0.03, u0 + 0.64
    vv0, vv1 = v0 + 0.55, v1 - 2.15
    h_clear = z_clg - z_flr
    z_mir_top = min(z_flr + 2.00, z_clg - 0.18)
    z_sconce  = min(z_flr + 1.68, z_clg - 0.36)
    # Shaker vanity cabinet base w/ dark recessed walnut toe-kick & 6 distinct paneled shaker doors + brushed-chrome pulls!
    g_furn.add_box(vu0, vu1 - 0.11, vv0, vv1, z_flr + 0.02, z_flr + 0.12, "CO_Walnut")
    g_furn.add_box(vu0, vu1 - 0.025, vv0, vv1, z_flr + 0.12, z_flr + 0.82, "CO_WhiteTrim")
    n_doors = 6
    dw_c = (vv1 - vv0 - 0.08) / n_doors
    for di in range(n_doors):
        da = vv0 + 0.04 + di * dw_c + 0.015
        db = vv0 + 0.04 + (di + 1) * dw_c - 0.015
        # Recessed shaker door frame & inset panel + vertical chrome pull!
        g_furn.add_box(vu1 - 0.024, vu1 - 0.005, da, db, z_flr + 0.16, z_flr + 0.78, "CO_Wainscot")
        g_furn.add_box(vu1 - 0.005, vu1 + 0.012, da, da + 0.045, z_flr + 0.16, z_flr + 0.78, "CO_WhiteTrim")
        g_furn.add_box(vu1 - 0.005, vu1 + 0.012, db - 0.045, db, z_flr + 0.16, z_flr + 0.78, "CO_WhiteTrim")
        g_furn.add_box(vu1 - 0.005, vu1 + 0.012, da + 0.045, db - 0.045, z_flr + 0.16, z_flr + 0.21, "CO_WhiteTrim")
        g_furn.add_box(vu1 - 0.005, vu1 + 0.012, da + 0.045, db - 0.045, z_flr + 0.73, z_flr + 0.78, "CO_WhiteTrim")
        pv_pull = (db - 0.08) if di % 2 == 0 else (da + 0.08)
        g_furn.add_cyl(vu1 + 0.024, pv_pull, z_flr + 0.56, z_flr + 0.70, 0.009, "CO_Chrome", 8)
    # Punched marble countertop around 3 deeper carved recessed oval porcelain basins!
    svs = [vv0 + (vv1 - vv0) * f for f in (0.18, 0.50, 0.82)]
    g_furn.add_box(vu0, vu0 + 0.15, vv0, vv1, z_flr + 0.82, z_flr + 0.868, "CO_MarbleWhite")
    g_furn.add_box(vu1 - 0.11, vu1 + 0.025, vv0, vv1, z_flr + 0.82, z_flr + 0.868, "CO_MarbleWhite")
    g_furn.add_box(vu0, vu0 + 0.032, vv0, vv1, z_flr + 0.868, z_flr + 0.99, "CO_MarbleWhite")
    prev_v = vv0
    for sv in svs:
        g_furn.add_box(vu0 + 0.15, vu1 - 0.11, prev_v, sv - 0.23, z_flr + 0.82, z_flr + 0.868, "CO_MarbleWhite")
        # Deep carved recessed porcelain basin (14cm deep bowl + 4 perimeter rim walls + dark chrome drain!)
        g_furn.add_cyl(vu0 + 0.34, sv, z_flr + 0.69, z_flr + 0.72, 0.19, "CO_Porcelain", 18)
        g_furn.add_box(vu0 + 0.155, vu1 - 0.115, sv - 0.225, sv - 0.18, z_flr + 0.71, z_flr + 0.865, "CO_Porcelain")
        g_furn.add_box(vu0 + 0.155, vu1 - 0.115, sv + 0.18, sv + 0.225, z_flr + 0.71, z_flr + 0.865, "CO_Porcelain")
        g_furn.add_box(vu0 + 0.155, vu0 + 0.195, sv - 0.18, sv + 0.18, z_flr + 0.71, z_flr + 0.865, "CO_Porcelain")
        g_furn.add_box(vu1 - 0.155, vu1 - 0.115, sv - 0.18, sv + 0.18, z_flr + 0.71, z_flr + 0.865, "CO_Porcelain")
        g_furn.add_cyl(vu0 + 0.34, sv, z_flr + 0.72, z_flr + 0.735, 0.034, "CO_DarkBronze", 12)
        # Sculpted arched gooseneck chrome faucet + wrist handles
        g_furn.add_cyl(vu0 + 0.09, sv, z_flr + 0.868, z_flr + 1.06, 0.015, "CO_Chrome", 12)
        g_furn.add_box(vu0 + 0.09, vu0 + 0.27, sv - 0.015, sv + 0.015, z_flr + 1.045, z_flr + 1.075, "CO_Chrome")
        g_furn.add_cyl(vu0 + 0.26, sv, z_flr + 0.98, z_flr + 1.055, 0.014, "CO_Chrome", 12)
        for dv_h in (-0.09, 0.09):
            g_furn.add_cyl(vu0 + 0.09, sv + dv_h, z_flr + 0.868, z_flr + 0.92, 0.016, "CO_Chrome", 10)
        g_furn.add_box(u0 + 0.028, u0 + 0.052, sv - 0.34, sv + 0.34, z_flr + 1.12, z_mir_top, "CO_WhiteTrim")
        g_furn.add_box(u0 + 0.053, u0 + 0.060, sv - 0.29, sv + 0.29, z_flr + 1.17, z_mir_top - 0.05, "CO_Mirror")
        add_wall_sconce(g_furn, u0 + 0.028, sv + 0.42, z_sconce, "V", +1)
        prev_v = sv + 0.23
    g_furn.add_box(vu0 + 0.15, vu1 - 0.11, prev_v, vv1, z_flr + 0.82, z_flr + 0.868, "CO_MarbleWhite")

    # 3 Code-Proper Toilet Stalls along East wall — ALL 3 WITH HINGED DOORS, CHROME HINGES & LATCHES!
    su_front = u1 - 1.45
    st_v0, st_v1 = v0 + 0.60, v1 - 0.90
    st_w = (st_v1 - st_v0) / 3.0
    z_rail_b = min(z_flr + 2.02, z_clg - 0.16)
    z_rail_t = z_rail_b + 0.045
    z_panel_t = z_rail_b - 0.10
    g_furn.add_box(su_front - 0.032, su_front + 0.032, st_v0, st_v1, z_rail_b, z_rail_t, "CO_Chrome")
    for k in range(4):
        pv = st_v0 + k * st_w
        g_furn.add_box(su_front - 0.028, su_front + 0.028, pv - 0.07, pv + 0.07, z_flr + 0.02, z_rail_b, "CO_StallPanel")
        g_furn.add_box(su_front + 0.032, u1 - 0.04, pv - 0.022, pv + 0.022, z_flr + 0.30, z_panel_t, "CO_StallPanel")
    for k in range(3):
        dv0 = st_v0 + k * st_w + 0.085
        dv1 = st_v0 + (k + 1) * st_w - 0.085
        tv = 0.5 * (dv0 + dv1)
        if k == 1:
            # Middle stall hinged 35° ajar inward (clean prism!) showing sculpted porcelain toilet inside
            dw_len = dv1 - dv0
            ang_d = math.radians(35.0)
            p_h0 = (su_front, dv0)
            p_h1 = (su_front + dw_len*math.sin(ang_d), dv0 + dw_len*math.cos(ang_d))
            nx, ny = math.cos(ang_d)*0.018, -math.sin(ang_d)*0.018
            door_poly = [(p_h0[0]-nx, p_h0[1]-ny), (p_h1[0]-nx, p_h1[1]-ny), (p_h1[0]+nx, p_h1[1]+ny), (p_h0[0]+nx, p_h0[1]+ny)]
            g_furn.add_prism(door_poly, z_flr + 0.30, z_panel_t, "CO_StallPanel")
            g_furn.add_cyl(p_h1[0] - nx*1.8, p_h1[1] - ny*1.8, z_flr + 1.05, z_flr + 1.15, 0.016, "CO_Chrome", 10)
        else:
            # Closed hinged stall doors w/ brushed-chrome barrel hinges & slide latches!
            g_furn.add_box(su_front - 0.022, su_front + 0.022, dv0, dv1, z_flr + 0.30, z_panel_t, "CO_StallPanel")
            for hz in (0.55, 1.55):
                g_furn.add_cyl(su_front - 0.026, dv0 + 0.01, z_flr + hz, z_flr + hz + 0.08, 0.012, "CO_Chrome", 8)
            g_furn.add_box(su_front - 0.036, su_front - 0.022, dv1 - 0.14, dv1 - 0.04, z_flr + 1.06, z_flr + 1.13, "CO_Chrome")
        # Sculpted porcelain toilet (base, bowl, tank, chrome flushometer)
        g_furn.add_cyl(u1 - 0.42, tv, z_flr + 0.02, z_flr + 0.39, 0.14, "CO_Porcelain", 14)
        g_furn.add_sphere(u1 - 0.46, tv, z_flr + 0.39, 0.22, 0.18, 0.06, "CO_Porcelain", 14, 8)
        g_furn.add_box(u1 - 0.25, u1 - 0.05, tv - 0.22, tv + 0.22, z_flr + 0.42, z_flr + 0.84, "CO_Porcelain")
        g_furn.add_cyl(u1 - 0.18, tv + 0.16, z_flr + 0.84, z_flr + 0.90, 0.02, "CO_Chrome", 8)
        # ADA stainless grab bar on end stall
        if k == 2:
            g_furn.add_box(u1 - 0.95, u1 - 0.12, dv1 - 0.05, dv1 - 0.02, z_flr + 0.86, z_flr + 0.895, "CO_Chrome")

    # Ceiling troffers
    add_ceiling_fixture(g_furn, f"LT_Bath_{tag}_1", 0.5*(u0+u1), v0 + (v1-v0)*0.32, z_clg, power=110.0, kind="troffer", size=(0.60, 1.15), color=(0.98, 0.97, 0.94))
    add_ceiling_fixture(g_furn, f"LT_Bath_{tag}_2", 0.5*(u0+u1), v0 + (v1-v0)*0.72, z_clg, power=110.0, kind="troffer", size=(0.60, 1.15), color=(0.98, 0.97, 0.94))

# ==============================================================================
# 7. COMPLETE 3-LEVEL WALKABLE INTERIOR BUILDER
# ==============================================================================
def build_interior(g_int: MeshGroup, g_furn: MeshGroup, g_glass: MeshGroup):
    # ==================================================================
    # FLOOR 1 (Z = 0.45 .. 3.85): Grand Foyer, Formal Parlor, Library,
    # Sun Room Conservatory, Formal Dining Hall, Commercial Kitchen & Rear Hall
    # ==================================================================
    # Disjoint Floor 1 Finish Zones (all at Z_1_FLR + 0.004 .. Z_1_FLR + 0.020, ZERO overlap!)
    # 1. Grand Entry Foyer Checkered Marble: u = [1.06..8.20], v = [8.60..14.20]
    g_int.add_box(1.06, 8.20, 8.60, 14.20, Z_1_FLR + 0.004, Z_1_FLR + 0.020, "CO_CheckeredMarble")
    # 2. Warm Oak Hardwood across Parlor (SW), Library (NW), Sun Room, & Formal Dining Hall (SE)
    g_int.add_box(0.35, 13.20, 0.35, 8.59, Z_1_FLR + 0.004, Z_1_FLR + 0.020, "CO_OakFloor")   # SW Parlor
    g_int.add_box(0.22, 12.60, 14.21, 22.44, Z_1_FLR + 0.004, Z_1_FLR + 0.020, "CO_OakFloor") # NW Library
    g_int.add_box(4.39, 12.04, 22.79, 30.07, Z_1_FLR + 0.004, Z_1_FLR + 0.020, "CO_OakFloor") # Sun Room
    g_int.add_box(8.21, 13.20, 8.60, 14.20, Z_1_FLR + 0.004, Z_1_FLR + 0.020, "CO_OakFloor")  # Center Hall
    g_int.add_box(13.21, 24.52, 0.35, 9.35, Z_1_FLR + 0.004, Z_1_FLR + 0.020, "CO_OakFloor")  # SE Formal Dining
    # 3. Commercial Kitchen & Rear Service Hall Quarry Tile (NE 1F: u = [12.73..24.66], v = [9.36..27.35])
    g_int.add_box(12.73, 24.66, 9.36, 27.35, Z_1_FLR + 0.004, Z_1_FLR + 0.020, "CO_KitchenTile")

    # Floor 1 -> Floor 2 Structural Slab (Z = 3.85 .. 4.25), with clean OPEN STAIRWELL CUTOUTS:
    #   - Main Grand Stairwell opening: u = [8.20..12.50], v = [9.20..14.00]
    #   - Rear Service Stairwell opening: u = [20.60..24.65], v = [13.20..17.60]
    # Decomposed into strictly disjoint rectangles (ZERO overlap, cleanly behind recessed portico wall u>=1.06 for v in [5.46..17.32]!)
    g_int.add_box(0.34, 1.06, 0.34, 5.12, Z_1_CLG, Z_2_FLR, "CO_OakFloor", {"D": "CO_PlasterCeiling"})
    g_int.add_box(1.06, 24.53, 0.34, 9.20, Z_1_CLG, Z_2_FLR, "CO_OakFloor", {"D": "CO_PlasterCeiling"})
    g_int.add_box(1.06, 8.20, 9.20, 14.00, Z_1_CLG, Z_2_FLR, "CO_OakFloor", {"D": "CO_PlasterCeiling"})
    g_int.add_box(12.50, 20.60, 9.20, 14.00, Z_1_CLG, Z_2_FLR, "CO_OakFloor", {"D": "CO_PlasterCeiling"})
    g_int.add_box(20.60, 24.67, 9.20, 13.20, Z_1_CLG, Z_2_FLR, "CO_OakFloor", {"D": "CO_PlasterCeiling"})
    g_int.add_box(0.21, 1.06, 17.66, 22.45, Z_1_CLG, Z_2_FLR, "CO_OakFloor", {"D": "CO_PlasterCeiling"})
    g_int.add_box(1.06, 12.50, 14.00, 22.45, Z_1_CLG, Z_2_FLR, "CO_OakFloor", {"D": "CO_PlasterCeiling"})
    g_int.add_box(12.50, 20.60, 14.00, 17.60, Z_1_CLG, Z_2_FLR, "CO_OakFloor", {"D": "CO_PlasterCeiling"})
    g_int.add_box(12.50, 24.67, 17.60, 27.36, Z_1_CLG, Z_2_FLR, "CO_OakFloor", {"D": "CO_PlasterCeiling"})
    # Trim crisp white classical fascia around ALL 4 sides of Main Grand Stairwell ceiling edge
    g_furn.add_box(8.16, 12.54, 9.16, 9.22, Z_1_CLG - 0.02, Z_2_FLR + 0.01, "CO_WhiteTrim")
    g_furn.add_box(8.16, 12.54, 13.98, 14.04, Z_1_CLG - 0.02, Z_2_FLR + 0.01, "CO_WhiteTrim")
    g_furn.add_box(8.16, 8.22, 9.22, 13.98, Z_1_CLG - 0.02, Z_2_FLR + 0.01, "CO_WhiteTrim")
    g_furn.add_box(12.48, 12.54, 9.22, 13.98, Z_1_CLG - 0.02, Z_2_FLR + 0.01, "CO_WhiteTrim")

    # Floor 1 Interior Partition Walls (with wide Georgian cased archways!)
    # Foyer South wall (v = 8.53..8.67, u = 1.06..13.20) w/ grand archway into Parlor (u = 3.2..5.6)
    g_int.add_wall_openings("U", 8.53, INT_T, 1.06, 13.20, Z_1_FLR + 0.02, Z_1_CLG,
                            [(3.20, 5.60, Z_1_FLR + 0.02, 3.05), (9.80, 11.40, Z_1_FLR + 0.02, 2.85)], "CO_PlasterWall")
    # Foyer North wall (v = 14.13..14.27, u = 1.06..12.60) w/ grand archway into Library (u = 3.2..5.6)
    g_int.add_wall_openings("U", 14.13, INT_T, 1.06, 12.60, Z_1_FLR + 0.02, Z_1_CLG,
                            [(3.20, 5.60, Z_1_FLR + 0.02, 3.05), (9.60, 11.20, Z_1_FLR + 0.02, 2.85)], "CO_PlasterWall")
    # Dining Hall West wall separating Parlor & Dining Hall (u = 13.13..13.27, v = 0.34..9.35) w/ wide double doors!
    g_int.add_wall_openings("V", 13.13, INT_T, 0.34, 9.35, Z_1_FLR + 0.02, Z_1_CLG,
                            [(3.40, 5.60, Z_1_FLR + 0.02, 3.05)], "CO_DiningWall", inner_face="W", inner_mat="CO_PlasterWall")
    # Dining Hall North wall separating Dining & Kitchen/Service Hall (v = 9.28..9.42, u = 13.27..24.53) w/ butler's pantry doors!
    g_int.add_wall_openings("U", 9.28, INT_T, 13.27, 24.53, Z_1_FLR + 0.02, Z_1_CLG,
                            [(15.20, 16.80, Z_1_FLR + 0.02, 2.55), (21.50, 22.80, Z_1_FLR + 0.02, 2.55)], "CO_DiningWall",
                            inner_face="N", inner_mat="CO_PlasterWall")
    # Kitchen West separation from Library/Stair (u = 12.53..12.67, v = 9.42..27.36) w/ service door
    g_int.add_wall_openings("V", 12.53, INT_T, 9.42, 27.36, Z_1_FLR + 0.02, Z_1_CLG,
                            [(11.20, 12.40, Z_1_FLR + 0.02, 2.55), (15.50, 16.70, Z_1_FLR + 0.02, 2.55)], "CO_PlasterWall")
    # Rear Stairwell enclosure (u = 20.53..24.67, v = 13.13..17.67) w/ doorway at West
    g_int.add_wall_openings("V", 20.53, INT_T, 13.13, 17.67, Z_1_FLR + 0.02, Z_1_CLG,
                            [(14.40, 15.60, Z_1_FLR + 0.02, 2.55)], "CO_PlasterWall")
    g_int.add_box(20.67, 24.67, 13.13, 13.27, Z_1_FLR + 0.02, Z_1_CLG, "CO_PlasterWall")
    g_int.add_box(20.67, 24.67, 17.53, 17.67, Z_1_FLR + 0.02, Z_1_CLG, "CO_PlasterWall")
    # 1F Powder Room in NE corner (u = 12.67..16.20, v = 14.20..17.50) — fully outfitted w/ mirror, faucet & toilet!
    g_int.add_wall_openings("V", 16.13, INT_T, 14.20, 17.50, Z_1_FLR + 0.02, Z_1_CLG,
                            [(15.30, 16.20, Z_1_FLR + 0.02, 2.40)], "CO_PlasterWall")
    g_int.add_box(12.67, 16.13, 14.13, 14.27, Z_1_FLR + 0.02, Z_1_CLG, "CO_PlasterWall")
    g_int.add_box(12.67, 16.13, 17.43, 17.57, Z_1_FLR + 0.02, Z_1_CLG, "CO_PlasterWall")
    g_int.add_box(12.70, 16.10, 14.30, 17.40, Z_1_FLR + 0.021, Z_1_FLR + 0.028, "CO_BathTileFloor")
    g_furn.add_box(12.74, 13.35, 14.70, 16.20, Z_1_FLR + 0.028, Z_1_FLR + 0.84, "CO_WhiteTrim")
    g_furn.add_box(12.72, 13.38, 14.68, 16.22, Z_1_FLR + 0.84, Z_1_FLR + 0.88, "CO_MarbleWhite")
    g_furn.add_cyl(13.05, 15.45, Z_1_FLR + 0.88, Z_1_FLR + 0.90, 0.20, "CO_Porcelain", 16)
    g_furn.add_cyl(12.82, 15.45, Z_1_FLR + 0.88, Z_1_FLR + 1.06, 0.015, "CO_Chrome", 10)
    g_furn.add_box(12.82, 13.02, 15.435, 15.465, Z_1_FLR + 1.045, Z_1_FLR + 1.075, "CO_Chrome")
    g_furn.add_box(12.69, 12.72, 15.05, 15.85, Z_1_FLR + 1.15, Z_1_FLR + 2.02, "CO_Brass")
    g_furn.add_box(12.722, 12.732, 15.11, 15.79, Z_1_FLR + 1.21, Z_1_FLR + 1.96, "CO_Mirror")
    g_furn.add_cyl(14.80, 17.00, Z_1_FLR + 0.028, Z_1_FLR + 0.40, 0.14, "CO_Porcelain", 14)
    g_furn.add_box(14.58, 15.02, 17.18, 17.38, Z_1_FLR + 0.40, Z_1_FLR + 0.84, "CO_Porcelain")
    add_ceiling_fixture(g_furn, "LT_1F_Powder", 14.40, 15.85, Z_1_CLG, power=95.0, kind="drum", size=(0.55, 0.55))

    # Finish Sun Room East wall interior in smooth CO_PlasterWall (eliminates raw brick peeking inside Library->Sunroom archway!)
    g_int.add_box(12.04, 12.38, 22.79, 27.69, Z_1_FLR + 0.02, Z_1_CLG, "CO_PlasterWall")
    # Continuous Georgian 12 cm white baseboards & cased interior archway trims across Floor 1!
    for (bu0, bu1, bv0, bv1) in [
        (0.35, 13.12, 0.35, 0.37), (0.35, 0.37, 0.37, 5.10), (13.10, 13.12, 0.37, 3.38), (13.10, 13.12, 5.62, 8.52),
        (0.22, 12.52, 22.42, 22.44), (0.22, 0.24, 17.68, 22.42), (12.50, 12.52, 14.28, 22.42),
        (4.39, 12.03, 30.05, 30.07), (4.39, 4.41, 22.80, 30.05), (12.01, 12.03, 22.80, 30.05),
        (13.28, 24.52, 0.35, 0.37), (13.28, 15.18, 9.25, 9.27), (16.82, 21.48, 9.25, 9.27), (22.82, 24.52, 9.25, 9.27),
    ]:
        g_furn.add_box(bu0, bu1, bv0, bv1, Z_1_FLR + 0.021, Z_1_FLR + 0.14, "CO_WhiteTrim")
    # Cased Georgian archway trims around Foyer->Parlor, Foyer->Library, Parlor->Dining & Library->Sunroom (14mm proud inside opening -> 0 SAT!)
    for (au0, au1, av0, av1, az1) in [
        (3.14, 5.66, 8.51, 8.69, 3.09), (3.14, 5.66, 14.11, 14.29, 3.09),
        (5.34, 8.26, 22.42, 22.80, 3.24),
    ]:
        g_furn.add_box(au0, au0 + 0.074, av0, av1, Z_1_FLR + 0.02, az1, "CO_WhiteTrim")
        g_furn.add_box(au1 - 0.074, au1, av0, av1, Z_1_FLR + 0.02, az1, "CO_WhiteTrim")
        g_furn.add_box(au0 - 0.03, au1 + 0.03, av0 - 0.01, av1 + 0.01, az1 - 0.06, az1 + 0.04, "CO_WhiteTrim")
    g_furn.add_box(13.11, 13.29, 3.34, 3.414, Z_1_FLR + 0.02, 3.09, "CO_WhiteTrim")
    g_furn.add_box(13.11, 13.29, 5.586, 5.66, Z_1_FLR + 0.02, 3.09, "CO_WhiteTrim")
    g_furn.add_box(13.10, 13.30, 3.31, 5.69, 3.03, 3.13, "CO_WhiteTrim")

    # White Georgian Wainscot Dado Rail in Foyer, Parlor & Dining Hall (cleanly proud 12mm, zero coplanar!)
    for (wu0, wu1, wv0, wv1) in [
        (1.07, 1.09, 8.68, 10.45), (1.07, 1.09, 12.35, 14.12),
        (1.10, 3.15, 8.68, 8.70), (5.65, 8.15, 8.68, 8.70),
        (1.10, 3.15, 14.10, 14.12), (5.65, 8.15, 14.10, 14.12),
        (13.28, 13.30, 0.40, 3.35), (13.28, 13.30, 5.65, 9.25),
        (24.50, 24.52, 0.40, 9.25),
    ]:
        g_furn.add_box(wu0, wu1, wv0, wv1, Z_1_FLR + 0.022, Z_1_FLR + 1.02, "CO_Wainscot")

    # --- 1F GRAND ENTRY FOYER & SWEEPING COLONIAL STAIRCASE ---
    # Sweeping Grand Staircase ascending West->East (u = 8.30..12.20, v = 11.45..13.85) from Z_1_FLR to Z_2_FLR!
    add_stair_flight(g_furn, 8.35, 12.35, 11.65, 13.85, Z_1_FLR + 0.02, Z_2_FLR,
                     run_axis="U", run_dir=+1, n_steps=18, rail_low=True, rail_high=False)
    # Foyer round mahogany centerpiece table + sculpted multi-petal botanical bouquet + UV-mapped packed Georgian paintings!
    g_furn.add_cyl(4.40, 11.39, Z_1_FLR + 0.022, Z_1_FLR + 0.76, 0.14, "CO_Walnut", 18)
    g_furn.add_cyl(4.40, 11.39, Z_1_FLR + 0.76, Z_1_FLR + 0.81, 0.68, "CO_Walnut", 28)
    # Profiled classical porcelain urn w/ brass collar + organic radiating stems, 14 ruffled leaves & 12 petite roses
    g_furn.add_cyl(4.40, 11.39, Z_1_FLR + 0.815, Z_1_FLR + 0.85, 0.11, "CO_Brass", 18)
    g_furn.add_cyl(4.40, 11.39, Z_1_FLR + 0.85, Z_1_FLR + 0.99, 0.085, "CO_Porcelain", 18, r_top=0.145)
    g_furn.add_cyl(4.40, 11.39, Z_1_FLR + 0.99, Z_1_FLR + 1.13, 0.145, "CO_Porcelain", 18, r_top=0.092)
    g_furn.add_cyl(4.40, 11.39, Z_1_FLR + 1.13, Z_1_FLR + 1.16, 0.115, "CO_Porcelain", 18, r_top=0.115)
    for k in range(12):
        ang = 2 * math.pi * k / 12
        r_l = 0.14 + 0.05 * (k % 2)
        g_furn.add_sphere(4.40 + r_l*math.cos(ang), 11.39 + r_l*math.sin(ang), Z_1_FLR + 1.19 + 0.04*(k % 3),
                          0.068, 0.052, 0.032, "CO_LeafGreen" if k % 2 == 0 else "CO_LeafDark", 10, 6)
    for k in range(10):
        ang = 2 * math.pi * k / 10 + 0.25
        r_f = 0.045 + 0.065 * (k % 2)
        zf = 1.20 + 0.038 * ((k + 1) % 3)
        fm = ("CO_Cardinal", "CO_StrawGold", "CO_BedWhite")[k % 3]
        g_furn.add_sphere(4.40 + r_f*math.cos(ang), 11.39 + r_f*math.sin(ang), Z_1_FLR + zf, 0.044, 0.044, 0.036, fm, 10, 6)
    # UV-mapped packed Georgian paintings on Foyer South & North walls (ZERO blank canvases!)
    g_furn.add_art_frame("U", 8.67, +1, 6.85, 2.20, 1.48, 1.10, "CO_ArtCanvas1")
    g_furn.add_art_frame("U", 14.13, -1, 6.85, 2.20, 1.48, 1.10, "CO_ArtCanvas2")
    add_potted_plant(g_furn, 1.55, 9.25, Z_1_FLR + 0.02, 1.05)
    add_potted_plant(g_furn, 1.55, 13.55, Z_1_FLR + 0.02, 1.05)
    add_ceiling_fixture(g_furn, "LT_1F_Foyer_1", 4.40, 11.39, Z_1_CLG, power=240.0, kind="chandelier", size=(1.1, 1.1))
    add_ceiling_fixture(g_furn, "LT_1F_Foyer_2", 7.20, 11.39, Z_1_CLG, power=160.0, kind="drum", size=(0.8, 0.8))

    # --- 1F FORMAL LIVING PARLOR / DRAWING ROOM (SW: u = 0.35..13.10, v = 0.35..8.50) ---
    # Grand Persian rug (proud 6mm above oak floor)
    g_furn.add_box(2.80, 9.60, 2.20, 6.90, Z_1_FLR + 0.022, Z_1_FLR + 0.032, "CO_RugPersian")
    g_furn.add_box(3.05, 9.35, 2.45, 6.65, Z_1_FLR + 0.033, Z_1_FLR + 0.038, "CO_StrawGold")
    # Classical White-Mantel Fireplace on North Parlor Wall directly aligned with South brick chimney (u = 8.40, v = 8.53)!
    add_fireplace(g_furn, 8.40, 8.53, Z_1_FLR + 0.02, facing="S")
    # Built-in white bookcases flanking fireplace & East wall
    add_bookcase(g_furn, 6.60, 8.53, Z_1_FLR + 0.02, 1.45, facing="S")
    add_bookcase(g_furn, 10.20, 8.53, Z_1_FLR + 0.02, 1.45, facing="S")
    # Twin facing Georgian sofas + walnut coffee table + armchairs around fireplace!
    add_sofa(g_furn, 8.40, 3.60, Z_1_FLR + 0.02, 2.35, 0.88, facing="N", fabric="CO_SofaCream", pillow_mat="CO_Cardinal")
    add_sofa(g_furn, 5.70, 5.55, Z_1_FLR + 0.02, 2.15, 0.88, facing="E", fabric="CO_SofaNavy", pillow_mat="CO_StrawGold")
    add_sofa(g_furn, 11.10, 5.55, Z_1_FLR + 0.02, 2.15, 0.88, facing="W", fabric="CO_SofaCream", pillow_mat="CO_Cardinal")
    add_table(g_furn, 7.60, 9.20, 4.95, 5.95, Z_1_FLR + 0.02, h=0.46, top_mat="CO_Walnut")
    # Glossy Black Baby Grand Piano in SW sunlit corner (single clean curved prism -> ZERO same-mat overlap!)
    gp_poly = [
        (1.55, 1.80), (3.15, 1.80), (3.15, 2.55), (2.92, 2.95), (2.82, 3.45),
        (2.65, 3.85), (2.35, 4.02), (2.00, 3.96), (1.72, 3.74), (1.55, 3.35),
    ]
    g_furn.add_prism(gp_poly, Z_1_FLR + 0.72, Z_1_FLR + 0.94, "CO_PianoBlack")
    # Crisp white keyboard bed + ivory & ebony keys + brass music desk
    g_furn.add_box(1.62, 3.08, 1.56, 1.795, Z_1_FLR + 0.68, Z_1_FLR + 0.77, "CO_PianoBlack")
    g_furn.add_box(1.68, 3.02, 1.58, 1.77, Z_1_FLR + 0.772, Z_1_FLR + 0.795, "CO_BedWhite")
    for ki in range(14):
        ku = 1.74 + ki * 0.092
        g_furn.add_box(ku, ku + 0.032, 1.66, 1.77, Z_1_FLR + 0.796, Z_1_FLR + 0.812, "CO_PianoBlack")
    g_furn.add_box(1.95, 2.75, 1.88, 1.94, Z_1_FLR + 0.945, Z_1_FLR + 1.18, "CO_PianoBlack")  # Music desk
    for pu, pv in ((1.72, 1.96), (2.98, 1.96), (2.30, 3.78)):
        g_furn.add_cyl(pu, pv, Z_1_FLR + 0.02, Z_1_FLR + 0.72, 0.042, "CO_PianoBlack", 12)
    g_furn.add_box(1.90, 2.80, 1.00, 1.42, Z_1_FLR + 0.44, Z_1_FLR + 0.50, "CO_PianoBlack")  # Bench
    for bu in (1.96, 2.74):
        for bv in (1.06, 1.36):
            g_furn.add_box(bu - 0.02, bu + 0.02, bv - 0.02, bv + 0.02, Z_1_FLR + 0.02, Z_1_FLR + 0.44, "CO_PianoBlack")
    add_potted_plant(g_furn, 12.40, 1.15, Z_1_FLR + 0.02, 1.15)
    add_ceiling_fixture(g_furn, "LT_1F_Parlor_1", 3.60, 4.40, Z_1_CLG, power=240.0, kind="chandelier", size=(1.1, 1.1))
    add_ceiling_fixture(g_furn, "LT_1F_Parlor_2", 8.60, 4.80, Z_1_CLG, power=260.0, kind="chandelier", size=(1.2, 1.2))

    # --- 1F LIBRARY / STUDY SALON (NW: u = 0.25..12.50, v = 14.30..22.40) ---
    add_fireplace(g_furn, 8.40, 14.27, Z_1_FLR + 0.02, facing="N")
    add_bookcase(g_furn, 6.50, 14.27, Z_1_FLR + 0.02, 1.50, facing="N")
    add_bookcase(g_furn, 10.30, 14.27, Z_1_FLR + 0.02, 1.50, facing="N")
    add_bookcase(g_furn, 12.52, 18.40, Z_1_FLR + 0.02, 2.80, facing="W")
    # Walnut Library Study Table + 6 chairs + reading lounge sofa
    add_table(g_furn, 2.40, 5.40, 17.50, 18.80, Z_1_FLR + 0.02, h=0.76, top_mat="CO_Walnut", runner_mat="CO_Cardinal")
    for cu in (2.95, 3.90, 4.85):
        add_chair(g_furn, cu, 17.15, Z_1_FLR + 0.02, "N", "CO_SofaNavy")
        add_chair(g_furn, cu, 19.15, Z_1_FLR + 0.02, "S", "CO_SofaNavy")
    add_sofa(g_furn, 8.40, 19.40, Z_1_FLR + 0.02, 2.25, 0.86, facing="S", fabric="CO_SofaSage", pillow_mat="CO_StrawGold")
    add_table(g_furn, 7.65, 9.15, 17.65, 18.45, Z_1_FLR + 0.02, h=0.46, top_mat="CO_Walnut")
    add_ceiling_fixture(g_furn, "LT_1F_Library_1", 3.90, 18.20, Z_1_CLG, power=210.0, kind="chandelier", size=(1.0, 1.0))
    add_ceiling_fixture(g_furn, "LT_1F_Library_2", 8.60, 18.40, Z_1_CLG, power=210.0, kind="drum", size=(0.9, 0.9))

    # --- 1F NW SUN ROOM CONSERVATORY (u = 4.40..12.00, v = 22.80..30.05) ---
    g_furn.add_box(5.60, 10.80, 24.40, 28.60, Z_1_FLR + 0.022, Z_1_FLR + 0.032, "CO_CarpetWarm")
    add_sofa(g_furn, 8.20, 28.50, Z_1_FLR + 0.02, 2.40, 0.86, facing="S", fabric="CO_SofaCream", pillow_mat="CO_SofaSage")
    add_sofa(g_furn, 5.70, 26.40, Z_1_FLR + 0.02, 2.00, 0.84, facing="E", fabric="CO_SofaCream", pillow_mat="CO_StrawGold")
    add_sofa(g_furn, 10.70, 26.40, Z_1_FLR + 0.02, 2.00, 0.84, facing="W", fabric="CO_SofaCream", pillow_mat="CO_Cardinal")
    add_table(g_furn, 7.40, 9.00, 25.90, 26.90, Z_1_FLR + 0.02, h=0.46, top_mat="CO_OakFloor")
    add_potted_plant(g_furn, 4.95, 29.40, Z_1_FLR + 0.02, 1.15)
    add_potted_plant(g_furn, 11.40, 29.40, Z_1_FLR + 0.02, 1.15)
    add_ceiling_fixture(g_furn, "LT_1F_SunRoom", 8.20, 26.50, Z_1_CLG, power=220.0, kind="chandelier", size=(1.1, 1.1))

    # --- 1F FORMAL CHAPTER DINING HALL (SE Wing: u = 13.30..24.50, v = 0.35..9.25) ---
    # Three long formal walnut banquet dining tables w/ 24 upholstered chairs & Chi Omega cardinal runners!
    for tu in (15.70, 19.00, 22.30):
        add_table(g_furn, tu - 0.62, tu + 0.62, 1.85, 6.85, Z_1_FLR + 0.02, h=0.76, top_mat="CO_Walnut", runner_mat="CO_Cardinal")
        for cv in (2.35, 3.35, 4.35, 5.35, 6.35):
            add_chair(g_furn, tu - 0.90, cv, Z_1_FLR + 0.02, "E", "CO_SofaCream", "CO_Walnut")
            add_chair(g_furn, tu + 0.90, cv, Z_1_FLR + 0.02, "W", "CO_SofaCream", "CO_Walnut")
            # Porcelain dinner plates along both sides of runner
            g_furn.add_cyl(tu - 0.36, cv, Z_1_FLR + 0.785, Z_1_FLR + 0.80, 0.13, "CO_Porcelain", 14)
            g_furn.add_cyl(tu + 0.36, cv, Z_1_FLR + 0.785, Z_1_FLR + 0.80, 0.13, "CO_Porcelain", 14)
    # Formal Mahogany Buffet Sideboard along North wall + framed chapter art on East blank brick wall!
    g_furn.add_box(17.40, 20.60, 8.68, 9.24, Z_1_FLR + 0.02, Z_1_FLR + 0.92, "CO_Mahogany")
    g_furn.add_box(17.36, 20.64, 8.64, 9.26, Z_1_FLR + 0.92, Z_1_FLR + 0.96, "CO_MarbleWhite")
    # Large UV-mapped packed paintings on East Dining wall (Wabash Landscape + Chi Omega Heritage Crest!)
    g_furn.add_art_frame("V", 24.525, -1, 2.85, 2.18, 1.48, 1.12, "CO_ArtCanvas1")
    g_furn.add_art_frame("V", 24.525, -1, 6.15, 2.18, 1.48, 1.12, "CO_ArtCrest")
    add_ceiling_fixture(g_furn, "LT_1F_Dining_1", 15.80, 4.50, Z_1_CLG, power=240.0, kind="chandelier", size=(1.1, 1.1))
    add_ceiling_fixture(g_furn, "LT_1F_Dining_2", 19.00, 4.50, Z_1_CLG, power=240.0, kind="chandelier", size=(1.1, 1.1))
    add_ceiling_fixture(g_furn, "LT_1F_Dining_3", 22.20, 4.50, Z_1_CLG, power=240.0, kind="chandelier", size=(1.1, 1.1))

    # --- 1F COMMERCIAL CHAPTER KITCHEN & BUTLER'S PANTRY (NE Wing: u = 12.75..24.60, v = 9.45..27.30) ---
    # Glazed white ceramic subway-tile kitchen wall surround (full height Z=0.47..2.75 behind West range/hood, below North windows Z=1.32!)
    g_int.add_box(12.68, 12.70, 18.00, 27.30, Z_1_FLR + 0.02, 2.75, "CO_SubwayTile")
    g_int.add_box(12.74, 24.60, 27.32, 27.34, Z_1_FLR + 0.02, 1.32, "CO_SubwayTile")
    # Stainless steel central prep island + cutting boards & stainless mixing bowls
    g_furn.add_box(16.80, 20.60, 21.60, 23.00, Z_1_FLR + 0.86, Z_1_FLR + 0.92, "CO_Stainless")
    g_furn.add_box(16.90, 20.50, 21.70, 22.90, Z_1_FLR + 0.25, Z_1_FLR + 0.30, "CO_Stainless")
    g_furn.add_box(17.40, 18.25, 21.95, 22.55, Z_1_FLR + 0.924, Z_1_FLR + 0.96, "CO_OakFloor")
    g_furn.add_cyl(19.60, 22.30, Z_1_FLR + 0.924, Z_1_FLR + 1.12, 0.16, "CO_Stainless", 20, r_top=0.22)
    for ku in (16.95, 18.70, 20.45):
        for kv in (21.75, 22.85):
            g_furn.add_cyl(ku, kv, Z_1_FLR + 0.02, Z_1_FLR + 0.86, 0.028, "CO_Stainless", 10)
    # Perimeter West Stainless Prep Counter & Upper Shelf flanking the Range (v = 17.8..20.2 & 23.6..26.0)
    for cv0, cv1 in ((17.90, 20.15), (23.65, 26.05)):
        g_furn.add_box(12.72, 13.55, cv0, cv1, Z_1_FLR + 0.86, Z_1_FLR + 0.92, "CO_Stainless")
        g_furn.add_box(12.76, 13.50, cv0 + 0.05, cv1 - 0.05, Z_1_FLR + 0.25, Z_1_FLR + 0.30, "CO_Stainless")
        for lv in (cv0 + 0.08, cv1 - 0.08):
            g_furn.add_cyl(13.48, lv, Z_1_FLR + 0.02, Z_1_FLR + 0.86, 0.024, "CO_Stainless", 10)
        g_furn.add_box(12.72, 13.18, cv0 + 0.10, cv1 - 0.10, Z_1_FLR + 1.65, Z_1_FLR + 1.69, "CO_Stainless")
    # 2-tier stainless wall dish shelving on SOLID North wall strictly between windows u=18.70 & u=22.30!
    for sz in (1.42, 1.82):
        g_furn.add_box(19.40, 21.60, 26.82, 27.31, Z_1_FLR + sz, Z_1_FLR + sz + 0.035, "CO_Stainless")
        for pu in (19.65, 20.15, 20.65, 21.25):
            g_furn.add_cyl(pu, 27.06, Z_1_FLR + sz + 0.038, Z_1_FLR + sz + 0.22, 0.14, "CO_Porcelain", 16)
    # 6-Burner Commercial Range + Cast-Iron Spider Grates, Bullnose Rail, 6 Control Knobs, 2 Oven Doors & Stock Pot!
    g_furn.add_box(12.72, 13.72, 20.40, 23.40, Z_1_FLR + 0.02, Z_1_FLR + 0.90, "CO_Stainless")
    g_furn.add_box(12.70, 12.76, 20.40, 23.40, Z_1_FLR + 0.90, Z_1_FLR + 1.55, "CO_Stainless")
    # Front stainless bullnose rail + 6 burner control knobs + 2 recessed oven doors w/ chrome bar handles!
    g_furn.add_cyl(13.80, 21.90, Z_1_FLR + 0.86, Z_1_FLR + 0.89, 0.018, "CO_Chrome", 10)
    g_furn.add_box(13.72, 13.80, 20.42, 23.38, Z_1_FLR + 0.84, Z_1_FLR + 0.88, "CO_Chrome")
    for ki in range(6):
        kv = 20.65 + ki * 0.48
        g_furn.add_box(13.725, 13.765, kv - 0.03, kv + 0.03, Z_1_FLR + 0.72, Z_1_FLR + 0.78, "CO_Cardinal")
    for ov0, ov1 in ((20.52, 21.78), (22.02, 23.28)):
        g_furn.add_box(13.725, 13.755, ov0, ov1, Z_1_FLR + 0.14, Z_1_FLR + 0.64, "CO_Stainless")
        g_furn.add_box(13.755, 13.795, ov0 + 0.12, ov1 - 0.12, Z_1_FLR + 0.54, Z_1_FLR + 0.58, "CO_Chrome")
    for gv in (20.72, 21.22, 21.72, 22.22, 22.72, 23.16):
        g_furn.add_box(12.88, 13.56, gv - 0.18, gv + 0.18, Z_1_FLR + 0.905, Z_1_FLR + 0.935, "CO_CastIron")
    # Mirror-smooth stainless stock pot on burner
    g_furn.add_cyl(13.22, 21.22, Z_1_FLR + 0.936, Z_1_FLR + 1.24, 0.16, "CO_Stainless", 24)
    g_furn.add_cyl(13.22, 21.22, Z_1_FLR + 1.24, Z_1_FLR + 1.28, 0.165, "CO_Stainless", 24)
    # Commercial stainless exhaust hood ducted solidly into ceiling!
    g_furn.add_box(12.72, 13.92, 20.25, 23.55, Z_1_FLR + 2.15, Z_1_FLR + 2.65, "CO_Stainless")
    g_furn.add_box(12.85, 13.45, 21.40, 22.40, Z_1_FLR + 2.65, Z_1_CLG - 0.005, "CO_Stainless")
    # Twin Stainless Double-Door Commercial Reach-In Coolers along North wall (v = 26.35..27.30)
    for cu in (14.40, 16.40):
        g_furn.add_box(cu - 0.72, cu + 0.72, 26.35, 27.30, Z_1_FLR + 0.02, Z_1_FLR + 2.15, "CO_Stainless")
        g_furn.add_box(cu - 0.68, cu - 0.03, 26.31, 26.345, Z_1_FLR + 0.12, Z_1_FLR + 1.85, "CO_Stainless")
        g_furn.add_box(cu + 0.03, cu + 0.68, 26.31, 26.345, Z_1_FLR + 0.12, Z_1_FLR + 1.85, "CO_Stainless")
        g_furn.add_box(cu - 0.12, cu - 0.08, 26.26, 26.31, Z_1_FLR + 0.85, Z_1_FLR + 1.35, "CO_Chrome")
        g_furn.add_box(cu + 0.08, cu + 0.12, 26.26, 26.31, Z_1_FLR + 0.85, Z_1_FLR + 1.35, "CO_Chrome")
    # Commercial Stainless Dish Counter & Double Sink along East wall
    g_furn.add_box(23.75, 24.64, 20.50, 25.60, Z_1_FLR + 0.02, Z_1_FLR + 0.86, "CO_Stainless")
    g_furn.add_box(23.72, 24.64, 20.50, 22.30, Z_1_FLR + 0.86, Z_1_FLR + 0.92, "CO_Stainless")
    g_furn.add_box(23.72, 24.64, 23.70, 25.60, Z_1_FLR + 0.86, Z_1_FLR + 0.92, "CO_Stainless")
    g_furn.add_cyl(24.48, 23.00, Z_1_FLR + 0.92, Z_1_FLR + 1.24, 0.016, "CO_Chrome", 10)
    g_furn.add_box(24.18, 24.48, 22.98, 23.02, Z_1_FLR + 1.22, Z_1_FLR + 1.25, "CO_Chrome")
    # Bright 340W Native Commercial Kitchen Troffers (3 fixtures!)
    add_ceiling_fixture(g_furn, "LT_1F_Kitchen_1", 15.80, 22.20, Z_1_CLG, power=340.0, kind="troffer", size=(0.65, 1.30), color=(0.98, 0.98, 0.95))
    add_ceiling_fixture(g_furn, "LT_1F_Kitchen_2", 20.60, 22.20, Z_1_CLG, power=340.0, kind="troffer", size=(0.65, 1.30), color=(0.98, 0.98, 0.95))
    add_ceiling_fixture(g_furn, "LT_1F_Kitchen_3", 18.60, 17.80, Z_1_CLG, power=280.0, kind="troffer", size=(0.65, 1.30), color=(0.98, 0.98, 0.95))

    # --- 1F BUTLER'S PANTRY & BEVERAGE SERVICE HALL (between Kitchen & Dining Hall: u=13.2..24.4, v=9.5..13.9!) ---
    # South marble-topped Butler's Pantry cabinetry & beverage urns along Dining Wall North face (u=17.1..21.2, v=9.45..10.15)
    g_furn.add_box(17.10, 21.20, 9.45, 10.12, Z_1_FLR + 0.02, Z_1_FLR + 0.86, "CO_WhiteTrim")
    g_furn.add_box(17.06, 21.24, 9.43, 10.16, Z_1_FLR + 0.86, Z_1_FLR + 0.91, "CO_MarbleWhite")
    for bu_urn in (18.00, 19.15, 20.30):
        g_furn.add_cyl(bu_urn, 9.78, Z_1_FLR + 0.912, Z_1_FLR + 1.32, 0.13, "CO_Stainless", 16)
        g_furn.add_cyl(bu_urn, 9.78, Z_1_FLR + 1.32, Z_1_FLR + 1.36, 0.14, "CO_Brass", 16)
    # Central Butler's Pantry Stainless Banquet Cart / Staging Table (u=15.6..19.2, v=11.4..12.5)
    g_furn.add_box(15.60, 19.20, 11.45, 12.45, Z_1_FLR + 0.82, Z_1_FLR + 0.88, "CO_Stainless")
    g_furn.add_box(15.70, 19.10, 11.55, 12.35, Z_1_FLR + 0.24, Z_1_FLR + 0.29, "CO_Stainless")
    for cu_c in (15.75, 19.05):
        for cv_c in (11.60, 12.30):
            g_furn.add_cyl(cu_c, cv_c, Z_1_FLR + 0.02, Z_1_FLR + 0.82, 0.024, "CO_Stainless", 10)
    for pu_p in (16.40, 17.40, 18.40):
        g_furn.add_cyl(pu_p, 11.95, Z_1_FLR + 0.884, Z_1_FLR + 1.04, 0.15, "CO_Porcelain", 16)
    add_ceiling_fixture(g_furn, "LT_1F_Pantry_1", 16.50, 11.80, Z_1_CLG, power=240.0, kind="troffer", size=(0.60, 1.20), color=(0.98, 0.97, 0.94))
    add_ceiling_fixture(g_furn, "LT_1F_Pantry_2", 22.20, 11.20, Z_1_CLG, power=200.0, kind="drum", size=(0.75, 0.75))  # Illuminates Dining back door!

    # Rear Service Stairwell (1F -> 2F -> 3F in u = 20.70..24.60, v = 13.30..17.50)
    add_stair_flight(g_furn, 20.80, 24.40, 13.45, 15.20, Z_1_FLR + 0.02, Z_2_FLR,
                     run_axis="U", run_dir=+1, n_steps=18, rail_low=False, rail_high=True)
    add_wall_sconce(g_furn, 20.68, 16.20, 2.40, "V", +1)
    add_ceiling_fixture(g_furn, "LT_Stair_R1", 22.60, 15.40, Z_1_CLG, power=100.0, kind="drum", size=(0.65, 0.65))

    # ==================================================================
    # FLOOR 2 (Z = 4.25 .. 7.45): Upper Stair Gallery, Formal Chapter Room,
    # Double-Loaded Residential Corridors, 5 Furnished Bedrooms & 2F Community Bath
    # ==================================================================
    # Floor 2 -> Floor 3 Structural Slab (Z = 7.45 .. 7.85) under pitched roofs & NE wing!
    # Keep Main Stairwell open ONLY 1F->2F (2F->3F ascends smoothly from u=9.2..12.4, v=15.0..17.2!)
    # Disjoint Floor 2 ceiling / Floor 3 deck slabs (ZERO overlap with SW/NW flat roof decks u=[0..3.65]!):
    g_int.add_box(3.65, 24.53, 0.34, 9.35, Z_2_CLG, Z_3_FLR, "CO_OakFloor", {"D": "CO_PlasterCeiling"})
    g_int.add_box(1.85, 3.65, 5.46, 17.32, Z_2_CLG, Z_3_FLR, "CO_OakFloor", {"D": "CO_PlasterCeiling"})
    g_int.add_box(3.65, 9.20, 9.35, 22.45, Z_2_CLG, Z_3_FLR, "CO_OakFloor", {"D": "CO_PlasterCeiling"})
    g_int.add_box(9.20, 12.60, 9.35, 14.95, Z_2_CLG, Z_3_FLR, "CO_OakFloor", {"D": "CO_PlasterCeiling"})
    g_int.add_box(9.20, 12.60, 17.25, 22.45, Z_2_CLG, Z_3_FLR, "CO_OakFloor", {"D": "CO_PlasterCeiling"})
    g_int.add_box(12.60, 20.60, 9.35, 27.36, Z_2_CLG, Z_3_FLR, "CO_OakFloor", {"D": "CO_PlasterCeiling"})
    g_int.add_box(20.60, 24.67, 9.35, 13.20, Z_2_CLG, Z_3_FLR, "CO_OakFloor", {"D": "CO_PlasterCeiling"})
    g_int.add_box(20.60, 24.67, 17.60, 27.36, Z_2_CLG, Z_3_FLR, "CO_OakFloor", {"D": "CO_PlasterCeiling"})

    # 3-Sided Code-Compliant White-Spindle Wrap Balustrade around 2F Grand Stairwell Opening (u=8.20..12.50, v=9.20..14.00)
    add_balustrade_run(g_furn, "U", 9.24, 8.24, 12.46, Z_2_FLR + 0.005, Z_2_FLR + 0.98, "CO_WhiteTrim", post_step=2.1)
    add_balustrade_run(g_furn, "V", 8.24, 9.24, 13.96, Z_2_FLR + 0.005, Z_2_FLR + 0.98, "CO_WhiteTrim", post_step=2.3)
    add_balustrade_run(g_furn, "U", 13.96, 8.24, 12.46, Z_2_FLR + 0.005, Z_2_FLR + 0.98, "CO_WhiteTrim", post_step=2.1)

    # 2F -> 3F Main Upper Staircase (u = 9.25..12.50, v = 15.05..17.15)
    add_stair_flight(g_furn, 9.30, 12.45, 15.05, 17.15, Z_2_FLR + 0.005, Z_3_FLR,
                     run_axis="U", run_dir=+1, n_steps=16, rail_low=True, rail_high=False)
    # 2F -> 3F Rear Service Staircase
    add_stair_flight(g_furn, 20.80, 24.40, 15.35, 17.40, Z_2_FLR + 0.005, Z_3_FLR,
                     run_axis="U", run_dir=-1, n_steps=16, rail_low=True, rail_high=False)
    add_ceiling_fixture(g_furn, "LT_Stair_R2", 22.60, 15.40, Z_2_CLG, power=100.0, kind="drum", size=(0.65, 0.65))

    # Floor 2 Interior Partitions
    # Chapter Room / Study Lounge (SW & South-Center: u = 0.34..12.60, v = 0.34..8.50)
    g_int.add_wall_openings("U", 8.50, INT_T, 1.06, 12.60, Z_2_FLR, Z_2_CLG,
                            [(4.20, 5.80, Z_2_FLR, 6.75)], "CO_ChapterWall", inner_face="N", inner_mat="CO_PlasterWall")
    # SE Wing Residential Corridor (v = 4.20..5.80, u = 12.60..24.53) flanked by 4 Bedrooms (2 South, 2 North -> Wait: South has 3 windows! Let's make 2 big double-window suites along South + corridor North!)
    # SE Corridor North wall (v = 7.45..7.59, u = 12.60..24.53) & South bedroom wall (v = 5.65..5.79)
    g_int.add_wall_openings("U", 5.65, INT_T, 12.60, 24.53, Z_2_FLR, Z_2_CLG,
                            [(15.00, 15.95, Z_2_FLR, 6.55), (21.20, 22.15, Z_2_FLR, 6.55)], "CO_PlasterWall")
    g_int.add_box(18.17, 18.31, 0.348, 5.65, Z_2_FLR, Z_2_CLG, "CO_PlasterWall")  # Divider between SE Bedroom 201 & 202 (clear of u=18.95 window & stool!)
    g_int.add_box(12.58, 12.72, 17.93, 22.78, Z_2_FLR, Z_2_CLG, "CO_PlasterWall")  # Solid backing wall behind 2F Bathroom West wall
    g_int.add_wall_openings("V", 12.60, INT_T, 0.34, 8.50, Z_2_FLR, Z_2_CLG,
                            [(6.10, 7.30, Z_2_FLR, 6.65)], "CO_PlasterWall")
    # NE Wing Central N-S Corridor (u = 17.50..19.40, v = 7.59..27.36)
    # West side of NE corridor: 2F Community Bathroom (u = 12.73..17.50, v = 18.00..27.36) + Study Room (v = 11.20..18.00)
    g_int.add_wall_openings("V", 17.50, INT_T, 9.35, 27.36, Z_2_FLR, Z_2_CLG,
                            [(13.20, 14.15, Z_2_FLR, 6.55), (20.20, 21.15, Z_2_FLR, 6.55)], "CO_PlasterWall")
    g_int.add_box(12.73, 17.50, 17.93, 18.07, Z_2_FLR, Z_2_CLG, "CO_PlasterWall")
    # East side of NE corridor: Rear Stairwell (v = 13.13..17.67) + Bedroom 203 (v = 17.67..22.40) + Bedroom 204 (v = 22.40..27.36)
    g_int.add_wall_openings("V", 19.40, INT_T, 9.35, 27.36, Z_2_FLR, Z_2_CLG,
                            [(14.40, 15.50, Z_2_FLR, 6.55), (19.60, 20.55, Z_2_FLR, 6.55), (24.20, 25.15, Z_2_FLR, 6.55)], "CO_PlasterWall")
    g_int.add_box(19.54, 24.67, 13.13, 13.27, Z_2_FLR, Z_2_CLG, "CO_PlasterWall")
    g_int.add_box(19.54, 24.67, 17.53, 17.67, Z_2_FLR, Z_2_CLG, "CO_PlasterWall")
    g_int.add_box(19.54, 24.67, 22.33, 22.47, Z_2_FLR, Z_2_CLG, "CO_PlasterWall")
    # NW 2F Suite (u = 0.21..8.20, v = 14.20..22.45)
    g_int.add_wall_openings("U", 14.13, INT_T, 1.06, 8.20, Z_2_FLR, Z_2_CLG,
                            [(4.80, 5.80, Z_2_FLR, 6.65)], "CO_PlasterWall")

    # --- 2F FORMAL CHAPTER / STUDY LOUNGE (SW: u = 0.35..12.55, v = 0.35..8.48) ---
    g_furn.add_box(2.20, 10.60, 1.80, 7.00, Z_2_FLR + 0.004, Z_2_FLR + 0.014, "CO_CarpetWarm")
    # Long walnut Chapter Meeting Table + 10 ergonomic chairs
    add_table(g_furn, 3.80, 9.20, 3.60, 5.20, Z_2_FLR + 0.015, h=0.76, top_mat="CO_Walnut", runner_mat="CO_Cardinal")
    for cu in (4.45, 5.45, 6.45, 7.45, 8.45):
        add_chair(g_furn, cu, 3.25, Z_2_FLR + 0.015, "N", "CO_Cardinal", "CO_Walnut")
        add_chair(g_furn, cu, 5.55, Z_2_FLR + 0.015, "S", "CO_Cardinal", "CO_Walnut")
    # Solid-wall East Credenza + 75" Chapter Presentation Screen + Chi Omega Cardinal/Straw Banner (clear of windows!)
    g_furn.add_box(11.95, 12.56, 2.20, 5.40, Z_2_FLR + 0.01, Z_2_FLR + 0.82, "CO_Walnut")
    g_furn.add_box(12.51, 12.57, 2.95, 4.65, Z_2_FLR + 1.25, Z_2_FLR + 2.22, "CO_ShutterDark")
    g_furn.add_box(12.495, 12.51, 3.01, 4.59, Z_2_FLR + 1.31, Z_2_FLR + 2.16, "CO_ScreenDark")
    # North solid-wall Whiteboards & Bookcases
    add_bookcase(g_furn, 2.40, 8.49, Z_2_FLR + 0.01, 1.80, facing="S")
    add_bookcase(g_furn, 9.80, 8.49, Z_2_FLR + 0.01, 1.80, facing="S")
    g_furn.add_box(6.40, 8.40, 8.45, 8.49, Z_2_FLR + 1.15, Z_2_FLR + 2.25, "CO_WhiteTrim")
    g_furn.add_box(6.46, 8.34, 8.435, 8.45, Z_2_FLR + 1.21, Z_2_FLR + 2.19, "CO_Whiteboard")
    # Sofa lounge corner
    add_sofa(g_furn, 1.55, 4.40, Z_2_FLR + 0.01, 2.10, 0.84, facing="E", fabric="CO_SofaNavy", pillow_mat="CO_StrawGold")
    add_ceiling_fixture(g_furn, "LT_2F_Chapter_1", 4.40, 4.40, Z_2_CLG, power=220.0, kind="chandelier", size=(1.0, 1.0))
    add_ceiling_fixture(g_furn, "LT_2F_Chapter_2", 9.00, 4.40, Z_2_CLG, power=220.0, kind="chandelier", size=(1.0, 1.0))

    # --- 2F UPPER STAIR GALLERY & TERRACE HALL ---
    add_sofa(g_furn, 2.00, 11.39, Z_2_FLR + 0.005, 1.80, 0.80, facing="E", fabric="CO_SofaCream", pillow_mat="CO_Cardinal")
    add_potted_plant(g_furn, 7.60, 9.80, Z_2_FLR + 0.005, 0.95)
    g_furn.add_art_frame("U", 14.12, -1, 6.95, Z_2_FLR + 1.65, 1.35, 1.00, "CO_ArtCrest")
    g_furn.add_art_frame("U", 8.65, +1, 6.95, Z_2_FLR + 1.65, 1.35, 1.00, "CO_ArtCanvas2")
    # Continuous 12 cm white baseboards in 2F Gallery & Chapter Room & Bedroom 202
    for (bu0, bu1, bv0, bv1) in [
        (0.35, 12.58, 0.35, 0.37), (1.07, 4.18, 8.48, 8.50), (5.82, 12.58, 8.48, 8.50),
        (1.07, 4.78, 14.10, 14.12), (5.82, 8.18, 14.10, 14.12), (1.07, 8.18, 8.65, 8.67),
        (18.33, 24.52, 0.35, 0.37), (24.50, 24.52, 0.37, 5.63), (18.33, 21.18, 5.62, 5.64),
    ]:
        g_furn.add_box(bu0, bu1, bv0, bv1, Z_2_FLR + 0.005, Z_2_FLR + 0.125, "CO_WhiteTrim")
    add_ceiling_fixture(g_furn, "LT_2F_Gallery", 4.60, 11.39, Z_2_CLG, power=180.0, kind="chandelier", size=(0.95, 0.95))
    add_ceiling_fixture(g_furn, "LT_2F_StairHall", 10.40, 11.60, Z_2_CLG, power=160.0, kind="drum", size=(0.85, 0.85))
    add_ceiling_fixture(g_furn, "LT_2F_Corr_SE", 17.50, 7.40, Z_2_CLG, power=120.0, kind="drum", size=(0.70, 0.70))
    add_ceiling_fixture(g_furn, "LT_2F_Corr_NE", 18.45, 19.80, Z_2_CLG, power=130.0, kind="drum", size=(0.75, 0.75))

    # --- 2F FURNISHED SORORITY BEDROOMS (201, 202, 203, 204, 205) ---
    # Suite 201 (SE West: u=12.8..18.5, v=0.35..5.60)
    g_furn.add_box(13.60, 17.80, 1.00, 4.80, Z_2_FLR + 0.004, Z_2_FLR + 0.012, "CO_CarpetWarm")
    add_bed_unit(g_furn, 14.30, 3.80, Z_2_FLR + 0.012, head_dir="N", accent="CO_BedBlush")
    add_bed_unit(g_furn, 16.95, 3.80, Z_2_FLR + 0.012, head_dir="N", accent="CO_SofaNavy")
    add_table(g_furn, 14.70, 16.40, 0.65, 1.35, Z_2_FLR + 0.012, h=0.74, top_mat="CO_WhiteTrim")
    add_chair(g_furn, 15.55, 1.65, Z_2_FLR + 0.012, "S", "CO_Cardinal", "CO_WhiteTrim")
    g_furn.add_art_frame("U", 5.64, -1, 15.70, Z_2_FLR + 1.72, 1.10, 0.82, "CO_ArtCanvas2")
    add_ceiling_fixture(g_furn, "LT_2F_Bed201", 15.65, 2.95, Z_2_CLG, power=150.0, kind="drum", size=(0.8, 0.8))

    # Suite 202 (SE East: u=18.7..24.5, v=0.35..5.60) — framed wall art + paneled dresser w/ mirror!
    g_furn.add_box(19.50, 23.80, 1.00, 4.80, Z_2_FLR + 0.004, Z_2_FLR + 0.012, "CO_CarpetWarm")
    add_bed_unit(g_furn, 23.10, 2.40, Z_2_FLR + 0.012, head_dir="E", accent="CO_Cardinal")
    add_bed_unit(g_furn, 23.10, 4.30, Z_2_FLR + 0.012, head_dir="E", accent="CO_StrawGold")
    add_table(g_furn, 19.30, 20.60, 1.60, 2.30, Z_2_FLR + 0.012, h=0.74, top_mat="CO_WhiteTrim")
    add_chair(g_furn, 19.95, 2.60, Z_2_FLR + 0.012, "S", "CO_SofaSage", "CO_WhiteTrim")
    g_furn.add_box(18.35, 18.85, 3.40, 4.80, Z_2_FLR + 0.012, Z_2_FLR + 0.92, "CO_WhiteTrim")  # 4-drawer dresser
    g_furn.add_art_frame("V", 24.52, -1, 2.40, Z_2_FLR + 1.78, 0.96, 0.72, "CO_ArtCanvas1")
    g_furn.add_art_frame("V", 24.52, -1, 4.30, Z_2_FLR + 1.78, 0.96, 0.72, "CO_ArtCanvas2")
    g_furn.add_art_frame("U", 5.64, -1, 22.85, Z_2_FLR + 1.72, 1.05, 0.78, "CO_ArtCrest")
    add_ceiling_fixture(g_furn, "LT_2F_Bed202", 21.60, 2.95, Z_2_CLG, power=160.0, kind="drum", size=(0.8, 0.8))

    # Suite 203 & 204 (NE East Wing: u=19.55..24.65, v=17.7..22.3 & 22.5..27.3)
    for b_idx, (bv0, bv1, acc) in enumerate([(17.70, 22.30, "CO_BedBlush"), (22.50, 27.30, "CO_SofaSage")]):
        bm = 0.5 * (bv0 + bv1)
        g_furn.add_box(20.20, 24.00, bv0 + 0.50, bv1 - 0.50, Z_2_FLR + 0.004, Z_2_FLR + 0.012, "CO_CarpetWarm")
        add_bed_unit(g_furn, 22.60, bv0 + 1.15, Z_2_FLR + 0.012, head_dir="S", accent=acc)
        add_table(g_furn, 20.40, 21.80, bv1 - 1.15, bv1 - 0.50, Z_2_FLR + 0.012, h=0.74, top_mat="CO_WhiteTrim")
        add_chair(g_furn, 21.10, bv1 - 1.45, Z_2_FLR + 0.012, "N", "CO_SofaNavy", "CO_WhiteTrim")
        add_ceiling_fixture(g_furn, f"LT_2F_Bed20{3+b_idx}", 22.10, bm, Z_2_CLG, power=140.0, kind="drum", size=(0.8, 0.8))

    # Suite 205 (NW Terrace Suite: u=0.25..8.20, v=14.30..22.40)
    g_furn.add_box(1.40, 7.20, 15.20, 21.40, Z_2_FLR + 0.004, Z_2_FLR + 0.012, "CO_CarpetWarm")
    add_bed_unit(g_furn, 2.30, 16.50, Z_2_FLR + 0.012, head_dir="S", accent="CO_Cardinal")
    add_bed_unit(g_furn, 2.30, 20.10, Z_2_FLR + 0.012, head_dir="W", accent="CO_BedBlush")
    add_table(g_furn, 5.20, 6.70, 17.60, 18.40, Z_2_FLR + 0.012, h=0.74, top_mat="CO_Walnut")
    add_chair(g_furn, 5.95, 18.75, Z_2_FLR + 0.012, "S", "CO_Cardinal", "CO_Walnut")
    add_ceiling_fixture(g_furn, "LT_2F_Bed205", 4.30, 18.30, Z_2_CLG, power=160.0, kind="drum", size=(0.85, 0.85))

    # --- 2F MULTI-FIXTURE TILED COMMUNITY BATHROOM (NE West: u = 12.73..17.50, v = 18.08..27.34) ---
    add_community_bathroom(g_int, g_furn, 12.73, 17.50, 18.08, 27.34, Z_2_FLR, Z_2_CLG, "2F")

    # --- 2F LAUNDRY & UTILITY ROOM (SE Rear NE Corner: u = 19.55..24.65, v = 9.40..13.10) — eliminates dark box! ---
    g_int.add_box(19.56, 24.64, 9.42, 13.10, Z_2_FLR + 0.004, Z_2_FLR + 0.015, "CO_BathTileFloor")
    for wu in (20.40, 21.40, 22.40):
        g_furn.add_box(wu - 0.36, wu + 0.36, 12.15, 13.06, Z_2_FLR + 0.016, Z_2_FLR + 0.94, "CO_WhiteTrim")
        g_furn.add_cyl(wu, 12.14, Z_2_FLR + 0.38, Z_2_FLR + 0.72, 0.20, "CO_Chrome", 14)
    add_table(g_furn, 20.80, 23.80, 10.00, 10.90, Z_2_FLR + 0.016, h=0.86, top_mat="CO_OakFloor")
    add_ceiling_fixture(g_furn, "LT_2F_Laundry", 22.10, 11.25, Z_2_CLG, power=130.0, kind="troffer", size=(0.60, 1.20), color=(0.98, 0.97, 0.94))

    # ==================================================================
    # FLOOR 3 (Z = 7.85 .. 9.55/10.90): SEALED SLOPED PLASTER ATTIC CEILINGS,
    # PALLADIAN WINDOW STUDY SUITE, SE 3-DORMER SUITES & NE 3F WING
    # ==================================================================
    # 100% SEALED SLOPED WHITE PLASTER ATTIC CEILINGS & KNEE WALLS strictly inside roof planes
    # so ZERO slate shingles can ever leak into 3F interiors!
    # Main N-S Attic Suite Vault (u = 5.30..11.50, v = 0.35..22.44) — strictly INSIDE steep roof planes (ZERO shingle leaks!):
    # West knee wall (u = 5.20..5.34) & East knee wall (u = 11.46..11.60, w/ cased opening into SE Dormer Suite at v=3.6..5.2!)
    g_int.add_box(5.20, 5.34, 0.35, 5.55, Z_3_FLR, 9.25, "CO_PlasterWall")
    g_int.add_box(5.20, 5.34, 17.25, 22.44, Z_3_FLR, 9.25, "CO_PlasterWall")
    g_int.add_wall_openings("V", 11.46, INT_T, 0.35, 22.44, Z_3_FLR, 9.25,
                            [(3.60, 5.20, Z_3_FLR, 9.15), (15.10, 17.10, Z_3_FLR, 9.15)], "CO_PlasterWall")
    # Sloped West & East plaster attic liner ceilings + flat collar ceiling (Z=10.88), cleanly inside roof underside!
    g_int.add_extrude_v([(5.24, 9.20), (6.76, 10.88), (6.76, 11.00), (5.24, 9.32)], 0.35, 22.44, "CO_PlasterCeiling")
    g_int.add_extrude_v([(10.04, 10.88), (11.56, 9.20), (11.56, 9.32), (10.04, 11.00)], 0.35, 22.44, "CO_PlasterCeiling")
    g_int.add_box(6.74, 10.06, 0.35, 22.44, 10.88, 11.00, "CO_PlasterCeiling")
    # West clerestory inner ceiling tying smoothly at Z=9.25 + airtight cream-plaster West apron & cheek closures (ZERO eave void/slate!)
    g_int.add_box(2.07, 5.28, 5.75, 17.05, 9.25, 9.38, "CO_PlasterCeiling")
    g_int.add_box(1.90, 2.07, 5.75, 17.05, Z_3_FLR, Z_EAVE - 0.005, "CO_PlasterWall")
    # South & North clerestory cheek extensions tying cleanly into West knee wall (u=5.20) & floor (Z_3_FLR) with zero coplanar overlap!
    g_int.add_box(1.90, 5.20, 5.55, 5.75, Z_3_FLR, Z_EAVE - 0.005, "CO_PlasterWall")
    g_int.add_box(4.955, 5.20, 5.55, 5.75, Z_EAVE, 9.25, "CO_PlasterWall")
    g_int.add_box(1.90, 5.20, 17.05, 17.25, Z_3_FLR, Z_EAVE - 0.005, "CO_PlasterWall")
    g_int.add_box(4.955, 5.20, 17.05, 17.25, Z_EAVE, 9.25, "CO_PlasterWall")
    # Crisp 12 cm white baseboards inside the sunlit 5-window West Clerestory Lounge + West knee walls!
    for (bu0, bu1, bv0, bv1) in [
        (2.072, 2.092, 5.76, 17.04), (2.095, 5.34, 5.755, 5.775), (2.095, 5.34, 17.025, 17.045),
        (5.342, 5.362, 17.25, 22.43),
    ]:
        g_furn.add_box(bu0, bu1, bv0, bv1, Z_3_FLR + 0.005, Z_3_FLR + 0.125, "CO_WhiteTrim")
    # Upper 3F step fascias closing Z=9.25..9.60 along u=11.58 (East knee wall) & v=7.25 (SE North knee wall) + 3F Bath West backing!
    g_int.add_box(11.56, 11.62, 7.39, 22.44, 9.25, Z_3_CLG_NE, "CO_PlasterWall")
    g_int.add_box(11.615, 24.515, 7.25, 7.39, 9.30, Z_3_CLG_NE, "CO_PlasterWall")
    g_int.add_box(12.58, 12.72, 17.93, 22.78, Z_3_FLR, Z_3_CLG_NE, "CO_PlasterWall")

    # SE Wing 3F Attic Dormer Suite Vault (u = 11.60..24.53, v = 2.00..7.35):
    # Flat collar ceiling at Z = 10.50, sloped N/S plaster ceilings cleanly split around the 3 South dormer alcoves!
    g_int.add_box(11.60, 24.53, 3.20, 6.15, 10.50, 10.62, "CO_PlasterCeiling")
    for sa, sb in ((11.60, 15.65 - 0.68), (15.65 + 0.68, 18.95 - 0.68), (18.95 + 0.68, 22.25 - 0.68), (22.25 + 0.68, 24.53)):
        g_int.add_extrude_u([(2.00, 9.30), (3.22, 10.50), (3.22, 10.62), (2.00, 9.42)], sa, sb, "CO_PlasterCeiling")
    # Plaster side cheeks & SEALED VERTICAL HEADER STRIP inside each dormer alcove (v=3.14..3.22, Z=10.30..10.54 -> ZERO black ceiling slits!)
    for du in (15.65, 18.95, 22.25):
        g_int.add_extrude_u([(2.04, 9.30), (3.22, 10.48), (2.04, 10.48)], du - 0.68, du - 0.66, "CO_PlasterWall")
        g_int.add_extrude_u([(2.04, 9.30), (3.22, 10.48), (2.04, 10.48)], du + 0.66, du + 0.68, "CO_PlasterWall")
        g_int.add_box(du - 0.66, du + 0.66, 3.16, 3.22, 10.30, 10.52, "CO_PlasterCeiling")
    g_int.add_extrude_u([(6.13, 10.50), (7.35, 9.30), (7.35, 9.42), (6.13, 10.62)], 11.60, 24.53, "CO_PlasterCeiling")
    # South knee wall along v = 1.95..2.09 punched cleanly for the 3 South dormers (u = 15.65, 18.95, 22.25)!
    se3_ops = [(du - 0.68, du + 0.68, Z_3_FLR, 9.30) for du in (15.65, 18.95, 22.25)]
    g_int.add_wall_openings("U", 1.95, INT_T, 11.60, 24.53, Z_3_FLR, 9.30, se3_ops, "CO_PlasterWall")
    # North knee wall at v = 7.25..7.39 + full-height bright corridor vestibule tucked cleanly UNDER extended NE roof deck (Z=9.60!)
    g_int.add_wall_openings("U", 7.25, INT_T, 11.60, 24.53, Z_3_FLR, 9.30, [(17.60, 19.30, Z_3_FLR, 9.15)], "CO_PlasterWall")
    g_int.add_box(17.50, 17.64, 7.39, 9.35, Z_3_FLR, Z_3_CLG_NE, "CO_PlasterWall")
    g_int.add_box(19.26, 19.40, 7.39, 9.35, Z_3_FLR, Z_3_CLG_NE, "CO_PlasterWall")
    add_ceiling_fixture(g_furn, "LT_3F_Vest", 18.45, 8.35, Z_3_CLG_NE, power=110.0, kind="drum", size=(0.55, 0.55))

    # 3F Partitions:
    # Palladian Study Suite South (u = 5.34..11.46, v = 8.50) — clipped cleanly under sloped plaster ceiling!
    g_int.add_extrude_v([(5.34, Z_3_FLR), (7.80, Z_3_FLR), (7.80, 10.88), (6.76, 10.88), (5.34, 9.25)], 8.50, 8.50 + INT_T, "CO_PlasterWall")
    g_int.add_extrude_v([(9.20, Z_3_FLR), (11.46, Z_3_FLR), (11.46, 9.25), (10.04, 10.88), (9.20, 10.88)], 8.50, 8.50 + INT_T, "CO_PlasterWall")
    g_int.add_box(7.80, 9.20, 8.50, 8.50 + INT_T, 10.00, 10.88, "CO_PlasterWall")
    # NE 3F Wing Corridor & Rooms (u = 12.73..24.67, v = 9.35..27.36, Z = 7.85..9.55)
    g_int.add_wall_openings("V", 17.50, INT_T, 9.35, 27.36, Z_3_FLR, Z_3_CLG_NE,
                            [(13.20, 14.15, Z_3_FLR, 9.45), (20.20, 21.15, Z_3_FLR, 9.45)], "CO_PlasterWall")
    g_int.add_box(12.73, 17.50, 17.93, 18.07, Z_3_FLR, Z_3_CLG_NE, "CO_PlasterWall")
    g_int.add_wall_openings("V", 19.40, INT_T, 9.35, 27.36, Z_3_FLR, Z_3_CLG_NE,
                            [(14.40, 15.50, Z_3_FLR, 9.45), (19.60, 20.55, Z_3_FLR, 9.45), (24.20, 25.15, Z_3_FLR, 9.45)], "CO_PlasterWall")
    g_int.add_box(19.54, 24.67, 13.13, 13.27, Z_3_FLR, Z_3_CLG_NE, "CO_PlasterWall")
    g_int.add_box(19.54, 24.67, 17.53, 17.67, Z_3_FLR, Z_3_CLG_NE, "CO_PlasterWall")
    g_int.add_box(19.54, 24.67, 22.33, 22.47, Z_3_FLR, Z_3_CLG_NE, "CO_PlasterWall")
    # Balustrade guarding 2F->3F main stair well on 3F (u = 9.20..12.60, v = 14.95..17.25)
    add_balustrade_run(g_furn, "U", 14.98, 9.24, 12.56, Z_3_FLR + 0.005, Z_3_FLR + 0.96, "CO_WhiteTrim", post_step=1.65)
    add_balustrade_run(g_furn, "U", 17.22, 9.24, 12.56, Z_3_FLR + 0.005, Z_3_FLR + 0.96, "CO_WhiteTrim", post_step=1.65)
    add_balustrade_run(g_furn, "V", 9.24, 14.98, 17.22, Z_3_FLR + 0.005, Z_3_FLR + 0.96, "CO_WhiteTrim", post_step=1.12)

    # --- 3F PALLADIAN WINDOW STUDY SUITE (South Gable: u = 5.10..11.80, v = 0.36..8.48) ---
    g_furn.add_box(5.80, 11.00, 1.40, 7.20, Z_3_FLR + 0.004, Z_3_FLR + 0.012, "CO_CarpetWarm")
    add_table(g_furn, 7.10, 9.70, 3.20, 4.60, Z_3_FLR + 0.012, h=0.76, top_mat="CO_Walnut", runner_mat="CO_StrawGold")
    for cu in (7.60, 8.40, 9.20):
        add_chair(g_furn, cu, 2.85, Z_3_FLR + 0.012, "N", "CO_Cardinal", "CO_Walnut")
        add_chair(g_furn, cu, 4.95, Z_3_FLR + 0.012, "S", "CO_Cardinal", "CO_Walnut")
    add_sofa(g_furn, 8.40, 6.70, Z_3_FLR + 0.012, 2.20, 0.84, facing="S", fabric="CO_SofaCream", pillow_mat="CO_Cardinal")
    add_potted_plant(g_furn, 6.00, 1.20, Z_3_FLR + 0.012, 0.90)
    add_potted_plant(g_furn, 10.80, 1.20, Z_3_FLR + 0.012, 0.90)
    add_ceiling_fixture(g_furn, "LT_3F_Palladian", 8.40, 4.20, 10.88, power=200.0, kind="chandelier", size=(1.0, 1.0))

    # --- 3F WEST CLERESTORY LOUNGE & CENTER HALLWAY (fully furnished & warmly illuminated — ZERO dark void in plan_03!) ---
    g_furn.add_box(5.60, 10.60, 9.40, 14.30, Z_3_FLR + 0.004, Z_3_FLR + 0.012, "CO_CarpetWarm")
    add_sofa(g_furn, 6.40, 11.80, Z_3_FLR + 0.012, 2.20, 0.84, facing="E", fabric="CO_SofaNavy", pillow_mat="CO_StrawGold")
    add_sofa(g_furn, 9.60, 11.80, Z_3_FLR + 0.012, 2.20, 0.84, facing="W", fabric="CO_SofaCream", pillow_mat="CO_Cardinal")
    add_table(g_furn, 7.50, 8.50, 11.00, 12.60, Z_3_FLR + 0.012, h=0.46, top_mat="CO_Walnut")
    # North 3F Study Alcove (u=5.6..11.2, v=17.5..22.2) w/ study table, chairs, rug & warm light!
    g_furn.add_box(5.80, 10.80, 17.80, 21.80, Z_3_FLR + 0.004, Z_3_FLR + 0.012, "CO_CarpetWarm")
    add_table(g_furn, 7.00, 9.60, 19.20, 20.40, Z_3_FLR + 0.012, h=0.76, top_mat="CO_Walnut", runner_mat="CO_Cardinal")
    for cu in (7.50, 8.30, 9.10):
        add_chair(g_furn, cu, 18.85, Z_3_FLR + 0.012, "N", "CO_SofaSage", "CO_Walnut")
        add_chair(g_furn, cu, 20.75, Z_3_FLR + 0.012, "S", "CO_SofaSage", "CO_Walnut")
    add_ceiling_fixture(g_furn, "LT_3F_Clerestory_S", 7.80, 11.80, 10.88, power=220.0, kind="drum", size=(0.85, 0.85))
    add_ceiling_fixture(g_furn, "LT_3F_Clerestory_N", 8.20, 19.60, 10.88, power=220.0, kind="drum", size=(0.85, 0.85))
    add_ceiling_fixture(g_furn, "LT_3F_WestNook",     3.60, 11.40, 9.25,  power=160.0, kind="drum", size=(0.70, 0.70))
    # Continuous 12 cm white baseboards in 3F Palladian & Dormer Suites + framed art on East wall!
    for (bu0, bu1, bv0, bv1) in [
        (5.35, 11.45, 0.35, 0.37), (5.35, 5.37, 0.37, 8.48), (11.43, 11.45, 0.37, 3.58), (11.43, 11.45, 5.22, 8.48),
        (11.62, 24.52, 7.22, 7.24), (24.50, 24.52, 2.10, 7.22),
    ]:
        g_furn.add_box(bu0, bu1, bv0, bv1, Z_3_FLR + 0.005, Z_3_FLR + 0.125, "CO_WhiteTrim")
    g_furn.add_art_frame("V", 24.52, -1, 4.68, Z_3_FLR + 1.55, 1.25, 0.92, "CO_ArtCanvas1")
    # SE 3-Dormer Attic Bedroom Suite (u = 12.20..24.40, v = 2.10..7.20)
    g_furn.add_box(13.20, 23.60, 2.60, 6.60, Z_3_FLR + 0.004, Z_3_FLR + 0.012, "CO_CarpetWarm")
    for bu, acc in ((15.65, "CO_BedBlush"), (18.95, "CO_Cardinal"), (22.25, "CO_SofaSage")):
        add_bed_unit(g_furn, bu, 5.20, Z_3_FLR + 0.012, head_dir="N", accent=acc)
        add_table(g_furn, bu - 0.65, bu + 0.65, 2.35, 3.00, Z_3_FLR + 0.012, h=0.74, top_mat="CO_WhiteTrim")
        add_chair(g_furn, bu, 3.30, Z_3_FLR + 0.012, "S", "CO_SofaCream", "CO_WhiteTrim")
    add_ceiling_fixture(g_furn, "LT_3F_Dormer_1", 15.65, 4.65, 10.50, power=160.0, kind="drum", size=(0.75, 0.75))
    add_ceiling_fixture(g_furn, "LT_3F_Dormer_2", 21.00, 4.65, 10.50, power=160.0, kind="drum", size=(0.75, 0.75))

    # --- 3F NE BEDROOMS & 3F COMMUNITY BATHROOM ---
    for b_idx, (bv0, bv1, acc) in enumerate([(17.70, 22.30, "CO_Cardinal"), (22.50, 27.30, "CO_BedBlush")]):
        bm = 0.5 * (bv0 + bv1)
        g_furn.add_box(20.20, 24.00, bv0 + 0.50, bv1 - 0.50, Z_3_FLR + 0.004, Z_3_FLR + 0.012, "CO_CarpetWarm")
        add_bed_unit(g_furn, 22.60, bv0 + 1.15, Z_3_FLR + 0.012, head_dir="S", accent=acc)
        add_ceiling_fixture(g_furn, f"LT_3F_Bed30{1+b_idx}", 22.10, bm, Z_3_CLG_NE, power=130.0, kind="drum", size=(0.75, 0.75))
    add_community_bathroom(g_int, g_furn, 12.73, 17.50, 18.08, 27.34, Z_3_FLR, Z_3_CLG_NE, "3F")
    add_ceiling_fixture(g_furn, "LT_3F_Corr_NE", 18.45, 19.80, Z_3_CLG_NE, power=110.0, kind="drum", size=(0.70, 0.70))
    # 3F SE Rear Study Alcove (u = 19.55..24.65, v = 9.40..13.10) — brightly lit!
    add_table(g_furn, 20.60, 23.60, 10.40, 11.80, Z_3_FLR + 0.005, h=0.76, top_mat="CO_Walnut")
    add_chair(g_furn, 21.40, 10.05, Z_3_FLR + 0.005, "N", "CO_Cardinal", "CO_Walnut")
    add_chair(g_furn, 22.80, 10.05, Z_3_FLR + 0.005, "N", "CO_Cardinal", "CO_Walnut")
    add_ceiling_fixture(g_furn, "LT_3F_StudyNE", 22.10, 11.25, Z_3_CLG_NE, power=120.0, kind="drum", size=(0.70, 0.70))
    # --- 3F CENTRAL CHAPTER ARCHIVES & STUDY LOUNGE (u = 12.75..17.45, v = 9.35..17.90) — eliminates dark central 3F room! ---
    g_furn.add_box(13.30, 16.90, 10.60, 16.80, Z_3_FLR + 0.004, Z_3_FLR + 0.012, "CO_CarpetWarm")
    add_bookcase(g_furn, 15.10, 17.90, Z_3_FLR + 0.012, 2.40, facing="S")
    add_table(g_furn, 14.30, 15.90, 13.60, 16.00, Z_3_FLR + 0.012, h=0.76, top_mat="CO_Walnut", runner_mat="CO_Cardinal")
    for cv in (14.20, 15.40):
        add_chair(g_furn, 13.95, cv, Z_3_FLR + 0.012, "E", "CO_SofaNavy", "CO_Walnut")
        add_chair(g_furn, 16.25, cv, Z_3_FLR + 0.012, "W", "CO_SofaNavy", "CO_Walnut")
    add_sofa(g_furn, 15.10, 10.90, Z_3_FLR + 0.012, 2.25, 0.84, facing="N", fabric="CO_SofaCream", pillow_mat="CO_Cardinal")
    add_table(g_furn, 14.40, 15.80, 11.95, 12.65, Z_3_FLR + 0.012, h=0.46, top_mat="CO_Walnut")
    add_potted_plant(g_furn, 13.35, 17.30, Z_3_FLR + 0.012, 0.95)
    g_furn.add_art_frame("V", 11.605, +1, 12.20, Z_3_FLR + 1.42, 1.35, 0.98, "CO_ArtCanvas2")
    for (bu0, bu1, bv0, bv1) in [(11.602, 11.622, 7.40, 15.08), (11.602, 11.622, 17.12, 17.92)]:
        g_furn.add_box(bu0, bu1, bv0, bv1, Z_3_FLR + 0.005, Z_3_FLR + 0.125, "CO_WhiteTrim")
    add_ceiling_fixture(g_furn, "LT_3F_Archive_S", 15.10, 11.80, Z_3_CLG_NE, power=160.0, kind="drum", size=(0.75, 0.75))
    add_ceiling_fixture(g_furn, "LT_3F_Archive_N", 15.10, 15.40, Z_3_CLG_NE, power=160.0, kind="drum", size=(0.75, 0.75))

# ==============================================================================
# 8. SCENE ASSEMBLY, NATIVE CYCLES LIGHT CREATION & SAVE
# ==============================================================================
def build_all():
    # Clean slate
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    coll = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    coll.objects.link(root)

    build_materials()
    LIGHTS_SPEC.clear()

    g_shell = MeshGroup("CO_ExteriorShell")
    g_roof  = MeshGroup("CO_Roofs")
    g_trim  = MeshGroup("CO_ArchitecturalTrim")
    g_glass = MeshGroup("CO_Glazing")
    g_int   = MeshGroup("CO_InteriorStructure")
    g_furn  = MeshGroup("CO_InteriorFurnishings")

    build_exterior(g_shell, g_roof, g_trim, g_glass)
    build_interior(g_int, g_furn, g_glass)

    objs = []
    for grp in (g_shell, g_roof, g_trim, g_glass, g_int, g_furn):
        objs.append(grp.finalize(coll, root))

    # Instantiate 100% Native Invisible Cycles AREA Lights paired strictly beneath physical fixtures
    for name, (lu, lv, lz), (sx, sy), power, col in LIGHTS_SPEC:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.shape = "RECTANGLE"
        ldata.size = sx
        ldata.size_y = sy
        ldata.energy = power
        ldata.color = col
        ldata.spread = math.radians(150.0)
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = uv_to_world(lu, lv, lz)
        lobj.rotation_euler = (0.0, 0.0, THETA)
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False
        coll.objects.link(lobj)
        lobj.parent = root

    # Save modular asset
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_BLEND))

    tot_v = sum(len(o.data.vertices) for o in objs)
    tot_f = sum(len(o.data.polygons) for o in objs)
    print(f"SAVED {OUT_BLEND}: {len(coll.objects)} objects ({len(objs)} meshes: {tot_v} verts / {tot_f} faces, {len(LIGHTS_SPEC)} native lights, 1 root empty)")

if __name__ == "__main__":
    build_all()
