"""
Second-Pass Full Exterior + Complete 2-Level Walkable Interior Builder
Purdue Hillel Foundation (SOHIL) — 912 W State St / 912 Mitch Daniels Blvd, West Lafayette, IN
Queue Rank 61 | GIS FID 803 | Built 1951 (Mid-Century Modern Indiana Limestone & Glass)

Preserves exact stable identity from modular/manifest.json:
  - Asset path:  modular/buildings/massing_hillel_36d2ba1.blend
  - Scene:       Building_massing_hillel_36d2ba1
  - Collection:  Asset_massing_hillel_36d2ba1
  - Root Empty:  AssetRoot_massing_hillel_36d2ba1 (identity at (0,0,0), campus world space)

Architecture grounded in:
  - Purdue GIS FID 803 12-vertex stepped polygon (610.95 m^2, campus world space)
  - Esri World Imagery z19 aerial (esri_z19_hillel_roof.png)
  - Tippecanoe County Sketch Plan V101 & BZA-2010 Minutes (2019)
  - Purdue Hillel Spring 2022 & Spring 2023 Newsletters + purduehillel_org_hero.jpg:
      * 1951 Mid-Century Modern split-face coursed warm-buff Indiana limestone exterior
      * South State St elevation: two 4-bay white-framed tall window groups flanking a
        cedar-brown coffered wood feature wall under an open-beam cedar pergola overhang;
        deeply recessed limestone main entry porch with paired bronze trellis posts,
        dark walnut double doors & transom; prominent limestone sign pier with raised 3D
        "B'NAI B'RITH / HILLEL / FOUNDATION" metallic lettering; projecting SE wraparound
        glass corner (4 wide S bays + 4 E bays) beneath broad cantilevered pale roof eave;
        rooftop coursed Indiana limestone fireplace chimney mass; freestanding black
        "Hillel / Purdue University" lawn monument sign.
      * Level 1 Main Floor (Z=0.22..3.48 m): Entry Foyer (terrazzo, mezuzah, Tree-of-Life
        donor wall), West-South Sanctuary & Shabbat Social Hall (golden-oak paneled Mizrach
        bimah & Aron HaKodesh with velvet Torah scrolls, vibrant stained-glass Star of David,
        glowing Ner Tamid, US & Israeli flags, oak lectern, pews, Shabbat/Bagel Break dining
        tables & menorah), SE Fireside Student Lounge & Judaica Library (coursed limestone
        fireplace with oak mantel & glowing hearth beneath chimney, burnt-orange mid-century
        sofas, study tables, floor-to-ceiling bookcases, perpetual coffee/tea/bagel bar),
        NW Dual Kosher Kitchen (color-coded Dairy & Meat zones with ranges, hoods, sinks,
        refrigerators, prep islands & NW dry-goods pantry), North Rear Parking Vestibule,
        Executive Director & Rabbi offices, JLF Seminar/Board Room, ADA Men's/Women's
        Restrooms, and open Stairwell to Lower Level.
      * Lower Level Basement (Z=-2.88..-0.18 m): Walkable Student Rec & Movie Lounge
        (sectional, TV console, ping-pong table, game table, study carrels), Music/Choir
        Rehearsal Room (upright piano, acoustic slats), Kosher Bulk & Passover Dish Vault,
        Lower Men's/Women's Restrooms, and Mechanical/Boiler Room.

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
    --background --threads 2 \
    --python modular/buildings/build_massing_hillel_36d2ba1_second_pass.py < /dev/null
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

# =============================================================================
# 1. EXACT ASSET IDENTITY & CAMPUS-WORLD ORTHOGONAL COORDINATE FRAME (GIS FID 803)
# =============================================================================
ASSET_ID = "massing_hillel_36d2ba1"
ASSET_REL = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

# Orthogonal basis aligned to the 12-vertex GIS FID 803 footprint (max err 54 mm)
# +u = East along W State St / Mitch Daniels Blvd (-1.14045 deg from +X)
# +v = North along Waldron St (+88.85955 deg from +X)
CX = -322.0000
CY = -330.0000
THETA = math.radians(-1.1404524863908034)
CT = math.cos(THETA)
ST = math.sin(THETA)

# Exact 12-vertex GIS rectilinear wall planes in (u, v) meters
U_WEST   = -15.2594   # West facade along Waldron St
U_SW_IN  = -14.4402   # SW corner notch step-in (0.82 m east of U_WEST)
U_NW_E   =  -7.2459   # East wall of projecting NW kitchen/pantry wing
U_S_STEP =   1.4940   # South facade step between recessed entry & projecting SE wing
U_N_STEP =   8.9972   # North facade subtle step (0.50 m)
U_EAST   =  15.8498   # East facade along 12-ft alley

V_SE_S   = -11.2154   # South facade of projecting SE Fireside Lounge wing
V_SW_S   = -10.0387   # South facade of West-South Sanctuary / Social Hall
V_SW_IN  =  -8.5204   # North edge of SW corner notch
V_NE_N   =   7.1330   # North facade of NE section (offices / conference)
V_NC_N   =   7.6290   # North facade of central section (rear entry / stair / restrooms)
V_NW_N   =  13.7523   # North facade of projecting NW wing

# Wall thicknesses
W_EXT = 0.32          # Exterior limestone / insulated cavity wall thickness
W_INT = 0.16          # Standard interior partition thickness
W_BSM = 0.36          # Basement foundation wall thickness

# Inner exterior wall planes (main floor)
UI_W    = U_WEST   + W_EXT   # -14.9394
UI_SW   = U_SW_IN  + W_EXT   # -14.1202
UI_NW_E = U_NW_E   - W_EXT   #  -7.5659
UI_E    = U_EAST   - W_EXT   #  15.5298
VI_SE_S = V_SE_S   + W_EXT   # -10.8954
VI_SW_S = V_SW_S   + W_EXT   #  -9.7187
VI_SW_I = V_SW_IN  + W_EXT   #  -8.2004
VI_NE_N = V_NE_N   - W_EXT   #   6.8130
VI_NC_N = V_NC_N   - W_EXT   #   7.3090
VI_NW_N = V_NW_N   - W_EXT   #  13.4323

# Recessed main South entry porch geometry
U_PORCH_W = -1.72
U_PORCH_E = U_S_STEP         # +1.4940
V_PORCH_N = -7.80            # Exterior face of recessed entry door wall
VI_PORCH  = V_PORCH_N + W_EXT  # -7.48 interior foyer south face

# Vertical elevation datums (m, Z=0.00 exterior lawn grade)
Z_GRADE   =  0.00
Z_B_FLR   = -2.88            # Lower Level (Basement) finished floor
Z_B_CLG   = -0.18            # Lower Level finished ceiling (2.70 m clear)
Z_L1_FLR  =  0.22            # Main Level finished floor (0.40 m structural floor assembly)
Z_L1_CLG  =  3.48            # Main Level clear ceiling (3.26 m clear Mid-Century height)
Z_ROOF_DK =  3.90            # Main flat roof membrane deck
Z_PARAPET =  4.14            # Main fascia / parapet coping top
Z_EAVE_B  =  3.52            # Cantilevered soffit underside
Z_NW_CLG  =  3.18            # NW Kitchen/Pantry wing ceiling (stepped slightly lower)
Z_NW_DK   =  3.56            # NW Wing flat roof membrane deck
Z_NW_PAR  =  3.76            # NW Wing fascia / coping top
Z_CHIM_T  =  5.28            # Limestone chimney top cap

# Key interior partition centerlines / faces
U_SANCT_E = U_PORCH_W - W_EXT  # -2.04 East Mizrach wall of Sanctuary (aligned flush w/ Entry West cheek wall!)
U_FOYER_E =  1.814           # West face of SE Lounge (aligned with SE wing west interior pier)
V_CORR_S  =  1.20            # South face of main East-West corridor (wall v=1.04..1.20)
V_CORR_N  =  3.00            # North face of main East-West corridor (wall v=3.00..3.16)
U_STAIR_W = -4.50            # Stairwell West wall
U_STAIR_E = -0.60            # Stairwell East wall
U_RR_MID  =  2.00            # Divider between Men's (-0.60..2.00) and Women's (2.00..4.60) Restrooms
U_RR_E    =  4.60            # East wall of Restrooms / West wall of Executive Director Office
U_OFF_MID = U_N_STEP - W_EXT # +8.6772 Divider between Director Office & Rabbi Office (aligned cleanly with N step!)
U_CONF_W  = 12.15            # Divider between Rabbi Office & JLF Conference Room
U_KIT_E   = -7.25            # Main Kitchen East / North Entry West divider (in south part up to corridor)
U_NENT_W  = -6.80            # North Vestibule West wall

# Basement bounds (cleanly inside main footprint, no NW wing excavation needed)
UB_W = -14.30
UB_E =  15.10
VB_S =  -9.50
VB_N =   6.70


def uvz(u, v, z):
    """Transform orthogonal building-local (u, v, z) to exact campus world (x, y, z)."""
    return Vector((CX + u * CT - v * ST, CY + u * ST + v * CT, z))


# =============================================================================
# 2. CLEAN SCENE INITIALIZATION & PORTABLE PROCEDURAL PBR MATERIAL LIBRARY
# =============================================================================
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0

    col = bpy.data.collections.new(COL_NAME)
    sc.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 1.0
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)
    return sc, col, root


MATS = {}


def make_mat(name):
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    out.location = (600, 0)
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.location = (250, 0)
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    MATS[name] = m
    return m, nt, bsdf, out


def add_obj_coords(nt, scale=(1.0, 1.0, 1.0)):
    tc = nt.nodes.new('ShaderNodeTexCoord')
    tc.location = (-900, 0)
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.location = (-700, 0)
    mp.inputs['Scale'].default_value = scale
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    return mp.outputs['Vector']


def build_materials():
    # 1. Coursed Split-Face Warm Buff Indiana Limestone (signature 1951 Hillel exterior + fireplace)
    m, nt, bsdf, _ = make_mat("Hillel_Indiana_Limestone")
    vec = add_obj_coords(nt, (1.0, 1.0, 1.0))
    # Rotate world/object coords into building UV for crisp horizontal courses
    mp_rot = nt.nodes.new('ShaderNodeMapping')
    mp_rot.inputs['Rotation'].default_value = (0.0, 0.0, -THETA)
    nt.links.new(vec, mp_rot.inputs['Vector'])

    # Brick texture for coursed ashlar blocks (long narrow Mid-Century limestone courses)
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(mp_rot.outputs['Vector'], sep.inputs['Vector'])
    # Combine X+Y as horizontal run so both E-W and N-S walls get crisp running courses
    add_xy = nt.nodes.new('ShaderNodeMath')
    add_xy.operation = 'ADD'
    nt.links.new(sep.outputs['X'], add_xy.inputs[0])
    nt.links.new(sep.outputs['Y'], add_xy.inputs[1])
    comb = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(add_xy.outputs['Value'], comb.inputs['X'])
    nt.links.new(sep.outputs['Z'], comb.inputs['Y'])

    brick = nt.nodes.new('ShaderNodeTexBrick')
    brick.offset = 0.5
    brick.inputs['Scale'].default_value = 2.6
    brick.inputs['Mortar Size'].default_value = 0.018
    brick.inputs['Mortar Smooth'].default_value = 0.15
    brick.inputs['Bias'].default_value = 0.05
    brick.inputs['Brick Width'].default_value = 1.65
    brick.inputs['Row Height'].default_value = 0.42
    brick.inputs['Color1'].default_value = (0.45, 0.39, 0.29, 1.0)  # Warm buff Indiana limestone
    brick.inputs['Color2'].default_value = (0.34, 0.29, 0.21, 1.0)  # Weathered warm buff-tan course
    brick.inputs['Mortar'].default_value = (0.18, 0.16, 0.12, 1.0)  # Crisp recessed mortar joint
    nt.links.new(comb.outputs['Vector'], brick.inputs['Vector'])

    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 14.0
    noise.inputs['Detail'].default_value = 8.0
    noise.inputs['Roughness'].default_value = 0.65
    nt.links.new(mp_rot.outputs['Vector'], noise.inputs['Vector'])

    mix_col = nt.nodes.new('ShaderNodeMix')
    mix_col.data_type = 'RGBA'
    mix_col.blend_type = 'MULTIPLY'
    mix_col.inputs['Factor'].default_value = 0.22
    nt.links.new(brick.outputs['Color'], mix_col.inputs['A'])
    nt.links.new(noise.outputs['Color'], mix_col.inputs['B'])
    nt.links.new(mix_col.outputs['Result'], bsdf.inputs['Base Color'])

    # Roughness variation
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = 0.72
    mr.inputs['To Max'].default_value = 0.92
    nt.links.new(noise.outputs['Fac'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], bsdf.inputs['Roughness'])

    # Combined split-face stone + mortar groove bump
    bump1 = nt.nodes.new('ShaderNodeBump')
    bump1.inputs['Strength'].default_value = 0.35
    bump1.inputs['Distance'].default_value = 0.012
    nt.links.new(brick.outputs['Fac'], bump1.inputs['Height'])
    bump2 = nt.nodes.new('ShaderNodeBump')
    bump2.inputs['Strength'].default_value = 0.18
    bump2.inputs['Distance'].default_value = 0.006
    nt.links.new(noise.outputs['Fac'], bump2.inputs['Height'])
    nt.links.new(bump1.outputs['Normal'], bump2.inputs['Normal'])
    nt.links.new(bump2.outputs['Normal'], bsdf.inputs['Normal'])

    # 2. Dressed Smooth Limestone Sill / Coping / Cap
    m, nt, bsdf, _ = make_mat("Hillel_Limestone_Trim")
    vec = add_obj_coords(nt, (3.0, 3.0, 3.0))
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 6.0
    n.inputs['Detail'].default_value = 6.0
    nt.links.new(vec, n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (0.42, 0.39, 0.32, 1.0)
    cr.color_ramp.elements[1].color = (0.52, 0.48, 0.40, 1.0)
    nt.links.new(n.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.68
    b = nt.nodes.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = 0.08
    nt.links.new(n.outputs['Fac'], b.inputs['Height'])
    nt.links.new(b.outputs['Normal'], bsdf.inputs['Normal'])

    # 3. Natural Straight-Grain Procedural Woods (anisotropic stretched Noise — zero zebra wave ripples!)
    def make_wood(name, col_a, col_b, rough=0.45, grain_axis='Z', bump_s=0.05):
        m, nt, bsdf, _ = make_mat(name)
        sc = (16.0, 16.0, 1.4) if grain_axis == 'Z' else ((1.6, 18.0, 16.0) if grain_axis == 'X' else (18.0, 1.6, 16.0))
        vec = add_obj_coords(nt, sc)
        mp_rot = nt.nodes.new('ShaderNodeMapping')
        mp_rot.inputs['Rotation'].default_value = (0.0, 0.0, -THETA)
        nt.links.new(vec, mp_rot.inputs['Vector'])
        n1 = nt.nodes.new('ShaderNodeTexNoise')
        n1.inputs['Scale'].default_value = 3.2
        n1.inputs['Detail'].default_value = 9.0
        n1.inputs['Roughness'].default_value = 0.62
        n1.inputs['Distortion'].default_value = 0.12
        nt.links.new(mp_rot.outputs['Vector'], n1.inputs['Vector'])
        cr = nt.nodes.new('ShaderNodeValToRGB')
        cr.color_ramp.elements[0].position = 0.28
        cr.color_ramp.elements[0].color = (*col_a, 1.0)
        cr.color_ramp.elements[1].position = 0.74
        cr.color_ramp.elements[1].color = (*col_b, 1.0)
        nt.links.new(n1.outputs['Fac'], cr.inputs['Fac'])
        nt.links.new(cr.outputs['Color'], bsdf.inputs['Base Color'])
        bsdf.inputs['Roughness'].default_value = rough
        b = nt.nodes.new('ShaderNodeBump')
        b.inputs['Strength'].default_value = bump_s
        b.inputs['Distance'].default_value = 0.004
        nt.links.new(n1.outputs['Fac'], b.inputs['Height'])
        nt.links.new(b.outputs['Normal'], bsdf.inputs['Normal'])

    make_wood("Hillel_Cedar_Wood", (0.12, 0.068, 0.036), (0.21, 0.125, 0.068), rough=0.56, grain_axis='X', bump_s=0.05)
    make_wood("Hillel_Dark_Walnut", (0.08, 0.044, 0.024), (0.16, 0.092, 0.050), rough=0.36, grain_axis='Z', bump_s=0.04)
    make_wood("Hillel_Golden_Oak", (0.39, 0.24, 0.11), (0.54, 0.36, 0.17), rough=0.38, grain_axis='Z', bump_s=0.04)
    make_wood("Hillel_Oak_Floor", (0.31, 0.19, 0.09), (0.43, 0.28, 0.13), rough=0.34, grain_axis='X', bump_s=0.04)

    # 4. Crisp White Painted Window Mullions / Fascia
    m, nt, bsdf, _ = make_mat("Hillel_White_Mullion")
    bsdf.inputs['Base Color'].default_value = (0.82, 0.81, 0.77, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.36

    # 5. Pale Cream Roof Fascia & Soffit Plaster
    m, nt, bsdf, _ = make_mat("Hillel_Fascia_Cream")
    bsdf.inputs['Base Color'].default_value = (0.64, 0.61, 0.55, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.52

    m, nt, bsdf, _ = make_mat("Hillel_Soffit_Plaster")
    bsdf.inputs['Base Color'].default_value = (0.58, 0.55, 0.49, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.72

    # 6. White / Light-Grey TPO Flat Membrane Roof (matches esri_z19_hillel_roof.png)
    m, nt, bsdf, _ = make_mat("Hillel_Roof_Membrane")
    vec = add_obj_coords(nt, (0.5, 0.5, 0.5))
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 3.5
    n.inputs['Detail'].default_value = 6.0
    nt.links.new(vec, n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (0.48, 0.49, 0.48, 1.0)
    cr.color_ramp.elements[1].color = (0.60, 0.60, 0.58, 1.0)
    nt.links.new(n.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.78
    b = nt.nodes.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = 0.08
    nt.links.new(n.outputs['Fac'], b.inputs['Height'])
    nt.links.new(b.outputs['Normal'], bsdf.inputs['Normal'])

    # 7. Architectural Low-E Clear Glazing (crisp sky Fresnel sheen + clear interior view)
    m, nt, bsdf, out = make_mat("Hillel_Glass_Clear")
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    mix = nt.nodes.new('ShaderNodeMixShader')
    transp = nt.nodes.new('ShaderNodeBsdfTransparent')
    transp.inputs['Color'].default_value = (0.76, 0.85, 0.87, 1.0)
    glossy = nt.nodes.new('ShaderNodeBsdfGlossy')
    glossy.inputs['Color'].default_value = (0.86, 0.94, 0.98, 1.0)
    glossy.inputs['Roughness'].default_value = 0.02
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.28
    nt.links.new(lw.outputs['Fresnel'], mix.inputs['Fac'])
    nt.links.new(transp.outputs['BSDF'], mix.inputs[1])
    nt.links.new(glossy.outputs['BSDF'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])

    # 8. Metals: Brushed Pewter Signage, Bronze Porch Trim, Brass Ritual/Hardware, Stainless Kitchen, Galvanized HVAC, Matte Black Sign
    def make_metal(name, col, metallic=0.88, rough=0.30):
        m, nt, bsdf, _ = make_mat(name)
        bsdf.inputs['Base Color'].default_value = (*col, 1.0)
        bsdf.inputs['Metallic'].default_value = metallic
        bsdf.inputs['Roughness'].default_value = rough

    make_metal("Hillel_Pewter_Letters", (0.14, 0.14, 0.15), metallic=0.72, rough=0.38)
    make_metal("Hillel_Bronze_Trim",    (0.18, 0.14, 0.10), metallic=0.72, rough=0.38)
    make_metal("Hillel_Brass",          (0.76, 0.58, 0.22), metallic=0.92, rough=0.22)
    make_metal("Hillel_Stainless",      (0.72, 0.74, 0.76), metallic=0.92, rough=0.24)
    make_metal("Hillel_Galvanized",     (0.46, 0.48, 0.50), metallic=0.78, rough=0.44)
    make_metal("Hillel_Black_Metal",    (0.018, 0.018, 0.022), metallic=0.22, rough=0.52)
    make_metal("Hillel_Mirror_Chrome",  (0.92, 0.94, 0.96), metallic=0.98, rough=0.03)

    # 9. Exterior Concrete Walkway / Entry Terrace & Lawn Sign Gold/White Text
    m, nt, bsdf, _ = make_mat("Hillel_Concrete")
    vec = add_obj_coords(nt, (1.5, 1.5, 1.5))
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 8.0
    n.inputs['Detail'].default_value = 6.0
    nt.links.new(vec, n.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color = (0.50, 0.49, 0.46, 1.0)
    cr.color_ramp.elements[1].color = (0.62, 0.61, 0.58, 1.0)
    nt.links.new(n.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.84

    m, nt, bsdf, _ = make_mat("Hillel_Sign_White")
    bsdf.inputs['Base Color'].default_value = (0.94, 0.94, 0.92, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.28

    m, nt, bsdf, _ = make_mat("Hillel_Purdue_Gold")
    bsdf.inputs['Base Color'].default_value = (0.76, 0.64, 0.36, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.32

    # 10. Interior Architectural Surfaces
    # Warm Cream Drywall / Plaster
    m, nt, bsdf, _ = make_mat("Hillel_Interior_Plaster")
    bsdf.inputs['Base Color'].default_value = (0.85, 0.82, 0.76, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.76

    # Soft Sage-Grey Accent Plaster (offices / lower level)
    m, nt, bsdf, _ = make_mat("Hillel_Plaster_Cool")
    bsdf.inputs['Base Color'].default_value = (0.78, 0.80, 0.78, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.76

    # Acoustic Ceiling Tile Grid (2x4 subtle grid)
    m, nt, bsdf, _ = make_mat("Hillel_Ceiling_ACT")
    vec = add_obj_coords(nt, (1.0, 1.0, 1.0))
    brick = nt.nodes.new('ShaderNodeTexBrick')
    brick.offset = 0.0
    brick.inputs['Scale'].default_value = 1.64
    brick.inputs['Mortar Size'].default_value = 0.025
    brick.inputs['Brick Width'].default_value = 2.0
    brick.inputs['Row Height'].default_value = 1.0
    brick.inputs['Color1'].default_value = (0.88, 0.87, 0.84, 1.0)
    brick.inputs['Color2'].default_value = (0.86, 0.85, 0.82, 1.0)
    brick.inputs['Mortar'].default_value = (0.72, 0.71, 0.69, 1.0)
    nt.links.new(vec, brick.inputs['Vector'])
    nt.links.new(brick.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.82

    # 1951 Speckled Terrazzo Floor (Foyer, Corridor, Stairs)
    m, nt, bsdf, _ = make_mat("Hillel_Terrazzo")
    vec = add_obj_coords(nt, (4.0, 4.0, 4.0))
    vor = nt.nodes.new('ShaderNodeTexVoronoi')
    vor.inputs['Scale'].default_value = 18.0
    nt.links.new(vec, vor.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position = 0.2
    cr.color_ramp.elements[0].color = (0.74, 0.70, 0.62, 1.0)
    e1 = cr.color_ramp.elements.new(0.65)
    e1.color = (0.58, 0.54, 0.46, 1.0)
    cr.color_ramp.elements[2].position = 0.88
    cr.color_ramp.elements[2].color = (0.36, 0.32, 0.27, 1.0)
    nt.links.new(vor.outputs['Distance'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.26

    # Commercial Kitchen Quarry Tile Floor
    m, nt, bsdf, _ = make_mat("Hillel_Quarry_Tile")
    vec = add_obj_coords(nt, (2.0, 2.0, 2.0))
    brick = nt.nodes.new('ShaderNodeTexBrick')
    brick.offset = 0.0
    brick.inputs['Scale'].default_value = 3.2
    brick.inputs['Mortar Size'].default_value = 0.03
    brick.inputs['Brick Width'].default_value = 1.0
    brick.inputs['Row Height'].default_value = 1.0
    brick.inputs['Color1'].default_value = (0.42, 0.24, 0.18, 1.0)
    brick.inputs['Color2'].default_value = (0.38, 0.22, 0.16, 1.0)
    brick.inputs['Mortar'].default_value = (0.28, 0.26, 0.24, 1.0)
    nt.links.new(vec, brick.inputs['Vector'])
    nt.links.new(brick.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.46

    # Restroom Ceramic Tile (Light Cream / Blue-Grey)
    m, nt, bsdf, _ = make_mat("Hillel_Restroom_Tile")
    vec = add_obj_coords(nt, (2.0, 2.0, 2.0))
    brick = nt.nodes.new('ShaderNodeTexBrick')
    brick.offset = 0.5
    brick.inputs['Scale'].default_value = 4.0
    brick.inputs['Mortar Size'].default_value = 0.025
    brick.inputs['Brick Width'].default_value = 1.6
    brick.inputs['Row Height'].default_value = 0.8
    brick.inputs['Color1'].default_value = (0.82, 0.84, 0.85, 1.0)
    brick.inputs['Color2'].default_value = (0.78, 0.80, 0.82, 1.0)
    brick.inputs['Mortar'].default_value = (0.62, 0.63, 0.64, 1.0)
    nt.links.new(vec, brick.inputs['Vector'])
    nt.links.new(brick.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.24

    # Simple solid/fabric/accent PBR helper
    def make_simple(name, col, rough=0.65, metallic=0.0):
        m, nt, bsdf, _ = make_mat(name)
        bsdf.inputs['Base Color'].default_value = (*col, 1.0)
        bsdf.inputs['Roughness'].default_value = rough
        bsdf.inputs['Metallic'].default_value = metallic

    make_simple("Hillel_Porcelain",      (0.93, 0.93, 0.92), rough=0.14)
    make_simple("Hillel_Counter_Quartz", (0.84, 0.82, 0.78), rough=0.22)
    make_simple("Hillel_Orange_Leather", (0.72, 0.29, 0.09), rough=0.44)  # Iconic Hillel orange sofas!
    make_simple("Hillel_Brown_Fabric",   (0.28, 0.19, 0.13), rough=0.82)
    make_simple("Hillel_Navy_Velvet",    (0.08, 0.14, 0.34), rough=0.86)  # Torah mantle & lounge rug
    make_simple("Hillel_Burgundy_Velvet",(0.42, 0.07, 0.11), rough=0.86)
    make_simple("Hillel_Tablecloth",     (0.92, 0.91, 0.88), rough=0.82)  # Crisp Shabbat linen
    make_simple("Hillel_Carpet_Blue",    (0.18, 0.26, 0.38), rough=0.90)
    make_simple("Hillel_Carpet_Warm",    (0.45, 0.40, 0.34), rough=0.90)
    make_simple("Hillel_Drape_Linen",    (0.66, 0.62, 0.54), rough=0.88)
    make_simple("Hillel_Firebrick",      (0.18, 0.11, 0.08), rough=0.92)
    make_simple("Hillel_Dairy_Blue",     (0.14, 0.38, 0.68), rough=0.38)  # Kosher Dairy accent
    make_simple("Hillel_Meat_Red",       (0.66, 0.14, 0.14), rough=0.38)  # Kosher Meat accent
    make_simple("Hillel_Passover_Gold",  (0.76, 0.58, 0.16), rough=0.38)  # Kosher Passover accent
    make_simple("Hillel_Green_Felt",     (0.10, 0.34, 0.22), rough=0.85)  # Ping-pong / game table
    make_simple("Hillel_Blue_Table",     (0.11, 0.24, 0.44), rough=0.45)  # Ping-pong top
    make_simple("Hillel_Challah",        (0.68, 0.42, 0.16), rough=0.52)
    make_simple("Hillel_Flag_White",     (0.94, 0.94, 0.93), rough=0.78)
    make_simple("Hillel_Flag_Blue",      (0.06, 0.22, 0.58), rough=0.78)
    make_simple("Hillel_Flag_Red",       (0.64, 0.10, 0.12), rough=0.78)
    make_simple("Hillel_Whiteboard",     (0.92, 0.93, 0.94), rough=0.16)
    make_simple("Hillel_TV_Screen",      (0.03, 0.035, 0.045), rough=0.08)
    make_simple("Hillel_Boiler_Teal",    (0.16, 0.36, 0.42), rough=0.42, metallic=0.45)
    make_simple("Hillel_Concrete_Bsm",   (0.46, 0.45, 0.43), rough=0.86)
    make_simple("Hillel_Vinyl_Tile",     (0.64, 0.62, 0.57), rough=0.42)
    make_simple("Hillel_Book_Red",       (0.48, 0.12, 0.12), rough=0.70)
    make_simple("Hillel_Book_Blue",      (0.12, 0.22, 0.44), rough=0.70)
    make_simple("Hillel_Book_Green",     (0.14, 0.34, 0.20), rough=0.70)
    make_simple("Hillel_Book_Tan",       (0.62, 0.52, 0.36), rough=0.70)
    make_simple("Hillel_Leaf_Green",     (0.16, 0.36, 0.14), rough=0.68)

    make_simple("Hillel_Pillow_Cream",   (0.84, 0.80, 0.72), rough=0.88)
    make_simple("Hillel_Pillow_Gold",    (0.76, 0.56, 0.20), rough=0.88)
    make_simple("Hillel_Charred_Wood",   (0.09, 0.055, 0.035), rough=0.92)
    make_simple("Hillel_Pipe_Copper",    (0.68, 0.32, 0.16), rough=0.28, metallic=0.88)
    make_simple("Hillel_Silver",         (0.84, 0.85, 0.87), rough=0.16, metallic=0.96)
    make_simple("Hillel_Baseboard_Dark", (0.22, 0.19, 0.16), rough=0.52)

    # 11. Emissive Native Architectural Fixture Diffusers & Stained-Glass Star of David
    def make_emit(name, col, strength=6.0):
        m, nt, bsdf, _ = make_mat(name)
        bsdf.inputs['Base Color'].default_value = (*col, 1.0)
        bsdf.inputs['Emission Color'].default_value = (*col, 1.0)
        bsdf.inputs['Emission Strength'].default_value = strength
        bsdf.inputs['Roughness'].default_value = 0.2

    make_emit("Hillel_Emit_Warm",    (1.00, 0.92, 0.78), strength=8.0)
    make_emit("Hillel_Emit_Neutral", (0.98, 0.97, 0.94), strength=7.0)
    make_emit("Hillel_Emit_NerTamid",(1.00, 0.76, 0.30), strength=14.0)
    make_emit("Hillel_Emit_Ember",   (1.00, 0.26, 0.02), strength=5.2)
    make_emit("Hillel_Emit_Candle",  (1.00, 0.78, 0.28), strength=10.0)

    # Stained-glass Star of David jewel tones (visible in page-07 photo!)
    make_emit("Hillel_Star_Red",     (0.92, 0.16, 0.14), strength=2.6)
    make_emit("Hillel_Star_Orange",  (0.96, 0.52, 0.10), strength=2.6)
    make_emit("Hillel_Star_Yellow",  (0.96, 0.84, 0.14), strength=2.6)
    make_emit("Hillel_Star_Green",   (0.16, 0.72, 0.28), strength=2.6)
    make_emit("Hillel_Star_Blue",    (0.14, 0.36, 0.88), strength=2.6)
    make_emit("Hillel_Star_Purple",  (0.56, 0.18, 0.76), strength=2.6)
    make_emit("Hillel_Star_White",   (0.96, 0.94, 0.86), strength=2.4)


# =============================================================================
# 3. ZERO-Z-FIGHTING GEOMETRY & BMESH BUILDER UTILITIES
# =============================================================================
class MeshBuilder:
    """Accumulates clean non-overlapping bmesh boxes/prisms/cylinders per named object."""
    def __init__(self, name, col, root):
        self.name = name
        self.col = col
        self.root = root
        self.bm = bmesh.new()
        self.mat_slots = []
        self.mat_map = {}

    def mat_idx(self, mat_name):
        if mat_name not in self.mat_map:
            self.mat_map[mat_name] = len(self.mat_slots)
            self.mat_slots.append(MATS[mat_name])
        return self.mat_map[mat_name]

    def box(self, u0, u1, v0, v1, z0, z1, mat_name, face_mats=None):
        """Add an axis-aligned box in (u, v, z), mapped cleanly to campus world space.
        face_mats: optional dict with keys '-u','+u','-v','+v','-z','+z' overriding material per face.
        """
        if abs(u1 - u0) < 1e-4 or abs(v1 - v0) < 1e-4 or abs(z1 - z0) < 1e-4:
            return
        if u0 > u1: u0, u1 = u1, u0
        if v0 > v1: v0, v1 = v1, v0
        if z0 > z1: z0, z1 = z1, z0

        coords = [
            uvz(u0, v0, z0), uvz(u1, v0, z0), uvz(u1, v1, z0), uvz(u0, v1, z0),
            uvz(u0, v0, z1), uvz(u1, v0, z1), uvz(u1, v1, z1), uvz(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(c) for c in coords]
        # Outward-facing quads in CCW order
        faces_spec = [
            ('-z', (vs[0], vs[3], vs[2], vs[1])),
            ('+z', (vs[4], vs[5], vs[6], vs[7])),
            ('-v', (vs[0], vs[1], vs[5], vs[4])),
            ('+v', (vs[2], vs[3], vs[7], vs[6])),
            ('-u', (vs[3], vs[0], vs[4], vs[7])),
            ('+u', (vs[1], vs[2], vs[6], vs[5])),
        ]
        default_mi = self.mat_idx(mat_name)
        for key, fverts in faces_spec:
            f = self.bm.faces.new(fverts)
            if face_mats and key in face_mats:
                f.material_index = self.mat_idx(face_mats[key])
            else:
                f.material_index = default_mi

    def quad_u(self, u0, u1, v_plane, z0, z1, mat_name):
        """Add a single-sheet architectural glass quad along U at v = v_plane (facing -v)."""
        mi = self.mat_idx(mat_name)
        vs = [self.bm.verts.new(uvz(u0, v_plane, z0)),
              self.bm.verts.new(uvz(u1, v_plane, z0)),
              self.bm.verts.new(uvz(u1, v_plane, z1)),
              self.bm.verts.new(uvz(u0, v_plane, z1))]
        f = self.bm.faces.new(vs)
        f.material_index = mi

    def quad_v(self, u_plane, v0, v1, z0, z1, mat_name):
        """Add a single-sheet architectural glass quad along V at u = u_plane (facing +u)."""
        mi = self.mat_idx(mat_name)
        vs = [self.bm.verts.new(uvz(u_plane, v0, z0)),
              self.bm.verts.new(uvz(u_plane, v1, z0)),
              self.bm.verts.new(uvz(u_plane, v1, z1)),
              self.bm.verts.new(uvz(u_plane, v0, z1))]
        f = self.bm.faces.new(vs)
        f.material_index = mi

    def cushion_box(self, u0, u1, v0, v1, z0, z1, mat_name, bevel=0.032):
        """Sculpted beveled cushion/armrest mesh (smooth organic Mid-Century form, zero sharp 90-deg edges!)."""
        if u0 > u1: u0, u1 = u1, u0
        if v0 > v1: v0, v1 = v1, v0
        if z0 > z1: z0, z1 = z1, z0
        b = min(bevel, (u1 - u0) * 0.28, (v1 - v0) * 0.28, (z1 - z0) * 0.35)
        mi = self.mat_idx(mat_name)
        # 3-level rounded prism (bottom inset, full middle band, top inset)
        levels = [
            (z0,     b),
            (z0 + b, 0.0),
            (z1 - b, 0.0),
            (z1,     b),
        ]
        rings = []
        for (zl, ins) in levels:
            # 8-vertex chamfered rectangle in (u, v) — clamp chamfer strictly to inset span!
            uu0, uu1 = u0 + ins, u1 - ins
            vv0, vv1 = v0 + ins, v1 - ins
            c = b * 0.85 if ins == 0.0 else b * 1.15
            c = min(c, (uu1 - uu0) * 0.32, (vv1 - vv0) * 0.32)
            pts = [
                (uu0 + c, vv0), (uu1 - c, vv0),
                (uu1, vv0 + c), (uu1, vv1 - c),
                (uu1 - c, vv1), (uu0 + c, vv1),
                (uu0, vv1 - c), (uu0, vv0 + c),
            ]
            rings.append([self.bm.verts.new(uvz(u, v, zl)) for (u, v) in pts])
        for ri in range(len(rings) - 1):
            rA, rB = rings[ri], rings[ri + 1]
            for k in range(8):
                kn = (k + 1) % 8
                f = self.bm.faces.new((rA[k], rA[kn], rB[kn], rB[k]))
                f.material_index = mi
                f.smooth = False
        fb = self.bm.faces.new(list(reversed(rings[0])))
        fb.material_index = mi
        ft = self.bm.faces.new(rings[-1])
        ft.material_index = mi

    def sculpted_chair(self, uc, vc, zf, facing='+v', mat_up="Hillel_Brown_Fabric", mat_leg="Hillel_Black_Metal"):
        """Contoured, beveled cushioned ergonomic dining/meeting chair grounded cleanly on 4 slender legs."""
        # 4 slender tapered legs (z = zf .. zf + 0.42)
        for dx in (-0.17, 0.17):
            for dy in (-0.16, 0.16):
                self.cyl(uc + dx, vc + dy, zf, zf + 0.42, 0.015, 0.019, 10, mat_leg)
        # Beveled upholstered seat cushion
        self.cushion_box(uc - 0.21, uc + 0.21, vc - 0.20, vc + 0.20, zf + 0.42, zf + 0.48, mat_up, bevel=0.022)
        # Curved/beveled backrest on back side + steel back support posts
        if facing == '+v':   # back is at -v
            self.cyl(uc - 0.14, vc - 0.17, zf + 0.46, zf + 0.64, 0.012, 0.012, 8, mat_leg)
            self.cyl(uc + 0.14, vc - 0.17, zf + 0.46, zf + 0.64, 0.012, 0.012, 8, mat_leg)
            self.cushion_box(uc - 0.20, uc + 0.20, vc - 0.22, vc - 0.15, zf + 0.56, zf + 0.88, mat_up, bevel=0.024)
        elif facing == '-v': # back is at +v
            self.cyl(uc - 0.14, vc + 0.17, zf + 0.46, zf + 0.64, 0.012, 0.012, 8, mat_leg)
            self.cyl(uc + 0.14, vc + 0.17, zf + 0.46, zf + 0.64, 0.012, 0.012, 8, mat_leg)
            self.cushion_box(uc - 0.20, uc + 0.20, vc + 0.15, vc + 0.22, zf + 0.56, zf + 0.88, mat_up, bevel=0.024)
        elif facing == '+u': # back is at -u
            self.cyl(uc - 0.17, vc - 0.14, zf + 0.46, zf + 0.64, 0.012, 0.012, 8, mat_leg)
            self.cyl(uc - 0.17, vc + 0.14, zf + 0.46, zf + 0.64, 0.012, 0.012, 8, mat_leg)
            self.cushion_box(uc - 0.22, uc - 0.15, vc - 0.20, vc + 0.20, zf + 0.56, zf + 0.88, mat_up, bevel=0.024)
        else:                # facing '-u', back is at +u
            self.cyl(uc + 0.17, vc - 0.14, zf + 0.46, zf + 0.64, 0.012, 0.012, 8, mat_leg)
            self.cyl(uc + 0.17, vc + 0.14, zf + 0.46, zf + 0.64, 0.012, 0.012, 8, mat_leg)
            self.cushion_box(uc + 0.15, uc + 0.22, vc - 0.20, vc + 0.20, zf + 0.56, zf + 0.88, mat_up, bevel=0.024)

    def cyl(self, uc, vc, z0, z1, r0, r1=None, segs=16, mat_name="Hillel_Bronze_Trim", axis='Z'):
        """Add a clean cylinder or frustum along Z, U, or V in building UVZ space."""
        if r1 is None:
            r1 = r0
        mi = self.mat_idx(mat_name)
        ring0, ring1 = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            if axis == 'Z':
                p0 = uvz(uc + r0 * ca, vc + r0 * sa, z0)
                p1 = uvz(uc + r1 * ca, vc + r1 * sa, z1)
            elif axis == 'U':
                p0 = uvz(z0, uc + r0 * ca, vc + r0 * sa)
                p1 = uvz(z1, uc + r1 * ca, vc + r1 * sa)
            else:
                p0 = uvz(uc + r0 * ca, z0, vc + r0 * sa)
                p1 = uvz(uc + r1 * ca, z1, vc + r1 * sa)
            ring0.append(self.bm.verts.new(p0))
            ring1.append(self.bm.verts.new(p1))
        for i in range(segs):
            j = (i + 1) % segs
            f = self.bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
            f.material_index = mi
        f0 = self.bm.faces.new(list(reversed(ring0)))
        f0.material_index = mi
        f1 = self.bm.faces.new(ring1)
        f1.material_index = mi

    def prism_poly(self, uv_pts, z0, z1, mat_name, top_mat=None, bot_mat=None):
        """Extrude a CCW 2D polygon in (u, v) from z0 to z1."""
        mi = self.mat_idx(mat_name)
        mi_t = self.mat_idx(top_mat) if top_mat else mi
        mi_b = self.mat_idx(bot_mat) if bot_mat else mi
        bvs = [self.bm.verts.new(uvz(u, v, z0)) for (u, v) in uv_pts]
        tvs = [self.bm.verts.new(uvz(u, v, z1)) for (u, v) in uv_pts]
        n = len(uv_pts)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new((bvs[i], bvs[j], tvs[j], tvs[i]))
            f.material_index = mi
        fb = self.bm.faces.new(list(reversed(bvs)))
        fb.material_index = mi_b
        ft = self.bm.faces.new(tvs)
        ft.material_index = mi_t

    def tri_prism_u(self, u0, u1, pts_vz, mat_name):
        """Extrude a 2D polygon in (v, z) along u from u0 to u1."""
        mi = self.mat_idx(mat_name)
        v0s = [self.bm.verts.new(uvz(u0, v, z)) for (v, z) in pts_vz]
        v1s = [self.bm.verts.new(uvz(u1, v, z)) for (v, z) in pts_vz]
        n = len(pts_vz)
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new((v0s[i], v0s[j], v1s[j], v1s[i]))
            f.material_index = mi
        f0 = self.bm.faces.new(list(reversed(v0s)))
        f0.material_index = mi
        f1 = self.bm.faces.new(v1s)
        f1.material_index = mi

    def finalize(self):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for mat in self.mat_slots:
            me.materials.append(mat)
        obj = bpy.data.objects.new(self.name, me)
        obj.parent = self.root
        self.col.objects.link(obj)
        return obj


def add_native_light(col, root, name, u, v, z, energy, color=(1.0, 0.93, 0.82),
                     ltype='AREA', size=0.45, size_y=None, rot_uv=(0.0, 0.0, 0.0)):
    """Add a native architectural light strictly paired with a physical luminaire mesh.
    Always hides light emitter plane from camera & glossy rays so no floating rectangles appear.
    """
    ldata = bpy.data.lights.new(name=name, type=ltype)
    ldata.energy = energy
    ldata.color = color
    if ltype == 'AREA':
        ldata.shape = 'RECTANGLE' if size_y else 'SQUARE'
        ldata.size = size
        if size_y:
            ldata.size_y = size_y
    elif ltype == 'POINT':
        ldata.shadow_soft_size = size
    elif ltype == 'SPOT':
        ldata.shadow_soft_size = size
        ldata.spot_size = math.radians(78.0)
        ldata.spot_blend = 0.45
    lobj = bpy.data.objects.new(name, ldata)
    lobj.location = uvz(u, v, z)
    lobj.rotation_euler = (rot_uv[0], rot_uv[1], rot_uv[2] + THETA)
    lobj.visible_camera = False
    lobj.visible_glossy = False
    lobj.visible_transmission = False
    lobj.parent = root
    col.objects.link(lobj)
    return lobj


def add_ceiling_troffer(mb_fix, col, root, name, u, v, z_clg, du=0.58, dv=0.58,
                        energy=48.0, color=(1.0, 0.94, 0.84), warm=True):
    """Physical recessed architectural LED troffer + paired native AREA light."""
    # Trim frame slightly proud of ceiling (zero overlap with ceiling plane!)
    mb_fix.box(u - du/2, u + du/2, v - dv/2, v + dv/2, z_clg - 0.022, z_clg - 0.004, "Hillel_White_Mullion")
    mb_fix.box(u - du/2 + 0.03, u + du/2 - 0.03, v - dv/2 + 0.03, v + dv/2 - 0.03,
               z_clg - 0.030, z_clg - 0.022, "Hillel_Emit_Warm" if warm else "Hillel_Emit_Neutral")
    add_native_light(col, root, f"Lgt_{name}", u, v, z_clg - 0.06, energy=energy,
                     color=color, ltype='AREA', size=du * 0.85, size_y=dv * 0.85)


def add_recessed_downlight(mb_fix, col, root, name, u, v, z_clg, r=0.09, energy=26.0,
                           color=(1.0, 0.91, 0.78)):
    mb_fix.cyl(u, v, z_clg - 0.018, z_clg - 0.004, r + 0.025, r + 0.025, 16, "Hillel_White_Mullion")
    mb_fix.cyl(u, v, z_clg - 0.026, z_clg - 0.018, r, r, 16, "Hillel_Emit_Warm")
    add_native_light(col, root, f"Lgt_{name}", u, v, z_clg - 0.055, energy=energy,
                     color=color, ltype='AREA', size=r * 1.8)


# =============================================================================
# 4. PUNCHED WALL & MID-CENTURY WINDOW/DOOR BUILDERS (ZERO OVERLAP)
# =============================================================================
def build_punched_wall_u(mb_wall, u_start, u_end, v_out, v_in, z_bot, z_top,
                         openings, mat_out, mat_in, jamb_mat="Hillel_Limestone_Trim"):
    """Build an East-West wall (along u) with exact punched openings [(u0, u1, z0, z1), ...].
    Guarantees zero overlapping geometry and clean interior/exterior face materials!
    """
    v0, v1 = min(v_out, v_in), max(v_out, v_in)
    out_face = '-v' if v_out < v_in else '+v'
    in_face  = '+v' if v_out < v_in else '-v'
    fm = {out_face: mat_out, in_face: mat_in, '-u': mat_out, '+u': mat_out, '-z': jamb_mat, '+z': jamb_mat}

    ops = sorted(openings, key=lambda o: o[0])
    cur = u_start
    for (ou0, ou1, oz0, oz1) in ops:
        if ou0 > cur + 1e-4:
            mb_wall.box(cur, ou0, v0, v1, z_bot, z_top, mat_out, face_mats=fm)
        # Sill / kneewall below opening
        if oz0 > z_bot + 1e-4:
            mb_wall.box(ou0, ou1, v0, v1, z_bot, oz0, mat_out, face_mats=fm)
        # Header / spandrel above opening
        if oz1 < z_top - 1e-4:
            mb_wall.box(ou0, ou1, v0, v1, oz1, z_top, mat_out, face_mats=fm)
        cur = ou1
    if u_end > cur + 1e-4:
        mb_wall.box(cur, u_end, v0, v1, z_bot, z_top, mat_out, face_mats=fm)


def build_punched_wall_v(mb_wall, v_start, v_end, u_out, u_in, z_bot, z_top,
                         openings, mat_out, mat_in, jamb_mat="Hillel_Limestone_Trim"):
    """Build a North-South wall (along v) with exact punched openings [(v0, v1, z0, z1), ...]."""
    u0, u1 = min(u_out, u_in), max(u_out, u_in)
    out_face = '-u' if u_out < u_in else '+u'
    in_face  = '+u' if u_out < u_in else '-u'
    fm = {out_face: mat_out, in_face: mat_in, '-v': mat_out, '+v': mat_out, '-z': jamb_mat, '+z': jamb_mat}

    ops = sorted(openings, key=lambda o: o[0])
    cur = v_start
    for (ov0, ov1, oz0, oz1) in ops:
        if ov0 > cur + 1e-4:
            mb_wall.box(u0, u1, cur, ov0, z_bot, z_top, mat_out, face_mats=fm)
        if oz0 > z_bot + 1e-4:
            mb_wall.box(u0, u1, ov0, ov1, z_bot, oz0, mat_out, face_mats=fm)
        if oz1 < z_top - 1e-4:
            mb_wall.box(u0, u1, ov0, ov1, oz1, z_top, mat_out, face_mats=fm)
        cur = ov1
    if v_end > cur + 1e-4:
        mb_wall.box(u0, u1, cur, v_end, z_bot, z_top, mat_out, face_mats=fm)


def add_mcm_window_u(mb_win, mb_glz, u0, u1, v_out, v_in, z0, z1,
                     n_bays=4, z_rail=None, frame_mat="Hillel_White_Mullion",
                     add_sill=True, lower_split=False):
    """Build crisp 1951 Mid-Century Modern multi-bay window unit along U (E-W wall)."""
    v_mid = 0.5 * (v_out + v_in)
    sign = -1.0 if v_out < v_in else 1.0  # outward normal along v
    fw = 0.085  # perimeter frame width
    fd = 0.14   # frame depth centered in wall cavity
    # Outer limestone sill projecting 45 mm outward (disjoint below opening z0)
    if add_sill:
        sill_v0 = v_out + sign * 0.055
        sill_v1 = v_out - sign * 0.06
        mb_win.box(u0 - 0.05, u1 + 0.05, min(sill_v0, sill_v1), max(sill_v0, sill_v1),
                   z0 - 0.075, z0 - 0.004, "Hillel_Limestone_Trim")
    # Perimeter window frame (inset 4 mm from masonry reveal to guarantee zero Z-fighting)
    e = 0.004
    mb_win.box(u0 + e, u0 + fw, v_mid - fd/2, v_mid + fd/2, z0 + e, z1 - e, frame_mat)
    mb_win.box(u1 - fw, u1 - e, v_mid - fd/2, v_mid + fd/2, z0 + e, z1 - e, frame_mat)
    mb_win.box(u0 + fw, u1 - fw, v_mid - fd/2, v_mid + fd/2, z0 + e, z0 + fw, frame_mat)
    mb_win.box(u0 + fw, u1 - fw, v_mid - fd/2, v_mid + fd/2, z1 - fw, z1 - e, frame_mat)
    # 4-sided finished interior plaster/white window reveal liners + interior window sill (zero raw exterior limestone indoors!)
    iv0 = v_mid + fd/2 if sign < 0 else v_in
    iv1 = v_in if sign < 0 else v_mid - fd/2
    if iv1 - iv0 > 0.01:
        t_r = 0.022
        mb_win.box(u0 + e, u0 + t_r, iv0, iv1, z0 + t_r, z1 - t_r, "Hillel_Interior_Plaster")
        mb_win.box(u1 - t_r, u1 - e, iv0, iv1, z0 + t_r, z1 - t_r, "Hillel_Interior_Plaster")
        mb_win.box(u0 + e, u1 - e, iv0, iv1, z1 - t_r, z1 - e, "Hillel_Interior_Plaster")
        # Projecting white painted interior window sill
        s_in0 = iv0 if sign < 0 else iv0 - 0.032
        s_in1 = iv1 + 0.032 if sign < 0 else iv1
        mb_win.box(u0 + e, u1 - e, s_in0, s_in1, z0 + e, z0 + t_r, frame_mat)

    span = (u1 - u0) - 2 * fw
    mw = 0.11  # crisp vertical mullion between bays (wider Mid-Century structural post)
    bay_w = (span - (n_bays - 1) * mw) / n_bays
    zr = z_rail if z_rail is not None else (z0 + 0.44 * (z1 - z0))
    rh = 0.065

    for i in range(n_bays):
        bu0 = u0 + fw + i * (bay_w + mw)
        bu1 = bu0 + bay_w
        if i < n_bays - 1:
            mb_win.box(bu1, bu1 + mw, v_mid - fd/2 - 0.015, v_mid + fd/2 + 0.015,
                       z0 + fw, z1 - fw, frame_mat)
        # Horizontal transom rail
        mb_win.box(bu0, bu1, v_mid - 0.045, v_mid + 0.045, zr - rh/2, zr + rh/2, frame_mat)
        # Upper clear single-sheet glass pane
        mb_glz.quad_u(bu0 + 0.004, bu1 - 0.004, v_mid,
                      zr + rh/2 + 0.004, z1 - fw - 0.004, "Hillel_Glass_Clear")
        # Lower glass pane (optionally with slim central vertical mullion like SE lounge windows!)
        if lower_split:
            um = 0.5 * (bu0 + bu1)
            mb_win.box(um - 0.022, um + 0.022, v_mid - 0.032, v_mid + 0.032,
                       z0 + fw, zr - rh/2, frame_mat)
            mb_glz.quad_u(bu0 + 0.004, um - 0.025, v_mid,
                          z0 + fw + 0.004, zr - rh/2 - 0.004, "Hillel_Glass_Clear")
            mb_glz.quad_u(um + 0.025, bu1 - 0.004, v_mid,
                          z0 + fw + 0.004, zr - rh/2 - 0.004, "Hillel_Glass_Clear")
        else:
            mb_glz.quad_u(bu0 + 0.004, bu1 - 0.004, v_mid,
                          z0 + fw + 0.004, zr - rh/2 - 0.004, "Hillel_Glass_Clear")


def add_mcm_window_v(mb_win, mb_glz, v0, v1, u_out, u_in, z0, z1,
                     n_bays=4, z_rail=None, frame_mat="Hillel_White_Mullion",
                     add_sill=True, lower_split=False):
    """Build crisp 1951 Mid-Century Modern multi-bay window unit along V (N-S wall)."""
    u_mid = 0.5 * (u_out + u_in)
    sign = -1.0 if u_out < u_in else 1.0
    fw = 0.085
    fd = 0.14
    if add_sill:
        sill_u0 = u_out + sign * 0.055
        sill_u1 = u_out - sign * 0.06
        mb_win.box(min(sill_u0, sill_u1), max(sill_u0, sill_u1), v0 - 0.05, v1 + 0.05,
                   z0 - 0.075, z0 - 0.004, "Hillel_Limestone_Trim")
    e = 0.004
    mb_win.box(u_mid - fd/2, u_mid + fd/2, v0 + e, v0 + fw, z0 + e, z1 - e, frame_mat)
    mb_win.box(u_mid - fd/2, u_mid + fd/2, v1 - fw, v1 - e, z0 + e, z1 - e, frame_mat)
    mb_win.box(u_mid - fd/2, u_mid + fd/2, v0 + fw, v1 - fw, z0 + e, z0 + fw, frame_mat)
    mb_win.box(u_mid - fd/2, u_mid + fd/2, v0 + fw, v1 - fw, z1 - fw, z1 - e, frame_mat)
    # 4-sided finished interior plaster/white window reveal liners + interior window sill (zero raw exterior limestone indoors!)
    iu0 = u_mid + fd/2 if sign < 0 else u_in
    iu1 = u_in if sign < 0 else u_mid - fd/2
    if iu1 - iu0 > 0.01:
        t_r = 0.022
        mb_win.box(iu0, iu1, v0 + e, v0 + t_r, z0 + t_r, z1 - t_r, "Hillel_Interior_Plaster")
        mb_win.box(iu0, iu1, v1 - t_r, v1 - e, z0 + t_r, z1 - t_r, "Hillel_Interior_Plaster")
        mb_win.box(iu0, iu1, v0 + e, v1 - e, z1 - t_r, z1 - e, "Hillel_Interior_Plaster")
        s_in0 = iu0 if sign < 0 else iu0 - 0.032
        s_in1 = iu1 + 0.032 if sign < 0 else iu1
        mb_win.box(s_in0, s_in1, v0 + e, v1 - e, z0 + e, z0 + t_r, frame_mat)

    span = (v1 - v0) - 2 * fw
    mw = 0.11
    bay_w = (span - (n_bays - 1) * mw) / n_bays
    zr = z_rail if z_rail is not None else (z0 + 0.44 * (z1 - z0))
    rh = 0.065

    for i in range(n_bays):
        bv0 = v0 + fw + i * (bay_w + mw)
        bv1 = bv0 + bay_w
        if i < n_bays - 1:
            mb_win.box(u_mid - fd/2 - 0.015, u_mid + fd/2 + 0.015, bv1, bv1 + mw,
                       z0 + fw, z1 - fw, frame_mat)
        mb_win.box(u_mid - 0.045, u_mid + 0.045, bv0, bv1, zr - rh/2, zr + rh/2, frame_mat)
        mb_glz.quad_v(u_mid, bv0 + 0.004, bv1 - 0.004,
                      zr + rh/2 + 0.004, z1 - fw - 0.004, "Hillel_Glass_Clear")
        if lower_split:
            vm = 0.5 * (bv0 + bv1)
            mb_win.box(u_mid - 0.032, u_mid + 0.032, vm - 0.022, vm + 0.022,
                       z0 + fw, zr - rh/2, frame_mat)
            mb_glz.quad_v(u_mid, bv0 + 0.004, vm - 0.025,
                          z0 + fw + 0.004, zr - rh/2 - 0.004, "Hillel_Glass_Clear")
            mb_glz.quad_v(u_mid, vm + 0.025, bv1 - 0.004,
                          z0 + fw + 0.004, zr - rh/2 - 0.004, "Hillel_Glass_Clear")
        else:
            mb_glz.quad_v(u_mid, bv0 + 0.004, bv1 - 0.004,
                          z0 + fw + 0.004, zr - rh/2 - 0.004, "Hillel_Glass_Clear")


def add_interior_door(mb_doors, axis, pos_wall, span0, span1, z_flr, open_dir=1,
                      leaf_open=True, mat_frame="Hillel_Golden_Oak", mat_leaf="Hillel_Golden_Oak"):
    """Add architectural door frame + open/ajar wood leaf + brass lever (cleanly inside opening)."""
    h_door = 2.18
    t_j = 0.042
    d_j = 0.19
    e = 0.007
    if axis == 'U':
        # Wall runs along U at v = pos_wall; opening spans u in [span0, span1]
        mb_doors.box(span0 + e, span0 + t_j, pos_wall - d_j/2, pos_wall + d_j/2, z_flr, z_flr + h_door, mat_frame)
        mb_doors.box(span1 - t_j, span1 - e, pos_wall - d_j/2, pos_wall + d_j/2, z_flr, z_flr + h_door, mat_frame)
        mb_doors.box(span0 + t_j, span1 - t_j, pos_wall - d_j/2, pos_wall + d_j/2, z_flr + h_door - t_j, z_flr + h_door, mat_frame)
        lw = (span1 - span0) - 2 * t_j - 0.01
        if leaf_open:
            # Open 90 deg perpendicular into room along open_dir (+1 or -1 in v)
            lv0 = pos_wall + (0.04 if open_dir > 0 else -0.04 - lw)
            lv1 = lv0 + lw
            mb_doors.box(span0 + t_j + 0.01, span0 + t_j + 0.055, lv0, lv1, z_flr + 0.01, z_flr + h_door - t_j - 0.01, mat_leaf)
            # Brass handle
            hv = lv1 - 0.12 if open_dir > 0 else lv0 + 0.12
            mb_doors.box(span0 + t_j + 0.055, span0 + t_j + 0.09, hv - 0.02, hv + 0.02, z_flr + 0.96, z_flr + 1.00, "Hillel_Brass")
    else:
        # Wall runs along V at u = pos_wall; opening spans v in [span0, span1]
        mb_doors.box(pos_wall - d_j/2, pos_wall + d_j/2, span0 + e, span0 + t_j, z_flr, z_flr + h_door, mat_frame)
        mb_doors.box(pos_wall - d_j/2, pos_wall + d_j/2, span1 - t_j, span1 - e, z_flr, z_flr + h_door, mat_frame)
        mb_doors.box(pos_wall - d_j/2, pos_wall + d_j/2, span0 + t_j, span1 - t_j, z_flr + h_door - t_j, z_flr + h_door, mat_frame)
        lw = (span1 - span0) - 2 * t_j - 0.01
        if leaf_open:
            lu0 = pos_wall + (0.04 if open_dir > 0 else -0.04 - lw)
            lu1 = lu0 + lw
            mb_doors.box(lu0, lu1, span0 + t_j + 0.01, span0 + t_j + 0.055, z_flr + 0.01, z_flr + h_door - t_j - 0.01, mat_leaf)
            hu = lu1 - 0.12 if open_dir > 0 else lu0 + 0.12
            mb_doors.box(hu - 0.02, hu + 0.02, span0 + t_j + 0.055, span0 + t_j + 0.09, z_flr + 0.96, z_flr + 1.00, "Hillel_Brass")


# =============================================================================
# 5. 3D ARCHITECTURAL TEXT SIGNAGE (CLEAN BEVELED CURVES CONVERTED TO MESH)
# =============================================================================
def add_3d_wall_text(col, root, name, text_str, u, v, z, size, mat_name,
                     facing='-v', extrude=0.016, align='CENTER'):
    """Create crisp 3D beveled mesh lettering mounted cleanly proud of a wall face."""
    fcurve = bpy.data.curves.new(name=f"Curve_{name}", type='FONT')
    fcurve.body = text_str
    fcurve.size = size
    fcurve.extrude = extrude
    fcurve.bevel_depth = 0.002
    fcurve.align_x = align
    fcurve.align_y = 'CENTER'
    fcurve.space_line = 1.15
    fcurve.space_character = 1.08

    tobj = bpy.data.objects.new(name, fcurve)
    tobj.location = uvz(u, v, z)
    if facing == '-v':
        # Facing South (-v)
        tobj.rotation_euler = (math.radians(90.0), 0.0, THETA)
    elif facing == '+v':
        tobj.rotation_euler = (math.radians(90.0), 0.0, THETA + math.pi)
    elif facing == '+u':
        tobj.rotation_euler = (math.radians(90.0), 0.0, THETA + math.pi / 2.0)
    elif facing == '-u':
        tobj.rotation_euler = (math.radians(90.0), 0.0, THETA - math.pi / 2.0)

    col.objects.link(tobj)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    eval_obj = tobj.evaluated_get(deps)
    me = bpy.data.meshes.new_from_object(eval_obj)
    me.materials.append(MATS[mat_name])

    mobj = bpy.data.objects.new(name, me)
    mobj.matrix_world = tobj.matrix_world.copy()
    mobj.parent = root
    col.objects.link(mobj)

    col.objects.unlink(tobj)
    bpy.data.objects.remove(tobj)
    bpy.data.curves.remove(fcurve)
    return mobj


# =============================================================================
# 6. EXTERIOR SHELL, PERGOLA, PORCH, ROOF, CHIMNEY & MONUMENT SIGN
# =============================================================================
def build_exterior(col, root):
    mb_shell = MeshBuilder("Hillel_Exterior_Limestone_Shell", col, root)
    mb_win   = MeshBuilder("Hillel_Exterior_Window_Frames", col, root)
    mb_glz   = MeshBuilder("Hillel_Exterior_Glazing", col, root)
    mb_wood  = MeshBuilder("Hillel_Exterior_Cedar_Pergola_And_Doors", col, root)
    mb_roof  = MeshBuilder("Hillel_Roof_Canopy_And_Chimney", col, root)
    mb_site  = MeshBuilder("Hillel_Entry_Terrace_And_Sign", col, root)

    Z_WALL_TOP = Z_EAVE_B   # 3.52 m (clean abutment with roof deck / soffit)
    Z_NW_WTOP  = Z_NW_CLG + 0.06  # 3.24 m (stops cleanly beneath NW roof slab 3.24..3.56)

    # --- A. SOUTH ELEVATION (W State St / Mitch Daniels Blvd) ---
    # 1. West-South Recessed Sanctuary/Social Hall Wall: u in [U_SW_IN .. U_PORCH_W] (-14.44 .. -1.72) at v = V_SW_S (-10.04)
    # Two 4-bay tall window groups flanking the cedar coffered feature wall!
    w_s1 = (-13.60, -8.80, 0.72, 3.16)  # West 4-bay window group
    w_s2 = ( -6.50, -2.06, 0.72, 3.16)  # East 4-bay window group (cleanly west of entry cheek wall!)
    build_punched_wall_u(mb_shell, U_SW_IN, U_PORCH_W, V_SW_S, VI_SW_S, Z_GRADE, Z_WALL_TOP,
                         [w_s1, w_s2], "Hillel_Indiana_Limestone", "Hillel_Interior_Plaster")
    add_mcm_window_u(mb_win, mb_glz, *w_s1[:2], V_SW_S, VI_SW_S, *w_s1[2:], n_bays=4, z_rail=1.88)
    add_mcm_window_u(mb_win, mb_glz, *w_s2[:2], V_SW_S, VI_SW_S, *w_s2[2:], n_bays=4, z_rail=1.88)

    # Cedar-brown coffered Mid-Century wood feature wall between the two 4-bay groups (u=-8.78..-6.52)
    # Mounted cleanly proud of limestone face at v = V_SW_S - 0.045 .. V_SW_S - 0.008
    mb_wood.box(-8.78, -6.52, V_SW_S - 0.045, V_SW_S - 0.008, 0.62, 3.22, "Hillel_Cedar_Wood")
    # 2 columns x 4 rows of raised wood coffer ribs (disjoint joinery — zero overlap!)
    for cu in (-8.78, -7.68, -6.58):
        mb_wood.box(cu, cu + 0.06, V_SW_S - 0.095, V_SW_S - 0.045, 0.62, 3.22, "Hillel_Cedar_Wood")
    for (hu0, hu1) in [(-8.72, -7.68), (-7.62, -6.58)]:
        for cz in (0.62, 1.26, 1.90, 2.54, 3.16):
            mb_wood.box(hu0, hu1, V_SW_S - 0.095, V_SW_S - 0.045, cz, cz + 0.06, "Hillel_Cedar_Wood")
    # Continuous cedar wood frieze/fascia board above the West-South windows
    mb_wood.box(U_SW_IN - 0.02, U_PORCH_W, V_SW_S - 0.07, V_SW_S - 0.008, 3.22, Z_WALL_TOP, "Hillel_Cedar_Wood")

    # Open-beam Cedar Wood Pergola / Cantilevered Rafter Overhang along the entire West-South wall!
    # Outer cedar fascia beam at v = V_SW_S - 1.06 .. V_SW_S - 0.96, z = 3.24 .. 3.50
    mb_wood.box(U_WEST - 0.55, U_PORCH_W - 0.06, V_SW_S - 1.06, V_SW_S - 0.96, 3.24, 3.50, "Hillel_Cedar_Wood")
    # Continuous mid-span cedar purlin (cleanly beneath rafters at z=3.22..3.28 — zero intersection!)
    mb_wood.box(U_WEST - 0.55, U_PORCH_W - 0.06, V_SW_S - 0.58, V_SW_S - 0.50, 3.22, 3.28, "Hillel_Cedar_Wood")
    # 22 exposed cantilevered rafters spanning from wall face to outer fascia beam
    n_raf = 22
    for i in range(n_raf):
        ru = (U_WEST - 0.45) + i * ((U_PORCH_W - 0.14) - (U_WEST - 0.45)) / (n_raf - 1)
        mb_wood.box(ru - 0.04, ru + 0.04, V_SW_S - 0.96, V_SW_S - 0.07, 3.28, 3.48, "Hillel_Cedar_Wood")
    # Crisp dark bronze metal flashing cap along the pergola outer beam top
    mb_wood.box(U_WEST - 0.56, U_PORCH_W - 0.06, V_SW_S - 1.07, V_SW_S - 0.95, 3.50, 3.54, "Hillel_Bronze_Trim")

    # 2. Recessed Main Entry Porch (u in [U_PORCH_W .. U_PORCH_E] = [-1.72 .. +1.494], v = V_SW_S .. V_PORCH_N)
    # West cheek wall of entry recess (starts strictly north of VI_SW_S — zero corner overlap!)
    mb_shell.box(U_PORCH_W - W_EXT, U_PORCH_W, VI_SW_S, V_PORCH_N + W_EXT, Z_GRADE, Z_WALL_TOP,
                 "Hillel_Indiana_Limestone",
                 face_mats={'-u': "Hillel_Interior_Plaster", '+u': "Hillel_Indiana_Limestone"})
    # East cheek wall of entry recess (starts strictly north of VI_SE_S — zero corner overlap!)
    mb_shell.box(U_S_STEP, U_S_STEP + W_EXT, VI_SE_S, V_PORCH_N + W_EXT, Z_GRADE, Z_WALL_TOP,
                 "Hillel_Indiana_Limestone",
                 face_mats={'-u': "Hillel_Indiana_Limestone", '+u': "Hillel_Interior_Plaster"})
    # Back wall of entry recess at v = V_PORCH_N (-7.80 .. -7.48) with punched double door + transom opening!
    entry_op = (-1.18, 0.98, Z_L1_FLR, 3.12)
    build_punched_wall_u(mb_shell, U_PORCH_W, U_S_STEP, V_PORCH_N, VI_PORCH, Z_GRADE, Z_WALL_TOP,
                         [entry_op], "Hillel_Indiana_Limestone", "Hillel_Interior_Plaster")

    # Dark walnut double entry doors + full-width glazed transom (matches crop_entry_2023.jpg!)
    vm_e = 0.5 * (V_PORCH_N + VI_PORCH)
    # Outer dark bronze jambs & header & transom mullion
    mb_wood.box(-1.175, -1.09, vm_e - 0.08, vm_e + 0.08, Z_L1_FLR, 3.115, "Hillel_Dark_Walnut")
    mb_wood.box( 0.89,   0.975, vm_e - 0.08, vm_e + 0.08, Z_L1_FLR, 3.115, "Hillel_Dark_Walnut")
    mb_wood.box(-1.09,   0.89,  vm_e - 0.08, vm_e + 0.08, 3.04, 3.115, "Hillel_Dark_Walnut")
    mb_wood.box(-1.09,   0.89,  vm_e - 0.08, vm_e + 0.08, 2.38, 2.46,  "Hillel_Dark_Walnut")
    # Transom glass above doors (2 panes separated by center mullion)
    mb_wood.box(-0.13, -0.07, vm_e - 0.05, vm_e + 0.05, 2.46, 3.04, "Hillel_Dark_Walnut")
    mb_glz.quad_u(-1.085, -0.135, vm_e, 2.465, 3.035, "Hillel_Glass_Clear")
    mb_glz.quad_u(-0.065,  0.885, vm_e, 2.465, 3.035, "Hillel_Glass_Clear")
    # Left & Right Dark Walnut Door Leaves (cleanly with tall bronze pulls + glazed vertical vision slits)
    for (du0, du1, pull_u) in [(-1.085, -0.11, -0.22), (-0.09, 0.885, 0.02)]:
        # Solid bottom & rails + tall vertical vision lite in each door leaf
        vu0, vu1 = (du0 + 0.58, du1 - 0.14) if pull_u > du0 + 0.4 else (du0 + 0.14, du1 - 0.58)
        mb_wood.box(du0, du1, vm_e - 0.028, vm_e + 0.028, Z_L1_FLR + 0.01, 0.88, "Hillel_Dark_Walnut")
        mb_wood.box(du0, du1, vm_e - 0.028, vm_e + 0.028, 2.18, 2.375, "Hillel_Dark_Walnut")
        mb_wood.box(du0, vu0, vm_e - 0.028, vm_e + 0.028, 0.88, 2.18, "Hillel_Dark_Walnut")
        mb_wood.box(vu1, du1, vm_e - 0.028, vm_e + 0.028, 0.88, 2.18, "Hillel_Dark_Walnut")
        mb_glz.quad_u(vu0 + 0.004, vu1 - 0.004, vm_e, 0.884, 2.176, "Hillel_Glass_Clear")
        # Brass vertical architectural pull bar (exterior & interior)
        mb_wood.cyl(pull_u, vm_e - 0.068, 1.02, 1.48, 0.014, 0.014, 12, "Hillel_Brass")
        mb_wood.cyl(pull_u, vm_e + 0.068, 1.02, 1.48, 0.014, 0.014, 12, "Hillel_Brass")
    # Brass Mezuzah mounted diagonally on the right exterior doorpost!
    mb_wood.box(0.92, 0.96, vm_e - 0.105, vm_e - 0.082, 1.62, 1.78, "Hillel_Brass")
    # Aluminum threshold plate
    mb_wood.box(-1.16, 0.96, V_PORCH_N - 0.04, VI_PORCH + 0.04, Z_L1_FLR - 0.015, Z_L1_FLR + 0.008, "Hillel_Bronze_Trim")

    # Paired slender bronze/tan trellis support posts at SW corner of entry canopy (crop_entry_2022.png!)
    for pv in (V_SW_S - 0.48, V_SW_S - 0.98):
        mb_wood.box(U_PORCH_W + 0.14, U_PORCH_W + 0.21, pv - 0.035, pv + 0.035, 0.10, Z_EAVE_B, "Hillel_Bronze_Trim")
    for hz in (0.95, 1.65, 2.35, 3.05):
        mb_wood.box(U_PORCH_W + 0.155, U_PORCH_W + 0.195, V_SW_S - 0.945, V_SW_S - 0.515, hz, hz + 0.035, "Hillel_Bronze_Trim")

    # Porch ceiling recessed square light + twin black exterior spotlights (crop_entry_2023.jpg!)
    add_ceiling_troffer(mb_wood, col, root, "Porch_Soffit", -0.10, -8.85, Z_EAVE_B, du=0.28, dv=0.28, energy=22.0)
    mb_wood.box(-1.22, -0.88, -9.45, -9.25, Z_EAVE_B - 0.06, Z_EAVE_B - 0.004, "Hillel_Black_Metal")
    mb_wood.cyl(-1.14, -9.35, Z_EAVE_B - 0.17, Z_EAVE_B - 0.062, 0.045, 0.052, 12, "Hillel_Black_Metal")
    mb_wood.cyl(-0.96, -9.35, Z_EAVE_B - 0.17, Z_EAVE_B - 0.062, 0.045, 0.052, 12, "Hillel_Black_Metal")

    # 3. Projecting Southeast Fireside Lounge Wing South Wall: u in [U_S_STEP .. U_EAST] (+1.494 .. +15.85) at v = V_SE_S (-11.215)
    # Left solid coursed Indiana limestone Sign Pier (u = +1.494 .. +5.10) + 4 wide tall wraparound window bays (u = +5.10 .. +15.53)!
    w_se_s = (5.10, U_EAST - 0.18, 0.66, 3.24)
    build_punched_wall_u(mb_shell, U_S_STEP, U_EAST, V_SE_S, VI_SE_S, Z_GRADE, Z_WALL_TOP,
                         [w_se_s], "Hillel_Indiana_Limestone", "Hillel_Interior_Plaster")
    add_mcm_window_u(mb_win, mb_glz, *w_se_s[:2], V_SE_S, VI_SE_S, *w_se_s[2:],
                     n_bays=4, z_rail=1.88, lower_split=True)

    # Raised 3D Metallic Lettering on the Limestone Sign Pier ("B'NAI B'RITH / HILLEL / FOUNDATION")
    add_3d_wall_text(col, root, "Hillel_Sign_Pier_L1", "B'NAI B'RITH", 3.28, V_SE_S - 0.022, 2.52, 0.25, "Hillel_Pewter_Letters", facing='-v')
    add_3d_wall_text(col, root, "Hillel_Sign_Pier_L2", "HILLEL",       3.28, V_SE_S - 0.022, 2.18, 0.28, "Hillel_Pewter_Letters", facing='-v')
    add_3d_wall_text(col, root, "Hillel_Sign_Pier_L3", "FOUNDATION",   3.28, V_SE_S - 0.022, 1.86, 0.25, "Hillel_Pewter_Letters", facing='-v')

    # --- B. EAST ELEVATION (12-ft Alley Side, u = U_EAST = +15.85, v in [V_SE_S .. V_NE_N]) ---
    # 4 tall wraparound SE lounge windows (v = -10.88 .. -1.80) + Office & Conference windows + Service door
    w_e1 = (VI_SE_S + 0.04, -1.80, 0.66, 3.24)   # 4 tall SE wraparound lounge bays!
    w_e2 = ( 0.10,  2.50, 1.05, 3.05)            # Library / corridor east window (2 bays)
    w_e3 = ( 3.40,  5.60, 1.05, 3.05)            # JLF Conference room east window (2 bays)
    build_punched_wall_v(mb_shell, V_SE_S + W_EXT, V_NE_N, U_EAST, UI_E, Z_GRADE, Z_WALL_TOP,
                         [w_e1, w_e2, w_e3], "Hillel_Indiana_Limestone", "Hillel_Interior_Plaster")
    add_mcm_window_v(mb_win, mb_glz, *w_e1[:2], U_EAST, UI_E, *w_e1[2:],
                     n_bays=4, z_rail=1.88, lower_split=True)
    add_mcm_window_v(mb_win, mb_glz, *w_e2[:2], U_EAST, UI_E, *w_e2[2:], n_bays=2, z_rail=1.95)
    add_mcm_window_v(mb_win, mb_glz, *w_e3[:2], U_EAST, UI_E, *w_e3[2:], n_bays=2, z_rail=1.95)
    # Crisp white corner post at SE glass corner (+15.85, -11.215)
    mb_win.box(U_EAST - 0.20, U_EAST + 0.02, V_SE_S - 0.02, V_SE_S + 0.20, 0.66, 3.24, "Hillel_White_Mullion")

    # --- C. SW CORNER NOTCH & WEST ELEVATION (Waldron St) ---
    # SW notch East-West return at v = V_SW_IN (-8.52), u in [U_WEST .. U_SW_IN]
    mb_shell.box(U_WEST, U_SW_IN + W_EXT, V_SW_IN, VI_SW_I, Z_GRADE, Z_WALL_TOP,
                 "Hillel_Indiana_Limestone",
                 face_mats={'-v': "Hillel_Indiana_Limestone", '+v': "Hillel_Interior_Plaster"})
    # SW notch North-South return at u = U_SW_IN (-14.44), v in [V_SW_S + W_EXT .. V_SW_IN]
    mb_shell.box(U_SW_IN, UI_SW, VI_SW_S, V_SW_IN, Z_GRADE, Z_WALL_TOP,
                 "Hillel_Indiana_Limestone",
                 face_mats={'-u': "Hillel_Indiana_Limestone", '+u': "Hillel_Interior_Plaster"})

    # Main West Wall along Waldron St: u = U_WEST (-15.26), v in [V_SW_IN + W_EXT .. V_NC_N]
    # 4 tall high-sill Sanctuary windows + Kitchen high ribbon windows!
    w_w1 = (-6.80, -0.40, 1.35, 3.16)  # 4-bay Sanctuary west windows
    w_w2 = ( 2.20,  6.40, 1.65, 2.95)  # 3-bay Kosher Kitchen west high ribbon windows
    build_punched_wall_v(mb_shell, VI_SW_I, V_NC_N, U_WEST, UI_W, Z_GRADE, Z_WALL_TOP,
                         [w_w1, w_w2], "Hillel_Indiana_Limestone", "Hillel_Interior_Plaster")
    add_mcm_window_v(mb_win, mb_glz, *w_w1[:2], U_WEST, UI_W, *w_w1[2:], n_bays=4, z_rail=2.20)
    add_mcm_window_v(mb_win, mb_glz, *w_w2[:2], U_WEST, UI_W, *w_w2[2:], n_bays=3, z_rail=2.25)

    # NW Wing West Wall (slightly stepped roof height Z_NW_WTOP): v in [V_NC_N .. V_NW_N]
    w_nw_w = (8.60, 12.40, 1.70, 2.85)  # Pantry / storage clerestory windows
    build_punched_wall_v(mb_shell, V_NC_N, V_NW_N, U_WEST, UI_W, Z_GRADE, Z_NW_WTOP,
                         [w_nw_w], "Hillel_Indiana_Limestone", "Hillel_Interior_Plaster")
    add_mcm_window_v(mb_win, mb_glz, *w_nw_w[:2], U_WEST, UI_W, *w_nw_w[2:], n_bays=3, z_rail=2.25)

    # --- D. NORTH ELEVATIONS (NW Wing + Central Rear Parking Wall + NE Office Wall) ---
    # NW Wing North Wall: u in [U_WEST + W_EXT .. U_NW_E], v = V_NW_N (+13.75)
    w_nw_n = (-13.60, -8.80, 1.70, 2.85)
    build_punched_wall_u(mb_shell, UI_W, U_NW_E, V_NW_N, VI_NW_N, Z_GRADE, Z_NW_WTOP,
                         [w_nw_n], "Hillel_Indiana_Limestone", "Hillel_Interior_Plaster")
    add_mcm_window_u(mb_win, mb_glz, *w_nw_n[:2], V_NW_N, VI_NW_N, *w_nw_n[2:], n_bays=3, z_rail=2.25)

    # NW Wing East Wall (facing north parking lot): u = U_NW_E (-7.25), v in [V_NC_N .. V_NW_N - W_EXT]
    d_nw_svc = (9.40, 10.50, Z_L1_FLR, 2.40)  # Service/receiving door
    build_punched_wall_v(mb_shell, V_NC_N, VI_NW_N, U_NW_E, UI_NW_E, Z_GRADE, Z_NW_WTOP,
                         [d_nw_svc], "Hillel_Indiana_Limestone", "Hillel_Interior_Plaster")
    # Commercial metal receiving door + small steel canopy
    mb_wood.box(UI_NW_E + 0.08, U_NW_E - 0.08, 9.42, 10.48, Z_L1_FLR + 0.01, 2.38, "Hillel_Bronze_Trim")
    mb_wood.box(U_NW_E, U_NW_E + 0.85, 9.10, 10.80, 2.62, 2.74, "Hillel_Bronze_Trim")
    mb_site.box(U_NW_E, U_NW_E + 1.15, 9.10, 10.80, Z_GRADE, 0.14, "Hillel_Concrete")

    # Central North Wall: u in [U_NW_E .. U_N_STEP] (-7.25 .. +9.00), v = V_NC_N (+7.63)
    # Includes Rear Parking Entrance Door (u=-6.10..-4.90) + Stair window + Restroom clerestory + Director office window
    d_n_rear = (-6.15, -4.95, Z_L1_FLR, 2.55)
    w_n_st   = (-3.60, -1.40, 1.35, 3.05)   # Stairwell daylight window
    w_n_rr   = ( 0.40,  3.60, 2.10, 2.95)   # High privacy clerestory for restrooms
    w_n_dir  = ( 5.20,  8.30, 1.05, 3.05)   # Executive Director office window
    build_punched_wall_u(mb_shell, U_NW_E, U_N_STEP, V_NC_N, VI_NC_N, Z_GRADE, Z_WALL_TOP,
                         [d_n_rear, w_n_st, w_n_rr, w_n_dir],
                         "Hillel_Indiana_Limestone", "Hillel_Interior_Plaster")
    add_mcm_window_u(mb_win, mb_glz, *w_n_st[:2], V_NC_N, VI_NC_N, *w_n_st[2:], n_bays=2, z_rail=2.15)
    add_mcm_window_u(mb_win, mb_glz, *w_n_rr[:2], V_NC_N, VI_NC_N, *w_n_rr[2:], n_bays=2, z_rail=2.52)
    add_mcm_window_u(mb_win, mb_glz, *w_n_dir[:2], V_NC_N, VI_NC_N, *w_n_dir[2:], n_bays=3, z_rail=1.95)
    # Rear glazed aluminum/walnut entry door + cantilevered metal canopy + concrete entry pad & steps
    vm_n = 0.5 * (V_NC_N + VI_NC_N)
    mb_wood.box(-6.14, -6.06, vm_n - 0.07, vm_n + 0.07, Z_L1_FLR, 2.54, "Hillel_Dark_Walnut")
    mb_wood.box(-5.04, -4.96, vm_n - 0.07, vm_n + 0.07, Z_L1_FLR, 2.54, "Hillel_Dark_Walnut")
    mb_wood.box(-6.06, -5.04, vm_n - 0.07, vm_n + 0.07, 2.46, 2.54, "Hillel_Dark_Walnut")
    mb_wood.box(-6.05, -5.05, vm_n - 0.025, vm_n + 0.025, Z_L1_FLR + 0.01, 1.05, "Hillel_Dark_Walnut")
    mb_wood.box(-6.05, -5.05, vm_n - 0.025, vm_n + 0.025, 2.28, 2.45, "Hillel_Dark_Walnut")
    mb_wood.box(-6.05, -5.88, vm_n - 0.025, vm_n + 0.025, 1.05, 2.28, "Hillel_Dark_Walnut")
    mb_wood.box(-5.22, -5.05, vm_n - 0.025, vm_n + 0.025, 1.05, 2.28, "Hillel_Dark_Walnut")
    mb_glz.quad_u(-5.875, -5.225, vm_n, 1.055, 2.275, "Hillel_Glass_Clear")
    mb_roof.box(-6.55, -4.55, V_NC_N, V_NC_N + 1.25, 2.74, 2.88, "Hillel_Fascia_Cream")
    mb_site.box(-6.55, -4.55, V_NC_N, V_NC_N + 1.35, Z_GRADE, 0.14, "Hillel_Concrete")
    add_recessed_downlight(mb_wood, col, root, "North_Entry_Canopy", -5.55, V_NC_N + 0.65, 2.74, r=0.07, energy=18.0)

    # North step return (stops strictly south of VI_NC_N — zero overlap with Central North wall!)
    mb_shell.box(U_N_STEP - W_EXT, U_N_STEP, V_NE_N, VI_NC_N, Z_GRADE, Z_WALL_TOP,
                 "Hillel_Indiana_Limestone",
                 face_mats={'+u': "Hillel_Indiana_Limestone", '-u': "Hillel_Interior_Plaster"})

    # NE North Wall: u in [U_N_STEP .. U_EAST - W_EXT] (+9.00 .. +15.53), v = V_NE_N (+7.13)
    w_ne1 = ( 9.55, 11.75, 1.05, 3.05)  # Rabbi Office north window
    w_ne2 = (12.65, 14.95, 1.05, 3.05)  # JLF Conference room north window
    build_punched_wall_u(mb_shell, U_N_STEP, UI_E, V_NE_N, VI_NE_N, Z_GRADE, Z_WALL_TOP,
                         [w_ne1, w_ne2], "Hillel_Indiana_Limestone", "Hillel_Interior_Plaster")
    add_mcm_window_u(mb_win, mb_glz, *w_ne1[:2], V_NE_N, VI_NE_N, *w_ne1[2:], n_bays=2, z_rail=1.95)
    add_mcm_window_u(mb_win, mb_glz, *w_ne2[:2], V_NE_N, VI_NE_N, *w_ne2[2:], n_bays=2, z_rail=1.95)

    # --- E. BROAD CANTILEVERED MID-CENTURY FLAT ROOF, PARAPET, CHIMNEY & RTUS ---
    # 1. Main roof structural slab + broad overhanging eave (disjoint non-overlapping rectangular sections!)
    # Section A: West-Central body over Sanctuary, Kitchen-South, Stair, Offices (u = U_WEST-0.55 .. U_PORCH_W-0.06, v = V_SW_S .. V_NC_N+0.50)
    mb_roof.box(U_WEST - 0.55, U_PORCH_W - 0.06, V_SW_S - 0.06, V_NC_N + 0.50, Z_EAVE_B, Z_ROOF_DK,
                "Hillel_Roof_Membrane",
                face_mats={'-z': "Hillel_Soffit_Plaster", '-u': "Hillel_Fascia_Cream",
                           '+v': "Hillel_Fascia_Cream", '-v': "Hillel_Fascia_Cream"})
    # Section B: Broad SE Wing + Entry Porch Canopy (u = U_PORCH_W-0.06 .. U_EAST+0.82, v = V_SE_S-0.82 .. V_NE_N+0.55)
    mb_roof.box(U_PORCH_W - 0.06, U_EAST + 0.82, V_SE_S - 0.82, V_NE_N + 0.55, Z_EAVE_B, Z_ROOF_DK,
                "Hillel_Roof_Membrane",
                face_mats={'-z': "Hillel_Soffit_Plaster", '+u': "Hillel_Fascia_Cream",
                           '-v': "Hillel_Fascia_Cream", '+v': "Hillel_Fascia_Cream", '-u': "Hillel_Fascia_Cream"})
    # Section C: Narrow northern strip between V_NE_N+0.55 and V_NC_N+0.50 for u in [U_PORCH_W-0.06 .. U_N_STEP+0.50]
    mb_roof.box(U_PORCH_W - 0.06, U_N_STEP + 0.50, V_NE_N + 0.55, V_NC_N + 0.50, Z_EAVE_B, Z_ROOF_DK,
                "Hillel_Roof_Membrane",
                face_mats={'-z': "Hillel_Soffit_Plaster", '+u': "Hillel_Fascia_Cream", '+v': "Hillel_Fascia_Cream"})

    # Perimeter raised fascia / gravel-stop parapet lip around main roof (Z_ROOF_DK .. Z_PARAPET, 0.24 m tall)
    pw = 0.26
    # South fascia of SE wing + entry canopy
    mb_roof.box(U_PORCH_W - 0.06, U_EAST + 0.82, V_SE_S - 0.82, V_SE_S - 0.82 + pw, Z_ROOF_DK, Z_PARAPET, "Hillel_Fascia_Cream")
    # East fascia of SE wing
    mb_roof.box(U_EAST + 0.82 - pw, U_EAST + 0.82, V_SE_S - 0.82 + pw, V_NE_N + 0.55, Z_ROOF_DK, Z_PARAPET, "Hillel_Fascia_Cream")
    # West fascia of Entry Canopy step
    mb_roof.box(U_PORCH_W - 0.06, U_PORCH_W - 0.06 + pw, V_SE_S - 0.82 + pw, V_SW_S - 0.06, Z_ROOF_DK, Z_PARAPET, "Hillel_Fascia_Cream")
    # South fascia of West-South main body (behind pergola)
    mb_roof.box(U_WEST - 0.55, U_PORCH_W - 0.06, V_SW_S - 0.06, V_SW_S - 0.06 + pw, Z_ROOF_DK, Z_PARAPET, "Hillel_Fascia_Cream")
    # West fascia of main body
    mb_roof.box(U_WEST - 0.55, U_WEST - 0.55 + pw, V_SW_S - 0.06 + pw, V_NC_N + 0.50, Z_ROOF_DK, Z_PARAPET, "Hillel_Fascia_Cream")
    # North fascia (central + NE)
    mb_roof.box(U_WEST - 0.55 + pw, U_N_STEP + 0.50, V_NC_N + 0.50 - pw, V_NC_N + 0.50, Z_ROOF_DK, Z_PARAPET, "Hillel_Fascia_Cream")
    mb_roof.box(U_N_STEP + 0.50, U_EAST + 0.82 - pw, V_NE_N + 0.55 - pw, V_NE_N + 0.55, Z_ROOF_DK, Z_PARAPET, "Hillel_Fascia_Cream")
    mb_roof.box(U_N_STEP + 0.50 - pw, U_N_STEP + 0.50, V_NE_N + 0.55 - pw, V_NC_N + 0.50 - pw, Z_ROOF_DK, Z_PARAPET, "Hillel_Fascia_Cream")

    # Subtle silver aluminum drip-edge trim capping the parapet top (+14 mm high)
    mb_roof.box(U_PORCH_W - 0.08, U_EAST + 0.84, V_SE_S - 0.84, V_SE_S - 0.80 + pw, Z_PARAPET, Z_PARAPET + 0.03, "Hillel_Limestone_Trim")
    mb_roof.box(U_EAST + 0.80 - pw, U_EAST + 0.84, V_SE_S - 0.80 + pw, V_NE_N + 0.57, Z_PARAPET, Z_PARAPET + 0.03, "Hillel_Limestone_Trim")
    mb_roof.box(U_WEST - 0.57, U_PORCH_W - 0.08, V_SW_S - 0.08, V_SW_S - 0.04 + pw, Z_PARAPET, Z_PARAPET + 0.03, "Hillel_Limestone_Trim")

    # 2. Stepped Lower NW Kitchen/Pantry Wing Flat Roof (v = V_NC_N + 0.50 .. V_NW_N + 0.45, u = U_WEST - 0.45 .. U_NW_E + 0.45)
    mb_roof.box(U_WEST - 0.45, U_NW_E + 0.45, V_NC_N + 0.50, V_NW_N + 0.45, Z_NW_CLG + 0.06, Z_NW_DK,
                "Hillel_Roof_Membrane",
                face_mats={'-z': "Hillel_Soffit_Plaster", '-u': "Hillel_Fascia_Cream",
                           '+u': "Hillel_Fascia_Cream", '+v': "Hillel_Fascia_Cream"})
    mb_roof.box(U_WEST - 0.45, U_WEST - 0.45 + 0.22, V_NC_N + 0.50, V_NW_N + 0.45, Z_NW_DK, Z_NW_PAR, "Hillel_Fascia_Cream")
    mb_roof.box(U_NW_E + 0.45 - 0.22, U_NW_E + 0.45, V_NC_N + 0.50, V_NW_N + 0.45, Z_NW_DK, Z_NW_PAR, "Hillel_Fascia_Cream")
    mb_roof.box(U_WEST - 0.45 + 0.22, U_NW_E + 0.45 - 0.22, V_NW_N + 0.45 - 0.22, V_NW_N + 0.45, Z_NW_DK, Z_NW_PAR, "Hillel_Fascia_Cream")

    # 3. Iconic Rectangular Coursed Indiana Limestone Fireplace Chimney Mass (crop_ext_2022.png & esri_z19!)
    # Directly above the interior Fireside Lounge limestone fireplace (u = +1.85 .. +4.55, v = -8.25 .. -7.15)
    mb_roof.box(1.85, 4.55, -8.25, -7.15, Z_ROOF_DK, Z_CHIM_T - 0.12, "Hillel_Indiana_Limestone")
    # Projecting dressed Indiana limestone chimney cap slab
    mb_roof.box(1.76, 4.64, -8.34, -7.06, Z_CHIM_T - 0.12, Z_CHIM_T, "Hillel_Limestone_Trim")
    # Twin recessed dark metal flue caps
    mb_roof.box(2.45, 3.05, -7.90, -7.50, Z_CHIM_T, Z_CHIM_T + 0.14, "Hillel_Black_Metal")
    mb_roof.box(3.35, 3.95, -7.90, -7.50, Z_CHIM_T, Z_CHIM_T + 0.14, "Hillel_Black_Metal")

    # 4. Rooftop HVAC Equipment & Galvanized Ductwork (detailed RTU louvers, recessed fan grilles & duct ribs!)
    # Main central RTU + eastern galvanized duct run visible on aerial!
    mb_roof.box(7.80, 9.80, -3.40, -1.60, Z_ROOF_DK, Z_ROOF_DK + 0.78, "Hillel_Galvanized")
    # Recessed dark fan grille housing & twin circular fan shrouds on RTU top
    mb_roof.box(7.96, 9.64, -3.24, -1.76, Z_ROOF_DK + 0.78, Z_ROOF_DK + 0.85, "Hillel_Black_Metal")
    mb_roof.cyl(8.42, -2.50, Z_ROOF_DK + 0.85, Z_ROOF_DK + 0.90, 0.34, 0.34, 18, "Hillel_Galvanized")
    mb_roof.cyl(9.18, -2.50, Z_ROOF_DK + 0.85, Z_ROOF_DK + 0.90, 0.34, 0.34, 18, "Hillel_Galvanized")
    # Horizontal side intake louvers on N & S faces of Main RTU
    for lz in (0.18, 0.30, 0.42, 0.54, 0.66):
        mb_roof.box(8.05, 9.55, -3.44, -3.405, Z_ROOF_DK + lz, Z_ROOF_DK + lz + 0.045, "Hillel_Black_Metal")
        mb_roof.box(8.05, 9.55, -1.595, -1.56, Z_ROOF_DK + lz, Z_ROOF_DK + lz + 0.045, "Hillel_Black_Metal")
    # Supply/return horizontal galvanized trunk ducts on east roof + standing-seam flange ribs
    mb_roof.box(9.80, 12.60, -2.85, -2.25, Z_ROOF_DK + 0.18, Z_ROOF_DK + 0.58, "Hillel_Galvanized")
    mb_roof.box(11.60, 12.25, -7.20, -2.85, Z_ROOF_DK + 0.18, Z_ROOF_DK + 0.52, "Hillel_Galvanized")
    mb_roof.box(11.60, 12.25, -2.25,  3.20, Z_ROOF_DK + 0.18, Z_ROOF_DK + 0.52, "Hillel_Galvanized")
    for dv in (-5.6, -4.2, -1.0, 0.6, 2.0):
        mb_roof.box(11.57, 12.28, dv - 0.02, dv + 0.02, Z_ROOF_DK + 0.16, Z_ROOF_DK + 0.55, "Hillel_Bronze_Trim")
    # Duct sleeper curbs
    for dv in (-6.2, -3.8, 0.2, 2.4):
        mb_roof.box(11.55, 12.30, dv - 0.08, dv + 0.08, Z_ROOF_DK, Z_ROOF_DK + 0.18, "Hillel_Black_Metal")
    # Secondary RTU over Sanctuary/Kitchen center with louvers & fan hood
    mb_roof.box(-9.20, -7.40, 1.20, 2.80, Z_ROOF_DK, Z_ROOF_DK + 0.72, "Hillel_Galvanized")
    mb_roof.box(-9.05, -7.55, 1.35, 2.65, Z_ROOF_DK + 0.72, Z_ROOF_DK + 0.78, "Hillel_Black_Metal")
    for lz in (0.16, 0.28, 0.40, 0.52):
        mb_roof.box(-8.95, -7.65, 1.16, 1.195, Z_ROOF_DK + lz, Z_ROOF_DK + lz + 0.04, "Hillel_Black_Metal")
        mb_roof.box(-8.95, -7.65, 2.805, 2.84, Z_ROOF_DK + lz, Z_ROOF_DK + lz + 0.04, "Hillel_Black_Metal")
    # Kosher Kitchen stainless mushroom exhaust ventilators (Dairy & Meat hoods)
    for (eu, ev) in [(-12.20, 4.80), (-9.60, 4.80)]:
        mb_roof.box(eu - 0.35, eu + 0.35, ev - 0.35, ev + 0.35, Z_ROOF_DK, Z_ROOF_DK + 0.42, "Hillel_Galvanized")
        mb_roof.cyl(eu, ev, Z_ROOF_DK + 0.42, Z_ROOF_DK + 0.68, 0.48, 0.36, 20, "Hillel_Stainless")
    # Roof plumbing vents
    for (vu, vv) in [(0.6, 5.2), (3.4, 5.2), (-11.2, 10.6)]:
        zbase = Z_NW_DK if vv > V_NC_N else Z_ROOF_DK
        mb_roof.cyl(vu, vv, zbase, zbase + 0.42, 0.06, 0.06, 12, "Hillel_Black_Metal")

    # --- F. ENTRY CONCRETE TERRACE, WALKWAY & FREESTANDING HILLEL MONUMENT SIGN ---
    # Concrete entry terrace inside recessed porch (Z=0.00..0.10, single clean step up to Z_L1_FLR=0.22)
    mb_site.box(U_PORCH_W, U_S_STEP, V_SE_S - 0.60, V_PORCH_N, Z_GRADE, 0.10, "Hillel_Concrete")
    # Curved/angled entry walk pad extending slightly south toward State St sidewalk (within manifest Y bounds)
    mb_site.box(U_PORCH_W + 0.20, U_S_STEP - 0.10, V_SE_S - 1.35, V_SE_S - 0.60, Z_GRADE, 0.06, "Hillel_Concrete")
    # Clean concrete foundation water-table skirt along recessed south wall + SW corner notch seal (zero sliver!)
    mb_site.box(U_SW_IN, U_PORCH_W, V_SW_S - 0.22, V_SW_S - 0.004, Z_GRADE, 0.16, "Hillel_Concrete")
    mb_site.box(U_WEST, U_SW_IN - 0.004, V_SW_IN - 0.14, V_SW_IN - 0.004, Z_GRADE, 0.16, "Hillel_Concrete")
    mb_site.box(U_SW_IN - 0.14, U_SW_IN - 0.004, V_SW_S - 0.22, V_SW_IN - 0.14, Z_GRADE, 0.16, "Hillel_Concrete")

    # Iconic Matte-Black Freestanding "Hillel / Purdue University" Lawn Monument Sign!
    # Positioned on the SW lawn at u = -6.0 .. -3.8, v = -11.65 (cleanly inside manifest bounds Y >= -342.72)
    su0, su1, sv = -5.85, -3.75, -11.55
    mb_site.box(su0, su0 + 0.09, sv - 0.05, sv + 0.05, Z_GRADE, 1.56, "Hillel_Black_Metal")
    mb_site.box(su1 - 0.09, su1, sv - 0.05, sv + 0.05, Z_GRADE, 1.56, "Hillel_Black_Metal")
    mb_site.box(su0 + 0.09, su1 - 0.09, sv - 0.04, sv + 0.04, 0.66, 1.54, "Hillel_Black_Metal")
    # Raised crisp lettering on BOTH front (South) and back (North, visible from inside Sanctuary!)
    add_3d_wall_text(col, root, "Hillel_Lawn_Sign_F1", "Hillel",            -4.80, sv - 0.048, 1.24, 0.34, "Hillel_Sign_White", facing='-v', extrude=0.008)
    add_3d_wall_text(col, root, "Hillel_Lawn_Sign_F2", "Purdue University", -4.80, sv - 0.048, 0.94, 0.13, "Hillel_Purdue_Gold", facing='-v', extrude=0.006)
    add_3d_wall_text(col, root, "Hillel_Lawn_Sign_B1", "Hillel",            -4.80, sv + 0.048, 1.24, 0.34, "Hillel_Sign_White", facing='+v', extrude=0.008)
    add_3d_wall_text(col, root, "Hillel_Lawn_Sign_B2", "Purdue University", -4.80, sv + 0.048, 0.94, 0.13, "Hillel_Purdue_Gold", facing='+v', extrude=0.006)

    for mb in (mb_shell, mb_win, mb_glz, mb_wood, mb_roof, mb_site):
        mb.finalize()


# =============================================================================
# 7. LEVEL 1 STRUCTURAL SLABS, CEILINGS, PARTITIONS & DOORS (ZERO OVERLAP)
# =============================================================================
def build_level1_architecture(col, root):
    mb_flr  = MeshBuilder("Hillel_L1_Floors_And_Ceilings", col, root)
    mb_part = MeshBuilder("Hillel_L1_Interior_Partitions", col, root)
    mb_door = MeshBuilder("Hillel_L1_Interior_Doors_And_Trim", col, root)

    # --- A. NON-OVERLAPPING FINISHED FLOOR SLABS (Z = Z_B_CLG (-0.18) .. Z_L1_FLR (+0.22)) ---
    # Every room zone gets its authentic finished floor material on '+z' and basement ceiling on '-z'!
    # Note: Stairwell footprint u in [U_STAIR_W .. U_STAIR_E] (-4.50..-0.60), v in [V_CORR_N .. VI_NC_N] (3.00..7.31)
    # is COMPLETELY OMITTED from the L1 slab so the stair is 100% open & walkable!

    def slab(u0, u1, v0, v1, top_mat, bot_mat="Hillel_Ceiling_ACT"):
        mb_flr.box(u0, u1, v0, v1, Z_B_CLG, Z_L1_FLR, "Hillel_Concrete",
                   face_mats={'+z': top_mat, '-z': bot_mat})

    # 1. Sanctuary / Social Hall (Golden Oak hardwood plank floor!) + SW notch basement ceiling closure strip!
    slab(UI_SW, U_SANCT_E, VI_SW_S, VI_SW_I, "Hillel_Oak_Floor")
    slab(UI_W,  U_SANCT_E, VI_SW_I, V_CORR_S, "Hillel_Oak_Floor")
    mb_flr.box(UB_W, UI_SW, VB_S, VI_SW_I, Z_B_CLG, Z_GRADE - 0.01, "Hillel_Concrete",
               face_mats={'-z': "Hillel_Ceiling_ACT"})
    # 2. Entry Foyer (Classic 1951 Terrazzo!) + Structural Basement Ceiling Slab under Entry Porch!
    slab(U_SANCT_E, U_FOYER_E, VI_PORCH, V_CORR_S, "Hillel_Terrazzo")
    mb_flr.box(U_SANCT_E, U_FOYER_E, VB_S, VI_PORCH, Z_B_CLG, Z_GRADE - 0.01, "Hillel_Concrete",
               face_mats={'-z': "Hillel_Ceiling_ACT"})
    # 3. Southeast Fireside Lounge & Judaica Library (Warm Oak Hardwood!)
    slab(U_FOYER_E, UI_E, VI_SE_S, V_CORR_S, "Hillel_Oak_Floor")
    # 4. Main East-West Corridor (Terrazzo!)
    slab(U_NENT_W, UI_E, V_CORR_S, V_CORR_N, "Hillel_Terrazzo")
    # 5. Northwest Dual Kosher Kitchen + Pantry (Commercial Quarry Tile!)
    slab(UI_W, U_NENT_W, V_CORR_S, VI_NC_N, "Hillel_Quarry_Tile")
    slab(UI_W, UI_NW_E,  VI_NC_N,  VI_NW_N, "Hillel_Quarry_Tile", bot_mat="Hillel_Concrete")
    # 6. North Rear Parking Vestibule (Terrazzo!)
    slab(U_NENT_W, U_STAIR_W, V_CORR_N, VI_NC_N, "Hillel_Terrazzo")
    # (Stairwell U_STAIR_W .. U_STAIR_E, V_CORR_N .. VI_NC_N is OPEN!)
    # 7. Men's & Women's Restrooms (Ceramic Tile!)
    slab(U_STAIR_E, U_RR_E, V_CORR_N, VI_NC_N, "Hillel_Restroom_Tile")
    # 8. Executive Director Office (Warm Carpet!)
    slab(U_RR_E, U_OFF_MID, V_CORR_N, VI_NC_N, "Hillel_Carpet_Warm")
    # 9. Rabbi Office & JLF Seminar Room (Warm Carpet!)
    slab(U_OFF_MID, UI_E, V_CORR_N, VI_NE_N, "Hillel_Carpet_Warm")

    # --- B. FINISHED CEILING PLANES (Z_L1_CLG = 3.48 .. Z_EAVE_B - 0.01 = 3.51, strictly inside inner walls!) ---
    Z_CLG_TOP = Z_EAVE_B - 0.01
    mb_flr.box(UI_SW, U_PORCH_W - W_EXT, VI_SW_S, VI_SW_I, Z_L1_CLG, Z_CLG_TOP, "Hillel_Ceiling_ACT")
    mb_flr.box(UI_W,  U_PORCH_W - W_EXT, VI_SW_I, VI_PORCH, Z_L1_CLG, Z_CLG_TOP, "Hillel_Ceiling_ACT")
    mb_flr.box(UI_W,  U_N_STEP - W_EXT,  VI_PORCH, VI_NC_N, Z_L1_CLG, Z_CLG_TOP, "Hillel_Ceiling_ACT")
    mb_flr.box(U_FOYER_E, U_N_STEP - W_EXT, VI_SE_S, VI_PORCH, Z_L1_CLG, Z_CLG_TOP, "Hillel_Ceiling_ACT")
    mb_flr.box(U_N_STEP - W_EXT, UI_E, VI_SE_S, VI_NE_N, Z_L1_CLG, Z_CLG_TOP, "Hillel_Ceiling_ACT")
    # NW Wing slightly lower ceiling (cleanly below NW roof slab at 3.24)
    mb_flr.box(UI_W, UI_NW_E, VI_NC_N, VI_NW_N, Z_NW_CLG, Z_NW_CLG + 0.04, "Hillel_Ceiling_ACT")

    # --- C. LEVEL 1 INTERIOR PARTITIONS (ALL PUNCHED FOR WALKABLE DOORS/PORTALS!) ---
    # 1. Sanctuary East Mizrach Wall / Foyer West Wall at u = U_SANCT_E (-2.04 .. -1.88), v = VI_PORCH .. V_CORR_S
    # (South of VI_PORCH, the exterior entry cheek wall [-2.04..-1.72] already forms the Sanctuary East wall!)
    build_punched_wall_v(mb_part, VI_PORCH, V_CORR_S, U_SANCT_E, U_SANCT_E + W_INT, Z_L1_FLR, Z_L1_CLG,
                         [(-2.20, 0.60, Z_L1_FLR, 2.75)],
                         "Hillel_Interior_Plaster", "Hillel_Interior_Plaster")
    # Oak casing frame around the grand Sanctuary-Foyer Portal
    mb_door.box(U_SANCT_E - 0.02, U_SANCT_E + W_INT + 0.02, -2.20, -2.12, Z_L1_FLR, 2.75, "Hillel_Golden_Oak")
    mb_door.box(U_SANCT_E - 0.02, U_SANCT_E + W_INT + 0.02,  0.52,  0.60, Z_L1_FLR, 2.75, "Hillel_Golden_Oak")
    mb_door.box(U_SANCT_E - 0.02, U_SANCT_E + W_INT + 0.02, -2.12,  0.52, 2.67, 2.75, "Hillel_Golden_Oak")

    # 2. Main South Corridor Wall at v = V_CORR_S (1.04 .. 1.20), spanning from West wall to East wall
    # Openings: Kitchen double swing door (-10.8..-9.2), Kitchen serving pass-through (-8.4..-6.9, z=1.05..2.05),
    # Foyer-Corridor open passage (-1.50..+1.45), Fireside Lounge / Library wide opening (+4.60..+7.60)!
    build_punched_wall_u(mb_part, UI_W, U_NENT_W, V_CORR_S - W_INT, V_CORR_S, Z_L1_FLR, Z_L1_CLG,
                         [(-12.60, -11.30, Z_L1_FLR, 2.18), (-10.40, -7.80, 1.00, 2.15)],
                         "Hillel_Interior_Plaster", "Hillel_Interior_Plaster")
    # Stainless Kosher Serving Pass-Through Counter between Kitchen & Sanctuary (cleanly inside opening!)
    mb_door.box(-10.394, -7.806, V_CORR_S - W_INT - 0.16, V_CORR_S + 0.16, 1.004, 1.076, "Hillel_Stainless")
    add_interior_door(mb_door, 'U', V_CORR_S - W_INT/2, -12.60, -11.30, Z_L1_FLR, open_dir=1)

    build_punched_wall_u(mb_part, U_NENT_W, U_SANCT_E, V_CORR_S - W_INT, V_CORR_S, Z_L1_FLR, Z_L1_CLG,
                         [(-5.60, -4.40, Z_L1_FLR, 2.18)],
                         "Hillel_Interior_Plaster", "Hillel_Interior_Plaster")
    add_interior_door(mb_door, 'U', V_CORR_S - W_INT/2, -5.60, -4.40, Z_L1_FLR, open_dir=-1)

    # Foyer-to-Corridor open archway (U_SANCT_E + W_INT .. U_FOYER_E is completely open above 0 -> clean soffit header at z=2.85..3.48)
    mb_part.box(U_SANCT_E + W_INT, U_FOYER_E, V_CORR_S - W_INT, V_CORR_S, 2.85, Z_L1_CLG, "Hillel_Interior_Plaster")

    # Lounge/Library North Wall (U_FOYER_E .. UI_E) with wide open passage to Corridor (+4.20 .. +7.40) + Library entry (+11.80..+13.10)
    build_punched_wall_u(mb_part, U_FOYER_E, UI_E, V_CORR_S - W_INT, V_CORR_S, Z_L1_FLR, Z_L1_CLG,
                         [(4.20, 7.40, Z_L1_FLR, 2.75), (11.80, 13.10, Z_L1_FLR, 2.22)],
                         "Hillel_Interior_Plaster", "Hillel_Interior_Plaster")
    mb_door.box(4.20, 4.28, V_CORR_S - W_INT - 0.02, V_CORR_S + 0.02, Z_L1_FLR, 2.75, "Hillel_Golden_Oak")
    mb_door.box(7.32, 7.40, V_CORR_S - W_INT - 0.02, V_CORR_S + 0.02, Z_L1_FLR, 2.75, "Hillel_Golden_Oak")
    mb_door.box(4.28, 7.32, V_CORR_S - W_INT - 0.02, V_CORR_S + 0.02, 2.67, 2.75, "Hillel_Golden_Oak")
    add_interior_door(mb_door, 'U', V_CORR_S - W_INT/2, 11.80, 13.10, Z_L1_FLR, open_dir=-1)

    # 3. Main North Corridor Wall at v = V_CORR_N (3.00 .. 3.16), u = U_NENT_W .. UI_E
    # Openings: North Vestibule open (-6.50..-4.70), Stairwell door (-3.95..-2.75),
    # Men's RR (+0.15..+1.15), Women's RR (+2.75..+3.75), Director Office (+6.20..+7.20),
    # Rabbi Office (+10.00..+11.00), JLF Conference Room (+13.20..+14.30)!
    build_punched_wall_u(mb_part, U_NENT_W, UI_E, V_CORR_N, V_CORR_N + W_INT, Z_L1_FLR, Z_L1_CLG,
                         [(-6.45, -4.75, Z_L1_FLR, 2.65),
                          (-3.95, -2.75, Z_L1_FLR, 2.18),
                          ( 0.15,  1.15, Z_L1_FLR, 2.18),
                          ( 2.75,  3.75, Z_L1_FLR, 2.18),
                          ( 6.20,  7.20, Z_L1_FLR, 2.18),
                          (10.00, 11.00, Z_L1_FLR, 2.18),
                          (13.20, 14.30, Z_L1_FLR, 2.18)],
                         "Hillel_Interior_Plaster", "Hillel_Interior_Plaster")
    for (d0, d1) in [(-3.95, -2.75), (0.15, 1.15), (2.75, 3.75), (6.20, 7.20), (10.00, 11.00), (13.20, 14.30)]:
        add_interior_door(mb_door, 'U', V_CORR_N + W_INT/2, d0, d1, Z_L1_FLR, open_dir=1)

    # 4. Kitchen East Wall (separating Kosher Kitchen from Corridor & North Vestibule) at u = U_NENT_W (-6.80)
    build_punched_wall_v(mb_part, V_CORR_S, VI_NC_N, U_NENT_W - W_INT, U_NENT_W, Z_L1_FLR, Z_L1_CLG,
                         [(1.50, 2.65, Z_L1_FLR, 2.18)],
                         "Hillel_Interior_Plaster", "Hillel_Interior_Plaster")
    add_interior_door(mb_door, 'V', U_NENT_W - W_INT/2, 1.50, 2.65, Z_L1_FLR, open_dir=-1)

    # Pantry Wall at v = VI_NC_N (7.15..7.31) separating Kitchen from NW Dry-Goods Pantry (full height to Z_L1_CLG!)
    build_punched_wall_u(mb_part, UI_W, U_NENT_W - W_INT, VI_NC_N - W_INT, VI_NC_N, Z_L1_FLR, Z_L1_CLG,
                         [(-11.80, -10.30, Z_L1_FLR, 2.25)],
                         "Hillel_Interior_Plaster", "Hillel_Interior_Plaster")

    # 5. North Room Dividers (between V_CORR_N + W_INT = 3.16 and North inner wall)
    mb_part.box(U_STAIR_W - W_INT/2, U_STAIR_W + W_INT/2, V_CORR_N + W_INT, VI_NC_N, Z_L1_FLR, Z_L1_CLG, "Hillel_Interior_Plaster")
    mb_part.box(U_STAIR_E - W_INT/2, U_STAIR_E + W_INT/2, V_CORR_N + W_INT, VI_NC_N, Z_L1_FLR, Z_L1_CLG, "Hillel_Interior_Plaster")
    mb_part.box(U_RR_MID  - W_INT/2, U_RR_MID  + W_INT/2, V_CORR_N + W_INT, VI_NC_N, Z_L1_FLR, Z_L1_CLG, "Hillel_Restroom_Tile")
    mb_part.box(U_RR_E    - W_INT/2, U_RR_E    + W_INT/2, V_CORR_N + W_INT, VI_NC_N, Z_L1_FLR, Z_L1_CLG, "Hillel_Interior_Plaster")
    mb_part.box(U_OFF_MID - W_INT/2, U_OFF_MID + W_INT/2, V_CORR_N + W_INT, VI_NE_N, Z_L1_FLR, Z_L1_CLG, "Hillel_Interior_Plaster")
    mb_part.box(U_CONF_W  - W_INT/2, U_CONF_W  + W_INT/2, V_CORR_N + W_INT, VI_NE_N, Z_L1_FLR, Z_L1_CLG, "Hillel_Interior_Plaster")

    # Continuous Architectural Baseboards along Level 1 public walls (cleanly 14 mm proud, zero Z-fighting!)
    mb_door.box(UI_SW + 0.02, U_SANCT_E - 0.02, VI_SW_S + 0.004, VI_SW_S + 0.020, Z_L1_FLR, Z_L1_FLR + 0.11, "Hillel_Golden_Oak")
    mb_door.box(U_FOYER_E + 0.02, UI_E - 0.02, VI_SE_S + 0.004, VI_SE_S + 0.020, Z_L1_FLR, Z_L1_FLR + 0.11, "Hillel_Golden_Oak")
    mb_door.box(UI_W + 0.004, UI_W + 0.020, VI_SW_I + 0.02, V_CORR_S - W_INT - 0.02, Z_L1_FLR, Z_L1_FLR + 0.11, "Hillel_Golden_Oak")
    mb_door.box(UI_E - 0.020, UI_E - 0.004, VI_SE_S + 0.02, V_CORR_S - W_INT - 0.02, Z_L1_FLR, Z_L1_FLR + 0.11, "Hillel_Golden_Oak")
    # Kitchen quarry-tile cove baseboard (clean dark rubber cove base along kitchen walls!)
    mb_door.box(UI_W + 0.004, UI_W + 0.018, V_CORR_S + 0.02, VI_NC_N - W_INT - 0.02, Z_L1_FLR, Z_L1_FLR + 0.10, "Hillel_Baseboard_Dark")
    mb_door.box(U_NENT_W - W_INT - 0.018, U_NENT_W - W_INT - 0.004, 2.66, VI_NC_N - W_INT - 0.02, Z_L1_FLR, Z_L1_FLR + 0.10, "Hillel_Baseboard_Dark")
    # Oak door casing framing the Kosher Pantry doorway!
    mb_door.box(-11.80, -11.74, VI_NC_N - W_INT - 0.015, VI_NC_N + 0.015, Z_L1_FLR, 2.25, "Hillel_Golden_Oak")
    mb_door.box(-10.36, -10.30, VI_NC_N - W_INT - 0.015, VI_NC_N + 0.015, Z_L1_FLR, 2.25, "Hillel_Golden_Oak")
    mb_door.box(-11.74, -10.36, VI_NC_N - W_INT - 0.015, VI_NC_N + 0.015, 2.19, 2.25, "Hillel_Golden_Oak")

    for mb in (mb_flr, mb_part, mb_door):
        mb.finalize()


# =============================================================================
# 8. LEVEL 1 RICH PHOTO-GROUNDED INTERIOR FURNISHING & NATIVE LIGHTING
# =============================================================================
def build_level1_interiors(col, root):
    mb_sanct = MeshBuilder("Hillel_L1_Sanctuary_And_Bimah", col, root)
    mb_lounge = MeshBuilder("Hillel_L1_Fireside_Lounge_And_Library", col, root)
    mb_kit   = MeshBuilder("Hillel_L1_Dual_Kosher_Kitchen", col, root)
    mb_off   = MeshBuilder("Hillel_L1_Offices_Foyer_And_Restrooms", col, root)
    mb_fix   = MeshBuilder("Hillel_L1_Light_Fixtures", col, root)

    zf = Z_L1_FLR

    # -------------------------------------------------------------------------
    # A. SANCTUARY & SHABBAT SOCIAL HALL (u in [-14.94 .. -2.10], v in [-9.72 .. +1.04])
    # Grounded in purduehillel_org_hero.jpg, crop_hall_2023.jpg, and Spring 2022 p.7!
    # -------------------------------------------------------------------------
    # 1. Raised 2-Step Golden-Oak Bimah Platform against Mizrach (East) wall u = -2.10
    mb_sanct.box(-4.20, U_SANCT_E, -8.70, -3.10, zf, zf + 0.14, "Hillel_Golden_Oak")
    mb_sanct.box(-3.88, U_SANCT_E, -8.40, -3.40, zf + 0.14, zf + 0.28, "Hillel_Golden_Oak")
    z_bim = zf + 0.28  # 0.50 m

    # Full-height Golden-Oak Paneled Sanctuary Focal Wall & Proscenium Surround (u = -2.36 .. U_SANCT_E - 0.005)
    # Left & Right Oak Proscenium Piers stop cleanly at z = 3.04 under the Proscenium Canopy Header!
    u_bim_w = U_SANCT_E - 0.005
    mb_sanct.box(-2.38, u_bim_w, -8.40, -6.85, z_bim, 3.04, "Hillel_Golden_Oak")
    mb_sanct.box(-2.38, u_bim_w, -4.95, -3.40, z_bim, 3.04, "Hillel_Golden_Oak")
    # Deep Oak Proscenium Canopy Header above Bimah (matches purduehillel_org_hero.jpg!)
    mb_sanct.box(-2.65, u_bim_w, -8.40, -3.40, 3.04, Z_L1_CLG - 0.01, "Hillel_Golden_Oak")
    # Recessed Oak Back Wall of Ark Alcove
    mb_sanct.box(-2.18, u_bim_w, -6.85, -4.95, z_bim, 3.04, "Hillel_Golden_Oak")

    # Aron HaKodesh (Torah Ark Cabinet, v = -6.55 .. -5.25, z = z_bim + 0.35 .. 2.38)
    mb_sanct.box(-2.60, -2.18, -6.58, -5.22, z_bim, z_bim + 0.36, "Hillel_Golden_Oak")      # Ark pedestal base
    mb_sanct.box(-2.56, -2.18, -6.58, -6.46, z_bim + 0.36, 2.38, "Hillel_Golden_Oak")       # Ark S side
    mb_sanct.box(-2.56, -2.18, -5.34, -5.22, z_bim + 0.36, 2.38, "Hillel_Golden_Oak")       # Ark N side
    mb_sanct.box(-2.60, -2.18, -6.58, -5.22, 2.38, 2.48, "Hillel_Golden_Oak")               # Ark cornice
    # Ark interior dark velvet backing + Parted Ark Doors revealing Torah Scrolls!
    mb_sanct.box(-2.24, -2.18, -6.46, -5.34, z_bim + 0.36, 2.38, "Hillel_Navy_Velvet")
    mb_sanct.box(-2.58, -2.53, -6.46, -6.22, z_bim + 0.38, 2.36, "Hillel_Dark_Walnut")      # S parted door
    mb_sanct.box(-2.58, -2.53, -5.58, -5.34, z_bim + 0.38, 2.36, "Hillel_Dark_Walnut")      # N parted door
    # 3 Prominent Velvet-Mantled Torah Scrolls with Silver/Brass Rimonim (Crowns) & Choshen Breastplates!
    for (tv, tmat) in [(-6.16, "Hillel_Navy_Velvet"), (-5.90, "Hillel_Burgundy_Velvet"), (-5.64, "Hillel_Tablecloth")]:
        # Elevated velvet Torah mantle clearly visible above the Bimah lectern!
        mb_sanct.cyl(-2.38, tv, z_bim + 0.56, z_bim + 1.30, 0.095, 0.092, 20, tmat)
        mb_sanct.cyl(-2.38, tv, z_bim + 0.36, z_bim + 0.56, 0.045, 0.045, 14, "Hillel_Dark_Walnut")
        # Gold embroidered band & silver breastplate (Choshen)
        mb_sanct.cyl(-2.38, tv, z_bim + 0.62, z_bim + 0.67, 0.098, 0.098, 20, "Hillel_Brass")
        mb_sanct.box(-2.482, -2.470, tv - 0.055, tv + 0.055, z_bim + 0.88, z_bim + 1.08, "Hillel_Silver")
        # Twin Etz Chaim wooden rollers + ornate Silver Rimonim crowns & finials
        for dv in (-0.045, 0.045):
            mb_sanct.cyl(-2.38, tv + dv, z_bim + 1.30, z_bim + 1.48, 0.016, 0.016, 12, "Hillel_Dark_Walnut")
            mb_sanct.cyl(-2.38, tv + dv, z_bim + 1.48, z_bim + 1.62, 0.036, 0.020, 14, "Hillel_Silver")
            mb_sanct.cyl(-2.38, tv + dv, z_bim + 1.62, z_bim + 1.68, 0.022, 0.008, 12, "Hillel_Brass")
    # Warm Ark interior spotlight illuminating the Torah scrolls
    add_native_light(col, root, "Lgt_Ark_Interior", -2.48, -5.90, 2.34, energy=24.0, color=(1.0, 0.90, 0.72), ltype='AREA', size=0.45)

    # Signature Vibrant Stained-Glass / Mosaic Star of David (Magen David) above the Ark (Spring 2022 p.7!)
    sz_c, sv_c, su_f = 2.74, -5.90, -2.23
    r_out, r_in = 0.28, 0.155
    star_mats = ["Hillel_Star_Red", "Hillel_Star_Orange", "Hillel_Star_Yellow",
                 "Hillel_Star_Green", "Hillel_Star_Blue", "Hillel_Star_Purple"]
    # 6 colorful jewel-tone triangles + proud bright center hexagon (clean relief, zero coplanar faces!)
    hex_pts = [(sv_c + r_in * math.cos(math.radians(60*k + 30)),
                sz_c + r_in * math.sin(math.radians(60*k + 30))) for k in range(6)]
    mb_sanct.tri_prism_u(su_f - 0.046, su_f - 0.026, hex_pts, "Hillel_Star_White")
    for k in range(6):
        a0 = math.radians(60*k + 30)
        a1 = math.radians(60*(k+1) + 30)
        am = math.radians(60*k + 60)
        p0 = (sv_c + r_in * math.cos(a0), sz_c + r_in * math.sin(a0))
        p1 = (sv_c + r_in * math.cos(a1), sz_c + r_in * math.sin(a1))
        pt = (sv_c + r_out * math.cos(am), sz_c + r_out * math.sin(am))
        dk = k * 0.002
        mb_sanct.tri_prism_u(su_f - 0.024 - dk, su_f - 0.002 - dk, [p0, pt, p1], star_mats[k])

    # Suspended Brass & Glowing Amber Ner Tamid (Eternal Light) forward of proscenium (purduehillel_org_hero.jpg!)
    mb_sanct.cyl(-2.72, -5.90, 2.78, 3.04, 0.012, 0.012, 10, "Hillel_Brass")
    mb_sanct.cyl(-2.72, -5.90, 2.60, 2.78, 0.085, 0.065, 14, "Hillel_Emit_NerTamid")
    mb_sanct.cyl(-2.72, -5.90, 2.55, 2.60, 0.060, 0.085, 14, "Hillel_Brass")
    add_native_light(col, root, "Lgt_Ner_Tamid", -2.72, -5.90, 2.68, energy=12.0, color=(1.0, 0.78, 0.36), ltype='POINT', size=0.08)

    # Golden-Oak Mid-Century Bimah Reading Desk / Lectern (Spring 2022 p.7!)
    mb_sanct.box(-3.55, -2.95, -6.38, -5.42, z_bim, z_bim + 0.98, "Hillel_Golden_Oak")
    mb_sanct.box(-3.62, -2.88, -6.46, -5.34, z_bim + 0.98, z_bim + 1.06, "Hillel_Golden_Oak")
    mb_sanct.box(-3.56, -2.94, -6.36, -5.44, z_bim + 1.06, z_bim + 1.08, "Hillel_Navy_Velvet")

    # Draped American Flag (North of Bimah) & Israeli Flag w/ true 6-pointed Magen David (South of Bimah)!
    for (fv, is_israel) in [(-3.75, False), (-8.05, True)]:
        mb_sanct.cyl(-2.78, fv, z_bim, z_bim + 0.08, 0.16, 0.12, 18, "Hillel_Brass")
        mb_sanct.cyl(-2.78, fv, z_bim + 0.08, z_bim + 2.52, 0.022, 0.022, 12, "Hillel_Golden_Oak")
        mb_sanct.cyl(-2.78, fv, z_bim + 2.52, z_bim + 2.66, 0.036, 0.008, 12, "Hillel_Brass")
        # Gold corded crossbar & softly rippled multi-fold hanging flag drape (5 staggered vertical pleats!)
        mb_sanct.cyl(-2.82, z_bim + 2.42, fv - 0.22, fv + 0.22, 0.012, 0.012, 10, "Hillel_Brass", axis='V')
        pleat_ws = [(-0.20, -0.12, -2.93), (-0.12, -0.04, -2.96), (-0.04, 0.04, -2.94),
                    ( 0.04,  0.12, -2.97), ( 0.12,  0.20, -2.93)]
        if is_israel:
            for (dv0, dv1, pu) in pleat_ws:
                mb_sanct.box(pu, pu + 0.028, fv + dv0, fv + dv1, z_bim + 1.34, z_bim + 2.40, "Hillel_Flag_White")
                mb_sanct.box(pu - 0.008, pu - 0.002, fv + dv0 + 0.002, fv + dv1 - 0.002, z_bim + 2.18, z_bim + 2.28, "Hillel_Flag_Blue")
                mb_sanct.box(pu - 0.008, pu - 0.002, fv + dv0 + 0.002, fv + dv1 - 0.002, z_bim + 1.46, z_bim + 1.56, "Hillel_Flag_Blue")
            # True 6-pointed Star of David (two interlocking equilateral blue triangles!) centered on Israeli flag!
            mc_v, mc_z, mc_u = fv, z_bim + 1.87, -2.982
            sr = 0.125
            up_tri = [(mc_v + sr * math.cos(math.radians(90 + 120*k)), mc_z + sr * math.sin(math.radians(90 + 120*k))) for k in range(3)]
            dn_tri = [(mc_v + sr * math.cos(math.radians(270 + 120*k)), mc_z + sr * math.sin(math.radians(270 + 120*k))) for k in range(3)]
            mb_sanct.tri_prism_u(mc_u - 0.006, mc_u - 0.001, up_tri, "Hillel_Flag_Blue")
            mb_sanct.tri_prism_u(mc_u - 0.012, mc_u - 0.007, dn_tri, "Hillel_Flag_Blue")
        else:
            for idx_p, (dv0, dv1, pu) in enumerate(pleat_ws):
                mb_sanct.box(pu, pu + 0.028, fv + dv0, fv + dv1, z_bim + 1.34, z_bim + 2.40, "Hillel_Flag_Red")
                for sz in (1.42, 1.58, 1.74, 1.90, 2.06, 2.22):
                    if idx_p < 2 and sz >= 1.88:
                        continue
                    mb_sanct.box(pu - 0.008, pu - 0.002, fv + dv0 + 0.002, fv + dv1 - 0.002, z_bim + sz, z_bim + sz + 0.075, "Hillel_Flag_White")
                if idx_p < 2:
                    mb_sanct.box(pu - 0.009, pu - 0.002, fv + dv0 + 0.002, fv + dv1 - 0.002, z_bim + 1.88, z_bim + 2.39, "Hillel_Flag_Blue")

    # 2. Long White-Clothed Shabbat & Bagel Break Dining Tables + Sculpted Contoured Chairs!
    # (TECH-1: table legs strictly inset 10 cm from tablecloth skirt & chairs strictly outside -> 0 SAT overlaps!)
    for tv in (-7.20, -4.10):
        mb_sanct.cushion_box(-12.40, -5.60, tv - 0.52, tv + 0.52, zf + 0.72, zf + 0.77, "Hillel_Tablecloth", bevel=0.014)
        mb_sanct.box(-12.40, -5.60, tv - 0.52, tv - 0.495, zf + 0.22, zf + 0.72, "Hillel_Tablecloth")
        mb_sanct.box(-12.40, -5.60, tv + 0.495, tv + 0.52, zf + 0.22, zf + 0.72, "Hillel_Tablecloth")
        mb_sanct.box(-12.40, -12.375, tv - 0.49, tv + 0.49, zf + 0.22, zf + 0.72, "Hillel_Tablecloth")
        mb_sanct.box( -5.625,  -5.60, tv - 0.49, tv + 0.49, zf + 0.22, zf + 0.72, "Hillel_Tablecloth")
        for lu in (-12.05, -9.20, -8.80, -5.95):
            mb_sanct.cyl(lu, tv - 0.36, zf, zf + 0.71, 0.022, 0.022, 10, "Hillel_Black_Metal")
            mb_sanct.cyl(lu, tv + 0.36, zf, zf + 0.71, 0.022, 0.022, 10, "Hillel_Black_Metal")
        # Shabbat place settings (smooth 24-seg porcelain plates, stemmed silver Kiddush goblets, sculpted chairs!)
        for pu in (-11.6, -10.5, -9.4, -8.3, -7.2, -6.2):
            for side in (-1, 1):
                py = tv + side * 0.31
                mb_sanct.cyl(pu, py, zf + 0.772, zf + 0.790, 0.115, 0.125, 24, "Hillel_Porcelain")
                mb_sanct.cyl(pu + 0.14, py - side * 0.06, zf + 0.772, zf + 0.805, 0.024, 0.010, 14, "Hillel_Silver")
                mb_sanct.cyl(pu + 0.14, py - side * 0.06, zf + 0.805, zf + 0.875, 0.018, 0.032, 14, "Hillel_Silver")
                # Sculpted contoured dining chair cleanly clear of tablecloth skirt!
                mb_sanct.sculpted_chair(pu, tv + side * 0.80, zf, facing=('-v' if side > 0 else '+v'),
                                        mat_up="Hillel_Brown_Fabric", mat_leg="Hillel_Black_Metal")
        # Centerpiece: Multi-braided golden Challah on walnut board + turned brass Shabbat candlesticks w/ glowing flames!
        mb_sanct.box(-9.36, -8.64, tv - 0.14, tv + 0.14, zf + 0.772, zf + 0.794, "Hillel_Dark_Walnut")
        for bu in (-9.20, -9.06, -8.92, -8.78):
            mb_sanct.cushion_box(bu - 0.075, bu + 0.075, tv - 0.095, tv + 0.095, zf + 0.794, zf + 0.875, "Hillel_Challah", bevel=0.032)
        for cu in (-7.76, -7.54):
            mb_sanct.cyl(cu, tv, zf + 0.772, zf + 0.805, 0.048, 0.022, 16, "Hillel_Brass")
            mb_sanct.cyl(cu, tv, zf + 0.805, zf + 0.94,  0.014, 0.018, 14, "Hillel_Brass")
            mb_sanct.cyl(cu, tv, zf + 0.94,  zf + 0.97,  0.028, 0.024, 14, "Hillel_Brass")
            mb_sanct.cyl(cu, tv, zf + 0.97,  zf + 1.10,  0.011, 0.010, 12, "Hillel_Tablecloth")
            mb_sanct.cyl(cu, tv, zf + 1.10,  zf + 1.14,  0.008, 0.002, 10, "Hillel_Emit_Candle")

    # Classic Mid-Century Wood Sanctuary Pews along the North side (disjoint joinery — zero overlap!)
    for pv in (-1.40, -0.35):
        mb_sanct.box(-12.20, -6.20, pv - 0.26, pv + 0.22, zf + 0.42, zf + 0.47, "Hillel_Golden_Oak")
        mb_sanct.box(-12.20, -6.20, pv + 0.22, pv + 0.28, zf + 0.42, zf + 0.92, "Hillel_Golden_Oak")
        mb_sanct.box(-12.16, -6.24, pv - 0.23, pv + 0.21, zf + 0.47, zf + 0.51, "Hillel_Orange_Leather")
        # End panels strictly outside seat span + center leg strictly below seat!
        mb_sanct.box(-12.28, -12.20, pv - 0.28, pv + 0.28, zf, zf + 0.94, "Hillel_Golden_Oak")
        mb_sanct.box( -6.20,  -6.12, pv - 0.28, pv + 0.28, zf, zf + 0.94, "Hillel_Golden_Oak")
        mb_sanct.box( -9.24,  -9.16, pv - 0.24, pv + 0.24, zf, zf + 0.42, "Hillel_Golden_Oak")

    # 9-Branch Brass Hanukkiyah (Menorah) on the South Window Sill (crop_hall_2023.jpg!)
    mb_sanct.box(-5.20, -4.60, VI_SW_S + 0.04, VI_SW_S + 0.16, 0.74, 0.78, "Hillel_Brass")
    mb_sanct.cyl(-4.90, VI_SW_S + 0.10, 0.78, 1.18, 0.016, 0.016, 10, "Hillel_Brass")
    mb_sanct.box(-5.18, -4.62, VI_SW_S + 0.085, VI_SW_S + 0.115, 1.04, 1.07, "Hillel_Brass")
    for k in range(9):
        ku = -5.16 + k * 0.065
        kh = 1.24 if k == 4 else 1.16
        mb_sanct.cyl(ku, VI_SW_S + 0.10, 1.07, kh, 0.012, 0.012, 8, "Hillel_Brass")

    # Woven Aisle Runner Carpet (cleanly 8 mm above oak floor!)
    mb_sanct.box(-13.80, -4.30, -6.15, -5.15, zf + 0.008, zf + 0.018, "Hillel_Carpet_Blue")

    # Pleated Mid-Century Vertical Window Drapes flanking South Sanctuary Window Groups
    for du in (-13.68, -8.88, -6.58, -2.02):
        mb_sanct.box(du - 0.18, du + 0.18, VI_SW_S + 0.02, VI_SW_S + 0.14, zf + 0.04, 3.24, "Hillel_Drape_Linen")

    # Sanctuary Ceiling Troffers (3x2 clean grid + Bimah spotlights!)
    for tu in (-12.0, -8.5, -5.0):
        for tv in (-7.2, -2.2):
            add_ceiling_troffer(mb_fix, col, root, f"Sanct_{int(abs(tu))}_{int(abs(tv))}", tu, tv, Z_L1_CLG, du=0.60, dv=1.18, energy=62.0)
    add_recessed_downlight(mb_fix, col, root, "Bimah_Spot_S", -3.20, -7.20, Z_L1_CLG, r=0.10, energy=36.0)
    add_recessed_downlight(mb_fix, col, root, "Bimah_Spot_N", -3.20, -4.60, Z_L1_CLG, r=0.10, energy=36.0)

    # -------------------------------------------------------------------------
    # B. SOUTHEAST FIRESIDE STUDENT LOUNGE, JUDAICA LIBRARY & COFFEE BAR
    # (u in [+1.814 .. +15.53], v in [-10.90 .. +1.04])
    # Grounded in crop_int_2022.png, page-04, page-08, page-09, nl2023 p05!
    # -------------------------------------------------------------------------
    # 1. Iconic 1951 Coursed Indiana Limestone Fireplace (directly under rooftop chimney!)
    # Chimney breast u = +1.814 .. +4.55, v = -8.25 .. -7.15 (facing EAST into Fireside Lounge AND SOUTH toward window!)
    # Wait: in crop_int_2022.png, the fireplace faces EAST (+u) directly perpendicular to the South windows!
    # Let's build the firebox opening facing EAST (+u) at u = +4.55, v in [-8.25 .. -7.15] (or wider v=-8.70..-6.40)!
    fp_u0, fp_u1 = U_FOYER_E, 3.65
    fp_v0, fp_v1 = -8.85, -6.35
    # Raised Indiana limestone hearth bench (z = zf .. zf + 0.24, projecting +0.42 m east!)
    mb_lounge.box(fp_u0, fp_u1 + 0.44, fp_v0 - 0.10, fp_v1 + 0.10, zf, zf + 0.24, "Hillel_Limestone_Trim")
    # Solid coursed limestone side piers flanking firebox (v = -8.85..-8.22 and -6.98..-6.35)
    mb_lounge.box(fp_u0, fp_u1, fp_v0, -8.22, zf + 0.24, Z_L1_CLG, "Hillel_Indiana_Limestone")
    mb_lounge.box(fp_u0, fp_u1, -6.98, fp_v1, zf + 0.24, Z_L1_CLG, "Hillel_Indiana_Limestone")
    # Back wall of firebox (dark firebrick!) & upper limestone chimney breast above firebox
    mb_lounge.box(fp_u0, fp_u1 - 0.56, -8.22, -6.98, zf + 0.24, 1.38, "Hillel_Firebrick")
    mb_lounge.box(fp_u0, fp_u1, -8.22, -6.98, 1.38, Z_L1_CLG, "Hillel_Indiana_Limestone")
    # Floating heavy Golden-Oak Mid-Century Mantel Shelf (crop_int_2022.png!)
    mb_lounge.box(fp_u0 + 0.02, fp_u1 + 0.26, fp_v0 - 0.08, fp_v1 + 0.08, 1.48, 1.58, "Hillel_Golden_Oak")
    # Wrought-iron fireplace grate, stacked charred/split firewood logs & softly glowing orange ember coals!
    for gv in (-7.98, -7.79, -7.60, -7.41, -7.22):
        mb_lounge.box(fp_u1 - 0.46, fp_u1 - 0.12, gv - 0.014, gv + 0.014, zf + 0.30, zf + 0.33, "Hillel_Black_Metal")
    for gu in (fp_u1 - 0.44, fp_u1 - 0.16):
        mb_lounge.box(gu - 0.015, gu + 0.015, -8.00, -7.20, zf + 0.25, zf + 0.30, "Hillel_Black_Metal")
    # Clustered glowing warm orange-red ember coals nestled beneath the logs (strictly disjoint!)
    for (eu, ev, er) in [(fp_u1 - 0.34, -7.80, 0.044), (fp_u1 - 0.25, -7.62, 0.046),
                         (fp_u1 - 0.34, -7.42, 0.042)]:
        mb_lounge.cyl(eu, ev, zf + 0.26, zf + 0.32, er, er * 0.72, 10, "Hillel_Emit_Ember")
    # 4 natural stacked cylindrical split firewood logs resting on the iron grate!
    mb_lounge.cyl(fp_u1 - 0.35, zf + 0.39, -7.94, -7.28, 0.062, 0.056, 12, "Hillel_Charred_Wood", axis='V')
    mb_lounge.cyl(fp_u1 - 0.21, zf + 0.38, -7.90, -7.30, 0.058, 0.054, 12, "Hillel_Cedar_Wood", axis='V')
    mb_lounge.cyl(fp_u1 - 0.28, zf + 0.48, -7.86, -7.34, 0.056, 0.052, 12, "Hillel_Cedar_Wood", axis='V')
    mb_lounge.cyl(fp_u1 - 0.30, zf + 0.56, -7.78, -7.42, 0.045, 0.042, 12, "Hillel_Charred_Wood", axis='V')
    # Brass fireplace tool stand beside hearth + decorative brass Menorah & framed art on floating oak mantel!
    mb_lounge.cyl(fp_u1 + 0.26, -6.58, zf + 0.24, zf + 0.27, 0.09, 0.08, 14, "Hillel_Brass")
    mb_lounge.cyl(fp_u1 + 0.26, -6.58, zf + 0.27, zf + 0.94, 0.012, 0.012, 10, "Hillel_Brass")
    mb_lounge.box(fp_u1 + 0.04, fp_u1 + 0.14, -7.84, -7.36, 1.582, 1.615, "Hillel_Brass")
    mb_lounge.cyl(fp_u1 + 0.09, -7.60, 1.615, 1.94, 0.014, 0.014, 10, "Hillel_Brass")
    mb_lounge.box(fp_u1 + 0.075, fp_u1 + 0.105, -7.82, -7.38, 1.82, 1.85, "Hillel_Brass")
    add_native_light(col, root, "Lgt_Fireplace_Glow", fp_u1 - 0.16, -7.60, zf + 0.58, energy=26.0, color=(1.0, 0.44, 0.12), ltype='POINT', size=0.16)

    # 2. Iconic Sculpted Mid-Century Burnt-Orange Sofas & Armchairs (beveled plump cushions + throw pillows!)
    mb_lounge.box(4.40, 8.80, -9.60, -5.40, zf + 0.008, zf + 0.018, "Hillel_Carpet_Blue")
    def add_sofa(mb, u0, u1, v0, v1, back_side='+u', mat_up="Hillel_Orange_Leather", n_cush=3):
        # Walnut base frame & 4 tapered cylindrical legs
        mb.box(u0 + 0.04, u1 - 0.04, v0 + 0.04, v1 - 0.04, zf + 0.16, zf + 0.24, "Hillel_Dark_Walnut")
        for lu in (u0 + 0.09, u1 - 0.09):
            for lv in (v0 + 0.09, v1 - 0.09):
                mb.cyl(lu, lv, zf, zf + 0.16, 0.022, 0.030, 10, "Hillel_Dark_Walnut")
        # Sculpted rounded arms, individual beveled seat & back cushions + accent throw pillows (clean 6 mm reveal gaps!)
        if back_side == '+u':
            mb.cushion_box(u0 + 0.01, u1 - 0.02, v0, v0 + 0.135, zf + 0.246, zf + 0.64, mat_up, bevel=0.04)
            mb.cushion_box(u0 + 0.01, u1 - 0.02, v1 - 0.135, v1, zf + 0.246, zf + 0.64, mat_up, bevel=0.04)
            mb.cushion_box(u1 - 0.155, u1, v0 + 0.145, v1 - 0.145, zf + 0.246, zf + 0.80, mat_up, bevel=0.035)
            cw = ((v1 - v0) - 0.29) / n_cush
            for k in range(n_cush):
                cv0 = v0 + 0.145 + k * cw + 0.008
                cv1 = cv0 + cw - 0.016
                mb.cushion_box(u0 + 0.02, u1 - 0.165, cv0, cv1, zf + 0.246, zf + 0.456, mat_up, bevel=0.038)
                mb.cushion_box(u1 - 0.295, u1 - 0.162, cv0, cv1, zf + 0.464, zf + 0.84, mat_up, bevel=0.040)
            if n_cush >= 2:
                mb.cushion_box(u1 - 0.425, u1 - 0.305, v0 + 0.16, v0 + 0.46, zf + 0.468, zf + 0.72, "Hillel_Pillow_Cream", bevel=0.042)
                mb.cushion_box(u1 - 0.425, u1 - 0.305, v1 - 0.46, v1 - 0.16, zf + 0.468, zf + 0.72, "Hillel_Pillow_Gold", bevel=0.042)
        elif back_side == '+v':
            mb.cushion_box(u0, u0 + 0.135, v0 + 0.01, v1 - 0.02, zf + 0.246, zf + 0.64, mat_up, bevel=0.04)
            mb.cushion_box(u1 - 0.135, u1, v0 + 0.01, v1 - 0.02, zf + 0.246, zf + 0.64, mat_up, bevel=0.04)
            mb.cushion_box(u0 + 0.145, u1 - 0.145, v1 - 0.155, v1, zf + 0.246, zf + 0.80, mat_up, bevel=0.035)
            cw = ((u1 - u0) - 0.29) / n_cush
            for k in range(n_cush):
                cu0 = u0 + 0.145 + k * cw + 0.008
                cu1 = cu0 + cw - 0.016
                mb.cushion_box(cu0, cu1, v0 + 0.02, v1 - 0.165, zf + 0.246, zf + 0.456, mat_up, bevel=0.038)
                mb.cushion_box(cu0, cu1, v1 - 0.295, v1 - 0.162, zf + 0.464, zf + 0.84, mat_up, bevel=0.040)
            if n_cush >= 2:
                mb.cushion_box(u0 + 0.16, u0 + 0.46, v1 - 0.425, v1 - 0.305, zf + 0.468, zf + 0.72, "Hillel_Pillow_Cream", bevel=0.042)
        elif back_side == '-v':
            mb.cushion_box(u0, u0 + 0.135, v0 + 0.02, v1 - 0.01, zf + 0.246, zf + 0.64, mat_up, bevel=0.04)
            mb.cushion_box(u1 - 0.135, u1, v0 + 0.02, v1 - 0.01, zf + 0.246, zf + 0.64, mat_up, bevel=0.04)
            mb.cushion_box(u0 + 0.145, u1 - 0.145, v0, v0 + 0.155, zf + 0.246, zf + 0.80, mat_up, bevel=0.035)
            cw = ((u1 - u0) - 0.29) / n_cush
            for k in range(n_cush):
                cu0 = u0 + 0.145 + k * cw + 0.008
                cu1 = cu0 + cw - 0.016
                mb.cushion_box(cu0, cu1, v0 + 0.165, v1 - 0.02, zf + 0.246, zf + 0.456, mat_up, bevel=0.038)
                mb.cushion_box(cu0, cu1, v0 + 0.162, v0 + 0.295, zf + 0.464, zf + 0.84, mat_up, bevel=0.040)

    add_sofa(mb_lounge, 7.35, 8.28, -8.80, -6.30, back_side='+u', mat_up="Hillel_Orange_Leather", n_cush=3)
    add_sofa(mb_lounge, 4.90, 7.10, -5.88, -4.95, back_side='+v', mat_up="Hillel_Orange_Leather", n_cush=2)
    add_sofa(mb_lounge, 5.05, 5.95, -9.85, -8.98, back_side='-v', mat_up="Hillel_Brown_Fabric", n_cush=1)
    add_sofa(mb_lounge, 6.18, 7.08, -9.85, -8.98, back_side='-v', mat_up="Hillel_Brown_Fabric", n_cush=1)
    # Low Walnut Mid-Century Coffee Table
    mb_lounge.cushion_box(5.35, 6.85, -8.10, -7.10, zf + 0.38, zf + 0.43, "Hillel_Dark_Walnut", bevel=0.012)
    for lu in (5.48, 6.72):
        for lv in (-7.98, -7.22):
            mb_lounge.cyl(lu, lv, zf, zf + 0.38, 0.018, 0.024, 10, "Hillel_Dark_Walnut")
    mb_lounge.box(5.85, 6.22, -7.75, -7.45, zf + 0.432, zf + 0.46, "Hillel_Book_Blue")
    mb_lounge.cyl(6.42, -7.52, zf + 0.432, zf + 0.51, 0.045, 0.042, 16, "Hillel_Porcelain")
    mb_lounge.cyl(8.05, -5.55, zf, zf + 0.04, 0.16, 0.15, 18, "Hillel_Brass")
    mb_lounge.cyl(8.05, -5.55, zf + 0.04, zf + 1.56, 0.016, 0.014, 12, "Hillel_Brass")
    mb_lounge.cyl(8.05, -5.55, zf + 1.44, zf + 1.72, 0.22, 0.15, 20, "Hillel_Emit_Warm")
    add_native_light(col, root, "Lgt_Lounge_FloorLamp", 8.05, -5.55, zf + 1.56, energy=24.0, color=(1.0, 0.88, 0.72), ltype='POINT', size=0.14)

    # 3. Southeast Corner Glass Study & Event Tables + Sculpted Contoured Chairs!
    for (tu, tv) in [(11.80, -8.20), (11.80, -4.60)]:
        mb_lounge.box(tu - 1.35, tu + 1.35, tv - 0.65, tv + 0.65, zf + 0.72, zf + 0.77, "Hillel_Golden_Oak")
        for lu in (tu - 1.20, tu + 1.20):
            for lv in (tv - 0.54, tv + 0.54):
                mb_lounge.cyl(lu, lv, zf, zf + 0.72, 0.024, 0.024, 10, "Hillel_Black_Metal")
        for pu in (tu - 0.85, tu, tu + 0.85):
            for side in (-1, 1):
                mb_lounge.sculpted_chair(pu, tv + side * 0.90, zf, facing=('-v' if side > 0 else '+v'),
                                         mat_up="Hillel_Brown_Fabric", mat_leg="Hillel_Black_Metal")

    # 4. Floor-to-Ceiling Open-Front Judaica Library Bookcases w/ Slim Varied Archival Volumes!
    mb_lounge.box(8.10, 11.45, 0.98, 1.02, zf, 2.55, "Hillel_Golden_Oak")
    mb_lounge.box(8.10, 11.45, 0.56, 0.98, 2.51, 2.55, "Hillel_Golden_Oak")
    mb_lounge.box(8.10, 11.45, 0.56, 0.98, zf, zf + 0.14, "Hillel_Golden_Oak")
    for du in (8.10, 9.20, 10.30, 11.40):
        mb_lounge.box(du, du + 0.05, 0.56, 0.98, zf + 0.14, 2.51, "Hillel_Golden_Oak")
    book_mats = ["Hillel_Book_Blue", "Hillel_Book_Red", "Hillel_Book_Green", "Hillel_Book_Tan", "Hillel_Navy_Velvet", "Hillel_Burgundy_Velvet"]
    for shelf_i in range(5):
        sz = zf + 0.14 + shelf_i * 0.44
        for bay_i, (su0, su1) in enumerate([(8.15, 9.20), (9.25, 10.30), (10.35, 11.40)]):
            if shelf_i > 0:
                mb_lounge.box(su0, su1, 0.56, 0.98, sz, sz + 0.032, "Hillel_Golden_Oak")
            cur_u = su0 + 0.03
            bi = 0
            while cur_u < su1 - 0.14:
                # Occasional breather gap or horizontal stack for natural library rhythm
                if (bi + shelf_i + bay_i) % 11 == 9:
                    cur_u += 0.09
                    bi += 1
                    continue
                bw = 0.022 + 0.014 * ((bi * 3 + shelf_i + bay_i) % 3)  # slim 2.2 - 5.0 cm spines!
                bh = 0.19 + 0.038 * ((bi * 5 + shelf_i * 2 + bay_i) % 5)
                bd = 0.18 + 0.025 * ((bi + shelf_i) % 3)
                mb_lounge.box(cur_u, cur_u + bw, 0.95 - bd, 0.95, sz + 0.034, sz + 0.034 + bh,
                              book_mats[(bi * 2 + shelf_i + bay_i) % len(book_mats)])
                cur_u += bw + 0.004
                bi += 1

    # 5. Perpetual Coffee, Tea, Cocoa & Bagel Bar (TECH-1: 8 mm shadow gap between oak carcass & walnut doors!)
    mb_lounge.box(2.00, 4.05, 0.40, 1.02, zf, zf + 0.88, "Hillel_Golden_Oak")
    for ci in range(4):
        cu0 = 2.06 + ci * 0.49
        mb_lounge.box(cu0, cu0 + 0.44, 0.36, 0.392, zf + 0.10, zf + 0.80, "Hillel_Dark_Walnut")
        mb_lounge.box(cu0 + 0.36, cu0 + 0.39, 0.335, 0.356, zf + 0.58, zf + 0.72, "Hillel_Brass")
    mb_lounge.box(1.96, 4.09, 0.34, 1.03, zf + 0.88, zf + 0.93, "Hillel_Counter_Quartz")
    # Commercial stainless coffee urn, hot-water urn, drip brewer w/ dark glass carafe, bagel platter & mugs!
    mb_lounge.cyl(2.36, 0.68, zf + 0.93, zf + 1.38, 0.13, 0.13, 20, "Hillel_Stainless")
    mb_lounge.cyl(2.36, 0.68, zf + 1.38, zf + 1.42, 0.135, 0.08, 20, "Hillel_Black_Metal")
    mb_lounge.cyl(2.74, 0.68, zf + 0.93, zf + 1.30, 0.11, 0.11, 20, "Hillel_Stainless")
    mb_lounge.box(2.96, 3.22, 0.62, 0.90, zf + 0.93, zf + 1.34, "Hillel_Black_Metal")  # Drip brewer
    mb_lounge.cyl(3.09, 0.58, zf + 0.94, zf + 1.12, 0.072, 0.055, 16, "Hillel_Dark_Walnut")  # Coffee carafe
    mb_lounge.box(3.34, 3.92, 0.46, 0.86, zf + 0.93, zf + 0.97, "Hillel_Porcelain")
    for (bu, bv) in [(3.44, 0.64), (3.62, 0.64), (3.80, 0.64), (3.53, 0.78), (3.71, 0.78)]:
        mb_lounge.cyl(bu, bv, zf + 0.972, zf + 1.02, 0.052, 0.046, 14, "Hillel_Challah")  # Bagels!
    for mu in (3.40, 3.54, 3.68, 3.82):
        mb_lounge.cyl(mu, 0.50, zf + 0.97, zf + 1.07, 0.036, 0.036, 14, "Hillel_Dairy_Blue")
    mb_lounge.box(2.05, 4.00, 0.66, 1.02, zf + 1.56, zf + 2.32, "Hillel_Golden_Oak")
    for ci in range(4):
        cu0 = 2.10 + ci * 0.47
        mb_lounge.box(cu0, cu0 + 0.42, 0.62, 0.652, zf + 1.60, zf + 2.28, "Hillel_Dark_Walnut")
        mb_lounge.box(cu0 + 0.34, cu0 + 0.37, 0.595, 0.616, zf + 1.68, zf + 1.82, "Hillel_Brass")

    # Pleated window drapes flanking SE corner windows
    for du in (5.22, 15.25):
        mb_lounge.box(du - 0.18, du + 0.18, VI_SE_S + 0.02, VI_SE_S + 0.14, zf + 0.04, 3.24, "Hillel_Drape_Linen")
    mb_lounge.box(UI_E - 0.14, UI_E - 0.02, -2.15, -1.85, zf + 0.04, 3.24, "Hillel_Drape_Linen")

    # Lounge & Library Ceiling Troffers (native architectural lighting!)
    for tu in (5.6, 9.8, 13.4):
        for tv in (-8.2, -3.2):
            add_ceiling_troffer(mb_fix, col, root, f"Lounge_{int(tu)}_{int(abs(tv))}", tu, tv, Z_L1_CLG, du=0.60, dv=1.18, energy=58.0)

    # -------------------------------------------------------------------------
    # C. NORTHWEST DUAL KOSHER KITCHEN (MEAT & DAIRY) + DRY-GOODS PANTRY
    # Detailed commercial 6-burner ranges w/ cast-iron grates, knobs, oven doors & exhaust hoods,
    # recessed stainless triple/double sinks w/ curved pre-rinse sprayers, reach-in fridges w/ louvers,
    # smooth 28-segment cookware w/ lids & handles!
    # -------------------------------------------------------------------------
    def add_commercial_range(mb, u0, u1, v0, v1, facing='+u'):
        # Stainless range carcass, legs, oven doors, handles, control panel w/ 6 knobs & 6 cast-iron burner grates!
        for lu in (u0 + 0.06, u1 - 0.06):
            for lv in (v0 + 0.06, v1 - 0.06):
                mb.cyl(lu, lv, zf, zf + 0.14, 0.025, 0.025, 10, "Hillel_Stainless")
        mb.box(u0, u1, v0, v1, zf + 0.14, zf + 0.88, "Hillel_Stainless")
        # Front oven doors, handles & 6 black rotary control knobs
        f_out = u1 if facing == '+u' else u0
        sgn = 1.0 if facing == '+u' else -1.0
        for (dv0, dv1) in [(v0 + 0.05, 0.5*(v0+v1) - 0.03), (0.5*(v0+v1) + 0.03, v1 - 0.05)]:
            mb.box(min(f_out + sgn*0.006, f_out + sgn*0.030), max(f_out + sgn*0.006, f_out + sgn*0.030),
                   dv0, dv1, zf + 0.20, zf + 0.68, "Hillel_Stainless")
            mb.box(min(f_out + sgn*0.045, f_out + sgn*0.065), max(f_out + sgn*0.045, f_out + sgn*0.065),
                   dv0 + 0.08, dv1 - 0.08, zf + 0.60, zf + 0.63, "Hillel_Black_Metal")
        for ki in range(6):
            kv = v0 + 0.14 + ki * ((v1 - v0) - 0.28) / 5.0
            mb.cyl(kv, zf + 0.78, min(f_out + sgn*0.005, f_out + sgn*0.045),
                   max(f_out + sgn*0.005, f_out + sgn*0.045), 0.026, 0.024, 12, "Hillel_Black_Metal", axis='U')
        # Dark cooktop pan + 6 cast-iron spider grates (2 cols x 3 rows, non-overlapping cross arms!)
        mb.box(u0 + 0.03, u1 - 0.03, v0 + 0.03, v1 - 0.03, zf + 0.88, zf + 0.905, "Hillel_Black_Metal")
        for bi in range(3):
            bv = v0 + 0.28 + bi * ((v1 - v0) - 0.56) / 2.0
            for bu in (u0 + 0.24, u1 - 0.24):
                mb.cyl(bu, bv, zf + 0.905, zf + 0.935, 0.125, 0.125, 16, "Hillel_Black_Metal")
                mb.box(bu - 0.14, bu + 0.14, bv - 0.015, bv + 0.015, zf + 0.936, zf + 0.954, "Hillel_Black_Metal")
                mb.box(bu - 0.015, bu + 0.015, bv - 0.14, bv - 0.016, zf + 0.936, zf + 0.954, "Hillel_Black_Metal")
                mb.box(bu - 0.015, bu + 0.015, bv + 0.016, bv + 0.14, zf + 0.936, zf + 0.954, "Hillel_Black_Metal")
        # High stainless backsplash riser + salamander warming shelf (strictly behind cooktop pan!)
        b_u0, b_u1 = (u0, u0 + 0.028) if facing == '+u' else (u1 - 0.028, u1)
        mb.box(b_u0, b_u1, v0, v1, zf + 0.88, zf + 1.54, "Hillel_Stainless")
        s_u0, s_u1 = (u0 + 0.030, u0 + 0.34) if facing == '+u' else (u1 - 0.34, u1 - 0.030)
        mb.box(s_u0, s_u1, v0, v1, zf + 1.48, zf + 1.52, "Hillel_Stainless")
        # Angled commercial stainless exhaust hood canopy + baffle grease filters + ceiling exhaust duct!
        h_u0, h_u1 = (u0, u1 + 0.16) if facing == '+u' else (u0 - 0.16, u1)
        mb.box(h_u0, h_u1, v0 - 0.10, v1 + 0.10, 2.18, 2.38, "Hillel_Stainless")
        mb.box(min(b_u0, b_u1), max(h_u0, h_u1) - (0.28 if facing == '+u' else 0.0),
               v0 - 0.06, v1 + 0.06, 2.38, 2.74, "Hillel_Stainless")
        mb.box(0.5*(u0+u1) - 0.22, 0.5*(u0+u1) + 0.22, 0.5*(v0+v1) - 0.32, 0.5*(v0+v1) + 0.32,
               2.74, Z_L1_CLG - 0.01, "Hillel_Galvanized")

    def add_commercial_sink(mb, u0, u1, v0, v1, n_basins, accent_mat, facing='+u'):
        # Recessed multi-basin commercial stainless sink w/ tall curved gooseneck pre-rinse sprayer!
        for lu in (u0 + 0.06, u1 - 0.06):
            for lv in (v0 + 0.06, v1 - 0.06):
                mb.cyl(lu, lv, zf, zf + 0.56, 0.024, 0.024, 10, "Hillel_Stainless")
        # Basin floor & outer rim walls creating REAL recessed sink basins!
        mb.box(u0, u1, v0, v1, zf + 0.56, zf + 0.60, "Hillel_Stainless")
        mb.box(u0, u0 + 0.06, v0, v1, zf + 0.60, zf + 0.90, "Hillel_Stainless")
        mb.box(u1 - 0.06, u1, v0, v1, zf + 0.60, zf + 0.90, "Hillel_Stainless")
        mb.box(u0 + 0.06, u1 - 0.06, v0, v0 + 0.06, zf + 0.60, zf + 0.90, "Hillel_Stainless")
        mb.box(u0 + 0.06, u1 - 0.06, v1 - 0.06, v1, zf + 0.60, zf + 0.90, "Hillel_Stainless")
        step_v = ((v1 - v0) - 0.12) / n_basins
        for k in range(n_basins):
            bv0 = v0 + 0.06 + k * step_v
            if k > 0:
                mb.box(u0 + 0.06, u1 - 0.06, bv0 - 0.025, bv0 + 0.025, zf + 0.60, zf + 0.88, "Hillel_Stainless")
            mb.cyl(0.5*(u0+u1), bv0 + 0.5*step_v, zf + 0.601, zf + 0.612, 0.045, 0.045, 14, "Hillel_Black_Metal")
        # Color-coded kosher front apron badge & backsplash riser + curved gooseneck pre-rinse sprayer
        f_out = u1 if facing == '+u' else u0
        sgn = 1.0 if facing == '+u' else -1.0
        b_u0, b_u1 = (u0, u0 + 0.04) if facing == '+u' else (u1 - 0.04, u1)
        mb.box(min(f_out + sgn*0.005, f_out + sgn*0.018), max(f_out + sgn*0.005, f_out + sgn*0.018),
               v0 + 0.15, v1 - 0.15, zf + 0.72, zf + 0.82, accent_mat)
        mb.box(b_u0, b_u1, v0, v1, zf + 0.90, zf + 1.12, "Hillel_Stainless")
        # Tall commercial gooseneck pre-rinse sprayer at center of sink
        fu = u0 + 0.08 if facing == '+u' else u1 - 0.08
        fv = 0.5 * (v0 + v1)
        mb.cyl(fu, fv, zf + 0.90, zf + 1.48, 0.016, 0.016, 12, "Hillel_Stainless")
        mb.box(min(fu, fu + sgn*0.28), max(fu, fu + sgn*0.28), fv - 0.016, fv + 0.016, zf + 1.46, zf + 1.50, "Hillel_Stainless")
        mb.cyl(fu + sgn*0.28, fv, zf + 1.24, zf + 1.48, 0.014, 0.032, 12, "Hillel_Black_Metal")

    # DAIRY ZONE (WEST WALL, BLUE-ACCENTED)
    mb_kit.box(UI_W + 0.03, UI_W + 0.83, 1.55, 3.30, zf, zf + 0.85, "Hillel_Stainless")
    mb_kit.box(UI_W + 0.03, UI_W + 0.85, 1.55, 3.30, zf + 0.85, zf + 0.91, "Hillel_Dairy_Blue")
    add_commercial_range(mb_kit, UI_W + 0.03, UI_W + 0.92, 3.50, 5.10, facing='+u')
    add_commercial_sink(mb_kit, UI_W + 0.03, UI_W + 0.84, 5.28, 6.90, 2, "Hillel_Dairy_Blue", facing='+u')
    mb_kit.box(UI_W + 0.03, UI_W + 0.44, 5.30, 6.88, zf + 1.62, zf + 1.66, "Hillel_Stainless")  # Upper wall shelf

    # MEAT ZONE (EAST WALL, RED-ACCENTED)
    add_commercial_range(mb_kit, -7.88, U_NENT_W - W_INT - 0.03, 2.95, 4.55, facing='-u')
    add_commercial_sink(mb_kit, -7.84, U_NENT_W - W_INT - 0.03, 4.78, 6.88, 3, "Hillel_Meat_Red", facing='-u')
    mb_kit.box(-7.42, U_NENT_W - W_INT - 0.03, 4.82, 6.82, zf + 1.62, zf + 1.66, "Hillel_Stainless")

    # Detailed Commercial Stainless Reach-In Refrigerators (Dairy Blue & Meat Red, split doors, gaskets & louvers!)
    for (fu0, fu1, accent) in [(-13.65, -12.30, "Hillel_Dairy_Blue"), (-9.85, -8.50, "Hillel_Meat_Red")]:
        um = 0.5 * (fu0 + fu1)
        # Casters/feet & main stainless cabinet
        for lu in (fu0 + 0.10, fu1 - 0.10):
            for lv in (6.36, 7.04):
                mb_kit.cyl(lu, lv, zf, zf + 0.12, 0.035, 0.035, 10, "Hillel_Black_Metal")
        mb_kit.box(fu0, fu1, 6.32, VI_NC_N - W_INT - 0.02, zf + 0.12, zf + 2.16, "Hillel_Stainless")
        # Split double stainless doors offset cleanly proud of gasket shadow line
        mb_kit.box(fu0 + 0.03, um - 0.02, 6.26, 6.312, zf + 0.16, zf + 1.76, "Hillel_Stainless")
        mb_kit.box(um + 0.02, fu1 - 0.03, 6.26, 6.312, zf + 0.16, zf + 1.76, "Hillel_Stainless")
        # Tubular chrome vertical handles
        mb_kit.cyl(um - 0.09, 6.22, zf + 0.72, zf + 1.44, 0.016, 0.016, 12, "Hillel_Black_Metal")
        mb_kit.cyl(um + 0.09, 6.22, zf + 0.72, zf + 1.44, 0.016, 0.016, 12, "Hillel_Black_Metal")
        # Top louvered compressor grille + color-coded kosher badge!
        mb_kit.box(fu0 + 0.06, fu1 - 0.06, 6.28, 6.312, zf + 1.82, zf + 2.10, "Hillel_Black_Metal")
        mb_kit.box(fu0 + 0.14, fu1 - 0.14, 6.265, 6.278, zf + 1.90, zf + 2.02, accent)

    # Central Stainless Kosher Prep Island + Smooth 28-Seg Cookware w/ Lids, Handles & Cutting Boards!
    mb_kit.box(-12.30, -9.50, 3.55, 4.75, zf + 0.86, zf + 0.92, "Hillel_Stainless")
    mb_kit.box(-12.24, -9.56, 3.60, 4.70, zf + 0.24, zf + 0.28, "Hillel_Stainless")
    for lu in (-12.20, -9.60):
        for lv in (3.64, 4.66):
            mb_kit.cyl(lu, lv, zf, zf + 0.86, 0.026, 0.026, 12, "Hillel_Stainless")
    # Smooth 28-segment commercial stainless stockpot w/ domed lid & knob + loop side handles!
    mb_kit.cyl(-11.55, 4.18, zf + 0.922, zf + 1.20, 0.155, 0.160, 28, "Hillel_Stainless")
    mb_kit.cyl(-11.55, 4.18, zf + 1.20,  zf + 1.24, 0.168, 0.08,  28, "Hillel_Stainless")
    mb_kit.cyl(-11.55, 4.18, zf + 1.24,  zf + 1.27, 0.025, 0.032, 14, "Hillel_Black_Metal")
    mb_kit.box(-11.76, -11.71, 4.13, 4.23, zf + 1.11, zf + 1.14, "Hillel_Black_Metal")
    mb_kit.box(-11.39, -11.34, 4.13, 4.23, zf + 1.11, zf + 1.14, "Hillel_Black_Metal")
    # Smooth 28-segment stainless mixing bowl + color-coded Dairy & Meat cutting boards!
    mb_kit.cyl(-10.85, 4.22, zf + 0.922, zf + 1.05, 0.095, 0.145, 28, "Hillel_Stainless")
    mb_kit.box(-10.45, -9.95, 3.82, 4.24, zf + 0.922, zf + 0.942, "Hillel_Dairy_Blue")
    mb_kit.box(-10.45, -9.95, 4.30, 4.62, zf + 0.922, zf + 0.942, "Hillel_Meat_Red")

    # NW Wing Dry-Goods & Catering Pantry Shelving Racks (v = 8.00 .. 13.10)
    for (ru0, ru1) in [(UI_W + 0.05, UI_W + 0.65), (UI_NW_E - 0.65, UI_NW_E - 0.05)]:
        for sz in (0.28, 0.82, 1.36, 1.90):
            mb_kit.box(ru0, ru1, 8.20, 12.90, zf + sz, zf + sz + 0.04, "Hillel_Stainless")
            mb_kit.box(ru0 + 0.06, ru1 - 0.06, 8.40, 12.60, zf + sz + 0.042, zf + sz + 0.34, "Hillel_Book_Tan")
        for pv in (8.24, 10.55, 12.86):
            mb_kit.cyl(0.5*(ru0+ru1), pv, zf, zf + 2.05, 0.022, 0.022, 8, "Hillel_Stainless")

    # Kitchen & Pantry Bright Neutral LED Troffers
    for (ku, kv) in [(-12.6, 3.2), (-9.2, 3.2), (-12.6, 5.6), (-9.2, 5.6)]:
        add_ceiling_troffer(mb_fix, col, root, f"Kit_{int(abs(ku))}_{int(kv)}", ku, kv, Z_L1_CLG, du=0.58, dv=1.16, energy=56.0, warm=False)
    add_ceiling_troffer(mb_fix, col, root, "Pantry_1", -11.2, 10.5, Z_NW_CLG, du=0.58, dv=1.16, energy=44.0, warm=False)

    # -------------------------------------------------------------------------
    # D. MAIN FOYER, CORRIDOR, OFFICES, JLF CONFERENCE ROOM & ADA RESTROOMS
    # -------------------------------------------------------------------------
    # 1. Entry Foyer Welcome Console & Brass Tree-of-Life Donor Plaque Wall!
    mb_off.box(-1.92, -1.86, -6.50, -3.50, 1.15, 2.45, "Hillel_Dark_Walnut")
    # Gold donor leaves / memorial bars on plaque wall
    for r in range(4):
        for c in range(5):
            mb_off.box(-1.86, -1.84, -6.25 + c * 0.56, -5.82 + c * 0.56, 1.32 + r * 0.27, 1.48 + r * 0.27, "Hillel_Brass")
    # Welcome console table on East foyer wall (v = -5.6..-3.8)
    mb_off.box(1.18, 1.78, -5.60, -3.90, zf + 0.78, zf + 0.84, "Hillel_Golden_Oak")
    for lu in (1.24, 1.72):
        for lv in (-5.52, -3.98):
            mb_off.box(lu - 0.025, lu + 0.025, lv - 0.025, lv + 0.025, zf, zf + 0.78, "Hillel_Golden_Oak")
    mb_off.cyl(1.48, -4.75, zf + 0.84, zf + 1.06, 0.09, 0.06, 12, "Hillel_Porcelain")
    add_recessed_downlight(mb_fix, col, root, "Foyer_1", -0.10, -5.80, Z_L1_CLG, r=0.11, energy=38.0)
    add_recessed_downlight(mb_fix, col, root, "Foyer_2", -0.10, -2.50, Z_L1_CLG, r=0.11, energy=38.0)

    # Corridor lighting
    for cu in (-5.5, -1.5, 2.5, 6.5, 10.5, 13.8):
        add_recessed_downlight(mb_fix, col, root, f"Corr_{int(cu+10)}", cu, 2.10, Z_L1_CLG, r=0.10, energy=34.0)

    # North Rear Parking Vestibule Bench & Coat Rack
    mb_off.box(-6.60, -6.12, 4.20, 6.40, zf + 0.42, zf + 0.48, "Hillel_Golden_Oak")
    mb_off.box(-6.56, -6.16, 4.30, 4.38, zf, zf + 0.42, "Hillel_Black_Metal")
    mb_off.box(-6.56, -6.16, 6.22, 6.30, zf, zf + 0.42, "Hillel_Black_Metal")
    add_recessed_downlight(mb_fix, col, root, "NorthVest_1", -5.65, 5.20, Z_L1_CLG, r=0.10, energy=32.0)

    # 2. ADA Men's & Women's Restrooms (carved recessed porcelain sink basins, curved gooseneck faucets,
    # cabinet doors w/ pulls, framed mirror + vanity sconce, floor-pilastered toilet stall + headrail + sculpted toilet!)
    def furnish_restroom(mb, u0, u1, v0, v1, prefix, z_floor, z_ceil):
        # Vanity cabinet carcass + toe-kick + recessed cabinet doors & brass pulls + quartz backsplash!
        vc_v0, vc_v1 = v0 + 0.35, v0 + 2.25
        mb.box(u1 - 0.56, u1 - 0.04, vc_v0 + 0.04, vc_v1 - 0.04, z_floor, z_floor + 0.12, "Hillel_Dark_Walnut")
        # Lower cabinet carcass strictly below recessed porcelain sink basins + perimeter upper apron (zero sink clip!)
        mb.box(u1 - 0.58, u1 - 0.04, vc_v0 + 0.02, vc_v1 - 0.02, z_floor + 0.12, z_floor + 0.64, "Hillel_Golden_Oak")
        mb.box(u1 - 0.58, u1 - 0.53, vc_v0 + 0.02, vc_v1 - 0.02, z_floor + 0.64, z_floor + 0.78, "Hillel_Golden_Oak")
        mb.box(u1 - 0.53, u1 - 0.04, vc_v0 + 0.02, vc_v0 + 0.06, z_floor + 0.64, z_floor + 0.78, "Hillel_Golden_Oak")
        mb.box(u1 - 0.53, u1 - 0.04, vc_v1 - 0.06, vc_v1 - 0.02, z_floor + 0.64, z_floor + 0.78, "Hillel_Golden_Oak")
        for di in range(4):
            dv0 = vc_v0 + 0.06 + di * 0.45
            mb.box(u1 - 0.612, u1 - 0.586, dv0, dv0 + 0.41, z_floor + 0.16, z_floor + 0.74, "Hillel_Dark_Walnut")
            mb.box(u1 - 0.630, u1 - 0.614, dv0 + 0.32, dv0 + 0.35, z_floor + 0.56, z_floor + 0.68, "Hillel_Brass")
        # Quartz countertop with REAL carved-out openings around twin recessed oval porcelain sink basins!
        s1_v, s2_v = v0 + 0.85, v0 + 1.75
        su_c = u1 - 0.32
        # Countertop perimeter pieces surrounding the 2 recessed basin holes (0.34 m u x 0.42 m v)
        mb.box(u1 - 0.63, u1 - 0.04, vc_v0, s1_v - 0.21, z_floor + 0.78, z_floor + 0.85, "Hillel_Counter_Quartz")
        mb.box(u1 - 0.63, u1 - 0.04, s1_v + 0.21, s2_v - 0.21, z_floor + 0.78, z_floor + 0.85, "Hillel_Counter_Quartz")
        mb.box(u1 - 0.63, u1 - 0.04, s2_v + 0.21, vc_v1, z_floor + 0.78, z_floor + 0.85, "Hillel_Counter_Quartz")
        for sv in (s1_v, s2_v):
            mb.box(u1 - 0.63, su_c - 0.17, sv - 0.21, sv + 0.21, z_floor + 0.78, z_floor + 0.85, "Hillel_Counter_Quartz")
            mb.box(su_c + 0.17, u1 - 0.04, sv - 0.21, sv + 0.21, z_floor + 0.78, z_floor + 0.85, "Hillel_Counter_Quartz")
            # Recessed concave porcelain basin bowl (walled cavity + bottom + chrome drain!)
            mb.box(su_c - 0.17, su_c + 0.17, sv - 0.21, sv + 0.21, z_floor + 0.66, z_floor + 0.70, "Hillel_Porcelain")
            mb.box(su_c - 0.17, su_c - 0.14, sv - 0.21, sv + 0.21, z_floor + 0.70, z_floor + 0.855, "Hillel_Porcelain")
            mb.box(su_c + 0.14, su_c + 0.17, sv - 0.21, sv + 0.21, z_floor + 0.70, z_floor + 0.855, "Hillel_Porcelain")
            mb.box(su_c - 0.14, su_c + 0.14, sv - 0.21, sv - 0.18, z_floor + 0.70, z_floor + 0.855, "Hillel_Porcelain")
            mb.box(su_c - 0.14, su_c + 0.14, sv + 0.18, sv + 0.21, z_floor + 0.70, z_floor + 0.855, "Hillel_Porcelain")
            mb.cyl(su_c, sv, z_floor + 0.701, z_floor + 0.712, 0.028, 0.028, 16, "Hillel_Stainless")  # Chrome drain
            # Curved gooseneck chrome faucet + hot/cold handles + soap dispenser!
            mb.cyl(u1 - 0.10, sv, z_floor + 0.85, z_floor + 1.03, 0.016, 0.014, 14, "Hillel_Stainless")
            mb.box(u1 - 0.24, u1 - 0.10, sv - 0.013, sv + 0.013, z_floor + 1.01, z_floor + 1.04, "Hillel_Stainless")
            mb.cyl(u1 - 0.24, sv, z_floor + 0.96, z_floor + 1.02, 0.012, 0.014, 12, "Hillel_Stainless")
            mb.cyl(u1 - 0.10, sv - 0.08, z_floor + 0.85, z_floor + 0.91, 0.014, 0.012, 10, "Hillel_Stainless")
            mb.cyl(u1 - 0.10, sv + 0.08, z_floor + 0.85, z_floor + 0.91, 0.014, 0.012, 10, "Hillel_Stainless")
            mb.cyl(u1 - 0.12, sv + 0.24, z_floor + 0.85, z_floor + 0.96, 0.032, 0.028, 12, "Hillel_Dairy_Blue")
        # Quartz backsplash + bronze-framed mirror + warm linear vanity sconce bar above mirror!
        mb.box(u1 - 0.07, u1 - 0.04, vc_v0, vc_v1, z_floor + 0.85, z_floor + 0.97, "Hillel_Counter_Quartz")
        mb.box(u1 - 0.075, u1 - 0.055, vc_v0 + 0.06, vc_v1 - 0.06, z_floor + 1.12, z_floor + 1.98, "Hillel_Bronze_Trim")
        mb.box(u1 - 0.082, u1 - 0.076, vc_v0 + 0.10, vc_v1 - 0.10, z_floor + 1.16, z_floor + 1.94, "Hillel_Mirror_Chrome")
        mb.box(u1 - 0.13, u1 - 0.05, vc_v0 + 0.30, vc_v1 - 0.30, z_floor + 2.04, z_floor + 2.11, "Hillel_Emit_Warm")

        # Floor-pilastered ADA Toilet Stall + stainless overhead headrail + hinged door + sculpted porcelain toilet!
        st_u, st_v = u0 + 1.44, v1 - 1.56
        # Full-height floor-anchored pilasters + continuous stainless headrail
        mb.box(u0 + 0.06, u0 + 0.16, st_v - 0.03, st_v + 0.03, z_floor, z_floor + 2.08, "Hillel_Plaster_Cool")
        mb.box(st_u - 0.08, st_u + 0.04, st_v - 0.03, st_v + 0.03, z_floor, z_floor + 2.08, "Hillel_Plaster_Cool")
        mb.box(st_u - 0.03, st_u + 0.03, v1 - 0.14, v1 - 0.06, z_floor, z_floor + 2.08, "Hillel_Plaster_Cool")
        mb.box(u0 + 0.04, u1 - 0.04, st_v - 0.03, st_v + 0.03, z_floor + 2.08, z_floor + 2.13, "Hillel_Stainless")
        # Raised stall side panel & hinged door w/ chrome latch
        mb.box(st_u - 0.025, st_u + 0.025, st_v + 0.04, v1 - 0.14, z_floor + 0.28, z_floor + 1.98, "Hillel_Plaster_Cool")
        mb.box(u0 + 0.20, st_u - 0.10, st_v - 0.02, st_v + 0.02, z_floor + 0.28, z_floor + 1.98, "Hillel_Plaster_Cool")
        mb.box(st_u - 0.18, st_u - 0.12, st_v - 0.04, st_v + 0.04, z_floor + 1.02, z_floor + 1.07, "Hillel_Stainless")
        # Multi-part sculpted porcelain toilet (pedestal + contoured bowl + seat ring + tank + chrome flush lever + ADA grab bar)
        tu = u0 + 0.72
        mb.cyl(tu, v1 - 0.48, z_floor, z_floor + 0.34, 0.11, 0.14, 18, "Hillel_Porcelain")
        mb.cyl(tu, v1 - 0.52, z_floor + 0.34, z_floor + 0.43, 0.16, 0.21, 22, "Hillel_Porcelain")
        mb.cyl(tu, v1 - 0.52, z_floor + 0.43, z_floor + 0.46, 0.215, 0.215, 22, "Hillel_Sign_White")
        mb.box(tu - 0.22, tu + 0.22, v1 - 0.30, v1 - 0.08, z_floor + 0.40, z_floor + 0.84, "Hillel_Porcelain")
        mb.box(tu - 0.235, tu + 0.235, v1 - 0.315, v1 - 0.065, z_floor + 0.84, z_floor + 0.88, "Hillel_Porcelain")
        mb.box(tu - 0.27, tu - 0.22, v1 - 0.26, v1 - 0.23, z_floor + 0.76, z_floor + 0.785, "Hillel_Stainless")
        mb.box(u0 + 0.06, u0 + 0.10, v1 - 1.10, v1 - 0.20, z_floor + 0.84, z_floor + 0.88, "Hillel_Stainless")  # ADA grab bar
        add_ceiling_troffer(mb_fix, col, root, f"RR_{prefix}", 0.5*(u0+u1), 0.5*(v0+v1), z_ceil, du=0.56, dv=0.56, energy=42.0, warm=False)

    furnish_restroom(mb_off, U_STAIR_E + 0.08, U_RR_MID - 0.08, V_CORR_N + W_INT, VI_NC_N, "L1_Mens", zf, Z_L1_CLG)
    furnish_restroom(mb_off, U_RR_MID  + 0.08, U_RR_E   - 0.08, V_CORR_N + W_INT, VI_NC_N, "L1_Womens", zf, Z_L1_CLG)

    # 3. Executive Director Office & Rabbi Office (contoured sculpted guest & executive chairs + open bookcases!)
    def furnish_office(mb, u0, u1, v0, v1, prefix):
        uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        mb.box(uc - 0.85, uc + 0.85, vc + 0.20, vc + 1.00, zf + 0.72, zf + 0.77, "Hillel_Dark_Walnut")
        mb.box(uc - 0.82, uc - 0.36, vc + 0.24, vc + 0.96, zf, zf + 0.72, "Hillel_Dark_Walnut")
        mb.box(uc + 0.36, uc + 0.82, vc + 0.24, vc + 0.96, zf, zf + 0.72, "Hillel_Dark_Walnut")
        mb.box(uc - 0.28, uc + 0.28, vc + 0.68, vc + 0.72, zf + 0.86, zf + 1.22, "Hillel_TV_Screen")
        mb.box(uc - 0.08, uc + 0.08, vc + 0.64, vc + 0.76, zf + 0.77, zf + 0.86, "Hillel_Black_Metal")
        # Sculpted executive desk chair + 2 sculpted guest chairs
        mb.sculpted_chair(uc, vc + 1.38, zf, facing='-v', mat_up="Hillel_Black_Metal", mat_leg="Hillel_Black_Metal")
        for gu in (uc - 0.48, uc + 0.48):
            mb.sculpted_chair(gu, vc - 0.36, zf, facing='+v', mat_up="Hillel_Brown_Fabric", mat_leg="Hillel_Dark_Walnut")
        # Open bookcase along West wall
        mb.box(u0 + 0.04, u0 + 0.40, v0 + 0.50, v1 - 0.50, zf, zf + 2.10, "Hillel_Golden_Oak")
        add_ceiling_troffer(mb_fix, col, root, f"Off_{prefix}", uc, vc, Z_L1_CLG, du=0.60, dv=1.18, energy=48.0)

    furnish_office(mb_off, U_RR_E + 0.08, U_OFF_MID - 0.08, V_CORR_N + W_INT, VI_NC_N, "Director")
    furnish_office(mb_off, U_OFF_MID + 0.08, U_CONF_W - 0.08, V_CORR_N + W_INT, VI_NE_N, "Rabbi")

    # 4. JLF Seminar / Student Board Conference Room (INT-1: table shifted strictly clear of open doorway!)
    # Door opens north at u=13.20..14.30 up to v=4.18 -> conference table starts cleanly at v=4.68!
    mb_off.cushion_box(13.15, 14.65, 4.68, 6.20, zf + 0.72, zf + 0.77, "Hillel_Dark_Walnut", bevel=0.012)
    mb_off.box(13.55, 14.25, 5.05, 5.85, zf, zf + 0.72, "Hillel_Black_Metal")
    # 4 sculpted conference chairs tucked neatly along West & East sides + 1 at North head
    for cv in (5.05, 5.80):
        mb_off.sculpted_chair(12.82, cv, zf, facing='+u', mat_up="Hillel_Brown_Fabric", mat_leg="Hillel_Black_Metal")
        mb_off.sculpted_chair(14.98, cv, zf, facing='-u', mat_up="Hillel_Brown_Fabric", mat_leg="Hillel_Black_Metal")
    # Framed Wall Whiteboard + marker tray on West wall
    mb_off.box(U_CONF_W + 0.09, U_CONF_W + 0.115, 4.30, 6.10, zf + 1.05, zf + 2.15, "Hillel_Bronze_Trim")
    mb_off.box(U_CONF_W + 0.115, U_CONF_W + 0.130, 4.34, 6.06, zf + 1.09, zf + 2.11, "Hillel_Whiteboard")
    mb_off.box(U_CONF_W + 0.130, U_CONF_W + 0.185, 4.34, 6.06, zf + 1.05, zf + 1.08, "Hillel_Bronze_Trim")
    add_ceiling_troffer(mb_fix, col, root, "Conf_JLF", 13.88, 5.20, Z_L1_CLG, du=0.60, dv=1.18, energy=52.0)

    for mb in (mb_sanct, mb_lounge, mb_kit, mb_off, mb_fix):
        mb.finalize()


# =============================================================================
# 9. INTERIOR STAIRWELL & COMPLETE WALKABLE LOWER LEVEL (BASEMENT)
# =============================================================================
def build_stairwell_and_lower_level(col, root):
    mb_stair = MeshBuilder("Hillel_Interior_Stairwell", col, root)
    mb_bsm   = MeshBuilder("Hillel_Lower_Level_Architecture", col, root)
    mb_bfurn = MeshBuilder("Hillel_Lower_Level_Furnishing", col, root)
    mb_bfix  = MeshBuilder("Hillel_Lower_Level_Lighting", col, root)

    # --- A. FULL WALKABLE U-SHAPED ARCHITECTURAL STAIRWELL (Z_B_FLR=-2.88 -> Z_L1_FLR=+0.22, rise 3.10 m) ---
    # Occupies u in [U_STAIR_W+0.08 .. U_STAIR_E-0.08] (-4.42..-0.68), v in [V_CORR_N+W_INT .. VI_NC_N] (3.16..7.31)
    # West flight (u = -4.38..-2.62): descends NORTH from L1 (Z=+0.22) at v=3.80 to Mid-Landing (Z=-1.33) at v=6.20 (9 risers)
    # Mid-Landing (u = -4.38..-0.72, v = 6.20..7.28, Z = -1.33)
    # East flight (u = -2.48..-0.72): descends SOUTH from Mid-Landing (Z=-1.33) at v=6.20 to Lower Level (Z=-2.88) at v=3.80 (9 risers)
    n_steps = 9
    rise_half = (Z_L1_FLR - Z_B_FLR) / 2.0  # 1.55 m
    rz = rise_half / n_steps                # 0.1722 m
    run_len = 2.40
    tread = run_len / n_steps               # 0.2667 m

    # Upper short entry landing at L1 top of west flight (v = 3.16..3.80)
    mb_stair.box(-4.40, -2.60, 3.16, 3.80, Z_L1_FLR - 0.18, Z_L1_FLR, "Hillel_Terrazzo")
    # West flight descending North (i=0..8) with dark anti-slip stair nosings!
    for i in range(n_steps):
        z_top = Z_L1_FLR - (i + 1) * rz
        v0 = 3.80 + i * tread
        v1 = v0 + tread
        mb_stair.box(-4.38, -2.62, v0, v1, z_top - 0.20, z_top, "Hillel_Terrazzo")
        mb_stair.box(-4.38, -2.62, v1 - 0.04, v1, z_top, z_top + 0.008, "Hillel_Black_Metal")
    # Mid-Landing at North end (Z = -1.33)
    z_mid = Z_L1_FLR - rise_half
    mb_stair.box(-4.40, -0.70, 6.20, VI_NC_N - 0.02, z_mid - 0.20, z_mid, "Hillel_Terrazzo")
    # East flight descending South (i=0..n_steps-2; final riser lands cleanly on basement terrazzo slab!)
    for i in range(n_steps - 1):
        z_top = z_mid - (i + 1) * rz
        v1 = 6.20 - i * tread
        v0 = v1 - tread
        mb_stair.box(-2.48, -0.72, v0, v1, z_top - 0.20, z_top, "Hillel_Terrazzo")
        mb_stair.box(-2.48, -0.72, v0, v0 + 0.04, z_top, z_top + 0.008, "Hillel_Black_Metal")

    # Central Stair Guardrail / Balustrade + SMOOTH CONTINUOUS SLOPED GOLDEN-OAK HANDRAILS!
    for i in range(n_steps + 1):
        v_p = 3.80 + i * tread
        zw = Z_L1_FLR - i * rz
        ze = z_mid - (n_steps - i) * rz
        mb_stair.box(-2.64, -2.59, v_p - 0.02, v_p + 0.02, zw, zw + 0.94, "Hillel_Black_Metal")
        mb_stair.box(-2.51, -2.46, v_p - 0.02, v_p + 0.02, ze, ze + 0.94, "Hillel_Black_Metal")
    # Continuous sloped oak handrail prisms along West flight (3.80->6.20) & East flight (6.20->3.80)!
    mb_stair.tri_prism_u(-2.67, -2.56, [
        (3.76, Z_L1_FLR + 0.94), (6.24, z_mid + 0.94),
        (6.24, z_mid + 1.00),    (3.76, Z_L1_FLR + 1.00)
    ], "Hillel_Golden_Oak")
    mb_stair.tri_prism_u(-2.54, -2.43, [
        (3.76, Z_B_FLR + 0.94), (6.24, z_mid + 0.94),
        (6.24, z_mid + 1.00),   (3.76, Z_B_FLR + 1.00)
    ], "Hillel_Golden_Oak")
    # Wall-mounted sloped oak handrails along outer West & East stair walls (cleanly clear of treads & landings!)
    mb_stair.tri_prism_u(-4.36, -4.29, [
        (3.76, Z_L1_FLR + 0.90), (6.24, z_mid + 0.90),
        (6.24, z_mid + 0.96),    (3.76, Z_L1_FLR + 0.96)
    ], "Hillel_Golden_Oak")
    mb_stair.tri_prism_u(-0.81, -0.74, [
        (3.76, Z_B_FLR + 0.90), (6.24, z_mid + 0.90),
        (6.24, z_mid + 0.96),   (3.76, Z_B_FLR + 0.96)
    ], "Hillel_Golden_Oak")
    # L1 guardrail along east top edge (protecting open well above east flight!)
    mb_stair.box(-2.58, -0.70, 3.18, 3.24, Z_L1_FLR + 0.94, Z_L1_FLR + 1.00, "Hillel_Golden_Oak")
    for bu in (-2.50, -2.10, -1.70, -1.30, -0.90):
        mb_stair.box(bu - 0.02, bu + 0.02, 3.19, 3.23, Z_L1_FLR, Z_L1_FLR + 0.94, "Hillel_Black_Metal")
    # Stairwell native lighting (ceiling pendant + mid-landing sconce)
    add_ceiling_troffer(mb_bfix, col, root, "Stair_Top", -2.55, 5.20, Z_L1_CLG, du=0.58, dv=1.18, energy=56.0)
    mb_bfix.box(-2.70, -2.40, VI_NC_N - 0.14, VI_NC_N - 0.02, z_mid + 1.55, z_mid + 1.75, "Hillel_Emit_Warm")
    add_native_light(col, root, "Lgt_Stair_Mid", -2.55, VI_NC_N - 0.25, z_mid + 1.65, energy=32.0, ltype='POINT', size=0.14)

    # --- B. LOWER LEVEL STRUCTURAL ENCLOSURE (INT-1: Stairwell walls extend up to Z_GRADE=0.00 -> ZERO sky gap!) ---
    zb = Z_B_FLR
    zc = Z_B_CLG
    # Perimeter concrete foundation walls (below grade, completely enclosing lower level)
    mb_bsm.box(UB_W - W_BSM, UB_W, VB_S - W_BSM, VB_N + W_BSM, zb - 0.24, zc, "Hillel_Concrete_Bsm",
               face_mats={'+u': "Hillel_Plaster_Cool"})
    mb_bsm.box(UB_E, UB_E + W_BSM, VB_S - W_BSM, VB_N + W_BSM, zb - 0.24, zc, "Hillel_Concrete_Bsm",
               face_mats={'-u': "Hillel_Plaster_Cool"})
    mb_bsm.box(UB_W, UB_E, VB_S - W_BSM, VB_S, zb - 0.24, zc, "Hillel_Concrete_Bsm",
               face_mats={'+v': "Hillel_Plaster_Cool"})
    # North basement wall steps out cleanly around the stairwell back wall to VI_NC_N!
    # Stairwell shaft concrete walls run cleanly up to Z_GRADE = 0.00 (abutting L1 limestone wall at Z=0.00 -> 100% SEALED!)
    mb_bsm.box(UB_W, U_STAIR_W - W_BSM, VB_N, VB_N + W_BSM, zb - 0.24, zc, "Hillel_Concrete_Bsm",
               face_mats={'-v': "Hillel_Plaster_Cool"})
    mb_bsm.box(U_STAIR_W - W_BSM, U_STAIR_W, VB_N, VI_NC_N + W_BSM, zb - 0.24, zc, "Hillel_Concrete_Bsm",
               face_mats={'+u': "Hillel_Interior_Plaster"})
    mb_bsm.box(U_STAIR_E, U_STAIR_E + W_BSM, VB_N, VI_NC_N + W_BSM, zb - 0.24, zc, "Hillel_Concrete_Bsm",
               face_mats={'-u': "Hillel_Interior_Plaster"})
    mb_bsm.box(U_STAIR_W, U_STAIR_E, VI_NC_N, VI_NC_N + W_BSM, zb - 0.24, Z_GRADE, "Hillel_Concrete_Bsm",
               face_mats={'-v': "Hillel_Interior_Plaster"})
    mb_bsm.box(U_STAIR_E + W_BSM, UB_E, VB_N, VB_N + W_BSM, zb - 0.24, zc, "Hillel_Concrete_Bsm",
               face_mats={'-v': "Hillel_Plaster_Cool"})
    # Inner stairwell shaft side-wall plaster closure strictly inside stairwell opening (zero L1 slab overlap!)
    mb_bsm.box(U_STAIR_W + 0.008, U_STAIR_W + 0.068, V_CORR_N + W_INT, VI_NC_N - 0.004, zc, Z_L1_FLR - 0.006, "Hillel_Interior_Plaster")
    mb_bsm.box(U_STAIR_E - 0.068, U_STAIR_E - 0.008, V_CORR_N + W_INT, VI_NC_N - 0.004, zc, Z_L1_FLR - 0.006, "Hillel_Interior_Plaster")

    # Lower Level Floor Slabs (non-overlapping per room finish!)
    def bslab(u0, u1, v0, v1, top_mat):
        mb_bsm.box(u0, u1, v0, v1, zb - 0.24, zb, "Hillel_Concrete_Bsm", face_mats={'+z': top_mat})

    bslab(UB_W, -1.20, VB_S, V_CORR_S, "Hillel_Carpet_Warm")        # Rec & Movie Lounge
    bslab(-1.20, 7.20, VB_S, V_CORR_S, "Hillel_Oak_Floor")          # Music / Choir Rehearsal Room
    bslab( 7.20, UB_E, VB_S, V_CORR_S, "Hillel_Vinyl_Tile")         # Kosher Bulk & Passover Vault
    bslab(-4.50, UB_E, V_CORR_S, V_CORR_N, "Hillel_Terrazzo")       # Lower Corridor
    bslab(U_STAIR_W, U_STAIR_E, V_CORR_N, VI_NC_N, "Hillel_Terrazzo")  # Stair Bottom Well
    bslab(U_STAIR_E, U_RR_E, V_CORR_N, VB_N, "Hillel_Restroom_Tile")   # Lower Restrooms
    bslab(UB_W, U_STAIR_W, V_CORR_S, VB_N, "Hillel_Concrete_Bsm")   # West Mechanical Room
    bslab(U_RR_E, UB_E, V_CORR_N, VB_N, "Hillel_Concrete_Bsm")      # East Boiler / HVAC Room

    # Lower Level Partitions (all punched for walkable doorways!)
    # South corridor wall (v = V_CORR_S - W_INT .. V_CORR_S)
    build_punched_wall_u(mb_bsm, UB_W, UB_E, V_CORR_S - W_INT, V_CORR_S, zb, zc,
                         [(-3.60, -2.00, zb, zb + 2.20),
                          ( 1.80,  3.10, zb, zb + 2.20),
                          ( 9.40, 10.70, zb, zb + 2.20)],
                         "Hillel_Interior_Plaster", "Hillel_Interior_Plaster")
    # North corridor wall (v = V_CORR_N .. V_CORR_N + W_INT): Stairwell East flight exit (-2.55..-0.75) OPEN!
    build_punched_wall_u(mb_bsm, U_STAIR_W, UB_E, V_CORR_N, V_CORR_N + W_INT, zb, zc,
                         [(-2.55, -0.75, zb, zb + 2.35),
                          ( 0.15,  1.15, zb, zb + 2.18),
                          ( 2.75,  3.75, zb, zb + 2.18),
                          ( 6.60,  7.80, zb, zb + 2.18)],
                         "Hillel_Interior_Plaster", "Hillel_Interior_Plaster")
    # Cross dividers (West Utility/Archives wall punched with walkable doorway from Lower Corridor!)
    mb_bsm.box(-1.28, -1.12, VB_S, V_CORR_S - W_INT, zb, zc, "Hillel_Interior_Plaster")
    mb_bsm.box( 7.12,  7.28, VB_S, V_CORR_S - W_INT, zb, zc, "Hillel_Interior_Plaster")
    build_punched_wall_v(mb_bsm, V_CORR_S, VB_N, U_STAIR_W - W_INT, U_STAIR_W, zb, zc,
                         [(1.50, 2.65, zb, zb + 2.18)],
                         "Hillel_Interior_Plaster", "Hillel_Interior_Plaster")
    add_interior_door(mb_bsm, 'V', U_STAIR_W - W_INT/2, 1.50, 2.65, zb, open_dir=-1)
    mb_bsm.box(U_STAIR_E - W_INT/2, U_STAIR_E + W_INT/2, V_CORR_N + W_INT, VB_N, zb, zc, "Hillel_Interior_Plaster")
    mb_bsm.box(U_RR_MID  - W_INT/2, U_RR_MID  + W_INT/2, V_CORR_N + W_INT, VB_N, zb, zc, "Hillel_Restroom_Tile")
    mb_bsm.box(U_RR_E    - W_INT/2, U_RR_E    + W_INT/2, V_CORR_N + W_INT, VB_N, zb, zc, "Hillel_Interior_Plaster")
    # Doors into lower rooms
    for (d0, d1) in [(1.80, 3.10), (9.40, 10.70)]:
        add_interior_door(mb_bsm, 'U', V_CORR_S - W_INT/2, d0, d1, zb, open_dir=-1)
    for (d0, d1) in [(0.15, 1.15), (2.75, 3.75), (6.60, 7.80)]:
        add_interior_door(mb_bsm, 'U', V_CORR_N + W_INT/2, d0, d1, zb, open_dir=1)

    # --- C. LOWER LEVEL FURNISHING (INT-4 & INT-5: Sculpted seating, detailed ping-pong/piano/laundry/archives/boilers!) ---
    # 1. Student Rec & Movie Lounge ("The Hillel Den", u = -14.3..-1.28, v = -9.5..+1.04)
    mb_bfurn.box(-13.20, -9.40, -6.90, -2.60, zb + 0.006, zb + 0.016, "Hillel_Carpet_Blue")
    mb_bfurn.box(UB_W + 0.04, UB_W + 0.56, -6.20, -3.20, zb, zb + 0.58, "Hillel_Dark_Walnut")
    mb_bfurn.box(UB_W + 0.04, UB_W + 0.12, -5.75, -3.65, zb + 0.88, zb + 2.02, "Hillel_TV_Screen")
    # Sculpted L-shaped Burnt-Orange Sectional Sofa w/ walnut plinth, individual beveled cushions & throw pillows (clean 6 mm gaps!)
    mb_bfurn.box(-10.76, -9.94, -6.36, -3.04, zb, zb + 0.136, "Hillel_Dark_Walnut")
    mb_bfurn.box(-12.56, -10.82, -3.86, -3.04, zb, zb + 0.136, "Hillel_Dark_Walnut")
    mb_bfurn.cushion_box(-10.11, -9.90, -6.40, -3.00, zb + 0.144, zb + 0.84, "Hillel_Orange_Leather", bevel=0.04)
    mb_bfurn.cushion_box(-12.60, -10.13, -3.21, -3.00, zb + 0.144, zb + 0.84, "Hillel_Orange_Leather", bevel=0.04)
    mb_bfurn.cushion_box(-10.80, -10.13, -6.42, -6.26, zb + 0.144, zb + 0.62, "Hillel_Orange_Leather", bevel=0.04)
    for k in range(3):
        cv0 = -6.24 + k * 1.00
        mb_bfurn.cushion_box(-10.80, -10.13, cv0, cv0 + 0.98, zb + 0.144, zb + 0.436, "Hillel_Orange_Leather", bevel=0.04)
        mb_bfurn.cushion_box(-10.28, -10.13, cv0 + 0.02, cv0 + 0.96, zb + 0.444, zb + 0.82, "Hillel_Orange_Leather", bevel=0.04)
    for k in range(2):
        cu0 = -12.58 + k * 0.88
        mb_bfurn.cushion_box(cu0, cu0 + 0.86, -3.90, -3.23, zb + 0.144, zb + 0.436, "Hillel_Orange_Leather", bevel=0.04)
        mb_bfurn.cushion_box(cu0 + 0.02, cu0 + 0.84, -3.38, -3.23, zb + 0.444, zb + 0.82, "Hillel_Orange_Leather", bevel=0.04)
    mb_bfurn.cushion_box(-10.44, -10.30, -6.10, -5.78, zb + 0.448, zb + 0.72, "Hillel_Pillow_Cream", bevel=0.04)
    mb_bfurn.cushion_box(-10.44, -10.30, -3.65, -3.35, zb + 0.448, zb + 0.72, "Hillel_Pillow_Gold", bevel=0.04)
    # Coffee table grounded on 4 tapered walnut legs
    mb_bfurn.cushion_box(-12.30, -11.20, -5.60, -4.40, zb + 0.36, zb + 0.42, "Hillel_Golden_Oak", bevel=0.012)
    for lu in (-12.22, -11.28):
        for lv in (-5.52, -4.48):
            mb_bfurn.cyl(lu, lv, zb, zb + 0.36, 0.018, 0.024, 10, "Hillel_Dark_Walnut")
    # Regulation Ping-Pong Table w/ white boundary lines, black net posts, slatted mesh net, paddles & ball!
    mb_bfurn.box(-6.80, -4.06, -5.60, -4.08, zb + 0.74, zb + 0.78, "Hillel_Blue_Table")
    # White regulation border & center lines (strictly disjoint — 7 mm clear for zero SAT coplanar!)
    mb_bfurn.box(-6.78, -4.08, -5.58, -5.55, zb + 0.7805, zb + 0.7875, "Hillel_Sign_White")
    mb_bfurn.box(-6.78, -4.08, -4.13, -4.10, zb + 0.7805, zb + 0.7875, "Hillel_Sign_White")
    mb_bfurn.box(-6.745, -4.115, -4.85, -4.83, zb + 0.7805, zb + 0.7875, "Hillel_Sign_White")
    mb_bfurn.box(-6.78, -6.75, -5.545, -4.135, zb + 0.7805, zb + 0.7875, "Hillel_Sign_White")
    mb_bfurn.box(-4.11, -4.08, -5.545, -4.135, zb + 0.7805, zb + 0.7875, "Hillel_Sign_White")
    # Net clamp posts + open grid mesh net + top white tape
    mb_bfurn.box(-5.45, -5.41, -5.68, -5.62, zb + 0.76, zb + 0.96, "Hillel_Black_Metal")
    mb_bfurn.box(-5.45, -5.41, -4.06, -4.00, zb + 0.76, zb + 0.96, "Hillel_Black_Metal")
    mb_bfurn.box(-5.44, -5.42, -5.62, -4.06, zb + 0.935, zb + 0.958, "Hillel_Sign_White")
    for nz in (0.81, 0.85, 0.89):
        mb_bfurn.box(-5.435, -5.425, -5.62, -4.06, zb + nz, zb + nz + 0.008, "Hillel_Black_Metal")
    for ni in range(14):
        nv = -5.56 + ni * 0.11
        mb_bfurn.box(-5.435, -5.425, nv, nv + 0.008, zb + 0.79, zb + 0.935, "Hillel_Black_Metal")
    # Two red/black ping-pong paddles & white ball resting on the table
    for (pu, pv, pmat) in [(-6.35, -4.60, "Hillel_Meat_Red"), (-4.50, -5.05, "Hillel_Black_Metal")]:
        mb_bfurn.cyl(pu, pv, zb + 0.786, zb + 0.802, 0.085, 0.085, 16, pmat)
        mb_bfurn.box(pu - 0.17, pu - 0.08, pv - 0.018, pv + 0.018, zb + 0.786, zb + 0.802, "Hillel_Golden_Oak")
    mb_bfurn.cyl(-5.90, -4.95, zb + 0.786, zb + 0.822, 0.020, 0.020, 12, "Hillel_Sign_White")
    for lu in (-6.50, -4.36):
        for lv in (-5.42, -4.26):
            mb_bfurn.box(lu - 0.025, lu + 0.025, lv - 0.025, lv + 0.025, zb, zb + 0.74, "Hillel_Black_Metal")
    # Study Carrel Desks + Sculpted Contoured Chairs along South wall!
    for du in (-12.5, -10.4, -8.3):
        mb_bfurn.box(du - 0.70, du + 0.70, VB_S + 0.05, VB_S + 0.76, zb + 0.72, zb + 0.76, "Hillel_Golden_Oak")
        mb_bfurn.box(du - 0.74, du - 0.70, VB_S + 0.05, VB_S + 0.76, zb, zb + 1.24, "Hillel_Golden_Oak")
        mb_bfurn.box(du + 0.70, du + 0.74, VB_S + 0.05, VB_S + 0.76, zb, zb + 1.24, "Hillel_Golden_Oak")
        mb_bfurn.sculpted_chair(du, VB_S + 1.12, zb, facing='-v', mat_up="Hillel_Brown_Fabric", mat_leg="Hillel_Black_Metal")

    # 2. Music / Choir & Student Board Rehearsal Room (Detailed Piano w/ Keys & Pedals + Sculpted Chairs + Music Stands!)
    mb_bfurn.box(-1.08, -0.46, -5.80, -4.20, zb, zb + 1.28, "Hillel_Dark_Walnut")
    mb_bfurn.box(-0.46, -0.22, -5.74, -4.26, zb + 0.68, zb + 0.74, "Hillel_Dark_Walnut")  # Keybed
    mb_bfurn.box(-0.45, -0.24, -5.68, -4.32, zb + 0.74, zb + 0.79, "Hillel_Sign_White")   # White piano keys
    # Individual alternating black piano keys!
    for ki in range(22):
        if ki % 7 in (2, 6):
            continue
        kv = -5.62 + ki * 0.058
        mb_bfurn.box(-0.45, -0.34, kv, kv + 0.026, zb + 0.79, zb + 0.818, "Hillel_Black_Metal")
    # Music desk w/ white sheet music & 3 brass pedals at base!
    mb_bfurn.box(-0.45, -0.40, -5.30, -4.70, zb + 0.92, zb + 1.18, "Hillel_Sign_White")
    for pv in (-5.12, -5.00, -4.88):
        mb_bfurn.box(-0.46, -0.34, pv - 0.018, pv + 0.018, zb + 0.05, zb + 0.08, "Hillel_Brass")
    # Padded 4-legged piano bench
    mb_bfurn.box(0.05, 0.48, -5.45, -4.55, zb + 0.44, zb + 0.49, "Hillel_Dark_Walnut")
    mb_bfurn.cushion_box(0.06, 0.47, -5.44, -4.56, zb + 0.49, zb + 0.54, "Hillel_Black_Metal", bevel=0.018)
    for lu in (0.09, 0.44):
        for lv in (-5.41, -4.59):
            mb_bfurn.cyl(lu, lv, zb, zb + 0.44, 0.018, 0.022, 10, "Hillel_Dark_Walnut")
    for su in range(18):
        xu = -0.40 + su * 0.40
        mb_bfurn.box(xu, xu + 0.14, VB_S + 0.02, VB_S + 0.07, zb + 0.40, zc - 0.25, "Hillel_Golden_Oak")
    # Sculpted 4-legged rehearsal chairs + slender black sheet-music stands!
    for (cu, cv, cf) in [(2.2, -6.2, '-u'), (3.4, -6.8, '+v'), (4.6, -6.2, '-u'),
                         (2.2, -3.8, '-u'), (3.4, -3.2, '-v'), (4.6, -3.8, '-u')]:
        mb_bfurn.sculpted_chair(cu, cv, zb, facing=cf, mat_up="Hillel_Brown_Fabric", mat_leg="Hillel_Black_Metal")
    for (mu, mv) in [(1.55, -6.0), (1.55, -4.0), (3.40, -5.8), (3.40, -4.2)]:
        mb_bfurn.cyl(mu, mv, zb, zb + 0.04, 0.14, 0.06, 12, "Hillel_Black_Metal")
        mb_bfurn.cyl(mu, mv, zb + 0.04, zb + 1.05, 0.012, 0.012, 10, "Hillel_Black_Metal")
        mb_bfurn.box(mu - 0.02, mu + 0.02, mv - 0.22, mv + 0.22, zb + 0.98, zb + 1.24, "Hillel_Black_Metal")
        mb_bfurn.box(mu + 0.022, mu + 0.032, mv - 0.18, mv + 0.18, zb + 1.02, zb + 1.22, "Hillel_Sign_White")

    # 3. Kosher Bulk Pantry & Passover Dishware Vault (Varied Labeled Totes w/ Lids + Stainless Stockpots!)
    rack_specs = [(7.40, 8.10, "Hillel_Dairy_Blue"),
                  (10.60, 11.40, "Hillel_Passover_Gold"),
                  (14.30, 15.02, "Hillel_Meat_Red")]
    for ri, (ru0, ru1, cmat) in enumerate(rack_specs):
        for pv in (-8.78, -6.88, -5.00, -3.12, -1.22):
            mb_bfurn.box(ru0 + 0.01, ru0 + 0.05, pv - 0.02, pv + 0.02, zb, zb + 2.30, "Hillel_Stainless")
            mb_bfurn.box(ru1 - 0.05, ru1 - 0.01, pv - 0.02, pv + 0.02, zb, zb + 2.30, "Hillel_Stainless")
        for si, sz in enumerate((0.28, 0.86, 1.44, 2.02)):
            mb_bfurn.box(ru0 + 0.05, ru1 - 0.05, -8.80, -1.20, zb + sz, zb + sz + 0.04, "Hillel_Stainless")
            for ki, kv in enumerate((-8.55, -7.50, -6.45, -5.40, -4.35, -3.30, -2.25)):
                if (si + ki + ri) % 4 == 0:
                    # Smooth commercial stainless catering stockpot w/ lid & handle on shelf!
                    pc_u = 0.5 * (ru0 + ru1)
                    mb_bfurn.cyl(pc_u, kv + 0.42, zb + sz + 0.042, zb + sz + 0.32, 0.22, 0.23, 36, "Hillel_Stainless")
                    mb_bfurn.cyl(pc_u, kv + 0.42, zb + sz + 0.32, zb + sz + 0.35, 0.235, 0.20, 36, "Hillel_Stainless")
                    mb_bfurn.box(pc_u - 0.04, pc_u + 0.04, kv + 0.405, kv + 0.435, zb + sz + 0.35, zb + sz + 0.38, "Hillel_Stainless")
                else:
                    # Labeled kosher storage tote w/ dark snapping lid & white front label card!
                    th = 0.28 + 0.06 * ((si + ki) % 2)
                    mb_bfurn.box(ru0 + 0.08, ru1 - 0.08, kv, kv + 0.84, zb + sz + 0.042, zb + sz + 0.042 + th, cmat)
                    mb_bfurn.box(ru0 + 0.06, ru1 - 0.06, kv - 0.01, kv + 0.85, zb + sz + 0.042 + th, zb + sz + 0.075 + th, "Hillel_Black_Metal")
                    # White kosher label plaque facing center aisle
                    lu_lbl = (ru1 - 0.078, ru1 - 0.068) if ri == 0 else (ru0 + 0.068, ru0 + 0.078)
                    mb_bfurn.box(lu_lbl[0], lu_lbl[1], kv + 0.24, kv + 0.60, zb + sz + 0.14, zb + sz + 0.26, "Hillel_Sign_White")

    # 3b. West Basement Hillel Archives & Laundry Room (Front-loading glass-drum Washer/Dryer + 4-Drawer Filing Cabinets!)
    # Two distinct commercial Front-Loading Washer & Dryer units w/ circular chrome/glass porthole doors!
    for (lv0, lv1) in [(4.20, 5.05), (5.20, 6.05)]:
        vc_m = 0.5 * (lv0 + lv1)
        mb_bfurn.box(-14.22, -13.34, lv0, lv1, zb, zb + 0.94, "Hillel_Sign_White")
        # Top angled dark control console strip w/ dial knob
        mb_bfurn.box(-13.338, -13.315, lv0 + 0.04, lv1 - 0.04, zb + 0.78, zb + 0.91, "Hillel_Black_Metal")
        mb_bfurn.cyl(vc_m, zb + 0.845, -13.314, -13.285, 0.032, 0.028, 14, "Hillel_Stainless", axis='U')
        # Circular chrome door ring + dark circular glass drum porthole!
        mb_bfurn.cyl(vc_m, zb + 0.44, -13.338, -13.300, 0.26, 0.26, 24, "Hillel_Stainless", axis='U')
        mb_bfurn.cyl(vc_m, zb + 0.44, -13.299, -13.290, 0.20, 0.20, 24, "Hillel_TV_Screen", axis='U')
    # Laundry utility sink w/ gooseneck faucet
    mb_bfurn.box(-14.20, -13.42, 2.10, 3.60, zb, zb + 0.86, "Hillel_Stainless")
    mb_bfurn.cyl(-14.08, 2.85, zb + 0.86, zb + 1.24, 0.016, 0.016, 12, "Hillel_Stainless")
    mb_bfurn.box(-14.08, -13.84, 2.835, 2.865, zb + 1.22, zb + 1.25, "Hillel_Stainless")
    # 4 Detailed 4-Drawer Steel Archival Filing Cabinets (recessed drawer fronts, chrome label frames & pulls!)
    for fu in (-11.8, -10.6, -9.4, -8.2):
        mb_bfurn.box(fu - 0.44, fu + 0.44, 5.86, 6.62, zb, zb + 1.44, "Hillel_Galvanized")
        for di in range(4):
            dz0 = zb + 0.06 + di * 0.335
            mb_bfurn.box(fu - 0.40, fu + 0.40, 5.835, 5.856, dz0, dz0 + 0.30, "Hillel_Stainless")
            mb_bfurn.box(fu - 0.09, fu + 0.09, 5.812, 5.832, dz0 + 0.14, dz0 + 0.175, "Hillel_Black_Metal")
            mb_bfurn.box(fu - 0.08, fu + 0.08, 5.822, 5.833, dz0 + 0.21, dz0 + 0.27, "Hillel_Sign_White")
    # Student project worktable + folded table linens + 2 sculpted chairs
    mb_bfurn.box(-10.80, -8.20, 2.60, 3.80, zb + 0.74, zb + 0.79, "Hillel_Golden_Oak")
    mb_bfurn.box(-10.20, -9.40, 2.95, 3.45, zb + 0.792, zb + 0.92, "Hillel_Tablecloth")
    for lu in (-10.70, -8.30):
        for lv in (2.70, 3.70):
            mb_bfurn.cyl(lu, lv, zb, zb + 0.74, 0.022, 0.022, 10, "Hillel_Black_Metal")
    mb_bfurn.sculpted_chair(-9.50, 2.25, zb, facing='+v', mat_up="Hillel_Brown_Fabric", mat_leg="Hillel_Black_Metal")
    add_ceiling_troffer(mb_bfix, col, root, "Bsm_Arch1", -11.4, 3.8, zc, du=0.58, dv=1.16, energy=52.0, warm=False)
    add_ceiling_troffer(mb_bfix, col, root, "Bsm_Arch2",  -7.4, 3.8, zc, du=0.58, dv=1.16, energy=52.0, warm=False)

    # 4. Lower Level Men's & Women's Restrooms (stacked under L1 plumbing!)
    for (u0, u1, lbl) in [(U_STAIR_E + 0.08, U_RR_MID - 0.08, "Bsm_Mens"),
                          (U_RR_MID  + 0.08, U_RR_E   - 0.08, "Bsm_Womens")]:
        mb_bfurn.box(u1 - 0.58, u1 - 0.04, V_CORR_N + 0.50, V_CORR_N + 2.00, zb + 0.78, zb + 0.85, "Hillel_Counter_Quartz")
        mb_bfurn.box(u1 - 0.56, u1 - 0.04, V_CORR_N + 0.52, V_CORR_N + 1.98, zb + 0.14, zb + 0.78, "Hillel_Golden_Oak")
        mb_bfurn.box(u1 - 0.06, u1 - 0.03, V_CORR_N + 0.55, V_CORR_N + 1.95, zb + 1.12, zb + 1.92, "Hillel_Mirror_Chrome")
        mb_bfurn.cyl(u0 + 0.65, VB_N - 0.52, zb, zb + 0.42, 0.16, 0.21, 18, "Hillel_Porcelain")
        mb_bfurn.box(u0 + 0.43, u0 + 0.87, VB_N - 0.30, VB_N - 0.08, zb + 0.40, zb + 0.84, "Hillel_Porcelain")
        add_ceiling_troffer(mb_bfix, col, root, lbl, 0.5*(u0+u1), 0.5*(V_CORR_N + VB_N), zc, du=0.54, dv=0.54, energy=36.0, warm=False)

    # 5. Bright Detailed Mechanical & Boiler Room (Twin Boilers w/ Burner Doors, Gauges, Copper/Red/Blue Piping, Louvered AHU & Switchgear!)
    for bu0 in (6.40, 8.20):
        # Concrete equipment pad + teal boiler casing
        mb_bfurn.box(bu0 - 0.08, bu0 + 1.28, 4.52, 6.28, zb, zb + 0.12, "Hillel_Concrete")
        mb_bfurn.box(bu0, bu0 + 1.20, 4.60, 6.20, zb + 0.12, zb + 1.78, "Hillel_Boiler_Teal")
        # Front black burner access door, pressure gauge dial & shutoff wheel
        mb_bfurn.box(bu0 + 0.22, bu0 + 0.98, 4.56, 4.594, zb + 0.32, zb + 1.12, "Hillel_Black_Metal")
        mb_bfurn.cyl(bu0 + 0.60, zb + 1.46, 4.55, 4.594, 0.10, 0.10, 16, "Hillel_Sign_White", axis='V')
        mb_bfurn.cyl(bu0 + 0.60, zb + 1.46, 4.542, 4.55, 0.015, 0.015, 10, "Hillel_Meat_Red", axis='V')
        # Supply/return vertical copper & red/blue insulated hydronic riser pipes + galvanized exhaust flue!
        mb_bfurn.cyl(bu0 + 0.35, 5.20, zb + 1.78, zc - 0.04, 0.045, 0.045, 20, "Hillel_Meat_Red")
        mb_bfurn.cyl(bu0 + 0.85, 5.20, zb + 1.78, zc - 0.04, 0.045, 0.045, 20, "Hillel_Dairy_Blue")
        mb_bfurn.cyl(bu0 + 0.60, 5.75, zb + 1.78, zc - 0.04, 0.14,  0.14,  24, "Hillel_Galvanized")
    # Overhead copper/insulated main header manifold pipes
    mb_bfurn.cyl(5.20, zc - 0.34, 6.30, 14.30, 0.042, 0.042, 20, "Hillel_Pipe_Copper", axis='U')
    mb_bfurn.cyl(5.45, zc - 0.34, 6.30, 14.30, 0.042, 0.042, 20, "Hillel_Dairy_Blue", axis='U')
    # Central Galvanized HVAC Air Handler w/ recessed dark intake louvers & bolted access hatches!
    mb_bfurn.box(10.40, 13.50, 4.50, 6.20, zb + 0.12, zb + 1.92, "Hillel_Galvanized")
    mb_bfurn.box(10.32, 13.58, 4.42, 6.28, zb, zb + 0.12, "Hillel_Concrete")
    for lz in (0.45, 0.65, 0.85, 1.05, 1.25):
        mb_bfurn.box(10.65, 11.75, 4.46, 4.494, zb + lz, zb + lz + 0.08, "Hillel_Black_Metal")
    mb_bfurn.box(12.10, 13.20, 4.46, 4.494, zb + 0.35, zb + 1.65, "Hillel_Stainless")  # Service access door
    mb_bfurn.box(12.20, 12.26, 4.43, 4.458, zb + 0.90, zb + 1.15, "Hillel_Black_Metal")
    # Commercial Stainless Hot Water Tank + copper pipes
    mb_bfurn.cyl(14.35, 5.45, zb, zb + 1.88, 0.42, 0.42, 32, "Hillel_Stainless")
    mb_bfurn.cyl(14.35, 5.45, zb + 1.88, zc - 0.04, 0.06, 0.06, 20, "Hillel_Pipe_Copper")
    # Overhead sheet-metal supply trunk duct + Electrical Breaker Switchgear Panel w/ yellow warning plate!
    mb_bfurn.box(6.40, 13.60, 5.55, 6.15, zc - 0.46, zc - 0.06, "Hillel_Galvanized")
    mb_bfurn.box(4.78, 5.05, 4.20, 6.10, zb + 0.55, zb + 2.15, "Hillel_Galvanized")
    mb_bfurn.box(5.054, 5.072, 4.40, 5.90, zb + 0.72, zb + 1.98, "Hillel_Black_Metal")
    mb_bfurn.box(5.074, 5.084, 5.00, 5.30, zb + 1.48, zb + 1.66, "Hillel_Passover_Gold")  # High-voltage warning label

    # Lower Level Native Architectural Lighting (2 bright troffers in Mechanical Room too!)
    for (lu, lv, nm, w) in [
        (-11.4, -4.6, "Bsm_Movie", True), (-5.4, -4.8, "Bsm_PingPong", True),
        (-9.6, -7.8, "Bsm_Study", True),  (-4.6, -7.8, "Bsm_RecS", True),
        ( 1.6, -4.8, "Bsm_Music1", True), ( 5.0, -4.8, "Bsm_Music2", True),
        ( 9.5, -4.8, "Bsm_Vault1", False),(12.8, -4.8, "Bsm_Vault2", False),
        ( 0.5,  2.1, "Bsm_Corr1", False), ( 6.5,  2.1, "Bsm_Corr2", False),
        (11.8,  2.1, "Bsm_Corr3", False), ( 7.4,  4.0, "Bsm_Mech1", False),
        (12.2,  4.0, "Bsm_Mech2", False),
    ]:
        add_ceiling_troffer(mb_bfix, col, root, nm, lu, lv, zc, du=0.58, dv=1.16, energy=56.0, warm=w)

    for mb in (mb_stair, mb_bsm, mb_bfurn, mb_bfix):
        mb.finalize()


# =============================================================================
# 10. MAIN ENTRYPOINT — BUILD & SAVE PORTABLE .BLEND
# =============================================================================
def main():
    sc, col, root = reset_scene()
    build_materials()
    build_exterior(col, root)
    build_level1_architecture(col, root)
    build_level1_interiors(col, root)
    build_stairwell_and_lower_level(col, root)

    # Ensure zero external images, zero cameras, zero stray objects outside Asset collection
    assert len(bpy.data.cameras) == 0
    assert len(bpy.data.libraries) == 0
    assert len([i for i in bpy.data.images if i.filepath]) == 0

    out_abs = os.path.abspath(ASSET_REL)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out_abs)

    # Quick build summary
    meshes = [o for o in col.objects if o.type == 'MESH']
    lights = [o for o in col.objects if o.type == 'LIGHT']
    verts = sum(len(o.data.vertices) for o in meshes)
    faces = sum(len(o.data.polygons) for o in meshes)
    xs, ys, zs = [], [], []
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
    print(f"SAVED {ASSET_REL} | objs={len(col.objects)} (meshes={len(meshes)}, lights={len(lights)}) | "
          f"verts={verts} faces={faces} | "
          f"X=[{min(xs):.3f}, {max(xs):.3f}] Y=[{min(ys):.3f}, {max(ys):.3f}] Z=[{min(zs):.3f}, {max(zs):.3f}]")


if __name__ == "__main__":
    main()
