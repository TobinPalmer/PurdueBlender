"""
Virginia C. Meredith Residence Hall (MRDH, 201 N. Martin Jischke Dr, West Lafayette, IN)
Second-Pass Builder — Revision r01
Asset ID: massing_meredith_hall_4bb4188 (Purdue ArcGIS FID 253, Rank 164)

Contract:
- Campus World Coordinates (kind=massing), exact 20-vertex GIS FID 253 X-plan footprint
- Exact Scene:      Building_massing_meredith_hall_4bb4188
- Exact Collection: Asset_massing_meredith_hall_4bb4188 (sole collection)
- Exact Root Empty: AssetRoot_massing_meredith_hall_4bb4188
- ZERO cameras, ZERO stray objects, ZERO exterior sun/ground planes,
  ZERO external fonts/images/libraries (100% pure procedural PBR materials + 3D mesh signage)
- 100% Native Invisible Cycles AREA lights paired beneath physical ceiling fixtures
- 0 same-facing diff-material SAT coplanar overlaps (4mm & 6mm), 0 blocked exterior glazing
"""
from __future__ import annotations

import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon

# ==============================================================================
# 1. EXACT ASSET CONTRACT & AUTHORITATIVE PURDUE GIS FID 253 FOOTPRINT
# ==============================================================================
ASSET_ID = "massing_meredith_hall_4bb4188"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")

# Exact 20-vertex Purdue GIS FID 253 CCW ring extracted from baseline.blend (campus meters)
# v00..v03 form the 12.48 m x 2.90 m projecting West Main Entrance Porch Pavilion
# v19..v04..v18 form the 16-vertex symmetrical 4-story X-plan main building envelope
GIS_RING20_CCW = [
    Vector((-834.31567, -114.87198, 0.0)),  # v00 West porch N root
    Vector((-837.21332, -114.88099, 0.0)),  # v01 West porch NW corner
    Vector((-837.18408, -127.35967, 0.0)),  # v02 West porch SW corner
    Vector((-834.34766, -127.34207, 0.0)),  # v03 West porch S root
    Vector((-834.38293, -129.86107, 0.0)),  # v04 Core W-SW corner
    Vector((-866.21100, -162.04561, 0.0)),  # v05 SW wing W tip
    Vector((-856.84528, -171.38948, 0.0)),  # v06 SW wing S tip
    Vector((-829.22229, -143.21469, 0.0)),  # v07 Core S-SW corner
    Vector((-804.25708, -142.81796, 0.0)),  # v08 Core S-SE corner
    Vector((-775.45959, -170.92126, 0.0)),  # v09 SE wing S tip
    Vector((-766.27618, -161.51955, 0.0)),  # v10 SE wing E tip
    Vector((-794.62274, -133.35608, 0.0)),  # v11 Core E-SE corner
    Vector((-794.78802, -108.57226, 0.0)),  # v12 Core E-NE corner
    Vector((-766.47516,  -79.88078, 0.0)),  # v13 NE wing E tip
    Vector((-775.79224,  -70.58564, 0.0)),  # v14 NE wing N tip
    Vector((-804.57104,  -99.18790, 0.0)),  # v15 Core N-NE corner
    Vector((-828.55206,  -99.40050, 0.0)),  # v16 Core N-NW corner
    Vector((-857.38629,  -71.10228, 0.0)),  # v17 NW wing N tip
    Vector((-866.72211,  -80.58307, 0.0)),  # v18 NW wing W tip
    Vector((-834.31158, -112.62321, 0.0)),  # v19 Core W-NW corner
]

# 16-vertex main 4-story X-body (CCW): edge 0 is West core wall (v19 -> v04)
RING16 = [GIS_RING20_CCW[19]] + GIS_RING20_CCW[4:19]

# West porch 4-vertex footprint (CCW): v00 -> v01 -> v02 -> v03
PORCH_RING4 = [GIS_RING20_CCW[0], GIS_RING20_CCW[1], GIS_RING20_CCW[2], GIS_RING20_CCW[3]]

# Exact Vertical Datums (meters, campus Z=0 grade)
Z_BASE = -0.20          # Foundation skirt below grade
Z_GRADE = 0.00
FLOOR_SPECS = [
    # (idx, name, z_flr, z_clg, z_band_bot, z_band_top)
    (1, "F1",  0.22,  3.62,  3.64,  3.92),  # Ground Floor (Level G): 3.40 m clear
    (2, "F2",  3.94,  7.04,  7.08,  7.28),  # Floor 2 (Level 1): 3.10 m clear
    (3, "F3",  7.36, 10.46, 10.50, 10.70),  # Floor 3 (Level 2): 3.10 m clear
    (4, "F4", 10.78, 13.88, 14.02, 14.30),  # Floor 4 (Level 3): 3.10 m clear
]
Z_PLINTH_TOP = 0.42     # Ground Indiana limestone water table top
Z_ROOF_DECK = 14.30     # Main flat EPDM roof deck
Z_PARAPET_BRICK = 15.14 # Brick parapet top
Z_PARAPET_TOP = 15.30   # Indiana limestone parapet coping top
Z_PENTHOUSE_TOP = 16.72 # Central elevator/stair penthouse coping top

WALL_BRICK_T = 0.26     # Outer brick masonry skin thickness
WALL_PLAST_T = 0.10     # Inner plaster lining thickness
WALL_T = WALL_BRICK_T + WALL_PLAST_T  # 0.36 m total exterior wall thickness
INT_WALL_T = 0.14       # Interior partition thickness


def offset_ring_inward(ring: list[Vector], dist: float) -> list[Vector]:
    n = len(ring)
    out = []
    for i in range(n):
        d1 = (ring[i] - ring[(i - 1) % n]).normalized()
        d2 = (ring[(i + 1) % n] - ring[i]).normalized()
        n1 = Vector((-d1.y, d1.x, 0.0))
        n2 = Vector((-d2.y, d2.x, 0.0))
        bis = n1 + n2
        denom = bis.dot(n1)
        if abs(denom) < 1e-6:
            out.append(ring[i] + n1 * dist)
        else:
            out.append(ring[i] + bis * (dist / denom))
    return out


MID16 = offset_ring_inward(RING16, WALL_BRICK_T)
INNER16 = offset_ring_inward(RING16, WALL_T)
SLAB16 = offset_ring_inward(RING16, WALL_T + 0.008)  # 8 mm inset inside plaster -> 0 SAT edge overlap

# ==============================================================================
# 2. 100% PURE PROCEDURAL PBR MATERIAL LIBRARY (ZERO EXTERNAL/PACKED IMAGES)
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

    # 1. Mid-Century Purdue Variegated Red-Brown Brick (AgX neutral daylight calibrated for both direct & oblique sun)
    m, nt, bsdf = _new_mat("MRDH_Brick", (0.082, 0.021, 0.012), rough=0.88, spec=0.25)
    _, mp = _uv_map(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.offset_frequency = 2
    br.inputs["Scale"].default_value = 3.6
    br.inputs["Mortar Size"].default_value = 0.018
    br.inputs["Mortar Smooth"].default_value = 0.15
    br.inputs["Bias"].default_value = -0.08
    br.inputs["Brick Width"].default_value = 0.72
    br.inputs["Row Height"].default_value = 0.23
    br.inputs["Color1"].default_value = (0.048, 0.012, 0.008, 1.0)
    br.inputs["Color2"].default_value = (0.106, 0.027, 0.015, 1.0)
    br.inputs["Mortar"].default_value = (0.185, 0.170, 0.150, 1.0)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 1.6
    ns.inputs["Detail"].default_value = 5.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.22
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(br.outputs["Color"], mix.inputs[6])
    nt.links.new(ns.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.14
    bp.inputs["Distance"].default_value = 0.008
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 2. Warm Buff Indiana Limestone (plinth, stringcourses, sills, coping, porch piers, hearth)
    m, nt, bsdf = _new_mat("MRDH_Limestone", (0.42, 0.38, 0.31), rough=0.80, spec=0.28)
    _, mp = _uv_map(nt)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.8
    ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.35, 0.31, 0.25, 1.0)
    cr.color_ramp.elements[1].color = (0.49, 0.44, 0.36, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.09
    bp.inputs["Distance"].default_value = 0.006
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])

    # 3. Exterior Window Frames & Trim (Mid-Century Warm Off-White Painted Aluminum/Steel)
    _new_mat("MRDH_WindowFrame", (0.72, 0.70, 0.64), rough=0.38, metal=0.18, spec=0.45)
    # 4. Dark Anodized Architectural Bronze (Storefront, canopy fascia, 3D signage, stair rails)
    _new_mat("MRDH_DarkBronze", (0.045, 0.038, 0.032), rough=0.32, metal=0.82, spec=0.55)
    # 5. Architectural Concrete (Porch slab, steps, wing stoops, stair treads)
    m, nt, bsdf = _new_mat("MRDH_Concrete", (0.36, 0.35, 0.33), rough=0.86, spec=0.25)
    _, mp = _uv_map(nt)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 6.0
    ns.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.31, 0.30, 0.28, 1.0)
    cr.color_ramp.elements[1].color = (0.41, 0.40, 0.37, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # 6. Flat Roof EPDM / Built-Up Aggregate Membrane
    m, nt, bsdf = _new_mat("MRDH_RoofEPDM", (0.068, 0.072, 0.078), rough=0.92, spec=0.20)
    _, mp = _uv_map(nt)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.0
    ns.inputs["Detail"].default_value = 7.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.052, 0.056, 0.060, 1.0)
    cr.color_ramp.elements[1].color = (0.092, 0.096, 0.102, 1.0)
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # 7. Rooftop Mechanical Metal / Louvers
    _new_mat("MRDH_MetalVent", (0.32, 0.34, 0.36), rough=0.45, metal=0.78, spec=0.50)

    # 8. Clear Architectural Glazing (100% shadow-transparent so daylight pours into interiors!)
    m, nt, bsdf = _new_mat("MRDH_Glass", (0.88, 0.94, 0.97), rough=0.04, spec=0.65)
    lp = nt.nodes.new("ShaderNodeLightPath")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.95, 0.98, 0.99, 1.0)
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.86, 0.92, 0.98, 1.0)
    gloss.inputs["Roughness"].default_value = 0.03
    fres = nt.nodes.new("ShaderNodeFresnel")
    fres.inputs["IOR"].default_value = 1.48
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.30
    mix_g = nt.nodes.new("ShaderNodeMixShader")
    mix_s = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fres.outputs["Fac"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], mix_g.inputs["Fac"])
    nt.links.new(trans.outputs["BSDF"], mix_g.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix_g.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_s.inputs["Fac"])
    nt.links.new(mix_g.outputs["Shader"], mix_s.inputs[1])
    nt.links.new(trans.outputs["BSDF"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], nt.nodes["Material Output"].inputs["Surface"])

    # 9. Interior Walls & Ceilings
    _new_mat("MRDH_Plaster", (0.82, 0.80, 0.75), rough=0.82, spec=0.22)
    _new_mat("MRDH_PlasterAccent", (0.72, 0.68, 0.60), rough=0.80, spec=0.22)
    _new_mat("MRDH_Ceiling", (0.87, 0.86, 0.83), rough=0.88, spec=0.18)
    _new_mat("MRDH_Baseboard", (0.86, 0.85, 0.81), rough=0.45, spec=0.35)

    # 10. Speckled Cream Mid-Century Terrazzo (Lobby & Corridors)
    m, nt, bsdf = _new_mat("MRDH_Terrazzo", (0.64, 0.61, 0.55), rough=0.28, spec=0.50)
    _, mp = _uv_map(nt)
    vn = nt.nodes.new("ShaderNodeTexVoronoi")
    vn.inputs["Scale"].default_value = 26.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[0].color = (0.36, 0.33, 0.28, 1.0)
    cr.color_ramp.elements[1].position = 0.22
    cr.color_ramp.elements[1].color = (0.72, 0.69, 0.62, 1.0)
    nt.links.new(mp.outputs["Vector"], vn.inputs["Vector"])
    nt.links.new(vn.outputs["Distance"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    # 11. Straight-Grain Procedural Woods (Oak, Walnut, Maple)
    def _wood(name, c1, c2, rough=0.34):
        m, nt, bsdf = _new_mat(name, c1, rough=rough, spec=0.42)
        _, mp = _uv_map(nt, scale=(1.5, 14.0, 1.5))
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 2.6
        ns.inputs["Detail"].default_value = 5.0
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.28
        cr.color_ramp.elements[0].color = (*c1, 1.0)
        cr.color_ramp.elements[1].position = 0.78
        cr.color_ramp.elements[1].color = (*c2, 1.0)
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])

    _wood("MRDH_Oak", (0.44, 0.29, 0.14), (0.60, 0.42, 0.22), rough=0.34)
    _wood("MRDH_Walnut", (0.18, 0.10, 0.055), (0.30, 0.17, 0.095), rough=0.30)
    _wood("MRDH_FloorWood", (0.48, 0.34, 0.19), (0.62, 0.46, 0.28), rough=0.38)
    _new_mat("MRDH_PorchWhite", (0.86, 0.85, 0.81), rough=0.42, spec=0.35)
    _new_mat("MRDH_PurdueGold", (0.68, 0.51, 0.18), rough=0.42, metal=0.25, spec=0.45)

    # 12. Flooring & Tile Materials
    _new_mat("MRDH_CorridorCarpet", (0.28, 0.27, 0.25), rough=0.92, spec=0.12)
    _new_mat("MRDH_LoungeRug", (0.44, 0.39, 0.32), rough=0.94, spec=0.10)
    _new_mat("MRDH_RugNavy", (0.10, 0.15, 0.24), rough=0.92, spec=0.10)
    _new_mat("MRDH_RugTerracotta", (0.42, 0.16, 0.11), rough=0.92, spec=0.10)

    # Subway Tile (Bathrooms)
    m, nt, bsdf = _new_mat("MRDH_SubwayTile", (0.84, 0.85, 0.84), rough=0.18, spec=0.58)
    _, mp = _uv_map(nt)
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.5
    br.inputs["Scale"].default_value = 6.0
    br.inputs["Mortar Size"].default_value = 0.018
    br.inputs["Brick Width"].default_value = 0.50
    br.inputs["Row Height"].default_value = 0.24
    br.inputs["Color1"].default_value = (0.86, 0.87, 0.85, 1.0)
    br.inputs["Color2"].default_value = (0.80, 0.82, 0.80, 1.0)
    br.inputs["Mortar"].default_value = (0.56, 0.58, 0.57, 1.0)
    nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])

    # Bath Checker Mosaic Tile
    m, nt, bsdf = _new_mat("MRDH_BathTileFloor", (0.68, 0.70, 0.71), rough=0.26)
    _, mp = _uv_map(nt)
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 7.5
    chk.inputs["Color1"].default_value = (0.78, 0.79, 0.78, 1.0)
    chk.inputs["Color2"].default_value = (0.56, 0.59, 0.62, 1.0)
    nt.links.new(mp.outputs["Vector"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])

    # Commercial Dining / Laundry Quarry Tile
    m, nt, bsdf = _new_mat("MRDH_KitchenTile", (0.36, 0.38, 0.40), rough=0.36, spec=0.45)
    _, mp = _uv_map(nt)
    kt = nt.nodes.new("ShaderNodeTexBrick")
    kt.offset = 0.0
    kt.inputs["Scale"].default_value = 3.2
    kt.inputs["Mortar Size"].default_value = 0.018
    kt.inputs["Brick Width"].default_value = 0.48
    kt.inputs["Row Height"].default_value = 0.48
    kt.inputs["Color1"].default_value = (0.32, 0.34, 0.36, 1.0)
    kt.inputs["Color2"].default_value = (0.40, 0.42, 0.44, 1.0)
    kt.inputs["Mortar"].default_value = (0.19, 0.20, 0.21, 1.0)
    nt.links.new(mp.outputs["Vector"], kt.inputs["Vector"])
    nt.links.new(kt.outputs["Color"], bsdf.inputs["Base Color"])

    # 13. Fixtures, Metals, Porcelain, Marble, Mirrors, Fabrics
    _new_mat("MRDH_Marble", (0.82, 0.81, 0.78), rough=0.16, spec=0.55)
    _new_mat("MRDH_Porcelain", (0.91, 0.91, 0.90), rough=0.08, spec=0.70)
    _new_mat("MRDH_Chrome", (0.84, 0.86, 0.88), rough=0.10, metal=0.96, spec=0.65)
    _new_mat("MRDH_Stainless", (0.70, 0.72, 0.74), rough=0.24, metal=0.92)
    _new_mat("MRDH_Brass", (0.76, 0.56, 0.22), rough=0.22, metal=0.94)
    _new_mat("MRDH_Mirror", (0.92, 0.94, 0.96), rough=0.02, metal=0.98)
    _new_mat("MRDH_StallPanel", (0.64, 0.62, 0.58), rough=0.38)
    _new_mat("MRDH_Curtain", (0.90, 0.89, 0.85), rough=0.82)
    _new_mat("MRDH_PianoBlack", (0.022, 0.022, 0.025), rough=0.06, spec=0.75)
    _new_mat("MRDH_ScreenDark", (0.035, 0.04, 0.05), rough=0.14)
    _new_mat("MRDH_Whiteboard", (0.88, 0.89, 0.90), rough=0.14)
    _new_mat("MRDH_LightDiffuser", (0.94, 0.91, 0.84), rough=0.35)
    MATS["MRDH_LightDiffuser"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.95, 0.86, 1.0)
    MATS["MRDH_LightDiffuser"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.4
    MATS["MRDH_LightDiffuser"].cycles.emission_sampling = "NONE"

    _new_mat("MRDH_MenuGlow", (0.14, 0.16, 0.19), rough=0.22)
    MATS["MRDH_MenuGlow"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.95, 0.90, 0.78, 1.0)
    MATS["MRDH_MenuGlow"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.85
    MATS["MRDH_MenuGlow"].cycles.emission_sampling = "NONE"

    _new_mat("MRDH_Ember", (0.98, 0.36, 0.05), rough=0.50)
    MATS["MRDH_Ember"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.38, 0.06, 1.0)
    MATS["MRDH_Ember"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 12.0
    MATS["MRDH_Ember"].cycles.emission_sampling = "NONE"
    _new_mat("MRDH_Firebox", (0.04, 0.035, 0.032), rough=0.95)

    # Upholstery, Bedding & Accent Palette (warm collegiate Purdue & residential variety)
    _new_mat("MRDH_SofaCream", (0.75, 0.71, 0.63), rough=0.85)
    _new_mat("MRDH_SofaNavy", (0.08, 0.13, 0.22), rough=0.84)
    _new_mat("MRDH_SofaSage", (0.24, 0.36, 0.28), rough=0.84)
    _new_mat("MRDH_SofaTerracotta", (0.48, 0.20, 0.14), rough=0.84)
    _new_mat("MRDH_SofaGold", (0.64, 0.48, 0.18), rough=0.82)
    _new_mat("MRDH_BedSheet", (0.87, 0.86, 0.83), rough=0.86)
    _new_mat("MRDH_BedBlush", (0.64, 0.40, 0.42), rough=0.85)
    _new_mat("MRDH_BedTeal", (0.14, 0.32, 0.36), rough=0.85)
    _new_mat("MRDH_LeafGreen", (0.11, 0.27, 0.09), rough=0.56)
    _new_mat("MRDH_LeafDark", (0.055, 0.16, 0.045), rough=0.60)
    _new_mat("MRDH_SoilDark", (0.09, 0.06, 0.038), rough=0.95)
    _new_mat("MRDH_Planter", (0.46, 0.22, 0.13), rough=0.65)

    # Procedural Mid-Century Geometric Artwork Canvas (0 images!)
    m, nt, bsdf = _new_mat("MRDH_ArtMidCentury", (0.76, 0.72, 0.64), rough=0.65)
    _, mp = _uv_map(nt, scale=(1.2, 1.2, 1.2))
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "DIAGONAL"
    wv.inputs["Scale"].default_value = 2.2
    wv.inputs["Distortion"].default_value = 1.6
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.20
    cr.color_ramp.elements[0].color = (0.14, 0.20, 0.28, 1.0)
    e_mid = cr.color_ramp.elements.new(0.55)
    e_mid.color = (0.72, 0.54, 0.20, 1.0)
    cr.color_ramp.elements[2].position = 0.82
    cr.color_ramp.elements[2].color = (0.84, 0.80, 0.72, 1.0)
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])


# ==============================================================================
# 3. FAST BMESH GEOMETRY GROUP WITH EXACT WORLD-METER UV PROJECTION
# ==============================================================================
class MeshGroup:
    def __init__(self, name: str):
        self.name = name
        self.bm = bmesh.new()
        self.mat_list: list[str] = []
        self.mat_map: dict[str, int] = {}

    def mat_idx(self, mat_name: str) -> int:
        idx = self.mat_map.get(mat_name)
        if idx is None:
            idx = len(self.mat_list)
            self.mat_list.append(mat_name)
            self.mat_map[mat_name] = idx
        return idx

    def add_quad(self, p0: Vector, p1: Vector, p2: Vector, p3: Vector, mat_name: str):
        mi = self.mat_idx(mat_name)
        verts = [self.bm.verts.new(p) for p in (p0, p1, p2, p3)]
        try:
            f = self.bm.faces.new(verts)
            f.material_index = mi
            return f
        except ValueError:
            return None

    def add_poly(self, pts: list[Vector], mat_name: str):
        mi = self.mat_idx(mat_name)
        verts = [self.bm.verts.new(p) for p in pts]
        try:
            f = self.bm.faces.new(verts)
            f.material_index = mi
            return f
        except ValueError:
            return None

    def add_prism(self, ring_xy: list[Vector], z0: float, z1: float, mat_name: str,
                  cap_bottom=True, cap_top=True, sides=True):
        """Extrude an arbitrary simple 2D CCW polygon vertically from z0 to z1."""
        if z1 <= z0 + 1e-5:
            return
        n = len(ring_xy)
        pts2d = [Vector((p.x, p.y, 0.0)) for p in ring_xy]
        if sides:
            for i in range(n):
                a, b = ring_xy[i], ring_xy[(i + 1) % n]
                self.add_quad(
                    Vector((a.x, a.y, z0)),
                    Vector((b.x, b.y, z0)),
                    Vector((b.x, b.y, z1)),
                    Vector((a.x, a.y, z1)),
                    mat_name,
                )
        if cap_top or cap_bottom:
            tris = tessellate_polygon([pts2d])
            mi = self.mat_idx(mat_name)
            for i0, i1, i2 in tris:
                p0, p1, p2 = ring_xy[i0], ring_xy[i1], ring_xy[i2]
                if cap_top:
                    v = [self.bm.verts.new(Vector((p.x, p.y, z1))) for p in (p0, p1, p2)]
                    try:
                        f = self.bm.faces.new(v)
                        f.material_index = mi
                    except ValueError:
                        pass
                if cap_bottom:
                    v = [self.bm.verts.new(Vector((p.x, p.y, z0))) for p in (p0, p2, p1)]
                    try:
                        f = self.bm.faces.new(v)
                        f.material_index = mi
                    except ValueError:
                        pass

    def add_oriented_box(self, origin: Vector, ux: Vector, uy: Vector,
                         u0: float, u1: float, v0: float, v1: float,
                         z0: float, z1: float, mat_name: str):
        """Add an oriented box in frame (origin, ux, uy, +Z) with outward normals."""
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        origin = Vector((origin.x, origin.y, 0.0))
        ux = Vector((ux.x, ux.y, 0.0)).normalized()
        uy = Vector((uy.x, uy.y, 0.0)).normalized()
        # Ensure right-handed (ux x uy points +Z)
        if ux.x * uy.y - ux.y * uy.x < 0:
            uy = -uy
            v0, v1 = -v1, -v0
        p00 = origin + ux * u0 + uy * v0
        p10 = origin + ux * u1 + uy * v0
        p11 = origin + ux * u1 + uy * v1
        p01 = origin + ux * u0 + uy * v1
        b00 = Vector((p00.x, p00.y, z0)); b10 = Vector((p10.x, p10.y, z0))
        b11 = Vector((p11.x, p11.y, z0)); b01 = Vector((p01.x, p01.y, z0))
        t00 = Vector((p00.x, p00.y, z1)); t10 = Vector((p10.x, p10.y, z1))
        t11 = Vector((p11.x, p11.y, z1)); t01 = Vector((p01.x, p01.y, z1))
        mi = self.mat_idx(mat_name)
        quads = [
            (b00, b01, b11, b10),  # bottom (-Z)
            (t00, t10, t11, t01),  # top (+Z)
            (b00, b10, t10, t00),  # -uy
            (b10, b11, t11, t10),  # +ux
            (b11, b01, t01, t11),  # +uy
            (b01, b00, t00, t01),  # -ux
        ]
        for q in quads:
            vs = [self.bm.verts.new(pt) for pt in q]
            try:
                f = self.bm.faces.new(vs)
                f.material_index = mi
            except ValueError:
                pass

    def add_world_box(self, x0: float, x1: float, y0: float, y1: float,
                      z0: float, z1: float, mat_name: str):
        self.add_oriented_box(
            Vector((0.0, 0.0, 0.0)), Vector((1.0, 0.0, 0.0)), Vector((0.0, 1.0, 0.0)),
            x0, x1, y0, y1, z0, z1, mat_name
        )

    def add_wall_quad_prism(self, o0: Vector, o1: Vector, i0: Vector, i1: Vector,
                            z0: float, z1: float, mat_name: str,
                            cap_top=True, cap_bottom=True, cap_start=True, cap_end=True):
        """Extrude a quadrilateral wall segment (o0->o1 outer CCW, i1->i0 inner) vertically."""
        if z1 <= z0 + 1e-5:
            return
        bo0 = Vector((o0.x, o0.y, z0)); bo1 = Vector((o1.x, o1.y, z0))
        bi0 = Vector((i0.x, i0.y, z0)); bi1 = Vector((i1.x, i1.y, z0))
        to0 = Vector((o0.x, o0.y, z1)); to1 = Vector((o1.x, o1.y, z1))
        ti0 = Vector((i0.x, i0.y, z1)); ti1 = Vector((i1.x, i1.y, z1))
        self.add_quad(bo0, bo1, to1, to0, mat_name)  # outer face
        self.add_quad(bi1, bi0, ti0, ti1, mat_name)  # inner face
        if cap_start:
            self.add_quad(bi0, bo0, to0, ti0, mat_name)
        if cap_end:
            self.add_quad(bo1, bi1, ti1, to1, mat_name)
        if cap_top:
            self.add_quad(to0, to1, ti1, ti0, mat_name)
        if cap_bottom:
            self.add_quad(bi0, bi1, bo1, bo0, mat_name)

    def finalize(self, coll: bpy.types.Collection, root: bpy.types.Object) -> bpy.types.Object:
        self.bm.normal_update()
        uv_layer = self.bm.loops.layers.uv.verify()
        # Exact true-meter UV mapping (eliminates 45-degree diagonal brick foreshortening!)
        for f in self.bm.faces:
            n = f.normal
            if abs(n.z) < 0.72:
                # Vertical or steep face: U along exact horizontal face tangent, V = Z
                tx, ty = -n.y, n.x
                tl = math.hypot(tx, ty)
                if tl > 1e-6:
                    tx /= tl; ty /= tl
                else:
                    tx, ty = 1.0, 0.0
                for loop in f.loops:
                    co = loop.vert.co
                    loop[uv_layer].uv = (co.x * tx + co.y * ty, co.z)
            else:
                # Horizontal face: world X, Y in meters
                for loop in f.loops:
                    co = loop.vert.co
                    loop[uv_layer].uv = (co.x, co.y)

        me = bpy.data.meshes.new(f"{self.name}_Mesh")
        self.bm.to_mesh(me)
        self.bm.free()
        for mname in self.mat_list:
            me.materials.append(MATS[mname])
        me.update()
        obj = bpy.data.objects.new(self.name, me)
        coll.objects.link(obj)
        obj.parent = root
        return obj


# ==============================================================================
# 4. NATIVE INVISIBLE CYCLES LIGHT COLLECTOR & CEILING FIXTURE HELPER
# ==============================================================================
LIGHTS_SPEC: list[tuple[str, Vector, tuple[float, float], float, tuple[float, float, float], float]] = []


def add_ceiling_light(g_ceil: MeshGroup, name: str, pos_xy: Vector, z_clg: float,
                      power: float = 160.0, size=(0.75, 0.75),
                      color=(1.0, 0.94, 0.86), rot_z: float = 0.0,
                      kind: str = "drum"):
    """Physical recessed/surface ceiling fixture + paired invisible Cycles AREA light."""
    pos_xy = Vector((pos_xy.x, pos_xy.y, 0.0))
    ux = Vector((math.cos(rot_z), math.sin(rot_z), 0.0))
    uy = Vector((-math.sin(rot_z), math.cos(rot_z), 0.0))
    if kind == "linear":
        fw, fd = size[0] * 0.5, size[1] * 0.5
        # Trim bezel just below ceiling
        g_ceil.add_oriented_box(pos_xy, ux, uy, -fw - 0.04, fw + 0.04, -fd - 0.04, fd + 0.04,
                                z_clg - 0.045, z_clg - 0.002, "MRDH_WindowFrame")
        # Warm opal diffuser lens (cleanly 12 mm lower than bezel bottom? Wait: embed inside bezel)
        g_ceil.add_oriented_box(pos_xy, ux, uy, -fw, fw, -fd, fd,
                                z_clg - 0.058, z_clg - 0.045, "MRDH_LightDiffuser")
    else:
        r = min(size[0], size[1]) * 0.34
        g_ceil.add_oriented_box(pos_xy, ux, uy, -r - 0.03, r + 0.03, -r - 0.03, r + 0.03,
                                z_clg - 0.045, z_clg - 0.002, "MRDH_DarkBronze")
        g_ceil.add_oriented_box(pos_xy, ux, uy, -r, r, -r, r,
                                z_clg - 0.075, z_clg - 0.045, "MRDH_LightDiffuser")

    LIGHTS_SPEC.append((name, Vector((pos_xy.x, pos_xy.y, z_clg - 0.13)), size, power, color, rot_z))


# ==============================================================================
# 5. WING LOCAL COORDINATE SYSTEM & EXACT BAY ALIGNMENT
# ==============================================================================
# Wing definitions from RING16 indices: (name, idx_root_right, idx_tip_right, idx_tip_left, idx_root_left)
WING_DEFS = [
    ("SW", 1, 2, 3, 4),
    ("SE", 5, 6, 7, 8),
    ("NE", 9, 10, 11, 12),
    ("NW", 13, 14, 15, 0),
]

# Precompute each wing's exact (tip_mid, s_dir outward, t_dir across) and exact wall-line interpolators
class WingFrame:
    def __init__(self, name: str, ir: int, tr: int, tl: int, il: int):
        self.name = name
        self.ir, self.tr, self.tl, self.il = ir, tr, tl, il
        self.edge_right = ir       # RING16[ir] -> RING16[tr]
        self.edge_end = tr         # RING16[tr] -> RING16[tl]
        self.edge_left = tl        # RING16[tl] -> RING16[il]
        self.tip_mid = 0.5 * (RING16[tr] + RING16[tl])
        self.t_dir = (RING16[tl] - RING16[tr]).normalized()
        self.s_dir = Vector((self.t_dir.y, -self.t_dir.x, 0.0)).normalized()  # outward toward wing tip

        # Endpoints of right & left INNER walls in (s, t)
        self.ir_st = self.world_to_st(INNER16[ir])
        self.tr_st = self.world_to_st(INNER16[tr])
        self.tl_st = self.world_to_st(INNER16[tl])
        self.il_st = self.world_to_st(INNER16[il])

    def st_to_world(self, s: float, t: float, z: float = 0.0) -> Vector:
        p = self.tip_mid + self.s_dir * s + self.t_dir * t
        return Vector((p.x, p.y, z))

    def world_to_st(self, p: Vector) -> tuple[float, float]:
        d = Vector((p.x - self.tip_mid.x, p.y - self.tip_mid.y, 0.0))
        return (d.dot(self.s_dir), d.dot(self.t_dir))

    def t_right_inner(self, s: float) -> float:
        s0, t0 = self.ir_st
        s1, t1 = self.tr_st
        u = (s - s0) / (s1 - s0)
        return t0 + u * (t1 - t0)

    def t_left_inner(self, s: float) -> float:
        s0, t0 = self.il_st
        s1, t1 = self.tl_st
        u = (s - s0) / (s1 - s0)
        return t0 + u * (t1 - t0)


WINGS: dict[str, WingFrame] = {
    w[0]: WingFrame(*w) for w in WING_DEFS
}

# Wing s-bay divisions (s = -0.36 at end wall inner face, moving inward to -37.70)
# Bay 0: [-4.40, -0.36] (End stairwell + 2 corner rooms)
# Bays 1..9: 9 bays of 3.70 m each -> [-8.10, -4.40] down to [-37.70, -34.00]
WING_S_DIVS = [-0.36, -4.40] + [-4.40 - 3.70 * k for k in range(1, 10)]
CORR_HALF_W = 1.15  # 2.30 m wide double-loaded residential corridor


# ==============================================================================
# 6. PUNCHED EXTERIOR WALL + RECESSED MID-CENTURY WINDOW BUILDER (0 SAT, 0 BLOCKED)
# ==============================================================================
def build_punched_edge_floor(
    g_ext: MeshGroup,
    g_glass: MeshGroup,
    g_int: MeshGroup,
    edge_idx: int,
    z_flr: float,
    z_clg: float,
    z_wall_bot: float,
    z_wall_top: float,
    openings: list[dict],
    add_f1_plinth: bool = False,
):
    """Build exact 2-layer exterior wall (brick 0..0.26, plaster 0.26..0.36) on RING16[edge_idx]
    with crisp full-depth punched openings, recessed sills, frames, muntins, and clear glazing.

    Each opening dict:
      u0, u1: distance along outer edge RING16[edge_idx] -> RING16[(edge_idx+1)%16]
      z0, z1: opening clear vertical span (glass/frame height)
      kind: "window" | "tall_window" | "door" | "storefront" | "stair_ribbon"
    """
    oA = RING16[edge_idx]
    oB = RING16[(edge_idx + 1) % 16]
    mA = MID16[edge_idx]
    mB = MID16[(edge_idx + 1) % 16]
    iA = INNER16[edge_idx]
    iB = INNER16[(edge_idx + 1) % 16]

    edge_vec = oB - oA
    L = edge_vec.length
    t_hat = edge_vec / L
    # For CCW ring, inward normal is (-t_hat.y, t_hat.x), outward normal is (t_hat.y, -t_hat.x)
    n_in = Vector((-t_hat.y, t_hat.x, 0.0))
    n_out = -n_in

    # Parametric mapping along edge so mitered corner ends stay watertight!
    def pt_o(u: float) -> Vector:
        return oA + t_hat * u

    def pt_m(u: float) -> Vector:
        # At u=0 -> mA, at u=L -> mB, in interior use exact perpendicular offset
        if u <= 1e-4:
            return mA
        if u >= L - 1e-4:
            return mB
        return oA + t_hat * u + n_in * WALL_BRICK_T

    def pt_i(u: float) -> Vector:
        if u <= 1e-4:
            return iA
        if u >= L - 1e-4:
            return iB
        return oA + t_hat * u + n_in * WALL_T

    # Sort openings cleanly
    ops = sorted(openings, key=lambda d: d["u0"])

    # If F1, build exact mitered Indiana limestone plinth (Z_BASE..Z_PLINTH_TOP) segmented cleanly around door openings!
    if add_f1_plinth:
        pl_out_ring = offset_ring_inward(RING16, -0.038)
        poA = pl_out_ring[edge_idx]
        poB = pl_out_ring[(edge_idx + 1) % 16]
        def pt_pl_o(u: float) -> Vector:
            if u <= 1e-4:
                return poA
            if u >= L - 1e-4:
                return poB
            return oA + t_hat * u - n_in * 0.038
        pl_cur = 0.0
        for op in ops:
            if op.get("kind") in ("door", "storefront"):
                u0, u1 = op["u0"], op["u1"]
                if u0 > pl_cur + 0.01:
                    g_ext.add_wall_quad_prism(pt_pl_o(pl_cur), pt_pl_o(u0), pt_m(pl_cur), pt_m(u0),
                                              Z_BASE, Z_PLINTH_TOP, "MRDH_Limestone",
                                              cap_start=False, cap_end=True)
                # Under doorway: flush limestone threshold foundation (12 mm below z_flr -> 0 SAT with concrete porch/stoop!)
                g_ext.add_wall_quad_prism(pt_pl_o(u0), pt_pl_o(u1), pt_m(u0), pt_m(u1),
                                          Z_BASE, z_flr - 0.012, "MRDH_Limestone",
                                          cap_start=False, cap_end=False)
                pl_cur = u1
        if L > pl_cur + 0.01:
            g_ext.add_wall_quad_prism(pt_pl_o(pl_cur), pt_pl_o(L), pt_m(pl_cur), pt_m(L),
                                      Z_BASE, Z_PLINTH_TOP, "MRDH_Limestone",
                                      cap_start=(pl_cur > 0.0), cap_end=False)

    # Build solid piers + spandrels/headers around each opening
    cursor = 0.0
    for op in ops:
        u0, u1 = op["u0"], op["u1"]
        z0, z1 = op["z0"], op["z1"]
        kind = op.get("kind", "window")
        has_sill = kind in ("window", "tall_window", "stair_ribbon")
        sill_h = 0.12 if has_sill else 0.0
        z_brick_sill_bot = max(z_wall_bot, z0 - sill_h)

        # Solid full-height pier before this opening
        if u0 > cursor + 0.01:
            g_ext.add_wall_quad_prism(pt_o(cursor), pt_o(u0), pt_m(cursor), pt_m(u0),
                                      z_wall_bot, z_wall_top, "MRDH_Brick",
                                      cap_start=(cursor == 0.0), cap_end=True)
            g_int.add_wall_quad_prism(pt_m(cursor), pt_m(u0), pt_i(cursor), pt_i(u0),
                                      z_flr, z_clg, "MRDH_Plaster",
                                      cap_start=(cursor == 0.0), cap_end=True)

        # Below opening: brick spandrel (below sill) + plaster spandrel
        if z_brick_sill_bot > z_wall_bot + 0.01:
            g_ext.add_wall_quad_prism(pt_o(u0), pt_o(u1), pt_m(u0), pt_m(u1),
                                      z_wall_bot, z_brick_sill_bot, "MRDH_Brick",
                                      cap_start=False, cap_end=False)
        if z_brick_sill_bot > z_flr + 0.01:
            g_int.add_wall_quad_prism(pt_m(u0), pt_m(u1), pt_i(u0), pt_i(u1),
                                      z_flr, z_brick_sill_bot, "MRDH_Plaster",
                                      cap_start=False, cap_end=False)

        # Above opening: brick lintel/header + plaster header
        if z_wall_top > z1 + 0.01:
            g_ext.add_wall_quad_prism(pt_o(u0), pt_o(u1), pt_m(u0), pt_m(u1),
                                      z1, z_wall_top, "MRDH_Brick",
                                      cap_start=False, cap_end=False)
        if z_clg > z1 + 0.01:
            g_int.add_wall_quad_prism(pt_m(u0), pt_m(u1), pt_i(u0), pt_i(u1),
                                      z1, z_clg, "MRDH_Plaster",
                                      cap_start=False, cap_end=False)

        # Limestone sill & interior window stool + clean drywall/wood reveal casing (ZERO exposed brick indoors & 0 SAT!)
        if has_sill and z0 > z_brick_sill_bot + 0.01:
            # Exterior Indiana limestone sill: -0.050 to +0.155 (under window frame 0.075..0.165)
            g_ext.add_oriented_box(oA, t_hat, n_in, u0, u1, -0.050, 0.155,
                                   z_brick_sill_bot, z0, "MRDH_Limestone")
            # Interior oak window stool: +0.172 to +0.395 (covers inner reveal completely, 17 mm clear of exterior sill!)
            if z0 > z_flr + 0.02:
                g_int.add_oriented_box(oA, t_hat, n_in, u0 - 0.05, u1 + 0.05, 0.172, WALL_T + 0.036,
                                       z_brick_sill_bot, z0, "MRDH_Oak")

        # Line interior window jambs & head from behind window frame (0.172) to plaster face (0.376) -> ZERO brick indoors!
        if kind in ("window", "tall_window", "stair_ribbon"):
            rc_t = 0.020
            g_int.add_oriented_box(oA, t_hat, n_in, u0, u0 + rc_t, 0.172, WALL_T + 0.018, z0, z1, "MRDH_Baseboard")
            g_int.add_oriented_box(oA, t_hat, n_in, u1 - rc_t, u1, 0.172, WALL_T + 0.018, z0, z1, "MRDH_Baseboard")
            g_int.add_oriented_box(oA, t_hat, n_in, u0 + rc_t, u1 - rc_t, 0.172, WALL_T + 0.018, z1 - rc_t, z1, "MRDH_Baseboard")
            # Crisp mitered interior wood trim casing on the room wall face (proud 18 mm -> 0 SAT with plaster!)
            trim_w = 0.055
            g_int.add_oriented_box(oA, t_hat, n_in, u0 - trim_w, u0, WALL_T + 0.006, WALL_T + 0.022, z0, z1 + trim_w, "MRDH_Baseboard")
            g_int.add_oriented_box(oA, t_hat, n_in, u1, u1 + trim_w, WALL_T + 0.006, WALL_T + 0.022, z0, z1 + trim_w, "MRDH_Baseboard")
            g_int.add_oriented_box(oA, t_hat, n_in, u0, u1, WALL_T + 0.006, WALL_T + 0.022, z1, z1 + trim_w, "MRDH_Baseboard")

        # Build crisp recessed mid-century window / storefront / door assembly
        w_span = u1 - u0
        h_span = z1 - z0
        frame_mat = "MRDH_DarkBronze" if kind in ("storefront", "door") else "MRDH_WindowFrame"
        d_f0 = 0.075  # 75 mm deep masonry recess!
        d_f1 = 0.165
        ft = 0.055 if kind != "storefront" else 0.065

        # Outer perimeter frame (left jamb, right jamb, head, sill bar)
        g_glass.add_oriented_box(oA, t_hat, n_in, u0, u0 + ft, d_f0, d_f1, z0, z1, frame_mat)
        g_glass.add_oriented_box(oA, t_hat, n_in, u1 - ft, u1, d_f0, d_f1, z0, z1, frame_mat)
        g_glass.add_oriented_box(oA, t_hat, n_in, u0 + ft, u1 - ft, d_f0, d_f1, z1 - ft, z1, frame_mat)
        if kind not in ("door", "storefront"):
            g_glass.add_oriented_box(oA, t_hat, n_in, u0 + ft, u1 - ft, d_f0, d_f1, z0, z0 + ft, frame_mat)
        else:
            # Low bronze threshold plate
            g_glass.add_oriented_box(oA, t_hat, n_in, u0 + ft, u1 - ft, d_f0, d_f1, z0, z0 + 0.025, frame_mat)

        # Mullions & Transoms (authentic 1952 Scholer mid-century multi-lite rhythm)
        gu0 = u0 + ft
        gu1 = u1 - ft
        gz0 = z0 + (0.025 if kind in ("door", "storefront") else ft)
        gz1 = z1 - ft

        if kind == "window":
            # Classic 3-bay mid-century dorm window (narrow operable side vents + wide picture center + transom bar)
            mt = 0.036
            m_left = u0 + w_span * 0.26
            m_right = u0 + w_span * 0.74
            z_tr = z0 + h_span * 0.68
            # Vertical mullions
            g_glass.add_oriented_box(oA, t_hat, n_in, m_left - mt * 0.5, m_left + mt * 0.5, d_f0 + 0.012, d_f1 - 0.012, gz0, gz1, frame_mat)
            g_glass.add_oriented_box(oA, t_hat, n_in, m_right - mt * 0.5, m_right + mt * 0.5, d_f0 + 0.012, d_f1 - 0.012, gz0, gz1, frame_mat)
            # Horizontal transom bar across the 3 bays (split around verticals -> 0 same-mat overlap)
            for xa, xb in ((gu0, m_left - mt * 0.5), (m_left + mt * 0.5, m_right - mt * 0.5), (m_right + mt * 0.5, gu1)):
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, d_f0 + 0.012, d_f1 - 0.012, z_tr - mt * 0.5, z_tr + mt * 0.5, frame_mat)
                # Lower & upper glass panes (strictly clear of mullions!)
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, 0.112, 0.128, gz0, z_tr - mt * 0.5, "MRDH_Glass")
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, 0.112, 0.128, z_tr + mt * 0.5, gz1, "MRDH_Glass")

        elif kind == "tall_window":
            # Grand central lounge / dining picture window (4 vertical bays + upper transom)
            mt = 0.042
            nbays = max(2, int(round(w_span / 1.15)))
            xs = [gu0 + (gu1 - gu0) * k / nbays for k in range(nbays + 1)]
            z_tr = z0 + h_span * 0.72
            for k in range(1, nbays):
                g_glass.add_oriented_box(oA, t_hat, n_in, xs[k] - mt * 0.5, xs[k] + mt * 0.5, d_f0 + 0.01, d_f1 - 0.01, gz0, gz1, frame_mat)
            for k in range(nbays):
                xa = xs[k] + (mt * 0.5 if k > 0 else 0.0)
                xb = xs[k + 1] - (mt * 0.5 if k < nbays - 1 else 0.0)
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, d_f0 + 0.01, d_f1 - 0.01, z_tr - mt * 0.5, z_tr + mt * 0.5, frame_mat)
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, 0.112, 0.128, gz0, z_tr - mt * 0.5, "MRDH_Glass")
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, 0.112, 0.128, z_tr + mt * 0.5, gz1, "MRDH_Glass")

        elif kind == "stair_ribbon":
            # Vertical stairwell window ribbon on outer wing ends (2 vertical lites x 3 horizontal tiers)
            mt = 0.040
            xm = 0.5 * (gu0 + gu1)
            g_glass.add_oriented_box(oA, t_hat, n_in, xm - mt * 0.5, xm + mt * 0.5, d_f0 + 0.01, d_f1 - 0.01, gz0, gz1, frame_mat)
            zt1 = gz0 + (gz1 - gz0) * 0.34
            zt2 = gz0 + (gz1 - gz0) * 0.67
            for xa, xb in ((gu0, xm - mt * 0.5), (xm + mt * 0.5, gu1)):
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, d_f0 + 0.01, d_f1 - 0.01, zt1 - mt * 0.5, zt1 + mt * 0.5, frame_mat)
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, d_f0 + 0.01, d_f1 - 0.01, zt2 - mt * 0.5, zt2 + mt * 0.5, frame_mat)
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, 0.112, 0.128, gz0, zt1 - mt * 0.5, "MRDH_Glass")
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, 0.112, 0.128, zt1 + mt * 0.5, zt2 - mt * 0.5, "MRDH_Glass")
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, 0.112, 0.128, zt2 + mt * 0.5, gz1, "MRDH_Glass")

        elif kind == "storefront":
            # Grand West Main Entrance glazed storefront: 2 pairs of bronze glass doors + flanking sidelights + transom
            mt = 0.055
            z_tr = z0 + 2.28  # standard 2.28 m commercial door head height
            nbays = 6
            xs = [gu0 + (gu1 - gu0) * k / nbays for k in range(nbays + 1)]
            for k in range(1, nbays):
                g_glass.add_oriented_box(oA, t_hat, n_in, xs[k] - mt * 0.5, xs[k] + mt * 0.5, d_f0 + 0.006, d_f1 - 0.006, gz0, gz1, frame_mat)
            for k in range(nbays):
                xa = xs[k] + (mt * 0.5 if k > 0 else 0.0)
                xb = xs[k + 1] - (mt * 0.5 if k < nbays - 1 else 0.0)
                # Transom bar
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, d_f0 + 0.006, d_f1 - 0.006, z_tr - mt * 0.5, z_tr + mt * 0.5, frame_mat)
                # Transom glass
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, 0.112, 0.128, z_tr + mt * 0.5, gz1, "MRDH_Glass")
                # Center 4 bays (k=1..4) are glazed entry doors with bottom kickplate & brass pull handles!
                if 1 <= k <= 4:
                    g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, d_f0 + 0.015, d_f1 - 0.015, gz0, gz0 + 0.24, frame_mat)
                    g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, d_f0 + 0.015, d_f1 - 0.015, gz0 + 0.96, gz0 + 1.04, frame_mat)
                    g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, 0.112, 0.128, gz0 + 0.24, gz0 + 0.96, "MRDH_Glass")
                    g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, 0.112, 0.128, gz0 + 1.04, z_tr - mt * 0.5, "MRDH_Glass")
                    # Exterior brass door pull handle
                    hx = xb - 0.12 if (k % 2 == 1) else xa + 0.12
                    g_glass.add_oriented_box(oA, t_hat, n_in, hx - 0.015, hx + 0.015, d_f0 - 0.055, d_f0 - 0.015, gz0 + 0.92, gz0 + 1.24, "MRDH_Brass")
                else:
                    # Flanking full-height sidelights
                    g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, 0.112, 0.128, gz0, z_tr - mt * 0.5, "MRDH_Glass")

        elif kind == "door":
            # Secondary wing-end or East glazed double exit door with transom
            mt = 0.048
            xm = 0.5 * (gu0 + gu1)
            z_tr = min(gz1 - 0.20, z0 + 2.18)
            g_glass.add_oriented_box(oA, t_hat, n_in, xm - mt * 0.5, xm + mt * 0.5, d_f0 + 0.01, d_f1 - 0.01, gz0, gz1, frame_mat)
            for xa, xb, is_left in ((gu0, xm - mt * 0.5, True), (xm + mt * 0.5, gu1, False)):
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, d_f0 + 0.01, d_f1 - 0.01, z_tr - mt * 0.5, z_tr + mt * 0.5, frame_mat)
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, d_f0 + 0.015, d_f1 - 0.015, gz0, gz0 + 0.26, frame_mat)
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, d_f0 + 0.015, d_f1 - 0.015, gz0 + 0.95, gz0 + 1.03, frame_mat)
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, 0.112, 0.128, gz0 + 0.26, gz0 + 0.95, "MRDH_Glass")
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, 0.112, 0.128, gz0 + 1.03, z_tr - mt * 0.5, "MRDH_Glass")
                g_glass.add_oriented_box(oA, t_hat, n_in, xa, xb, 0.112, 0.128, z_tr + mt * 0.5, gz1, "MRDH_Glass")
                hx = xb - 0.10 if is_left else xa + 0.10
                g_glass.add_oriented_box(oA, t_hat, n_in, hx - 0.014, hx + 0.014, d_f0 - 0.045, d_f0 - 0.010, gz0 + 0.92, gz0 + 1.18, "MRDH_Brass")

        cursor = u1

    # Final solid pier to end of edge
    if L > cursor + 0.01:
        g_ext.add_wall_quad_prism(pt_o(cursor), pt_o(L), pt_m(cursor), pt_m(L),
                                  z_wall_bot, z_wall_top, "MRDH_Brick",
                                  cap_start=(cursor > 0.0), cap_end=True)
        g_int.add_wall_quad_prism(pt_m(cursor), pt_m(L), pt_i(cursor), pt_i(L),
                                  z_flr, z_clg, "MRDH_Plaster",
                                  cap_start=(cursor > 0.0), cap_end=True)


def add_perimeter_limestone_band(g_ext: MeshGroup, z0: float, z1: float,
                                 out_proj: float = 0.038, in_depth: float = WALL_BRICK_T):
    """Add a clean mitered continuous Indiana limestone band around all 16 edges (0 SAT overlap!)."""
    outer_b = offset_ring_inward(RING16, -out_proj)
    inner_b = offset_ring_inward(RING16, in_depth)
    for i in range(16):
        j = (i + 1) % 16
        g_ext.add_wall_quad_prism(outer_b[i], outer_b[j], inner_b[i], inner_b[j],
                                  z0, z1, "MRDH_Limestone",
                                  cap_start=False, cap_end=False)


# ==============================================================================
# 7. 3D MESH ARCHITECTURAL LETTERING (ZERO EXTERNAL FONTS!)
# ==============================================================================
FONT_5X7 = {
    "M": ["10001", "11011", "10101", "10001", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


def add_mesh_text(g: MeshGroup, text: str, center_origin: Vector,
                  right_dir: Vector, out_dir: Vector,
                  z_center: float, char_h: float = 0.28, depth: float = 0.025,
                  mat_name: str = "MRDH_Brass"):
    """Build crisp 3D extruded geometric lettering (0 font dependencies, 0 coplanar overlap)."""
    px = char_h / 7.0
    char_w = 5.0 * px
    gap = 1.6 * px
    total_w = len(text) * (char_w + gap) - gap
    u_start = -0.5 * total_w
    z_bot = z_center - 0.5 * char_h
    # Outward normal is out_dir; place letters proudly from +0.008 to +0.008+depth
    for idx, ch in enumerate(text.upper()):
        grid = FONT_5X7.get(ch, FONT_5X7[" "])
        cu = u_start + idx * (char_w + gap)
        for r_idx, row in enumerate(grid):
            rz = z_bot + (6 - r_idx) * px
            # Merge contiguous horizontal runs into single crisp bars (saves geometry!)
            c = 0
            while c < 5:
                if row[c] == "1":
                    c1 = c
                    while c1 < 5 and row[c1] == "1":
                        c1 += 1
                    g.add_oriented_box(
                        center_origin, right_dir, out_dir,
                        cu + c * px, cu + c1 * px,
                        0.008, 0.008 + depth,
                        rz, rz + px * 0.96,
                        mat_name,
                    )
                    c = c1
                else:
                    c += 1


# ==============================================================================
# 8. FURNITURE & ARCHITECTURAL FIXTURE BUILDERS (REUSABLE, ZERO SAT OVERLAP)
# ==============================================================================
def add_adirondack_chair(g: MeshGroup, pos: Vector, facing_dir: Vector, z0: float,
                         mat_name: str = "MRDH_PorchWhite"):
    """Iconic Purdue Meredith Hall Front Porch Adirondack chair (clean 0.64 m width for crisp 3-chair bay spacing)."""
    f = Vector((facing_dir.x, facing_dir.y, 0.0)).normalized()
    r = Vector((f.y, -f.x, 0.0))  # right side when facing f
    # Wide flat armrests (total width ±0.315 m = 0.63 m)
    for side in (-1.0, 1.0):
        g.add_oriented_box(pos, r, f, side * 0.255 - 0.06, side * 0.255 + 0.06, -0.32, 0.34, z0 + 0.50, z0 + 0.54, mat_name)
        # Front vertical leg
        g.add_oriented_box(pos, r, f, side * 0.25 - 0.03, side * 0.25 + 0.03, 0.22, 0.28, z0, z0 + 0.50, mat_name)
        # Rear sloped support leg/frame
        g.add_oriented_box(pos, r, f, side * 0.25 - 0.03, side * 0.25 + 0.03, -0.32, -0.26, z0, z0 + 0.34, mat_name)
        # Side stretcher rail
        g.add_oriented_box(pos, r, f, side * 0.23 - 0.022, side * 0.23 + 0.022, -0.26, 0.22, z0 + 0.24, z0 + 0.34, mat_name)
    # Slatted seat
    g.add_oriented_box(pos, r, f, -0.22, 0.22, -0.20, 0.26, z0 + 0.34, z0 + 0.38, mat_name)
    # Fan-slat high backrest (5 distinct vertical slats!)
    for rx in (-0.18, -0.09, 0.0, 0.09, 0.18):
        h_top = 0.94 - abs(rx) * 0.38
        g.add_oriented_box(pos, r, f, rx - 0.034, rx + 0.034, -0.32, -0.265, z0 + 0.38, z0 + h_top, mat_name)


def add_monitor_unit(g: MeshGroup, origin: Vector, ux: Vector, uy: Vector,
                     u_ctr: float, v_ctr: float, face_v_sign: float, z_desk: float,
                     width: float = 0.44):
    """3-piece modern desktop monitor (flat base plate + angled stand neck + thin bezel/screen + keyboard)."""
    hw = width * 0.5
    # Base plate resting on desk
    g.add_oriented_box(origin, ux, uy, u_ctr - 0.09, u_ctr + 0.09, v_ctr - 0.06, v_ctr + 0.06,
                       z_desk, z_desk + 0.015, "MRDH_DarkBronze")
    # Slim vertical stand neck
    nv = v_ctr - face_v_sign * 0.025
    g.add_oriented_box(origin, ux, uy, u_ctr - 0.024, u_ctr + 0.024, nv - 0.018, nv + 0.018,
                       z_desk + 0.015, z_desk + 0.14, "MRDH_DarkBronze")
    # Elevated widescreen housing + glossy display face
    sv = v_ctr + face_v_sign * 0.010
    g.add_oriented_box(origin, ux, uy, u_ctr - hw, u_ctr + hw, sv - 0.014, sv + 0.014,
                       z_desk + 0.10, z_desk + 0.36, "MRDH_DarkBronze")
    sf0 = sv + face_v_sign * 0.014
    sf1 = sv + face_v_sign * 0.022
    g.add_oriented_box(origin, ux, uy, u_ctr - hw + 0.014, u_ctr + hw - 0.014,
                       min(sf0, sf1), max(sf0, sf1), z_desk + 0.114, z_desk + 0.346, "MRDH_ScreenDark")
    # Slim keyboard in front of monitor
    kv = v_ctr + face_v_sign * 0.17
    g.add_oriented_box(origin, ux, uy, u_ctr - 0.16, u_ctr + 0.16, kv - 0.055, kv + 0.055,
                       z_desk, z_desk + 0.014, "MRDH_DarkBronze")


def add_dorm_bed(g: MeshGroup, origin: Vector, ux: Vector, uy: Vector,
                 u0: float, u1: float, v0: float, v1: float, z0: float,
                 head_at_u0: bool = True, quilt_mat: str = "MRDH_SofaNavy"):
    """Traditional Meredith Hall twin wood dorm bed (with headboard, mattress, quilt & pillow)."""
    # 4 wood corner posts
    pw = 0.06
    for pu in (u0, u1 - pw):
        for pv in (v0, v1 - pw):
            hz = 0.88 if ((pu == u0) == head_at_u0) else 0.58
            g.add_oriented_box(origin, ux, uy, pu, pu + pw, pv, pv + pw, z0, z0 + hz, "MRDH_Oak")
    # Headboard & footboard panels
    hu0, hu1 = (u0, u0 + 0.05) if head_at_u0 else (u1 - 0.05, u1)
    fu0, fu1 = (u1 - 0.05, u1) if head_at_u0 else (u0, u0 + 0.05)
    g.add_oriented_box(origin, ux, uy, hu0, hu1, v0 + pw, v1 - pw, z0 + 0.32, z0 + 0.84, "MRDH_Oak")
    g.add_oriented_box(origin, ux, uy, fu0, fu1, v0 + pw, v1 - pw, z0 + 0.32, z0 + 0.54, "MRDH_Oak")
    # Side rails + deck
    g.add_oriented_box(origin, ux, uy, u0 + pw, u1 - pw, v0, v1, z0 + 0.32, z0 + 0.42, "MRDH_Oak")
    # Crisp mattress
    g.add_oriented_box(origin, ux, uy, u0 + 0.06, u1 - 0.06, v0 + 0.03, v1 - 0.03, z0 + 0.42, z0 + 0.58, "MRDH_BedSheet")
    # Folded comforter covering lower 72% of mattress
    if head_at_u0:
        qu0, qu1 = u0 + 0.52, u1 - 0.05
        pu0, pu1 = u0 + 0.09, u0 + 0.44
    else:
        qu0, qu1 = u0 + 0.05, u1 - 0.52
        pu0, pu1 = u1 - 0.44, u1 - 0.09
    g.add_oriented_box(origin, ux, uy, qu0, qu1, v0 + 0.015, v1 - 0.015, z0 + 0.58, z0 + 0.635, quilt_mat)
    # Fluffy white pillow at head end
    g.add_oriented_box(origin, ux, uy, pu0, pu1, v0 + 0.12, v1 - 0.12, z0 + 0.58, z0 + 0.69, "MRDH_BedSheet")


def add_desk_and_chair(g: MeshGroup, origin: Vector, ux: Vector, uy: Vector,
                       u_ctr: float, v_back: float, face_v_sign: float, z0: float,
                       desk_w: float = 1.12, desk_d: float = 0.56,
                       wood_mat: str = "MRDH_Oak", chair_mat: str = "MRDH_SofaNavy"):
    """Student study desk with drawer pedestal, tabletop books/laptop, and tucked desk chair."""
    v0 = v_back if face_v_sign > 0 else v_back - desk_d
    v1 = v_back + desk_d if face_v_sign > 0 else v_back
    u0, u1 = u_ctr - desk_w * 0.5, u_ctr + desk_w * 0.5
    # Left leg panel + right 3-drawer pedestal
    g.add_oriented_box(origin, ux, uy, u0, u0 + 0.04, v0, v1, z0, z0 + 0.72, wood_mat)
    g.add_oriented_box(origin, ux, uy, u1 - 0.36, u1, v0 + 0.02, v1 - 0.02, z0, z0 + 0.72, wood_mat)
    # Tabletop
    g.add_oriented_box(origin, ux, uy, u0 - 0.02, u1 + 0.02, v0 - 0.01, v1 + 0.01, z0 + 0.72, z0 + 0.76, wood_mat)
    # 3-piece stand-mounted student desktop monitor + keyboard
    mv = v_back + face_v_sign * 0.16
    add_monitor_unit(g, origin, ux, uy, u_ctr, mv, face_v_sign, z0 + 0.76, width=0.42)
    # Study chair pulled slightly out in front of desk
    cv = v_back + face_v_sign * (desk_d + 0.24)
    g.add_oriented_box(origin, ux, uy, u_ctr - 0.22, u_ctr + 0.22, cv - 0.22, cv + 0.22, z0 + 0.43, z0 + 0.48, chair_mat)
    for du in (-0.18, 0.15):
        for dv in (-0.18, 0.15):
            g.add_oriented_box(origin, ux, uy, u_ctr + du, u_ctr + du + 0.035, cv + dv, cv + dv + 0.035, z0, z0 + 0.43, "MRDH_DarkBronze")
    bv = cv + face_v_sign * 0.19
    g.add_oriented_box(origin, ux, uy, u_ctr - 0.21, u_ctr + 0.21, bv - 0.03, bv + 0.03, z0 + 0.48, z0 + 0.84, chair_mat)


def add_sofa(g: MeshGroup, pos: Vector, facing_dir: Vector, z0: float,
             length: float = 2.15, depth: float = 0.86,
             fabric: str = "MRDH_SofaCream", accent: str = "MRDH_SofaGold"):
    """Mid-century modern lounge sofa with tapered walnut legs, armrests, seat & accent pillows."""
    f = Vector((facing_dir.x, facing_dir.y, 0.0)).normalized()
    r = Vector((f.y, -f.x, 0.0))
    hl, hd = length * 0.5, depth * 0.5
    # 4 tapered walnut legs
    for su in (-hl + 0.10, hl - 0.10):
        for sv in (-hd + 0.08, hd - 0.08):
            g.add_oriented_box(pos, r, f, su - 0.03, su + 0.03, sv - 0.03, sv + 0.03, z0, z0 + 0.16, "MRDH_Walnut")
    # Base plinth + seat cushions
    g.add_oriented_box(pos, r, f, -hl, hl, -hd, hd, z0 + 0.16, z0 + 0.30, "MRDH_Walnut")
    g.add_oriented_box(pos, r, f, -hl + 0.14, hl - 0.14, -hd + 0.16, hd, z0 + 0.30, z0 + 0.46, fabric)
    # Backrest
    g.add_oriented_box(pos, r, f, -hl, hl, -hd, -hd + 0.18, z0 + 0.30, z0 + 0.84, fabric)
    # Armrests
    g.add_oriented_box(pos, r, f, -hl, -hl + 0.14, -hd + 0.18, hd - 0.02, z0 + 0.30, z0 + 0.64, fabric)
    g.add_oriented_box(pos, r, f, hl - 0.14, hl, -hd + 0.18, hd - 0.02, z0 + 0.30, z0 + 0.64, fabric)
    # Decorative accent throw pillow(s): 1 centered pillow for armchairs, 2 end pillows for sofas (0 overlap!)
    pillow_xs = (0.0,) if length < 1.30 else (-hl + 0.34, hl - 0.34)
    for su in pillow_xs:
        g.add_oriented_box(pos, r, f, su - 0.16, su + 0.16, -hd + 0.19, -hd + 0.31, z0 + 0.46, z0 + 0.74, accent)


def add_armchair(g: MeshGroup, pos: Vector, facing_dir: Vector, z0: float,
                 fabric: str = "MRDH_SofaNavy"):
    add_sofa(g, pos, facing_dir, z0, length=0.88, depth=0.82, fabric=fabric, accent="MRDH_SofaCream")


def add_table(g: MeshGroup, x0: float, x1: float, y0: float, y1: float, z0: float,
              h: float = 0.75, top_mat: str = "MRDH_Walnut", leg_mat: str = "MRDH_DarkBronze"):
    g.add_world_box(x0, x1, y0, y1, z0 + h - 0.045, z0 + h, top_mat)
    inset = 0.08
    lw = 0.05
    for lx in (x0 + inset, x1 - inset - lw):
        for ly in (y0 + inset, y1 - inset - lw):
            g.add_world_box(lx, lx + lw, ly, ly + lw, z0, z0 + h - 0.045, leg_mat)


def add_dining_chair(g: MeshGroup, pos: Vector, facing_dir: Vector, z0: float,
                     seat_mat: str = "MRDH_SofaNavy"):
    f = Vector((facing_dir.x, facing_dir.y, 0.0)).normalized()
    r = Vector((f.y, -f.x, 0.0))
    for su in (-0.18, 0.15):
        for sv in (-0.18, 0.15):
            g.add_oriented_box(pos, r, f, su, su + 0.032, sv, sv + 0.032, z0, z0 + 0.44, "MRDH_DarkBronze")
    g.add_oriented_box(pos, r, f, -0.21, 0.21, -0.21, 0.21, z0 + 0.44, z0 + 0.48, seat_mat)
    g.add_oriented_box(pos, r, f, -0.20, 0.20, -0.21, -0.16, z0 + 0.48, z0 + 0.84, seat_mat)


def add_potted_plant(g: MeshGroup, x: float, y: float, z0: float, h: float = 1.35):
    """Natural architectural indoor plant: tapered 10-sided ceramic planter, rolled rim, soil bed,
    multi-stem woody trunks & 18 layered organically fanned foliage blades in two lush greens."""
    cx, cy = x, y
    n_seg = 10
    # Tapered ceramic planter vessel (bottom r=0.14 -> rim r=0.22, height 0.40 m) + rolled collar rim
    z_pot = z0 + 0.40
    r_bot, r_top, r_rim = 0.14, 0.21, 0.23
    ring_bot = [Vector((cx + r_bot * math.cos(2 * math.pi * i / n_seg), cy + r_bot * math.sin(2 * math.pi * i / n_seg), z0)) for i in range(n_seg)]
    ring_top = [Vector((cx + r_top * math.cos(2 * math.pi * i / n_seg), cy + r_top * math.sin(2 * math.pi * i / n_seg), z_pot - 0.04)) for i in range(n_seg)]
    ring_rim_b = [Vector((cx + r_rim * math.cos(2 * math.pi * i / n_seg), cy + r_rim * math.sin(2 * math.pi * i / n_seg), z_pot - 0.04)) for i in range(n_seg)]
    ring_rim_t = [Vector((cx + r_rim * math.cos(2 * math.pi * i / n_seg), cy + r_rim * math.sin(2 * math.pi * i / n_seg), z_pot)) for i in range(n_seg)]
    ring_in = [Vector((cx + (r_top - 0.025) * math.cos(2 * math.pi * i / n_seg), cy + (r_top - 0.025) * math.sin(2 * math.pi * i / n_seg), z_pot - 0.03)) for i in range(n_seg)]
    for i in range(n_seg):
        j = (i + 1) % n_seg
        g.add_quad(ring_bot[i], ring_bot[j], ring_top[j], ring_top[i], "MRDH_Planter")
        g.add_quad(ring_rim_b[i], ring_rim_b[j], ring_rim_t[j], ring_rim_t[i], "MRDH_Planter")
        g.add_quad(ring_rim_t[i], ring_rim_t[j], ring_in[j], ring_in[i], "MRDH_Planter")
    g.add_poly(list(reversed(ring_bot)), "MRDH_Planter")
    g.add_poly(ring_in, "MRDH_SoilDark")

    # Multi-stem woody trunks rising from soil bed
    p = Vector((cx, cy, 0.0))
    for dx, dy, sh in ((0.0, 0.0, h * 0.72), (0.045, 0.03, h * 0.58), (-0.04, 0.025, h * 0.52)):
        sp = Vector((cx + dx, cy + dy, 0.0))
        g.add_oriented_box(sp, Vector((1, 0, 0)), Vector((0, 1, 0)), -0.016, 0.016, -0.016, 0.016,
                           z_pot - 0.03, z0 + sh, "MRDH_Walnut")

    # 3 tiered rings of organically angled diamond/blade foliage fronds (18 distinct leaves!)
    tiers = [
        (z0 + h * 0.54, 0.30, 0.12, 7, 0.0, "MRDH_LeafDark"),
        (z0 + h * 0.72, 0.26, 0.14, 6, 0.45, "MRDH_LeafGreen"),
        (z0 + h * 0.88, 0.18, 0.13, 5, 0.90, "MRDH_LeafGreen"),
    ]
    for tz, rad, rise, cnt, ph, lmat in tiers:
        for k in range(cnt):
            ang = ph + 2.0 * math.pi * k / cnt
            ca, sa = math.cos(ang), math.sin(ang)
            tx, ty = -sa, ca
            p_base = Vector((cx + ca * 0.02, cy + sa * 0.02, tz - 0.02))
            p_mid_l = Vector((cx + ca * (rad * 0.55) + tx * 0.075, cy + sa * (rad * 0.55) + ty * 0.075, tz + rise * 0.75))
            p_mid_r = Vector((cx + ca * (rad * 0.55) - tx * 0.075, cy + sa * (rad * 0.55) - ty * 0.075, tz + rise * 0.75))
            p_tip = Vector((cx + ca * rad, cy + sa * rad, tz + rise * 0.35))
            # Double-sided leaf frond (top + slight thickness underneath)
            dz = Vector((0, 0, 0.012))
            g.add_quad(p_base + dz, p_mid_r + dz, p_tip + dz, p_mid_l + dz, lmat)
            g.add_quad(p_base, p_mid_l, p_tip, p_mid_r, lmat)


def add_bookcase(g: MeshGroup, x0: float, x1: float, y0: float, y1: float, z0: float, h: float = 1.95):
    """Real hollow open-front oak bookcase with recessed back panel, 4 shelves & varied individual books."""
    dx, dy = x1 - x0, y1 - y0
    # Carcass thickness
    ct = 0.036
    # Determine open front direction (for South/North walls dx > dy, open front faces -Y into lounge!)
    if dx >= dy:
        # Back panel on +Y side, left/right side panels, top/bottom + 4 shelves
        g.add_world_box(x0, x1, y1 - ct, y1, z0, z0 + h, "MRDH_Oak")
        g.add_world_box(x0, x0 + ct, y0, y1 - ct, z0, z0 + h, "MRDH_Oak")
        g.add_world_box(x1 - ct, x1, y0, y1 - ct, z0, z0 + h, "MRDH_Oak")
        g.add_world_box(x0 + ct, x1 - ct, y0, y1 - ct, z0, z0 + 0.08, "MRDH_Oak")
        g.add_world_box(x0 + ct, x1 - ct, y0, y1 - ct, z0 + h - ct, z0 + h, "MRDH_Oak")
        shelf_zs = [z0 + 0.08 + k * ((h - 0.12) / 5.0) for k in range(1, 5)]
        for sz in shelf_zs:
            g.add_world_box(x0 + ct, x1 - ct, y0 + 0.01, y1 - ct, sz - 0.026, sz, "MRDH_Oak")
        # Populate each shelf with varied vertical book clusters + occasional gaps & horizontal stacks!
        book_mats = ("MRDH_SofaNavy", "MRDH_SofaTerracotta", "MRDH_SofaSage", "MRDH_SofaGold", "MRDH_SofaCream", "MRDH_Walnut", "MRDH_BedTeal")
        base_zs = [z0 + 0.08] + shelf_zs
        for s_idx, bsz in enumerate(base_zs):
            bx = x0 + ct + 0.06
            b_k = 0
            while bx < x1 - ct - 0.14:
                # Occasional natural gap between book groups
                if (b_k + s_idx * 3) % 7 == 5:
                    bx += 0.16
                    b_k += 1
                    continue
                # Occasional horizontal stack of 2 books
                if (b_k + s_idx * 2) % 9 == 4 and bx + 0.24 < x1 - ct - 0.06:
                    bm1 = book_mats[(b_k + s_idx) % len(book_mats)]
                    bm2 = book_mats[(b_k + s_idx + 2) % len(book_mats)]
                    g.add_world_box(bx, bx + 0.21, y0 + 0.05, y1 - ct - 0.03, bsz, bsz + 0.042, bm1)
                    g.add_world_box(bx + 0.015, bx + 0.195, y0 + 0.06, y1 - ct - 0.04, bsz + 0.042, bsz + 0.080, bm2)
                    bx += 0.25
                    b_k += 1
                    continue
                bw = 0.042 + ((b_k * 17 + s_idx * 11) % 4) * 0.012
                bh = 0.20 + ((b_k * 23 + s_idx * 7) % 5) * 0.024
                bd_off = 0.04 + ((b_k * 13 + s_idx) % 3) * 0.022
                bm = book_mats[(b_k * 3 + s_idx * 2) % len(book_mats)]
                if bx + bw < x1 - ct - 0.04:
                    g.add_world_box(bx, bx + bw, y0 + bd_off, y1 - ct - 0.02, bsz, bsz + bh, bm)
                bx += bw + 0.008
                b_k += 1
    else:
        g.add_world_box(x0, x0 + ct, y0, y1, z0, z0 + h, "MRDH_Oak")
        g.add_world_box(x0 + ct, x1, y0, y0 + ct, z0, z0 + h, "MRDH_Oak")
        g.add_world_box(x0 + ct, x1, y1 - ct, y1, z0, z0 + h, "MRDH_Oak")
        g.add_world_box(x0 + ct, x1, y0 + ct, y1 - ct, z0, z0 + 0.08, "MRDH_Oak")
        g.add_world_box(x0 + ct, x1, y0 + ct, y1 - ct, z0 + h - ct, z0 + h, "MRDH_Oak")
        for k in range(1, 5):
            sz = z0 + 0.08 + k * ((h - 0.12) / 5.0)
            g.add_world_box(x0 + ct, x1 - 0.01, y0 + ct, y1 - ct, sz - 0.026, sz, "MRDH_Oak")


def add_fire_stair_door(g_furn: MeshGroup, g_glass: MeshGroup, origin: Vector,
                        run_dir: Vector, across_dir: Vector,
                        s_ctr: float, t0: float, t1: float, z_flr: float,
                        corr_dir_sign: float = -1.0):
    """Commercial double-leaf steel-framed fire stairwell door with vertical vision-glass lites,
    stainless kickplates, panic push-bar, corridor lever handles, and overhead door closers."""
    # Wrap-around commercial dark bronze steel frame (0.16 m deep spanning the 0.14 m wall cleanly)
    f_s0, f_s1 = s_ctr - 0.082, s_ctr + 0.082
    jf = 0.055
    z_top = z_flr + 2.18
    g_furn.add_oriented_box(origin, run_dir, across_dir, f_s0, f_s1, t0, t0 + jf, z_flr, z_top, "MRDH_DarkBronze")
    g_furn.add_oriented_box(origin, run_dir, across_dir, f_s0, f_s1, t1 - jf, t1, z_flr, z_top, "MRDH_DarkBronze")
    g_furn.add_oriented_box(origin, run_dir, across_dir, f_s0, f_s1, t0 + jf, t1 - jf, z_top - jf, z_top, "MRDH_DarkBronze")
    # Center meeting astragal strip
    tm = 0.5 * (t0 + t1)
    g_furn.add_oriented_box(origin, run_dir, across_dir, s_ctr - 0.028, s_ctr + 0.028, tm - 0.016, tm + 0.016, z_flr + 0.006, z_top - jf, "MRDH_DarkBronze")

    # Twin fire-rated door leaves with punched vertical vision glass lites!
    ds0, ds1 = s_ctr - 0.024, s_ctr + 0.024
    for leaf_idx, (la, lb) in enumerate(((t0 + jf + 0.004, tm - 0.020), (tm + 0.020, t1 - jf - 0.004))):
        lm = 0.5 * (la + lb)
        # Vision lite opening in upper half (0.20 m wide x 1.06 m tall, centered toward meeting stile)
        va = lm - 0.10
        vb = lm + 0.10
        vz0, vz1 = z_flr + 0.92, z_flr + 1.98
        # Bottom solid rail, top rail, left & right stiles around the punched vision lite
        g_furn.add_oriented_box(origin, run_dir, across_dir, ds0, ds1, la, lb, z_flr + 0.006, vz0, "MRDH_Oak")
        g_furn.add_oriented_box(origin, run_dir, across_dir, ds0, ds1, la, lb, vz1, z_top - jf - 0.004, "MRDH_Oak")
        g_furn.add_oriented_box(origin, run_dir, across_dir, ds0, ds1, la, va, vz0, vz1, "MRDH_Oak")
        g_furn.add_oriented_box(origin, run_dir, across_dir, ds0, ds1, vb, lb, vz0, vz1, "MRDH_Oak")
        # Metal vision-lite glazing bead frame + clear glass pane
        bt = 0.018
        g_furn.add_oriented_box(origin, run_dir, across_dir, ds0 - 0.006, ds1 + 0.006, va, va + bt, vz0, vz1, "MRDH_DarkBronze")
        g_furn.add_oriented_box(origin, run_dir, across_dir, ds0 - 0.006, ds1 + 0.006, vb - bt, vb, vz0, vz1, "MRDH_DarkBronze")
        g_furn.add_oriented_box(origin, run_dir, across_dir, ds0 - 0.006, ds1 + 0.006, va + bt, vb - bt, vz0, vz0 + bt, "MRDH_DarkBronze")
        g_furn.add_oriented_box(origin, run_dir, across_dir, ds0 - 0.006, ds1 + 0.006, va + bt, vb - bt, vz1 - bt, vz1, "MRDH_DarkBronze")
        g_glass.add_oriented_box(origin, run_dir, across_dir, s_ctr - 0.006, s_ctr + 0.006, va + bt, vb - bt, vz0 + bt, vz1 - bt, "MRDH_Glass")
        # Stainless bottom kickplate on corridor face (10 mm proud -> 0 SAT!)
        kc_a = s_ctr + corr_dir_sign * 0.025
        kc_b = s_ctr + corr_dir_sign * 0.036
        g_furn.add_oriented_box(origin, run_dir, across_dir, min(kc_a, kc_b), max(kc_a, kc_b),
                                la + 0.02, lb - 0.02, z_flr + 0.02, z_flr + 0.28, "MRDH_Stainless")
        # Corridor-side chrome vertical pull handle near meeting edge
        ht_u = (lb - 0.09) if leaf_idx == 0 else (la + 0.09)
        hc_a = s_ctr + corr_dir_sign * 0.024
        hc_b = s_ctr + corr_dir_sign * 0.072
        g_furn.add_oriented_box(origin, run_dir, across_dir, min(hc_a, hc_b), max(hc_a, hc_b),
                                ht_u - 0.012, ht_u + 0.012, z_flr + 0.94, z_flr + 0.965, "MRDH_Chrome")
        g_furn.add_oriented_box(origin, run_dir, across_dir, min(hc_a, hc_b), max(hc_a, hc_b),
                                ht_u - 0.012, ht_u + 0.012, z_flr + 1.18, z_flr + 1.205, "MRDH_Chrome")
        hb_a = s_ctr + corr_dir_sign * 0.056
        hb_b = s_ctr + corr_dir_sign * 0.074
        g_furn.add_oriented_box(origin, run_dir, across_dir, min(hb_a, hb_b), max(hb_a, hb_b),
                                ht_u - 0.014, ht_u + 0.014, z_flr + 0.94, z_flr + 1.205, "MRDH_Chrome")
        # Stairwell-side stainless horizontal panic push-bar
        pb_a = s_ctr - corr_dir_sign * 0.045
        pb_b = s_ctr - corr_dir_sign * 0.085
        g_furn.add_oriented_box(origin, run_dir, across_dir, min(pb_a, pb_b), max(pb_a, pb_b),
                                la + 0.08, lb - 0.08, z_flr + 0.96, z_flr + 1.02, "MRDH_Stainless")
        # Overhead hydraulic door closer box on corridor side
        cl_a = s_ctr + corr_dir_sign * 0.025
        cl_b = s_ctr + corr_dir_sign * 0.068
        g_furn.add_oriented_box(origin, run_dir, across_dir, min(cl_a, cl_b), max(cl_a, cl_b),
                                la + 0.06, la + 0.30, z_top - jf - 0.09, z_top - jf - 0.02, "MRDH_Stainless")


def add_stair_flight(g: MeshGroup, origin: Vector, run_dir: Vector, side_dir: Vector,
                     u0: float, u1: float, v0: float, v1: float, z_bot: float, z_top: float,
                     n_steps: int = 10):
    """Crisp architectural terrazzo/concrete stair flight with dark bronze side stringers & handrail."""
    run_len = u1 - u0
    rise = z_top - z_bot
    du = run_len / n_steps
    dz = rise / n_steps
    # Stepped concrete flights; cap top step 18 mm below z_top so upper flight never coplanar-clashes with next floor slab!
    for k in range(n_steps):
        su0 = u0 + k * du
        su1 = su0 + du
        sz1 = min(z_top - 0.018, z_bot + (k + 1) * dz)
        sz0 = max(z_bot, sz1 - dz - 0.14)
        g.add_oriented_box(origin, run_dir, side_dir, su0, su1, v0, v1, sz0, sz1, "MRDH_Concrete")
    # Stepped handrail posts along the open inner edge (v1)
    for k in (0, n_steps // 2, n_steps - 1):
        su = u0 + (k + 0.5) * du
        sz = z_bot + (k + 1) * dz
        g.add_oriented_box(origin, run_dir, side_dir, su - 0.02, su + 0.02, v1 - 0.05, v1 - 0.01, sz, sz + 0.92, "MRDH_DarkBronze")
    # Top continuous handrail bar (approximated in 3 clean stepped segments)
    for k in range(3):
        a = k / 3.0; b = (k + 1) / 3.0
        g.add_oriented_box(origin, run_dir, side_dir, u0 + a * run_len, u0 + b * run_len,
                           v1 - 0.06, v1, z_bot + (a + b) * 0.5 * rise + 0.90, z_bot + (a + b) * 0.5 * rise + 0.95,
                           "MRDH_DarkBronze")


# ==============================================================================
# 9. EXTERIOR ENVELOPE, WEST ENTRANCE PORCH & ROOFTOP MECHANICAL BUILDERS
# ==============================================================================
def compute_edge_openings(edge_idx: int, floor_idx: int, z_flr: float, z_clg: float) -> list[dict]:
    """Compute exact 1-to-1 aligned window & door openings for edge `edge_idx` on floor `floor_idx`."""
    oA = RING16[edge_idx]
    oB = RING16[(edge_idx + 1) % 16]
    L = (oB - oA).length
    z_win0 = z_flr + 0.88
    z_win1 = z_flr + 2.58
    z_tall0 = z_flr + 0.52
    z_tall1 = z_clg - 0.34
    ops: list[dict] = []

    # 1. WEST CENTRAL CORE WALL (Edge 0: v19 -> v04, L = 17.24 m)
    if edge_idx == 0:
        if floor_idx == 1:
            # Grand glazed West Main Entrance Storefront centered inside the 12.48 m covered porch!
            ops.append({"u0": 3.40, "u1": 13.84, "z0": z_flr, "z1": z_clg - 0.14, "kind": "storefront"})
        else:
            # Floors 2-4: 3 grand vertical lounge windows overlooking the West front lawn & Martin Jischke Dr
            for uc in (4.10, 8.62, 13.14):
                ops.append({"u0": uc - 1.65, "u1": uc + 1.65, "z0": z_tall0, "z1": z_tall1, "kind": "tall_window"})
        return ops

    # 2. SOUTH / EAST / NORTH CENTRAL CORE WALLS (Edges 4, 8, 12; L ≈ 24.0..25.0 m)
    if edge_idx in (4, 8, 12):
        # 5 generous rhythmic bays aligned cleanly with Main Lounge / Dining Cafe / Music-Media / Upper Study Lounges
        nbays = 5
        margin = 2.60
        usable = L - 2.0 * margin
        step = usable / nbays
        for k in range(nbays):
            uc = margin + (k + 0.5) * step
            if edge_idx == 8 and floor_idx == 1 and k == 2:
                # Center of East Ground Floor: recessed East Courtyard glazed double entry door!
                ops.append({"u0": uc - 1.25, "u1": uc + 1.25, "z0": z_flr, "z1": z_clg - 0.32, "kind": "door"})
            elif floor_idx == 1:
                # Large ground-floor picture windows for Main Lounge (South), Dining Cafe (East), Piano/Media (North)
                ops.append({"u0": uc - 1.38, "u1": uc + 1.38, "z0": z_tall0, "z1": z_tall1, "kind": "tall_window"})
            else:
                ops.append({"u0": uc - 1.25, "u1": uc + 1.25, "z0": z_win0, "z1": z_win1, "kind": "tall_window"})
        return ops

    # 3. WING OUTER END WALLS (Edges 2=SW, 6=SE, 10=NE, 14=NW; L ≈ 13.14..13.31 m)
    if edge_idx in (2, 6, 10, 14):
        uc = L * 0.5
        # Central stairwell vertical glazing (or Ground-floor recessed wing exit door!)
        if floor_idx == 1:
            ops.append({"u0": uc - 1.05, "u1": uc + 1.05, "z0": z_flr, "z1": z_clg - 0.32, "kind": "door"})
        else:
            ops.append({"u0": uc - 1.10, "u1": uc + 1.10, "z0": z_flr + 0.32, "z1": z_clg - 0.24, "kind": "stair_ribbon"})
        # Flanking end-of-wing corner room windows
        ops.append({"u0": 1.65, "u1": 3.55, "z0": z_win0, "z1": z_win1, "kind": "window"})
        ops.append({"u0": L - 3.55, "u1": L - 1.65, "z0": z_win0, "z1": z_win1, "kind": "window"})
        return ops

    # 4. LONG DIAGONAL WING FACADES (aligned 1-to-1 with WING_S_DIVS room bays!)
    t_hat = (oB - oA).normalized()
    for w in WINGS.values():
        if edge_idx in (w.edge_right, w.edge_left):
            # Place one crisp 1.98 m wide mid-century dorm window centered in EVERY bay 0..9!
            for b_idx in range(len(WING_S_DIVS) - 1):
                s_hi = WING_S_DIVS[b_idx]
                s_lo = WING_S_DIVS[b_idx + 1]
                s_mid = 0.5 * (s_hi + s_lo)
                # Project s_mid onto outer wall line oA -> oB
                p_est = w.st_to_world(s_mid, -6.5 if edge_idx == w.edge_right else +6.5, 0.0)
                u_mid = (p_est - oA).dot(t_hat)
                if 1.40 <= u_mid <= L - 1.40:
                    # Bathroom bays (8 & 9 on designated bathroom side) get slightly higher privacy sills (z_flr + 1.25)
                    is_bath_bay = (b_idx in (8, 9)) and (
                        (floor_idx >= 2 and edge_idx == w.edge_right)
                        or (floor_idx == 1 and w.name in ("SW", "NE") and edge_idx == w.edge_right)
                    )
                    zw0 = (z_flr + 1.25) if is_bath_bay else z_win0
                    ops.append({"u0": u_mid - 0.98, "u1": u_mid + 0.98, "z0": zw0, "z1": z_win1, "kind": "window"})
            return ops

    return ops


def build_west_entrance_porch_and_stoops(g_porch: MeshGroup):
    """Build the iconic 1-story West Main Entrance Porch (exact GIS v00-v01-v02-v03 footprint),
    front steps, 4 limestone piers, flat canopy with 3D 'MEREDITH HALL' signage, 6 Adirondack chairs,
    and modest concrete exit stoops at the 4 wing ends + East courtyard entry!"""
    # Exact GIS West porch corners:
    # v00 = (-834.316, -114.872), v01 = (-837.213, -114.881)
    # v02 = (-837.184, -127.360), v03 = (-834.348, -127.342)
    p_n_in, p_n_out, p_s_out, p_s_in = PORCH_RING4
    porch_front_mid = 0.5 * (p_n_out + p_s_out)
    # Local porch frame: uy = North along porch front (v02 -> v01), ux = West outward!
    uy = (p_n_out - p_s_out).normalized()       # ~ (0, +1)
    ux = Vector((-uy.y, uy.x, 0.0)).normalized()  # ~ (-1, 0) West outward!
    porch_w = (p_n_out - p_s_out).length        # 12.48 m
    porch_d = 2.86                              # depth from front edge back to main West wall (stops 2 cm short -> 0 SAT!)

    # 1. Porch terrace deck & limestone plinth (exact GIS footprint v00..v03!)
    # Shift inner edge 0.015 m west of main West plinth (-0.035 m) so ZERO coplanar overlap!
    porch_base_ring = [
        p_n_in + ux * 0.095,
        p_n_out,
        p_s_out,
        p_s_in + ux * 0.095,
    ]
    g_porch.add_prism(porch_base_ring, Z_BASE, 0.14, "MRDH_Limestone")
    g_porch.add_prism(porch_base_ring, 0.14, 0.22, "MRDH_Concrete")

    # Broad limestone front entrance steps descending West toward the front lawn (centered on porch, 6.2 m wide)
    g_porch.add_oriented_box(porch_front_mid, ux, uy, 0.00, 0.42, -3.10, 3.10, Z_BASE, 0.11, "MRDH_Limestone")
    g_porch.add_oriented_box(porch_front_mid, ux, uy, 0.42, 0.86, -3.10, 3.10, Z_BASE, 0.02, "MRDH_Concrete")
    # Flanking low brick/limestone porch cheek walls on N and S ends of porch (stopped cleanly behind outer pier at -0.59 -> 0 SAT!)
    for side in (-1.0, 1.0):
        yc = side * (porch_w * 0.5 - 0.18)
        g_porch.add_oriented_box(porch_front_mid, ux, uy, -porch_d + 0.06, -0.59, yc - 0.16, yc + 0.16, 0.22, 0.92, "MRDH_Brick")
        g_porch.add_oriented_box(porch_front_mid, ux, uy, -porch_d + 0.04, -0.58, yc - 0.20, yc + 0.20, 0.92, 1.02, "MRDH_Limestone")

    # 2. Four Tall Mid-Century Indiana Limestone Porch Piers along front edge (X = -837.2)
    pier_ys = (-porch_w * 0.5 + 0.34, -2.55, 2.55, porch_w * 0.5 - 0.34)
    for py in pier_ys:
        # Pier base block
        g_porch.add_oriented_box(porch_front_mid, ux, uy, -0.58, -0.02, py - 0.28, py + 0.28, 0.22, 0.52, "MRDH_Limestone")
        # Pier shaft
        g_porch.add_oriented_box(porch_front_mid, ux, uy, -0.52, -0.08, py - 0.22, py + 0.22, 0.52, 3.56, "MRDH_Limestone")

    # 3. Cantilevered Flat Limestone & Dark Bronze Entrance Canopy (Z = 3.56 .. 4.10 m)
    # Recessed warm soffit panel
    g_porch.add_oriented_box(porch_front_mid, ux, uy, -porch_d + 0.06, 0.28, -porch_w * 0.5 - 0.12, porch_w * 0.5 + 0.12,
                             3.56, 3.66, "MRDH_Ceiling")
    # Main Indiana limestone canopy fascia band
    g_porch.add_oriented_box(porch_front_mid, ux, uy, -porch_d + 0.06, 0.34, -porch_w * 0.5 - 0.16, porch_w * 0.5 + 0.16,
                             3.66, 4.00, "MRDH_Limestone")
    # Crisp dark bronze drip-edge coping + flat EPDM top roof membrane (visible from F2-F4 overlook lounges!)
    g_porch.add_oriented_box(porch_front_mid, ux, uy, -porch_d + 0.06, 0.38, -porch_w * 0.5 - 0.20, porch_w * 0.5 + 0.20,
                             4.00, 4.08, "MRDH_DarkBronze")
    g_porch.add_oriented_box(porch_front_mid, ux, uy, -porch_d + 0.12, 0.26, -porch_w * 0.5 - 0.08, porch_w * 0.5 + 0.08,
                             4.08, 4.12, "MRDH_RoofEPDM")

    # 4. Crisp 3D Mesh Lettering "MEREDITH HALL" centered on West Porch Canopy Fascia (0 external fonts!)
    # Standing West looking East (+X) at the West facade, viewer's right is South (-uy), outward normal is West (+ux)!
    sign_origin = porch_front_mid + ux * 0.34
    add_mesh_text(g_porch, "MEREDITH HALL", sign_origin, -uy, ux, z_center=3.83,
                  char_h=0.22, depth=0.025, mat_name="MRDH_DarkBronze")

    # 5. Recessed Porch Canopy Downlights (physical fixtures + invisible warm exterior entry lights)
    for ly in (-4.0, -1.4, 1.4, 4.0):
        lp = porch_front_mid + ux * (-1.25) + uy * ly
        add_ceiling_light(g_porch, f"LT_Porch_{ly:+.1f}", lp, 3.56, power=95.0, size=(0.45, 0.45),
                          color=(1.0, 0.92, 0.80), kind="drum")

    # 6. Six Iconic Meredith Hall Adirondack Chairs cleanly centered in North & South bays (41 cm clear of inner piers -> ZERO collision!)
    for cy, cmat in (
        (-5.04, "MRDH_PorchWhite"), (-4.30, "MRDH_PurdueGold"), (-3.56, "MRDH_PorchWhite"),
        ( 3.56, "MRDH_PorchWhite"), ( 4.30, "MRDH_PurdueGold"), ( 5.04, "MRDH_PorchWhite"),
    ):
        cpos = porch_front_mid + ux * (-1.05) + uy * cy
        add_adirondack_chair(g_porch, cpos, ux, 0.22, mat_name=cmat)

    # 7. Four Wing-End Exit Stoops + Modest Bronze Canopies + East Courtyard Entry Canopy
    for edge_idx in (2, 6, 10, 14, 8):
        oA = RING16[edge_idx]
        oB = RING16[(edge_idx + 1) % 16]
        t_hat = (oB - oA).normalized()
        n_out = Vector((t_hat.y, -t_hat.x, 0.0)).normalized()
        mid = 0.5 * (oA + oB)
        w_stoop = 3.20 if edge_idx != 8 else 4.20
        d_stoop = 1.65 if edge_idx != 8 else 2.10
        # Stoop landing + low step (inset 0.055 m outward from plinth so 0 SAT overlap!)
        g_porch.add_oriented_box(mid, t_hat, n_out, -w_stoop * 0.5, w_stoop * 0.5, 0.055, d_stoop, Z_BASE, 0.20, "MRDH_Concrete")
        g_porch.add_oriented_box(mid, t_hat, n_out, -w_stoop * 0.5, w_stoop * 0.5, d_stoop, d_stoop + 0.42, Z_BASE, 0.09, "MRDH_Limestone")
        # Cantilevered flat mid-century metal & limestone door awning
        g_porch.add_oriented_box(mid, t_hat, n_out, -w_stoop * 0.52, w_stoop * 0.52, 0.045, d_stoop + 0.15, 3.36, 3.54, "MRDH_DarkBronze")
        # Pair of slender steel support rods/columns at outer awning corners
        for sx in (-w_stoop * 0.44, w_stoop * 0.44):
            g_porch.add_oriented_box(mid, t_hat, n_out, sx - 0.05, sx + 0.05, d_stoop - 0.18, d_stoop - 0.08, 0.20, 3.36, "MRDH_DarkBronze")


def build_roof_and_mechanical(g_roof: MeshGroup):
    """Build flat EPDM roof deck, brick parapet walls, limestone coping, central brick elevator/stair
    penthouse, 4 wing-end stair/vent bulkheads, and rooftop HVAC equipment."""
    # 1. Main Roof Deck Slab (Z = 14.02 .. 14.30 m) inside outer walls
    roof_ring = offset_ring_inward(RING16, 0.30)
    g_roof.add_prism(roof_ring, 14.04, Z_ROOF_DECK, "MRDH_RoofEPDM")

    # 2. Continuous Perimeter Brick Parapet (Z = 14.30 .. 15.14 m) + Limestone Coping (15.14 .. 15.30 m)
    par_in = offset_ring_inward(RING16, 0.34)
    cop_out = offset_ring_inward(RING16, -0.045)
    cop_in = offset_ring_inward(RING16, 0.39)
    for i in range(16):
        j = (i + 1) % 16
        g_roof.add_wall_quad_prism(RING16[i], RING16[j], par_in[i], par_in[j],
                                   Z_ROOF_DECK, Z_PARAPET_BRICK, "MRDH_Brick",
                                   cap_start=False, cap_end=False)
        g_roof.add_wall_quad_prism(cop_out[i], cop_out[j], cop_in[i], cop_in[j],
                                   Z_PARAPET_BRICK, Z_PARAPET_TOP, "MRDH_Limestone",
                                   cap_start=False, cap_end=False)

    # 3. Central Brick Elevator Machine Room & Central Stair Penthouse (centered over core X=-818.6..-810.4, Y=-125.4..-116.8)
    px0, px1, py0, py1 = -818.6, -810.4, -125.4, -116.8
    g_roof.add_world_box(px0, px1, py0, py1, Z_ROOF_DECK, Z_PENTHOUSE_TOP - 0.16, "MRDH_Brick")
    g_roof.add_world_box(px0 - 0.08, px1 + 0.08, py0 - 0.08, py1 + 0.08,
                         Z_PENTHOUSE_TOP - 0.16, Z_PENTHOUSE_TOP, "MRDH_Limestone")
    g_roof.add_world_box(px0 + 0.10, px1 - 0.10, py0 + 0.10, py1 - 0.10,
                         Z_PENTHOUSE_TOP, Z_PENTHOUSE_TOP + 0.03, "MRDH_RoofEPDM")

    # 3D Multi-Slat Recessed Mechanical Intake Louver Banks on West & East Penthouse Walls (0 SAT!)
    ly0, ly1 = py0 + 1.75, py1 - 1.75
    lz0, lz1 = Z_ROOF_DECK + 0.65, Z_PENTHOUSE_TOP - 0.52
    for side_x, sgn in ((px0, -1.0), (px1, 1.0)):
        # Dark recessed louver plenum backing (10 mm proud of brick)
        bx0, bx1 = min(side_x + sgn * 0.008, side_x + sgn * 0.024), max(side_x + sgn * 0.008, side_x + sgn * 0.024)
        g_roof.add_world_box(bx0, bx1, ly0 + 0.06, ly1 - 0.06, lz0 + 0.06, lz1 - 0.06, "MRDH_DarkBronze")
        # 4-sided perimeter metal louver frame (68 mm deep)
        fx0, fx1 = min(side_x + sgn * 0.008, side_x + sgn * 0.076), max(side_x + sgn * 0.008, side_x + sgn * 0.076)
        g_roof.add_world_box(fx0, fx1, ly0, ly1, lz0, lz0 + 0.06, "MRDH_MetalVent")
        g_roof.add_world_box(fx0, fx1, ly0, ly1, lz1 - 0.06, lz1, "MRDH_MetalVent")
        g_roof.add_world_box(fx0, fx1, ly0, ly0 + 0.06, lz0 + 0.06, lz1 - 0.06, "MRDH_MetalVent")
        g_roof.add_world_box(fx0, fx1, ly1 - 0.06, ly1, lz0 + 0.06, lz1 - 0.06, "MRDH_MetalVent")
        # Center vertical mullion + 7 distinct 3D horizontal louver blades (12 mm clear of backing -> 0 SAT!)
        ym = 0.5 * (ly0 + ly1)
        mx0, mx1 = min(side_x + sgn * 0.036, side_x + sgn * 0.076), max(side_x + sgn * 0.036, side_x + sgn * 0.076)
        g_roof.add_world_box(mx0, mx1, ym - 0.03, ym + 0.03, lz0 + 0.06, lz1 - 0.06, "MRDH_MetalVent")
        sx0, sx1 = min(side_x + sgn * 0.036, side_x + sgn * 0.072), max(side_x + sgn * 0.036, side_x + sgn * 0.072)
        n_slats = 7
        for k in range(n_slats):
            sz = lz0 + 0.14 + k * ((lz1 - lz0 - 0.28) / max(1, n_slats - 1))
            g_roof.add_world_box(sx0, sx1, ly0 + 0.06, ym - 0.03, sz - 0.022, sz + 0.022, "MRDH_MetalVent")
            g_roof.add_world_box(sx0, sx1, ym + 0.03, ly1 - 0.06, sz - 0.022, sz + 0.022, "MRDH_MetalVent")

    # Framed Steel Penthouse Roof Access Door + Concrete Threshold + Rain Hood on North Wall
    dx0, dx1 = -813.45, -812.25
    g_roof.add_world_box(dx0 - 0.10, dx1 + 0.10, py1 + 0.008, py1 + 0.55, Z_ROOF_DECK, Z_ROOF_DECK + 0.08, "MRDH_Concrete")
    g_roof.add_world_box(dx0 - 0.06, dx0, py1 + 0.008, py1 + 0.075, Z_ROOF_DECK + 0.08, Z_ROOF_DECK + 2.16, "MRDH_DarkBronze")
    g_roof.add_world_box(dx1, dx1 + 0.06, py1 + 0.008, py1 + 0.075, Z_ROOF_DECK + 0.08, Z_ROOF_DECK + 2.16, "MRDH_DarkBronze")
    g_roof.add_world_box(dx0 - 0.06, dx1 + 0.06, py1 + 0.008, py1 + 0.075, Z_ROOF_DECK + 2.10, Z_ROOF_DECK + 2.16, "MRDH_DarkBronze")
    g_roof.add_world_box(dx0, dx1, py1 + 0.012, py1 + 0.056, Z_ROOF_DECK + 0.08, Z_ROOF_DECK + 2.10, "MRDH_MetalVent")
    g_roof.add_world_box(dx0 + 0.42, dx1 - 0.42, py1 + 0.058, py1 + 0.070, Z_ROOF_DECK + 1.32, Z_ROOF_DECK + 1.88, "MRDH_ScreenDark")
    g_roof.add_world_box(dx1 - 0.18, dx1 - 0.06, py1 + 0.060, py1 + 0.115, Z_ROOF_DECK + 0.98, Z_ROOF_DECK + 1.03, "MRDH_Chrome")
    g_roof.add_world_box(dx0 - 0.14, dx1 + 0.14, py1 + 0.008, py1 + 0.48, Z_ROOF_DECK + 2.16, Z_ROOF_DECK + 2.24, "MRDH_DarkBronze")

    # Penthouse Rooftop Access Hatch + Twin Gooseneck Exhaust Vents on top of Penthouse Roof
    hx0, hx1, hy0, hy1 = -816.8, -815.6, -120.2, -119.0
    g_roof.add_world_box(hx0, hx1, hy0, hy1, Z_PENTHOUSE_TOP + 0.03, Z_PENTHOUSE_TOP + 0.34, "MRDH_MetalVent")
    g_roof.add_world_box(hx0 - 0.06, hx1 + 0.06, hy0 - 0.06, hy1 + 0.06, Z_PENTHOUSE_TOP + 0.34, Z_PENTHOUSE_TOP + 0.42, "MRDH_DarkBronze")
    for vx in (-813.8, -812.0):
        g_roof.add_world_box(vx - 0.22, vx + 0.22, -123.6, -123.16, Z_PENTHOUSE_TOP + 0.03, Z_PENTHOUSE_TOP + 0.56, "MRDH_MetalVent")
        g_roof.add_world_box(vx - 0.28, vx + 0.28, -123.66, -123.10, Z_PENTHOUSE_TOP + 0.56, Z_PENTHOUSE_TOP + 0.66, "MRDH_DarkBronze")

    # 4. Two Symmetrical Rooftop Air-Handling Units (North & South of central penthouse) w/ 3D Louvers, Fan Shrouds & Ductwork!
    for ahu_idx, (uy_a, uy_b) in enumerate(((-136.5, -131.8), (-110.2, -105.5))):
        ax0, ax1 = -820.2, -810.8
        ay0, ay1 = uy_a + 0.25, uy_b - 0.25
        az0, az1 = Z_ROOF_DECK + 0.24, Z_ROOF_DECK + 1.48
        g_roof.add_world_box(-820.5, -810.5, uy_a, uy_b, Z_ROOF_DECK, az0, "MRDH_Concrete")
        g_roof.add_world_box(ax0, ax1, ay0, ay1, az0, az1, "MRDH_MetalVent")
        g_roof.add_world_box(ax0 - 0.05, ax1 + 0.05, ay0 - 0.05, ay1 + 0.05, az1, az1 + 0.08, "MRDH_DarkBronze")
        # 3D Multi-Slat Intake Louver Banks on outer long face of each AHU (inner face connects cleanly to penthouse ducts -> 0 SAT!)
        outer_face, outer_sgn = (ay0, -1.0) if ahu_idx == 0 else (ay1, 1.0)
        for sy_face, sgn in ((outer_face, outer_sgn),):
            ly_b0, ly_b1 = min(sy_face + sgn * 0.008, sy_face + sgn * 0.024), max(sy_face + sgn * 0.008, sy_face + sgn * 0.024)
            ly_s0, ly_s1 = min(sy_face + sgn * 0.036, sy_face + sgn * 0.072), max(sy_face + sgn * 0.036, sy_face + sgn * 0.072)
            # Two louver banks per side + service access door panel between them
            for lx0, lx1 in ((-819.5, -816.2), (-814.8, -811.5)):
                g_roof.add_world_box(lx0, lx1, ly_b0, ly_b1, az0 + 0.16, az1 - 0.16, "MRDH_DarkBronze")
                for k in range(5):
                    sz = az0 + 0.24 + k * 0.19
                    g_roof.add_world_box(lx0 + 0.04, lx1 - 0.04, ly_s0, ly_s1, sz - 0.020, sz + 0.020, "MRDH_MetalVent")
            # Service panel frame & latch in center
            g_roof.add_world_box(-815.9, -815.1, ly_b0, ly_b1, az0 + 0.12, az1 - 0.12, "MRDH_DarkBronze")
            g_roof.add_world_box(-815.82, -815.18, ly_s0, ly_s1, az0 + 0.18, az1 - 0.18, "MRDH_Stainless")
        # Twin Rooftop Condenser Exhaust Fan Shrouds + Dark Fan Wells + Protective Cross Grilles!
        ay_mid = 0.5 * (ay0 + ay1)
        for fx in (-817.6, -813.4):
            fz0 = az1 + 0.08
            # Outer metal fan shroud collar (1.30 m x 1.30 m x 0.36 m)
            g_roof.add_world_box(fx - 0.65, fx + 0.65, ay_mid - 0.65, ay_mid + 0.65, fz0, fz0 + 0.34, "MRDH_MetalVent")
            # Dark interior fan well
            g_roof.add_world_box(fx - 0.54, fx + 0.54, ay_mid - 0.54, ay_mid + 0.54, fz0 + 0.34, fz0 + 0.365, "MRDH_DarkBronze")
            # Protective 3D cross grille bars over fan opening
            for g_off in (-0.34, 0.0, 0.34):
                g_roof.add_world_box(fx + g_off - 0.02, fx + g_off + 0.02, ay_mid - 0.58, ay_mid + 0.58, fz0 + 0.365, fz0 + 0.40, "MRDH_Stainless")
                g_roof.add_world_box(fx - 0.58, fx + 0.58, ay_mid + g_off - 0.02, ay_mid + g_off + 0.02, fz0 + 0.365, fz0 + 0.40, "MRDH_Stainless")
        # Connecting Insulated Supply & Return Sheet-Metal Ductwork into Central Brick Penthouse!
        dy_start = ay1 if ahu_idx == 0 else py1
        dy_end = py0 if ahu_idx == 0 else ay0
        for dx_duct in (-816.8, -814.2):
            g_roof.add_world_box(dx_duct - 0.42, dx_duct + 0.42, dy_start + 0.01, dy_end - 0.01, Z_ROOF_DECK + 0.38, Z_ROOF_DECK + 1.08, "MRDH_MetalVent")
            # Concrete pipe sleeper support midway along duct run
            ym_d = 0.5 * (dy_start + dy_end)
            g_roof.add_world_box(dx_duct - 0.50, dx_duct + 0.50, ym_d - 0.16, ym_d + 0.16, Z_ROOF_DECK, Z_ROOF_DECK + 0.38, "MRDH_Concrete")

    # 5. Twelve Wing Rooftop Louvered Exhaust Hoods along the 4 Diagonal Wings
    for w in WINGS.values():
        for sv in (-5.5, -18.5, -31.5):
            vc = w.st_to_world(sv, 0.0, 0.0)
            g_roof.add_oriented_box(vc, w.s_dir, w.t_dir, -0.72, 0.72, -0.72, 0.72, Z_ROOF_DECK, Z_ROOF_DECK + 0.22, "MRDH_Concrete")
            g_roof.add_oriented_box(vc, w.s_dir, w.t_dir, -0.58, 0.58, -0.58, 0.58, Z_ROOF_DECK + 0.22, Z_ROOF_DECK + 0.52, "MRDH_MetalVent")
            # Recessed dark louver neck collar
            g_roof.add_oriented_box(vc, w.s_dir, w.t_dir, -0.52, 0.52, -0.52, 0.52, Z_ROOF_DECK + 0.52, Z_ROOF_DECK + 0.78, "MRDH_DarkBronze")
            # Overhanging mushroom exhaust hood cap
            g_roof.add_oriented_box(vc, w.s_dir, w.t_dir, -0.76, 0.76, -0.76, 0.76, Z_ROOF_DECK + 0.78, Z_ROOF_DECK + 0.96, "MRDH_MetalVent")
            g_roof.add_oriented_box(vc, w.s_dir, w.t_dir, -0.68, 0.68, -0.68, 0.68, Z_ROOF_DECK + 0.96, Z_ROOF_DECK + 1.04, "MRDH_DarkBronze")


# ==============================================================================
# 10. COMPLETE 4-FLOOR INTERIOR ARCHITECTURAL & FURNISHING BUILDERS
# ==============================================================================
QUILT_PALETTE = (
    "MRDH_SofaNavy", "MRDH_BedBlush", "MRDH_SofaSage",
    "MRDH_SofaGold", "MRDH_BedTeal", "MRDH_SofaTerracotta",
)


def build_wing_interior_floor(
    g_int: MeshGroup,
    g_furn: MeshGroup,
    g_ceil: MeshGroup,
    g_glass: MeshGroup,
    w: WingFrame,
    floor_idx: int,
    z_flr: float,
    z_clg: float,
):
    """Build complete double-loaded residential corridor, wing-end U-stairwell, 2 end rooms,
    18 side bays (furnished traditional double dorm rooms, communal wing bathroom, F1 laundry/lab/lounge),
    plus native invisible ceiling lights for Wing `w` on Floor `floor_idx`."""
    z_fin = z_flr + 0.014  # Finish floor top (14 mm above structural terrazzo/concrete slab -> 0 SAT!)
    s_start = WING_S_DIVS[-1]  # -37.70 (core junction)
    s_end = WING_S_DIVS[0]     # -0.36 (end wall inner face)
    s_stair = WING_S_DIVS[1]   # -4.40 (end stairwell cross-wall)
    ht = INT_WALL_T * 0.5      # 0.07 m half-partition thickness

    # 1. Corridor Carpet Runner along the entire wing (-37.70 to stairwell cross-wall, cleanly clear of partition!)
    g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, s_start + ht + 0.01, s_stair - ht - 0.01,
                           -CORR_HALF_W + 0.14, CORR_HALF_W - 0.14,
                           z_flr, z_fin, "MRDH_CorridorCarpet")

    # 2. Corridor Side Walls (t = -CORR_HALF_W and t = +CORR_HALF_W) with punched door openings into every room!
    for side in (-1.0, 1.0):
        tv_in = side * CORR_HALF_W
        tv_out = side * (CORR_HALF_W + INT_WALL_T)
        tv0, tv1 = min(tv_in, tv_out), max(tv_in, tv_out)

        # Build wall segment by segment for bays 1..9
        for b_idx in range(1, len(WING_S_DIVS) - 1):
            s_hi = WING_S_DIVS[b_idx]
            s_lo = WING_S_DIVS[b_idx + 1]
            # Check if this bay is part of a merged 2-bay amenity (bays 8 & 9): only put one door in bay 8
            is_merged_bay9 = (b_idx == 9) and (
                (floor_idx >= 2 and side < 0)
                or (floor_idx == 1 and w.name in ("SW", "NE") and side < 0)
                or (floor_idx == 1 and w.name == "NW")
                or (floor_idx == 1 and w.name == "SE" and side > 0)
            )
            if is_merged_bay9:
                # Solid corridor wall segment + clean white baseboard on corridor face (12 mm proud -> 0 SAT!)
                g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, s_lo, s_hi, tv0, tv1, z_flr, z_clg, "MRDH_Plaster")
                bb_a, bb_b = min(tv_in, tv_in - side * 0.014), max(tv_in, tv_in - side * 0.014)
                g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, s_lo + 0.01, s_hi - 0.01, bb_a, bb_b, z_fin, z_fin + 0.11, "MRDH_Baseboard")
            else:
                # For 2-bay suites (Restroom, Laundry, CompLab), place doorway near outer Bay 8 end (s=-31.18) leaving 1.87 m clear entry!
                is_end_door = (b_idx == 8) and (
                    (floor_idx >= 2 and side < 0)
                    or (floor_idx == 1 and w.name in ("SW", "NE") and side < 0)
                    or (floor_idx == 1 and w.name == "NW")
                )
                ds_mid = (s_hi - 0.88) if is_end_door else (s_lo + 1.05)
                ds0, ds1 = ds_mid - 0.48, ds_mid + 0.48
                g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, s_lo, ds0, tv0, tv1, z_flr, z_clg, "MRDH_Plaster")
                g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, ds1, s_hi, tv0, tv1, z_flr, z_clg, "MRDH_Plaster")
                g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, ds0, ds1, tv0, tv1, z_flr + 2.16, z_clg, "MRDH_Plaster")
                # Corridor baseboards cleanly segmented between doorways
                bb_a, bb_b = min(tv_in, tv_in - side * 0.014), max(tv_in, tv_in - side * 0.014)
                if ds0 > s_lo + 0.04:
                    g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, s_lo + 0.01, ds0 - 0.01, bb_a, bb_b, z_fin, z_fin + 0.11, "MRDH_Baseboard")
                if s_hi > ds1 + 0.04:
                    g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, ds1 + 0.01, s_hi - 0.01, bb_a, bb_b, z_fin, z_fin + 0.11, "MRDH_Baseboard")
                # Oak door frame & closed/ajar wooden dorm door (leave lounge/laundry/lab doors open for vista!)
                is_open_door = (floor_idx == 1 and w.name in ("NW", "SE") and b_idx == 8)
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, ds0, ds0 + 0.045, tv0 - 0.01, tv1 + 0.01, z_flr, z_flr + 2.16, "MRDH_Oak")
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, ds1 - 0.045, ds1, tv0 - 0.01, tv1 + 0.01, z_flr, z_flr + 2.16, "MRDH_Oak")
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, ds0, ds1, tv0 - 0.01, tv1 + 0.01, z_flr + 2.12, z_flr + 2.16, "MRDH_Oak")
                if not is_open_door:
                    tm = 0.5 * (tv0 + tv1)
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, ds0 + 0.045, ds1 - 0.045, tm - 0.022, tm + 0.022, z_flr + 0.005, z_flr + 2.12, "MRDH_Oak")
                    # Slim flush eye-level brass room-number plaque (ONLY 10 mm proud of corridor door face!)
                    pl_a = tm - side * 0.024
                    pl_b = tm - side * 0.034
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, ds_mid - 0.075, ds_mid + 0.075,
                                            min(pl_a, pl_b), max(pl_a, pl_b), z_flr + 1.54, z_flr + 1.62, "MRDH_Brass")
                    # Proper side-mounted metallic lever handles on BOTH corridor & room interior faces!
                    hs = ds1 - 0.13
                    for h_sgn in (-1.0, 1.0):
                        # Escutcheon backplate (10 mm proud)
                        ea = tm + h_sgn * 0.024
                        eb = tm + h_sgn * 0.035
                        g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, hs - 0.024, hs + 0.024,
                                                min(ea, eb), max(ea, eb), z_flr + 0.92, z_flr + 1.05, "MRDH_Chrome")
                        # Spindle stem
                        sa_h = tm + h_sgn * 0.035
                        sb_h = tm + h_sgn * 0.070
                        g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, hs - 0.012, hs + 0.012,
                                                min(sa_h, sb_h), max(sa_h, sb_h), z_flr + 0.972, z_flr + 0.998, "MRDH_Chrome")
                        # Horizontal metallic lever grip pointing inward toward door center
                        la_h = tm + h_sgn * 0.056
                        lb_h = tm + h_sgn * 0.076
                        g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, hs - 0.125, hs + 0.012,
                                                min(la_h, lb_h), max(la_h, lb_h), z_flr + 0.972, z_flr + 0.998, "MRDH_Chrome")

    # 3. Cross-Partitions between bays (meeting the EXACT inner exterior wall!)
    for d_idx, sv in enumerate(WING_S_DIVS[1:]):  # s = -4.40 down to -37.70
        for side in (-1.0, 1.0):
            # Skip internal partition between bay 8 & bay 9 when merged into a 2-bay bathroom/laundry/lab/lounge!
            if d_idx == 8:
                is_merged = (
                    (floor_idx >= 2 and side < 0)
                    or (floor_idx == 1 and w.name in ("SW", "NE") and side < 0)
                    or (floor_idx == 1 and w.name == "NW")
                    or (floor_idx == 1 and w.name == "SE" and side > 0)
                )
                if is_merged:
                    continue
            tw = w.t_right_inner(sv) if side < 0 else w.t_left_inner(sv)
            t_corr_outer = side * (CORR_HALF_W + INT_WALL_T)
            t0, t1 = min(tw, t_corr_outer), max(tw, t_corr_outer)
            # Inset 2 mm from exterior wall inner face to avoid any corner sliver
            if side < 0:
                t0 += 0.004
            else:
                t1 -= 0.004
            g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sv - ht, sv + ht, t0, t1, z_flr, z_clg, "MRDH_Plaster")

    # 4. Wing-End Egress Stairwell Enclosure & U-Return Flights (Bay 0 center: s = -4.40 .. -0.36, t = -1.65 .. +1.65)
    # Side walls separating stairwell from the 2 end corner rooms
    for side in (-1.0, 1.0):
        t_st = side * 1.65
        g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, s_stair, s_end - 0.005,
                               t_st - ht, t_st + ht, z_flr, z_clg, "MRDH_Plaster")
    # Stairwell cross-wall at s = -4.40 with framed double-leaf commercial vision-glass fire doors!
    g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, s_stair - ht, s_stair + ht, -1.65, -0.72, z_flr, z_clg, "MRDH_Plaster")
    g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, s_stair - ht, s_stair + ht, 0.72, 1.65, z_flr, z_clg, "MRDH_Plaster")
    g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, s_stair - ht, s_stair + ht, -0.72, 0.72, z_flr + 2.18, z_clg, "MRDH_Plaster")
    add_fire_stair_door(g_furn, g_glass, w.tip_mid, w.s_dir, w.t_dir, s_stair, -0.72, 0.72, z_flr, corr_dir_sign=-1.0)
    # Stairwell flights connecting floor_idx -> floor_idx + 1 (floors 1, 2, 3)
    if floor_idx < 4:
        z_next = FLOOR_SPECS[floor_idx][2]
        z_mid = 0.5 * (z_flr + z_next)
        # Mid landing near exterior end wall (s = -1.55 .. -0.45, clear of glass!)
        g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, -1.55, -0.46, -1.52, 1.52, z_mid - 0.16, z_mid, "MRDH_Concrete")
        # Lower flight rising toward end wall (t = -1.50 .. -0.15)
        add_stair_flight(g_int, w.tip_mid, w.s_dir, w.t_dir, -3.90, -1.55, -1.50, -0.15, z_flr, z_mid, n_steps=8)
        # Upper flight rising back toward corridor (t = +0.15 .. +1.50)
        add_stair_flight(g_int, w.tip_mid, -w.s_dir, -w.t_dir, 1.55, 3.90, -1.50, -0.15, z_mid, z_next, n_steps=8)
    # Stairwell ceiling light
    add_ceiling_light(g_ceil, f"LT_{w.name}_F{floor_idx}_Stair", w.st_to_world(-2.40, 0.0), z_clg,
                      power=130.0, size=(0.65, 0.65), rot_z=math.atan2(w.s_dir.y, w.s_dir.x))

    # 5. Furnish the 2 Wing-End Corner Rooms (Bay 0 left & right)
    for side in (-1.0, 1.0):
        t_wall = w.t_right_inner(-2.40) if side < 0 else w.t_left_inner(-2.40)
        t_in = side * (1.65 + ht + 0.04)
        t0, t1 = min(t_in, t_wall - side * 0.08), max(t_in, t_wall - side * 0.08)
        g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, s_stair + 0.08, s_end - 0.08, t0, t1, z_flr, z_fin, "MRDH_FloorWood")
        # Single bed + study desk + wardrobe (kept >= 0.45 m away from BOTH end & side windows!)
        qmat = QUILT_PALETTE[(floor_idx * 3 + (0 if side < 0 else 1)) % len(QUILT_PALETTE)]
        b_t0 = side * 2.05 if side > 0 else side * 3.05
        b_t1 = b_t0 + 1.00
        add_dorm_bed(g_furn, w.tip_mid, w.s_dir, w.t_dir, -4.15, -2.15, b_t0, b_t1, z_fin, head_at_u0=True, quilt_mat=qmat)
        # Study desk facing interior
        d_vback = side * 4.45
        add_desk_and_chair(g_furn, w.tip_mid, w.s_dir, w.t_dir, -3.55, d_vback, -side, z_fin, desk_w=1.10)

    # 6. Furnish Bays 1..9 on Both Sides of Corridor!
    for side in (-1.0, 1.0):
        for b_idx in range(1, len(WING_S_DIVS) - 1):
            s_hi = WING_S_DIVS[b_idx]
            s_lo = WING_S_DIVS[b_idx + 1]
            s_mid = 0.5 * (s_hi + s_lo)
            t_wall = w.t_right_inner(s_mid) if side < 0 else w.t_left_inner(s_mid)
            t_corr = side * (CORR_HALF_W + INT_WALL_T)

            # Check special 2-bay rooms (handled once when b_idx == 8, spanning s = -37.70 .. -30.30)
            is_bath = (b_idx in (8, 9)) and (
                (floor_idx >= 2 and side < 0)
                or (floor_idx == 1 and w.name in ("SW", "NE") and side < 0)
            )
            is_laundry = (floor_idx == 1 and w.name == "NW" and side < 0 and b_idx in (8, 9))
            is_comp_lab = (floor_idx == 1 and w.name == "NW" and side > 0 and b_idx in (8, 9))
            is_se_lounge = (floor_idx == 1 and w.name == "SE" and side > 0 and b_idx in (8, 9))

            if b_idx == 9 and (is_bath or is_laundry or is_comp_lab or is_se_lounge):
                continue  # Already built as part of the 2-bay suite at b_idx == 8

            if is_bath:
                # COMMUNAL WING RESTROOM & SHOWER SUITE (s = -37.62 .. -30.38, width ~4.85 m)
                # Corridor doorway sits at s in [-31.66, -30.70] -> keep s in [-32.25, -30.38] 100% CLEAR (1.87 m clear entry!)
                sa, sb = WING_S_DIVS[10] + 0.08, WING_S_DIVS[8] - 0.08
                ta, tb = min(t_corr + side * 0.02, t_wall - side * 0.04), max(t_corr + side * 0.02, t_wall - side * 0.04)
                g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sa, sb, ta, tb, z_flr, z_fin, "MRDH_BathTileFloor")

                # Subway tile backsplash STRICTLY in vanity zone (s = sa + 0.12 .. -32.32, 0.66 m clear of doorway!)
                van_s0, van_s1 = sa + 0.14, -32.35
                tw0 = t_corr + side * 0.006
                tw1 = t_corr + side * 0.024
                g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, van_s0 - 0.04, van_s1 + 0.04,
                                       min(tw0, tw1), max(tw0, tw1), z_fin, z_flr + 2.10, "MRDH_SubwayTile")

                # Oak Lower Vanity Apron Cabinet + Segmented Marble Countertop WITH 4 TRUE RECESSED PORCELAIN SINK BASINS!
                def _vt(d0, d1):
                    p0, p1 = t_corr + side * d0, t_corr + side * d1
                    return min(p0, p1), max(p0, p1)

                # Recessed toe-kick + oak lower vanity cabinet (starts at d=0.034, 10 mm clear of subway tile 0.024 -> 0 SAT!)
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, van_s0, van_s1, *_vt(0.034, 0.56), z_fin, z_fin + 0.10, "MRDH_Walnut")
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, van_s0, van_s1, *_vt(0.034, 0.62), z_fin + 0.10, z_fin + 0.72, "MRDH_Oak")

                # Segmented Marble Countertop (z_fin + 0.72 .. z_fin + 0.86) surrounding 4 true open cutouts!
                sink_centers = [van_s0 + 0.68 + k * 1.24 for k in range(4)]
                bowl_hw = 0.24
                # Back & front continuous marble strips (d = 0.034..0.16 and d = 0.52..0.66)
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, van_s0 - 0.02, van_s1 + 0.02, *_vt(0.034, 0.16), z_fin + 0.72, z_fin + 0.86, "MRDH_Marble")
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, van_s0 - 0.02, van_s1 + 0.02, *_vt(0.52, 0.66), z_fin + 0.72, z_fin + 0.86, "MRDH_Marble")
                # Marble bridge piers between the 4 cutouts (d = 0.16..0.52)
                m_cur = van_s0 - 0.02
                for su in sink_centers:
                    if su - bowl_hw > m_cur + 0.01:
                        g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, m_cur, su - bowl_hw, *_vt(0.16, 0.52), z_fin + 0.72, z_fin + 0.86, "MRDH_Marble")
                    # Recessed glazed-porcelain sink basin inside cutout (bottom + 4 hollow sloped/vertical rim walls!)
                    bt = 0.028
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, su - bowl_hw, su + bowl_hw, *_vt(0.16, 0.52), z_fin + 0.70, z_fin + 0.735, "MRDH_Porcelain")
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, su - bowl_hw, su - bowl_hw + bt, *_vt(0.16, 0.52), z_fin + 0.735, z_fin + 0.876, "MRDH_Porcelain")
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, su + bowl_hw - bt, su + bowl_hw, *_vt(0.16, 0.52), z_fin + 0.735, z_fin + 0.876, "MRDH_Porcelain")
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, su - bowl_hw + bt, su + bowl_hw - bt, *_vt(0.16, 0.16 + bt), z_fin + 0.735, z_fin + 0.876, "MRDH_Porcelain")
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, su - bowl_hw + bt, su + bowl_hw - bt, *_vt(0.52 - bt, 0.52), z_fin + 0.735, z_fin + 0.876, "MRDH_Porcelain")
                    # Dark chrome drain disc inside recessed basin floor
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, su - 0.035, su + 0.035, *_vt(0.30, 0.37), z_fin + 0.735, z_fin + 0.748, "MRDH_DarkBronze")
                    # Arched Chrome Gooseneck Faucet + Dual Hot/Cold Lever Handles on back marble deck!
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, su - 0.08, su + 0.08, *_vt(0.08, 0.14), z_fin + 0.86, z_fin + 0.88, "MRDH_Chrome")
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, su - 0.015, su + 0.015, *_vt(0.095, 0.125), z_fin + 0.88, z_fin + 1.06, "MRDH_Chrome")
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, su - 0.015, su + 0.015, *_vt(0.11, 0.25), z_fin + 1.03, z_fin + 1.06, "MRDH_Chrome")
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, su - 0.014, su + 0.014, *_vt(0.22, 0.25), z_fin + 0.99, z_fin + 1.03, "MRDH_Chrome")
                    for h_off in (-0.065, 0.065):
                        g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, su + h_off - 0.012, su + h_off + 0.012, *_vt(0.095, 0.135), z_fin + 0.88, z_fin + 0.935, "MRDH_Chrome")
                    # Wall-mounted brushed stainless soap dispenser cleanly below mirror (z=0.90..1.07 -> 0 SAT w/ mirror!)
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, su + 0.30, su + 0.40, *_vt(0.036, 0.115), z_fin + 0.90, z_fin + 1.07, "MRDH_Stainless")
                    m_cur = su + bowl_hw
                if van_s1 + 0.02 > m_cur + 0.01:
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, m_cur, van_s1 + 0.02, *_vt(0.16, 0.52), z_fin + 0.72, z_fin + 0.86, "MRDH_Marble")

                # Chrome-Framed Wall Mirror & Linear Vanity Light Bar strictly over vanity zone (0% doorway overlap!)
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, van_s0 + 0.04, van_s1 - 0.04, *_vt(0.030, 0.052), z_fin + 1.12, z_fin + 2.02, "MRDH_Mirror")
                mf = 0.026
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, van_s0 + 0.014, van_s1 - 0.014, *_vt(0.026, 0.062), z_fin + 1.094, z_fin + 1.12, "MRDH_Chrome")
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, van_s0 + 0.014, van_s1 - 0.014, *_vt(0.026, 0.062), z_fin + 2.02, z_fin + 2.046, "MRDH_Chrome")
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, van_s0 + 0.014, van_s0 + 0.04, *_vt(0.026, 0.062), z_fin + 1.12, z_fin + 2.02, "MRDH_Chrome")
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, van_s1 - 0.04, van_s1 - 0.014, *_vt(0.026, 0.062), z_fin + 1.12, z_fin + 2.02, "MRDH_Chrome")
                # Linear vanity sconce fixture above mirror
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, van_s0 + 0.25, van_s1 - 0.25, *_vt(0.026, 0.10), z_fin + 2.12, z_fin + 2.20, "MRDH_LightDiffuser")

                # 3 Toilet Stalls (w/ Floor Pilasters, Hinged Doors, Chrome Hardware, Sculpted Toilets & ADA Grab Bars!)
                # + 3 Tiled Shower Cubicles (w/ Curbs, Curtain Rods, Pleated Curtains, Chrome Risers & Showerheads!)
                st_t_far = t_wall - side * 0.48
                st_t_near = st_t_far - side * 1.48
                st0, st1 = min(st_t_near, st_t_far), max(st_t_near, st_t_far)
                # Overhead chrome headrail spanning across all 3 toilet stall fronts
                hr_a, hr_b = min(st_t_near - side * 0.02, st_t_near + side * 0.04), max(st_t_near - side * 0.02, st_t_near + side * 0.04)
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sa + 0.16, sa + 0.20 + 3 * 1.12 + 0.08, hr_a, hr_b, z_fin + 2.04, z_fin + 2.09, "MRDH_Chrome")
                for k in range(4):
                    sp = sa + 0.20 + k * 1.12
                    # Side partition divider
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sp - 0.022, sp + 0.022, st0, st1, z_fin + 0.25, z_fin + 2.04, "MRDH_StallPanel")
                    # Floor-anchored front pilaster post
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sp - 0.09, sp + 0.09, hr_a, hr_b, z_fin, z_fin + 2.04, "MRDH_StallPanel")
                    if k < 3:
                        # Hinged stall door (stalls 0 & 2 cleanly closed w/ chrome latch; stall 1 swung open inward to show sculpted toilet!)
                        if k == 1:
                            # Open door swung 90 deg inward parallel to left partition wall
                            od_a, od_b = min(st_t_near, st_t_near + side * 0.72), max(st_t_near, st_t_near + side * 0.72)
                            g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sp + 0.06, sp + 0.095, od_a, od_b, z_fin + 0.28, z_fin + 1.98, "MRDH_StallPanel")
                        else:
                            # Closed hinged door between pilasters + chrome slide-bolt latch & pull
                            g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sp + 0.11, sp + 1.01,
                                                    min(st_t_near, st_t_near + side * 0.032), max(st_t_near, st_t_near + side * 0.032),
                                                    z_fin + 0.28, z_fin + 1.98, "MRDH_StallPanel")
                            lt_a, lt_b = min(st_t_near - side * 0.025, st_t_near - side * 0.002), max(st_t_near - side * 0.025, st_t_near - side * 0.002)
                            g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sp + 0.86, sp + 0.96, lt_a, lt_b, z_fin + 1.02, z_fin + 1.08, "MRDH_Chrome")
                        # Sculpted Porcelain Toilet (pedestal + elongated bowl rim + recessed well + rear tank + chrome flush lever!)
                        sc = sp + 0.56
                        tt_tank_front = st_t_far - side * 0.22
                        tt_bowl_front = tt_tank_front - side * 0.44
                        # Tapered pedestal base
                        g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sc - 0.11, sc + 0.11,
                                                min(tt_tank_front - side * 0.04, tt_bowl_front + side * 0.10),
                                                max(tt_tank_front - side * 0.04, tt_bowl_front + side * 0.10),
                                                z_fin, z_fin + 0.30, "MRDH_Porcelain")
                        # Bowl body + seat ring + dark interior recess
                        g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sc - 0.19, sc + 0.19,
                                                min(tt_tank_front, tt_bowl_front), max(tt_tank_front, tt_bowl_front),
                                                z_fin + 0.30, z_fin + 0.41, "MRDH_Porcelain")
                        g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sc - 0.12, sc + 0.12,
                                                min(tt_tank_front - side * 0.06, tt_bowl_front + side * 0.06),
                                                max(tt_tank_front - side * 0.06, tt_bowl_front + side * 0.06),
                                                z_fin + 0.41, z_fin + 0.425, "MRDH_DarkBronze")
                        # Rear ceramic cistern tank + lid + chrome flush handle
                        g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sc - 0.21, sc + 0.21,
                                                min(st_t_far, tt_tank_front), max(st_t_far, tt_tank_front),
                                                z_fin + 0.41, z_fin + 0.84, "MRDH_Porcelain")
                        g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sc - 0.22, sc + 0.22,
                                                min(st_t_far + side * 0.01, tt_tank_front - side * 0.01),
                                                max(st_t_far + side * 0.01, tt_tank_front - side * 0.01),
                                                z_fin + 0.84, z_fin + 0.87, "MRDH_Porcelain")
                        g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sc + 0.14, sc + 0.22,
                                                min(tt_tank_front - side * 0.04, tt_tank_front - side * 0.01),
                                                max(tt_tank_front - side * 0.04, tt_tank_front - side * 0.01),
                                                z_fin + 0.76, z_fin + 0.79, "MRDH_Chrome")
                        # Stainless horizontal ADA grab bar on side stall wall
                        g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sp + 0.04, sp + 0.08,
                                                min(st_t_far - side * 0.12, st_t_far - side * 0.92),
                                                max(st_t_far - side * 0.12, st_t_far - side * 0.92),
                                                z_fin + 0.85, z_fin + 0.89, "MRDH_Chrome")

                # 3 Tiled Shower Cubicles (w/ Raised Curbs, Chrome Rods, Pleated Curtains, Shower Risers & Heads!)
                for k in range(4):
                    sp = sb - 3.34 + k * 1.08
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sp - 0.04, sp + 0.04, st0, st1, z_fin, z_fin + 2.15, "MRDH_SubwayTile")
                    if k < 3:
                        # Raised tiled shower threshold curb
                        g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sp + 0.04, sp + 1.04,
                                                min(st_t_near, st_t_near + side * 0.12), max(st_t_near, st_t_near + side * 0.12),
                                                z_fin, z_fin + 0.11, "MRDH_Marble")
                        # Chrome shower curtain rod + partially drawn 3-pleat cream shower curtain!
                        g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sp + 0.04, sp + 1.04,
                                                min(st_t_near + side * 0.04, st_t_near + side * 0.07),
                                                max(st_t_near + side * 0.04, st_t_near + side * 0.07),
                                                z_fin + 2.00, z_fin + 2.03, "MRDH_Chrome")
                        for p_i in range(3):
                            ps = sp + 0.08 + p_i * 0.13
                            g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, ps, ps + 0.10,
                                                    min(st_t_near + side * 0.02, st_t_near + side * 0.09),
                                                    max(st_t_near + side * 0.02, st_t_near + side * 0.09),
                                                    z_fin + 0.16, z_fin + 1.99, "MRDH_Curtain")
                        # Chrome shower riser pipe, mixing valve dial, angled showerhead & corner soap shelf!
                        sh_t = st_t_far - side * 0.35
                        g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sp + 0.05, sp + 0.085, sh_t - 0.02, sh_t + 0.02, z_fin + 1.12, z_fin + 2.04, "MRDH_Chrome")
                        g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sp + 0.05, sp + 0.13, sh_t - 0.055, sh_t + 0.055, z_fin + 1.06, z_fin + 1.18, "MRDH_Chrome")
                        g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sp + 0.085, sp + 0.24, sh_t - 0.045, sh_t + 0.045, z_fin + 1.96, z_fin + 2.04, "MRDH_Chrome")
                        g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sp + 0.04, sp + 0.26,
                                                min(st_t_far - side * 0.04, st_t_far - side * 0.24),
                                                max(st_t_far - side * 0.04, st_t_far - side * 0.24),
                                                z_fin + 1.24, z_fin + 1.275, "MRDH_Marble")

                add_ceiling_light(g_ceil, f"LT_{w.name}_F{floor_idx}_Bath", w.st_to_world(0.5 * (sa + sb), 0.5 * (ta + tb)), z_clg,
                                  power=210.0, size=(2.2, 0.55), color=(1.0, 0.97, 0.92),
                                  rot_z=math.atan2(w.s_dir.y, w.s_dir.x), kind="linear")
                continue

            if is_laundry:
                # F1 NW GROUND-FLOOR CENTRAL LAUNDRY ROOM (doorway clear at s in [-31.66, -30.70]!)
                sa, sb = WING_S_DIVS[10] + 0.08, WING_S_DIVS[8] - 0.08
                ta, tb = min(t_corr + side * 0.02, t_wall - side * 0.04), max(t_corr + side * 0.02, t_wall - side * 0.04)
                g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sa, sb, ta, tb, z_flr, z_fin, "MRDH_KitchenTile")
                # Row of 5 detailed stainless front-load commercial washers/dryers cleanly clear of doorway (ends at s=-32.9!)
                for k in range(5):
                    su = sa + 0.62 + k * 0.94
                    wt0, wt1 = min(t_corr + side * 0.08, t_corr + side * 0.84), max(t_corr + side * 0.08, t_corr + side * 0.84)
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, su - 0.38, su + 0.38, wt0, wt1, z_fin, z_fin + 1.02, "MRDH_Stainless")
                    # Top control console strip (dark bronze + chrome dial bar)
                    ct0, ct1 = min(t_corr + side * 0.08, t_corr + side * 0.28), max(t_corr + side * 0.08, t_corr + side * 0.28)
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, su - 0.36, su + 0.36, ct0, ct1, z_fin + 1.02, z_fin + 1.18, "MRDH_DarkBronze")
                    # Chrome front drum bezel frame + recessed dark drum glass proudly outside washer front (0 SAT!)
                    t_front = t_corr + side * 0.84
                    b0, b1 = min(t_front + side * 0.008, t_front + side * 0.028), max(t_front + side * 0.008, t_front + side * 0.028)
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, su - 0.25, su + 0.25, b0, b1, z_fin + 0.24, z_fin + 0.74, "MRDH_Chrome")
                    d0, d1 = min(t_front + side * 0.028, t_front + side * 0.044), max(t_front + side * 0.028, t_front + side * 0.044)
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, su - 0.19, su + 0.19, d0, d1, z_fin + 0.30, z_fin + 0.68, "MRDH_ScreenDark")
                # Center laundry folding island table
                ft0, ft1 = min(t_corr + side * 2.15, t_corr + side * 3.15), max(t_corr + side * 2.15, t_corr + side * 3.15)
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sa + 1.20, sb - 1.80, ft0, ft1, z_fin + 0.86, z_fin + 0.92, "MRDH_Oak")
                for su in (sa + 1.35, sb - 1.95):
                    g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, su, su + 0.08, ft0 + 0.08, ft1 - 0.08, z_fin, z_fin + 0.86, "MRDH_DarkBronze")
                add_ceiling_light(g_ceil, f"LT_{w.name}_F1_Laundry", w.st_to_world(0.5 * (sa + sb), 0.5 * (ta + tb)), z_clg,
                                  power=240.0, size=(2.6, 0.55), color=(1.0, 0.98, 0.94),
                                  rot_z=math.atan2(w.s_dir.y, w.s_dir.x), kind="linear")
                continue

            if is_comp_lab:
                # F1 NW GROUND-FLOOR COMPUTER & STUDY LAB (doorway clear at s in [-31.66, -30.70]!)
                sa, sb = WING_S_DIVS[10] + 0.08, WING_S_DIVS[8] - 0.08
                ta, tb = min(t_corr + side * 0.02, t_wall - side * 0.04), max(t_corr + side * 0.02, t_wall - side * 0.04)
                g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sa, sb, ta, tb, z_flr, z_fin, "MRDH_CorridorCarpet")
                for k in range(3):
                    su = sa + 1.05 + k * 1.50
                    add_desk_and_chair(g_furn, w.tip_mid, w.s_dir, w.t_dir, su, t_corr + side * 0.15, side, z_fin, desk_w=1.32, chair_mat="MRDH_SofaNavy")
                for k in range(4):
                    su = sa + 1.15 + k * 1.50
                    add_desk_and_chair(g_furn, w.tip_mid, w.s_dir, w.t_dir, su, t_corr + side * 3.10, -side, z_fin, desk_w=1.32, chair_mat="MRDH_SofaGold")
                add_ceiling_light(g_ceil, f"LT_{w.name}_F1_CompLab", w.st_to_world(0.5 * (sa + sb), 0.5 * (ta + tb)), z_clg,
                                  power=240.0, size=(2.6, 0.55), color=(1.0, 0.97, 0.92),
                                  rot_z=math.atan2(w.s_dir.y, w.s_dir.x), kind="linear")
                continue

            if is_se_lounge:
                # F1 SE GROUND-FLOOR WING TV LOUNGE & KITCHENETTE
                sa, sb = WING_S_DIVS[10] + 0.08, WING_S_DIVS[8] - 0.08
                ta, tb = min(t_corr + side * 0.02, t_wall - side * 0.04), max(t_corr + side * 0.02, t_wall - side * 0.04)
                g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sa, sb, ta, tb, z_flr, z_fin, "MRDH_FloorWood")
                # Lounge area rug + pair of facing sofas + coffee table
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sa + 0.80, sb - 2.40, ta + 0.70, tb - 0.70, z_fin, z_fin + 0.012, "MRDH_RugNavy")
                add_sofa(g_furn, w.st_to_world(sa + 2.40, ta + 1.25), w.t_dir * side, z_fin + 0.012, fabric="MRDH_SofaCream")
                add_sofa(g_furn, w.st_to_world(sa + 2.40, tb - 1.35), -w.t_dir * side, z_fin + 0.012, fabric="MRDH_SofaGold")
                # Kitchenette counter + fridge on sb end wall
                kt0, kt1 = min(t_corr + side * 0.60, t_corr + side * 3.40), max(t_corr + side * 0.60, t_corr + side * 3.40)
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sb - 0.75, sb - 0.08, kt0, kt1, z_fin, z_fin + 0.88, "MRDH_Oak")
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sb - 0.78, sb - 0.06, kt0, kt1, z_fin + 0.88, z_fin + 0.93, "MRDH_Marble")
                add_ceiling_light(g_ceil, f"LT_{w.name}_F1_SELounge", w.st_to_world(0.5 * (sa + sb), 0.5 * (ta + tb)), z_clg,
                                  power=230.0, size=(2.2, 0.70), color=(1.0, 0.93, 0.84),
                                  rot_z=math.atan2(w.s_dir.y, w.s_dir.x), kind="linear")
                continue

            # STANDARD TRADITIONAL MEREDITH HALL DOUBLE DORM ROOM!
            # Room clear interior: s in [s_lo + 0.08, s_hi - 0.08] (~3.54 m wide), t from corr wall to exterior inner wall (~4.90 m deep)
            sa, sb = s_lo + 0.08, s_hi - 0.08
            ta = min(t_corr + side * 0.02, t_wall - side * 0.05)
            tb = max(t_corr + side * 0.02, t_wall - side * 0.05)
            g_int.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, sa, sb, ta, tb, z_flr, z_fin, "MRDH_FloorWood")

            # Detailed Built-In Oak Wardrobe (dark toe-kick + twin raised doors w/ center seam, upper luggage shelf & bronze pulls!)
            cl_s0, cl_s1 = sb - 1.18, sb - 0.10
            cl_sm = 0.5 * (cl_s0 + cl_s1)
            cl_t0 = t_corr + side * 0.05
            cl_t1 = t_corr + side * 0.72
            g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, cl_s0 + 0.02, cl_s1 - 0.02,
                                    min(cl_t0, t_corr + side * 0.66), max(cl_t0, t_corr + side * 0.66),
                                    z_fin, z_fin + 0.08, "MRDH_Walnut")
            g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, cl_s0, cl_s1,
                                    min(cl_t0, cl_t1), max(cl_t0, cl_t1),
                                    z_fin + 0.08, z_fin + 2.18, "MRDH_Oak")
            # Twin raised door panels (lower main doors + upper luggage cabinet doors) w/ crisp 14 mm center seam!
            df_a, df_b = min(cl_t1 + side * 0.004, cl_t1 + side * 0.024), max(cl_t1 + side * 0.004, cl_t1 + side * 0.024)
            hp_a, hp_b = min(cl_t1 + side * 0.024, cl_t1 + side * 0.050), max(cl_t1 + side * 0.024, cl_t1 + side * 0.050)
            for da, db, pull_s in ((cl_s0 + 0.015, cl_sm - 0.008, cl_sm - 0.055), (cl_sm + 0.008, cl_s1 - 0.015, cl_sm + 0.055)):
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, da, db, df_a, df_b, z_fin + 0.10, z_fin + 1.70, "MRDH_Oak")
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, da, db, df_a, df_b, z_fin + 1.72, z_fin + 2.16, "MRDH_Oak")
                # Vertical dark bronze door pull handle
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, pull_s - 0.010, pull_s + 0.010, hp_a, hp_b, z_fin + 0.96, z_fin + 1.18, "MRDH_DarkBronze")
                g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, pull_s - 0.010, pull_s + 0.010, hp_a, hp_b, z_fin + 1.76, z_fin + 1.88, "MRDH_DarkBronze")

            # Two Twin Wood Dorm Beds along the two side partition walls (head toward corridor/middle, >= 0.55 m clear of exterior window!)
            q1 = QUILT_PALETTE[(b_idx + floor_idx * 2 + (0 if side < 0 else 3)) % len(QUILT_PALETTE)]
            q2 = QUILT_PALETTE[(b_idx + floor_idx * 2 + (1 if side < 0 else 4)) % len(QUILT_PALETTE)]
            bed_t_near = t_corr + side * 1.15
            bed_t_far = t_corr + side * 3.18
            bt0, bt1 = min(bed_t_near, bed_t_far), max(bed_t_near, bed_t_far)
            # Bed A along s = sa side
            add_dorm_bed(g_furn, w.tip_mid, w.t_dir, -w.s_dir, bt0, bt1, -(sa + 1.02), -(sa + 0.06), z_fin,
                         head_at_u0=(side > 0), quilt_mat=q1)
            # Bed B along s = sb side
            add_dorm_bed(g_furn, w.tip_mid, w.t_dir, -w.s_dir, bt0, bt1, -(sb - 0.06), -(sb - 1.02), z_fin,
                         head_at_u0=(side > 0), quilt_mat=q2)

            # Two Student Desks with Chairs tucked near the exterior half along the side partition walls (below window sill, 0.45 m clear of glass!)
            desk_t = t_corr + side * 3.92
            add_desk_and_chair(g_furn, w.tip_mid, w.t_dir, -w.s_dir, desk_t, -(sa + 0.05), -1.0, z_fin, desk_w=1.08, desk_d=0.52, chair_mat=q1)
            add_desk_and_chair(g_furn, w.tip_mid, w.t_dir, -w.s_dir, desk_t, -(sb - 0.05), +1.0, z_fin, desk_w=1.08, desk_d=0.52, chair_mat=q2)

            # Warm room area rug in the open center aisle between beds
            g_furn.add_oriented_box(w.tip_mid, w.s_dir, w.t_dir, s_mid - 0.65, s_mid + 0.65,
                                    min(t_corr + side * 1.35, t_corr + side * 3.65),
                                    max(t_corr + side * 1.35, t_corr + side * 3.65),
                                    z_fin, z_fin + 0.012, "MRDH_LoungeRug")

            # Physical ceiling drum fixture in EVERY dorm room; native Cycles light every 2nd bay (keeps light count snappy & noise-free while lighting every room!)
            rm_ctr = w.st_to_world(s_mid, 0.5 * (ta + tb))
            if (b_idx % 2 == 1) or (b_idx == 8):
                add_ceiling_light(g_ceil, f"LT_{w.name}_F{floor_idx}_{'R' if side < 0 else 'L'}{b_idx}",
                                  rm_ctr, z_clg, power=115.0, size=(0.65, 0.65), color=(1.0, 0.92, 0.82))
            else:
                # Still place the physical drum fixture (plus a softer native light so NO room is ever dim!)
                add_ceiling_light(g_ceil, f"LT_{w.name}_F{floor_idx}_{'R' if side < 0 else 'L'}{b_idx}",
                                  rm_ctr, z_clg, power=95.0, size=(0.60, 0.60), color=(1.0, 0.92, 0.82))

    # 7. Corridor Linear Ceiling Lights (5 evenly spaced down the 33 m wing corridor!)
    for c_idx, sv in enumerate((-7.5, -14.2, -20.9, -27.6, -34.3)):
        add_ceiling_light(g_ceil, f"LT_{w.name}_F{floor_idx}_Corr{c_idx}", w.st_to_world(sv, 0.0), z_clg,
                          power=155.0, size=(1.60, 0.42), color=(1.0, 0.96, 0.90),
                          rot_z=math.atan2(w.s_dir.y, w.s_dir.x), kind="linear")


def build_central_core_interior_floor(
    g_int: MeshGroup,
    g_furn: MeshGroup,
    g_ceil: MeshGroup,
    g_glass: MeshGroup,
    floor_idx: int,
    z_flr: float,
    z_clg: float,
):
    """Build the Central Hub Core Interior (Elevator Bank, Central Stairwell, F1 Lobby/Front Desk,
    F1 Grand Main Lounge w/ Limestone Fireplace, F1 Music/Piano Room & Media Room, F1 East Dining
    Cafe 'Sushi Boss / 1Bowl', and F2-F4 West Overlook Lounge, Study Rooms & Kitchenettes)."""
    z_fin = z_flr + 0.014

    # ------------------------------------------------------------------
    # A. CENTRAL ELEVATOR BANK & MAIN STAIRWELL CORE (X = -818.2..-810.8, Y = -124.8..-117.4)
    # ------------------------------------------------------------------
    ex0, ex1, ey0, ey1 = -818.2, -814.5, -124.8, -117.4
    sx0, sx1, sy0, sy1 = -814.5, -810.8, -124.8, -117.4
    # Solid elevator shaft box (South, North, East walls + West wall with twin recessed brushed-stainless doors)
    g_int.add_world_box(ex0, ex1, ey0, ey0 + 0.22, z_flr, z_clg, "MRDH_Plaster")
    g_int.add_world_box(ex0, ex1, ey1 - 0.22, ey1, z_flr, z_clg, "MRDH_Plaster")
    g_int.add_world_box(ex1 - 0.22, ex1, ey0 + 0.22, ey1 - 0.22, z_flr, z_clg, "MRDH_Plaster")
    # West elevator front wall segments + twin stainless doors (Y = -123.5..-122.1 and -120.1..-118.7)
    g_int.add_world_box(ex0, ex0 + 0.22, ey0 + 0.22, -123.6, z_flr, z_clg, "MRDH_Plaster")
    g_int.add_world_box(ex0, ex0 + 0.22, -122.0, -120.2, z_flr, z_clg, "MRDH_Plaster")
    g_int.add_world_box(ex0, ex0 + 0.22, -118.6, ey1 - 0.22, z_flr, z_clg, "MRDH_Plaster")
    for dy0, dy1 in ((-123.6, -122.0), (-120.2, -118.6)):
        g_int.add_world_box(ex0, ex0 + 0.22, dy0, dy1, z_flr + 2.24, z_clg, "MRDH_Plaster")
        # Bronze elevator door frame + recessed twin stainless doors
        g_furn.add_world_box(ex0 - 0.02, ex0 + 0.16, dy0, dy0 + 0.08, z_flr, z_flr + 2.24, "MRDH_DarkBronze")
        g_furn.add_world_box(ex0 - 0.02, ex0 + 0.16, dy1 - 0.08, dy1, z_flr, z_flr + 2.24, "MRDH_DarkBronze")
        g_furn.add_world_box(ex0 - 0.02, ex0 + 0.16, dy0, dy1, z_flr + 2.16, z_flr + 2.24, "MRDH_DarkBronze")
        g_furn.add_world_box(ex0 + 0.10, ex0 + 0.18, dy0 + 0.08, dy1 - 0.08, z_flr, z_flr + 2.16, "MRDH_Stainless")
    # Elevator call button panel between doors
    g_furn.add_world_box(ex0 - 0.025, ex0 - 0.005, -121.25, -120.95, z_flr + 1.02, z_flr + 1.30, "MRDH_Brass")

    # Central Stairwell Walls (South & North walls + framed East double-leaf vision-glass fire door!)
    g_int.add_world_box(sx0, sx1, sy0, sy0 + 0.18, z_flr, z_clg, "MRDH_Plaster")
    g_int.add_world_box(sx0, sx1, sy1 - 0.18, sy1, z_flr, z_clg, "MRDH_Plaster")
    g_int.add_world_box(sx1 - 0.18, sx1, sy0 + 0.18, -122.0, z_flr, z_clg, "MRDH_Plaster")
    g_int.add_world_box(sx1 - 0.18, sx1, -120.2, sy1 - 0.18, z_flr, z_clg, "MRDH_Plaster")
    g_int.add_world_box(sx1 - 0.18, sx1, -122.0, -120.2, z_flr + 2.18, z_clg, "MRDH_Plaster")
    add_fire_stair_door(g_furn, g_glass, Vector((0.0, 0.0, 0.0)), Vector((1.0, 0.0, 0.0)), Vector((0.0, 1.0, 0.0)),
                        sx1 - 0.09, -122.0, -120.2, z_flr, corr_dir_sign=+1.0)
    if floor_idx < 4:
        z_next = FLOOR_SPECS[floor_idx][2]
        z_mid = 0.5 * (z_flr + z_next)
        # Mid-landing on West side of stairwell (X = -814.3 .. -813.2)
        g_int.add_world_box(-814.32, -813.15, sy0 + 0.22, sy1 - 0.22, z_mid - 0.16, z_mid, "MRDH_Concrete")
        # South flight rising West -> mid-landing
        add_stair_flight(g_int, Vector((-811.10, -123.60, 0.0)), Vector((-1.0, 0.0, 0.0)), Vector((0.0, 1.0, 0.0)),
                         0.0, 2.05, -0.85, 0.85, z_flr, z_mid, n_steps=8)
        # North flight rising East -> upper floor
        add_stair_flight(g_int, Vector((-813.15, -118.60, 0.0)), Vector((1.0, 0.0, 0.0)), Vector((0.0, -1.0, 0.0)),
                         0.0, 2.05, -0.85, 0.85, z_mid, z_next, n_steps=8)
    add_ceiling_light(g_ceil, f"LT_Core_F{floor_idx}_Stair", Vector((-812.6, -121.1)), z_clg, power=160.0, size=(0.8, 0.8))

    # Central Hub Circulation Ring Ceiling Lights (4 cardinal hub points around elevator/stair core!)
    for lname, lx, ly in (
        ("HubW", -819.5, -121.1), ("HubE", -808.2, -121.1),
        ("HubS", -814.8, -127.6), ("HubN", -814.8, -114.6),
    ):
        add_ceiling_light(g_ceil, f"LT_Core_F{floor_idx}_{lname}", Vector((lx, ly)), z_clg,
                          power=240.0, size=(1.1, 1.1), color=(1.0, 0.95, 0.88))

    # ==================================================================
    # GROUND FLOOR (F1) — MAIN LOBBY, FRONT DESK, GRAND LOUNGE, PIANO/MEDIA, DINING CAFE
    # ==================================================================
    if floor_idx == 1:
        # 1. WEST MAIN ENTRANCE LOBBY & FRONT DESK (X = -833.8..-820.0, Y = -128.5..-113.8)
        # Decorative Purdue Gold/Navy welcome carpet runner inside West entrance doors
        g_furn.add_world_box(-833.4, -826.5, -123.2, -119.0, z_flr, z_fin, "MRDH_RugNavy")
        # L-shaped Oak & Limestone Front Reception Desk facing West toward entrance doors!
        g_furn.add_world_box(-824.2, -823.3, -124.2, -118.0, z_flr, z_flr + 1.04, "MRDH_Oak")
        g_furn.add_world_box(-824.35, -823.15, -124.35, -117.85, z_flr + 1.04, z_flr + 1.12, "MRDH_Limestone")
        # Return wings of front desk
        g_furn.add_world_box(-823.3, -821.0, -124.2, -123.4, z_flr, z_flr + 0.98, "MRDH_Oak")
        g_furn.add_world_box(-823.3, -821.0, -118.8, -118.0, z_flr, z_flr + 0.98, "MRDH_Oak")
        # Dual 3-piece stand-mounted computer monitors + keyboards & reception chairs behind desk
        for my in (-122.4, -119.8):
            add_monitor_unit(g_furn, Vector((0.0, 0.0, 0.0)), Vector((0.0, 1.0, 0.0)), Vector((1.0, 0.0, 0.0)),
                             my, -823.72, +1.0, z_flr + 1.12, width=0.48)
            add_dining_chair(g_furn, Vector((-822.4, my, 0.0)), Vector((-1, 0, 0)), z_flr, seat_mat="MRDH_SofaNavy")
        # Warm Walnut-Paneled Mailroom & True 3D Recessed 36-Slot Pigeonhole Cubby Wall behind Front Desk!
        g_furn.add_world_box(-820.95, -820.65, -124.4, -117.8, z_flr, z_clg - 0.02, "MRDH_Walnut")
        # True recessed pigeonhole mailroom cubby bank (Y = -123.9..-118.3, z = z_flr + 0.92..1.88, 12 cols x 3 rows!)
        cy0, cy1 = -123.90, -118.30
        cz0, cz1 = z_flr + 0.92, z_flr + 1.88
        # Dark recessed cubby backplate (-820.985..-820.96) + oak shelves/dividers (-821.14..-820.996, 11 mm clear -> 0 SAT!)
        g_furn.add_world_box(-820.985, -820.96, cy0 + 0.03, cy1 - 0.03, cz0 + 0.03, cz1 - 0.03, "MRDH_DarkBronze")
        # 4 Horizontal walnut shelf dividers with brass front trim lip
        n_rows = 3
        for r in range(n_rows + 1):
            rz = cz0 + r * ((cz1 - cz0) / n_rows)
            g_furn.add_world_box(-821.14, -820.996, cy0, cy1, rz - 0.016, rz + 0.016, "MRDH_Oak")
            g_furn.add_world_box(-821.158, -821.14, cy0, cy1, rz - 0.012, rz + 0.012, "MRDH_Brass")
        # 13 Vertical dividers forming 12 columns x 3 rows = 36 real recessed mail slots!
        n_cols = 12
        col_w = (cy1 - cy0) / n_cols
        for c in range(n_cols + 1):
            ry = cy0 + c * col_w
            g_furn.add_world_box(-821.13, -820.996, ry - 0.014, ry + 0.014, cz0 + 0.016, cz1 - 0.016, "MRDH_Oak")
            # Place crisp white mail/envelope stacks inside select cubbies for authentic lived-in detail!
            if c < n_cols:
                for r in range(n_rows):
                    if (c * 5 + r * 3) % 4 != 0:
                        rz_b = cz0 + r * ((cz1 - cz0) / n_rows) + 0.018
                        mh = 0.028 + ((c + r) % 3) * 0.018
                        g_furn.add_world_box(-821.10, -820.99, ry + 0.04, ry + col_w - 0.04, rz_b, rz_b + mh, "MRDH_BedSheet")
        add_mesh_text(g_furn, "MEREDITH HALL", Vector((-820.95, -121.1, 0.0)),
                      Vector((0, -1, 0)), Vector((-1, 0, 0)), z_center=z_flr + 2.48,
                      char_h=0.34, depth=0.03, mat_name="MRDH_Brass")
        # Lobby flanking armchairs, coffee tables & tall potted ficus plants!
        add_potted_plant(g_furn, -832.8, -126.8, z_flr, h=1.55)
        add_potted_plant(g_furn, -832.8, -115.4, z_flr, h=1.55)
        for sy, fdir in ((-126.4, Vector((0, 1, 0))), (-115.8, Vector((0, -1, 0)))):
            add_armchair(g_furn, Vector((-828.6, sy, 0.0)), fdir, z_flr, fabric="MRDH_SofaGold")
            add_armchair(g_furn, Vector((-826.2, sy, 0.0)), fdir, z_flr, fabric="MRDH_SofaCream")
        for lx, ly in ((-829.5, -121.1), (-826.0, -124.8), (-826.0, -117.4)):
            add_ceiling_light(g_ceil, f"LT_F1_Lobby_{lx:.0f}_{ly:.0f}", Vector((lx, ly)), z_clg,
                              power=280.0, size=(1.1, 1.1), color=(1.0, 0.94, 0.84))

        # 2. SOUTH GRAND MAIN LOUNGE WITH INDIANA LIMESTONE FIREPLACE (X = -828.5..-804.8, Y = -142.2..-129.95)
        g_int.add_world_box(-828.4, -804.8, -142.2, -129.95, z_flr, z_fin, "MRDH_FloorWood")
        # Low partial-height oak colonnade dividers separating lounge from circulation ring (keeps open vista!)
        g_int.add_world_box(-825.8, -821.8, -129.9, -129.6, z_flr, z_clg, "MRDH_Plaster")
        g_int.add_world_box(-811.4, -807.4, -129.9, -129.6, z_flr, z_clg, "MRDH_Plaster")
        # Monumental Mid-Century Indiana Limestone Fireplace Hearth & Chimney Breast (centered at X = -816.6, Y = -129.9)
        g_furn.add_world_box(-819.0, -814.2, -130.6, -129.6, z_fin, z_fin + 0.36, "MRDH_Limestone")  # raised hearth bench
        g_furn.add_world_box(-818.6, -814.6, -130.3, -129.6, z_fin + 0.36, z_clg, "MRDH_Limestone")  # chimney breast
        g_furn.add_world_box(-817.6, -815.6, -130.38, -130.31, z_fin + 0.375, z_fin + 1.18, "MRDH_Firebox")
        g_furn.add_world_box(-817.3, -815.9, -130.45, -130.38, z_fin + 0.42, z_fin + 0.62, "MRDH_Ember")
        # Framed mid-century geometric painting above fireplace mantel
        g_furn.add_world_box(-817.9, -815.3, -130.38, -130.31, z_fin + 1.55, z_fin + 2.65, "MRDH_Walnut")
        g_furn.add_world_box(-817.8, -815.4, -130.40, -130.38, z_fin + 1.63, z_fin + 2.57, "MRDH_ArtMidCentury")
        # Two rich conversation seating groups flanking the fireplace!
        for gx, rug_m, sof_a, sof_b in (
            (-822.2, "MRDH_RugNavy", "MRDH_SofaCream", "MRDH_SofaNavy"),
            (-811.0, "MRDH_RugTerracotta", "MRDH_SofaCream", "MRDH_SofaSage"),
        ):
            g_furn.add_world_box(gx - 3.6, gx + 3.6, -139.2, -132.4, z_fin, z_fin + 0.012, rug_m)
            add_sofa(g_furn, Vector((gx, -133.4, 0.0)), Vector((0, -1, 0)), z_fin + 0.012, length=2.45, fabric=sof_a)
            add_sofa(g_furn, Vector((gx, -138.2, 0.0)), Vector((0, 1, 0)), z_fin + 0.012, length=2.45, fabric=sof_b)
            add_armchair(g_furn, Vector((gx - 2.35, -135.8, 0.0)), Vector((1, 0, 0)), z_fin + 0.012, fabric="MRDH_SofaGold")
            add_armchair(g_furn, Vector((gx + 2.35, -135.8, 0.0)), Vector((-1, 0, 0)), z_fin + 0.012, fabric="MRDH_SofaTerracotta")
            add_table(g_furn, gx - 0.95, gx + 0.95, -136.55, -135.05, z_fin + 0.012, h=0.45, top_mat="MRDH_Walnut")
        add_bookcase(g_furn, -825.4, -822.2, -130.4, -129.95, z_fin, h=2.10)
        add_bookcase(g_furn, -811.0, -807.8, -130.4, -129.95, z_fin, h=2.10)
        add_potted_plant(g_furn, -827.2, -140.8, z_fin, h=1.45)
        add_potted_plant(g_furn, -806.0, -140.8, z_fin, h=1.45)
        for lx in (-823.2, -816.6, -810.0):
            add_ceiling_light(g_ceil, f"LT_F1_Lounge_{lx:.0f}", Vector((lx, -135.8)), z_clg,
                              power=300.0, size=(1.3, 1.3), color=(1.0, 0.93, 0.82))

        # 3. NORTH MUSIC / PIANO ROOM & MEDIA LOUNGE (split cleanly around X=-816.68..-816.52 divider wall -> 0 SAT!)
        g_int.add_world_box(-828.4, -816.72, -112.4, -99.9, z_flr, z_fin, "MRDH_FloorWood")
        g_int.add_world_box(-816.48, -804.8, -112.4, -99.9, z_flr, z_fin, "MRDH_FloorWood")
        # Acoustic glazed divider wall at X = -816.6 separating Piano Room (West) from Media Room (East)
        g_int.add_world_box(-816.68, -816.52, -112.4, -108.4, z_flr, z_clg, "MRDH_Plaster")
        g_int.add_world_box(-816.68, -816.52, -104.2, -99.9, z_flr, z_clg, "MRDH_Plaster")
        g_int.add_world_box(-816.68, -816.52, -108.4, -104.2, z_flr + 2.35, z_clg, "MRDH_Plaster")
        # West Half: MUSIC & PIANO ROOM with Glossy Black Baby Grand Piano!
        g_furn.add_world_box(-826.2, -818.8, -109.8, -102.4, z_fin, z_fin + 0.012, "MRDH_LoungeRug")
        # Baby Grand Piano body (tail + rim + legs + open keybed + keyboard + bench!)
        px, py = -822.4, -105.8
        g_furn.add_world_box(px - 0.85, px + 0.85, py - 0.65, py + 0.95, z_fin + 0.72, z_fin + 1.04, "MRDH_PianoBlack")
        g_furn.add_world_box(px - 0.68, px + 0.68, py + 0.95, py + 1.55, z_fin + 0.72, z_fin + 1.04, "MRDH_PianoBlack")
        # Piano legs
        for lx, ly in ((px - 0.72, py - 0.50), (px + 0.64, py - 0.50), (px - 0.04, py + 1.35)):
            g_furn.add_world_box(lx, lx + 0.09, ly, ly + 0.09, z_fin + 0.012, z_fin + 0.72, "MRDH_PianoBlack")
        # White ivory keyboard strip, dark sharp/flat key ridge, music desk & vertical pedal lyre
        g_furn.add_world_box(px - 0.66, px + 0.66, py - 0.84, py - 0.65, z_fin + 0.70, z_fin + 0.76, "MRDH_BedSheet")
        g_furn.add_world_box(px - 0.62, px + 0.62, py - 0.75, py - 0.66, z_fin + 0.76, z_fin + 0.785, "MRDH_PianoBlack")
        g_furn.add_world_box(px - 0.38, px + 0.38, py - 0.64, py - 0.58, z_fin + 1.04, z_fin + 1.28, "MRDH_PianoBlack")
        g_furn.add_world_box(px - 0.14, px + 0.14, py - 0.40, py - 0.32, z_fin + 0.04, z_fin + 0.12, "MRDH_Brass")
        for lpx in (px - 0.12, px + 0.08):
            g_furn.add_world_box(lpx, lpx + 0.04, py - 0.38, py - 0.34, z_fin + 0.12, z_fin + 0.72, "MRDH_PianoBlack")
        # Acoustic oak slat wall accent & framed mid-century art on East Piano Room divider wall + corner plant
        for sy in (-111.8, -111.3, -110.8, -110.3, -109.8, -109.3, -108.8):
            g_furn.add_world_box(-816.74, -816.695, sy - 0.10, sy + 0.10, z_fin + 0.20, z_clg - 0.30, "MRDH_Oak")
        g_furn.add_world_box(-816.77, -816.71, -103.6, -101.2, z_fin + 1.15, z_fin + 2.30, "MRDH_Walnut")
        g_furn.add_world_box(-816.79, -816.77, -103.5, -101.3, z_fin + 1.23, z_fin + 2.22, "MRDH_ArtMidCentury")
        add_potted_plant(g_furn, -817.6, -111.4, z_fin, h=1.45)
        # Piano bench
        g_furn.add_world_box(px - 0.44, px + 0.44, py - 1.48, py - 1.08, z_fin + 0.44, z_fin + 0.50, "MRDH_PianoBlack")
        for lx in (px - 0.40, px + 0.34):
            for ly in (py - 1.44, py - 1.14):
                g_furn.add_world_box(lx, lx + 0.05, ly, ly + 0.05, z_fin + 0.012, z_fin + 0.44, "MRDH_PianoBlack")
        add_armchair(g_furn, Vector((-825.5, -104.2, 0.0)), Vector((1, 0, 0)), z_fin + 0.012, fabric="MRDH_SofaSage")
        add_armchair(g_furn, Vector((-819.5, -104.2, 0.0)), Vector((-1, 0, 0)), z_fin + 0.012, fabric="MRDH_SofaCream")
        # East Half: MEDIA / TV ROOM (Widescreen TV + Credenza + Sectional Sofa)
        g_furn.add_world_box(-814.8, -806.8, -110.2, -102.2, z_fin, z_fin + 0.012, "MRDH_RugNavy")
        # Wall-mounted widescreen TV on West divider wall (X = -816.5) facing East
        g_furn.add_world_box(-816.45, -815.90, -111.5, -108.8, z_fin, z_fin + 0.68, "MRDH_Walnut")
        g_furn.add_world_box(-816.48, -816.38, -111.3, -109.0, z_fin + 1.05, z_fin + 2.25, "MRDH_ScreenDark")
        add_sofa(g_furn, Vector((-810.5, -109.6, 0.0)), Vector((-1, 0, 0)), z_fin + 0.012, length=2.85, fabric="MRDH_SofaNavy")
        add_sofa(g_furn, Vector((-812.8, -104.0, 0.0)), Vector((0, -1, 0)), z_fin + 0.012, length=2.40, fabric="MRDH_SofaGold")
        add_table(g_furn, -813.8, -812.0, -108.5, -106.8, z_fin + 0.012, h=0.44, top_mat="MRDH_Oak")
        add_ceiling_light(g_ceil, "LT_F1_PianoRoom", Vector((-822.4, -106.0)), z_clg, power=290.0, size=(1.3, 1.3), color=(1.0, 0.94, 0.84))
        add_ceiling_light(g_ceil, "LT_F1_MediaRoom", Vector((-811.2, -106.0)), z_clg, power=290.0, size=(1.3, 1.3), color=(1.0, 0.94, 0.84))

        # 4. EAST RETAIL DINING CAFE ("SUSHI BOSS / 1BOWL") & FULLY EQUIPPED ENCLOSED PRODUCTION KITCHEN!
        g_int.add_world_box(-807.36, -795.2, -129.6, -112.6, z_flr, z_fin, "MRDH_KitchenTile")
        # Enclosing full-height Kitchen Back Partition Wall + Subway Tile Backsplash (blocks view into central stairwell!)
        g_int.add_world_box(-807.56, -807.38, -129.5, -112.7, z_flr, z_clg, "MRDH_Plaster")
        g_int.add_world_box(-807.372, -807.352, -129.4, -112.8, z_fin, z_fin + 2.28, "MRDH_SubwayTile")
        # South & North kitchen return side walls framing the commercial cookline cleanly (start at z_fin -> 0 SAT w/ quarry tile!)
        g_int.add_world_box(-807.38, -805.2, -129.5, -129.34, z_fin, z_clg, "MRDH_Plaster")
        g_int.add_world_box(-807.38, -805.2, -112.86, -112.7, z_fin, z_clg, "MRDH_Plaster")

        # Oak & Stainless Front Serving Counter facing East dining seating (X = -805.2..-804.2, Y = -128.5..-113.5)
        g_furn.add_world_box(-805.2, -804.2, -128.5, -113.5, z_fin, z_fin + 0.96, "MRDH_Oak")
        g_furn.add_world_box(-805.3, -804.1, -128.6, -113.4, z_fin + 0.96, z_fin + 1.03, "MRDH_Stainless")
        # Refrigerated Glass Sushi & Poke/Bowl Display Case on South Half of Serving Counter (Y = -128.0..-121.6)!
        g_furn.add_world_box(-805.12, -804.24, -128.0, -121.6, z_fin + 1.03, z_fin + 1.13, "MRDH_DarkBronze")
        # Colorful sushi & bowl ingredient prep pans inside the refrigerated case
        pan_mats = ("MRDH_SofaTerracotta", "MRDH_SofaSage", "MRDH_SofaGold", "MRDH_BedSheet", "MRDH_BedBlush")
        for p_i in range(10):
            py_pan = -127.65 + p_i * 0.60
            g_furn.add_world_box(-805.00, -804.40, py_pan - 0.22, py_pan + 0.22, z_fin + 1.13, z_fin + 1.22, "MRDH_Stainless")
            g_furn.add_world_box(-804.96, -804.44, py_pan - 0.18, py_pan + 0.18, z_fin + 1.22, z_fin + 1.25, pan_mats[p_i % len(pan_mats)])
        # Glass display case top, front & end shields (using MRDH_Glass!)
        g_glass.add_world_box(-804.30, -804.25, -128.0, -121.6, z_fin + 1.13, z_fin + 1.54, "MRDH_Glass")
        g_glass.add_world_box(-805.12, -804.25, -128.0, -121.6, z_fin + 1.54, z_fin + 1.565, "MRDH_Glass")
        # North half sneeze guard + POS register terminal
        g_glass.add_world_box(-804.34, -804.28, -121.2, -114.0, z_fin + 1.03, z_fin + 1.48, "MRDH_Glass")
        add_monitor_unit(g_furn, Vector((0.0, 0.0, 0.0)), Vector((0.0, 1.0, 0.0)), Vector((1.0, 0.0, 0.0)),
                         -115.2, -804.75, -1.0, z_fin + 1.03, width=0.38)

        # Back-of-House Commercial Cookline & Prep Equipment along the Tiled Kitchen Back Wall (X = -807.30..-806.30)!
        # Double-door stainless commercial reach-in cooler/freezer on South end (Y = -128.8..-125.2) w/ vertical chrome door handles
        g_furn.add_world_box(-807.30, -806.35, -128.8, -125.2, z_fin, z_fin + 2.18, "MRDH_Stainless")
        for ry_c in (-127.9, -126.1):
            g_furn.add_world_box(-806.34, -806.32, ry_c - 0.84, ry_c + 0.84, z_fin + 0.14, z_fin + 2.12, "MRDH_MetalVent")
            g_furn.add_world_box(-806.31, -806.26, ry_c - 0.04, ry_c + 0.04, z_fin + 0.96, z_fin + 1.46, "MRDH_Chrome")
        # Stainless Prep Table + Undershelf + Cutting Boards (Y = -124.8..-120.8)
        g_furn.add_world_box(-807.30, -806.35, -124.8, -120.8, z_fin + 0.88, z_fin + 0.94, "MRDH_Stainless")
        g_furn.add_world_box(-807.26, -806.40, -124.7, -120.9, z_fin + 0.26, z_fin + 0.30, "MRDH_Stainless")
        for ly_t in (-124.72, -122.80, -120.90):
            for lx_t in (-807.25, -806.44):
                g_furn.add_world_box(lx_t, lx_t + 0.05, ly_t, ly_t + 0.05, z_fin, z_fin + 0.88, "MRDH_Stainless")
        # Commercial Wok / Griddle Cookline & Rice Cookers under Exhaust Hood (Y = -120.4..-113.6)
        g_furn.add_world_box(-807.30, -806.35, -120.4, -113.6, z_fin, z_fin + 0.92, "MRDH_Stainless")
        g_furn.add_world_box(-807.22, -806.42, -120.0, -116.4, z_fin + 0.92, z_fin + 1.00, "MRDH_DarkBronze")  # flat-top grill burners
        for ry_rc in (-115.6, -114.6):
            g_furn.add_world_box(-807.12, -806.58, ry_rc - 0.24, ry_rc + 0.24, z_fin + 0.92, z_fin + 1.24, "MRDH_Chrome")  # commercial rice cookers
        # Wall-mounted stainless storage shelves stacked with ceramic bowls on tiled back wall (Y = -124.6..-121.0)
        for sz_sh in (1.42, 1.82):
            g_furn.add_world_box(-807.34, -806.92, -124.6, -121.0, z_fin + sz_sh, z_fin + sz_sh + 0.035, "MRDH_Stainless")
            for by_st in (-124.2, -123.5, -122.8, -122.1, -121.4):
                g_furn.add_world_box(-807.24, -807.00, by_st - 0.12, by_st + 0.12, z_fin + sz_sh + 0.035, z_fin + sz_sh + 0.20, "MRDH_Porcelain")

        # Continuous Overhead Stainless Exhaust Hood & Illuminated Retail Menu Boards ("SUSHI BOSS" & "1BOWL" zone!)
        g_furn.add_world_box(-807.36, -805.75, -128.4, -113.6, z_fin + 2.24, z_clg, "MRDH_Stainless")
        for mb_y0, mb_y1, accent_m in (
            (-127.6, -124.2, "MRDH_SofaTerracotta"),
            (-123.4, -119.6, "MRDH_PurdueGold"),
            (-118.8, -114.6, "MRDH_SofaSage"),
        ):
            # Dark framed menu board housing proudly mounted on East hood face
            g_furn.add_world_box(-805.74, -805.68, mb_y0, mb_y1, z_fin + 2.34, z_fin + 3.12, "MRDH_DarkBronze")
            g_furn.add_world_box(-805.68, -805.65, mb_y0 + 0.06, mb_y1 - 0.06, z_fin + 2.40, z_fin + 2.94, "MRDH_MenuGlow")
            g_furn.add_world_box(-805.68, -805.65, mb_y0 + 0.06, mb_y1 - 0.06, z_fin + 2.94, z_fin + 3.06, accent_m)
        # Under-hood warm commercial cookline lighting
        add_ceiling_light(g_ceil, "LT_F1_Kitchen_S", Vector((-806.1, -124.0)), z_fin + 2.24,
                          power=180.0, size=(0.55, 2.2), color=(1.0, 0.97, 0.92), kind="linear")
        add_ceiling_light(g_ceil, "LT_F1_Kitchen_N", Vector((-806.1, -117.5)), z_fin + 2.24,
                          power=180.0, size=(0.55, 2.2), color=(1.0, 0.97, 0.92), kind="linear")
        # 6 Sunny East Cafe Dining Tables + 24 Mid-Century Chairs along the East Windows!
        for row_idx, cy in enumerate((-127.8, -124.2, -118.0, -114.4)):
            for col_idx, cx in enumerate((-801.8, -798.2)):
                add_table(g_furn, cx - 0.62, cx + 0.62, cy - 0.48, cy + 0.48, z_fin, h=0.75, top_mat="MRDH_Oak")
                cm = "MRDH_SofaTerracotta" if (row_idx + col_idx) % 2 == 0 else "MRDH_SofaNavy"
                add_dining_chair(g_furn, Vector((cx, cy - 0.72, 0.0)), Vector((0, 1, 0)), z_fin, seat_mat=cm)
                add_dining_chair(g_furn, Vector((cx, cy + 0.72, 0.0)), Vector((0, -1, 0)), z_fin, seat_mat=cm)
                add_dining_chair(g_furn, Vector((cx - 0.86, cy, 0.0)), Vector((1, 0, 0)), z_fin, seat_mat=cm)
                add_dining_chair(g_furn, Vector((cx + 0.86, cy, 0.0)), Vector((-1, 0, 0)), z_fin, seat_mat=cm)
        for cy in (-127.5, -121.0, -114.5):
            add_ceiling_light(g_ceil, f"LT_F1_Dining_{cy:.0f}", Vector((-800.5, cy)), z_clg,
                              power=300.0, size=(1.6, 0.65), color=(1.0, 0.96, 0.90), kind="linear")

    # ==================================================================
    # UPPER FLOORS (F2, F3, F4) — WEST OVERLOOK LOUNGE, N/S STUDY LOUNGES, EAST KITCHENETTE & SUITES
    # ==================================================================
    else:
        # 1. WEST FRONT-LAWN OVERLOOK LOUNGE (X = -833.8..-820.5, Y = -128.5..-113.8)
        g_int.add_world_box(-833.8, -820.5, -128.5, -113.8, z_flr, z_fin, "MRDH_FloorWood")
        g_furn.add_world_box(-831.2, -822.4, -126.0, -116.2, z_fin, z_fin + 0.012, "MRDH_LoungeRug")
        # Facing sofas + armchairs + coffee table
        add_sofa(g_furn, Vector((-827.0, -117.5, 0.0)), Vector((0, -1, 0)), z_fin + 0.012, length=2.35, fabric="MRDH_SofaCream")
        add_sofa(g_furn, Vector((-827.0, -124.7, 0.0)), Vector((0, 1, 0)), z_fin + 0.012, length=2.35, fabric="MRDH_SofaNavy")
        add_armchair(g_furn, Vector((-823.8, -121.1, 0.0)), Vector((-1, 0, 0)), z_fin + 0.012, fabric="MRDH_SofaGold")
        add_table(g_furn, -828.2, -825.8, -122.0, -120.2, z_fin + 0.012, h=0.45, top_mat="MRDH_Walnut")
        # Window-side study bar counter overlooking Martin Jischke Dr (stopped 0.45 m from glass, 0.74 m tall -> 0 blocked!)
        add_table(g_furn, -833.2, -832.5, -125.5, -116.7, z_fin, h=0.75, top_mat="MRDH_Oak")
        for sy in (-124.2, -122.1, -120.0, -117.9):
            add_dining_chair(g_furn, Vector((-832.1, sy, 0.0)), Vector((-1, 0, 0)), z_fin, seat_mat="MRDH_SofaSage")
        add_potted_plant(g_furn, -832.8, -127.4, z_fin, h=1.35)
        add_potted_plant(g_furn, -832.8, -114.8, z_fin, h=1.35)
        for ly in (-124.0, -118.2):
            add_ceiling_light(g_ceil, f"LT_F{floor_idx}_WestLounge_{ly:.0f}", Vector((-827.5, ly)), z_clg,
                              power=250.0, size=(1.1, 1.1), color=(1.0, 0.93, 0.84))

        # 2. SOUTH GROUP STUDY & COLLABORATION LOUNGE (stopped at Y=-130.25 cleanly clear of whiteboard wall -> 0 SAT!)
        g_int.add_world_box(-828.4, -804.8, -142.2, -130.25, z_flr, z_fin, "MRDH_CorridorCarpet")
        for gx in (-823.2, -816.6, -810.0):
            add_table(g_furn, gx - 1.45, gx + 1.45, -137.4, -135.8, z_fin, h=0.75, top_mat="MRDH_Oak")
            for dx in (-0.95, 0.0, 0.95):
                add_dining_chair(g_furn, Vector((gx + dx, -137.75, 0.0)), Vector((0, 1, 0)), z_fin, seat_mat="MRDH_SofaNavy")
                add_dining_chair(g_furn, Vector((gx + dx, -135.45, 0.0)), Vector((0, -1, 0)), z_fin, seat_mat="MRDH_SofaGold")
        # Study lounge bookshelves & wall whiteboard on North partition wall
        g_int.add_world_box(-821.5, -811.7, -130.2, -129.9, z_flr, z_clg, "MRDH_Plaster")
        g_furn.add_world_box(-819.5, -813.7, -130.26, -130.21, z_fin + 1.05, z_fin + 2.25, "MRDH_Whiteboard")
        add_bookcase(g_furn, -826.5, -822.5, -130.5, -130.0, z_fin, h=2.05)
        add_bookcase(g_furn, -810.7, -806.7, -130.5, -130.0, z_fin, h=2.05)
        for lx in (-823.2, -816.6, -810.0):
            add_ceiling_light(g_ceil, f"LT_F{floor_idx}_SouthStudy_{lx:.0f}", Vector((lx, -136.5)), z_clg,
                              power=250.0, size=(1.6, 0.55), color=(1.0, 0.96, 0.90), kind="linear")

        # 3. NORTH FLOOR STUDY & TV LOUNGE (X = -828.4..-804.8, Y = -112.0..-99.9)
        g_int.add_world_box(-828.4, -804.8, -112.0, -99.9, z_flr, z_fin, "MRDH_FloorWood")
        # West half: Quiet Study Tables
        for gx in (-824.0, -819.4):
            add_table(g_furn, gx - 1.15, gx + 1.15, -106.8, -105.4, z_fin, h=0.75, top_mat="MRDH_Walnut")
            for dx in (-0.60, 0.60):
                add_dining_chair(g_furn, Vector((gx + dx, -107.15, 0.0)), Vector((0, 1, 0)), z_fin, seat_mat="MRDH_SofaSage")
                add_dining_chair(g_furn, Vector((gx + dx, -105.05, 0.0)), Vector((0, -1, 0)), z_fin, seat_mat="MRDH_SofaSage")
        # East half: Floor TV Social Lounge
        g_furn.add_world_box(-814.5, -806.8, -109.5, -102.5, z_fin, z_fin + 0.012, "MRDH_RugTerracotta")
        add_sofa(g_furn, Vector((-810.6, -103.5, 0.0)), Vector((0, -1, 0)), z_fin + 0.012, length=2.35, fabric="MRDH_SofaCream")
        add_sofa(g_furn, Vector((-810.6, -108.5, 0.0)), Vector((0, 1, 0)), z_fin + 0.012, length=2.35, fabric="MRDH_SofaGold")
        add_table(g_furn, -811.6, -809.6, -106.6, -105.4, z_fin + 0.012, h=0.45, top_mat="MRDH_Walnut")
        add_ceiling_light(g_ceil, f"LT_F{floor_idx}_NorthStudy", Vector((-821.8, -106.0)), z_clg, power=250.0, size=(1.3, 1.3))
        add_ceiling_light(g_ceil, f"LT_F{floor_idx}_NorthTV", Vector((-810.8, -106.0)), z_clg, power=250.0, size=(1.3, 1.3))

        # 4. EAST COMMUNITY KITCHENETTE & RA/QUIET STUDY SUITES (X = -807.2..-795.2, Y = -132.8..-109.2)
        g_int.add_world_box(-807.2, -795.2, -125.0, -117.2, z_flr, z_fin, "MRDH_KitchenTile")
        # Kitchenette base cabinets, marble countertop, stainless fridge & dining table
        g_furn.add_world_box(-807.0, -806.2, -124.2, -118.0, z_fin, z_fin + 0.88, "MRDH_Oak")
        g_furn.add_world_box(-807.05, -806.15, -124.25, -117.95, z_fin + 0.88, z_fin + 0.93, "MRDH_Marble")
        g_furn.add_world_box(-807.0, -806.1, -125.1, -124.25, z_fin, z_fin + 1.98, "MRDH_Stainless")
        add_table(g_furn, -802.2, -799.2, -122.0, -120.2, z_fin, h=0.75, top_mat="MRDH_Oak")
        for dx in (-801.4, -800.0):
            add_dining_chair(g_furn, Vector((dx, -122.4, 0.0)), Vector((0, 1, 0)), z_fin, seat_mat="MRDH_SofaNavy")
            add_dining_chair(g_furn, Vector((dx, -119.8, 0.0)), Vector((0, -1, 0)), z_fin, seat_mat="MRDH_SofaNavy")
        # North & South East-facing Study/RA Suites (strictly clear of N/S lounge floors at Y=-130.0 & -112.0!)
        for sy0, sy1 in ((-129.8, -125.4), (-116.8, -112.2)):
            g_int.add_world_box(-807.2, -795.2, sy0, sy1, z_flr, z_fin, "MRDH_FloorWood")
            sm = 0.5 * (sy0 + sy1)
            add_table(g_furn, -802.8, -799.2, sm - 0.75, sm + 0.75, z_fin, h=0.75, top_mat="MRDH_Walnut")
            add_sofa(g_furn, Vector((-805.2, sm, 0.0)), Vector((1, 0, 0)), z_fin, length=2.05, fabric="MRDH_SofaCream")
        for cy in (-129.0, -121.1, -113.2):
            add_ceiling_light(g_ceil, f"LT_F{floor_idx}_East_{cy:.0f}", Vector((-801.0, cy)), z_clg,
                              power=240.0, size=(1.2, 0.8), color=(1.0, 0.95, 0.88))


# ==============================================================================
# 11. FULL ASSEMBLY, NATIVE CYCLES LIGHT CREATION & SAVE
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
    scene.view_settings.look = "AgX - Base Contrast"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    coll = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    coll.objects.link(root)

    build_materials()
    LIGHTS_SPEC.clear()

    # Organized per-floor meshes for razor-sharp floor cutaways & clean asset hierarchy
    g_porch = MeshGroup("MRDH_Porch_and_Stoops")
    g_roof = MeshGroup("MRDH_Roof_and_Penthouse")
    all_groups: list[MeshGroup] = [g_porch, g_roof]

    # Build West Entrance Porch (exact GIS v00..v03) + wing stoops
    build_west_entrance_porch_and_stoops(g_porch)

    # Build all 4 floors cleanly!
    for f_idx, fname, z_flr, z_clg, z_b0, z_b1 in FLOOR_SPECS:
        g_ext = MeshGroup(f"MRDH_Exterior_{fname}")
        g_glass = MeshGroup(f"MRDH_Glazing_{fname}")
        g_int = MeshGroup(f"MRDH_Interior_{fname}")
        g_furn = MeshGroup(f"MRDH_Furnishings_{fname}")
        g_ceil = MeshGroup(f"MRDH_Ceiling_{fname}")
        all_groups.extend([g_ext, g_glass, g_int, g_furn, g_ceil])

        # 1. Floor structural slab (terrazzo base across full X-plan footprint, inset 8 mm from inner plaster!)
        z_slab_bot = Z_BASE if f_idx == 1 else (z_flr - 0.16)
        g_int.add_prism(SLAB16, z_slab_bot, z_flr, "MRDH_Terrazzo")

        # 2. Ceiling plane slab (Z_CLG to Z_CLG + 0.12 -> leaves clean gap below next floor slab!)
        g_ceil.add_prism(SLAB16, z_clg, z_clg + 0.12, "MRDH_Ceiling")

        # 3. Ground Indiana limestone plinth (F1 only, built inside build_punched_edge_floor so doors stay flush!)
        if f_idx == 1:
            z_brick_bot = Z_PLINTH_TOP
        else:
            prev_band_top = FLOOR_SPECS[f_idx - 2][5]
            z_brick_bot = prev_band_top
        z_brick_top = z_b0

        # Upper horizontal limestone stringcourse (between floors) or roof cornice frieze (F4)
        proj = 0.055 if f_idx == 4 else (0.042 if f_idx == 1 else 0.034)
        add_perimeter_limestone_band(g_ext, z_b0, z_b1, out_proj=proj, in_depth=WALL_BRICK_T)

        # 4. All 16 exterior perimeter edges with punched openings & recessed mid-century windows/doors
        for edge_idx in range(16):
            ops = compute_edge_openings(edge_idx, f_idx, z_flr, z_clg)
            build_punched_edge_floor(g_ext, g_glass, g_int, edge_idx, z_flr, z_clg,
                                     z_brick_bot, z_brick_top, ops, add_f1_plinth=(f_idx == 1))

        # 5. Central Core Hub Interior (Lobby/Front Desk, Main Lounge, Piano/Media, Dining Cafe / Upper Lounges)
        build_central_core_interior_floor(g_int, g_furn, g_ceil, g_glass, f_idx, z_flr, z_clg)

        # 6. All 4 Radiating Residential Wings (SW, SE, NE, NW)
        for w in WINGS.values():
            build_wing_interior_floor(g_int, g_furn, g_ceil, g_glass, w, f_idx, z_flr, z_clg)

    # Build Flat Roof Deck, Parapets, Limestone Coping, Elevator Penthouse & Rooftop Mechanical
    build_roof_and_mechanical(g_roof)

    # Finalize all meshes
    objs = [grp.finalize(coll, root) for grp in all_groups]

    # Instantiate 100% Native Invisible Cycles AREA lights
    for name, loc, (sx, sy), power, col, rot_z in LIGHTS_SPEC:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.shape = "RECTANGLE"
        ldata.size = sx
        ldata.size_y = sy
        ldata.energy = power
        ldata.color = col
        ldata.spread = math.radians(150.0)
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = loc
        lobj.rotation_euler = (0.0, 0.0, rot_z)
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False
        coll.objects.link(lobj)
        lobj.parent = root

    # Ensure ZERO stray images, fonts, or libraries
    for img in list(bpy.data.images):
        bpy.data.images.remove(img)
    for ft in list(bpy.data.fonts):
        if ft.filepath and ft.filepath != "<builtin>":
            bpy.data.fonts.remove(ft)

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_BLEND))

    tot_v = sum(len(o.data.vertices) for o in objs)
    tot_f = sum(len(o.data.polygons) for o in objs)
    print(f"[MEREDITH r01] SAVED {OUT_BLEND}: {len(coll.objects)} objects "
          f"({len(objs)} meshes: {tot_v} verts / {tot_f} faces, "
          f"{len(LIGHTS_SPEC)} native invisible AREA lights, 1 root empty, "
          f"{len(bpy.data.materials)} procedural materials, {len(bpy.data.images)} images)")


if __name__ == "__main__":
    build_all()
