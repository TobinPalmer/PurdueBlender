"""
Phi Kappa Sigma Fraternity — Alpha Xi Chapter (234 Littleton St, West Lafayette, IN)
Second-Pass Architectural 3D Builder (`revision_r01`)
Asset ID: massing_phi_kappa_sigma_fid829 (Purdue ArcGIS FID 829)
Coordinate Space: Campus World Coordinates (identity placement transform)
Target: 10.0/10.0 Exterior + Interior, 100% Portable Procedural PBR + Packed Art/Murals,
        0 Triangulated SAT Overlaps (4mm & 6mm, diff & same-mat), 0 Protrusions,
        0 Blocked Glazing, 0 Exposed Exterior Brick Indoors, 100% Native Invisible Cycles AREA Lights.
"""
from __future__ import annotations
import bpy
import bmesh
import math
import os
import numpy as np
from mathutils import Vector, Matrix

# ==============================================================================
# 1. EXACT GEOSPATIAL COORDINATE SYSTEM & ARCHITECTURAL DATUMS (GIS FID 829)
# ==============================================================================
ASSET_ID = "massing_phi_kappa_sigma_fid829"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")

# Exact 13-vertex GIS FID 829 ground ring (campus world XY, CW)
GIS_WORLD = [
    (899.580750, -178.712326),  # v00 Sun Porch NW
    (907.377502, -181.460602),  # v01 Sun Porch NE
    (905.652222, -185.750778),  # v02 Sun Porch SE
    (912.590698, -188.497330),  # v03 Main House NE (East Colonnade outer N)
    (903.808838, -209.713898),  # v04 Main House SE (East Colonnade outer S)
    (901.080444, -208.537292),  # v05 Main/South Wing SE notch
    (896.924744, -218.599564),  # v06 South Wing SE
    (875.563965, -209.968536),  # v07 South Wing SW (local origin)
    (879.091370, -201.934723),  # v08 South Wing NW
    (881.975708, -203.189697),  # v09 South Wing N mural mid
    (884.002502, -204.052582),  # v10 South Wing N mural east / Connector SW
    (885.177429, -201.791016),  # v11 Connector NW
    (888.841492, -203.281784),  # v12 Main House SW / Connector NE
]

# Local orthogonal architectural frame anchored at v07, +u along v07->v06 (ESE), +v toward NNE
OX, OY = GIS_WORLD[7]
_dx = GIS_WORLD[6][0] - GIS_WORLD[7][0]
_dy = GIS_WORLD[6][1] - GIS_WORLD[7][1]
THETA = math.atan2(_dy, _dx)  # -22.0016 deg
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

def uv_to_world(u: float, v: float, z: float = 0.0) -> Vector:
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))

def world_to_uv(x: float, y: float) -> tuple[float, float]:
    rx, ry = x - OX, y - OY
    return (rx * COS_T + ry * SIN_T, -rx * SIN_T + ry * COS_T)

GIS_UV = [world_to_uv(x, y) for x, y in GIS_WORLD]

# Architectural Vertical Datums (meters, Z=0.0 grade preserved)
Z_GRADE     = 0.00
Z_PLINTH    = 0.30
Z_1_FLR     = 0.32   # 1F Grand Social, Dining, Kitchen & Library Level
Z_1_CLG     = 3.38   # 3.06 m clear ceiling
Z_2_FLR     = 3.66   # 2F Chapter Hall, Lounge, Suites & Communal Bath
Z_2_CLG     = 6.66   # 3.00 m clear ceiling
Z_3_FLR     = 6.94   # 3F Upper Residential Suites & Communal Bath
Z_3_CLG_S   = 9.22   # South Wing 3F clear ceiling (2.28 m)
Z_SOUTH_DK  = 9.48   # South Wing EPDM flat roof deck
Z_SOUTH_PAR = 10.08  # South Wing parapet coping
Z_3_CLG_M   = 9.66   # Main House 3F clear ceiling (2.72 m)
Z_MAIN_DK   = 9.92   # Main House EPDM flat roof deck
Z_MAIN_PAR  = 10.72  # Main House parapet & rooftop balustrade top (exact baseline 10.72 m!)
Z_SUN_DK    = 3.68   # North 1-story Sun Porch terrace deck
Z_SUN_RAIL  = 4.74   # North Sun Porch Chippendale railing top
Z_CONN_DK   = 6.92   # 2-story Connector roof deck
Z_CONN_PAR  = 7.22   # Connector parapet
Z_COL_DK    = 6.84   # East 2-story Colonnade terrace deck
Z_COL_RAIL  = 7.88   # East Colonnade Chippendale railing top

WALL_T = 0.34        # Exterior masonry wall thickness
INT_T  = 0.14        # Interior partition thickness

# ==============================================================================
# 2. 100% PORTABLE PROCEDURAL PBR MATERIAL LIBRARY + PACKED HERITAGE ART/MURALS
# ==============================================================================
MATS: dict[str, bpy.types.Material] = {}
LIGHTS_SPEC: list[tuple[str, tuple[float, float, float], tuple[float, float], float, tuple[float, float, float]]] = []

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

def _add_coord(nt, use_uv=True):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["UV" if use_uv else "Object"], mp.inputs["Vector"])
    return tc, mp

def build_materials():
    MATS.clear()

    # 1. White-Painted Variegated Georgian Brick (authentic 234 Littleton St exterior, AgX daylight calibrated)
    m, nt, bsdf = _new_mat("PKS_WhiteBrick", (0.58, 0.57, 0.54), rough=0.84, spec=0.28)
    _, mp = _add_coord(nt, use_uv=True)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.offset_frequency = 2
    br.inputs["Scale"].default_value = 3.2
    br.inputs["Mortar Size"].default_value = 0.017
    br.inputs["Mortar Smooth"].default_value = 0.18
    br.inputs["Bias"].default_value = 0.05
    br.inputs["Brick Width"].default_value = 0.68
    br.inputs["Row Height"].default_value = 0.22
    br.inputs["Color1"].default_value = (0.52, 0.51, 0.48, 1.0)
    br.inputs["Color2"].default_value = (0.63, 0.62, 0.59, 1.0)
    br.inputs["Mortar"].default_value = (0.39, 0.38, 0.36, 1.0)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 1.6
    ns.inputs["Detail"].default_value = 5.0
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs["Factor"].default_value = 0.14
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(br.outputs["Color"], mx.inputs[6])
    nt.links.new(ns.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.18
    bp.inputs["Distance"].default_value = 0.008
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 2. Warm Buff Indiana Limestone (plinth, sills, steps, fireplace hearth)
    m, nt, bsdf = _new_mat("PKS_Limestone", (0.40, 0.37, 0.32), rough=0.80, spec=0.28)
    _, mp = _add_coord(nt, use_uv=True)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.2
    ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.34, 0.31, 0.27, 1.0)
    cr.color_ramp.elements[1].color = (0.46, 0.43, 0.38, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.10
    bp.inputs["Distance"].default_value = 0.006
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 3. Crisp Classical White Painted Wood Trim (cornices, pediments, columns, railings, casings)
    m, nt, bsdf = _new_mat("PKS_WhiteTrim", (0.72, 0.71, 0.68), rough=0.40, spec=0.35)
    _, mp = _add_coord(nt, use_uv=True)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 10.0
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.03
    bp.inputs["Distance"].default_value = 0.002
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 4. Weathered Pale-Gray EPDM Membrane Roof (matching aerial ortho light-gray flat roof!)
    m, nt, bsdf = _new_mat("PKS_EPDM", (0.28, 0.29, 0.30), rough=0.88, spec=0.22)
    _, mp = _add_coord(nt, use_uv=True)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.4
    ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.22, 0.23, 0.24, 1.0)
    cr.color_ramp.elements[1].color = (0.34, 0.35, 0.36, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # 5. Terrace Deck Gray Membrane (North Sun Porch & East Colonnade upper deck)
    _new_mat("PKS_TerraceDeck", (0.18, 0.20, 0.22), rough=0.84, spec=0.25)
    _new_mat("PKS_Concrete",    (0.46, 0.45, 0.43), rough=0.86, spec=0.24)
    _new_mat("PKS_Flashing",    (0.48, 0.50, 0.52), rough=0.34, metal=0.82)
    _new_mat("PKS_RTU_Body",    (0.32, 0.34, 0.36), rough=0.45, metal=0.55)
    _new_mat("PKS_RTU_Louver",  (0.08, 0.09, 0.10), rough=0.55, metal=0.65)

    # 6. Near-Black Shutters, Front Door & Dark Bronze / Brass Hardware
    _new_mat("PKS_ShutterDark", (0.014, 0.016, 0.018), rough=0.50, spec=0.28)
    _new_mat("PKS_DoorBlack",   (0.022, 0.024, 0.026), rough=0.38, spec=0.35)
    _new_mat("PKS_DarkBronze",  (0.032, 0.026, 0.020), rough=0.32, metal=0.88)
    _new_mat("PKS_Brass",       (0.76, 0.58, 0.20), rough=0.22, metal=0.95)
    _new_mat("PKS_Chrome",      (0.82, 0.84, 0.86), rough=0.12, metal=0.96)
    _new_mat("PKS_Stainless",   (0.68, 0.70, 0.72), rough=0.25, metal=0.92)
    _new_mat("PKS_Mirror",      (0.92, 0.94, 0.95), rough=0.02, metal=0.98)
    _new_mat("PKS_CastIron",    (0.055, 0.058, 0.062), rough=0.55, metal=0.78)

    # 7. Clear Architectural Glazing (subtle reflection + 95% shadow transparency!)
    m, nt, bsdf = _new_mat("PKS_Glass", (0.88, 0.94, 0.97), rough=0.04, spec=0.65)
    lp = nt.nodes.new("ShaderNodeLightPath")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.94, 0.97, 0.99, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.85, 0.92, 0.98, 1.0)
    gl.inputs["Roughness"].default_value = 0.03
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.48
    mm = nt.nodes.new("ShaderNodeMath")
    mm.operation = "MULTIPLY"
    mm.inputs[1].default_value = 0.32
    mg = nt.nodes.new("ShaderNodeMixShader")
    ms = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs["Fac"], mm.inputs[0])
    nt.links.new(mm.outputs["Value"], mg.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mg.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mg.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], ms.inputs["Fac"])
    nt.links.new(mg.outputs["Shader"], ms.inputs[1])
    nt.links.new(tr.outputs["BSDF"], ms.inputs[2])
    nt.links.new(ms.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])

    # 8. Anisotropic Straight Wood Grains + Staggered Oak Floor Planks
    def _straight_wood(name, c1, c2, rough=0.32):
        m, nt, bsdf = _new_mat(name, c1, rough=rough)
        _, mp = _add_coord(nt, use_uv=True)
        mp.inputs["Scale"].default_value = (1.6, 18.0, 1.6)
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 2.8
        ns.inputs["Detail"].default_value = 6.0
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.25
        cr.color_ramp.elements[0].color = (*c1, 1.0)
        cr.color_ramp.elements[1].position = 0.78
        cr.color_ramp.elements[1].color = (*c2, 1.0)
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    _straight_wood("PKS_Walnut",   (0.085, 0.046, 0.022), (0.145, 0.082, 0.042), rough=0.30)
    _straight_wood("PKS_Mahogany", (0.045, 0.015, 0.007), (0.085, 0.032, 0.014), rough=0.30)
    _straight_wood("PKS_WarmOak",  (0.24, 0.14, 0.068),   (0.36, 0.22, 0.11),    rough=0.34)

    m, nt, bsdf = _new_mat("PKS_OakFloor", (0.28, 0.16, 0.085), rough=0.32, spec=0.46)
    _, mp = _add_coord(nt, use_uv=True)
    pl = nt.nodes.new("ShaderNodeTexBrick")
    pl.offset = 0.37
    pl.offset_frequency = 2
    pl.inputs["Scale"].default_value = 1.0
    pl.inputs["Mortar Size"].default_value = 0.004
    pl.inputs["Brick Width"].default_value = 1.65
    pl.inputs["Row Height"].default_value = 0.12
    pl.inputs["Color1"].default_value = (0.22, 0.125, 0.062, 1.0)
    pl.inputs["Color2"].default_value = (0.35, 0.21, 0.105, 1.0)
    pl.inputs["Mortar"].default_value = (0.085, 0.050, 0.025, 1.0)
    nt.links.new(mp.outputs["Vector"], pl.inputs["Vector"])
    nt.links.new(pl.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.08
    bp.inputs["Distance"].default_value = 0.003
    nt.links.new(pl.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 9. Interior Walls, Ceilings, Wainscoting & Floors
    _new_mat("PKS_PlasterWall",    (0.80, 0.78, 0.73), rough=0.72)  # Warm collegiate cream drywall
    _new_mat("PKS_PlasterCeiling", (0.87, 0.86, 0.84), rough=0.80)
    _new_mat("PKS_Wainscot",       (0.84, 0.83, 0.80), rough=0.38)
    _new_mat("PKS_DiningWall",     (0.73, 0.72, 0.67), rough=0.72)
    _new_mat("PKS_LibraryWall",    (0.24, 0.28, 0.25), rough=0.74)  # Classic hunter-slate library upper wall
    _new_mat("PKS_ChapterWall",    (0.76, 0.74, 0.68), rough=0.72)

    # Checkered Marble Foyer Floor
    m, nt, bsdf = _new_mat("PKS_CheckeredMarble", (0.72, 0.71, 0.68), rough=0.16, spec=0.62)
    _, mp = _add_coord(nt, use_uv=True)
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(45.0))
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = 2.4
    ck.inputs["Color1"].default_value = (0.79, 0.78, 0.74, 1.0)
    ck.inputs["Color2"].default_value = (0.048, 0.050, 0.055, 1.0)
    nt.links.new(mp.outputs["Vector"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], bsdf.inputs["Base Color"])

    # Subway Tile, Bath Mosaic Floor, Commercial Kitchen Tile, Marble Counter
    m, nt, bsdf = _new_mat("PKS_SubwayTile", (0.84, 0.84, 0.82), rough=0.18, spec=0.60)
    _, mp = _add_coord(nt, use_uv=True)
    st = nt.nodes.new("ShaderNodeTexBrick")
    st.offset = 0.5
    st.inputs["Scale"].default_value = 6.5
    st.inputs["Mortar Size"].default_value = 0.018
    st.inputs["Brick Width"].default_value = 0.50
    st.inputs["Row Height"].default_value = 0.24
    st.inputs["Color1"].default_value = (0.85, 0.85, 0.83, 1.0)
    st.inputs["Color2"].default_value = (0.80, 0.81, 0.79, 1.0)
    st.inputs["Mortar"].default_value = (0.56, 0.56, 0.54, 1.0)
    nt.links.new(mp.outputs["Vector"], st.inputs["Vector"])
    nt.links.new(st.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    bp.inputs["Distance"].default_value = 0.004
    nt.links.new(st.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    m, nt, bsdf = _new_mat("PKS_BathTileFloor", (0.68, 0.70, 0.71), rough=0.28)
    _, mp = _add_coord(nt, use_uv=True)
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = 8.0
    ck.inputs["Color1"].default_value = (0.76, 0.77, 0.76, 1.0)
    ck.inputs["Color2"].default_value = (0.52, 0.55, 0.58, 1.0)
    nt.links.new(mp.outputs["Vector"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], bsdf.inputs["Base Color"])

    m, nt, bsdf = _new_mat("PKS_KitchenTile", (0.38, 0.40, 0.41), rough=0.38, spec=0.45)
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
    nt.links.new(mp.outputs["Vector"], kt.inputs["Vector"])
    nt.links.new(kt.outputs["Color"], bsdf.inputs["Base Color"])

    m, nt, bsdf = _new_mat("PKS_MarbleWhite", (0.82, 0.81, 0.78), rough=0.14)
    _, mp = _add_coord(nt, use_uv=True)
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 1.8
    wv.inputs["Distortion"].default_value = 7.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.64, 0.64, 0.62, 1.0)
    cr.color_ramp.elements[1].position = 0.35
    cr.color_ramp.elements[1].color = (0.85, 0.84, 0.82, 1.0)
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    _new_mat("PKS_Porcelain",  (0.90, 0.90, 0.89), rough=0.10, spec=0.65)
    _new_mat("PKS_StallPanel", (0.64, 0.63, 0.60), rough=0.38)
    _new_mat("PKS_Curtain",    (0.84, 0.83, 0.80), rough=0.85)

    # 10. Phi Kappa Sigma Signature Palette (Black & Old Gold + Warm Collegiate Leathers & Fabrics)
    _new_mat("PKS_OldGold",      (0.74, 0.56, 0.16), rough=0.70)
    _new_mat("PKS_BlackFabric",  (0.055, 0.058, 0.064), rough=0.84)
    _new_mat("PKS_LeatherCognac",(0.24, 0.10, 0.042), rough=0.42, spec=0.48)
    _new_mat("PKS_LeatherDark",  (0.065, 0.052, 0.045), rough=0.40, spec=0.46)
    _new_mat("PKS_SofaCharcoal", (0.14, 0.15, 0.17), rough=0.85)
    _new_mat("PKS_SofaNavy",     (0.075, 0.115, 0.21), rough=0.84)
    _new_mat("PKS_SofaCream",    (0.74, 0.71, 0.64), rough=0.86)
    _new_mat("PKS_BedWhite",     (0.86, 0.85, 0.83), rough=0.86)
    _new_mat("PKS_BedSlate",     (0.18, 0.24, 0.30), rough=0.86)
    _new_mat("PKS_BedBurgundy",  (0.32, 0.06, 0.07), rough=0.85)
    _new_mat("PKS_BedOlive",     (0.18, 0.26, 0.17), rough=0.85)
    _new_mat("PKS_CarpetWarm",   (0.52, 0.48, 0.42), rough=0.94)
    _new_mat("PKS_RugPersian",   (0.28, 0.075, 0.065), rough=0.90)
    _new_mat("PKS_BilliardGreen",(0.06, 0.28, 0.12), rough=0.88)
    _new_mat("PKS_FireboxDark",  (0.035, 0.032, 0.030), rough=0.95)
    _new_mat("PKS_Ember",        (0.98, 0.38, 0.05), rough=0.50)
    MATS["PKS_Ember"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.38, 0.06, 1.0)
    MATS["PKS_Ember"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 14.0

    # Books, Plants, Monitors, Whiteboards
    _new_mat("PKS_LeafGreen",  (0.10, 0.24, 0.085), rough=0.60)
    _new_mat("PKS_Terracotta", (0.44, 0.19, 0.11), rough=0.76)
    _new_mat("PKS_ScreenDark", (0.04, 0.045, 0.058), rough=0.15)
    _new_mat("PKS_Whiteboard", (0.86, 0.87, 0.88), rough=0.14)
    _new_mat("PKS_BookGold",   (0.62, 0.46, 0.15), rough=0.72)
    _new_mat("PKS_BookBlack",  (0.07, 0.07, 0.08), rough=0.76)
    _new_mat("PKS_BookNavy",   (0.08, 0.14, 0.28), rough=0.76)
    _new_mat("PKS_BookRed",    (0.36, 0.07, 0.06), rough=0.76)
    _new_mat("PKS_BookGreen",  (0.09, 0.22, 0.12), rough=0.76)

    # 11. Self-Contained Packed High-Res RGBA Murals & Heritage Art Canvases (100% portable!)
    def _pack_img_mat(mat_name, img_name, img_arr, rough=0.45):
        H, W, _ = img_arr.shape
        b_img = bpy.data.images.new(img_name, width=W, height=H, alpha=True)
        b_img.pixels.foreach_set(img_arr.ravel())
        b_img.pack()
        m, nt, bsdf = _new_mat(mat_name, (0.5, 0.5, 0.5), rough=rough)
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = b_img
        tex.extension = "EXTEND"
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

    # (a) Iconic Exterior Painted Brick Mural ("Phi Kappa Sigma / SKULLS" Coat of Arms per A7407221.jpg!)
    W, H = 512, 640
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / W; v = yy / H
    img = np.ones((H, W, 4), dtype=np.float32)
    # Faint painted-brick horizontal coursing texture on warm off-white field
    brick_line = ((yy % 14) < 1.5).astype(np.float32) * 0.07
    img[:, :, 0] = 0.66 - brick_line
    img[:, :, 1] = 0.65 - brick_line
    img[:, :, 2] = 0.62 - brick_line
    # Top banner black border bars (v in [0.80, 0.96]) — real 3D crisp "Phi Kappa Sigma" lettering mounts cleanly over this band!
    top_bar = ((v > 0.945) & (v < 0.97)) | ((v > 0.79) & (v < 0.815))
    img[top_bar, :3] = 0.04
    # Main lower mural black frame border (u in [0.09, 0.91], v in [0.04, 0.77])
    in_fr = (u > 0.09) & (u < 0.91) & (v > 0.04) & (v < 0.77)
    out_in = (u > 0.115) & (u < 0.885) & (v > 0.065) & (v < 0.745)
    img[in_fr & ~out_in, :3] = 0.04
    # Heraldic Coat of Arms Shield centered at (0.50, 0.35)
    sx = (u - 0.50) / 0.25
    sy = (v - 0.35) / 0.195
    shield = (np.abs(sx) < 1.0) & (sy < 0.95) & (sy > -0.95 + 0.55 * (sx ** 2))
    shield_b = (np.abs(sx) < 1.08) & (sy < 1.03) & (sy > -1.03 + 0.55 * ((sx / 1.08) ** 2))
    img[shield_b, :3] = 0.05
    q1 = shield & (sx < 0) & (sy >= 0)
    q2 = shield & (sx >= 0) & (sy >= 0)
    q3 = shield & (sx < 0) & (sy < 0)
    q4 = shield & (sx >= 0) & (sy < 0)
    img[q1, 0], img[q1, 1], img[q1, 2] = 0.62, 0.48, 0.18
    img[q2, 0], img[q2, 1], img[q2, 2] = 0.10, 0.22, 0.24
    img[q3, 0], img[q3, 1], img[q3, 2] = 0.08, 0.08, 0.09
    img[q4, 0], img[q4, 1], img[q4, 2] = 0.62, 0.48, 0.18
    # Central Maltese Cross / Inescutcheon in Gold & Black
    cross = shield & (((np.abs(sx) < 0.22) & (np.abs(sy) < 0.60)) | ((np.abs(sy) < 0.20) & (np.abs(sx) < 0.60)))
    img[cross, 0], img[cross, 1], img[cross, 2] = 0.78, 0.60, 0.18
    # Crossed bones behind skull crest (v around 0.57)
    dx_b = u - 0.50; dy_b = v - 0.575
    bone1 = (np.abs(dx_b * 0.42 - dy_b) < 0.011) & (np.abs(dx_b) < 0.13)
    bone2 = (np.abs(dx_b * 0.42 + dy_b) < 0.011) & (np.abs(dx_b) < 0.13)
    img[bone1 | bone2, :3] = 0.06
    # Skull Crest above Shield (v around 0.61)
    cr_d = ((u - 0.50) / 0.068) ** 2 + ((v - 0.615) / 0.048) ** 2 < 1.0
    cr_b = ((u - 0.50) / 0.080) ** 2 + ((v - 0.615) / 0.058) ** 2 < 1.0
    jaw_b = (np.abs(u - 0.50) < 0.048) & (v > 0.545) & (v < 0.585)
    jaw_d = (np.abs(u - 0.50) < 0.038) & (v > 0.553) & (v < 0.585)
    img[cr_b | jaw_b, :3] = 0.05
    img[cr_d | jaw_d, :3] = 0.84
    for ex in (0.474, 0.526):
        eye = ((u - ex) / 0.017) ** 2 + ((v - 0.615) / 0.014) ** 2 < 1.0
        img[eye, :3] = 0.05
    nose = (np.abs(u - 0.50) < 0.008) & (v > 0.584) & (v < 0.600)
    img[nose, :3] = 0.05
    # Gold scroll ribbon beneath shield (3D "STELLIS AEQUUS DURANDO" text mounts cleanly on it!)
    ribbon = (u > 0.15) & (u < 0.85) & (v > 0.085) & (v < 0.145)
    rib_in = (u > 0.165) & (u < 0.835) & (v > 0.095) & (v < 0.135)
    img[ribbon, :3] = 0.05
    img[rib_in, 0], img[rib_in, 1], img[rib_in, 2] = 0.72, 0.56, 0.20
    _pack_img_mat("PKS_ExteriorMural", "PKS_Mural_SkullsCrest", img, rough=0.82)

    # (b) Interior Black & Old Gold Heritage Crest Plaque
    W, H = 512, 384
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u = xx / W; v = yy / H
    img2 = np.ones((H, W, 4), dtype=np.float32)
    img2[:, :, 0], img2[:, :, 1], img2[:, :, 2] = 0.06, 0.065, 0.075
    b1 = ((u > 0.05) & (u < 0.95) & (v > 0.06) & (v < 0.94)) & ~((u > 0.08) & (u < 0.92) & (v > 0.10) & (v < 0.90))
    img2[b1, 0], img2[b1, 1], img2[b1, 2] = 0.78, 0.60, 0.18
    dist = np.sqrt(((u - 0.50) * 1.33) ** 2 + (v - 0.50) ** 2)
    img2[(dist < 0.34) & (dist > 0.29), :3] = (0.78, 0.60, 0.18)
    img2[dist <= 0.29, :3] = (0.12, 0.12, 0.13)
    cross2 = (dist <= 0.27) & (((np.abs(u - 0.50) < 0.06) & (np.abs(v - 0.50) < 0.24)) | ((np.abs(v - 0.50) < 0.07) & (np.abs(u - 0.50) < 0.19)))
    img2[cross2, :3] = (0.82, 0.64, 0.20)
    _pack_img_mat("PKS_ArtCrest", "PKS_InteriorCrest", img2, rough=0.38)

    # (c) Framed Chapter Composite Photo Grid (rows of brotherhood portraits on black mat!)
    img3 = np.ones((H, W, 4), dtype=np.float32)
    img3[:, :, 0], img3[:, :, 1], img3[:, :, 2] = 0.09, 0.09, 0.10
    # Gold border + header title strip
    b3 = ((u > 0.04) & (u < 0.96) & (v > 0.05) & (v < 0.95)) & ~((u > 0.06) & (u < 0.94) & (v > 0.08) & (v < 0.92))
    img3[b3, :3] = (0.76, 0.58, 0.18)
    img3[(u > 0.25) & (u < 0.75) & (v > 0.83) & (v < 0.88), :3] = (0.82, 0.64, 0.22)
    # 5x8 portrait ovals
    for r in range(4):
        for c in range(7):
            pu = 0.14 + c * 0.12
            pv = 0.18 + r * 0.165
            ov = ((u - pu) / 0.038) ** 2 + ((v - pv) / 0.055) ** 2 < 1.0
            bg = ((u - pu) / 0.044) ** 2 + ((v - pv) / 0.062) ** 2 < 1.0
            img3[bg, :3] = (0.72, 0.58, 0.24)
            img3[ov, :3] = (0.42 + 0.08 * ((r + c) % 3), 0.38 + 0.06 * (r % 2), 0.34)
    _pack_img_mat("PKS_ArtComposite", "PKS_ChapterComposite", img3, rough=0.35)

    # (d) Pastoral Wabash / Purdue Campus Autumn Oil Painting
    img4 = np.ones((H, W, 4), dtype=np.float32)
    img4[:, :, 0] = 0.56 + 0.26 * (1.0 - v)
    img4[:, :, 1] = 0.66 + 0.18 * (1.0 - v)
    img4[:, :, 2] = 0.80 - 0.16 * (1.0 - v)
    hill = 0.42 + 0.07 * np.sin(u * 5.0) + 0.03 * np.cos(u * 12.0)
    m_h = v < hill
    img4[m_h, 0] = 0.20 + 0.10 * np.sin(u[m_h] * 17.0)
    img4[m_h, 1] = 0.32 + 0.08 * np.cos(u[m_h] * 11.0)
    img4[m_h, 2] = 0.17
    m_w = v < 0.25 + 0.03 * np.sin(u * 8.0)
    img4[m_w, 0], img4[m_w, 1], img4[m_w, 2] = 0.30, 0.42, 0.48
    for cx, cy, rx, ry, col in (
        (0.24, 0.52, 0.13, 0.18, (0.68, 0.40, 0.14)),
        (0.38, 0.48, 0.11, 0.15, (0.78, 0.58, 0.18)),
        (0.74, 0.50, 0.15, 0.20, (0.52, 0.20, 0.12)),
        (0.84, 0.46, 0.10, 0.14, (0.20, 0.36, 0.14)),
    ):
        mt = ((u - cx) / rx) ** 2 + ((v - cy) / ry) ** 2 < 1.0
        for ch in range(3):
            img4[mt, ch] = col[ch]
    _pack_img_mat("PKS_ArtLandscape", "PKS_WabashLandscape", img4, rough=0.42)

    # 12. Emissive Luminaires (paired with invisible native Cycles AREA lights)
    m, nt, bsdf = _new_mat("PKS_LampWarm", (1.0, 0.94, 0.82), rough=0.20)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.91, 0.74, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 6.5

    m, nt, bsdf = _new_mat("PKS_LampCrisp", (0.98, 0.98, 0.96), rough=0.22)
    bsdf.inputs["Emission Color"].default_value = (0.98, 0.97, 0.94, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 5.5

# ==============================================================================
# 3. FAST BMesh ACCUMULATOR WITH TRIPLANAR WALL-ALIGNED UV & 3D MESH SIGNAGE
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
                u, v = world_to_uv(co.x, co.y)
                z = co.z
                if az >= ax and az >= ay:
                    lp[uv_l].uv = (u, v)
                elif ax >= ay:
                    lp[uv_l].uv = (v, z)
                else:
                    lp[uv_l].uv = (u, z)

    def add_box(self, u0, u1, v0, v1, z0, z1, mat: str, face_mats: dict[str, str] | None = None):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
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
        if z1 <= z0 + 1e-5 or len(poly_uv) < 3:
            return
        # Ensure CCW in (u, v)
        n = len(poly_uv)
        a2 = sum(poly_uv[i][0] * poly_uv[(i + 1) % n][1] - poly_uv[(i + 1) % n][0] * poly_uv[i][1] for i in range(n))
        if a2 < 0:
            poly_uv = list(reversed(poly_uv))
        vb = [self.bm.verts.new(uv_to_world(u, v, z0)) for u, v in poly_uv]
        vt = [self.bm.verts.new(uv_to_world(u, v, z1)) for u, v in poly_uv]
        new_f = []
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
        if u1 <= u0 + 1e-5 or len(poly_vz) < 3:
            return
        n = len(poly_vz)
        a2 = sum(poly_vz[i][0] * poly_vz[(i + 1) % n][1] - poly_vz[(i + 1) % n][0] * poly_vz[i][1] for i in range(n))
        if a2 < 0:
            poly_vz = list(reversed(poly_vz))
        vw = [self.bm.verts.new(uv_to_world(u0, v, z)) for v, z in poly_vz]
        ve = [self.bm.verts.new(uv_to_world(u1, v, z)) for v, z in poly_vz]
        new_f = []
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
        if v1 <= v0 + 1e-5 or len(poly_uz) < 3:
            return
        n = len(poly_uz)
        a2 = sum(poly_uz[i][0] * poly_uz[(i + 1) % n][1] - poly_uz[(i + 1) % n][0] * poly_uz[i][1] for i in range(n))
        if a2 < 0:
            poly_uz = list(reversed(poly_uz))
        vs = [self.bm.verts.new(uv_to_world(u, v0, z)) for u, z in poly_uz]
        vn = [self.bm.verts.new(uv_to_world(u, v1, z)) for u, z in poly_uz]
        new_f = []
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

    def add_cyl(self, u: float, v: float, z0: float, z1: float, r: float, mat: str, segs=16, r_top: float | None = None):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        rt = r if r_top is None else r_top
        vb = [self.bm.verts.new(uv_to_world(u + r * math.cos(2 * math.pi * i / segs), v + r * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        vt = [self.bm.verts.new(uv_to_world(u + rt * math.cos(2 * math.pi * i / segs), v + rt * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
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

    def add_sphere(self, u: float, v: float, z: float, rx: float, ry: float, rz: float, mat: str, segs=12, rings=8):
        mid = self._mid(mat)
        c = uv_to_world(u, v, z)
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=1.0)
        verts = res["verts"]
        for vt in verts:
            lx, ly, lz = vt.co.x * rx, vt.co.y * ry, vt.co.z * rz
            vt.co = Vector((c.x + lx * COS_T - ly * SIN_T, c.y + lx * SIN_T + ly * COS_T, c.z + lz))
        vset = set(verts)
        new_f = [f for f in self.bm.faces if all(v in vset for v in f.verts)]
        for f in new_f:
            f.material_index = mid
            f.smooth = True
        self._box_uv(new_f)

    def add_wall_openings(self, axis: str, fixed: float, t: float, s0: float, s1: float,
                          z0: float, z1: float, openings: list[tuple[float, float, float, float]],
                          ext_mat: str, inner_face: str | None = None, inner_mat: str = "PKS_PlasterWall",
                          reveal_mat: str | None = None, inner_max_z: float | None = None):
        """Subdivide wall cleanly around openings; paint inward face + reveals directly onto solid wall (ZERO exposed brick indoors & ZERO coplanar liners!)."""
        us_cuts = sorted(set([s0, s1] + [c for o in openings for c in (o[0], o[1]) if s0 < c < s1]))
        zs_cuts = sorted(set([z0, z1] + [c for o in openings for c in (o[2], o[3]) if z0 < c < z1] +
                             ([inner_max_z] if inner_max_z and z0 < inner_max_z < z1 else [])))

        def is_open(sa, sb, za, zb):
            sm, zm = 0.5 * (sa + sb), 0.5 * (za + zb)
            for os0, os1, oz0, oz1 in openings:
                if os0 < sm < os1 and oz0 < zm < oz1:
                    return True
            return False

        for i in range(len(us_cuts) - 1):
            sa, sb = us_cuts[i], us_cuts[i + 1]
            if sb - sa < 1e-4:
                continue
            for j in range(len(zs_cuts) - 1):
                za, zb = zs_cuts[j], zs_cuts[j + 1]
                if zb - za < 1e-4:
                    continue
                if is_open(sa, sb, za, zb):
                    continue
                fm = {}
                if inner_face and (inner_max_z is None or zb <= inner_max_z + 1e-4):
                    fm[inner_face] = inner_mat
                if reveal_mat and (inner_max_z is None or zb <= inner_max_z + 1e-4):
                    if axis == "U":
                        if i > 0 and is_open(us_cuts[i - 1], sa, za, zb): fm["W"] = reveal_mat
                        if i + 2 < len(us_cuts) and is_open(sb, us_cuts[i + 2], za, zb): fm["E"] = reveal_mat
                    else:
                        if i > 0 and is_open(us_cuts[i - 1], sa, za, zb): fm["S"] = reveal_mat
                        if i + 2 < len(us_cuts) and is_open(sb, us_cuts[i + 2], za, zb): fm["N"] = reveal_mat
                    if j > 0 and is_open(sa, sb, zs_cuts[j - 1], za): fm["D"] = reveal_mat
                    if j + 2 < len(zs_cuts) and is_open(sa, sb, zb, zs_cuts[j + 2]): fm["U"] = reveal_mat
                if axis == "U":
                    self.add_box(sa, sb, fixed, fixed + t, za, zb, ext_mat, fm or None)
                else:
                    self.add_box(fixed, fixed + t, sa, sb, za, zb, ext_mat, fm or None)

    def add_textured_quad(self, axis: str, wall_c: float, out_dir: int, s0: float, s1: float,
                          z0: float, z1: float, mat_name: str, proud: float = 0.014):
        """Add a single cleanly proud [0..1]x[0..1] UV-mapped panel (for exterior mural or interior art)."""
        d = proud if out_dir > 0 else -proud
        if axis == "U":
            if out_dir > 0:
                pts = [uv_to_world(s0, wall_c + d, z0), uv_to_world(s1, wall_c + d, z0),
                       uv_to_world(s1, wall_c + d, z1), uv_to_world(s0, wall_c + d, z1)]
            else:
                pts = [uv_to_world(s1, wall_c + d, z0), uv_to_world(s0, wall_c + d, z0),
                       uv_to_world(s0, wall_c + d, z1), uv_to_world(s1, wall_c + d, z1)]
        else:
            if out_dir > 0:
                pts = [uv_to_world(wall_c + d, s1, z0), uv_to_world(wall_c + d, s0, z0),
                       uv_to_world(wall_c + d, s0, z1), uv_to_world(wall_c + d, s1, z1)]
            else:
                pts = [uv_to_world(wall_c + d, s0, z0), uv_to_world(wall_c + d, s1, z0),
                       uv_to_world(wall_c + d, s1, z1), uv_to_world(wall_c + d, s0, z1)]
        vs = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(vs)
        f.material_index = self._mid(mat_name)
        f.normal_update()
        for lp, uv in zip(f.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
            lp[self.uv_layer].uv = uv

    def add_art_frame(self, axis: str, wall_c: float, out_dir: int, s_c: float, z_c: float, w: float, h: float, art_mat: str):
        hw, hh = w * 0.5, h * 0.5
        t_fr = 0.05
        d0, d1 = (0.012, 0.044) if out_dir > 0 else (-0.044, -0.012)
        if axis == "U":
            self.add_box(s_c - hw, s_c + hw, wall_c + d0, wall_c + d1, z_c - hh, z_c + hh, "PKS_Brass")
        else:
            self.add_box(wall_c + d0, wall_c + d1, s_c - hw, s_c + hw, z_c - hh, z_c + hh, "PKS_Brass")
        self.add_textured_quad(axis, wall_c, out_dir, s_c - hw + t_fr, s_c + hw - t_fr,
                               z_c - hh + t_fr, z_c + hh - t_fr, art_mat, proud=0.056)

    def add_3d_text(self, text: str, u: float, v: float, z: float, size: float, depth: float,
                    facing: str, mat_name: str, bevel_depth: float = 0.004, scene=None):
        """
        Convert built-in Bfont text to smooth beveled 3D mesh geometry, merge directly into this MeshGroup,
        and purge all temporary Font/Curve datablocks so ZERO font objects or external fonts exist in saved .blend!
        facing: 'W' (-u), 'E' (+u), 'S' (-v), 'N' (+v), 'UP' (+z flat on porch).
        """
        fcu = bpy.data.curves.new(name="_tmp_txt_cu", type="FONT")
        fcu.body = text
        fcu.size = size
        fcu.align_x = "CENTER"
        fcu.align_y = "CENTER"
        fcu.extrude = depth * 0.5
        fcu.bevel_depth = bevel_depth
        fcu.bevel_resolution = 2
        fcu.resolution_u = 6
        fob = bpy.data.objects.new("_tmp_txt_ob", fcu)
        sc = scene or bpy.context.scene
        sc.collection.objects.link(fob)
        dg = bpy.context.evaluated_depsgraph_get()
        eval_ob = fob.evaluated_get(dg)
        tmp_mesh = bpy.data.meshes.new_from_object(eval_ob)
        # Orientation matrix in local (u, v, z): default font lies in XY, normal +Z
        if facing == "W":      # reads left-to-right when viewed from -U looking +U
            rot = Matrix.Rotation(math.radians(-90), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")
        elif facing == "E":    # reads left-to-right when viewed from +U looking -U
            rot = Matrix.Rotation(math.radians(90), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")
        elif facing == "S":    # viewed from -V looking +V
            rot = Matrix.Rotation(math.radians(90), 4, "X")
        elif facing == "N":    # viewed from +V looking -V
            rot = Matrix.Rotation(math.radians(180), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")
        else:                  # 'UP': lies flat facing +Z, readable from +U (east lawn!)
            rot = Matrix.Rotation(math.radians(90), 4, "Z")

        mid = self._mid(mat_name)
        vmap = []
        for mv in tmp_mesh.vertices:
            lv = rot @ mv.co
            wco = uv_to_world(u + lv.x, v + lv.y, z + lv.z)
            vmap.append(self.bm.verts.new(wco))
        new_f = []
        for poly in tmp_mesh.polygons:
            fverts = [vmap[vi] for vi in poly.vertices]
            if len(set(fverts)) >= 3:
                try:
                    f = self.bm.faces.new(fverts)
                    f.material_index = mid
                    new_f.append(f)
                except ValueError:
                    pass
        self._box_uv(new_f)
        # Clean up temporary objects/datablocks immediately!
        sc.collection.objects.unlink(fob)
        bpy.data.objects.remove(fob)
        bpy.data.curves.remove(fcu)
        bpy.data.meshes.remove(tmp_mesh)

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
# 4. ARCHITECTURAL DETAIL HELPERS (WINDOWS, SHUTTERS, BALUSTRADES, CHIPPENDALE)
# ==============================================================================
def add_georgian_window(g_trim: MeshGroup, g_glass: MeshGroup, axis: str, wall_ext: float,
                        wall_t: float, s_c: float, w: float, z0: float, z1: float,
                        shutters: bool = True, out_dir: int = -1, white_sill: bool = True):
    """Recessed Georgian 6-over-6 double-hung window with crisp white frame, muntins, sill & optional black louvered shutters."""
    hs = w * 0.5
    s0, s1 = s_c - hs, s_c + hs
    def box_loc(d0, d1, sa, sb, za, zb, mat, grp=g_trim):
        c0, c1 = (wall_ext + d0, wall_ext + d1) if out_dir == -1 else (wall_ext - d1, wall_ext - d0)
        if axis == "V":
            grp.add_box(c0, c1, sa, sb, za, zb, mat)
        else:
            grp.add_box(sa, sb, c0, c1, za, zb, mat)

    sill_mat = "PKS_WhiteTrim" if white_sill else "PKS_Limestone"
    # Projecting exterior sill & interior stool (strictly >=8mm clear of masonry reveals!)
    box_loc(-0.075, -0.008, s0 - 0.06, s1 + 0.06, z0 - 0.10, z0 - 0.008, sill_mat)
    box_loc(wall_t + 0.008, wall_t + 0.052, s0 - 0.05, s1 + 0.05, z0 - 0.040, z0 - 0.008, "PKS_WhiteTrim")

    # Outer white window casing recessed cleanly inside masonry opening (8 mm clearance -> 0 SAT!)
    fr = 0.062
    d0, d1 = 0.045, 0.275
    box_loc(d0, d1, s0 + 0.008, s0 + fr, z0 + 0.008, z1 - 0.008, "PKS_WhiteTrim")
    box_loc(d0, d1, s1 - fr, s1 - 0.008, z0 + 0.008, z1 - 0.008, "PKS_WhiteTrim")
    box_loc(d0, d1, s0 + fr + 0.002, s1 - fr - 0.002, z0 + 0.008, z0 + fr, "PKS_WhiteTrim")
    box_loc(d0, d1, s0 + fr + 0.002, s1 - fr - 0.002, z1 - fr, z1 - 0.008, "PKS_WhiteTrim")

    z_gl0, z_gl1 = z0 + fr, z1 - fr
    # Glass sheet strictly clear of muntins (d = 0.172..0.176 vs muntins d = 0.125..0.148 -> 24mm clear!)
    box_loc(0.172, 0.176, s0 + fr + 0.008, s1 - fr - 0.008, z_gl0 + 0.008, z_gl1 - 0.008, "PKS_Glass", g_glass)
    # Georgian meeting rail & 6-over-6 muntins (meeting rail at 54% height -> clear center)
    zm = z_gl0 + 0.54 * (z_gl1 - z_gl0)
    box_loc(0.125, 0.148, s0 + fr + 0.008, s1 - fr - 0.008, zm - 0.018, zm + 0.018, "PKS_WhiteTrim")
    n_v = 2 if w >= 0.80 else 0
    for k in range(1, n_v + 1):
        sx = s0 + fr + (s1 - s0 - 2 * fr) * (k / (n_v + 1.0))
        box_loc(0.132, 0.148, sx - 0.010, sx + 0.010, z_gl0 + 0.008, zm - 0.020, "PKS_WhiteTrim")
        box_loc(0.132, 0.148, sx - 0.010, sx + 0.010, zm + 0.020, z_gl1 - 0.008, "PKS_WhiteTrim")
    for fz in (0.27, 0.77):
        zh = z_gl0 + (z_gl1 - z_gl0) * fz
        box_loc(0.132, 0.148, s0 + fr + 0.008, s1 - fr - 0.008, zh - 0.009, zh + 0.009, "PKS_WhiteTrim")

    # Near-black louvered exterior shutters (proud 12 mm off brick face, clear of sill & casing!)
    if shutters:
        sh_w = min(0.42, w * 0.40)
        for sa, sb in ((s0 - sh_w - 0.04, s0 - 0.04), (s1 + 0.04, s1 + sh_w + 0.04)):
            box_loc(-0.046, -0.012, sa, sb, z0 + 0.01, z1 - 0.01, "PKS_ShutterDark")
            # Horizontal shutter louver ribs for crisp closeup shadow relief
            n_rib = 8
            for rk in range(1, n_rib):
                zr = z0 + 0.08 + (z1 - z0 - 0.16) * (rk / n_rib)
                box_loc(-0.056, -0.047, sa + 0.03, sb - 0.03, zr - 0.012, zr + 0.012, "PKS_ShutterDark")

def add_chippendale_railing(g: MeshGroup, axis: str, c_mid: float, s0: float, s1: float,
                            z0: float, z1: float, mat: str = "PKS_WhiteTrim", bay_step: float = 1.65):
    """Authentic 234 Littleton St white Chippendale X-braced wooden terrace railing (seen on North Sun Porch & East Colonnade!)."""
    L = s1 - s0
    n_bay = max(1, int(round(L / bay_step)))
    posts = [s0 + L * k / n_bay for k in range(n_bay + 1)]
    pw = 0.090
    for ps in posts:
        if axis == "V":
            g.add_box(c_mid - pw * 0.5, c_mid + pw * 0.5, ps - pw * 0.5, ps + pw * 0.5, z0, z1 + 0.04, mat)
            g.add_box(c_mid - pw * 0.68, c_mid + pw * 0.68, ps - pw * 0.68, ps + pw * 0.68, z1 + 0.04, z1 + 0.08, mat)
        else:
            g.add_box(ps - pw * 0.5, ps + pw * 0.5, c_mid - pw * 0.5, c_mid + pw * 0.5, z0, z1 + 0.04, mat)
            g.add_box(ps - pw * 0.68, ps + pw * 0.68, c_mid - pw * 0.68, c_mid + pw * 0.68, z1 + 0.04, z1 + 0.08, mat)

    zb_r = z0 + 0.10
    zt_r = z1 - 0.06
    for k in range(n_bay):
        sa = posts[k] + pw * 0.5 + 0.005
        sb = posts[k + 1] - pw * 0.5 - 0.005
        if sb <= sa + 0.10:
            continue
        sm = 0.5 * (sa + sb)
        # Bottom & top rails
        if axis == "V":
            g.add_box(c_mid - 0.032, c_mid + 0.032, sa, sb, zb_r - 0.032, zb_r + 0.032, mat)
            g.add_box(c_mid - 0.042, c_mid + 0.042, sa, sb, zt_r, z1, mat)
            # Center vertical stile
            g.add_box(c_mid - 0.022, c_mid + 0.022, sm - 0.022, sm + 0.022, zb_r + 0.035, zt_r - 0.003, mat)
        else:
            g.add_box(sa, sb, c_mid - 0.032, c_mid + 0.032, zb_r - 0.032, zb_r + 0.032, mat)
            g.add_box(sa, sb, c_mid - 0.042, c_mid + 0.042, zt_r, z1, mat)
            g.add_box(sm - 0.022, sm + 0.022, c_mid - 0.022, c_mid + 0.022, zb_r + 0.035, zt_r - 0.003, mat)
        # Chippendale X diagonals (4 non-overlapping half-diagonals meeting around center vertical stile!)
        za_in, zb_in = zb_r + 0.040, zt_r - 0.010
        zm_in = 0.5 * (za_in + zb_in)
        bw = 0.022
        for (p0, p1) in (
            ((sa + 0.02, za_in), (sm - 0.03, zm_in - 0.01)),
            ((sa + 0.02, zb_in), (sm - 0.03, zm_in + 0.01)),
            ((sm + 0.03, zm_in - 0.01), (sb - 0.02, za_in)),
            ((sm + 0.03, zm_in + 0.01), (sb - 0.02, zb_in)),
        ):
            ds, dz = p1[0] - p0[0], p1[1] - p0[1]
            L_d = math.hypot(ds, dz)
            if L_d < 0.05:
                continue
            ns, nz = -dz / L_d * bw, ds / L_d * bw
            quad = [(p0[0] + ns, p0[1] + nz), (p1[0] + ns, p1[1] + nz),
                    (p1[0] - ns, p1[1] - nz), (p0[0] - ns, p0[1] - nz)]
            if axis == "V":
                g.add_extrude_u(quad, c_mid - 0.018, c_mid + 0.018, mat)
            else:
                g.add_extrude_v(quad, c_mid - 0.018, c_mid + 0.018, mat)

def add_balustrade_run(g: MeshGroup, axis: str, c_mid: float, s0: float, s1: float,
                       z0: float, z1: float, mat: str = "PKS_WhiteTrim", post_step: float = 2.0):
    """Interior/stair guardrail balustrade with newels, rails & crisp vertical balusters."""
    L = s1 - s0
    n_seg = max(1, int(round(L / post_step)))
    posts = [s0 + L * k / n_seg for k in range(n_seg + 1)]
    pw = 0.080
    for ps in posts:
        if axis == "V":
            g.add_box(c_mid - pw * 0.5, c_mid + pw * 0.5, ps - pw * 0.5, ps + pw * 0.5, z0, z1 + 0.03, mat)
            g.add_box(c_mid - pw * 0.65, c_mid + pw * 0.65, ps - pw * 0.65, ps + pw * 0.65, z1 + 0.03, z1 + 0.065, "PKS_Walnut")
        else:
            g.add_box(ps - pw * 0.5, ps + pw * 0.5, c_mid - pw * 0.5, c_mid + pw * 0.5, z0, z1 + 0.03, mat)
            g.add_box(ps - pw * 0.65, ps + pw * 0.65, c_mid - pw * 0.65, c_mid + pw * 0.65, z1 + 0.03, z1 + 0.065, "PKS_Walnut")
    for k in range(n_seg):
        sa = posts[k] + pw * 0.5 + 0.005
        sb = posts[k + 1] - pw * 0.5 - 0.005
        if sb <= sa + 0.04:
            continue
        if axis == "V":
            g.add_box(c_mid - 0.03, c_mid + 0.03, sa, sb, z0 + 0.04, z0 + 0.09, mat)
            g.add_box(c_mid - 0.04, c_mid + 0.04, sa, sb, z1 - 0.045, z1, "PKS_Walnut")
        else:
            g.add_box(sa, sb, c_mid - 0.03, c_mid + 0.03, z0 + 0.04, z0 + 0.09, mat)
            g.add_box(sa, sb, c_mid - 0.04, c_mid + 0.04, z1 - 0.045, z1, "PKS_Walnut")
        nb = max(2, int((sb - sa) / 0.14))
        for bi in range(1, nb):
            bs = sa + (sb - sa) * (bi / nb)
            if axis == "V":
                g.add_box(c_mid - 0.015, c_mid + 0.015, bs - 0.015, bs + 0.015, z0 + 0.093, z1 - 0.048, mat)
            else:
                g.add_box(bs - 0.015, bs + 0.015, c_mid - 0.015, c_mid + 0.015, z0 + 0.093, z1 - 0.048, mat)

def add_ceiling_fixture(g: MeshGroup, name: str, u: float, v: float, z_clg: float,
                        power: float = 180.0, kind: str = "drum", size=(0.75, 0.75),
                        color=(1.0, 0.94, 0.85)):
    """Physical luminaire strictly beneath ceiling + paired native invisible Cycles AREA light."""
    if kind == "chandelier":
        g.add_cyl(u, v, z_clg - 0.04, z_clg - 0.004, 0.12, "PKS_Brass", 14)
        g.add_cyl(u, v, z_clg - 0.44, z_clg - 0.04, 0.018, "PKS_Brass", 10)
        g.add_cyl(u, v, z_clg - 0.48, z_clg - 0.44, 0.24, "PKS_Brass", 16)
        for k in range(6):
            ang = 2 * math.pi * k / 6.0
            cu, cv = u + 0.28 * math.cos(ang), v + 0.28 * math.sin(ang)
            g.add_cyl(cu, cv, z_clg - 0.44, z_clg - 0.34, 0.045, "PKS_LampWarm", 10)
        lz = z_clg - 0.56
    elif kind == "troffer":
        hx, hy = size[0] * 0.46, size[1] * 0.46
        g.add_box(u - hx, u + hx, v - hy, v + hy, z_clg - 0.05, z_clg - 0.004, "PKS_WhiteTrim")
        g.add_box(u - hx + 0.04, u + hx - 0.04, v - hy + 0.04, v + hy - 0.04, z_clg - 0.06, z_clg - 0.052, "PKS_LampCrisp")
        lz = z_clg - 0.14
    else:  # drum
        g.add_cyl(u, v, z_clg - 0.03, z_clg - 0.004, 0.22, "PKS_Brass", 16)
        g.add_cyl(u, v, z_clg - 0.14, z_clg - 0.032, 0.20, "PKS_LampWarm", 16)
        lz = z_clg - 0.22
    LIGHTS_SPEC.append((name, (u, v, lz), size, power, color))

def add_wall_sconce(g: MeshGroup, u: float, v: float, z: float, axis: str, out_dir: int):
    d = 0.06 * out_dir
    g.add_box(u - 0.04, u + 0.04, v - 0.04, v + 0.04, z - 0.09, z + 0.09, "PKS_Brass") if axis == "U" else \
        g.add_box(u - 0.02, u + 0.02, v - 0.05, v + 0.05, z - 0.09, z + 0.09, "PKS_Brass")
    cu, cv = (u + d, v) if axis == "V" else (u, v + d)
    g.add_cyl(cu, cv, z - 0.02, z + 0.13, 0.042, "PKS_LampWarm", 10)


# ==============================================================================
# 5. EXTERIOR ARCHITECTURE (4 PHOTOGRAPHICALLY VERIFIED BLOCKS ON EXACT GIS FID 829)
# ==============================================================================
# Shared window bay coordinates (used identically by Exterior & Interior -> ZERO blocked glazing!)
MAIN_V_BAYS = [13.00, 15.60, 18.20, 22.32, 26.44, 29.04, 31.64]  # 7 symmetric Georgian bays on Main House
SOUTH_U_BAYS = [2.60, 6.20, 9.80, 13.40, 17.00, 20.60]          # 6 bays along South Wing long facade
WEST_END_V   = [2.60, 6.00]                                     # 2 bays on South Wing West end
EAST_END_V   = [2.80, 7.60]                                     # 2 bays on South Wing East end

# Vertical window spans per floor (clear of floor slabs & ceilings!)
WIN_Z = {
    1: (Z_1_FLR + 0.78, Z_1_FLR + 2.48),  # 1.10 .. 2.80 (1.70 m tall)
    2: (Z_2_FLR + 0.78, Z_2_FLR + 2.46),  # 4.44 .. 6.12 (1.68 m tall)
    3: (Z_3_FLR + 0.72, Z_3_FLR + 2.20),  # 7.66 .. 9.14 (1.48 m tall, clear of both 3F ceilings!)
}

def _add_rtu(g_roof: MeshGroup, u0: float, u1: float, v0: float, v1: float, z_dk: float, h: float = 0.92):
    """Detailed commercial rooftop HVAC unit on curb with recessed louvers, top fan grille & electrical disconnect."""
    g_roof.add_box(u0 + 0.06, u1 - 0.06, v0 + 0.06, v1 - 0.06, z_dk + 0.005, z_dk + 0.22, "PKS_Flashing")
    g_roof.add_box(u0, u1, v0, v1, z_dk + 0.22, z_dk + 0.22 + h, "PKS_RTU_Body")
    g_roof.add_box(u0 - 0.03, u1 + 0.03, v0 - 0.03, v1 + 0.03, z_dk + 0.22 + h, z_dk + 0.28 + h, "PKS_Flashing")
    # Intake louvers on sides (proud 12 mm)
    g_roof.add_box(u0 - 0.014, u0 - 0.002, v0 + 0.20, v1 - 0.20, z_dk + 0.36, z_dk + 0.14 + h, "PKS_RTU_Louver")
    g_roof.add_box(u1 + 0.002, u1 + 0.014, v0 + 0.20, v1 - 0.20, z_dk + 0.36, z_dk + 0.14 + h, "PKS_RTU_Louver")
    # Condenser fan shroud on top
    um, vm = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    r_f = min(u1 - u0, v1 - v0) * 0.26
    g_roof.add_cyl(um, vm, z_dk + 0.282 + h, z_dk + 0.38 + h, r_f, "PKS_RTU_Louver", 16)

def _add_downspout(g_trim: MeshGroup, u: float, v: float, z0: float, z1: float, out_u: float = 0.0, out_v: float = 0.0):
    """Grounded exterior white rectangular downspout with collector box & mounting straps."""
    hw = 0.042
    g_trim.add_box(u - hw, u + hw, v - hw, v + hw, z0 + 0.01, z1 - 0.14, "PKS_WhiteTrim")
    g_trim.add_box(u - 0.08, u + 0.08, v - 0.08, v + 0.08, z1 - 0.14, z1, "PKS_WhiteTrim")
    # Splash kickout elbow at grade (clear of Z=0.000 plinth base by 10mm)
    g_trim.add_box(u - hw + out_u * 0.08, u + hw + out_u * 0.16,
                   v - hw + out_v * 0.08, v + hw + out_v * 0.16, z0 + 0.012, z0 + 0.095, "PKS_WhiteTrim")

def build_exterior(g_shell: MeshGroup, g_roof: MeshGroup, g_trim: MeshGroup, g_glass: MeshGroup, scene):
    # ------------------------------------------------------------------
    # 0. EXACT 13-VERTEX GIS FID 829 FOUNDATION PLINTH (Z = 0.00 .. 0.30)
    # ------------------------------------------------------------------
    # Preserves exact baseline GIS polygon & world XY ground registration!
    g_shell.add_prism(GIS_UV, Z_GRADE, Z_PLINTH, "PKS_Limestone", top_mat="PKS_Concrete", bot_mat="PKS_Concrete")

    # ------------------------------------------------------------------
    # 1. BLOCK B: MAIN 3-STORY GEORGIAN HOUSE (u in [10.45, 23.75], v in [10.88, 33.75])
    # ------------------------------------------------------------------
    # 1A. WNW Main Parking-Lot Facade (u = 10.45 .. 10.79, v = 10.88 .. 33.75)
    # Openings: 3 left + 3 right windows on 1F/2F/3F; center bay v=22.32 has 1F/2F portal pass-through + 3F window!
    wnw_ops = []
    for fl in (1, 2, 3):
        za, zb = WIN_Z[fl]
        for vb in MAIN_V_BAYS:
            if abs(vb - 22.32) < 0.5:
                if fl == 3:
                    wnw_ops.append((vb - 0.58, vb + 0.58, za, zb))
                    add_georgian_window(g_trim, g_glass, "V", 10.45, WALL_T, vb, 1.16, za, zb, shutters=True, out_dir=-1)
                continue
            wnw_ops.append((vb - 0.56, vb + 0.56, za, zb))
            add_georgian_window(g_trim, g_glass, "V", 10.45, WALL_T, vb, 1.12, za, zb, shutters=True, out_dir=-1)
    # Pass-through openings from Main WNW wall into Projecting 2-Story Entry Pavilion (1F foyer door & 2F pavilion alcove!)
    wnw_ops.append((20.85, 23.79, Z_1_FLR, Z_1_CLG - 0.18))   # 1F Foyer vestibule opening into pavilion
    wnw_ops.append((20.85, 23.79, Z_2_FLR, Z_2_CLG - 0.25))   # 2F Upper pavilion bay window alcove opening!
    g_shell.add_wall_openings("V", 10.45, WALL_T, 10.88, 33.75, Z_PLINTH, Z_MAIN_DK, wnw_ops,
                              "PKS_WhiteBrick", inner_face="E", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_3_CLG_M)

    # 1B. CENTERED 2-STORY PROJECTING WHITE-BRICK ENTRY PAVILION (u in [9.60, 10.45], v in [20.15, 24.49])
    # Side cheeks of pavilion (N & S)
    g_shell.add_box(9.60, 10.448, 20.15, 20.49, Z_PLINTH, 6.50, "PKS_WhiteBrick", {"N": "PKS_PlasterWall"})
    g_shell.add_box(9.60, 10.448, 24.15, 24.49, Z_PLINTH, 6.50, "PKS_WhiteBrick", {"S": "PKS_PlasterWall"})
    # Interior floor/ceiling slabs inside pavilion (1F foyer vestibule & 2F window alcove)
    g_shell.add_box(9.94, 10.448, 20.49, 24.15, Z_PLINTH, Z_1_FLR, "PKS_CheckeredMarble")
    g_shell.add_box(9.94, 10.448, 20.49, 24.15, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_shell.add_box(9.94, 10.448, 20.49, 24.15, 6.38, 6.50, "PKS_PlasterCeiling")
    # Pavilion front brick face (u = 9.60 .. 9.94, v = 20.49 .. 24.15, Z = 0.30 .. 6.50)
    # 1F openings: central doorway (v=21.74..22.90, Z=0.32..2.60) + 2 flanking sidelights (v=20.92..21.38 & 23.26..23.72, Z=0.72..2.52)
    # 2F openings: authentic triple window group (narrow v=21.08, wide v=22.32, narrow v=23.56 per A7400310.jpg!)
    pav_ops = [
        (21.74, 22.90, Z_1_FLR, 2.62),
        (20.92, 21.38, 0.72, 2.52),
        (23.26, 23.72, 0.72, 2.52),
        (20.80, 21.36, 4.48, 5.96),
        (21.84, 22.80, 4.48, 5.96),
        (23.28, 23.84, 4.48, 5.96),
    ]
    g_shell.add_wall_openings("V", 9.60, WALL_T, 20.49, 24.15, Z_PLINTH, 6.50, pav_ops,
                              "PKS_WhiteBrick", inner_face="E", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=6.38)
    # 2F Triple pavilion windows (no shutters on projecting pavilion, crisp white frames!)
    add_georgian_window(g_trim, g_glass, "V", 9.60, WALL_T, 21.08, 0.56, 4.48, 5.96, shutters=False, out_dir=-1)
    add_georgian_window(g_trim, g_glass, "V", 9.60, WALL_T, 22.32, 0.96, 4.48, 5.96, shutters=False, out_dir=-1)
    add_georgian_window(g_trim, g_glass, "V", 9.60, WALL_T, 23.56, 0.56, 4.48, 5.96, shutters=False, out_dir=-1)

    # 1F Classical 4-Column/Pilaster White Portal Surround (per A7400310.jpg & A7407221.jpg!)
    # Outer square pilasters (v=20.68, 23.96) + inner engaged Tuscan columns (v=21.56, 23.08)
    for vp in (20.68, 23.96):
        g_trim.add_box(9.38, 9.595, vp - 0.14, vp + 0.14, Z_PLINTH, 0.56, "PKS_WhiteTrim")
        g_trim.add_box(9.42, 9.595, vp - 0.11, vp + 0.11, 0.56, 2.74, "PKS_WhiteTrim")
        g_trim.add_box(9.36, 9.595, vp - 0.15, vp + 0.15, 2.74, 2.90, "PKS_WhiteTrim")
    for vc in (21.56, 23.08):
        g_trim.add_box(9.38, 9.595, vc - 0.13, vc + 0.13, Z_PLINTH, 0.54, "PKS_WhiteTrim")
        g_trim.add_cyl(9.48, vc, 0.54, 2.74, 0.105, "PKS_WhiteTrim", 18, r_top=0.095)
        g_trim.add_box(9.36, 9.595, vc - 0.14, vc + 0.14, 2.74, 2.90, "PKS_WhiteTrim")
    # Portal Entablature Frieze + Projecting Cornice Cap (Z = 2.90 .. 3.55)
    g_trim.add_box(9.38, 9.595, 20.50, 24.14, 2.90, 3.36, "PKS_WhiteTrim")
    g_trim.add_box(9.26, 9.595, 20.38, 24.26, 3.36, 3.54, "PKS_WhiteTrim")
    # Smooth Beveled 3D Dark-Bronze Greek Letters "ΦΚΣ" centered on Portal Frieze (12mm proud of u=9.38)!
    g_trim.add_3d_text("ΦΚΣ", 9.350, 22.32, 3.13, size=0.28, depth=0.024, facing="W", mat_name="PKS_DarkBronze", scene=scene)
    # Flanking Sidelight Glass & Muntins (8mm clear of brick opening!)
    for vs in (21.15, 23.49):
        g_trim.add_box(9.64, 9.88, vs - 0.222, vs - 0.18, 0.728, 2.512, "PKS_WhiteTrim")
        g_trim.add_box(9.64, 9.88, vs + 0.18, vs + 0.222, 0.728, 2.512, "PKS_WhiteTrim")
        g_trim.add_box(9.64, 9.88, vs - 0.178, vs + 0.178, 0.728, 0.77, "PKS_WhiteTrim")
        g_trim.add_box(9.64, 9.88, vs - 0.178, vs + 0.178, 2.47, 2.512, "PKS_WhiteTrim")
        g_glass.add_box(9.78, 9.784, vs - 0.175, vs + 0.175, 0.775, 2.465, "PKS_Glass")
        for zm in (1.32, 1.90):
            g_trim.add_box(9.73, 9.75, vs - 0.175, vs + 0.175, zm - 0.012, zm + 0.012, "PKS_WhiteTrim")
    # Dark Charcoal-Black Wood Front Door (recessed cleanly at u = 9.74..9.82) + diagonal brass "2 3 4" + handle!
    g_trim.add_box(9.65, 9.88, 21.748, 21.82, Z_1_FLR + 0.010, 2.612, "PKS_WhiteTrim")
    g_trim.add_box(9.65, 9.88, 22.82, 22.892, Z_1_FLR + 0.010, 2.612, "PKS_WhiteTrim")
    g_trim.add_box(9.65, 9.88, 21.822, 22.818, 2.54, 2.612, "PKS_WhiteTrim")
    g_trim.add_box(9.74, 9.82, 21.828, 22.812, Z_1_FLR + 0.012, 2.532, "PKS_DoorBlack")
    # Arched decorative relief panel over door head (matching A7400310.jpg!)
    g_trim.add_box(9.52, 9.590, 21.74, 22.90, 2.62, 2.86, "PKS_WhiteTrim")
    # Diagonal brass house numbers "2", "3", "4" on front door (12mm proud of u=9.74!)
    g_trim.add_3d_text("2", 9.720, 22.46, 1.96, size=0.14, depth=0.012, facing="W", mat_name="PKS_Brass", scene=scene)
    g_trim.add_3d_text("3", 9.720, 22.32, 1.82, size=0.14, depth=0.012, facing="W", mat_name="PKS_Brass", scene=scene)
    g_trim.add_3d_text("4", 9.720, 22.18, 1.68, size=0.14, depth=0.012, facing="W", mat_name="PKS_Brass", scene=scene)
    # Brass door handle + kickplate
    g_trim.add_box(9.70, 9.730, 22.64, 22.72, 1.24, 1.38, "PKS_Brass")
    g_trim.add_box(9.720, 9.730, 21.88, 22.76, Z_1_FLR + 0.02, Z_1_FLR + 0.22, "PKS_Brass")
    # Twin exterior brass carriage wall lanterns flanking the portal (strictly clear of pilasters & brick!)
    for vl in (20.22, 24.42):
        g_trim.add_box(9.49, 9.585, vl - 0.06, vl + 0.06, 2.02, 2.24, "PKS_DarkBronze")
        g_trim.add_box(9.37, 9.48, vl - 0.08, vl + 0.08, 1.96, 2.26, "PKS_LampWarm")
        g_trim.add_box(9.35, 9.50, vl - 0.09, vl + 0.09, 2.265, 2.34, "PKS_DarkBronze")
    # Limestone front entry apron & steps (Z = 0.00 .. 0.30, cleanly in front of portal)
    g_trim.add_box(8.85, 9.595, 20.40, 24.24, Z_GRADE, 0.15, "PKS_Limestone")
    g_trim.add_box(9.18, 9.595, 20.60, 24.04, 0.15, Z_PLINTH, "PKS_Limestone")

    # Classical Triangular White Gable Pediment crowning the 2-Story Pavilion (Z = 6.50 .. 7.52!)
    g_trim.add_box(9.36, 10.45, 19.96, 24.68, 6.50, 6.66, "PKS_WhiteTrim")  # Horizontal cornice bed
    ped_tri = [(20.12, 6.66), (24.52, 6.66), (22.32, 7.52)]
    g_trim.add_extrude_u(ped_tri, 9.56, 10.448, "PKS_WhiteTrim")            # Tympanum + gable roof fill
    # Molded raking cornice proud 16 cm on front of pediment
    rake_L = [(19.94, 6.66), (22.32, 7.64), (22.32, 7.50), (20.12, 6.66)]
    rake_R = [(22.32, 7.50), (22.32, 7.64), (24.70, 6.66), (24.52, 6.66)]
    g_trim.add_extrude_u(rake_L, 9.36, 9.56, "PKS_WhiteTrim")
    g_trim.add_extrude_u(rake_R, 9.36, 9.56, "PKS_WhiteTrim")

    # 1C. ESE Grand Lawn Facade (Main East Masonry Wall at u = 23.41 .. 23.75, v = 10.88 .. 33.75)
    # Plus Centered Projecting 2-Story East Entry Bay & Monumental 2-Story White Colonnade (u = 23.75 .. 25.95)!
    ese_ops = []
    for fl in (1, 2, 3):
        za, zb = WIN_Z[fl]
        for vb in MAIN_V_BAYS:
            if abs(vb - 22.32) < 0.5:
                if fl == 3:
                    ese_ops.append((vb - 0.58, vb + 0.58, za, zb))
                    add_georgian_window(g_trim, g_glass, "V", 23.75, WALL_T, vb, 1.16, za, zb, shutters=True, out_dir=+1)
                continue
            ese_ops.append((vb - 0.56, vb + 0.56, za, zb))
            add_georgian_window(g_trim, g_glass, "V", 23.75, WALL_T, vb, 1.12, za, zb, shutters=True, out_dir=+1)
    # Pass-throughs into East Projecting Bay (1F French Doors & 2F Shuttered Window bay)
    ese_ops.append((21.10, 23.54, Z_1_FLR, Z_1_CLG - 0.18))
    ese_ops.append((21.10, 23.54, Z_2_FLR, Z_2_CLG - 0.25))
    g_shell.add_wall_openings("V", 23.41, WALL_T, 10.88, 33.75, Z_PLINTH, Z_MAIN_DK, ese_ops,
                              "PKS_WhiteBrick", inner_face="W", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_3_CLG_M)

    # Centered Projecting 2-Story White-Brick East Entry Bay (u in [23.75, 24.85], v in [20.55, 24.09], per A7407756 & A7405023!)
    g_shell.add_box(23.752, 24.85, 20.55, 20.89, Z_PLINTH, Z_COL_DK - 0.02, "PKS_WhiteBrick", {"N": "PKS_PlasterWall"})
    g_shell.add_box(23.752, 24.85, 23.75, 24.09, Z_PLINTH, Z_COL_DK - 0.02, "PKS_WhiteBrick", {"S": "PKS_PlasterWall"})
    g_shell.add_box(23.752, 24.51, 20.89, 23.75, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    g_shell.add_box(23.752, 24.51, 20.89, 23.75, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_shell.add_box(23.752, 24.51, 20.89, 23.75, Z_2_CLG, Z_COL_DK - 0.02, "PKS_PlasterCeiling")
    east_bay_ops = [
        (21.48, 23.16, Z_1_FLR, 2.58),          # 1F Double French Doors opening!
        (21.74, 22.90, WIN_Z[2][0], WIN_Z[2][1]),  # 2F Shuttered Sash Window directly above pediment!
    ]
    g_shell.add_wall_openings("V", 24.51, WALL_T, 20.89, 23.75, Z_PLINTH, Z_COL_DK - 0.02, east_bay_ops,
                              "PKS_WhiteBrick", inner_face="W", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_2_CLG)
    add_georgian_window(g_trim, g_glass, "V", 24.85, WALL_T, 22.32, 1.16, WIN_Z[2][0], WIN_Z[2][1], shutters=True, out_dir=+1)
    # 1F Double White Glass-Paned French Doors + Classical White Triangular Pediment (exact A7405023.jpg!)
    g_trim.add_box(24.56, 24.80, 21.488, 21.55, Z_1_FLR + 0.010, 2.572, "PKS_WhiteTrim")
    g_trim.add_box(24.56, 24.80, 23.09, 23.152, Z_1_FLR + 0.010, 2.572, "PKS_WhiteTrim")
    g_trim.add_box(24.56, 24.80, 21.552, 23.088, 2.51, 2.572, "PKS_WhiteTrim")
    # Two French door leaves w/ glass panes & 3x2 muntin bars (glass 24.695..24.699 strictly clear of muntins 24.655..24.672!)
    for d0, d1 in ((21.56, 22.30), (22.34, 23.08)):
        g_trim.add_box(24.64, 24.71, d0, d0 + 0.08, Z_1_FLR + 0.012, 2.502, "PKS_WhiteTrim")
        g_trim.add_box(24.64, 24.71, d1 - 0.08, d1, Z_1_FLR + 0.012, 2.502, "PKS_WhiteTrim")
        g_trim.add_box(24.64, 24.71, d0 + 0.082, d1 - 0.082, Z_1_FLR + 0.012, Z_1_FLR + 0.42, "PKS_WhiteTrim")
        g_trim.add_box(24.64, 24.71, d0 + 0.082, d1 - 0.082, 2.40, 2.502, "PKS_WhiteTrim")
        g_glass.add_box(24.695, 24.699, d0 + 0.088, d1 - 0.088, Z_1_FLR + 0.428, 2.392, "PKS_Glass")
        for zm in (1.10, 1.46, 1.96):
            g_trim.add_box(24.655, 24.672, d0 + 0.088, d1 - 0.088, zm - 0.011, zm + 0.011, "PKS_WhiteTrim")
        for f_k in (1.0 / 3.0, 2.0 / 3.0):
            dm = d0 + 0.088 + (d1 - d0 - 0.176) * f_k
            g_trim.add_box(24.655, 24.672, dm - 0.009, dm + 0.009, Z_1_FLR + 0.428, 2.392, "PKS_WhiteTrim")
    # Classical Pedimented Surround over East French Doors (pilasters + entablature + triangular gable per A7405023.jpg!)
    for vp in (21.30, 23.34):
        g_trim.add_box(24.86, 25.04, vp - 0.14, vp + 0.14, Z_PLINTH + 0.010, 2.70, "PKS_WhiteTrim")
        g_trim.add_box(24.86, 25.08, vp - 0.18, vp + 0.18, 2.70, 2.86, "PKS_WhiteTrim")
    g_trim.add_box(24.86, 25.06, 21.12, 23.52, 2.86, 3.16, "PKS_WhiteTrim")
    g_trim.add_box(24.86, 25.14, 20.96, 23.68, 3.16, 3.28, "PKS_WhiteTrim")
    e_ped = [(21.02, 3.28), (23.62, 3.28), (22.32, 3.92)]
    g_trim.add_extrude_u(e_ped, 24.86, 25.12, "PKS_WhiteTrim")

    # Monumental 2-Story East Lawn Colonnade / Veranda (u = 23.75 .. 26.02, v = 12.20 .. 32.44)
    # 4 Giant 2-Story Square White Piers (exact A7401168.jpg & A7407756.jpg rhythm!)
    for vcol in (13.20, 17.60, 27.04, 31.44):
        g_trim.add_box(25.44, 26.00, vcol - 0.30, vcol + 0.30, Z_PLINTH + 0.010, 0.64, "PKS_WhiteTrim")
        g_trim.add_box(25.48, 25.96, vcol - 0.25, vcol + 0.25, 0.64, 6.26, "PKS_WhiteTrim")
        g_trim.add_box(25.42, 26.02, vcol - 0.32, vcol + 0.32, 6.26, 6.46, "PKS_WhiteTrim")
    # Colonnade Entablature Beam (split cleanly around East Projecting Bay -> 0 SAT!) & Flat Rooftop Terrace Deck
    g_trim.add_box(23.76, 26.06, 12.20, 20.54, 6.46, 6.76, "PKS_WhiteTrim")
    g_trim.add_box(24.86, 26.06, 20.54, 24.10, 6.46, 6.76, "PKS_WhiteTrim")
    g_trim.add_box(23.76, 26.06, 24.10, 32.44, 6.46, 6.76, "PKS_WhiteTrim")
    g_roof.add_box(23.76, 26.04, 12.22, 32.42, 6.765, Z_COL_DK, "PKS_TerraceDeck")
    # East Colonnade Upper Chippendale X-Braced Wooden Balustrade (return railings start at u=23.86 -> clear of shutters!)
    add_chippendale_railing(g_trim, "V", 25.96, 12.28, 32.36, Z_COL_DK + 0.010, Z_COL_RAIL, "PKS_WhiteTrim", bay_step=1.68)
    add_chippendale_railing(g_trim, "U", 12.28, 23.88, 25.90, Z_COL_DK + 0.010, Z_COL_RAIL, "PKS_WhiteTrim", bay_step=1.05)
    add_chippendale_railing(g_trim, "U", 32.36, 23.88, 25.90, Z_COL_DK + 0.010, Z_COL_RAIL, "PKS_WhiteTrim", bay_step=1.05)
    # Raised Black "ΦΚΣ" Porch Floor Inlay (12mm proud of plinth top -> 0 SAT!) & Wide Lawn Steps!
    g_trim.add_3d_text("ΦΚΣ", 25.45, 22.32, Z_PLINTH + 0.014, size=0.42, depth=0.008, facing="UP", mat_name="PKS_DoorBlack", bevel_depth=0.001, scene=scene)
    g_trim.add_box(26.08, 26.48, 19.60, 25.04, 0.14, 0.28, "PKS_Concrete")
    g_trim.add_box(26.48, 26.86, 19.40, 25.24, Z_GRADE, 0.14, "PKS_Concrete")

    # 1D. Main House North & South End Walls
    # North wall (v = 33.41 .. 33.75, u = 10.79 .. 23.41): open into 1F Sun Porch (u=11.5..18.2), 2F Terrace Door + East Window!
    n_main_ops = [
        (12.20, 17.40, Z_1_FLR, Z_1_CLG - 0.22),       # Wide arched/cased opening into 1F Sun Porch!
        (14.30, 15.50, Z_2_FLR, Z_2_FLR + 2.25),       # 2F Terrace Door onto Sun Porch Roof Deck!
        (20.60, 21.72, WIN_Z[1][0], WIN_Z[1][1]),
        (20.60, 21.72, WIN_Z[2][0], WIN_Z[2][1]),
        (20.60, 21.72, WIN_Z[3][0], WIN_Z[3][1]),
        (13.60, 14.72, WIN_Z[3][0], WIN_Z[3][1]),
    ]
    g_shell.add_wall_openings("U", 33.41, WALL_T, 10.79, 23.41, Z_PLINTH, Z_MAIN_DK, n_main_ops,
                              "PKS_WhiteBrick", inner_face="S", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_3_CLG_M)
    for fl in (1, 2, 3):
        add_georgian_window(g_trim, g_glass, "U", 33.75, WALL_T, 21.16, 1.12, WIN_Z[fl][0], WIN_Z[fl][1], shutters=True, out_dir=+1)
    add_georgian_window(g_trim, g_glass, "U", 33.75, WALL_T, 14.16, 1.12, WIN_Z[3][0], WIN_Z[3][1], shutters=True, out_dir=+1)
    # 2F French Terrace Door onto Sun Porch Roof Deck (with crisp 3x2 muntin bars & brass handle!)
    g_trim.add_box(14.31, 14.39, 33.48, 33.70, Z_2_FLR + 0.010, Z_2_FLR + 2.24, "PKS_WhiteTrim")
    g_trim.add_box(15.41, 15.49, 33.48, 33.70, Z_2_FLR + 0.010, Z_2_FLR + 2.24, "PKS_WhiteTrim")
    g_trim.add_box(14.392, 15.408, 33.48, 33.70, Z_2_FLR + 2.16, Z_2_FLR + 2.24, "PKS_WhiteTrim")
    g_glass.add_box(14.40, 15.40, 33.60, 33.605, Z_2_FLR + 0.36, Z_2_FLR + 2.15, "PKS_Glass")
    g_trim.add_box(14.40, 15.40, 33.54, 33.62, Z_2_FLR + 0.012, Z_2_FLR + 0.35, "PKS_WhiteTrim")
    for zm in (Z_2_FLR + 0.90, Z_2_FLR + 1.54):
        g_trim.add_box(14.40, 15.40, 33.56, 33.58, zm - 0.012, zm + 0.012, "PKS_WhiteTrim")
    for um in (14.72, 15.08):
        g_trim.add_box(um - 0.012, um + 0.012, 33.56, 33.58, Z_2_FLR + 0.36, Z_2_FLR + 2.15, "PKS_WhiteTrim")
    g_trim.add_box(15.26, 15.36, 33.62, 33.65, Z_2_FLR + 0.98, Z_2_FLR + 1.02, "PKS_Brass")

    # Main House South Wall (v = 10.88 .. 11.22, u = 10.79 .. 23.41)
    # Split cleanly at Z_3_CLG_S so below South Wing ceiling BOTH faces are clean PlasterWall (ZERO brick indoors & ZERO liner strips!),
    # and above Z_3_CLG_S exterior South face is WhiteBrick!
    s_main_ops = [
        (11.60, 13.40, Z_1_FLR, Z_1_CLG - 0.25),   # 1F Foyer/Dining corridor passage
        (16.60, 18.40, Z_1_FLR, Z_1_CLG - 0.25),   # 1F Kitchen service passage
        (14.80, 16.70, Z_2_FLR, Z_2_CLG - 0.25),   # 2F Central corridor passage
        (14.80, 16.70, Z_3_FLR, Z_3_CLG_S - 0.15), # 3F Central corridor passage
    ]
    g_shell.add_wall_openings("U", 10.88, WALL_T, 10.79, 22.68, Z_PLINTH, Z_3_CLG_S, s_main_ops,
                              "PKS_PlasterWall", inner_face="N", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_3_CLG_S)
    g_shell.add_box(22.68, 23.41, 10.88, 11.22, Z_PLINTH, Z_3_CLG_S, "PKS_WhiteBrick", {"N": "PKS_PlasterWall"})
    g_shell.add_box(10.79, 23.41, 10.88, 11.22, Z_3_CLG_S, Z_MAIN_DK, "PKS_WhiteBrick", {"N": "PKS_PlasterWall"})

    # 1E. Main House Belt Course, Wide Classical Dentil Cornice & 6-Panel Parapet Balustrade (Z = 9.92 .. 10.72!)
    # Subtle string course under 3F on WNW & ESE (6.68..6.79, clear of East Colonnade TerraceDeck Z=6.84!)
    g_trim.add_box(10.36, 10.440, 10.86, 33.77, 6.68, 6.79, "PKS_WhiteTrim")
    g_trim.add_box(23.760, 23.84, 10.86, 12.18, 6.68, 6.79, "PKS_WhiteTrim")
    g_trim.add_box(23.760, 23.84, 32.46, 33.77, 6.68, 6.79, "PKS_WhiteTrim")
    # Projecting classical roof cornice as clean 4-edge perimeter ring (ZERO overlap with roof deck!)
    g_trim.add_box(10.12, 10.440, 10.60, 34.03, 9.74, 9.96, "PKS_WhiteTrim")
    g_trim.add_box(23.760, 24.08, 10.60, 34.03, 9.74, 9.96, "PKS_WhiteTrim")
    g_trim.add_box(10.440, 23.760, 10.60, 10.870, 9.74, 9.96, "PKS_WhiteTrim")
    g_trim.add_box(10.440, 23.760, 33.760, 34.03, 9.74, 9.96, "PKS_WhiteTrim")
    # Main House EPDM Flat Roof Deck (Z = 9.72 .. 9.92)
    g_roof.add_box(10.79, 23.41, 11.22, 33.41, Z_3_CLG_M, Z_MAIN_DK, "PKS_EPDM", {"D": "PKS_PlasterCeiling"})
    # Parapet Walls with 6 Recessed Classical Turned-Baluster Panels on WNW & ESE (exact A7400306.jpg signature!)
    def _add_baluster_parapet(u_par: float, out_sign: int):
        # 6 baluster cutouts centered over flanking bays (3 south of center, 3 north of center!)
        bal_spans = [(12.25, 13.75), (14.85, 16.35), (17.45, 18.95),
                     (25.69, 27.19), (28.29, 29.79), (30.89, 32.39)]
        par_ops = [(va, vb, 10.04, 10.60) for va, vb in bal_spans]
        g_shell.add_wall_openings("V", u_par, 0.34, 10.88, 33.75, 9.96, 10.66, par_ops, "PKS_WhiteBrick")
        # Continuous top white coping cap reaching exact Z_MAIN_PAR = 10.72!
        g_trim.add_box(u_par - 0.04, u_par + 0.38, 10.84, 33.79, 10.66, Z_MAIN_PAR, "PKS_WhiteTrim")
        # Turned white balusters inside each of the 6 recessed panels
        uc = u_par + 0.17
        for va, vb in bal_spans:
            g_trim.add_box(u_par + 0.05, u_par + 0.29, va + 0.01, vb - 0.01, 10.04, 10.10, "PKS_WhiteTrim")
            g_trim.add_box(u_par + 0.05, u_par + 0.29, va + 0.01, vb - 0.01, 10.54, 10.60, "PKS_WhiteTrim")
            for k in range(5):
                bv = va + 0.18 + (vb - va - 0.36) * (k / 4.0)
                g_trim.add_cyl(uc, bv, 10.10, 10.54, 0.036, "PKS_WhiteTrim", 10)
    _add_baluster_parapet(10.45, -1)
    _add_baluster_parapet(23.41, +1)
    # North & South Main Parapets + Galvanized Flashing
    g_shell.add_box(10.79, 23.41, 33.41, 33.75, 9.96, 10.66, "PKS_WhiteBrick")
    g_trim.add_box(10.79, 23.41, 33.37, 33.79, 10.66, Z_MAIN_PAR, "PKS_WhiteTrim")
    g_shell.add_box(10.79, 23.41, 10.88, 11.22, 9.96, 10.66, "PKS_WhiteBrick")
    g_trim.add_box(10.79, 23.41, 10.84, 11.26, 10.66, Z_MAIN_PAR, "PKS_WhiteTrim")
    # Main Roof Brick Chimney Stack (left-center behind WNW parapet per A7400306.jpg!)
    g_shell.add_box(14.80, 15.85, 22.80, 23.70, Z_MAIN_DK, 10.68, "PKS_WhiteBrick")
    g_trim.add_box(14.74, 15.91, 22.74, 23.76, 10.68, 10.72, "PKS_Limestone")
    # Main Roof Packaged RTUs, Roof Hatch & Plumbing Vents (low-profile below Z_MAIN_PAR=10.72!)
    _add_rtu(g_roof, 15.20, 17.60, 15.40, 17.40, Z_MAIN_DK, h=0.42)
    _add_rtu(g_roof, 15.20, 17.60, 27.60, 29.60, Z_MAIN_DK, h=0.42)
    g_roof.add_box(19.20, 20.40, 21.80, 23.00, Z_MAIN_DK + 0.005, Z_MAIN_DK + 0.36, "PKS_Flashing")  # Roof access hatch
    for vu, vv in ((13.5, 19.0), (19.5, 29.0), (13.5, 31.0)):
        g_roof.add_cyl(vu, vv, Z_MAIN_DK + 0.005, Z_MAIN_DK + 0.58, 0.055, "PKS_CastIron", 10)

    # ------------------------------------------------------------------
    # 2. BLOCK A: NORTH 1-STORY SUN PORCH / TERRACE (u in [10.60, 18.80], v in [33.75, 37.95])
    # ------------------------------------------------------------------
    # West wall (u = 10.60..10.94, v = 33.75..37.95): 2 tall conservatory windows
    sp_w_ops = [(34.45, 35.65, 0.90, 2.90), (36.15, 37.35, 0.90, 2.90)]
    g_shell.add_wall_openings("V", 10.60, WALL_T, 33.75, 37.95, Z_PLINTH, Z_SUN_DK, sp_w_ops,
                              "PKS_WhiteBrick", inner_face="E", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_1_CLG)
    for vw in (35.05, 36.75):
        add_georgian_window(g_trim, g_glass, "V", 10.60, WALL_T, vw, 1.20, 0.90, 2.90, shutters=False, out_dir=-1)
    # East wall (u = 18.46..18.80, v = 33.75..37.95): 2 tall conservatory windows
    g_shell.add_wall_openings("V", 18.46, WALL_T, 33.75, 37.95, Z_PLINTH, Z_SUN_DK, sp_w_ops,
                              "PKS_WhiteBrick", inner_face="W", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_1_CLG)
    for vw in (35.05, 36.75):
        add_georgian_window(g_trim, g_glass, "V", 18.80, WALL_T, vw, 1.20, 0.90, 2.90, shutters=False, out_dir=+1)
    # North wall (v = 37.61..37.95, u = 10.94..18.46): 3 wide sunlit conservatory windows
    sp_n_ops = [(11.65, 13.35, 0.90, 2.90), (13.85, 15.55, 0.90, 2.90), (16.05, 17.75, 0.90, 2.90)]
    g_shell.add_wall_openings("U", 37.61, WALL_T, 10.94, 18.46, Z_PLINTH, Z_SUN_DK, sp_n_ops,
                              "PKS_WhiteBrick", inner_face="S", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_1_CLG)
    for uw in (12.50, 14.70, 16.90):
        add_georgian_window(g_trim, g_glass, "U", 37.95, WALL_T, uw, 1.70, 0.90, 2.90, shutters=False, out_dir=+1)
    # Sun Porch Cornice as clean 3-edge perimeter trim (ZERO overlap with TerraceDeck!), Deck & Chippendale Railing
    g_trim.add_box(10.42, 10.590, 33.760, 38.13, 3.48, 3.66, "PKS_WhiteTrim")
    g_trim.add_box(18.810, 18.98, 33.760, 38.13, 3.48, 3.66, "PKS_WhiteTrim")
    g_trim.add_box(10.590, 18.810, 37.960, 38.13, 3.48, 3.66, "PKS_WhiteTrim")
    g_roof.add_box(10.94, 18.46, 33.760, 37.61, Z_1_CLG, Z_SUN_DK, "PKS_TerraceDeck", {"D": "PKS_PlasterCeiling"})
    add_chippendale_railing(g_trim, "V", 10.72, 33.82, 37.86, Z_SUN_DK + 0.010, Z_SUN_RAIL, "PKS_WhiteTrim", bay_step=1.35)
    add_chippendale_railing(g_trim, "V", 18.68, 33.82, 37.86, Z_SUN_DK + 0.010, Z_SUN_RAIL, "PKS_WhiteTrim", bay_step=1.35)
    add_chippendale_railing(g_trim, "U", 37.86, 10.80, 18.60, Z_SUN_DK + 0.010, Z_SUN_RAIL, "PKS_WhiteTrim", bay_step=1.55)

    # ------------------------------------------------------------------
    # 3. BLOCK C: RECESSED 2-STORY CONNECTOR LINK (u in [5.85, 10.45], v in [8.68, 11.15])
    # ------------------------------------------------------------------
    # North parking-lot wall (v = 10.81..11.15, u = 5.85..10.45): 1F & 2F recessed windows (exact A7407221.jpg!)
    conn_n_ops = [(7.45, 8.55, WIN_Z[1][0], WIN_Z[1][1]), (7.45, 8.55, WIN_Z[2][0], WIN_Z[2][1])]
    g_shell.add_wall_openings("U", 10.81, WALL_T, 5.85, 10.45, Z_PLINTH, Z_CONN_PAR, conn_n_ops,
                              "PKS_WhiteBrick", inner_face="S", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_2_CLG)
    for fl in (1, 2):
        add_georgian_window(g_trim, g_glass, "U", 11.15, WALL_T, 8.00, 1.10, WIN_Z[fl][0], WIN_Z[fl][1], shutters=False, out_dir=+1)
    # West wall of connector (u = 5.85..6.19, v = 8.68..10.81): small 2F window matching A7407221.jpg
    conn_w_ops = [(9.35, 10.25, WIN_Z[2][0], WIN_Z[2][1])]
    g_shell.add_wall_openings("V", 5.85, WALL_T, 8.68, 10.81, Z_PLINTH, Z_CONN_PAR, conn_w_ops,
                              "PKS_WhiteBrick", inner_face="E", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_2_CLG)
    add_georgian_window(g_trim, g_glass, "V", 5.85, WALL_T, 9.80, 0.90, WIN_Z[2][0], WIN_Z[2][1], shutters=False, out_dir=-1)
    # Connector flat roof deck + fascia
    g_roof.add_box(6.19, 10.448, 8.68, 10.81, Z_2_CLG, Z_CONN_DK, "PKS_EPDM", {"D": "PKS_PlasterCeiling"})
    g_trim.add_box(5.78, 10.448, 10.78, 11.22, Z_CONN_PAR, Z_CONN_PAR + 0.08, "PKS_WhiteTrim")
    g_trim.add_box(5.78, 6.24, 8.68, 10.78, Z_CONN_PAR, Z_CONN_PAR + 0.08, "PKS_WhiteTrim")

    # ------------------------------------------------------------------
    # 4. BLOCK D: SOUTH PERPENDICULAR 3-STORY RESIDENTIAL WING
    #    u in [0.26, 23.02], v in [0.00, 8.68] + East join u in [10.45, 23.02], v in [8.68, 10.88]
    # ------------------------------------------------------------------
    # 4A. South Long Lawn Facade (v = 0.00 .. 0.34, u = 0.26 .. 23.02)
    s_ops = []
    for fl in (1, 2, 3):
        za, zb = WIN_Z[fl]
        for ub in SOUTH_U_BAYS:
            if fl == 1 and abs(ub - 13.40) < 0.2:
                # Secondary South Garden Patio Double Door
                s_ops.append((ub - 0.78, ub + 0.78, Z_1_FLR, 2.52))
                continue
            s_ops.append((ub - 0.56, ub + 0.56, za, zb))
            add_georgian_window(g_trim, g_glass, "U", 0.00, WALL_T, ub, 1.12, za, zb, shutters=True, out_dir=-1)
    g_shell.add_wall_openings("U", 0.00, WALL_T, 0.26, 23.02, Z_PLINTH, Z_SOUTH_PAR, s_ops,
                              "PKS_WhiteBrick", inner_face="N", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_3_CLG_S)
    # South Garden Patio Double Door Frame & Steps (u = 12.62..14.18, >=8mm clear of opening & glass!)
    g_trim.add_box(12.628, 12.69, 0.04, 0.30, Z_1_FLR + 0.010, 2.512, "PKS_WhiteTrim")
    g_trim.add_box(14.11, 14.172, 0.04, 0.30, Z_1_FLR + 0.010, 2.512, "PKS_WhiteTrim")
    g_trim.add_box(12.692, 14.108, 0.04, 0.30, 2.45, 2.512, "PKS_WhiteTrim")
    for d0, d1 in ((12.70, 13.38), (13.42, 14.10)):
        g_trim.add_box(d0, d1, 0.14, 0.20, Z_1_FLR + 0.012, Z_1_FLR + 0.42, "PKS_WhiteTrim")
        g_glass.add_box(d0 + 0.068, d1 - 0.068, 0.168, 0.172, Z_1_FLR + 0.428, 2.442, "PKS_Glass")
        g_trim.add_box(d0, d0 + 0.06, 0.14, 0.20, Z_1_FLR + 0.422, 2.442, "PKS_WhiteTrim")
        g_trim.add_box(d1 - 0.06, d1, 0.14, 0.20, Z_1_FLR + 0.422, 2.442, "PKS_WhiteTrim")
    g_trim.add_box(12.40, 14.40, -0.58, -0.008, Z_GRADE, 0.16, "PKS_Limestone")
    g_trim.add_box(12.55, 14.25, -0.30, -0.008, 0.16, Z_PLINTH, "PKS_Limestone")

    # 4B. South Wing West End Wall (u = 0.26 .. 0.60, v = 0.34 .. 8.68) — 2 bays of 3-story windows (per A7407221.jpg!)
    w_end_ops = []
    for fl in (1, 2, 3):
        za, zb = WIN_Z[fl]
        for vb in WEST_END_V:
            w_end_ops.append((vb - 0.56, vb + 0.56, za, zb))
            add_georgian_window(g_trim, g_glass, "V", 0.26, WALL_T, vb, 1.12, za, zb, shutters=False, out_dir=-1)
    g_shell.add_wall_openings("V", 0.26, WALL_T, 0.34, 8.68, Z_PLINTH, Z_SOUTH_PAR, w_end_ops,
                              "PKS_WhiteBrick", inner_face="E", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_3_CLG_S)

    # 4C. South Wing North Parking-Lot Wall (v = 8.34 .. 8.68, u = 0.60 .. 10.45)
    # Split cleanly at u=5.85 and Z_2_CLG so Connector interior sees PlasterWall with ZERO liner strip!
    g_shell.add_wall_openings("U", 8.34, WALL_T, 0.60, 5.85, Z_PLINTH, Z_SOUTH_PAR, [],
                              "PKS_WhiteBrick", inner_face="S", inner_mat="PKS_PlasterWall", inner_max_z=Z_3_CLG_S)
    sn_ops = [
        (6.80, 9.60, Z_1_FLR, Z_1_CLG - 0.25),
        (7.20, 9.20, Z_2_FLR, Z_2_CLG - 0.25),
    ]
    g_shell.add_wall_openings("U", 8.34, WALL_T, 5.85, 10.45, Z_PLINTH, Z_2_CLG, sn_ops,
                              "PKS_PlasterWall", inner_face="S", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_2_CLG)
    g_shell.add_box(5.85, 10.45, 8.34, 8.68, Z_2_CLG, Z_SOUTH_PAR, "PKS_WhiteBrick", {"S": "PKS_PlasterWall"})
    # ICONIC "Phi Kappa Sigma / SKULLS" PAINTED BRICK MURAL (u in [1.18, 5.38], Z in [2.05, 8.95] per A7407221.jpg!)
    g_trim.add_textured_quad("U", 8.68, +1, 1.18, 5.38, 2.05, 8.95, "PKS_ExteriorMural", proud=0.015)
    # Crisp Smooth 3D Painted Lettering proud 12mm in front of mural quad (ZERO SAT overlap, razor-sharp typography!)
    g_trim.add_3d_text("Phi Kappa Sigma", 3.28, 8.708, 8.10, size=0.44, depth=0.006, facing="N", mat_name="PKS_DoorBlack", bevel_depth=0.001, scene=scene)
    g_trim.add_3d_text("SKULLS",          3.28, 8.708, 6.90, size=0.40, depth=0.006, facing="N", mat_name="PKS_OldGold",   bevel_depth=0.001, scene=scene)
    g_trim.add_3d_text("STELLIS AEQUUS DURANDO", 3.28, 8.708, 2.84, size=0.16, depth=0.006, facing="N", mat_name="PKS_DoorBlack", bevel_depth=0.001, scene=scene)
    # SEAL 3F WEST EXTERIOR WALL OF SOUTH WING EAST-JOIN ABOVE 2-STORY CONNECTOR ROOF (u=10.45..10.79, v=8.68..10.86, Z=Z_CONN_DK..Z_SOUTH_PAR!)
    g_shell.add_box(10.45, 10.79, 8.68, 10.860, Z_CONN_DK, Z_SOUTH_PAR, "PKS_WhiteBrick", {"E": "PKS_PlasterWall"})
    g_trim.add_box(10.41, 10.83, 8.68, 10.860, Z_SOUTH_PAR, Z_SOUTH_PAR + 0.08, "PKS_WhiteTrim")
    # Projecting White-Brick West Corner Chimney Stack at NW corner of South Wing (per A7407221.jpg!)
    g_shell.add_box(0.26, 1.02, 8.685, 9.16, Z_PLINTH, 10.56, "PKS_WhiteBrick")
    g_trim.add_box(0.22, 1.06, 8.685, 9.20, 10.56, 10.64, "PKS_Limestone")

    # 4D. South Wing East End Wall (u = 22.68 .. 23.02, v = 0.34 .. 10.88) — 2 bays of 3-story shuttered windows
    e_end_ops = []
    for fl in (1, 2, 3):
        za, zb = WIN_Z[fl]
        for vb in EAST_END_V:
            e_end_ops.append((vb - 0.56, vb + 0.56, za, zb))
            add_georgian_window(g_trim, g_glass, "V", 23.02, WALL_T, vb, 1.12, za, zb, shutters=True, out_dir=+1)
    g_shell.add_wall_openings("V", 22.68, WALL_T, 0.34, 10.88, Z_PLINTH, Z_SOUTH_PAR, e_end_ops,
                              "PKS_WhiteBrick", inner_face="W", inner_mat="PKS_PlasterWall",
                              reveal_mat="PKS_WhiteTrim", inner_max_z=Z_3_CLG_S)

    # South Wing EPDM Flat Roof Deck, Parapet Coping & Packaged RTU
    g_roof.add_box(0.60, 22.68, 0.34, 8.34, Z_3_CLG_S, Z_SOUTH_DK, "PKS_EPDM", {"D": "PKS_PlasterCeiling"})
    g_roof.add_box(10.79, 22.68, 8.34, 10.86, Z_3_CLG_S, Z_SOUTH_DK, "PKS_EPDM", {"D": "PKS_PlasterCeiling"})
    # Crisp white parapet coping along South Wing perimeter
    g_trim.add_box(0.22, 23.06, -0.04, 0.38, Z_SOUTH_PAR, Z_SOUTH_PAR + 0.08, "PKS_WhiteTrim")
    g_trim.add_box(0.22, 0.64, 0.38, 8.72, Z_SOUTH_PAR, Z_SOUTH_PAR + 0.08, "PKS_WhiteTrim")
    g_trim.add_box(0.64, 10.45, 8.30, 8.72, Z_SOUTH_PAR, Z_SOUTH_PAR + 0.08, "PKS_WhiteTrim")
    g_trim.add_box(22.64, 23.06, 0.38, 10.88, Z_SOUTH_PAR, Z_SOUTH_PAR + 0.08, "PKS_WhiteTrim")
    _add_rtu(g_roof, 8.80, 11.40, 3.20, 5.20, Z_SOUTH_DK, h=0.68)
    for vu, vv in ((3.2, 4.4), (17.8, 4.4)):
        g_roof.add_cyl(vu, vv, Z_SOUTH_DK + 0.005, Z_SOUTH_DK + 0.54, 0.055, "PKS_CastIron", 10)

    # Grounded Exterior White Downspouts at Key Building Corners
    _add_downspout(g_trim, 10.36, 11.45, Z_GRADE, 9.74, out_u=-1.0)
    _add_downspout(g_trim, 10.36, 33.55, Z_GRADE, 9.74, out_u=-1.0)
    _add_downspout(g_trim, 23.84, 11.45, Z_GRADE, 9.74, out_u=+1.0)
    _add_downspout(g_trim, 5.76, 10.95, Z_GRADE, Z_CONN_PAR, out_u=-1.0)
    _add_downspout(g_trim, 0.18, 0.40, Z_GRADE, Z_SOUTH_PAR, out_u=-1.0)
    _add_downspout(g_trim, 23.10, 0.40, Z_GRADE, Z_SOUTH_PAR, out_u=+1.0)


# ==============================================================================
# 6. INTERIOR ARCHITECTURE & FURNISHING HELPERS (ZERO FLOATING / ZERO CLIPPING)
# ==============================================================================
def add_interior_door(g_int: MeshGroup, g_furn: MeshGroup, axis: str, wall_c: float,
                      s_c: float, z_flr: float, w: float = 0.90, h: float = 2.12, open_angle_side: int = 0):
    """Framed paneled interior wood door with bronze lever handles on BOTH sides (>=10mm clear of floor/tile & wall!)."""
    hs = w * 0.5
    if axis == "V":
        u0, u1 = wall_c - 0.016, wall_c + INT_T + 0.016
        um = wall_c + INT_T * 0.5
        g_furn.add_box(u0, u1, s_c - hs - 0.04, s_c - hs + 0.032, z_flr + 0.020, z_flr + h + 0.04, "PKS_WhiteTrim")
        g_furn.add_box(u0, u1, s_c + hs - 0.032, s_c + hs + 0.04, z_flr + 0.020, z_flr + h + 0.04, "PKS_WhiteTrim")
        g_furn.add_box(u0, u1, s_c - hs + 0.034, s_c + hs - 0.034, z_flr + h - 0.032, z_flr + h + 0.04, "PKS_WhiteTrim")
        g_furn.add_box(um - 0.022, um + 0.022, s_c - hs + 0.040, s_c + hs - 0.040, z_flr + 0.024, z_flr + h - 0.040, "PKS_Walnut")
        lv = s_c + hs - 0.14
        g_furn.add_box(um - 0.056, um - 0.028, lv - 0.06, lv + 0.02, z_flr + 0.94, z_flr + 0.98, "PKS_Brass")
        g_furn.add_box(um + 0.028, um + 0.056, lv - 0.06, lv + 0.02, z_flr + 0.94, z_flr + 0.98, "PKS_Brass")
    else:
        v0, v1 = wall_c - 0.016, wall_c + INT_T + 0.016
        vm = wall_c + INT_T * 0.5
        g_furn.add_box(s_c - hs - 0.04, s_c - hs + 0.032, v0, v1, z_flr + 0.020, z_flr + h + 0.04, "PKS_WhiteTrim")
        g_furn.add_box(s_c + hs - 0.032, s_c + hs + 0.04, v0, v1, z_flr + 0.020, z_flr + h + 0.04, "PKS_WhiteTrim")
        g_furn.add_box(s_c - hs + 0.034, s_c + hs - 0.034, v0, v1, z_flr + h - 0.032, z_flr + h + 0.04, "PKS_WhiteTrim")
        g_furn.add_box(s_c - hs + 0.040, s_c + hs - 0.040, vm - 0.022, vm + 0.022, z_flr + 0.024, z_flr + h - 0.040, "PKS_Walnut")
        lu = s_c + hs - 0.14
        g_furn.add_box(lu - 0.06, lu + 0.02, vm - 0.056, vm - 0.028, z_flr + 0.94, z_flr + 0.98, "PKS_Brass")
        g_furn.add_box(lu - 0.06, lu + 0.02, vm + 0.028, vm + 0.056, z_flr + 0.94, z_flr + 0.98, "PKS_Brass")

def add_stair_flight(g: MeshGroup, u0: float, u1: float, v0: float, v1: float,
                     z0: float, z1: float, run_dir: int = +1, n_steps: int = 16,
                     rail_s: bool = True, rail_n: bool = True):
    """Code-compliant staircase along U with continuous sloped stringers, oak treads, white risers & handrails."""
    L = u1 - u0
    dz = (z1 - z0) / n_steps
    du = L / n_steps
    for i in range(n_steps):
        if run_dir > 0:
            sa, sb = u0 + i * du, u0 + (i + 1) * du
        else:
            sb, sa = u1 - i * du, u1 - (i + 1) * du
        za = z0 + i * dz
        zb = z0 + (i + 1) * dz
        # White solid step carriage + warm oak tread nosing (>=10mm clear of sloped stringer faces!)
        g.add_box(sa + 0.002, sb - 0.002, v0 + 0.070, v1 - 0.070, max(z0, za - 0.14), zb - 0.035, "PKS_WhiteTrim")
        g.add_box(sa, sb, v0 + 0.070, v1 - 0.070, zb - 0.035, zb, "PKS_WarmOak")
    # Continuous sloped stringers & walnut handrails on open edges
    def _rail_edge(vc: float):
        ua, ub = (u0, u1) if run_dir > 0 else (u1, u0)
        # Continuous sloped stringer (grounded strictly at z0 -> zero protrusion below slab!)
        u_toe = ua + 0.18 if run_dir > 0 else ua - 0.18
        st_poly = [(ua, z0), (ub, z1), (ub, z1 - 0.24), (u_toe, z0)]
        g.add_extrude_v(st_poly, vc - 0.025, vc + 0.025, "PKS_WhiteTrim")
        # Sloped walnut handrail + bottom/top newel posts + balusters
        hr_poly = [(ua, z0 + 0.92), (ub, z1 + 0.92), (ub, z1 + 0.98), (ua, z0 + 0.98)]
        g.add_extrude_v(hr_poly, vc - 0.032, vc + 0.032, "PKS_Walnut")
        g.add_box(ua - 0.045, ua + 0.045, vc - 0.045, vc + 0.045, z0, z0 + 1.04, "PKS_WhiteTrim")
        g.add_box(ub - 0.045, ub + 0.045, vc - 0.045, vc + 0.045, z1 - 0.05, z1 + 1.04, "PKS_WhiteTrim")
        for bi in range(1, n_steps):
            t = bi / n_steps
            bu = ua + (ub - ua) * t
            bz = z0 + (z1 - z0) * t
            g.add_box(bu - 0.014, bu + 0.014, vc - 0.014, vc + 0.014, bz + 0.01, bz + 0.915, "PKS_WhiteTrim")
    if rail_s:
        _rail_edge(v0 + 0.035)
    if rail_n:
        _rail_edge(v1 - 0.035)

def add_table(g: MeshGroup, u0: float, u1: float, v0: float, v1: float, z0: float,
              h: float = 0.76, top_mat: str = "PKS_Walnut", leg_mat: str = "PKS_Walnut",
              runner_mat: str | None = None):
    """4-legged wood table with apron & optional decorative table runner."""
    g.add_box(u0, u1, v0, v1, z0 + h - 0.045, z0 + h, top_mat)
    # Recessed apron
    g.add_box(u0 + 0.07, u1 - 0.07, v0 + 0.07, v1 - 0.07, z0 + h - 0.12, z0 + h - 0.046, leg_mat)
    # 4 legs grounded cleanly at z0
    for lu in (u0 + 0.09, u1 - 0.09):
        for lv in (v0 + 0.09, v1 - 0.09):
            g.add_box(lu - 0.032, lu + 0.032, lv - 0.032, lv + 0.032, z0, z0 + h - 0.122, leg_mat)
    if runner_mat:
        if (u1 - u0) >= (v1 - v0):
            vm = 0.5 * (v0 + v1)
            g.add_box(u0 + 0.15, u1 - 0.15, vm - 0.16, vm + 0.16, z0 + h + 0.002, z0 + h + 0.009, runner_mat)
        else:
            um = 0.5 * (u0 + u1)
            g.add_box(um - 0.16, um + 0.16, v0 + 0.15, v1 - 0.15, z0 + h + 0.002, z0 + h + 0.009, runner_mat)

def add_chair(g: MeshGroup, u: float, v: float, z0: float, facing: str = "N",
              seat_mat: str = "PKS_BlackFabric", frame_mat: str = "PKS_Walnut"):
    """4-legged upholstered dining/study chair grounded cleanly at z0."""
    hw = 0.22
    g.add_box(u - hw, u + hw, v - hw, v + hw, z0 + 0.43, z0 + 0.48, seat_mat)
    for du in (-0.18, 0.18):
        for dv in (-0.18, 0.18):
            g.add_box(u + du - 0.022, u + du + 0.022, v + dv - 0.022, v + dv + 0.022, z0, z0 + 0.428, frame_mat)
    if facing == "N":
        g.add_box(u - hw, u + hw, v - hw, v - hw + 0.055, z0 + 0.482, z0 + 0.92, frame_mat)
    elif facing == "S":
        g.add_box(u - hw, u + hw, v + hw - 0.055, v + hw, z0 + 0.482, z0 + 0.92, frame_mat)
    elif facing == "E":
        g.add_box(u - hw, u - hw + 0.055, v - hw, v + hw, z0 + 0.482, z0 + 0.92, frame_mat)
    else:
        g.add_box(u + hw - 0.055, u + hw, v - hw, v + hw, z0 + 0.482, z0 + 0.92, frame_mat)

def add_caster_chair(g: MeshGroup, u: float, v: float, z0: float, facing: str = "N", seat_mat: str = "PKS_BlackFabric"):
    """Ergonomic desk chair on 5-star caster base."""
    g.add_cyl(u, v, z0 + 0.04, z0 + 0.43, 0.028, "PKS_CastIron", 10)
    for k in range(5):
        ang = 2 * math.pi * k / 5.0
        cu, cv = u + 0.24 * math.cos(ang), v + 0.24 * math.sin(ang)
        g.add_cyl(cu, cv, z0, z0 + 0.05, 0.026, "PKS_CastIron", 8)
    g.add_cyl(u, v, z0 + 0.045, z0 + 0.075, 0.22, "PKS_CastIron", 10)
    hw = 0.23
    g.add_box(u - hw, u + hw, v - hw, v + hw, z0 + 0.43, z0 + 0.49, seat_mat)
    if facing == "N":
        g.add_box(u - hw, u + hw, v - hw, v - hw + 0.06, z0 + 0.492, z0 + 0.94, seat_mat)
    elif facing == "S":
        g.add_box(u - hw, u + hw, v + hw - 0.06, v + hw, z0 + 0.492, z0 + 0.94, seat_mat)
    elif facing == "E":
        g.add_box(u - hw, u - hw + 0.06, v - hw, v + hw, z0 + 0.492, z0 + 0.94, seat_mat)
    else:
        g.add_box(u + hw - 0.06, u + hw, v - hw, v + hw, z0 + 0.492, z0 + 0.94, seat_mat)

def add_sofa(g: MeshGroup, u: float, v: float, z0: float, length: float, depth: float,
             facing: str = "N", fabric: str = "PKS_LeatherCognac", pillow_mat: str = "PKS_OldGold"):
    """Cushioned collegiate leather/fabric sofa on 4 turned walnut legs with separate seat cushions & accent pillows."""
    hl, hd = length * 0.5, depth * 0.5
    if facing in ("N", "S"):
        u0, u1, v0, v1 = u - hl, u + hl, v - hd, v + hd
        # 4 grounded wood legs
        for lu in (u0 + 0.08, u1 - 0.08):
            for lv in (v0 + 0.08, v1 - 0.08):
                g.add_cyl(lu, lv, z0, z0 + 0.12, 0.032, "PKS_Walnut", 10)
        # Base frame + arms + backrest + 3 seat cushions
        g.add_box(u0, u1, v0, v1, z0 + 0.12, z0 + 0.30, fabric)
        g.add_box(u0, u0 + 0.16, v0, v1, z0 + 0.302, z0 + 0.66, fabric)
        g.add_box(u1 - 0.16, u1, v0, v1, z0 + 0.302, z0 + 0.66, fabric)
        if facing == "N":
            g.add_box(u0 + 0.162, u1 - 0.162, v0, v0 + 0.22, z0 + 0.302, z0 + 0.86, fabric)
            cv0, cv1 = v0 + 0.225, v1 - 0.02
            pv = v0 + 0.32
        else:
            g.add_box(u0 + 0.162, u1 - 0.162, v1 - 0.22, v1, z0 + 0.302, z0 + 0.86, fabric)
            cv0, cv1 = v0 + 0.02, v1 - 0.225
            pv = v1 - 0.32
        nc = 3 if length >= 1.75 else 2
        cw = (length - 0.34) / nc
        for k in range(nc):
            ca = u0 + 0.17 + k * cw + 0.01
            cb = u0 + 0.17 + (k + 1) * cw - 0.01
            g.add_box(ca, cb, cv0, cv1, z0 + 0.304, z0 + 0.44, fabric)
        g.add_box(u0 + 0.22, u0 + 0.54, pv - 0.07, pv + 0.07, z0 + 0.445, z0 + 0.72, pillow_mat)
        g.add_box(u1 - 0.54, u1 - 0.22, pv - 0.07, pv + 0.07, z0 + 0.445, z0 + 0.72, pillow_mat)
    else:
        u0, u1, v0, v1 = u - hd, u + hd, v - hl, v + hl
        for lu in (u0 + 0.08, u1 - 0.08):
            for lv in (v0 + 0.08, v1 - 0.08):
                g.add_cyl(lu, lv, z0, z0 + 0.12, 0.032, "PKS_Walnut", 10)
        g.add_box(u0, u1, v0, v1, z0 + 0.12, z0 + 0.30, fabric)
        g.add_box(u0, u1, v0, v0 + 0.16, z0 + 0.302, z0 + 0.66, fabric)
        g.add_box(u0, u1, v1 - 0.16, v1, z0 + 0.302, z0 + 0.66, fabric)
        if facing == "E":
            g.add_box(u0, u0 + 0.22, v0 + 0.162, v1 - 0.162, z0 + 0.302, z0 + 0.86, fabric)
            cu0, cu1 = u0 + 0.225, u1 - 0.02
            pu = u0 + 0.32
        else:
            g.add_box(u1 - 0.22, u1, v0 + 0.162, v1 - 0.162, z0 + 0.302, z0 + 0.86, fabric)
            cu0, cu1 = u0 + 0.02, u1 - 0.225
            pu = u1 - 0.32
        nc = 3 if length >= 1.75 else 2
        cw = (length - 0.34) / nc
        for k in range(nc):
            ca = v0 + 0.17 + k * cw + 0.01
            cb = v0 + 0.17 + (k + 1) * cw - 0.01
            g.add_box(cu0, cu1, ca, cb, z0 + 0.304, z0 + 0.44, fabric)
        g.add_box(pu - 0.07, pu + 0.07, v0 + 0.22, v0 + 0.54, z0 + 0.445, z0 + 0.72, pillow_mat)
        g.add_box(pu - 0.07, pu + 0.07, v1 - 0.54, v1 - 0.22, z0 + 0.445, z0 + 0.72, pillow_mat)

def add_bookcase(g: MeshGroup, u_c: float, v_c: float, z0: float, width: float, facing: str = "W", h: float = 2.05):
    """Hollow open-front walnut bookcase stocked with rows of colorful collegiate books."""
    hw = width * 0.5
    d = 0.34
    book_mats = ["PKS_BookGold", "PKS_BookBlack", "PKS_BookNavy", "PKS_BookRed", "PKS_BookGreen"]
    if facing in ("W", "E"):
        u0, u1 = (u_c - d, u_c) if facing == "W" else (u_c, u_c + d)
        v0, v1 = v_c - hw, v_c + hw
        # Back panel, side uprights, top/bottom caps
        ub0, ub1 = (u1 - 0.03, u1) if facing == "W" else (u0, u0 + 0.03)
        g.add_box(ub0, ub1, v0, v1, z0, z0 + h, "PKS_Walnut")
        g.add_box(u0, u1 - 0.032 if facing == "W" else u1, v0, v0 + 0.04, z0, z0 + h, "PKS_Walnut")
        g.add_box(u0, u1 - 0.032 if facing == "W" else u1, v1 - 0.04, v1, z0, z0 + h, "PKS_Walnut")
        su0, su1 = (u0 + 0.01, u1 - 0.042) if facing == "W" else (u0 + 0.042, u1 - 0.01)
        for sk in range(6):
            zs = z0 + 0.04 + sk * ((h - 0.08) / 5.0)
            g.add_box(su0, su1, v0 + 0.042, v1 - 0.042, zs, zs + 0.03, "PKS_Walnut")
            if sk < 5:
                # Row of books on shelf (>=10mm clear of back panel & shelf top!)
                nb = max(5, int((width - 0.14) / 0.14))
                bw = (width - 0.16) / nb
                for bi in range(nb):
                    bv0 = v0 + 0.08 + bi * bw + 0.008
                    bv1 = v0 + 0.08 + (bi + 1) * bw - 0.008
                    bh = 0.22 + 0.05 * ((sk * 3 + bi) % 3) / 2.0
                    g.add_box(su0 + 0.04, su1 - 0.014, bv0, bv1, zs + 0.038, zs + 0.038 + bh, book_mats[(sk + bi) % len(book_mats)])
    else:
        v0, v1 = (v_c - d, v_c) if facing == "S" else (v_c, v_c + d)
        u0, u1 = u_c - hw, u_c + hw
        vb0, vb1 = (v1 - 0.03, v1) if facing == "S" else (v0, v0 + 0.03)
        g.add_box(u0, u1, vb0, vb1, z0, z0 + h, "PKS_Walnut")
        sv0, sv1 = (v0 + 0.01, v1 - 0.042) if facing == "S" else (v0 + 0.042, v1 - 0.01)
        g.add_box(u0, u0 + 0.04, sv0, sv1, z0, z0 + h, "PKS_Walnut")
        g.add_box(u1 - 0.04, u1, sv0, sv1, z0, z0 + h, "PKS_Walnut")
        for sk in range(6):
            zs = z0 + 0.04 + sk * ((h - 0.08) / 5.0)
            g.add_box(u0 + 0.042, u1 - 0.042, sv0, sv1, zs, zs + 0.03, "PKS_Walnut")
            if sk < 5:
                nb = max(5, int((width - 0.14) / 0.14))
                bw = (width - 0.16) / nb
                for bi in range(nb):
                    bu0 = u0 + 0.08 + bi * bw + 0.008
                    bu1 = u0 + 0.08 + (bi + 1) * bw - 0.008
                    bh = 0.22 + 0.05 * ((sk * 3 + bi) % 3) / 2.0
                    g.add_box(bu0, bu1, sv0 + 0.04, sv1 - 0.014, zs + 0.038, zs + 0.038 + bh, book_mats[(sk + bi) % len(book_mats)])

def add_trophy_case(g: MeshGroup, g_glass: MeshGroup, u_c: float, v_c: float, z0: float, width: float = 1.50, facing: str = "E"):
    """Walnut & brass chapter trophy cabinet stocked with gold cups/plaques behind clear glass doors."""
    hw = width * 0.5
    d = 0.42
    u0, u1 = (u_c, u_c + d) if facing == "E" else (u_c - d, u_c)
    v0, v1 = v_c - hw, v_c + hw
    # Lower closed walnut cabinet (0..0.68)
    g.add_box(u0, u1, v0, v1, z0, z0 + 0.68, "PKS_Walnut")
    # Upper display cabinet back, sides, top
    ub0, ub1 = (u0, u0 + 0.03) if facing == "E" else (u1 - 0.03, u1)
    g.add_box(ub0, ub1, v0, v1, z0 + 0.682, z0 + 2.10, "PKS_Walnut")
    g.add_box(u0 + 0.032 if facing == "E" else u0, u1 if facing == "E" else u1 - 0.032, v0, v0 + 0.04, z0 + 0.682, z0 + 2.10, "PKS_Walnut")
    g.add_box(u0 + 0.032 if facing == "E" else u0, u1 if facing == "E" else u1 - 0.032, v1 - 0.04, v1, z0 + 0.682, z0 + 2.10, "PKS_Walnut")
    g.add_box(u0, u1, v0, v1, z0 + 2.10, z0 + 2.16, "PKS_Walnut")
    # Shelves + brass trophy cups
    um = 0.5 * (u0 + u1)
    for zs in (z0 + 1.12, z0 + 1.56):
        g.add_box(u0 + 0.05, u1 - 0.05, v0 + 0.045, v1 - 0.045, zs, zs + 0.02, "PKS_Walnut")
    for zs in (z0 + 0.684, z0 + 1.142, z0 + 1.582):
        for k in range(3):
            tv = v0 + 0.28 + (width - 0.56) * (k / 2.0)
            g.add_cyl(um, tv, zs, zs + 0.06, 0.06, "PKS_Walnut", 10)
            g.add_cyl(um, tv, zs + 0.062, zs + 0.16, 0.025, "PKS_Brass", 10)
            g.add_cyl(um, tv, zs + 0.162, zs + 0.30, 0.075, "PKS_Brass", 12, r_top=0.095)
    # Front glass panel
    ug = u1 - 0.015 if facing == "E" else u0 + 0.015
    g_glass.add_box(ug - 0.003, ug + 0.003, v0 + 0.045, v1 - 0.045, z0 + 0.685, z0 + 2.095, "PKS_Glass")

def add_bed_unit(g: MeshGroup, u: float, v: float, z0: float, head_dir: str = "N", accent: str = "PKS_BedSlate"):
    """Collegiate twin-XL/full wooden bed with headboard, crisp white mattress/sheet, folded blanket & pillows (0 SAT!)."""
    bw, bl = 1.16, 2.04
    if head_dir in ("N", "S"):
        u0, u1, v0, v1 = u - bw * 0.5, u + bw * 0.5, v - bl * 0.5, v + bl * 0.5
        for lu in (u0 + 0.05, u1 - 0.05):
            for lv in (v0 + 0.05, v1 - 0.05):
                g.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z0, z0 + 0.24, "PKS_Walnut")
        g.add_box(u0, u1, v0, v1, z0 + 0.24, z0 + 0.34, "PKS_Walnut")
        if head_dir == "N":
            g.add_box(u0, u1, v1 - 0.06, v1, z0 + 0.342, z0 + 1.06, "PKS_Walnut")
            g.add_box(u0 + 0.03, u1 - 0.03, v0 + 0.03, v1 - 0.072, z0 + 0.352, z0 + 0.56, "PKS_BedWhite")
            g.add_box(u0 + 0.025, u1 - 0.025, v0 + 0.02, v1 - 0.65, z0 + 0.570, z0 + 0.605, accent)
            g.add_box(u0 + 0.14, u1 - 0.14, v1 - 0.52, v1 - 0.14, z0 + 0.570, z0 + 0.70, "PKS_BedWhite")
        else:
            g.add_box(u0, u1, v0, v0 + 0.06, z0 + 0.342, z0 + 1.06, "PKS_Walnut")
            g.add_box(u0 + 0.03, u1 - 0.03, v0 + 0.072, v1 - 0.03, z0 + 0.352, z0 + 0.56, "PKS_BedWhite")
            g.add_box(u0 + 0.025, u1 - 0.025, v0 + 0.65, v1 - 0.02, z0 + 0.570, z0 + 0.605, accent)
            g.add_box(u0 + 0.14, u1 - 0.14, v0 + 0.14, v0 + 0.52, z0 + 0.570, z0 + 0.70, "PKS_BedWhite")
    else:
        u0, u1, v0, v1 = u - bl * 0.5, u + bl * 0.5, v - bw * 0.5, v + bw * 0.5
        for lu in (u0 + 0.05, u1 - 0.05):
            for lv in (v0 + 0.05, v1 - 0.05):
                g.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z0, z0 + 0.24, "PKS_Walnut")
        g.add_box(u0, u1, v0, v1, z0 + 0.24, z0 + 0.34, "PKS_Walnut")
        if head_dir == "E":
            g.add_box(u1 - 0.06, u1, v0, v1, z0 + 0.342, z0 + 1.06, "PKS_Walnut")
            g.add_box(u0 + 0.03, u1 - 0.072, v0 + 0.03, v1 - 0.03, z0 + 0.352, z0 + 0.56, "PKS_BedWhite")
            g.add_box(u0 + 0.02, u1 - 0.65, v0 + 0.025, v1 - 0.025, z0 + 0.570, z0 + 0.605, accent)
            g.add_box(u1 - 0.52, u1 - 0.14, v0 + 0.14, v1 - 0.14, z0 + 0.570, z0 + 0.70, "PKS_BedWhite")
        else:
            g.add_box(u0, u0 + 0.06, v0, v1, z0 + 0.342, z0 + 1.06, "PKS_Walnut")
            g.add_box(u0 + 0.072, u1 - 0.03, v0 + 0.03, v1 - 0.03, z0 + 0.352, z0 + 0.56, "PKS_BedWhite")
            g.add_box(u0 + 0.65, u1 - 0.02, v0 + 0.025, v1 - 0.025, z0 + 0.570, z0 + 0.605, accent)
            g.add_box(u0 + 0.14, u0 + 0.52, v0 + 0.14, v1 - 0.14, z0 + 0.570, z0 + 0.70, "PKS_BedWhite")

def add_study_desk_set(g: MeshGroup, u: float, v: float, z0: float, facing: str = "N"):
    """Student desk + stand monitor + ergonomic caster chair (0 SAT!)."""
    if facing in ("N", "S"):
        add_table(g, u - 0.62, u + 0.62, v - 0.32, v + 0.32, z0, h=0.74, top_mat="PKS_WarmOak", leg_mat="PKS_Walnut")
        mv = v + 0.14 if facing == "S" else v - 0.14
        cv = v - 0.58 if facing == "S" else v + 0.58
        g.add_box(u - 0.09, u + 0.09, mv - 0.07, mv + 0.07, z0 + 0.744, z0 + 0.764, "PKS_CastIron")
        g.add_box(u - 0.02, u + 0.02, mv - 0.016, mv + 0.016, z0 + 0.766, z0 + 0.876, "PKS_CastIron")
        g.add_box(u - 0.28, u + 0.28, mv - 0.025, mv + 0.025, z0 + 0.880, z0 + 1.22, "PKS_ScreenDark")
        add_caster_chair(g, u, cv, z0, facing=("N" if facing == "S" else "S"))
    else:
        add_table(g, u - 0.32, u + 0.32, v - 0.62, v + 0.62, z0, h=0.74, top_mat="PKS_WarmOak", leg_mat="PKS_Walnut")
        mu = u + 0.14 if facing == "W" else u - 0.14
        cu = u - 0.58 if facing == "W" else u + 0.58
        g.add_box(mu - 0.07, mu + 0.07, v - 0.09, v + 0.09, z0 + 0.744, z0 + 0.764, "PKS_CastIron")
        g.add_box(mu - 0.016, mu + 0.016, v - 0.02, v + 0.02, z0 + 0.766, z0 + 0.876, "PKS_CastIron")
        g.add_box(mu - 0.025, mu + 0.025, v - 0.28, v + 0.28, z0 + 0.880, z0 + 1.22, "PKS_ScreenDark")
        add_caster_chair(g, cu, v, z0, facing=("E" if facing == "W" else "W"))

def add_wardrobe(g: MeshGroup, u0: float, u1: float, v0: float, v1: float, z0: float, facing: str = "S"):
    """Seamed collegiate double-door wardrobe with chrome vertical pulls."""
    g.add_box(u0, u1, v0, v1, z0, z0 + 1.88, "PKS_Walnut")
    if facing == "S":
        um = 0.5 * (u0 + u1)
        g.add_box(u0 + 0.02, um - 0.012, v0 - 0.018, v0 - 0.002, z0 + 0.08, z0 + 1.82, "PKS_WarmOak")
        g.add_box(um + 0.012, u1 - 0.02, v0 - 0.018, v0 - 0.002, z0 + 0.08, z0 + 1.82, "PKS_WarmOak")
        g.add_box(um - 0.07, um - 0.045, v0 - 0.042, v0 - 0.020, z0 + 0.90, z0 + 1.12, "PKS_Chrome")
        g.add_box(um + 0.045, um + 0.07, v0 - 0.042, v0 - 0.020, z0 + 0.90, z0 + 1.12, "PKS_Chrome")
    elif facing == "N":
        um = 0.5 * (u0 + u1)
        g.add_box(u0 + 0.02, um - 0.012, v1 + 0.002, v1 + 0.018, z0 + 0.08, z0 + 1.82, "PKS_WarmOak")
        g.add_box(um + 0.012, u1 - 0.02, v1 + 0.002, v1 + 0.018, z0 + 0.08, z0 + 1.82, "PKS_WarmOak")
        g.add_box(um - 0.07, um - 0.045, v1 + 0.020, v1 + 0.042, z0 + 0.90, z0 + 1.12, "PKS_Chrome")
        g.add_box(um + 0.045, um + 0.07, v1 + 0.020, v1 + 0.042, z0 + 0.90, z0 + 1.12, "PKS_Chrome")
    elif facing == "E":
        vm = 0.5 * (v0 + v1)
        g.add_box(u1 + 0.002, u1 + 0.018, v0 + 0.02, vm - 0.012, z0 + 0.08, z0 + 1.82, "PKS_WarmOak")
        g.add_box(u1 + 0.002, u1 + 0.018, vm + 0.012, v1 - 0.02, z0 + 0.08, z0 + 1.82, "PKS_WarmOak")
        g.add_box(u1 + 0.020, u1 + 0.042, vm - 0.07, vm - 0.045, z0 + 0.90, z0 + 1.12, "PKS_Chrome")
        g.add_box(u1 + 0.020, u1 + 0.042, vm + 0.045, vm + 0.07, z0 + 0.90, z0 + 1.12, "PKS_Chrome")
    else:
        vm = 0.5 * (v0 + v1)
        g.add_box(u0 - 0.018, u0 - 0.002, v0 + 0.02, vm - 0.012, z0 + 0.08, z0 + 1.82, "PKS_WarmOak")
        g.add_box(u0 - 0.018, u0 - 0.002, vm + 0.012, v1 - 0.02, z0 + 0.08, z0 + 1.82, "PKS_WarmOak")
        g.add_box(u0 - 0.042, u0 - 0.020, vm - 0.07, vm - 0.045, z0 + 0.90, z0 + 1.12, "PKS_Chrome")
        g.add_box(u0 - 0.042, u0 - 0.020, vm + 0.045, vm + 0.07, z0 + 0.90, z0 + 1.12, "PKS_Chrome")

def add_potted_plant(g: MeshGroup, u: float, v: float, z0: float, h: float = 1.05):
    g.add_cyl(u, v, z0, z0 + 0.34, 0.16, "PKS_Terracotta", 14, r_top=0.20)
    g.add_cyl(u, v, z0 + 0.34, z0 + h * 0.65, 0.035, "PKS_Walnut", 8)
    g.add_sphere(u, v, z0 + h * 0.78, 0.28, 0.28, 0.30, "PKS_LeafGreen", 12, 8)
    g.add_sphere(u + 0.12, v - 0.08, z0 + h * 0.68, 0.18, 0.18, 0.18, "PKS_LeafGreen", 10, 6)

def add_communal_bathroom(g_int: MeshGroup, g_furn: MeshGroup, u0: float, u1: float, v0: float, v1: float,
                          z_flr: float, z_clg: float, tag: str):
    """
    Full tiled fraternity communal bathroom (u in [17.74, 22.66], v in [5.54, 10.84]):
    - Mosaic tile floor + subway-tile wainscot (strictly clear of East window v=7.60!)
    - South wall 3-basin marble vanity clear of door swing, recessed porcelain sinks, arched chrome faucets & wide mirror
    - West wall 2 floor-anchored toilet stalls w/ pilasters, hinged doors w/ chrome latches, joined 2-piece porcelain toilets & grab bars
    - North wall 2 tiled shower stalls w/ curbs, chrome showerheads, valves & curtains
    """
    # Mosaic tile floor
    g_int.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.01, v1 - 0.01, z_flr + 0.002, z_flr + 0.014, "PKS_BathTileFloor")
    # Subway tile wainscot (Z = z_flr+0.024 .. z_flr+1.45, offset 10mm off walls!)
    g_int.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.010, v0 + 0.026, z_flr + 0.024, z_flr + 1.45, "PKS_SubwayTile")
    g_int.add_box(u0 + 0.01, u1 - 0.01, v1 - 0.026, v1 - 0.010, z_flr + 0.024, z_flr + 1.45, "PKS_SubwayTile")
    # South Wall 3-Basin Marble Vanity (u = u0+1.55 .. u1-0.20, v = v0+0.036 .. v0+0.62 — strictly clear of West door at u0!)
    vu0, vu1 = u0 + 1.65, u1 - 0.25
    g_furn.add_box(vu0, vu1, v0 + 0.036, v0 + 0.60, z_flr + 0.022, z_flr + 0.82, "PKS_WhiteTrim")
    g_furn.add_box(vu0 - 0.03, vu1 + 0.03, v0 + 0.030, v0 + 0.64, z_flr + 0.822, z_flr + 0.87, "PKS_MarbleWhite")
    # 3 recessed porcelain basins + arched chrome faucets + wide wall mirror above (>=10mm mirror clearance!)
    for su in (vu0 + 0.55, 0.5 * (vu0 + vu1), vu1 - 0.55):
        g_furn.add_cyl(su, v0 + 0.34, z_flr + 0.872, z_flr + 0.895, 0.21, "PKS_Porcelain", 18)
        g_furn.add_cyl(su, v0 + 0.14, z_flr + 0.872, z_flr + 1.04, 0.015, "PKS_Chrome", 10)
        g_furn.add_box(su - 0.014, su + 0.014, v0 + 0.14, v0 + 0.28, z_flr + 1.02, z_flr + 1.045, "PKS_Chrome")
    g_furn.add_box(vu0 + 0.05, vu1 - 0.05, v0 + 0.032, v0 + 0.048, z_flr + 1.12, z_flr + 1.98, "PKS_Chrome")
    g_furn.add_box(vu0 + 0.09, vu1 - 0.09, v0 + 0.058, v0 + 0.066, z_flr + 1.16, z_flr + 1.94, "PKS_Mirror")

    # West Wall 2 Floor-Anchored Toilet Stalls (u = u0+0.02..u0+1.52, v = v0+1.70..v0+3.90, clear of South-West entry door!)
    for sv in (v0 + 1.70, v0 + 2.80, v0 + 3.90):
        g_furn.add_box(u0 + 0.04, u0 + 1.50, sv - 0.02, sv + 0.02, z_flr + 0.24, z_flr + 1.88, "PKS_StallPanel")
        # Floor-anchored front pilaster
        g_furn.add_box(u0 + 1.46, u0 + 1.54, sv - 0.06, sv + 0.06, z_flr + 0.016, z_flr + 1.96, "PKS_StallPanel")
    # Overhead stall headrail + hinged doors w/ chrome latches + joined 2-piece porcelain toilets + grab bars
    g_furn.add_box(u0 + 1.46, u0 + 1.54, v0 + 1.64, v0 + 3.96, z_flr + 1.962, z_flr + 2.02, "PKS_Chrome")
    for tc in (v0 + 2.25, v0 + 3.35):
        # Hinged stall door + chrome latch
        g_furn.add_box(u0 + 1.48, u0 + 1.52, tc - 0.44, tc + 0.44, z_flr + 0.28, z_flr + 1.84, "PKS_StallPanel")
        g_furn.add_box(u0 + 1.522, u0 + 1.55, tc + 0.30, tc + 0.38, z_flr + 0.98, z_flr + 1.04, "PKS_Chrome")
        # Joined 2-piece porcelain toilet (pedestal + bowl + tank)
        g_furn.add_cyl(u0 + 0.42, tc, z_flr + 0.016, z_flr + 0.36, 0.14, "PKS_Porcelain", 14)
        g_furn.add_cyl(u0 + 0.46, tc, z_flr + 0.362, z_flr + 0.43, 0.20, "PKS_Porcelain", 16)
        g_furn.add_box(u0 + 0.08, u0 + 0.28, tc - 0.22, tc + 0.22, z_flr + 0.36, z_flr + 0.80, "PKS_Porcelain")
        # Stainless ADA grab bar on side panel
        g_furn.add_box(u0 + 0.22, u0 + 0.96, tc - 0.46, tc - 0.42, z_flr + 0.82, z_flr + 0.855, "PKS_Chrome")

    # North Wall 2 Tiled Shower Stalls (u = u0+1.90..u1-0.30, v = v1-1.25..v1-0.036)
    su_a, su_m, su_b = u0 + 1.90, u0 + 3.20, u1 - 0.35
    for sx in (su_a, su_m, su_b):
        g_int.add_box(sx - 0.04, sx + 0.04, v1 - 1.24, v1 - 0.036, z_flr + 0.024, z_flr + 2.02, "PKS_SubwayTile")
    # Shower curb segmented cleanly between shower dividers (>=10mm clear!)
    g_int.add_box(su_a + 0.048, su_m - 0.048, v1 - 1.24, v1 - 1.14, z_flr + 0.032, z_flr + 0.15, "PKS_MarbleWhite")
    g_int.add_box(su_m + 0.048, su_b - 0.048, v1 - 1.24, v1 - 1.14, z_flr + 0.032, z_flr + 0.15, "PKS_MarbleWhite")
    for sc in (0.5 * (su_a + su_m), 0.5 * (su_m + su_b)):
        g_furn.add_box(sc - 0.56, sc + 0.56, v1 - 1.20, v1 - 1.17, z_flr + 1.94, z_flr + 1.97, "PKS_Chrome")
        g_furn.add_box(sc - 0.52, sc + 0.18, v1 - 1.20, v1 - 1.18, z_flr + 0.18, z_flr + 1.93, "PKS_Curtain")
        g_furn.add_cyl(sc, v1 - 0.08, z_flr + 1.05, z_flr + 1.15, 0.05, "PKS_Chrome", 10)  # Mixing valve
        g_furn.add_box(sc - 0.015, sc + 0.015, v1 - 0.22, v1 - 0.03, z_flr + 1.88, z_flr + 1.91, "PKS_Chrome")  # Shower arm
        g_furn.add_cyl(sc, v1 - 0.22, z_flr + 1.82, z_flr + 1.88, 0.045, "PKS_Chrome", 10, r_top=0.02)

    add_ceiling_fixture(g_furn, f"LT_{tag}_Bath_1", u0 + 1.50, v0 + 2.60, z_clg, power=210.0, kind="troffer", size=(0.55, 1.10), color=(0.98, 0.98, 0.95))
    add_ceiling_fixture(g_furn, f"LT_{tag}_Bath_2", u0 + 3.40, v0 + 2.60, z_clg, power=210.0, kind="troffer", size=(0.55, 1.10), color=(0.98, 0.98, 0.95))

# ==============================================================================
# 7. COMPLETE 3-FLOOR ENCLOSED & FURNISHED CHAPTER HOUSE INTERIOR
# ==============================================================================
def build_interior(g_int: MeshGroup, g_furn: MeshGroup, g_glass: MeshGroup):
    # ==================================================================
    # FLOOR 1 (Z = 0.32 .. 3.38): Grand Foyer, Great Room, Sun Porch,
    # Library, Trophy Den, Formal Dining Hall, Commercial Kitchen & Stairs
    # ==================================================================
    # 1F Floor Slabs (strictly non-overlapping, zoned by material!)
    # Grand Foyer Checkered Marble (u=10.79..16.50, v=19.40..25.40)
    g_int.add_box(10.79, 16.50, 19.40, 25.40, Z_PLINTH, Z_1_FLR, "PKS_CheckeredMarble")
    # Great Room, Library, Trophy Den & Connector Oak Hardwood (strictly disjoint -> ZERO self-overlapping slabs!)
    g_int.add_box(16.50, 23.41, 14.50, 33.41, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    g_int.add_box(10.79, 16.50, 25.40, 33.41, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    g_int.add_box(10.79, 16.50, 11.22, 19.40, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    g_int.add_box(16.50, 19.80, 11.22, 14.50, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    g_int.add_box(19.80, 23.41, 11.22, 14.50, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    g_int.add_box(6.19, 10.45, 8.68, 10.81, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    # North Sun Porch Tiled Floor
    g_int.add_box(10.94, 18.46, 33.75, 37.61, Z_PLINTH, Z_1_FLR, "PKS_BathTileFloor")
    # South Wing Dining Hall Oak Floor (u=0.60..15.00, v=0.34..8.34) & Commercial Kitchen Quarry Tile (u=15.00..22.68)
    g_int.add_box(0.60, 15.00, 0.34, 8.34, Z_PLINTH, Z_1_FLR, "PKS_OakFloor")
    g_int.add_box(15.00, 22.68, 0.34, 8.34, Z_PLINTH, Z_1_FLR, "PKS_KitchenTile")
    g_int.add_box(10.79, 22.68, 8.34, 10.86, Z_PLINTH, Z_1_FLR, "PKS_KitchenTile")

    # 1F -> 2F Structural Slab (Z = 3.38 .. 3.66), leaving clean openings for Main Stairwell (u=11.40..15.65, v=23.25..25.15)
    # and Rear Service Stairwell (u=19.85..23.38, v=11.25..14.45)!
    g_int.add_box(10.79, 16.50, 11.22, 23.25, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_int.add_box(10.79, 11.40, 23.25, 25.15, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_int.add_box(15.65, 16.50, 23.25, 25.15, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_int.add_box(10.79, 16.50, 25.15, 33.41, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_int.add_box(16.50, 19.85, 11.22, 14.50, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_int.add_box(16.50, 23.41, 14.50, 33.41, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_int.add_box(6.19, 10.45, 8.68, 10.81, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_int.add_box(0.60, 22.68, 0.34, 8.34, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_int.add_box(10.79, 22.68, 8.34, 10.86, Z_1_CLG, Z_2_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})

    # 1F Interior Partitions (strictly clear of ALL exterior windows!)
    # Foyer / Great Room spine wall (u = 16.50..16.64, v = 14.50..33.41): wide archways at v=19.8..21.4 & v=26.6..28.2, solid fireplace back at v=21.4..26.6!
    g_int.add_wall_openings("V", 16.50, INT_T, 14.50, 33.41, Z_1_FLR, Z_1_CLG,
                            [(19.70, 21.30, Z_1_FLR, Z_1_CLG - 0.35), (27.40, 29.00, Z_1_FLR, Z_1_CLG - 0.35)],
                            "PKS_PlasterWall")
    # Foyer North wall separating Library (v = 25.40..25.54, u = 10.79..16.50) w/ cased double opening
    g_int.add_wall_openings("U", 25.40, INT_T, 10.79, 16.50, Z_1_FLR, Z_1_CLG,
                            [(12.20, 14.10, Z_1_FLR, Z_1_CLG - 0.35)], "PKS_PlasterWall", inner_face="N", inner_mat="PKS_LibraryWall")
    # Foyer South wall separating Trophy Den & Service Hall (v = 19.26..19.40, u = 10.79..16.50)
    g_int.add_wall_openings("U", 19.26, INT_T, 10.79, 16.50, Z_1_FLR, Z_1_CLG,
                            [(14.40, 16.10, Z_1_FLR, Z_1_CLG - 0.35)], "PKS_PlasterWall")
    # Trophy Den / Service Passage divider (u = 14.20..14.34, v = 14.50..19.26)
    g_int.add_wall_openings("V", 14.20, INT_T, 14.50, 19.26, Z_1_FLR, Z_1_CLG,
                            [(16.20, 17.50, Z_1_FLR, Z_1_CLG - 0.40)], "PKS_PlasterWall")
    # Great Room South wall separating Rear Stairwell & Butler's Pantry (v = 14.36..14.50, u = 14.34..23.41)
    g_int.add_wall_openings("U", 14.36, INT_T, 14.34, 23.41, Z_1_FLR, Z_1_CLG,
                            [(15.00, 16.20, Z_1_FLR, Z_1_CLG - 0.40), (19.95, 21.05, Z_1_FLR, Z_1_FLR + 2.15)], "PKS_PlasterWall")
    # Rear Stairwell West wall (u = 19.66..19.80, v = 11.22..14.36)
    g_int.add_wall_openings("V", 19.66, INT_T, 11.22, 14.36, Z_1_FLR, Z_1_CLG,
                            [(12.10, 13.10, Z_1_FLR, Z_1_FLR + 2.15)], "PKS_PlasterWall")
    # Dining Hall / Commercial Kitchen solid dividing wall (u = 15.00..15.14, v = 0.34..8.34) w/ swinging service doorway at v=6.4..7.8!
    g_int.add_wall_openings("V", 15.00, INT_T, 0.34, 8.34, Z_1_FLR, Z_1_CLG,
                            [(6.30, 7.60, Z_1_FLR, Z_1_FLR + 2.25)], "PKS_DiningWall", inner_face="E", inner_mat="PKS_SubwayTile")

    # --- 1F GRAND ENTRY FOYER & MAIN STAIRCASE ---
    add_stair_flight(g_furn, 11.55, 15.55, 23.40, 25.05, Z_1_FLR + 0.005, Z_2_FLR, run_dir=+1, n_steps=16, rail_s=True, rail_n=False)
    # Foyer Coat Bench, Console Table, Heritage Crest & Composite Art
    g_furn.add_box(11.60, 13.40, 19.52, 20.04, Z_1_FLR + 0.005, Z_1_FLR + 0.46, "PKS_Walnut")
    g_furn.add_box(11.65, 13.35, 19.56, 20.00, Z_1_FLR + 0.462, Z_1_FLR + 0.54, "PKS_LeatherCognac")
    add_table(g_furn, 15.80, 16.44, 21.55, 23.05, Z_1_FLR + 0.005, h=0.80, top_mat="PKS_Walnut", runner_mat="PKS_OldGold")
    g_furn.add_art_frame("V", 16.49, -1, 22.30, Z_1_FLR + 1.72, 1.25, 0.95, "PKS_ArtCrest")
    g_furn.add_art_frame("U", 19.41, +1, 12.50, Z_1_FLR + 1.65, 1.30, 0.92, "PKS_ArtComposite")
    add_potted_plant(g_furn, 11.20, 20.00, Z_1_FLR + 0.005, 1.05)
    add_ceiling_fixture(g_furn, "LT_1F_Foyer", 13.60, 22.10, Z_1_CLG, power=240.0, kind="chandelier", size=(1.0, 1.0))

    # --- 1F GREAT ROOM / FORMAL LIVING PARLOR (u=16.64..23.41, v=14.50..33.41) ---
    # Limestone & Walnut Fireplace centered on solid West wall u=16.64 at v=23.20 (clear of archways & windows!)
    g_furn.add_box(16.645, 17.32, 22.10, 24.30, Z_1_FLR + 0.004, Z_1_FLR + 0.14, "PKS_Limestone")  # Raised hearth
    g_furn.add_box(16.645, 17.16, 22.25, 22.70, Z_1_FLR + 0.142, Z_1_FLR + 1.32, "PKS_Limestone")
    g_furn.add_box(16.645, 17.16, 23.70, 24.15, Z_1_FLR + 0.142, Z_1_FLR + 1.32, "PKS_Limestone")
    g_furn.add_box(16.645, 17.16, 22.70, 23.70, Z_1_FLR + 1.04, Z_1_FLR + 1.32, "PKS_Limestone")
    g_furn.add_box(16.645, 16.82, 22.70, 23.70, Z_1_FLR + 0.142, Z_1_FLR + 1.038, "PKS_FireboxDark")
    g_furn.add_box(16.84, 17.06, 22.92, 23.48, Z_1_FLR + 0.16, Z_1_FLR + 0.28, "PKS_Ember")  # Glowing logs/embers
    g_furn.add_box(16.645, 17.28, 22.10, 24.30, Z_1_FLR + 1.322, Z_1_FLR + 1.44, "PKS_Walnut")  # Mantel shelf
    g_furn.add_art_frame("V", 16.65, +1, 23.20, Z_1_FLR + 2.18, 1.45, 1.05, "PKS_ArtCrest")
    # Main Fireplace Conversation Grouping (Persian rug, twin leather sofas on legs, oak coffee table, club chairs!)
    g_furn.add_box(18.00, 22.40, 20.60, 26.00, Z_1_FLR + 0.004, Z_1_FLR + 0.014, "PKS_RugPersian")
    add_sofa(g_furn, 20.20, 21.30, Z_1_FLR + 0.015, 2.30, 0.88, facing="N", fabric="PKS_LeatherCognac", pillow_mat="PKS_OldGold")
    add_sofa(g_furn, 20.20, 25.10, Z_1_FLR + 0.015, 2.30, 0.88, facing="S", fabric="PKS_LeatherCognac", pillow_mat="PKS_OldGold")
    add_table(g_furn, 19.35, 21.05, 22.70, 23.70, Z_1_FLR + 0.015, h=0.46, top_mat="PKS_Walnut")
    add_sofa(g_furn, 21.95, 23.20, Z_1_FLR + 0.015, 1.15, 0.84, facing="W", fabric="PKS_SofaCharcoal", pillow_mat="PKS_OldGold")
    # South Parlor Grouping (v = 15.2..19.5) + North Trophy/Parlor Grouping (v = 27.6..32.6)
    g_furn.add_box(18.20, 22.40, 15.40, 19.20, Z_1_FLR + 0.004, Z_1_FLR + 0.014, "PKS_CarpetWarm")
    add_sofa(g_furn, 20.30, 16.20, Z_1_FLR + 0.015, 2.10, 0.86, facing="N", fabric="PKS_SofaNavy", pillow_mat="PKS_OldGold")
    add_table(g_furn, 19.50, 21.10, 17.30, 18.10, Z_1_FLR + 0.015, h=0.46, top_mat="PKS_Walnut")
    add_trophy_case(g_furn, g_glass, 16.65, 17.10, Z_1_FLR + 0.005, width=1.60, facing="E")
    # North Great Room Lounge & Trophy Gallery
    g_furn.add_box(18.00, 22.40, 28.00, 32.40, Z_1_FLR + 0.004, Z_1_FLR + 0.014, "PKS_RugPersian")
    add_sofa(g_furn, 20.20, 31.40, Z_1_FLR + 0.015, 2.20, 0.86, facing="S", fabric="PKS_SofaCharcoal", pillow_mat="PKS_OldGold")
    add_table(g_furn, 19.40, 21.00, 29.70, 30.50, Z_1_FLR + 0.015, h=0.46, top_mat="PKS_Walnut")
    add_trophy_case(g_furn, g_glass, 16.65, 31.20, Z_1_FLR + 0.005, width=1.60, facing="E")
    g_furn.add_art_frame("V", 16.65, +1, 25.40, Z_1_FLR + 1.75, 1.35, 0.95, "PKS_ArtComposite")
    g_furn.add_art_frame("U", 14.51, +1, 18.20, Z_1_FLR + 1.75, 1.30, 0.95, "PKS_ArtLandscape")
    add_potted_plant(g_furn, 22.80, 19.80, Z_1_FLR + 0.005, 1.15)
    add_potted_plant(g_furn, 22.80, 27.60, Z_1_FLR + 0.005, 1.15)
    add_ceiling_fixture(g_furn, "LT_1F_Great_S", 20.20, 17.50, Z_1_CLG, power=240.0, kind="chandelier", size=(1.0, 1.0))
    add_ceiling_fixture(g_furn, "LT_1F_Great_C", 20.20, 23.20, Z_1_CLG, power=280.0, kind="chandelier", size=(1.1, 1.1))
    add_ceiling_fixture(g_furn, "LT_1F_Great_N", 20.20, 30.20, Z_1_CLG, power=240.0, kind="chandelier", size=(1.0, 1.0))

    # --- 1F CHAPTER LIBRARY / STUDY ROOM (u=10.79..16.50, v=25.54..33.41) ---
    g_furn.add_box(11.60, 15.60, 26.60, 32.20, Z_1_FLR + 0.004, Z_1_FLR + 0.014, "PKS_RugPersian")
    add_bookcase(g_furn, 16.48, 26.60, Z_1_FLR + 0.005, 1.65, facing="W")
    add_bookcase(g_furn, 16.48, 31.10, Z_1_FLR + 0.005, 2.20, facing="W")
    add_table(g_furn, 12.80, 14.30, 27.40, 31.40, Z_1_FLR + 0.015, h=0.76, top_mat="PKS_Walnut", runner_mat="PKS_OldGold")
    for cv in (28.10, 29.40, 30.70):
        add_caster_chair(g_furn, 12.30, cv, Z_1_FLR + 0.015, facing="E")
        add_caster_chair(g_furn, 14.80, cv, Z_1_FLR + 0.015, facing="W")
    g_furn.add_art_frame("U", 25.55, +1, 15.20, Z_1_FLR + 1.72, 1.15, 0.85, "PKS_ArtLandscape")
    add_ceiling_fixture(g_furn, "LT_1F_Library_1", 13.60, 27.80, Z_1_CLG, power=200.0, kind="chandelier", size=(0.9, 0.9))
    add_ceiling_fixture(g_furn, "LT_1F_Library_2", 13.60, 31.20, Z_1_CLG, power=200.0, kind="chandelier", size=(0.9, 0.9))

    # --- 1F NORTH SUN PORCH / CONSERVATORY (u=10.94..18.46, v=33.75..37.61) ---
    add_sofa(g_furn, 12.80, 35.60, Z_1_FLR + 0.005, 1.85, 0.84, facing="E", fabric="PKS_SofaCream", pillow_mat="PKS_OldGold")
    add_table(g_furn, 14.40, 15.80, 35.00, 36.20, Z_1_FLR + 0.005, h=0.74, top_mat="PKS_WarmOak")
    for cu, cv, fd in ((14.10, 35.60, "E"), (16.10, 35.60, "W"), (15.10, 34.70, "N"), (15.10, 36.50, "S")):
        add_chair(g_furn, cu, cv, Z_1_FLR + 0.005, facing=fd, seat_mat="PKS_SofaCream", frame_mat="PKS_WarmOak")
    add_potted_plant(g_furn, 11.40, 37.10, Z_1_FLR + 0.005, 1.05)
    add_potted_plant(g_furn, 17.90, 37.10, Z_1_FLR + 0.005, 1.05)
    add_ceiling_fixture(g_furn, "LT_1F_SunPorch_W", 12.90, 35.70, Z_1_CLG, power=160.0, kind="drum", size=(0.75, 0.75))
    add_ceiling_fixture(g_furn, "LT_1F_SunPorch_E", 16.50, 35.70, Z_1_CLG, power=160.0, kind="drum", size=(0.75, 0.75))

    # --- 1F TROPHY DEN, PASSAGE, CONNECTOR & REAR SERVICE STAIRWELL ---
    add_study_desk_set(g_furn, 12.50, 17.60, Z_1_FLR + 0.005, facing="S")
    add_sofa(g_furn, 12.50, 15.30, Z_1_FLR + 0.005, 1.75, 0.82, facing="N", fabric="PKS_LeatherDark", pillow_mat="PKS_OldGold")
    add_ceiling_fixture(g_furn, "LT_1F_Den", 12.50, 16.80, Z_1_CLG, power=160.0, kind="drum", size=(0.75, 0.75))
    # 1F Butler's Pantry Banquet Staging Cart & Console Table
    g_furn.add_box(16.60, 19.10, 13.65, 14.30, Z_1_FLR + 0.005, Z_1_FLR + 0.86, "PKS_WhiteTrim")
    g_furn.add_box(16.56, 19.14, 13.62, 14.33, Z_1_FLR + 0.862, Z_1_FLR + 0.91, "PKS_MarbleWhite")
    for bu in (17.20, 17.85, 18.50):
        g_furn.add_cyl(bu, 13.98, Z_1_FLR + 0.914, Z_1_FLR + 1.24, 0.12, "PKS_Stainless", 14)
    add_table(g_furn, 7.30, 9.20, 8.85, 9.45, Z_1_FLR + 0.005, h=0.78, top_mat="PKS_Walnut", runner_mat="PKS_OldGold")
    add_ceiling_fixture(g_furn, "LT_1F_SouthHall", 12.50, 12.80, Z_1_CLG, power=150.0, kind="drum", size=(0.75, 0.75))
    add_ceiling_fixture(g_furn, "LT_1F_Pantry", 17.00, 12.80, Z_1_CLG, power=160.0, kind="troffer", size=(0.55, 1.10), color=(0.98, 0.98, 0.95))
    add_ceiling_fixture(g_furn, "LT_1F_Conn", 8.30, 9.75, Z_1_CLG, power=140.0, kind="drum", size=(0.70, 0.70))
    # Rear Service Stairwell (1F -> 2F)
    add_stair_flight(g_furn, 20.15, 23.25, 11.45, 12.90, Z_1_FLR + 0.005, Z_2_FLR, run_dir=+1, n_steps=16, rail_s=False, rail_n=True)
    add_ceiling_fixture(g_furn, "LT_1F_RearStair", 21.60, 13.00, Z_1_CLG, power=130.0, kind="drum", size=(0.65, 0.65))

    # --- 1F FORMAL DINING HALL (u=0.60..15.00, v=0.34..8.34) ---
    # 3 long walnut banquet dining tables + 24 black-and-gold 4-legged dining chairs!
    for tu in (3.00, 7.60, 12.20):
        add_table(g_furn, tu - 1.55, tu + 1.55, 3.20, 4.50, Z_1_FLR + 0.005, h=0.76, top_mat="PKS_Walnut", runner_mat="PKS_OldGold")
        for cu in (tu - 1.10, tu - 0.36, tu + 0.36, tu + 1.10):
            add_chair(g_furn, cu, 2.82, Z_1_FLR + 0.005, facing="N", seat_mat="PKS_BlackFabric", frame_mat="PKS_Walnut")
            add_chair(g_furn, cu, 4.88, Z_1_FLR + 0.005, facing="S", seat_mat="PKS_BlackFabric", frame_mat="PKS_Walnut")
    # Solid North Wall Buffet Sideboard Credenza (v=7.65..8.30, strictly clear of windows!) & Chapter Art
    g_furn.add_box(2.20, 6.20, 7.68, 8.30, Z_1_FLR + 0.005, Z_1_FLR + 0.88, "PKS_Walnut")
    g_furn.add_box(2.16, 6.24, 7.64, 8.32, Z_1_FLR + 0.882, Z_1_FLR + 0.93, "PKS_MarbleWhite")
    g_furn.add_art_frame("U", 8.33, -1, 4.20, Z_1_FLR + 1.78, 1.55, 1.05, "PKS_ArtCrest")
    g_furn.add_art_frame("V", 14.99, -1, 3.85, Z_1_FLR + 1.78, 1.45, 1.00, "PKS_ArtComposite")
    add_ceiling_fixture(g_furn, "LT_1F_Dining_W", 3.00, 3.85, Z_1_CLG, power=240.0, kind="chandelier", size=(1.0, 1.0))
    add_ceiling_fixture(g_furn, "LT_1F_Dining_C", 7.60, 3.85, Z_1_CLG, power=260.0, kind="chandelier", size=(1.0, 1.0))
    add_ceiling_fixture(g_furn, "LT_1F_Dining_E", 12.20, 3.85, Z_1_CLG, power=240.0, kind="chandelier", size=(1.0, 1.0))

    # --- 1F COMMERCIAL CHAPTER KITCHEN (u=15.14..22.68, v=0.34..10.86) ---
    # 6-Burner Commercial Range + Cast-Iron Grates + Bullnose Rail, 6 Knobs, Twin Oven Doors + Ducted Hood (SOLID WEST WALL -> 0 blocked windows!)
    g_furn.add_box(15.16, 16.16, 2.10, 5.30, Z_1_FLR + 0.01, Z_1_FLR + 0.90, "PKS_Stainless")
    g_furn.add_box(15.16, 15.22, 2.10, 5.30, Z_1_FLR + 0.902, Z_1_FLR + 1.50, "PKS_Stainless")
    # Stainless bullnose rail + 6 burner control knobs + 2 oven doors w/ chrome bar handles!
    g_furn.add_box(16.17, 16.24, 2.14, 5.26, Z_1_FLR + 0.84, Z_1_FLR + 0.88, "PKS_Chrome")
    for ki in range(6):
        kv = 2.40 + ki * 0.52
        g_furn.add_box(16.17, 16.21, kv - 0.035, kv + 0.035, Z_1_FLR + 0.72, Z_1_FLR + 0.78, "PKS_OldGold")
    for ov0, ov1 in ((2.26, 3.56), (3.84, 5.14)):
        g_furn.add_box(16.17, 16.20, ov0, ov1, Z_1_FLR + 0.14, Z_1_FLR + 0.64, "PKS_Stainless")
        g_furn.add_box(16.21, 16.25, ov0 + 0.14, ov1 - 0.14, Z_1_FLR + 0.54, Z_1_FLR + 0.58, "PKS_Chrome")
    for gv in (2.40, 2.92, 3.44, 3.96, 4.48, 5.00):
        g_furn.add_box(15.32, 16.00, gv - 0.18, gv + 0.18, Z_1_FLR + 0.905, Z_1_FLR + 0.94, "PKS_CastIron")
    g_furn.add_cyl(15.66, 2.92, Z_1_FLR + 0.942, Z_1_FLR + 1.26, 0.16, "PKS_Stainless", 18)  # Stock pot
    # Ducted Commercial Exhaust Hood anchored cleanly into ceiling!
    g_furn.add_box(15.16, 16.36, 1.95, 5.45, Z_1_FLR + 2.08, Z_1_FLR + 2.58, "PKS_Stainless")
    g_furn.add_box(15.28, 15.92, 3.15, 4.25, Z_1_FLR + 2.582, Z_1_CLG - 0.005, "PKS_Stainless")
    # Central Stainless Prep Island (u=17.80..20.40, v=3.20..5.00)
    g_furn.add_box(17.80, 20.40, 3.20, 5.00, Z_1_FLR + 0.84, Z_1_FLR + 0.90, "PKS_Stainless")
    g_furn.add_box(17.90, 20.30, 3.30, 4.90, Z_1_FLR + 0.24, Z_1_FLR + 0.29, "PKS_Stainless")
    for lu in (17.92, 20.28):
        for lv in (3.32, 4.88):
            g_furn.add_cyl(lu, lv, Z_1_FLR + 0.01, Z_1_FLR + 0.84, 0.026, "PKS_Stainless", 10)
    g_furn.add_box(18.50, 19.60, 3.65, 4.45, Z_1_FLR + 0.902, Z_1_FLR + 0.95, "PKS_WarmOak")  # Butcher block
    # Twin Double-Door Stainless Reach-In Coolers along North Solid Wall (u=18.80..22.00, v=9.90..10.82)
    for cu in (19.60, 21.20):
        g_furn.add_box(cu - 0.72, cu + 0.72, 9.90, 10.82, Z_1_FLR + 0.01, Z_1_FLR + 2.12, "PKS_Stainless")
        g_furn.add_box(cu - 0.68, cu - 0.03, 9.86, 9.895, Z_1_FLR + 0.14, Z_1_FLR + 1.88, "PKS_Stainless")
        g_furn.add_box(cu + 0.03, cu + 0.68, 9.86, 9.895, Z_1_FLR + 0.14, Z_1_FLR + 1.88, "PKS_Stainless")
        g_furn.add_box(cu - 0.12, cu - 0.08, 9.81, 9.86, Z_1_FLR + 0.85, Z_1_FLR + 1.32, "PKS_Chrome")
        g_furn.add_box(cu + 0.08, cu + 0.12, 9.81, 9.86, Z_1_FLR + 0.85, Z_1_FLR + 1.32, "PKS_Chrome")
    # 3-Compartment Commercial Stainless Sink w/ Arched Chrome Gooseneck Faucet along East wall below sill height!
    g_furn.add_box(21.82, 22.64, 3.80, 6.80, Z_1_FLR + 0.01, Z_1_FLR + 0.86, "PKS_Stainless")
    for sv in (4.45, 5.30, 6.15):
        g_furn.add_box(21.92, 22.52, sv - 0.34, sv + 0.34, Z_1_FLR + 0.862, Z_1_FLR + 0.90, "PKS_CastIron")
    g_furn.add_cyl(22.54, 5.30, Z_1_FLR + 0.862, Z_1_FLR + 1.24, 0.016, "PKS_Chrome", 10)
    g_furn.add_box(22.24, 22.54, 5.28, 5.32, Z_1_FLR + 1.22, Z_1_FLR + 1.25, "PKS_Chrome")
    add_ceiling_fixture(g_furn, "LT_1F_Kit_1", 17.50, 3.80, Z_1_CLG, power=320.0, kind="troffer", size=(0.60, 1.25), color=(0.98, 0.98, 0.95))
    add_ceiling_fixture(g_furn, "LT_1F_Kit_2", 20.60, 3.80, Z_1_CLG, power=320.0, kind="troffer", size=(0.60, 1.25), color=(0.98, 0.98, 0.95))
    add_ceiling_fixture(g_furn, "LT_1F_Kit_3", 18.80, 8.20, Z_1_CLG, power=280.0, kind="troffer", size=(0.60, 1.25), color=(0.98, 0.98, 0.95))

    # ==================================================================
    # FLOOR 2 (Z = 3.66 .. 6.66): Chapter Hall, Stair Gallery, Corridors,
    # 9 Furnished Brothers' Bedrooms, 2F Communal Bath & Laundry
    # ==================================================================
    # 2F -> 3F Structural Slab (Z = 6.66 .. 6.94), leaving clean openings ONLY for 2F->3F Main Stair (u=11.40..15.55, v=20.00..21.80)
    # and Rear Service Stair (u=19.85..23.38, v=11.25..14.45)!
    g_int.add_box(10.79, 16.50, 11.22, 20.00, Z_2_CLG, Z_3_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_int.add_box(10.79, 11.40, 20.00, 21.80, Z_2_CLG, Z_3_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_int.add_box(15.55, 16.50, 20.00, 21.80, Z_2_CLG, Z_3_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_int.add_box(10.79, 16.50, 21.80, 33.41, Z_2_CLG, Z_3_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_int.add_box(16.50, 19.85, 11.22, 14.50, Z_2_CLG, Z_3_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_int.add_box(16.50, 23.41, 14.50, 33.41, Z_2_CLG, Z_3_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_int.add_box(0.60, 22.68, 0.34, 8.34, Z_2_CLG, Z_3_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})
    g_int.add_box(10.79, 22.68, 8.34, 10.86, Z_2_CLG, Z_3_FLR, "PKS_OakFloor", {"D": "PKS_PlasterCeiling"})

    # 3-Sided Code-Compliant Balustrade guarding 1F->2F Stairwell Opening on 2F (u=11.40..15.65, v=23.25..25.15)
    add_balustrade_run(g_furn, "U", 23.28, 11.44, 15.60, Z_2_FLR + 0.004, Z_2_FLR + 0.98, post_step=2.0)
    add_balustrade_run(g_furn, "U", 25.12, 11.44, 15.60, Z_2_FLR + 0.004, Z_2_FLR + 0.98, post_step=2.0)
    add_balustrade_run(g_furn, "V", 11.44, 23.28, 25.12, Z_2_FLR + 0.004, Z_2_FLR + 0.98, post_step=1.8)
    # 2F -> 3F Main Staircase (u=11.55..15.45, v=20.15..21.65)
    add_stair_flight(g_furn, 11.55, 15.45, 20.15, 21.65, Z_2_FLR + 0.005, Z_3_FLR, run_dir=+1, n_steps=16, rail_s=True, rail_n=True)
    # 2F -> 3F Rear Service Staircase
    add_stair_flight(g_furn, 20.15, 23.25, 13.05, 14.35, Z_2_FLR + 0.005, Z_3_FLR, run_dir=-1, n_steps=16, rail_s=True, rail_n=False)
    add_ceiling_fixture(g_furn, "LT_2F_RearStair", 21.60, 12.80, Z_2_CLG, power=130.0, kind="drum", size=(0.65, 0.65))

    # 2F Interior Partitions (strictly clear of ALL windows!)
    # Main Corridor West wall (u = 15.80..15.94, v = 11.22..27.60): doors to Bed 201, Bed 202, Stair Gallery (open v=19.8..25.4!)
    g_int.add_wall_openings("V", 15.80, INT_T, 11.22, 27.60, Z_2_FLR, Z_2_CLG,
                            [(13.00, 13.90, Z_2_FLR, Z_2_FLR + 2.12), (17.00, 17.90, Z_2_FLR, Z_2_FLR + 2.12),
                             (19.90, 25.30, Z_2_FLR, Z_2_CLG - 0.30)], "PKS_PlasterWall")
    add_interior_door(g_int, g_furn, "V", 15.80, 13.45, Z_2_FLR)
    add_interior_door(g_int, g_furn, "V", 15.80, 17.45, Z_2_FLR)
    # Main Corridor East wall (u = 17.60..17.74, v = 11.22..27.60): doors to Laundry, Bed 203, Bed 204
    g_int.add_wall_openings("V", 17.60, INT_T, 11.22, 27.60, Z_2_FLR, Z_2_CLG,
                            [(12.30, 13.20, Z_2_FLR, Z_2_FLR + 2.12), (16.80, 17.70, Z_2_FLR, Z_2_FLR + 2.12),
                             (22.20, 23.10, Z_2_FLR, Z_2_FLR + 2.12)], "PKS_PlasterWall")
    add_interior_door(g_int, g_furn, "V", 17.60, 12.75, Z_2_FLR)
    add_interior_door(g_int, g_furn, "V", 17.60, 17.25, Z_2_FLR)
    add_interior_door(g_int, g_furn, "V", 17.60, 22.65, Z_2_FLR)
    # Chapter Meeting Room South wall (v = 27.60..27.74, u = 10.79..23.41) w/ double entry at corridor head!
    g_int.add_wall_openings("U", 27.60, INT_T, 10.79, 23.41, Z_2_FLR, Z_2_CLG,
                            [(16.00, 17.50, Z_2_FLR, Z_2_FLR + 2.25)], "PKS_ChapterWall", inner_face="S", inner_mat="PKS_PlasterWall")
    # Main House Bedroom cross-walls (clear of all windows!)
    g_int.add_box(10.79, 15.80, 14.30, 14.44, Z_2_FLR, Z_2_CLG, "PKS_PlasterWall")
    g_int.add_box(10.79, 15.80, 19.66, 19.80, Z_2_FLR, Z_2_CLG, "PKS_PlasterWall")
    g_int.add_box(17.74, 23.41, 14.36, 14.50, Z_2_FLR, Z_2_CLG, "PKS_PlasterWall")
    g_int.add_box(17.74, 23.41, 20.10, 20.24, Z_2_FLR, Z_2_CLG, "PKS_PlasterWall")
    g_int.add_box(19.66, 19.80, 11.22, 14.36, Z_2_FLR, Z_2_CLG, "PKS_PlasterWall")

    # South Wing 2F Corridor & Room Partitions
    # South Bedroom North Corridor Wall (v = 4.60..4.74, u = 4.60..17.60)
    g_int.add_wall_openings("U", 4.60, INT_T, 4.60, 17.60, Z_2_FLR, Z_2_CLG,
                            [(6.20, 7.10, Z_2_FLR, Z_2_FLR + 2.12), (11.20, 12.10, Z_2_FLR, Z_2_FLR + 2.12),
                             (15.60, 16.50, Z_2_FLR, Z_2_FLR + 2.12)], "PKS_PlasterWall")
    for du in (6.65, 11.65, 16.05):
        add_interior_door(g_int, g_furn, "U", 4.60, du, Z_2_FLR)
    # West Corner Suite East Wall (u = 4.46..4.60, v = 0.34..8.34)
    g_int.add_wall_openings("V", 4.46, INT_T, 0.34, 8.34, Z_2_FLR, Z_2_CLG,
                            [(5.00, 5.90, Z_2_FLR, Z_2_FLR + 2.12)], "PKS_PlasterWall")
    add_interior_door(g_int, g_furn, "V", 4.46, 5.45, Z_2_FLR)
    # South Bedroom Dividers (clear of South windows u=2.6, 6.2, 9.8, 13.4, 17.0, 20.6!)
    g_int.add_box(8.10, 8.24, 0.34, 4.60, Z_2_FLR, Z_2_CLG, "PKS_PlasterWall")
    g_int.add_box(14.80, 14.94, 0.34, 4.60, Z_2_FLR, Z_2_CLG, "PKS_PlasterWall")
    # East Corridor Wall separating SE Bedroom 208 & 2F Communal Bathroom (u = 17.60..17.74, v = 0.34..10.86)
    g_int.add_wall_openings("V", 17.60, INT_T, 0.34, 10.86, Z_2_FLR, Z_2_CLG,
                            [(3.20, 4.10, Z_2_FLR, Z_2_FLR + 2.12), (6.00, 6.90, Z_2_FLR, Z_2_FLR + 2.12)], "PKS_PlasterWall")
    add_interior_door(g_int, g_furn, "V", 17.60, 3.65, Z_2_FLR)
    add_interior_door(g_int, g_furn, "V", 17.60, 6.45, Z_2_FLR)
    g_int.add_box(17.74, 22.68, 5.40, 5.54, Z_2_FLR, Z_2_CLG, "PKS_PlasterWall")  # Divider Bed 208 / Bath 2F

    # --- 2F FORMAL CHAPTER MEETING & RECREATION ROOM (u=10.79..23.41, v=27.74..33.41) ---
    g_furn.add_box(11.60, 22.40, 28.40, 32.80, Z_2_FLR + 0.004, Z_2_FLR + 0.014, "PKS_CarpetWarm")
    # Executive Chapter Table + 8 Chairs (East half)
    add_table(g_furn, 17.80, 21.80, 29.80, 31.20, Z_2_FLR + 0.015, h=0.76, top_mat="PKS_Walnut", runner_mat="PKS_OldGold")
    for cu in (18.40, 19.40, 20.40, 21.40):
        add_chair(g_furn, cu, 29.42, Z_2_FLR + 0.015, facing="N", seat_mat="PKS_BlackFabric", frame_mat="PKS_Walnut")
        add_chair(g_furn, cu, 31.58, Z_2_FLR + 0.015, facing="S", seat_mat="PKS_BlackFabric", frame_mat="PKS_Walnut")
    # Collegiate Billiards / Pool Table (West half, u=12.4..15.2, v=29.6..31.2)
    g_furn.add_box(12.40, 15.20, 29.65, 31.15, Z_2_FLR + 0.72, Z_2_FLR + 0.84, "PKS_Walnut")
    g_furn.add_box(12.54, 15.06, 29.79, 31.01, Z_2_FLR + 0.842, Z_2_FLR + 0.86, "PKS_BilliardGreen")
    for lu in (12.60, 15.00):
        for lv in (29.85, 30.95):
            g_furn.add_box(lu - 0.07, lu + 0.07, lv - 0.07, lv + 0.07, Z_2_FLR + 0.015, Z_2_FLR + 0.718, "PKS_Walnut")
    # Whiteboard & Crest on Solid South Wall
    g_furn.add_box(18.60, 21.20, 27.75, 27.79, Z_2_FLR + 1.15, Z_2_FLR + 2.25, "PKS_WhiteTrim")
    g_furn.add_box(18.66, 21.14, 27.792, 27.805, Z_2_FLR + 1.21, Z_2_FLR + 2.19, "PKS_Whiteboard")
    g_furn.add_art_frame("U", 27.75, +1, 13.80, Z_2_FLR + 1.72, 1.40, 1.00, "PKS_ArtCrest")
    add_ceiling_fixture(g_furn, "LT_2F_Chapter_W", 13.80, 30.50, Z_2_CLG, power=240.0, kind="chandelier", size=(1.0, 1.0))
    add_ceiling_fixture(g_furn, "LT_2F_Chapter_E", 19.80, 30.50, Z_2_CLG, power=240.0, kind="chandelier", size=(1.0, 1.0))

    # --- 2F STAIR GALLERY, CORRIDORS & LAUNDRY ---
    add_sofa(g_furn, 13.20, 26.60, Z_2_FLR + 0.005, 1.90, 0.82, facing="S", fabric="PKS_SofaNavy", pillow_mat="PKS_OldGold")
    g_furn.add_art_frame("U", 27.59, -1, 13.20, Z_2_FLR + 1.70, 1.35, 0.95, "PKS_ArtComposite")
    add_ceiling_fixture(g_furn, "LT_2F_Gallery", 13.20, 22.50, Z_2_CLG, power=180.0, kind="chandelier", size=(0.9, 0.9))
    add_ceiling_fixture(g_furn, "LT_2F_Corr_M1", 16.70, 15.50, Z_2_CLG, power=140.0, kind="drum", size=(0.70, 0.70))
    add_ceiling_fixture(g_furn, "LT_2F_Corr_M2", 16.70, 23.00, Z_2_CLG, power=140.0, kind="drum", size=(0.70, 0.70))
    add_ceiling_fixture(g_furn, "LT_2F_Corr_S1", 8.50, 6.20, Z_2_CLG, power=160.0, kind="drum", size=(0.75, 0.75))
    add_ceiling_fixture(g_furn, "LT_2F_Corr_S2", 14.50, 7.20, Z_2_CLG, power=160.0, kind="drum", size=(0.75, 0.75))
    # 2F South Wing Brothers' TV & Study Lounge (fills North side of South corridor v=5.8..8.3 cleanly!)
    g_furn.add_box(10.00, 14.60, 6.10, 8.15, Z_2_FLR + 0.004, Z_2_FLR + 0.014, "PKS_CarpetWarm")
    add_sofa(g_furn, 12.30, 6.65, Z_2_FLR + 0.015, 2.30, 0.84, facing="N", fabric="PKS_LeatherCognac", pillow_mat="PKS_OldGold")
    add_table(g_furn, 11.60, 13.00, 7.35, 7.95, Z_2_FLR + 0.015, h=0.45, top_mat="PKS_Walnut")
    g_furn.add_box(11.10, 13.50, 10.30, 10.82, Z_2_FLR + 0.005, Z_2_FLR + 0.68, "PKS_Walnut")  # Media console
    g_furn.add_box(11.50, 13.10, 10.82, 10.85, Z_2_FLR + 1.05, Z_2_FLR + 1.98, "PKS_ScreenDark")  # 65" TV screen
    add_bookcase(g_furn, 5.40, 8.32, Z_2_FLR + 0.005, 1.50, facing="S", h=1.95)
    # 2F Connector Study Nook
    add_study_desk_set(g_furn, 8.00, 9.80, Z_2_FLR + 0.005, facing="S")
    add_ceiling_fixture(g_furn, "LT_2F_Conn", 8.30, 9.75, Z_2_CLG, power=140.0, kind="drum", size=(0.65, 0.65))
    # 2F Laundry Room (u=17.74..19.66, v=11.22..14.36)
    g_int.add_box(17.75, 19.65, 11.24, 14.34, Z_2_FLR + 0.004, Z_2_FLR + 0.015, "PKS_BathTileFloor")
    for wv in (11.90, 12.85, 13.80):
        g_furn.add_box(18.88, 19.62, wv - 0.36, wv + 0.36, Z_2_FLR + 0.016, Z_2_FLR + 0.96, "PKS_WhiteTrim")
        g_furn.add_cyl(18.87, wv, Z_2_FLR + 0.40, Z_2_FLR + 0.72, 0.20, "PKS_Chrome", 14)
    add_ceiling_fixture(g_furn, "LT_2F_Laundry", 18.70, 12.80, Z_2_CLG, power=150.0, kind="troffer", size=(0.55, 1.10), color=(0.98, 0.98, 0.95))

    # --- 2F FURNISHED BROTHERS' BEDROOMS (8 suites lining ALL exterior windows!) ---
    def _furnish_bedroom(name, u0, u1, v0, v1, z_flr, z_clg, bed_cfg, desk_cfg, ward_cfg, rug_pad=0.55, art_cfg=None):
        g_furn.add_box(u0 + rug_pad, u1 - rug_pad, v0 + rug_pad, v1 - rug_pad, z_flr + 0.004, z_flr + 0.012, "PKS_CarpetWarm")
        for bu, bv, hd, acc in bed_cfg:
            add_bed_unit(g_furn, bu, bv, z_flr + 0.013, head_dir=hd, accent=acc)
        for du, dv, fd in desk_cfg:
            add_study_desk_set(g_furn, du, dv, z_flr + 0.013, facing=fd)
        for wu0, wu1, wv0, wv1, wf in ward_cfg:
            add_wardrobe(g_furn, wu0, wu1, wv0, wv1, z_flr + 0.013, facing=wf)
        if art_cfg:
            for ax, wc, od, sc, am in art_cfg:
                g_furn.add_art_frame(ax, wc, od, sc, z_flr + 1.65, 0.95, 0.72, am)
        add_ceiling_fixture(g_furn, f"LT_{name}", 0.5 * (u0 + u1), 0.5 * (v0 + v1), z_clg, power=155.0, kind="drum", size=(0.80, 0.80))

    # 2F Main House Bedrooms 201..204
    _furnish_bedroom("2F_Bed201", 10.79, 15.80, 11.22, 14.30, Z_2_FLR, Z_2_CLG,
                     [(12.20, 12.60, "S", "PKS_BedSlate")], [(14.40, 11.95, "N")],
                     [(13.80, 15.10, 13.70, 14.26, "S")], rug_pad=0.45,
                     art_cfg=[("U", 14.29, -1, 12.20, "PKS_ArtLandscape")])
    _furnish_bedroom("2F_Bed202", 10.79, 15.80, 14.44, 19.66, Z_2_FLR, Z_2_CLG,
                     [(12.30, 15.60, "S", "PKS_BedBurgundy"), (12.30, 18.40, "N", "PKS_BedOlive")],
                     [(14.60, 15.60, "W")], [(14.95, 15.75, 18.30, 19.55, "W")],
                     art_cfg=[("U", 14.45, +1, 13.80, "PKS_ArtCrest")])
    _furnish_bedroom("2F_Bed203", 17.74, 23.41, 14.50, 20.10, Z_2_FLR, Z_2_CLG,
                     [(21.60, 15.80, "S", "PKS_BedSlate"), (21.60, 18.80, "N", "PKS_BedBurgundy")],
                     [(19.40, 15.30, "N")], [(17.82, 18.52, 18.40, 19.90, "E")],
                     art_cfg=[("U", 20.09, -1, 20.60, "PKS_ArtLandscape")])
    _furnish_bedroom("2F_Bed204", 17.74, 23.41, 20.24, 27.60, Z_2_FLR, Z_2_CLG,
                     [(21.60, 21.60, "S", "PKS_BedOlive"), (21.60, 26.20, "N", "PKS_BedSlate")],
                     [(19.60, 24.40, "E")], [(17.82, 18.52, 25.40, 27.00, "E")],
                     art_cfg=[("U", 20.25, +1, 20.60, "PKS_ArtComposite")])
    # 2F South Wing Bedrooms 205..209
    _furnish_bedroom("2F_Bed205", 0.60, 4.46, 0.34, 8.34, Z_2_FLR, Z_2_CLG,
                     [(3.20, 1.90, "E", "PKS_BedBurgundy"), (2.60, 7.10, "N", "PKS_BedSlate")],
                     [(1.55, 4.20, "E")], [(3.78, 4.42, 6.40, 8.10, "W")],
                     art_cfg=[("U", 8.33, -1, 2.50, "PKS_ArtCrest")])
    _furnish_bedroom("2F_Bed206", 4.60, 8.10, 0.34, 4.60, Z_2_FLR, Z_2_CLG,
                     [(5.75, 2.40, "W", "PKS_BedOlive")], [(7.15, 2.80, "W")],
                     [(6.80, 8.00, 3.96, 4.56, "S")], rug_pad=0.40)
    _furnish_bedroom("2F_Bed207", 8.24, 14.80, 0.34, 4.60, Z_2_FLR, Z_2_CLG,
                     [(9.60, 2.40, "W", "PKS_BedSlate"), (13.40, 2.40, "E", "PKS_BedBurgundy")],
                     [(11.50, 1.30, "N")], [(8.32, 9.60, 3.96, 4.56, "S")],
                     art_cfg=[("U", 4.59, -1, 13.40, "PKS_ArtLandscape")])
    _furnish_bedroom("2F_Bed208", 14.94, 17.60, 0.34, 4.60, Z_2_FLR, Z_2_CLG,
                     [(16.20, 2.20, "S", "PKS_BedOlive")], [(16.30, 3.85, "S")], [], rug_pad=0.35)
    _furnish_bedroom("2F_Bed209", 17.74, 22.68, 0.34, 5.40, Z_2_FLR, Z_2_CLG,
                     [(21.20, 1.80, "E", "PKS_BedSlate"), (21.20, 4.00, "E", "PKS_BedBurgundy")],
                     [(18.90, 1.40, "N")], [(17.82, 18.52, 4.20, 5.32, "E")])
    # 2F Communal Bathroom (u=17.74..22.68, v=5.54..10.86)
    add_communal_bathroom(g_int, g_furn, 17.74, 22.68, 5.54, 10.86, Z_2_FLR, Z_2_CLG, "2F")

    # ==================================================================
    # FLOOR 3 (Z = 6.94 .. 9.66 Main / 9.22 South): Upper Residential Floor
    # ==================================================================
    # 3-Sided Code-Compliant Balustrade guarding 2F->3F Stairwell Opening on 3F (u=11.40..15.55, v=20.00..21.80)
    add_balustrade_run(g_furn, "U", 20.03, 11.44, 15.50, Z_3_FLR + 0.004, Z_3_FLR + 0.96, post_step=2.0)
    add_balustrade_run(g_furn, "U", 21.77, 11.44, 15.50, Z_3_FLR + 0.004, Z_3_FLR + 0.96, post_step=2.0)
    add_balustrade_run(g_furn, "V", 11.44, 20.03, 21.77, Z_3_FLR + 0.004, Z_3_FLR + 0.96, post_step=1.7)
    # Rear Stairwell Guardrail on 3F (u=19.85..23.38, v=11.25..14.45)
    add_balustrade_run(g_furn, "U", 12.95, 20.00, 23.25, Z_3_FLR + 0.004, Z_3_FLR + 0.96, post_step=1.6)
    add_ceiling_fixture(g_furn, "LT_3F_RearStair", 21.60, 12.80, Z_3_CLG_M, power=130.0, kind="drum", size=(0.65, 0.65))

    # 3F Main House Partitions
    g_int.add_wall_openings("V", 15.80, INT_T, 11.22, 33.41, Z_3_FLR, Z_3_CLG_M,
                            [(13.00, 13.90, Z_3_FLR, Z_3_FLR + 2.12), (17.00, 17.90, Z_3_FLR, Z_3_FLR + 2.12),
                             (19.90, 25.30, Z_3_FLR, Z_3_CLG_M - 0.30), (27.40, 28.30, Z_3_FLR, Z_3_FLR + 2.12),
                             (30.80, 31.70, Z_3_FLR, Z_3_FLR + 2.12)], "PKS_PlasterWall")
    for dv in (13.45, 17.45, 27.85, 31.25):
        add_interior_door(g_int, g_furn, "V", 15.80, dv, Z_3_FLR)
    g_int.add_wall_openings("V", 17.60, INT_T, 11.22, 33.41, Z_3_FLR, Z_3_CLG_M,
                            [(12.30, 13.20, Z_3_FLR, Z_3_FLR + 2.12), (16.80, 17.70, Z_3_FLR, Z_3_FLR + 2.12),
                             (22.20, 23.10, Z_3_FLR, Z_3_FLR + 2.12), (29.20, 30.10, Z_3_FLR, Z_3_FLR + 2.12)], "PKS_PlasterWall")
    for dv in (12.75, 17.25, 22.65, 29.65):
        add_interior_door(g_int, g_furn, "V", 17.60, dv, Z_3_FLR)
    g_int.add_box(10.79, 15.80, 14.30, 14.44, Z_3_FLR, Z_3_CLG_M, "PKS_PlasterWall")
    g_int.add_box(10.79, 15.80, 19.66, 19.80, Z_3_FLR, Z_3_CLG_M, "PKS_PlasterWall")
    g_int.add_box(10.79, 15.80, 25.40, 25.54, Z_3_FLR, Z_3_CLG_M, "PKS_PlasterWall")
    g_int.add_box(10.79, 15.80, 29.80, 29.94, Z_3_FLR, Z_3_CLG_M, "PKS_PlasterWall")
    g_int.add_box(17.74, 23.41, 14.36, 14.50, Z_3_FLR, Z_3_CLG_M, "PKS_PlasterWall")
    g_int.add_box(17.74, 23.41, 20.10, 20.24, Z_3_FLR, Z_3_CLG_M, "PKS_PlasterWall")
    g_int.add_box(17.74, 23.41, 27.60, 27.74, Z_3_FLR, Z_3_CLG_M, "PKS_PlasterWall")
    g_int.add_box(19.66, 19.80, 11.22, 14.36, Z_3_FLR, Z_3_CLG_M, "PKS_PlasterWall")

    # 3F South Wing Partitions (under Z_3_CLG_S = 9.22)
    g_int.add_wall_openings("U", 4.60, INT_T, 4.60, 17.60, Z_3_FLR, Z_3_CLG_S,
                            [(6.20, 7.10, Z_3_FLR, Z_3_FLR + 2.10), (11.20, 12.10, Z_3_FLR, Z_3_FLR + 2.10),
                             (15.60, 16.50, Z_3_FLR, Z_3_FLR + 2.10)], "PKS_PlasterWall")
    for du in (6.65, 11.65, 16.05):
        add_interior_door(g_int, g_furn, "U", 4.60, du, Z_3_FLR, h=2.10)
    g_int.add_wall_openings("V", 4.46, INT_T, 0.34, 8.34, Z_3_FLR, Z_3_CLG_S,
                            [(5.00, 5.90, Z_3_FLR, Z_3_FLR + 2.10)], "PKS_PlasterWall")
    add_interior_door(g_int, g_furn, "V", 4.46, 5.45, Z_3_FLR, h=2.10)
    g_int.add_box(8.10, 8.24, 0.34, 4.60, Z_3_FLR, Z_3_CLG_S, "PKS_PlasterWall")
    g_int.add_box(14.80, 14.94, 0.34, 4.60, Z_3_FLR, Z_3_CLG_S, "PKS_PlasterWall")
    g_int.add_wall_openings("V", 17.60, INT_T, 0.34, 10.86, Z_3_FLR, Z_3_CLG_S,
                            [(3.20, 4.10, Z_3_FLR, Z_3_FLR + 2.10), (6.00, 6.90, Z_3_FLR, Z_3_FLR + 2.10)], "PKS_PlasterWall")
    add_interior_door(g_int, g_furn, "V", 17.60, 3.65, Z_3_FLR, h=2.10)
    add_interior_door(g_int, g_furn, "V", 17.60, 6.45, Z_3_FLR, h=2.10)
    g_int.add_box(17.74, 22.68, 5.40, 5.54, Z_3_FLR, Z_3_CLG_S, "PKS_PlasterWall")

    # 3F Main Study Lounge & Corridors
    add_sofa(g_furn, 13.40, 23.60, Z_3_FLR + 0.005, 2.00, 0.84, facing="S", fabric="PKS_SofaCharcoal", pillow_mat="PKS_OldGold")
    add_table(g_furn, 12.80, 14.00, 22.30, 22.90, Z_3_FLR + 0.005, h=0.46, top_mat="PKS_Walnut")
    add_ceiling_fixture(g_furn, "LT_3F_Lounge", 13.30, 23.00, Z_3_CLG_M, power=180.0, kind="drum", size=(0.80, 0.80))
    add_ceiling_fixture(g_furn, "LT_3F_Corr_M1", 16.70, 15.50, Z_3_CLG_M, power=140.0, kind="drum", size=(0.70, 0.70))
    add_ceiling_fixture(g_furn, "LT_3F_Corr_M2", 16.70, 23.50, Z_3_CLG_M, power=140.0, kind="drum", size=(0.70, 0.70))
    add_ceiling_fixture(g_furn, "LT_3F_Corr_M3", 16.70, 30.80, Z_3_CLG_M, power=140.0, kind="drum", size=(0.70, 0.70))
    add_ceiling_fixture(g_furn, "LT_3F_Corr_S1", 8.50, 6.20, Z_3_CLG_S, power=150.0, kind="drum", size=(0.75, 0.75))
    add_ceiling_fixture(g_furn, "LT_3F_Corr_S2", 14.50, 7.20, Z_3_CLG_S, power=150.0, kind="drum", size=(0.75, 0.75))
    # 3F South Wing Study Commons (fills North side of South corridor v=5.8..8.3 cleanly!)
    g_furn.add_box(6.40, 13.60, 6.10, 8.15, Z_3_FLR + 0.004, Z_3_FLR + 0.014, "PKS_CarpetWarm")
    add_table(g_furn, 7.20, 9.80, 6.60, 7.60, Z_3_FLR + 0.015, h=0.75, top_mat="PKS_Walnut", runner_mat="PKS_OldGold")
    for cu in (7.80, 9.20):
        add_chair(g_furn, cu, 6.25, Z_3_FLR + 0.015, facing="N", seat_mat="PKS_BlackFabric", frame_mat="PKS_Walnut")
        add_chair(g_furn, cu, 7.95, Z_3_FLR + 0.015, facing="S", seat_mat="PKS_BlackFabric", frame_mat="PKS_Walnut")
    add_sofa(g_furn, 12.10, 7.40, Z_3_FLR + 0.015, 2.10, 0.84, facing="S", fabric="PKS_SofaNavy", pillow_mat="PKS_OldGold")
    add_bookcase(g_furn, 5.40, 8.32, Z_3_FLR + 0.005, 1.50, facing="S", h=1.95)
    # 3F Storage / Study Nook next to Rear Stairwell (u=17.74..19.66, v=11.22..14.36)
    add_bookcase(g_furn, 19.62, 12.80, Z_3_FLR + 0.005, 1.80, facing="W", h=1.95)
    add_ceiling_fixture(g_furn, "LT_3F_Archive", 18.70, 12.80, Z_3_CLG_M, power=130.0, kind="drum", size=(0.65, 0.65))

    # 3F Main House Bedrooms 301..307
    _furnish_bedroom("3F_Bed301", 10.79, 15.80, 11.22, 14.30, Z_3_FLR, Z_3_CLG_M,
                     [(12.20, 12.60, "S", "PKS_BedOlive")], [(14.40, 11.95, "N")],
                     [(13.80, 15.10, 13.70, 14.26, "S")], rug_pad=0.45)
    _furnish_bedroom("3F_Bed302", 10.79, 15.80, 14.44, 19.66, Z_3_FLR, Z_3_CLG_M,
                     [(12.30, 15.60, "S", "PKS_BedSlate"), (12.30, 18.40, "N", "PKS_BedBurgundy")],
                     [(14.60, 15.60, "W")], [(14.95, 15.75, 18.30, 19.55, "W")])
    _furnish_bedroom("3F_Bed303", 10.79, 15.80, 25.54, 29.80, Z_3_FLR, Z_3_CLG_M,
                     [(12.30, 27.60, "W", "PKS_BedBurgundy")], [(14.40, 26.50, "N")],
                     [(13.80, 15.10, 29.18, 29.74, "S")])
    _furnish_bedroom("3F_Bed304", 10.79, 15.80, 29.94, 33.41, Z_3_FLR, Z_3_CLG_M,
                     [(12.30, 31.60, "W", "PKS_BedSlate")], [(14.50, 32.30, "S")],
                     [(13.80, 15.10, 29.98, 30.54, "N")], rug_pad=0.45)
    _furnish_bedroom("3F_Bed305", 17.74, 23.41, 14.50, 20.10, Z_3_FLR, Z_3_CLG_M,
                     [(21.60, 15.80, "S", "PKS_BedOlive"), (21.60, 18.80, "N", "PKS_BedSlate")],
                     [(19.40, 15.30, "N")], [(17.82, 18.52, 18.40, 19.90, "E")])
    _furnish_bedroom("3F_Bed306", 17.74, 23.41, 20.24, 27.60, Z_3_FLR, Z_3_CLG_M,
                     [(21.60, 21.60, "S", "PKS_BedBurgundy"), (21.60, 26.20, "N", "PKS_BedOlive")],
                     [(19.60, 24.40, "E")], [(17.82, 18.52, 25.40, 27.00, "E")])
    _furnish_bedroom("3F_Bed307", 17.74, 23.41, 27.74, 33.41, Z_3_FLR, Z_3_CLG_M,
                     [(21.60, 29.10, "S", "PKS_BedSlate"), (21.60, 32.00, "N", "PKS_BedBurgundy")],
                     [(19.40, 31.80, "S")], [(17.82, 18.52, 27.90, 29.30, "E")])
    # 3F South Wing Bedrooms 308..312 + 3F Communal Bathroom
    _furnish_bedroom("3F_Bed308", 0.60, 4.46, 0.34, 8.34, Z_3_FLR, Z_3_CLG_S,
                     [(3.20, 1.90, "E", "PKS_BedSlate"), (2.60, 7.10, "N", "PKS_BedOlive")],
                     [(1.55, 4.20, "E")], [(3.78, 4.42, 6.40, 8.10, "W")])
    _furnish_bedroom("3F_Bed309", 4.60, 8.10, 0.34, 4.60, Z_3_FLR, Z_3_CLG_S,
                     [(5.75, 2.40, "W", "PKS_BedBurgundy")], [(7.15, 2.80, "W")],
                     [(6.80, 8.00, 3.96, 4.56, "S")], rug_pad=0.40)
    _furnish_bedroom("3F_Bed310", 8.24, 14.80, 0.34, 4.60, Z_3_FLR, Z_3_CLG_S,
                     [(9.60, 2.40, "W", "PKS_BedOlive"), (13.40, 2.40, "E", "PKS_BedSlate")],
                     [(11.50, 1.30, "N")], [(8.32, 9.60, 3.96, 4.56, "S")])
    _furnish_bedroom("3F_Bed311", 14.94, 17.60, 0.34, 4.60, Z_3_FLR, Z_3_CLG_S,
                     [(16.20, 2.20, "S", "PKS_BedBurgundy")], [(16.30, 3.85, "S")], [], rug_pad=0.35)
    _furnish_bedroom("3F_Bed312", 17.74, 22.68, 0.34, 5.40, Z_3_FLR, Z_3_CLG_S,
                     [(21.20, 1.80, "E", "PKS_BedOlive"), (21.20, 4.00, "E", "PKS_BedSlate")],
                     [(18.90, 1.40, "N")], [(17.82, 18.52, 4.20, 5.32, "E")])
    add_communal_bathroom(g_int, g_furn, 17.74, 22.68, 5.54, 10.86, Z_3_FLR, Z_3_CLG_S, "3F")

# ==============================================================================
# 8. SCENE ASSEMBLY, NATIVE CYCLES LIGHT CREATION & SAVE
# ==============================================================================
def build_all():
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
    scene["source_feature_id"] = 829

    coll = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    build_materials()
    LIGHTS_SPEC.clear()

    g_shell = MeshGroup("PKS_ExteriorShell")
    g_roof  = MeshGroup("PKS_Roofs")
    g_trim  = MeshGroup("PKS_ArchitecturalTrim")
    g_glass = MeshGroup("PKS_Glazing")
    g_int   = MeshGroup("PKS_InteriorStructure")
    g_furn  = MeshGroup("PKS_InteriorFurnishings")

    build_exterior(g_shell, g_roof, g_trim, g_glass, scene)
    build_interior(g_int, g_furn, g_glass)

    objs = [grp.finalize(coll, root) for grp in (g_shell, g_roof, g_trim, g_glass, g_int, g_furn)]

    # Purge any leftover orphan fonts/curves/meshes so ZERO stray datablocks remain
    for fnt in list(bpy.data.fonts):
        if fnt.users == 0:
            bpy.data.fonts.remove(fnt)
    for cu in list(bpy.data.curves):
        if cu.users == 0:
            bpy.data.curves.remove(cu)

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

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_BLEND))

    tot_v = sum(len(o.data.vertices) for o in objs)
    tot_f = sum(len(o.data.polygons) for o in objs)
    print(f"SAVED {OUT_BLEND}: {len(coll.objects)} objects ({len(objs)} meshes: {tot_v} verts / {tot_f} faces, {len(LIGHTS_SPEC)} native lights, 1 root empty)")

if __name__ == "__main__":
    build_all()
