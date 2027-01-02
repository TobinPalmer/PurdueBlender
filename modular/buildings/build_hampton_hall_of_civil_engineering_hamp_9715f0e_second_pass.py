"""
Second-pass high-detail exterior + walkable multi-floor interior builder for:
Delon and Elizabeth Hampton Hall of Civil Engineering (HAMP)
Building ID : hampton_hall_of_civil_engineering_hamp_9715f0e
Collection  : Asset_hampton_hall_of_civil_engineering_hamp_9715f0e
Official FID: 272 (550 Stadium Mall Drive, West Lafayette, IN)

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
    --background --threads 2 \
    --python modular/buildings/build_hampton_hall_of_civil_engineering_hamp_9715f0e_second_pass.py \
    < /dev/null
"""
import math
import os
import struct
import zlib
import bpy
import bmesh
from mathutils import Vector, Matrix

BUILDING_ID = "hampton_hall_of_civil_engineering_hamp_9715f0e"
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
    # 1. Purdue Clinker Red-Brown Brick (TRUE triplanar normal-blended running-bond in local u/v frame -> 100% uniform on ALL 4 faces!)
    m, nt, bsdf, _ = new_mat("HAMP_Brick_Clinker")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, -THETA)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(mp.outputs["Vector"], sep.inputs["Vector"])
    # Rotate geometry Normal into local (u, v, z) to select Y (v) on u-walls and X (u) on v-walls!
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    mp_n = nt.nodes.new("ShaderNodeMapping")
    mp_n.vector_type = 'NORMAL'
    mp_n.inputs["Rotation"].default_value = (0.0, 0.0, -THETA)
    nt.links.new(geom.outputs["Normal"], mp_n.inputs["Vector"])
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(mp_n.outputs["Vector"], sep_n.inputs["Vector"])
    abs_nx = nt.nodes.new("ShaderNodeMath"); abs_nx.operation = 'ABSOLUTE'
    nt.links.new(sep_n.outputs["X"], abs_nx.inputs[0])
    sel_gt = nt.nodes.new("ShaderNodeMath"); sel_gt.operation = 'GREATER_THAN'
    sel_gt.inputs[1].default_value = 0.5
    nt.links.new(abs_nx.outputs["Value"], sel_gt.inputs[0])
    # Horizontal coordinate = Y when |nx| > 0.5 (u-facing walls), else X (v-facing walls)
    mix_h = nt.nodes.new("ShaderNodeMix"); mix_h.data_type = 'FLOAT'
    nt.links.new(sel_gt.outputs["Value"], mix_h.inputs["Factor"])
    nt.links.new(sep.outputs["X"], mix_h.inputs["A"])
    nt.links.new(sep.outputs["Y"], mix_h.inputs["B"])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mix_h.outputs["Result"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.0085
    brk.inputs["Mortar Smooth"].default_value = 0.14
    brk.inputs["Color1"].default_value = (0.33, 0.112, 0.060, 1.0)
    brk.inputs["Color2"].default_value = (0.145, 0.058, 0.040, 1.0)
    brk.inputs["Mortar"].default_value = (0.48, 0.45, 0.40, 1.0)
    brk.inputs["Brick Width"].default_value = 0.24
    brk.inputs["Row Height"].default_value = 0.08
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    n_var = nt.nodes.new("ShaderNodeTexNoise")
    n_var.inputs["Scale"].default_value = 1.6
    n_var.inputs["Detail"].default_value = 5.0
    nt.links.new(mp.outputs["Vector"], n_var.inputs["Vector"])
    mix_c = nt.nodes.new("ShaderNodeMix"); mix_c.data_type = 'RGBA'; mix_c.blend_type = 'MULTIPLY'
    mix_c.inputs["Factor"].default_value = 0.20
    nt.links.new(brk.outputs["Color"], mix_c.inputs["A"])
    nt.links.new(n_var.outputs["Color"], mix_c.inputs["B"])
    nt.links.new(mix_c.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.28; bump.inputs["Distance"].default_value = 0.012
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
    bsdf.inputs["Roughness"].default_value = 0.74
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.09; bmp.inputs["Distance"].default_value = 0.006
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["limestone"] = m

    # 3. Warm Cream Indiana Limestone Spandrel Panel (matching purdue_hamp_2024.jpg warm stone pilasters!)
    m, nt, bsdf, _ = new_mat("HAMP_Limestone_Spandrel")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 5.5; ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.2; cr.color_ramp.elements[0].color = (0.60, 0.57, 0.52, 1.0)
    cr.color_ramp.elements[1].position = 0.8; cr.color_ramp.elements[1].color = (0.72, 0.68, 0.62, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.76
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.12; bmp.inputs["Distance"].default_value = 0.007
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["spandrel_stone"] = m

    # 4. Rich Burnt Terracotta-Copper Standing-Seam Roof (deep weathered terracotta + matte satin finish; 3D ribs added geometrically!)
    m, nt, bsdf, _ = new_mat("HAMP_Terracotta_Roof")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 3.2; ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25; cr.color_ramp.elements[0].color = (0.21, 0.072, 0.048, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.33, 0.122, 0.078, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.18
    bsdf.inputs["Roughness"].default_value = 0.56
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.10; bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["terracotta_roof"] = m
    # Slightly darker oxidized standing-seam rib metal
    m_rib, nt_r, bsdf_r, _ = new_mat("HAMP_Terracotta_Seam")
    bsdf_r.inputs["Base Color"].default_value = (0.16, 0.055, 0.038, 1.0)
    bsdf_r.inputs["Metallic"].default_value = 0.24
    bsdf_r.inputs["Roughness"].default_value = 0.48
    MATS["terracotta_seam"] = m_rib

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
    quick_pbr("plaster_wall", "HAMP_Int_Plaster_WarmWhite", (0.85, 0.83, 0.79, 1.0), 0.78, 0.0, 6.0, 0.02)
    quick_pbr("accent_teal", "HAMP_Int_Accent_Teal", (0.08, 0.34, 0.39, 1.0), 0.55, 0.0)
    quick_pbr("accent_navy", "HAMP_Int_Accent_Slate", (0.16, 0.20, 0.26, 1.0), 0.62, 0.0)
    quick_pbr("baseboard", "HAMP_Int_Baseboard_Rubber", (0.10, 0.11, 0.12, 1.0), 0.48, 0.0)
    quick_pbr("terrazzo", "HAMP_Int_Terrazzo_Lobby", (0.64, 0.61, 0.56, 1.0), 0.26, 0.0, 20.0, 0.02)
    quick_pbr("tile_restroom", "HAMP_Int_Tile_Ceramic", (0.74, 0.75, 0.73, 1.0), 0.30, 0.0, 12.0, 0.03)
    quick_pbr("walnut_wood", "HAMP_Int_Walnut_Trim", (0.22, 0.13, 0.07, 1.0), 0.38, 0.0, 8.0, 0.03)
    quick_pbr("laminate_white", "HAMP_Int_Table_White", (0.86, 0.87, 0.86, 1.0), 0.32, 0.0)
    quick_pbr("chair_green", "HAMP_Int_Swanlund_Green", (0.24, 0.48, 0.22, 1.0), 0.78, 0.0, 28.0, 0.05)
    quick_pbr("chair_black", "HAMP_Int_Chair_Charcoal", (0.13, 0.14, 0.16, 1.0), 0.56, 0.0)
    quick_pbr("chair_white", "HAMP_Int_Chair_WhiteShell", (0.88, 0.89, 0.88, 1.0), 0.34, 0.0)
    quick_pbr("seat_burgundy", "HAMP_Int_Audit_Seat", (0.20, 0.035, 0.045, 1.0), 0.78, 0.0, 24.0, 0.05)
    quick_pbr("chalkboard", "HAMP_Int_Chalkboard", (0.08, 0.15, 0.11, 1.0), 0.62, 0.0)
    quick_pbr("whiteboard", "HAMP_Int_Whiteboard", (0.91, 0.92, 0.92, 1.0), 0.14, 0.0)
    quick_pbr("screen_dark", "HAMP_Int_Monitor_Dark", (0.05, 0.07, 0.10, 1.0), 0.12, 0.10)
    # Upgraded EXT-R04-1: Multi-scale Organic Botanical Sedum & Humus Mulch PBR Materials (100% Portable Procedural)
    def botanical_pbr(key, name, c_dark, c_light, rough=0.88, scale_macro=2.8, scale_micro=22.0, bump_str=0.35):
        m, nt, bsdf, _ = new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns_m = nt.nodes.new("ShaderNodeTexNoise")
        ns_m.inputs["Scale"].default_value = scale_macro
        ns_m.inputs["Detail"].default_value = 6.0
        ns_m.inputs["Roughness"].default_value = 0.68
        nt.links.new(tc.outputs["Object"], ns_m.inputs["Vector"])
        ns_f = nt.nodes.new("ShaderNodeTexNoise")
        ns_f.inputs["Scale"].default_value = scale_micro
        ns_f.inputs["Detail"].default_value = 9.0
        ns_f.inputs["Roughness"].default_value = 0.78
        nt.links.new(tc.outputs["Object"], ns_f.inputs["Vector"])
        mx_f = nt.nodes.new("ShaderNodeMath"); mx_f.operation = 'MULTIPLY_ADD'
        mx_f.inputs[1].default_value = 0.55
        nt.links.new(ns_m.outputs["Fac"], mx_f.inputs[0])
        nt.links.new(ns_f.outputs["Fac"], mx_f.inputs[2])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.42; cr.color_ramp.elements[0].color = c_dark
        cr.color_ramp.elements[1].position = 0.92; cr.color_ramp.elements[1].color = c_light
        nt.links.new(mx_f.outputs["Value"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.018
        nt.links.new(ns_f.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        MATS[key] = m

    botanical_pbr("sedum_green", "HAMP_GreenRoof_Sedum", (0.06, 0.16, 0.045, 1.0), (0.15, 0.28, 0.09, 1.0), 0.90, 2.2, 24.0, 0.40)
    botanical_pbr("sedum_olive", "HAMP_GreenRoof_MossOlive", (0.11, 0.19, 0.065, 1.0), (0.22, 0.29, 0.11, 1.0), 0.90, 2.5, 22.0, 0.38)
    botanical_pbr("sedum_sage", "HAMP_GreenRoof_SageGrass", (0.14, 0.22, 0.11, 1.0), (0.26, 0.33, 0.18, 1.0), 0.88, 2.8, 26.0, 0.36)
    botanical_pbr("sedum_russet", "HAMP_GreenRoof_RussetSedum", (0.15, 0.11, 0.055, 1.0), (0.25, 0.18, 0.085, 1.0), 0.90, 2.6, 24.0, 0.36)
    botanical_pbr("soil_bed", "HAMP_GreenRoof_Soil", (0.06, 0.045, 0.032, 1.0), (0.15, 0.105, 0.072, 1.0), 0.94, 4.5, 28.0, 0.48)
    quick_pbr("paver_tan", "HAMP_GreenRoof_Paver", (0.60, 0.57, 0.51, 1.0), 0.78, 0.0, 8.0, 0.08)
    # Woven warm charcoal-sage architectural lounge area rug (F2 Green Roof Study Lounge!)
    botanical_pbr("lounge_rug", "HAMP_Int_Lounge_AreaRug", (0.14, 0.16, 0.15, 1.0), (0.22, 0.25, 0.23, 1.0), 0.92, 6.0, 42.0, 0.22)

    # Upgraded INT-5: Linear Striated Architectural Carpet Tile (MSKTD Pages 1-3!)
    m, nt, bsdf, _ = new_mat("HAMP_Int_Carpet_Slate")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0.0, 0.0, -THETA)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
    wv.inputs["Scale"].default_value = 9.0; wv.inputs["Distortion"].default_value = 1.8; wv.inputs["Detail"].default_value = 4.0
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    brk_t = nt.nodes.new("ShaderNodeTexBrick"); brk_t.offset = 0.0
    brk_t.inputs["Scale"].default_value = 1.0; brk_t.inputs["Brick Width"].default_value = 0.60; brk_t.inputs["Row Height"].default_value = 0.60
    brk_t.inputs["Mortar Size"].default_value = 0.008
    brk_t.inputs["Color1"].default_value = (0.24, 0.27, 0.31, 1.0)
    brk_t.inputs["Color2"].default_value = (0.18, 0.21, 0.25, 1.0)
    brk_t.inputs["Mortar"].default_value = (0.12, 0.14, 0.17, 1.0)
    nt.links.new(mp.outputs["Vector"], brk_t.inputs["Vector"])
    mix_cp = nt.nodes.new("ShaderNodeMix"); mix_cp.data_type = 'RGBA'; mix_cp.blend_type = 'MULTIPLY'
    mix_cp.inputs["Factor"].default_value = 0.28
    nt.links.new(brk_t.outputs["Color"], mix_cp.inputs["A"])
    nt.links.new(wv.outputs["Color"], mix_cp.inputs["B"])
    nt.links.new(mix_cp.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90
    bmp_cp = nt.nodes.new("ShaderNodeBump"); bmp_cp.inputs["Strength"].default_value = 0.14; bmp_cp.inputs["Distance"].default_value = 0.006
    nt.links.new(wv.outputs["Fac"], bmp_cp.inputs["Height"])
    nt.links.new(bmp_cp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["carpet_gray"] = m

    # Upgraded INT-5: Troweled Structural Lab Epoxy / Concrete Floor w/ Control Joint Grid (Crane Lab 3 & Conner Lab 2)
    m, nt, bsdf, _ = new_mat("HAMP_Int_Lab_EpoxyFloor")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0.0, 0.0, -THETA)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ns_e = nt.nodes.new("ShaderNodeTexNoise"); ns_e.inputs["Scale"].default_value = 2.8; ns_e.inputs["Detail"].default_value = 6.0; ns_e.inputs["Roughness"].default_value = 0.65
    nt.links.new(mp.outputs["Vector"], ns_e.inputs["Vector"])
    brk_e = nt.nodes.new("ShaderNodeTexBrick"); brk_e.offset = 0.0
    brk_e.inputs["Scale"].default_value = 1.0; brk_e.inputs["Brick Width"].default_value = 3.2; brk_e.inputs["Row Height"].default_value = 3.2
    brk_e.inputs["Mortar Size"].default_value = 0.012
    brk_e.inputs["Color1"].default_value = (0.43, 0.45, 0.47, 1.0); brk_e.inputs["Color2"].default_value = (0.39, 0.41, 0.43, 1.0)
    brk_e.inputs["Mortar"].default_value = (0.24, 0.25, 0.27, 1.0)
    nt.links.new(mp.outputs["Vector"], brk_e.inputs["Vector"])
    mix_e = nt.nodes.new("ShaderNodeMix"); mix_e.data_type = 'RGBA'; mix_e.blend_type = 'MULTIPLY'
    mix_e.inputs["Factor"].default_value = 0.22
    nt.links.new(brk_e.outputs["Color"], mix_e.inputs["A"]); nt.links.new(ns_e.outputs["Color"], mix_e.inputs["B"])
    nt.links.new(mix_e.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.36
    bmp_e = nt.nodes.new("ShaderNodeBump"); bmp_e.inputs["Strength"].default_value = 0.08; bmp_e.inputs["Distance"].default_value = 0.005
    nt.links.new(brk_e.outputs["Fac"], bmp_e.inputs["Height"])
    nt.links.new(bmp_e.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["lab_epoxy"] = m

    # Upgraded INT-3: 2x4 ft Acoustic Ceiling Tile Grid (T-bar runners aligned strictly to -THETA!)
    m, nt, bsdf, _ = new_mat("HAMP_Int_Ceiling_ACT")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0.0, 0.0, -THETA)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    brk_c = nt.nodes.new("ShaderNodeTexBrick"); brk_c.offset = 0.0
    brk_c.inputs["Scale"].default_value = 1.0; brk_c.inputs["Brick Width"].default_value = 1.22; brk_c.inputs["Row Height"].default_value = 0.61
    brk_c.inputs["Mortar Size"].default_value = 0.022; brk_c.inputs["Mortar Smooth"].default_value = 0.05
    brk_c.inputs["Color1"].default_value = (0.87, 0.87, 0.85, 1.0); brk_c.inputs["Color2"].default_value = (0.84, 0.84, 0.82, 1.0)
    brk_c.inputs["Mortar"].default_value = (0.62, 0.63, 0.64, 1.0)
    nt.links.new(mp.outputs["Vector"], brk_c.inputs["Vector"])
    nt.links.new(brk_c.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    bmp_c = nt.nodes.new("ShaderNodeBump"); bmp_c.inputs["Strength"].default_value = 0.16; bmp_c.inputs["Distance"].default_value = 0.008
    nt.links.new(brk_c.outputs["Fac"], bmp_c.inputs["Height"])
    nt.links.new(bmp_c.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["ceiling_act"] = m

    # Upgraded INT-5: Realistic Vertical Warm Oak Wood Grain (Wood Commons walls/stair & Lab 1 cabinetry!)
    m, nt, bsdf, _ = new_mat("HAMP_Int_Oak_Warm")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0.0, 0.0, -THETA)
    mp.inputs["Scale"].default_value = (4.5, 4.5, 0.65)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    wv_o = nt.nodes.new("ShaderNodeTexWave"); wv_o.wave_type = 'RINGS'; wv_o.rings_direction = 'Z'
    wv_o.inputs["Scale"].default_value = 3.8; wv_o.inputs["Distortion"].default_value = 5.5; wv_o.inputs["Detail"].default_value = 5.0
    nt.links.new(mp.outputs["Vector"], wv_o.inputs["Vector"])
    cr_o = nt.nodes.new("ShaderNodeValToRGB")
    cr_o.color_ramp.elements[0].position = 0.22; cr_o.color_ramp.elements[0].color = (0.36, 0.22, 0.11, 1.0)
    cr_o.color_ramp.elements[1].position = 0.78; cr_o.color_ramp.elements[1].color = (0.56, 0.38, 0.21, 1.0)
    nt.links.new(wv_o.outputs["Fac"], cr_o.inputs["Fac"])
    nt.links.new(cr_o.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.42
    bmp_o = nt.nodes.new("ShaderNodeBump"); bmp_o.inputs["Strength"].default_value = 0.09; bmp_o.inputs["Distance"].default_value = 0.004
    nt.links.new(wv_o.outputs["Fac"], bmp_o.inputs["Height"])
    nt.links.new(bmp_o.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["oak_wood"] = m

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
    quick_emit("exit_red", "HAMP_Emit_ExitSign", (0.06, 0.88, 0.26, 1.0), 10.0)
    quick_emit("screen_glow", "HAMP_Emit_Screen", (0.72, 0.85, 0.98, 1.0), 2.8)

    img_pc = make_sign_image(
        "HAMP_CADScreen_Tex", 256, 160, (22, 34, 52),
        [
            ("AUTOCAD CIVIL 3D / SAP2000", 12, 1, (130, 210, 245), 'left'),
            ("BRIDGE TRUSS FEM ANALYSIS", 36, 1, (226, 192, 92), 'left'),
            ("MAX DEFLECTION: 1.42 MM", 68, 1, (140, 235, 165), 'left'),
            ("FACTOR OF SAFETY: 2.85", 94, 1, (230, 236, 242), 'left'),
            ("PURDUE ITAP LAB HAMP 3144", 130, 1, (165, 182, 204), 'center'),
        ],
        border_rgb=(64, 92, 128), accent_bar=(52, 55, (72, 156, 210))
    )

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
    sign_mat("sign_pc", "HAMP_Sign_PCWorkstation", img_pc, 0.18, 0.45)

    img_gr_sign = make_sign_image(
        "HAMP_GreenRoofSign_Tex", 512, 384, (24, 42, 34),
        [
            ("M. KATHERINE BANKS", 24, 2, (226, 190, 96), 'center'),
            ("GREEN ROOF LABORATORY", 56, 2, (242, 246, 240), 'center'),
            ("STORMWATER RETENTION: 68%", 116, 2, (162, 224, 152), 'left'),
            ("ROOF SURFACE COOLING: -18 C", 156, 2, (162, 224, 152), 'left'),
            ("EXTENSIVE SEDUM & PRAIRIE", 196, 2, (230, 236, 232), 'left'),
            ("LIVE FLUX & RUNOFF SENSORS", 236, 2, (230, 236, 232), 'left'),
            ("PURDUE LYLES SCHOOL OF CCE", 326, 2, (216, 180, 92), 'center'),
        ],
        border_rgb=(196, 162, 82), accent_bar=(88, 92, (124, 182, 108))
    )
    sign_mat("sign_greenroof", "HAMP_Sign_GreenRoofLab", img_gr_sign, 0.26, 0.22)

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
        z_cuts_l = sorted(set([z0 + 0.055, z1 - 0.055] + [z for (_, _, oz0, oz1) in lin_ops for z in (oz0, oz1) if z0 + 0.055 < z < z1 - 0.055]))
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

    # 4-sided smooth painted plaster window reveals (tightly covering inner brick jambs while strictly >= 8mm clear -> 0 coplanar!)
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

    # Outer frame (4 disjoint rails, inset 12mm clear of brick opening!)
    put_box(frame_mat, f0, f1, os0 + 0.012, os0 + 0.012 + ft, oz0 + 0.012, oz1 - 0.012)
    put_box(frame_mat, f0, f1, os1 - 0.012 - ft, os1 - 0.012, oz0 + 0.012, oz1 - 0.012)
    put_box(frame_mat, f0, f1, os0 + 0.012 + ft + 0.004, os1 - 0.012 - ft - 0.004, oz0 + 0.012, oz0 + 0.012 + ft)
    put_box(frame_mat, f0, f1, os0 + 0.012 + ft + 0.004, os1 - 0.012 - ft - 0.004, oz1 - 0.012 - ft, oz1 - 0.012)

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

    def add_belt_and_cornice(axis, outer_pos, inward_sign, s0, s1, z_cornice, belt_zs=(), door_gaps=()):
        """Limestone water table (cleanly broken around ground doors!), belt courses, and stepped cornice."""
        out_dir = -inward_sign
        def strip_seg(sa, sb, z0, z1, proj):
            if sb <= sa + 0.02:
                return
            pa = outer_pos + out_dir * 0.014
            pb = outer_pos + out_dir * (0.014 + proj)
            p0, p1 = min(pa, pb), max(pa, pb)
            if axis == 'u':
                mb.box("limestone", p0, p1, sa, sb, z0, z1)
            else:
                mb.box("limestone", sa, sb, p0, p1, z0, z1)
        def strip(z0, z1, proj, gaps=()):
            if not gaps:
                strip_seg(s0 - 0.02, s1 + 0.02, z0, z1, proj)
                return
            cur = s0 - 0.02
            for ga, gb in sorted(gaps):
                strip_seg(cur, ga - 0.02, z0, z1, proj)
                cur = max(cur, gb + 0.02)
            strip_seg(cur, s1 + 0.02, z0, z1, proj)
        # Ground water-table plinth broken cleanly around EVERY ground door opening (0 blocked glazing!)
        strip(0.010, 0.72, 0.06, gaps=door_gaps)
        strip(0.73, 0.86, 0.09, gaps=door_gaps)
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
    # Continuous limestone water table (lifted 10mm off z=0 -> 0 brick/limestone coplanar!), belt course, cornice & coping
    mb.box("limestone", u_port - 0.08, u_port - 0.008, v_p0 - 0.04, p_v0 - 0.38, 0.010, 0.95)
    mb.box("limestone", u_port - 0.08, u_port - 0.008, p_v1 + 0.38, v_p1 + 0.04, 0.010, 0.95)
    # Horizontal limestone water-table accent band on SE pier right under lettering (per H2!)
    mb.box("limestone", u_port - 0.07, u_port - 0.008, v_p0 - 0.04, p_v0 - 0.38, 2.78, 3.04)
    mb.box("limestone", u_port - 0.07, u_port - 0.008, p_v1 + 0.38, v_p1 + 0.04, 2.78, 3.04)
    # Continuous belt course across full pavilion above 5-bay portal
    mb.box("limestone", u_port - 0.11, u_port - 0.008, v_p0 - 0.06, v_p1 + 0.06, 11.95, 12.30)
    # Pavilion limestone cornice & parapet cap
    mb.box("limestone", u_port - 0.16, u_port - 0.008, v_p0 - 0.08, v_p1 + 0.08, 16.55, 16.82)
    mb.box("limestone", u_port - 0.30, u_port - 0.008, v_p0 - 0.12, v_p1 + 0.12, 16.83, 17.16)
    mb.box("limestone", u_port - 0.10, u_port + 0.46, v_p0 - 0.08, v_p1 + 0.08, 17.51, 17.66)

    # Iconic Pale Indiana Limestone 5-Bay Portal Frame (lifted 10mm off z=0 & 8mm clear of brick opening!)
    mb.box("limestone", u_port - 0.10, u_port + 0.38, p_v0 - 0.33, p_v0 - 0.02, 0.010, 11.54)
    mb.box("limestone", u_port - 0.10, u_port + 0.38, p_v1 + 0.02, p_v1 + 0.33, 0.010, 11.54)
    mb.box("limestone", u_port - 0.12, u_port + 0.38, p_v0 - 0.35, p_v1 + 0.35, 11.18, 11.54)
    # 4 vertical limestone mullions between the 5 bays
    for i in range(4):
        vm = p_v0 + (i + 1) * bay_w + i * bay_gap
        mb.box("limestone", u_port - 0.08, u_port + 0.36, vm + 0.008, vm + bay_gap - 0.008, 0.010, 11.17)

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
        # Warm Cream Indiana Limestone Scalloped Relief Medallion Spandrel Panel (z = 6.90 -> 8.85, per purdue_hamp_2024.jpg!)
        mb.box("spandrel_stone", u_port + 0.06, u_port + 0.34, bs0 + 0.01, bs1 - 0.01, 6.90, 8.85)
        # Carved scalloped vertical left & right decorative borders (7 sculpted flutes per side!)
        for sc_i in range(7):
            z_sc0 = 7.16 + sc_i * 0.21
            z_sc1 = z_sc0 + 0.16
            mb.box("limestone", u_port + 0.018, u_port + 0.056, bc - 0.56, bc - 0.43, z_sc0, z_sc1)
            mb.box("limestone", u_port + 0.018, u_port + 0.056, bc + 0.43, bc + 0.56, z_sc0, z_sc1)
        # Multi-step carved CE emblem relief frame & central emblem medallion
        mb.box("limestone", u_port + 0.022, u_port + 0.056, bc - 0.42, bc + 0.42, 7.22, 8.53)
        mb.box("spandrel_stone", u_port + 0.006, u_port + 0.020, bc - 0.32, bc + 0.32, 7.36, 8.39)
        mb.box("limestone", u_port - 0.014, u_port + 0.004, bc - 0.20, bc + 0.20, 7.56, 8.19)
        mb.box("limestone", u_port - 0.026, u_port - 0.016, bc - 0.09, bc + 0.09, 7.72, 8.03)
        # 3rd-floor window inside portal top (z = 8.92 -> 11.12)
        add_window_unit(mb, 'u', u_port, 1, bs0, bs1, 8.92, 11.12, frame_mat="alum_white", cols=2, rows=2, sill_stone=False, lintel_stone=False)

    # 6 Cylindrical White-Glass Architectural Wall Sconces on the 6 limestone portal piers/jambs (per H1/H2!)
    sconce_vs = [p_v0 - 0.17] + [p_v0 + (i + 1) * bay_w + (i + 0.5) * bay_gap for i in range(4)] + [p_v1 + 0.17]
    for sv in sconce_vs:
        mb.box("alum_bronze", u_port - 0.16, u_port - 0.11, sv - 0.06, sv + 0.06, 2.68, 2.74)
        mb.box("alum_bronze", u_port - 0.16, u_port - 0.11, sv - 0.06, sv + 0.06, 3.16, 3.22)
        mb.cyl_z("sconce_glow", u_port - 0.18, sv, 0.085, 2.75, 3.15, segs=12)

    # Wide Architectural Entry Steps, Landing (lifted 10mm off brick/limestone edges!), 4 Handrails & 2 Light Bollards
    mb.box("concrete", u_port - 2.35, u_port - 0.015, p_v0 - 0.90, p_v1 + 0.90, 0.004, z_land)
    for st in range(3):
        sz1 = z_land * (3 - st) / 3.0
        su0 = u_port - 2.35 - (st + 1) * 0.42
        su1 = u_port - 2.35 - st * 0.42
        mb.box("concrete", su0, su1, p_v0 - 0.90, p_v1 + 0.90, 0.004, sz1)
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
            mb.box("concrete", -27.80, -26.46, s0 - 0.60, s1 + 0.60, 0.006, 0.18)
        else:
            add_window_unit(mb, 'u', -26.42, 1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    add_belt_and_cornice('u', -26.42, 1, 2.25, 38.80, 16.00, belt_zs=(3.82, 11.82), door_gaps=((31.55, 33.85),))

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
    # Center glazed entry doors + 3-story curtainwall + limestone surround (lifted 10mm off z=0!)
    mb.box("limestone", 28.80, 29.21, 27.08, 27.34, 0.010, 11.42)
    mb.box("limestone", 28.80, 29.21, 31.56, 31.82, 0.010, 11.42)
    mb.box("limestone", 28.80, 29.22, 27.06, 31.84, 11.16, 11.44)
    add_door_pair(mb, 'u', 29.13, -1, 27.40, 31.50, 0.00, 2.26, 3.05, "alum_white")
    add_window_unit(mb, 'u', 29.13, -1, 27.40, 31.50, 3.12, 7.10, "alum_white", cols=3, rows=2, sill_stone=False, lintel_stone=False)
    add_window_unit(mb, 'u', 29.13, -1, 27.40, 31.50, 7.18, 11.10, "alum_white", cols=3, rows=2, sill_stone=False, lintel_stone=False)
    # Flanking windows + vertical limestone pier accent strips (per ce_history_back.jpg!)
    for (s0, s1, z0, z1) in ops_e_ne[1:]:
        add_window_unit(mb, 'u', 29.13, -1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    for pv in (21.15, 25.35, 33.55, 37.75):
        mb.box("limestone", 29.14, 29.21, pv - 0.11, pv + 0.11, 0.87, 15.96)
    add_belt_and_cornice('u', 29.13, -1, 20.10, 38.80, 16.40, belt_zs=(7.82, 11.82), door_gaps=((27.06, 31.84),))
    # Concrete steps & bollard plaza at NE entrance (tight & lifted 4mm off z=0)
    mb.box("concrete", 29.16, 30.80, 26.80, 32.10, 0.004, 0.22)
    for bv in (26.6, 28.0, 30.9, 32.3):
        mb.cyl_z("limestone", 31.15, bv, 0.14, 0.008, 0.92, segs=10)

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
    # Cross tracery bars inside oculus (strictly 20mm proud of spandrel_stone at 29.18)
    mb.box("limestone", 29.20, 29.25, vm_e - 0.72, vm_e + 0.72, oc_z - 0.07, oc_z + 0.07)
    mb.box("limestone", 29.20, 29.25, vm_e - 0.07, vm_e + 0.07, oc_z - 0.72, oc_z + 0.72)
    # Pitched terracotta standing-seam gable roof slopes over Zone E (u in [12.94, 29.25]) + 3D standing-seam ribs!
    mb.quad_3d("terracotta_roof", (12.94, 20.00, z_g0), (29.25, 20.00, z_g0), (29.25, vm_e, z_g1 + 0.08), (12.94, vm_e, z_g1 + 0.08))
    mb.quad_3d("terracotta_roof", (29.25, 38.90, z_g0), (12.94, 38.90, z_g0), (12.94, vm_e, z_g1 + 0.08), (29.25, vm_e, z_g1 + 0.08))
    for k in range(28):
        ru = 13.3 + k * (28.9 - 13.3) / 27.0
        mb.quad_3d("terracotta_seam", (ru - 0.025, 20.05, z_g0 + 0.04), (ru + 0.025, 20.05, z_g0 + 0.04),
                   (ru + 0.025, vm_e, z_g1 + 0.12), (ru - 0.025, vm_e, z_g1 + 0.12))
        mb.quad_3d("terracotta_seam", (ru + 0.025, 38.85, z_g0 + 0.04), (ru - 0.025, 38.85, z_g0 + 0.04),
                   (ru - 0.025, vm_e, z_g1 + 0.12), (ru + 0.025, vm_e, z_g1 + 0.12))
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
            mb.box("concrete", -28.00, -26.46, s0 - 0.80, s1 + 0.80, 0.006, 0.22)
        else:
            add_window_unit(mb, 'u', -26.44, 1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    # Vertical brick pilasters & horizontal limestone spandrel bands (matching aerial & H1 right wing!)
    for pv in (-51.4, -48.3, -45.3, -41.5, -34.0, -30.7, -27.7, -24.7, -21.6, -17.8):
        mb.box("brick", -26.58, -26.440, pv - 0.24, pv + 0.24, 0.87, 15.96)
    add_belt_and_cornice('u', -26.44, 1, -52.635, -16.07, 16.40, belt_zs=(3.78, 7.78, 11.78), door_gaps=((-38.50, -35.90),))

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
            mb.box("concrete", s0 - 0.80, s1 + 0.80, -54.10, -52.655, 0.006, 0.22)
        else:
            add_window_unit(mb, 'v', -52.635, 1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    for pu in (-25.0, -21.5, -18.1, -14.7, -11.3, -7.9, -4.5, -1.0, 3.6, 6.9, 10.3, 13.7, 17.1, 20.5, 24.0, 27.6):
        mb.box("brick", pu - 0.24, pu + 0.24, -52.78, -52.641, 0.87, 15.96)
    add_belt_and_cornice('v', -52.635, 1, -26.44, 29.11, 16.40, belt_zs=(3.78, 7.78, 11.78), door_gaps=((0.00, 2.60),))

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
    # Overhead sectional roll-up garage doors with PUNCHED vision-lite row (0 blocked glazing & 0 plaster coplanar!)
    for (du0, du1, dz0, dz1) in ((6.20, 9.80, 0.00, 3.60), (15.00, 18.80, 0.00, 4.40)):
        mb.box("steel_dark", du0 + 0.04, du1 - 0.04, -22.10, -21.96, 0.04, 1.60)
        mb.box("steel_dark", du0 + 0.04, du1 - 0.04, -22.10, -21.96, 2.14, dz1 - 0.036)
        mb.box("alum_bronze", du0 + 0.055, du0 + 0.135, -21.94, -21.74, 0.05, dz1 - 0.036)
        mb.box("alum_bronze", du1 - 0.135, du1 - 0.055, -21.94, -21.74, 0.05, dz1 - 0.036)
        mb.box("steel_dark", du0 - 0.04, du1 + 0.04, -21.72, -21.38, dz1 - 0.01, dz1 + 0.34)
        # Exterior & interior horizontal sectional panel ribs
        for rz in (0.45, 0.85, 1.25, 2.55, 2.95, 3.35, 3.80):
            if rz < dz1 - 0.15:
                mb.box("alum_bronze", du0 + 0.05, du1 - 0.05, -22.125, -22.105, rz, rz + 0.032)
                mb.box("alum_bronze", du0 + 0.05, du1 - 0.05, -21.955, -21.935, rz, rz + 0.032)
        # Clear punched vision-lite row (z = 1.61..2.13) with vertical mullions & unobstructed glass panes!
        n_panes = 4
        pw = (du1 - du0 - 0.36) / n_panes
        for pane in range(n_panes):
            pu0 = du0 + 0.12 + pane * (pw + 0.04)
            mb.box("glass", pu0 + 0.01, pu0 + pw - 0.01, -22.04, -22.02, 1.63, 2.11)
            if pane < n_panes - 1:
                mb.box("steel_dark", pu0 + pw, pu0 + pw + 0.04, -22.10, -21.96, 1.61, 2.13)
        mb.box("steel_dark", du0 + 0.04, du0 + 0.12, -22.10, -21.96, 1.61, 2.13)
        mb.box("steel_dark", du1 - 0.12, du1 - 0.04, -22.10, -21.96, 1.61, 2.13)
    for (s0, s1, z0, z1) in ops_g_se[2:]:
        add_window_unit(mb, 'v', -22.24, 1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    # Sealed continuous limestone parapet coping around Zone G (closing front-left corner watertight!)
    mb.box("limestone", 3.04, 24.22, -22.34, -21.78, 9.11, 9.28)

    # NE projecting High-Bay Crane Lab bay (v08->v09->v10->v11->v12, z = 0..9.10)
    # NW face (v08->v09: v = -0.34, u in [+24.14, +34.80])
    ops_g_nw = grid_openings([26.8, 29.8, 32.6], 1.90, [0, 1], 1.10, 3.05)
    add_wall_with_openings(mb, "brick", "plaster_wall", 'v', -0.34, T_EXT, 24.14, 34.80, 0.00, 9.10, ops_g_nw, inward_sign=-1)
    for (s0, s1, z0, z1) in ops_g_nw:
        add_window_unit(mb, 'v', -0.34, -1, s0, s1, z0, z1, "alum_white", cols=2, rows=2)
    # NE end face of High-Bay Crane Lab (v09->v10: u = +34.80, v in [-16.17, -0.34]) with tall service roll-up + clerestory glazing!
    ops_g_ne = [(-10.50, -6.10, 0.00, 4.60)] + grid_openings([-13.4, -3.2], 2.00, [0, 1], 1.00, 3.00) + [(-10.50, -6.10, 5.20, 7.20)]
    add_wall_with_openings(mb, "brick", "plaster_wall", 'u', 34.80, T_EXT, -16.17, -0.34, 0.00, 9.10, ops_g_ne, inward_sign=-1)
    # Detailed horizontal-ribbed overhead roll-up door + interior drum header on NE High-Bay wall (u = +34.80)
    mb.box("steel_dark", 34.48, 34.64, -10.46, -6.14, 0.04, 4.56)
    mb.box("steel_dark", 34.04, 34.36, -10.52, -6.08, 4.56, 4.94)  # interior overhead roll-up drum box
    mb.box("alum_bronze", 34.28, 34.44, -10.44, -10.34, 0.05, 4.54)
    mb.box("alum_bronze", 34.28, 34.44, -6.26, -6.16, 0.05, 4.54)
    for rz in (0.55, 1.10, 1.65, 2.20, 2.75, 3.30, 3.85, 4.30):
        mb.box("alum_bronze", 34.65, 34.68, -10.44, -6.16, rz, rz + 0.035)
        mb.box("alum_bronze", 34.44, 34.47, -10.44, -6.16, rz, rz + 0.035)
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
    # Small v06->v07->v08 jog connecting Zone F to Zone G (u=23.02..24.14, v=-0.34..+2.28), cleanly separated & capped!
    mb.box("brick", 23.03, 23.73, 1.88, 2.27, 0.00, 9.10)
    mb.box("brick", 23.74, 24.14, -0.34, 2.27, 0.00, 9.10)
    # Coping around NE Zone G parapet (sealed watertight at ALL corners, incl. far-right Zone F/G parapet jog!)
    mb.box("limestone", 24.16, 34.86, -0.40, 0.10, 9.11, 9.28)
    mb.box("limestone", 23.66, 24.15, -0.40, 2.27, 9.11, 9.28)
    mb.box("limestone", 23.04, 23.65, 1.82, 2.27, 9.11, 9.28)
    mb.box("limestone", 34.34, 34.86, -16.24, -0.41, 9.11, 9.28)
    mb.box("limestone", 24.22, 34.33, -16.24, -15.72, 9.11, 9.28)
    mb.box("limestone", 23.70, 24.22, -21.77, -15.72, 9.11, 9.28)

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
    # Build faceted curved curtainwall mullions, transoms, glass, and flush curved roof fascia (trimmed flush at z=8.18 so ZERO white fin pokes above parapet!)
    for k in range(n_arc):
        u0a, v0a = arc_pts[k]
        u1a, v1a = arc_pts[k + 1]
        mb.cyl_z("alum_bronze", u0a, v0a, 0.065, 0.01, 8.18, segs=8)
        for zg0, zg1 in ((0.18, 3.45), (4.25, 7.55)):
            mb.quad_3d("glass", (u0a, v0a, zg0), (u1a, v1a, zg0), (u1a, v1a, zg1), (u0a, v0a, zg1))
        for zb0, zb1, mkey in ((0.01, 0.16, "limestone"), (3.48, 4.22, "alum_bronze"), (7.58, 8.18, "limestone")):
            mb.quad_3d(mkey, (u0a, v0a, zb0), (u1a, v1a, zb0), (u1a, v1a, zb1), (u0a, v0a, zb1))
    mb.cyl_z("alum_bronze", arc_pts[-1][0], arc_pts[-1][1], 0.065, 0.01, 8.18, segs=8)
    # Curved vestibule floor slab & green roof soffit extension (inset 0.08m inside curved arc -> 0 limestone/terrazzo/concrete coplanar!)
    arc_inner = [(u, v + 0.08) for (u, v) in arc_pts]
    arc_poly = [(-4.95, -15.84)] + arc_inner + [(3.02, -15.84)]
    mb.prism_uv("terrazzo", arc_poly, 0.015, 0.048)
    mb.prism_uv("concrete_struct", arc_poly, 7.68, 7.98)

    # =====================================================================
    # 8. TERRACOTTA STANDING-SEAM MANSARD ROOFS (WITH REAL 3D STANDING SEAMS ON ALL 4 SIDES!),
    #    RECESSED HVAC WELLS, CONTINUOUS L-SHAPED SE DUCTWORK, CUPOLA, PENTHOUSE & GREEN ROOF
    # =====================================================================
    def add_slope_seams(p0, p1, q0, q1, z0, z1, spacing=0.65):
        """3D standing-seam metal ribs running straight up any trapezoidal mansard slope (0.07m proud -> 0 coplanar!)."""
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n = max(3, int(L / spacing))
        dx, dy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
        w = 0.024
        for k in range(1, n):
            t = k / n
            bu = p0[0] + t * (p1[0] - p0[0]); bv = p0[1] + t * (p1[1] - p0[1])
            tu = q0[0] + t * (q1[0] - q0[0]); tv = q0[1] + t * (q1[1] - q0[1])
            mb.quad_3d("terracotta_seam",
                       (bu - dx * w, bv - dy * w, z0 + 0.075), (bu + dx * w, bv + dy * w, z0 + 0.075),
                       (tu + dx * w, tv + dy * w, z1 + 0.075), (tu - dx * w, tv - dy * w, z1 + 0.075))

    def build_mansard_rect(u0, u1, v0, v1, z_base, z_top, skirt=3.10):
        outer = [(u0 - 0.12, v0 - 0.12), (u1 + 0.12, v0 - 0.12), (u1 + 0.12, v1 + 0.12), (u0 - 0.12, v1 + 0.12)]
        inner = [(u0 + skirt, v0 + skirt), (u1 - skirt, v0 + skirt), (u1 - skirt, v1 - skirt), (u0 + skirt, v1 - skirt)]
        mb.sloped_frustum_uv("terracotta_roof", outer, inner, z_base, z_top)
        for i in range(4):
            j = (i + 1) % 4
            add_slope_seams(outer[i], outer[j], inner[i], inner[j], z_base, z_top, 0.65)
        mb.box("roof_gray", u0 + skirt + 0.05, u1 - skirt - 0.05, v0 + skirt + 0.05, v1 - skirt - 0.05, z_base + 0.12, z_base + 0.35)
        t_cap = 0.28
        mb.box("alum_bronze", u0 + skirt - t_cap, u1 - skirt + t_cap, v0 + skirt - t_cap, v0 + skirt + 0.04, z_top - 0.06, z_top + 0.14)
        mb.box("alum_bronze", u0 + skirt - t_cap, u1 - skirt + t_cap, v1 - skirt - 0.04, v1 - skirt + t_cap, z_top - 0.06, z_top + 0.14)
        mb.box("alum_bronze", u0 + skirt - t_cap, u0 + skirt + 0.04, v0 + skirt + 0.05, v1 - skirt - 0.05, z_top - 0.06, z_top + 0.14)
        mb.box("alum_bronze", u1 - skirt - 0.04, u1 - skirt + t_cap, v0 + skirt + 0.05, v1 - skirt - 0.05, z_top - 0.06, z_top + 0.14)

    # Zone A mansard roof (z = 12.60 -> 15.80)
    build_mansard_rect(-14.40, 12.94, 38.80, 57.50, 12.60, 15.80, skirt=3.00)
    # Zone B mansard roof (z = 16.00 -> 19.20)
    build_mansard_rect(-26.42, -14.40, 2.25, 38.80, 16.00, 19.20, skirt=2.90)
    # Zone C-back recessed flat roof (EXT-4: inset cleanly inside brick parapets + rooftop equipment curbs matching aerial ortho!)
    mb.box("roof_gray", -27.20, -5.50, -15.62, 1.80, 16.12, 16.44)
    mb.box("limestone", -27.22, -5.48, -15.98, -15.66, 16.46, 16.92)  # SE parapet wall cap
    mb.box("limestone", -27.22, -5.48, 1.84, 2.18, 16.46, 16.92)      # NW parapet wall cap
    mb.box("steel_galv", -16.2, -10.8, -10.5, -5.2, 16.46, 17.55)     # atrium skylight/HVAC equipment curb
    mb.box("steel_galv", -22.0, -18.5, -13.5, -11.0, 16.46, 17.30)    # exhaust curb

    # Zone D — Continuous L-Shaped Terracotta Standing-Seam Mansard Roof + Continuous L-Shaped Silver HVAC Ducts!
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
    for i in range(len(l_outer)):
        j = (i + 1) % len(l_outer)
        add_slope_seams(l_outer[i], l_outer[j], l_inner[i], l_inner[j], 16.40, 19.80, 0.70)
    # Recessed light-gray flat roof well (strictly non-overlapping & inset from parapet!)
    mb.box("roof_gray", -26.44 + sk + 0.04, -5.05 - sk - 0.04, -52.64 + sk + 0.04, -16.07 - sk - 0.04, 16.46, 16.72)
    mb.box("roof_gray", -5.05 - sk + 0.02, 29.11 - sk - 0.04, -52.64 + sk + 0.04, -33.88 - sk - 0.04, 16.46, 16.72)
    for i in range(len(l_inner)):
        p0, p1 = l_inner[i], l_inner[(i + 1) % len(l_inner)]
        mb.quad_3d("limestone", (p0[0], p0[1], 16.74), (p1[0], p1[1], 16.74), (p1[0], p1[1], 19.82), (p0[0], p0[1], 19.82))
    # EXT-4: Single Continuous L-Shaped Silver Galvanized HVAC Duct Trunk w/ 45-deg Mitered Corner Elbow (matching indianamap_current_ortho.png!)
    duct_poly = [
        (-18.4, -20.5), (-16.0, -20.5), (-16.0, -44.2), (-14.2, -46.0),
        (23.5, -46.0), (23.5, -43.6), (-13.2, -43.6), (-18.4, -38.4),
    ]
    # Clean continuous L-trunk with mitered 45-deg bend around southern corner
    duct_outer = [
        (-18.2, -20.5), (-15.8, -20.5), (-15.8, -43.8), (22.8, -43.8),
        (22.8, -46.2), (-16.8, -46.2), (-18.2, -44.8)
    ]
    mb.prism_uv("steel_galv", duct_outer, 17.08, 18.78)
    # Dark steel pipe sleepers supporting the duct trunk above the gray roof deck
    for sv in (-24.0, -30.0, -36.0, -42.0):
        mb.box("steel_dark", -18.4, -15.6, sv - 0.14, sv + 0.14, 16.74, 17.06)
    for su in (-10.0, -2.0, 6.0, 14.0, 20.0):
        mb.box("steel_dark", su - 0.14, su + 0.14, -46.4, -43.6, 16.74, 17.06)
    # Rooftop AHU boxes & exhaust fans connected to the L-duct
    mb.box("steel_galv", -22.2, -18.6, -32.0, -24.5, 16.74, 19.10)
    mb.box("steel_galv", 17.5, 23.8, -42.6, -38.4, 16.74, 18.95)
    for eu, ev in ((-10.2, -28.0), (-10.2, -35.0), (2.0, -39.5), (9.5, -39.5)):
        mb.cyl_z("steel_galv", eu, ev, 0.72, 16.74, 18.30, segs=12)

    # Zone F — Central Core Dark EPDM Flat Roof (inset 0.44 m inside exterior brick walls -> 0 brick/roof_dark coplanar!)
    mb.box("roof_dark", -13.94, 22.56, 2.72, 38.34, 15.96, 16.24)
    # Prominent Octagonal/Hipped Terracotta Cupola Lantern Pavilion right behind v34
    cup_u0, cup_u1 = -13.60, -4.40
    cup_v0, cup_v1 = 27.80, 37.00
    cup_uc, cup_vc = 0.5 * (cup_u0 + cup_u1), 0.5 * (cup_v0 + cup_v1)
    mb.box("brick", cup_u0, cup_u1, cup_v0, cup_v1, 16.26, 17.65)
    mb.box("limestone", cup_u0 - 0.14, cup_u1 + 0.14, cup_v0 - 0.14, cup_v1 + 0.14, 17.66, 17.95)
    c_off = 1.65
    oct_base = [
        (cup_u0 + c_off, cup_v0 - 0.18), (cup_u1 - c_off, cup_v0 - 0.18),
        (cup_u1 + 0.18, cup_v0 + c_off), (cup_u1 + 0.18, cup_v1 - c_off),
        (cup_u1 - c_off, cup_v1 + 0.18), (cup_u0 + c_off, cup_v1 + 0.18),
        (cup_u0 - 0.18, cup_v1 - c_off), (cup_u0 - 0.18, cup_v0 + c_off),
    ]
    mb.pyramid_uv("terracotta_roof", oct_base, (cup_uc, cup_vc), 17.95, 20.35)
    # Cupola standing-seam hip ribs
    for (ou, ov) in oct_base:
        mb.quad_3d("terracotta_seam", (ou - 0.03, ov - 0.03, 17.98), (ou + 0.03, ov + 0.03, 17.98),
                   (cup_uc + 0.02, cup_vc + 0.02, 20.38), (cup_uc - 0.02, cup_vc - 0.02, 20.38))
    mb.cyl_z("alum_bronze", cup_uc, cup_vc, 0.24, 20.20, 20.65, segs=12)

    # L-Shaped Concrete Mechanical Penthouse on Central Dark Roof (lifted 8mm above EPDM!)
    mb.box("concrete", 3.50, 14.50, 14.00, 19.50, 16.26, 19.45)
    mb.box("concrete", 9.00, 14.50, 19.52, 25.80, 16.26, 19.45)
    mb.box("roof_gray", 3.40, 14.60, 13.90, 19.60, 19.46, 19.62)
    mb.box("roof_gray", 8.90, 14.60, 19.62, 25.90, 19.46, 19.62)
    for su in (-11.0, -9.2, -7.4, -5.6, -3.8):
        for sv in (19.5, 21.8, 24.1):
            mb.cyl_z("steel_galv", su, sv, 0.26, 16.26, 18.65, segs=10)
    mb.box("steel_galv", -10.5, -3.5, 8.0, 13.0, 16.26, 18.10)
    mb.box("steel_galv", 15.8, 20.5, 6.5, 11.8, 16.26, 18.25)

    # =====================================================================
    # 9. M. KATHERINE BANKS GREEN ROOF LABORATORY (Zone G Roof at z = 8.00 m!)
    #    Inset 0.44m inside exterior brick walls -> 0 brick/concrete_struct coplanar!
    # =====================================================================
    mb.box("concrete_struct", -4.60, 23.68, -15.48, 1.84, 7.66, 8.00)
    mb.box("concrete_struct", 3.56, 23.68, -21.78, -15.50, 7.66, 8.00)
    mb.box("concrete_struct", 23.70, 34.34, -15.72, -0.78, 7.66, 8.00)
    # Concrete patio paver walkways (strictly non-overlapping & clear of bed curbs!)
    mb.box("paver_tan", 1.50, 11.50, -3.48, 1.80, 8.012, 8.08)
    mb.box("paver_tan", 4.40, 6.90, -9.16, -3.52, 8.012, 8.08)
    mb.box("paver_tan", 4.40, 6.90, -19.50, -11.52, 8.012, 8.08)
    mb.box("paver_tan", -3.20, 22.78, -11.48, -9.20, 8.012, 8.08)
    mb.box("paver_tan", 22.82, 32.80, -9.50, -7.20, 8.012, 8.08)
    # Planted Sedum & Organic Native Grass Research Beds (EXT-3: varied organic multi-species vegetation!)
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
    # EXT-R04-1: Dense Low-Profile Organic Sedum & Prairie-Grass Groundcover Mats over Dark Humus Soil Beds!
    def add_sedum_cushion(mkey, uc, vc, z0, rad_u, rad_v, ht, rot_ang):
        """Smooth-shaded low-profile organic rounded sedum/moss cushion mound (zero sharp cones!)."""
        bm_c = mb._bm(mkey)
        segs = 8
        ca, sa = math.cos(rot_ang), math.sin(rot_ang)
        def pt(ru, rv, z):
            return bm_c.verts.new(to_world(uc + ru * ca - rv * sa, vc + ru * sa + rv * ca, z))
        r_bot, r_mid, r_top = [], [], []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            wob = 0.88 + 0.22 * math.sin(k * 2.7 + rot_ang * 3.1)
            ux, vy = math.cos(a) * rad_u * wob, math.sin(a) * rad_v * wob
            r_bot.append(pt(ux, vy, z0))
            r_mid.append(pt(ux * 0.72, vy * 0.72, z0 + ht * 0.68))
            r_top.append(pt(ux * 0.28, vy * 0.28, z0 + ht))
        for k in range(segs):
            kn = (k + 1) % segs
            f1 = bm_c.faces.new([r_bot[k], r_bot[kn], r_mid[kn], r_mid[k]]); f1.smooth = True
            f2 = bm_c.faces.new([r_mid[k], r_mid[kn], r_top[kn], r_top[k]]); f2.smooth = True
        ft = bm_c.faces.new(r_top); ft.smooth = True

    def add_prairie_tuft(mkey, uc, vc, z0, ht, spread, seed):
        """Slender arching multi-blade prairie-grass / sedum foliage rosette cluster."""
        n_blades = 5
        for k in range(n_blades):
            ang = seed * 3.7 + k * 2.399963
            ca, sa = math.cos(ang), math.sin(ang)
            tx, ty = -sa, ca
            bh = ht * (0.78 + 0.32 * abs(math.sin(seed * 7.1 + k * 1.9)))
            bs = spread * (0.75 + 0.35 * abs(math.cos(seed * 5.3 + k * 2.3)))
            bw = 0.024
            p0 = (uc - tx * bw, vc - ty * bw, z0)
            p1 = (uc + tx * bw, vc + ty * bw, z0)
            pm1 = (uc + ca * bs * 0.45 + tx * bw * 0.7, vc + sa * bs * 0.45 + ty * bw * 0.7, z0 + bh * 0.72)
            pm0 = (uc + ca * bs * 0.45 - tx * bw * 0.7, vc + sa * bs * 0.45 - ty * bw * 0.7, z0 + bh * 0.72)
            ptip = (uc + ca * bs, vc + sa * bs, z0 + bh * 0.88)
            mb.quad_3d(mkey, p0, p1, pm1, pm0)
            mb.quad_3d(mkey, pm0, pm1, ptip, (ptip[0] + tx * 0.004, ptip[1] + ty * 0.004, ptip[2] - 0.004))

    plant_palette = ("sedum_green", "sedum_olive", "sedum_sage", "sedum_russet")
    for bi, (bu0, bu1, bv0, bv1, smat) in enumerate(green_beds):
        mb.box("alum_bronze", bu0, bu1, bv0, bv1, 8.020, 8.30)
        mb.box("soil_bed", bu0 + 0.08, bu1 - 0.08, bv0 + 0.08, bv1 - 0.08, 8.305, 8.37)
        # 1) Undulating organic living sedum groundcover carpet (inset inside dark mulch rim, smooth-shaded, z >= 8.378 -> 0 soil coplanar!)
        mu0, mu1 = bu0 + 0.16, bu1 - 0.16
        mv0, mv1 = bv0 + 0.16, bv1 - 0.16
        nu = max(6, int((mu1 - mu0) / 0.55))
        nv = max(5, int((mv1 - mv0) / 0.55))
        bm_mat = mb._bm(smat)
        grid_v = []
        for iu in range(nu + 1):
            fu = iu / nu
            uu = mu0 + fu * (mu1 - mu0)
            edge_u = min(fu, 1.0 - fu) * 4.5
            row_v = []
            for iv in range(nv + 1):
                fv = iv / nv
                vv = mv0 + fv * (mv1 - mv0)
                edge_v = min(fv, 1.0 - fv) * 4.5
                taper = min(1.0, edge_u, edge_v)
                undul = 0.032 * math.sin(uu * 1.15 + bi * 1.7) * math.cos(vv * 1.05 - bi * 0.9) + 0.018 * math.sin((uu + vv) * 2.1 + bi)
                zz = 8.378 + taper * (0.068 + undul)
                row_v.append(bm_mat.verts.new(to_world(uu, vv, zz)))
            grid_v.append(row_v)
        for iu in range(nu):
            for iv in range(nv):
                f = bm_mat.faces.new([grid_v[iu][iv], grid_v[iu + 1][iv], grid_v[iu + 1][iv + 1], grid_v[iu][iv + 1]])
                f.smooth = True
        # 2) Dense non-grid organic sedum cushion mounds in natural flowing multi-species botanical drifts (Halton-like hash scatter -> ZERO rows!)
        area_bed = (mu1 - mu0) * (mv1 - mv0)
        n_mounds = max(24, int(area_bed * 2.4))
        for mi in range(n_mounds):
            # Deterministic low-discrepancy R2 quasi-random sequence (completely eliminates grid/row alignment!)
            fx = ((mi + 1 + bi * 137) * 0.7548776662466927) % 1.0
            fy = ((mi + 1 + bi * 137) * 0.5698402909980532) % 1.0
            s1 = math.sin((bi * 41 + mi * 17.31) * 1.618)
            s2 = math.cos((bi * 29 + mi * 23.17) * 2.17)
            pu = mu0 + 0.26 + fx * max(0.2, (mu1 - mu0 - 0.52))
            pv = mv0 + 0.26 + fy * max(0.2, (mv1 - mv0 - 0.52))
            # Flowing organic drift wave blends moss green, olive, sage & subtle russet accents naturally
            drift = math.sin(pu * 0.38 + pv * 0.22 + bi * 1.3) + math.cos(pv * 0.44 - pu * 0.18 - bi * 0.8) + 0.30 * s1
            if drift < -0.35:
                pm = "sedum_green"
            elif drift < 0.45:
                pm = "sedum_olive"
            elif drift < 1.15:
                pm = "sedum_sage"
            else:
                pm = "sedum_russet"
            rad_u = 0.28 + 0.18 * abs(s1)
            rad_v = 0.24 + 0.16 * abs(s2)
            # Clamp radii softly near bed edges so cushions stay neatly inside the bronze edging tray
            max_ru = max(0.14, min(pu - mu0, mu1 - pu) * 0.92)
            max_rv = max(0.14, min(pv - mv0, mv1 - pv) * 0.92)
            rad_u = min(rad_u, max_ru)
            rad_v = min(rad_v, max_rv)
            ht = 0.065 + 0.070 * abs(math.sin(s1 * 3.1 + s2 * 2.3))
            add_sedum_cushion(pm, pu, pv, 8.382, rad_u, rad_v, ht, s1 * 3.14)
            # 3) Delicate arching multi-blade prairie grass tufts scattered organically in natural drifts
            if mi % 3 == 0 and s2 > -0.25:
                tmat = plant_palette[(bi + mi) % 4]
                add_prairie_tuft(tmat, pu + 0.06 * s2, pv - 0.06 * s1, 8.395, 0.15 + 0.09 * abs(s1), 0.15 + 0.08 * abs(s2), bi * 11 + mi)

    # Outdoor Patio Study Benches & Tables on Banks Green Roof Terrace
    for (tu, tv) in ((2.8, -1.2), (9.2, -1.2), (10.2, -10.3), (18.5, -10.3)):
        mb.box("oak_wood", tu - 0.85, tu + 0.85, tv - 0.45, tv + 0.45, 8.78, 8.84)
        mb.box("steel_dark", tu - 0.65, tu - 0.55, tv - 0.35, tv + 0.35, 8.09, 8.77)
        mb.box("steel_dark", tu + 0.55, tu + 0.65, tv - 0.35, tv + 0.35, 8.09, 8.77)
        for dbv in (-0.82, 0.82):
            mb.box("oak_wood", tu - 0.80, tu + 0.80, tv + dbv - 0.18, tv + dbv + 0.18, 8.50, 8.55)
            mb.box("steel_dark", tu - 0.60, tu - 0.52, tv + dbv - 0.12, tv + dbv + 0.12, 8.09, 8.49)
            mb.box("steel_dark", tu + 0.52, tu + 0.60, tv + dbv - 0.12, tv + dbv + 0.12, 8.09, 8.49)

    # Weather Station & Energy Flux Monitoring Mast + Central Rooftop AHU Enclosure
    mb.cyl_z("stainless", 27.5, -4.0, 0.05, 8.08, 11.40, segs=8)
    mb.box("alum_white", 27.2, 27.8, -4.08, -3.92, 10.60, 10.72)
    mb.cyl_z("alum_white", 27.22, -4.0, 0.10, 10.72, 11.02, segs=8)
    mb.box("steel_dark", 27.55, 28.05, -4.25, -3.75, 9.65, 9.72)
    mb.box("concrete", 9.80, 16.00, -16.00, -12.00, 8.012, 10.60)
    mb.box("steel_galv", 11.00, 15.00, -15.40, -12.60, 10.61, 11.45)

    # Continuous Perimeter Safety Guardrail (vertical posts + double stainless rails around ENTIRE Green Roof!)
    rail_segs = [
        ((3.30, -22.02), (23.95, -22.02)),
        ((23.95, -22.02), (23.95, -15.98)),
        ((23.95, -15.98), (34.58, -15.98)),
        ((34.58, -15.98), (34.58, -0.15)),
        ((34.58, -0.15), (23.90, -0.15)),
        ((23.90, -0.15), (23.90, 2.05)),
        ((23.90, 2.05), (23.08, 2.05)),
        ((-4.50, -15.80), (3.30, -15.80)),
        ((3.30, -15.80), (3.30, -22.02)),
    ]
    for (p0, p1) in rail_segs:
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        n_posts = max(2, int(L / 2.2))
        for k in range(n_posts + 1):
            t = k / n_posts
            pu = p0[0] + t * (p1[0] - p0[0]); pv = p0[1] + t * (p1[1] - p0[1])
            mb.cyl_z("stainless", pu, pv, 0.022, 9.285, 10.12, segs=6)
        for rz in (9.68, 10.10):
            dx, dy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
            nx, ny = -dy * 0.022, dx * 0.022
            mb.quad_3d("stainless", (p0[0] - nx, p0[1] - ny, rz), (p1[0] - nx, p1[1] - ny, rz),
                       (p1[0] + nx, p1[1] + ny, rz + 0.04), (p0[0] + nx, p0[1] + ny, rz + 0.04))

    # Terraced NW Entry Step Strip along v34-v35 (tight & lifted 4mm off z=0!)
    mb.box("concrete", -15.90, -14.44, 41.00, 54.00, 0.004, 0.16)
    mb.box("limestone", -15.40, -14.44, 41.00, 54.00, 0.168, 0.34)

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

    # Helper: architectural interior partition wall with framed vision-lite oak doors (single or double-leaf!) & dark rubber baseboards
    def int_wall(axis, pos, s0, s1, z0, z1, doors=(), mat="plaster_wall", glass_top=False):
        t = T_INT
        zb = z0 + (0.048 if z0 < 0.1 else 0.008)
        zt = z1 - 0.008
        # Trim wall endpoints by 0.115m to guarantee 0 T-junction coplanar overlaps with perpendicular walls & baseboards!
        sa_w, sb_w = s0 + 0.115, s1 - 0.115
        if sb_w <= sa_w + 0.05:
            return
        ops = [(d0, d1, zb, min(zt - 0.15, zb + 2.24)) for (d0, d1) in doors]
        add_wall_with_openings(mb, mat, None, axis, pos - 0.5 * t, t, sa_w, sb_w, zb, zt, ops,
                               inward_sign=1, add_lining=False, add_reveals=False)
        # Dark charcoal rubber cove baseboards (0.10m tall, strictly disjoint 6mm off wall & 4mm above floor!)
        bb_segs = []
        cur = sa_w + 0.02
        for (d0, d1) in sorted(doors):
            if d0 - 0.02 > cur + 0.08:
                bb_segs.append((cur, d0 - 0.02))
            cur = max(cur, d1 + 0.02)
        if sb_w - 0.02 > cur + 0.08:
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
            if dw > 2.25:
                # Wide open portal archway (trimmed in walnut casing)
                if axis == 'u':
                    mb.box("walnut_wood", pos - 0.088, pos + 0.088, da, da + 0.045, zb + 0.006, zb + 2.23)
                    mb.box("walnut_wood", pos - 0.088, pos + 0.088, db - 0.045, db, zb + 0.006, zb + 2.23)
                    mb.box("walnut_wood", pos - 0.088, pos + 0.088, da + 0.05, db - 0.05, zb + 2.18, zb + 2.23)
                else:
                    mb.box("walnut_wood", da, da + 0.045, pos - 0.088, pos + 0.088, zb + 0.006, zb + 2.23)
                    mb.box("walnut_wood", db - 0.045, db, pos - 0.088, pos + 0.088, zb + 0.006, zb + 2.23)
                    mb.box("walnut_wood", da + 0.05, db - 0.05, pos - 0.088, pos + 0.088, zb + 2.18, zb + 2.23)
            else:
                # Framed architectural oak door (automatically split into double leaves when dw > 1.25m!)
                # with recessed bronze vision-lite glass, stainless kickplate & lever hardware!
                if axis == 'u':
                    mb.box("alum_bronze", pos - 0.088, pos + 0.088, da, da + 0.038, zb + 0.006, zb + 2.23)
                    mb.box("alum_bronze", pos - 0.088, pos + 0.088, db - 0.038, db, zb + 0.006, zb + 2.23)
                    mb.box("alum_bronze", pos - 0.088, pos + 0.088, da + 0.042, db - 0.042, zb + 2.18, zb + 2.23)
                else:
                    mb.box("alum_bronze", da, da + 0.038, pos - 0.088, pos + 0.088, zb + 0.006, zb + 2.23)
                    mb.box("alum_bronze", db - 0.038, db, pos - 0.088, pos + 0.088, zb + 0.006, zb + 2.23)
                    mb.box("alum_bronze", da + 0.042, db - 0.042, pos - 0.088, pos + 0.088, zb + 2.18, zb + 2.23)
                leaves = ((da + 0.048, 0.5 * (da + db) - 0.010), (0.5 * (da + db) + 0.010, db - 0.048)) if dw > 1.25 else ((da + 0.048, db - 0.048),)
                for (la, lb) in leaves:
                    lm = 0.5 * (la + lb)
                    if axis == 'u':
                        mb.box("oak_wood", pos - 0.024, pos + 0.024, la, lb, zb + 0.018, zb + 1.18)
                        mb.box("oak_wood", pos - 0.024, pos + 0.024, la, lb, zb + 1.98, zb + 2.17)
                        mb.box("oak_wood", pos - 0.024, pos + 0.024, la, lm - 0.09, zb + 1.185, zb + 1.975)
                        mb.box("oak_wood", pos - 0.024, pos + 0.024, lm + 0.09, lb, zb + 1.185, zb + 1.975)
                        mb.box("alum_bronze", pos - 0.031, pos + 0.031, lm - 0.088, lm + 0.088, zb + 1.185, zb + 1.22)
                        mb.box("alum_bronze", pos - 0.031, pos + 0.031, lm - 0.088, lm + 0.088, zb + 1.94, zb + 1.975)
                        mb.box("glass", pos - 0.006, pos + 0.006, lm - 0.082, lm + 0.082, zb + 1.225, zb + 1.935)
                        mb.box("stainless", pos - 0.036, pos - 0.030, la + 0.02, lb - 0.02, zb + 0.025, zb + 0.28)
                        mb.box("stainless", pos + 0.030, pos + 0.036, la + 0.02, lb - 0.02, zb + 0.025, zb + 0.28)
                        mb.box("stainless", pos - 0.064, pos + 0.064, lb - 0.14, lb - 0.06, zb + 0.96, zb + 1.01)
                    else:
                        mb.box("oak_wood", la, lb, pos - 0.024, pos + 0.024, zb + 0.018, zb + 1.18)
                        mb.box("oak_wood", la, lb, pos - 0.024, pos + 0.024, zb + 1.98, zb + 2.17)
                        mb.box("oak_wood", la, lm - 0.09, pos - 0.024, pos + 0.024, zb + 1.185, zb + 1.975)
                        mb.box("oak_wood", lm + 0.09, lb, pos - 0.024, pos + 0.024, zb + 1.185, zb + 1.975)
                        mb.box("alum_bronze", lm - 0.088, lm + 0.088, pos - 0.031, pos + 0.031, zb + 1.185, zb + 1.22)
                        mb.box("alum_bronze", lm - 0.088, lm + 0.088, pos - 0.031, pos + 0.031, zb + 1.94, zb + 1.975)
                        mb.box("glass", lm - 0.082, lm + 0.082, pos - 0.006, pos + 0.006, zb + 1.225, zb + 1.935)
                        mb.box("stainless", la + 0.02, lb - 0.02, pos - 0.036, pos - 0.030, zb + 0.025, zb + 0.28)
                        mb.box("stainless", la + 0.02, lb - 0.02, pos + 0.030, pos + 0.036, zb + 0.025, zb + 0.28)
                        mb.box("stainless", lb - 0.14, lb - 0.06, pos - 0.064, pos + 0.064, zb + 0.96, zb + 1.01)

    # Helper: smooth 32-seg sculpted open-front curved green Swanlund designer armchair (smooth normals!)
    def add_tub_armchair(uc, vc, z0, face_ang=0.0):
        zb0 = z0 + 0.008
        mb.cyl_z("chair_green", uc, vc, 0.39, zb0 + 0.16, zb0 + 0.43, segs=32)
        bm = mb._bm("chair_green")
        n_arc = 32
        a_start = face_ang + math.radians(58.0)
        a_end = face_ang + math.radians(302.0)
        r_in, r_out = 0.27, 0.43
        zb = zb0 + 0.432
        def z_top(idx):
            t_mid = abs(idx / n_arc - 0.5) * 2.0
            return zb0 + 0.80 - 0.20 * (t_mid ** 2)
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
            for fverts in ([ring_ob[k], ring_ob[k + 1], ring_ot[k + 1], ring_ot[k]],
                           [ring_ib[k + 1], ring_ib[k], ring_it[k], ring_it[k + 1]],
                           [ring_it[k], ring_ot[k], ring_ot[k + 1], ring_it[k + 1]],
                           [ring_ob[k], ring_ib[k], ring_ib[k + 1], ring_ob[k + 1]]):
                f = bm.faces.new(fverts)
                f.smooth = True
        bm.faces.new([ring_ib[0], ring_ob[0], ring_ot[0], ring_it[0]])
        bm.faces.new([ring_ob[-1], ring_ib[-1], ring_it[-1], ring_ot[-1]])
        for ang in (0.6, 2.2, 3.8, 5.4):
            mb.cyl_z("oak_wood", uc + 0.27 * math.cos(ang), vc + 0.27 * math.sin(ang), 0.022, zb0 + 0.004, zb0 + 0.158, segs=10)

    # Helper: contoured ergonomic classroom/office/atrium swivel chair (reclined backrest, rounded seat, armrests, 5-star caster base!)
    def add_ergo_chair(uc, vc, z0, face_dir='+v', seat_mat="chair_black"):
        zb = z0 + (0.048 if z0 < 0.1 else 0.008)
        # 5-spoke star base with caster pads + pneumatic gas cylinder
        mb.cyl_z("steel_dark", uc, vc, 0.032, zb + 0.06, zb + 0.42, segs=10)
        for k in range(5):
            a = 2.0 * math.pi * k / 5.0
            ca, sa = math.cos(a), math.sin(a)
            ru, rv = uc + 0.24 * ca, vc + 0.24 * sa
            mb.cyl_z("steel_dark", ru, rv, 0.025, zb + 0.004, zb + 0.055, segs=8)
            nx, ny = -sa * 0.018, ca * 0.018
            mb.quad_3d("steel_dark", (uc - nx, vc - ny, zb + 0.052), (ru - nx, rv - ny, zb + 0.042),
                       (ru + nx, rv + ny, zb + 0.062), (uc + nx, vc + ny, zb + 0.072))
        # Rounded contoured seat shell (16-seg octagonal-rounded cushion)
        mb.cyl_z(seat_mat, uc, vc, 0.23, zb + 0.425, zb + 0.475, segs=16)
        # Direction vector pointing toward chair BACK
        bx, by = {'+v': (0, -1), '-v': (0, 1), '+u': (-1, 0), '-u': (1, 0)}[face_dir]
        tx, ty = -by, bx
        # Sleek curved reclined ergonomic backrest (6 smooth flat-capped curved segments -> ZERO pillow shading artifacts!)
        bm_s = mb._bm(seat_mat)
        n_arc_b = 6
        z_bot, z_top = zb + 0.50, zb + 0.86
        r_bot, r_top = 0.205, 0.268
        t_b = 0.028
        for k in range(n_arc_b):
            f0 = -1.0 + 2.0 * k / n_arc_b
            f1 = -1.0 + 2.0 * (k + 1) / n_arc_b
            t0, t1 = 0.21 * f0, 0.21 * f1
            bow0 = 0.028 * (1.0 - f0 * f0)
            bow1 = 0.028 * (1.0 - f1 * f1)
            p00 = (uc + bx * (r_bot + bow0) + tx * t0, vc + by * (r_bot + bow0) + ty * t0, z_bot)
            p10 = (uc + bx * (r_bot + bow1) + tx * t1, vc + by * (r_bot + bow1) + ty * t1, z_bot)
            p11 = (uc + bx * (r_top + bow1) + tx * t1, vc + by * (r_top + bow1) + ty * t1, z_top)
            p01 = (uc + bx * (r_top + bow0) + tx * t0, vc + by * (r_top + bow0) + ty * t0, z_top)
            q00 = (p00[0] + bx * t_b, p00[1] + by * t_b, p00[2])
            q10 = (p10[0] + bx * t_b, p10[1] + by * t_b, p10[2])
            q11 = (p11[0] + bx * t_b, p11[1] + by * t_b, p11[2])
            q01 = (p01[0] + bx * t_b, p01[1] + by * t_b, p01[2])
            vs = [bm_s.verts.new(to_world(*pt)) for pt in (p00, p10, p11, p01, q00, q10, q11, q01)]
            for idxs in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (2, 6, 7, 3), (1, 5, 6, 2), (3, 7, 4, 0)):
                bm_s.faces.new([vs[i] for i in idxs])
        # Connecting tubular steel backrest spine & sleek aligned T-armrests
        mb.cyl_z("steel_dark", uc + bx * 0.24, vc + by * 0.24, 0.020, zb + 0.40, zb + 0.68, segs=8)
        for s_arm in (-0.225, 0.225):
            au, av = uc + tx * s_arm, vc + ty * s_arm
            mb.cyl_z("steel_dark", au + bx * 0.02, av + by * 0.02, 0.013, zb + 0.45, zb + 0.635, segs=8)
            # Slender armrest pad oriented strictly along chair depth (bx, by)
            du_a = abs(bx) * 0.105 + abs(tx) * 0.026
            dv_a = abs(by) * 0.105 + abs(ty) * 0.026
            mb.box("steel_dark", au - du_a, au + du_a, av - dv_a, av + dv_a, zb + 0.635, zb + 0.662)

    # Helper: lush architectural potted indoor ficus plant (tapered bronze planter, dark soil, angled wooden trunks & 18 layered botanical leaves!)
    def add_indoor_ficus(uc, vc, z0):
        # Tapered metallic charcoal/bronze planter pot
        bm_p = mb._bm("alum_bronze")
        segs_p = 18
        r_bot_p, r_top_p = 0.20, 0.26
        v_bot = [bm_p.verts.new(to_world(uc + r_bot_p * math.cos(2 * math.pi * k / segs_p),
                                         vc + r_bot_p * math.sin(2 * math.pi * k / segs_p), z0 + 0.006)) for k in range(segs_p)]
        v_top = [bm_p.verts.new(to_world(uc + r_top_p * math.cos(2 * math.pi * k / segs_p),
                                         vc + r_top_p * math.sin(2 * math.pi * k / segs_p), z0 + 0.56)) for k in range(segs_p)]
        bm_p.faces.new(list(reversed(v_bot)))
        bm_p.faces.new(v_top)
        for k in range(segs_p):
            kn = (k + 1) % segs_p
            f = bm_p.faces.new([v_bot[k], v_bot[kn], v_top[kn], v_top[k]])
            f.smooth = True
        mb.cyl_z("soil_bed", uc, vc, 0.24, z0 + 0.50, z0 + 0.545, segs=16)
        # 3 central woody stems rising into branching canopy
        for si, (du, dv, zh) in enumerate(((0.0, 0.0, 1.38), (0.06, -0.05, 1.18), (-0.06, 0.05, 1.24))):
            mb.cyl_z("walnut_wood", uc + du, vc + dv, 0.018, z0 + 0.52, z0 + zh, segs=6)
        # 18 sculpted tapered diamond botanical foliage clusters fanning gracefully at varied heights & tones
        leaf_mats = ("sedum_green", "sedum_olive", "sedum_sage")
        for li in range(18):
            ang = li * 2.399963 + 0.25  # golden angle phyllotaxis!
            tier = li % 3
            zl = z0 + 0.72 + tier * 0.22 + (li // 6) * 0.06
            r_in = 0.04 + 0.04 * tier
            r_mid = 0.22 + 0.05 * (2 - tier)
            r_tip = 0.36 + 0.08 * (2 - tier)
            ca, sa = math.cos(ang), math.sin(ang)
            tx_l, ty_l = -sa, ca
            w_l = 0.095
            mat_l = leaf_mats[li % 3]
            p_base = (uc + ca * r_in, vc + sa * r_in, zl)
            p_l = (uc + ca * r_mid + tx_l * w_l, vc + sa * r_mid + ty_l * w_l, zl + 0.14)
            p_r = (uc + ca * r_mid - tx_l * w_l, vc + sa * r_mid - ty_l * w_l, zl + 0.14)
            p_tip = (uc + ca * r_tip, vc + sa * r_tip, zl + 0.05)
            mb.quad_3d(mat_l, p_base, p_l, p_tip, p_r)

    # Helper: contoured white bar-height lab task stool w/ chrome circular footring & 5-star caster base (MSKTD Page 4!)
    def add_bar_stool(uc, vc, z0, face_dir='+v'):
        zb = z0 + (0.048 if z0 < 0.1 else 0.008)
        mb.cyl_z("stainless", uc, vc, 0.026, zb + 0.06, zb + 0.66, segs=12)
        # 5-star caster base
        for k in range(5):
            a = 2.0 * math.pi * k / 5.0
            ru, rv = uc + 0.22 * math.cos(a), vc + 0.22 * math.sin(a)
            mb.cyl_z("steel_dark", ru, rv, 0.022, zb + 0.004, zb + 0.052, segs=8)
            nx, ny = -math.sin(a) * 0.016, math.cos(a) * 0.016
            mb.quad_3d("stainless", (uc - nx, vc - ny, zb + 0.052), (ru - nx, rv - ny, zb + 0.042),
                       (ru + nx, rv + ny, zb + 0.062), (uc + nx, vc + ny, zb + 0.072))
        # Circular chrome footring at z = 0.26m!
        n_fr = 20
        r_fr = 0.19
        for k in range(n_fr):
            a0 = 2.0 * math.pi * k / n_fr
            a1 = 2.0 * math.pi * (k + 1) / n_fr
            mb.quad_3d("stainless",
                       (uc + r_fr * math.cos(a0), vc + r_fr * math.sin(a0), zb + 0.245),
                       (uc + r_fr * math.cos(a1), vc + r_fr * math.sin(a1), zb + 0.245),
                       (uc + r_fr * math.cos(a1), vc + r_fr * math.sin(a1), zb + 0.275),
                       (uc + r_fr * math.cos(a0), vc + r_fr * math.sin(a0), zb + 0.275))
        # Contoured white polypropylene seat shell + curved low lumbar back lip
        mb.cyl_z("chair_white", uc, vc, 0.20, zb + 0.665, zb + 0.715, segs=20)
        bx, by = {'+v': (0, -1), '-v': (0, 1), '+u': (-1, 0), '-u': (1, 0)}[face_dir]
        a_c = math.atan2(by, bx)
        for k in range(8):
            a0 = a_c - 0.85 + 1.70 * k / 8.0
            a1 = a_c - 0.85 + 1.70 * (k + 1) / 8.0
            poly = [
                (uc + 0.17 * math.cos(a0), vc + 0.17 * math.sin(a0)),
                (uc + 0.21 * math.cos(a0), vc + 0.21 * math.sin(a0)),
                (uc + 0.21 * math.cos(a1), vc + 0.21 * math.sin(a1)),
                (uc + 0.17 * math.cos(a1), vc + 0.17 * math.sin(a1)),
            ]
            mb.prism_uv("chair_white", poly, zb + 0.716, zb + 0.90)

    # Helper: recessed linear LED ceiling fixture + ceiling HVAC louvered supply diffuser (strictly clear of wall tops!)
    def led_bar(u0, u1, v0, v1, z_ceil):
        mb.box("alum_white", u0 - 0.02, u1 + 0.02, v0 - 0.02, v1 + 0.02, z_ceil - 0.038, z_ceil - 0.016)
        mb.box("led_linear", u0, u1, v0, v1, z_ceil - 0.046, z_ceil - 0.030)

    def hvac_diffuser(uc, vc, z_ceil):
        mb.box("alum_white", uc - 0.30, uc + 0.30, vc - 0.30, vc + 0.30, z_ceil - 0.028, z_ceil - 0.008)
        mb.box("steel_galv", uc - 0.22, uc + 0.22, vc - 0.22, vc + 0.22, z_ceil - 0.034, z_ceil - 0.024)
        mb.box("alum_white", uc - 0.12, uc + 0.12, vc - 0.12, vc + 0.12, z_ceil - 0.040, z_ceil - 0.032)

    # Helper: office/classroom desk + contoured ergonomic swivel chair (0 floor/steel coplanar!)
    def add_desk(uc, vc, z0, du=1.50, dv=0.72, top_mat="oak_wood", chair_side=-1, axis='v', monitor=True, seat_mat="chair_black"):
        zb = z0 + (0.048 if z0 < 0.1 else 0.008)
        mb.box(top_mat, uc - du * 0.5, uc + du * 0.5, vc - dv * 0.5, vc + dv * 0.5, zb + 0.72, zb + 0.76)
        for su in (-1, 1):
            for sv in (-1, 1):
                mb.box("steel_dark", uc + su * (du * 0.44) - 0.025, uc + su * (du * 0.44) + 0.025,
                       vc + sv * (dv * 0.42) - 0.025, vc + sv * (dv * 0.42) + 0.025, zb + 0.004, zb + 0.716)
        if monitor:
            mb.box("screen_dark", uc - 0.26, uc + 0.26, vc - 0.03, vc + 0.03, zb + 0.88, zb + 1.20)
            mb.box("steel_dark", uc - 0.08, uc + 0.08, vc - 0.06, vc + 0.06, zb + 0.764, zb + 0.88)
        cu = uc + (chair_side * (du * 0.5 + 0.34) if axis == 'u' else 0.0)
        cv = vc + (chair_side * (dv * 0.5 + 0.34) if axis == 'v' else 0.0)
        fdir = ('+v' if chair_side < 0 else '-v') if axis == 'v' else ('+u' if chair_side < 0 else '-u')
        add_ergo_chair(cu, cv, z0, face_dir=fdir, seat_mat=seat_mat)

    # Helper: monolithic smooth-soffit switchback stairwell w/ structural mid-landing beam, continuous stainless balusters & ceiling lights!
    def build_stairwell(u0, u1, v0, v1, n_floors=3):
        uc = 0.5 * (u0 + u1)
        def monolithic_flight(ua, ub, va, vb, za, zb, n_st=10):
            bm = mb._bm("concrete_struct")
            soffit_d = 0.24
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
            # INT-R04-2: Contrasting dark charcoal anti-slip rubber stair nosings on every concrete tread (4mm above tread -> 0 coplanar!)
            for k in range(n_st):
                zt_step = za + (k + 1) * dz
                vf_step = va + k * dv
                if dv > 0:
                    mb.box("baseboard", ua + 0.025, ub - 0.025, vf_step + 0.010, vf_step + 0.062, zt_step + 0.004, zt_step + 0.012)
                else:
                    mb.box("baseboard", ua + 0.025, ub - 0.025, vf_step - 0.062, vf_step - 0.010, zt_step + 0.004, zt_step + 0.012)
        for fl in range(n_floors):
            zf = FL_Z[fl] + (0.048 if fl == 0 else 0.008)
            zm = FL_Z[fl] + 2.00
            znext = FL_Z[fl + 1]
            monolithic_flight(u0 + 0.14, uc - 0.10, v0 + 1.45, v1 - 1.45, zf, zm, 10)
            # Mid-landing slab + structural concrete supporting edge beam tying both flights solidly into walls!
            mb.box("concrete_struct", u0 + 0.14, u1 - 0.14, v1 - 1.45, v1 - 0.12, zm - 0.26, zm)
            mb.box("concrete_struct", u0 + 0.14, u1 - 0.14, v1 - 1.56, v1 - 1.45, zm - 0.44, zm - 0.22)
            # Mid-landing & floor-landing dark anti-slip nosing strips at stair flight departures
            mb.box("baseboard", uc + 0.12, u1 - 0.16, v1 - 1.44, v1 - 1.388, zm + 0.004, zm + 0.012)
            mb.box("baseboard", u0 + 0.16, uc - 0.12, v0 + 1.388, v0 + 1.44, zf + 0.004, zf + 0.012)
            monolithic_flight(uc + 0.10, u1 - 0.14, v1 - 1.45, v0 + 1.45, zm, znext, 10)
            # Floor landing structural slab + finish terrazzo cleanly separated
            mb.box("concrete_struct", u0 + 0.14, u1 - 0.14, v0 + 0.12, v0 + 1.45, max(0.01, FL_Z[fl] - 0.26), max(0.03, FL_Z[fl] - 0.018))
            mb.box("terrazzo", u0 + 0.16, u1 - 0.16, v0 + 0.14, v0 + 1.43, max(0.036, FL_Z[fl] - 0.012), zf)
            # Continuous stainless handrails + intermediate vertical steel balusters every 0.35m on BOTH flights (INT-2!)
            for step_k in range(11):
                t = step_k / 10.0
                pv_l = (v0 + 1.45) + t * ((v1 - 1.45) - (v0 + 1.45))
                pz_l = zf + t * (zm - zf)
                mb.cyl_z("stainless", uc - 0.08, pv_l, 0.014, pz_l + 0.01, pz_l + 0.94, segs=6)
                pv_u = (v1 - 1.45) + t * ((v0 + 1.45) - (v1 - 1.45))
                pz_u = zm + t * (znext - zm)
                mb.cyl_z("stainless", uc + 0.08, pv_u, 0.014, pz_u + 0.01, pz_u + 0.94, segs=6)
            # Top & mid stainless handrails on both flights
            for dr in (0.48, 0.94):
                mb.quad_3d("stainless", (uc - 0.095, v0 + 1.45, zf + dr), (uc - 0.095, v1 - 1.45, zm + dr),
                           (uc - 0.065, v1 - 1.45, zm + dr + 0.04), (uc - 0.065, v0 + 1.45, zf + dr + 0.04))
                mb.quad_3d("stainless", (uc + 0.065, v1 - 1.45, zm + dr), (uc + 0.065, v0 + 1.45, znext + dr),
                           (uc + 0.095, v0 + 1.45, znext + dr + 0.04), (uc + 0.095, v1 - 1.45, zm + dr + 0.04))
            # Mid-landing guardrail bar connecting lower & upper flights
            mb.box("stainless", uc - 0.095, uc + 0.095, v1 - 1.47, v1 - 1.43, zm + 0.92, zm + 0.97)
            mb.box("stainless", uc - 0.095, uc + 0.095, v1 - 1.47, v1 - 1.43, zm + 0.46, zm + 0.50)
            # Clean overhead landing ceiling LED luminaire (replaces floating low light strip!)
            mb.box("led_linear", u0 + 0.45, u1 - 0.45, v0 + 0.65, v0 + 0.85, zf + 3.55, zf + 3.62)
        # INT-R04-2: Continuous code-compliant stainless safety guardrails along exposed upper-floor horizontal corridor/landing slab edges overlooking shaft!
        for fl_g in range(1, n_floors + 1):
            zg = FL_Z[fl_g]
            # North slab edge overlooking stairwell shaft (v = v1 + 0.14, spanning u = u0 - 0.12 .. u1 - 0.08)
            n_bu = max(8, int(((u1 - 0.08) - (u0 - 0.12)) / 0.34))
            for kb in range(n_bu + 1):
                bu = (u0 - 0.12) + kb * ((u1 - 0.08) - (u0 - 0.12)) / n_bu
                mb.cyl_z("stainless", bu, v1 + 0.14, 0.015, zg + 0.014, zg + 1.04, segs=6)
            for rz0, rz1 in ((0.022, 0.076), (0.36, 0.395), (0.69, 0.725), (1.02, 1.065)):
                mb.box("stainless", u0 - 0.135, u1 - 0.065, v1 + 0.12, v1 + 0.16, zg + rz0, zg + rz1)
            # West slab edge overlooking stairwell shaft (u = u0 - 0.12, spanning v = v0 + 1.45 .. v1 + 0.14)
            n_bv = max(6, int(((v1 + 0.14) - (v0 + 1.45)) / 0.34))
            for kb in range(n_bv + 1):
                bv = (v0 + 1.45) + kb * ((v1 + 0.14) - (v0 + 1.45)) / n_bv
                mb.cyl_z("stainless", u0 - 0.12, bv, 0.015, zg + 0.022, zg + 1.04, segs=6)
            for rz0, rz1 in ((0.022, 0.076), (0.36, 0.395), (0.69, 0.725), (1.02, 1.065)):
                mb.box("stainless", u0 - 0.14, u0 - 0.10, v0 + 1.43, v1 + 0.11, zg + rz0, zg + rz1)
        zf_top = FL_Z[n_floors]
        mb.box("concrete_struct", u0 + 0.14, u1 - 0.14, v0 + 0.12, v0 + 1.45, zf_top - 0.26, zf_top - 0.018)
        mb.box("terrazzo", u0 + 0.16, u1 - 0.16, v0 + 0.14, v0 + 1.43, zf_top - 0.012, zf_top + 0.008)
        # Top-floor guardrail closing unused flight opening edge (v = v0 + 1.45, u = u0 - 0.12 .. uc - 0.08)
        for kb in range(8):
            bu = (u0 - 0.12) + kb * ((uc - 0.08) - (u0 - 0.12)) / 7.0
            mb.cyl_z("stainless", bu, v0 + 1.43, 0.015, zf_top + 0.014, zf_top + 1.04, segs=6)
        for rz0, rz1 in ((0.36, 0.395), (0.69, 0.725), (1.02, 1.065)):
            mb.box("stainless", u0 - 0.12, uc - 0.06, v0 + 1.41, v0 + 1.45, zf_top + rz0, zf_top + rz1)
        mb.box("led_linear", u0 + 0.45, u1 - 0.45, v0 + 0.65, v0 + 0.85, zf_top + 3.45, zf_top + 3.52)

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
    # Ground floor continuous foundation slab (lifted to z=0.010..0.026 -> 0 z=0.000 bottom coplanar hits!)
    for (u0, u1, v0, v1, fmat) in ground_zones:
        mb.box("concrete_struct", u0, u1, v0, v1, 0.010, 0.026)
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
        zf = FL_Z[fl] + (0.048 if fl == 0 else 0.008)
        for eu in (-9.1, -6.7):
            mb.box("alum_bronze", eu - 0.65, eu + 0.65, 2.52, 2.60, zf, FL_Z[fl] + 2.28)
            mb.box("stainless", eu - 0.56, eu - 0.015, 2.54, 2.58, zf + 0.01, FL_Z[fl] + 2.20)
            mb.box("stainless", eu + 0.015, eu + 0.56, 2.54, 2.58, zf + 0.01, FL_Z[fl] + 2.20)

    # =====================================================================
    # 2. HERO SPACE A — WOOD COMMONS / MAIN 5-BAY ATRIUM (Ground + F1 Mezzanine)
    #    u in [-27.2, -5.2], v in [-15.8, +2.2], z = 0.00..7.50 m
    # =====================================================================
    # Grand interior entry steps stepping cleanly from 5-bay door landing (z=0.48) down to terrazzo floor (z=0.042)
    mb.box("terrazzo", -27.14, -25.10, -10.80, 0.40, 0.048, 0.48)
    for k in range(3):
        mb.box("terrazzo", -25.10 + k * 0.38, -25.10 + (k + 1) * 0.38, -10.80, 0.40, 0.048, 0.048 + 0.43 * (2 - k) / 3.0)
    # Warm oak feature wall & Interactive Alumni Gateway / Directory plaques on NE atrium wall (lifted to z=0.048!)
    mb.box("oak_wood", -11.12, -10.98, -11.0, -0.5, 0.048, 3.60)
    mb.sign_panel("sign_wood_commons", -11.14, -11.14, -8.4, -3.2, 1.55, 3.05, '-u')
    mb.sign_panel("sign_directory", -26.80, -26.80, -14.8, -12.4, 1.10, 2.45, '+u')
    # Structural limestone/oak columns supporting Floor 1 mezzanine edge at u = -11.0 (wide clear span framing Wood Commons plaque!)
    for cv in (-13.67, -9.2, -1.2, 1.6):  # first column sits just outside the atrium stair
        mb.box("oak_wood", -11.25, -10.75, cv - 0.25, cv + 0.25, 0.048, 7.40)
    # Wrap interior faces of BOTH NW (+v) and SW (-v) portal return piers AND Zone B/D corner jambs in smooth plaster (INT-R04-2: eliminates ALL vertical brick slivers!)
    mb.box("plaster_wall", -27.24, -26.012, 1.78, 1.84, 0.05, 7.42)
    mb.box("plaster_wall", -26.44, -26.012, 2.26, 2.33, 0.05, 7.42)
    mb.box("plaster_wall", -26.008, -25.972, 1.84, 2.685, 0.05, 7.42)
    mb.box("plaster_wall", -26.008, -25.972, 2.26, 2.685, 7.46, 15.94)
    mb.box("plaster_wall", -27.24, -26.032, -15.66, -15.60, 0.05, 7.42)
    mb.box("plaster_wall", -26.028, -25.972, -16.505, -15.66, 0.05, 7.42)
    # Floor 1 Mezzanine glass & oak balustrade overlooking Wood Commons (east edge u=-11.0 AND north edge v=+2.15!)
    mb.box("oak_wood", -11.12, -10.94, -11.30, 2.0, 5.02, 5.10)  # open at the stair head (v < -11.3)
    mb.box("glass", -11.05, -11.01, -11.27, 1.9, 4.08, 5.00)
    for pv in (-11.27, -10.5, -8.0, -5.5, -3.0, -0.5, 1.8):
        mb.box("stainless", -11.06, -11.00, pv - 0.03, pv + 0.03, 4.00, 5.02)
    # South edge F1 mezzanine guardrail (INT-2: closes the 4m atrium drop-off on the right side of Wood Commons!)
    mb.box("oak_wood", -25.80, -11.12, -13.86, -13.72, 5.02, 5.10)
    mb.box("glass", -25.70, -11.20, -13.81, -13.77, 4.08, 5.00)
    for pu in (-25.0, -22.2, -19.4, -16.6, -13.8, -11.3):
        mb.box("stainless", pu - 0.03, pu + 0.03, -13.82, -13.76, 4.00, 5.02)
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

    # Collaborative Wood Commons Study Tables & Contoured Ergonomic Chairs (6 tables + 24 ergonomic chairs!)
    for (tu, tv) in ((-21.5, -8.5), (-21.5, -3.2), (-17.2, -8.5), (-17.2, -3.2), (-14.0, -6.0), (-14.0, -1.2)):
        mb.box("oak_wood", tu - 1.15, tu + 1.15, tv - 0.62, tv + 0.62, 0.72, 0.77)
        for su in (-0.95, 0.95):
            mb.box("steel_dark", tu + su - 0.04, tu + su + 0.04, tv - 0.50, tv + 0.50, 0.048, 0.715)
        for cu in (tu - 0.60, tu + 0.60):
            add_ergo_chair(cu, tv - 0.88, 0.0, face_dir='+v', seat_mat="chair_black")
            add_ergo_chair(cu, tv + 0.88, 0.0, face_dir='-v', seat_mat="chair_black")
    mb.cyl_z("gold_purdue", -19.2, -5.8, 1.15, 0.048, 0.056, segs=32)

    # =====================================================================
    # 3. HERO SPACE B — SWANLUND STUDENT LOUNGE & HAGHIGHI STUDENT SUCCESS CENTER
    # =====================================================================
    int_wall('v', -6.0, -4.8, 5.8, 0.0, 3.22, doors=((-2.2, 0.4),), mat="accent_teal")
    int_wall('u', 5.8, -15.8, -6.0, 0.0, 3.22, doors=((-12.2, -10.2),), mat="plaster_wall")
    # Linear architectural carpet tile island in Swanlund Lounge (MSKTD Page 1!)
    mb.box("carpet_gray", -4.4, 5.2, -15.4, -6.4, 0.048, 0.064)
    # 8 Smooth 32-Seg Sculpted Green Armchairs + 3 Round Coffee Tables + Credenza + Potted Greenery!
    for (lu, lv, ang) in ((-2.8, -13.6, 0.8), (-0.8, -13.6, 2.3), (-2.8, -10.6, -0.8), (-0.8, -10.6, -2.3),
                          (1.6, -13.4, 0.6), (3.4, -13.4, 2.5), (1.6, -10.8, -0.6), (3.4, -10.8, -2.5)):
        add_tub_armchair(lu, lv, 0.064, face_ang=ang)
    for (tu, tv) in ((-1.8, -12.1), (2.5, -12.1), (-0.5, -8.4)):
        mb.cyl_z("laminate_white", tu, tv, 0.56, 0.44, 0.48, segs=28)
        mb.cyl_z("steel_dark", tu, tv, 0.04, 0.09, 0.44, segs=12)
        mb.cyl_z("steel_dark", tu, tv, 0.24, 0.068, 0.09, segs=20)
    # Side oak credenza & lush sculpted indoor ficus plant near curved vestibule
    mb.box("oak_wood", -4.4, -2.4, -9.0, -8.2, 0.068, 0.82)
    mb.box("laminate_white", -4.42, -2.38, -9.02, -8.18, 0.825, 0.86)
    add_indoor_ficus(-4.0, -14.8, 0.064)
    # Teal feature wall display screen & framed glass Haghighi advising suite
    mb.sign_panel("sign_wood_commons", -4.35, -2.45, -6.12, -6.12, 1.30, 2.45, '-v')
    mb.box("alum_bronze", 1.15, 5.65, -9.24, -9.12, 0.068, 0.12)
    mb.box("alum_bronze", 1.15, 5.65, -9.24, -9.12, 3.14, 3.21)
    for mu in (1.18, 2.65, 4.15, 5.62):
        mb.box("alum_bronze", mu - 0.03, mu + 0.03, -9.24, -9.12, 0.125, 3.135)
    mb.box("glass", 1.22, 5.58, -9.19, -9.17, 0.125, 3.135)
    add_desk(3.3, -7.6, 0.045, du=1.8, dv=0.80, top_mat="oak_wood", chair_side=-1, axis='v')
    for lv in (-14.0, -11.0, -8.0):
        led_bar(-3.8, 4.8, lv - 0.08, lv + 0.08, CEIL_H)
    hvac_diffuser(-1.5, -12.5, CEIL_H); hvac_diffuser(2.5, -12.5, CEIL_H)
    mb.box("exit_red", -1.2, -0.6, -6.18, -6.12, CEIL_H - 0.28, CEIL_H - 0.12)

    # =====================================================================
    # 4. HERO SPACE C — TEACHING LAB NO. 1 (MSKTD Page 2: Carpet Tile, Detailed Oak Cabinets, Whiteboards w/ Trays, White Ergo Chairs!)
    # =====================================================================
    int_wall('u', 5.8, -5.8, 2.0, 0.0, 3.22, doors=((-2.8, -1.75),), mat="plaster_wall")
    int_wall('v', 2.0, -4.8, 5.8, 0.0, 3.22, doors=((-1.8, 0.0),), mat="accent_teal")
    # Linear architectural carpet tile across Lab 1 (MSKTD Page 2!)
    mb.box("carpet_gray", -4.7, 5.6, -5.7, 1.85, 0.048, 0.064)
    # Detailed Warm Oak Perimeter Cabinetry (toe-kicks, vertical door seams, stainless bar pulls, black epoxy tops + upper wall cabinets!)
    for (cv0, cv1) in ((-5.5, -3.1), (-0.9, 1.75)):
        # Recessed dark toe-kick + oak cabinet carcass + black epoxy countertop
        mb.box("baseboard", 5.04, 5.66, cv0 + 0.02, cv1 - 0.02, 0.068, 0.16)
        mb.box("oak_wood", 4.96, 5.66, cv0, cv1, 0.165, 0.88)
        mb.box("steel_dark", 4.90, 5.68, cv0 - 0.02, cv1 + 0.02, 0.885, 0.93)
        mb.box("oak_wood", 5.20, 5.66, cv0, cv1, 1.55, 2.35)
        # Vertical cabinet door seams & stainless vertical pulls (0.55m modules)
        n_mod = max(3, int((cv1 - cv0) / 0.58))
        mw_c = (cv1 - cv0) / n_mod
        for mi in range(n_mod):
            mv0 = cv0 + mi * mw_c
            if mi > 0:
                mb.box("alum_bronze", 4.945, 4.956, mv0 - 0.008, mv0 + 0.008, 0.18, 0.87)
                mb.box("alum_bronze", 5.185, 5.196, mv0 - 0.008, mv0 + 0.008, 1.56, 2.34)
            # Lower & upper stainless vertical cabinet bar pulls
            mb.box("stainless", 4.92, 4.95, mv0 + 0.06, mv0 + 0.09, 0.62, 0.78)
            mb.box("stainless", 5.16, 5.19, mv0 + 0.06, mv0 + 0.09, 1.62, 1.78)
        # Lab binders & surveying instrument case sitting on countertop
        mb.box("steel_blue", 5.10, 5.46, cv0 + 0.35, cv0 + 0.85, 0.935, 1.18)
        mb.box("alum_bronze", 5.14, 5.52, cv1 - 0.80, cv1 - 0.35, 0.935, 1.15)
    # Framed Aluminum Whiteboards w/ Projecting Marker Trays & Colored Markers on Teal North Wall!
    for (wu0, wu1) in ((-4.3, -2.0), (0.6, 4.5)):
        mb.box("alum_white", wu0 - 0.04, wu1 + 0.04, 1.85, 1.89, 1.02, 2.28)
        mb.box("whiteboard", wu0, wu1, 1.825, 1.848, 1.06, 2.24)
        mb.box("stainless", wu0 - 0.02, wu1 + 0.02, 1.74, 1.84, 1.02, 1.055)  # projecting marker tray!
        mb.box("steel_blue", wu0 + 0.30, wu0 + 0.44, 1.76, 1.80, 1.058, 1.078)
        mb.box("crane_yellow", wu0 + 0.50, wu0 + 0.64, 1.76, 1.80, 1.058, 1.078)
    # 4 Long White Seminar Tables w/ 16 Sleek WHITE Ergonomic Rolling Classroom Chairs (exact match to MSKTD Page 2!)
    for (tu, tv) in ((-2.4, -3.8), (1.8, -3.8), (-2.4, -0.8), (1.8, -0.8)):
        mb.box("laminate_white", tu - 1.55, tu + 1.55, tv - 0.55, tv + 0.55, 0.72, 0.76)
        for su in (-1.35, 1.35):
            mb.box("steel_dark", tu + su - 0.035, tu + su + 0.035, tv - 0.45, tv + 0.45, 0.068, 0.715)
        for cu in (tu - 0.95, tu, tu + 0.95):
            add_ergo_chair(cu, tv - 0.86, 0.02, face_dir='+v', seat_mat="chair_white")
            add_ergo_chair(cu, tv + 0.86, 0.02, face_dir='-v', seat_mat="chair_white")
    for lv in (-4.4, -2.0, 0.4):
        led_bar(-4.0, 4.6, lv - 0.08, lv + 0.08, CEIL_H)
    hvac_diffuser(-2.2, -3.2, CEIL_H); hvac_diffuser(2.2, -3.2, CEIL_H)
    hvac_diffuser(-2.2, -0.2, CEIL_H); hvac_diffuser(2.2, -0.2, CEIL_H)

    # =====================================================================
    # 5. HERO SPACE D — TEACHING LAB NO. 2: RICK & PENNY CONNER STRUCTURAL TEACHING LAB (MSKTD Page 3!)
    #    4 Sleek Dark-Steel Open-Grated Testing Tables w/ Bolted Gray Steel H-Frame Load Portals & Truss Specimens!
    # =====================================================================
    int_wall('u', 13.8, -21.8, 2.0, 0.0, 3.22, doors=((-14.5, -12.6), (-4.0, -2.2)), mat="plaster_wall")
    int_wall('v', 2.0, 6.0, 13.8, 0.0, 3.22, doors=((8.8, 10.6),), mat="plaster_wall")
    # 4 Sleek Open-Grated Dark-Steel Structural Testing Tables + Bolted Steel H-Frame Portals + Truss/Beam Specimens!
    for (fu, fv) in ((8.2, -16.2), (11.6, -16.2), (8.2, -10.2), (11.6, -10.2)):
        # 4 slender steel table legs + outer steel deck perimeter frame (z = 0.048..0.82)
        for su in (-1.22, 1.22):
            for sv in (-0.48, 0.48):
                mb.box("steel_dark", fu + su - 0.04, fu + su + 0.04, fv + sv - 0.04, fv + sv + 0.04, 0.048, 0.78)
        mb.box("steel_dark", fu - 1.28, fu + 1.28, fv - 0.54, fv - 0.46, 0.78, 0.86)
        mb.box("steel_dark", fu - 1.28, fu + 1.28, fv + 0.46, fv + 0.54, 0.78, 0.86)
        mb.box("steel_dark", fu - 1.28, fu - 1.20, fv - 0.46, fv + 0.46, 0.78, 0.86)
        mb.box("steel_dark", fu + 1.20, fu + 1.28, fv - 0.46, fv + 0.46, 0.78, 0.86)
        # Open steel bar-grating slats across the testing table deck!
        for gi in range(11):
            gu = fu - 1.08 + gi * 0.216
            mb.box("steel_dark", gu - 0.025, gu + 0.025, fv - 0.45, fv + 0.45, 0.79, 0.84)
        # Sleek Bolted Medium-Gray Steel H-Frame Load Portal rising cleanly from the table (z = 0.86..2.58)!
        mb.box("steel_galv", fu - 0.92, fu - 0.80, fv - 0.14, fv + 0.14, 0.865, 2.52)  # left H-column
        mb.box("steel_galv", fu + 0.80, fu + 0.92, fv - 0.14, fv + 0.14, 0.865, 2.52)  # right H-column
        mb.box("steel_galv", fu - 1.02, fu + 1.02, fv - 0.16, fv + 0.16, 2.40, 2.58)   # bolted crosshead beam
        # Compact hydraulic load actuator & load cell centered under crosshead
        mb.cyl_z("steel_blue", fu, fv, 0.075, 1.94, 2.39, segs=12)
        mb.cyl_z("stainless", fu, fv, 0.036, 1.56, 1.94, segs=10)
        # Steel Pratt Truss / Beam Test Specimen mounted on pinned supports atop the grated deck!
        mb.box("steel_dark", fu - 0.72, fu - 0.62, fv - 0.08, fv + 0.08, 0.865, 1.08)
        mb.box("steel_dark", fu + 0.62, fu + 0.72, fv - 0.08, fv + 0.08, 0.865, 1.08)
        mb.box("steel_galv", fu - 0.74, fu + 0.74, fv - 0.05, fv + 0.05, 1.085, 1.15)  # bottom chord
        mb.box("steel_galv", fu - 0.74, fu + 0.74, fv - 0.05, fv + 0.05, 1.48, 1.55)   # top chord
        for tv_u in (fu - 0.68, fu - 0.34, fu, fu + 0.34, fu + 0.68):
            mb.box("steel_galv", tv_u - 0.025, tv_u + 0.025, fv - 0.04, fv + 0.04, 1.155, 1.475)
        # Control readout box on end of table
        mb.box("screen_dark", fu + 0.96, fu + 1.24, fv - 0.22, fv + 0.22, 0.865, 1.14)
    # Background White Seminar Tables w/ White Rolling Chairs (MSKTD Page 3!)
    for tu in (8.2, 11.4):
        mb.box("laminate_white", tu - 1.25, tu + 1.25, -4.4, -3.2, 0.74, 0.78)
        mb.box("steel_dark", tu - 1.12, tu - 1.04, -4.3, -3.3, 0.048, 0.735)
        mb.box("steel_dark", tu + 1.04, tu + 1.12, -4.3, -3.3, 0.048, 0.735)
        add_ergo_chair(tu - 0.55, -2.85, 0.0, face_dir='-v', seat_mat="chair_white")
        add_ergo_chair(tu + 0.55, -2.85, 0.0, face_dir='-v', seat_mat="chair_white")
        add_ergo_chair(tu - 0.55, -4.75, 0.0, face_dir='+v', seat_mat="chair_white")
        add_ergo_chair(tu + 0.55, -4.75, 0.0, face_dir='+v', seat_mat="chair_white")
    # Framed Aluminum Whiteboard w/ Marker Tray + Conner Safety Plaque + HVAC Diffusers
    mb.box("alum_white", 6.10, 6.14, -15.6, -10.4, 0.98, 2.28)
    mb.box("whiteboard", 6.145, 6.17, -15.5, -10.5, 1.02, 2.24)
    mb.box("stainless", 6.16, 6.26, -15.5, -10.5, 0.98, 1.015)
    mb.sign_panel("sign_conner", 6.14, 6.14, -7.2, -4.4, 1.50, 2.75, '+u')
    for lv in (-19.2, -16.0, -12.8, -9.6, -6.4, -2.8):
        led_bar(6.8, 13.0, lv - 0.09, lv + 0.09, CEIL_H)
    for lv in (-17.5, -11.5, -4.5):
        hvac_diffuser(9.8, lv, CEIL_H)

    # =====================================================================
    # 6. HERO SPACE E — TEACHING LAB NO. 3: HIGH-BAY STRUCTURAL CRANE LAB (DOUBLE-HEIGHT! MSKTD Page 4!)
    #    - Cover ALL raw brick corners in smooth painted drywall/concrete
    #    - Close left F1 office wall cleanly w/ observation gallery glazing strip
    #    - Detailed Bright Yellow Overhead Bridge Crane (rails, trolley, motor, twin wire cables, sheave block, forged hook!)
    #    - Contoured White Bar-Height Lab Task Stools w/ Chrome Footrings & 5-Star Caster Bases!
    # =====================================================================
    # Smooth interior drywall wall wraps covering ALL raw exterior brick step corners inside High-Bay Lab 3!
    mb.box("plaster_wall", 22.98, 24.16, 1.80, 1.86, 0.048, 7.62)
    mb.box("plaster_wall", 23.62, 24.16, -0.82, -0.74, 0.048, 7.62)
    mb.box("plaster_wall", 24.06, 24.12, -0.74, -0.32, 0.048, 7.62)
    mb.box("plaster_wall", 23.62, 23.70, -21.76, -15.68, 0.048, 7.62)
    mb.box("plaster_wall", 24.06, 24.12, -16.18, -15.70, 0.048, 7.62)
    mb.box("plaster_wall", 23.62, 23.70, -0.82, 1.80, 0.048, 7.62)
    mb.box("plaster_wall", 22.52, 23.02, 2.20, 2.26, 0.048, 7.62)
    # Close off upper Floor 1 west wall (u = 13.95, z = 3.24..7.62) cleanly with framed interior observation gallery windows!
    add_wall_with_openings(mb, "plaster_wall", None, 'u', 13.86, 0.16, -21.70, 2.00, 3.24, 7.62,
                           [(-13.8, -9.2, 4.85, 6.65), (-6.8, -2.2, 4.85, 6.65)], inward_sign=1, add_lining=False, add_reveals=False)
    for (ov0, ov1) in ((-13.8, -9.2), (-6.8, -2.2)):
        mb.box("alum_bronze", 13.88, 14.00, ov0, ov0 + 0.06, 4.86, 6.64)
        mb.box("alum_bronze", 13.88, 14.00, ov1 - 0.06, ov1, 4.86, 6.64)
        mb.box("alum_bronze", 13.88, 14.00, ov0, ov1, 4.86, 4.92)
        mb.box("alum_bronze", 13.88, 14.00, ov0, ov1, 6.58, 6.64)
        mb.box("glass", 13.93, 13.95, ov0 + 0.06, ov1 - 0.06, 4.92, 6.58)
    # Exposed structural concrete ceiling ribs overhead (strictly clipped inside Zone G step & clear of walls!)
    for ru in (16.5, 20.5, 24.5, 28.5, 32.5):
        v_rib0 = -21.55 if ru < 23.4 else -15.62
        mb.box("concrete_struct", ru - 0.22, ru + 0.22, v_rib0, -0.88, 7.18, 7.62)
    # 6 Blue Steel I-Beam Crane Runway Columns (lifted cleanly to z = 0.048 -> 0 concrete/steel_blue coplanar!)
    for cu in (15.6, 24.2, 33.2):
        for cv in (-1.45, -15.15):
            mb.box("steel_blue", cu - 0.22, cu + 0.22, cv - 0.24, cv - 0.16, 0.048, 6.95)
            mb.box("steel_blue", cu - 0.22, cu + 0.22, cv + 0.16, cv + 0.24, 0.048, 6.95)
            mb.box("steel_blue", cu - 0.08, cu + 0.08, cv - 0.16, cv + 0.16, 0.048, 6.95)
    # Two Blue Steel Runway Girders + Dark Steel Crane Rail Tracks bolted on top!
    for cv in (-1.45, -15.15):
        mb.box("steel_blue", 15.2, 33.8, cv - 0.25, cv + 0.25, 5.15, 5.58)
        mb.box("steel_dark", 15.2, 33.8, cv - 0.07, cv + 0.07, 5.585, 5.66)  # steel crane rail track!
    # DETAILED BRIGHT SAFETY-YELLOW OVERHEAD BRIDGE CRANE (twin box girders, walkway, end trucks, hoist trolley, motor drum, twin steel wire cables, sheave block & forged curved hook!)
    mb.box("crane_yellow", 23.4, 24.0, -15.25, -1.35, 5.72, 6.40)
    mb.box("crane_yellow", 24.9, 25.5, -15.25, -1.35, 5.72, 6.40)
    # End trucks w/ rail bogie wheels riding on dark steel tracks
    for cv in (-1.45, -15.15):
        mb.box("crane_yellow", 22.8, 26.1, cv - 0.26, cv + 0.26, 5.68, 6.14)
        mb.cyl_z("steel_dark", 23.1, cv, 0.12, 5.66, 5.74, segs=10)
        mb.cyl_z("steel_dark", 25.8, cv, 0.12, 5.66, 5.74, segs=10)
    # Hoist trolley carriage + cylindrical blue electric hoist motor drum + grooved cable drum + rail wheels!
    mb.box("steel_dark", 23.3, 25.6, -9.25, -7.75, 6.41, 6.66)
    mb.cyl_z("steel_blue", 23.85, -8.50, 0.24, 6.66, 7.05, segs=16)  # hoist motor housing
    mb.box("steel_galv", 24.25, 25.15, -8.92, -8.08, 6.66, 7.02)     # cable winding drum enclosure
    mb.box("crane_yellow", 24.0, 24.9, -8.95, -8.05, 5.42, 5.71)     # lower trolley frame
    # Twin tensioned steel wire hoist cables descending to yellow sheave pulley block + curved forged steel crane hook!
    mb.cyl_z("stainless", 24.34, -8.50, 0.016, 3.30, 5.42, segs=8)
    mb.cyl_z("stainless", 24.56, -8.50, 0.016, 3.30, 5.42, segs=8)
    mb.box("crane_yellow", 24.22, 24.68, -8.66, -8.34, 2.90, 3.30)   # yellow sheave block housing
    mb.box("steel_dark", 24.205, 24.695, -8.56, -8.44, 2.98, 3.22)   # safety stripe band (15mm proud)
    mb.cyl_z("steel_dark", 24.45, -8.50, 0.045, 2.66, 2.90, segs=10) # hook shank
    # Curved forged steel crane hook (C-profile)
    mb.box("steel_dark", 24.38, 24.52, -8.62, -8.48, 2.48, 2.66)
    mb.box("steel_dark", 24.38, 24.52, -8.62, -8.34, 2.38, 2.48)
    mb.box("steel_dark", 24.38, 24.52, -8.42, -8.34, 2.48, 2.60)
    # Yellow pendant control cable & push-button handset hanging alongside
    mb.cyl_z("steel_dark", 23.50, -6.20, 0.012, 1.55, 5.72, segs=6)
    mb.box("crane_yellow", 23.43, 23.57, -6.26, -6.14, 1.25, 1.55)

    # Heavy Concrete Structural Test Beam resting on TWO BLUE REACTION BLOCKS (lifted cleanly to z=0.048 -> 0 coplanar!)
    mb.box("steel_blue", 21.4, 22.4, -9.1, -7.9, 0.048, 0.92)
    mb.box("steel_blue", 26.5, 27.5, -9.1, -7.9, 0.048, 0.92)
    mb.box("concrete_struct", 20.6, 28.3, -8.82, -8.18, 0.928, 1.56)
    mb.box("steel_blue", 17.5, 18.0, -18.5, -18.0, 0.048, 4.20)
    mb.box("steel_blue", 21.5, 22.0, -18.5, -18.0, 0.048, 4.20)
    mb.box("steel_blue", 17.3, 22.2, -18.6, -17.9, 4.205, 4.58)

    # Tall Industrial Metal Storage Racks (lifted cleanly to z=0.048 -> 0 concrete/steel coplanar!)
    for ru in (16.5, 19.5, 22.5, 27.5, 30.5):
        for sv_p in (-2.6, -1.9):
            mb.box("steel_dark", ru - 1.25, ru - 1.18, sv_p - 0.04, sv_p + 0.04, 0.048, 3.40)
            mb.box("steel_dark", ru + 1.18, ru + 1.25, sv_p - 0.04, sv_p + 0.04, 0.048, 3.40)
        for sz in (0.65, 1.45, 2.25, 3.05):
            mb.box("steel_galv", ru - 1.17, ru + 1.17, -2.55, -1.95, sz, sz + 0.06)
            mb.cyl_z("concrete_struct", ru - 0.55, -2.25, 0.14, sz + 0.068, sz + 0.42, segs=10)
            mb.cyl_z("concrete_struct", ru + 0.45, -2.25, 0.14, sz + 0.068, sz + 0.42, segs=10)

    # White High-Top Lab Tables w/ CONTOURED WHITE BAR-HEIGHT TASK STOOLS (chrome footrings & 5-star caster bases! MSKTD Page 4!)
    for (tu, tv) in ((18.2, -5.2), (22.6, -5.2), (28.2, -5.2), (18.2, -12.6), (28.2, -12.6)):
        mb.box("laminate_white", tu - 1.45, tu + 1.45, tv - 0.58, tv + 0.58, 0.94, 0.99)
        for su in (-1.28, 1.28):
            mb.box("steel_dark", tu + su - 0.035, tu + su + 0.035, tv - 0.48, tv + 0.48, 0.048, 0.935)
        for cu in (tu - 0.85, tu, tu + 0.85):
            add_bar_stool(cu, tv - 0.84, 0.0, face_dir='+v')
            add_bar_stool(cu, tv + 0.84, 0.0, face_dir='-v')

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
    int_wall('v', -16.6, -26.02, -5.6, 0.0, 3.22, doors=((-10.5, -8.5),), mat="plaster_wall")
    int_wall('v', -33.0, -26.02, -5.6, 0.0, 3.22, doors=((-18.5, -16.5), (-10.5, -8.5)), mat="plaster_wall")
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
        # 14 Contoured Reclined Burgundy Upholstered Auditorium Seats per row w/ armrests & steel stanchions!
        seat_us = [-24.4 + i * 0.92 for i in range(7)] + [-15.8 + i * 0.92 for i in range(7)]
        for su in seat_us:
            # Contoured sloped seat cushion + gently reclined 11-deg sculpted burgundy backrest prism!
            mb.box("seat_burgundy", su - 0.24, su + 0.24, tv0 + 0.37, tv0 + 0.78, tz + 0.425, tz + 0.495)
            bm_sb = mb._bm("seat_burgundy")
            # Reclined angled backrest (z = 0.48..0.93, tilting smoothly back from v = tv0+0.34 to tv0+0.25)
            pts_b = [
                (su - 0.235, tv0 + 0.34, tz + 0.48), (su + 0.235, tv0 + 0.34, tz + 0.48),
                (su + 0.225, tv0 + 0.26, tz + 0.93), (su - 0.225, tv0 + 0.26, tz + 0.93),
                (su - 0.235, tv0 + 0.40, tz + 0.48), (su + 0.235, tv0 + 0.40, tz + 0.48),
                (su + 0.225, tv0 + 0.31, tz + 0.93), (su - 0.225, tv0 + 0.31, tz + 0.93),
            ]
            vs_b = [bm_sb.verts.new(to_world(*pt)) for pt in pts_b]
            for idxs in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (2, 6, 7, 3), (1, 5, 6, 2), (3, 7, 4, 0)):
                bm_sb.faces.new([vs_b[i] for i in idxs])
            # Dark side armrests & stanchions (strictly clear >= 8mm of seat_burgundy su +- 0.24!)
            for ds in (-0.275, 0.275):
                mb.box("steel_dark", su + ds - 0.022, su + ds + 0.022, tv0 + 0.32, tv0 + 0.74, tz + 0.008, tz + 0.62)
                mb.box("walnut_wood", su + ds - 0.028, su + ds + 0.028, tv0 + 0.32, tv0 + 0.76, tz + 0.628, tz + 0.658)
    # Warm recessed acoustic ceiling LED strips & HVAC diffusers in HAMP 1144
    for tv in (-19.0, -22.5, -26.0, -29.5):
        led_bar(-24.2, -10.2, tv - 0.10, tv + 0.10, CEIL_H)
    for du in (-21.0, -13.5):
        for dv in (-21.0, -27.5):
            hvac_diffuser(du, dv, CEIL_H)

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
        tz = (5 - tier) * 0.15 + 0.048
        mb.box("carpet_gray", -4.0, 10.0, tv0 + 0.008, tv0 + 1.142, 0.048, tz)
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
            # EAPS Main Office (2169) & Illuminated Corridor Mineral/Fossil Display Cases (solid walnut back + glass front/sides -> 0 blocked glass!)
            for du in (-2.0, 3.0, 8.0):
                mb.box("walnut_wood", du - 1.1, du + 1.1, 21.65, 22.10, zf + 0.01, zf + 0.82)
                mb.box("walnut_wood", du - 1.1, du + 1.1, 22.02, 22.10, zf + 0.83, zf + 2.15)
                mb.box("glass", du - 1.05, du + 1.05, 21.66, 21.69, zf + 0.83, zf + 2.15)
                mb.box("glass", du - 1.08, du - 1.05, 21.70, 22.00, zf + 0.83, zf + 2.15)
                mb.box("glass", du + 1.05, du + 1.08, 21.70, 22.00, zf + 0.83, zf + 2.15)
                mb.box("walnut_wood", du - 1.1, du + 1.1, 21.65, 22.10, zf + 2.16, zf + 2.28)
                mb.cyl_z("gold_purdue", du - 0.45, 21.86, 0.16, zf + 0.86, zf + 1.28, segs=8)
                mb.cyl_z("limestone", du + 0.45, 21.86, 0.18, zf + 0.86, zf + 1.35, segs=7)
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
            # INT-R04-1: Continuous dark rubber cove baseboard sealing the exterior window wall seam + dense lounge/study furnishing + sustainability display board!
            mb.box("carpet_gray", -4.4, 12.6, 2.695, 13.0, zf + 0.008, zf + 0.024)
            # Continuous dark charcoal rubber cove baseboard + door threshold along entire F2 exterior Green Roof window wall (0 brick peeking & 0 coplanar!)
            mb.box("baseboard", -4.55, 4.56, 2.712, 2.734, zf + 0.028, zf + 0.145)
            mb.box("baseboard", 6.84, 22.50, 2.712, 2.734, zf + 0.028, zf + 0.145)
            mb.box("baseboard", -4.55, 4.56, 2.692, 2.708, zf + 0.028, zf + 0.051)
            mb.box("baseboard", 6.84, 22.50, 2.692, 2.708, zf + 0.028, zf + 0.051)
            mb.box("alum_bronze", 4.62, 6.78, 2.66, 2.734, zf + 0.028, zf + 0.044)
            # Framed M. Katherine Banks Green Roof Laboratory Sustainability Display Board on right wall pier (u=7.25..8.85) + walnut slat feature on left pier!
            mb.box("alum_bronze", 7.20, 8.90, 2.714, 2.748, zf + 1.12, zf + 2.34)
            mb.sign_panel("sign_greenroof", 7.26, 8.84, 2.754, 2.754, zf + 1.18, zf + 2.28, '+v')
            mb.box("oak_wood", 7.15, 8.95, 2.714, 2.94, zf + 0.88, zf + 0.93)
            # Left wall pier warm oak vertical acoustic slat accent + Purdue sustainability sign
            for su_sl in range(9):
                slu = 2.42 + su_sl * 0.15
                mb.box("oak_wood", slu, slu + 0.075, 2.714, 2.745, zf + 0.155, zf + 3.16)
            # 1) Left-Center Foreground Lounge Seating Cluster (warm woven area rug, 2-seat sculpted green sofa, 2 Swanlund armchairs, oak coffee table w/ laptop & binders!)
            mb.box("lounge_rug", 1.15, 4.55, 4.75, 8.15, zf + 0.029, zf + 0.037)
            # 2-Seat Modern Green Upholstered Lounge Sofa at (u=1.82, v=6.45) facing +u
            zb_s = zf + 0.039
            for (lsu, lsv) in ((1.52, 5.65), (2.12, 5.65), (1.52, 7.25), (2.12, 7.25)):
                mb.cyl_z("oak_wood", lsu, lsv, 0.026, zb_s + 0.004, zb_s + 0.16, segs=10)
            mb.box("chair_green", 1.44, 2.20, 5.56, 7.34, zb_s + 0.165, zb_s + 0.44)   # sofa seat cushion base
            mb.box("chair_green", 1.44, 1.66, 5.56, 7.34, zb_s + 0.445, zb_s + 0.84)   # sofa backrest
            mb.box("chair_green", 1.44, 2.20, 5.44, 5.555, zb_s + 0.165, zb_s + 0.64)  # south armrest
            mb.box("chair_green", 1.44, 2.20, 7.345, 7.46, zb_s + 0.165, zb_s + 0.64)  # north armrest
            # 2 Sculpted Curved Green Armchairs completing the central conversation cluster
            add_tub_armchair(3.75, 5.30, zf + 0.037, face_ang=2.55)
            add_tub_armchair(3.75, 7.55, zf + 0.037, face_ang=-2.55)
            # Low Warm Oak & Dark-Steel Coffee Table on the area rug w/ open laptop & architectural binders
            mb.box("oak_wood", 2.52, 3.24, 5.88, 7.02, zb_s + 0.42, zb_s + 0.46)
            for (cu_l, cv_l) in ((2.60, 5.96), (3.16, 5.96), (2.60, 6.94), (3.16, 6.94)):
                mb.box("steel_dark", cu_l - 0.022, cu_l + 0.022, cv_l - 0.022, cv_l + 0.022, zb_s + 0.004, zb_s + 0.416)
            mb.box("steel_dark", 2.74, 3.04, 6.12, 6.38, zb_s + 0.465, zb_s + 0.482)
            mb.box("screen_dark", 2.74, 2.78, 6.12, 6.38, zb_s + 0.484, zb_s + 0.67)
            mb.box("accent_teal", 2.76, 3.04, 6.56, 6.84, zb_s + 0.465, zb_s + 0.495)
            mb.box("laminate_white", 2.79, 3.01, 6.59, 6.81, zb_s + 0.499, zb_s + 0.518)
            # 2) Right-Center Collaborative Oak Study Table (u=6.7..9.1, v=4.9..6.0) + 6 Contoured Ergo Chairs + 2 Laptops!
            tu_c, tv_c = 7.90, 5.45
            mb.box("oak_wood", tu_c - 1.20, tu_c + 1.20, tv_c - 0.58, tv_c + 0.58, zf + 0.72, zf + 0.77)
            mb.box("steel_dark", tu_c - 1.02, tu_c - 0.94, tv_c - 0.46, tv_c + 0.46, zf + 0.028, zf + 0.715)
            mb.box("steel_dark", tu_c + 0.94, tu_c + 1.02, tv_c - 0.46, tv_c + 0.46, zf + 0.028, zf + 0.715)
            mb.box("alum_bronze", tu_c - 0.32, tu_c + 0.32, tv_c - 0.04, tv_c + 0.04, zf + 0.774, zf + 0.792)  # power/data grommet strip
            for lap_u in (tu_c - 0.72, tu_c + 0.68):
                mb.box("steel_dark", lap_u - 0.17, lap_u + 0.17, tv_c - 0.38, tv_c - 0.12, zf + 0.775, zf + 0.795)
                mb.box("screen_dark", lap_u - 0.17, lap_u + 0.17, tv_c - 0.12, tv_c - 0.08, zf + 0.796, zf + 1.02)
            for cu_c in (tu_c - 0.75, tu_c, tu_c + 0.75):
                add_ergo_chair(cu_c, tv_c - 0.86, zf + 0.02, face_dir='+v', seat_mat="chair_black")
                add_ergo_chair(cu_c, tv_c + 0.86, zf + 0.02, face_dir='-v', seat_mat="chair_black")
            # Additional perimeter armchair clusters (far-left & far-right wings for full cutaway density)
            for (lu, lv, ang) in ((-2.4, 5.2, 0.8), (-0.4, 5.2, 2.3), (-2.4, 7.8, -0.8), (-0.4, 7.8, -2.3),
                                  (10.6, 5.2, 2.3), (10.6, 7.8, -2.3)):
                add_tub_armchair(lu, lv, zf + 0.024, face_ang=ang)
            mb.cyl_z("laminate_white", -1.4, 6.5, 0.56, zf + 0.44, zf + 0.48, segs=24)
            mb.cyl_z("steel_dark", -1.4, 6.5, 0.04, zf + 0.06, zf + 0.44, segs=10)
            mb.cyl_z("steel_dark", -1.4, 6.5, 0.24, zf + 0.028, zf + 0.06, segs=16)
            for (tu, tv) in ((0.2, 10.7), (6.8, 10.6), (10.2, 10.6)):
                mb.box("oak_wood", tu - 1.15, tu + 1.15, tv - 0.58, tv + 0.58, zf + 0.72, zf + 0.77)
                mb.box("steel_dark", tu - 0.96, tu - 0.88, tv - 0.46, tv + 0.46, zf + 0.028, zf + 0.715)
                mb.box("steel_dark", tu + 0.88, tu + 0.96, tv - 0.46, tv + 0.46, zf + 0.028, zf + 0.715)
                mb.box("steel_dark", tu - 0.45, tu - 0.10, tv - 0.14, tv + 0.12, zf + 0.775, zf + 0.795)
                mb.box("screen_dark", tu - 0.45, tu - 0.10, tv + 0.10, tv + 0.14, zf + 0.796, zf + 1.02)
                add_ergo_chair(tu - 0.50, tv - 0.86, zf + 0.02, face_dir='+v', seat_mat="chair_black")
                add_ergo_chair(tu + 0.50, tv - 0.86, zf + 0.02, face_dir='+v', seat_mat="chair_black")
                add_ergo_chair(tu - 0.50, tv + 0.86, zf + 0.02, face_dir='-v', seat_mat="chair_black")
                add_ergo_chair(tu + 0.50, tv + 0.86, zf + 0.02, face_dir='-v', seat_mat="chair_black")
            # Lush sculpted indoor ficus plants flanking the Green Roof terrace doors & sustainability display board
            for pu in (4.05, 9.15):
                add_indoor_ficus(pu, 3.22, zf + 0.024)
            led_bar(-3.5, 11.5, 5.8, 6.0, zc)
            led_bar(-3.5, 11.5, 9.8, 10.0, zc)
            hvac_diffuser(0.5, 7.5, zc); hvac_diffuser(8.5, 7.5, zc)
            # Also light & furnish Zone F mid-south & Zone C Floor 2 Engineering Design Studio (zero dark zones in cutaway_f2!)
            for (lu, lv) in ((-4.5, 17.0), (5.5, 17.0), (16.5, 12.0), (16.5, 17.0)):
                add_desk(lu, lv, zf, 2.2, 0.85, "oak_wood", -1, 'v')
                led_bar(lu - 2.4, lu + 2.4, lv - 0.10, lv + 0.10, zc)
            for (tu, tv) in ((-21.5, -10.0), (-21.5, -3.5), (-14.5, -10.0), (-14.5, -3.5)):
                mb.box("laminate_white", tu - 1.8, tu + 1.8, tv - 0.75, tv + 0.75, zf + 0.72, zf + 0.77)
                mb.box("steel_dark", tu - 1.6, tu - 1.5, tv - 0.65, tv + 0.65, zf + 0.012, zf + 0.715)
                mb.box("steel_dark", tu + 1.5, tu + 1.6, tv - 0.65, tv + 0.65, zf + 0.012, zf + 0.715)
                led_bar(tu - 2.0, tu + 2.0, tv - 0.10, tv + 0.10, zc)
        elif fl == 3:
            # 4th-Floor Executive Conference Room directly behind the 4 upper SW portal windows (Zone C F3!)
            mb.box("carpet_gray", -26.4, -12.0, -14.8, 1.2, zf + 0.008, zf + 0.024)
            mb.box("walnut_wood", -21.5, -16.5, -10.5, -1.5, zf + 0.72, zf + 0.78)
            mb.box("steel_dark", -20.6, -17.4, -9.5, -2.5, zf + 0.028, zf + 0.715)
            for sv in (-9.2, -7.4, -5.6, -3.8, -2.0):
                add_ergo_chair(-22.2, sv, zf + 0.02, face_dir='+u', seat_mat="chair_black")
                add_ergo_chair(-15.8, sv, zf + 0.02, face_dir='-u', seat_mat="chair_black")
            led_bar(-23.0, -15.0, -8.5, -8.3, zc)
            led_bar(-23.0, -15.0, -3.5, -3.3, zc)
            # Also partition & furnish Floor 3 Central Zone F Grad Research Studios (eliminates dark F3 central cavern!)
            int_wall('u', -1.0, 2.6, 22.0, zf, zc, doors=((11.0, 12.6),))
            int_wall('u', 10.5, 2.6, 22.0, zf, zc, doors=((11.0, 12.6),))
            for (lu, lv) in ((-6.8, 8.0), (-6.8, 16.5), (4.8, 8.0), (4.8, 16.5), (16.5, 8.0), (16.5, 16.5)):
                add_desk(lu, lv, zf, 2.4, 0.90, "oak_wood", -1, 'v')
                led_bar(lu - 2.6, lu + 2.6, lv - 0.12, lv + 0.12, zc)

        # Zone D Upper Floors (F1, F2, F3):
        if fl >= 1:
            int_wall('u', -9.4, -44.0, -16.2, zf, zc, doors=((-22.0, -20.2), (-30.0, -28.2), (-38.0, -36.2)))
            int_wall('v', -44.2, -9.4, 23.4, zf, zc, doors=((0.0, 1.6), (8.0, 9.6), (16.0, 17.6)))
            int_wall('v', -41.0, -5.2, 23.4, zf, zc, doors=((2.0, 3.6), (10.0, 11.6), (18.0, 19.6)))
            if fl == 2:
                # HAMP 3144 — 60-Station Purdue ITaP Computer Lab (realistic packed-PNG CAD displays, keyboards/mice & contoured ergo chairs!)
                int_wall('v', -16.6, -25.8, -9.4, zf, zc, doors=((-12.5, -10.8),))
                int_wall('v', -33.6, -25.8, -9.4, zf, zc, doors=((-12.5, -10.8),))
                mb.sign_panel("sign_lecture", -20.5, -15.5, -16.78, -16.78, zf + 1.25, zf + 2.85, '-v')
                add_desk(-18.0, -17.6, zf, 2.0, 0.75, "oak_wood", -1, 'v')
                for row in range(6):
                    rv = -19.8 - row * 2.25
                    mb.box("laminate_white", -24.6, -10.6, rv - 0.42, rv + 0.42, zf + 0.72, zf + 0.76)
                    for su in (-23.8, -19.5, -15.2, -11.4):
                        mb.box("steel_dark", su - 0.04, su + 0.04, rv - 0.36, rv + 0.36, zf + 0.012, zf + 0.715)
                    for st in range(10):
                        su = -24.0 + st * 1.42
                        mb.box("steel_dark", su - 0.04, su + 0.04, rv + 0.14, rv + 0.22, zf + 0.765, zf + 0.86)
                        mb.box("screen_dark", su - 0.26, su + 0.26, rv + 0.14, rv + 0.19, zf + 0.85, zf + 1.18)
                        mb.quad_3d("sign_pc", (su - 0.23, rv + 0.132, zf + 0.88), (su + 0.23, rv + 0.132, zf + 0.88),
                                   (su + 0.23, rv + 0.132, zf + 1.15), (su - 0.23, rv + 0.132, zf + 1.15), uv_rect=True)
                        mb.box("steel_dark", su - 0.18, su + 0.16, rv - 0.24, rv - 0.08, zf + 0.765, zf + 0.785)
                        mb.box("steel_dark", su + 0.20, su + 0.27, rv - 0.20, rv - 0.11, zf + 0.765, zf + 0.785)
                        add_ergo_chair(su, rv - 0.62, zf, face_dir='+v', seat_mat="chair_black")
                    led_bar(-24.4, -10.8, rv - 0.08, rv + 0.08, zc)
                hvac_diffuser(-21.0, -24.0, zc); hvac_diffuser(-14.0, -24.0, zc)
                for rv in (-38.5, -47.2):
                    add_desk(-18.0, rv, zf, 2.4, 0.85, "oak_wood", 1, 'v')
                    led_bar(-23.5, -12.0, rv - 0.10, rv + 0.10, zc)
            else:
                for rv in (-21.0, -27.5, -36.0, -47.5):
                    add_desk(-18.0, rv, zf, 2.4, 0.85, "oak_wood", 1, 'v')
                    led_bar(-23.0, -12.0, rv - 0.10, rv + 0.10, zc)
            for cu in (-4.0, 4.0, 12.0, 20.0):
                led_bar(cu - 2.2, cu + 2.2, -42.7, -42.5, zc)
            for cv in (-36.0, -28.0, -20.0):
                led_bar(-7.9, -7.7, cv - 1.8, cv + 1.8, zc)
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
    #     Covers ALL 4 floors, ALL corridors & ALL wing zones so ZERO dark caverns appear!
    # =====================================================================
    native_lights = [
        # Ground Floor Hero Rooms & Corridors
        ("HAMP_Light_WoodCommons_A", -19.0, -7.0, 6.80, 5.0, 6.0, 420.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_WoodCommons_B", -14.5, -4.0, 6.80, 4.5, 6.0, 360.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_Swanlund", -0.5, -11.5, 3.05, 4.5, 4.5, 240.0, (1.0, 0.96, 0.88)),
        ("HAMP_Light_Lab1", 0.5, -2.0, 3.05, 4.8, 4.2, 260.0, (1.0, 0.97, 0.92)),
        ("HAMP_Light_ConnerLab2_A", 9.8, -14.0, 3.05, 4.5, 5.5, 300.0, (1.0, 0.97, 0.92)),
        ("HAMP_Light_ConnerLab2_B", 9.8, -6.5, 3.05, 4.5, 5.0, 260.0, (1.0, 0.97, 0.92)),
        ("HAMP_Light_HighBay_A", 20.5, -8.5, 6.45, 7.0, 8.0, 650.0, (1.0, 0.97, 0.93)),
        ("HAMP_Light_HighBay_B", 29.0, -8.5, 6.45, 7.0, 8.0, 650.0, (1.0, 0.97, 0.93)),
        ("HAMP_Light_1144_Front", -17.0, -21.0, 3.05, 8.0, 4.0, 320.0, (1.0, 0.95, 0.88)),
        ("HAMP_Light_1144_Rear", -17.0, -28.0, 3.05, 8.0, 4.0, 300.0, (1.0, 0.95, 0.88)),
        ("HAMP_Light_G_ZoneD_SW", -18.0, -42.5, 3.05, 10.0, 12.0, 420.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_G_SW_Alcove", -7.2, -31.0, 3.05, 3.0, 14.0, 260.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_G_ZoneD_SE", 8.0, -43.0, 3.05, 20.0, 10.0, 520.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_G_ZoneF", 5.0, 13.0, 3.05, 18.0, 12.0, 520.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_Corridor_G", -14.2, 16.0, 3.05, 2.0, 14.0, 220.0, (1.0, 0.96, 0.90)),
        # Floor 1 (z = 4.00..7.22) — Full Wing & Corridor Coverage
        ("HAMP_Light_F1_ZoneF", 5.0, 12.0, 7.05, 20.0, 12.0, 580.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_F1_ZoneD_SE", 8.0, -42.5, 7.05, 22.0, 10.0, 520.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_F1_ZoneD_SW", -17.0, -34.0, 7.05, 10.0, 18.0, 480.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_Corridor_F1", -14.2, 16.0, 7.05, 2.0, 14.0, 220.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_StairNE_F1", 25.8, 29.4, 7.20, 3.2, 3.2, 240.0, (1.0, 0.96, 0.90)),
        # Floor 2 (z = 8.00..11.22) — HAMP 3144, Green Roof Lounge, Zone C Studio, Zone D SE & Zone A
        ("HAMP_Light_3144_A", -17.5, -22.0, 11.05, 8.0, 4.5, 340.0, (1.0, 0.97, 0.93)),
        ("HAMP_Light_3144_B", -17.5, -28.5, 11.05, 8.0, 4.5, 320.0, (1.0, 0.97, 0.93)),
        ("HAMP_Light_GreenRoofLounge", 4.5, 8.0, 11.05, 10.0, 6.0, 360.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_F2_ZoneC", -17.0, -7.0, 11.05, 10.0, 10.0, 460.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_F2_ZoneD_SE", 8.0, -42.5, 11.05, 22.0, 10.0, 520.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_F2_ZoneF", 6.0, 16.0, 11.05, 16.0, 8.0, 420.0, (1.0, 0.96, 0.90)),
        # Floor 3 (z = 12.00..15.22) — Executive Conf Room, Central Grad Studios, SE L-Wing & Corridors
        ("HAMP_Light_Conf_F3", -18.5, -6.5, 15.05, 9.0, 10.0, 480.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_F3_ZoneF", 5.0, 12.0, 15.05, 20.0, 12.0, 620.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_F3_ZoneD_SE", 8.0, -42.5, 15.05, 22.0, 10.0, 540.0, (1.0, 0.96, 0.90)),
        ("HAMP_Light_F3_ZoneD_SW", -17.0, -34.0, 15.05, 10.0, 18.0, 480.0, (1.0, 0.96, 0.90)),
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
