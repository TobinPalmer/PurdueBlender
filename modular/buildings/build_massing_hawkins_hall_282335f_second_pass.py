"""
George A. Hawkins Hall (HAWK) — Second-Pass Architectural Exterior & Walkable Multi-Level Interior Builder
Building ID: massing_hawkins_hall_282335f  (Rank 67, GIS FID 83, 430 W. Wood Street, est. 1968)
Collection:  Asset_massing_hawkins_hall_282335f
Scene:       Building_massing_hawkins_hall_282335f

Verified against:
  - Purdue BuildingShapes GIS FID 83 (63-vertex footprint, 140 ft = 42.672 m height)
  - IndianaMap Current & 2018 Leaf-Off Orthophotos (indianamap_hawkins_ortho.png)
  - Official Purdue University Residences Exterior Hero & 12 Street-Level Views (all 4 facades,
    all 4 corners, iconic mid-century curved concrete porte-cochere canopy & flared piers,
    SE stairwell exit canopy, wide corner brick shear walls, slender vertical pilasters,
    10-story West Wing + 13-story East Wing + Central Elevator Core w/ rooftop antenna rack)
  - Official Purdue OEP Building Emergency Plan (4 central elevators, 3 stairwells: 2 East / 1 West,
    4 ground exits, 8 ground-floor resident rooms, office 155A, common areas)
  - 4 Official Dimensioned Hawkins Hall Room Photos (HAWK_double_desk.jpg, HAWK_double_bed.jpg,
    HAWK_single.jpg, HAWK_single_desk.jpg) — exact 140" room width, continuous wall-to-wall
    mid-century walnut U-desk, louvered under-window HVAC fan-coil, 47" adjustable walnut bookcases,
    walnut beds w/ folding cream vinyl bolster headboards, 3-drawer dressers, 12x12 cream VCT floor.

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
    --background --threads 2 \
    --python modular/buildings/build_massing_hawkins_hall_282335f_second_pass.py < /dev/null
"""
import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

# ---------------------------------------------------------------------------
# 0. EXACT CAMPUS COORDINATE FRAME (GIS FID 83)
# ---------------------------------------------------------------------------
BUILDING_ID = "massing_hawkins_hall_282335f"
OUT_BLEND = os.path.abspath(f"modular/buildings/{BUILDING_ID}.blend")
COLL_NAME = f"Asset_{BUILDING_ID}"
SCENE_NAME = f"Building_{BUILDING_ID}"

CX = 175.40
CY = -500.00
THETA = math.radians(0.50)
UX, UY = math.cos(THETA), math.sin(THETA)
VX, VY = -UY, UX

def to_world(u, v, z):
    return (CX + u * UX + v * VX, CY + u * UY + v * VY, z)

def to_world_vec(u, v, z):
    return Vector(to_world(u, v, z))

# Floor elevations (m) — Ground F1=4.10m, Residential F2..F13 @ 2.90m each!
#   F1 (Ground):  0.00 -> 4.10  (belt course 4.02..4.30)
#   F2..F10 (9):  4.10 -> 30.20 (West Wing belt 30.20..30.42, attic louvers 30.42..32.85, coping 32.85..33.05)
#   F11..F13 (3): 30.20 -> 38.90 (East Wing belt 38.90..39.12, attic louvers 39.12..42.50, coping 42.50..42.72)
FL_Z = [0.00] + [4.10 + (f - 1) * 2.90 for f in range(1, 14)]  # FL_Z[0]=0.0, FL_Z[1]=4.10, ..., FL_Z[12]=36.00 (Floor 13!), FL_Z[13]=38.90
T_EXT = 0.40
T_INT = 0.14

# Exact GIS FID 83 curved Y-shaped porte-cochere canopy polygon in local (u, v)
CANOPY_POLY = [
    (3.056, -8.772), (3.052, -14.292), (2.187, -17.050), (1.378, -17.544),
    (3.801, -22.284), (4.798, -26.677), (4.953, -31.681), (4.854, -32.511),
    (0.375, -31.900), (0.025, -31.848), (-1.416, -31.619), (-1.413, -31.021),
    (-1.432, -29.985), (-1.525, -28.640), (-1.701, -27.147), (-1.875, -26.347),
    (-2.052, -25.543), (-2.493, -24.283), (-2.933, -23.022), (-4.005, -20.980),
    (-4.626, -20.111), (-6.250, -18.420), (-7.779, -17.264), (-9.053, -16.440),
    (-10.471, -15.723), (-11.985, -15.204), (-13.356, -14.882), (-14.899, -14.707),
    (-16.912, -14.745), (-17.543, -10.205), (-13.175, -10.199), (-9.216, -10.448),
    (-5.678, -11.952), (-4.025, -12.801), (-2.773, -12.397), (-2.802, -8.779),
]

# ---------------------------------------------------------------------------
# 1. PACKED INTERNAL SIGNAGE TEXTURE GENERATOR (100% PORTABLE, 0 EXTERNAL FILES)
# ---------------------------------------------------------------------------
FONT_5X7 = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'C': ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'G': ["01111", "10000", "10000", "10111", "10001", "10001", "01111"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'I': ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    'J': ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'Q': ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    'V': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    'W': ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    'X': ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    'Z': ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    '0': ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
    '1': ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    '2': ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    '3': ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    '4': ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    '5': ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    '6': ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    '7': ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    '8': ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    '9': ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    '&': ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    '-': ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    '.': ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ':': ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    '/': ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    ' ': ["00000"] * 7,
}

def make_sign_image(name, width, height, bg_rgb, lines, border_rgb=None, accent_bar=None):
    img = bpy.data.images.new(name=name, width=width, height=height, alpha=True)
    bg = (bg_rgb[0] / 255.0, bg_rgb[1] / 255.0, bg_rgb[2] / 255.0, 1.0)
    buf = list(bg) * (width * height)

    def put_rect(x0, y0, x1, y1, rgb):
        r, g, b = rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0
        for yy in range(max(0, y0), min(height, y1)):
            row = (height - 1 - yy) * width * 4
            for xx in range(max(0, x0), min(width, x1)):
                idx = row + xx * 4
                buf[idx] = r; buf[idx + 1] = g; buf[idx + 2] = b; buf[idx + 3] = 1.0

    if border_rgb is not None:
        bw = 6
        put_rect(0, 0, width, bw, border_rgb)
        put_rect(0, height - bw, width, height, border_rgb)
        put_rect(0, 0, bw, height, border_rgb)
        put_rect(width - bw, 0, width, height, border_rgb)
    if accent_bar is not None:
        put_rect(18, accent_bar[0], width - 18, accent_bar[1], accent_bar[2])

    for text, y_top, scale, rgb, align in lines:
        txt = text.upper()
        tw = len(txt) * 6 * scale - scale
        x_start = (width - tw) // 2 if align == 'center' else 24
        for ci, ch in enumerate(txt):
            glyph = FONT_5X7.get(ch, FONT_5X7[' '])
            gx = x_start + ci * 6 * scale
            for r_i, row_s in enumerate(glyph):
                for c_i, bit in enumerate(row_s):
                    if bit == '1':
                        put_rect(gx + c_i * scale, y_top + r_i * scale,
                                 gx + (c_i + 1) * scale, y_top + (r_i + 1) * scale, rgb)

    img.pixels.foreach_set(buf)
    img.pack()
    return img

# ---------------------------------------------------------------------------
# 2. 100% PORTABLE PROCEDURAL PBR MATERIALS
# ---------------------------------------------------------------------------
MATS = {}

def build_materials():
    def new_mat(name):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return m, nt, bsdf, out

    def quick_pbr(key, name, color, rough=0.65, metal=0.0, noise_scale=0.0, bump_str=0.0, coat=0.0):
        m, nt, bsdf, _ = new_mat(name)
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if coat > 0.0 and "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat
        if noise_scale > 0.0 and bump_str > 0.0:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = noise_scale
            ns.inputs["Detail"].default_value = 6.0
            ns.inputs["Roughness"].default_value = 0.65
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump_str
            bmp.inputs["Distance"].default_value = 0.015
            nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        MATS[key] = m

    # 1. TRUE 4-FACE TRIPLANAR PURDUE MID-CENTURY RED-ORANGE RUNNING-BOND BRICK
    # Calibrated across ALL 4 elevations (N/S/E/W) for crisp variegated terracotta brickwork w/ ZERO moire!
    m, nt, bsdf, _ = new_mat("HAWK_Brick_Purdue")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, -THETA)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(mp.outputs["Vector"], sep_p.inputs["Vector"])

    geom = nt.nodes.new("ShaderNodeNewGeometry")
    vec_rot = nt.nodes.new("ShaderNodeVectorRotate")
    vec_rot.rotation_type = 'Z_AXIS'
    vec_rot.inputs["Angle"].default_value = -THETA
    nt.links.new(geom.outputs["Normal"], vec_rot.inputs["Vector"])
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vec_rot.outputs["Vector"], sep_n.inputs["Vector"])
    abs_nx = nt.nodes.new("ShaderNodeMath"); abs_nx.operation = 'ABSOLUTE'
    nt.links.new(sep_n.outputs["X"], abs_nx.inputs[0])
    w_x = nt.nodes.new("ShaderNodeMapRange")
    w_x.inputs["From Min"].default_value = 0.40; w_x.inputs["From Max"].default_value = 0.60
    nt.links.new(abs_nx.outputs["Value"], w_x.inputs["Value"])

    comb_uz = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep_p.outputs["X"], comb_uz.inputs["X"])
    nt.links.new(sep_p.outputs["Z"], comb_uz.inputs["Y"])
    comb_vz = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep_p.outputs["Y"], comb_vz.inputs["X"])
    nt.links.new(sep_p.outputs["Z"], comb_vz.inputs["Y"])

    def make_brick_node(vec_out):
        brk = nt.nodes.new("ShaderNodeTexBrick")
        brk.offset = 0.5
        brk.inputs["Scale"].default_value = 1.0
        brk.inputs["Mortar Size"].default_value = 0.008
        brk.inputs["Mortar Smooth"].default_value = 0.34
        brk.inputs["Bias"].default_value = -0.14
        brk.inputs["Brick Width"].default_value = 0.28
        brk.inputs["Row Height"].default_value = 0.095
        # Deep rich warm Purdue red-orange terracotta brick + warm recessed shadow mortar (zero sunlit pink washout!)
        brk.inputs["Color1"].default_value = (0.22, 0.050, 0.023, 1.0)
        brk.inputs["Color2"].default_value = (0.105, 0.024, 0.013, 1.0)
        brk.inputs["Mortar"].default_value = (0.165, 0.140, 0.118, 1.0)
        nt.links.new(vec_out, brk.inputs["Vector"])
        return brk

    brk_uz = make_brick_node(comb_uz.outputs["Vector"])
    brk_vz = make_brick_node(comb_vz.outputs["Vector"])
    mix_bc = nt.nodes.new("ShaderNodeMix"); mix_bc.data_type = 'RGBA'
    nt.links.new(w_x.outputs["Result"], mix_bc.inputs["Factor"])
    nt.links.new(brk_uz.outputs["Color"], mix_bc.inputs["A"])
    nt.links.new(brk_vz.outputs["Color"], mix_bc.inputs["B"])

    mix_bf = nt.nodes.new("ShaderNodeMix"); mix_bf.data_type = 'FLOAT'
    nt.links.new(w_x.outputs["Result"], mix_bf.inputs["Factor"])
    nt.links.new(brk_uz.outputs["Fac"], mix_bf.inputs["A"])
    nt.links.new(brk_vz.outputs["Fac"], mix_bf.inputs["B"])

    # Two-scale warm kiln-lot tonal variegation (pure warm tonal ramp — zero rainbow RGB desaturation!)
    ns_macro = nt.nodes.new("ShaderNodeTexNoise")
    ns_macro.inputs["Scale"].default_value = 0.32; ns_macro.inputs["Detail"].default_value = 4.0
    nt.links.new(mp.outputs["Vector"], ns_macro.inputs["Vector"])
    ns_micro = nt.nodes.new("ShaderNodeTexNoise")
    ns_micro.inputs["Scale"].default_value = 3.2; ns_micro.inputs["Detail"].default_value = 6.0
    nt.links.new(mp.outputs["Vector"], ns_micro.inputs["Vector"])
    mix_ns = nt.nodes.new("ShaderNodeMix"); mix_ns.data_type = 'FLOAT'
    mix_ns.inputs["Factor"].default_value = 0.55
    nt.links.new(ns_macro.outputs["Fac"], mix_ns.inputs["A"])
    nt.links.new(ns_micro.outputs["Fac"], mix_ns.inputs["B"])
    cr_w = nt.nodes.new("ShaderNodeValToRGB")
    cr_w.color_ramp.elements[0].position = 0.25; cr_w.color_ramp.elements[0].color = (0.72, 0.58, 0.48, 1.0)
    cr_w.color_ramp.elements[1].position = 0.78; cr_w.color_ramp.elements[1].color = (1.16, 1.02, 0.90, 1.0)
    nt.links.new(mix_ns.outputs["Result"], cr_w.inputs["Fac"])
    mix_w = nt.nodes.new("ShaderNodeMix"); mix_w.data_type = 'RGBA'; mix_w.blend_type = 'MULTIPLY'
    mix_w.inputs["Factor"].default_value = 0.42
    nt.links.new(mix_bc.outputs["Result"], mix_w.inputs["A"])
    nt.links.new(cr_w.outputs["Color"], mix_w.inputs["B"])
    nt.links.new(mix_w.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.18

    # Subtle brick mortar + tactile clay-surface micro-bump (zero grazing moire!)
    ns_grain = nt.nodes.new("ShaderNodeTexNoise")
    ns_grain.inputs["Scale"].default_value = 14.0; ns_grain.inputs["Detail"].default_value = 5.0
    nt.links.new(mp.outputs["Vector"], ns_grain.inputs["Vector"])
    mix_h = nt.nodes.new("ShaderNodeMix"); mix_h.data_type = 'FLOAT'
    mix_h.inputs["Factor"].default_value = 0.28
    nt.links.new(mix_bf.outputs["Result"], mix_h.inputs["A"])
    nt.links.new(ns_grain.outputs["Fac"], mix_h.inputs["B"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.24; bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(mix_h.outputs["Result"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["brick"] = m

    # 2. Pale Warm Indiana Bedford Limestone (continuous belt courses, sills, parapet copings!)
    m, nt, bsdf, _ = new_mat("HAWK_Limestone")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.8; ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.22; cr.color_ramp.elements[0].color = (0.62, 0.59, 0.53, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.76, 0.73, 0.67, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.76
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.14; bmp.inputs["Distance"].default_value = 0.01
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["limestone"] = m

    # 3. Architectural Exposed Cast Concrete (Curved Porte-Cochere Canopy, Flared Piers, SE Stairs & Plinth)
    m, nt, bsdf, _ = new_mat("HAWK_Concrete_Arch")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.2; ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25; cr.color_ramp.elements[0].color = (0.52, 0.50, 0.46, 1.0)
    cr.color_ramp.elements[1].position = 0.75; cr.color_ramp.elements[1].color = (0.64, 0.62, 0.57, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.80
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.16; bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["concrete_arch"] = m

    # 4. Roofs (Light-gray TPO on West Wing / Core / Lobby vs Dark Charcoal EPDM on 13-story East Wing!)
    quick_pbr("roof_tpo_light", "HAWK_Roof_TPO_Light", (0.66, 0.67, 0.68, 1.0), 0.84, 0.0, 3.5, 0.12)
    quick_pbr("roof_epdm_dark", "HAWK_Roof_EPDM_Dark", (0.11, 0.12, 0.13, 1.0), 0.88, 0.0, 4.5, 0.16)
    quick_pbr("concrete_struct", "HAWK_Concrete_Struct", (0.48, 0.49, 0.50, 1.0), 0.84, 0.0, 4.0, 0.08)

    # 5. Architectural Metals (Silver Aluminum residential frames/louvers, Dark Bronze ground frames/fascia, Stainless)
    quick_pbr("alum_silver", "HAWK_Alum_Silver", (0.68, 0.70, 0.72, 1.0), 0.34, 0.78)
    quick_pbr("alum_louver", "HAWK_Alum_LouverHood", (0.74, 0.74, 0.72, 1.0), 0.42, 0.55, 8.0, 0.06)
    quick_pbr("alum_bronze", "HAWK_Alum_DarkBronze", (0.14, 0.13, 0.12, 1.0), 0.38, 0.68)
    quick_pbr("stainless", "HAWK_Stainless_Steel", (0.76, 0.78, 0.80, 1.0), 0.24, 0.92)
    quick_pbr("steel_galv", "HAWK_Steel_Galvanized", (0.58, 0.60, 0.63, 1.0), 0.42, 0.72, 6.0, 0.06)
    quick_pbr("steel_dark", "HAWK_Steel_Charcoal", (0.12, 0.13, 0.15, 1.0), 0.45, 0.65)
    quick_pbr("hvac_white", "HAWK_Int_HVAC_Cabinet", (0.86, 0.86, 0.84, 1.0), 0.40, 0.12)

    # 6. Interior Architectural Finishes (verified against HAWK_single..HAWK_double_desk!)
    quick_pbr("plaster_wall", "HAWK_Int_Plaster_Cream", (0.85, 0.84, 0.80, 1.0), 0.86, 0.0, 16.0, 0.03)
    quick_pbr("accent_gold", "HAWK_Int_Purdue_Gold", (0.74, 0.58, 0.24, 1.0), 0.35, 0.62)
    quick_pbr("accent_sage", "HAWK_Int_Accent_Sage", (0.24, 0.38, 0.34, 1.0), 0.80, 0.0, 12.0, 0.03)
    quick_pbr("baseboard", "HAWK_Int_Baseboard_Brown", (0.16, 0.13, 0.11, 1.0), 0.50, 0.0)
    quick_pbr("nosing_dark", "HAWK_Int_StairNosing", (0.10, 0.11, 0.12, 1.0), 0.52, 0.0)
    quick_pbr("tile_restroom", "HAWK_Int_Tile_Ceramic", (0.76, 0.78, 0.79, 1.0), 0.30, 0.0, 18.0, 0.04)
    quick_pbr("granite_desk", "HAWK_Int_Granite_Dark", (0.15, 0.15, 0.16, 1.0), 0.24, 0.0, 22.0, 0.05)

    # Authentic 12x12" Cream Speckled VCT Floor Tile (HAWK_double_desk.jpg & HAWK_single.jpg!)
    m, nt, bsdf, _ = new_mat("HAWK_Int_VCT_Cream")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0.0, 0.0, -THETA)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    brk_v = nt.nodes.new("ShaderNodeTexBrick"); brk_v.offset = 0.0
    brk_v.inputs["Scale"].default_value = 1.0; brk_v.inputs["Brick Width"].default_value = 0.305; brk_v.inputs["Row Height"].default_value = 0.305
    brk_v.inputs["Mortar Size"].default_value = 0.004
    brk_v.inputs["Color1"].default_value = (0.78, 0.75, 0.68, 1.0); brk_v.inputs["Color2"].default_value = (0.74, 0.71, 0.64, 1.0)
    brk_v.inputs["Mortar"].default_value = (0.58, 0.55, 0.49, 1.0)
    nt.links.new(mp.outputs["Vector"], brk_v.inputs["Vector"])
    ns_v = nt.nodes.new("ShaderNodeTexNoise"); ns_v.inputs["Scale"].default_value = 18.0; ns_v.inputs["Detail"].default_value = 5.0
    nt.links.new(mp.outputs["Vector"], ns_v.inputs["Vector"])
    mx_v = nt.nodes.new("ShaderNodeMix"); mx_v.data_type = 'RGBA'; mx_v.blend_type = 'MULTIPLY'; mx_v.inputs["Factor"].default_value = 0.14
    nt.links.new(brk_v.outputs["Color"], mx_v.inputs["A"]); nt.links.new(ns_v.outputs["Color"], mx_v.inputs["B"])
    nt.links.new(mx_v.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.34
    MATS["vct_cream"] = m

    # Warm Architectural Lobby Terrazzo
    m, nt, bsdf, _ = new_mat("HAWK_Int_Terrazzo_Lobby")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns_t = nt.nodes.new("ShaderNodeTexNoise"); ns_t.inputs["Scale"].default_value = 28.0; ns_t.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns_t.inputs["Vector"])
    cr_t = nt.nodes.new("ShaderNodeValToRGB")
    cr_t.color_ramp.elements[0].position = 0.30; cr_t.color_ramp.elements[0].color = (0.64, 0.61, 0.55, 1.0)
    cr_t.color_ramp.elements[1].position = 0.75; cr_t.color_ramp.elements[1].color = (0.78, 0.75, 0.69, 1.0)
    nt.links.new(ns_t.outputs["Fac"], cr_t.inputs["Fac"])
    nt.links.new(cr_t.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.24
    MATS["terrazzo"] = m

    # Linear Striated Architectural Corridor & Lounge Carpet Tile
    m, nt, bsdf, _ = new_mat("HAWK_Int_Carpet_Slate")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0.0, 0.0, -THETA)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
    wv.inputs["Scale"].default_value = 9.0; wv.inputs["Distortion"].default_value = 1.6; wv.inputs["Detail"].default_value = 4.0
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    brk_c = nt.nodes.new("ShaderNodeTexBrick"); brk_c.offset = 0.0
    brk_c.inputs["Scale"].default_value = 1.0; brk_c.inputs["Brick Width"].default_value = 0.60; brk_c.inputs["Row Height"].default_value = 0.60
    brk_c.inputs["Mortar Size"].default_value = 0.008
    brk_c.inputs["Color1"].default_value = (0.24, 0.26, 0.29, 1.0); brk_c.inputs["Color2"].default_value = (0.19, 0.21, 0.24, 1.0)
    brk_c.inputs["Mortar"].default_value = (0.13, 0.15, 0.18, 1.0)
    nt.links.new(mp.outputs["Vector"], brk_c.inputs["Vector"])
    mx_c = nt.nodes.new("ShaderNodeMix"); mx_c.data_type = 'RGBA'; mx_c.blend_type = 'MULTIPLY'; mx_c.inputs["Factor"].default_value = 0.26
    nt.links.new(brk_c.outputs["Color"], mx_c.inputs["A"]); nt.links.new(wv.outputs["Color"], mx_c.inputs["B"])
    nt.links.new(mx_c.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90
    bmp_c = nt.nodes.new("ShaderNodeBump"); bmp_c.inputs["Strength"].default_value = 0.14; bmp_c.inputs["Distance"].default_value = 0.006
    nt.links.new(wv.outputs["Fac"], bmp_c.inputs["Height"])
    nt.links.new(bmp_c.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["carpet_slate"] = m

    # Warm Woven Lounge Area Rug
    quick_pbr("lounge_rug", "HAWK_Int_Lounge_Rug", (0.22, 0.25, 0.22, 1.0), 0.92, 0.0, 28.0, 0.18)

    # 2x4 ft Acoustic Ceiling Tile Grid
    m, nt, bsdf, _ = new_mat("HAWK_Int_Ceiling_ACT")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0.0, 0.0, -THETA)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    brk_a = nt.nodes.new("ShaderNodeTexBrick"); brk_a.offset = 0.0
    brk_a.inputs["Scale"].default_value = 1.0; brk_a.inputs["Brick Width"].default_value = 1.22; brk_a.inputs["Row Height"].default_value = 0.61
    brk_a.inputs["Mortar Size"].default_value = 0.020; brk_a.inputs["Mortar Smooth"].default_value = 0.05
    brk_a.inputs["Color1"].default_value = (0.87, 0.87, 0.85, 1.0); brk_a.inputs["Color2"].default_value = (0.84, 0.84, 0.82, 1.0)
    brk_a.inputs["Mortar"].default_value = (0.62, 0.63, 0.64, 1.0)
    nt.links.new(mp.outputs["Vector"], brk_a.inputs["Vector"])
    nt.links.new(brk_a.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    bmp_a = nt.nodes.new("ShaderNodeBump"); bmp_a.inputs["Strength"].default_value = 0.14; bmp_a.inputs["Distance"].default_value = 0.008
    nt.links.new(brk_a.outputs["Fac"], bmp_a.inputs["Height"])
    nt.links.new(bmp_a.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["ceiling_act"] = m

    # Mid-Century Modern Dark Walnut & Warm Rift-Cut Oak Veneer
    # Normal-aware fine anisotropic straight noise grain — ZERO wave ripples, camo blotches, or corduroy stripes!
    def wood_pbr(key, name, c0, c1, rough=0.38):
        m, nt, bsdf, _ = new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        geom = nt.nodes.new("ShaderNodeNewGeometry")
        sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])
        abs_nz = nt.nodes.new("ShaderNodeMath"); abs_nz.operation = 'ABSOLUTE'
        nt.links.new(sep_n.outputs["Z"], abs_nz.inputs[0])
        w_horz = nt.nodes.new("ShaderNodeMapRange")
        w_horz.inputs["From Min"].default_value = 0.55; w_horz.inputs["From Max"].default_value = 0.80
        nt.links.new(abs_nz.outputs["Value"], w_horz.inputs["Value"])

        # Vertical faces (walls, doors, bed frames, wardrobes, sconces): fine straight vertical grain
        mp_v = nt.nodes.new("ShaderNodeMapping"); mp_v.inputs["Rotation"].default_value = (0.0, 0.0, -THETA)
        mp_v.inputs["Scale"].default_value = (16.0, 16.0, 1.4)
        nt.links.new(tc.outputs["Object"], mp_v.inputs["Vector"])
        ns_v = nt.nodes.new("ShaderNodeTexNoise")
        ns_v.inputs["Scale"].default_value = 2.4; ns_v.inputs["Detail"].default_value = 8.0
        ns_v.inputs["Roughness"].default_value = 0.62; ns_v.inputs["Distortion"].default_value = 0.10
        nt.links.new(mp_v.outputs["Vector"], ns_v.inputs["Vector"])

        # Horizontal faces (tabletops, desks, coffee tables): fine straight longitudinal grain
        mp_h = nt.nodes.new("ShaderNodeMapping"); mp_h.inputs["Rotation"].default_value = (0.0, 0.0, -THETA)
        mp_h.inputs["Scale"].default_value = (1.6, 16.0, 16.0)
        nt.links.new(tc.outputs["Object"], mp_h.inputs["Vector"])
        ns_h = nt.nodes.new("ShaderNodeTexNoise")
        ns_h.inputs["Scale"].default_value = 2.4; ns_h.inputs["Detail"].default_value = 8.0
        ns_h.inputs["Roughness"].default_value = 0.62; ns_h.inputs["Distortion"].default_value = 0.10
        nt.links.new(mp_h.outputs["Vector"], ns_h.inputs["Vector"])

        mix_g = nt.nodes.new("ShaderNodeMix"); mix_g.data_type = 'FLOAT'
        nt.links.new(w_horz.outputs["Result"], mix_g.inputs["Factor"])
        nt.links.new(ns_v.outputs["Fac"], mix_g.inputs["A"])
        nt.links.new(ns_h.outputs["Fac"], mix_g.inputs["B"])

        cr_w = nt.nodes.new("ShaderNodeValToRGB")
        cr_w.color_ramp.elements[0].position = 0.25; cr_w.color_ramp.elements[0].color = c0
        cr_w.color_ramp.elements[1].position = 0.78; cr_w.color_ramp.elements[1].color = c1
        nt.links.new(mix_g.outputs["Result"], cr_w.inputs["Fac"])
        nt.links.new(cr_w.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        if "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = 0.12
            bsdf.inputs["Coat Roughness"].default_value = 0.35
        bmp_w = nt.nodes.new("ShaderNodeBump"); bmp_w.inputs["Strength"].default_value = 0.022; bmp_w.inputs["Distance"].default_value = 0.002
        nt.links.new(mix_g.outputs["Result"], bmp_w.inputs["Height"])
        nt.links.new(bmp_w.outputs["Normal"], bsdf.inputs["Normal"])
        MATS[key] = m

    wood_pbr("walnut", "HAWK_Int_Walnut_MCM", (0.165, 0.105, 0.062, 1.0), (0.215, 0.140, 0.084, 1.0), 0.36)
    wood_pbr("oak_wood", "HAWK_Int_Oak_Warm", (0.39, 0.270, 0.150, 1.0), (0.465, 0.330, 0.190, 1.0), 0.40)

    # Furniture & Accent Materials
    quick_pbr("laminate_white", "HAWK_Int_Table_White", (0.86, 0.87, 0.86, 1.0), 0.32, 0.0)
    quick_pbr("mattress_navy", "HAWK_Int_Mattress_Navy", (0.12, 0.16, 0.24, 1.0), 0.84, 0.0, 24.0, 0.06)
    quick_pbr("bedding_white", "HAWK_Int_Bedding_White", (0.90, 0.90, 0.88, 1.0), 0.86, 0.0, 18.0, 0.04)
    quick_pbr("vinyl_cream", "HAWK_Int_Headboard_Cream", (0.84, 0.82, 0.76, 1.0), 0.44, 0.0, 16.0, 0.03)
    quick_pbr("fabric_green", "HAWK_Int_Lounge_Green", (0.19, 0.39, 0.23, 1.0), 0.82, 0.0, 26.0, 0.06)
    quick_pbr("fabric_gold", "HAWK_Int_Lounge_Ochre", (0.58, 0.42, 0.16, 1.0), 0.82, 0.0, 26.0, 0.06)
    quick_pbr("leather_tan", "HAWK_Int_Sofa_Leather", (0.34, 0.19, 0.10, 1.0), 0.42, 0.0, 18.0, 0.05)
    quick_pbr("chair_black", "HAWK_Int_Chair_Charcoal", (0.14, 0.15, 0.17, 1.0), 0.56, 0.0)
    quick_pbr("felt_green", "HAWK_Int_Pool_Felt", (0.06, 0.32, 0.14, 1.0), 0.90, 0.0, 32.0, 0.05)
    quick_pbr("pingpong_blue", "HAWK_Int_PingPong_Top", (0.08, 0.22, 0.44, 1.0), 0.38, 0.0)
    quick_pbr("piano_black", "HAWK_Int_Piano_Gloss", (0.03, 0.03, 0.035, 1.0), 0.08, 0.0, coat=0.8)
    quick_pbr("screen_dark", "HAWK_Int_Monitor_Dark", (0.05, 0.06, 0.09, 1.0), 0.12, 0.10)
    quick_pbr("leaf_green", "HAWK_Int_Plant_Leaf", (0.11, 0.26, 0.09, 1.0), 0.80, 0.0, 18.0, 0.14)
    quick_pbr("leaf_olive", "HAWK_Int_Plant_Olive", (0.18, 0.30, 0.11, 1.0), 0.82, 0.0, 20.0, 0.14)
    quick_pbr("soil_dark", "HAWK_Int_Planter_Soil", (0.10, 0.075, 0.05, 1.0), 0.94, 0.0, 20.0, 0.30)

    # Transparent Architectural Glazing (shadow rays pass cleanly through glass -> sunlit rooms!)
    m, nt, bsdf, out = new_mat("HAWK_Glass_Architectural")
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.84, 0.90, 0.94, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (0.76, 0.86, 0.94, 1.0)
    glossy.inputs["Roughness"].default_value = 0.04
    lw = nt.nodes.new("ShaderNodeLightPath")
    fres = nt.nodes.new("ShaderNodeLayerWeight"); fres.inputs["Blend"].default_value = 0.24
    nt.links.new(fres.outputs["Facing"], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix.inputs[2])
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    MATS["glass"] = m

    # Native Emissive Fixtures
    def quick_emit(key, name, color, strength):
        m, nt, bsdf, out = new_mat(name)
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = color
        em.inputs["Strength"].default_value = strength
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        MATS[key] = m

    quick_emit("led_linear", "HAWK_Emit_LED_Linear", (1.0, 0.96, 0.90, 1.0), 22.0)
    quick_emit("sconce_warm", "HAWK_Emit_WarmSconce", (1.0, 0.92, 0.78, 1.0), 12.0)
    quick_emit("exit_green", "HAWK_Emit_ExitSign", (0.06, 0.88, 0.26, 1.0), 10.0)

    # Packed Internal Signage Textures (4 self-contained packed PNGs!)
    def sign_mat(key, name, img, rough=0.28, emit_str=0.22):
        m, nt, bsdf, _ = new_mat(name)
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        if emit_str > 0.0:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit_str
        MATS[key] = m

    img_dir = make_sign_image(
        "HAWK_WelcomeDir_Tex", 512, 384, (26, 30, 36),
        [
            ("GEORGE A. HAWKINS HALL", 24, 2, (224, 184, 88), 'center'),
            ("PURDUE UNIVERSITY RESIDENCES", 54, 2, (240, 240, 236), 'center'),
            ("1F: LOBBY / DESK 155A / MAIL", 104, 2, (232, 235, 240), 'left'),
            ("1F: REC LOUNGE / MUSIC / ITAP", 142, 2, (232, 235, 240), 'left'),
            ("2F-10F: WEST WING DOUBLES", 180, 2, (232, 235, 240), 'left'),
            ("2F-12F: EAST WING SINGLES", 218, 2, (232, 235, 240), 'left'),
            ("13F: CAMPUS SKY LOUNGE", 256, 2, (236, 206, 118), 'left'),
            ("430 W. WOOD STREET - EST 1968", 328, 2, (196, 162, 82), 'center'),
        ],
        border_rgb=(196, 162, 82), accent_bar=(80, 84, (196, 162, 82))
    )
    sign_mat("sign_directory", "HAWK_Sign_Directory", img_dir, 0.25, 0.28)

    img_desk = make_sign_image(
        "HAWK_MailSign_Tex", 512, 192, (34, 26, 20),
        [
            ("HAWKINS HALL FRONT DESK", 34, 2, (228, 190, 96), 'center'),
            ("ROOM 155A - MAIL & KEYS", 86, 2, (242, 242, 238), 'center'),
            ("PURDUE UNIVERSITY RESIDENCES", 136, 2, (196, 168, 92), 'center'),
        ],
        border_rgb=(210, 174, 88), accent_bar=(68, 72, (210, 174, 88))
    )
    sign_mat("sign_frontdesk", "HAWK_Sign_FrontDesk", img_desk, 0.28, 0.22)

    img_pc = make_sign_image(
        "HAWK_PCScreen_Tex", 256, 160, (20, 32, 48),
        [
            ("PURDUE ITAP LAB - HAWK 1F", 16, 1, (226, 192, 92), 'center'),
            ("BOILERKEY SIGN IN", 50, 1, (140, 214, 245), 'center'),
            ("PRINT QUEUE: READY", 86, 1, (148, 236, 168), 'center'),
            ("HAWKINS STUDY STATION", 124, 1, (212, 222, 234), 'center'),
        ],
        border_rgb=(70, 98, 134), accent_bar=(36, 39, (196, 162, 82))
    )
    sign_mat("sign_pc", "HAWK_Sign_PCWorkstation", img_pc, 0.18, 0.42)

    img_sky = make_sign_image(
        "HAWK_SkyLounge_Tex", 512, 256, (22, 34, 46),
        [
            ("13TH FLOOR SKY LOUNGE", 32, 2, (228, 192, 96), 'center'),
            ("GEORGE A. HAWKINS HALL", 74, 2, (242, 245, 248), 'center'),
            ("PANORAMIC PURDUE CAMPUS VIEW", 132, 2, (170, 214, 240), 'center'),
            ("EST. 1968 - WEST LAFAYETTE", 188, 2, (196, 162, 82), 'center'),
        ],
        border_rgb=(204, 168, 86), accent_bar=(108, 112, (204, 168, 86))
    )
    sign_mat("sign_skylounge", "HAWK_Sign_SkyLounge", img_sky, 0.24, 0.24)


# ---------------------------------------------------------------------------
# 3. BATCHED BMESH BUILDER (ZERO COPLANAR, FAST CYCLES, CLEAN NAMING)
# ---------------------------------------------------------------------------
class MeshBuilder:
    def __init__(self, prefix, coll):
        self.prefix = prefix
        self.coll = coll
        self.bms = {}

    def _bm(self, mat_key):
        if mat_key not in self.bms:
            self.bms[mat_key] = bmesh.new()
        return self.bms[mat_key]

    def box(self, mat_key, u0, u1, v0, v1, z0, z1):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        bm = self._bm(mat_key)
        pts = [
            to_world(u0, v0, z0), to_world(u1, v0, z0), to_world(u1, v1, z0), to_world(u0, v1, z0),
            to_world(u0, v0, z1), to_world(u1, v0, z1), to_world(u1, v1, z1), to_world(u0, v1, z1),
        ]
        vs = [bm.verts.new(p) for p in pts]
        for idxs in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (0, 4, 7, 3), (1, 2, 6, 5)):
            bm.faces.new([vs[i] for i in idxs])

    def prism_uv(self, mat_key, poly_uv, z0, z1, smooth_sides=False):
        if len(poly_uv) < 3 or z1 <= z0 + 1e-5:
            return
        # Ensure CCW orientation in (u, v)
        area = 0.0
        n = len(poly_uv)
        for i in range(n):
            x0, y0 = poly_uv[i]
            x1, y1 = poly_uv[(i + 1) % n]
            area += x0 * y1 - x1 * y0
        pts = list(poly_uv) if area >= 0.0 else list(reversed(poly_uv))
        bm = self._bm(mat_key)
        vb = [bm.verts.new(to_world(u, v, z0)) for (u, v) in pts]
        vt = [bm.verts.new(to_world(u, v, z1)) for (u, v) in pts]
        bm.faces.new(list(reversed(vb)))
        bm.faces.new(vt)
        for i in range(n):
            j = (i + 1) % n
            f = bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
            if smooth_sides:
                f.smooth = True

    def cyl_z(self, mat_key, uc, vc, rad, z0, z1, segs=16, smooth=True):
        if z1 <= z0 + 1e-5 or rad <= 1e-5:
            return
        poly = [(uc + rad * math.cos(2 * math.pi * k / segs),
                 vc + rad * math.sin(2 * math.pi * k / segs)) for k in range(segs)]
        self.prism_uv(mat_key, poly, z0, z1, smooth_sides=smooth)

    def sphere(self, mat_key, uc, vc, zc, rad, segs=12, rings=8):
        if rad <= 1e-5:
            return
        bm = self._bm(mat_key)
        res = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=rad)
        wc = Vector(to_world(uc, vc, zc))
        for v in res["verts"]:
            v.co += wc
        for v in res["verts"]:
            for f in v.link_faces:
                f.smooth = True

    def quad_3d(self, mat_key, p0, p1, p2, p3, uv_rect=False):
        bm = self._bm(mat_key)
        vs = [bm.verts.new(to_world(*p)) for p in (p0, p1, p2, p3)]
        f = bm.faces.new(vs)
        if uv_rect:
            uv_layer = bm.loops.layers.uv.verify()
            uvs = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
            for lp, uv in zip(f.loops, uvs):
                lp[uv_layer].uv = uv

    def sign_panel(self, mat_key, u0, u1, v0, v1, z0, z1, face_dir):
        if face_dir == '+v':
            self.quad_3d(mat_key, (u1, v0, z0), (u0, v0, z0), (u0, v0, z1), (u1, v0, z1), uv_rect=True)
        elif face_dir == '-v':
            self.quad_3d(mat_key, (u0, v0, z0), (u1, v0, z0), (u1, v0, z1), (u0, v0, z1), uv_rect=True)
        elif face_dir == '+u':
            self.quad_3d(mat_key, (u0, v0, z0), (u0, v1, z0), (u0, v1, z1), (u0, v0, z1), uv_rect=True)
        elif face_dir == '-u':
            self.quad_3d(mat_key, (u0, v1, z0), (u0, v0, z0), (u0, v0, z1), (u0, v1, z1), uv_rect=True)

    def finalize(self):
        created = []
        for mat_key, bm in self.bms.items():
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            me = bpy.data.meshes.new(f"{self.prefix}_{mat_key}")
            bm.to_mesh(me)
            bm.free()
            if mat_key in MATS:
                me.materials.append(MATS[mat_key])
            obj = bpy.data.objects.new(f"{self.prefix}_{mat_key}", me)
            self.coll.objects.link(obj)
            created.append(obj)
        return created


# ---------------------------------------------------------------------------
# 4. ARCHITECTURAL WALL, WINDOW, DOOR, LOUVER & 3D LETTERING HELPERS
# ---------------------------------------------------------------------------
def add_wall_with_openings(mb, wall_mat, lining_mat, axis, pos, t, s0, s1, z0, z1,
                           openings, inward_sign=1, add_lining=True, add_reveals=True):
    """Punched structural masonry wall + disjoint interior plaster lining & 4-sided reveals (0 coplanar!)."""
    if inward_sign > 0:
        ua, ub = pos, pos + t
    else:
        ua, ub = pos - t, pos

    z_cuts = sorted(set([z0, z1] + [z for (_, _, oz0, oz1) in openings for z in (oz0, oz1) if z0 < z < z1]))
    for zi in range(len(z_cuts) - 1):
        za, zb = z_cuts[zi], z_cuts[zi + 1]
        zmid = 0.5 * (za + zb)
        band_ops = sorted([(max(s0, os0), min(s1, os1)) for (os0, os1, oz0, oz1) in openings
                           if oz0 <= zmid <= oz1 and os1 > s0 and os0 < s1])
        merged = []
        for a, b in band_ops:
            if b <= a + 1e-4:
                continue
            if merged and a <= merged[-1][1] + 1e-4:
                merged[-1] = (merged[-1][0], max(merged[-1][1], b))
            else:
                merged.append((a, b))
        cur = s0
        for a, b in merged:
            if a > cur + 1e-4:
                if axis == 'u':
                    mb.box(wall_mat, ua, ub, cur, a, za, zb)
                else:
                    mb.box(wall_mat, cur, a, ua, ub, za, zb)
            cur = max(cur, b)
        if s1 > cur + 1e-4:
            if axis == 'u':
                mb.box(wall_mat, ua, ub, cur, s1, za, zb)
            else:
                mb.box(wall_mat, cur, s1, ua, ub, za, zb)

    # Interior smooth painted plaster lining offset 12mm inward (strictly disjoint from brick!)
    if add_lining and lining_mat:
        lt = 0.016
        gap = 0.012
        if inward_sign > 0:
            la, lb = pos + t + gap, pos + t + gap + lt
        else:
            la, lb = pos - t - gap - lt, pos - t - gap
        pad = 0.008
        lin_ops = [(os0 - pad, os1 + pad, oz0 - pad, oz1 + pad) for (os0, os1, oz0, oz1) in openings]
        z_cuts_l = sorted(set([z0 + 0.050, z1 - 0.050] + [z for (_, _, oz0, oz1) in lin_ops for z in (oz0, oz1) if z0 + 0.050 < z < z1 - 0.050]))
        ls0, ls1 = s0 + 0.44, s1 - 0.44
        for zi in range(len(z_cuts_l) - 1):
            za, zb = z_cuts_l[zi], z_cuts_l[zi + 1]
            zmid = 0.5 * (za + zb)
            band_ops = sorted([(max(ls0, os0), min(ls1, os1)) for (os0, os1, oz0, oz1) in lin_ops
                               if oz0 <= zmid <= oz1 and os1 > ls0 and os0 < ls1])
            cur = ls0
            for a, b in band_ops:
                if a > cur + 1e-4:
                    if axis == 'u':
                        mb.box(lining_mat, la, lb, cur, a, za, zb)
                    else:
                        mb.box(lining_mat, cur, a, la, lb, za, zb)
                cur = max(cur, b)
            if ls1 > cur + 1e-4:
                if axis == 'u':
                    mb.box(lining_mat, la, lb, cur, ls1, za, zb)
                else:
                    mb.box(lining_mat, cur, ls1, la, lb, za, zb)

    if add_reveals and lining_mat:
        if inward_sign > 0:
            ra, rb = pos + 0.194, pos + t + 0.026
        else:
            ra, rb = pos - t - 0.026, pos - 0.194
        rt = 0.022
        for (os0, os1, oz0, oz1) in openings:
            if oz1 - oz0 < 0.5 or os1 - os0 < 0.4:
                continue
            if axis == 'u':
                mb.box(lining_mat, ra, rb, os0 + 0.008, os0 + 0.008 + rt, oz0 + 0.008, oz1 - 0.008)
                mb.box(lining_mat, ra, rb, os1 - 0.008 - rt, os1 - 0.008, oz0 + 0.008, oz1 - 0.008)
                mb.box(lining_mat, ra, rb, os0 + 0.034, os1 - 0.034, oz1 - 0.008 - rt, oz1 - 0.008)
                if oz0 > z0 + 0.15:
                    mb.box(lining_mat, ra, rb, os0 + 0.034, os1 - 0.034, oz0 + 0.008, oz0 + 0.008 + rt)
            else:
                mb.box(lining_mat, os0 + 0.008, os0 + 0.008 + rt, ra, rb, oz0 + 0.008, oz1 - 0.008)
                mb.box(lining_mat, os1 - 0.008 - rt, os1 - 0.008, ra, rb, oz0 + 0.008, oz1 - 0.008)
                mb.box(lining_mat, os0 + 0.034, os1 - 0.034, ra, rb, oz1 - 0.008 - rt, oz1 - 0.008)
                if oz0 > z0 + 0.15:
                    mb.box(lining_mat, os0 + 0.034, os1 - 0.034, ra, rb, oz0 + 0.008, oz0 + 0.008 + rt)


def add_window_unit(mb, axis, outer_pos, inward_sign, os0, os1, oz0, oz1,
                    frame_mat="alum_silver", cols=3, rows=1, sill_stone=True):
    """Recessed Hawkins 3-pane horizontal slider/hopper aluminum window + pale limestone sill (0 coplanar!)."""
    fa = outer_pos + inward_sign * 0.10
    fb = outer_pos + inward_sign * 0.18
    f0, f1 = min(fa, fb), max(fa, fb)
    gm = 0.5 * (f0 + f1)
    g0, g1 = gm - 0.007, gm + 0.007
    ft = 0.048
    mt = 0.030

    def put_box(mat, p0, p1, s0, s1, z0, z1):
        if axis == 'u':
            mb.box(mat, p0, p1, s0, s1, z0, z1)
        else:
            mb.box(mat, s0, s1, p0, p1, z0, z1)

    # Outer frame rails (12mm inset clear of brick!)
    put_box(frame_mat, f0, f1, os0 + 0.012, os0 + 0.012 + ft, oz0 + 0.012, oz1 - 0.012)
    put_box(frame_mat, f0, f1, os1 - 0.012 - ft, os1 - 0.012, oz0 + 0.012, oz1 - 0.012)
    put_box(frame_mat, f0, f1, os0 + 0.016 + ft, os1 - 0.016 - ft, oz0 + 0.012, oz0 + 0.012 + ft)
    put_box(frame_mat, f0, f1, os0 + 0.016 + ft, os1 - 0.016 - ft, oz1 - 0.012 - ft, oz1 - 0.012)

    in_s0, in_s1 = os0 + 0.012 + ft, os1 - 0.012 - ft
    in_z0, in_z1 = oz0 + 0.012 + ft, oz1 - 0.012 - ft
    cw = (in_s1 - in_s0) / max(1, cols)
    rh = (in_z1 - in_z0) / max(1, rows)
    for c in range(1, cols):
        sc = in_s0 + c * cw
        put_box(frame_mat, f0 + 0.008, f1 - 0.008, sc - mt * 0.5, sc + mt * 0.5, in_z0 + 0.004, in_z1 - 0.004)
    for r in range(1, rows):
        zr = in_z0 + r * rh
        for c in range(cols):
            sa = in_s0 + c * cw + (mt * 0.5 + 0.004 if c > 0 else 0.004)
            sb = in_s0 + (c + 1) * cw - (mt * 0.5 + 0.004 if c < cols - 1 else 0.004)
            put_box(frame_mat, f0 + 0.010, f1 - 0.010, sa, sb, zr - mt * 0.5, zr + mt * 0.5)
    for c in range(cols):
        sa = in_s0 + c * cw + (mt * 0.5 + 0.006 if c > 0 else 0.006)
        sb = in_s0 + (c + 1) * cw - (mt * 0.5 + 0.006 if c < cols - 1 else 0.006)
        for r in range(rows):
            za = in_z0 + r * rh + (mt * 0.5 + 0.006 if r > 0 else 0.006)
            zb = in_z0 + (r + 1) * rh - (mt * 0.5 + 0.006 if r < rows - 1 else 0.006)
            put_box("glass", g0, g1, sa, sb, za, zb)

    if sill_stone:
        sa_p = outer_pos - inward_sign * 0.055
        sb_p = outer_pos - inward_sign * 0.006
        put_box("limestone", min(sa_p, sb_p), max(sa_p, sb_p), os0 - 0.04, os1 + 0.04, oz0 - 0.11, oz0 - 0.008)


def add_attic_louver(mb, axis, outer_pos, inward_sign, sc, zc, w=1.42, h=1.08, hooded=False):
    """Recessed or hooded pale-metal attic mechanical exhaust louver panel (verified in sv_03/04/05/07!)."""
    out_dir = -inward_sign
    def put_box(mat, d0, d1, s0, s1, z0, z1):
        p0 = outer_pos + out_dir * d0
        p1 = outer_pos + out_dir * d1
        a, b = min(p0, p1), max(p0, p1)
        if axis == 'u':
            mb.box(mat, a, b, s0, s1, z0, z1)
        else:
            mb.box(mat, s0, s1, a, b, z0, z1)

    s0, s1 = sc - 0.5 * w, sc + 0.5 * w
    z0, z1 = zc - 0.5 * h, zc + 0.5 * h
    # Outer anodized aluminum frame strictly 8mm proud of brick!
    put_box("alum_louver", 0.008, 0.095, s0, s0 + 0.07, z0, z1)
    put_box("alum_louver", 0.008, 0.095, s1 - 0.07, s1, z0, z1)
    put_box("alum_louver", 0.008, 0.095, s0 + 0.074, s1 - 0.074, z0, z0 + 0.07)
    put_box("alum_louver", 0.008, 0.095, s0 + 0.074, s1 - 0.074, z1 - 0.07, z1)
    # Dark interior plenum backing
    put_box("steel_dark", 0.010, 0.032, s0 + 0.074, s1 - 0.074, z0 + 0.074, z1 - 0.074)
    # Horizontal louver blades
    n_bl = 5
    for k in range(n_bl):
        zb = z0 + 0.11 + k * (h - 0.22) / max(1, n_bl - 1)
        put_box("alum_louver", 0.042, 0.088, s0 + 0.08, s1 - 0.08, zb - 0.025, zb + 0.025)
    # Protruding angled exhaust hood visor (matches East & South attic louver hoods in sv_03/04/07!)
    if hooded:
        put_box("alum_louver", 0.098, 0.26, s0 - 0.02, s1 + 0.02, z1 - 0.14, z1 + 0.02)
        put_box("alum_louver", 0.098, 0.22, s0 - 0.02, s0 + 0.035, z0 + 0.12, z1 - 0.144)
        put_box("alum_louver", 0.098, 0.22, s1 - 0.035, s1 + 0.02, z0 + 0.12, z1 - 0.144)


def add_door_pair(mb, axis, outer_pos, inward_sign, os0, os1, z0, z_door=2.24, z_top=3.20, frame_mat="alum_bronze"):
    fa = outer_pos + inward_sign * 0.10
    fb = outer_pos + inward_sign * 0.18
    f0, f1 = min(fa, fb), max(fa, fb)
    gm = 0.5 * (f0 + f1)
    g0, g1 = gm - 0.008, gm + 0.008
    def put_box(mat, p0, p1, s0, s1, za, zb):
        if axis == 'u':
            mb.box(mat, p0, p1, s0, s1, za, zb)
        else:
            mb.box(mat, s0, s1, p0, p1, za, zb)
    put_box(frame_mat, f0, f1, os0 + 0.010, os0 + 0.068, z0 + 0.010, z_top - 0.010)
    put_box(frame_mat, f0, f1, os1 - 0.068, os1 - 0.010, z0 + 0.010, z_top - 0.010)
    put_box(frame_mat, f0, f1, os0 + 0.072, os1 - 0.072, z_top - 0.068, z_top - 0.010)
    put_box(frame_mat, f0, f1, os0 + 0.072, os1 - 0.072, z_door - 0.030, z_door + 0.030)
    sm = 0.5 * (os0 + os1)
    put_box(frame_mat, f0 + 0.006, f1 - 0.006, sm - 0.024, sm + 0.024, z0 + 0.015, z_door - 0.034)
    # Transom glass
    if z_top - z_door > 0.25:
        put_box("glass", g0, g1, os0 + 0.078, os1 - 0.078, z_door + 0.036, z_top - 0.074)
    # Two glazed door leaves with kickplates & push bars
    for (la, lb) in ((os0 + 0.076, sm - 0.028), (sm + 0.028, os1 - 0.076)):
        put_box(frame_mat, f0 + 0.010, f1 - 0.010, la, lb, z0 + 0.018, z0 + 0.24)
        put_box(frame_mat, f0 + 0.010, f1 - 0.010, la, la + 0.075, z0 + 0.245, z_door - 0.04)
        put_box(frame_mat, f0 + 0.010, f1 - 0.010, lb - 0.075, lb, z0 + 0.245, z_door - 0.04)
        put_box(frame_mat, f0 + 0.010, f1 - 0.010, la + 0.079, lb - 0.079, z_door - 0.11, z_door - 0.04)
        put_box("glass", g0, g1, la + 0.082, lb - 0.082, z0 + 0.248, z_door - 0.115)
        put_box("stainless", f0 - 0.025, f0 - 0.005, la + 0.10, lb - 0.10, z0 + 1.00, z0 + 1.04)
        put_box("stainless", f1 + 0.005, f1 + 0.025, la + 0.10, lb - 0.10, z0 + 1.00, z0 + 1.04)


def add_3d_text(coll, name, text, u, v, z, size, mat_key, extrude=0.025, face_dir='-u'):
    curve = bpy.data.curves.new(name=f"{name}_Curve", type='FONT')
    curve.body = text
    curve.size = size
    curve.extrude = extrude
    curve.bevel_depth = 0.003
    curve.align_x = 'CENTER'
    curve.align_y = 'CENTER'
    tmp = bpy.data.objects.new(name=f"{name}_Tmp", object_data=curve)
    tmp.location = to_world(u, v, z)
    if face_dir == '-u':
        tmp.rotation_euler = (math.radians(90.0), 0.0, THETA - math.radians(90.0))
    elif face_dir == '-v':
        tmp.rotation_euler = (math.radians(90.0), 0.0, THETA)
    elif face_dir == '+u':
        tmp.rotation_euler = (math.radians(90.0), 0.0, THETA + math.radians(90.0))
    else:
        tmp.rotation_euler = (math.radians(90.0), 0.0, THETA + math.radians(180.0))
    coll.objects.link(tmp)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(deps))
    me.name = name
    if mat_key in MATS:
        me.materials.append(MATS[mat_key])
    obj = bpy.data.objects.new(name, me)
    obj.matrix_world = tmp.matrix_world.copy()
    coll.objects.link(obj)
    bpy.data.objects.remove(tmp, do_unlink=True)
    bpy.data.curves.remove(curve, do_unlink=True)
    return obj


# ---------------------------------------------------------------------------
# 5. EXTERIOR BUILDER (EXACT GIS FID 83 + ALL 4 VERIFIED ELEVATIONS + CURVED CANOPY)
# ---------------------------------------------------------------------------
def build_exterior(coll):
    mb = MeshBuilder("HAWK_Ext", coll)

    def res_openings(centers, w, fl_indices, sill_h=0.92, head_h=2.28):
        ops = []
        for fl in fl_indices:
            zf = FL_Z[fl]
            for c in centers:
                ops.append((c - 0.5 * w, c + 0.5 * w, zf + sill_h, zf + head_h))
        return ops

    def add_pilasters(axis, outer_pos, out_dir, p_positions, z_bot, z_top, pw=0.40, proj=0.095):
        p0 = outer_pos + out_dir * 0.008
        p1 = outer_pos + out_dir * proj
        a, b = min(p0, p1), max(p0, p1)
        for sp in p_positions:
            if axis == 'u':
                mb.box("brick", a, b, sp - 0.5 * pw, sp + 0.5 * pw, z_bot, z_top)
            else:
                mb.box("brick", sp - 0.5 * pw, sp + 0.5 * pw, a, b, z_bot, z_top)

    def add_belt(axis, outer_pos, out_dir, s0, s1, z0, z1, proj=0.085, mat="limestone"):
        p0 = outer_pos + out_dir * 0.008
        p1 = outer_pos + out_dir * proj
        a, b = min(p0, p1), max(p0, p1)
        if axis == 'u':
            mb.box(mat, a, b, s0 - 0.03, s1 + 0.03, z0, z1)
        else:
            mb.box(mat, s0 - 0.03, s1 + 0.03, a, b, z0, z1)

    # =====================================================================
    # ZONE W — 10-STORY WEST WING (u in [-24.55, -7.48], v in [-7.10, +38.78], z=0..33.05)
    # =====================================================================
    wu0, wu1 = -24.55, -7.48
    wv0, wv1 = -7.10, 38.78
    wz_top = 32.85
    # 8 verified bays on West facade (sv_05): wide 6.0m blank shear walls at both ends!
    w_bay_step = (32.78 - (-1.10)) / 8.0  # 4.235 m
    w_west_cs = [-1.10 + (i + 0.5) * w_bay_step for i in range(8)]
    w_west_pils = [-1.10 + i * w_bay_step for i in range(9)]
    # 4 verified bays on North & South end walls (sv_04, sv_06, sv_11, hero photo)
    w_end_step = (wu1 - wu0 - 3.00) / 4.0  # 3.5175 m
    w_end_cs = [wu0 + 1.50 + (i + 0.5) * w_end_step for i in range(4)]
    w_end_pils = [wu0 + 1.50 + i * w_end_step for i in range(5)]

    # 1A. West Facade (Sheetz St, u = -24.55, inward_sign = +1)
    ops_w_west = res_openings(w_west_cs, 1.92, range(1, 10))
    # Ground floor windows + NW stairwell exit door (v = 33.6..35.8)
    for c in w_west_cs[:7]:
        ops_w_west.append((c - 1.05, c + 1.05, 1.05, 2.85))
    ops_w_west.append((33.60, 35.80, 0.00, 3.00))
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', wu0, T_EXT, wv0, wv1, 0.00, wz_top, ops_w_west, inward_sign=1)
    for (s0, s1, z0, z1) in ops_w_west:
        if z0 < 0.1:
            add_door_pair(mb, 'u', wu0, 1, s0, s1, 0.00, 2.24, 3.00, "alum_bronze")
            mb.box("concrete_arch", wu0 - 0.35, wu0 - 0.02, s0 - 0.30, s1 + 0.30, 3.15, 3.36)
            mb.box("concrete_arch", wu0 - 0.35, wu0 - 0.02, s0 - 0.35, s1 + 0.35, 0.010, 0.16)
        elif z0 < 4.0:
            add_window_unit(mb, 'u', wu0, 1, s0, s1, z0, z1, "alum_bronze", cols=3, rows=1)
        else:
            add_window_unit(mb, 'u', wu0, 1, s0, s1, z0, z1, "alum_silver", cols=3, rows=1)
    add_pilasters('u', wu0, -1, w_west_pils, 4.31, 30.19)
    add_pilasters('u', wu0, -1, w_west_pils, 30.43, wz_top - 0.01)
    for c in w_west_cs:
        add_attic_louver(mb, 'u', wu0, 1, c, 31.65, 1.50, 1.10, hooded=False)
    add_belt('u', wu0, -1, wv0, wv1, 4.02, 4.30)
    add_belt('u', wu0, -1, wv0, wv1, 30.20, 30.42)
    add_belt('u', wu0, -1, wv0, 33.50, 0.010, 0.65, proj=0.05, mat="concrete_arch")
    # Iconic raised metallic "HAWKINS" signage on SW blank brick pier (sv_12!)
    add_3d_text(coll, "HAWK_ExtSign_West", "HAWKINS", wu0 - 0.035, -3.70, 5.55, 0.58, "stainless", extrude=0.040, face_dir='-u')

    # 1B. North End Wall of West Wing (v = +38.78, inward_sign = -1, sv_06!)
    ops_w_north = res_openings(w_end_cs, 1.80, range(1, 10))
    for c in w_end_cs:
        ops_w_north.append((c - 0.95, c + 0.95, 1.05, 2.85))
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', wv1, T_EXT, wu0, wu1, 0.00, wz_top, ops_w_north, inward_sign=-1)
    for (s0, s1, z0, z1) in ops_w_north:
        add_window_unit(mb, 'v', wv1, -1, s0, s1, z0, z1, "alum_bronze" if z0 < 4.0 else "alum_silver", cols=3, rows=1)
    add_pilasters('v', wv1, 1, w_end_pils, 4.31, 30.19)
    add_pilasters('v', wv1, 1, w_end_pils, 30.43, wz_top - 0.01)
    for c in w_end_cs:
        add_attic_louver(mb, 'v', wv1, -1, c, 31.65, 1.40, 1.06, hooded=False)
    add_belt('v', wv1, 1, wu0, wu1, 4.02, 4.30)
    add_belt('v', wv1, 1, wu0, wu1, 30.20, 30.42)
    add_belt('v', wv1, 1, wu0, wu1, 0.010, 0.65, proj=0.05, mat="concrete_arch")

    # 1C. South End Wall of West Wing (v = -7.10, inward_sign = +1, sv_04/11/14/hero!)
    ops_w_south = res_openings(w_end_cs, 1.80, range(1, 10))
    for c in w_end_cs:
        ops_w_south.append((c - 1.05, c + 1.05, 1.05, 2.85))
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', wv0, T_EXT, wu0, wu1, 0.00, wz_top, ops_w_south, inward_sign=1)
    for (s0, s1, z0, z1) in ops_w_south:
        add_window_unit(mb, 'v', wv0, 1, s0, s1, z0, z1, "alum_bronze" if z0 < 4.0 else "alum_silver", cols=3, rows=1)
    add_pilasters('v', wv0, -1, w_end_pils, 4.31, 30.19)
    add_pilasters('v', wv0, -1, w_end_pils, 30.43, wz_top - 0.01)
    for c in w_end_cs:
        add_attic_louver(mb, 'v', wv0, 1, c, 31.65, 1.40, 1.06, hooded=True)
    add_belt('v', wv0, -1, wu0, wu1, 4.02, 4.30)
    add_belt('v', wv0, -1, wu0, wu1, 30.20, 30.42)
    add_belt('v', wv0, -1, wu0, wu1, 0.010, 0.65, proj=0.05, mat="concrete_arch")

    # 1D. East Wall of West Wing (u = -7.48, v in [+8.24, +38.78] — open to Central Core for v in [-7.10, +8.24]!)
    w_east_cs = [10.4 + i * 4.235 for i in range(6)]
    w_east_pils = [8.30 + i * 4.235 for i in range(7)]
    ops_w_east = res_openings(w_east_cs, 1.92, range(1, 10))
    for c in w_east_cs[:5]:
        ops_w_east.append((c - 0.95, c + 0.95, 1.05, 2.85))
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', wu1, T_EXT, 8.24, wv1, 0.00, wz_top, ops_w_east, inward_sign=-1)
    for (s0, s1, z0, z1) in ops_w_east:
        add_window_unit(mb, 'u', wu1, -1, s0, s1, z0, z1, "alum_bronze" if z0 < 4.0 else "alum_silver", cols=3, rows=1)
    add_pilasters('u', wu1, 1, w_east_pils, 4.31, 30.19)
    add_pilasters('u', wu1, 1, w_east_pils, 30.43, wz_top - 0.01)
    for c in w_east_cs:
        add_attic_louver(mb, 'u', wu1, -1, c, 31.65, 1.50, 1.10, hooded=False)
    add_belt('u', wu1, 1, 8.24, wv1, 4.02, 4.30)
    add_belt('u', wu1, 1, 8.24, wv1, 30.20, 30.42)
    # Upper exposed portion of West Wing east wall above 1-story south lobby (v in [-7.10, -1.50], z = 4.30..wz_top!)
    ops_w_es = res_openings([-4.30], 1.85, range(1, 10))
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', wu1, T_EXT, wv0, -1.50, 4.30, wz_top, ops_w_es, inward_sign=-1)
    for (s0, s1, z0, z1) in ops_w_es:
        add_window_unit(mb, 'u', wu1, -1, s0, s1, z0, z1, "alum_silver", cols=3, rows=1)
    add_belt('u', wu1, 1, wv0, -1.50, 30.20, 30.42)

    # West Wing Light-Gray TPO Flat Roof + Limestone Parapet Coping + Central Exhaust Vents (indianamap_hawkins_ortho.png!)
    mb.box("roof_tpo_light", wu0 + 0.44, wu1 - 0.44, wv0 + 0.44, wv1 - 0.44, 31.95, 32.25)
    mb.box("limestone", wu0 - 0.06, wu1 + 0.06, wv0 - 0.06, wv0 + 0.46, wz_top + 0.01, wz_top + 0.20)
    mb.box("limestone", wu0 - 0.06, wu1 + 0.06, wv1 - 0.46, wv1 + 0.06, wz_top + 0.01, wz_top + 0.20)
    mb.box("limestone", wu0 - 0.06, wu0 + 0.46, wv0 + 0.47, wv1 - 0.47, wz_top + 0.01, wz_top + 0.20)
    mb.box("limestone", wu1 - 0.46, wu1 + 0.06, wv0 + 0.47, wv1 - 0.47, wz_top + 0.01, wz_top + 0.20)
    # Rooftop mechanical vents & access hatch matching aerial ortho
    for rv in (2.0, 9.5, 16.5, 22.0, 29.0, 34.0):
        mb.cyl_z("steel_galv", -16.0, rv, 0.34, 32.26, 32.90, segs=10)
    mb.box("steel_galv", -17.0, -15.0, 24.5, 26.8, 32.26, 33.15)  # roof access hatch

    # =====================================================================
    # ZONE E — 13-STORY EAST WING (u in [+7.66, +22.98], v in [-57.25, +7.31], z=0..42.72)
    # =====================================================================
    eu0, eu1 = 7.66, 22.98
    ev0, ev1 = -57.25, 7.31
    ez_top = 42.50
    # 12 verified structural bays (sv_03, sv_07, sv_09, purdue_hawkins_hero_exterior.jpg!)
    e_bay_step = (0.85 - (-50.80)) / 12.0  # 4.304 m
    e_long_cs = [-50.80 + (i + 0.5) * e_bay_step for i in range(12)]
    e_long_pils = [-50.80 + i * e_bay_step for i in range(13)]
    # 4 verified bays on South & North end walls (sv_03, sv_02)
    e_end_step = (eu1 - eu0 - 2.60) / 4.0  # 3.18 m
    e_end_cs = [eu0 + 1.30 + (i + 0.5) * e_end_step for i in range(4)]
    e_end_pils = [eu0 + 1.30 + i * e_end_step for i in range(5)]

    # 2A. East Facade (Grant St, u = +22.98, inward_sign = -1, sv_03/07/09!)
    ops_e_east = res_openings(e_long_cs, 1.92, range(1, 13))
    # Ground floor SE stairwell exit (v = -50.20..-48.30, projecting canopy to u=25.11 per GIS v12..v15 & sv_03!)
    ops_e_east.append((-50.20, -48.30, 0.55, 2.95))
    # 8 ground-floor vertical rectangular windows north of SE exit (sv_03 & sv_07!)
    for gi in range(8):
        gc = -46.2 + gi * 2.85
        ops_e_east.append((gc - 0.65, gc + 0.65, 1.05, 2.85))
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', eu1, T_EXT, ev0, ev1, 0.00, ez_top, ops_e_east, inward_sign=-1)
    for (s0, s1, z0, z1) in ops_e_east:
        if z0 < 0.7:
            add_door_pair(mb, 'u', eu1, -1, s0, s1, 0.55, 2.68, 2.95, "alum_bronze")
        elif z0 < 4.0:
            add_window_unit(mb, 'u', eu1, -1, s0, s1, z0, z1, "alum_bronze", cols=2, rows=1)
        else:
            add_window_unit(mb, 'u', eu1, -1, s0, s1, z0, z1, "alum_silver", cols=3, rows=1)
    # SE Exterior Stairwell Exit Concrete Landing, Steps, Handrails & Cantilevered Canopy (GIS v12..v15 & sv_03!)
    mb.box("concrete_arch", eu1 + 0.015, 25.11, -50.76, -47.87, 0.010, 0.55)
    for k in range(3):
        mb.box("concrete_arch", eu1 + 0.015, 25.11, -50.76 - (k + 1) * 0.36, -50.76 - k * 0.36, 0.010, 0.55 * (3 - k) / 3.0)
    mb.box("concrete_arch", eu1 + 0.015, 25.11, -50.76, -47.87, 3.32, 3.54)
    mb.box("alum_bronze", eu1 + 0.015, 25.14, -50.78, -47.85, 3.545, 3.60)
    for pu in (23.35, 24.95):
        mb.cyl_z("stainless", pu, -50.70, 0.024, 0.56, 1.50, segs=8)
        mb.cyl_z("stainless", pu, -51.78, 0.024, 0.18, 1.12, segs=8)
        mb.quad_3d("stainless", (pu - 0.02, -50.70, 1.48), (pu - 0.02, -51.78, 1.10),
                   (pu + 0.02, -51.78, 1.14), (pu + 0.02, -50.70, 1.52))
    add_pilasters('u', eu1, 1, e_long_pils, 4.31, 38.89)
    add_pilasters('u', eu1, 1, e_long_pils, 39.13, ez_top - 0.01)
    for c in e_long_cs:
        add_attic_louver(mb, 'u', eu1, -1, c, 40.82, 1.50, 1.15, hooded=True)
    add_belt('u', eu1, 1, ev0, ev1, 4.02, 4.30)
    add_belt('u', eu1, 1, ev0, ev1, 38.90, 39.12)
    add_belt('u', eu1, 1, ev0, -50.80, 0.010, 0.65, proj=0.05, mat="concrete_arch")
    add_belt('u', eu1, 1, -47.82, ev1, 0.010, 0.65, proj=0.05, mat="concrete_arch")

    # 2B. West Courtyard Facade of East Wing (u = +7.66, inward_sign = +1, hero photo & sv_02/08/11!)
    # Open to Central Core on F1..F13 for v in [-1.50, +7.31], and to 1-story Lobby on F1 for v in [-8.77, -1.50]!
    # So split into:
    #   (i) Full-height wall from ev0=-57.25 to v=-8.77 (z=0..ez_top) — covers bays 0..9 (10 bays!)
    #   (ii) Upper wall above 1-story Lobby from v=-8.77 to v=-1.50 (z=4.30..ez_top) — covers bays 10..11!
    ops_e_west_full = res_openings(e_long_cs[:10], 1.92, range(1, 13))
    for c in e_long_cs[:9]:
        ops_e_west_full.append((c - 1.12, c + 1.12, 1.05, 2.85))
    ops_e_west_full.append((-12.40, -10.40, 0.00, 2.95))  # service/courtyard door under east side of canopy (sv_02)
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', eu0, T_EXT, ev0, -8.77, 0.00, ez_top, ops_e_west_full, inward_sign=1)
    for (s0, s1, z0, z1) in ops_e_west_full:
        if z0 < 0.1:
            add_door_pair(mb, 'u', eu0, 1, s0, s1, 0.00, 2.24, 2.95, "alum_bronze")
        elif z0 < 4.0:
            add_window_unit(mb, 'u', eu0, 1, s0, s1, z0, z1, "alum_bronze", cols=3, rows=1)
        else:
            add_window_unit(mb, 'u', eu0, 1, s0, s1, z0, z1, "alum_silver", cols=3, rows=1)

    ops_e_west_up = res_openings(e_long_cs[10:11], 1.92, range(1, 13))
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', eu0, T_EXT, -8.77, -1.50, 4.30, ez_top, ops_e_west_up, inward_sign=1)
    for (s0, s1, z0, z1) in ops_e_west_up:
        add_window_unit(mb, 'u', eu0, 1, s0, s1, z0, z1, "alum_silver", cols=3, rows=1)
    # Upper East Wing west wall above Central Core roof (v in [-1.50, +7.31], z = 41.38..ez_top)
    mb.box("brick", eu0, eu0 + T_EXT, -1.50, ev1, 41.38, ez_top)

    add_pilasters('u', eu0, -1, e_long_pils[:12], 4.31, 38.89)
    add_pilasters('u', eu0, -1, e_long_pils[:12], 39.13, ez_top - 0.01)
    for c in e_long_cs[:11]:
        add_attic_louver(mb, 'u', eu0, 1, c, 40.82, 1.50, 1.15, hooded=False)
    add_belt('u', eu0, -1, ev0, -8.77, 4.02, 4.30)
    add_belt('u', eu0, -1, ev0, -1.50, 38.90, 39.12)
    add_belt('u', eu0, -1, ev0, -12.50, 0.010, 0.65, proj=0.05, mat="concrete_arch")

    # 2C. South End Wall of East Wing (v = -57.25, inward_sign = +1, sv_02/03!)
    ops_e_south = res_openings(e_end_cs, 1.75, range(1, 13))
    for c in e_end_cs:
        ops_e_south.append((c - 0.95, c + 0.95, 1.05, 2.85))
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', ev0, T_EXT, eu0, eu1, 0.00, ez_top, ops_e_south, inward_sign=1)
    for (s0, s1, z0, z1) in ops_e_south:
        add_window_unit(mb, 'v', ev0, 1, s0, s1, z0, z1, "alum_bronze" if z0 < 4.0 else "alum_silver", cols=3, rows=1)
    add_pilasters('v', ev0, -1, e_end_pils, 4.31, 38.89)
    add_pilasters('v', ev0, -1, e_end_pils, 39.13, ez_top - 0.01)
    for c in e_end_cs:
        add_attic_louver(mb, 'v', ev0, 1, c, 40.82, 1.38, 1.10, hooded=True)
    add_belt('v', ev0, -1, eu0, eu1, 4.02, 4.30)
    add_belt('v', ev0, -1, eu0, eu1, 38.90, 39.12)
    add_belt('v', ev0, -1, eu0, eu1, 0.010, 0.65, proj=0.05, mat="concrete_arch")

    # 2D. North End Wall of East Wing (v = +7.31, inward_sign = -1)
    ops_e_north = res_openings(e_end_cs, 1.75, range(1, 13))
    for c in e_end_cs[:3]:
        ops_e_north.append((c - 0.90, c + 0.90, 1.05, 2.85))
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', ev1, T_EXT, eu0, eu1, 0.00, ez_top, ops_e_north, inward_sign=-1)
    for (s0, s1, z0, z1) in ops_e_north:
        add_window_unit(mb, 'v', ev1, -1, s0, s1, z0, z1, "alum_bronze" if z0 < 4.0 else "alum_silver", cols=3, rows=1)
    add_pilasters('v', ev1, 1, e_end_pils, 4.31, 38.89)
    add_pilasters('v', ev1, 1, e_end_pils, 39.13, ez_top - 0.01)
    for c in e_end_cs:
        add_attic_louver(mb, 'v', ev1, -1, c, 40.82, 1.38, 1.10, hooded=False)
    add_belt('v', ev1, 1, eu0 + 0.05, eu1, 4.02, 4.30)
    add_belt('v', ev1, 1, eu0 + 0.05, eu1, 38.90, 39.12)
    add_belt('v', ev1, 1, eu0 + 0.05, eu1, 0.010, 0.65, proj=0.05, mat="concrete_arch")

    # East Wing Dark Charcoal EPDM Flat Roof + Limestone Coping + Clustered White Rooftop Curbs (indianamap_hawkins_ortho.png!)
    mb.box("roof_epdm_dark", eu0 + 0.44, eu1 - 0.44, ev0 + 0.44, ev1 - 0.44, 41.50, 41.80)
    mb.box("limestone", eu0 - 0.06, eu1 + 0.06, ev0 - 0.06, ev0 + 0.46, ez_top + 0.01, ez_top + 0.22)
    mb.box("limestone", eu0 - 0.06, eu1 + 0.06, ev1 - 0.46, ev1 + 0.06, ez_top + 0.01, ez_top + 0.22)
    mb.box("limestone", eu0 - 0.06, eu0 + 0.46, ev0 + 0.47, ev1 - 0.47, ez_top + 0.01, ez_top + 0.22)
    mb.box("limestone", eu1 - 0.46, eu1 + 0.06, ev0 + 0.47, ev1 - 0.47, ez_top + 0.01, ez_top + 0.22)
    # Distinctive north-central cluster of small white skylight/equipment curbs + round exhaust fan matching aerial ortho!
    for (cu, cv) in ((10.2, -12.0), (11.6, -12.0), (13.0, -12.0), (10.2, -14.2), (11.6, -14.2),
                     (13.0, -14.2), (14.8, -13.2), (16.4, -14.8), (18.0, -14.8), (16.2, -16.8)):
        mb.box("alum_louver", cu - 0.48, cu + 0.48, cv - 0.36, cv + 0.36, 41.81, 42.32)
    mb.cyl_z("steel_galv", 15.2, -22.5, 0.78, 41.81, 42.65, segs=14)
    for dv in (-5.0, -16.0, -28.0, -40.0, -51.0):
        mb.box("alum_louver", eu1 - 0.90, eu1 - 0.50, dv - 0.28, dv + 0.28, 41.81, 42.02)

    # =====================================================================
    # ZONE C — CENTRAL ELEVATOR CORE TOWER (u in [-7.48, +7.66], v in [-1.50, +8.24], z=0..41.38)
    #          + NORTH ELEVATOR SHAFT PROJECTION (u in [-2.85, +3.02], v in [+8.24, +11.80])
    #          + 1-STORY SOUTH MAIN LOBBY PAVILION (v in [-8.77, -1.50], z=0..4.30)
    # =====================================================================
    cu0, cu1 = -7.48, 7.66
    cz_top = 41.20
    # 3A. South Wall of Central Core Tower (v = -1.50, z = 4.30..cz_top; 3 vertical window columns on F2..F12 per sv_14!)
    c_south_cs = [-3.60, 0.08, 3.76]
    c_south_pils = [-5.44, -1.76, 1.92, 5.60]
    ops_c_south = res_openings(c_south_cs, 1.68, range(1, 12))
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', -1.50, T_EXT, cu0 + 0.02, cu1 - 0.02, 4.30, cz_top, ops_c_south, inward_sign=1)
    for (s0, s1, z0, z1) in ops_c_south:
        add_window_unit(mb, 'v', -1.50, 1, s0, s1, z0, z1, "alum_silver", cols=3, rows=1)
    add_pilasters('v', -1.50, -1, c_south_pils, 4.31, 36.40)
    add_belt('v', -1.50, -1, cu0 + 0.02, cu1 - 0.02, 36.42, 36.64)
    # West wall of Central Core rising above 10-story West Wing (u = -7.48, v in [-1.50, +8.24], z = 32.26..cz_top — seals roof step watertight!)
    mb.box("brick", cu0, cu0 + T_EXT, -1.50, 8.24, 32.26, cz_top)
    # Exact 0.93m GIS v07->v08 brick return closing Central Core North (v=8.24) to East Wing North (v=7.31) watertight!
    mb.box("brick", cu1 - T_EXT, cu1, 7.31, 8.24, 0.00, cz_top)
    add_belt('u', cu1, 1, 7.45, 8.21, 4.02, 4.30)
    add_belt('v', 8.24, 1, cu0 + 0.05, -2.90, 4.02, 4.30)
    add_belt('v', 8.24, 1, 3.07, cu1 - 0.05, 4.02, 4.30)

    # 3B. North Wall of Central Core (v = +8.24, left/right of elevator shaft bulge + rear entrance exit!)
    ops_c_nl = res_openings([-5.20], 1.55, range(1, 12)) + [(-6.20, -4.00, 0.00, 3.00)]
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', 8.24, T_EXT, cu0 + 0.02, -2.85, 0.00, cz_top, ops_c_nl, inward_sign=-1)
    for (s0, s1, z0, z1) in ops_c_nl:
        if z0 < 0.1:
            add_door_pair(mb, 'v', 8.24, -1, s0, s1, 0.00, 2.24, 3.00, "alum_bronze")
            mb.box("concrete_arch", s0 - 0.35, s1 + 0.35, 8.26, 9.60, 3.12, 3.34)
        else:
            add_window_unit(mb, 'v', 8.24, -1, s0, s1, z0, z1, "alum_silver", cols=2, rows=1)
    ops_c_nr = res_openings([5.35], 1.55, range(1, 12)) + [(4.40, 6.30, 1.05, 2.85)]
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', 8.24, T_EXT, 3.02, cu1 - 0.02, 0.00, cz_top, ops_c_nr, inward_sign=-1)
    for (s0, s1, z0, z1) in ops_c_nr:
        add_window_unit(mb, 'v', 8.24, -1, s0, s1, z0, z1, "alum_bronze" if z0 < 4.0 else "alum_silver", cols=2, rows=1)
    # North Elevator Shaft Projection (u in [-2.85, +3.02], v in [+8.24, +11.80], z = 0..cz_top!)
    mb.box("brick", -2.85, 3.02, 11.40, 11.80, 0.00, cz_top)
    mb.box("brick", -2.85, -2.45, 8.25, 11.39, 0.00, cz_top)
    mb.box("brick", 2.62, 3.02, 8.25, 11.39, 0.00, cz_top)
    add_belt('v', 11.80, 1, -2.85, 3.02, 4.02, 4.30)

    # Central Core Light-Gray Flat Roof + Limestone Coping + Triangular Steel Cellular Antenna Mast Rack (indianamap_hawkins_ortho.png!)
    mb.box("roof_tpo_light", cu0 + 0.44, cu1 - 0.44, -1.06, 7.80, 40.65, 40.92)
    mb.box("roof_tpo_light", -2.42, 2.58, 7.82, 11.36, 40.65, 40.92)
    mb.box("limestone", cu0 - 0.04, cu1 + 0.04, -1.56, -1.06, cz_top + 0.01, cz_top + 0.20)
    mb.box("limestone", cu0 - 0.04, cu0 + 0.44, -1.05, 8.28, cz_top + 0.01, cz_top + 0.20)
    mb.box("limestone", cu1 - 0.44, cu1 + 0.04, -1.05, 8.28, cz_top + 0.01, cz_top + 0.20)
    mb.box("limestone", cu0 + 0.45, -2.86, 7.82, 8.28, cz_top + 0.01, cz_top + 0.20)
    mb.box("limestone", 3.03, cu1 - 0.45, 7.82, 8.28, cz_top + 0.01, cz_top + 0.20)
    mb.box("limestone", -2.90, 3.08, 11.38, 11.86, cz_top + 0.01, cz_top + 0.20)
    mb.box("limestone", -2.90, -2.42, 8.29, 11.37, cz_top + 0.01, cz_top + 0.20)
    mb.box("limestone", 2.58, 3.08, 8.29, 11.37, cz_top + 0.01, cz_top + 0.20)
    # Triangular galvanized steel rooftop cellular/comm antenna frame matching aerial ortho (within 42.72m envelope!)
    ant_pts = [(-2.6, 5.2), (2.6, 5.2), (0.0, 2.0)]
    for (au, av) in ant_pts:
        mb.cyl_z("steel_galv", au, av, 0.075, 40.93, 42.68, segs=8)
        mb.box("alum_louver", au - 0.14, au + 0.14, av - 0.14, av + 0.14, 41.70, 42.58)
    for i in range(3):
        p0, p1 = ant_pts[i], ant_pts[(i + 1) % 3]
        for rz in (41.35, 41.95, 42.45):
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            L = math.hypot(dx, dy)
            nx, ny = -dy / L * 0.035, dx / L * 0.035
            mb.quad_3d("steel_galv", (p0[0] - nx, p0[1] - ny, rz), (p1[0] - nx, p1[1] - ny, rz),
                       (p1[0] + nx, p1[1] + ny, rz + 0.06), (p0[0] + nx, p0[1] + ny, rz + 0.06))

    # 3C. 1-Story Central Main Entrance Lobby Pavilion (u in [-7.48, +7.66], v in [-8.77, -1.50], z = 0..4.30)
    # Recessed full-height bronze-framed curtainwall + twin automatic glazed double entry doors under canopy!
    ops_lob_s = [(-6.40, -2.60, 0.05, 3.40), (-2.20, 2.30, 0.00, 3.40), (2.70, 6.50, 0.05, 3.40)]
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', -8.77, T_EXT, cu0 + 0.02, cu1 - 0.02, 0.00, 4.02, ops_lob_s, inward_sign=1, add_reveals=False)
    add_door_pair(mb, 'v', -8.77, 1, -2.20, 0.02, 0.00, 2.35, 3.40, "alum_bronze")
    add_door_pair(mb, 'v', -8.77, 1, 0.08, 2.30, 0.00, 2.35, 3.40, "alum_bronze")
    add_window_unit(mb, 'v', -8.77, 1, -6.40, -2.60, 0.05, 3.40, "alum_bronze", cols=3, rows=2, sill_stone=False)
    add_window_unit(mb, 'v', -8.77, 1, 2.70, 6.50, 0.05, 3.40, "alum_bronze", cols=3, rows=2, sill_stone=False)
    # 1-Story Lobby Light-Gray Roof Deck & Limestone Fascia (indianamap_hawkins_ortho.png!)
    mb.box("roof_tpo_light", cu0 + 0.42, cu1 - 0.42, -8.35, -1.52, 3.92, 4.14)
    mb.box("limestone", cu0 - 0.02, cu1 + 0.02, -8.84, -8.36, 4.03, 4.30)
    mb.cyl_z("steel_galv", -2.2, -5.2, 0.28, 4.15, 4.65, segs=10)
    mb.cyl_z("steel_galv", 2.4, -5.2, 0.28, 4.15, 4.65, segs=10)

    # =====================================================================
    # ZONE P — ICONIC MID-CENTURY MODERN CURVED CONCRETE PORTE-COCHERE CANOPY
    #          EXACT 36-VERTEX GIS FID 83 ARC (v19..v58, z = 0..3.94 m, sv_08/11/02!)
    # =====================================================================
    # Sweeping sculpted flat concrete roof slab (z = 3.56..3.84 m) + dark bronze edge fascia (z = 3.845..3.94 m)
    mb.prism_uv("concrete_arch", CANOPY_POLY, 3.56, 3.84, smooth_sides=False)
    # Crisp dark anodized bronze fascia rim offset 25mm proud of canopy edge (0 coplanar w/ roof_tpo_light!)
    n_cp = len(CANOPY_POLY)
    for i in range(n_cp):
        p0, p1 = CANOPY_POLY[i], CANOPY_POLY[(i + 1) % n_cp]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 0.05:
            continue
        nx, ny = -dy / L * 0.028, dx / L * 0.028
        mb.quad_3d("alum_bronze", (p0[0] + nx, p0[1] + ny, 3.846), (p1[0] + nx, p1[1] + ny, 3.846),
                   (p1[0] + nx, p1[1] + ny, 3.94), (p0[0] + nx, p0[1] + ny, 3.94))
    mb.prism_uv("roof_tpo_light", CANOPY_POLY, 3.848, 3.91, smooth_sides=False)

    # 7 Sculptural Mid-Century Flared Concrete Mushroom/Arch Piers Supporting Curved Canopy (sv_08 & sv_11!)
    canopy_piers = [
        (-14.6, -12.4, 0.0),
        (-9.4, -13.0, -0.25),
        (-4.8, -15.4, -0.65),
        (-0.8, -19.2, -1.05),
        (1.0, -23.8, -1.35),
        (1.8, -29.2, -1.52),
        (0.15, -11.4, 0.0),
    ]
    for (pu, pv, ang) in canopy_piers:
        ca, sa = math.cos(ang), math.sin(ang)
        # Tapered concrete column base -> graceful flared haunched capital meeting soffit at z=3.555!
        tiers = [
            (0.010, 0.34, 0.24),
            (2.25,  0.38, 0.26),
            (2.85,  0.62, 0.34),
            (3.25,  1.05, 0.44),
            (3.555, 1.48, 0.56),
        ]
        bm_c = mb._bm("concrete_arch")
        rings = []
        for (tz, rx, ry) in tiers:
            rpts = []
            for k in range(12):
                a = 2.0 * math.pi * k / 12.0
                lu, lv = rx * math.cos(a), ry * math.sin(a)
                rpts.append(bm_c.verts.new(to_world(pu + lu * ca - lv * sa, pv + lu * sa + lv * ca, tz)))
            rings.append(rpts)
        bm_c.faces.new(list(reversed(rings[0])))
        bm_c.faces.new(rings[-1])
        for ti in range(len(rings) - 1):
            for k in range(12):
                kn = (k + 1) % 12
                f = bm_c.faces.new([rings[ti][k], rings[ti][kn], rings[ti + 1][kn], rings[ti + 1][k]])
                f.smooth = True
        # Warm recessed circular soffit LED downlight beside each canopy pier (strictly 14mm clear of soffit -> 0 coplanar!)
        mb.cyl_z("sconce_warm", pu + 0.85 * ca, pv + 0.85 * sa, 0.16, 3.524, 3.544, segs=12)

    # Low stone/concrete entry plaza benches & sidewalk pad beneath the main entrance lobby
    mb.box("concrete_arch", -7.20, 7.40, -13.20, -8.82, 0.010, 0.08)
    for (bu, bv) in ((-4.8, -9.8), (4.8, -9.8)):
        mb.box("limestone", bu - 0.90, bu + 0.90, bv - 0.28, bv + 0.28, 0.42, 0.49)
        mb.box("concrete_arch", bu - 0.72, bu - 0.54, bv - 0.22, bv + 0.22, 0.086, 0.415)
        mb.box("concrete_arch", bu + 0.54, bu + 0.72, bv - 0.22, bv + 0.22, 0.086, 0.415)

    mb.finalize()


# ---------------------------------------------------------------------------
# 6. WALKABLE MULTI-LEVEL INTERIOR + 100% NATIVE ARCHITECTURAL LIGHTING
# ---------------------------------------------------------------------------
def add_native_area_light(coll, name, u, v, z, size_u, size_v, energy=180.0, color=(1.0, 0.96, 0.90)):
    """Native interior architectural fill light inside Asset collection (invisible to camera/glossy/transmission)."""
    ld = bpy.data.lights.new(name=name, type='AREA')
    ld.shape = 'RECTANGLE'
    ld.size = size_u
    ld.size_y = size_v
    ld.energy = energy
    ld.color = color
    ld.spread = math.radians(135.0)
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.location = to_world(u, v, z)
    lo.rotation_euler = (0.0, 0.0, THETA)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    coll.objects.link(lo)
    return lo


def build_interior(coll):
    mb = MeshBuilder("HAWK_Int", coll)

    # -------------------------------------------------------------------
    # INTERIOR ARCHITECTURAL HELPERS (ALL 0 COPLANAR, CODE-COMPLIANT!)
    # -------------------------------------------------------------------
    def int_wall(axis, pos, s0, s1, z0, z1, doors=(), mat="plaster_wall", add_baseboard=True):
        t = T_INT
        zb = z0 + (0.048 if z0 < 0.1 else 0.008)
        zt = z1 - 0.008
        sa_w, sb_w = s0 + 0.11, s1 - 0.11
        if sb_w <= sa_w + 0.05:
            return
        ops = [(d0, d1, zb, min(zt - 0.12, zb + 2.16)) for (d0, d1) in doors]
        add_wall_with_openings(mb, mat, None, axis, pos - 0.5 * t, t, sa_w, sb_w, zb, zt, ops,
                               inward_sign=1, add_lining=False, add_reveals=False)
        if add_baseboard:
            bb_segs = []
            cur = sa_w + 0.02
            for (d0, d1) in sorted(doors):
                if d0 - 0.02 > cur + 0.06:
                    bb_segs.append((cur, d0 - 0.02))
                cur = max(cur, d1 + 0.02)
            if sb_w - 0.02 > cur + 0.06:
                bb_segs.append((cur, sb_w - 0.02))
            for (ba, bb) in bb_segs:
                for side in (-1, 1):
                    bp = pos + side * (0.5 * t + 0.008)
                    p0, p1 = min(bp, bp + side * 0.014), max(bp, bp + side * 0.014)
                    if axis == 'u':
                        mb.box("baseboard", p0, p1, ba, bb, zb + 0.008, zb + 0.105)
                    else:
                        mb.box("baseboard", ba, bb, p0, p1, zb + 0.008, zb + 0.105)
        for (d0, d1) in doors:
            da, db = d0 + 0.008, d1 - 0.008
            dw = db - da
            if dw > 2.20:
                if axis == 'u':
                    mb.box("walnut", pos - 0.088, pos + 0.088, da, da + 0.045, zb + 0.006, zb + 2.15)
                    mb.box("walnut", pos - 0.088, pos + 0.088, db - 0.045, db, zb + 0.006, zb + 2.15)
                    mb.box("walnut", pos - 0.088, pos + 0.088, da + 0.05, db - 0.05, zb + 2.10, zb + 2.15)
                else:
                    mb.box("walnut", da, da + 0.045, pos - 0.088, pos + 0.088, zb + 0.006, zb + 2.15)
                    mb.box("walnut", db - 0.045, db, pos - 0.088, pos + 0.088, zb + 0.006, zb + 2.15)
                    mb.box("walnut", da + 0.05, db - 0.05, pos - 0.088, pos + 0.088, zb + 2.10, zb + 2.15)
            else:
                if axis == 'u':
                    mb.box("alum_bronze", pos - 0.086, pos + 0.086, da, da + 0.036, zb + 0.006, zb + 2.15)
                    mb.box("alum_bronze", pos - 0.086, pos + 0.086, db - 0.036, db, zb + 0.006, zb + 2.15)
                    mb.box("alum_bronze", pos - 0.086, pos + 0.086, da + 0.040, db - 0.040, zb + 2.10, zb + 2.15)
                else:
                    mb.box("alum_bronze", da, da + 0.036, pos - 0.086, pos + 0.086, zb + 0.006, zb + 2.15)
                    mb.box("alum_bronze", db - 0.036, db, pos - 0.086, pos + 0.086, zb + 0.006, zb + 2.15)
                    mb.box("alum_bronze", da + 0.040, db - 0.040, pos - 0.086, pos + 0.086, zb + 2.10, zb + 2.15)
                leaves = ((da + 0.044, 0.5 * (da + db) - 0.010), (0.5 * (da + db) + 0.010, db - 0.044)) if dw > 1.25 else ((da + 0.044, db - 0.044),)
                for (la, lb) in leaves:
                    if axis == 'u':
                        mb.box("walnut", pos - 0.022, pos + 0.022, la, lb, zb + 0.016, zb + 2.09)
                        mb.box("stainless", pos - 0.056, pos + 0.056, lb - 0.14, lb - 0.06, zb + 0.96, zb + 1.01)
                    else:
                        mb.box("walnut", la, lb, pos - 0.022, pos + 0.022, zb + 0.016, zb + 2.09)
                        mb.box("stainless", lb - 0.14, lb - 0.06, pos - 0.056, pos + 0.056, zb + 0.96, zb + 1.01)

    def led_bar(u0, u1, v0, v1, z_ceil):
        mb.box("hvac_white", u0 - 0.02, u1 + 0.02, v0 - 0.02, v1 + 0.02, z_ceil - 0.038, z_ceil - 0.014)
        mb.box("led_linear", u0, u1, v0, v1, z_ceil - 0.048, z_ceil - 0.030)

    def hvac_diffuser(uc, vc, z_ceil):
        mb.box("hvac_white", uc - 0.28, uc + 0.28, vc - 0.28, vc + 0.28, z_ceil - 0.028, z_ceil - 0.008)
        mb.box("steel_galv", uc - 0.20, uc + 0.20, vc - 0.20, vc + 0.20, z_ceil - 0.034, z_ceil - 0.024)

    def add_ergo_chair(uc, vc, z0, face_dir='+v', seat_mat="chair_black"):
        zb = z0 + (0.048 if z0 < 0.1 else 0.008)
        mb.cyl_z("steel_dark", uc, vc, 0.030, zb + 0.06, zb + 0.42, segs=10)
        for k in range(5):
            a = 2.0 * math.pi * k / 5.0
            ru, rv = uc + 0.23 * math.cos(a), vc + 0.23 * math.sin(a)
            mb.cyl_z("steel_dark", ru, rv, 0.022, zb + 0.004, zb + 0.052, segs=8)
            nx, ny = -math.sin(a) * 0.016, math.cos(a) * 0.016
            mb.quad_3d("steel_dark", (uc - nx, vc - ny, zb + 0.050), (ru - nx, rv - ny, zb + 0.040),
                       (ru + nx, rv + ny, zb + 0.060), (uc + nx, vc + ny, zb + 0.070))
        mb.cyl_z(seat_mat, uc, vc, 0.22, zb + 0.425, zb + 0.472, segs=16)
        bx, by = {'+v': (0, -1), '-v': (0, 1), '+u': (-1, 0), '-u': (1, 0)}[face_dir]
        tx, ty = -by, bx
        bm_s = mb._bm(seat_mat)
        for k in range(6):
            f0, f1 = -1.0 + 2.0 * k / 6.0, -1.0 + 2.0 * (k + 1) / 6.0
            t0, t1 = 0.20 * f0, 0.20 * f1
            bow0, bow1 = 0.026 * (1.0 - f0 * f0), 0.026 * (1.0 - f1 * f1)
            p00 = (uc + bx * (0.20 + bow0) + tx * t0, vc + by * (0.20 + bow0) + ty * t0, zb + 0.50)
            p10 = (uc + bx * (0.20 + bow1) + tx * t1, vc + by * (0.20 + bow1) + ty * t1, zb + 0.50)
            p11 = (uc + bx * (0.26 + bow1) + tx * t1, vc + by * (0.26 + bow1) + ty * t1, zb + 0.85)
            p01 = (uc + bx * (0.26 + bow0) + tx * t0, vc + by * (0.26 + bow0) + ty * t0, zb + 0.85)
            q00, q10 = (p00[0] + bx * 0.026, p00[1] + by * 0.026, p00[2]), (p10[0] + bx * 0.026, p10[1] + by * 0.026, p10[2])
            q11, q01 = (p11[0] + bx * 0.026, p11[1] + by * 0.026, p11[2]), (p01[0] + bx * 0.026, p01[1] + by * 0.026, p01[2])
            vs = [bm_s.verts.new(to_world(*pt)) for pt in (p00, p10, p11, p01, q00, q10, q11, q01)]
            for idxs in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (2, 6, 7, 3), (1, 5, 6, 2), (3, 7, 4, 0)):
                bm_s.faces.new([vs[i] for i in idxs])
        mb.cyl_z("steel_dark", uc + bx * 0.23, vc + by * 0.23, 0.018, zb + 0.40, zb + 0.66, segs=8)

    def add_wood_dorm_chair(uc, vc, z0, face_dir='+u'):
        """Mid-century Purdue oak/walnut dorm desk chair w/ contoured curved oak backrest (HAWK_single_desk.jpg!)."""
        zb = z0 + (0.048 if z0 < 0.1 else 0.008)
        bx, by = {'+v': (0, -1), '-v': (0, 1), '+u': (-1, 0), '-u': (1, 0)}[face_dir]
        tx, ty = -by, bx
        # 4 tapered oak frame legs
        for sb in (-0.19, 0.19):
            for st in (-0.19, 0.19):
                lu, lv = uc + bx * sb + tx * st, vc + by * sb + ty * st
                zh = zb + (0.82 if sb > 0 else 0.44)
                mb.cyl_z("oak_wood", lu, lv, 0.017, zb + 0.004, zh, segs=8)
        # Cushioned dark seat + 6-segment contoured curved oak backrest
        mb.box("chair_black", uc - 0.205, uc + 0.205, vc - 0.205, vc + 0.205, zb + 0.442, zb + 0.486)
        bm_o = mb._bm("oak_wood")
        for k in range(6):
            f0, f1 = -1.0 + 2.0 * k / 6.0, -1.0 + 2.0 * (k + 1) / 6.0
            t0, t1 = 0.205 * f0, 0.205 * f1
            bow0, bow1 = 0.028 * (1.0 - f0 * f0), 0.028 * (1.0 - f1 * f1)
            p00 = (uc + bx * (0.178 + bow0) + tx * t0, vc + by * (0.178 + bow0) + ty * t0, zb + 0.62)
            p10 = (uc + bx * (0.178 + bow1) + tx * t1, vc + by * (0.178 + bow1) + ty * t1, zb + 0.62)
            p11 = (uc + bx * (0.202 + bow1) + tx * t1, vc + by * (0.202 + bow1) + ty * t1, zb + 0.81)
            p01 = (uc + bx * (0.202 + bow0) + tx * t0, vc + by * (0.202 + bow0) + ty * t0, zb + 0.81)
            q00, q10 = (p00[0] + bx * 0.022, p00[1] + by * 0.022, p00[2]), (p10[0] + bx * 0.022, p10[1] + by * 0.022, p10[2])
            q11, q01 = (p11[0] + bx * 0.022, p11[1] + by * 0.022, p11[2]), (p01[0] + bx * 0.022, p01[1] + by * 0.022, p01[2])
            vs = [bm_o.verts.new(to_world(*pt)) for pt in (p00, p10, p11, p01, q00, q10, q11, q01)]
            for idxs in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (2, 6, 7, 3), (1, 5, 6, 2), (3, 7, 4, 0)):
                f = bm_o.faces.new([vs[i] for i in idxs]); f.smooth = True

    def add_music_rehearsal_chair(uc, vc, z0, face_dir='+v'):
        """Slender contoured symphony/music rehearsal chair (tubular steel frame + rounded cushioned seat + curved back!)."""
        zb = z0 + (0.048 if z0 < 0.1 else 0.008)
        bx, by = {'+v': (0, -1), '-v': (0, 1), '+u': (-1, 0), '-u': (1, 0)}[face_dir]
        tx, ty = -by, bx
        # 4 slender dark tubular steel legs (splayed slightly for realistic music-chair silhouette)
        for sb in (-0.19, 0.19):
            for st in (-0.19, 0.19):
                lu, lv = uc + bx * sb + tx * st, vc + by * sb + ty * st
                zh = zb + (0.78 if sb > 0 else 0.43)
                mb.cyl_z("steel_dark", lu, lv, 0.012, zb + 0.004, zh, segs=8)
        # Rounded contoured upholstered seat cushion
        mb.cyl_z("chair_black", uc, vc, 0.215, zb + 0.432, zb + 0.480, segs=18)
        # 8-segment smooth curved ergonomic backrest
        bm_c = mb._bm("chair_black")
        for k in range(8):
            f0, f1 = -1.0 + 2.0 * k / 8.0, -1.0 + 2.0 * (k + 1) / 8.0
            t0, t1 = 0.21 * f0, 0.21 * f1
            bow0, bow1 = 0.042 * (1.0 - f0 * f0), 0.042 * (1.0 - f1 * f1)
            p00 = (uc + bx * (0.175 + bow0) + tx * t0, vc + by * (0.175 + bow0) + ty * t0, zb + 0.56)
            p10 = (uc + bx * (0.175 + bow1) + tx * t1, vc + by * (0.175 + bow1) + ty * t1, zb + 0.56)
            p11 = (uc + bx * (0.215 + bow1) + tx * t1, vc + by * (0.215 + bow1) + ty * t1, zb + 0.84)
            p01 = (uc + bx * (0.215 + bow0) + tx * t0, vc + by * (0.215 + bow0) + ty * t0, zb + 0.84)
            q00, q10 = (p00[0] + bx * 0.026, p00[1] + by * 0.026, p00[2]), (p10[0] + bx * 0.026, p10[1] + by * 0.026, p10[2])
            q11, q01 = (p11[0] + bx * 0.026, p11[1] + by * 0.026, p11[2]), (p01[0] + bx * 0.026, p01[1] + by * 0.026, p01[2])
            vs = [bm_c.verts.new(to_world(*pt)) for pt in (p00, p10, p11, p01, q00, q10, q11, q01)]
            for idxs in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (2, 6, 7, 3), (1, 5, 6, 2), (3, 7, 4, 0)):
                f = bm_c.faces.new([vs[i] for i in idxs]); f.smooth = True

    def add_community_restroom(u0, u1, v0, v1, zf, zc, ext_win_side='south'):
        """Complete residential floor community restroom: ceramic tile, 3 floor-pilastered toilet stalls, recessed vanity sinks & mirrors — 100% clear of exterior windows!"""
        zb = zf + (0.048 if zf < 0.1 else 0.008)
        mb.box("tile_restroom", u0 + 0.08, u1 - 0.08, v0 + 0.08, v1 - 0.08, zb + 0.002, zb + 0.012)
        # Keep exterior window wall 100% clear! Put vanity on solid opposite interior wall & 3 toilet stalls along interior side wall!
        if ext_win_side == 'south':
            v_van0, v_van1 = v1 - 0.68, v1 - 0.10
            vm_m, vf_fauc = v1 - 0.12, v1 - 0.22
            st_v0, st_v1 = v0 + 1.10, v1 - 1.05
            st_u_wall, st_u_front, u_dir = u0 + 0.12, u0 + 1.55, 1
        else:  # ext_win_side == 'north'
            v_van0, v_van1 = v0 + 0.10, v0 + 0.68
            vm_m, vf_fauc = v0 + 0.12, v0 + 0.22
            st_v0, st_v1 = v0 + 1.05, v1 - 1.10
            st_u_wall, st_u_front, u_dir = u1 - 0.12, u1 - 1.55, -1
        # 3 floor-pilastered toilet stalls along solid interior side wall
        n_stalls = 3
        sw = (st_v1 - st_v0) / n_stalls
        for k in range(n_stalls + 1):
            sv = st_v0 + k * sw
            mb.box("stainless", st_u_front - 0.035, st_u_front + 0.035, sv - 0.035, sv + 0.035, zb + 0.014, zb + 2.12)
            if 0 < k < n_stalls:
                mb.box("alum_silver", min(st_u_wall, st_u_front) + 0.04, max(st_u_wall, st_u_front) - 0.04, sv - 0.018, sv + 0.018, zb + 0.30, zb + 1.88)
        mb.box("stainless", st_u_front - 0.025, st_u_front + 0.025, st_v0 - 0.02, st_v1 + 0.02, zb + 2.08, zb + 2.14)
        for k in range(n_stalls):
            sv0 = st_v0 + k * sw
            svc = sv0 + 0.5 * sw
            mb.box("alum_silver", st_u_front - 0.016, st_u_front + 0.016, sv0 + 0.10, sv0 + sw - 0.10, zb + 0.32, zb + 1.86)
            tu_t = st_u_wall + u_dir * 0.18
            tu_b = st_u_wall + u_dir * 0.48
            mb.box("laminate_white", min(st_u_wall + u_dir * 0.06, tu_t), max(st_u_wall + u_dir * 0.06, tu_t), svc - 0.20, svc + 0.20, zb + 0.42, zb + 0.84)
            mb.cyl_z("laminate_white", tu_b, svc, 0.19, zb + 0.016, zb + 0.42, segs=14)
            mb.cyl_z("steel_dark", tu_b, svc, 0.12, zb + 0.422, zb + 0.432, segs=12)
        # Multi-sink vanity counter along solid interior wall (walnut cabinet w/ doors/pulls + granite counter + 3 recessed oval basins + curved faucets + framed glossy mirror!)
        u_va = u0 + 2.60 if ext_win_side == 'south' else u0 + 0.35
        u_vb = u1 - 0.20 if ext_win_side == 'south' else u1 - 2.10
        mb.box("walnut", u_va + 0.04, u_vb - 0.04, v_van0 + 0.04, v_van1 - 0.04, zb + 0.016, zb + 0.82)
        mb.box("granite_desk", u_va, u_vb, v_van0, v_van1, zb + 0.825, zb + 0.875)
        vc_van = 0.5 * (v_van0 + v_van1)
        v_cab_front = v_van0 + 0.030 if ext_win_side == 'south' else v_van1 - 0.030
        v_spout_dir = -1 if ext_win_side == 'south' else 1
        for k in range(3):
            su_s = u_va + 0.62 + k * ((u_vb - u_va - 1.24) / 2.0)
            mb.cyl_z("laminate_white", su_s, vc_van, 0.21, zb + 0.877, zb + 0.892, segs=16)
            mb.cyl_z("steel_dark", su_s, vc_van, 0.14, zb + 0.894, zb + 0.902, segs=14)
            mb.cyl_z("stainless", su_s, vf_fauc, 0.015, zb + 0.878, zb + 1.07, segs=8)
            mb.box("stainless", su_s - 0.012, su_s + 0.012, min(vf_fauc, vf_fauc + v_spout_dir * 0.12),
                   max(vf_fauc, vf_fauc + v_spout_dir * 0.12), zb + 1.045, zb + 1.072)
            # Slim stainless cabinet pulls on vanity face
            mb.box("stainless", su_s - 0.08, su_s + 0.08, v_cab_front - 0.014, v_cab_front + 0.014, zb + 0.66, zb + 0.685)
        # Framed glossy stainless architectural mirror (bronze frame + polished mirror pane)
        mb.box("alum_bronze", u_va + 0.06, u_vb - 0.06, vm_m - 0.024, vm_m + 0.024, zb + 1.12, zb + 2.08)
        v_mir = vm_m + v_spout_dir * 0.028
        mb.box("stainless", u_va + 0.12, u_vb - 0.12, min(v_mir, v_mir + v_spout_dir * 0.008),
               max(v_mir, v_mir + v_spout_dir * 0.008), zb + 1.17, zb + 2.03)
        led_bar(u0 + 0.80, u1 - 0.80, 0.5 * (v0 + v1) - 0.10, 0.5 * (v0 + v1) + 0.10, zc)

    def add_lounge_armchair(uc, vc, z0, face_ang=0.0, mat="fabric_green"):
        zb0 = z0 + 0.008
        mb.cyl_z(mat, uc, vc, 0.39, zb0 + 0.16, zb0 + 0.43, segs=28)
        bm = mb._bm(mat)
        n_arc = 28
        a_start, a_end = face_ang + math.radians(58.0), face_ang + math.radians(302.0)
        r_in, r_out = 0.27, 0.43
        zb = zb0 + 0.434
        ring_ib, ring_ob, ring_it, ring_ot = [], [], [], []
        for k in range(n_arc + 1):
            a = a_start + (a_end - a_start) * k / n_arc
            ca, sa = math.cos(a), math.sin(a)
            t_mid = abs(k / n_arc - 0.5) * 2.0
            zt = zb0 + 0.80 - 0.20 * (t_mid ** 2)
            ring_ib.append(bm.verts.new(to_world(uc + r_in * ca, vc + r_in * sa, zb)))
            ring_ob.append(bm.verts.new(to_world(uc + r_out * ca, vc + r_out * sa, zb)))
            ring_it.append(bm.verts.new(to_world(uc + r_in * ca, vc + r_in * sa, zt)))
            ring_ot.append(bm.verts.new(to_world(uc + r_out * ca, vc + r_out * sa, zt)))
        for k in range(n_arc):
            for fverts in ([ring_ob[k], ring_ob[k + 1], ring_ot[k + 1], ring_ot[k]],
                           [ring_ib[k + 1], ring_ib[k], ring_it[k], ring_it[k + 1]],
                           [ring_it[k], ring_ot[k], ring_ot[k + 1], ring_it[k + 1]],
                           [ring_ob[k], ring_ib[k], ring_ib[k + 1], ring_ob[k + 1]]):
                f = bm.faces.new(fverts); f.smooth = True
        bm.faces.new([ring_ib[0], ring_ob[0], ring_ot[0], ring_it[0]])
        bm.faces.new([ring_ob[-1], ring_ib[-1], ring_it[-1], ring_ot[-1]])
        for ang in (0.6, 2.2, 3.8, 5.4):
            mb.cyl_z("walnut", uc + 0.27 * math.cos(ang), vc + 0.27 * math.sin(ang), 0.022, zb0 + 0.004, zb0 + 0.156, segs=8)

    def add_sofa(uc, vc, z0, axis='u', face_sign=1, mat="leather_tan", length=2.05):
        zb = z0 + (0.048 if z0 < 0.1 else 0.008)
        hl = 0.5 * length
        d = 0.42
        if axis == 'u':
            for lu in (uc - hl + 0.14, uc + hl - 0.14):
                for lv in (vc - d + 0.12, vc + d - 0.12):
                    mb.cyl_z("walnut", lu, lv, 0.026, zb + 0.004, zb + 0.15, segs=8)
            mb.box(mat, uc - hl + 0.13, uc + hl - 0.13, vc - d, vc + d, zb + 0.155, zb + 0.44)
            bv0, bv1 = (vc - d, vc - d + 0.20) if face_sign > 0 else (vc + d - 0.20, vc + d)
            mb.box(mat, uc - hl + 0.13, uc + hl - 0.13, bv0, bv1, zb + 0.445, zb + 0.84)
            mb.box(mat, uc - hl, uc - hl + 0.125, vc - d, vc + d, zb + 0.155, zb + 0.64)
            mb.box(mat, uc + hl - 0.125, uc + hl, vc - d, vc + d, zb + 0.155, zb + 0.64)
        else:
            for lv in (vc - hl + 0.14, vc + hl - 0.14):
                for lu in (uc - d + 0.12, uc + d - 0.12):
                    mb.cyl_z("walnut", lu, lv, 0.026, zb + 0.004, zb + 0.15, segs=8)
            mb.box(mat, uc - d, uc + d, vc - hl + 0.13, vc + hl - 0.13, zb + 0.155, zb + 0.44)
            bu0, bu1 = (uc - d, uc - d + 0.20) if face_sign > 0 else (uc + d - 0.20, uc + d)
            mb.box(mat, bu0, bu1, vc - hl + 0.13, vc + hl - 0.13, zb + 0.445, zb + 0.84)
            mb.box(mat, uc - d, uc + d, vc - hl, vc - hl + 0.125, zb + 0.155, zb + 0.64)
            mb.box(mat, uc - d, uc + d, vc + hl - 0.125, vc + hl, zb + 0.155, zb + 0.64)

    def add_indoor_ficus(uc, vc, z0):
        bm_p = mb._bm("alum_bronze")
        segs_p = 16
        v_bot = [bm_p.verts.new(to_world(uc + 0.20 * math.cos(2 * math.pi * k / segs_p),
                                         vc + 0.20 * math.sin(2 * math.pi * k / segs_p), z0 + 0.008)) for k in range(segs_p)]
        v_top = [bm_p.verts.new(to_world(uc + 0.26 * math.cos(2 * math.pi * k / segs_p),
                                         vc + 0.26 * math.sin(2 * math.pi * k / segs_p), z0 + 0.56)) for k in range(segs_p)]
        bm_p.faces.new(list(reversed(v_bot))); bm_p.faces.new(v_top)
        for k in range(segs_p):
            kn = (k + 1) % segs_p
            f = bm_p.faces.new([v_bot[k], v_bot[kn], v_top[kn], v_top[k]]); f.smooth = True
        mb.cyl_z("soil_dark", uc, vc, 0.23, z0 + 0.50, z0 + 0.545, segs=14)
        for (du, dv, zh) in ((0.0, 0.0, 1.38), (0.05, -0.05, 1.18), (-0.05, 0.05, 1.24)):
            mb.cyl_z("walnut", uc + du, vc + dv, 0.018, z0 + 0.52, z0 + zh, segs=6)
        for li in range(16):
            ang = li * 2.399963 + 0.25
            tier = li % 3
            zl = z0 + 0.72 + tier * 0.22 + (li // 6) * 0.06
            ca, sa = math.cos(ang), math.sin(ang)
            tx_l, ty_l = -sa * 0.09, ca * 0.09
            r_in, r_mid, r_tip = 0.04 + 0.04 * tier, 0.22 + 0.05 * (2 - tier), 0.36 + 0.08 * (2 - tier)
            mat_l = "leaf_green" if li % 2 == 0 else "leaf_olive"
            mb.quad_3d(mat_l, (uc + ca * r_in, vc + sa * r_in, zl),
                       (uc + ca * r_mid + tx_l, vc + sa * r_mid + ty_l, zl + 0.14),
                       (uc + ca * r_tip, vc + sa * r_tip, zl + 0.05),
                       (uc + ca * r_mid - tx_l, vc + sa * r_mid - ty_l, zl + 0.14))

    def add_soft_pillow(u0, u1, v0, v1, z0, z1):
        """Smooth-shaded rounded architectural pillow cushion (zero rigid brick blocks!)."""
        bm_p = mb._bm("bedding_white")
        uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        ru, rv = 0.5 * (u1 - u0), 0.5 * (v1 - v0)
        zm = 0.5 * (z0 + z1)
        rz = 0.5 * (z1 - z0)
        segs = 12
        rings_z = [(z0 + 0.004, 0.82), (zm, 1.00), (z1 - 0.014, 0.82), (z1, 0.42)]
        rings = []
        for (tz, sc) in rings_z:
            rpts = []
            for k in range(segs):
                a = 2.0 * math.pi * k / segs
                ca, sa = math.cos(a), math.sin(a)
                # Superellipse squircle shape for realistic pillow profile
                su = math.copysign(abs(ca) ** 0.65, ca) * ru * sc
                sv = math.copysign(abs(sa) ** 0.65, sa) * rv * sc
                rpts.append(bm_p.verts.new(to_world(uc + su, vc + sv, tz)))
            rings.append(rpts)
        bm_p.faces.new(list(reversed(rings[0])))
        f_top = bm_p.faces.new(rings[-1]); f_top.smooth = True
        for ti in range(len(rings) - 1):
            for k in range(segs):
                kn = (k + 1) % segs
                f = bm_p.faces.new([rings[ti][k], rings[ti][kn], rings[ti + 1][kn], rings[ti + 1][k]])
                f.smooth = True

    def add_hawkins_double_room(u_win, win_sign, v0, v1, zf, zc):
        """
        Authentic Hawkins Hall Double Room (exact match to HAWK_double_desk.jpg & HAWK_double_bed.jpg!):
        win_sign = +1 if room extends +u from exterior window wall (West side of wing), -1 if -u (East side).
        """
        zb = zf + (0.048 if zf < 0.1 else 0.008)
        vc = 0.5 * (v0 + v1)
        # Exterior window-wall brown rubber cove baseboard flanking the white HVAC unit
        bb_u0, bb_u1 = (u_win + 0.032, u_win + 0.048) if win_sign > 0 else (u_win - 0.048, u_win - 0.032)
        mb.box("baseboard", bb_u0, bb_u1, v0 + 0.12, vc - 0.72, zb + 0.008, zb + 0.105)
        mb.box("baseboard", bb_u0, bb_u1, vc + 0.72, v1 - 0.12, zb + 0.008, zb + 0.105)
        # 1) Continuous wall-to-wall mid-century walnut desk counter under the window (30" = 0.76m high!)
        u_w0 = u_win + win_sign * 0.06
        u_w1 = u_win + win_sign * 0.68
        du0, du1 = min(u_w0, u_w1), max(u_w0, u_w1)
        mb.box("walnut", du0, du1, v0 + 0.10, v1 - 0.10, zb + 0.72, zb + 0.765)
        # Open laptop + study binder on window desk!
        lu_c = 0.5 * (du0 + du1)
        mb.box("steel_dark", lu_c - 0.14, lu_c + 0.14, vc - 0.42, vc - 0.10, zb + 0.770, zb + 0.788)
        mb.box("screen_dark", lu_c - 0.14 if win_sign > 0 else lu_c + 0.10, lu_c - 0.10 if win_sign > 0 else lu_c + 0.14,
               vc - 0.42, vc - 0.10, zb + 0.790, zb + 1.00)
        mb.box("accent_sage", lu_c - 0.13, lu_c + 0.13, vc + 0.18, vc + 0.46, zb + 0.770, zb + 0.805)
        # White louvered HVAC fan-coil cabinet centered beneath window counter!
        u_hv0 = u_win + win_sign * 0.08
        u_hv1 = u_win + win_sign * 0.34
        mb.box("hvac_white", min(u_hv0, u_hv1), max(u_hv0, u_hv1), vc - 0.68, vc + 0.68, zb + 0.008, zb + 0.69)
        mb.box("steel_galv", min(u_hv0, u_hv1) - 0.016 if win_sign < 0 else max(u_hv0, u_hv1) + 0.006,
               min(u_hv0, u_hv1) - 0.006 if win_sign < 0 else max(u_hv0, u_hv1) + 0.016,
               vc - 0.58, vc + 0.58, zb + 0.08, zb + 0.24)
        # Support walnut legs under desk
        for lv in (vc - 0.80, vc + 0.80):
            mb.box("walnut", du0 + 0.06 if win_sign > 0 else du1 - 0.12,
                   du0 + 0.12 if win_sign > 0 else du1 - 0.06, lv - 0.025, lv + 0.025, zb + 0.006, zb + 0.715)
        # 2) Twin side-wall desk returns + 3-drawer walnut desk pedestals + 47" adjustable walnut wall bookcases w/ books!
        book_mats = ("accent_sage", "fabric_gold", "mattress_navy", "leather_tan")
        for side, vs in ((-1, v0 + 0.10), (1, v1 - 0.10)):
            u_s0 = u_win + win_sign * 0.69
            u_s1 = u_win + win_sign * 1.65
            su0, su1 = min(u_s0, u_s1), max(u_s0, u_s1)
            pv0, pv1 = (vs, vs + 0.58) if side < 0 else (vs - 0.58, vs)
            mb.box("walnut", su0, su1, pv0, pv1, zb + 0.72, zb + 0.765)
            u_p0 = u_win + win_sign * 1.15
            u_p1 = u_win + win_sign * 1.62
            mb.box("walnut", min(u_p0, u_p1), max(u_p0, u_p1), pv0 + 0.02, pv1 - 0.02, zb + 0.008, zb + 0.715)
            for dz in (0.14, 0.36, 0.58):
                mb.box("stainless", min(u_p0, u_p1) + 0.12, max(u_p0, u_p1) - 0.12,
                       pv1 + 0.005 if side < 0 else pv0 - 0.018, pv1 + 0.018 if side < 0 else pv0 - 0.005, zb + dz, zb + dz + 0.024)
            bv0, bv1 = (vs + 0.01, vs + 0.28) if side < 0 else (vs - 0.28, vs - 0.01)
            u_b0 = u_win + win_sign * 0.68
            u_b1 = u_win + win_sign * 1.56
            bu0, bu1 = min(u_b0, u_b1), max(u_b0, u_b1)
            mb.box("walnut", bu0, bu0 + 0.032, bv0, bv1, zb + 1.32, zb + 2.46)
            mb.box("walnut", bu1 - 0.032, bu1, bv0, bv1, zb + 1.32, zb + 2.46)
            for si_b, sz in enumerate((1.32, 1.68, 2.04, 2.42)):
                mb.box("walnut", bu0 + 0.034, bu1 - 0.034, bv0, bv1, zb + sz, zb + sz + 0.032)
                if si_b < 2:
                    for bi_k in range(5):
                        bku = bu0 + 0.10 + bi_k * 0.075
                        mb.box(book_mats[(bi_k + si_b) % 4], bku, bku + 0.045, bv0 + 0.04, bv1 - 0.04,
                               zb + sz + 0.036, zb + sz + 0.24 + (bi_k % 3) * 0.03)
            c_u = u_win + win_sign * 0.96
            c_v = (vs + 0.82) if side < 0 else (vs - 0.82)
            add_wood_dorm_chair(c_u, c_v, zf, face_dir='-u' if win_sign > 0 else '+u')
            # 3) Built-in walnut bed w/ folding cream vinyl bolster headboard + softened rounded pillow!
            u_bd0 = u_win + win_sign * 1.72
            u_bd1 = u_win + win_sign * 3.74
            bd0, bd1 = min(u_bd0, u_bd1), max(u_bd0, u_bd1)
            bbv0, bbv1 = (vs + 0.04, vs + 1.02) if side < 0 else (vs - 1.02, vs - 0.04)
            mb.box("walnut", bd0, bd1, bbv0, bbv1, zb + 0.16, zb + 0.34)
            for lu in (bd0 + 0.08, bd1 - 0.08):
                for lv in (bbv0 + 0.08, bbv1 - 0.08):
                    mb.box("walnut", lu - 0.035, lu + 0.035, lv - 0.035, lv + 0.035, zb + 0.006, zb + 0.156)
            mb.box("mattress_navy", bd0 + 0.04, bd1 - 0.04, bbv0 + 0.04, bbv1 - 0.04, zb + 0.344, zb + 0.52)
            mb.box("bedding_white", bd0 + 0.12, bd1 - 0.10, bbv0 + 0.08, bbv1 - 0.08, zb + 0.524, zb + 0.552)
            u_pw0 = u_win + win_sign * 1.84
            u_pw1 = u_win + win_sign * 2.30
            add_soft_pillow(min(u_pw0, u_pw1), max(u_pw0, u_pw1), bbv0 + 0.16, bbv1 - 0.16, zb + 0.556, zb + 0.685)
            hbv0, hbv1 = (vs + 0.02, vs + 0.14) if side < 0 else (vs - 0.14, vs - 0.02)
            mb.box("vinyl_cream", bd0 + 0.85, bd1 - 0.04, hbv0, hbv1, zb + 0.52, zb + 0.90)
            mb.box("walnut", bd0 + 0.02, bd0 + 0.83, hbv0, hbv1 + (0.08 if side < 0 else -0.08), zb + 0.72, zb + 0.76)
            sv0, sv1 = (vs + 0.02, vs + 0.12) if side < 0 else (vs - 0.12, vs - 0.02)
            mb.box("oak_wood", 0.5 * (bd0 + bd1) - 0.45, 0.5 * (bd0 + bd1) + 0.45, sv0, sv1, zb + 1.56, zb + 1.72)
            mb.box("sconce_warm", 0.5 * (bd0 + bd1) - 0.40, 0.5 * (bd0 + bd1) + 0.40,
                   sv0 + 0.015, sv1 - 0.015, zb + 1.53, zb + 1.555)
            u_dr0 = u_win + win_sign * 3.80
            u_dr1 = u_win + win_sign * 4.42
            dr0, dr1 = min(u_dr0, u_dr1), max(u_dr0, u_dr1)
            mb.box("walnut", dr0, dr1, pv0 + 0.02, pv1 - 0.02, zb + 0.008, zb + 0.78)
        u_lm = u_win + win_sign * 0.75
        led_bar(u_lm - 0.12, u_lm + 0.12, vc - 0.85, vc + 0.85, zc)
        led_bar(u_win + win_sign * 2.8 - 0.12, u_win + win_sign * 2.8 + 0.12, vc - 0.65, vc + 0.65, zc)

    def add_hawkins_single_room(u_win, win_sign, v0, v1, zf, zc):
        """Authentic Hawkins Hall Single Room (exact match to HAWK_single.jpg & HAWK_single_desk.jpg!)."""
        zb = zf + (0.048 if zf < 0.1 else 0.008)
        vc = 0.5 * (v0 + v1)
        bb_u0, bb_u1 = (u_win + 0.032, u_win + 0.048) if win_sign > 0 else (u_win - 0.048, u_win - 0.032)
        mb.box("baseboard", bb_u0, bb_u1, v0 + 0.12, vc - 0.62, zb + 0.008, zb + 0.105)
        mb.box("baseboard", bb_u0, bb_u1, vc + 0.62, v1 - 0.12, zb + 0.008, zb + 0.105)
        u_w0, u_w1 = u_win + win_sign * 0.06, u_win + win_sign * 0.68
        du0, du1 = min(u_w0, u_w1), max(u_w0, u_w1)
        mb.box("walnut", du0, du1, v0 + 0.10, v1 - 0.10, zb + 0.72, zb + 0.765)
        lu_c = 0.5 * (du0 + du1)
        mb.box("steel_dark", lu_c - 0.14, lu_c + 0.14, vc - 0.18, vc + 0.16, zb + 0.770, zb + 0.788)
        mb.box("screen_dark", lu_c - 0.14 if win_sign > 0 else lu_c + 0.10, lu_c - 0.10 if win_sign > 0 else lu_c + 0.14,
               vc - 0.18, vc + 0.16, zb + 0.790, zb + 1.00)
        u_hv0, u_hv1 = u_win + win_sign * 0.08, u_win + win_sign * 0.34
        mb.box("hvac_white", min(u_hv0, u_hv1), max(u_hv0, u_hv1), vc - 0.58, vc + 0.58, zb + 0.008, zb + 0.69)
        mb.box("steel_galv", min(u_hv0, u_hv1) - 0.016 if win_sign < 0 else max(u_hv0, u_hv1) + 0.006,
               min(u_hv0, u_hv1) - 0.006 if win_sign < 0 else max(u_hv0, u_hv1) + 0.016,
               vc - 0.48, vc + 0.48, zb + 0.08, zb + 0.24)
        u_bd0, u_bd1 = u_win + win_sign * 0.72, u_win + win_sign * 2.74
        bd0, bd1 = min(u_bd0, u_bd1), max(u_bd0, u_bd1)
        mb.box("walnut", bd0, bd1, v1 - 1.12, v1 - 0.14, zb + 0.16, zb + 0.34)
        mb.box("mattress_navy", bd0 + 0.04, bd1 - 0.04, v1 - 1.08, v1 - 0.18, zb + 0.344, zb + 0.52)
        mb.box("bedding_white", bd0 + 0.10, bd1 - 0.10, v1 - 1.04, v1 - 0.22, zb + 0.524, zb + 0.552)
        u_pw0, u_pw1 = u_win + win_sign * 0.84, u_win + win_sign * 1.30
        add_soft_pillow(min(u_pw0, u_pw1), max(u_pw0, u_pw1), v1 - 0.90, v1 - 0.34, zb + 0.556, zb + 0.685)
        mb.box("vinyl_cream", min(u_win + win_sign * 0.69, u_win + win_sign * 0.80),
               max(u_win + win_sign * 0.69, u_win + win_sign * 0.80), v1 - 1.08, v1 - 0.18, zb + 0.52, zb + 0.84)
        # Warm wood-valance bed sconce on right wall above single bed!
        mb.box("oak_wood", 0.5 * (bd0 + bd1) - 0.42, 0.5 * (bd0 + bd1) + 0.42, v1 - 0.22, v1 - 0.12, zb + 1.56, zb + 1.72)
        mb.box("sconce_warm", 0.5 * (bd0 + bd1) - 0.38, 0.5 * (bd0 + bd1) + 0.38, v1 - 0.20, v1 - 0.14, zb + 1.53, zb + 1.555)
        u_p0, u_p1 = u_win + win_sign * 0.72, u_win + win_sign * 2.15
        mb.box("walnut", min(u_p0, u_p1), max(u_p0, u_p1), v0 + 0.10, v0 + 0.66, zb + 0.72, zb + 0.765)
        u_dr0, u_dr1 = u_win + win_sign * 2.18, u_win + win_sign * 2.80
        mb.box("walnut", min(u_dr0, u_dr1), max(u_dr0, u_dr1), v0 + 0.12, v0 + 0.66, zb + 0.008, zb + 0.78)
        u_bk0, u_bk1 = u_win + win_sign * 0.78, u_win + win_sign * 1.66
        bu0, bu1 = min(u_bk0, u_bk1), max(u_bk0, u_bk1)
        mb.box("walnut", bu0, bu0 + 0.032, v0 + 0.11, v0 + 0.36, zb + 1.32, zb + 2.46)
        mb.box("walnut", bu1 - 0.032, bu1, v0 + 0.11, v0 + 0.36, zb + 1.32, zb + 2.46)
        book_mats = ("accent_sage", "fabric_gold", "mattress_navy", "leather_tan")
        for si_b, sz in enumerate((1.32, 1.68, 2.04, 2.42)):
            mb.box("walnut", bu0 + 0.034, bu1 - 0.034, v0 + 0.11, v0 + 0.36, zb + sz, zb + sz + 0.032)
            if si_b < 2:
                for bi_k in range(5):
                    bku = bu0 + 0.10 + bi_k * 0.075
                    mb.box(book_mats[(bi_k + si_b) % 4], bku, bku + 0.045, v0 + 0.14, v0 + 0.33,
                           zb + sz + 0.036, zb + sz + 0.24 + (bi_k % 3) * 0.03)
        add_wood_dorm_chair(u_win + win_sign * 1.20, v0 + 0.96, zf, face_dir='-v')
        led_bar(u_win + win_sign * 1.7 - 0.65, u_win + win_sign * 1.7 + 0.65, vc - 0.12, vc + 0.12, zc)

    # -------------------------------------------------------------------
    # MONOLITHIC-SOFFIT SWITCHBACK STAIRWELL BUILDER (3 STAIRWELLS, CODE-COMPLIANT!)
    # Floor landing at NORTH end so EVERY exterior window opens onto a 100% clear landing (0% soffit clipping!).
    # Top landing finishes flush with surrounding floor material (0 protruding concrete lip!).
    # -------------------------------------------------------------------
    def build_stairwell(u0, u1, v0, v1, n_floors, landing_depth=1.50, mid_depth=1.15, top_finish="vct_cream", corridor_side='-u'):
        uc = 0.5 * (u0 + u1)
        v_fl0 = v1 - landing_depth      # North floor landing: [v_fl0 .. v1]
        v_mid1 = v0 + mid_depth         # South mid-landing:   [v0 .. v_mid1]

        def monolithic_flight(ua, ub, va, vb, za, zb, n_st=9):
            bm = mb._bm("concrete_struct")
            soffit_d = 0.22
            dv = (vb - va) / n_st
            dz = (zb - za) / n_st
            prof = []
            for k in range(n_st):
                prof.append((va + k * dv, za + k * dz))
                prof.append((va + k * dv, za + (k + 1) * dz))
            prof.append((vb, zb))
            prof.append((vb, max(0.01, zb - soffit_d)))
            prof.append((va, max(0.01, za - soffit_d)))
            n = len(prof)
            v_a = [bm.verts.new(to_world(ua, pv, pz)) for (pv, pz) in prof]
            v_b = [bm.verts.new(to_world(ub, pv, pz)) for (pv, pz) in prof]
            if vb > va:
                bm.faces.new(list(reversed(v_a))); bm.faces.new(v_b)
                for i in range(n):
                    j = (i + 1) % n; bm.faces.new([v_a[i], v_a[j], v_b[j], v_b[i]])
            else:
                bm.faces.new(v_a); bm.faces.new(list(reversed(v_b)))
                for i in range(n):
                    j = (i + 1) % n; bm.faces.new([v_b[i], v_b[j], v_a[j], v_a[i]])
            # Dark contrasting anti-slip rubber stair nosings on every concrete tread!
            for k in range(n_st):
                zt_s = za + (k + 1) * dz
                vf_s = va + k * dv
                if dv > 0:
                    mb.box("nosing_dark", ua + 0.025, ub - 0.025, vf_s + 0.010, vf_s + 0.060, zt_s + 0.004, zt_s + 0.012)
                else:
                    mb.box("nosing_dark", ua + 0.025, ub - 0.025, vf_s - 0.060, vf_s - 0.010, zt_s + 0.004, zt_s + 0.012)

        for fl in range(n_floors):
            zf = FL_Z[fl] + (0.048 if fl == 0 else 0.008)
            znext = FL_Z[fl + 1]
            zm = 0.5 * (zf + znext)
            # Lower flight: West half runs SOUTH from North floor landing (v_fl0) to South mid-landing (v_mid1)
            monolithic_flight(u0 + 0.14, uc - 0.09, v_fl0, v_mid1, zf, zm, 9)
            # South mid-landing slab at z = zm (100% behind solid blank corner pier!)
            mb.box("concrete_struct", u0 + 0.14, u1 - 0.14, v0 + 0.12, v_mid1, zm - 0.24, zm)
            mb.box("nosing_dark", uc + 0.11, u1 - 0.16, v_mid1 - 0.055, v_mid1 - 0.005, zm + 0.004, zm + 0.012)
            # Upper flight: East half runs NORTH from South mid-landing (v_mid1) up to North floor landing (v_fl0)
            monolithic_flight(uc + 0.09, u1 - 0.14, v_mid1, v_fl0, zm, znext, 9)
            # North floor landing slab at z = FL_Z[fl] (skip fl=0 since ground foundation slab already covers floor 0!)
            if fl > 0:
                mb.box("concrete_struct", u0 + 0.14, u1 - 0.14, v_fl0, v1 - 0.12, FL_Z[fl] - 0.24, FL_Z[fl] - 0.024)
                mb.box("vct_cream", u0 + 0.16, u1 - 0.16, v_fl0 + 0.01, v1 - 0.14, FL_Z[fl] - 0.014, FL_Z[fl])
            mb.box("nosing_dark", u0 + 0.16, uc - 0.11, v_fl0 + 0.01, v_fl0 + 0.060, zf + 0.004, zf + 0.012)
            # Continuous stainless balusters & rails on both flights
            for step_k in range(10):
                t = step_k / 9.0
                pv_l = v_fl0 + t * (v_mid1 - v_fl0)
                pz_l = zf + t * (zm - zf)
                mb.cyl_z("stainless", uc - 0.07, pv_l, 0.014, pz_l + 0.01, pz_l + 0.94, segs=6)
                pv_u = v_mid1 + t * (v_fl0 - v_mid1)
                pz_u = zm + t * (znext - zm)
                mb.cyl_z("stainless", uc + 0.07, pv_u, 0.014, pz_u + 0.01, pz_u + 0.94, segs=6)
            for dr in (0.48, 0.94):
                mb.quad_3d("stainless", (uc - 0.085, v_fl0, zf + dr), (uc - 0.085, v_mid1, zm + dr),
                           (uc - 0.055, v_mid1, zm + dr + 0.035), (uc - 0.055, v_fl0, zf + dr + 0.035))
                mb.quad_3d("stainless", (uc + 0.055, v_mid1, zm + dr), (uc + 0.055, v_fl0, znext + dr),
                           (uc + 0.085, v_fl0, znext + dr + 0.035), (uc + 0.085, v_mid1, zm + dr + 0.035))
            mb.box("stainless", uc - 0.085, uc + 0.085, v_mid1 - 0.02, v_mid1 + 0.02, zm + 0.92, zm + 0.96)
            mb.box("led_linear", u0 + 0.40, u1 - 0.40, v_fl0 + 0.50, v_fl0 + 0.70, znext - 0.34, znext - 0.28)
        # Code-compliant continuous stainless guardrails along ALL exposed upper-floor shaft slab edges!
        u_rail = (u0 - 0.10) if corridor_side == '-u' else (u1 + 0.10)
        for fl_g in range(1, n_floors + 1):
            zg = FL_Z[fl_g]
            # South slab edge overlooking shaft void (v = v0 - 0.10)
            n_bu = max(7, int(((u1 - 0.08) - (u0 - 0.10)) / 0.36))
            for kb in range(n_bu + 1):
                bu = (u0 - 0.10) + kb * ((u1 - 0.08) - (u0 - 0.10)) / n_bu
                mb.cyl_z("stainless", bu, v0 - 0.10, 0.014, zg + 0.014, zg + 1.02, segs=6)
            for rz0, rz1 in ((0.014, 0.058), (0.36, 0.395), (0.69, 0.725), (1.00, 1.045)):
                mb.box("stainless", u0 - 0.115, u1 - 0.065, v0 - 0.12, v0 - 0.08, zg + rz0, zg + rz1)
            # Corridor-side slab edge overlooking shaft void (v = v0 - 0.10 .. v_fl0)
            n_bv = max(6, int((v_fl0 - (v0 - 0.10)) / 0.36))
            for kb in range(n_bv + 1):
                bv = (v0 - 0.10) + kb * (v_fl0 - (v0 - 0.10)) / n_bv
                mb.cyl_z("stainless", u_rail, bv, 0.014, zg + 0.014, zg + 1.02, segs=6)
            for rz0, rz1 in ((0.014, 0.058), (0.36, 0.395), (0.69, 0.725), (1.00, 1.045)):
                mb.box("stainless", u_rail - 0.02, u_rail + 0.02, v0 - 0.075, v_fl0 + 0.02, zg + rz0, zg + rz1)
        # Top floor North landing — 100% FLUSH w/ surrounding floor slab (zero raised concrete lip!) + closing guardrail over west descending flight!
        zf_top = FL_Z[n_floors]
        mb.box("concrete_struct", u0 + 0.14, u1 - 0.14, v_fl0, v1 - 0.12, zf_top - 0.26, zf_top - 0.024)
        mb.box(top_finish, u0 + 0.16, u1 - 0.16, v_fl0 + 0.01, v1 - 0.14, zf_top - 0.014, zf_top)
        for kb in range(7):
            bu = (u0 - 0.10) + kb * ((uc - 0.07) - (u0 - 0.10)) / 6.0
            mb.cyl_z("stainless", bu, v_fl0, 0.014, zf_top + 0.014, zf_top + 1.02, segs=6)
        for rz0, rz1 in ((0.014, 0.058), (0.36, 0.395), (0.69, 0.725), (1.00, 1.045)):
            mb.box("stainless", u0 - 0.10, uc - 0.06, v_fl0 - 0.02, v_fl0 + 0.02, zf_top + rz0, zf_top + rz1)

    # -------------------------------------------------------------------
    # 1. STRUCTURAL FLOOR SLABS & ACOUSTIC DROP CEILINGS (ALL 13 FLOORS!)
    #    Stairwell cutouts:
    #      SW1 (East Wing South): u in [18.2, 22.4], v in [-53.2, -47.4] (13 floors; North landing aligns 1:1 w/ Bay 0 window!)
    #      SW2 (East Wing North): u in [18.2, 22.4], v in [1.4, 6.4]     (13 floors)
    #      SW3 (West Wing North): u in [-23.9, -19.7], v in [32.6, 37.6] (10 floors)
    # -------------------------------------------------------------------
    # Ground floor continuous foundation slab (lifted to z=0.016..0.028 -> 0 z=0/0.010 coplanar!)
    for (u0, u1, v0, v1, fmat) in (
        (-24.08, -7.94, -6.64, 38.30, "vct_cream"),     # West Wing Ground
        (-7.90, 8.10, -8.30, 7.78, "terrazzo"),         # Central Lobby & Core Ground
        (8.14, 22.52, -56.78, 6.84, "vct_cream"),       # East Wing Ground
    ):
        mb.box("concrete_struct", u0, u1, v0, v1, 0.016, 0.028)
        mb.box(fmat, u0 + 0.01, u1 - 0.01, v0 + 0.01, v1 - 0.01, 0.032, 0.044)

    # Ground floor ceiling (z = 3.45 m)
    for (u0, u1, v0, v1) in (
        (-24.00, -8.00, -6.58, 32.50),   # West Wing clear of SW3
        (-19.60, -8.00, 32.52, 38.22),
        (-7.88, 8.08, -8.24, 7.72),      # Central Lobby
        (8.18, 18.10, -56.70, 6.76),     # East Wing west half
        (18.12, 22.46, -56.70, -53.30),  # East Wing south of SW1
        (18.12, 22.46, -47.30, 1.30),    # East Wing between SW1 & SW2
    ):
        mb.box("ceiling_act", u0, u1, v0, v1, 3.45, 3.51)

    # Upper floor slabs & acoustic ceilings (Floors 2..13 -> fl = 1..12)
    for fl in range(1, 13):
        zf = FL_Z[fl]
        zc = zf + 2.52
        # West Wing (Floors 2..10 -> fl = 1..9)
        if fl <= 9:
            # Split cleanly around SW3 (u=[-23.9,-19.7], v=[32.6,37.6])
            for (su0, su1, sv0, sv1) in (
                (-24.08, -7.94, -6.64, 32.54),
                (-19.64, -7.94, 32.58, 38.30),
                (-24.08, -19.68, 37.64, 38.30),
            ):
                mb.box("concrete_struct", su0, su1, sv0, sv1, zf - 0.26, zf - 0.024)
                mb.box("vct_cream", su0 + 0.01, su1 - 0.01, sv0 + 0.01, sv1 - 0.01, zf - 0.014, zf)
                mb.box("ceiling_act", su0 + 0.04, su1 - 0.04, sv0 + 0.04, sv1 - 0.04, zc, zc + 0.045)
        # Central Core (Floors 2..13 -> fl = 1..12, v in [-1.04, +7.78])
        mb.box("concrete_struct", -7.90, 8.10, -1.04, 7.78, zf - 0.26, zf - 0.024)
        mb.box("carpet_slate", -7.88, 8.08, -1.02, 7.76, zf - 0.014, zf)
        mb.box("ceiling_act", -7.84, 8.04, -0.98, 7.70, zc, zc + 0.045)
        # East Wing (Floors 2..13 -> fl = 1..12, split cleanly around SW1 & SW2; TOP FLOOR fl=12 ceiling closes SOLID over stairwells!)
        for (su0, su1, sv0, sv1) in (
            (8.14, 18.14, -56.78, 6.84),
            (18.18, 22.52, -56.78, -53.26),
            (18.18, 22.52, -47.34, 1.34),
            (18.18, 22.52, 6.44, 6.84),
        ):
            mb.box("concrete_struct", su0, su1, sv0, sv1, zf - 0.26, zf - 0.024)
            fmat = "carpet_slate" if (fl == 12 and sv0 < -40.0) else "vct_cream"
            mb.box(fmat, su0 + 0.01, su1 - 0.01, sv0 + 0.01, sv1 - 0.01, zf - 0.014, zf)
            if fl < 12:
                mb.box("ceiling_act", su0 + 0.04, su1 - 0.04, sv0 + 0.04, sv1 - 0.04, zc, zc + 0.045)
        if fl == 12:
            # Continuous solid top-floor acoustic ceiling covering ALL of Floor 13 including over SW1 & SW2 (zero black ceiling hole!)
            mb.box("ceiling_act", 8.18, 22.48, -56.74, 6.80, zc, zc + 0.045)

    # Build all 3 full-height monolithic-soffit stairwells (exact OEP: 2 East Wing, 1 West Wing!)
    build_stairwell(18.20, 22.40, -53.20, -47.40, n_floors=12, landing_depth=2.25, mid_depth=1.15, top_finish="carpet_slate", corridor_side='-u')
    build_stairwell(18.20, 22.40, 1.40, 6.40, n_floors=12, landing_depth=1.50, mid_depth=1.15, top_finish="vct_cream", corridor_side='-u')
    build_stairwell(-23.90, -19.70, 32.60, 37.60, n_floors=9, landing_depth=1.50, mid_depth=1.15, top_finish="vct_cream", corridor_side='+u')

    # 4 Central Elevators (exact OEP: "four (4) elevators in the central area"!)
    # Shaft core u in [-2.40, +2.55], v in [4.20, 7.75] (backing directly into north projection v=[8.24..11.80]!)
    mb.box("concrete_struct", -2.40, 2.55, 4.30, 7.75, 0.05, 40.50)
    mb.box("walnut", -2.44, 2.59, 4.24, 4.29, 0.05, 38.80)
    for fl in range(0, 13):
        zf = FL_Z[fl] + (0.048 if fl == 0 else 0.008)
        for eu in (-1.85, -0.62, 0.62, 1.85):
            mb.box("alum_bronze", eu - 0.54, eu + 0.54, 4.18, 4.23, zf, zf + 2.18)
            mb.box("stainless", eu - 0.46, eu - 0.014, 4.19, 4.22, zf + 0.01, zf + 2.12)
            mb.box("stainless", eu + 0.014, eu + 0.46, 4.19, 4.22, zf + 0.01, zf + 2.12)
            mb.box("steel_dark", eu - 0.010, eu + 0.010, 4.185, 4.215, zf + 0.01, zf + 2.12)  # crisp center parting seam
            mb.box("accent_gold", eu - 0.14, eu + 0.14, 4.17, 4.22, zf + 2.24, zf + 2.34)
        for cu_btn in (-1.24, 0.0, 1.24):
            mb.box("alum_bronze", cu_btn - 0.05, cu_btn + 0.05, 4.17, 4.22, zf + 1.05, zf + 1.28)
            mb.box("sconce_warm", cu_btn - 0.02, cu_btn + 0.02, 4.162, 4.169, zf + 1.12, zf + 1.20)

    # -------------------------------------------------------------------
    # 2. FLOOR 1 (GROUND FLOOR, z = 0.00..3.45 m) — COMPLETE WALKABLE SHOWCASE
    # -------------------------------------------------------------------
    zc0 = 3.45
    # 2A. GRAND MAIN ENTRANCE LOBBY & FRONT DESK 155A (u in [-7.6, +7.8], v in [-8.3, +4.2])
    # Purdue Gold inlaid compass medallion centered in lobby terrazzo!
    mb.cyl_z("accent_gold", 0.0, -4.6, 1.25, 0.048, 0.054, segs=32)
    mb.cyl_z("granite_desk", 0.0, -4.6, 0.92, 0.055, 0.059, segs=32)
    # Wrap ALL interior lobby brick return jambs & wing-junction piers cleanly in cream plaster (zero raw interior brick in Main Lobby!)
    for ju in (-7.46, 7.64):
        ja, jb = (ju + 0.41, ju + 0.44) if ju < 0 else (ju - 0.44, ju - 0.41)
        mb.box("plaster_wall", ja, jb, -8.35, -7.08, 0.05, 3.44)
    # West Wing SW & NW structural brick pier returns facing into Main Lobby (u=-7.48 at v=-7.10..-6.68 & v=7.76..8.24)
    mb.box("plaster_wall", -7.44, -7.36, -7.10, -6.58, 0.05, 3.44)
    mb.box("plaster_wall", -7.90, -7.45, -6.66, -6.58, 0.05, 3.44)
    mb.box("plaster_wall", -7.92, -7.36, 7.72, 8.23, 0.05, 3.44)
    mb.box("plaster_wall", 7.60, 7.68, 7.26, 7.82, 0.05, 3.44)
    for (p0_u, p1_u) in ((-7.46, -6.42), (-2.58, -2.22), (2.32, 2.68), (6.52, 7.64)):
        mb.box("plaster_wall", p0_u + 0.02, p1_u - 0.02, -8.36, -8.33, 0.05, 3.44)
    # Warm mid-century walnut feature wall behind Front Desk (west side of lobby u = -7.2..-4.2, v = -2.0..+2.8)
    mb.box("walnut", -7.45, -7.32, -5.8, 3.2, 0.05, 3.42)
    mb.sign_panel("sign_frontdesk", -7.29, -7.29, -2.2, 1.4, 1.65, 2.55, '+u')
    mb.sign_panel("sign_directory", 7.42, 7.42, -5.4, -2.4, 1.15, 2.55, '-u')
    # Hawkins Hall Front Desk & Mailroom Counter (Room 155A: walnut base + dark granite countertop + dual PC monitors!)
    mb.box("walnut", -5.20, -4.45, -3.2, 1.8, 0.05, 1.04)
    mb.box("walnut", -7.30, -4.45, 1.25, 1.80, 0.05, 1.04)
    mb.box("walnut", -7.30, -4.45, -3.20, -2.65, 0.05, 1.04)
    mb.box("granite_desk", -5.26, -4.38, -3.26, 1.86, 1.046, 1.10)
    mb.box("granite_desk", -7.30, -5.27, 1.20, 1.86, 1.046, 1.10)
    mb.box("granite_desk", -7.30, -5.27, -3.26, -2.60, 1.046, 1.10)
    # Front desk workstation monitors & resident brass mailbox bank on back wall!
    for mv in (-1.4, 0.4):
        mb.box("steel_dark", -4.92, -4.76, mv - 0.08, mv + 0.08, 1.105, 1.22)
        mb.box("screen_dark", -4.88, -4.82, mv - 0.28, mv + 0.28, 1.22, 1.54)
        add_ergo_chair(-5.65, mv, 0.0, face_dir='+u', seat_mat="chair_black")
    # Resident brass mailbox grid on east lobby wall (v in [-1.5, +2.8])
    mb.box("walnut", 7.36, 7.50, -1.6, 2.8, 0.45, 2.35)
    for row in range(6):
        for col in range(10):
            mb.box("accent_gold", 7.32, 7.35, -1.42 + col * 0.41, -1.07 + col * 0.41, 0.60 + row * 0.27, 0.82 + row * 0.27)
    # Mid-Century Lobby Lounge Seating Island (east-center of lobby, strictly clear of gold compass medallion!)
    mb.box("lounge_rug", 1.45, 6.20, -6.6, -1.6, 0.050, 0.058)
    add_sofa(3.8, -2.4, 0.058, axis='u', face_sign=-1, mat="leather_tan", length=2.20)
    add_lounge_armchair(2.3, -5.4, 0.058, face_ang=0.85, mat="fabric_green")
    add_lounge_armchair(5.3, -5.4, 0.058, face_ang=2.30, mat="fabric_green")
    mb.box("walnut", 2.9, 4.7, -4.5, -3.5, 0.44, 0.49)
    mb.box("accent_sage", 3.15, 3.55, -4.20, -3.82, 0.495, 0.525)
    mb.box("laminate_white", 3.20, 3.50, -4.16, -3.86, 0.528, 0.545)
    mb.box("fabric_gold", 4.05, 4.45, -4.18, -3.84, 0.495, 0.522)
    for lu in (3.02, 4.58):
        for lv in (-4.40, -3.60):
            mb.box("steel_dark", lu - 0.025, lu + 0.025, lv - 0.025, lv + 0.025, 0.062, 0.435)
    for (fu, fv) in ((-6.6, -7.2), (6.6, -7.2), (-3.4, 3.6), (3.6, 3.6)):
        add_indoor_ficus(fu, fv, 0.048)
    for lv in (-6.2, -3.2, 0.2, 2.8):
        led_bar(-6.4, 6.4, lv - 0.10, lv + 0.10, zc0)
    hvac_diffuser(-2.0, -4.6, zc0); hvac_diffuser(3.2, -4.6, zc0); hvac_diffuser(0.0, 1.5, zc0)

    # 2B. EAST WING GROUND FLOOR — STAFF OFFICES (NORTH), RECREATIONAL LOUNGE, KITCHENETTE & 4 GROUND DORM ROOMS!
    int_wall('v', -8.8, 8.2, 22.4, 0.0, zc0, doors=((13.8, 16.4),))
    # East Wing North Staff Offices & Package Suite (v = -8.8..+6.8) -> zero dim bare zone in cutaway_f1!
    int_wall('u', 15.0, -8.8, 6.6, 0.0, zc0, doors=((-5.5, -4.3), (1.0, 2.2)))
    for ov in (-5.0, 1.8):
        mb.box("oak_wood", 9.6, 12.6, ov - 0.55, ov + 0.55, 0.72, 0.77)
        mb.box("steel_dark", 9.8, 9.9, ov - 0.45, ov + 0.45, 0.050, 0.715)
        mb.box("steel_dark", 12.3, 12.4, ov - 0.45, ov + 0.45, 0.050, 0.715)
        add_ergo_chair(11.1, ov - 0.80, 0.0, face_dir='+v', seat_mat="chair_black")
        led_bar(9.2, 14.2, ov - 0.10, ov + 0.10, zc0)
    mb.box("oak_wood", 16.8, 20.6, -5.8, -4.6, 0.72, 0.77)
    add_ergo_chair(18.7, -6.6, 0.0, face_dir='+v', seat_mat="chair_black")
    led_bar(16.2, 21.2, -5.2, -5.0, zc0)
    # Partition dividing Rec Lounge (v = -32.0..-8.8) and Ground Resident Rooms (v = -56.5..-32.0)
    int_wall('v', -32.0, 8.2, 22.4, 0.0, zc0, doors=((14.2, 16.4),))
    # Wall-to-wall striated carpet tile extending cleanly under cove baseboards on ALL 4 walls (zero bare white border strip!)
    mb.box("carpet_slate", 8.14, 22.46, -31.86, -8.94, 0.048, 0.060)
    # Billiards / Pool Table (u=12.6, v=-17.5: walnut rails, green felt bed, 6 pockets, true spherical racked balls & cues!)
    mb.box("walnut", 11.4, 13.8, -19.0, -16.0, 0.72, 0.84)
    mb.box("felt_green", 11.55, 13.65, -18.85, -16.15, 0.844, 0.865)
    for (pku, pkv) in ((11.58, -18.82), (13.62, -18.82), (11.58, -17.50), (13.62, -17.50), (11.58, -16.18), (13.62, -16.18)):
        mb.cyl_z("steel_dark", pku, pkv, 0.065, 0.866, 0.874, segs=12)
    # Triangular rack of true spherical billiard balls + white cue ball + 2 cue sticks resting on rail
    ball_mats = ("accent_gold", "fabric_gold", "mattress_navy", "leather_tan", "accent_sage", "piano_black")
    bi_idx = 0
    for row_b in range(4):
        for col_b in range(row_b + 1):
            bu_b = 12.60 + (col_b - 0.5 * row_b) * 0.070
            bv_b = -18.10 + row_b * 0.062
            mb.sphere(ball_mats[bi_idx % len(ball_mats)], bu_b, bv_b, 0.896, 0.030, segs=12, rings=8)
            bi_idx += 1
    mb.sphere("bedding_white", 12.60, -16.75, 0.896, 0.030, segs=12, rings=8)
    mb.box("oak_wood", 11.44, 11.48, -18.30, -16.85, 0.846, 0.872)
    mb.box("oak_wood", 13.72, 13.76, -18.20, -16.75, 0.846, 0.872)
    for lu in (11.65, 13.55):
        for lv in (-18.75, -16.25):
            mb.box("walnut", lu - 0.08, lu + 0.08, lv - 0.08, lv + 0.08, 0.064, 0.715)
    mb.box("alum_bronze", 12.1, 13.1, -18.3, -16.7, 2.28, 2.40)
    mb.box("sconce_warm", 12.16, 13.04, -18.24, -16.76, 2.26, 2.276)
    mb.cyl_z("stainless", 12.6, -18.0, 0.015, 2.405, zc0 - 0.01, segs=6)
    mb.cyl_z("stainless", 12.6, -17.0, 0.015, 2.405, zc0 - 0.01, segs=6)
    # Ping-Pong Table (u=17.8, v=-17.5: tournament blue top, crisp white court lines, net & paddles!)
    mb.box("pingpong_blue", 17.0, 18.6, -18.9, -16.1, 0.74, 0.78)
    mb.box("bedding_white", 17.78, 17.82, -18.86, -16.14, 0.784, 0.789)
    mb.box("bedding_white", 17.03, 17.07, -18.86, -16.14, 0.784, 0.789)
    mb.box("bedding_white", 18.53, 18.57, -18.86, -16.14, 0.784, 0.789)
    mb.box("hvac_white", 16.98, 18.62, -17.52, -17.48, 0.790, 0.94)
    for lu in (17.2, 18.4):
        for lv in (-18.5, -16.5):
            mb.box("steel_dark", lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, 0.064, 0.735)
    # Foreground-left Rec Lounge Seating Nook, Billiard Cue Rack, Wall Art & Collaborative Table (enriches foreground-left!)
    mb.box("oak_wood", 13.8, 16.4, -13.0, -11.8, 0.72, 0.77)
    mb.box("steel_dark", 14.05, 14.15, -12.8, -12.0, 0.064, 0.715)
    mb.box("steel_dark", 16.05, 16.15, -12.8, -12.0, 0.064, 0.715)
    for cu_r in (14.5, 15.7):
        add_ergo_chair(cu_r, -13.35, 0.02, face_dir='+v', seat_mat="chair_black")
        add_ergo_chair(cu_r, -11.45, 0.02, face_dir='-v', seat_mat="chair_black")
    # Cozy foreground-left lounge nook (2 curved armchairs + round walnut side table + ficus!)
    add_lounge_armchair(20.6, -13.4, 0.060, face_ang=2.65, mat="fabric_green")
    add_lounge_armchair(20.6, -15.4, 0.060, face_ang=3.65, mat="fabric_gold")
    mb.cyl_z("walnut", 20.1, -14.4, 0.36, 0.44, 0.485, segs=18)
    mb.cyl_z("steel_dark", 20.1, -14.4, 0.04, 0.064, 0.436, segs=10)
    mb.cyl_z("steel_dark", 20.1, -14.4, 0.22, 0.064, 0.088, segs=14)
    add_indoor_ficus(21.7, -16.8, 0.060)
    # Wall-mounted walnut billiard cue rack w/ 6 cues + framed mid-century Purdue art on East wall (u = 22.52!)
    mb.box("walnut", 22.44, 22.52, -19.8, -18.2, 0.65, 2.05)
    mb.box("walnut", 22.36, 22.44, -19.75, -18.25, 0.68, 0.74)
    mb.box("walnut", 22.36, 22.44, -19.75, -18.25, 1.92, 1.98)
    for kc in range(6):
        mb.cyl_z("oak_wood", 22.40, -19.58 + kc * 0.23, 0.014, 0.745, 2.15, segs=8)
    for (av0, av1, amat) in ((-16.2, -14.4, "accent_sage"), (-13.6, -11.8, "accent_gold")):
        mb.box("walnut", 22.45, 22.52, av0, av1, 1.38, 2.22)
        mb.box(amat, 22.42, 22.448, av0 + 0.08, av1 - 0.08, 1.46, 2.14)
    # Media Viewing Sofa Lounge + Wall-mounted Flat-Screen TV on south wall (v = -31.8)!
    add_sofa(12.5, -24.2, 0.060, axis='u', face_sign=-1, mat="fabric_gold", length=2.40)
    add_lounge_armchair(10.2, -26.2, 0.060, face_ang=-0.6, mat="fabric_green")
    add_lounge_armchair(14.8, -26.2, 0.060, face_ang=3.7, mat="fabric_green")
    mb.box("walnut", 11.6, 13.4, -26.4, -25.5, 0.44, 0.49)
    for lu in (11.72, 13.28):
        for lv in (-26.30, -25.60):
            mb.box("steel_dark", lu - 0.024, lu + 0.024, lv - 0.024, lv + 0.024, 0.064, 0.435)
    mb.box("steel_dark", 11.3, 13.7, -31.88, -31.80, 1.35, 2.55)   # wall-mounted media TV
    mb.box("walnut", 11.4, 13.6, -31.82, -31.30, 0.064, 0.62)      # TV media console
    # Community Kitchenette (walnut cabinets, quartz counter, sink/faucet, range grates, microwave, stainless fridge & island bar w/ 3 stools!)
    mb.box("walnut", 17.4, 20.74, -31.6, -30.8, 0.064, 0.90)
    mb.box("laminate_white", 17.38, 20.76, -31.62, -30.78, 0.905, 0.94)
    mb.box("steel_dark", 17.7, 18.4, -31.42, -30.94, 0.944, 0.960)  # recessed stainless sink basin
    mb.cyl_z("stainless", 18.05, -31.50, 0.018, 0.944, 1.24, segs=8)
    mb.box("steel_dark", 19.2, 20.1, -31.45, -30.88, 0.944, 0.975)  # cooktop burner grate
    mb.box("stainless", 19.3, 20.0, -31.55, -31.05, 1.56, 1.92)     # over-range microwave
    mb.box("stainless", 20.80, 21.80, -31.55, -30.75, 0.064, 2.05)  # stainless refrigerator
    mb.box("walnut", 17.6, 19.2, -31.6, -31.1, 1.55, 2.35)          # upper walnut kitchenette cabinets
    mb.box("oak_wood", 17.8, 20.8, -28.8, -27.8, 0.88, 0.94)        # kitchenette island bar
    mb.box("steel_dark", 18.0, 20.6, -28.6, -28.0, 0.064, 0.875)
    for st_u in (18.3, 19.3, 20.3):
        mb.cyl_z("steel_dark", st_u, -27.45, 0.025, 0.066, 0.66, segs=8)
        mb.cyl_z("chair_black", st_u, -27.45, 0.18, 0.664, 0.71, segs=14)
    for lv in (-29.5, -24.5, -19.5, -14.5, -10.5):
        led_bar(9.5, 21.0, lv - 0.10, lv + 0.10, zc0)
    # 4 Ground-Floor Resident Single Rooms in East Wing South (west side) + 3 Fitness/Study/Restroom bays (east side!)
    int_wall('u', 14.0, -56.6, -32.0, 0.0, zc0, doors=((-36.5, -35.4), (-41.0, -39.9), (-45.5, -44.4), (-50.0, -48.9)))
    int_wall('u', 16.4, -56.6, -32.0, 0.0, zc0, doors=((-36.5, -35.4), (-41.0, -39.9), (-45.5, -44.4), (-50.0, -48.9)))
    for rv in (-36.5, -41.0, -45.5, -51.0):
        int_wall('v', rv, 8.2, 14.0, 0.0, zc0)
        int_wall('v', rv, 16.4, 22.4, 0.0, zc0)
    for r0, r1 in ((-36.5, -32.0), (-41.0, -36.5), (-45.5, -41.0), (-51.0, -45.5)):
        add_hawkins_single_room(8.08, 1, r0, r1, 0.0, zc0)
    for r0, r1 in ((-36.5, -32.0), (-41.0, -36.5), (-45.5, -41.0)):
        add_hawkins_single_room(22.54, -1, r0, r1, 0.0, zc0)
    # F1 East South Study & Laundry Lounge (v = -56.6..-51.0)
    mb.box("carpet_slate", 8.20, 13.88, -56.55, -51.10, 0.048, 0.060)
    mb.box("oak_wood", 9.6, 12.6, -54.5, -53.3, 0.72, 0.77)
    for cu_g in (10.3, 11.9):
        add_ergo_chair(cu_g, -54.8, 0.02, face_dir='+v', seat_mat="chair_black")
        add_ergo_chair(cu_g, -53.0, 0.02, face_dir='-v', seat_mat="chair_black")
    for wu_l in (17.0, 18.2, 19.4, 20.6):
        mb.box("hvac_white", wu_l - 0.42, wu_l + 0.42, -56.40, -55.55, 0.052, 0.96)
        mb.cyl_z("steel_dark", wu_l, -55.52, 0.24, 0.42, 0.45, segs=12)
    led_bar(15.0, 15.4, -55.0, -33.0, zc0)

    # 2C. WEST WING GROUND FLOOR — MUSIC ROOM, ITAP COMPUTER/PRINT STATION, STUDY COMMONS & 4 GROUND DORM ROOMS!
    int_wall('v', 4.5, -24.0, -8.0, 0.0, zc0, doors=((-17.2, -15.0),))
    int_wall('v', 15.5, -24.0, -8.0, 0.0, zc0, doors=((-17.2, -15.0),))
    # Music Practice Room (u in [-24.0, -16.5], v in [-6.5, +4.4]): Refined upright piano w/ console legs, angled symphony stands & contoured chairs!
    int_wall('u', -16.5, -6.5, 4.5, 0.0, zc0, doors=((-1.8, -0.4),))
    mb.box("carpet_slate", -24.04, -16.60, -6.58, 4.36, 0.048, 0.060)
    # Sculpted gloss-black studio upright piano (recessed lower case, tapered front console legs + toe blocks, key cheeks, keys, 45-deg music rack, brass pedal lyre & padded bench!)
    mb.box("piano_black", -21.22, -19.38, 3.52, 4.02, 0.064, 1.28)     # main soundboard cabinet
    mb.box("piano_black", -21.26, -19.34, 3.48, 4.04, 1.284, 1.335)    # overhanging beveled top lid
    mb.box("piano_black", -21.18, -19.42, 3.46, 3.52, 0.78, 1.26)      # recessed upper fallboard panel
    mb.box("piano_black", -21.24, -19.36, 3.04, 3.52, 0.68, 0.765)     # projecting keybed
    # Front console legs + toe blocks supporting keybed
    for lu_p in (-21.16, -19.44):
        mb.box("piano_black", lu_p - 0.04, lu_p + 0.04, 3.10, 3.20, 0.14, 0.676)
        mb.box("piano_black", lu_p - 0.05, lu_p + 0.05, 3.06, 3.52, 0.064, 0.14)
        mb.box("piano_black", lu_p - 0.06, lu_p + 0.06, 3.04, 3.48, 0.768, 0.85)  # key cheeks
    # White & black piano keys
    mb.box("laminate_white", -21.08, -19.52, 3.06, 3.38, 0.768, 0.802)
    for bk in range(14):
        if bk % 7 not in (2, 6):
            ku = -21.02 + bk * 0.108
            mb.box("piano_black", ku, ku + 0.040, 3.18, 3.37, 0.805, 0.828)
    # Angled 45-deg music desk & open sheet music
    mb.quad_3d("piano_black", (-20.82, 3.34, 0.90), (-19.78, 3.34, 0.90), (-19.78, 3.45, 1.14), (-20.82, 3.45, 1.14))
    mb.quad_3d("bedding_white", (-20.60, 3.33, 0.93), (-20.32, 3.33, 0.93), (-20.32, 3.42, 1.12), (-20.60, 3.42, 1.12))
    mb.quad_3d("bedding_white", (-20.28, 3.33, 0.93), (-20.00, 3.33, 0.93), (-20.00, 3.42, 1.12), (-20.28, 3.42, 1.12))
    # Brass pedals & pedal base
    mb.box("piano_black", -20.52, -20.08, 3.40, 3.52, 0.064, 0.16)
    for pu_ped in (-20.44, -20.30, -20.16):
        mb.box("accent_gold", pu_ped - 0.022, pu_ped + 0.022, 3.26, 3.40, 0.085, 0.115)
    # Upholstered gloss-black piano bench
    mb.box("piano_black", -20.80, -19.80, 2.40, 2.76, 0.45, 0.50)
    mb.box("chair_black", -20.78, -19.82, 2.42, 2.74, 0.504, 0.545)
    for lu in (-20.72, -19.88):
        for lv in (2.46, 2.70):
            mb.cyl_z("piano_black", lu, lv, 0.022, 0.064, 0.446, segs=8)
    # 3 Slender Black Tilted (~45 deg) Symphony Music Stands w/ Sheet Music + Contoured Curved-Back Rehearsal Chairs!
    for (msu, msv) in ((-21.8, -1.6), (-19.8, -1.6), (-20.8, -3.4)):
        mb.cyl_z("piano_black", msu, msv, 0.16, 0.064, 0.086, segs=16)   # slim circular weighted base
        mb.cyl_z("piano_black", msu, msv, 0.011, 0.086, 1.04, segs=8)    # ultra-slender tubular stem
        # Thin 45-degree angled black symphony desk plate (tilted back toward +v, facing musician at -v!)
        hw = 0.23
        dv_d, dz_d = 0.11, 0.11
        th_v, th_z = 0.008, -0.008
        bm_ms = mb._bm("piano_black")
        p00 = (msu - hw, msv - dv_d, 1.04 - dz_d); p10 = (msu + hw, msv - dv_d, 1.04 - dz_d)
        p11 = (msu + hw, msv + dv_d, 1.04 + dz_d); p01 = (msu - hw, msv + dv_d, 1.04 + dz_d)
        q00 = (p00[0], p00[1] + th_v, p00[2] + th_z); q10 = (p10[0], p10[1] + th_v, p10[2] + th_z)
        q11 = (p11[0], p11[1] + th_v, p11[2] + th_z); q01 = (p01[0], p01[1] + th_v, p01[2] + th_z)
        vs = [bm_ms.verts.new(to_world(*pt)) for pt in (p00, p10, p11, p01, q00, q10, q11, q01)]
        for idxs in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (2, 6, 7, 3), (1, 5, 6, 2), (3, 7, 4, 0)):
            bm_ms.faces.new([vs[i] for i in idxs])
        # Bottom sheet-music lip ledge protruding forward (-v, +z)
        mb.quad_3d("piano_black", (msu - hw, msv - dv_d, 1.04 - dz_d), (msu + hw, msv - dv_d, 1.04 - dz_d),
                   (msu + hw, msv - dv_d - 0.032, 1.04 - dz_d + 0.032), (msu - hw, msv - dv_d - 0.032, 1.04 - dz_d + 0.032))
        # Open white two-page musical score resting on tilted stand (offset 10mm off front face -> 0 coplanar!)
        for (pu0, pu1) in ((msu - 0.19, msu - 0.012), (msu + 0.012, msu + 0.19)):
            mb.quad_3d("bedding_white", (pu0, msv - dv_d - 0.008, 1.04 - dz_d + 0.012),
                       (pu1, msv - dv_d - 0.008, 1.04 - dz_d + 0.012),
                       (pu1, msv + dv_d - 0.018, 1.04 + dz_d + 0.002),
                       (pu0, msv + dv_d - 0.018, 1.04 + dz_d + 0.002))
        add_music_rehearsal_chair(msu, msv - 0.72, 0.02, face_dir='+v')
    mb.box("walnut", -23.4, -22.8, 1.2, 3.8, 0.064, 1.45)
    # Warm vertical oak acoustic wall slats inside Music Room — STRICTLY SKIPPING DOORWAY v in [-2.0, -0.2]!
    for si in range(15):
        sv = -5.6 + si * 0.64
        if -2.05 <= sv <= -0.15 or -2.05 <= sv + 0.16 <= -0.15:
            continue
        mb.box("oak_wood", -16.72, -16.62, sv, sv + 0.16, 0.18, 3.35)
    # ITaP Computer & Print Station (u in [-16.3, -8.2], v in [-6.5, +4.4]): wall-to-wall carpet + monitors + keyboards + mice + whiteboard!
    mb.box("carpet_slate", -16.40, -8.02, -6.58, 4.36, 0.048, 0.060)
    mb.box("alum_bronze", -14.2, -10.2, 4.35, 4.41, 1.25, 2.45)
    mb.box("laminate_white", -14.12, -10.28, 4.33, 4.346, 1.32, 2.38)  # framed whiteboard on back wall!
    for row_v in (-4.0, -1.0, 2.0):
        mb.box("oak_wood", -15.2, -9.2, row_v - 0.42, row_v + 0.42, 0.72, 0.765)
        for su in (-15.0, -12.2, -9.4):
            mb.box("steel_dark", su - 0.04, su + 0.04, row_v - 0.36, row_v + 0.36, 0.064, 0.715)
        for cu in (-14.2, -12.8, -11.4, -10.0):
            mb.box("steel_dark", cu - 0.04, cu + 0.04, row_v + 0.14, row_v + 0.22, 0.77, 0.87)
            mb.box("screen_dark", cu - 0.26, cu + 0.26, row_v + 0.14, row_v + 0.19, 0.86, 1.19)
            mb.quad_3d("sign_pc", (cu - 0.23, row_v + 0.132, 0.89), (cu + 0.23, row_v + 0.132, 0.89),
                       (cu + 0.23, row_v + 0.132, 1.16), (cu - 0.23, row_v + 0.132, 1.16), uv_rect=True)
            mb.box("steel_dark", cu - 0.18, cu + 0.14, row_v - 0.24, row_v - 0.08, 0.770, 0.788)  # keyboard
            mb.box("steel_dark", cu + 0.19, cu + 0.26, row_v - 0.20, row_v - 0.11, 0.770, 0.788)  # mouse
            add_ergo_chair(cu, row_v - 0.62, 0.02, face_dir='+v', seat_mat="chair_black")
    mb.box("hvac_white", -15.6, -14.6, 3.1, 3.9, 0.064, 1.15)
    mb.box("steel_dark", -15.55, -14.65, 3.15, 3.85, 1.155, 1.28)
    # West Wing Ground Study Commons (v = 4.6..15.4 -> furnished w/ 4 study tables, sofa lounge & rug!)
    mb.box("carpet_slate", -23.4, -8.6, 5.0, 14.8, 0.048, 0.060)
    for (tu_s, tv_s) in ((-20.0, 8.0), (-20.0, 12.2), (-12.0, 8.0), (-12.0, 12.2)):
        mb.box("oak_wood", tu_s - 1.4, tu_s + 1.4, tv_s - 0.60, tv_s + 0.60, 0.72, 0.77)
        mb.box("steel_dark", tu_s - 1.2, tu_s - 1.1, tv_s - 0.50, tv_s + 0.50, 0.064, 0.715)
        mb.box("steel_dark", tu_s + 1.1, tu_s + 1.2, tv_s - 0.50, tv_s + 0.50, 0.064, 0.715)
        for cu_s in (tu_s - 0.7, tu_s + 0.7):
            add_ergo_chair(cu_s, tv_s - 0.85, 0.02, face_dir='+v', seat_mat="chair_black")
            add_ergo_chair(cu_s, tv_s + 0.85, 0.02, face_dir='-v', seat_mat="chair_black")
    for lv in (-4.5, -0.5, 3.0, 8.0, 12.2):
        led_bar(-22.8, -9.0, lv - 0.10, lv + 0.10, zc0)
    # 4 Ground-Floor Resident Rooms in West Wing North (west) + 4 Laundry/Study rooms (east)!
    int_wall('u', -17.2, 15.5, 38.2, 0.0, zc0, doors=((17.0, 18.1), (21.2, 22.3), (25.4, 26.5), (29.6, 30.7)))
    int_wall('u', -14.8, 15.5, 38.2, 0.0, zc0, doors=((17.0, 18.1), (21.2, 22.3), (25.4, 26.5), (29.6, 30.7)))
    for rv in (19.7, 23.9, 28.1, 32.3):
        int_wall('v', rv, -24.0, -17.2, 0.0, zc0)
        int_wall('v', rv, -14.8, -8.0, 0.0, zc0)
    for r0, r1 in ((15.5, 19.7), (19.7, 23.9), (23.9, 28.1), (28.1, 32.3)):
        add_hawkins_double_room(-24.12, 1, r0, r1, 0.0, zc0)
        add_hawkins_double_room(-7.92, -1, r0, r1, 0.0, zc0)
    # F1 West NE Study & Mail Alcove (u=-14.8..-8.0, v=32.3..38.2)
    mb.box("carpet_slate", -14.68, -8.10, 32.42, 38.12, 0.048, 0.060)
    mb.box("oak_wood", -12.8, -9.8, 34.7, 35.9, 0.72, 0.77)
    for cu_w in (-12.0, -10.6):
        add_ergo_chair(cu_w, 34.4, 0.02, face_dir='+v', seat_mat="chair_black")
        add_ergo_chair(cu_w, 36.2, 0.02, face_dir='-v', seat_mat="chair_black")
    led_bar(-16.2, -15.8, 16.5, 37.0, zc0)

    # -------------------------------------------------------------------
    # 3. RESIDENTIAL UPPER FLOORS (F2..F10 WEST WING, F2..F13 EAST WING & CORE)
    #    - F2 (fl=1, z=4.10m): FULL HERO SHOWCASE RESIDENTIAL FLOOR (all double & single dorm rooms,
    #      central floor study lounge, elevator lobby, and tiled restrooms!)
    #    - F13 (fl=12, z=36.00m): ICONIC 13TH-FLOOR PANORAMIC CAMPUS SKY LOUNGE + East Wing Singles!
    #    - F3..F12: Clean double-loaded corridors + room partition walls aligned to EVERY window bay
    #      + built-in window desks so looking in ANY exterior window shows authentic inhabited rooms!
    # -------------------------------------------------------------------
    for fl in range(1, 13):
        zf = FL_Z[fl]
        zc = zf + 2.52
        is_hero_f2 = (fl == 1)
        is_sky_f13 = (fl == 12)

        # WEST WING RESIDENTIAL CORRIDOR & ROOMS (Floors 2..10 -> fl = 1..9)
        if fl <= 9:
            w_doors = tuple(((-1.10 + (i + 0.35) * 4.235), (-1.10 + (i + 0.60) * 4.235)) for i in range(8))
            int_wall('u', -17.2, -6.5, 38.2, zf, zc, doors=w_doors, add_baseboard=is_hero_f2)
            int_wall('u', -14.8, -6.5, 38.2, zf, zc, doors=w_doors, add_baseboard=is_hero_f2)
            mb.box("carpet_slate", -17.05, -14.95, -6.2, 37.8, zf + 0.008, zf + 0.018)
            led_bar(-16.15, -15.85, -5.0, 36.5, zc)
            for i in range(9):
                rv = -1.10 + i * 4.235
                int_wall('v', rv, -24.0, -17.2, zf, zc, add_baseboard=is_hero_f2)
                if rv > 7.5:
                    int_wall('v', rv, -14.8, -8.0, zf, zc, add_baseboard=is_hero_f2)
            if is_hero_f2:
                # Fully detailed Hawkins Double Rooms across West Wing F2 (exact match to HAWK_double_desk.jpg!)
                for i in range(8):
                    r0 = -1.10 + i * 4.235
                    r1 = r0 + 4.235
                    add_hawkins_double_room(-24.12, 1, r0, r1, zf, zc)
                for i in range(2, 8):
                    r0 = -1.10 + i * 4.235
                    r1 = r0 + 4.235
                    add_hawkins_double_room(-7.92, -1, r0, r1, zf, zc)
                # F2 West Wing SW Corner Floor Study Lounge (u=[-24.0,-17.2], v=[-6.6,-1.10])
                mb.box("carpet_slate", -23.96, -17.30, -6.54, -1.20, zf + 0.012, zf + 0.022)
                add_sofa(-20.8, -5.2, zf + 0.022, axis='u', face_sign=1, mat="leather_tan", length=2.20)
                mb.box("walnut", -21.6, -20.0, -4.1, -3.3, zf + 0.42, zf + 0.47)
                mb.box("oak_wood", -22.2, -19.2, -2.5, -1.5, zf + 0.72, zf + 0.77)
                for cu_sw in (-21.4, -20.0):
                    add_ergo_chair(cu_sw, -2.8, zf, face_dir='+v', seat_mat="chair_black")
                led_bar(-22.8, -18.2, -4.0, -3.8, zc)
                # F2 West Wing SE Corner Community Restroom (u=[-14.8,-8.0], v=[-6.6,-1.10]) — doorway strictly clear of vanity & 100% clear of South windows!
                int_wall('v', -1.10, -14.8, -8.0, zf, zc, doors=((-13.25, -12.25),), add_baseboard=True)
                add_community_restroom(-14.70, -8.06, -6.54, -1.18, zf, zc, ext_win_side='south')
                # F2 West Wing East-Central Elevator & Study Commons (u=[-14.8,-8.0], v=[-1.02,+7.32])
                mb.box("carpet_slate", -14.68, -8.04, -1.00, 7.28, zf + 0.012, zf + 0.022)
                for tv_c in (1.2, 5.0):
                    mb.box("oak_wood", -13.0, -9.8, tv_c - 0.55, tv_c + 0.55, zf + 0.72, zf + 0.77)
                    mb.box("steel_dark", -12.8, -12.7, tv_c - 0.45, tv_c + 0.45, zf + 0.024, zf + 0.715)
                    mb.box("steel_dark", -10.1, -10.0, tv_c - 0.45, tv_c + 0.45, zf + 0.024, zf + 0.715)
                    for cu_c in (-12.1, -10.7):
                        add_ergo_chair(cu_c, tv_c - 0.85, zf, face_dir='+v', seat_mat="chair_black")
                        add_ergo_chair(cu_c, tv_c + 0.85, zf, face_dir='-v', seat_mat="chair_black")
                led_bar(-13.6, -9.2, 3.0, 3.2, zc)
                # F2 West Wing NE Corner Floor Kitchenette & Study Alcove (u=[-14.8,-8.0], v=[32.78,38.20])
                mb.box("carpet_slate", -14.68, -8.06, 32.88, 38.12, zf + 0.012, zf + 0.022)
                mb.box("walnut", -14.60, -13.92, 33.4, 37.2, zf + 0.024, zf + 0.90)
                mb.box("laminate_white", -14.62, -13.90, 33.38, 37.22, zf + 0.905, zf + 0.945)
                mb.box("oak_wood", -12.4, -9.4, 34.8, 36.0, zf + 0.72, zf + 0.77)
                for cu_ne in (-11.6, -10.2):
                    add_ergo_chair(cu_ne, 34.5, zf, face_dir='+v', seat_mat="chair_black")
                    add_ergo_chair(cu_ne, 36.3, zf, face_dir='-v', seat_mat="chair_black")
                led_bar(-13.4, -9.2, 35.3, 35.5, zc)
            else:
                # Streamlined window desks + HVAC units on F3..F10 so every exterior window looks inhabited!
                for i in range(8):
                    r0 = -1.10 + i * 4.235
                    r1 = r0 + 4.235
                    mb.box("walnut", -24.06, -23.46, r0 + 0.14, r1 - 0.14, zf + 0.72, zf + 0.76)
                    mb.box("hvac_white", -24.04, -23.78, 0.5 * (r0 + r1) - 0.60, 0.5 * (r0 + r1) + 0.60, zf + 0.02, zf + 0.68)

        # CENTRAL CORE ELEVATOR LOBBY & FLOOR STUDY LOUNGE (Floors 2..13 -> fl = 1..12)
        led_bar(-6.5, 6.5, 1.4, 1.6, zc)
        if is_hero_f2 or is_sky_f13:
            # Central Elevator Study Lounge (F2 & F13)
            mb.box("oak_wood", -5.6, -2.6, 0.2, 1.4, zf + 0.72, zf + 0.77)
            mb.box("steel_dark", -5.4, -5.3, 0.35, 1.25, zf + 0.014, zf + 0.715)
            mb.box("steel_dark", -2.9, -2.8, 0.35, 1.25, zf + 0.014, zf + 0.715)
            for cu in (-4.8, -3.4):
                add_ergo_chair(cu, -0.3, zf, face_dir='+v', seat_mat="chair_black")
                add_ergo_chair(cu, 1.9, zf, face_dir='-v', seat_mat="chair_black")
            add_lounge_armchair(4.2, 0.2, zf + 0.01, face_ang=1.8, mat="fabric_green")
            add_lounge_armchair(5.8, 0.2, zf + 0.01, face_ang=2.6, mat="fabric_gold" if is_sky_f13 else "fabric_green")
            mb.cyl_z("walnut", 5.0, 1.4, 0.48, zf + 0.42, zf + 0.46, segs=20)
            mb.cyl_z("steel_dark", 5.0, 1.4, 0.04, zf + 0.014, zf + 0.416, segs=10)
            add_indoor_ficus(-6.8, 3.2, zf + 0.01)
            hvac_diffuser(0.0, 1.5, zc)

        # EAST WING RESIDENTIAL CORRIDOR & ROOMS (Floors 2..13 -> fl = 1..12)
        e_end_v = -34.0 if is_sky_f13 else -50.8
        e_bay_start = 4 if is_sky_f13 else 0
        e_doors = tuple(((-50.80 + (i + 0.35) * 4.304), (-50.80 + (i + 0.60) * 4.304)) for i in range(e_bay_start, 12))
        int_wall('u', 14.0, e_end_v, 6.6, zf, zc, doors=e_doors, add_baseboard=(is_hero_f2 or is_sky_f13))
        int_wall('u', 16.4, e_end_v, 6.6, zf, zc, doors=e_doors, add_baseboard=(is_hero_f2 or is_sky_f13))
        mb.box("carpet_slate", 14.15, 16.25, e_end_v + 0.2, 6.2, zf + 0.008, zf + 0.018)
        led_bar(15.05, 15.35, e_end_v + 1.0, 5.5, zc)
        for i in range(e_bay_start, 13):
            rv = -50.80 + i * 4.304
            int_wall('v', rv, 8.2, 14.0, zf, zc, add_baseboard=(is_hero_f2 or is_sky_f13))
            if rv < 1.2 and rv > -47.0:
                int_wall('v', rv, 16.4, 22.4, zf, zc, add_baseboard=(is_hero_f2 or is_sky_f13))

        if is_hero_f2:
            # Fully detailed Hawkins Single Rooms across East Wing F2 (exact match to HAWK_single.jpg!)
            for i in range(11):
                r0 = -50.80 + i * 4.304
                r1 = r0 + 4.304
                add_hawkins_single_room(8.08, 1, r0, r1, zf, zc)
            for i in range(1, 12):
                r0 = -50.80 + i * 4.304
                r1 = r0 + 4.304
                add_hawkins_single_room(22.54, -1, r0, r1, zf, zc)
            # F2 East Wing NW/North Community Restroom (u=[8.2,14.0], v=[0.90,6.76]) — 100% clear of North windows!
            add_community_restroom(8.24, 13.90, 0.96, 6.72, zf, zc, ext_win_side='north')
            # F2 East Wing West-Central Elevator Lounge (u=[8.2,14.0], v=[-3.45,0.85])
            mb.box("carpet_slate", 8.24, 13.88, -3.38, 0.78, zf + 0.012, zf + 0.022)
            add_lounge_armchair(10.0, -2.0, zf + 0.022, face_ang=0.75, mat="fabric_green")
            add_lounge_armchair(12.2, -2.0, zf + 0.022, face_ang=2.35, mat="fabric_gold")
            mb.cyl_z("walnut", 11.1, -0.7, 0.42, zf + 0.42, zf + 0.46, segs=18)
            led_bar(9.2, 13.2, -1.4, -1.2, zc)
            # F2 East Wing South Floor Lounge & Study Commons (u=[8.2,18.0], v=[-56.6,-50.88])
            mb.box("carpet_slate", 8.24, 17.95, -56.58, -50.92, zf + 0.012, zf + 0.022)
            add_sofa(11.0, -54.8, zf + 0.022, axis='u', face_sign=1, mat="fabric_gold", length=2.20)
            add_lounge_armchair(9.4, -52.8, zf + 0.022, face_ang=-0.6, mat="fabric_green")
            add_lounge_armchair(12.6, -52.8, zf + 0.022, face_ang=3.7, mat="fabric_green")
            mb.box("walnut", 10.2, 11.8, -53.8, -53.0, zf + 0.42, zf + 0.47)
            mb.box("oak_wood", 14.4, 17.2, -54.4, -53.2, zf + 0.72, zf + 0.77)
            for cu_es in (15.1, 16.5):
                add_ergo_chair(cu_es, -54.7, zf, face_dir='+v', seat_mat="chair_black")
                add_ergo_chair(cu_es, -52.9, zf, face_dir='-v', seat_mat="chair_black")
            led_bar(9.4, 17.0, -53.9, -53.7, zc)
        elif is_sky_f13:
            # ICONIC 13TH-FLOOR PANORAMIC CAMPUS SKY LOUNGE (East Wing South, u in [8.2, 22.4], v in [-56.6, -34.0]!)
            int_wall('v', -34.0, 8.2, 22.4, zf, zc, doors=((14.0, 16.4),))
            # Warm woven area rugs, mid-century lounge sofa clusters, collaborative oak study tables, kitchenette bar & Sky Lounge plaque!
            mb.box("lounge_rug", 9.4, 15.2, -55.2, -47.5, zf + 0.012, zf + 0.020)
            add_sofa(11.4, -52.8, zf + 0.020, axis='u', face_sign=1, mat="leather_tan", length=2.40)
            add_sofa(11.4, -49.2, zf + 0.020, axis='u', face_sign=-1, mat="fabric_green", length=2.40)
            add_lounge_armchair(14.2, -51.0, zf + 0.020, face_ang=3.14, mat="fabric_gold")
            mb.box("walnut", 10.6, 12.4, -51.5, -50.5, zf + 0.42, zf + 0.47)
            for lu in (10.72, 12.28):
                for lv in (-51.40, -50.60):
                    mb.box("steel_dark", lu - 0.024, lu + 0.024, lv - 0.024, lv + 0.024, zf + 0.024, zf + 0.415)
            # Panoramic East-Window Collaborative Study Tables overlooking Purdue campus!
            for tv in (-43.5, -38.5):
                mb.box("oak_wood", 10.2, 13.4, tv - 0.65, tv + 0.65, zf + 0.72, zf + 0.77)
                mb.box("steel_dark", 10.5, 10.6, tv - 0.55, tv + 0.55, zf + 0.016, zf + 0.715)
                mb.box("steel_dark", 13.0, 13.1, tv - 0.55, tv + 0.55, zf + 0.016, zf + 0.715)
                for cu in (10.9, 11.8, 12.7):
                    add_ergo_chair(cu, tv - 0.90, zf, face_dir='+v', seat_mat="chair_black")
                    add_ergo_chair(cu, tv + 0.90, zf, face_dir='-v', seat_mat="chair_black")
            for tv in (-43.5, -38.5):
                mb.box("oak_wood", 17.6, 20.8, tv - 0.65, tv + 0.65, zf + 0.72, zf + 0.77)
                mb.box("steel_dark", 17.9, 18.0, tv - 0.55, tv + 0.55, zf + 0.016, zf + 0.715)
                mb.box("steel_dark", 20.4, 20.5, tv - 0.55, tv + 0.55, zf + 0.016, zf + 0.715)
                for cu in (18.3, 19.2, 20.1):
                    add_ergo_chair(cu, tv - 0.90, zf, face_dir='+v', seat_mat="chair_black")
                    add_ergo_chair(cu, tv + 0.90, zf, face_dir='-v', seat_mat="chair_black")
            # Sky Lounge walnut feature bar + packed PNG "13TH FLOOR SKY LOUNGE" plaque on north wall (v = -34.2)!
            mb.box("alum_bronze", 10.4, 13.2, -34.16, -34.12, zf + 1.12, zf + 2.18)
            mb.sign_panel("sign_skylounge", 10.48, 13.12, -34.18, -34.18, zf + 1.18, zf + 2.12, '-v')
            mb.box("walnut", 17.4, 21.6, -34.7, -34.12, zf + 0.016, zf + 0.92)
            mb.box("granite_desk", 17.36, 21.64, -34.74, -34.10, zf + 0.925, zf + 0.97)
            for (fu, fv) in ((9.2, -55.4), (16.4, -55.4), (9.2, -35.2)):
                add_indoor_ficus(fu, fv, zf + 0.012)
            for lv in (-54.0, -49.5, -45.0, -40.5, -36.5):
                led_bar(9.5, 21.0, lv - 0.10, lv + 0.10, zc)
            hvac_diffuser(12.0, -51.0, zc); hvac_diffuser(15.2, -41.0, zc)
            # Furnish BOTH west & east F13 single rooms + bright F13 North Study Lounge so cutaway_f13_sky.png is 100% lit & furnished!
            for i in range(4, 12):
                r0 = -50.80 + i * 4.304
                r1 = r0 + 4.304
                add_hawkins_single_room(8.08, 1, r0, r1, zf, zc)
                if i < 11:
                    add_hawkins_single_room(22.54, -1, r0, r1, zf, zc)
            # F13 East Wing North Study & Reading Lounge (u=[8.2,14.0], v=[0.90,6.76] — eliminates dark unlit bay!)
            mb.box("carpet_slate", 8.24, 13.88, 0.94, 6.72, zf + 0.012, zf + 0.022)
            mb.box("lounge_rug", 8.90, 13.20, 2.20, 5.60, zf + 0.024, zf + 0.030)
            mb.box("oak_wood", 9.6, 12.6, 3.3, 4.5, zf + 0.72, zf + 0.77)
            mb.box("steel_dark", 9.8, 9.9, 3.45, 4.35, zf + 0.032, zf + 0.715)
            mb.box("steel_dark", 12.3, 12.4, 3.45, 4.35, zf + 0.032, zf + 0.715)
            for cu_fn in (10.3, 11.9):
                add_ergo_chair(cu_fn, 3.0, zf + 0.014, face_dir='+v', seat_mat="chair_black")
                add_ergo_chair(cu_fn, 4.8, zf + 0.014, face_dir='-v', seat_mat="chair_black")
            add_lounge_armchair(9.4, 1.8, zf + 0.022, face_ang=0.8, mat="fabric_green")
            mb.box("walnut", 10.6, 13.4, 0.98, 1.38, zf + 0.024, zf + 1.55)
            led_bar(9.0, 13.2, 3.8, 4.0, zc)
            led_bar(9.0, 13.2, 1.8, 2.0, zc)
        else:
            # Streamlined window desks + HVAC units on F3..F12 for authentic exterior window depth
            for i in range(10):
                r0 = -50.80 + i * 4.304
                r1 = r0 + 4.304
                mb.box("walnut", 8.12, 8.72, r0 + 0.14, r1 - 0.14, zf + 0.72, zf + 0.76)
                mb.box("hvac_white", 8.14, 8.40, 0.5 * (r0 + r1) - 0.55, 0.5 * (r0 + r1) + 0.55, zf + 0.02, zf + 0.68)
            for i in range(2, 11):
                r0 = -50.80 + i * 4.304
                r1 = r0 + 4.304
                mb.box("walnut", 21.90, 22.50, r0 + 0.14, r1 - 0.14, zf + 0.72, zf + 0.76)
                mb.box("hvac_white", 22.22, 22.48, 0.5 * (r0 + r1) - 0.55, 0.5 * (r0 + r1) + 0.55, zf + 0.02, zf + 0.68)

    # -------------------------------------------------------------------
    # 4. 100% NATIVE ARCHITECTURAL LIGHTING (INVISIBLE TO CAMERA/GLOSSY/TRANSMISSION!)
    # -------------------------------------------------------------------
    lights = [
        # Ground Floor (z = 3.22..3.32) — Lobby, Rec Lounge, Kitchenette, Music, ITaP Lab, Ground Dorms
        ("HAWK_Light_Lobby_S",     0.0, -5.2, 3.28, 12.0, 5.0, 520.0, (1.0, 0.96, 0.90)),
        ("HAWK_Light_Lobby_N",     0.0,  0.8, 3.28, 12.0, 4.5, 460.0, (1.0, 0.96, 0.90)),
        ("HAWK_Light_StaffOff_N", 15.2, -1.5, 3.28, 12.0, 12.0, 520.0, (1.0, 0.96, 0.90)),
        ("HAWK_Light_RecLounge_N", 15.2, -15.5, 3.28, 11.0, 9.0, 520.0, (1.0, 0.96, 0.91)),
        ("HAWK_Light_RecLounge_S", 15.2, -26.5, 3.28, 11.0, 8.5, 480.0, (1.0, 0.96, 0.91)),
        ("HAWK_Light_GndEast_S",   15.2, -44.0, 3.28, 12.0, 20.0, 660.0, (1.0, 0.96, 0.90)),
        ("HAWK_Light_MusicRoom",  -20.2, -1.0, 3.28, 6.2, 9.0, 340.0, (1.0, 0.95, 0.88)),
        ("HAWK_Light_ITaPLab",    -12.2, -1.0, 3.28, 7.0, 9.0, 380.0, (0.98, 0.98, 1.0)),
        ("HAWK_Light_GndWest_M",  -16.0, 10.0, 3.28, 12.0, 9.0, 460.0, (1.0, 0.96, 0.90)),
        ("HAWK_Light_GndWest_N",  -16.0, 26.0, 3.28, 12.0, 18.0, 620.0, (1.0, 0.96, 0.90)),
        # Floor 2 Showcase Residential Floor (z = 6.46) — West Doubles, Central Lobby, East Singles, Restrooms & Floor Lounges
        ("HAWK_Light_F2_West_S",   -16.0,   5.0, 6.46, 13.5, 22.0, 740.0, (1.0, 0.96, 0.90)),
        ("HAWK_Light_F2_West_N",   -16.0,  27.0, 6.46, 13.5, 20.0, 680.0, (1.0, 0.96, 0.90)),
        ("HAWK_Light_F2_Core",       0.0,   1.5, 6.46, 12.0,  5.5, 420.0, (1.0, 0.96, 0.90)),
        ("HAWK_Light_F2_East_Top",  15.2,   0.0, 6.46, 12.5, 13.0, 560.0, (1.0, 0.96, 0.90)),
        ("HAWK_Light_F2_East_N",    15.2, -16.5, 6.46, 12.5, 20.0, 680.0, (1.0, 0.96, 0.90)),
        ("HAWK_Light_F2_East_S",    15.2, -41.5, 6.46, 12.5, 26.0, 780.0, (1.0, 0.96, 0.90)),
        # Floor 13 Iconic Sky Lounge, North Study Lounge & Singles (z = 38.36)
        ("HAWK_Light_F13_Sky_S",    15.2, -50.5, 38.36, 11.5, 10.0, 560.0, (1.0, 0.95, 0.88)),
        ("HAWK_Light_F13_Sky_N",    15.2, -39.5, 38.36, 11.5,  9.5, 520.0, (1.0, 0.96, 0.90)),
        ("HAWK_Light_F13_East_W",   11.5, -15.5, 38.36,  5.5, 31.0, 620.0, (1.0, 0.96, 0.90)),
        ("HAWK_Light_F13_East_E",   19.2, -15.5, 38.36,  5.5, 31.0, 620.0, (1.0, 0.96, 0.90)),
        ("HAWK_Light_F13_NorthBay", 11.2,   3.8, 38.36,  5.0,  5.2, 340.0, (1.0, 0.96, 0.90)),
        ("HAWK_Light_F13_Core",      0.0,   1.5, 38.36, 12.0,  5.5, 440.0, (1.0, 0.96, 0.90)),
        # Stairwell architectural illumination
        ("HAWK_Light_SW1_Low",      20.3, -50.3,  5.80,  3.0,  4.2, 200.0, (1.0, 0.97, 0.92)),
        ("HAWK_Light_SW2_Top",      20.3,   3.9, 38.20,  3.0,  3.6, 180.0, (1.0, 0.97, 0.92)),
        ("HAWK_Light_SW3_Low",     -21.8,  35.1,  5.80,  3.0,  3.6, 180.0, (1.0, 0.97, 0.92)),
    ]
    for (nm, lu, lv, lz, su, sv, en, col) in lights:
        add_native_area_light(coll, nm, lu, lv, lz, su, sv, en, col)

    mb.finalize()


# ---------------------------------------------------------------------------
# 7. SCENE ASSEMBLY & SAVE
# ---------------------------------------------------------------------------
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    build_materials()
    build_exterior(coll)
    build_interior(coll)

    # Pack all generated images & save clean asset
    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

    objs = list(coll.all_objects)
    meshes = [o for o in objs if o.type == 'MESH']
    lights = [o for o in objs if o.type == 'LIGHT']
    verts = sum(len(o.data.vertices) for o in meshes)
    polys = sum(len(o.data.polygons) for o in meshes)
    mn = [1e9, 1e9, 1e9]; mx = [-1e9, -1e9, -1e9]
    for o in meshes:
        mw = o.matrix_world
        for c in o.bound_box:
            wc = mw @ Vector(c)
            for k in range(3):
                mn[k] = min(mn[k], wc[k]); mx[k] = max(mx[k], wc[k])
    print(f"SAVED: {OUT_BLEND}")
    print(f"Collection: {COLL_NAME} | Objects: {len(objs)} ({len(meshes)} meshes, {len(lights)} native lights)")
    print(f"Verts: {verts:,} | Polys: {polys:,}")
    print(f"Bounds min: {[round(v, 3) for v in mn]} | max: {[round(v, 3) for v in mx]}")
    print(f"Size: {[round(mx[k] - mn[k], 3) for k in range(3)]}")


if __name__ == "__main__":
    main()
