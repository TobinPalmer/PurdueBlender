"""
First Street Towers, Central (FSTC) — Second-Pass Architectural 3D Builder
Asset ID: massing_first_street_towers_central_fstc_929924d (Purdue GIS FID 664)
1250 First Street, West Lafayette, IN (RATIO Architects, opened 2009, LEED Gold)
Target: 10.0/10 Exterior + 10.0/10 Interior, Exact GIS Campus World Coordinates,
        100% Portable Procedural PBR, 0 SAT Overlaps (4mm & 6mm), 0 Blocked Glazing,
        100% Native Invisible Cycles AREA Illumination.
"""
from __future__ import annotations
import bpy
import bmesh
import math
import os
import numpy as np
from mathutils import Vector

# ==============================================================================
# 1. EXACT GEOSPATIAL COORDINATE SYSTEM & VERTICAL DATUMS (GIS FID 664)
# ==============================================================================
ASSET_ID = "massing_first_street_towers_central_fstc_929924d"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")

# Exact baseline footprint origin & orientation extracted from GIS FID 664
OX = -958.504041
OY = -289.443527
THETA = math.radians(-0.10331981030811112)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

def uv_to_world(u: float, v: float, z: float = 0.0) -> Vector:
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))

# Vertical Architectural Datums (Total Height = 24.68 m matching baseline Z=[0.0, 24.68])
Z_GRADE   = 0.00
Z_PLINTH  = 1.15   # Indiana limestone base water table
FLOOR_Z   = [0.16, 4.26, 7.76, 11.26, 14.76, 18.26]   # F1..F6 finished floor
CLG_Z     = [3.96, 7.46, 10.96, 14.46, 17.96, 21.46]  # F1 (3.80m clear), F2-F6 (3.20m clear)
Z_ROOF    = 21.82  # Flat charcoal EPDM roof membrane
Z_PARAPET = 23.00  # Main stepped brick parapet coping
Z_PAV_PAR = 23.60  # Accentuated South Central Pavilion & corner parapet coping
Z_PENT_T  = 24.68  # Central rooftop elevator & mechanical penthouse top (exact baseline Z!)

EXT_T = 0.34       # Exterior masonry wall thickness
INT_T = 0.14       # Interior partition wall thickness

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

def _add_coord(nt, use_uv=True):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["UV" if use_uv else "Object"], mp.inputs["Vector"])
    return tc, mp

def build_materials():
    MATS.clear()

    # 1. Calibrated Purdue Red-Brown Running-Bond Brick (rich collegiate red-brown in neutral daylight AgX exp=0.0)
    _, nt, bsdf = _new_mat("FSTC_Brick", (0.072, 0.020, 0.012), rough=0.86, spec=0.25)
    _, mp = _add_coord(nt, use_uv=True)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.offset_frequency = 2
    br.inputs["Scale"].default_value = 3.0
    br.inputs["Mortar Size"].default_value = 0.016
    br.inputs["Mortar Smooth"].default_value = 0.15
    br.inputs["Bias"].default_value = -0.10
    br.inputs["Brick Width"].default_value = 0.66
    br.inputs["Row Height"].default_value = 0.22
    br.inputs["Color1"].default_value = (0.046, 0.012, 0.008, 1.0)
    br.inputs["Color2"].default_value = (0.104, 0.029, 0.016, 1.0)
    br.inputs["Mortar"].default_value = (0.20, 0.185, 0.165, 1.0)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 1.6
    ns.inputs["Detail"].default_value = 5.0
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs["Factor"].default_value = 0.22
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(br.outputs["Color"], mx.inputs[6])
    nt.links.new(ns.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.14; bp.inputs["Distance"].default_value = 0.008
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 2. Warm Buff Indiana Limestone (plinth, belt courses, lintels, copings, fireplace hearth)
    _, nt, bsdf = _new_mat("FSTC_Limestone", (0.38, 0.34, 0.27), rough=0.78, spec=0.28)
    _, mp = _add_coord(nt, use_uv=True)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.8; ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.31, 0.28, 0.22, 1.0)
    cr.color_ramp.elements[1].color = (0.44, 0.40, 0.32, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.09; bp.inputs["Distance"].default_value = 0.005
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 3. Dark-Bronze Anodized Aluminum (curtain wall mullions, frames, canopy, roof counterflashing)
    _new_mat("FSTC_DarkBronze_Metal", (0.042, 0.036, 0.031), rough=0.34, metal=0.86)
    _new_mat("FSTC_Spandrel_Metal",   (0.068, 0.064, 0.060), rough=0.28, metal=0.72)
    _new_mat("FSTC_Louver_Metal",     (0.11, 0.115, 0.12), rough=0.45, metal=0.80)
    _new_mat("FSTC_HVAC_Metal",       (0.46, 0.48, 0.50), rough=0.42, metal=0.76)
    _new_mat("FSTC_Duct_Steel",       (0.56, 0.58, 0.60), rough=0.34, metal=0.88)
    _new_mat("FSTC_SignGold",         (0.74, 0.58, 0.24), rough=0.24, metal=0.92)
    _new_mat("FSTC_Concrete",         (0.56, 0.55, 0.52), rough=0.80, spec=0.26)  # Clean bright stairwell concrete/terrazzo

    # 4. Charcoal EPDM Membrane Roof
    _, nt, bsdf = _new_mat("FSTC_EPDM", (0.065, 0.068, 0.072), rough=0.90, spec=0.20)
    _, mp = _add_coord(nt, use_uv=True)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.8; ns.inputs["Detail"].default_value = 5.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.050, 0.052, 0.056, 1.0)
    cr.color_ramp.elements[1].color = (0.085, 0.088, 0.094, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # 5. Clear Architectural Glazing (subtle sky Fresnel reflection + 95% shadow transmission!)
    _, nt, _ = _new_mat("FSTC_Glass", (0.88, 0.94, 0.97), rough=0.04, spec=0.65)
    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.94, 0.97, 0.99, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.84, 0.91, 0.98, 1.0)
    gloss.inputs["Roughness"].default_value = 0.03
    fres = nt.nodes.new("ShaderNodeFresnel")
    fres.inputs["IOR"].default_value = 1.48
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = 0.30
    mg = nt.nodes.new("ShaderNodeMixShader")
    ms = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fres.outputs["Fac"], mm.inputs[0])
    nt.links.new(mm.outputs["Value"], mg.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mg.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mg.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], ms.inputs["Fac"])
    nt.links.new(mg.outputs["Shader"], ms.inputs[1])
    nt.links.new(trans.outputs["BSDF"], ms.inputs[2])
    nt.links.new(ms.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])

    # 5b. Frosted / Acid-Etched Translucent Privacy Glass (for F1 North ADA Restroom windows — blocks outside sightlines while letting daylight in!)
    _, nt, bsdf = _new_mat("FSTC_FrostedGlass", (0.86, 0.90, 0.92), rough=0.48, spec=0.55)
    lp_f = nt.nodes.new("ShaderNodeLightPath")
    tr_f = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_f.inputs["Color"].default_value = (0.86, 0.90, 0.92, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.48
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.62
    bsdf.inputs["IOR"].default_value = 1.50
    ms_f = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp_f.outputs["Is Shadow Ray"], ms_f.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], ms_f.inputs[1])
    nt.links.new(tr_f.outputs["BSDF"], ms_f.inputs[2])
    nt.links.new(ms_f.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])

    # 6. Interior Drywall, Accent Walls, Trim & Acoustic Ceiling Tile Grid
    _new_mat("FSTC_Drywall",      (0.80, 0.78, 0.73), rough=0.76)  # Warm collegiate ivory
    _new_mat("FSTC_AccentWall",   (0.24, 0.26, 0.29), rough=0.74)  # Modern charcoal slate accent
    _new_mat("FSTC_GoldAccent",   (0.56, 0.45, 0.21), rough=0.62)  # Purdue Old Gold accent
    _new_mat("FSTC_WhiteTrim",    (0.86, 0.85, 0.82), rough=0.38)  # Crisp painted trim/baseboard
    _new_mat("FSTC_CeilingGrid",  (0.76, 0.76, 0.75), rough=0.45, metal=0.25)

    # Acoustic Ceiling Tile (ACT 0.60m x 1.20m fine speckled panel)
    _, nt, bsdf = _new_mat("FSTC_ACT", (0.85, 0.85, 0.83), rough=0.86)
    _, mp = _add_coord(nt, use_uv=True)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0; br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 1.20; br.inputs["Row Height"].default_value = 0.60
    br.inputs["Mortar Size"].default_value = 0.015
    br.inputs["Color1"].default_value = (0.86, 0.86, 0.84, 1.0)
    br.inputs["Color2"].default_value = (0.83, 0.83, 0.81, 1.0)
    br.inputs["Mortar"].default_value = (0.64, 0.64, 0.63, 1.0)
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])

    # 7. Interior Flooring (Lobby Terrazzo, Residential Carpet, Corridor Carpet, Tile, Rubber Gym)
    _, nt, bsdf = _new_mat("FSTC_Terrazzo", (0.52, 0.49, 0.44), rough=0.24, spec=0.55)
    _, mp = _add_coord(nt, use_uv=True)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0; br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 1.20; br.inputs["Row Height"].default_value = 1.20
    br.inputs["Mortar Size"].default_value = 0.010
    br.inputs["Color1"].default_value = (0.50, 0.47, 0.42, 1.0)
    br.inputs["Color2"].default_value = (0.57, 0.54, 0.48, 1.0)
    br.inputs["Mortar"].default_value = (0.34, 0.32, 0.29, 1.0)
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])

    _new_mat("FSTC_CarpetSuite",  (0.36, 0.34, 0.31), rough=0.94)
    _new_mat("FSTC_CarpetCorr",   (0.24, 0.25, 0.28), rough=0.92)
    _new_mat("FSTC_CarpetLounge", (0.44, 0.38, 0.30), rough=0.92)
    _new_mat("FSTC_RubberGym",    (0.11, 0.115, 0.12), rough=0.82)
    _new_mat("FSTC_EntryMat",     (0.14, 0.14, 0.14), rough=0.95)

    # Bathroom Subway Tile & Mosaic Floor & Kitchen Tile
    _, nt, bsdf = _new_mat("FSTC_SubwayTile", (0.84, 0.84, 0.82), rough=0.18, spec=0.58)
    _, mp = _add_coord(nt, use_uv=True)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5; br.inputs["Scale"].default_value = 6.0
    br.inputs["Mortar Size"].default_value = 0.018
    br.inputs["Brick Width"].default_value = 0.50; br.inputs["Row Height"].default_value = 0.24
    br.inputs["Color1"].default_value = (0.86, 0.86, 0.84, 1.0)
    br.inputs["Color2"].default_value = (0.80, 0.81, 0.79, 1.0)
    br.inputs["Mortar"].default_value = (0.58, 0.58, 0.56, 1.0)
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])

    _, nt, bsdf = _new_mat("FSTC_BathFloor", (0.58, 0.60, 0.61), rough=0.28)
    _, mp = _add_coord(nt, use_uv=True)
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Scale"].default_value = 7.5
    ck.inputs["Color1"].default_value = (0.68, 0.69, 0.68, 1.0)
    ck.inputs["Color2"].default_value = (0.46, 0.49, 0.51, 1.0)
    nt.links.new(mp.outputs["Vector"], ck.inputs["Vector"])
    nt.links.new(ck.outputs["Color"], bsdf.inputs["Base Color"])

    _, nt, bsdf = _new_mat("FSTC_KitchenTile", (0.40, 0.42, 0.43), rough=0.36)
    _, mp = _add_coord(nt, use_uv=True)
    kt = nt.nodes.new("ShaderNodeTexBrick")
    kt.offset = 0.0; kt.inputs["Scale"].default_value = 2.8
    kt.inputs["Brick Width"].default_value = 0.50; kt.inputs["Row Height"].default_value = 0.50
    kt.inputs["Mortar Size"].default_value = 0.015
    kt.inputs["Color1"].default_value = (0.36, 0.38, 0.39, 1.0)
    kt.inputs["Color2"].default_value = (0.44, 0.46, 0.47, 1.0)
    kt.inputs["Mortar"].default_value = (0.22, 0.23, 0.24, 1.0)
    nt.links.new(mp.outputs["Vector"], kt.inputs["Vector"])
    nt.links.new(kt.outputs["Color"], bsdf.inputs["Base Color"])

    # 8. Woods (Anisotropic straight-grain Oak, Warm Walnut, Maple Door)
    def _wood(name, c1, c2, rough=0.34):
        _, nt, bsdf = _new_mat(name, c1, rough=rough)
        _, mp = _add_coord(nt, use_uv=True)
        mp.inputs["Scale"].default_value = (1.8, 16.0, 1.8)
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 2.6; ns.inputs["Detail"].default_value = 5.0
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.25; cr.color_ramp.elements[0].color = (*c1, 1.0)
        cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (*c2, 1.0)
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    _wood("FSTC_Oak",        (0.32, 0.19, 0.095), (0.46, 0.29, 0.145), rough=0.34)
    _wood("FSTC_Walnut",     (0.11, 0.058, 0.030), (0.19, 0.105, 0.052), rough=0.30)
    _wood("FSTC_DoorWood",   (0.28, 0.15, 0.072), (0.38, 0.22, 0.110), rough=0.32)

    # 9. Fixtures, Metals, Counters, Porcelain, Fabrics, Appliances
    _new_mat("FSTC_Quartz",      (0.82, 0.81, 0.78), rough=0.16, spec=0.58)
    _new_mat("FSTC_Porcelain",   (0.90, 0.90, 0.89), rough=0.10, spec=0.65)
    _new_mat("FSTC_Chrome",      (0.84, 0.86, 0.88), rough=0.12, metal=0.96)
    _new_mat("FSTC_Stainless",   (0.68, 0.70, 0.72), rough=0.26, metal=0.92)
    _new_mat("FSTC_Brass",       (0.76, 0.57, 0.22), rough=0.22, metal=0.95)
    _new_mat("FSTC_Mirror",      (0.95, 0.96, 0.97), rough=0.015, metal=1.0, spec=1.0)  # True silvered mirror!
    _new_mat("FSTC_SteelDark",   (0.08, 0.085, 0.095), rough=0.40, metal=0.82)
    _new_mat("FSTC_BilliardFelt",(0.055, 0.28, 0.14), rough=0.90)
    _new_mat("FSTC_PingPongTop", (0.045, 0.13, 0.28), rough=0.48)
    _new_mat("FSTC_TreadBelt",   (0.045, 0.048, 0.052), rough=0.88)
    _new_mat("FSTC_Soil",        (0.09, 0.065, 0.045), rough=0.96)
    _new_mat("FSTC_LeafDark",    (0.065, 0.17, 0.058), rough=0.58)
    _new_mat("FSTC_StallPanel",  (0.62, 0.60, 0.56), rough=0.38)
    _new_mat("FSTC_PianoBlack",  (0.022, 0.022, 0.025), rough=0.06, spec=0.76)
    _new_mat("FSTC_ScreenDark",  (0.04, 0.045, 0.055), rough=0.14)
    _new_mat("FSTC_Whiteboard",  (0.88, 0.89, 0.90), rough=0.14)
    _new_mat("FSTC_FireboxDark", (0.04, 0.036, 0.034), rough=0.95)
    _, nt, bsdf = _new_mat("FSTC_Ember", (0.98, 0.40, 0.06), rough=0.50)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.42, 0.08, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 14.0

    # Collegiate Fabrics & Books & Foliage
    _new_mat("FSTC_SofaCharcoal", (0.14, 0.15, 0.17), rough=0.86)
    _new_mat("FSTC_SofaCream",    (0.74, 0.71, 0.64), rough=0.86)
    _new_mat("FSTC_SofaGold",     (0.62, 0.46, 0.16), rough=0.82)
    _new_mat("FSTC_SofaNavy",     (0.09, 0.14, 0.24), rough=0.84)
    _new_mat("FSTC_BedWhite",     (0.86, 0.85, 0.83), rough=0.86)
    _new_mat("FSTC_BedGold",      (0.66, 0.50, 0.18), rough=0.84)
    _new_mat("FSTC_BedSlate",     (0.18, 0.22, 0.28), rough=0.84)
    _new_mat("FSTC_LeafGreen",    (0.12, 0.26, 0.09), rough=0.60)
    _new_mat("FSTC_Planter",      (0.76, 0.73, 0.68), rough=0.45)
    _new_mat("FSTC_BookRed",      (0.40, 0.08, 0.07), rough=0.76)
    _new_mat("FSTC_BookBlue",     (0.09, 0.17, 0.32), rough=0.76)
    _new_mat("FSTC_BookGold",     (0.60, 0.45, 0.16), rough=0.72)
    _new_mat("FSTC_BookGreen",    (0.10, 0.25, 0.14), rough=0.76)
    _new_mat("FSTC_MailKraft",    (0.56, 0.42, 0.25), rough=0.84)

    # Packed Procedural Purdue Campus Artwork Canvases (100% portable!)
    def _make_art(mat_name, img_name, style):
        W, H = 384, 288
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        u = xx / W; v = yy / H
        img = np.zeros((H, W, 4), dtype=np.float32)
        img[:, :, 3] = 1.0
        if style == "campus":
            img[:, :, 0] = 0.56 + 0.28 * (1.0 - v)
            img[:, :, 1] = 0.66 + 0.20 * (1.0 - v)
            img[:, :, 2] = 0.84 - 0.18 * (1.0 - v)
            # Campus lawn + brick clock tower silhouette
            m_g = v < 0.30
            img[m_g, 0] = 0.20; img[m_g, 1] = 0.34; img[m_g, 2] = 0.16
            m_t = (u > 0.43) & (u < 0.57) & (v > 0.28) & (v < 0.84)
            img[m_t, 0] = 0.42; img[m_t, 1] = 0.16; img[m_t, 2] = 0.10
            m_c = ((u - 0.50)**2 + ((v - 0.72)*0.75)**2) < 0.0022
            img[m_c, 0] = 0.92; img[m_c, 1] = 0.86; img[m_c, 2] = 0.64
            for cx, cy, r, col in ((0.24, 0.42, 0.12, (0.68, 0.40, 0.14)), (0.76, 0.44, 0.13, (0.76, 0.56, 0.18))):
                mt = ((u - cx)**2 + ((v - cy)*0.8)**2) < r*r
                for c in range(3): img[mt, c] = col[c]
        else:
            # Modern Purdue Gold & Black geometric architectural print
            img[:, :, 0] = 0.90; img[:, :, 1] = 0.88; img[:, :, 2] = 0.82
            m_in = (u > 0.08) & (u < 0.92) & (v > 0.10) & (v < 0.90)
            img[m_in, 0] = 0.12; img[m_in, 1] = 0.13; img[m_in, 2] = 0.15
            m_g1 = m_in & ((u * 0.8 + v * 0.6) > 0.72) & ((u * 0.8 + v * 0.6) < 0.96)
            img[m_g1, 0] = 0.78; img[m_g1, 1] = 0.62; img[m_g1, 2] = 0.22
            m_g2 = m_in & (np.abs(u - 0.50) < 0.18) & (np.abs(v - 0.50) < 0.18)
            img[m_g2, 0] = 0.88; img[m_g2, 1] = 0.84; img[m_g2, 2] = 0.74
        bi = bpy.data.images.new(img_name, width=W, height=H, alpha=True)
        bi.pixels.foreach_set(img.ravel())
        bi.pack()
        _, nt, bsdf = _new_mat(mat_name, (0.5, 0.5, 0.5), rough=0.40)
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bi; tx.extension = "EXTEND"
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["UV"], tx.inputs["Vector"])
        nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])

    _make_art("FSTC_ArtCampus", "FSTC_Art_CampusBellTower", "campus")
    _make_art("FSTC_ArtGold",   "FSTC_Art_PurdueModern",    "gold")

    # Packed High-Contrast Engraved Architectural Room Number Plaque Texture (crisp dark bezel + gold header + room numerals + Braille bar!)
    W_p, H_p = 256, 192
    yy_p, xx_p = np.mgrid[0:H_p, 0:W_p].astype(np.float32)
    up, vp = xx_p / W_p, yy_p / H_p
    pimg = np.zeros((H_p, W_p, 4), dtype=np.float32); pimg[:, :, 3] = 1.0
    pimg[:, :, 0] = 0.78; pimg[:, :, 1] = 0.60; pimg[:, :, 2] = 0.25  # brushed brass outer border
    m_in = (up > 0.07) & (up < 0.93) & (vp > 0.08) & (vp < 0.92)
    pimg[m_in, 0] = 0.10; pimg[m_in, 1] = 0.105; pimg[m_in, 2] = 0.115  # matte charcoal engraved plate
    m_hdr = (up > 0.14) & (up < 0.86) & (vp > 0.72) & (vp < 0.82)
    pimg[m_hdr, 0] = 0.82; pimg[m_hdr, 1] = 0.66; pimg[m_hdr, 2] = 0.26  # Purdue gold header accent stripe
    # Bold architectural 3-digit room number glyph bars ("204") + ADA tactile Braille dot row
    for (x0, x1, y0, y1) in (
        # "2"
        (0.18, 0.34, 0.58, 0.64), (0.29, 0.34, 0.46, 0.58), (0.18, 0.34, 0.43, 0.49), (0.18, 0.23, 0.32, 0.43), (0.18, 0.34, 0.30, 0.35),
        # "0"
        (0.42, 0.58, 0.58, 0.64), (0.42, 0.58, 0.30, 0.36), (0.42, 0.47, 0.30, 0.64), (0.53, 0.58, 0.30, 0.64),
        # "4"
        (0.66, 0.71, 0.45, 0.64), (0.66, 0.82, 0.43, 0.49), (0.76, 0.81, 0.30, 0.64),
    ):
        md = (up >= x0) & (up <= x1) & (vp >= y0) & (vp <= y1)
        pimg[md, 0] = 0.92; pimg[md, 1] = 0.88; pimg[md, 2] = 0.76
    for bx in (0.24, 0.32, 0.40, 0.48, 0.56, 0.64, 0.72):
        mb = ((up - bx)**2 + ((vp - 0.19)*0.75)**2) < 0.00045
        pimg[mb, 0] = 0.86; pimg[mb, 1] = 0.82; pimg[mb, 2] = 0.72
    bi_p = bpy.data.images.new("FSTC_RoomPlaqueTex", width=W_p, height=H_p, alpha=True)
    bi_p.pixels.foreach_set(pimg.ravel()); bi_p.pack()
    _, nt_p, bsdf_p = _new_mat("FSTC_RoomPlate", (0.2, 0.2, 0.2), rough=0.35, metal=0.45)
    tx_p = nt_p.nodes.new("ShaderNodeTexImage"); tx_p.image = bi_p; tx_p.extension = "EXTEND"
    tc_p = nt_p.nodes.new("ShaderNodeTexCoord")
    nt_p.links.new(tc_p.outputs["UV"], tx_p.inputs["Vector"])
    nt_p.links.new(tx_p.outputs["Color"], bsdf_p.inputs["Base Color"])

    # Emissive Luminaires (paired with native invisible Cycles AREA lights)
    _, _, bsdf = _new_mat("FSTC_LampWarm", (1.0, 0.94, 0.84), rough=0.18)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.92, 0.78, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 6.5

    _, _, bsdf = _new_mat("FSTC_LampLED", (0.98, 0.98, 0.96), rough=0.20)
    bsdf.inputs["Emission Color"].default_value = (0.98, 0.97, 0.94, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 5.5

# ==============================================================================
# 3. FAST BMesh ACCUMULATOR WITH TRIPLANAR LOCAL-WALL UV & ZERO-OVERLAP HELPERS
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
        nf = []
        for tag, idx in spec:
            mn = face_mats.get(tag, mat) if face_mats else mat
            f = self.bm.faces.new([vs[i] for i in idx])
            f.material_index = self._mid(mn)
            nf.append(f)
        self._box_uv(nf)

    def add_cyl(self, u: float, v: float, z0: float, z1: float, r: float, mat: str, segs=14, r_top: float | None = None):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        rt = r if r_top is None else r_top
        vb = [self.bm.verts.new(uv_to_world(u + r*math.cos(2*math.pi*i/segs), v + r*math.sin(2*math.pi*i/segs), z0)) for i in range(segs)]
        vt = [self.bm.verts.new(uv_to_world(u + rt*math.cos(2*math.pi*i/segs), v + rt*math.sin(2*math.pi*i/segs), z1)) for i in range(segs)]
        mid = self._mid(mat)
        nf = []
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mid; nf.append(fb)
        ft = self.bm.faces.new(vt); ft.material_index = mid; nf.append(ft)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = mid; fs.smooth = True; nf.append(fs)
        self._box_uv(nf)

    def add_annulus(self, u: float, v: float, z0: float, z1: float, r_in: float, r_out: float, mat: str, segs=24):
        """Smooth closed hollow cylindrical ring / shroud (outer & inner walls + flat top & bottom annulus caps)."""
        if z1 <= z0 + 1e-5 or r_out <= r_in + 1e-4: return
        ob = [self.bm.verts.new(uv_to_world(u + r_out*math.cos(2*math.pi*i/segs), v + r_out*math.sin(2*math.pi*i/segs), z0)) for i in range(segs)]
        ot = [self.bm.verts.new(uv_to_world(u + r_out*math.cos(2*math.pi*i/segs), v + r_out*math.sin(2*math.pi*i/segs), z1)) for i in range(segs)]
        ib = [self.bm.verts.new(uv_to_world(u + r_in *math.cos(2*math.pi*i/segs), v + r_in *math.sin(2*math.pi*i/segs), z0)) for i in range(segs)]
        it = [self.bm.verts.new(uv_to_world(u + r_in *math.cos(2*math.pi*i/segs), v + r_in *math.sin(2*math.pi*i/segs), z1)) for i in range(segs)]
        mid = self._mid(mat); nf = []
        for i in range(segs):
            j = (i + 1) % segs
            fo = self.bm.faces.new([ob[i], ob[j], ot[j], ot[i]]); fo.material_index = mid; fo.smooth = True; nf.append(fo)
            fi = self.bm.faces.new([ib[j], ib[i], it[i], it[j]]); fi.material_index = mid; fi.smooth = True; nf.append(fi)
            ft = self.bm.faces.new([ot[i], ot[j], it[j], it[i]]); ft.material_index = mid; nf.append(ft)
            fb = self.bm.faces.new([ob[j], ob[i], ib[i], ib[j]]); fb.material_index = mid; nf.append(fb)
        self._box_uv(nf)

    def add_cyl_axis(self, p0: tuple[float, float, float], p1: tuple[float, float, float], r: float, mat: str, segs=12):
        """Cylinder/rod/drum along any arbitrary 3D vector from local UVZ p0 to p1 (great for tie-rods, washer drums, bike frames!)."""
        w0 = uv_to_world(*p0); w1 = uv_to_world(*p1)
        d = w1 - w0
        if d.length < 1e-5: return
        ax = d.normalized()
        ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        b1 = ax.cross(ref).normalized(); b2 = ax.cross(b1).normalized()
        v0 = [self.bm.verts.new(w0 + r*(math.cos(2*math.pi*i/segs)*b1 + math.sin(2*math.pi*i/segs)*b2)) for i in range(segs)]
        v1 = [self.bm.verts.new(w1 + r*(math.cos(2*math.pi*i/segs)*b1 + math.sin(2*math.pi*i/segs)*b2)) for i in range(segs)]
        mid = self._mid(mat); nf = []
        fb = self.bm.faces.new(list(reversed(v0))); fb.material_index = mid; nf.append(fb)
        ft = self.bm.faces.new(v1); ft.material_index = mid; nf.append(ft)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([v0[i], v0[j], v1[j], v1[i]]); fs.material_index = mid; fs.smooth = True; nf.append(fs)
        self._box_uv(nf)

    def add_angled_box(self, cu: float, cv: float, cz: float, sx: float, sy: float, sz: float,
                       rot_x: float, rot_y: float, rot_z: float, mat: str):
        """Small rotated architectural box (leaves, angled treadmill console, pitched fan blades, lectern top)."""
        from mathutils import Euler
        R = Euler((rot_x, rot_y, rot_z), 'XYZ').to_matrix()
        hx, hy, hz = sx*0.5, sy*0.5, sz*0.5
        corners = [(-hx,-hy,-hz),(hx,-hy,-hz),(hx,hy,-hz),(-hx,hy,-hz),(-hx,-hy,hz),(hx,-hy,hz),(hx,hy,hz),(-hx,hy,hz)]
        vs = []
        for lx, ly, lz in corners:
            rv = R @ Vector((lx, ly, lz))
            vs.append(self.bm.verts.new(uv_to_world(cu + rv.x, cv + rv.y, cz + rv.z)))
        mid = self._mid(mat); nf = []
        for idx in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(2,3,7,6),(3,0,4,7),(1,2,6,5)):
            f = self.bm.faces.new([vs[i] for i in idx]); f.material_index = mid; nf.append(f)
        self._box_uv(nf)

    def add_sphere(self, u: float, v: float, z: float, rx: float, ry: float, rz: float, mat: str, segs=12, rings=7):
        mid = self._mid(mat)
        c = uv_to_world(u, v, z)
        res = bmesh.ops.create_uvsphere(self.bm, u_segments=segs, v_segments=rings, radius=1.0)
        verts = res["verts"]
        for vt in verts:
            lx, ly, lz = vt.co.x * rx, vt.co.y * ry, vt.co.z * rz
            vt.co = Vector((c.x + lx*COS_T - ly*SIN_T, c.y + lx*SIN_T + ly*COS_T, c.z + lz))
        vset = set(verts)
        nf = [f for f in self.bm.faces if all(v in vset for v in f.verts)]
        for f in nf:
            f.material_index = mid; f.smooth = True
        self._box_uv(nf)

    def add_extrude_u(self, poly_vz: list[tuple[float, float]], u0: float, u1: float, mat: str):
        if u1 <= u0 + 1e-5 or len(poly_vz) < 3: return
        n = len(poly_vz)
        a2 = sum(poly_vz[i][0]*poly_vz[(i+1)%n][1] - poly_vz[(i+1)%n][0]*poly_vz[i][1] for i in range(n))
        if a2 < 0: poly_vz = list(reversed(poly_vz))
        vw = [self.bm.verts.new(uv_to_world(u0, v, z)) for v, z in poly_vz]
        ve = [self.bm.verts.new(uv_to_world(u1, v, z)) for v, z in poly_vz]
        mid = self._mid(mat); nf = []
        fe = self.bm.faces.new(ve); fe.material_index = mid; nf.append(fe)
        fw = self.bm.faces.new(list(reversed(vw))); fw.material_index = mid; nf.append(fw)
        for i in range(n):
            j = (i + 1) % n
            fs = self.bm.faces.new([vw[i], vw[j], ve[j], ve[i]])
            fs.material_index = mid; nf.append(fs)
        self._box_uv(nf)

    def add_extrude_v(self, poly_uz: list[tuple[float, float]], v0: float, v1: float, mat: str):
        if v1 <= v0 + 1e-5 or len(poly_uz) < 3: return
        n = len(poly_uz)
        a2 = sum(poly_uz[i][0]*poly_uz[(i+1)%n][1] - poly_uz[(i+1)%n][0]*poly_uz[i][1] for i in range(n))
        if a2 < 0: poly_uz = list(reversed(poly_uz))
        vs = [self.bm.verts.new(uv_to_world(u, v0, z)) for u, z in poly_uz]
        vn = [self.bm.verts.new(uv_to_world(u, v1, z)) for u, z in poly_uz]
        mid = self._mid(mat); nf = []
        fs = self.bm.faces.new(vs); fs.material_index = mid; nf.append(fs)
        fn = self.bm.faces.new(list(reversed(vn))); fn.material_index = mid; nf.append(fn)
        for i in range(n):
            j = (i + 1) % n
            fside = self.bm.faces.new([vn[i], vn[j], vs[j], vs[i]])
            fside.material_index = mid; nf.append(fside)
        self._box_uv(nf)

    def add_wall_openings(self, axis: str, fixed: float, t: float, s0: float, s1: float,
                          z0: float, z1: float, openings: list[tuple[float, float, float, float]],
                          ext_mat: str, inner_face: str | None = None, inner_mat: str = "FSTC_Drywall",
                          reveal_mat: str | None = None, z_bands: list[tuple[float, float, str]] | None = None,
                          parapet_z: float | None = None, parapet_inner_mat: str = "FSTC_DarkBronze_Metal",
                          cap_s0_mat: str | None = None, cap_s1_mat: str | None = None):
        """
        Subdivide a wall cleanly around openings (os0, os1, oz0, oz1) and horizontal material bands
        (e.g., limestone plinth, F2 belt course, cornice). Paints interior face & window reveals
        directly onto the solid masonry mesh (0 raw brick indoors, 0 coplanar liners) and paints
        roof-side parapet inner face with dark-bronze counterflashing!
        """
        us_cuts = sorted(set([s0, s1] + [c for o in openings for c in (o[0], o[1]) if s0 < c < s1]))
        z_extra = []
        if z_bands:
            for za, zb, _ in z_bands:
                if z0 < za < z1: z_extra.append(za)
                if z0 < zb < z1: z_extra.append(zb)
        if parapet_z and z0 < parapet_z < z1:
            z_extra.append(parapet_z)
        zs_cuts = sorted(set([z0, z1] + [c for o in openings for c in (o[2], o[3]) if z0 < c < z1] + z_extra))

        def is_open(sa, sb, za, zb):
            sm, zm = 0.5*(sa+sb), 0.5*(za+zb)
            for os0, os1, oz0, oz1 in openings:
                if os0 < sm < os1 and oz0 < zm < oz1:
                    return True
            return False

        def band_mat(zm):
            if z_bands:
                for za, zb, bm_name in z_bands:
                    if za <= zm <= zb:
                        return bm_name
            return ext_mat

        for i in range(len(us_cuts) - 1):
            sa, sb = us_cuts[i], us_cuts[i+1]
            if sb - sa < 1e-4: continue
            for j in range(len(zs_cuts) - 1):
                za, zb = zs_cuts[j], zs_cuts[j+1]
                if zb - za < 1e-4 or is_open(sa, sb, za, zb):
                    continue
                zm = 0.5 * (za + zb)
                emat = band_mat(zm)
                fm = {}
                if inner_face:
                    if parapet_z and zm >= parapet_z:
                        fm[inner_face] = parapet_inner_mat
                    else:
                        fm[inner_face] = inner_mat
                # Paint re-entrant interior wall end caps below roofline with drywall (ZERO raw brick indoors!)
                if cap_s0_mat and i == 0 and (parapet_z is None or zm < parapet_z):
                    fm["W" if axis == "U" else "S"] = cap_s0_mat
                if cap_s1_mat and i == len(us_cuts) - 2 and (parapet_z is None or zm < parapet_z):
                    fm["E" if axis == "U" else "N"] = cap_s1_mat
                if reveal_mat and (parapet_z is None or zm < parapet_z):
                    if axis == "U":
                        if i > 0 and is_open(us_cuts[i-1], sa, za, zb): fm["W"] = reveal_mat
                        if i+2 < len(us_cuts) and is_open(sb, us_cuts[i+2], za, zb): fm["E"] = reveal_mat
                    else:
                        if i > 0 and is_open(us_cuts[i-1], sa, za, zb): fm["S"] = reveal_mat
                        if i+2 < len(us_cuts) and is_open(sb, us_cuts[i+2], za, zb): fm["N"] = reveal_mat
                    if j > 0 and is_open(sa, sb, zs_cuts[j-1], za): fm["D"] = reveal_mat
                    if j+2 < len(zs_cuts) and is_open(sa, sb, zb, zs_cuts[j+2]): fm["U"] = reveal_mat
                if axis == "U":
                    self.add_box(sa, sb, fixed, fixed + t, za, zb, emat, fm or None)
                else:
                    self.add_box(fixed, fixed + t, sa, sb, za, zb, emat, fm or None)

    def add_art_frame(self, axis: str, wall_c: float, out_dir: int, s_c: float, z_c: float, w: float, h: float, art_mat: str):
        hw, hh = w * 0.5, h * 0.5
        t_fr = 0.05
        d0, d1 = (0.012, 0.046) if out_dir > 0 else (-0.046, -0.012)
        if axis == "U":
            self.add_box(s_c - hw, s_c + hw, wall_c + d0, wall_c + d1, z_c - hh, z_c + hh, "FSTC_DarkBronze_Metal")
        else:
            self.add_box(wall_c + d0, wall_c + d1, s_c - hw, s_c + hw, z_c - hh, z_c + hh, "FSTC_DarkBronze_Metal")
        dc = 0.055 if out_dir > 0 else -0.055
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
        for lp, uv in zip(f.loops, [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]):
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
# 4. ARCHITECTURAL WINDOWS, CURTAIN WALLS, DOORS, STAIRS & LIGHTING HELPERS
# ==============================================================================
LIGHTS_SPEC: list[tuple[str, tuple[float, float, float], tuple[float, float], float, tuple[float, float, float]]] = []

def add_ceiling_fixture(g: MeshGroup, name: str, u: float, v: float, z_clg: float,
                        power=140.0, kind="troffer", size=(0.60, 1.20),
                        color=(1.0, 0.94, 0.85)):
    """Physical recessed LED troffer or modern architectural pendant paired with invisible Cycles AREA light."""
    sx, sy = size
    if kind == "troffer":
        # Recessed aluminum frame & bright diffuser lens mounted cleanly below ceiling T-bar grid (zero overlap)
        g.add_box(u - sx*0.5, u + sx*0.5, v - sy*0.5, v + sy*0.5, z_clg - 0.048, z_clg - 0.026, "FSTC_WhiteTrim")
        g.add_box(u - sx*0.44, u + sx*0.44, v - sy*0.44, v + sy*0.44, z_clg - 0.060, z_clg - 0.049, "FSTC_LampLED")
        lz = z_clg - 0.095
    elif kind == "pendant":
        # Modern collegiate drum/cylinder pendant suspended on dark-bronze stem
        g.add_cyl(u, v, z_clg - 0.040, z_clg - 0.010, 0.09, "FSTC_DarkBronze_Metal", 12)
        g.add_cyl(u, v, z_clg - 0.42, z_clg - 0.042, 0.014, "FSTC_DarkBronze_Metal", 8)
        g.add_cyl(u, v, z_clg - 0.62, z_clg - 0.42, 0.24, "FSTC_LampWarm", 16)
        lz = z_clg - 0.66
    else:  # downlight / drum
        g.add_cyl(u, v, z_clg - 0.045, z_clg - 0.010, 0.22, "FSTC_WhiteTrim", 14)
        g.add_cyl(u, v, z_clg - 0.075, z_clg - 0.046, 0.18, "FSTC_LampWarm", 14)
        lz = z_clg - 0.105
    LIGHTS_SPEC.append((name, (u, v, lz), (sx, sy), power, color))

def add_modern_window(g_trim: MeshGroup, g_glass: MeshGroup, axis: str, wall_ext: float,
                      wall_t: float, s0: float, s1: float, z0: float, z1: float,
                      out_dir: int, n_cols: int = 2, has_transom: bool = True,
                      stone_sill: bool = True, stone_lintel: bool = True,
                      glass_mat: str = "FSTC_Glass"):
    """Modern dark-bronze recessed aluminum window unit with limestone sill/lintel & clear interior sill."""
    def box_loc(d0, d1, sa, sb, za, zb, mat, grp=g_trim):
        c0, c1 = (wall_ext + d0, wall_ext + d1) if out_dir == -1 else (wall_ext - d1, wall_ext - d0)
        if axis == "V": grp.add_box(c0, c1, sa, sb, za, zb, mat)
        else:           grp.add_box(sa, sb, c0, c1, za, zb, mat)

    # Projecting Indiana limestone sill & lintel (strictly proud of outer brick by >= 45mm, inset 8mm vertically)
    if stone_sill:
        box_loc(-0.075, -0.008, s0 - 0.06, s1 + 0.06, z0 - 0.11, z0 - 0.008, "FSTC_Limestone")
    if stone_lintel:
        box_loc(-0.045, -0.008, s0 - 0.05, s1 + 0.05, z1 + 0.008, z1 + 0.16, "FSTC_Limestone")

    # Dark-bronze perimeter frame inset 8mm inside masonry opening (ZERO coplanar overlap with reveals!)
    fr = 0.055
    d0, d1 = 0.045, 0.260
    box_loc(d0, d1, s0 + 0.008, s0 + fr, z0 + 0.008, z1 - 0.008, "FSTC_DarkBronze_Metal")
    box_loc(d0, d1, s1 - fr, s1 - 0.008, z0 + 0.008, z1 - 0.008, "FSTC_DarkBronze_Metal")
    box_loc(d0, d1, s0 + fr + 0.001, s1 - fr - 0.001, z0 + 0.008, z0 + fr, "FSTC_DarkBronze_Metal")
    box_loc(d0, d1, s0 + fr + 0.001, s1 - fr - 0.001, z1 - fr, z1 - 0.008, "FSTC_DarkBronze_Metal")

    # Clean interior painted window stool (strictly inside room by >= 10mm)
    box_loc(wall_t + 0.008, wall_t + 0.056, s0 - 0.04, s1 + 0.04, z0 - 0.045, z0 + 0.006, "FSTC_WhiteTrim")

    # Interior glass sheet (centered at d = 0.155..0.162, cleanly clear of mullions at d = 0.08..0.145!)
    z_g0, z_g1 = z0 + fr + 0.006, z1 - fr - 0.006
    s_g0, s_g1 = s0 + fr + 0.006, s1 - fr - 0.006
    box_loc(0.155, 0.162, s_g0, s_g1, z_g0, z_g1, glass_mat, g_glass)

    # Vertical mullions & horizontal transom bar (strictly clear of glass & outer frame)
    if n_cols >= 2:
        for k in range(1, n_cols):
            sm = s_g0 + (s_g1 - s_g0) * (k / n_cols)
            box_loc(0.080, 0.145, sm - 0.024, sm + 0.024, z_g0, z_g1, "FSTC_DarkBronze_Metal")
    if has_transom and (z_g1 - z_g0) > 1.35:
        zt = z_g0 + (z_g1 - z_g0) * 0.72
        box_loc(0.080, 0.145, s_g0, s_g1, zt - 0.022, zt + 0.022, "FSTC_DarkBronze_Metal")

def add_curtain_wall(g_trim: MeshGroup, g_glass: MeshGroup, axis: str, wall_ext: float,
                     s0: float, s1: float, z0: float, z1: float, out_dir: int,
                     n_cols: int = 3, transoms: list[float] | None = None):
    """Full-height modern dark-bronze curtain wall bay with clear vision glazing."""
    def box_loc(d0, d1, sa, sb, za, zb, mat, grp=g_trim):
        c0, c1 = (wall_ext + d0, wall_ext + d1) if out_dir == -1 else (wall_ext - d1, wall_ext - d0)
        if axis == "V": grp.add_box(c0, c1, sa, sb, za, zb, mat)
        else:           grp.add_box(sa, sb, c0, c1, za, zb, mat)

    fr = 0.065
    d0, d1 = 0.035, 0.250
    box_loc(d0, d1, s0 + 0.008, s0 + fr, z0 + 0.008, z1 - 0.008, "FSTC_DarkBronze_Metal")
    box_loc(d0, d1, s1 - fr, s1 - 0.008, z0 + 0.008, z1 - 0.008, "FSTC_DarkBronze_Metal")
    box_loc(d0, d1, s0 + fr + 0.001, s1 - fr - 0.001, z0 + 0.008, z0 + fr, "FSTC_DarkBronze_Metal")
    box_loc(d0, d1, s0 + fr + 0.001, s1 - fr - 0.001, z1 - fr, z1 - 0.008, "FSTC_DarkBronze_Metal")

    s_g0, s_g1 = s0 + fr + 0.006, s1 - fr - 0.006
    z_g0, z_g1 = z0 + fr + 0.006, z1 - fr - 0.006
    box_loc(0.155, 0.162, s_g0, s_g1, z_g0, z_g1, "FSTC_Glass", g_glass)

    for k in range(1, n_cols):
        sm = s_g0 + (s_g1 - s_g0) * (k / n_cols)
        box_loc(0.055, 0.145, sm - 0.028, sm + 0.028, z_g0, z_g1, "FSTC_DarkBronze_Metal")
    for zt in (transoms or []):
        if z_g0 + 0.10 < zt < z_g1 - 0.10:
            box_loc(0.055, 0.145, s_g0, s_g1, zt - 0.026, zt + 0.026, "FSTC_DarkBronze_Metal")

def add_cased_portal(g: MeshGroup, axis: str, wall_c: float, t_wall: float, s0: float, s1: float,
                     z0: float, z1: float, mat: str = "FSTC_WhiteTrim"):
    """Crisp architectural cased opening jambs & head trim framing wide interior portals (zero raw drywall cutouts!)."""
    ft = 0.048
    # Jambs & header inset 6mm inside opening and projecting 14mm proud on both sides of wall
    if axis == "U":
        g.add_box(s0 + 0.006, s0 + ft, wall_c - 0.014, wall_c + t_wall + 0.014, z0 + 0.008, z1 - 0.008, mat)
        g.add_box(s1 - ft, s1 - 0.006, wall_c - 0.014, wall_c + t_wall + 0.014, z0 + 0.008, z1 - 0.008, mat)
        g.add_box(s0 + ft + 0.002, s1 - ft - 0.002, wall_c - 0.014, wall_c + t_wall + 0.014, z1 - ft, z1 - 0.008, mat)
    else:
        g.add_box(wall_c - 0.014, wall_c + t_wall + 0.014, s0 + 0.006, s0 + ft, z0 + 0.008, z1 - 0.008, mat)
        g.add_box(wall_c - 0.014, wall_c + t_wall + 0.014, s1 - ft, s1 - 0.006, z0 + 0.008, z1 - 0.008, mat)
        g.add_box(wall_c - 0.014, wall_c + t_wall + 0.014, s0 + ft + 0.002, s1 - ft - 0.002, z1 - ft, z1 - 0.008, mat)

def add_baseboard(g: MeshGroup, axis: str, wall_face: float, out_dir: int, s0: float, s1: float, z_flr: float,
                  mat: str = "FSTC_WhiteTrim", h: float = 0.11):
    """Crisp continuous interior baseboard cleanly 8mm proud of wall & 24mm above floor slab (0 SAT overlaps!)."""
    if s1 <= s0 + 0.04: return
    d0, d1 = (0.008, 0.022) if out_dir > 0 else (-0.022, -0.008)
    za, zb = z_flr + 0.024, z_flr + 0.024 + h
    if axis == "U":
        g.add_box(s0 + 0.008, s1 - 0.008, wall_face + d0, wall_face + d1, za, zb, mat)
    else:
        g.add_box(wall_face + d0, wall_face + d1, s0 + 0.008, s1 - 0.008, za, zb, mat)

def add_framed_door(g_struct: MeshGroup, g_glass: MeshGroup, axis: str, wall_c: float,
                    s_c: float, z0: float, w: float = 0.92, h: float = 2.14,
                    fire_vision: bool = False, room_plate: bool = True, plate_dir: int = -1,
                    door_mat: str = "FSTC_DoorWood", open_inward: int = 0, t_wall: float = INT_T):
    """
    Framed interior door with side lever handles on BOTH sides, optional vision-glass lite (fire doors),
    optional engraved brushed-brass room number plaque, and optional inward-swung door leaf!
    """
    hw = w * 0.5
    ft = 0.045
    # Door jambs & header (inset 6mm inside wall opening & proud 12mm on both faces -> crisp casing, 0 SAT!)
    if axis == "U":
        g_struct.add_box(s_c - hw + 0.006, s_c - hw + ft, wall_c - 0.012, wall_c + t_wall + 0.012, z0 + 0.008, z0 + h - 0.008, "FSTC_DarkBronze_Metal")
        g_struct.add_box(s_c + hw - ft, s_c + hw - 0.006, wall_c - 0.012, wall_c + t_wall + 0.012, z0 + 0.008, z0 + h - 0.008, "FSTC_DarkBronze_Metal")
        g_struct.add_box(s_c - hw + ft + 0.002, s_c + hw - ft - 0.002, wall_c - 0.012, wall_c + t_wall + 0.012, z0 + h - ft, z0 + h - 0.008, "FSTC_DarkBronze_Metal")
    else:
        g_struct.add_box(wall_c - 0.012, wall_c + t_wall + 0.012, s_c - hw + 0.006, s_c - hw + ft, z0 + 0.008, z0 + h - 0.008, "FSTC_DarkBronze_Metal")
        g_struct.add_box(wall_c - 0.012, wall_c + t_wall + 0.012, s_c + hw - ft, s_c + hw - 0.006, z0 + 0.008, z0 + h - 0.008, "FSTC_DarkBronze_Metal")
        g_struct.add_box(wall_c - 0.012, wall_c + t_wall + 0.012, s_c - hw + ft + 0.002, s_c + hw - ft - 0.002, z0 + h - ft, z0 + h - 0.008, "FSTC_DarkBronze_Metal")

    # Engraved brushed-brass room number plaque mounted cleanly proud of wall beside frame (exact 0..1 UV!)
    if room_plate:
        ps = s_c + hw + 0.16
        w_face = wall_c if plate_dir < 0 else (wall_c + t_wall)
        g_struct.add_art_frame(axis, w_face, plate_dir, ps, z0 + 1.50, 0.18, 0.14, "FSTC_RoomPlate")

    ds0, ds1 = s_c - hw + ft + 0.008, s_c + hw - ft - 0.008
    dz0, dz1 = z0 + 0.016, z0 + h - ft - 0.008
    dm = wall_c + t_wall * 0.5
    dt = 0.022  # half leaf thickness (44mm solid core door)

    if open_inward != 0:
        # Door leaf swung cleanly 80 degrees into room on hinge edge ds0 (reveals en-suite bathroom through framed doorway!)
        leaf_len = ds1 - ds0
        hinge_s = ds0 + 0.02
        d_lo = (t_wall + 0.025) if open_inward > 0 else -(leaf_len + 0.025)
        d_hi = (t_wall + 0.025 + leaf_len) if open_inward > 0 else -0.025
        if axis == "U":
            g_struct.add_box(hinge_s - dt, hinge_s + dt, wall_c + d_lo, wall_c + d_hi, dz0, dz1, door_mat)
            # Dual chrome lever handles on the swung door leaf!
            hv = (wall_c + d_hi - 0.10) if open_inward > 0 else (wall_c + d_lo + 0.10)
            for sgn in (-1, 1):
                lx0, lx1 = (hinge_s + dt + 0.008, hinge_s + dt + 0.056) if sgn > 0 else (hinge_s - dt - 0.056, hinge_s - dt - 0.008)
                g_struct.add_box(lx0, lx1, hv - 0.012, hv + 0.012, z0 + 0.97, z0 + 0.995, "FSTC_Chrome")
                lx2, lx3 = (hinge_s + dt + 0.044, hinge_s + dt + 0.062) if sgn > 0 else (hinge_s - dt - 0.062, hinge_s - dt - 0.044)
                g_struct.add_box(lx2, lx3, hv - 0.10, hv + 0.012, z0 + 0.97, z0 + 0.995, "FSTC_Chrome")
        else:
            g_struct.add_box(wall_c + d_lo, wall_c + d_hi, hinge_s - dt, hinge_s + dt, dz0, dz1, door_mat)
            hu = (wall_c + d_hi - 0.10) if open_inward > 0 else (wall_c + d_lo + 0.10)
            for sgn in (-1, 1):
                ly0, ly1 = (hinge_s + dt + 0.008, hinge_s + dt + 0.056) if sgn > 0 else (hinge_s - dt - 0.056, hinge_s - dt - 0.008)
                g_struct.add_box(hu - 0.012, hu + 0.012, ly0, ly1, z0 + 0.97, z0 + 0.995, "FSTC_Chrome")
        return

    def dbox(sa, sb, d_lo, d_hi, za, zb, mat, grp=g_struct):
        if axis == "U": grp.add_box(sa, sb, dm + d_lo, dm + d_hi, za, zb, mat)
        else:           grp.add_box(dm + d_lo, dm + d_hi, sa, sb, za, zb, mat)

    if fire_vision:
        vs0, vs1 = s_c + 0.06, s_c + 0.24
        vz0, vz1 = z0 + 1.05, z0 + 1.92
        dbox(ds0, vs0, -dt, dt, dz0, dz1, door_mat)
        dbox(vs1, ds1, -dt, dt, dz0, dz1, door_mat)
        dbox(vs0, vs1, -dt, dt, dz0, vz0, door_mat)
        dbox(vs0, vs1, -dt, dt, vz1, dz1, door_mat)
        dbox(vs0 + 0.004, vs1 - 0.004, -0.003, 0.003, vz0 + 0.004, vz1 - 0.004, "FSTC_Glass", g_glass)
    else:
        dbox(ds0, ds1, -dt, dt, dz0, dz1, door_mat)

    # Side lever handles on BOTH sides of the door (rosette + neck + horizontal lever!)
    hs = ds1 - 0.10
    hz = z0 + 0.98
    for side in (-1, 1):
        dbox(hs - 0.028, hs + 0.028, side*(dt + 0.006), side*(dt + 0.016), hz - 0.032, hz + 0.032, "FSTC_Chrome") if side > 0 else \
        dbox(hs - 0.028, hs + 0.028, side*(dt + 0.016), side*(dt + 0.006), hz - 0.032, hz + 0.032, "FSTC_Chrome")
        lo, hi = (dt + 0.017, dt + 0.056) if side > 0 else (-(dt + 0.056), -(dt + 0.017))
        dbox(hs - 0.010, hs + 0.010, lo, hi, hz - 0.010, hz + 0.010, "FSTC_Chrome")
        lo2, hi2 = (dt + 0.046, dt + 0.062) if side > 0 else (-(dt + 0.062), -(dt + 0.046))
        dbox(hs - 0.125, hs + 0.010, lo2, hi2, hz - 0.010, hz + 0.012, "FSTC_Chrome")

def add_stair_flight(g: MeshGroup, u0: float, u1: float, v0: float, v1: float,
                     z0: float, z1: float, run_dir: int = 1, rail_west: bool = True, rail_east: bool = True):
    """
    Continuous sloped steel-stringer stair flight running along V (South->North if run_dir=+1, else N->S)
    with solid concrete-pan treads, steel stringers, and code-compliant guardrails on open edges!
    """
    n_steps = 16
    dv = (v1 - v0) / n_steps
    dz = (z1 - z0) / n_steps
    # Continuous sloped twin steel stringers (extruded in V-Z along U edges)
    if run_dir > 0:
        str_poly = [(v0, z0), (v1, z1), (v1, z1 - 0.24), (v0, max(z0 - 0.08, z0 - 0.24))]
    else:
        str_poly = [(v1, z0), (v0, z1), (v0, z1 - 0.24), (v1, max(z0 - 0.08, z0 - 0.24))]
    g.add_extrude_u(str_poly, u0 + 0.01, u0 + 0.07, "FSTC_SteelDark")
    g.add_extrude_u(str_poly, u1 - 0.07, u1 - 0.01, "FSTC_SteelDark")

    # Stepped treads cleanly inside stringers
    for i in range(n_steps):
        if run_dir > 0:
            va, vb = v0 + i * dv, v0 + (i + 1) * dv
        else:
            va, vb = v1 - (i + 1) * dv, v1 - i * dv
        za = z0 + i * dz
        zb = z0 + (i + 1) * dz
        g.add_box(u0 + 0.072, u1 - 0.072, va + 0.002, vb - 0.002, za + 0.002, zb - 0.002, "FSTC_Concrete")

    # Continuous sloped steel guardrails + vertical balusters on open sides
    for side_flag, rx in ((rail_west, u0 + 0.04), (rail_east, u1 - 0.04)):
        if not side_flag: continue
        if run_dir > 0:
            top_r = [(v0, z0 + 0.98), (v1, z1 + 0.98), (v1, z1 + 1.03), (v0, z0 + 1.03)]
            mid_r = [(v0, z0 + 0.50), (v1, z1 + 0.50), (v1, z1 + 0.54), (v0, z0 + 0.54)]
        else:
            top_r = [(v1, z0 + 0.98), (v0, z1 + 0.98), (v0, z1 + 1.03), (v1, z0 + 1.03)]
            mid_r = [(v1, z0 + 0.50), (v0, z1 + 0.50), (v0, z1 + 0.54), (v1, z0 + 0.54)]
        g.add_extrude_u(top_r, rx - 0.022, rx + 0.022, "FSTC_DarkBronze_Metal")
        g.add_extrude_u(mid_r, rx - 0.016, rx + 0.016, "FSTC_DarkBronze_Metal")
        for k in range(0, 9):
            t = k / 8.0
            vp = v0 + t * (v1 - v0)
            zp = (z0 + t * (z1 - z0)) if run_dir > 0 else (z1 - t * (z1 - z0))
            g.add_box(rx - 0.016, rx + 0.016, vp - 0.016, vp + 0.016, zp + 0.02, zp + 0.975, "FSTC_DarkBronze_Metal")

def add_guardrail(g: MeshGroup, axis: str, c_mid: float, s0: float, s1: float, z0: float, z1: float,
                  mat="FSTC_DarkBronze_Metal", glass_grp: MeshGroup | None = None):
    """Code-compliant steel or glass-panel guardrail along open stairwell/mezzanine edge."""
    L = s1 - s0
    n_p = max(2, int(round(L / 1.25)) + 1)
    for k in range(n_p):
        ps = s0 + L * k / (n_p - 1)
        if axis == "U":
            g.add_box(ps - 0.022, ps + 0.022, c_mid - 0.022, c_mid + 0.022, z0 + 0.008, z1 - 0.04, mat)
        else:
            g.add_box(c_mid - 0.022, c_mid + 0.022, ps - 0.022, ps + 0.022, z0 + 0.008, z1 - 0.04, mat)
    # Top rail
    if axis == "U":
        g.add_box(s0 - 0.022, s1 + 0.022, c_mid - 0.028, c_mid + 0.028, z1 - 0.038, z1, mat)
        g.add_box(s0 + 0.025, s1 - 0.025, c_mid - 0.016, c_mid + 0.016, z0 + 0.06, z0 + 0.09, mat)
    else:
        g.add_box(c_mid - 0.028, c_mid + 0.028, s0 - 0.022, s1 + 0.022, z1 - 0.038, z1, mat)
        g.add_box(c_mid - 0.016, c_mid + 0.016, s0 + 0.025, s1 - 0.025, z0 + 0.06, z0 + 0.09, mat)
    if glass_grp is not None:
        for k in range(n_p - 1):
            sa = s0 + L * k / (n_p - 1) + 0.030
            sb = s0 + L * (k + 1) / (n_p - 1) - 0.030
            if axis == "U":
                glass_grp.add_box(sa, sb, c_mid - 0.006, c_mid + 0.006, z0 + 0.095, z1 - 0.045, "FSTC_Glass")
            else:
                glass_grp.add_box(c_mid - 0.006, c_mid + 0.006, sa, sb, z0 + 0.095, z1 - 0.045, "FSTC_Glass")
    else:
        # Steel pickets every 14cm
        n_b = max(2, int(L / 0.15))
        for k in range(1, n_b):
            ps = s0 + L * k / n_b
            if axis == "U":
                g.add_box(ps - 0.008, ps + 0.008, c_mid - 0.008, c_mid + 0.008, z0 + 0.092, z1 - 0.040, mat)
            else:
                g.add_box(c_mid - 0.008, c_mid + 0.008, ps - 0.008, ps + 0.008, z0 + 0.092, z1 - 0.040, mat)

# ==============================================================================
# 5. HIGH-DETAIL FURNITURE, KITCHEN, PIANO, RESTROOM & SUITE BUILDERS
# ==============================================================================
def add_table(g: MeshGroup, u0: float, u1: float, v0: float, v1: float, z0: float,
              h: float = 0.75, top_mat: str = "FSTC_Oak", leg_mat: str = "FSTC_SteelDark"):
    g.add_box(u0, u1, v0, v1, z0 + h - 0.042, z0 + h, top_mat)
    inset = 0.08
    for lu in (u0 + inset, u1 - inset):
        for lv in (v0 + inset, v1 - inset):
            g.add_box(lu - 0.024, lu + 0.024, lv - 0.024, lv + 0.024, z0 + 0.008, z0 + h - 0.044, leg_mat)

def add_chair(g: MeshGroup, u: float, v: float, z0: float, facing: str = "N",
              seat_mat: str = "FSTC_SofaCharcoal", leg_mat: str = "FSTC_SteelDark"):
    """Refined collegiate dining/conference chair with upholstered seat cushion, steel frame & reclined ergonomic backrest."""
    hw = 0.22
    # Steel under-seat frame + 4 slender legs
    g.add_box(u - hw + 0.02, u + hw - 0.02, v - hw + 0.02, v + hw - 0.02, z0 + 0.40, z0 + 0.43, leg_mat)
    for du in (-0.18, 0.18):
        for dv in (-0.18, 0.18):
            g.add_cyl(u + du, v + dv, z0 + 0.012, z0 + 0.40, 0.015, leg_mat, 8)
    # Plush upholstered seat cushion (chamfered/inset slightly for soft cushion read)
    g.add_box(u - hw, u + hw, v - hw, v + hw, z0 + 0.435, z0 + 0.485, seat_mat)
    # Twin chrome/steel backrest upright posts + slightly reclined contoured backrest pad!
    tilt = math.radians(10.0)
    if facing == "N":
        for du in (-0.15, 0.15):
            g.add_cyl_axis((u + du, v - hw + 0.03, z0 + 0.44), (u + du, v - hw - 0.04, z0 + 0.84), 0.012, leg_mat, 8)
        g.add_angled_box(u, v - hw - 0.015, z0 + 0.72, 0.42, 0.055, 0.34, tilt, 0.0, 0.0, seat_mat)
    elif facing == "S":
        for du in (-0.15, 0.15):
            g.add_cyl_axis((u + du, v + hw - 0.03, z0 + 0.44), (u + du, v + hw + 0.04, z0 + 0.84), 0.012, leg_mat, 8)
        g.add_angled_box(u, v + hw + 0.015, z0 + 0.72, 0.42, 0.055, 0.34, -tilt, 0.0, 0.0, seat_mat)
    elif facing == "E":
        for dv in (-0.15, 0.15):
            g.add_cyl_axis((u - hw + 0.03, v + dv, z0 + 0.44), (u - hw - 0.04, v + dv, z0 + 0.84), 0.012, leg_mat, 8)
        g.add_angled_box(u - hw - 0.015, v, z0 + 0.72, 0.055, 0.42, 0.34, 0.0, -tilt, 0.0, seat_mat)
    else:
        for dv in (-0.15, 0.15):
            g.add_cyl_axis((u + hw - 0.03, v + dv, z0 + 0.44), (u + hw + 0.04, v + dv, z0 + 0.84), 0.012, leg_mat, 8)
        g.add_angled_box(u + hw + 0.015, v, z0 + 0.72, 0.055, 0.42, 0.34, 0.0, tilt, 0.0, seat_mat)

def add_caster_chair(g: MeshGroup, u: float, v: float, z0: float, facing: str = "N",
                     fabric: str = "FSTC_SofaCharcoal"):
    """True 5-star radial caster swivel desk chair with pneumatic piston, armrests & reclined ergonomic backrest."""
    g.add_cyl(u, v, z0 + 0.08, z0 + 0.43, 0.026, "FSTC_SteelDark", 10)
    # 5 true radial cylindrical spoke legs + swivel caster wheels!
    for k in range(5):
        ang = 2.0 * math.pi * k / 5.0
        eu = u + 0.25 * math.cos(ang); ev = v + 0.25 * math.sin(ang)
        g.add_cyl_axis((u, v, z0 + 0.10), (eu, ev, z0 + 0.065), 0.015, "FSTC_SteelDark", 8)
        g.add_cyl(eu, ev, z0 + 0.012, z0 + 0.058, 0.024, "FSTC_SteelDark", 8)
    # Contoured seat cushion + side armrests + reclined lumbar backrest
    hw = 0.23
    g.add_box(u - hw, u + hw, v - hw, v + hw, z0 + 0.435, z0 + 0.495, fabric)
    tilt = math.radians(10.0)
    if facing == "N":
        for du in (-hw + 0.02, hw - 0.02):
            g.add_box(u + du - 0.018, u + du + 0.018, v - 0.14, v + 0.14, z0 + 0.62, z0 + 0.65, "FSTC_SteelDark")
            g.add_cyl(u + du, v, z0 + 0.495, z0 + 0.62, 0.012, "FSTC_SteelDark", 8)
        g.add_angled_box(u, v - hw - 0.01, z0 + 0.74, 0.44, 0.06, 0.40, tilt, 0.0, 0.0, fabric)
    elif facing == "S":
        for du in (-hw + 0.02, hw - 0.02):
            g.add_box(u + du - 0.018, u + du + 0.018, v - 0.14, v + 0.14, z0 + 0.62, z0 + 0.65, "FSTC_SteelDark")
            g.add_cyl(u + du, v, z0 + 0.495, z0 + 0.62, 0.012, "FSTC_SteelDark", 8)
        g.add_angled_box(u, v + hw + 0.01, z0 + 0.74, 0.44, 0.06, 0.40, -tilt, 0.0, 0.0, fabric)
    elif facing == "E":
        for dv in (-hw + 0.02, hw - 0.02):
            g.add_box(u - 0.14, u + 0.14, v + dv - 0.018, v + dv + 0.018, z0 + 0.62, z0 + 0.65, "FSTC_SteelDark")
            g.add_cyl(u, v + dv, z0 + 0.495, z0 + 0.62, 0.012, "FSTC_SteelDark", 8)
        g.add_angled_box(u - hw - 0.01, v, z0 + 0.74, 0.06, 0.44, 0.40, 0.0, -tilt, 0.0, fabric)
    else:
        for dv in (-hw + 0.02, hw - 0.02):
            g.add_box(u - 0.14, u + 0.14, v + dv - 0.018, v + dv + 0.018, z0 + 0.62, z0 + 0.65, "FSTC_SteelDark")
            g.add_cyl(u, v + dv, z0 + 0.495, z0 + 0.62, 0.012, "FSTC_SteelDark", 8)
        g.add_angled_box(u + hw + 0.01, v, z0 + 0.74, 0.06, 0.44, 0.40, 0.0, tilt, 0.0, fabric)

def add_barstool(g: MeshGroup, u: float, v: float, z0: float):
    """Modern collegiate kitchen island barstool with footrest ring & walnut seat."""
    g.add_cyl(u, v, z0 + 0.62, z0 + 0.67, 0.17, "FSTC_Walnut", 14)
    for k in range(4):
        ang = math.radians(45.0 + 90.0 * k)
        g.add_cyl_axis((u + 0.11*math.cos(ang), v + 0.11*math.sin(ang), z0 + 0.62),
                       (u + 0.16*math.cos(ang), v + 0.16*math.sin(ang), z0 + 0.012), 0.013, "FSTC_SteelDark", 8)
    g.add_annulus(u, v, z0 + 0.22, z0 + 0.24, 0.125, 0.145, "FSTC_Chrome", 16)

def add_lectern(g: MeshGroup, u: float, v: float, z0: float, facing: str = "S"):
    """Collegiate walnut presentation lectern with stepped plinth, tapered pedestal, slanted reading desk & mic."""
    g.add_box(u - 0.34, u + 0.34, v - 0.26, v + 0.26, z0 + 0.022, z0 + 0.08, "FSTC_Walnut")
    g.add_box(u - 0.22, u + 0.22, v - 0.16, v + 0.16, z0 + 0.085, z0 + 1.06, "FSTC_Walnut")
    g.add_box(u - 0.16, u + 0.16, v - 0.175, v - 0.162, z0 + 0.46, z0 + 0.92, "FSTC_GoldAccent")  # Purdue gold front inlay
    tilt = math.radians(16.0) if facing == "S" else math.radians(-16.0)
    g.add_angled_box(u, v, z0 + 1.12, 0.68, 0.48, 0.045, tilt, 0.0, 0.0, "FSTC_Walnut")
    g.add_cyl_axis((u + 0.18, v + 0.10, z0 + 1.16), (u + 0.10, v + 0.02, z0 + 1.38), 0.008, "FSTC_SteelDark", 8)

def add_treadmill(g: MeshGroup, u: float, v: float, z0: float, facing: str = "E"):
    """Detailed commercial fitness treadmill: rubber running belt, side rails, motor hood, twin masts, handlebars & angled console."""
    # Running deck (length 1.75m along U, width 0.78m along V)
    u0, u1 = u - 0.88, u + 0.88
    # Side rails & recessed dark rubber running belt
    g.add_box(u0, u1, v - 0.38, v - 0.29, z0 + 0.06, z0 + 0.16, "FSTC_SteelDark")
    g.add_box(u0, u1, v + 0.29, v + 0.38, z0 + 0.06, z0 + 0.16, "FSTC_SteelDark")
    g.add_box(u0 + 0.04, u1 - 0.24, v - 0.285, v + 0.285, z0 + 0.07, z0 + 0.145, "FSTC_TreadBelt")
    # Support feet
    for lu in (u0 + 0.12, u1 - 0.12):
        for lv in (v - 0.34, v + 0.34):
            g.add_box(lu - 0.05, lu + 0.05, lv - 0.04, lv + 0.04, z0 + 0.015, z0 + 0.058, "FSTC_SteelDark")
    # Raised front motor hood + twin angled upright masts + side handlebars + angled touchscreen console
    fu = (u1 - 0.14) if facing == "E" else (u0 + 0.14)
    sgn = 1.0 if facing == "E" else -1.0
    g.add_box(fu - 0.16, fu + 0.16, v - 0.35, v + 0.35, z0 + 0.15, z0 + 0.32, "FSTC_HVAC_Metal")
    for dv in (-0.33, 0.33):
        g.add_cyl_axis((fu, v + dv, z0 + 0.26), (fu - sgn*0.18, v + dv, z0 + 1.24), 0.028, "FSTC_SteelDark", 10)
        # Side ergonomic handrails extending back over running deck
        g.add_cyl_axis((fu - sgn*0.16, v + dv, z0 + 1.04), (fu - sgn*0.72, v + dv, z0 + 0.96), 0.020, "FSTC_Chrome", 8)
    # Crossbar + angled touchscreen console
    g.add_cyl_axis((fu - sgn*0.18, v - 0.34, z0 + 1.22), (fu - sgn*0.18, v + 0.34, z0 + 1.22), 0.022, "FSTC_SteelDark", 8)
    g.add_angled_box(fu - sgn*0.20, v, z0 + 1.28, 0.26, 0.64, 0.08, 0.0, sgn*math.radians(32.0), 0.0, "FSTC_SteelDark")
    g.add_angled_box(fu - sgn*0.23, v, z0 + 1.31, 0.20, 0.44, 0.02, 0.0, sgn*math.radians(32.0), 0.0, "FSTC_ScreenDark")

def add_exercise_bike(g: MeshGroup, u: float, v: float, z0: float):
    """Commercial upright stationary exercise bike with base stabilizers, flywheel, saddle & handlebars."""
    # Front/rear floor stabilizer bars & main spine
    g.add_box(u - 0.50, u + 0.50, v - 0.04, v + 0.04, z0 + 0.015, z0 + 0.075, "FSTC_SteelDark")
    g.add_box(u - 0.50, u - 0.42, v - 0.26, v + 0.26, z0 + 0.015, z0 + 0.075, "FSTC_SteelDark")
    g.add_box(u + 0.42, u + 0.50, v - 0.26, v + 0.26, z0 + 0.015, z0 + 0.075, "FSTC_SteelDark")
    # Flywheel shroud
    g.add_cyl_axis((u + 0.26, v - 0.07, z0 + 0.38), (u + 0.26, v + 0.07, z0 + 0.38), 0.22, "FSTC_HVAC_Metal", 16)
    # Seat post + contoured saddle
    g.add_cyl_axis((u - 0.22, v, z0 + 0.08), (u - 0.32, v, z0 + 0.92), 0.022, "FSTC_Chrome", 8)
    g.add_box(u - 0.44, u - 0.20, v - 0.11, v + 0.11, z0 + 0.925, z0 + 0.985, "FSTC_SofaCharcoal")
    # Handlebar stem + multi-grip handlebars + console
    g.add_cyl_axis((u + 0.22, v, z0 + 0.08), (u + 0.34, v, z0 + 1.08), 0.024, "FSTC_SteelDark", 8)
    g.add_cyl_axis((u + 0.34, v - 0.24, z0 + 1.08), (u + 0.34, v + 0.24, z0 + 1.08), 0.018, "FSTC_Chrome", 8)
    g.add_angled_box(u + 0.30, v, z0 + 1.15, 0.18, 0.24, 0.04, 0.0, math.radians(30.0), 0.0, "FSTC_ScreenDark")

def add_billiard_table(g: MeshGroup, u: float, v: float, z0: float):
    """Collegiate walnut billiard/pool table with recessed green felt bed, cushion rails, 6 pockets, balls & triangle."""
    L, W = 2.60, 1.42
    u0, u1, v0, v1 = u - L*0.5, u + L*0.5, v - W*0.5, v + W*0.5
    # 4 tapered solid walnut legs w/ brass foot ferrules
    for lu in (u0 + 0.18, u1 - 0.18):
        for lv in (v0 + 0.16, v1 - 0.16):
            g.add_box(lu - 0.065, lu + 0.065, lv - 0.065, lv + 0.065, z0 + 0.09, z0 + 0.64, "FSTC_Walnut")
            g.add_box(lu - 0.072, lu + 0.072, lv - 0.072, lv + 0.072, z0 + 0.015, z0 + 0.085, "FSTC_Brass")
    # Deep walnut cabinet apron
    g.add_box(u0 + 0.06, u1 - 0.06, v0 + 0.06, v1 - 0.06, z0 + 0.60, z0 + 0.77, "FSTC_Walnut")
    # Recessed green felt playing surface
    g.add_box(u0 + 0.14, u1 - 0.14, v0 + 0.14, v1 - 0.14, z0 + 0.775, z0 + 0.805, "FSTC_BilliardFelt")
    # 4 perimeter walnut cushion rails framing the recessed felt (inset slightly around 6 pockets!)
    g.add_box(u0 + 0.04, u1 - 0.04, v0 + 0.02, v0 + 0.135, z0 + 0.775, z0 + 0.855, "FSTC_Walnut")
    g.add_box(u0 + 0.04, u1 - 0.04, v1 - 0.135, v1 - 0.02, z0 + 0.775, z0 + 0.855, "FSTC_Walnut")
    g.add_box(u0 + 0.02, u0 + 0.135, v0 + 0.14, v1 - 0.14, z0 + 0.775, z0 + 0.855, "FSTC_Walnut")
    g.add_box(u1 - 0.135, u1 - 0.02, v0 + 0.14, v1 - 0.14, z0 + 0.775, z0 + 0.855, "FSTC_Walnut")
    # 6 dark pocket rings & cue/object balls on felt
    for (pu, pv) in ((u0+0.13, v0+0.13), (u, v0+0.12), (u1-0.13, v0+0.13), (u0+0.13, v1-0.13), (u, v1-0.12), (u1-0.13, v1-0.13)):
        g.add_cyl(pu, pv, z0 + 0.806, z0 + 0.858, 0.055, "FSTC_FireboxDark", 10)
    # Billiard balls & cue stick resting across rail
    g.add_sphere(u - 0.55, v, z0 + 0.835, 0.03, 0.03, 0.03, "FSTC_Porcelain", 8, 6)
    for k, (du, dv, bm) in enumerate(((0.45, 0.0, "FSTC_BookGold"), (0.51, -0.04, "FSTC_BookRed"), (0.51, 0.04, "FSTC_BookBlue"),
                                       (0.57, -0.07, "FSTC_BookGreen"), (0.57, 0.0, "FSTC_PianoBlack"), (0.57, 0.07, "FSTC_BookRed"))):
        g.add_sphere(u + du, v + dv, z0 + 0.835, 0.03, 0.03, 0.03, bm, 8, 6)
    g.add_cyl_axis((u0 + 0.15, v1 - 0.07, z0 + 0.875), (u0 + 1.50, v1 - 0.07, z0 + 0.875), 0.011, "FSTC_Oak", 8)

def add_pingpong_table(g: MeshGroup, u: float, v: float, z0: float):
    """Tournament ping-pong table with navy top, crisp white sidelines, folding steel undercarriage & mesh net."""
    L, W = 2.70, 1.50
    u0, u1, v0, v1 = u - L*0.5, u + L*0.5, v - W*0.5, v + W*0.5
    # Folding steel undercarriage legs & crossbars
    for lu in (u0 + 0.45, u1 - 0.45):
        for lv in (v0 + 0.18, v1 - 0.18):
            g.add_cyl(lu, lv, z0 + 0.015, z0 + 0.72, 0.022, "FSTC_SteelDark", 8)
        g.add_box(lu - 0.02, lu + 0.02, v0 + 0.18, v1 - 0.18, z0 + 0.28, z0 + 0.32, "FSTC_SteelDark")
    g.add_box(u0 + 0.45, u1 - 0.45, v - 0.02, v + 0.02, z0 + 0.28, z0 + 0.32, "FSTC_SteelDark")
    # Apron & navy playing surface
    g.add_box(u0 + 0.04, u1 - 0.04, v0 + 0.04, v1 - 0.04, z0 + 0.68, z0 + 0.725, "FSTC_SteelDark")
    g.add_box(u0, u1, v0, v1, z0 + 0.73, z0 + 0.765, "FSTC_PingPongTop")
    # White center line & net posts + top tape & mesh panel
    g.add_box(u0 + 0.04, u1 - 0.04, v - 0.012, v + 0.012, z0 + 0.770, z0 + 0.774, "FSTC_WhiteTrim")
    g.add_cyl(u, v0 - 0.06, z0 + 0.74, z0 + 0.92, 0.014, "FSTC_SteelDark", 8)
    g.add_cyl(u, v1 + 0.06, z0 + 0.74, z0 + 0.92, 0.014, "FSTC_SteelDark", 8)
    g.add_box(u - 0.008, u + 0.008, v0 - 0.05, v1 + 0.05, z0 + 0.895, z0 + 0.92, "FSTC_WhiteTrim")
    g.add_box(u - 0.004, u + 0.004, v0 - 0.05, v1 + 0.05, z0 + 0.775, z0 + 0.892, "FSTC_SteelDark")

def add_washer_dryer(g: MeshGroup, u_back: float, v_c: float, z0: float, out_dir: int = 1):
    """Commercial stainless front-load washer/dryer with circular chrome-rimmed drum door, detergent drawer & control fascia."""
    d, hw = 0.76, 0.36
    u0, u1 = (u_back, u_back + d) if out_dir > 0 else (u_back - d, u_back)
    front_u = u1 if out_dir > 0 else u0
    # Cabinet body + dark base plinth
    g.add_box(u0, u1, v_c - hw, v_c + hw, z0 + 0.018, z0 + 0.08, "FSTC_SteelDark")
    g.add_box(u0, u1, v_c - hw, v_c + hw, z0 + 0.085, z0 + 0.98, "FSTC_Stainless")
    # Upper control fascia strip + proud detergent drawer (strictly 10mm proud of fascia -> 0 SAT!) + selector dial
    f0, f1 = (front_u + 0.008, front_u + 0.024) if out_dir > 0 else (front_u - 0.024, front_u - 0.008)
    fd0, fd1 = (front_u + 0.028, front_u + 0.040) if out_dir > 0 else (front_u - 0.040, front_u - 0.028)
    g.add_box(f0, f1, v_c - hw + 0.02, v_c + hw - 0.02, z0 + 0.80, z0 + 0.96, "FSTC_SteelDark")
    g.add_box(fd0, fd1, v_c - hw + 0.04, v_c - 0.12, z0 + 0.83, z0 + 0.93, "FSTC_WhiteTrim")  # detergent drawer
    g.add_cyl_axis((front_u + out_dir*0.02, v_c + 0.02, z0 + 0.88), (front_u + out_dir*0.045, v_c + 0.02, z0 + 0.88), 0.032, "FSTC_Chrome", 10)
    # Large circular chrome-rimmed glass drum door!
    g.add_cyl_axis((front_u + out_dir*0.008, v_c, z0 + 0.45), (front_u + out_dir*0.042, v_c, z0 + 0.45), 0.24, "FSTC_Chrome", 18)
    g.add_cyl_axis((front_u + out_dir*0.043, v_c, z0 + 0.45), (front_u + out_dir*0.056, v_c, z0 + 0.45), 0.18, "FSTC_ScreenDark", 16)

def add_sofa(g: MeshGroup, u: float, v: float, z0: float, length: float = 2.10, depth: float = 0.86,
             facing: str = "N", fabric: str = "FSTC_SofaCharcoal", pillow: str = "FSTC_SofaGold"):
    hl, hd = length * 0.5, depth * 0.5
    if facing in ("N", "S"):
        # Feet + base plinth
        for lu in (u - hl + 0.08, u + hl - 0.08):
            for lv in (v - hd + 0.08, v + hd - 0.08):
                g.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z0 + 0.008, z0 + 0.12, "FSTC_Walnut")
        g.add_box(u - hl, u + hl, v - hd, v + hd, z0 + 0.122, z0 + 0.30, fabric)
        # 3 seat cushions strictly in front of 0.18m backrest (ZERO same-material overlap!)
        cw = (length - 0.30) / 3.0
        for k in range(3):
            ca = u - hl + 0.15 + k * cw
            sv0, sv1 = (v - hd + 0.188, v + hd - 0.02) if facing == "N" else (v - hd + 0.02, v + hd - 0.188)
            g.add_box(ca + 0.01, ca + cw - 0.01, sv0, sv1, z0 + 0.305, z0 + 0.45, fabric)
        # Armrests
        g.add_box(u - hl, u - hl + 0.14, v - hd, v + hd, z0 + 0.305, z0 + 0.64, fabric)
        g.add_box(u + hl - 0.14, u + hl, v - hd, v + hd, z0 + 0.305, z0 + 0.64, fabric)
        # Solid full-height upholstered backrest (strictly behind seat cushions!)
        by0, by1 = (v - hd, v - hd + 0.18) if facing == "N" else (v + hd - 0.18, v + hd)
        g.add_box(u - hl + 0.145, u + hl - 0.145, by0, by1, z0 + 0.305, z0 + 0.84, fabric)
        py = (by1 + 0.07) if facing == "N" else (by0 - 0.07)
        for pu in (u - hl + 0.38, u + hl - 0.38):
            g.add_box(pu - 0.16, pu + 0.16, py - 0.06, py + 0.06, z0 + 0.46, z0 + 0.74, pillow)
    else:
        for lu in (u - hd + 0.08, u + hd - 0.08):
            for lv in (v - hl + 0.08, v + hl - 0.08):
                g.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z0 + 0.008, z0 + 0.12, "FSTC_Walnut")
        g.add_box(u - hd, u + hd, v - hl, v + hl, z0 + 0.122, z0 + 0.30, fabric)
        cw = (length - 0.30) / 3.0
        for k in range(3):
            ca = v - hl + 0.15 + k * cw
            su0, su1 = (u - hd + 0.188, u + hd - 0.02) if facing == "E" else (u - hd + 0.02, u + hd - 0.188)
            g.add_box(su0, su1, ca + 0.01, ca + cw - 0.01, z0 + 0.305, z0 + 0.45, fabric)
        g.add_box(u - hd, u + hd, v - hl, v - hl + 0.14, z0 + 0.305, z0 + 0.64, fabric)
        g.add_box(u - hd, u + hd, v + hl - 0.14, v + hl, z0 + 0.305, z0 + 0.64, fabric)
        bx0, bx1 = (u - hd, u - hd + 0.18) if facing == "E" else (u + hd - 0.18, u + hd)
        g.add_box(bx0, bx1, v - hl + 0.145, v + hl - 0.145, z0 + 0.305, z0 + 0.84, fabric)
        px = (bx1 + 0.07) if facing == "E" else (bx0 - 0.07)
        for pv in (v - hl + 0.38, v + hl - 0.38):
            g.add_box(px - 0.06, px + 0.06, pv - 0.16, pv + 0.16, z0 + 0.46, z0 + 0.74, pillow)

def add_bookcase(g: MeshGroup, u: float, v: float, z0: float, width: float = 1.40,
                 facing: str = "S", h: float = 1.85):
    """Open-front filled oak bookcase with side panels, back panel, 4 shelves & colorful books."""
    hw = width * 0.5; d = 0.34
    bcols = ("FSTC_BookRed", "FSTC_BookBlue", "FSTC_BookGold", "FSTC_BookGreen")
    if facing in ("S", "N"):
        v0, v1 = (v - d, v - 0.012) if facing == "S" else (v + 0.012, v + d)
        back_v0, back_v1 = (v1 - 0.025, v1) if facing == "S" else (v0, v0 + 0.025)
        g.add_box(u - hw, u - hw + 0.03, v0, v1, z0 + 0.008, z0 + h, "FSTC_Oak")
        g.add_box(u + hw - 0.03, u + hw, v0, v1, z0 + 0.008, z0 + h, "FSTC_Oak")
        g.add_box(u - hw + 0.032, u + hw - 0.032, back_v0, back_v1, z0 + 0.008, z0 + h, "FSTC_Oak")
        for k in range(5):
            sz = z0 + 0.08 + k * ((h - 0.12) / 4.0)
            s_v0, s_v1 = (v0, back_v0 - 0.004) if facing == "S" else (back_v1 + 0.004, v1)
            g.add_box(u - hw + 0.032, u + hw - 0.032, s_v0, s_v1, sz, sz + 0.028, "FSTC_Oak")
            if k < 4:
                nb = max(4, int((width - 0.16) / 0.14))
                bw = (width - 0.16) / nb
                for bi in range(nb):
                    bu0 = u - hw + 0.08 + bi * bw + 0.006
                    bu1 = bu0 + bw - 0.018
                    bh = 0.24 + 0.07 * ((bi + k) % 3) / 2.0
                    bv0, bv1 = (v0 + 0.04, back_v0 - 0.02) if facing == "S" else (back_v1 + 0.02, v1 - 0.04)
                    g.add_box(bu0, bu1, bv0, bv1, sz + 0.032, sz + 0.032 + bh, bcols[(bi + k) % 4])
    else:
        u0, u1 = (u - d, u - 0.012) if facing == "W" else (u + 0.012, u + d)
        back_u0, back_u1 = (u1 - 0.025, u1) if facing == "W" else (u0, u0 + 0.025)
        g.add_box(u0, u1, v - hw, v - hw + 0.03, z0 + 0.008, z0 + h, "FSTC_Oak")
        g.add_box(u0, u1, v + hw - 0.03, v + hw, z0 + 0.008, z0 + h, "FSTC_Oak")
        g.add_box(back_u0, back_u1, v - hw + 0.032, v + hw - 0.032, z0 + 0.008, z0 + h, "FSTC_Oak")
        for k in range(5):
            sz = z0 + 0.08 + k * ((h - 0.12) / 4.0)
            s_u0, s_u1 = (u0, back_u0 - 0.004) if facing == "W" else (back_u1 + 0.004, u1)
            g.add_box(s_u0, s_u1, v - hw + 0.032, v + hw - 0.032, sz, sz + 0.028, "FSTC_Oak")
            if k < 4:
                nb = max(4, int((width - 0.16) / 0.14))
                bw = (width - 0.16) / nb
                for bi in range(nb):
                    bv0 = v - hw + 0.08 + bi * bw + 0.006
                    bv1 = bv0 + bw - 0.018
                    bh = 0.24 + 0.07 * ((bi + k) % 3) / 2.0
                    bu0, bu1 = (u0 + 0.04, back_u0 - 0.02) if facing == "W" else (back_u1 + 0.02, u1 - 0.04)
                    g.add_box(bu0, bu1, bv0, bv1, sz + 0.032, sz + 0.032 + bh, bcols[(bi + k) % 4])

def add_planter(g: MeshGroup, u: float, v: float, z0: float, scale: float = 1.0):
    """Architectural ceramic planter with dark soil, woody branched stems & 20 layered angled botanical leaves (NO sphere blobs!)."""
    g.add_cyl(u, v, z0 + 0.012, z0 + 0.44 * scale, 0.19 * scale, "FSTC_Planter", 14, r_top=0.25 * scale)
    g.add_cyl(u, v, z0 + 0.44 * scale + 0.002, z0 + 0.44 * scale + 0.012, 0.22 * scale, "FSTC_Soil", 12)
    # 3 branching woody stems + 18 radiating angled botanical leaves in varied deep-green & olive tones
    stems = [(0.0, 0.0, 1.08), (-0.09, 0.07, 0.92), (0.09, -0.06, 0.96)]
    for si, (du, dv, zh) in enumerate(stems):
        g.add_cyl_axis((u + du*0.3*scale, v + dv*0.3*scale, z0 + 0.42*scale),
                       (u + du*scale, v + dv*scale, z0 + zh*scale), 0.018*scale, "FSTC_Walnut", 7)
    for k in range(18):
        ang = k * 2.39996  # golden angle phyllotaxis!
        tier = k / 17.0
        rad = (0.14 + 0.18 * (1.0 - tier * 0.55)) * scale
        lz = z0 + (0.58 + 0.62 * tier) * scale
        lu = u + rad * math.cos(ang); lv = v + rad * math.sin(ang)
        pitch = math.radians(28.0 + 26.0 * (1.0 - tier))
        lmat = "FSTC_LeafGreen" if k % 2 == 0 else "FSTC_LeafDark"
        g.add_angled_box(lu, lv, lz, 0.26*scale, 0.10*scale, 0.014*scale, 0.0, pitch, ang, lmat)

def add_upright_piano(g: MeshGroup, u: float, v: float, z0: float, facing: str = "W"):
    """Gloss-black upright acoustic piano (supports facing='W' against solid East wall or 'S') + bench & music stand!"""
    if facing == "W":
        # Back upright body against East wall u (faces West into room, strictly clear of North window!)
        g.add_box(u - 0.42, u - 0.04, v - 0.74, v + 0.74, z0 + 0.014, z0 + 1.26, "FSTC_PianoBlack")
        g.add_box(u - 0.68, u - 0.42, v - 0.72, v + 0.72, z0 + 0.66, z0 + 0.74, "FSTC_PianoBlack")
        for lv in (v - 0.66, v + 0.66):
            g.add_box(u - 0.64, u - 0.56, lv - 0.03, lv + 0.03, z0 + 0.014, z0 + 0.658, "FSTC_PianoBlack")
        # White & black piano keys + brass fallboard strip
        g.add_box(u - 0.66, u - 0.46, v - 0.62, v + 0.62, z0 + 0.745, z0 + 0.775, "FSTC_Porcelain")
        for k in range(-9, 10):
            if k % 7 in (0, 3): continue
            g.add_box(u - 0.57, u - 0.47, v + k*0.062 - 0.014, v + k*0.062 + 0.014, z0 + 0.778, z0 + 0.796, "FSTC_PianoBlack")
        # Slanted music rack with white sheet music + 3 brass pedals
        g.add_angled_box(u - 0.45, v, z0 + 1.02, 0.03, 0.66, 0.24, 0.0, math.radians(-14.0), 0.0, "FSTC_PianoBlack")
        g.add_angled_box(u - 0.47, v, z0 + 1.03, 0.015, 0.42, 0.22, 0.0, math.radians(-14.0), 0.0, "FSTC_Porcelain")
        for pv in (v - 0.10, v, v + 0.10):
            g.add_box(u - 0.50, u - 0.42, pv - 0.016, pv + 0.016, z0 + 0.05, z0 + 0.08, "FSTC_Brass")
        # Matching upholstered piano bench
        g.add_box(u - 1.16, u - 0.82, v - 0.38, v + 0.38, z0 + 0.46, z0 + 0.52, "FSTC_PianoBlack")
        for lu in (u - 1.12, u - 0.86):
            for lv in (v - 0.33, v + 0.33):
                g.add_box(lu - 0.022, lu + 0.022, lv - 0.022, lv + 0.022, z0 + 0.014, z0 + 0.458, "FSTC_PianoBlack")
        # Free-standing orchestra music stand beside piano
        ms_u, ms_v = u - 1.10, v - 1.15
        g.add_cyl(ms_u, ms_v, z0 + 0.014, z0 + 1.12, 0.014, "FSTC_SteelDark", 8)
        g.add_cyl(ms_u, ms_v, z0 + 0.014, z0 + 0.045, 0.18, "FSTC_SteelDark", 10)
        g.add_angled_box(ms_u, ms_v, z0 + 1.16, 0.025, 0.44, 0.30, 0.0, math.radians(-26.0), 0.0, "FSTC_SteelDark")
    else:
        g.add_box(u - 0.74, u + 0.74, v - 0.42, v - 0.04, z0 + 0.014, z0 + 1.24, "FSTC_PianoBlack")
        g.add_box(u - 0.72, u + 0.72, v - 0.68, v - 0.42, z0 + 0.66, z0 + 0.74, "FSTC_PianoBlack")
        for lu in (u - 0.66, u + 0.66):
            g.add_box(lu - 0.03, lu + 0.03, v - 0.64, v - 0.56, z0 + 0.014, z0 + 0.658, "FSTC_PianoBlack")
        g.add_box(u - 0.62, u + 0.62, v - 0.66, v - 0.46, z0 + 0.745, z0 + 0.775, "FSTC_Porcelain")
        g.add_box(u - 0.38, u + 0.38, v - 1.14, v - 0.80, z0 + 0.46, z0 + 0.51, "FSTC_PianoBlack")

def add_toilet(g: MeshGroup, u: float, v: float, z0: float, facing: str = "S"):
    """Sculpted two-piece porcelain toilet (pedestal base, oval bowl, seat ring, rear tank & chrome lever)."""
    if facing == "S":
        # Tank against North wall (v)
        g.add_box(u - 0.21, u + 0.21, v - 0.22, v - 0.02, z0 + 0.42, z0 + 0.78, "FSTC_Porcelain")
        g.add_box(u - 0.24, u - 0.215, v - 0.18, v - 0.13, z0 + 0.68, z0 + 0.71, "FSTC_Chrome")
        # Pedestal & sculpted bowl
        g.add_cyl(u, v - 0.38, z0 + 0.01, z0 + 0.38, 0.13, "FSTC_Porcelain", 12, r_top=0.19)
        g.add_cyl(u, v - 0.40, z0 + 0.382, z0 + 0.42, 0.20, "FSTC_Porcelain", 14)
        g.add_cyl(u, v - 0.40, z0 + 0.422, z0 + 0.44, 0.19, "FSTC_WhiteTrim", 14)
    elif facing == "N":
        g.add_box(u - 0.21, u + 0.21, v + 0.02, v + 0.22, z0 + 0.42, z0 + 0.78, "FSTC_Porcelain")
        g.add_box(u + 0.215, u + 0.24, v + 0.13, v + 0.18, z0 + 0.68, z0 + 0.71, "FSTC_Chrome")
        g.add_cyl(u, v + 0.38, z0 + 0.01, z0 + 0.38, 0.13, "FSTC_Porcelain", 12, r_top=0.19)
        g.add_cyl(u, v + 0.40, z0 + 0.382, z0 + 0.42, 0.20, "FSTC_Porcelain", 14)
        g.add_cyl(u, v + 0.40, z0 + 0.422, z0 + 0.44, 0.19, "FSTC_WhiteTrim", 14)
    elif facing == "E":
        g.add_box(u + 0.02, u + 0.22, v - 0.21, v + 0.21, z0 + 0.42, z0 + 0.78, "FSTC_Porcelain")
        g.add_box(u + 0.13, u + 0.18, v - 0.24, v - 0.215, z0 + 0.68, z0 + 0.71, "FSTC_Chrome")
        g.add_cyl(u + 0.38, v, z0 + 0.01, z0 + 0.38, 0.13, "FSTC_Porcelain", 12, r_top=0.19)
        g.add_cyl(u + 0.40, v, z0 + 0.382, z0 + 0.42, 0.20, "FSTC_Porcelain", 14)
        g.add_cyl(u + 0.40, v, z0 + 0.422, z0 + 0.44, 0.19, "FSTC_WhiteTrim", 14)
    else:  # W
        g.add_box(u - 0.22, u - 0.02, v - 0.21, v + 0.21, z0 + 0.42, z0 + 0.78, "FSTC_Porcelain")
        g.add_box(u - 0.18, u - 0.13, v + 0.215, v + 0.24, z0 + 0.68, z0 + 0.71, "FSTC_Chrome")
        g.add_cyl(u - 0.38, v, z0 + 0.01, z0 + 0.38, 0.13, "FSTC_Porcelain", 12, r_top=0.19)
        g.add_cyl(u - 0.40, v, z0 + 0.382, z0 + 0.42, 0.20, "FSTC_Porcelain", 14)
        g.add_cyl(u - 0.40, v, z0 + 0.422, z0 + 0.44, 0.19, "FSTC_WhiteTrim", 14)

def add_vanity_sink(g: MeshGroup, axis: str, wall_c: float, s0: float, s1: float, z0: float,
                    out_dir: int, n_sinks: int = 1, h: float = 0.86, mirror: bool = True):
    """Quartz vanity cabinet with RECESSED porcelain undermount basin(s), arched chrome faucet(s) & mirror."""
    d = 0.56
    c0, c1 = (wall_c + 0.012, wall_c + d) if out_dir > 0 else (wall_c - d, wall_c - 0.012)
    # Base oak cabinet (stops below recessed basin bottom z0+h-0.175 + thin front apron -> 100% pure white porcelain inside sink!)
    if axis == "U":
        g.add_box(s0, s1, c0, c1, z0 + 0.10, z0 + h - 0.175, "FSTC_Oak")
        af0, af1 = (c1 - 0.05, c1) if out_dir > 0 else (c0, c0 + 0.05)
        g.add_box(s0, s1, af0, af1, z0 + h - 0.173, z0 + h - 0.045, "FSTC_Oak")
        # Quartz slab split around recessed sink cutouts!
        sb_w = 0.42
        sink_cs = [s0 + (s1 - s0) * (k + 0.5) / n_sinks for k in range(n_sinks)]
        cuts = sorted(set([s0, s1] + [x for sc in sink_cs for x in (sc - sb_w*0.5, sc + sb_w*0.5)]))
        for i in range(len(cuts) - 1):
            a, b = cuts[i], cuts[i+1]
            mid = 0.5 * (a + b)
            in_basin = any(abs(mid - sc) < sb_w*0.48 for sc in sink_cs)
            if not in_basin:
                g.add_box(a, b, c0, c1 + (0.02 if out_dir > 0 else 0.0), z0 + h - 0.042, z0 + h, "FSTC_Quartz")
            else:
                # Front & back counter strips framing recessed basin
                bc0 = c0 + 0.10; bc1 = c1 - 0.08
                g.add_box(a, b, c0, bc0, z0 + h - 0.042, z0 + h, "FSTC_Quartz")
                g.add_box(a, b, bc1, c1 + (0.02 if out_dir > 0 else 0.0), z0 + h - 0.042, z0 + h, "FSTC_Quartz")
                # Recessed porcelain undermount basin floor & walls
                g.add_box(a + 0.008, b - 0.008, bc0 + 0.008, bc1 - 0.008, z0 + h - 0.16, z0 + h - 0.135, "FSTC_Porcelain")
                g.add_box(a + 0.008, a + 0.028, bc0 + 0.008, bc1 - 0.008, z0 + h - 0.135, z0 + h - 0.044, "FSTC_Porcelain")
                g.add_box(b - 0.028, b - 0.008, bc0 + 0.008, bc1 - 0.008, z0 + h - 0.135, z0 + h - 0.044, "FSTC_Porcelain")
                g.add_box(a + 0.028, b - 0.028, bc0 + 0.008, bc0 + 0.028, z0 + h - 0.135, z0 + h - 0.044, "FSTC_Porcelain")
                g.add_box(a + 0.028, b - 0.028, bc1 - 0.028, bc1 - 0.008, z0 + h - 0.135, z0 + h - 0.044, "FSTC_Porcelain")
        # Arched gooseneck chrome faucets
        for sc in sink_cs:
            fv = (c0 + 0.055) if out_dir > 0 else (c1 - 0.055)
            g.add_cyl(sc, fv, z0 + h + 0.002, z0 + h + 0.18, 0.015, "FSTC_Chrome", 10)
            g.add_box(sc - 0.012, sc + 0.012, min(fv, fv + out_dir*0.13), max(fv, fv + out_dir*0.13), z0 + h + 0.165, z0 + h + 0.19, "FSTC_Chrome")
            g.add_cyl(sc, fv + out_dir*0.125, z0 + h + 0.13, z0 + h + 0.165, 0.013, "FSTC_Chrome", 8)
        if mirror:
            m0, m1 = (wall_c + 0.012, wall_c + 0.036) if out_dir > 0 else (wall_c - 0.036, wall_c - 0.012)
            g.add_box(s0 + 0.08, s1 - 0.08, m0, m1, z0 + h + 0.18, z0 + h + 1.12, "FSTC_Mirror")
    else:
        g.add_box(c0, c1, s0, s1, z0 + 0.10, z0 + h - 0.175, "FSTC_Oak")
        af0, af1 = (c1 - 0.05, c1) if out_dir > 0 else (c0, c0 + 0.05)
        g.add_box(af0, af1, s0, s1, z0 + h - 0.173, z0 + h - 0.045, "FSTC_Oak")
        sb_w = 0.42
        sink_cs = [s0 + (s1 - s0) * (k + 0.5) / n_sinks for k in range(n_sinks)]
        cuts = sorted(set([s0, s1] + [x for sc in sink_cs for x in (sc - sb_w*0.5, sc + sb_w*0.5)]))
        for i in range(len(cuts) - 1):
            a, b = cuts[i], cuts[i+1]
            mid = 0.5 * (a + b)
            in_basin = any(abs(mid - sc) < sb_w*0.48 for sc in sink_cs)
            if not in_basin:
                g.add_box(c0, c1, a, b, z0 + h - 0.042, z0 + h, "FSTC_Quartz")
            else:
                bc0 = c0 + 0.09; bc1 = c1 - 0.09
                g.add_box(c0, bc0, a, b, z0 + h - 0.042, z0 + h, "FSTC_Quartz")
                g.add_box(bc1, c1, a, b, z0 + h - 0.042, z0 + h, "FSTC_Quartz")
                g.add_box(bc0 + 0.008, bc1 - 0.008, a + 0.008, b - 0.008, z0 + h - 0.16, z0 + h - 0.135, "FSTC_Porcelain")
                g.add_box(bc0 + 0.008, bc1 - 0.008, a + 0.008, a + 0.028, z0 + h - 0.135, z0 + h - 0.044, "FSTC_Porcelain")
                g.add_box(bc0 + 0.008, bc1 - 0.008, b - 0.028, b - 0.008, z0 + h - 0.135, z0 + h - 0.044, "FSTC_Porcelain")
                g.add_box(bc0 + 0.008, bc0 + 0.028, a + 0.028, b - 0.028, z0 + h - 0.135, z0 + h - 0.044, "FSTC_Porcelain")
                g.add_box(bc1 - 0.028, bc1 - 0.008, a + 0.028, b - 0.028, z0 + h - 0.135, z0 + h - 0.044, "FSTC_Porcelain")
        for sc in sink_cs:
            fu = (c0 + 0.055) if out_dir > 0 else (c1 - 0.055)
            g.add_cyl(fu, sc, z0 + h + 0.002, z0 + h + 0.18, 0.015, "FSTC_Chrome", 10)
            g.add_box(min(fu, fu + out_dir*0.13), max(fu, fu + out_dir*0.13), sc - 0.012, sc + 0.012, z0 + h + 0.165, z0 + h + 0.19, "FSTC_Chrome")
            g.add_cyl(fu + out_dir*0.125, sc, z0 + h + 0.13, z0 + h + 0.165, 0.013, "FSTC_Chrome", 8)
        if mirror:
            m0, m1 = (wall_c + 0.012, wall_c + 0.036) if out_dir > 0 else (wall_c - 0.036, wall_c - 0.012)
            g.add_box(m0, m1, s0 + 0.08, s1 - 0.08, z0 + h + 0.18, z0 + h + 1.12, "FSTC_Mirror")

def add_single_student_suite(g_struct: MeshGroup, g_furn: MeshGroup, g_glass: MeshGroup,
                             u0: float, u1: float, v0: float, v1: float, z_flr: float, z_clg: float,
                             win_side: str, suite_id: str, accent: str = "FSTC_BedGold"):
    """
    Furnished modern single-occupancy First Street Towers student suite WITH private en-suite bathroom!
    Bedroom zone sits directly on the exterior window side (ZERO blocked glazing!), containing:
      - Twin XL oak bed (headboard, mattress, white duvet, colored throw, pillow)
      - Oak study desk with 5-star caster swivel chair & monitor on stand
      - Seamed oak double-door wardrobe with brushed steel pulls
      - Framed wall art
    En-suite private bathroom sits on the interior corridor side, containing:
      - Tiled floor, vanity w/ recessed sink & chrome faucet, mirror, sculpted toilet & tiled shower!
    """
    w_u = u1 - u0; d_v = v1 - v0
    # Carpeted bedroom floor & tiled en-suite bath floor
    if win_side in ("S", "N"):
        # Bath along corridor side (depth ~1.45m), Bedroom along window side!
        bath_d = min(1.50, d_v * 0.34)
        if win_side == "S":
            bv0, bv1 = v1 - bath_d, v1 - 0.01
            rv0, rv1 = v0 + 0.01, v1 - bath_d - 0.14
            b_wall_v = v1 - bath_d - 0.14
            # Bathroom partition across east ~2.1m of suite (leaving entry vestibule on west ~1.2m!)
            bu0, bu1 = u1 - min(2.25, w_u * 0.62), u1 - 0.01
        else:
            bv0, bv1 = v0 + 0.01, v0 + bath_d
            rv0, rv1 = v0 + bath_d + 0.14, v1 - 0.01
            b_wall_v = v0 + bath_d
            bu0, bu1 = u1 - min(2.25, w_u * 0.62), u1 - 0.01

        # En-suite bathroom walls cleanly disjoint at corner (ZERO same-mat overlap & ZERO vertical corner gap!)
        bv_lo = (b_wall_v + 0.12) if win_side == "S" else bv0
        bv_hi = (bv1 + 0.018) if win_side == "S" else b_wall_v
        g_struct.add_box(bu0 - 0.12, bu0, bv_lo, bv_hi, z_flr + 0.002, z_clg - 0.002, "FSTC_Drywall")
        g_struct.add_wall_openings("U", b_wall_v, 0.12, bu0 - 0.12, u1 + 0.018, z_flr + 0.002, z_clg - 0.002,
                                   [(bu0 + 0.10, bu0 + 0.86, z_flr + 0.002, z_flr + 2.12)], "FSTC_Drywall")
        # Framed en-suite bathroom door w/ casing, wood leaf & dual chrome lever handles! (Swung open on showcase suites F2_SW0/F3_SW0!)
        is_show = suite_id.startswith(("F2_SW0", "F3_SW0"))
        add_framed_door(g_struct, g_glass, "U", b_wall_v, bu0 + 0.48, z_flr, w=0.76, h=2.12,
                        fire_vision=False, room_plate=False, t_wall=0.12,
                        open_inward=(1 if (is_show and win_side == "S") else 0))
        # Continuous white baseboards inside suite bedroom!
        add_baseboard(g_furn, "V", u0, +1, rv0, rv1, z_flr)
        add_baseboard(g_furn, "V", u1, -1, rv0, rv1, z_flr)
        add_baseboard(g_furn, "U", b_wall_v if win_side == "S" else (b_wall_v + 0.12), -1 if win_side == "S" else +1, bu0 + 0.90, u1, z_flr)
        # Tile floor inside en-suite bath
        g_furn.add_box(bu0 + 0.01, bu1 - 0.01, bv0 + 0.01, bv1 - 0.01, z_flr + 0.004, z_flr + 0.014, "FSTC_BathFloor")
        # En-suite bath fixtures: shower at East end, toilet center, vanity near door!
        if bu1 - bu0 >= 1.85:
            # Tiled walk-in shower curb + chrome showerhead
            g_furn.add_box(bu1 - 0.86, bu1 - 0.80, bv0 + 0.02, bv1 - 0.02, z_flr + 0.015, z_flr + 0.12, "FSTC_Quartz")
            g_furn.add_box(bu1 - 0.84, bu1 - 0.82, bv0 + 0.04, bv0 + 0.72, z_flr + 0.125, z_flr + 2.02, "FSTC_Glass")
            g_furn.add_cyl(bu1 - 0.14, 0.5*(bv0+bv1), z_flr + 1.98, z_flr + 2.04, 0.05, "FSTC_Chrome", 10)
            # Toilet & vanity
            t_face = "S" if win_side == "S" else "N"
            t_v = (bv1 - 0.02) if win_side == "S" else (bv0 + 0.02)
            add_toilet(g_furn, bu1 - 1.24, t_v, z_flr + 0.014, facing=t_face)
            add_vanity_sink(g_furn, "U", t_v, bu0 + 0.06, bu1 - 1.54, z_flr + 0.014,
                            out_dir=(-1 if win_side == "S" else 1), n_sinks=1, h=0.84, mirror=True)
        else:
            t_face = "S" if win_side == "S" else "N"
            t_v = (bv1 - 0.02) if win_side == "S" else (bv0 + 0.02)
            add_toilet(g_furn, bu1 - 0.40, t_v, z_flr + 0.014, facing=t_face)
            add_vanity_sink(g_furn, "U", t_v, bu0 + 0.06, bu1 - 0.75, z_flr + 0.014,
                            out_dir=(-1 if win_side == "S" else 1), n_sinks=1, h=0.84, mirror=True)

        # Bedroom furnishings strictly clear of exterior window wall by >= 0.38m!
        # Twin XL bed along West wall (u0+0.12 .. u0+1.16)
        bm_v = 0.5 * (rv0 + rv1)
        bed_v0, bed_v1 = max(rv0 + 0.42, bm_v - 1.00), min(rv1 - 0.42, bm_v + 1.00)
        if bed_v1 - bed_v0 < 1.70:
            bed_v0, bed_v1 = (rv0 + 0.45, rv0 + 2.35) if win_side == "S" else (rv1 - 2.35, rv1 - 0.45)
        bu_a, bu_b = u0 + 0.10, u0 + 1.12
        # Bed frame + legs + headboard
        g_furn.add_box(bu_a, bu_b, bed_v0, bed_v1, z_flr + 0.30, z_flr + 0.40, "FSTC_Oak")
        for lu in (bu_a + 0.05, bu_b - 0.05):
            for lv in (bed_v0 + 0.05, bed_v1 - 0.05):
                g_furn.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z_flr + 0.008, z_flr + 0.298, "FSTC_Oak")
        hb_v0, hb_v1 = (bed_v1 - 0.05, bed_v1) if win_side == "S" else (bed_v0, bed_v0 + 0.05)
        g_furn.add_box(bu_a, bu_b, hb_v0, hb_v1, z_flr + 0.402, z_flr + 1.04, "FSTC_Oak")
        # Layered Mattress + Duvet + Draped Accent Throw (wraps down bed sides!) + Plump Sculpted Pillow
        g_furn.add_box(bu_a + 0.03, bu_b - 0.03, bed_v0 + 0.06, bed_v1 - 0.06, z_flr + 0.412, z_flr + 0.59, "FSTC_BedWhite")
        g_furn.add_box(bu_a + 0.02, bu_b - 0.02, bed_v0 + 0.05, bed_v1 - 0.08, z_flr + 0.594, z_flr + 0.635, "FSTC_BedWhite")
        tv0, tv1 = (bed_v0 + 0.04, bed_v0 + 0.66) if win_side == "S" else (bed_v1 - 0.66, bed_v1 - 0.04)
        g_furn.add_box(bu_a + 0.01, bu_b - 0.01, tv0, tv1, z_flr + 0.640, z_flr + 0.668, accent)
        # Draped side overhang flaps on accent throw
        g_furn.add_box(bu_b - 0.008, bu_b + 0.016, tv0, tv1, z_flr + 0.44, z_flr + 0.655, accent)
        g_furn.add_box(bu_a - 0.016, bu_a + 0.008, tv0, tv1, z_flr + 0.44, z_flr + 0.655, accent)
        # Plump rounded bolster/pillow
        pv_c = (bed_v1 - 0.28) if win_side == "S" else (bed_v0 + 0.28)
        g_furn.add_sphere(0.5*(bu_a + bu_b), pv_c, z_flr + 0.695, 0.34, 0.17, 0.075, "FSTC_BedWhite", 12, 7)

        # Study Desk + Monitor on Stand + 5-Star Caster Chair along East wall (prominent & clear of windows!)
        du0, du1 = u1 - 0.72, u1 - 0.06
        dv0, dv1 = (rv0 + 2.20, rv0 + 3.55) if (win_side == "S" and rv1 - rv0 > 5.0) else ((rv0 + 0.46, rv0 + 1.76) if win_side == "S" else (rv1 - 1.76, rv1 - 0.46))
        add_table(g_furn, du0, du1, dv0, dv1, z_flr + 0.002, h=0.75, top_mat="FSTC_Oak", leg_mat="FSTC_Oak")
        # Monitor on stand
        dm_v = 0.5 * (dv0 + dv1)
        g_furn.add_box(du1 - 0.16, du1 - 0.06, dm_v - 0.10, dm_v + 0.10, z_flr + 0.755, z_flr + 0.775, "FSTC_SteelDark")
        g_furn.add_box(du1 - 0.13, du1 - 0.09, dm_v - 0.02, dm_v + 0.02, z_flr + 0.778, z_flr + 0.96, "FSTC_SteelDark")
        g_furn.add_box(du1 - 0.16, du1 - 0.12, dm_v - 0.28, dm_v + 0.28, z_flr + 0.88, z_flr + 1.22, "FSTC_ScreenDark")
        # 5-star caster chair
        add_caster_chair(g_furn, du0 - 0.34, dm_v, z_flr + 0.002, facing="E")

        # Seamed Oak Double-Door Wardrobe with brushed steel pulls on SOLID East wall (strictly clear of West windows!)
        wu0, wu1 = u1 - 0.64, u1 - 0.06
        wv0, wv1 = (rv1 - 1.15, rv1 - 0.12) if win_side == "S" else (rv0 + 0.12, rv0 + 1.15)
        if (win_side == "S" and wv0 > dv1 + 0.20) or (win_side == "N" and wv1 < dv0 - 0.20):
            g_furn.add_box(wu0, wu1, wv0, wv1, z_flr + 0.008, z_flr + 1.96, "FSTC_Oak")
            wm = 0.5 * (wv0 + wv1)
            g_furn.add_box(wu0 - 0.024, wu0 - 0.006, wv0 + 0.02, wm - 0.008, z_flr + 0.06, z_flr + 1.90, "FSTC_Oak")
            g_furn.add_box(wu0 - 0.024, wu0 - 0.006, wm + 0.008, wv1 - 0.02, z_flr + 0.06, z_flr + 1.90, "FSTC_Oak")
            g_furn.add_box(wu0 - 0.044, wu0 - 0.028, wm - 0.045, wm - 0.028, z_flr + 0.92, z_flr + 1.12, "FSTC_Chrome")
            g_furn.add_box(wu0 - 0.044, wu0 - 0.028, wm + 0.028, wm + 0.045, z_flr + 0.92, z_flr + 1.12, "FSTC_Chrome")
            # Framed Purdue wall art above desk on East wall
            g_furn.add_art_frame("V", u1 - 0.01, -1, dm_v, z_flr + 1.76, 1.05, 0.74, "FSTC_ArtGold")

        # Room ceiling luminaire + warm en-suite bathroom luminaire (on ALL showcase suites!)
        add_ceiling_fixture(g_furn, f"LT_{suite_id}", 0.5*(u0+u1), 0.5*(rv0+rv1), z_clg, power=145.0, kind="drum", size=(0.65, 0.65))
        if suite_id.startswith(("F2_SW0", "F3_SW0")):
            add_ceiling_fixture(g_furn, f"LT_{suite_id}_B", 0.5*(bu0+bu1), 0.5*(bv0+bv1), z_clg, power=95.0, kind="drum", size=(0.45, 0.45))
    else:
        # East or West window side (rooms along West/East residential wings!)
        bath_d = min(1.50, w_u * 0.34)
        if win_side == "W":
            bu0, bu1 = u1 - bath_d, u1 - 0.01
            ru0, ru1 = u0 + 0.01, u1 - bath_d - 0.14
            b_wall_u = u1 - bath_d - 0.14
        else:
            bu0, bu1 = u0 + 0.01, u0 + bath_d
            ru0, ru1 = u0 + bath_d + 0.14, u1 - 0.01
            b_wall_u = u0 + bath_d
        bv0, bv1 = v1 - min(2.20, d_v * 0.62), v1 - 0.01

        # Fully enclosed en-suite bathroom walls cleanly disjoint at corner & FRAMED BATHROOM DOOR with dual lever handles!
        bu_lo = (b_wall_u + 0.12) if win_side == "W" else (bu0 - 0.018)
        bu_hi = (bu1 + 0.018) if win_side == "W" else b_wall_u
        g_struct.add_box(bu_lo, bu_hi, bv0 - 0.12, bv0, z_flr + 0.002, z_clg - 0.002, "FSTC_Drywall")
        g_struct.add_wall_openings("V", b_wall_u, 0.12, bv0 - 0.12, v1 + 0.018, z_flr + 0.002, z_clg - 0.002,
                                   [(bv0 + 0.10, bv0 + 0.86, z_flr + 0.002, z_flr + 2.12)], "FSTC_Drywall")
        add_framed_door(g_struct, g_glass, "V", b_wall_u, bv0 + 0.48, z_flr, w=0.76, h=2.12,
                        fire_vision=False, room_plate=False, t_wall=0.12)
        g_furn.add_box(bu0 + 0.01, bu1 - 0.01, bv0 + 0.01, bv1 - 0.01, z_flr + 0.004, z_flr + 0.014, "FSTC_BathFloor")
        t_face = "W" if win_side == "W" else "E"
        t_u = (bu1 - 0.02) if win_side == "W" else (bu0 + 0.02)
        add_toilet(g_furn, t_u, bv1 - 0.48, z_flr + 0.014, facing=t_face)
        add_vanity_sink(g_furn, "V", t_u, bv0 + 0.10, bv1 - 0.85, z_flr + 0.014,
                        out_dir=(-1 if win_side == "W" else 1), n_sinks=1, h=0.84, mirror=True)

        # Twin XL bed along South wall (strictly clear of exterior window by >= 0.42m!) + layered duvet & pillow
        bu_a, bu_b = (ru0 + 0.44, min(ru1 - 0.08, ru0 + 2.38)) if win_side == "W" else (max(ru0 + 0.08, ru1 - 2.38), ru1 - 0.44)
        bv_a, bv_b = v0 + 0.10, v0 + 1.12
        g_furn.add_box(bu_a, bu_b, bv_a, bv_b, z_flr + 0.30, z_flr + 0.40, "FSTC_Oak")
        for lu in (bu_a + 0.05, bu_b - 0.05):
            for lv in (bv_a + 0.05, bv_b - 0.05):
                g_furn.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z_flr + 0.008, z_flr + 0.298, "FSTC_Oak")
        g_furn.add_box(bu_a + 0.03, bu_b - 0.03, bv_a + 0.04, bv_b - 0.04, z_flr + 0.412, z_flr + 0.62, "FSTC_BedWhite")
        g_furn.add_box(bu_a + 0.06, bu_a + 0.60, bv_a + 0.02, bv_b - 0.02, z_flr + 0.625, z_flr + 0.655, accent)
        g_furn.add_sphere(bu_b - 0.26, 0.5*(bv_a + bv_b), z_flr + 0.685, 0.16, 0.32, 0.07, "FSTC_BedWhite", 10, 6)

        # Desk + Monitor + Caster Chair along North wall
        du0, du1 = (ru0 + 0.46, ru0 + 1.72) if win_side == "W" else (ru1 - 1.72, ru1 - 0.46)
        dv0, dv1 = v1 - 0.72, v1 - 0.06
        add_table(g_furn, du0, du1, dv0, dv1, z_flr + 0.002, h=0.75, top_mat="FSTC_Oak", leg_mat="FSTC_Oak")
        dm_u = 0.5 * (du0 + du1)
        g_furn.add_box(dm_u - 0.28, dm_u + 0.28, dv1 - 0.16, dv1 - 0.12, z_flr + 0.88, z_flr + 1.22, "FSTC_ScreenDark")
        g_furn.add_box(dm_u - 0.02, dm_u + 0.02, dv1 - 0.13, dv1 - 0.09, z_flr + 0.76, z_flr + 0.92, "FSTC_SteelDark")
        add_caster_chair(g_furn, dm_u, dv0 - 0.34, z_flr + 0.002, facing="N")

        add_ceiling_fixture(g_furn, f"LT_{suite_id}", 0.5*(ru0+ru1), 0.5*(v0+v1), z_clg, power=135.0, kind="drum", size=(0.65, 0.65))

# ==============================================================================
# 6. EXTERIOR SHELL, CURTAIN WALLS, CANOPY, 3D SIGNAGE & ROOFTOP MECHANICAL
# ==============================================================================
def add_3d_sign_text(coll, parent, text_str: str, u_c: float, v_face: float, z_c: float,
                     size: float = 0.44, extrude: float = 0.022, bevel: float = 0.005,
                     mat_name: str = "FSTC_SignGold", obj_name: str = "FSTC_SignMesh"):
    """Create smooth beveled 3D architectural signage from built-in font, convert to mesh, and delete font datablock!"""
    cu = bpy.data.curves.new(obj_name + "_curve", "FONT")
    cu.body = text_str
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.bevel_resolution = 2
    cu.space_character = 1.12
    # Use built-in Bfont only (ZERO external fonts!)
    tobj = bpy.data.objects.new(obj_name, cu)
    coll.objects.link(tobj)
    tobj.location = uv_to_world(u_c, v_face, z_c)
    tobj.rotation_euler = (math.pi * 0.5, 0.0, THETA)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eval_obj = tobj.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(eval_obj)
    me.name = obj_name + "_mesh"
    # Bake world transform into vertices so object stays at identity (0,0,0) under AssetRoot!
    me.transform(tobj.matrix_world)
    me.materials.clear()
    me.materials.append(MATS[mat_name])
    # Remove temporary FONT object and curve datablock immediately!
    bpy.data.objects.remove(tobj, do_unlink=True)
    bpy.data.curves.remove(cu, do_unlink=True)
    mobj = bpy.data.objects.new(obj_name, me)
    coll.objects.link(mobj)
    mobj.parent = parent
    return mobj

def build_exterior(g_shell: MeshGroup, g_trim: MeshGroup, g_roof: MeshGroup, g_glass: MeshGroup):
    T = EXT_T
    # Exterior horizontal material bands painted directly onto wall mesh (ZERO coplanar veneer overlaps!)
    WALL_BANDS = [
        (0.00, Z_PLINTH, "FSTC_Limestone"),      # Indiana limestone plinth base
        (3.92, 4.28,     "FSTC_Limestone"),      # F1->F2 limestone belt course
        (21.44, 21.84,   "FSTC_Limestone"),      # Roofline limestone cornice frieze
    ]

    def floor_win_ops(s_centers, w=1.72, fl_range=range(6), f1_tall=True):
        ops = []
        for fl in fl_range:
            zf = FLOOR_Z[fl]
            zc = CLG_Z[fl]
            # Seat F1 windows cleanly ABOVE the Z_PLINTH=1.15 water-table cap so sills NEVER overlap plinth trim!
            wz0 = (Z_PLINTH + 0.15) if (fl == 0 and f1_tall) else (zf + 0.88)
            wz1 = (zc - 0.34) if (fl == 0 and f1_tall) else (zc - 0.32)
            for sc in s_centers:
                ops.append((sc - w*0.5, sc + w*0.5, wz0, wz1))
        return ops

    def add_wall_with_windows(axis, fixed, s0, s1, out_dir, z_top, win_centers, win_w=1.72,
                              n_cols=2, fl_range=range(6), f1_tall=True, extra_ops=None,
                              cap_s0_mat="FSTC_Drywall", cap_s1_mat="FSTC_Drywall",
                              f1_frosted_centers=None):
        inner_f = {"U": ("N" if out_dir == -1 else "S"), "V": ("E" if out_dir == -1 else "W")}[axis]
        wall_ext = fixed if out_dir == -1 else (fixed + T)
        ops = floor_win_ops(win_centers, w=win_w, fl_range=fl_range, f1_tall=f1_tall)
        if extra_ops:
            ops.extend(extra_ops)
        g_shell.add_wall_openings(axis, fixed, T, s0, s1, Z_GRADE, z_top, ops,
                                  ext_mat="FSTC_Brick", inner_face=inner_f, inner_mat="FSTC_Drywall",
                                  reveal_mat="FSTC_Drywall", z_bands=WALL_BANDS,
                                  parapet_z=Z_ROOF, parapet_inner_mat="FSTC_DarkBronze_Metal",
                                  cap_s0_mat=cap_s0_mat, cap_s1_mat=cap_s1_mat)
        for (oa, ob, oz0, oz1) in floor_win_ops(win_centers, w=win_w, fl_range=fl_range, f1_tall=f1_tall):
            sm = 0.5 * (oa + ob)
            gmat = "FSTC_FrostedGlass" if (f1_frosted_centers and oz0 < 3.0 and any(abs(sm - fc) < 0.5 for fc in f1_frosted_centers)) else "FSTC_Glass"
            add_modern_window(g_trim, g_glass, axis, wall_ext, T, oa, ob, oz0, oz1,
                              out_dir=out_dir, n_cols=n_cols, has_transom=True, glass_mat=gmat)
        # Limestone parapet coping cap & projecting ledges cleanly inset at corners (ZERO same-material overlap!)
        c_lo = fixed - 0.045
        c_hi = fixed + T + 0.045
        if axis == "U":
            i0 = 0.065 if cap_s0_mat else 0.008
            i1 = 0.065 if cap_s1_mat else 0.008
            g_trim.add_box(s0 + i0, s1 - i1, c_lo, c_hi, z_top + 0.008, z_top + 0.14, "FSTC_Limestone")
            po0, po1 = (wall_ext - 0.055, wall_ext - 0.008) if out_dir == -1 else (wall_ext + 0.008, wall_ext + 0.055)
            g_trim.add_box(s0 + 0.075, s1 - 0.075, po0, po1, Z_PLINTH - 0.10, Z_PLINTH + 0.02, "FSTC_Limestone")
            g_trim.add_box(s0 + 0.075, s1 - 0.075, po0, po1, 3.95, 4.24, "FSTC_Limestone")
            g_trim.add_box(s0 + 0.075, s1 - 0.075, po0, po1, 21.48, 21.79, "FSTC_Limestone")
        else:
            g_trim.add_box(c_lo, c_hi, s0 + 0.055, s1 - 0.055, z_top + 0.008, z_top + 0.14, "FSTC_Limestone")
            po0, po1 = (wall_ext - 0.055, wall_ext - 0.008) if out_dir == -1 else (wall_ext + 0.008, wall_ext + 0.055)
            g_trim.add_box(po0, po1, s0 + 0.42, s1 - 0.42, Z_PLINTH - 0.10, Z_PLINTH + 0.02, "FSTC_Limestone")
            g_trim.add_box(po0, po1, s0 + 0.42, s1 - 0.42, 3.95, 4.24, "FSTC_Limestone")
            g_trim.add_box(po0, po1, s0 + 0.42, s1 - 0.42, 21.48, 21.79, "FSTC_Limestone")

    def add_curtain_wall_segment(axis, fixed, s0, s1, out_dir, z_top, bay_spans, f1_door_bay=None,
                                 cap_s0_mat=None, cap_s1_mat=None):
        """Wall segment featuring tall modern dark-bronze curtain-wall bays across all 6 stories."""
        inner_f = {"U": ("N" if out_dir == -1 else "S"), "V": ("E" if out_dir == -1 else "W")}[axis]
        wall_ext = fixed if out_dir == -1 else (fixed + T)
        ops = []
        for (ba, bb) in bay_spans:
            for fl in range(6):
                zf, zc = FLOOR_Z[fl], CLG_Z[fl]
                if fl == 0 and f1_door_bay and abs(0.5*(ba+bb) - f1_door_bay) < 0.8:
                    ops.append((ba, bb, Z_GRADE + 0.16, zc - 0.22))
                elif fl == 0:
                    ops.append((ba, bb, zf + 0.42, zc - 0.22))
                else:
                    ops.append((ba, bb, zf + 0.46, zc - 0.20))
        g_shell.add_wall_openings(axis, fixed, T, s0, s1, Z_GRADE, z_top, ops,
                                  ext_mat="FSTC_Brick", inner_face=inner_f, inner_mat="FSTC_Drywall",
                                  reveal_mat="FSTC_Drywall", z_bands=WALL_BANDS,
                                  parapet_z=Z_ROOF, parapet_inner_mat="FSTC_DarkBronze_Metal",
                                  cap_s0_mat=cap_s0_mat, cap_s1_mat=cap_s1_mat)
        for (ba, bb) in bay_spans:
            for fl in range(6):
                zf, zc = FLOOR_Z[fl], CLG_Z[fl]
                if fl == 0 and f1_door_bay and abs(0.5*(ba+bb) - f1_door_bay) < 0.8:
                    # Glazed main double entrance doors + tall transom!
                    add_curtain_wall(g_trim, g_glass, axis, wall_ext, ba, bb, Z_GRADE + 0.16, zc - 0.22,
                                     out_dir=out_dir, n_cols=2, transoms=[Z_GRADE + 2.46])
                    # Stainless vertical door pull bars on double glass entry doors
                    dm = 0.5 * (ba + bb)
                    po = wall_ext - 0.04 if out_dir == -1 else wall_ext + 0.04
                    if axis == "U":
                        for du in (-0.12, 0.12):
                            g_trim.add_cyl(dm + du, po, 0.96, 1.56, 0.016, "FSTC_Chrome", 10)
                else:
                    z0 = (zf + 0.42) if fl == 0 else (zf + 0.46)
                    z1 = (zc - 0.22) if fl == 0 else (zc - 0.20)
                    add_curtain_wall(g_trim, g_glass, axis, wall_ext, ba, bb, z0, z1,
                                     out_dir=out_dir, n_cols=3, transoms=[z0 + (z1-z0)*0.72])
        # Coping cap (V-wall copings inset cleanly inside U-wall coping overhangs -> 0 corner overlap!)
        c_lo, c_hi = fixed - 0.045, fixed + T + 0.045
        if axis == "U":
            i0 = 0.065 if cap_s0_mat else 0.008
            i1 = 0.065 if cap_s1_mat else 0.008
            g_trim.add_box(s0 + i0, s1 - i1, c_lo, c_hi, z_top + 0.008, z_top + 0.16, "FSTC_Limestone")
        else:
            g_trim.add_box(c_lo, c_hi, s0 + 0.055, s1 - 0.055, z_top + 0.008, z_top + 0.16, "FSTC_Limestone")

    # ------------------------------------------------------------------
    # ALL 32 DISJOINT, WATERTIGHT EXTERIOR PERIMETER WALLS (GIS FID 664)
    # Outer-corner ends stay brick (cap=None); re-entrant inner-corner ends are painted FSTC_Drywall!
    # ------------------------------------------------------------------
    # SOUTH FACING WALLS (axis="U", out_dir=-1)
    add_wall_with_windows("U", 0.000, 13.074, 23.533, -1, Z_PARAPET, [15.75, 20.85], win_w=1.85, n_cols=2, cap_s0_mat=None, cap_s1_mat=None)
    add_wall_with_windows("U", 3.861, 23.533, 31.056, -1, Z_PARAPET, [25.60, 29.00], win_w=1.85, n_cols=2, cap_s0_mat="FSTC_Drywall", cap_s1_mat="FSTC_Drywall")
    # 3. SOUTH CENTRAL COMMUNITY PAVILION (u=31.056..43.220, v=0.492): 3 full-height curtain wall bays + 4 GIS piers!
    add_curtain_wall_segment("U", 0.492, 31.056, 43.220, -1, Z_PAV_PAR,
                             [(31.94, 34.68), (35.76, 38.51), (39.59, 42.34)], f1_door_bay=37.135)
    # 4 GIS protruding piers (v=0.205..0.484 -> 8mm clear of v=0.492 main wall face -> ZERO overlap!)
    for (pa, pb) in ((30.86, 31.93), (34.69, 35.75), (38.52, 39.58), (42.35, 43.41)):
        g_trim.add_box(pa, pb, 0.205, 0.484, Z_GRADE, Z_PLINTH, "FSTC_Limestone")
        g_trim.add_box(pa, pb, 0.205, 0.484, Z_PLINTH + 0.008, 3.92, "FSTC_Brick")
        g_trim.add_box(pa, pb, 0.205, 0.484, 3.928, 4.24, "FSTC_Limestone")
        g_trim.add_box(pa, pb, 0.205, 0.484, 4.248, 21.44, "FSTC_Brick")
        g_trim.add_box(pa, pb, 0.205, 0.484, 21.448, 21.79, "FSTC_Limestone")
        g_trim.add_box(pa, pb, 0.205, 0.484, 21.798, Z_PAV_PAR, "FSTC_Brick")
        g_trim.add_box(pa - 0.03, pb + 0.03, 0.175, 0.435, Z_PAV_PAR + 0.008, Z_PAV_PAR + 0.16, "FSTC_Limestone")
    # Limestone frieze signage backing band across South Pavilion above curved canopy (Z = 3.94..4.78)
    g_trim.add_box(31.80, 42.48, 0.10, 0.195, 3.94, 4.78, "FSTC_Limestone")
    # Graceful Curved Cantilevered Entrance Canopy w/ Masonry Brackets, Diagonal Tension Tie-Rods & Recessed Soffit Downlights!
    for j in range(16):
        a0 = math.pi * j / 16.0; a1 = math.pi * (j + 1) / 16.0
        u_a = 37.135 - 2.20 * math.cos(a0); z_a = 2.98 + 0.58 * math.sin(a0)
        u_b = 37.135 - 2.20 * math.cos(a1); z_b = 2.98 + 0.58 * math.sin(a1)
        poly_arc = [(u_a, z_a), (u_b, z_b), (u_b, z_b + 0.14), (u_a, z_a + 0.14)]
        g_trim.add_extrude_v(poly_arc, -0.34, 0.192, "FSTC_DarkBronze_Metal")
    # Finished horizontal canopy fascia & soffit return + recessed entry LED downlights (NO stray bar across transom!)
    g_trim.add_box(34.92, 39.35, -0.34, 0.192, 2.90, 2.98, "FSTC_DarkBronze_Metal")
    for du_l in (-0.85, 0.85):
        g_trim.add_cyl(37.135 + du_l, -0.08, 2.885, 2.898, 0.09, "FSTC_LampWarm", 12)
    # Crisp dark-bronze masonry mounting brackets cleanly disjoint below canopy fascia & wall flange (0 SAT overlap!)
    for bu0, bu1 in ((34.92, 35.12), (39.15, 39.35)):
        g_trim.add_box(bu0, bu1, 0.06, 0.152, 2.66, 2.890, "FSTC_DarkBronze_Metal")
        g_trim.add_box(bu0 - 0.04, bu1 + 0.04, 0.160, 0.195, 2.60, 2.890, "FSTC_DarkBronze_Metal")
    # Twin diagonal stainless steel tension tie-rods anchoring outer canopy corners up to clevis plates on limestone frieze!
    for tu in (35.12, 39.15):
        g_trim.add_cyl_axis((tu, -0.26, 3.16), (tu, 0.08, 4.18), 0.018, "FSTC_Stainless", 10)
        g_trim.add_box(tu - 0.07, tu + 0.07, 0.05, 0.094, 4.10, 4.26, "FSTC_DarkBronze_Metal")  # frieze anchor clevis plate
    g_trim.add_box(34.95, 39.32, -0.35, 0.470, Z_GRADE, Z_GRADE + 0.155, "FSTC_Limestone")

    add_wall_with_windows("U", 3.861, 43.220, 50.746, -1, Z_PARAPET, [45.28, 48.68], win_w=1.85, n_cols=2, cap_s0_mat="FSTC_Drywall", cap_s1_mat="FSTC_Drywall")
    add_wall_with_windows("U", 0.000, 50.746, 61.204, -1, Z_PARAPET, [53.45, 58.55], win_w=1.85, n_cols=2, cap_s0_mat=None, cap_s1_mat=None)
    add_curtain_wall_segment("U", 12.852, 9.443, 13.074, -1, Z_PARAPET, [(9.98, 12.68)], cap_s0_mat=None, cap_s1_mat="FSTC_Drywall")
    add_wall_with_windows("U", 16.485, 0.000, 9.443, -1, Z_PARAPET, [2.55, 6.55], win_w=1.80, n_cols=2, cap_s0_mat=None, cap_s1_mat="FSTC_Drywall")
    add_curtain_wall_segment("U", 12.852, 61.204, 64.834, -1, Z_PARAPET, [(61.60, 64.30)], cap_s0_mat="FSTC_Drywall", cap_s1_mat=None)
    add_wall_with_windows("U", 16.485, 64.834, 74.278, -1, Z_PARAPET, [67.72, 71.72], win_w=1.80, n_cols=2, cap_s0_mat="FSTC_Drywall", cap_s1_mat=None)

    # NORTH FACING WALLS (axis="U", out_dir=+1, fixed = v_outer - T)
    add_wall_with_windows("U", 26.950 - T, 0.000, 7.108, +1, Z_PARAPET, [3.45], win_w=1.85, n_cols=2, cap_s0_mat=None, cap_s1_mat="FSTC_Drywall")
    add_wall_with_windows("U", 37.211 - T, 7.108, 17.567, +1, Z_PARAPET, [9.10, 12.34, 15.58], win_w=1.85, n_cols=2, cap_s0_mat=None, cap_s1_mat=None)
    add_wall_with_windows("U", 19.990 - T, 17.567, 30.577, +1, Z_PARAPET, [19.85, 23.60, 27.60], win_w=1.80, n_cols=2, cap_s0_mat="FSTC_Drywall", cap_s1_mat="FSTC_Drywall")
    # Wall 13 (North Core Stairwell Projection): F2-F6 stair windows + F1 upper stairwell windows cleanly above F1 mid-landing!
    add_wall_with_windows("U", 21.767 - T, 30.577, 43.701, +1, Z_PAV_PAR, [32.60, 41.65], win_w=1.70, n_cols=2,
                          fl_range=range(1, 6), cap_s0_mat=None, cap_s1_mat=None,
                          extra_ops=[(31.75, 33.45, 2.34, 3.62), (40.80, 42.50, 2.34, 3.62)])
    for sc in (32.60, 41.65):
        add_modern_window(g_trim, g_glass, "U", 21.767, T, sc - 0.85, sc + 0.85, 2.34, 3.62, out_dir=+1, n_cols=2, has_transom=False)
    # Wall 14 (North-East Core): F1 windows at u=46.68 & 50.68 are ADA Public Restrooms -> Frosted Privacy Glass!
    add_wall_with_windows("U", 19.990 - T, 43.701, 56.711, +1, Z_PARAPET, [46.68, 50.68, 54.42], win_w=1.80, n_cols=2,
                          cap_s0_mat="FSTC_Drywall", cap_s1_mat="FSTC_Drywall", f1_frosted_centers=[46.68, 50.68])
    add_wall_with_windows("U", 37.212 - T, 56.711, 67.170, +1, Z_PARAPET, [58.70, 61.94, 65.18], win_w=1.85, n_cols=2, cap_s0_mat=None, cap_s1_mat=None)
    add_wall_with_windows("U", 26.950 - T, 67.170, 74.278, +1, Z_PARAPET, [70.82], win_w=1.85, n_cols=2, cap_s0_mat="FSTC_Drywall", cap_s1_mat=None)

    # WEST FACING WALLS (axis="V", out_dir=-1, fixed = u_outer)
    add_wall_with_windows("V", 0.000, 16.485 + T, 26.950 - T, -1, Z_PARAPET, [18.50, 21.72, 24.94], win_w=1.85, n_cols=2)
    add_wall_with_windows("V", 7.108, 26.950 - T, 37.211 - T, -1, Z_PARAPET, [29.40, 33.80], win_w=1.80, n_cols=2)
    # Wall 19 (SW Corner Bay West Wall): North end (s1) is re-entrant interior pier -> FSTC_Drywall!
    add_curtain_wall_segment("V", 9.443, 12.852 + T, 16.485 + T, -1, Z_PARAPET, [(13.50, 16.10)], cap_s0_mat="FSTC_Drywall", cap_s1_mat="FSTC_Drywall")
    add_wall_with_windows("V", 13.074, T, 12.852 + T, -1, Z_PARAPET, [2.45, 6.20, 9.75], win_w=1.80, n_cols=2)
    add_wall_with_windows("V", 31.056, 0.492 + T, 3.861 + T, -1, Z_PAV_PAR, [2.25], win_w=1.50, n_cols=2)
    add_wall_with_windows("V", 30.577, 19.990 - T, 21.767 - T, -1, Z_PAV_PAR, [])
    add_wall_with_windows("V", 50.746, T, 3.861 + T, -1, Z_PARAPET, [2.10], win_w=1.40, n_cols=2)
    add_wall_with_windows("V", 56.711, 19.990 - T, 37.212 - T, -1, Z_PARAPET, [22.80, 26.90, 30.80, 34.40], win_w=1.80, n_cols=2)

    # EAST FACING WALLS (axis="V", out_dir=+1, fixed = u_outer - T)
    add_wall_with_windows("V", 23.533 - T, T, 3.861 + T, +1, Z_PARAPET, [2.10], win_w=1.40, n_cols=2)
    add_wall_with_windows("V", 17.567 - T, 19.990 - T, 37.211 - T, +1, Z_PARAPET, [22.80, 26.90, 30.80, 34.40], win_w=1.80, n_cols=2)
    add_wall_with_windows("V", 43.220 - T, 0.492 + T, 3.861 + T, +1, Z_PAV_PAR, [2.25], win_w=1.50, n_cols=2)
    add_wall_with_windows("V", 43.701 - T, 19.990 - T, 21.767 - T, +1, Z_PAV_PAR, [])
    add_wall_with_windows("V", 61.204 - T, T, 12.852 + T, +1, Z_PARAPET, [2.45, 6.20, 9.75], win_w=1.80, n_cols=2)
    # Wall 30 (SE Corner Bay East Wall): North end (s1) is re-entrant interior pier in F1 Fitness Room -> FSTC_Drywall (ZERO exposed brick indoors!)
    add_curtain_wall_segment("V", 64.834 - T, 12.852 + T, 16.485 + T, +1, Z_PARAPET, [(13.50, 16.10)], cap_s0_mat="FSTC_Drywall", cap_s1_mat="FSTC_Drywall")
    add_wall_with_windows("V", 67.170 - T, 26.950 - T, 37.212 - T, +1, Z_PARAPET, [29.40, 33.80], win_w=1.80, n_cols=2)
    add_wall_with_windows("V", 74.278 - T, 16.485 + T, 26.950 - T, +1, Z_PARAPET, [18.50, 21.72, 24.94], win_w=1.85, n_cols=2)

    # ------------------------------------------------------------------
    # FLAT EPDM MEMBRANE ROOF DECK (DISJOINT RECTANGLES, STRICTLY INSET INSIDE ALL EXTERIOR WALLS!)
    # ------------------------------------------------------------------
    M = T + 0.008  # 8mm clearance from parapet inner face (ZERO SAT overlap!)
    ROOF_RECTS = [
        (13.074 + M, 23.533 - M, 0.000 + M,  3.861 + M),
        (31.056 + M, 43.220 - M, 0.492 + M,  3.861 + M),
        (50.746 + M, 61.204 - M, 0.000 + M,  3.861 + M),
        (13.074 + M, 61.204 - M, 3.861 + M, 19.990 - M),
        (30.577 + M, 43.701 - M, 19.990 - M, 21.767 - M),
        (9.443  + M, 13.074 + M, 12.852 + M, 16.485 + M),
        (61.204 - M, 64.834 - M, 12.852 + M, 16.485 + M),
        (0.000  + M, 13.074 + M, 16.485 + M, 26.950 - M),
        (13.074 + M, 17.567 - M, 19.990 - M, 26.950 - M),
        (7.108  + M, 17.567 - M, 26.950 - M, 37.211 - M),
        (61.204 - M, 74.278 - M, 16.485 + M, 26.950 - M),
        (56.711 + M, 61.204 - M, 19.990 - M, 26.950 - M),
        (56.711 + M, 67.170 - M, 26.950 - M, 37.212 - M),
    ]
    for (u0, u1, v0, v1) in ROOF_RECTS:
        g_roof.add_box(u0, u1, v0, v1, 21.468, Z_ROOF - 0.008, "FSTC_EPDM", {"D": "FSTC_ACT"})

    # ------------------------------------------------------------------
    # CENTRAL ELEVATOR & MECHANICAL PENTHOUSE (Z = 21.82 .. 24.68 m!) w/ recessed EPDM deck & coping rim!
    pu0, pu1, pv0, pv1 = 29.80, 44.50, 12.20, 19.30
    g_shell.add_box(pu0, pu1, pv0, pv1, Z_ROOF + 0.008, Z_PENT_T - 0.14, "FSTC_Brick", {"U": "FSTC_EPDM"})
    # Perimeter limestone coping rim framing recessed EPDM penthouse deck (4 disjoint strips -> 0 overlap!)
    g_trim.add_box(pu0 - 0.06, pu1 + 0.06, pv0 - 0.06, pv0 + 0.30, Z_PENT_T - 0.132, Z_PENT_T, "FSTC_Limestone")
    g_trim.add_box(pu0 - 0.06, pu1 + 0.06, pv1 - 0.30, pv1 + 0.06, Z_PENT_T - 0.132, Z_PENT_T, "FSTC_Limestone")
    g_trim.add_box(pu0 - 0.06, pu0 + 0.30, pv0 + 0.308, pv1 - 0.308, Z_PENT_T - 0.132, Z_PENT_T, "FSTC_Limestone")
    g_trim.add_box(pu1 - 0.30, pu1 + 0.06, pv0 + 0.308, pv1 - 0.308, Z_PENT_T - 0.132, Z_PENT_T, "FSTC_Limestone")
    # Louvered mechanical intake grilles with real 3D angled horizontal louver slats on South, West & East penthouse walls!
    for lu_a, lu_b in ((31.20, 34.80), (39.50, 43.10)):
        g_roof.add_box(lu_a, lu_b, pv0 - 0.045, pv0 - 0.008, Z_ROOF + 0.55, Z_ROOF + 2.05, "FSTC_DarkBronze_Metal")
        for k in range(7):
            lz = Z_ROOF + 0.68 + k * 0.19
            g_roof.add_angled_box(0.5*(lu_a+lu_b), pv0 - 0.068, lz, (lu_b - lu_a) - 0.14, 0.055, 0.065, math.radians(28.0), 0.0, 0.0, "FSTC_Louver_Metal")
    for side_u, sgn in ((pu0, -1), (pu1, 1)):
        c0, c1 = (side_u - 0.045, side_u - 0.008) if sgn < 0 else (side_u + 0.008, side_u + 0.045)
        g_roof.add_box(c0, c1, 14.00, 17.50, Z_ROOF + 0.55, Z_ROOF + 2.05, "FSTC_DarkBronze_Metal")
        slat_u = (side_u - 0.068) if sgn < 0 else (side_u + 0.068)
        for k in range(7):
            lz = Z_ROOF + 0.68 + k * 0.19
            g_roof.add_angled_box(slat_u, 15.75, lz, 0.055, 3.36, 0.065, 0.0, sgn*math.radians(-28.0), 0.0, "FSTC_Louver_Metal")
    # Commercial Steel Rooftop Penthouse Access Door (recessed dark-bronze frame, threshold, vision lite, stainless kickplate & chrome lever!)
    g_roof.add_box(36.52, 37.78, pv0 - 0.058, pv0 - 0.008, Z_ROOF + 0.015, Z_ROOF + 0.08, "FSTC_HVAC_Metal")        # aluminum threshold
    g_roof.add_box(36.54, 36.62, pv0 - 0.056, pv0 - 0.008, Z_ROOF + 0.085, Z_ROOF + 2.22, "FSTC_DarkBronze_Metal")  # W jamb
    g_roof.add_box(37.68, 37.76, pv0 - 0.056, pv0 - 0.008, Z_ROOF + 0.085, Z_ROOF + 2.22, "FSTC_DarkBronze_Metal")  # E jamb
    g_roof.add_box(36.622, 37.678, pv0 - 0.056, pv0 - 0.008, Z_ROOF + 2.14, Z_ROOF + 2.22, "FSTC_DarkBronze_Metal") # head
    g_roof.add_box(36.63, 37.67, pv0 - 0.042, pv0 - 0.010, Z_ROOF + 0.09, Z_ROOF + 2.13, "FSTC_SteelDark")          # steel door leaf
    g_roof.add_box(36.66, 37.64, pv0 - 0.054, pv0 - 0.045, Z_ROOF + 0.10, Z_ROOF + 0.36, "FSTC_Stainless")          # stainless kickplate
    g_roof.add_box(37.24, 37.50, pv0 - 0.055, pv0 - 0.045, Z_ROOF + 1.24, Z_ROOF + 1.94, "FSTC_ScreenDark")         # vision lite glass
    g_roof.add_box(37.42, 37.58, pv0 - 0.092, pv0 - 0.050, Z_ROOF + 1.02, Z_ROOF + 1.055, "FSTC_Chrome")            # chrome lever handle

    # 4 Detailed Rooftop Air Handling Units (RTUs / AHUs) with TRUE cylindrical hollow fan shrouds, pitched blades & protective wire grilles!
    def add_rtu(u0, u1, v0, v1, duct_to_u=None):
        g_roof.add_box(u0, u1, v0, v1, Z_ROOF + 0.01, Z_ROOF + 0.34, "FSTC_SteelDark")
        g_roof.add_box(u0 + 0.06, u1 - 0.06, v0 + 0.06, v1 - 0.06, Z_ROOF + 0.345, Z_ROOF + 1.65, "FSTC_HVAC_Metal")
        g_roof.add_box(u0 + 0.40, u1 - 0.40, v0 + 0.015, v0 + 0.055, Z_ROOF + 0.55, Z_ROOF + 1.45, "FSTC_Louver_Metal")
        um = 0.5 * (u0 + u1); vm = 0.5 * (v0 + v1)
        for du in (-0.85, 0.85):
            if abs(du) < (u1 - u0) * 0.40:
                fc_u = um + du
                # Dark recessed circular fan well + smooth 24-seg hollow cylindrical fan shroud ring!
                g_roof.add_cyl(fc_u, vm, Z_ROOF + 1.658, Z_ROOF + 1.682, 0.48, "FSTC_FireboxDark", 20)
                g_roof.add_annulus(fc_u, vm, Z_ROOF + 1.672, Z_ROOF + 1.92, 0.46, 0.54, "FSTC_DarkBronze_Metal", 24)
                # Central cylindrical motor hub + 4 cleanly pitched airfoil fan blades
                g_roof.add_cyl(fc_u, vm, Z_ROOF + 1.69, Z_ROOF + 1.85, 0.11, "FSTC_SteelDark", 12)
                for bk in range(4):
                    ang = bk * math.pi * 0.5 + 0.35
                    bu = fc_u + 0.27 * math.cos(ang); bv = vm + 0.27 * math.sin(ang)
                    g_roof.add_angled_box(bu, bv, Z_ROOF + 1.77, 0.32, 0.10, 0.018, math.radians(24.0), 0.0, ang, "FSTC_HVAC_Metal")
                # Protective concentric wire fan grille rings + twin crossed guard bars sitting flush at shroud top!
                g_roof.add_annulus(fc_u, vm, Z_ROOF + 1.905, Z_ROOF + 1.928, 0.28, 0.305, "FSTC_SteelDark", 20)
                g_roof.add_annulus(fc_u, vm, Z_ROOF + 1.905, Z_ROOF + 1.928, 0.15, 0.175, "FSTC_SteelDark", 16)
                g_roof.add_box(fc_u - 0.47, fc_u + 0.47, vm - 0.014, vm + 0.014, Z_ROOF + 1.905, Z_ROOF + 1.928, "FSTC_SteelDark")
                g_roof.add_box(fc_u - 0.014, fc_u + 0.014, vm - 0.47, vm + 0.47, Z_ROOF + 1.930, Z_ROOF + 1.946, "FSTC_SteelDark")
        # Galvanized rooftop supply & return ductwork running to penthouse/curb
        if duct_to_u is not None:
            da, db = min(u1 + 0.01, duct_to_u), max(u0 - 0.01, duct_to_u)
            if duct_to_u > u1:
                g_roof.add_box(u1 + 0.01, duct_to_u, vm - 0.32, vm + 0.32, Z_ROOF + 0.45, Z_ROOF + 0.98, "FSTC_Duct_Steel")
            else:
                g_roof.add_box(duct_to_u, u0 - 0.01, vm - 0.32, vm + 0.32, Z_ROOF + 0.45, Z_ROOF + 0.98, "FSTC_Duct_Steel")

    add_rtu(21.50, 26.80, 11.20, 14.20, duct_to_u=29.78)
    add_rtu(47.50, 52.80, 11.20, 14.20, duct_to_u=44.52)
    add_rtu(10.00, 14.40, 20.50, 23.00)
    add_rtu(59.80, 64.20, 20.50, 23.00)

    # Rooftop Access Hatch & Walk Pads & Cast-Iron Roof Drains
    g_roof.add_box(35.20, 36.40, 8.20, 9.40, Z_ROOF + 0.01, Z_ROOF + 0.36, "FSTC_SteelDark")
    g_roof.add_box(35.12, 36.48, 8.12, 9.48, Z_ROOF + 0.365, Z_ROOF + 0.45, "FSTC_HVAC_Metal")
    for (du, dv) in ((18.3, 1.9), (55.9, 1.9), (6.5, 21.7), (67.8, 21.7), (12.3, 32.0), (61.9, 32.0), (26.5, 8.0), (47.8, 8.0)):
        g_roof.add_cyl(du, dv, Z_ROOF + 0.008, Z_ROOF + 0.055, 0.16, "FSTC_DarkBronze_Metal", 12)

# ==============================================================================
# 7. COMPLETE 6-FLOOR ENCLOSED INTERIOR (F1 COMMUNITY HUB + F2–F6 SUITES)
# ==============================================================================
def add_floor_slabs(g: MeshGroup, z_bot: float, z_top: float, top_mat: str, bot_mat: str = "FSTC_ACT",
                    cut_stairs_elev: bool = True):
    """Disjoint floor/ceiling structural slabs inset cleanly inside exterior walls, with stair/elevator shaft cutouts!"""
    M = EXT_T + 0.008
    # Core spine split around central vertical shaft (u=30.80..43.48, v=15.00..21.42) when cut_stairs_elev=True
    rects = [
        (13.074 + M, 23.533 - M, 0.000 + M,  3.861 + M),
        (31.056 + M, 43.220 - M, 0.492 + M,  3.861 + M),
        (50.746 + M, 61.204 - M, 0.000 + M,  3.861 + M),
        (9.443  + M, 13.074 + M, 12.852 + M, 16.485 + M),
        (61.204 - M, 64.834 - M, 12.852 + M, 16.485 + M),
        (0.000  + M, 13.074 + M, 16.485 + M, 26.950 - M),
        (13.074 + M, 17.567 - M, 19.990 - M, 26.950 - M),
        (7.108  + M, 17.567 - M, 26.950 - M, 37.211 - M),
        (61.204 - M, 74.278 - M, 16.485 + M, 26.950 - M),
        (56.711 + M, 61.204 - M, 19.990 - M, 26.950 - M),
        (56.711 + M, 67.170 - M, 26.950 - M, 37.212 - M),
    ]
    if cut_stairs_elev:
        # Core South of vertical core (v=3.861+M..15.00) + West & East flanks of core (v=15.00..19.99-M)
        rects.extend([
            (13.074 + M, 61.204 - M, 3.861 + M, 15.00),
            (13.074 + M, 30.80,      15.00,  19.990 - M),
            (43.48,      61.204 - M, 15.00,  19.990 - M),
            # Elevator lobby landing between stairs (u=34.35..39.95, v=15.00..17.60)
            (34.35,      39.95,      15.00,  17.60),
            # Stair North landings (u=30.80..34.35 & 39.95..43.48, v=19.20..21.767-M)
            (30.80,      34.35,      19.20,  21.767 - M),
            (39.95,      43.48,      19.20,  21.767 - M),
        ])
    else:
        rects.extend([
            (13.074 + M, 61.204 - M, 3.861 + M,  19.990 - M),
            (30.577 + M, 43.701 - M, 19.990 - M, 21.767 - M),
        ])
    for (u0, u1, v0, v1) in rects:
        g.add_box(u0, u1, v0, v1, z_bot, z_top, top_mat, {"D": bot_mat})

def add_vertical_core(g_struct: MeshGroup, g_glass: MeshGroup, fl: int):
    """Twin passenger elevator lobby + West & East enclosed steel-stringer fire stairwells on floor fl."""
    zf, zc = FLOOR_Z[fl], CLG_Z[fl]
    M = EXT_T + 0.008
    # Elevator shaft enclosure (u=34.35..39.95, v=17.77..21.767-M, strictly behind South limestone wall!)
    g_struct.add_box(34.35, 34.50, 17.77, 21.767 - M, zf + 0.002, zc - 0.002, "FSTC_Drywall")
    g_struct.add_box(39.80, 39.95, 17.77, 21.767 - M, zf + 0.002, zc - 0.002, "FSTC_Drywall")
    g_struct.add_box(37.08, 37.22, 17.77, 21.767 - M, zf + 0.002, zc - 0.002, "FSTC_Drywall")
    # South elevator hoistway wall spanning FULL width 34.35..39.95 (seals corner slit cleanly!)
    g_struct.add_wall_openings("U", 17.60, 0.16, 34.35, 39.95, zf + 0.002, zc - 0.002,
                               [(35.15, 36.45, zf + 0.002, zf + 2.22), (37.85, 39.15, zf + 0.002, zf + 2.22)],
                               "FSTC_Limestone")
    for ec in (35.80, 38.50):
        # Brushed stainless twin sliding elevator doors + transom frame + floor indicator
        g_struct.add_box(ec - 0.64, ec - 0.006, 17.64, 17.70, zf + 0.008, zf + 2.20, "FSTC_Stainless")
        g_struct.add_box(ec + 0.006, ec + 0.64, 17.64, 17.70, zf + 0.008, zf + 2.20, "FSTC_Stainless")
        g_struct.add_box(ec - 0.16, ec + 0.16, 17.56, 17.59, zf + 2.34, zf + 2.50, "FSTC_DarkBronze_Metal")
    # Center call button panel
    g_struct.add_box(37.08, 37.22, 17.56, 17.59, zf + 1.05, zf + 1.28, "FSTC_Stainless")

    # West & East Enclosed Fire Stairwells (u=30.80..34.35 & 39.95..43.48, v=15.00..21.42)
    for (su0, su1, side) in ((30.80, 34.35, "W"), (39.95, 43.48, "E")):
        # Enclosing side walls
        outer_u = su0 if side == "W" else (su1 - INT_T)
        inner_u = (su1 - INT_T) if side == "W" else su0
        g_struct.add_box(outer_u, outer_u + INT_T, 15.00, 19.990 - M, zf + 0.002, zc - 0.002, "FSTC_Drywall")
        g_struct.add_box(inner_u, inner_u + INT_T, 15.00, 17.60,      zf + 0.002, zc - 0.002, "FSTC_Drywall")
        # South fire stairwell wall with framed vision-glass fire door!
        dc = 0.5 * (su0 + su1)
        g_struct.add_wall_openings("U", 14.86, INT_T, su0, su1, zf + 0.002, zc - 0.002,
                                   [(dc - 0.50, dc + 0.50, zf + 0.002, zf + 2.16)], "FSTC_Drywall")
        add_framed_door(g_struct, g_glass, "U", 14.86, dc, zf, w=1.00, h=2.16,
                        fire_vision=True, room_plate=False, door_mat="FSTC_SteelDark")

        # Continuous sloped steel-stringer stair flight ascending to next floor (F1->F2..F5->F6)
        if fl < 5:
            z_next = FLOOR_Z[fl + 1]
            z_mid = 0.5 * (zf + z_next)
            # Lower half-flight South->North (west half of stairwell) + intermediate landing + upper half-flight North->South!
            um = 0.5 * (su0 + su1)
            add_stair_flight(g_struct, su0 + 0.16, um - 0.06, 15.30, 19.15, zf, z_mid,
                             run_dir=+1, rail_west=False, rail_east=True)
            # Intermediate North landing at z_mid
            g_struct.add_box(su0 + 0.15, su1 - 0.15, 19.15, 21.40, z_mid - 0.16, z_mid, "FSTC_Concrete")
            add_stair_flight(g_struct, um + 0.06, su1 - 0.16, 15.30, 19.15, z_mid, z_next,
                             run_dir=-1, rail_west=True, rail_east=False)
        # Guardrail on open stair well edge at landing on upper floors (fl >= 1)
        if fl >= 1:
            add_guardrail(g_struct, "U", 19.22, su0 + 0.16, su1 - 0.16, zf, zf + 1.04)

        # Bright physical LED ceiling/landing fixtures + invisible native Cycles AREA lights cleanly over flat open landings!
        add_ceiling_fixture(g_struct, f"LT_F{fl+1}_Stair{side}_S", 0.5*(su0 + su1), 15.14, zc, power=220.0, kind="drum", size=(0.45, 0.45), color=(0.98, 0.97, 0.94))
        add_ceiling_fixture(g_struct, f"LT_F{fl+1}_Stair{side}_N", 0.5*(su0 + su1), 20.30, zc, power=200.0, kind="drum", size=(0.55, 0.55), color=(0.98, 0.97, 0.94))

def build_ground_floor(g_s: MeshGroup, g_f: MeshGroup, g_glass: MeshGroup):
    """Ground Floor (F1): First Street Towers Community Center Hub!"""
    zf, zc = FLOOR_Z[0], CLG_Z[0]
    M = EXT_T + 0.008

    # Ground Floor Slab (Z=0.00..0.16) & Floor 1->2 Structural Slab (Z=3.96..4.26)
    add_floor_slabs(g_s, Z_GRADE, zf, top_mat="FSTC_Terrazzo", bot_mat="FSTC_Concrete", cut_stairs_elev=False)
    add_floor_slabs(g_s, zc, FLOOR_Z[1], top_mat="FSTC_CarpetSuite", bot_mat="FSTC_ACT", cut_stairs_elev=True)
    add_vertical_core(g_s, g_glass, 0)

    # Acoustic Ceiling Grid T-bars along Main Concourse & Lobby (physical recessed grid 10mm below ACT!)
    for u_bar in range(14, 61, 2):
        g_s.add_box(u_bar - 0.015, u_bar + 0.015, 11.45, 13.75, zc - 0.022, zc - 0.008, "FSTC_CeilingGrid")
    for v_bar in (11.80, 12.60, 13.40):
        g_s.add_box(13.50, 60.80, v_bar - 0.015, v_bar + 0.015, zc - 0.022, zc - 0.008, "FSTC_CeilingGrid")

    # ------------------------------------------------------------------
    # MAIN CONCOURSE & ROOM PARTITIONS (F1)
    # ------------------------------------------------------------------
    # South side of Main Concourse (v=11.26..11.40) + crisp cased portal trim & continuous white baseboards!
    g_s.add_wall_openings("U", 11.26, INT_T, 13.42, 31.05, zf + 0.002, zc - 0.002,
                          [(20.80, 23.60, zf + 0.002, zf + 2.60)], "FSTC_Drywall")
    add_cased_portal(g_s, "U", 11.26, INT_T, 20.80, 23.60, zf, zf + 2.60, "FSTC_WhiteTrim")
    add_baseboard(g_f, "U", 11.40, +1, 13.45, 20.78, zf); add_baseboard(g_f, "U", 11.40, +1, 23.62, 31.04, zf)
    add_baseboard(g_f, "U", 11.26, -1, 13.45, 20.78, zf); add_baseboard(g_f, "U", 11.26, -1, 23.62, 25.38, zf)

    # Multipurpose Room (u=43.22..60.86, v=0.35..11.26) — cased double portal + baseboards!
    g_s.add_wall_openings("U", 11.26, INT_T, 43.22, 60.86, zf + 0.002, zc - 0.002,
                          [(49.60, 51.60, zf + 0.002, zf + 2.40)], "FSTC_Drywall")
    add_cased_portal(g_s, "U", 11.26, INT_T, 49.60, 51.60, zf, zf + 2.40, "FSTC_WhiteTrim")
    add_baseboard(g_f, "U", 11.40, +1, 43.24, 49.58, zf); add_baseboard(g_f, "U", 11.40, +1, 51.62, 60.84, zf)
    add_baseboard(g_f, "U", 11.26, -1, 43.24, 49.58, zf); add_baseboard(g_f, "U", 11.26, -1, 51.62, 60.84, zf)

    # Vertical dividers flanking Grand Lobby — cleanly trimmed cased architectural portals (ZERO raw drywall cutouts!)
    g_s.add_wall_openings("V", 31.05, INT_T, 4.20, 11.26, zf + 0.002, zc - 0.002,
                          [(5.20, 7.60, zf + 0.002, zf + 2.60)], "FSTC_Drywall")
    add_cased_portal(g_s, "V", 31.05, INT_T, 5.20, 7.60, zf, zf + 2.60, "FSTC_WhiteTrim")
    g_s.add_wall_openings("V", 43.08, INT_T, 4.20, 11.26, zf + 0.002, zc - 0.002,
                          [(6.40, 8.40, zf + 0.002, zf + 2.60)], "FSTC_Drywall")
    add_cased_portal(g_s, "V", 43.08, INT_T, 6.40, 8.40, zf, zf + 2.60, "FSTC_WhiteTrim")
    add_baseboard(g_f, "V", 43.08, -1, 4.24, 6.38, zf); add_baseboard(g_f, "V", 43.08, -1, 8.42, 11.24, zf)

    # North side of Main Concourse (v=13.80..13.94):
    # - Community Kitchen (u=13.42..24.00, v=13.94..19.65)
    # - Music Practice Rooms 1 & 2 (u=24.00..30.80, v=13.94..19.65)
    # - ADA Public Restrooms (Women's u=43.50..47.75, Men's u=47.75..52.00, v=13.94..19.65)
    # - Ground-Floor Laundry (u=52.00..56.80) & Fitness Studio (u=56.80..64.48)
    g_s.add_wall_openings("U", 13.80, INT_T, 13.42, 30.80, zf + 0.002, zc - 0.002,
                          [(18.20, 20.60, zf + 0.002, zf + 2.40),
                           (25.20, 26.15, zf + 0.002, zf + 2.16),
                           (28.60, 29.55, zf + 0.002, zf + 2.16)], "FSTC_Drywall")
    add_cased_portal(g_s, "U", 13.80, INT_T, 18.20, 20.60, zf, zf + 2.40, "FSTC_WhiteTrim")
    add_framed_door(g_s, g_glass, "U", 13.80, 25.675, zf, w=0.95, h=2.16, fire_vision=True, room_plate=True, plate_dir=-1)
    add_framed_door(g_s, g_glass, "U", 13.80, 29.075, zf, w=0.95, h=2.16, fire_vision=True, room_plate=True, plate_dir=-1)

    g_s.add_wall_openings("U", 13.80, INT_T, 43.48, 60.86, zf + 0.002, zc - 0.002,
                          [(44.20, 45.15, zf + 0.002, zf + 2.16),
                           (48.45, 49.40, zf + 0.002, zf + 2.16),
                           (53.80, 54.75, zf + 0.002, zf + 2.16),
                           (57.80, 59.60, zf + 0.002, zf + 2.40)], "FSTC_Drywall")
    add_cased_portal(g_s, "U", 13.80, INT_T, 57.80, 59.60, zf, zf + 2.40, "FSTC_WhiteTrim")
    add_framed_door(g_s, g_glass, "U", 13.80, 44.675, zf, w=0.95, h=2.16, fire_vision=False, room_plate=True, plate_dir=-1)
    add_framed_door(g_s, g_glass, "U", 13.80, 48.925, zf, w=0.95, h=2.16, fire_vision=False, room_plate=True, plate_dir=-1)
    add_framed_door(g_s, g_glass, "U", 13.80, 54.275, zf, w=0.95, h=2.16, fire_vision=True,  room_plate=True, plate_dir=-1)

    # Dividers between North-Core Rooms (strictly clear of North windows at u=19.85, 23.60, 27.60, 46.68, 50.68, 54.42!)
    for div_u in (24.75, 29.00, 47.75, 52.00, 56.55):
        # Wait: check 29.00 vs Music Room 2 door at 29.075 -> put Music 1/2 divider at u=27.20 (Wait: window at 27.60! Put at u=25.60? Wait: check window spans!)
        pass
    # North-West windows are at u=19.85 (±0.90 -> 18.95..20.75), 23.60 (22.70..24.50), 27.60 (26.70..28.50)
    # North-East windows are at u=46.68 (45.78..47.58), 50.68 (49.78..51.58), 54.42 (53.52..55.32)
    for div_u in (24.65, 28.65, 47.75, 51.85, 56.05):
        g_s.add_box(div_u, div_u + INT_T, 13.94, 19.990 - M, zf + 0.002, zc - 0.002, "FSTC_Drywall")

    # ------------------------------------------------------------------
    # 1. GRAND MAIN LOBBY, TRANSPARENT GLAZED ENTRANCE VESTIBULE, FRONT DESK & MAILROOM
    # ------------------------------------------------------------------
    # Transparent Glazed Aluminum Storefront Vestibule (u=35.60..38.68, v=0.86..2.66):
    # Slim dark-bronze perimeter mullions + clear vision glass side walls + inner double glass doors w/ pulls + recessed ceiling soffit!
    g_f.add_box(35.82, 38.46, 0.94, 2.52, zf + 0.008, zf + 0.020, "FSTC_EntryMat")
    # Vestibule dropped aluminum/drywall ceiling soffit (Z=3.20..3.32) with recessed LED downlight!
    g_s.add_box(35.58, 38.70, 0.86, 2.68, zf + 3.04, zf + 3.18, "FSTC_WhiteTrim")
    add_ceiling_fixture(g_f, "LT_F1_Vestibule", 37.14, 1.76, zf + 3.04, power=140.0, kind="drum", size=(0.55, 0.55))
    # Glazed West & East storefront side walls (slim 6cm mullions + clear glass panes!)
    for vu in (35.60, 38.62):
        g_s.add_box(vu, vu + 0.06, 0.86, 0.92, zf + 0.008, zf + 3.035, "FSTC_DarkBronze_Metal")
        g_s.add_box(vu, vu + 0.06, 2.60, 2.66, zf + 0.008, zf + 3.035, "FSTC_DarkBronze_Metal")
        g_s.add_box(vu, vu + 0.06, 0.922, 2.598, zf + 0.008, zf + 0.09, "FSTC_DarkBronze_Metal")
        g_s.add_box(vu, vu + 0.06, 0.922, 2.598, zf + 2.32, zf + 2.38, "FSTC_DarkBronze_Metal")
        g_s.add_box(vu, vu + 0.06, 0.922, 2.598, zf + 2.97, zf + 3.035, "FSTC_DarkBronze_Metal")
        g_glass.add_box(vu + 0.026, vu + 0.034, 0.93, 2.59, zf + 0.095, zf + 2.315, "FSTC_Glass")
        g_glass.add_box(vu + 0.026, vu + 0.034, 0.93, 2.59, zf + 2.385, zf + 2.965, "FSTC_Glass")
    # Inner North vestibule storefront wall (v=2.60..2.66) with double clear-glass push-bar entry doors & glazed transom!
    g_s.add_box(35.662, 36.14, 2.60, 2.66, zf + 0.008, zf + 0.09, "FSTC_DarkBronze_Metal")
    g_s.add_box(38.14, 38.618, 2.60, 2.66, zf + 0.008, zf + 0.09, "FSTC_DarkBronze_Metal")
    g_s.add_box(36.14, 36.20, 2.60, 2.66, zf + 0.008, zf + 3.035, "FSTC_DarkBronze_Metal")
    g_s.add_box(38.08, 38.14, 2.60, 2.66, zf + 0.008, zf + 3.035, "FSTC_DarkBronze_Metal")
    g_s.add_box(35.662, 38.618, 2.60, 2.66, zf + 2.32, zf + 2.38, "FSTC_DarkBronze_Metal")
    g_s.add_box(35.662, 38.618, 2.60, 2.66, zf + 2.97, zf + 3.035, "FSTC_DarkBronze_Metal")
    # Sidelight + Transom + Double inner clear glass doors w/ stainless horizontal push bars & vertical pulls
    g_glass.add_box(35.67, 36.135, 2.626, 2.634, zf + 0.095, zf + 2.315, "FSTC_Glass")
    g_glass.add_box(38.145, 38.61, 2.626, 2.634, zf + 0.095, zf + 2.315, "FSTC_Glass")
    g_glass.add_box(35.67, 38.61,  2.626, 2.634, zf + 2.385, zf + 2.965, "FSTC_Glass")
    for (da, db, pu) in ((36.22, 37.12, 37.04), (37.16, 38.06, 37.24)):
        g_s.add_box(da, db, 2.61, 2.65, zf + 0.02, zf + 0.16, "FSTC_DarkBronze_Metal")
        g_s.add_box(da, db, 2.61, 2.65, zf + 2.24, zf + 2.31, "FSTC_DarkBronze_Metal")
        g_glass.add_box(da + 0.04, db - 0.04, 2.626, 2.634, zf + 0.165, zf + 2.235, "FSTC_Glass")
        g_s.add_cyl(pu, 2.675, zf + 0.92, zf + 1.48, 0.015, "FSTC_Chrome", 10)
        g_s.add_box(da + 0.08, db - 0.08, 2.575, 2.605, zf + 0.98, zf + 1.03, "FSTC_Chrome")  # horizontal crash/push bar!

    # Reception Front Desk (L-shaped oak & limestone counter, u=31.8..35.4, v=7.2..11.0)
    g_f.add_box(34.50, 35.30, 7.20, 10.60, zf + 0.008, zf + 1.06, "FSTC_Oak")
    g_f.add_box(34.44, 35.36, 7.16, 10.64, zf + 1.065, zf + 1.12, "FSTC_Limestone")
    g_f.add_box(31.80, 34.48, 7.20, 7.95,  zf + 0.008, zf + 1.06, "FSTC_Oak")
    g_f.add_box(31.76, 34.43, 7.16, 7.99,  zf + 1.065, zf + 1.12, "FSTC_Limestone")
    # Front desk monitors + staff chairs
    for mv in (8.20, 9.60):
        g_f.add_box(34.62, 34.68, mv - 0.24, mv + 0.24, zf + 1.18, zf + 1.50, "FSTC_ScreenDark")
        g_f.add_box(34.64, 34.72, mv - 0.05, mv + 0.05, zf + 1.125, zf + 1.22, "FSTC_SteelDark")
        add_caster_chair(g_f, 33.90, mv, zf + 0.002, facing="E")

    # RECESSED PIGEONHOLE MAILROOM CUBBIES behind Front Desk (u=31.32..32.00, v=8.20..11.10)!
    # Solid oak cabinet surround + 6x5 grid of real recessed open pigeonhole cubbies with kraft mail/packages!
    g_f.add_box(31.26, 31.32, 8.20, 11.10, zf + 0.008, zf + 2.24, "FSTC_Walnut")  # back panel
    g_f.add_box(31.33, 31.82, 8.20, 11.10, zf + 0.008, zf + 0.78, "FSTC_Oak")     # parcel counter base
    g_f.add_box(31.342, 31.86, 8.18, 11.12, zf + 0.785, zf + 0.83, "FSTC_Quartz")  # mail sorting counter
    # Vertical & horizontal cubby dividers (v=8.24..11.06, Z=0.84..2.22)
    n_cols_m, n_rows_m = 7, 5
    for ci in range(n_cols_m + 1):
        cv = 8.24 + (11.06 - 8.24) * ci / n_cols_m
        g_f.add_box(31.33, 31.78, cv - 0.015, cv + 0.015, zf + 0.84, zf + 2.22, "FSTC_Oak")
    for ri in range(n_rows_m + 1):
        rz = zf + 0.84 + (2.22 - 0.84) * ri / n_rows_m
        g_f.add_box(31.33, 31.78, 8.26, 11.04, rz - 0.012, rz + 0.012, "FSTC_Oak")
    # Mail envelopes & small kraft parcel boxes tucked inside cubbies!
    for ci in range(n_cols_m):
        for ri in range(n_rows_m):
            if (ci + ri) % 2 == 0:
                cv = 8.24 + (11.06 - 8.24) * (ci + 0.5) / n_cols_m
                rz = zf + 0.84 + (2.22 - 0.84) * ri / n_rows_m + 0.018
                g_f.add_box(31.42, 31.72, cv - 0.12, cv + 0.12, rz, rz + 0.08 + 0.04*(ci%2), "FSTC_MailKraft")

    # Grand Lobby Lounge Seating (East half of Lobby u=37.4..42.4, v=4.0..10.5)
    g_f.add_box(37.60, 42.20, 4.40, 9.80, zf + 0.008, zf + 0.020, "FSTC_CarpetLounge")
    add_sofa(g_f, 39.90, 5.20, zf + 0.014, 2.20, 0.86, facing="N", fabric="FSTC_SofaCharcoal", pillow="FSTC_SofaGold")
    add_sofa(g_f, 39.90, 8.90, zf + 0.014, 2.20, 0.86, facing="S", fabric="FSTC_SofaCream", pillow="FSTC_SofaGold")
    add_table(g_f, 39.10, 40.70, 6.60, 7.50, zf + 0.014, h=0.45, top_mat="FSTC_Walnut")
    add_planter(g_f, 32.40, 3.50, zf + 0.002, 1.15)
    add_planter(g_f, 41.90, 3.50, zf + 0.002, 1.15)
    g_f.add_art_frame("V", 43.06, -1, 5.20, zf + 1.95, 1.50, 1.05, "FSTC_ArtCampus")
    g_f.add_art_frame("V", 43.06, -1, 9.60, zf + 1.95, 1.50, 1.05, "FSTC_ArtGold")

    # Lobby & Concourse Architectural Pendants & Recessed LED Troffers
    add_ceiling_fixture(g_f, "LT_F1_Lobby_1", 34.40, 4.60, zc, power=260.0, kind="pendant", size=(0.90, 0.90))
    add_ceiling_fixture(g_f, "LT_F1_Lobby_2", 39.90, 4.60, zc, power=260.0, kind="pendant", size=(0.90, 0.90))
    add_ceiling_fixture(g_f, "LT_F1_Lobby_3", 34.40, 9.20, zc, power=260.0, kind="pendant", size=(0.90, 0.90))
    add_ceiling_fixture(g_f, "LT_F1_Lobby_4", 39.90, 9.20, zc, power=260.0, kind="pendant", size=(0.90, 0.90))
    add_ceiling_fixture(g_f, "LT_F1_ElevLob", 37.14, 15.20, zc, power=220.0, kind="troffer", size=(0.60, 1.20))
    for ci, cu in enumerate((16.5, 22.5, 28.5, 45.8, 51.8, 57.8)):
        add_ceiling_fixture(g_f, f"LT_F1_Conc_{ci}", cu, 12.60, zc, power=180.0, kind="troffer", size=(0.60, 1.20))

    # ------------------------------------------------------------------
    # 2. FIRESIDE COMMUNITY LOUNGE (SW Core: u=13.45..31.00, v=0.40..11.20)
    # ------------------------------------------------------------------
    g_f.add_box(15.20, 29.20, 4.80, 10.40, zf + 0.008, zf + 0.020, "FSTC_CarpetLounge")
    # Modern Indiana Limestone Hearth Fireplace on North solid wall (u=25.4..28.6, v=10.50..11.24, clear of doors!)
    g_f.add_box(25.40, 28.60, 10.50, 11.24, zf + 0.008, zf + 0.42, "FSTC_Limestone")   # raised hearth bench
    g_f.add_box(25.70, 28.30, 10.72, 11.24, zf + 0.425, zc - 0.01, "FSTC_Limestone")   # chimney breast
    g_f.add_box(26.35, 27.65, 10.66, 10.715, zf + 0.50, zf + 1.28, "FSTC_FireboxDark") # recessed firebox
    g_f.add_box(26.52, 27.48, 10.60, 10.655, zf + 0.56, zf + 0.72, "FSTC_Ember")       # warm glowing hearth embers
    g_f.add_box(25.55, 28.45, 10.56, 10.71,  zf + 1.48, zf + 1.60, "FSTC_Walnut")      # walnut fireplace mantel
    g_f.add_art_frame("U", 10.71, -1, 27.00, zf + 2.38, 1.55, 1.05, "FSTC_ArtCampus")

    # Fireside seating group: 3 cushioned sofas + walnut coffee tables on legs + ceramic planters + open-front bookcases!
    add_sofa(g_f, 27.00, 6.80, zf + 0.014, 2.30, 0.88, facing="N", fabric="FSTC_SofaNavy", pillow="FSTC_SofaGold")
    add_sofa(g_f, 24.40, 8.60, zf + 0.014, 2.10, 0.86, facing="E", fabric="FSTC_SofaCream", pillow="FSTC_SofaGold")
    add_sofa(g_f, 29.50, 8.60, zf + 0.014, 2.10, 0.86, facing="W", fabric="FSTC_SofaCream", pillow="FSTC_SofaGold")
    add_table(g_f, 26.20, 27.80, 8.15, 9.05, zf + 0.014, h=0.45, top_mat="FSTC_Walnut")
    # Open-front filled oak bookcases flanking lounge north wall (clear of doorway!)
    add_bookcase(g_f, 16.40, 11.24, zf + 0.002, 1.80, facing="S")
    add_bookcase(g_f, 18.80, 11.24, zf + 0.002, 1.80, facing="S")
    # Sunlit South-West Study Tables (in SW bay u=14.6..22.2, v=1.6..5.6)
    for tv in (2.30, 5.40):
        add_table(g_f, 16.40, 19.60, tv - 0.55, tv + 0.55, zf + 0.014, h=0.75, top_mat="FSTC_Oak")
        for cu in (17.10, 18.00, 18.90):
            add_chair(g_f, cu, tv - 0.88, zf + 0.014, "N")
            add_chair(g_f, cu, tv + 0.88, zf + 0.014, "S")
    add_planter(g_f, 14.50, 1.30, zf + 0.002, 1.05)
    add_planter(g_f, 22.30, 1.30, zf + 0.002, 1.05)
    add_ceiling_fixture(g_f, "LT_F1_Fire_1", 18.20, 3.80, zc, power=240.0, kind="pendant", size=(0.85, 0.85))
    add_ceiling_fixture(g_f, "LT_F1_Fire_2", 18.20, 8.20, zc, power=240.0, kind="pendant", size=(0.85, 0.85))
    add_ceiling_fixture(g_f, "LT_F1_Fire_3", 27.00, 8.20, zc, power=280.0, kind="pendant", size=(0.95, 0.95))

    # ------------------------------------------------------------------
    # 3. MULTIPURPOSE MEETING & STUDY ROOM (SE Core: u=43.25..60.80, v=0.40..11.20)
    # Carpet strictly INSIDE building footprint (v>=4.30 under forecourt, v>=0.70 inside SE wing!)
    # ------------------------------------------------------------------
    g_f.add_box(44.20, 59.60, 4.35, 10.40, zf + 0.008, zf + 0.020, "FSTC_CarpetSuite")
    g_f.add_box(51.40, 59.60, 0.70, 4.30,  zf + 0.008, zf + 0.020, "FSTC_CarpetSuite")
    # 3 Modular Walnut Conference Tables + 18 Ergonomic Chairs
    for tu in (47.40, 52.00, 56.60):
        add_table(g_f, tu - 0.70, tu + 0.70, 4.40, 8.20, zf + 0.014, h=0.75, top_mat="FSTC_Walnut")
        for cv in (5.00, 6.30, 7.60):
            add_chair(g_f, tu - 1.02, cv, zf + 0.014, "E", seat_mat="FSTC_SofaNavy")
            add_chair(g_f, tu + 1.02, cv, zf + 0.014, "W", seat_mat="FSTC_SofaNavy")
    # Solid North Wall Whiteboard + 85" Presentation Screen + Podium + Bookcases
    g_f.add_box(45.20, 48.20, 11.18, 11.24, zf + 1.15, zf + 2.35, "FSTC_WhiteTrim")
    g_f.add_box(45.28, 48.12, 11.15, 11.178, zf + 1.22, zf + 2.28, "FSTC_Whiteboard")
    g_f.add_box(53.40, 55.60, 11.16, 11.24, zf + 1.22, zf + 2.48, "FSTC_SteelDark")
    g_f.add_box(53.48, 55.52, 11.14, 11.158, zf + 1.28, zf + 2.42, "FSTC_ScreenDark")
    add_lectern(g_f, 52.15, 9.75, zf, facing="S")  # detailed walnut presentation lectern w/ slanted desk & mic!
    add_bookcase(g_f, 57.80, 11.24, zf + 0.002, 1.80, facing="S")
    add_ceiling_fixture(g_f, "LT_F1_Multi_1", 47.40, 6.40, zc, power=240.0, kind="troffer", size=(0.60, 1.20))
    add_ceiling_fixture(g_f, "LT_F1_Multi_2", 52.00, 6.40, zc, power=240.0, kind="troffer", size=(0.60, 1.20))
    add_ceiling_fixture(g_f, "LT_F1_Multi_3", 56.60, 6.40, zc, power=240.0, kind="troffer", size=(0.60, 1.20))
    add_ceiling_fixture(g_f, "LT_F1_Multi_4", 55.80, 2.20, zc, power=200.0, kind="troffer", size=(0.60, 1.20))

    # ------------------------------------------------------------------
    # 4. COMMUNITY KITCHEN & CAFE COUNTER (u=9.85..24.60, v=13.95..19.60)
    # ------------------------------------------------------------------
    g_f.add_box(13.45, 24.60, 13.98, 19.60, zf + 0.008, zf + 0.018, "FSTC_KitchenTile")
    # East wall of Kitchen (u=24.60): Detailed Double-Door Fridge (split seam + freezer drawer + dispenser!), Range w/ CEILING-CONNECTED Chimney Hood, Base/Upper Cabinets, Backsplash & Island w/ Stools!
    g_f.add_box(23.82, 24.58, 18.40, 19.35, zf + 0.02, zf + 2.04, "FSTC_Stainless")  # refrigerator cabinet body
    g_f.add_box(23.79, 23.816, 18.42, 18.86, zf + 0.72, zf + 2.02, "FSTC_Stainless")  # left fridge door
    g_f.add_box(23.79, 23.816, 18.89, 19.33, zf + 0.72, zf + 2.02, "FSTC_Stainless")  # right fridge door
    g_f.add_box(23.79, 23.816, 18.42, 19.33, zf + 0.08, zf + 0.69, "FSTC_Stainless")  # bottom freezer drawer
    g_f.add_box(23.775, 23.788, 18.54, 18.74, zf + 1.18, zf + 1.54, "FSTC_SteelDark") # ice/water dispenser alcove
    g_f.add_cyl(23.765, 18.82, zf + 1.10, zf + 1.66, 0.012, "FSTC_Chrome", 8)
    g_f.add_cyl(23.765, 18.93, zf + 1.10, zf + 1.66, 0.012, "FSTC_Chrome", 8)
    g_f.add_cyl_axis((23.765, 18.62, zf + 0.61), (23.765, 19.13, zf + 0.61), 0.012, "FSTC_Chrome", 8)  # freezer bar handle
    g_f.add_box(23.84, 24.58, 16.90, 17.85, zf + 0.02, zf + 0.92, "FSTC_Stainless")  # commercial range
    g_f.add_box(23.90, 24.50, 16.98, 17.77, zf + 0.925, zf + 0.945, "FSTC_PianoBlack")  # glass cooktop
    g_f.add_box(23.81, 23.835, 17.02, 17.73, zf + 0.24, zf + 0.72, "FSTC_ScreenDark")   # oven glass door
    g_f.add_box(23.78, 23.805, 17.06, 17.69, zf + 0.74, zf + 0.77, "FSTC_Chrome")       # oven door bar handle
    # Commercial stainless range hood + FULL CEILING-CONNECTED EXHAUST DUCT CHIMNEY (NO floating hood!)
    g_f.add_box(23.84, 24.58, 16.85, 17.90, zf + 1.78, zf + 2.28, "FSTC_Stainless")
    g_f.add_box(24.10, 24.56, 17.12, 17.63, zf + 2.285, zc - 0.008, "FSTC_Stainless")
    # Subway tile backsplash behind kitchen counter & range
    g_f.add_box(24.60, 24.63, 14.30, 17.95, zf + 0.93, zf + 1.50, "FSTC_SubwayTile")
    # Countertop stainless microwave
    g_f.add_box(24.08, 24.54, 14.42, 14.96, zf + 0.91, zf + 1.24, "FSTC_Stainless")
    g_f.add_box(24.05, 24.075, 14.48, 14.84, zf + 0.96, zf + 1.19, "FSTC_ScreenDark")
    # Base cabinets + quartz counter + RECESSED stainless sink + gooseneck faucet along u=23.90..24.58 (v=14.3..16.85)!
    add_vanity_sink(g_f, "V", 24.62, 14.30, 16.85, zf + 0.018, out_dir=-1, n_sinks=1, h=0.90, mirror=False)
    # Cabinet door panels & brushed steel pulls on base & upper cabinets!
    for cv in (14.65, 15.25, 15.85, 16.45):
        g_f.add_box(24.02, 24.04, cv - 0.25, cv + 0.25, zf + 0.14, zf + 0.80, "FSTC_Oak")
        g_f.add_box(23.99, 24.01, cv - 0.01, cv + 0.01, zf + 0.62, zf + 0.76, "FSTC_Chrome")
    # Upper wall cabinets (v=14.30..16.80, Z=1.52..2.32)
    g_f.add_box(24.16, 24.58, 14.30, 16.80, zf + 1.52, zf + 2.32, "FSTC_Oak")
    for cv in (14.65, 15.25, 15.85, 16.45):
        g_f.add_box(24.13, 24.15, cv - 0.25, cv + 0.25, zf + 1.56, zf + 2.28, "FSTC_Oak")
        g_f.add_box(24.10, 24.12, cv - 0.01, cv + 0.01, zf + 1.62, zf + 1.78, "FSTC_Chrome")
    # Detailed Central Kitchen Prep Island (recessed dark toe-kick, paneled cabinet doors & pulls + quartz overhang + 3 barstools!)
    g_f.add_box(20.78, 22.14, 15.88, 17.72, zf + 0.02, zf + 0.11, "FSTC_SteelDark")   # recessed toe-kick
    g_f.add_box(20.72, 22.22, 15.80, 17.80, zf + 0.115, zf + 0.88, "FSTC_Oak")        # island cabinet base
    for iv in (16.15, 16.80, 17.45):
        g_f.add_box(22.225, 22.248, iv - 0.28, iv + 0.28, zf + 0.16, zf + 0.82, "FSTC_Oak")
        g_f.add_box(22.252, 22.272, iv - 0.01, iv + 0.01, zf + 0.64, zf + 0.78, "FSTC_Chrome")
        add_barstool(g_f, 20.30, iv, zf + 0.018)
    g_f.add_box(20.42, 22.34, 15.72, 17.88, zf + 0.885, zf + 0.935, "FSTC_Quartz")    # overhang quartz top!
    add_table(g_f, 15.40, 17.60, 15.60, 16.80, zf + 0.018, h=0.75, top_mat="FSTC_Oak")
    for cu in (15.90, 17.10):
        add_chair(g_f, cu, 15.25, zf + 0.018, "N")
        add_chair(g_f, cu, 17.15, zf + 0.018, "S")
    add_table(g_f, 10.60, 12.20, 14.00, 15.20, zf + 0.002, h=0.75, top_mat="FSTC_Oak")  # Corner Glazed Cafe Table!
    add_chair(g_f, 11.40, 13.65, zf + 0.002, "N")
    add_chair(g_f, 11.40, 15.55, zf + 0.002, "S")
    add_ceiling_fixture(g_f, "LT_F1_Kitch_1", 21.80, 16.80, zc, power=240.0, kind="troffer", size=(0.60, 1.20))
    add_ceiling_fixture(g_f, "LT_F1_Kitch_2", 16.50, 16.60, zc, power=200.0, kind="pendant", size=(0.75, 0.75))
    add_ceiling_fixture(g_f, "LT_F1_CornerW", 11.30, 14.60, zc, power=160.0, kind="pendant", size=(0.70, 0.70))

    # ------------------------------------------------------------------
    # 5. MUSIC PRACTICE ROOMS (u=24.80..30.78, v=13.95..19.60)
    # ------------------------------------------------------------------
    # Room 1 (u=24.80..28.62): Gloss-black Upright Piano relocated cleanly onto SOLID EAST WALL (ZERO window overlap!)
    g_f.add_box(25.10, 28.40, 14.30, 19.20, zf + 0.008, zf + 0.018, "FSTC_CarpetLounge")
    add_upright_piano(g_f, 28.60, 16.80, zf + 0.014, facing="W")
    # Acoustic fabric sound-absorbing wall panels on West wall
    for pv in (15.40, 16.80, 18.20):
        g_f.add_box(24.80, 24.85, pv - 0.45, pv + 0.45, zf + 0.90, zf + 2.30, "FSTC_SofaNavy")
    add_ceiling_fixture(g_f, "LT_F1_Music_1", 26.70, 16.60, zc, power=180.0, kind="troffer", size=(0.60, 1.20))

    # Room 2 (u=28.80..30.78): Digital Keyboard / Ensemble Practice Room
    g_f.add_box(29.00, 30.65, 14.40, 19.10, zf + 0.008, zf + 0.018, "FSTC_CarpetLounge")
    add_table(g_f, 29.35, 30.45, 17.80, 18.40, zf + 0.014, h=0.74, top_mat="FSTC_PianoBlack")
    add_chair(g_f, 29.90, 17.35, zf + 0.014, "N")
    add_ceiling_fixture(g_f, "LT_F1_Music_2", 29.80, 16.60, zc, power=140.0, kind="drum", size=(0.60, 0.60))

    # ------------------------------------------------------------------
    # 6. ADA PUBLIC RESTROOMS (Women's u=43.52..47.73, Men's u=47.90..51.83, v=13.95..19.60)
    #    - Vanity strictly clear of door swing!
    #    - Recessed porcelain undermount sinks + arched chrome faucets + mirrors
    #    - Hinged stall partitions & doors w/ latches + chrome ADA grab bars + sculpted porcelain toilets!
    # ------------------------------------------------------------------
    for r_idx, (ru0, ru1) in enumerate(((43.52, 47.73), (47.90, 51.83))):
        g_f.add_box(ru0 + 0.01, ru1 - 0.01, 13.96, 19.60, zf + 0.008, zf + 0.018, "FSTC_BathFloor")
        # Subway tile wainscot along East & West restroom walls (proud 10mm off drywall -> ZERO overlap!)
        g_f.add_box(ru0 + 0.010, ru0 + 0.026, 13.98, 19.56, zf + 0.02, zf + 1.52, "FSTC_SubwayTile")
        g_f.add_box(ru1 - 0.026, ru1 - 0.010, 13.98, 19.56, zf + 0.02, zf + 1.52, "FSTC_SubwayTile")
        # Quartz Double Vanity along WEST wall (strictly clear of entry door swing at v=13.95..15.20!)
        add_vanity_sink(g_f, "V", ru0 + 0.026, 15.80, 18.80, zf + 0.018, out_dir=+1, n_sinks=2, h=0.86, mirror=True)
        # Brushed aluminum mirror bezel + automatic chrome soap dispensers + stainless paper towel dispenser & trash bin!
        g_f.add_box(ru0 + 0.026, ru0 + 0.036, 15.84, 18.76, zf + 1.01, zf + 1.04, "FSTC_Chrome")
        g_f.add_box(ru0 + 0.026, ru0 + 0.036, 15.84, 18.76, zf + 1.98, zf + 2.01, "FSTC_Chrome")
        for sdv in (16.22, 17.72):
            g_f.add_cyl(ru0 + 0.14, sdv, zf + 0.88, zf + 1.02, 0.026, "FSTC_Chrome", 10)
        g_f.add_box(ru0 + 0.028, ru0 + 0.14, 15.10, 15.46, zf + 1.24, zf + 1.66, "FSTC_Stainless")  # wall paper-towel dispenser
        g_f.add_box(ru0 + 0.04, ru0 + 0.34, 15.08, 15.48, zf + 0.022, zf + 0.68, "FSTC_Stainless")  # stainless waste bin
        # 2 ADA & Standard Stalls along EAST wall cleanly offset South of frosted North window reveal (v <= 19.22!)
        for sv in (15.40, 17.30, 19.22):
            g_f.add_box(ru1 - 1.52, ru1 - 0.03, sv - 0.022, sv + 0.022, zf + 0.30, zf + 2.02, "FSTC_StallPanel")
        for st_idx, (sa, sb) in enumerate(((15.40, 17.30), (17.30, 19.22))):
            g_f.add_box(ru1 - 1.54, ru1 - 1.49, sa + 0.03, sa + 0.24, zf + 0.02, zf + 2.08, "FSTC_StallPanel")
            g_f.add_box(ru1 - 1.54, ru1 - 1.49, sb - 0.24, sb - 0.03, zf + 0.02, zf + 2.08, "FSTC_StallPanel")
            if st_idx == 0:
                g_f.add_box(ru1 - 1.535, ru1 - 1.505, sa + 0.26, sb - 0.26, zf + 0.32, zf + 1.98, "FSTC_StallPanel")
                g_f.add_box(ru1 - 1.555, ru1 - 1.536, sb - 0.36, sb - 0.28, zf + 1.06, zf + 1.12, "FSTC_Chrome")
            else:
                g_f.add_box(ru1 - 1.48, ru1 - 0.62, sb - 0.20, sb - 0.16, zf + 0.32, zf + 1.98, "FSTC_StallPanel")
                g_f.add_box(ru1 - 0.74, ru1 - 0.66, sb - 0.22, sb - 0.202, zf + 1.06, zf + 1.12, "FSTC_Chrome")
            add_toilet(g_f, ru1 - 0.03, 0.5*(sa + sb), zf + 0.018, facing="W")
            g_f.add_box(ru1 - 1.18, ru1 - 0.14, sa + 0.045, sa + 0.075, zf + 0.86, zf + 0.895, "FSTC_Chrome")
            g_f.add_box(ru1 - 0.085, ru1 - 0.055, 0.5*(sa+sb) - 0.45, 0.5*(sa+sb) + 0.45, zf + 0.86, zf + 0.895, "FSTC_Chrome")
            g_f.add_box(ru1 - 0.72, ru1 - 0.50, sa + 0.04, sa + 0.12, zf + 0.62, zf + 0.76, "FSTC_Stainless")  # TP dispenser
        add_ceiling_fixture(g_f, f"LT_F1_Bath_{r_idx}", 0.5*(ru0+ru1), 16.90, zc, power=210.0, kind="troffer", size=(0.60, 1.20), color=(0.98, 0.98, 0.96))

    # ------------------------------------------------------------------
    # 7. GROUND FLOOR LAUNDRY & FITNESS STUDIO (u=52.00..64.48, v=13.95..19.60)
    # ------------------------------------------------------------------
    # Laundry Room (u=52.00..56.02): 4 Detailed Commercial Front-Load Stainless Washers/Dryers + Folding Counter!
    g_f.add_box(52.02, 56.00, 13.98, 19.60, zf + 0.008, zf + 0.018, "FSTC_KitchenTile")
    for wv in (15.05, 16.10, 17.15, 18.20):
        add_washer_dryer(g_f, 52.08, wv, zf + 0.018, out_dir=+1)
    add_table(g_f, 54.60, 55.80, 15.20, 18.40, zf + 0.018, h=0.88, top_mat="FSTC_Quartz")
    add_ceiling_fixture(g_f, "LT_F1_Laundry", 54.00, 16.80, zc, power=190.0, kind="troffer", size=(0.60, 1.20))

    # Fitness Studio (u=56.20..64.45, v=13.25..19.55): 3 Detailed Treadmills + 2 Stationary Bikes + Padded Weight Bench & Dumbbell Rack!
    g_f.add_box(56.25, 61.60, 13.25, 19.55, zf + 0.008, zf + 0.018, "FSTC_RubberGym")
    g_f.add_box(61.60, 64.40, 13.25, 16.70, zf + 0.008, zf + 0.018, "FSTC_RubberGym")
    g_f.add_box(56.21, 56.24, 14.80, 18.80, zf + 0.30, zf + 2.30, "FSTC_Mirror")
    for tv in (14.60, 16.10, 17.60):
        add_treadmill(g_f, 62.20, tv, zf + 0.018, facing="E")
    for bv in (15.40, 17.40):
        add_exercise_bike(g_f, 59.80, bv, zf + 0.018)
    # Padded Weight Bench + 2-Tier Steel Dumbbell Rack w/ Hex Dumbbells!
    g_f.add_box(57.40, 58.65, 15.90, 16.26, zf + 0.42, zf + 0.50, "FSTC_SofaCharcoal")
    g_f.add_box(57.50, 58.55, 16.02, 16.14, zf + 0.36, zf + 0.418, "FSTC_SteelDark")
    for lu in (57.55, 58.45):
        g_f.add_box(lu - 0.03, lu + 0.03, 15.90, 16.26, zf + 0.02, zf + 0.358, "FSTC_SteelDark")
    g_f.add_box(56.45, 56.85, 16.80, 18.60, zf + 0.02, zf + 0.76, "FSTC_SteelDark")
    for dv in (17.05, 17.45, 17.85, 18.25):
        g_f.add_cyl_axis((56.55, dv, zf + 0.80), (56.78, dv, zf + 0.80), 0.048, "FSTC_Chrome", 10)
    add_ceiling_fixture(g_f, "LT_F1_Fit_1", 59.00, 16.80, zc, power=200.0, kind="troffer", size=(0.60, 1.20))
    add_ceiling_fixture(g_f, "LT_F1_Fit_2", 62.80, 14.80, zc, power=160.0, kind="pendant", size=(0.70, 0.70))

    # ------------------------------------------------------------------
    # 8. WEST & EAST WINGS (F1): Computer Lab, Game Lounge (Billiards + Ping-Pong!) & ENCLOSED F1 ADA Suites!
    # ------------------------------------------------------------------
    # West Wing Computer & Print Lab (u=0.40..13.00, v=16.90..26.55)
    g_f.add_box(0.80, 12.60, 17.30, 26.10, zf + 0.008, zf + 0.018, "FSTC_CarpetSuite")
    for tv in (19.60, 23.60):
        add_table(g_f, 3.20, 9.80, tv - 0.65, tv + 0.65, zf + 0.018, h=0.75, top_mat="FSTC_Oak")
        for cu in (4.20, 6.50, 8.80):
            g_f.add_box(cu - 0.25, cu + 0.25, tv - 0.04, tv + 0.04, zf + 0.88, zf + 1.22, "FSTC_ScreenDark")
            add_caster_chair(g_f, cu, tv - 0.96, zf + 0.018, "N")
            add_caster_chair(g_f, cu, tv + 0.96, zf + 0.018, "S")
    add_ceiling_fixture(g_f, "LT_F1_Lab_1", 4.50, 21.70, zc, power=220.0, kind="troffer", size=(0.60, 1.20))
    add_ceiling_fixture(g_f, "LT_F1_Lab_2", 9.50, 21.70, zc, power=220.0, kind="troffer", size=(0.60, 1.20))

    # East Wing Student Recreation / Game Lounge (u=61.80..73.85, v=16.90..26.55): Billiards Table + Ping-Pong Table + Lounge!
    g_f.add_box(61.80, 73.40, 17.30, 26.10, zf + 0.008, zf + 0.018, "FSTC_CarpetLounge")
    add_billiard_table(g_f, 66.20, 21.70, zf + 0.018)
    add_pingpong_table(g_f, 70.60, 21.70, zf + 0.018)
    add_sofa(g_f, 66.20, 18.20, zf + 0.018, 2.20, 0.86, facing="N", fabric="FSTC_SofaCharcoal", pillow="FSTC_SofaGold")
    add_ceiling_fixture(g_f, "LT_F1_Rec_1", 66.20, 21.70, zc, power=220.0, kind="pendant", size=(0.85, 0.85))
    add_ceiling_fixture(g_f, "LT_F1_Rec_2", 70.60, 21.70, zc, power=220.0, kind="pendant", size=(0.85, 0.85))

    # NW & NE North Wings (F1): 100% ENCLOSED Ground-Floor ADA Single Suites separated cleanly by full South walls & framed corridor doors!
    for wing_u0, wing_u1, tag in ((7.46, 17.22, "NW"), (57.06, 66.82, "NE")):
        cm = 0.5 * (wing_u0 + wing_u1)
        # Full-height South enclosure wall along v=26.95 separating F1 Game Room / Computer Lab from ADA suite wing (w/ framed corridor entry door!)
        g_s.add_wall_openings("U", 26.95, INT_T, wing_u0, wing_u1, zf + 0.002, zc - 0.002,
                              [(cm - 0.50, cm + 0.50, zf + 0.002, zf + 2.16)], "FSTC_Drywall")
        add_framed_door(g_s, g_glass, "U", 26.95, cm, zf, w=1.00, h=2.16, fire_vision=True, room_plate=False)
        # Corridor N-S walls with FRAMED LEVER-HANDLED SUITE DOORS + ENGRAVED ROOM PLATES!
        g_s.add_wall_openings("V", cm - 0.90, INT_T, 27.09, 36.85, zf + 0.002, zc - 0.002,
                              [(29.00, 29.92, zf + 0.002, zf + 2.14), (33.80, 34.72, zf + 0.002, zf + 2.14)], "FSTC_Drywall")
        g_s.add_wall_openings("V", cm + 0.76, INT_T, 27.09, 36.85, zf + 0.002, zc - 0.002,
                              [(29.00, 29.92, zf + 0.002, zf + 2.14), (33.80, 34.72, zf + 0.002, zf + 2.14)], "FSTC_Drywall")
        for dv_d in (29.46, 34.26):
            add_framed_door(g_s, g_glass, "V", cm - 0.90, dv_d, zf, w=0.92, h=2.14, room_plate=True, plate_dir=+1)
            add_framed_door(g_s, g_glass, "V", cm + 0.76, dv_d, zf, w=0.92, h=2.14, room_plate=True, plate_dir=-1)
        g_s.add_box(wing_u0, cm - 0.90, 31.80, 31.94, zf + 0.002, zc - 0.002, "FSTC_Drywall")
        g_s.add_box(cm + 0.90, wing_u1, 31.80, 31.94, zf + 0.002, zc - 0.002, "FSTC_Drywall")
        add_single_student_suite(g_s, g_f, g_glass, wing_u0, cm - 0.92, 27.11, 31.78, zf, zc, "W", f"F1_{tag}_W1")
        add_single_student_suite(g_s, g_f, g_glass, wing_u0, cm - 0.92, 31.96, 36.80, zf, zc, "W", f"F1_{tag}_W2", "FSTC_BedSlate")
        add_single_student_suite(g_s, g_f, g_glass, cm + 0.92, wing_u1, 27.11, 31.78, zf, zc, "E", f"F1_{tag}_E1", "FSTC_BedSlate")
        add_single_student_suite(g_s, g_f, g_glass, cm + 0.92, wing_u1, 31.96, 36.80, zf, zc, "E", f"F1_{tag}_E2")
        add_ceiling_fixture(g_f, f"LT_F1_{tag}_Corr", cm, 31.90, zc, power=160.0, kind="troffer", size=(0.60, 1.20))

def build_upper_floor(g_s: MeshGroup, g_f: MeshGroup, g_glass: MeshGroup, fl: int):
    """Upper Residential Floor (fl = 1..5 -> Floors 2..6): Double-loaded suites w/ private baths + glazed lounges!"""
    zf, zc = FLOOR_Z[fl], CLG_Z[fl]
    M = EXT_T + 0.008
    # Floor-to-next-floor slab (except roof slab already created on F6!)
    if fl < 5:
        add_floor_slabs(g_s, zc, FLOOR_Z[fl + 1], top_mat="FSTC_CarpetSuite", bot_mat="FSTC_ACT", cut_stairs_elev=True)
    add_vertical_core(g_s, g_glass, fl)

    # Corridor carpeted runner strip along Main E-W Corridor (v=11.45..13.75) + acoustic grid bars
    g_f.add_box(13.50, 60.80, 11.46, 13.74, zf + 0.008, zf + 0.016, "FSTC_CarpetCorr")
    for u_bar in range(15, 60, 3):
        g_s.add_box(u_bar - 0.014, u_bar + 0.014, 11.46, 13.74, zc - 0.022, zc - 0.008, "FSTC_CeilingGrid")

    # ------------------------------------------------------------------
    # 1. CENTRAL GLAZED FLOOR STUDY LOUNGE (u=31.40..42.85, v=0.85..11.25)
    #    - Open unobstructed transition from elevator lobby/corridor (NO spurious flat-floor guardrails!)
    #    - Architectural oak-trimmed portal piers + dropped ceiling header beam + full floor kitchenette!
    # ------------------------------------------------------------------
    g_f.add_box(32.20, 42.05, 1.60, 10.60, zf + 0.008, zf + 0.018, "FSTC_CarpetLounge")
    # Architectural portal piers & header beam framing open lounge entry cleanly (unobstructed floor!)
    g_s.add_box(31.20, 31.56, 11.12, 11.42, zf + 0.008, zc - 0.008, "FSTC_Oak")
    g_s.add_box(42.72, 43.08, 11.12, 11.42, zf + 0.008, zc - 0.008, "FSTC_Oak")
    g_s.add_box(31.565, 42.715, 11.14, 11.40, zc - 0.24, zc - 0.008, "FSTC_Drywall")
    # Dividing walls flanking Central Lounge + crisp white baseboards
    g_s.add_box(31.06, 31.20, 4.20, 11.25, zf + 0.002, zc - 0.002, "FSTC_Drywall")
    g_s.add_box(43.08, 43.22, 4.20, 11.25, zf + 0.002, zc - 0.002, "FSTC_Drywall")
    add_baseboard(g_f, "V", 31.20, +1, 4.22, 11.10, zf)
    add_baseboard(g_f, "V", 43.08, -1, 4.22, 5.90, zf)
    add_baseboard(g_f, "V", 43.08, -1, 9.00, 11.10, zf)
    # Lounge Sofas, Study Tables, Full Floor Kitchenette (base cabinets w/ pulls, sink, backsplash, microwave & upper cabinets!) & Wall TV
    add_sofa(g_f, 34.40, 4.80, zf + 0.018, 2.20, 0.86, facing="E", fabric="FSTC_SofaNavy", pillow="FSTC_SofaGold")
    add_sofa(g_f, 39.90, 4.80, zf + 0.018, 2.20, 0.86, facing="W", fabric="FSTC_SofaCream", pillow="FSTC_SofaGold")
    add_table(g_f, 36.40, 37.90, 4.10, 5.50, zf + 0.018, h=0.45, top_mat="FSTC_Walnut")
    add_table(g_f, 34.80, 39.40, 8.20, 9.40, zf + 0.018, h=0.75, top_mat="FSTC_Oak")
    for cu in (35.60, 37.10, 38.60):
        add_chair(g_f, cu, 7.85, zf + 0.018, "N")
        add_chair(g_f, cu, 9.75, zf + 0.018, "S")
    # Detailed shared floor kitchenette on East lounge wall (v=6.00..8.90): recessed sink + paneled doors/pulls + backsplash + microwave + upper cabinets!
    add_vanity_sink(g_f, "V", 43.06, 6.00, 8.90, zf + 0.002, out_dir=-1, n_sinks=1, h=0.88, mirror=False)
    g_f.add_box(43.035, 43.065, 6.00, 8.90, zf + 0.89, zf + 1.48, "FSTC_SubwayTile")
    for kv in (6.36, 7.08, 7.80, 8.52):
        g_f.add_box(42.47, 42.495, kv - 0.30, kv + 0.30, zf + 0.14, zf + 0.80, "FSTC_Oak")
        g_f.add_box(42.445, 42.465, kv - 0.01, kv + 0.01, zf + 0.62, zf + 0.76, "FSTC_Chrome")
    g_f.add_box(42.64, 43.05, 6.00, 8.90, zf + 1.50, zf + 2.28, "FSTC_Oak")
    for kv in (6.36, 7.08, 7.80, 8.52):
        g_f.add_box(42.61, 42.635, kv - 0.30, kv + 0.30, zf + 1.54, zf + 2.24, "FSTC_Oak")
        g_f.add_box(42.585, 42.605, kv - 0.01, kv + 0.01, zf + 1.60, zf + 1.76, "FSTC_Chrome")
    g_f.add_box(42.56, 43.00, 8.20, 8.76, zf + 0.89, zf + 1.22, "FSTC_Stainless")  # countertop microwave
    g_f.add_box(42.535, 42.555, 8.26, 8.64, zf + 0.94, zf + 1.17, "FSTC_ScreenDark")
    # Framed TV & Art on West lounge wall
    g_f.add_box(31.22, 31.28, 6.60, 8.20, zf + 1.25, zf + 2.15, "FSTC_ScreenDark")
    add_planter(g_f, 32.40, 1.80, zf + 0.018, 1.0)
    add_planter(g_f, 41.80, 1.80, zf + 0.018, 1.0)
    add_ceiling_fixture(g_f, f"LT_F{fl+1}_Lng_1", 34.80, 4.40, zc, power=200.0, kind="pendant", size=(0.80, 0.80))
    add_ceiling_fixture(g_f, f"LT_F{fl+1}_Lng_2", 39.50, 4.40, zc, power=200.0, kind="pendant", size=(0.80, 0.80))
    add_ceiling_fixture(g_f, f"LT_F{fl+1}_Lng_3", 37.14, 8.80, zc, power=200.0, kind="pendant", size=(0.85, 0.85))

    # ------------------------------------------------------------------
    # 2. MAIN CORRIDOR WALLS, FRAMED SUITE DOORS (DUAL LEVERS + BRASS PLATES) & SINGLE SUITES
    # ------------------------------------------------------------------
    # South Suites West of Lounge (u=13.42..31.05, v=0.36..11.26) -> 4 single suites strictly clear of ALL windows!
    sw_bounds = [(13.45, 18.23, 0.36, 11.24, "S"), (18.37, 23.15, 0.36, 11.24, "S"),
                 (23.29, 27.15, 4.22, 11.24, "S"), (27.29, 31.04, 4.22, 11.24, "S")]
    # South Suites East of Lounge (u=43.24..60.84, v=0.36..11.26) -> 4 single suites strictly clear of ALL windows!
    se_bounds = [(43.24, 47.00, 4.22, 11.24, "S"), (47.14, 51.00, 4.22, 11.24, "S"),
                 (51.14, 55.91, 0.36, 11.24, "S"), (56.05, 60.84, 0.36, 11.24, "S")]

    s_ops_w = [(0.5*(a+b) - 0.46, 0.5*(a+b) + 0.46, zf + 0.002, zf + 2.14) for (a, b, _, _, _) in sw_bounds]
    g_s.add_wall_openings("U", 11.26, INT_T, 13.42, 31.06, zf + 0.002, zc - 0.002, s_ops_w, "FSTC_Drywall")
    for idx, (a, b, va, vb, ws) in enumerate(sw_bounds):
        if idx > 0:
            div_v0 = max(va, sw_bounds[idx - 1][2])
            g_s.add_box(a - INT_T, a, div_v0, vb, zf + 0.002, zc - 0.002, "FSTC_Drywall")
        add_framed_door(g_s, g_glass, "U", 11.26, 0.5*(a+b), zf, w=0.92, h=2.14, room_plate=True, plate_dir=+1)
        add_single_student_suite(g_s, g_f, g_glass, a + 0.02, b - 0.02, va + 0.02, vb - 0.02, zf, zc, ws,
                                 f"F{fl+1}_SW{idx}", "FSTC_BedGold" if idx%2==0 else "FSTC_BedSlate")

    s_ops_e = [(0.5*(a+b) - 0.46, 0.5*(a+b) + 0.46, zf + 0.002, zf + 2.14) for (a, b, _, _, _) in se_bounds]
    g_s.add_wall_openings("U", 11.26, INT_T, 43.22, 60.86, zf + 0.002, zc - 0.002, s_ops_e, "FSTC_Drywall")
    for idx, (a, b, va, vb, ws) in enumerate(se_bounds):
        if idx > 0:
            div_v0 = max(va, se_bounds[idx - 1][2])
            g_s.add_box(a - INT_T, a, div_v0, vb, zf + 0.002, zc - 0.002, "FSTC_Drywall")
        add_framed_door(g_s, g_glass, "U", 11.26, 0.5*(a+b), zf, w=0.92, h=2.14, room_plate=True, plate_dir=+1)
        add_single_student_suite(g_s, g_f, g_glass, a + 0.02, b - 0.02, va + 0.02, vb - 0.02, zf, zc, ws,
                                 f"F{fl+1}_SE{idx}", "FSTC_BedSlate" if idx%2==0 else "FSTC_BedGold")

    # North Core Suites + Floor Laundry (u=17.56..30.78 & u=43.62..56.70, v=13.94..19.63) — 100% enclosed!
    nw_core = [(17.58, 21.80), (21.94, 26.00)]
    ne_core = [(43.64, 48.20), (48.34, 52.50), (52.64, 56.68)]
    g_s.add_box(17.44, 17.58, 13.94, 19.990 - M, zf + 0.002, zc - 0.002, "FSTC_Drywall")  # West closing wall of NW core suites!
    g_s.add_box(56.68, 56.82, 13.94, 19.990 - M, zf + 0.002, zc - 0.002, "FSTC_Drywall")  # East closing wall of NE core suites!
    n_ops_w = [(0.5*(a+b) - 0.46, 0.5*(a+b) + 0.46, zf + 0.002, zf + 2.14) for (a, b) in nw_core] + [(28.00, 28.92, zf + 0.002, zf + 2.14)]
    g_s.add_wall_openings("U", 13.80, INT_T, 17.44, 30.80, zf + 0.002, zc - 0.002, n_ops_w, "FSTC_Drywall")
    for idx, (a, b) in enumerate(nw_core):
        g_s.add_box(b, b + INT_T, 13.94, 19.990 - M, zf + 0.002, zc - 0.002, "FSTC_Drywall")
        add_framed_door(g_s, g_glass, "U", 13.80, 0.5*(a+b), zf, w=0.92, h=2.14, room_plate=True, plate_dir=-1)
        add_single_student_suite(g_s, g_f, g_glass, a + 0.02, b - 0.02, 13.96, 19.60, zf, zc, "N", f"F{fl+1}_NCW{idx}")
    # Floor Laundry Room (u=26.14..30.78) with Detailed Front-Load Commercial Washers/Dryers!
    add_framed_door(g_s, g_glass, "U", 13.80, 28.46, zf, w=0.92, h=2.14, fire_vision=True, room_plate=True, plate_dir=-1)
    g_f.add_box(26.18, 30.76, 13.96, 19.60, zf + 0.008, zf + 0.016, "FSTC_KitchenTile")
    for wv in (15.40, 16.50, 17.60):
        add_washer_dryer(g_f, 26.22, wv, zf + 0.016, out_dir=+1)
    add_table(g_f, 29.20, 30.40, 15.20, 18.20, zf + 0.016, h=0.88, top_mat="FSTC_Quartz")
    add_ceiling_fixture(g_f, f"LT_F{fl+1}_Laun", 28.45, 16.80, zc, power=160.0, kind="troffer", size=(0.60, 1.20))

    n_ops_e = [(0.5*(a+b) - 0.46, 0.5*(a+b) + 0.46, zf + 0.002, zf + 2.14) for (a, b) in ne_core]
    g_s.add_wall_openings("U", 13.80, INT_T, 43.48, 56.82, zf + 0.002, zc - 0.002, n_ops_e, "FSTC_Drywall")
    for idx, (a, b) in enumerate(ne_core):
        if idx > 0:
            g_s.add_box(a - INT_T, a, 13.94, 19.990 - M, zf + 0.002, zc - 0.002, "FSTC_Drywall")
        add_framed_door(g_s, g_glass, "U", 13.80, 0.5*(a+b), zf, w=0.92, h=2.14, room_plate=True, plate_dir=-1)
        add_single_student_suite(g_s, g_f, g_glass, a + 0.02, b - 0.02, 13.96, 19.60, zf, zc, "N", f"F{fl+1}_NCE{idx}", "FSTC_BedSlate")

    # Crisp Main Corridor White Baseboards along South & North corridor walls (clear of doors!)
    for (ba, bb) in ((13.45, 15.20), (16.30, 20.15), (21.25, 24.60), (25.70, 28.50), (29.60, 31.02),
                     (43.26, 44.50), (45.60, 48.45), (49.55, 52.90), (54.00, 57.80), (58.90, 60.82)):
        add_baseboard(g_f, "U", 11.40, +1, ba, bb, zf)

    # ------------------------------------------------------------------
    # 3. WEST & EAST CORNER GLAZED STUDY LOUNGES + 100% ENCLOSED WING SUITES (F2–F6)
    # ------------------------------------------------------------------
    for cu, tag in ((11.30, "CW"), (63.00, "CE")):
        add_table(g_f, cu - 0.75, cu + 0.75, 14.00, 15.20, zf + 0.002, h=0.75, top_mat="FSTC_Oak")
        add_chair(g_f, cu, 13.65, zf + 0.002, "N")
        add_chair(g_f, cu, 15.55, zf + 0.002, "S")
        add_ceiling_fixture(g_f, f"LT_F{fl+1}_{tag}", cu, 14.60, zc, power=140.0, kind="pendant", size=(0.65, 0.65))

    # West Wing & East Wing Residential Suites — LASER-ALIGNED flush with NW/NE corridor walls (wu1=11.30, wu0=62.98)!
    for w_idx, (wu0, wu1, tag, close_side) in enumerate(((0.38, 11.30, "WW", "E"), (62.98, 73.90, "EW", "W"))):
        um = 0.5 * (wu0 + wu1)
        d1_u, d2_u = wu0 + 2.40, um + 2.20
        g_s.add_wall_openings("U", 20.60, INT_T, wu0, wu1, zf + 0.002, zc - 0.002,
                              [(d1_u - 0.46, d1_u + 0.46, zf + 0.002, zf + 2.14), (d2_u - 0.46, d2_u + 0.46, zf + 0.002, zf + 2.14)], "FSTC_Drywall")
        g_s.add_wall_openings("U", 22.60, INT_T, wu0, wu1, zf + 0.002, zc - 0.002,
                              [(d1_u - 0.46, d1_u + 0.46, zf + 0.002, zf + 2.14), (d2_u - 0.46, d2_u + 0.46, zf + 0.002, zf + 2.14)], "FSTC_Drywall")
        for du_d in (d1_u, d2_u):
            add_framed_door(g_s, g_glass, "U", 20.60, du_d, zf, w=0.92, h=2.14, room_plate=True, plate_dir=+1)
            add_framed_door(g_s, g_glass, "U", 22.60, du_d, zf, w=0.92, h=2.14, room_plate=True, plate_dir=-1)
        g_s.add_box(um - 0.07, um + 0.07, 16.86, 20.60, zf + 0.002, zc - 0.002, "FSTC_Drywall")
        g_s.add_box(um - 0.07, um + 0.07, 22.74, 26.55, zf + 0.002, zc - 0.002, "FSTC_Drywall")
        # Full-height end-closing walls aligned FLUSH with NW/NE corridor walls (0 jog, 100% sealed!)
        cu_a, cu_b = (wu1, wu1 + INT_T) if close_side == "E" else (wu0 - INT_T, wu0)
        g_s.add_box(cu_a, cu_b, 16.86, 20.74, zf + 0.002, zc - 0.002, "FSTC_Drywall")
        g_s.add_box(cu_a, cu_b, 22.60, 26.94, zf + 0.002, zc - 0.002, "FSTC_Drywall")
        add_single_student_suite(g_s, g_f, g_glass, wu0 + 0.02, um - 0.09, 16.88, 20.58, zf, zc, "S", f"F{fl+1}_{tag}_S1")
        add_single_student_suite(g_s, g_f, g_glass, um + 0.09, wu1 - 0.02, 16.88, 20.58, zf, zc, "S", f"F{fl+1}_{tag}_S2", "FSTC_BedSlate")
        add_single_student_suite(g_s, g_f, g_glass, wu0 + 0.02, um - 0.09, 22.76, 26.55, zf, zc, "N", f"F{fl+1}_{tag}_N1", "FSTC_BedSlate")
        add_single_student_suite(g_s, g_f, g_glass, um + 0.09, wu1 - 0.02, 22.76, 26.55, zf, zc, "N", f"F{fl+1}_{tag}_N2")
        add_ceiling_fixture(g_f, f"LT_F{fl+1}_{tag}_C", um, 21.65, zc, power=160.0, kind="troffer", size=(0.60, 1.20))

    # NW & NE North Wings (v=26.95..36.85) — 100% ENCLOSED with South closing walls & FRAMED LEVER-HANDLED SUITE DOORS!
    for wing_u0, wing_u1, tag in ((7.46, 17.22, "NW"), (57.06, 66.82, "NE")):
        cm = 0.5 * (wing_u0 + wing_u1)
        # Full-height South closing walls along v=26.95..27.09 flanking the central N-S corridor!
        g_s.add_box(wing_u0, cm - 0.90, 26.95, 27.09, zf + 0.002, zc - 0.002, "FSTC_Drywall")
        g_s.add_box(cm + 0.76, wing_u1, 26.95, 27.09, zf + 0.002, zc - 0.002, "FSTC_Drywall")
        g_s.add_wall_openings("V", cm - 0.90, INT_T, 27.09, 36.85, zf + 0.002, zc - 0.002,
                              [(29.00, 29.92, zf + 0.002, zf + 2.14), (33.80, 34.72, zf + 0.002, zf + 2.14)], "FSTC_Drywall")
        g_s.add_wall_openings("V", cm + 0.76, INT_T, 27.09, 36.85, zf + 0.002, zc - 0.002,
                              [(29.00, 29.92, zf + 0.002, zf + 2.14), (33.80, 34.72, zf + 0.002, zf + 2.14)], "FSTC_Drywall")
        for dv_d in (29.46, 34.26):
            add_framed_door(g_s, g_glass, "V", cm - 0.90, dv_d, zf, w=0.92, h=2.14, room_plate=True, plate_dir=+1)
            add_framed_door(g_s, g_glass, "V", cm + 0.76, dv_d, zf, w=0.92, h=2.14, room_plate=True, plate_dir=-1)
        g_s.add_box(wing_u0, cm - 0.90, 31.80, 31.94, zf + 0.002, zc - 0.002, "FSTC_Drywall")
        g_s.add_box(cm + 0.90, wing_u1, 31.80, 31.94, zf + 0.002, zc - 0.002, "FSTC_Drywall")
        add_single_student_suite(g_s, g_f, g_glass, wing_u0, cm - 0.92, 27.11, 31.78, zf, zc, "W", f"F{fl+1}_{tag}_W1")
        add_single_student_suite(g_s, g_f, g_glass, wing_u0, cm - 0.92, 31.96, 36.80, zf, zc, "W", f"F{fl+1}_{tag}_W2", "FSTC_BedSlate")
        add_single_student_suite(g_s, g_f, g_glass, cm + 0.92, wing_u1, 27.11, 31.78, zf, zc, "E", f"F{fl+1}_{tag}_E1", "FSTC_BedSlate")
        add_single_student_suite(g_s, g_f, g_glass, cm + 0.92, wing_u1, 31.96, 36.80, zf, zc, "E", f"F{fl+1}_{tag}_E2")
        add_ceiling_fixture(g_f, f"LT_F{fl+1}_{tag}_C", cm, 31.90, zc, power=160.0, kind="troffer", size=(0.60, 1.20))
        add_ceiling_fixture(g_f, f"LT_F{fl+1}_{tag}_J", 14.80 if tag == "NW" else 59.40, 22.80, zc, power=160.0, kind="troffer", size=(0.60, 1.20))

    # Main Corridor & Elevator Lobby Luminaires
    add_ceiling_fixture(g_f, f"LT_F{fl+1}_Elev", 37.14, 15.20, zc, power=160.0, kind="troffer", size=(0.60, 1.20))
    for ci, cu in enumerate((16.8, 23.5, 29.5, 44.8, 50.8, 57.5)):
        add_ceiling_fixture(g_f, f"LT_F{fl+1}_C{ci}", cu, 12.60, zc, power=150.0, kind="troffer", size=(0.60, 1.20))

# ==============================================================================
# 8. SCENE ASSEMBLY, 3D SIGNAGE, NATIVE CYCLES LIGHTS & CLEAN EXPORT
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

    coll = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    build_materials()
    LIGHTS_SPEC.clear()

    g_shell  = MeshGroup("FSTC_ExteriorShell")
    g_trim   = MeshGroup("FSTC_ExteriorTrim")
    g_roof   = MeshGroup("FSTC_RoofsAndMech")
    g_glass  = MeshGroup("FSTC_Glazing")
    g_f1_s   = MeshGroup("FSTC_F1_Structure")
    g_f1_f   = MeshGroup("FSTC_F1_Furnishings")
    g_f2_s   = MeshGroup("FSTC_F2_Structure")
    g_f2_f   = MeshGroup("FSTC_F2_Furnishings")
    g_up_s   = MeshGroup("FSTC_F3_F6_Structure")
    g_up_f   = MeshGroup("FSTC_F3_F6_Furnishings")

    build_exterior(g_shell, g_trim, g_roof, g_glass)
    build_ground_floor(g_f1_s, g_f1_f, g_glass)
    build_upper_floor(g_f2_s, g_f2_f, g_glass, fl=1)
    for fl in (2, 3, 4, 5):
        build_upper_floor(g_up_s, g_up_f, g_glass, fl=fl)

    objs = []
    for grp in (g_shell, g_trim, g_roof, g_glass, g_f1_s, g_f1_f, g_f2_s, g_f2_f, g_up_s, g_up_f):
        objs.append(grp.finalize(coll, root))

    # Smooth Beveled 3D Dark-Bronze Architectural Signage mounted cleanly proud (18mm) of South limestone frieze!
    s1 = add_3d_sign_text(coll, root, "FIRST STREET TOWERS", 37.135, 0.080, 4.48, size=0.40, extrude=0.022, bevel=0.005, mat_name="FSTC_DarkBronze_Metal", obj_name="FSTC_Sign_Main")
    s2 = add_3d_sign_text(coll, root, "CENTRAL",             37.135, 0.080, 4.10, size=0.23, extrude=0.018, bevel=0.004, mat_name="FSTC_DarkBronze_Metal", obj_name="FSTC_Sign_Sub")
    objs.extend([s1, s2])

    # Purge any leftover font datablocks (ZERO fonts in saved .blend!)
    for ft in list(bpy.data.fonts):
        if ft.users == 0:
            bpy.data.fonts.remove(ft)

    # Instantiate 100% Native Invisible Cycles AREA Lights paired strictly beneath physical luminaires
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

    # Ensure zero stray cameras or orphan datablocks
    for cam in list(bpy.data.cameras):
        bpy.data.cameras.remove(cam)
    for ft in list(bpy.data.fonts):
        try: bpy.data.fonts.remove(ft)
        except Exception: pass

    os.makedirs(os.path.dirname(os.path.abspath(OUT_BLEND)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_BLEND))

    tot_v = sum(len(o.data.vertices) for o in objs)
    tot_f = sum(len(o.data.polygons) for o in objs)
    print(f"FSTC_SECOND_PASS_SAVED {OUT_BLEND}: {len(coll.objects)} objects ({len(objs)} meshes: {tot_v} verts / {tot_f} faces, {len(LIGHTS_SPEC)} native AREA lights, 1 root empty)")

if __name__ == "__main__":
    build_all()
