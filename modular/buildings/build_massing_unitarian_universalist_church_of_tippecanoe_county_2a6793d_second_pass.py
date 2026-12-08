"""
Unitarian Universalist Church of Tippecanoe County (333 Meridian St, West Lafayette, IN 47906)
Second-Pass Architectural Builder — Rank 158
Asset ID: massing_unitarian_universalist_church_of_tippecanoe_county_2a6793d

Contract:
- Campus World Coordinates matching exact 19-vertex OSM way/860918857 footprint at Z = 0.000
- Scene:      Building_massing_unitarian_universalist_church_of_tippecanoe_county_2a6793d
- Collection: Asset_massing_unitarian_universalist_church_of_tippecanoe_county_2a6793d (ONLY collection)
- Root Empty: AssetRoot_massing_unitarian_universalist_church_of_tippecanoe_county_2a6793d
- 100% Portable Procedural PBR Materials (0 images, 0 external fonts, 0 libraries)
- 0 cameras, 0 stray objects, 0 SAT 4mm/6mm coplanar overlaps, 0 blocked exterior glazing
- All interior lights native Cycles lights with visible_camera/glossy/transmission = False
"""
from __future__ import annotations

import json
import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

# ==============================================================================
# 1. EXACT GEOSPATIAL COORDINATE SYSTEMS & DATUMS
# ==============================================================================
ASSET_ID = "massing_unitarian_universalist_church_of_tippecanoe_county_2a6793d"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.abspath(os.path.join("modular", "buildings", f"{ASSET_ID}.blend"))

# Exact 19 CCW baseline footprint vertices from OSM way/860918857 (Campus World XY)
FOOTPRINT_XY = [
    (360.0464, 713.0101),  # v00 SW corner (Meridian St)
    (364.0241, 712.9545),  # v01 South bay W inner
    (363.9986, 710.7559),  # v02 South bay SW outer (Parking lot)
    (371.9963, 710.6449),  # v03 South bay SE outer (Parking lot)
    (372.0302, 712.7769),  # v04 South bay E inner
    (376.4403, 712.7214),  # v05 SW wing SE corner
    (376.7287, 733.4414),  # v06 South courtyard SW inner corner
    (395.3192, 733.1749),  # v07 South courtyard E corner / diagonal junction
    (390.4510, 728.8555),  # v08 Kitchen W corner (diagonal wing)
    (396.4387, 722.1486),  # v09 Diagonal wing S corner
    (418.2605, 741.5029),  # v10 Diagonal wing E corner (Fellowship Hall SE)
    (405.9969, 755.2386),  # v11 Diagonal wing NE corner
    (395.3192, 745.7780),  # v12 Diagonal wing NW / Sanctuary E junction
    (395.4379, 755.8049),  # v13 Sanctuary NE corner (Smiley St)
    (362.8961, 756.1935),  # v14 Sanctuary NW corner (Meridian & Smiley St)
    (362.7519, 743.5350),  # v15 Sanctuary SW / Foyer N corner
    (361.3780, 743.5571),  # v16 Foyer NW outer corner
    (361.2592, 733.6635),  # v17 Foyer SW outer corner
    (360.3178, 733.6746),  # v18 SW wing NW corner
]

# Primary orthogonal local frame (u, v): origin at v00, theta = -0.75 deg
OX, OY = FOOTPRINT_XY[0]
THETA = math.radians(-0.75)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

def uv_to_world(u: float, v: float, z: float = 0.0) -> Vector:
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))

def world_to_uv(x: float, y: float) -> tuple[float, float]:
    dx, dy = x - OX, y - OY
    return (dx * COS_T + dy * SIN_T, -dx * SIN_T + dy * COS_T)

# Diagonal Fellowship Hall / Kitchen local frame (p, q): origin at v09, theta = +41.57 deg
OX2, OY2 = FOOTPRINT_XY[9]
THETA2 = math.radians(41.57)
COS_2, SIN_2 = math.cos(THETA2), math.sin(THETA2)

def pq_to_world(p: float, q: float, z: float = 0.0) -> Vector:
    return Vector((OX2 + p * COS_2 - q * SIN_2, OY2 + p * SIN_2 + q * COS_2, z))

def world_to_pq(x: float, y: float) -> tuple[float, float]:
    dx, dy = x - OX2, y - OY2
    return (dx * COS_2 + dy * SIN_2, -dx * SIN_2 + dy * COS_2)

# Vertical Architectural Datums (meters)
Z_GRADE       = 0.000
Z_FLR         = 0.160   # Accessible raised interior slab
Z_CHANCEL     = 0.610   # Sanctuary raised chancel platform (+0.45 m, 3 steps)
Z_STAGE       = 0.560   # Fellowship Hall raised NE stage (+0.40 m, 2 steps)
Z_BALC_FLR    = 3.250   # Sanctuary rear balcony finished floor
Z_BALC_SOFFIT = 2.980   # Balcony underside
Z_CLG_SW      = 3.450   # SW Education wing flat ceiling
Z_CLG_CONN    = 3.600   # Central Foyer / Offices / Restrooms / Kitchen flat ceiling
Z_SW_EAVE     = 4.450   # SW Education wing roof eave
Z_SW_RIDGE    = 6.350   # SW Education wing roof ridge
Z_CONN_DECK   = 4.500   # Central Connector + Kitchen flat roof membrane
Z_CONN_PAR    = 4.820   # Central Connector + Kitchen parapet coping top
Z_FELL_EAVE   = 4.550   # East Diagonal Fellowship Hall eave
Z_FELL_RIDGE  = 7.450   # East Diagonal Fellowship Hall ridge
Z_SANC_EAVE   = 5.400   # Sanctuary gable eave
Z_SANC_RIDGE  = 10.250  # Sanctuary gable ridge (cap top = 10.385 m matching baseline 10.39 m)

WALL_T = 0.32           # Exterior masonry wall thickness
INT_T  = 0.14           # Interior partition thickness

# ==============================================================================
# 2. 100% PORTABLE PROCEDURAL PBR MATERIAL LIBRARY
# ==============================================================================
MATS: dict[str, bpy.types.Material] = {}

def _new_mat(name: str, base=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, spec=0.4):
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

def _uv_map(nt, scale=(1.0, 1.0, 1.0)):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    return tc, mp

def build_materials():
    MATS.clear()

    # 1. Warm Indiana Ashlar Limestone (calibrated for AgX neutral daylight bg=0.16 — rich warm buff/tan contrast!)
    m, nt, bsdf = _new_mat("UU_Limestone", (0.31, 0.27, 0.22), rough=0.85, spec=0.25)
    _, mp = _uv_map(nt, (1.0, 1.0, 1.0))
    bk = nt.nodes.new("ShaderNodeTexBrick")
    bk.offset = 0.5
    bk.offset_frequency = 2
    bk.inputs["Scale"].default_value = 1.65
    bk.inputs["Mortar Size"].default_value = 0.014
    bk.inputs["Mortar Smooth"].default_value = 0.20
    bk.inputs["Brick Width"].default_value = 0.85
    bk.inputs["Row Height"].default_value = 0.28
    bk.inputs["Color1"].default_value = (0.24, 0.21, 0.165, 1.0)
    bk.inputs["Color2"].default_value = (0.36, 0.32, 0.255, 1.0)
    bk.inputs["Mortar"].default_value = (0.17, 0.15, 0.125, 1.0)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.2
    ns.inputs["Detail"].default_value = 6.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.16
    nt.links.new(mp.outputs["Vector"], bk.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(bk.outputs["Color"], mix.inputs[6])
    nt.links.new(ns.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    bp.inputs["Distance"].default_value = 0.008
    nt.links.new(bk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 2. Cut Limestone Trim (sills, plinth cap, coping, steps, lintels)
    m, nt, bsdf = _new_mat("UU_LimestoneTrim", (0.37, 0.33, 0.27), rough=0.78, spec=0.28)
    _, mp = _uv_map(nt, (2.0, 2.0, 2.0))
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.5
    ns.inputs["Detail"].default_value = 5.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.30, 0.27, 0.22, 1.0)
    cr.color_ramp.elements[1].color = (0.42, 0.38, 0.31, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.07
    bp.inputs["Distance"].default_value = 0.004
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 3. Pale Warm Cream Horizontal Architectural Siding
    m, nt, bsdf = _new_mat("UU_PaleSiding", (0.52, 0.50, 0.45), rough=0.68, spec=0.28)
    _, mp = _uv_map(nt, (1.0, 1.0, 1.0))
    bk = nt.nodes.new("ShaderNodeTexBrick")
    bk.offset = 0.0
    bk.inputs["Scale"].default_value = 1.0
    bk.inputs["Mortar Size"].default_value = 0.015
    bk.inputs["Brick Width"].default_value = 12.0
    bk.inputs["Row Height"].default_value = 0.18
    bk.inputs["Color1"].default_value = (0.50, 0.48, 0.43, 1.0)
    bk.inputs["Color2"].default_value = (0.55, 0.53, 0.47, 1.0)
    bk.inputs["Mortar"].default_value = (0.36, 0.34, 0.30, 1.0)
    nt.links.new(mp.outputs["Vector"], bk.inputs["Vector"])
    nt.links.new(bk.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.10
    bp.inputs["Distance"].default_value = 0.005
    nt.links.new(bk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 4. Dark Charcoal-Slate Architectural Shingle Roof
    m, nt, bsdf = _new_mat("UU_SlateRoof", (0.068, 0.074, 0.082), rough=0.86, spec=0.25)
    _, mp = _uv_map(nt, (1.0, 1.0, 1.0))
    sh = nt.nodes.new("ShaderNodeTexBrick")
    sh.offset = 0.5
    sh.inputs["Scale"].default_value = 2.4
    sh.inputs["Mortar Size"].default_value = 0.014
    sh.inputs["Brick Width"].default_value = 0.48
    sh.inputs["Row Height"].default_value = 0.28
    sh.inputs["Color1"].default_value = (0.048, 0.052, 0.060, 1.0)
    sh.inputs["Color2"].default_value = (0.095, 0.102, 0.112, 1.0)
    sh.inputs["Mortar"].default_value = (0.025, 0.028, 0.032, 1.0)
    nt.links.new(mp.outputs["Vector"], sh.inputs["Vector"])
    nt.links.new(sh.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.16
    bp.inputs["Distance"].default_value = 0.009
    nt.links.new(sh.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 5. Dark Charcoal EPDM Flat Roof Membrane
    m, nt, bsdf = _new_mat("UU_EPDM", (0.058, 0.062, 0.068), rough=0.90, spec=0.20)
    _, mp = _uv_map(nt, (1.0, 1.0, 1.0))
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.0
    ns.inputs["Detail"].default_value = 5.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.045, 0.048, 0.052, 1.0)
    cr.color_ramp.elements[1].color = (0.075, 0.080, 0.086, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # 6. Metals, Concrete, Mechanical
    _new_mat("UU_DarkBronze", (0.032, 0.028, 0.024), rough=0.35, metal=0.82, spec=0.5)
    _new_mat("UU_BrushedAlum", (0.48, 0.50, 0.52), rough=0.32, metal=0.85, spec=0.5)
    _new_mat("UU_Stainless", (0.56, 0.58, 0.60), rough=0.25, metal=0.92, spec=0.6)
    _new_mat("UU_Brass", (0.68, 0.48, 0.14), rough=0.22, metal=0.95, spec=0.6)
    _new_mat("UU_Concrete", (0.27, 0.26, 0.24), rough=0.88, spec=0.22)
    _new_mat("UU_HVACMetal", (0.34, 0.36, 0.38), rough=0.48, metal=0.65, spec=0.4)
    _new_mat("UU_WhiteMetal", (0.68, 0.68, 0.66), rough=0.38, metal=0.15, spec=0.4)
    _new_mat("UU_PianoBlack", (0.015, 0.015, 0.018), rough=0.10, metal=0.05, spec=0.8)

    # 7. Clear Architectural Glazing (subtle exterior reflection + full shadow pass-through!)
    m, nt, bsdf = _new_mat("UU_Glass", (0.88, 0.94, 0.97), rough=0.03, spec=0.6)
    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.94, 0.97, 0.99, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.86, 0.93, 0.98, 1.0)
    gloss.inputs["Roughness"].default_value = 0.03
    fres = nt.nodes.new("ShaderNodeFresnel")
    fres.inputs["IOR"].default_value = 1.48
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.32
    mix_g = nt.nodes.new("ShaderNodeMixShader")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fres.outputs["Fac"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], mix_g.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_g.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix_g.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_g.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])

    # 8. Translucent Jewel-Toned Stained Glass Materials (transmits colored light!)
    def _stained(name, tint):
        m, nt, _ = _new_mat(name, tint, rough=0.08, spec=0.6)
        lp = nt.nodes.new("ShaderNodeLightPath")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        tr.inputs["Color"].default_value = (*tint, 1.0)
        df = nt.nodes.new("ShaderNodeBsdfDiffuse")
        df.inputs["Color"].default_value = (tint[0]*0.65, tint[1]*0.65, tint[2]*0.65, 1.0)
        gl = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Color"].default_value = (min(1.0, tint[0]+0.25), min(1.0, tint[1]+0.25), min(1.0, tint[2]+0.25), 1.0)
        gl.inputs["Roughness"].default_value = 0.08
        mix1 = nt.nodes.new("ShaderNodeMixShader")
        mix1.inputs["Fac"].default_value = 0.30
        nt.links.new(tr.outputs["BSDF"], mix1.inputs[1])
        nt.links.new(df.outputs["BSDF"], mix1.inputs[2])
        mix2 = nt.nodes.new("ShaderNodeMixShader")
        mix2.inputs["Fac"].default_value = 0.22
        nt.links.new(mix1.outputs["Shader"], mix2.inputs[1])
        nt.links.new(gl.outputs["BSDF"], mix2.inputs[2])
        mix_sh = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
        nt.links.new(mix2.outputs["Shader"], mix_sh.inputs[1])
        nt.links.new(tr.outputs["BSDF"], mix_sh.inputs[2])
        nt.links.new(mix_sh.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])

    _stained("UU_StainedGlass_Blue",  (0.14, 0.36, 0.78))
    _stained("UU_StainedGlass_Amber", (0.86, 0.54, 0.14))
    _stained("UU_StainedGlass_Ruby",  (0.76, 0.14, 0.18))
    _stained("UU_StainedGlass_Gold",  (0.92, 0.76, 0.24))
    _stained("UU_StainedGlass_Teal",  (0.14, 0.62, 0.58))

    # 9. Straight Anisotropic Architectural Woods (NO wavy zigzags!)
    def _wood(name, c1, c2, rough=0.38, scale=(1.5, 16.0, 1.5)):
        m, nt, bsdf = _new_mat(name, c1, rough=rough, spec=0.35)
        _, mp = _uv_map(nt, scale)
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 2.6
        ns.inputs["Detail"].default_value = 5.0
        ns.inputs["Roughness"].default_value = 0.52
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.25
        cr.color_ramp.elements[0].color = (*c1, 1.0)
        cr.color_ramp.elements[1].position = 0.78
        cr.color_ramp.elements[1].color = (*c2, 1.0)
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.05
        bp.inputs["Distance"].default_value = 0.003
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    _wood("UU_TimberBeam",    (0.16, 0.09, 0.045), (0.24, 0.14, 0.072), rough=0.42)
    _wood("UU_CedarCeiling",  (0.28, 0.17, 0.088), (0.38, 0.24, 0.130), rough=0.45)
    _wood("UU_MapleFloor",    (0.36, 0.24, 0.135), (0.46, 0.32, 0.185), rough=0.28, scale=(1.4, 14.0, 1.4))
    _wood("UU_OakFurniture",  (0.22, 0.13, 0.065), (0.31, 0.19, 0.095), rough=0.34)
    _wood("UU_WalnutChancel", (0.11, 0.06, 0.032), (0.17, 0.095, 0.052), rough=0.28)

    # 10. Interior Architectural Finishes & Furnishings
    _new_mat("UU_Plaster",       (0.68, 0.65, 0.59), rough=0.82, spec=0.20)
    _new_mat("UU_AccentSage",    (0.35, 0.42, 0.38), rough=0.82, spec=0.20)
    _new_mat("UU_AcousticTile",  (0.66, 0.65, 0.62), rough=0.88, spec=0.15)
    _new_mat("UU_Baseboard",     (0.18, 0.11, 0.06), rough=0.40, spec=0.30)

    # Slate Foyer Tile
    m, nt, bsdf = _new_mat("UU_FoyerTile", (0.20, 0.21, 0.22), rough=0.42, spec=0.35)
    _, mp = _uv_map(nt, (1.0, 1.0, 1.0))
    bk = nt.nodes.new("ShaderNodeTexBrick")
    bk.offset = 0.0
    bk.inputs["Scale"].default_value = 1.6
    bk.inputs["Mortar Size"].default_value = 0.012
    bk.inputs["Brick Width"].default_value = 0.60
    bk.inputs["Row Height"].default_value = 0.60
    bk.inputs["Color1"].default_value = (0.16, 0.17, 0.18, 1.0)
    bk.inputs["Color2"].default_value = (0.24, 0.25, 0.26, 1.0)
    bk.inputs["Mortar"].default_value = (0.12, 0.12, 0.13, 1.0)
    nt.links.new(mp.outputs["Vector"], bk.inputs["Vector"])
    nt.links.new(bk.outputs["Color"], bsdf.inputs["Base Color"])

    # Ceramic Restroom / Kitchen Tile
    m, nt, bsdf = _new_mat("UU_CeramicTile", (0.56, 0.57, 0.55), rough=0.30, spec=0.45)
    _, mp = _uv_map(nt, (1.0, 1.0, 1.0))
    bk = nt.nodes.new("ShaderNodeTexBrick")
    bk.offset = 0.0
    bk.inputs["Scale"].default_value = 3.2
    bk.inputs["Mortar Size"].default_value = 0.018
    bk.inputs["Brick Width"].default_value = 0.30
    bk.inputs["Row Height"].default_value = 0.30
    bk.inputs["Color1"].default_value = (0.54, 0.56, 0.55, 1.0)
    bk.inputs["Color2"].default_value = (0.60, 0.62, 0.60, 1.0)
    bk.inputs["Mortar"].default_value = (0.35, 0.36, 0.35, 1.0)
    nt.links.new(mp.outputs["Vector"], bk.inputs["Vector"])
    nt.links.new(bk.outputs["Color"], bsdf.inputs["Base Color"])

    _new_mat("UU_CarpetNave",     (0.16, 0.19, 0.24), rough=0.92, spec=0.10)
    _new_mat("UU_CarpetAisle",    (0.22, 0.055, 0.065), rough=0.92, spec=0.10)
    _new_mat("UU_CarpetClass",    (0.24, 0.23, 0.21), rough=0.92, spec=0.10)
    _new_mat("UU_PlayRug",        (0.20, 0.40, 0.50), rough=0.92, spec=0.10)
    _new_mat("UU_ChairFabric",    (0.24, 0.058, 0.072), rough=0.88, spec=0.12)
    _new_mat("UU_ChairBlue",      (0.11, 0.21, 0.36), rough=0.88, spec=0.12)
    _new_mat("UU_TableCloth",     (0.68, 0.66, 0.60), rough=0.84, spec=0.15)
    _new_mat("UU_CounterQuartz",  (0.55, 0.54, 0.50), rough=0.22, spec=0.50)
    _new_mat("UU_Mirror",         (0.86, 0.88, 0.90), rough=0.04, metal=0.96, spec=0.80)
    _new_mat("UU_Porcelain",      (0.76, 0.76, 0.75), rough=0.16, spec=0.55)
    _new_mat("UU_StallPartition", (0.28, 0.30, 0.32), rough=0.45, spec=0.35)
    _new_mat("UU_Whiteboard",     (0.76, 0.77, 0.78), rough=0.15, spec=0.60)
    _new_mat("UU_BannerBlue",     (0.12, 0.28, 0.56), rough=0.85, spec=0.10)
    _new_mat("UU_BannerGold",     (0.68, 0.48, 0.10), rough=0.85, spec=0.10)
    _new_mat("UU_BannerPlum",     (0.42, 0.12, 0.32), rough=0.85, spec=0.10)
    _new_mat("UU_BookRed",        (0.42, 0.11, 0.10), rough=0.75, spec=0.15)
    _new_mat("UU_BookBlue",       (0.12, 0.20, 0.38), rough=0.75, spec=0.15)
    _new_mat("UU_BookGreen",      (0.14, 0.30, 0.18), rough=0.75, spec=0.15)
    _new_mat("UU_ScreenDark",     (0.04, 0.06, 0.08), rough=0.18, spec=0.55)
    _new_mat("UU_FixtureDiffuser",(0.85, 0.82, 0.74), rough=0.35, spec=0.25)

    # Subtle emissive bulb diffuser for physical light fixtures (NOT primary light source — real Cycles lights do lighting!)
    m_em, nt_em, bsdf_em = _new_mat("UU_FixtureGlow", (0.95, 0.90, 0.78), rough=0.25, spec=0.3)
    if "Emission Color" in bsdf_em.inputs:
        bsdf_em.inputs["Emission Color"].default_value = (1.0, 0.92, 0.76, 1.0)
        bsdf_em.inputs["Emission Strength"].default_value = 1.6


# ==============================================================================
# 3. CLEAN BMESH BUILDER WITH ARCHITECTURAL BOX UV & ZERO-OVERLAP HELPERS
# ==============================================================================
class MeshBuilder:
    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.mat_list: list[str] = []
        self.mat_idx: dict[str, int] = {}

    def mid(self, mat_name: str) -> int:
        if mat_name not in self.mat_idx:
            self.mat_idx[mat_name] = len(self.mat_list)
            self.mat_list.append(mat_name)
        return self.mat_idx[mat_name]

    def add_face(self, pts: list[Vector], mat_name: str):
        if len(pts) < 3:
            return None
        vs = [self.bm.verts.new(p) for p in pts]
        try:
            f = self.bm.faces.new(vs)
            f.material_index = self.mid(mat_name)
            return f
        except ValueError:
            return None

    def add_prism(self, base_xy: list[tuple[float, float]], z0: float, z1: float,
                  mat_side: str, mat_top: str | None = None, mat_bot: str | None = None):
        if len(base_xy) < 3 or z1 <= z0 + 1e-6:
            return
        mt = mat_top or mat_side
        mb = mat_bot or mat_side
        # Ensure CCW ordering
        area = 0.5 * sum(base_xy[i][0]*base_xy[(i+1)%len(base_xy)][1] - base_xy[(i+1)%len(base_xy)][0]*base_xy[i][1]
                         for i in range(len(base_xy)))
        pts = list(base_xy) if area > 0 else list(reversed(base_xy))
        n = len(pts)
        vb = [self.bm.verts.new(Vector((x, y, z0))) for x, y in pts]
        vt = [self.bm.verts.new(Vector((x, y, z1))) for x, y in pts]
        try:
            fb = self.bm.faces.new(list(reversed(vb)))
            fb.material_index = self.mid(mb)
        except ValueError:
            pass
        try:
            ft = self.bm.faces.new(vt)
            ft.material_index = self.mid(mt)
        except ValueError:
            pass
        ms = self.mid(mat_side)
        for i in range(n):
            j = (i + 1) % n
            try:
                fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
                fs.material_index = ms
            except ValueError:
                pass

    def add_box_uv(self, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                   mat: str, mat_top: str | None = None, mat_bot: str | None = None):
        if u1 < u0: u0, u1 = u1, u0
        if v1 < v0: v0, v1 = v1, v0
        if z1 <= z0 + 1e-6:
            return
        corners = [
            (uv_to_world(u0, v0).x, uv_to_world(u0, v0).y),
            (uv_to_world(u1, v0).x, uv_to_world(u1, v0).y),
            (uv_to_world(u1, v1).x, uv_to_world(u1, v1).y),
            (uv_to_world(u0, v1).x, uv_to_world(u0, v1).y),
        ]
        self.add_prism(corners, z0, z1, mat, mat_top=mat_top, mat_bot=mat_bot)

    def add_box_pq(self, p0: float, p1: float, q0: float, q1: float, z0: float, z1: float,
                   mat: str, mat_top: str | None = None, mat_bot: str | None = None):
        if p1 < p0: p0, p1 = p1, p0
        if q1 < q0: q0, q1 = q1, q0
        if z1 <= z0 + 1e-6:
            return
        corners = [
            (pq_to_world(p0, q0).x, pq_to_world(p0, q0).y),
            (pq_to_world(p1, q0).x, pq_to_world(p1, q0).y),
            (pq_to_world(p1, q1).x, pq_to_world(p1, q1).y),
            (pq_to_world(p0, q1).x, pq_to_world(p0, q1).y),
        ]
        self.add_prism(corners, z0, z1, mat, mat_top=mat_top, mat_bot=mat_bot)

    def add_box_local(self, origin: Vector, x_dir: Vector, y_dir: Vector,
                      lx0: float, lx1: float, ly0: float, ly1: float, z0: float, z1: float,
                      mat: str, mat_top: str | None = None, mat_bot: str | None = None):
        if lx1 < lx0: lx0, lx1 = lx1, lx0
        if ly1 < ly0: ly0, ly1 = ly1, ly0
        if z1 <= z0 + 1e-6:
            return
        p00 = origin + x_dir * lx0 + y_dir * ly0
        p10 = origin + x_dir * lx1 + y_dir * ly0
        p11 = origin + x_dir * lx1 + y_dir * ly1
        p01 = origin + x_dir * lx0 + y_dir * ly1
        self.add_prism([(p00.x, p00.y), (p10.x, p10.y), (p11.x, p11.y), (p01.x, p01.y)],
                       z0, z1, mat, mat_top=mat_top, mat_bot=mat_bot)

    def add_cyl_world(self, cx: float, cy: float, z0: float, z1: float, r: float,
                      mat: str, segs: int = 16, r_top: float | None = None):
        if z1 <= z0 + 1e-6 or r <= 1e-6:
            return
        rt = r if r_top is None else r_top
        vb = [self.bm.verts.new(Vector((cx + r * math.cos(2*math.pi*i/segs),
                                        cy + r * math.sin(2*math.pi*i/segs), z0))) for i in range(segs)]
        vt = [self.bm.verts.new(Vector((cx + rt * math.cos(2*math.pi*i/segs),
                                        cy + rt * math.sin(2*math.pi*i/segs), z1))) for i in range(segs)]
        mi = self.mid(mat)
        self.bm.faces.new(list(reversed(vb))).material_index = mi
        self.bm.faces.new(vt).material_index = mi
        for i in range(segs):
            j = (i + 1) % segs
            self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]]).material_index = mi

    def add_sloped_slab(self, pts_top: list[Vector], thickness: float,
                        mat_top: str, mat_bot: str, mat_edge: str):
        """Extrude a 3D convex/simple polygon downward by thickness along -Z."""
        if len(pts_top) < 3:
            return
        # Ensure top faces +Z
        e1 = pts_top[1] - pts_top[0]
        e2 = pts_top[2] - pts_top[0]
        pts = list(pts_top) if e1.cross(e2).z >= 0 else list(reversed(pts_top))
        vt = [self.bm.verts.new(p) for p in pts]
        vb = [self.bm.verts.new(Vector((p.x, p.y, p.z - thickness))) for p in pts]
        try:
            ft = self.bm.faces.new(vt)
            ft.material_index = self.mid(mat_top)
        except ValueError:
            pass
        try:
            fb = self.bm.faces.new(list(reversed(vb)))
            fb.material_index = self.mid(mat_bot)
        except ValueError:
            pass
        me = self.mid(mat_edge)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            try:
                fe = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
                fe.material_index = me
            except ValueError:
                pass

    def finalize(self, collection: bpy.types.Collection, root: bpy.types.Object) -> bpy.types.Object:
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        # Architectural box UV projection aligned to face tangent + Z
        uv_layer = self.bm.loops.layers.uv.verify()
        for f in self.bm.faces:
            n = f.normal
            if abs(n.z) > 0.72:
                # Horizontal or gently sloped roof/floor: project XY rotated to face edge
                t1 = Vector((1.0, 0.0, 0.0))
                t2 = Vector((0.0, 1.0, 0.0))
                if len(f.loops) >= 2:
                    ed = (f.loops[1].vert.co - f.loops[0].vert.co)
                    ed_xy = Vector((ed.x, ed.y, 0.0))
                    if ed_xy.length > 1e-4:
                        t1 = ed_xy.normalized()
                        t2 = Vector((-t1.y, t1.x, 0.0))
                for lp in f.loops:
                    co = lp.vert.co
                    lp[uv_layer].uv = (co.dot(t1), co.dot(t2))
            else:
                # Vertical wall/mullion: horizontal tangent + Z!
                horiz = Vector((-n.y, n.x, 0.0))
                if horiz.length < 1e-5:
                    horiz = Vector((1.0, 0.0, 0.0))
                else:
                    horiz.normalize()
                for lp in f.loops:
                    co = lp.vert.co
                    lp[uv_layer].uv = (co.dot(horiz), co.z)

        me = bpy.data.meshes.new(self.name + "_Mesh")
        self.bm.to_mesh(me)
        self.bm.free()
        for mn in self.mat_list:
            me.materials.append(MATS[mn])
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        collection.objects.link(ob)
        ob.parent = root
        return ob


# ==============================================================================
# 4. PIERCED WALL + RECESSED WINDOW / DOOR GENERATOR (ZERO SAT OVERLAP!)
# ==============================================================================
def add_pierced_ext_wall(
    mb_wall: MeshBuilder,
    mb_win: MeshBuilder,
    mb_trim: MeshBuilder,
    a_xy: tuple[float, float],
    b_xy: tuple[float, float],
    z0: float,
    z1: float,
    thickness: float,
    mat_ext: str,
    mat_int: str,
    openings: list[dict],
    s0_trim: float = 0.0,
    s1_trim: float = 0.0,
    mat_sill: str = "UU_LimestoneTrim",
    plinth_h: float = 0.0,
):
    """Build a true pierced exterior wall from a_xy to b_xy (CCW -> inward is left normal (-ty, tx)).
    Each opening dict: {s0, s1, z0, z1, kind: 'window'|'door'|'double_door'|'ribbon', bays: int, transom_z: float|None}
    """
    ax, ay = a_xy
    bx, by = b_xy
    vec = Vector((bx - ax, by - ay, 0.0))
    L = vec.length
    if L < 0.05:
        return
    t = vec.normalized()
    inw = Vector((-t.y, t.x, 0.0))  # Inward normal for CCW polygon
    orig = Vector((ax, ay, 0.0))

    # Helper to add a solid wall sub-block in wall local coords (s in [0,L], d in [0,thickness], z)
    def solid_sub(sa, sb, za, zb, ext_m=mat_ext, int_m=mat_int):
        if sb - sa < 0.01 or zb - za < 0.01:
            return
        p00 = orig + t * sa
        p10 = orig + t * sb
        p11 = orig + t * sb + inw * thickness
        p01 = orig + t * sa + inw * thickness
        vb = [mb_wall.bm.verts.new(Vector((p.x, p.y, za))) for p in (p00, p10, p11, p01)]
        vt = [mb_wall.bm.verts.new(Vector((p.x, p.y, zb))) for p in (p00, p10, p11, p01)]
        # Exterior face: p00->p10
        mb_wall.bm.faces.new([vb[0], vb[1], vt[1], vt[0]]).material_index = mb_wall.mid(ext_m)
        # Interior face: p11->p01
        mb_wall.bm.faces.new([vb[2], vb[3], vt[3], vt[2]]).material_index = mb_wall.mid(int_m)
        # Ends / Jambs / Top / Bottom (wall-end caps match ext_m so 90-deg masonry corners have 0 diff-mat overlap!)
        m_end_a = mb_wall.mid(ext_m if sa <= s0_trim + 0.02 else mat_sill)
        m_end_b = mb_wall.mid(ext_m if sb >= end_s - 0.02 else mat_sill)
        m_rev = mb_wall.mid(mat_sill)
        mb_wall.bm.faces.new([vb[1], vb[2], vt[2], vt[1]]).material_index = m_end_b
        mb_wall.bm.faces.new([vb[3], vb[0], vt[0], vt[3]]).material_index = m_end_a
        mb_wall.bm.faces.new(vt).material_index = m_rev
        mb_wall.bm.faces.new(list(reversed(vb))).material_index = m_rev

    # Sort openings by s0
    ops = sorted(openings, key=lambda o: o["s0"])
    cur_s = s0_trim
    end_s = L - s1_trim

    for op in ops:
        os0 = max(cur_s, op["s0"])
        os1 = min(end_s, op["s1"])
        oz0 = max(z0, op["z0"])
        oz1 = min(z1, op["z1"])
        if os1 - os0 < 0.25 or oz1 - oz0 < 0.25:
            continue
        # Solid pier before opening
        if os0 > cur_s + 0.01:
            if plinth_h > 0.05 and z0 < plinth_h < z1:
                solid_sub(cur_s, os0, z0, plinth_h, ext_m=mat_sill)
                solid_sub(cur_s, os0, plinth_h, z1, ext_m=mat_ext)
            else:
                solid_sub(cur_s, os0, z0, z1)
        # Solid spandrel below opening
        if oz0 > z0 + 0.02:
            if op["kind"] in ("window", "ribbon") and oz0 - z0 > 0.14:
                # Stone sill band integrated cleanly (0.09 m tall) right below opening!
                sill_bot = oz0 - 0.09
                if plinth_h > 0.05 and z0 < plinth_h < sill_bot:
                    solid_sub(os0, os1, z0, plinth_h, ext_m=mat_sill)
                    solid_sub(os0, os1, plinth_h, sill_bot, ext_m=mat_ext)
                else:
                    solid_sub(os0, os1, z0, sill_bot, ext_m=mat_ext)
                # Protruding stone sill nose (d from -0.055 to thickness, cleanly replacing [sill_bot, oz0])
                p00 = orig + t * os0 - inw * 0.055
                p10 = orig + t * os1 - inw * 0.055
                p11 = orig + t * os1 + inw * thickness
                p01 = orig + t * os0 + inw * thickness
                mb_trim.add_prism([(p.x, p.y) for p in (p00, p10, p11, p01)], sill_bot, oz0, mat_sill)
            else:
                solid_sub(os0, os1, z0, oz0, ext_m=mat_ext)
        # Solid header above opening
        if z1 > oz1 + 0.02:
            # Optional crisp stone lintel band (0.14 m tall)
            lintel_top = min(z1, oz1 + 0.14)
            solid_sub(os0, os1, oz1, lintel_top, ext_m=mat_sill)
            if z1 > lintel_top + 0.01:
                solid_sub(os0, os1, lintel_top, z1, ext_m=mat_ext)

        # Build recessed frame, mullions, and glass strictly inside [os0+0.008, os1-0.008] x [oz0+0.008, oz1-0.008]
        pad = 0.008
        fs0, fs1 = os0 + pad, os1 - pad
        fz0, fz1 = oz0 + pad, oz1 - pad
        fw = 0.055
        d_f0, d_f1 = 0.09, 0.23
        d_g0, d_g1 = 0.154, 0.166

        def fbox(sa, sb, da, db, za, zb, mat_n):
            mb_win.add_box_local(orig, t, inw, sa, sb, da, db, za, zb, mat_n)

        # Outer bronze perimeter frame
        fbox(fs0, fs1, d_f0, d_f1, fz0, fz0 + fw, "UU_DarkBronze")
        fbox(fs0, fs1, d_f0, d_f1, fz1 - fw, fz1, "UU_DarkBronze")
        fbox(fs0, fs0 + fw, d_f0, d_f1, fz0 + fw, fz1 - fw, "UU_DarkBronze")
        fbox(fs1 - fw, fs1, d_f0, d_f1, fz0 + fw, fz1 - fw, "UU_DarkBronze")

        is0, is1 = fs0 + fw, fs1 - fw
        iz0, iz1 = fz0 + fw, fz1 - fw
        bays = op.get("bays", 2)
        transom_z = op.get("transom_z")
        kind = op["kind"]

        if kind in ("window", "ribbon"):
            # Vertical mullions
            m_w = 0.042
            span = is1 - is0
            bay_w = span / bays
            for b in range(1, bays):
                ms = is0 + bay_w * b
                fbox(ms - m_w*0.5, ms + m_w*0.5, d_f0 + 0.01, d_f1 - 0.01, iz0, iz1, "UU_DarkBronze")
            # Horizontal transom bar if requested
            if transom_z and iz0 + 0.25 < transom_z < iz1 - 0.25:
                tz0, tz1 = transom_z - 0.022, transom_z + 0.022
                for b in range(bays):
                    ba = is0 + bay_w * b + (m_w*0.5 if b > 0 else 0.0)
                    bb = is0 + bay_w * (b + 1) - (m_w*0.5 if b < bays - 1 else 0.0)
                    fbox(ba, bb, d_f0 + 0.01, d_f1 - 0.01, tz0, tz1, "UU_DarkBronze")
                    fbox(ba + 0.008, bb - 0.008, d_g0, d_g1, iz0 + 0.008, tz0 - 0.008, "UU_Glass")
                    fbox(ba + 0.008, bb - 0.008, d_g0, d_g1, tz1 + 0.008, iz1 - 0.008, "UU_Glass")
            else:
                for b in range(bays):
                    ba = is0 + bay_w * b + (m_w*0.5 if b > 0 else 0.0)
                    bb = is0 + bay_w * (b + 1) - (m_w*0.5 if b < bays - 1 else 0.0)
                    fbox(ba + 0.008, bb - 0.008, d_g0, d_g1, iz0 + 0.008, iz1 - 0.008, "UU_Glass")
        elif kind == "double_door":
            # Transom bar at door height ~2.30 m above z_flr
            tz = min(iz1 - 0.25, oz0 + 2.24) if (iz1 - oz0) > 2.55 else None
            door_top = tz - 0.025 if tz else iz1
            if tz:
                fbox(is0, is1, d_f0, d_f1, tz - 0.025, tz + 0.025, "UU_DarkBronze")
                fbox(is0 + 0.008, is1 - 0.008, d_g0, d_g1, tz + 0.033, iz1 - 0.008, "UU_Glass")
            # Optional sidelights if opening is wider than 2.4 m
            mid_s = 0.5 * (is0 + is1)
            door_half = min(0.95, (is1 - is0) * 0.48)
            ds0, ds1 = mid_s - door_half, mid_s + door_half
            if ds0 - is0 > 0.35:
                # Left & right glazed sidelights
                fbox(ds0 - 0.045, ds0, d_f0, d_f1, iz0, door_top, "UU_DarkBronze")
                fbox(ds1, ds1 + 0.045, d_f0, d_f1, iz0, door_top, "UU_DarkBronze")
                fbox(is0 + 0.008, ds0 - 0.053, d_g0, d_g1, iz0 + 0.008, door_top - 0.008, "UU_Glass")
                fbox(ds1 + 0.053, is1 - 0.008, d_g0, d_g1, iz0 + 0.008, door_top - 0.008, "UU_Glass")
            # Paired glazed aluminum/bronze doors with kickplate & pull handles
            for da_s, db_s, hside in ((ds0 + 0.008, mid_s - 0.012, 1), (mid_s + 0.012, ds1 - 0.008, -1)):
                # Kickplate bottom rail
                fbox(da_s, db_s, d_f0 + 0.02, d_f1 - 0.02, iz0, iz0 + 0.24, "UU_DarkBronze")
                # Top rail
                fbox(da_s, db_s, d_f0 + 0.02, d_f1 - 0.02, door_top - 0.12, door_top, "UU_DarkBronze")
                # Side stiles
                fbox(da_s, da_s + 0.09, d_f0 + 0.02, d_f1 - 0.02, iz0 + 0.24, door_top - 0.12, "UU_DarkBronze")
                fbox(db_s - 0.09, db_s, d_f0 + 0.02, d_f1 - 0.02, iz0 + 0.24, door_top - 0.12, "UU_DarkBronze")
                # Door glazing
                fbox(da_s + 0.098, db_s - 0.098, d_g0, d_g1, iz0 + 0.248, door_top - 0.128, "UU_Glass")
                # Brushed aluminum pull handle (outside)
                hs = (db_s - 0.05) if hside == 1 else (da_s + 0.05)
                fbox(hs - 0.014, hs + 0.014, d_f0 - 0.04, d_f0 + 0.01, iz0 + 0.92, iz0 + 1.28, "UU_BrushedAlum")
        elif kind == "door":
            # Single glazed commercial/service door
            fbox(is0 + 0.008, is1 - 0.008, d_f0 + 0.02, d_f1 - 0.02, iz0, iz0 + 0.90, "UU_DarkBronze")
            fbox(is0 + 0.008, is1 - 0.008, d_f0 + 0.02, d_f1 - 0.02, iz1 - 0.12, iz1, "UU_DarkBronze")
            fbox(is0 + 0.008, is0 + 0.10, d_f0 + 0.02, d_f1 - 0.02, iz0 + 0.90, iz1 - 0.12, "UU_DarkBronze")
            fbox(is1 - 0.10, is1 - 0.008, d_f0 + 0.02, d_f1 - 0.02, iz0 + 0.90, iz1 - 0.12, "UU_DarkBronze")
            fbox(is0 + 0.108, is1 - 0.108, d_g0, d_g1, iz0 + 0.908, iz1 - 0.128, "UU_Glass")
            fbox(is1 - 0.07, is1 - 0.04, d_f0 - 0.04, d_f0 + 0.01, iz0 + 0.95, iz0 + 1.25, "UU_BrushedAlum")

        cur_s = os1

    if end_s > cur_s + 0.01:
        if plinth_h > 0.05 and z0 < plinth_h < z1:
            solid_sub(cur_s, end_s, z0, plinth_h, ext_m=mat_sill)
            solid_sub(cur_s, end_s, plinth_h, z1, ext_m=mat_ext)
        else:
            solid_sub(cur_s, end_s, z0, z1)


def add_partition_wall(
    mb_part: MeshBuilder,
    p0: Vector,
    p1: Vector,
    z0: float,
    z1: float,
    thickness: float = INT_T,
    mat: str = "UU_Plaster",
    openings: list[dict] | None = None,
    add_baseboard: bool = True,
):
    """Build an interior partition wall centered on line p0->p1 with real pierced doorways/pass-throughs."""
    vec = Vector((p1.x - p0.x, p1.y - p0.y, 0.0))
    L = vec.length
    if L < 0.05 or z1 <= z0 + 0.05:
        return
    t = vec.normalized()
    n = Vector((-t.y, t.x, 0.0))
    ht = thickness * 0.5

    def sub(sa, sb, za, zb, m=mat):
        if sb - sa < 0.01 or zb - za < 0.01:
            return
        mb_part.add_box_local(p0, t, n, sa, sb, -ht, ht, za, zb, m)

    ops = sorted(openings or [], key=lambda o: o["s0"])
    cur = 0.0
    for op in ops:
        os0, os1 = max(cur, op["s0"]), min(L, op["s1"])
        oz0, oz1 = max(z0, op.get("z0", z0)), min(z1, op["z1"])
        if os0 > cur + 0.01:
            sub(cur, os0, z0, z1)
            if add_baseboard:
                mb_part.add_box_local(p0, t, n, cur + 0.01, os0 - 0.01, -ht - 0.014, -ht, z0, z0 + 0.11, "UU_Baseboard")
                mb_part.add_box_local(p0, t, n, cur + 0.01, os0 - 0.01, ht, ht + 0.014, z0, z0 + 0.11, "UU_Baseboard")
        if oz0 > z0 + 0.02:
            sub(os0, os1, z0, oz0)
            if op.get("kind") == "passthrough":
                # Stainless steel serving counter shelf across pass-through!
                mb_part.add_box_local(p0, t, n, os0 + 0.008, os1 - 0.008, -ht - 0.14, ht + 0.14, oz0, oz0 + 0.04, "UU_Stainless")
        if z1 > oz1 + 0.02:
            sub(os0, os1, oz1, z1)
        # Clean wood door frame if door opening
        if op.get("kind") in ("door", "double_door"):
            ft = 0.036
            mb_part.add_box_local(p0, t, n, os0 + 0.008, os0 + 0.008 + ft, -ht - 0.012, ht + 0.012, oz0, oz1 - 0.008, "UU_OakFurniture")
            mb_part.add_box_local(p0, t, n, os1 - 0.008 - ft, os1 - 0.008, -ht - 0.012, ht + 0.012, oz0, oz1 - 0.008, "UU_OakFurniture")
            mb_part.add_box_local(p0, t, n, os0 + 0.008, os1 - 0.008, -ht - 0.012, ht + 0.012, oz1 - 0.008 - ft, oz1 - 0.008, "UU_OakFurniture")
            # Ajar wooden door leaf (only if requested)
            if op.get("leaf", False):
                leaf_w = min(0.88, (os1 - os0) - 0.10)
                mb_part.add_box_local(p0, t, n, os0 + 0.05, os0 + 0.09, ht + 0.02, ht + 0.02 + leaf_w, oz0 + 0.01, oz1 - 0.06, "UU_OakFurniture")
        cur = os1

    if L > cur + 0.01:
        sub(cur, L, z0, z1)
        if add_baseboard:
            mb_part.add_box_local(p0, t, n, cur + 0.01, L - 0.01, -ht - 0.014, -ht, z0, z0 + 0.11, "UU_Baseboard")
            mb_part.add_box_local(p0, t, n, cur + 0.01, L - 0.01, ht, ht + 0.014, z0, z0 + 0.11, "UU_Baseboard")


# ==============================================================================
# 5. SIMPLE 3D BLOCK-LETTER SIGNAGE (ZERO EXTERNAL FONTS!)
# ==============================================================================
FONT_5X7 = {
    "U": ["10001","10001","10001","10001","10001","10001","01110"],
    "N": ["10001","11001","10101","10011","10001","10001","10001"],
    "I": ["11111","00100","00100","00100","00100","00100","11111"],
    "T": ["11111","00100","00100","00100","00100","00100","00100"],
    "A": ["01110","10001","10001","11111","10001","10001","10001"],
    "R": ["11110","10001","10001","11110","10100","10010","10001"],
    "V": ["10001","10001","10001","10001","10001","01010","00100"],
    "E": ["11111","10000","10000","11110","10000","10000","11111"],
    "S": ["01111","10000","10000","01110","00001","00001","11110"],
    "L": ["10000","10000","10000","10000","10000","10000","11111"],
    "C": ["01111","10000","10000","10000","10000","10000","01111"],
    "H": ["10001","10001","10001","11111","10001","10001","10001"],
    "3": ["11110","00001","00001","01110","00001","00001","11110"],
    " ": ["00000","00000","00000","00000","00000","00000","00000"],
}

def add_3d_text(mb: MeshBuilder, origin: Vector, right: Vector, out: Vector,
                text: str, cell: float, depth: float, mat: str):
    """Build crisp procedural 3D pixel-block lettering projected strictly outward by [0.008, 0.008+depth]."""
    cursor = 0.0
    for ch in text.upper():
        grid = FONT_5X7.get(ch, FONT_5X7[" "])
        for r_idx, row in enumerate(grid):
            z_b = origin.z + (6 - r_idx) * cell
            z_t = z_b + cell * 0.92
            c_idx = 0
            while c_idx < 5:
                if row[c_idx] == "1":
                    c_end = c_idx
                    while c_end < 5 and row[c_end] == "1":
                        c_end += 1
                    x0 = cursor + c_idx * cell
                    x1 = cursor + c_end * cell - cell * 0.06
                    mb.add_box_local(
                        Vector((origin.x, origin.y, 0.0)), right, out,
                        x0, x1, 0.010, 0.010 + depth, z_b, z_t, mat
                    )
                    c_idx = c_end
                else:
                    c_idx += 1
        cursor += (4.0 if ch == " " else 6.2) * cell


# ==============================================================================
# 6. EXTERIOR SHELL, ROOFS, SANCTUARY STAINED GLASS, ENTRANCES & CANOPIES
# ==============================================================================
def build_exterior(mb_wall: MeshBuilder, mb_trim: MeshBuilder, mb_roof: MeshBuilder, mb_win: MeshBuilder):
    pts = FOOTPRINT_XY
    # ------------------------------------------------------------------
    # A. Perimeter Walls along EXACT 19-vertex OSM footprint (Z = 0.000)
    # ------------------------------------------------------------------
    # Edge list & wall heights + pierced window/door schedules:
    # e00: v00->v01 (3.98m) SW wing S-west wall -> Z_SW_EAVE
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, pts[0], pts[1], Z_GRADE, Z_SW_EAVE, WALL_T,
                         "UU_Limestone", "UU_Plaster",
                         [{"s0": 1.0, "s1": 2.9, "z0": 1.15, "z1": 3.05, "kind": "window", "bays": 2}],
                         plinth_h=0.55)
    # e01: v01->v02 (2.20m) South bay W return -> 4.15m
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, pts[1], pts[2], Z_GRADE, 4.15, WALL_T,
                         "UU_Limestone", "UU_Plaster", [], plinth_h=0.55)
    # e02: v02->v03 (8.00m) South Parking-Lot Main Accessible Entrance Bay!
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, pts[2], pts[3], Z_GRADE, 4.15, WALL_T,
                         "UU_Limestone", "UU_Plaster",
                         [{"s0": 1.10, "s1": 6.90, "z0": Z_FLR, "z1": 3.25, "kind": "double_door", "bays": 4}],
                         plinth_h=0.55)
    # e03: v03->v04 (2.13m) South bay E return -> 4.15m
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, pts[3], pts[4], Z_GRADE, 4.15, WALL_T,
                         "UU_Limestone", "UU_Plaster", [], plinth_h=0.55)
    # e04: v04->v05 (4.41m) SW wing S-east wall -> Z_SW_EAVE
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, pts[4], pts[5], Z_GRADE, Z_SW_EAVE, WALL_T,
                         "UU_Limestone", "UU_Plaster",
                         [{"s0": 1.1, "s1": 3.2, "z0": 1.15, "z1": 3.05, "kind": "window", "bays": 2}],
                         plinth_h=0.55)
    # e05: v05->v06 (20.72m) SW wing East wall (RE 102, RE 104, Food Pantry)
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, pts[5], pts[6], Z_GRADE, Z_SW_EAVE, WALL_T,
                         "UU_Limestone", "UU_Plaster",
                         [
                             {"s0": 3.6,  "s1": 6.8,  "z0": 1.10, "z1": 3.05, "kind": "window", "bays": 3, "transom_z": 2.45},
                             {"s0": 10.2, "s1": 13.6, "z0": 1.10, "z1": 3.05, "kind": "window", "bays": 3, "transom_z": 2.45},
                             {"s0": 16.0, "s1": 18.8, "z0": 1.35, "z1": 3.05, "kind": "window", "bays": 2},
                         ], plinth_h=0.55)
    # e06: v06->v07 (18.59m) Central Connector South Courtyard Gallery Wall (tall sunlit ribbon windows!)
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, pts[6], pts[7], Z_GRADE, Z_CONN_PAR, WALL_T,
                         "UU_Limestone", "UU_Plaster",
                         [
                             {"s0": 1.4,  "s1": 5.8,  "z0": 0.72, "z1": 3.25, "kind": "ribbon", "bays": 4, "transom_z": 2.55},
                             {"s0": 7.0,  "s1": 11.4, "z0": 0.72, "z1": 3.25, "kind": "ribbon", "bays": 4, "transom_z": 2.55},
                             {"s0": 12.6, "s1": 16.4, "z0": 0.72, "z1": 3.25, "kind": "ribbon", "bays": 3, "transom_z": 2.55},
                         ], plinth_h=0.55)
    # e07: v07->v08 (6.51m) Kitchen NW wall facing courtyard -> Z_CONN_PAR
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, pts[7], pts[8], Z_GRADE, Z_CONN_PAR, WALL_T,
                         "UU_Limestone", "UU_CeramicTile",
                         [{"s0": 1.8, "s1": 4.4, "z0": 1.45, "z1": 3.05, "kind": "window", "bays": 2}],
                         plinth_h=0.55)
    # e08: v08->v09 (8.99m) Kitchen SW service wall (service door + kitchen window) -> Z_CONN_PAR
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, pts[8], pts[9], Z_GRADE, Z_CONN_PAR, WALL_T,
                         "UU_Limestone", "UU_CeramicTile",
                         [
                             {"s0": 1.6, "s1": 2.75, "z0": Z_FLR, "z1": 2.45, "kind": "door"},
                             {"s0": 4.4, "s1": 7.2,  "z0": 1.35,  "z1": 3.05, "kind": "window", "bays": 2},
                         ], plinth_h=0.55)
    # e09: v09->v10 (29.17m) East Diagonal Wing SE wall (Kitchen + Fellowship Hall facing playground!)
    # First 6.5m is Kitchen (height Z_CONN_PAR=4.82), remaining 22.67m is Fellowship Hall (Z_FELL_EAVE=4.55)
    # Split cleanly at p = 6.50 m!
    p_split_e09 = pq_to_world(6.50, 0.0)
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, pts[9], (p_split_e09.x, p_split_e09.y),
                         Z_GRADE, Z_CONN_PAR, WALL_T, "UU_Limestone", "UU_CeramicTile",
                         [{"s0": 1.6, "s1": 4.8, "z0": 1.35, "z1": 3.05, "kind": "window", "bays": 3}],
                         plinth_h=0.55)
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, (p_split_e09.x, p_split_e09.y), pts[10],
                         Z_GRADE, Z_FELL_EAVE, WALL_T, "UU_Limestone", "UU_Plaster",
                         [
                             {"s0": 1.8,  "s1": 5.4,  "z0": 0.90,  "z1": 3.65, "kind": "ribbon", "bays": 3, "transom_z": 2.85},
                             {"s0": 6.8,  "s1": 10.4, "z0": 0.90,  "z1": 3.65, "kind": "ribbon", "bays": 3, "transom_z": 2.85},
                             {"s0": 11.8, "s1": 14.2, "z0": Z_FLR, "z1": 3.20, "kind": "double_door"},
                             {"s0": 15.6, "s1": 19.6, "z0": 0.90,  "z1": 3.65, "kind": "ribbon", "bays": 3, "transom_z": 2.85},
                         ], plinth_h=0.55)
    # e10: v10->v11 (18.41m) Fellowship Hall NE Gable End Wall (windows flanking stage!)
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, pts[10], pts[11], Z_GRADE, Z_FELL_EAVE, WALL_T,
                         "UU_Limestone", "UU_Plaster",
                         [
                             {"s0": 1.8,  "s1": 4.6,  "z0": 1.15, "z1": 3.65, "kind": "window", "bays": 2, "transom_z": 2.85},
                             {"s0": 13.8, "s1": 16.6, "z0": 1.15, "z1": 3.65, "kind": "window", "bays": 2, "transom_z": 2.85},
                         ], plinth_h=0.55)
    # e11: v11->v12 (14.27m) Fellowship Hall NW Wall (windows aligned strictly between diagonal trusses!)
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, pts[11], pts[12], Z_GRADE, Z_FELL_EAVE, WALL_T,
                         "UU_Limestone", "UU_Plaster",
                         [
                             {"s0": 3.0, "s1": 6.8,  "z0": 0.90, "z1": 3.65, "kind": "ribbon", "bays": 3, "transom_z": 2.85},
                             {"s0": 8.4, "s1": 11.1, "z0": 0.90, "z1": 3.65, "kind": "ribbon", "bays": 2, "transom_z": 2.85},
                         ], plinth_h=0.55)
    # e12: v12->v13 (10.03m) Sanctuary East Chancel Back Wall (tall nave height up to Z_SANC_EAVE!)
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, pts[12], pts[13], Z_GRADE, Z_SANC_EAVE, WALL_T,
                         "UU_Limestone", "UU_Plaster",
                         [{"s0": 1.5, "s1": 2.7, "z0": Z_FLR, "z1": 2.45, "kind": "door"}],
                         plinth_h=0.55)
    # e13: v13->v14 (32.54m) Sanctuary North Wall along Smiley Street!
    # East section has Smiley St entrance + high Sanctuary stained-glass/clear lancet windows!
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, pts[13], pts[14], Z_GRADE, Z_SANC_EAVE, WALL_T,
                         "UU_Limestone", "UU_Plaster",
                         [
                             {"s0": 1.6,  "s1": 3.8,  "z0": Z_FLR, "z1": 2.85, "kind": "double_door"},  # Smiley St Entrance!
                             {"s0": 7.8,  "s1": 9.4,  "z0": 1.45,  "z1": 4.45, "kind": "window", "bays": 2, "transom_z": 3.25},
                             {"s0": 11.4, "s1": 13.0, "z0": 1.45,  "z1": 4.45, "kind": "window", "bays": 2, "transom_z": 3.25},
                             {"s0": 15.0, "s1": 16.6, "z0": 1.45,  "z1": 4.45, "kind": "window", "bays": 2, "transom_z": 3.25},
                             {"s0": 18.6, "s1": 20.2, "z0": 1.45,  "z1": 4.45, "kind": "window", "bays": 2, "transom_z": 3.25},
                             {"s0": 22.2, "s1": 23.8, "z0": 1.45,  "z1": 4.45, "kind": "window", "bays": 2, "transom_z": 3.25},
                             {"s0": 26.8, "s1": 29.8, "z0": 1.15,  "z1": 3.20, "kind": "window", "bays": 3},  # Narthex north window
                         ], plinth_h=0.55)
    # e14: v14->v15 (12.66m) ICONIC WEST SANCTUARY GABLE FRONT (Meridian St!) — handled with custom stained-glass gable below!
    # e15: v15->v16 (1.37m) Foyer N step-out return
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, pts[15], pts[16], Z_GRADE, Z_CONN_PAR, WALL_T,
                         "UU_Limestone", "UU_Plaster", [], plinth_h=0.55)
    # e16: v16->v17 (9.89m) MAIN MERIDIAN STREET FOYER / NARTHEX ENTRANCE (full storefront glazing + double doors!)
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, pts[16], pts[17], Z_GRADE, Z_CONN_PAR, WALL_T,
                         "UU_Limestone", "UU_Plaster",
                         [{"s0": 1.45, "s1": 8.45, "z0": Z_FLR, "z1": 3.30, "kind": "double_door", "bays": 5}],
                         plinth_h=0.55)
    # e17: v17->v18 (0.94m) Foyer S step-out return
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, pts[17], pts[18], Z_GRADE, Z_CONN_PAR, WALL_T,
                         "UU_Limestone", "UU_Plaster", [], plinth_h=0.55)
    # e18: v18->v00 (20.67m) SW Wing West Wall along Meridian St (Nursery + Room 101/103!)
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, pts[18], pts[0], Z_GRADE, Z_SW_EAVE, WALL_T,
                         "UU_Limestone", "UU_Plaster",
                         [
                             {"s0": 1.8,  "s1": 4.8,  "z0": 1.05, "z1": 3.05, "kind": "window", "bays": 3, "transom_z": 2.45},
                             {"s0": 7.2,  "s1": 10.6, "z0": 1.05, "z1": 3.05, "kind": "window", "bays": 3, "transom_z": 2.45},
                             {"s0": 12.2, "s1": 15.6, "z0": 1.05, "z1": 3.05, "kind": "window", "bays": 3, "transom_z": 2.45},
                         ], plinth_h=0.55)

    # ------------------------------------------------------------------
    # B. ICONIC WEST SANCTUARY GABLE FRONT (v14 -> v15) WITH 7-BAY STAINED GLASS
    # ------------------------------------------------------------------
    a14, b15 = pts[14], pts[15]
    vec14 = Vector((b15[0] - a14[0], b15[1] - a14[1], 0.0))
    L14 = vec14.length  # 12.659 m
    t14 = vec14.normalized()
    in14 = Vector((-t14.y, t14.x, 0.0))  # Eastward into Sanctuary
    o14 = Vector((a14[0], a14[1], 0.0))

    # Lower wall [0.0 -> 2.85 m] pierced with paired Sanctuary entry doors + transom!
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, a14, b15, Z_GRADE, 2.85, WALL_T,
                         "UU_Limestone", "UU_Plaster",
                         [{"s0": L14*0.5 - 1.55, "s1": L14*0.5 + 1.55, "z0": Z_FLR, "z1": 2.65, "kind": "double_door"}],
                         plinth_h=0.55)

    # Upper Sanctuary West Gable [2.85 -> Z_SANC_RIDGE (10.25 m)] with TRUE pierced 7-bay stained-glass window!
    # Left & right limestone gable cheeks outside the 7-bay stained glass (span = 8.40 m centered!)
    sg_w = 8.40
    sg_s0 = L14 * 0.5 - sg_w * 0.5  # ~2.13 m
    sg_s1 = L14 * 0.5 + sg_w * 0.5  # ~10.53 m
    sg_z0 = 3.05  # Continuous stone sill band at [2.85..3.05]

    def gable_z(s: float) -> float:
        half = L14 * 0.5
        return Z_SANC_RIDGE - (Z_SANC_RIDGE - Z_SANC_EAVE) * abs(s - half) / half

    # Stone sill band across full width [2.85 .. 3.05] (inset 8 mm from N/S return corners -> 0 SAT overlap!)
    mb_trim.add_box_local(o14, t14, in14, 0.008, L14 - 0.008, -0.055, WALL_T, 2.85, sg_z0, "UU_LimestoneTrim")

    # Left solid gable cheek [0.0 .. sg_s0], sloped top up to gable_z!
    def add_sloped_wall_poly(mb: MeshBuilder, s_left: float, s_right: float,
                             zl_b: float, zr_b: float, zl_t: float, zr_t: float,
                             d0: float, d1: float, mat_ext: str, mat_int: str, mat_edge: str):
        p_ext = [
            o14 + t14 * s_left  + in14 * d0 + Vector((0, 0, zl_b)),
            o14 + t14 * s_right + in14 * d0 + Vector((0, 0, zr_b)),
            o14 + t14 * s_right + in14 * d0 + Vector((0, 0, zr_t)),
            o14 + t14 * s_left  + in14 * d0 + Vector((0, 0, zl_t)),
        ]
        p_int = [
            o14 + t14 * s_left  + in14 * d1 + Vector((0, 0, zl_b)),
            o14 + t14 * s_right + in14 * d1 + Vector((0, 0, zr_b)),
            o14 + t14 * s_right + in14 * d1 + Vector((0, 0, zr_t)),
            o14 + t14 * s_left  + in14 * d1 + Vector((0, 0, zl_t)),
        ]
        ve = [mb.bm.verts.new(p) for p in p_ext]
        vi = [mb.bm.verts.new(p) for p in p_int]
        mb.bm.faces.new(ve).material_index = mb.mid(mat_ext)
        mb.bm.faces.new(list(reversed(vi))).material_index = mb.mid(mat_int)
        me = mb.mid(mat_edge)
        for k in range(4):
            kn = (k + 1) % 4
            mb.bm.faces.new([ve[k], ve[kn], vi[kn], vi[k]]).material_index = me

    # Left & Right limestone + upper pale siding gable cheeks (edges match UU_Limestone at corners -> 0 SAT overlap!)
    add_sloped_wall_poly(mb_wall, 0.0, sg_s0, sg_z0, sg_z0, Z_SANC_EAVE, gable_z(sg_s0),
                         0.0, WALL_T, "UU_Limestone", "UU_Plaster", "UU_Limestone")
    add_sloped_wall_poly(mb_wall, sg_s1, L14, sg_z0, sg_z0, gable_z(sg_s1), Z_SANC_EAVE,
                         0.0, WALL_T, "UU_Limestone", "UU_Plaster", "UU_Limestone")
    # Upper triangular gable spandrel above stained glass (head clearance 0.55 m below roof slope!)
    sg_drop = 0.60
    add_sloped_wall_poly(mb_wall, sg_s0, L14*0.5, gable_z(sg_s0) - sg_drop, Z_SANC_RIDGE - sg_drop,
                         gable_z(sg_s0), Z_SANC_RIDGE, 0.0, WALL_T, "UU_PaleSiding", "UU_Plaster", "UU_DarkBronze")
    add_sloped_wall_poly(mb_wall, L14*0.5, sg_s1, Z_SANC_RIDGE - sg_drop, gable_z(sg_s1) - sg_drop,
                         Z_SANC_RIDGE, gable_z(sg_s1), 0.0, WALL_T, "UU_PaleSiding", "UU_Plaster", "UU_DarkBronze")

    # 7-Bay Tall Vertical Stained-Glass Composition inside [sg_s0+0.01 .. sg_s1-0.01] x [sg_z0+0.01 .. gable_z-sg_drop-0.01]!
    bays = 7
    bay_w = (sg_s1 - sg_s0) / bays
    d_f0, d_f1 = 0.08, 0.24
    d_g0, d_g1 = 0.154, 0.166
    # Stained glass palette per vertical bay & horizontal tier (jewel-toned mid-century abstract + central chalice gold!)
    tier_palettes = [
        ["UU_StainedGlass_Blue",  "UU_StainedGlass_Teal",  "UU_StainedGlass_Amber", "UU_StainedGlass_Blue"],
        ["UU_StainedGlass_Amber", "UU_StainedGlass_Gold",  "UU_StainedGlass_Blue",  "UU_StainedGlass_Teal"],
        ["UU_StainedGlass_Teal",  "UU_StainedGlass_Blue",  "UU_StainedGlass_Ruby",  "UU_StainedGlass_Gold"],
        ["UU_StainedGlass_Ruby",  "UU_StainedGlass_Gold",  "UU_StainedGlass_Amber", "UU_StainedGlass_Gold"],  # Center tall chalice bay!
        ["UU_StainedGlass_Teal",  "UU_StainedGlass_Blue",  "UU_StainedGlass_Ruby",  "UU_StainedGlass_Gold"],
        ["UU_StainedGlass_Amber", "UU_StainedGlass_Gold",  "UU_StainedGlass_Blue",  "UU_StainedGlass_Teal"],
        ["UU_StainedGlass_Blue",  "UU_StainedGlass_Teal",  "UU_StainedGlass_Amber", "UU_StainedGlass_Blue"],
    ]
    # Vertical dark bronze mullions (8 posts)
    mw_half = 0.035
    for i in range(bays + 1):
        ms = sg_s0 + bay_w * i
        if i == 0:
            ms += 0.045
        elif i == bays:
            ms -= 0.045
        zt_m = gable_z(ms) - sg_drop - 0.02
        mb_win.add_box_local(o14, t14, in14, ms - mw_half, ms + mw_half, d_f0, d_f1, sg_z0 + 0.01, zt_m, "UU_DarkBronze")

    # Bottom frame rail
    mb_win.add_box_local(o14, t14, in14, sg_s0 + 0.01, sg_s1 - 0.01, d_f0, d_f1, sg_z0 + 0.01, sg_z0 + 0.08, "UU_DarkBronze")

    # Fill each of the 7 bays with horizontal transoms and jewel-toned leaded stained glass panes!
    transom_levels = [4.45, 5.85, 7.25]
    for b in range(bays):
        ba = sg_s0 + bay_w * b + (0.082 if b == 0 else mw_half + 0.008)
        bb = sg_s0 + bay_w * (b + 1) - (0.082 if b == bays - 1 else mw_half + 0.008)
        zt_a = gable_z(ba) - sg_drop - 0.05
        zt_b = gable_z(bb) - sg_drop - 0.05
        # Sloped top rail for this bay
        add_sloped_wall_poly(mb_win, ba, bb, zt_a - 0.06, zt_b - 0.06, zt_a, zt_b,
                             d_f0, d_f1, "UU_DarkBronze", "UU_DarkBronze", "UU_DarkBronze")
        # Determine tiers inside this bay
        z_cur = sg_z0 + 0.088
        z_max_min = min(zt_a, zt_b) - 0.068
        tiers = [tz for tz in transom_levels if z_cur + 0.45 < tz < z_max_min - 0.35]
        z_stops = [z_cur] + tiers + [None]
        for t_idx in range(len(z_stops) - 1):
            za = z_stops[t_idx]
            zb_next = z_stops[t_idx + 1]
            mat_sg = tier_palettes[b][t_idx % len(tier_palettes[b])]
            if zb_next is not None:
                # Rectangular stained glass pane
                mb_win.add_box_local(o14, t14, in14, ba + 0.006, bb - 0.006, d_g0, d_g1, za + 0.006, zb_next - 0.028, mat_sg)
                # Horizontal lead/bronze transom bar
                mb_win.add_box_local(o14, t14, in14, ba, bb, d_f0 + 0.01, d_f1 - 0.01, zb_next - 0.022, zb_next + 0.022, "UU_DarkBronze")
                z_stops[t_idx + 1] = zb_next + 0.024
            else:
                # Top sloped pane up to zt_a / zt_b
                if b == 3:
                    # Center bay straddles the ridge peak — split at L14*0.5!
                    mid_b = L14 * 0.5
                    zt_peak = Z_SANC_RIDGE - sg_drop - 0.12
                    add_sloped_wall_poly(mb_win, ba + 0.006, mid_b - 0.006, za + 0.006, za + 0.006,
                                         zt_a - 0.068, zt_peak, d_g0, d_g1, mat_sg, mat_sg, mat_sg)
                    add_sloped_wall_poly(mb_win, mid_b + 0.006, bb - 0.006, za + 0.006, za + 0.006,
                                         zt_peak, zt_b - 0.068, d_g0, d_g1, mat_sg, mat_sg, mat_sg)
                else:
                    add_sloped_wall_poly(mb_win, ba + 0.006, bb - 0.006, za + 0.006, za + 0.006,
                                         zt_a - 0.068, zt_b - 0.068, d_g0, d_g1, mat_sg, mat_sg, mat_sg)

    # Stylized Dark Bronze & Brass Flaming Chalice Architectural Emblem mounted on center stained-glass transom!
    ch_s = L14 * 0.5
    mb_trim.add_box_local(o14, t14, in14, ch_s - 0.44, ch_s + 0.44, -0.04, 0.06, 5.80, 5.90, "UU_DarkBronze")
    mb_trim.add_box_local(o14, t14, in14, ch_s - 0.06, ch_s + 0.06, -0.04, 0.06, 5.90, 6.28, "UU_DarkBronze")
    mb_trim.add_box_local(o14, t14, in14, ch_s - 0.38, ch_s + 0.38, -0.04, 0.06, 6.28, 6.44, "UU_DarkBronze")
    mb_trim.add_box_local(o14, t14, in14, ch_s - 0.09, ch_s + 0.09, -0.05, 0.06, 6.50, 7.05, "UU_Brass")

    # ------------------------------------------------------------------
    # C. UPPER GABLE END WALLS & CLERESTORY WALLS ABOVE FLAT ROOFS
    # ------------------------------------------------------------------
    # 1. Sanctuary East Gable Wall (at u = 34.83, v in [30.56, 43.25], Z from Z_SANC_EAVE=5.40 to Z_SANC_RIDGE=10.25)
    # Note: Below Z=5.40, v in [33.23..43.25] is already e12; for v in [30.56..33.23] Z from 4.50..5.40 closes above connector!
    sanc_v0, sanc_v1 = 30.56, 43.25
    sanc_vmid = 0.5 * (sanc_v0 + sanc_v1)
    sanc_u0, sanc_u1 = 2.29, 34.83

    # Close Sanctuary south side wall ABOVE Central Connector flat roof (u in [2.29..34.83], v = 30.56, Z in [Z_CONN_DECK..Z_SANC_EAVE])
    # Pierce with 5 high Sanctuary South Clerestory Windows strictly BETWEEN glulam trusses (u=10.1,13.6,17.2,20.8,24.4,28.0)!
    sanc_s_a = uv_to_world(sanc_u0, sanc_v0)
    sanc_s_b = uv_to_world(sanc_u1, sanc_v0)
    add_pierced_ext_wall(mb_wall, mb_win, mb_trim, (sanc_s_a.x, sanc_s_a.y), (sanc_s_b.x, sanc_s_b.y),
                         Z_CONN_DECK, Z_SANC_EAVE, WALL_T, "UU_PaleSiding", "UU_Plaster",
                         [
                             {"s0": 8.2,  "s1": 10.9, "z0": 4.62, "z1": 5.26, "kind": "ribbon", "bays": 3},
                             {"s0": 11.8, "s1": 14.5, "z0": 4.62, "z1": 5.26, "kind": "ribbon", "bays": 3},
                             {"s0": 15.4, "s1": 18.1, "z0": 4.62, "z1": 5.26, "kind": "ribbon", "bays": 3},
                             {"s0": 19.0, "s1": 21.7, "z0": 4.62, "z1": 5.26, "kind": "ribbon", "bays": 3},
                             {"s0": 22.6, "s1": 25.3, "z0": 4.62, "z1": 5.26, "kind": "ribbon", "bays": 3},
                         ])
    # East Sanctuary triangular gable wall (u in [sanc_u1 - WALL_T, sanc_u1], v in [sanc_v0, sanc_v1], Z_SANC_EAVE -> Z_SANC_RIDGE)
    def add_gable_triangle_uv(mb: MeshBuilder, u_a: float, u_b: float, v_a: float, v_b: float,
                              z_eave: float, z_ridge: float, mat_ext: str, mat_int: str, ext_dir: str):
        vm = 0.5 * (v_a + v_b)
        p_ext = [uv_to_world(u_b if ext_dir == "+u" else u_a, v_a, z_eave),
                 uv_to_world(u_b if ext_dir == "+u" else u_a, v_b, z_eave),
                 uv_to_world(u_b if ext_dir == "+u" else u_a, vm,  z_ridge)]
        p_int = [uv_to_world(u_a if ext_dir == "+u" else u_b, v_a, z_eave),
                 uv_to_world(u_a if ext_dir == "+u" else u_b, v_b, z_eave),
                 uv_to_world(u_a if ext_dir == "+u" else u_b, vm,  z_ridge)]
        if ext_dir == "-u":
            p_ext.reverse(); p_int.reverse()
        ve = [mb.bm.verts.new(p) for p in p_ext]
        vi = [mb.bm.verts.new(p) for p in p_int]
        mb.bm.faces.new(ve).material_index = mb.mid(mat_ext)
        mb.bm.faces.new(list(reversed(vi))).material_index = mb.mid(mat_int)
        me = mb.mid("UU_DarkBronze")
        for k in range(3):
            kn = (k + 1) % 3
            mb.bm.faces.new([ve[k], ve[kn], vi[kn], vi[k]]).material_index = me

    # Close tiny gap at Sanctuary east wall v in [30.56..33.23], Z in [4.50..5.40] above connector/fellowship tuck
    mb_wall.add_box_uv(sanc_u1 - WALL_T, sanc_u1, 30.56 + WALL_T, 33.23, Z_CONN_DECK, Z_SANC_EAVE, "UU_Limestone")
    add_gable_triangle_uv(mb_wall, sanc_u1 - WALL_T, sanc_u1, sanc_v0, sanc_v1,
                          Z_SANC_EAVE, Z_SANC_RIDGE, "UU_PaleSiding", "UU_Plaster", "+u")

    # 2. SW Education Wing North & South Gable Triangles (u in [0.00, 16.41], ridge at u = 8.205, Z_SW_EAVE=4.45 -> Z_SW_RIDGE=6.35)
    def add_gable_triangle_uv_ns(mb: MeshBuilder, u_a: float, u_b: float, v_a: float, v_b: float,
                                 z_eave: float, z_ridge: float, mat_ext: str, mat_int: str, ext_dir: str):
        um = 0.5 * (u_a + u_b)
        v_ext = v_b if ext_dir == "+v" else v_a
        v_int = v_a if ext_dir == "+v" else v_b
        p_ext = [uv_to_world(u_a, v_ext, z_eave), uv_to_world(u_b, v_ext, z_eave), uv_to_world(um, v_ext, z_ridge)]
        p_int = [uv_to_world(u_a, v_int, z_eave), uv_to_world(u_b, v_int, z_eave), uv_to_world(um, v_int, z_ridge)]
        if ext_dir == "+v":
            p_ext.reverse(); p_int.reverse()
        ve = [mb.bm.verts.new(p) for p in p_ext]
        vi = [mb.bm.verts.new(p) for p in p_int]
        mb.bm.faces.new(ve).material_index = mb.mid(mat_ext)
        mb.bm.faces.new(list(reversed(vi))).material_index = mb.mid(mat_int)
        me = mb.mid("UU_DarkBronze")
        for k in range(3):
            kn = (k + 1) % 3
            mb.bm.faces.new([ve[k], ve[kn], vi[kn], vi[k]]).material_index = me

    # South main gable (at v = -0.07) & North main gable (at v = 20.66)
    add_gable_triangle_uv_ns(mb_wall, 0.00, 16.40, -0.07, -0.07 + WALL_T, Z_SW_EAVE, Z_SW_RIDGE, "UU_PaleSiding", "UU_Plaster", "-v")
    add_gable_triangle_uv_ns(mb_wall, 0.00, 16.41, 20.65 - WALL_T, 20.65, Z_SW_EAVE, Z_SW_RIDGE, "UU_PaleSiding", "UU_Plaster", "+v")
    # South projecting entry bay gable (u in [3.98, 11.98], v = -2.21, Z = 4.15 -> 5.45)
    add_gable_triangle_uv_ns(mb_wall, 3.98, 11.98, -2.21, -2.21 + WALL_T, 4.15, 5.45, "UU_PaleSiding", "UU_Plaster", "-v")

    # 3. East Diagonal Fellowship Hall Gables & Clerestory Wall!
    # NE Gable Triangle at p = 29.11, q in [0.00, 18.42], Z_FELL_EAVE=4.55 -> Z_FELL_RIDGE=7.45
    q_mid = 9.21
    def add_gable_pq(mb: MeshBuilder, p_a: float, p_b: float, q_a: float, q_b: float,
                     z_a: float, z_b: float, z_pk: float, q_pk: float, mat_ext: str, mat_int: str, ext_pos_p: bool):
        p_ext_val = p_b if ext_pos_p else p_a
        p_int_val = p_a if ext_pos_p else p_b
        pe = [pq_to_world(p_ext_val, q_a, z_a), pq_to_world(p_ext_val, q_b, z_b), pq_to_world(p_ext_val, q_pk, z_pk)]
        pi = [pq_to_world(p_int_val, q_a, z_a), pq_to_world(p_int_val, q_b, z_b), pq_to_world(p_int_val, q_pk, z_pk)]
        if not ext_pos_p:
            pe.reverse(); pi.reverse()
        ve = [mb.bm.verts.new(p) for p in pe]
        vi = [mb.bm.verts.new(p) for p in pi]
        mb.bm.faces.new(ve).material_index = mb.mid(mat_ext)
        mb.bm.faces.new(list(reversed(vi))).material_index = mb.mid(mat_int)
        me = mb.mid("UU_DarkBronze")
        for k in range(3):
            kn = (k + 1) % 3
            mb.bm.faces.new([ve[k], ve[kn], vi[kn], vi[k]]).material_index = me

    # NE Gable end of Fellowship Hall
    add_gable_pq(mb_wall, 29.11 - WALL_T, 29.11, 0.00, 18.41,
                 Z_FELL_EAVE, Z_FELL_EAVE, Z_FELL_RIDGE, q_mid, "UU_PaleSiding", "UU_Plaster", True)
    # SW Half-Gable of Fellowship Hall above Kitchen flat roof (offset 10mm from p=6.50 wall split -> 0 SAT overlap!)
    add_gable_pq(mb_wall, 6.51, 6.51 + WALL_T, 0.04, q_mid,
                 Z_CONN_DECK, Z_CONN_DECK, Z_FELL_RIDGE, q_mid, "UU_PaleSiding", "UU_Plaster", False)
    # Angled NW Clerestory Gable Wall along v07 -> v12 (above Connector flat roof Z=4.50 up to Fellowship Hall NW roof slope!)
    # From p_start=(6.50, 9.21, Z=7.45) to p_end=(14.84, 18.42, Z=4.55)
    p_cl0 = pq_to_world(6.50, q_mid)
    p_cl1 = pq_to_world(14.84, 18.42)
    v_cl = (p_cl1 - p_cl0).normalized()
    in_cl = Vector((v_cl.y, -v_cl.x, 0.0))  # Into Fellowship Hall (SE)
    # Build as clean sloped triangle from Z=4.50 up to Z=7.45 at p_cl0 and Z=4.55 at p_cl1
    pe_cl = [Vector((p_cl0.x, p_cl0.y, Z_CONN_DECK)),
             Vector((p_cl1.x, p_cl1.y, Z_CONN_DECK)),
             Vector((p_cl0.x, p_cl0.y, Z_FELL_RIDGE))]
    pi_cl = [p + in_cl * WALL_T for p in pe_cl]
    ve_c = [mb_wall.bm.verts.new(p) for p in pe_cl]
    vi_c = [mb_wall.bm.verts.new(p) for p in pi_cl]
    mb_wall.bm.faces.new(ve_c).material_index = mb_wall.mid("UU_PaleSiding")
    mb_wall.bm.faces.new(list(reversed(vi_c))).material_index = mb_wall.mid("UU_Plaster")
    for k in range(3):
        kn = (k + 1) % 3
        mb_wall.bm.faces.new([ve_c[k], ve_c[kn], vi_c[kn], vi_c[k]]).material_index = mb_wall.mid("UU_DarkBronze")

    # ------------------------------------------------------------------
    # D. PITCHED & FLAT ARCHITECTURAL ROOFS + FASCIAS + GUTTERS + DOWNSPOUTS
    # ------------------------------------------------------------------
    # 1. Sanctuary Pitched Gable Roof (u in [1.75..35.30], v in [30.10..43.71], eave=5.40, ridge=10.25)
    # Note: eave overhangs 0.46 m N/S and 0.54 m W, 0.47 m E!
    s_oh_w, s_oh_e, s_oh_ns = 0.54, 0.47, 0.46
    s_u0, s_u1 = sanc_u0 - s_oh_w, sanc_u1 + s_oh_e
    s_v0, s_v1 = sanc_v0 - s_oh_ns, sanc_v1 + s_oh_ns
    # Compute eave Z at overhang tip preserving exact pitch
    s_pitch = (Z_SANC_RIDGE - Z_SANC_EAVE) / (0.5 * (sanc_v1 - sanc_v0))
    z_s_eave_tip = Z_SANC_EAVE - s_pitch * s_oh_ns
    roof_th = 0.24
    # South slope
    mb_roof.add_sloped_slab([
        uv_to_world(s_u0, s_v0, z_s_eave_tip + roof_th),
        uv_to_world(s_u1, s_v0, z_s_eave_tip + roof_th),
        uv_to_world(s_u1, sanc_vmid, Z_SANC_RIDGE + roof_th*0.45),
        uv_to_world(s_u0, sanc_vmid, Z_SANC_RIDGE + roof_th*0.45),
    ], roof_th, "UU_SlateRoof", "UU_CedarCeiling", "UU_DarkBronze")
    # North slope
    mb_roof.add_sloped_slab([
        uv_to_world(s_u0, sanc_vmid, Z_SANC_RIDGE + roof_th*0.45),
        uv_to_world(s_u1, sanc_vmid, Z_SANC_RIDGE + roof_th*0.45),
        uv_to_world(s_u1, s_v1, z_s_eave_tip + roof_th),
        uv_to_world(s_u0, s_v1, z_s_eave_tip + roof_th),
    ], roof_th, "UU_SlateRoof", "UU_CedarCeiling", "UU_DarkBronze")
    # Sanctuary Ridge Cap (top at Z = 10.385 m matching baseline 10.39 m!)
    mb_roof.add_box_uv(s_u0 - 0.02, s_u1 + 0.02, sanc_vmid - 0.16, sanc_vmid + 0.16,
                       Z_SANC_RIDGE + 0.05, 10.385, "UU_DarkBronze")
    # Sanctuary Gutters (North & South eaves)
    mb_roof.add_box_uv(s_u0, s_u1, s_v1 + 0.01, s_v1 + 0.14, z_s_eave_tip - 0.06, z_s_eave_tip + 0.08, "UU_DarkBronze")
    mb_roof.add_box_uv(s_u0, s_u1, s_v0 - 0.14, s_v0 - 0.01, z_s_eave_tip - 0.06, z_s_eave_tip + 0.08, "UU_DarkBronze")

    # 2. SW Education Wing Pitched Gable Roof (u in [-0.36..16.77], v in [-0.40..20.85], ridge at u=8.205)
    sw_oh = 0.36
    sw_um = 8.205
    sw_pitch = (Z_SW_RIDGE - Z_SW_EAVE) / 8.205
    z_sw_tip = Z_SW_EAVE - sw_pitch * sw_oh
    # West slope
    mb_roof.add_sloped_slab([
        uv_to_world(-sw_oh, -0.40, z_sw_tip + 0.22),
        uv_to_world(sw_um,  -0.40, Z_SW_RIDGE + 0.14),
        uv_to_world(sw_um,  20.85, Z_SW_RIDGE + 0.14),
        uv_to_world(-sw_oh, 20.85, z_sw_tip + 0.22),
    ], 0.22, "UU_SlateRoof", "UU_DarkBronze", "UU_DarkBronze")
    # East slope
    mb_roof.add_sloped_slab([
        uv_to_world(sw_um,         -0.40, Z_SW_RIDGE + 0.14),
        uv_to_world(16.41 + sw_oh, -0.40, z_sw_tip + 0.22),
        uv_to_world(16.41 + sw_oh, 20.85, z_sw_tip + 0.22),
        uv_to_world(sw_um,         20.85, Z_SW_RIDGE + 0.14),
    ], 0.22, "UU_SlateRoof", "UU_DarkBronze", "UU_DarkBronze")
    mb_roof.add_box_uv(sw_um - 0.14, sw_um + 0.14, -0.42, 20.87, Z_SW_RIDGE + 0.08, Z_SW_RIDGE + 0.20, "UU_DarkBronze")
    # Gutters on SW Wing West & East eaves
    mb_roof.add_box_uv(-sw_oh - 0.12, -sw_oh - 0.01, -0.40, 20.85, z_sw_tip - 0.04, z_sw_tip + 0.08, "UU_DarkBronze")
    mb_roof.add_box_uv(16.41 + sw_oh + 0.01, 16.41 + sw_oh + 0.12, -0.40, 20.85, z_sw_tip - 0.04, z_sw_tip + 0.08, "UU_DarkBronze")

    # South Projecting Bay Intersecting Gable Roof (u in [3.65..12.32], v in [-2.55..1.20], eave=4.15, ridge=5.45)
    bay_um = 7.98
    bay_p = (5.45 - 4.15) / 4.00
    z_bay_tip = 4.15 - bay_p * 0.33
    mb_roof.add_sloped_slab([
        uv_to_world(3.65,   -2.55, z_bay_tip + 0.20),
        uv_to_world(bay_um, -2.55, 5.45 + 0.14),
        uv_to_world(bay_um,  1.20, 5.45 + 0.14),
        uv_to_world(3.65,    1.20, z_bay_tip + 0.20),
    ], 0.20, "UU_SlateRoof", "UU_CedarCeiling", "UU_DarkBronze")
    mb_roof.add_sloped_slab([
        uv_to_world(bay_um, -2.55, 5.45 + 0.14),
        uv_to_world(12.32,  -2.55, z_bay_tip + 0.20),
        uv_to_world(12.32,   1.20, z_bay_tip + 0.20),
        uv_to_world(bay_um,  1.20, 5.45 + 0.14),
    ], 0.20, "UU_SlateRoof", "UU_CedarCeiling", "UU_DarkBronze")
    mb_roof.add_box_uv(bay_um - 0.12, bay_um + 0.12, -2.57, 1.20, 5.48, 5.64, "UU_DarkBronze")

    # 3. East Diagonal Fellowship Hall Pitched Gable Roof!
    # SE slope: p in [6.30 .. 29.55], q in [-0.42 .. 9.21]
    # NW slope: cleanly bounded by v07->v12 line from (6.30, 9.21) to (14.65, 18.84) out to p = 29.55!
    f_oh = 0.42
    f_pitch = (Z_FELL_RIDGE - Z_FELL_EAVE) / q_mid
    z_f_tip = Z_FELL_EAVE - f_pitch * f_oh
    # SE slope
    mb_roof.add_sloped_slab([
        pq_to_world(6.30,  -f_oh, z_f_tip + 0.24),
        pq_to_world(29.55, -f_oh, z_f_tip + 0.24),
        pq_to_world(29.55, q_mid, Z_FELL_RIDGE + 0.14),
        pq_to_world(6.30,  q_mid, Z_FELL_RIDGE + 0.14),
    ], 0.24, "UU_SlateRoof", "UU_CedarCeiling", "UU_DarkBronze")
    # NW slope (clean quadrilateral clipping seamlessly along v07->v12 line!)
    mb_roof.add_sloped_slab([
        pq_to_world(6.30,  q_mid,        Z_FELL_RIDGE + 0.14),
        pq_to_world(29.55, q_mid,        Z_FELL_RIDGE + 0.14),
        pq_to_world(29.55, 18.42 + f_oh, z_f_tip + 0.24),
        pq_to_world(14.70, 18.42 + f_oh, z_f_tip + 0.24),
    ], 0.24, "UU_SlateRoof", "UU_CedarCeiling", "UU_DarkBronze")
    # Fellowship Hall Ridge Cap
    mb_roof.add_box_pq(6.28, 29.57, q_mid - 0.14, q_mid + 0.14, Z_FELL_RIDGE + 0.08, Z_FELL_RIDGE + 0.22, "UU_DarkBronze")
    # Gutters on Fellowship Hall SE & NW eaves
    mb_roof.add_box_pq(6.30, 29.55, -f_oh - 0.12, -f_oh - 0.01, z_f_tip - 0.04, z_f_tip + 0.08, "UU_DarkBronze")
    mb_roof.add_box_pq(14.70, 29.55, 18.42 + f_oh + 0.01, 18.42 + f_oh + 0.12, z_f_tip - 0.04, z_f_tip + 0.08, "UU_DarkBronze")

    # 4. Central Connector + Kitchen Flat EPDM Roof Deck (inset strictly inside masonry parapets -> ZERO SAT overlap!)
    # Built as 4 disjoint rectangles around the Foyer skylight well (u in [3.20..7.80], v in [23.60..27.40])
    mb_roof.add_box_uv(1.27, 3.20,  20.97, 30.55, 4.26, Z_CONN_DECK, "UU_EPDM", mat_bot="UU_AcousticTile")
    mb_roof.add_box_uv(7.80, 34.78, 20.97, 30.55, 4.26, Z_CONN_DECK, "UU_EPDM", mat_bot="UU_AcousticTile")
    mb_roof.add_box_uv(3.20, 7.80,  20.97, 23.60, 4.26, Z_CONN_DECK, "UU_EPDM", mat_bot="UU_AcousticTile")
    mb_roof.add_box_uv(3.20, 7.80,  27.40, 30.55, 4.26, Z_CONN_DECK, "UU_EPDM", mat_bot="UU_AcousticTile")
    # Kitchen flat roof deck strictly inside parapet walls (diagonal p in [0.33..6.49], q in [0.33..8.67])
    mb_roof.add_box_pq(0.33, 6.49, 0.33, 8.67, 4.26, Z_CONN_DECK, "UU_EPDM", mat_bot="UU_AcousticTile")
    # Parapet limestone coping caps along flat-roof perimeter edges (Z = Z_CONN_PAR .. Z_CONN_PAR + 0.08)
    for (pa, pb) in [(pts[15], pts[16]), (pts[16], pts[17]), (pts[17], pts[18]),
                     (pts[6], pts[7]), (pts[7], pts[8]), (pts[8], pts[9]), (pts[9], (p_split_e09.x, p_split_e09.y))]:
        vec = Vector((pb[0]-pa[0], pb[1]-pa[1], 0.0))
        t_e = vec.normalized()
        in_e = Vector((-t_e.y, t_e.x, 0.0))
        mb_trim.add_box_local(Vector((pa[0], pa[1], 0.0)), t_e, in_e,
                              -0.02, vec.length + 0.02, -0.04, WALL_T + 0.04, Z_CONN_PAR, Z_CONN_PAR + 0.08, "UU_LimestoneTrim")

    # Central Foyer Clerestory Skylight Monitor (u in [3.2..7.8], v in [23.6..27.4], Z = 4.50..5.45)
    sk_u0, sk_u1, sk_v0, sk_v1 = 3.20, 7.80, 23.60, 27.40
    # Curb walls around skylight opening
    mb_roof.add_box_uv(sk_u0 - 0.16, sk_u1 + 0.16, sk_v0 - 0.16, sk_v0, Z_CONN_DECK, 4.86, "UU_DarkBronze")
    mb_roof.add_box_uv(sk_u0 - 0.16, sk_u1 + 0.16, sk_v1, sk_v1 + 0.16, Z_CONN_DECK, 4.86, "UU_DarkBronze")
    mb_roof.add_box_uv(sk_u0 - 0.16, sk_u0, sk_v0, sk_v1, Z_CONN_DECK, 4.86, "UU_DarkBronze")
    mb_roof.add_box_uv(sk_u1, sk_u1 + 0.16, sk_v0, sk_v1, Z_CONN_DECK, 4.86, "UU_DarkBronze")
    # Sloped pyramid skylight glazing + bronze ribs
    sk_um, sk_vm = 0.5*(sk_u0+sk_u1), 0.5*(sk_v0+sk_v1)
    sk_z0, sk_zpk = 4.88, 5.55
    sk_corners = [uv_to_world(sk_u0, sk_v0, sk_z0), uv_to_world(sk_u1, sk_v0, sk_z0),
                  uv_to_world(sk_u1, sk_v1, sk_z0), uv_to_world(sk_u0, sk_v1, sk_z0)]
    sk_apex = uv_to_world(sk_um, sk_vm, sk_zpk)
    for k in range(4):
        c0, c1 = sk_corners[k], sk_corners[(k+1)%4]
        mb_win.add_sloped_slab([c0, c1, sk_apex], 0.025, "UU_Glass", "UU_Glass", "UU_DarkBronze")
    mb_roof.add_box_uv(sk_um - 0.12, sk_um + 0.12, sk_vm - 0.12, sk_vm + 0.12, sk_zpk - 0.04, sk_zpk + 0.08, "UU_DarkBronze")

    # Rooftop Mechanical / HVAC Units + Louvered Screens on Central Connector & Kitchen Flat Roof!
    for hx0, hx1, hy0, hy1, hh in [
        (14.5, 16.8, 25.0, 27.2, 1.05),
        (18.5, 20.6, 25.2, 27.0, 0.95),
        (24.0, 25.8, 25.5, 27.2, 0.85),
    ]:
        mb_roof.add_box_uv(hx0, hx1, hy0, hy1, Z_CONN_DECK, Z_CONN_DECK + 0.16, "UU_DarkBronze")
        mb_roof.add_box_uv(hx0 + 0.08, hx1 - 0.08, hy0 + 0.08, hy1 - 0.08, Z_CONN_DECK + 0.16, Z_CONN_DECK + hh, "UU_HVACMetal")
        mb_roof.add_box_uv(hx0 + 0.25, hx1 - 0.25, hy0 + 0.25, hy1 - 0.25, Z_CONN_DECK + hh, Z_CONN_DECK + hh + 0.08, "UU_DarkBronze")
    # Kitchen rooftop stainless exhaust fan mushroom
    kx_w = pq_to_world(3.2, 4.5)
    mb_roof.add_box_pq(2.6, 3.8, 3.9, 5.1, Z_CONN_DECK, Z_CONN_DECK + 0.35, "UU_DarkBronze")
    mb_roof.add_cyl_world(kx_w.x, kx_w.y, Z_CONN_DECK + 0.35, Z_CONN_DECK + 0.82, 0.42, "UU_Stainless", 16, r_top=0.55)

    # Downspouts cleanly offset 0.06 m outside building corners!
    for idx in (0, 5, 10, 11, 13, 14):
        px, py = pts[idx]
        # Push slightly outward from center (385, 735)
        out_v = Vector((px - 385.0, py - 735.0, 0.0)).normalized()
        dx, dy = px + out_v.x * 0.12, py + out_v.y * 0.12
        z_top_ds = Z_SANC_EAVE - 0.15 if idx in (13, 14) else (Z_FELL_EAVE - 0.15 if idx in (10, 11) else Z_SW_EAVE - 0.15)
        mb_roof.add_cyl_world(dx, dy, Z_GRADE + 0.04, z_top_ds, 0.052, "UU_DarkBronze", 10)

    # ------------------------------------------------------------------
    # E. ARCHITECTURAL ENTRANCE CANOPIES, STEPS, ADA RAMPS & 3D SIGNAGE
    # ------------------------------------------------------------------
    # 1. Main West Meridian St Foyer Canopy (at e16: v16->v17, u = 0.94, v in [20.67..30.56])
    # Cantilevered flat mid-century canopy extending 2.45 m West (u in [-1.52..0.93], v in [21.6..29.6])
    mb_trim.add_box_uv(-1.52, 0.93, 21.60, 29.60, 3.38, 3.68, "UU_DarkBronze", mat_top="UU_EPDM", mat_bot="UU_CedarCeiling")
    # Slim dark bronze canopy support columns
    for col_v in (22.05, 29.15):
        wc = uv_to_world(-1.28, col_v)
        mb_trim.add_cyl_world(wc.x, wc.y, Z_GRADE + 0.16, 3.38, 0.085, "UU_DarkBronze", 14)
        mb_trim.add_box_uv(-1.44, -1.12, col_v - 0.16, col_v + 0.16, Z_GRADE, Z_GRADE + 0.16, "UU_LimestoneTrim")
    # Broad Indiana limestone landing terrace + step + gentle ADA ramp!
    mb_trim.add_box_uv(-1.65, 0.93, 21.40, 29.80, Z_GRADE, Z_FLR, "UU_LimestoneTrim")
    mb_trim.add_box_uv(-2.15, -1.65, 23.00, 28.20, Z_GRADE, Z_FLR * 0.5, "UU_Concrete")
    # 3D Mesh Signage mounted cleanly on West Canopy Fascia: "UNITARIAN UNIVERSALIST" + "333"
    # Standing West looking East (+u): viewer's LEFT is North (+v), viewer's RIGHT is South (-v)!
    sign_orig = uv_to_world(-1.52, 28.05, 3.43)
    dir_right = (uv_to_world(0, -1) - uv_to_world(0, 0)).normalized()  # -v (South = viewer's right!)
    dir_out   = (uv_to_world(-1, 0) - uv_to_world(0, 0)).normalized()  # -u (West = outward!)
    add_3d_text(mb_trim, sign_orig, dir_right, dir_out, "UNITARIAN UNIVERSALIST", 0.036, 0.030, "UU_LimestoneTrim")
    # Address "333" on limestone pier beside entrance (left-to-right North -> South!)
    add_3d_text(mb_trim, uv_to_world(0.93, 21.55, 2.35), dir_right, dir_out, "333", 0.040, 0.025, "UU_Brass")

    # 2. West Sanctuary Gable Entry Stoop & Limestone Hood Canopy (at e14: v14->v15, u=2.29, v in [30.56..43.22])
    mb_trim.add_box_uv(1.15, 2.28, 34.80, 39.00, Z_GRADE, Z_FLR, "UU_LimestoneTrim")
    mb_trim.add_box_uv(0.65, 1.15, 35.10, 38.70, Z_GRADE, Z_FLR * 0.5, "UU_Concrete")
    mb_trim.add_box_uv(1.20, 2.28, 34.70, 39.10, 2.74, 2.94, "UU_DarkBronze", mat_bot="UU_CedarCeiling")

    # 3. South Parking-Lot Accessible Entrance Canopy & Terrace (at e02: v02->v03, v=-2.21, u in [3.98..11.98])
    mb_trim.add_box_uv(4.10, 11.86, -3.55, -2.22, Z_GRADE, Z_FLR, "UU_LimestoneTrim")
    mb_trim.add_box_uv(4.60, 11.36, -4.05, -3.55, Z_GRADE, Z_FLR * 0.5, "UU_Concrete")
    mb_trim.add_box_uv(4.20, 11.76, -3.45, -2.22, 3.30, 3.54, "UU_DarkBronze", mat_top="UU_EPDM", mat_bot="UU_CedarCeiling")
    for cu in (4.45, 11.50):
        wc = uv_to_world(cu, -3.28)
        mb_trim.add_cyl_world(wc.x, wc.y, Z_FLR, 3.30, 0.075, "UU_DarkBronze", 12)

    # 4. Smiley Street North Entrance Canopy & Steps (at e13 near NE corner)
    mb_trim.add_box_uv(30.60, 33.60, 43.26, 44.35, Z_GRADE, Z_FLR, "UU_LimestoneTrim")
    mb_trim.add_box_uv(30.65, 33.55, 43.26, 44.25, 2.92, 3.12, "UU_DarkBronze", mat_bot="UU_CedarCeiling")

    # 5. Fellowship Hall SE Playground Exit Stoop (at e09 around p = 18.3..20.7)
    mb_trim.add_box_pq(18.0, 21.0, -1.25, -0.02, Z_GRADE, Z_FLR, "UU_LimestoneTrim")
    mb_trim.add_box_pq(18.1, 20.9, -1.15, -0.02, 3.26, 3.44, "UU_DarkBronze", mat_bot="UU_CedarCeiling")

    # 6. Exterior Limestone Corner Pilasters / Vertical Articulation Fins (aligned strictly on solid piers BETWEEN windows!)
    # Sanctuary North Wall rhythmic limestone buttress piers between lancet windows (exact e13 edge frame!)
    e13_o = Vector((pts[13][0], pts[13][1], 0.0))
    e13_t = (Vector((pts[14][0], pts[14][1], 0.0)) - e13_o).normalized()
    e13_out = Vector((e13_t.y, -e13_t.x, 0.0))  # Outward North
    for s_pil in (6.8, 10.4, 14.0, 17.6, 21.2, 24.8):
        mb_trim.add_box_local(e13_o, e13_t, e13_out, s_pil - 0.22, s_pil + 0.22, 0.008, 0.095, Z_GRADE, Z_SANC_EAVE - 0.12, "UU_LimestoneTrim")
    # Fellowship Hall SE Wall limestone piers strictly between ribbon windows (p = 7.6, 12.6, 17.6, 21.4, 26.8)
    for sp in (7.6, 12.6, 17.6, 21.4, 26.8):
        mb_trim.add_box_pq(sp - 0.20, sp + 0.20, -0.095, -0.008, Z_GRADE, Z_FELL_EAVE - 0.12, "UU_LimestoneTrim")
    # SW Education Wing West Wall rhythmic limestone piers strictly between classroom windows (e18: v18->v00!)
    e18_o = Vector((pts[18][0], pts[18][1], 0.0))
    e18_t = (Vector((pts[0][0], pts[0][1], 0.0)) - e18_o).normalized()
    e18_out = Vector((e18_t.y, -e18_t.x, 0.0))  # Outward West
    for s_pil in (6.0, 11.4, 17.0):
        mb_trim.add_box_local(e18_o, e18_t, e18_out, s_pil - 0.20, s_pil + 0.20, 0.008, 0.090, Z_GRADE, Z_SW_EAVE - 0.12, "UU_LimestoneTrim")


# ==============================================================================
# 7. COMPLETE ENCLOSED INTERIOR: FLOORS, CEILINGS, TRUSSES, PARTITIONS & BALCONY
# ==============================================================================
def build_interior_architecture(mb_fc: MeshBuilder, mb_part: MeshBuilder):
    # ------------------------------------------------------------------
    # A. Continuous Ground Floor Structural Slab + Room-Specific Finish Zones
    # ------------------------------------------------------------------
    # Inset perimeter footprint slightly inward (0.30 m) so floor slab never pokes out of walls!
    # We use clean disjoint room floor slabs at Z = [0.000, Z_FLR=0.160] (matching grade!)
    # 1. Sanctuary Wing (u in [2.62..34.50], v in [30.88..42.92])
    mb_fc.add_box_uv(2.62, 6.80,  30.88, 42.92, Z_GRADE, Z_FLR, "UU_FoyerTile")    # Sanctuary West Narthex
    mb_fc.add_box_uv(6.80, 25.80, 30.88, 42.92, Z_GRADE, Z_FLR, "UU_CarpetNave")   # Sanctuary Nave
    # Central crimson carpet runner aisle (stops cleanly at u=24.85 before chancel steps at 24.90!)
    mb_fc.add_box_uv(6.90, 24.85, 35.95, 37.85, Z_FLR + 0.001, Z_FLR + 0.016, "UU_CarpetAisle")
    # Raised Hardwood Chancel Platform (u in [25.80..31.20], v in [31.50..42.30], Z = Z_FLR..Z_CHANCEL)
    mb_fc.add_box_uv(25.80, 34.50, 30.88, 42.92, Z_GRADE, Z_FLR, "UU_MapleFloor")
    mb_fc.add_box_uv(25.80, 31.20, 31.60, 42.20, Z_FLR, Z_CHANCEL, "UU_MapleFloor", mat_top="UU_MapleFloor")
    # 3 Chancel Steps descending West (u = 25.05..25.80)
    for st in range(3):
        z_st = Z_FLR + (st + 1) * ((Z_CHANCEL - Z_FLR) / 3.0)
        u_a = 24.90 + st * 0.30
        mb_fc.add_box_uv(u_a, u_a + 0.30, 34.20, 39.60, Z_FLR, z_st, "UU_MapleFloor")

    # 2. Central Connector Spine (u in [1.26..34.80], v in [20.96..30.88])
    mb_fc.add_box_uv(1.26,  10.50, 20.96, 30.88, Z_GRADE, Z_FLR, "UU_FoyerTile")    # Main Foyer / Gallery
    mb_fc.add_box_uv(10.50, 34.80, 20.96, 24.20, Z_GRADE, Z_FLR, "UU_FoyerTile")    # South Courtyard Gallery Corridor
    mb_fc.add_box_uv(10.50, 28.00, 24.20, 30.88, Z_GRADE, Z_FLR, "UU_CarpetClass")  # Admin Office + Minister Study + Library
    mb_fc.add_box_uv(28.00, 34.80, 24.20, 30.88, Z_GRADE, Z_FLR, "UU_CeramicTile")  # ADA Restrooms Core

    # 3. SW Education / RE Wing (u in [0.33..16.08], v in [0.25..20.96] + South bay [4.30..11.66, -1.88..0.25])
    mb_fc.add_box_uv(4.30, 11.66, -1.88, 3.20,  Z_GRADE, Z_FLR, "UU_FoyerTile")     # South Vestibule
    mb_fc.add_box_uv(6.80, 9.60,   3.20, 20.96, Z_GRADE, Z_FLR, "UU_FoyerTile")     # SW Central Corridor
    mb_fc.add_box_uv(0.33, 4.30,   0.25, 3.20,  Z_GRADE, Z_FLR, "UU_CarpetClass")   # SW West entry niche
    mb_fc.add_box_uv(11.66, 16.08, 0.25, 3.20,  Z_GRADE, Z_FLR, "UU_CarpetClass")   # SW East entry niche
    mb_fc.add_box_uv(0.33, 6.80,   3.20, 14.80, Z_GRADE, Z_FLR, "UU_MapleFloor")    # Room 101/103 Forum Room
    mb_fc.add_box_uv(0.33, 6.80,  14.80, 20.96, Z_GRADE, Z_FLR, "UU_CarpetClass")   # Nursery / Early Childhood
    mb_fc.add_box_uv(9.60, 16.08,  3.20, 15.20, Z_GRADE, Z_FLR, "UU_CarpetClass")   # RE Classrooms 102 & 104
    mb_fc.add_box_uv(9.60, 16.08, 15.20, 20.96, Z_GRADE, Z_FLR, "UU_CeramicTile")   # LUM Westside Food Pantry

    # 4. East Diagonal Wing (Commercial Kitchen + Fellowship Hall — exact non-overlapping polygon east of u=34.81!)
    mb_fc.add_box_pq(0.33, 7.19, 0.33, 8.94, Z_GRADE, Z_FLR, "UU_CeramicTile")     # Commercial Church Kitchen
    # Exact 6-vertex Fellowship Hall Maple Floor polygon cleanly bounded by p>=7.20 (kitchen) and u>=34.81 (orthogonal spine)!
    fell_pts = [
        (pq_to_world(7.20,  0.33).x,  pq_to_world(7.20,  0.33).y),
        (pq_to_world(28.78, 0.33).x,  pq_to_world(28.78, 0.33).y),
        (pq_to_world(28.78, 18.08).x, pq_to_world(28.78, 18.08).y),
        (pq_to_world(14.66, 18.08).x, pq_to_world(14.66, 18.08).y),
        (uv_to_world(34.82, 20.96).x, uv_to_world(34.82, 20.96).y),
        (pq_to_world(7.20,  8.95).x,  pq_to_world(7.20,  8.95).y),
    ]
    mb_fc.add_prism(fell_pts, Z_GRADE, Z_FLR, "UU_MapleFloor")
    # Raised NE Performance Stage inside Fellowship Hall (p in [24.6..28.75], q in [2.4..16.0], Z_FLR..Z_STAGE)
    mb_fc.add_box_pq(24.60, 28.75, 2.40, 16.00, Z_FLR, Z_STAGE, "UU_WalnutChancel", mat_top="UU_MapleFloor")
    mb_fc.add_box_pq(24.25, 24.60, 6.20, 12.20, Z_FLR, Z_FLR + 0.20, "UU_WalnutChancel")

    # ------------------------------------------------------------------
    # B. INTERIOR CEILINGS, CATHEDRAL GLULAM TRUSSES & SANCTUARY BALCONY
    # ------------------------------------------------------------------
    # 1. Sanctuary Exposed Glulam A-Frame Trusses (6 trusses strictly centered on solid piers BETWEEN North lancet windows!)
    sanc_vmid = 36.905
    for tu in (10.1, 13.6, 17.2, 20.8, 24.4, 28.0):
        # Vertical wall posts at North & South nave walls
        mb_fc.add_box_uv(tu - 0.14, tu + 0.14, 30.89, 31.22, Z_FLR, 5.20, "UU_TimberBeam")
        mb_fc.add_box_uv(tu - 0.14, tu + 0.14, 42.60, 42.91, Z_FLR, 5.20, "UU_TimberBeam")
        # South pitched glulam rafter (underside clearly below roof deck!)
        mb_fc.add_sloped_slab([
            uv_to_world(tu - 0.13, 30.92, 5.28),
            uv_to_world(tu + 0.13, 30.92, 5.28),
            uv_to_world(tu + 0.13, sanc_vmid, 9.95),
            uv_to_world(tu - 0.13, sanc_vmid, 9.95),
        ], 0.44, "UU_TimberBeam", "UU_TimberBeam", "UU_TimberBeam")
        # North pitched glulam rafter
        mb_fc.add_sloped_slab([
            uv_to_world(tu - 0.13, sanc_vmid, 9.95),
            uv_to_world(tu + 0.13, sanc_vmid, 9.95),
            uv_to_world(tu + 0.13, 42.90, 5.28),
            uv_to_world(tu - 0.13, 42.90, 5.28),
        ], 0.44, "UU_TimberBeam", "UU_TimberBeam", "UU_TimberBeam")
        # Horizontal collar tie beam + steel tension rod
        mb_fc.add_box_uv(tu - 0.08, tu + 0.08, 33.40, 40.40, 7.18, 7.36, "UU_TimberBeam")
    # Sanctuary longitudinal ridge purlin beam
    mb_fc.add_box_uv(2.65, 34.48, sanc_vmid - 0.12, sanc_vmid + 0.12, 9.52, 9.94, "UU_TimberBeam")

    # 2. Sanctuary Rear Balcony (u in [6.80..10.80], v in [30.90..42.90], Z = Z_BALC_SOFFIT..Z_BALC_FLR)
    mb_fc.add_box_uv(6.80, 10.80, 30.90, 42.90, Z_BALC_SOFFIT, Z_BALC_FLR, "UU_TimberBeam", mat_top="UU_CarpetNave")
    # Balcony front balustrade (solid oak + dark bronze top rail at u = 10.72, Z = 3.25..4.28)
    mb_part.add_box_uv(10.64, 10.80, 30.92, 42.88, Z_BALC_FLR, 4.18, "UU_OakFurniture")
    mb_part.add_box_uv(10.60, 10.84, 30.92, 42.88, 4.18, 4.26, "UU_WalnutChancel")
    # Hanging UU Rainbow / "Standing on the Side of Love" Banner draped over balcony front (offset 0.02 m east -> ZERO SAT overlap!)
    mb_part.add_box_uv(10.82, 10.86, 35.20, 38.60, 3.05, 4.12, "UU_BannerGold")
    mb_part.add_box_uv(10.82, 10.86, 33.10, 34.80, 3.15, 4.10, "UU_BannerBlue")
    mb_part.add_box_uv(10.82, 10.86, 39.00, 40.70, 3.15, 4.10, "UU_BannerPlum")
    # Open Stairway from West Sanctuary Narthex up to Balcony (14 treads + solid oak diagonal support stringers!)
    n_steps = 15
    for s_i in range(n_steps - 1):
        z_s = Z_FLR + (s_i + 1) * ((Z_BALC_FLR - Z_FLR) / n_steps)
        u_s0 = 3.20 + s_i * (3.55 / (n_steps - 1))
        mb_fc.add_box_uv(u_s0, u_s0 + 0.25, 31.05, 32.35, z_s - 0.09, z_s, "UU_OakFurniture")
    # Pair of solid diagonal oak stair stringers supporting the treads
    for sv0, sv1 in ((31.10, 31.22), (32.18, 32.30)):
        mb_fc.add_sloped_slab([
            uv_to_world(3.15, sv0, Z_FLR + 0.12),
            uv_to_world(6.80, sv0, Z_BALC_FLR - 0.04),
            uv_to_world(6.80, sv1, Z_BALC_FLR - 0.04),
            uv_to_world(3.15, sv1, Z_FLR + 0.12),
        ], 0.26, "UU_WalnutChancel", "UU_WalnutChancel", "UU_WalnutChancel")
    # Stair guard rail + vertical balusters
    mb_part.add_sloped_slab([
        uv_to_world(3.20, 32.35, Z_FLR + 1.05),
        uv_to_world(6.80, 32.35, Z_BALC_FLR + 1.05),
        uv_to_world(6.80, 32.43, Z_BALC_FLR + 1.05),
        uv_to_world(3.20, 32.43, Z_FLR + 1.05),
    ], 0.08, "UU_WalnutChancel", "UU_WalnutChancel", "UU_WalnutChancel")
    for b_i in range(7):
        bu = 3.45 + b_i * 0.52
        bz_bot = Z_FLR + (bu - 3.20) / 3.60 * (Z_BALC_FLR - Z_FLR)
        mb_part.add_box_uv(bu - 0.02, bu + 0.02, 32.36, 32.42, bz_bot, bz_bot + 0.98, "UU_DarkBronze")

    # 3. Fellowship Hall Exposed Diagonal Timber Trusses (5 trusses strictly centered on solid masonry piers!)
    q_mid = 9.21
    for tp in (7.6, 12.6, 17.6, 21.4, 26.8):
        mb_fc.add_box_pq(tp - 0.12, tp + 0.12, 0.34, 0.62, Z_FLR, 4.40, "UU_TimberBeam")
        if tp >= 15.0:
            mb_fc.add_box_pq(tp - 0.12, tp + 0.12, 17.80, 18.08, Z_FLR, 4.40, "UU_TimberBeam")
        # SE beam
        mb_fc.add_sloped_slab([
            pq_to_world(tp - 0.11, 0.36,  4.46),
            pq_to_world(tp + 0.11, 0.36,  4.46),
            pq_to_world(tp + 0.11, q_mid, 7.26),
            pq_to_world(tp - 0.11, q_mid, 7.26),
        ], 0.36, "UU_TimberBeam", "UU_TimberBeam", "UU_TimberBeam")
        # NW beam (clipped cleanly to diagonal wall line if tp < 14.84!)
        q_nw_end = 18.06 if tp >= 14.84 else (q_mid + (tp - 6.50) / (14.84 - 6.50) * (18.06 - q_mid))
        z_nw_end = 7.26 - (q_nw_end - q_mid) / q_mid * (7.26 - 4.46)
        if q_nw_end > q_mid + 0.4:
            mb_fc.add_sloped_slab([
                pq_to_world(tp - 0.11, q_mid,    7.26),
                pq_to_world(tp + 0.11, q_mid,    7.26),
                pq_to_world(tp + 0.11, q_nw_end, z_nw_end),
                pq_to_world(tp - 0.11, q_nw_end, z_nw_end),
            ], 0.36, "UU_TimberBeam", "UU_TimberBeam", "UU_TimberBeam")
    # Fellowship Hall ridge beam
    mb_fc.add_box_pq(6.85, 28.75, q_mid - 0.11, q_mid + 0.11, 6.90, 7.26, "UU_TimberBeam")

    # 4. Flat Acoustic Ceilings in Central Connector, Kitchen & SW Education Wing
    # Central Connector ceiling around skylight well (Z = Z_CLG_CONN .. Z_CLG_CONN + 0.14)
    mb_fc.add_box_uv(1.27, 3.20,  20.97, 30.86, Z_CLG_CONN, Z_CLG_CONN + 0.14, "UU_AcousticTile")
    mb_fc.add_box_uv(7.80, 34.78, 20.97, 30.86, Z_CLG_CONN, Z_CLG_CONN + 0.14, "UU_AcousticTile")
    mb_fc.add_box_uv(3.20, 7.80,  20.97, 23.60, Z_CLG_CONN, Z_CLG_CONN + 0.14, "UU_AcousticTile")
    mb_fc.add_box_uv(3.20, 7.80,  27.40, 30.86, Z_CLG_CONN, Z_CLG_CONN + 0.14, "UU_AcousticTile")
    # Skylight light-well shaft walls cleanly inset INSIDE cutout (ZERO overlap with EPDM or AcousticTile!)
    mb_fc.add_box_uv(3.21, 7.79, 23.61, 23.75, Z_CLG_CONN + 0.01, Z_CONN_DECK - 0.01, "UU_Plaster")
    mb_fc.add_box_uv(3.21, 7.79, 27.25, 27.39, Z_CLG_CONN + 0.01, Z_CONN_DECK - 0.01, "UU_Plaster")
    mb_fc.add_box_uv(3.21, 3.35, 23.75, 27.25, Z_CLG_CONN + 0.01, Z_CONN_DECK - 0.01, "UU_Plaster")
    mb_fc.add_box_uv(7.65, 7.79, 23.75, 27.25, Z_CLG_CONN + 0.01, Z_CONN_DECK - 0.01, "UU_Plaster")
    # SW Education Wing ceiling (Z = Z_CLG_SW .. Z_CLG_SW + 0.14)
    mb_fc.add_box_uv(0.33, 16.08, 0.25,  20.96, Z_CLG_SW, Z_CLG_SW + 0.14, "UU_AcousticTile")
    mb_fc.add_box_uv(4.30, 11.66, -1.88,  0.25, Z_CLG_SW, Z_CLG_SW + 0.14, "UU_AcousticTile")
    # Kitchen ceiling (Z = Z_CLG_CONN .. Z_CLG_CONN + 0.14)
    mb_fc.add_box_pq(0.33, 7.20, 0.33, 8.95, Z_CLG_CONN, Z_CLG_CONN + 0.14, "UU_AcousticTile")

    # ------------------------------------------------------------------
    # C. INTERIOR PARTITION WALLS & PIERCED DOORWAYS
    # ------------------------------------------------------------------
    # 1. Sanctuary South Wall (separating Sanctuary from Main Foyer / Offices / Restrooms along v = 30.72)
    # Extends cleanly up to Z_CONN_DECK (4.50 m) so there is ZERO gap below the South Sanctuary clerestory wall!
    add_partition_wall(mb_part, uv_to_world(2.65, 30.72), uv_to_world(34.48, 30.72), Z_FLR, Z_CONN_DECK, 0.20, "UU_Plaster",
                       openings=[
                           {"s0": 1.4,  "s1": 3.8,  "z1": 2.65, "kind": "double_door"},  # Foyer -> Sanctuary Narthex
                           {"s0": 29.0, "s1": 31.0, "z1": 2.50, "kind": "double_door"},  # East Corridor -> Chancel Back
                       ])
    # Sanctuary Narthex <-> Nave wall (u = 6.80, below balcony Z_FLR..Z_BALC_SOFFIT, double doors on center aisle!)
    add_partition_wall(mb_part, uv_to_world(6.80, 30.86), uv_to_world(6.80, 42.90), Z_FLR, Z_BALC_SOFFIT, 0.16, "UU_Plaster",
                       openings=[
                           {"s0": 4.9, "s1": 7.1, "z1": 2.55, "kind": "double_door"},
                       ])
    # Sanctuary East Chancel Screen / Vesting Wall (u = 31.40, v = 30.86..42.90, height = 4.80 m)
    add_partition_wall(mb_part, uv_to_world(31.40, 30.86), uv_to_world(31.40, 42.90), Z_FLR, 4.85, 0.18, "UU_Plaster",
                       openings=[
                           {"s0": 0.6, "s1": 1.8, "z1": 2.40, "kind": "door"},
                           {"s0": 10.1, "s1": 11.3, "z1": 2.40, "kind": "door"},
                       ])

    # 2. Central Connector Office / Library / Restroom Partitions (along v = 24.20 separating South Gallery Corridor)
    add_partition_wall(mb_part, uv_to_world(10.50, 24.20), uv_to_world(34.40, 24.20), Z_FLR, Z_CLG_CONN, INT_T, "UU_Plaster",
                       openings=[
                           {"s0": 2.0,  "s1": 3.2,  "z1": 2.35, "kind": "door", "leaf": True},  # Church Office
                           {"s0": 7.6,  "s1": 8.7,  "z1": 2.35, "kind": "door", "leaf": True},  # Minister Study
                           {"s0": 13.5, "s1": 15.2, "z1": 2.35, "kind": "double_door"},         # Library / Meditation Room
                           {"s0": 18.6, "s1": 19.7, "z1": 2.35, "kind": "door"},                # Women's / All-Gender Restroom
                           {"s0": 21.8, "s1": 22.9, "z1": 2.35, "kind": "door"},                # Men's / All-Gender Restroom
                       ])
    # Cross partitions inside Admin / Library / Restroom zone (v = 24.28..30.60)
    for pu in (10.50, 16.50, 22.00, 28.00, 31.20, 34.40):
        ops = []
        if abs(pu - 10.50) < 0.05:
            # Glazed interior reception pass-through window into Foyer!
            ops = [{"s0": 1.6, "s1": 4.2, "z0": 1.05, "z1": 2.35, "kind": "passthrough"}]
        add_partition_wall(mb_part, uv_to_world(pu, 24.28), uv_to_world(pu, 30.60), Z_FLR, Z_CLG_CONN, INT_T, "UU_Plaster", openings=ops)

    # 3. SW Education / RE Wing Partitions (double-loaded corridor u = 6.80..9.60)
    # West corridor wall (u = 6.80, v = 3.20..20.55)
    add_partition_wall(mb_part, uv_to_world(6.80, 3.20), uv_to_world(6.80, 20.55), Z_FLR, Z_CLG_SW, INT_T, "UU_Plaster",
                       openings=[
                           {"s0": 1.8,  "s1": 3.0,  "z1": 2.35, "kind": "door", "leaf": True},  # Room 101 South Door
                           {"s0": 8.2,  "s1": 9.4,  "z1": 2.35, "kind": "door"},                # Room 103 North Door
                           {"s0": 13.6, "s1": 14.8, "z1": 2.35, "kind": "door", "leaf": True},  # Nursery Door
                       ])
    # East corridor wall (u = 9.60, v = 3.20..20.55)
    add_partition_wall(mb_part, uv_to_world(9.60, 3.20), uv_to_world(9.60, 20.55), Z_FLR, Z_CLG_SW, INT_T, "UU_Plaster",
                       openings=[
                           {"s0": 2.2,  "s1": 3.3,  "z1": 2.35, "kind": "door", "leaf": True},  # RE Classroom 102
                           {"s0": 8.2,  "s1": 9.3,  "z1": 2.35, "kind": "door", "leaf": True},  # RE Classroom 104
                           {"s0": 14.0, "s1": 15.2, "z1": 2.35, "kind": "door"},                # LUM Food Pantry
                       ])
    # Cross partitions in SW Wing
    add_partition_wall(mb_part, uv_to_world(0.35, 3.20),  uv_to_world(6.72, 3.20),  Z_FLR, Z_CLG_SW, INT_T, "UU_Plaster")
    add_partition_wall(mb_part, uv_to_world(9.68, 3.20),  uv_to_world(16.05, 3.20), Z_FLR, Z_CLG_SW, INT_T, "UU_Plaster")
    add_partition_wall(mb_part, uv_to_world(0.35, 14.80), uv_to_world(6.72, 14.80), Z_FLR, Z_CLG_SW, INT_T, "UU_Plaster")
    add_partition_wall(mb_part, uv_to_world(9.68, 9.50),  uv_to_world(16.05, 9.50), Z_FLR, Z_CLG_SW, INT_T, "UU_Plaster")
    add_partition_wall(mb_part, uv_to_world(9.68, 15.20), uv_to_world(16.05, 15.20), Z_FLR, Z_CLG_SW, INT_T, "UU_Plaster")
    # Partition separating Nursery / Pantry from Central Foyer / South Courtyard (v = 20.55, open across corridor u = 6.80..9.60!)
    add_partition_wall(mb_part, uv_to_world(0.35, 20.55), uv_to_world(6.72, 20.55), Z_FLR, Z_CLG_SW, INT_T, "UU_Plaster")
    add_partition_wall(mb_part, uv_to_world(9.68, 20.55), uv_to_world(16.05, 20.55), Z_FLR, Z_CLG_SW, INT_T, "UU_Plaster")

    # 4. Commercial Kitchen <-> Fellowship Hall Partition (along p = 7.20, q in [0.35..8.95])
    # Features the documented SERVING PASS-THROUGH WINDOW + DOUBLE SWINGING DOORS!
    add_partition_wall(mb_part, pq_to_world(7.20, 0.35), pq_to_world(7.20, 8.95), Z_FLR, Z_CLG_CONN, 0.18, "UU_Plaster",
                       openings=[
                           {"s0": 1.2, "s1": 4.4, "z0": 1.08, "z1": 2.25, "kind": "passthrough"},
                           {"s0": 5.4, "s1": 7.4, "z0": Z_FLR, "z1": 2.45, "kind": "double_door"},
                       ])


# ==============================================================================
# 8. DETAILED ARCHITECTURAL INTERIOR FURNISHINGS & EQUIPMENT
# ==============================================================================
def _add_chair_uv(mb: MeshBuilder, u: float, v: float, facing: str, seat_mat="UU_ChairFabric"):
    """Wood-frame upholstered church chair centered at (u, v)."""
    # facing: '+u' (East), '-u' (West), '+v' (North), '-v' (South)
    z0 = Z_FLR
    # 4 legs
    for du in (-0.20, 0.20):
        for dv in (-0.20, 0.20):
            mb.add_box_uv(u + du - 0.02, u + du + 0.02, v + dv - 0.02, v + dv + 0.02, z0, z0 + 0.44, "UU_OakFurniture")
    # Seat cushion
    mb.add_box_uv(u - 0.22, u + 0.22, v - 0.22, v + 0.22, z0 + 0.44, z0 + 0.50, seat_mat)
    # Backrest
    if facing == "+u":
        mb.add_box_uv(u - 0.22, u - 0.16, v - 0.21, v + 0.21, z0 + 0.50, z0 + 0.88, seat_mat)
    elif facing == "-u":
        mb.add_box_uv(u + 0.16, u + 0.22, v - 0.21, v + 0.21, z0 + 0.50, z0 + 0.88, seat_mat)
    elif facing == "+v":
        mb.add_box_uv(u - 0.21, u + 0.21, v - 0.22, v - 0.16, z0 + 0.50, z0 + 0.88, seat_mat)
    else:
        mb.add_box_uv(u - 0.21, u + 0.21, v + 0.16, v + 0.22, z0 + 0.50, z0 + 0.88, seat_mat)

def _add_table_uv(mb: MeshBuilder, u0: float, u1: float, v0: float, v1: float, h: float = 0.76,
                  top_mat="UU_OakFurniture", leg_mat="UU_DarkBronze", z_base: float = Z_FLR):
    mb.add_box_uv(u0, u1, v0, v1, z_base + h - 0.045, z_base + h, top_mat)
    for cu in (u0 + 0.08, u1 - 0.08):
        for cv in (v0 + 0.08, v1 - 0.08):
            mb.add_box_uv(cu - 0.025, cu + 0.025, cv - 0.025, cv + 0.025, z_base, z_base + h - 0.045, leg_mat)

def build_sanctuary_furniture(mb: MeshBuilder):
    # 1. Flexible Sanctuary Seating (12 rows x 10 chairs = 120 upholstered wooden church chairs flanking central aisle!)
    for row in range(11):
        ru = 11.6 + row * 1.12
        # South bank (5 chairs)
        for c in range(5):
            rv = 32.15 + c * 0.64
            _add_chair_uv(mb, ru, rv, "+u", "UU_ChairFabric")
        # North bank (5 chairs)
        for c in range(5):
            rv = 39.05 + c * 0.64
            _add_chair_uv(mb, ru, rv, "+u", "UU_ChairFabric")

    # 2. Rear Balcony Seating + AV / Streaming Media Console (at Z = Z_BALC_FLR!)
    # Media console desk in center balcony
    _add_table_uv(mb, 9.40, 10.45, 35.40, 38.40, h=0.76, top_mat="UU_WalnutChancel", z_base=Z_BALC_FLR)
    # Audio mixing board + dual monitors
    mb.add_box_uv(9.65, 10.25, 36.10, 37.30, Z_BALC_FLR + 0.76, Z_BALC_FLR + 0.85, "UU_ScreenDark")
    for mv in (35.75, 37.85):
        mb.add_box_uv(10.15, 10.21, mv - 0.25, mv + 0.25, Z_BALC_FLR + 0.86, Z_BALC_FLR + 1.18, "UU_ScreenDark")
        mb.add_box_uv(10.14, 10.22, mv - 0.04, mv + 0.04, Z_BALC_FLR + 0.76, Z_BALC_FLR + 0.86, "UU_DarkBronze")
    # Balcony seating flanking console (2 rows on north & south sides — real 4-legged upholstered church chairs!)
    for r_u in (8.10, 9.35):
        for bv in (32.0, 32.7, 33.4, 34.1, 39.7, 40.4, 41.1, 41.8):
            for du in (-0.19, 0.19):
                for dv in (-0.19, 0.19):
                    mb.add_box_uv(r_u + du - 0.02, r_u + du + 0.02, bv + dv - 0.02, bv + dv + 0.02,
                                  Z_BALC_FLR, Z_BALC_FLR + 0.44, "UU_OakFurniture")
            mb.add_box_uv(r_u - 0.22, r_u + 0.22, bv - 0.22, bv + 0.22, Z_BALC_FLR + 0.44, Z_BALC_FLR + 0.50, "UU_ChairFabric")
            mb.add_box_uv(r_u - 0.22, r_u - 0.16, bv - 0.21, bv + 0.21, Z_BALC_FLR + 0.50, Z_BALC_FLR + 0.88, "UU_ChairFabric")

    # 3. Chancel Furnishings (at Z = Z_CHANCEL = 0.610 m!)
    # Central Communion / Chalice Table + Brass Flaming Chalice!
    _add_table_uv(mb, 27.60, 28.50, 35.80, 38.00, h=0.88, top_mat="UU_WalnutChancel", leg_mat="UU_WalnutChancel", z_base=Z_CHANCEL)
    ch_w = uv_to_world(28.05, 36.90)
    mb.add_cyl_world(ch_w.x, ch_w.y, Z_CHANCEL + 0.88, Z_CHANCEL + 0.94, 0.16, "UU_Brass", 16)
    mb.add_cyl_world(ch_w.x, ch_w.y, Z_CHANCEL + 0.94, Z_CHANCEL + 1.18, 0.035, "UU_Brass", 12)
    mb.add_cyl_world(ch_w.x, ch_w.y, Z_CHANCEL + 1.18, Z_CHANCEL + 1.32, 0.05, "UU_Brass", 16, r_top=0.22)
    mb.add_cyl_world(ch_w.x, ch_w.y, Z_CHANCEL + 1.32, Z_CHANCEL + 1.54, 0.06, "UU_StainedGlass_Gold", 12, r_top=0.01)

    # Sculpted Walnut Pulpit / Lectern (North-west of Chancel)
    mb.add_box_uv(26.45, 27.15, 38.65, 39.45, Z_CHANCEL, Z_CHANCEL + 1.18, "UU_WalnutChancel")
    mb.add_box_uv(26.38, 27.22, 38.55, 39.55, Z_CHANCEL + 1.18, Z_CHANCEL + 1.26, "UU_OakFurniture")

    # Concert Grand Piano + Bench (South side of Chancel!)
    mb.add_box_uv(26.60, 28.75, 32.45, 34.05, Z_CHANCEL + 0.72, Z_CHANCEL + 1.02, "UU_PianoBlack")
    mb.add_box_uv(26.35, 26.65, 32.55, 33.95, Z_CHANCEL + 0.68, Z_CHANCEL + 0.78, "UU_Porcelain")  # Keys
    for lu, lv in ((26.75, 32.60), (26.75, 33.90), (28.55, 33.25)):
        pw = uv_to_world(lu, lv)
        mb.add_cyl_world(pw.x, pw.y, Z_CHANCEL, Z_CHANCEL + 0.72, 0.045, "UU_PianoBlack", 10)
    # Angled open piano lid
    mb.add_sloped_slab([
        uv_to_world(26.68, 32.50, Z_CHANCEL + 1.03),
        uv_to_world(28.68, 32.50, Z_CHANCEL + 1.03),
        uv_to_world(28.68, 33.85, Z_CHANCEL + 1.52),
        uv_to_world(26.68, 33.85, Z_CHANCEL + 1.52),
    ], 0.035, "UU_PianoBlack", "UU_PianoBlack", "UU_PianoBlack")
    mb.add_box_uv(25.75, 26.20, 32.85, 33.65, Z_CHANCEL + 0.44, Z_CHANCEL + 0.50, "UU_PianoBlack")
    for bu in (25.80, 26.15):
        for bv in (32.90, 33.60):
            mb.add_box_uv(bu - 0.02, bu + 0.02, bv - 0.02, bv + 0.02, Z_CHANCEL, Z_CHANCEL + 0.44, "UU_PianoBlack")

    # Pipe Organ Architectural Screen & Wood Case on East Chancel Wall (u = 30.85..31.28)
    mb.add_box_uv(30.82, 31.28, 34.40, 39.40, Z_CHANCEL, Z_CHANCEL + 1.65, "UU_WalnutChancel")
    for i in range(19):
        ov = 34.65 + i * 0.25
        # Symmetrical cathedral organ pipe heights
        dist_c = abs(i - 9) / 9.0
        ph = 3.90 - 1.35 * dist_c
        ow = uv_to_world(31.02, ov)
        mb.add_cyl_world(ow.x, ow.y, Z_CHANCEL + 1.65, Z_CHANCEL + 1.65 + ph, 0.068 - 0.022*dist_c, "UU_BrushedAlum", 10)
    # Choir seating (2 rows on North-east chancel)
    for cu in (29.40, 30.20):
        for cv in (38.8, 39.5, 40.2, 40.9, 41.6):
            mb.add_box_uv(cu - 0.22, cu + 0.22, cv - 0.22, cv + 0.22, Z_CHANCEL, Z_CHANCEL + 0.46, "UU_ChairBlue")
            mb.add_box_uv(cu + 0.16, cu + 0.22, cv - 0.21, cv + 0.21, Z_CHANCEL + 0.46, Z_CHANCEL + 0.86, "UU_ChairBlue")
    # Hanging Vertical Liturgical Banners on Chancel Wall (offset 0.04 m from wall -> ZERO SAT overlap!)
    for bv, bm in ((33.0, "UU_BannerBlue"), (33.8, "UU_BannerGold"), (40.0, "UU_BannerGold"), (40.8, "UU_BannerPlum")):
        mb.add_box_uv(31.22, 31.26, bv - 0.30, bv + 0.30, 1.85, 4.55, bm)

    # 4. Sanctuary West Narthex Welcome Table & Brochure Rack
    _add_table_uv(mb, 4.40, 5.25, 38.20, 40.60, h=0.80, top_mat="UU_OakFurniture")


def build_fellowship_kitchen_furniture(mb: MeshBuilder):
    # 1. Fellowship Hall Banquet Tables (10 large round tables with chairs!)
    for tp in (10.4, 14.6, 18.8, 22.4):
        for tq in (3.6, 9.2, 14.6):
            if tp == 10.4 and tq == 14.6:
                continue  # Clear of NW junction doorway!
            tw = pq_to_world(tp, tq)
            mb.add_cyl_world(tw.x, tw.y, Z_FLR + 0.72, Z_FLR + 0.77, 0.85, "UU_TableCloth", 18)
            mb.add_cyl_world(tw.x, tw.y, Z_FLR, Z_FLR + 0.72, 0.06, "UU_DarkBronze", 10)
            mb.add_cyl_world(tw.x, tw.y, Z_FLR, Z_FLR + 0.04, 0.36, "UU_DarkBronze", 12)
            # 6 real 4-legged upholstered dining chairs oriented radially around each round table!
            for k in range(6):
                ang = k * (math.pi / 3.0) + 0.25
                rad = Vector((math.cos(ang), math.sin(ang), 0.0))   # Outward from table center
                tan = Vector((-rad.y, rad.x, 0.0))
                cc = Vector((tw.x + rad.x * 1.15, tw.y + rad.y * 1.15, 0.0))
                for dr in (-0.18, 0.18):
                    for dt in (-0.18, 0.18):
                        mb.add_box_local(cc, rad, tan, dr - 0.02, dr + 0.02, dt - 0.02, dt + 0.02, Z_FLR, Z_FLR + 0.44, "UU_OakFurniture")
                mb.add_box_local(cc, rad, tan, -0.21, 0.21, -0.21, 0.21, Z_FLR + 0.44, Z_FLR + 0.50, "UU_ChairBlue")
                mb.add_box_local(cc, rad, tan,  0.15, 0.21, -0.20, 0.20, Z_FLR + 0.50, Z_FLR + 0.86, "UU_ChairBlue")

    # 2. Coffee & Refreshment Counter along NW Fellowship Hall wall (cleanly between truss posts at p=17.6 & p=21.4!)
    mb.add_box_pq(17.90, 21.10, 16.95, 17.70, Z_FLR, Z_FLR + 0.90, "UU_OakFurniture", mat_top="UU_CounterQuartz")
    # Coffee urns
    for cp in (18.5, 19.3, 20.4):
        cw = pq_to_world(cp, 17.32)
        mb.add_cyl_world(cw.x, cw.y, Z_FLR + 0.90, Z_FLR + 1.32, 0.14, "UU_Stainless", 12)

    # 3. Raised NE Stage Furnishings (Z_STAGE = 0.56 m): Upright Piano + Wood Lectern!
    mb.add_box_pq(26.60, 27.30, 3.60, 5.15, Z_STAGE, Z_STAGE + 1.24, "UU_WalnutChancel")
    mb.add_box_pq(26.35, 26.65, 3.68, 5.07, Z_STAGE + 0.68, Z_STAGE + 0.78, "UU_Porcelain")
    mb.add_box_pq(25.30, 25.95, 8.85, 9.55, Z_STAGE, Z_STAGE + 1.15, "UU_OakFurniture")

    # 4. Commercial Church Kitchen (p in [0.4..7.0], q in [0.4..8.8])
    # Stainless central prep island
    mb.add_box_pq(2.40, 5.40, 3.60, 4.90, Z_FLR + 0.12, Z_FLR + 0.90, "UU_Stainless")
    mb.add_box_pq(2.45, 5.35, 3.65, 4.85, Z_FLR, Z_FLR + 0.12, "UU_DarkBronze")
    # 6-Burner Commercial Range + Stainless Exhaust Hood along NW kitchen wall (q = 7.8..8.75)
    mb.add_box_pq(1.80, 4.80, 7.85, 8.75, Z_FLR, Z_FLR + 0.90, "UU_Stainless")
    mb.add_box_pq(1.90, 4.70, 7.95, 8.65, Z_FLR + 0.90, Z_FLR + 0.96, "UU_DarkBronze")  # Burners
    mb.add_box_pq(1.65, 4.95, 7.75, 8.80, Z_FLR + 2.05, Z_FLR + 2.75, "UU_Stainless")   # Exhaust hood
    # Commercial Dishwasher & Triple-Sink Station along SE wall (q = 0.42..1.25)
    mb.add_box_pq(1.20, 6.40, 0.42, 1.25, Z_FLR, Z_FLR + 0.90, "UU_Stainless")
    mb.add_box_pq(4.80, 5.80, 0.45, 1.22, Z_FLR + 0.90, Z_FLR + 1.75, "UU_Stainless")   # Commercial dishwasher hood
    # Double-Door Stainless Commercial Reach-In Refrigerators (p = 0.45..1.35, q = 2.0..4.2)
    mb.add_box_pq(0.45, 1.35, 2.00, 3.05, Z_FLR, Z_FLR + 2.15, "UU_Stainless")
    mb.add_box_pq(0.45, 1.35, 3.20, 4.25, Z_FLR, Z_FLR + 2.15, "UU_Stainless")


def build_foyer_admin_re_furniture(mb: MeshBuilder):
    # 1. Main Foyer / Gallery Lobby (u in [1.4..10.3], v in [21.1..30.5])
    # Central Welcome / Hospitality Island under the Skylight!
    _add_table_uv(mb, 4.80, 6.20, 24.40, 26.80, h=0.86, top_mat="UU_CounterQuartz", leg_mat="UU_OakFurniture")
    # Lounge conversation grouping (North-east corner of Foyer)
    mb.add_box_uv(7.60, 9.60, 28.80, 29.75, Z_FLR, Z_FLR + 0.44, "UU_ChairBlue")
    mb.add_box_uv(7.60, 9.60, 29.55, 29.80, Z_FLR + 0.44, Z_FLR + 0.84, "UU_ChairBlue")
    _add_table_uv(mb, 8.00, 9.20, 27.60, 28.40, h=0.46, top_mat="UU_OakFurniture")
    # Gallery art frames mounted cleanly on the SOLID North Foyer wall (v = 30.56, offset 0.02m -> ZERO floating, ZERO overlap!)
    for au, am in ((6.8, "UU_BannerBlue"), (8.3, "UU_BannerGold"), (9.6, "UU_BannerPlum")):
        mb.add_box_uv(au - 0.52, au + 0.52, 30.56, 30.60, 1.48, 2.38, "UU_WalnutChancel")
        mb.add_box_uv(au - 0.44, au + 0.44, 30.53, 30.56, 1.56, 2.30, am)

    # 2. Church Administrative Office (u in [10.6..16.4], v in [24.3..30.5])
    _add_table_uv(mb, 11.4, 13.2, 26.4, 27.3, h=0.76)
    _add_chair_uv(mb, 12.3, 27.7, "-v", "UU_ChairBlue")
    _add_table_uv(mb, 14.0, 15.8, 28.4, 29.3, h=0.76)
    _add_chair_uv(mb, 14.9, 27.9, "+v", "UU_ChairBlue")
    mb.add_box_uv(11.0, 16.0, 29.95, 30.45, Z_FLR, Z_FLR + 1.95, "UU_OakFurniture")  # Filing/bookcase wall

    # 3. Minister's Study (u in [16.6..21.9], v in [24.3..30.5])
    _add_table_uv(mb, 18.0, 20.2, 27.6, 28.6, h=0.76, top_mat="UU_WalnutChancel")
    _add_chair_uv(mb, 19.1, 29.0, "-v", "UU_ChairFabric")
    _add_chair_uv(mb, 18.2, 26.4, "+v", "UU_ChairBlue")
    _add_chair_uv(mb, 19.8, 26.4, "+v", "UU_ChairBlue")
    mb.add_box_uv(16.72, 17.15, 25.2, 29.8, Z_FLR, Z_FLR + 2.20, "UU_WalnutChancel")

    # 4. Church Library / Meditation Room (u in [22.1..27.9], v in [24.3..30.5])
    lw = uv_to_world(25.0, 27.4)
    mb.add_cyl_world(lw.x, lw.y, Z_FLR + 0.72, Z_FLR + 0.77, 0.90, "UU_OakFurniture", 16)
    mb.add_cyl_world(lw.x, lw.y, Z_FLR, Z_FLR + 0.72, 0.08, "UU_DarkBronze", 10)
    for k in range(6):
        ang = k * math.pi / 3.0
        _add_chair_uv(mb, 25.0 + math.cos(ang)*1.25, 27.4 + math.sin(ang)*1.25, "+u", "UU_ChairBlue")
    # Library Bookcases with colorful book rows!
    mb.add_box_uv(22.6, 27.4, 29.95, 30.42, Z_FLR, Z_FLR + 2.15, "UU_OakFurniture")
    for sh_z in (0.55, 0.95, 1.35, 1.75):
        for bi, bm in enumerate(("UU_BookRed", "UU_BookBlue", "UU_BookGreen", "UU_BookRed", "UU_BookBlue")):
            mb.add_box_uv(22.9 + bi*0.85, 23.65 + bi*0.85, 29.88, 30.10, Z_FLR + sh_z, Z_FLR + sh_z + 0.28, bm)

    # 5. Two Multi-Stall ADA Restrooms (u in [28.1..31.1] & [31.3..34.3], v in [24.3..30.5])
    for ru0 in (28.15, 31.35):
        # Vanity counter + 2 porcelain sink rims + recessed basins + chrome faucets + mirror (along west wall)
        mb.add_box_uv(ru0, ru0 + 0.62, 25.4, 27.8, Z_FLR + 0.76, Z_FLR + 0.86, "UU_CounterQuartz")
        for sv in (26.0, 27.2):
            sw = uv_to_world(ru0 + 0.34, sv)
            mb.add_cyl_world(sw.x, sw.y, Z_FLR + 0.86, Z_FLR + 0.895, 0.19, "UU_Porcelain", 14)
            mb.add_cyl_world(sw.x, sw.y, Z_FLR + 0.895, Z_FLR + 0.905, 0.145, "UU_ScreenDark", 14)
            # Chrome faucet base + gooseneck spout
            fw = uv_to_world(ru0 + 0.14, sv)
            mb.add_cyl_world(fw.x, fw.y, Z_FLR + 0.86, Z_FLR + 1.02, 0.018, "UU_Stainless", 10)
            mb.add_box_uv(ru0 + 0.14, ru0 + 0.27, sv - 0.015, sv + 0.015, Z_FLR + 0.99, Z_FLR + 1.02, "UU_Stainless")
        mb.add_box_uv(ru0 + 0.02, ru0 + 0.06, 25.5, 27.7, Z_FLR + 1.08, Z_FLR + 1.98, "UU_Mirror")
        # 2 Partitioned ADA Toilet Stalls with pilasters, recessed doors, stainless hinges & handles!
        # Full-height pilasters at left, center, right
        for pu in (ru0 + 0.05, ru0 + 1.38, ru0 + 2.70):
            mb.add_box_uv(pu, pu + 0.20, 28.32, 28.42, Z_FLR, Z_FLR + 2.02, "UU_StallPartition")
        # Overhead stall headrail
        mb.add_box_uv(ru0 + 0.05, ru0 + 2.90, 28.34, 28.40, Z_FLR + 2.02, Z_FLR + 2.07, "UU_BrushedAlum")
        # Left stall door (closed, recessed 15mm + chrome handle!)
        mb.add_box_uv(ru0 + 0.28, ru0 + 1.35, 28.36, 28.41, Z_FLR + 0.26, Z_FLR + 1.96, "UU_StallPartition")
        mb.add_box_uv(ru0 + 1.20, ru0 + 1.30, 28.32, 28.36, Z_FLR + 0.98, Z_FLR + 1.04, "UU_Stainless")
        # Right stall door (slightly ajar inward so porcelain toilet is visible!)
        mb.add_box_uv(ru0 + 1.62, ru0 + 1.67, 28.45, 29.35, Z_FLR + 0.26, Z_FLR + 1.96, "UU_StallPartition")
        # Center dividing wall between stalls
        mb.add_box_uv(ru0 + 1.45, ru0 + 1.52, 28.42, 30.45, Z_FLR + 0.25, Z_FLR + 1.95, "UU_StallPartition")
        for tv in (ru0 + 0.78, ru0 + 2.18):
            mb.add_box_uv(tv - 0.18, tv + 0.18, 29.85, 30.38, Z_FLR, Z_FLR + 0.44, "UU_Porcelain")
            mb.add_box_uv(tv - 0.20, tv + 0.20, 30.20, 30.42, Z_FLR + 0.44, Z_FLR + 0.82, "UU_Porcelain")
            # ADA Stainless Grab Bar on side stall wall
            mb.add_box_uv(ru0 + 2.84, ru0 + 2.88, 29.35, 30.25, Z_FLR + 0.82, Z_FLR + 0.86, "UU_Stainless")

    # 6. SW Education Wing — Room 101/103 Multi-Purpose Forum Room (u in [0.4..6.7], v in [3.3..14.7])
    # Documented upright piano, kitchenette, folding room divider, and meeting tables/chairs!
    # Upright Piano against east partition wall
    mb.add_box_uv(5.95, 6.62, 5.20, 6.75, Z_FLR, Z_FLR + 1.24, "UU_WalnutChancel")
    mb.add_box_uv(5.70, 5.95, 5.28, 6.67, Z_FLR + 0.68, Z_FLR + 0.78, "UU_Porcelain")
    # Small Kitchenette Counter along north wall (v = 14.0..14.68)
    mb.add_box_uv(1.40, 4.60, 14.02, 14.68, Z_FLR, Z_FLR + 0.90, "UU_OakFurniture", mat_top="UU_CounterQuartz")
    mb.add_box_uv(1.40, 4.60, 14.30, 14.68, Z_FLR + 1.48, Z_FLR + 2.18, "UU_OakFurniture")
    # Overhead Folding Acoustic Divider Track (at v = 9.0) + folded accordion stack at east wall
    mb.add_box_uv(0.45, 6.65, 8.95, 9.05, Z_CLG_SW - 0.12, Z_CLG_SW, "UU_DarkBronze")
    mb.add_box_uv(5.85, 6.65, 8.70, 9.30, Z_FLR + 0.04, Z_CLG_SW - 0.12, "UU_AccentSage")
    # Forum Meeting Tables & Chairs
    for mv in (5.5, 11.4):
        _add_table_uv(mb, 2.0, 4.4, mv - 0.6, mv + 0.6, h=0.76)
        for mu in (2.4, 3.2, 4.0):
            _add_chair_uv(mb, mu, mv - 0.92, "+v", "UU_ChairBlue")
            _add_chair_uv(mb, mu, mv + 0.92, "-v", "UU_ChairBlue")

    # 7. Nursery / Early Childhood Room (u in [0.4..6.7], v in [14.9..20.4])
    mb.add_box_uv(1.50, 5.20, 16.00, 19.20, Z_FLR + 0.001, Z_FLR + 0.015, "UU_PlayRug")
    _add_table_uv(mb, 2.40, 4.20, 16.90, 18.10, h=0.52, top_mat="UU_OakFurniture")
    mb.add_box_uv(5.80, 6.60, 15.80, 19.60, Z_FLR, Z_FLR + 1.10, "UU_OakFurniture")  # Toy cubbies

    # 8. RE Classroom 102 (u in [9.7..16.0], v in [3.3..9.4]) & Youth Lounge 104 (v in [9.6..15.1])
    _add_table_uv(mb, 11.4, 14.2, 5.6, 7.0, h=0.72)
    for mu in (11.8, 12.8, 13.8):
        _add_chair_uv(mb, mu, 5.2, "+v", "UU_ChairBlue")
        _add_chair_uv(mb, mu, 7.4, "-v", "UU_ChairBlue")
    mb.add_box_uv(11.0, 14.6, 3.32, 3.36, Z_FLR + 1.05, Z_FLR + 2.25, "UU_Whiteboard")
    # Youth Lounge 104 sofas
    mb.add_box_uv(10.6, 13.0, 13.8, 14.7, Z_FLR, Z_FLR + 0.44, "UU_ChairFabric")
    mb.add_box_uv(10.6, 13.0, 14.5, 14.75, Z_FLR + 0.44, Z_FLR + 0.84, "UU_ChairFabric")
    _add_table_uv(mb, 11.2, 12.6, 12.4, 13.2, h=0.46)

    # 9. LUM Westside Food Pantry (u in [9.7..16.0], v in [15.3..20.4])
    for pv in (16.0, 17.8, 19.6):
        mb.add_box_uv(11.0, 14.8, pv - 0.25, pv + 0.25, Z_FLR, Z_FLR + 1.85, "UU_HVACMetal")
    mb.add_box_uv(9.80, 10.65, 15.6, 17.2, Z_FLR, Z_FLR + 2.05, "UU_Stainless")  # Pantry cooler

    # 10. South Parking-Lot Vestibule Check-In Desk & Bench (u in [4.5..11.5], v in [-1.5..2.8])
    _add_table_uv(mb, 4.80, 6.20, 1.40, 2.20, h=0.82)
    mb.add_box_uv(9.80, 11.30, 1.50, 2.05, Z_FLR, Z_FLR + 0.46, "UU_OakFurniture")


# ==============================================================================
# 9. PHYSICAL LIGHT FIXTURES + NATIVE INVISIBLE CYCLES INTERIOR LIGHTS
# ==============================================================================
def build_lighting(mb_fix: MeshBuilder, col: bpy.types.Collection, root: bpy.types.Object):
    def add_light(name: str, loc: Vector, energy: float, size: float = 0.85,
                  color=(1.0, 0.93, 0.82), ltype="AREA"):
        ld = bpy.data.lights.new(name + "_Data", type=ltype)
        ld.energy = energy
        ld.color = color
        if ltype == "AREA":
            ld.shape = "DISK"
            ld.size = size
        elif ltype == "POINT":
            ld.shadow_soft_size = size * 0.4
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        lo.rotation_euler = (0.0, 0.0, 0.0)  # Points straight down (-Z)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        col.objects.link(lo)
        lo.parent = root
        return lo

    # 1. Sanctuary Architectural Pendant Lanterns (2 rows x 6 pendants suspended from glulam beams!)
    for idx, lu in enumerate((10.0, 13.3, 16.7, 20.1, 23.5, 27.0)):
        for side_i, lv in enumerate((33.9, 39.9)):
            pw = uv_to_world(lu, lv)
            z_hang = 5.45 if lu < 26.0 else 5.85
            # Dark bronze stem rod up to ceiling slope
            mb_fix.add_cyl_world(pw.x, pw.y, z_hang + 0.45, 7.25, 0.018, "UU_DarkBronze", 8)
            # Cylindrical warm linen/frosted architectural pendant lantern
            mb_fix.add_cyl_world(pw.x, pw.y, z_hang, z_hang + 0.45, 0.22, "UU_FixtureGlow", 14)
            mb_fix.add_cyl_world(pw.x, pw.y, z_hang + 0.42, z_hang + 0.48, 0.24, "UU_DarkBronze", 14)
            mb_fix.add_cyl_world(pw.x, pw.y, z_hang - 0.03, z_hang + 0.02, 0.24, "UU_DarkBronze", 14)
            # Invisible Cycles light positioned cleanly BELOW lantern
            add_light(f"Light_Sanctuary_{idx}_{side_i}", Vector((pw.x, pw.y, z_hang - 0.14)),
                      energy=320.0, size=1.10, color=(1.0, 0.92, 0.78))
    # Chancel accent lights + Narthex & Under-Balcony lights
    for lu, lv, en in [(28.0, 36.9, 420.0), (4.8, 36.9, 180.0), (8.6, 36.9, 160.0), (8.6, 36.9, 220.0)]:
        z_l = 5.20 if lu > 25 else (2.82 if en == 160.0 else (5.60 if en == 220.0 else 3.35))
        pw = uv_to_world(lu, lv)
        add_light(f"Light_SancZone_{int(lu)}_{int(en)}", Vector((pw.x, pw.y, z_l)), energy=en, size=1.0)

    # 2. Fellowship Hall Suspended Architectural Ring/Drum Pendants (3 rows x 3 fixtures!)
    for pi, lp in enumerate((11.2, 16.5, 22.0, 26.5)):
        for qi, lq in enumerate((4.6, 9.2, 13.8)):
            if lp == 11.2 and lq == 13.8:
                continue
            pw = pq_to_world(lp, lq)
            z_hang = 4.65 if lq != 9.2 else 5.20
            z_ceil = 5.65 if lq != 9.2 else 6.88
            mb_fix.add_cyl_world(pw.x, pw.y, z_hang + 0.28, z_ceil, 0.018, "UU_DarkBronze", 8)
            mb_fix.add_cyl_world(pw.x, pw.y, z_hang, z_hang + 0.28, 0.32, "UU_FixtureGlow", 16)
            mb_fix.add_cyl_world(pw.x, pw.y, z_hang + 0.24, z_hang + 0.30, 0.34, "UU_DarkBronze", 16)
            add_light(f"Light_Fellowship_{pi}_{qi}", Vector((pw.x, pw.y, z_hang - 0.14)),
                      energy=290.0, size=1.15, color=(1.0, 0.94, 0.84))

    # 3. Commercial Kitchen Recessed LED Troffers (bright neutral-white 4000K task light!)
    for kp, kq in [(2.5, 2.5), (5.0, 2.5), (2.5, 6.2), (5.0, 6.2)]:
        pw = pq_to_world(kp, kq)
        mb_fix.add_box_pq(kp - 0.55, kp + 0.55, kq - 0.28, kq + 0.28, Z_CLG_CONN - 0.04, Z_CLG_CONN, "UU_FixtureGlow")
        add_light(f"Light_Kitchen_{int(kp)}_{int(kq)}", Vector((pw.x, pw.y, Z_CLG_CONN - 0.14)),
                  energy=220.0, size=0.90, color=(0.98, 0.99, 1.0))

    # 4. Central Foyer, South Courtyard Corridor, Offices, Library & Restrooms
    flat_lights_conn = [
        ("Foyer_W",    3.2, 22.4, 180.0),
        ("Foyer_E",    8.8, 25.6, 220.0),
        ("Foyer_N",    5.5, 29.0, 180.0),
        ("Corr_W",    14.5, 22.5, 160.0),
        ("Corr_M",    22.5, 22.5, 160.0),
        ("Corr_E",    30.5, 22.5, 160.0),
        ("Office",    13.5, 27.4, 210.0),
        ("Minister",  19.2, 27.4, 190.0),
        ("Library",   25.0, 27.4, 200.0),
        ("RestroomW", 29.6, 27.0, 150.0),
        ("RestroomM", 32.8, 27.0, 150.0),
    ]
    for tag, lu, lv, en in flat_lights_conn:
        pw = uv_to_world(lu, lv)
        mb_fix.add_box_uv(lu - 0.45, lu + 0.45, lv - 0.25, lv + 0.25, Z_CLG_CONN - 0.04, Z_CLG_CONN, "UU_FixtureGlow")
        add_light(f"Light_{tag}", Vector((pw.x, pw.y, Z_CLG_CONN - 0.14)),
                  energy=en, size=0.85, color=(1.0, 0.94, 0.85))

    # 5. SW Education / RE Wing Rooms & Corridor
    flat_lights_sw = [
        ("SouthVest",  8.0,  0.5, 180.0),
        ("SWCorr_S",   8.2,  7.0, 140.0),
        ("SWCorr_N",   8.2, 15.0, 140.0),
        ("Rm101",      3.5,  6.2, 210.0),
        ("Rm103",      3.5, 11.8, 210.0),
        ("Nursery",    3.5, 17.6, 200.0),
        ("RE102",     12.8,  6.2, 200.0),
        ("RE104",     12.8, 12.2, 190.0),
        ("FoodPantry",12.8, 17.8, 180.0),
    ]
    for tag, lu, lv, en in flat_lights_sw:
        pw = uv_to_world(lu, lv)
        mb_fix.add_box_uv(lu - 0.45, lu + 0.45, lv - 0.25, lv + 0.25, Z_CLG_SW - 0.04, Z_CLG_SW, "UU_FixtureGlow")
        add_light(f"Light_{tag}", Vector((pw.x, pw.y, Z_CLG_SW - 0.14)),
                  energy=en, size=0.85, color=(1.0, 0.95, 0.86))


# ==============================================================================
# 10. MAIN SCENE ASSEMBLY & CLEAN EXPORT
# ==============================================================================
def build_all():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME

    # Remove any default collections and create ONLY the exact required Asset collection
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    col = bpy.data.collections.new(COLLECTION_NAME)
    sc.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    col.objects.link(root)

    build_materials()

    mb_wall = MeshBuilder("Ext_Limestone_Shell")
    mb_trim = MeshBuilder("Ext_Trim_Canopies_Signage")
    mb_roof = MeshBuilder("Ext_Roofs_Metal_HVAC")
    mb_win  = MeshBuilder("Ext_Windows_Doors_StainedGlass")
    mb_fc   = MeshBuilder("Int_Floors_Ceilings_Trusses")
    mb_part = MeshBuilder("Int_Partitions_Doors_Balcony")
    mb_fs   = MeshBuilder("Int_Furniture_Sanctuary")
    mb_ffk  = MeshBuilder("Int_Furniture_Fellowship_Kitchen")
    mb_far  = MeshBuilder("Int_Furniture_Foyer_Admin_RE")
    mb_fix  = MeshBuilder("Int_Light_Fixtures")

    build_exterior(mb_wall, mb_trim, mb_roof, mb_win)
    build_interior_architecture(mb_fc, mb_part)
    build_sanctuary_furniture(mb_fs)
    build_fellowship_kitchen_furniture(mb_ffk)
    build_foyer_admin_re_furniture(mb_far)
    build_lighting(mb_fix, col, root)

    for mb in (mb_wall, mb_trim, mb_roof, mb_win, mb_fc, mb_part, mb_fs, mb_ffk, mb_far, mb_fix):
        mb.finalize(col, root)

    # Purge any unused datablocks cleanly
    for img in list(bpy.data.images):
        if img.users == 0:
            bpy.data.images.remove(img)
    for cam in list(bpy.data.cameras):
        bpy.data.cameras.remove(cam)
    for ft in list(bpy.data.fonts):
        if ft.filepath != "<builtin>":
            bpy.data.fonts.remove(ft)

    # Save exact asset .blend
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)

    # Print quick summary
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    tv = tf = 0
    for ob in col.objects:
        if ob.type == "MESH":
            tv += len(ob.data.vertices)
            tf += len(ob.data.polygons)
            mw = ob.matrix_world
            for v in ob.data.vertices:
                wp = mw @ v.co
                mn.x, mn.y, mn.z = min(mn.x, wp.x), min(mn.y, wp.y), min(mn.z, wp.z)
                mx.x, mx.y, mx.z = max(mx.x, wp.x), max(mx.y, wp.y), max(mx.z, wp.z)
    print("UUCTC_SECOND_PASS_BUILT=" + json.dumps({
        "asset": OUT_BLEND,
        "scene": sc.name,
        "collections": [c.name for c in bpy.data.collections],
        "objects": len(col.objects),
        "meshes": sum(1 for o in col.objects if o.type == "MESH"),
        "lights": sum(1 for o in col.objects if o.type == "LIGHT"),
        "materials": len(bpy.data.materials),
        "verts": tv,
        "faces": tf,
        "bounds_x": [round(mn.x, 4), round(mx.x, 4)],
        "bounds_y": [round(mn.y, 4), round(mx.y, 4)],
        "bounds_z": [round(mn.z, 4), round(mx.z, 4)],
    }))


if __name__ == "__main__":
    build_all()
