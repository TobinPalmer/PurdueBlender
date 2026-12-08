"""
John C. Smalley Center for Housing and Food Services Administration (SMLY)
1225 Third Street, West Lafayette, IN 47907 — Second-Pass Builder (revision_r01)
Asset ID: massing_smalley_center_1902608 (Rank 162)

Contract & Targets:
- Exact campus world coordinates & 16-vertex GIS footprint (1,223.21 m^2, theta = -1.5724 deg)
- Exact Scene: Building_massing_smalley_center_1902608
- Exact Collection: Asset_massing_smalley_center_1902608 (ONLY this collection)
- Exact Root Empty: AssetRoot_massing_smalley_center_1902608
- 100% Portable Procedural PBR Materials (ZERO images, ZERO external fonts, ZERO libraries)
- 100% Native Invisible Cycles AREA Lights (visible_camera=glossy=transmission=False)
- ZERO SAT coplanar overlaps (4mm & 6mm), ZERO blocked exterior glazing, ZERO stray objects/cameras
"""
from __future__ import annotations
import bpy
import bmesh
import math
import os
from mathutils import Vector

# ==============================================================================
# 1. EXACT GEOSPATIAL COORDINATE SYSTEM & ARCHITECTURAL DATUMS
# ==============================================================================
ASSET_ID = "massing_smalley_center_1902608"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")

# Origin at exact baseline SW corner v15 (-830.4545, -51.4028), +U = East, +V = North
OX = -830.4545
OY = -51.4028
THETA = math.radians(-1.572394)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def uv_to_world(u: float, v: float, z: float = 0.0) -> Vector:
    return Vector((
        OX + u * COS_T - v * SIN_T,
        OY + u * SIN_T + v * COS_T,
        z,
    ))


# Exact orthogonalized 16-vertex GIS footprint key coordinates (deviation < 3mm from baseline)
U_W   = 0.000
U_MW  = 24.050   # West Wing E edge / North notch W edge / South notch W edge
U_NN  = 25.915   # North notch E edge
U_SM1 = 29.750   # South notch E edge / Mid-step W edge
U_SM2 = 34.432   # South mid-step E edge / SE wing W edge
U_EN  = 42.735   # East Wing North section E edge
U_ES  = 43.916   # East Wing South section E edge

V_SE  = -3.826   # SE wing S edge
V_SM  = -2.193   # South mid-step S edge
V_S   = 0.000    # West Wing S edge
V_SN  = 1.576    # South recessed entry bay edge
V_EJ  = 14.791   # East facade jog
V_NN  = 23.364   # North notch recessed facade edge
V_NE  = 27.481   # East Wing N edge
V_NW  = 27.539   # West Wing N edge

# Exact 16-vertex CCW outer perimeter
FOOTPRINT_UV = [
    (U_W,   V_S),
    (U_MW,  V_S),
    (U_MW,  V_SN),
    (U_SM1, V_SN),
    (U_SM1, V_SM),
    (U_SM2, V_SM),
    (U_SM2, V_SE),
    (U_ES,  V_SE),
    (U_ES,  V_EJ),
    (U_EN,  V_EJ),
    (U_EN,  V_NE),
    (U_NN,  V_NE),
    (U_NN,  V_NN),
    (U_MW,  V_NN),
    (U_MW,  V_NW),
    (U_W,   V_NW),
]

# Vertical Datums (meters, Z=0.00 grade, Z=7.60 parapet coping matching baseline!)
Z_GRADE     = 0.00
Z_1_SUB     = 0.14   # 1F structural concrete slab top
Z_1_FLR     = 0.16   # 1F finished floor top (20mm finish over subfloor -> 0 SAT!)
Z_PLINTH    = 0.56   # Indiana limestone base plinth top
Z_1_SILL    = 1.00   # 1F window sill top
Z_1_HEAD    = 2.76   # 1F window head bottom
Z_1_CLG     = 3.20   # 1F acoustic ceiling bottom (3.04m clear height)
Z_BELT_B    = 3.52   # 1F/2F limestone belt course bottom (also 2F structural slab bottom)
Z_2_SUB     = 3.82   # 2F structural slab top
Z_2_FLR     = 3.84   # 2F finished floor top (also belt course top)
Z_2_SILL    = 4.68   # 2F window sill top
Z_2_HEAD    = 6.40   # 2F window head bottom
Z_2_CLG     = 6.84   # 2F acoustic ceiling bottom (3.00m clear height)
Z_ROOF_BOT  = 7.06   # Roof structural deck bottom
Z_ROOF_DECK = 7.18   # EPDM flat roof deck top
Z_PARAPET   = 7.52   # Brick parapet top
Z_COPING    = 7.60   # Indiana limestone parapet coping top (matches baseline 7.60m!)

WALL_T = 0.36  # Exterior brick masonry wall thickness
INT_T  = 0.14  # Interior gypsum partition wall thickness

# ==============================================================================
# 2. 100% PORTABLE PROCEDURAL PBR MATERIAL LIBRARY (ZERO IMAGES/FONTS!)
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

    # --- EXTERIOR MASONRY & ARCHITECTURAL METALS ---
    # 1. Purdue Red-Brown Variegated Running-Bond Brick (calibrated for neutral daylight bg=0.16, AgX exp=0.0)
    m, nt, bsdf = _new_mat("SM_Brick", (0.088, 0.024, 0.015), rough=0.86, spec=0.25)
    _, mp = _uv_map(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.offset_frequency = 2
    br.inputs["Scale"].default_value = 3.1
    br.inputs["Mortar Size"].default_value = 0.017
    br.inputs["Mortar Smooth"].default_value = 0.14
    br.inputs["Bias"].default_value = -0.08
    br.inputs["Brick Width"].default_value = 0.68
    br.inputs["Row Height"].default_value = 0.21
    br.inputs["Color1"].default_value = (0.050, 0.014, 0.009, 1.0)
    br.inputs["Color2"].default_value = (0.116, 0.032, 0.017, 1.0)
    br.inputs["Mortar"].default_value = (0.185, 0.170, 0.148, 1.0)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 1.6
    ns.inputs["Detail"].default_value = 5.0
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs["Factor"].default_value = 0.22
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(br.outputs["Color"], mx.inputs[6])
    nt.links.new(ns.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.14
    bp.inputs["Distance"].default_value = 0.008
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 2. Warm Buff Indiana Limestone (plinth, belt course, sills, lintels, parapet coping)
    m, nt, bsdf = _new_mat("SM_Limestone", (0.44, 0.39, 0.31), rough=0.78, spec=0.28)
    _, mp = _uv_map(nt)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.2
    ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.37, 0.33, 0.26, 1.0)
    cr.color_ramp.elements[1].color = (0.50, 0.45, 0.37, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.09
    bp.inputs["Distance"].default_value = 0.005
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 3. Architectural Concrete (sidewalk landings, steps, curbs, structural slabs)
    m, nt, bsdf = _new_mat("SM_Concrete", (0.34, 0.33, 0.31), rough=0.86, spec=0.22)
    _, mp = _uv_map(nt)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 6.5
    ns.inputs["Detail"].default_value = 7.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.28, 0.27, 0.26, 1.0)
    cr.color_ramp.elements[1].color = (0.40, 0.39, 0.37, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # 4. Dark Bronze Anodized Aluminum (window frames, mullions, canopies, doors, coping drip)
    _new_mat("SM_BronzeFrame", (0.045, 0.036, 0.030), rough=0.32, metal=0.82, spec=0.55)
    # 5. Brushed Purdue Old Gold Metallic (signage letters, lobby trim accents)
    _new_mat("SM_PurdueGold", (0.66, 0.50, 0.20), rough=0.26, metal=0.92, spec=0.60)
    # 6. Brushed Stainless Steel / Chrome (door pulls, elevator doors, appliances, faucets)
    _new_mat("SM_Stainless", (0.70, 0.72, 0.74), rough=0.24, metal=0.94, spec=0.60)
    _new_mat("SM_Chrome", (0.84, 0.86, 0.88), rough=0.10, metal=0.98, spec=0.70)
    # 7. Galvanized Rooftop HVAC Metal & Louvers
    _new_mat("SM_HVACMetal", (0.42, 0.44, 0.46), rough=0.45, metal=0.72, spec=0.45)
    _new_mat("SM_HVACDark", (0.12, 0.13, 0.14), rough=0.58, metal=0.60, spec=0.35)

    # 8. Dark Charcoal EPDM Flat Roof Membrane
    m, nt, bsdf = _new_mat("SM_EPDM", (0.075, 0.078, 0.082), rough=0.90, spec=0.20)
    _, mp = _uv_map(nt)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.0
    ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.058, 0.060, 0.064, 1.0)
    cr.color_ramp.elements[1].color = (0.095, 0.098, 0.104, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # 9. Architectural Clear Glazing (crisp sky Fresnel + 95% shadow transparency for sunlit interiors!)
    m, nt, bsdf = _new_mat("SM_Glass", (0.88, 0.94, 0.97), rough=0.03, spec=0.65)
    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.93, 0.96, 0.98, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.84, 0.91, 0.97, 1.0)
    gloss.inputs["Roughness"].default_value = 0.025
    fres = nt.nodes.new("ShaderNodeFresnel")
    fres.inputs["IOR"].default_value = 1.48
    mm = nt.nodes.new("ShaderNodeMath")
    mm.operation = "MULTIPLY"
    mm.inputs[1].default_value = 0.42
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

    # Interior Office Glass (lighter reflection, crystal clear for conference rooms & offices)
    m, nt, bsdf = _new_mat("SM_IntGlass", (0.92, 0.96, 0.98), rough=0.02, spec=0.55)
    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.95, 0.98, 0.99, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.90, 0.95, 0.99, 1.0)
    gloss.inputs["Roughness"].default_value = 0.02
    fres = nt.nodes.new("ShaderNodeFresnel")
    fres.inputs["IOR"].default_value = 1.42
    mm = nt.nodes.new("ShaderNodeMath")
    mm.operation = "MULTIPLY"
    mm.inputs[1].default_value = 0.22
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

    # --- WOODS (ANISOTROPIC STRAIGHT GRAIN) ---
    def _wood(name, c1, c2, rough=0.34):
        m, nt, bsdf = _new_mat(name, c1, rough=rough)
        _, mp = _uv_map(nt)
        mp.inputs["Scale"].default_value = (1.5, 16.0, 1.5)
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 2.6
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

    _wood("SM_Walnut",   (0.11, 0.058, 0.028), (0.19, 0.105, 0.052), rough=0.30)
    _wood("SM_Cedar",    (0.26, 0.135, 0.058), (0.38, 0.205, 0.095), rough=0.40)
    _wood("SM_Maple",    (0.46, 0.33, 0.20),   (0.58, 0.43, 0.27),   rough=0.34)

    # --- INTERIOR ARCHITECTURAL FINISHES ---
    _new_mat("SM_Drywall",      (0.80, 0.79, 0.75), rough=0.78)  # Warm institutional alabaster
    _new_mat("SM_AccentWall",   (0.20, 0.22, 0.24), rough=0.72)  # Boiler charcoal feature wall
    _new_mat("SM_GoldAccent",   (0.52, 0.41, 0.19), rough=0.65)  # Muted Purdue gold acoustic panel
    _new_mat("SM_Baseboard",    (0.16, 0.16, 0.17), rough=0.48)  # Commercial charcoal rubber cove base
    _new_mat("SM_DoorWood",     (0.24, 0.13, 0.062), rough=0.34) # Flush solid-core commercial oak door

    # Acoustic Ceiling Tile Grid (2x2 ft commercial ACT grid!)
    m, nt, bsdf = _new_mat("SM_ACTCeiling", (0.85, 0.85, 0.83), rough=0.86, spec=0.18)
    _, mp = _uv_map(nt)
    act = nt.nodes.new("ShaderNodeTexBrick")
    act.offset = 0.0
    act.inputs["Scale"].default_value = 1.64  # ~0.61m (2ft) modules
    act.inputs["Mortar Size"].default_value = 0.022
    act.inputs["Mortar Smooth"].default_value = 0.1
    act.inputs["Brick Width"].default_value = 1.0
    act.inputs["Row Height"].default_value = 1.0
    act.inputs["Color1"].default_value = (0.86, 0.86, 0.84, 1.0)
    act.inputs["Color2"].default_value = (0.83, 0.83, 0.81, 1.0)
    act.inputs["Mortar"].default_value = (0.62, 0.63, 0.64, 1.0)
    nt.links.new(mp.outputs["Vector"], act.inputs["Vector"])
    nt.links.new(act.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.06
    bp.inputs["Distance"].default_value = 0.003
    nt.links.new(act.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # Lobby & Corridor Terrazzo Stone Tile Floor
    m, nt, bsdf = _new_mat("SM_Terrazzo", (0.58, 0.56, 0.52), rough=0.22, spec=0.55)
    _, mp = _uv_map(nt)
    tz = nt.nodes.new("ShaderNodeTexBrick")
    tz.offset = 0.0
    tz.inputs["Scale"].default_value = 1.25
    tz.inputs["Mortar Size"].default_value = 0.008
    tz.inputs["Brick Width"].default_value = 1.0
    tz.inputs["Row Height"].default_value = 1.0
    tz.inputs["Color1"].default_value = (0.56, 0.54, 0.50, 1.0)
    tz.inputs["Color2"].default_value = (0.61, 0.59, 0.55, 1.0)
    tz.inputs["Mortar"].default_value = (0.38, 0.36, 0.33, 1.0)
    sp = nt.nodes.new("ShaderNodeTexVoronoi")
    sp.inputs["Scale"].default_value = 38.0
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MIX"
    mx.inputs["Factor"].default_value = 0.12
    nt.links.new(mp.outputs["Vector"], tz.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], sp.inputs["Vector"])
    nt.links.new(tz.outputs["Color"], mx.inputs[6])
    nt.links.new(sp.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])

    # Commercial Carpet Tile (Offices — charcoal-slate woven modular carpet)
    m, nt, bsdf = _new_mat("SM_CarpetOffice", (0.20, 0.22, 0.25), rough=0.92, spec=0.15)
    _, mp = _uv_map(nt)
    ct = nt.nodes.new("ShaderNodeTexBrick")
    ct.offset = 0.0
    ct.inputs["Scale"].default_value = 1.8
    ct.inputs["Mortar Size"].default_value = 0.008
    ct.inputs["Brick Width"].default_value = 1.0
    ct.inputs["Row Height"].default_value = 1.0
    ct.inputs["Color1"].default_value = (0.18, 0.20, 0.23, 1.0)
    ct.inputs["Color2"].default_value = (0.23, 0.25, 0.28, 1.0)
    ct.inputs["Mortar"].default_value = (0.14, 0.15, 0.17, 1.0)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 45.0
    ns.inputs["Detail"].default_value = 8.0
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs["Factor"].default_value = 0.16
    nt.links.new(mp.outputs["Vector"], ct.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ct.outputs["Color"], mx.inputs[6])
    nt.links.new(ns.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], bsdf.inputs["Base Color"])

    # Conference / Executive Carpet (warm taupe-gold striped modular carpet)
    m, nt, bsdf = _new_mat("SM_CarpetExec", (0.30, 0.27, 0.22), rough=0.92, spec=0.15)
    _, mp = _uv_map(nt)
    ct = nt.nodes.new("ShaderNodeTexBrick")
    ct.offset = 0.5
    ct.inputs["Scale"].default_value = 1.6
    ct.inputs["Mortar Size"].default_value = 0.008
    ct.inputs["Brick Width"].default_value = 1.0
    ct.inputs["Row Height"].default_value = 1.0
    ct.inputs["Color1"].default_value = (0.27, 0.24, 0.19, 1.0)
    ct.inputs["Color2"].default_value = (0.34, 0.30, 0.24, 1.0)
    ct.inputs["Mortar"].default_value = (0.21, 0.19, 0.15, 1.0)
    nt.links.new(mp.outputs["Vector"], ct.inputs["Vector"])
    nt.links.new(ct.outputs["Color"], bsdf.inputs["Base Color"])

    # Breakroom Commercial Speckled Tile Floor
    m, nt, bsdf = _new_mat("SM_BreakTile", (0.42, 0.43, 0.42), rough=0.35, spec=0.45)
    _, mp = _uv_map(nt)
    kt = nt.nodes.new("ShaderNodeTexBrick")
    kt.offset = 0.0
    kt.inputs["Scale"].default_value = 2.6
    kt.inputs["Mortar Size"].default_value = 0.014
    kt.inputs["Brick Width"].default_value = 1.0
    kt.inputs["Row Height"].default_value = 1.0
    kt.inputs["Color1"].default_value = (0.39, 0.40, 0.40, 1.0)
    kt.inputs["Color2"].default_value = (0.46, 0.47, 0.45, 1.0)
    kt.inputs["Mortar"].default_value = (0.25, 0.26, 0.26, 1.0)
    nt.links.new(mp.outputs["Vector"], kt.inputs["Vector"])
    nt.links.new(kt.outputs["Color"], bsdf.inputs["Base Color"])

    # Restroom Ceramic Floor & Subway Wall Tile
    m, nt, bsdf = _new_mat("SM_BathFloor", (0.58, 0.60, 0.62), rough=0.28)
    _, mp = _uv_map(nt)
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 6.0
    chk.inputs["Color1"].default_value = (0.64, 0.66, 0.68, 1.0)
    chk.inputs["Color2"].default_value = (0.48, 0.51, 0.54, 1.0)
    nt.links.new(mp.outputs["Vector"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])

    m, nt, bsdf = _new_mat("SM_SubwayTile", (0.84, 0.84, 0.82), rough=0.18, spec=0.58)
    _, mp = _uv_map(nt)
    st = nt.nodes.new("ShaderNodeTexBrick")
    st.offset = 0.5
    st.inputs["Scale"].default_value = 6.0
    st.inputs["Mortar Size"].default_value = 0.018
    st.inputs["Brick Width"].default_value = 0.50
    st.inputs["Row Height"].default_value = 0.24
    st.inputs["Color1"].default_value = (0.86, 0.86, 0.84, 1.0)
    st.inputs["Color2"].default_value = (0.81, 0.82, 0.80, 1.0)
    st.inputs["Mortar"].default_value = (0.58, 0.58, 0.56, 1.0)
    nt.links.new(mp.outputs["Vector"], st.inputs["Vector"])
    nt.links.new(st.outputs["Color"], bsdf.inputs["Base Color"])

    # --- FURNITURE, FIXTURES & EQUIPMENT ---
    _new_mat("SM_Quartz",       (0.82, 0.81, 0.78), rough=0.16, spec=0.58)
    _new_mat("SM_LaminateWhite",(0.80, 0.80, 0.78), rough=0.32, spec=0.40)
    _new_mat("SM_DeskSteel",    (0.16, 0.17, 0.19), rough=0.40, metal=0.70)
    _new_mat("SM_ChairMesh",    (0.08, 0.085, 0.095), rough=0.82)
    _new_mat("SM_SofaCharcoal", (0.14, 0.15, 0.17), rough=0.86)
    _new_mat("SM_SofaGold",     (0.55, 0.40, 0.14), rough=0.84)
    _new_mat("SM_SofaSlate",    (0.22, 0.30, 0.36), rough=0.84)
    _new_mat("SM_CubicleFelt",  (0.45, 0.47, 0.49), rough=0.92)
    _new_mat("SM_Porcelain",    (0.88, 0.88, 0.87), rough=0.10, spec=0.65)
    _new_mat("SM_Mirror",       (0.92, 0.94, 0.96), rough=0.02, metal=0.98)
    _new_mat("SM_StallPanel",   (0.52, 0.54, 0.56), rough=0.38)
    _new_mat("SM_ScreenDark",   (0.03, 0.035, 0.045), rough=0.12, spec=0.65)
    _new_mat("SM_ScreenUI",     (0.18, 0.28, 0.38), rough=0.18, spec=0.50)
    _new_mat("SM_Whiteboard",   (0.88, 0.89, 0.90), rough=0.14, spec=0.55)
    _new_mat("SM_PlantPot",     (0.24, 0.23, 0.22), rough=0.58)
    _new_mat("SM_Soil",         (0.06, 0.045, 0.032), rough=0.95)
    _new_mat("SM_LeafGreen",    (0.11, 0.26, 0.085), rough=0.52)
    _new_mat("SM_LeafDark",     (0.06, 0.16, 0.050), rough=0.56)
    _new_mat("SM_CeramicPot",   (0.76, 0.74, 0.70), rough=0.28, spec=0.52)
    _new_mat("SM_DrainDark",    (0.04, 0.04, 0.045), rough=0.60)
    _new_mat("SM_RubberWheel",  (0.03, 0.03, 0.035), rough=0.80)
    _new_mat("SM_BookGold",     (0.58, 0.44, 0.16), rough=0.72)
    _new_mat("SM_BookNavy",     (0.08, 0.14, 0.26), rough=0.75)
    _new_mat("SM_BookBurg",     (0.36, 0.08, 0.08), rough=0.75)
    _new_mat("SM_ArtBg",        (0.76, 0.72, 0.64), rough=0.65)

    # Emissive Luminaires (paired with native invisible Cycles AREA lights!)
    m, nt, bsdf = _new_mat("SM_TrofferLens", (0.98, 0.96, 0.92), rough=0.25)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.96, 0.89, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 4.2

    m, nt, bsdf = _new_mat("SM_WarmLamp", (1.0, 0.93, 0.80), rough=0.22)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.90, 0.72, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 5.5


# ==============================================================================
# 3. FAST BMesh ACCUMULATOR WITH TRIPLANAR LOCAL-UV & ZERO-SAT PRIMITIVES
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
        new_f = []
        for tag, idx in spec:
            mname = face_mats.get(tag, mat) if face_mats else mat
            f = self.bm.faces.new([vs[i] for i in idx])
            f.material_index = self._mid(mname)
            new_f.append(f)
        self._box_uv(new_f)

    def add_cyl_z(self, cu, cv, r, z0, z1, mat: str, segs: int = 12):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        vb, vt = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            u = cu + r * math.cos(a)
            v = cv + r * math.sin(a)
            vb.append(self.bm.verts.new(uv_to_world(u, v, z0)))
            vt.append(self.bm.verts.new(uv_to_world(u, v, z1)))
        mid = self._mid(mat)
        new_f = []
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mid; new_f.append(fb)
        ft = self.bm.faces.new(vt); ft.material_index = mid; new_f.append(ft)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = mid
            new_f.append(fs)
        self._box_uv(new_f)

    def add_rotated_box(self, cu, cv, lu, lv, z0, z1, yaw_deg: float, mat: str):
        """Add a box centered at (cu, cv) rotated by yaw_deg in the (u, v) plane."""
        if lu <= 1e-5 or lv <= 1e-5 or z1 <= z0 + 1e-5:
            return
        a = math.radians(yaw_deg)
        ca, sa = math.cos(a), math.sin(a)
        hu, hv = lu * 0.5, lv * 0.5
        corners = [(-hu, -hv), (hu, -hv), (hu, hv), (-hu, hv)]
        pts = []
        for z in (z0, z1):
            for du, dv in corners:
                pts.append(uv_to_world(cu + du * ca - dv * sa, cv + du * sa + dv * ca, z))
        vs = [self.bm.verts.new(p) for p in pts]
        mid = self._mid(mat)
        new_f = []
        for idx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)]:
            f = self.bm.faces.new([vs[i] for i in idx])
            f.material_index = mid
            new_f.append(f)
        self._box_uv(new_f)

    def add_sloped_beam_u(self, u0, u1, v0, v1, z0_bot, z0_top, z1_bot, z1_top, mat: str):
        """Add a continuous sloped prism along U (from u0 to u1) spanning v0..v1 with exact sloped top & bottom."""
        if abs(u1 - u0) <= 1e-5 or v1 <= v0 + 1e-5:
            return
        if u1 < u0:
            u0, u1, z0_bot, z0_top, z1_bot, z1_top = u1, u0, z1_bot, z1_top, z0_bot, z0_top
        pts = [
            uv_to_world(u0, v0, z0_bot), uv_to_world(u1, v0, z1_bot),
            uv_to_world(u1, v1, z1_bot), uv_to_world(u0, v1, z0_bot),
            uv_to_world(u0, v0, z0_top), uv_to_world(u1, v0, z1_top),
            uv_to_world(u1, v1, z1_top), uv_to_world(u0, v1, z0_top),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        mid = self._mid(mat)
        new_f = []
        for idx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)]:
            f = self.bm.faces.new([vs[i] for i in idx])
            f.material_index = mid
            new_f.append(f)
        self._box_uv(new_f)

    def add_tapered_cyl_z(self, cu, cv, r0, r1, z0, z1, mat: str, segs: int = 18):
        """Smooth tapered cylinder / frustum along Z (ideal for sculpted planters, toilet bowls, lamp shades)."""
        if z1 <= z0 + 1e-5:
            return
        vb, vt = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            vb.append(self.bm.verts.new(uv_to_world(cu + r0 * ca, cv + r0 * sa, z0)))
            vt.append(self.bm.verts.new(uv_to_world(cu + r1 * ca, cv + r1 * sa, z1)))
        mid = self._mid(mat)
        new_f = []
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mid; new_f.append(fb)
        ft = self.bm.faces.new(vt); ft.material_index = mid; new_f.append(ft)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = mid
            new_f.append(fs)
        self._box_uv(new_f)

    def add_tilted_rod(self, p0_uvz, p1_uvz, r: float, mat: str, segs: int = 8):
        """Cylindrical rod connecting two local (u, v, z) points (stems, faucets, grab bars, supports)."""
        a = uv_to_world(*p0_uvz)
        b = uv_to_world(*p1_uvz)
        dv = b - a
        if dv.length < 1e-5:
            return
        ax = dv.normalized()
        ref = Vector((0, 0, 1)) if abs(ax.z) < 0.9 else Vector((1, 0, 0))
        t1 = ax.cross(ref).normalized()
        t2 = ax.cross(t1).normalized()
        vb, vt = [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            off = (t1 * math.cos(ang) + t2 * math.sin(ang)) * r
            vb.append(self.bm.verts.new(a + off))
            vt.append(self.bm.verts.new(b + off))
        mid = self._mid(mat)
        new_f = []
        fb = self.bm.faces.new(list(reversed(vb))); fb.material_index = mid; new_f.append(fb)
        ft = self.bm.faces.new(vt); ft.material_index = mid; new_f.append(ft)
        for i in range(segs):
            j = (i + 1) % segs
            fs = self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            fs.material_index = mid
            new_f.append(fs)
        self._box_uv(new_f)

    def add_leaf_blade(self, base_uvz, yaw_deg: float, pitch_deg: float, length: float, width: float, mat: str):
        """Thin tapered botanical leaf blade (6-vertex organic diamond/lanceolate leaf with thickness)."""
        a = math.radians(yaw_deg)
        p = math.radians(pitch_deg)
        du = math.cos(a) * math.cos(p)
        dv = math.sin(a) * math.cos(p)
        dz = math.sin(p)
        su, sv = -math.sin(a), math.cos(a)
        bu, bv, bz = base_uvz
        # 4 diamond points (base, left mid, tip, right mid) + slight arch!
        p0 = uv_to_world(bu, bv, bz)
        p1 = uv_to_world(bu + du * length * 0.42 + su * width * 0.5, bv + dv * length * 0.42 + sv * width * 0.5, bz + dz * length * 0.48)
        p2 = uv_to_world(bu + du * length, bv + dv * length, bz + dz * length * 0.82)
        p3 = uv_to_world(bu + du * length * 0.42 - su * width * 0.5, bv + dv * length * 0.42 - sv * width * 0.5, bz + dz * length * 0.48)
        up = Vector((0, 0, 0.006))
        v_bot = [self.bm.verts.new(pt) for pt in (p0, p1, p2, p3)]
        v_top = [self.bm.verts.new(pt + up) for pt in (p0, p1, p2, p3)]
        mid = self._mid(mat)
        new_f = []
        f1 = self.bm.faces.new(v_top); f1.material_index = mid; new_f.append(f1)
        f2 = self.bm.faces.new(list(reversed(v_bot))); f2.material_index = mid; new_f.append(f2)
        for i in range(4):
            j = (i + 1) % 4
            fs = self.bm.faces.new([v_bot[i], v_bot[j], v_top[j], v_top[i]])
            fs.material_index = mid
            new_f.append(fs)
        self._box_uv(new_f)

    def finalize(self, coll: bpy.types.Collection, root: bpy.types.Object) -> bpy.types.Object:
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for mname in self.mat_list:
            me.materials.append(MATS[mname])
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        obj.parent = root
        return obj


# Native Cycles Light Registry: (name, (u, v, z), (sx, sy), power, (r, g, b))
LIGHTS_SPEC: list[tuple[str, tuple[float, float, float], tuple[float, float], float, tuple[float, float, float]]] = []


def reg_light(name: str, u: float, v: float, z: float, sx: float, sy: float, power: float,
              color=(1.0, 0.96, 0.90)):
    LIGHTS_SPEC.append((name, (u, v, z), (sx, sy), power, color))


# ==============================================================================
# 4. SMOOTH EXTRUDED 3D TYPOGRAPHY GENERATOR (BUILT-IN BFONT -> MESH, 0 FONTS SAVED!)
# ==============================================================================
def add_sign_text(g: MeshGroup, text: str, plane: str, coord: float, center_s: float, z0: float,
                  char_w: float, char_h: float, depth: float, outward: int, mat: str):
    """Generate crisp, smooth beveled sans-serif 3D extruded mesh typography using Blender's
    built-in Bfont converted directly to mesh polygons, then immediately purge the temporary
    font object and datablock so zero FONT objects or external fonts exist in the saved .blend!
    """
    sc = bpy.context.scene
    cd = bpy.data.curves.new("_tmp_sign_font", type="FONT")
    cd.body = text
    # Blender Bfont cap height is ~0.715 * size; calibrate to exact char_h!
    cd.size = char_h / 0.715
    cd.space_character = 1.06
    cd.extrude = depth * 0.5
    cd.bevel_depth = min(0.0018, depth * 0.08)
    cd.bevel_resolution = 1
    cd.resolution_u = 6
    cd.align_x = "CENTER"
    cd.align_y = "BOTTOM"
    ob = bpy.data.objects.new("_tmp_sign_ob", cd)
    sc.collection.objects.link(ob)

    deps = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(deps)
    me = ev.to_mesh()

    # Local text coords: tx = horizontal reading left-to-right, ty = vertical up [0..char_h], tz = extrusion [-d/2..+d/2]
    # Map (tx, ty, tz) cleanly onto target wall/fascia face so letters read left-to-right from outside!
    # Viewing from West (-U, plane='U', outward=-1): right on screen is -V -> s = center_s - tx
    # Viewing from East (+U, plane='U', outward=+1): right on screen is +V -> s = center_s + tx
    # Viewing from North (+V, plane='V', outward=+1): right on screen is -U -> s = center_s - tx
    # Viewing from South (-V, plane='V', outward=-1): right on screen is +U -> s = center_s + tx
    sign_s = -1.0 if ((plane == "U" and outward < 0) or (plane == "V" and outward > 0)) else 1.0
    mid = g._mid(mat)
    # Shift extrusion so back of letters sits 0.002m proud (clear of flush overlap -> 0 SAT!)
    d_mid = coord + outward * (depth * 0.5 + 0.004)
    v_map = []
    for v in me.vertices:
        tx, ty, tz = v.co.x, v.co.y, v.co.z
        s = center_s + sign_s * tx
        z = z0 + ty
        d = d_mid + outward * tz
        wp = uv_to_world(d, s, z) if plane == "U" else uv_to_world(s, d, z)
        v_map.append(g.bm.verts.new(wp))

    new_f = []
    # Check handedness: if mapping flips orientation, reverse polygon winding so normals face outward!
    # Let's check cross product of (d_tx x d_ty) dot d_tz:
    # For plane='U', outward=-1: d_tx=(0,-1,0), d_ty=(0,0,1), d_tx x d_ty = (-1,0,0) == outward*U! Positive!
    # For plane='U', outward=+1: d_tx=(0,+1,0), d_ty=(0,0,1), d_tx x d_ty = (+1,0,0) == outward*U! Positive!
    # For plane='V', outward=+1: d_tx=(-1,0,0), d_ty=(0,0,1), d_tx x d_ty = (0,+1,0) == outward*V! Positive!
    # For plane='V', outward=-1: d_tx=(+1,0,0), d_ty=(0,0,1), d_tx x d_ty = (0,-1,0) == outward*V! Positive!
    # All 4 orientations are strictly right-handed (det = +1)!
    for poly in me.polygons:
        fverts = [v_map[vi] for vi in poly.vertices]
        try:
            f = g.bm.faces.new(fverts)
            f.material_index = mid
            new_f.append(f)
        except ValueError:
            pass
    g._box_uv(new_f)

    ev.to_mesh_clear()
    bpy.data.objects.remove(ob, do_unlink=True)
    bpy.data.curves.remove(cd)
    for fnt in list(bpy.data.fonts):
        if fnt.users == 0:
            bpy.data.fonts.remove(fnt)


# ==============================================================================
# 5. SAT-CLEAN PERFORATED EXTERIOR MASONRY WALL & WINDOW BUILDER
# ==============================================================================
def add_window_unit(g_trim: MeshGroup, g_glass: MeshGroup, axis: str, wall_ext: float, inward_sign: int,
                    s0: float, s1: float, z0: float, z1: float, panels: int = 2, transom: bool = True):
    """Build recessed commercial anodized bronze window unit + limestone sill/lintel + clear glazing.
    Strictly zero SAT overlaps:
    - Frame sits recessed 0.08..0.24m inside wall thickness [0..0.36m].
    - Limestone sill & lintel project proudly outward by 0.055m / 0.035m and occupy dedicated Z bands!
    """
    fw = 0.055  # outer frame width
    mw = 0.042  # interior mullion width
    # Depth coords along wall thickness
    d_fr0 = wall_ext + inward_sign * 0.08
    d_fr1 = wall_ext + inward_sign * 0.24
    f_lo, f_hi = min(d_fr0, d_fr1), max(d_fr0, d_fr1)
    d_gl0 = wall_ext + inward_sign * 0.152
    d_gl1 = wall_ext + inward_sign * 0.168
    g_lo, g_hi = min(d_gl0, d_gl1), max(d_gl0, d_gl1)

    def box_sd(sa, sb, za, zb, da, db, grp, mat):
        if axis == "V":  # wall runs along V, thickness along U
            grp.add_box(da, db, sa, sb, za, zb, mat)
        else:            # wall runs along U, thickness along V
            grp.add_box(sa, sb, da, db, za, zb, mat)

    # Outer bronze frame (4 members, cleanly butt-jointed -> 0 overlap)
    box_sd(s0, s1, z0, z0 + fw, f_lo, f_hi, g_trim, "SM_BronzeFrame")
    box_sd(s0, s1, z1 - fw, z1, f_lo, f_hi, g_trim, "SM_BronzeFrame")
    box_sd(s0, s0 + fw, z0 + fw, z1 - fw, f_lo, f_hi, g_trim, "SM_BronzeFrame")
    box_sd(s1 - fw, s1, z0 + fw, z1 - fw, f_lo, f_hi, g_trim, "SM_BronzeFrame")

    # Vertical mullions dividing into `panels`
    inner_w = (s1 - s0) - 2.0 * fw
    z_tr = z1 - 0.42 if (transom and (z1 - z0) > 1.35) else None
    if z_tr is not None:
        box_sd(s0 + fw, s1 - fw, z_tr - 0.022, z_tr + 0.022, f_lo + 0.015, f_hi - 0.015, g_trim, "SM_BronzeFrame")

    pane_ranges = []
    for p in range(panels):
        pa = s0 + fw + p * (inner_w / panels)
        pb = s0 + fw + (p + 1) * (inner_w / panels)
        if p > 0:
            box_sd(pa - mw * 0.5, pa + mw * 0.5, z0 + fw, z1 - fw, f_lo + 0.015, f_hi - 0.015, g_trim, "SM_BronzeFrame")
        x_a = pa + (mw * 0.5 if p > 0 else 0.0)
        x_b = pb - (mw * 0.5 if p < panels - 1 else 0.0)
        pane_ranges.append((x_a, x_b))

    # Glazing panes (cleanly inside mullions, never overlapping!)
    for x_a, x_b in pane_ranges:
        if z_tr is not None:
            box_sd(x_a, x_b, z0 + fw, z_tr - 0.022, g_lo, g_hi, g_glass, "SM_Glass")
            box_sd(x_a, x_b, z_tr + 0.022, z1 - fw, g_lo, g_hi, g_glass, "SM_Glass")
        else:
            box_sd(x_a, x_b, z0 + fw, z1 - fw, g_lo, g_hi, g_glass, "SM_Glass")

    # Projecting Indiana Limestone Sill (exterior sill stops at +0.16 -> 20mm clear of 0.18m brick wythe back -> 0 SAT!)
    s_ext = wall_ext - inward_sign * 0.055
    s_in  = wall_ext + inward_sign * 0.16
    box_sd(s0 - 0.06, s1 + 0.06, z0 - 0.10, z0, min(s_ext, s_in), max(s_ext, s_in), g_trim, "SM_Limestone")

    # Finished Interior Window Sill Stool (stone interior stool cleanly capping drywall sill: +0.205..+0.395!)
    is_a = wall_ext + inward_sign * 0.205
    is_b = wall_ext + inward_sign * 0.395
    box_sd(s0 - 0.04, s1 + 0.04, z0 - 0.032, z0 + 0.008, min(is_a, is_b), max(is_a, is_b), g_trim, "SM_Limestone")

    # Projecting Indiana Limestone Lintel (stops at +0.16 -> 20mm clear of 0.18m brick wythe back -> 0 SAT!)
    l_ext = wall_ext - inward_sign * 0.035
    l_in  = wall_ext + inward_sign * 0.16
    box_sd(s0 - 0.08, s1 + 0.08, z1, z1 + 0.18, min(l_ext, l_in), max(l_ext, l_in), g_trim, "SM_Limestone")


def add_storefront_door(g_trim: MeshGroup, g_glass: MeshGroup, axis: str, wall_ext: float, inward_sign: int,
                        s0: float, s1: float, z0: float, z1: float, double_door: bool = True, solid: bool = False):
    """Build commercial dark-bronze aluminum storefront entrance (double glass doors + transom + stainless pulls)."""
    fw = 0.065
    d_fr0 = wall_ext + inward_sign * 0.06
    d_fr1 = wall_ext + inward_sign * 0.22
    f_lo, f_hi = min(d_fr0, d_fr1), max(d_fr0, d_fr1)
    d_gl0 = wall_ext + inward_sign * 0.132
    d_gl1 = wall_ext + inward_sign * 0.148
    g_lo, g_hi = min(d_gl0, d_gl1), max(d_gl0, d_gl1)

    def box_sd(sa, sb, za, zb, da, db, grp, mat):
        if axis == "V":
            grp.add_box(da, db, sa, sb, za, zb, mat)
        else:
            grp.add_box(sa, sb, da, db, za, zb, mat)

    # Outer frame jambs & head
    box_sd(s0, s0 + fw, z0, z1, f_lo, f_hi, g_trim, "SM_BronzeFrame")
    box_sd(s1 - fw, s1, z0, z1, f_lo, f_hi, g_trim, "SM_BronzeFrame")
    box_sd(s0 + fw, s1 - fw, z1 - fw, z1, f_lo, f_hi, g_trim, "SM_BronzeFrame")
    # Threshold plate
    box_sd(s0 + fw, s1 - fw, z0, z0 + 0.025, f_lo, f_hi, g_trim, "SM_Stainless")

    z_dr = min(z0 + 2.18, z1 - 0.35)
    # Transom bar + transom infill (solid bronze panel for utility/service doors; clear glass for public entries!)
    box_sd(s0 + fw, s1 - fw, z_dr, z_dr + 0.06, f_lo, f_hi, g_trim, "SM_BronzeFrame")
    if z1 - fw > z_dr + 0.065:
        if solid:
            box_sd(s0 + fw, s1 - fw, z_dr + 0.06, z1 - fw, f_lo + 0.03, f_hi - 0.03, g_trim, "SM_BronzeFrame")
        else:
            box_sd(s0 + fw, s1 - fw, z_dr + 0.06, z1 - fw, g_lo, g_hi, g_glass, "SM_Glass")
    # Crisp Indiana limestone lintel header over solid service doors (stops at +0.16 -> 0 SAT!)
    if solid:
        l_ext = wall_ext - inward_sign * 0.035
        l_in  = wall_ext + inward_sign * 0.16
        box_sd(s0 - 0.08, s1 + 0.08, z1, z1 + 0.18, min(l_ext, l_in), max(l_ext, l_in), g_trim, "SM_Limestone")

    # Door leaves
    sm = 0.5 * (s0 + s1)
    leaves = [(s0 + fw + 0.01, sm - 0.01), (sm + 0.01, s1 - fw - 0.01)] if double_door else [(s0 + fw + 0.01, s1 - fw - 0.01)]
    for la, lb in leaves:
        if solid:
            box_sd(la, lb, z0 + 0.03, z_dr - 0.01, f_lo + 0.03, f_hi - 0.03, g_trim, "SM_BronzeFrame")
        else:
            # Stile & rail commercial glass door
            rail_b = 0.24
            stile = 0.09
            box_sd(la, lb, z0 + 0.03, z0 + 0.03 + rail_b, f_lo + 0.02, f_hi - 0.02, g_trim, "SM_BronzeFrame")
            box_sd(la, lb, z_dr - 0.10, z_dr - 0.01, f_lo + 0.02, f_hi - 0.02, g_trim, "SM_BronzeFrame")
            box_sd(la, la + stile, z0 + 0.03 + rail_b, z_dr - 0.10, f_lo + 0.02, f_hi - 0.02, g_trim, "SM_BronzeFrame")
            box_sd(lb - stile, lb, z0 + 0.03 + rail_b, z_dr - 0.10, f_lo + 0.02, f_hi - 0.02, g_trim, "SM_BronzeFrame")
            # Horizontal mid push bar & glass
            box_sd(la + stile, lb - stile, z0 + 0.96, z0 + 1.02, f_lo + 0.03, f_hi - 0.03, g_trim, "SM_Stainless")
            box_sd(la + stile, lb - stile, z0 + 0.03 + rail_b, z0 + 0.96, g_lo, g_hi, g_glass, "SM_Glass")
            box_sd(la + stile, lb - stile, z0 + 1.02, z_dr - 0.10, g_lo, g_hi, g_glass, "SM_Glass")
        # Vertical exterior stainless pull handle
        p_s = (lb - 0.14) if (la < sm) else (la + 0.14)
        ext_face = f_lo if inward_sign > 0 else f_hi
        h_d0 = ext_face - inward_sign * 0.055
        h_d1 = ext_face - inward_sign * 0.025
        box_sd(p_s - 0.014, p_s + 0.014, z0 + 0.85, z0 + 1.38, min(h_d0, h_d1), max(h_d0, h_d1), g_trim, "SM_Stainless")


def add_masonry_story_wall(g_shell: MeshGroup, g_trim: MeshGroup, g_glass: MeshGroup,
                           axis: str, wall_ext: float, inward_sign: int,
                           s_start: float, s_end: float, z_bot: float, z_top: float,
                           openings: list[tuple[float, float, float, float, str, int]],
                           is_upper_story: bool = False,
                           out_ext0: float = 0.0, out_ext1: float = 0.0,
                           in_trim0: float = 0.0, in_trim1: float = 0.0):
    """Build one story of exterior wall cleanly split into:
      - OUTER Brick Wythe (0.00 .. 0.18m, SM_Brick): spans [s_start - out_ext0, s_end + out_ext1] so ALL convex exterior
        corners miter 100% seamlessly in red brick (ZERO exposed drywall end-caps outdoors!).
      - INNER Finished Drywall Wythe (0.18 .. 0.36m, SM_Drywall): spans [s_start + in_trim0, s_end - in_trim1] so ALL
        interior walls, re-entrant corners, and interior window jambs are 100% finished drywall!
      - Above Z_ROOF_DECK on upper story (7.18 .. 7.52m): inner parapet wythe is clad in dark bronze counter-flashing!
    """
    WYTHE = 0.18
    d_out0, d_out1 = wall_ext, wall_ext + inward_sign * WYTHE
    o_lo, o_hi = min(d_out0, d_out1), max(d_out0, d_out1)
    d_in0, d_in1 = wall_ext + inward_sign * WYTHE, wall_ext + inward_sign * WALL_T
    i_lo, i_hi = min(d_in0, d_in1), max(d_in0, d_in1)

    def out_box(sa, sb, za, zb, mat="SM_Brick"):
        if sb <= sa + 1e-4 or zb <= za + 1e-4:
            return
        if axis == "V":
            g_shell.add_box(o_lo, o_hi, sa, sb, za, zb, mat)
        else:
            g_shell.add_box(sa, sb, o_lo, o_hi, za, zb, mat)

    def in_box(sa, sb, za, zb, mat="SM_Drywall"):
        if sb <= sa + 1e-4 or zb <= za + 1e-4:
            return
        if is_upper_story and zb > Z_ROOF_DECK + 1e-4:
            if za < Z_ROOF_DECK - 1e-4:
                in_box(sa, sb, za, Z_ROOF_DECK, mat)
            za2 = max(za, Z_ROOF_DECK)
            if axis == "V":
                g_trim.add_box(i_lo, i_hi, sa, sb, za2, zb, "SM_BronzeFrame")
            else:
                g_trim.add_box(sa, sb, i_lo, i_hi, za2, zb, "SM_BronzeFrame")
            return
        if axis == "V":
            g_shell.add_box(i_lo, i_hi, sa, sb, za, zb, mat)
        else:
            g_shell.add_box(sa, sb, i_lo, i_hi, za, zb, mat)

    os_start, os_end = s_start - out_ext0, s_end + out_ext1
    is_start, is_end = s_start + in_trim0, s_end - in_trim1

    ops = sorted(openings, key=lambda x: x[0])
    cur_o, cur_i = os_start, is_start
    for oa, ob, oz0, oz1, kind, panels in ops:
        if oa > cur_o + 1e-4:
            out_box(cur_o, oa, z_bot, z_top)
        if oa > cur_i + 1e-4:
            in_box(cur_i, oa, z_bot, z_top)

        if kind == "win":
            out_box(oa, ob, z_bot, oz0 - 0.10)
            out_box(oa, ob, oz1 + 0.18, z_top)
            in_box(oa, ob, z_bot, oz0 - 0.032)
            in_box(oa, ob, oz1, z_top)
            add_window_unit(g_trim, g_glass, axis, wall_ext, inward_sign, oa, ob, oz0, oz1, panels=panels)
        elif kind == "curtain":
            out_box(oa, ob, z_bot, oz0); in_box(oa, ob, z_bot, oz0)
            out_box(oa, ob, oz1, z_top); in_box(oa, ob, oz1, z_top)
            add_window_unit(g_trim, g_glass, axis, wall_ext, inward_sign, oa, ob, oz0, oz1, panels=panels, transom=True)
        else:
            out_z0 = (oz1 + 0.18) if kind == "door_solid" else oz1
            out_box(oa, ob, out_z0, z_top)
            in_box(oa, ob, oz1, z_top)
            add_storefront_door(
                g_trim, g_glass, axis, wall_ext, inward_sign, oa, ob, oz0, oz1,
                double_door=(kind != "door_s"), solid=(kind == "door_solid"),
            )
        cur_o = cur_i = ob

    if os_end > cur_o + 1e-4:
        out_box(cur_o, os_end, z_bot, z_top)
    if is_end > cur_i + 1e-4:
        in_box(cur_i, is_end, z_bot, z_top)


# ==============================================================================
# 6. EXTERIOR SHELL, PLINTH, BELT COURSE, ENTRANCE CANOPIES & ROOFTOP MECHANICAL
# ==============================================================================
def build_exterior(g_shell: MeshGroup, g_roof: MeshGroup, g_trim: MeshGroup, g_glass: MeshGroup):
    # Define all 16 exterior wall segments:
    # (name, axis, wall_ext, inward_sign, s0, s1, trim_s0, trim_s1, ops_1f, ops_2f)
    # Note: corner trim offsets ensure convex corners meet cleanly without same-facing overlap!
    # For N-S walls (axis='V'): s0, s1 run along V.
    # For E-W walls (axis='U'): s0, s1 run along U.
    # Rule for butt-jointed masonry walls at every corner:
    # - ALL E-W walls (axis='U') run FULL width at convex corners, and stop WALL_T short at concave corners.
    # - ALL N-S walls (axis='V') start/stop WALL_T inside E-W walls at convex corners, and run FULL at concave corners.
    # Let's verify every single one of the 16 corners!
    T = WALL_T

    # Window bays carefully aligned with interior room partitions so ZERO partition blocks any window!
    # West Facade (u = U_W = 0.0, v = 0.0 .. 27.539):
    # Interior partitions hitting West wall: v = 8.30 (Conf Room N), v = 19.30 (Suite 160 S)
    # West Main Entrance Vestibule: v = 12.40 .. 15.20 (1F door + sidelights; 2F feature ribbon window!)
    w_ops_1f = [
        (1.40,  4.20,  Z_1_SILL, Z_1_HEAD, "win", 3),   # 1F West Conf Room S
        (4.90,  7.70,  Z_1_SILL, Z_1_HEAD, "win", 3),   # 1F West Conf Room N
        (9.10,  11.60, Z_1_SILL, Z_1_HEAD, "win", 2),   # 1F Main Lobby Waiting Lounge
        (12.40, 15.20, Z_1_FLR,  2.88,     "door", 2),  # 1F West Main Entrance Storefront!
        (16.00, 18.50, Z_1_SILL, Z_1_HEAD, "win", 2),   # 1F Lobby Reception N
        (20.10, 23.00, Z_1_SILL, Z_1_HEAD, "win", 3),   # 1F Suite 160 Marketing S
        (23.80, 26.40, Z_1_SILL, Z_1_HEAD, "win", 3),   # 1F Suite 160 Marketing N
    ]
    w_ops_2f = [
        (1.40,  4.20,  Z_2_SILL, Z_2_HEAD, "win", 3),   # 2F Exec Boardroom S
        (4.90,  7.70,  Z_2_SILL, Z_2_HEAD, "win", 3),   # 2F Exec Boardroom N
        (9.10,  11.60, Z_2_SILL, Z_2_HEAD, "win", 2),   # 2F Exec Reception S
        (12.40, 15.20, Z_2_SILL, Z_2_HEAD, "win", 3),   # 2F Gallery Window over Main Entry
        (16.00, 18.50, Z_2_SILL, Z_2_HEAD, "win", 2),   # 2F VP Office S
        (20.10, 23.00, Z_2_SILL, Z_2_HEAD, "win", 3),   # 2F Exec Office NW-1
        (23.80, 26.40, Z_2_SILL, Z_2_HEAD, "win", 3),   # 2F Exec Office NW-2
    ]

    # North West Wing Facade (v = V_NW = 27.539, u = 0.0 .. 24.050):
    # Interior partitions hitting North West wall: u = 11.40 (Dir Office), u = 14.90 (Main Stairwell W)
    nw_ops_1f = [
        (1.60,  4.60,  Z_1_SILL, Z_1_HEAD, "win", 3),   # Suite 160
        (5.60,  8.60,  Z_1_SILL, Z_1_HEAD, "win", 3),   # Suite 160
        (12.10, 14.30, Z_1_SILL, Z_1_HEAD, "win", 2),   # Marketing Dir Office
        (16.20, 22.00, Z_1_SILL, Z_1_HEAD, "win", 4),   # Monumental Main Stairwell Daylight Window!
    ]
    nw_ops_2f = [
        (1.60,  4.60,  Z_2_SILL, Z_2_HEAD, "win", 3),   # 2F Exec Office
        (5.60,  8.60,  Z_2_SILL, Z_2_HEAD, "win", 3),   # 2F Exec Office
        (12.10, 14.30, Z_2_SILL, Z_2_HEAD, "win", 2),   # 2F Exec Office
        (16.20, 22.00, Z_2_SILL, Z_2_HEAD, "win", 4),   # Main Stairwell Upper Daylight Window!
    ]

    # North Notch Recessed Facade (v = V_NN = 23.364, u = 24.050 .. 25.915 — 1.865m wide Third Street Entry!)
    nn_ops_1f = [
        (24.18, 25.78, Z_1_FLR, 2.86, "door", 2),       # North Third Street Glazed Entry!
    ]
    nn_ops_2f = [
        (24.22, 25.74, Z_2_SILL, Z_2_HEAD, "win", 2),   # 2F Huddle Lounge Window facing Third St
    ]

    # North East Wing Facade (v = V_NE = 27.481, u = 25.915 .. 42.735):
    # Interior partition hitting North East wall at u = 37.40 -> pier between 36.70 and 38.10!
    ne_ops_1f = [
        (27.50, 30.30, Z_1_SILL, Z_1_HEAD, "win", 3),   # 1F Housing Ops Open Office
        (31.10, 33.80, Z_1_SILL, Z_1_HEAD, "win", 3),   # 1F Housing Ops Open Office
        (34.50, 36.70, Z_1_SILL, Z_1_HEAD, "win", 2),   # 1F Housing Ops Open Office E
        (38.10, 41.40, Z_1_SILL, Z_1_HEAD, "win", 3),   # 1F Director Office NE-2
    ]
    ne_ops_2f = [
        (27.50, 30.30, Z_2_SILL, Z_2_HEAD, "win", 3),   # 2F ResLife Open Office
        (31.10, 33.80, Z_2_SILL, Z_2_HEAD, "win", 3),   # 2F ResLife Open Office
        (34.50, 36.70, Z_2_SILL, Z_2_HEAD, "win", 2),   # 2F ResLife Open Office E
        (38.10, 41.40, Z_2_SILL, Z_2_HEAD, "win", 3),   # 2F Manager Office NE-2
    ]

    # East North Facade (u = U_EN = 42.735, v = 14.791 .. 27.481):
    # Partition at v = 21.30 (between two NE private offices)
    en_ops_1f = [
        (16.20, 19.80, Z_1_SILL, Z_1_HEAD, "win", 3),   # 1F Ops Office E-1
        (22.20, 25.80, Z_1_SILL, Z_1_HEAD, "win", 3),   # 1F Ops Office E-2
    ]
    en_ops_2f = [
        (16.20, 19.80, Z_2_SILL, Z_2_HEAD, "win", 3),   # 2F Mgr Office E-1
        (22.20, 25.80, Z_2_SILL, Z_2_HEAD, "win", 3),   # 2F Mgr Office E-2
    ]

    # East South Facade (u = U_ES = 43.916, v = -3.826 .. 14.791):
    # Partitions at v = 3.50 (SE Egress Stairwell N wall), v = 11.90 (Main E-W Corridor S wall)
    es_ops_1f = [
        (-2.20, 1.80,  Z_1_SILL, Z_1_HEAD, "win", 3),   # SE Egress Stairwell Daylight
        (4.60,  7.60,  Z_1_SILL, Z_1_HEAD, "win", 3),   # 1F Dining & Culinary Admin
        (8.40,  11.10, Z_1_SILL, Z_1_HEAD, "win", 3),   # 1F Dining & Culinary Admin
        (12.50, 14.10, Z_1_SILL, Z_1_HEAD, "win", 2),   # East Corridor End Daylight Window!
    ]
    es_ops_2f = [
        (-2.20, 1.80,  Z_2_SILL, Z_2_HEAD, "win", 3),   # SE Egress Stairwell Upper
        (4.60,  7.60,  Z_2_SILL, Z_2_HEAD, "win", 3),   # 2F Training & Seminar Room
        (8.40,  11.10, Z_2_SILL, Z_2_HEAD, "win", 3),   # 2F Training & Seminar Room
        (12.50, 14.10, Z_2_SILL, Z_2_HEAD, "win", 2),   # 2F East Corridor End Daylight!
    ]

    # South West Wing Facade (v = V_S = 0.0, u = 0.0 .. 24.050):
    # Partitions at u = 11.40 (Conf Room E), u = 14.90 (Restroom W), u = 18.80 (Men/Women split)
    sw_ops_1f = [
        (1.80,  5.20,  Z_1_SILL, Z_1_HEAD, "win", 3),   # 1F West Conference Room
        (6.40,  9.80,  Z_1_SILL, Z_1_HEAD, "win", 3),   # 1F West Conference Room
        (12.20, 14.10, Z_1_SILL, Z_1_HEAD, "win", 2),   # 1F Copy / Supply Alcove
        # Restrooms (14.90..22.60) have high privacy clerestory windows!
        (15.90, 17.90, 2.05,     Z_1_HEAD, "win", 2),
        (19.70, 21.70, 2.05,     Z_1_HEAD, "win", 2),
    ]
    sw_ops_2f = [
        (1.80,  5.20,  Z_2_SILL, Z_2_HEAD, "win", 3),   # 2F Executive Boardroom
        (6.40,  9.80,  Z_2_SILL, Z_2_HEAD, "win", 3),   # 2F Executive Boardroom
        (12.20, 14.10, Z_2_SILL, Z_2_HEAD, "win", 2),   # 2F Admin Workroom
        (15.90, 17.90, 5.72,     Z_2_HEAD, "win", 2),   # 2F Restroom Clerestory
        (19.70, 21.70, 5.72,     Z_2_HEAD, "win", 2),   # 2F Restroom Clerestory
    ]

    # South Recessed Staff/Service Bay (v = V_SN = 1.576, u = 24.050 .. 29.750):
    sn_ops_1f = [
        (24.75, 26.55, Z_1_FLR,  2.80,     "door", 2),      # South Staff Entrance!
        (27.30, 28.90, Z_1_FLR,  2.55,     "door_solid", 2),# Service/Utility Double Door
    ]
    sn_ops_2f = [
        (24.55, 26.45, Z_2_SILL, Z_2_HEAD, "win", 2),       # 2F South Corridor Window
        (27.55, 29.25, Z_2_SILL, Z_2_HEAD, "win", 2),       # 2F Training Room SW Window
    ]

    # South Mid-Step (v = V_SM = -2.193, u = 29.750 .. 34.432):
    sm_ops_1f = [(30.70, 33.40, Z_1_SILL, Z_1_HEAD, "win", 3)]  # 1F Staff Breakroom
    sm_ops_2f = [(30.70, 33.40, Z_2_SILL, Z_2_HEAD, "win", 3)]  # 2F Training/Break Nook

    # South SE Wing (v = V_SE = -3.826, u = 34.432 .. 43.916):
    # Partition at u = 39.20 (SE Stairwell W wall)
    se_ops_1f = [
        (35.40, 38.30, Z_1_SILL, Z_1_HEAD, "win", 3),   # 1F Breakroom SE
        (40.30, 42.60, Z_1_SILL, Z_1_HEAD, "win", 2),   # SE Stairwell S
    ]
    se_ops_2f = [
        (35.40, 38.30, Z_2_SILL, Z_2_HEAD, "win", 3),   # 2F Training Room S
        (40.30, 42.60, Z_2_SILL, Z_2_HEAD, "win", 2),   # SE Stairwell S
    ]

    # 16 Perimeter Walls with exact wythe corner mitering (out_ext0, out_ext1, in_trim0, in_trim1):
    # At every convex corner: N-S outer brick extends by +W (0.18m) to meet E-W outer brick seamlessly in SM_Brick,
    # while E-W inner drywall trims inward by W (0.18m) so ZERO drywall ever shows on an exterior corner!
    W = 0.18
    walls = [
        # (axis, w_ext, ins, s0, s1, ops_1f, ops_2f, out_ext0, out_ext1, in_trim0, in_trim1)
        # 1. South West Wing (convex at s0=U_W, convex at s1=U_MW)
        ("U", V_S,  +1, U_W,         U_MW,        sw_ops_1f, sw_ops_2f, 0, 0, W, W),
        # 2. South Notch West Return (convex at s0=V_S+T, concave at s1=V_SN+T)
        ("V", U_MW, -1, V_S + T,     V_SN + T,    [],        [],        W, 0, 0, 0),
        # 3. South Recessed Entry Bay (concave at s0=U_MW, concave at s1=U_SM1)
        ("U", V_SN, +1, U_MW,        U_SM1,       sn_ops_1f, sn_ops_2f, 0, 0, 0, 0),
        # 4. South Notch East Return (convex at s0=V_SM+T, concave at s1=V_SN+T)
        ("V", U_SM1,+1, V_SM + T,    V_SN + T,    [],        [],        W, 0, 0, 0),
        # 5. South Mid-Step (convex at s0=U_SM1, concave at s1=U_SM2)
        ("U", V_SM, +1, U_SM1,       U_SM2,       sm_ops_1f, sm_ops_2f, 0, 0, W, 0),
        # 6. South SE Step Return (convex at s0=V_SE+T, concave at s1=V_SM+T)
        ("V", U_SM2,+1, V_SE + T,    V_SM + T,    [],        [],        W, 0, 0, 0),
        # 7. South SE Wing (convex at s0=U_SM2, convex at s1=U_ES)
        ("U", V_SE, +1, U_SM2,       U_ES,        se_ops_1f, se_ops_2f, 0, 0, W, W),
        # 8. East South Facade (convex at s0=V_SE+T, convex at s1=V_EJ-T)
        ("V", U_ES, -1, V_SE + T,    V_EJ - T,    es_ops_1f, es_ops_2f, W, W, 0, 0),
        # 9. East Jog Step (concave at s0=U_EN-T, convex at s1=U_ES)
        ("U", V_EJ, -1, U_EN - T,    U_ES,        [],        [],        0, 0, 0, W),
        # 10. East North Facade (concave at s0=V_EJ, convex at s1=V_NE-T)
        ("V", U_EN, -1, V_EJ,        V_NE - T,    en_ops_1f, en_ops_2f, 0, W, 0, 0),
        # 11. North East Wing (convex at s0=U_NN, convex at s1=U_EN)
        ("U", V_NE, -1, U_NN,        U_EN,        ne_ops_1f, ne_ops_2f, 0, 0, W, W),
        # 12. North Notch East Return (concave at s0=V_NN-T, convex at s1=V_NE-T)
        ("V", U_NN, +1, V_NN - T,    V_NE - T,    [],        [],        0, W, 0, 0),
        # 13. North Notch Recessed Facade (concave at s0=U_MW, concave at s1=U_NN)
        ("U", V_NN, -1, U_MW,        U_NN,        nn_ops_1f, nn_ops_2f, 0, 0, 0, 0),
        # 14. North Notch West Return (concave at s0=V_NN-T, convex at s1=V_NW-T)
        ("V", U_MW, -1, V_NN - T,    V_NW - T,    [],        [],        0, W, 0, 0),
        # 15. North West Wing (convex at s0=U_W, convex at s1=U_MW)
        ("U", V_NW, -1, U_W,         U_MW,        nw_ops_1f, nw_ops_2f, 0, 0, W, W),
        # 16. West Main Facade (convex at s0=V_S+T, convex at s1=V_NW-T)
        ("V", U_W,  +1, V_S + T,     V_NW - T,    w_ops_1f,  w_ops_2f,  W, W, 0, 0),
    ]

    for axis, w_ext, ins, s0, s1, ops_1f, ops_2f, oe0, oe1, it0, it1 in walls:
        # 1. Limestone Base Plinth (split around 1F doors so doors reach Z_1_FLR cleanly!)
        door_cuts = sorted([(oa, ob) for oa, ob, _, _, kind, _ in ops_1f if kind.startswith("door")])
        p_ext = w_ext - ins * 0.040
        p_in  = w_ext + ins * T
        p_lo, p_hi = min(p_ext, p_in), max(p_ext, p_in)
        # Note: expand plinth ends slightly on E-W walls at convex corners so proud projection miters cleanly!
        # Even cleaner: E-W walls expand by +0.040 at convex ends; N-S walls start at V_corner + T (no overlap!).
        cur = s0
        for da, db in door_cuts:
            if da > cur + 1e-4:
                if axis == "V":
                    g_trim.add_box(p_lo, p_hi, cur, da, Z_GRADE, Z_PLINTH, "SM_Limestone")
                else:
                    g_trim.add_box(cur, da, p_lo, p_hi, Z_GRADE, Z_PLINTH, "SM_Limestone")
            # Concrete threshold apron under door (Z = 0.00 .. Z_1_FLR)
            if axis == "V":
                g_trim.add_box(p_lo, p_hi, da, db, Z_GRADE, Z_1_FLR, "SM_Concrete")
            else:
                g_trim.add_box(da, db, p_lo, p_hi, Z_GRADE, Z_1_FLR, "SM_Concrete")
            cur = db
        if s1 > cur + 1e-4:
            if axis == "V":
                g_trim.add_box(p_lo, p_hi, cur, s1, Z_GRADE, Z_PLINTH, "SM_Limestone")
            else:
                g_trim.add_box(cur, s1, p_lo, p_hi, Z_GRADE, Z_PLINTH, "SM_Limestone")

        # 2. 1F Brick + Interior Drywall Wall (Z_PLINTH .. Z_BELT_B)
        add_masonry_story_wall(g_shell, g_trim, g_glass, axis, w_ext, ins, s0, s1, Z_PLINTH, Z_BELT_B, ops_1f,
                               is_upper_story=False, out_ext0=oe0, out_ext1=oe1, in_trim0=it0, in_trim1=it1)

        # 3. Continuous 1F/2F Indiana Limestone Belt Course (Z_BELT_B .. Z_2_FLR, proud +45mm!)
        b_ext = w_ext - ins * 0.045
        b_in  = w_ext + ins * T
        b_lo, b_hi = min(b_ext, b_in), max(b_ext, b_in)
        if axis == "V":
            g_trim.add_box(b_lo, b_hi, s0, s1, Z_BELT_B, Z_2_FLR, "SM_Limestone")
        else:
            g_trim.add_box(s0, s1, b_lo, b_hi, Z_BELT_B, Z_2_FLR, "SM_Limestone")

        # 4. 2F Brick + Interior Drywall + Roof-Side Bronze Parapet Flashing (Z_2_FLR .. Z_PARAPET)
        add_masonry_story_wall(g_shell, g_trim, g_glass, axis, w_ext, ins, s0, s1, Z_2_FLR, Z_PARAPET, ops_2f,
                               is_upper_story=True, out_ext0=oe0, out_ext1=oe1, in_trim0=it0, in_trim1=it1)

        # 5. Indiana Limestone Parapet Coping Cap (Z_PARAPET .. Z_COPING, proud +50mm out, +40mm in!)
        c_ext = w_ext - ins * 0.050
        c_in  = w_ext + ins * (T + 0.040)
        c_lo, c_hi = min(c_ext, c_in), max(c_ext, c_in)
        if axis == "V":
            g_trim.add_box(c_lo, c_hi, s0, s1, Z_PARAPET, Z_COPING, "SM_Limestone")
            # Dark bronze drip flashing cleanly tucked under coping outer lip (8mm below brick top -> 0 SAT!)
            fl_a = w_ext - ins * 0.052
            fl_b = w_ext - ins * 0.015
            g_trim.add_box(min(fl_a, fl_b), max(fl_a, fl_b), s0, s1, Z_PARAPET - 0.055, Z_PARAPET - 0.008, "SM_BronzeFrame")
        else:
            g_trim.add_box(s0, s1, c_lo, c_hi, Z_PARAPET, Z_COPING, "SM_Limestone")
            fl_a = w_ext - ins * 0.052
            fl_b = w_ext - ins * 0.015
            g_trim.add_box(s0, s1, min(fl_a, fl_b), max(fl_a, fl_b), Z_PARAPET - 0.055, Z_PARAPET - 0.008, "SM_BronzeFrame")

    # Fill exterior proud corner cubes for Plinth, Belt Course, and Coping at convex corners so bands wrap seamlessly!
    convex_corners = [
        (U_W,   V_S,  -1, -1),
        (U_MW,  V_S,  +1, -1),
        (U_SM1, V_SM, -1, -1),
        (U_SM2, V_SE, -1, -1),
        (U_ES,  V_SE, +1, -1),
        (U_ES,  V_EJ, +1, +1),
        (U_EN,  V_NE, +1, +1),
        (U_NN,  V_NE, -1, +1),
        (U_MW,  V_NW, +1, +1),
        (U_W,   V_NW, -1, +1),
    ]
    for cu, cv, su, sv in convex_corners:
        for z0, z1, proj in [(Z_GRADE, Z_PLINTH, 0.040), (Z_BELT_B, Z_2_FLR, 0.045), (Z_PARAPET, Z_COPING, 0.050)]:
            # Corner wrap piece fills the small outer quadrant + the T-wide N-S band gap!
            # Wait: N-S bands started at V_corner + T (so between V_corner and V_corner+T, the E-W band covers
            # [U_corner..U_inside], only the small proj x (T+proj) strip on the N-S face needs filling!).
            u_a, u_b = (cu, cu + su * proj) if su > 0 else (cu + su * proj, cu)
            v_a, v_b = (cv + sv * proj, cv - sv * T) if sv < 0 else (cv - sv * T, cv + sv * proj)
            g_trim.add_box(u_a, u_b, v_a, v_b, z0, z1, "SM_Limestone")

    # Seal ALL concave re-entrant corners cleanly on BOTH interior (drywall wrap -> ZERO brick indoors!)
    # AND roof parapet (bronze counter-flashing + limestone coping inner wrap -> ZERO exposed roof brick!)
    # Concave corners: (u_corner, v_corner, interior_u_dir, interior_v_dir)
    concave_corners = [
        (U_MW,  V_SN, -1, +1),   # South notch W inner
        (U_SM1, V_SN, +1, +1),   # South notch E inner (Breakroom SW / Training SW!)
        (U_SM2, V_SM, +1, +1),   # South mid-step E inner
        (U_EN,  V_EJ, -1, -1),   # East jog inner (East corridor jog!)
        (U_NN,  V_NN, +1, -1),   # North notch E inner
        (U_MW,  V_NN, -1, -1),   # North notch W inner
    ]
    for cu, cv, iu, iv in concave_corners:
        # Interior drywall corner wrap covers the outer brick wythe's exposed 0.18m end face from interior!
        # Step 15mm proud into interior along the end-cap so ZERO red brick peeks through on 1F or 2F!
        # Along U-wall end face (at u = cu + iu*0.18..cu+iu*0.37, v = cv + iv*0.18..cv+iv*0.37):
        u_a, u_b = min(cu + iu * 0.18, cu + iu * (T + 0.01)), max(cu + iu * 0.18, cu + iu * (T + 0.01))
        v_a, v_b = min(cv + iv * 0.18, cv + iv * (T + 0.01)), max(cv + iv * 0.18, cv + iv * (T + 0.01))
        # Wrap both faces of the 18cm brick end-return in finished drywall (1F & 2F) and bronze flashing (roof)!
        # Note: place thin 14mm furring wrap JUST INSIDE interior face (depth T..T+0.014 -> 0 SAT with brick/drywall!)
        for z_a, z_b, mat_wrap, grp_wrap in [
            (Z_1_FLR, Z_1_CLG - 0.015, "SM_Drywall", g_shell),
            (Z_2_FLR, Z_2_CLG - 0.015, "SM_Drywall", g_shell),
            (Z_ROOF_DECK, Z_PARAPET, "SM_BronzeFrame", g_trim),
        ]:
            # Wrap along U-edge (depth cv+iv*T .. cv+iv*(T+0.014)) spanning cu..cu+iu*(T+0.014)
            v_w0, v_w1 = min(cv + iv * T, cv + iv * (T + 0.014)), max(cv + iv * T, cv + iv * (T + 0.014))
            u_span0, u_span1 = min(cu, cu + iu * (T + 0.014)), max(cu, cu + iu * (T + 0.014))
            grp_wrap.add_box(u_span0, u_span1, v_w0, v_w1, z_a, z_b, mat_wrap)
            # Wrap along V-edge (depth cu+iu*T .. cu+iu*(T+0.014)) spanning cv..cv+iv*T
            u_w0, u_w1 = min(cu + iu * T, cu + iu * (T + 0.014)), max(cu + iu * T, cu + iu * (T + 0.014))
            v_span0, v_span1 = min(cv, cv + iv * T), max(cv, cv + iv * T)
            grp_wrap.add_box(u_w0, u_w1, v_span0, v_span1, z_a, z_b, mat_wrap)
        # Also cap the inner roof parapet coping quadrant cleanly at concave corners (Z_PARAPET .. Z_COPING)!
        u_c0, u_c1 = min(cu + iu * T, cu + iu * (T + 0.04)), max(cu + iu * T, cu + iu * (T + 0.04))
        v_c0, v_c1 = min(cv + iv * T, cv + iv * (T + 0.04)), max(cv + iv * T, cv + iv * (T + 0.04))
        g_trim.add_box(u_c0, u_c1, v_c0, v_c1, Z_PARAPET, Z_COPING, "SM_Limestone")

    # Subtle Vertical Brick Architectural Pilasters on long facades (stop cleanly below bronze drip flashing -> 0 SAT!)
    for v_pil in (8.30, 19.30):  # West facade framing the main lobby bay!
        g_shell.add_box(U_W - 0.032, U_W - 0.008, v_pil - 0.22, v_pil + 0.22, Z_PLINTH + 0.01, Z_BELT_B - 0.01, "SM_Brick")
        g_shell.add_box(U_W - 0.032, U_W - 0.008, v_pil - 0.22, v_pil + 0.22, Z_2_FLR + 0.01,  Z_PARAPET - 0.065, "SM_Brick")
    for u_pil in (10.80, 15.20):  # North West facade framing stairwell
        g_shell.add_box(u_pil - 0.22, u_pil + 0.22, V_NW + 0.008, V_NW + 0.032, Z_PLINTH + 0.01, Z_BELT_B - 0.01, "SM_Brick")
        g_shell.add_box(u_pil - 0.22, u_pil + 0.22, V_NW + 0.008, V_NW + 0.032, Z_2_FLR + 0.01,  Z_PARAPET - 0.065, "SM_Brick")

    # Architectural Dark-Bronze Downspouts at interior notch corners (clear of canopies, with 45-deg elbows & concrete splash blocks at Z=0!)
    # Format: (du, dv, kick_du, kick_dv) where (kick_du, kick_dv) is outward discharge direction
    downspouts = [
        (U_MW + 0.14,  V_SN - 0.14,  0.0, -1.0),  # South recess W (west of South canopy!)
        (U_SM1 - 0.14, V_SN - 0.14,  0.0, -1.0),  # South recess E (east of South canopy which stops at 29.35!)
        (U_MW + 0.14,  V_NN + 0.14,  0.0, +1.0),  # North notch W
        (U_NN - 0.14,  V_NN + 0.14,  0.0, +1.0),  # North notch E
        (U_EN + 0.12,  V_EJ + 0.14, +1.0,  0.0),  # East jog
    ]
    for du, dv, ku, kv in downspouts:
        # Vertical downspout pipe from roof scupper down to lower elbow (Z = 0.24 .. 7.44)
        g_trim.add_box(du - 0.045, du + 0.045, dv - 0.045, dv + 0.045, 0.24, Z_PARAPET - 0.08, "SM_BronzeFrame")
        # Wall mounting straps every ~2m
        for zs in (1.50, 3.60, 5.80):
            g_trim.add_box(du - 0.06, du + 0.06, dv - 0.06, dv + 0.06, zs, zs + 0.04, "SM_BronzeFrame")
        # Sloped lower kick-out elbow discharging away from foundation onto splash block!
        g_trim.add_tilted_rod((du, dv, 0.26), (du + ku * 0.24, dv + kv * 0.24, 0.10), 0.048, "SM_BronzeFrame", segs=8)
        # Tapered concrete splash block grounded cleanly at Z = 0.00 .. 0.07!
        su, sv = du + ku * 0.36, dv + kv * 0.36
        if abs(kv) > 0.5:
            g_trim.add_box(su - 0.16, su + 0.16, sv - 0.28, sv + 0.28, Z_GRADE, 0.065, "SM_Concrete")
        else:
            g_trim.add_box(su - 0.28, su + 0.28, sv - 0.16, sv + 0.16, Z_GRADE, 0.065, "SM_Concrete")

    # --- ENTRANCE 1: PRIMARY WEST MAIN ENTRANCE CANOPY (matches exact baseline X_min = -831.730!) ---
    g_trim.add_box(-1.62, -0.01, 11.95, 15.65, 3.04, 3.34, "SM_BronzeFrame")  # Deep dark-bronze fascia
    g_trim.add_box(-1.54, -0.02, 12.03, 15.57, 2.96, 3.04, "SM_Cedar")        # Warm cedar wood slat soffit!
    # Purdue Old Gold accent trim strip along fascia top & bottom
    g_trim.add_box(-1.64, -1.62, 11.98, 15.62, 3.29, 3.32, "SM_PurdueGold")
    g_trim.add_box(-1.64, -1.62, 11.98, 15.62, 3.05, 3.08, "SM_PurdueGold")
    # Smooth Beveled 3D Mesh Signage: "SMALLEY CENTER" on West Canopy Fascia (zero fonts saved!)
    add_sign_text(g_trim, "SMALLEY CENTER", "U", -1.62, 13.80, 3.115, char_w=0.16, char_h=0.145, depth=0.022,
                  outward=-1, mat="SM_PurdueGold")
    # Twin Architectural Support Columns on Indiana Limestone Pedestals
    for cv in (12.18, 15.42):
        g_trim.add_box(-1.50, -1.18, cv - 0.16, cv + 0.16, Z_GRADE, 0.56, "SM_Limestone")
        g_trim.add_box(-1.43, -1.25, cv - 0.09, cv + 0.09, 0.56, 2.96, "SM_BronzeFrame")
    # Exterior Concrete Entry Landing (strictly inside canopy footprint!)
    g_trim.add_box(-1.62, -0.04, 12.18, 15.42, Z_GRADE, Z_1_FLR - 0.01, "SM_Concrete")
    # Limestone Address Monument cleanly forward & south of canopy column (u=-1.56..-1.12, v=10.55..11.55, Z=0..0.94 -> 100% unobstructed!)
    g_trim.add_box(-1.56, -1.12, 10.55, 11.55, Z_GRADE, 0.86, "SM_Limestone")
    g_trim.add_box(-1.58, -1.10, 10.52, 11.58, 0.86, 0.94, "SM_Limestone")  # Overhanging beveled stone cap
    g_trim.add_box(-1.575, -1.56, 10.60, 11.50, 0.36, 0.80, "SM_BronzeFrame")  # Recessed dark-bronze plaque face
    add_sign_text(g_trim, "1225", "U", -1.575, 11.05, 0.59, char_w=0.10, char_h=0.14, depth=0.018, outward=-1, mat="SM_PurdueGold")
    add_sign_text(g_trim, "THIRD ST", "U", -1.575, 11.05, 0.42, char_w=0.065, char_h=0.085, depth=0.016, outward=-1, mat="SM_PurdueGold")
    # Recessed Canopy Soffit Downlights + Invisible Native AREA Lights
    for lv in (12.90, 14.70):
        g_trim.add_box(-0.92, -0.72, lv - 0.10, lv + 0.10, 2.93, 2.96, "SM_WarmLamp")
        reg_light(f"LT_Ext_WestCanopy_{lv:.1f}", -0.82, lv, 2.88, 0.35, 0.35, 45.0, (1.0, 0.92, 0.78))

    # --- ENTRANCE 2: NORTH THIRD STREET ENTRY CANOPY (inside North Notch u=24.05..25.915, v=23.36..27.48) ---
    g_trim.add_box(U_MW + 0.02, U_NN - 0.02, V_NN + 0.02, V_NN + 2.45, 3.04, 3.30, "SM_BronzeFrame")
    g_trim.add_box(U_MW + 0.06, U_NN - 0.06, V_NN + 0.04, V_NN + 2.39, 2.97, 3.04, "SM_Cedar")
    add_sign_text(g_trim, "SMLY 1225", "V", V_NN + 2.45, 0.5 * (U_MW + U_NN), 3.10, char_w=0.12, char_h=0.125,
                  depth=0.020, outward=+1, mat="SM_PurdueGold")
    g_trim.add_box(U_MW + 0.05, U_NN - 0.05, V_NN + 0.04, V_NE - 0.05, Z_GRADE, Z_1_FLR - 0.01, "SM_Concrete")
    g_trim.add_box(24.88, 25.08, V_NN + 1.10, V_NN + 1.30, 2.94, 2.97, "SM_WarmLamp")
    reg_light("LT_Ext_NorthCanopy", 24.98, V_NN + 1.20, 2.89, 0.35, 0.35, 40.0, (1.0, 0.92, 0.78))

    # --- ENTRANCE 3: SOUTH STAFF & SERVICE CANOPY (stops cleanly at 29.35 -> 0.26m clear of SE downspout!) ---
    g_trim.add_box(24.45, 29.35, V_SN - 1.30, V_SN - 0.02, 2.96, 3.18, "SM_BronzeFrame")
    g_trim.add_box(24.50, 29.30, V_SN - 1.26, V_SN - 0.04, 2.91, 2.96, "SM_Cedar")
    g_trim.add_box(24.45, 29.35, V_SN - 1.45, V_SN - 0.04, Z_GRADE, Z_1_FLR - 0.01, "SM_Concrete")

    # --- FLAT EPDM ROOF DECK & DETAILED ROOFTOP MECHANICAL PENTHOUSE/RTU SCREENS ---
    IN = WALL_T + 0.012
    roof_rects = [
        (U_W + IN,   U_MW - IN,  V_S + IN,   V_NW - IN),
        (U_MW - IN,  U_NN + IN,  V_SN + IN,  V_NN - IN),
        (U_NN + IN,  U_SM1 + IN, V_SN + IN,  V_NE - IN),
        (U_SM1 + IN, U_SM2 + IN, V_SM + IN,  V_NE - IN),
        (U_SM2 + IN, U_EN - IN,  V_EJ - IN,  V_NE - IN),
        (U_SM2 + IN, U_ES - IN,  V_SE + IN,  V_EJ - IN),
    ]
    for u0, u1, v0, v1 in roof_rects:
        g_roof.add_box(u0, u1, v0, v1, Z_ROOF_BOT, Z_ROOF_DECK, "SM_EPDM", {"D": "SM_Concrete"})

    def add_louver_screen(u0, u1, v0, v1, z0, z1):
        t = 0.10
        g_roof.add_box(u0, u0 + t, v0, v0 + t, z0, z1, "SM_BronzeFrame")
        g_roof.add_box(u1 - t, u1, v0, v0 + t, z0, z1, "SM_BronzeFrame")
        g_roof.add_box(u0, u0 + t, v1 - t, v1, z0, z1, "SM_BronzeFrame")
        g_roof.add_box(u1 - t, u1, v1 - t, v1, z0, z1, "SM_BronzeFrame")
        g_roof.add_box(u0 - 0.02, u1 + 0.02, v0 - 0.02, v0 + t + 0.02, z1, z1 + 0.05, "SM_BronzeFrame")
        g_roof.add_box(u0 - 0.02, u1 + 0.02, v1 - t - 0.02, v1 + 0.02, z1, z1 + 0.05, "SM_BronzeFrame")
        g_roof.add_box(u0 - 0.02, u0 + t + 0.02, v0 + t + 0.02, v1 - t - 0.02, z1, z1 + 0.05, "SM_BronzeFrame")
        g_roof.add_box(u1 - t - 0.02, u1 + 0.02, v0 + t + 0.02, v1 - t - 0.02, z1, z1 + 0.05, "SM_BronzeFrame")
        n_blades = 7
        dz_b = (z1 - z0 - 0.10) / n_blades
        for bi in range(n_blades):
            zb0 = z0 + 0.06 + bi * dz_b
            zb1 = zb0 + dz_b * 0.52
            g_roof.add_box(u0 + t, u1 - t, v0 + 0.01, v0 + t - 0.01, zb0, zb1, "SM_HVACMetal")
            g_roof.add_box(u0 + t, u1 - t, v1 - t + 0.01, v1 - 0.01, zb0, zb1, "SM_HVACMetal")
            g_roof.add_box(u0 + 0.01, u0 + t - 0.01, v0 + t, v1 - t, zb0, zb1, "SM_HVACMetal")
            g_roof.add_box(u1 - t + 0.01, u1 - 0.01, v0 + t, v1 - t, zb0, zb1, "SM_HVACMetal")
        um = 0.5 * (u0 + u1)
        g_roof.add_box(um - 0.04, um + 0.04, v0, v0 + t, z0, z1, "SM_BronzeFrame")
        g_roof.add_box(um - 0.04, um + 0.04, v1 - t, v1, z0, z1, "SM_BronzeFrame")

    def add_detailed_rtu(rx0, rx1, ry0, ry1, z_top):
        """Detailed commercial packaged HVAC Rooftop Unit with curb flashing, access doors,
        intake louvers, condenser fan shrouds with grilles/hubs/blades, disconnect box & supply duct!"""
        z_curb = Z_ROOF_DECK + 0.22
        # Sheet-metal flashed roof curb + dark flashing skirt
        g_roof.add_box(rx0 + 0.04, rx1 - 0.04, ry0 + 0.04, ry1 - 0.04, Z_ROOF_DECK, z_curb, "SM_HVACDark")
        # Main insulated galvanized cabinet + recessed roof cap rim
        g_roof.add_box(rx0, rx1, ry0, ry1, z_curb, z_top - 0.04, "SM_HVACMetal")
        g_roof.add_box(rx0 - 0.02, rx1 + 0.02, ry0 - 0.02, ry1 + 0.02, z_top - 0.04, z_top, "SM_BronzeFrame")
        # Segmented access door panels & dark vertical seams along East & West sides
        rm = 0.5 * (ry0 + ry1)
        for dv in (ry0 + 0.35, rm, ry1 - 0.35):
            g_roof.add_box(rx0 - 0.016, rx0, dv - 0.015, dv + 0.015, z_curb + 0.06, z_top - 0.08, "SM_HVACDark")
            g_roof.add_box(rx1, rx1 + 0.016, dv - 0.015, dv + 0.015, z_curb + 0.06, z_top - 0.08, "SM_HVACDark")
        # Recessed Outside-Air Intake Hood with 4 horizontal louver slats on North face
        g_roof.add_box(rx0 + 0.28, rx1 - 0.28, ry1, ry1 + 0.16, z_curb + 0.12, z_top - 0.10, "SM_HVACDark")
        for li in range(4):
            zl = z_curb + 0.18 + li * 0.12
            g_roof.add_box(rx0 + 0.32, rx1 - 0.32, ry1 + 0.16, ry1 + 0.20, zl, zl + 0.045, "SM_HVACMetal")
        # Twin Condenser Fan Shrouds with recessed dark wells, center motor hubs, 4 fan blades & safety cross-grilles!
        fan_y = ry0 + 0.32 * (ry1 - ry0)
        for fx in (rx0 + 0.28 * (rx1 - rx0), rx1 - 0.28 * (rx1 - rx0)):
            g_roof.add_cyl_z(fx, fan_y, 0.46, z_top, z_top + 0.088, "SM_HVACMetal", segs=18)
            g_roof.add_cyl_z(fx, fan_y, 0.40, z_top + 0.088, z_top + 0.098, "SM_HVACDark", segs=16)
            g_roof.add_cyl_z(fx, fan_y, 0.09, z_top + 0.098, z_top + 0.128, "SM_BronzeFrame", segs=12)
            # 4 angled fan blades (cleanly 10mm above dark floor & hub bottom -> 0 SAT!)
            for deg in (25, 115, 205, 295):
                g_roof.add_rotated_box(fx, fan_y, 0.70, 0.08, z_top + 0.108, z_top + 0.118, deg, "SM_Stainless")
            g_roof.add_box(fx - 0.42, fx + 0.42, fan_y - 0.012, fan_y + 0.012, z_top + 0.130, z_top + 0.140, "SM_HVACDark")
            g_roof.add_box(fx - 0.012, fx + 0.012, fan_y - 0.42, fan_y + 0.42, z_top + 0.130, z_top + 0.140, "SM_HVACDark")
        # Electrical Disconnect Box + Roof Supply Duct Stub on South side
        g_roof.add_box(rx0 + 0.20, rx0 + 0.56, ry0 - 0.14, ry0, z_curb + 0.16, z_curb + 0.58, "SM_BronzeFrame")
        g_roof.add_box(rx1 - 0.90, rx1 - 0.25, ry0 - 0.45, ry0, Z_ROOF_DECK, z_curb + 0.36, "SM_HVACMetal")

    # West Wing Twin RTUs + Architectural Louvered Screen (Z = 7.18 .. 8.29)
    add_louver_screen(7.20, 16.80, 9.20, 16.40, Z_ROOF_DECK, 8.24)
    add_detailed_rtu(8.10, 11.75, 10.60, 14.80, 8.10)
    add_detailed_rtu(12.65, 15.95, 10.60, 14.80, 8.10)
    # East Wing Secondary RTU + Louvered Screen
    add_louver_screen(31.20, 36.80, 13.00, 18.20, Z_ROOF_DECK, 8.14)
    add_detailed_rtu(32.10, 35.90, 14.10, 17.10, 8.00)
    # Roof Access Hatch (near Main Stairwell) + Exhaust Mushroom Vents + Roof Drains
    g_roof.add_box(18.20, 19.60, 21.80, 23.00, Z_ROOF_DECK, Z_ROOF_DECK + 0.42, "SM_HVACMetal")
    g_roof.add_box(18.14, 19.66, 21.74, 23.06, Z_ROOF_DECK + 0.42, Z_ROOF_DECK + 0.48, "SM_BronzeFrame")
    for vu, vv in [(5.20, 5.20), (19.00, 5.40), (35.50, 5.50), (38.00, 22.00)]:
        g_roof.add_cyl_z(vu, vv, 0.22, Z_ROOF_DECK, Z_ROOF_DECK + 0.34, "SM_HVACMetal", segs=12)
        g_roof.add_cyl_z(vu, vv, 0.34, Z_ROOF_DECK + 0.34, Z_ROOF_DECK + 0.46, "SM_HVACDark", segs=12)
    # Roof Drains
    for du, dv in [(6.0, 20.0), (18.0, 10.0), (32.0, 21.0), (39.0, 6.0)]:
        g_roof.add_cyl_z(du, dv, 0.16, Z_ROOF_DECK, Z_ROOF_DECK + 0.03, "SM_HVACDark", segs=12)


# ==============================================================================
# 7. INTERIOR STRUCTURAL & ARCHITECTURAL HELPERS (ZERO SAT OVERLAPS!)
# ==============================================================================
def add_partition(g_int: MeshGroup, g_glass: MeshGroup, axis: str, pos: float, s0: float, s1: float,
                  z0: float, z1: float, doors: list | None = None,
                  glass_bays: list[tuple[float, float, float, float]] | None = None,
                  mat: str = "SM_Drywall"):
    """Build interior partition wall of thickness INT_T centered at `pos` with clean door leaves & mullioned glazing.
    Doors: list of (da, db) OR (da, db, mode) where mode is:
      'ajar_pos' (35 deg swing toward +normal), 'ajar_neg' (35 deg toward -normal),
      'closed' (latched closed solid wood door w/ chrome lever handles — restrooms & stairwells!),
      'glass_double' (double glazed vestibule doors), 'elevator' (no wood leaf; stainless doors added separately).
    """
    ops = []
    if doors:
        for d in doors:
            da, db = d[0], d[1]
            dmode = d[2] if len(d) > 2 else "ajar_pos"
            ops.append((da, db, z0, z0 + 2.14, "door", dmode))
    if glass_bays:
        for ga, gb, gz0, gz1 in glass_bays:
            ops.append((ga, gb, gz0, gz1, "glass", ""))
    ops.sort(key=lambda x: x[0])

    def pbox(sa, sb, za, zb, grp=g_int, m=mat, thick=INT_T):
        if sb <= sa + 1e-4 or zb <= za + 1e-4:
            return
        ht = thick * 0.5
        if axis == "V":
            grp.add_box(pos - ht, pos + ht, sa, sb, za, zb, m)
        else:
            grp.add_box(sa, sb, pos - ht, pos + ht, za, zb, m)

    def add_door_leaf(da, db, dmode):
        if dmode == "elevator":
            return
        la, lb = da + 0.052, db - 0.052
        lw = lb - la
        zh = z0 + 2.09
        if dmode == "glass_double":
            sm = 0.5 * (la + lb)
            for x0, x1 in [(la, sm - 0.01), (sm + 0.01, lb)]:
                pbox(x0, x1, z0 + 0.02, z0 + 0.22, g_int, "SM_BronzeFrame", 0.048)
                pbox(x0, x1, zh - 0.10, zh, g_int, "SM_BronzeFrame", 0.048)
                pbox(x0, x0 + 0.08, z0 + 0.22, zh - 0.10, g_int, "SM_BronzeFrame", 0.048)
                pbox(x1 - 0.08, x1, z0 + 0.22, zh - 0.10, g_int, "SM_BronzeFrame", 0.048)
                pbox(x0 + 0.08, x1 - 0.08, z0 + 0.22, zh - 0.10, g_glass, "SM_IntGlass", 0.012)
                pbox(x0 + 0.08, x1 - 0.08, z0 + 0.94, z0 + 0.99, g_int, "SM_Stainless", 0.068)
            return

        # Double door if wide (> 1.30m), else single architectural solid-core oak door leaf!
        leaves = [(la, 0.5 * (la + lb) - 0.008, +1), (0.5 * (la + lb) + 0.008, lb, -1)] if lw > 1.30 else [(la, lb, +1)]
        for x0, x1, side in leaves:
            w_l = x1 - x0
            if dmode == "closed":
                # Solid oak door leaf sitting flush inside bronze frame + chrome lever handles on BOTH sides!
                pbox(x0, x1, z0 + 0.012, zh, g_int, "SM_DoorWood", 0.046)
                # Subtle recessed architectural kickplate (proud 8mm per side -> 0 SAT!)
                pbox(x0 + 0.04, x1 - 0.04, z0 + 0.02, z0 + 0.20, g_int, "SM_Stainless", 0.062)
                hs = x1 - 0.11 if side > 0 else x0 + 0.11
                pbox(hs - 0.025, hs + 0.025, z0 + 0.96, z0 + 1.04, g_int, "SM_Chrome", 0.075)
                pbox(hs - 0.09, hs + 0.01, z0 + 0.99, z0 + 1.015, g_int, "SM_Chrome", 0.13)
            else:
                # Elegantly ajar architectural oak door leaf (36 deg open!) hinged cleanly at jamb
                ang_s = 36.0 if dmode == "ajar_pos" else -36.0
                if side < 0:
                    ang_s = -ang_s
                rad = math.radians(ang_s)
                hinge_s = x0 if side > 0 else x1
                dir_s = 1.0 if side > 0 else -1.0
                cs = hinge_s + dir_s * (w_l * 0.5) * math.cos(rad)
                cd = pos + (w_l * 0.5) * math.sin(rad) * (1.0 if side > 0 else -1.0)
                if axis == "V":
                    cu, cv, lu, lv, yaw = cd, cs, 0.046, w_l, (90.0 - ang_s * dir_s) if False else (-ang_s * dir_s)
                    g_int.add_rotated_box(cd, cs, 0.046, w_l, z0 + 0.012, zh, -ang_s if side > 0 else ang_s, "SM_DoorWood")
                    # Chrome lever handle near latch edge
                    ls = hinge_s + dir_s * (w_l - 0.11) * math.cos(rad)
                    ld = pos + (w_l - 0.11) * math.sin(rad) * (1.0 if side > 0 else -1.0)
                    g_int.add_rotated_box(ld, ls, 0.12, 0.09, z0 + 0.98, z0 + 1.01, -ang_s if side > 0 else ang_s, "SM_Chrome")
                else:
                    g_int.add_rotated_box(cs, cd, w_l, 0.046, z0 + 0.012, zh, ang_s if side > 0 else -ang_s, "SM_DoorWood")
                    ls = hinge_s + dir_s * (w_l - 0.11) * math.cos(rad)
                    ld = pos + (w_l - 0.11) * math.sin(rad) * (1.0 if side > 0 else -1.0)
                    g_int.add_rotated_box(ls, ld, 0.09, 0.12, z0 + 0.98, z0 + 1.01, ang_s if side > 0 else -ang_s, "SM_Chrome")

    cur = s0
    for oa, ob, oz0, oz1, kind, dmode in ops:
        if oa > cur + 1e-4:
            pbox(cur, oa, z0, z1)
        if kind == "door":
            pbox(oa, ob, oz1, z1)
            pbox(oa, oa + 0.048, z0, oz1, g_int, "SM_BronzeFrame", INT_T + 0.02)
            pbox(ob - 0.048, ob, z0, oz1, g_int, "SM_BronzeFrame", INT_T + 0.02)
            pbox(oa + 0.048, ob - 0.048, oz1 - 0.048, oz1, g_int, "SM_BronzeFrame", INT_T + 0.02)
            add_door_leaf(oa, ob, dmode)
        else:
            pbox(oa, ob, z0, oz0)
            pbox(oa, ob, oz1, z1)
            # Anodized dark-bronze storefront frame + intermediate vertical mullions every ~1.35m!
            pbox(oa, ob, oz0, oz0 + 0.042, g_int, "SM_BronzeFrame", 0.088)
            pbox(oa, ob, oz1 - 0.042, oz1, g_int, "SM_BronzeFrame", 0.088)
            pbox(oa, oa + 0.042, oz0 + 0.042, oz1 - 0.042, g_int, "SM_BronzeFrame", 0.088)
            pbox(ob - 0.042, ob, oz0 + 0.042, oz1 - 0.042, g_int, "SM_BronzeFrame", 0.088)
            span = (ob - oa) - 0.084
            n_pan = max(1, int(round(span / 1.35)))
            pw = span / n_pan
            for pi in range(n_pan):
                pa = oa + 0.042 + pi * pw
                pb = oa + 0.042 + (pi + 1) * pw
                if pi > 0:
                    pbox(pa - 0.018, pa + 0.018, oz0 + 0.042, oz1 - 0.042, g_int, "SM_BronzeFrame", 0.072)
                ga = pa + (0.018 if pi > 0 else 0.0)
                gb = pb - (0.018 if pi < n_pan - 1 else 0.0)
                pbox(ga, gb, oz0 + 0.042, oz1 - 0.042, g_glass, "SM_IntGlass", 0.012)
        cur = ob
    if s1 > cur + 1e-4:
        pbox(cur, s1, z0, z1)


def add_troffer(g_furn: MeshGroup, name: str, u: float, v: float, z_clg: float,
                lu: float = 1.20, lv: float = 0.60, power: float = 140.0, pendant: bool = False):
    """Physical recessed 2x4 LED troffer OR suspended linear architectural pendant + invisible native AREA light."""
    z_act_bot = z_clg - 0.015  # underside of ACT ceiling tile!
    if pendant:
        z_p = z_act_bot - 0.34
        # Twin thin suspension rods (terminate cleanly at ACT underside -> 0 SAT!)
        g_furn.add_cyl_z(u - lu * 0.36, v, 0.010, z_p + 0.06, z_act_bot, "SM_Stainless", segs=8)
        g_furn.add_cyl_z(u + lu * 0.36, v, 0.010, z_p + 0.06, z_act_bot, "SM_Stainless", segs=8)
        g_furn.add_box(u - lu * 0.5, u + lu * 0.5, v - lv * 0.5, v + lv * 0.5, z_p, z_p + 0.06, "SM_BronzeFrame")
        g_furn.add_box(u - lu * 0.46, u + lu * 0.46, v - lv * 0.42, v + lv * 0.42, z_p - 0.012, z_p, "SM_WarmLamp")
        reg_light(name, u, v, z_p - 0.04, lu * 0.85, lv * 0.85, power, (1.0, 0.94, 0.85))
    else:
        # Recessed bezel + luminous lens cleanly below ACT underside (z_act_bot - 0.024 .. z_act_bot -> 0 SAT!)
        g_furn.add_box(u - lu * 0.5, u + lu * 0.5, v - lv * 0.5, v + lv * 0.5, z_act_bot - 0.024, z_act_bot, "SM_Stainless")
        g_furn.add_box(u - lu * 0.46, u + lu * 0.46, v - lv * 0.44, v + lv * 0.44, z_act_bot - 0.036, z_act_bot - 0.024, "SM_TrofferLens")
        reg_light(name, u, v, z_act_bot - 0.08, lu * 0.85, lv * 0.85, power, (1.0, 0.96, 0.91))


# --- DETAILED PROCEDURAL COMMERCIAL OFFICE FURNITURE LIBRARY ---
def add_coffee_table(g: MeshGroup, u0: float, u1: float, v0: float, v1: float, z0: float, h: float = 0.44,
                     top_mat: str = "SM_Walnut"):
    """Grounded architectural coffee table with 4 solid steel legs resting squarely at z0 (ZERO floating!)."""
    g.add_box(u0, u1, v0, v1, z0 + h - 0.045, z0 + h, top_mat)
    # Recessed steel apron frame under top
    g.add_box(u0 + 0.08, u1 - 0.08, v0 + 0.08, v1 - 0.08, z0 + h - 0.08, z0 + h - 0.045, "SM_DeskSteel")
    # 4 Solid grounded steel legs reaching z0 cleanly!
    for tu in (u0 + 0.11, u1 - 0.11):
        for tv in (v0 + 0.11, v1 - 0.11):
            g.add_box(tu - 0.025, tu + 0.025, tv - 0.025, tv + 0.025, z0, z0 + h - 0.08, "SM_DeskSteel")


def add_office_chair(g: MeshGroup, cu: float, cv: float, z0: float, facing: str = "N",
                     seat_mat: str = "SM_ChairMesh"):
    """Sculpted ergonomic 5-star caster swivel office/conference chair with connected T-armrests & contoured cushions."""
    # 5-star splayed caster base + rubber wheel casters + chrome gas lift
    g.add_cyl_z(cu, cv, 0.032, z0 + 0.07, z0 + 0.42, "SM_Chrome", segs=12)
    g.add_cyl_z(cu, cv, 0.055, z0 + 0.05, z0 + 0.11, "SM_DeskSteel", segs=12)
    for k in range(5):
        ang = 2.0 * math.pi * k / 5.0 + 0.2
        eu, ev = cu + 0.27 * math.cos(ang), cv + 0.27 * math.sin(ang)
        g.add_tilted_rod((cu, cv, z0 + 0.085), (eu, ev, z0 + 0.052), 0.017, "SM_DeskSteel", segs=8)
        g.add_cyl_z(eu, ev, 0.024, z0, z0 + 0.048, "SM_RubberWheel", segs=8)
    # Under-seat tilt mechanism housing + contoured seat pan + padded cushion
    g.add_box(cu - 0.14, cu + 0.14, cv - 0.14, cv + 0.14, z0 + 0.40, z0 + 0.435, "SM_DeskSteel")
    g.add_box(cu - 0.24, cu + 0.24, cv - 0.23, cv + 0.23, z0 + 0.435, z0 + 0.458, "SM_DeskSteel")
    g.add_box(cu - 0.23, cu + 0.23, cv - 0.22, cv + 0.22, z0 + 0.458, z0 + 0.505, seat_mat)

    # Backrest spine + contoured lumbar cushion + CONNECTED T-armrests anchored solidly into seat underside!
    if facing == "N":
        g.add_box(cu - 0.06, cu + 0.06, cv - 0.25, cv - 0.14, z0 + 0.42, z0 + 0.46, "SM_DeskSteel")
        g.add_tilted_rod((cu, cv - 0.23, z0 + 0.44), (cu, cv - 0.25, z0 + 0.72), 0.024, "SM_DeskSteel", segs=8)
        g.add_box(cu - 0.22, cu + 0.22, cv - 0.25, cv - 0.185, z0 + 0.55, z0 + 0.95, seat_mat)
        g.add_box(cu - 0.21, cu + 0.21, cv - 0.185, cv - 0.165, z0 + 0.62, z0 + 0.78, seat_mat)  # lumbar bolster
        for du in (-0.25, 0.25):
            g.add_box(cu + du - 0.018, cu + du + 0.018, cv - 0.04, cv + 0.02, z0 + 0.44, z0 + 0.65, "SM_DeskSteel")
            g.add_box(cu + du - 0.032, cu + du + 0.032, cv - 0.15, cv + 0.15, z0 + 0.65, z0 + 0.685, "SM_ChairMesh")
    elif facing == "S":
        g.add_box(cu - 0.06, cu + 0.06, cv + 0.14, cv + 0.25, z0 + 0.42, z0 + 0.46, "SM_DeskSteel")
        g.add_tilted_rod((cu, cv + 0.23, z0 + 0.44), (cu, cv + 0.25, z0 + 0.72), 0.024, "SM_DeskSteel", segs=8)
        g.add_box(cu - 0.22, cu + 0.22, cv + 0.185, cv + 0.25, z0 + 0.55, z0 + 0.95, seat_mat)
        g.add_box(cu - 0.21, cu + 0.21, cv + 0.165, cv + 0.185, z0 + 0.62, z0 + 0.78, seat_mat)
        for du in (-0.25, 0.25):
            g.add_box(cu + du - 0.018, cu + du + 0.018, cv - 0.02, cv + 0.04, z0 + 0.44, z0 + 0.65, "SM_DeskSteel")
            g.add_box(cu + du - 0.032, cu + du + 0.032, cv - 0.15, cv + 0.15, z0 + 0.65, z0 + 0.685, "SM_ChairMesh")
    elif facing == "E":
        g.add_box(cu - 0.25, cu - 0.14, cv - 0.06, cv + 0.06, z0 + 0.42, z0 + 0.46, "SM_DeskSteel")
        g.add_tilted_rod((cu - 0.23, cv, z0 + 0.44), (cu - 0.25, cv, z0 + 0.72), 0.024, "SM_DeskSteel", segs=8)
        g.add_box(cu - 0.25, cu - 0.185, cv - 0.22, cv + 0.22, z0 + 0.55, z0 + 0.95, seat_mat)
        g.add_box(cu - 0.185, cu - 0.165, cv - 0.21, cv + 0.21, z0 + 0.62, z0 + 0.78, seat_mat)
        for dv in (-0.25, 0.25):
            g.add_box(cu - 0.04, cu + 0.02, cv + dv - 0.018, cv + dv + 0.018, z0 + 0.44, z0 + 0.65, "SM_DeskSteel")
            g.add_box(cu - 0.15, cu + 0.15, cv + dv - 0.032, cv + dv + 0.032, z0 + 0.65, z0 + 0.685, "SM_ChairMesh")
    else:  # "W"
        g.add_box(cu + 0.14, cu + 0.25, cv - 0.06, cv + 0.06, z0 + 0.42, z0 + 0.46, "SM_DeskSteel")
        g.add_tilted_rod((cu + 0.23, cv, z0 + 0.44), (cu + 0.25, cv, z0 + 0.72), 0.024, "SM_DeskSteel", segs=8)
        g.add_box(cu + 0.185, cu + 0.25, cv - 0.22, cv + 0.22, z0 + 0.55, z0 + 0.95, seat_mat)
        g.add_box(cu + 0.165, cu + 0.185, cv - 0.21, cv + 0.21, z0 + 0.62, z0 + 0.78, seat_mat)
        for dv in (-0.25, 0.25):
            g.add_box(cu - 0.02, cu + 0.04, cv + dv - 0.018, cv + dv + 0.018, z0 + 0.44, z0 + 0.65, "SM_DeskSteel")
            g.add_box(cu - 0.15, cu + 0.15, cv + dv - 0.032, cv + dv + 0.032, z0 + 0.65, z0 + 0.685, "SM_ChairMesh")


def add_workstation(g: MeshGroup, cu: float, cv: float, z0: float, facing: str = "N",
                    w: float = 1.55, d: float = 0.76, divider: bool = True, top_mat: str = "SM_Maple"):
    """Modern commercial workstation with OPEN KNEE WELL (compact 0.36m side pedestal + opposite steel C-leg!),
    drawer pulls, monitor, keyboard, mouse, and ergonomic 5-star caster task chair!"""
    h = 0.74
    if facing in ("N", "S"):
        u0, u1 = cu - w * 0.5, cu + w * 0.5
        v0, v1 = cv - d * 0.5, cv + d * 0.5
        g.add_box(u0, u1, v0, v1, z0 + h - 0.038, z0 + h, top_mat)
        # Left open steel C-frame leg (leaving 1.05m wide open knee/leg space!)
        g.add_box(u0 + 0.03, u0 + 0.075, v0 + 0.06, v0 + 0.11, z0, z0 + h - 0.038, "SM_DeskSteel")
        g.add_box(u0 + 0.03, u0 + 0.075, v1 - 0.11, v1 - 0.06, z0, z0 + h - 0.038, "SM_DeskSteel")
        g.add_box(u0 + 0.03, u0 + 0.075, v0 + 0.06, v1 - 0.06, z0, z0 + 0.035, "SM_DeskSteel")
        # Compact right-side 3-drawer file pedestal (0.38m wide -> full open legroom!)
        g.add_box(u1 - 0.40, u1 - 0.03, v0 + 0.06, v1 - 0.06, z0, z0 + h - 0.038, "SM_LaminateWhite")
        pv = v0 + 0.045 if facing == "N" else v1 - 0.06
        for dz in (0.16, 0.38, 0.58):
            g.add_box(u1 - 0.28, u1 - 0.15, pv, pv + 0.015, z0 + dz, z0 + dz + 0.018, "SM_Stainless")
        # Monitor + stand + keyboard + mouse
        mv = v1 - 0.18 if facing == "N" else v0 + 0.18
        kv = v0 + 0.22 if facing == "N" else v1 - 0.22
        g.add_box(cu - 0.08, cu + 0.08, mv - 0.06, mv + 0.06, z0 + h, z0 + h + 0.018, "SM_DeskSteel")
        g.add_box(cu - 0.018, cu + 0.018, mv - 0.018, mv + 0.018, z0 + h + 0.018, z0 + h + 0.22, "SM_DeskSteel")
        g.add_box(cu - 0.28, cu + 0.28, mv - 0.016, mv + 0.016, z0 + h + 0.14, z0 + h + 0.46, "SM_ScreenDark")
        g.add_box(cu - 0.21, cu + 0.14, kv - 0.065, kv + 0.065, z0 + h, z0 + h + 0.016, "SM_DeskSteel")
        g.add_box(cu + 0.20, cu + 0.26, kv - 0.04, kv + 0.04, z0 + h, z0 + h + 0.022, "SM_DeskSteel")
        if divider:
            dv_pos = v1 + 0.015 if facing == "N" else v0 - 0.055
            g.add_box(u0, u1, dv_pos, dv_pos + 0.04, z0, z0 + 1.24, "SM_CubicleFelt")
            g.add_box(u0, u1, dv_pos, dv_pos + 0.04, z0 + 1.24, z0 + 1.28, "SM_DeskSteel")
        chair_v = v0 - 0.36 if facing == "N" else v1 + 0.36
        add_office_chair(g, cu - 0.14, chair_v, z0, facing=facing)
    else:
        u0, u1 = cu - d * 0.5, cu + d * 0.5
        v0, v1 = cv - w * 0.5, cv + w * 0.5
        g.add_box(u0, u1, v0, v1, z0 + h - 0.038, z0 + h, top_mat)
        g.add_box(u0 + 0.06, u0 + 0.11, v0 + 0.03, v0 + 0.075, z0, z0 + h - 0.038, "SM_DeskSteel")
        g.add_box(u1 - 0.11, u1 - 0.06, v0 + 0.03, v0 + 0.075, z0, z0 + h - 0.038, "SM_DeskSteel")
        g.add_box(u0 + 0.06, u1 - 0.06, v0 + 0.03, v0 + 0.075, z0, z0 + 0.035, "SM_DeskSteel")
        g.add_box(u0 + 0.06, u1 - 0.06, v1 - 0.40, v1 - 0.03, z0, z0 + h - 0.038, "SM_LaminateWhite")
        pu = u0 + 0.045 if facing == "E" else u1 - 0.06
        for dz in (0.16, 0.38, 0.58):
            g.add_box(pu, pu + 0.015, v1 - 0.28, v1 - 0.15, z0 + dz, z0 + dz + 0.018, "SM_Stainless")
        mu = u1 - 0.18 if facing == "E" else u0 + 0.18
        ku = u0 + 0.22 if facing == "E" else u1 - 0.22
        g.add_box(mu - 0.06, mu + 0.06, cv - 0.08, cv + 0.08, z0 + h, z0 + h + 0.018, "SM_DeskSteel")
        g.add_box(mu - 0.018, mu + 0.018, cv - 0.018, cv + 0.018, z0 + h + 0.018, z0 + h + 0.22, "SM_DeskSteel")
        g.add_box(mu - 0.016, mu + 0.016, cv - 0.28, cv + 0.28, z0 + h + 0.14, z0 + h + 0.46, "SM_ScreenDark")
        g.add_box(ku - 0.065, ku + 0.065, cv - 0.20, cv + 0.14, z0 + h, z0 + h + 0.016, "SM_DeskSteel")
        if divider:
            du_pos = u1 + 0.015 if facing == "E" else u0 - 0.055
            g.add_box(du_pos, du_pos + 0.04, v0, v1, z0, z0 + 1.24, "SM_CubicleFelt")
            g.add_box(du_pos, du_pos + 0.04, v0, v1, z0 + 1.24, z0 + 1.28, "SM_DeskSteel")
        chair_u = u0 - 0.36 if facing == "E" else u1 + 0.36
        add_office_chair(g, chair_u, cv - 0.14, z0, facing=facing)


def add_sofa(g: MeshGroup, cu: float, cv: float, z0: float, length: float = 2.10, depth: float = 0.84,
             facing: str = "N", mat: str = "SM_SofaCharcoal", pillow_mat: str = "SM_SofaGold"):
    if facing in ("N", "S"):
        u0, u1 = cu - length * 0.5, cu + length * 0.5
        v0, v1 = cv - depth * 0.5, cv + depth * 0.5
        g.add_box(u0, u1, v0, v1, z0 + 0.10, z0 + 0.42, mat)  # seat
        for du in (u0 + 0.06, u1 - 0.06):
            for dv in (v0 + 0.06, v1 - 0.06):
                g.add_box(du - 0.025, du + 0.025, dv - 0.025, dv + 0.025, z0, z0 + 0.10, "SM_Walnut")
        # Armrests
        g.add_box(u0, u0 + 0.16, v0, v1, z0 + 0.42, z0 + 0.66, mat)
        g.add_box(u1 - 0.16, u1, v0, v1, z0 + 0.42, z0 + 0.66, mat)
        # Backrest + accent pillows
        bv0, bv1 = (v0, v0 + 0.18) if facing == "N" else (v1 - 0.18, v1)
        g.add_box(u0 + 0.16, u1 - 0.16, bv0, bv1, z0 + 0.42, z0 + 0.84, mat)
        pv0, pv1 = (bv1 + 0.02, bv1 + 0.14) if facing == "N" else (bv0 - 0.14, bv0 - 0.02)
        g.add_box(u0 + 0.22, u0 + 0.56, pv0, pv1, z0 + 0.43, z0 + 0.72, pillow_mat)
        g.add_box(u1 - 0.56, u1 - 0.22, pv0, pv1, z0 + 0.43, z0 + 0.72, pillow_mat)
    else:
        u0, u1 = cu - depth * 0.5, cu + depth * 0.5
        v0, v1 = cv - length * 0.5, cv + length * 0.5
        g.add_box(u0, u1, v0, v1, z0 + 0.10, z0 + 0.42, mat)
        for du in (u0 + 0.06, u1 - 0.06):
            for dv in (v0 + 0.06, v1 - 0.06):
                g.add_box(du - 0.025, du + 0.025, dv - 0.025, dv + 0.025, z0, z0 + 0.10, "SM_Walnut")
        g.add_box(u0, u1, v0, v0 + 0.16, z0 + 0.42, z0 + 0.66, mat)
        g.add_box(u0, u1, v1 - 0.16, v1, z0 + 0.42, z0 + 0.66, mat)
        bu0, bu1 = (u0, u0 + 0.18) if facing == "E" else (u1 - 0.18, u1)
        g.add_box(bu0, bu1, v0 + 0.16, v1 - 0.16, z0 + 0.42, z0 + 0.84, mat)
        pu0, pu1 = (bu1 + 0.02, bu1 + 0.14) if facing == "E" else (bu0 - 0.14, bu0 - 0.02)
        g.add_box(pu0, pu1, v0 + 0.22, v0 + 0.56, z0 + 0.43, z0 + 0.72, pillow_mat)
        g.add_box(pu0, pu1, v1 - 0.56, v1 - 0.22, z0 + 0.43, z0 + 0.72, pillow_mat)


def add_potted_plant(g: MeshGroup, cu: float, cv: float, z0: float, h: float = 1.35):
    """Sculpted architectural ceramic planter with soil bed, branching wood stems & 28 natural botanical leaf blades!"""
    # Smooth 18-segment tapered ceramic planter pot + top rim + dark soil bed
    g.add_tapered_cyl_z(cu, cv, 0.16, 0.23, z0, z0 + 0.40, "SM_CeramicPot", segs=18)
    g.add_tapered_cyl_z(cu, cv, 0.23, 0.24, z0 + 0.40, z0 + 0.44, "SM_CeramicPot", segs=18)
    g.add_cyl_z(cu, cv, 0.21, z0 + 0.39, z0 + 0.42, "SM_Soil", segs=16)
    # 3 natural curving woody stems rising from soil
    stems = [
        ((cu, cv, z0 + 0.40), (cu + 0.04, cv + 0.03, z0 + h * 0.86)),
        ((cu - 0.03, cv + 0.02, z0 + 0.40), (cu - 0.12, cv + 0.09, z0 + h * 0.72)),
        ((cu + 0.03, cv - 0.03, z0 + 0.40), (cu + 0.11, cv - 0.10, z0 + h * 0.66)),
    ]
    for p0, p1 in stems:
        g.add_tilted_rod(p0, p1, 0.016, "SM_Walnut", segs=8)
    # 28 angled lanceolate botanical leaves distributed organically along all 3 stems in two green shades
    leaf_specs = [
        # Lower whorl
        (0.0, 0.0, 0.48, 0,   28, 0.30, 0.11, "SM_LeafDark"),
        (0.0, 0.0, 0.49, 52,  24, 0.32, 0.11, "SM_LeafGreen"),
        (0.0, 0.0, 0.50, 108, 30, 0.29, 0.10, "SM_LeafDark"),
        (0.0, 0.0, 0.48, 165, 22, 0.31, 0.11, "SM_LeafGreen"),
        (0.0, 0.0, 0.51, 220, 26, 0.30, 0.10, "SM_LeafDark"),
        (0.0, 0.0, 0.49, 285, 25, 0.32, 0.11, "SM_LeafGreen"),
        (0.0, 0.0, 0.52, 332, 28, 0.28, 0.10, "SM_LeafDark"),
        # Mid whorl (around all 3 stems)
        (-0.08, 0.06, 0.62, 18,  34, 0.28, 0.10, "SM_LeafGreen"),
        (-0.09, 0.07, 0.64, 95,  30, 0.29, 0.10, "SM_LeafDark"),
        (-0.10, 0.08, 0.67, 155, 36, 0.26, 0.09, "SM_LeafGreen"),
        (-0.08, 0.06, 0.65, 235, 32, 0.28, 0.10, "SM_LeafGreen"),
        (0.08, -0.07, 0.58, 310, 30, 0.28, 0.10, "SM_LeafDark"),
        (0.09, -0.08, 0.61, 45,  34, 0.27, 0.10, "SM_LeafGreen"),
        (0.10, -0.09, 0.63, 195, 28, 0.28, 0.10, "SM_LeafDark"),
        (0.09, -0.08, 0.64, 268, 36, 0.26, 0.09, "SM_LeafGreen"),
        # Upper crown whorl
        (0.03, 0.02, 0.74, 22,  42, 0.26, 0.095, "SM_LeafGreen"),
        (0.03, 0.02, 0.76, 82,  38, 0.27, 0.095, "SM_LeafDark"),
        (0.03, 0.02, 0.78, 142, 44, 0.25, 0.090, "SM_LeafGreen"),
        (0.03, 0.02, 0.75, 202, 40, 0.26, 0.095, "SM_LeafDark"),
        (0.03, 0.02, 0.79, 262, 45, 0.24, 0.090, "SM_LeafGreen"),
        (0.03, 0.02, 0.77, 322, 40, 0.25, 0.095, "SM_LeafGreen"),
        # Crown apex leaves
        (0.04, 0.03, 0.84, 35,  55, 0.20, 0.08, "SM_LeafGreen"),
        (0.04, 0.03, 0.85, 125, 58, 0.20, 0.08, "SM_LeafGreen"),
        (0.04, 0.03, 0.85, 215, 54, 0.21, 0.08, "SM_LeafDark"),
        (0.04, 0.03, 0.86, 305, 60, 0.19, 0.08, "SM_LeafGreen"),
    ]
    for du, dv, zf, yaw, pit, ll, lw, lmat in leaf_specs:
        g.add_leaf_blade((cu + du, cv + dv, z0 + h * zf), yaw, pit, ll, lw, lmat)


def add_wall_art(g: MeshGroup, axis: str, pos: float, s_center: float, z_center: float,
                 w: float, h: float, normal_sign: int, accent_mat: str = "SM_PurdueGold"):
    """Framed architectural geometric wall art panel (all layers >= 8mm step -> ZERO SAT overlaps!)."""
    def abox(sa, sb, za, zb, d_near, d_far, m):
        p0, p1 = pos + normal_sign * d_near, pos + normal_sign * d_far
        lo, hi = min(p0, p1), max(p0, p1)
        if axis == "V":
            g.add_box(lo, hi, sa, sb, za, zb, m)
        else:
            g.add_box(sa, sb, lo, hi, za, zb, m)
    # Layer 1: Dark bronze frame (8mm..20mm)
    abox(s_center - w * 0.5, s_center + w * 0.5, z_center - h * 0.5, z_center + h * 0.5, 0.008, 0.020, "SM_BronzeFrame")
    # Layer 2: Cream mat canvas (20mm..28mm)
    abox(s_center - w * 0.45, s_center + w * 0.45, z_center - h * 0.44, z_center + h * 0.44, 0.020, 0.028, "SM_ArtBg")
    # Layer 3: Non-overlapping geometric Purdue gold & charcoal composition bars (28mm..36mm)
    abox(s_center - w * 0.36, s_center - w * 0.02, z_center - h * 0.30, z_center + h * 0.28, 0.028, 0.036, accent_mat)
    abox(s_center + w * 0.02, s_center + w * 0.36, z_center - h * 0.24, z_center + h * 0.20, 0.028, 0.036, "SM_AccentWall")


def add_bookcase(g: MeshGroup, u0: float, u1: float, v0: float, v1: float, z0: float, h: float = 1.85):
    g.add_box(u0, u1, v0, v1, z0, z0 + 0.08, "SM_Walnut")
    g.add_box(u0, u1, v0, v1, z0 + h - 0.04, z0 + h, "SM_Walnut")
    # Sides & back
    if (u1 - u0) >= (v1 - v0):
        g.add_box(u0, u0 + 0.04, v0, v1, z0 + 0.08, z0 + h - 0.04, "SM_Walnut")
        g.add_box(u1 - 0.04, u1, v0, v1, z0 + 0.08, z0 + h - 0.04, "SM_Walnut")
        g.add_box(u0 + 0.04, u1 - 0.04, v1 - 0.03, v1, z0 + 0.08, z0 + h - 0.04, "SM_Walnut")
        for k in range(1, 5):
            zs = z0 + 0.08 + k * ((h - 0.12) / 5.0)
            g.add_box(u0 + 0.04, u1 - 0.04, v0 + 0.02, v1 - 0.03, zs, zs + 0.03, "SM_Walnut")
            # Books on shelf
            bmats = ["SM_BookNavy", "SM_BookGold", "SM_BookBurg"]
            for bi in range(4):
                bx = u0 + 0.12 + bi * ((u1 - u0 - 0.28) / 4.0)
                g.add_box(bx, bx + 0.18, v0 + 0.06, v1 - 0.06, zs + 0.03, zs + 0.25, bmats[(k + bi) % 3])
    else:
        g.add_box(u0, u1, v0, v0 + 0.04, z0 + 0.08, z0 + h - 0.04, "SM_Walnut")
        g.add_box(u0, u1, v1 - 0.04, v1, z0 + 0.08, z0 + h - 0.04, "SM_Walnut")
        g.add_box(u1 - 0.03, u1, v0 + 0.04, v1 - 0.04, z0 + 0.08, z0 + h - 0.04, "SM_Walnut")
        for k in range(1, 5):
            zs = z0 + 0.08 + k * ((h - 0.12) / 5.0)
            g.add_box(u0 + 0.02, u1 - 0.03, v0 + 0.04, v1 - 0.04, zs, zs + 0.03, "SM_Walnut")
            bmats = ["SM_BookNavy", "SM_BookGold", "SM_BookBurg"]
            for bi in range(4):
                by = v0 + 0.12 + bi * ((v1 - v0 - 0.28) / 4.0)
                g.add_box(u0 + 0.06, u1 - 0.06, by, by + 0.18, zs + 0.03, zs + 0.25, bmats[(k + bi) % 3])


def add_restroom_pair(g_int: MeshGroup, g_furn: MeshGroup, g_glass: MeshGroup,
                      u0: float, u1: float, v0: float, v1: float, z_flr: float, z_clg: float, tag: str):
    """Complete architectural ADA commercial restrooms (Men's West & Women's East):
    - Floor-anchored stall pilasters with stainless floor shoes & continuous top headrail
    - Hinged stall doors with chrome slide latches & coat hooks
    - Stainless steel ADA side & rear grab bars on wall flanges
    - Smooth 24-segment sculpted porcelain toilets with commercial chrome flushometers
    - Split quartz vanity counters with recessed undermount porcelain basins, curved gooseneck faucets,
      chrome P-traps, soap dispensers, framed stainless mirrors, paper towel dispenser & waste bin!"""
    um = 0.5 * (u0 + u1)
    add_partition(g_int, g_glass, "V", um, v0 + 0.02, v1 - 0.02, z_flr, z_clg - 0.015, mat="SM_Drywall")
    # Subway tile wainscot along wet wall (proud 18mm -> 0 SAT!)
    g_int.add_box(um - INT_T * 0.5 - 0.018, um - INT_T * 0.5, v0 + 0.15, v1 - 0.15, z_flr, z_flr + 1.45, "SM_SubwayTile")
    g_int.add_box(um + INT_T * 0.5, um + INT_T * 0.5 + 0.018, v0 + 0.15, v1 - 0.15, z_flr, z_flr + 1.45, "SM_SubwayTile")

    def build_stall_side(side: str):
        is_w = (side == "W")
        wall_u = u0 + 0.06 if is_w else u1 - 0.06
        sgn = +1.0 if is_w else -1.0
        front_u = wall_u + sgn * 1.56
        # Floor-anchored pilasters at v = v0+0.08, v0+1.72, v0+3.36 reaching Z = z_flr .. z_flr+2.06 with stainless floor shoes!
        pil_vs = [v0 + 0.10, v0 + 1.72, v0 + 3.36]
        for pv in pil_vs:
            g_furn.add_box(min(front_u - 0.04, front_u + 0.04), max(front_u - 0.04, front_u + 0.04),
                           pv - 0.08, pv + 0.08, z_flr, z_flr + 0.10, "SM_Stainless")
            g_furn.add_box(min(front_u - 0.032, front_u + 0.032), max(front_u - 0.032, front_u + 0.032),
                           pv - 0.07, pv + 0.07, z_flr + 0.10, z_flr + 2.06, "SM_StallPanel")
        # Continuous anodized stainless top headrail bracing all pilasters
        g_furn.add_box(min(front_u - 0.035, front_u + 0.035), max(front_u - 0.035, front_u + 0.035),
                       v0 + 0.04, v0 + 3.44, z_flr + 2.06, z_flr + 2.11, "SM_Stainless")
        # Side dividing panels anchored to wall & pilasters (Z = z_flr+0.28 .. 1.92)
        for dv in (v0 + 1.72, v0 + 3.36):
            g_furn.add_box(min(wall_u, front_u), max(wall_u, front_u), dv - 0.02, dv + 0.02,
                           z_flr + 0.28, z_flr + 1.92, "SM_StallPanel")
        # Hinged stall doors (slightly ajar 12 deg on stall 2, closed w/ latch on stall 1!) + chrome hinges & latches
        for si, (va, vb) in enumerate([(v0 + 0.19, v0 + 1.63), (v0 + 1.81, v0 + 3.27)]):
            dm = 0.5 * (va + vb)
            dw = vb - va
            yaw = (14.0 * sgn) if si == 1 else 0.0
            du_off = (0.08 * sgn) if si == 1 else 0.0
            g_furn.add_rotated_box(front_u + du_off, dm, 0.032, dw - 0.04, z_flr + 0.30, z_flr + 1.88, yaw, "SM_StallPanel")
            # Chrome slide latch & interior coat hook
            g_furn.add_box(front_u + du_off - 0.03, front_u + du_off + 0.03, vb - 0.14, vb - 0.06,
                           z_flr + 1.04, z_flr + 1.09, "SM_Chrome")
            # Smooth 24-segment sculpted porcelain commercial toilet + chrome Sloan flushometer!
            tu = wall_u + sgn * 0.42
            g_furn.add_tapered_cyl_z(tu, dm, 0.13, 0.18, z_flr, z_flr + 0.36, "SM_Porcelain", segs=24)
            g_furn.add_tapered_cyl_z(tu + sgn * 0.04, dm, 0.19, 0.21, z_flr + 0.36, z_flr + 0.43, "SM_Porcelain", segs=24)
            g_furn.add_cyl_z(tu + sgn * 0.04, dm, 0.065, z_flr + 0.43, z_flr + 0.439, "SM_DrainDark", segs=16)  # subtle drain opening
            # Commercial chrome flushometer supply pipe & valve handle
            g_furn.add_cyl_z(wall_u + sgn * 0.14, dm, 0.022, z_flr + 0.42, z_flr + 0.88, "SM_Chrome", segs=12)
            g_furn.add_box(min(wall_u, wall_u + sgn * 0.18), max(wall_u, wall_u + sgn * 0.18),
                           dm - 0.035, dm + 0.035, z_flr + 0.78, z_flr + 0.86, "SM_Chrome")
            # ADA Stainless Steel Grab Bars (side wall + rear wall in accessible stall 0!)
            if si == 0:
                g_furn.add_tilted_rod((wall_u + sgn * 0.12, v0 + 0.07, z_flr + 0.88),
                                      (wall_u + sgn * 1.18, v0 + 0.07, z_flr + 0.88), 0.019, "SM_Chrome", segs=10)
                g_furn.add_tilted_rod((wall_u + sgn * 0.06, dm - 0.45, z_flr + 0.88),
                                      (wall_u + sgn * 0.06, dm + 0.45, z_flr + 0.88), 0.019, "SM_Chrome", segs=10)

        # Quartz Vanity Counter with REAL RECESSED SINK CUTOUTS (split around basins!), curved faucets, P-traps & accessories!
        vu_wall = um - 0.095 if is_w else um + 0.095
        vu_front = um - 0.66 if is_w else um + 0.66
        va_lo, va_hi = min(vu_wall, vu_front), max(vu_wall, vu_front)
        # Counter top split around two recessed basins at v = v0+4.90 & v0+6.00
        g_furn.add_box(va_lo, va_hi, v0 + 4.25, v0 + 6.65, z_flr + 0.66, z_flr + 0.78, "SM_Walnut")  # apron
        g_furn.add_box(va_lo, va_hi, v0 + 4.25, v0 + 6.65, z_flr + 0.78, z_flr + 0.845, "SM_Quartz")
        # Back-splash ledge
        bs_a, bs_b = (um - 0.13, um - 0.095) if is_w else (um + 0.095, um + 0.13)
        g_furn.add_box(bs_a, bs_b, v0 + 4.25, v0 + 6.65, z_flr + 0.845, z_flr + 0.96, "SM_Quartz")
        for sv in (v0 + 4.90, v0 + 6.00):
            su = 0.5 * (va_lo + va_hi)
            # Sculpted crisp white porcelain drop-in basin + small chrome drain strainer (no oversized black disc!)
            g_furn.add_tapered_cyl_z(su, sv, 0.21, 0.22, z_flr + 0.845, z_flr + 0.872, "SM_Porcelain", segs=24)
            g_furn.add_cyl_z(su, sv, 0.032, z_flr + 0.872, z_flr + 0.881, "SM_Chrome", segs=14)
            # Curved chrome gooseneck faucet + spout + soap dispenser
            fu = (um - 0.17) if is_w else (um + 0.17)
            f_tip = (um - 0.30) if is_w else (um + 0.30)
            g_furn.add_cyl_z(fu, sv, 0.016, z_flr + 0.845, z_flr + 1.00, "SM_Chrome", segs=10)
            g_furn.add_tilted_rod((fu, sv, z_flr + 1.00), (f_tip, sv, z_flr + 0.96), 0.012, "SM_Chrome", segs=8)
            # Under-sink chrome P-trap plumbing
            g_furn.add_cyl_z(su, sv, 0.020, z_flr + 0.48, z_flr + 0.66, "SM_Chrome", segs=8)
            g_furn.add_tilted_rod((su, sv, z_flr + 0.48), (vu_wall, sv, z_flr + 0.48), 0.018, "SM_Chrome", segs=8)
        # Beveled Stainless-Framed Vanity Mirror
        ma, mb = (um - 0.125, um - 0.095) if is_w else (um + 0.095, um + 0.125)
        g_furn.add_box(ma, mb, v0 + 4.35, v0 + 6.55, z_flr + 1.06, z_flr + 2.04, "SM_Stainless")
        mm_a, mm_b = (um - 0.132, um - 0.122) if is_w else (um + 0.122, um + 0.132)
        g_furn.add_box(mm_a, mm_b, v0 + 4.40, v0 + 6.50, z_flr + 1.10, z_flr + 2.00, "SM_Mirror")
        # Wall-Mounted Stainless Paper Towel Dispenser + Floor Waste Receptacle
        pa, pb = (um - 0.22, um - 0.095) if is_w else (um + 0.095, um + 0.22)
        g_furn.add_box(pa, pb, v0 + 6.85, v0 + 7.18, z_flr + 1.15, z_flr + 1.62, "SM_Stainless")
        g_furn.add_box(pa, pb, v0 + 6.82, v0 + 7.22, z_flr, z_flr + 0.68, "SM_Stainless")

    build_stall_side("W")
    build_stall_side("E")
    add_troffer(g_furn, f"LT_{tag}_RR_W", 0.5 * (u0 + um), 0.5 * (v0 + v1), z_clg, 1.20, 0.60, 145.0)
    add_troffer(g_furn, f"LT_{tag}_RR_E", 0.5 * (um + u1), 0.5 * (v0 + v1), z_clg, 1.20, 0.60, 145.0)


def add_stairwell(g_int: MeshGroup, g_glass: MeshGroup, u0: float, u1: float, v0: float, v1: float,
                  z_bot: float, z_top: float, glass_rail: bool = True, east_exit: bool = True):
    """Architectural switchback staircase with CONTINUOUS SLOPED CONCRETE/STEEL STRINGERS, SMOOTH SLOPED SOFFITS,
    grounded structural mid-landing columns, CONTINUOUS DIAGONAL GLASS BALUSTRADES & STAINLESS HANDRAILS,
    and SEALED F2 SLAB-TO-CEILING FASCIA (ZERO floating step blocks, ZERO dead-end ledges, ZERO dark plenum voids!).
    When `east_exit=True` (Main Stairwell): BOTH 1F entry AND 2F landing open wide on the EAST side (u=u1)
    directly onto the central N-S corridor!
    """
    z_mid = 0.5 * (z_bot + z_top)
    n_steps = 11
    dz = (z_mid - z_bot) / n_steps
    w_flight = 1.48
    u_a = u0 + 1.40
    u_b = u1 - 1.40
    run = (u_b - u_a) / n_steps
    vs0, vs1 = v0 + 0.30, v0 + 0.30 + w_flight
    vn0, vn1 = vs1 + 0.36, vs1 + 0.36 + w_flight

    if east_exit:
        # Flight 1 (South run): ascends EAST -> WEST (u_b down to u_a) from z_bot to z_mid!
        g_int.add_sloped_beam_u(u_a, u_b, vs0 + 0.01, vs1 - 0.01, z_mid - 0.26, z_mid - 0.04, z_bot + 0.01, z_bot + 0.14, "SM_Concrete")
        g_int.add_sloped_beam_u(u_a, u_b, vs0 - 0.05, vs0, z_mid - 0.28, z_mid + 0.04, z_bot + 0.01, z_bot + 0.28, "SM_BronzeFrame")
        g_int.add_sloped_beam_u(u_a, u_b, vs1, vs1 + 0.05, z_mid - 0.28, z_mid + 0.04, z_bot + 0.01, z_bot + 0.28, "SM_BronzeFrame")
        for i in range(n_steps):
            su1 = u_b - i * run
            su0 = su1 - run
            zt = z_bot + (i + 1) * dz
            g_int.add_box(su0, su1, vs0 + 0.01, vs1 - 0.01, max(z_bot + 0.01, zt - dz), zt - 0.03, "SM_Concrete")
            g_int.add_box(su0, su1, vs0, vs1, zt - 0.03, zt, "SM_Terrazzo")

        # West Intermediate Landing (u0+0.06 .. u_a, grounded on two solid bronze steel columns!)
        g_int.add_box(u0 + 0.06, u_a, vs0 - 0.04, vn1 + 0.04, z_mid - 0.22, z_mid - 0.03, "SM_Concrete")
        g_int.add_box(u0 + 0.06, u_a, vs0 - 0.04, vn1 + 0.04, z_mid - 0.03, z_mid, "SM_Terrazzo")
        for cv in (vs0 + 0.14, vn1 - 0.14):
            g_int.add_box(u_a - 0.18, u_a - 0.04, cv - 0.07, cv + 0.07, z_bot, z_mid - 0.22, "SM_BronzeFrame")

        # Flight 2 (North run): ascends WEST -> EAST (u_a up to u_b) from z_mid to z_top!
        g_int.add_sloped_beam_u(u_a, u_b, vn0 + 0.01, vn1 - 0.01, z_mid - 0.22, z_mid - 0.02, z_top - 0.26, z_top - 0.04, "SM_Concrete")
        g_int.add_sloped_beam_u(u_a, u_b, vn0 - 0.05, vn0, z_mid - 0.24, z_mid + 0.06, z_top - 0.28, z_top + 0.04, "SM_BronzeFrame")
        g_int.add_sloped_beam_u(u_a, u_b, vn1, vn1 + 0.05, z_mid - 0.24, z_mid + 0.06, z_top - 0.28, z_top + 0.04, "SM_BronzeFrame")
        for i in range(n_steps):
            su0 = u_a + i * run
            su1 = su0 + run
            zt = z_mid + (i + 1) * dz
            g_int.add_box(su0, su1, vn0 + 0.01, vn1 - 0.01, zt - dz, zt - 0.03, "SM_Concrete")
            g_int.add_box(su0, su1, vn0, vn1, zt - 0.03, zt, "SM_Terrazzo")

        # Generous 2F East Landing Bridge (u_b .. u1+0.14) + seamless north alignment strip (22.69..23.67, 22.99..vn1+0.08)
        # meeting the solid North Notch West Return drywall wall at u = 23.69!
        v_land_n = vn1 + 0.08
        g_int.add_box(u_b, u1 + 0.14, vs0 - 0.30, v_land_n, z_top - 0.24, z_top - 0.02, "SM_Concrete")
        g_int.add_box(u_b, u1 + 0.14, vs0 - 0.30, v_land_n, z_top - 0.02, z_top, "SM_Terrazzo")
        # Seamless north strip bridging u=22.69..23.67 north of the 2F N-S corridor (v=22.99..v_land_n)
        g_int.add_box(u1 + 0.14, U_MW - WALL_T - 0.02, V_NN - WALL_T - 0.012, v_land_n, z_top - 0.24, z_top - 0.02, "SM_Concrete")
        g_int.add_box(u1 + 0.14, U_MW - WALL_T - 0.02, V_NN - WALL_T - 0.012, v_land_n, z_top - 0.02, z_top, "SM_Terrazzo")

        # Continuous Sloped Glass Balustrades + Continuous Diagonal Stainless Steel Handrails on Standoff Posts!
        rmat = "SM_IntGlass" if glass_rail else "SM_BronzeFrame"
        rg = g_glass if glass_rail else g_int
        # Inner stairwell well railings (Flight 1 north edge & Flight 2 south edge)
        rg.add_sloped_beam_u(u_a, u_b, vs1 + 0.015, vs1 + 0.038, z_mid + 0.04, z_mid + 0.98, z_bot + 0.12, z_bot + 1.02, rmat)
        g_int.add_tilted_rod((u_b, vs1 + 0.026, z_bot + 1.04), (u_a, vs1 + 0.026, z_mid + 1.00), 0.024, "SM_Stainless", segs=12)
        rg.add_sloped_beam_u(u_a, u_b, vn0 - 0.038, vn0 - 0.015, z_mid + 0.04, z_mid + 0.98, z_top + 0.02, z_top + 0.98, rmat)
        g_int.add_tilted_rod((u_a, vn0 - 0.026, z_mid + 1.00), (u_b, vn0 - 0.026, z_top + 1.00), 0.024, "SM_Stainless", segs=12)

        # OUTER NORTH (ATRIUM-FACING) GUARDRAILS — COMPLETE FALL PROTECTION OVERLOOKING 2-STORY NORTH WINDOW ATRIUM!
        # 1. F2 Landing North Atrium Edge (u_b .. East wall at 23.67, v = v_land_n - 0.05)
        u_east_wall = U_MW - WALL_T - 0.02
        vn_rail = v_land_n - 0.05  # 23.30 (aligned directly above vn1 + 0.03!)
        rg.add_box(u_b + 0.02, u_east_wall, vn_rail - 0.012, vn_rail + 0.012, z_top, z_top + 1.02, rmat)
        g_int.add_box(u_b - 0.02, u_east_wall, vn_rail - 0.024, vn_rail + 0.024, z_top + 1.02, z_top + 1.065, "SM_Stainless")
        # 2. Upper Flight (Flight 2) Outer North Diagonal Balustrade & Sloped Stainless Handrail (u_a .. u_b)
        rg.add_sloped_beam_u(u_a, u_b, vn_rail - 0.012, vn_rail + 0.012, z_mid + 0.04, z_mid + 1.02, z_top + 0.02, z_top + 1.02, rmat)
        g_int.add_tilted_rod((u_a, vn_rail, z_mid + 1.042), (u_b, vn_rail, z_top + 1.042), 0.024, "SM_Stainless", segs=12)
        # 3. West Intermediate Landing North Atrium Return Guardrail (west wall u0+0.06 .. u_a)
        rg.add_box(u0 + 0.06, u_a - 0.02, vn_rail - 0.012, vn_rail + 0.012, z_mid, z_mid + 1.02, rmat)
        g_int.add_box(u0 + 0.04, u_a + 0.02, vn_rail - 0.024, vn_rail + 0.024, z_mid + 1.02, z_mid + 1.065, "SM_Stainless")

        # Brushed Stainless Vertical Newel Posts (inner flights + complete outer north atrium run!)
        for pu, pv, pz0, pz1 in [
            (u_b, vs1 + 0.026, z_bot, z_bot + 1.04), (u_a, vs1 + 0.026, z_mid - 0.02, z_mid + 1.00),
            (u_a, vn0 - 0.026, z_mid - 0.02, z_mid + 1.00), (u_b, vn0 - 0.026, z_top - 0.02, z_top + 1.00),
            # North atrium run posts (west wall -> mid-landing -> Flight 2 midpoint -> F2 corner -> F2 mid -> east wall!)
            (u0 + 0.08, vn_rail, z_mid, z_mid + 1.045),
            (u_a, vn_rail, z_mid - 0.02, z_mid + 1.045),
            (0.5 * (u_a + u_b), vn_rail, 0.5 * (z_mid + z_top) - 0.02, 0.5 * (z_mid + z_top) + 1.045),
            (u_b, vn_rail, z_top - 0.02, z_top + 1.045),
            (0.5 * (u_b + u_east_wall), vn_rail, z_top, z_top + 1.045),
            (u_east_wall - 0.03, vn_rail, z_top, z_top + 1.045),
        ]:
            g_int.add_cyl_z(pu, pv, 0.022, pz0, pz1, "SM_Stainless", segs=10)

        # 2F East Landing Opening Guardrail (South side of stairwell opening & West edge of landing at u = u_b)
        rg.add_box(u0 + 0.06, u_b + 0.02, vs0 - 0.28, vs0 - 0.255, z_top, z_top + 1.02, rmat)
        g_int.add_box(u0 + 0.06, u_b + 0.04, vs0 - 0.29, vs0 - 0.245, z_top + 1.02, z_top + 1.065, "SM_Stainless")
        rg.add_box(u_b - 0.025, u_b, vs0 - 0.25, vn0 - 0.02, z_top, z_top + 1.02, rmat)
        g_int.add_box(u_b - 0.035, u_b + 0.01, vs0 - 0.28, vn0 - 0.02, z_top + 1.02, z_top + 1.065, "SM_Stainless")

        # SEALED F2 SLAB-TO-CEILING PLENUM & NORTH ATRIUM WALNUT FASCIAS (stepped 12mm clear of slab/terrazzo -> ZERO SAT!)
        g_int.add_box(u0 + 0.02, u1 + 0.14, vs0 - 0.34, vs0 - 0.29, Z_1_CLG + 0.012, Z_2_FLR - 0.012, "SM_Walnut")
        g_int.add_box(u_b - 0.04, u_b - 0.008, vs0 - 0.28, vn0 - 0.06, z_top - 0.23, z_top - 0.012, "SM_Walnut")
        # Matching warm walnut fascia along ENTIRE North edge of F2 terrazzo landing + West mid-landing!
        g_int.add_box(u_b, u_east_wall, v_land_n, v_land_n + 0.038, z_top - 0.23, z_top - 0.012, "SM_Walnut")
        g_int.add_box(u0 + 0.06, u_a, vn1 + 0.04, vn1 + 0.078, z_mid - 0.21, z_mid - 0.012, "SM_Walnut")
        g_int.add_box(u0 - 0.04, u0 + 0.02, vs0 - 0.34, v1 + 0.06, Z_1_CLG + 0.012, Z_2_FLR - 0.012, "SM_Drywall")
    else:
        # Compact SE Egress Stairwell (enters West at u0, mid-landing East at u1, exits West onto 2F!)
        g_int.add_sloped_beam_u(u_a, u_b, vs0 + 0.01, vs1 - 0.01, z_bot + 0.01, z_bot + 0.14, z_mid - 0.24, z_mid - 0.04, "SM_Concrete")
        for i in range(n_steps):
            su0 = u_a + i * run; su1 = su0 + run; zt = z_bot + (i + 1) * dz
            g_int.add_box(su0, su1, vs0 + 0.01, vs1 - 0.01, max(z_bot + 0.01, zt - dz), zt - 0.03, "SM_Concrete")
            g_int.add_box(su0, su1, vs0, vs1, zt - 0.03, zt, "SM_Terrazzo")
        g_int.add_box(u_b, u1 - 0.06, vs0, vn1, z_mid - 0.20, z_mid - 0.03, "SM_Concrete")
        g_int.add_box(u_b, u1 - 0.06, vs0, vn1, z_mid - 0.03, z_mid, "SM_Terrazzo")
        g_int.add_sloped_beam_u(u_a, u_b, vn0 + 0.01, vn1 - 0.01, z_top - 0.24, z_top - 0.04, z_mid - 0.20, z_mid - 0.02, "SM_Concrete")
        for i in range(n_steps):
            su1 = u_b - i * run; su0 = su1 - run; zt = z_mid + (i + 1) * dz
            g_int.add_box(su0, su1, vn0 + 0.01, vn1 - 0.01, zt - dz, zt - 0.03, "SM_Concrete")
            g_int.add_box(su0, su1, vn0, vn1, zt - 0.03, zt, "SM_Terrazzo")
        g_int.add_box(u0 + 0.06, u_a, vs0, vn1, z_top - 0.22, z_top - 0.02, "SM_Concrete")
        g_int.add_box(u0 + 0.06, u_a, vs0, vn1, z_top - 0.02, z_top, "SM_Terrazzo")
        # Continuous diagonal steel handrails
        g_int.add_tilted_rod((u_a, vs1 + 0.03, z_bot + 1.02), (u_b, vs1 + 0.03, z_mid + 0.98), 0.022, "SM_BronzeFrame", segs=8)
        g_int.add_tilted_rod((u_b, vn0 - 0.03, z_mid + 0.98), (u_a, vn0 - 0.03, z_top + 0.98), 0.022, "SM_BronzeFrame", segs=8)


# ==============================================================================
# 8. COMPLETE 2-FLOOR INTERIOR STRUCTURE, ROOM PROGRAM & FURNISHINGS
# ==============================================================================
def build_interior(g_int: MeshGroup, g_furn: MeshGroup, g_glass: MeshGroup):
    IN = WALL_T + 0.012  # 0.372m inset from exterior walls -> ZERO slab-wall SAT overlaps!

    # Structural slabs decomposed into clean non-overlapping rectangles:
    # Note: on 2F slab & 1F ceiling, leave clean openings for Main Stairwell (15.1..22.5, 19.6..27.1)
    # and SE Egress Stairwell (39.3..43.5, -3.4..3.4)!
    def add_full_floor_slabs(z_sub_bot, z_sub_top, cut_stairs=False):
        rects = [
            # West Wing South & Center (below Main Stairwell v=19.6)
            (U_W + IN,  U_MW - IN,  V_S + IN,   19.60),
            # West Wing NW (west of Main Stairwell u=15.05)
            (U_W + IN,  15.05,      19.60,      V_NW - IN),
            # West Wing Main Stairwell footprint (only solid on 1F!)
            *(([(15.05, U_MW - IN,  19.60,      V_NW - IN)]) if not cut_stairs else []),
            # Central Connector between West & East wings
            (U_MW - IN, U_NN + IN,  V_SN + IN,  V_NN - IN),
            # East Wing Mid-North & South Step 1
            (U_NN + IN, U_SM1 + IN, V_SN + IN,  V_NE - IN),
            (U_SM1 + IN,U_SM2 + IN, V_SM + IN,  V_NE - IN),
            # East Wing North-East (strictly south of V_NE-IN and north of V_EJ-IN!)
            (U_SM2 + IN,U_EN - IN,  V_EJ - IN,  V_NE - IN),
            # East Wing SE above SE Stairwell (v = 3.45 .. V_EJ - IN)
            (U_SM2 + IN,U_ES - IN,  3.45,       V_EJ - IN),
            # East Wing SE west of SE Stairwell (u = U_SM2+IN .. 39.20, v = V_SE+IN .. 3.45)
            (U_SM2 + IN,39.20,      V_SE + IN,  3.45),
            # SE Stairwell footprint (only solid on 1F!)
            *(([(39.20, U_ES - IN,  V_SE + IN,  3.45)]) if not cut_stairs else []),
        ]
        for u0, u1, v0, v1 in rects:
            g_int.add_box(u0, u1, v0, v1, z_sub_bot, z_sub_top, "SM_Concrete")

    # 1F Subfloor (0.00..0.14), 1F ACT Ceiling (3.20..3.32), 2F Subfloor (3.52..3.82), 2F ACT Ceiling (6.84..6.96)
    add_full_floor_slabs(0.00,       Z_1_SUB,    cut_stairs=False)
    add_full_floor_slabs(Z_1_CLG,    Z_1_CLG+0.10, cut_stairs=True)
    add_full_floor_slabs(Z_BELT_B,   Z_2_SUB,    cut_stairs=True)
    add_full_floor_slabs(Z_2_CLG,    Z_2_CLG+0.10, cut_stairs=False)

    # Give ceilings ACT tile finish on underside (10mm below structural ceiling -> ZERO SAT!)
    def add_act_ceilings(z_clg, cut_stairs=False):
        rects = [
            (U_W + IN,  U_MW - IN,  V_S + IN,   19.55),
            (U_W + IN,  15.00,      19.55,      V_NW - IN),
            *(([(15.00, U_MW - IN,  19.55,      V_NW - IN)]) if not cut_stairs else []),
            (U_MW - IN, U_NN + IN,  V_SN + IN,  V_NN - IN),
            (U_NN + IN, U_SM1 + IN, V_SN + IN,  V_NE - IN),
            (U_SM1 + IN,U_SM2 + IN, V_SM + IN,  V_NE - IN),
            (U_SM2 + IN,U_EN - IN,  V_EJ - IN,  V_NE - IN),
            (U_SM2 + IN,U_ES - IN,  3.50,       V_EJ - IN),
            (U_SM2 + IN,39.15,      V_SE + IN,  3.50),
            *(([(39.15, U_ES - IN,  V_SE + IN,  3.50)]) if not cut_stairs else []),
        ]
        for u0, u1, v0, v1 in rects:
            g_int.add_box(u0, u1, v0, v1, z_clg - 0.015, z_clg, "SM_ACTCeiling")

    add_act_ceilings(Z_1_CLG, cut_stairs=True)
    add_act_ceilings(Z_2_CLG, cut_stairs=False)

    # ==========================================================================
    # FLOOR 1 (Z_1_FLR = 0.16 .. Z_1_CLG_INT = 3.185 underside of ACT ceiling!)
    # ==========================================================================
    Z1 = Z_1_FLR
    Z1_C = Z_1_CLG - 0.015  # partitions terminate cleanly against ACT ceiling underside -> 0 SAT!
    # 1F Floor Finish Zones (20mm thick: 0.14..0.16 over subfloor — 100% PAIRWISE DISJOINT -> ZERO Z-fighting!)
    # Lobby & Central Corridors: Terrazzo
    g_int.add_box(U_W + IN,  14.85,      8.35,       19.25,      Z_1_SUB, Z1, "SM_Terrazzo")   # Main Lobby
    g_int.add_box(14.85,     U_EN - IN,  11.95,      15.65,      Z_1_SUB, Z1, "SM_Terrazzo")   # E-W Spine Corridor
    g_int.add_box(U_EN - IN, U_ES - IN,  11.95,      V_EJ - IN,  Z_1_SUB, Z1, "SM_Terrazzo")   # East Corridor End Bay
    g_int.add_box(22.70,     26.95,      V_SN + IN,  11.95,      Z_1_SUB, Z1, "SM_Terrazzo")   # N-S Entry Corridor (South leg)
    g_int.add_box(22.70,     26.95,      15.65,      V_NN - IN,  Z_1_SUB, Z1, "SM_Terrazzo")   # N-S Entry Corridor (North leg)
    g_int.add_box(14.95,     22.70,      19.35,      V_NW - IN,  Z_1_SUB, Z1, "SM_Terrazzo")   # Main Stairwell Floor
    g_int.add_box(14.95,     22.70,      15.65,      19.35,      Z_1_SUB, Z1, "SM_Terrazzo")   # Elevator Lobby
    g_int.add_box(39.25,     U_ES - IN,  V_SE + IN,  3.45,       Z_1_SUB, Z1, "SM_Terrazzo")   # SE Stairwell
    # West Conference Room: Executive Warm Carpet
    g_int.add_box(U_W + IN,  11.35,      V_S + IN,   8.25,       Z_1_SUB, Z1, "SM_CarpetExec")
    # Copy / Supply Room: Office Carpet
    g_int.add_box(11.45,     14.85,      V_S + IN,   8.25,       Z_1_SUB, Z1, "SM_CarpetOffice")
    # Restrooms: Ceramic Bath Floor
    g_int.add_box(14.95,     22.65,      V_S + IN,   8.25,       Z_1_SUB, Z1, "SM_BathFloor")
    # Suite 160 Student Life Marketing (NW) & East Wing Housing Ops / Dining Admin: Office Carpet
    g_int.add_box(U_W + IN,  14.85,      19.35,      V_NW - IN,  Z_1_SUB, Z1, "SM_CarpetOffice")
    g_int.add_box(27.05,     U_EN - IN,  15.75,      V_NE - IN,  Z_1_SUB, Z1, "SM_CarpetOffice")
    g_int.add_box(35.55,     U_ES - IN,  3.55,       11.85,      Z_1_SUB, Z1, "SM_CarpetOffice")
    # Staff Breakroom / Kitchenette (SE-Mid): Commercial Speckled Tile (strictly disjoint!)
    g_int.add_box(27.05,     35.45,      V_SN + IN,  11.85,      Z_1_SUB, Z1, "SM_BreakTile")
    g_int.add_box(30.15,     35.45,      V_SM + IN,  V_SN + IN,  Z_1_SUB, Z1, "SM_BreakTile")
    g_int.add_box(35.45,     39.15,      V_SE + IN,  3.55,       Z_1_SUB, Z1, "SM_BreakTile")
    # Small Corridor Apron outside Restrooms & South Entry
    g_int.add_box(14.95,     22.70,      8.35,       11.95,      Z_1_SUB, Z1, "SM_Terrazzo")

    # --- 1F INTERIOR PARTITIONS (with real door leaves: closed restrooms/stairwells, ajar offices, glazed vestibule!) ---
    # West Conference Room (SW: u=0.37..11.40, v=0.37..8.30)
    add_partition(g_int, g_glass, "U", 8.30, U_W + IN, 11.40, Z1, Z1_C,
                  doors=[(8.60, 10.40, "ajar_neg")], glass_bays=[(2.20, 7.60, Z1 + 0.85, Z1 + 2.40)])
    add_partition(g_int, g_glass, "V", 11.40, V_S + IN, 8.23, Z1, Z1_C)
    # Copy / Supply Room (u=11.40..14.90, v=0.37..8.30)
    add_partition(g_int, g_glass, "U", 8.30, 11.47, 14.90, Z1, Z1_C, doors=[(12.60, 13.70, "ajar_neg")])
    add_partition(g_int, g_glass, "V", 14.90, V_S + IN, 8.23, Z1, Z1_C)
    # Men's & Women's ADA Restrooms (u=14.90..22.65, v=0.37..8.30) — CLOSED architectural wood doors for privacy!
    add_partition(g_int, g_glass, "U", 8.30, 14.97, 22.65, Z1, Z1_C, doors=[(16.20, 17.25, "closed"), (20.15, 21.20, "closed")])
    add_partition(g_int, g_glass, "V", 22.65, V_S + IN, 8.23, Z1, Z1_C)
    # Suite 160 Student Life Marketing (NW: u=0.37..14.90, v=19.30..27.17)
    add_partition(g_int, g_glass, "U", 19.30, U_W + IN, 14.90, Z1, Z1_C,
                  doors=[(8.80, 10.60, "ajar_pos")], glass_bays=[(2.00, 7.80, Z1 + 0.85, Z1 + 2.40), (11.80, 14.20, Z1 + 0.85, Z1 + 2.40)])
    add_partition(g_int, g_glass, "V", 11.40, 19.37, V_NW - IN, Z1, Z1_C, doors=[(20.40, 21.45, "ajar_pos")])
    add_partition(g_int, g_glass, "V", 14.90, 19.37, V_NW - IN, Z1, Z1_C)
    # Elevator Core (u=15.00..18.40, v=15.70..19.25) — facing South into E-W corridor!
    add_partition(g_int, g_glass, "V", 15.00, 15.70, 19.25, Z1, Z1_C)
    add_partition(g_int, g_glass, "V", 18.40, 15.70, 19.25, Z1, Z1_C)
    add_partition(g_int, g_glass, "U", 19.25, 15.07, 18.33, Z1, Z1_C)
    add_partition(g_int, g_glass, "U", 15.70, 15.07, 18.33, Z1, Z1_C, doors=[(16.10, 17.30, "elevator")])
    # Brushed stainless elevator doors + floor indicator
    g_furn.add_box(16.15, 16.71, 15.66, 15.74, Z1, Z1 + 2.12, "SM_Stainless")
    g_furn.add_box(16.73, 17.25, 15.66, 15.74, Z1, Z1 + 2.12, "SM_Stainless")
    g_furn.add_box(17.50, 17.64, 15.60, 15.63, Z1 + 1.05, Z1 + 1.28, "SM_Stainless")
    # Main Lobby Glass Entry Vestibule (u=0.37..2.75, v=11.95..15.65) — Double Glass Interior Vestibule Doors!
    add_partition(g_int, g_glass, "U", 11.95, U_W + IN, 2.75, Z1, Z1_C,
                  glass_bays=[(0.65, 2.55, Z1 + 0.10, Z1 + 2.55)])
    add_partition(g_int, g_glass, "U", 15.65, U_W + IN, 2.75, Z1, Z1_C,
                  glass_bays=[(0.65, 2.55, Z1 + 0.10, Z1 + 2.55)])
    add_partition(g_int, g_glass, "V", 2.75, 12.02, 15.58, Z1, Z1_C, doors=[(12.90, 14.70, "glass_double")])
    # East Wing North (Housing Operations Open Office + 2 Director Offices) — glazing symmetrically aligned w/ South corridor!
    add_partition(g_int, g_glass, "U", 15.70, 27.00, U_EN - IN, Z1, Z1_C,
                  doors=[(28.40, 30.20, "ajar_pos")], glass_bays=[(31.20, 35.00, Z1 + 0.85, Z1 + 2.40), (36.20, 41.40, Z1 + 0.85, Z1 + 2.40)])
    add_partition(g_int, g_glass, "V", 27.00, 15.77, V_NE - IN, Z1, Z1_C, doors=[(18.40, 19.60, "ajar_pos")])
    add_partition(g_int, g_glass, "V", 37.40, 15.77, V_NE - IN, Z1, Z1_C,
                  doors=[(17.40, 18.45, "ajar_pos"), (23.20, 24.25, "ajar_pos")],
                  glass_bays=[(19.00, 20.80, Z1 + 0.85, Z1 + 2.35), (24.80, 26.60, Z1 + 0.85, Z1 + 2.35)])
    add_partition(g_int, g_glass, "U", 21.30, 37.47, U_EN - IN, Z1, Z1_C)
    # East Wing South (Breakroom/Kitchenette + Dining Admin + SE Stairwell)
    add_partition(g_int, g_glass, "U", 11.90, 27.00, U_ES - IN, Z1, Z1_C,
                  doors=[(28.40, 30.20, "ajar_neg"), (37.20, 38.40, "ajar_neg")],
                  glass_bays=[(31.20, 35.00, Z1 + 0.85, Z1 + 2.40)])
    add_partition(g_int, g_glass, "V", 27.00, V_SN + IN, 11.83, Z1, Z1_C)
    add_partition(g_int, g_glass, "V", 35.50, 3.50, 11.83, Z1, Z1_C)
    # SE Egress Stairwell enclosure — CLOSED fire-rated stairwell door!
    add_partition(g_int, g_glass, "V", 39.20, V_SE + IN, 3.50, Z1, Z1_C, doors=[(1.20, 2.30, "closed")])
    add_partition(g_int, g_glass, "U", 3.50, 39.27, U_ES - IN, Z1, Z1_C)

    # --- 1F STAIRWELLS (Main Open-Return Stairwell opening EAST to N-S Corridor + SE Egress Stairwell) ---
    add_stairwell(g_int, g_glass, 15.05, 22.55, 19.65, 27.05, Z1, Z_2_FLR, glass_rail=True, east_exit=True)
    add_stairwell(g_int, g_glass, 39.30, 43.45, -3.35, 3.35,  Z1, Z_2_FLR, glass_rail=False, east_exit=False)

    # --- 1F ROOM FURNISHINGS & ARCHITECTURAL LIGHTING ---
    # 1. 1F MAIN RECEPTION LOBBY & CENTRAL ASSIGNMENTS DESK (u=2.8..14.8, v=8.4..19.2)
    # Walnut Feature Accent Wall behind Reception Counter (u=10.60, v=15.60..19.00)
    g_furn.add_box(10.60, 10.82, 15.40, 19.00, Z1, Z1_C, "SM_Walnut")
    g_furn.add_box(10.58, 10.60, 15.55, 18.85, Z1 + 2.42, Z1 + 2.48, "SM_PurdueGold")
    add_sign_text(g_furn, "UNIVERSITY RESIDENCES", "U", 10.60, 17.20, Z1 + 2.02, char_w=0.115, char_h=0.145,
                  depth=0.022, outward=-1, mat="SM_PurdueGold")
    # Curved/L-Shaped Central Assignments Reception Counter (u=7.2..9.6, v=15.4..18.8)
    g_furn.add_box(7.20, 7.95, 15.40, 18.80, Z1, Z1 + 1.06, "SM_Walnut")
    g_furn.add_box(7.16, 8.02, 15.36, 18.84, Z1 + 1.06, Z1 + 1.12, "SM_Quartz")
    g_furn.add_box(7.16, 7.20, 15.50, 18.70, Z1 + 0.10, Z1 + 0.14, "SM_PurdueGold")  # gold toe-kick trim
    g_furn.add_box(7.95, 9.60, 15.40, 16.05, Z1, Z1 + 0.76, "SM_Walnut")
    g_furn.add_box(7.95, 9.64, 15.36, 16.09, Z1 + 0.76, Z1 + 0.80, "SM_Quartz")
    # 2 Receptionist Stations behind counter (monitors + chairs, clear of return counter!)
    for rv in (16.75, 18.05):
        g_furn.add_box(7.96, 8.55, rv - 0.50, rv + 0.50, Z1 + 0.70, Z1 + 0.74, "SM_Maple")
        g_furn.add_box(8.05, 8.10, rv - 0.24, rv + 0.24, Z1 + 0.86, Z1 + 1.18, "SM_ScreenDark")
        add_office_chair(g_furn, 9.05, rv, Z1, facing="W")
    # Lobby Waiting Lounge (u=3.2..9.8, v=8.9..11.8)
    g_furn.add_box(3.40, 9.40, 8.95, 11.75, Z1, Z1 + 0.012, "SM_CarpetExec")  # 12mm inset area rug -> 0 SAT!
    add_sofa(g_furn, 5.20, 9.45, Z1 + 0.012, 2.25, 0.86, facing="N", mat="SM_SofaCharcoal", pillow_mat="SM_SofaGold")
    add_sofa(g_furn, 8.10, 9.45, Z1 + 0.012, 1.85, 0.86, facing="N", mat="SM_SofaSlate", pillow_mat="SM_SofaGold")
    add_sofa(g_furn, 3.95, 10.95, Z1 + 0.012, 1.15, 0.84, facing="E", mat="SM_SofaGold", pillow_mat="SM_SofaCharcoal")
    # Grounded Lobby Coffee Table
    add_coffee_table(g_furn, 5.30, 7.30, 10.45, 11.20, Z1 + 0.012, h=0.44, top_mat="SM_Walnut")
    # Potted Lobby Plants
    add_potted_plant(g_furn, 3.25, 16.30, Z1, 1.55)
    add_potted_plant(g_furn, 10.10, 9.20, Z1, 1.45)
    add_potted_plant(g_furn, 13.80, 18.60, Z1, 1.35)
    # Lobby Architectural Suspended Pendants & Troffers
    add_troffer(g_furn, "LT_1F_Lobby_1", 5.80, 13.80, Z_1_CLG, 1.80, 0.42, 185.0, pendant=True)
    add_troffer(g_furn, "LT_1F_Lobby_2", 9.60, 13.80, Z_1_CLG, 1.80, 0.42, 185.0, pendant=True)
    add_troffer(g_furn, "LT_1F_Lobby_W", 6.20, 10.30, Z_1_CLG, 1.20, 0.60, 150.0)
    add_troffer(g_furn, "LT_1F_Lobby_R", 8.60, 17.20, Z_1_CLG, 1.20, 0.60, 160.0)
    add_troffer(g_furn, "LT_1F_Vest",    1.55, 13.80, Z_1_CLG, 1.00, 0.50, 110.0)

    # 2. 1F WEST CONFERENCE ROOM (Documented real space! u=0.37..11.35, v=0.37..8.25)
    # Large Walnut Executive Conference Table (u=2.6..8.2, v=3.4..5.2)
    g_furn.add_box(2.60, 8.20, 3.40, 5.20, Z1 + 0.72, Z1 + 0.78, "SM_Walnut")
    g_furn.add_box(3.30, 7.50, 4.18, 4.42, Z1 + 0.78, Z1 + 0.795, "SM_BronzeFrame")  # AV power/data trough
    for pu in (3.60, 5.40, 7.20):
        g_furn.add_box(pu - 0.14, pu + 0.14, 3.85, 4.75, Z1, Z1 + 0.72, "SM_DeskSteel")
    # 12 Conference Chairs (5 North, 5 South, 2 Ends)
    for cu in (3.20, 4.30, 5.40, 6.50, 7.60):
        add_office_chair(g_furn, cu, 2.95, Z1, facing="N", seat_mat="SM_SofaCharcoal")
        add_office_chair(g_furn, cu, 5.65, Z1, facing="S", seat_mat="SM_SofaCharcoal")
    add_office_chair(g_furn, 2.15, 4.30, Z1, facing="E", seat_mat="SM_SofaCharcoal")
    add_office_chair(g_furn, 8.65, 4.30, Z1, facing="W", seat_mat="SM_SofaCharcoal")
    # East Presentation Media Wall (85-inch display + acoustic walnut slats + credenza)
    g_furn.add_box(10.65, 11.28, 1.80, 6.80, Z1, Z1 + 0.80, "SM_Walnut")
    g_furn.add_box(10.63, 11.30, 1.78, 6.82, Z1 + 0.80, Z1 + 0.84, "SM_Quartz")
    g_furn.add_box(11.20, 11.31, 3.05, 5.55, Z1 + 1.15, Z1 + 2.48, "SM_ScreenDark")
    g_furn.add_box(11.18, 11.20, 3.12, 5.48, Z1 + 1.22, Z1 + 2.41, "SM_ScreenUI")
    # Acoustic Wood Slat Accent Panels flanking TV
    for sv in (1.95, 2.20, 2.45, 2.70, 5.90, 6.15, 6.40, 6.65):
        g_furn.add_box(11.24, 11.32, sv, sv + 0.12, Z1 + 0.90, Z_1_CLG - 0.10, "SM_Cedar")
    add_troffer(g_furn, "LT_1F_Conf_1", 3.80, 4.30, Z_1_CLG, 2.00, 0.36, 175.0, pendant=True)
    add_troffer(g_furn, "LT_1F_Conf_2", 7.40, 4.30, Z_1_CLG, 2.00, 0.36, 175.0, pendant=True)

    # 3. 1F COPY / SUPPLY ROOM (u=11.45..14.85, v=0.37..8.25)
    g_furn.add_box(11.60, 12.40, 2.40, 6.40, Z1, Z1 + 0.88, "SM_LaminateWhite")
    g_furn.add_box(11.58, 12.44, 2.38, 6.42, Z1 + 0.88, Z1 + 0.92, "SM_Quartz")
    g_furn.add_box(13.60, 14.55, 3.80, 5.40, Z1, Z1 + 1.05, "SM_DeskSteel")  # Commercial multifunction copier
    add_troffer(g_furn, "LT_1F_Copy", 13.15, 4.30, Z_1_CLG, 1.20, 0.60, 130.0)

    # 4. 1F MEN'S & WOMEN'S ADA RESTROOMS (u=14.95..22.60, v=0.37..8.25)
    add_restroom_pair(g_int, g_furn, g_glass, 14.97, 22.58, V_S + IN, 8.23, Z1, Z_1_CLG, "1F")

    # 5. 1F STUDENT LIFE MARKETING — SUITE 160 (Documented real space! u=0.37..14.85, v=19.35..27.17)
    # 6 Creative Open Workstations with PROPER BACK-TO-BACK ORIENTATION & 1.3m CHAIR AISLES (ALL 6 chairs visible & open knee wells!)
    for wu in (2.30, 4.40, 6.50):
        add_workstation(g_furn, wu, 23.60, Z1, facing="N", divider=True, top_mat="SM_Maple")   # Chairs cleanly on South (v=22.85)!
        add_workstation(g_furn, wu, 24.48, Z1, facing="S", divider=True, top_mat="SM_Maple")   # Chairs cleanly on North (v=25.25)!
    # Collaborative critique table (shifted slightly south at v=20.2..21.3 -> generous aisle to chairs!)
    g_furn.add_box(2.40, 5.40, 20.15, 21.25, Z1 + 0.72, Z1 + 0.76, "SM_LaminateWhite")
    for tu in (2.55, 5.25):
        for tv in (20.27, 21.13):
            g_furn.add_box(tu - 0.03, tu + 0.03, tv - 0.03, tv + 0.03, Z1, Z1 + 0.72, "SM_DeskSteel")
    for cu in (3.10, 4.70):
        add_office_chair(g_furn, cu, 19.75, Z1, facing="N", seat_mat="SM_SofaSlate")
        add_office_chair(g_furn, cu, 21.65, Z1, facing="S", seat_mat="SM_SofaSlate")
    add_potted_plant(g_furn, 10.65, 26.45, Z1, 1.40)
    # Glass whiteboard on East wall of studio (u=11.30)
    g_furn.add_box(11.27, 11.32, 21.80, 25.00, Z1 + 0.95, Z1 + 2.25, "SM_Whiteboard")
    # Marketing Director Office (u=11.50..14.80, v=19.40..27.10)
    add_workstation(g_furn, 13.15, 24.40, Z1, facing="S", w=1.80, d=0.82, divider=False, top_mat="SM_Walnut")
    add_office_chair(g_furn, 12.60, 23.10, Z1, facing="N", seat_mat="SM_SofaGold")
    add_office_chair(g_furn, 13.70, 23.10, Z1, facing="N", seat_mat="SM_SofaGold")
    add_bookcase(g_furn, 14.38, 14.78, 22.20, 25.60, Z1)
    add_troffer(g_furn, "LT_1F_Mkt_1", 3.60, 22.00, Z_1_CLG, 1.20, 0.60, 155.0)
    add_troffer(g_furn, "LT_1F_Mkt_2", 7.80, 22.00, Z_1_CLG, 1.20, 0.60, 155.0)
    add_troffer(g_furn, "LT_1F_Mkt_3", 5.20, 25.40, Z_1_CLG, 1.20, 0.60, 155.0)
    add_troffer(g_furn, "LT_1F_Mkt_D", 13.15, 23.40, Z_1_CLG, 1.20, 0.60, 145.0)

    # 6. 1F HOUSING OPERATIONS OPEN OFFICE & PRIVATE DIRECTOR OFFICES (NE: u=27.05..42.35, v=15.75..27.10)
    for row_v in (19.00, 23.60):
        for wu in (29.20, 31.30, 33.40):
            add_workstation(g_furn, wu, row_v - 0.44, Z1, facing="N", divider=True, top_mat="SM_Maple")
            add_workstation(g_furn, wu, row_v + 0.44, Z1, facing="S", divider=True, top_mat="SM_Maple")
    # 2 East Director Private Offices (u=37.5..42.3, v=15.8..21.2 and 21.4..27.1)
    for ov in (18.50, 24.30):
        add_workstation(g_furn, 39.80, ov, Z1, facing="W", w=1.75, d=0.82, divider=False, top_mat="SM_Walnut")
        add_office_chair(g_furn, 38.65, ov - 0.45, Z1, facing="E", seat_mat="SM_SofaSlate")
        add_office_chair(g_furn, 38.65, ov + 0.45, Z1, facing="E", seat_mat="SM_SofaSlate")
        add_bookcase(g_furn, 37.60, 39.80, ov + 2.25, ov + 2.65, Z1)
    add_troffer(g_furn, "LT_1F_Ops_1", 30.20, 19.00, Z_1_CLG, 1.20, 0.60, 165.0)
    add_troffer(g_furn, "LT_1F_Ops_2", 34.40, 19.00, Z_1_CLG, 1.20, 0.60, 165.0)
    add_troffer(g_furn, "LT_1F_Ops_3", 30.20, 23.80, Z_1_CLG, 1.20, 0.60, 165.0)
    add_troffer(g_furn, "LT_1F_Ops_4", 34.40, 23.80, Z_1_CLG, 1.20, 0.60, 165.0)
    add_troffer(g_furn, "LT_1F_Dir_1", 39.90, 18.50, Z_1_CLG, 1.20, 0.60, 145.0)
    add_troffer(g_furn, "LT_1F_Dir_2", 39.90, 24.30, Z_1_CLG, 1.20, 0.60, 145.0)

    # 7. 1F STAFF BREAKROOM & KITCHENETTE (SE-Mid: u=27.05..35.45, v=1.95..11.80 + step to -1.80)
    # Detailed Commercial Kitchenette along West wall (u=27.10..27.84, v=4.0..9.6):
    # Lower base cabinets with recessed toe-kick, 7 individual cabinet doors + shadow gaps + stainless bar pulls!
    g_furn.add_box(27.10, 27.70, 4.00, 9.60, Z1, Z1 + 0.10, "SM_Baseboard")       # recessed toe-kick
    g_furn.add_box(27.10, 27.78, 4.00, 9.60, Z1 + 0.10, Z1 + 0.88, "SM_Walnut")   # cabinet carcass
    for ci in range(8):
        cv0 = 4.04 + ci * 0.695
        cv1 = cv0 + 0.665
        # Door panel proud 18mm + vertical brushed stainless bar pull!
        g_furn.add_box(27.78, 27.80, cv0, cv1, Z1 + 0.12, Z1 + 0.68, "SM_Walnut")
        g_furn.add_box(27.78, 27.80, cv0, cv1, Z1 + 0.70, Z1 + 0.86, "SM_Walnut")  # top drawer front
        g_furn.add_box(27.80, 27.825, cv0 + 0.06, cv0 + 0.08, Z1 + 0.44, Z1 + 0.62, "SM_Stainless")
        g_furn.add_box(27.80, 27.825, 0.5*(cv0+cv1) - 0.08, 0.5*(cv0+cv1) + 0.08, Z1 + 0.77, Z1 + 0.79, "SM_Stainless")
    # Quartz Countertop SPLIT around Recessed Stainless Sink Basin (v=7.55..8.35)!
    g_furn.add_box(27.08, 27.85, 3.98, 7.55, Z1 + 0.88, Z1 + 0.93, "SM_Quartz")
    g_furn.add_box(27.08, 27.85, 8.35, 9.62, Z1 + 0.88, Z1 + 0.93, "SM_Quartz")
    g_furn.add_box(27.08, 27.24, 7.55, 8.35, Z1 + 0.88, Z1 + 0.93, "SM_Quartz")   # behind sink
    g_furn.add_box(27.72, 27.85, 7.55, 8.35, Z1 + 0.88, Z1 + 0.93, "SM_Quartz")   # in front of sink
    # Recessed Stainless Sink Bowl + dark drain + curved arched gooseneck chrome faucet!
    g_furn.add_box(27.24, 27.72, 7.55, 8.35, Z1 + 0.72, Z1 + 0.75, "SM_Stainless")  # basin floor
    g_furn.add_box(27.24, 27.27, 7.55, 8.35, Z1 + 0.75, Z1 + 0.93, "SM_Stainless")
    g_furn.add_box(27.69, 27.72, 7.55, 8.35, Z1 + 0.75, Z1 + 0.93, "SM_Stainless")
    g_furn.add_box(27.27, 27.69, 7.55, 7.58, Z1 + 0.75, Z1 + 0.93, "SM_Stainless")
    g_furn.add_box(27.27, 27.69, 8.32, 8.35, Z1 + 0.75, Z1 + 0.93, "SM_Stainless")
    g_furn.add_cyl_z(27.48, 7.95, 0.055, Z1 + 0.75, Z1 + 0.76, "SM_DrainDark", segs=12)
    g_furn.add_cyl_z(27.18, 7.95, 0.018, Z1 + 0.93, Z1 + 1.20, "SM_Chrome", segs=10)
    g_furn.add_tilted_rod((27.18, 7.95, Z1 + 1.20), (27.36, 7.95, Z1 + 1.24), 0.013, "SM_Chrome", segs=8)
    g_furn.add_tilted_rod((27.36, 7.95, Z1 + 1.24), (27.44, 7.95, Z1 + 1.14), 0.012, "SM_Chrome", segs=8)
    # Crisp White Subway Tile Backsplash (proud 14mm off wall between counter & upper cabinets!)
    g_furn.add_box(27.08, 27.11, 4.00, 9.60, Z1 + 0.93, Z1 + 1.50, "SM_SubwayTile")
    # Upper Wall Cabinets with 8 distinct door panels & stainless bar pulls!
    g_furn.add_box(27.10, 27.46, 4.00, 9.60, Z1 + 1.50, Z1 + 2.30, "SM_Walnut")
    for ci in range(8):
        cv0 = 4.04 + ci * 0.695
        cv1 = cv0 + 0.665
        g_furn.add_box(27.46, 27.48, cv0, cv1, Z1 + 1.52, Z1 + 2.28, "SM_Walnut")
        g_furn.add_box(27.48, 27.505, cv0 + 0.06, cv0 + 0.08, Z1 + 1.58, Z1 + 1.76, "SM_Stainless")
    # Detailed Commercial Stainless Steel French-Door Refrigerator (split doors, handles, dispenser!)
    g_furn.add_box(27.12, 27.94, 9.75, 10.65, Z1, Z1 + 1.88, "SM_DeskSteel")        # carcass
    g_furn.add_box(27.94, 27.98, 9.76, 10.19, Z1 + 0.68, Z1 + 1.86, "SM_Stainless") # left French door
    g_furn.add_box(27.94, 27.98, 10.21, 10.64, Z1 + 0.68, Z1 + 1.86, "SM_Stainless")# right French door
    g_furn.add_box(27.94, 27.98, 9.76, 10.64, Z1 + 0.04, Z1 + 0.65, "SM_Stainless") # bottom freezer drawer
    g_furn.add_box(27.98, 28.02, 10.13, 10.155, Z1 + 0.85, Z1 + 1.60, "SM_Chrome")  # vertical handles
    g_furn.add_box(27.98, 28.02, 10.245, 10.27, Z1 + 0.85, Z1 + 1.60, "SM_Chrome")
    g_furn.add_box(27.98, 28.02, 9.88, 10.52, Z1 + 0.56, Z1 + 0.59, "SM_Chrome")    # freezer handle
    g_furn.add_box(27.98, 28.00, 9.86, 10.06, Z1 + 1.12, Z1 + 1.44, "SM_ScreenDark")# water/ice dispenser
    # Detailed Stainless & Black-Glass Commercial Microwave (viewing window, keypad, handle!)
    g_furn.add_box(27.18, 27.68, 6.10, 6.82, Z1 + 0.93, Z1 + 1.30, "SM_Stainless")
    g_furn.add_box(27.68, 27.70, 6.13, 6.64, Z1 + 0.96, Z1 + 1.27, "SM_ScreenDark") # glossy black glass door
    g_furn.add_box(27.68, 27.70, 6.66, 6.80, Z1 + 0.96, Z1 + 1.27, "SM_DeskSteel")  # digital keypad panel
    g_furn.add_box(27.70, 27.73, 6.59, 6.615, Z1 + 1.00, Z1 + 1.23, "SM_Chrome")    # pull handle
    # Commercial Drip Coffee Brewer Station (v=4.70..5.25)
    g_furn.add_box(27.20, 27.56, 4.75, 5.18, Z1 + 0.93, Z1 + 1.42, "SM_DeskSteel")
    g_furn.add_cyl_z(27.46, 4.96, 0.085, Z1 + 0.96, Z1 + 1.18, "SM_ScreenDark", segs=14)  # coffee carafe
    # 4 Cafe Dining Tables + 16 Chairs
    for tu in (30.20, 33.20):
        for tv in (4.60, 8.60):
            g_furn.add_box(tu - 0.65, tu + 0.65, tv - 0.65, tv + 0.65, Z1 + 0.72, Z1 + 0.76, "SM_Maple")
            g_furn.add_cyl_z(tu, tv, 0.05, Z1, Z1 + 0.72, "SM_DeskSteel", segs=10)
            g_furn.add_cyl_z(tu, tv, 0.28, Z1, Z1 + 0.03, "SM_DeskSteel", segs=12)
            add_office_chair(g_furn, tu - 0.92, tv, Z1, facing="E", seat_mat="SM_SofaGold")
            add_office_chair(g_furn, tu + 0.92, tv, Z1, facing="W", seat_mat="SM_SofaGold")
            add_office_chair(g_furn, tu, tv - 0.92, Z1, facing="N", seat_mat="SM_SofaCharcoal")
            add_office_chair(g_furn, tu, tv + 0.92, Z1, facing="S", seat_mat="SM_SofaCharcoal")
    # South Window Lounge Nook inside Breakroom (v=-1.2..1.5)
    add_sofa(g_furn, 32.10, 0.20, Z1, 2.20, 0.84, facing="N", mat="SM_SofaSlate", pillow_mat="SM_SofaGold")
    add_troffer(g_furn, "LT_1F_Brk_1", 30.20, 8.60, Z_1_CLG, 1.40, 0.42, 165.0, pendant=True)
    add_troffer(g_furn, "LT_1F_Brk_2", 33.20, 4.60, Z_1_CLG, 1.40, 0.42, 165.0, pendant=True)
    add_troffer(g_furn, "LT_1F_Brk_S", 32.10, 0.50, Z_1_CLG, 1.20, 0.60, 140.0)

    # 8. 1F DINING & CULINARY ADMIN SUITE (SE: u=35.55..43.50, v=3.60..11.80)
    add_workstation(g_furn, 37.60, 8.80, Z1, facing="E", w=1.70, d=0.80, divider=False, top_mat="SM_Walnut")
    add_workstation(g_furn, 37.60, 6.20, Z1, facing="E", w=1.70, d=0.80, divider=False, top_mat="SM_Walnut")
    # Menu Planning / Culinary Meeting Table
    g_furn.add_box(40.20, 41.80, 5.40, 9.40, Z1 + 0.72, Z1 + 0.76, "SM_Maple")
    for tu in (40.38, 41.62):
        for tv in (5.60, 9.20):
            g_furn.add_box(tu - 0.03, tu + 0.03, tv - 0.03, tv + 0.03, Z1, Z1 + 0.72, "SM_DeskSteel")
    for cv in (6.40, 7.40, 8.40):
        add_office_chair(g_furn, 39.75, cv, Z1, facing="E", seat_mat="SM_SofaSlate")
        add_office_chair(g_furn, 42.25, cv, Z1, facing="W", seat_mat="SM_SofaSlate")
    add_troffer(g_furn, "LT_1F_Din_1", 39.50, 7.60, Z_1_CLG, 1.20, 0.60, 165.0)

    # 9. 1F CORRIDOR, NORTH FOYER & STAIRWELL LIGHTING
    for idx, cu in enumerate([16.80, 21.40, 25.00, 30.80, 36.20, 40.80]):
        add_troffer(g_furn, f"LT_1F_Corr_{idx}", cu, 13.80, Z_1_CLG, 1.20, 0.60, 130.0)
    add_troffer(g_furn, "LT_1F_NorthFoyer", 24.90, 19.60, Z_1_CLG, 1.20, 0.60, 150.0)
    add_troffer(g_furn, "LT_1F_SouthEntry", 25.00, 5.20,  Z_1_CLG, 1.20, 0.60, 140.0)
    add_troffer(g_furn, "LT_1F_RRHall",     18.80, 10.10, Z_1_CLG, 1.20, 0.60, 120.0)

    # ==========================================================================
    # FLOOR 2 (Z_2_FLR = 3.84 .. Z_2_CLG_INT = 6.825 underside of ACT ceiling!)
    # ==========================================================================
    Z2 = Z_2_FLR
    Z2_C = Z_2_CLG - 0.015  # partitions terminate cleanly against ACT ceiling underside -> 0 SAT!
    # 2F Floor Finish Zones (20mm thick: 3.82..3.84 over subfloor — 100% PAIRWISE DISJOINT -> ZERO Z-fighting!)
    # Central Corridors & Elevator Lobby: Terrazzo
    g_int.add_box(U_W + IN,  U_EN - IN,  11.95,      15.65,      Z_2_SUB, Z2, "SM_Terrazzo")   # 2F E-W Spine + Gallery
    g_int.add_box(U_EN - IN, U_ES - IN,  11.95,      V_EJ - IN,  Z_2_SUB, Z2, "SM_Terrazzo")   # 2F East Corridor End Bay
    g_int.add_box(22.70,     26.95,      V_SN + IN,  11.95,      Z_2_SUB, Z2, "SM_Terrazzo")   # 2F N-S Cross Hall (South leg)
    g_int.add_box(22.70,     26.95,      15.65,      V_NN - IN,  Z_2_SUB, Z2, "SM_Terrazzo")   # 2F N-S Cross Hall (North leg)
    g_int.add_box(14.95,     22.70,      15.65,      19.35,      Z_2_SUB, Z2, "SM_Terrazzo")   # 2F Elevator Lobby
    g_int.add_box(14.95,     22.70,      8.35,       11.95,      Z_2_SUB, Z2, "SM_Terrazzo")   # 2F Restroom Hall
    # 2F Executive Boardroom (SW) & Executive Reception Lounge: Executive Carpet
    g_int.add_box(U_W + IN,  11.35,      V_S + IN,   8.25,       Z_2_SUB, Z2, "SM_CarpetExec")
    g_int.add_box(U_W + IN,  14.85,      8.35,       11.90,      Z_2_SUB, Z2, "SM_CarpetExec")
    # 2F Executive Offices (NW) & Admin Workroom: Executive / Office Carpet
    g_int.add_box(U_W + IN,  14.85,      15.75,      V_NW - IN,  Z_2_SUB, Z2, "SM_CarpetExec")
    g_int.add_box(11.45,     14.85,      V_S + IN,   8.25,       Z_2_SUB, Z2, "SM_CarpetOffice")
    # 2F Restrooms: Ceramic Bath Floor
    g_int.add_box(14.95,     22.65,      V_S + IN,   8.25,       Z_2_SUB, Z2, "SM_BathFloor")
    # 2F East Wing (ResLife Open Office + Training & Seminar Room): Office Carpet
    g_int.add_box(27.05,     U_EN - IN,  15.75,      V_NE - IN,  Z_2_SUB, Z2, "SM_CarpetOffice")
    g_int.add_box(27.05,     U_ES - IN,  3.55,       11.85,      Z_2_SUB, Z2, "SM_CarpetOffice")
    g_int.add_box(27.05,     39.15,      V_SN + IN,  3.55,       Z_2_SUB, Z2, "SM_CarpetOffice")
    g_int.add_box(30.15,     39.15,      V_SM + IN,  V_SN + IN,  Z_2_SUB, Z2, "SM_CarpetOffice")
    g_int.add_box(34.80,     39.15,      V_SE + IN,  V_SM + IN,  Z_2_SUB, Z2, "SM_CarpetOffice")

    # --- 2F INTERIOR PARTITIONS (with real door leaves & symmetrically aligned corridor glazing!) ---
    # 2F Executive Boardroom (SW: u=0.37..11.40, v=0.37..8.30)
    add_partition(g_int, g_glass, "U", 8.30, U_W + IN, 11.40, Z2, Z2_C,
                  doors=[(8.60, 10.40, "ajar_neg")], glass_bays=[(2.20, 7.60, Z2 + 0.85, Z2 + 2.40)])
    add_partition(g_int, g_glass, "V", 11.40, V_S + IN, 8.23, Z2, Z2_C)
    # 2F Project Huddle & Resource Room (u=11.40..14.90, v=0.37..8.30) & Stacked Restrooms (CLOSED doors!)
    add_partition(g_int, g_glass, "U", 8.30, 11.47, 14.90, Z2, Z2_C, doors=[(12.60, 13.70, "ajar_neg")])
    add_partition(g_int, g_glass, "V", 14.90, V_S + IN, 8.23, Z2, Z2_C)
    add_partition(g_int, g_glass, "U", 8.30, 14.97, 22.65, Z2, Z2_C, doors=[(16.20, 17.25, "closed"), (20.15, 21.20, "closed")])
    add_partition(g_int, g_glass, "V", 22.65, V_S + IN, 8.23, Z2, Z2_C)
    # 2F Executive Offices Suite (NW: 4 Executive Offices along West & North windows!)
    add_partition(g_int, g_glass, "U", 15.70, U_W + IN, 14.90, Z2, Z2_C,
                  doors=[(3.60, 4.65, "ajar_pos"), (8.60, 9.65, "ajar_pos"), (12.40, 13.45, "ajar_pos")],
                  glass_bays=[(1.60, 3.20, Z2 + 0.85, Z2 + 2.35), (6.00, 8.20, Z2 + 0.85, Z2 + 2.35)])
    add_partition(g_int, g_glass, "V", 5.80, 15.77, V_NW - IN, Z2, Z2_C)
    add_partition(g_int, g_glass, "V", 11.40, 15.77, V_NW - IN, Z2, Z2_C)
    add_partition(g_int, g_glass, "V", 14.90, 15.77, V_NW - IN, Z2, Z2_C)
    add_partition(g_int, g_glass, "U", 23.40, U_W + IN, 5.73, Z2, Z2_C, doors=[(4.40, 5.45, "ajar_pos")])
    # 2F Elevator Core (stacked over 1F)
    add_partition(g_int, g_glass, "V", 15.00, 15.70, 19.25, Z2, Z2_C)
    add_partition(g_int, g_glass, "V", 18.40, 15.70, 19.25, Z2, Z2_C)
    add_partition(g_int, g_glass, "U", 19.25, 15.07, 18.33, Z2, Z2_C)
    add_partition(g_int, g_glass, "U", 15.70, 15.07, 18.33, Z2, Z2_C, doors=[(16.10, 17.30, "elevator")])
    g_furn.add_box(16.15, 16.71, 15.66, 15.74, Z2, Z2 + 2.12, "SM_Stainless")
    g_furn.add_box(16.73, 17.25, 15.66, 15.74, Z2, Z2 + 2.12, "SM_Stainless")
    # 2F East Wing North (ResLife Open Office + 2 Manager Offices) — glazing symmetrically aligned w/ Training Room!
    add_partition(g_int, g_glass, "U", 15.70, 27.00, U_EN - IN, Z2, Z2_C,
                  doors=[(28.40, 30.20, "ajar_pos")], glass_bays=[(31.20, 36.20, Z2 + 0.85, Z2 + 2.40), (37.20, 41.40, Z2 + 0.85, Z2 + 2.40)])
    add_partition(g_int, g_glass, "V", 27.00, 15.77, V_NE - IN, Z2, Z2_C, doors=[(18.40, 19.60, "ajar_pos")])
    add_partition(g_int, g_glass, "V", 37.40, 15.77, V_NE - IN, Z2, Z2_C,
                  doors=[(17.40, 18.45, "ajar_pos"), (23.20, 24.25, "ajar_pos")],
                  glass_bays=[(19.00, 20.80, Z2 + 0.85, Z2 + 2.35)])
    add_partition(g_int, g_glass, "U", 21.30, 37.47, U_EN - IN, Z2, Z2_C)
    # 2F East Wing South (Large Training & Seminar Room + CLOSED SE Stairwell door)
    add_partition(g_int, g_glass, "U", 11.90, 27.00, U_ES - IN, Z2, Z2_C,
                  doors=[(28.40, 30.20, "ajar_neg"), (37.20, 38.40, "ajar_neg")],
                  glass_bays=[(31.20, 36.20, Z2 + 0.85, Z2 + 2.40)])
    add_partition(g_int, g_glass, "V", 27.00, V_SN + IN, 11.83, Z2, Z2_C)
    add_partition(g_int, g_glass, "V", 39.20, V_SE + IN, 3.50, Z2, Z2_C, doors=[(1.20, 2.30, "closed")])
    add_partition(g_int, g_glass, "U", 3.50, 39.27, U_ES - IN, Z2, Z2_C)

    # --- 2F ROOM FURNISHINGS & ARCHITECTURAL LIGHTING ---
    # 1. 2F EXECUTIVE BOARDROOM (SW: u=0.37..11.35, v=0.37..8.25)
    g_furn.add_box(2.50, 8.30, 3.35, 5.25, Z2 + 0.72, Z2 + 0.78, "SM_Walnut")
    for pu in (3.50, 5.40, 7.30):
        g_furn.add_box(pu - 0.16, pu + 0.16, 3.85, 4.75, Z2, Z2 + 0.72, "SM_Walnut")
    for cu in (3.20, 4.30, 5.40, 6.50, 7.60):
        add_office_chair(g_furn, cu, 2.90, Z2, facing="N", seat_mat="SM_SofaGold")
        add_office_chair(g_furn, cu, 5.70, Z2, facing="S", seat_mat="SM_SofaGold")
    add_office_chair(g_furn, 2.05, 4.30, Z2, facing="E", seat_mat="SM_SofaGold")
    add_office_chair(g_furn, 8.75, 4.30, Z2, facing="W", seat_mat="SM_SofaGold")
    g_furn.add_box(10.65, 11.28, 1.80, 6.80, Z2, Z2 + 0.80, "SM_Walnut")
    g_furn.add_box(11.20, 11.31, 3.05, 5.55, Z2 + 1.15, Z2 + 2.48, "SM_ScreenDark")
    g_furn.add_box(11.18, 11.20, 3.12, 5.48, Z2 + 1.22, Z2 + 2.41, "SM_ScreenUI")
    add_troffer(g_furn, "LT_2F_Board_1", 3.80, 4.30, Z_2_CLG, 2.00, 0.36, 175.0, pendant=True)
    add_troffer(g_furn, "LT_2F_Board_2", 7.40, 4.30, Z_2_CLG, 2.00, 0.36, 175.0, pendant=True)

    # 2. 2F EXECUTIVE RECEPTION & GALLERY LANDING (West: u=1.4..14.0, v=8.6..15.4) — GROUNDED COFFEE TABLE!
    add_sofa(g_furn, 4.20, 9.50, Z2, 2.20, 0.84, facing="N", mat="SM_SofaCharcoal", pillow_mat="SM_SofaGold")
    add_sofa(g_furn, 7.60, 9.50, Z2, 1.90, 0.84, facing="N", mat="SM_SofaSlate", pillow_mat="SM_SofaGold")
    add_coffee_table(g_furn, 4.80, 6.80, 10.50, 11.20, Z2, h=0.44, top_mat="SM_Walnut")
    add_potted_plant(g_furn, 1.60, 9.20, Z2, 1.45)
    add_potted_plant(g_furn, 1.60, 15.00, Z2, 1.35)
    add_troffer(g_furn, "LT_2F_ExecRec", 6.20, 10.30, Z_2_CLG, 1.40, 0.45, 160.0, pendant=True)
    add_troffer(g_furn, "LT_2F_Gallery", 4.60, 13.80, Z_2_CLG, 1.40, 0.45, 155.0, pendant=True)

    # 2B. 2F PROJECT HUDDLE & RESOURCE ROOM (South-Center: u=11.45..14.85, v=0.37..8.25 — fully furnished!)
    g_furn.add_box(12.50, 13.80, 2.80, 5.80, Z2 + 0.72, Z2 + 0.76, "SM_Walnut")
    for tu in (12.68, 13.62):
        for tv in (2.98, 5.62):
            g_furn.add_box(tu - 0.03, tu + 0.03, tv - 0.03, tv + 0.03, Z2, Z2 + 0.72, "SM_DeskSteel")
    for cv in (3.55, 4.30, 5.05):
        add_office_chair(g_furn, 12.05, cv, Z2, facing="E", seat_mat="SM_SofaSlate")
        add_office_chair(g_furn, 14.25, cv, Z2, facing="W", seat_mat="SM_SofaSlate")
    g_furn.add_box(11.48, 11.53, 2.60, 5.80, Z2 + 1.00, Z2 + 2.25, "SM_Whiteboard")
    g_furn.add_box(14.20, 14.78, 1.40, 2.45, Z2, Z2 + 0.80, "SM_Walnut")
    g_furn.add_box(14.18, 14.80, 1.38, 2.47, Z2 + 0.80, Z2 + 0.84, "SM_Quartz")
    add_bookcase(g_furn, 14.36, 14.76, 5.85, 7.60, Z2)
    add_potted_plant(g_furn, 11.95, 1.15, Z2, 1.30)

    # 3. 2F EXECUTIVE OFFICES (4 richly furnished VP / AVP suites in NW Wing!)
    # Office 1 (SW-NW: u=0.37..5.73, v=15.77..23.33)
    add_workstation(g_furn, 2.85, 19.60, Z2, facing="E", w=1.85, d=0.84, divider=False, top_mat="SM_Walnut")
    add_office_chair(g_furn, 4.15, 19.05, Z2, facing="W", seat_mat="SM_SofaGold")
    add_office_chair(g_furn, 4.15, 20.15, Z2, facing="W", seat_mat="SM_SofaGold")
    add_bookcase(g_furn, 5.28, 5.68, 17.20, 20.60, Z2)
    add_sofa(g_furn, 2.95, 16.55, Z2, 1.75, 0.80, facing="N", mat="SM_SofaSlate", pillow_mat="SM_SofaGold")
    add_wall_art(g_furn, "U", 23.32, 3.00, Z2 + 1.65, 1.50, 0.95, -1, "SM_PurdueGold")
    add_potted_plant(g_furn, 5.15, 22.65, Z2, 1.35)

    # Office 2 (NW Corner: u=0.37..5.73, v=23.47..27.17)
    add_workstation(g_furn, 2.95, 25.40, Z2, facing="S", w=1.80, d=0.82, divider=False, top_mat="SM_Walnut")
    add_office_chair(g_furn, 2.35, 24.30, Z2, facing="N", seat_mat="SM_SofaSlate")
    add_office_chair(g_furn, 3.55, 24.30, Z2, facing="N", seat_mat="SM_SofaSlate")
    add_bookcase(g_furn, 5.28, 5.68, 24.00, 26.80, Z2)
    add_potted_plant(g_furn, 1.05, 24.20, Z2, 1.30)

    # Office 3 (Center-North Executive: u=5.87..11.33, v=15.77..27.17)
    add_workstation(g_furn, 8.60, 23.20, Z2, facing="S", w=1.90, d=0.86, divider=False, top_mat="SM_Walnut")
    add_office_chair(g_furn, 7.95, 21.85, Z2, facing="N", seat_mat="SM_SofaGold")
    add_office_chair(g_furn, 9.25, 21.85, Z2, facing="N", seat_mat="SM_SofaGold")
    add_sofa(g_furn, 8.60, 17.50, Z2, 2.00, 0.82, facing="N", mat="SM_SofaCharcoal", pillow_mat="SM_SofaGold")
    add_coffee_table(g_furn, 7.80, 9.40, 18.40, 19.05, Z2, h=0.44, top_mat="SM_Walnut")
    add_bookcase(g_furn, 10.88, 11.28, 21.60, 25.40, Z2)
    g_furn.add_box(5.96, 6.52, 21.60, 25.00, Z2, Z2 + 0.78, "SM_Walnut")
    add_wall_art(g_furn, "V", 5.88, 23.30, Z2 + 1.65, 1.60, 0.95, +1, "SM_SofaSlate")
    add_potted_plant(g_furn, 6.45, 26.40, Z2, 1.40)

    # Office 4 (East-North Executive: u=11.47..14.83, v=15.77..27.17)
    add_workstation(g_furn, 13.15, 23.20, Z2, facing="S", w=1.80, d=0.82, divider=False, top_mat="SM_Walnut")
    add_office_chair(g_furn, 12.60, 21.90, Z2, facing="N", seat_mat="SM_SofaGold")
    add_office_chair(g_furn, 13.70, 21.90, Z2, facing="N", seat_mat="SM_SofaGold")
    add_bookcase(g_furn, 14.38, 14.78, 20.60, 24.40, Z2)
    add_wall_art(g_furn, "V", 11.48, 20.20, Z2 + 1.65, 1.45, 0.90, +1, "SM_PurdueGold")
    add_potted_plant(g_furn, 12.00, 26.40, Z2, 1.35)

    add_troffer(g_furn, "LT_2F_ExOff_1", 3.10, 19.20, Z_2_CLG, 1.20, 0.60, 155.0)
    add_troffer(g_furn, "LT_2F_ExOff_2", 3.10, 25.30, Z_2_CLG, 1.20, 0.60, 145.0)
    add_troffer(g_furn, "LT_2F_ExOff_3", 8.60, 21.80, Z_2_CLG, 1.20, 0.60, 165.0)
    add_troffer(g_furn, "LT_2F_ExOff_4", 13.15, 21.80, Z_2_CLG, 1.20, 0.60, 155.0)

    # 4. 2F RESTROOMS (stacked over 1F!) & 2F NORTH HUDDLE LOUNGE (GROUNDED COFFEE TABLE!)
    add_restroom_pair(g_int, g_furn, g_glass, 14.97, 22.58, V_S + IN, 8.23, Z2, Z_2_CLG, "2F")
    add_sofa(g_furn, 24.90, 21.40, Z2, 2.00, 0.84, facing="S", mat="SM_SofaGold", pillow_mat="SM_SofaCharcoal")
    add_coffee_table(g_furn, 24.30, 25.50, 19.90, 20.60, Z2, h=0.44, top_mat="SM_Walnut")
    add_troffer(g_furn, "LT_2F_Huddle",  24.90, 19.60, Z_2_CLG, 1.20, 0.60, 150.0)
    add_troffer(g_furn, "LT_2F_MainStr", 18.80, 23.40, Z_2_CLG, 1.40, 0.60, 180.0)  # Lights main stairwell shaft!

    # 5. 2F RESIDENTIAL LIFE OPEN OFFICE & MANAGER OFFICES (NE: u=27.05..42.35, v=15.75..27.10)
    for row_v in (19.00, 23.60):
        for wu in (29.20, 31.30, 33.40):
            add_workstation(g_furn, wu, row_v - 0.44, Z2, facing="N", divider=True, top_mat="SM_Maple")
            add_workstation(g_furn, wu, row_v + 0.44, Z2, facing="S", divider=True, top_mat="SM_Maple")
    for ov in (18.50, 24.30):
        add_workstation(g_furn, 39.80, ov, Z2, facing="W", w=1.75, d=0.82, divider=False, top_mat="SM_Walnut")
        add_office_chair(g_furn, 38.65, ov, Z2, facing="E", seat_mat="SM_SofaSlate")
    add_troffer(g_furn, "LT_2F_Res_1", 30.20, 19.00, Z_2_CLG, 1.20, 0.60, 165.0)
    add_troffer(g_furn, "LT_2F_Res_2", 34.40, 19.00, Z_2_CLG, 1.20, 0.60, 165.0)
    add_troffer(g_furn, "LT_2F_Res_3", 30.20, 23.80, Z_2_CLG, 1.20, 0.60, 165.0)
    add_troffer(g_furn, "LT_2F_Res_4", 34.40, 23.80, Z_2_CLG, 1.20, 0.60, 165.0)
    add_troffer(g_furn, "LT_2F_Mgr_1", 39.90, 18.50, Z_2_CLG, 1.20, 0.60, 145.0)
    add_troffer(g_furn, "LT_2F_Mgr_2", 39.90, 24.30, Z_2_CLG, 1.20, 0.60, 145.0)

    # 6. 2F STAFF TRAINING & SEMINAR ROOM (SE: u=27.05..43.50, v=3.60..11.80)
    # Instructor Podium & Large Projection Screen on West wall (u=27.20)
    g_furn.add_box(27.10, 27.16, 5.20, 9.60, Z2 + 1.05, Z2 + 2.65, "SM_Whiteboard")
    g_furn.add_box(28.30, 29.00, 6.80, 7.60, Z2, Z2 + 1.12, "SM_Walnut")  # Podium
    # 3 Classroom Rows of Training Tables facing West (u=31.4, 34.4, 37.4)
    for tu in (31.40, 34.40, 37.40):
        for tv in (5.60, 9.20):
            g_furn.add_box(tu - 0.36, tu + 0.36, tv - 1.35, tv + 1.35, Z2 + 0.72, Z2 + 0.76, "SM_LaminateWhite")
            g_furn.add_box(tu - 0.30, tu + 0.30, tv - 1.28, tv - 1.22, Z2, Z2 + 0.72, "SM_DeskSteel")
            g_furn.add_box(tu - 0.30, tu + 0.30, tv + 1.22, tv + 1.28, Z2, Z2 + 0.72, "SM_DeskSteel")
            for cv in (tv - 0.85, tv, tv + 0.85):
                add_office_chair(g_furn, tu + 0.66, cv, Z2, facing="W", seat_mat="SM_ChairMesh")
    # Compact Coffee / Refreshment Credenza on South Bay (v=-1.2..0.2)
    g_furn.add_box(31.00, 34.20, 0.20, 0.90, Z2, Z2 + 0.86, "SM_Walnut")
    g_furn.add_box(30.98, 34.22, 0.18, 0.92, Z2 + 0.86, Z2 + 0.90, "SM_Quartz")
    add_troffer(g_furn, "LT_2F_Trn_1", 31.40, 7.40, Z_2_CLG, 1.20, 0.60, 170.0)
    add_troffer(g_furn, "LT_2F_Trn_2", 36.20, 7.40, Z_2_CLG, 1.20, 0.60, 170.0)
    add_troffer(g_furn, "LT_2F_Trn_3", 40.60, 7.40, Z_2_CLG, 1.20, 0.60, 155.0)
    add_troffer(g_furn, "LT_2F_Trn_S", 33.40, 1.60, Z_2_CLG, 1.20, 0.60, 145.0)
    add_troffer(g_furn, "LT_2F_SE_St", 41.30, 0.10, Z_2_CLG, 1.00, 0.50, 125.0)

    # 7. 2F CORRIDOR LIGHTING
    for idx, cu in enumerate([10.50, 16.80, 21.40, 25.00, 30.80, 36.20, 40.80]):
        add_troffer(g_furn, f"LT_2F_Corr_{idx}", cu, 13.80, Z_2_CLG, 1.20, 0.60, 130.0)
    add_troffer(g_furn, "LT_2F_WorkRm", 13.15, 4.30, Z_2_CLG, 1.20, 0.60, 130.0)
    add_troffer(g_furn, "LT_2F_S_Hall", 25.00, 5.20, Z_2_CLG, 1.20, 0.60, 130.0)


# ==============================================================================
# 9. SCENE ASSEMBLY, NATIVE INVISIBLE CYCLES LIGHTS & CLEAN SAVE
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

    # Strictly ONLY Asset_massing_smalley_center_1902608 collection!
    coll = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    coll.objects.link(root)

    build_materials()
    LIGHTS_SPEC.clear()

    g_shell = MeshGroup("SM_ExteriorShell")
    g_roof  = MeshGroup("SM_RoofAndMechanical")
    g_trim  = MeshGroup("SM_ArchitecturalTrim")
    g_glass = MeshGroup("SM_Glazing")
    g_int   = MeshGroup("SM_InteriorStructure")
    g_furn  = MeshGroup("SM_InteriorFurnishings")

    build_exterior(g_shell, g_roof, g_trim, g_glass)
    build_interior(g_int, g_furn, g_glass)

    objs = []
    for grp in (g_shell, g_roof, g_trim, g_glass, g_int, g_furn):
        objs.append(grp.finalize(coll, root))

    # Instantiate 100% Native Invisible Cycles AREA Lights
    for name, (lu, lv, lz), (sx, sy), power, col in LIGHTS_SPEC:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.shape = "RECTANGLE"
        ldata.size = sx
        ldata.size_y = sy
        ldata.energy = power
        ldata.color = col
        ldata.spread = math.radians(145.0)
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
    print(f"SAVED {OUT_BLEND}: {len(coll.objects)} objects "
          f"({len(objs)} meshes: {tot_v} verts / {tot_f} faces, "
          f"{len(LIGHTS_SPEC)} native invisible lights, 1 root empty)", flush=True)


if __name__ == "__main__":
    build_all()
