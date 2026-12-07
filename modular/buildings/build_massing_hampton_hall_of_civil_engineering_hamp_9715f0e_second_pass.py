"""
Second-pass high-detail exterior + walkable multi-floor interior builder for:
Delon and Elizabeth Hampton Hall of Civil Engineering (HAMP)
Building ID : massing_hampton_hall_of_civil_engineering_hamp_9715f0e
Collection  : Asset_massing_hampton_hall_of_civil_engineering_hamp_9715f0e
Official FID: 272 (550 Stadium Mall Drive, West Lafayette, IN)

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
    --background --threads 2 \
    --python modular/buildings/build_massing_hampton_hall_of_civil_engineering_hamp_9715f0e_second_pass.py \
    < /dev/null
"""
import math
import os
import struct
import zlib
import bpy
import bmesh
from mathutils import Vector, Matrix

BUILDING_ID = "massing_hampton_hall_of_civil_engineering_hamp_9715f0e"
COLL_NAME = f"Asset_{BUILDING_ID}"
SCENE_NAME = f"Building_{BUILDING_ID}"
OUT_BLEND = f"modular/buildings/{BUILDING_ID}.blend"

# Exact GIS FID 272 local frame (campus world meters, identity transform)
CX = -94.5281
CY = 317.6418
THETA = math.radians(39.3064)
UX, UY = math.cos(THETA), math.sin(THETA)   # +u = NE along SE facade (v24->v22)
VX, VY = -UY, UX                            # +v = NW along SW Stadium Mall facade

FLOOR_H = 4.00
FL_Z = [0.00, 4.00, 8.00, 12.00]            # Ground, F1, F2, F3
CEIL_H = 3.22                               # Standard acoustic drop ceiling clear height
T_EXT = 0.40                                # Exterior brick wall thickness
T_INT = 0.16                                # Interior partition thickness
EPS = 0.010                                 # Minimum disjoint offset between different materials

# Exact GIS FID 272 ring in local (u, v) for exact footprint adherence
# Zone rectangles (all strictly orthogonal in local u, v; union matches all 36 FID 272 vertices <= 0.06m):
#   Zone A (NW 3-story wing):   u in [-14.40, +12.94], v in [+38.80, +57.50], cornice 12.60, mansard 15.80
#   Zone B (SW-NW 4-story):     u in [-26.42, -14.40], v in [ +2.25, +38.80], cornice 16.00, mansard 19.20
#   Zone C (SW 5-Bay Portal):   u in [-27.65, -26.42], v in [-16.07,  +2.25], parapet 17.50
#   Zone C_BACK (Atrium block): u in [-26.42,  -5.05], v in [-16.07,  +2.28], roof 16.40
#   Zone D_SW (SE L-wing SW):   u in [-26.44,  -5.05], v in [-52.635,-16.07], cornice 16.40, mansard 19.80
#   Zone D_SE (SE L-wing SE):   u in [ -5.05, +29.11], v in [-52.635,-33.88], cornice 16.40, mansard 19.80
#   Zone E (NE Gabled 4-story): u in [+12.94, +29.13], v in [+20.10, +38.80], cornice 16.40, gable peak 20.42
#   Zone F (Central 4-story):   u in [-14.40, +23.02], v in [ +2.28, +38.80], dark roof 16.20 + cupola 20.30 + pent 19.60
#   Zone G (2-story Lab + Banks Green Roof at z=8.00, parapet 9.10):
#     G_MAIN: u in [ -5.05, +24.14], v in [-15.92,  +2.28]
#     G_SE  : u in [ +3.10, +24.14], v in [-22.24, -15.92]
#     G_NE  : u in [+24.14, +34.80], v in [-16.17,  -0.34]
#     G_CURV: u in [ +1.15,  +3.10], v in [-17.45, -15.92]  (curved glass vestibule corner!)

def to_world(u, v, z):
    return Vector((CX + u * UX + v * VX, CY + u * UY + v * VY, z))

def world_rot_z():
    return THETA

# ---------------------------------------------------------------------------
# Pure-Python tiny PNG generator for packed crisp signage / plaques / boards
# ---------------------------------------------------------------------------
FONT_5X7 = {
    'A': ["01110","10001","10001","11111","10001","10001","10001"],
    'B': ["11110","10001","10001","11110","10001","10001","11110"],
    'C': ["01110","10001","10000","10000","10000","10001","01110"],
    'D': ["11100","10010","10001","10001","10001","10010","11100"],
    'E': ["11111","10000","10000","11110","10000","10000","11111"],
    'F': ["11111","10000","10000","11110","10000","10000","10000"],
    'G': ["01110","10001","10000","10111","10001","10001","01110"],
    'H': ["10001","10001","10001","11111","10001","10001","10001"],
    'I': ["01110","00100","00100","00100","00100","00100","01110"],
    'J': ["00111","00010","00010","00010","10010","10010","01100"],
    'K': ["10001","10010","10100","11000","10100","10010","10001"],
    'L': ["10000","10000","10000","10000","10000","10000","11111"],
    'M': ["10001","11011","10101","10101","10001","10001","10001"],
    'N': ["10001","11001","10101","10011","10001","10001","10001"],
    'O': ["01110","10001","10001","10001","10001","10001","01110"],
    'P': ["11110","10001","10001","11110","10000","10000","10000"],
    'Q': ["01110","10001","10001","10001","10101","10010","01101"],
    'R': ["11110","10001","10001","11110","10100","10010","10001"],
    'S': ["01111","10000","10000","01110","00001","00001","11110"],
    'T': ["11111","00100","00100","00100","00100","00100","00100"],
    'U': ["10001","10001","10001","10001","10001","10001","01110"],
    'V': ["10001","10001","10001","10001","10001","01010","00100"],
    'W': ["10001","10001","10001","10101","10101","11011","10001"],
    'X': ["10001","10001","01010","00100","01010","10001","10001"],
    'Y': ["10001","10001","01010","00100","00100","00100","00100"],
    'Z': ["11111","00001","00010","00100","01000","10000","11111"],
    '0': ["01110","10011","10101","10101","11001","10001","01110"],
    '1': ["00100","01100","00100","00100","00100","00100","01110"],
    '2': ["01110","10001","00001","00110","01000","10000","11111"],
    '3': ["11110","00001","00001","01110","00001","00001","11110"],
    '4': ["00010","00110","01010","10010","11111","00010","00010"],
    '5': ["11111","10000","11110","00001","00001","10001","01110"],
    '6': ["01110","10000","11110","10001","10001","10001","01110"],
    '7': ["11111","00001","00010","00100","01000","01000","01000"],
    '8': ["01110","10001","10001","01110","10001","10001","01110"],
    '9': ["01110","10001","10001","01111","00001","00010","01100"],
    '&': ["01100","10010","10100","01000","10101","10010","01101"],
    '-': ["00000","00000","00000","11111","00000","00000","00000"],
    '.': ["00000","00000","00000","00000","00000","01100","01100"],
    ':': ["00000","01100","01100","00000","01100","01100","00000"],
    '/': ["00001","00010","00010","00100","01000","01000","10000"],
    ' ': ["00000","00000","00000","00000","00000","00000","00000"],
}

def make_sign_image(name, width, height, bg_rgb, lines, border_rgb=None, accent_bar=None):
    buf = bytearray([bg_rgb[0], bg_rgb[1], bg_rgb[2], 255] * (width * height))
    def set_px(x, y, col):
        if 0 <= x < width and 0 <= y < height:
            idx = (y * width + x) * 4
            buf[idx:idx+4] = bytes((col[0], col[1], col[2], 255))
    def fill_rect(x0, y0, x1, y1, col):
        for yy in range(max(0, y0), min(height, y1)):
            row = yy * width * 4
            for xx in range(max(0, x0), min(width, x1)):
                i = row + xx * 4
                buf[i] = col[0]; buf[i+1] = col[1]; buf[i+2] = col[2]; buf[i+3] = 255
    if border_rgb:
        b = 6
        fill_rect(0, 0, width, b, border_rgb)
        fill_rect(0, height-b, width, height, border_rgb)
        fill_rect(0, 0, b, height, border_rgb)
        fill_rect(width-b, 0, width, height, border_rgb)
    if accent_bar:
        y0, y1, col = accent_bar
        fill_rect(10, y0, width-10, y1, col)
    for text, y_top, scale, col, align in lines:
        text = text.upper()
        cw = 6 * scale
        tw = len(text) * cw - scale
        if align == 'center':
            x_start = (width - tw) // 2
        elif align == 'left':
            x_start = 24
        else:
            x_start = width - tw - 24
        for ci, ch in enumerate(text):
            glyph = FONT_5X7.get(ch, FONT_5X7[' '])
            gx0 = x_start + ci * cw
            for r, row_s in enumerate(glyph):
                for c, bit in enumerate(row_s):
                    if bit == '1':
                        fill_rect(gx0 + c*scale, y_top + r*scale, gx0 + (c+1)*scale, y_top + (r+1)*scale, col)
    # Create Blender image directly (zero external files, packed inside .blend)
    img = bpy.data.images.new(name=name, width=width, height=height, alpha=True)
    # Blender image pixels are bottom-to-top floats [0..1]
    pix = [0.0] * (width * height * 4)
    inv = 1.0 / 255.0
    for y in range(height):
        src_y = height - 1 - y
        s_off = src_y * width * 4
        d_off = y * width * 4
        for k in range(width * 4):
            pix[d_off + k] = buf[s_off + k] * inv
    img.pixels.foreach_set(pix)
    img.pack()
    return img

# ---------------------------------------------------------------------------
# Procedural PBR Material Library
# ---------------------------------------------------------------------------
MATS = {}

def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out

def build_materials():
    # 1. Purdue Clinker Red-Brown Brick (rotated cleanly into local u/v frame so horizontal running-bond courses align!)
    m, nt, bsdf, _ = new_mat("HAMP_Brick_Clinker")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, -THETA)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(mp.outputs["Vector"], sep.inputs["Vector"])
    add_uv = nt.nodes.new("ShaderNodeMath"); add_uv.operation = 'ADD'
    nt.links.new(sep.outputs["X"], add_uv.inputs[0])
    nt.links.new(sep.outputs["Y"], add_uv.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_uv.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.008
    brk.inputs["Mortar Smooth"].default_value = 0.15
    brk.inputs["Color1"].default_value = (0.34, 0.115, 0.062, 1.0)
    brk.inputs["Color2"].default_value = (0.15, 0.062, 0.042, 1.0)
    brk.inputs["Mortar"].default_value = (0.48, 0.45, 0.40, 1.0)
    brk.inputs["Brick Width"].default_value = 0.24
    brk.inputs["Row Height"].default_value = 0.08
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    n_var = nt.nodes.new("ShaderNodeTexNoise")
    n_var.inputs["Scale"].default_value = 1.8
    n_var.inputs["Detail"].default_value = 5.0
    nt.links.new(mp.outputs["Vector"], n_var.inputs["Vector"])
    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = 'RGBA'; mix_c.blend_type = 'MULTIPLY'
    mix_c.inputs["Factor"].default_value = 0.22
    nt.links.new(brk.outputs["Color"], mix_c.inputs["A"])
    nt.links.new(n_var.outputs["Color"], mix_c.inputs["B"])
    nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.84
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.26; bump.inputs["Distance"].default_value = 0.012
    nt.links.new(brk.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["brick"] = m

    # 2. Pale Indiana Limestone (portal surround, cornices, belt courses, sills, bollards)
    m, nt, bsdf, _ = new_mat("HAMP_Limestone")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 4.5; ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25; cr.color_ramp.elements[0].color = (0.64, 0.60, 0.54, 1.0)
    cr.color_ramp.elements[1].position = 0.80; cr.color_ramp.elements[1].color = (0.76, 0.72, 0.66, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.72
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.08; bmp.inputs["Distance"].default_value = 0.006
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["limestone"] = m

    # 3. Scalloped Limestone Relief Spandrel Panel (cooler pale blue-gray stone contrasting warm limestone per H1!)
    m, nt, bsdf, _ = new_mat("HAMP_Limestone_Spandrel")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 6.0; ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.2; cr.color_ramp.elements[0].color = (0.46, 0.49, 0.55, 1.0)
    cr.color_ramp.elements[1].position = 0.8; cr.color_ramp.elements[1].color = (0.58, 0.60, 0.65, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.68
    MATS["spandrel_stone"] = m

    # 4. Terracotta / Copper-Red Standing-Seam Mansard & Gable Roof (matches aerial ortho!)
    m, nt, bsdf, _ = new_mat("HAMP_Terracotta_Roof")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = 'BANDS'; wv.bands_direction = 'DIAGONAL'
    wv.inputs["Scale"].default_value = 6.5; wv.inputs["Distortion"].default_value = 0.2
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.08; cr.color_ramp.elements[0].color = (0.28, 0.115, 0.085, 1.0)
    cr.color_ramp.elements[1].position = 0.25; cr.color_ramp.elements[1].color = (0.43, 0.185, 0.135, 1.0)
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.25
    bsdf.inputs["Roughness"].default_value = 0.46
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.18; bmp.inputs["Distance"].default_value = 0.02
    nt.links.new(wv.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["terracotta_roof"] = m

    # 5. Simple helper for solid/textured PBR materials
    def quick_pbr(key, name, color, rough=0.5, metal=0.0, noise_scale=0.0, bump_str=0.0):
        m, nt, bsdf, _ = new_mat(name)
        if noise_scale > 0.0:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = noise_scale; ns.inputs["Detail"].default_value = 4.0
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            cr = nt.nodes.new("ShaderNodeValToRGB")
            c0 = tuple(max(0.0, c * 0.88) for c in color[:3]) + (1.0,)
            c1 = tuple(min(1.0, c * 1.08) for c in color[:3]) + (1.0,)
            cr.color_ramp.elements[0].color = c0
            cr.color_ramp.elements[1].color = c1
            nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
            nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
            if bump_str > 0.0:
                bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = bump_str; bmp.inputs["Distance"].default_value = 0.008
                nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
                nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        else:
            bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        MATS[key] = m

    quick_pbr("roof_gray", "HAMP_Roof_Membrane_Light", (0.58, 0.59, 0.58, 1.0), 0.78, 0.0, 2.5, 0.06)
    quick_pbr("roof_dark", "HAMP_Roof_EPDM_Dark", (0.14, 0.145, 0.15, 1.0), 0.82, 0.0, 3.0, 0.05)
    quick_pbr("concrete", "HAMP_Concrete_Plaza", (0.54, 0.53, 0.50, 1.0), 0.82, 0.0, 4.0, 0.10)
    quick_pbr("concrete_struct", "HAMP_Concrete_Structural", (0.48, 0.47, 0.45, 1.0), 0.78, 0.0, 3.5, 0.08)
    quick_pbr("alum_white", "HAMP_Alum_White", (0.86, 0.87, 0.86, 1.0), 0.34, 0.35)
    quick_pbr("alum_bronze", "HAMP_Alum_DarkBronze", (0.14, 0.13, 0.12, 1.0), 0.36, 0.65)
    quick_pbr("steel_galv", "HAMP_Steel_Galv_HVAC", (0.66, 0.68, 0.70, 1.0), 0.36, 0.78, 5.0, 0.03)
    quick_pbr("steel_dark", "HAMP_Steel_Dark_LoadFrame", (0.13, 0.14, 0.16, 1.0), 0.42, 0.75)
    quick_pbr("steel_blue", "HAMP_Steel_Blue_CraneCol", (0.09, 0.25, 0.46, 1.0), 0.38, 0.55)
    quick_pbr("crane_yellow", "HAMP_Crane_SafetyYellow", (0.88, 0.64, 0.03, 1.0), 0.34, 0.25)
    quick_pbr("stainless", "HAMP_Stainless_Rail", (0.76, 0.78, 0.80, 1.0), 0.22, 0.90)
    quick_pbr("sign_white", "HAMP_Exterior_Letter_White", (0.94, 0.94, 0.93, 1.0), 0.28, 0.10)
    quick_pbr("gold_purdue", "HAMP_Purdue_Gold", (0.72, 0.55, 0.22, 1.0), 0.28, 0.82)

    # Interior architectural finishes (grounded in MSKTD 2017 PDF + Purdue academic standards)
    quick_pbr("plaster_wall", "HAMP_Int_Plaster_WarmWhite", (0.84, 0.82, 0.78, 1.0), 0.78, 0.0, 6.0, 0.02)
    quick_pbr("accent_teal", "HAMP_Int_Accent_Teal", (0.08, 0.34, 0.39, 1.0), 0.55, 0.0)
    quick_pbr("accent_navy", "HAMP_Int_Accent_Slate", (0.16, 0.20, 0.26, 1.0), 0.62, 0.0)
    quick_pbr("terrazzo", "HAMP_Int_Terrazzo_Lobby", (0.64, 0.61, 0.56, 1.0), 0.28, 0.0, 18.0, 0.02)
    quick_pbr("lab_epoxy", "HAMP_Int_Lab_EpoxyFloor", (0.44, 0.46, 0.48, 1.0), 0.34, 0.0, 8.0, 0.02)
    quick_pbr("carpet_gray", "HAMP_Int_Carpet_Slate", (0.24, 0.26, 0.29, 1.0), 0.90, 0.0, 22.0, 0.06)
    quick_pbr("tile_restroom", "HAMP_Int_Tile_Ceramic", (0.74, 0.75, 0.73, 1.0), 0.30, 0.0, 12.0, 0.03)
    quick_pbr("ceiling_act", "HAMP_Int_Ceiling_ACT", (0.88, 0.88, 0.86, 1.0), 0.86, 0.0, 16.0, 0.03)
    quick_pbr("oak_wood", "HAMP_Int_Oak_Warm", (0.48, 0.31, 0.16, 1.0), 0.42, 0.0, 7.0, 0.04)
    quick_pbr("walnut_wood", "HAMP_Int_Walnut_Trim", (0.22, 0.13, 0.07, 1.0), 0.38, 0.0, 8.0, 0.03)
    quick_pbr("laminate_white", "HAMP_Int_Table_White", (0.86, 0.87, 0.86, 1.0), 0.32, 0.0)
    quick_pbr("chair_green", "HAMP_Int_Swanlund_Green", (0.24, 0.46, 0.22, 1.0), 0.76, 0.0)
    quick_pbr("chair_black", "HAMP_Int_Chair_Charcoal", (0.12, 0.13, 0.15, 1.0), 0.58, 0.0)
    quick_pbr("seat_burgundy", "HAMP_Int_Audit_Seat", (0.20, 0.035, 0.045, 1.0), 0.78, 0.0)
    quick_pbr("chalkboard", "HAMP_Int_Chalkboard", (0.08, 0.15, 0.11, 1.0), 0.62, 0.0)
    quick_pbr("whiteboard", "HAMP_Int_Whiteboard", (0.91, 0.92, 0.92, 1.0), 0.14, 0.0)
    quick_pbr("screen_dark", "HAMP_Int_Monitor_Dark", (0.05, 0.07, 0.10, 1.0), 0.12, 0.10)
    quick_pbr("sedum_green", "HAMP_GreenRoof_Sedum", (0.16, 0.30, 0.12, 1.0), 0.88, 0.0, 12.0, 0.18)
    quick_pbr("sedum_olive", "HAMP_GreenRoof_MossOlive", (0.26, 0.32, 0.14, 1.0), 0.88, 0.0, 14.0, 0.16)
    quick_pbr("soil_bed", "HAMP_GreenRoof_Soil", (0.19, 0.14, 0.10, 1.0), 0.92, 0.0, 10.0, 0.20)
    quick_pbr("paver_tan", "HAMP_GreenRoof_Paver", (0.60, 0.57, 0.51, 1.0), 0.78, 0.0, 8.0, 0.08)

    # Transparent Architectural Glazing (clean, low-absorption architectural glass so interior shines through!)
    m, nt, bsdf, out = new_mat("HAMP_Glass_Architectural")
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.86, 0.92, 0.95, 1.0)
    glossy = nt.nodes.new("ShaderNodeBsdfGlossy")
    glossy.inputs["Color"].default_value = (0.78, 0.87, 0.94, 1.0)
    glossy.inputs["Roughness"].default_value = 0.04
    lw = nt.nodes.new("ShaderNodeLightPath")
    fres = nt.nodes.new("ShaderNodeLayerWeight"); fres.inputs["Blend"].default_value = 0.22
    # Shadow rays pass straight through glass so daylight floods Wood Commons & labs!
    nt.links.new(fres.outputs["Facing"], mix.inputs["Fac"])
    nt.links.new(transp.outputs["BSDF"], mix.inputs[1])
    nt.links.new(glossy.outputs["BSDF"], mix.inputs[2])
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    MATS["glass"] = m

    # Emissive native lighting fixtures (100% native illumination)
    def quick_emit(key, name, color, strength):
        m, nt, bsdf, out = new_mat(name)
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = color
        em.inputs["Strength"].default_value = strength
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        MATS[key] = m

    quick_emit("led_linear", "HAMP_Emit_LED_Linear", (1.0, 0.96, 0.90, 1.0), 24.0)
    quick_emit("led_highbay", "HAMP_Emit_HighBay", (1.0, 0.97, 0.92, 1.0), 28.0)
    quick_emit("sconce_glow", "HAMP_Emit_Sconce", (1.0, 0.94, 0.82, 1.0), 8.0)
    quick_emit("exit_red", "HAMP_Emit_ExitSign", (0.95, 0.08, 0.06, 1.0), 10.0)
    quick_emit("screen_glow", "HAMP_Emit_Screen", (0.72, 0.85, 0.98, 1.0), 2.8)

    # Packed PNG Directory / Plaque / Alumni Gateway / Safety Poster Materials
    def sign_mat(key, name, img, rough=0.35, emit_str=0.0):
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
        "HAMP_Directory_Tex", 512, 384, (28, 32, 38),
        [
            ("HAMPTON HALL OF CIVIL ENG.", 22, 2, (218, 178, 86), 'center'),
            ("LYLES SCHOOL OF CCE", 48, 2, (238, 238, 234), 'center'),
            ("G: WOOD COMMONS / CONNER LABS", 96, 2, (232, 235, 240), 'left'),
            ("G: HIGH-BAY CRANE LAB / 1144", 132, 2, (232, 235, 240), 'left'),
            ("1: CE OFFICE 1141 / SWANLUND", 168, 2, (232, 235, 240), 'left'),
            ("2: EAPS 2169 / GREEN ROOF LAB", 204, 2, (232, 235, 240), 'left'),
            ("3: ITAP LAB 3144 / RESEARCH", 240, 2, (232, 235, 240), 'left'),
            ("4: FACULTY OFFICES & STUDIOS", 276, 2, (232, 235, 240), 'left'),
            ("550 STADIUM MALL DRIVE", 336, 2, (196, 162, 82), 'center'),
        ],
        border_rgb=(196, 162, 82), accent_bar=(74, 78, (196, 162, 82))
    )
    sign_mat("sign_directory", "HAMP_Sign_Directory", img_dir, 0.25, 0.35)

    img_wood = make_sign_image(
        "HAMP_WoodCommons_Tex", 512, 256, (34, 42, 52),
        [
            ("LEONARD E. & MARGARET R.", 34, 2, (226, 188, 96), 'center'),
            ("WOOD COMMONS", 76, 4, (245, 245, 240), 'center'),
            ("ALUMNI GATEWAY 1888 - 2026", 156, 2, (200, 212, 224), 'center'),
            ("PURDUE CIVIL ENGINEERING", 196, 2, (226, 188, 96), 'center'),
        ],
        border_rgb=(210, 174, 88), accent_bar=(132, 136, (210, 174, 88))
    )
    sign_mat("sign_wood_commons", "HAMP_Sign_WoodCommons", img_wood, 0.28, 0.25)

    img_lab = make_sign_image(
        "HAMP_ConnerLab_Tex", 512, 256, (20, 62, 72),
        [
            ("RICK & PENNY CONNER", 34, 3, (236, 198, 100), 'center'),
            ("STRUCTURAL TEACHING LAB", 92, 2, (244, 246, 248), 'center'),
            ("SAFETY GLASSES REQUIRED", 154, 2, (250, 215, 70), 'center'),
            ("CRANE CAPACITY: 10 TONS", 196, 2, (235, 240, 244), 'center'),
        ],
        border_rgb=(220, 184, 92), accent_bar=(132, 136, (220, 184, 92))
    )
    sign_mat("sign_conner", "HAMP_Sign_ConnerLab", img_lab, 0.30, 0.20)

    img_slide = make_sign_image(
        "HAMP_LectureScreen_Tex", 512, 256, (242, 245, 248),
        [
            ("CE 371: STRUCTURAL ANALYSIS", 26, 2, (24, 48, 86), 'center'),
            ("TRUSS & BEAM BENDING MOMENTS", 68, 2, (48, 72, 110), 'center'),
            ("M(X) = R1*X - W*X*X/2", 126, 2, (160, 42, 32), 'center'),
            ("HAMP 1144  PURDUE CCE", 196, 2, (90, 96, 108), 'center'),
        ],
        border_rgb=(32, 54, 92), accent_bar=(104, 108, (196, 162, 82))
    )
    sign_mat("sign_lecture", "HAMP_Sign_LectureScreen", img_slide, 0.22, 0.18)

# ---------------------------------------------------------------------------
# Fast, Clean Mesh Batcher (per-material bmesh -> single crisp object per group)
# ---------------------------------------------------------------------------
class MeshBuilder:
    def __init__(self, name, coll):
        self.name = name
        self.coll = coll
        self.bms = {}   # mat_key -> bmesh

    def _bm(self, mat_key):
        bm = self.bms.get(mat_key)
        if bm is None:
            bm = bmesh.new()
            self.bms[mat_key] = bm
        return bm

    def box(self, mat_key, u0, u1, v0, v1, z0, z1):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        bm = self._bm(mat_key)
        pts = [
            to_world(u0, v0, z0), to_world(u1, v0, z0), to_world(u1, v1, z0), to_world(u0, v1, z0),
            to_world(u0, v0, z1), to_world(u1, v0, z1), to_world(u1, v1, z1), to_world(u0, v1, z1),
        ]
        vs = [bm.verts.new(p) for p in pts]
        faces = [
            (0, 3, 2, 1), (4, 5, 6, 7),
            (0, 1, 5, 4), (2, 3, 7, 6),
            (1, 2, 6, 5), (3, 0, 4, 7),
        ]
        for f in faces:
            bm.faces.new([vs[i] for i in f])

    def prism_uv(self, mat_key, poly_uv, z0, z1):
        if len(poly_uv) < 3 or z1 <= z0 + 1e-5:
            return
        bm = self._bm(mat_key)
        # Ensure CCW in (u, v)
        area = 0.0
        for i in range(len(poly_uv)):
            x0, y0 = poly_uv[i]
            x1, y1 = poly_uv[(i + 1) % len(poly_uv)]
            area += x0 * y1 - x1 * y0
        pts = list(poly_uv) if area > 0 else list(reversed(poly_uv))
        n = len(pts)
        bot = [bm.verts.new(to_world(u, v, z0)) for (u, v) in pts]
        top = [bm.verts.new(to_world(u, v, z1)) for (u, v) in pts]
        bm.faces.new(list(reversed(bot)))
        bm.faces.new(top)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([bot[i], bot[j], top[j], top[i]])

    def quad_3d(self, mat_key, p0, p1, p2, p3, uv_rect=False):
        bm = self._bm(mat_key)
        vs = [bm.verts.new(to_world(*p)) for p in (p0, p1, p2, p3)]
        f = bm.faces.new(vs)
        if uv_rect:
            uv_layer = bm.loops.layers.uv.verify()
            uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
            for lp, uv in zip(f.loops, uvs):
                lp[uv_layer].uv = uv

    def sign_panel(self, mat_key, u0, u1, v0, v1, z0, z1, face_dir):
        """Thin UV-mapped signboard facing face_dir in ('+u','-u','+v','-v')."""
        t = 0.025
        if face_dir == '+u':
            self.box("alum_bronze", u0, u0 + t, v0 - 0.03, v1 + 0.03, z0 - 0.03, z1 + 0.03)
            self.quad_3d(mat_key, (u0 + t + 0.006, v0, z0), (u0 + t + 0.006, v1, z0),
                         (u0 + t + 0.006, v1, z1), (u0 + t + 0.006, v0, z1), uv_rect=True)
        elif face_dir == '-u':
            self.box("alum_bronze", u0 - t, u0, v0 - 0.03, v1 + 0.03, z0 - 0.03, z1 + 0.03)
            self.quad_3d(mat_key, (u0 - t - 0.006, v1, z0), (u0 - t - 0.006, v0, z0),
                         (u0 - t - 0.006, v0, z1), (u0 - t - 0.006, v1, z1), uv_rect=True)
        elif face_dir == '+v':
            self.box("alum_bronze", u0 - 0.03, u1 + 0.03, v0, v0 + t, z0 - 0.03, z1 + 0.03)
            self.quad_3d(mat_key, (u1, v0 + t + 0.006, z0), (u0, v0 + t + 0.006, z0),
                         (u0, v0 + t + 0.006, z1), (u1, v0 + t + 0.006, z1), uv_rect=True)
        elif face_dir == '-v':
            self.box("alum_bronze", u0 - 0.03, u1 + 0.03, v0 - t, v0, z0 - 0.03, z1 + 0.03)
            self.quad_3d(mat_key, (u0, v0 - t - 0.006, z0), (u1, v0 - t - 0.006, z0),
                         (u1, v0 - t - 0.006, z1), (u0, v0 - t - 0.006, z1), uv_rect=True)

    def cyl_z(self, mat_key, uc, vc, r, z0, z1, segs=12):
        pts = [(uc + r * math.cos(2 * math.pi * k / segs),
                vc + r * math.sin(2 * math.pi * k / segs)) for k in range(segs)]
        self.prism_uv(mat_key, pts, z0, z1)

    def sloped_frustum_uv(self, mat_key, outer_uv, inner_uv, z0, z1):
        """Sloped mansard / hipped skirt connecting outer_uv at z0 to inner_uv at z1."""
        bm = self._bm(mat_key)
        n = len(outer_uv)
        vb = [bm.verts.new(to_world(u, v, z0)) for (u, v) in outer_uv]
        vt = [bm.verts.new(to_world(u, v, z1)) for (u, v) in inner_uv]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([vb[i], vb[j], vt[j], vt[i]])
        # Cap top rim subtly or leave open for recessed roof well

    def pyramid_uv(self, mat_key, base_uv, apex_uv, z0, z1):
        bm = self._bm(mat_key)
        vb = [bm.verts.new(to_world(u, v, z0)) for (u, v) in base_uv]
        va = bm.verts.new(to_world(apex_uv[0], apex_uv[1], z1))
        n = len(base_uv)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([vb[i], vb[j], va])

    def finalize(self):
        created = []
        for mat_key, bm in self.bms.items():
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            mesh = bpy.data.meshes.new(f"{self.name}_{mat_key}")
            bm.to_mesh(mesh)
            bm.free()
            mesh.materials.append(MATS[mat_key])
            obj = bpy.data.objects.new(f"{self.name}_{mat_key}", mesh)
            self.coll.objects.link(obj)
            created.append(obj)
        self.bms.clear()
        return created

def add_wall_with_openings(mb, wall_mat, lining_mat, axis, pos, t, s0, s1, z0, z1, openings,
                           inward_sign=1, add_lining=True, add_reveals=True):
    """
    Build a punched exterior or interior wall cleanly on an orthogonal grid with ZERO coplanar faces.
    axis='u': wall normal is +/-u (lies along u in [pos, pos+t] or [pos-t, pos] depending on inward_sign), spans v in [s0, s1].
      Specifically: outer face is at u = pos, inner face is at u = pos + inward_sign * t.
    axis='v': outer face is at v = pos, inner face is at v = pos + inward_sign * t, spans u in [s0, s1].
    openings: list of (os0, os1, oz0, oz1) sorted / non-overlapping rectangles.
    """
    ua = min(pos, pos + inward_sign * t)
    ub = max(pos, pos + inward_sign * t)
    # Build wall strips by collecting unique z-bands and s-segments
    z_cuts = sorted(set([z0, z1] + [z for (_, _, oz0, oz1) in openings for z in (oz0, oz1) if z0 < z < z1]))
    for zi in range(len(z_cuts) - 1):
        za, zb = z_cuts[zi], z_cuts[zi + 1]
        zmid = 0.5 * (za + zb)
        # Find openings active in this z-band
        band_ops = sorted([(max(s0, os0), min(s1, os1)) for (os0, os1, oz0, oz1) in openings
                           if oz0 <= zmid <= oz1 and os1 > s0 and os0 < s1])
        # Merge overlapping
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

    # Interior smooth painted plaster lining offset 12 mm inward (strictly disjoint from brick!)
    if add_lining and lining_mat:
        lt = 0.016
        gap = 0.012
        if inward_sign > 0:
            la, lb = pos + t + gap, pos + t + gap + lt
        else:
            la, lb = pos - t - gap - lt, pos - t - gap
        pad = 0.008
        lin_ops = [(os0 - pad, os1 + pad, oz0 - pad, oz1 + pad) for (os0, os1, oz0, oz1) in openings]
        z_cuts_l = sorted(set([z0 + 0.02, z1 - 0.02] + [z for (_, _, oz0, oz1) in lin_ops for z in (oz0, oz1) if z0 + 0.02 < z < z1 - 0.02]))
        for zi in range(len(z_cuts_l) - 1):
            za, zb = z_cuts_l[zi], z_cuts_l[zi + 1]
            zmid = 0.5 * (za + zb)
            band_ops = sorted([(max(s0 + 0.02, os0), min(s1 - 0.02, os1)) for (os0, os1, oz0, oz1) in lin_ops
                               if oz0 <= zmid <= oz1 and os1 > s0 + 0.02 and os0 < s1 - 0.02])
            cur = s0 + 0.02
            for a, b in band_ops:
                if a > cur + 1e-4:
                    if axis == 'u':
                        mb.box(lining_mat, la, lb, cur, a, za, zb)
                    else:
                        mb.box(lining_mat, cur, a, la, lb, za, zb)
                cur = max(cur, b)
            if s1 - 0.02 > cur + 1e-4:
                if axis == 'u':
                    mb.box(lining_mat, la, lb, cur, s1 - 0.02, za, zb)
                else:
                    mb.box(lining_mat, cur, s1 - 0.02, la, lb, za, zb)

    # 4-sided smooth painted plaster window reveals on the inner half of every exterior window (strictly disjoint from frames & limestone!)
    if add_reveals and lining_mat:
        if inward_sign > 0:
            ra, rb = pos + 0.205, pos + t + 0.026
        else:
            ra, rb = pos - t - 0.026, pos - 0.205
        rt = 0.014
        for (os0, os1, oz0, oz1) in openings:
            if oz1 - oz0 < 0.5 or os1 - os0 < 0.4:
                continue
            if axis == 'u':
                mb.box(lining_mat, ra, rb, os0 + 0.018, os0 + 0.018 + rt, oz0 + 0.018, oz1 - 0.018)
                mb.box(lining_mat, ra, rb, os1 - 0.018 - rt, os1 - 0.018, oz0 + 0.018, oz1 - 0.018)
                mb.box(lining_mat, ra, rb, os0 + 0.036, os1 - 0.036, oz1 - 0.018 - rt, oz1 - 0.018)
                if oz0 > z0 + 0.15:
                    mb.box(lining_mat, ra, rb, os0 + 0.036, os1 - 0.036, oz0 + 0.018, oz0 + 0.018 + rt)
            else:
                mb.box(lining_mat, os0 + 0.018, os0 + 0.018 + rt, ra, rb, oz0 + 0.018, oz1 - 0.018)
                mb.box(lining_mat, os1 - 0.018 - rt, os1 - 0.018, ra, rb, oz0 + 0.018, oz1 - 0.018)
                mb.box(lining_mat, os0 + 0.036, os1 - 0.036, ra, rb, oz1 - 0.018 - rt, oz1 - 0.018)
                if oz0 > z0 + 0.15:
                    mb.box(lining_mat, os0 + 0.036, os1 - 0.036, ra, rb, oz0 + 0.018, oz0 + 0.018 + rt)

def add_window_unit(mb, axis, outer_pos, inward_sign, os0, os1, oz0, oz1,
                    frame_mat="alum_white", cols=2, rows=2, sill_stone=True, lintel_stone=True):
    """Recessed architectural window with stone sill/lintel, perimeter frame, mullions, and disjoint glazing."""
    # Frame sits recessed 0.10 to 0.18 m from outer face
    fa = outer_pos + inward_sign * 0.10
    fb = outer_pos + inward_sign * 0.18
    f0, f1 = min(fa, fb), max(fa, fb)
    # Glass sits strictly centered between f0 and f1 with 0.012 m margin from mullions
    gm = 0.5 * (f0 + f1)
    g0, g1 = gm - 0.008, gm + 0.008
    ft = 0.055
    mt = 0.036

    def put_box(mat, p0, p1, s0, s1, z0, z1):
        if axis == 'u':
            mb.box(mat, p0, p1, s0, s1, z0, z1)
        else:
            mb.box(mat, s0, s1, p0, p1, z0, z1)

    # Outer frame (4 disjoint rails)
    put_box(frame_mat, f0, f1, os0 + 0.008, os0 + 0.008 + ft, oz0 + 0.008, oz1 - 0.008)
    put_box(frame_mat, f0, f1, os1 - 0.008 - ft, os1 - 0.008, oz0 + 0.008, oz1 - 0.008)
    put_box(frame_mat, f0, f1, os0 + 0.008 + ft + 0.004, os1 - 0.008 - ft - 0.004, oz0 + 0.008, oz0 + 0.008 + ft)
    put_box(frame_mat, f0, f1, os0 + 0.008 + ft + 0.004, os1 - 0.008 - ft - 0.004, oz1 - 0.008 - ft, oz1 - 0.008)

    # Interior mullions + disjoint glass panes
    in_s0, in_s1 = os0 + 0.008 + ft, os1 - 0.008 - ft
    in_z0, in_z1 = oz0 + 0.008 + ft, oz1 - 0.008 - ft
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
    # Individual disjoint glass panes
    for c in range(cols):
        sa = in_s0 + c * cw + (mt * 0.5 + 0.006 if c > 0 else 0.006)
        sb = in_s0 + (c + 1) * cw - (mt * 0.5 + 0.006 if c < cols - 1 else 0.006)
        for r in range(rows):
            za = in_z0 + r * rh + (mt * 0.5 + 0.006 if r > 0 else 0.006)
            zb = in_z0 + (r + 1) * rh - (mt * 0.5 + 0.006 if r < rows - 1 else 0.006)
            put_box("glass", g0, g1, sa, sb, za, zb)

    # Projecting Indiana limestone sill & flush lintel
    if sill_stone:
        sa_p = outer_pos - inward_sign * 0.06
        sb_p = outer_pos + inward_sign * 0.08
        put_box("limestone", min(sa_p, sb_p), max(sa_p, sb_p), os0 - 0.06, os1 + 0.06, oz0 - 0.13, oz0 - 0.008)
    if lintel_stone:
        la_p = outer_pos - inward_sign * 0.025
        lb_p = outer_pos + inward_sign * 0.06
        put_box("limestone", min(la_p, lb_p), max(la_p, lb_p), os0 - 0.05, os1 + 0.05, oz1 + 0.008, oz1 + 0.16)

def add_door_pair(mb, axis, outer_pos, inward_sign, os0, os1, z0, z_door=2.22, z_top=3.20, frame_mat="alum_white"):
    """Double glazed aluminum architectural entrance doors with transom."""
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
    # Outer jambs & transom bar
    put_box(frame_mat, f0, f1, os0 + 0.008, os0 + 0.065, z0 + 0.008, z_top - 0.008)
    put_box(frame_mat, f0, f1, os1 - 0.065, os1 - 0.008, z0 + 0.008, z_top - 0.008)
    put_box(frame_mat, f0, f1, os0 + 0.070, os1 - 0.070, z_door - 0.04, z_door + 0.04)
    put_box(frame_mat, f0, f1, os0 + 0.070, os1 - 0.070, z_top - 0.065, z_top - 0.008)
    # Center stile + two leaves (kickplate + rails + glass + stainless pull handles)
    sm = 0.5 * (os0 + os1)
    put_box(frame_mat, f0, f1, sm - 0.032, sm + 0.032, z0 + 0.012, z_door - 0.046)
    for (da, db) in ((os0 + 0.072, sm - 0.038), (sm + 0.038, os1 - 0.072)):
        put_box(frame_mat, f0 + 0.01, f1 - 0.01, da, db, z0 + 0.015, z0 + 0.24)
        put_box(frame_mat, f0 + 0.01, f1 - 0.01, da, db, z0 + 0.96, z0 + 1.04)
        put_box(frame_mat, f0 + 0.01, f1 - 0.01, da, db, z_door - 0.14, z_door - 0.048)
        put_box("glass", g0, g1, da + 0.01, db - 0.01, z0 + 0.25, z0 + 0.95)
        put_box("glass", g0, g1, da + 0.01, db - 0.01, z0 + 1.05, z_door - 0.15)
        # Push bar / pull handle
        ha = outer_pos + inward_sign * 0.06
        hb = outer_pos + inward_sign * 0.09
        put_box("stainless", min(ha, hb), max(ha, hb), da + 0.08, db - 0.08, z0 + 0.98, z0 + 1.02)
    # Transom glass
    if z_top > z_door + 0.16:
        put_box("glass", g0, g1, os0 + 0.074, os1 - 0.074, z_door + 0.048, z_top - 0.072)

def add_3d_text(coll, name, text, u, v, z, size, mat_key, extrude=0.045, face_dir='-u', align='LEFT'):
    """Crisp extruded 3D lettering converted to clean mesh in campus world space."""
    cd = bpy.data.curves.new(name=name + "_curve", type='FONT')
    cd.body = text
    cd.size = size
    cd.extrude = extrude
    cd.bevel_depth = 0.004
    cd.align_x = align
    cd.align_y = 'CENTER'
    cd.space_character = 1.04
    obj = bpy.data.objects.new(name, cd)
    coll.objects.link(obj)
    obj.location = to_world(u, v, z)
    # Orient text normal along face_dir
    if face_dir == '-u':
        # Facing SW (-u): local +Z points along -u, local +X points along -v (left-to-right when viewed from SW!)
        # Wait: when standing at -u looking toward +u, LEFT is +v (NW), RIGHT is -v (SE)!
        # So local +X should point toward -v (SE), local +Y toward +z, local +Z toward -u!
        rot = Matrix((
            (-VX, 0.0, -UX),
            (-VY, 0.0, -UY),
            (0.0, 1.0, 0.0),
        )).to_4x4()
    elif face_dir == '+u':
        rot = Matrix((
            (VX, 0.0, UX),
            (VY, 0.0, UY),
            (0.0, 1.0, 0.0),
        )).to_4x4()
    elif face_dir == '-v':
        rot = Matrix((
            (UX, 0.0, -VX),
            (UY, 0.0, -VY),
            (0.0, 1.0, 0.0),
        )).to_4x4()
    else:
        rot = Matrix((
            (-UX, 0.0, VX),
            (-UY, 0.0, VY),
            (0.0, 1.0, 0.0),
        )).to_4x4()
    obj.matrix_world = Matrix.Translation(to_world(u, v, z)) @ rot
    bpy.context.view_layer.update()
    # Convert font curve to clean mesh so asset is 100% portable without external font dependencies
    deps = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(deps))
    mesh.materials.append(MATS[mat_key])
    m_obj = bpy.data.objects.new(name, mesh)
    m_obj.matrix_world = obj.matrix_world.copy()
    # Bake world transform into mesh vertices
    mesh.transform(m_obj.matrix_world)
    m_obj.matrix_world = Matrix.Identity(4)
    coll.objects.link(m_obj)
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.curves.remove(cd, do_unlink=True)
    return m_obj

# ---------------------------------------------------------------------------
# PART 2: EXTERIOR ARCHITECTURE (Exact GIS FID 272 + Multi-Wing Massing)
# ---------------------------------------------------------------------------
def build_exterior(coll):
    mb = MeshBuilder("HAMP_Ext", coll)

    # Helper for standard window grids along an exterior wall
    def grid_openings(s_centers, win_w, floor_indices, sill_h=0.92, head_h=2.92):
        ops = []
        for fl in floor_indices:
            z0 = FL_Z[fl] + sill_h
            z1 = FL_Z[fl] + head_h
            for sc in s_centers:
                ops.append((sc - win_w * 0.5, sc + win_w * 0.5, z0, z1))
        return ops

    def add_belt_and_cornice(axis, outer_pos, inward_sign, s0, s1, z_cornice, belt_zs=()):
        """Limestone water table, belt courses, and stepped cornice strictly disjoint from brick."""
        out_dir = -inward_sign
        def strip(z0, z1, proj):
            pa = outer_pos + out_dir * 0.008
            pb = outer_pos + out_dir * (0.008 + proj)
            p0, p1 = min(pa, pb), max(pa, pb)
            if axis == 'u':
                mb.box("limestone", p0, p1, s0 - 0.02, s1 + 0.02, z0, z1)
            else:
                mb.box("limestone", s0 - 0.02, s1 + 0.02, p0, p1, z0, z1)
        # Ground water-table plinth (lifted 8mm off z=0 to avoid brick bottom-plane coplanarity)
        strip(0.008, 0.72, 0.06)
        strip(0.73, 0.86, 0.09)
        for bz in belt_zs:
            strip(bz, bz + 0.24, 0.07)
        # Two-step classical Indiana limestone cornice
        strip(z_cornice - 0.42, z_cornice - 0.18, 0.14)
        strip(z_cornice - 0.17, z_cornice + 0.12, 0.28)

    # =====================================================================
    # 1. ZONE C — ICONIC 5-BAY SW MAIN ENTRANCE PORTAL PAVILION (v27-v30)
    #    u = -27.65, v in [-16.07, +2.25], height z = 0..17.50
    # =====================================================================
    u_port = -27.65
    v_p0, v_p1 = -16.07, 2.25
    # In H1 photo (standing SW looking NE): LEFT = +v (NW), RIGHT = -v (SE)
    # 5 portal bays sit slightly left-of-center (v in [-10.60, +0.15]) leaving wide SE brick pier (v in [-16.07, -10.60]) for raised lettering!
    bay_w = 2.02
    bay_gap = 0.20
    # 5 bays span 5*2.02 + 4*0.20 = 10.90 m, centered around v = -5.20 -> [-10.65, +0.25]
    p_v0 = -10.65
    p_v1 = 0.25
    bay_centers = [p_v0 + 0.5 * bay_w + i * (bay_w + bay_gap) for i in range(5)]
    # 4 upper 4th-floor windows centered directly over the 5-bay portal
    u4_centers = [p_v0 + 1.35 + i * 2.73 for i in range(4)]

    portal_ops = []
    # Main 5-bay tall portal opening from z=0.05 to z=11.45 (framed by pale Indiana limestone!)
    portal_ops.append((p_v0 - 0.34, p_v1 + 0.34, 0.00, 11.55))
    # 4 brick-framed 4th-floor windows (z = 12.85..15.30)
    for vc in u4_centers:
        portal_ops.append((vc - 0.96, vc + 0.96, 12.85, 15.30))

    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', u_port, T_EXT, v_p0, v_p1, 0.00, 17.50,
                           portal_ops, inward_sign=1, add_lining=True, add_reveals=False)
    # 4th-floor window units + reveals
    for vc in u4_centers:
        add_window_unit(mb, 'u', u_port, 1, vc - 0.96, vc + 0.96, 12.85, 15.30,
                        frame_mat="alum_white", cols=2, rows=2, sill_stone=True, lintel_stone=True)
    # Side return walls of projecting pavilion (v27->v28 at v=-16.07, v29->v30 at v=+2.25)
    mb.box("brick", -27.65, -26.42, -16.07, -15.67, 0.00, 17.50)
    mb.box("brick", -27.65, -26.42, 1.85, 2.25, 0.00, 17.50)
    # Continuous limestone water table (SE & NW piers), belt course above portal (z=12.05), cornice & coping (z=17.50)
    mb.box("limestone", u_port - 0.08, u_port - 0.008, v_p0 - 0.04, p_v0 - 0.38, 0.00, 0.95)
    mb.box("limestone", u_port - 0.08, u_port - 0.008, p_v1 + 0.38, v_p1 + 0.04, 0.00, 0.95)
    # Horizontal limestone water-table accent band on SE pier right under lettering (per H2!)
    mb.box("limestone", u_port - 0.07, u_port - 0.008, v_p0 - 0.04, p_v0 - 0.38, 2.78, 3.04)
    mb.box("limestone", u_port - 0.07, u_port - 0.008, p_v1 + 0.38, v_p1 + 0.04, 2.78, 3.04)
    # Continuous belt course across full pavilion above 5-bay portal
    mb.box("limestone", u_port - 0.11, u_port - 0.008, v_p0 - 0.06, v_p1 + 0.06, 11.95, 12.30)
    # Pavilion limestone cornice & parapet cap
    mb.box("limestone", u_port - 0.16, u_port - 0.008, v_p0 - 0.08, v_p1 + 0.08, 16.55, 16.82)
    mb.box("limestone", u_port - 0.30, u_port - 0.008, v_p0 - 0.12, v_p1 + 0.12, 16.83, 17.16)
    mb.box("limestone", u_port - 0.10, u_port + 0.46, v_p0 - 0.08, v_p1 + 0.08, 17.51, 17.66)

    # Iconic Pale Indiana Limestone 5-Bay Portal Frame (outer jambs, 4 vertical piers, top lintel)
    mb.box("limestone", u_port - 0.10, u_port + 0.38, p_v0 - 0.33, p_v0 - 0.02, 0.00, 11.54)
    mb.box("limestone", u_port - 0.10, u_port + 0.38, p_v1 + 0.02, p_v1 + 0.33, 0.00, 11.54)
    mb.box("limestone", u_port - 0.12, u_port + 0.38, p_v0 - 0.35, p_v1 + 0.35, 11.18, 11.54)
    # 4 vertical limestone mullions between the 5 bays
    for i in range(4):
        vm = p_v0 + (i + 1) * bay_w + i * bay_gap
        mb.box("limestone", u_port - 0.08, u_port + 0.36, vm + 0.008, vm + bay_gap - 0.008, 0.00, 11.17)

    # Inside each of the 5 portal bays:
    #  - Ground double aluminum glazed doors (z = 0.85..3.15, matching top of entry steps landing at z=0.85?
    #    Wait: interior ground floor is z = 0.00! Let's step plaza subtly down from z=0.00 at entry doors to z=-0.65 at Stadium Mall steps,
    #    OR keep doors at z=0.00 and wide concrete plinth/terrace steps rising z=0.00->0.00?
    #    WAIT: GIS ground is z=0.00; building base must sit cleanly on z=0.00 without sinking below 0!
    #    So let's build wide architectural entry terrace steps rising z = 0.00 -> 0.56 m right outside the 5 doors,
    #    with interior vestibule landing at z = 0.56 stepping gently down inside OR keeping doors opening at z=0.56->2.86 above terrace!
    #    Even cleaner: build an 0.48 m raised stone entry landing (z=0.00..0.48, 3 wide granite/concrete steps down to z=0.00 with 4 stainless handrails + 2 flanking stone light bollards)
    #    and inside Wood Commons have a 3-step wide terrazzo grand entry ramp/stair inside the vestibule (z=0.48 down to z=0.00) so exterior & interior match seamlessly!)
    z_land = 0.48
    for i, bc in enumerate(bay_centers):
        bs0, bs1 = bc - 0.5 * bay_w + 0.012, bc + 0.5 * bay_w - 0.012
        # Ground doors (z = 0.48 -> 2.75) + tall 2-story atrium curtainwall (z = 2.78 -> 6.80)
        add_door_pair(mb, 'u', u_port, 1, bs0, bs1, z_land, z_door=z_land + 2.24, z_top=z_land + 2.28, frame_mat="alum_white")
        add_window_unit(mb, 'u', u_port, 1, bs0, bs1, 2.82, 6.85, frame_mat="alum_white", cols=2, rows=2, sill_stone=False, lintel_stone=False)
        # Scalloped limestone relief medallion spandrel panel (z = 6.90 -> 8.85, per H1!)
        mb.box("spandrel_stone", u_port + 0.06, u_port + 0.34, bs0 + 0.01, bs1 - 0.01, 6.90, 8.85)
        # Raised scalloped/molded border + square sculpted CE emblem medallion relief
        mb.box("limestone", u_port + 0.02, u_port + 0.055, bc - 0.44, bc + 0.44, 7.30, 8.45)
        mb.box("spandrel_stone", u_port + 0.005, u_port + 0.018, bc - 0.32, bc + 0.32, 7.46, 8.29)
        mb.box("limestone", u_port - 0.012, u_port + 0.002, bc - 0.16, bc + 0.16, 7.66, 8.08)
        # 3rd-floor window inside portal top (z = 8.92 -> 11.12)
        add_window_unit(mb, 'u', u_port, 1, bs0, bs1, 8.92, 11.12, frame_mat="alum_white", cols=2, rows=2, sill_stone=False, lintel_stone=False)

    # 6 Cylindrical White-Glass Architectural Wall Sconces on the 6 limestone portal piers/jambs (per H1/H2!)
    sconce_vs = [p_v0 - 0.17] + [p_v0 + (i + 1) * bay_w + (i + 0.5) * bay_gap for i in range(4)] + [p_v1 + 0.17]
    for sv in sconce_vs:
        mb.box("alum_bronze", u_port - 0.16, u_port - 0.11, sv - 0.06, sv + 0.06, 2.68, 2.74)
        mb.box("alum_bronze", u_port - 0.16, u_port - 0.11, sv - 0.06, sv + 0.06, 3.16, 3.22)
        mb.cyl_z("sconce_glow", u_port - 0.18, sv, 0.085, 2.75, 3.15, segs=12)

    # Wide Architectural Entry Steps, Landing, 4 Stainless Handrails & 2 Tall Light Bollards (per H1 & ce_history_front.jpg)
    mb.box("concrete", u_port - 2.35, u_port - 0.01, p_v0 - 0.90, p_v1 + 0.90, 0.00, z_land)
    for st in range(3):
        sz1 = z_land * (3 - st) / 3.0
        su0 = u_port - 2.35 - (st + 1) * 0.42
        su1 = u_port - 2.35 - st * 0.42
        mb.box("concrete", su0, su1, p_v0 - 0.90, p_v1 + 0.90, 0.00, sz1)
    # Flanking low brick/limestone cheek walls + tall entry light bollards
    for bv in (p_v0 - 1.25, p_v1 + 1.25):
        mb.box("brick", u_port - 3.65, u_port - 0.05, bv - 0.32, bv + 0.32, 0.00, 0.85)
        mb.box("limestone", u_port - 3.70, u_port - 0.02, bv - 0.36, bv + 0.36, 0.86, 0.98)
        # Tall vertical light bollard (per ce_history_front.jpg!)
        mb.box("limestone", u_port - 3.20, u_port - 2.86, bv - 0.16, bv + 0.16, 0.99, 2.55)
        mb.box("sconce_glow", u_port - 3.14, u_port - 2.92, bv - 0.11, bv + 0.11, 2.15, 2.48)
    # 4 white/stainless stair handrails across steps
    for rv in (p_v0 - 0.55, p_v0 + 2.80, p_v0 + 6.40, p_v1 + 0.55):
        for pu, pz in ((u_port - 2.20, z_land), (u_port - 3.50, 0.14)):
            mb.cyl_z("alum_white", pu, rv, 0.028, pz, pz + 0.94, segs=8)
        # Sloped handrail bar
        mb.quad_3d("alum_white",
                   (u_port - 3.55, rv - 0.025, 1.06), (u_port - 2.15, rv - 0.025, z_land + 0.92),
                   (u_port - 2.15, rv + 0.025, z_land + 0.96), (u_port - 3.55, rv + 0.025, 1.10))

    # Raised White 3D Exterior Facade Signage on SE Brick Pier (strictly fitted inside brick pier v in [-15.80, -11.05]!)
    sign_lines = [
        ("DELON & ELIZABETH HAMPTON", -11.12, 5.55, 0.255),
        ("HALL OF CIVIL ENGINEERING", -11.12, 5.12, 0.255),
        ("CHRISTOPHER B. AND SUSAN S. BURKE", -11.12, 4.56, 0.165),
        ("GRADUATE PROGRAM OF", -11.12, 4.28, 0.165),
        ("CIVIL ENGINEERING", -11.12, 4.00, 0.165),
    ]
    for idx, (txt, sv, sz, sc) in enumerate(sign_lines):
        add_3d_text(coll, f"HAMP_ExtSign_{idx}", txt, u_port - 0.032, sv, sz, sc, "sign_white", extrude=0.028, face_dir='-u', align='LEFT')

    # =====================================================================
    # 2. ZONE B — SW-NW 4-STORY BRICK WING (v30-v33-v34, u=-26.42..-14.40, v=+2.25..+38.80)
    # =====================================================================
    # SW Stadium Mall facade (u = -26.42, v in [+2.25, +38.80], z = 0..16.00)
    # Paired windows across 5 structural bays + secondary stepped entry around v = 32.7
    b_pairs_v = [5.4, 7.6, 11.4, 13.6, 17.4, 19.6, 23.4, 25.6, 29.0, 36.2]
    ops_b_sw = grid_openings(b_pairs_v, 1.55, [0, 1, 2, 3], 0.92, 2.95)
    # Secondary entry door at v = 32.7 (v32) on Ground floor + window above on F1-F3
    ops_b_sw.append((31.55, 33.85, 0.00, 3.10))
    for fl in (1, 2, 3):
        ops_b_sw.append((31.70, 33.70, FL_Z[fl] + 0.92, FL_Z[fl] + 2.95))
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', -26.42, T_EXT, 2.25, 38.80, 0.00, 16.00, ops_b_sw, inward_sign=1)
    for (s0, s1, z0, z1) in ops_b_sw:
        if z0 < 0.1:
            add_door_pair(mb, 'u', -26.42, 1, s0, s1, 0.00, 2.24, 3.10, "alum_white")
            mb.box("limestone", -26.52, -26.43, s0 - 0.25, s1 + 0.25, 3.11, 3.40)
            mb.box("concrete", -27.80, -26.43, s0 - 0.60, s1 + 0.60, 0.00, 0.18)
        else:
            add_window_unit(mb, 'u', -26.42, 1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    add_belt_and_cornice('u', -26.42, 1, 2.25, 38.80, 16.00, belt_zs=(3.82, 11.82))

    # NW return of Zone B (v33->v34: v = +38.80, u in [-26.42, -14.40], z = 0..16.00)
    ops_b_nw = grid_openings([-23.4, -20.4, -17.4], 1.65, [0, 1, 2, 3])
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', 38.80, T_EXT, -26.42, -14.40, 0.00, 16.00, ops_b_nw, inward_sign=-1)
    for (s0, s1, z0, z1) in ops_b_nw:
        add_window_unit(mb, 'v', 38.80, -1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    add_belt_and_cornice('v', 38.80, -1, -26.42, -14.40, 16.00, belt_zs=(3.82, 11.82))

    # =====================================================================
    # 3. ZONE A — NW 3-STORY CORNER WING (v34-v35-v00-v01, cornice 12.60, mansard 15.80)
    #    u in [-14.40, +12.94], v in [+38.80, +57.50]
    # =====================================================================
    # SW face (v34->v35: u = -14.40, v in [+38.80, +57.50])
    ops_a_sw = grid_openings([42.0, 44.6, 48.2, 50.8, 54.4], 1.60, [0, 1, 2])
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', -14.40, T_EXT, 38.80, 57.50, 0.00, 12.60, ops_a_sw, inward_sign=1)
    for (s0, s1, z0, z1) in ops_a_sw:
        add_window_unit(mb, 'u', -14.40, 1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    add_belt_and_cornice('u', -14.40, 1, 38.80, 57.50, 12.60, belt_zs=(3.82, 7.82))

    # NW end face (v35->v00: v = +57.50, u in [-14.40, +12.94])
    ops_a_nw = grid_openings([-11.0, -8.4, -4.6, -2.0, 1.8, 4.4, 8.2, 10.6], 1.60, [0, 1, 2])
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', 57.50, T_EXT, -14.40, 12.94, 0.00, 12.60, ops_a_nw, inward_sign=-1)
    for (s0, s1, z0, z1) in ops_a_nw:
        add_window_unit(mb, 'v', 57.50, -1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    add_belt_and_cornice('v', 57.50, -1, -14.40, 12.94, 12.60, belt_zs=(3.82, 7.82))

    # NE face of Zone A (v00->v01: u = +12.94, v in [+38.80, +57.50], visible in ce_history_back.jpg!)
    ops_a_ne = grid_openings([42.0, 44.6, 48.2, 50.8, 54.4], 1.60, [0, 1, 2])
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', 12.94, T_EXT, 38.80, 57.50, 0.00, 12.60, ops_a_ne, inward_sign=-1)
    for (s0, s1, z0, z1) in ops_a_ne:
        add_window_unit(mb, 'u', 12.94, -1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    add_belt_and_cornice('u', 12.94, -1, 38.80, 57.50, 12.60, belt_zs=(3.82, 7.82))

    # =====================================================================
    # 4. ZONE E — NE 4-STORY GABLED PAVILION (v01-v02-v03-v04, ce_history_back.jpg!)
    #    u in [+12.94, +29.13], v in [+20.10, +38.80], cornice 16.40, gable peak 20.42
    # =====================================================================
    # NW side of Zone E (v01->v02: v = +38.80, u in [+12.94, +29.13])
    ops_e_nw = grid_openings([16.0, 19.6, 23.2, 26.4], 1.65, [0, 1, 2, 3])
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', 38.80, T_EXT, 12.94, 29.13, 0.00, 16.40, ops_e_nw, inward_sign=-1)
    for (s0, s1, z0, z1) in ops_e_nw:
        add_window_unit(mb, 'v', 38.80, -1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    add_belt_and_cornice('v', 38.80, -1, 12.94, 29.13, 16.40, belt_zs=(7.82, 11.82))

    # NE Gabled Entrance Face (v02->v03: u = +29.13, v in [+20.10, +38.80])
    # Exact composition from ce_history_back.jpg:
    #   - Center 3-story limestone-framed glazed stair/entrance bay (v in [27.35, 31.55], z = 0.00..11.20)
    #   - Flanking paired windows on both sides (left: 22.0, 24.4; right: 34.5, 36.9) on floors 0,1,2,3
    #   - Plus center pair on Floor 3 (28.3, 30.6) right above the glazed entrance!
    ops_e_ne = [(27.35, 31.55, 0.00, 11.15)]
    ops_e_ne += grid_openings([22.1, 24.4, 34.5, 36.8], 1.48, [0, 1, 2, 3], 0.90, 2.90)
    ops_e_ne += grid_openings([28.35, 30.55], 1.48, [3], 0.90, 2.90)
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', 29.13, T_EXT, 20.10, 38.80, 0.00, 16.40, ops_e_ne, inward_sign=-1)
    # Center glazed entry doors + 3-story curtainwall + limestone surround
    mb.box("limestone", 28.80, 29.21, 27.08, 27.34, 0.00, 11.42)
    mb.box("limestone", 28.80, 29.21, 31.56, 31.82, 0.00, 11.42)
    mb.box("limestone", 28.80, 29.22, 27.06, 31.84, 11.16, 11.44)
    add_door_pair(mb, 'u', 29.13, -1, 27.40, 31.50, 0.00, 2.26, 3.05, "alum_white")
    add_window_unit(mb, 'u', 29.13, -1, 27.40, 31.50, 3.12, 7.10, "alum_white", cols=3, rows=2, sill_stone=False, lintel_stone=False)
    add_window_unit(mb, 'u', 29.13, -1, 27.40, 31.50, 7.18, 11.10, "alum_white", cols=3, rows=2, sill_stone=False, lintel_stone=False)
    # Flanking windows + vertical limestone pier accent strips (per ce_history_back.jpg!)
    for (s0, s1, z0, z1) in ops_e_ne[1:]:
        add_window_unit(mb, 'u', 29.13, -1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    for pv in (21.15, 25.35, 33.55, 37.75):
        mb.box("limestone", 29.14, 29.21, pv - 0.11, pv + 0.11, 0.86, 16.00)
    add_belt_and_cornice('u', 29.13, -1, 20.10, 38.80, 16.40, belt_zs=(7.82, 11.82))
    # Concrete steps & bollard plaza at NE entrance (tight to footprint)
    mb.box("concrete", 29.14, 30.80, 26.80, 32.10, 0.00, 0.22)
    for bv in (26.6, 28.0, 30.9, 32.3):
        mb.cyl_z("limestone", 31.15, bv, 0.14, 0.00, 0.92, segs=10)

    # Brick Gable Pediment + Circular Limestone Oculus Medallion + Pitched Terracotta Roof (z = 16.40..20.42)
    vm_e = 29.45
    z_g0, z_g1 = 16.40, 20.42
    # Triangular brick gable wall at u = 28.73..29.13
    bm_b = mb._bm("brick")
    for uu, flip in ((29.13, False), (28.73, True)):
        p_a = bm_b.verts.new(to_world(uu, 20.10, z_g0))
        p_b = bm_b.verts.new(to_world(uu, 38.80, z_g0))
        p_c = bm_b.verts.new(to_world(uu, vm_e, z_g1))
        bm_b.faces.new([p_c, p_b, p_a] if flip else [p_a, p_b, p_c])
    # Circular limestone oculus medallion centered in gable pediment (per ce_history_back.jpg!)
    segs_oc = 16
    oc_r_out, oc_r_in = 1.05, 0.72
    oc_z = 18.25
    for k in range(segs_oc):
        a0 = 2 * math.pi * k / segs_oc
        a1 = 2 * math.pi * (k + 1) / segs_oc
        v0a, z0a = vm_e + oc_r_out * math.cos(a0), oc_z + oc_r_out * math.sin(a0)
        v1a, z1a = vm_e + oc_r_out * math.cos(a1), oc_z + oc_r_out * math.sin(a1)
        v0i, z0i = vm_e + oc_r_in * math.cos(a0), oc_z + oc_r_in * math.sin(a0)
        v1i, z1i = vm_e + oc_r_in * math.cos(a1), oc_z + oc_r_in * math.sin(a1)
        mb.quad_3d("limestone", (29.22, v0a, z0a), (29.22, v1a, z1a), (29.22, v1i, z1i), (29.22, v0i, z0i))
        mb.quad_3d("spandrel_stone", (29.18, vm_e, oc_z), (29.18, v0i, z0i), (29.18, v1i, z1i), (29.18, vm_e, oc_z + 0.001))
    # Cross tracery bars inside oculus
    mb.box("limestone", 29.19, 29.24, vm_e - 0.72, vm_e + 0.72, oc_z - 0.07, oc_z + 0.07)
    mb.box("limestone", 29.19, 29.24, vm_e - 0.07, vm_e + 0.07, oc_z - 0.72, oc_z + 0.72)
    # Pitched terracotta standing-seam gable roof slopes over Zone E (u in [12.94, 29.25])
    mb.quad_3d("terracotta_roof", (12.94, 20.00, z_g0), (29.25, 20.00, z_g0), (29.25, vm_e, z_g1 + 0.08), (12.94, vm_e, z_g1 + 0.08))
    mb.quad_3d("terracotta_roof", (29.25, 38.90, z_g0), (12.94, 38.90, z_g0), (12.94, vm_e, z_g1 + 0.08), (29.25, vm_e, z_g1 + 0.08))
    # Limestone raking cornice on NE gable
    mb.quad_3d("limestone", (29.14, 20.00, z_g0), (29.36, 20.00, z_g0), (29.36, vm_e, z_g1 + 0.14), (29.14, vm_e, z_g1 + 0.14))
    mb.quad_3d("limestone", (29.36, 38.90, z_g0), (29.14, 38.90, z_g0), (29.14, vm_e, z_g1 + 0.14), (29.36, vm_e, z_g1 + 0.14))
    # Back gable closeout at u = 12.94
    bm_b2 = mb._bm("brick")
    bm_b2.faces.new([
        bm_b2.verts.new(to_world(12.94, 38.80, z_g0)),
        bm_b2.verts.new(to_world(12.94, 20.10, z_g0)),
        bm_b2.verts.new(to_world(12.94, vm_e, z_g1)),
    ])

    # SE return of Zone E (v03->v04: v = +20.10, u in [+23.02, +29.13])
    ops_e_se = grid_openings([25.2, 27.4], 1.45, [0, 1, 2, 3])
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', 20.10, T_EXT, 23.02, 29.13, 0.00, 16.40, ops_e_se, inward_sign=1)
    for (s0, s1, z0, z1) in ops_e_se:
        add_window_unit(mb, 'v', 20.10, 1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    add_belt_and_cornice('v', 20.10, 1, 23.02, 29.13, 16.40, belt_zs=(7.82, 11.82))

    # =====================================================================
    # 5. ZONE F — CENTRAL 4-STORY NE WALL (v04->v06: u = +23.02, v in [+2.28, +20.10])
    #    + SE step-down wall facing over Green Roof (v = +2.28, u in [-5.05, +23.02], z = 8.00..16.20)
    # =====================================================================
    ops_f_ne = grid_openings([5.2, 8.2, 11.2, 14.2, 17.2], 1.70, [0, 1, 2, 3])
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', 23.02, T_EXT, 2.28, 20.10, 0.00, 16.20, ops_f_ne, inward_sign=-1)
    for (s0, s1, z0, z1) in ops_f_ne:
        add_window_unit(mb, 'u', 23.02, -1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    add_belt_and_cornice('u', 23.02, -1, 2.28, 20.10, 16.20, belt_zs=(3.82, 7.82, 11.82))

    # Upper wall of Zone F overlooking M. Katherine Banks Green Roof (v = +2.28, u in [-5.05, +23.02], z = 8.00..16.20)
    # Includes glazed double doors from Floor 2 Study Lounge right onto the Green Roof at u = +4.5..+7.0!
    ops_f_gr = [(4.60, 6.80, 8.00, 11.00)]
    ops_f_gr += grid_openings([-2.2, 1.2, 10.2, 13.6, 17.0, 20.2], 1.80, [2, 3], 0.90, 2.90)
    ops_f_gr += grid_openings([5.7], 1.80, [3], 0.90, 2.90)
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', 2.28, T_EXT, -5.05, 23.02, 8.00, 16.20, ops_f_gr, inward_sign=1)
    add_door_pair(mb, 'v', 2.28, 1, 4.60, 6.80, 8.00, 10.24, 11.00, "alum_white")
    for (s0, s1, z0, z1) in ops_f_gr[1:]:
        add_window_unit(mb, 'v', 2.28, 1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    mb.box("limestone", -5.05, 23.02, 2.02, 2.27, 15.96, 16.26)

    # =====================================================================
    # 6. ZONE D — SE L-SHAPED 4-STORY ACADEMIC WING (1986/88 Addition)
    #    v27->v24 (SW), v24->v22 (SE), v22->v20 (NE end), v20->v18 (inner NW), v18->v17 (inner NE)
    # =====================================================================
    # SW Stadium Mall facade of L-wing (u = -26.44, v in [-52.635, -16.07], z = 0..16.40)
    d_sw_vs = [-49.8, -46.8, -43.8, -32.2, -29.2, -26.2, -23.2, -20.0]
    ops_d_sw = grid_openings(d_sw_vs, 1.85, [0, 1, 2, 3], 0.90, 2.95)
    # Secondary stepped entrance at v25-v26 (v = -39.9..-34.4, centered at -37.2)
    ops_d_sw.append((-38.50, -35.90, 0.00, 3.15))
    for fl in (1, 2, 3):
        ops_d_sw.append((-38.30, -36.10, FL_Z[fl] + 0.90, FL_Z[fl] + 2.95))
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', -26.44, T_EXT, -52.635, -16.07, 0.00, 16.40, ops_d_sw, inward_sign=1)
    for (s0, s1, z0, z1) in ops_d_sw:
        if z0 < 0.1:
            add_door_pair(mb, 'u', -26.44, 1, s0, s1, 0.00, 2.24, 3.15, "alum_white")
            mb.box("limestone", -26.58, -26.45, s0 - 0.30, s1 + 0.30, 3.16, 3.48)
            mb.box("concrete", -28.00, -26.45, s0 - 0.80, s1 + 0.80, 0.00, 0.22)
        else:
            add_window_unit(mb, 'u', -26.44, 1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    # Vertical brick pilasters & horizontal limestone spandrel bands (matching aerial & H1 right wing!)
    for pv in (-51.4, -48.3, -45.3, -41.5, -34.0, -30.7, -27.7, -24.7, -21.6, -17.8):
        mb.box("brick", -26.58, -26.448, pv - 0.24, pv + 0.24, 0.86, 15.96)
    add_belt_and_cornice('u', -26.44, 1, -52.635, -16.07, 16.40, belt_zs=(3.78, 7.78, 11.78))

    # SE Engineering Mall facade of L-wing (v = -52.635, u in [-26.44, +29.11], z = 0..16.40)
    d_se_us = [-23.2, -19.8, -16.4, -13.0, -9.6, -6.2, -2.8, 5.2, 8.6, 12.0, 15.4, 18.8, 22.2, 25.8]
    ops_d_se = grid_openings(d_se_us, 1.95, [0, 1, 2, 3], 0.90, 2.95)
    # SE entrance near v23 (u = +1.3)
    ops_d_se.append((0.00, 2.60, 0.00, 3.15))
    for fl in (1, 2, 3):
        ops_d_se.append((0.20, 2.40, FL_Z[fl] + 0.90, FL_Z[fl] + 2.95))
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', -52.635, T_EXT, -26.44, 29.11, 0.00, 16.40, ops_d_se, inward_sign=1)
    for (s0, s1, z0, z1) in ops_d_se:
        if z0 < 0.1:
            add_door_pair(mb, 'v', -52.635, 1, s0, s1, 0.00, 2.24, 3.15, "alum_white")
            mb.box("limestone", s0 - 0.30, s1 + 0.30, -52.78, -52.643, 3.16, 3.48)
            mb.box("concrete", s0 - 0.80, s1 + 0.80, -54.10, -52.643, 0.00, 0.22)
        else:
            add_window_unit(mb, 'v', -52.635, 1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    for pu in (-25.0, -21.5, -18.1, -14.7, -11.3, -7.9, -4.5, -1.0, 3.6, 6.9, 10.3, 13.7, 17.1, 20.5, 24.0, 27.6):
        mb.box("brick", pu - 0.24, pu + 0.24, -52.78, -52.643, 0.86, 15.96)
    add_belt_and_cornice('v', -52.635, 1, -26.44, 29.11, 16.40, belt_zs=(3.78, 7.78, 11.78))

    # NE end face of SE L-wing (v22->v20: u = +29.11, v in [-52.635, -33.88], z = 0..16.40)
    ops_d_ne = grid_openings([-49.4, -45.6, -41.4, -37.2], 2.00, [0, 1, 2, 3], 0.90, 2.95)
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', 29.11, T_EXT, -52.635, -33.88, 0.00, 16.40, ops_d_ne, inward_sign=-1)
    for (s0, s1, z0, z1) in ops_d_ne:
        add_window_unit(mb, 'u', 29.11, -1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    add_belt_and_cornice('u', 29.11, -1, -52.635, -33.88, 16.40, belt_zs=(3.78, 7.78, 11.78))

    # Inner Courtyard NW face of SE leg (v20->v18: v = -33.88, u in [-5.05, +29.11], z = 0..16.40)
    ops_d_in_nw = grid_openings([-1.8, 2.2, 6.2, 10.2, 14.2, 18.2, 22.2, 26.0], 1.90, [0, 1, 2, 3], 0.90, 2.95)
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', -33.88, T_EXT, -5.05, 29.11, 0.00, 16.40, ops_d_in_nw, inward_sign=-1)
    for (s0, s1, z0, z1) in ops_d_in_nw:
        add_window_unit(mb, 'v', -33.88, -1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    add_belt_and_cornice('v', -33.88, -1, -5.05, 29.11, 16.40, belt_zs=(3.78, 7.78, 11.78))

    # Inner Courtyard NE face of SW leg (v18->v17: u = -5.05, v in [-33.88, -15.92], z = 0..16.40)
    # Plus upper 2 stories overlooking Green Roof (u = -5.05, v in [-15.92, +2.28], z = 8.00..16.40)
    ops_d_in_ne = grid_openings([-30.4, -26.8, -23.2, -19.6], 1.85, [0, 1, 2, 3], 0.90, 2.95)
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', -5.05, T_EXT, -33.88, -15.92, 0.00, 16.40, ops_d_in_ne, inward_sign=-1)
    for (s0, s1, z0, z1) in ops_d_in_ne:
        add_window_unit(mb, 'u', -5.05, -1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    add_belt_and_cornice('u', -5.05, -1, -33.88, -15.92, 16.40, belt_zs=(3.78, 7.78, 11.78))

    ops_c_over_gr = grid_openings([-12.5, -8.5, -4.5, -0.5], 1.85, [2, 3], 0.90, 2.95)
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', -5.05, T_EXT, -15.92, 2.28, 8.00, 16.40, ops_c_over_gr, inward_sign=-1)
    for (s0, s1, z0, z1) in ops_c_over_gr:
        add_window_unit(mb, 'u', -5.05, -1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    mb.box("limestone", -5.04, -4.80, -15.92, 2.28, 16.10, 16.42)

    # =====================================================================
    # 7. ZONE G — 2-STORY HIGH-BAY STRUCTURAL LAB WING + CURVED GLASS CORNER
    #    + M. KATHERINE BANKS GREEN ROOF LABORATORY (z = 8.00 deck, 9.10 parapet)
    # =====================================================================
    # Courtyard-facing SE wall of Zone G (v12->v13: v = -22.24, u in [+3.10, +24.14], z = 0..9.10)
    # Features 2 dark-steel overhead roll-up garage doors for Conner Structural Lab & High-Bay Lab (per MSKTD 2017 PDF!)
    ops_g_se = [(6.20, 9.80, 0.00, 3.60), (15.00, 18.80, 0.00, 4.40)]
    ops_g_se += grid_openings([12.4, 21.4], 1.80, [0, 1], 0.95, 2.95)
    ops_g_se += [(6.40, 9.60, 4.85, 7.05)]  # clerestory above Lab 2 roll-up door
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', -22.24, T_EXT, 3.10, 24.14, 0.00, 9.10, ops_g_se, inward_sign=1)
    # Overhead sectional roll-up garage doors with vision lites
    for (du0, du1, dz0, dz1) in ((6.20, 9.80, 0.00, 3.60), (15.00, 18.80, 0.00, 4.40)):
        mb.box("steel_dark", du0 + 0.02, du1 - 0.02, -22.08, -21.96, dz0 + 0.02, dz1 - 0.02)
        # Horizontal sectional grooves & glazed vision row at z = 1.65..2.10
        for rz in (0.65, 1.30, 2.35, 3.00):
            if rz < dz1 - 0.15:
                mb.box("alum_bronze", du0 + 0.04, du1 - 0.04, -22.12, -22.09, rz, rz + 0.04)
        for pane in range(4):
            pw = (du1 - du0 - 0.50) / 4.0
            pu0 = du0 + 0.16 + pane * (pw + 0.06)
            mb.box("glass", pu0, pu0 + pw, -22.11, -21.93, 1.65, 2.08)
    for (s0, s1, z0, z1) in ops_g_se[2:]:
        add_window_unit(mb, 'v', -22.24, 1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    mb.box("limestone", 3.06, 24.18, -22.34, -21.80, 9.11, 9.28)

    # NE projecting High-Bay Crane Lab bay (v08->v09->v10->v11->v12, z = 0..9.10)
    # NW face (v08->v09: v = -0.34, u in [+24.14, +34.80])
    ops_g_nw = grid_openings([26.8, 29.8, 32.6], 1.90, [0, 1], 1.10, 3.05)
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', -0.34, T_EXT, 24.14, 34.80, 0.00, 9.10, ops_g_nw, inward_sign=-1)
    for (s0, s1, z0, z1) in ops_g_nw:
        add_window_unit(mb, 'v', -0.34, -1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    # NE end face of High-Bay Crane Lab (v09->v10: u = +34.80, v in [-16.17, -0.34]) with tall service roll-up + clerestory glazing!
    ops_g_ne = [(-10.50, -6.10, 0.00, 4.60)] + grid_openings([-13.4, -3.2], 2.00, [0, 1], 1.00, 3.00) + [(-10.50, -6.10, 5.20, 7.20)]
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', 34.80, T_EXT, -16.17, -0.34, 0.00, 9.10, ops_g_ne, inward_sign=-1)
    mb.box("steel_dark", 34.50, 34.66, -10.48, -6.12, 0.02, 4.58)
    for rz in (0.80, 1.60, 2.40, 3.20, 4.00):
        mb.box("alum_bronze", 34.67, 34.70, -10.46, -6.14, rz, rz + 0.04)
    for (s0, s1, z0, z1) in ops_g_ne[1:]:
        add_window_unit(mb, 'u', 34.80, -1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    # SE return (v10->v11: v = -16.17, u in [+24.14, +34.80]) + step (v11->v12: u = +24.14, v in [-22.24, -16.17])
    ops_g_se2 = grid_openings([27.0, 30.0, 32.8], 1.85, [0, 1], 1.00, 3.00)
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', -16.17, T_EXT, 24.14, 34.80, 0.00, 9.10, ops_g_se2, inward_sign=1)
    for (s0, s1, z0, z1) in ops_g_se2:
        add_window_unit(mb, 'v', -16.17, 1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', 24.14, T_EXT, -22.24, -16.17, 0.00, 9.10,
                           [(-20.4, -18.0, 1.0, 3.0), (-20.4, -18.0, 5.0, 7.0)], inward_sign=-1)
    add_window_unit(mb, 'u', 24.14, -1, -20.4, -18.0, 1.0, 3.0, "alum_white", 2, 2)
    add_window_unit(mb, 'u', 24.14, -1, -20.4, -18.0, 5.0, 7.0, "alum_white", 2, 2)
    # Small v06->v07->v08 jog connecting Zone F to Zone G (u=23.02..24.14, v=-0.34..+2.28)
    mb.box("brick", 23.02, 24.14, 1.88, 2.28, 0.00, 9.10)
    mb.box("brick", 23.74, 24.14, -0.34, 2.28, 0.00, 9.10)
    # Coping around NE Zone G parapet
    mb.box("limestone", 24.10, 34.86, -0.40, 0.10, 9.11, 9.28)
    mb.box("limestone", 34.36, 34.86, -16.22, -0.30, 9.11, 9.28)
    mb.box("limestone", 24.10, 34.86, -16.24, -15.74, 9.11, 9.28)
    mb.box("limestone", 23.70, 24.20, -22.28, -16.12, 9.11, 9.28)

    # CURVED GLASS CORNER VESTIBULE / COURTYARD ARCADE (v13->v14->v15->v16->v17, MSKTD 2017 PDF + aerial ortho!)
    # Quarter-circle curved curtainwall sweeping cleanly from (u=+3.10, v=-22.24) around to (u=-5.05, v=-15.92)
    # Wall at u=+3.10, v in [-22.24, -17.45] + curved glass arc centered at (u=-5.05+4.80=-0.25, v=-15.92+4.80=-11.12)?
    # Even tighter to GIS v13(3.09,-22.21) -> v14(3.10,-17.45) -> v15(1.15,-17.45) -> v16(1.16,-15.92) -> v17(-5.03,-15.91):
    # Place curved glass corner centered at (uc = -1.20, vc = -11.95), radius R = 5.65 sweeping from angle -115 deg to -35 deg!
    # Wait: keep strictly inside/aligned with v13..v17:
    #   - Solid/glazed return v13->v14: u = 3.10, v in [-22.24, -17.45] (glazed vestibule entrance!)
    #   - Curved glass drum spanning (u=+3.10, v=-17.45) around to (u=-5.05, v=-15.92) using 10 crisp mullions + glass facets + canopy!
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', 3.10, T_EXT, -22.24, -17.45, 0.00, 9.10,
                           [(-21.20, -18.40, 0.00, 3.20), (-21.20, -18.40, 4.40, 7.40)], inward_sign=1)
    add_door_pair(mb, 'u', 3.10, 1, -21.20, -18.40, 0.00, 2.26, 3.20, "alum_bronze")
    add_window_unit(mb, 'u', 3.10, 1, -21.20, -18.40, 4.40, 7.40, "alum_bronze", 2, 2)
    # Curved glass arcade between u=-5.05 and u=+3.10 along v = -15.92..-17.45 (bulging smoothly outward into courtyard!)
    n_arc = 8
    arc_pts = []
    for k in range(n_arc + 1):
        t = k / n_arc
        uu = -5.05 + t * (3.10 - (-5.05))
        vv = -15.92 - 1.55 * math.sin(math.pi * t)   # smooth curved glass bulge matching v14..v17!
        arc_pts.append((uu, vv))
    # Build faceted curved curtainwall mullions, transoms, glass, and curved roof fascia/canopy
    for k in range(n_arc):
        u0a, v0a = arc_pts[k]
        u1a, v1a = arc_pts[k + 1]
        # Vertical mullion at k
        mb.cyl_z("alum_bronze", u0a, v0a, 0.065, 0.00, 8.20, segs=8)
        # Glass panels (Ground 0.18..3.45 & Floor 1 4.25..7.55)
        for zg0, zg1 in ((0.18, 3.45), (4.25, 7.55)):
            mb.quad_3d("glass", (u0a, v0a, zg0), (u1a, v1a, zg0), (u1a, v1a, zg1), (u0a, v0a, zg1))
        # Spandrel band & canopy fascia (flush with z=9.10 Zone G parapet + limestone coping!)
        for zb0, zb1, mkey in ((0.00, 0.16, "limestone"), (3.48, 4.22, "alum_bronze"), (7.58, 9.10, "limestone"), (9.11, 9.28, "limestone")):
            mb.quad_3d(mkey, (u0a, v0a, zb0), (u1a, v1a, zb0), (u1a, v1a, zb1), (u0a, v0a, zb1))
    mb.cyl_z("alum_bronze", arc_pts[-1][0], arc_pts[-1][1], 0.065, 0.00, 8.20, segs=8)
    # Curved vestibule floor slab & green roof soffit extension
    arc_poly = [(-5.05, -15.92)] + arc_pts + [(3.10, -15.92)]
    mb.prism_uv("terrazzo", arc_poly, 0.00, 0.08)
    mb.prism_uv("concrete_struct", arc_poly, 7.65, 8.00)

    # =====================================================================
    # 8. TERRACOTTA STANDING-SEAM MANSARD ROOFS, RECESSED HVAC WELLS,
    #    CENTRAL EPDM ROOF, OCTAGONAL CUPOLA LANTERN, PENTHOUSE & GREEN ROOF
    # =====================================================================
    def build_mansard_rect(u0, u1, v0, v1, z_base, z_top, skirt=3.10):
        outer = [(u0 - 0.12, v0 - 0.12), (u1 + 0.12, v0 - 0.12), (u1 + 0.12, v1 + 0.12), (u0 - 0.12, v1 + 0.12)]
        inner = [(u0 + skirt, v0 + skirt), (u1 - skirt, v0 + skirt), (u1 - skirt, v1 - skirt), (u0 + skirt, v1 - skirt)]
        mb.sloped_frustum_uv("terracotta_roof", outer, inner, z_base, z_top)
        # Inner vertical backing parapet + light-gray flat recessed roof deck
        mb.box("roof_gray", u0 + skirt, u1 - skirt, v0 + skirt, v1 - skirt, z_base + 0.10, z_base + 0.35)
        # Perimeter parapet cap around top of mansard
        t_cap = 0.28
        mb.box("alum_bronze", u0 + skirt - t_cap, u1 - skirt + t_cap, v0 + skirt - t_cap, v0 + skirt + 0.04, z_top - 0.06, z_top + 0.14)
        mb.box("alum_bronze", u0 + skirt - t_cap, u1 - skirt + t_cap, v1 - skirt - 0.04, v1 - skirt + t_cap, z_top - 0.06, z_top + 0.14)
        mb.box("alum_bronze", u0 + skirt - t_cap, u0 + skirt + 0.04, v0 + skirt, v1 - skirt, z_top - 0.06, z_top + 0.14)
        mb.box("alum_bronze", u1 - skirt - 0.04, u1 - skirt + t_cap, v0 + skirt, v1 - skirt, z_top - 0.06, z_top + 0.14)

    # Zone A mansard roof (z = 12.60 -> 15.80)
    build_mansard_rect(-14.40, 12.94, 38.80, 57.50, 12.60, 15.80, skirt=3.00)
    # Zone B mansard roof (z = 16.00 -> 19.20)
    build_mansard_rect(-26.42, -14.40, 2.25, 38.80, 16.00, 19.20, skirt=2.90)
    # Zone C-back flat roof joining Zone C parapet (z = 16.20..16.55)
    mb.box("roof_gray", -27.40, -5.05, -16.05, 2.25, 16.10, 16.45)

    # Zone D — Continuous L-Shaped Terracotta Mansard Roof (z = 16.40 -> 19.80) + Recessed Roof Well + L-Shaped Silver HVAC Ducts!
    sk = 3.20
    l_outer = [
        (-26.56, -52.76), (29.24, -52.76), (29.24, -33.76),
        (-4.92, -33.76), (-4.92, -15.95), (-26.56, -15.95)
    ]
    l_inner = [
        (-26.44 + sk, -52.64 + sk), (29.11 - sk, -52.64 + sk), (29.11 - sk, -33.88 - sk),
        (-5.05 - sk, -33.88 - sk), (-5.05 - sk, -16.07 - sk), (-26.44 + sk, -16.07 - sk)
    ]
    mb.sloped_frustum_uv("terracotta_roof", l_outer, l_inner, 16.40, 19.80)
    # Inner vertical liner walls around recessed well & light-gray flat roof slabs
    mb.box("roof_gray", -26.44 + sk, -5.05 - sk, -52.64 + sk, -16.07 - sk, 16.45, 16.72)
    mb.box("roof_gray", -5.05 - sk, 29.11 - sk, -52.64 + sk, -33.88 - sk, 16.45, 16.72)
    # Inner parapet walls enclosing the recessed mechanical well
    for i in range(len(l_inner)):
        p0, p1 = l_inner[i], l_inner[(i + 1) % len(l_inner)]
        mb.quad_3d("limestone", (p0[0], p0[1], 16.70), (p1[0], p1[1], 16.70), (p1[0], p1[1], 19.82), (p0[0], p0[1], 19.82))
    # Prominent Silver Galvanized L-Shaped Rooftop HVAC Ductwork & AHUs (directly visible in indianamap_current_ortho.png!)
    mb.box("steel_galv", -18.2, -16.0, -47.2, -21.0, 17.05, 18.85)  # Main SW leg supply trunk
    mb.box("steel_galv", -16.0, 22.8, -47.2, -45.0, 17.05, 18.85)   # Main SE leg supply trunk
    mb.box("steel_galv", -14.2, -12.6, -43.5, -24.0, 16.95, 18.20)  # Return trunk SW leg
    mb.box("steel_galv", -12.6, 19.0, -43.5, -42.0, 16.95, 18.20)   # Return trunk SE leg
    # Rooftop AHU boxes & exhaust fans inside L-wing well
    mb.box("steel_galv", -21.8, -18.6, -32.0, -24.5, 16.74, 19.10)
    mb.box("steel_galv", 16.5, 23.2, -41.5, -37.8, 16.74, 18.95)
    for eu, ev in ((-10.2, -28.0), (-10.2, -35.0), (2.0, -39.5), (9.5, -39.5)):
        mb.cyl_z("steel_galv", eu, ev, 0.72, 16.74, 18.30, segs=12)

    # Zone F — Central Core Dark EPDM Flat Roof (z = 16.20), Octagonal/Hipped Terracotta Cupola Lantern,
    #          L-Shaped Concrete Mechanical Penthouse & Laboratory Fume-Hood Exhaust Stacks!
    mb.box("roof_dark", -14.40, 23.02, 2.28, 38.80, 15.96, 16.24)
    # Prominent 4-Hipped / Octagonal Terracotta Cupola Lantern Pavilion right behind v34 (per aerial ortho!)
    cup_u0, cup_u1 = -13.60, -4.40
    cup_v0, cup_v1 = 27.80, 37.00
    cup_uc, cup_vc = 0.5 * (cup_u0 + cup_u1), 0.5 * (cup_v0 + cup_v1)
    # Brick/limestone cupola drum with clerestory louver/glass band
    mb.box("brick", cup_u0, cup_u1, cup_v0, cup_v1, 16.24, 17.65)
    mb.box("limestone", cup_u0 - 0.14, cup_u1 + 0.14, cup_v0 - 0.14, cup_v1 + 0.14, 17.66, 17.95)
    # Chamfered octagonal/hipped terracotta pyramid roof peaking at z = 20.35 m
    c_off = 1.65
    oct_base = [
        (cup_u0 + c_off, cup_v0 - 0.18), (cup_u1 - c_off, cup_v0 - 0.18),
        (cup_u1 + 0.18, cup_v0 + c_off), (cup_u1 + 0.18, cup_v1 - c_off),
        (cup_u1 - c_off, cup_v1 + 0.18), (cup_u0 + c_off, cup_v1 + 0.18),
        (cup_u0 - 0.18, cup_v1 - c_off), (cup_u0 - 0.18, cup_v0 + c_off),
    ]
    mb.pyramid_uv("terracotta_roof", oct_base, (cup_uc, cup_vc), 17.95, 20.35)
    mb.cyl_z("alum_bronze", cup_uc, cup_vc, 0.24, 20.20, 20.65, segs=8)

    # L-Shaped Concrete Mechanical Penthouse on Central Dark Roof (visible in indianamap_current_ortho.png!)
    mb.box("concrete", 3.50, 14.50, 14.00, 19.50, 16.24, 19.45)
    mb.box("concrete", 9.00, 14.50, 19.50, 25.80, 16.24, 19.45)
    mb.box("roof_gray", 3.40, 14.60, 13.90, 19.60, 19.46, 19.62)
    mb.box("roof_gray", 8.90, 14.60, 19.40, 25.90, 19.46, 19.62)
    # Fume-hood exhaust stacks & rooftop AHUs on dark EPDM roof
    for su in (-11.0, -9.2, -7.4, -5.6, -3.8):
        for sv in (19.5, 21.8, 24.1):
            mb.cyl_z("steel_galv", su, sv, 0.26, 16.24, 18.65, segs=8)
    mb.box("steel_galv", -10.5, -3.5, 8.0, 13.0, 16.24, 18.10)
    mb.box("steel_galv", 15.8, 20.5, 6.5, 11.8, 16.24, 18.25)

    # =====================================================================
    # 9. M. KATHERINE BANKS GREEN ROOF LABORATORY (Zone G Roof at z = 8.00 m!)
    #    Accessible from Floor 2 Study Lounge doors at v = +2.28, u = +4.6..+6.8
    # =====================================================================
    # Structural roof slab over all of Zone G
    mb.box("concrete_struct", -5.05, 24.14, -15.92, 2.28, 7.66, 8.00)
    mb.box("concrete_struct", 3.10, 24.14, -22.24, -15.92, 7.66, 8.00)
    mb.box("concrete_struct", 24.14, 34.80, -16.17, -0.34, 7.66, 8.00)
    # Concrete patio paver walkways across the Green Roof Lab (strictly NON-OVERLAPPING segments!)
    mb.box("paver_tan", 1.50, 11.50, -3.48, 2.00, 8.008, 8.08)       # Entry terrace outside Floor 2 Study Lounge
    mb.box("paver_tan", 4.40, 6.90, -9.18, -3.52, 8.008, 8.08)       # North N-S paver promenade
    mb.box("paver_tan", 4.40, 6.90, -19.50, -11.52, 8.008, 8.08)     # South N-S paver promenade
    mb.box("paver_tan", -3.20, 22.78, -11.48, -9.22, 8.008, 8.08)    # Cross paver walkway
    mb.box("paver_tan", 22.82, 32.80, -9.50, -7.20, 8.008, 8.08)     # Walkway to NE research plots
    # Planted Sedum & Soil Test Beds (bordered by timber/aluminum curbs)
    green_beds = [
        (-4.2, 3.8, -8.6, 1.4, "sedum_green"),
        (-4.2, 3.8, -15.1, -12.1, "sedum_olive"),
        (7.5, 16.5, -8.6, -4.0, "sedum_green"),
        (17.2, 23.2, -8.6, 1.2, "sedum_olive"),
        (7.5, 15.0, -21.2, -16.6, "sedum_green"),
        (15.8, 23.2, -21.2, -12.1, "sedum_olive"),
        (24.8, 33.8, -6.5, -1.0, "sedum_green"),
        (24.8, 33.8, -15.4, -10.2, "sedum_olive"),
    ]
    for (bu0, bu1, bv0, bv1, smat) in green_beds:
        mb.box("alum_bronze", bu0, bu1, bv0, bv1, 8.01, 8.26)
        mb.box("soil_bed", bu0 + 0.08, bu1 - 0.08, bv0 + 0.08, bv1 - 0.08, 8.26, 8.34)
        mb.box(smat, bu0 + 0.14, bu1 - 0.14, bv0 + 0.14, bv1 - 0.14, 8.34, 8.54)
        # Plant mound accents inside test plots (tiered low sedum mounds)
        cols_p = max(2, int((bu1 - bu0) / 2.2))
        rows_p = max(2, int((bv1 - bv0) / 2.2))
        for ci in range(cols_p):
            for ri in range(rows_p):
                pu = bu0 + 0.7 + ci * (bu1 - bu0 - 1.4) / max(1, cols_p - 1)
                pv = bv0 + 0.7 + ri * (bv1 - bv0 - 1.4) / max(1, rows_p - 1)
                pm = "sedum_green" if (ci + ri) % 2 == 0 else "sedum_olive"
                mb.cyl_z(pm, pu, pv, 0.44, 8.50, 8.66, segs=10)
                mb.cyl_z(pm, pu, pv, 0.28, 8.66, 8.80, segs=10)

    # Outdoor Patio Study Benches & Tables on Banks Green Roof Terrace
    for (tu, tv) in ((2.8, -1.2), (9.2, -1.2), (10.2, -10.3), (18.5, -10.3)):
        mb.box("oak_wood", tu - 0.85, tu + 0.85, tv - 0.45, tv + 0.45, 8.78, 8.84)
        mb.box("steel_dark", tu - 0.65, tu - 0.55, tv - 0.35, tv + 0.35, 8.09, 8.77)
        mb.box("steel_dark", tu + 0.55, tu + 0.65, tv - 0.35, tv + 0.35, 8.09, 8.77)
        # Side benches
        for dbv in (-0.82, 0.82):
            mb.box("oak_wood", tu - 0.80, tu + 0.80, tv + dbv - 0.18, tv + dbv + 0.18, 8.50, 8.55)
            mb.box("steel_dark", tu - 0.60, tu - 0.52, tv + dbv - 0.12, tv + dbv + 0.12, 8.09, 8.49)
            mb.box("steel_dark", tu + 0.52, tu + 0.60, tv + dbv - 0.12, tv + dbv + 0.12, 8.09, 8.49)

    # Weather Station & Energy Flux Monitoring Mast + Central Rooftop AHU Enclosure (per aerial ortho!)
    mb.cyl_z("stainless", 27.5, -4.0, 0.05, 8.08, 11.40, segs=8)
    mb.box("alum_white", 27.2, 27.8, -4.08, -3.92, 10.60, 10.72)  # cross-arm
    mb.cyl_z("alum_white", 27.22, -4.0, 0.10, 10.72, 11.02, segs=8)  # radiation shield
    mb.box("steel_dark", 27.55, 28.05, -4.25, -3.75, 9.65, 9.72)  # solar panel sensor
    # Central mechanical enclosure on Green Roof (matches white/gray box in aerial ortho!)
    mb.box("concrete", 9.80, 16.00, -16.00, -12.00, 8.01, 10.60)
    mb.box("steel_galv", 11.00, 15.00, -15.40, -12.60, 10.61, 11.45)

    # Stainless safety railing strictly atop Green Roof parapets (zero overhang!)
    for (ru0, ru1, rv0, rv1) in ((3.2, 23.95, -22.05, -21.99), (24.15, 34.55, -16.02, -15.96),
                                 (34.56, 34.62, -15.95, -0.55), (24.15, 34.55, -0.56, -0.50)):
        mb.box("stainless", ru0, ru1, rv0, rv1, 9.55, 9.61)

    # Terraced NW Entry Step Strip along v34-v35 (tight to GIS footprint!)
    mb.box("concrete", -15.90, -14.42, 41.00, 54.00, 0.00, 0.16)
    mb.box("limestone", -15.40, -14.42, 41.00, 54.00, 0.16, 0.34)

    mb.finalize()

# ---------------------------------------------------------------------------
# PART 3: WALKABLE MULTI-FLOOR INTERIOR + 100% NATIVE ARCHITECTURAL LIGHTING
# ---------------------------------------------------------------------------
def add_native_area_light(coll, name, u, v, z, size_u, size_v, energy=180.0, color=(1.0, 0.96, 0.90)):
    """Native interior architectural fill light inside Asset collection (invisible to camera/glossy)."""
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
    mb = MeshBuilder("HAMP_Int", coll)

    # Helper: standard interior partition wall with optional doorway openings (strictly disjoint from floors/ceilings/frames!)
    def int_wall(axis, pos, s0, s1, z0, z1, doors=(), mat="plaster_wall", glass_top=False):
        t = T_INT
        zb = z0 + (0.048 if z0 < 0.1 else 0.008)
        zt = z1 - 0.008
        ops = [(d0, d1, zb, min(zt - 0.15, zb + 2.24)) for (d0, d1) in doors]
        add_wall_with_openings(mb, mat, None, axis, pos - 0.5 * t, t, s0 + 0.012, s1 - 0.012, zb, zt, ops,
                               inward_sign=1, add_lining=False, add_reveals=False)
        for (d0, d1) in doors:
            da, db = d0 + 0.008, d1 - 0.008
            if d1 - d0 > 2.3:
                if axis == 'u':
                    mb.box("walnut_wood", pos - 0.088, pos + 0.088, da, da + 0.045, zb + 0.006, zb + 2.23)
                    mb.box("walnut_wood", pos - 0.088, pos + 0.088, db - 0.045, db, zb + 0.006, zb + 2.23)
                    mb.box("walnut_wood", pos - 0.088, pos + 0.088, da + 0.05, db - 0.05, zb + 2.18, zb + 2.23)
                else:
                    mb.box("walnut_wood", da, da + 0.045, pos - 0.088, pos + 0.088, zb + 0.006, zb + 2.23)
                    mb.box("walnut_wood", db - 0.045, db, pos - 0.088, pos + 0.088, zb + 0.006, zb + 2.23)
                    mb.box("walnut_wood", da + 0.05, db - 0.05, pos - 0.088, pos + 0.088, zb + 2.18, zb + 2.23)
            else:
                if axis == 'u':
                    mb.box("alum_bronze", pos - 0.088, pos + 0.088, da, da + 0.036, zb + 0.006, zb + 2.23)
                    mb.box("alum_bronze", pos - 0.088, pos + 0.088, db - 0.036, db, zb + 0.006, zb + 2.23)
                    mb.box("alum_bronze", pos - 0.088, pos + 0.088, da + 0.042, db - 0.042, zb + 2.18, zb + 2.23)
                    mb.box("oak_wood", pos - 0.024, pos + 0.024, da + 0.044, db - 0.044, zb + 0.012, zb + 2.17)
                    mb.box("stainless", pos - 0.058, pos + 0.058, db - 0.16, db - 0.08, zb + 0.98, zb + 1.03)
                else:
                    mb.box("alum_bronze", da, da + 0.036, pos - 0.088, pos + 0.088, zb + 0.006, zb + 2.23)
                    mb.box("alum_bronze", db - 0.036, db, pos - 0.088, pos + 0.088, zb + 0.006, zb + 2.23)
                    mb.box("alum_bronze", da + 0.042, db - 0.042, pos - 0.088, pos + 0.088, zb + 2.18, zb + 2.23)
                    mb.box("oak_wood", da + 0.044, db - 0.044, pos - 0.024, pos + 0.024, zb + 0.012, zb + 2.17)
                    mb.box("stainless", db - 0.16, db - 0.08, pos - 0.058, pos + 0.058, zb + 0.98, zb + 1.03)

    # Helper: smooth sculpted open-front curved green Swanlund armchair (continuous sloped curve, zero stair-steps!)
    def add_tub_armchair(uc, vc, z0, face_ang=0.0):
        mb.cyl_z("chair_green", uc, vc, 0.38, z0 + 0.18, z0 + 0.44, segs=24)
        bm = mb._bm("chair_green")
        n_arc = 20
        a_start = face_ang + math.radians(60.0)
        a_end = face_ang + math.radians(300.0)
        r_in, r_out = 0.28, 0.42
        zb = z0 + 0.442
        def z_top(idx):
            t_mid = abs(idx / n_arc - 0.5) * 2.0
            return z0 + 0.80 - 0.18 * (t_mid ** 2)
        ring_ib, ring_ob, ring_it, ring_ot = [], [], [], []
        for k in range(n_arc + 1):
            a = a_start + (a_end - a_start) * k / n_arc
            ca, sa = math.cos(a), math.sin(a)
            zt = z_top(k)
            ring_ib.append(bm.verts.new(to_world(uc + r_in * ca, vc + r_in * sa, zb)))
            ring_ob.append(bm.verts.new(to_world(uc + r_out * ca, vc + r_out * sa, zb)))
            ring_it.append(bm.verts.new(to_world(uc + r_in * ca, vc + r_in * sa, zt)))
            ring_ot.append(bm.verts.new(to_world(uc + r_out * ca, vc + r_out * sa, zt)))
        for k in range(n_arc):
            bm.faces.new([ring_ob[k], ring_ob[k + 1], ring_ot[k + 1], ring_ot[k]])   # outer smooth curve
            bm.faces.new([ring_ib[k + 1], ring_ib[k], ring_it[k], ring_it[k + 1]])   # inner smooth curve
            bm.faces.new([ring_it[k], ring_ot[k], ring_ot[k + 1], ring_it[k + 1]])   # smooth sloped top rim!
            bm.faces.new([ring_ob[k], ring_ib[k], ring_ib[k + 1], ring_ob[k + 1]])   # bottom
        # Front armrest end caps
        bm.faces.new([ring_ib[0], ring_ob[0], ring_ot[0], ring_it[0]])
        bm.faces.new([ring_ob[-1], ring_ib[-1], ring_it[-1], ring_ot[-1]])
        for ang in (0.6, 2.2, 3.8, 5.4):
            mb.cyl_z("steel_dark", uc + 0.26 * math.cos(ang), vc + 0.26 * math.sin(ang), 0.024, z0 + 0.015, z0 + 0.18, segs=8)

    # Helper: recessed linear LED ceiling fixture
    def led_bar(u0, u1, v0, v1, z_ceil):
        mb.box("alum_white", u0 - 0.02, u1 + 0.02, v0 - 0.02, v1 + 0.02, z_ceil - 0.03, z_ceil - 0.008)
        mb.box("led_linear", u0, u1, v0, v1, z_ceil - 0.038, z_ceil - 0.022)

    # Helper: simple seminar/office desk + chair
    def add_desk(uc, vc, z0, du=1.50, dv=0.72, top_mat="oak_wood", chair_side=-1, axis='v', monitor=True):
        mb.box(top_mat, uc - du * 0.5, uc + du * 0.5, vc - dv * 0.5, vc + dv * 0.5, z0 + 0.72, z0 + 0.76)
        for su in (-1, 1):
            for sv in (-1, 1):
                mb.box("steel_dark", uc + su * (du * 0.44) - 0.025, uc + su * (du * 0.44) + 0.025,
                       vc + sv * (dv * 0.42) - 0.025, vc + sv * (dv * 0.42) + 0.025, z0 + 0.008, z0 + 0.715)
        if monitor:
            mb.box("screen_dark", uc - 0.26, uc + 0.26, vc - 0.03, vc + 0.03, z0 + 0.88, z0 + 1.20)
            mb.box("steel_dark", uc - 0.08, uc + 0.08, vc - 0.06, vc + 0.06, z0 + 0.765, z0 + 0.88)
        # Chair
        cu = uc + (chair_side * (du * 0.5 + 0.28) if axis == 'u' else 0.0)
        cv = vc + (chair_side * (dv * 0.5 + 0.28) if axis == 'v' else 0.0)
        mb.box("chair_black", cu - 0.23, cu + 0.23, cv - 0.23, cv + 0.23, z0 + 0.44, z0 + 0.49)
        mb.cyl_z("steel_dark", cu, cv, 0.03, z0 + 0.08, z0 + 0.435, segs=8)
        mb.box("steel_dark", cu - 0.22, cu + 0.22, cv - 0.03, cv + 0.03, z0 + 0.01, z0 + 0.075)
        mb.box("steel_dark", cu - 0.03, cu + 0.03, cv - 0.22, cv + 0.22, z0 + 0.01, z0 + 0.075)
        if axis == 'v':
            bo = chair_side * 0.21
            mb.box("chair_black", cu - 0.21, cu + 0.21, cv + bo - 0.03, cv + bo + 0.03, z0 + 0.495, z0 + 0.88)
            mb.box("steel_dark", cu - 0.035, cu + 0.035, min(cv, cv + bo), max(cv, cv + bo) + 0.02, z0 + 0.41, z0 + 0.44)
            mb.box("steel_dark", cu - 0.035, cu + 0.035, cv + bo + (0.03 if bo > 0 else -0.05), cv + bo + (0.05 if bo > 0 else -0.03), z0 + 0.41, z0 + 0.72)
        else:
            bo = chair_side * 0.21
            mb.box("chair_black", cu + bo - 0.03, cu + bo + 0.03, cv - 0.21, cv + 0.21, z0 + 0.495, z0 + 0.88)
            mb.box("steel_dark", min(cu, cu + bo), max(cu, cu + bo) + 0.02, cv - 0.035, cv + 0.035, z0 + 0.41, z0 + 0.44)
            mb.box("steel_dark", cu + bo + (0.03 if bo > 0 else -0.05), cu + bo + (0.05 if bo > 0 else -0.03), cv - 0.035, cv + 0.035, z0 + 0.41, z0 + 0.72)

    # Helper: monolithic smooth-soffit switchback stairwell with stainless handrails (ZERO sawtooth undersides!)
    def build_stairwell(u0, u1, v0, v1, n_floors=3):
        uc = 0.5 * (u0 + u1)
        def monolithic_flight(ua, ub, va, vb, za, zb, n_st=10):
            """Single smooth sloped concrete soffit underneath + crisp stepped treads on top!"""
            bm = mb._bm("concrete_struct")
            soffit_d = 0.22
            # Side profile polygon in (v, z) extruded across u in [ua, ub]
            dv = (vb - va) / n_st
            dz = (zb - za) / n_st
            prof = []
            for k in range(n_st):
                prof.append((va + k * dv, za + k * dz))
                prof.append((va + k * dv, za + (k + 1) * dz))
            prof.append((vb, zb))
            prof.append((vb, max(0.01, zb - soffit_d)))
            prof.append((va, max(0.01, za - soffit_d)))
            # Build clean solid prism across ua..ub
            n = len(prof)
            v_a = [bm.verts.new(to_world(ua, pv, pz)) for (pv, pz) in prof]
            v_b = [bm.verts.new(to_world(ub, pv, pz)) for (pv, pz) in prof]
            if vb > va:
                bm.faces.new(list(reversed(v_a)))
                bm.faces.new(v_b)
                for i in range(n):
                    j = (i + 1) % n
                    bm.faces.new([v_a[i], v_a[j], v_b[j], v_b[i]])
            else:
                bm.faces.new(v_a)
                bm.faces.new(list(reversed(v_b)))
                for i in range(n):
                    j = (i + 1) % n
                    bm.faces.new([v_b[i], v_b[j], v_a[j], v_a[i]])
        for fl in range(n_floors):
            zf = FL_Z[fl] + (0.045 if fl == 0 else 0.005)
            zm = FL_Z[fl] + 2.00
            znext = FL_Z[fl + 1]
            monolithic_flight(u0 + 0.14, uc - 0.10, v0 + 1.45, v1 - 1.45, zf, zm, 10)
            mb.box("concrete_struct", u0 + 0.14, u1 - 0.14, v1 - 1.45, v1 - 0.12, zm - 0.22, zm)
            monolithic_flight(uc + 0.10, u1 - 0.14, v1 - 1.45, v0 + 1.45, zm, znext, 10)
            mb.box("terrazzo", u0 + 0.14, u1 - 0.14, v0 + 0.12, v0 + 1.45, max(0.04, FL_Z[fl] - 0.22), zf)
            # Crisp stainless guard posts starting strictly atop treads/landings (ZERO protruding bottom rods!)
            mb.cyl_z("stainless", uc - 0.08, v0 + 1.45, 0.022, zf, zf + 0.96, segs=8)
            mb.cyl_z("stainless", uc - 0.08, v1 - 1.45, 0.022, zm, zm + 0.96, segs=8)
            mb.cyl_z("stainless", uc + 0.08, v1 - 1.45, 0.022, zm, zm + 0.96, segs=8)
            mb.cyl_z("stainless", uc + 0.08, v0 + 1.45, 0.022, znext, znext + 0.96, segs=8)
            mb.quad_3d("stainless", (uc - 0.09, v0 + 1.45, zf + 0.92), (uc - 0.09, v1 - 1.45, zm + 0.92),
                       (uc - 0.07, v1 - 1.45, zm + 0.97), (uc - 0.07, v0 + 1.45, zf + 0.97))
            mb.quad_3d("stainless", (uc + 0.07, v1 - 1.45, zm + 0.92), (uc + 0.07, v0 + 1.45, znext + 0.92),
                       (uc + 0.09, v0 + 1.45, znext + 0.97), (uc + 0.09, v1 - 1.45, zm + 0.97))
            # Mid-landing guardrail bar connecting lower & upper posts
            mb.box("stainless", uc - 0.09, uc + 0.09, v1 - 1.47, v1 - 1.43, zm + 0.92, zm + 0.97)
            mb.box("led_linear", u0 + 0.24, u1 - 0.24, v1 - 0.20, v1 - 0.15, zm + 2.35, zm + 2.48)
        zf_top = FL_Z[n_floors]
        mb.box("terrazzo", u0 + 0.14, u1 - 0.14, v0 + 0.12, v0 + 1.45, zf_top - 0.22, zf_top + 0.01)

    # =====================================================================
    # 1. STRUCTURAL FLOOR SLABS & DROP CEILINGS ACROSS ALL 4 LEVELS
    #    (Strictly cutout around Wood Commons atrium, High-Bay Crane Lab, and 4 stairwells!)
    # =====================================================================
    # Ground floor continuous foundation slab (z = -0.30..0.00, inset 0.18 m inside exterior brick)
    ground_zones = [
        (-13.94, 12.48, 38.86, 57.04, "terrazzo"),     # Zone A (strictly inset inside 0.40m exterior brick + lining!)
        (-25.96, -14.00, 2.34, 38.34, "terrazzo"),     # Zone B
        (-27.14, -5.12, -15.86, 2.22, "terrazzo"),     # Zone C (Wood Commons)
        (-25.96, -5.52, -52.16, -15.96, "carpet_gray"),# Zone D SW leg (HAMP 1144 + offices)
        (-5.48, 28.64, -52.16, -34.34, "terrazzo"),    # Zone D SE leg (HAMP 1252 + Main Offices)
        (22.58, 28.66, 20.56, 38.34, "terrazzo"),      # Zone E (strictly east of Zone F u=22.54 -> ZERO slab overlap!)
        (-13.94, 22.54, 2.34, 38.34, "terrazzo"),      # Zone F
        (-4.98, 23.70, -15.86, 2.22, "lab_epoxy"),     # Zone G main (Labs 1, 2, Swanlund)
        (3.56, 23.70, -21.78, -15.96, "lab_epoxy"),    # Zone G SE (Conner Lab 2 + Lab 3)
        (23.72, 34.34, -15.70, -0.80, "lab_epoxy"),    # Zone G NE (High-Bay Crane Lab 3)
    ]
    for (u0, u1, v0, v1, fmat) in ground_zones:
        mb.box("concrete_struct", u0, u1, v0, v1, 0.008, 0.025)
        mb.box(fmat, u0 + 0.01, u1 - 0.01, v0 + 0.01, v1 - 0.01, 0.032, 0.042)

    # Upper floor slabs (F1=4.0, F2=8.0, F3=12.0) + Acoustic drop ceilings
    # Stairwell cutout footprints:
    #   SW1 (NE Gabled Stair Tower, Zone E): u in [23.0, 28.6], v in [26.8, 32.0]
    #   SW2 (NW Stairwell, Zone B/F):        u in [-18.5, -14.5], v in [30.0, 35.6]
    #   SW3 (SE L-Wing Corner Stair):        u in [-9.8, -5.5], v in [-39.6, -34.2]
    #   SW4 (SE L-Wing East Stair):          u in [23.5, 28.6], v in [-44.0, -38.6]
    for fl in (1, 2, 3):
        zf = FL_Z[fl]
        # Zone A (Floors 1 & 2 only; roofed at 12.60!)
        if fl <= 2:
            mb.box("concrete_struct", -13.94, 12.48, 38.86, 57.04, zf - 0.34, zf - 0.025)
            mb.box("terrazzo", -13.88, 12.42, 38.92, 56.98, zf - 0.014, zf)
        # Zone B (split cleanly around SW2 stair u=[-18.5,-14.5], v=[30.0,35.6])
        mb.box("concrete_struct", -25.96, -14.00, 2.34, 29.96, zf - 0.34, zf - 0.025)
        mb.box("terrazzo", -25.90, -14.06, 2.40, 29.90, zf - 0.014, zf)
        mb.box("concrete_struct", -25.96, -18.54, 30.04, 38.34, zf - 0.34, zf - 0.025)
        mb.box("terrazzo", -25.90, -18.60, 30.10, 38.28, zf - 0.014, zf)
        mb.box("concrete_struct", -18.46, -14.00, 35.64, 38.34, zf - 0.34, zf - 0.025)
        mb.box("terrazzo", -18.40, -14.06, 35.70, 38.28, zf - 0.014, zf)
        # Zone C (Wood Commons Atrium void on Floor 1: u in [-27.2, -11.0], v in [-13.8, +1.6] is OPEN!)
        if fl == 1:
            mb.box("concrete_struct", -11.00, -5.50, -15.86, 2.22, zf - 0.34, zf - 0.025)
            mb.box("terrazzo", -10.94, -5.56, -15.80, 2.16, zf - 0.014, zf)
            mb.box("concrete_struct", -25.96, -11.04, -15.86, -13.80, zf - 0.34, zf - 0.025)
            mb.box("terrazzo", -25.90, -11.10, -15.80, -13.86, zf - 0.014, zf)
        else:
            mb.box("concrete_struct", -27.14, -5.50, -15.86, 2.22, zf - 0.34, zf - 0.025)
            mb.box("terrazzo", -27.08, -5.56, -15.80, 2.16, zf - 0.014, zf)
        # Zone D SW leg (u in [-25.96, -5.50], v in [-52.16, -15.96], cutout SW3 u=[-9.8,-5.5], v=[-39.6,-34.2])
        mb.box("concrete_struct", -25.96, -5.50, -34.16, -15.96, zf - 0.34, zf - 0.025)
        mb.box("carpet_gray" if fl == 2 else "terrazzo", -25.90, -5.56, -34.10, -16.02, zf - 0.014, zf)
        mb.box("concrete_struct", -25.96, -9.84, -39.56, -34.24, zf - 0.34, zf - 0.025)
        mb.box("terrazzo", -25.90, -9.90, -39.50, -34.30, zf - 0.014, zf)
        mb.box("concrete_struct", -25.96, -5.50, -52.16, -39.64, zf - 0.34, zf - 0.025)
        mb.box("terrazzo", -25.90, -5.56, -52.10, -39.70, zf - 0.014, zf)
        # Zone D SE leg (u in [-5.46, +28.64], v in [-52.16, -34.34], cutout SW4 u=[23.5,28.6], v=[-44.0,-38.6])
        mb.box("concrete_struct", -5.46, 23.46, -52.16, -34.34, zf - 0.34, zf - 0.025)
        mb.box("terrazzo", -5.40, 23.40, -52.10, -34.40, zf - 0.014, zf)
        mb.box("concrete_struct", 23.54, 28.64, -52.16, -44.04, zf - 0.34, zf - 0.025)
        mb.box("terrazzo", 23.60, 28.58, -52.10, -44.10, zf - 0.014, zf)
        mb.box("concrete_struct", 23.54, 28.64, -38.56, -34.34, zf - 0.34, zf - 0.025)
        mb.box("terrazzo", 23.60, 28.58, -38.50, -34.40, zf - 0.014, zf)
        # Zone E (strictly east of Zone F u=22.54, cutout SW1 u=[23.0,28.6], v=[26.8,32.0] -> ZERO slab overlap!)
        mb.box("concrete_struct", 22.58, 28.64, 20.56, 26.76, zf - 0.34, zf - 0.025)
        mb.box("terrazzo", 22.62, 28.58, 20.62, 26.70, zf - 0.014, zf)
        mb.box("concrete_struct", 22.58, 22.96, 26.84, 31.96, zf - 0.34, zf - 0.025)
        mb.box("terrazzo", 22.62, 22.92, 26.90, 31.90, zf - 0.014, zf)
        mb.box("concrete_struct", 22.58, 28.64, 32.04, 38.34, zf - 0.34, zf - 0.025)
        mb.box("terrazzo", 22.62, 28.58, 32.10, 38.28, zf - 0.014, zf)
        # Zone F central core
        mb.box("concrete_struct", -13.94, 22.54, 2.34, 38.34, zf - 0.34, zf - 0.025)
        mb.box("terrazzo", -13.88, 22.48, 2.40, 38.28, zf - 0.014, zf)
        # Zone G Floor 1 slab (ONLY over Swanlund / Lab 1 / Conner Lab 2; High-Bay Crane Lab 3 u=[14.0..34.5] is DOUBLE-HEIGHT OPEN!)
        if fl == 1:
            mb.box("concrete_struct", -4.98, 13.94, -15.86, 2.22, zf - 0.34, zf - 0.025)
            mb.box("terrazzo", -4.92, 13.88, -15.80, 2.16, zf - 0.014, zf)
            mb.box("concrete_struct", 3.56, 13.94, -21.78, -15.94, zf - 0.34, zf - 0.025)
            mb.box("terrazzo", 3.62, 13.88, -21.72, -16.00, zf - 0.014, zf)

    # Acoustic Drop Ceilings on each level (inset cleanly, omitted in double-height Wood Commons & High-Bay Crane Lab)
    for fl in (0, 1, 2, 3):
        zc = FL_Z[fl] + CEIL_H
        if fl <= 2:
            mb.box("ceiling_act", -13.95, 12.50, 39.00, 57.05, zc, zc + 0.05)       # Zone A
        mb.box("ceiling_act", -25.95, -14.35, 2.48, 29.80, zc, zc + 0.05)           # Zone B
        mb.box("ceiling_act", -25.95, -5.45, -34.00, -16.10, zc, zc + 0.05)         # Zone D SW
        mb.box("ceiling_act", -5.05, 23.30, -52.18, -34.32, zc, zc + 0.05)          # Zone D SE
        mb.box("ceiling_act", -13.95, 22.58, 2.48, 38.35, zc, zc + 0.05)            # Zone F
        if fl >= 2:
            mb.box("ceiling_act", -26.95, -5.25, -15.70, 2.08, zc, zc + 0.05)       # Zone C F2/F3
        elif fl == 1:
            # High atrium coffered ceiling over Wood Commons at z = 7.42 m!
            mb.box("ceiling_act", -26.95, -5.25, -15.70, 2.08, 7.42, 7.50)
            for bv in (-12.5, -8.5, -4.5, -0.5):
                mb.box("oak_wood", -26.80, -11.00, bv - 0.14, bv + 0.14, 7.12, 7.41)
            for bu in (-24.0, -20.0, -16.0, -12.0):
                led_bar(bu - 0.14, bu + 0.14, -13.2, 1.0, 7.41)
        if fl <= 1:
            mb.box("ceiling_act", -4.85, 13.75, -15.70, 2.08, zc, zc + 0.05)        # Zone G west (Lab 1 / Swanlund / F1)
            mb.box("ceiling_act", 3.50, 13.75, -21.80, -15.70, zc, zc + 0.05)       # Conner Lab 2

    # Build all 4 full-height monolithic-soffit stairwells
    build_stairwell(23.0, 28.6, 26.8, 32.0, n_floors=3)   # SW1: NE Gabled Glazed Stairwell
    build_stairwell(-18.5, -14.5, 30.0, 35.6, n_floors=3) # SW2: NW Stairwell
    build_stairwell(-9.8, -5.5, -39.6, -34.2, n_floors=3) # SW3: SE L-Wing Corner Stairwell
    build_stairwell(23.5, 28.6, -44.0, -38.6, n_floors=3) # SW4: SE L-Wing East Stairwell

    # Dual Elevator Core (adjacent to Wood Commons / Zone F: u in [-10.6, -5.2], v in [2.6, 6.2])
    mb.box("concrete_struct", -10.6, -5.2, 2.6, 6.2, 0.00, 16.00)
    for fl in (0, 1, 2, 3):
        zf = FL_Z[fl]
        for eu in (-9.1, -6.7):
            mb.box("alum_bronze", eu - 0.65, eu + 0.65, 2.52, 2.60, zf, zf + 2.28)
            mb.box("stainless", eu - 0.56, eu - 0.015, 2.54, 2.58, zf + 0.01, zf + 2.20)
            mb.box("stainless", eu + 0.015, eu + 0.56, 2.54, 2.58, zf + 0.01, zf + 2.20)

    # =====================================================================
    # 2. HERO SPACE A — WOOD COMMONS / MAIN 5-BAY ATRIUM (Ground + F1 Mezzanine)
    #    u in [-27.2, -5.2], v in [-15.8, +2.2], z = 0.00..7.50 m
    # =====================================================================
    # Grand interior entry steps stepping cleanly from 5-bay door landing (z=0.48) down to terrazzo floor (z=0.042)
    mb.box("terrazzo", -27.14, -25.10, -10.80, 0.40, 0.048, 0.48)
    for k in range(3):
        mb.box("terrazzo", -25.10 + k * 0.38, -25.10 + (k + 1) * 0.38, -10.80, 0.40, 0.048, 0.048 + 0.43 * (2 - k) / 3.0)
    # Warm oak feature wall & Interactive Alumni Gateway / Directory plaques on NE atrium wall (u = -11.0, z=0..3.6)
    mb.box("oak_wood", -11.12, -10.98, -11.0, -0.5, 0.00, 3.60)
    mb.sign_panel("sign_wood_commons", -11.14, -11.14, -8.4, -3.2, 1.55, 3.05, '-u')
    mb.sign_panel("sign_directory", -26.80, -26.80, -14.8, -12.4, 1.10, 2.45, '+u')
    # Structural limestone/oak columns supporting Floor 1 mezzanine edge at u = -11.0 (wide clear span framing Wood Commons plaque!)
    for cv in (-13.2, -9.2, -1.2, 1.6):
        mb.box("oak_wood", -11.25, -10.75, cv - 0.25, cv + 0.25, 0.048, 7.40)
    # Wrap interior face of NW portal return pier in smooth plaster (eliminates raw interior brick strip!)
    mb.box("plaster_wall", -27.24, -26.00, 1.78, 1.84, 0.05, 7.42)
    mb.box("plaster_wall", -26.02, -25.96, 1.82, 2.24, 0.05, 7.42)
    # Floor 1 Mezzanine glass & oak balustrade overlooking Wood Commons (east edge u=-11.0 AND north edge v=+2.15!)
    mb.box("oak_wood", -11.12, -10.94, -13.6, 2.0, 5.02, 5.10)
    mb.box("glass", -11.05, -11.01, -13.5, 1.9, 4.08, 5.00)
    for pv in (-13.0, -10.5, -8.0, -5.5, -3.0, -0.5, 1.8):
        mb.box("stainless", -11.06, -11.00, pv - 0.03, pv + 0.03, 4.00, 5.02)
    # North edge mezzanine guardrail separating Floor 1 Zone B from double-height Wood Commons
    mb.box("oak_wood", -25.80, -11.00, 2.10, 2.24, 5.02, 5.10)
    mb.box("glass", -25.70, -11.10, 2.15, 2.19, 4.08, 5.00)
    for pu in (-25.0, -22.2, -19.4, -16.6, -13.8, -11.2):
        mb.box("stainless", pu - 0.03, pu + 0.03, 2.14, 2.20, 4.00, 5.02)
    # Open sculptural monolithic-soffit oak/terrazzo Atrium Staircase ascending from Wood Commons (u=-16.8..-11.0, v=-13.4..-11.3) to F1 Mezzanine
    bm_st = mb._bm("oak_wood")
    n_ws = 18
    du_ws = 5.8 / n_ws
    dz_ws = 3.95 / n_ws
    prof_ws = []
    for k in range(n_ws):
        prof_ws.append((-16.8 + k * du_ws, 0.048 + k * dz_ws))
        prof_ws.append((-16.8 + k * du_ws, 0.048 + (k + 1) * dz_ws))
    prof_ws.append((-11.0, 4.00))
    prof_ws.append((-11.0, 3.74))
    prof_ws.append((-16.8, 0.048))
    v_w0 = [bm_st.verts.new(to_world(pu, -13.4, pz)) for (pu, pz) in prof_ws]
    v_w1 = [bm_st.verts.new(to_world(pu, -11.3, pz)) for (pu, pz) in prof_ws]
    bm_st.faces.new(v_w0)
    bm_st.faces.new(list(reversed(v_w1)))
    for i in range(len(prof_ws)):
        j = (i + 1) % len(prof_ws)
        bm_st.faces.new([v_w0[i], v_w0[j], v_w1[j], v_w1[i]])
    # Solid 3D oak & stainless balustrades on BOTH sides of Wood Commons grand stair!
    for rv in (-13.34, -11.36):
        for k in (0, 6, 12, 18):
            pu = -16.8 + k * du_ws
            pz = 0.048 + k * dz_ws
            mb.cyl_z("stainless", pu, rv, 0.025, pz, pz + 0.96, segs=8)
        mb.quad_3d("oak_wood", (-16.8, rv - 0.04, 0.98), (-11.0, rv - 0.04, 4.94), (-11.0, rv + 0.04, 4.98), (-16.8, rv + 0.04, 1.02))
        mb.quad_3d("glass", (-16.8, rv, 0.25), (-11.0, rv, 4.15), (-11.0, rv, 4.92), (-16.8, rv, 0.96))

    # Collaborative Wood Commons Study Tables & Seating (6 large tables + 24 chairs with 5-star floor bases!)
    for (tu, tv) in ((-21.5, -8.5), (-21.5, -3.2), (-17.2, -8.5), (-17.2, -3.2), (-14.0, -6.0), (-14.0, -1.2)):
        mb.box("oak_wood", tu - 1.15, tu + 1.15, tv - 0.62, tv + 0.62, 0.72, 0.77)
        for su in (-0.95, 0.95):
            mb.box("steel_dark", tu + su - 0.04, tu + su + 0.04, tv - 0.50, tv + 0.50, 0.048, 0.715)
        for cu in (tu - 0.60, tu + 0.60):
            for sv in (-0.90, 0.90):
                mb.box("chair_black", cu - 0.22, cu + 0.22, tv + sv - 0.22, tv + sv + 0.22, 0.44, 0.49)
                mb.cyl_z("steel_dark", cu, tv + sv, 0.025, 0.08, 0.435, segs=8)
                mb.box("steel_dark", cu - 0.22, cu + 0.22, tv + sv - 0.025, tv + sv + 0.025, 0.048, 0.082)
                mb.box("steel_dark", cu - 0.025, cu + 0.025, tv + sv - 0.22, tv + sv + 0.22, 0.048, 0.082)
                bo = 0.20 if sv > 0 else -0.20
                mb.box("chair_black", cu - 0.20, cu + 0.20, tv + sv + bo - 0.03, tv + sv + bo + 0.03, 0.495, 0.86)
                mb.box("steel_dark", cu - 0.03, cu + 0.03, tv + sv + bo + (0.03 if bo > 0 else -0.05), tv + sv + bo + (0.05 if bo > 0 else -0.03), 0.42, 0.72)
                mb.box("steel_dark", cu - 0.03, cu + 0.03, min(tv + sv, tv + sv + bo), max(tv + sv, tv + sv + bo), 0.41, 0.44)
    # Curved reception/info kiosk & Purdue Gold seal on floor center
    mb.cyl_z("gold_purdue", -19.2, -5.8, 1.15, 0.048, 0.056, segs=24)

    # =====================================================================
    # 3. HERO SPACE B — SWANLUND STUDENT LOUNGE & HAGHIGHI STUDENT SUCCESS CENTER
    #    Curved Glass Courtyard Vestibule Zone: u in [-4.8, +5.8], v in [-15.8, -6.0], z = 0..3.22
    # =====================================================================
    int_wall('v', -6.0, -4.8, 5.8, 0.0, 3.22, doors=((-2.2, 0.4),), mat="accent_teal")
    int_wall('u', 5.8, -15.8, -6.0, 0.0, 3.22, doors=((-12.2, -10.2),), mat="plaster_wall")
    # Carpeted Swanlund lounge island
    mb.box("carpet_gray", -4.2, 4.8, -15.2, -7.0, 0.048, 0.064)
    # 6 Sculpted Open-Front Green Tub Armchairs + Round White Coffee Tables (exact match to MSKTD Page 1!)
    for (lu, lv, ang) in ((-2.6, -13.4, 0.8), (-0.8, -13.4, 2.4), (-2.6, -10.6, -0.8), (-0.8, -10.6, -2.4), (1.8, -13.2, 0.6), (3.4, -13.2, 2.5)):
        add_tub_armchair(lu, lv, 0.064, face_ang=ang)
    for (tu, tv) in ((-1.7, -12.0), (2.6, -11.6)):
        mb.cyl_z("laminate_white", tu, tv, 0.56, 0.44, 0.48, segs=24)
        mb.cyl_z("steel_dark", tu, tv, 0.04, 0.09, 0.44, segs=10)
        mb.cyl_z("steel_dark", tu, tv, 0.24, 0.068, 0.09, segs=16)
    # Teal feature wall display screen (shifted cleanly left of doorway!) & framed glass Haghighi advising suite
    mb.sign_panel("sign_wood_commons", -4.35, -2.45, -6.12, -6.12, 1.30, 2.45, '-v')
    mb.box("alum_bronze", 1.15, 5.65, -9.24, -9.12, 0.05, 0.11)
    mb.box("alum_bronze", 1.15, 5.65, -9.24, -9.12, 3.14, 3.21)
    for mu in (1.18, 2.65, 4.15, 5.62):
        mb.box("alum_bronze", mu - 0.03, mu + 0.03, -9.24, -9.12, 0.11, 3.14)
    mb.box("glass", 1.22, 5.58, -9.19, -9.17, 0.12, 3.13)
    add_desk(3.3, -7.6, 0.045, du=1.8, dv=0.80, top_mat="oak_wood", chair_side=-1, axis='v')
    for lv in (-14.0, -11.0, -8.0):
        led_bar(-3.8, 4.8, lv - 0.08, lv + 0.08, CEIL_H)

    # =====================================================================
    # 4. HERO SPACE C — TEACHING LAB NO. 1 (MSKTD Page 2: Oak Cabinets, Teal Wall, Seminar Tables)
    #    u in [-4.8, +5.8], v in [-5.8, +2.0], z = 0..3.22
    # =====================================================================
    int_wall('u', 5.8, -5.8, 2.0, 0.0, 3.22, doors=((-2.8, -1.4),), mat="plaster_wall")
    int_wall('v', 2.0, -4.8, 5.8, 0.0, 3.22, doors=((-1.8, 0.2),), mat="accent_teal")
    # Warm oak perimeter cabinetry & black lab counters along east & north walls (MSKTD Page 2!)
    mb.box("oak_wood", 4.95, 5.66, -5.5, -3.2, 0.01, 0.88)
    mb.box("steel_dark", 4.90, 5.68, -5.52, -3.18, 0.885, 0.93)
    mb.box("oak_wood", 5.20, 5.66, -5.5, -3.2, 1.55, 2.35)  # upper oak wall cabinets
    mb.box("oak_wood", 4.95, 5.66, -0.9, 1.8, 0.01, 0.88)
    mb.box("steel_dark", 4.90, 5.68, -0.92, 1.82, 0.885, 0.93)
    mb.box("oak_wood", 5.20, 5.66, -0.9, 1.8, 1.55, 2.35)
    # Front whiteboard & projection screen on teal north wall
    mb.box("whiteboard", -4.2, -2.0, 1.86, 1.90, 1.05, 2.25)
    mb.box("whiteboard", 0.8, 4.4, 1.86, 1.90, 1.05, 2.25)
    # 4 Long White Seminar Tables with 16 Charcoal Chairs (MSKTD Page 2!)
    for (tu, tv) in ((-2.4, -3.8), (1.8, -3.8), (-2.4, -0.8), (1.8, -0.8)):
        mb.box("laminate_white", tu - 1.55, tu + 1.55, tv - 0.55, tv + 0.55, 0.72, 0.76)
        for su in (-1.35, 1.35):
            mb.box("steel_dark", tu + su - 0.03, tu + su + 0.03, tv - 0.45, tv + 0.45, 0.01, 0.715)
        for cu in (tu - 0.95, tu, tu + 0.95):
            for sv in (-0.82, 0.82):
                mb.box("chair_black", cu - 0.21, cu + 0.21, tv + sv - 0.21, tv + sv + 0.21, 0.44, 0.49)
                mb.cyl_z("steel_dark", cu, tv + sv, 0.025, 0.08, 0.435, segs=8)
                mb.box("steel_dark", cu - 0.20, cu + 0.20, tv + sv - 0.025, tv + sv + 0.025, 0.048, 0.082)
                mb.box("steel_dark", cu - 0.025, cu + 0.025, tv + sv - 0.20, tv + sv + 0.20, 0.048, 0.082)
                bo = 0.19 if sv > 0 else -0.19
                mb.box("chair_black", cu - 0.19, cu + 0.19, tv + sv + bo - 0.025, tv + sv + bo + 0.025, 0.495, 0.85)
                mb.box("steel_dark", cu - 0.03, cu + 0.03, tv + sv + bo + (0.025 if bo > 0 else -0.045), tv + sv + bo + (0.045 if bo > 0 else -0.025), 0.42, 0.70)
                mb.box("steel_dark", cu - 0.03, cu + 0.03, min(tv + sv, tv + sv + bo), max(tv + sv, tv + sv + bo), 0.41, 0.44)
    for lv in (-4.4, -2.0, 0.4):
        led_bar(-4.0, 4.6, lv - 0.08, lv + 0.08, CEIL_H)

    # =====================================================================
    # 5. HERO SPACE D — TEACHING LAB NO. 2: RICK & PENNY CONNER STRUCTURAL TEACHING LAB
    #    u in [+6.0, +13.8], v in [-21.8, +2.0], z = 0..3.22 (MSKTD Page 3!)
    #    Features 4 Dark-Steel Grated Structural Load-Testing Frames + Roll-Up Garage Door!
    # =====================================================================
    int_wall('u', 13.8, -21.8, 2.0, 0.0, 3.22, doors=((-14.5, -12.0), (-4.0, -1.8)), mat="plaster_wall")
    int_wall('v', 2.0, 6.0, 13.8, 0.0, 3.22, doors=((8.8, 10.6),), mat="plaster_wall")
    # 4 Tall Dark-Steel Structural Load-Testing Frames (exact match to MSKTD Page 3!)
    for (fu, fv) in ((8.2, -16.2), (11.6, -16.2), (8.2, -9.8), (11.6, -9.8)):
        # Heavy base reaction beam (strictly lifted above z=0.042 lab epoxy floor)
        mb.box("steel_dark", fu - 1.15, fu + 1.15, fv - 0.42, fv + 0.42, 0.048, 0.34)
        # Twin vertical steel H-columns
        mb.box("steel_dark", fu - 1.05, fu - 0.82, fv - 0.22, fv + 0.22, 0.34, 2.86)
        mb.box("steel_dark", fu + 0.82, fu + 1.05, fv - 0.22, fv + 0.22, 0.34, 2.86)
        # Top crosshead girder & hydraulic actuator cylinder
        mb.box("steel_dark", fu - 1.15, fu + 1.15, fv - 0.28, fv + 0.28, 2.66, 2.94)
        mb.cyl_z("steel_blue", fu, fv, 0.14, 1.92, 2.66, segs=12)
        mb.cyl_z("stainless", fu, fv, 0.06, 1.48, 1.92, segs=10)
        # Concrete/truss test beam specimen mounted inside load frame!
        mb.box("concrete_struct", fu - 0.80, fu + 0.80, fv - 0.14, fv + 0.14, 1.18, 1.46)
        mb.box("steel_blue", fu - 0.72, fu - 0.56, fv - 0.16, fv + 0.16, 0.35, 1.17)
        mb.box("steel_blue", fu + 0.56, fu + 0.72, fv - 0.16, fv + 0.16, 0.35, 1.17)
        # Safety grating cage side rails
        mb.box("alum_bronze", fu - 0.80, fu + 0.80, fv - 0.36, fv - 0.32, 0.36, 1.85)
    # Lab workbenches, whiteboard, and packed-PNG Conner Lab safety plaque
    for tu in (8.2, 11.4):
        mb.box("laminate_white", tu - 1.2, tu + 1.2, -3.5, -2.2, 0.88, 0.93)
        mb.box("steel_dark", tu - 1.1, tu - 1.0, -3.4, -2.3, 0.01, 0.875)
        mb.box("steel_dark", tu + 1.0, tu + 1.1, -3.4, -2.3, 0.01, 0.875)
    mb.box("whiteboard", 6.12, 6.16, -15.5, -10.5, 1.00, 2.25)
    mb.sign_panel("sign_conner", 6.14, 6.14, -7.2, -4.4, 1.50, 2.75, '+u')
    for lv in (-19.2, -16.0, -12.8, -9.6, -6.4, -2.8):
        led_bar(6.8, 13.0, lv - 0.09, lv + 0.09, CEIL_H)

    # =====================================================================
    # 6. HERO SPACE E — TEACHING LAB NO. 3: HIGH-BAY STRUCTURAL CRANE LAB (DOUBLE-HEIGHT!)
    #    u in [+14.0, +34.4], v in [-21.8, -0.6], z = 0.00..7.65 m (MSKTD Page 4!)
    #    BRIGHT YELLOW OVERHEAD BRIDGE CRANE on BLUE STEEL I-BEAM COLUMNS!
    # =====================================================================
    # Exposed structural concrete ceiling ribs overhead (clipped cleanly inside Zone G step at v=-15.80 for u > 24.0!)
    for ru in (16.5, 20.5, 24.5, 28.5, 32.5):
        v_rib0 = -21.6 if ru < 23.8 else -15.72
        mb.box("concrete_struct", ru - 0.22, ru + 0.22, v_rib0, -0.8, 7.18, 7.64)
    # 6 Blue Steel I-Beam Crane Runway Columns (3 along north side v=-1.4, 3 along south side v=-15.4)
    for cu in (15.6, 24.2, 33.2):
        for cv in (-1.4, -15.4):
            # Flange + web I-beam profile
            mb.box("steel_blue", cu - 0.22, cu + 0.22, cv - 0.24, cv - 0.16, 0.01, 6.95)
            mb.box("steel_blue", cu - 0.22, cu + 0.22, cv + 0.16, cv + 0.24, 0.01, 6.95)
            mb.box("steel_blue", cu - 0.08, cu + 0.08, cv - 0.16, cv + 0.16, 0.01, 6.95)
    # Two long crane runway steel girders running +u (z = 5.15..5.60)
    mb.box("steel_blue", 15.2, 33.8, -1.65, -1.15, 5.15, 5.60)
    mb.box("steel_blue", 15.2, 33.8, -15.65, -15.15, 5.15, 5.60)
    # BRIGHT SAFETY-YELLOW OVERHEAD BRIDGE CRANE DOUBLE GIRDER spanning v = -15.6..-1.2 at u = 24.5!
    mb.box("crane_yellow", 23.4, 24.0, -15.55, -1.25, 5.66, 6.38)
    mb.box("crane_yellow", 24.9, 25.5, -15.55, -1.25, 5.66, 6.38)
    # End trucks riding on blue runway beams
    mb.box("crane_yellow", 22.9, 26.0, -1.68, -1.12, 5.62, 6.08)
    mb.box("crane_yellow", 22.9, 26.0, -15.68, -15.12, 5.62, 6.08)
    # Yellow hoist trolley + cable + heavy crane hook centered over the concrete test beam!
    mb.box("steel_dark", 23.8, 25.1, -9.2, -7.8, 6.39, 6.85)
    mb.box("crane_yellow", 24.0, 24.9, -9.0, -8.0, 5.10, 5.65)
    mb.cyl_z("steel_dark", 24.45, -8.50, 0.03, 3.25, 5.10, segs=8)
    mb.box("crane_yellow", 24.28, 24.62, -8.68, -8.32, 2.85, 3.25)  # yellow pulley block

    # Heavy Concrete Structural Test Beam resting on TWO BLUE REACTION BLOCKS (exact match to MSKTD Page 4!)
    mb.box("steel_blue", 21.4, 22.4, -9.1, -7.9, 0.01, 0.92)
    mb.box("steel_blue", 26.5, 27.5, -9.1, -7.9, 0.01, 0.92)
    mb.box("concrete_struct", 20.6, 28.3, -8.82, -8.18, 0.93, 1.56)
    # Second structural testing steel frame near south-west corner of high-bay
    mb.box("steel_blue", 17.5, 18.0, -18.5, -18.0, 0.01, 4.20)
    mb.box("steel_blue", 21.5, 22.0, -18.5, -18.0, 0.01, 4.20)
    mb.box("steel_blue", 17.3, 22.2, -18.6, -17.9, 3.85, 4.30)

    # Tall Industrial Metal Storage Racks along north/west edges (MSKTD Page 4!)
    for ru in (16.5, 19.5, 22.5, 27.5, 30.5):
        for sv_p in (-2.6, -1.9):
            mb.box("steel_dark", ru - 1.25, ru - 1.18, sv_p - 0.04, sv_p + 0.04, 0.01, 3.40)
            mb.box("steel_dark", ru + 1.18, ru + 1.25, sv_p - 0.04, sv_p + 0.04, 0.01, 3.40)
        for sz in (0.65, 1.45, 2.25, 3.05):
            mb.box("steel_galv", ru - 1.22, ru + 1.22, -2.62, -1.88, sz, sz + 0.06)
            # Concrete cylinders & steel beam specimens sitting on racks
            mb.cyl_z("concrete_struct", ru - 0.55, -2.25, 0.14, sz + 0.065, sz + 0.42, segs=10)
            mb.cyl_z("concrete_struct", ru + 0.45, -2.25, 0.14, sz + 0.065, sz + 0.42, segs=10)

    # White High-Top Lab Tables with White Wheeled Stools (MSKTD Page 4!)
    for (tu, tv) in ((18.2, -5.2), (22.6, -5.2), (28.2, -5.2), (18.2, -12.6), (28.2, -12.6)):
        mb.box("laminate_white", tu - 1.45, tu + 1.45, tv - 0.58, tv + 0.58, 0.94, 0.99)
        for su in (-1.28, 1.28):
            mb.box("steel_dark", tu + su - 0.035, tu + su + 0.035, tv - 0.48, tv + 0.48, 0.01, 0.935)
        for cu in (tu - 0.85, tu, tu + 0.85):
            for sv in (-0.82, 0.82):
                mb.cyl_z("laminate_white", cu, tv + sv, 0.20, 0.66, 0.72, segs=12)
                mb.cyl_z("steel_dark", cu, tv + sv, 0.025, 0.04, 0.655, segs=8)
                mb.cyl_z("steel_dark", cu, tv + sv, 0.18, 0.01, 0.04, segs=8)

    # High-Bay Industrial LED Pendant Lights + Overhead Linear LEDs (100% native lighting!)
    for pu in (17.5, 22.0, 26.5, 31.0):
        for pv in (-4.5, -9.2, -13.8):
            mb.cyl_z("steel_dark", pu, pv, 0.02, 6.30, 7.20, segs=6)
            mb.cyl_z("alum_white", pu, pv, 0.34, 6.08, 6.32, segs=12)
            mb.cyl_z("led_highbay", pu, pv, 0.30, 6.03, 6.075, segs=12)
    mb.sign_panel("sign_conner", 14.08, 14.08, -10.5, -6.5, 2.20, 3.80, '+u')

    # =====================================================================
    # 7. HERO SPACE F — HAMP 1144 (100-SEAT TIERED LECTURE HALL, Zone D SW Ground)
    #    u in [-25.8, -5.6], v in [-33.0, -16.6], z = 0..3.22
    # =====================================================================
    int_wall('v', -16.6, -25.8, -5.6, 0.0, 3.22, doors=((-10.5, -8.5),), mat="plaster_wall")
    int_wall('v', -33.0, -25.8, -5.6, 0.0, 3.22, doors=((-18.5, -16.5), (-10.5, -8.5)), mat="plaster_wall")
    int_wall('u', -8.8, -33.0, -16.6, 0.0, 3.22, doors=((-20.2, -18.2), (-31.5, -29.5)), mat="plaster_wall")
    # Front teaching wall (v = -16.8): Twin 16-ft dark-green chalkboards + dual projection screens + oak lectern!
    mb.box("chalkboard", -23.8, -17.6, -16.82, -16.76, 0.95, 2.22)
    mb.box("chalkboard", -16.6, -10.4, -16.82, -16.76, 0.95, 2.22)
    mb.sign_panel("sign_lecture", -22.8, -18.2, -16.86, -16.86, 1.35, 3.05, '-v')
    mb.box("whiteboard", -15.8, -11.2, -16.86, -16.82, 1.35, 3.05)  # second AV screen
    # Oak instructor podium & front demonstration desk
    mb.box("oak_wood", -18.2, -15.8, -19.2, -18.3, 0.01, 0.98)
    mb.box("oak_wood", -16.4, -15.6, -19.3, -18.6, 0.99, 1.24)
    # 7 Stepped Carpeted Lecture Tiers (rising from v=-20.6 to v=-32.4, z=0.048..1.26) + 98 Fixed Burgundy Seats!
    for tier in range(7):
        tv1 = -20.5 - tier * 1.65
        tv0 = tv1 - 1.65
        tz = (tier + 1) * 0.18 + 0.048
        mb.box("carpet_gray", -25.4, -9.2, tv0 + 0.008, tv1 - 0.008, 0.048, tz)
        # Continuous oak/laminate writing ledge in front of row
        mb.box("oak_wood", -24.8, -18.2, tv1 - 0.42, tv1 - 0.12, tz + 0.68, tz + 0.72)
        mb.box("oak_wood", -16.2, -9.8, tv1 - 0.42, tv1 - 0.12, tz + 0.68, tz + 0.72)
        # 14 Fixed burgundy seats per row (7 left of center aisle, 7 right of center aisle)
        seat_us = [-24.4 + i * 0.92 for i in range(7)] + [-15.8 + i * 0.92 for i in range(7)]
        for su in seat_us:
            mb.box("seat_burgundy", su - 0.25, su + 0.25, tv0 + 0.34, tv0 + 0.78, tz + 0.425, tz + 0.485)
            mb.box("seat_burgundy", su - 0.25, su + 0.25, tv0 + 0.25, tv0 + 0.33, tz + 0.44, tz + 0.92)
            mb.box("steel_dark", su - 0.22, su - 0.18, tv0 + 0.38, tv0 + 0.72, tz + 0.01, tz + 0.415)
            mb.box("steel_dark", su + 0.18, su + 0.22, tv0 + 0.38, tv0 + 0.72, tz + 0.01, tz + 0.415)
    # Warm recessed acoustic ceiling LED strips in HAMP 1144
    for tv in (-19.0, -22.5, -26.0, -29.5):
        led_bar(-24.2, -10.2, tv - 0.10, tv + 0.10, CEIL_H)

    # =====================================================================
    # 8. GROUND FLOOR REMAINING ZONES: HAMP 1252 (63-seat), CE OFFICE 1141, CNE 1259,
    #    NW CLASSROOMS/LABS, CORRIDORS & RESTROOMS (Zero Empty Voids!)
    # =====================================================================
    # Main Ground Floor Double-Loaded Corridors (v=-43.0 along SE leg, u=-14.2 along NW/Central, v=+20.2 cross-corridor)
    # HAMP 1252 (63-seat tiered hall in SE leg: u in [-4.5, +10.5], v in [-52.0, -44.2])
    int_wall('v', -44.2, -4.5, 23.4, 0.0, 3.22, doors=((2.0, 3.8), (13.0, 14.8), (19.5, 21.0)), mat="plaster_wall")
    int_wall('v', -40.8, -4.5, 23.4, 0.0, 3.22, doors=((1.0, 2.8), (9.5, 11.2), (16.5, 18.2)), mat="plaster_wall")
    int_wall('u', 10.5, -52.0, -44.2, 0.0, 3.22, doors=(), mat="plaster_wall")
    for tier in range(5):
        tv0 = -51.6 + tier * 1.15
        tz = (5 - tier) * 0.15
        mb.box("carpet_gray", -4.0, 10.0, tv0, tv0 + 1.15, 0.0, tz)
        for su in range(-3, 10, 1):
            mb.box("seat_burgundy", su - 0.24, su + 0.24, tv0 + 0.25, tv0 + 0.65, tz + 0.42, tz + 0.48)
            mb.box("seat_burgundy", su - 0.24, su + 0.24, tv0 + 0.18, tv0 + 0.25, tz + 0.44, tz + 0.88)
    # CE Main Office 1141 & CNE Office 1259 (u in [10.6, 23.2], v in [-52.0, -44.2] & v in [-40.6, -34.5]) + LEDs!
    for lv in (-49.5, -46.0):
        led_bar(-3.5, 9.5, lv - 0.10, lv + 0.10, CEIL_H)  # HAMP 1252 lighting
    add_desk(14.5, -48.0, 0.045, 2.4, 0.90, "oak_wood", -1, 'v')
    add_desk(19.5, -48.0, 0.045, 1.8, 0.80, "oak_wood", 1, 'v')
    led_bar(12.0, 22.0, -48.1, -47.9, CEIL_H)
    for ou in (0.5, 5.5, 11.5, 17.5):
        add_desk(ou, -37.5, 0.045, 1.7, 0.80, "oak_wood", -1, 'v')
        led_bar(ou - 1.5, ou + 1.5, -37.6, -37.4, CEIL_H)
    # Zone D SW Corner Ground (u in [-25.8, -9.4], v in [-52.0, -33.2]): Materials & Pavement Testing Lab + Corridor!
    int_wall('u', -9.4, -52.0, -33.2, 0.0, CEIL_H, doors=((-46.0, -44.0), (-38.0, -36.0)))
    int_wall('v', -42.5, -25.8, -9.4, 0.0, CEIL_H, doors=((-18.5, -16.5),))
    for (mu, mv) in ((-21.5, -37.8), (-14.5, -37.8), (-21.5, -47.2), (-14.5, -47.2)):
        mb.box("laminate_white", mu - 2.0, mu + 2.0, mv - 0.70, mv + 0.70, 0.86, 0.92)
        mb.box("steel_dark", mu - 1.8, mu - 1.7, mv - 0.60, mv + 0.60, 0.048, 0.855)
        mb.box("steel_dark", mu + 1.7, mu + 1.8, mv - 0.60, mv + 0.60, 0.048, 0.855)
        led_bar(mu - 2.2, mu + 2.2, mv - 0.10, mv + 0.10, CEIL_H)
    # Ground SE Corridor LEDs
    for cu in (-4.0, 4.0, 12.0, 20.0):
        led_bar(cu - 2.0, cu + 2.0, -42.6, -42.4, CEIL_H)

    # =====================================================================
    # 9. UPPER FLOORS (F1=4.0, F2=8.0, F3=12.0) — COMPLETE WALKABLE PROGRAM
    #    - F1 (4.0m): EAPS Main Office 2169 + Geology Displays, Geotech/Hydraulics Labs, Classrooms, Offices
    #    - F2 (8.0m): 2nd-Floor Green Roof Study Lounge, HAMP 3144 (60-station ITaP Lab), Labs, Offices
    #    - F3 (12.0m): Graduate Design Studios, EAPS Labs, Conference Room behind 4 Portal Windows, Offices
    # =====================================================================
    for fl in (0, 1, 2, 3):
        zf = FL_Z[fl]
        zc = zf + CEIL_H
        # Continuous spine corridors on every floor:
        #   - NW-SE spine corridor in Zone B/F: u in [-15.8, -12.6], v in [2.6, 38.2]
        #   - NE-SW cross corridor in Zone F/E: v in [22.2, 25.2], u in [-12.6, 28.4]
        #   - SE L-Wing spine corridor (F1-F3): u in [-9.2, -6.4], v in [-44.2, -16.2] & v in [-44.2, -41.0], u in [-6.4, 23.4]
        int_wall('u', -15.8, 2.6, 30.0, zf, zc, doors=((6.0, 7.4), (13.0, 14.4), (20.0, 21.4), (26.0, 27.4)))
        int_wall('u', -12.6, 2.6, 38.2, zf, zc, doors=((8.0, 9.6), (16.0, 17.6), (22.4, 25.0), (31.0, 32.6)))
        int_wall('v', 22.2, -12.6, 22.6, zf, zc, doors=((-6.0, -4.4), (4.0, 5.6), (14.0, 15.6)))
        int_wall('v', 25.2, -12.6, 22.6, zf, zc, doors=((-5.0, -3.4), (5.0, 6.6), (15.0, 16.6)))

        # Corridor linear LEDs & red EXIT signs on every floor
        for cv in (6.0, 12.0, 18.0, 24.0, 30.0, 35.0):
            led_bar(-14.6, -13.8, cv - 0.8, cv + 0.8, zc)
        for cu in (-8.0, -1.0, 6.0, 13.0, 20.0):
            led_bar(cu - 0.8, cu + 0.8, 23.4, 24.0, zc)
        mb.box("exit_red", -14.45, -13.95, 2.90, 2.98, zc - 0.32, zc - 0.14)
        mb.box("exit_red", 22.10, 22.18, 23.45, 23.95, zc - 0.32, zc - 0.14)

        # Tiled Restroom Block on every floor (Zone F north core: u in [-12.4, -4.8], v in [25.4, 31.8]) + LED light!
        mb.box("tile_restroom", -12.2, -5.0, 25.5, 31.6, zf + (0.048 if fl == 0 else 0.006), zf + (0.064 if fl == 0 else 0.022))
        for sv in (26.6, 28.0, 29.4, 30.6):
            mb.box("alum_bronze", -12.0, -10.2, sv, sv + 0.05, zf + 0.24, zf + 2.05)  # stall partitions
        mb.box("laminate_white", -6.2, -5.2, 26.2, 30.8, zf + 0.82, zf + 0.88)      # vanity counter
        mb.box("glass", -5.24, -5.20, 26.3, 30.7, zf + 1.05, zf + 2.05)             # vanity mirror
        led_bar(-11.0, -6.2, 28.4, 28.6, zc)

        # Zone F North Wing (u in [-4.6, +12.5], v in [25.4, 38.2]) & Zone E West Wing (u in [12.7, 22.8], v in [20.5, 38.2])
        # Partitioned, furnished & brightly lit on ALL 4 floors so ZERO dark voids ever appear in cutaways!
        int_wall('u', -4.6, 25.4, 38.2, zf, zc)
        int_wall('u', 4.0, 25.4, 38.2, zf, zc)
        int_wall('u', 12.7, 20.5, 38.2, zf, zc, doors=((22.6, 24.8), (30.0, 31.6)))
        int_wall('v', 29.5, 12.7, 22.8, zf, zc, doors=((16.5, 18.2),))
        for (cu, cv) in ((-0.3, 31.8), (8.2, 31.8), (17.6, 34.0), (17.6, 25.5)):
            add_desk(cu, cv, zf + (0.045 if fl == 0 else 0.0), 2.4, 0.90, "oak_wood", 1, 'v')
            led_bar(cu - 2.4, cu + 2.4, cv - 0.10, cv + 0.10, zc)

        # Zone F South Core (u in [-12.4, +22.4], v in [2.6, 22.0]) — Hydraulics/Geotech Labs on Ground, EAPS/Labs on F1-F3!
        if fl == 0:
            int_wall('u', 0.0, 2.6, 22.0, zf, zc, doors=((11.0, 12.8),))
            int_wall('u', 11.5, 2.6, 22.0, zf, zc, doors=((11.0, 12.8),))
            for (lu, lv) in ((-6.0, 11.0), (-6.0, 17.5), (5.8, 8.5), (5.8, 16.0), (17.0, 8.5), (17.0, 16.0)):
                mb.box("laminate_white", lu - 2.8, lu + 2.8, lv - 0.75, lv + 0.75, 0.86, 0.92)
                mb.box("steel_dark", lu - 2.5, lu - 2.4, lv - 0.65, lv + 0.65, 0.048, 0.855)
                mb.box("steel_dark", lu + 2.4, lu + 2.5, lv - 0.65, lv + 0.65, 0.048, 0.855)
                led_bar(lu - 3.2, lu + 3.2, lv - 0.12, lv + 0.12, zc)
        elif fl == 3:
            for (lu, lv) in ((-6.0, 11.5), (4.5, 11.5), (15.5, 11.5)):
                add_desk(lu, lv, zf, 2.4, 0.90, "oak_wood", -1, 'v')
                led_bar(lu - 2.8, lu + 2.8, lv - 0.12, lv + 0.12, zc)

        # Zone B perimeter classrooms/offices along SW Stadium Mall facade (u in [-25.8, -16.0], v in [2.6, 29.8])
        for dv in (10.0, 17.5, 24.0):
            int_wall('v', dv, -25.8, -16.0, zf, zc)
        for rv in (6.2, 13.8, 20.8, 27.0):
            add_desk(-21.2, rv - 1.2, zf, 2.2, 0.80, "laminate_white", 1, 'v')
            add_desk(-21.2, rv + 1.2, zf, 2.2, 0.80, "laminate_white", -1, 'v')
            led_bar(-23.8, -17.6, rv - 0.10, rv + 0.10, zc)

        # Zone A classrooms & grad studios (Floors 0, 1, 2 only)
        if fl <= 2:
            int_wall('v', 48.0, -14.0, 12.4, zf, zc, doors=((-8.0, -6.4), (0.0, 1.6), (7.0, 8.6)))
            for du in (-4.5, 4.0):
                int_wall('u', du, 39.0, 57.0, zf, zc)
            for cu in (-9.5, -0.5, 8.2):
                for cv in (43.5, 52.5):
                    add_desk(cu, cv, zf, 2.4, 0.90, "oak_wood", 1, 'v')
                    led_bar(cu - 2.0, cu + 2.0, cv - 0.10, cv + 0.10, zc)

        # Zone F central research labs / EAPS / Green Roof Study Lounge
        if fl == 1:
            # EAPS Main Office (2169) & Illuminated Corridor Mineral/Fossil Display Cases!
            for du in (-2.0, 3.0, 8.0):
                mb.box("walnut_wood", du - 1.1, du + 1.1, 21.65, 22.10, zf + 0.01, zf + 0.82)
                mb.box("glass", du - 1.05, du + 1.05, 21.68, 22.08, zf + 0.83, zf + 2.15)
                mb.box("walnut_wood", du - 1.1, du + 1.1, 21.65, 22.10, zf + 2.16, zf + 2.28)
                mb.cyl_z("gold_purdue", du - 0.45, 21.88, 0.16, zf + 0.86, zf + 1.28, segs=8)
                mb.cyl_z("limestone", du + 0.45, 21.88, 0.18, zf + 0.86, zf + 1.35, segs=7)
            for cu in (-5.0, 3.0, 11.0, 18.0):
                add_desk(cu, 12.0, zf, 2.2, 0.85, "oak_wood", -1, 'v')
                led_bar(cu - 2.0, cu + 2.0, 12.0 - 0.10, 12.0 + 0.10, zc)
            # Floor 1 Zone G West (Structural Instrumentation & Geotech Lab overlooking High-Bay Crane Lab!)
            int_wall('u', 4.5, -15.8, 2.0, zf, zc, doors=((-8.0, -6.2),))
            for (lu, lv) in ((-0.5, -11.5), (-0.5, -4.5), (9.2, -16.5), (9.2, -10.5), (9.2, -4.0)):
                mb.box("laminate_white", lu - 2.2, lu + 2.2, lv - 0.65, lv + 0.65, zf + 0.82, zf + 0.88)
                mb.box("steel_dark", lu - 2.0, lu - 1.9, lv - 0.55, lv + 0.55, zf + 0.01, zf + 0.815)
                mb.box("steel_dark", lu + 1.9, lu + 2.0, lv - 0.55, lv + 0.55, zf + 0.01, zf + 0.815)
                led_bar(lu - 2.4, lu + 2.4, lv - 0.10, lv + 0.10, zc)
        elif fl == 2:
            # 2nd-Floor Student Study Lounge opening directly onto M. Katherine Banks Green Roof (v = +2.28)!
            mb.box("carpet_gray", -4.0, 12.0, 3.0, 12.0, zf + 0.006, zf + 0.024)
            for (lu, lv, ang) in ((-1.0, 5.5, 1.2), (1.2, 5.5, 2.0), (8.2, 5.5, 1.2), (10.4, 5.5, 2.0)):
                add_tub_armchair(lu, lv, zf + 0.024, face_ang=ang)
            for (tu, tv) in ((0.1, 8.8), (5.8, 8.8), (9.5, 8.8)):
                mb.box("oak_wood", tu - 1.2, tu + 1.2, tv - 0.6, tv + 0.6, zf + 0.72, zf + 0.77)
                mb.box("steel_dark", tu - 1.0, tu - 0.9, tv - 0.45, tv + 0.45, zf + 0.025, zf + 0.715)
                mb.box("steel_dark", tu + 0.9, tu + 1.0, tv - 0.45, tv + 0.45, zf + 0.025, zf + 0.715)
            led_bar(-3.0, 11.0, 6.2, 6.4, zc)
            led_bar(-3.0, 11.0, 10.2, 10.4, zc)
            # Also light & furnish Zone F mid-south & Zone C Floor 2 Engineering Design Studio (zero dark zones in cutaway_f2!)
            for (lu, lv) in ((-4.5, 17.0), (5.5, 17.0), (16.5, 12.0), (16.5, 17.0)):
                add_desk(lu, lv, zf, 2.2, 0.85, "oak_wood", -1, 'v')
                led_bar(lu - 2.4, lu + 2.4, lv - 0.10, lv + 0.10, zc)
            for (tu, tv) in ((-21.5, -10.0), (-21.5, -3.5), (-14.5, -10.0), (-14.5, -3.5)):
                mb.box("laminate_white", tu - 1.8, tu + 1.8, tv - 0.75, tv + 0.75, zf + 0.72, zf + 0.77)
                mb.box("steel_dark", tu - 1.6, tu - 1.5, tv - 0.65, tv + 0.65, zf + 0.01, zf + 0.715)
                mb.box("steel_dark", tu + 1.5, tu + 1.6, tv - 0.65, tv + 0.65, zf + 0.01, zf + 0.715)
                led_bar(tu - 2.0, tu + 2.0, tv - 0.10, tv + 0.10, zc)
        elif fl == 3:
            # 4th-Floor Executive Conference Room directly behind the 4 upper SW portal windows (Zone C F3!)
            mb.box("carpet_gray", -26.4, -12.0, -14.8, 1.2, zf + 0.006, zf + 0.024)
            mb.box("walnut_wood", -21.5, -16.5, -10.5, -1.5, zf + 0.72, zf + 0.78)
            mb.box("steel_dark", -20.6, -17.4, -9.5, -2.5, zf + 0.025, zf + 0.715)
            for sv in (-9.2, -7.4, -5.6, -3.8, -2.0):
                for su in (-22.1, -15.9):
                    mb.box("chair_black", su - 0.24, su + 0.24, sv - 0.24, sv + 0.24, zf + 0.44, zf + 0.88)
            led_bar(-23.0, -15.0, -6.1, -5.9, zc)

        # Zone D Upper Floors (F1, F2, F3):
        if fl >= 1:
            int_wall('u', -9.4, -44.0, -16.2, zf, zc, doors=((-22.0, -20.2), (-30.0, -28.2), (-38.0, -36.2)))
            int_wall('v', -44.2, -9.4, 23.4, zf, zc, doors=((0.0, 1.6), (8.0, 9.6), (16.0, 17.6)))
            int_wall('v', -41.0, -5.2, 23.4, zf, zc, doors=((2.0, 3.6), (10.0, 11.6), (18.0, 19.6)))
            if fl == 2:
                # HAMP 3144 — 60-Station Purdue ITaP Computer Lab (Zone D SW F2: u in [-25.6, -9.6], v in [-33.4, -16.8]!)
                # Enclosed cleanly by north & south walls + instructor station + projection screen!
                int_wall('v', -16.6, -25.8, -9.4, zf, zc, doors=((-12.5, -10.8),))
                int_wall('v', -33.6, -25.8, -9.4, zf, zc, doors=((-12.5, -10.8),))
                mb.sign_panel("sign_lecture", -20.5, -15.5, -16.78, -16.78, zf + 1.25, zf + 2.85, '-v')
                add_desk(-18.0, -17.6, zf, 2.0, 0.75, "oak_wood", -1, 'v')
                for row in range(6):
                    rv = -19.8 - row * 2.25
                    mb.box("laminate_white", -24.6, -10.6, rv - 0.42, rv + 0.42, zf + 0.72, zf + 0.76)
                    for su in (-23.8, -19.5, -15.2, -11.4):
                        mb.box("steel_dark", su - 0.04, su + 0.04, rv - 0.36, rv + 0.36, zf + 0.01, zf + 0.715)
                    # 10 PC monitors + keyboards + full ergonomic swivel chairs (backrest + spine + 5-star base!) per row = 60 stations!
                    for st in range(10):
                        su = -24.0 + st * 1.42
                        mb.box("screen_dark", su - 0.24, su + 0.24, rv + 0.14, rv + 0.20, zf + 0.86, zf + 1.16)
                        mb.box("screen_glow", su - 0.21, su + 0.21, rv + 0.12, rv + 0.14, zf + 0.89, zf + 1.13)
                        mb.box("steel_dark", su - 0.18, su + 0.18, rv - 0.24, rv - 0.06, zf + 0.765, zf + 0.785)  # keyboard
                        cy = rv - 0.54
                        mb.box("chair_black", su - 0.20, su + 0.20, cy - 0.20, cy + 0.20, zf + 0.44, zf + 0.49)
                        mb.box("chair_black", su - 0.19, su + 0.19, cy - 0.23, cy - 0.17, zf + 0.495, zf + 0.86)
                        mb.box("steel_dark", su - 0.03, su + 0.03, cy - 0.25, cy - 0.23, zf + 0.42, zf + 0.72)
                        mb.box("steel_dark", su - 0.03, su + 0.03, cy - 0.23, cy, zf + 0.41, zf + 0.44)
                        mb.cyl_z("steel_dark", su, cy, 0.024, zf + 0.06, zf + 0.435, segs=8)
                        mb.box("steel_dark", su - 0.20, su + 0.20, cy - 0.024, cy + 0.024, zf + 0.01, zf + 0.065)
                        mb.box("steel_dark", su - 0.024, su + 0.024, cy - 0.20, cy + 0.20, zf + 0.01, zf + 0.065)
                    led_bar(-24.4, -10.8, rv - 0.08, rv + 0.08, zc)
                # Also furnish & light Zone D SW Corner on Floor 2 (u in [-25.6, -9.6], v in [-52.0, -33.8])!
                for rv in (-38.5, -47.2):
                    add_desk(-18.0, rv, zf, 2.4, 0.85, "oak_wood", 1, 'v')
                    led_bar(-23.5, -12.0, rv - 0.10, rv + 0.10, zc)
            else:
                # Geotechnical/Environmental Labs & Faculty Offices on F1 & F3
                for rv in (-21.0, -27.5, -36.0, -47.5):
                    add_desk(-18.0, rv, zf, 2.4, 0.85, "oak_wood", 1, 'v')
                    led_bar(-23.0, -12.0, rv - 0.10, rv + 0.10, zc)
            # SE leg faculty offices & seminar rooms on F1, F2, F3
            for du in (4.0, 12.0, 18.0):
                int_wall('u', du, -52.0, -44.2, zf, zc)
                int_wall('u', du, -41.0, -34.2, zf, zc)
            for cu in (0.0, 8.0, 15.0, 20.5):
                add_desk(cu, -48.0, zf, 1.8, 0.80, "oak_wood", -1, 'v')
                add_desk(cu, -37.5, zf, 1.8, 0.80, "oak_wood", 1, 'v')
                led_bar(cu - 1.6, cu + 1.6, -48.1, -47.9, zc)
                led_bar(cu - 1.6, cu + 1.6, -37.6, -37.4, zc)

    mb.finalize()

    # =====================================================================
    # 10. 100% NATIVE ARCHITECTURAL INTERIOR FILL LIGHTS (Invisible to Camera/Glossy)
    #     Ensures every hero room, atrium, corridor, lab & stairwell renders crisp & luminous
    #     with ZERO external helper lights!
    # =====================================================================
    native_lights = [
        # Wood Commons Atrium (double-height)
        ("HAMP_Light_WoodCommons_A", -19.0, -7.0, 6.80, 5.0, 6.0, 420.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_WoodCommons_B", -14.5, -4.0, 6.80, 4.5, 6.0, 360.0, (1.0, 0.96, 0.90)),
        # Curved Vestibule & Swanlund Lounge
        ("HAMP_Light_Swanlund", -0.5, -11.5, 3.05, 4.5, 4.5, 220.0, (1.0, 0.96, 0.88)),
        # Teaching Lab No. 1
        ("HAMP_Light_Lab1", 0.5, -2.0, 3.05, 4.8, 4.2, 240.0, (1.0, 0.97, 0.92)),
        # Teaching Lab No. 2 (Conner Structural Teaching Lab)
        ("HAMP_Light_ConnerLab2_A", 9.8, -14.0, 3.05, 4.5, 5.5, 280.0, (1.0, 0.97, 0.92)),
        ("HAMP_Light_ConnerLab2_B", 9.8, -6.5, 3.05, 4.5, 5.0, 240.0, (1.0, 0.97, 0.92)),
        # Teaching Lab No. 3 (High-Bay Structural Crane Lab — double-height!)
        ("HAMP_Light_HighBay_A", 20.5, -8.5, 6.45, 7.0, 8.0, 650.0, (1.0, 0.97, 0.93)),
        ("HAMP_Light_HighBay_B", 29.0, -8.5, 6.45, 7.0, 8.0, 650.0, (1.0, 0.97, 0.93)),
        # HAMP 1144 Tiered Lecture Hall
        ("HAMP_Light_1144_Front", -17.0, -21.0, 3.05, 8.0, 4.0, 300.0, (1.0, 0.95, 0.88)),
        ("HAMP_Light_1144_Rear", -17.0, -28.0, 3.05, 8.0, 4.0, 280.0, (1.0, 0.95, 0.88)),
        # HAMP 3144 ITaP Computer Lab (Floor 2)
        ("HAMP_Light_3144_A", -17.5, -22.0, 11.05, 8.0, 4.5, 300.0, (1.0, 0.97, 0.93)),
        ("HAMP_Light_3144_B", -17.5, -28.5, 11.05, 8.0, 4.5, 280.0, (1.0, 0.97, 0.93)),
        # Floor 2 Green Roof Study Lounge
        ("HAMP_Light_GreenRoofLounge", 4.0, 7.5, 11.05, 6.5, 4.5, 240.0, (1.0, 0.96, 0.90)),
        # Corridors & NE Glazed Stairwell
        ("HAMP_Light_Corridor_G", -14.2, 16.0, 3.05, 2.0, 12.0, 180.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_Corridor_F1", -14.2, 16.0, 7.05, 2.0, 12.0, 180.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_StairNE_F1", 25.8, 29.4, 7.20, 3.2, 3.2, 220.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_Conf_F3", -19.0, -6.0, 15.05, 6.0, 7.0, 260.0, (1.0, 0.96, 0.90)),
    ]
    for (nm, lu, lv, lz, su, sv, en, col) in native_lights:
        add_native_area_light(coll, nm, lu, lv, lz, su, sv, en, col)

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    build_materials()
    build_exterior(coll)
    build_interior(coll)

    # Save clean portable asset (ZERO leaked render-support cameras/grounds!)
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_BLEND))

    # Report summary stats
    objs = list(coll.objects)
    mesh_objs = [o for o in objs if o.type == 'MESH']
    light_objs = [o for o in objs if o.type == 'LIGHT']
    total_verts = sum(len(o.data.vertices) for o in mesh_objs)
    total_polys = sum(len(o.data.polygons) for o in mesh_objs)
    pts = [o.matrix_world @ Vector(c) for o in mesh_objs for c in o.bound_box]
    bmin = [min(p[i] for p in pts) for i in range(3)]
    bmax = [max(p[i] for p in pts) for i in range(3)]
    print(f"SAVED: {OUT_BLEND}")
    print(f"Collection: {COLL_NAME} | Objects: {len(objs)} ({len(mesh_objs)} meshes, {len(light_objs)} native lights)")
    print(f"Verts: {total_verts:,} | Polys: {total_polys:,}")
    print(f"Bounds min: {[round(x, 3) for x in bmin]} | max: {[round(x, 3) for x in bmax]}")

if __name__ == "__main__":
    main()
