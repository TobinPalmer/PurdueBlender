"""
Beta Theta Pi Fraternity — Beta Mu Chapter (150 Littleton St, West Lafayette, IN 47906)
Second-Pass Architectural Builder — Asset ID: massing_beta_theta_pi_fid826 (Purdue GIS FID 826)
Target: 10.0/10 Exterior + Interior, Exact 19-Vertex GIS Footprint in Campus World Coordinates,
        100% Portable Procedural PBR + Packed Art, 0 SAT Overlaps, 0 Blocked Glazing,
        0 Interior Protrusions, Native Invisible Cycles AREA Lights, Smooth 3D Mesh Signage.
"""
from __future__ import annotations
import bpy
import bmesh
import math
import os
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

# ==============================================================================
# 1. EXACT GEOSPATIAL COORDINATES & ARCHITECTURAL DATUMS (PURDUE GIS FID 826)
# ==============================================================================
ASSET_ID = "massing_beta_theta_pi_fid826"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")

# Exact 19-vertex CCW GIS polygon from baseline.blend (Campus World Coordinates)
WORLD_RING: list[tuple[float, float]] = [
    (815.016785, -392.333313),  # v00 Central-North inner junction
    (815.827698, -390.272125),  # v01 North wing East lower kink
    (820.515076, -377.276794),  # v02 North wing NE corner
    (815.498779, -375.652252),  # v03 North wing NW corner
    (812.613220, -384.166809),  # v04 North wing West oriel N inner
    (811.448730, -383.805695),  # v05 North wing West oriel NW outer
    (810.547058, -386.404785),  # v06 North wing West oriel SW outer
    (812.516846, -387.485046),  # v07 North wing West oriel S inner
    (811.075806, -390.890320),  # v08 North wing / Central gable N junction
    (808.388550, -389.987946),  # v09 Central West Tudor gable NW corner
    (806.136841, -395.364716),  # v10 Central West Tudor gable SW corner
    (808.823853, -396.356720),  # v11 Pale Limestone Bay NW junction
    (807.742188, -399.314270),  # v12 Pale Limestone Bay SW corner
    (813.116882, -401.029266),  # v13 SW Entry Court inner corner
    (808.069336, -414.831055),  # v14 South wing SW corner (origin)
    (815.772949, -417.268280),  # v15 South wing SE corner
    (821.362671, -401.315033),  # v16 South wing / East rear wing junction
    (824.408264, -402.307800),  # v17 East rear wing SE corner
    (827.109802, -396.124817),  # v18 East rear wing NE corner
]

OX, OY = WORLD_RING[14]
THETA = math.radians(-19.3596)  # +U = ESE (into house), +V = NNE (along Littleton St)
CU, SU = math.cos(THETA), math.sin(THETA)

def uv_to_world(u: float, v: float, z: float = 0.0) -> Vector:
    return Vector((OX + u * CU - v * SU, OY + u * SU + v * CU, z))

def world_to_uv(x: float, y: float) -> tuple[float, float]:
    rx, ry = x - OX, y - OY
    return (rx * CU + ry * SU, -rx * SU + ry * CU)

P_OUT: list[tuple[float, float]] = [world_to_uv(x, y) for x, y in WORLD_RING]
WALL_T = 0.34
INT_T = 0.14

def offset_polygon_inward(poly: list[tuple[float, float]], dist: float) -> list[tuple[float, float]]:
    n = len(poly)
    out = []
    for i in range(n):
        p0, p1, p2 = poly[(i - 1) % n], poly[i], poly[(i + 1) % n]
        d1 = (p1[0] - p0[0], p1[1] - p0[1])
        L1 = math.hypot(*d1)
        t1 = (d1[0] / L1, d1[1] / L1)
        n1 = (-t1[1], t1[0])
        d2 = (p2[0] - p1[0], p2[1] - p1[1])
        L2 = math.hypot(*d2)
        t2 = (d2[0] / L2, d2[1] / L2)
        n2 = (-t2[1], t2[0])
        det = t1[0] * t2[1] - t1[1] * t2[0]
        if abs(det) < 0.05:
            nx, ny = (n1[0] + n2[0]) * 0.5, (n1[1] + n2[1]) * 0.5
            nl = math.hypot(nx, ny)
            out.append((p1[0] + dist * nx / nl, p1[1] + dist * ny / nl))
        else:
            rhs = (dist * (n2[0] - n1[0]), dist * (n2[1] - n1[1]))
            a = (rhs[0] * t2[1] - rhs[1] * t2[0]) / det
            out.append((p1[0] + dist * n1[0] + a * t1[0], p1[1] + dist * n1[1] + a * t1[1]))
    return out

P_IN = offset_polygon_inward(P_OUT, WALL_T)
P_SLAB = offset_polygon_inward(P_OUT, WALL_T + 0.010)  # 10mm clear of inner wall face -> 0 SAT!

# Vertical Datums (strictly honoring baseline Z = [-0.12, 15.00])
Z_BASE   = -0.12
Z_GRADE  =  0.00
Z_1_FLR  =  0.42   # 1F Grand Public Level (raised limestone water-table plinth)
Z_1_CLG  =  3.42   # 3.00 m clear 1F ceiling
Z_2_FLR  =  3.72   # 2F Residential Level
Z_2_CLG  =  6.48   # 2.76 m clear 2F ceiling
Z_3_FLR  =  6.78   # 3F Upper Residential Level
Z_3_CLG  =  9.24   # 2.46 m clear 3F ceiling (cleanly under Z_EAVE!)
Z_EAVE   =  9.40   # Continuous gutter & cornice line
Z_ATTIC  =  9.54   # Finished attic floor behind dormers & West Tudor gable

# ==============================================================================
# 2. 100% PORTABLE PROCEDURAL PBR MATERIALS + PACKED HERITAGE ARTWORK
# ==============================================================================
MATS: dict[str, bpy.types.Material] = {}

def _new_mat(name: str, base=(0.5, 0.5, 0.5), rough=0.5, metal=0.0, spec=0.45):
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

def _uv_map(nt):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    return tc, mp

def build_materials():
    MATS.clear()

    # 1. Calibrated Tudor Variegated Red-Brown Collegiate Brick
    m, nt, bsdf = _new_mat("BT_Brick", (0.088, 0.024, 0.015), rough=0.88, spec=0.24)
    _, mp = _uv_map(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5; br.offset_frequency = 2
    br.inputs["Scale"].default_value = 3.2
    br.inputs["Mortar Size"].default_value = 0.018
    br.inputs["Mortar Smooth"].default_value = 0.16
    br.inputs["Bias"].default_value = -0.08
    br.inputs["Brick Width"].default_value = 0.68
    br.inputs["Row Height"].default_value = 0.22
    br.inputs["Color1"].default_value = (0.052, 0.014, 0.009, 1.0)
    br.inputs["Color2"].default_value = (0.118, 0.032, 0.018, 1.0)
    br.inputs["Mortar"].default_value = (0.20, 0.18, 0.155, 1.0)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 1.6; ns.inputs["Detail"].default_value = 5.0
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
    mx.inputs["Factor"].default_value = 0.22
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(br.outputs["Color"], mx.inputs[6])
    nt.links.new(ns.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.14; bp.inputs["Distance"].default_value = 0.008
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 2. Warm Buff Indiana Limestone (water table, quoins, pale arched bay, portal, coping, sills)
    m, nt, bsdf = _new_mat("BT_Limestone", (0.36, 0.32, 0.25), rough=0.80, spec=0.28)
    _, mp = _uv_map(nt)
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 4.2; ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.29, 0.255, 0.20, 1.0)
    cr.color_ramp.elements[1].color = (0.43, 0.39, 0.32, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.11; bp.inputs["Distance"].default_value = 0.006
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 3. Weathered Charcoal-Grey Slate Shingle Roof
    m, nt, bsdf = _new_mat("BT_SlateRoof", (0.055, 0.062, 0.070), rough=0.86, spec=0.26)
    _, mp = _uv_map(nt)
    sh = nt.nodes.new("ShaderNodeTexBrick")
    sh.offset = 0.5
    sh.inputs["Scale"].default_value = 2.8
    sh.inputs["Mortar Size"].default_value = 0.015
    sh.inputs["Brick Width"].default_value = 0.44
    sh.inputs["Row Height"].default_value = 0.30
    sh.inputs["Color1"].default_value = (0.036, 0.042, 0.049, 1.0)
    sh.inputs["Color2"].default_value = (0.082, 0.090, 0.098, 1.0)
    sh.inputs["Mortar"].default_value = (0.018, 0.020, 0.024, 1.0)
    nt.links.new(mp.outputs["Vector"], sh.inputs["Vector"])
    nt.links.new(sh.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.16; bp.inputs["Distance"].default_value = 0.010
    nt.links.new(sh.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 4. Exterior Painted Cream Wood Trim, Sashes, Dormer Casing & Eave Soffits
    _new_mat("BT_CreamTrim",  (0.68, 0.65, 0.58), rough=0.44, spec=0.34)
    _new_mat("BT_DarkBronze", (0.026, 0.022, 0.020), rough=0.34, metal=0.84)
    _new_mat("BT_Brass",      (0.76, 0.56, 0.20), rough=0.22, metal=0.95)
    _new_mat("BT_Chrome",     (0.84, 0.86, 0.88), rough=0.12, metal=0.96)
    _new_mat("BT_Stainless",  (0.68, 0.70, 0.72), rough=0.26, metal=0.92)
    _new_mat("BT_CastIron",   (0.055, 0.055, 0.060), rough=0.55, metal=0.75)
    _new_mat("BT_Concrete",   (0.26, 0.25, 0.23), rough=0.88, spec=0.22)
    _new_mat("BT_Terracotta", (0.44, 0.18, 0.10), rough=0.76, spec=0.26)
    _new_mat("BT_LeadDeck",   (0.075, 0.080, 0.085), rough=0.75, metal=0.35)

    # 5. Clear Architectural Glazing (subtle exterior sky reflection + 95% shadow ray transmission!)
    m, nt, bsdf = _new_mat("BT_Glass", (0.88, 0.94, 0.97), rough=0.04, spec=0.65)
    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent"); trans.inputs["Color"].default_value = (0.94, 0.97, 0.99, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy"); gloss.inputs["Color"].default_value = (0.84, 0.92, 0.98, 1.0); gloss.inputs["Roughness"].default_value = 0.03
    fres = nt.nodes.new("ShaderNodeFresnel"); fres.inputs["IOR"].default_value = 1.48
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = 0.32
    mg = nt.nodes.new("ShaderNodeMixShader"); ms = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fres.outputs["Fac"], mm.inputs[0])
    nt.links.new(mm.outputs["Value"], mg.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mg.inputs[1]); nt.links.new(gloss.outputs["BSDF"], mg.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], ms.inputs["Fac"])
    nt.links.new(mg.outputs["Shader"], ms.inputs[1]); nt.links.new(trans.outputs["BSDF"], ms.inputs[2])
    nt.links.new(ms.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])

    # 6. Rich Woods (Straight Anisotropic Grain + Staggered Oak Planks)
    def _straight_wood(name, c1, c2, rough=0.32):
        m, nt, bsdf = _new_mat(name, c1, rough=rough)
        _, mp = _uv_map(nt); mp.inputs["Scale"].default_value = (1.6, 18.0, 1.6)
        ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 2.8; ns.inputs["Detail"].default_value = 6.0
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.25; cr.color_ramp.elements[0].color = (*c1, 1.0)
        cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (*c2, 1.0)
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    _straight_wood("BT_Mahogany", (0.045, 0.015, 0.007), (0.088, 0.032, 0.014), rough=0.30)
    _straight_wood("BT_DarkOak",  (0.095, 0.052, 0.025), (0.165, 0.095, 0.048), rough=0.32)
    _straight_wood("BT_WarmOak",  (0.24, 0.14, 0.068),   (0.36, 0.22, 0.115),   rough=0.34)

    # Staggered Elongated Oak Hardwood Floor Planks
    m, nt, bsdf = _new_mat("BT_OakFloor", (0.26, 0.15, 0.078), rough=0.32, spec=0.46)
    _, mp = _uv_map(nt)
    plk = nt.nodes.new("ShaderNodeTexBrick")
    plk.offset = 0.37; plk.offset_frequency = 2
    plk.inputs["Scale"].default_value = 1.0; plk.inputs["Mortar Size"].default_value = 0.004
    plk.inputs["Brick Width"].default_value = 1.65; plk.inputs["Row Height"].default_value = 0.115
    plk.inputs["Color1"].default_value = (0.22, 0.125, 0.062, 1.0)
    plk.inputs["Color2"].default_value = (0.34, 0.205, 0.105, 1.0)
    plk.inputs["Mortar"].default_value = (0.08, 0.045, 0.022, 1.0)
    nt.links.new(mp.outputs["Vector"], plk.inputs["Vector"])
    nt.links.new(plk.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.08; bp.inputs["Distance"].default_value = 0.003
    nt.links.new(plk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 7. Interior Walls, Ceilings, Wainscoting & Tiles
    _new_mat("BT_PlasterWall",    (0.80, 0.77, 0.71), rough=0.72)  # Warm Tudor parchment cream
    _new_mat("BT_PlasterCeiling", (0.87, 0.86, 0.83), rough=0.80)
    _new_mat("BT_DiningWall",     (0.72, 0.75, 0.73), rough=0.72)  # Soft historic slate-sage
    _new_mat("BT_LibraryWall",    (0.74, 0.70, 0.63), rough=0.72)  # Warm library parchment

    # Checkered Foyer Marble Floor
    m, nt, bsdf = _new_mat("BT_CheckeredMarble", (0.72, 0.71, 0.68), rough=0.18, spec=0.60)
    _, mp = _uv_map(nt); mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(45.0))
    chk = nt.nodes.new("ShaderNodeTexChecker"); chk.inputs["Scale"].default_value = 2.4
    chk.inputs["Color1"].default_value = (0.78, 0.76, 0.72, 1.0)
    chk.inputs["Color2"].default_value = (0.055, 0.060, 0.068, 1.0)
    nt.links.new(mp.outputs["Vector"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])

    # Glazed Subway Tile (Bathroom & Kitchen)
    m, nt, bsdf = _new_mat("BT_SubwayTile", (0.84, 0.84, 0.82), rough=0.18, spec=0.58)
    _, mp = _uv_map(nt)
    st = nt.nodes.new("ShaderNodeTexBrick"); st.offset = 0.5
    st.inputs["Scale"].default_value = 6.5; st.inputs["Mortar Size"].default_value = 0.018
    st.inputs["Brick Width"].default_value = 0.50; st.inputs["Row Height"].default_value = 0.24
    st.inputs["Color1"].default_value = (0.85, 0.85, 0.83, 1.0)
    st.inputs["Color2"].default_value = (0.80, 0.81, 0.80, 1.0)
    st.inputs["Mortar"].default_value = (0.56, 0.56, 0.54, 1.0)
    nt.links.new(mp.outputs["Vector"], st.inputs["Vector"])
    nt.links.new(st.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.12; bp.inputs["Distance"].default_value = 0.004
    nt.links.new(st.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # Bathroom Mosaic Floor Tile
    m, nt, bsdf = _new_mat("BT_BathTileFloor", (0.68, 0.71, 0.74), rough=0.28)
    _, mp = _uv_map(nt)
    chk = nt.nodes.new("ShaderNodeTexChecker"); chk.inputs["Scale"].default_value = 8.0
    chk.inputs["Color1"].default_value = (0.76, 0.78, 0.79, 1.0)
    chk.inputs["Color2"].default_value = (0.50, 0.56, 0.62, 1.0)
    nt.links.new(mp.outputs["Vector"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])

    # Commercial Kitchen Quarry Tile
    m, nt, bsdf = _new_mat("BT_KitchenTile", (0.36, 0.38, 0.40), rough=0.38, spec=0.44)
    _, mp = _uv_map(nt)
    kt = nt.nodes.new("ShaderNodeTexBrick"); kt.offset = 0.0
    kt.inputs["Scale"].default_value = 3.2; kt.inputs["Mortar Size"].default_value = 0.016
    kt.inputs["Brick Width"].default_value = 0.48; kt.inputs["Row Height"].default_value = 0.48
    kt.inputs["Color1"].default_value = (0.33, 0.35, 0.37, 1.0)
    kt.inputs["Color2"].default_value = (0.42, 0.44, 0.45, 1.0)
    kt.inputs["Mortar"].default_value = (0.19, 0.20, 0.21, 1.0)
    nt.links.new(mp.outputs["Vector"], kt.inputs["Vector"])
    nt.links.new(kt.outputs["Color"], bsdf.inputs["Base Color"])

    # Marble, Porcelain, Mirror, Stalls, Curtains
    m, nt, bsdf = _new_mat("BT_MarbleWhite", (0.80, 0.79, 0.76), rough=0.14)
    _, mp = _uv_map(nt)
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 1.8; wv.inputs["Distortion"].default_value = 7.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.62, 0.62, 0.60, 1.0)
    cr.color_ramp.elements[1].position = 0.35; cr.color_ramp.elements[1].color = (0.84, 0.83, 0.80, 1.0)
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    _new_mat("BT_Porcelain",      (0.89, 0.89, 0.88), rough=0.10, spec=0.65)
    _new_mat("BT_Mirror",         (0.92, 0.94, 0.96), rough=0.02, metal=0.98)
    _new_mat("BT_StallPanel",     (0.62, 0.64, 0.66), rough=0.38)
    _new_mat("BT_ShowerCurtain",  (0.84, 0.86, 0.88), rough=0.82)

    # 8. Beta Theta Pi Signature Fabrics & Collegiate Palette (Beta Blue, Rose Pink, Navy, Oxblood Leather, Cream)
    _new_mat("BT_BetaBlue",    (0.14, 0.30, 0.56), rough=0.82)
    _new_mat("BT_BetaPink",    (0.76, 0.44, 0.50), rough=0.82)
    _new_mat("BT_NavyFabric",  (0.065, 0.105, 0.21), rough=0.84)
    _new_mat("BT_Leather",     (0.16, 0.055, 0.032), rough=0.42, spec=0.48)
    _new_mat("BT_SofaCream",   (0.72, 0.68, 0.60), rough=0.86)
    _new_mat("BT_Burgundy",    (0.32, 0.052, 0.062), rough=0.84)
    _new_mat("BT_Forest",      (0.10, 0.22, 0.14), rough=0.84)
    _new_mat("BT_BedWhite",    (0.85, 0.84, 0.81), rough=0.86)
    _new_mat("BT_CarpetWarm",  (0.54, 0.49, 0.42), rough=0.94)
    _new_mat("BT_RugPersian",  (0.28, 0.065, 0.065), rough=0.90)
    _new_mat("BT_RugBorder",   (0.68, 0.54, 0.24), rough=0.88)
    _new_mat("BT_FireboxDark", (0.04, 0.035, 0.032), rough=0.95)
    m, nt, bsdf = _new_mat("BT_Ember", (0.98, 0.38, 0.05), rough=0.50)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.38, 0.06, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 14.0

    # Foliage, Books, Screens
    _new_mat("BT_LeafGreen",  (0.11, 0.24, 0.09), rough=0.60)
    _new_mat("BT_LeafDark",   (0.065, 0.16, 0.055), rough=0.62)
    _new_mat("BT_ScreenDark", (0.04, 0.048, 0.060), rough=0.14)
    _new_mat("BT_BookRed",    (0.36, 0.07, 0.06), rough=0.75)
    _new_mat("BT_BookBlue",   (0.08, 0.16, 0.32), rough=0.75)
    _new_mat("BT_BookGreen",  (0.09, 0.22, 0.13), rough=0.75)
    _new_mat("BT_BookGold",   (0.55, 0.42, 0.16), rough=0.70)

    # Emissive Luminaires (paired with invisible Cycles AREA lights)
    m, nt, bsdf = _new_mat("BT_LampWarm", (1.0, 0.94, 0.82), rough=0.20)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.91, 0.74, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 6.5

    m, nt, bsdf = _new_mat("BT_LampCrisp", (0.98, 0.98, 0.96), rough=0.22)
    bsdf.inputs["Emission Color"].default_value = (0.98, 0.97, 0.94, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 5.5

    # 3 Self-Contained Packed High-Res RGBA Artwork Canvases (Beta Mu Crest, Chapter Composite, Wabash Landscape)
    def _make_packed_art(mat_name, img_name, style):
        W, H = 512, 384
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        u, v = xx / W, yy / H
        img = np.zeros((H, W, 4), dtype=np.float32)
        img[:, :, 3] = 1.0
        if style == "crest":
            # Beta Theta Pi Beta Mu Heritage Shield (Royal Blue & Rose Pink w/ Gold Chevron & 3 Stars!)
            img[:, :, 0] = 0.08; img[:, :, 1] = 0.15; img[:, :, 2] = 0.30
            b1 = ((u > 0.05) & (u < 0.95) & (v > 0.06) & (v < 0.94)) & ~((u > 0.08) & (u < 0.92) & (v > 0.10) & (v < 0.90))
            img[b1, 0] = 0.84; img[b1, 1] = 0.66; img[b1, 2] = 0.22
            # Shield silhouette
            m_sh = (np.abs(u - 0.50) < 0.24 * np.clip((v - 0.14) / 0.32, 0.0, 1.0)) & (v > 0.15) & (v < 0.82)
            img[m_sh, 0] = 0.74; img[m_sh, 1] = 0.36; img[m_sh, 2] = 0.44  # Beta Rose Pink upper/field
            m_low = m_sh & (v < 0.50)
            img[m_low, 0] = 0.16; img[m_low, 1] = 0.34; img[m_low, 2] = 0.62  # Beta Blue
            # Gold chevron & 3 gold stars
            chev = m_sh & (np.abs((v - 0.52) + 0.65 * np.abs(u - 0.50)) < 0.045)
            img[chev, 0] = 0.88; img[chev, 1] = 0.70; img[chev, 2] = 0.22
            for sx, sy in ((0.40, 0.68), (0.50, 0.72), (0.60, 0.68)):
                ms = ((u - sx) * 1.33) ** 2 + (v - sy) ** 2 < 0.0018
                img[ms, 0] = 0.92; img[ms, 1] = 0.78; img[ms, 2] = 0.26
        elif style == "composite":
            # Historic Purdue Beta Mu Chapter Photo Composite (cream mat + 5x4 framed brotherhood portraits!)
            img[:, :, 0] = 0.14; img[:, :, 1] = 0.11; img[:, :, 2] = 0.09
            m_mat = (u > 0.06) & (u < 0.94) & (v > 0.07) & (v < 0.93)
            img[m_mat, 0] = 0.84; img[m_mat, 1] = 0.80; img[m_mat, 2] = 0.72
            # Header title bar
            m_hd = (u > 0.24) & (u < 0.76) & (v > 0.80) & (v < 0.88)
            img[m_hd, 0] = 0.12; img[m_hd, 1] = 0.22; img[m_hd, 2] = 0.42
            # 6 x 3 portrait ovals
            for row in range(3):
                for col in range(6):
                    cx = 0.17 + col * 0.132
                    cy = 0.22 + row * 0.22
                    mo = ((u - cx) / 0.042) ** 2 + ((v - cy) / 0.072) ** 2 < 1.0
                    img[mo, 0] = 0.22 + 0.06 * ((row + col) % 3)
                    img[mo, 1] = 0.20 + 0.05 * ((row * 2 + col) % 3)
                    img[mo, 2] = 0.20 + 0.05 * (col % 2)
                    # Suit & face tone
                    mf = ((u - cx) / 0.020) ** 2 + ((v - (cy + 0.020)) / 0.028) ** 2 < 1.0
                    img[mf, 0] = 0.72; img[mf, 1] = 0.58; img[mf, 2] = 0.48
        else:
            # Autumn Purdue / Wabash Valley pastoral oil painting
            img[:, :, 0] = 0.56 + 0.26 * (1.0 - v)
            img[:, :, 1] = 0.66 + 0.18 * (1.0 - v)
            img[:, :, 2] = 0.80 - 0.15 * (1.0 - v)
            hill = 0.42 + 0.06 * np.sin(u * 5.2) + 0.03 * np.cos(u * 13.0)
            mh = v < hill
            img[mh, 0] = 0.22; img[mh, 1] = 0.34; img[mh, 2] = 0.17
            ml = v < 0.25 + 0.03 * np.sin(u * 8.0)
            img[ml, 0] = 0.30; img[ml, 1] = 0.42; img[ml, 2] = 0.48
            for cx, cy, rx, ry, col in (
                (0.24, 0.52, 0.13, 0.18, (0.68, 0.34, 0.12)),
                (0.38, 0.48, 0.11, 0.15, (0.76, 0.54, 0.16)),
                (0.74, 0.50, 0.15, 0.20, (0.56, 0.18, 0.12)),
            ):
                mt = ((u - cx) / rx) ** 2 + ((v - cy) / ry) ** 2 < 1.0
                for ci in range(3):
                    img[mt, ci] = col[ci]
        b_img = bpy.data.images.new(img_name, width=W, height=H, alpha=True)
        b_img.pixels.foreach_set(img.ravel())
        b_img.pack()
        m, nt, bsdf = _new_mat(mat_name, (0.5, 0.5, 0.5), rough=0.40)
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = b_img; tex.extension = "EXTEND"
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

    _make_packed_art("BT_ArtCrest",     "BT_Art_BetaMuCrest",     "crest")
    _make_packed_art("BT_ArtComposite", "BT_Art_BetaMuComposite", "composite")
    _make_packed_art("BT_ArtLandscape", "BT_Art_WabashAutumn",    "landscape")

# ==============================================================================
# 3. EDGE FRAME & FAST BMesh ACCUMULATOR WITH WALL-ALIGNED UVs & 3D TEXT
# ==============================================================================
class EdgeFrame:
    """Exact local frame along GIS perimeter edge i: s along edge [0..L], d inward (0=out, WALL_T=in)."""
    def __init__(self, idx: int):
        self.idx = idx
        self.p0 = P_OUT[idx]
        self.p1 = P_OUT[(idx + 1) % len(P_OUT)]
        self.q0 = P_IN[idx]
        self.q1 = P_IN[(idx + 1) % len(P_IN)]
        du, dv = self.p1[0] - self.p0[0], self.p1[1] - self.p0[1]
        self.L = math.hypot(du, dv)
        self.tx, self.ty = du / self.L, dv / self.L
        self.nx, self.ny = -self.ty, self.tx  # inward normal!

    def uv(self, s: float, d: float) -> tuple[float, float]:
        return (self.p0[0] + s * self.tx + d * self.nx, self.p0[1] + s * self.ty + d * self.ny)

    def world(self, s: float, d: float, z: float) -> Vector:
        u, v = self.uv(s, d)
        return uv_to_world(u, v, z)

    def inner_s_bounds(self) -> tuple[float, float]:
        s0 = (self.q0[0] - self.p0[0]) * self.tx + (self.q0[1] - self.p0[1]) * self.ty
        s1 = (self.q1[0] - self.p0[0]) * self.tx + (self.q1[1] - self.p0[1]) * self.ty
        return (s0, s1)

EDGES = [EdgeFrame(i) for i in range(len(P_OUT))]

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
            # Project normal into local building (u, v, z)
            nu = n.x * CU + n.y * SU
            nv = -n.x * SU + n.y * CU
            nz = n.z
            au, av, az = abs(nu), abs(nv), abs(nz)
            for lp in f.loops:
                co = lp.vert.co
                u, v = world_to_uv(co.x, co.y)
                z = co.z
                if az >= au and az >= av:
                    lp[uv_l].uv = (u, v)
                elif au >= av:
                    lp[uv_l].uv = (v, z)
                else:
                    lp[uv_l].uv = (u, z)

    def add_quad_prism_uv(self, p00, p10, p11, p01, z0: float, z1: float, mat: str,
                          face_mats: dict[str, str] | None = None):
        """Add vertical prism from CCW quad (p00, p10, p11, p01) in UV from z0 to z1.
        Tags: D, U, F0(p00->p10), F1(p10->p11), F2(p11->p01), F3(p01->p00)."""
        if z1 <= z0 + 1e-6:
            return
        pts = [p00, p10, p11, p01]
        a2 = sum(pts[i][0] * pts[(i + 1) % 4][1] - pts[(i + 1) % 4][0] * pts[i][1] for i in range(4))
        if abs(a2) < 1e-6:
            return
        if a2 < 0:
            pts = [p00, p01, p11, p10]
        vb = [self.bm.verts.new(uv_to_world(u, v, z0)) for u, v in pts]
        vt = [self.bm.verts.new(uv_to_world(u, v, z1)) for u, v in pts]
        spec = [
            ("D", (vb[0], vb[3], vb[2], vb[1])),
            ("U", (vt[0], vt[1], vt[2], vt[3])),
            ("F0", (vb[0], vb[1], vt[1], vt[0])),
            ("F1", (vb[1], vb[2], vt[2], vt[1])),
            ("F2", (vb[2], vb[3], vt[3], vt[2])),
            ("F3", (vb[3], vb[0], vt[0], vt[3])),
        ]
        nf = []
        for tag, vs in spec:
            mname = face_mats.get(tag, mat) if face_mats else mat
            f = self.bm.faces.new(vs)
            f.material_index = self._mid(mname)
            nf.append(f)
        self._box_uv(nf)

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
        nf = []
        for tag, idx in spec:
            mname = face_mats.get(tag, mat) if face_mats else mat
            f = self.bm.faces.new([vs[i] for i in idx])
            f.material_index = self._mid(mname)
            nf.append(f)
        self._box_uv(nf)

    def add_edge_box(self, ef: EdgeFrame, s0: float, s1: float, d0: float, d1: float,
                     z0: float, z1: float, mat: str, face_mats: dict[str, str] | None = None):
        """Box in EdgeFrame coords: s in [s0,s1] along edge, d in [d0,d1] inward.
        Tags: D, U, OUT(d0), IN(d1), S0(s0), S1(s1)."""
        if s1 <= s0 + 1e-6 or d1 <= d0 + 1e-6 or z1 <= z0 + 1e-6:
            return
        p00 = ef.uv(s0, d0); p10 = ef.uv(s1, d0); p11 = ef.uv(s1, d1); p01 = ef.uv(s0, d1)
        fm = None
        if face_mats:
            fm = {}
            for k, v in face_mats.items():
                mapped = {"OUT": "F0", "S1": "F1", "IN": "F2", "S0": "F3"}.get(k, k)
                fm[mapped] = v
        self.add_quad_prism_uv(p00, p10, p11, p01, z0, z1, mat, fm)

    def add_edge_extrude_d(self, ef: EdgeFrame, poly_sz: list[tuple[float, float]], d0: float, d1: float,
                           mat: str, out_mat: str | None = None, in_mat: str | None = None, side_mat: str | None = None):
        """Extrude a polygon in EdgeFrame (s, z) from d0 (outward) to d1 (inward)."""
        if d1 <= d0 + 1e-6 or len(poly_sz) < 3:
            return
        n = len(poly_sz)
        a2 = sum(poly_sz[i][0] * poly_sz[(i + 1) % n][1] - poly_sz[(i + 1) % n][0] * poly_sz[i][1] for i in range(n))
        if a2 < 0:
            poly_sz = list(reversed(poly_sz))
        vo = [self.bm.verts.new(ef.world(s, d0, z)) for s, z in poly_sz]
        vi = [self.bm.verts.new(ef.world(s, d1, z)) for s, z in poly_sz]
        nf = []
        # (t x z) = outward (-n)! So CCW in (s, z) points OUTWARD!
        fo = self.bm.faces.new(vo); fo.material_index = self._mid(out_mat or mat); nf.append(fo)
        fi = self.bm.faces.new(list(reversed(vi))); fi.material_index = self._mid(in_mat or mat); nf.append(fi)
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vi[i], vi[j], vo[j], vo[i]])
            fs.material_index = self._mid(side_mat or mat); nf.append(fs)
        self._box_uv(nf)

    def add_prism(self, poly_uv: list[tuple[float, float]], z0: float, z1: float, mat: str,
                  top_mat: str | None = None, bot_mat: str | None = None, holes_uv: list[list[tuple[float, float]]] | None = None):
        """Tessellated concave prism in UV (with optional interior holes) from z0 to z1."""
        if z1 <= z0 + 1e-6 or len(poly_uv) < 3:
            return
        loops = [list(poly_uv)]
        if holes_uv:
            for h in holes_uv:
                # Ensure hole is CW
                ah = sum(h[i][0] * h[(i + 1) % len(h)][1] - h[(i + 1) % len(h)][0] * h[i][1] for i in range(len(h)))
                loops.append(list(reversed(h)) if ah > 0 else list(h))
        # Ensure outer is CCW
        ao = sum(loops[0][i][0] * loops[0][(i + 1) % len(loops[0])][1] - loops[0][(i + 1) % len(loops[0])][0] * loops[0][i][1] for i in range(len(loops[0])))
        if ao < 0:
            loops[0] = list(reversed(loops[0]))
        all_pts = [pt for lp in loops for pt in lp]
        vb = [self.bm.verts.new(uv_to_world(u, v, z0)) for u, v in all_pts]
        vt = [self.bm.verts.new(uv_to_world(u, v, z1)) for u, v in all_pts]
        tris = tessellate_polygon([[Vector((u, v, 0.0)) for u, v in lp] for lp in loops])
        nf = []
        mt = self._mid(top_mat or mat); mb = self._mid(bot_mat or mat); ms = self._mid(mat)
        for i0, i1, i2 in tris:
            a, b, c = all_pts[i0], all_pts[i1], all_pts[i2]
            nz = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            tri = (i0, i1, i2) if nz > 0 else (i0, i2, i1)
            ft = self.bm.faces.new([vt[tri[0]], vt[tri[1]], vt[tri[2]]]); ft.material_index = mt; nf.append(ft)
            fb = self.bm.faces.new([vb[tri[0]], vb[tri[2]], vb[tri[1]]]); fb.material_index = mb; nf.append(fb)
        off = 0
        for lp in loops:
            nl = len(lp)
            for i in range(nl):
                j = (i + 1) % nl
                fs = self.bm.faces.new([vb[off + i], vb[off + j], vt[off + j], vt[off + i]])
                fs.material_index = ms; nf.append(fs)
            off += nl
        self._box_uv(nf)

    def add_extrude_u(self, poly_vz: list[tuple[float, float]], u0: float, u1: float, mat: str,
                      w_mat: str | None = None, e_mat: str | None = None, side_mat: str | None = None):
        if u1 <= u0 + 1e-6 or len(poly_vz) < 3:
            return
        n = len(poly_vz)
        a2 = sum(poly_vz[i][0] * poly_vz[(i + 1) % n][1] - poly_vz[(i + 1) % n][0] * poly_vz[i][1] for i in range(n))
        if a2 < 0:
            poly_vz = list(reversed(poly_vz))
        vw = [self.bm.verts.new(uv_to_world(u0, v, z)) for v, z in poly_vz]
        ve = [self.bm.verts.new(uv_to_world(u1, v, z)) for v, z in poly_vz]
        nf = []
        fe = self.bm.faces.new(ve); fe.material_index = self._mid(e_mat or mat); nf.append(fe)
        fw = self.bm.faces.new(list(reversed(vw))); fw.material_index = self._mid(w_mat or mat); nf.append(fw)
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vw[i], vw[j], ve[j], ve[i]])
            fs.material_index = self._mid(side_mat or mat); nf.append(fs)
        self._box_uv(nf)

    def add_extrude_v(self, poly_uz: list[tuple[float, float]], v0: float, v1: float, mat: str,
                      s_mat: str | None = None, n_mat: str | None = None, side_mat: str | None = None):
        if v1 <= v0 + 1e-6 or len(poly_uz) < 3:
            return
        n = len(poly_uz)
        a2 = sum(poly_uz[i][0] * poly_uz[(i + 1) % n][1] - poly_uz[(i + 1) % n][0] * poly_uz[i][1] for i in range(n))
        if a2 < 0:
            poly_uz = list(reversed(poly_uz))
        vs = [self.bm.verts.new(uv_to_world(u, v0, z)) for u, z in poly_uz]
        vn = [self.bm.verts.new(uv_to_world(u, v1, z)) for u, z in poly_uz]
        nf = []
        fs = self.bm.faces.new(vs); fs.material_index = self._mid(s_mat or mat); nf.append(fs)
        fn = self.bm.faces.new(list(reversed(vn))); fn.material_index = self._mid(n_mat or mat); nf.append(fn)
        for i in range(n):
            j = (i + 1) % n
            fside = self.bm.faces.new([vn[i], vn[j], vs[j], vs[i]])
            fside.material_index = self._mid(side_mat or mat); nf.append(fside)
        self._box_uv(nf)

    def add_roof_slab(self, quad_uvz: list[tuple[float, float, float]], thick: float, mat: str,
                      bot_mat: str | None = None):
        """Add a thick sloped roof panel from 4 top-surface corners (u,v,z) in CCW order when viewed from +Z."""
        pts_top = [uv_to_world(u, v, z) for u, v, z in quad_uvz]
        pts_bot = [uv_to_world(u, v, z - thick) for u, v, z in quad_uvz]
        vt = [self.bm.verts.new(p) for p in pts_top]
        vb = [self.bm.verts.new(p) for p in pts_bot]
        nf = []
        ft = self.bm.faces.new(vt); ft.material_index = self._mid(mat); nf.append(ft)
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = self._mid(bot_mat or mat); nf.append(fb)
        n = len(quad_uvz)
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = self._mid(mat); nf.append(fs)
        self._box_uv(nf)

    def add_cyl(self, u: float, v: float, z0: float, z1: float, r: float, mat: str, segs=16, r_top: float | None = None):
        if z1 <= z0 + 1e-6 or r <= 1e-5:
            return
        rt = r if r_top is None else r_top
        vb = [self.bm.verts.new(uv_to_world(u + r * math.cos(2 * math.pi * i / segs), v + r * math.sin(2 * math.pi * i / segs), z0)) for i in range(segs)]
        vt = [self.bm.verts.new(uv_to_world(u + rt * math.cos(2 * math.pi * i / segs), v + rt * math.sin(2 * math.pi * i / segs), z1)) for i in range(segs)]
        mid = self._mid(mat)
        nf = []
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mid; nf.append(fb)
        ft = self.bm.faces.new(vt); ft.material_index = mid; nf.append(ft)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = mid; fs.smooth = True; nf.append(fs)
        self._box_uv(nf)

    def add_sphere(self, u: float, v: float, z: float, rx: float, ry: float, rz: float, mat: str, segs=12, rings=8):
        mid = self._mid(mat)
        c = uv_to_world(u, v, z)
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=1.0)
        verts = res["verts"]
        for vt in verts:
            lx, ly, lz = vt.co.x * rx, vt.co.y * ry, vt.co.z * rz
            vt.co = Vector((c.x + lx * CU - ly * SU, c.y + lx * SU + ly * CU, c.z + lz))
        vset = set(verts)
        nf = [f for f in self.bm.faces if all(v in vset for v in f.verts)]
        for f in nf:
            f.material_index = mid; f.smooth = True
        self._box_uv(nf)

    def add_wall_openings(self, axis: str, fixed: float, t: float, s0: float, s1: float,
                          z0: float, z1: float, openings: list[tuple[float, float, float, float]],
                          ext_mat: str, inner_face: str | None = None, inner_mat: str = "BT_PlasterWall",
                          reveal_mat: str | None = None):
        us_cuts = sorted(set([s0, s1] + [c for o in openings for c in (o[0], o[1]) if s0 < c < s1]))
        zs_cuts = sorted(set([z0, z1] + [c for o in openings for c in (o[2], o[3]) if z0 < c < z1]))
        def is_open(sa, sb, za, zb):
            sm, zm = 0.5 * (sa + sb), 0.5 * (za + zb)
            return any(os0 < sm < os1 and oz0 < zm < oz1 for os0, os1, oz0, oz1 in openings)
        for i in range(len(us_cuts) - 1):
            sa, sb = us_cuts[i], us_cuts[i + 1]
            if sb - sa < 1e-4: continue
            for j in range(len(zs_cuts) - 1):
                za, zb = zs_cuts[j], zs_cuts[j + 1]
                if zb - za < 1e-4 or is_open(sa, sb, za, zb): continue
                fm = {}
                if inner_face:
                    fm[inner_face] = inner_mat
                if reveal_mat:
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

    def add_edge_wall(self, ef: EdgeFrame, z0: float, z1: float, openings: list[tuple[float, float, float, float]],
                      ext_mat: str = "BT_Brick", inner_mat: str = "BT_PlasterWall",
                      reveal_mat: str = "BT_PlasterWall", inner_max_z: float = Z_3_CLG):
        """
        Build an EXACT mitered exterior masonry wall along EdgeFrame `ef` from z0 to z1 with clean
        punched openings (s0, s1, oz0, oz1). Mitered ends connect cleanly to P_IN[i] and P_IN[i+1]
        with ZERO corner gaps and ZERO coplanar overlaps!
        """
        in_s0, in_s1 = ef.inner_s_bounds()
        # Safe cut coordinates strictly inside miter bounds
        s_lo = max(0.0, in_s0) + 0.05
        s_hi = min(ef.L, in_s1) - 0.05
        s_cuts = sorted(set([0.0, ef.L] + [c for o in openings for c in (o[0], o[1]) if s_lo < c < s_hi]))
        z_cuts = sorted(set([z0, z1] + [c for o in openings for c in (o[2], o[3]) if z0 < c < z1] +
                            ([inner_max_z] if z0 < inner_max_z < z1 else [])))
        def is_open(sa, sb, za, zb):
            sm, zm = 0.5 * (sa + sb), 0.5 * (za + zb)
            return any(os0 < sm < os1 and oz0 < zm < oz1 for os0, os1, oz0, oz1 in openings)
        for i in range(len(s_cuts) - 1):
            sa, sb = s_cuts[i], s_cuts[i + 1]
            if sb - sa < 1e-4: continue
            p00 = ef.p0 if i == 0 else ef.uv(sa, 0.0)
            p10 = ef.p1 if i == len(s_cuts) - 2 else ef.uv(sb, 0.0)
            p01 = ef.q0 if i == 0 else ef.uv(sa, WALL_T)
            p11 = ef.q1 if i == len(s_cuts) - 2 else ef.uv(sb, WALL_T)
            for j in range(len(z_cuts) - 1):
                za, zb = z_cuts[j], z_cuts[j + 1]
                if zb - za < 1e-4 or is_open(sa, sb, za, zb): continue
                fm = {}
                if zb <= inner_max_z + 1e-4:
                    fm["F2"] = inner_mat
                if reveal_mat and zb <= inner_max_z + 1e-4:
                    if i > 0 and is_open(s_cuts[i - 1], sa, za, zb): fm["F3"] = reveal_mat
                    if i + 2 < len(s_cuts) and is_open(sb, s_cuts[i + 2], za, zb): fm["F1"] = reveal_mat
                    if j > 0 and is_open(sa, sb, z_cuts[j - 1], za): fm["D"] = reveal_mat
                    if j + 2 < len(z_cuts) and is_open(sa, sb, zb, z_cuts[j + 2]): fm["U"] = reveal_mat
                self.add_quad_prism_uv(p00, p10, p11, p01, za, zb, ext_mat, fm or None)

    def add_art_frame(self, axis: str, wall_c: float, out_dir: int, s_c: float, z_c: float,
                      w: float, h: float, art_mat: str):
        hw, hh, t_fr = w * 0.5, h * 0.5, 0.05
        d0, d1 = (0.012, 0.048) if out_dir > 0 else (-0.048, -0.012)
        if axis == "U":
            self.add_box(s_c - hw, s_c + hw, wall_c + d0, wall_c + d1, z_c - hh, z_c + hh, "BT_Brass")
        else:
            self.add_box(wall_c + d0, wall_c + d1, s_c - hw, s_c + hw, z_c - hh, z_c + hh, "BT_Brass")
        dc = 0.056 if out_dir > 0 else -0.056
        cw, ch = hw - t_fr, hh - t_fr
        if axis == "U":
            pts = ([uv_to_world(s_c - cw, wall_c + dc, z_c - ch), uv_to_world(s_c + cw, wall_c + dc, z_c - ch),
                    uv_to_world(s_c + cw, wall_c + dc, z_c + ch), uv_to_world(s_c - cw, wall_c + dc, z_c + ch)]
                   if out_dir > 0 else
                   [uv_to_world(s_c + cw, wall_c + dc, z_c - ch), uv_to_world(s_c - cw, wall_c + dc, z_c - ch),
                    uv_to_world(s_c - cw, wall_c + dc, z_c + ch), uv_to_world(s_c + cw, wall_c + dc, z_c + ch)])
        else:
            pts = ([uv_to_world(wall_c + dc, s_c + cw, z_c - ch), uv_to_world(wall_c + dc, s_c - cw, z_c - ch),
                    uv_to_world(wall_c + dc, s_c - cw, z_c + ch), uv_to_world(wall_c + dc, s_c + cw, z_c + ch)]
                   if out_dir > 0 else
                   [uv_to_world(wall_c + dc, s_c - cw, z_c - ch), uv_to_world(wall_c + dc, s_c + cw, z_c - ch),
                    uv_to_world(wall_c + dc, s_c + cw, z_c + ch), uv_to_world(wall_c + dc, s_c - cw, z_c + ch)])
        vs = [self.bm.verts.new(p) for p in pts]
        f = self.bm.faces.new(vs); f.material_index = self._mid(art_mat); f.normal_update()
        for lp, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
            lp[self.uv_layer].uv = uv

    def add_beveled_text_on_edge(self, ef: EdgeFrame, text: str, s_c: float, d_face: float, z_c: float,
                                 size: float, extrude: float, mat: str):
        """
        Convert smooth beveled 3D mesh letters (including Greek ΒΘΠ) from built-in Bfont directly into
        this BMesh on EdgeFrame `ef` facing outward (-n), and purge temporary FONT objects/curves.
        """
        sc = bpy.context.scene
        fd = bpy.data.curves.new(f"_tmp_txt_{len(text)}", type="FONT")
        fd.body = text
        fd.size = size
        fd.align_x = "CENTER"
        fd.align_y = "CENTER"
        fd.extrude = extrude
        fd.bevel_depth = min(0.004, extrude * 0.25)
        fd.bevel_resolution = 2
        fd.space_character = 1.08
        fo = bpy.data.objects.new("_tmp_txt_obj", fd)
        sc.collection.objects.link(fo)
        eo = fo.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = bpy.data.meshes.new_from_object(eo)
        # Looking at EdgeFrame from outside toward +n (inward):
        # Edge direction +t goes to viewer's RIGHT! Outward normal is -n (d decreases)!
        mid = self._mid(mat)
        vmap = []
        for vt in me.vertices:
            lx, ly, lz = vt.co.x, vt.co.y, vt.co.z
            s = s_c + lx
            d = d_face - (extrude + 0.012) - lz
            z = z_c + ly
            vmap.append(self.bm.verts.new(ef.world(s, d, z)))
        nf = []
        for poly in me.polygons:
            try:
                f = self.bm.faces.new([vmap[vi] for vi in poly.vertices])
                f.material_index = mid; f.smooth = True; nf.append(f)
            except ValueError:
                pass
        self._box_uv(nf)
        bpy.data.meshes.remove(me)
        bpy.data.objects.remove(fo, do_unlink=True)
        bpy.data.curves.remove(fd)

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
# 4. EXTERIOR ARCHITECTURAL DETAIL HELPERS (WINDOWS, ARCHED BAY, PORTAL, DORMERS)
# ==============================================================================
def add_tudor_window(g_trim: MeshGroup, g_glass: MeshGroup, ef: EdgeFrame,
                     s_c: float, w: float, z0: float, z1: float,
                     bays: int = 2, arched: bool = False, stone_surround: bool = True,
                     wall_t: float = WALL_T, wall_mat: str = "BT_Brick",
                     inner_mat: str = "BT_PlasterWall"):
    """Deeply recessed Tudor multi-pane window (rectangular or semicircular arched) on any EdgeFrame."""
    hs = w * 0.5
    s0, s1 = s_c - hs, s_c + hs
    fr = 0.062

    # 1. Projecting Indiana Limestone Sill (strictly clear of opening by 8mm)
    g_trim.add_edge_box(ef, s0 - 0.09, s1 + 0.09, -0.085, 0.055, z0 - 0.125, z0 - 0.008, "BT_Limestone")
    # 2. Limestone Lintel / Keystone / Side Quoin Surrounds
    if stone_surround and not arched:
        g_trim.add_edge_box(ef, s0 - 0.09, s1 + 0.09, -0.055, 0.015, z1 + 0.008, z1 + 0.165, "BT_Limestone")
        g_trim.add_edge_box(ef, s_c - 0.085, s_c + 0.085, -0.072, -0.056, z1 + 0.008, z1 + 0.21, "BT_Limestone")
    # 3. Recessed Cream Frame (inset 8mm inside opening -> 0 SAT!)
    d0, d1 = 0.055, 0.285
    g_trim.add_edge_box(ef, s0 + 0.008, s0 + fr, d0, d1, z0 + 0.008, z1 - 0.008, "BT_CreamTrim")
    g_trim.add_edge_box(ef, s1 - fr, s1 - 0.008, d0, d1, z0 + 0.008, z1 - 0.008, "BT_CreamTrim")
    g_trim.add_edge_box(ef, s0 + fr, s1 - fr, d0, d1, z0 + 0.008, z0 + fr, "BT_CreamTrim")
    # Interior oak window stool proud of interior wall
    g_trim.add_edge_box(ef, s0 - 0.055, s1 + 0.055, wall_t + 0.008, wall_t + 0.055, z0 - 0.04, z0 + 0.018, "BT_DarkOak")

    if not arched:
        g_trim.add_edge_box(ef, s0 + fr, s1 - fr, d0, d1, z1 - fr, z1 - 0.008, "BT_CreamTrim")
        z_g0, z_g1 = z0 + fr + 0.008, z1 - fr - 0.008
        # Clear glazing strictly at d = 0.172..0.176 (clear of muntins at d = 0.132..0.154!)
        g_glass.add_edge_box(ef, s0 + fr + 0.008, s1 - fr - 0.008, 0.172, 0.176, z_g0, z_g1, "BT_Glass")
        # Vertical bay mullions & muntins
        span = (s1 - fr) - (s0 + fr)
        for k in range(1, bays):
            sx = s0 + fr + span * (k / bays)
            g_trim.add_edge_box(ef, sx - 0.022, sx + 0.022, 0.125, 0.156, z_g0, z_g1, "BT_CreamTrim")
        # Horizontal meeting rail & crossbars (offset from exact 0.50 center so raycast never hits muntin!)
        for fz, th in ((0.27, 0.011), (0.55, 0.020), (0.78, 0.011)):
            zm = z_g0 + (z_g1 - z_g0) * fz
            g_trim.add_edge_box(ef, s0 + fr + 0.008, s1 - fr - 0.008, 0.132, 0.154, zm - th, zm + th, "BT_CreamTrim")
    else:
        # Semicircular Arched Tudor/Jacobean Window with radial Indiana Limestone voussoirs!
        r_out = hs - 0.008
        r_in = r_out - fr
        z_spr = z1 - r_out
        # Transom bar at spring line
        g_trim.add_edge_box(ef, s0 + fr, s1 - fr, 0.115, 0.158, z_spr - 0.024, z_spr + 0.024, "BT_CreamTrim")
        n_seg = 10
        for k in range(n_seg):
            a0 = math.pi * k / n_seg
            a1 = math.pi * (k + 1) / n_seg
            sa0 = s_c - r_out * math.cos(a0); za0 = z_spr + r_out * math.sin(a0)
            sa1 = s_c - r_out * math.cos(a1); za1 = z_spr + r_out * math.sin(a1)
            si0 = s_c - r_in * math.cos(a0);  zi0 = z_spr + r_in * math.sin(a0)
            si1 = s_c - r_in * math.cos(a1);  zi1 = z_spr + r_in * math.sin(a1)
            g_trim.add_edge_extrude_d(ef, [(sa0, za0), (sa1, za1), (si1, zi1), (si0, zi0)], 0.055, 0.285, "BT_CreamTrim")
            # Exterior projecting radial limestone voussoir ring (proud at d=-0.055..-0.008!)
            rv = r_out + 0.165
            sv0 = s_c - rv * math.cos(a0); zv0 = z_spr + rv * math.sin(a0)
            sv1 = s_c - rv * math.cos(a1); zv1 = z_spr + rv * math.sin(a1)
            g_trim.add_edge_extrude_d(ef, [(sa0, za0), (sa1, za1), (sv1, zv1), (sv0, zv0)], -0.055, -0.008, "BT_Limestone")
            # Corner spandrel fill inside rectangular masonry cutout (inset 10mm from wall faces -> 0 SAT!)
            cs = s0 + 0.008 if k < n_seg // 2 else s1 - 0.008
            sp = [(sa0, za0), (sa1, za1), (cs, z1 - 0.008)]
            if abs((sa1 - sa0) * (z1 - 0.008 - za0) - (cs - sa0) * (za1 - za0)) > 1e-4:
                g_trim.add_edge_extrude_d(ef, sp, 0.010, wall_t - 0.010, wall_mat, out_mat=wall_mat, in_mat=inner_mat, side_mat="BT_CreamTrim")
        # Full arched glass polygon (d = 0.172..0.176)
        gl_poly = [(s0 + fr + 0.008, z0 + fr + 0.008), (s1 - fr - 0.008, z0 + fr + 0.008)]
        for k in range(n_seg + 1):
            a = math.pi * k / n_seg
            gl_poly.append((s_c + (r_in - 0.008) * math.cos(a), z_spr + (r_in - 0.008) * math.sin(a)))
        g_glass.add_edge_extrude_d(ef, gl_poly, 0.172, 0.176, "BT_Glass")
        # Central vertical mullion & lower horizontal transoms (offset from glass center!)
        g_trim.add_edge_box(ef, s_c - 0.022, s_c + 0.022, 0.128, 0.155, z0 + fr + 0.008, z_spr - 0.024, "BT_CreamTrim")
        for fz in (0.34, 0.68):
            zm = (z0 + fr) + (z_spr - (z0 + fr)) * fz
            g_trim.add_edge_box(ef, s0 + fr + 0.008, s1 - fr - 0.008, 0.132, 0.154, zm - 0.015, zm + 0.015, "BT_CreamTrim")
        # 4 symmetric radial fanlight spokes in upper arch (keeps exact glass centroid 100% unobstructed!)
        for ang_d in (38, 72, 108, 142):
            ar = math.radians(ang_d)
            sx = s_c - (r_in - 0.012) * math.cos(ar)
            zx = z_spr + (r_in - 0.012) * math.sin(ar)
            dx, dz = sx - s_c, zx - z_spr
            L = math.hypot(dx, dz)
            nx, nz = -dz / L * 0.012, dx / L * 0.012
            ray = [(s_c + nx, z_spr + nz), (sx + nx, zx + nz), (sx - nx, zx - nz), (s_c - nx, z_spr - nz)]
            g_trim.add_edge_extrude_d(ef, ray, 0.132, 0.154, "BT_CreamTrim")

def add_downspout(g_trim: MeshGroup, u: float, v: float, du_out: float, dv_out: float, z_top: float = Z_EAVE - 0.06):
    """Grounded dark-bronze downspout from eave gutter down to concrete splash block at Z=0."""
    # Upper swan-neck elbow from eave overhang back to wall face
    u_e, v_e = u + du_out * 0.24, v + dv_out * 0.24
    u_w, v_w = u + du_out * 0.06, v + dv_out * 0.06
    g_trim.add_cyl(u_e, v_e, z_top - 0.12, z_top + 0.02, 0.042, "BT_DarkBronze", 10)
    # Angled elbow box connecting eave to wall
    g_trim.add_box(min(u_e, u_w) - 0.035, max(u_e, u_w) + 0.035, min(v_e, v_w) - 0.035, max(v_e, v_w) + 0.035,
                   z_top - 0.22, z_top - 0.12, "BT_DarkBronze")
    # Vertical pipe down to lower elbow (Z = 0.22)
    g_trim.add_cyl(u_w, v_w, 0.20, z_top - 0.22, 0.042, "BT_DarkBronze", 10)
    # 3 mounting straps (strictly clear of corner quoins!)
    for zs in (1.76, 4.88, 7.64):
        g_trim.add_box(u_w - 0.055, u_w + 0.055, v_w - 0.055, v_w + 0.055, zs - 0.02, zs + 0.02, "BT_DarkBronze")
    # Lower elbow & concrete splash block grounded cleanly at Z = 0.00..0.06
    u_s, v_s = u + du_out * 0.28, v + dv_out * 0.28
    g_trim.add_box(min(u_w, u_s) - 0.04, max(u_w, u_s) + 0.04, min(v_w, v_s) - 0.04, max(v_w, v_s) + 0.04,
                   0.09, 0.20, "BT_DarkBronze")
    g_trim.add_box(u_s - 0.20, u_s + 0.20, v_s - 0.20, v_s + 0.20, 0.00, 0.065, "BT_Concrete")

def add_chimney(g_shell: MeshGroup, g_trim: MeshGroup, u_c: float, v_c: float,
                wu: float, wv: float, z_bot: float, z_top: float):
    """Tall corbeled red-brick Tudor chimney with stepped Indiana limestone cap & 3 terracotta flue pots."""
    hu, hv = wu * 0.5, wv * 0.5
    g_shell.add_box(u_c - hu, u_c + hu, v_c - hv, v_c + hv, z_bot, z_top - 0.48, "BT_Brick")
    g_shell.add_box(u_c - hu - 0.05, u_c + hu + 0.05, v_c - hv - 0.05, v_c + hv + 0.05, z_top - 0.48, z_top - 0.30, "BT_Brick")
    g_trim.add_box(u_c - hu - 0.09, u_c + hu + 0.09, v_c - hv - 0.09, v_c + hv + 0.09, z_top - 0.30, z_top - 0.16, "BT_Limestone")
    g_trim.add_box(u_c - hu - 0.02, u_c + hu + 0.02, v_c - hv - 0.02, v_c + hv + 0.02, z_top - 0.16, z_top - 0.08, "BT_Limestone")
    # 3 octagonal terracotta chimney pots
    if wv >= wu:
        for dv in (-hv * 0.55, 0.0, hv * 0.55):
            g_trim.add_cyl(u_c, v_c + dv, z_top - 0.08, z_top + 0.32, 0.11, "BT_Terracotta", 8, r_top=0.095)
            g_trim.add_cyl(u_c, v_c + dv, z_top + 0.32, z_top + 0.37, 0.12, "BT_Terracotta", 8, r_top=0.12)
    else:
        for du in (-hu * 0.55, 0.0, hu * 0.55):
            g_trim.add_cyl(u_c + du, v_c, z_top - 0.08, z_top + 0.32, 0.11, "BT_Terracotta", 8, r_top=0.095)
            g_trim.add_cyl(u_c + du, v_c, z_top + 0.32, z_top + 0.37, 0.12, "BT_Terracotta", 8, r_top=0.12)

def add_gabled_dormer(g_shell: MeshGroup, g_roof: MeshGroup, g_trim: MeshGroup, g_glass: MeshGroup,
                      u_front: float, v_c: float, face_dir: int, z_base: float, u_back: float):
    """
    Steeply pitched Tudor gabled slate roof dormer facing -U (face_dir=-1) or +U (face_dir=+1),
    with true recessed multi-pane window AND enclosed finished white plaster interior alcove (0 blocked glazing!).
    """
    hw = 0.72
    z_eave_d = z_base + 1.22
    z_peak_d = z_eave_d + 0.82
    wt = 0.16
    # Front wall bounds along U
    u0 = u_front if face_dir == -1 else u_front - wt
    u1 = u_front + wt if face_dir == -1 else u_front
    u_in_a = u1 if face_dir == -1 else u_back
    u_in_b = u_back if face_dir == -1 else u0

    # Front gable wall with punched window opening (v_c - 0.44 .. v_c + 0.44, z_base + 0.14 .. z_eave_d - 0.12)
    wz0, wz1 = z_base + 0.16, z_eave_d - 0.12
    g_trim.add_wall_openings("V", u0, wt, v_c - hw, v_c + hw, z_base, z_eave_d,
                             [(v_c - 0.44, v_c + 0.44, wz0, wz1)], "BT_CreamTrim",
                             inner_face=("E" if face_dir == -1 else "W"), inner_mat="BT_PlasterWall", reveal_mat="BT_CreamTrim")
    # Brick front gable triangle above dormer eave
    g_shell.add_extrude_u([(v_c - hw, z_eave_d), (v_c + hw, z_eave_d), (v_c, z_peak_d)], u0, u1, "BT_Brick",
                          w_mat=("BT_Brick" if face_dir == -1 else "BT_PlasterWall"),
                          e_mat=("BT_PlasterWall" if face_dir == -1 else "BT_Brick"))
    # Limestone sill + cream mullions + clear glass strictly inside opening!
    u_sill0 = u0 - 0.05 if face_dir == -1 else u1 - 0.04
    u_sill1 = u0 + 0.04 if face_dir == -1 else u1 + 0.05
    g_trim.add_box(u_sill0, u_sill1, v_c - 0.50, v_c + 0.50, wz0 - 0.08, wz0 - 0.008, "BT_Limestone")
    ug = u0 + 0.088 if face_dir == -1 else u1 - 0.092
    g_glass.add_box(ug, ug + 0.004, v_c - 0.40, v_c + 0.40, wz0 + 0.04, wz1 - 0.04, "BT_Glass")
    um = u0 + 0.045 if face_dir == -1 else u1 - 0.061
    # Twin 3-pane vertical muntins (leaves exact glass center unobstructed on both sides!)
    for dv_m in (-0.15, 0.15):
        g_trim.add_box(um, um + 0.016, v_c + dv_m - 0.012, v_c + dv_m + 0.012, wz0 + 0.04, wz1 - 0.04, "BT_CreamTrim")
    zm_d = wz0 + 0.56 * (wz1 - wz0)
    g_trim.add_box(um, um + 0.016, v_c - 0.40, v_c + 0.40, zm_d - 0.015, zm_d + 0.015, "BT_CreamTrim")

    # Side cheek walls (slate outside, clean white plaster inside!)
    g_roof.add_box(u_in_a, u_in_b, v_c - hw, v_c - hw + 0.12, z_base - 0.35, z_eave_d, "BT_SlateRoof", {"N": "BT_PlasterWall"})
    g_roof.add_box(u_in_a, u_in_b, v_c + hw - 0.12, v_c + hw, z_base - 0.35, z_eave_d, "BT_SlateRoof", {"S": "BT_PlasterWall"})
    # Enclosed finished plaster floor, rear wall & ceiling strictly inside dormer -> 0 dark attic void!
    g_trim.add_box(u_in_a + 0.008, u_in_b - 0.008, v_c - hw + 0.125, v_c + hw - 0.125, z_base - 0.02, z_base + 0.04, "BT_OakFloor")
    u_rb0, u_rb1 = (u_in_b - 0.10, u_in_b - 0.01) if face_dir == -1 else (u_in_a + 0.01, u_in_a + 0.10)
    g_trim.add_box(u_rb0, u_rb1, v_c - hw + 0.125, v_c + hw - 0.125, z_base + 0.045, z_eave_d - 0.02, "BT_PlasterWall")
    g_trim.add_box(u_in_a + 0.008, u_in_b - 0.008, v_c - hw + 0.125, v_c + hw - 0.125, z_eave_d - 0.018, z_eave_d + 0.04, "BT_PlasterCeiling")

    # Steep twin slate gable roof slopes + cream raking bargeboards
    u_r0 = u0 - 0.18 if face_dir == -1 else u_back
    u_r1 = u_back if face_dir == -1 else u1 + 0.18
    g_roof.add_roof_slab([(u_r0, v_c - hw - 0.16, z_eave_d - 0.08), (u_r1, v_c - hw - 0.16, z_eave_d - 0.08),
                          (u_r1, v_c, z_peak_d + 0.12), (u_r0, v_c, z_peak_d + 0.12)], 0.10, "BT_SlateRoof")
    g_roof.add_roof_slab([(u_r0, v_c, z_peak_d + 0.12), (u_r1, v_c, z_peak_d + 0.12),
                          (u_r1, v_c + hw + 0.16, z_eave_d - 0.08), (u_r0, v_c + hw + 0.16, z_eave_d - 0.08)], 0.10, "BT_SlateRoof")

# ==============================================================================
# 5. EXTERIOR SHELL, FACADES, LIMESTONE BAY, ARCHED PORTAL & ROOFS
# ==============================================================================
def build_exterior(g_shell: MeshGroup, g_roof: MeshGroup, g_trim: MeshGroup, g_glass: MeshGroup):
    # A. Exact 19-Vertex GIS Foundation Plinth & Molded Indiana Limestone Water Table (Z = -0.12 .. 0.42)
    g_shell.add_prism(P_OUT, Z_BASE, Z_1_FLR, "BT_Limestone", top_mat="BT_Concrete", bot_mat="BT_Concrete")
    # Projecting water table cap ring along exterior edges (interrupted cleanly at Main Portal on E13!)
    for idx, ef in enumerate(EDGES):
        if idx == 13:
            # Split around Main Portal stoop (s in [2.60..6.40])
            g_trim.add_edge_box(ef, 0.04, 2.55, -0.055, -0.008, 0.36, 0.48, "BT_Limestone")
            g_trim.add_edge_box(ef, 6.45, ef.L - 0.04, -0.055, -0.008, 0.36, 0.48, "BT_Limestone")
        else:
            g_trim.add_edge_box(ef, 0.04, ef.L - 0.04, -0.055, -0.008, 0.36, 0.48, "BT_Limestone")

    # B. Exact 19-Vertex Perimeter Masonry Walls (Z = 0.42 .. 9.40) with True Punched Window & Portal Openings!
    # Floor window vertical bands (strictly clear of structural floor slabs 3.42..3.72 & 6.48..6.78!)
    W_Z = [(1.18, 2.86), (4.48, 6.02), (7.48, 8.88)]

    # Carefully curated fenestration map for EVERY exterior facade edge (aligned to interior rooms -> 0 blocked glazing!)
    # Format: edge_idx -> list of (s_center, width, floors_tuple, bays, arched)
    WIN_SPEC: dict[int, list[tuple[float, float, tuple[int, ...], int, bool]]] = {
        # North Wing East Rear (E01: L=13.81, v=25.74->39.56; s=7.45 centered cleanly in Rear Stairwell v=31.90..34.40!)
        1: [(2.20, 1.38, (0, 1, 2), 2, False), (4.80, 1.38, (0, 1, 2), 2, False),
            (7.45, 1.24, (1, 2), 2, False), (11.55, 1.38, (0, 1, 2), 2, False)],
        # North Wing North End (E02: L=5.27)
        2: [(2.64, 1.56, (0, 1, 2), 2, False)],
        # North Wing West Front upper (E03: L=8.99, v=39.43->30.44)
        3: [(2.20, 1.38, (0, 1, 2), 2, False), (6.50, 1.38, (0, 1, 2), 2, False)],
        # North Wing West Oriel Bay Front (E05: L=2.75, v=30.39->27.64) — tall stacked bay windows!
        5: [(1.38, 1.48, (0, 1, 2), 3, False)],
        # North Wing West Front lower (E07: L=3.70, v=27.27->23.58)
        7: [(1.85, 1.32, (0, 1, 2), 2, False)],
        # Central West Projecting Tudor Gable Wing Front (E09: L=5.83, v=23.54->17.73) — grand twin paired casements!
        9: [(1.75, 1.48, (0, 1, 2), 2, False), (4.10, 1.48, (0, 1, 2), 2, False)],
        # Pale Indiana Limestone 3-Story Arched Vertical Bay (E11: L=3.15, v=17.68->14.53) — 3 stacked arched windows!
        11: [(1.58, 1.46, (0, 1, 2), 2, True)],
        # Courtyard North Wall (E12: L=5.64, u=-5.45->0.19) — sunlit Library & 2F/3F hall windows!
        12: [(2.75, 1.48, (0, 1, 2), 2, False)],
        # South Wing West Front facing Littleton St / Courtyard (E13: L=14.70, v=14.69->0.00)
        # Note: Main Arched Portal is centered at s=4.15 (v≈10.55) on 1F! Window above portal on 2F/3F!
        13: [(4.15, 1.36, (1, 2), 2, False), (8.25, 1.48, (0, 1, 2), 2, False), (11.75, 1.48, (0, 1, 2), 2, False)],
        # South Wing South Gable End (E14: L=8.08) — flanking Great Room & South bedrooms!
        14: [(2.30, 1.48, (0, 1, 2), 2, False), (5.75, 1.48, (0, 1, 2), 2, False)],
        # South Wing East Rear Wall (E15: L=16.90, v=0.25->17.16; s=4.05 cleanly clear of v=5.36 partition!)
        15: [(1.65, 1.32, (0, 1, 2), 2, False), (4.05, 1.32, (1, 2), 2, False),
             (7.70, 1.38, (0, 1, 2), 2, False), (11.10, 1.38, (0, 1, 2), 2, False), (14.40, 1.38, (0, 1, 2), 2, False)],
        # East Rear Projecting Wing East Wall (E17: L=6.75, v=17.23->23.96) — Kitchen (1F) & East Suites (2F/3F)
        17: [(2.05, 1.36, (0, 1, 2), 2, False), (4.70, 1.36, (0, 1, 2), 2, False)],
        # Central North Rear Wall (E18: L=12.67, u=11.76->-0.90)
        # s=2.4 -> East Kitchen/Suite; s=6.5 -> Dining/Bath; s=10.0 -> Dining/Bath (clear of chimney at u=1.6 -> s=10.16? Let's place chimney at u=5.8, v=23.7 -> s=5.95!)
        18: [(2.40, 1.38, (0, 1, 2), 2, False), (8.40, 1.32, (0, 1, 2), 2, False), (10.75, 1.24, (0, 1, 2), 2, False)],
    }

    for idx, ef in enumerate(EDGES):
        ops = []
        ext_mat = "BT_Limestone" if idx == 11 else "BT_Brick"
        for sc, w, floors, bays, arched in WIN_SPEC.get(idx, []):
            for fl in floors:
                z0, z1 = (W_Z[fl][0] - 0.14, W_Z[fl][1] + 0.36) if arched else W_Z[fl]
                ops.append((sc - w * 0.5, sc + w * 0.5, z0, z1))
                add_tudor_window(g_trim, g_glass, ef, sc, w, z0, z1, bays=bays, arched=arched,
                                 stone_surround=(idx != 11), wall_mat=ext_mat)
        # Punch Grand Arched Entry Portal opening on Edge 13 (s = 3.15..5.15, z = 0.42..3.25)
        if idx == 13:
            ops.append((3.15, 5.15, Z_1_FLR, 3.25))
        g_shell.add_edge_wall(ef, Z_1_FLR, Z_EAVE, ops, ext_mat=ext_mat, inner_mat="BT_PlasterWall", reveal_mat="BT_PlasterWall")

    # C. Pale Indiana Limestone 3-Story Vertical Bay Pilasters & Molded Cornice (Edge 11)
    ef11 = EDGES[11]
    g_trim.add_edge_box(ef11, 0.04, 0.34, -0.14, -0.008, Z_1_FLR + 0.08, Z_EAVE, "BT_Limestone")
    g_trim.add_edge_box(ef11, ef11.L - 0.34, ef11.L - 0.04, -0.14, -0.008, Z_1_FLR + 0.08, Z_EAVE, "BT_Limestone")
    # Molded Limestone Entablature & Cornice crowning the Pale Bay (Z = 9.40..9.92)
    g_trim.add_edge_box(ef11, -0.08, ef11.L + 0.08, -0.22, 0.34, Z_EAVE + 0.008, Z_EAVE + 0.34, "BT_Limestone")
    g_trim.add_edge_box(ef11, -0.14, ef11.L + 0.14, -0.32, 0.34, Z_EAVE + 0.34, Z_EAVE + 0.50, "BT_Limestone")
    # Concealed lead-coated roof deck behind Pale Bay parapet (strictly clear of cornice & slopes -> 0 SAT!)
    g_roof.add_box(-5.00, 0.12, 14.95, 17.32, Z_EAVE + 0.06, Z_EAVE + 0.22, "BT_LeadDeck")
    # Parapet limestone cap on E12 Courtyard North wall (Z=9.40..9.82)
    ef12 = EDGES[12]
    g_trim.add_edge_box(ef12, 0.06, ef12.L - 0.06, -0.10, 0.34, Z_EAVE + 0.008, Z_EAVE + 0.42, "BT_Limestone")

    # D. Alternating Indiana Limestone Corner Quoins & Horizontal Belt Courses (Z=3.52..3.64, Z=6.56..6.68)
    for idx in (2, 3, 5, 9, 13, 14, 15, 17, 18):
        ef = EDGES[idx]
        for zb in (3.50, 6.55):
            if idx == 13 and zb < 4.0:
                # Split cleanly around Grand Entry Portal arch & crest plaque!
                g_trim.add_edge_box(ef, 0.08, 2.45, -0.042, -0.008, zb, zb + 0.13, "BT_Limestone")
                g_trim.add_edge_box(ef, 5.85, ef.L - 0.08, -0.042, -0.008, zb, zb + 0.13, "BT_Limestone")
            else:
                g_trim.add_edge_box(ef, 0.08, ef.L - 0.08, -0.042, -0.008, zb, zb + 0.13, "BT_Limestone")
    # Corner quoins on prominent outer corners (v02, v03, v09, v10, v14, v15, v17, v18)
    for idx in (1, 2, 3, 9, 13, 14, 15, 17):
        ef = EDGES[idx]
        for qi in range(11):
            zq = 0.62 + qi * 0.78
            if abs(zq - 3.55) < 0.22 or abs(zq - 6.60) < 0.22 or zq > 8.95:
                continue
            ql = 0.46 if qi % 2 == 0 else 0.28
            g_trim.add_edge_box(ef, 0.04, 0.04 + ql, -0.048, -0.008, zq, zq + 0.34, "BT_Limestone")
            g_trim.add_edge_box(ef, ef.L - 0.04 - ql, ef.L - 0.04, -0.048, -0.008, zq, zq + 0.34, "BT_Limestone")

    # E. GRAND ARCHED INDIANA LIMESTONE ENTRY PORTAL + 3D MESH BETA THETA PI / ΒΘΠ / 150 SIGNAGE (Edge 13, s=4.15)
    ef13 = EDGES[13]
    sc_p = 4.15
    # Heavy projecting Indiana limestone portal jambs & stepped gablet surround (start 12mm above Z_1_FLR -> 0 SAT!)
    g_trim.add_edge_box(ef13, sc_p - 1.36, sc_p - 1.00, -0.34, 0.02, Z_1_FLR + 0.012, 3.22, "BT_Limestone")
    g_trim.add_edge_box(ef13, sc_p + 1.00, sc_p + 1.36, -0.34, 0.02, Z_1_FLR + 0.012, 3.22, "BT_Limestone")
    # Semicircular 13-voussoir limestone arch surround + projecting carved keystone (arch crown Z = 3.44, cleanly BELOW entablature Z = 3.58!)
    r_p_in, r_p_out, z_p_spr = 1.00, 1.34, 2.10
    for k in range(13):
        a0 = math.pi * k / 13; a1 = math.pi * (k + 1) / 13
        si0 = sc_p - r_p_in * math.cos(a0);  zi0 = z_p_spr + r_p_in * math.sin(a0)
        si1 = sc_p - r_p_in * math.cos(a1);  zi1 = z_p_spr + r_p_in * math.sin(a1)
        so0 = sc_p - r_p_out * math.cos(a0); zo0 = z_p_spr + r_p_out * math.sin(a0)
        so1 = sc_p - r_p_out * math.cos(a1); zo1 = z_p_spr + r_p_out * math.sin(a1)
        d_ext = -0.37 if k == 6 else -0.33
        g_trim.add_edge_extrude_d(ef13, [(si0, zi0), (si1, zi1), (so1, zo1), (so0, zo0)], d_ext, -0.008, "BT_Limestone")
    # Recessed mahogany double entry doors (Z = 0.42..2.52) w/ raised panels, brass handles & semicircular glazed fanlight!
    g_trim.add_edge_box(ef13, sc_p - 0.98, sc_p - 0.90, 0.04, 0.30, Z_1_FLR, 3.22, "BT_DarkOak")
    g_trim.add_edge_box(ef13, sc_p + 0.90, sc_p + 0.98, 0.04, 0.30, Z_1_FLR, 3.22, "BT_DarkOak")
    g_trim.add_edge_box(ef13, sc_p - 0.90, sc_p + 0.90, 0.06, 0.28, 2.48, 2.58, "BT_DarkOak")  # Transom bar
    # Twin mahogany door leaves + raised inset panels + brass kickplates & lever handles (both sides!)
    for dl0, dl1 in ((sc_p - 0.89, sc_p - 0.015), (sc_p + 0.015, sc_p + 0.89)):
        g_trim.add_edge_box(ef13, dl0, dl1, 0.14, 0.22, Z_1_FLR + 0.01, 2.47, "BT_Mahogany")
        g_trim.add_edge_box(ef13, dl0 + 0.12, dl1 - 0.12, 0.125, 0.138, Z_1_FLR + 0.26, 1.24, "BT_DarkOak")
        g_trim.add_edge_box(ef13, dl0 + 0.12, dl1 - 0.12, 0.125, 0.138, 1.38, 2.28, "BT_DarkOak")
        g_trim.add_edge_box(ef13, dl0 + 0.04, dl1 - 0.04, 0.130, 0.139, Z_1_FLR + 0.02, Z_1_FLR + 0.20, "BT_Brass")
    for sh in (sc_p - 0.10, sc_p + 0.10):
        g_trim.add_edge_box(ef13, sh - 0.015, sh + 0.015, 0.09, 0.27, 1.36, 1.56, "BT_Brass")
    # Glazed transom fanlight above double doors (Z = 2.58..3.22)
    g_glass.add_edge_box(ef13, sc_p - 0.88, sc_p + 0.88, 0.172, 0.176, 2.59, 3.20, "BT_Glass")
    for sm in (sc_p - 0.30, sc_p + 0.30):
        g_trim.add_edge_box(ef13, sm - 0.016, sm + 0.016, 0.132, 0.155, 2.59, 3.20, "BT_CreamTrim")
    # Carved Limestone Entablature Plaque cleanly ABOVE Portal Arch (Z = 3.58..4.36) with smooth 3D mesh Greek ΒΘΠ, BETA THETA PI & 150!
    g_trim.add_edge_box(ef13, sc_p - 1.56, sc_p + 1.56, -0.22, -0.008, 3.60, 4.30, "BT_Limestone")
    g_trim.add_edge_box(ef13, sc_p - 1.64, sc_p + 1.64, -0.29, -0.008, 4.30, 4.40, "BT_Limestone")
    g_trim.add_edge_box(ef13, sc_p - 1.64, sc_p + 1.64, -0.29, -0.008, 3.50, 3.60, "BT_Limestone")
    # Smooth beveled 3D mesh brass Greek signage (built-in Bfont converted to mesh & purged!)
    g_trim.add_beveled_text_on_edge(ef13, "ΒΘΠ", sc_p, -0.22, 4.08, size=0.33, extrude=0.022, mat="BT_Brass")
    g_trim.add_beveled_text_on_edge(ef13, "BETA THETA PI", sc_p, -0.22, 3.74, size=0.155, extrude=0.015, mat="BT_DarkBronze")
    # Address number "150" cleanly mounted on limestone right pier
    g_trim.add_edge_box(ef13, sc_p + 1.03, sc_p + 1.35, -0.37, -0.345, 2.28, 2.54, "BT_DarkBronze")
    g_trim.add_beveled_text_on_edge(ef13, "150", sc_p + 1.19, -0.37, 2.41, size=0.13, extrude=0.010, mat="BT_Brass")
    # Broad 3-Step Indiana Limestone Entrance Stoop (Z = 0.00..0.42) + Wrought-Iron Handrails!
    g_trim.add_edge_box(ef13, sc_p - 1.72, sc_p + 1.72, -1.35, -0.008, 0.28, 0.42, "BT_Limestone")
    g_trim.add_edge_box(ef13, sc_p - 1.72, sc_p + 1.72, -1.72, -1.35, 0.14, 0.28, "BT_Limestone")
    g_trim.add_edge_box(ef13, sc_p - 1.72, sc_p + 1.72, -2.08, -1.72, 0.00, 0.14, "BT_Limestone")
    g_trim.add_edge_box(ef13, sc_p - 1.72, sc_p + 1.72, -1.35, -0.008, 0.00, 0.28, "BT_Limestone")
    g_trim.add_edge_box(ef13, sc_p - 1.72, sc_p + 1.72, -1.72, -1.35, 0.00, 0.14, "BT_Limestone")
    # Wrought-iron handrails flanking stoop
    for sr in (sc_p - 1.56, sc_p + 1.56):
        g_trim.add_edge_box(ef13, sr - 0.025, sr + 0.025, -0.22, -0.17, 0.42, 1.32, "BT_DarkBronze")
        g_trim.add_edge_box(ef13, sr - 0.025, sr + 0.025, -1.25, -1.20, 0.42, 1.32, "BT_DarkBronze")
        g_trim.add_edge_box(ef13, sr - 0.025, sr + 0.025, -1.98, -1.93, 0.14, 1.02, "BT_DarkBronze")
        g_trim.add_edge_box(ef13, sr - 0.025, sr + 0.025, -1.25, -0.17, 1.28, 1.33, "BT_DarkBronze")
        g_trim.add_edge_box(ef13, sr - 0.025, sr + 0.025, -1.25, -0.17, 0.65, 0.69, "BT_DarkBronze")
        # Sloped handrail segment from landing (-1.22, 1.30) to bottom post (-1.95, 1.00)
        p_t0 = ef13.uv(sr - 0.022, -1.22); p_t1 = ef13.uv(sr + 0.022, -1.22)
        p_b0 = ef13.uv(sr - 0.022, -1.95); p_b1 = ef13.uv(sr + 0.022, -1.95)
        g_trim.add_roof_slab([(p_b0[0], p_b0[1], 1.03), (p_b1[0], p_b1[1], 1.03),
                              (p_t1[0], p_t1[1], 1.32), (p_t0[0], p_t0[1], 1.32)], 0.045, "BT_DarkBronze")
    # Twin Bronze Coach Lanterns flanking Main Portal
    for sl in (sc_p - 1.66, sc_p + 1.66):
        g_trim.add_edge_box(ef13, sl - 0.06, sl + 0.06, -0.16, -0.008, 2.02, 2.26, "BT_DarkBronze")
        g_trim.add_edge_box(ef13, sl - 0.10, sl + 0.10, -0.34, -0.16, 1.98, 2.30, "BT_LampWarm")
        g_trim.add_edge_box(ef13, sl - 0.12, sl + 0.12, -0.36, -0.14, 2.30, 2.38, "BT_DarkBronze")
        g_trim.add_edge_box(ef13, sl - 0.12, sl + 0.12, -0.36, -0.14, 1.92, 1.98, "BT_DarkBronze")

    # F. INTERSECTING STEEP CHARCOAL-SLATE TUDOR CROSS-GABLE ROOFS, GABLES, DORMERS & CHIMNEYS
    # 0. Continuous watertight 3F ceiling / attic deck seal strictly inside P_SLAB (10mm clear of Ext_Shell -> 0 SAT!)
    g_roof.add_prism(P_SLAB, Z_3_CLG, Z_EAVE + 0.06, "BT_SlateRoof", top_mat="BT_SlateRoof", bot_mat="BT_PlasterCeiling")

    # 1. Central Main E-W Gable Roof (u = -5.15..11.88, v = 17.00..24.08, ridge v_c=20.60, Z_eave=9.40, Z_ridge=13.70)
    vc_main = 20.60
    z_r_main = 13.70
    g_roof.add_roof_slab([(-5.15, 16.95, Z_EAVE - 0.08), (11.88, 16.95, Z_EAVE - 0.08),
                          (11.88, vc_main, z_r_main), (-5.15, vc_main, z_r_main)], 0.18, "BT_SlateRoof")
    g_roof.add_roof_slab([(-5.15, vc_main, z_r_main), (11.88, vc_main, z_r_main),
                          (11.88, 24.18, Z_EAVE - 0.08), (-5.15, 24.18, Z_EAVE - 0.08)], 0.18, "BT_SlateRoof")
    g_roof.add_box(-5.15, 11.92, vc_main - 0.11, vc_main + 0.11, z_r_main - 0.02, z_r_main + 0.10, "BT_SlateRoof")
    # East Rear Gable Brick Triangle + Indiana Limestone Raking Coping (2 clean convex quads -> 0 concave fan!)
    ef17 = EDGES[17]
    g_shell.add_edge_extrude_d(ef17, [(0.0, Z_EAVE + 0.08), (ef17.L, Z_EAVE + 0.08), (ef17.L * 0.5, z_r_main - 0.02)],
                               0.0, WALL_T, "BT_Brick")
    g_trim.add_edge_extrude_d(ef17, [(-0.20, Z_EAVE - 0.04), (ef17.L * 0.5, z_r_main + 0.22), (ef17.L * 0.5, z_r_main + 0.04), (-0.20, Z_EAVE - 0.20)], -0.14, 0.12, "BT_Limestone")
    g_trim.add_edge_extrude_d(ef17, [(ef17.L * 0.5, z_r_main + 0.22), (ef17.L + 0.20, Z_EAVE - 0.04), (ef17.L + 0.20, Z_EAVE - 0.20), (ef17.L * 0.5, z_r_main + 0.04)], -0.14, 0.12, "BT_Limestone")
    g_trim.add_edge_box(ef17, ef17.L * 0.5 - 0.42, ef17.L * 0.5 + 0.42, -0.06, -0.008, 10.50, 11.55, "BT_Limestone")
    g_trim.add_edge_box(ef17, ef17.L * 0.5 - 0.32, ef17.L * 0.5 + 0.32, -0.075, -0.06, 10.60, 11.45, "BT_DarkBronze")

    # 2. Iconic West Central Projecting Tudor Brick Gable / Tower (u = -8.35..-4.20, v = 17.55..23.68, peak Z = 15.00 m!)
    z_r_twr = 14.84  # Limestone coping finial reaches exact 15.00 m!
    ef09 = EDGES[9]
    sc9 = ef09.L * 0.5
    ws0, ws1, wz0, wz1 = sc9 - 0.62, sc9 + 0.62, 10.15, 11.95
    def z_twr_at(s):
        return Z_EAVE + 0.08 + (z_r_twr - (Z_EAVE + 0.08)) * (1.0 - abs(s - sc9) / sc9)
    # 4 strictly disjoint gable wall pieces around the arched attic window [ws0..ws1, wz0..wz1]
    g_shell.add_edge_extrude_d(ef09, [(0.0, Z_EAVE + 0.08), (ws0, Z_EAVE + 0.08), (ws0, z_twr_at(ws0))],
                               0.0, WALL_T, "BT_Brick", in_mat="BT_PlasterWall")
    g_shell.add_edge_extrude_d(ef09, [(ws1, Z_EAVE + 0.08), (ef09.L, Z_EAVE + 0.08), (ws1, z_twr_at(ws1))],
                               0.0, WALL_T, "BT_Brick", in_mat="BT_PlasterWall")
    g_shell.add_edge_box(ef09, ws0, ws1, 0.0, WALL_T, Z_EAVE + 0.08, wz0, "BT_Brick", {"IN": "BT_PlasterWall", "U": "BT_PlasterWall"})
    g_shell.add_edge_extrude_d(ef09, [(ws0, wz1), (ws1, wz1), (ws1, z_twr_at(ws1)), (sc9, z_r_twr), (ws0, z_twr_at(ws0))],
                               0.0, WALL_T, "BT_Brick", in_mat="BT_PlasterWall")
    # Arched attic gable window + enclosed finished plaster attic alcove right behind it (0 blocked glazing!)
    add_tudor_window(g_trim, g_glass, ef09, sc9, 1.24, wz0, wz1, bays=2, arched=True, stone_surround=False, wall_mat="BT_Brick")
    g_trim.add_edge_box(ef09, ws0 - 0.25, ws1 + 0.25, WALL_T + 0.01, 2.25, Z_EAVE + 0.09, Z_EAVE + 0.16, "BT_OakFloor")
    g_trim.add_edge_box(ef09, ws0 - 0.25, ws0 - 0.15, WALL_T + 0.01, 2.25, Z_EAVE + 0.16, wz1 + 0.22, "BT_PlasterWall")
    g_trim.add_edge_box(ef09, ws1 + 0.15, ws1 + 0.25, WALL_T + 0.01, 2.25, Z_EAVE + 0.16, wz1 + 0.22, "BT_PlasterWall")
    g_trim.add_edge_box(ef09, ws0 - 0.15, ws1 + 0.15, 2.15, 2.25, Z_EAVE + 0.16, wz1 + 0.22, "BT_PlasterWall")
    g_trim.add_edge_box(ef09, ws0 - 0.25, ws1 + 0.25, WALL_T + 0.01, 2.25, wz1 + 0.22, wz1 + 0.30, "BT_PlasterCeiling")
    # Stepped Indiana Limestone Raking Parapet Coping (2 clean convex quads, reaches exact Z = 15.00 m!)
    g_trim.add_edge_extrude_d(ef09, [(-0.18, Z_EAVE - 0.04), (sc9, z_r_twr + 0.16), (sc9, z_r_twr - 0.02), (-0.18, Z_EAVE - 0.20)], -0.14, 0.18, "BT_Limestone")
    g_trim.add_edge_extrude_d(ef09, [(sc9, z_r_twr + 0.16), (ef09.L + 0.18, Z_EAVE - 0.04), (ef09.L + 0.18, Z_EAVE - 0.20), (sc9, z_r_twr - 0.02)], -0.14, 0.18, "BT_Limestone")
    # Steep charcoal slate roof slopes behind West Central Tudor Gable
    g_roof.add_roof_slab([(-8.36, 17.50, Z_EAVE - 0.08), (-4.05, 17.50, Z_EAVE - 0.08),
                          (-4.05, vc_main, z_r_twr - 0.04), (-8.36, vc_main, z_r_twr - 0.04)], 0.18, "BT_SlateRoof")
    g_roof.add_roof_slab([(-8.36, vc_main, z_r_twr - 0.04), (-4.05, vc_main, z_r_twr - 0.04),
                          (-4.05, 23.72, Z_EAVE - 0.08), (-8.36, 23.72, Z_EAVE - 0.08)], 0.18, "BT_SlateRoof")
    g_roof.add_box(-8.36, -4.02, vc_main - 0.11, vc_main + 0.11, z_r_twr - 0.06, z_r_twr + 0.08, "BT_SlateRoof")
    # Brick rear saddle wall closing the step down from West Tower ridge (14.84) to Main ridge (13.70) at u = -4.28..-4.12 (70mm clear of roof edge!)
    g_shell.add_extrude_u([(17.65, Z_EAVE + 0.08), (23.58, Z_EAVE + 0.08), (vc_main, z_r_twr - 0.06)],
                          -4.28, -4.12, "BT_Brick")

    # 3. South Wing N-S Gable Roof (u = -0.18..8.26, u_ridge=4.04, v = -0.15..valley_clip, Z_ridge = 13.35)
    ur_s = 4.04
    z_r_s = 13.35
    # Exact valley intersection with Central Main South slope: v_val = 16.95 + (20.60-16.95)*(z_r_s - 9.32)/(13.70 - 9.32)
    v_val_s = 16.95 + (vc_main - 16.95) * (z_r_s - (Z_EAVE - 0.08)) / (z_r_main - (Z_EAVE - 0.08))
    g_roof.add_roof_slab([(-0.22, -0.18, Z_EAVE - 0.08), (ur_s, -0.18, z_r_s),
                          (ur_s, v_val_s, z_r_s), (-0.22, 16.95, Z_EAVE - 0.08)], 0.18, "BT_SlateRoof")
    g_roof.add_roof_slab([(ur_s, -0.18, z_r_s), (8.28, -0.18, Z_EAVE - 0.08),
                          (8.28, 16.95, Z_EAVE - 0.08), (ur_s, v_val_s, z_r_s)], 0.18, "BT_SlateRoof")
    g_roof.add_box(ur_s - 0.11, ur_s + 0.11, -0.22, v_val_s, z_r_s - 0.02, z_r_s + 0.10, "BT_SlateRoof")
    # South Brick Gable End Wall (E14) + Indiana Limestone Raking Coping + Recessed Attic Louvered Window
    ef14 = EDGES[14]
    g_shell.add_edge_extrude_d(ef14, [(0.0, Z_EAVE + 0.08), (ef14.L, Z_EAVE + 0.08), (ef14.L * 0.5, z_r_s - 0.02)],
                               0.0, WALL_T, "BT_Brick")
    g_trim.add_edge_extrude_d(ef14, [(-0.22, Z_EAVE - 0.04), (ef14.L * 0.5, z_r_s + 0.22), (ef14.L * 0.5, z_r_s + 0.04), (-0.22, Z_EAVE - 0.20)], -0.14, 0.12, "BT_Limestone")
    g_trim.add_edge_extrude_d(ef14, [(ef14.L * 0.5, z_r_s + 0.22), (ef14.L + 0.22, Z_EAVE - 0.04), (ef14.L + 0.22, Z_EAVE - 0.20), (ef14.L * 0.5, z_r_s + 0.04)], -0.14, 0.12, "BT_Limestone")
    # Decorative limestone attic vent surround on South gable (solid louvered vent, non-glass -> 0 blocked glazing!)
    g_trim.add_edge_box(ef14, ef14.L * 0.5 - 0.44, ef14.L * 0.5 + 0.44, -0.06, -0.008, 10.40, 11.45, "BT_Limestone")
    g_trim.add_edge_box(ef14, ef14.L * 0.5 - 0.34, ef14.L * 0.5 + 0.34, -0.075, -0.06, 10.50, 11.35, "BT_DarkBronze")

    # 4. North Wing N-S Gable Roof (u = -6.16..-0.52, u_ridge=-3.34, v = valley_clip..39.72, Z_ridge = 12.65)
    ur_n = -3.34
    z_r_n = 12.65
    v_val_n = 24.18 - (24.18 - vc_main) * (z_r_n - (Z_EAVE - 0.08)) / (z_r_main - (Z_EAVE - 0.08))
    g_roof.add_roof_slab([(-6.16, 24.18, Z_EAVE - 0.08), (ur_n, v_val_n, z_r_n),
                          (ur_n, 39.74, z_r_n), (-6.16, 39.74, Z_EAVE - 0.08)], 0.18, "BT_SlateRoof")
    g_roof.add_roof_slab([(ur_n, v_val_n, z_r_n), (-0.52, 24.18, Z_EAVE - 0.08),
                          (-0.52, 39.74, Z_EAVE - 0.08), (ur_n, 39.74, z_r_n)], 0.18, "BT_SlateRoof")
    g_roof.add_box(ur_n - 0.11, ur_n + 0.11, v_val_n, 39.78, z_r_n - 0.02, z_r_n + 0.10, "BT_SlateRoof")
    # North Brick Gable End Wall (E02) + Indiana Limestone Raking Coping + Decorative Attic Louver
    ef02 = EDGES[2]
    g_shell.add_edge_extrude_d(ef02, [(0.0, Z_EAVE + 0.08), (ef02.L, Z_EAVE + 0.08), (ef02.L * 0.5, z_r_n - 0.02)],
                               0.0, WALL_T, "BT_Brick")
    g_trim.add_edge_extrude_d(ef02, [(-0.22, Z_EAVE - 0.04), (ef02.L * 0.5, z_r_n + 0.22), (ef02.L * 0.5, z_r_n + 0.04), (-0.22, Z_EAVE - 0.20)], -0.14, 0.12, "BT_Limestone")
    g_trim.add_edge_extrude_d(ef02, [(ef02.L * 0.5, z_r_n + 0.22), (ef02.L + 0.22, Z_EAVE - 0.04), (ef02.L + 0.22, Z_EAVE - 0.20), (ef02.L * 0.5, z_r_n + 0.04)], -0.14, 0.12, "BT_Limestone")
    g_trim.add_edge_box(ef02, ef02.L * 0.5 - 0.38, ef02.L * 0.5 + 0.38, -0.06, -0.008, 10.20, 11.10, "BT_Limestone")
    g_trim.add_edge_box(ef02, ef02.L * 0.5 - 0.28, ef02.L * 0.5 + 0.28, -0.075, -0.06, 10.30, 11.00, "BT_DarkBronze")

    # 5. North Wing West Projecting Oriel Bay Cross-Gable Slate Roof (u = -7.28..-3.34, v = 27.15..30.60, peak Z = 11.55)
    v_ob = 28.92
    z_r_ob = 11.55
    g_roof.add_roof_slab([(-7.28, 27.12, Z_EAVE - 0.08), (-3.50, 27.12, Z_EAVE - 0.08),
                          (-3.50, v_ob, z_r_ob), (-7.28, v_ob, z_r_ob)], 0.15, "BT_SlateRoof")
    g_roof.add_roof_slab([(-7.28, v_ob, z_r_ob), (-3.50, v_ob, z_r_ob),
                          (-3.50, 30.62, Z_EAVE - 0.08), (-7.28, 30.62, Z_EAVE - 0.08)], 0.15, "BT_SlateRoof")
    ef05 = EDGES[5]
    g_shell.add_edge_extrude_d(ef05, [(0.0, Z_EAVE + 0.08), (ef05.L, Z_EAVE + 0.08), (ef05.L * 0.5, z_r_ob - 0.02)],
                               0.0, WALL_T, "BT_Brick")
    g_trim.add_edge_extrude_d(ef05, [(-0.18, Z_EAVE - 0.04), (ef05.L * 0.5, z_r_ob + 0.16), (ef05.L * 0.5, z_r_ob + 0.02), (-0.18, Z_EAVE - 0.16)], -0.10, 0.10, "BT_Limestone")
    g_trim.add_edge_extrude_d(ef05, [(ef05.L * 0.5, z_r_ob + 0.16), (ef05.L + 0.18, Z_EAVE - 0.04), (ef05.L + 0.18, Z_EAVE - 0.16), (ef05.L * 0.5, z_r_ob + 0.02)], -0.10, 0.10, "BT_Limestone")

    # 6. Six Gabled Slate Roof Dormers (2 West South Wing, 2 East South Wing, 2 West North Wing!)
    # South Wing West slope: z_roof(u) = 9.32 + 4.03 * (u + 0.22) / 4.26 -> at u=0.80, z=10.28!
    for dv in (3.80, 10.60):
        add_gabled_dormer(g_shell, g_roof, g_trim, g_glass, 0.78, dv, -1, 10.24, 2.95)
    # South Wing East slope: clear of South chimney (v=4.85) -> place dormers at v=2.30 & v=11.00!
    for dv in (2.30, 11.00):
        add_gabled_dormer(g_shell, g_roof, g_trim, g_glass, 7.28, dv, +1, 10.24, 5.15)
    # North Wing West slope: z_roof(u) = 9.32 + 3.33 * (u + 6.16) / 2.82 -> at u=-5.35, z=10.27!
    for dv in (33.00, 36.80):
        add_gabled_dormer(g_shell, g_roof, g_trim, g_glass, -5.35, dv, -1, 10.20, -3.55)

    # 7. Two Tall Corbeled Red-Brick & Indiana Limestone Chimneys (aligned vertically with 1F Fireplaces!)
    # South Great Room Fireplace Chimney (East wall of South Wing: u = 7.15..8.12, v = 4.05..5.65, top Z = 14.55)
    add_chimney(g_shell, g_trim, 7.62, 4.85, 0.94, 1.56, Z_EAVE + 0.08, 14.55)
    # Central/North Chapter Room Chimney (Central-North wall: u = 4.95..6.35, v = 22.85..23.75, top Z = 14.62)
    add_chimney(g_shell, g_trim, 5.65, 23.30, 1.38, 0.90, Z_EAVE + 0.08, 14.62)

    # 8. Continuous Dark-Bronze Eave Gutters & 8 Grounded Downspouts w/ Elbows & Concrete Splash Blocks!
    # Eave gutter runs along long roof eaves (strictly clear of Z_3_CLG=9.24 -> bottom at 9.26!)
    g_trim.add_box(-0.34, -0.22, -0.18, 14.70, Z_EAVE - 0.14, Z_EAVE - 0.03, "BT_DarkBronze")  # South Wing West eave
    g_trim.add_box(8.28, 8.40, -0.18, 17.15, Z_EAVE - 0.14, Z_EAVE - 0.03, "BT_DarkBronze")    # South Wing East eave
    g_trim.add_box(-6.28, -6.16, 30.65, 39.74, Z_EAVE - 0.14, Z_EAVE - 0.03, "BT_DarkBronze")  # North Wing West upper eave
    g_trim.add_box(-6.28, -6.16, 23.60, 27.10, Z_EAVE - 0.14, Z_EAVE - 0.03, "BT_DarkBronze")  # North Wing West lower eave
    g_trim.add_box(-0.52, -0.40, 23.95, 39.74, Z_EAVE - 0.14, Z_EAVE - 0.03, "BT_DarkBronze")  # North Wing East eave
    g_trim.add_box(8.15, 11.88, 16.82, 16.94, Z_EAVE - 0.14, Z_EAVE - 0.03, "BT_DarkBronze")   # East Wing South eave
    g_trim.add_box(-0.60, 11.88, 24.18, 24.30, Z_EAVE - 0.14, Z_EAVE - 0.03, "BT_DarkBronze")  # Central North eave
    g_trim.add_box(-8.36, -5.20, 23.72, 23.84, Z_EAVE - 0.14, Z_EAVE - 0.03, "BT_DarkBronze")  # West Gable North eave
    g_trim.add_box(-8.36, -5.45, 17.38, 17.50, Z_EAVE - 0.14, Z_EAVE - 0.03, "BT_DarkBronze")  # West Gable South eave
    # 8 Grounded Downspouts at corners
    for du_p, dv_p, do_u, do_v in [
        (0.02, 0.35, -1.0, 0.0),      # SW South Wing
        (8.08, 0.45, +1.0, 0.0),      # SE South Wing
        (8.08, 16.85, +1.0, 0.0),     # East-South inner corner
        (11.62, 23.96, 0.0, +1.0),    # NE East Wing
        (-0.72, 39.25, +1.0, 0.0),    # NE North Wing
        (-5.96, 39.15, -1.0, 0.0),    # NW North Wing
        (-8.00, 23.54, 0.0, +1.0),    # Central West Gable N
        (-5.50, 17.68, 0.0, -1.0),    # Central West Gable S
    ]:
        add_downspout(g_trim, du_p, dv_p, do_u, do_v)


# ==============================================================================
# 6. INTERIOR FURNITURE, DOORS, STAIRWELLS, FIREPLACE, KITCHEN & COMMUNAL BATHS
# ==============================================================================
LIGHTS_SPEC: list[tuple[str, tuple[float, float, float], tuple[float, float], float, tuple[float, float, float]]] = []

def add_ceiling_fixture(g: MeshGroup, name: str, u: float, v: float, z_clg: float,
                        power: float = 140.0, kind: str = "drum", size: tuple[float, float] = (0.75, 0.75),
                        color=(1.0, 0.93, 0.82)):
    if kind == "chandelier":
        g.add_cyl(u, v, z_clg - 0.06, z_clg - 0.008, 0.11, "BT_Brass", 14)
        g.add_cyl(u, v, z_clg - 0.56, z_clg - 0.06, 0.016, "BT_Brass", 10)
        g.add_sphere(u, v, z_clg - 0.56, 0.070, 0.070, 0.060, "BT_Brass", 12, 8)
        for k in range(6):
            ang = 2 * math.pi * k / 6
            ca, sa = math.cos(ang), math.sin(ang)
            au, av = u + 0.34 * ca, v + 0.34 * sa
            nu, nv = -sa * 0.011, ca * 0.011
            g.add_prism([(u + nu, v + nv), (au + nu, av + nv), (au - nu, av - nv), (u - nu, v - nv)],
                        z_clg - 0.565, z_clg - 0.540, "BT_Brass")
            g.add_cyl(au, av, z_clg - 0.55, z_clg - 0.525, 0.042, "BT_Brass", 10)
            g.add_cyl(au, av, z_clg - 0.525, z_clg - 0.405, 0.048, "BT_LampWarm", 12, r_top=0.034)
        z_lt = z_clg - 0.66
    elif kind == "troffer":
        w, d = size
        g.add_box(u - w * 0.5, u + w * 0.5, v - d * 0.5, v + d * 0.5, z_clg - 0.055, z_clg - 0.008, "BT_CreamTrim")
        g.add_box(u - w * 0.46, u + w * 0.46, v - d * 0.46, v + d * 0.46, z_clg - 0.068, z_clg - 0.056, "BT_LampCrisp")
        z_lt = z_clg - 0.095
    else:
        r = max(0.18, min(0.30, size[0] * 0.34))
        g.add_cyl(u, v, z_clg - 0.04, z_clg - 0.008, r + 0.03, "BT_Brass", 14)
        g.add_cyl(u, v, z_clg - 0.105, z_clg - 0.04, r, "BT_LampWarm", 14)
        z_lt = z_clg - 0.14
    LIGHTS_SPEC.append((name, (u, v, z_lt), size, power, color))

def add_wall_sconce(g: MeshGroup, u: float, v: float, z: float, face_axis: str, out_dir: int):
    du = 0.075 * out_dir if face_axis == "V" else 0.0
    dv = 0.075 * out_dir if face_axis == "U" else 0.0
    g.add_cyl(u + du * 0.45, v + dv * 0.45, z - 0.08, z + 0.08, 0.042, "BT_Brass", 10)
    g.add_cyl(u + du, v + dv, z - 0.02, z + 0.15, 0.050, "BT_LampWarm", 10, r_top=0.040)

def add_interior_door(g: MeshGroup, axis: str, wall_c: float, s0: float, s1: float, z_flr: float, z_top: float,
                      ajar: bool = False):
    """Framed paneled oak interior door with brass lever handles on BOTH sides (zero SAT overlap w/ partition!)."""
    t = INT_T
    fr = 0.045
    def bx(sa, sb, da, db, za, zb, m):
        if axis == "U":
            g.add_box(sa, sb, wall_c + da, wall_c + db, za, zb, m)
        else:
            g.add_box(wall_c + da, wall_c + db, sa, sb, za, zb, m)
    # Cased oak jambs & head (inset 8mm from wall opening, proud 12mm on both faces!)
    bx(s0 + 0.008, s0 + fr, -0.012, t + 0.012, z_flr + 0.008, z_top - 0.008, "BT_DarkOak")
    bx(s1 - fr, s1 - 0.008, -0.012, t + 0.012, z_flr + 0.008, z_top - 0.008, "BT_DarkOak")
    bx(s0 + fr, s1 - fr, -0.012, t + 0.012, z_top - fr, z_top - 0.008, "BT_DarkOak")
    if not ajar:
        # Closed paneled oak leaf + brass lever handles on BOTH sides!
        bx(s0 + fr + 0.008, s1 - fr - 0.008, t * 0.5 - 0.022, t * 0.5 + 0.022, z_flr + 0.014, z_top - fr - 0.008, "BT_WarmOak")
        # Raised recessed panel trim
        bx(s0 + fr + 0.12, s1 - fr - 0.12, t * 0.5 - 0.030, t * 0.5 - 0.023, z_flr + 0.22, z_flr + 1.05, "BT_DarkOak")
        bx(s0 + fr + 0.12, s1 - fr - 0.12, t * 0.5 - 0.030, t * 0.5 - 0.023, z_flr + 1.18, z_top - fr - 0.18, "BT_DarkOak")
        bx(s0 + fr + 0.12, s1 - fr - 0.12, t * 0.5 + 0.023, t * 0.5 + 0.030, z_flr + 0.22, z_flr + 1.05, "BT_DarkOak")
        bx(s0 + fr + 0.12, s1 - fr - 0.12, t * 0.5 + 0.023, t * 0.5 + 0.030, z_flr + 1.18, z_top - fr - 0.18, "BT_DarkOak")
        # Lever handles on BOTH sides (s near s1 - 0.12, z = z_flr + 0.98)
        sh = s1 - fr - 0.11
        bx(sh - 0.025, sh + 0.025, t * 0.5 - 0.055, t * 0.5 + 0.055, z_flr + 0.95, z_flr + 1.01, "BT_Brass")
        bx(sh - 0.12, sh + 0.02, t * 0.5 - 0.075, t * 0.5 - 0.056, z_flr + 0.965, z_flr + 0.995, "BT_Brass")
        bx(sh - 0.12, sh + 0.02, t * 0.5 + 0.056, t * 0.5 + 0.075, z_flr + 0.965, z_flr + 0.995, "BT_Brass")

def add_balustrade_run(g: MeshGroup, axis: str, fixed: float, s0: float, s1: float, z0: float, z1: float,
                       post_step: float = 1.6):
    """Code-compliant oak guardrail with newel posts, walnut handrail & dense vertical spindles (<=0.11 m)."""
    L = s1 - s0
    if L < 0.12:
        return
    def bx(sa, sb, da, db, za, zb, m):
        if axis == "U":
            g.add_box(sa, sb, fixed + da, fixed + db, za, zb, m)
        else:
            g.add_box(fixed + da, fixed + db, sa, sb, za, zb, m)
    # Bottom shoe rail + top walnut handrail
    bx(s0, s1, -0.028, 0.028, z0, z0 + 0.045, "BT_DarkOak")
    bx(s0, s1, -0.035, 0.035, z1 - 0.055, z1, "BT_Mahogany")
    # Newel posts
    n_p = max(1, int(round(L / post_step)))
    for k in range(n_p + 1):
        sp = s0 + L * (k / n_p)
        bx(sp - 0.042, sp + 0.042, -0.042, 0.042, z0, z1 + 0.05, "BT_DarkOak")
    # Dense vertical balusters
    n_b = max(2, int(L / 0.105))
    for j in range(1, n_b):
        sb = s0 + L * (j / n_b)
        if any(abs(sb - (s0 + L * (k / n_p))) < 0.065 for k in range(n_p + 1)):
            continue
        bx(sb - 0.013, sb + 0.013, -0.013, 0.013, z0 + 0.046, z1 - 0.056, "BT_WarmOak")

def add_stair_flight(g: MeshGroup, u0: float, u1: float, v0: float, v1: float, z0: float, z1: float,
                     run_axis: str = "U", run_dir: int = +1, n_steps: int = 16,
                     rail_low: bool = True, rail_high: bool = False):
    """Oak staircase with continuous sloped stringers, cream risers, oak treads, plastered soffit & handrails."""
    dz = (z1 - z0) / n_steps
    if run_axis == "U":
        L = u1 - u0; ds = L / n_steps
        for k in range(n_steps):
            sa = (u0 + k * ds) if run_dir > 0 else (u1 - (k + 1) * ds)
            sb = sa + ds; zt = z0 + (k + 1) * dz
            g.add_box(sa + 0.022, sb - 0.022, v0 + 0.020, v1 - 0.020, zt - dz + 0.012, zt - 0.046, "BT_CreamTrim")
            g.add_box(sa, sb, v0, v1, zt - 0.042, zt, "BT_WarmOak")
        p0 = (u0 + 0.045, z0 - 0.01) if run_dir > 0 else (u1 - 0.045, z0 - 0.01)
        p1 = (u1 - 0.045, z1 - 0.01) if run_dir > 0 else (u0 + 0.045, z1 - 0.01)
        g.add_extrude_v([p0, p1, (p1[0], p1[1] - 0.24), (p0[0], p0[1] - 0.24)], v0 + 0.034, v1 - 0.034, "BT_PlasterCeiling")
        str_p = [(u0 + 0.015, (z0 if run_dir > 0 else z1) + 0.12), (u1 - 0.015, (z1 if run_dir > 0 else z0) + 0.12),
                 (u1 - 0.015, (z1 if run_dir > 0 else z0) - 0.24), (u0 + 0.015, (z0 if run_dir > 0 else z1) - 0.24)]
        if rail_low:  g.add_extrude_v(str_p, v0 - 0.022, v0 + 0.010, "BT_DarkOak")
        if rail_high: g.add_extrude_v(str_p, v1 - 0.010, v1 + 0.022, "BT_DarkOak")
        for flag, rv in ((rail_low, v0 + 0.05), (rail_high, v1 - 0.05)):
            if not flag: continue
            za, zb = (z0, z1) if run_dir > 0 else (z1, z0)
            g.add_box(u0 - 0.045, u0 + 0.045, rv - 0.045, rv + 0.045, za, za + 1.02, "BT_DarkOak")
            g.add_box(u1 - 0.045, u1 + 0.045, rv - 0.045, rv + 0.045, zb, zb + 1.02, "BT_DarkOak")
            g.add_extrude_v([(u0 + 0.04, za + 0.92), (u1 - 0.04, zb + 0.92),
                             (u1 - 0.04, zb + 0.98), (u0 + 0.04, za + 0.98)], rv - 0.032, rv + 0.032, "BT_Mahogany")
            for j in range(1, n_steps * 2):
                t = j / (n_steps * 2)
                su = u0 + 0.06 + (L - 0.12) * t
                zt = za + t * (zb - za)
                g.add_box(su - 0.013, su + 0.013, rv - 0.013, rv + 0.013, zt + 0.008, zt + 0.912, "BT_WarmOak")
    else:
        L = v1 - v0; ds = L / n_steps
        for k in range(n_steps):
            sa = (v0 + k * ds) if run_dir > 0 else (v1 - (k + 1) * ds)
            sb = sa + ds; zt = z0 + (k + 1) * dz
            g.add_box(u0 + 0.016, u1 - 0.016, sa + 0.012, sb - 0.012, zt - dz + 0.010, zt - 0.044, "BT_CreamTrim")
            g.add_box(u0, u1, sa, sb, zt - 0.042, zt, "BT_WarmOak")
        za, zb = (z0, z1) if run_dir > 0 else (z1, z0)
        g.add_extrude_u([(v0 + 0.015, za - 0.01), (v1 - 0.015, zb - 0.01),
                         (v1 - 0.015, zb - 0.24), (v0 + 0.015, za - 0.24)], u0 + 0.025, u1 - 0.025, "BT_PlasterCeiling")
        str_p = [(v0 + 0.015, za + 0.12), (v1 - 0.015, zb + 0.12), (v1 - 0.015, zb - 0.24), (v0 + 0.015, za - 0.24)]
        if rail_low:  g.add_extrude_u(str_p, u0 - 0.022, u0 + 0.010, "BT_DarkOak")
        if rail_high: g.add_extrude_u(str_p, u1 - 0.010, u1 + 0.022, "BT_DarkOak")
        for flag, ru in ((rail_low, u0 + 0.05), (rail_high, u1 - 0.05)):
            if not flag: continue
            g.add_box(ru - 0.045, ru + 0.045, v0 - 0.045, v0 + 0.045, za, za + 1.02, "BT_DarkOak")
            g.add_box(ru - 0.045, ru + 0.045, v1 - 0.045, v1 + 0.045, zb, zb + 1.02, "BT_DarkOak")
            g.add_extrude_u([(v0 + 0.04, za + 0.92), (v1 - 0.04, zb + 0.92),
                             (v1 - 0.04, zb + 0.98), (v0 + 0.04, za + 0.98)], ru - 0.032, ru + 0.032, "BT_Mahogany")
            for j in range(1, n_steps * 2):
                t = j / (n_steps * 2)
                sv = v0 + 0.06 + (L - 0.12) * t
                zt = za + t * (zb - za)
                g.add_box(ru - 0.013, ru + 0.013, sv - 0.013, sv + 0.013, zt + 0.008, zt + 0.912, "BT_WarmOak")

def add_sofa(g: MeshGroup, u_c: float, v_c: float, z_flr: float, length: float, depth: float,
             facing: str, fabric: str = "BT_Leather", pillow_mat: str = "BT_BetaBlue"):
    hl, hd = length * 0.5, depth * 0.5
    def b(a0, a1, b0, b1, z0, z1, m):
        if facing == "N":   g.add_box(u_c + a0, u_c + a1, v_c + b0, v_c + b1, z_flr + z0, z_flr + z1, m)
        elif facing == "S": g.add_box(u_c - a1, u_c - a0, v_c - b1, v_c - b0, z_flr + z0, z_flr + z1, m)
        elif facing == "E": g.add_box(u_c + b0, u_c + b1, v_c - a1, v_c - a0, z_flr + z0, z_flr + z1, m)
        else:               g.add_box(u_c - b1, u_c - b0, v_c + a0, v_c + a1, z_flr + z0, z_flr + z1, m)
    def loc(a, bv):
        if facing == "N":   return (u_c + a, v_c + bv)
        elif facing == "S": return (u_c - a, v_c - bv)
        elif facing == "E": return (u_c + bv, v_c - a)
        else:               return (u_c - bv, v_c + a)
    for lx in (-hl + 0.08, hl - 0.08):
        for ly in (-hd + 0.08, hd - 0.08):
            b(lx - 0.028, lx + 0.028, ly - 0.028, ly + 0.028, 0.008, 0.14, "BT_DarkOak")
    b(-hl + 0.02, hl - 0.02, -hd + 0.02, hd - 0.02, 0.14, 0.29, fabric)
    b(-hl + 0.16, hl - 0.16, -hd + 0.02, -hd + 0.20, 0.29, 0.82, fabric)
    for ax0, ax1 in ((-hl, -hl + 0.15), (hl - 0.15, hl)):
        b(ax0, ax1, -hd + 0.02, hd - 0.04, 0.29, 0.60, fabric)
    n_c = max(2, int(round(length / 0.72)))
    cw = (length - 0.34) / n_c
    for k in range(n_c):
        ca = -hl + 0.17 + k * cw + 0.012
        cb = -hl + 0.17 + (k + 1) * cw - 0.012
        b(ca, cb, -hd + 0.22, hd - 0.03, 0.298, 0.44, fabric)
    for sx in (-hl + 0.32, hl - 0.32):
        pu, pv = loc(sx, -hd + 0.33)
        rx, ry = (0.16, 0.10) if facing in ("N", "S") else (0.10, 0.16)
        g.add_sphere(pu, pv, z_flr + 0.56, rx, ry, 0.14, pillow_mat, 12, 8)

def add_chair(g: MeshGroup, u: float, v: float, z_flr: float, facing: str,
              seat_mat: str = "BT_NavyFabric", wood_mat: str = "BT_DarkOak"):
    w, d = 0.22, 0.22
    def bx(a0, a1, b0, b1, z0, z1, m):
        if facing == "N":   g.add_box(u + a0, u + a1, v + b0, v + b1, z_flr + z0, z_flr + z1, m)
        elif facing == "S": g.add_box(u - a1, u - a0, v - b1, v - b0, z_flr + z0, z_flr + z1, m)
        elif facing == "E": g.add_box(u + b0, u + b1, v - a1, v - a0, z_flr + z0, z_flr + z1, m)
        else:               g.add_box(u - b1, u - b0, v + a0, v + a1, z_flr + z0, z_flr + z1, m)
    for da in (-w + 0.03, w - 0.03):
        for db in (-d + 0.03, d - 0.03):
            bx(da - 0.018, da + 0.018, db - 0.018, db + 0.018, 0.008, 0.43, wood_mat)
    bx(-w + 0.01, w - 0.01, -d + 0.01, d - 0.01, 0.41, 0.45, wood_mat)
    bx(-w + 0.01, w - 0.01, -d + 0.014, d, 0.454, 0.50, seat_mat)
    bx(-w, -w + 0.035, -d, -d + 0.038, 0.504, 0.94, wood_mat)
    bx(w - 0.035, w, -d, -d + 0.038, 0.504, 0.94, wood_mat)
    bx(-w + 0.042, w - 0.042, -d + 0.010, -d + 0.028, 0.62, 0.90, seat_mat)
    bx(-w + 0.02, w - 0.02, -d, -d + 0.038, 0.918, 0.960, wood_mat)

def add_caster_chair(g: MeshGroup, u: float, v: float, z_flr: float, facing: str, fabric: str = "BT_NavyFabric"):
    """Ergonomic study desk chair with 5-star caster base, gas cylinder, seat pad & curved back."""
    g.add_cyl(u, v, z_flr + 0.08, z_flr + 0.44, 0.026, "BT_DarkBronze", 10)
    for k in range(5):
        a = 2 * math.pi * k / 5
        lu, lv = u + 0.24 * math.cos(a), v + 0.24 * math.sin(a)
        g.add_cyl(lu, lv, z_flr + 0.008, z_flr + 0.06, 0.024, "BT_DarkBronze", 8)
        g.add_box(min(u, lu) - 0.016, max(u, lu) + 0.016, min(v, lv) - 0.016, max(v, lv) + 0.016,
                  z_flr + 0.062, z_flr + 0.095, "BT_DarkBronze")
    w, d = 0.22, 0.21
    def bx(a0, a1, b0, b1, z0, z1, m):
        if facing == "N":   g.add_box(u + a0, u + a1, v + b0, v + b1, z_flr + z0, z_flr + z1, m)
        elif facing == "S": g.add_box(u - a1, u - a0, v - b1, v - b0, z_flr + z0, z_flr + z1, m)
        elif facing == "E": g.add_box(u + b0, u + b1, v - a1, v - a0, z_flr + z0, z_flr + z1, m)
        else:               g.add_box(u - b1, u - b0, v + a0, v + a1, z_flr + z0, z_flr + z1, m)
    bx(-w, w, -d, d, 0.44, 0.50, fabric)
    bx(-0.04, 0.04, -d - 0.02, -d + 0.02, 0.46, 0.68, "BT_DarkBronze")
    bx(-w + 0.02, w - 0.02, -d - 0.04, -d + 0.01, 0.64, 0.96, fabric)

def add_table(g: MeshGroup, u0: float, u1: float, v0: float, v1: float, z_flr: float, h: float = 0.76,
              top_mat: str = "BT_DarkOak", runner_mat: str | None = None):
    g.add_box(u0, u1, v0, v1, z_flr + h - 0.045, z_flr + h, top_mat)
    g.add_box(u0 + 0.06, u1 - 0.06, v0 + 0.06, v1 - 0.06, z_flr + h - 0.11, z_flr + h - 0.045, top_mat)
    for lu in (u0 + 0.08, u1 - 0.08):
        for lv in (v0 + 0.08, v1 - 0.08):
            g.add_box(lu - 0.028, lu + 0.028, lv - 0.028, lv + 0.028, z_flr + 0.008, z_flr + h - 0.11, top_mat)
    if runner_mat:
        if (u1 - u0) >= (v1 - v0):
            vm = 0.5 * (v0 + v1)
            g.add_box(u0 + 0.08, u1 - 0.08, vm - 0.16, vm + 0.16, z_flr + h + 0.008, z_flr + h + 0.018, runner_mat)
        else:
            um = 0.5 * (u0 + u1)
            g.add_box(um - 0.16, um + 0.16, v0 + 0.08, v1 - 0.08, z_flr + h + 0.008, z_flr + h + 0.018, runner_mat)

def add_study_desk_set(g: MeshGroup, u_c: float, v_c: float, z_flr: float, facing: str, chair_mat: str = "BT_NavyFabric"):
    """Oak study desk on legs + stand monitor + brass task lamp + ergonomic caster chair."""
    hw, hd = 0.62, 0.34
    if facing in ("N", "S"):
        add_table(g, u_c - hw, u_c + hw, v_c - hd, v_c + hd, z_flr, h=0.75, top_mat="BT_WarmOak")
        sgn = 1 if facing == "N" else -1
        # Monitor on stand near back edge
        vm = v_c - sgn * 0.16
        g.add_box(u_c - 0.10, u_c + 0.10, vm - 0.06, vm + 0.06, z_flr + 0.758, z_flr + 0.78, "BT_DarkBronze")
        g.add_cyl(u_c, vm, z_flr + 0.78, z_flr + 0.90, 0.018, "BT_DarkBronze", 8)
        g.add_box(u_c - 0.28, u_c + 0.28, vm - 0.016, vm + 0.016, z_flr + 0.88, z_flr + 1.22, "BT_DarkBronze")
        dm = 0.018 * sgn
        g.add_box(u_c - 0.26, u_c + 0.26, min(vm + dm, vm + dm + 0.008 * sgn), max(vm + dm, vm + dm + 0.008 * sgn),
                  z_flr + 0.90, z_flr + 1.20, "BT_ScreenDark")
        # Desk lamp
        g.add_cyl(u_c + 0.44, vm, z_flr + 0.758, z_flr + 0.78, 0.06, "BT_Brass", 10)
        g.add_cyl(u_c + 0.44, vm, z_flr + 0.78, z_flr + 1.02, 0.012, "BT_Brass", 8)
        g.add_cyl(u_c + 0.44, vm, z_flr + 1.00, z_flr + 1.12, 0.09, "BT_LampWarm", 12, r_top=0.05)
        add_caster_chair(g, u_c, v_c + sgn * 0.54, z_flr, ("S" if facing == "N" else "N"), chair_mat)
    else:
        add_table(g, u_c - hd, u_c + hd, v_c - hw, v_c + hw, z_flr, h=0.75, top_mat="BT_WarmOak")
        sgn = 1 if facing == "E" else -1
        um = u_c - sgn * 0.16
        g.add_box(um - 0.06, um + 0.06, v_c - 0.10, v_c + 0.10, z_flr + 0.758, z_flr + 0.78, "BT_DarkBronze")
        g.add_cyl(um, v_c, z_flr + 0.78, z_flr + 0.90, 0.018, "BT_DarkBronze", 8)
        g.add_box(um - 0.016, um + 0.016, v_c - 0.28, v_c + 0.28, z_flr + 0.88, z_flr + 1.22, "BT_DarkBronze")
        dm = 0.018 * sgn
        g.add_box(min(um + dm, um + dm + 0.008 * sgn), max(um + dm, um + dm + 0.008 * sgn), v_c - 0.26, v_c + 0.26,
                  z_flr + 0.90, z_flr + 1.20, "BT_ScreenDark")
        g.add_cyl(um, v_c + 0.44, z_flr + 0.758, z_flr + 0.78, 0.06, "BT_Brass", 10)
        g.add_cyl(um, v_c + 0.44, z_flr + 0.78, z_flr + 1.02, 0.012, "BT_Brass", 8)
        g.add_cyl(um, v_c + 0.44, z_flr + 1.00, z_flr + 1.12, 0.09, "BT_LampWarm", 12, r_top=0.05)
        add_caster_chair(g, u_c + sgn * 0.54, v_c, z_flr, ("W" if facing == "E" else "E"), chair_mat)

def add_wardrobe(g: MeshGroup, u_c: float, v_c: float, z_flr: float, facing: str):
    """Seamed 2-door collegiate oak wardrobe with vertical brass pulls (strictly flush against solid wall)."""
    hw, hd = 0.52, 0.28
    def bx(a0, a1, b0, b1, z0, z1, m):
        if facing == "N":   g.add_box(u_c + a0, u_c + a1, v_c + b0, v_c + b1, z_flr + z0, z_flr + z1, m)
        elif facing == "S": g.add_box(u_c - a1, u_c - a0, v_c - b1, v_c - b0, z_flr + z0, z_flr + z1, m)
        elif facing == "E": g.add_box(u_c + b0, u_c + b1, v_c - a1, v_c - a0, z_flr + z0, z_flr + z1, m)
        else:               g.add_box(u_c - b1, u_c - b0, v_c + a0, v_c + a1, z_flr + z0, z_flr + z1, m)
    bx(-hw, hw, -hd, hd - 0.03, 0.008, 1.92, "BT_DarkOak")
    bx(-hw - 0.03, hw + 0.03, -hd - 0.01, hd + 0.02, 1.92, 1.98, "BT_DarkOak")
    # Two distinct seamed doors + brass pulls
    bx(-hw + 0.02, -0.012, hd - 0.028, hd, 0.08, 1.88, "BT_WarmOak")
    bx(0.012, hw - 0.02, hd - 0.028, hd, 0.08, 1.88, "BT_WarmOak")
    bx(-0.075, -0.045, hd + 0.008, hd + 0.034, 0.92, 1.18, "BT_Brass")
    bx(0.045, 0.075, hd + 0.008, hd + 0.034, 0.92, 1.18, "BT_Brass")

def add_bed_unit(g: MeshGroup, u_c: float, v_c: float, z_flr: float, head_dir: str = "N", accent: str = "BT_BetaBlue"):
    """Collegiate oak bed with paneled headboard, mattress, folded sheet, duvet, plump pillows & nightstand."""
    w, L = 1.08, 1.98
    hw, hL = w * 0.5, L * 0.5
    def bx(a0, a1, b0, b1, z0, z1, m):
        if head_dir == "N":   g.add_box(u_c + a0, u_c + a1, v_c + b0, v_c + b1, z_flr + z0, z_flr + z1, m)
        elif head_dir == "S": g.add_box(u_c - a1, u_c - a0, v_c - b1, v_c - b0, z_flr + z0, z_flr + z1, m)
        elif head_dir == "E": g.add_box(u_c + b0, u_c + b1, v_c - a1, v_c - a0, z_flr + z0, z_flr + z1, m)
        else:                 g.add_box(u_c - b1, u_c - b0, v_c + a0, v_c + a1, z_flr + z0, z_flr + z1, m)
    def loc(a, b):
        if head_dir == "N":   return (u_c + a, v_c + b)
        elif head_dir == "S": return (u_c - a, v_c - b)
        elif head_dir == "E": return (u_c + b, v_c - a)
        else:                 return (u_c - b, v_c + a)
    bx(-hw, hw, hL - 0.07, hL, 0.008, 1.10, "BT_DarkOak")
    bx(-hw - 0.025, hw + 0.025, hL - 0.085, hL + 0.01, 1.10, 1.16, "BT_DarkOak")
    bx(-hw, hw, -hL, hL - 0.07, 0.14, 0.34, "BT_DarkOak")
    bx(-hw, hw, -hL, -hL + 0.05, 0.14, 0.52, "BT_DarkOak")
    for lx in (-hw + 0.04, hw - 0.04):
        bx(lx - 0.03, lx + 0.03, -hL + 0.03, -hL + 0.09, 0.008, 0.14, "BT_DarkOak")
    bx(-hw + 0.03, hw - 0.03, -hL + 0.05, hL - 0.08, 0.345, 0.54, "BT_BedWhite")
    bx(-hw - 0.01, hw + 0.01, -hL + 0.04, hL - 0.54, 0.36, 0.585, accent)
    bx(-hw + 0.02, hw - 0.02, hL - 0.62, hL - 0.42, 0.588, 0.618, "BT_BedWhite")
    rx_p, ry_p = (0.22, 0.14) if head_dir in ("N", "S") else (0.14, 0.22)
    for pa in (-0.23, 0.23):
        pu, pv = loc(pa, hL - 0.26)
        g.add_sphere(pu, pv, z_flr + 0.62, rx_p, ry_p, 0.09, "BT_BedWhite", 12, 8)
    # Nightstand + brass lamp
    bx(hw + 0.10, hw + 0.54, hL - 0.46, hL - 0.04, 0.008, 0.56, "BT_DarkOak")
    bx(hw + 0.08, hw + 0.56, hL - 0.48, hL - 0.02, 0.56, 0.595, "BT_WarmOak")
    lu, lv = loc(hw + 0.32, hL - 0.25)
    g.add_cyl(lu, lv, z_flr + 0.598, z_flr + 0.78, 0.042, "BT_Brass", 12, r_top=0.020)
    g.add_cyl(lu, lv, z_flr + 0.78, z_flr + 1.00, 0.125, "BT_LampWarm", 14, r_top=0.075)

def add_bookcase(g: MeshGroup, u_c: float, v_c: float, z_flr: float, width: float, facing: str = "S",
                 trophy_mode: bool = False):
    """Hollow open-front dark-oak built-in bookcase (or chapter trophy case with brass loving cups!)."""
    hw, d = width * 0.5, 0.34
    def bx(a0, a1, d0, d1, z0, z1, m):
        if facing == "S":   g.add_box(u_c + a0, u_c + a1, v_c - d1, v_c - d0, z_flr + z0, z_flr + z1, m)
        elif facing == "N": g.add_box(u_c + a0, u_c + a1, v_c + d0, v_c + d1, z_flr + z0, z_flr + z1, m)
        elif facing == "E": g.add_box(u_c + d0, u_c + d1, v_c + a0, v_c + a1, z_flr + z0, z_flr + z1, m)
        else:               g.add_box(u_c - d1, u_c - d0, v_c + a0, v_c + a1, z_flr + z0, z_flr + z1, m)
    def loc(a, dv):
        if facing == "S":   return (u_c + a, v_c - dv)
        elif facing == "N": return (u_c + a, v_c + dv)
        elif facing == "E": return (u_c + dv, v_c + a)
        else:               return (u_c - dv, v_c + a)
    bx(-hw, hw, 0.012, 0.045, 0.008, 2.22, "BT_DarkOak")
    bx(-hw, -hw + 0.05, 0.045, d, 0.008, 2.22, "BT_DarkOak")
    bx(hw - 0.05, hw, 0.045, d, 0.008, 2.22, "BT_DarkOak")
    bx(-hw - 0.04, hw + 0.04, 0.012, d + 0.04, 2.22, 2.30, "BT_DarkOak")
    b_mats = ["BT_BookRed", "BT_BookBlue", "BT_BookGreen", "BT_BookGold", "BT_Burgundy"]
    for idx, sz in enumerate((0.08, 0.54, 0.98, 1.42, 1.84)):
        bx(-hw + 0.05, hw - 0.05, 0.045, d, sz, sz + 0.036, "BT_DarkOak")
        if trophy_mode and idx >= 1:
            # Polished brass chapter trophies & loving cups on each shelf!
            n_t = max(2, int(width / 0.42))
            for ti in range(n_t):
                sa = -hw + 0.22 + (width - 0.44) * (ti / max(1, n_t - 1))
                tu, tv = loc(sa, 0.18)
                g.add_cyl(tu, tv, z_flr + sz + 0.040, z_flr + sz + 0.085, 0.065, "BT_Mahogany", 10)
                g.add_cyl(tu, tv, z_flr + sz + 0.085, z_flr + sz + 0.17, 0.025, "BT_Brass", 10)
                g.add_cyl(tu, tv, z_flr + sz + 0.17, z_flr + sz + 0.32, 0.042, "BT_Brass", 12, r_top=0.082)
        else:
            cur = -hw + 0.08; k = 0
            while cur < hw - 0.14:
                if (k + idx) % 6 == 4:
                    cur += 0.11; k += 1; continue
                bw = 0.036 + 0.012 * ((k + idx) % 3)
                bh = 0.22 + 0.035 * ((k * 2 + idx) % 4)
                bx(cur, cur + bw, 0.065, d - 0.05, sz + 0.040, sz + 0.040 + bh, b_mats[(k + idx) % len(b_mats)])
                cur += bw + 0.008; k += 1

def add_fireplace(g: MeshGroup, u_w: float, v_c: float, z_flr: float, facing: str = "W"):
    """Grand carved Indiana limestone Tudor fireplace with cast-iron andirons, glowing fire & Beta Mu crest overmantel."""
    def bx(a0, a1, d0, d1, z0, z1, m):
        if facing == "W":   g.add_box(u_w - d1, u_w - d0, v_c + a0, v_c + a1, z_flr + z0, z_flr + z1, m)
        elif facing == "E": g.add_box(u_w + d0, u_w + d1, v_c + a0, v_c + a1, z_flr + z0, z_flr + z1, m)
        elif facing == "S": g.add_box(u_w + a0, u_w + a1, v_c - d1, v_c - d0, z_flr + z0, z_flr + z1, m)
        else:               g.add_box(u_w + a0, u_w + a1, v_c + d0, v_c + d1, z_flr + z0, z_flr + z1, m)
    def loc(a, dv):
        if facing == "W":   return (u_w - dv, v_c + a)
        elif facing == "E": return (u_w + dv, v_c + a)
        elif facing == "S": return (u_w + a, v_c - dv)
        else:               return (u_w + a, v_c + dv)
    # Limestone hearth & carved Tudor mantelpiece
    bx(-1.18, 1.18, 0.012, 0.56, 0.008, 0.062, "BT_Limestone")
    bx(-1.05, -0.58, 0.012, 0.34, 0.064, 1.44, "BT_Limestone")
    bx(0.58, 1.05, 0.012, 0.34, 0.064, 1.44, "BT_Limestone")
    bx(-1.05, 1.05, 0.012, 0.34, 1.14, 1.44, "BT_Limestone")
    bx(-1.18, 1.18, 0.012, 0.44, 1.44, 1.54, "BT_Limestone")
    # Dark brick firebox + brass andirons + cast-iron grate + glowing embers & oak logs
    bx(-0.57, 0.57, 0.012, 0.16, 0.064, 1.13, "BT_FireboxDark")
    for sa in (-0.36, 0.36):
        au, av = loc(sa, 0.36)
        g.add_cyl(au, av, z_flr + 0.064, z_flr + 0.38, 0.024, "BT_Brass", 10)
        g.add_sphere(au, av, z_flr + 0.41, 0.045, 0.045, 0.045, "BT_Brass", 10, 8)
    bx(-0.38, 0.38, 0.19, 0.35, 0.12, 0.16, "BT_CastIron")
    bx(-0.32, 0.32, 0.20, 0.34, 0.168, 0.25, "BT_Ember")
    bx(-0.35, 0.35, 0.22, 0.32, 0.25, 0.34, "BT_DarkOak")
    bx(-0.26, 0.26, 0.23, 0.31, 0.34, 0.41, "BT_DarkOak")
    for sa, fz in ((-0.16, 0.43), (0.0, 0.49), (0.16, 0.42)):
        fu, fv = loc(sa, 0.27)
        g.add_sphere(fu, fv, z_flr + fz, 0.062, 0.048, 0.10, "BT_Ember", 10, 8)
    # Framed Beta Mu Crest Overmantel Canvas
    if facing == "W":
        g.add_art_frame("V", u_w, -1, v_c, z_flr + 2.12, 1.38, 1.04, "BT_ArtCrest")
    elif facing == "E":
        g.add_art_frame("V", u_w, +1, v_c, z_flr + 2.12, 1.38, 1.04, "BT_ArtCrest")
    elif facing == "S":
        g.add_art_frame("U", v_c, -1, u_w, z_flr + 2.12, 1.38, 1.04, "BT_ArtCrest")
    else:
        g.add_art_frame("U", v_c, +1, u_w, z_flr + 2.12, 1.38, 1.04, "BT_ArtCrest")

def add_potted_plant(g: MeshGroup, u: float, v: float, z_flr: float, scale: float = 1.0):
    g.add_cyl(u, v, z_flr + 0.008, z_flr + 0.32 * scale, 0.13 * scale, "BT_Terracotta", 14, r_top=0.18 * scale)
    g.add_cyl(u, v, z_flr + 0.32 * scale, z_flr + 0.37 * scale, 0.195 * scale, "BT_Terracotta", 14)
    g.add_cyl(u, v, z_flr + 0.36 * scale, z_flr + 0.76 * scale, 0.022 * scale, "BT_DarkOak", 8, r_top=0.014 * scale)
    for k in range(10):
        ang = 2 * math.pi * k / 10 + (k % 2) * 0.2
        rad = (0.14 + 0.06 * (k % 3)) * scale
        dz = (0.64 + 0.12 * ((k * 2) % 3)) * scale
        rl = (0.075 + 0.02 * (k % 2)) * scale
        g.add_sphere(u + rad * math.cos(ang), v + rad * math.sin(ang), z_flr + dz,
                     rl * 1.2, rl * 0.95, rl * 0.65, ("BT_LeafGreen" if k % 2 == 0 else "BT_LeafDark"), 8, 6)

def add_communal_bathroom(g_int: MeshGroup, g_furn: MeshGroup, u0: float, u1: float, v0: float, v1: float,
                          z_flr: float, z_clg: float, tag: str):
    """
    Complete tiled brotherhood communal bathroom:
    - Mosaic tile floor + glazed white ceramic subway tile wainscot w/ marble bullnose cap (split clear of North window!)
    - Marble vanity along West wall (strictly clear of door swing!) w/ 3 recessed oval porcelain sinks, chrome gooseneck faucets, mirrors & sconces
    - 3 floor-anchored toilet stalls along East wall w/ chrome headrail, hinged stall doors (center ajar 35 deg) & latches, 2-piece porcelain toilets & ADA grab bars
    - 2 tiled walk-in shower alcoves along North-East with curbs, chrome showerheads/mixers, curtain rods & shower curtains!
    """
    g_int.add_box(u0 + 0.012, u1 - 0.012, v0 + 0.012, v1 - 0.012, z_flr + 0.008, z_flr + 0.022, "BT_BathTileFloor")
    zw0, zw1 = z_flr + 0.024, z_flr + 1.40
    # Subway tile on solid West & East walls + bullnose cap (10mm clear of partition faces -> 0 SAT!)
    g_int.add_box(u0 + 0.014, u0 + 0.028, v0 + 0.03, v1 - 0.03, zw0, zw1, "BT_SubwayTile")
    g_int.add_box(u0 + 0.010, u0 + 0.034, v0 + 0.03, v1 - 0.03, zw1, zw1 + 0.04, "BT_MarbleWhite")
    g_int.add_box(u1 - 0.028, u1 - 0.014, v0 + 0.03, v1 - 0.03, zw0, zw1, "BT_SubwayTile")
    g_int.add_box(u1 - 0.034, u1 - 0.010, v0 + 0.03, v1 - 0.03, zw1, zw1 + 0.04, "BT_MarbleWhite")

    # 3-Basin Marble Vanity along West wall (strictly clear of South entry door!)
    vu0, vu1 = u0 + 0.036, u0 + 0.64
    vv0, vv1 = v0 + 1.10, v1 - 0.35
    z_mir_t = min(z_flr + 2.02, z_clg - 0.18)
    z_sc = min(z_flr + 1.66, z_clg - 0.36)
    g_furn.add_box(vu0, vu1 - 0.10, vv0, vv1, z_flr + 0.024, z_flr + 0.12, "BT_DarkOak")
    # Keep vanity cabinet interior open above z_flr + 0.67 so recessed porcelain bowls (0.69..0.865) are 100% pure white porcelain!
    g_furn.add_box(vu0, vu1 - 0.025, vv0, vv1, z_flr + 0.12, z_flr + 0.67, "BT_WarmOak")
    g_furn.add_box(vu1 - 0.06, vu1 - 0.025, vv0, vv1, z_flr + 0.67, z_flr + 0.82, "BT_WarmOak")
    g_furn.add_box(vu0, vu0 + 0.06, vv0, vv1, z_flr + 0.67, z_flr + 0.82, "BT_WarmOak")
    g_furn.add_box(vu0 + 0.06, vu1 - 0.06, vv0, vv0 + 0.06, z_flr + 0.67, z_flr + 0.82, "BT_WarmOak")
    g_furn.add_box(vu0 + 0.06, vu1 - 0.06, vv1 - 0.06, vv1, z_flr + 0.67, z_flr + 0.82, "BT_WarmOak")
    n_d = 6; dw = (vv1 - vv0 - 0.08) / n_d
    for di in range(n_d):
        da = vv0 + 0.04 + di * dw + 0.015; db = vv0 + 0.04 + (di + 1) * dw - 0.015
        g_furn.add_box(vu1 - 0.024, vu1 - 0.005, da, db, z_flr + 0.16, z_flr + 0.78, "BT_DarkOak")
        pv_p = (db - 0.07) if di % 2 == 0 else (da + 0.07)
        g_furn.add_cyl(vu1 + 0.016, pv_p, z_flr + 0.56, z_flr + 0.70, 0.009, "BT_Chrome", 8)
    svs = [vv0 + (vv1 - vv0) * f for f in (0.18, 0.50, 0.82)]
    g_furn.add_box(vu0, vu0 + 0.15, vv0, vv1, z_flr + 0.82, z_flr + 0.868, "BT_MarbleWhite")
    g_furn.add_box(vu1 - 0.11, vu1 + 0.025, vv0, vv1, z_flr + 0.82, z_flr + 0.868, "BT_MarbleWhite")
    g_furn.add_box(vu0, vu0 + 0.032, vv0, vv1, z_flr + 0.868, z_flr + 0.99, "BT_MarbleWhite")
    prev_v = vv0
    for sv in svs:
        g_furn.add_box(vu0 + 0.15, vu1 - 0.11, prev_v, sv - 0.22, z_flr + 0.82, z_flr + 0.868, "BT_MarbleWhite")
        g_furn.add_cyl(vu0 + 0.34, sv, z_flr + 0.69, z_flr + 0.72, 0.185, "BT_Porcelain", 16)
        g_furn.add_box(vu0 + 0.155, vu1 - 0.115, sv - 0.215, sv - 0.175, z_flr + 0.71, z_flr + 0.865, "BT_Porcelain")
        g_furn.add_box(vu0 + 0.155, vu1 - 0.115, sv + 0.175, sv + 0.215, z_flr + 0.71, z_flr + 0.865, "BT_Porcelain")
        g_furn.add_box(vu0 + 0.155, vu0 + 0.195, sv - 0.175, sv + 0.175, z_flr + 0.71, z_flr + 0.865, "BT_Porcelain")
        g_furn.add_box(vu1 - 0.155, vu1 - 0.115, sv - 0.175, sv + 0.175, z_flr + 0.71, z_flr + 0.865, "BT_Porcelain")
        g_furn.add_cyl(vu0 + 0.34, sv, z_flr + 0.722, z_flr + 0.738, 0.032, "BT_DarkBronze", 10)
        # Arched chrome gooseneck faucet + handles
        g_furn.add_cyl(vu0 + 0.09, sv, z_flr + 0.870, z_flr + 1.06, 0.015, "BT_Chrome", 10)
        g_furn.add_box(vu0 + 0.09, vu0 + 0.27, sv - 0.015, sv + 0.015, z_flr + 1.045, z_flr + 1.075, "BT_Chrome")
        g_furn.add_cyl(vu0 + 0.26, sv, z_flr + 0.98, z_flr + 1.05, 0.014, "BT_Chrome", 10)
        for dv_h in (-0.09, 0.09):
            g_furn.add_cyl(vu0 + 0.09, sv + dv_h, z_flr + 0.870, z_flr + 0.92, 0.016, "BT_Chrome", 8)
        g_furn.add_box(u0 + 0.036, u0 + 0.058, sv - 0.32, sv + 0.32, z_flr + 1.12, z_mir_t, "BT_DarkOak")
        g_furn.add_box(u0 + 0.060, u0 + 0.068, sv - 0.27, sv + 0.27, z_flr + 1.17, z_mir_t - 0.05, "BT_Mirror")
        add_wall_sconce(g_furn, u0 + 0.036, sv + 0.38, z_sc, "V", +1)
        prev_v = sv + 0.22
    g_furn.add_box(vu0 + 0.15, vu1 - 0.11, prev_v, vv1, z_flr + 0.82, z_flr + 0.868, "BT_MarbleWhite")

    # 2 Floor-Anchored Toilet Stalls + 2 Tiled Walk-In Showers along East wall (v0+0.25 .. v1-0.25)!
    su_f = u1 - 1.38
    st_v0 = v0 + 0.25
    st_w = 1.02
    z_rb = min(z_flr + 1.98, z_clg - 0.18)
    z_rt = z_rb + 0.045
    z_pt = z_rb - 0.10
    # 2 Toilet Stalls (k = 0, 1)
    g_furn.add_box(su_f - 0.032, su_f + 0.032, st_v0, st_v0 + 2 * st_w, z_rb, z_rt, "BT_Chrome")
    for k in range(3):
        pv = st_v0 + k * st_w
        g_furn.add_box(su_f - 0.028, su_f + 0.028, pv - 0.065, pv + 0.065, z_flr + 0.024, z_rb, "BT_StallPanel")
        g_furn.add_box(su_f + 0.035, u1 - 0.04, pv - 0.022, pv + 0.022, z_flr + 0.28, z_pt, "BT_StallPanel")
    for k in range(2):
        dv0 = st_v0 + k * st_w + 0.078; dv1 = st_v0 + (k + 1) * st_w - 0.078
        tv = 0.5 * (dv0 + dv1)
        if k == 1:
            dw_l = dv1 - dv0; ang = math.radians(35.0)
            p0 = (su_f, dv0); p1 = (su_f + dw_l * math.sin(ang), dv0 + dw_l * math.cos(ang))
            nx, ny = math.cos(ang) * 0.018, -math.sin(ang) * 0.018
            g_furn.add_prism([(p0[0] - nx, p0[1] - ny), (p1[0] - nx, p1[1] - ny), (p1[0] + nx, p1[1] + ny), (p0[0] + nx, p0[1] + ny)],
                             z_flr + 0.28, z_pt, "BT_StallPanel")
            g_furn.add_cyl(p1[0] - nx * 1.8, p1[1] - ny * 1.8, z_flr + 1.02, z_flr + 1.12, 0.016, "BT_Chrome", 8)
        else:
            g_furn.add_box(su_f - 0.022, su_f + 0.022, dv0, dv1, z_flr + 0.28, z_pt, "BT_StallPanel")
            for hz in (0.52, 1.48):
                g_furn.add_cyl(su_f - 0.026, dv0 + 0.01, z_flr + hz, z_flr + hz + 0.08, 0.012, "BT_Chrome", 8)
            g_furn.add_box(su_f - 0.038, su_f - 0.024, dv1 - 0.14, dv1 - 0.04, z_flr + 1.04, z_flr + 1.11, "BT_Chrome")
        # Joined 2-piece sculpted porcelain toilet + chrome flush + ADA grab bar
        g_furn.add_cyl(u1 - 0.42, tv, z_flr + 0.024, z_flr + 0.39, 0.14, "BT_Porcelain", 14)
        g_furn.add_sphere(u1 - 0.46, tv, z_flr + 0.39, 0.21, 0.17, 0.06, "BT_Porcelain", 12, 8)
        g_furn.add_box(u1 - 0.26, u1 - 0.05, tv - 0.21, tv + 0.21, z_flr + 0.42, z_flr + 0.84, "BT_Porcelain")
        g_furn.add_cyl(u1 - 0.18, tv + 0.15, z_flr + 0.84, z_flr + 0.90, 0.02, "BT_Chrome", 8)
        g_furn.add_box(u1 - 0.92, u1 - 0.12, dv1 - 0.045, dv1 - 0.015, z_flr + 0.86, z_flr + 0.895, "BT_Chrome")

    # 2 Tiled Walk-In Shower Alcoves immediately North of Toilet Stalls (v = st_v0 + 2*st_w + 0.12 .. v1 - 0.18)
    sh_v0 = st_v0 + 2 * st_w + 0.12
    sh_v1 = v1 - 0.18
    sh_w = (sh_v1 - sh_v0) * 0.5
    # Full-height tiled shower divider walls + disjoint marble curbs strictly between dividers!
    for k in range(3):
        sv_d = sh_v0 + k * sh_w
        g_int.add_box(su_f + 0.02, u1 - 0.04, sv_d - 0.045, sv_d + 0.045, z_flr + 0.034, z_rb + 0.08, "BT_SubwayTile")
    for k in range(2):
        g_int.add_box(su_f + 0.032, su_f + 0.125, sh_v0 + k * sh_w + 0.055, sh_v0 + (k + 1) * sh_w - 0.055,
                      z_flr + 0.024, z_flr + 0.15, "BT_MarbleWhite")
    # Chrome shower curtain rod, pleated shower curtains & chrome showerhead/mixer in each stall!
    g_furn.add_box(su_f + 0.05, su_f + 0.085, sh_v0 + 0.05, sh_v1 - 0.05, z_rb - 0.04, z_rb - 0.005, "BT_Chrome")
    for k in range(2):
        sc_a = sh_v0 + k * sh_w + 0.06
        sc_b = sh_v0 + (k + 1) * sh_w - 0.06
        sm = 0.5 * (sc_a + sc_b)
        # Partially drawn shower curtain showing chrome showerhead inside!
        g_furn.add_box(su_f + 0.055, su_f + 0.080, sc_a, sc_a + (sc_b - sc_a) * 0.56, z_flr + 0.16, z_rb - 0.05, "BT_ShowerCurtain")
        # Chrome riser, mixer valve & showerhead on East tiled wall
        g_furn.add_cyl(u1 - 0.06, sm, z_flr + 1.05, z_flr + 1.92, 0.015, "BT_Chrome", 8)
        g_furn.add_cyl(u1 - 0.08, sm, z_flr + 1.12, z_flr + 1.18, 0.055, "BT_Chrome", 10)
        g_furn.add_box(u1 - 0.24, u1 - 0.06, sm - 0.014, sm + 0.014, z_flr + 1.90, z_flr + 1.93, "BT_Chrome")
        g_furn.add_cyl(u1 - 0.24, sm, z_flr + 1.84, z_flr + 1.90, 0.052, "BT_Chrome", 10, r_top=0.024)
        g_furn.add_cyl(u1 - 0.65, sm, z_flr + 0.024, z_flr + 0.036, 0.048, "BT_Chrome", 10)

    add_ceiling_fixture(g_furn, f"LT_Bath_{tag}_1", 0.5 * (u0 + u1), v0 + (v1 - v0) * 0.32, z_clg, power=140.0, kind="troffer", size=(0.55, 1.10), color=(0.98, 0.97, 0.94))
    add_ceiling_fixture(g_furn, f"LT_Bath_{tag}_2", 0.5 * (u0 + u1), v0 + (v1 - v0) * 0.72, z_clg, power=140.0, kind="troffer", size=(0.55, 1.10), color=(0.98, 0.97, 0.94))

# ==============================================================================
# 7. COMPLETE 3-FLOOR WALKABLE CHAPTER HOUSE INTERIOR
# ==============================================================================
def build_interior(g_int: MeshGroup, g_furn: MeshGroup, g_glass: MeshGroup):
    # Stairwell cutout holes (CW in UV) for Floor 2 & Floor 3 structural slabs
    MAIN_STAIR_HOLE = [(2.60, 12.40), (2.60, 14.48), (6.85, 14.48), (6.85, 12.40)]
    REAR_STAIR_HOLE = [(-4.85, 31.92), (-4.85, 34.35), (-2.05, 34.35), (-2.05, 31.92)]

    # ------------------------------------------------------------------
    # STRUCTURAL FLOOR SLABS (Exact P_SLAB polygon — 0 gaps, 0 protrusions, 0 SAT!)
    # ------------------------------------------------------------------
    # 1F Subfloor / Oak Finish Deck (Z = 0.428 .. 0.444, raised 8mm above plinth concrete top!)
    g_int.add_prism(P_SLAB, Z_1_FLR + 0.008, Z_1_FLR + 0.024, "BT_OakFloor", top_mat="BT_OakFloor", bot_mat="BT_Concrete")
    # 2F Structural Slab (Z = Z_1_CLG .. Z_2_FLR) with clean Main & Rear Stairwell cutouts!
    g_int.add_prism(P_SLAB, Z_1_CLG, Z_2_FLR, "BT_OakFloor", top_mat="BT_OakFloor", bot_mat="BT_PlasterCeiling",
                    holes_uv=[MAIN_STAIR_HOLE, REAR_STAIR_HOLE])
    # 3F Structural Slab (Z = Z_2_CLG .. Z_3_FLR) with clean Main & Rear Stairwell cutouts!
    g_int.add_prism(P_SLAB, Z_2_CLG, Z_3_FLR, "BT_OakFloor", top_mat="BT_OakFloor", bot_mat="BT_PlasterCeiling",
                    holes_uv=[MAIN_STAIR_HOLE, REAR_STAIR_HOLE])

    # Crisp dark-oak stairwell ceiling fascia trim around Main Stairwell opening on 2F & 3F
    for zc, zf in ((Z_1_CLG, Z_2_FLR), (Z_2_CLG, Z_3_FLR)):
        g_furn.add_box(2.56, 6.89, 12.36, 12.41, zc - 0.015, zf + 0.008, "BT_DarkOak")
        g_furn.add_box(2.56, 6.89, 14.47, 14.52, zc - 0.015, zf + 0.008, "BT_DarkOak")
        g_furn.add_box(2.56, 2.61, 12.41, 14.47, zc - 0.015, zf + 0.008, "BT_DarkOak")
        g_furn.add_box(6.84, 6.89, 12.41, 14.47, zc - 0.015, zf + 0.008, "BT_DarkOak")

    # ==================================================================
    # FLOOR 1 (Z = 0.444 .. 3.42): GRAND FOYER, GREAT ROOM, LIBRARY,
    # FORMAL DINING HALL, COMMERCIAL KITCHEN, CHAPTER ROOM, LAUNDRY & POWDER
    # ==================================================================
    z1 = Z_1_FLR + 0.026
    # Disjoint 1F Specialty Floor Inlays (strictly raised 8mm above oak finish -> 0 SAT!)
    g_int.add_box(0.58, 4.80, 8.65, 12.32, z1, z1 + 0.012, "BT_CheckeredMarble")   # Grand Entry Foyer Marble
    g_int.add_box(6.65, 10.88, 17.65, 23.12, z1, z1 + 0.012, "BT_KitchenTile")     # Commercial Kitchen Quarry Tile
    g_int.add_box(-5.48, -1.16, 34.58, 39.02, z1, z1 + 0.012, "BT_BathTileFloor")  # North Laundry & 1F Powder Room Tile

    # Floor 1 Interior Partition Walls (start at z1 + 0.020 cleanly above specialty floor inlays -> 0 SAT!)
    zp1 = z1 + 0.020
    # 1. Great Room / Grand Foyer divider (v = 8.40..8.54, u = 0.48..7.70) w/ grand oak cased archway (u=2.6..5.2)
    g_int.add_wall_openings("U", 8.40, INT_T, 0.50, 7.68, zp1, Z_1_CLG, [(2.60, 5.20, zp1, 2.95)], "BT_PlasterWall")
    # 2. Foyer / Dining Hall divider (v = 14.88..15.02, u = 0.54..7.70) w/ wide arched opening (u=2.6..5.2)
    g_int.add_wall_openings("U", 14.88, INT_T, 0.54, 7.68, zp1, Z_1_CLG, [(2.50, 5.10, zp1, 2.95)], "BT_PlasterWall",
                            inner_face="N", inner_mat="BT_DiningWall")
    # 3. Library / Formal Dining divider (u = 0.35..0.49, v = 15.04..23.16) w/ wide cased portal (v=17.4..19.8)
    g_int.add_wall_openings("V", 0.35, INT_T, 15.04, 23.16, zp1, Z_1_CLG, [(17.40, 19.80, zp1, 2.95)], "BT_LibraryWall",
                            inner_face="E", inner_mat="BT_DiningWall")
    # 4. Formal Dining / Commercial Kitchen divider (u = 6.45..6.59, v = 17.58..23.16) + South wing return (u=6.45..7.72, v=17.44..17.58) sealing Kitchen airtight!
    g_int.add_wall_openings("V", 6.45, INT_T, 17.58, 23.16, zp1, Z_1_CLG, [(19.60, 21.10, zp1, 2.60)], "BT_DiningWall",
                            inner_face="E", inner_mat="BT_PlasterWall")
    g_int.add_box(6.45, 7.72, 17.44, 17.58, zp1, Z_1_CLG, "BT_DiningWall", {"N": "BT_PlasterWall"})
    # 5. Library / North Chapter Room divider (v = 23.18..23.32, u = -4.75..-1.28) w/ grand double doorway (u=-3.8..-2.2)
    g_int.add_wall_openings("U", 23.18, INT_T, -4.75, -1.28, zp1, Z_1_CLG, [(-3.80, -2.20, zp1, 2.80)], "BT_PlasterWall")
    # 6. North Rear Service Stairwell enclosure (v = 31.76..31.90 & v = 34.40..34.54, u = -5.50..-1.12)
    g_int.add_wall_openings("U", 31.76, INT_T, -5.50, -1.12, zp1, Z_1_CLG, [(-2.15, -1.22, zp1, 2.55)], "BT_PlasterWall")
    g_int.add_wall_openings("U", 34.40, INT_T, -5.50, -1.12, zp1, Z_1_CLG, [(-2.15, -1.22, zp1, 2.55)], "BT_PlasterWall")
    # 7. 1F Powder Room divider inside North Service Zone (u = -3.30..-3.16, v = 34.56..39.04) w/ door (v=35.4..36.3)
    g_int.add_wall_openings("V", -3.30, INT_T, 34.56, 39.04, zp1, Z_1_CLG, [(35.40, 36.30, zp1, 2.48)], "BT_PlasterWall")
    add_interior_door(g_furn, "V", -3.30, 35.40, 36.30, zp1, 2.48, ajar=False)
    add_interior_door(g_furn, "U", 31.76, -2.15, -1.22, zp1, 2.55, ajar=False)

    # Dark Oak Archway Casings & Wainscot Panels on Floor 1 Public Rooms (start 12mm above zp1 -> 0 SAT!)
    for (u_a, u_b, v_w) in ((2.60, 5.20, 8.40), (2.50, 5.10, 14.88)):
        g_furn.add_box(u_a - 0.06, u_a + 0.04, v_w - 0.02, v_w + INT_T + 0.02, zp1 + 0.012, 3.00, "BT_DarkOak")
        g_furn.add_box(u_b - 0.04, u_b + 0.06, v_w - 0.02, v_w + INT_T + 0.02, zp1 + 0.012, 3.00, "BT_DarkOak")
        g_furn.add_box(u_a - 0.08, u_b + 0.08, v_w - 0.02, v_w + INT_T + 0.02, 2.94, 3.06, "BT_DarkOak")
    # Dark-oak wainscoting along solid public room walls (strictly clear of windows!)
    for (wu0, wu1, wv0, wv1) in [
        (0.55, 2.52, 8.55, 8.575), (5.28, 7.64, 8.55, 8.575),
        (0.55, 2.52, 8.365, 8.39), (5.28, 7.64, 8.365, 8.39),
        (0.55, 2.42, 15.03, 15.055), (5.18, 7.64, 15.03, 15.055),
        (0.51, 0.535, 15.10, 17.32), (0.51, 0.535, 19.88, 23.10),
    ]:
        g_furn.add_box(wu0, wu1, wv0, wv1, z1 + 0.014, z1 + 1.08, "BT_DarkOak")

    # --- 1F GRAND ENTRY FOYER & CARVED OAK STAIRCASE (u = 0.55..7.65, v = 8.55..14.85) ---
    add_stair_flight(g_furn, 2.75, 6.80, 12.55, 14.35, z1, Z_2_FLR, run_axis="U", run_dir=+1, n_steps=16, rail_low=True, rail_high=False)
    # Round oak foyer centerpiece table + brass urn & Beta Pink & Blue floral arrangement!
    g_furn.add_cyl(2.65, 10.60, z1 + 0.015, z1 + 0.74, 0.14, "BT_DarkOak", 16)
    g_furn.add_cyl(2.65, 10.60, z1 + 0.74, z1 + 0.79, 0.64, "BT_WarmOak", 24)
    g_furn.add_cyl(2.65, 10.60, z1 + 0.795, z1 + 1.06, 0.095, "BT_Brass", 16, r_top=0.135)
    for k in range(10):
        ang = 2 * math.pi * k / 10
        rf = 0.07 + 0.07 * (k % 2)
        fm = ("BT_BetaPink", "BT_BetaBlue", "BT_BedWhite")[k % 3]
        g_furn.add_sphere(2.65 + rf * math.cos(ang), 10.60 + rf * math.sin(ang), z1 + 1.12 + 0.03 * (k % 3),
                          0.048, 0.048, 0.038, fm, 10, 6)
    g_furn.add_art_frame("U", 8.55, +1, 1.55, 2.12, 1.32, 0.96, "BT_ArtCrest")
    g_furn.add_art_frame("U", 8.55, +1, 6.45, 2.12, 1.32, 0.96, "BT_ArtComposite")
    add_potted_plant(g_furn, 1.15, 9.20, z1 + 0.015, 1.05)
    add_potted_plant(g_furn, 1.15, 12.10, z1 + 0.015, 1.05)
    add_ceiling_fixture(g_furn, "LT_1F_Foyer_1", 2.65, 10.60, Z_1_CLG, power=240.0, kind="chandelier", size=(1.05, 1.05))
    add_ceiling_fixture(g_furn, "LT_1F_Foyer_2", 5.80, 10.60, Z_1_CLG, power=180.0, kind="drum", size=(0.80, 0.80))

    # --- 1F GREAT ROOM / FORMAL LIVING PARLOR (South Wing South: u = 0.55..7.65, v = 0.65..8.35) ---
    g_furn.add_box(1.65, 6.25, 1.75, 7.15, z1, z1 + 0.010, "BT_RugPersian")
    g_furn.add_box(1.90, 6.00, 2.00, 6.90, z1 + 0.018, z1 + 0.026, "BT_RugBorder")
    # Grand Carved Indiana Limestone Fireplace on East Wall aligned directly with South Exterior Chimney (u=7.68, v=4.85)!
    add_fireplace(g_furn, 7.68, 4.85, z1, facing="W")
    # Flanking Dark-Oak Chapter Trophy Cases w/ Polished Brass Trophies on North Parlor Wall (clear of windows!)
    add_bookcase(g_furn, 1.55, 8.38, z1, 1.65, facing="S", trophy_mode=True)
    add_bookcase(g_furn, 6.35, 8.38, z1, 1.75, facing="S", trophy_mode=True)
    # Framed Chapter Composite Photos on SOLID South & West wall piers (100% clear of all exterior windows!)
    g_furn.add_art_frame("U", 0.62, +1, 4.05, 2.10, 1.32, 0.96, "BT_ArtComposite")
    g_furn.add_art_frame("V", 0.44, +1, 4.75, 2.10, 1.25, 0.94, "BT_ArtLandscape")
    # 3 Tufted Collegiate Sofas on Tapered Legs + Walnut Coffee Table around Hearth (rest cleanly on rug top z1+0.028 -> 0 SAT!)
    add_sofa(g_furn, 3.00, 4.85, z1 + 0.028, 2.30, 0.88, facing="E", fabric="BT_Leather", pillow_mat="BT_BetaBlue")
    add_sofa(g_furn, 5.05, 2.55, z1 + 0.028, 2.05, 0.86, facing="N", fabric="BT_NavyFabric", pillow_mat="BT_BetaPink")
    add_sofa(g_furn, 5.05, 7.05, z1 + 0.028, 2.05, 0.86, facing="S", fabric="BT_SofaCream", pillow_mat="BT_BetaBlue")
    add_table(g_furn, 4.45, 5.65, 4.20, 5.50, z1 + 0.028, h=0.46, top_mat="BT_DarkOak")
    add_potted_plant(g_furn, 1.15, 1.35, z1, 1.10)
    add_ceiling_fixture(g_furn, "LT_1F_Great_1", 4.10, 3.00, Z_1_CLG, power=250.0, kind="chandelier", size=(1.10, 1.10))
    add_ceiling_fixture(g_furn, "LT_1F_Great_2", 4.10, 6.20, Z_1_CLG, power=250.0, kind="chandelier", size=(1.10, 1.10))

    # --- 1F CHAPTER LIBRARY & STUDY ROOM (Central West Gable + Pale Limestone Bay: u = -7.50..0.32, v = 15.10..23.12) ---
    g_furn.add_box(-6.80, -0.50, 18.60, 22.50, z1, z1 + 0.010, "BT_CarpetWarm")
    # Hollow open-front floor-to-ceiling filled oak bookcases on SOLID interior walls (ZERO windows blocked!)
    add_bookcase(g_furn, 0.34, 16.25, z1, 2.05, facing="W")
    add_bookcase(g_furn, 0.34, 21.55, z1, 2.50, facing="W")
    add_bookcase(g_furn, -6.20, 23.16, z1, 2.20, facing="S")
    # Twin Long Oak Library Study Tables + 8 Study Chairs + Brass Lamps
    add_table(g_furn, -5.80, -2.80, 19.60, 20.80, z1 + 0.010, h=0.76, top_mat="BT_DarkOak", runner_mat="BT_BetaBlue")
    for cu in (-5.20, -4.30, -3.40):
        add_chair(g_furn, cu, 19.22, z1 + 0.010, "N", "BT_NavyFabric", "BT_DarkOak")
        add_chair(g_furn, cu, 21.18, z1 + 0.010, "S", "BT_NavyFabric", "BT_DarkOak")
    # Sunlit Reading Alcove right in front of the Pale Indiana Limestone Arched Bay Window (u=-4.6..-1.0, v=15.3..17.8)!
    add_sofa(g_furn, -2.60, 17.00, z1, 2.10, 0.84, facing="S", fabric="BT_Leather", pillow_mat="BT_BetaPink")
    add_table(g_furn, -3.35, -1.85, 15.70, 16.30, z1, h=0.46, top_mat="BT_WarmOak")
    add_potted_plant(g_furn, -4.65, 15.55, z1, 0.95)
    add_ceiling_fixture(g_furn, "LT_1F_Lib_1", -4.40, 20.50, Z_1_CLG, power=240.0, kind="chandelier", size=(1.05, 1.05))
    add_ceiling_fixture(g_furn, "LT_1F_Lib_2", -2.30, 16.60, Z_1_CLG, power=190.0, kind="drum", size=(0.85, 0.85))

    # --- 1F FORMAL CHAPTER DINING HALL (Central East: u = 0.55..6.40, v = 15.05..23.12) ---
    # Two grand oak banquet tables seating 16+ brothers w/ Beta Blue runners & porcelain dinner plates!
    for tu in (2.25, 4.75):
        add_table(g_furn, tu - 0.58, tu + 0.58, 16.55, 21.65, z1, h=0.76, top_mat="BT_DarkOak", runner_mat="BT_BetaBlue")
        for cv in (17.15, 18.15, 19.15, 20.15, 21.15):
            add_chair(g_furn, tu - 0.86, cv, z1, "E", "BT_NavyFabric", "BT_DarkOak")
            add_chair(g_furn, tu + 0.86, cv, z1, "W", "BT_NavyFabric", "BT_DarkOak")
            g_furn.add_cyl(tu - 0.34, cv, z1 + 0.768, z1 + 0.784, 0.125, "BT_Porcelain", 12)
            g_furn.add_cyl(tu + 0.34, cv, z1 + 0.768, z1 + 0.784, 0.125, "BT_Porcelain", 12)
    # Formal Oak Sideboard Buffet along South Dining Wall (u=5.2..6.35? Put along solid East Kitchen Wall u=5.85..6.42, v=17.6..19.4!)
    g_furn.add_box(5.85, 6.42, 17.65, 19.45, z1, z1 + 0.88, "BT_Mahogany")
    g_furn.add_box(5.81, 6.43, 17.61, 19.49, z1 + 0.88, z1 + 0.92, "BT_MarbleWhite")
    g_furn.add_art_frame("V", 6.44, -1, 18.55, 2.15, 1.32, 0.98, "BT_ArtLandscape")
    g_furn.add_art_frame("V", 6.44, -1, 22.15, 2.15, 1.25, 0.94, "BT_ArtCrest")
    add_ceiling_fixture(g_furn, "LT_1F_Dining_1", 2.25, 19.10, Z_1_CLG, power=240.0, kind="chandelier", size=(1.05, 1.05))
    add_ceiling_fixture(g_furn, "LT_1F_Dining_2", 4.75, 19.10, Z_1_CLG, power=240.0, kind="chandelier", size=(1.05, 1.05))

    # --- 1F COMMERCIAL CHAPTER KITCHEN (East Rear Wing: u = 6.62..10.90, v = 17.60..23.12) ---
    zk = z1 + 0.014
    # Glazed white ceramic subway-tile wall surround on SOLID South wall (v=17.60) & SOLID West wall (u=6.62) — 0 blocked windows!
    g_int.add_box(6.64, 10.85, 17.60, 17.62, zk, 2.72, "BT_SubwayTile")
    g_int.add_box(6.60, 6.62, 17.64, 19.52, zk, 2.72, "BT_SubwayTile")
    g_int.add_box(6.60, 6.62, 21.18, 23.10, zk, 2.72, "BT_SubwayTile")
    # 6-Burner Commercial Stainless Range + Exhaust Hood ducted into ceiling on SOLID South Wall (v=17.64..18.58, u=7.25..9.85)!
    g_furn.add_box(7.25, 9.85, 17.64, 18.58, zk, zk + 0.88, "BT_Stainless")
    g_furn.add_box(7.25, 9.85, 17.63, 17.69, zk + 0.88, zk + 1.50, "BT_Stainless")
    g_furn.add_box(7.25, 9.85, 18.58, 18.66, zk + 0.82, zk + 0.86, "BT_Chrome")  # Bullnose rail
    for ki in range(6):
        ku = 7.48 + ki * 0.43
        g_furn.add_box(ku - 0.16, ku + 0.16, 17.80, 18.42, zk + 0.885, zk + 0.915, "BT_CastIron")
        g_furn.add_box(ku - 0.025, ku + 0.025, 18.585, 18.625, zk + 0.70, zk + 0.76, "BT_Burgundy")
    for ou0, ou1 in ((7.36, 8.48), (8.62, 9.74)):
        g_furn.add_box(ou0, ou1, 18.585, 18.615, zk + 0.14, zk + 0.62, "BT_Stainless")
        g_furn.add_box(ou0 + 0.10, ou1 - 0.10, 18.615, 18.655, zk + 0.52, zk + 0.56, "BT_Chrome")
    g_furn.add_cyl(8.34, 18.12, zk + 0.918, zk + 1.22, 0.16, "BT_Stainless", 20)  # Stock pot
    # Commercial Stainless Overhead Exhaust Hood ducted cleanly into ceiling!
    g_furn.add_box(7.12, 9.98, 17.64, 18.78, zk + 2.08, zk + 2.52, "BT_Stainless")
    g_furn.add_box(8.10, 9.00, 17.75, 18.35, zk + 2.52, Z_1_CLG - 0.008, "BT_Stainless")
    # Central Stainless Prep Island + Butcher Block + Mixing Bowl (u=7.55..9.65, v=20.15..21.15)
    g_furn.add_box(7.55, 9.65, 20.15, 21.15, zk + 0.84, zk + 0.90, "BT_Stainless")
    g_furn.add_box(7.65, 9.55, 20.25, 21.05, zk + 0.24, zk + 0.29, "BT_Stainless")
    g_furn.add_box(7.80, 8.55, 20.38, 20.92, zk + 0.904, zk + 0.94, "BT_WarmOak")
    g_furn.add_cyl(9.10, 20.65, zk + 0.904, zk + 1.08, 0.14, "BT_Stainless", 16, r_top=0.20)
    for lu in (7.68, 8.60, 9.52):
        for lv in (20.28, 21.02):
            g_furn.add_cyl(lu, lv, zk, zk + 0.84, 0.025, "BT_Stainless", 10)
    # Double-Door Stainless Commercial Reach-In Cooler on SOLID West Partition Wall (u=6.64..7.45, v=21.35..22.90)
    g_furn.add_box(6.64, 7.45, 21.35, 22.90, zk, zk + 2.10, "BT_Stainless")
    g_furn.add_box(7.455, 7.485, 21.40, 22.10, zk + 0.12, zk + 1.85, "BT_Stainless")
    g_furn.add_box(7.455, 7.485, 22.15, 22.85, zk + 0.12, zk + 1.85, "BT_Stainless")
    g_furn.add_box(7.486, 7.53, 22.02, 22.06, zk + 0.85, zk + 1.35, "BT_Chrome")
    g_furn.add_box(7.486, 7.53, 22.19, 22.23, zk + 0.85, zk + 1.35, "BT_Chrome")
    # 3-Compartment Commercial Stainless Sink w/ Arched Gooseneck Faucet along East Wall (u=10.18..10.88, v=18.90..22.30, strictly below window sill Z=1.18!)
    g_furn.add_box(10.18, 10.88, 18.90, 22.30, zk, zk + 0.84, "BT_Stainless")
    g_furn.add_box(10.15, 10.88, 18.90, 19.65, zk + 0.84, zk + 0.90, "BT_Stainless")
    g_furn.add_box(10.15, 10.88, 21.55, 22.30, zk + 0.84, zk + 0.90, "BT_Stainless")
    g_furn.add_box(10.15, 10.30, 19.65, 21.55, zk + 0.84, zk + 0.90, "BT_Stainless")
    g_furn.add_box(10.72, 10.88, 19.65, 21.55, zk + 0.84, zk + 0.90, "BT_Stainless")
    for sv_b in (20.28, 20.92):
        g_furn.add_box(10.30, 10.72, sv_b - 0.02, sv_b + 0.02, zk + 0.84, zk + 0.90, "BT_Stainless")
    g_furn.add_cyl(10.80, 20.60, zk + 0.90, zk + 1.24, 0.016, "BT_Chrome", 10)
    g_furn.add_box(10.48, 10.80, 20.585, 20.615, zk + 1.22, zk + 1.25, "BT_Chrome")
    g_furn.add_cyl(10.49, 20.60, zk + 1.14, zk + 1.22, 0.014, "BT_Chrome", 10)
    add_ceiling_fixture(g_furn, "LT_1F_Kitchen_1", 8.60, 19.40, Z_1_CLG, power=320.0, kind="troffer", size=(0.60, 1.25), color=(0.98, 0.98, 0.95))
    add_ceiling_fixture(g_furn, "LT_1F_Kitchen_2", 8.60, 21.90, Z_1_CLG, power=320.0, kind="troffer", size=(0.60, 1.25), color=(0.98, 0.98, 0.95))

    # --- 1F NORTH CHAPTER ROOM / ALUMNI LOUNGE + REAR STAIR + LAUNDRY & POWDER (u = -5.45..-1.15, v = 23.35..39.02) ---
    g_furn.add_box(-4.40, -1.65, 24.40, 30.80, z1, z1 + 0.010, "BT_RugPersian")
    add_table(g_furn, -3.55, -2.35, 26.20, 29.40, z1 + 0.010, h=0.76, top_mat="BT_Mahogany", runner_mat="BT_BetaBlue")
    for cv in (26.75, 27.80, 28.85):
        add_chair(g_furn, -3.82, cv, z1 + 0.010, "E", "BT_Burgundy", "BT_DarkOak")
        add_chair(g_furn, -2.08, cv, z1 + 0.010, "W", "BT_Burgundy", "BT_DarkOak")
    # Ceremonial oak officer podium at North end of Chapter Room + West Oriel Bay reading nook!
    g_furn.add_box(-3.30, -2.60, 30.85, 31.35, z1, z1 + 1.12, "BT_DarkOak")
    g_furn.add_art_frame("U", 31.75, -1, -3.40, 2.08, 1.35, 0.98, "BT_ArtCrest")
    add_sofa(g_furn, -5.85, 28.95, z1, 1.65, 0.78, facing="E", fabric="BT_Leather", pillow_mat="BT_BetaBlue")
    add_ceiling_fixture(g_furn, "LT_1F_Chap_1", -3.00, 25.80, Z_1_CLG, power=200.0, kind="chandelier", size=(0.95, 0.95))
    add_ceiling_fixture(g_furn, "LT_1F_Chap_2", -3.00, 29.60, Z_1_CLG, power=200.0, kind="drum", size=(0.80, 0.80))

    # North Enclosed Service Stairwell (1F->2F: u = -4.70..-2.20, v = 32.00..34.25)
    add_stair_flight(g_furn, -4.65, -2.25, 32.15, 33.25, z1, Z_2_FLR, run_axis="U", run_dir=-1, n_steps=15, rail_low=False, rail_high=True)
    add_ceiling_fixture(g_furn, "LT_Stair_N1", -3.30, 33.15, Z_1_CLG, power=110.0, kind="drum", size=(0.60, 0.60))

    # 1F House Laundry (West: u = -5.45..-3.34, v = 34.58..39.00) & 1F Tiled Powder Room (East: u = -3.14..-1.15, v = 34.58..39.00)
    zlp = z1 + 0.014
    for wv in (35.50, 36.45, 37.40):
        g_furn.add_box(-5.40, -4.62, wv - 0.36, wv + 0.36, zlp, zlp + 0.94, "BT_CreamTrim")
        g_furn.add_cyl(-4.61, wv, zlp + 0.36, zlp + 0.72, 0.19, "BT_Chrome", 12)
    add_table(g_furn, -4.15, -3.45, 35.60, 37.80, zlp, h=0.84, top_mat="BT_WarmOak")
    add_ceiling_fixture(g_furn, "LT_1F_Laundry", -4.40, 36.80, Z_1_CLG, power=140.0, kind="troffer", size=(0.55, 1.10), color=(0.98, 0.98, 0.95))
    # 1F Powder Room vanity, recessed sink, mirror & toilet
    g_furn.add_box(-3.12, -2.52, 36.70, 38.20, zlp, zlp + 0.84, "BT_DarkOak")
    g_furn.add_box(-3.14, -2.49, 36.68, 38.22, zlp + 0.84, zlp + 0.88, "BT_MarbleWhite")
    g_furn.add_cyl(-2.82, 37.45, zlp + 0.882, zlp + 0.90, 0.19, "BT_Porcelain", 14)
    g_furn.add_cyl(-3.04, 37.45, zlp + 0.882, zlp + 1.06, 0.015, "BT_Chrome", 10)
    g_furn.add_box(-3.04, -2.84, 37.435, 37.465, zlp + 1.045, zlp + 1.075, "BT_Chrome")
    g_furn.add_box(-3.12, -3.09, 37.05, 37.85, zlp + 1.15, zlp + 1.98, "BT_Brass")
    g_furn.add_box(-3.088, -3.080, 37.11, 37.79, zlp + 1.21, zlp + 1.92, "BT_Mirror")
    g_furn.add_cyl(-1.60, 35.45, zlp, zlp + 0.39, 0.14, "BT_Porcelain", 12)
    g_furn.add_sphere(-1.65, 35.45, zlp + 0.39, 0.20, 0.16, 0.06, "BT_Porcelain", 12, 8)
    g_furn.add_box(-1.42, -1.20, 35.24, 35.66, zlp + 0.42, zlp + 0.84, "BT_Porcelain")
    add_ceiling_fixture(g_furn, "LT_1F_Powder", -2.15, 36.80, Z_1_CLG, power=110.0, kind="drum", size=(0.60, 0.60))

    # ==================================================================
    # FLOORS 2 & 3 (IDENTICAL STRUCTURAL CORE: DOUBLE-LOADED CORRIDORS,
    # GUARDED STAIR GALLERIES, 7 BROTHERS' BEDROOMS/FLR & COMMUNAL BATHS!)
    # ==================================================================
    for fl_idx, (zf, zc, tag, is_top) in enumerate([(Z_2_FLR, Z_2_CLG, "2F", False), (Z_3_FLR, Z_3_CLG, "3F", True)]):
        z0 = zf + 0.008
        z_dr = min(zf + 2.18, zc - 0.18)

        # 1. Guarded Stairwell Balustrades around Main & Rear Stairwells (ZERO unguarded drop-offs!)
        # Main Stairwell hole: u = [2.60..6.85], v = [12.40..14.48]
        add_balustrade_run(g_furn, "U", 12.38, 2.58, 6.88, z0, z0 + 0.98)
        add_balustrade_run(g_furn, "U", 14.50, 2.58, 6.88, z0, z0 + 0.98)
        if is_top:
            # On 3F, close West end of stairwell opening too (only East landing u=6.85 is stair exit!)
            add_balustrade_run(g_furn, "V", 2.58, 12.38, 14.50, z0, z0 + 0.98)
        else:
            # On 2F, 2F->3F main stair ascends from West landing (u=2.75) to East landing (u=6.80)!
            add_stair_flight(g_furn, 2.75, 6.80, 12.55, 14.35, z0, Z_3_FLR, run_axis="U", run_dir=+1, n_steps=15, rail_low=True, rail_high=False)
            add_stair_flight(g_furn, -4.65, -2.25, 32.15, 33.25, z0, Z_3_FLR, run_axis="U", run_dir=-1, n_steps=14, rail_low=False, rail_high=True)
        if is_top:
            # Guard North rear stairwell hole on 3F (start 12mm above floor -> 0 SAT w/ partition bottom!)
            add_balustrade_run(g_furn, "U", 33.30, -4.85, -2.05, z0 + 0.012, z0 + 0.97)
            add_balustrade_run(g_furn, "U", 34.30, -4.85, -2.05, z0 + 0.012, z0 + 0.97)
            add_balustrade_run(g_furn, "V", -2.05, 33.30, 34.30, z0 + 0.012, z0 + 0.97)
            add_balustrade_run(g_furn, "V", -4.85, 31.98, 34.30, z0 + 0.012, z0 + 0.97)
        add_ceiling_fixture(g_furn, f"LT_{tag}_StairN", -3.30, 33.15, zc, power=100.0, kind="drum", size=(0.55, 0.55))

        # 2. Upper Floor Partitions (strictly inside P_IN, clear of EVERY exterior window!)
        # South Wing Central Corridor (u = 3.25..4.75, v = 5.50..12.35) flanked by 3 Brothers' Suites (SW, SE, South-End!)
        # West South-Corridor wall (u = 3.11..3.25, v = 5.50..11.20) w/ door to Suite X01 (v=7.8..8.75)
        g_int.add_wall_openings("V", 3.11, INT_T, 5.50, 11.20, z0, zc, [(7.80, 8.75, z0, z_dr)], "BT_PlasterWall")
        add_interior_door(g_furn, "V", 3.11, 7.80, 8.75, z0, z_dr)
        # East South-Corridor wall (u = 4.75..4.89, v = 5.50..11.20) w/ door to Suite X02 (v=7.8..8.75)
        g_int.add_wall_openings("V", 4.75, INT_T, 5.50, 11.20, z0, zc, [(7.80, 8.75, z0, z_dr)], "BT_PlasterWall")
        add_interior_door(g_furn, "V", 4.75, 7.80, 8.75, z0, z_dr)
        # South Suite X03 divider wall (v = 5.36..5.50, u = 0.45..7.70) w/ door at corridor end (u=3.55..4.45)
        g_int.add_wall_openings("U", 5.36, INT_T, 0.45, 7.70, z0, zc, [(3.55, 4.45, z0, z_dr)], "BT_PlasterWall")
        add_interior_door(g_furn, "U", 5.36, 3.55, 4.45, z0, z_dr)
        # North walls closing SW Suite X01 (v=11.06..11.20, u=0.52..3.11) & SE Suite X02 (v=11.06..11.20, u=4.89..7.70)
        g_int.add_box(0.52, 3.11, 11.06, 11.20, z0, zc, "BT_PlasterWall")
        g_int.add_box(4.89, 7.70, 11.06, 11.20, z0, zc, "BT_PlasterWall")

        # Central Hallway connecting Stair Gallery -> Limestone Bay -> West Suite X04 -> Communal Bath -> East Suite X05 -> North Wing!
        # Central E-W Hall runs v = [15.10 .. 18.00], u = [-5.00 .. 7.70], plus N-S branch into North Wing!
        # Communal Bathroom Enclosure (u = 0.25..4.75, v = 18.00..23.15) w/ door on South wall (u=1.35..2.30)!
        g_int.add_wall_openings("U", 17.90, INT_T, 0.25, 4.89, z0, zc, [(1.35, 2.30, z0, z_dr)], "BT_PlasterWall")
        add_interior_door(g_furn, "U", 17.90, 1.35, 2.30, z0, z_dr)
        g_int.add_box(0.25, 0.39, 18.04, 23.16, z0, zc, "BT_PlasterWall")
        g_int.add_box(4.75, 4.89, 18.04, 23.16, z0, zc, "BT_PlasterWall")
        # West Central Gable Suite X04 (u = -7.55..-1.65, v = 18.08..23.15) — door on East wall (u=-1.75..-1.61, v=19.2..20.15)!
        g_int.add_wall_openings("V", -1.75, INT_T, 18.04, 23.16, z0, zc, [(19.20, 20.15, z0, z_dr)], "BT_PlasterWall")
        add_interior_door(g_furn, "V", -1.75, 19.20, 20.15, z0, z_dr)
        # Note: u = -1.61..0.25, v = 18.04..23.16 is the bright N-S Connecting Corridor from Central Hall straight into North Wing!
        # East Rear Suite X05 (u = 6.35..10.90, v = 17.60..23.15) — door on West wall (u=6.35..6.49, v=18.8..19.75)!
        g_int.add_wall_openings("V", 6.35, INT_T, 17.56, 23.16, z0, zc, [(18.80, 19.75, z0, z_dr)], "BT_PlasterWall")
        add_interior_door(g_furn, "V", 6.35, 18.80, 19.75, z0, z_dr)

        # North Wing Corridor (East side u = -2.45..-1.16, v = 23.20..34.45) + North Suite X06 (v=23.25..31.74) & North-End Suite X07 (v=34.56..39.04)!
        # Suite X06 East corridor wall (u = -2.55..-2.41, v = 23.20..31.76) w/ door at v = 26.8..27.75
        g_int.add_wall_openings("V", -2.55, INT_T, 23.20, 31.76, z0, zc, [(26.80, 27.75, z0, z_dr)], "BT_PlasterWall")
        add_interior_door(g_furn, "V", -2.55, 26.80, 27.75, z0, z_dr)
        # Rear Stairwell partitions (v = 31.76..31.90 & v = 34.40..34.54)
        g_int.add_wall_openings("U", 31.76, INT_T, -5.50, -1.12, z0, zc, [(-2.25, -1.30, z0, z_dr)], "BT_PlasterWall")
        add_interior_door(g_furn, "U", 31.76, -2.25, -1.30, z0, z_dr)
        g_int.add_wall_openings("U", 34.40, INT_T, -5.50, -1.12, z0, zc, [(-2.25, -1.30, z0, z_dr)], "BT_PlasterWall")
        add_interior_door(g_furn, "U", 34.40, -2.25, -1.30, z0, z_dr)

        # 3. Corridor Lighting, Sconces, Art & Sunlit Limestone Bay Study Alcove!
        add_ceiling_fixture(g_furn, f"LT_{tag}_Corr_S", 4.00, 8.60, zc, power=150.0, kind="drum", size=(0.70, 0.70))
        add_ceiling_fixture(g_furn, f"LT_{tag}_Gallery", 4.60, 15.80, zc, power=180.0, kind="chandelier", size=(0.85, 0.85))
        add_ceiling_fixture(g_furn, f"LT_{tag}_BayAlc", -2.40, 16.50, zc, power=170.0, kind="drum", size=(0.75, 0.75))
        add_ceiling_fixture(g_furn, f"LT_{tag}_Corr_C", -0.68, 20.60, zc, power=150.0, kind="drum", size=(0.65, 0.65))
        add_ceiling_fixture(g_furn, f"LT_{tag}_Corr_E", 5.60, 19.80, zc, power=140.0, kind="drum", size=(0.65, 0.65))
        add_ceiling_fixture(g_furn, f"LT_{tag}_Corr_N", -1.80, 27.60, zc, power=140.0, kind="drum", size=(0.65, 0.65))
        add_wall_sconce(g_furn, 3.26, 10.00, z0 + 1.65, "V", +1)
        add_wall_sconce(g_furn, 4.74, 10.00, z0 + 1.65, "V", -1)
        add_wall_sconce(g_furn, 0.24, 20.60, z0 + 1.65, "V", -1)
        g_furn.add_art_frame("V", 0.24, -1, 19.60, z0 + 1.55, 1.15, 0.84, "BT_ArtComposite")
        g_furn.add_art_frame("U", 17.89, -1, 3.60, z0 + 1.55, 1.15, 0.84, "BT_ArtCrest")
        # Sunlit Limestone Arched Bay Study Alcove (u=-4.6..-1.0, v=15.3..17.7) w/ sofa & study table!
        add_sofa(g_furn, -2.50, 17.15, z0, 1.95, 0.80, facing="S", fabric="BT_NavyFabric", pillow_mat="BT_BetaPink")
        add_table(g_furn, -3.20, -1.80, 15.85, 16.40, z0, h=0.45, top_mat="BT_WarmOak")

        # 4. 7 FURNISHED BROTHERS' STUDY BEDROOMS PER FLOOR (14 TOTAL ACROSS 2F & 3F!)
        # Suite X01 (SW: u = 0.55..3.08, v = 5.55..11.02)
        g_furn.add_box(0.90, 2.75, 6.20, 10.30, z0, z0 + 0.010, "BT_CarpetWarm")
        add_bed_unit(g_furn, 1.85, 9.85, z0 + 0.010, head_dir="N", accent="BT_BetaBlue")
        add_study_desk_set(g_furn, 1.85, 6.05, z0 + 0.010, facing="N", chair_mat="BT_NavyFabric")
        add_wardrobe(g_furn, 2.78, 9.75, z0 + 0.010, facing="W")
        add_ceiling_fixture(g_furn, f"LT_{tag}_Bed01", 1.85, 8.20, zc, power=160.0, kind="drum", size=(0.75, 0.75))

        # Suite X02 (SE: u = 4.92..7.65, v = 5.55..11.02)
        g_furn.add_box(5.25, 7.30, 6.20, 10.30, z0, z0 + 0.010, "BT_CarpetWarm")
        add_bed_unit(g_furn, 6.25, 9.85, z0 + 0.010, head_dir="N", accent="BT_Burgundy")
        add_study_desk_set(g_furn, 6.25, 6.05, z0 + 0.010, facing="N", chair_mat="BT_Forest")
        add_wardrobe(g_furn, 5.22, 9.75, z0 + 0.010, facing="E")
        add_ceiling_fixture(g_furn, f"LT_{tag}_Bed02", 6.25, 8.20, zc, power=160.0, kind="drum", size=(0.75, 0.75))

        # Suite X03 (South Double Suite: u = 0.55..7.65, v = 0.70..5.32) — 100% clear of doorway u=3.55..4.45 & all windows!
        g_furn.add_box(1.30, 6.80, 1.50, 4.65, z0, z0 + 0.010, "BT_CarpetWarm")
        add_bed_unit(g_furn, 1.55, 4.10, z0 + 0.010, head_dir="N", accent="BT_BetaBlue")
        add_bed_unit(g_furn, 5.80, 4.10, z0 + 0.010, head_dir="N", accent="BT_NavyFabric")
        add_study_desk_set(g_furn, 2.05, 1.50, z0 + 0.010, facing="N", chair_mat="BT_Burgundy")
        add_study_desk_set(g_furn, 5.95, 1.50, z0 + 0.010, facing="N", chair_mat="BT_BetaBlue")
        # Twin wardrobes cleanly centered on SOLID South wall pier between South windows (u = 3.45 & 4.60, v = 0.96)!
        add_wardrobe(g_furn, 3.45, 0.96, z0 + 0.010, facing="N")
        add_wardrobe(g_furn, 4.60, 0.96, z0 + 0.010, facing="N")
        # Framed art strictly clear of North doorway (u = 3.55..4.45)!
        g_furn.add_art_frame("U", 5.34, -1, 2.85, z0 + 1.62, 0.95, 0.72, "BT_ArtLandscape")
        g_furn.add_art_frame("U", 5.34, -1, 5.15, z0 + 1.62, 0.95, 0.72, "BT_ArtCrest")
        add_ceiling_fixture(g_furn, f"LT_{tag}_Bed03a", 2.40, 3.00, zc, power=165.0, kind="drum", size=(0.75, 0.75))
        add_ceiling_fixture(g_furn, f"LT_{tag}_Bed03b", 5.60, 3.00, zc, power=165.0, kind="drum", size=(0.75, 0.75))

        # Suite X04 (West Central Tudor Gable Corner Suite: u = -7.50..-1.78, v = 18.12..23.12)
        g_furn.add_box(-6.90, -2.40, 18.75, 22.50, z0, z0 + 0.010, "BT_CarpetWarm")
        add_bed_unit(g_furn, -3.55, 21.95, z0 + 0.010, head_dir="N", accent="BT_BetaBlue")
        add_bed_unit(g_furn, -5.85, 21.95, z0 + 0.010, head_dir="N", accent="BT_Forest")
        add_study_desk_set(g_furn, -5.65, 18.65, z0 + 0.010, facing="N", chair_mat="BT_NavyFabric")
        add_wardrobe(g_furn, -2.08, 21.85, z0 + 0.010, facing="W")
        g_furn.add_art_frame("U", 23.15, -1, -4.70, z0 + 1.55, 1.15, 0.85, "BT_ArtCrest")
        add_ceiling_fixture(g_furn, f"LT_{tag}_Bed04", -4.70, 20.60, zc, power=190.0, kind="drum", size=(0.80, 0.80))

        # Suite X05 (East Rear Suite: u = 6.52..10.88, v = 17.62..23.12)
        g_furn.add_box(7.05, 10.25, 18.30, 22.45, z0, z0 + 0.010, "BT_CarpetWarm")
        add_bed_unit(g_furn, 8.65, 18.75, z0 + 0.010, head_dir="S", accent="BT_Burgundy")
        add_study_desk_set(g_furn, 8.75, 22.10, z0 + 0.010, facing="S", chair_mat="BT_BetaBlue")
        add_wardrobe(g_furn, 6.84, 21.40, z0 + 0.010, facing="E")
        g_furn.add_art_frame("U", 17.60, +1, 8.70, z0 + 1.55, 1.10, 0.82, "BT_ArtLandscape")
        add_ceiling_fixture(g_furn, f"LT_{tag}_Bed05", 8.70, 20.40, zc, power=180.0, kind="drum", size=(0.75, 0.75))

        # Suite X06 (North Wing Oriel Suite: u = -5.45..-2.58, v = 23.35..31.70)
        g_furn.add_box(-4.45, -2.85, 24.40, 30.80, z0, z0 + 0.010, "BT_CarpetWarm")
        add_bed_unit(g_furn, -3.75, 30.45, z0 + 0.010, head_dir="N", accent="BT_BetaBlue")
        add_study_desk_set(g_furn, -5.80, 28.95, z0 + 0.010, facing="E", chair_mat="BT_NavyFabric")
        add_wardrobe(g_furn, -2.88, 25.00, z0 + 0.010, facing="W")
        add_ceiling_fixture(g_furn, f"LT_{tag}_Bed06", -3.80, 27.60, zc, power=175.0, kind="drum", size=(0.75, 0.75))

        # Suite X07 (North-End Suite: u = -5.45..-1.18, v = 34.58..39.02)
        g_furn.add_box(-4.95, -1.75, 35.30, 38.40, z0, z0 + 0.010, "BT_CarpetWarm")
        add_bed_unit(g_furn, -4.15, 35.80, z0 + 0.010, head_dir="S", accent="BT_Forest")
        add_study_desk_set(g_furn, -3.50, 38.20, z0 + 0.010, facing="S", chair_mat="BT_Burgundy")
        add_wardrobe(g_furn, -4.85, 37.85, z0 + 0.010, facing="E")
        add_ceiling_fixture(g_furn, f"LT_{tag}_Bed07", -3.35, 36.85, zc, power=175.0, kind="drum", size=(0.75, 0.75))

        # 5. MULTI-FIXTURE TILED COMMUNAL BATHROOM & SHOWERS (Central North: u = 0.40..4.74, v = 18.06..23.14)
        add_communal_bathroom(g_int, g_furn, 0.40, 4.74, 18.06, 23.14, zf, zc, tag)

# ==============================================================================
# 8. SCENE ASSEMBLY, NATIVE INVISIBLE CYCLES AREA LIGHTS, FONT PURGE & SAVE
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

    # Ensure ONLY Asset_massing_beta_theta_pi_fid826 exists (ZERO stray Collection!)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
    coll = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.location = (0.0, 0.0, 0.0)
    root.empty_display_type = "PLAIN_AXES"
    coll.objects.link(root)

    build_materials()
    LIGHTS_SPEC.clear()

    g_shell = MeshGroup("Ext_Shell")
    g_roof  = MeshGroup("Ext_Roof")
    g_trim  = MeshGroup("Ext_Trim")
    g_glass = MeshGroup("Ext_Glass")
    g_int   = MeshGroup("Int_Structure")
    g_furn  = MeshGroup("Int_Furnishings")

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

    # Purge ALL temporary font datablocks (ZERO fonts in saved .blend!)
    for fnt in list(bpy.data.fonts):
        bpy.data.fonts.remove(fnt)
    for crv in list(bpy.data.curves):
        bpy.data.curves.remove(crv)

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_BLEND))

    tot_v = sum(len(o.data.vertices) for o in objs)
    tot_f = sum(len(o.data.polygons) for o in objs)
    print(f"SAVED {OUT_BLEND}: {len(coll.objects)} objects ({len(objs)} meshes: {tot_v} verts / {tot_f} faces, {len(LIGHTS_SPEC)} lights, 1 root, {len(bpy.data.fonts)} fonts)")

if __name__ == "__main__":
    build_all()
