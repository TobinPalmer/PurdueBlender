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
    _new_mat("SM_PlantPot",     (0.24, 0.23, 0.22), rough=0.72)
    _new_mat("SM_LeafGreen",    (0.11, 0.25, 0.09), rough=0.58)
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
# 4. 3D VECTOR-STROKE BLOCK SIGNAGE GENERATOR (ZERO EXTERNAL FONTS!)
# ==============================================================================
# Each glyph defined in unit box [0..1] x [0..1] as list of (x0, y0, x1, y1) strokes
_GLYPHS = {
    "A": [(0.0,0.0,0.2,1.0),(0.8,0.0,1.0,1.0),(0.2,0.82,0.8,1.0),(0.2,0.42,0.8,0.58)],
    "C": [(0.0,0.0,0.22,1.0),(0.22,0.82,1.0,1.0),(0.22,0.0,1.0,0.18)],
    "D": [(0.0,0.0,0.22,1.0),(0.22,0.82,0.82,1.0),(0.22,0.0,0.82,0.18),(0.78,0.14,1.0,0.86)],
    "E": [(0.0,0.0,0.22,1.0),(0.22,0.82,1.0,1.0),(0.22,0.42,0.85,0.58),(0.22,0.0,1.0,0.18)],
    "H": [(0.0,0.0,0.22,1.0),(0.78,0.0,1.0,1.0),(0.22,0.42,0.78,0.58)],
    "I": [(0.15,0.82,0.85,1.0),(0.38,0.18,0.62,0.82),(0.15,0.0,0.85,0.18)],
    "L": [(0.0,0.0,0.22,1.0),(0.22,0.0,1.0,0.18)],
    "M": [(0.0,0.0,0.20,1.0),(0.80,0.0,1.0,1.0),(0.20,0.65,0.42,1.0),(0.58,0.65,0.80,1.0),(0.40,0.35,0.60,0.72)],
    "N": [(0.0,0.0,0.22,1.0),(0.78,0.0,1.0,1.0),(0.22,0.55,0.52,0.85),(0.48,0.15,0.78,0.55)],
    "P": [(0.0,0.0,0.22,1.0),(0.22,0.82,0.92,1.0),(0.22,0.45,0.92,0.62),(0.76,0.52,1.0,0.92)],
    "R": [(0.0,0.0,0.22,1.0),(0.22,0.82,0.90,1.0),(0.22,0.46,0.88,0.62),(0.76,0.55,1.0,0.92),(0.58,0.0,0.88,0.46)],
    "S": [(0.0,0.82,1.0,1.0),(0.0,0.45,0.22,0.82),(0.0,0.42,1.0,0.58),(0.78,0.18,1.0,0.45),(0.0,0.0,1.0,0.18)],
    "T": [(0.0,0.82,1.0,1.0),(0.39,0.0,0.61,0.82)],
    "U": [(0.0,0.12,0.22,1.0),(0.78,0.12,1.0,1.0),(0.0,0.0,1.0,0.18)],
    "V": [(0.0,0.45,0.22,1.0),(0.78,0.45,1.0,1.0),(0.18,0.12,0.42,0.50),(0.58,0.12,0.82,0.50),(0.36,0.0,0.64,0.22)],
    "Y": [(0.0,0.55,0.22,1.0),(0.78,0.55,1.0,1.0),(0.22,0.42,0.78,0.60),(0.39,0.0,0.61,0.45)],
    "1": [(0.20,0.78,0.55,0.96),(0.38,0.16,0.62,1.0),(0.15,0.0,0.85,0.16)],
    "2": [(0.0,0.82,1.0,1.0),(0.78,0.46,1.0,0.82),(0.0,0.42,1.0,0.58),(0.0,0.18,0.22,0.42),(0.0,0.0,1.0,0.18)],
    "5": [(0.0,0.82,1.0,1.0),(0.0,0.48,0.22,0.82),(0.0,0.42,1.0,0.58),(0.78,0.18,1.0,0.42),(0.0,0.0,1.0,0.18)],
    " ": [],
}


def add_sign_text(g: MeshGroup, text: str, plane: str, coord: float, center_s: float, z0: float,
                  char_w: float, char_h: float, depth: float, outward: int, mat: str):
    """Add crisp 3D extruded block lettering on a wall/fascia face.
    plane='U' -> constant u=coord, text runs along V (outward=-1 West or +1 East).
    plane='V' -> constant v=coord, text runs along U (outward=+1 North or -1 South).
    """
    spacing = char_w * 0.28
    total_w = len(text) * char_w + max(0, len(text) - 1) * spacing
    s_start = center_s - 0.5 * total_w
    # Orientation so text reads left-to-right when viewed from outside!
    # Viewing from West (-U): left is North (+V), right is South (-V) -> reverse V!
    # Viewing from North (+V): left is East (+U), right is West (-U) -> reverse U!
    # Viewing from East (+U): left is South (-V), right is North (+V) -> forward V!
    # Viewing from South (-V): left is West (-U), right is East (+U) -> forward U!
    flip = (plane == "U" and outward < 0) or (plane == "V" and outward > 0)
    for idx, ch in enumerate(text.upper()):
        strokes = _GLYPHS.get(ch, [])
        if not strokes:
            continue
        for x0, y0, x1, y1 in strokes:
            if not flip:
                a0 = s_start + idx * (char_w + spacing) + x0 * char_w
                a1 = s_start + idx * (char_w + spacing) + x1 * char_w
            else:
                # Mirror left-to-right along axis
                base = center_s + 0.5 * total_w - idx * (char_w + spacing)
                a1 = base - x0 * char_w
                a0 = base - x1 * char_w
            zz0 = z0 + y0 * char_h
            zz1 = z0 + y1 * char_h
            if plane == "U":
                u0 = coord if outward > 0 else coord - depth
                u1 = coord + depth if outward > 0 else coord
                g.add_box(u0, u1, a0, a1, zz0, zz1, mat)
            else:
                v0 = coord if outward > 0 else coord - depth
                v1 = coord + depth if outward > 0 else coord
                g.add_box(a0, a1, v0, v1, zz0, zz1, mat)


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

    # Projecting Indiana Limestone Sill (below frame: z0-0.10..z0, proud 55mm outward!)
    s_ext = wall_ext - inward_sign * 0.055
    s_in  = wall_ext + inward_sign * 0.30
    box_sd(s0 - 0.06, s1 + 0.06, z0 - 0.10, z0, min(s_ext, s_in), max(s_ext, s_in), g_trim, "SM_Limestone")

    # Projecting Indiana Limestone Lintel (above frame: z1..z1+0.18, proud 35mm outward!)
    l_ext = wall_ext - inward_sign * 0.035
    l_in  = wall_ext + inward_sign * 0.24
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
    # Transom bar
    box_sd(s0 + fw, s1 - fw, z_dr, z_dr + 0.06, f_lo, f_hi, g_trim, "SM_BronzeFrame")
    if z1 - fw > z_dr + 0.065:
        box_sd(s0 + fw, s1 - fw, z_dr + 0.06, z1 - fw, g_lo, g_hi, g_glass, "SM_Glass")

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
                           openings: list[tuple[float, float, float, float, str, int]]):
    """Build one story of exterior brick masonry wall with ZERO coplanar overlaps.
    `openings`: list of (oa, ob, oz0, oz1, kind, panels) sorted by oa.
      kind = 'win' (window with sill/lintel), 'door' (double glass entrance),
             'door_s' (single glass door), 'door_solid' (utility double door), 'curtain' (storefront glass).
    Interior face gets SM_Drywall, exterior face gets SM_Brick!
    """
    d0 = wall_ext
    d1 = wall_ext + inward_sign * WALL_T
    d_lo, d_hi = min(d0, d1), max(d0, d1)

    if axis == "V":
        ext_tag = "W" if inward_sign > 0 else "E"
        int_tag = "E" if inward_sign > 0 else "W"
    else:
        ext_tag = "S" if inward_sign > 0 else "N"
        int_tag = "N" if inward_sign > 0 else "S"

    fm_wall = {ext_tag: "SM_Brick", int_tag: "SM_Drywall"}

    def brick_box(sa, sb, za, zb):
        if sb <= sa + 1e-4 or zb <= za + 1e-4:
            return
        if axis == "V":
            g_shell.add_box(d_lo, d_hi, sa, sb, za, zb, "SM_Brick", fm_wall)
        else:
            g_shell.add_box(sa, sb, d_lo, d_hi, za, zb, "SM_Brick", fm_wall)

    ops = sorted(openings, key=lambda x: x[0])
    cur = s_start
    for oa, ob, oz0, oz1, kind, panels in ops:
        # Solid pier before opening
        if oa > cur + 1e-4:
            brick_box(cur, oa, z_bot, z_top)

        if kind == "win":
            # Brick below sill (stop at oz0 - 0.10 so limestone sill occupies oz0-0.10..oz0!)
            brick_box(oa, ob, z_bot, oz0 - 0.10)
            # Brick above lintel (start at oz1 + 0.18 so limestone lintel occupies oz1..oz1+0.18!)
            brick_box(oa, ob, oz1 + 0.18, z_top)
            # Small interior drywall backing behind sill/lintel? Wait: sill stops at +0.30, lintel at +0.24
            # Let's keep sill/lintel full-depth or leave recessed interior sill shelf cleanly!
            add_window_unit(g_trim, g_glass, axis, wall_ext, inward_sign, oa, ob, oz0, oz1, panels=panels)
        elif kind == "curtain":
            brick_box(oa, ob, z_bot, oz0)
            brick_box(oa, ob, oz1, z_top)
            add_window_unit(g_trim, g_glass, axis, wall_ext, inward_sign, oa, ob, oz0, oz1, panels=panels, transom=True)
        else:
            brick_box(oa, ob, oz1, z_top)
            add_storefront_door(
                g_trim, g_glass, axis, wall_ext, inward_sign, oa, ob, oz0, oz1,
                double_door=(kind != "door_s"), solid=(kind == "door_solid"),
            )
        cur = ob

    if s_end > cur + 1e-4:
        brick_box(cur, s_end, z_bot, z_top)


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

    # 16 Perimeter Walls (strictly non-overlapping corner geometry!)
    # Format: (axis, wall_ext, inward_sign, s0, s1, ops_1f, ops_2f)
    # Convention: E-W walls ('U') span full outer corners, stop T short of concave inner corners.
    #             N-S walls ('V') stop T short of convex corners, extend to outer corner of concave inner corners.
    walls = [
        # 1. South West Wing (E-W, convex at U_W, convex at U_MW)
        ("U", V_S,  +1, U_W,         U_MW,        sw_ops_1f, sw_ops_2f),
        # 2. South Notch West Return (N-S, convex at V_S, concave at V_SN -> inward is -U!)
        ("V", U_MW, -1, V_S + T,     V_SN + T,    [],        []),
        # 3. South Recessed Entry Bay (E-W, concave at U_MW, concave at U_SM1)
        ("U", V_SN, +1, U_MW,        U_SM1,       sn_ops_1f, sn_ops_2f),
        # 4. South Notch East Return (N-S, concave at V_SN, convex at V_SM -> inward is +U!)
        ("V", U_SM1,+1, V_SM + T,    V_SN + T,    [],        []),
        # 5. South Mid-Step (E-W, convex at U_SM1, concave at U_SM2)
        ("U", V_SM, +1, U_SM1,       U_SM2,       sm_ops_1f, sm_ops_2f),
        # 6. South SE Step Return (N-S, concave at V_SM, convex at V_SE -> inward is +U!)
        ("V", U_SM2,+1, V_SE + T,    V_SM + T,    [],        []),
        # 7. South SE Wing (E-W, convex at U_SM2, convex at U_ES)
        ("U", V_SE, +1, U_SM2,       U_ES,        se_ops_1f, se_ops_2f),
        # 8. East South Facade (N-S, convex at V_SE, convex at V_EJ -> inward is -U!)
        ("V", U_ES, -1, V_SE + T,    V_EJ - T,    es_ops_1f, es_ops_2f),
        # 9. East Jog Step (E-W, convex at U_ES, concave at U_EN -> inward is -V!)
        ("U", V_EJ, -1, U_EN - T,    U_ES,        [],        []),
        # 10. East North Facade (N-S, concave at V_EJ, convex at V_NE -> inward is -U!)
        ("V", U_EN, -1, V_EJ,        V_NE - T,    en_ops_1f, en_ops_2f),
        # 11. North East Wing (E-W, convex at U_EN, convex at U_NN -> inward is -V!)
        ("U", V_NE, -1, U_NN,        U_EN,        ne_ops_1f, ne_ops_2f),
        # 12. North Notch East Return (N-S, convex at V_NE, concave at V_NN -> inward is +U!)
        ("V", U_NN, +1, V_NN - T,    V_NE - T,    [],        []),
        # 13. North Notch Recessed Facade (E-W, concave at U_NN, concave at U_MW -> inward is -V!)
        ("U", V_NN, -1, U_MW,        U_NN,        nn_ops_1f, nn_ops_2f),
        # 14. North Notch West Return (N-S, concave at V_NN, convex at V_NW -> inward is -U!)
        ("V", U_MW, -1, V_NN - T,    V_NW - T,    [],        []),
        # 15. North West Wing (E-W, convex at U_MW, convex at U_W -> inward is -V!)
        ("U", V_NW, -1, U_W,         U_MW,        nw_ops_1f, nw_ops_2f),
        # 16. West Main Facade (N-S, convex at V_NW, convex at V_S -> inward is +U!)
        ("V", U_W,  +1, V_S + T,     V_NW - T,    w_ops_1f,  w_ops_2f),
    ]

    # Build horizontal masonry courses cleanly stacked in Z (ZERO SAT coplanar overlaps!):
    # Course A: Indiana Limestone Base Plinth (Z = 0.00 .. 0.56, stepped proud +0.04m outward!)
    # Course B: 1F Brick Masonry Wall (Z = 0.56 .. 3.52) with door cutouts extending through plinth!
    # Course C: Continuous 1F/2F Limestone Belt Course (Z = 3.52 .. 3.84, stepped proud +0.045m!)
    # Course D: 2F Brick Masonry Wall (Z = 3.84 .. 7.52, rising continuously into the parapet!)
    # Course E: Continuous Indiana Limestone Parapet Coping (Z = 7.52 .. 7.60, stepped proud +0.05m!)
    for axis, w_ext, ins, s0, s1, ops_1f, ops_2f in walls:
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

        # 2. 1F Brick Masonry Wall (Z_PLINTH .. Z_BELT_B)
        add_masonry_story_wall(g_shell, g_trim, g_glass, axis, w_ext, ins, s0, s1, Z_PLINTH, Z_BELT_B, ops_1f)

        # 3. Continuous 1F/2F Indiana Limestone Belt Course (Z_BELT_B .. Z_2_FLR, proud +45mm!)
        b_ext = w_ext - ins * 0.045
        b_in  = w_ext + ins * T
        b_lo, b_hi = min(b_ext, b_in), max(b_ext, b_in)
        if axis == "V":
            g_trim.add_box(b_lo, b_hi, s0, s1, Z_BELT_B, Z_2_FLR, "SM_Limestone")
        else:
            g_trim.add_box(s0, s1, b_lo, b_hi, Z_BELT_B, Z_2_FLR, "SM_Limestone")

        # 4. 2F Brick Masonry Wall + Parapet (Z_2_FLR .. Z_PARAPET)
        add_masonry_story_wall(g_shell, g_trim, g_glass, axis, w_ext, ins, s0, s1, Z_2_FLR, Z_PARAPET, ops_2f)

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

    # Subtle Vertical Brick Architectural Pilasters on long facades (stop cleanly below bronze drip flashing -> 0 SAT!)
    for v_pil in (8.30, 19.30):  # West facade framing the main lobby bay!
        g_shell.add_box(U_W - 0.032, U_W - 0.008, v_pil - 0.22, v_pil + 0.22, Z_PLINTH + 0.01, Z_BELT_B - 0.01, "SM_Brick")
        g_shell.add_box(U_W - 0.032, U_W - 0.008, v_pil - 0.22, v_pil + 0.22, Z_2_FLR + 0.01,  Z_PARAPET - 0.065, "SM_Brick")
    for u_pil in (10.80, 15.20):  # North West facade framing stairwell
        g_shell.add_box(u_pil - 0.22, u_pil + 0.22, V_NW + 0.008, V_NW + 0.032, Z_PLINTH + 0.01, Z_BELT_B - 0.01, "SM_Brick")
        g_shell.add_box(u_pil - 0.22, u_pil + 0.22, V_NW + 0.008, V_NW + 0.032, Z_2_FLR + 0.01,  Z_PARAPET - 0.065, "SM_Brick")

    # Architectural Dark-Bronze Downspouts at interior notch corners (proud off masonry & clear of concrete landings!)
    for du, dv in [(U_MW + 0.14, V_SN - 0.14), (U_SM1 - 0.14, V_SN - 0.14),
                   (U_MW + 0.14, V_NN + 0.14), (U_NN - 0.14, V_NN + 0.14),
                   (U_EN + 0.12, V_EJ + 0.14)]:
        g_trim.add_box(du - 0.045, du + 0.045, dv - 0.045, dv + 0.045, Z_1_FLR + 0.02, Z_PARAPET - 0.08, "SM_BronzeFrame")

    # --- ENTRANCE 1: PRIMARY WEST MAIN ENTRANCE CANOPY (matches exact baseline X_min = -831.730!) ---
    # Canopy spans u = -1.62 .. -0.02, v = 11.95 .. 15.65 (3.70m wide!), Z = 2.94 .. 3.32
    g_trim.add_box(-1.62, -0.01, 11.95, 15.65, 3.04, 3.34, "SM_BronzeFrame")  # Deep dark-bronze fascia
    g_trim.add_box(-1.54, -0.02, 12.03, 15.57, 2.96, 3.04, "SM_Cedar")        # Warm cedar wood slat soffit!
    # Purdue Old Gold accent trim strip along fascia top & bottom
    g_trim.add_box(-1.64, -1.62, 11.98, 15.62, 3.29, 3.32, "SM_PurdueGold")
    g_trim.add_box(-1.64, -1.62, 11.98, 15.62, 3.05, 3.08, "SM_PurdueGold")
    # 3D Extruded Signage: "SMALLEY CENTER" on West Canopy Fascia (zero fonts!)
    add_sign_text(g_trim, "SMALLEY CENTER", "U", -1.62, 13.80, 3.115, char_w=0.17, char_h=0.145, depth=0.025,
                  outward=-1, mat="SM_PurdueGold")
    # Twin Architectural Support Columns on Indiana Limestone Pedestals
    for cv in (12.18, 15.42):
        g_trim.add_box(-1.50, -1.18, cv - 0.16, cv + 0.16, Z_GRADE, 0.56, "SM_Limestone")
        g_trim.add_box(-1.43, -1.25, cv - 0.09, cv + 0.09, 0.56, 2.96, "SM_BronzeFrame")
    # Exterior Concrete Entry Landing & Wide Steps (strictly inside canopy footprint!)
    g_trim.add_box(-1.62, -0.04, 12.18, 15.42, Z_GRADE, Z_1_FLR - 0.01, "SM_Concrete")
    # Limestone Address Monument Pier just south of canopy (u = -0.58 .. -0.04, v = 11.00 .. 11.88)
    g_trim.add_box(-0.56, -0.04, 11.02, 11.86, Z_GRADE, 1.38, "SM_Limestone")
    g_trim.add_box(-0.58, -0.02, 11.00, 11.88, 1.38, 1.46, "SM_Limestone")
    add_sign_text(g_trim, "1225", "U", -0.56, 11.44, 1.02, char_w=0.11, char_h=0.14, depth=0.02, outward=-1, mat="SM_BronzeFrame")
    add_sign_text(g_trim, "THIRD ST", "U", -0.56, 11.44, 0.78, char_w=0.068, char_h=0.09, depth=0.018, outward=-1, mat="SM_BronzeFrame")
    # Recessed Canopy Soffit Downlights + Invisible Native AREA Lights
    for lv in (12.90, 14.70):
        g_trim.add_box(-0.92, -0.72, lv - 0.10, lv + 0.10, 2.93, 2.96, "SM_WarmLamp")
        reg_light(f"LT_Ext_WestCanopy_{lv:.1f}", -0.82, lv, 2.88, 0.35, 0.35, 45.0, (1.0, 0.92, 0.78))

    # --- ENTRANCE 2: NORTH THIRD STREET ENTRY CANOPY (inside North Notch u=24.05..25.915, v=23.36..27.48) ---
    g_trim.add_box(U_MW + 0.02, U_NN - 0.02, V_NN + 0.02, V_NN + 2.45, 3.04, 3.30, "SM_BronzeFrame")
    g_trim.add_box(U_MW + 0.06, U_NN - 0.06, V_NN + 0.04, V_NN + 2.39, 2.97, 3.04, "SM_Cedar")
    add_sign_text(g_trim, "SMLY 1225", "V", V_NN + 2.45, 0.5 * (U_MW + U_NN), 3.10, char_w=0.125, char_h=0.125,
                  depth=0.022, outward=+1, mat="SM_PurdueGold")
    g_trim.add_box(U_MW + 0.05, U_NN - 0.05, V_NN + 0.04, V_NE - 0.05, Z_GRADE, Z_1_FLR - 0.01, "SM_Concrete")
    g_trim.add_box(24.88, 25.08, V_NN + 1.10, V_NN + 1.30, 2.94, 2.97, "SM_WarmLamp")
    reg_light("LT_Ext_NorthCanopy", 24.98, V_NN + 1.20, 2.89, 0.35, 0.35, 40.0, (1.0, 0.92, 0.78))

    # --- ENTRANCE 3: SOUTH STAFF & SERVICE CANOPY (inside South Recessed Bay u=24.05..29.75, v=0.00..1.576) ---
    g_trim.add_box(24.50, 29.20, V_SN - 1.30, V_SN - 0.02, 2.96, 3.18, "SM_BronzeFrame")
    g_trim.add_box(24.55, 29.15, V_SN - 1.26, V_SN - 0.04, 2.91, 2.96, "SM_Cedar")
    g_trim.add_box(24.45, 29.30, V_SN - 1.45, V_SN - 0.04, Z_GRADE, Z_1_FLR - 0.01, "SM_Concrete")

    # --- FLAT EPDM ROOF DECK & ROOFTOP MECHANICAL PENTHOUSE/RTU SCREEN ---
    # Roof structural deck cleanly inset inside perimeter brick walls (T + 0.012 = 0.372m!)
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

    # Helper: Architectural Louvered Rooftop Mechanical Screen Wall (posts + horizontal louver blades + top cap!)
    def add_louver_screen(u0, u1, v0, v1, z0, z1):
        # Corner & intermediate structural posts
        t = 0.10
        g_roof.add_box(u0, u0 + t, v0, v0 + t, z0, z1, "SM_BronzeFrame")
        g_roof.add_box(u1 - t, u1, v0, v0 + t, z0, z1, "SM_BronzeFrame")
        g_roof.add_box(u0, u0 + t, v1 - t, v1, z0, z1, "SM_BronzeFrame")
        g_roof.add_box(u1 - t, u1, v1 - t, v1, z0, z1, "SM_BronzeFrame")
        # Top continuous coping frame
        g_roof.add_box(u0 - 0.02, u1 + 0.02, v0 - 0.02, v0 + t + 0.02, z1, z1 + 0.05, "SM_BronzeFrame")
        g_roof.add_box(u0 - 0.02, u1 + 0.02, v1 - t - 0.02, v1 + 0.02, z1, z1 + 0.05, "SM_BronzeFrame")
        g_roof.add_box(u0 - 0.02, u0 + t + 0.02, v0 + t + 0.02, v1 - t - 0.02, z1, z1 + 0.05, "SM_BronzeFrame")
        g_roof.add_box(u1 - t - 0.02, u1 + 0.02, v0 + t + 0.02, v1 - t - 0.02, z1, z1 + 0.05, "SM_BronzeFrame")
        # Horizontal architectural metal louver blades (7 crisp courses with real shadow gaps!)
        n_blades = 7
        dz_b = (z1 - z0 - 0.10) / n_blades
        for bi in range(n_blades):
            zb0 = z0 + 0.06 + bi * dz_b
            zb1 = zb0 + dz_b * 0.52
            g_roof.add_box(u0 + t, u1 - t, v0 + 0.01, v0 + t - 0.01, zb0, zb1, "SM_HVACMetal")
            g_roof.add_box(u0 + t, u1 - t, v1 - t + 0.01, v1 - 0.01, zb0, zb1, "SM_HVACMetal")
            g_roof.add_box(u0 + 0.01, u0 + t - 0.01, v0 + t, v1 - t, zb0, zb1, "SM_HVACMetal")
            g_roof.add_box(u1 - t + 0.01, u1 - 0.01, v0 + t, v1 - t, zb0, zb1, "SM_HVACMetal")
        # Intermediate vertical mullions on long spans
        um = 0.5 * (u0 + u1)
        g_roof.add_box(um - 0.04, um + 0.04, v0, v0 + t, z0, z1, "SM_BronzeFrame")
        g_roof.add_box(um - 0.04, um + 0.04, v1 - t, v1, z0, z1, "SM_BronzeFrame")

    # Rooftop Mechanical Equipment Screen Well (centered on West Wing roof, Z = 7.18 .. 8.28)
    add_louver_screen(7.20, 16.80, 9.20, 16.40, Z_ROOF_DECK, 8.24)
    # Two Packaged Rooftop HVAC RTUs inside screen well (with dark fan grilles & supply ducts)
    for rx0, rx1 in [(8.10, 11.80), (12.60, 15.90)]:
        g_roof.add_box(rx0, rx1, 10.60, 14.80, Z_ROOF_DECK, Z_ROOF_DECK + 0.22, "SM_Concrete")   # curb
        g_roof.add_box(rx0, rx1, 10.60, 14.80, Z_ROOF_DECK + 0.22, 8.16, "SM_HVACMetal")        # unit casing
        # Twin circular condenser fan shrouds on top
        g_roof.add_cyl_z(rx0 + 0.95, 11.70, 0.44, 8.16, 8.24, "SM_HVACDark", segs=16)
        g_roof.add_cyl_z(rx1 - 0.95, 11.70, 0.44, 8.16, 8.24, "SM_HVACDark", segs=16)
        # Intake louver bay
        g_roof.add_box(rx0 + 0.30, rx1 - 0.30, 14.80, 14.88, 7.48, 8.04, "SM_HVACDark")
    # East Wing Secondary RTU + Louvered Screen (u = 31.2..36.8, v = 13.0..18.2)
    add_louver_screen(31.20, 36.80, 13.00, 18.20, Z_ROOF_DECK, 8.14)
    g_roof.add_box(32.10, 35.90, 14.10, 17.10, Z_ROOF_DECK, 8.06, "SM_HVACMetal")
    g_roof.add_cyl_z(33.10, 15.60, 0.40, 8.06, 8.14, "SM_HVACDark", segs=16)
    g_roof.add_cyl_z(34.90, 15.60, 0.40, 8.06, 8.14, "SM_HVACDark", segs=16)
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
                  z0: float, z1: float, doors: list[tuple[float, float]] | None = None,
                  glass_bays: list[tuple[float, float, float, float]] | None = None,
                  mat: str = "SM_Drywall"):
    """Build interior partition wall of thickness INT_T centered at `pos` with clean door & sidelight cutouts.
    Doors: list of (da, db) from z0..z0+2.14.
    Glass bays: list of (ga, gb, gz0, gz1) framed with dark bronze aluminum + SM_IntGlass.
    """
    t2 = INT_T * 0.5
    ops = []
    if doors:
        for da, db in doors:
            ops.append((da, db, z0, z0 + 2.14, "door"))
    if glass_bays:
        for ga, gb, gz0, gz1 in glass_bays:
            ops.append((ga, gb, gz0, gz1, "glass"))
    ops.sort(key=lambda x: x[0])

    def pbox(sa, sb, za, zb, grp=g_int, m=mat, thick=INT_T):
        if sb <= sa + 1e-4 or zb <= za + 1e-4:
            return
        ht = thick * 0.5
        if axis == "V":
            grp.add_box(pos - ht, pos + ht, sa, sb, za, zb, m)
        else:
            grp.add_box(sa, sb, pos - ht, pos + ht, za, zb, m)

    cur = s0
    for oa, ob, oz0, oz1, kind in ops:
        if oa > cur + 1e-4:
            pbox(cur, oa, z0, z1)
        if kind == "door":
            # Transom drywall above door
            pbox(oa, ob, oz1, z1)
            # Dark bronze interior door frame + slightly ajar solid oak door leaf!
            pbox(oa, oa + 0.045, z0, oz1, g_int, "SM_BronzeFrame", INT_T + 0.02)
            pbox(ob - 0.045, ob, z0, oz1, g_int, "SM_BronzeFrame", INT_T + 0.02)
            pbox(oa + 0.045, ob - 0.045, oz1 - 0.045, oz1, g_int, "SM_BronzeFrame", INT_T + 0.02)
        else:
            pbox(oa, ob, z0, oz0)
            pbox(oa, ob, oz1, z1)
            # Aluminum interior office storefront frame + clear glass
            pbox(oa, ob, oz0, oz0 + 0.04, g_int, "SM_BronzeFrame", 0.08)
            pbox(oa, ob, oz1 - 0.04, oz1, g_int, "SM_BronzeFrame", 0.08)
            pbox(oa, oa + 0.04, oz0 + 0.04, oz1 - 0.04, g_int, "SM_BronzeFrame", 0.08)
            pbox(ob - 0.04, ob, oz0 + 0.04, oz1 - 0.04, g_int, "SM_BronzeFrame", 0.08)
            pbox(oa + 0.04, ob - 0.04, oz0 + 0.04, oz1 - 0.04, g_glass, "SM_IntGlass", 0.012)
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
def add_office_chair(g: MeshGroup, cu: float, cv: float, z0: float, facing: str = "N",
                     seat_mat: str = "SM_ChairMesh"):
    """Ergonomic swivel task/conference chair with 5-star caster base, gas lift, seat, armrests & backrest."""
    # Base hub & 4 cross legs
    g.add_cyl_z(cu, cv, 0.04, z0 + 0.05, z0 + 0.44, "SM_DeskSteel", segs=8)
    g.add_box(cu - 0.26, cu + 0.26, cv - 0.025, cv + 0.025, z0 + 0.03, z0 + 0.07, "SM_DeskSteel")
    g.add_box(cu - 0.025, cu + 0.025, cv - 0.26, cv + 0.26, z0 + 0.03, z0 + 0.07, "SM_DeskSteel")
    # Seat cushion
    g.add_box(cu - 0.24, cu + 0.24, cv - 0.23, cv + 0.23, z0 + 0.44, z0 + 0.50, seat_mat)
    # Backrest & armrests oriented by facing direction
    if facing == "N":
        g.add_box(cu - 0.22, cu + 0.22, cv - 0.25, cv - 0.19, z0 + 0.50, z0 + 0.96, seat_mat)
        for du in (-0.25, 0.25):
            g.add_box(cu + du - 0.02, cu + du + 0.02, cv - 0.14, cv + 0.16, z0 + 0.64, z0 + 0.68, "SM_DeskSteel")
    elif facing == "S":
        g.add_box(cu - 0.22, cu + 0.22, cv + 0.19, cv + 0.25, z0 + 0.50, z0 + 0.96, seat_mat)
        for du in (-0.25, 0.25):
            g.add_box(cu + du - 0.02, cu + du + 0.02, cv - 0.16, cv + 0.14, z0 + 0.64, z0 + 0.68, "SM_DeskSteel")
    elif facing == "E":
        g.add_box(cu - 0.25, cu - 0.19, cv - 0.22, cv + 0.22, z0 + 0.50, z0 + 0.96, seat_mat)
        for dv in (-0.25, 0.25):
            g.add_box(cu - 0.14, cu + 0.16, cv + dv - 0.02, cv + dv + 0.02, z0 + 0.64, z0 + 0.68, "SM_DeskSteel")
    else:  # "W"
        g.add_box(cu + 0.19, cu + 0.25, cv - 0.22, cv + 0.22, z0 + 0.50, z0 + 0.96, seat_mat)
        for dv in (-0.25, 0.25):
            g.add_box(cu - 0.16, cu + 0.14, cv + dv - 0.02, cv + dv + 0.02, z0 + 0.64, z0 + 0.68, "SM_DeskSteel")


def add_workstation(g: MeshGroup, cu: float, cv: float, z0: float, facing: str = "N",
                    w: float = 1.55, d: float = 0.76, divider: bool = True, top_mat: str = "SM_Maple"):
    """Modern commercial workstation with desk, pedestal drawers, computer monitor, keyboard, and task chair."""
    h = 0.74
    if facing in ("N", "S"):
        u0, u1 = cu - w * 0.5, cu + w * 0.5
        v0, v1 = cv - d * 0.5, cv + d * 0.5
        # Desk top + steel legs + under-desk drawer pedestal
        g.add_box(u0, u1, v0, v1, z0 + h - 0.04, z0 + h, top_mat)
        g.add_box(u0 + 0.03, u0 + 0.08, v0 + 0.04, v1 - 0.04, z0, z0 + h - 0.04, "SM_DeskSteel")
        g.add_box(u1 - 0.44, u1 - 0.03, v0 + 0.05, v1 - 0.05, z0, z0 + h - 0.04, "SM_LaminateWhite")
        # Monitor + stand + keyboard
        mv = v1 - 0.18 if facing == "N" else v0 + 0.18
        kv = v0 + 0.22 if facing == "N" else v1 - 0.22
        g.add_box(cu - 0.08, cu + 0.08, mv - 0.06, mv + 0.06, z0 + h, z0 + h + 0.02, "SM_DeskSteel")
        g.add_box(cu - 0.02, cu + 0.02, mv - 0.02, mv + 0.02, z0 + h + 0.02, z0 + h + 0.22, "SM_DeskSteel")
        g.add_box(cu - 0.28, cu + 0.28, mv - 0.02, mv + 0.02, z0 + h + 0.14, z0 + h + 0.46, "SM_ScreenDark")
        g.add_box(cu - 0.22, cu + 0.18, kv - 0.07, kv + 0.07, z0 + h, z0 + h + 0.018, "SM_DeskSteel")
        if divider:
            dv_pos = v1 + 0.02 if facing == "N" else v0 - 0.06
            g.add_box(u0, u1, dv_pos, dv_pos + 0.04, z0, z0 + 1.24, "SM_CubicleFelt")
            g.add_box(u0, u1, dv_pos, dv_pos + 0.04, z0 + 1.24, z0 + 1.28, "SM_DeskSteel")
        chair_v = v0 - 0.42 if facing == "N" else v1 + 0.42
        add_office_chair(g, cu, chair_v, z0, facing=facing)
    else:
        u0, u1 = cu - d * 0.5, cu + d * 0.5
        v0, v1 = cv - w * 0.5, cv + w * 0.5
        g.add_box(u0, u1, v0, v1, z0 + h - 0.04, z0 + h, top_mat)
        g.add_box(u0 + 0.04, u1 - 0.04, v0 + 0.03, v0 + 0.08, z0, z0 + h - 0.04, "SM_DeskSteel")
        g.add_box(u0 + 0.05, u1 - 0.05, v1 - 0.44, v1 - 0.03, z0, z0 + h - 0.04, "SM_LaminateWhite")
        mu = u1 - 0.18 if facing == "E" else u0 + 0.18
        ku = u0 + 0.22 if facing == "E" else u1 - 0.22
        g.add_box(mu - 0.06, mu + 0.06, cv - 0.08, cv + 0.08, z0 + h, z0 + h + 0.02, "SM_DeskSteel")
        g.add_box(mu - 0.02, mu + 0.02, cv - 0.02, cv + 0.02, z0 + h + 0.02, z0 + h + 0.22, "SM_DeskSteel")
        g.add_box(mu - 0.02, mu + 0.02, cv - 0.28, cv + 0.28, z0 + h + 0.14, z0 + h + 0.46, "SM_ScreenDark")
        g.add_box(ku - 0.07, ku + 0.07, cv - 0.20, cv + 0.20, z0 + h, z0 + h + 0.018, "SM_DeskSteel")
        if divider:
            du_pos = u1 + 0.02 if facing == "E" else u0 - 0.06
            g.add_box(du_pos, du_pos + 0.04, v0, v1, z0, z0 + 1.24, "SM_CubicleFelt")
            g.add_box(du_pos, du_pos + 0.04, v0, v1, z0 + 1.24, z0 + 1.28, "SM_DeskSteel")
        chair_u = u0 - 0.42 if facing == "E" else u1 + 0.42
        add_office_chair(g, chair_u, cv, z0, facing=facing)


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


def add_potted_plant(g: MeshGroup, cu: float, cv: float, z0: float, h: float = 1.25):
    g.add_cyl_z(cu, cv, 0.22, z0, z0 + 0.42, "SM_PlantPot", segs=12)
    g.add_cyl_z(cu, cv, 0.03, z0 + 0.42, z0 + h * 0.68, "SM_Walnut", segs=8)
    # Layered organic foliage clusters
    for dz, r, du, dv in [(0.62, 0.28, 0.0, 0.0), (0.78, 0.24, 0.10, 0.08),
                          (0.82, 0.22, -0.10, -0.06), (0.94, 0.18, 0.02, -0.08)]:
        g.add_cyl_z(cu + du, cv + dv, r, z0 + h * dz, z0 + h * (dz + 0.15), "SM_LeafGreen", segs=10)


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
    """Build paired Men's (west) and Women's (east) ADA commercial restrooms with stalls, sinks, mirrors & lights."""
    um = 0.5 * (u0 + u1)  # shared wet wall
    # Shared center partition wall (stops at ACT ceiling underside -> 0 SAT!)
    add_partition(g_int, g_glass, "V", um, v0 + 0.02, v1 - 0.02, z_flr, z_clg - 0.015, mat="SM_Drywall")
    # Subway tile wainscot along wet wall (proud 18mm -> 0 SAT!)
    g_int.add_box(um - INT_T * 0.5 - 0.018, um - INT_T * 0.5, v0 + 0.15, v1 - 0.15, z_flr, z_flr + 1.45, "SM_SubwayTile")
    g_int.add_box(um + INT_T * 0.5, um + INT_T * 0.5 + 0.018, v0 + 0.15, v1 - 0.15, z_flr, z_flr + 1.45, "SM_SubwayTile")

    # West restroom (u0..um-0.09): 2 stalls along West wall + 2 sinks along center wet wall
    for st_i, sv in enumerate([v0 + 0.90, v0 + 2.55]):
        # Stall divider & front door panel
        g_furn.add_box(u0 + 0.08, u0 + 1.55, sv + 0.72, sv + 0.76, z_flr + 0.30, z_flr + 1.92, "SM_StallPanel")
        g_furn.add_box(u0 + 1.50, u0 + 1.55, sv - 0.65, sv + 0.72, z_flr + 0.30, z_flr + 1.92, "SM_StallPanel")
        # Toilet bowl & tank
        g_furn.add_box(u0 + 0.08, u0 + 0.32, sv - 0.22, sv + 0.22, z_flr + 0.38, z_flr + 0.80, "SM_Porcelain")
        g_furn.add_cyl_z(u0 + 0.48, sv, 0.21, z_flr, z_flr + 0.43, "SM_Porcelain", segs=12)
        if st_i == 0:  # ADA grab bar
            g_furn.add_box(u0 + 0.10, u0 + 1.10, v0 + 0.06, v0 + 0.10, z_flr + 0.86, z_flr + 0.90, "SM_Chrome")
    # Quartz vanity counter + 2 undermount sinks + mirror (West restroom)
    g_furn.add_box(um - 0.66, um - 0.10, v0 + 4.30, v0 + 6.60, z_flr + 0.80, z_flr + 0.86, "SM_Quartz")
    g_furn.add_box(um - 0.62, um - 0.10, v0 + 4.32, v0 + 6.58, z_flr + 0.66, z_flr + 0.80, "SM_Walnut")
    for sv in (v0 + 4.90, v0 + 6.00):
        g_furn.add_cyl_z(um - 0.38, sv, 0.18, z_flr + 0.84, z_flr + 0.87, "SM_Porcelain", segs=12)
        g_furn.add_box(um - 0.22, um - 0.15, sv - 0.02, sv + 0.02, z_flr + 0.86, z_flr + 1.00, "SM_Chrome")
    g_furn.add_box(um - 0.12, um - 0.095, v0 + 4.40, v0 + 6.50, z_flr + 1.08, z_flr + 2.02, "SM_Mirror")
    add_troffer(g_furn, f"LT_{tag}_RR_W", 0.5 * (u0 + um), 0.5 * (v0 + v1), z_clg, 1.20, 0.60, 130.0)

    # East restroom (um+0.09..u1): 2 stalls along East wall + 2 sinks along center wet wall
    for st_i, sv in enumerate([v0 + 0.90, v0 + 2.55]):
        g_furn.add_box(u1 - 1.55, u1 - 0.08, sv + 0.72, sv + 0.76, z_flr + 0.30, z_flr + 1.92, "SM_StallPanel")
        g_furn.add_box(u1 - 1.55, u1 - 1.50, sv - 0.65, sv + 0.72, z_flr + 0.30, z_flr + 1.92, "SM_StallPanel")
        g_furn.add_box(u1 - 0.32, u1 - 0.08, sv - 0.22, sv + 0.22, z_flr + 0.38, z_flr + 0.80, "SM_Porcelain")
        g_furn.add_cyl_z(u1 - 0.48, sv, 0.21, z_flr, z_flr + 0.43, "SM_Porcelain", segs=12)
        if st_i == 0:
            g_furn.add_box(u1 - 1.10, u1 - 0.10, v0 + 0.06, v0 + 0.10, z_flr + 0.86, z_flr + 0.90, "SM_Chrome")
    g_furn.add_box(um + 0.10, um + 0.66, v0 + 4.30, v0 + 6.60, z_flr + 0.80, z_flr + 0.86, "SM_Quartz")
    g_furn.add_box(um + 0.10, um + 0.62, v0 + 4.32, v0 + 6.58, z_flr + 0.66, z_flr + 0.80, "SM_Walnut")
    for sv in (v0 + 4.90, v0 + 6.00):
        g_furn.add_cyl_z(um + 0.38, sv, 0.18, z_flr + 0.84, z_flr + 0.87, "SM_Porcelain", segs=12)
        g_furn.add_box(um + 0.15, um + 0.22, sv - 0.02, sv + 0.02, z_flr + 0.86, z_flr + 1.00, "SM_Chrome")
    g_furn.add_box(um + 0.095, um + 0.12, v0 + 4.40, v0 + 6.50, z_flr + 1.08, z_flr + 2.02, "SM_Mirror")
    add_troffer(g_furn, f"LT_{tag}_RR_E", 0.5 * (um + u1), 0.5 * (v0 + v1), z_clg, 1.20, 0.60, 130.0)


def add_stairwell(g_int: MeshGroup, g_glass: MeshGroup, u0: float, u1: float, v0: float, v1: float,
                  z_bot: float, z_top: float, glass_rail: bool = True):
    """Switchback return staircase rising cleanly from z_bot (1F) to z_top (2F) with mid-landing & railings."""
    z_mid = 0.5 * (z_bot + z_top)
    n_steps = 11
    dz = (z_mid - z_bot) / n_steps
    w_flight = 1.45
    # Flight 1 (South run, ascending East -> West or West -> East): runs u0+1.5 .. u1-1.5 along South half
    u_a = u0 + 1.35
    u_b = u1 - 1.35
    run = (u_b - u_a) / n_steps
    vs0, vs1 = v0 + 0.25, v0 + 0.25 + w_flight
    vn0, vn1 = vs1 + 0.35, vs1 + 0.35 + w_flight

    # Flight 1: ascending West -> East along South run
    for i in range(n_steps):
        su0 = u_a + i * run
        su1 = su0 + run + 0.02
        tz1 = z_bot + (i + 1) * dz
        tz0 = max(z_bot, tz1 - dz - 0.12)
        g_int.add_box(su0, su1, vs0, vs1, tz0, tz1 - 0.03, "SM_Concrete")
        g_int.add_box(su0, su1, vs0, vs1, tz1 - 0.03, tz1, "SM_Terrazzo")

    # Intermediate Landing (East end: u = u_b .. u1 - 0.08, v = vs0 .. vn1)
    g_int.add_box(u_b, u1 - 0.08, vs0, vn1, z_mid - 0.16, z_mid - 0.03, "SM_Concrete")
    g_int.add_box(u_b, u1 - 0.08, vs0, vn1, z_mid - 0.03, z_mid, "SM_Terrazzo")

    # Flight 2: ascending East -> West along North run back to 2F landing at u = u0 .. u_a!
    for i in range(n_steps):
        su1 = u_b - i * run
        su0 = su1 - run - 0.02
        tz1 = z_mid + (i + 1) * dz
        tz0 = tz1 - dz - 0.12
        g_int.add_box(su0, su1, vn0, vn1, tz0, tz1 - 0.03, "SM_Concrete")
        g_int.add_box(su0, su1, vn0, vn1, tz1 - 0.03, tz1, "SM_Terrazzo")

    # 2F Upper Landing bridge (u = u0 + 0.08 .. u_a, v = vs0 .. vn1)
    g_int.add_box(u0 + 0.08, u_a, vs0, vn1, z_top - 0.18, z_top - 0.02, "SM_Concrete")
    g_int.add_box(u0 + 0.08, u_a, vs0, vn1, z_top - 0.02, z_top, "SM_Terrazzo")

    # Sloped Stair Flight Guardrails & Stainless Handrails following exact diagonal flight rise!
    rmat = "SM_IntGlass" if glass_rail else "SM_BronzeFrame"
    rg = g_glass if glass_rail else g_int
    # Stepped/ramped rail segments matching each tread along both flights (0 floating horizontal bars!)
    for i in range(n_steps):
        # Flight 1 (South run, ascending West -> East along vs1 + 0.06)
        su0 = u_a + i * run
        su1 = su0 + run
        zt1 = z_bot + (i + 1) * dz
        rg.add_box(su0, su1, vs1 + 0.05, vs1 + 0.074, zt1 + 0.02, zt1 + 0.96, rmat)
        g_int.add_box(su0, su1, vs1 + 0.04, vs1 + 0.084, zt1 + 0.96, zt1 + 1.01, "SM_Stainless")
        # Flight 2 (North run, ascending East -> West along vn0 - 0.074)
        nu1 = u_b - i * run
        nu0 = nu1 - run
        zt2 = z_mid + (i + 1) * dz
        rg.add_box(nu0, nu1, vn0 - 0.074, vn0 - 0.05, zt2 + 0.02, zt2 + 0.96, rmat)
        g_int.add_box(nu0, nu1, vn0 - 0.084, vn0 - 0.04, zt2 + 0.96, zt2 + 1.01, "SM_Stainless")
    # 2F stairwell opening perimeter guardrail (around South & East edge of opening at Z = z_top)
    rg.add_box(u_a, u1 - 0.10, vs0 - 0.06, vs0 - 0.036, z_top, z_top + 1.02, rmat)
    g_int.add_box(u_a, u1 - 0.10, vs0 - 0.07, vs0 - 0.026, z_top + 1.02, z_top + 1.07, "SM_Stainless")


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

    # --- 1F INTERIOR PARTITIONS (cleanly aligned with window piers, generous glass fronts!) ---
    # West Conference Room (SW: u=0.37..11.40, v=0.37..8.30)
    add_partition(g_int, g_glass, "U", 8.30, U_W + IN, 11.40, Z1, Z1_C,
                  doors=[(8.60, 10.40)], glass_bays=[(2.20, 7.60, Z1 + 0.85, Z1 + 2.40)])
    add_partition(g_int, g_glass, "V", 11.40, V_S + IN, 8.23, Z1, Z1_C)
    # Copy / Supply Room (u=11.40..14.90, v=0.37..8.30)
    add_partition(g_int, g_glass, "U", 8.30, 11.47, 14.90, Z1, Z1_C, doors=[(12.60, 13.70)])
    add_partition(g_int, g_glass, "V", 14.90, V_S + IN, 8.23, Z1, Z1_C)
    # Men's & Women's ADA Restrooms (u=14.90..22.65, v=0.37..8.30)
    add_partition(g_int, g_glass, "U", 8.30, 14.97, 22.65, Z1, Z1_C, doors=[(16.20, 17.25), (20.15, 21.20)])
    add_partition(g_int, g_glass, "V", 22.65, V_S + IN, 8.23, Z1, Z1_C)
    # Suite 160 Student Life Marketing (NW: u=0.37..14.90, v=19.30..27.17)
    add_partition(g_int, g_glass, "U", 19.30, U_W + IN, 14.90, Z1, Z1_C,
                  doors=[(8.80, 10.60)], glass_bays=[(2.00, 7.80, Z1 + 0.85, Z1 + 2.40), (11.80, 14.20, Z1 + 0.85, Z1 + 2.40)])
    add_partition(g_int, g_glass, "V", 11.40, 19.37, V_NW - IN, Z1, Z1_C, doors=[(20.40, 21.45)])
    add_partition(g_int, g_glass, "V", 14.90, 19.37, V_NW - IN, Z1, Z1_C)
    # Elevator Core (u=15.00..18.40, v=15.70..19.25) — facing South into E-W corridor!
    add_partition(g_int, g_glass, "V", 15.00, 15.70, 19.25, Z1, Z1_C)
    add_partition(g_int, g_glass, "V", 18.40, 15.70, 19.25, Z1, Z1_C)
    add_partition(g_int, g_glass, "U", 19.25, 15.07, 18.33, Z1, Z1_C)
    add_partition(g_int, g_glass, "U", 15.70, 15.07, 18.33, Z1, Z1_C, doors=[(16.10, 17.30)])
    # Brushed stainless elevator doors + floor indicator
    g_furn.add_box(16.15, 16.71, 15.66, 15.74, Z1, Z1 + 2.12, "SM_Stainless")
    g_furn.add_box(16.73, 17.25, 15.66, 15.74, Z1, Z1 + 2.12, "SM_Stainless")
    g_furn.add_box(17.50, 17.64, 15.60, 15.63, Z1 + 1.05, Z1 + 1.28, "SM_Stainless")
    # Main Lobby Glass Entry Vestibule (u=0.37..2.75, v=11.95..15.65)
    add_partition(g_int, g_glass, "U", 11.95, U_W + IN, 2.75, Z1, Z1_C,
                  glass_bays=[(0.65, 2.55, Z1 + 0.10, Z1 + 2.55)])
    add_partition(g_int, g_glass, "U", 15.65, U_W + IN, 2.75, Z1, Z1_C,
                  glass_bays=[(0.65, 2.55, Z1 + 0.10, Z1 + 2.55)])
    add_partition(g_int, g_glass, "V", 2.75, 12.02, 15.58, Z1, Z1_C, doors=[(12.90, 14.70)])
    # East Wing North (Housing Operations Open Office + 2 Director Offices)
    add_partition(g_int, g_glass, "U", 15.70, 27.00, U_EN - IN, Z1, Z1_C,
                  doors=[(28.40, 30.20)], glass_bays=[(31.00, 34.00, Z1 + 0.85, Z1 + 2.40), (35.80, 41.40, Z1 + 0.85, Z1 + 2.40)])
    add_partition(g_int, g_glass, "V", 27.00, 15.77, V_NE - IN, Z1, Z1_C, doors=[(18.40, 19.60)])
    # 2 Private Director Offices along East wall (u=37.40..42.36, split at v=21.30)
    add_partition(g_int, g_glass, "V", 37.40, 15.77, V_NE - IN, Z1, Z1_C,
                  doors=[(17.40, 18.45), (23.20, 24.25)], glass_bays=[(19.00, 20.80, Z1 + 0.85, Z1 + 2.35), (24.80, 26.60, Z1 + 0.85, Z1 + 2.35)])
    add_partition(g_int, g_glass, "U", 21.30, 37.47, U_EN - IN, Z1, Z1_C)
    # East Wing South (Breakroom/Kitchenette + Dining Admin + SE Stairwell)
    add_partition(g_int, g_glass, "U", 11.90, 27.00, U_ES - IN, Z1, Z1_C,
                  doors=[(28.80, 30.60), (37.20, 38.40)], glass_bays=[(31.40, 34.80, Z1 + 0.85, Z1 + 2.40)])
    add_partition(g_int, g_glass, "V", 27.00, V_SN + IN, 11.83, Z1, Z1_C)
    add_partition(g_int, g_glass, "V", 35.50, 3.50, 11.83, Z1, Z1_C)
    # SE Egress Stairwell enclosure (u=39.20..43.54, v=-3.45..3.50)
    add_partition(g_int, g_glass, "V", 39.20, V_SE + IN, 3.50, Z1, Z1_C, doors=[(1.20, 2.30)])
    add_partition(g_int, g_glass, "U", 3.50, 39.27, U_ES - IN, Z1, Z1_C)

    # --- 1F STAIRWELLS (Main Open-Return Stairwell + SE Egress Stairwell) ---
    add_stairwell(g_int, g_glass, 15.05, 22.55, 19.65, 27.05, Z1, Z_2_FLR, glass_rail=True)
    add_stairwell(g_int, g_glass, 39.30, 43.45, -3.35, 3.35,  Z1, Z_2_FLR, glass_rail=False)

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
    # Coffee Table & Side Table
    g_furn.add_box(5.30, 7.30, 10.45, 11.20, Z1 + 0.40, Z1 + 0.45, "SM_Walnut")
    for tu in (5.42, 7.18):
        for tv in (10.55, 11.10):
            g_furn.add_box(tu - 0.025, tu + 0.025, tv - 0.025, tv + 0.025, Z1 + 0.012, Z1 + 0.40, "SM_DeskSteel")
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
    # 6 Creative Open Workstations + Central Layout Table + Director's Office (u=11.45..14.85)
    for wu in (2.30, 4.40, 6.50):
        add_workstation(g_furn, wu, 24.40, Z1, facing="S", divider=True, top_mat="SM_Maple")
        add_workstation(g_furn, wu, 25.25, Z1, facing="N", divider=True, top_mat="SM_Maple")
    # Collaborative critique table
    g_furn.add_box(2.40, 5.40, 20.80, 22.00, Z1 + 0.72, Z1 + 0.76, "SM_LaminateWhite")
    for tu in (2.55, 5.25):
        for tv in (20.92, 21.88):
            g_furn.add_box(tu - 0.03, tu + 0.03, tv - 0.03, tv + 0.03, Z1, Z1 + 0.72, "SM_DeskSteel")
    for cu in (3.10, 4.70):
        add_office_chair(g_furn, cu, 20.40, Z1, facing="N", seat_mat="SM_SofaSlate")
        add_office_chair(g_furn, cu, 22.40, Z1, facing="S", seat_mat="SM_SofaSlate")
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
    # L-Shaped Kitchenette Cabinetry along West wall (u=27.10..27.85, v=4.0..10.2)
    g_furn.add_box(27.10, 27.80, 4.00, 9.60, Z1, Z1 + 0.88, "SM_Walnut")
    g_furn.add_box(27.08, 27.84, 3.98, 9.62, Z1 + 0.88, Z1 + 0.93, "SM_Quartz")
    g_furn.add_box(27.10, 27.45, 4.00, 9.60, Z1 + 1.48, Z1 + 2.28, "SM_Walnut")  # Upper wall cabinets
    # Stainless Steel Refrigerator & Microwave & Sink & Coffee Maker
    g_furn.add_box(27.12, 27.98, 9.75, 10.65, Z1, Z1 + 1.88, "SM_Stainless")      # Double-door fridge
    g_furn.add_box(27.20, 27.72, 6.20, 6.85, Z1 + 0.93, Z1 + 1.28, "SM_Stainless")# Microwave
    g_furn.add_box(27.25, 27.68, 7.60, 8.30, Z1 + 0.91, Z1 + 0.94, "SM_Stainless")# Sink basin
    g_furn.add_box(27.18, 27.25, 7.93, 7.97, Z1 + 0.93, Z1 + 1.18, "SM_Chrome")   # Faucet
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

    # --- 2F INTERIOR PARTITIONS ---
    # 2F Executive Boardroom (SW: u=0.37..11.40, v=0.37..8.30)
    add_partition(g_int, g_glass, "U", 8.30, U_W + IN, 11.40, Z2, Z2_C,
                  doors=[(8.60, 10.40)], glass_bays=[(2.20, 7.60, Z2 + 0.85, Z2 + 2.40)])
    add_partition(g_int, g_glass, "V", 11.40, V_S + IN, 8.23, Z2, Z2_C)
    # 2F Admin Workroom & Restrooms (stacked cleanly over 1F!)
    add_partition(g_int, g_glass, "U", 8.30, 11.47, 14.90, Z2, Z2_C, doors=[(12.60, 13.70)])
    add_partition(g_int, g_glass, "V", 14.90, V_S + IN, 8.23, Z2, Z2_C)
    add_partition(g_int, g_glass, "U", 8.30, 14.97, 22.65, Z2, Z2_C, doors=[(16.20, 17.25), (20.15, 21.20)])
    add_partition(g_int, g_glass, "V", 22.65, V_S + IN, 8.23, Z2, Z2_C)
    # 2F Executive Offices Suite (NW: 4 Executive Offices along West & North windows!)
    add_partition(g_int, g_glass, "U", 15.70, U_W + IN, 14.90, Z2, Z2_C,
                  doors=[(3.60, 4.65), (8.60, 9.65), (12.40, 13.45)],
                  glass_bays=[(1.60, 3.20, Z2 + 0.85, Z2 + 2.35), (6.00, 8.20, Z2 + 0.85, Z2 + 2.35)])
    add_partition(g_int, g_glass, "V", 5.80, 15.77, V_NW - IN, Z2, Z2_C)
    add_partition(g_int, g_glass, "V", 11.40, 15.77, V_NW - IN, Z2, Z2_C)
    add_partition(g_int, g_glass, "V", 14.90, 15.77, V_NW - IN, Z2, Z2_C)
    add_partition(g_int, g_glass, "U", 23.40, U_W + IN, 5.73, Z2, Z2_C, doors=[(4.40, 5.45)])
    # 2F Elevator Core (stacked over 1F)
    add_partition(g_int, g_glass, "V", 15.00, 15.70, 19.25, Z2, Z2_C)
    add_partition(g_int, g_glass, "V", 18.40, 15.70, 19.25, Z2, Z2_C)
    add_partition(g_int, g_glass, "U", 19.25, 15.07, 18.33, Z2, Z2_C)
    add_partition(g_int, g_glass, "U", 15.70, 15.07, 18.33, Z2, Z2_C, doors=[(16.10, 17.30)])
    g_furn.add_box(16.15, 16.71, 15.66, 15.74, Z2, Z2 + 2.12, "SM_Stainless")
    g_furn.add_box(16.73, 17.25, 15.66, 15.74, Z2, Z2 + 2.12, "SM_Stainless")
    # 2F East Wing North (ResLife Open Office + 2 Manager Offices)
    add_partition(g_int, g_glass, "U", 15.70, 27.00, U_EN - IN, Z2, Z2_C,
                  doors=[(28.40, 30.20)], glass_bays=[(31.00, 34.00, Z2 + 0.85, Z2 + 2.40), (35.80, 41.40, Z2 + 0.85, Z2 + 2.40)])
    add_partition(g_int, g_glass, "V", 27.00, 15.77, V_NE - IN, Z2, Z2_C, doors=[(18.40, 19.60)])
    add_partition(g_int, g_glass, "V", 37.40, 15.77, V_NE - IN, Z2, Z2_C,
                  doors=[(17.40, 18.45), (23.20, 24.25)], glass_bays=[(19.00, 20.80, Z2 + 0.85, Z2 + 2.35)])
    add_partition(g_int, g_glass, "U", 21.30, 37.47, U_EN - IN, Z2, Z2_C)
    # 2F East Wing South (Large Training & Seminar Room + SE Stairwell)
    add_partition(g_int, g_glass, "U", 11.90, 27.00, U_ES - IN, Z2, Z2_C,
                  doors=[(28.80, 30.60), (37.20, 38.40)], glass_bays=[(31.40, 36.40, Z2 + 0.85, Z2 + 2.40)])
    add_partition(g_int, g_glass, "V", 27.00, V_SN + IN, 11.83, Z2, Z2_C)
    add_partition(g_int, g_glass, "V", 39.20, V_SE + IN, 3.50, Z2, Z2_C, doors=[(1.20, 2.30)])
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

    # 2. 2F EXECUTIVE RECEPTION & GALLERY LANDING (West: u=1.4..14.0, v=8.6..15.4)
    add_sofa(g_furn, 4.20, 9.50, Z2, 2.20, 0.84, facing="N", mat="SM_SofaCharcoal", pillow_mat="SM_SofaGold")
    add_sofa(g_furn, 7.60, 9.50, Z2, 1.90, 0.84, facing="N", mat="SM_SofaSlate", pillow_mat="SM_SofaGold")
    g_furn.add_box(4.80, 6.80, 10.50, 11.20, Z2 + 0.40, Z2 + 0.45, "SM_Walnut")
    add_potted_plant(g_furn, 1.60, 9.20, Z2, 1.45)
    add_potted_plant(g_furn, 1.60, 15.00, Z2, 1.35)
    add_troffer(g_furn, "LT_2F_ExecRec", 6.20, 10.30, Z_2_CLG, 1.40, 0.45, 160.0, pendant=True)
    add_troffer(g_furn, "LT_2F_Gallery", 4.60, 13.80, Z_2_CLG, 1.40, 0.45, 155.0, pendant=True)

    # 3. 2F EXECUTIVE OFFICES (4 suites in NW Wing)
    for ox, oy, ofac in [(3.00, 18.60, "E"), (3.00, 24.40, "S"), (8.60, 23.20, "S"), (13.10, 23.20, "S")]:
        add_workstation(g_furn, ox, oy, Z2, facing=ofac, w=1.80, d=0.84, divider=False, top_mat="SM_Walnut")
    add_bookcase(g_furn, 5.30, 5.70, 17.00, 20.20, Z2)
    add_bookcase(g_furn, 10.90, 11.30, 21.80, 25.40, Z2)
    add_troffer(g_furn, "LT_2F_ExOff_1", 3.10, 18.60, Z_2_CLG, 1.20, 0.60, 145.0)
    add_troffer(g_furn, "LT_2F_ExOff_2", 3.10, 24.40, Z_2_CLG, 1.20, 0.60, 145.0)
    add_troffer(g_furn, "LT_2F_ExOff_3", 8.60, 21.80, Z_2_CLG, 1.20, 0.60, 150.0)
    add_troffer(g_furn, "LT_2F_ExOff_4", 13.10, 21.80, Z_2_CLG, 1.20, 0.60, 145.0)

    # 4. 2F RESTROOMS (stacked over 1F!) & 2F NORTH HUDDLE LOUNGE
    add_restroom_pair(g_int, g_furn, g_glass, 14.97, 22.58, V_S + IN, 8.23, Z2, Z_2_CLG, "2F")
    add_sofa(g_furn, 24.90, 21.40, Z2, 2.00, 0.84, facing="S", mat="SM_SofaGold", pillow_mat="SM_SofaCharcoal")
    g_furn.add_box(24.30, 25.50, 19.90, 20.60, Z2 + 0.42, Z2 + 0.46, "SM_Walnut")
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
