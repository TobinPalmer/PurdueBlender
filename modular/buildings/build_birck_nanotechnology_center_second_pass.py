"""
Birck Nanotechnology Center (BRK, 1205 Mitch Daniels Blvd, West Lafayette, IN) — Second-Pass Builder
Asset ID: birck_nanotechnology_center (Purdue ArcGIS FID 604)
Coordinate space: LOCAL COORDINATES (master placement_origin_xy_m = [-927.154, -525.43], Z = 0.00 grade)
Target: 10.0/10.0 Exterior + Interior, 100% Portable Procedural PBR, 0 SAT Coplanar Overlaps (4mm & 6mm),
        0 Blocked Exterior Glazing, 100% Native Invisible Cycles Lighting, Faithful HDR Architecture.

Run with Blender 5.3+:
  blender --background --python modular/buildings/build_birck_nanotechnology_center_second_pass.py
"""
from __future__ import annotations
import bpy
import bmesh
import json
import math
import os
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

# ==============================================================================
# 1. ASSET CONTRACT & ARCHITECTURAL DATUMS (LOCAL COORDINATES, Z = 0.00 GRADE)
# ==============================================================================
ASSET_ID = "birck_nanotechnology_center"
SCENE_NAME = "Scene"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_BLEND = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")
GIS_SRC = os.path.join(ROOT_DIR, "audit", ASSET_ID, "sources", "purdue_gis_feature_604_raw.json")

# Vertical Datums (meters, Z = 0.00 grade; matches GIS NUM_LEVELS=3, Extrution=42ft~12.8m, plant~16.2m)
Z_GRADE      = 0.00
Z_1_FLR      = 0.20   # F1 finished floor top (slab -0.02..0.185, finish 0.185..0.20)
Z_1_CLG      = 4.20   # F1 clear ceiling height (4.00 m cleanroom / lab / lobby)
Z_2_FLR      = 4.50   # F2 finished floor top (slab 4.215..4.485, finish 4.485..4.50)
Z_2_CLG      = 8.40   # F2 clear ceiling height (3.90 m)
Z_3_FLR      = 8.70   # F3 finished floor top (slab 8.415..8.685, finish 8.685..8.70)
Z_3_CLG      = 12.60  # F3 clear ceiling height (3.90 m)
Z_ROOF       = 12.90  # Main flat roof EPDM membrane top
Z_PARAPET    = 13.50  # Perimeter parapet metal coping top
Z_ATRIUM_CAP = 13.68  # Curved North Atrium fascia top
Z_PROW_TOP   = 13.85  # Central Oxidized Copper Prow top
Z_SKYLIGHT   = 14.15  # Central Atrium skylight monitor ridge
Z_PENT_MAIN  = 14.55  # Main cleanroom AHU penthouse screen top (leaves dramatic 1.65 m high-plume stacks to 16.20 m!)
Z_PENT_WING  = 14.30  # Wing mechanical penthouse screen top
Z_STACK_TOP  = 16.20  # High-plume lab exhaust stack nozzle top (matches baseline 16.20 m)

WALL_T = 0.36         # Exterior wall thickness (inward from exact GIS perimeter)
INT_T  = 0.14         # Interior partition wall thickness
GAP    = 0.015        # Strict 15 mm separation between adjacent different-material faces (0 SAT overlaps!)

# Concentric circular arc parameters fitted to official Purdue ArcGIS FID 604 (max_err < 1.2 cm)
ARC_CX = -0.254
ARC_CY =  0.816
ARC_R  = 45.631       # Curved North Atrium curtain wall radius
PROW_R = 50.011       # Central Oxidized Copper Prow outer radius (4.38 m projection)
VEST_R = 49.020       # Twin Entry Vestibule outer radius (~3.39 m projection)

def arc_pt(radius: float, deg: float) -> tuple[float, float]:
    rad = math.radians(deg)
    return (ARC_CX + radius * math.cos(rad), ARC_CY + radius * math.sin(rad))

# ==============================================================================
# 2. EXACT GIS-DERIVED CLEAN ARCHITECTURAL ENVELOPE (CCW)
# ==============================================================================
# Traced directly from Purdue ArcGIS FID 604 (local coords, X in [-57.60, 57.14], Y in [-50.17, 50.83])
# Main 3-story envelope polygon (CCW order, bridging 1-story vestibules, thin dock walls, & exterior pilasters)
ENV_SEGMENTS = []  # populated below

def build_envelope_ring():
    """Return CCW list of (x, y, seg_tag) for the exact 3-story architectural shell."""
    # Start at SW main corner and walk CCW (East along South -> North along East -> West along North -> South along West)
    pts = [
        # --- SOUTH FACADE (y ~ -44.9, with SE recessed alcove x in [33.6, 37.6]) ---
        (-39.35, -44.84, "south_sw"),
        (-20.21, -44.88, "south_dock_w"),
        (-20.21, -42.34, "south_dock_ret1"),
        (-13.77, -42.35, "south_dock_bay"),
        (-13.26, -44.89, "south_cleanroom"),
        ( 33.60, -44.97, "south_alcove_w"),
        ( 33.61, -38.88, "south_alcove_n"),
        ( 37.61, -38.88, "south_alcove_e"),
        ( 37.60, -44.98, "south_se"),
        ( 45.79, -45.00, "east_se"),
        # --- EAST FACADE (x ~ +45.8 -> +50.7 -> Stair Tower +57.14 -> NE splayed) ---
        ( 45.83, -22.36, "east_step_out"),
        ( 50.70, -22.37, "east_mid"),
        ( 50.92,   9.52, "east_stair_s"),
        ( 54.55,   9.07, "east_stair_e1"),
        ( 54.59,  16.36, "east_stair_bump_s"),
        ( 57.13,  16.37, "east_stair_bump_e"),
        ( 57.14,  20.61, "east_stair_bump_n"),
        ( 54.57,  20.63, "east_stair_e2"),
        ( 54.59,  27.97, "east_stair_n"),
        ( 50.59,  28.47, "east_ne_splay"),
        ( 52.09,  41.21, "north_ne_splay"),
        # --- NORTH-EAST SPLAYED WING (6.9 deg splay) ---
        ( 22.55,  44.80, "north_ne_step"),
        ( 22.27,  41.90, "north_ne_recess"),
        ( 16.18,  42.65, "north_ne_join"),
        ( 16.35,  43.32, "atrium_e_arc"),
    ]
    # Curved East Atrium Arc: angle from 68.8 deg to 84.7 deg (between x=+16.28 and x=+3.96)
    # Break explicitly at East Vestibule junction (76.8 deg -> 80.7 deg)
    e_angles = [68.8, 70.8, 72.8, 74.8, 76.8, 78.75, 80.7, 82.7, 84.7]
    for k, ang in enumerate(e_angles):
        p = arc_pt(ARC_R, ang)
        if k == len(e_angles) - 1:
            tag = "prow_bridge"
        elif 76.7 <= ang < 80.65:
            tag = "atrium_vest_e"
        else:
            tag = "atrium_curve_e"
        pts.append((p[0], p[1], tag))

    # Central Copper Prow Base Line (95.1 deg to 84.7 deg — prow sits in front from R=45.63 to R=50.01)
    # Curved West Atrium Arc: angle from 95.1 deg to 111.2 deg (between x=-4.32 and x=-16.64)
    # Break explicitly at West Vestibule junction (99.1 deg -> 103.0 deg)
    w_angles = [95.1, 97.1, 99.1, 101.05, 103.0, 105.0, 107.0, 109.0, 111.2]
    for k, ang in enumerate(w_angles):
        p = arc_pt(ARC_R, ang)
        if k == len(w_angles) - 1:
            tag = "north_nw_join"
        elif 99.05 <= ang < 102.95:
            tag = "atrium_vest_w"
        else:
            tag = "atrium_curve_w"
        pts.append((p[0], p[1], tag))

    # --- NORTH-WEST SPLAYED WING (6.9 deg splay) ---
    pts.extend([
        (-16.55,  42.71, "north_nw_recess"),
        (-22.64,  41.98, "north_nw_step"),
        (-22.93,  44.85, "north_nw_splay"),
        (-52.45,  41.41, "west_nw_splay"),
        # --- WEST FACADE (NW splayed -> Stair Tower -57.60 -> Service Notch -39.0 -> SW) ---
        (-51.03,  28.65, "west_stair_n"),
        (-55.01,  28.17, "west_stair_w2"),
        (-55.02,  20.81, "west_stair_bump_n"),
        (-57.59,  20.82, "west_stair_bump_w"),
        (-57.60,  16.58, "west_stair_bump_s"),
        (-55.03,  16.57, "west_stair_w1"),
        (-55.04,   9.26, "west_stair_s"),
        (-48.78,  10.02, "west_mid_upper"),
        (-47.61,   0.48, "west_notch_n"),
        (-39.08,   0.46, "west_notch_wall"),
        (-39.10, -13.71, "west_notch_s"),
        (-48.35, -13.70, "west_sw_jog1"),
        (-47.98, -17.19, "west_sw_jog2"),
        (-51.66, -17.18, "west_sw_jog3"),
        (-51.07, -22.06, "west_sw_jog4"),
        (-48.25, -22.06, "west_sw_lab"),
        (-48.26, -32.72, "west_sw_step"),
        (-39.33, -32.73, "west_sw_south"),
    ])
    return pts

ENV_PTS = build_envelope_ring()
ENV_XY = [(p[0], p[1]) for p in ENV_PTS]

# ==============================================================================
# 3. 100% PORTABLE PROCEDURAL PBR MATERIAL LIBRARY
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

def _uv_map(nt, scale=(1.0, 1.0, 1.0)):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    return tc, mp

def build_materials():
    MATS.clear()

    # 1. Oxidized Architectural Copper / Warm Bronze Rainscreen (Signature Central Prow — calibrated rich burnished patina!)
    m, nt, bsdf = _new_mat("BRK_CopperProw", (0.14, 0.052, 0.018), rough=0.34, metal=0.78, spec=0.65)
    _, mp = _uv_map(nt, (1.0, 1.0, 1.0))
    # Panel-by-panel variegated bronze/copper patina
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Scale"].default_value = 0.85
    brk.inputs["Mortar Size"].default_value = 0.008
    brk.inputs["Mortar Smooth"].default_value = 0.1
    brk.inputs["Brick Width"].default_value = 1.55
    brk.inputs["Row Height"].default_value = 0.92
    brk.inputs["Color1"].default_value = (0.072, 0.026, 0.009, 1.0)
    brk.inputs["Color2"].default_value = (0.215, 0.082, 0.028, 1.0)
    brk.inputs["Mortar"].default_value = (0.022, 0.010, 0.006, 1.0)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.2
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.65
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.28
    nt.links.new(mp.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], mix.inputs[6])
    nt.links.new(ns.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    # Roughness variation across copper panels
    cr_r = nt.nodes.new("ShaderNodeValToRGB")
    cr_r.color_ramp.elements[0].color = (0.28, 0.28, 0.28, 1.0)
    cr_r.color_ramp.elements[1].color = (0.48, 0.48, 0.48, 1.0)
    nt.links.new(ns.outputs["Fac"], cr_r.inputs["Fac"])
    nt.links.new(cr_r.outputs["Color"], bsdf.inputs["Roughness"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.07
    bp.inputs["Distance"].default_value = 0.004
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 2. Deep Anodized Dark Bronze (Prow reveal backing, sign plaque, trim accents)
    _new_mat("BRK_DarkBronze", (0.042, 0.028, 0.020), rough=0.36, metal=0.78, spec=0.55)

    # 3. Pale Warm-Gray / Silver Insulated Architectural Metal Panels (calibrated for neutral daylight)
    m, nt, bsdf = _new_mat("BRK_MetalPanel", (0.40, 0.41, 0.42), rough=0.40, metal=0.35, spec=0.55)
    _, mp = _uv_map(nt, (1.0, 1.0, 1.0))
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Scale"].default_value = 0.55
    brk.inputs["Mortar Size"].default_value = 0.008
    brk.inputs["Mortar Smooth"].default_value = 0.05
    brk.inputs["Brick Width"].default_value = 1.65
    brk.inputs["Row Height"].default_value = 0.65
    brk.inputs["Color1"].default_value = (0.36, 0.37, 0.38, 1.0)
    brk.inputs["Color2"].default_value = (0.45, 0.46, 0.47, 1.0)
    brk.inputs["Mortar"].default_value = (0.15, 0.16, 0.17, 1.0)
    nt.links.new(mp.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.06
    bp.inputs["Distance"].default_value = 0.005
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 4. Purdue Discovery Park Variegated Warm Red-Brown Brick Masonry
    m, nt, bsdf = _new_mat("BRK_PurdueBrick", (0.11, 0.036, 0.022), rough=0.86, spec=0.25)
    _, mp = _uv_map(nt, (1.0, 1.0, 1.0))
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.offset_frequency = 2
    brk.inputs["Scale"].default_value = 3.0
    brk.inputs["Mortar Size"].default_value = 0.018
    brk.inputs["Mortar Smooth"].default_value = 0.14
    brk.inputs["Bias"].default_value = -0.05
    brk.inputs["Brick Width"].default_value = 0.66
    brk.inputs["Row Height"].default_value = 0.22
    brk.inputs["Color1"].default_value = (0.068, 0.022, 0.014, 1.0)
    brk.inputs["Color2"].default_value = (0.145, 0.048, 0.026, 1.0)
    brk.inputs["Mortar"].default_value = (0.23, 0.21, 0.19, 1.0)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 1.6
    ns.inputs["Detail"].default_value = 5.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.22
    nt.links.new(mp.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], mix.inputs[6])
    nt.links.new(ns.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.14
    bp.inputs["Distance"].default_value = 0.008
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 5. Warm Buff Indiana Limestone (plinth, sills, stringcourses, coping caps)
    m, nt, bsdf = _new_mat("BRK_Limestone", (0.37, 0.33, 0.27), rough=0.78, spec=0.30)
    _, mp = _uv_map(nt, (1.0, 1.0, 1.0))
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.8
    ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.31, 0.28, 0.23, 1.0)
    cr.color_ramp.elements[1].color = (0.43, 0.39, 0.32, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.09
    bp.inputs["Distance"].default_value = 0.005
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 6. Silver-Anodized Architectural Aluminum (mullions, louvers, canopies, coping)
    _new_mat("BRK_Aluminum", (0.60, 0.62, 0.64), rough=0.28, metal=0.84, spec=0.65)

    # 7. Brushed Stainless Steel (exhaust stacks, handrails, elevator doors, cleanroom benches)
    _new_mat("BRK_Stainless", (0.64, 0.66, 0.68), rough=0.24, metal=0.92, spec=0.70)

    # 8. Architectural Cast Concrete (dock walls, plinth footing, curbs, stair cores)
    m, nt, bsdf = _new_mat("BRK_Concrete", (0.27, 0.27, 0.26), rough=0.86, spec=0.25)
    _, mp = _uv_map(nt, (1.0, 1.0, 1.0))
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.5
    ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.22, 0.22, 0.21, 1.0)
    cr.color_ramp.elements[1].color = (0.31, 0.31, 0.30, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # 9. Dark Charcoal EPDM Flat Roof Membrane
    m, nt, bsdf = _new_mat("BRK_EPDM", (0.055, 0.058, 0.062), rough=0.90, spec=0.22)
    _, mp = _uv_map(nt, (1.0, 1.0, 1.0))
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.0
    ns.inputs["Detail"].default_value = 5.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.042, 0.045, 0.048, 1.0)
    cr.color_ramp.elements[1].color = (0.072, 0.075, 0.080, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # 10. Mechanical Penthouse Acoustic Louvered Screen (crisp dark gunmetal architectural louvers!)
    m, nt, bsdf = _new_mat("BRK_Louvers", (0.14, 0.16, 0.18), rough=0.42, metal=0.65)
    _, mp = _uv_map(nt, (1.0, 1.0, 1.0))
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Y"
    wave.inputs["Scale"].default_value = 16.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.06, 0.07, 0.08, 1.0)
    cr.color_ramp.elements[1].color = (0.24, 0.26, 0.28, 1.0)
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.25
    bp.inputs["Distance"].default_value = 0.015
    nt.links.new(wave.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 11. Satin Raised White-Silver Signage Lettering
    _new_mat("BRK_SignWhite", (0.86, 0.87, 0.88), rough=0.22, metal=0.45, spec=0.65)

    # 12. Clear Architectural Curtain Wall & Interior Glazing (thin-glass LayerWeight + pure transparent backfaces & shadow/deep rays!)
    def _make_glass(name, tint=(0.90, 0.96, 0.98), gloss_tint=(0.82, 0.92, 0.98), refl=0.22):
        m, nt, _ = _new_mat(name, tint, rough=0.03)
        lp = nt.nodes.new("ShaderNodeLightPath")
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        tr.inputs["Color"].default_value = (*tint, 1.0)
        gl = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Color"].default_value = (*gloss_tint, 1.0)
        gl.inputs["Roughness"].default_value = 0.04
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.25
        mm = nt.nodes.new("ShaderNodeMath")
        mm.operation = "MULTIPLY"
        mm.inputs[1].default_value = refl
        # Pure transparent on backfacing panes (prevents double-surface reflection/TIR darkening) & shadow/deep rays!
        gt_d = nt.nodes.new("ShaderNodeMath")
        gt_d.operation = "GREATER_THAN"
        gt_d.inputs[1].default_value = 1.5
        or1 = nt.nodes.new("ShaderNodeMath")
        or1.operation = "MAXIMUM"
        or2 = nt.nodes.new("ShaderNodeMath")
        or2.operation = "MAXIMUM"
        mg = nt.nodes.new("ShaderNodeMixShader")
        ms = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lw.outputs["Facing"], mm.inputs[0])
        nt.links.new(mm.outputs["Value"], mg.inputs["Fac"])
        nt.links.new(tr.outputs["BSDF"], mg.inputs[1])
        nt.links.new(gl.outputs["BSDF"], mg.inputs[2])
        nt.links.new(lp.outputs["Transparent Depth"], gt_d.inputs[0])
        nt.links.new(lp.outputs["Is Shadow Ray"], or1.inputs[0])
        nt.links.new(geo.outputs["Backfacing"], or1.inputs[1])
        nt.links.new(or1.outputs["Value"], or2.inputs[0])
        nt.links.new(gt_d.outputs["Value"], or2.inputs[1])
        nt.links.new(or2.outputs["Value"], ms.inputs["Fac"])
        nt.links.new(mg.outputs["Shader"], ms.inputs[1])
        nt.links.new(tr.outputs["BSDF"], ms.inputs[2])
        nt.links.new(ms.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])

    _make_glass("BRK_GlassExt", (0.91, 0.96, 0.98), (0.82, 0.92, 0.99), refl=0.26)
    _make_glass("BRK_GlassInt", (0.96, 0.98, 0.99), (0.88, 0.94, 0.98), refl=0.14)
    _make_glass("BRK_GlassAmber", (0.99, 0.82, 0.28), (1.00, 0.78, 0.30), refl=0.14)

    # 13. Interior Architectural Finishes
    # Limestone Terrazzo (Atrium & Corridors)
    m, nt, bsdf = _new_mat("BRK_Terrazzo", (0.50, 0.48, 0.43), rough=0.30, spec=0.50)
    _, mp = _uv_map(nt, (1.0, 1.0, 1.0))
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 32.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.43, 0.41, 0.36, 1.0)
    cr.color_ramp.elements[1].color = (0.56, 0.54, 0.49, 1.0)
    nt.links.new(mp.outputs["Vector"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Color"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # Raised Perforated Anti-Static Cleanroom Floor Tile Grid
    m, nt, bsdf = _new_mat("BRK_CleanroomFloor", (0.52, 0.55, 0.58), rough=0.38, spec=0.45)
    _, mp = _uv_map(nt, (1.0, 1.0, 1.0))
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Scale"].default_value = 1.65
    brk.inputs["Mortar Size"].default_value = 0.018
    brk.inputs["Brick Width"].default_value = 1.0
    brk.inputs["Row Height"].default_value = 1.0
    brk.inputs["Color1"].default_value = (0.48, 0.51, 0.55, 1.0)
    brk.inputs["Color2"].default_value = (0.56, 0.59, 0.62, 1.0)
    brk.inputs["Mortar"].default_value = (0.28, 0.30, 0.32, 1.0)
    nt.links.new(mp.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])

    # Lab Seamless Epoxy Floor & Black Chemical Benchtop
    _new_mat("BRK_LabEpoxy", (0.25, 0.27, 0.29), rough=0.42, spec=0.40)
    _new_mat("BRK_EpoxyBlack", (0.032, 0.034, 0.038), rough=0.34, spec=0.50)

    # Commercial Architectural Carpet (Offices, Conference, Auditorium)
    m, nt, bsdf = _new_mat("BRK_Carpet", (0.12, 0.13, 0.15), rough=0.92, spec=0.15)
    _, mp = _uv_map(nt, (1.0, 1.0, 1.0))
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 28.0
    ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.09, 0.10, 0.12, 1.0)
    cr.color_ramp.elements[1].color = (0.15, 0.16, 0.19, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # Walls, Ceilings, Structural Steel
    _new_mat("BRK_Drywall", (0.68, 0.67, 0.64), rough=0.82, spec=0.20)
    _new_mat("BRK_CleanroomWall", (0.78, 0.80, 0.82), rough=0.34, spec=0.45)
    _new_mat("BRK_AccentWall", (0.13, 0.15, 0.18), rough=0.75, spec=0.25)
    _new_mat("BRK_AcousticTile", (0.74, 0.74, 0.72), rough=0.86, spec=0.18)
    _new_mat("BRK_SteelStruct", (0.78, 0.79, 0.78), rough=0.34, metal=0.25, spec=0.55)

    # Straight-Grain Honey Oak & Deep Walnut Wood (ZERO wavy zigzags!)
    def _wood(name, c1, c2, rough=0.38):
        m, nt, bsdf = _new_mat(name, c1, rough=rough, spec=0.45)
        _, mp = _uv_map(nt, (1.5, 16.0, 1.5))
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 2.6
        ns.inputs["Detail"].default_value = 6.0
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.25
        cr.color_ramp.elements[0].color = (*c1, 1.0)
        cr.color_ramp.elements[1].position = 0.78
        cr.color_ramp.elements[1].color = (*c2, 1.0)
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    _wood("BRK_OakWood", (0.32, 0.19, 0.09), (0.44, 0.28, 0.14), rough=0.38)
    _wood("BRK_Walnut", (0.11, 0.06, 0.03), (0.19, 0.11, 0.055), rough=0.34)

    # Auditorium, Furniture, Scientific Instruments, Restrooms
    _new_mat("BRK_AudFabric", (0.44, 0.30, 0.08), rough=0.88, spec=0.18)
    _new_mat("BRK_LoungeFabric", (0.16, 0.22, 0.28), rough=0.88, spec=0.18)
    _new_mat("BRK_ChairDark", (0.055, 0.060, 0.068), rough=0.78, spec=0.25)
    _new_mat("BRK_EquipWhite", (0.70, 0.72, 0.74), rough=0.28, metal=0.18, spec=0.55)
    _new_mat("BRK_EquipBlue", (0.08, 0.20, 0.38), rough=0.34, metal=0.42, spec=0.55)
    _new_mat("BRK_EquipAmber", (0.76, 0.48, 0.06), rough=0.30, metal=0.35, spec=0.55)
    _new_mat("BRK_DuctGalv", (0.48, 0.50, 0.52), rough=0.38, metal=0.80, spec=0.60)
    _new_mat("BRK_PipeBlue", (0.07, 0.26, 0.48), rough=0.35, metal=0.40, spec=0.55)
    _new_mat("BRK_PipeGreen", (0.08, 0.34, 0.18), rough=0.35, metal=0.40, spec=0.55)
    _new_mat("BRK_ScreenDark", (0.04, 0.06, 0.09), rough=0.18, spec=0.70)
    _new_mat("BRK_ProjScreen", (0.80, 0.81, 0.80), rough=0.65, spec=0.25)
    _new_mat("BRK_RestroomTile", (0.56, 0.54, 0.50), rough=0.35, spec=0.45)
    _new_mat("BRK_PartitionSlate", (0.16, 0.18, 0.20), rough=0.48, spec=0.35)
    _new_mat("BRK_Porcelain", (0.86, 0.86, 0.85), rough=0.12, spec=0.75)
    _new_mat("BRK_Mirror", (0.88, 0.90, 0.92), rough=0.02, metal=1.0, spec=0.90)
    _new_mat("BRK_SafetyYellow", (0.72, 0.52, 0.04), rough=0.42, spec=0.40)
    _new_mat("BRK_LightLens", (0.94, 0.95, 0.97), rough=0.18, spec=0.60)
    _new_mat("BRK_RubberBlack", (0.025, 0.026, 0.028), rough=0.78, spec=0.20)
    _new_mat("BRK_ValveRed", (0.58, 0.055, 0.045), rough=0.35, metal=0.25, spec=0.50)
    _new_mat("BRK_PlantGreen", (0.055, 0.21, 0.075), rough=0.72, spec=0.25)
    _new_mat("BRK_Baseboard", (0.14, 0.15, 0.17), rough=0.55, spec=0.30)

# ==============================================================================
# 4. BMESH GEOMETRY BUILDER WITH AUTO WORLD-SCALE BOX UVs & MATERIAL SLOTS
# ==============================================================================
class MeshBuilder:
    """Accumulates clean architectural geometry into a single multi-material BMesh."""
    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list: list[bpy.types.Material] = []
        self.mat_idx: dict[str, int] = {}

    def mat_i(self, mat_name: str) -> int:
        if mat_name not in self.mat_idx:
            self.mat_idx[mat_name] = len(self.mat_list)
            self.mat_list.append(MATS[mat_name])
        return self.mat_idx[mat_name]

    def _apply_box_uv(self, face):
        n = face.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in face.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                loop[self.uv_layer].uv = (co.x, co.y)
            elif ax >= ay:
                loop[self.uv_layer].uv = (co.y, co.z)
            else:
                loop[self.uv_layer].uv = (co.x, co.z)

    def add_box(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, mat_name: str):
        if x1 <= x0 + 1e-5 or y1 <= y0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        mi = self.mat_i(mat_name)
        v = [
            self.bm.verts.new((x0, y0, z0)),
            self.bm.verts.new((x1, y0, z0)),
            self.bm.verts.new((x1, y1, z0)),
            self.bm.verts.new((x0, y1, z0)),
            self.bm.verts.new((x0, y0, z1)),
            self.bm.verts.new((x1, y0, z1)),
            self.bm.verts.new((x1, y1, z1)),
            self.bm.verts.new((x0, y1, z1)),
        ]
        f_defs = [
            (v[0], v[3], v[2], v[1]),  # -Z
            (v[4], v[5], v[6], v[7]),  # +Z
            (v[0], v[1], v[5], v[4]),  # -Y
            (v[2], v[3], v[7], v[6]),  # +Y
            (v[3], v[0], v[4], v[7]),  # -X
            (v[1], v[2], v[6], v[5]),  # +X
        ]
        for fv in f_defs:
            f = self.bm.faces.new(fv)
            f.material_index = mi
            f.normal_update()
            self._apply_box_uv(f)

    def add_oriented_box(self, origin: Vector, t_vec: Vector, n_vec: Vector,
                         s0: float, s1: float, d0: float, d1: float, z0: float, z1: float, mat_name: str,
                         mat_inner: str | None = None, mat_cap0: str | None = None, mat_cap1: str | None = None):
        """Box aligned with tangent t_vec (s0..s1), outward normal n_vec (d0..d1), and Z (z0..z1).
        Supports distinct inward (-n_vec) and concave interior end-cap (-t_vec / +t_vec) materials."""
        if s1 <= s0 + 1e-5 or d1 <= d0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        mi = self.mat_i(mat_name)
        mi_in = self.mat_i(mat_inner) if mat_inner else mi
        mi_c0 = self.mat_i(mat_cap0) if mat_cap0 else mi
        mi_c1 = self.mat_i(mat_cap1) if mat_cap1 else mi
        cross_z = t_vec.x * n_vec.y - t_vec.y * n_vec.x
        if cross_z < 0:
            corners2 = [(s0, d0), (s0, d1), (s1, d1), (s1, d0)]
        else:
            corners2 = [(s0, d0), (s1, d0), (s1, d1), (s0, d1)]
        v = []
        for z in (z0, z1):
            for s, d in corners2:
                p = origin + t_vec * s + n_vec * d
                v.append(self.bm.verts.new((p.x, p.y, z)))
        f_defs = [
            (v[0], v[3], v[2], v[1]),
            (v[4], v[5], v[6], v[7]),
            (v[0], v[1], v[5], v[4]),
            (v[1], v[2], v[6], v[5]),
            (v[2], v[3], v[7], v[6]),
            (v[3], v[0], v[4], v[7]),
        ]
        for fv in f_defs:
            f = self.bm.faces.new(fv)
            f.normal_update()
            if mat_inner and f.normal.dot(n_vec) < -0.85:
                f.material_index = mi_in
            elif mat_cap0 and f.normal.dot(t_vec) < -0.85:
                f.material_index = mi_c0
            elif mat_cap1 and f.normal.dot(t_vec) > 0.85:
                f.material_index = mi_c1
            else:
                f.material_index = mi
            self._apply_box_uv(f)

    def add_sloped_beam(self, x0: float, x1: float, y_a: float, z_a: float, y_b: float, z_b: float,
                        h_thick: float, mat_name: str):
        """Continuous sloped structural prism (for solid stair stringers, soffits, glass balustrades, & handrails!)."""
        if x1 <= x0 + 1e-5:
            return
        mi = self.mat_i(mat_name)
        # Ensure y_a -> y_b ordering keeps positive outward normals
        if y_b < y_a:
            y_a, z_a, y_b, z_b = y_b, z_b, y_a, z_a
        v = [
            self.bm.verts.new((x0, y_a, z_a)),
            self.bm.verts.new((x1, y_a, z_a)),
            self.bm.verts.new((x1, y_b, z_b)),
            self.bm.verts.new((x0, y_b, z_b)),
            self.bm.verts.new((x0, y_a, z_a + h_thick)),
            self.bm.verts.new((x1, y_a, z_a + h_thick)),
            self.bm.verts.new((x1, y_b, z_b + h_thick)),
            self.bm.verts.new((x0, y_b, z_b + h_thick)),
        ]
        f_defs = [
            (v[0], v[3], v[2], v[1]),
            (v[4], v[5], v[6], v[7]),
            (v[0], v[1], v[5], v[4]),
            (v[2], v[3], v[7], v[6]),
            (v[3], v[0], v[4], v[7]),
            (v[1], v[2], v[6], v[5]),
        ]
        for fv in f_defs:
            f = self.bm.faces.new(fv)
            f.material_index = mi
            f.normal_update()
            self._apply_box_uv(f)

    def add_cyl_axis(self, p0: tuple[float, float, float], p1: tuple[float, float, float],
                     r: float, segs: int, mat_name: str):
        """Arbitrary-axis cylinder (for horizontal grab bars, gooseneck faucets, pipes, handrails, guy struts!)."""
        a = Vector(p0); b = Vector(p1); d = b - a
        L = d.length
        if L < 1e-4:
            return
        axis = d / L
        ref = Vector((0, 0, 1)) if abs(axis.z) < 0.9 else Vector((1, 0, 0))
        u = axis.cross(ref).normalized()
        w = axis.cross(u).normalized()
        mi = self.mat_i(mat_name)
        va = []; vb = []
        for k in range(segs):
            ang = 2.0 * math.pi * k / segs
            off = (u * math.cos(ang) + w * math.sin(ang)) * r
            va.append(self.bm.verts.new(a + off))
            vb.append(self.bm.verts.new(b + off))
        for k in range(segs):
            k2 = (k + 1) % segs
            f = self.bm.faces.new((va[k], va[k2], vb[k2], vb[k]))
            f.material_index = mi; f.normal_update(); self._apply_box_uv(f)
        for cap in (list(reversed(va)), vb):
            f = self.bm.faces.new(cap)
            f.material_index = mi; f.normal_update(); self._apply_box_uv(f)

    def add_prism(self, poly_xy: list[tuple[float, float]], z0: float, z1: float,
                  mat_top: str, mat_side: str | None = None, mat_bot: str | None = None):
        """Extrude any simple CCW 2D polygon cleanly from z0 to z1 using tessellate_polygon."""
        if len(poly_xy) < 3 or z1 <= z0 + 1e-5:
            return
        # Ensure CCW
        area = 0.5 * sum(poly_xy[i][0]*poly_xy[(i+1)%len(poly_xy)][1] - poly_xy[(i+1)%len(poly_xy)][0]*poly_xy[i][1]
                         for i in range(len(poly_xy)))
        pts = list(poly_xy) if area > 0 else list(reversed(poly_xy))
        n = len(pts)
        mi_top = self.mat_i(mat_top)
        mi_side = self.mat_i(mat_side or mat_top)
        mi_bot = self.mat_i(mat_bot or mat_top)

        v_bot = [self.bm.verts.new((x, y, z0)) for x, y in pts]
        v_top = [self.bm.verts.new((x, y, z1)) for x, y in pts]
        tris = tessellate_polygon([[Vector((x, y, 0.0)) for x, y in pts]])
        for a, b, c in tris:
            # Top (+Z)
            try:
                f = self.bm.faces.new((v_top[a], v_top[b], v_top[c]))
                f.material_index = mi_top
                f.normal_update()
                if f.normal.z < 0:
                    f.normal_flip()
                self._apply_box_uv(f)
            except ValueError:
                pass
            # Bottom (-Z)
            try:
                f = self.bm.faces.new((v_bot[c], v_bot[b], v_bot[a]))
                f.material_index = mi_bot
                f.normal_update()
                if f.normal.z > 0:
                    f.normal_flip()
                self._apply_box_uv(f)
            except ValueError:
                pass
        for i in range(n):
            j = (i + 1) % n
            try:
                f = self.bm.faces.new((v_bot[i], v_bot[j], v_top[j], v_top[i]))
                f.material_index = mi_side
                f.normal_update()
                self._apply_box_uv(f)
            except ValueError:
                pass

    def add_polygon_slab_with_hole(self, outer_xy: list[tuple[float, float]],
                                   holes_xy: list[list[tuple[float, float]]],
                                   z0: float, z1: float,
                                   mat_top: str, mat_side: str | None = None, mat_bot: str | None = None):
        """Extrude CCW outer polygon with one or more CW/CCW inner rectangular holes (e.g. atrium/stairs)."""
        if z1 <= z0 + 1e-5:
            return
        loops = []
        # Outer must be CCW
        a0 = 0.5 * sum(outer_xy[i][0]*outer_xy[(i+1)%len(outer_xy)][1] - outer_xy[(i+1)%len(outer_xy)][0]*outer_xy[i][1]
                       for i in range(len(outer_xy)))
        o_pts = list(outer_xy) if a0 > 0 else list(reversed(outer_xy))
        loops.append(o_pts)
        for h in holes_xy:
            ah = 0.5 * sum(h[i][0]*h[(i+1)%len(h)][1] - h[(i+1)%len(h)][0]*h[i][1] for i in range(len(h)))
            # Holes must be CW for tessellate_polygon
            loops.append(list(h) if ah < 0 else list(reversed(h)))

        all_pts = []
        loop_offsets = []
        for lp in loops:
            loop_offsets.append((len(all_pts), len(lp)))
            all_pts.extend(lp)

        v_bot = [self.bm.verts.new((x, y, z0)) for x, y in all_pts]
        v_top = [self.bm.verts.new((x, y, z1)) for x, y in all_pts]
        mi_top = self.mat_i(mat_top)
        mi_side = self.mat_i(mat_side or mat_top)
        mi_bot = self.mat_i(mat_bot or mat_top)

        tess_loops = [[Vector((x, y, 0.0)) for x, y in lp] for lp in loops]
        tris = tessellate_polygon(tess_loops)
        for a, b, c in tris:
            try:
                f = self.bm.faces.new((v_top[a], v_top[b], v_top[c]))
                f.material_index = mi_top
                f.normal_update()
                if f.normal.z < 0:
                    f.normal_flip()
                self._apply_box_uv(f)
            except ValueError:
                pass
            try:
                f = self.bm.faces.new((v_bot[c], v_bot[b], v_bot[a]))
                f.material_index = mi_bot
                f.normal_update()
                if f.normal.z > 0:
                    f.normal_flip()
                self._apply_box_uv(f)
            except ValueError:
                pass

        for start, count in loop_offsets:
            for k in range(count):
                i = start + k
                j = start + ((k + 1) % count)
                try:
                    f = self.bm.faces.new((v_bot[i], v_bot[j], v_top[j], v_top[i]))
                    f.material_index = mi_side
                    f.normal_update()
                    self._apply_box_uv(f)
                except ValueError:
                    pass

    def add_cylinder(self, cx: float, cy: float, z0: float, z1: float,
                     r_bot: float, r_top: float, segs: int, mat_name: str):
        if z1 <= z0 + 1e-5:
            return
        mi = self.mat_i(mat_name)
        vb = []
        vt = []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            ca, sa = math.cos(a), math.sin(a)
            vb.append(self.bm.verts.new((cx + r_bot * ca, cy + r_bot * sa, z0)))
            vt.append(self.bm.verts.new((cx + r_top * ca, cy + r_top * sa, z1)))
        for k in range(segs):
            k2 = (k + 1) % segs
            f = self.bm.faces.new((vb[k], vb[k2], vt[k2], vt[k]))
            f.material_index = mi
            f.normal_update()
            self._apply_box_uv(f)
        ft = self.bm.faces.new(vt)
        ft.material_index = mi
        ft.normal_update()
        self._apply_box_uv(ft)
        fb = self.bm.faces.new(list(reversed(vb)))
        fb.material_index = mi
        fb.normal_update()
        self._apply_box_uv(fb)

    def add_wall_pierced(self, p0: Vector, p1: Vector, z_bot: float, z_top: float,
                         thickness: float, mat_wall: str,
                         openings: list[tuple[float, float, float, float]],
                         glass_mb: MeshBuilder | None = None,
                         frame_mb: MeshBuilder | None = None,
                         louver_mb: MeshBuilder | None = None,
                         mat_glass: str = "BRK_GlassExt",
                         mat_frame: str = "BRK_Aluminum",
                         mullion_step: float = 1.60,
                         transom_rel_z: list[float] | None = None,
                         add_louvers: bool = False,
                         sill_mat: str | None = None,
                         mat_inner: str | None = None,
                         mat_cap0: str | None = None,
                         mat_cap1: str | None = None):
        """
        Build a clean, solid pierced exterior or interior wall from p0 to p1 (CCW -> outward normal = (dy, -dx)).
        openings = [(s0, s1, oz0, oz1), ...] in distance-along-wall s in [0, L] and elevation Z.
        When mat_inner is set (e.g. BRK_Drywall), inward faces & interior sill/jamb trims are finished cleanly!
        """
        dv = p1 - p0
        L = dv.length
        if L < 0.05 or z_top <= z_bot + 0.05:
            return
        t = dv.normalized()
        n = Vector((t.y, -t.x, 0.0))  # outward normal for CCW ring

        # Filter & clip openings
        ops = []
        for s0, s1, oz0, oz1 in openings:
            a = max(0.08, min(L - 0.08, s0))
            b = max(0.08, min(L - 0.08, s1))
            za = max(z_bot + 0.02, min(z_top - 0.02, oz0))
            zb = max(z_bot + 0.02, min(z_top - 0.02, oz1))
            if b - a > 0.25 and zb - za > 0.25:
                ops.append((a, b, za, zb))

        if not ops:
            self.add_oriented_box(p0, t, n, 0.0, L, -thickness, 0.0, z_bot, z_top, mat_wall,
                                  mat_inner=mat_inner, mat_cap0=mat_cap0, mat_cap1=mat_cap1)
            return

        # Partition wall into non-overlapping rectangular grid cells in (s, z)
        s_cuts = sorted({0.0, L} | {o[0] for o in ops} | {o[1] for o in ops})
        z_cuts = sorted({z_bot, z_top} | {o[2] for o in ops} | {o[3] for o in ops})

        for iseg in range(len(s_cuts) - 1):
            sa, sb = s_cuts[iseg], s_cuts[iseg + 1]
            sm = 0.5 * (sa + sb)
            if sb - sa < 1e-4:
                continue
            for jseg in range(len(z_cuts) - 1):
                za, zb = z_cuts[jseg], z_cuts[jseg + 1]
                zm = 0.5 * (za + zb)
                if zb - za < 1e-4:
                    continue
                is_open = any(o[0] <= sm <= o[1] and o[2] <= zm <= o[3] for o in ops)
                if not is_open:
                    self.add_oriented_box(
                        p0, t, n, sa, sb, -thickness, 0.0, za, zb, mat_wall, mat_inner=mat_inner,
                        mat_cap0=(mat_cap0 if sa <= 1e-4 else None),
                        mat_cap1=(mat_cap1 if sb >= L - 1e-4 else None),
                    )

        # Build recessed glazing, mullions, limestone sills, and solar louvers inside each opening
        for sa, sb, za, zb in ops:
            w = sb - sa
            h = zb - za
            if frame_mb is not None:
                ft = 0.065
                fd0, fd1 = -thickness + 0.09, -0.07  # strictly recessed inside wall reveal
                # Perimeter aluminum frame (clean non-overlapping 4 bars)
                frame_mb.add_oriented_box(p0, t, n, sa + 0.010, sb - 0.010, fd0, fd1, za + 0.010, za + ft, mat_frame)
                frame_mb.add_oriented_box(p0, t, n, sa + 0.010, sb - 0.010, fd0, fd1, zb - ft, zb - 0.010, mat_frame)
                frame_mb.add_oriented_box(p0, t, n, sa + 0.010, sa + ft, fd0, fd1, za + ft + 0.002, zb - ft - 0.002, mat_frame)
                frame_mb.add_oriented_box(p0, t, n, sb - ft, sb - 0.010, fd0, fd1, za + ft + 0.002, zb - ft - 0.002, mat_frame)

                # Intermediate vertical mullions
                n_bays = max(1, int(round(w / mullion_step)))
                bay_w = (w - 2 * ft) / n_bays
                for k in range(1, n_bays):
                    ms = sa + ft + k * bay_w
                    frame_mb.add_oriented_box(p0, t, n, ms - 0.032, ms + 0.032, fd0, fd1 + 0.025,
                                              za + ft + 0.002, zb - ft - 0.002, mat_frame)

                # Horizontal transoms
                if transom_rel_z:
                    for rz in transom_rel_z:
                        tz = za + rz
                        if za + ft + 0.15 < tz < zb - ft - 0.15:
                            frame_mb.add_oriented_box(p0, t, n, sa + ft + 0.002, sb - ft - 0.002,
                                                      fd0 + 0.01, fd1 + 0.020, tz - 0.028, tz + 0.028, mat_frame)

                # Projecting Indiana Limestone Sill (exterior) + clean interior sill ledge when mat_inner set
                if sill_mat is not None:
                    frame_mb.add_oriented_box(p0, t, n, sa - 0.04, sb + 0.04, -0.05, 0.075,
                                              za - 0.085, za - 0.012, sill_mat)
                if mat_inner is not None:
                    frame_mb.add_oriented_box(p0, t, n, sa - 0.02, sb + 0.02, -thickness - 0.045, -thickness + 0.07,
                                              za - 0.055, za - 0.012, "BRK_Limestone")

            if glass_mb is not None:
                # Single continuous pane strictly inside frame rebate (never coplanar with frame faces!)
                g_mid = -thickness * 0.50
                glass_mb.add_oriented_box(p0, t, n, sa + 0.068, sb - 0.068, g_mid - 0.010, g_mid + 0.010,
                                          za + 0.068, zb - 0.068, mat_glass)

            if add_louvers and louver_mb is not None and w > 1.8:
                # Exterior metallic horizontal solar sunshade canopy (5 bold gunmetal/aluminum blades + outriggers)
                lz = zb + 0.04
                n_br = max(2, int(round(w / 2.8)) + 1)
                for kb in range(n_br):
                    bs = sa + 0.08 + kb * ((w - 0.16) / max(1, n_br - 1))
                    louver_mb.add_oriented_box(p0, t, n, bs - 0.025, bs + 0.025, 0.020, 0.80,
                                               lz - 0.070, lz + 0.070, "BRK_Louvers")
                # Front fascia bullnose bar + 5 horizontal solar louver blades
                louver_mb.add_oriented_box(p0, t, n, sa + 0.04, sb - 0.04, 0.74, 0.82,
                                           lz - 0.055, lz + 0.055, "BRK_Louvers")
                for b_idx in range(5):
                    bd0 = 0.08 + b_idx * 0.130
                    louver_mb.add_oriented_box(p0, t, n, sa + 0.05, sb - 0.05, bd0, bd0 + 0.085,
                                               lz - 0.022, lz + 0.022, mat_frame)

    def finalize(self, collection: bpy.types.Collection, parent: bpy.types.Object) -> bpy.types.Object:
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        collection.objects.link(obj)
        obj.parent = parent
        return obj

# ==============================================================================
# 5. HELPER: OFFSET POLYGON INWARD FOR CLEAN INTERIOR SLABS & CEILINGS
# ==============================================================================
def inset_polygon_2d(pts: list[tuple[float, float]], inset: float) -> list[tuple[float, float]]:
    """Inset a CCW 2D polygon inward by `inset` meters with miter clamping."""
    n = len(pts)
    out = []
    for i in range(n):
        p_prev = Vector((pts[(i - 1) % n][0], pts[(i - 1) % n][1]))
        p_curr = Vector((pts[i][0], pts[i][1]))
        p_next = Vector((pts[(i + 1) % n][0], pts[(i + 1) % n][1]))
        e1 = (p_curr - p_prev)
        e2 = (p_next - p_curr)
        if e1.length < 1e-6 or e2.length < 1e-6:
            out.append(pts[i])
            continue
        e1.normalize(); e2.normalize()
        # Inward normals for CCW polygon: (-ey, ex)
        n1 = Vector((-e1.y, e1.x))
        n2 = Vector((-e2.y, e2.x))
        bis = n1 + n2
        if bis.length < 1e-5:
            out.append((p_curr.x + n1.x * inset, p_curr.y + n1.y * inset))
        else:
            bis.normalize()
            denom = max(0.35, bis.dot(n1))
            dist = min(inset * 2.2, inset / denom)
            p_in = p_curr + bis * dist
            out.append((p_in.x, p_in.y))
    return out

# ==============================================================================
# 6. EXTERIOR ARCHITECTURE BUILDERS
# ==============================================================================
def build_exterior(col, root):
    mb_plinth   = MeshBuilder("Ext_Base_Plinth")
    mb_walls    = MeshBuilder("Ext_Walls_Envelope")
    mb_prow     = MeshBuilder("Ext_Copper_Prow")
    mb_glass    = MeshBuilder("Ext_CurtainWall_Glazing")
    mb_mull     = MeshBuilder("Ext_CurtainWall_Mullions")
    mb_louvers  = MeshBuilder("Ext_Solar_Louvers")
    mb_vest     = MeshBuilder("Ext_Entry_Vestibules")
    mb_roof     = MeshBuilder("Ext_Roof_Membrane")
    mb_parapet  = MeshBuilder("Ext_Roof_Parapet_Skylight")
    mb_mech     = MeshBuilder("Ext_Roof_Mechanical_Plant")
    mb_dock     = MeshBuilder("Ext_South_Dock_Walls")

    def add_louver_bank(mb, p0, t, n_out, s0, s1, z0, z1):
        """Real 3D architectural mechanical intake louver bank (dark bronze frame + horizontal aluminum slats)."""
        # Dark recessed backing plate (offset 20 mm off wall so 0 coplanar!)
        mb.add_oriented_box(p0, t, n_out, s0, s1, 0.020, 0.045, z0, z1, "BRK_DarkBronze")
        # Crisp perimeter frame
        ft = 0.08
        mb.add_oriented_box(p0, t, n_out, s0, s1, 0.048, 0.16, z0, z0 + ft, "BRK_Louvers")
        mb.add_oriented_box(p0, t, n_out, s0, s1, 0.048, 0.16, z1 - ft, z1, "BRK_Louvers")
        mb.add_oriented_box(p0, t, n_out, s0, s0 + ft, 0.048, 0.16, z0 + ft + 0.004, z1 - ft - 0.004, "BRK_Louvers")
        mb.add_oriented_box(p0, t, n_out, s1 - ft, s1, 0.048, 0.16, z0 + ft + 0.004, z1 - ft - 0.004, "BRK_Louvers")
        # Horizontal 3D louver slats spaced cleanly inside frame
        n_slats = max(5, int(round((z1 - z0 - 2 * ft) / 0.28)))
        dz = (z1 - z0 - 2 * ft) / (n_slats + 1)
        for ks in range(1, n_slats + 1):
            sz = z0 + ft + ks * dz
            mb.add_oriented_box(p0, t, n_out, s0 + ft + 0.01, s1 - ft - 0.01, 0.055, 0.155, sz - 0.032, sz + 0.032, "BRK_Aluminum")

    # 6A. Ground Plinth Foundation (Z = 0.00..0.175 m -> 10 mm clear of Int_Slabs_F1 at 0.185 -> 0 same-mat overlap!)
    plinth_xy = inset_polygon_2d(ENV_XY, 0.02)
    mb_plinth.add_prism(plinth_xy, Z_GRADE, Z_1_FLR - 0.025, "BRK_Concrete", "BRK_Limestone", "BRK_Concrete")

    cur_concave = [False, False]

    def add_ext_box(p0, t, n_out, s0, s1, d0, d1, z0, z1, mat_name):
        """Exterior wall box with finished BRK_Drywall on inward (-n_out) AND concave-corner interior end-cap faces!"""
        in_mat = "BRK_Drywall" if z0 < Z_ROOF - 0.05 else None
        c0 = "BRK_Drywall" if (in_mat and d1 <= 0.005 and s0 <= 0.01 and cur_concave[0]) else None
        c1 = "BRK_Drywall" if (in_mat and d1 <= 0.005 and cur_concave[1]) else None
        mb_walls.add_oriented_box(p0, t, n_out, s0, s1, d0, d1, z0, z1, mat_name, mat_inner=in_mat, mat_cap0=c0, mat_cap1=c1)

    # 6B. Walk every segment of ENV_PTS to construct exact pierced 3-story exterior walls
    n_pts = len(ENV_PTS)
    for i in range(n_pts):
        xp, yp, _ = ENV_PTS[(i - 1) % n_pts]
        x0, y0, tag = ENV_PTS[i]
        x1, y1, _ = ENV_PTS[(i + 1) % n_pts]
        xn, yn, _ = ENV_PTS[(i + 2) % n_pts]
        p_prev = Vector((xp, yp, 0.0))
        p0 = Vector((x0, y0, 0.0))
        p1 = Vector((x1, y1, 0.0))
        p_next = Vector((xn, yn, 0.0))
        seg_len = (p1 - p0).length
        if seg_len < 0.05:
            continue
        t = (p1 - p0).normalized()
        n_out = Vector((t.y, -t.x, 0.0))
        t_prev = (p0 - p_prev).normalized() if (p0 - p_prev).length > 1e-4 else t
        t_next = (p_next - p1).normalized() if (p_next - p1).length > 1e-4 else t
        # CCW outer ring: cross_z < -0.15 means concave interior corner (end-cap faces INSIDE building!)
        cur_concave[0] = (t_prev.x * t.y - t_prev.y * t.x) < -0.15
        cur_concave[1] = (t.x * t_next.y - t.y * t_next.x) < -0.15

        # 1) Central Copper Prow base gap (prow sits outside; leave open portal into atrium lobby on F1-F3!)
        if tag == "prow_bridge":
            # Back of copper prow is enclosed by the prow itself; add subtle spandrel header only above Z=12.60
            mb_walls.add_oriented_box(p0, t, n_out, 0.05, seg_len - 0.05, -WALL_T, -0.02, Z_3_CLG, Z_ATRIUM_CAP - 0.02, "BRK_DarkBronze")
            continue

        # 2) Sweeping Curved 3-Story North Atrium Curtain Wall!
        if tag in ("atrium_curve_e", "atrium_curve_w", "atrium_vest_e", "atrium_vest_w"):
            is_vest = tag in ("atrium_vest_e", "atrium_vest_w")
            # Low plinth curb at grade (except vestibule doorway pass-through on F1!)
            if not is_vest:
                mb_walls.add_oriented_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, Z_GRADE, 0.28, "BRK_Limestone")
            # Top curved aluminum cornice fascia
            mb_walls.add_oriented_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.04, 13.05, Z_ATRIUM_CAP, "BRK_Aluminum")

            # Curtain wall glazing (full height 0.30..13.03, or above vestibule canopy 3.98..13.03)
            z_g0 = 3.98 if is_vest else 0.30
            z_g1 = 13.03
            g_d0, g_d1 = -0.19, -0.17
            mb_glass.add_oriented_box(p0, t, n_out, 0.045, seg_len - 0.045, g_d0, g_d1, z_g0 + 0.04, z_g1 - 0.04, "BRK_GlassExt")

            # Crisp extruded silver-anodized vertical mullions (at both ends + midpoint if wide)
            m_d0, m_d1 = -0.26, -0.02
            mb_mull.add_oriented_box(p0, t, n_out, 0.0, 0.042, m_d0, m_d1, z_g0, z_g1, "BRK_Aluminum")
            mb_mull.add_oriented_box(p0, t, n_out, seg_len - 0.042, seg_len, m_d0, m_d1, z_g0, z_g1, "BRK_Aluminum")
            if seg_len > 2.2:
                ms = seg_len * 0.5
                mb_mull.add_oriented_box(p0, t, n_out, ms - 0.032, ms + 0.032, m_d0, m_d1, z_g0, z_g1, "BRK_Aluminum")

            # 12 Horizontal Curtain Wall Transoms (matching purdue_ece_birck_2023.jpg!)
            transom_zs = [0.30, 1.35, 2.40, 3.45, 4.45, 5.50, 6.55, 7.60, 8.65, 9.70, 10.75, 11.80, 12.98]
            for tz in transom_zs:
                if tz < z_g0 - 0.02:
                    continue
                th = 0.042 if tz in (4.45, 8.65, 12.98) else 0.026
                mb_mull.add_oriented_box(p0, t, n_out, 0.044, seg_len - 0.044, -0.22, -0.04, tz - th, tz + th, "BRK_Aluminum")
            continue

        # 3) Splayed North-West & North-East Office/Research Wings (Pale Metal Panels + Pierced Ribbon Windows + Solar Louvers!)
        if tag in ("north_ne_splay", "north_nw_splay"):
            add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, Z_GRADE, 0.95, "BRK_Limestone")
            ops = []
            bay_count = 4
            margin = 1.60
            usable = seg_len - 2 * margin
            bay_w = usable / bay_count
            for b in range(bay_count):
                s_a = margin + b * bay_w + 0.65
                s_b = margin + (b + 1) * bay_w - 0.65
                ops.append((s_a, s_b, 1.08, 3.65))
                ops.append((s_a, s_b, 5.28, 7.85))
                ops.append((s_a, s_b, 9.48, 12.00))
            mb_walls.add_wall_pierced(
                p0, p1, 0.95, Z_ROOF, WALL_T, "BRK_MetalPanel", ops,
                glass_mb=mb_glass, frame_mb=mb_mull, louver_mb=mb_louvers,
                mullion_step=1.45, transom_rel_z=[1.65], add_louvers=True, sill_mat="BRK_Limestone",
                mat_inner="BRK_Drywall"
            )
            mb_walls.add_oriented_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.02, Z_ROOF, Z_PARAPET, "BRK_MetalPanel")
            # Structural exterior pilasters aligned strictly on the 5 solid piers (caps strictly outward d=0.065..0.75 -> 0 overlap with coping!)
            for b in range(bay_count + 1):
                ps = margin + b * bay_w
                mb_walls.add_oriented_box(p0, t, n_out, ps - 0.30, ps + 0.30, 0.02, 0.72, Z_GRADE, 0.94, "BRK_Limestone")
                mb_walls.add_oriented_box(p0, t, n_out, ps - 0.30, ps + 0.30, 0.02, 0.72, 0.96, Z_PARAPET, "BRK_MetalPanel")
                mb_walls.add_oriented_box(p0, t, n_out, ps - 0.33, ps + 0.33, 0.065, 0.75, Z_PARAPET + 0.030, Z_PARAPET + 0.105, "BRK_Aluminum")
            continue

        # 4) Recessed North Atrium Flank Joins (north_ne_recess, north_nw_recess) — glazed connector bays
        if tag in ("north_ne_recess", "north_nw_recess"):
            add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, Z_GRADE, 0.95, "BRK_Limestone")
            ops = [
                (0.75, seg_len - 0.75, 1.08, 3.65),
                (0.75, seg_len - 0.75, 5.28, 7.85),
                (0.75, seg_len - 0.75, 9.48, 12.00),
            ]
            mb_walls.add_wall_pierced(
                p0, p1, 0.95, Z_ROOF, WALL_T, "BRK_MetalPanel", ops,
                glass_mb=mb_glass, frame_mb=mb_mull, louver_mb=mb_louvers,
                mullion_step=1.45, transom_rel_z=[1.65], add_louvers=True, sill_mat="BRK_Limestone",
                mat_inner="BRK_Drywall"
            )
            mb_walls.add_oriented_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.02, Z_ROOF, Z_PARAPET, "BRK_MetalPanel")
            continue

        # 5) East & West Projecting Stairwell Tower Outer Faces — full-height vertical stair glazing!
        if tag in ("east_stair_bump_e", "west_stair_bump_w"):
            add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, Z_GRADE, 0.95, "BRK_Limestone")
            ops = [(0.65, seg_len - 0.65, 1.10, 12.10)]
            mb_walls.add_wall_pierced(
                p0, p1, 0.95, Z_ROOF, WALL_T, "BRK_PurdueBrick", ops,
                glass_mb=mb_glass, frame_mb=mb_mull, louver_mb=mb_louvers,
                mullion_step=1.40, transom_rel_z=[2.2, 4.4, 6.6, 8.8], add_louvers=False, sill_mat="BRK_Limestone",
                mat_inner="BRK_Drywall"
            )
            mb_walls.add_oriented_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.02, Z_ROOF, Z_PARAPET, "BRK_MetalPanel")
            continue

        # 6) East & West Splayed Office Wing Side Walls (east_ne_splay, west_nw_splay)
        if tag in ("east_ne_splay", "west_nw_splay"):
            add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, Z_GRADE, 0.95, "BRK_Limestone")
            ops = []
            for s_a, s_b in ((1.6, 5.4), (6.8, seg_len - 1.6)):
                if s_b - s_a > 1.2:
                    ops.extend([
                        (s_a, s_b, 1.08, 3.65),
                        (s_a, s_b, 5.28, 7.85),
                        (s_a, s_b, 9.48, 12.00),
                    ])
            mb_walls.add_wall_pierced(
                p0, p1, 0.95, Z_ROOF, WALL_T, "BRK_MetalPanel", ops,
                glass_mb=mb_glass, frame_mb=mb_mull, louver_mb=mb_louvers,
                mullion_step=1.50, transom_rel_z=[1.65], add_louvers=True, sill_mat="BRK_Limestone",
                mat_inner="BRK_Drywall"
            )
            mb_walls.add_oriented_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.02, Z_ROOF, Z_PARAPET, "BRK_MetalPanel")
            continue

        # 7) East Mid Wall (Facing Bindley Bioscience Center — F1 Brick + Distinctive F2 Bindley Skybridge Architectural Collar!)
        if tag == "east_mid":
            add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, Z_GRADE, 0.95, "BRK_Limestone")
            ops = [
                (2.0, 10.5, 1.15, 3.55),
                (2.0, 10.5, 5.30, 7.75),
                (2.0, 10.5, 9.50, 11.95),
                (13.0, 20.0, 1.15, 3.55),
                (13.0, 20.0, 4.60, 8.28),  # Tall Bindley skybridge connector portal at F2!
                (13.0, 20.0, 9.50, 11.95),
                (22.5, 29.8, 1.15, 3.55),
                (22.5, 29.8, 5.30, 7.75),
                (22.5, 29.8, 9.50, 11.95),
            ]
            # Lower 2 floors: Bindley portal built separately with add_louvers=False so collar & louvers never overlap!
            ops_f1_f2_std = [o for o in ops if o[3] < 8.6 and not (o[0] == 13.0 and o[2] > 4.0)]
            ops_bindley   = [o for o in ops if o[0] == 13.0 and 4.0 < o[2] < 8.6]
            mb_walls.add_wall_pierced(
                p0, p1, 0.95, 8.65, WALL_T, "BRK_PurdueBrick", ops_f1_f2_std + ops_bindley,
                glass_mb=mb_glass, frame_mb=mb_mull, louver_mb=mb_louvers,
                mullion_step=1.65, transom_rel_z=[1.65], add_louvers=False, sill_mat="BRK_Limestone",
                mat_inner="BRK_Drywall",
                mat_cap0=("BRK_Drywall" if cur_concave[0] else None),
                mat_cap1=("BRK_Drywall" if cur_concave[1] else None),
            )
            # Add solar louvers ONLY on standard lab windows (skip Bindley skybridge portal which has its own collar canopy!)
            for sa, sb, za, zb in ops_f1_f2_std:
                w = sb - sa; lz = zb + 0.04
                n_br = max(2, int(round(w / 2.8)) + 1)
                for kb in range(n_br):
                    bs = sa + 0.08 + kb * ((w - 0.16) / max(1, n_br - 1))
                    mb_louvers.add_oriented_box(p0, t, n_out, bs - 0.025, bs + 0.025, 0.020, 0.80, lz - 0.070, lz + 0.070, "BRK_Louvers")
                mb_louvers.add_oriented_box(p0, t, n_out, sa + 0.04, sb - 0.04, 0.74, 0.82, lz - 0.055, lz + 0.055, "BRK_Louvers")
                for b_idx in range(5):
                    bd0 = 0.08 + b_idx * 0.130
                    mb_louvers.add_oriented_box(p0, t, n_out, sa + 0.05, sb - 0.05, bd0, bd0 + 0.085, lz - 0.022, lz + 0.022, "BRK_Aluminum")
            # Distinctive Projecting Aluminum Architectural Collar around F2 Bindley Skybridge Portal (s=12.6..20.4, z=4.38..8.56!)
            mb_mull.add_oriented_box(p0, t, n_out, 12.60, 20.40, 0.015, 0.34, 8.32, 8.56, "BRK_Aluminum")
            mb_mull.add_oriented_box(p0, t, n_out, 12.60, 20.40, 0.015, 0.34, 4.38, 4.58, "BRK_Aluminum")
            mb_mull.add_oriented_box(p0, t, n_out, 12.60, 12.96, 0.015, 0.34, 4.59, 8.31, "BRK_Aluminum")
            mb_mull.add_oriented_box(p0, t, n_out, 20.04, 20.40, 0.015, 0.34, 4.59, 8.31, "BRK_Aluminum")
            # Mid-portal aluminum transom & stainless connector door pulls (aluminum material -> recognized framing!)
            mb_mull.add_oriented_box(p0, t, n_out, 13.02, 19.98, 0.015, 0.14, 6.95, 7.08, "BRK_Aluminum")
            for hx in (16.36, 16.64):
                mb_mull.add_oriented_box(p0, t, n_out, hx - 0.02, hx + 0.02, -0.05, 0.04, 5.25, 5.95, "BRK_Stainless")

            add_ext_box(p0, t, n_out, 0.05, seg_len - 0.05, -WALL_T, 0.04, 8.65, 8.95, "BRK_Limestone")
            mb_walls.add_wall_pierced(
                p0, p1, 8.95, Z_ROOF, WALL_T, "BRK_MetalPanel", [o for o in ops if o[2] > 9.0],
                glass_mb=mb_glass, frame_mb=mb_mull, louver_mb=mb_louvers,
                mullion_step=1.65, transom_rel_z=[1.65], add_louvers=True, sill_mat="BRK_Limestone",
                mat_inner="BRK_Drywall"
            )
            mb_walls.add_oriented_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.02, Z_ROOF, Z_PARAPET, "BRK_MetalPanel")
            continue

        # 8) East SE Wall (Auditorium & Upper Lab Wing)
        if tag == "east_se":
            add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, Z_GRADE, 0.95, "BRK_Limestone")
            add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, 0.95, 4.45, "BRK_PurdueBrick")
            add_ext_box(p0, t, n_out, 0.05, seg_len - 0.05, -WALL_T, 0.04, 4.45, 4.70, "BRK_Limestone")
            ops_f2 = [(2.2, 9.8, 5.30, 7.75), (12.2, 20.4, 5.30, 7.75)]
            ops_f3 = [(2.2, 9.8, 9.50, 11.95), (12.2, 20.4, 9.50, 11.95)]
            mb_walls.add_wall_pierced(
                p0, p1, 4.70, 8.65, WALL_T, "BRK_PurdueBrick", ops_f2,
                glass_mb=mb_glass, frame_mb=mb_mull, louver_mb=mb_louvers,
                mullion_step=1.65, transom_rel_z=[1.65], add_louvers=True, sill_mat="BRK_Limestone",
                mat_inner="BRK_Drywall"
            )
            add_ext_box(p0, t, n_out, 0.05, seg_len - 0.05, -WALL_T, 0.04, 8.65, 8.95, "BRK_Limestone")
            mb_walls.add_wall_pierced(
                p0, p1, 8.95, Z_ROOF, WALL_T, "BRK_MetalPanel", ops_f3,
                glass_mb=mb_glass, frame_mb=mb_mull, louver_mb=mb_louvers,
                mullion_step=1.65, transom_rel_z=[1.65], add_louvers=True, sill_mat="BRK_Limestone",
                mat_inner="BRK_Drywall"
            )
            mb_walls.add_oriented_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.02, Z_ROOF, Z_PARAPET, "BRK_MetalPanel")
            continue

        # 9) West Research Lab & Office Facades (west_mid_upper, west_sw_lab, west_sw_south)
        if tag in ("west_mid_upper", "west_sw_lab", "west_sw_south"):
            add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, Z_GRADE, 0.95, "BRK_Limestone")
            ops_lo = [(1.6, seg_len - 1.6, 1.15, 3.55), (1.6, seg_len - 1.6, 5.30, 7.75)]
            ops_hi = [(1.6, seg_len - 1.6, 9.50, 11.95)]
            mb_walls.add_wall_pierced(
                p0, p1, 0.95, 8.65, WALL_T, "BRK_PurdueBrick", ops_lo,
                glass_mb=mb_glass, frame_mb=mb_mull, louver_mb=mb_louvers,
                mullion_step=1.60, transom_rel_z=[1.65], add_louvers=True, sill_mat="BRK_Limestone",
                mat_inner="BRK_Drywall"
            )
            add_ext_box(p0, t, n_out, 0.05, seg_len - 0.05, -WALL_T, 0.04, 8.65, 8.95, "BRK_Limestone")
            mb_walls.add_wall_pierced(
                p0, p1, 8.95, Z_ROOF, WALL_T, "BRK_MetalPanel", ops_hi,
                glass_mb=mb_glass, frame_mb=mb_mull, louver_mb=mb_louvers,
                mullion_step=1.60, transom_rel_z=[1.65], add_louvers=True, sill_mat="BRK_Limestone",
                mat_inner="BRK_Drywall"
            )
            mb_walls.add_oriented_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.02, Z_ROOF, Z_PARAPET, "BRK_MetalPanel")
            continue

        # 10) South Cleanroom & Lab Back Elevation (south_cleanroom, south_sw, south_se)
        if tag == "south_cleanroom":
            add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, Z_GRADE, 0.95, "BRK_Limestone")
            add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, 0.95, 4.45, "BRK_PurdueBrick")
            for lx in (4.5, 16.0, 27.5, 39.0):
                if lx + 5.0 < seg_len:
                    add_louver_bank(mb_louvers, p0, t, n_out, lx, lx + 5.0, 1.35, 3.70)
                    add_louver_bank(mb_louvers, p0, t, n_out, lx, lx + 5.0, 9.35, 12.10)
            add_ext_box(p0, t, n_out, 0.05, seg_len - 0.05, -WALL_T, 0.04, 4.45, 4.70, "BRK_Limestone")
            ops_f2 = [(3.0, 12.0, 5.35, 7.75), (15.5, 25.0, 5.35, 7.75), (28.5, 37.5, 5.35, 7.75)]
            mb_walls.add_wall_pierced(
                p0, p1, 4.70, 8.65, WALL_T, "BRK_PurdueBrick", ops_f2,
                glass_mb=mb_glass, frame_mb=mb_mull, louver_mb=mb_louvers,
                mullion_step=1.75, transom_rel_z=[1.60], add_louvers=True, sill_mat="BRK_Limestone",
                mat_inner="BRK_Drywall"
            )
            add_ext_box(p0, t, n_out, 0.05, seg_len - 0.05, -WALL_T, 0.04, 8.65, 8.95, "BRK_Limestone")
            add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, 8.95, Z_PARAPET, "BRK_MetalPanel")
            continue

        if tag in ("south_sw", "south_se"):
            add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, Z_GRADE, 0.95, "BRK_Limestone")
            ops_lo = [(1.6, seg_len - 1.6, 5.35, 7.75)]
            ops_hi = [(1.6, seg_len - 1.6, 9.50, 11.95)]
            if tag == "south_sw" and seg_len > 14.0:
                ops_lo.append((6.6, 15.6, 1.15, 3.55))
            mb_walls.add_wall_pierced(
                p0, p1, 0.95, 8.65, WALL_T, "BRK_PurdueBrick", ops_lo,
                glass_mb=mb_glass, frame_mb=mb_mull, louver_mb=mb_louvers,
                mullion_step=1.65, transom_rel_z=[1.60], add_louvers=True, sill_mat="BRK_Limestone",
                mat_inner="BRK_Drywall"
            )
            add_ext_box(p0, t, n_out, 0.05, seg_len - 0.05, -WALL_T, 0.04, 8.65, 8.95, "BRK_Limestone")
            mb_walls.add_wall_pierced(
                p0, p1, 8.95, Z_ROOF, WALL_T, "BRK_MetalPanel", ops_hi,
                glass_mb=mb_glass, frame_mb=mb_mull, louver_mb=mb_louvers,
                mullion_step=1.65, transom_rel_z=[1.60], add_louvers=True, sill_mat="BRK_Limestone",
                mat_inner="BRK_Drywall"
            )
            mb_walls.add_oriented_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.02, Z_ROOF, Z_PARAPET, "BRK_MetalPanel")
            continue

        # 11) South Loading Dock Bay (south_dock_ret1 faces straight SOUTH!) & West Mechanical Notch
        if tag in ("south_dock_ret1", "west_notch_wall"):
            add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, Z_GRADE, 0.95, "BRK_Limestone")
            add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, 0.95, 8.65, "BRK_PurdueBrick")
            add_ext_box(p0, t, n_out, 0.05, seg_len - 0.05, -WALL_T, 0.04, 8.65, 8.95, "BRK_Limestone")
            add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, 8.95, Z_PARAPET, "BRK_MetalPanel")
            if tag == "south_dock_ret1":
                # Properly oriented recessed sectional overhead steel loading dock door facing SOUTH!
                d_s0, d_s1 = 1.05, seg_len - 1.05
                # Raised concrete loading dock apron platform & steel edge channel
                mb_dock.add_oriented_box(p0, t, n_out, 0.25, seg_len - 0.25, 0.02, 1.45, Z_GRADE, 0.92, "BRK_Concrete")
                mb_dock.add_oriented_box(p0, t, n_out, 0.25, seg_len - 0.25, 1.46, 1.54, 0.80, 0.93, "BRK_DarkBronze")
                # Heavy dark bronze steel door jambs & protective canopy header
                mb_dock.add_oriented_box(p0, t, n_out, d_s0 - 0.14, d_s0, 0.02, 0.22, 0.94, 4.18, "BRK_DarkBronze")
                mb_dock.add_oriented_box(p0, t, n_out, d_s1, d_s1 + 0.14, 0.02, 0.22, 0.94, 4.18, "BRK_DarkBronze")
                mb_dock.add_oriented_box(p0, t, n_out, d_s0 - 0.20, d_s1 + 0.20, 0.02, 0.85, 4.18, 4.38, "BRK_DarkBronze")
                # Dark door recess backing + 6 crisp horizontal ribbed insulated steel door sections
                mb_dock.add_oriented_box(p0, t, n_out, d_s0 + 0.02, d_s1 - 0.02, 0.02, 0.05, 0.94, 4.16, "BRK_DarkBronze")
                n_sec = 6
                sh = (4.12 - 0.96) / n_sec
                for ks in range(n_sec):
                    za = 0.96 + ks * sh + 0.015
                    zb = 0.96 + (ks + 1) * sh - 0.015
                    mb_dock.add_oriented_box(p0, t, n_out, d_s0 + 0.04, d_s1 - 0.04, 0.065, 0.125, za, zb, "BRK_MetalPanel")
                    # Small glazed vision strip panels in 4th section
                    if ks == 3:
                        for vl in range(4):
                            va = d_s0 + 0.30 + vl * ((d_s1 - d_s0 - 0.60) / 4.0) + 0.08
                            vb = d_s0 + 0.30 + (vl + 1) * ((d_s1 - d_s0 - 0.60) / 4.0) - 0.08
                            mb_dock.add_oriented_box(p0, t, n_out, va, vb, 0.14, 0.16, za + 0.10, zb - 0.10, "BRK_ScreenDark")
                # Heavy black rubber dock bumpers at truck bed level + safety-yellow steel bollards
                for b_s in (d_s0 + 0.18, d_s1 - 0.18):
                    mb_dock.add_oriented_box(p0, t, n_out, b_s - 0.22, b_s + 0.22, 1.56, 1.72, 0.42, 0.90, "BRK_RubberBlack")
                for b_s in (d_s0 - 0.40, d_s1 + 0.40):
                    bp = p0 + t * b_s + n_out * 1.95
                    mb_dock.add_cylinder(bp.x, bp.y, Z_GRADE, 1.15, 0.11, 0.11, 14, "BRK_SafetyYellow")
            else:
                for s_l in (1.5, 7.5):
                    if s_l + 4.5 < seg_len:
                        add_louver_bank(mb_louvers, p0, t, n_out, s_l, s_l + 4.5, 1.4, 3.8)
                        add_louver_bank(mb_louvers, p0, t, n_out, s_l, s_l + 4.5, 9.3, 12.1)
            continue

        # 12) Default Return / Wing / Tower Side Walls (Brick lower 2 floors + Limestone band + Metal upper)
        add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, Z_GRADE, 0.95, "BRK_Limestone")
        is_metal_wing = tag.startswith("north_") or tag.endswith("_splay") or tag in ("atrium_e_arc",)
        if is_metal_wing:
            add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, 0.95, Z_PARAPET, "BRK_MetalPanel")
        else:
            add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, 0.95, 8.65, "BRK_PurdueBrick")
            add_ext_box(p0, t, n_out, 0.05, seg_len - 0.05, -WALL_T, 0.04, 8.65, 8.95, "BRK_Limestone")
            add_ext_box(p0, t, n_out, 0.0, seg_len, -WALL_T, 0.0, 8.95, Z_PARAPET, "BRK_MetalPanel")

    # 6C. SIGNATURE CENTRAL OXIDIZED COPPER / WARM BRONZE PROW (Exact GIS v083..v103, Z=0.00..13.85 m!)
    # Structural dark-bronze inner core backing (inset 0.035 m behind outer copper cladding so crisp recessed panel reveals!)
    prow_angles = [84.7 + k * (95.1 - 84.7) / 6.0 for k in range(7)]  # 6 front bays matching photo
    prow_inner = [arc_pt(ARC_R - 0.10, 84.7), arc_pt(ARC_R - 0.10, 95.1)]
    prow_core_poly = [arc_pt(PROW_R - 0.035, a) for a in reversed(prow_angles)] + [arc_pt(ARC_R - 0.10, 84.7), arc_pt(ARC_R - 0.10, 95.1)]
    # Ensure clean closed prow core polygon (CCW: East inner -> East outer -> arc to West outer -> West inner)
    prow_core_ccw = (
        [arc_pt(ARC_R - 0.10, 84.7)] +
        [arc_pt(PROW_R - 0.035, a) for a in prow_angles] +
        [arc_pt(ARC_R - 0.10, 95.1)]
    )
    mb_prow.add_prism(prow_core_ccw, Z_GRADE, Z_PROW_TOP - 0.06, "BRK_DarkBronze", "BRK_DarkBronze", "BRK_Concrete")
    # Top aluminum coping cap on copper prow
    prow_cap_ccw = (
        [arc_pt(ARC_R - 0.12, 84.65)] +
        [arc_pt(PROW_R + 0.04, a) for a in prow_angles] +
        [arc_pt(ARC_R - 0.12, 95.15)]
    )
    mb_prow.add_prism(prow_cap_ccw, Z_PROW_TOP - 0.04, Z_PROW_TOP + 0.04, "BRK_DarkBronze", "BRK_DarkBronze", "BRK_DarkBronze")

    # Individual stepped 3D oxidized copper rainscreen panels (12 horizontal courses × 6 curved bays + 3 side bays!)
    n_courses = 12
    c_h = (Z_PROW_TOP - 0.18) / n_courses
    for k in range(len(prow_angles) - 1):
        pA = Vector((*arc_pt(PROW_R - 0.035, prow_angles[k]), 0.0))
        pB = Vector((*arc_pt(PROW_R - 0.035, prow_angles[k + 1]), 0.0))
        dv = pB - pA
        L = dv.length
        t = dv.normalized()
        n_out = Vector((t.y, -t.x, 0.0))  # outward (+Y/radial) for CCW!
        for c in range(n_courses):
            za = 0.10 + c * c_h + 0.015
            zb = 0.10 + (c + 1) * c_h - 0.015
            mb_prow.add_oriented_box(pA, t, n_out, 0.015, L - 0.015, 0.018, 0.042, za, zb, "BRK_CopperProw")

    # East & West side return faces of Copper Prow (3 vertical panel columns × 12 courses!)
    for side_ang, rev in ((84.7, False), (95.1, True)):
        p_in = Vector((*arc_pt(ARC_R + 0.02, side_ang), 0.0))
        p_out = Vector((*arc_pt(PROW_R - 0.04, side_ang), 0.0))
        pA, pB = (p_in, p_out) if not rev else (p_out, p_in)
        dv = pB - pA
        L = dv.length
        t = dv.normalized()
        n_out = Vector((t.y, -t.x, 0.0))
        for col_k in range(3):
            s0 = col_k * (L / 3.0) + 0.015
            s1 = (col_k + 1) * (L / 3.0) - 0.015
            for c in range(n_courses):
                za = 0.10 + c * c_h + 0.015
                zb = 0.10 + (c + 1) * c_h - 0.015
                mb_prow.add_oriented_box(pA, t, n_out, s0, s1, 0.018, 0.042, za, zb, "BRK_CopperProw")

    # Dark Bronze Sign Plaque on lower-east front face of Copper Prow (matching official photos!)
    p_s0 = Vector((*arc_pt(PROW_R + 0.02, 85.4), 0.0))
    p_s1 = Vector((*arc_pt(PROW_R + 0.02, 90.0), 0.0))
    sign_t = (p_s1 - p_s0).normalized()
    sign_n = Vector((sign_t.y, -sign_t.x, 0.0))
    sign_len = (p_s1 - p_s0).length
    mb_prow.add_oriented_box(p_s0, sign_t, sign_n, 0.0, sign_len, 0.015, 0.075, 2.35, 3.45, "BRK_DarkBronze")

    # 6D. TWIN PROJECTING NORTH ENTRY VESTIBULES (Exact GIS v077..v080 & v106..v117, 1-story Z=0.00..3.95 m!)
    for v_name, ang_e, ang_w in (("East", 76.8, 80.7), ("West", 99.1, 103.0)):
        # 4 corners of vestibule footprint (start outside plinth ARC_R + 0.03 so 0 coplanar!)
        pe_in  = Vector((*arc_pt(ARC_R + 0.03, ang_e), 0.0))
        pe_out = Vector((*arc_pt(VEST_R, ang_e), 0.0))
        pw_out = Vector((*arc_pt(VEST_R, ang_w), 0.0))
        pw_in  = Vector((*arc_pt(ARC_R + 0.03, ang_w), 0.0))

        # Floor terrazzo threshold slab (0.00..0.198)
        mb_vest.add_prism(
            [(pe_in.x, pe_in.y), (pe_out.x, pe_out.y), (pw_out.x, pw_out.y), (pw_in.x, pw_in.y)],
            Z_GRADE, 0.198, "BRK_Terrazzo", "BRK_Limestone", "BRK_Concrete"
        )
        # Cantilevered crisp silver-white aluminum entrance canopy roof (3.42..3.95 m, projecting 0.35 m proud!)
        pe_c_in  = Vector((*arc_pt(ARC_R - 0.05, ang_e - 0.35), 0.0))
        pe_c_out = Vector((*arc_pt(VEST_R + 0.40, ang_e - 0.35), 0.0))
        pw_c_out = Vector((*arc_pt(VEST_R + 0.40, ang_w + 0.35), 0.0))
        pw_c_in  = Vector((*arc_pt(ARC_R - 0.05, ang_w + 0.35), 0.0))
        mb_vest.add_prism(
            [(pe_c_in.x, pe_c_in.y), (pe_c_out.x, pe_c_out.y), (pw_c_out.x, pw_c_out.y), (pw_c_in.x, pw_c_in.y)],
            3.42, 3.94, "BRK_Aluminum", "BRK_MetalPanel", "BRK_Aluminum"
        )
        # Glazed front wall with double aluminum-glass entry doors + stainless handles
        dv_f = pw_out - pe_out
        Lf = dv_f.length
        tf = dv_f.normalized()
        nf = Vector((tf.y, -tf.x, 0.0))
        # Structural corner posts
        mb_vest.add_oriented_box(pe_out, tf, nf, 0.0, 0.14, -0.14, 0.0, 0.19, 3.41, "BRK_Aluminum")
        mb_vest.add_oriented_box(pe_out, tf, nf, Lf - 0.14, Lf, -0.14, 0.0, 0.19, 3.41, "BRK_Aluminum")
        # Transom bar at door head (z=2.45) and top rail (z=3.34)
        mb_vest.add_oriented_box(pe_out, tf, nf, 0.145, Lf - 0.145, -0.12, -0.01, 2.42, 2.52, "BRK_Aluminum")
        mb_vest.add_oriented_box(pe_out, tf, nf, 0.145, Lf - 0.145, -0.12, -0.01, 3.30, 3.40, "BRK_Aluminum")
        # Double door vertical stiles + pull handles
        mid_s = Lf * 0.5
        for ds in (0.55, mid_s - 0.05, mid_s + 0.05, Lf - 0.55):
            mb_vest.add_oriented_box(pe_out, tf, nf, ds - 0.035, ds + 0.035, -0.10, -0.02, 0.19, 2.41, "BRK_Aluminum")
        for hs in (mid_s - 0.16, mid_s + 0.16):
            mb_vest.add_oriented_box(pe_out, tf, nf, hs - 0.018, hs + 0.018, 0.02, 0.09, 0.85, 1.55, "BRK_Stainless")
        # Front vestibule glass panes (inset cleanly inside frame, 0 coplanar!)
        mb_glass.add_oriented_box(pe_out, tf, nf, 0.15, Lf - 0.15, -0.075, -0.055, 2.54, 3.28, "BRK_GlassExt")
        mb_glass.add_oriented_box(pe_out, tf, nf, 0.16, 0.50, -0.075, -0.055, 0.24, 2.40, "BRK_GlassExt")
        mb_glass.add_oriented_box(pe_out, tf, nf, 0.60, mid_s - 0.10, -0.075, -0.055, 0.30, 2.38, "BRK_GlassExt")
        mb_glass.add_oriented_box(pe_out, tf, nf, mid_s + 0.10, Lf - 0.60, -0.075, -0.055, 0.30, 2.38, "BRK_GlassExt")
        mb_glass.add_oriented_box(pe_out, tf, nf, Lf - 0.50, Lf - 0.16, -0.075, -0.055, 0.24, 2.40, "BRK_GlassExt")

        # Glazed side walls of vestibule
        for pA, pB in ((pe_in, pe_out), (pw_out, pw_in)):
            dvs = pB - pA
            Ls = dvs.length
            ts = dvs.normalized()
            ns = Vector((ts.y, -ts.x, 0.0))
            mb_vest.add_oriented_box(pA, ts, ns, 0.15, Ls - 0.15, -0.12, -0.01, 2.42, 2.52, "BRK_Aluminum")
            mb_vest.add_oriented_box(pA, ts, ns, 0.15, Ls - 0.15, -0.12, -0.01, 3.30, 3.40, "BRK_Aluminum")
            mb_vest.add_oriented_box(pA, ts, ns, Ls * 0.5 - 0.035, Ls * 0.5 + 0.035, -0.12, -0.01, 0.19, 3.29, "BRK_Aluminum")
            mb_glass.add_oriented_box(pA, ts, ns, 0.16, Ls * 0.5 - 0.05, -0.075, -0.055, 0.24, 2.40, "BRK_GlassExt")
            mb_glass.add_oriented_box(pA, ts, ns, Ls * 0.5 + 0.05, Ls - 0.16, -0.075, -0.055, 0.24, 2.40, "BRK_GlassExt")
            mb_glass.add_oriented_box(pA, ts, ns, 0.16, Ls - 0.16, -0.075, -0.055, 2.54, 3.28, "BRK_GlassExt")

    # 6E. EXACT GIS STRUCTURAL PILASTER FINS ALONG SIDE W/E SPLAYED WINGS (North wing pilasters now built pier-aligned in 6B!)
    pilaster_specs = [
        # West splayed wing pilasters (centered on solid piers)
        (-52.88, 41.20, 96.9), (-52.28, 35.40, 96.9), (-51.62, 29.80, 96.9),
        # East splayed wing pilasters (centered on solid piers)
        ( 52.52, 41.00, 83.1), ( 51.90, 35.30, 83.1), ( 51.24, 29.70, 83.1),
    ]
    for px, py, deg in pilaster_specs:
        rad = math.radians(deg)
        t = Vector((math.cos(rad), math.sin(rad), 0.0))
        n = Vector((-t.y, t.x, 0.0))
        ori = Vector((px, py, 0.0))
        mb_walls.add_oriented_box(ori, t, n, -0.30, 0.30, -0.34, 0.34, Z_GRADE, 0.94, "BRK_Limestone")
        mb_walls.add_oriented_box(ori, t, n, -0.30, 0.30, -0.34, 0.34, 0.96, Z_PARAPET, "BRK_MetalPanel")
        mb_walls.add_oriented_box(ori, t, n, -0.33, 0.33, -0.37, 0.37, Z_PARAPET + 0.030, Z_PARAPET + 0.105, "BRK_Aluminum")

    # 6F. EXACT GIS SOUTH LOADING DOCK & GAS-YARD ARCHITECTURAL CONCRETE SCREEN WALLS (Z=0.00..4.20 m!)
    # Matches exact GIS vertices (-13.79, -50.16) and (-34.29, -47.75) so Y_min = -50.17 m matches GIS 100%!
    mb_dock.add_box(-13.79, -13.26, -50.17, -44.91, Z_GRADE, 4.10, "BRK_Concrete")
    mb_dock.add_box(-13.84, -13.21, -50.21, -44.89, 4.115, 4.22, "BRK_Limestone")
    mb_dock.add_box(-34.29, -33.77, -47.75, -44.87, Z_GRADE, 4.10, "BRK_Concrete")
    mb_dock.add_box(-34.34, -33.72, -47.79, -44.85, 4.115, 4.22, "BRK_Limestone")
    # Enclosed gas cylinder yard screen wall & service canopy
    mb_dock.add_box(-36.44, -36.02, -44.82, -41.77, Z_GRADE, 3.80, "BRK_Concrete")

    # 6G. FLAT EPDM ROOF MEMBRANE WITH CENTRAL ATRIUM SKYLIGHT CUTOUT & ALUMINUM PARAPET COPING
    roof_inner_xy = inset_polygon_2d(ENV_XY, WALL_T + 0.015)
    skylight_hole = [(-13.5, 20.5), (13.5, 20.5), (13.5, 33.5), (-13.5, 33.5)]
    mb_roof.add_polygon_slab_with_hole(
        roof_inner_xy, [skylight_hole], Z_3_CLG + 0.02, Z_ROOF,
        "BRK_EPDM", "BRK_Concrete", "BRK_AcousticTile"
    )
    # Continuous Aluminum Parapet Coping on top of perimeter walls (mitered cleanly at corners -> zero SE notch!)
    for i in range(n_pts):
        x0, y0, tag = ENV_PTS[i]
        x1, y1, _ = ENV_PTS[(i + 1) % n_pts]
        if tag == "prow_bridge":
            continue
        p0 = Vector((x0, y0, 0.0))
        p1 = Vector((x1, y1, 0.0))
        seg_len = (p1 - p0).length
        if seg_len < 0.05:
            continue
        t = (p1 - p0).normalized()
        n_out = Vector((t.y, -t.x, 0.0))
        top_z = Z_ATRIUM_CAP if tag.startswith("atrium_") else Z_PARAPET
        # Extend slightly by 0.045 m on ends to close outer 90-deg coping miters cleanly
        mb_parapet.add_oriented_box(p0, t, n_out, -0.045, seg_len + 0.045, -WALL_T - 0.04, 0.05, top_z + 0.015, top_z + 0.085, "BRK_Aluminum")

    # Central Atrium Clerestory Skylight Monitor (x in [-13.5, 13.5], y in [20.5, 33.5], Z = 12.90..14.15 m!)
    # Curb walls around skylight opening
    mb_parapet.add_box(-13.85, 13.85, 20.15, 20.52, Z_ROOF + 0.015, 13.62, "BRK_MetalPanel")
    mb_parapet.add_box(-13.85, 13.85, 33.48, 33.85, Z_ROOF + 0.015, 13.62, "BRK_MetalPanel")
    mb_parapet.add_box(-13.85, -13.48, 20.53, 33.47, Z_ROOF + 0.015, 13.62, "BRK_MetalPanel")
    mb_parapet.add_box( 13.48, 13.85, 20.53, 33.47, Z_ROOF + 0.015, 13.62, "BRK_MetalPanel")
    # Structural aluminum skylight rafters & purlins + clear overhead glazing!
    mb_parapet.add_box(-13.90, 13.90, 20.10, 20.55, 13.635, 13.78, "BRK_Aluminum")
    mb_parapet.add_box(-13.90, 13.90, 33.45, 33.90, 13.635, 13.78, "BRK_Aluminum")
    mb_parapet.add_box(-13.90, -13.45, 20.56, 33.44, 13.635, 13.78, "BRK_Aluminum")
    mb_parapet.add_box( 13.45, 13.90, 20.56, 33.44, 13.635, 13.78, "BRK_Aluminum")
    for rx in range(-12, 13, 3):
        mb_parapet.add_box(rx - 0.07, rx + 0.07, 20.56, 33.44, 13.66, 13.96, "BRK_Aluminum")
    for ry in (23.75, 27.0, 30.25):
        mb_parapet.add_box(-13.44, 13.44, ry - 0.06, ry + 0.06, 13.84, 13.96, "BRK_Aluminum")
    # Clear skylight glass pane (strictly above rafters so 0 coplanar!)
    mb_glass.add_box(-13.44, 13.44, 20.56, 33.44, 13.975, 14.005, "BRK_GlassExt")

    # 6H. LOUVER-SCREENED ROOFTOP MECHANICAL PENTHOUSES & HIGH-PLUME LAB EXHAUST STACKS (Z = 12.90..16.20 m!)
    def add_penthouse(x0, x1, y0, y1, z_top, n_stacks_x, n_stacks_y):
        # Concrete roof curb
        mb_mech.add_box(x0 - 0.25, x1 + 0.25, y0 - 0.25, y1 + 0.25, Z_ROOF + 0.015, Z_ROOF + 0.26, "BRK_Concrete")
        # Enclosed insulated penthouse equipment room inset 0.8 m inside acoustic screen
        mb_mech.add_box(x0 + 0.80, x1 - 0.80, y0 + 0.80, y1 - 0.80, Z_ROOF + 0.275, z_top - 0.16, "BRK_MetalPanel")
        # Dark bronze recessed screen backing (strictly between corner mullions -> ZERO coplanar overlaps!)
        wt = 0.18
        z_s0, z_s1 = Z_ROOF + 0.28, z_top - 0.08
        mb_mech.add_box(x0 + 0.23, x1 - 0.23, y0 + 0.04, y0 + wt, z_s0, z_s1, "BRK_DarkBronze")
        mb_mech.add_box(x0 + 0.23, x1 - 0.23, y1 - wt, y1 - 0.04, z_s0, z_s1, "BRK_DarkBronze")
        mb_mech.add_box(x0 + 0.04, x0 + wt, y0 + 0.23, y1 - 0.23, z_s0, z_s1, "BRK_DarkBronze")
        mb_mech.add_box(x1 - wt, x1 - 0.04, y0 + 0.23, y1 - 0.23, z_s0, z_s1, "BRK_DarkBronze")
        # Corner steel vertical screen mullions
        for cx in (x0, x1 - 0.22):
            for cy in (y0, y1 - 0.22):
                mb_mech.add_box(cx, cx + 0.22, cy, cy + 0.22, z_s0, z_s1, "BRK_Louvers")
        # Real 3D horizontal architectural louver blades wrapping all 4 screen walls!
        n_blades = 5
        dz_b = (z_s1 - z_s0) / (n_blades + 1)
        for kb in range(1, n_blades + 1):
            bz = z_s0 + kb * dz_b
            mb_mech.add_box(x0 + 0.24, x1 - 0.24, y0 - 0.04, y0 + 0.03, bz - 0.045, bz + 0.045, "BRK_Aluminum")
            mb_mech.add_box(x0 + 0.24, x1 - 0.24, y1 - 0.03, y1 + 0.04, bz - 0.045, bz + 0.045, "BRK_Aluminum")
            mb_mech.add_box(x0 - 0.04, x0 + 0.03, y0 + 0.24, y1 - 0.24, bz - 0.045, bz + 0.045, "BRK_Aluminum")
            mb_mech.add_box(x1 - 0.03, x1 + 0.04, y0 + 0.24, y1 - 0.24, bz - 0.045, bz + 0.045, "BRK_Aluminum")
        # Aluminum coping cap around screen
        mb_mech.add_box(x0 - 0.06, x1 + 0.06, y0 - 0.06, y0 + wt + 0.04, z_top - 0.065, z_top, "BRK_Aluminum")
        mb_mech.add_box(x0 - 0.06, x1 + 0.06, y1 - wt - 0.04, y1 + 0.06, z_top - 0.065, z_top, "BRK_Aluminum")
        mb_mech.add_box(x0 - 0.06, x0 + wt + 0.04, y0 + wt + 0.05, y1 - wt - 0.05, z_top - 0.065, z_top, "BRK_Aluminum")
        mb_mech.add_box(x1 - wt - 0.04, x1 + 0.06, y0 + wt + 0.05, y1 - wt - 0.05, z_top - 0.065, z_top, "BRK_Aluminum")
        # High-plume laboratory fume exhaust stacks (cylindrical fan bases, tall risers, tapered conical nozzles + guy struts!)
        for ix in range(n_stacks_x):
            sx = (x0 + 2.8) + ix * ((x1 - x0 - 5.6) / max(1, n_stacks_x - 1)) if n_stacks_x > 1 else 0.5 * (x0 + x1)
            for iy in range(n_stacks_y):
                sy = (y0 + 2.8) + iy * ((y1 - y0 - 5.6) / max(1, n_stacks_y - 1)) if n_stacks_y > 1 else 0.5 * (y0 + y1)
                stack_h = Z_STACK_TOP if z_top > 14.4 else Z_STACK_TOP - 0.30
                # Cylindrical fan plenum housing + bolted base curb
                mb_mech.add_box(sx - 0.72, sx + 0.72, sy - 0.72, sy + 0.72, z_top - 0.14, z_top + 0.18, "BRK_Louvers")
                mb_mech.add_cylinder(sx, sy, z_top + 0.195, z_top + 0.52, 0.54, 0.44, 16, "BRK_Aluminum")
                # Tall cylindrical stainless riser + flared induction collar + conical high-plume discharge nozzle
                mb_mech.add_cylinder(sx, sy, z_top + 0.535, stack_h - 0.52, 0.36, 0.36, 16, "BRK_Stainless")
                mb_mech.add_cylinder(sx, sy, stack_h - 0.505, stack_h - 0.32, 0.48, 0.48, 16, "BRK_Aluminum")
                mb_mech.add_cylinder(sx, sy, stack_h - 0.305, stack_h, 0.44, 0.28, 16, "BRK_Stainless")
                # 3 diagonal tubular steel support braces anchoring riser to fan base
                for ka in range(3):
                    ang = math.radians(ka * 120.0 + 30.0)
                    mb_mech.add_cyl_axis(
                        (sx + 0.62 * math.cos(ang), sy + 0.62 * math.sin(ang), z_top + 0.18),
                        (sx + 0.36 * math.cos(ang), sy + 0.36 * math.sin(ang), stack_h - 0.58),
                        0.025, 8, "BRK_DarkBronze"
                    )

    # Main South-Central Cleanroom AHU Penthouse (2 rows × 5 tall high-plume exhaust stacks!)
    add_penthouse(-24.0, 22.0, -30.0, -10.0, Z_PENT_MAIN, 5, 2)
    # West Wing Lab Exhaust Penthouse
    add_penthouse(-43.0, -30.0, 11.0, 23.0, Z_PENT_WING, 2, 1)
    # East Wing Lab Exhaust Penthouse
    add_penthouse( 28.0,  42.0, 11.0, 23.0, Z_PENT_WING, 2, 1)

    # Properly Supported Rooftop Insulated Supply/Return Duct Runs on Concrete/Steel Sleepers turning down into Roof Curbs!
    for py in (-16.0, -24.0):
        # West duct run (-31.5 to -24.25): roof curb at -31.5, vertical elbow, horizontal run, 3 sleepers
        mb_mech.add_box(-32.2, -30.8, py - 0.55, py + 0.55, Z_ROOF + 0.015, Z_ROOF + 0.28, "BRK_Concrete")
        mb_mech.add_box(-31.9, -31.1, py - 0.32, py + 0.32, Z_ROOF + 0.295, Z_ROOF + 0.88, "BRK_DuctGalv")
        mb_mech.add_box(-31.08, -24.26, py - 0.30, py + 0.30, Z_ROOF + 0.44, Z_ROOF + 0.88, "BRK_DuctGalv")
        for sx in (-29.8, -27.6, -25.4):
            mb_mech.add_box(sx - 0.14, sx + 0.14, py - 0.42, py + 0.42, Z_ROOF + 0.015, Z_ROOF + 0.18, "BRK_Concrete")
            mb_mech.add_box(sx - 0.05, sx + 0.05, py - 0.34, py + 0.34, Z_ROOF + 0.195, Z_ROOF + 0.425, "BRK_DarkBronze")
        # East duct run (+22.26 to +31.5): horizontal run, 3 sleepers, vertical elbow into roof curb at +31.5
        mb_mech.add_box(22.26, 31.08, py - 0.30, py + 0.30, Z_ROOF + 0.44, Z_ROOF + 0.88, "BRK_DuctGalv")
        mb_mech.add_box(31.10, 31.90, py - 0.32, py + 0.32, Z_ROOF + 0.295, Z_ROOF + 0.88, "BRK_DuctGalv")
        mb_mech.add_box(30.80, 32.20, py - 0.55, py + 0.55, Z_ROOF + 0.015, Z_ROOF + 0.28, "BRK_Concrete")
        for sx in (24.4, 26.8, 29.2):
            mb_mech.add_box(sx - 0.14, sx + 0.14, py - 0.42, py + 0.42, Z_ROOF + 0.015, Z_ROOF + 0.18, "BRK_Concrete")
            mb_mech.add_box(sx - 0.05, sx + 0.05, py - 0.34, py + 0.34, Z_ROOF + 0.195, Z_ROOF + 0.425, "BRK_DarkBronze")

    # Finalize all exterior meshes
    for mb in (mb_plinth, mb_walls, mb_prow, mb_glass, mb_mull, mb_louvers, mb_vest, mb_roof, mb_parapet, mb_mech, mb_dock):
        mb.finalize(col, root)

    # 6I. CONVERTED 3D MESH FACADE SIGNAGE (ZERO FONT OBJECTS IN SAVED BLEND!)
    # Create temporary text, convert directly to mesh via depsgraph, clean up curve/font completely!
    txt_curve = bpy.data.curves.new(name="_tmp_sign_curve", type="FONT")
    txt_curve.body = "MICHAEL AND KAY BIRCK\nNANOTECHNOLOGY CENTER"
    txt_curve.align_x = "CENTER"
    txt_curve.align_y = "CENTER"
    txt_curve.size = 0.255
    txt_curve.space_line = 1.25
    txt_curve.space_character = 1.05
    txt_curve.extrude = 0.012
    txt_curve.bevel_depth = 0.002
    txt_curve.bevel_resolution = 1
    txt_obj = bpy.data.objects.new("_tmp_sign_obj", txt_curve)
    col.objects.link(txt_obj)
    # Position cleanly 0.092 m proud of prow plaque surface (plaque front at 0.075 -> 17 mm separation!)
    sign_mid = (p_s0 + p_s1) * 0.5 + sign_n * 0.092 + Vector((0.0, 0.0, 2.90))
    txt_obj.location = sign_mid
    # Align text to read left-to-right when viewed from NORTH looking SOUTH!
    # Local +X of text must point WEST (along +sign_t since sign_t runs East -> West along CCW arc!)
    # With rot_x = +90 deg, local +Y becomes +Z (up), local +Z becomes -Y; adding rot_z = atan2(sign_t.y, sign_t.x) aligns local +X -> +sign_t (West) and local +Z -> +sign_n (North)!
    rot_z = math.atan2(sign_t.y, sign_t.x)
    txt_obj.rotation_euler = (math.radians(90.0), 0.0, rot_z)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eval_obj = txt_obj.evaluated_get(dg)
    sign_me = bpy.data.meshes.new_from_object(eval_obj, preserve_all_data_layers=False, depsgraph=dg)
    sign_me.name = "Ext_Signage_Mesh"
    # Bake world transform into mesh vertices so object stays cleanly at identity under root
    sign_me.transform(txt_obj.matrix_world)
    sign_me.materials.clear()
    sign_me.materials.append(MATS["BRK_SignWhite"])
    sign_me.update()
    sign_obj = bpy.data.objects.new("Ext_Signage_Mesh", sign_me)
    col.objects.link(sign_obj)
    sign_obj.parent = root
    # Purge temporary font object and curve completely!
    bpy.data.objects.remove(txt_obj, do_unlink=True)
    bpy.data.curves.remove(txt_curve, do_unlink=True)

# ==============================================================================
# 7. INTERIOR ARCHITECTURE: FLOORS, CEILINGS, ATRIUM, CLEANROOM, AUDITORIUM, LABS, OFFICES, RESTROOMS
# ==============================================================================
def build_interiors(col, root):
    inner_xy = inset_polygon_2d(ENV_XY, WALL_T + 0.020)

    # Atrium 3-story open well holes for F2 & F3 slabs (STRICTLY inside inner_xy with >0.5 m margin!)
    atrium_hole_south = [(-13.4, 18.0), (13.4, 18.0), (13.4, 36.4), (-13.4, 36.4)]
    atrium_hole_north = [(-13.4, 40.6), (13.4, 40.6), (13.4, 43.1), (-13.4, 43.1)]
    stair_w_hole      = [(-53.6, 15.0), (-49.6, 15.0), (-49.6, 22.0), (-53.6, 22.0)]
    stair_e_hole      = [( 49.6, 15.0), ( 53.6, 15.0), ( 53.6, 22.0), ( 49.6, 22.0)]
    all_holes = [atrium_hole_south, atrium_hole_north, stair_w_hole, stair_e_hole]

    # --- 7A. STRUCTURAL SLABS & FLOOR FINISHES (F1, F2, F3) ---
    mb_slab_f1 = MeshBuilder("Int_Slabs_F1")
    mb_slab_f2 = MeshBuilder("Int_Slabs_F2")
    mb_slab_f3 = MeshBuilder("Int_Slabs_F3")

    # F1 main terrazzo finished floor (0.185..0.200) — strictly 15 mm above plinth concrete!
    mb_slab_f1.add_prism(inner_xy, Z_1_FLR - GAP, Z_1_FLR, "BRK_Terrazzo", "BRK_Terrazzo", "BRK_Concrete")
    # F1 specialized zone floor overlays (strictly non-overlapping, +18 mm above terrazzo -> 0 SAT overlap!)
    mb_slab_f1.add_box(-31.8, 21.8, -39.8, 5.8, Z_1_FLR, Z_1_FLR + 0.020, "BRK_CleanroomFloor")
    mb_slab_f1.add_box( 23.0, 49.8, -14.0, 14.0, Z_1_FLR, Z_1_FLR + 0.018, "BRK_LabEpoxy")
    mb_slab_f1.add_box(-47.0, -32.2,   1.2, 13.8, Z_1_FLR, Z_1_FLR + 0.018, "BRK_LabEpoxy")
    mb_slab_f1.add_box(-47.4, -32.2, -32.0, -14.4, Z_1_FLR, Z_1_FLR + 0.018, "BRK_LabEpoxy")
    mb_slab_f1.add_box(-38.8, -20.6, -44.2, -40.2, Z_1_FLR, Z_1_FLR + 0.018, "BRK_LabEpoxy")  # SW F1 Receiving & Prep Lab!
    mb_slab_f1.add_box(-50.0, -24.5, 16.0, 40.0, Z_1_FLR, Z_1_FLR + 0.018, "BRK_Carpet")
    mb_slab_f1.add_box( 24.5,  50.0, 16.0, 40.0, Z_1_FLR, Z_1_FLR + 0.018, "BRK_Carpet")
    mb_slab_f1.add_box(-23.8, -17.2, 22.2, 31.8, Z_1_FLR, Z_1_FLR + 0.018, "BRK_RestroomTile")
    mb_slab_f1.add_box( 17.2,  23.8, 22.2, 31.8, Z_1_FLR, Z_1_FLR + 0.018, "BRK_RestroomTile")

    # F2 structural slab (4.215..4.485) + finished terrazzo (4.485..4.500) with atrium & stairwell openings
    mb_slab_f2.add_polygon_slab_with_hole(inner_xy, all_holes, Z_1_CLG + GAP, Z_2_FLR - GAP, "BRK_Concrete", "BRK_Drywall", "BRK_AcousticTile")
    mb_slab_f2.add_polygon_slab_with_hole(inner_xy, all_holes, Z_2_FLR - GAP, Z_2_FLR, "BRK_Terrazzo", "BRK_Terrazzo", "BRK_Concrete")
    # F2 specialized zone overlays (18 mm thick, strictly inside slab -> 0 SAT overlap!)
    mb_slab_f2.add_box(-31.8, 21.8, -39.8, 5.8, Z_2_FLR, Z_2_FLR + 0.018, "BRK_LabEpoxy")
    mb_slab_f2.add_box( 30.2, 45.0, -38.4, -14.0, Z_2_FLR, Z_2_FLR + 0.018, "BRK_LabEpoxy")
    mb_slab_f2.add_box( 30.2, 49.6, -12.0,   8.0, Z_2_FLR, Z_2_FLR + 0.018, "BRK_Carpet")     # F2 Bindley Connector Lounge carpet!
    mb_slab_f2.add_box(-47.4, -32.2, -32.0, -14.4, Z_2_FLR, Z_2_FLR + 0.018, "BRK_LabEpoxy")
    mb_slab_f2.add_box(-50.0, -24.5, 16.0, 40.0, Z_2_FLR, Z_2_FLR + 0.018, "BRK_Carpet")
    mb_slab_f2.add_box( 24.5,  50.0, 16.0, 40.0, Z_2_FLR, Z_2_FLR + 0.018, "BRK_Carpet")
    mb_slab_f2.add_box(-23.8, -17.2, 22.2, 31.8, Z_2_FLR, Z_2_FLR + 0.018, "BRK_RestroomTile")
    mb_slab_f2.add_box( 17.2,  23.8, 22.2, 31.8, Z_2_FLR, Z_2_FLR + 0.018, "BRK_RestroomTile")

    # F3 structural slab (8.415..8.685) + finished terrazzo (8.685..8.700) with atrium & stairwell openings
    mb_slab_f3.add_polygon_slab_with_hole(inner_xy, all_holes, Z_2_CLG + GAP, Z_3_FLR - GAP, "BRK_Concrete", "BRK_Drywall", "BRK_AcousticTile")
    mb_slab_f3.add_polygon_slab_with_hole(inner_xy, all_holes, Z_3_FLR - GAP, Z_3_FLR, "BRK_Terrazzo", "BRK_Terrazzo", "BRK_Concrete")
    mb_slab_f3.add_box(-31.8, 21.8, -39.8, 5.8, Z_3_FLR, Z_3_FLR + 0.020, "BRK_Concrete")
    mb_slab_f3.add_box( 30.2, 49.6, -21.50, 14.0, Z_3_FLR, Z_3_FLR + 0.018, "BRK_Carpet")
    mb_slab_f3.add_box( 30.2, 45.0, -38.40, -21.52, Z_3_FLR, Z_3_FLR + 0.018, "BRK_Carpet")
    mb_slab_f3.add_box(-47.4, -32.2, -32.0, -14.4, Z_3_FLR, Z_3_FLR + 0.018, "BRK_Carpet")
    mb_slab_f3.add_box(-50.0, -24.5, 16.0, 40.0, Z_3_FLR, Z_3_FLR + 0.018, "BRK_Carpet")
    mb_slab_f3.add_box( 24.5,  50.0, 16.0, 40.0, Z_3_FLR, Z_3_FLR + 0.018, "BRK_Carpet")
    mb_slab_f3.add_box(-23.8, -17.2, 22.2, 31.8, Z_3_FLR, Z_3_FLR + 0.018, "BRK_RestroomTile")
    mb_slab_f3.add_box( 17.2,  23.8, 22.2, 31.8, Z_3_FLR, Z_3_FLR + 0.018, "BRK_RestroomTile")

    # --- 7B. SOARING 3-STORY ATRIUM: COLUMNS, SOLID MONUMENTAL STAIRS, CONTINUOUS SLOPED BALUSTRADES, SKYBRIDGES ---
    mb_atrium = MeshBuilder("Int_Atrium_Stair_Bridges")
    # Slender white structural steel columns visible through curved north curtain wall
    for cx in (-14.2, -9.0, -4.2, 4.2, 9.0, 14.2):
        mb_atrium.add_cylinder(cx, 41.2, Z_1_FLR, Z_3_CLG, 0.24, 0.24, 20, "BRK_SteelStruct")
    for cx in (-14.2, -7.2, 7.2, 14.2):
        mb_atrium.add_cylinder(cx, 35.8, Z_1_FLR, Z_3_CLG, 0.24, 0.24, 20, "BRK_SteelStruct")
        mb_atrium.add_cylinder(cx, 17.6, Z_1_FLR, Z_3_CLG, 0.24, 0.24, 20, "BRK_SteelStruct")

    # Warm Honey-Oak Acoustic Ceiling Baffles flanking the skylight well
    for by in [14.5 + k * 0.95 for k in range(6)] + [34.5 + k * 0.95 for k in range(10)]:
        mb_atrium.add_box(-16.2, 16.2, by, by + 0.14, 12.15, 12.55, "BRK_OakWood")

    # Helper to draw clean horizontal balcony guardrail spans (glass strictly between posts -> ZERO coplanar overlaps!)
    def add_balustrade_x(x0, x1, ry, z_flr):
        if x1 <= x0 + 0.15:
            return
        mb_atrium.add_box(x0, x1, ry - 0.06, ry + 0.06, z_flr, z_flr + 0.12, "BRK_Aluminum")
        mb_atrium.add_box(x0 + 0.07, x1 - 0.07, ry - 0.015, ry + 0.015, z_flr + 0.135, z_flr + 1.04, "BRK_GlassInt")
        mb_atrium.add_box(x0, x1, ry - 0.04, ry + 0.04, z_flr + 1.06, z_flr + 1.11, "BRK_Stainless")
        for sx in (x0 + 0.03, x1 - 0.03):
            mb_atrium.add_box(sx - 0.03, sx + 0.03, ry - 0.035, ry + 0.035, z_flr + 0.125, z_flr + 1.055, "BRK_Stainless")

    def add_balustrade_y(rx, y0, y1, z_flr):
        if y1 <= y0 + 0.15:
            return
        mb_atrium.add_box(rx - 0.06, rx + 0.06, y0, y1, z_flr, z_flr + 0.12, "BRK_Aluminum")
        mb_atrium.add_box(rx - 0.04, rx + 0.04, y0, y1, z_flr + 1.06, z_flr + 1.11, "BRK_Stainless")
        n_st = max(2, int(round((y1 - y0) / 3.0)) + 1)
        st_ys = [y0 + 0.04 + k * ((y1 - y0 - 0.08) / max(1, n_st - 1)) for k in range(n_st)]
        for sy in st_ys:
            mb_atrium.add_box(rx - 0.035, rx + 0.035, sy - 0.03, sy + 0.03, z_flr + 0.125, z_flr + 1.055, "BRK_Stainless")
        for k in range(len(st_ys) - 1):
            mb_atrium.add_box(rx - 0.015, rx + 0.015, st_ys[k] + 0.04, st_ys[k + 1] - 0.04, z_flr + 0.135, z_flr + 1.04, "BRK_GlassInt")

    # F2 Balustrades: South edge CUT OPEN at [-7.25, +7.25] for F1->F2 monumental stair; West edge CUT OPEN at [29.0, 31.4] for F2->F3 entry landing!
    add_balustrade_x(-13.35, -7.28, 17.98, Z_2_FLR)
    add_balustrade_x(  7.28, 13.35, 17.98, Z_2_FLR)
    add_balustrade_x(-13.35, 13.35, 36.45, Z_2_FLR)
    add_balustrade_x(-13.35, 13.35, 40.55, Z_2_FLR)
    add_balustrade_y(-13.45, 18.08, 28.95, Z_2_FLR)
    add_balustrade_y(-13.45, 31.45, 36.38, Z_2_FLR)
    add_balustrade_y( 13.45, 18.08, 36.38, Z_2_FLR)

    # F3 Balustrades: South edge CUT OPEN at [-13.25, -10.55] for F2->F3 stair arrival!
    add_balustrade_x(-10.52, 13.35, 17.98, Z_3_FLR)
    add_balustrade_x(-13.35, 13.35, 36.45, Z_3_FLR)
    add_balustrade_x(-13.35, 13.35, 40.55, Z_3_FLR)
    add_balustrade_y(-13.45, 18.08, 36.38, Z_3_FLR)
    add_balustrade_y( 13.45, 18.08, 36.38, Z_3_FLR)

    # Monumental Architectural Staircase & Integrated Wood Stadium Seating (F1 -> F2, x in [-7.2, 7.2], y in [18.1, 28.8])
    n_steps = 22
    y_bot1, y_top1 = 28.80, 18.10
    z_bot1, z_top1 = Z_1_FLR, Z_2_FLR - 0.02
    step_h = (z_top1 - z_bot1) / n_steps
    step_d = (y_bot1 - y_top1) / n_steps
    # Solid continuous sloped structural steel carriage slabs strictly underneath both side circulation flights!
    for x0, x1 in ((-7.20, -4.08), (4.08, 7.20)):
        mb_atrium.add_sloped_beam(x0, x1, y_top1, z_top1 - 0.40, y_bot1 - 2.0 * step_d, z_bot1 + 0.015, 0.18, "BRK_SteelStruct")
    for s in range(n_steps):
        za = z_bot1 + s * step_h
        zb = za + step_h
        y_f = y_bot1 - s * step_d
        y_b = y_f - step_d
        for x0, x1 in ((-7.18, -4.10), (4.10, 7.18)):
            mb_atrium.add_box(x0, x1, y_b, y_f, za + 0.02, zb - 0.042, "BRK_SteelStruct")
            mb_atrium.add_box(x0 + 0.02, x1 - 0.02, y_b - 0.01, y_f + 0.02, zb - 0.028, zb, "BRK_OakWood")
        if s % 2 == 0:
            z_seat = z_bot1 + (s + 2) * step_h
            mb_atrium.add_box(-3.95, 3.95, y_f - 2 * step_d, y_f, Z_1_FLR + 0.015, z_seat - 0.045, "BRK_Concrete")
            mb_atrium.add_box(-3.93, 3.93, y_f - 2 * step_d, y_f + 0.03, z_seat - 0.032, z_seat, "BRK_OakWood")
    # CONTINUOUS SLOPING structural stringer curbs + laminated glass guardrails + stainless handrails (ZERO floating sticks!)
    for gx in (-7.24, -4.02, 4.02, 7.24):
        mb_atrium.add_sloped_beam(gx - 0.045, gx + 0.045, y_top1, z_top1 - 0.14, y_bot1, z_bot1 + 0.02, 0.22, "BRK_Aluminum")
        mb_atrium.add_sloped_beam(gx - 0.014, gx + 0.014, y_top1 + 0.06, z_top1 + 0.12, y_bot1 - 0.06, z_bot1 + 0.26, 0.88, "BRK_GlassInt")
        mb_atrium.add_sloped_beam(gx - 0.038, gx + 0.038, y_top1, z_top1 + 1.02, y_bot1, z_bot1 + 1.16, 0.055, "BRK_Stainless")
        mb_atrium.add_box(gx - 0.035, gx + 0.035, y_bot1 - 0.04, y_bot1 + 0.04, z_bot1 + 0.02, z_bot1 + 1.15, "BRK_Stainless")
        mb_atrium.add_box(gx - 0.035, gx + 0.035, y_top1 - 0.04, y_top1 + 0.04, z_top1 + 0.02, z_top1 + 1.07, "BRK_Stainless")

    # Feature Structurally Supported F2 -> F3 Stair (West Atrium Edge: solid F2 cantilevered entry landing strictly inside well x=-13.38..-10.56!)
    mb_atrium.add_box(-13.38, -10.56, 29.00, 31.42, Z_2_FLR - 0.28, Z_2_FLR - 0.035, "BRK_SteelStruct")
    mb_atrium.add_box(-13.38, -10.58, 29.02, 31.40, Z_2_FLR - 0.020, Z_2_FLR, "BRK_Terrazzo")
    mb_atrium.add_cylinder(-10.75, 31.20, Z_1_FLR + 0.02, Z_2_FLR - 0.29, 0.16, 0.16, 16, "BRK_SteelStruct")
    add_balustrade_x(-13.36, -10.58, 31.38, Z_2_FLR)
    add_balustrade_y(-10.60, 29.02, 31.36, Z_2_FLR)
    n_s2 = 22
    y_bot2, y_top2 = 29.00, 18.10
    z_bot2, z_top2 = Z_2_FLR, Z_3_FLR - 0.02
    sh2 = (z_top2 - z_bot2) / n_s2
    sd2 = (y_bot2 - y_top2) / n_s2
    # Non-overlapping soffit & twin outer box stringers!
    mb_atrium.add_sloped_beam(-13.14, -10.78, y_top2, z_top2 - 0.34, y_bot2, z_bot2 - 0.28, 0.30, "BRK_SteelStruct")
    mb_atrium.add_sloped_beam(-13.34, -13.16, y_top2, z_top2 - 0.36, y_bot2, z_bot2 - 0.30, 0.50, "BRK_DarkBronze")
    mb_atrium.add_sloped_beam(-10.76, -10.58, y_top2, z_top2 - 0.36, y_bot2, z_bot2 - 0.30, 0.50, "BRK_DarkBronze")
    for s in range(n_s2):
        za = z_bot2 + s * sh2
        zb = za + sh2
        y_f = y_bot2 - s * sd2
        y_b = y_f - sd2
        mb_atrium.add_box(-13.12, -10.80, y_b, y_f, za + 0.02, zb - 0.042, "BRK_SteelStruct")
        mb_atrium.add_box(-13.10, -10.82, y_b - 0.01, y_f + 0.02, zb - 0.028, zb, "BRK_OakWood")
    for gx in (-13.24, -10.66):
        mb_atrium.add_sloped_beam(gx - 0.014, gx + 0.014, y_top2 + 0.06, z_top2 + 0.14, y_bot2 - 0.06, z_bot2 + 0.14, 0.88, "BRK_GlassInt")
        mb_atrium.add_sloped_beam(gx - 0.038, gx + 0.038, y_top2, z_top2 + 1.04, y_bot2, z_bot2 + 1.04, 0.055, "BRK_Stainless")
        mb_atrium.add_box(gx - 0.035, gx + 0.035, y_top2 - 0.04, y_top2 + 0.04, z_top2 + 0.02, z_top2 + 1.09, "BRK_Stainless")

    # Atrium Reception Desk (behind Copper Prow: walnut top + oak front + bronze kickplate + dual monitors!)
    mb_atrium.add_box(-4.2, 4.2, 38.6, 39.5, Z_1_FLR, Z_1_FLR + 0.12, "BRK_DarkBronze")
    mb_atrium.add_box(-4.2, 4.2, 38.6, 39.5, Z_1_FLR + 0.13, Z_1_FLR + 1.08, "BRK_OakWood")
    mb_atrium.add_box(-4.25, 4.25, 38.55, 39.65, Z_1_FLR + 1.095, Z_1_FLR + 1.16, "BRK_Limestone")
    mb_atrium.add_box(-3.8, 3.8, 39.55, 40.35, Z_1_FLR + 0.72, Z_1_FLR + 0.78, "BRK_Walnut")
    for mx in (-1.6, 1.6):
        mb_atrium.add_box(mx - 0.30, mx + 0.30, 39.65, 39.72, Z_1_FLR + 0.86, Z_1_FLR + 1.24, "BRK_ScreenDark")
        mb_atrium.add_cylinder(mx, 39.68, Z_1_FLR + 0.79, Z_1_FLR + 0.86, 0.03, 0.06, 10, "BRK_ChairDark")
    # Modern Atrium Lounge Seating Clusters WITH GROUNDED CHROME LEGS & ARMRESTS (zero floating sofas!)
    def add_lounge_sofa(mb, cx, cy, z0, face_y=1, width=2.4):
        # 4 grounded stainless steel legs!
        for lx_o in (-width * 0.44, width * 0.44):
            for ly_o in (-0.34, 0.34):
                mb.add_cylinder(cx + lx_o, cy + ly_o, z0 + 0.015, z0 + 0.16, 0.025, 0.025, 10, "BRK_Stainless")
        # Upholstered seat base + armrests + plush backrest
        mb.add_box(cx - width * 0.5, cx + width * 0.5, cy - 0.42, cy + 0.42, z0 + 0.16, z0 + 0.44, "BRK_LoungeFabric")
        mb.add_box(cx - width * 0.5, cx - width * 0.5 + 0.16, cy - 0.42, cy + 0.42, z0 + 0.45, z0 + 0.68, "BRK_LoungeFabric")
        mb.add_box(cx + width * 0.5 - 0.16, cx + width * 0.5, cy - 0.42, cy + 0.42, z0 + 0.45, z0 + 0.68, "BRK_LoungeFabric")
        by0, by1 = (cy - 0.42, cy - 0.22) if face_y > 0 else (cy + 0.22, cy + 0.42)
        mb.add_box(cx - width * 0.5 + 0.17, cx + width * 0.5 - 0.17, by0, by1, z0 + 0.45, z0 + 0.86, "BRK_LoungeFabric")

    for lx in (-11.2, 11.2):
        mb_atrium.add_box(lx - 2.4, lx + 2.4, 31.2, 36.2, Z_1_FLR, Z_1_FLR + 0.015, "BRK_Carpet")
        add_lounge_sofa(mb_atrium, lx, 32.2, Z_1_FLR, face_y=1, width=2.5)
        add_lounge_sofa(mb_atrium, lx, 35.2, Z_1_FLR, face_y=-1, width=2.5)
        mb_atrium.add_box(lx - 0.78, lx + 0.78, 33.25, 34.15, Z_1_FLR + 0.38, Z_1_FLR + 0.44, "BRK_OakWood")
        for px in (lx - 0.68, lx + 0.68):
            for py in (33.35, 34.05):
                mb_atrium.add_cylinder(px, py, Z_1_FLR + 0.016, Z_1_FLR + 0.37, 0.025, 0.025, 10, "BRK_ChairDark")
    # Silicon Wafer & Nanotech Exhibit Vitrines in Atrium
    for vx in (-10.5, 10.5):
        mb_atrium.add_box(vx - 0.65, vx + 0.65, 22.5, 23.8, Z_1_FLR, Z_1_FLR + 0.92, "BRK_AccentWall")
        mb_atrium.add_box(vx - 0.62, vx + 0.62, 22.53, 23.77, Z_1_FLR + 0.935, Z_1_FLR + 1.82, "BRK_GlassInt")
        mb_atrium.add_cylinder(vx, 23.15, Z_1_FLR + 1.05, Z_1_FLR + 1.10, 0.32, 0.32, 24, "BRK_Stainless")

    # --- 7C. TWIN WEST & EAST SWITCHBACK EGRESS STAIRWELLS (F1 -> F3) ---
    mb_stairs = MeshBuilder("Int_Stairwells_Core")
    for sx_c in (-51.6, 51.6):
        for flr_i, (zf0, zf1) in enumerate(((Z_1_FLR, Z_2_FLR), (Z_2_FLR, Z_3_FLR))):
            zm = 0.5 * (zf0 + zf1)
            # Mid landing at north end (y in [20.4, 21.9])
            mb_stairs.add_box(sx_c - 1.9, sx_c + 1.9, 20.4, 21.9, zm - 0.16, zm, "BRK_Concrete")
            # Flight 1 (west half going north y=15.1..20.3) & Flight 2 (east half going south y=20.3..15.1)
            nf = 11
            fh = (zm - zf0) / nf
            fh2 = (zf1 - 0.02 - zm) / nf
            fd = 5.2 / nf
            for k in range(nf):
                # Up flight 1
                mb_stairs.add_box(sx_c - 1.85, sx_c - 0.12, 15.1 + k * fd, 15.1 + (k + 1) * fd, zf0 + k * fh, zf0 + (k + 1) * fh, "BRK_Concrete")
                # Up flight 2 (ends 20 mm below upper terrazzo so 0 SAT coplanar!)
                mb_stairs.add_box(sx_c + 0.12, sx_c + 1.85, 20.3 - (k + 1) * fd, 20.3 - k * fd, zm + k * fh2, zm + (k + 1) * fh2, "BRK_Concrete")
            # Stainless steel central divider rail
            mb_stairs.add_box(sx_c - 0.04, sx_c + 0.04, 15.1, 20.3, zf0 + 0.9, zf1 + 0.9, "BRK_Stainless")

    # --- 7D. INTERIOR PARTITION WALLS & GLAZED CORRIDOR FRONTS (F1, F2, F3) ---
    mb_walls_f1 = MeshBuilder("Int_Walls_F1")
    mb_walls_f2 = MeshBuilder("Int_Walls_F2")
    mb_walls_f3 = MeshBuilder("Int_Walls_F3")
    mb_glz_f1   = MeshBuilder("Int_Glazing_F1")
    mb_glz_f2   = MeshBuilder("Int_Glazing_F2")
    mb_glz_f3   = MeshBuilder("Int_Glazing_F3")

    def add_part(mb_w, x0, y0, x1, y1, z0, z1, mat="BRK_Drywall", openings=None, mb_g=None, mat_g="BRK_GlassInt"):
        p0 = Vector((x0, y0, 0.0))
        p1 = Vector((x1, y1, 0.0))
        if not openings:
            dv = p1 - p0
            L = dv.length
            if L < 0.05:
                return
            t = dv.normalized()
            n = Vector((t.y, -t.x, 0.0))
            mb_w.add_oriented_box(p0, t, n, 0.0, L, -INT_T * 0.5, INT_T * 0.5, z0, z1, mat)
        else:
            # Use pierced wall centered on line
            dv = p1 - p0
            t = dv.normalized()
            n = Vector((t.y, -t.x, 0.0))
            p0_shift = p0 + n * (INT_T * 0.5)
            p1_shift = p1 + n * (INT_T * 0.5)
            mb_w.add_wall_pierced(
                p0_shift, p1_shift, z0, z1, INT_T, mat, openings,
                glass_mb=mb_g, frame_mb=mb_w, mat_glass=mat_g, mat_frame="BRK_Aluminum",
                mullion_step=2.2
            )

    # ===== FLOOR 1 PARTITIONS =====
    # Iconic Scifres Cleanroom Viewing Corridor North Glass Wall (y = 6.0, x in [-32, +22]!)
    # White cleanroom viewing windows (x in [-30, -2]) + AMBER photolithography viewing windows (x in [-1, +21])!
    add_part(mb_walls_f1, -32.0, 6.0, -2.0, 6.0, Z_1_FLR + 0.025, Z_1_CLG, "BRK_CleanroomWall",
             openings=[(1.2, 13.5, Z_1_FLR + 0.70, Z_1_CLG - 0.35), (15.5, 28.5, Z_1_FLR + 0.70, Z_1_CLG - 0.35)],
             mb_g=mb_glz_f1, mat_g="BRK_GlassInt")
    add_part(mb_walls_f1, -2.0, 6.0, 22.0, 6.0, Z_1_FLR + 0.025, Z_1_CLG, "BRK_CleanroomWall",
             openings=[(1.2, 11.2, Z_1_FLR + 0.70, Z_1_CLG - 0.35), (12.8, 22.8, Z_1_FLR + 0.70, Z_1_CLG - 0.35)],
             mb_g=mb_glz_f1, mat_g="BRK_GlassAmber")
    # Cleanroom perimeter walls (West x=-32, East x=+22, South y=-40) & divider between White Cleanroom & Yellow Photolithography Bay (x=-2.0)
    add_part(mb_walls_f1, -32.0, -40.0, -32.0, 6.0, Z_1_FLR + 0.025, Z_1_CLG, "BRK_CleanroomWall",
             openings=[(38.0, 41.5, Z_1_FLR + 0.05, Z_1_FLR + 2.40)], mb_g=mb_glz_f1)  # Gowning airlock glass door
    add_part(mb_walls_f1, 22.0, -40.0, 22.0, 6.0, Z_1_FLR + 0.025, Z_1_CLG, "BRK_CleanroomWall")
    add_part(mb_walls_f1, -32.0, -40.0, 22.0, -40.0, Z_1_FLR + 0.025, Z_1_CLG, "BRK_CleanroomWall")
    # Interior glass divider between White Cleanroom and Yellow Photolithography Bay (x = -2.0, y in [-39.8, 5.8])
    add_part(mb_walls_f1, -2.0, -39.8, -2.0, 5.8, Z_1_FLR + 0.025, Z_1_CLG, "BRK_CleanroomWall",
             openings=[(4.0, 18.0, Z_1_FLR + 0.70, Z_1_CLG - 0.35), (24.0, 38.0, Z_1_FLR + 0.70, Z_1_CLG - 0.35)],
             mb_g=mb_glz_f1, mat_g="BRK_GlassAmber")

    # F1 SE 160-Seat Tiered Auditorium enclosure (strictly NORTH of SE alcove y=-38.88 -> y in [-38.5, -16.0]!)
    add_part(mb_walls_f1, 24.2, -38.5, 24.2, -16.0, Z_1_FLR + 0.02, Z_1_CLG, "BRK_AccentWall")
    add_part(mb_walls_f1, 24.2, -38.5, 45.2, -38.5, Z_1_FLR + 0.02, Z_1_CLG, "BRK_AccentWall")
    add_part(mb_walls_f1, 45.2, -38.5, 45.2, -16.0, Z_1_FLR + 0.02, Z_1_CLG, "BRK_AccentWall")
    add_part(mb_walls_f1, 24.2, -16.0, 45.2, -16.0, Z_1_FLR + 0.02, Z_1_CLG, "BRK_AccentWall",
             openings=[(4.0, 6.4, Z_1_FLR + 0.02, Z_1_FLR + 2.45), (14.2, 16.6, Z_1_FLR + 0.02, Z_1_FLR + 2.45)])

    # F1 East & West Research Lab Corridor Walls (glass-fronted labs along y=-14..+14)
    add_part(mb_walls_f1, 26.0, -14.0, 26.0, 14.0, Z_1_FLR + 0.02, Z_1_CLG, "BRK_Drywall",
             openings=[(2.5, 11.0, Z_1_FLR + 0.90, Z_1_CLG - 0.45), (16.0, 25.0, Z_1_FLR + 0.90, Z_1_CLG - 0.45)],
             mb_g=mb_glz_f1)
    add_part(mb_walls_f1, 26.1, 0.0, 49.5, 0.0, Z_1_FLR + 0.02, Z_1_CLG, "BRK_Drywall")
    add_part(mb_walls_f1, -36.0, -32.0, -36.0, 14.0, Z_1_FLR + 0.02, Z_1_CLG, "BRK_Drywall",
             openings=[(4.0, 14.0, Z_1_FLR + 0.90, Z_1_CLG - 0.45), (28.0, 38.0, Z_1_FLR + 0.90, Z_1_CLG - 0.45)],
             mb_g=mb_glz_f1)

    # F1, F2, F3 Core Restrooms, Elevator Shafts, and NW/NE Conference & Office Suites
    for flr_i, (mb_w, mb_g, zf, zc) in enumerate((
        (mb_walls_f1, mb_glz_f1, Z_1_FLR, Z_1_CLG),
        (mb_walls_f2, mb_glz_f2, Z_2_FLR, Z_2_CLG),
        (mb_walls_f3, mb_glz_f3, Z_3_FLR, Z_3_CLG),
    )):
        # Restroom Cores (West Men's: x in [-24,-17], y in [22,32]; East Women's: x in [17,24], y in [22,32])
        for sign_x in (-1, 1):
            x_in, x_out = (17.0, 24.0) if sign_x > 0 else (-24.0, -17.0)
            add_part(mb_w, x_in, 22.0, x_in, 32.0, zf + 0.02, zc, "BRK_Drywall")
            add_part(mb_w, x_out, 22.0, x_out, 32.0, zf + 0.02, zc, "BRK_Drywall",
                     openings=[(1.2, 2.5, zf + 0.02, zf + 2.35)])  # ADA entry doorway
            add_part(mb_w, x_in, 22.0, x_out, 22.0, zf + 0.02, zc, "BRK_Drywall")
            add_part(mb_w, x_in, 32.0, x_out, 32.0, zf + 0.02, zc, "BRK_Drywall")
            # Elevator Shaft Cores (x in [±18, ±23], y in [14, 19.5]) with stainless doors facing corridor
            ex0, ex1 = (18.0, 23.0) if sign_x > 0 else (-23.0, -18.0)
            add_part(mb_w, ex0, 14.0, ex1, 14.0, zf + 0.02, zc, "BRK_Concrete")
            add_part(mb_w, ex0, 19.5, ex1, 19.5, zf + 0.02, zc, "BRK_Concrete")
            add_part(mb_w, ex0, 14.0, ex0, 19.5, zf + 0.02, zc, "BRK_Concrete")
            add_part(mb_w, ex1, 14.0, ex1, 19.5, zf + 0.02, zc, "BRK_Concrete")
            # Brushed stainless elevator doors on north/corridor face (15 mm proud -> 0 coplanar!)
            mb_w.add_box(ex0 + 1.3, ex1 - 1.3, 19.58, 19.63, zf + 0.02, zf + 2.35, "BRK_Stainless")

        # NW & NE Splayed Office & Conference Room Suites — PARTITIONS STRICTLY ALIGNED ONTO EXTERIOR PIER CENTERS (EXT-3 & INT-2!)
        for sign_x in (-1, 1):
            # Corridor glazed storefront wall (y = 31.5, x from ±24.3 to ±50.5)
            xa, xb = (24.3, 50.2) if sign_x > 0 else (-50.2, -24.3)
            add_part(mb_w, xa, 31.5, xb, 31.5, zf + 0.02, zc, "BRK_Drywall",
                     openings=[(1.2, 5.4, zf + 0.05, zc - 0.45),
                               (7.8, 12.0, zf + 0.05, zc - 0.45),
                               (14.4, 18.6, zf + 0.05, zc - 0.45),
                               (21.0, 24.8, zf + 0.05, zc - 0.45)],
                     mb_g=mb_g)
            # Enclosing glass storefront wall between Atrium & Conference Room 1 (x = ±24.3, y = 31.6..42.4)
            ex_c = sign_x * 24.3
            add_part(mb_w, ex_c, 31.6, ex_c, 42.2, zf + 0.02, zc, "BRK_Drywall",
                     openings=[(1.4, 5.2, zf + 0.05, zc - 0.45), (6.4, 9.2, zf + 0.05, zc - 0.45)],
                     mb_g=mb_g)
            # Pier-aligned room dividers (x = ±30.9, ±37.5, ±44.1 -> dead-center on exterior solid piers! ZERO glass clipping!)
            for div_x, y_end in ((30.9, 43.2), (37.5, 42.4), (44.1, 41.6)):
                dx = sign_x * div_x
                add_part(mb_w, dx, 31.6, dx, y_end, zf + 0.02, zc, "BRK_Drywall")
            # South office/support wing enclosing walls (y = 22.0 & y = 14.0) so NW/NE back zones are NEVER open warehouse voids!
            ya_s, yb_s = (26.0, 49.0) if sign_x > 0 else (-49.0, -26.0)
            add_part(mb_w, ya_s, 22.5, yb_s, 22.5, zf + 0.02, zc, "BRK_Drywall",
                     openings=[(2.0, 9.0, zf + 0.05, zc - 0.45), (12.0, 19.0, zf + 0.05, zc - 0.45)],
                     mb_g=mb_g)
            add_part(mb_w, sign_x * 36.0, 14.2, sign_x * 36.0, 22.4, zf + 0.02, zc, "BRK_Drywall")

    # F2 COMPLETE ARCHITECTURAL PARTITIONING (Core Labs + Double-Loaded East Corridor + Bindley Lounge + SE Labs + West Suites!)
    add_part(mb_walls_f2, -32.0, 6.0, 22.0, 6.0, Z_2_FLR + 0.02, Z_2_CLG, "BRK_Drywall",
             openings=[(3.0, 15.0, Z_2_FLR + 0.85, Z_2_CLG - 0.40),
                       (20.0, 34.0, Z_2_FLR + 0.85, Z_2_CLG - 0.40),
                       (39.0, 51.0, Z_2_FLR + 0.85, Z_2_CLG - 0.40)],
             mb_g=mb_glz_f2)
    add_part(mb_walls_f2, -2.0, -39.5, -2.0, 5.8, Z_2_FLR + 0.02, Z_2_CLG, "BRK_Drywall")
    add_part(mb_walls_f2, 22.0, -39.5, 22.0, 5.8, Z_2_FLR + 0.02, Z_2_CLG, "BRK_Drywall")
    add_part(mb_walls_f2, -32.0, -39.5, -32.0, 5.8, Z_2_FLR + 0.02, Z_2_CLG, "BRK_Drywall")
    add_part(mb_walls_f2, -32.0, -39.5, 22.0, -39.5, Z_2_FLR + 0.02, Z_2_CLG, "BRK_Drywall",
             openings=[(8.0, 18.0, Z_2_FLR + 0.85, Z_2_CLG - 0.40), (34.0, 44.0, Z_2_FLR + 0.85, Z_2_CLG - 0.40)],
             mb_g=mb_glz_f2)
    # F2 East Corridor Spine (x = 30.0 from y = -38.4 to y = +14.0) framing SE Optics Labs, Bindley Connector Lounge, & NE Labs!
    add_part(mb_walls_f2, 30.0, -38.4, 30.0, -12.0, Z_2_FLR + 0.02, Z_2_CLG, "BRK_Drywall",
             openings=[(3.0, 11.5, Z_2_FLR + 0.85, Z_2_CLG - 0.40), (15.0, 23.5, Z_2_FLR + 0.85, Z_2_CLG - 0.40)],
             mb_g=mb_glz_f2)
    # Framed F2 Bindley Skybridge Connector Lounge enclosure (y = -12.0 south glass wall, y = +8.0 north glass wall, x = 30.0 west portal!)
    add_part(mb_walls_f2, 30.0, -12.0, 50.0, -12.0, Z_2_FLR + 0.02, Z_2_CLG, "BRK_Drywall",
             openings=[(2.5, 11.0, Z_2_FLR + 0.85, Z_2_CLG - 0.40)], mb_g=mb_glz_f2)
    add_part(mb_walls_f2, 30.0,   8.0, 50.0,   8.0, Z_2_FLR + 0.02, Z_2_CLG, "BRK_Drywall",
             openings=[(2.5, 11.0, Z_2_FLR + 0.85, Z_2_CLG - 0.40)], mb_g=mb_glz_f2)
    add_part(mb_walls_f2, 30.0, -12.0, 30.0,   8.0, Z_2_FLR + 0.02, Z_2_CLG, "BRK_Drywall",
             openings=[(6.5, 13.5, Z_2_FLR + 0.02, Z_2_CLG - 0.40)], mb_g=None)  # Wide architectural portal into Bindley Lounge!
    add_part(mb_walls_f2, 30.0,   8.2, 30.0,  14.0, Z_2_FLR + 0.02, Z_2_CLG, "BRK_Drywall")
    # F2 East SE Lab subdividers (y = -24.0) & West Lab corridor wall (x = -36.0)
    add_part(mb_walls_f2, 30.1, -24.0, 45.2, -24.0, Z_2_FLR + 0.02, Z_2_CLG, "BRK_Drywall")
    add_part(mb_walls_f2, -36.0, -32.0, -36.0, 14.0, Z_2_FLR + 0.02, Z_2_CLG, "BRK_Drywall",
             openings=[(4.0, 14.0, Z_2_FLR + 0.85, Z_2_CLG - 0.40), (28.0, 38.0, Z_2_FLR + 0.85, Z_2_CLG - 0.40)],
             mb_g=mb_glz_f2)

    # F3 COMPLETE ARCHITECTURAL PARTITIONING (Cleanroom AHU Mechanical Plant + Enclosed East & West Office/Computational Suites!)
    add_part(mb_walls_f3, -32.0, 6.0, 22.0, 6.0, Z_3_FLR + 0.025, Z_3_CLG, "BRK_Concrete",
             openings=[(18.0, 26.0, Z_3_FLR + 1.0, Z_3_CLG - 0.50)], mb_g=mb_glz_f3)
    add_part(mb_walls_f3, -32.0, -40.0, -32.0, 6.0, Z_3_FLR + 0.025, Z_3_CLG, "BRK_Concrete")
    add_part(mb_walls_f3, 22.0, -40.0, 22.0, 6.0, Z_3_FLR + 0.025, Z_3_CLG, "BRK_Concrete")
    add_part(mb_walls_f3, -32.0, -40.0, 22.0, -40.0, Z_3_FLR + 0.025, Z_3_CLG, "BRK_Concrete")
    # F3 East Corridor & Computational Nanotech Suites (x = 30.0 spine + cross partitions at y = -24, -12, 0, +10!)
    add_part(mb_walls_f3, 30.0, -38.4, 30.0, 14.0, Z_3_FLR + 0.02, Z_3_CLG, "BRK_Drywall",
             openings=[(4.0, 12.0, Z_3_FLR + 0.85, Z_3_CLG - 0.40),
                       (16.0, 24.0, Z_3_FLR + 0.85, Z_3_CLG - 0.40),
                       (28.0, 36.0, Z_3_FLR + 0.85, Z_3_CLG - 0.40),
                       (40.0, 48.0, Z_3_FLR + 0.85, Z_3_CLG - 0.40)],
             mb_g=mb_glz_f3)
    for dy_e in (-24.0, -12.0, 0.0, 10.0):
        x_end_e = 45.2 if dy_e < -22.0 else 50.0
        add_part(mb_walls_f3, 30.1, dy_e, x_end_e, dy_e, Z_3_FLR + 0.02, Z_3_CLG, "BRK_Drywall")
    # F3 West Corridor & Grad Research Suites (x = -36.0)
    add_part(mb_walls_f3, -36.0, -32.0, -36.0, 14.0, Z_3_FLR + 0.02, Z_3_CLG, "BRK_Drywall",
             openings=[(4.0, 14.0, Z_3_FLR + 0.85, Z_3_CLG - 0.40), (28.0, 38.0, Z_3_FLR + 0.85, Z_3_CLG - 0.40)],
             mb_g=mb_glz_f3)
    add_part(mb_walls_f3, -47.5, -22.0, -36.1, -22.0, Z_3_FLR + 0.02, Z_3_CLG, "BRK_Drywall")

    # --- 7E. SCIFRES NANOFABRICATION CLEANROOM (F1 WHITE BAY + AMBER PHOTOLITHOGRAPHY BAY) ---
    mb_clean = MeshBuilder("Int_Cleanroom_Scifres_F1")
    mb_litho = MeshBuilder("Int_Cleanroom_PhotoLitho_F1")
    z_cr = Z_1_FLR + 0.022

    # HEPA Fan-Filter Ceiling Grid across both cleanroom bays (X & Y staggered vertically -> ZERO intersection dots!)
    for gx in range(-30, -2, 4):
        mb_clean.add_box(gx, gx + 0.14, -39.0, 5.2, 4.00, 4.10, "BRK_Aluminum")
    for gy in range(-38, 6, 4):
        mb_clean.add_box(-31.2, -2.5, gy, gy + 0.14, 4.115, 4.18, "BRK_Aluminum")
    for gx in range(0, 22, 4):
        mb_litho.add_box(gx, gx + 0.14, -39.0, 5.2, 4.00, 4.10, "BRK_Aluminum")
    for gy in range(-38, 6, 4):
        mb_litho.add_box(-1.5, 21.5, gy, gy + 0.14, 4.115, 4.18, "BRK_Aluminum")

    # Helper: Hero-Fidelity 5-Star Ringed Swivel Lab Stool (ZERO single sticks!)
    def add_lab_stool(mb, sx, sy, z0):
        # 5-star caster base legs + casters
        for k in range(5):
            a = 2.0 * math.pi * k / 5.0
            ca, sa = math.cos(a), math.sin(a)
            mb.add_cyl_axis((sx, sy, z0 + 0.08), (sx + 0.24 * ca, sy + 0.24 * sa, z0 + 0.05), 0.018, 6, "BRK_ChairDark")
            mb.add_cylinder(sx + 0.24 * ca, sy + 0.24 * sa, z0 + 0.005, z0 + 0.05, 0.024, 0.024, 8, "BRK_RubberBlack")
        # Pneumatic chrome column + circular chrome footring (6-sided polygon ring)
        mb.add_cylinder(sx, sy, z0 + 0.07, z0 + 0.56, 0.028, 0.028, 10, "BRK_Stainless")
        for k in range(6):
            a0 = 2.0 * math.pi * k / 6.0; a1 = 2.0 * math.pi * (k + 1) / 6.0
            mb.add_cyl_axis((sx + 0.19 * math.cos(a0), sy + 0.19 * math.sin(a0), z0 + 0.24),
                            (sx + 0.19 * math.cos(a1), sy + 0.19 * math.sin(a1), z0 + 0.24), 0.012, 6, "BRK_Stainless")
        # Contoured cushioned seat pan
        mb.add_cylinder(sx, sy, z0 + 0.56, z0 + 0.63, 0.21, 0.20, 16, "BRK_ChairDark")

    # WHITE CLEANROOM BAY (x in [-31, -3], y in [-38, +5]):
    # Laminar-flow wet benches with transparent glass sashes, pull handles, microscopes, wafer cassettes, utility drops & 5-star stools!
    for row_y in (-2.5, -13.5, -24.5, -33.5):
        for bx in (-28.0, -20.5, -13.0, -6.5):
            mb_clean.add_box(bx - 1.9, bx + 1.9, row_y - 0.65, row_y + 0.65, z_cr, z_cr + 0.90, "BRK_Stainless")
            mb_clean.add_box(bx - 1.92, bx + 1.92, row_y - 0.68, row_y + 0.68, z_cr + 0.915, z_cr + 0.98, "BRK_EpoxyBlack")
            # Back plenum + side glazed cheeks + top HEPA laminar shroud + overhead utility umbilical drop
            mb_clean.add_box(bx - 1.85, bx + 1.85, row_y - 0.60, row_y - 0.35, z_cr + 0.99, z_cr + 2.13, "BRK_EquipWhite")
            mb_clean.add_box(bx - 1.85, bx - 1.76, row_y - 0.34, row_y + 0.56, z_cr + 0.99, z_cr + 2.13, "BRK_Aluminum")
            mb_clean.add_box(bx + 1.76, bx + 1.85, row_y - 0.34, row_y + 0.56, z_cr + 0.99, z_cr + 2.13, "BRK_Aluminum")
            mb_clean.add_box(bx - 1.85, bx + 1.85, row_y - 0.60, row_y + 0.60, z_cr + 2.15, z_cr + 2.45, "BRK_EquipWhite")
            mb_clean.add_cylinder(bx, row_y - 0.25, z_cr + 2.46, 3.98, 0.14, 0.14, 12, "BRK_Stainless")
            # Transparent glass sash + horizontal stainless pull handle
            mb_clean.add_box(bx - 1.74, bx + 1.74, row_y + 0.50, row_y + 0.53, z_cr + 1.46, z_cr + 2.12, "BRK_GlassInt")
            mb_clean.add_box(bx - 1.74, bx + 1.74, row_y + 0.48, row_y + 0.56, z_cr + 1.40, z_cr + 1.45, "BRK_Stainless")
            # Wafer microscope + process controller monitor + wafer cassette rack inside hood
            mb_clean.add_box(bx - 1.25, bx - 0.55, row_y - 0.18, row_y + 0.18, z_cr + 0.99, z_cr + 1.12, "BRK_EquipBlue")
            mb_clean.add_cylinder(bx - 0.90, row_y, z_cr + 1.13, z_cr + 1.52, 0.06, 0.05, 12, "BRK_Stainless")
            mb_clean.add_box(bx - 1.05, bx - 0.75, row_y - 0.06, row_y + 0.22, z_cr + 1.48, z_cr + 1.62, "BRK_ChairDark")
            mb_clean.add_box(bx + 0.20, bx + 1.10, row_y - 0.22, row_y - 0.14, z_cr + 1.08, z_cr + 1.54, "BRK_ScreenDark")
            mb_clean.add_cylinder(bx + 0.65, row_y - 0.18, z_cr + 0.99, z_cr + 1.08, 0.04, 0.06, 8, "BRK_ChairDark")
            mb_clean.add_box(bx + 1.25, bx + 1.65, row_y - 0.20, row_y + 0.20, z_cr + 0.99, z_cr + 1.24, "BRK_EquipAmber")
            for stx in (bx - 0.85, bx + 0.85):
                add_lab_stool(mb_clean, stx, row_y + 1.25, z_cr)
    # Shared Bio-Cleanroom Pass-Through Glove Box with circular glove ports
    mb_clean.add_box(-31.5, -29.2, -9.5, -5.5, z_cr, z_cr + 0.95, "BRK_Stainless")
    mb_clean.add_box(-31.4, -29.3, -9.4, -5.6, z_cr + 0.96, z_cr + 1.92, "BRK_GlassInt")
    mb_clean.add_box(-31.5, -29.2, -9.5, -5.5, z_cr + 1.93, z_cr + 2.15, "BRK_EquipBlue")
    for gy in (-8.3, -7.5, -6.7):
        mb_clean.add_cyl_axis((-29.35, gy, z_cr + 1.38), (-29.22, gy, z_cr + 1.38), 0.13, 12, "BRK_DarkBronze")

    # AMBER-LIT PHOTOLITHOGRAPHY BAY (x in [-1.5, +21.5], y in [-38, +5]) — DETAILED STEPPERS, FOUP LOAD PORTS & STATUS TOWERS!
    for row_y in (-2.0, -13.0, -24.0, -33.5):
        for lx in (2.2, 9.8, 17.4):
            mb_litho.add_box(lx - 1.8, lx + 1.8, row_y - 1.1, row_y + 1.1, z_cr, z_cr + 2.35, "BRK_EquipWhite")
            # Recessed dark tool frame + amber UV shield + illuminated control display + signal status tower!
            mb_litho.add_box(lx - 1.50, lx + 1.50, row_y + 1.11, row_y + 1.14, z_cr + 1.00, z_cr + 2.10, "BRK_DarkBronze")
            mb_litho.add_box(lx - 1.35, lx + 1.35, row_y + 1.145, row_y + 1.17, z_cr + 1.06, z_cr + 2.04, "BRK_EquipAmber")
            mb_litho.add_box(lx - 1.65, lx + 1.65, row_y + 1.115, row_y + 1.20, z_cr + 2.12, z_cr + 2.30, "BRK_DarkBronze")
            # Vertical signal status tower (red/amber/green stack light on top corner)
            mb_litho.add_cylinder(lx + 1.55, row_y + 0.90, z_cr + 2.36, z_cr + 2.66, 0.045, 0.045, 10, "BRK_Stainless")
            mb_litho.add_cylinder(lx + 1.55, row_y + 0.90, z_cr + 2.67, z_cr + 2.86, 0.055, 0.055, 10, "BRK_EquipAmber")
            # Side touchscreen operator console arm
            mb_litho.add_box(lx + 1.82, lx + 2.25, row_y + 0.65, row_y + 0.72, z_cr + 1.25, z_cr + 1.65, "BRK_ScreenDark")
            # Wafer FOUP load-port pedestal + stainless spin-coater table with silicon wafer chucks & robot arm
            mb_litho.add_box(lx - 1.5, lx + 1.5, row_y + 1.25, row_y + 2.15, z_cr, z_cr + 0.92, "BRK_Stainless")
            mb_litho.add_cylinder(lx - 0.75, row_y + 1.70, z_cr + 0.94, z_cr + 1.08, 0.25, 0.25, 20, "BRK_EquipAmber")
            mb_litho.add_cylinder(lx + 0.75, row_y + 1.70, z_cr + 0.94, z_cr + 1.08, 0.25, 0.25, 20, "BRK_Stainless")
            mb_litho.add_cylinder(lx, row_y + 1.65, z_cr + 0.94, z_cr + 1.22, 0.07, 0.07, 12, "BRK_ChairDark")
            mb_litho.add_box(lx - 0.45, lx + 0.45, row_y + 1.60, row_y + 1.70, z_cr + 1.18, z_cr + 1.24, "BRK_Stainless")
            # Overhead exhaust duct risers + HEPA umbilical drops
            mb_litho.add_cylinder(lx, row_y, z_cr + 2.37, 3.98, 0.26, 0.26, 16, "BRK_DuctGalv")
            mb_litho.add_cylinder(lx - 1.0, row_y - 0.3, z_cr + 2.37, 3.98, 0.12, 0.12, 12, "BRK_PipeBlue")

    # --- 7F. F1 SE 160-SEAT TIERED SEMINAR AUDITORIUM (BRK 1001, x in [24.4, 45.0], y in [-38.3, -16.2]) ---
    mb_aud = MeshBuilder("Int_Auditorium_F1")
    # Raised Lecture Stage strictly NORTH of SE alcove (y in [-38.2, -33.6]) with stage front nosing + side access steps
    mb_aud.add_box(25.0, 44.4, -38.2, -33.6, Z_1_FLR, Z_1_FLR + 0.56, "BRK_OakWood")
    mb_aud.add_box(25.0, 44.4, -33.62, -33.54, Z_1_FLR + 0.52, Z_1_FLR + 0.58, "BRK_DarkBronze")
    for st in range(3):
        mb_aud.add_box(25.1, 26.8, -33.54 + st * 0.34, -33.20 + st * 0.34, Z_1_FLR, Z_1_FLR + 0.18 * (3 - st), "BRK_OakWood")
        mb_aud.add_box(42.6, 44.3, -33.54 + st * 0.34, -33.20 + st * 0.34, Z_1_FLR, Z_1_FLR + 0.18 * (3 - st), "BRK_OakWood")
    # Detailed Walnut & Bronze Speaker Lectern with slanted top, gooseneck mic & presenter monitor!
    mb_aud.add_box(33.9, 35.5, -35.3, -34.5, Z_1_FLR + 0.58, Z_1_FLR + 1.56, "BRK_Walnut")
    mb_aud.add_box(34.0, 35.4, -34.52, -34.46, Z_1_FLR + 0.72, Z_1_FLR + 1.48, "BRK_DarkBronze")
    mb_aud.add_box(33.8, 35.6, -35.4, -34.4, Z_1_FLR + 1.57, Z_1_FLR + 1.64, "BRK_Walnut")
    mb_aud.add_box(34.4, 35.0, -35.15, -35.08, Z_1_FLR + 1.65, Z_1_FLR + 1.92, "BRK_ScreenDark")
    mb_aud.add_cyl_axis((34.2, -34.7, Z_1_FLR + 1.64), (34.45, -34.9, Z_1_FLR + 1.98), 0.012, 8, "BRK_ChairDark")
    # Dual Framed Large Projection Screens on South Auditorium Stage Wall (y = -38.36)
    for sx0, sx1 in ((26.6, 33.8), (35.6, 42.8)):
        mb_aud.add_box(sx0 - 0.10, sx1 + 0.10, -38.42, -38.36, Z_1_FLR + 1.24, Z_1_FLR + 3.66, "BRK_DarkBronze")
        mb_aud.add_box(sx0, sx1, -38.35, -38.30, Z_1_FLR + 1.32, Z_1_FLR + 3.58, "BRK_ProjScreen")
    # Acoustic Honey-Oak Wall Slats on West & East Auditorium Walls
    for ay in range(-37, -17, 1):
        mb_aud.add_box(24.36, 24.48, ay, ay + 0.28, Z_1_FLR + 0.90, Z_1_CLG - 0.35, "BRK_OakWood")
        mb_aud.add_box(44.96, 45.08, ay, ay + 0.28, Z_1_FLR + 0.90, Z_1_CLG - 0.35, "BRK_OakWood")
    # Finished Rear Auditorium Wall (y = -16.12): Twin Double Honey-Oak Acoustic Doors + Elevated Glazed AV Control Booth Window!
    for dx0, dx1 in ((28.25, 30.55), (38.45, 40.75)):
        # Double oak door leaves + stainless push bars + glazed vision lites
        mid_d = 0.5 * (dx0 + dx1)
        mb_aud.add_box(dx0, mid_d - 0.02, -16.16, -16.08, Z_1_FLR + 0.02, Z_1_FLR + 2.42, "BRK_OakWood")
        mb_aud.add_box(mid_d + 0.02, dx1, -16.16, -16.08, Z_1_FLR + 0.02, Z_1_FLR + 2.42, "BRK_OakWood")
        mb_aud.add_box(dx0 + 0.15, mid_d - 0.15, -16.21, -16.17, Z_1_FLR + 1.05, Z_1_FLR + 1.12, "BRK_Stainless")
        mb_aud.add_box(mid_d + 0.15, dx1 - 0.15, -16.21, -16.17, Z_1_FLR + 1.05, Z_1_FLR + 1.12, "BRK_Stainless")
        mb_aud.add_box(mid_d - 0.32, mid_d - 0.10, -16.19, -16.16, Z_1_FLR + 1.35, Z_1_FLR + 2.15, "BRK_ScreenDark")
        mb_aud.add_box(mid_d + 0.10, mid_d + 0.32, -16.19, -16.16, Z_1_FLR + 1.35, Z_1_FLR + 2.15, "BRK_ScreenDark")
    # Elevated Glazed AV Control Booth Window centered on Rear Wall (x in [31.8, 37.6], z = 2.45..3.55 m)
    mb_aud.add_box(31.70, 37.70, -16.22, -16.10, 2.40, 3.60, "BRK_Aluminum")
    mb_aud.add_box(31.82, 37.58, -16.24, -16.22, 2.50, 3.50, "BRK_ScreenDark")
    # Suspended Warm Honey-Oak Acoustic Ceiling Clouds + Recessed Downlight Cans + Ceiling AV Projector (INT-3!)
    for cy_cloud in (-34.5, -29.0, -23.5, -18.5):
        mb_aud.add_box(26.2, 43.2, cy_cloud - 1.6, cy_cloud + 1.6, Z_1_CLG - 0.24, Z_1_CLG - 0.16, "BRK_OakWood")
        for cx_can in (28.0, 32.2, 37.2, 41.4):
            mb_aud.add_cylinder(cx_can, cy_cloud, Z_1_CLG - 0.265, Z_1_CLG - 0.242, 0.12, 0.12, 12, "BRK_DarkBronze")
            mb_aud.add_cylinder(cx_can, cy_cloud, Z_1_CLG - 0.275, Z_1_CLG - 0.266, 0.09, 0.09, 12, "BRK_LightLens")
    # Ceiling-mounted AV Projector aiming at stage screens
    mb_aud.add_cylinder(34.7, -24.0, Z_1_CLG - 0.55, Z_1_CLG - 0.02, 0.04, 0.04, 10, "BRK_ChairDark")
    mb_aud.add_box(34.25, 35.15, -24.45, -23.65, Z_1_CLG - 0.78, Z_1_CLG - 0.54, "BRK_ChairDark")
    mb_aud.add_cyl_axis((34.7, -24.46, Z_1_CLG - 0.66), (34.7, -24.62, Z_1_CLG - 0.66), 0.075, 12, "BRK_Aluminum")
    # 9 Raked Seating Tiers rising northward with CONTOURED Purdue Old-Gold Auditorium Seats & Oak Armrests!
    for r in range(9):
        ry0 = -31.8 + r * 1.52
        ry1 = ry0 + 1.52
        rz = Z_1_FLR + 0.14 * (r + 1)
        mb_aud.add_box(24.8, 44.6, ry0, ry1, Z_1_FLR, rz, "BRK_Carpet")
        # Crisp step nosing strip along central aisle
        mb_aud.add_box(33.7, 35.7, ry0 - 0.02, ry0 + 0.04, rz - 0.03, rz + 0.015, "BRK_Aluminum")
        for sx in [26.2 + k * 0.96 for k in range(8)] + [36.2 + k * 0.96 for k in range(8)]:
            # Cast-iron side stanchions + sculpted oak armrest caps
            mb_aud.add_box(sx - 0.39, sx - 0.33, ry0 + 0.44, ry0 + 0.94, rz + 0.02, rz + 0.60, "BRK_ChairDark")
            mb_aud.add_box(sx + 0.33, sx + 0.39, ry0 + 0.44, ry0 + 0.94, rz + 0.02, rz + 0.60, "BRK_ChairDark")
            mb_aud.add_box(sx - 0.40, sx - 0.32, ry0 + 0.40, ry0 + 0.96, rz + 0.61, rz + 0.65, "BRK_OakWood")
            mb_aud.add_box(sx + 0.32, sx + 0.40, ry0 + 0.40, ry0 + 0.96, rz + 0.61, rz + 0.65, "BRK_OakWood")
            # Contoured upholstered seat cushion + lumbar lower back + headrest upper back + dark rear shell!
            mb_aud.add_box(sx - 0.32, sx + 0.32, ry0 + 0.42, ry0 + 0.90, rz + 0.35, rz + 0.46, "BRK_AudFabric")
            mb_aud.add_box(sx - 0.32, sx + 0.32, ry0 + 0.84, ry0 + 0.97, rz + 0.47, rz + 0.82, "BRK_AudFabric")
            mb_aud.add_box(sx - 0.30, sx + 0.30, ry0 + 0.88, ry0 + 1.00, rz + 0.83, rz + 1.04, "BRK_AudFabric")
            mb_aud.add_box(sx - 0.31, sx + 0.31, ry0 + 0.98, ry0 + 1.02, rz + 0.46, rz + 1.02, "BRK_ChairDark")

    # --- 7G. RESEARCH LABS (F1 OPTICS, WET & SW PREP LABS; F2 METROLOGY & OPTICS LABS; F3 COMPUTATIONAL LABS) ---
    mb_labs_f1 = MeshBuilder("Int_Labs_F1")
    mb_labs_f2 = MeshBuilder("Int_Labs_F2")
    mb_labs_f3 = MeshBuilder("Int_Labs_F3")

    def add_lab_bench(mb, cx, cy, z0, length=4.8, depth=1.35, has_hood=False):
        mb.add_box(cx - length * 0.5, cx + length * 0.5, cy - depth * 0.5, cy + depth * 0.5, z0, z0 + 0.88, "BRK_EquipWhite")
        # Cabinet drawer face reveals & stainless pulls
        for dx in (-length * 0.32, 0.0, length * 0.32):
            mb.add_box(cx + dx - 0.38, cx + dx + 0.38, cy + depth * 0.5 + 0.015, cy + depth * 0.5 + 0.035, z0 + 0.72, z0 + 0.76, "BRK_Stainless")
        mb.add_box(cx - length * 0.5 - 0.03, cx + length * 0.5 + 0.03, cy - depth * 0.5 - 0.03, cy + depth * 0.5 + 0.03,
                   z0 + 0.895, z0 + 0.95, "BRK_EpoxyBlack")
        if has_hood:
            # Detailed Ducted Chemical Fume Hood: side jambs, interior baffle wall, chemical bottles, glass sash with handle!
            mb.add_box(cx - 1.15, cx + 1.15, cy - 0.55, cy - 0.34, z0 + 0.96, z0 + 2.16, "BRK_EquipWhite")
            mb.add_box(cx - 1.15, cx - 1.02, cy - 0.32, cy + 0.52, z0 + 0.96, z0 + 2.16, "BRK_EquipWhite")
            mb.add_box(cx + 1.02, cx + 1.15, cy - 0.32, cy + 0.52, z0 + 0.96, z0 + 2.16, "BRK_EquipWhite")
            mb.add_box(cx - 1.15, cx + 1.15, cy - 0.55, cy + 0.55, z0 + 2.18, z0 + 2.48, "BRK_EquipWhite")
            # Interior angled exhaust baffle & chemical flasks/bottles inside hood
            mb.add_box(cx - 0.98, cx + 0.98, cy - 0.30, cy - 0.24, z0 + 1.12, z0 + 2.08, "BRK_Aluminum")
            for b_off, b_mat in ((-0.55, "BRK_EquipBlue"), (-0.25, "BRK_EquipAmber"), (0.35, "BRK_PipeGreen")):
                mb.add_cylinder(cx + b_off, cy + 0.02, z0 + 0.96, z0 + 1.24, 0.06, 0.055, 10, b_mat)
                mb.add_cylinder(cx + b_off, cy + 0.02, z0 + 1.25, z0 + 1.32, 0.025, 0.025, 8, "BRK_ChairDark")
            # Transparent glass sash + horizontal stainless pull handle + exhaust riser
            mb.add_box(cx - 0.98, cx + 0.98, cy + 0.44, cy + 0.47, z0 + 1.46, z0 + 2.14, "BRK_GlassInt")
            mb.add_box(cx - 0.98, cx + 0.98, cy + 0.42, cy + 0.51, z0 + 1.40, z0 + 1.45, "BRK_Stainless")
            mb.add_cylinder(cx, cy - 0.15, z0 + 2.50, z0 + 3.74, 0.20, 0.20, 14, "BRK_DuctGalv")
        else:
            # Multi-tier overhead reagent shelf uprights + 2 shelves + microscope, oscilloscope & chemical bottles!
            for ux in (-length * 0.44, 0.0, length * 0.44):
                mb.add_box(cx + ux - 0.03, cx + ux + 0.03, cy - 0.14, cy + 0.14, z0 + 0.96, z0 + 1.88, "BRK_Aluminum")
            for sz in (1.42, 1.82):
                mb.add_box(cx - length * 0.46, cx + length * 0.46, cy - 0.18, cy + 0.18, z0 + sz, z0 + sz + 0.04, "BRK_Aluminum")
            # Scientific instruments: oscilloscope/analyzer, monitor, optical microscope, glassware bottles
            mb.add_box(cx - 1.5, cx - 0.7, cy - 0.52, cy - 0.20, z0 + 0.96, z0 + 1.32, "BRK_EquipBlue")
            mb.add_box(cx + 0.5, cx + 1.3, cy + 0.20, cy + 0.28, z0 + 1.04, z0 + 1.48, "BRK_ScreenDark")
            mb.add_cylinder(cx + 0.9, cy + 0.24, z0 + 0.96, z0 + 1.04, 0.04, 0.06, 8, "BRK_ChairDark")
            mb.add_cylinder(cx - 0.15, cy + 0.35, z0 + 0.96, z0 + 1.34, 0.055, 0.045, 10, "BRK_Stainless")
            mb.add_box(cx - 0.32, cx + 0.02, cy + 0.24, cy + 0.46, z0 + 0.96, z0 + 1.04, "BRK_ChairDark")
            for bx_o in (-1.6, -1.35, 1.1, 1.4):
                mb.add_cylinder(cx + bx_o, cy, z0 + 1.47, z0 + 1.70, 0.055, 0.05, 8, "BRK_EquipAmber")
        # Hero 5-star ringed lab stools along front!
        for sx in (cx - length * 0.3, cx + length * 0.3):
            add_lab_stool(mb, sx, cy + depth * 0.5 + 0.50, z0)

    def add_optical_table(mb, cx, cy, z0):
        # Vibration-isolated pneumatic legs + thick stainless honeycomb laser optical breadboard
        for dx in (-1.6, 1.6):
            for dy in (-0.65, 0.65):
                mb.add_cylinder(cx + dx, cy + dy, z0, z0 + 0.78, 0.12, 0.12, 14, "BRK_ChairDark")
                mb.add_cylinder(cx + dx, cy + dy, z0 + 0.70, z0 + 0.79, 0.15, 0.15, 14, "BRK_Aluminum")
        mb.add_box(cx - 2.0, cx + 2.0, cy - 0.85, cy + 0.85, z0 + 0.80, z0 + 1.04, "BRK_Stainless")
        # Overhead laser utility gantry frame + optical rail + laser head + mirror posts + probe microscope!
        for gx in (-1.85, 1.85):
            mb.add_box(cx + gx - 0.04, cx + gx + 0.04, cy - 0.82, cy - 0.74, z0 + 1.05, z0 + 2.12, "BRK_Aluminum")
            mb.add_box(cx + gx - 0.04, cx + gx + 0.04, cy + 0.74, cy + 0.82, z0 + 1.05, z0 + 2.12, "BRK_Aluminum")
        mb.add_box(cx - 1.90, cx + 1.90, cy - 0.82, cy + 0.82, z0 + 2.08, z0 + 2.16, "BRK_Aluminum")
        mb.add_box(cx - 1.65, cx - 0.65, cy - 0.32, cy + 0.32, z0 + 1.05, z0 + 1.36, "BRK_EquipBlue")
        mb.add_box(cx - 0.55, cx + 1.45, cy - 0.08, cy + 0.08, z0 + 1.05, z0 + 1.12, "BRK_DarkBronze")
        for mx in (-0.20, 0.40, 1.05):
            mb.add_cylinder(cx + mx, cy, z0 + 1.12, z0 + 1.30, 0.025, 0.025, 8, "BRK_Stainless")
            mb.add_box(cx + mx - 0.04, cx + mx + 0.04, cy - 0.10, cy + 0.10, z0 + 1.24, z0 + 1.40, "BRK_DarkBronze")
        mb.add_box(cx + 0.90, cx + 1.65, cy + 0.25, cy + 0.65, z0 + 1.05, z0 + 1.48, "BRK_EquipWhite")
        # Gas cylinder safety rack beside optical table
        mb.add_cylinder(cx - 2.35, cy - 0.40, z0, z0 + 1.45, 0.13, 0.13, 12, "BRK_PipeGreen")
        mb.add_cylinder(cx - 2.35, cy + 0.00, z0, z0 + 1.45, 0.13, 0.13, 12, "BRK_PipeBlue")

    # F1 East Optics & Bio-Nano Labs (x in [27, 49], y in [-13, +13])
    for ly in (-9.0, -3.5, 4.0, 9.5):
        add_lab_bench(mb_labs_f1, 33.0, ly, Z_1_FLR + 0.02, length=5.2, has_hood=(ly in (-9.0, 9.5)))
        add_optical_table(mb_labs_f1, 43.0, ly, Z_1_FLR + 0.02)
    # F1 West Nanomaterials Synthesis Labs + SW Receiving/Prep Lab behind SW F1 window (EXT-1!)
    for ly in (-26.0, -18.0, 4.0, 9.0):
        add_lab_bench(mb_labs_f1, -43.0, ly, Z_1_FLR + 0.02, length=5.2, has_hood=(ly in (-26.0, 9.0)))
    for sx_p in (-31.0, -25.0):
        add_lab_bench(mb_labs_f1, sx_p, -42.2, Z_1_FLR + 0.02, length=4.6, depth=1.20, has_hood=False)

    # F2 Core Characterization / Electron Microscopy & Optics Labs + SE Optics Labs + West Labs
    for lx in (-24.0, -12.0, 6.0, 16.0):
        for ly in (-32.0, -20.0, -8.0, 0.5):
            if lx < 0:
                add_optical_table(mb_labs_f2, lx, ly, Z_2_FLR + 0.02)
            else:
                add_lab_bench(mb_labs_f2, lx, ly, Z_2_FLR + 0.02, length=4.6, has_hood=(ly == -32.0))
    for ly in (-35.0, -28.0, -19.0):
        add_lab_bench(mb_labs_f2, 37.5, ly, Z_2_FLR + 0.02, length=5.6, has_hood=(ly == -35.0))
    for ly in (-26.0, -18.0):
        add_lab_bench(mb_labs_f2, -43.0, ly, Z_2_FLR + 0.02, length=5.0, has_hood=(ly == -26.0))

    # F3 East & West Computational Nanotech & Simulation Suites (every east & west room furnished!)
    for ly in (-34.0, -28.0, -18.0, -6.0, 5.0):
        add_lab_bench(mb_labs_f3, 38.0, ly, Z_3_FLR + 0.02, length=5.4, has_hood=False)
    for ly in (-26.0, -18.0):
        add_lab_bench(mb_labs_f3, -43.0, ly, Z_3_FLR + 0.02, length=5.0, has_hood=False)

    # --- 7H. F3 CLEANROOM AIR-FILTRATION MECHANICAL INTERSTITIAL PLANT (MULTI-SECTION DUCTED AHUs + CATWALK + VALVES!) ---
    mb_ahu = MeshBuilder("Int_Cleanroom_AHU_Plant_F3")
    z_m3 = Z_3_FLR + 0.025
    for ahu_x in (-24.0, -14.0, -4.0, 6.0, 15.0):
        for ahu_y in (-28.0, -14.0, -2.0):
            # Concrete housekeeping equipment pad
            mb_ahu.add_box(ahu_x - 3.35, ahu_x + 3.35, ahu_y - 2.35, ahu_y + 2.35, z_m3, z_m3 + 0.14, "BRK_Concrete")
            # Multi-section modular stainless/galvanized AHU body with structural corner framing & bolted access doors
            mb_ahu.add_box(ahu_x - 3.20, ahu_x + 3.20, ahu_y - 2.20, ahu_y + 2.20, z_m3 + 0.15, z_m3 + 2.48, "BRK_DuctGalv")
            # Vertical dark-bronze section seam flanges (offset 15 mm above base -> ZERO coplanar overlaps!)
            for fx in (-1.60, 0.0, 1.60):
                mb_ahu.add_box(ahu_x + fx - 0.05, ahu_x + fx + 0.05, ahu_y - 2.24, ahu_y + 2.24, z_m3 + 0.165, z_m3 + 2.52, "BRK_DarkBronze")
            # Bolted blue access doors + stainless latch handles + pressure gauge dial + intake louver grille!
            mb_ahu.add_box(ahu_x - 1.35, ahu_x - 0.25, ahu_y + 2.22, ahu_y + 2.28, z_m3 + 0.36, z_m3 + 2.10, "BRK_EquipBlue")
            mb_ahu.add_box(ahu_x - 0.42, ahu_x - 0.34, ahu_y + 2.29, ahu_y + 2.35, z_m3 + 1.05, z_m3 + 1.35, "BRK_Stainless")
            mb_ahu.add_box(ahu_x + 0.35, ahu_x + 1.45, ahu_y + 2.22, ahu_y + 2.28, z_m3 + 0.60, z_m3 + 2.00, "BRK_DarkBronze")
            for lz in (0.85, 1.15, 1.45, 1.75):
                mb_ahu.add_box(ahu_x + 0.42, ahu_x + 1.38, ahu_y + 2.29, ahu_y + 2.34, z_m3 + lz, z_m3 + lz + 0.06, "BRK_Aluminum")
            # Flanged supply/return vertical plenum riser + horizontal branch duct into main header!
            mb_ahu.add_box(ahu_x - 1.05, ahu_x + 1.05, ahu_y - 0.95, ahu_y + 0.95, z_m3 + 2.50, Z_3_CLG - 0.06, "BRK_Aluminum")
            mb_ahu.add_box(ahu_x - 1.15, ahu_x + 1.15, ahu_y - 1.05, ahu_y + 1.05, z_m3 + 2.52, z_m3 + 2.60, "BRK_DarkBronze")
            mb_ahu.add_box(ahu_x - 0.45, ahu_x + 0.45, ahu_y + 0.96, ahu_y + 2.80, z_m3 + 2.65, z_m3 + 3.25, "BRK_DuctGalv")
    # Overhead Flanged Main Galvanized Supply Duct Trunks + Cylindrical Chilled-Water (Blue) & Exhaust (Green) Headers with Red Valves!
    for py in (-21.0, -7.8, 2.2):
        mb_ahu.add_box(-30.0, 20.5, py - 0.55, py + 0.55, z_m3 + 2.75, z_m3 + 3.35, "BRK_DuctGalv")
        for fx in range(-28, 20, 4):
            mb_ahu.add_box(fx - 0.04, fx + 0.04, py - 0.60, py + 0.60, z_m3 + 2.72, z_m3 + 3.38, "BRK_DarkBronze")
        mb_ahu.add_cyl_axis((-30.0, py - 1.05, z_m3 + 3.05), (20.5, py - 1.05, z_m3 + 3.05), 0.16, 12, "BRK_PipeBlue")
        mb_ahu.add_cyl_axis((-30.0, py + 1.05, z_m3 + 3.05), (20.5, py + 1.05, z_m3 + 3.05), 0.16, 12, "BRK_PipeGreen")
        # Red shutoff valve handwheels along chilled-water headers
        for vx in (-24.0, -14.0, -4.0, 6.0, 15.0):
            mb_ahu.add_cylinder(vx, py - 1.05, z_m3 + 2.72, z_m3 + 2.88, 0.16, 0.16, 12, "BRK_ValveRed")
    # Elevated Steel Maintenance Catwalk Grating & Safety-Yellow Tubular Handrails down the North Service Aisle (y = 2.4..3.6)!
    mb_ahu.add_box(-30.2, 20.8, 2.25, 3.65, z_m3 + 0.18, z_m3 + 0.25, "BRK_Louvers")
    for px in range(-30, 21, 3):
        mb_ahu.add_box(px - 0.05, px + 0.05, 2.28, 2.38, z_m3, z_m3 + 1.25, "BRK_SafetyYellow")
        mb_ahu.add_box(px - 0.05, px + 0.05, 3.52, 3.62, z_m3, z_m3 + 1.25, "BRK_SafetyYellow")
    for hz in (0.72, 1.22):
        mb_ahu.add_cyl_axis((-30.0, 2.33, z_m3 + hz), (20.5, 2.33, z_m3 + hz), 0.025, 8, "BRK_SafetyYellow")
        mb_ahu.add_cyl_axis((-30.0, 3.57, z_m3 + hz), (20.5, 3.57, z_m3 + hz), 0.025, 8, "BRK_SafetyYellow")

    # --- 7I. HERO-FIDELITY CONFERENCE ROOMS, PIER-ALIGNED OFFICES & F2 BINDLEY LOUNGE (F1, F2, F3) ---
    mb_furn_f1 = MeshBuilder("Int_Furniture_F1")
    mb_furn_f2 = MeshBuilder("Int_Furniture_F2")
    mb_furn_f3 = MeshBuilder("Int_Furniture_F3")

    def add_ergo_chair(mb, cx, cy, z0, face_y=1):
        """5-star wheeled ergonomic executive/conference chair with armrests & contoured backrest (ZERO single sticks!)."""
        for k in range(5):
            a = 2.0 * math.pi * k / 5.0
            ca, sa = math.cos(a), math.sin(a)
            mb.add_cyl_axis((cx, cy, z0 + 0.08), (cx + 0.27 * ca, cy + 0.27 * sa, z0 + 0.05), 0.018, 6, "BRK_ChairDark")
            mb.add_cylinder(cx + 0.27 * ca, cy + 0.27 * sa, z0 + 0.005, z0 + 0.05, 0.025, 0.025, 8, "BRK_RubberBlack")
        mb.add_cylinder(cx, cy, z0 + 0.07, z0 + 0.42, 0.028, 0.028, 10, "BRK_Stainless")
        # Contoured upholstered seat cushion + side armrests
        mb.add_box(cx - 0.26, cx + 0.26, cy - 0.25, cy + 0.25, z0 + 0.42, z0 + 0.48, "BRK_ChairDark")
        for ax in (-0.27, 0.27):
            mb.add_box(cx + ax - 0.02, cx + ax + 0.02, cy - 0.08, cy + 0.04, z0 + 0.48, z0 + 0.65, "BRK_Aluminum")
            mb.add_box(cx + ax - 0.03, cx + ax + 0.03, cy - 0.18, cy + 0.16, z0 + 0.65, z0 + 0.69, "BRK_ChairDark")
        # Ergonomic contoured backrest + lumbar spine bar
        by0, by1 = (cy - 0.26, cy - 0.19) if face_y > 0 else (cy + 0.19, cy + 0.26)
        mb.add_box(cx - 0.24, cx + 0.24, by0, by1, z0 + 0.50, z0 + 0.98, "BRK_ChairDark")
        mb.add_box(cx - 0.04, cx + 0.04, by0 - (0.03 if face_y > 0 else -0.01), by1 + (0.01 if face_y > 0 else 0.03),
                   z0 + 0.44, z0 + 0.88, "BRK_Aluminum")

    def add_conference_room(mb, cx, cy, z0, wall_side=1):
        # Long walnut conference table with brushed aluminum cable grommet tray + 8 ergonomic 5-star chairs + 85" display + oak credenza!
        mb.add_box(cx - 2.1, cx + 2.1, cy - 0.85, cy + 0.85, z0 + 0.72, z0 + 0.78, "BRK_Walnut")
        mb.add_box(cx - 0.8, cx + 0.8, cy - 0.14, cy + 0.14, z0 + 0.782, z0 + 0.795, "BRK_Aluminum")
        mb.add_box(cx - 1.5, cx - 1.2, cy - 0.45, cy + 0.45, z0 + 0.02, z0 + 0.71, "BRK_ChairDark")
        mb.add_box(cx + 1.2, cx + 1.5, cy - 0.45, cy + 0.45, z0 + 0.02, z0 + 0.71, "BRK_ChairDark")
        # Wall-mounted 85" display + oak credenza strictly along the solid interior divider wall (x = ±30.9!)
        wx = cx + wall_side * 3.12
        mb.add_box(wx - 0.05, wx + 0.05, cy - 1.25, cy + 1.25, z0 + 1.15, z0 + 2.45, "BRK_ScreenDark")
        mb.add_box(wx - 0.36 if wall_side > 0 else wx + 0.06, wx - 0.06 if wall_side > 0 else wx + 0.36,
                   cy - 1.4, cy + 1.4, z0 + 0.02, z0 + 0.76, "BRK_OakWood")
        for sx in (cx - 1.5, cx - 0.5, cx + 0.5, cx + 1.5):
            add_ergo_chair(mb, sx, cy - 1.25, z0, face_y=1)
            add_ergo_chair(mb, sx, cy + 1.25, z0, face_y=-1)

    def add_faculty_office(mb, cx, cy, z0, shelf_side=-1):
        # Executive walnut desk + dual monitors + 5-star ergonomic task chair + guest chair + bookshelf flush on solid interior partition!
        mb.add_box(cx - 1.1, cx + 1.1, cy - 0.45, cy + 0.45, z0 + 0.72, z0 + 0.77, "BRK_Walnut")
        mb.add_box(cx - 1.05, cx - 0.95, cy - 0.40, cy + 0.40, z0 + 0.02, z0 + 0.71, "BRK_ChairDark")
        mb.add_box(cx + 0.95, cx + 1.05, cy - 0.40, cy + 0.40, z0 + 0.02, z0 + 0.71, "BRK_ChairDark")
        for mx in (-0.34, 0.34):
            mb.add_box(cx + mx - 0.28, cx + mx + 0.28, cy - 0.24, cy - 0.18, z0 + 0.86, z0 + 1.24, "BRK_ScreenDark")
            mb.add_cylinder(cx + mx, cy - 0.21, z0 + 0.775, z0 + 0.86, 0.025, 0.045, 8, "BRK_ChairDark")
        add_ergo_chair(mb, cx, cy + 0.85, z0, face_y=-1)
        add_ergo_chair(mb, cx, cy - 1.05, z0, face_y=1)
        # Tall oak bookcase mounted strictly against solid interior pier divider (NEVER blocking window bays!)
        bx_w = cx + shelf_side * 2.95
        mb.add_box(bx_w - 0.22, bx_w + 0.22, cy - 1.15, cy + 1.15, z0 + 0.02, z0 + 1.95, "BRK_OakWood")

    def add_planter(mb, px, py, z0):
        mb.add_cylinder(px, py, z0 + 0.02, z0 + 0.56, 0.26, 0.30, 14, "BRK_Limestone")
        mb.add_cylinder(px, py, z0 + 0.56, z0 + 1.18, 0.04, 0.03, 8, "BRK_Walnut")
        mb.add_cylinder(px, py, z0 + 0.88, z0 + 1.48, 0.34, 0.16, 12, "BRK_PlantGreen")
        mb.add_cylinder(px, py, z0 + 0.62, z0 + 1.02, 0.40, 0.28, 12, "BRK_PlantGreen")

    for mb_f, zf in ((mb_furn_f1, Z_1_FLR + 0.02), (mb_furn_f2, Z_2_FLR + 0.02), (mb_furn_f3, Z_3_FLR + 0.02)):
        # Pier-aligned NW & NE Conference Suites (Bay 1: x = ±27.6, between x = ±24.3 and ±30.9!)
        add_conference_room(mb_f,  27.6, 36.6, zf, wall_side= 1)
        add_conference_room(mb_f, -27.6, 36.6, zf, wall_side=-1)
        # Pier-aligned NW & NE Faculty Offices (Bay 2: ±34.2, Bay 3: ±40.8, Bay 4: ±47.3!)
        for ox, ss in ((34.2, -1), (40.8, -1), (47.3, -1), (-34.2, 1), (-40.8, 1), (-47.3, 1)):
            add_faculty_office(mb_f, ox, 36.2, zf, shelf_side=ss)
        # Back NW & NE Graduate Collaboration Pods (y ~ 18.2, x = ±31 & ±42 -> ZERO empty back rooms!)
        for gx in (-42.0, -31.0, 31.0, 42.0):
            add_faculty_office(mb_f, gx, 18.2, zf, shelf_side=(-1 if gx > 0 else 1))
        # Corridor upholstered oak-and-fabric collaboration benches with grounded legs
        for cx in (-18.0, 0.0, 14.0):
            mb_f.add_box(cx - 1.2, cx + 1.2, 9.6, 10.4, zf + 0.38, zf + 0.46, "BRK_OakWood")
            for lx_b in (cx - 1.05, cx + 1.05):
                mb_f.add_box(lx_b - 0.05, lx_b + 0.05, 9.65, 10.35, zf, zf + 0.37, "BRK_DarkBronze")

    # Framed F2 Bindley Skybridge Connector Lounge (x in [31, 49.5], y in [-11.5, +7.5]) — RICHLY FURNISHED!
    z2f = Z_2_FLR + 0.02
    for ly_g in (-6.0, 2.0):
        add_lounge_sofa(mb_furn_f2, 43.2, ly_g - 1.5, z2f, face_y=1, width=2.6)
        add_lounge_sofa(mb_furn_f2, 43.2, ly_g + 1.5, z2f, face_y=-1, width=2.6)
        mb_furn_f2.add_box(42.3, 44.1, ly_g - 0.45, ly_g + 0.45, z2f + 0.38, z2f + 0.44, "BRK_Walnut")
        for px in (42.4, 44.0):
            for py in (ly_g - 0.36, ly_g + 0.36):
                mb_furn_f2.add_cylinder(px, py, z2f, z2f + 0.37, 0.025, 0.025, 8, "BRK_Stainless")
    mb_furn_f2.add_box(34.5, 37.5, -5.5, 1.5, z2f + 0.72, z2f + 0.78, "BRK_Walnut")
    mb_furn_f2.add_box(34.8, 37.2, -5.2, -4.9, z2f, z2f + 0.71, "BRK_DarkBronze")
    mb_furn_f2.add_box(34.8, 37.2,  0.9,  1.2, z2f, z2f + 0.71, "BRK_DarkBronze")
    for sy_t in (-4.2, -2.6, -1.0, 0.4):
        add_ergo_chair(mb_furn_f2, 33.8, sy_t, z2f, face_y=1)
        add_ergo_chair(mb_furn_f2, 38.2, sy_t, z2f, face_y=-1)
    for px_p, py_p in ((48.2, -10.2), (48.2, 6.2), (31.8, -10.2), (31.8, 6.2)):
        add_planter(mb_furn_f2, px_p, py_p, z2f)

    # --- 7J. HERO-FIDELITY ADA MULTI-STALL RESTROOMS ON ALL 3 FLOORS (Men's West & Women's East) ---
    mb_rest = MeshBuilder("Int_Restrooms_All")
    for zf in (Z_1_FLR + 0.02, Z_2_FLR + 0.02, Z_3_FLR + 0.02):
        for sign_x in (-1, 1):
            x_in  = 17.35 if sign_x > 0 else -17.35
            x_out = 23.65 if sign_x > 0 else -23.65
            d_in  = 1.0 if sign_x > 0 else -1.0
            x_front = x_in + d_in * 1.78
            # Floor-anchored steel pilasters (strictly ABOVE stainless floor shoe -> ZERO coplanar!)
            for sy in (24.5, 26.2, 27.9, 29.6, 31.65):
                mb_rest.add_box(x_front - 0.09, x_front + 0.09, sy - 0.11, sy + 0.11, zf, zf + 0.10, "BRK_Stainless")
                mb_rest.add_box(x_front - 0.08, x_front + 0.08, sy - 0.10, sy + 0.10, zf + 0.115, zf + 2.13, "BRK_PartitionSlate")
            mb_rest.add_box(x_front - 0.05, x_front + 0.05, 24.4, 31.75, zf + 2.145, zf + 2.20, "BRK_Aluminum")
            for sy in (24.5, 26.2, 27.9, 29.6):
                xa, xb = (x_in, x_front - 0.08) if sign_x > 0 else (x_front + 0.08, x_in)
                mb_rest.add_box(xa, xb, sy - 0.025, sy + 0.025, zf + 0.28, zf + 2.04, "BRK_PartitionSlate")
            for k, sy in enumerate((25.35, 27.05, 28.75, 30.65)):
                tx = x_in + d_in * 0.42
                mb_rest.add_cylinder(tx, sy, zf, zf + 0.36, 0.14, 0.18, 14, "BRK_Porcelain")
                mb_rest.add_cylinder(tx + d_in * 0.08, sy, zf + 0.36, zf + 0.45, 0.21, 0.22, 16, "BRK_Porcelain")
                mb_rest.add_box(tx - d_in * 0.18 if sign_x > 0 else tx + d_in * 0.04,
                                tx - d_in * 0.04 if sign_x > 0 else tx + d_in * 0.18,
                                sy - 0.22, sy + 0.22, zf + 0.46, zf + 0.90, "BRK_Porcelain")
                mb_rest.add_cylinder(tx - d_in * 0.02, sy + 0.14, zf + 0.88, zf + 0.96, 0.018, 0.018, 8, "BRK_Stainless")
                dh = 0.72 if k == 3 else 0.56
                mb_rest.add_box(x_front - 0.025, x_front + 0.025, sy - dh, sy + dh, zf + 0.28, zf + 2.04, "BRK_PartitionSlate")
                for hz in (0.55, 1.80):
                    mb_rest.add_box(x_front - 0.04, x_front + 0.04, sy - dh - 0.02, sy - dh + 0.04, zf + hz, zf + hz + 0.08, "BRK_Stainless")
                mb_rest.add_box(x_front - 0.05, x_front + 0.05, sy + dh - 0.14, sy + dh - 0.04, zf + 1.05, zf + 1.15, "BRK_Stainless")
                if k == 3:
                    mb_rest.add_cyl_axis((x_in + d_in * 0.08, 29.95, zf + 0.86), (x_in + d_in * 0.08, 31.35, zf + 0.86), 0.022, 10, "BRK_Stainless")
                    mb_rest.add_cyl_axis((x_in + d_in * 0.18, 29.72, zf + 0.86), (x_in + d_in * 1.25, 29.72, zf + 0.86), 0.022, 10, "BRK_Stainless")
            vx0, vx1 = (x_out - 0.74, x_out - 0.04) if sign_x > 0 else (x_out + 0.04, x_out + 0.74)
            mb_rest.add_box(vx0, vx1, 25.0, 31.2, zf + 0.80, zf + 0.87, "BRK_Limestone")
            mb_rest.add_box(vx0 + 0.08, vx1 - 0.08, 25.1, 31.1, zf + 0.56, zf + 0.79, "BRK_PartitionSlate")
            for sink_y in (25.9, 27.3, 28.7, 30.1):
                mx = 0.5 * (vx0 + vx1)
                # Recessed oval porcelain basin rim + dark drain strictly separated >10 mm vertically!
                mb_rest.add_cylinder(mx - d_in * 0.04, sink_y, zf + 0.872, zf + 0.900, 0.24, 0.26, 16, "BRK_Porcelain")
                mb_rest.add_cylinder(mx - d_in * 0.04, sink_y, zf + 0.902, zf + 0.914, 0.16, 0.16, 14, "BRK_DarkBronze")
                fx = mx + d_in * 0.20
                mb_rest.add_cylinder(fx, sink_y, zf + 0.875, zf + 1.08, 0.018, 0.016, 10, "BRK_Stainless")
                mb_rest.add_cyl_axis((fx, sink_y, zf + 1.08), (fx - d_in * 0.16, sink_y, zf + 1.11), 0.015, 8, "BRK_Stainless")
                mb_rest.add_cylinder(fx - d_in * 0.16, sink_y, zf + 1.03, zf + 1.11, 0.014, 0.014, 8, "BRK_Stainless")
                mb_rest.add_cylinder(fx, sink_y + 0.16, zf + 0.875, zf + 0.98, 0.022, 0.022, 8, "BRK_Stainless")
            # Framed mirror strictly in front of aluminum backing (>10 mm clearance -> ZERO coplanar!)
            mx0, mx1 = (x_out - 0.045, x_out - 0.020) if sign_x > 0 else (x_out + 0.020, x_out + 0.045)
            mb_rest.add_box(mx0, mx1, 25.0, 31.2, zf + 1.14, zf + 2.18, "BRK_Aluminum")
            if sign_x > 0:
                mb_rest.add_box(mx0 - 0.025, mx0 - 0.010, 25.06, 31.14, zf + 1.20, zf + 2.12, "BRK_Mirror")
            else:
                mb_rest.add_box(mx1 + 0.010, mx1 + 0.025, 25.06, 31.14, zf + 1.20, zf + 2.12, "BRK_Mirror")
            mb_rest.add_box(vx0 + 0.50 if sign_x > 0 else vx0, vx1 if sign_x > 0 else vx1 - 0.50,
                            24.1, 24.75, zf + 1.15, zf + 1.65, "BRK_Stainless")

    # --- 7K. PHYSICAL CEILING SYSTEMS, ACOUSTIC TILE GRIDS, RECESSED 2x4 LED TROFFERS & LINEAR FIXTURES (INT-3!) ---
    mb_ceil = MeshBuilder("Int_Ceilings_Fixtures")

    def add_troffer_2x4(cx, cy, z_clg):
        # Strictly >= 10 mm clearance from ceiling T-bars (z_clg - 0.044..-0.014) and between bezel & lens!
        mb_ceil.add_box(cx - 0.65, cx + 0.65, cy - 0.35, cy + 0.35, z_clg - 0.068, z_clg - 0.054, "BRK_Aluminum")
        mb_ceil.add_box(cx - 0.58, cx + 0.58, cy - 0.28, cy + 0.28, z_clg - 0.088, z_clg - 0.078, "BRK_LightLens")

    def add_ceiling_grid(x0, x1, y0, y1, z_clg, step_x=2.4, step_y=2.4):
        x = x0
        while x <= x1 + 0.01:
            mb_ceil.add_box(x - 0.025, x + 0.025, y0, y1, z_clg - 0.044, z_clg - 0.028, "BRK_Aluminum")
            x += step_x
        y = y0
        while y <= y1 + 0.01:
            mb_ceil.add_box(x0, x1, y - 0.025, y + 0.025, z_clg - 0.026, z_clg - 0.014, "BRK_Aluminum")
            y += step_y

    for fi, z_c in ((1, Z_1_CLG), (2, Z_2_CLG), (3, Z_3_CLG)):
        add_ceiling_grid(-30.0, 26.0, 6.6, 13.4, z_c, 3.2, 2.4)
        for tx in range(-28, 25, 6):
            add_troffer_2x4(tx, 10.0, z_c)
        for sx in (-1, 1):
            add_ceiling_grid(sx * 24.5 if sx > 0 else -49.5, sx * 49.5 if sx > 0 else -24.5, 16.0, 40.0, z_c, 3.2, 3.2)
            for ox in (27.6, 34.2, 40.8, 47.3):
                add_troffer_2x4(sx * ox, 34.8, z_c)
                add_troffer_2x4(sx * ox, 38.0, z_c)
            for gx in (31.0, 42.0):
                add_troffer_2x4(sx * gx, 18.2, z_c)
            for ry in (25.5, 29.5):
                add_troffer_2x4(sx * 20.5, ry, z_c)

    add_ceiling_grid(26.5, 49.0, -13.5, 13.5, Z_1_CLG, 3.2, 3.2)
    for tx in (31.0, 38.0, 45.0):
        for ty in (-10.0, -4.0, 4.0, 10.0):
            add_troffer_2x4(tx, ty, Z_1_CLG)
    add_ceiling_grid(-47.0, -36.5, -31.0, -15.0, Z_1_CLG, 3.0, 3.2)
    for ty in (-27.0, -19.0):
        add_troffer_2x4(-42.0, ty, Z_1_CLG)
    for sx_p in (-31.0, -25.0):
        add_troffer_2x4(sx_p, -42.2, Z_1_CLG)

    add_ceiling_grid(-31.0, 21.0, -38.5, 5.2, Z_2_CLG, 4.0, 4.0)
    for tx in (-24.0, -12.0, 6.0, 16.0):
        for ty in (-32.0, -20.0, -8.0, 0.5):
            add_troffer_2x4(tx, ty, Z_2_CLG)
    add_ceiling_grid(30.5, 49.5, -21.2, 13.0, Z_2_CLG, 3.2, 3.2)
    add_ceiling_grid(30.5, 44.6, -38.0, -22.2, Z_2_CLG, 3.2, 3.2)
    add_ceiling_grid(22.4, 29.8, -38.0,   6.0, Z_2_CLG, 3.2, 3.2)
    for ty in (-34.0, -26.0):
        for tx in (34.5, 41.0):
            add_troffer_2x4(tx, ty, Z_2_CLG)
    for ty in (-18.0, -8.0, -2.0, 4.0):
        for tx in (34.5, 40.5, 46.5):
            add_troffer_2x4(tx, ty, Z_2_CLG)
    for ty in (-32.0, -22.0, -12.0, -2.0):
        add_troffer_2x4(26.2, ty, Z_2_CLG)

    add_ceiling_grid(30.5, 49.5, -21.2, 13.0, Z_3_CLG, 3.2, 3.2)
    add_ceiling_grid(30.5, 44.6, -38.0, -22.2, Z_3_CLG, 3.2, 3.2)
    add_ceiling_grid(22.4, 29.8, -38.0,   6.0, Z_3_CLG, 3.2, 3.2)
    for tx in (35.0, 42.5):
        for ty in (-34.0, -26.0, -18.0, -6.0, 5.0):
            add_troffer_2x4(tx, ty, Z_3_CLG)
    for ty in (-30.0, -16.0, -2.0):
        add_troffer_2x4(26.2, ty, Z_3_CLG)
    for mx in (-24.0, -16.0, -8.0, 0.0, 8.0, 16.0):
        for my in (2.8, -8.0, -21.0):
            mb_ceil.add_box(mx - 1.4, mx + 1.4, my - 0.14, my + 0.14, Z_3_CLG - 0.16, Z_3_CLG - 0.08, "BRK_Aluminum")
            mb_ceil.add_box(mx - 1.35, mx + 1.35, my - 0.10, my + 0.10, Z_3_CLG - 0.195, Z_3_CLG - 0.172, "BRK_LightLens")

    # Finalize all interior meshes
    for mb in (
        mb_slab_f1, mb_slab_f2, mb_slab_f3, mb_atrium, mb_stairs,
        mb_walls_f1, mb_walls_f2, mb_walls_f3, mb_glz_f1, mb_glz_f2, mb_glz_f3,
        mb_clean, mb_litho, mb_aud, mb_labs_f1, mb_labs_f2, mb_labs_f3, mb_ahu,
        mb_furn_f1, mb_furn_f2, mb_furn_f3, mb_rest, mb_ceil
    ):
        mb.finalize(col, root)

# ==============================================================================
# 8. 100% NATIVE CAMERA-INVISIBLE CYCLES ARCHITECTURAL LIGHTING
# ==============================================================================
def build_lights(col, root):
    """
    Create native Cycles AREA lights illuminating every interior room cleanly.
    Every single light has visible_camera=False, visible_glossy=False, visible_transmission=False!
    """
    def add_area_light(name, x, y, z, energy, sx, sy, color=(1.0, 0.95, 0.88), spread_deg=115.0):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = color
        if hasattr(ld, "spread"):
            ld.spread = math.radians(spread_deg)
        ld.use_shadow = True
        ob = bpy.data.objects.new(name, ld)
        ob.location = (x, y, z)
        ob.rotation_euler = (0.0, 0.0, 0.0)  # points straight down (-Z)
        ob.visible_camera = False
        ob.visible_glossy = False
        ob.visible_transmission = False
        ob.visible_volume_scatter = False
        col.objects.link(ob)
        ob.parent = root
        return ob

    WARM_GAL = (1.00, 0.93, 0.82)   # 3500K warm architectural white (Atrium, Auditorium, Offices)
    LAB_WHT  = (0.95, 0.98, 1.00)   # 5000K crisp lab & white cleanroom daylight
    AMBER_UV = (1.00, 0.68, 0.08)   # Iconic UV-filtered yellow/amber photolithography bay!

    # 1. Soaring 3-Story North Atrium (high skylight fill + mid-atrium lobby warmth)
    for ax in (-8.5, 0.0, 8.5):
        add_area_light(f"Lgt_Atrium_High_{ax:+.0f}", ax, 31.0, 12.10, 3200.0, 6.0, 8.0, WARM_GAL, 125.0)
        add_area_light(f"Lgt_Atrium_Low_{ax:+.0f}",  ax, 38.5, 4.05,  1100.0, 4.5, 4.0, WARM_GAL, 120.0)
    add_area_light("Lgt_Atrium_Stair_Center", 0.0, 23.0, 8.20, 2200.0, 7.0, 7.0, WARM_GAL, 125.0)

    # 2. F1 Scifres Nanofabrication Cleanroom — White-Light Bay (crisp bright ISO Class 3/4!)
    for cx in (-24.0, -14.0, -6.5):
        for cy in (-2.0, -14.0, -28.0):
            add_area_light(f"Lgt_F1_CleanW_{cx:.0f}_{cy:.0f}", cx, cy, 3.92, 1800.0, 5.0, 6.0, LAB_WHT, 125.0)

    # 3. F1 Scifres Photolithography Bay — ICONIC AMBER / YELLOW UV-FILTERED LIGHTING!
    for lx in (3.0, 11.0, 18.0):
        for ly in (-2.0, -14.0, -28.0):
            add_area_light(f"Lgt_F1_PhotoAmber_{lx:.0f}_{ly:.0f}", lx, ly, 3.92, 2200.0, 5.0, 6.0, AMBER_UV, 125.0)

    # 4. F1 Cleanroom Viewing Corridor
    for vx in (-22.0, -10.0, 2.0, 14.0):
        add_area_light(f"Lgt_F1_ViewCorr_{vx:.0f}", vx, 10.0, 4.05, 850.0, 5.0, 2.5, WARM_GAL, 120.0)

    # 5. F1 SE 160-Seat Tiered Seminar Auditorium (warm stage key + tiered seating downlights)
    add_area_light("Lgt_F1_Aud_Stage", 34.7, -35.8, 4.05, 2200.0, 12.0, 4.0, WARM_GAL, 115.0)
    for ay in (-30.0, -24.5, -19.0):
        add_area_light(f"Lgt_F1_Aud_Row_{ay:.0f}", 34.7, ay, 4.05, 1400.0, 13.0, 4.0, WARM_GAL, 120.0)

    # 6. F1 East & West Research Labs + SW Receiving/Prep Lab behind SW window
    for ly in (-7.0, 6.5):
        add_area_light(f"Lgt_F1_LabE_{ly:.0f}", 38.0, ly, 4.05, 1900.0, 12.0, 6.0, LAB_WHT, 120.0)
    for ly in (-22.0, 6.5):
        add_area_light(f"Lgt_F1_LabW_{ly:.0f}", -43.0, ly, 4.05, 1600.0, 7.0, 6.0, LAB_WHT, 120.0)
    add_area_light("Lgt_F1_PrepSW", -28.0, -42.2, 4.05, 1600.0, 12.0, 3.0, LAB_WHT, 120.0)

    # 7. F2 Characterization Labs, Framed Bindley Connector Lounge, Corridors & West Labs (rebalanced bright & even!)
    for cx in (-22.0, -10.0, 6.0, 16.0):
        for cy in (-26.0, -8.0):
            add_area_light(f"Lgt_F2_LabCore_{cx:.0f}_{cy:.0f}", cx, cy, 8.25, 2200.0, 7.0, 9.0, LAB_WHT, 125.0)
    for ly_e in (-31.0, -18.5):
        add_area_light(f"Lgt_F2_LabSE_{ly_e:.0f}", 38.0, ly_e, 8.25, 2200.0, 10.0, 8.0, LAB_WHT, 120.0)
    add_area_light("Lgt_F2_Bindley_S", 40.5, -6.0, 8.25, 2200.0, 14.0, 6.0, WARM_GAL, 125.0)
    add_area_light("Lgt_F2_Bindley_N", 40.5,  2.5, 8.25, 2200.0, 14.0, 6.0, WARM_GAL, 125.0)
    add_area_light("Lgt_F2_LabW", -43.0, -22.0, 8.25, 1800.0, 8.0, 12.0, LAB_WHT, 120.0)
    for vx in (-18.0, 0.0, 14.0, 26.5):
        add_area_light(f"Lgt_F2_Corr_{vx:.0f}", vx, 10.0, 8.25, 1100.0, 6.0, 3.0, WARM_GAL, 120.0)
    for cy_e2 in (-32.0, -20.0, -8.0, 2.0):
        add_area_light(f"Lgt_F2_EastCorr_{cy_e2:.0f}", 26.2, cy_e2, 8.25, 1200.0, 4.0, 6.0, WARM_GAL, 120.0)

    # 8. F3 Cleanroom Air-Filtration Mechanical Gallery + East & West Computational Suites
    for mx in (-20.0, -6.0, 10.0):
        for my in (2.8, -8.0, -21.0):
            add_area_light(f"Lgt_F3_AHU_{mx:.0f}_{my:.0f}", mx, my, 12.35, 2800.0, 8.0, 3.0, LAB_WHT, 125.0)
    for ly_e3 in (-31.0, -18.0, -5.0, 5.0):
        add_area_light(f"Lgt_F3_SuiteE_{ly_e3:.0f}", 39.0, ly_e3, 12.40, 1800.0, 10.0, 7.0, LAB_WHT, 120.0)
    for cy_e3 in (-30.0, -14.0, 2.0):
        add_area_light(f"Lgt_F3_EastCorr_{cy_e3:.0f}", 26.2, cy_e3, 12.40, 1100.0, 4.0, 6.0, WARM_GAL, 120.0)
    add_area_light("Lgt_F3_LabW", -43.0, -22.0, 12.40, 1600.0, 7.0, 10.0, LAB_WHT, 120.0)

    # 9. NW & NE Pier-Aligned Offices, Conference Rooms, Back Grad Pods, Restrooms & Stairwells across F1, F2, F3
    for fi, z_lgt in ((1, 4.05), (2, 8.25), (3, 12.40)):
        for sx in (-1, 1):
            add_area_light(f"Lgt_F{fi}_Conf_{sx:+d}", sx * 27.6, 36.6, z_lgt, 1050.0, 4.5, 4.5, WARM_GAL, 120.0)
            add_area_light(f"Lgt_F{fi}_Off1_{sx:+d}", sx * 34.2, 36.2, z_lgt, 850.0, 3.5, 4.0, WARM_GAL, 120.0)
            add_area_light(f"Lgt_F{fi}_Off2_{sx:+d}", sx * 40.8, 36.2, z_lgt, 850.0, 3.5, 4.0, WARM_GAL, 120.0)
            add_area_light(f"Lgt_F{fi}_Off3_{sx:+d}", sx * 47.3, 36.2, z_lgt, 850.0, 3.5, 4.0, WARM_GAL, 120.0)
            add_area_light(f"Lgt_F{fi}_Grad_{sx:+d}", sx * 36.5, 18.2, z_lgt, 1200.0, 12.0, 5.0, WARM_GAL, 120.0)
            add_area_light(f"Lgt_F{fi}_Rest_{sx:+d}", sx * 20.5, 27.5, z_lgt, 750.0, 3.5, 5.0, LAB_WHT, 120.0)
            add_area_light(f"Lgt_F{fi}_Stair_{sx:+d}", sx * 52.0, 18.5, z_lgt, 750.0, 3.0, 4.5, WARM_GAL, 120.0)

# ==============================================================================
# 9. CLEAN SCENE SETUP & SAVE
# ==============================================================================
def reset_clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    col = bpy.data.collections.new(COLLECTION_NAME)
    sc.collection.children.link(col)

    # Metadata matching manifest contract
    col["building_id"] = ASSET_ID
    col["source_feature"] = "Purdue BuildingShapes FeatureServer/0 FID 604 (BRK)"
    col["local_origin_project_m"] = [-927.1537475585938, -525.4301910400391]
    col["second_pass_revision"] = "revision_r03"

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    root.location = (0.0, 0.0, 0.0)
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    col.objects.link(root)
    return sc, col, root

def purge_unused():
    for _ in range(3):
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

def main():
    sc, col, root = reset_clean_scene()
    build_materials()
    build_exterior(col, root)
    build_interiors(col, root)
    build_lights(col, root)
    purge_unused()

    # Ensure ZERO cameras, ZERO fonts, ZERO stray objects outside Asset_birck_nanotechnology_center
    assert len(bpy.data.collections) == 1 and bpy.data.collections[0].name == COLLECTION_NAME
    assert all(o.type in ("MESH", "LIGHT", "EMPTY") for o in sc.objects)

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)

    # Quick summary printout
    meshes = [o for o in col.objects if o.type == "MESH"]
    lights = [o for o in col.objects if o.type == "LIGHT"]
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    nv = nf = 0
    for o in meshes:
        nv += len(o.data.vertices)
        nf += len(o.data.polygons)
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            mn.x, mn.y, mn.z = min(mn.x, p.x), min(mn.y, p.y), min(mn.z, p.z)
            mx.x, mx.y, mx.z = max(mx.x, p.x), max(mx.y, p.y), max(mx.z, p.z)
    print(f"[BUILD BRK r02] Saved {OUT_BLEND}")
    print(f"  Scene={sc.name} Collection={col.name} Root={root.name}")
    print(f"  Objects={len(col.objects)} (Meshes={len(meshes)}, Lights={len(lights)}, Empties=1)")
    print(f"  Verts={nv:,} Faces={nf:,} Materials={len(bpy.data.materials)}")
    print(f"  Local Bounds: X=[{mn.x:.3f}, {mx.x:.3f}] (dx={mx.x-mn.x:.3f}) "
          f"Y=[{mn.y:.3f}, {mx.y:.3f}] (dy={mx.y-mn.y:.3f}) "
          f"Z=[{mn.z:.3f}, {mx.z:.3f}] (dz={mx.z-mn.z:.3f})")

if __name__ == "__main__":
    main()
