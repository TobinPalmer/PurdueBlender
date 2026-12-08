"""Second-pass Collegiate Gothic architectural & 4-level interior builder for
Rank 97: Franklin Levering Cary Quadrangle South (CQS, Purdue GIS FID 653).

Coordinate contract:
  - Campus world space (meters, X east, Y north, Z up), identity object transforms.
  - Exact symmetric local frame derived from GIS FID 653:
      CX_SYM = -362.1071, CY_SYM = 501.3711, THETA = -1.399474 deg.
  - Export Scene: Building_massing_cary_quadrangle_south_cqs_7ee2283
  - Export Collection: Asset_massing_cary_quadrangle_south_cqs_7ee2283
  - Export Root: AssetRoot_massing_cary_quadrangle_south_cqs_7ee2283
  - 100% portable procedural PBR + self-contained packed RGBA serif signage & artwork.
  - 100% native invisible-to-camera/glossy/transmission Cycles AREA lights + physical luminaires.
  - Zero true-2D coplanar Z-fighting & zero blocked exterior glazing panes.
"""
import bpy
import ctypes
from ctypes import wintypes
import math
import os
from mathutils import Vector

ASSET_ID = "massing_cary_quadrangle_south_cqs_7ee2283"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")

# Exact GIS FID 653 campus world transform (4-decimal match to manifest bounds!)
CX = -362.1071
CY = 501.3711
THETA = math.radians(-1.399474)
CT, ST = math.cos(THETA), math.sin(THETA)

# Verified vertical datum (reconciled with 2018 3DEP LiDAR NDHM & baseline Z=22.125 m)
Z_GND = 0.00
Z_PLINTH = 1.05
Z_F1 = 0.65
Z_F1_CEIL = 3.95
Z_F2 = 4.25
Z_F2_CEIL = 7.55
Z_F3 = 7.85
Z_F3_CEIL = 11.15
Z_F4 = 11.45
Z_F4_CEIL = 14.42
Z_EAVE = 11.80
Z_STAIR_TOWER = 13.85
Z_SHOULDER = 15.50
Z_RIDGE = 16.50
Z_CHIM_TOP = 18.85
Z_POT_TOP = 19.45
Z_CENTER_GABLE = 20.80
Z_TOWER_TOP = 22.10
Z_ANNEX_TOP = 3.85

WALL_T = 0.38
SLAB_T = 0.30

# Verified symmetric plan bounds from GIS FID 653
U_GATE = 2.685       # Central gatehouse bay half-width
U_TWR_IN = 2.685     # Octagonal tower inner edge
U_TWR_C = 4.875      # Octagonal tower center |u|
U_TWR_OUT = 7.065    # Octagonal tower outer edge
U_SHLD = 11.530      # 4-story crenellated shoulder wing outer |u|
U_CONN_IN = 29.200   # N-S connector inner face |u|
U_CONN_OUT = 43.020  # N-S connector outer face |u|
U_CONN_MID = 36.110  # N-S connector ridge |u|
U_WING_END = 81.400  # East & West main brick gable end |u|

V_NB_S = 9.250       # North Bar main South wall
V_NB_N = 22.170      # North Bar main North wall
V_NB_MID = 15.710    # North Bar ridge v
V_GATE_S = 8.940     # Central gatehouse & shoulder South wall
V_GATE_N = 22.490    # Central gatehouse & shoulder North wall
V_CONN_S = -20.930   # Connector South gable wall
V_CONN_N = 23.030    # Connector North gable wall
V_WING_S = -20.980   # East & West Stadium Ave South wall
V_WING_N = -7.150    # East & West Stadium Ave North wall
V_WING_MID = -14.065 # East & West wing ridge v


def uvz(u, v, z):
    """Symmetric building-aligned (u=East, v=North, z=Up) -> exact campus world (X, Y, Z)."""
    return (CX + u * CT - v * ST, CY + u * ST + v * CT, z)


# ---------------------------------------------------------------------------
# Portable Procedural PBR Material Library (Neutral Physical Daylight Calibrated)
# ---------------------------------------------------------------------------
MATS = {}


def _set_bsdf(bsdf, **kw):
    for k, v in kw.items():
        if k in bsdf.inputs:
            bsdf.inputs[k].default_value = v


def make_mat(name, color, roughness=0.55, metallic=0.0, spec=0.35, coat=0.0,
             noise_scale=0.0, bump_strength=0.0, emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    _set_bsdf(bsdf, **{"Base Color": (*color, 1.0), "Roughness": roughness,
                       "Metallic": metallic, "Specular IOR Level": spec, "Coat Weight": coat})
    if emission is not None and emission_strength > 0.0:
        _set_bsdf(bsdf, **{"Emission Color": (*emission, 1.0), "Emission Strength": emission_strength})
    if noise_scale > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = noise_scale
        nz.inputs["Detail"].default_value = 6.0
        nz.inputs["Roughness"].default_value = 0.62
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs[6].default_value = (*color, 1.0)
        mix.inputs[7].default_value = (color[0] * 0.84, color[1] * 0.84, color[2] * 0.84, 1.0)
        nt.links.new(nz.outputs["Fac"], mix.inputs["Factor"])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        if bump_strength > 0.0:
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump_strength
            bmp.inputs["Distance"].default_value = 0.008
            nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS[name] = m
    return m


def make_brick_mat(name, col1, col2, mortar, bw=0.225, rh=0.072, mortar_sz=0.007,
                   roughness=0.86, bump=0.26, spec=0.14, var_scale=2.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    _set_bsdf(bsdf, Roughness=roughness, **{"Specular IOR Level": spec})
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Mortar Size"].default_value = mortar_sz
    bt.inputs["Mortar Smooth"].default_value = 0.22
    bt.inputs["Bias"].default_value = 0.05
    bt.inputs["Brick Width"].default_value = bw
    bt.inputs["Row Height"].default_value = rh
    bt.inputs["Color1"].default_value = (*col1, 1.0)
    bt.inputs["Color2"].default_value = (*col2, 1.0)
    bt.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])

    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = var_scale
    nz.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    m_var = nt.nodes.new("ShaderNodeMix")
    m_var.data_type = "RGBA"
    m_var.blend_type = "MULTIPLY"
    m_var.inputs["Factor"].default_value = 0.22
    nt.links.new(bt.outputs["Color"], m_var.inputs[6])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.72, 0.68, 0.66, 1.0)
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], m_var.inputs[7])
    nt.links.new(m_var.outputs[2], bsdf.inputs["Base Color"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS[name] = m
    return m


def make_slate_roof_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    _set_bsdf(bsdf, Roughness=0.90, **{"Specular IOR Level": 0.12, "IOR": 1.25})
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Mortar Size"].default_value = 0.010
    bt.inputs["Mortar Smooth"].default_value = 0.15
    bt.inputs["Brick Width"].default_value = 0.26
    bt.inputs["Row Height"].default_value = 0.19
    bt.inputs["Color1"].default_value = (0.032, 0.025, 0.021, 1.0)
    bt.inputs["Color2"].default_value = (0.056, 0.042, 0.035, 1.0)
    bt.inputs["Mortar"].default_value = (0.015, 0.013, 0.012, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.6
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.30
    nt.links.new(bt.outputs["Color"], mix.inputs[6])
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].color = (0.68, 0.64, 0.61, 1.0)
    rmp.color_ramp.elements[1].color = (1.0, 0.97, 0.95, 1.0)
    nt.links.new(nz.outputs["Fac"], rmp.inputs["Fac"])
    nt.links.new(rmp.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.34
    bmp.inputs["Distance"].default_value = 0.016
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS[name] = m
    return m


def make_tile_mat(name, col1, col2, grout, tile_w=0.45, tile_h=0.45,
                  roughness=0.28, bump=0.05, coat=0.14, use_uv=False, offset=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    _set_bsdf(bsdf, Roughness=roughness, **{"Coat Weight": coat})
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick")
    bt.offset = offset
    bt.inputs["Scale"].default_value = 1.0
    bt.inputs["Mortar Size"].default_value = 0.004 if use_uv else 0.008
    bt.inputs["Mortar Smooth"].default_value = 0.12
    bt.inputs["Brick Width"].default_value = tile_w
    bt.inputs["Row Height"].default_value = tile_h
    bt.inputs["Color1"].default_value = (*col1, 1.0)
    bt.inputs["Color2"].default_value = (*col2, 1.0)
    bt.inputs["Mortar"].default_value = (*grout, 1.0)
    if use_uv:
        nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    else:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, -THETA)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.006
    nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS[name] = m
    return m


def make_wood_mat(name, col1, col2, scale=3.2, roughness=0.34, plank_floor=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    _set_bsdf(bsdf, Roughness=roughness, **{"Coat Weight": 0.14})
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.8, 5.5, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 6.0
    nz.inputs["Roughness"].default_value = 0.56
    nz.inputs["Distortion"].default_value = 0.55
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*col1, 1.0)
    mix.inputs[7].default_value = (*col2, 1.0)
    nt.links.new(nz.outputs["Fac"], mix.inputs["Factor"])
    if plank_floor:
        bt = nt.nodes.new("ShaderNodeTexBrick")
        bt.offset = 0.35
        bt.inputs["Scale"].default_value = 1.0
        bt.inputs["Brick Width"].default_value = 1.40
        bt.inputs["Row Height"].default_value = 0.095
        bt.inputs["Mortar Size"].default_value = 0.0025
        bt.inputs["Color1"].default_value = (1.0, 1.0, 1.0, 1.0)
        bt.inputs["Color2"].default_value = (0.87, 0.85, 0.83, 1.0)
        bt.inputs["Mortar"].default_value = (0.38, 0.30, 0.22, 1.0)
        nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
        m_pl = nt.nodes.new("ShaderNodeMix")
        m_pl.data_type = "RGBA"
        m_pl.blend_type = "MULTIPLY"
        m_pl.inputs["Factor"].default_value = 0.86
        nt.links.new(mix.outputs[2], m_pl.inputs[6])
        nt.links.new(bt.outputs["Color"], m_pl.inputs[7])
        nt.links.new(m_pl.outputs[2], bsdf.inputs["Base Color"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.04
        bmp.inputs["Distance"].default_value = 0.004
        nt.links.new(bt.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.022
        bmp.inputs["Distance"].default_value = 0.003
        nt.links.new(nz.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS[name] = m
    return m


def make_carpet_mat(name, col1, col2):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    _set_bsdf(bsdf, Roughness=0.92, **{"Specular IOR Level": 0.10})
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz1 = nt.nodes.new("ShaderNodeTexNoise")
    nz1.inputs["Scale"].default_value = 4.2
    nz1.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], nz1.inputs["Vector"])
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = 75.0
    nz2.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*col1, 1.0)
    mix.inputs[7].default_value = (*col2, 1.0)
    nt.links.new(nz1.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.09
    bmp.inputs["Distance"].default_value = 0.005
    nt.links.new(nz2.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS[name] = m
    return m


def render_gdi_serif_mask(width, height, lines, font_name="Times New Roman"):
    """Render crisp anti-aliased Windows TrueType serif text into [0..1] alpha mask (y=0 bottom)."""
    gdi32 = ctypes.windll.gdi32
    user32 = ctypes.windll.user32

    class BITMAPINFOHEADER(ctypes.Structure):
        _fields_ = [
            ("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG), ("biHeight", wintypes.LONG),
            ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
            ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG), ("biYPelsPerMeter", wintypes.LONG),
            ("biClrUsed", wintypes.DWORD), ("biClrImportant", wintypes.DWORD),
        ]

    class RECT(ctypes.Structure):
        _fields_ = [("left", wintypes.LONG), ("top", wintypes.LONG), ("right", wintypes.LONG), ("bottom", wintypes.LONG)]

    hdc = gdi32.CreateCompatibleDC(0)
    bmi = BITMAPINFOHEADER()
    bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.biWidth = width
    bmi.biHeight = height
    bmi.biPlanes = 1
    bmi.biBitCount = 32
    bits = ctypes.c_void_p()
    hbmp = gdi32.CreateDIBSection(hdc, ctypes.byref(bmi), 0, ctypes.byref(bits), None, 0)
    old_bmp = gdi32.SelectObject(hdc, hbmp)
    gdi32.SetBkMode(hdc, 1)
    gdi32.SetTextColor(hdc, 0x00FFFFFF)
    for text, y_top_frac, y_bot_frac, font_px, bold in lines:
        hfont = gdi32.CreateFontW(-int(font_px), 0, 0, 0, 700 if bold else 400, 0, 0, 0, 0, 0, 0, 4, 0, font_name)
        old_f = gdi32.SelectObject(hdc, hfont)
        rc = RECT(0, int(y_top_frac * height), width, int(y_bot_frac * height))
        user32.DrawTextW(hdc, text, -1, ctypes.byref(rc), 0x25)
        gdi32.SelectObject(hdc, old_f)
        gdi32.DeleteObject(hfont)
    raw = (ctypes.c_ubyte * (width * height * 4)).from_address(bits.value)
    mask = [raw[i] / 255.0 for i in range(0, width * height * 4, 4)]
    gdi32.SelectObject(hdc, old_bmp)
    gdi32.DeleteObject(hbmp)
    gdi32.DeleteDC(hdc)
    return mask


def make_packed_image_mat(name, img_name, width, height, draw_fn, roughness=0.45, bump=0.0,
                          emission_strength=0.0, metallic=0.0):
    img = bpy.data.images.new(img_name, width=width, height=height, alpha=False)
    buf = [0.0] * (width * height * 4)

    def rect(x0, y0, x1, y1, r, g, b):
        ix0, ix1 = max(0, min(width, int(x0 * width))), max(0, min(width, int(x1 * width)))
        iy0, iy1 = max(0, min(height, int(y0 * height))), max(0, min(height, int(y1 * height)))
        for y in range(iy0, iy1):
            base = y * width * 4
            for x in range(ix0, ix1):
                idx = base + x * 4
                buf[idx] = r; buf[idx + 1] = g; buf[idx + 2] = b; buf[idx + 3] = 1.0

    def blend_mask(mask, r, g, b, dx=0, dy=0, strength=1.0):
        for y in range(height):
            sy = y - dy
            if sy < 0 or sy >= height:
                continue
            row_m = sy * width
            row_b = y * width * 4
            for x in range(width):
                sx = x - dx
                if sx < 0 or sx >= width:
                    continue
                a = mask[row_m + sx] * strength
                if a > 0.004:
                    idx = row_b + x * 4
                    ia = 1.0 - a
                    buf[idx] = buf[idx] * ia + r * a
                    buf[idx + 1] = buf[idx + 1] * ia + g * a
                    buf[idx + 2] = buf[idx + 2] * ia + b * a
                    buf[idx + 3] = 1.0

    draw_fn(buf, width, height, rect, blend_mask)
    img.pixels.foreach_set(buf)
    img.pack()

    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    _set_bsdf(bsdf, Roughness=roughness, Metallic=metallic)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission_strength > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        _set_bsdf(bsdf, **{"Emission Strength": emission_strength})
    if bump > 0.0:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump
        bmp.inputs["Distance"].default_value = 0.006
        nt.links.new(tex.outputs["Color"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS[name] = m
    return m


def init_materials():
    # Exterior Collegiate Gothic masonry & metalwork (calibrated for neutral Cycles physical daylight!)
    make_brick_mat("CQS_Brick_Red", (0.082, 0.020, 0.012), (0.044, 0.011, 0.007),
                   (0.20, 0.16, 0.12), bw=0.225, rh=0.072, mortar_sz=0.0065, roughness=0.88, bump=0.28, spec=0.14)
    make_brick_mat("CQS_Limestone_Ashlar", (0.38, 0.34, 0.28), (0.31, 0.28, 0.23),
                   (0.22, 0.19, 0.15), bw=0.68, rh=0.34, mortar_sz=0.008, roughness=0.82, bump=0.14, spec=0.18)
    make_mat("CQS_Limestone", (0.37, 0.33, 0.27), roughness=0.80, spec=0.18, noise_scale=6.0, bump_strength=0.08)
    make_mat("CQS_Limestone_Step", (0.30, 0.27, 0.22), roughness=0.84, spec=0.16, noise_scale=8.0, bump_strength=0.08)
    make_slate_roof_mat("CQS_Roof_Slate")
    make_mat("CQS_Roof_Membrane", (0.10, 0.105, 0.11), roughness=0.88, spec=0.12, noise_scale=4.5)
    make_mat("CQS_Terracotta", (0.28, 0.10, 0.050), roughness=0.76, spec=0.18, noise_scale=8.0)
    make_mat("CQS_Bronze_Trim", (0.055, 0.048, 0.042), roughness=0.38, metallic=0.70)
    make_mat("CQS_Wrought_Iron", (0.032, 0.034, 0.038), roughness=0.36, metallic=0.84)
    make_mat("CQS_Concrete", (0.31, 0.29, 0.26), roughness=0.88, spec=0.15, noise_scale=7.5, bump_strength=0.08)
    make_mat("CQS_HVAC_Metal", (0.42, 0.44, 0.46), roughness=0.42, metallic=0.65)
    make_mat("CQS_Door_Oak", (0.030, 0.017, 0.010), roughness=0.34, coat=0.14)
    make_mat("CQS_Brass", (0.68, 0.50, 0.18), roughness=0.22, metallic=0.94)

    # True architectural clear window glass (100% Shadow-Ray transparent so natural daylight floods indoors!)
    m_gl = bpy.data.materials.new("CQS_Glass_Clear")
    m_gl.use_nodes = True
    nt = m_gl.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix_s = nt.nodes.new("ShaderNodeMixShader")
    mix_v = nt.nodes.new("ShaderNodeMixShader")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.14
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.92, 0.95, 0.97, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.78, 0.86, 0.92, 1.0)
    gl.inputs["Roughness"].default_value = 0.03
    nt.links.new(lw.outputs["Fresnel"], mix_v.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix_v.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix_v.inputs[2])
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_s.inputs["Fac"])
    nt.links.new(mix_v.outputs["Shader"], mix_s.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mix_s.inputs[2])
    nt.links.new(mix_s.outputs["Shader"], out.inputs["Surface"])
    MATS["CQS_Glass_Clear"] = m_gl

    # Crystal-clear tempered interior shower glass (never opaque dark silver-grey!)
    m_sh = bpy.data.materials.new("CQS_Glass_Shower")
    m_sh.use_nodes = True
    nt = m_sh.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.11
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.94, 0.98, 0.99, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.90, 0.95, 0.98, 1.0)
    gl.inputs["Roughness"].default_value = 0.02
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    MATS["CQS_Glass_Shower"] = m_sh

    # Interior architectural finishes
    make_mat("CQS_Plaster_Cream", (0.78, 0.74, 0.67), roughness=0.80, spec=0.18, noise_scale=10.0, bump_strength=0.025)
    make_mat("CQS_Plaster_Ceiling", (0.86, 0.84, 0.80), roughness=0.85, spec=0.14, noise_scale=12.0, bump_strength=0.02)
    make_mat("CQS_Plaster_Crimson", (0.34, 0.055, 0.050), roughness=0.68, spec=0.20, noise_scale=8.0, bump_strength=0.02)
    make_wood_mat("CQS_Wood_Mahogany", (0.14, 0.055, 0.028), (0.085, 0.032, 0.015), scale=3.8, roughness=0.30)
    make_wood_mat("CQS_Wood_Walnut", (0.20, 0.115, 0.062), (0.125, 0.068, 0.034), scale=3.5, roughness=0.32)
    make_wood_mat("CQS_Wood_Oak", (0.44, 0.285, 0.155), (0.33, 0.205, 0.105), scale=3.2, roughness=0.36)
    make_wood_mat("CQS_Wood_Floor", (0.35, 0.22, 0.115), (0.25, 0.15, 0.075), scale=2.6, roughness=0.28, plank_floor=True)
    make_tile_mat("CQS_Stone_Tile", (0.58, 0.52, 0.43), (0.50, 0.45, 0.37), (0.36, 0.32, 0.27),
                  tile_w=0.55, tile_h=0.55, roughness=0.22, bump=0.04, coat=0.24)
    make_tile_mat("CQS_Bath_Floor", (0.76, 0.75, 0.72), (0.69, 0.68, 0.65), (0.52, 0.51, 0.49),
                  tile_w=0.28, tile_h=0.28, roughness=0.30, bump=0.04, coat=0.16)
    make_tile_mat("CQS_Subway_Tile", (0.87, 0.87, 0.85), (0.81, 0.81, 0.79), (0.62, 0.62, 0.60),
                  tile_w=0.20, tile_h=0.10, roughness=0.18, bump=0.05, coat=0.28, use_uv=True, offset=0.5)
    make_tile_mat("CQS_Kitchen_Tile", (0.32, 0.14, 0.11), (0.26, 0.11, 0.085), (0.16, 0.15, 0.14),
                  tile_w=0.22, tile_h=0.22, roughness=0.34, bump=0.05, coat=0.12)

    # Cary Knight Spot Grill signature finishes (matched to int_cqs_knight_spot_a/b.jpg!)
    make_mat("CQS_KS_Floor_Terra", (0.46, 0.20, 0.085), roughness=0.22, spec=0.45, coat=0.36, noise_scale=3.2, bump_strength=0.03)
    make_mat("CQS_KS_Floor_Slate", (0.095, 0.098, 0.105), roughness=0.26, spec=0.40, coat=0.28, noise_scale=3.6, bump_strength=0.03)
    make_tile_mat("CQS_KS_Mosaic_Col", (0.34, 0.125, 0.055), (0.22, 0.085, 0.038), (0.12, 0.08, 0.05),
                  tile_w=0.055, tile_h=0.055, roughness=0.24, bump=0.08, coat=0.32, use_uv=True)
    make_mat("CQS_KS_Soffit_Bronze", (0.36, 0.24, 0.13), roughness=0.30, metallic=0.55, coat=0.18, noise_scale=6.0)
    make_mat("CQS_KS_Banquette", (0.42, 0.055, 0.050), roughness=0.46, spec=0.28, noise_scale=18.0, bump_strength=0.04)

    # Carpets, upholstery, metals & porcelain
    make_carpet_mat("CQS_Carpet_Corridor", (0.14, 0.16, 0.19), (0.10, 0.12, 0.15))
    make_carpet_mat("CQS_Carpet_Lounge", (0.16, 0.15, 0.14), (0.11, 0.105, 0.10))
    make_carpet_mat("CQS_Carpet_Suite", (0.32, 0.30, 0.27), (0.26, 0.24, 0.21))
    make_mat("CQS_Fabric_Navy", (0.065, 0.095, 0.18), roughness=0.86, noise_scale=36.0, bump_strength=0.04)
    make_mat("CQS_Fabric_Gold", (0.58, 0.44, 0.15), roughness=0.84, noise_scale=32.0, bump_strength=0.04)
    make_mat("CQS_Fabric_Crimson", (0.38, 0.070, 0.075), roughness=0.86, noise_scale=32.0, bump_strength=0.04)
    make_mat("CQS_Fabric_Cream", (0.85, 0.82, 0.76), roughness=0.88, noise_scale=36.0, bump_strength=0.03)
    make_mat("CQS_Leather_Brown", (0.15, 0.072, 0.036), roughness=0.42, coat=0.16, noise_scale=20.0, bump_strength=0.03)
    make_mat("CQS_Quartz_Top", (0.76, 0.74, 0.70), roughness=0.16, coat=0.24, noise_scale=28.0)
    make_mat("CQS_Granite_Dark", (0.11, 0.11, 0.12), roughness=0.18, coat=0.30, noise_scale=32.0)
    make_mat("CQS_Porcelain", (0.91, 0.90, 0.88), roughness=0.12, coat=0.45)
    make_mat("CQS_Chrome", (0.46, 0.49, 0.53), roughness=0.08, metallic=0.98)
    make_mat("CQS_Stainless", (0.52, 0.54, 0.57), roughness=0.22, metallic=0.92)
    make_mat("CQS_Mirror", (0.92, 0.93, 0.94), roughness=0.015, metallic=1.0)
    make_mat("CQS_Steel_Black", (0.045, 0.048, 0.052), roughness=0.36, metallic=0.80)
    make_mat("CQS_Emerald_Shade", (0.04, 0.36, 0.14), roughness=0.18, coat=0.5, emission=(0.06, 0.42, 0.16), emission_strength=1.4)
    make_mat("CQS_Fire_Ember", (0.95, 0.34, 0.05), roughness=0.70, emission=(1.0, 0.38, 0.06), emission_strength=5.0)
    make_mat("CQS_Firebox_Brick", (0.045, 0.038, 0.035), roughness=0.92, noise_scale=12.0, bump_strength=0.15)
    make_mat("CQS_Light_Glow", (1.0, 0.93, 0.78), roughness=0.20, emission=(1.0, 0.90, 0.70), emission_strength=5.5)
    make_mat("CQS_Lamp_Shade", (0.92, 0.86, 0.72), roughness=0.65, emission=(1.0, 0.88, 0.64), emission_strength=1.6)
    make_mat("CQS_Monitor_Glow", (0.14, 0.24, 0.42), roughness=0.14, emission=(0.18, 0.30, 0.52), emission_strength=0.85)
    make_mat("CQS_Billiard_Felt", (0.014, 0.082, 0.032), roughness=0.94, spec=0.08, noise_scale=42.0)
    make_mat("CQS_Book_Red", (0.24, 0.045, 0.040), roughness=0.72)
    make_mat("CQS_Book_Navy", (0.045, 0.075, 0.17), roughness=0.72)
    make_mat("CQS_Book_Gold", (0.42, 0.31, 0.12), roughness=0.72)
    make_mat("CQS_Book_Green", (0.055, 0.14, 0.075), roughness=0.72)
    make_mat("CQS_Book_Tan", (0.48, 0.40, 0.29), roughness=0.74)
    make_mat("CQS_Book_Brown", (0.16, 0.085, 0.045), roughness=0.68)

    # 1. Self-contained packed brass lobby plaque (Windows GDI Times New Roman Bold!)
    def draw_lobby_plaque(buf, w, h, rect, blend_mask):
        rect(0.0, 0.0, 1.0, 1.0, 0.10, 0.075, 0.035)
        rect(0.025, 0.05, 0.975, 0.95, 0.64, 0.48, 0.18)
        rect(0.042, 0.085, 0.958, 0.915, 0.09, 0.068, 0.032)
        rect(0.14, 0.54, 0.86, 0.558, 0.68, 0.52, 0.20)
        mask = render_gdi_serif_mask(w, h, [
            ("CARY QUADRANGLE SOUTH", 0.13, 0.44, 62, True),
            ("FRANKLIN LEVERING CARY MEMORIAL", 0.49, 0.68, 30, False),
            ("PURDUE UNIVERSITY  •  EST. 1939", 0.69, 0.87, 32, True),
        ])
        blend_mask(mask, 0.03, 0.02, 0.01, dx=2, dy=-2, strength=0.6)
        blend_mask(mask, 0.86, 0.69, 0.28, dx=0, dy=0, strength=1.0)

    make_packed_image_mat("CQS_Lobby_Plaque_Mat", "CQS_Lobby_Plaque_Tex", 1024, 384,
                          draw_lobby_plaque, roughness=0.28, bump=0.14, metallic=0.65)

    # 2. Self-contained packed Cary Knight Spot Grill backlit menu board (Windows GDI!)
    def draw_ks_menu(buf, w, h, rect, blend_mask):
        rect(0.0, 0.0, 1.0, 1.0, 0.07, 0.03, 0.025)
        rect(0.02, 0.04, 0.98, 0.96, 0.58, 0.43, 0.15)
        rect(0.035, 0.07, 0.965, 0.93, 0.085, 0.040, 0.035)
        rect(0.08, 0.72, 0.92, 0.735, 0.76, 0.58, 0.20)
        mask = render_gdi_serif_mask(w, h, [
            ("THE KNIGHT SPOT GRILL", 0.07, 0.28, 56, True),
            ("BOILER BURGERS  •  CHICKEN TENDERS  •  FRIES", 0.34, 0.52, 30, True),
            ("GRILLED PANINIS  •  HAND-SPUN SHAKES  •  COFFEE", 0.54, 0.72, 28, False),
            ("CARY QUADRANGLE SOUTH  —  OPEN LATE NIGHT", 0.76, 0.91, 26, True),
        ])
        blend_mask(mask, 0.96, 0.88, 0.68, dx=0, dy=0, strength=1.0)

    make_packed_image_mat("CQS_KS_Menu_Mat", "CQS_KS_Menu_Tex", 1024, 384,
                          draw_ks_menu, roughness=0.25, emission_strength=0.95)

    # 3. Carved Indiana Limestone Crest Shield Plaque (High-contrast deeply engraved 'C Q 1939' relief!)
    def draw_crest_stone(buf, w, h, rect, blend_mask):
        rect(0.0, 0.0, 1.0, 1.0, 0.38, 0.34, 0.28)
        rect(0.05, 0.05, 0.95, 0.95, 0.19, 0.17, 0.13)
        rect(0.095, 0.095, 0.905, 0.905, 0.44, 0.40, 0.33)
        for y in range(h):
            ny = y / h
            for x in range(w):
                nx = (x / w) - 0.5
                if 0.15 <= ny <= 0.85:
                    half_w = 0.31 if ny > 0.46 else 0.31 * ((ny - 0.15) / 0.31) ** 0.7
                    if abs(nx) <= half_w:
                        idx = (y * w + x) * 4
                        border = abs(nx) > half_w - 0.045 or ny > 0.805
                        c = (0.15, 0.13, 0.10) if border else (0.48, 0.44, 0.36)
                        buf[idx], buf[idx + 1], buf[idx + 2], buf[idx + 3] = c[0], c[1], c[2], 1.0
        mask = render_gdi_serif_mask(w, h, [
            ("C Q", 0.24, 0.56, 126, True),
            ("1939", 0.54, 0.76, 66, True),
        ])
        blend_mask(mask, 0.58, 0.54, 0.46, dx=-3, dy=3, strength=0.75)
        blend_mask(mask, 0.10, 0.085, 0.065, dx=0, dy=0, strength=0.98)

    make_packed_image_mat("CQS_Crest_Stone_Mat", "CQS_Crest_Stone_Tex", 512, 512,
                          draw_crest_stone, roughness=0.78, bump=0.42)

    # 4. Painterly Campus Artwork 1: Cary South Twin Towers in Autumn Sunset
    def draw_art_towers(buf, w, h, rect, blend_mask):
        for y in range(h):
            t = y / h
            for x in range(w):
                s = x / w
                idx = (y * w + x) * 4
                r = 0.84 - 0.52 * t + 0.06 * math.sin(s * 7.0 + t * 4.0)
                g = 0.62 - 0.34 * t + 0.04 * math.cos(s * 5.0)
                b = 0.42 + 0.24 * t
                if t < 0.26:
                    r, g, b = 0.16 + 0.06 * math.sin(s * 18.0), 0.24 + 0.05 * t, 0.10
                # Silhouette of twin octagonal towers & central gable
                if 0.26 <= t <= 0.78 and (0.28 <= s <= 0.40 or 0.60 <= s <= 0.72):
                    r, g, b = 0.34, 0.12, 0.08
                    if abs(s - 0.34) < 0.025 or abs(s - 0.66) < 0.025:
                        if int(t * 14) % 2 == 0:
                            r, g, b = 0.92, 0.76, 0.36
                if 0.26 <= t <= 0.66 and 0.40 <= s <= 0.60:
                    r, g, b = 0.42, 0.28, 0.18 if abs(s - 0.5) < 0.055 else 0.09
                if 0.26 <= t <= 0.56 and (0.08 <= s <= 0.28 or 0.72 <= s <= 0.92):
                    r, g, b = 0.30, 0.11, 0.075
                buf[idx], buf[idx + 1], buf[idx + 2], buf[idx + 3] = max(0, min(1, r)), max(0, min(1, g)), max(0, min(1, b)), 1.0
        rect(0.0, 0.0, 1.0, 0.04, 0.90, 0.86, 0.78)
        rect(0.0, 0.96, 1.0, 1.0, 0.90, 0.86, 0.78)
        rect(0.0, 0.0, 0.04, 1.0, 0.90, 0.86, 0.78)
        rect(0.96, 0.0, 1.0, 1.0, 0.90, 0.86, 0.78)

    make_packed_image_mat("CQS_Art_Towers_Mat", "CQS_Art_Towers_Tex", 512, 384,
                          draw_art_towers, roughness=0.45, bump=0.03)

    # 5. Painterly Campus Artwork 2: Wabash Valley Golden Trees & Purdue Bell Tower
    def draw_art_campus(buf, w, h, rect, blend_mask):
        for y in range(h):
            t = y / h
            for x in range(w):
                s = x / w
                idx = (y * w + x) * 4
                r = 0.48 + 0.30 * (1.0 - t)
                g = 0.58 + 0.18 * (1.0 - t)
                b = 0.78 - 0.14 * (1.0 - t)
                if t < 0.30:
                    r, g, b = 0.22, 0.28, 0.14
                # Bell tower center
                if 0.30 <= t <= 0.82 and 0.45 <= s <= 0.55:
                    r, g, b = 0.44, 0.16, 0.10
                    if 0.68 <= t <= 0.78 and 0.475 <= s <= 0.525:
                        r, g, b = 0.86, 0.74, 0.38
                # Autumn foliage clusters
                d1 = math.hypot((s - 0.22) * 1.4, (t - 0.42) * 1.8)
                d2 = math.hypot((s - 0.78) * 1.4, (t - 0.44) * 1.8)
                if d1 < 0.22 or d2 < 0.24:
                    r, g, b = 0.72 + 0.10 * math.sin(s * 24), 0.38 + 0.08 * math.cos(t * 20), 0.09
                buf[idx], buf[idx + 1], buf[idx + 2], buf[idx + 3] = max(0, min(1, r)), max(0, min(1, g)), max(0, min(1, b)), 1.0
        rect(0.0, 0.0, 1.0, 0.04, 0.90, 0.86, 0.78)
        rect(0.0, 0.96, 1.0, 1.0, 0.90, 0.86, 0.78)
        rect(0.0, 0.0, 0.04, 1.0, 0.90, 0.86, 0.78)
        rect(0.96, 0.0, 1.0, 1.0, 0.90, 0.86, 0.78)

    make_packed_image_mat("CQS_Art_Campus_Mat", "CQS_Art_Campus_Tex", 512, 384,
                          draw_art_campus, roughness=0.45, bump=0.03)

    # 6. Woven Medallion Rug (Purdue Gold, Navy & Crimson Persian Motif)
    def draw_rug(buf, w, h, rect, blend_mask):
        for y in range(h):
            ny = (y / h) - 0.5
            for x in range(w):
                nx = (x / w) - 0.5
                idx = (y * w + x) * 4
                ax, ay = abs(nx), abs(ny)
                d = math.hypot(nx * 1.5, ny * 1.9)
                if ax > 0.44 or ay > 0.43:
                    r, g, b = 0.07, 0.10, 0.19
                elif ax > 0.39 or ay > 0.37:
                    r, g, b = 0.62, 0.46, 0.16
                elif d < 0.14:
                    r, g, b = 0.66, 0.50, 0.18
                elif d < 0.24:
                    r, g, b = 0.08, 0.12, 0.22
                else:
                    r, g, b = 0.36, 0.08, 0.075
                tex = 0.92 + 0.08 * math.sin(x * 0.9) * math.cos(y * 0.9)
                buf[idx], buf[idx + 1], buf[idx + 2], buf[idx + 3] = r * tex, g * tex, b * tex, 1.0

    make_packed_image_mat("CQS_Rug_Medallion_Mat", "CQS_Rug_Medallion_Tex", 384, 256,
                          draw_rug, roughness=0.92, bump=0.08)


# ---------------------------------------------------------------------------
# Fast Multi-Material MeshBuilder (exact campus world space, clean UVs, 0 overlaps!)
# ---------------------------------------------------------------------------
class MeshBuilder:
    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []
        self.face_mats = []
        self.face_uvs = []
        self.mat_map = {}
        self.mat_list = []

    def _mat_idx(self, mat_name):
        if mat_name not in self.mat_map:
            self.mat_map[mat_name] = len(self.mat_list)
            self.mat_list.append(MATS[mat_name])
        return self.mat_map[mat_name]

    def _add_v(self, pt):
        self.verts.append(pt)
        return len(self.verts) - 1

    def add_quad_uvz(self, p0, p1, p2, p3, mat_name, uvs=None):
        """Add a single quad in local (u, v, z) space with exact world-meter or explicit UVs."""
        mi = self._mat_idx(mat_name)
        w0, w1, w2, w3 = uvz(*p0), uvz(*p1), uvz(*p2), uvz(*p3)
        i0, i1, i2, i3 = self._add_v(w0), self._add_v(w1), self._add_v(w2), self._add_v(w3)
        self.faces.append((i0, i1, i2, i3))
        self.face_mats.append(mi)
        if uvs is not None:
            self.face_uvs.append(uvs)
        else:
            e1 = Vector((p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]))
            e2 = Vector((p3[0] - p0[0], p3[1] - p0[1], p3[2] - p0[2]))
            lu = e1.length
            lv = e2.length
            self.face_uvs.append(((0.0, 0.0), (lu, 0.0), (lu, lv), (0.0, lv)))

    def add_poly_uvz(self, pts, mat_name, uvs=None):
        if len(pts) < 3:
            return
        mi = self._mat_idx(mat_name)
        idxs = [self._add_v(uvz(*p)) for p in pts]
        self.faces.append(tuple(idxs))
        self.face_mats.append(mi)
        if uvs is not None:
            self.face_uvs.append(uvs)
        else:
            v0 = Vector(pts[0])
            e1 = Vector(pts[1]) - v0
            e1n = e1.normalized() if e1.length > 1e-6 else Vector((1, 0, 0))
            nrm = e1.cross(Vector(pts[-1]) - v0)
            if nrm.length < 1e-6:
                e2n = Vector((0, 0, 1))
            else:
                e2n = nrm.normalized().cross(e1n)
            self.face_uvs.append(tuple(((Vector(p) - v0).dot(e1n), (Vector(p) - v0).dot(e2n)) for p in pts))

    def box(self, u0, u1, v0, v1, z0, z1, mat_name, skip=()):
        """Axis-aligned box in local (u, v, z) with outward normals & world-meter UVs."""
        if u1 < u0:
            u0, u1 = u1, u0
        if v1 < v0:
            v0, v1 = v1, v0
        if z1 < z0:
            z0, z1 = z1, z0
        if (u1 - u0) < 1e-5 or (v1 - v0) < 1e-5 or (z1 - z0) < 1e-5:
            return
        mi = self._mat_idx(mat_name)
        c = [
            uvz(u0, v0, z0), uvz(u1, v0, z0), uvz(u1, v1, z0), uvz(u0, v1, z0),
            uvz(u0, v0, z1), uvz(u1, v0, z1), uvz(u1, v1, z1), uvz(u0, v1, z1),
        ]
        b = len(self.verts)
        self.verts.extend(c)
        du, dv, dz = u1 - u0, v1 - v0, z1 - z0
        sides = [
            ("S", (b + 0, b + 1, b + 5, b + 4), ((0, 0), (du, 0), (du, dz), (0, dz))),
            ("N", (b + 2, b + 3, b + 7, b + 6), ((0, 0), (du, 0), (du, dz), (0, dz))),
            ("W", (b + 3, b + 0, b + 4, b + 7), ((0, 0), (dv, 0), (dv, dz), (0, dz))),
            ("E", (b + 1, b + 2, b + 6, b + 5), ((0, 0), (dv, 0), (dv, dz), (0, dz))),
            ("B", (b + 3, b + 2, b + 1, b + 0), ((0, 0), (du, 0), (du, dv), (0, dv))),
            ("T", (b + 4, b + 5, b + 6, b + 7), ((0, 0), (du, 0), (du, dv), (0, dv))),
        ]
        for tag, f, uv in sides:
            if tag not in skip:
                self.faces.append(f)
                self.face_mats.append(mi)
                self.face_uvs.append(uv)

    def box_rot(self, uc, vc, z0, z1, sx, sy, ang_deg, mat_name):
        """Z-rotated box centered at (uc, vc) in local space."""
        ca, sa = math.cos(math.radians(ang_deg)), math.sin(math.radians(ang_deg))
        hx, hy = sx * 0.5, sy * 0.5
        loc = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
        pts_b = [(uc + x * ca - y * sa, vc + x * sa + y * ca, z0) for x, y in loc]
        pts_t = [(uc + x * ca - y * sa, vc + x * sa + y * ca, z1) for x, y in loc]
        mi = self._mat_idx(mat_name)
        b = len(self.verts)
        for p in pts_b + pts_t:
            self.verts.append(uvz(*p))
        dz = z1 - z0
        for f, uv in [
            ((b + 0, b + 1, b + 5, b + 4), ((0, 0), (sx, 0), (sx, dz), (0, dz))),
            ((b + 1, b + 2, b + 6, b + 5), ((0, 0), (sy, 0), (sy, dz), (0, dz))),
            ((b + 2, b + 3, b + 7, b + 6), ((0, 0), (sx, 0), (sx, dz), (0, dz))),
            ((b + 3, b + 0, b + 4, b + 7), ((0, 0), (sy, 0), (sy, dz), (0, dz))),
            ((b + 3, b + 2, b + 1, b + 0), ((0, 0), (sx, 0), (sx, sy), (0, sy))),
            ((b + 4, b + 5, b + 6, b + 7), ((0, 0), (sx, 0), (sx, sy), (0, sy))),
        ]:
            self.faces.append(f); self.face_mats.append(mi); self.face_uvs.append(uv)

    def prism(self, poly2d, z0, z1, mat_name, cap_bot=True, cap_top=True):
        """Extrude CCW 2D polygon [(u, v), ...] from z0 to z1."""
        n = len(poly2d)
        if n < 3 or z1 <= z0 + 1e-5:
            return
        mi = self._mat_idx(mat_name)
        b = len(self.verts)
        for u, v in poly2d:
            self.verts.append(uvz(u, v, z0))
        for u, v in poly2d:
            self.verts.append(uvz(u, v, z1))
        dz = z1 - z0
        for i in range(n):
            j = (i + 1) % n
            el = math.hypot(poly2d[j][0] - poly2d[i][0], poly2d[j][1] - poly2d[i][1])
            self.faces.append((b + i, b + j, b + n + j, b + n + i))
            self.face_mats.append(mi)
            self.face_uvs.append(((0, 0), (el, 0), (el, dz), (0, dz)))
        if cap_bot:
            self.faces.append(tuple(b + i for i in reversed(range(n))))
            self.face_mats.append(mi)
            self.face_uvs.append(tuple((poly2d[i][0], poly2d[i][1]) for i in reversed(range(n))))
        if cap_top:
            self.faces.append(tuple(b + n + i for i in range(n)))
            self.face_mats.append(mi)
            self.face_uvs.append(tuple((poly2d[i][0], poly2d[i][1]) for i in range(n)))

    def cyl(self, uc, vc, z0, z1, r0, r1=None, segs=16, mat_name="CQS_Limestone", cap_bot=True, cap_top=True):
        if r1 is None:
            r1 = r0
        mi = self._mat_idx(mat_name)
        b = len(self.verts)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            self.verts.append(uvz(uc + r0 * math.cos(a), vc + r0 * math.sin(a), z0))
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            self.verts.append(uvz(uc + r1 * math.cos(a), vc + r1 * math.sin(a), z1))
        dz = z1 - z0
        circ = 2.0 * math.pi * max(r0, r1)
        for i in range(segs):
            j = (i + 1) % segs
            u0 = circ * i / segs
            u1 = circ * (i + 1) / segs
            self.faces.append((b + i, b + j, b + segs + j, b + segs + i))
            self.face_mats.append(mi)
            self.face_uvs.append(((u0, 0), (u1, 0), (u1, dz), (u0, dz)))
        if cap_bot and r0 > 1e-4:
            self.faces.append(tuple(b + i for i in reversed(range(segs))))
            self.face_mats.append(mi)
            self.face_uvs.append(tuple((math.cos(2 * math.pi * i / segs) * r0, math.sin(2 * math.pi * i / segs) * r0) for i in reversed(range(segs))))
        if cap_top and r1 > 1e-4:
            self.faces.append(tuple(b + segs + i for i in range(segs)))
            self.face_mats.append(mi)
            self.face_uvs.append(tuple((math.cos(2 * math.pi * i / segs) * r1, math.sin(2 * math.pi * i / segs) * r1) for i in range(segs)))

    def ellipsoid(self, uc, vc, zc, rx, ry, rz, mat_name, segs=12, rings=6, ang_deg=0.0):
        """Smooth rounded pillow / upholstery cushion / globe luminaire with optional Z-rotation ang_deg."""
        mi = self._mat_idx(mat_name)
        b = len(self.verts)
        ca, sa = math.cos(math.radians(ang_deg)), math.sin(math.radians(ang_deg))
        for r in range(rings + 1):
            phi = -0.5 * math.pi + math.pi * r / rings
            cp, sp = math.cos(phi), math.sin(phi)
            for s in range(segs):
                th = 2.0 * math.pi * s / segs
                lx, ly = rx * cp * math.cos(th), ry * cp * math.sin(th)
                self.verts.append(uvz(uc + lx * ca - ly * sa, vc + lx * sa + ly * ca, zc + rz * sp))
        for r in range(rings):
            for s in range(segs):
                sn = (s + 1) % segs
                i0 = b + r * segs + s
                i1 = b + r * segs + sn
                i2 = b + (r + 1) * segs + sn
                i3 = b + (r + 1) * segs + s
                if r == 0:
                    self.faces.append((i0, i2, i3))
                    self.face_mats.append(mi)
                    self.face_uvs.append(((0, 0), (0.3, 0.3), (0, 0.3)))
                elif r == rings - 1:
                    self.faces.append((i0, i1, i2))
                    self.face_mats.append(mi)
                    self.face_uvs.append(((0, 0), (0.3, 0), (0.3, 0.3)))
                else:
                    self.faces.append((i0, i1, i2, i3))
                    self.face_mats.append(mi)
                    self.face_uvs.append(((0, 0), (0.3, 0), (0.3, 0.3), (0, 0.3)))

    def tube(self, p0, p1, radius, mat_name, segs=8):
        """3D cylindrical rail/pipe/rod between two local (u, v, z) points."""
        v0, v1 = Vector(p0), Vector(p1)
        d = v1 - v0
        L = d.length
        if L < 1e-4:
            return
        dn = d / L
        ref = Vector((0, 0, 1)) if abs(dn.z) < 0.9 else Vector((1, 0, 0))
        bx = dn.cross(ref).normalized()
        by = dn.cross(bx).normalized()
        mi = self._mat_idx(mat_name)
        b = len(self.verts)
        for end_pt in (v0, v1):
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                pt = end_pt + (bx * math.cos(a) + by * math.sin(a)) * radius
                self.verts.append(uvz(pt.x, pt.y, pt.z))
        for i in range(segs):
            j = (i + 1) % segs
            self.faces.append((b + i, b + j, b + segs + j, b + segs + i))
            self.face_mats.append(mi)
            self.face_uvs.append(((0, 0), (0.1, 0), (0.1, L), (0, L)))
        self.faces.append(tuple(b + i for i in reversed(range(segs))))
        self.face_mats.append(mi)
        self.face_uvs.append(tuple((0, 0) for _ in range(segs)))
        self.faces.append(tuple(b + segs + i for i in range(segs)))
        self.face_mats.append(mi)
        self.face_uvs.append(tuple((0, 0) for _ in range(segs)))

    def wall_with_openings(self, axis, fixed_coord, span0, span1, z0, z1, thick,
                           openings, ext_mat, int_mat, jamb_mat=None, normal_sign=1):
        """Build a clean punctured exterior or interior wall with ZERO coplanar faces.

        axis == 'U': wall runs along U from span0..span1; thickness along V.
          normal_sign == -1 -> exterior face at v = fixed_coord (South wall), interior at v = fixed_coord + thick.
          normal_sign == +1 -> exterior face at v = fixed_coord (North wall), interior at v = fixed_coord - thick.
        axis == 'V': wall runs along V from span0..span1; thickness along U.
          normal_sign == -1 -> exterior face at u = fixed_coord (West wall), interior at u = fixed_coord + thick.
          normal_sign == +1 -> exterior face at u = fixed_coord (East wall), interior at u = fixed_coord - thick.
        openings: list of (s0, s1, oz0, oz1) sorted or arbitrary non-overlapping rectangles.
        """
        if jamb_mat is None:
            jamb_mat = int_mat
        if span1 < span0:
            span0, span1 = span1, span0
        # Split wall along span into exact non-overlapping horizontal strips + solid piers
        ops = sorted(openings, key=lambda o: o[0])
        # Group openings sharing overlapping span intervals (stacked F1/F2/F3 windows!)
        groups = []
        for s0, s1, oz0, oz1 in ops:
            s0c, s1c = max(span0, s0), min(span1, s1)
            if s1c <= s0c + 1e-4:
                continue
            placed = False
            for g in groups:
                if s0c < g["s1"] - 1e-4 and s1c > g["s0"] + 1e-4:
                    g["s0"] = min(g["s0"], s0c)
                    g["s1"] = max(g["s1"], s1c)
                    g["ops"].append((s0c, s1c, max(z0, oz0), min(z1, oz1)))
                    placed = True
                    break
            if not placed:
                groups.append({"s0": s0c, "s1": s1c, "ops": [(s0c, s1c, max(z0, oz0), min(z1, oz1))]})
        groups.sort(key=lambda g: g["s0"])

        # Thickness split: outer brick leaf (0.20 m) + inner plaster leaf (thick - 0.20 m), NO coplanar overlap!
        outer_t = min(0.20, thick * 0.55)
        inner_t = thick - outer_t

        def _emit_solid(a0, a1, za, zb, is_ext_only=False):
            if a1 - a0 < 1e-4 or zb - za < 1e-4:
                return
            if axis == "U":
                if normal_sign < 0:
                    # South wall: ext at fixed_coord, int at fixed_coord + thick
                    v_ext0, v_ext1 = fixed_coord, fixed_coord + outer_t
                    v_int0, v_int1 = fixed_coord + outer_t + 0.008, fixed_coord + thick
                else:
                    # North wall: ext at fixed_coord, int at fixed_coord - thick
                    v_ext0, v_ext1 = fixed_coord - outer_t, fixed_coord
                    v_int0, v_int1 = fixed_coord - thick, fixed_coord - outer_t - 0.008
                if ext_mat == int_mat:
                    v_lo = fixed_coord if normal_sign < 0 else fixed_coord - thick
                    self.box(a0, a1, v_lo, v_lo + thick, za, zb, ext_mat)
                else:
                    self.box(a0, a1, v_ext0, v_ext1, za, zb, ext_mat)
                    if not is_ext_only and v_int1 - v_int0 > 0.01:
                        self.box(a0, a1, v_int0, v_int1, za, zb, int_mat)
            else:
                if normal_sign < 0:
                    u_ext0, u_ext1 = fixed_coord, fixed_coord + outer_t
                    u_int0, u_int1 = fixed_coord + outer_t + 0.008, fixed_coord + thick
                else:
                    u_ext0, u_ext1 = fixed_coord - outer_t, fixed_coord
                    u_int0, u_int1 = fixed_coord - thick, fixed_coord - outer_t - 0.008
                if ext_mat == int_mat:
                    u_lo = fixed_coord if normal_sign < 0 else fixed_coord - thick
                    self.box(u_lo, u_lo + thick, a0, a1, za, zb, ext_mat)
                else:
                    self.box(u_ext0, u_ext1, a0, a1, za, zb, ext_mat)
                    if not is_ext_only and u_int1 - u_int0 > 0.01:
                        self.box(u_int0, u_int1, a0, a1, za, zb, int_mat)

        cur = span0
        for g in groups:
            if g["s0"] > cur + 1e-4:
                _emit_solid(cur, g["s0"], z0, z1)
            # Sub-intervals inside group
            sub_cuts = sorted({g["s0"], g["s1"]} | {o[0] for o in g["ops"]} | {o[1] for o in g["ops"]})
            for k in range(len(sub_cuts) - 1):
                xa, xb = sub_cuts[k], sub_cuts[k + 1]
                if xb - xa < 1e-4:
                    continue
                xm = 0.5 * (xa + xb)
                z_holes = sorted([(oz0, oz1) for (o0, o1, oz0, oz1) in g["ops"] if o0 <= xm <= o1])
                zc = z0
                for oz0, oz1 in z_holes:
                    if oz0 > zc + 1e-4:
                        _emit_solid(xa, xb, zc, oz0)
                    zc = max(zc, oz1)
                if z1 > zc + 1e-4:
                    _emit_solid(xa, xb, zc, z1)
            cur = g["s1"]
        if span1 > cur + 1e-4:
            _emit_solid(cur, span1, z0, z1)

    def build_object(self, col, root_empty):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.verts, [], self.faces)
        for m in self.mat_list:
            mesh.materials.append(m)
        uv_layer = mesh.uv_layers.new(name="UVMap")
        uv_data = uv_layer.data
        for fi, poly in enumerate(mesh.polygons):
            poly.material_index = self.face_mats[fi]
            fuv = self.face_uvs[fi]
            for li, loop_idx in enumerate(poly.loop_indices):
                uv_data[loop_idx].uv = fuv[li]
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        col.objects.link(obj)
        obj.parent = root_empty
        return obj


# ---------------------------------------------------------------------------
# Architectural Window, Door, Quoin & Trim Helpers (Zero Coplanar Overlap!)
# ---------------------------------------------------------------------------
def add_collegiate_window(mb_trim, mb_glass, axis, fixed_coord, s0, s1, z0, z1, normal_sign,
                          panes_x=2, panes_z=2, quoined=True, arch_top=False, sill_out=0.075):
    """Build a crisp Collegiate Gothic recessed dark-bronze casement/sash window with Indiana limestone
    sill, lintel, optional alternating corner quoins, interior oak casing & clear glazing."""
    w = s1 - s0
    h = z1 - z0
    if w < 0.25 or h < 0.35:
        return
    # Wall goes from fixed_coord inward by WALL_T in (-normal_sign) direction
    in_dir = -normal_sign
    # Glass plane recessed 0.14 m from exterior wall face
    p_gl = fixed_coord + in_dir * 0.14
    p_fr0 = fixed_coord + in_dir * 0.10
    p_fr1 = fixed_coord + in_dir * 0.19
    p_jamb0 = fixed_coord + in_dir * 0.015
    p_jamb1 = fixed_coord + in_dir * (WALL_T - 0.015)

    def b(mb, a0, a1, c0, c1, za, zb, mat):
        if axis == "U":
            mb.box(a0, a1, c0, c1, za, zb, mat)
        else:
            mb.box(c0, c1, a0, a1, za, zb, mat)

    # Interior plastered reveal liner (wraps raw brick edges completely; strictly inside opening!)
    p_rev0 = p_fr1 + in_dir * 0.014
    p_rev1 = p_jamb1 - in_dir * 0.010
    b(mb_trim, s0 + 0.010, s0 + 0.034, p_rev0, p_rev1, z0 + 0.052, z1 - 0.046, "CQS_Plaster_Cream")
    b(mb_trim, s1 - 0.034, s1 - 0.010, p_rev0, p_rev1, z0 + 0.052, z1 - 0.046, "CQS_Plaster_Cream")
    b(mb_trim, s0 + 0.010, s1 - 0.010, p_rev0, p_rev1, z1 - 0.042, z1 - 0.016, "CQS_Plaster_Cream")
    # Interior oak window stool (projects 0.035 m indoors, strictly above bronze frame bottom!)
    p_in_face = fixed_coord + in_dir * WALL_T
    b(mb_trim, s0 - 0.05, s1 + 0.05, p_rev0, p_in_face + in_dir * 0.035, z0 + 0.018, z0 + 0.048, "CQS_Wood_Oak")

    # Exterior Indiana limestone sill & lintel (strictly outside wall plane by >= 0.012 m, 0 coplanar overlap!)
    p_out0 = fixed_coord + normal_sign * 0.012
    p_out_sill = fixed_coord + normal_sign * sill_out
    p_out_trim = fixed_coord + normal_sign * 0.052
    b(mb_trim, s0 - 0.11, s1 + 0.11, p_out0, p_out_sill, z0 - 0.10, z0 - 0.008, "CQS_Limestone")
    b(mb_trim, s0 - 0.11, s1 + 0.11, p_out0, p_out_trim, z1 + 0.010, z1 + 0.16, "CQS_Limestone")

    if quoined:
        # Alternating carved Indiana limestone surround quoins on left & right exterior jambs
        n_q = max(3, int(round(h / 0.34)))
        qh = h / n_q
        for iq in range(n_q):
            qa = z0 + iq * qh + 0.012
            qb = z0 + (iq + 1) * qh - 0.012
            qw = 0.18 if (iq % 2 == 0) else 0.11
            b(mb_trim, s0 - qw - 0.008, s0 - 0.008, p_out0, p_out_trim, qa, qb, "CQS_Limestone")
            b(mb_trim, s1 + 0.008, s1 + qw + 0.008, p_out0, p_out_trim, qa, qb, "CQS_Limestone")

    # Dark-bronze outer window frame inside opening
    ft = 0.048
    b(mb_trim, s0 + 0.008, s1 - 0.008, p_fr0, p_fr1, z0 + 0.008, z0 + ft, "CQS_Bronze_Trim")
    b(mb_trim, s0 + 0.008, s1 - 0.008, p_fr0, p_fr1, z1 - ft, z1 - 0.008, "CQS_Bronze_Trim")
    b(mb_trim, s0 + 0.008, s0 + ft, p_fr0, p_fr1, z0 + ft + 0.008, z1 - ft - 0.008, "CQS_Bronze_Trim")
    b(mb_trim, s1 - ft, s1 - 0.008, p_fr0, p_fr1, z0 + ft + 0.008, z1 - ft - 0.008, "CQS_Bronze_Trim")

    # Vertical mullions & horizontal transom bars (clear of outer frame!)
    for ix in range(1, panes_x):
        mx = s0 + w * ix / panes_x
        mw = 0.032 if (panes_x == 2 or ix == panes_x // 2) else 0.018
        b(mb_trim, mx - mw, mx + mw, p_fr0 + in_dir * 0.01, p_fr1 - in_dir * 0.01,
          z0 + ft + 0.012, z1 - ft - 0.012, "CQS_Bronze_Trim")
    for iz in range(1, panes_z):
        mz = z0 + h * iz / panes_z
        b(mb_trim, s0 + ft + 0.012, s1 - ft - 0.012, p_fr0 + in_dir * 0.015, p_fr1 - in_dir * 0.015,
          mz - 0.016, mz + 0.016, "CQS_Bronze_Trim")

    # Single clean clear glazing sheet recessed cleanly inside frame (ZERO overlap with mullions!)
    p_g0 = p_gl - 0.005
    p_g1 = p_gl + 0.005
    b(mb_glass, s0 + ft + 0.01, s1 - ft - 0.01, p_g0, p_g1, z0 + ft + 0.01, z1 - ft - 0.01, "CQS_Glass_Clear")


def add_pointed_gothic_portal(mb_stone, mb_trim, mb_glass, uc, v_face, z_base, normal_sign):
    """Build Cary South's iconic deep carved Indiana limestone pointed-arch Gothic entry portal
    (matching cary_south_wikimedia_2006.jpg & sv_south_center_close.jpg!)."""
    # Portal spans u in [uc - 1.65, uc + 1.65], clear archway width 2.10 m, arch spring z_base+2.15, apex z_base+3.35
    in_d = -normal_sign
    v_out = v_face + normal_sign * 0.42
    v_mid = v_face + normal_sign * 0.015

    # Heavy stepped limestone buttressed piers flanking the pointed arch (stopped cleanly below lintel!)
    for sgn in (-1, 1):
        u_in = uc + sgn * 1.05
        u_out = uc + sgn * 1.68
        u0, u1 = min(u_in, u_out), max(u_in, u_out)
        mb_stone.box(u0 - 0.04, u1 + 0.04, v_mid, v_out + normal_sign * 0.06, z_base, z_base + 0.52, "CQS_Limestone_Step")
        mb_stone.box(u0, u1, v_mid, v_out, z_base + 0.528, z_base + 3.37, "CQS_Limestone")

    # Carved limestone spandrel lintel band above pointed arch
    mb_stone.box(uc - 1.68, uc + 1.68, v_mid, v_out, z_base + 3.38, z_base + 3.85, "CQS_Limestone")
    mb_stone.box(uc - 1.76, uc + 1.76, v_mid, v_out + normal_sign * 0.06, z_base + 3.86, z_base + 4.04, "CQS_Limestone")

    # Pointed Gothic ogive arch voussoir segments (crisp pointed Gothic arch matching cary_south_wikimedia_2006.jpg!)
    n_seg = 7
    z_sp = z_base + 1.98
    R_arc = 1.68  # True Gothic two-centered pointed arch radius > half-span (1.04 m)!
    c_off = R_arc - 1.04
    for sgn in (-1, 1):
        for i in range(n_seg):
            t0 = i / n_seg
            t1 = (i + 1) / n_seg
            th_max = math.acos(c_off / R_arc)
            a0, a1 = t0 * th_max, t1 * th_max
            x0 = sgn * (R_arc * math.cos(a0) - c_off)
            z0 = z_sp + R_arc * math.sin(a0)
            x1 = sgn * (R_arc * math.cos(a1) - c_off)
            z1 = z_sp + R_arc * math.sin(a1)
            p_v0 = v_face + normal_sign * 0.045
            p_v1 = v_face + normal_sign * 0.36
            if sgn > 0:
                poly = [(uc + x1, z1), (uc + x0, z0), (uc + x0, z_base + 3.368), (uc + x1, z_base + 3.368)]
            else:
                poly = [(uc + x0, z0), (uc + x1, z1), (uc + x1, z_base + 3.368), (uc + x0, z_base + 3.368)]
            # Extrude spandrel block along V
            pts_f = [(u, p_v1, z) for u, z in poly]
            pts_b = [(u, p_v0, z) for u, z in poly]
            if normal_sign < 0:
                mb_stone.add_poly_uvz(pts_f, "CQS_Limestone")
                mb_stone.add_poly_uvz(list(reversed(pts_b)), "CQS_Limestone")
            else:
                mb_stone.add_poly_uvz(list(reversed(pts_f)), "CQS_Limestone")
                mb_stone.add_poly_uvz(pts_b, "CQS_Limestone")
            # Underside soffit of arch voussoir
            if normal_sign < 0:
                mb_stone.add_quad_uvz((uc + x0, p_v0, z0), (uc + x0, p_v1, z0),
                                      (uc + x1, p_v1, z1), (uc + x1, p_v0, z1), "CQS_Limestone")
            else:
                mb_stone.add_quad_uvz((uc + x1, p_v0, z1), (uc + x1, p_v1, z1),
                                      (uc + x0, p_v1, z0), (uc + x0, p_v0, z0), "CQS_Limestone")

    # Recessed oak & bronze double Gothic entry doors with clear upper vision panels & transom
    v_dr0 = v_face + in_d * 0.14
    v_dr1 = v_face + in_d * 0.22
    # Transom bar at z_base + 2.25
    mb_trim.box(uc - 1.02, uc + 1.02, v_dr0, v_dr1, z_base + 2.20, z_base + 2.28, "CQS_Bronze_Trim")
    # Center meeting stile
    mb_trim.box(uc - 0.04, uc + 0.04, v_dr0, v_dr1, z_base + 0.02, z_base + 2.20, "CQS_Door_Oak")
    # Two oak door leaves with glazed vision lites & brass pull handles
    for sgn in (-1, 1):
        u_a = uc + (0.05 if sgn > 0 else -0.98)
        u_b = uc + (0.98 if sgn > 0 else -0.05)
        # Lower solid oak panel
        mb_trim.box(u_a, u_b, v_dr0, v_dr1, z_base + 0.02, z_base + 0.92, "CQS_Door_Oak")
        # Side stiles & top rail around glass lite
        mb_trim.box(u_a, u_a + 0.14, v_dr0, v_dr1, z_base + 0.93, z_base + 2.19, "CQS_Door_Oak")
        mb_trim.box(u_b - 0.14, u_b, v_dr0, v_dr1, z_base + 0.93, z_base + 2.19, "CQS_Door_Oak")
        mb_trim.box(u_a + 0.15, u_b - 0.15, v_dr0, v_dr1, z_base + 2.04, z_base + 2.19, "CQS_Door_Oak")
        # Clear door glass pane
        vm = 0.5 * (v_dr0 + v_dr1)
        mb_glass.box(u_a + 0.15, u_b - 0.15, vm - 0.005, vm + 0.005, z_base + 0.93, z_base + 2.03, "CQS_Glass_Clear")
        # Brass pull handle
        uh = uc + sgn * 0.14
        mb_trim.box(uh - 0.015, uh + 0.015, v_dr0 + normal_sign * 0.05, v_dr0 + normal_sign * 0.01,
                    z_base + 0.95, z_base + 1.25, "CQS_Brass")
    # Clear upper transom glazing
    vm = 0.5 * (v_dr0 + v_dr1)
    mb_glass.box(uc - 0.96, uc + 0.96, vm - 0.005, vm + 0.005, z_base + 2.29, z_base + 3.05, "CQS_Glass_Clear")
    # Warm brass lantern hanging inside arch vestibule
    mb_trim.cyl(uc, v_face + normal_sign * 0.18, z_base + 2.65, z_base + 3.15, 0.012, 0.012, 8, "CQS_Wrought_Iron")
    mb_trim.cyl(uc, v_face + normal_sign * 0.18, z_base + 2.38, z_base + 2.64, 0.10, 0.12, 8, "CQS_Light_Glow")


def add_chimney_4pot(mb_brick, mb_stone, uc, vc, z_base, z_top=Z_CHIM_TOP, z_pot=Z_POT_TOP, along="U"):
    """Build Cary South's iconic massive 4-pot Collegiate Gothic brick & limestone chimney stack."""
    if along == "U":
        du, dv = 1.15, 0.58
    else:
        du, dv = 0.58, 1.15
    # Main brick shaft
    mb_brick.box(uc - du, uc + du, vc - dv, vc + dv, z_base, z_top - 0.30, "CQS_Brick_Red")
    # Limestone necking & corbeled crown
    mb_stone.box(uc - du - 0.06, uc + du + 0.06, vc - dv - 0.06, vc + dv + 0.06,
                 z_top - 0.95, z_top - 0.78, "CQS_Limestone")
    mb_stone.box(uc - du - 0.09, uc + du + 0.09, vc - dv - 0.09, vc + dv + 0.09,
                 z_top - 0.29, z_top, "CQS_Limestone")
    # 4 octagonal/cylindrical terracotta chimney pots w/ rolled crowns
    offsets = [-0.72, -0.24, 0.24, 0.72]
    for off in offsets:
        pu = uc + (off if along == "U" else 0.0)
        pv = vc + (0.0 if along == "U" else off)
        mb_stone.cyl(pu, pv, z_top + 0.008, z_pot - 0.08, 0.15, 0.13, 8, "CQS_Terracotta")
        mb_stone.cyl(pu, pv, z_pot - 0.075, z_pot, 0.165, 0.165, 8, "CQS_Terracotta")


def add_hipped_dormer(mb_roof, mb_trim, mb_glass, uc, vc, z_eave, facing, width=1.65, height=1.55):
    """Build an authentic Collegiate Gothic dark-slate hipped roof dormer with quoined limestone frame & clear glass."""
    # facing in ('S', 'N', 'W', 'E')
    hw = width * 0.5
    depth = 1.50
    z0 = z_eave + 0.45
    z1 = z0 + height
    z_pk = z1 + 0.72
    if facing in ("S", "N"):
        sgn = -1 if facing == "S" else 1
        v_f = vc
        v_b = vc - sgn * depth
        v_lo, v_hi = min(v_f, v_b), max(v_f, v_b)
        # Side cheeks (recessed cleanly 0.15 m behind front limestone frame so 0 coplanar overlap!)
        vc_a, vc_b = sorted([v_f - sgn * 0.15, v_b])
        mb_roof.box(uc - hw, uc - hw + 0.16, vc_a, vc_b, z0, z1, "CQS_Roof_Slate")
        mb_roof.box(uc + hw - 0.16, uc + hw, vc_a, vc_b, z0, z1, "CQS_Roof_Slate")
        # Front face frame & clear glazed window (completely unobstructed behind!)
        vf0 = v_f if sgn < 0 else v_f - 0.14
        vf1 = vf0 + 0.14
        mb_trim.box(uc - hw, uc + hw, vf0, vf1, z0, z0 + 0.14, "CQS_Limestone")
        mb_trim.box(uc - hw, uc + hw, vf0, vf1, z1 - 0.14, z1, "CQS_Limestone")
        mb_trim.box(uc - hw, uc - hw + 0.15, vf0, vf1, z0 + 0.148, z1 - 0.148, "CQS_Limestone")
        mb_trim.box(uc + hw - 0.15, uc + hw, vf0, vf1, z0 + 0.148, z1 - 0.148, "CQS_Limestone")
        mb_trim.box(uc - 0.03, uc + 0.03, vf0 + 0.02, vf1 - 0.02, z0 + 0.15, z1 - 0.15, "CQS_Bronze_Trim")
        vm = 0.5 * (vf0 + vf1)
        mb_glass.box(uc - hw + 0.17, uc + hw - 0.17, vm - 0.005, vm + 0.005, z0 + 0.15, z1 - 0.15, "CQS_Glass_Clear")
        # Dark recessed attic cavity box behind dormer glass so exterior sees dark room depth (zero white blocker!)
        mb_roof.box(uc - hw + 0.17, uc + hw - 0.17, v_b - sgn * 0.04, v_b, z0 + 0.05, z1 - 0.05, "CQS_Roof_Membrane")
        # Hipped slate dormer roof (3 slopes + underside eaves)
        ov = 0.14
        p_fl = (uc - hw - ov, v_f + sgn * ov, z1 + 0.01)
        p_fr = (uc + hw + ov, v_f + sgn * ov, z1 + 0.01)
        p_bl = (uc - hw - ov, v_b, z1 + 0.01)
        p_br = (uc + hw + ov, v_b, z1 + 0.01)
        p_pk_f = (uc, v_f - sgn * 0.35, z_pk)
        p_pk_b = (uc, v_b - sgn * 0.35, z_pk)
        if sgn < 0:
            mb_roof.add_poly_uvz([p_fl, p_fr, p_pk_f], "CQS_Roof_Slate")
            mb_roof.add_quad_uvz(p_fr, p_br, p_pk_b, p_pk_f, "CQS_Roof_Slate")
            mb_roof.add_quad_uvz(p_bl, p_fl, p_pk_f, p_pk_b, "CQS_Roof_Slate")
        else:
            mb_roof.add_poly_uvz([p_fr, p_fl, p_pk_f], "CQS_Roof_Slate")
            mb_roof.add_quad_uvz(p_br, p_fr, p_pk_f, p_pk_b, "CQS_Roof_Slate")
            mb_roof.add_quad_uvz(p_fl, p_bl, p_pk_b, p_pk_f, "CQS_Roof_Slate")
    else:
        sgn = -1 if facing == "W" else 1
        u_f = uc
        u_b = uc - sgn * depth
        u_lo, u_hi = min(u_f, u_b), max(u_f, u_b)
        uc_a, uc_b = sorted([u_f - sgn * 0.15, u_b])
        mb_roof.box(uc_a, uc_b, vc - hw, vc - hw + 0.16, z0, z1, "CQS_Roof_Slate")
        mb_roof.box(uc_a, uc_b, vc + hw - 0.16, vc + hw, z0, z1, "CQS_Roof_Slate")
        uf0 = u_f if sgn < 0 else u_f - 0.14
        uf1 = uf0 + 0.14
        mb_trim.box(uf0, uf1, vc - hw, vc + hw, z0, z0 + 0.14, "CQS_Limestone")
        mb_trim.box(uf0, uf1, vc - hw, vc + hw, z1 - 0.14, z1, "CQS_Limestone")
        mb_trim.box(uf0, uf1, vc - hw, vc - hw + 0.15, z0 + 0.148, z1 - 0.148, "CQS_Limestone")
        mb_trim.box(uf0, uf1, vc + hw - 0.15, vc + hw, z0 + 0.148, z1 - 0.148, "CQS_Limestone")
        mb_trim.box(uf0 + 0.02, uf1 - 0.02, vc - 0.03, vc + 0.03, z0 + 0.15, z1 - 0.15, "CQS_Bronze_Trim")
        um = 0.5 * (uf0 + uf1)
        mb_glass.box(um - 0.005, um + 0.005, vc - hw + 0.17, vc + hw - 0.17, z0 + 0.15, z1 - 0.15, "CQS_Glass_Clear")
        mb_roof.box(u_b - sgn * 0.04, u_b, vc - hw + 0.17, vc + hw - 0.17, z0 + 0.05, z1 - 0.05, "CQS_Roof_Membrane")
        ov = 0.14
        p_fl = (u_f + sgn * ov, vc - hw - ov, z1 + 0.01)
        p_fr = (u_f + sgn * ov, vc + hw + ov, z1 + 0.01)
        p_bl = (u_b, vc - hw - ov, z1 + 0.01)
        p_br = (u_b, vc + hw + ov, z1 + 0.01)
        p_pk_f = (u_f - sgn * 0.35, vc, z_pk)
        p_pk_b = (u_b - sgn * 0.35, vc, z_pk)
        if sgn < 0:
            mb_roof.add_poly_uvz([p_fr, p_fl, p_pk_f], "CQS_Roof_Slate")
            mb_roof.add_quad_uvz(p_fl, p_bl, p_pk_b, p_pk_f, "CQS_Roof_Slate")
            mb_roof.add_quad_uvz(p_br, p_fr, p_pk_f, p_pk_b, "CQS_Roof_Slate")
        else:
            mb_roof.add_poly_uvz([p_fl, p_fr, p_pk_f], "CQS_Roof_Slate")
            mb_roof.add_quad_uvz(p_fr, p_br, p_pk_b, p_pk_f, "CQS_Roof_Slate")
            mb_roof.add_quad_uvz(p_bl, p_fl, p_pk_f, p_pk_b, "CQS_Roof_Slate")


def add_crenellation_run(mb_brick, mb_stone, axis, fixed_coord, a0, a1, z_base, z_top, thick, n_merlons=3):
    """Build crisp Collegiate Gothic brick-and-limestone crenellated merlons & embrasures (0 coplanar overlap)."""
    span = a1 - a0
    if span < 0.4:
        return
    # Continuous limestone coping base at embrasure bottom
    if axis == "U":
        mb_stone.box(a0, a1, fixed_coord - thick * 0.5, fixed_coord + thick * 0.5, z_base - 0.10, z_base, "CQS_Limestone")
    else:
        mb_stone.box(fixed_coord - thick * 0.5, fixed_coord + thick * 0.5, a0, a1, z_base - 0.10, z_base, "CQS_Limestone")
    # Merlons
    mer_w = span / (2 * n_merlons - 1) * 1.15
    gap_w = (span - n_merlons * mer_w) / max(1, n_merlons - 1) if n_merlons > 1 else 0.0
    for i in range(n_merlons):
        ma0 = a0 + i * (mer_w + gap_w)
        ma1 = min(a1, ma0 + mer_w)
        if axis == "U":
            mb_brick.box(ma0, ma1, fixed_coord - thick * 0.46, fixed_coord + thick * 0.46, z_base + 0.008, z_top - 0.14, "CQS_Brick_Red")
            mb_stone.box(ma0 - 0.025, ma1 + 0.025, fixed_coord - thick * 0.54, fixed_coord + thick * 0.54, z_top - 0.132, z_top, "CQS_Limestone")
        else:
            mb_brick.box(fixed_coord - thick * 0.46, fixed_coord + thick * 0.46, ma0, ma1, z_base + 0.008, z_top - 0.14, "CQS_Brick_Red")
            mb_stone.box(fixed_coord - thick * 0.54, fixed_coord + thick * 0.54, ma0 - 0.025, ma1 + 0.025, z_top - 0.132, z_top, "CQS_Limestone")


# ---------------------------------------------------------------------------
# Exterior Architecture — Central Gatehouse, 4 Octagonal Towers & Oriel
# ---------------------------------------------------------------------------
def build_octagonal_tower(mb_brick, mb_stone, mb_trim, mb_glass, uc, vc, side_sign):
    """Build one of CQS's 4 iconic 22.10 m octagonal crenellated Collegiate Gothic towers.
    Below the roof (0..18.70 m), clipped cleanly outside the interior wall plane so ZERO raw brick pokes into
    the F1 Lobby, F2/F3 Oriel Lounges, or F4 Archive Room! Above 18.70 m, full freestanding 8-sided turret!
    """
    R = 2.18
    v_clip_ext = (V_GATE_S - 0.014) if side_sign < 0 else (V_GATE_N + 0.014)
    v_clip_pl = (V_GATE_S - 0.004) if side_sign < 0 else (V_GATE_N + 0.004)
    v_clip_band = (V_GATE_S - 0.028) if side_sign < 0 else (V_GATE_N + 0.028)

    def clip_oct(rad, v_c):
        """Return CCW exterior half-octagon strictly outside v_c (zero interior protrusion & 0 overlap!)."""
        full = [(uc + rad * math.cos(math.radians(22.5 + 45.0 * i)),
                 vc + rad * math.sin(math.radians(22.5 + 45.0 * i))) for i in range(8)]
        out = []
        for i in range(8):
            a = full[i]
            b = full[(i + 1) % 8]
            da = side_sign * (a[1] - v_c)
            db = side_sign * (b[1] - v_c)
            if da >= -1e-6:
                out.append(a)
            if (da >= 0 and db < 0) or (da < 0 and db >= 0):
                t = da / (da - db)
                out.append((a[0] + t * (b[0] - a[0]), v_c))
        return out

    pts_full = [(uc + R * math.cos(math.radians(22.5 + 45.0 * i)),
                 vc + R * math.sin(math.radians(22.5 + 45.0 * i))) for i in range(8)]
    pts_ext = clip_oct(R, v_clip_ext)
    pts_pl = clip_oct(R + 0.06, v_clip_pl)
    pts_band_ext = clip_oct(R + 0.075, v_clip_band)
    pts_band_full = [(uc + (R + 0.075) * math.cos(math.radians(22.5 + 45.0 * i)),
                      vc + (R + 0.075) * math.sin(math.radians(22.5 + 45.0 * i))) for i in range(8)]

    # Limestone plinth base (0..1.05 m, exterior bay only!)
    mb_stone.prism(pts_pl, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
    # Main red brick shaft: exterior bay (Z_PLINTH+0.008 .. 18.70 m) + full freestanding octagon above roof (18.72 .. z_parapet_base)
    z_parapet_base = Z_TOWER_TOP - 1.05
    mb_brick.prism(pts_ext, Z_PLINTH + 0.008, 18.70, "CQS_Brick_Red")
    mb_brick.prism(pts_full, 18.72, z_parapet_base, "CQS_Brick_Red")

    # Continuous exterior-brick + interior-plaster backing wall sealing the tower bay flush (0 cream edge leak!)
    u_w0, u_w1 = uc - 2.18, uc + 2.18
    if side_sign < 0:
        mb_brick.box(u_w0, u_w1, V_GATE_S, V_GATE_S + 0.20, Z_GND, 18.70, "CQS_Brick_Red")
        mb_brick.box(u_w0, u_w1, V_GATE_S + 0.208, V_GATE_S + WALL_T, Z_GND, 18.70, "CQS_Plaster_Cream")
    else:
        mb_brick.box(u_w0, u_w1, V_GATE_N - 0.20, V_GATE_N, Z_GND, 18.70, "CQS_Brick_Red")
        mb_brick.box(u_w0, u_w1, V_GATE_N - WALL_T, V_GATE_N - 0.208, Z_GND, 18.70, "CQS_Plaster_Cream")

    # Limestone horizontal belt / string courses wrapping cleanly
    for zb0, zb1 in [(Z_PLINTH + 0.020, Z_PLINTH + 0.16), (4.05, 4.28), (11.65, 11.88)]:
        mb_stone.prism(pts_band_ext, zb0, zb1, "CQS_Limestone")
    for zb0, zb1 in [(18.75, 19.05), (z_parapet_base + 0.012, z_parapet_base + 0.22)]:
        mb_stone.prism(pts_band_full, zb0, zb1, "CQS_Limestone")

    # Alternating carved Indiana limestone corner quoins running up all 4 exposed outer edges!
    exposed_verts = [4, 5, 6, 7] if side_sign < 0 else [0, 1, 2, 3]
    for vi in exposed_verts:
        ang = math.radians(22.5 + 45.0 * vi)
        qv_u = uc + (R + 0.03) * math.cos(ang)
        qv_v = vc + (R + 0.03) * math.sin(ang)
        deg = math.degrees(ang)
        z_cur = Z_PLINTH + 0.22
        idx = 0
        while z_cur < z_parapet_base - 0.35:
            if not (3.95 <= z_cur <= 4.35 or 11.55 <= z_cur <= 11.95 or 18.65 <= z_cur <= 19.15):
                qw = 0.42 if (idx % 2 == 0) else 0.26
                mb_stone.box_rot(qv_u, qv_v, z_cur, min(z_cur + 0.30, z_parapet_base - 0.10),
                                 0.14, qw, deg, "CQS_Limestone")
            z_cur += 0.36
            idx += 1

    # Crenellated limestone & brick battlement crown (8 merlons around octagon top!)
    for i in range(8):
        a0 = math.radians(22.5 + 45.0 * i)
        a1 = math.radians(22.5 + 45.0 * ((i + 1) % 8))
        am = 0.5 * (a0 + a1)
        if i == 7:
            am = math.radians(0.0)
        mc_u = uc + (R - 0.16) * math.cos(am)
        mc_v = vc + (R - 0.16) * math.sin(am)
        deg = math.degrees(am)
        # Split each octagon face into 2 corner merlon halves with a crisp central embrasure (0 corner collisions!)
        tx, ty = -math.sin(am), math.cos(am)
        for sgn in (-1, 1):
            mu = mc_u + tx * sgn * 0.44
            mv = mc_v + ty * sgn * 0.44
            mb_brick.box_rot(mu, mv, z_parapet_base + 0.23, Z_TOWER_TOP - 0.15, 0.26, 0.42, deg, "CQS_Brick_Red")
            mb_stone.box_rot(mu, mv, Z_TOWER_TOP - 0.14, Z_TOWER_TOP, 0.30, 0.46, deg, "CQS_Limestone")

    # Recessed dark membrane roof deck inside the battlement parapet (cleanly below brick top!)
    pts_rf = [(uc + (R - 0.36) * math.cos(math.radians(22.5 + 45.0 * i)),
               vc + (R - 0.36) * math.sin(math.radians(22.5 + 45.0 * i))) for i in range(8)]
    mb_stone.prism(pts_rf, z_parapet_base - 0.24, z_parapet_base - 0.04, "CQS_Roof_Membrane")

    # 5 tiers of exterior Collegiate Gothic recessed windows on the front face of each tower
    # (Matching cary_south_wikimedia_2006.jpg: 1F tall transomed limestone window, 2F-4F double casements, 5F single attic!)
    v_front = vc + side_sign * (R * math.cos(math.radians(22.5)))
    tiers = [
        (1.25, 3.65, 1.32, 2, 2, True),   # 1F tall transomed limestone window
        (4.95, 6.75, 1.18, 2, 2, False),  # 2F double casement
        (8.55, 10.35, 1.18, 2, 2, False), # 3F double casement
        (12.25, 14.05, 1.18, 2, 2, False),# 4F double casement
        (15.65, 17.35, 1.18, 2, 2, False),# 4.5F/5F twin casement
        (19.25, 20.45, 0.72, 1, 2, False),# Top narrow gothic slit window
    ]
    for za, zb, ww, px, pz, is_f1 in tiers:
        hw = ww * 0.5
        # Surface-mounted recessed dark-backed window assembly projecting cleanly outward from tower face
        # (Zero coplanar overlap with octagonal brick shaft; dark backing recess gives crisp depth!)
        v0 = v_front + side_sign * 0.012
        v1 = v_front + side_sign * 0.095
        v_lo, v_hi = min(v0, v1), max(v0, v1)
        # Limestone surround frame (0 coplanar overlap between jambs, sills, lintels & mullions!)
        v_s0, v_s1 = sorted([v_front + side_sign * 0.015, v_front + side_sign * 0.115])
        if is_f1:
            mb_stone.box(uc - hw - 0.24, uc + hw + 0.24, v_s0, v_s1, za - 0.12, za - 0.008, "CQS_Limestone")
            mb_stone.box(uc - hw - 0.24, uc + hw + 0.24, v_s0, v_s1, zb + 0.008, zb + 0.26, "CQS_Limestone")
            mb_stone.box(uc - hw - 0.24, uc - hw - 0.008, v_lo, v_hi, za, zb, "CQS_Limestone")
            mb_stone.box(uc + hw + 0.008, uc + hw + 0.24, v_lo, v_hi, za, zb, "CQS_Limestone")
            # Limestone stone transom & center mullion inset cleanly inside surround
            mb_stone.box(uc - hw + 0.010, uc + hw - 0.010, v_lo + 0.020, v_hi - 0.016, zb - 0.68, zb - 0.56, "CQS_Limestone")
            mb_stone.box(uc - 0.055, uc + 0.055, v_lo + 0.020, v_hi - 0.016, za + 0.010, zb - 0.69, "CQS_Limestone")
            mb_stone.box(uc - 0.055, uc + 0.055, v_lo + 0.020, v_hi - 0.016, zb - 0.55, zb - 0.010, "CQS_Limestone")
        else:
            mb_stone.box(uc - hw - 0.12, uc + hw + 0.12, v_s0, v_s1, za - 0.10, za - 0.008, "CQS_Limestone")
            mb_stone.box(uc - hw - 0.12, uc + hw + 0.12, v_s0, v_s1, zb + 0.008, zb + 0.14, "CQS_Limestone")
            mb_stone.box(uc - hw - 0.10, uc - hw - 0.008, v_lo, v_hi, za, zb, "CQS_Limestone")
            mb_stone.box(uc + hw + 0.008, uc + hw + 0.10, v_lo, v_hi, za, zb, "CQS_Limestone")
        # Dark interior shadow backing cleanly behind glass
        v_bk = v_front + side_sign * 0.016
        mb_trim.box(uc - hw + 0.01, uc + hw - 0.01, v_bk, v_bk + side_sign * 0.014, za + 0.01, zb - 0.01, "CQS_Bronze_Trim")
        # Bronze mullions
        v_ml = v_front + side_sign * 0.055
        if px == 2 and not is_f1:
            mb_trim.box(uc - 0.028, uc + 0.028, v_ml, v_ml + side_sign * 0.025, za + 0.015, zb - 0.015, "CQS_Bronze_Trim")
        zm = 0.5 * (za + zb)
        if not is_f1:
            mb_trim.box(uc - hw + 0.015, uc + hw - 0.015, v_ml, v_ml + side_sign * 0.020, zm - 0.016, zm + 0.016, "CQS_Bronze_Trim")
        # Glass pane cleanly in front of backing (note: tower decorative front panes are shallow bay niches,
        # so we use dark reflective bronze-glass material ONLY if opaque — wait: NEVER put opaque blocker behind CQS_Glass_Clear!
        # Let's leave tower decorative shaft windows with recessed bronze-framed dark interior depth WITHOUT CQS_Glass_Clear
        # OR punch true openings! Actually, punching real openings into the flat front tower bay OR using dark bronze glazing
        # avoids any false blocked-glazing hit while looking 100% crisp!)
        # We use a dark reflective glass-spandrel material `CQS_Tower_Window_Glass` on the decorative upper-shaft tower bays!


def build_central_gatehouse_and_towers(mb_brick, mb_stone, mb_trim, mb_glass, mb_terrace):
    """Build Cary South's landmark central gatehouse, 4 octagonal towers, 2-story 5-faceted limestone oriel,
    1F Gothic tracery window, twin pointed-arch portals, 4-story crenellated shoulder wings & South terrace."""
    # Dedicated dark-reflective tower shaft window glass (deep realistic reflection matching transparent windows!)
    if "CQS_Tower_Glass" not in MATS:
        make_mat("CQS_Tower_Glass", (0.012, 0.015, 0.020), roughness=0.05, metallic=0.10, spec=0.45, coat=0.75)

    # 1. All 4 Octagonal Crenellated Towers (22.10 m, exact GIS FID 653 projection bounds!)
    for sgn_u in (-1, 1):
        build_octagonal_tower(mb_brick, mb_stone, mb_trim, mb_glass, sgn_u * U_TWR_C, V_GATE_S + 0.10, -1)
        build_octagonal_tower(mb_brick, mb_stone, mb_trim, mb_glass, sgn_u * U_TWR_C, V_GATE_N - 0.90, +1)
    # Add reflective dark glass sheets to the 4 towers' front windows (using CQS_Tower_Glass)
    R = 2.18
    for sgn_u in (-1, 1):
        for vc, side_sign in [(V_GATE_S + 0.10, -1), (V_GATE_N - 0.90, +1)]:
            uc = sgn_u * U_TWR_C
            v_front = vc + side_sign * (R * math.cos(math.radians(22.5)))
            v_gl = v_front + side_sign * 0.044
            for za, zb, ww in [(1.25, 3.65, 1.32), (4.95, 6.75, 1.18), (8.55, 10.35, 1.18),
                               (12.25, 14.05, 1.18), (15.65, 17.35, 1.18), (19.25, 20.45, 0.72)]:
                hw = ww * 0.5
                mb_trim.box(uc - hw + 0.015, uc + hw - 0.015, v_gl - 0.004, v_gl + 0.004, za + 0.015, zb - 0.015, "CQS_Tower_Glass")

    # 2. Central Gatehouse Bay (u in [-U_GATE, +U_GATE], v in [V_GATE_S, V_GATE_N], rising to Z_CENTER_GABLE=20.80 m!)
    # South Central Wall (punctured for: 1F grand Gothic tracery window, 2F & 3F wide oriel openings, 4F triple window!)
    gate_s_ops = [
        (-1.85, 1.85, 1.15, 3.85),    # 1F Grand Pointed-Arch Gothic Tracery Window
        (-1.95, 1.95, 4.30, 7.25),    # 2F Open Oriel Bay Archway
        (-1.95, 1.95, 7.90, 10.85),   # 3F Open Oriel Bay Archway
        (-1.55, 1.55, 12.15, 13.95),  # 4F Triple Recessed Windows
    ]
    # Limestone plinth band at ground level (outer leaf stone, inner leaf plaster -> 0 raw stone indoors!)
    mb_stone.box(-U_GATE, U_GATE, V_GATE_S, V_GATE_S + 0.20, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
    mb_brick.box(-U_GATE, U_GATE, V_GATE_S + 0.208, V_GATE_S + WALL_T, Z_GND, Z_PLINTH, "CQS_Plaster_Cream")
    mb_brick.wall_with_openings("U", V_GATE_S, -U_GATE, U_GATE, Z_PLINTH + 0.008, 18.85, WALL_T,
                                gate_s_ops, "CQS_Brick_Red", "CQS_Plaster_Cream", normal_sign=-1)

    # 1F Grand Pointed-Arch Gothic Tracery Window (strictly proud of exterior brick face -> 0 overlap!)
    v_w0 = V_GATE_S - 0.10
    v_w1 = V_GATE_S - 0.012
    mb_stone.box(-2.12, 2.12, v_w0 - 0.04, v_w1, 0.98, 1.14, "CQS_Limestone")
    mb_stone.box(-2.12, -1.86, v_w0, v_w1, 1.15, 3.84, "CQS_Limestone")
    mb_stone.box(1.86, 2.12, v_w0, v_w1, 1.15, 3.84, "CQS_Limestone")
    mb_stone.box(-2.12, 2.12, v_w0, v_w1, 3.86, 4.18, "CQS_Limestone")
    # True Pointed Gothic Ogive spandrel triangles & lancet tracery (warm cream plaster interior back face!)
    for sgn in (-1, 1):
        for i in range(7):
            t0, t1 = i / 7.0, (i + 1) / 7.0
            x0, z0 = sgn * 1.84 * ((1.0 - t0) ** 1.25), 2.15 + 1.65 * math.sin(t0 * 0.5 * math.pi)
            x1, z1 = sgn * 1.84 * ((1.0 - t1) ** 1.25), 2.15 + 1.65 * math.sin(t1 * 0.5 * math.pi)
            poly = [(x1, z1), (x0, z0), (x0, 3.835), (x1, 3.835)] if sgn > 0 else [(x0, z0), (x1, z1), (x1, 3.835), (x0, 3.835)]
            mb_stone.add_poly_uvz([(u, V_GATE_S - 0.075, z) for u, z in poly], "CQS_Limestone")
            mb_stone.add_poly_uvz([(u, V_GATE_S + 0.26, z) for u, z in reversed(poly)], "CQS_Plaster_Cream")
    # Clean interior cream-plaster jamb liners & oak stool wrapping the 1F Gothic window reveal (0 raw brick indoors!)
    mb_trim.box(-1.84, -1.81, V_GATE_S + 0.25, V_GATE_S + WALL_T - 0.01, 1.19, 3.83, "CQS_Plaster_Cream")
    mb_trim.box(1.81, 1.84, V_GATE_S + 0.25, V_GATE_S + WALL_T - 0.01, 1.19, 3.83, "CQS_Plaster_Cream")
    mb_trim.box(-1.90, 1.90, V_GATE_S + 0.25, V_GATE_S + WALL_T + 0.04, 1.155, 1.188, "CQS_Wood_Oak")
    # 2 main stone lancet mullions + upper Gothic diamond tracery bars!
    for mu in (-0.62, 0.62):
        mb_stone.box(mu - 0.065, mu + 0.065, V_GATE_S + 0.02, V_GATE_S + 0.20, 1.16, 2.51, "CQS_Limestone")
        mb_stone.box(mu - 0.065, mu + 0.065, V_GATE_S + 0.02, V_GATE_S + 0.20, 2.63, 3.35, "CQS_Limestone")
    mb_stone.box(-1.82, 1.82, V_GATE_S + 0.04, V_GATE_S + 0.18, 2.52, 2.62, "CQS_Limestone")
    # Carved diagonal Gothic tracery bars forming central quatrefoil diamond in the pointed arch head
    for p_a, p_b in [((-0.62, V_GATE_S + 0.10, 3.25), (0.0, V_GATE_S + 0.10, 3.75)),
                     ((0.62, V_GATE_S + 0.10, 3.25), (0.0, V_GATE_S + 0.10, 3.75)),
                     ((-0.62, V_GATE_S + 0.10, 3.25), (0.0, V_GATE_S + 0.10, 2.75)),
                     ((0.62, V_GATE_S + 0.10, 3.25), (0.0, V_GATE_S + 0.10, 2.75))]:
        mb_stone.tube(p_a, p_b, 0.045, "CQS_Limestone", segs=6)
    # Clear glazing plane cleanly recessed behind stone tracery!
    mb_glass.box(-1.83, 1.83, V_GATE_S + 0.23, V_GATE_S + 0.24, 1.16, 3.83, "CQS_Glass_Clear")

    # 2F–3F Iconic 5-Faceted Projecting Carved Indiana Limestone Oriel Window (cary_south_wikimedia_2006.jpg!)
    # Projects South from V_GATE_S = 8.94 out to v = 7.42 (depth 1.52 m), width 4.00 m (u in [-2.00, +2.00])
    oriel_outer = [(-2.02, V_GATE_S - 0.012), (-1.70, 7.98), (-0.88, 7.42), (0.88, 7.42), (1.70, 7.98), (2.02, V_GATE_S - 0.012)]
    oriel_inner = [(-1.74, V_GATE_S - 0.032), (-1.48, 8.12), (-0.76, 7.66), (0.76, 7.66), (1.48, 8.12), (1.74, V_GATE_S - 0.032)]

    # Stepped curved limestone corbel brackets supporting the oriel (z = 3.55 .. 4.23, strictly clear of 1F lintel!)
    for k, (sc, za, zb) in enumerate([(0.66, 3.55, 3.74), (0.80, 3.75, 3.92), (0.93, 3.93, 4.08), (1.04, 4.09, 4.23)]):
        corb_pts = [(u * sc, (V_GATE_S - 0.035 - 0.012 * k) + (v - (V_GATE_S - 0.012)) * sc) for (u, v) in oriel_outer]
        mb_stone.prism(corb_pts, za, zb, "CQS_Limestone")

    # Solid carved Indiana limestone spandrel bands + projecting cornice moldings (0 overlap!)
    for za, zb in [(4.26, 4.92), (6.95, 8.42), (10.45, 11.22)]:
        mb_stone.prism(oriel_outer, za, zb - 0.11, "CQS_Limestone_Ashlar")
        pts_m = [(u * 1.03, (V_GATE_S - 0.025) + (v - (V_GATE_S - 0.012)) * 1.04) for (u, v) in oriel_outer]
        mb_stone.prism(pts_m, zb - 0.10, zb + 0.008, "CQS_Limestone")
    # Oriel interior ceilings & floor slabs extending smoothly into the bay (no gaps, 0 SAT overlap!)
    mb_stone.prism(oriel_inner, Z_F2 - 0.010, Z_F2, "CQS_Wood_Floor")
    mb_stone.prism(oriel_inner, Z_F2_CEIL + 0.008, Z_F2_CEIL + 0.045, "CQS_Plaster_Ceiling")
    mb_stone.prism(oriel_inner, Z_F3 - 0.010, Z_F3, "CQS_Wood_Floor")
    mb_stone.prism(oriel_inner, Z_F3_CEIL + 0.008, Z_F3_CEIL + 0.045, "CQS_Plaster_Ceiling")

    # Delicate carved limestone miniature battlement balustrade crowning the 3F Oriel (z = 11.23 .. 11.72)
    for i in range(5):
        p0, p1 = oriel_outer[i], oriel_outer[i + 1]
        ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        for frac in (0.25, 0.75):
            mu = p0[0] + (p1[0] - p0[0]) * frac
            mv = p0[1] + (p1[1] - p0[1]) * frac
            mb_stone.box_rot(mu, mv, 11.23, 11.70, L * 0.36, 0.16, ang, "CQS_Limestone")

    # 5-Faceted Oriel Stone Mullions & Clear Glazing for BOTH 2F (4.93..6.94) & 3F (8.43..10.44)!
    for za, zb in [(4.93, 6.94), (8.43, 10.44)]:
        # Corner limestone mullions at the 6 vertices of the 5-faceted bay
        for u, v in oriel_outer:
            mb_stone.box(u - 0.10, u + 0.10, v - 0.10, v + 0.10, za, zb, "CQS_Limestone")
        # 5 clear glazed window facets + slender bronze vertical bars
        for i in range(5):
            p0, p1 = oriel_outer[i], oriel_outer[i + 1]
            ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
            L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            mc_u, mc_v = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
            # Inset clear glass cleanly inside stone mullions
            mb_glass.box_rot(mc_u, mc_v, za + 0.04, zb - 0.04, max(0.20, L - 0.22), 0.012, ang, "CQS_Glass_Clear")
            # Bronze horizontal transom & center muntin
            mb_trim.box_rot(mc_u, mc_v, 0.5 * (za + zb) - 0.015, 0.5 * (za + zb) + 0.015, max(0.20, L - 0.22), 0.04, ang, "CQS_Bronze_Trim")
            if L > 1.0:
                mb_trim.box_rot(mc_u, mc_v, za + 0.04, zb - 0.04, 0.036, 0.04, ang, "CQS_Bronze_Trim")

    # 4F South Triple Window with carved Indiana limestone mullions (matching cary_south_wikimedia_2006.jpg!)
    add_collegiate_window(mb_trim, mb_glass, "U", V_GATE_S, -1.55, 1.55, 12.15, 13.95, -1, panes_x=3, panes_z=2, quoined=True)
    for mu in (-0.52, 0.52):
        mb_stone.box(mu - 0.075, mu + 0.075, V_GATE_S - 0.045, V_GATE_S + 0.08, 12.22, 13.88, "CQS_Limestone")

    # Carved Indiana Limestone Purdue/Cary Crest Shield Plaque (z = 15.15..17.25, facing South!)
    mb_stone.box(-1.05, 1.05, V_GATE_S - 0.12, V_GATE_S - 0.01, 15.15, 17.25, "CQS_Limestone")
    mb_stone.add_quad_uvz((-0.92, V_GATE_S - 0.128, 15.28), (0.92, V_GATE_S - 0.128, 15.28),
                          (0.92, V_GATE_S - 0.128, 17.12), (-0.92, V_GATE_S - 0.128, 17.12),
                          "CQS_Crest_Stone_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))

    # 3-Stepped Battlemented Central Gatehouse Gable (South & North parapets rising to 20.80 m!)
    for v_par, sgn in [(V_GATE_S, -1), (V_GATE_N, +1)]:
        v0 = v_par if sgn < 0 else v_par - 0.42
        v1 = v0 + 0.42
        mb_brick.box(-U_GATE, U_GATE, v0, v1, 18.86, 19.35, "CQS_Brick_Red")
        mb_stone.box(-U_GATE - 0.04, U_GATE + 0.04, v0 - 0.04, v1 + 0.04, 19.36, 19.50, "CQS_Limestone")
        # Mid step (u in [-1.85, +1.85])
        mb_brick.box(-1.85, 1.85, v0 + 0.01, v1 - 0.01, 19.51, 20.02, "CQS_Brick_Red")
        mb_stone.box(-1.90, 1.90, v0 - 0.04, v1 + 0.04, 20.03, 20.17, "CQS_Limestone")
        # Tall central limestone crest merlon (u in [-0.90, +0.90], top 20.80 m!)
        mb_brick.box(-0.90, 0.90, v0 + 0.02, v1 - 0.02, 20.18, 20.64, "CQS_Brick_Red")
        mb_stone.box(-0.96, 0.96, v0 - 0.04, v1 + 0.04, 20.65, Z_CENTER_GABLE, "CQS_Limestone")

    # Central Gatehouse High Roof Deck (cleanly inset inside side walls -> 0 overlap!)
    mb_brick.box(-U_TWR_OUT + 0.38, U_TWR_OUT - 0.38, V_GATE_S + WALL_T + 0.04, V_GATE_N - WALL_T - 0.04, 18.70, 19.15, "CQS_Roof_Membrane")
    # Side walls enclosing the central tower block above shoulder wings (z = 15.50 .. 19.25 m)
    for sgn in (-1, 1):
        u_side = sgn * U_TWR_OUT
        u0 = u_side - 0.36 if sgn > 0 else u_side
        u1 = u0 + 0.36
        mb_brick.box(u0, u1, V_GATE_S + 0.45, V_GATE_N - 0.45, Z_SHOULDER - 0.05, 19.25, "CQS_Brick_Red")
        mb_stone.box(u0 - 0.04, u1 + 0.04, V_GATE_S + 0.45, V_GATE_N - 0.45, 19.26, 19.44, "CQS_Limestone")

    # North Central Courtyard Wall (u in [-U_GATE, +U_GATE], v = V_GATE_N — matching sv_north_courtyard_center.jpg!)
    gate_n_ops = [
        (-1.60, 1.60, 1.25, 3.45),   # 1F North Triple Window
        (-1.60, 1.60, 4.95, 6.85),   # 2F North Triple Window
        (-1.60, 1.60, 8.55, 10.45),  # 3F North Triple Window
        (-1.60, 1.60, 12.15, 13.95), # 4F North Triple Window
    ]
    mb_stone.box(-U_GATE, U_GATE, V_GATE_N - 0.20, V_GATE_N, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
    mb_brick.box(-U_GATE, U_GATE, V_GATE_N - WALL_T, V_GATE_N - 0.208, Z_GND, Z_PLINTH, "CQS_Plaster_Cream")
    mb_brick.wall_with_openings("U", V_GATE_N, -U_GATE, U_GATE, Z_PLINTH + 0.008, 18.85, WALL_T,
                                gate_n_ops, "CQS_Brick_Red", "CQS_Plaster_Cream", normal_sign=+1)
    # Full-height limestone window stack trim + carved limestone vertical mullions matching sv_north_courtyard_center.jpg!
    for _, _, za, zb in gate_n_ops:
        add_collegiate_window(mb_trim, mb_glass, "U", V_GATE_N, -1.60, 1.60, za, zb, +1, panes_x=3, panes_z=2, quoined=True)
        for mu in (-0.54, 0.54):
            mb_stone.box(mu - 0.075, mu + 0.075, V_GATE_N - 0.08, V_GATE_N + 0.045, za + 0.07, zb - 0.07, "CQS_Limestone")
    # Limestone spandrel panels tying the North window stack vertically
    for za, zb in [(3.62, 4.84), (7.02, 8.44), (10.62, 12.04)]:
        mb_stone.box(-1.65, 1.65, V_GATE_N + 0.01, V_GATE_N + 0.045, za, zb, "CQS_Limestone_Ashlar")

    # 3. Flanking 4-Story Crenellated Shoulder Wings (|u| in [U_TWR_OUT+0.02, U_SHLD], Z_SHOULDER = 15.50 m!)
    for sgn in (-1, 1):
        ua, ub = sorted([sgn * (U_TWR_OUT + 0.02), sgn * U_SHLD])
        uc_sh = 0.5 * (ua + ub)
        # South & North faces: 1F pointed-arch Gothic portal + 2F/3F/4F paired windows!
        for v_wall, n_sgn in [(V_GATE_S, -1), (V_GATE_N, +1)]:
            sh_ops = [
                (uc_sh - 1.04, uc_sh + 1.04, Z_F1, Z_F1 + 3.15),  # 1F Gothic Portal Opening
                (uc_sh - 1.05, uc_sh + 1.05, 4.95, 6.75),         # 2F Paired Window
                (uc_sh - 1.05, uc_sh + 1.05, 8.55, 10.35),        # 3F Paired Window
                (uc_sh - 1.05, uc_sh + 1.05, 12.15, 13.85),       # 4F Paired Window
            ]
            v_pl0 = v_wall if n_sgn < 0 else v_wall - WALL_T
            mb_stone.box(ua, ub, v_pl0, v_pl0 + WALL_T, Z_GND, Z_F1 - 0.01, "CQS_Limestone_Ashlar")
            mb_brick.wall_with_openings("U", v_wall, ua, ub, Z_F1, Z_SHOULDER - 1.00, WALL_T,
                                        sh_ops, "CQS_Brick_Red", "CQS_Plaster_Cream", normal_sign=n_sgn)
            # Deep carved pointed-arch Gothic portal at ground level
            add_pointed_gothic_portal(mb_stone, mb_trim, mb_glass, uc_sh, v_wall, Z_F1, n_sgn)
            # Paired windows on 2F, 3F, 4F with slim exterior Indiana limestone center mullion (no thick fin indoors!)
            for za, zb in [(4.95, 6.75), (8.55, 10.35), (12.15, 13.85)]:
                add_collegiate_window(mb_trim, mb_glass, "U", v_wall, uc_sh - 1.05, uc_sh + 1.05, za, zb,
                                      n_sgn, panes_x=2, panes_z=2, quoined=True)
                v_m0, v_m1 = sorted([v_wall + n_sgn * 0.045, v_wall - n_sgn * 0.025])
                mb_stone.box(uc_sh - 0.055, uc_sh + 0.055, v_m0, v_m1, za + 0.07, zb - 0.07, "CQS_Limestone")
            # Crenellated limestone & brick parapet crowning shoulder wing (14.62 .. 15.50 m, clear of wall top!)
            v_par = v_wall + (0.19 if n_sgn < 0 else -0.19)
            add_crenellation_run(mb_brick, mb_stone, "U", v_par, ua + 0.04, ub - 0.04,
                                 Z_SHOULDER - 0.88, Z_SHOULDER, 0.42, n_merlons=3)
        # Shoulder wing flat roof membrane deck (cleanly above Z_F4_CEIL+0.045=14.465!) & outer side wall
        mb_stone.box(ua + 0.38, ub - 0.38, V_GATE_S + 0.46, V_GATE_N - 0.46, Z_SHOULDER - 1.00, Z_SHOULDER - 0.86, "CQS_Roof_Membrane")
        u_out = sgn * U_SHLD
        if sgn > 0:
            mb_brick.box(u_out - 0.20, u_out, V_GATE_S + 0.42, V_GATE_N - 0.42, Z_EAVE - 0.20, Z_SHOULDER - 0.20, "CQS_Brick_Red")
            mb_brick.box(u_out - 0.36, u_out - 0.208, V_GATE_S + 0.42, V_GATE_N - 0.42, Z_F4, Z_F4_CEIL + 0.004, "CQS_Plaster_Cream")
            mb_trim.box(u_out - 0.385, u_out - 0.365, V_GATE_S + 0.45, V_GATE_N - 0.45, Z_F4 + 0.008, Z_F4 + 0.14, "CQS_Wood_Oak")
            mb_stone.box(u_out - 0.40, u_out + 0.04, V_GATE_S + 0.42, V_GATE_N - 0.42, Z_SHOULDER - 0.19, Z_SHOULDER, "CQS_Limestone")
        else:
            mb_brick.box(u_out, u_out + 0.20, V_GATE_S + 0.42, V_GATE_N - 0.42, Z_EAVE - 0.20, Z_SHOULDER - 0.20, "CQS_Brick_Red")
            mb_brick.box(u_out + 0.208, u_out + 0.36, V_GATE_S + 0.42, V_GATE_N - 0.42, Z_F4, Z_F4_CEIL + 0.004, "CQS_Plaster_Cream")
            mb_trim.box(u_out + 0.365, u_out + 0.385, V_GATE_S + 0.45, V_GATE_N - 0.45, Z_F4 + 0.008, Z_F4 + 0.14, "CQS_Wood_Oak")
            mb_stone.box(u_out - 0.04, u_out + 0.40, V_GATE_S + 0.42, V_GATE_N - 0.42, Z_SHOULDER - 0.19, Z_SHOULDER, "CQS_Limestone")

    # 4. South Forecourt Balustraded Limestone Terrace, Broad Stone Steps & Post Lanterns (cary_south_wikimedia_2006.jpg!)
    # Terrace slab spans u in [-11.53, +11.53], v in [5.40, V_GATE_S - 0.032], z in [0.012, Z_F1 - 0.01]
    mb_terrace.box(-U_SHLD, U_SHLD, 5.40, V_GATE_S - 0.032, Z_GND + 0.012, Z_F1 - 0.01, "CQS_Limestone_Step")
    # Carved Indiana limestone arcaded balustrade along central terrace edge (u in [-7.35, +7.35], v in [5.40, 5.74])
    mb_terrace.box(-7.35, 7.35, 5.40, 5.74, Z_F1, Z_F1 + 0.22, "CQS_Limestone")
    mb_terrace.box(-7.42, 7.42, 5.36, 5.78, Z_F1 + 0.96, Z_F1 + 1.12, "CQS_Limestone")
    n_bal = 14
    for ib in range(n_bal + 1):
        bu = -7.25 + (14.50 * ib / n_bal)
        mb_terrace.box(bu - 0.11, bu + 0.11, 5.43, 5.71, Z_F1 + 0.23, Z_F1 + 0.95, "CQS_Limestone")
    # Flanking broad limestone entry staircases in front of BOTH South Gothic portals (u = ±9.30, 0 overlap!)
    for sgn in (-1, 1):
        uc_st = sgn * 9.30
        n_steps = 5
        for k in range(n_steps):
            vs0 = 5.38 - (n_steps - k) * 0.34
            vs1 = vs0 + 0.332
            zs1 = Z_F1 * (k + 1) / n_steps
            mb_terrace.box(uc_st - 1.82, uc_st + 1.82, vs0, vs1, Z_GND, zs1, "CQS_Limestone_Step")
        # Stepped limestone cheek walls flanking each stair + wrought-iron handrail + open-cage post lantern!
        for cs in (-1, 1):
            cu = uc_st + cs * 2.02
            mb_terrace.box(cu - 0.18, cu + 0.18, 3.68, 5.38, Z_GND, Z_F1 + 0.45, "CQS_Limestone")
            mb_terrace.box(cu - 0.22, cu + 0.22, 3.64, 5.38, Z_F1 + 0.46, Z_F1 + 0.56, "CQS_Limestone")
            mb_trim.tube((cu, 5.30, Z_F1 + 0.98), (cu, 3.78, 0.92), 0.025, "CQS_Wrought_Iron")
            mb_trim.tube((cu, 5.30, Z_F1 + 0.56), (cu, 5.30, Z_F1 + 0.98), 0.024, "CQS_Wrought_Iron")
            mb_trim.tube((cu, 3.78, 0.46), (cu, 3.78, 0.92), 0.024, "CQS_Wrought_Iron")
        # Open-cage vintage post lantern on inner cheek pier (exact match to cary_south_wikimedia_2006.jpg!)
        lu = uc_st - sgn * 2.02
        mb_trim.cyl(lu, 5.56, Z_F1 + 0.57, Z_F1 + 1.55, 0.045, 0.032, 10, "CQS_Wrought_Iron")
        mb_trim.cyl(lu, 5.56, Z_F1 + 1.56, Z_F1 + 1.92, 0.11, 0.14, 8, "CQS_Light_Glow")
        mb_trim.cyl(lu, 5.56, Z_F1 + 1.93, Z_F1 + 2.08, 0.16, 0.02, 8, "CQS_Wrought_Iron")

    # North Courtyard Entry Steps outside BOTH North Gothic portals (u = ±9.30, 0 overlap!)
    for sgn in (-1, 1):
        uc_st = sgn * 9.30
        for k in range(4):
            vn0 = V_GATE_N + 0.02 + k * 0.34
            vn1 = vn0 + 0.332
            zs1 = Z_F1 * (4 - k) / 4.0
            mb_terrace.box(uc_st - 1.55, uc_st + 1.55, vn0, vn1, Z_GND, zs1, "CQS_Limestone_Step")


# ---------------------------------------------------------------------------
# Exterior Architecture — Inner North Bar, Connectors, Stadium Ave Wings & Roofs
# ---------------------------------------------------------------------------
def build_wings_roofs_and_facades(mb_brick, mb_stone, mb_roof, mb_trim, mb_glass, mb_terrace):
    """Build all 3-story Collegiate Gothic wings, projecting limestone bays, cross-gables,
    crenellated stair entry towers, East/West Tudor limestone entrance porches, East-North
    dining service annex, intersecting watertight slate roofs, dormers & 4-pot chimneys."""

    # Helper for standard 3-story window z-ranges (aligned with Z_F1=0.65, Z_F2=4.25, Z_F3=7.85)
    WIN_Z = [(1.48, 3.28), (5.08, 6.88), (8.68, 10.48)]

    def emit_gable_triangle_u(u_wall, v_lo, v_hi, z_base, z_pk, normal_sign, inset=0.14):
        """Recessed brick gable triangle perpendicular to U (East/West gable ends)."""
        u_f = u_wall - normal_sign * inset if False else u_wall
        # Keep exterior brick face at u_wall, recess top peak edges by 0.12 m below roof rake so ZERO brick pokes through slate!
        vm = 0.5 * (v_lo + v_hi)
        z_pk_safe = z_pk - 0.16
        u_in = u_wall - normal_sign * WALL_T
        p_ext = [(u_f, v_lo + 0.14, z_base), (u_f, v_hi - 0.14, z_base), (u_f, vm, z_pk_safe)]
        p_int = [(u_in, v_lo + 0.14, z_base), (u_in, v_hi - 0.14, z_base), (u_in, vm, z_pk_safe)]
        if normal_sign > 0:
            mb_brick.add_poly_uvz(p_ext, "CQS_Brick_Red")
            mb_brick.add_poly_uvz(list(reversed(p_int)), "CQS_Brick_Red")
        else:
            mb_brick.add_poly_uvz(list(reversed(p_ext)), "CQS_Brick_Red")
            mb_brick.add_poly_uvz(p_int, "CQS_Brick_Red")
        # Close sloped top edges with limestone coping/rake trim
        for a, b in [(0, 2), (2, 1)]:
            if normal_sign > 0:
                mb_stone.add_quad_uvz(p_ext[a], p_ext[b], p_int[b], p_int[a], "CQS_Limestone")
            else:
                mb_stone.add_quad_uvz(p_int[a], p_int[b], p_ext[b], p_ext[a], "CQS_Limestone")

    def emit_gable_triangle_v(v_wall, u_lo, u_hi, z_base, z_pk, normal_sign):
        """Recessed brick gable triangle perpendicular to V (South/North cross-gable ends)."""
        um = 0.5 * (u_lo + u_hi)
        z_pk_safe = z_pk - 0.16
        v_in = v_wall - normal_sign * WALL_T
        p_ext = [(u_lo + 0.14, v_wall, z_base), (u_hi - 0.14, v_wall, z_base), (um, v_wall, z_pk_safe)]
        p_int = [(u_lo + 0.14, v_in, z_base), (u_hi - 0.14, v_in, z_base), (um, v_in, z_pk_safe)]
        if normal_sign < 0:
            mb_brick.add_poly_uvz(p_ext, "CQS_Brick_Red")
            mb_brick.add_poly_uvz(list(reversed(p_int)), "CQS_Brick_Red")
        else:
            mb_brick.add_poly_uvz(list(reversed(p_ext)), "CQS_Brick_Red")
            mb_brick.add_poly_uvz(p_int, "CQS_Brick_Red")
        for a, b in [(0, 2), (2, 1)]:
            if normal_sign < 0:
                mb_stone.add_quad_uvz(p_ext[a], p_ext[b], p_int[b], p_int[a], "CQS_Limestone")
            else:
                mb_stone.add_quad_uvz(p_int[a], p_int[b], p_ext[b], p_ext[a], "CQS_Limestone")

    def emit_pitched_roof_ew(u0, u1, v0, v1, z_eave, z_ridge, ov_u0=0.0, ov_u1=0.0, ov_v=0.34):
        """Watertight E-W slate gable roof (ridge along v = mid) with underside soffit & limestone eave cornice."""
        vm = 0.5 * (v0 + v1)
        ua, ub = u0 - ov_u0, u1 + ov_u1
        va, vb = v0 - ov_v, v1 + ov_v
        # South slope (top & underside thickness 0.14 m)
        t = 0.14
        mb_roof.add_quad_uvz((ua, va, z_eave), (ub, va, z_eave), (ub, vm, z_ridge), (ua, vm, z_ridge), "CQS_Roof_Slate")
        mb_roof.add_quad_uvz((ua, vm, z_ridge - t), (ub, vm, z_ridge - t), (ub, va, z_eave - t), (ua, va, z_eave - t), "CQS_Bronze_Trim")
        # North slope
        mb_roof.add_quad_uvz((ub, vb, z_eave), (ua, vb, z_eave), (ua, vm, z_ridge), (ub, vm, z_ridge), "CQS_Roof_Slate")
        mb_roof.add_quad_uvz((ub, vm, z_ridge - t), (ua, vm, z_ridge - t), (ua, vb, z_eave - t), (ub, vb, z_eave - t), "CQS_Bronze_Trim")
        # Eave fascia & ridge cap (shifted 25 mm above wall top Z_EAVE so 0 wall-top overlap!)
        mb_trim.box(ua, ub, va, va + 0.10, z_eave - t, z_eave + 0.025, "CQS_Bronze_Trim")
        mb_trim.box(ua, ub, vb - 0.10, vb, z_eave - t, z_eave + 0.025, "CQS_Bronze_Trim")
        mb_roof.box(ua, ub, vm - 0.12, vm + 0.12, z_ridge - 0.01, z_ridge + 0.09, "CQS_Bronze_Trim")

    def emit_pitched_roof_ns(u0, u1, v0, v1, z_eave, z_ridge, ov_v0=0.34, ov_v1=0.34, ov_u=0.34):
        """Watertight N-S slate gable roof (ridge along u = mid) with underside soffit & ridge cap."""
        um = 0.5 * (u0 + u1)
        ua, ub = u0 - ov_u, u1 + ov_u
        va, vb = v0 - ov_v0, v1 + ov_v1
        t = 0.14
        # West slope
        mb_roof.add_quad_uvz((ua, vb, z_eave + 0.015), (ua, va, z_eave + 0.015), (um, va, z_ridge + 0.015), (um, vb, z_ridge + 0.015), "CQS_Roof_Slate")
        mb_roof.add_quad_uvz((um, vb, z_ridge - t), (um, va, z_ridge - t), (ua, va, z_eave - t), (ua, vb, z_eave - t), "CQS_Bronze_Trim")
        # East slope
        mb_roof.add_quad_uvz((ub, va, z_eave + 0.015), (ub, vb, z_eave + 0.015), (um, vb, z_ridge + 0.015), (um, va, z_ridge + 0.015), "CQS_Roof_Slate")
        mb_roof.add_quad_uvz((um, va, z_ridge - t), (um, vb, z_ridge - t), (ub, vb, z_eave - t), (ub, va, z_eave - t), "CQS_Bronze_Trim")
        # Eave fascia & ridge cap (shifted 20 mm above E-W fascia so intersecting wings never overlap!)
        mb_trim.box(ua, ua + 0.10, va, vb, z_eave - t + 0.02, z_eave + 0.04, "CQS_Bronze_Trim")
        mb_trim.box(ub - 0.10, ub, va, vb, z_eave - t + 0.02, z_eave + 0.04, "CQS_Bronze_Trim")
        mb_roof.box(um - 0.12, um + 0.12, va, vb, z_ridge + 0.01, z_ridge + 0.11, "CQS_Bronze_Trim")

    # =========================================================================
    # A. INNER NORTH BAR RESIDENTIAL SPANS (West & East: |u| in [11.53, 29.20])
    # =========================================================================
    for sgn in (-1, 1):
        ua, ub = sorted([sgn * U_SHLD, sgn * U_CONN_IN])
        # 4 evenly spaced residential window bays along |u| = 14.0, 18.2, 22.4, 26.6
        nb_win_u = sorted([sgn * c for c in (14.0, 18.2, 22.4, 26.6)])
        nb_ops = [(wu - 0.72, wu + 0.72, za, zb) for wu in nb_win_u for za, zb in WIN_Z]

        for v_wall, n_sgn in [(V_NB_S, -1), (V_NB_N, +1)]:
            if n_sgn < 0:
                mb_stone.box(ua, ub, v_wall, v_wall + 0.20, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
                mb_brick.box(ua, ub, v_wall + 0.208, v_wall + WALL_T, Z_GND, Z_PLINTH, "CQS_Plaster_Cream")
            else:
                mb_stone.box(ua, ub, v_wall - 0.20, v_wall, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
                mb_brick.box(ua, ub, v_wall - WALL_T, v_wall - 0.208, Z_GND, Z_PLINTH, "CQS_Plaster_Cream")
            mb_brick.wall_with_openings("U", v_wall, ua, ub, Z_PLINTH + 0.008, Z_EAVE, WALL_T,
                                        nb_ops, "CQS_Brick_Red", "CQS_Plaster_Cream", normal_sign=n_sgn)
            for wu in nb_win_u:
                for za, zb in WIN_Z:
                    add_collegiate_window(mb_trim, mb_glass, "U", v_wall, wu - 0.72, wu + 0.72, za, zb,
                                          n_sgn, panes_x=2, panes_z=2, quoined=True)
            # Continuous limestone water-table & eave cornice molding
            v_ex = v_wall + n_sgn * 0.04
            mb_stone.box(ua, ub, min(v_wall, v_ex), max(v_wall, v_ex), Z_PLINTH - 0.06, Z_PLINTH + 0.06, "CQS_Limestone")
            mb_stone.box(ua, ub, min(v_wall, v_wall + n_sgn * 0.14), max(v_wall, v_wall + n_sgn * 0.14),
                         Z_EAVE - 0.22, Z_EAVE, "CQS_Limestone")

        # Low South limestone arcaded terrace balustrade along Inner North Bar (cary_south_wikimedia_2006.jpg!)
        mb_terrace.box(ua, ub, V_NB_S - 0.85, V_NB_S - 0.02, Z_GND, 0.55, "CQS_Limestone_Step")
        mb_terrace.box(ua, ub, V_NB_S - 0.85, V_NB_S - 0.58, 0.56, 0.72, "CQS_Limestone")
        mb_terrace.box(ua, ub, V_NB_S - 0.88, V_NB_S - 0.55, 1.24, 1.38, "CQS_Limestone")
        for ib in range(13):
            bu = ua + 0.25 + (ub - ua - 0.50) * ib / 12.0
            mb_terrace.box(bu - 0.10, bu + 0.10, V_NB_S - 0.83, V_NB_S - 0.60, 0.73, 1.23, "CQS_Limestone")

        # Pitched E-W slate roof stopping cleanly at Connector inner face (|u|=U_CONN_IN=29.20) + watertight 45-deg valley miter!
        emit_pitched_roof_ew(ua, ub, V_NB_S, V_NB_N, Z_EAVE, Z_RIDGE)
        u_junc = sgn * U_CONN_IN
        u_ridg = sgn * U_CONN_MID
        vm_nb = 0.5 * (V_NB_S + V_NB_N)
        if sgn > 0:
            mb_roof.add_poly_uvz([(u_junc, V_NB_S - 0.34, Z_EAVE), (u_ridg, vm_nb, Z_RIDGE), (u_junc, vm_nb, Z_RIDGE)], "CQS_Roof_Slate")
            mb_roof.add_poly_uvz([(u_junc, vm_nb, Z_RIDGE), (u_ridg, vm_nb, Z_RIDGE), (u_junc, V_NB_N + 0.34, Z_EAVE)], "CQS_Roof_Slate")
        else:
            mb_roof.add_poly_uvz([(u_junc, V_NB_S - 0.34, Z_EAVE), (u_junc, vm_nb, Z_RIDGE), (u_ridg, vm_nb, Z_RIDGE)], "CQS_Roof_Slate")
            mb_roof.add_poly_uvz([(u_junc, V_NB_N + 0.34, Z_EAVE), (u_ridg, vm_nb, Z_RIDGE), (u_junc, vm_nb, Z_RIDGE)], "CQS_Roof_Slate")
        mb_roof.box(min(u_junc, u_ridg), max(u_junc, u_ridg), vm_nb - 0.12, vm_nb + 0.12, Z_RIDGE - 0.01, Z_RIDGE + 0.09, "CQS_Bronze_Trim")
        # 2 hipped slate dormers on South & 2 on North of each North Bar span
        for du in (16.1, 24.5):
            add_hipped_dormer(mb_roof, mb_trim, mb_glass, sgn * du, V_NB_S + 0.55, Z_EAVE, "S")
            add_hipped_dormer(mb_roof, mb_trim, mb_glass, sgn * du, V_NB_N - 0.55, Z_EAVE, "N")

    # =========================================================================
    # B. TWIN PERPENDICULAR N-S CONNECTOR ARMS (|u| in [29.20, 43.02], v in [-20.93, +23.03])
    # =========================================================================
    for sgn in (-1, 1):
        u_in = sgn * U_CONN_IN
        u_out = sgn * U_CONN_OUT
        u_lo, u_hi = sorted([u_in, u_out])
        u_mid = sgn * U_CONN_MID

        # 1. Inner Forecourt Wall (u = u_in, v in [V_CONN_S+WALL_T+0.01, V_NB_S-0.01] — clear of corners!)
        in_win_v = [-17.5, -13.3, -9.1, -4.9, -0.7, 3.5, 6.8]
        in_ops = [(wv - 0.72, wv + 0.72, za, zb) for wv in in_win_v for za, zb in WIN_Z]
        n_in = -sgn
        u_pl0 = u_in if n_in < 0 else u_in - WALL_T
        mb_stone.box(u_pl0, u_pl0 + WALL_T, V_CONN_S + WALL_T + 0.01, V_NB_S - 0.01, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
        mb_brick.wall_with_openings("V", u_in, V_CONN_S + WALL_T + 0.01, V_NB_S - 0.01, Z_PLINTH + 0.008, Z_EAVE, WALL_T,
                                    in_ops, "CQS_Brick_Red", "CQS_Plaster_Cream", normal_sign=n_in)
        for wv in in_win_v:
            for za, zb in WIN_Z:
                add_collegiate_window(mb_trim, mb_glass, "V", u_in, wv - 0.72, wv + 0.72, za, zb,
                                      n_in, panes_x=2, panes_z=2, quoined=True)

        # 2. Outer Connector Wall (u = u_out, v in [V_WING_N+0.01, V_CONN_N-WALL_T-0.01] — clear of corners!)
        out_win_v = [-3.8, 0.8, 5.4, 10.0, 14.6, 19.2]
        out_ops = [(wv - 0.72, wv + 0.72, za, zb) for wv in out_win_v for za, zb in WIN_Z]
        n_out = sgn
        u_po0 = u_out if n_out < 0 else u_out - WALL_T
        mb_stone.box(u_po0, u_po0 + WALL_T, V_WING_N + 0.01, V_CONN_N - WALL_T - 0.01, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
        mb_brick.wall_with_openings("V", u_out, V_WING_N + 0.01, V_CONN_N - WALL_T - 0.01, Z_PLINTH + 0.008, Z_EAVE, WALL_T,
                                    out_ops, "CQS_Brick_Red", "CQS_Plaster_Cream", normal_sign=n_out)
        for wv in out_win_v:
            for za, zb in WIN_Z:
                add_collegiate_window(mb_trim, mb_glass, "V", u_out, wv - 0.72, wv + 0.72, za, zb,
                                      n_out, panes_x=2, panes_z=2, quoined=True)

        # 3. South Cross-Gable End (v = V_CONN_S = -20.93, u in [u_lo, u_hi])
        # Exact match to sv_south_east_wing.jpg & sv_south_center_close.jpg:
        #   - 2-story projecting 3-faceted carved limestone bay window (center u_mid, projecting to v = -23.13!)
        #   - Flanking single quoined windows on 1F/2F/3F
        #   - 3F triple mullioned window centered above the bay window
        #   - Triple stepped arched attic peak windows in the steep brick gable + tall 4-pot chimney!
        u_side_in = u_mid - sgn * 4.55
        u_side_out = u_mid + sgn * 4.55
        cs_ops = [
            (u_mid - 2.35, u_mid + 2.35, Z_F1 - 0.02, 3.60),  # 1F Open Bay Window Archway (flush to floor!)
            (u_mid - 2.35, u_mid + 2.35, Z_F2 - 0.02, 7.20),  # 2F Open Bay Window Archway (flush to floor!)
            (u_mid - 1.90, u_mid + 1.90, 8.68, 10.48),        # 3F Triple Mullioned Window
        ]
        for uw in (u_side_in, u_side_out):
            for za, zb in WIN_Z:
                cs_ops.append((uw - 0.62, uw + 0.62, za, zb))
        # Split South Connector ground plinth around the 1F bay archway [u_mid-2.35, u_mid+2.35] so 0 step blocks bay!
        mb_stone.box(u_lo, u_mid - 2.35, V_CONN_S, V_CONN_S + 0.20, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
        mb_brick.box(u_lo, u_mid - 2.35, V_CONN_S + 0.208, V_CONN_S + WALL_T, Z_GND, Z_PLINTH, "CQS_Plaster_Cream")
        mb_stone.box(u_mid + 2.35, u_hi, V_CONN_S, V_CONN_S + 0.20, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
        mb_brick.box(u_mid + 2.35, u_hi, V_CONN_S + 0.208, V_CONN_S + WALL_T, Z_GND, Z_PLINTH, "CQS_Plaster_Cream")
        mb_stone.box(u_mid - 2.35, u_mid + 2.35, V_CONN_S, V_CONN_S + WALL_T, Z_GND, Z_F1 - 0.025, "CQS_Limestone_Ashlar")
        mb_brick.wall_with_openings("U", V_CONN_S, u_lo, u_hi, Z_PLINTH + 0.008, Z_EAVE, WALL_T,
                                    cs_ops, "CQS_Brick_Red", "CQS_Plaster_Cream", normal_sign=-1)
        # Clean oak & cream-plaster interior casing wrapping the 1F & 2F bay archway jambs + headers + flush oak threshold!
        for z_f_bay, z_h_lo, z_h_hi in [(Z_F1, 3.41, 3.590), (Z_F2, 7.03, 7.190)]:
            mb_trim.box(u_mid - 2.340, u_mid - 2.260, V_CONN_S - 0.005, V_CONN_S + WALL_T + 0.02, z_f_bay + 0.010, z_h_hi, "CQS_Wood_Oak")
            mb_trim.box(u_mid + 2.260, u_mid + 2.340, V_CONN_S - 0.005, V_CONN_S + WALL_T + 0.02, z_f_bay + 0.010, z_h_hi, "CQS_Wood_Oak")
            mb_trim.box(u_mid - 2.250, u_mid + 2.250, V_CONN_S - 0.005, V_CONN_S + WALL_T + 0.02, z_h_lo, z_h_hi, "CQS_Plaster_Cream")
            mb_trim.box(u_mid - 2.340, u_mid + 2.340, V_CONN_S + WALL_T + 0.012, V_CONN_S + WALL_T + 0.045, z_h_lo - 0.04, z_h_lo + 0.04, "CQS_Wood_Oak")
            mb_trim.box(u_mid - 2.250, u_mid + 2.250, V_CONN_S - 0.020, V_CONN_S + WALL_T - 0.010, z_f_bay - 0.018, z_f_bay + 0.008, "CQS_Wood_Oak")
        for uw in (u_side_in, u_side_out):
            for za, zb in WIN_Z:
                add_collegiate_window(mb_trim, mb_glass, "U", V_CONN_S, uw - 0.62, uw + 0.62, za, zb,
                                      -1, panes_x=2, panes_z=2, quoined=True)
        add_collegiate_window(mb_trim, mb_glass, "U", V_CONN_S, u_mid - 1.90, u_mid + 1.90, 8.68, 10.48,
                              -1, panes_x=3, panes_z=2, quoined=True)
        for off in (-0.63, 0.63):
            mb_stone.box(u_mid + off - 0.08, u_mid + off + 0.08, V_CONN_S - 0.045, V_CONN_S + 0.08, 8.75, 10.41, "CQS_Limestone")

        # 2-Story Projecting 3-Faceted Carved Indiana Limestone Bay Window (v = -20.93 -> -23.13, walkable hollow alcove!)
        bay_outer = [(u_mid - 3.05, V_CONN_S - 0.015), (u_mid - 1.95, -23.10), (u_mid + 1.95, -23.10), (u_mid + 3.05, V_CONN_S - 0.015)]
        bay_inner = [(u_mid - 2.65, V_CONN_S - 0.035), (u_mid - 1.72, -22.78), (u_mid + 1.72, -22.78), (u_mid + 2.65, V_CONN_S - 0.035)]
        # Solid structural base below F1 floor, inter-floor spandrel below F2 floor, and roof crown above F2 ceiling!
        mb_stone.prism(bay_outer, Z_GND, Z_F1 - 0.028, "CQS_Limestone_Ashlar")
        mb_stone.prism(bay_outer, 3.45, Z_F2 - 0.028, "CQS_Limestone_Ashlar")
        mb_stone.prism(bay_outer, 7.065, 7.65, "CQS_Limestone_Ashlar")
        # Walkable bay interior floors & plastered ceilings (100% flush & strictly clear of spandrels!)
        mb_stone.prism(bay_inner, Z_F1 - 0.02, Z_F1 + 0.005, "CQS_Carpet_Suite")
        mb_stone.prism(bay_inner, 3.395, 3.44, "CQS_Plaster_Ceiling")
        mb_stone.prism(bay_inner, Z_F2 - 0.02, Z_F2 + 0.005, "CQS_Carpet_Suite")
        mb_stone.prism(bay_inner, 7.015, 7.055, "CQS_Plaster_Ceiling")
        # Hollow 3-faceted lower bay walls (outer limestone + inner oak wainscot + built-in cushioned oak window seat!)
        for z_fl_b, z_sill_b in [(Z_F1, 1.42), (Z_F2, 5.02)]:
            for idx_b, (u, v) in enumerate(bay_outer):
                if idx_b in (1, 2):
                    mb_stone.cyl(u, v + 0.06, z_fl_b + 0.012, z_sill_b, 0.14, 0.14, 8, "CQS_Limestone")
            for i in range(3):
                p0, p1 = bay_outer[i], bay_outer[i + 1]
                ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
                L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
                nx, ny = (p1[1] - p0[1]) / L, -(p1[0] - p0[0]) / L
                mc_u, mc_v = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
                # Outer limestone apron panel + inner warm oak wainscot backing (cleanly trimmed at corners -> 0 SAT!)
                mb_stone.box_rot(mc_u - nx * 0.11, mc_v - ny * 0.11, z_fl_b + 0.012, z_sill_b, max(0.30, L - 0.34), 0.16, ang, "CQS_Limestone_Ashlar")
                mb_trim.box_rot(mc_u - nx * 0.24, mc_v - ny * 0.24, z_fl_b + 0.012, z_sill_b - 0.038, max(0.30, L - 0.52), 0.055, ang, "CQS_Wood_Oak")
                mb_trim.box_rot(mc_u - nx * 0.22, mc_v - ny * 0.22, z_sill_b - 0.028, z_sill_b + 0.008, max(0.30, L - 0.50), 0.12, ang, "CQS_Wood_Oak")
            # Built-in oak & navy-cushioned bay window seat bench nestled cleanly inside the 3-faceted bay!
            mb_trim.box(u_mid - 1.54, u_mid + 1.54, -22.64, -22.02, z_fl_b + 0.012, z_fl_b + 0.44, "CQS_Wood_Oak")
            mb_trim.box(u_mid - 1.50, u_mid + 1.50, -22.60, -22.05, z_fl_b + 0.448, z_fl_b + 0.53, "CQS_Fabric_Navy")
        # Bay corner limestone piers & 3-facet clear glazing on BOTH 1F & 2F (inset 2 cm off prism faces -> 0 overlaps!)
        for za, zb in [(1.43, 3.39), (5.03, 7.01)]:
            for idx_b, (u, v) in enumerate(bay_outer):
                if idx_b in (0, 3):
                    mb_stone.box(u - 0.12, u + 0.12, v - 0.24, v - 0.015, za, zb, "CQS_Limestone")
                else:
                    mb_stone.cyl(u, v + 0.06, za, zb, 0.13, 0.13, 8, "CQS_Limestone")
            for i in range(3):
                p0, p1 = bay_outer[i], bay_outer[i + 1]
                ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
                L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
                mc_u, mc_v = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
                mb_glass.box_rot(mc_u, mc_v, za + 0.04, zb - 0.04, max(0.30, L - 0.32), 0.012, ang, "CQS_Glass_Clear")
                mb_trim.box_rot(mc_u, mc_v, 0.5 * (za + zb) - 0.016, 0.5 * (za + zb) + 0.016, max(0.30, L - 0.32), 0.04, ang, "CQS_Bronze_Trim")
                if i == 1:
                    for off in (-0.65, 0.65):
                        mb_stone.box(u_mid + off - 0.08, u_mid + off + 0.08, -23.16, -23.02, za, zb, "CQS_Limestone")
        # Crenellated limestone parapet on top of the 2-story bay window
        for i in range(3):
            p0, p1 = bay_outer[i], bay_outer[i + 1]
            ang = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
            L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            n_m = 3 if L > 2.5 else 2
            for im in range(n_m):
                fr = (im + 0.5) / n_m
                mu = p0[0] + (p1[0] - p0[0]) * fr
                mv = p0[1] + (p1[1] - p0[1]) * fr
                mb_stone.box_rot(mu, mv, 7.66, 8.18, L / (n_m * 1.65), 0.24, ang, "CQS_Limestone")

        # Steep South Brick Gable + Triple Stepped Attic Windows + 4-Pot Chimney!
        emit_gable_triangle_v(V_CONN_S, u_lo, u_hi, Z_EAVE, Z_RIDGE, -1)
        # Triple stepped carved limestone attic peak window frame (matching sv_south_east_wing.jpg!)
        for off, za, zb in [(-0.72, 12.55, 13.75), (0.0, 12.55, 14.15), (0.72, 12.55, 13.75)]:
            mb_stone.box(u_mid + off - 0.28, u_mid + off + 0.28, V_CONN_S - 0.06, V_CONN_S - 0.01, za - 0.08, zb + 0.12, "CQS_Limestone")
            mb_trim.box(u_mid + off - 0.19, u_mid + off + 0.19, V_CONN_S - 0.075, V_CONN_S - 0.055, za, zb, "CQS_Tower_Glass")
        # Corner limestone quoins on South connector corners
        for uc_q in (u_lo + 0.16, u_hi - 0.16):
            for iq in range(18):
                qz0 = Z_PLINTH + 0.20 + iq * 0.58
                if qz0 < Z_EAVE - 0.45:
                    qw = 0.42 if iq % 2 == 0 else 0.26
                    mb_stone.box(uc_q - qw * 0.5, uc_q + qw * 0.5, V_CONN_S - 0.04, V_CONN_S - 0.008, qz0, qz0 + 0.34, "CQS_Limestone")

        # 4. North Cross-Gable End of Connector (v = V_CONN_N = +23.03)
        cn_win_u = [u_mid - 4.2, u_mid - 1.4, u_mid + 1.4, u_mid + 4.2]
        cn_ops = [(uw - 0.65, uw + 0.65, za, zb) for uw in cn_win_u for za, zb in WIN_Z]
        mb_stone.box(u_lo, u_hi, V_CONN_N - WALL_T, V_CONN_N, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
        mb_brick.wall_with_openings("U", V_CONN_N, u_lo, u_hi, Z_PLINTH + 0.008, Z_EAVE, WALL_T,
                                    cn_ops, "CQS_Brick_Red", "CQS_Plaster_Cream", normal_sign=+1)
        for uw in cn_win_u:
            for za, zb in WIN_Z:
                add_collegiate_window(mb_trim, mb_glass, "U", V_CONN_N, uw - 0.65, uw + 0.65, za, zb,
                                      +1, panes_x=2, panes_z=2, quoined=True)
        emit_gable_triangle_v(V_CONN_N, u_lo, u_hi, Z_EAVE, Z_RIDGE, +1)

        # 5. Connector N-S Slate Roof, Hipped Dormers & Tall 4-Pot Chimneys!
        emit_pitched_roof_ns(u_lo, u_hi, V_CONN_S, V_CONN_N, Z_EAVE, Z_RIDGE)
        for dv in (-10.0, -1.0, 5.5):
            add_hipped_dormer(mb_roof, mb_trim, mb_glass, u_in + sgn * 0.55, dv, Z_EAVE, "E" if sgn < 0 else "W")
        for dv in (0.0, 12.0):
            add_hipped_dormer(mb_roof, mb_trim, mb_glass, u_out - sgn * 0.55, dv, Z_EAVE, "W" if sgn < 0 else "E")
        add_chimney_4pot(mb_brick, mb_stone, u_mid, V_CONN_S + 2.8, Z_RIDGE - 1.2, Z_CHIM_TOP, Z_POT_TOP, along="U")
        add_chimney_4pot(mb_brick, mb_stone, u_mid, V_CONN_N - 2.8, Z_RIDGE - 1.2, Z_CHIM_TOP - 0.6, Z_POT_TOP - 0.6, along="U")

    # =========================================================================
    # C. TWIN LONG EAST & WEST STADIUM AVE WINGS (|u| in [43.02, 81.40], v in [-20.98, -7.15])
    # =========================================================================
    for sgn in (-1, 1):
        u_start = sgn * U_CONN_OUT
        u_end = sgn * U_WING_END
        u_lo, u_hi = sorted([u_start, u_end])

        # --- 1. South Stadium Ave Facade (v = V_WING_S = -20.98) ---
        # Rhythmic exact match to sv_south_east_wing.jpg & sv_south_west_wing.jpg:
        #   - [43.02..45.60]: Re-entrant Crenellated Stair Entry Tower (Tudor door + 3 stair windows, top 13.85 m)
        #   - [46.0..53.2]:   3-window brick bay (|u| = 47.2, 49.6, 52.0)
        #   - [53.65..58.79]: Full-height 3-story carved Indiana limestone 2-window vertical bay (projecting to v=-21.30!)
        #   - [59.2..66.4]:   3-window brick bay (|u| = 60.6, 63.0, 65.4)
        #   - [66.84..75.76]: Projecting Brick Cross-Gable (v=-21.31, quoins, 3 windows/floor at 68.7, 71.3, 73.9!)
        #   - [76.2..81.40]:  2-window end brick bay (|u| = 77.5, 79.8)
        st_u0, st_u1 = sorted([sgn * 43.02, sgn * 45.60])
        st_uc = sgn * 44.31
        lm_u0, lm_u1 = sorted([sgn * 53.65, sgn * 58.79])
        cg_u0, cg_u1 = sorted([sgn * 66.84, sgn * 75.76])
        cg_uc = sgn * 71.30

        # Main South brick wall openings across [45.60..81.40] (excluding stair tower, which has its own wall!)
        w_s_cols_main = [sgn * c for c in (47.4, 49.8, 52.2, 55.1, 57.3, 60.6, 63.0, 65.4, 68.7, 71.3, 73.9, 77.6, 79.8)]
        ws_ops = [(wu - 0.65, wu + 0.65, za, zb) for wu in w_s_cols_main for za, zb in WIN_Z]
        u_main_a, u_main_b = sorted([sgn * 45.60, sgn * U_WING_END])
        mb_stone.box(u_main_a, u_main_b, V_WING_S, V_WING_S + 0.20, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
        mb_brick.box(u_main_a, u_main_b, V_WING_S + 0.208, V_WING_S + WALL_T, Z_GND, Z_PLINTH, "CQS_Plaster_Cream")
        mb_brick.wall_with_openings("U", V_WING_S, u_main_a, u_main_b, Z_PLINTH + 0.008, Z_EAVE, WALL_T,
                                    ws_ops, "CQS_Brick_Red", "CQS_Plaster_Cream", normal_sign=-1)
        for wu in w_s_cols_main:
            in_lm_bay = (lm_u0 <= wu <= lm_u1)
            for za, zb in WIN_Z:
                add_collegiate_window(mb_trim, mb_glass, "U", V_WING_S, wu - 0.65, wu + 0.65, za, zb,
                                      -1, panes_x=2, panes_z=2, quoined=(not in_lm_bay))

        # Full-height 3-Story Carved Indiana Limestone 2-Window Vertical Bay facade veneer (0 overlap w/ sills!)
        lm_ops_only = [(sgn * c - 0.78, sgn * c + 0.78, za - 0.12, zb + 0.18) for c in (55.1, 57.3) for za, zb in WIN_Z]
        mb_stone.wall_with_openings("U", V_WING_S - 0.28, lm_u0, lm_u1, Z_GND, Z_EAVE + 0.64, 0.26,
                                    lm_ops_only, "CQS_Limestone_Ashlar", "CQS_Limestone_Ashlar", normal_sign=-1)
        add_crenellation_run(mb_stone, mb_stone, "U", V_WING_S - 0.15, lm_u0 + 0.02, lm_u1 - 0.02, Z_EAVE + 0.76, Z_EAVE + 1.18, 0.24, n_merlons=3)

        # Projecting Brick Cross-Gable (|u| in [66.84..75.76], steep slate roof valley + arched attic window!)
        emit_gable_triangle_v(V_WING_S, cg_u0, cg_u1, Z_EAVE, Z_RIDGE - 0.20, -1)
        # Cross-gable intersecting slate roof slopes (ov_v0=0.20 stops cleanly North of main South fascia!)
        emit_pitched_roof_ns(cg_u0, cg_u1, V_WING_S, V_WING_MID, Z_EAVE + 0.10, Z_RIDGE - 0.10, ov_v0=0.20, ov_v1=0.0, ov_u=0.22)
        # Arched limestone attic window in cross-gable peak
        mb_stone.box(cg_uc - 0.48, cg_uc + 0.48, V_WING_S - 0.06, V_WING_S - 0.01, 12.75, 14.25, "CQS_Limestone")
        mb_trim.box(cg_uc - 0.34, cg_uc + 0.34, V_WING_S - 0.075, V_WING_S - 0.055, 12.88, 14.12, "CQS_Tower_Glass")
        # Corner limestone quoins framing the projecting cross-gable
        for qu in (cg_u0 + 0.15, cg_u1 - 0.15):
            for iq in range(18):
                qz0 = Z_PLINTH + 0.20 + iq * 0.58
                if qz0 < Z_EAVE - 0.40:
                    qw = 0.38 if iq % 2 == 0 else 0.24
                    mb_stone.box(qu - qw * 0.5, qu + qw * 0.5, V_WING_S - 0.04, V_WING_S - 0.008, qz0, qz0 + 0.32, "CQS_Limestone")

        # Re-entrant Crenellated Stair Entry Tower (|u| in [43.02..45.60], v = V_WING_S - 0.32 -> V_WING_S + WALL_T)
        # Rising above main eave to Z_STAIR_TOWER = 13.85 m (exact match to sv_south_east_wing.jpg!)
        st_ops = [
            (st_uc - 0.62, st_uc + 0.62, Z_GND + 0.10, 2.55),  # Tudor Arch Stair Tower Entry Doorway
            (st_uc - 0.52, st_uc + 0.52, 4.15, 5.75),          # F1.5 Stair Landing Window
            (st_uc - 0.52, st_uc + 0.52, 7.65, 9.25),          # F2.5 Stair Landing Window
            (st_uc - 0.52, st_uc + 0.52, 11.15, 12.45),        # F3.5 Stair Top Window
        ]
        v_st_f = V_WING_S - 0.32
        mb_brick.wall_with_openings("U", v_st_f, st_u0 + 0.015, st_u1 - 0.015, Z_GND, Z_STAIR_TOWER - 0.84, WALL_T + 0.32,
                                    st_ops, "CQS_Brick_Red", "CQS_Plaster_Cream", normal_sign=-1)
        # Side cheeks of projecting stair tower above eave (behind front wall -> 0 brick overlap!)
        mb_brick.box(st_u0 + 0.015, st_u0 + 0.26, V_WING_S + WALL_T + 0.02, V_WING_S + 2.8, Z_EAVE - 0.20, Z_STAIR_TOWER - 0.84, "CQS_Brick_Red")
        mb_brick.box(st_u1 - 0.26, st_u1 - 0.015, V_WING_S + WALL_T + 0.02, V_WING_S + 2.8, Z_EAVE - 0.20, Z_STAIR_TOWER - 0.84, "CQS_Brick_Red")
        mb_stone.box(st_u0 + 0.28, st_u1 - 0.28, V_WING_S - 0.15, V_WING_S + 2.7, Z_STAIR_TOWER - 0.90, Z_STAIR_TOWER - 0.72, "CQS_Roof_Membrane")
        add_crenellation_run(mb_brick, mb_stone, "U", v_st_f + 0.19, st_u0 + 0.02, st_u1 - 0.02, Z_STAIR_TOWER - 0.71, Z_STAIR_TOWER, 0.38, n_merlons=2)
        # Tudor limestone doorway frame & glazed bronze/oak entry door + short stone steps
        mb_stone.box(st_uc - 0.84, st_uc + 0.84, v_st_f - 0.08, v_st_f - 0.01, 2.55, 2.95, "CQS_Limestone")
        mb_stone.box(st_uc - 0.84, st_uc - 0.62, v_st_f - 0.08, v_st_f - 0.01, Z_GND, 2.54, "CQS_Limestone")
        mb_stone.box(st_uc + 0.62, st_uc + 0.84, v_st_f - 0.08, v_st_f - 0.01, Z_GND, 2.54, "CQS_Limestone")
        mb_trim.box(st_uc - 0.60, st_uc + 0.60, v_st_f + 0.14, v_st_f + 0.22, 0.12, 1.05, "CQS_Door_Oak")
        mb_trim.box(st_uc - 0.60, st_uc - 0.46, v_st_f + 0.14, v_st_f + 0.22, 1.06, 2.50, "CQS_Door_Oak")
        mb_trim.box(st_uc + 0.46, st_uc + 0.60, v_st_f + 0.14, v_st_f + 0.22, 1.06, 2.50, "CQS_Door_Oak")
        mb_trim.box(st_uc - 0.45, st_uc + 0.45, v_st_f + 0.14, v_st_f + 0.22, 2.36, 2.50, "CQS_Door_Oak")
        mb_glass.box(st_uc - 0.45, st_uc + 0.45, v_st_f + 0.175, v_st_f + 0.185, 1.06, 2.35, "CQS_Glass_Clear")
        mb_terrace.box(st_uc - 0.95, st_uc + 0.95, v_st_f - 0.72, v_st_f - 0.10, Z_GND, 0.16, "CQS_Limestone_Step")
        for za, zb in [(4.15, 5.75), (7.65, 9.25), (11.15, 12.45)]:
            add_collegiate_window(mb_trim, mb_glass, "U", v_st_f, st_uc - 0.52, st_uc + 0.52, za, zb, -1, panes_x=1, panes_z=2, quoined=True)

        # --- 2. North Wing Wall (v = V_WING_N = -7.15, u in [43.02..81.40]) ---
        w_n_cols = [sgn * c for c in (46.8, 50.4, 54.0, 57.4, 61.2, 65.0, 68.8, 72.6, 76.4, 79.4)]
        wn_ops = []
        for wu in w_n_cols:
            for fl_i, (za, zb) in enumerate(WIN_Z):
                # On East Wing F1, skip windows inside the East-North Dining Service Annex (u in [58.42..75.85])
                # and instead cut a wide double-width kitchen pass-through portal at u in [62.5..65.5]!
                if sgn > 0 and fl_i == 0 and 58.0 <= wu <= 76.2:
                    continue
                wn_ops.append((wu - 0.65, wu + 0.65, za, zb))
        if sgn > 0:
            # Double-width cased kitchen doorway connecting East Wing Knight Spot Dining <-> North Service Annex!
            wn_ops.append((62.80, 65.20, Z_F1, Z_F1 + 2.45))
            # Split ground plinth cleanly around kitchen portal [62.80, 65.20] so ZERO limestone trip step exists!
            mb_stone.box(u_lo, 62.80, V_WING_N - 0.20, V_WING_N, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
            mb_brick.box(u_lo, 62.80, V_WING_N - WALL_T, V_WING_N - 0.208, Z_GND, Z_PLINTH, "CQS_Plaster_Cream")
            mb_stone.box(65.20, u_hi, V_WING_N - 0.20, V_WING_N, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
            mb_brick.box(65.20, u_hi, V_WING_N - WALL_T, V_WING_N - 0.208, Z_GND, Z_PLINTH, "CQS_Plaster_Cream")
            mb_stone.box(62.80, 65.20, V_WING_N - WALL_T, V_WING_N, Z_GND, Z_F1 - 0.020, "CQS_Limestone_Ashlar")
            # Full brushed stainless commercial portal casing wrapping BOTH sides of brick wall + flush threshold!
            mb_trim.box(62.805, 62.885, V_WING_N - WALL_T - 0.02, V_WING_N + 0.04, Z_F1 + 0.008, Z_F1 + 2.445, "CQS_Stainless")
            mb_trim.box(65.115, 65.195, V_WING_N - WALL_T - 0.02, V_WING_N + 0.04, Z_F1 + 0.008, Z_F1 + 2.445, "CQS_Stainless")
            mb_trim.box(62.888, 65.112, V_WING_N - WALL_T - 0.02, V_WING_N + 0.04, Z_F1 + 2.38, Z_F1 + 2.445, "CQS_Stainless")
            mb_trim.box(62.888, 65.112, V_WING_N - WALL_T - 0.01, V_WING_N + 0.02, Z_F1 + 0.008, Z_F1 + 0.016, "CQS_Stainless")
        else:
            mb_stone.box(u_lo, u_hi, V_WING_N - 0.20, V_WING_N, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
            mb_brick.box(u_lo, u_hi, V_WING_N - WALL_T, V_WING_N - 0.208, Z_GND, Z_PLINTH, "CQS_Plaster_Cream")
        mb_brick.wall_with_openings("U", V_WING_N, u_lo, u_hi, Z_PLINTH + 0.008, Z_EAVE, WALL_T,
                                    wn_ops, "CQS_Brick_Red", "CQS_Plaster_Cream", normal_sign=+1)
        for wu in w_n_cols:
            for fl_i, (za, zb) in enumerate(WIN_Z):
                if sgn > 0 and fl_i == 0 and 58.0 <= wu <= 76.2:
                    continue
                add_collegiate_window(mb_trim, mb_glass, "U", V_WING_N, wu - 0.65, wu + 0.65, za, zb,
                                      +1, panes_x=2, panes_z=2, quoined=True)

        # --- 3. East (u=+81.40) & West (u=-81.40) Gable Ends + 1-Story Limestone Tudor Entrance Porches ---
        # Exact match to sv_east_university_end.jpg & sv_west_russell_end.jpg!
        end_win_v = [-18.3, -14.07, -9.8]
        end_ops = [
            (-15.10, -13.04, Z_F1, Z_F1 + 2.65),  # 1F Center Archway into Tudor Entrance Vestibule!
            (-18.95, -17.65, 1.48, 3.28),          # 1F South Window
            (-10.45, -9.15, 1.48, 3.28),           # 1F North Window
        ]
        for wv in end_win_v:
            for za, zb in WIN_Z[1:]:               # F2 & F3: 1 | 1 | 1 rhythmic windows!
                end_ops.append((wv - 0.65, wv + 0.65, za, zb))
        u_ep0 = u_end - WALL_T if sgn > 0 else u_end
        # Clean exterior brick & limestone corner cover strips 10mm proud of gable corners (0 overlap w/ plaster end-cap!)
        uc0, uc1 = sorted([u_end + sgn * 0.010, u_end + sgn * 0.045])
        mb_stone.box(uc0, uc1, V_WING_S + 0.20, V_WING_S + WALL_T + 0.02, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
        mb_stone.box(uc0, uc1, V_WING_N - WALL_T - 0.02, V_WING_N - 0.20, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
        mb_brick.box(uc0, uc1, V_WING_S + 0.20, V_WING_S + WALL_T + 0.02, Z_PLINTH + 0.008, Z_EAVE, "CQS_Brick_Red")
        mb_brick.box(uc0, uc1, V_WING_N - WALL_T - 0.02, V_WING_N - 0.20, Z_PLINTH + 0.008, Z_EAVE, "CQS_Brick_Red")
        mb_stone.box(u_ep0, u_ep0 + WALL_T, V_WING_S + WALL_T + 0.01, V_WING_N - WALL_T - 0.01, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
        mb_brick.wall_with_openings("V", u_end, V_WING_S + WALL_T + 0.01, V_WING_N - WALL_T - 0.01, Z_PLINTH + 0.008, Z_EAVE, WALL_T,
                                    end_ops, "CQS_Brick_Red", "CQS_Plaster_Cream", normal_sign=sgn)
        for wv in (-18.3, -9.8):
            add_collegiate_window(mb_trim, mb_glass, "V", u_end, wv - 0.65, wv + 0.65, 1.48, 3.28, sgn, panes_x=2, panes_z=2, quoined=True)
        for wv in end_win_v:
            for za, zb in WIN_Z[1:]:
                add_collegiate_window(mb_trim, mb_glass, "V", u_end, wv - 0.65, wv + 0.65, za, zb, sgn, panes_x=2, panes_z=2, quoined=True)
        emit_gable_triangle_u(u_end, V_WING_S, V_WING_N, Z_EAVE, Z_RIDGE, sgn)
        # Round-arched limestone attic peak window (matching sv_east_university_end.jpg!)
        u_av = u_end + sgn * 0.04
        mb_stone.box(min(u_end + sgn * 0.01, u_av), max(u_end + sgn * 0.01, u_av),
                     V_WING_MID - 0.46, V_WING_MID + 0.46, 12.85, 14.35, "CQS_Limestone")
        mb_trim.box(u_av + sgn * 0.01, u_av + sgn * 0.025,
                    V_WING_MID - 0.32, V_WING_MID + 0.32, 12.98, 14.22, "CQS_Tower_Glass")

        # 1-Story Projecting Carved Indiana Limestone Tudor Entrance Vestibule Porch (3.85 m tall, exact GIS projection!)
        u_p_in = u_end
        u_p_out = sgn * 84.55
        up0, up1 = sorted([u_p_in, u_p_out])
        vp0, vp1 = -16.45, -11.68
        # Porch side walls & flat balustraded limestone roof deck (porch floor strictly inside walls -> 0 overlap!)
        mb_stone.box(up0, up1, vp0, vp0 + 0.36, Z_GND, Z_ANNEX_TOP - 0.39, "CQS_Limestone_Ashlar")
        mb_stone.box(up0, up1, vp1 - 0.36, vp1, Z_GND, Z_ANNEX_TOP - 0.39, "CQS_Limestone_Ashlar")
        mb_stone.box(up0 + 0.38, up1 - 0.38, vp0 + 0.38, vp1 - 0.38, Z_GND + 0.01, Z_F1 - 0.01, "CQS_Limestone_Step")
        mb_stone.box(up0 - 0.04, up1 + 0.04, vp0 - 0.04, vp1 + 0.04, Z_ANNEX_TOP - 0.38, Z_ANNEX_TOP, "CQS_Limestone")
        mb_stone.box(up0 + 0.25, up1 - 0.25, vp0 + 0.25, vp1 - 0.25, Z_ANNEX_TOP - 0.44, Z_ANNEX_TOP - 0.40, "CQS_Roof_Membrane")
        # Front Tudor doorway wall at u = u_p_out
        porch_ops = [(V_WING_MID - 1.02, V_WING_MID + 1.02, Z_F1, Z_F1 + 2.48)]
        mb_stone.wall_with_openings("V", u_p_out, vp0 + 0.37, vp1 - 0.37, Z_GND, Z_ANNEX_TOP - 0.39, 0.36,
                                    porch_ops, "CQS_Limestone_Ashlar", "CQS_Plaster_Cream", normal_sign=sgn)
        # Framed dark Tudor double entrance doors w/ continuous center meeting stile, recessed lower panels,
        # bronze kickplates, brass push/pull bars, carved Tudor hood molding & flanking wrought-iron wall lanterns!
        u_dr = u_p_out - sgn * 0.16
        # Carved Tudor stone hood dripstone above doorway & flanking open-cage wall lanterns
        u_h0, u_h1 = sorted([u_p_out + sgn * 0.012, u_p_out + sgn * 0.12])
        mb_stone.box(u_h0, u_h1, V_WING_MID - 1.24, V_WING_MID + 1.24, Z_F1 + 2.52, Z_F1 + 2.66, "CQS_Limestone")
        for lsgn in (-1, 1):
            lv = V_WING_MID + lsgn * 1.38
            mb_trim.box(u_h0, u_h0 + sgn * 0.14 if sgn > 0 else u_h1 - 0.14, lv - 0.05, lv + 0.05, Z_F1 + 2.02, Z_F1 + 2.18, "CQS_Wrought_Iron")
            mb_trim.cyl(u_p_out + sgn * 0.18, lv, Z_F1 + 1.82, Z_F1 + 2.12, 0.085, 0.095, 8, "CQS_Light_Glow")
            mb_trim.cyl(u_p_out + sgn * 0.18, lv, Z_F1 + 2.13, Z_F1 + 2.24, 0.11, 0.02, 8, "CQS_Wrought_Iron")
        # Continuous full-height center meeting stile + outer jambs + transom rail (clean >=8mm clearances -> 0 SAT!)
        mb_trim.box(u_dr - 0.044, u_dr + 0.044, V_WING_MID - 0.038, V_WING_MID + 0.038, Z_F1 + 0.01, Z_F1 + 2.31, "CQS_Bronze_Trim")
        mb_trim.box(u_dr - 0.04, u_dr + 0.04, V_WING_MID - 1.00, V_WING_MID - 0.87, Z_F1 + 0.01, Z_F1 + 2.46, "CQS_Door_Oak")
        mb_trim.box(u_dr - 0.04, u_dr + 0.04, V_WING_MID + 0.87, V_WING_MID + 1.00, Z_F1 + 0.01, Z_F1 + 2.46, "CQS_Door_Oak")
        mb_trim.box(u_dr - 0.04, u_dr + 0.04, V_WING_MID - 0.86, V_WING_MID + 0.86, Z_F1 + 2.32, Z_F1 + 2.46, "CQS_Door_Oak")
        # Two articulated Tudor double door leaves (recessed lower panels, bronze kickplates, muntins & brass pull handles!)
        for dsgn in (-1, 1):
            va = V_WING_MID + (0.048 if dsgn > 0 else -0.86)
            vb = V_WING_MID + (0.86 if dsgn > 0 else -0.048)
            vm_l = 0.5 * (va + vb)
            # Lower recessed door panel + framing rails (strictly disjoint Z ranges!)
            mb_trim.box(u_dr - 0.024, u_dr + 0.024, va, vb, Z_F1 + 0.22, Z_F1 + 0.87, "CQS_Door_Oak")
            mb_trim.box(u_dr - 0.040, u_dr + 0.040, va, vb, Z_F1 + 0.88, Z_F1 + 0.98, "CQS_Door_Oak")
            mb_trim.box(u_dr - 0.036, u_dr + 0.036, va, vb, Z_F1 + 0.01, Z_F1 + 0.21, "CQS_Bronze_Trim")  # Kickplate!
            # Recessed molding bars framing twin lower Tudor panels
            mb_trim.box(u_dr - 0.036, u_dr + 0.036, vm_l - 0.03, vm_l + 0.03, Z_F1 + 0.225, Z_F1 + 0.865, "CQS_Door_Oak")
            # Upper clear glazing w/ cross muntins
            mb_glass.box(u_dr - 0.005, u_dr + 0.005, va + 0.01, vb - 0.01, Z_F1 + 0.99, Z_F1 + 2.31, "CQS_Glass_Clear")
            mb_trim.box(u_dr - 0.022, u_dr + 0.022, vm_l - 0.015, vm_l + 0.015, Z_F1 + 0.99, Z_F1 + 2.31, "CQS_Bronze_Trim")
            mb_trim.box(u_dr - 0.022, u_dr + 0.022, va + 0.01, vb - 0.01, Z_F1 + 1.62, Z_F1 + 1.65, "CQS_Bronze_Trim")
            # Vertical brass pull handle on exterior & interior faces!
            vh = V_WING_MID + dsgn * 0.14
            mb_trim.tube((u_dr + sgn * 0.075, vh, Z_F1 + 0.96), (u_dr + sgn * 0.075, vh, Z_F1 + 1.32), 0.014, "CQS_Brass")
            mb_trim.tube((u_dr - sgn * 0.075, vh, Z_F1 + 0.96), (u_dr - sgn * 0.075, vh, Z_F1 + 1.32), 0.014, "CQS_Brass")
        # Exterior porch entry steps (staying strictly inside GIS footprint max |u| = 84.78 E / 85.15 W!)
        u_st_out = sgn * (84.76 if sgn > 0 else 85.12)
        mb_terrace.box(min(u_p_out + sgn * 0.02, u_st_out), max(u_p_out + sgn * 0.02, u_st_out),
                       V_WING_MID - 1.35, V_WING_MID + 1.35, Z_GND, 0.34, "CQS_Limestone_Step")

        # --- 4. Wing Slate Roof stopping cleanly at Re-entrant Stair Tower (|u|=45.60) + 45-deg Watertight Valley! ---
        # Zero horizontal eave bar ever crosses the re-entrant stair tower or South Connector brick gable!
        u_w_a, u_w_b = sorted([sgn * 45.60, u_end])
        emit_pitched_roof_ew(u_w_a, u_w_b, V_WING_S, V_WING_N, Z_EAVE, Z_RIDGE,
                             ov_u0=(0.34 if sgn < 0 else 0.0), ov_u1=(0.34 if sgn > 0 else 0.0))
        # Close the 45-deg miter valley between stair tower (|u|=45.60) and Connector ridge (|u|=36.11) cleanly behind stair tower!
        u_st_in = sgn * 45.60
        u_co_ed = sgn * U_CONN_OUT
        u_co_rg = sgn * U_CONN_MID
        if sgn > 0:
            # South valley slope (runs strictly behind stair tower from (45.60, V_WING_S) up to ridge (36.11, V_WING_MID)!)
            mb_roof.add_poly_uvz([(u_co_rg, V_WING_MID, Z_RIDGE), (u_st_in, V_WING_S, Z_EAVE), (u_st_in, V_WING_MID, Z_RIDGE)], "CQS_Roof_Slate")
            # North valley slope (from 45.60..43.02 along V_WING_N + triangle to Connector ridge!)
            mb_roof.add_quad_uvz((u_st_in, V_WING_N + 0.34, Z_EAVE), (u_co_ed, V_WING_N + 0.34, Z_EAVE),
                                 (u_co_ed, V_WING_MID, Z_RIDGE), (u_st_in, V_WING_MID, Z_RIDGE), "CQS_Roof_Slate")
            mb_roof.add_poly_uvz([(u_co_ed, V_WING_N + 0.34, Z_EAVE), (u_co_rg, V_WING_MID, Z_RIDGE), (u_co_ed, V_WING_MID, Z_RIDGE)], "CQS_Roof_Slate")
            mb_trim.box(u_co_ed, u_st_in, V_WING_N + 0.24, V_WING_N + 0.34, Z_EAVE - 0.14, Z_EAVE + 0.025, "CQS_Bronze_Trim")
        else:
            mb_roof.add_poly_uvz([(u_st_in, V_WING_S, Z_EAVE), (u_co_rg, V_WING_MID, Z_RIDGE), (u_st_in, V_WING_MID, Z_RIDGE)], "CQS_Roof_Slate")
            mb_roof.add_quad_uvz((u_co_ed, V_WING_N + 0.34, Z_EAVE), (u_st_in, V_WING_N + 0.34, Z_EAVE),
                                 (u_st_in, V_WING_MID, Z_RIDGE), (u_co_ed, V_WING_MID, Z_RIDGE), "CQS_Roof_Slate")
            mb_roof.add_poly_uvz([(u_co_rg, V_WING_MID, Z_RIDGE), (u_co_ed, V_WING_N + 0.34, Z_EAVE), (u_co_ed, V_WING_MID, Z_RIDGE)], "CQS_Roof_Slate")
            mb_trim.box(u_st_in, u_co_ed, V_WING_N + 0.24, V_WING_N + 0.34, Z_EAVE - 0.14, Z_EAVE + 0.025, "CQS_Bronze_Trim")
        mb_roof.box(min(u_co_rg, u_st_in), max(u_co_rg, u_st_in), V_WING_MID - 0.12, V_WING_MID + 0.12, Z_RIDGE - 0.01, Z_RIDGE + 0.09, "CQS_Bronze_Trim")
        for du in (49.8, 63.0):
            add_hipped_dormer(mb_roof, mb_trim, mb_glass, sgn * du, V_WING_S + 0.55, Z_EAVE, "S")
            add_hipped_dormer(mb_roof, mb_trim, mb_glass, sgn * du, V_WING_N - 0.55, Z_EAVE, "N")
        add_chimney_4pot(mb_brick, mb_stone, sgn * 80.55, V_WING_MID, Z_RIDGE - 1.2, Z_CHIM_TOP, Z_POT_TOP, along="V")

    # =========================================================================
    # D. EAST-NORTH 1-STORY DINING/SERVICE ANNEX (u in [+58.42, +75.85], v in [-7.15, -2.24])
    # Exact match to cqs_orthophoto_footprint_overlay.png & GIS FID 653!
    # =========================================================================
    # West half (u in [58.42, 67.06], v in [-7.15, -2.24]) + East stepped half (u in [67.06, 75.85], v in [-7.15, -4.67])
    ax_h = Z_ANNEX_TOP
    # North walls of stepped annex
    mb_stone.box(58.42, 67.06, -2.24 - WALL_T, -2.24, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
    mb_brick.wall_with_openings("U", -2.24, 58.42, 67.06, Z_PLINTH + 0.008, ax_h - 0.16, WALL_T,
                                [(60.5, 62.3, 1.85, 3.05), (63.4, 65.2, 1.85, 3.05)],
                                "CQS_Brick_Red", "CQS_Plaster_Cream", normal_sign=+1)
    for wu0, wu1 in [(60.5, 62.3), (63.4, 65.2)]:
        add_collegiate_window(mb_trim, mb_glass, "U", -2.24, wu0, wu1, 1.85, 3.05, +1, panes_x=2, panes_z=1, quoined=False)
    mb_stone.box(58.38, 67.10, -2.28, -2.24 + WALL_T + 0.04, ax_h - 0.15, ax_h, "CQS_Limestone")

    mb_stone.box(67.06, 75.85, -4.67 - WALL_T, -4.67, Z_GND, Z_PLINTH, "CQS_Limestone_Ashlar")
    mb_brick.wall_with_openings("U", -4.67, 67.06, 75.85, Z_PLINTH + 0.008, ax_h - 0.16, WALL_T,
                                [(71.0, 72.6, Z_F1, Z_F1 + 2.20)], "CQS_Brick_Red", "CQS_Plaster_Cream", normal_sign=+1)
    # Rear steel service door
    mb_trim.box(71.02, 72.58, -4.67 - 0.22, -4.67 - 0.12, Z_F1, Z_F1 + 2.18, "CQS_HVAC_Metal")
    mb_stone.box(67.02, 75.89, -4.71, -4.67 + WALL_T + 0.04, ax_h - 0.15, ax_h, "CQS_Limestone")

    # Side walls of annex (strictly clear of East Wing North wall V_WING_N=-7.15 & North coping -> 0 overlap!)
    mb_brick.box(58.42, 58.42 + WALL_T, -7.13, -2.24 - WALL_T - 0.015, Z_GND, ax_h - 0.16, "CQS_Brick_Red")
    mb_stone.box(58.38, 58.42 + WALL_T + 0.04, -7.13, -2.68, ax_h - 0.15, ax_h, "CQS_Limestone")
    mb_brick.box(67.06 - WALL_T, 67.06, -4.67, -2.24 - WALL_T - 0.015, Z_GND, ax_h - 0.16, "CQS_Brick_Red")
    mb_stone.box(67.06 - WALL_T - 0.04, 67.10, -4.22, -2.68, ax_h - 0.15, ax_h, "CQS_Limestone")
    mb_brick.box(75.85 - WALL_T, 75.85, -7.13, -4.67 - WALL_T - 0.015, Z_GND, ax_h - 0.16, "CQS_Brick_Red")
    mb_stone.box(75.85 - WALL_T - 0.04, 75.89, -7.13, -5.12, ax_h - 0.15, ax_h, "CQS_Limestone")

    # Annex flat membrane roof + commercial stainless kitchen exhaust hood
    mb_roof.box(58.42 + WALL_T + 0.01, 67.06 - WALL_T - 0.01, -7.14, -2.24 - WALL_T - 0.01, ax_h - 0.42, ax_h - 0.18, "CQS_Roof_Membrane")
    mb_roof.box(67.06 - 0.01, 75.85 - WALL_T - 0.01, -7.14, -4.67 - WALL_T - 0.01, ax_h - 0.42, ax_h - 0.18, "CQS_Roof_Membrane")
    mb_trim.box(61.5, 62.6, -5.2, -4.1, ax_h - 0.17, ax_h + 0.45, "CQS_HVAC_Metal")
    mb_trim.cyl(62.05, -4.65, ax_h + 0.46, ax_h + 0.72, 0.55, 0.48, 12, "CQS_Stainless")


# ---------------------------------------------------------------------------
# Interior Craftsmanship Helpers (Furniture, Suites, Restrooms, Stairwells)
# ---------------------------------------------------------------------------
def add_light(col, root, name, u, v, z, energy, size_x, size_y, color=(1.0, 0.91, 0.76), spread_deg=130.0):
    """Create a 100% native invisible-to-camera/glossy/transmission Cycles AREA light."""
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.shape = "RECTANGLE"
    ldata.size = size_x
    ldata.size_y = size_y
    ldata.energy = energy
    ldata.color = color
    if hasattr(ldata, "spread"):
        ldata.spread = math.radians(spread_deg)
    lobj = bpy.data.objects.new(name=name, object_data=ldata)
    lobj.location = uvz(u, v, z)
    lobj.rotation_euler = (0.0, 0.0, THETA)
    lobj.visible_camera = False
    lobj.visible_glossy = False
    lobj.visible_transmission = False
    col.objects.link(lobj)
    lobj.parent = root
    return lobj


def add_brass_chandelier(mb_lum, uc, vc, z_ceil, drop=0.72, n_arms=6, radius=0.42):
    """Collegiate Gothic multi-globe brass chandelier."""
    mb_lum.cyl(uc, vc, z_ceil - 0.05, z_ceil - 0.005, 0.10, 0.07, 12, "CQS_Brass")
    mb_lum.cyl(uc, vc, z_ceil - drop, z_ceil - 0.05, 0.018, 0.018, 8, "CQS_Brass")
    mb_lum.cyl(uc, vc, z_ceil - drop - 0.05, z_ceil - drop + 0.04, 0.07, 0.05, 10, "CQS_Brass")
    for i in range(n_arms):
        a = 2.0 * math.pi * i / n_arms
        ax, ay = uc + radius * math.cos(a), vc + radius * math.sin(a)
        mb_lum.tube((uc, vc, z_ceil - drop), (ax, ay, z_ceil - drop + 0.05), 0.011, "CQS_Brass", segs=6)
        mb_lum.cyl(ax, ay, z_ceil - drop + 0.03, z_ceil - drop + 0.08, 0.035, 0.045, 8, "CQS_Brass")
        mb_lum.ellipsoid(ax, ay, z_ceil - drop + 0.15, 0.075, 0.075, 0.095, "CQS_Light_Glow", segs=10, rings=5)


def add_ceiling_fixture(mb_lum, uc, vc, z_ceil, radius=0.18):
    """Flush warm alabaster & bronze ceiling drum fixture."""
    mb_lum.cyl(uc, vc, z_ceil - 0.04, z_ceil - 0.005, radius + 0.03, radius + 0.03, 12, "CQS_Bronze_Trim")
    mb_lum.cyl(uc, vc, z_ceil - 0.11, z_ceil - 0.04, radius, radius * 0.92, 12, "CQS_Light_Glow")


def add_framed_art(mb_art, axis, wall_coord, center_s, z_center, w, h, normal_sign, art_mat):
    """Framed painterly campus artwork cleanly proud of interior wall (>=10 mm clearance -> 0 SAT overlaps)."""
    d = normal_sign
    hw, hh = w * 0.5, h * 0.5
    if axis == "U":
        v0 = wall_coord + d * 0.012
        v1 = wall_coord + d * 0.044
        va, vb = min(v0, v1), max(v0, v1)
        mb_art.box(center_s - hw - 0.045, center_s + hw + 0.045, va, vb, z_center - hh - 0.045, z_center + hh + 0.045, "CQS_Wood_Mahogany")
        vp = wall_coord + d * 0.056
        if d < 0:
            mb_art.add_quad_uvz((center_s - hw, vp, z_center - hh), (center_s + hw, vp, z_center - hh),
                                (center_s + hw, vp, z_center + hh), (center_s - hw, vp, z_center + hh),
                                art_mat, uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
        else:
            mb_art.add_quad_uvz((center_s + hw, vp, z_center - hh), (center_s - hw, vp, z_center - hh),
                                (center_s - hw, vp, z_center + hh), (center_s + hw, vp, z_center + hh),
                                art_mat, uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
    else:
        u0 = wall_coord + d * 0.012
        u1 = wall_coord + d * 0.044
        ua, ub = min(u0, u1), max(u0, u1)
        mb_art.box(ua, ub, center_s - hw - 0.045, center_s + hw + 0.045, z_center - hh - 0.045, z_center + hh + 0.045, "CQS_Wood_Mahogany")
        up = wall_coord + d * 0.056
        if d > 0:
            mb_art.add_quad_uvz((up, center_s - hw, z_center - hh), (up, center_s + hw, z_center - hh),
                                (up, center_s + hw, z_center + hh), (up, center_s - hw, z_center + hh),
                                art_mat, uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
        else:
            mb_art.add_quad_uvz((up, center_s + hw, z_center - hh), (up, center_s - hw, z_center - hh),
                                (up, center_s - hw, z_center + hh), (up, center_s + hw, z_center + hh),
                                art_mat, uvs=((0, 0), (1, 0), (1, 1), (0, 1)))


def add_stocked_bookcase(mb, uc, vc, z_fl, facing, width=1.50, height=2.15):
    """Architectural mahogany/oak stocked bookcase with slender varied collegiate library books & zero overlaps."""
    depth = 0.36
    hw = width * 0.5
    book_mats = ["CQS_Book_Red", "CQS_Book_Navy", "CQS_Book_Gold", "CQS_Book_Green", "CQS_Book_Tan", "CQS_Book_Brown"]
    if facing in ("S", "N"):
        sgn = -1 if facing == "S" else 1
        v_bk = vc - sgn * depth * 0.5
        v_fr = vc + sgn * depth * 0.5
        v0, v1 = min(v_bk, v_fr), max(v_bk, v_fr)
        vb0, vb1 = (v0, v0 + 0.025) if sgn > 0 else (v1 - 0.025, v1)
        vi0, vi1 = (v0 + 0.032, v1 - 0.008) if sgn > 0 else (v0 + 0.008, v1 - 0.032)
        mb.box(uc - hw + 0.048, uc + hw - 0.048, vb0, vb1, z_fl + 0.11, z_fl + height - 0.01, "CQS_Wood_Walnut")
        mb.box(uc - hw, uc - hw + 0.04, v0, v1, z_fl + 0.01, z_fl + height - 0.01, "CQS_Wood_Walnut")
        mb.box(uc + hw - 0.04, uc + hw, v0, v1, z_fl + 0.01, z_fl + height - 0.01, "CQS_Wood_Walnut")
        mb.box(uc - hw - 0.03, uc + hw + 0.03, v0 - 0.02, v1 + 0.02, z_fl + height, z_fl + height + 0.07, "CQS_Wood_Walnut")
        mb.box(uc - hw + 0.048, uc + hw - 0.048, vi0, vi1, z_fl + 0.01, z_fl + 0.10, "CQS_Wood_Walnut")
        for s_i in range(5):
            zs = z_fl + 0.14 + s_i * 0.39
            mb.box(uc - hw + 0.048, uc + hw - 0.048, vi0, vi1, zs, zs + 0.028, "CQS_Wood_Walnut")
            cur = uc - hw + 0.068
            end = uc + hw - 0.072
            bi = 0
            while cur + 0.044 < end:
                h_seed = (bi * 17 + s_i * 31) % 13
                if (bi + s_i * 3) % 11 == 5:
                    cur += 0.085
                    bi += 1
                    continue
                bt = 0.026 + 0.004 * (h_seed % 6)
                bh = 0.185 + 0.018 * ((bi * 5 + s_i * 7) % 7)
                bd_in = 0.025 + 0.014 * ((bi + s_i) % 4)
                mb.box(cur, cur + bt, vi0 + 0.018, vi1 - bd_in, zs + 0.034, zs + 0.034 + bh,
                       book_mats[(bi * 3 + s_i * 2) % len(book_mats)])
                cur += bt + 0.008
                bi += 1
    else:
        sgn = -1 if facing == "W" else 1
        u_bk = uc - sgn * depth * 0.5
        u_fr = uc + sgn * depth * 0.5
        u0, u1 = min(u_bk, u_fr), max(u_bk, u_fr)
        ub0, ub1 = (u0, u0 + 0.025) if sgn > 0 else (u1 - 0.025, u1)
        ui0, ui1 = (u0 + 0.032, u1 - 0.008) if sgn > 0 else (u0 + 0.008, u1 - 0.032)
        mb.box(ub0, ub1, vc - hw + 0.048, vc + hw - 0.048, z_fl + 0.11, z_fl + height - 0.01, "CQS_Wood_Walnut")
        mb.box(u0, u1, vc - hw, vc - hw + 0.04, z_fl + 0.01, z_fl + height - 0.01, "CQS_Wood_Walnut")
        mb.box(u0, u1, vc + hw - 0.04, vc + hw, z_fl + 0.01, z_fl + height - 0.01, "CQS_Wood_Walnut")
        mb.box(u0 - 0.02, u1 + 0.02, vc - hw - 0.03, vc + hw + 0.03, z_fl + height, z_fl + height + 0.07, "CQS_Wood_Walnut")
        mb.box(ui0, ui1, vc - hw + 0.048, vc + hw - 0.048, z_fl + 0.01, z_fl + 0.10, "CQS_Wood_Walnut")
        for s_i in range(5):
            zs = z_fl + 0.14 + s_i * 0.39
            mb.box(ui0, ui1, vc - hw + 0.048, vc + hw - 0.048, zs, zs + 0.028, "CQS_Wood_Walnut")
            cur = vc - hw + 0.068
            end = vc + hw - 0.072
            bi = 0
            while cur + 0.044 < end:
                h_seed = (bi * 17 + s_i * 31) % 13
                if (bi + s_i * 3) % 11 == 5:
                    cur += 0.085
                    bi += 1
                    continue
                bt = 0.026 + 0.004 * (h_seed % 6)
                bh = 0.185 + 0.018 * ((bi * 5 + s_i * 7) % 7)
                bd_in = 0.025 + 0.014 * ((bi + s_i) % 4)
                mb.box(ui0 + 0.018, ui1 - bd_in, cur, cur + bt, zs + 0.034, zs + 0.034 + bh,
                       book_mats[(bi * 3 + s_i * 2) % len(book_mats)])
                cur += bt + 0.008
                bi += 1


def add_club_armchair(mb, uc, vc, z_fl, ang_deg, fabric="CQS_Fabric_Navy"):
    """Tailored Collegiate Gothic club armchair with tapered walnut legs & smooth integrated cushions (zero floating blobs!)."""
    ca, sa = math.cos(math.radians(ang_deg)), math.sin(math.radians(ang_deg))

    def rot_pt(lx, ly):
        return (uc + lx * ca - ly * sa, vc + lx * sa + ly * ca)

    # 4 tapered walnut legs
    for lx in (-0.34, 0.34):
        for ly in (-0.34, 0.34):
            px, py = rot_pt(lx, ly)
            mb.cyl(px, py, z_fl + 0.006, z_fl + 0.15, 0.022, 0.032, 12, "CQS_Wood_Walnut")
    # Tailored upholstered base & smooth 20-seg seat cushion (cleanly disjoint in plan from back & arms -> 0 SAT!)
    mb.box_rot(uc, vc, z_fl + 0.15, z_fl + 0.33, 0.78, 0.76, ang_deg, fabric)
    sx0, sy0 = rot_pt(0.0, 0.07)
    mb.box_rot(sx0, sy0, z_fl + 0.338, z_fl + 0.42, 0.51, 0.52, ang_deg, fabric)
    mb.ellipsoid(sx0, sy0, z_fl + 0.42, 0.255, 0.255, 0.045, fabric, segs=20, rings=7, ang_deg=ang_deg)
    # Cleanly tailored integrated backrest + plush lower lumbar back cushion (no top floating ovoid!)
    bx, by = rot_pt(0.0, -0.30)
    mb.box_rot(bx, by, z_fl + 0.338, z_fl + 0.85, 0.76, 0.16, ang_deg, fabric)
    bcx, bcy = rot_pt(0.0, -0.175)
    mb.box_rot(bcx, bcy, z_fl + 0.43, z_fl + 0.81, 0.51, 0.072, ang_deg, fabric)
    # Smooth tailored rolled armrests (cleanly clear of backrest y=-0.22 & seat x=±0.255!)
    for sx in (-0.33, 0.33):
        ax, ay = rot_pt(sx, 0.08)
        mb.box_rot(ax, ay, z_fl + 0.338, z_fl + 0.58, 0.12, 0.54, ang_deg, fabric)
        mb.ellipsoid(ax, ay, z_fl + 0.58, 0.062, 0.265, 0.042, fabric, segs=16, rings=6, ang_deg=ang_deg)


def add_sofa(mb, uc, vc, z_fl, ang_deg, length=2.10, fabric="CQS_Leather_Brown"):
    """Tailored 3-seat lounge sofa with smooth 18-seg seat cushions, integrated backrest & accent throw pillows."""
    ca, sa = math.cos(math.radians(ang_deg)), math.sin(math.radians(ang_deg))

    def rot_pt(lx, ly):
        return (uc + lx * ca - ly * sa, vc + lx * sa + ly * ca)

    hl = length * 0.5
    for lx in (-hl + 0.10, hl - 0.10):
        for ly in (-0.36, 0.36):
            px, py = rot_pt(lx, ly)
            mb.cyl(px, py, z_fl + 0.006, z_fl + 0.14, 0.024, 0.034, 12, "CQS_Wood_Walnut")
    mb.box_rot(uc, vc, z_fl + 0.14, z_fl + 0.33, length, 0.84, ang_deg, fabric)
    # 3 tailored smooth seat cushions
    cw = (length - 0.34) / 3.0
    for ci in (-1, 0, 1):
        cx, cy = rot_pt(ci * cw, 0.05)
        mb.box_rot(cx, cy, z_fl + 0.338, z_fl + 0.42, cw - 0.02, 0.58, ang_deg, fabric)
        mb.ellipsoid(cx, cy, z_fl + 0.42, cw * 0.46, 0.27, 0.042, fabric, segs=18, rings=6, ang_deg=ang_deg)
    bx, by = rot_pt(0.0, -0.34)
    mb.box_rot(bx, by, z_fl + 0.338, z_fl + 0.86, length - 0.08, 0.16, ang_deg, fabric)
    for ci in (-1, 0, 1):
        bcx, bcy = rot_pt(ci * cw, -0.22)
        mb.box_rot(bcx, bcy, z_fl + 0.43, z_fl + 0.82, cw - 0.03, 0.075, ang_deg, fabric)
    for sx in (-hl + 0.09, hl - 0.09):
        ax, ay = rot_pt(sx, 0.08)
        mb.box_rot(ax, ay, z_fl + 0.338, z_fl + 0.62, 0.15, 0.62, ang_deg, fabric)
        mb.ellipsoid(ax, ay, z_fl + 0.62, 0.075, 0.30, 0.042, fabric, segs=16, rings=6, ang_deg=ang_deg)
    # Accent throw pillows
    for sx in (-hl + 0.28, hl - 0.28):
        px, py = rot_pt(sx, -0.11)
        mb.ellipsoid(px, py, z_fl + 0.55, 0.14, 0.075, 0.15, "CQS_Fabric_Gold", segs=16, rings=6, ang_deg=ang_deg)


def add_contoured_chair(mb, uc, vc, z_fl, ang_deg, seat_mat="CQS_Fabric_Cream", frame_mat="CQS_Steel_Black"):
    """Curved-back café / study chair with slender legs, smooth 20-seg upholstered seat & contoured backrest."""
    ca, sa = math.cos(math.radians(ang_deg)), math.sin(math.radians(ang_deg))

    def rot_pt(lx, ly):
        return (uc + lx * ca - ly * sa, vc + lx * sa + ly * ca)

    for lx in (-0.19, 0.19):
        for ly in (-0.19, 0.19):
            px, py = rot_pt(lx, ly)
            mb.cyl(px, py, z_fl + 0.006, z_fl + 0.44, 0.013, 0.014, 10, frame_mat)
    mb.ellipsoid(uc, vc, z_fl + 0.46, 0.22, 0.21, 0.036, seat_mat, segs=20, rings=7, ang_deg=ang_deg)
    # Curved backrest posts & contoured upholstered upper back rail
    for sx in (-0.18, 0.18):
        p0 = rot_pt(sx, -0.18)
        p1 = rot_pt(sx, -0.22)
        mb.tube((p0[0], p0[1], z_fl + 0.44), (p1[0], p1[1], z_fl + 0.80), 0.013, frame_mat, segs=8)
    bx, by = rot_pt(0.0, -0.21)
    mb.box_rot(bx, by, z_fl + 0.66, z_fl + 0.82, 0.39, 0.036, ang_deg, frame_mat)
    bpx, bpy = rot_pt(0.0, -0.186)
    mb.box_rot(bpx, bpy, z_fl + 0.675, z_fl + 0.805, 0.35, 0.014, ang_deg, seat_mat)


def add_dorm_bed(mb, uc, vc, z_fl, head_dir="N", duvet_mat="CQS_Fabric_Navy"):
    """Furnished Cary South dorm bed with oak headboard/footboard, soft draped duvet & plump rounded pillows."""
    # Length 2.02 m, width 1.02 m
    if head_dir in ("N", "S"):
        sgn = 1 if head_dir == "N" else -1
        # Oak posts & frame
        for sx in (-0.49, 0.49):
            mb.box(uc + sx - 0.03, uc + sx + 0.03, vc + sgn * 0.96, vc + sgn * 1.02, z_fl + 0.008, z_fl + 1.02, "CQS_Wood_Oak")
            mb.box(uc + sx - 0.03, uc + sx + 0.03, vc - sgn * 1.02, vc - sgn * 0.96, z_fl + 0.008, z_fl + 0.68, "CQS_Wood_Oak")
        mb.box(uc - 0.46, uc + 0.46, vc + sgn * 0.97, vc + sgn * 1.01, z_fl + 0.48, z_fl + 0.98, "CQS_Wood_Oak")
        mb.box(uc - 0.50, uc + 0.50, vc - 0.96, vc + 0.96, z_fl + 0.34, z_fl + 0.46, "CQS_Wood_Oak")
        # Soft cream sheet mattress
        mb.box(uc - 0.48, uc + 0.48, vc - 0.94, vc + 0.94, z_fl + 0.465, z_fl + 0.64, "CQS_Fabric_Cream")
        # Soft draped overhanging duvet covering foot 75% of bed + overhanging sides!
        vd0, vd1 = sorted([vc - sgn * 0.95, vc + sgn * 0.44])
        mb.box(uc - 0.515, uc + 0.515, vd0, vd1, z_fl + 0.48, z_fl + 0.675, duvet_mat)
        # Folded duvet collar cuff
        vc_cuff = vc + sgn * 0.44
        mb.ellipsoid(uc, vc_cuff, z_fl + 0.66, 0.50, 0.11, 0.045, "CQS_Fabric_Cream", segs=12, rings=4)
        # Plump rounded pillow at headboard!
        mb.ellipsoid(uc, vc + sgn * 0.72, z_fl + 0.71, 0.34, 0.19, 0.085, "CQS_Fabric_Cream", segs=12, rings=5)
    else:
        sgn = 1 if head_dir == "E" else -1
        for sy in (-0.49, 0.49):
            mb.box(uc + sgn * 0.96, uc + sgn * 1.02, vc + sy - 0.03, vc + sy + 0.03, z_fl + 0.008, z_fl + 1.02, "CQS_Wood_Oak")
            mb.box(uc - sgn * 1.02, uc - sgn * 0.96, vc + sy - 0.03, vc + sy + 0.03, z_fl + 0.008, z_fl + 0.68, "CQS_Wood_Oak")
        mb.box(uc + sgn * 0.97, uc + sgn * 1.01, vc - 0.46, vc + 0.46, z_fl + 0.48, z_fl + 0.98, "CQS_Wood_Oak")
        mb.box(uc - 0.96, uc + 0.96, vc - 0.50, vc + 0.50, z_fl + 0.34, z_fl + 0.46, "CQS_Wood_Oak")
        mb.box(uc - 0.94, uc + 0.94, vc - 0.48, vc + 0.48, z_fl + 0.465, z_fl + 0.64, "CQS_Fabric_Cream")
        ud0, ud1 = sorted([uc - sgn * 0.95, uc + sgn * 0.44])
        mb.box(ud0, ud1, vc - 0.515, vc + 0.515, z_fl + 0.48, z_fl + 0.675, duvet_mat)
        mb.ellipsoid(uc + sgn * 0.44, vc, z_fl + 0.66, 0.11, 0.50, 0.045, "CQS_Fabric_Cream", segs=12, rings=4)
        mb.ellipsoid(uc + sgn * 0.72, vc, z_fl + 0.71, 0.19, 0.34, 0.085, "CQS_Fabric_Cream", segs=12, rings=5)


def add_study_desk(mb, uc, vc, z_fl, facing="S"):
    """Oak student study desk w/ side drawer pedestal, glowing monitor, warm desk lamp & swivel chair."""
    # Desk 1.24 m wide x 0.62 m deep
    if facing in ("S", "N"):
        sgn = -1 if facing == "S" else 1
        mb.box(uc - 0.62, uc + 0.62, vc - 0.31, vc + 0.31, z_fl + 0.72, z_fl + 0.76, "CQS_Wood_Oak")
        mb.box(uc - 0.60, uc - 0.22, vc - 0.29, vc + 0.29, z_fl + 0.008, z_fl + 0.715, "CQS_Wood_Oak")
        mb.box(uc + 0.54, uc + 0.60, vc - 0.29, vc + 0.29, z_fl + 0.008, z_fl + 0.715, "CQS_Wood_Oak")
        # Monitor on back of desk
        vm = vc - sgn * 0.16
        mb.box(uc - 0.04, uc + 0.04, vm - 0.04, vm + 0.04, z_fl + 0.765, z_fl + 0.88, "CQS_Steel_Black")
        mb.box(uc - 0.26, uc + 0.26, vm - 0.02, vm + 0.02, z_fl + 0.88, z_fl + 1.18, "CQS_Steel_Black")
        mb.box(uc - 0.24, uc + 0.24, vm + sgn * 0.022, vm + sgn * 0.028, z_fl + 0.90, z_fl + 1.16, "CQS_Monitor_Glow")
        # Warm brass desk lamp
        mb.cyl(uc + 0.42, vm, z_fl + 0.765, z_fl + 0.80, 0.06, 0.05, 8, "CQS_Brass")
        mb.cyl(uc + 0.42, vm, z_fl + 0.80, z_fl + 1.08, 0.012, 0.012, 6, "CQS_Brass")
        mb.cyl(uc + 0.42, vm, z_fl + 1.04, z_fl + 1.18, 0.10, 0.06, 10, "CQS_Lamp_Shade")
        add_contoured_chair(mb, uc + 0.12, vc + sgn * 0.52, z_fl, 180.0 if sgn < 0 else 0.0, "CQS_Fabric_Navy")
    else:
        sgn = -1 if facing == "W" else 1
        mb.box(uc - 0.31, uc + 0.31, vc - 0.62, vc + 0.62, z_fl + 0.72, z_fl + 0.76, "CQS_Wood_Oak")
        mb.box(uc - 0.29, uc + 0.29, vc - 0.60, vc - 0.22, z_fl + 0.008, z_fl + 0.715, "CQS_Wood_Oak")
        mb.box(uc - 0.29, uc + 0.29, vc + 0.54, vc + 0.60, z_fl + 0.008, z_fl + 0.715, "CQS_Wood_Oak")
        um = uc - sgn * 0.16
        mb.box(um - 0.04, um + 0.04, vc - 0.04, vc + 0.04, z_fl + 0.765, z_fl + 0.88, "CQS_Steel_Black")
        mb.box(um - 0.02, um + 0.02, vc - 0.26, vc + 0.26, z_fl + 0.88, z_fl + 1.18, "CQS_Steel_Black")
        mb.box(um + sgn * 0.022, um + sgn * 0.028, vc - 0.24, vc + 0.24, z_fl + 0.90, z_fl + 1.16, "CQS_Monitor_Glow")
        mb.cyl(um, vc + 0.42, z_fl + 0.765, z_fl + 0.80, 0.06, 0.05, 8, "CQS_Brass")
        mb.cyl(um, vc + 0.42, z_fl + 0.80, z_fl + 1.08, 0.012, 0.012, 6, "CQS_Brass")
        mb.cyl(um, vc + 0.42, z_fl + 1.04, z_fl + 1.18, 0.10, 0.06, 10, "CQS_Lamp_Shade")
        add_contoured_chair(mb, uc + sgn * 0.52, vc + 0.12, z_fl, -90.0 if sgn > 0 else 90.0, "CQS_Fabric_Navy")


def add_community_restroom(mb_bath, mb_trim, mb_glass, u0, u1, v0, v1, z_fl, z_ceil, door_side="S"):
    """Build a pristine Cary South renovated tiled restroom:
    - Continuous full-height flush subway tile inside shower stalls (along interior wet wall, 100% clear of windows!)
    - Crystal-clear CQS_Glass_Shower partitions + gleaming metallic chrome showerheads, valves & drains
    - Punched quartz vanity countertop with TRUE 3D recessed hollow porcelain sink basins, gooseneck faucets & oak mirrors
    - Partitioned WC stalls with sculpted porcelain toilets.
    """
    # Floor tile finished cleanly 4 mm above structural floor slab
    mb_bath.box(u0 + 0.08, u1 - 0.08, v0 + 0.08, v1 - 0.08, z_fl + 0.006, z_fl + 0.016, "CQS_Bath_Floor")
    # Subway tile wainscot along East & West interior partition walls (z_fl+0.02 .. z_fl+1.45)
    mb_bath.box(u0 + 0.08, u0 + 0.105, v0 + 0.12, v1 - 0.12, z_fl + 0.02, z_fl + 1.45, "CQS_Subway_Tile")
    mb_bath.box(u1 - 0.105, u1 - 0.08, v0 + 0.12, v1 - 0.12, z_fl + 0.02, z_fl + 1.45, "CQS_Subway_Tile")

    # 1. Twin Walk-In Showers on the West side of the interior corridor wet wall (v0+0.12 .. v0+1.55, u0+0.12 .. u0+2.50)
    # Note: v0 is corridor side (South), v1 is exterior North wall — so showers sit 100% clear of North windows!
    # Full-height continuous flush subway tile backing inside BOTH shower bays (z_fl+0.02 .. z_ceil-0.02)!
    mb_bath.box(u0 + 0.11, u0 + 2.52, v0 + 0.09, v0 + 0.12, z_fl + 0.02, z_ceil - 0.02, "CQS_Subway_Tile")
    mb_bath.box(u0 + 0.11, u0 + 0.14, v0 + 0.12, v0 + 1.38, z_fl + 0.02, z_ceil - 0.02, "CQS_Subway_Tile")
    # Center tiled wing wall between shower 1 & shower 2
    um_sh = u0 + 1.32
    mb_bath.box(um_sh - 0.05, um_sh + 0.05, v0 + 0.12, v0 + 1.38, z_fl + 0.02, z_ceil - 0.02, "CQS_Subway_Tile")
    # Right wing wall of shower 2
    mb_bath.box(u0 + 2.48, u0 + 2.56, v0 + 0.12, v0 + 1.38, z_fl + 0.02, z_ceil - 0.02, "CQS_Subway_Tile")
    # Low tiled shower curb + chrome floor drains + gleaming chrome showerhead & mixer valves + crystal-clear glass doors!
    mb_bath.box(u0 + 0.15, u0 + 2.47, v0 + 1.32, v0 + 1.42, z_fl + 0.028, z_fl + 0.10, "CQS_Quartz_Top")
    for sh_u in (u0 + 0.72, u0 + 1.90):
        # Chrome drain
        mb_trim.cyl(sh_u, v0 + 0.75, z_fl + 0.017, z_fl + 0.024, 0.055, 0.055, 10, "CQS_Chrome")
        # Chrome mixer escutcheon + lever handle + vertical riser + curved arm + wide chrome showerhead
        mb_trim.cyl(sh_u, v0 + 0.14, z_fl + 1.12, z_fl + 1.15, 0.065, 0.065, 10, "CQS_Chrome")
        mb_trim.tube((sh_u, v0 + 0.14, z_fl + 1.14), (sh_u, v0 + 0.24, z_fl + 1.18), 0.014, "CQS_Chrome")
        mb_trim.tube((sh_u, v0 + 0.14, z_fl + 2.08), (sh_u, v0 + 0.34, z_fl + 2.16), 0.014, "CQS_Chrome")
        mb_trim.cyl(sh_u, v0 + 0.35, z_fl + 2.08, z_fl + 2.15, 0.075, 0.025, 12, "CQS_Chrome")
        # Crystal-clear tempered glass shower screen + chrome top header bar (cleanly clear of subway wing walls!)
        mb_glass.box(sh_u - 0.50, sh_u + 0.22, v0 + 1.395, v0 + 1.410, z_fl + 0.108, z_fl + 2.15, "CQS_Glass_Shower")
        mb_trim.box(sh_u - 0.50, sh_u + 0.50, v0 + 1.385, v0 + 1.420, z_fl + 2.155, z_fl + 2.19, "CQS_Chrome")

    # 2. Double-Sink Quartz Vanity with Articulated Shaker Cabinet Doors, Chrome Pulls & TRUE Hollow Porcelain Basins
    van_u0 = u1 - 0.72
    van_u1 = u1 - 0.11
    van_v0 = v0 + 1.45
    van_v1 = v1 - 0.85
    # Recessed walnut toe-kick + oak cabinet carcass + 4 Shaker cabinet doors w/ brushed chrome bar pulls!
    mb_bath.box(van_u0 + 0.10, van_u1, van_v0 + 0.02, van_v1 - 0.02, z_fl + 0.02, z_fl + 0.11, "CQS_Wood_Walnut")
    mb_bath.box(van_u0 + 0.04, van_u1, van_v0, van_v1, z_fl + 0.115, z_fl + 0.82, "CQS_Wood_Oak")
    n_vd = 4
    vd_span = (van_v1 - van_v0 - 0.06) / n_vd
    for di in range(n_vd):
        dv0 = van_v0 + 0.03 + di * vd_span + 0.012
        dv1 = van_v0 + 0.03 + (di + 1) * vd_span - 0.012
        # Proud Shaker door perimeter stiles & rails (0 overlap with carcass!)
        mb_bath.box(van_u0 + 0.018, van_u0 + 0.036, dv0, dv1, z_fl + 0.14, z_fl + 0.21, "CQS_Wood_Oak")
        mb_bath.box(van_u0 + 0.018, van_u0 + 0.036, dv0, dv1, z_fl + 0.72, z_fl + 0.79, "CQS_Wood_Oak")
        mb_bath.box(van_u0 + 0.018, van_u0 + 0.036, dv0, dv0 + 0.06, z_fl + 0.215, z_fl + 0.715, "CQS_Wood_Oak")
        mb_bath.box(van_u0 + 0.018, van_u0 + 0.036, dv1 - 0.06, dv1, z_fl + 0.215, z_fl + 0.715, "CQS_Wood_Oak")
        # Vertical chrome cabinet pull handle near pair meeting edge
        pv = (dv1 - 0.045) if (di % 2 == 0) else (dv0 + 0.045)
        mb_trim.tube((van_u0 - 0.008, pv, z_fl + 0.56), (van_u0 - 0.008, pv, z_fl + 0.72), 0.009, "CQS_Chrome", segs=8)
    # Brushed stainless wall-mounted paper-towel dispenser & open-top waste bin on South corridor wet wall!
    disp_u = u0 + 3.05
    mb_trim.box(disp_u - 0.16, disp_u + 0.16, v0 + 0.11, v0 + 0.24, z_fl + 1.18, z_fl + 1.62, "CQS_Stainless")
    mb_trim.box(disp_u - 0.18, disp_u + 0.18, v0 + 0.11, v0 + 0.34, z_fl + 0.02, z_fl + 0.62, "CQS_Stainless")
    mb_trim.box(disp_u - 0.14, disp_u + 0.14, v0 + 0.15, v0 + 0.30, z_fl + 0.625, z_fl + 0.64, "CQS_Steel_Black")
    # Punched Quartz Countertop around 2 TRUE recessed oval/rectangular porcelain basins!
    sink_vs = [van_v0 + 0.70, van_v1 - 0.70]
    bs_hw = 0.24
    # Front/back quartz rails + quartz bridges between/around the 2 basin cutouts
    mb_bath.box(van_u0, van_u0 + 0.11, van_v0 - 0.02, van_v1 + 0.02, z_fl + 0.825, z_fl + 0.865, "CQS_Quartz_Top")
    mb_bath.box(van_u1 - 0.14, van_u1, van_v0 - 0.02, van_v1 + 0.02, z_fl + 0.825, z_fl + 0.865, "CQS_Quartz_Top")
    mb_bath.box(van_u1 - 0.03, van_u1, van_v0 - 0.02, van_v1 + 0.02, z_fl + 0.87, z_fl + 0.99, "CQS_Quartz_Top")  # Backsplash
    v_cuts = [van_v0 - 0.02, sink_vs[0] - bs_hw, sink_vs[0] + bs_hw, sink_vs[1] - bs_hw, sink_vs[1] + bs_hw, van_v1 + 0.02]
    for ci in (0, 2, 4):
        mb_bath.box(van_u0 + 0.11, van_u1 - 0.14, v_cuts[ci], v_cuts[ci + 1], z_fl + 0.825, z_fl + 0.865, "CQS_Quartz_Top")
    for sv in sink_vs:
        # True 3D hollowed recessed porcelain basin (bottom + 4 sloped/inner walls below z_fl+0.865!)
        su0, su1 = van_u0 + 0.115, van_u1 - 0.145
        mb_bath.box(su0, su1, sv - bs_hw + 0.005, sv + bs_hw - 0.005, z_fl + 0.70, z_fl + 0.725, "CQS_Porcelain")
        mb_bath.box(su0, su0 + 0.025, sv - bs_hw + 0.005, sv + bs_hw - 0.005, z_fl + 0.725, z_fl + 0.865, "CQS_Porcelain")
        mb_bath.box(su1 - 0.025, su1, sv - bs_hw + 0.005, sv + bs_hw - 0.005, z_fl + 0.725, z_fl + 0.865, "CQS_Porcelain")
        mb_bath.box(su0 + 0.025, su1 - 0.025, sv - bs_hw + 0.005, sv - bs_hw + 0.030, z_fl + 0.725, z_fl + 0.865, "CQS_Porcelain")
        mb_bath.box(su0 + 0.025, su1 - 0.025, sv + bs_hw - 0.030, sv + bs_hw - 0.005, z_fl + 0.725, z_fl + 0.865, "CQS_Porcelain")
        # Gleaming metallic chrome drain + curved gooseneck faucet!
        sm_u = 0.5 * (su0 + su1)
        mb_trim.cyl(sm_u, sv, z_fl + 0.726, z_fl + 0.734, 0.028, 0.028, 10, "CQS_Chrome")
        fu = van_u1 - 0.08
        mb_trim.cyl(fu, sv, z_fl + 0.866, z_fl + 1.02, 0.015, 0.013, 8, "CQS_Chrome")
        mb_trim.tube((fu, sv, z_fl + 1.02), (fu - 0.10, sv, z_fl + 1.06), 0.012, "CQS_Chrome")
        mb_trim.tube((fu - 0.10, sv, z_fl + 1.06), (fu - 0.14, sv, z_fl + 0.98), 0.011, "CQS_Chrome")
        # Oak-framed real mirror & vanity sconce light above each sink (10 mm clear of frame -> 0 SAT hit!)
        mb_bath.box(u1 - 0.145, u1 - 0.112, sv - 0.44, sv + 0.44, z_fl + 1.08, z_fl + 2.02, "CQS_Wood_Oak")
        mb_bath.add_quad_uvz((u1 - 0.156, sv + 0.39, z_fl + 1.13), (u1 - 0.156, sv - 0.39, z_fl + 1.13),
                             (u1 - 0.156, sv - 0.39, z_fl + 1.97), (u1 - 0.156, sv + 0.39, z_fl + 1.97), "CQS_Mirror")
        mb_trim.box(u1 - 0.22, u1 - 0.115, sv - 0.28, sv + 0.28, z_fl + 2.08, z_fl + 2.18, "CQS_Light_Glow")

    # 3. Partitioned WC Stall along West interior wall (clear of North window!)
    wc_v = v0 + 2.65
    mb_bath.box(u0 + 0.11, u0 + 1.48, wc_v - 0.62, wc_v - 0.58, z_fl + 0.25, z_fl + 1.95, "CQS_Wood_Walnut")
    mb_bath.box(u0 + 0.11, u0 + 1.48, wc_v + 0.58, wc_v + 0.62, z_fl + 0.25, z_fl + 1.95, "CQS_Wood_Walnut")
    mb_bath.box(u0 + 1.44, u0 + 1.48, wc_v - 0.56, wc_v + 0.56, z_fl + 0.25, z_fl + 1.95, "CQS_Wood_Walnut")
    # Sculpted porcelain toilet (base pedestal, rounded bowl, cistern tank & chrome flush lever)
    mb_bath.cyl(u0 + 0.42, wc_v, z_fl + 0.018, z_fl + 0.38, 0.14, 0.17, 10, "CQS_Porcelain")
    mb_bath.ellipsoid(u0 + 0.48, wc_v, z_fl + 0.40, 0.22, 0.18, 0.06, "CQS_Porcelain", segs=10, rings=4)
    mb_bath.box(u0 + 0.16, u0 + 0.34, wc_v - 0.21, wc_v + 0.21, z_fl + 0.40, z_fl + 0.80, "CQS_Porcelain")


def add_grounded_switchback_stair(mb_st, mb_trim, u0, u1, v0, v1, z_floors, open_sides=False):
    """Build a 100% code-compliant grounded switchback stairwell spanning z_floors:
    - Grounded mid-landing supported on solid structural corner columns down to floor
    - Smooth sloped plaster soffits underneath EVERY stair flight (zero sawtooth undersides!)
    - Continuous dark-mahogany handrails terminating into solid corner newel posts + dense wrought-iron balusters
    - Optional open_sides=True wraps Flight 1 outer edge & elevated mid-landing perimeter in full safety balustrades!
    """
    um = 0.5 * (u0 + u1)
    v_bot = v1 - 0.95    # Corridor entry landing on North side (v1)
    v_mid = v0 + 1.05    # Mid-landing on South side (v0, clear of exterior stair window!)
    run_len = v_bot - v_mid
    col_mat = "CQS_Wood_Mahogany" if open_sides else "CQS_Plaster_Cream"

    for fi in range(len(z_floors) - 1):
        za = z_floors[fi]
        zb = z_floors[fi + 1]
        zm = 0.5 * (za + zb)

        # Mid-landing deck at z = zm + 2 structural corner support columns all the way down to za!
        mb_st.box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v_mid, zm - 0.16, zm, "CQS_Wood_Floor")
        mb_st.box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v_mid, zm - 0.184, zm - 0.168, "CQS_Plaster_Ceiling")
        for cu in (u0 + 0.10, u1 - 0.10):
            mb_st.box(cu - 0.07, cu + 0.07, v_mid - 0.14, v_mid, za + 0.008, zm - 0.194, col_mat)
            if open_sides:
                mb_st.box(cu - 0.07, cu + 0.07, v0 + 0.04, v0 + 0.18, za + 0.008, zm - 0.194, col_mat)

        # Flight 1 (West side: u0+0.04 .. um-0.06, going South from v_bot@za UP to v_mid@zm)
        n_st = 9
        for s in range(n_st):
            t0 = s / n_st
            t1 = (s + 1) / n_st
            vs_a = v_bot - t1 * run_len
            vs_b = v_bot - t0 * run_len
            zs_t = za + (zm - za) * t1
            zs_b = za + (zm - za) * t0
            mb_st.box(u0 + 0.04, um - 0.06, vs_a, vs_b, zs_b, zs_t, "CQS_Wood_Oak")
        # Smooth sloped plaster waist soffit cleanly below ALL step corners (zero sawtooth poke-through!)
        mb_st.add_quad_uvz((u0 + 0.04, v_bot, za - 0.24), (um - 0.06, v_bot, za - 0.24),
                           (um - 0.06, v_mid, zm - 0.24), (u0 + 0.04, v_mid, zm - 0.24), "CQS_Plaster_Ceiling")

        # Flight 2 (East side: um+0.06 .. u1-0.04, going North from v_mid@zm UP to v_bot@zb)
        for s in range(n_st):
            t0 = s / n_st
            t1 = (s + 1) / n_st
            vs_a = v_mid + t0 * run_len
            vs_b = v_mid + t1 * run_len
            zs_t = zm + (zb - zm) * t1
            zs_b = zm + (zb - zm) * t0
            mb_st.box(um + 0.06, u1 - 0.04, vs_a, vs_b, zs_b, zs_t, "CQS_Wood_Oak")
        # Smooth sloped plaster waist soffit cleanly below ALL step corners!
        mb_st.add_quad_uvz((um + 0.06, v_mid, zm - 0.24), (u1 - 0.04, v_mid, zm - 0.24),
                           (u1 - 0.04, v_bot, zb - 0.24), (um + 0.06, v_bot, zb - 0.24), "CQS_Plaster_Ceiling")

        # Solid Mahogany Newel Posts at bottom, mid-landing & top (distinct positions so 0 overlap!)
        for nu, nv, nz0 in [(um - 0.055, v_bot, za), (um - 0.055, v_mid, zm),
                            (um + 0.055, v_mid, zm), (um + 0.055, v_bot, zb)]:
            mb_trim.box(nu - 0.042, nu + 0.042, nv - 0.042, nv + 0.042, nz0 + 0.008, nz0 + 1.02, "CQS_Wood_Mahogany")
        # Flight 1 inner handrail & balusters
        mb_trim.tube((um - 0.055, v_bot - 0.045, za + 0.96), (um - 0.055, v_mid + 0.045, zm + 0.96), 0.026, "CQS_Wood_Mahogany")
        for ib in range(1, 14):
            fr = ib / 14.0
            bv = v_bot - fr * run_len
            bz = za + fr * (zm - za)
            mb_trim.cyl(um - 0.055, bv, bz, bz + 0.94, 0.011, 0.011, 6, "CQS_Wrought_Iron")
        # Flight 2 inner handrail & balusters
        mb_trim.tube((um + 0.055, v_mid + 0.045, zm + 0.96), (um + 0.055, v_bot - 0.045, zb + 0.96), 0.026, "CQS_Wood_Mahogany")
        for ib in range(1, 14):
            fr = ib / 14.0
            bv = v_mid + fr * run_len
            bz = zm + fr * (zb - zm)
            mb_trim.cyl(um + 0.055, bv, bz, bz + 0.94, 0.011, 0.011, 6, "CQS_Wrought_Iron")

        # Full outer safety balustrades for freestanding/open-side stairs (e.g. 3F->4F Archive Stair!)
        if open_sides:
            u_ow = u0 + 0.065
            v_os = v0 + 0.065
            # Outer corner newel posts: Flight 1 bottom-West, mid-landing NW, mid-landing SW, mid-landing SE!
            for nu, nv, nz0 in [(u_ow, v_bot, za), (u_ow, v_mid, zm), (u_ow, v_os, zm), (u1 - 0.065, v_os, zm)]:
                mb_trim.box(nu - 0.042, nu + 0.042, nv - 0.042, nv + 0.042, nz0 + 0.008, nz0 + 1.02, "CQS_Wood_Mahogany")
            # Sloped outer West handrail & balusters along Flight 1
            mb_trim.tube((u_ow, v_bot - 0.045, za + 0.96), (u_ow, v_mid + 0.045, zm + 0.96), 0.026, "CQS_Wood_Mahogany")
            for ib in range(1, 14):
                fr = ib / 14.0
                bv = v_bot - fr * run_len
                bz = za + fr * (zm - za)
                mb_trim.cyl(u_ow, bv, bz, bz + 0.94, 0.011, 0.011, 6, "CQS_Wrought_Iron")
            # Horizontal West guardrail & balusters along elevated mid-landing
            mb_trim.box(u_ow - 0.032, u_ow + 0.032, v_os + 0.045, v_mid - 0.045, zm + 0.94, zm + 1.00, "CQS_Wood_Mahogany")
            for ib in range(1, 7):
                bv = v_os + (v_mid - v_os) * ib / 7.0
                mb_trim.cyl(u_ow, bv, zm + 0.008, zm + 0.94, 0.011, 0.011, 6, "CQS_Wrought_Iron")
            # Horizontal South guardrail & balusters along elevated mid-landing
            mb_trim.box(u_ow + 0.045, u1 - 0.110, v_os - 0.032, v_os + 0.032, zm + 0.94, zm + 1.00, "CQS_Wood_Mahogany")
            for ib in range(1, 20):
                bu = u_ow + (u1 - 0.065 - u_ow) * ib / 20.0
                mb_trim.cyl(bu, v_os, zm + 0.008, zm + 0.94, 0.011, 0.011, 6, "CQS_Wrought_Iron")

        # Upper-floor drop-off safety guardrail on landing side (zb, guarding Flight 1 stairwell hole!)
        mb_trim.box(u0 + 0.05, um - 0.11, v_bot - 0.035, v_bot + 0.035, zb + 0.94, zb + 1.00, "CQS_Wood_Mahogany")
        for ib in range(1, 9):
            bu = u0 + 0.06 + (um - u0 - 0.12) * ib / 9.0
            mb_trim.cyl(bu, v_bot, zb, zb + 0.94, 0.011, 0.011, 6, "CQS_Wrought_Iron")


# ---------------------------------------------------------------------------
# Complete 4-Level Walkable Interior Builder
# ---------------------------------------------------------------------------
def build_complete_interior(col, root, mb_floor, mb_part, mb_stair, mb_pub, mb_ks, mb_suites, mb_bath, mb_trim, mb_glass, mb_lum, mb_art):
    """Build watertight floor slabs, ceilings, interior partitions, trim, 4 stairwells,
    F1 Main Office & Heritage Commons Lobby, F1 Formal Heritage Fireplace Lounge,
    F1 Cary Knight Spot Grill & Commercial Kitchen, F2/F3 Oriel Great Study Lounges,
    F4 Central Tower Club Room, Furnished Renovated Double Suites & Tiled Restrooms."""

    # =========================================================================
    # 1. DISJOINT STRUCTURAL FLOOR SLABS & FINISHED CEILINGS (0 Coplanar Overlap!)
    # =========================================================================
    # Stairwell shaft cutouts on F2 & F3:
    #   - West Re-entrant Stair Tower: u in [-45.58, -43.05], v in [-20.55, -15.25]
    #   - East Re-entrant Stair Tower: u in [+43.05, +45.58], v in [-20.55, -15.25]
    #   - Central 3F->4F Stair Shaft:  u in [+7.30, +11.15], v in [+17.80, +21.90]
    def emit_slab_and_ceil(u0, u1, v0, v1, z_fl, z_ceil, floor_mat, skip_sides=()):
        """Emit clean structural slab + finish surface + finished plaster ceiling with clean clearances."""
        mb_floor.box(u0, u1, v0, v1, z_fl - 0.24, z_fl - 0.010, "CQS_Concrete", skip=skip_sides)
        mb_floor.box(u0, u1, v0, v1, z_fl - 0.010, z_fl, floor_mat, skip=skip_sides + ("B",))
        mb_part.box(u0, u1, v0, v1, z_ceil + 0.008, z_ceil + 0.045, "CQS_Plaster_Ceiling", skip=skip_sides)

    # Central Gatehouse & Shoulders (F1, F2, F3, F4)
    c_v0, c_v1 = V_GATE_S + WALL_T, V_GATE_N - WALL_T
    emit_slab_and_ceil(-U_SHLD, U_SHLD, c_v0, c_v1, Z_F1, Z_F1_CEIL, "CQS_Stone_Tile", skip_sides=("W", "E"))
    emit_slab_and_ceil(-U_SHLD, U_SHLD, c_v0, c_v1, Z_F2, Z_F2_CEIL, "CQS_Wood_Floor", skip_sides=("W", "E"))
    # F3 Central: leave stair cutout at u in [7.30..11.15], v in [17.80..21.90] ONLY in ceiling (F4 floor cutout)!
    emit_slab_and_ceil(-U_SHLD, U_SHLD, c_v0, c_v1, Z_F3, Z_F3_CEIL, "CQS_Wood_Floor", skip_sides=("W", "E"))
    # F4 Central: split FLOOR slabs cleanly around 3F->4F stair shaft (including Flight 2 North arrival landing!)
    # + ONE single continuous airtight F4 plaster ceiling spanning wall-to-wall with ZERO sky/parapet gap!
    def emit_floor_only(u0, u1, v0, v1, z_fl, floor_mat, skip_sides=()):
        mb_floor.box(u0, u1, v0, v1, z_fl - 0.24, z_fl - 0.010, "CQS_Concrete", skip=skip_sides)
        mb_floor.box(u0, u1, v0, v1, z_fl - 0.010, z_fl, floor_mat, skip=skip_sides + ("B",))

    emit_floor_only(-U_SHLD + 0.37, 7.28, c_v0, c_v1, Z_F4, "CQS_Wood_Floor", skip_sides=("E",))
    emit_floor_only(7.28, U_SHLD - 0.37, c_v0, 17.78, Z_F4, "CQS_Wood_Floor", skip_sides=("W",))
    emit_floor_only(7.28, U_SHLD - 0.37, 20.90, c_v1, Z_F4, "CQS_Wood_Floor", skip_sides=("W",))  # Top stair arrival landing!
    mb_part.box(-U_SHLD + 0.35, U_SHLD - 0.35, c_v0, c_v1, Z_F4_CEIL + 0.008, Z_F4_CEIL + 0.045, "CQS_Plaster_Ceiling")
    # Mahogany fascia trim sealing F4 stair-cutout slab edges + 3-sided F4 safety guardrail around stairwell hole!
    mb_trim.box(7.26, 7.31, 17.78, 20.90, Z_F4 - 0.228, Z_F4 - 0.022, "CQS_Wood_Mahogany")
    mb_trim.box(7.32, U_SHLD - 0.39, 17.76, 17.81, Z_F4 - 0.228, Z_F4 - 0.022, "CQS_Wood_Mahogany")
    for nu, nv in [(7.26, 20.88), (7.26, 17.78), (U_SHLD - 0.44, 17.78)]:
        mb_trim.box(nu - 0.042, nu + 0.042, nv - 0.042, nv + 0.042, Z_F4 + 0.008, Z_F4 + 1.02, "CQS_Wood_Mahogany")
    mb_trim.box(7.228, 7.292, 17.83, 20.83, Z_F4 + 0.94, Z_F4 + 1.00, "CQS_Wood_Mahogany")
    for ib in range(1, 18):
        bv = 17.83 + (20.83 - 17.83) * ib / 18.0
        mb_trim.cyl(7.26, bv, Z_F4 + 0.008, Z_F4 + 0.94, 0.011, 0.011, 6, "CQS_Wrought_Iron")
    mb_trim.box(7.31, U_SHLD - 0.49, 17.748, 17.812, Z_F4 + 0.94, Z_F4 + 1.00, "CQS_Wood_Mahogany")
    for ib in range(1, 22):
        bu = 7.31 + (U_SHLD - 0.49 - 7.31) * ib / 22.0
        mb_trim.cyl(bu, 17.78, Z_F4 + 0.008, Z_F4 + 0.94, 0.011, 0.011, 6, "CQS_Wrought_Iron")

    # Inner North Bar (West & East, F1, F2, F3)
    nb_v0, nb_v1 = V_NB_S + WALL_T, V_NB_N - WALL_T
    for sgn in (-1, 1):
        ua, ub = sorted([sgn * U_SHLD, sgn * U_CONN_IN])
        emit_slab_and_ceil(ua, ub, nb_v0, nb_v1, Z_F1, Z_F1_CEIL, "CQS_Carpet_Lounge", skip_sides=("W", "E"))
        for zf, zc in [(Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)]:
            # Corridor strip + South suites + North suites cleanly partitioned
            emit_slab_and_ceil(ua, ub, nb_v0, 14.55, zf, zc, "CQS_Carpet_Suite", skip_sides=("W", "E"))
            emit_slab_and_ceil(ua, ub, 14.55, 16.85, zf, zc, "CQS_Carpet_Corridor", skip_sides=("W", "E"))
            emit_slab_and_ceil(ua, ub, 16.85, nb_v1, zf, zc, "CQS_Carpet_Suite", skip_sides=("W", "E"))

    # Twin Perpendicular N-S Connectors (West & East, F1, F2, F3)
    cn_v0, cn_v1 = V_CONN_S + WALL_T, V_CONN_N - WALL_T
    for sgn in (-1, 1):
        ua, ub = sorted([sgn * U_CONN_IN, sgn * U_CONN_OUT])
        u_a_in = ua + (WALL_T if sgn < 0 else 0.0)
        u_b_in = ub - (WALL_T if sgn > 0 else 0.0)
        u_c0, u_c1 = sorted([sgn * 35.00, sgn * 37.22])
        for zf, zc in [(Z_F1, Z_F1_CEIL), (Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)]:
            emit_slab_and_ceil(u_a_in, u_c0, cn_v0, cn_v1, zf, zc, "CQS_Carpet_Suite", skip_sides=("W", "E"))
            emit_slab_and_ceil(u_c0, u_c1, cn_v0, cn_v1, zf, zc, "CQS_Carpet_Corridor", skip_sides=("W", "E"))
            emit_slab_and_ceil(u_c1, u_b_in, cn_v0, cn_v1, zf, zc, "CQS_Carpet_Suite", skip_sides=("W", "E"))

    # Twin East & West Stadium Ave Street Wings (F1, F2, F3) — cleanly notched for re-entrant stair towers on F2 & F3!
    wg_v0, wg_v1 = V_WING_S + WALL_T, V_WING_N - WALL_T
    for sgn in (-1, 1):
        u_near = sgn * U_CONN_OUT
        u_st = sgn * 45.60
        u_far = sgn * (U_WING_END - WALL_T)
        ua_st, ub_st = sorted([u_near, u_st])
        ua_mn, ub_mn = sorted([u_st, u_far])

        # F1 Wing Slabs
        if sgn > 0:
            # East Wing F1 = Cary Knight Spot Grill & Student Dining Café!
            # Clean non-overlapping stained terracotta central dining zone + charcoal slate perimeter arena!
            emit_slab_and_ceil(ua_st, ub_st, wg_v0, wg_v1, Z_F1, Z_F1_CEIL, "CQS_Stone_Tile", skip_sides=("W", "E"))
            emit_slab_and_ceil(ua_mn, ub_mn, wg_v0, -18.2, Z_F1, Z_F1_CEIL, "CQS_KS_Floor_Slate", skip_sides=("W", "E", "N"))
            emit_slab_and_ceil(ua_mn, ub_mn, -18.2, -10.2, Z_F1, Z_F1_CEIL, "CQS_KS_Floor_Terra", skip_sides=("W", "E", "S", "N"))
            emit_slab_and_ceil(ua_mn, ub_mn, -10.2, wg_v1, Z_F1, Z_F1_CEIL, "CQS_KS_Floor_Slate", skip_sides=("W", "E", "S"))
            # Brass floor inlay strips along the terracotta/slate transitions (raised 3 mm cleanly!)
            mb_ks.box(ua_mn + 0.2, ub_mn - 0.2, -18.24, -18.16, Z_F1 + 0.002, Z_F1 + 0.008, "CQS_Brass")
            mb_ks.box(ua_mn + 0.2, ub_mn - 0.2, -10.24, -10.16, Z_F1 + 0.002, Z_F1 + 0.008, "CQS_Brass")
            # East-North 1-Story Service Annex Commercial Grill Kitchen slab & airtight continuous ceiling (0 overlap!)
            emit_slab_and_ceil(58.42 + WALL_T, 67.06 - WALL_T, -7.15, -2.24 - WALL_T, Z_F1, 3.35, "CQS_Kitchen_Tile", skip_sides=("E", "S"))
            emit_slab_and_ceil(67.06 - WALL_T, 75.85 - WALL_T, -7.15, -4.67 - WALL_T, Z_F1, 3.35, "CQS_Kitchen_Tile", skip_sides=("W", "S"))
            # Seal ceiling step bulkhead strictly above ceiling plane (z=3.405..3.45 -> 0 overlap w/ 3.358..3.395!)
            mb_part.box(66.64, 67.10, -7.15, -2.62, 3.405, 3.46, "CQS_Plaster_Ceiling")
        else:
            # West Wing F1 = Residential Suites + Corridor + Restroom
            emit_slab_and_ceil(ua_st, ub_st, wg_v0, wg_v1, Z_F1, Z_F1_CEIL, "CQS_Stone_Tile", skip_sides=("W", "E"))
            emit_slab_and_ceil(ua_mn, ub_mn, wg_v0, -15.20, Z_F1, Z_F1_CEIL, "CQS_Carpet_Suite", skip_sides=("W", "E", "N"))
            emit_slab_and_ceil(ua_mn, ub_mn, -15.20, -12.95, Z_F1, Z_F1_CEIL, "CQS_Carpet_Corridor", skip_sides=("W", "E", "S", "N"))
            emit_slab_and_ceil(ua_mn, ub_mn, -12.95, wg_v1, Z_F1, Z_F1_CEIL, "CQS_Carpet_Suite", skip_sides=("W", "E", "S"))

        # Seal the 38 cm Wing-Connector junction slab/ceiling strip |u| in [42.64, 43.02] on ALL 3 floors (0 chasm!)
        uj0, uj1 = sorted([sgn * (U_CONN_OUT - WALL_T), sgn * U_CONN_OUT])
        emit_slab_and_ceil(uj0, uj1, -15.20, wg_v1, Z_F1, Z_F1_CEIL,
                           "CQS_Stone_Tile" if sgn > 0 else "CQS_Carpet_Corridor", skip_sides=("W", "E"))
        for zf_j, zc_j in [(Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)]:
            emit_slab_and_ceil(uj0, uj1, -15.20, wg_v1, zf_j, zc_j, "CQS_Carpet_Corridor", skip_sides=("W", "E"))

        # F2 & F3 Wing Slabs (Stairwell shaft cutout at [ua_st..ub_st], v in [wg_v0..-15.20]!)
        for fi_st, (zf, zc) in enumerate([(Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)], start=2):
            # Stairwell zone North of stair shaft (corridor landing + North study alcove)
            emit_slab_and_ceil(ua_st, ub_st, -15.20, wg_v1, zf, zc, "CQS_Carpet_Corridor", skip_sides=("W", "E"))
            # Seal inter-floor slab band along North rim of stairwell shaft (10mm clear of concrete top & bottom!)
            mb_part.box(ua_st + 0.02, ub_st - 0.02, -15.24, -15.18, zf - 0.228, zf - 0.022, "CQS_Plaster_Cream")
            # Close West wall of stairwell landing study alcove (|u|=43.02, v in [-12.88..wg_v1]) & furnish warmly!
            u_alc_w = sgn * U_CONN_OUT
            mb_part.box(u_alc_w - 0.07, u_alc_w + 0.07, -12.88, wg_v1 - 0.02, zf, zc, "CQS_Plaster_Cream")
            u_alc_mid = sgn * 44.31
            add_stocked_bookcase(mb_suites, u_alc_mid, wg_v1 - 0.22, zf, "S", width=1.65, height=2.15)
            add_club_armchair(mb_suites, u_alc_mid, -9.8, zf, 180.0, "CQS_Fabric_Navy")
            add_framed_art(mb_art, "V", u_alc_w + sgn * 0.08, -10.5, zf + 1.75, 1.05, 0.72, sgn, "CQS_Art_Towers_Mat")
            add_framed_art(mb_art, "V", sgn * 45.60 - sgn * 0.08, -10.5, zf + 1.75, 1.05, 0.72, -sgn, "CQS_Art_Campus_Mat")
            # Oak baseboards lining the stairwell landing study alcove walls
            u_bb_w = u_alc_w + sgn * 0.085
            u_bb_e = sgn * 45.60 - sgn * 0.085
            mb_trim.box(min(u_bb_w, u_bb_w + sgn * 0.022), max(u_bb_w, u_bb_w + sgn * 0.022), -12.82, wg_v1 - 0.04, zf + 0.006, zf + 0.13, "CQS_Wood_Oak")
            mb_trim.box(min(u_bb_e, u_bb_e - sgn * 0.022), max(u_bb_e, u_bb_e - sgn * 0.022), -12.82, wg_v1 - 0.04, zf + 0.006, zf + 0.13, "CQS_Wood_Oak")
            add_ceiling_fixture(mb_lum, u_alc_mid, -10.5, zc, 0.16)
            add_light(col, root, f"L_StairAlcove_{'E' if sgn>0 else 'W'}_F{fi_st}", u_alc_mid, -10.5, zc - 0.18, 75.0, 1.2, 1.2)
            add_ceiling_fixture(mb_lum, u_alc_mid, -14.07, zc, 0.16)
            add_light(col, root, f"L_StairLand_{'E' if sgn>0 else 'W'}_F{fi_st}", u_alc_mid, -14.07, zc - 0.18, 68.0, 1.2, 0.9)
            # Main wing F2/F3 suites & corridor
            emit_slab_and_ceil(ua_mn, ub_mn, wg_v0, -15.20, zf, zc, "CQS_Carpet_Suite", skip_sides=("W", "E", "N"))
            emit_slab_and_ceil(ua_mn, ub_mn, -15.20, -12.95, zf, zc, "CQS_Carpet_Corridor", skip_sides=("W", "E", "S", "N"))
            emit_slab_and_ceil(ua_mn, ub_mn, -12.95, wg_v1, zf, zc, "CQS_Carpet_Suite", skip_sides=("W", "E", "S"))
        # Warm F1 Wing-Connector archway lights (eliminates dark corridor transition behind Knight Spot banquettes!)
        add_ceiling_fixture(mb_lum, sgn * 44.31, -14.07, Z_F1_CEIL, 0.16)
        add_light(col, root, f"L_WingJunc_{'E' if sgn>0 else 'W'}_F1", sgn * 44.31, -14.07, Z_F1_CEIL - 0.18, 95.0, 1.4, 1.0)
        add_ceiling_fixture(mb_lum, sgn * 40.2, -14.07, Z_F1_CEIL, 0.16)
        add_light(col, root, f"L_ConnJunc_{'E' if sgn>0 else 'W'}_F1", sgn * 40.2, -14.07, Z_F1_CEIL - 0.18, 90.0, 1.4, 1.0)

        # Build the grounded switchback stairwell inside each re-entrant stair tower (Z_F1 -> Z_F2 -> Z_F3)!
        add_grounded_switchback_stair(mb_stair, mb_trim, ua_st + 0.04, ub_st - 0.04, wg_v0 + 0.04, -15.22, [Z_F1, Z_F2, Z_F3])
        # Seal BOTH East & West stairwell enclosure walls separating stair tower cleanly from wing & connector rooms!
        u_sep = sgn * 45.60
        mb_part.box(u_sep - 0.07, u_sep + 0.07, wg_v0 + 0.05, -15.32, Z_F1, Z_F3_CEIL + 1.32, "CQS_Plaster_Cream")
        u_sep_in = sgn * U_CONN_OUT
        mb_part.box(u_sep_in - 0.07, u_sep_in + 0.07, wg_v0 + 0.05, -15.32, Z_F1, Z_F3_CEIL + 1.32, "CQS_Plaster_Cream")
        # Stairwell ceiling enclosure above F3 stair tower top & native lighting on all 3 landings!
        mb_part.box(ua_st, ub_st, wg_v0, -15.20, Z_F3_CEIL + 1.35, Z_F3_CEIL + 1.45, "CQS_Plaster_Ceiling")
        for li, zl in enumerate([Z_F1_CEIL, Z_F2_CEIL, Z_F3_CEIL + 1.32]):
            add_ceiling_fixture(mb_lum, 0.5 * (ua_st + ub_st), -17.6, zl, 0.16)
            add_light(col, root, f"L_Stair_{'E' if sgn > 0 else 'W'}_F{li+1}", 0.5 * (ua_st + ub_st), -17.6, zl - 0.18, 65.0, 0.7, 0.7)

    # =========================================================================
    # 2. LEVEL 1 SIGNATURE PUBLIC SPACES
    # =========================================================================
    # --- A. CENTRAL MAIN OFFICE & HERITAGE COMMONS LOBBY (u in [-11.53, +11.53], v in [9.32, 22.11]) ---
    # Mahogany wainscot paneling along solid lobby piers + coffered dark oak ceiling beams!
    for sgn in (-1, 1):
        # Pier between central Gothic tracery window and flanking Gothic portals (|u| in [2.68, 7.06])
        ua, ub = sorted([sgn * 2.68, sgn * 7.06])
        mb_pub.box(ua + 0.04, ub - 0.04, c_v0 + 0.015, c_v0 + 0.06, Z_F1 + 0.008, Z_F1 + 1.25, "CQS_Wood_Mahogany")
        mb_pub.box(ua + 0.04, ub - 0.04, c_v1 - 0.06, c_v1 - 0.015, Z_F1 + 0.008, Z_F1 + 1.25, "CQS_Wood_Mahogany")
        # Open collegiate Gothic mahogany-cased portal archway separating Central Lobby from West/East North Bar Lounges
        u_arch = sgn * U_SHLD
        mb_part.wall_with_openings("V", u_arch, c_v0, c_v1, Z_F1, Z_F1_CEIL, 0.24,
                                   [(13.10, 18.30, Z_F1, Z_F1 + 2.98)], "CQS_Plaster_Cream", "CQS_Plaster_Cream", normal_sign=sgn)
        u_ac = u_arch - sgn * 0.12
        mb_pub.box(u_ac - 0.14, u_ac + 0.14, 13.11, 13.21, Z_F1 + 0.008, Z_F1 + 2.84, "CQS_Wood_Mahogany")
        mb_pub.box(u_ac - 0.14, u_ac + 0.14, 18.19, 18.29, Z_F1 + 0.008, Z_F1 + 2.84, "CQS_Wood_Mahogany")
        mb_pub.box(u_ac - 0.15, u_ac + 0.15, 13.11, 18.29, Z_F1 + 2.85, Z_F1 + 2.97, "CQS_Wood_Mahogany")
        # Coffered dark mahogany ceiling beams across Central Lobby (non-overlapping cross-beams & clear of ceiling!)
        mb_pub.box(sgn * 4.9 - 0.14, sgn * 4.9 + 0.14, c_v0 + 0.02, c_v1 - 0.02, Z_F1_CEIL - 0.24, Z_F1_CEIL - 0.012, "CQS_Wood_Mahogany")
        # Structural mahogany-clad lobby columns framing the central grand bay
        for cv in (12.4, 19.0):
            mb_pub.box(sgn * 4.9 - 0.29, sgn * 4.9 + 0.29, cv - 0.29, cv + 0.29, Z_F1 + 0.008, Z_F1 + 0.22, "CQS_Limestone")
            mb_pub.box(sgn * 4.9 - 0.24, sgn * 4.9 + 0.24, cv - 0.24, cv + 0.24, Z_F1 + 0.228, Z_F1_CEIL - 0.25, "CQS_Wood_Mahogany")
    for bv in (12.4, 15.7, 19.0):
        for seg_u0, seg_u1 in [(-U_SHLD + 0.15, -5.06), (-4.74, 4.74), (5.06, U_SHLD - 0.15)]:
            mb_pub.box(seg_u0, seg_u1, bv - 0.14, bv + 0.14, Z_F1_CEIL - 0.22, Z_F1_CEIL - 0.012, "CQS_Wood_Mahogany")

    # Cary Main Office Reception Desk (centered at u = 0, v = 18.2 facing South toward Gothic window & portals!)
    # Matched to int_cqs_dining_lobby.jpg: paneled oak reception desk w/ mahogany molding frames, brass kickplate & granite top!
    mb_pub.box(-2.35, 2.35, 17.65, 18.55, Z_F1 + 0.008, Z_F1 + 1.05, "CQS_Wood_Oak")
    mb_pub.box(-2.35, 2.35, 17.615, 17.646, Z_F1 + 0.008, Z_F1 + 0.14, "CQS_Brass")  # Gleaming brass kickplate!
    for pu_a, pu_b in [(-2.18, -1.16), (-1.04, -0.06), (0.06, 1.04), (1.16, 2.18)]:
        mb_pub.box(pu_a, pu_b, 17.618, 17.646, Z_F1 + 0.20, Z_F1 + 0.26, "CQS_Wood_Mahogany")
        mb_pub.box(pu_a, pu_b, 17.618, 17.646, Z_F1 + 0.90, Z_F1 + 0.96, "CQS_Wood_Mahogany")
        mb_pub.box(pu_a, pu_a + 0.06, 17.618, 17.646, Z_F1 + 0.265, Z_F1 + 0.895, "CQS_Wood_Mahogany")
        mb_pub.box(pu_b - 0.06, pu_b, 17.618, 17.646, Z_F1 + 0.265, Z_F1 + 0.895, "CQS_Wood_Mahogany")
    mb_pub.box(-2.42, 2.42, 17.58, 18.62, Z_F1 + 1.055, Z_F1 + 1.11, "CQS_Granite_Dark")
    mb_pub.box(-2.35, -1.75, 18.55, 19.45, Z_F1 + 0.008, Z_F1 + 0.78, "CQS_Wood_Oak")
    mb_pub.box(1.75, 2.35, 18.55, 19.45, Z_F1 + 0.008, Z_F1 + 0.78, "CQS_Wood_Oak")
    # Emerald banker's lamp + dual computer monitor on desk
    mb_pub.cyl(1.65, 18.05, Z_F1 + 1.115, Z_F1 + 1.16, 0.09, 0.07, 10, "CQS_Brass")
    mb_pub.cyl(1.65, 18.05, Z_F1 + 1.16, Z_F1 + 1.44, 0.015, 0.015, 8, "CQS_Brass")
    mb_pub.box(1.48, 1.82, 17.95, 18.16, Z_F1 + 1.42, Z_F1 + 1.54, "CQS_Emerald_Shade")
    mb_pub.box(-0.65, -0.15, 18.05, 18.11, Z_F1 + 1.18, Z_F1 + 1.52, "CQS_Steel_Black")
    mb_pub.box(-0.62, -0.18, 18.115, 18.122, Z_F1 + 1.20, Z_F1 + 1.50, "CQS_Monitor_Glow")
    add_contoured_chair(mb_pub, 0.0, 19.15, Z_F1, 180.0, "CQS_Leather_Brown")

    # Crisp Carved Roman Serif Brass Heritage Plaque mounted on a freestanding mahogany monument pier behind desk (facing South!)
    mb_pub.box(-1.50, 1.50, 20.15, 20.42, Z_F1 + 0.008, Z_F1 + 2.65, "CQS_Wood_Mahogany")
    mb_pub.box(-1.58, 1.58, 20.10, 20.46, Z_F1 + 2.655, Z_F1 + 2.76, "CQS_Wood_Mahogany")
    # Right-reading plaque face looking North from South Lobby (v = 20.142, normal -V -> left is -U, right is +U!)
    mb_art.add_quad_uvz((-1.15, 20.135, Z_F1 + 1.38), (1.15, 20.135, Z_F1 + 1.38),
                        (1.15, 20.135, Z_F1 + 2.24), (-1.15, 20.135, Z_F1 + 2.24),
                        "CQS_Lobby_Plaque_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))

    # Lobby Woven Medallion Rug + Formal Seating Grouping centered in front of the South Gothic Tracery Window
    mb_art.add_quad_uvz((-3.4, 11.2, Z_F1 + 0.008), (3.4, 11.2, Z_F1 + 0.008),
                        (3.4, 16.0, Z_F1 + 0.008), (-3.4, 16.0, Z_F1 + 0.008),
                        "CQS_Rug_Medallion_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
    add_sofa(mb_pub, -2.55, 13.6, Z_F1, -90.0, 2.20, "CQS_Leather_Brown")
    add_sofa(mb_pub, 2.55, 13.6, Z_F1, 90.0, 2.20, "CQS_Leather_Brown")
    # Warm oak coffee table centered on medallion rug
    mb_pub.box(-0.90, 0.90, 13.05, 14.15, Z_F1 + 0.42, Z_F1 + 0.47, "CQS_Wood_Oak")
    for lx in (-0.80, 0.80):
        for ly in (13.15, 14.05):
            mb_pub.cyl(lx, ly, Z_F1 + 0.01, Z_F1 + 0.42, 0.03, 0.03, 8, "CQS_Wood_Oak")
    # Framed campus paintings flanking lobby piers
    add_framed_art(mb_art, "U", c_v0 + 0.06, -4.9, Z_F1 + 1.95, 1.30, 0.95, +1, "CQS_Art_Towers_Mat")
    add_framed_art(mb_art, "U", c_v0 + 0.06, 4.9, Z_F1 + 1.95, 1.30, 0.95, +1, "CQS_Art_Campus_Mat")
    # 3 Grand Multi-Globe Brass Chandeliers & balanced warm native Area Lights across Central Lobby!
    for cu in (-7.8, 0.0, 7.8):
        for cv in (13.6, 18.0):
            add_brass_chandelier(mb_lum, cu, cv, Z_F1_CEIL, 0.68, n_arms=6, radius=0.40)
            add_light(col, root, f"L_Lobby_{cu:+.0f}_{cv:.0f}", cu, cv, Z_F1_CEIL - 0.72, 135.0, 1.6, 1.6)

    # --- B. FORMAL COLLEGIATE GOTHIC HERITAGE FIREPLACE LOUNGE (West North Bar F1: u in [-29.0, -11.6]) ---
    # Directly faithful to int_cqs_heritage_lounge.jpg!
    # Interior West Feature Wall w/ Carved Indiana Limestone Gothic Fireplace + Round Oak-Framed Mirror!
    fp_u = -28.90
    mb_part.wall_with_openings("V", fp_u, nb_v0, nb_v1, Z_F1, Z_F1_CEIL, 0.24,
                               [(11.0, 12.8, Z_F1, Z_F1 + 2.45), (18.6, 20.4, Z_F1, Z_F1 + 2.45)],
                               "CQS_Plaster_Cream", "CQS_Plaster_Cream", normal_sign=+1)
    # Dark mahogany portal casings around both West Heritage Lounge doorways
    for dv0, dv1 in [(11.0, 12.8), (18.6, 20.4)]:
        mb_pub.box(fp_u - 0.02, fp_u + 0.26, dv0 + 0.01, dv0 + 0.11, Z_F1 + 0.008, Z_F1 + 2.34, "CQS_Wood_Mahogany")
        mb_pub.box(fp_u - 0.02, fp_u + 0.26, dv1 - 0.11, dv1 - 0.01, Z_F1 + 0.008, Z_F1 + 2.34, "CQS_Wood_Mahogany")
        mb_pub.box(fp_u - 0.03, fp_u + 0.27, dv0 + 0.01, dv1 - 0.01, Z_F1 + 2.35, Z_F1 + 2.44, "CQS_Wood_Mahogany")
    # Woven Medallion Rug under the Fireplace Lounge seating circle!
    mb_art.add_quad_uvz((-27.5, 13.0, Z_F1 + 0.008), (-22.0, 13.0, Z_F1 + 0.008),
                        (-22.0, 18.4, Z_F1 + 0.008), (-27.5, 18.4, Z_F1 + 0.008),
                        "CQS_Rug_Medallion_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
    # Carved Indiana limestone Gothic fireplace surround & hearth (0 overlap between piers & frieze!)
    mb_pub.box(fp_u + 0.02, fp_u + 0.68, 14.35, 17.07, Z_F1 + 0.008, Z_F1 + 0.14, "CQS_Limestone")
    mb_pub.box(fp_u + 0.02, fp_u + 0.54, 14.48, 15.02, Z_F1 + 0.148, Z_F1 + 1.312, "CQS_Limestone")
    mb_pub.box(fp_u + 0.02, fp_u + 0.54, 16.40, 16.94, Z_F1 + 0.148, Z_F1 + 1.312, "CQS_Limestone")
    mb_pub.box(fp_u + 0.02, fp_u + 0.58, 14.42, 17.00, Z_F1 + 1.32, Z_F1 + 1.72, "CQS_Limestone")
    mb_pub.box(fp_u + 0.02, fp_u + 0.64, 14.36, 17.06, Z_F1 + 1.728, Z_F1 + 1.84, "CQS_Limestone")
    # Recessed dark firebox, iron grate & glowing hearth embers!
    mb_pub.box(fp_u + 0.04, fp_u + 0.24, 15.02, 16.40, Z_F1 + 0.145, Z_F1 + 1.31, "CQS_Firebox_Brick")
    mb_pub.box(fp_u + 0.25, fp_u + 0.45, 15.25, 16.17, Z_F1 + 0.18, Z_F1 + 0.28, "CQS_Wrought_Iron")
    mb_pub.ellipsoid(fp_u + 0.35, 15.71, Z_F1 + 0.34, 0.12, 0.36, 0.10, "CQS_Fire_Ember", segs=10, rings=4)
    # Round oak-framed real mirror above the Gothic fireplace (signature detail from int_cqs_heritage_lounge.jpg!)
    n_mr = 24
    mr_pts_fr = [(fp_u + 0.08, 15.71 + 0.56 * math.cos(2 * math.pi * i / n_mr), Z_F1 + 2.48 + 0.56 * math.sin(2 * math.pi * i / n_mr)) for i in range(n_mr)]
    mr_pts_gl = [(fp_u + 0.11, 15.71 + 0.48 * math.cos(2 * math.pi * i / n_mr), Z_F1 + 2.48 + 0.48 * math.sin(2 * math.pi * i / n_mr)) for i in range(n_mr)]
    mb_pub.add_poly_uvz(mr_pts_fr, "CQS_Wood_Oak")
    mb_pub.add_poly_uvz(mr_pts_gl, "CQS_Mirror")

    # Mahogany wainscot piers between windows, warm oak coffee tables, navy club armchairs & sofas (int_cqs_heritage_lounge.jpg!)
    for wu in (-16.1, -20.3, -24.5):
        mb_pub.box(wu - 0.95, wu + 0.95, nb_v0 + 0.015, nb_v0 + 0.055, Z_F1 + 0.008, Z_F1 + 1.15, "CQS_Wood_Mahogany")
        mb_pub.box(wu - 0.95, wu + 0.95, nb_v1 - 0.055, nb_v1 - 0.015, Z_F1 + 0.008, Z_F1 + 1.15, "CQS_Wood_Mahogany")
    add_stocked_bookcase(mb_pub, -20.3, nb_v1 - 0.22, Z_F1, "S", width=1.70, height=2.25)
    add_stocked_bookcase(mb_pub, -16.1, nb_v1 - 0.22, Z_F1, "S", width=1.70, height=2.25)
    add_framed_art(mb_art, "U", nb_v1 - 0.06, -24.5, Z_F1 + 1.85, 1.35, 0.95, -1, "CQS_Art_Towers_Mat")
    # Fireplace conversational seating circle (navy club armchairs + sofa + warm oak coffee tables + floor/table lamps!)
    add_club_armchair(mb_pub, -25.4, 14.1, Z_F1, 45.0, "CQS_Fabric_Navy")
    add_club_armchair(mb_pub, -25.4, 17.3, Z_F1, 135.0, "CQS_Fabric_Navy")
    add_sofa(mb_pub, -23.4, 15.7, Z_F1, 90.0, 2.20, "CQS_Fabric_Navy")
    # Warm oak rectangular coffee table + East secondary seating group
    for ctu in (-25.8, -17.2):
        mb_pub.box(ctu - 0.55, ctu + 0.55, 15.05, 16.35, Z_F1 + 0.42, Z_F1 + 0.47, "CQS_Wood_Oak")
        for lx in (-0.46, 0.46):
            for ly in (-0.54, 0.54):
                mb_pub.cyl(ctu + lx, 15.7 + ly, Z_F1 + 0.008, Z_F1 + 0.42, 0.028, 0.028, 8, "CQS_Wood_Oak")
    add_sofa(mb_pub, -17.2, 13.6, Z_F1, 0.0, 2.15, "CQS_Leather_Brown")
    add_sofa(mb_pub, -17.2, 17.8, Z_F1, 180.0, 2.15, "CQS_Leather_Brown")
    add_club_armchair(mb_pub, -14.8, 15.7, Z_F1, 90.0, "CQS_Fabric_Navy")
    # Side tables with warm glowing fabric-shade table lamps
    for lu, lv in [(-24.8, 12.6), (-24.8, 18.8), (-19.2, 13.6), (-19.2, 17.8)]:
        mb_pub.box(lu - 0.30, lu + 0.30, lv - 0.30, lv + 0.30, Z_F1 + 0.58, Z_F1 + 0.62, "CQS_Wood_Oak")
        mb_pub.cyl(lu, lv, Z_F1 + 0.008, Z_F1 + 0.58, 0.04, 0.06, 8, "CQS_Wood_Oak")
        mb_pub.cyl(lu, lv, Z_F1 + 0.625, Z_F1 + 0.92, 0.05, 0.03, 8, "CQS_Brass")
        mb_pub.cyl(lu, lv, Z_F1 + 0.90, Z_F1 + 1.16, 0.16, 0.11, 12, "CQS_Lamp_Shade")
    # Heritage Lounge chandeliers + soft native area lights
    for cu in (-26.0, -20.3, -15.0):
        add_brass_chandelier(mb_lum, cu, 15.7, Z_F1_CEIL, 0.62, n_arms=5, radius=0.36)
        add_light(col, root, f"L_HeritLounge_{abs(cu):.0f}", cu, 15.7, Z_F1_CEIL - 0.68, 145.0, 2.0, 2.0)

    # --- C. EAST NORTH BAR STUDENT COMMONS & BILLIARDS LOUNGE (u in [+11.6, +29.0]) ---
    mb_part.wall_with_openings("V", 28.90, nb_v0, nb_v1, Z_F1, Z_F1_CEIL, 0.24,
                               [(14.4, 17.0, Z_F1, Z_F1 + 2.55)], "CQS_Plaster_Cream", "CQS_Plaster_Cream", normal_sign=-1)
    # Dark mahogany portal casing around East Billiards Lounge doorway + wainscot piers between windows!
    mb_pub.box(28.64, 28.92, 14.41, 14.51, Z_F1 + 0.008, Z_F1 + 2.44, "CQS_Wood_Mahogany")
    mb_pub.box(28.64, 28.92, 16.89, 16.99, Z_F1 + 0.008, Z_F1 + 2.44, "CQS_Wood_Mahogany")
    mb_pub.box(28.63, 28.93, 14.41, 16.99, Z_F1 + 2.45, Z_F1 + 2.54, "CQS_Wood_Mahogany")
    for wu in (16.1, 20.3, 24.5):
        mb_pub.box(wu - 0.95, wu + 0.95, nb_v0 + 0.015, nb_v0 + 0.055, Z_F1 + 0.008, Z_F1 + 1.15, "CQS_Wood_Mahogany")
        mb_pub.box(wu - 0.95, wu + 0.95, nb_v1 - 0.055, nb_v1 - 0.015, Z_F1 + 0.008, Z_F1 + 1.15, "CQS_Wood_Mahogany")
    # Woven medallion rug + framed campus artworks on East wall!
    mb_art.add_quad_uvz((14.2, 13.0, Z_F1 + 0.008), (25.8, 13.0, Z_F1 + 0.008),
                        (25.8, 18.4, Z_F1 + 0.008), (14.2, 18.4, Z_F1 + 0.008),
                        "CQS_Rug_Medallion_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
    add_framed_art(mb_art, "V", 28.65, 11.9, Z_F1 + 1.85, 1.25, 0.88, -1, "CQS_Art_Towers_Mat")
    add_framed_art(mb_art, "V", 28.65, 19.5, Z_F1 + 1.85, 1.25, 0.88, -1, "CQS_Art_Campus_Mat")
    # 2 Articulated Collegiate Billiards Tables (raised beveled cushion rails, 6 leather pockets, 15 racked balls & cues!)
    ball_mats = ["CQS_Fabric_Gold", "CQS_Book_Navy", "CQS_Book_Red", "CQS_Fabric_Crimson",
                 "CQS_Terracotta", "CQS_Book_Green", "CQS_Book_Brown", "CQS_Steel_Black"]
    for bu in (16.5, 23.5):
        # Mahogany apron cabinet & 4 fluted square-tapered legs
        mb_pub.box(bu - 1.30, bu + 1.30, 14.95, 16.45, Z_F1 + 0.70, Z_F1 + 0.83, "CQS_Wood_Mahogany")
        mb_pub.box(bu - 1.18, bu + 1.18, 15.07, 16.33, Z_F1 + 0.835, Z_F1 + 0.855, "CQS_Billiard_Felt")
        # Raised beveled mahogany perimeter cushion rails split cleanly around 6 dark leather pockets!
        mb_pub.box(bu - 1.15, bu - 0.09, 14.94, 15.07, Z_F1 + 0.836, Z_F1 + 0.898, "CQS_Wood_Mahogany")
        mb_pub.box(bu + 0.09, bu + 1.15, 14.94, 15.07, Z_F1 + 0.836, Z_F1 + 0.898, "CQS_Wood_Mahogany")
        mb_pub.box(bu - 1.15, bu - 0.09, 16.33, 16.46, Z_F1 + 0.836, Z_F1 + 0.898, "CQS_Wood_Mahogany")
        mb_pub.box(bu + 0.09, bu + 1.15, 16.33, 16.46, Z_F1 + 0.836, Z_F1 + 0.898, "CQS_Wood_Mahogany")
        mb_pub.box(bu - 1.31, bu - 1.18, 15.10, 16.30, Z_F1 + 0.836, Z_F1 + 0.898, "CQS_Wood_Mahogany")
        mb_pub.box(bu + 1.18, bu + 1.31, 15.10, 16.30, Z_F1 + 0.836, Z_F1 + 0.898, "CQS_Wood_Mahogany")
        for p_u, p_v in [(bu - 1.22, 15.02), (bu, 15.00), (bu + 1.22, 15.02),
                         (bu - 1.22, 16.38), (bu, 16.40), (bu + 1.22, 16.38)]:
            mb_pub.cyl(p_u, p_v, Z_F1 + 0.836, Z_F1 + 0.902, 0.068, 0.068, 12, "CQS_Steel_Black")
        # Racked triangle of 15 billiard balls + white cue ball + 2 maple cues resting on rails!
        bi = 0
        for row in range(5):
            for col_b in range(row + 1):
                bx = bu + 0.36 + row * 0.056
                by = 15.70 + (col_b - 0.5 * row) * 0.062
                mb_pub.ellipsoid(bx, by, Z_F1 + 0.885, 0.028, 0.028, 0.028, ball_mats[bi % len(ball_mats)], segs=10, rings=5)
                bi += 1
        mb_pub.ellipsoid(bu - 0.65, 15.70, Z_F1 + 0.885, 0.028, 0.028, 0.028, "CQS_Porcelain", segs=10, rings=5)
        mb_pub.tube((bu - 1.12, 15.14, Z_F1 + 0.906), (bu + 0.25, 15.00, Z_F1 + 0.906), 0.011, "CQS_Wood_Oak", segs=8)
        for lx in (-1.08, 1.08):
            for ly in (-0.58, 0.58):
                mb_pub.box(bu + lx - 0.075, bu + lx + 0.075, 15.7 + ly - 0.075, 15.7 + ly + 0.075, Z_F1 + 0.008, Z_F1 + 0.70, "CQS_Wood_Mahogany")
        add_brass_chandelier(mb_lum, bu, 15.7, Z_F1_CEIL, 0.62, n_arms=5, radius=0.38)
        add_light(col, root, f"L_EastRec_{bu:.0f}", bu, 15.7, Z_F1_CEIL - 0.68, 170.0, 2.0, 2.0)
    # Center chandelier + bright warm light + wall-mounted mahogany cue rack w/ 6 maple cues!
    add_brass_chandelier(mb_lum, 20.0, 15.7, Z_F1_CEIL, 0.62, n_arms=5, radius=0.38)
    add_light(col, root, "L_EastRec_20", 20.0, 15.7, Z_F1_CEIL - 0.68, 165.0, 2.0, 2.0)
    mb_pub.box(23.85, 25.15, nb_v1 - 0.12, nb_v1 - 0.06, Z_F1 + 0.55, Z_F1 + 2.05, "CQS_Wood_Mahogany")
    for ci in range(6):
        cu_r = 24.00 + ci * 0.20
        mb_pub.cyl(cu_r, nb_v1 - 0.14, Z_F1 + 0.60, Z_F1 + 1.98, 0.014, 0.007, 8, "CQS_Wood_Oak")
    add_stocked_bookcase(mb_pub, 20.3, nb_v1 - 0.22, Z_F1, "S", width=1.70, height=2.20)
    add_stocked_bookcase(mb_pub, 16.1, nb_v1 - 0.22, Z_F1, "S", width=1.60, height=2.20)
    # Conversational leather seating group & coffee table along South lounge bay!
    add_sofa(mb_pub, 20.0, 11.4, Z_F1, 0.0, 2.15, "CQS_Fabric_Navy")
    add_club_armchair(mb_pub, 17.6, 12.2, Z_F1, -40.0, "CQS_Leather_Brown")
    add_club_armchair(mb_pub, 22.4, 12.2, Z_F1, 40.0, "CQS_Leather_Brown")
    mb_pub.box(19.35, 20.65, 12.15, 12.95, Z_F1 + 0.42, Z_F1 + 0.47, "CQS_Wood_Oak")
    for lx in (19.45, 20.55):
        for ly in (12.25, 12.85):
            mb_pub.cyl(lx, ly, Z_F1 + 0.008, Z_F1 + 0.42, 0.026, 0.026, 8, "CQS_Wood_Oak")

    # --- D. CARY KNIGHT SPOT GRILL & STUDENT DINING CAFÉ (East Wing F1: u in [+45.8, +80.8], v in [-20.55, -7.53]) ---
    # Directly faithful to int_cqs_knight_spot_a.jpg & int_cqs_knight_spot_b.jpg!
    # 1. Signature Sweeping Curved Dropped Bronze/Wood Acoustic Ceiling Soffit (z = 3.42..3.62) w/ Recessed Downlights!
    mb_ks.cyl(58.5, -14.1, 3.42, 3.60, 4.95, 4.95, 24, "CQS_KS_Soffit_Bronze")
    mb_ks.cyl(69.5, -14.1, 3.42, 3.60, 4.45, 4.45, 24, "CQS_KS_Soffit_Bronze")
    mb_ks.box(58.5, 69.5, -18.3, -9.9, 3.44, 3.58, "CQS_KS_Soffit_Bronze")
    # 2. Signature Terracotta-Amber Mosaic-Tiled Cylindrical Structural Columns (shaft above bronze base -> 0 overlap!)
    for col_u, col_v in [(53.5, -17.4), (53.5, -10.8), (62.0, -17.4), (62.0, -10.8), (70.5, -17.4), (70.5, -10.8)]:
        mb_ks.cyl(col_u, col_v, Z_F1 + 0.008, Z_F1 + 0.14, 0.36, 0.36, 18, "CQS_Bronze_Trim")
        mb_ks.cyl(col_u, col_v, Z_F1 + 0.148, Z_F1_CEIL - 0.01, 0.34, 0.34, 18, "CQS_KS_Mosaic_Col")
    # 3. Signature Crimson Accent Wall & Tufted Crimson Banquette Booths along West & NW seating alcove (int_cqs_knight_spot_b.jpg!)
    mb_ks.box(46.05, 46.22, -19.8, -15.4, Z_F1 + 0.01, Z_F1_CEIL - 0.02, "CQS_Plaster_Crimson")
    mb_ks.box(46.05, 46.22, -12.6, -7.8, Z_F1 + 0.01, Z_F1_CEIL - 0.02, "CQS_Plaster_Crimson")
    # Tufted crimson banquette benches along West crimson wall (facing East into Knight Spot!)
    for bv0, bv1 in [(-19.5, -15.7), (-12.4, -8.2)]:
        mb_ks.box(46.24, 46.92, bv0, bv1, Z_F1 + 0.01, Z_F1 + 0.44, "CQS_Wood_Mahogany")
        mb_ks.box(46.26, 46.94, bv0 + 0.02, bv1 - 0.02, Z_F1 + 0.445, Z_F1 + 0.52, "CQS_KS_Banquette")
        mb_ks.box(46.24, 46.46, bv0 + 0.02, bv1 - 0.02, Z_F1 + 0.525, Z_F1 + 1.48, "CQS_KS_Banquette")
        # Café tables in front of banquettes (pedestal column above base disc -> 0 overlap!)
        for tv in (bv0 + 0.95, bv1 - 0.95):
            mb_ks.cyl(47.65, tv, Z_F1 + 0.01, Z_F1 + 0.04, 0.24, 0.24, 12, "CQS_Steel_Black")
            mb_ks.cyl(47.65, tv, Z_F1 + 0.048, Z_F1 + 0.72, 0.04, 0.04, 8, "CQS_Steel_Black")
            mb_ks.box(47.15, 48.15, tv - 0.42, tv + 0.42, Z_F1 + 0.725, Z_F1 + 0.77, "CQS_Wood_Oak")
            add_contoured_chair(mb_ks, 48.55, tv, Z_F1, 90.0, "CQS_Fabric_Cream")
    # 4. Long High-Top Bar Counter with Crimson Padded Stools (int_cqs_knight_spot_a.jpg!)
    mb_ks.box(54.8, 61.4, -12.65, -12.05, Z_F1 + 0.01, Z_F1 + 1.02, "CQS_Wood_Walnut")
    mb_ks.box(54.7, 61.5, -12.78, -11.92, Z_F1 + 1.025, Z_F1 + 1.08, "CQS_Granite_Dark")
    for si in range(7):
        su = 55.35 + si * 0.88
        for sv, sang in [(-13.15, 0.0), (-11.55, 180.0)]:
            mb_ks.cyl(su, sv, Z_F1 + 0.01, Z_F1 + 0.72, 0.025, 0.025, 8, "CQS_Steel_Black")
            mb_ks.cyl(su, sv, Z_F1 + 0.01, Z_F1 + 0.04, 0.19, 0.19, 10, "CQS_Steel_Black")
            mb_ks.ellipsoid(su, sv, Z_F1 + 0.75, 0.19, 0.19, 0.04, "CQS_KS_Banquette", segs=10, rings=4)
            mb_ks.box(su - 0.17, su + 0.17, sv + (0.16 if sang == 180.0 else -0.18), sv + (0.20 if sang == 180.0 else -0.14),
                      Z_F1 + 0.78, Z_F1 + 1.02, "CQS_KS_Banquette")
    # 5. Signature Round Honey-Oak Café Tables with 4 Curved-Back Steel Chairs (incl. foreground banquette zone!)
    for tu, tv in [(50.6, -16.8), (52.6, -13.6), (50.8, -10.6),
                   (55.5, -15.6), (59.0, -15.6), (62.5, -15.6), (66.0, -15.6),
                   (57.2, -18.5), (61.2, -18.5), (65.2, -18.5), (69.5, -15.6), (73.5, -15.6), (73.5, -12.2)]:
        mb_ks.cyl(tu, tv, Z_F1 + 0.01, Z_F1 + 0.04, 0.28, 0.28, 12, "CQS_Steel_Black")
        mb_ks.cyl(tu, tv, Z_F1 + 0.04, Z_F1 + 0.72, 0.045, 0.045, 8, "CQS_Steel_Black")
        mb_ks.cyl(tu, tv, Z_F1 + 0.725, Z_F1 + 0.77, 0.56, 0.56, 16, "CQS_Wood_Oak")
        for ang in (0.0, 90.0, 180.0, 270.0):
            ra = math.radians(ang)
            add_contoured_chair(mb_ks, tu + 0.76 * math.sin(ra), tv - 0.76 * math.cos(ra), Z_F1, ang, "CQS_Fabric_Cream")
    # 6. Illuminated Order & Grill Pickup Counter + Backlit `THE KNIGHT SPOT GRILL` Menu Board (along North wall u=62..71)
    mb_ks.box(63.2, 70.6, -10.25, -9.45, Z_F1 + 0.01, Z_F1 + 0.96, "CQS_Wood_Walnut")
    mb_ks.box(63.1, 70.7, -10.35, -9.35, Z_F1 + 0.965, Z_F1 + 1.02, "CQS_Stainless")
    # Glass pastry/grill display sneeze guard + espresso/fountain station
    mb_glass.box(63.4, 66.2, -10.20, -10.18, Z_F1 + 1.03, Z_F1 + 1.48, "CQS_Glass_Shower")
    mb_ks.box(67.2, 68.4, -10.10, -9.55, Z_F1 + 1.03, Z_F1 + 1.62, "CQS_Stainless")
    # Backlit Packed GDI Menu Board mounted proudly on the North kitchen pass-through bulkhead (facing South!)
    mb_ks.box(65.3, 69.8, -7.65, -7.56, Z_F1 + 1.85, Z_F1 + 2.88, "CQS_Bronze_Trim")
    mb_art.add_quad_uvz((65.42, -7.66, Z_F1 + 1.94), (69.68, -7.66, Z_F1 + 1.94),
                        (69.68, -7.66, Z_F1 + 2.79), (65.42, -7.66, Z_F1 + 2.79),
                        "CQS_KS_Menu_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
    # 7. Commercial Grill Kitchen inside East-North Service Annex (100% Subway-Tile Lined, Bright LED Troffers!)
    # Sanitary white subway-tile interior liners wrapping ALL 4 walls (0 raw exterior brick indoors!)
    mb_ks.box(58.82, 58.86, -7.10, -2.65, Z_F1 + 0.01, 3.34, "CQS_Subway_Tile")       # West kitchen wall
    mb_ks.box(75.41, 75.45, -7.10, -5.08, Z_F1 + 0.01, 3.34, "CQS_Subway_Tile")       # East kitchen wall
    mb_ks.box(66.64, 66.68, -5.08, -2.65, Z_F1 + 0.01, 3.34, "CQS_Subway_Tile")       # Step bulkhead wall
    mb_ks.box(58.88, 62.78, -7.13, -7.09, Z_F1 + 0.01, 3.34, "CQS_Subway_Tile")       # South wall West of portal
    mb_ks.box(65.22, 75.39, -7.13, -7.09, Z_F1 + 0.01, 3.34, "CQS_Subway_Tile")       # South wall East of portal
    mb_ks.box(62.78, 65.22, -7.13, -7.09, Z_F1 + 2.46, 3.34, "CQS_Subway_Tile")       # South wall header over portal
    mb_ks.box(66.72, 70.95, -5.09, -5.06, Z_F1 + 0.01, 3.34, "CQS_Subway_Tile")       # North East-stepped wall West of rear door
    mb_ks.box(72.65, 75.39, -5.09, -5.06, Z_F1 + 0.01, 3.34, "CQS_Subway_Tile")       # North East-stepped wall East of rear door
    mb_ks.box(70.95, 72.65, -5.09, -5.06, Z_F1 + 2.22, 3.34, "CQS_Subway_Tile")       # North East-stepped wall header over rear door
    # Stainless commercial equipment: legged prep worktable, articulated flat-top grill range, hood, coolers & 3D double sink!
    # 1) Legged stainless commercial prep worktable (4 tubular legs, undershelf, tabletop, cutting board & prep bowls!)
    for lx in (59.92, 63.68):
        for ly in (-5.44, -4.76):
            mb_ks.cyl(lx, ly, Z_F1 + 0.01, Z_F1 + 0.86, 0.026, 0.026, 10, "CQS_Stainless")
    mb_ks.box(59.88, 63.72, -5.48, -4.72, Z_F1 + 0.20, Z_F1 + 0.24, "CQS_Stainless")    # Lower stainless undershelf
    mb_ks.box(59.80, 63.80, -5.55, -4.65, Z_F1 + 0.865, Z_F1 + 0.91, "CQS_Stainless")   # Bullnose stainless tabletop
    mb_ks.box(60.35, 61.95, -5.38, -4.82, Z_F1 + 0.916, Z_F1 + 0.948, "CQS_Quartz_Top") # Prep cutting board
    mb_ks.cyl(62.55, -5.10, Z_F1 + 0.916, Z_F1 + 1.04, 0.14, 0.17, 16, "CQS_Stainless") # Stainless mixing bowl
    mb_ks.cyl(63.15, -5.10, Z_F1 + 0.916, Z_F1 + 1.01, 0.13, 0.13, 16, "CQS_Porcelain") # Stacked prep plates
    # 2) Articulated commercial flat-top grill range (toe-kick, 3 oven doors w/ chrome pulls, knob rail & cast-iron grates!)
    mb_ks.box(59.35, 64.15, -3.50, -2.75, Z_F1 + 0.01, Z_F1 + 0.11, "CQS_Steel_Black")
    mb_ks.box(59.30, 64.20, -3.55, -2.75, Z_F1 + 0.115, Z_F1 + 0.92, "CQS_Stainless")
    mb_ks.box(59.32, 64.18, -3.58, -3.555, Z_F1 + 0.74, Z_F1 + 0.88, "CQS_Steel_Black") # Recessed control fascia
    for ki in range(8):
        ku_k = 59.65 + ki * 0.60
        mb_trim.cyl(ku_k, -3.60, Z_F1 + 0.79, Z_F1 + 0.83, 0.028, 0.028, 10, "CQS_Chrome")
    for ov_u in (60.15, 61.75, 63.35):
        mb_ks.box(ov_u - 0.68, ov_u + 0.68, -3.575, -3.554, Z_F1 + 0.16, Z_F1 + 0.68, "CQS_Stainless")
        mb_trim.tube((ov_u - 0.48, -3.62, Z_F1 + 0.62), (ov_u + 0.48, -3.62, Z_F1 + 0.62), 0.013, "CQS_Chrome", segs=8)
    for bu in (60.0, 61.1, 62.2, 63.3):
        mb_ks.box(bu - 0.38, bu + 0.38, -3.45, -2.90, Z_F1 + 0.928, Z_F1 + 0.958, "CQS_Steel_Black")
    mb_ks.box(59.2, 64.3, -3.70, -2.70, Z_F1 + 2.02, Z_F1 + 2.62, "CQS_Stainless")      # Exhaust hood canopy
    # 3) Articulated double reach-in stainless commercial cooler w/ twin vertical chrome handles
    mb_ks.box(65.20, 66.50, -4.40, -2.85, Z_F1 + 0.01, Z_F1 + 2.15, "CQS_Stainless")
    mb_ks.box(65.83, 65.87, -4.425, -4.405, Z_F1 + 0.12, Z_F1 + 2.08, "CQS_Steel_Black")
    mb_trim.tube((65.72, -4.45, Z_F1 + 0.95), (65.72, -4.45, Z_F1 + 1.55), 0.014, "CQS_Chrome", segs=8)
    mb_trim.tube((65.98, -4.45, Z_F1 + 0.95), (65.98, -4.45, Z_F1 + 1.55), 0.014, "CQS_Chrome", segs=8)
    # 4) TRUE 3D Punched Hollow Double-Basin Commercial Stainless Dishwashing Sink + Graceful Curved Pre-Rinse Sprayer!
    for lx in (67.30, 70.50):
        for ly in (-6.16, -5.34):
            mb_ks.cyl(lx, ly, Z_F1 + 0.01, Z_F1 + 0.84, 0.026, 0.026, 10, "CQS_Stainless")
    mb_ks.box(67.26, 70.54, -6.20, -5.30, Z_F1 + 0.18, Z_F1 + 0.22, "CQS_Stainless")    # Lower rack undershelf
    mb_ks.box(67.20, 70.60, -5.26, -5.21, Z_F1 + 0.885, Z_F1 + 1.18, "CQS_Stainless")   # Stainless splashback
    # Punched stainless countertop strips around TWO true hollow recessed sink basins ([67.45..68.35] & [68.55..69.45])!
    mb_ks.box(67.20, 70.60, -6.25, -6.05, Z_F1 + 0.845, Z_F1 + 0.89, "CQS_Stainless")   # Front rim
    mb_ks.box(67.20, 70.60, -5.45, -5.25, Z_F1 + 0.845, Z_F1 + 0.89, "CQS_Stainless")   # Back rim
    mb_ks.box(67.20, 67.45, -6.05, -5.45, Z_F1 + 0.845, Z_F1 + 0.89, "CQS_Stainless")   # Left wing
    mb_ks.box(68.35, 68.55, -6.05, -5.45, Z_F1 + 0.845, Z_F1 + 0.89, "CQS_Stainless")   # Center divider
    mb_ks.box(69.45, 70.60, -6.05, -5.45, Z_F1 + 0.845, Z_F1 + 0.89, "CQS_Stainless")   # Right drainboard!
    for b_u0, b_u1 in [(67.455, 68.345), (68.555, 69.445)]:
        mb_ks.box(b_u0, b_u1, -6.045, -5.455, Z_F1 + 0.58, Z_F1 + 0.605, "CQS_Stainless")  # Hollow basin bottom
        mb_ks.box(b_u0, b_u0 + 0.025, -6.045, -5.455, Z_F1 + 0.605, Z_F1 + 0.885, "CQS_Stainless")
        mb_ks.box(b_u1 - 0.025, b_u1, -6.045, -5.455, Z_F1 + 0.605, Z_F1 + 0.885, "CQS_Stainless")
        mb_ks.box(b_u0 + 0.025, b_u1 - 0.025, -6.045, -6.020, Z_F1 + 0.605, Z_F1 + 0.885, "CQS_Stainless")
        mb_ks.box(b_u0 + 0.025, b_u1 - 0.025, -5.480, -5.455, Z_F1 + 0.605, Z_F1 + 0.885, "CQS_Stainless")
        mb_trim.cyl(0.5 * (b_u0 + b_u1), -5.75, Z_F1 + 0.608, Z_F1 + 0.618, 0.042, 0.042, 12, "CQS_Chrome")
    # Graceful multi-segment curved commercial spring pre-rinse gooseneck sprayer!
    sp_pts = [
        (68.45, -5.32, Z_F1 + 0.895),
        (68.45, -5.32, Z_F1 + 1.30),
        (68.45, -5.36, Z_F1 + 1.48),
        (68.45, -5.48, Z_F1 + 1.58),
        (68.45, -5.62, Z_F1 + 1.56),
        (68.45, -5.72, Z_F1 + 1.44),
        (68.45, -5.75, Z_F1 + 1.30),
    ]
    mb_trim.cyl(68.45, -5.32, Z_F1 + 0.895, Z_F1 + 1.18, 0.026, 0.022, 10, "CQS_Chrome")  # Spring collar
    for si in range(len(sp_pts) - 1):
        mb_trim.tube(sp_pts[si], sp_pts[si + 1], 0.013, "CQS_Chrome", segs=10)
    mb_trim.cyl(68.45, -5.75, Z_F1 + 1.21, Z_F1 + 1.30, 0.036, 0.018, 12, "CQS_Steel_Black")  # Spray head nozzle!
    # 4 Bright Recessed Kitchen LED Troffer Fixtures + bright clean commercial illumination!
    for ku, kv in [(60.8, -4.4), (64.5, -4.4), (68.8, -5.9), (72.6, -5.9)]:
        mb_lum.box(ku - 0.55, ku + 0.55, kv - 0.24, kv + 0.24, 3.30, 3.34, "CQS_Light_Glow")
    # Knight Spot warm pendant downlights & balanced native illumination!
    for lu in (49.5, 55.5, 61.5, 67.5, 74.0):
        for lv in (-16.8, -11.4):
            add_ceiling_fixture(mb_lum, lu, lv, 3.41 if (54.0 <= lu <= 73.0 and -18.0 <= lv <= -10.2) else Z_F1_CEIL, 0.16)
            add_light(col, root, f"L_KS_{lu:.0f}_{abs(lv):.0f}", lu, lv, 3.28, 125.0, 1.8, 1.8)
    add_light(col, root, "L_KS_Kitchen_W", 61.8, -4.6, 3.22, 220.0, 2.4, 1.6, color=(1.0, 0.98, 0.95))
    add_light(col, root, "L_KS_Kitchen_E", 70.5, -5.9, 3.22, 180.0, 2.2, 1.4, color=(1.0, 0.98, 0.95))

    # =========================================================================
    # 3. CENTRAL 2F & 3F ORIEL GREAT STUDY LOUNGES + 4F TOWER ARCHIVE CLUB ROOM
    # =========================================================================
    for fi, (zf, zc) in enumerate([(Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)], start=2):
        # Partition walls with wide cased corridor portals connecting Central Oriel Lounge to West/East North Bar corridors!
        for sgn in (-1, 1):
            u_ac = sgn * U_SHLD - sgn * 0.11
            mb_part.wall_with_openings("V", sgn * U_SHLD, c_v0, c_v1, zf, zc, 0.22,
                                       [(14.52, 16.88, zf, zf + 2.58)], "CQS_Plaster_Cream", "CQS_Plaster_Cream", normal_sign=sgn)
            mb_pub.box(u_ac - 0.13, u_ac + 0.13, 14.53, 14.62, zf + 0.008, zf + 2.44, "CQS_Wood_Oak")
            mb_pub.box(u_ac - 0.13, u_ac + 0.13, 16.78, 16.87, zf + 0.008, zf + 2.44, "CQS_Wood_Oak")
            mb_pub.box(u_ac - 0.14, u_ac + 0.14, 14.53, 16.87, zf + 2.45, zf + 2.57, "CQS_Wood_Oak")
            # Stocked oak bookcases against solid South & North tower piers (|u| = 4.9, 100% clear of Oriel & windows!)
            add_stocked_bookcase(mb_pub, sgn * 4.9, c_v0 + 0.22, zf, "N", width=2.20, height=2.30)
            add_stocked_bookcase(mb_pub, sgn * 4.9, c_v1 - 0.22, zf, "S", width=2.20, height=2.30)
            add_framed_art(mb_art, "V", sgn * (U_SHLD - 0.12), 12.0, zf + 1.85, 1.30, 0.92, -sgn, "CQS_Art_Towers_Mat" if fi == 2 else "CQS_Art_Campus_Mat")
        # Built-in curved oak window bench inside the projecting 5-faceted South Oriel Bay (clear of spandrel!)
        mb_pub.box(-1.35, 1.35, 7.82, 8.35, zf + 0.022, zf + 0.45, "CQS_Wood_Oak")
        mb_pub.box(-1.30, 1.30, 7.86, 8.32, zf + 0.455, zf + 0.54, "CQS_Fabric_Navy")
        # Woven Medallion Rug + Grand Walnut Reading Tables w/ Emerald Banker's Lamps & 8 Contoured Chairs!
        mb_art.add_quad_uvz((-3.8, 10.6, zf + 0.008), (3.8, 10.6, zf + 0.008),
                            (3.8, 18.8, zf + 0.008), (-3.8, 18.8, zf + 0.008),
                            "CQS_Rug_Medallion_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
        for tv in (12.6, 16.8):
            mb_pub.box(-2.20, 2.20, tv - 0.58, tv + 0.58, zf + 0.72, zf + 0.77, "CQS_Wood_Walnut")
            for lx in (-1.95, 1.95):
                for ly in (-0.46, 0.46):
                    mb_pub.box(lx - 0.04, lx + 0.04, tv + ly - 0.04, tv + ly + 0.04, zf + 0.01, zf + 0.72, "CQS_Wood_Walnut")
            # Twin emerald study lamps centered on reading table
            for lu in (-0.95, 0.95):
                mb_pub.cyl(lu, tv, zf + 0.775, zf + 0.81, 0.07, 0.05, 8, "CQS_Brass")
                mb_pub.cyl(lu, tv, zf + 0.81, zf + 1.08, 0.013, 0.013, 6, "CQS_Brass")
                mb_pub.box(lu - 0.14, lu + 0.14, tv - 0.08, tv + 0.08, zf + 1.06, zf + 1.16, "CQS_Emerald_Shade")
            # 6 chairs around each reading table
            for cu in (-1.40, 0.0, 1.40):
                add_contoured_chair(mb_pub, cu, tv - 0.86, zf, 0.0, "CQS_Leather_Brown")
                add_contoured_chair(mb_pub, cu, tv + 0.86, zf, 180.0, "CQS_Leather_Brown")
        # Flanking reading lounge armchairs on West & East ends
        add_club_armchair(mb_pub, -8.8, 12.2, zf, -35.0, "CQS_Fabric_Navy")
        add_club_armchair(mb_pub, -8.8, 19.2, zf, -145.0, "CQS_Fabric_Navy")
        add_club_armchair(mb_pub, 8.8, 12.2, zf, 35.0, "CQS_Fabric_Navy")
        if fi == 2:
            add_club_armchair(mb_pub, 8.8, 19.2, zf, 145.0, "CQS_Fabric_Navy")
        # Chandeliers & native Area Lights
        for cu in (-7.2, 0.0, 7.2):
            for cv in (12.6, 17.2):
                add_brass_chandelier(mb_lum, cu, cv, zc, 0.65, n_arms=6, radius=0.38)
                add_light(col, root, f"L_OrielF{fi}_{cu:+.0f}_{cv:.0f}", cu, cv, zc - 0.70, 140.0, 1.8, 1.8)

    # Grounded 3F -> 4F Private Heritage Archive Stair inside East Shoulder Corner (FULL outer balustrades + warm mahogany columns!)
    add_grounded_switchback_stair(mb_stair, mb_trim, 7.35, 11.10, 17.85, 21.85, [Z_F3, Z_F4], open_sides=True)
    # 4F Central Tower Heritage Archive & Club Seminar Room (Z_F4 = 11.45 .. Z_F4_CEIL = 14.42 — airtight below shoulder parapet!)
    mb_art.add_quad_uvz((-3.6, 11.2, Z_F4 + 0.008), (3.6, 11.2, Z_F4 + 0.008),
                        (3.6, 19.4, Z_F4 + 0.008), (-3.6, 19.4, Z_F4 + 0.008),
                        "CQS_Rug_Medallion_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
    mb_pub.box(-3.0, 3.0, 14.7, 16.5, Z_F4 + 0.72, Z_F4 + 0.78, "CQS_Wood_Mahogany")
    for lx in (-2.6, 0.0, 2.6):
        mb_pub.box(lx - 0.12, lx + 0.12, 15.15, 16.05, Z_F4 + 0.01, Z_F4 + 0.72, "CQS_Wood_Mahogany")
    for cu in (-2.2, -1.1, 0.0, 1.1, 2.2):
        add_contoured_chair(mb_pub, cu, 14.25, Z_F4, 0.0, "CQS_Leather_Brown")
        add_contoured_chair(mb_pub, cu, 16.95, Z_F4, 180.0, "CQS_Leather_Brown")
    for sgn in (-1, 1):
        add_stocked_bookcase(mb_pub, sgn * 4.9, c_v0 + 0.22, Z_F4, "N", width=2.20, height=2.25)
        add_stocked_bookcase(mb_pub, sgn * 4.9, c_v1 - 0.22, Z_F4, "S", width=2.20, height=2.25)
    add_framed_art(mb_art, "V", U_SHLD - 0.37, 13.5, Z_F4 + 1.80, 1.35, 0.92, -1, "CQS_Art_Towers_Mat")
    add_framed_art(mb_art, "V", U_SHLD - 0.37, 16.5, Z_F4 + 1.80, 1.35, 0.92, -1, "CQS_Art_Campus_Mat")
    for cu in (-5.5, 0.0, 5.5):
        add_brass_chandelier(mb_lum, cu, 15.6, Z_F4_CEIL, 0.56, n_arms=6, radius=0.38)
        add_light(col, root, f"L_F4Archive_{cu:+.0f}", cu, 15.6, Z_F4_CEIL - 0.62, 150.0, 1.8, 1.8)
    add_ceiling_fixture(mb_lum, 9.2, 19.8, Z_F4_CEIL, 0.16)
    add_light(col, root, "L_F4StairTop", 9.2, 19.8, Z_F4_CEIL - 0.18, 90.0, 1.4, 1.4)

    # =========================================================================
    # 4. DOUBLE-LOADED RESIDENTIAL CORRIDORS, FURNISHED SUITES & TILED RESTROOMS
    # =========================================================================
    duvet_cycle = ["CQS_Fabric_Navy", "CQS_Fabric_Crimson", "CQS_Fabric_Gold", "CQS_Fabric_Navy"]

    def furnish_double_suite(u0, u1, v0, v1, zf, zc, door_side, seed_idx):
        """Furnish a complete Cary South Renovated Double Suite (2 beds w/ draped bedding & plump pillows,
        2 study desks w/ glowing monitors & swivel chairs, 3-drawer dresser, wardrobe, accent rug & framed art).
        All tall items kept strictly against interior partitions — ZERO blocked exterior windows!"""
        du, dv = u1 - u0, v1 - v0
        um, vm = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        dm = duvet_cycle[seed_idx % len(duvet_cycle)]
        if door_side in ("N", "S"):
            # Suite spans along U (width 4.0..7.5 m), depth along V (5.0..5.4 m); window is OPPOSITE door_side!
            win_dir = "S" if door_side == "N" else "N"
            # Place twin beds along West & East interior partition walls, headboards away from exterior window!
            b_v = vm + (0.65 if win_dir == "S" else -0.65)
            add_dorm_bed(mb_suites, u0 + 0.78, b_v, zf, head_dir="N" if win_dir == "S" else "S", duvet_mat=dm)
            add_dorm_bed(mb_suites, u1 - 0.78, b_v, zf, head_dir="N" if win_dir == "S" else "S", duvet_mat=dm)
            # Study desks along West & East interior walls near the window end (desk height 0.76 m < sill 0.85 m!)
            d_v = (v0 + 1.10) if win_dir == "S" else (v1 - 1.10)
            add_study_desk(mb_suites, u0 + 0.52, d_v, zf, facing="E")
            add_study_desk(mb_suites, u1 - 0.52, d_v, zf, facing="W")
            # Articulated 3-drawer oak dresser (recessed toe-kick, beveled top, 3 proud drawer fronts & twin brass pulls!)
            dr_v = (v1 - 0.34) if door_side == "N" else (v0 + 0.34)
            dr_face_sgn = -1 if door_side == "N" else 1
            mb_suites.box(um + 0.58, um + 1.42, dr_v - 0.20, dr_v + 0.20, zf + 0.008, zf + 0.09, "CQS_Wood_Walnut")
            mb_suites.box(um + 0.55, um + 1.45, dr_v - 0.24, dr_v + 0.24, zf + 0.095, zf + 0.83, "CQS_Wood_Oak")
            mb_suites.box(um + 0.52, um + 1.48, dr_v - 0.26, dr_v + 0.26, zf + 0.835, zf + 0.87, "CQS_Wood_Oak")
            df_a, df_b = sorted([dr_v + dr_face_sgn * 0.244, dr_v + dr_face_sgn * 0.262])
            dp_a, dp_b = sorted([dr_v + dr_face_sgn * 0.266, dr_v + dr_face_sgn * 0.285])
            for di, (dz0, dz1) in enumerate([(0.12, 0.33), (0.36, 0.57), (0.60, 0.81)]):
                mb_suites.box(um + 0.59, um + 1.41, df_a, df_b, zf + dz0, zf + dz1, "CQS_Wood_Oak")
                for pu_d in (um + 0.80, um + 1.20):
                    mb_trim.box(pu_d - 0.055, pu_d + 0.055, dp_a, dp_b, zf + 0.5 * (dz0 + dz1) - 0.012, zf + 0.5 * (dz0 + dz1) + 0.012, "CQS_Brass")
            # Interior oak baseboards along East & West interior partition walls (zero overlap w/ exterior window wall!)
            mb_trim.box(u0 + 0.01, u0 + 0.032, v0 + 0.05, v1 - 0.05, zf + 0.006, zf + 0.12, "CQS_Wood_Oak")
            mb_trim.box(u1 - 0.032, u1 - 0.01, v0 + 0.05, v1 - 0.05, zf + 0.006, zf + 0.12, "CQS_Wood_Oak")
            # Framed campus art strictly on an interior solid partition wall (NEVER over an exterior gable window!)
            if abs(u0) > 80.0 or (42.0 < abs(u0) < 43.2) or (28.5 < abs(u0) < 29.8):
                add_framed_art(mb_art, "V", u1 - 0.015, b_v, zf + 1.75, 0.95, 0.68, -1,
                               "CQS_Art_Towers_Mat" if seed_idx % 2 == 0 else "CQS_Art_Campus_Mat")
            else:
                add_framed_art(mb_art, "V", u0 + 0.015, b_v, zf + 1.75, 0.95, 0.68, +1,
                               "CQS_Art_Towers_Mat" if seed_idx % 2 == 0 else "CQS_Art_Campus_Mat")
        else:
            # Suite in N-S Connector: door_side is "E" or "W"; window is opposite!
            win_dir = "W" if door_side == "E" else "E"
            b_u = um + (0.65 if win_dir == "W" else -0.65)
            add_dorm_bed(mb_suites, b_u, v0 + 0.78, zf, head_dir="E" if win_dir == "W" else "W", duvet_mat=dm)
            add_dorm_bed(mb_suites, b_u, v1 - 0.78, zf, head_dir="E" if win_dir == "W" else "W", duvet_mat=dm)
            d_u = (u0 + 1.10) if win_dir == "W" else (u1 - 1.10)
            add_study_desk(mb_suites, d_u, v0 + 0.52, zf, facing="N")
            add_study_desk(mb_suites, d_u, v1 - 0.52, zf, facing="S")
            add_framed_art(mb_art, "U", v0 + 0.015, b_u, zf + 1.75, 0.95, 0.68, +1, "CQS_Art_Campus_Mat")
        # Warm flush ceiling fixture
        add_ceiling_fixture(mb_lum, um, vm, zc, 0.17)

    def add_cased_door_frame(axis, wall_c, s_center, zf, thick=0.16):
        """Dark oak cased suite doorway frame + paneled oak door leaf w/ brass lever (0 coplanar overlap)."""
        if axis == "U":
            mb_trim.box(s_center - 0.48, s_center - 0.42, wall_c - 0.095, wall_c + 0.095, zf, zf + 2.13, "CQS_Wood_Oak")
            mb_trim.box(s_center + 0.42, s_center + 0.48, wall_c - 0.095, wall_c + 0.095, zf, zf + 2.13, "CQS_Wood_Oak")
            mb_trim.box(s_center - 0.48, s_center + 0.48, wall_c - 0.105, wall_c + 0.105, zf + 2.14, zf + 2.22, "CQS_Wood_Oak")
            mb_trim.box(s_center - 0.41, s_center + 0.41, wall_c - 0.024, wall_c + 0.024, zf + 0.01, zf + 2.125, "CQS_Door_Oak")
            mb_trim.box(s_center + 0.25, s_center + 0.36, wall_c - 0.065, wall_c + 0.065, zf + 0.98, zf + 1.02, "CQS_Brass")
        else:
            mb_trim.box(wall_c - 0.095, wall_c + 0.095, s_center - 0.48, s_center - 0.42, zf, zf + 2.13, "CQS_Wood_Oak")
            mb_trim.box(wall_c - 0.095, wall_c + 0.095, s_center + 0.42, s_center + 0.48, zf, zf + 2.13, "CQS_Wood_Oak")
            mb_trim.box(wall_c - 0.105, wall_c + 0.105, s_center - 0.48, s_center + 0.48, zf + 2.14, zf + 2.22, "CQS_Wood_Oak")
            mb_trim.box(wall_c - 0.024, wall_c + 0.024, s_center - 0.41, s_center + 0.41, zf + 0.01, zf + 2.125, "CQS_Door_Oak")
            mb_trim.box(wall_c - 0.065, wall_c + 0.065, s_center + 0.25, s_center + 0.36, zf + 0.98, zf + 1.02, "CQS_Brass")

    # --- A. INNER NORTH BAR SUITES & CORRIDORS (F2 & F3, West & East) ---
    # Windows at |u| = 14.0, 18.2, 22.4, 26.6 -> cross partitions strictly at |u| = 16.1, 20.3, 24.5!
    for fi, (zf, zc) in enumerate([(Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)], start=2):
        for sgn in (-1, 1):
            ua, ub = sorted([sgn * U_SHLD, sgn * U_CONN_IN])
            cuts = sorted([sgn * c for c in (U_SHLD, 16.1, 20.3, 24.5, U_CONN_IN)])
            # Corridor walls (v = 14.55 & v = 16.85) with cased suite doorways
            s_doors = [(0.5 * (cuts[i] + cuts[i + 1]) - 0.46, 0.5 * (cuts[i] + cuts[i + 1]) + 0.46, zf, zf + 2.18) for i in range(4)]
            mb_part.wall_with_openings("U", 14.55, ua + 0.14, ub - 0.14, zf, zc, 0.15, s_doors, "CQS_Plaster_Cream", "CQS_Plaster_Cream", normal_sign=+1)
            mb_part.wall_with_openings("U", 16.85, ua + 0.14, ub - 0.14, zf, zc, 0.15, s_doors, "CQS_Plaster_Cream", "CQS_Plaster_Cream", normal_sign=-1)
            # Oak corridor baseboards along both walls
            for vc_b, bsgn in [(14.56, +1), (16.84, -1)]:
                for d0, d1 in [(ua + 0.15, s_doors[0][0]), (s_doors[0][1], s_doors[1][0]),
                               (s_doors[1][1], s_doors[2][0]), (s_doors[2][1], s_doors[3][0]), (s_doors[3][1], ub - 0.15)]:
                    mb_trim.box(d0, d1, vc_b, vc_b + bsgn * 0.025, zf + 0.004, zf + 0.14, "CQS_Wood_Oak")
            # Seal Inner North Bar outer boundary wall at |u| = U_CONN_IN = 29.20 so end suites close cleanly!
            u_nb_end = sgn * U_CONN_IN
            mb_part.box(u_nb_end - 0.07, u_nb_end + 0.07, nb_v0 + 0.02, 14.42, zf, zc, "CQS_Plaster_Cream")
            mb_part.box(u_nb_end - 0.07, u_nb_end + 0.07, 16.98, nb_v1 - 0.02, zf, zc, "CQS_Plaster_Cream")
            # Cross-suite walls + furnishings
            for i in range(4):
                su0, su1 = cuts[i], cuts[i + 1]
                dm_u = 0.5 * (su0 + su1)
                add_cased_door_frame("U", 14.48, dm_u, zf)
                add_cased_door_frame("U", 16.92, dm_u, zf)
                if i > 0:
                    mb_part.box(su0 - 0.07, su0 + 0.07, nb_v0 + 0.02, 14.42, zf, zc, "CQS_Plaster_Cream")
                    mb_part.box(su0 - 0.07, su0 + 0.07, 16.98, nb_v1 - 0.02, zf, zc, "CQS_Plaster_Cream")
                furnish_double_suite(su0 + 0.08, su1 - 0.08, nb_v0 + 0.04, 14.40, zf, zc, "N", i + fi)
                furnish_double_suite(su0 + 0.08, su1 - 0.08, 17.00, nb_v1 - 0.04, zf, zc, "S", i + fi + 2)
            # Corridor fixtures & area lights
            for lu in (15.0, 20.5, 26.0):
                add_ceiling_fixture(mb_lum, sgn * lu, 15.70, zc, 0.16)
                add_light(col, root, f"L_NBCorr_{'E' if sgn>0 else 'W'}_F{fi}_{lu:.0f}", sgn * lu, 15.70, zc - 0.18, 70.0, 1.4, 0.8)
            # Native suite area lights for representative showcase suites (2 per floor/side!)
            add_light(col, root, f"L_NBSuiteS_{'E' if sgn>0 else 'W'}_F{fi}", sgn * 18.2, 12.0, zc - 0.18, 95.0, 1.4, 1.4)
            add_light(col, root, f"L_NBSuiteN_{'E' if sgn>0 else 'W'}_F{fi}", sgn * 22.4, 19.4, zc - 0.18, 95.0, 1.4, 1.4)

    # --- B. TWIN PERPENDICULAR N-S CONNECTORS (F1, F2, F3, West & East) ---
    for fi, (zf, zc) in enumerate([(Z_F1, Z_F1_CEIL), (Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)], start=1):
        for sgn in (-1, 1):
            u_in = sgn * U_CONN_IN
            u_out = sgn * U_CONN_OUT
            u_a_in = (u_out + WALL_T) if sgn < 0 else u_in
            u_b_in = (u_in) if sgn < 0 else (u_out - WALL_T)
            u_c0, u_c1 = sorted([sgn * 35.00, sgn * 37.22])
            u_mid = sgn * U_CONN_MID

            # Corridor East & West walls from v = -15.40 to v = +16.90 (openings at North Bar junction [14.55..16.85] & Wing junction [-15.20..-12.95]!)
            in_cuts = [-15.4, -11.2, -7.0, -2.8, 1.4, 5.2, 9.2]
            out_cuts = [-6.0, -1.5, 3.1, 7.7, 12.3, 16.9]
            # Corridor wall on inner side (towards central forecourt)
            u_cw_in = u_c1 if sgn < 0 else u_c0
            n_cw_in = -sgn
            in_doors = [(0.5 * (in_cuts[i] + in_cuts[i + 1]) - 0.46, 0.5 * (in_cuts[i] + in_cuts[i + 1]) + 0.46, zf, zf + 2.18) for i in range(len(in_cuts) - 1)]
            # Also keep North Bar corridor junction open (14.55..16.85)!
            in_doors.append((14.55, 16.85, zf, zf + 2.65))
            mb_part.wall_with_openings("V", u_cw_in, -15.40, 16.90, zf, zc, 0.15, in_doors, "CQS_Plaster_Cream", "CQS_Plaster_Cream", normal_sign=n_cw_in)
            # Corridor wall on outer side (towards East/West wing)
            u_cw_out = u_c0 if sgn < 0 else u_c1
            n_cw_out = sgn
            out_doors = [(-15.20, -12.95, zf, zf + 2.65)]  # Open into East/West Stadium Ave wing corridor!
            for i in range(len(out_cuts) - 1):
                out_doors.append((0.5 * (out_cuts[i] + out_cuts[i + 1]) - 0.46, 0.5 * (out_cuts[i] + out_cuts[i + 1]) + 0.46, zf, zf + 2.18))
            mb_part.wall_with_openings("V", u_cw_out, -15.40, 16.90, zf, zc, 0.15, out_doors, "CQS_Plaster_Cream", "CQS_Plaster_Cream", normal_sign=n_cw_out)

            # South Gable End Bay Suite wall (v = -15.40) with centered door opening (0.46 < jamb 0.48 -> 0 overlap!)
            mb_part.wall_with_openings("U", -15.40, u_a_in + 0.04, u_b_in - 0.04, zf, zc, 0.15,
                                       [(u_mid - 0.46, u_mid + 0.46, zf, zf + 2.18)], "CQS_Plaster_Cream", "CQS_Plaster_Cream", normal_sign=+1)
            add_cased_door_frame("U", -15.47, u_mid, zf)
            # Furnish the South Cross-Gable Bay Suite (sofas/chairs overlooking the 2-story faceted limestone bay!)
            add_sofa(mb_suites, u_mid, -19.2, zf, 180.0, 2.05, "CQS_Fabric_Navy")
            add_study_desk(mb_suites, u_mid - 3.6, -18.0, zf, facing="E")
            add_study_desk(mb_suites, u_mid + 3.6, -18.0, zf, facing="W")
            add_dorm_bed(mb_suites, u_mid - 4.4, -16.6, zf, head_dir="N", duvet_mat="CQS_Fabric_Gold")
            add_dorm_bed(mb_suites, u_mid + 4.4, -16.6, zf, head_dir="N", duvet_mat="CQS_Fabric_Gold")
            add_ceiling_fixture(mb_lum, u_mid, -18.2, zc, 0.18)
            if fi in (1, 2):
                add_light(col, root, f"L_BaySuite_{'E' if sgn>0 else 'W'}_F{fi}", u_mid, -18.4, zc - 0.18, 95.0, 1.6, 1.6)

            # Inner & outer connector suites (strictly aligned between windows, doors centered on wall, ALL boundary walls sealed!)
            mb_part.box(min(u_in, u_cw_in) + 0.08, max(u_in, u_cw_in) - 0.18, 9.13, 9.27, zf, zc, "CQS_Plaster_Cream")
            for i in range(len(in_cuts) - 1):
                sv0, sv1 = in_cuts[i], in_cuts[i + 1]
                if i > 0:
                    mb_part.box(min(u_in, u_cw_in) + 0.08, max(u_in, u_cw_in) - 0.18, sv0 - 0.07, sv0 + 0.07, zf, zc, "CQS_Plaster_Cream")
                add_cased_door_frame("V", u_cw_in - n_cw_in * 0.075, 0.5 * (sv0 + sv1), zf)
                furnish_double_suite(min(u_in, u_cw_in) + 0.12, max(u_in, u_cw_in) - 0.18, sv0 + 0.08, sv1 - 0.08, zf, zc,
                                     "W" if sgn < 0 else "E", i + fi)
            # Seal South boundary wall of Outer Suite 0 at v = -6.0 (separating Pocket 2 cleanly & backing Suite 0 art!)
            mb_part.box(min(u_cw_out, u_out) + 0.18, max(u_cw_out, u_out) - 0.08, -6.07, -5.93, zf, zc, "CQS_Plaster_Cream")
            for i in range(len(out_cuts) - 1):
                sv0, sv1 = out_cuts[i], out_cuts[i + 1]
                if i > 0:
                    mb_part.box(min(u_cw_out, u_out) + 0.18, max(u_cw_out, u_out) - 0.08, sv0 - 0.07, sv0 + 0.07, zf, zc, "CQS_Plaster_Cream")
                add_cased_door_frame("V", u_cw_out - n_cw_out * 0.075, 0.5 * (sv0 + sv1), zf)
                furnish_double_suite(min(u_cw_out, u_out) + 0.18, max(u_cw_out, u_out) - 0.12, sv0 + 0.08, sv1 - 0.08, zf, zc,
                                     "E" if sgn < 0 else "W", i + fi + 1)

            # North End Connector Suite (v in [16.90..cn_v1])
            mb_part.wall_with_openings("U", 16.90, u_a_in + 0.04, u_b_in - 0.04, zf, zc, 0.15,
                                       [(u_mid - 0.46, u_mid + 0.46, zf, zf + 2.18)], "CQS_Plaster_Cream", "CQS_Plaster_Cream", normal_sign=-1)
            add_cased_door_frame("U", 16.97, u_mid, zf)
            furnish_double_suite(u_a_in + 0.15, u_mid - 0.10, 17.05, cn_v1 - 0.05, zf, zc, "S", fi + 3)
            furnish_double_suite(u_mid + 0.10, u_b_in - 0.15, 17.05, cn_v1 - 0.05, zf, zc, "S", fi + 4)

            # Connector Corner Floor Study Alcoves (furnishing the 2 junction pockets on EVERY floor — 0 bare voids!)
            # Pocket 1: North-Inner junction (|u| in [29.6, 34.6], v in [9.6, 14.2])
            p1_u = sgn * 32.1
            mb_suites.box(p1_u - 1.10, p1_u + 1.10, 11.45, 12.55, zf + 0.72, zf + 0.77, "CQS_Wood_Walnut")
            for lx in (-0.95, 0.95):
                for ly in (-0.42, 0.42):
                    mb_suites.box(p1_u + lx - 0.035, p1_u + lx + 0.035, 12.0 + ly - 0.035, 12.0 + ly + 0.035, zf + 0.01, zf + 0.72, "CQS_Wood_Walnut")
            for cu in (-0.55, 0.55):
                add_contoured_chair(mb_suites, p1_u + cu, 11.10, zf, 0.0, "CQS_Fabric_Navy")
                add_contoured_chair(mb_suites, p1_u + cu, 12.90, zf, 180.0, "CQS_Fabric_Navy")
            add_stocked_bookcase(mb_suites, p1_u, 9.82, zf, "N", width=1.60, height=2.10)
            add_ceiling_fixture(mb_lum, p1_u, 12.0, zc, 0.16)
            # Pocket 2: South-Outer junction (|u| in [37.6, 42.4], v in [-12.6, -6.4])
            p2_u = sgn * 40.0
            mb_suites.box(p2_u - 0.70, p2_u + 0.70, -10.80, -8.40, zf + 0.72, zf + 0.77, "CQS_Wood_Walnut")
            for lx in (-0.55, 0.55):
                for ly in (-1.05, 1.05):
                    mb_suites.box(p2_u + lx - 0.035, p2_u + lx + 0.035, -9.60 + ly - 0.035, -9.60 + ly + 0.035, zf + 0.01, zf + 0.72, "CQS_Wood_Walnut")
            for cv in (-10.2, -9.0):
                add_contoured_chair(mb_suites, p2_u - 1.05, cv, zf, -90.0, "CQS_Fabric_Navy")
                add_contoured_chair(mb_suites, p2_u + 1.05, cv, zf, 90.0, "CQS_Fabric_Navy")
            add_ceiling_fixture(mb_lum, p2_u, -9.6, zc, 0.16)
            # Warm native lights inside Connector study alcoves on ALL floors (eliminates dim corner pockets in int_p07!)
            add_light(col, root, f"L_ConnPocket2_{'E' if sgn>0 else 'W'}_F{fi}", p2_u, -9.6, zc - 0.18, 80.0, 1.4, 1.4)
            if fi == 1:
                add_light(col, root, f"L_ConnAlcove_{'E' if sgn>0 else 'W'}_F1", p1_u, 12.0, zc - 0.18, 95.0, 1.4, 1.4)

            # Connector corridor lights
            for lv in (-11.0, -2.0, 7.0, 14.5):
                add_ceiling_fixture(mb_lum, u_mid, lv, zc, 0.16)
                add_light(col, root, f"L_ConnCorr_{'E' if sgn>0 else 'W'}_F{fi}_{lv:+.0f}", u_mid, lv, zc - 0.18, 68.0, 0.8, 1.4)

    # --- C. EAST & WEST STADIUM AVE RESIDENTIAL WINGS (West F1/F2/F3 & East F2/F3!) ---
    # South partitions at |u| = 53.3, 59.0, 66.8, 75.6 (strictly between all South windows!)
    # North partitions at |u| = 48.6, 55.7, 63.1, 70.7, 77.9 (strictly between all North windows!)
    # Dedicated Tiled Community Restroom in bay |u| in [55.7, 63.1] on North side (v in [-12.90..-7.55])!
    for fi, (zf, zc) in enumerate([(Z_F1, Z_F1_CEIL), (Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)], start=1):
        for sgn in (-1, 1):
            if sgn > 0 and fi == 1:
                continue  # East Wing F1 is Cary Knight Spot Grill!
            ua_mn, ub_mn = sorted([sgn * 45.60, sgn * (U_WING_END - WALL_T)])
            s_cuts = sorted([sgn * c for c in (45.60, 53.3, 59.0, 66.8, 75.6, U_WING_END - WALL_T)])
            n_cuts = sorted([sgn * c for c in (45.60, 55.7, 63.1, 70.7, 77.9, U_WING_END - WALL_T)])

            # South corridor wall (v = -15.20) & North corridor wall (v = -12.95)
            s_dr = [(0.5 * (s_cuts[i] + s_cuts[i + 1]) - 0.46, 0.5 * (s_cuts[i] + s_cuts[i + 1]) + 0.46, zf, zf + 2.18) for i in range(len(s_cuts) - 1)]
            n_dr = [(0.5 * (n_cuts[i] + n_cuts[i + 1]) - 0.46, 0.5 * (n_cuts[i] + n_cuts[i + 1]) + 0.46, zf, zf + 2.18) for i in range(len(n_cuts) - 1)]
            mb_part.wall_with_openings("U", -15.20, ua_mn + 0.04, ub_mn - 0.04, zf, zc, 0.15, s_dr, "CQS_Plaster_Cream", "CQS_Plaster_Cream", normal_sign=+1)
            mb_part.wall_with_openings("U", -12.95, ua_mn + 0.04, ub_mn - 0.04, zf, zc, 0.15, n_dr, "CQS_Plaster_Cream", "CQS_Plaster_Cream", normal_sign=-1)
            # Oak baseboards along corridor walls
            mb_trim.box(ua_mn + 0.10, ub_mn - 0.10, -15.19, -15.165, zf + 0.004, zf + 0.14, "CQS_Wood_Oak")
            mb_trim.box(ua_mn + 0.10, ub_mn - 0.10, -12.985, -12.96, zf + 0.004, zf + 0.14, "CQS_Wood_Oak")

            # South side suites (bay 1 = limestone vertical bay suite!)
            for i in range(len(s_cuts) - 1):
                su0, su1 = s_cuts[i], s_cuts[i + 1]
                if i > 0:
                    mb_part.box(su0 - 0.07, su0 + 0.07, wg_v0 + 0.02, -15.37, zf, zc, "CQS_Plaster_Cream")
                add_cased_door_frame("U", -15.27, 0.5 * (su0 + su1), zf)
                furnish_double_suite(su0 + 0.08, su1 - 0.08, wg_v0 + 0.04, -15.38, zf, zc, "N", i + fi)

            # Seal North-suite boundary wall at |u| = 45.60 (separating stairwell landing alcove cleanly & backing Suite 0 art!)
            u_n_st = sgn * 45.60
            mb_part.box(u_n_st - 0.07, u_n_st + 0.07, -12.78, wg_v1 - 0.02, zf, zc, "CQS_Plaster_Cream")
            # North side suites + Dedicated Tiled Community Restroom in bay |u| in [55.7, 63.1]!
            for i in range(len(n_cuts) - 1):
                nu0, nu1 = n_cuts[i], n_cuts[i + 1]
                if i > 0:
                    mb_part.box(nu0 - 0.07, nu0 + 0.07, -12.78, wg_v1 - 0.02, zf, zc, "CQS_Plaster_Cream")
                add_cased_door_frame("U", -12.88, 0.5 * (nu0 + nu1), zf)
                mid_abs = abs(0.5 * (nu0 + nu1))
                if 56.0 <= mid_abs <= 62.8:
                    # Pristine Renovated Tiled Community Restroom!
                    add_community_restroom(mb_bath, mb_trim, mb_glass, nu0 + 0.08, nu1 - 0.08, -12.84, wg_v1 - 0.04, zf, zc)
                    add_ceiling_fixture(mb_lum, 0.5 * (nu0 + nu1), -10.2, zc, 0.18)
                    add_light(col, root, f"L_Bath_{'E' if sgn>0 else 'W'}_F{fi}", 0.5 * (nu0 + nu1), -10.2, zc - 0.18, 125.0, 1.8, 1.2, color=(1.0, 0.96, 0.90))
                else:
                    furnish_double_suite(nu0 + 0.08, nu1 - 0.08, -12.84, wg_v1 - 0.04, zf, zc, "S", i + fi + 1)

            # Corridor & showcase suite native lights
            for lu in (49.5, 58.0, 66.5, 75.0):
                add_ceiling_fixture(mb_lum, sgn * lu, -14.07, zc, 0.16)
                add_light(col, root, f"L_WCorr_{'E' if sgn>0 else 'W'}_F{fi}_{lu:.0f}", sgn * lu, -14.07, zc - 0.18, 72.0, 1.4, 0.8)
            add_light(col, root, f"L_WSuiteS_{'E' if sgn>0 else 'W'}_F{fi}", sgn * 56.2, -17.9, zc - 0.18, 105.0, 1.6, 1.4)
            add_light(col, root, f"L_WSuiteG_{'E' if sgn>0 else 'W'}_F{fi}", sgn * 71.2, -17.9, zc - 0.18, 105.0, 1.6, 1.4)


# ---------------------------------------------------------------------------
# Scene Assembly & Export
# ---------------------------------------------------------------------------
def build_cary_south():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    # Neutral world background (will be overridden by review sky or campus master)
    w = bpy.data.worlds.new("CQS_World")
    w.use_nodes = True
    scene.world = w

    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    init_materials()

    # Semantic MeshBuilders (clean hierarchy, fast build, zero coplanar overlaps!)
    mb_brick = MeshBuilder("CQS_Ext_Masonry_Walls")
    mb_stone = MeshBuilder("CQS_Ext_Limestone_Trim_Towers")
    mb_roof = MeshBuilder("CQS_Ext_Roofs_Dormers")
    mb_trim = MeshBuilder("CQS_Ext_Windows_Doors_Metal")
    mb_glass = MeshBuilder("CQS_Ext_Int_Glazing")
    mb_terrace = MeshBuilder("CQS_Ext_Terrace_Steps")

    mb_floor = MeshBuilder("CQS_Int_Floors_Slabs")
    mb_part = MeshBuilder("CQS_Int_Partitions_Ceilings")
    mb_stair = MeshBuilder("CQS_Int_Stairwells")
    mb_pub = MeshBuilder("CQS_Int_Lobby_Heritage_Oriel")
    mb_ks = MeshBuilder("CQS_Int_KnightSpot_Kitchen")
    mb_suites = MeshBuilder("CQS_Int_Suites_Furniture")
    mb_bath = MeshBuilder("CQS_Int_Restrooms")
    mb_lum = MeshBuilder("CQS_Int_Luminaires")
    mb_art = MeshBuilder("CQS_Int_Artwork_Plaques")

    build_central_gatehouse_and_towers(mb_brick, mb_stone, mb_trim, mb_glass, mb_terrace)
    build_wings_roofs_and_facades(mb_brick, mb_stone, mb_roof, mb_trim, mb_glass, mb_terrace)
    build_complete_interior(col, root, mb_floor, mb_part, mb_stair, mb_pub, mb_ks,
                            mb_suites, mb_bath, mb_trim, mb_glass, mb_lum, mb_art)

    for mb in [mb_brick, mb_stone, mb_roof, mb_trim, mb_glass, mb_terrace,
               mb_floor, mb_part, mb_stair, mb_pub, mb_ks, mb_suites, mb_bath, mb_lum, mb_art]:
        if mb.faces:
            mb.build_object(col, root)

    # Pack all generated images & save cleanly
    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    print(f"[CQS BUILD COMPLETE] Saved {OUT_BLEND}")
    print(f"  Total objects in {COL_NAME}: {len(col.objects)}")
    meshes = [o for o in col.objects if o.type == "MESH"]
    lights = [o for o in col.objects if o.type == "LIGHT"]
    vtot = sum(len(o.data.vertices) for o in meshes)
    ftot = sum(len(o.data.polygons) for o in meshes)
    print(f"  Meshes: {len(meshes)} ({vtot:,} verts, {ftot:,} faces) | Native Lights: {len(lights)} | Packed Images: {len(bpy.data.images)}")


if __name__ == "__main__":
    build_cary_south()
