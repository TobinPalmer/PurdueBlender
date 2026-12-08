"""Second-pass Collegiate Gothic architectural & 4-level interior builder for
Rank 73: Franklin Levering Cary Quadrangle East (CQE, Purdue GIS FID 639).

Coordinate contract:
  - Campus world space (meters, X east, Y north, Z up), identity object transforms.
  - Exact GIS FID 639 center (-277.8764, 551.9038), THETA = +0.284508 deg CCW.
  - Export Scene: Building_massing_cary_quadrangle_east_cqe_230c813
  - Export Collection: Asset_massing_cary_quadrangle_east_cqe_230c813
  - Export Root: AssetRoot_massing_cary_quadrangle_east_cqe_230c813
  - 100% portable procedural PBR + self-contained packed RGBA artwork/frieze textures.
  - 100% native invisible-to-camera/glossy/transmission Cycles area lights + physical luminaires.
  - Zero true-2D coplanar Z-fighting.
"""
import bpy
import math
import os
from mathutils import Vector

ASSET_ID = "massing_cary_quadrangle_east_cqe_230c813"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")

# Exact GIS FID 639 campus world transform (4-decimal match to manifest bounds!)
CX = -277.8764
CY = 551.9038
THETA = math.radians(0.284508)
CT, ST = math.cos(THETA), math.sin(THETA)

# Verified vertical datum (reconciled with 2018 3DEP LiDAR & sv_north_end_gable.jpg!)
Z_BSM = -1.65
Z_BSM_CEIL = 1.14
Z_F1 = 1.38
Z_F1_CEIL = 4.28
Z_F2 = 4.52
Z_F2_CEIL = 7.38
Z_F3 = 7.62
Z_F3_CEIL = 10.48
Z_EAVE = 10.72
Z_RIDGE = 15.85          # LiDAR p90 = 15.89 m
Z_END_RIDGE = 14.55      # Projecting North/South cross-gable ridge
Z_CHIM_TOP = 17.85
Z_POT_TOP = 18.45        # LiDAR max = 18.61 m

# Exact FID 639 plan dimensions in building-aligned (u=East, v=North)
U_CORE = 6.398           # Half-width of main core (12.796 m = 42.0 ft)
U_PROJ = 6.817           # Half-width of projecting cross-gables & mid-wing bays
V_END = 40.996           # Half-length (81.992 m = 269.0 ft)
WALL_T = 0.380

# Exact FID 639 V-intervals (symmetric across v = 0)
V_CENT = 7.138           # Central Cross-Gable Pavilion: [-7.138, +7.138]
V_MID0 = 14.808          # Mid-Wing Projecting Bay start
V_MID1 = 20.854          # Mid-Wing Projecting Bay end
V_ENDG0 = 28.524         # End Cross-Gable Pavilion start
V_ENDG1 = 37.313         # End Cross-Gable Pavilion end


def uvz(u, v, z):
    """Building-aligned (u=East, v=North, z=Up) -> exact campus world (X, Y, Z)."""
    return (CX + u * CT - v * ST, CY + u * ST + v * CT, z)


# ---------------------------------------------------------------------------
# Portable Procedural PBR Material Library (Calibrated for Neutral Physical Daylight)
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


def make_brick_mat(name, col1, col2, mortar, bw=0.225, rh=0.072, mortar_sz=0.009,
                   roughness=0.84, bump=0.22, spec=0.18, var_scale=2.2):
    """UV-mapped world-meter running-bond brick calibrated for neutral Cycles daylight."""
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

    # Subtle large-scale masonry tonal variation (authentic 1928 weathered Collegiate Gothic brickwork!)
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
    """Weathered dark warm brown-charcoal Collegiate Gothic slate shingles (0 sunlit washout!)."""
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
    bt.inputs["Color1"].default_value = (0.028, 0.024, 0.021, 1.0)
    bt.inputs["Color2"].default_value = (0.048, 0.040, 0.035, 1.0)
    bt.inputs["Mortar"].default_value = (0.015, 0.013, 0.012, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.8
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.30
    nt.links.new(bt.outputs["Color"], mix.inputs[6])
    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.elements[0].color = (0.68, 0.65, 0.62, 1.0)
    rmp.color_ramp.elements[1].color = (1.0, 0.98, 0.96, 1.0)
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
    """Smooth anisotropic architectural wood grain (zero zebra/corduroy striping!)."""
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


import ctypes
from ctypes import wintypes


def render_gdi_serif_mask(width, height, lines, font_name="Times New Roman"):
    """Render crisp anti-aliased Windows TrueType Roman serif text into a float [0..1] alpha mask (y=0 bottom)."""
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
    bmi.biHeight = height  # Positive = bottom-up DIB matching Blender's image buffer directly!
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
        user32.DrawTextW(hdc, text, -1, ctypes.byref(rc), 0x25)  # DT_CENTER | DT_VCENTER | DT_SINGLELINE
        gdi32.SelectObject(hdc, old_f)
        gdi32.DeleteObject(hfont)
    raw = (ctypes.c_ubyte * (width * height * 4)).from_address(bits.value)
    mask = [raw[i] / 255.0 for i in range(0, width * height * 4, 4)]
    gdi32.SelectObject(hdc, old_bmp)
    gdi32.DeleteObject(hbmp)
    gdi32.DeleteDC(hdc)
    return mask


def make_packed_image_mat(name, img_name, width, height, draw_fn, roughness=0.50, bump=0.0,
                          emission_strength=0.0):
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
    _set_bsdf(bsdf, Roughness=roughness)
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
    # Exterior Collegiate Gothic materials (calibrated for neutral Cycles physical sky, 0 sunlit washout!)
    make_brick_mat("CQE_Brick_Red", (0.095, 0.025, 0.015), (0.052, 0.014, 0.009),
                   (0.22, 0.18, 0.14), bw=0.225, rh=0.072, mortar_sz=0.0065, roughness=0.88, bump=0.28, spec=0.14)
    make_brick_mat("CQE_Limestone_Ashlar", (0.44, 0.40, 0.34), (0.37, 0.33, 0.28),
                   (0.25, 0.22, 0.18), bw=0.68, rh=0.34, mortar_sz=0.008, roughness=0.82, bump=0.14, spec=0.18)
    make_mat("CQE_Limestone", (0.43, 0.39, 0.32), roughness=0.80, spec=0.18, noise_scale=6.0, bump_strength=0.08)
    make_mat("CQE_Limestone_Step", (0.34, 0.31, 0.26), roughness=0.84, spec=0.16, noise_scale=8.0, bump_strength=0.08)
    make_slate_roof_mat("CQE_Roof_Slate")
    make_mat("CQE_Roof_Membrane", (0.10, 0.105, 0.11), roughness=0.88, spec=0.12, noise_scale=4.5)
    make_mat("CQE_Terracotta", (0.28, 0.10, 0.050), roughness=0.76, spec=0.18, noise_scale=8.0)
    make_mat("CQE_Bronze_Trim", (0.055, 0.048, 0.042), roughness=0.38, metallic=0.70)
    make_mat("CQE_Wrought_Iron", (0.032, 0.034, 0.038), roughness=0.36, metallic=0.84)
    make_mat("CQE_Concrete", (0.31, 0.29, 0.26), roughness=0.88, spec=0.15, noise_scale=7.5, bump_strength=0.08)
    make_mat("CQE_HVAC_Metal", (0.42, 0.44, 0.46), roughness=0.42, metallic=0.65)
    make_mat("CQE_Door_Oak", (0.024, 0.013, 0.008), roughness=0.34, coat=0.14)
    make_mat("CQE_Brass", (0.68, 0.50, 0.18), roughness=0.22, metallic=0.94)

    # True architectural clear window glass (100% transparent to sunlight & sightlines w/ crisp fresnel sheen)
    m_gl = bpy.data.materials.new("CQE_Glass_Clear")
    m_gl.use_nodes = True
    nt = m_gl.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.14
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.91, 0.95, 0.97, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.78, 0.86, 0.92, 1.0)
    gl.inputs["Roughness"].default_value = 0.03
    nt.links.new(lw.outputs["Fresnel"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    MATS["CQE_Glass_Clear"] = m_gl

    # Crystal-clear tempered interior shower partition glass (never opaque dark silver-grey at grazing angles!)
    m_sh = bpy.data.materials.new("CQE_Glass_Shower")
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
    MATS["CQE_Glass_Shower"] = m_sh

    # Interior architectural finishes (calibrated to Purdue Archives 2005 Cary Lounge + Scholer renovation!)
    make_mat("CQE_Plaster_Cream", (0.76, 0.71, 0.61), roughness=0.74, spec=0.22)
    make_mat("CQE_Plaster_White", (0.84, 0.82, 0.78), roughness=0.72, spec=0.22)
    make_mat("CQE_Ceiling_Plaster", (0.86, 0.85, 0.82), roughness=0.78, spec=0.18)
    make_tile_mat("CQE_Ceiling_ACT", (0.84, 0.83, 0.80), (0.80, 0.79, 0.76),
                  (0.62, 0.62, 0.60), tile_w=0.61, tile_h=0.61, roughness=0.82, bump=0.04)
    make_wood_mat("CQE_Oak_Dark", (0.14, 0.074, 0.036), (0.22, 0.125, 0.062), scale=3.2, roughness=0.34)
    make_wood_mat("CQE_Walnut", (0.17, 0.090, 0.044), (0.26, 0.145, 0.072), scale=3.4, roughness=0.30)
    make_wood_mat("CQE_Oak_Honey", (0.36, 0.215, 0.100), (0.46, 0.285, 0.135), scale=3.5, roughness=0.32)
    make_wood_mat("CQE_Oak_Floor", (0.30, 0.170, 0.076), (0.40, 0.235, 0.108), scale=3.6, roughness=0.28, plank_floor=True)

    make_tile_mat("CQE_Terrazzo_Foyer", (0.74, 0.70, 0.62), (0.32, 0.28, 0.24),
                  (0.46, 0.44, 0.40), tile_w=0.60, tile_h=0.60, roughness=0.18, coat=0.32)
    make_tile_mat("CQE_Tile_Bath", (0.68, 0.68, 0.65), (0.62, 0.62, 0.59),
                  (0.46, 0.46, 0.44), tile_w=0.30, tile_h=0.30, roughness=0.28, bump=0.05)
    make_tile_mat("CQE_Tile_Subway", (0.86, 0.86, 0.84), (0.82, 0.82, 0.80),
                  (0.56, 0.56, 0.55), tile_w=0.20, tile_h=0.10, roughness=0.18, bump=0.05, coat=0.45,
                  use_uv=True, offset=0.5)
    make_carpet_mat("CQE_Carpet_Hall", (0.18, 0.14, 0.12), (0.24, 0.18, 0.15))
    make_carpet_mat("CQE_Carpet_Suite", (0.25, 0.24, 0.22), (0.30, 0.29, 0.26))
    make_carpet_mat("CQE_Carpet_Lounge", (0.32, 0.12, 0.11), (0.46, 0.34, 0.18))

    # Furnishings & fixtures
    make_mat("CQE_Leather_Cognac", (0.28, 0.11, 0.042), roughness=0.38, coat=0.18)
    make_mat("CQE_Fabric_Burgundy", (0.28, 0.055, 0.065), roughness=0.84)
    make_mat("CQE_Fabric_Tan", (0.58, 0.48, 0.34), roughness=0.84)
    make_mat("CQE_Fabric_Gold", (0.58, 0.44, 0.14), roughness=0.84)
    make_mat("CQE_Fabric_Navy", (0.06, 0.10, 0.22), roughness=0.86)
    make_mat("CQE_Fabric_Charcoal", (0.10, 0.105, 0.115), roughness=0.82)
    make_mat("CQE_Fabric_Cream", (0.82, 0.79, 0.72), roughness=0.86)
    make_mat("CQE_Felt_Pool", (0.04, 0.32, 0.14), roughness=0.88)
    make_mat("CQE_PingPong_Blue", (0.06, 0.20, 0.42), roughness=0.32)
    make_mat("CQE_Quartz_White", (0.86, 0.85, 0.82), roughness=0.18, coat=0.25)
    make_mat("CQE_Porcelain", (0.92, 0.92, 0.90), roughness=0.14, coat=0.55)
    make_mat("CQE_Stainless", (0.58, 0.60, 0.63), roughness=0.22, metallic=0.92)
    make_mat("CQE_Chrome", (0.46, 0.49, 0.53), roughness=0.08, metallic=0.98)
    make_mat("CQE_Black_Metal", (0.06, 0.065, 0.07), roughness=0.36, metallic=0.72)
    make_mat("CQE_Screen_Dark", (0.03, 0.04, 0.05), roughness=0.12, coat=0.55)
    make_mat("CQE_Whiteboard", (0.90, 0.91, 0.90), roughness=0.20, coat=0.35)
    make_mat("CQE_Mirror", (0.88, 0.90, 0.92), roughness=0.02, metallic=0.98)
    make_mat("CQE_Stall_Slate", (0.26, 0.30, 0.34), roughness=0.52, spec=0.28)
    make_mat("CQE_Plant_Leaf", (0.09, 0.26, 0.07), roughness=0.64, noise_scale=14.0, bump_strength=0.08)
    make_mat("CQE_Plant_Leaf_Dark", (0.055, 0.19, 0.045), roughness=0.66, noise_scale=16.0, bump_strength=0.09)
    make_mat("CQE_Lamp_Glow", (0.99, 0.94, 0.82), roughness=0.25,
             emission=(1.0, 0.93, 0.78), emission_strength=5.0)
    make_mat("CQE_Fire_Glow", (1.0, 0.48, 0.10), roughness=0.40,
             emission=(1.0, 0.45, 0.08), emission_strength=8.0)
    make_mat("CQE_Book_Red", (0.40, 0.06, 0.05), roughness=0.72)
    make_mat("CQE_Book_Gold", (0.66, 0.50, 0.14), roughness=0.72)
    make_mat("CQE_Book_Green", (0.06, 0.24, 0.12), roughness=0.72)

    # Packed RGBA Texture 1: High-Res Chiseled Roman Serif Frieze ("FRANKLIN LEVERING CARY MEMORIAL HALL")!
    def draw_frieze(buf, w, h, rect, blend_mask):
        # Warm subtle variegated Indiana limestone base w/ top & bottom recessed reveal fillets
        for y in range(h):
            base = y * w * 4
            vy = y / h
            for x in range(w):
                grain = 0.016 * math.sin(x * 0.09 + y * 0.17) + 0.010 * math.cos(x * 0.31 - y * 0.23)
                idx = base + x * 4
                r, g, b = 0.56 + grain, 0.52 + grain, 0.44 + grain
                if vy < 0.08 or vy > 0.92:
                    r *= 0.74; g *= 0.74; b *= 0.74
                elif vy < 0.11 or vy > 0.89:
                    r *= 1.06; g *= 1.06; b *= 1.06
                buf[idx] = r; buf[idx + 1] = g; buf[idx + 2] = b; buf[idx + 3] = 1.0
        mask = render_gdi_serif_mask(w, h, [("FRANKLIN LEVERING CARY MEMORIAL HALL", 0.14, 0.86, 78, True)])
        # Chiseled bevel highlight (shifted down-right) + crisp recessed dark stone shadow (shifted up-left) + carved interior!
        blend_mask(mask, 0.72, 0.68, 0.60, dx=2, dy=-2, strength=0.65)
        blend_mask(mask, 0.18, 0.16, 0.13, dx=-1, dy=1, strength=0.80)
        blend_mask(mask, 0.25, 0.22, 0.18, dx=0, dy=0, strength=0.92)

    make_packed_image_mat("CQE_Frieze_Mat", "CQE_Frieze_Tex", 2048, 144, draw_frieze, roughness=0.80, bump=0.28)

    # Packed RGBA Texture 2: High-Res Roman Serif Brass Heritage Plaque ("CARY QUADRANGLE EAST - EST. 1928")
    def draw_plaque(buf, w, h, rect, blend_mask):
        rect(0, 0, 1, 1, 0.055, 0.050, 0.045)
        rect(0.025, 0.04, 0.975, 0.96, 0.70, 0.54, 0.19)
        rect(0.042, 0.072, 0.958, 0.928, 0.050, 0.045, 0.042)
        rect(0.055, 0.095, 0.945, 0.905, 0.58, 0.44, 0.15)
        rect(0.062, 0.108, 0.938, 0.892, 0.048, 0.044, 0.040)
        # Decorative gold rule divider
        rect(0.18, 0.53, 0.82, 0.542, 0.74, 0.58, 0.20)
        m1 = render_gdi_serif_mask(w, h, [("CARY QUADRANGLE EAST", 0.14, 0.42, 68, True)])
        m2 = render_gdi_serif_mask(w, h, [("FRANKLIN LEVERING CARY MEMORIAL HALL", 0.48, 0.68, 34, False)])
        m3 = render_gdi_serif_mask(w, h, [("EST. 1928  ·  PURDUE UNIVERSITY", 0.68, 0.86, 36, True)])
        blend_mask(m1, 0.88, 0.72, 0.28, strength=0.96)
        blend_mask(m2, 0.90, 0.86, 0.78, strength=0.92)
        blend_mask(m3, 0.82, 0.66, 0.24, strength=0.94)

    make_packed_image_mat("CQE_Plaque_Mat", "CQE_Plaque_Tex", 1024, 512, draw_plaque, roughness=0.34, bump=0.10)

    # Packed RGBA Texture 3: Woven Collegiate Heritage Medallion Rug (Old Gold, Ebony & Burgundy w/ warp/weft!)
    def draw_rug(buf, w, h, rect, _bm):
        for y in range(h):
            ny = y / h
            dy = abs(ny - 0.5) * 2.0
            base = y * w * 4
            for x in range(w):
                nx = x / w
                dx = abs(nx - 0.5) * 2.0
                d_box = max(dx, dy)
                d_dia = dx * 0.95 + dy * 1.10
                # Fine woven wool warp/weft grain
                weave = 0.032 * math.sin(x * 1.57) * math.cos(y * 1.57) + 0.018 * math.sin((x + y) * 0.45)
                if d_box > 0.94:
                    r, g, b = 0.22, 0.045, 0.050
                elif d_box > 0.88:
                    # Stepped Greek-key Old Gold & Ebony border
                    pat = ((int(nx * 44) + int(ny * 34)) % 2 == 0)
                    r, g, b = (0.64, 0.48, 0.16) if pat else (0.10, 0.09, 0.09)
                elif d_box > 0.82:
                    r, g, b = 0.075, 0.072, 0.080
                elif d_box > 0.77:
                    r, g, b = 0.62, 0.47, 0.15
                elif d_box > 0.72:
                    r, g, b = 0.26, 0.055, 0.058
                else:
                    # Field w/ corner florets & ornate central diamond medallion
                    r, g, b = 0.28, 0.060, 0.062
                    # Subtle field damask motif
                    if (int(nx * 24) + int(ny * 18)) % 4 == 0 and ((x % 9 < 2) or (y % 9 < 2)):
                        r, g, b = 0.34, 0.085, 0.080
                    # Corner medallions
                    if dx > 0.52 and dy > 0.52:
                        r, g, b = 0.58, 0.44, 0.15 if (dx + dy) < 1.24 else 0.09
                    # Central stepped diamond medallion
                    if d_dia < 0.52:
                        r, g, b = 0.62, 0.47, 0.16
                    if d_dia < 0.44:
                        r, g, b = 0.08, 0.08, 0.09
                    if d_dia < 0.32:
                        r, g, b = 0.25, 0.055, 0.058
                    if d_dia < 0.18:
                        r, g, b = 0.66, 0.50, 0.18
                    if d_dia < 0.07:
                        r, g, b = 0.09, 0.08, 0.09
                idx = base + x * 4
                buf[idx] = max(0.02, min(0.95, r + weave))
                buf[idx + 1] = max(0.02, min(0.95, g + weave))
                buf[idx + 2] = max(0.02, min(0.95, b + weave))
                buf[idx + 3] = 1.0

    make_packed_image_mat("CQE_Rug_Mat", "CQE_Rug_Tex", 512, 384, draw_rug, roughness=0.92, bump=0.14)

    # Packed RGBA Texture 4: Painterly Golden-Hour Collegiate Gothic Purdue Campus Oil Landscape!
    def draw_painting(buf, w, h, rect, _bm):
        for y in range(h):
            ny = y / h
            base = y * w * 4
            for x in range(w):
                nx = x / w
                # Subtle oil canvas brushstroke weave
                brush = 0.018 * math.sin(x * 0.42 + math.sin(y * 0.15) * 2.5) + 0.010 * math.cos(y * 0.65)
                if ny >= 0.36:
                    # Golden-hour Indiana sky gradient (warm amber horizon -> soft cerulean zenith)
                    t = (ny - 0.36) / 0.64
                    r = 0.78 * (1 - t) + 0.20 * t
                    g = 0.58 * (1 - t) + 0.36 * t
                    b = 0.38 * (1 - t) + 0.62 * t
                    # Soft painterly sunlit clouds
                    c1 = math.exp(-((nx - 0.28) ** 2 / 0.045 + (ny - 0.76) ** 2 / 0.008))
                    c2 = math.exp(-((nx - 0.72) ** 2 / 0.055 + (ny - 0.80) ** 2 / 0.010))
                    c3 = math.exp(-((nx - 0.50) ** 2 / 0.090 + (ny - 0.64) ** 2 / 0.006)) * 0.6
                    cl = min(1.0, (c1 + c2 + c3) * (0.75 + 0.25 * math.sin(nx * 35 + ny * 20)))
                    r = r * (1 - cl * 0.65) + 0.96 * cl * 0.65
                    g = g * (1 - cl * 0.65) + 0.88 * cl * 0.65
                    b = b * (1 - cl * 0.65) + 0.76 * cl * 0.65
                else:
                    # Sun-dappled autumn campus lawn + perspective limestone walkway
                    t = ny / 0.36
                    r = 0.11 + 0.12 * t
                    g = 0.20 + 0.16 * t
                    b = 0.07 + 0.05 * t
                    # Curved central flagstone campus walk widening toward foreground
                    walk_hw = 0.04 + 0.16 * (1.0 - t) ** 1.4
                    if abs(nx - 0.50) < walk_hw:
                        r, g, b = 0.58 + 0.05 * math.sin(y * 0.8), 0.54, 0.45
                # Collegiate Gothic brick hall silhouette w/ 3 pitched gables, slate roofs, 4 chimneys & glowing windows
                in_hall = False
                if 0.18 <= nx <= 0.82 and 0.34 <= ny <= 0.56:
                    in_hall = True
                    r, g, b = 0.36, 0.13, 0.08
                    # Limestone base plinth & frieze band
                    if ny < 0.375 or (0.48 <= ny <= 0.498):
                        r, g, b = 0.68, 0.63, 0.53
                # Steep slate roof + central & side gables
                roof_y = 0.56 + 0.09 * (1.0 - abs(nx - 0.50) / 0.34) if 0.17 <= nx <= 0.83 else 0.0
                if 0.17 <= nx <= 0.83 and 0.55 <= ny <= 0.65:
                    in_hall = True
                    r, g, b = 0.14, 0.12, 0.11
                for gx, ghw, gpk in ((0.50, 0.11, 0.75), (0.26, 0.07, 0.68), (0.74, 0.07, 0.68)):
                    if abs(nx - gx) <= ghw and 0.34 <= ny <= gpk:
                        gy_lim = gpk - (gpk - 0.55) * (abs(nx - gx) / ghw)
                        if ny <= gy_lim:
                            in_hall = True
                            if abs(ny - gy_lim) < 0.012 or abs(abs(nx - gx) - ghw) < 0.008:
                                r, g, b = 0.72, 0.66, 0.56  # Limestone verge & quoins
                            else:
                                r, g, b = 0.40, 0.15, 0.09
                # 4 Tall brick chimneys w/ limestone caps
                for chx in (0.19, 0.41, 0.59, 0.81):
                    if abs(nx - chx) < 0.014 and 0.60 <= ny <= 0.77:
                        r, g, b = (0.72, 0.67, 0.57) if ny > 0.75 else (0.38, 0.14, 0.09)
                # Warm sunlit golden windows & arched Tudor entrance portal
                if in_hall and 0.39 <= ny <= 0.54:
                    if abs(nx - 0.50) < 0.028 and ny < 0.46:
                        r, g, b = 0.74, 0.68, 0.58 if ny > 0.43 else 0.16
                    else:
                        wx = (nx - 0.18) * 16.0
                        wy = (ny - 0.39) * 18.0
                        if 0.25 < (wx % 1.0) < 0.72 and 0.22 < (wy % 1.0) < 0.78:
                            r, g, b = 0.88, 0.74, 0.44  # Warm golden interior glow!
                # Layered painterly autumn oak & maple trees framing left & right edges
                for tx, ty, rx, ry, cr, cg, cb in (
                    (0.08, 0.50, 0.13, 0.22, 0.54, 0.22, 0.06), (0.15, 0.44, 0.09, 0.14, 0.72, 0.42, 0.09),
                    (0.92, 0.52, 0.14, 0.24, 0.62, 0.28, 0.07), (0.84, 0.45, 0.09, 0.15, 0.28, 0.36, 0.10),
                ):
                    d_t = ((nx - tx) / rx) ** 2 + ((ny - ty) / ry) ** 2
                    d_t += 0.18 * math.sin(nx * 45 + ny * 38)
                    if d_t < 1.0:
                        lit = 0.78 + 0.32 * (ny - ty + ry) / (2 * ry)
                        r, g, b = cr * lit, cg * lit, cb * lit
                idx = base + x * 4
                buf[idx] = max(0.02, min(0.96, r + brush))
                buf[idx + 1] = max(0.02, min(0.96, g + brush))
                buf[idx + 2] = max(0.02, min(0.96, b + brush))
                buf[idx + 3] = 1.0

    make_packed_image_mat("CQE_Painting_Mat", "CQE_Painting_Tex", 512, 340, draw_painting, roughness=0.46, bump=0.06)

    # Packed RGBA Texture 5: Stocked Snack & Beverage Vending Machine Front (replaces blown-out white box!)
    def draw_vending(buf, w, h, rect, blend_mask):
        rect(0, 0, 1, 1, 0.055, 0.058, 0.065)
        # Top Purdue Gold & Black header marquee
        rect(0.05, 0.88, 0.95, 0.96, 0.10, 0.09, 0.08)
        m_hd = render_gdi_serif_mask(w, h, [("REFRESHMENTS", 0.04, 0.12, 32, True)])
        blend_mask(m_hd, 0.86, 0.70, 0.26, strength=0.95)
        # Recessed dark glass showcase window (left 72%) + keypad/coin panel (right 22%)
        rect(0.06, 0.24, 0.74, 0.86, 0.10, 0.12, 0.14)
        # 5 illuminated product shelves stocked with colorful drinks & snacks
        shelf_cols = [
            [(0.72, 0.10, 0.10), (0.10, 0.32, 0.72), (0.12, 0.52, 0.22), (0.82, 0.62, 0.14), (0.70, 0.12, 0.12)],
            [(0.14, 0.42, 0.78), (0.14, 0.42, 0.78), (0.76, 0.42, 0.10), (0.16, 0.56, 0.26), (0.78, 0.18, 0.14)],
            [(0.82, 0.68, 0.18), (0.72, 0.14, 0.12), (0.18, 0.48, 0.22), (0.16, 0.34, 0.68), (0.80, 0.46, 0.12)],
            [(0.68, 0.12, 0.18), (0.84, 0.64, 0.16), (0.20, 0.26, 0.48), (0.74, 0.28, 0.12), (0.22, 0.54, 0.32)],
            [(0.18, 0.46, 0.74), (0.76, 0.16, 0.14), (0.80, 0.62, 0.18), (0.24, 0.52, 0.20), (0.64, 0.16, 0.46)],
        ]
        for si in range(5):
            sy = 0.27 + si * 0.118
            rect(0.08, sy, 0.72, sy + 0.018, 0.72, 0.74, 0.76)  # Bright shelf rail
            for ci, (cr, cg, cb) in enumerate(shelf_cols[si]):
                cx0 = 0.095 + ci * 0.122
                rect(cx0, sy + 0.022, cx0 + 0.095, sy + 0.098, cr, cg, cb)
                rect(cx0 + 0.015, sy + 0.052, cx0 + 0.080, sy + 0.072, 0.92, 0.90, 0.86)  # Product label band
        # Right control bezel: LED display, keypad, card reader & bill acceptor
        rect(0.77, 0.40, 0.94, 0.84, 0.08, 0.085, 0.095)
        rect(0.79, 0.76, 0.92, 0.81, 0.08, 0.38, 0.18)   # Green LED readout
        rect(0.79, 0.62, 0.92, 0.72, 0.20, 0.22, 0.25)   # Keypad grid
        rect(0.80, 0.48, 0.91, 0.56, 0.12, 0.34, 0.62)   # Tap-to-pay reader
        # Lower dark recessed pickup chute
        rect(0.10, 0.06, 0.72, 0.20, 0.03, 0.03, 0.035)
        rect(0.12, 0.16, 0.70, 0.18, 0.35, 0.36, 0.38)

    make_packed_image_mat("CQE_Vending_Mat", "CQE_Vending_Tex", 512, 768, draw_vending, roughness=0.26, emission_strength=0.35)


# ---------------------------------------------------------------------------
# MeshBuilder with World-Scale Planar Meter UVs + Zero-Overlap Punched Openings
# ---------------------------------------------------------------------------
class MeshBuilder:
    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []
        self.f_mats = []
        self.f_uvs = {}
        self.mat_idx = {}
        self.mat_list = []

    def _mid(self, mat_name):
        if mat_name not in self.mat_idx:
            self.mat_idx[mat_name] = len(self.mat_list)
            self.mat_list.append(MATS[mat_name])
        return self.mat_idx[mat_name]

    def quad(self, p0, p1, p2, p3, mat_name, uvs=None):
        mi = self._mid(mat_name)
        k = len(self.verts)
        self.verts.extend([uvz(*p0), uvz(*p1), uvz(*p2), uvz(*p3)])
        fi = len(self.faces)
        self.faces.append((k, k + 1, k + 2, k + 3))
        self.f_mats.append(mi)
        if uvs is not None:
            self.f_uvs[fi] = uvs

    def tri(self, p0, p1, p2, mat_name):
        mi = self._mid(mat_name)
        k = len(self.verts)
        self.verts.extend([uvz(*p0), uvz(*p1), uvz(*p2)])
        self.faces.append((k, k + 1, k + 2))
        self.f_mats.append(mi)

    def box(self, u0, u1, v0, v1, z0, z1, mat_name):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        mi = self._mid(mat_name)
        k = len(self.verts)
        corners = [
            (u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
            (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1),
        ]
        self.verts.extend(uvz(*c) for c in corners)
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)):
            self.faces.append(tuple(k + i for i in f))
            self.f_mats.append(mi)

    def cylinder(self, uc, vc, z0, z1, r, mat_name, segs=14):
        mi = self._mid(mat_name)
        k = len(self.verts)
        for z in (z0, z1):
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                self.verts.append(uvz(uc + r * math.cos(a), vc + r * math.sin(a), z))
        for i in range(segs):
            ni = (i + 1) % segs
            self.faces.append((k + i, k + ni, k + segs + ni, k + segs + i))
            self.f_mats.append(mi)
        self.faces.append(tuple(k + i for i in range(segs - 1, -1, -1)))
        self.f_mats.append(mi)
        self.faces.append(tuple(k + segs + i for i in range(segs)))
        self.f_mats.append(mi)

    def frustum(self, uc, vc, z0, z1, r0, r1, mat_name, segs=14):
        mi = self._mid(mat_name)
        k = len(self.verts)
        for z, r in ((z0, r0), (z1, r1)):
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                self.verts.append(uvz(uc + r * math.cos(a), vc + r * math.sin(a), z))
        for i in range(segs):
            ni = (i + 1) % segs
            self.faces.append((k + i, k + ni, k + segs + ni, k + segs + i))
            self.f_mats.append(mi)
        self.faces.append(tuple(k + i for i in range(segs - 1, -1, -1)))
        self.f_mats.append(mi)
        self.faces.append(tuple(k + segs + i for i in range(segs)))
        self.f_mats.append(mi)

    def sphere(self, uc, vc, zc, r, mat_name, segs=12, rings=8, rz_scale=1.0):
        mi = self._mid(mat_name)
        k_bot = len(self.verts)
        self.verts.append(uvz(uc, vc, zc - r * rz_scale))
        ring_starts = []
        for ri in range(1, rings):
            phi = -0.5 * math.pi + math.pi * ri / rings
            cp, sp = math.cos(phi), math.sin(phi)
            rs = len(self.verts)
            ring_starts.append(rs)
            for si in range(segs):
                a = 2.0 * math.pi * si / segs
                self.verts.append(uvz(uc + r * cp * math.cos(a), vc + r * cp * math.sin(a), zc + r * rz_scale * sp))
        k_top = len(self.verts)
        self.verts.append(uvz(uc, vc, zc + r * rz_scale))
        r0 = ring_starts[0]
        for si in range(segs):
            ns = (si + 1) % segs
            self.faces.append((k_bot, r0 + ns, r0 + si))
            self.f_mats.append(mi)
        for ri in range(len(ring_starts) - 1):
            ra, rb = ring_starts[ri], ring_starts[ri + 1]
            for si in range(segs):
                ns = (si + 1) % segs
                self.faces.append((ra + si, ra + ns, rb + ns, rb + si))
                self.f_mats.append(mi)
        rl = ring_starts[-1]
        for si in range(segs):
            ns = (si + 1) % segs
            self.faces.append((rl + si, rl + ns, k_top))
            self.f_mats.append(mi)

    def strut(self, p0, p1, r, mat_name, segs=8):
        v0 = Vector(p0); v1 = Vector(p1)
        axis = v1 - v0
        L = axis.length
        if L < 1e-4:
            return
        d = axis / L
        ref = Vector((0.0, 0.0, 1.0)) if abs(d.z) < 0.92 else Vector((1.0, 0.0, 0.0))
        t1 = d.cross(ref).normalized()
        t2 = d.cross(t1).normalized()
        mi = self._mid(mat_name)
        k = len(self.verts)
        for end_v in (v0, v1):
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                p = end_v + (t1 * math.cos(a) + t2 * math.sin(a)) * r
                self.verts.append(uvz(p.x, p.y, p.z))
        for i in range(segs):
            ni = (i + 1) % segs
            self.faces.append((k + i, k + ni, k + segs + ni, k + segs + i))
            self.f_mats.append(mi)
        self.faces.append(tuple(k + i for i in range(segs - 1, -1, -1)))
        self.f_mats.append(mi)
        self.faces.append(tuple(k + segs + i for i in range(segs)))
        self.f_mats.append(mi)

    def rot_box(self, uc, vc, du0, du1, dv0, dv1, z0, z1, yaw_deg, mat_name, tilt_dv=0.0, taper_u=0.0):
        rad = math.radians(yaw_deg)
        c, s = math.cos(rad), math.sin(rad)
        def loc(du, dv, z):
            return uvz(uc + du * c - dv * s, vc + du * s + dv * c, z)
        mi = self._mid(mat_name)
        k = len(self.verts)
        corners = [
            loc(du0, dv0, z0), loc(du1, dv0, z0), loc(du1, dv1, z0), loc(du0, dv1, z0),
            loc(du0 + taper_u, dv0 + tilt_dv, z1), loc(du1 - taper_u, dv0 + tilt_dv, z1),
            loc(du1 - taper_u, dv1 + tilt_dv, z1), loc(du0 + taper_u, dv1 + tilt_dv, z1),
        ]
        self.verts.extend(corners)
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)):
            self.faces.append(tuple(k + i for i in f))
            self.f_mats.append(mi)

    def wall_u(self, u0, u1, v0, v1, z0, z1, mat_name, openings=None):
        if not openings:
            self.box(u0, u1, v0, v1, z0, z1, mat_name)
            return
        us = sorted(set([u0, u1] + [x for o in openings for x in (max(u0, o[0]), min(u1, o[1]))]))
        for i in range(len(us) - 1):
            a, b = us[i], us[i + 1]
            if b - a < 1e-4:
                continue
            mid = 0.5 * (a + b)
            cuts = sorted((max(z0, o[2]), min(z1, o[3])) for o in openings if o[0] < mid < o[1] and o[3] > z0 and o[2] < z1)
            cur = z0
            for c0, c1 in cuts:
                if c0 > cur + 1e-4:
                    self.box(a, b, v0, v1, cur, c0, mat_name)
                cur = max(cur, c1)
            if cur < z1 - 1e-4:
                self.box(a, b, v0, v1, cur, z1, mat_name)

    def wall_v(self, u0, u1, v0, v1, z0, z1, mat_name, openings=None):
        if not openings:
            self.box(u0, u1, v0, v1, z0, z1, mat_name)
            return
        vs = sorted(set([v0, v1] + [x for o in openings for x in (max(v0, o[0]), min(v1, o[1]))]))
        for i in range(len(vs) - 1):
            a, b = vs[i], vs[i + 1]
            if b - a < 1e-4:
                continue
            mid = 0.5 * (a + b)
            cuts = sorted((max(z0, o[2]), min(z1, o[3])) for o in openings if o[0] < mid < o[1] and o[3] > z0 and o[2] < z1)
            cur = z0
            for c0, c1 in cuts:
                if c0 > cur + 1e-4:
                    self.box(u0, u1, a, b, cur, c0, mat_name)
                cur = max(cur, c1)
            if cur < z1 - 1e-4:
                self.box(u0, u1, a, b, cur, z1, mat_name)

    def window_v(self, u_mid, v0, v1, z0, z1, cols=1, rows=2, outward=1,
                 quoined=False, coupled=False, interior_wrap=True, wrap_depth=0.268):
        """Punched Collegiate Gothic window along V (East/West facade) w/ optional quoins & finished interior reveal."""
        v0_o, v1_o, z0_o, z1_o = v0, v1, z0, z1
        v0 += 0.010; v1 -= 0.010; z0 += 0.010; z1 -= 0.010
        ft = 0.044; hd = 0.065
        u0, u1 = u_mid - hd, u_mid + hd
        self.box(u0, u1, v0, v0 + ft, z0, z1, "CQE_Bronze_Trim")
        self.box(u0, u1, v1 - ft, v1, z0, z1, "CQE_Bronze_Trim")
        self.box(u0, u1, v0 + ft + 0.002, v1 - ft - 0.002, z0, z0 + ft, "CQE_Bronze_Trim")
        self.box(u0, u1, v0 + ft + 0.002, v1 - ft - 0.002, z1 - ft, z1, "CQE_Bronze_Trim")
        if coupled:
            vm = 0.5 * (v0_o + v1_o)
            # Central Indiana limestone mullion pier splitting coupled double window (strictly inside bronze frame -> 0 SAT!)
            mu0 = u_mid + outward * 0.03
            mu1 = u_mid + outward * 0.21
            self.box(min(mu0, mu1), max(mu0, mu1), vm - 0.085, vm + 0.085, z0_o + 0.058, z1_o - 0.058, "CQE_Limestone")
            for sv0, sv1 in ((v0 + ft + 0.002, vm - 0.090), (vm + 0.090, v1 - ft - 0.002)):
                for ri in range(1, rows):
                    mz = z0 + (z1 - z0) * ri / rows
                    self.box(u0 + 0.014, u1 - 0.014, sv0, sv1, mz - 0.014, mz + 0.014, "CQE_Bronze_Trim")
                self.box(u_mid - 0.006, u_mid + 0.006, sv0 + 0.002, sv1 - 0.002, z0 + ft + 0.004, z1 - ft - 0.004, "CQE_Glass_Clear")
        else:
            for ci in range(1, cols):
                mv = v0 + (v1 - v0) * ci / cols
                self.box(u0 + 0.008, u1 - 0.008, mv - 0.018, mv + 0.018, z0 + ft + 0.002, z1 - ft - 0.002, "CQE_Bronze_Trim")
            for ri in range(1, rows):
                mz = z0 + (z1 - z0) * ri / rows
                self.box(u0 + 0.014, u1 - 0.014, v0 + ft + 0.002, v1 - ft - 0.002, mz - 0.014, mz + 0.014, "CQE_Bronze_Trim")
            self.box(u_mid - 0.006, u_mid + 0.006, v0 + ft + 0.004, v1 - ft - 0.004, z0 + ft + 0.004, z1 - ft - 0.004, "CQE_Glass_Clear")
        # Exterior Indiana limestone sill, lintel & optional bold alternating Collegiate Gothic quoined surround!
        su0, su1 = u_mid + outward * 0.196, u_mid + outward * 0.285
        sua, sub = min(su0, su1), max(su0, su1)
        pad = 0.20 if quoined else 0.10
        self.box(sua, sub, v0_o - pad, v1_o + pad, z0_o - 0.13, z0_o - 0.012, "CQE_Limestone")
        self.box(sua, sub, v0_o - pad, v1_o + pad, z1_o + 0.012, z1_o + 0.17, "CQE_Limestone")
        if quoined:
            qu0, qu1 = u_mid + outward * 0.196, u_mid + outward * 0.250
            qua, qub = min(qu0, qu1), max(qu0, qu1)
            n_q = max(3, int((z1_o - z0_o) / 0.34))
            qh = (z1_o - z0_o) / n_q
            for qi in range(n_q):
                qw = 0.22 if qi % 2 == 0 else 0.13
                qz0 = z0_o + qi * qh + 0.006
                qz1 = z0_o + (qi + 1) * qh - 0.006
                self.box(qua, qub, v0_o - qw, v0_o - 0.006, qz0, qz1, "CQE_Limestone")
                self.box(qua, qub, v1_o + 0.006, v1_o + qw, qz0, qz1, "CQE_Limestone")
        if interior_wrap:
            inw = -outward
            iu0 = u_mid + inw * (hd + 0.004)
            iu1 = u_mid + inw * wrap_depth
            iua, iub = min(iu0, iu1), max(iu0, iu1)
            self.box(iua, iub, v0_o + 0.006, v0_o + 0.036, z0_o + 0.036, z1_o - 0.036, "CQE_Plaster_White")
            self.box(iua, iub, v1_o - 0.036, v1_o - 0.006, z0_o + 0.036, z1_o - 0.036, "CQE_Plaster_White")
            self.box(iua, iub, v0_o + 0.006, v1_o - 0.006, z1_o - 0.034, z1_o - 0.006, "CQE_Plaster_White")
            su_in = u_mid + inw * (wrap_depth + 0.036)
            self.box(min(iu0, su_in), max(iu0, su_in), v0_o - 0.05, v1_o + 0.05, z0_o + 0.006, z0_o + 0.034, "CQE_Oak_Dark")
            cu0 = u_mid + inw * (wrap_depth + 0.004)
            cu1 = u_mid + inw * (wrap_depth + 0.026)
            cua, cub = min(cu0, cu1), max(cu0, cu1)
            self.box(cua, cub, v0_o - 0.05, v0_o + 0.02, z0_o + 0.036, z1_o - 0.038, "CQE_Oak_Dark")
            self.box(cua, cub, v1_o - 0.02, v1_o + 0.05, z0_o + 0.036, z1_o - 0.038, "CQE_Oak_Dark")
            self.box(cua, cub, v0_o - 0.05, v1_o + 0.05, z1_o - 0.034, z1_o + 0.06, "CQE_Oak_Dark")

    def window_u(self, u0, u1, v_mid, z0, z1, cols=1, rows=2, outward=1,
                 quoined=False, coupled=False, interior_wrap=True, wrap_depth=0.268):
        """Punched Collegiate Gothic window along U (North/South gable end) w/ quoins & interior reveal."""
        u0_o, u1_o, z0_o, z1_o = u0, u1, z0, z1
        u0 += 0.010; u1 -= 0.010; z0 += 0.010; z1 -= 0.010
        ft = 0.044; hd = 0.065
        v0, v1 = v_mid - hd, v_mid + hd
        self.box(u0, u0 + ft, v0, v1, z0, z1, "CQE_Bronze_Trim")
        self.box(u1 - ft, u1, v0, v1, z0, z1, "CQE_Bronze_Trim")
        self.box(u0 + ft + 0.002, u1 - ft - 0.002, v0, v1, z0, z0 + ft, "CQE_Bronze_Trim")
        self.box(u0 + ft + 0.002, u1 - ft - 0.002, v0, v1, z1 - ft, z1, "CQE_Bronze_Trim")
        if coupled:
            um = 0.5 * (u0_o + u1_o)
            mv0, mv1 = v_mid + outward * 0.03, v_mid + outward * 0.21
            self.box(um - 0.085, um + 0.085, min(mv0, mv1), max(mv0, mv1), z0_o + 0.058, z1_o - 0.058, "CQE_Limestone")
            for su0, su1 in ((u0 + ft + 0.002, um - 0.090), (um + 0.090, u1 - ft - 0.002)):
                for ri in range(1, rows):
                    mz = z0 + (z1 - z0) * ri / rows
                    self.box(su0, su1, v0 + 0.014, v1 - 0.014, mz - 0.014, mz + 0.014, "CQE_Bronze_Trim")
                self.box(su0 + 0.002, su1 - 0.002, v_mid - 0.006, v_mid + 0.006, z0 + ft + 0.004, z1 - ft - 0.004, "CQE_Glass_Clear")
        else:
            for ci in range(1, cols):
                mu = u0 + (u1 - u0) * ci / cols
                self.box(mu - 0.018, mu + 0.018, v0 + 0.008, v1 - 0.008, z0 + ft + 0.002, z1 - ft - 0.002, "CQE_Bronze_Trim")
            for ri in range(1, rows):
                mz = z0 + (z1 - z0) * ri / rows
                self.box(u0 + ft + 0.002, u1 - ft - 0.002, v0 + 0.014, v1 - 0.014, mz - 0.014, mz + 0.014, "CQE_Bronze_Trim")
            self.box(u0 + ft + 0.004, u1 - ft - 0.004, v_mid - 0.006, v_mid + 0.006, z0 + ft + 0.004, z1 - ft - 0.004, "CQE_Glass_Clear")
        sv0, sv1 = v_mid + outward * 0.196, v_mid + outward * 0.285
        sva, svb = min(sv0, sv1), max(sv0, sv1)
        pad = 0.20 if quoined else 0.10
        self.box(u0_o - pad, u1_o + pad, sva, svb, z0_o - 0.13, z0_o - 0.012, "CQE_Limestone")
        self.box(u0_o - pad, u1_o + pad, sva, svb, z1_o + 0.012, z1_o + 0.17, "CQE_Limestone")
        if quoined:
            qv0, qv1 = v_mid + outward * 0.196, v_mid + outward * 0.250
            qva, qvb = min(qv0, qv1), max(qv0, qv1)
            n_q = max(3, int((z1_o - z0_o) / 0.34))
            qh = (z1_o - z0_o) / n_q
            for qi in range(n_q):
                qw = 0.22 if qi % 2 == 0 else 0.13
                qz0 = z0_o + qi * qh + 0.006
                qz1 = z0_o + (qi + 1) * qh - 0.006
                self.box(u0_o - qw, u0_o - 0.006, qva, qvb, qz0, qz1, "CQE_Limestone")
                self.box(u1_o + 0.006, u1_o + qw, qva, qvb, qz0, qz1, "CQE_Limestone")
        if interior_wrap:
            inw = -outward
            iv0 = v_mid + inw * (hd + 0.004)
            iv1 = v_mid + inw * wrap_depth
            iva, ivb = min(iv0, iv1), max(iv0, iv1)
            self.box(u0_o + 0.006, u0_o + 0.036, iva, ivb, z0_o + 0.036, z1_o - 0.036, "CQE_Plaster_White")
            self.box(u1_o - 0.036, u1_o - 0.006, iva, ivb, z0_o + 0.036, z1_o - 0.036, "CQE_Plaster_White")
            self.box(u0_o + 0.006, u1_o - 0.006, iva, ivb, z1_o - 0.034, z1_o - 0.006, "CQE_Plaster_White")
            sv_in = v_mid + inw * (wrap_depth + 0.036)
            self.box(u0_o - 0.05, u1_o + 0.05, min(iv0, sv_in), max(iv0, sv_in), z0_o + 0.006, z0_o + 0.034, "CQE_Oak_Dark")
            cv0 = v_mid + inw * (wrap_depth + 0.004)
            cv1 = v_mid + inw * (wrap_depth + 0.026)
            cva, cvb = min(cv0, cv1), max(cv0, cv1)
            self.box(u0_o - 0.05, u0_o + 0.02, cva, cvb, z0_o + 0.036, z1_o - 0.038, "CQE_Oak_Dark")
            self.box(u1_o - 0.02, u1_o + 0.05, cva, cvb, z0_o + 0.036, z1_o - 0.038, "CQE_Oak_Dark")
            self.box(u0_o - 0.05, u1_o + 0.05, cva, cvb, z1_o - 0.034, z1_o + 0.06, "CQE_Oak_Dark")

    def build_object(self, col, root):
        mesh = bpy.data.meshes.new(self.name + "_mesh")
        mesh.from_pydata(self.verts, [], self.faces)
        for m in self.mat_list:
            mesh.materials.append(m)
        mesh.update()
        for poly, mi in zip(mesh.polygons, self.f_mats):
            poly.material_index = mi
        uv_layer = mesh.uv_layers.new(name="UVMap")
        verts = mesh.vertices
        for fi, poly in enumerate(mesh.polygons):
            if fi in self.f_uvs:
                for li, uv in zip(poly.loop_indices, self.f_uvs[fi]):
                    uv_layer.data[li].uv = uv
            else:
                n_w = poly.normal
                nu = n_w.x * CT + n_w.y * ST
                nv = -n_w.x * ST + n_w.y * CT
                nz = n_w.z
                if abs(nz) > 0.82:
                    for li in poly.loop_indices:
                        co = verts[mesh.loops[li].vertex_index].co
                        pu = (co.x - CX) * CT + (co.y - CY) * ST
                        pv = -(co.x - CX) * ST + (co.y - CY) * CT
                        uv_layer.data[li].uv = (pu, pv)
                else:
                    hl = math.hypot(nu, nv)
                    if hl < 1e-6:
                        tu, tv = 1.0, 0.0
                    else:
                        tu, tv = -nv / hl, nu / hl
                    su, sv, sz = -tv * nz, tu * nz, hl
                    for li in poly.loop_indices:
                        co = verts[mesh.loops[li].vertex_index].co
                        pu = (co.x - CX) * CT + (co.y - CY) * ST
                        pv = -(co.x - CX) * ST + (co.y - CY) * CT
                        uv_layer.data[li].uv = (pu * tu + pv * tv, pu * su + pv * sv + co.z * sz)
        obj = bpy.data.objects.new(self.name, mesh)
        col.objects.link(obj)
        obj.parent = root
        return obj


def _loc_uv(uc, vc, du, dv, yaw_deg):
    rad = math.radians(yaw_deg)
    c, s = math.cos(rad), math.sin(rad)
    return (uc + du * c - dv * s, vc + du * s + dv * c)


def add_corner_quoins(trim, u_corner, v_corner, z0, z1, su, sv):
    """Alternating long-and-short Collegiate Gothic Indiana limestone corner quoins (0 coplanar!)."""
    n_q = int((z1 - z0) / 0.36)
    qh = (z1 - z0) / n_q
    t = 0.042
    for qi in range(n_q):
        qz0 = z0 + qi * qh + 0.006
        qz1 = z0 + (qi + 1) * qh - 0.006
        lu = 0.42 if qi % 2 == 0 else 0.24
        lv = 0.24 if qi % 2 == 0 else 0.42
        # Face along U (strictly proud along sv by 4mm)
        va, vb = (v_corner + 0.004, v_corner + t) if sv > 0 else (v_corner - t, v_corner - 0.004)
        ua, ub = (u_corner - lu, u_corner + t) if su > 0 else (u_corner - t, u_corner + lu)
        trim.box(ua, ub, va, vb, qz0, qz1, "CQE_Limestone")
        # Face along V (strictly proud along su by 4mm, stopping before corner face to avoid overlap!)
        ua2, ub2 = (u_corner + 0.004, u_corner + t) if su > 0 else (u_corner - t, u_corner - 0.004)
        va2, vb2 = (v_corner - lv, v_corner - 0.002) if sv > 0 else (v_corner + 0.002, v_corner + lv)
        trim.box(ua2, ub2, va2, vb2, qz0, qz1, "CQE_Limestone")


# ---------------------------------------------------------------------------
# Exterior Collegiate Gothic Shell, Carved Portals, Roof, Dormers & Chimneys
# ---------------------------------------------------------------------------
def add_open_cage_lantern(trim, u, v, z_top, outward_u=0, outward_v=0):
    """Ornate Collegiate Gothic open-cage hanging wrought-iron entrance lantern w/ scroll bracket & warm inner bulb."""
    # Wall mounting backplate & horizontal scroll arm
    if outward_u != 0:
        u_w = u - outward_u * 0.22
        trim.box(min(u_w, u_w + outward_u * 0.03), max(u_w, u_w + outward_u * 0.03), v - 0.055, v + 0.055, z_top - 0.14, z_top + 0.10, "CQE_Wrought_Iron")
        trim.strut((u_w, v, z_top + 0.04), (u, v, z_top + 0.04), 0.014, "CQE_Wrought_Iron", segs=8)
        trim.strut((u_w, v, z_top - 0.10), (u - outward_u * 0.08, v, z_top + 0.03), 0.011, "CQE_Wrought_Iron", segs=6)
    else:
        v_w = v - outward_v * 0.22
        trim.box(u - 0.055, u + 0.055, min(v_w, v_w + outward_v * 0.03), max(v_w, v_w + outward_v * 0.03), z_top - 0.14, z_top + 0.10, "CQE_Wrought_Iron")
        trim.strut((u, v_w, z_top + 0.04), (u, v, z_top + 0.04), 0.014, "CQE_Wrought_Iron", segs=8)
        trim.strut((u, v_w, z_top - 0.10), (u, v - outward_v * 0.08, z_top + 0.03), 0.011, "CQE_Wrought_Iron", segs=6)
    # Suspension stem, pyramidal roof cap, bottom finial, 4 slender corner cage bars & glowing inner bulb
    trim.cylinder(u, v, z_top - 0.06, z_top + 0.05, 0.012, "CQE_Wrought_Iron", segs=8)
    trim.frustum(u, v, z_top - 0.16, z_top - 0.06, 0.14, 0.025, "CQE_Wrought_Iron", segs=4)
    z_bot = z_top - 0.44
    trim.frustum(u, v, z_bot - 0.06, z_bot, 0.02, 0.10, "CQE_Wrought_Iron", segs=4)
    for su in (-0.082, 0.082):
        for sv in (-0.082, 0.082):
            trim.strut((u + su * 1.15, v + sv * 1.15, z_top - 0.16), (u + su * 0.85, v + sv * 0.85, z_bot), 0.009, "CQE_Wrought_Iron", segs=6)
    # Horizontal cage rings
    for zr, rr in ((z_top - 0.17, 0.095), (z_bot + 0.01, 0.072)):
        trim.box(u - rr, u + rr, v - rr, v - rr + 0.014, zr - 0.008, zr + 0.008, "CQE_Wrought_Iron")
        trim.box(u - rr, u + rr, v + rr - 0.014, v + rr, zr - 0.008, zr + 0.008, "CQE_Wrought_Iron")
        trim.box(u - rr, u - rr + 0.014, v - rr + 0.016, v + rr - 0.016, zr - 0.008, zr + 0.008, "CQE_Wrought_Iron")
        trim.box(u + rr - 0.014, u + rr, v - rr + 0.016, v + rr - 0.016, zr - 0.008, zr + 0.008, "CQE_Wrought_Iron")
    # Warm glowing lantern bulb inside open cage
    trim.cylinder(u, v, z_bot + 0.06, z_top - 0.21, 0.044, "CQE_Lamp_Glow", segs=10)


def add_round_arch_head_v(trim, glz, u_mid, vc, r_in, z_spring, outward=1):
    """Authentic Collegiate Gothic semicircular limestone arch head + glazed lunette fanlight along V."""
    n_seg = 10
    u_st0 = u_mid + outward * 0.08
    u_st1 = u_mid + outward * 0.255
    ua_s, ub_s = min(u_st0, u_st1), max(u_st0, u_st1)
    r_out = r_in + 0.18
    for i in range(n_seg):
        a0 = math.pi * i / n_seg
        a1 = math.pi * (i + 1) / n_seg
        v0i, z0i = vc - r_in * math.cos(a0), z_spring + r_in * math.sin(a0)
        v1i, z1i = vc - r_in * math.cos(a1), z_spring + r_in * math.sin(a1)
        v0o, z0o = vc - r_out * math.cos(a0), z_spring + r_out * math.sin(a0)
        v1o, z1o = vc - r_out * math.cos(a1), z_spring + r_out * math.sin(a1)
        # Carved Indiana limestone arch ring voussoir segment (0 SAT, strictly above lintel!)
        trim.strut((0.5 * (ua_s + ub_s), 0.5 * (v0i + v0o), 0.5 * (z0i + z0o)),
                   (0.5 * (ua_s + ub_s), 0.5 * (v1i + v1o), 0.5 * (z1i + z1o)), 0.095, "CQE_Limestone", segs=8)
        # Dark-bronze inner curved frame bar
        glz.strut((u_mid, v0i, z0i), (u_mid, v1i, z1i), 0.024, "CQE_Bronze_Trim", segs=6)
        # Glazed dark lunette triangle
        if outward > 0:
            glz.tri((u_mid + 0.015, vc, z_spring), (u_mid + 0.015, v1i, z1i), (u_mid + 0.015, v0i, z0i), "CQE_Screen_Dark")
        else:
            glz.tri((u_mid - 0.015, vc, z_spring), (u_mid - 0.015, v0i, z0i), (u_mid - 0.015, v1i, z1i), "CQE_Screen_Dark")


def add_round_arch_head_u(trim, glz, uc, v_mid, r_in, z_spring, outward=1):
    """Authentic Collegiate Gothic semicircular limestone arch head + glazed lunette fanlight along U."""
    n_seg = 10
    v_st0 = v_mid + outward * 0.08
    v_st1 = v_mid + outward * 0.255
    va_s, vb_s = min(v_st0, v_st1), max(v_st0, v_st1)
    r_out = r_in + 0.17
    for i in range(n_seg):
        a0 = math.pi * i / n_seg
        a1 = math.pi * (i + 1) / n_seg
        u0i, z0i = uc - r_in * math.cos(a0), z_spring + r_in * math.sin(a0)
        u1i, z1i = uc - r_in * math.cos(a1), z_spring + r_in * math.sin(a1)
        u0o, z0o = uc - r_out * math.cos(a0), z_spring + r_out * math.sin(a0)
        u1o, z1o = uc - r_out * math.cos(a1), z_spring + r_out * math.sin(a1)
        trim.strut((0.5 * (u0i + u0o), 0.5 * (va_s + vb_s), 0.5 * (z0i + z0o)),
                   (0.5 * (u1i + u1o), 0.5 * (va_s + vb_s), 0.5 * (z1i + z1o)), 0.092, "CQE_Limestone", segs=8)
        glz.strut((u0i, v_mid, z0i), (u1i, v_mid, z1i), 0.024, "CQE_Bronze_Trim", segs=6)
        if outward > 0:
            glz.tri((uc, v_mid + 0.015, z_spring), (u0i, v_mid + 0.015, z0i), (u1i, v_mid + 0.015, z1i), "CQE_Screen_Dark")
        else:
            glz.tri((uc, v_mid - 0.015, z_spring), (u1i, v_mid - 0.015, z1i), (u0i, v_mid - 0.015, z0i), "CQE_Screen_Dark")


def add_gable_wall_v(ext, trim, glz, u0, u1, v0, v1, z_eave, z_peak, outward=1, attic_win=None):
    """Punched brick gable triangle along V recessed cleanly beneath slate roof rake + round-arched attic window."""
    vc = 0.5 * (v0 + v1)
    hw = 0.5 * (v1 - v0)
    u_out = u1 if outward > 0 else u0
    # Recess brick slope 0.14 m below outer slate roof plane so ZERO brick triangles ever poke through roof rake!
    z_pk_b = z_peak - 0.14
    z_ev_b = z_eave - 0.06

    def v_lo(z): return vc - hw * max(0.0, (z_pk_b - z) / (z_pk_b - z_ev_b))
    def v_hi(z): return vc + hw * max(0.0, (z_pk_b - z) / (z_pk_b - z_ev_b))

    def trap_v(va_b, vb_b, va_t, vb_t, za, zb, mat):
        if outward > 0:
            ext.quad((u1, va_b, za), (u1, vb_b, za), (u1, vb_t, zb), (u1, va_t, zb), mat)
            ext.quad((u0, vb_b, za), (u0, va_b, za), (u0, va_t, zb), (u0, vb_t, zb), mat)
        else:
            ext.quad((u0, vb_b, za), (u0, va_b, za), (u0, va_t, zb), (u0, vb_t, zb), mat)
            ext.quad((u1, va_b, za), (u1, vb_b, za), (u1, vb_t, zb), (u1, va_t, zb), mat)
        ext.quad((u0, va_t, zb), (u1, va_t, zb), (u1, vb_t, zb), (u0, vb_t, zb), mat)
        ext.quad((u0, vb_b, za), (u1, vb_b, za), (u1, va_b, za), (u0, va_b, za), mat)
        ext.quad((u0, va_b, za), (u1, va_b, za), (u1, va_t, zb), (u0, va_t, zb), mat)
        ext.quad((u1, vb_b, za), (u0, vb_b, za), (u0, vb_t, zb), (u1, vb_t, zb), mat)

    zg = z_eave + 0.004
    if attic_win is None:
        if outward > 0:
            ext.tri((u1, v_lo(zg), zg), (u1, v_hi(zg), zg), (u1, vc, z_pk_b), "CQE_Brick_Red")
            ext.tri((u0, v_hi(zg), zg), (u0, v_lo(zg), zg), (u0, vc, z_pk_b), "CQE_Brick_Red")
        else:
            ext.tri((u0, v_hi(zg), zg), (u0, v_lo(zg), zg), (u0, vc, z_pk_b), "CQE_Brick_Red")
            ext.tri((u1, v_lo(zg), zg), (u1, v_hi(zg), zg), (u1, vc, z_pk_b), "CQE_Brick_Red")
    else:
        wa, wb, wz0, wz1, is_triple = attic_win
        trap_v(v_lo(zg), v_hi(zg), v_lo(wz0), v_hi(wz0), zg, wz0, "CQE_Brick_Red")
        trap_v(v_lo(wz0), wa, v_lo(wz1), wa, wz0 + 0.004, wz1, "CQE_Brick_Red")
        trap_v(wb, v_hi(wz0), wb, v_hi(wz1), wz0 + 0.004, wz1, "CQE_Brick_Red")
        if outward > 0:
            ext.tri((u1, v_lo(wz1), wz1 + 0.004), (u1, v_hi(wz1), wz1 + 0.004), (u1, vc, z_pk_b), "CQE_Brick_Red")
            ext.tri((u0, v_hi(wz1), wz1 + 0.004), (u0, v_lo(wz1), wz1 + 0.004), (u0, vc, z_pk_b), "CQE_Brick_Red")
        else:
            ext.tri((u0, v_hi(wz1), wz1 + 0.004), (u0, v_lo(wz1), wz1 + 0.004), (u0, vc, z_pk_b), "CQE_Brick_Red")
            ext.tri((u1, v_lo(wz1), wz1 + 0.004), (u1, v_hi(wz1), wz1 + 0.004), (u1, vc, z_pk_b), "CQE_Brick_Red")
        u_m = 0.5 * (u0 + u1)
        glz.window_v(u_m, wa, wb, wz0, wz1, cols=3 if is_triple else 1, rows=2,
                     outward=outward, quoined=True, coupled=False, interior_wrap=False)
        if is_triple:
            # Carved Indiana limestone vertical mullions dividing triple central attic window + authentic round-arched center head (V1!)
            mu0, mu1 = u_m + outward * 0.03, u_m + outward * 0.22
            for mv in (wa + (wb - wa) * 0.30, wa + (wb - wa) * 0.70):
                trim.box(min(mu0, mu1), max(mu0, mu1), mv - 0.055, mv + 0.055, wz0 + 0.058, wz1 - 0.058, "CQE_Limestone")
            add_round_arch_head_v(trim, glz, u_m, vc, 0.42, wz1 + 0.02, outward=outward)
        else:
            # Slender end cross-gable round-arched limestone hood & lunette head (V5!)
            add_round_arch_head_v(trim, glz, u_m, vc, 0.5 * (wb - wa) - 0.02, wz1 + 0.02, outward=outward)
    # Crisp Indiana limestone gable verge coping bars
    u_cp = u_out + outward * 0.05
    trim.strut((u_cp, v0 - 0.06, z_eave - 0.04), (u_cp, vc, z_peak + 0.04), 0.075, "CQE_Limestone", segs=8)
    trim.strut((u_cp, v1 + 0.06, z_eave - 0.04), (u_cp, vc, z_peak + 0.04), 0.075, "CQE_Limestone", segs=8)


def add_gable_wall_u(ext, trim, glz, u0, u1, v0, v1, z_eave, z_peak, outward=1, attic_win=None):
    """Punched brick gable triangle along U recessed cleanly beneath slate roof rake + slender round-arched attic window."""
    uc = 0.5 * (u0 + u1)
    hw = 0.5 * (u1 - u0)
    v_out = v1 if outward > 0 else v0
    # Recess brick slope 0.16 m below outer slate roof plane so ZERO brick triangles poke through beside N/S chimneys!
    z_pk_b = z_peak - 0.16
    z_ev_b = z_eave - 0.06

    def u_lo(z): return uc - hw * max(0.0, (z_pk_b - z) / (z_pk_b - z_ev_b))
    def u_hi(z): return uc + hw * max(0.0, (z_pk_b - z) / (z_pk_b - z_ev_b))

    def trap_u(ua_b, ub_b, ua_t, ub_t, za, zb, mat):
        if outward > 0:
            ext.quad((ub_b, v1, za), (ua_b, v1, za), (ua_t, v1, zb), (ub_t, v1, zb), mat)
            ext.quad((ua_b, v0, za), (ub_b, v0, za), (ub_t, v0, zb), (ua_t, v0, zb), mat)
        else:
            ext.quad((ua_b, v0, za), (ub_b, v0, za), (ub_t, v0, zb), (ua_t, v0, zb), mat)
            ext.quad((ub_b, v1, za), (ua_b, v1, za), (ua_t, v1, zb), (ub_t, v1, zb), mat)
        ext.quad((ua_t, v0, zb), (ub_t, v0, zb), (ub_t, v1, zb), (ua_t, v1, zb), mat)
        ext.quad((ub_b, v0, za), (ua_b, v0, za), (ua_b, v1, za), (ub_b, v1, za), mat)
        ext.quad((ua_b, v1, za), (ua_b, v0, za), (ua_t, v0, zb), (ua_t, v1, zb), mat)
        ext.quad((ub_b, v0, za), (ub_b, v1, za), (ub_t, v1, zb), (ub_t, v0, zb), mat)

    zg = z_eave + 0.004
    wa, wb, wz0, wz1 = attic_win
    trap_u(u_lo(zg), u_hi(zg), u_lo(wz0), u_hi(wz0), zg, wz0, "CQE_Brick_Red")
    trap_u(u_lo(wz0), wa, u_lo(wz1), wa, wz0 + 0.004, wz1, "CQE_Brick_Red")
    trap_u(wb, u_hi(wz0), wb, u_hi(wz1), wz0 + 0.004, wz1, "CQE_Brick_Red")
    if outward > 0:
        ext.tri((u_hi(wz1), v1, wz1 + 0.004), (u_lo(wz1), v1, wz1 + 0.004), (uc, v1, z_pk_b), "CQE_Brick_Red")
        ext.tri((u_lo(wz1), v0, wz1 + 0.004), (u_hi(wz1), v0, wz1 + 0.004), (uc, v0, z_pk_b), "CQE_Brick_Red")
    else:
        ext.tri((u_lo(wz1), v0, wz1 + 0.004), (u_hi(wz1), v0, wz1 + 0.004), (uc, v0, z_pk_b), "CQE_Brick_Red")
        ext.tri((u_hi(wz1), v1, wz1 + 0.004), (u_lo(wz1), v1, wz1 + 0.004), (uc, v1, z_pk_b), "CQE_Brick_Red")
    v_m = 0.5 * (v0 + v1)
    glz.window_u(wa, wb, v_m, wz0, wz1, cols=1, rows=2, outward=outward, quoined=True, interior_wrap=False)
    # Slender round-arched limestone hood & lunette head on North/South gable attic windows (V4/V5!)
    add_round_arch_head_u(trim, glz, uc, v_m, 0.5 * (wb - wa) - 0.02, wz1 + 0.02, outward=outward)
    v_cp = v_out + outward * 0.05
    trim.strut((u0 - 0.06, v_cp, z_eave - 0.04), (uc, v_cp, z_peak + 0.04), 0.075, "CQE_Limestone", segs=8)
    trim.strut((u1 + 0.06, v_cp, z_eave - 0.04), (uc, v_cp, z_peak + 0.04), 0.075, "CQE_Limestone", segs=8)


def add_hip_dormer_v(ext, trim, glz, roof, vc, outward=1):
    """Compact Collegiate Gothic hipped slate roof dormer along East/West slope (exact match to V2 & A1!)."""
    # Main slope z(u) = Z_EAVE + (Z_RIDGE - Z_EAVE) * (1 - |u|/U_CORE)
    slope = (Z_RIDGE - Z_EAVE) / U_CORE
    u_face = outward * 4.75
    z_base = Z_EAVE + slope * (U_CORE - 4.75) - 0.06
    z_top = z_base + 1.18
    z_pk = z_top + 0.52
    u_back = outward * (U_CORE - (z_pk - Z_EAVE) / slope - 0.25)
    hw = 0.72
    va, vb = vc - hw, vc + hw
    ua, ub = (u_face - 0.20, u_face) if outward > 0 else (u_face, u_face + 0.20)
    # Dormer front face w/ recessed louvered/glazed window
    ext.wall_v(ua, ub, va, vb, z_base, z_top, "CQE_Brick_Red", openings=[(vc - 0.44, vc + 0.44, z_base + 0.16, z_top - 0.12)])
    # Cheek walls strictly behind front face
    ca, cb = (u_back, ua - 0.004) if outward > 0 else (ub + 0.004, u_back)
    ext.box(ca, cb, va + 0.004, va + 0.16, z_base, z_top, "CQE_Brick_Red")
    ext.box(ca, cb, vb - 0.16, vb - 0.004, z_base, z_top, "CQE_Brick_Red")
    # Recessed dormer window & louvers
    u_m = 0.5 * (ua + ub)
    glz.box(u_m - 0.04, u_m + 0.04, vc - 0.43, vc - 0.39, z_base + 0.17, z_top - 0.13, "CQE_Bronze_Trim")
    glz.box(u_m - 0.04, u_m + 0.04, vc + 0.39, vc + 0.43, z_base + 0.17, z_top - 0.13, "CQE_Bronze_Trim")
    glz.box(u_m - 0.04, u_m + 0.04, vc - 0.386, vc + 0.386, z_base + 0.17, z_base + 0.21, "CQE_Bronze_Trim")
    glz.box(u_m - 0.04, u_m + 0.04, vc - 0.386, vc + 0.386, z_top - 0.17, z_top - 0.13, "CQE_Bronze_Trim")
    glz.box(u_m - 0.006, u_m + 0.006, vc - 0.384, vc + 0.384, z_base + 0.214, z_top - 0.174, "CQE_Glass_Clear")
    # Compact hipped slate dormer roof (front hip + two side slopes + ridge back into main roof)
    ov = 0.14
    uf = u_face + outward * ov
    u_hip = u_face - outward * 0.55
    ubk = u_back - outward * 0.10
    if outward > 0:
        roof.tri((uf, va - ov, z_top - 0.02), (uf, vb + ov, z_top - 0.02), (u_hip, vc, z_pk), "CQE_Roof_Slate")
        roof.quad((ubk, va - ov, z_top - 0.02), (uf, va - ov, z_top - 0.02), (u_hip, vc, z_pk), (ubk, vc, z_pk), "CQE_Roof_Slate")
        roof.quad((uf, vb + ov, z_top - 0.02), (ubk, vb + ov, z_top - 0.02), (ubk, vc, z_pk), (u_hip, vc, z_pk), "CQE_Roof_Slate")
    else:
        roof.tri((uf, vb + ov, z_top - 0.02), (uf, va - ov, z_top - 0.02), (u_hip, vc, z_pk), "CQE_Roof_Slate")
        roof.quad((uf, va - ov, z_top - 0.02), (ubk, va - ov, z_top - 0.02), (ubk, vc, z_pk), (u_hip, vc, z_pk), "CQE_Roof_Slate")
        roof.quad((ubk, vb + ov, z_top - 0.02), (uf, vb + ov, z_top - 0.02), (u_hip, vc, z_pk), (ubk, vc, z_pk), "CQE_Roof_Slate")


def add_triple_pot_chimney(ext, trim, vc, is_end=False):
    """Monumental Collegiate Gothic stepped brick & limestone chimney w/ 3 terracotta pots (Z=18.45 m)."""
    hw_u = 1.05 if is_end else 0.98
    hw_v = 0.42 if is_end else 0.46
    z0 = Z_RIDGE - 1.40
    # Lower stepped brick shoulder + limestone corbel + upper brick shaft + stone crown cornice
    ext.box(-hw_u - 0.16, hw_u + 0.16, vc - hw_v - 0.08, vc + hw_v + 0.08, z0, Z_RIDGE + 0.45, "CQE_Brick_Red")
    trim.box(-hw_u - 0.22, hw_u + 0.22, vc - hw_v - 0.13, vc + hw_v + 0.13, Z_RIDGE + 0.454, Z_RIDGE + 0.62, "CQE_Limestone")
    ext.box(-hw_u, hw_u, vc - hw_v, vc + hw_v, Z_RIDGE + 0.624, Z_CHIM_TOP - 0.24, "CQE_Brick_Red")
    trim.box(-hw_u - 0.10, hw_u + 0.10, vc - hw_v - 0.10, vc + hw_v + 0.10, Z_CHIM_TOP - 0.236, Z_CHIM_TOP, "CQE_Limestone")
    # 3 classic cylindrical red-terracotta chimney pots matching V1, V4, V5 & A1!
    for pu in (-0.58, 0.0, 0.58):
        trim.cylinder(pu, vc, Z_CHIM_TOP + 0.004, Z_POT_TOP - 0.08, 0.15, "CQE_Terracotta", segs=12)
        trim.frustum(pu, vc, Z_POT_TOP - 0.076, Z_POT_TOP, 0.18, 0.16, "CQE_Terracotta", segs=12)


def add_tudor_portal_v(ext, trim, glz, outward=1):
    """Carved Indiana limestone central East/West Tudor-arch entrance portal + lantern + 8-step stone stair (V1!)."""
    # Portal spans v in [-1.36, +1.36], recessed inward from U_PROJ to U_PROJ - 0.56 (0 SAT overlaps!)
    u_face = outward * U_PROJ
    u_face_in = outward * (U_PROJ - 0.008)
    u_rec = outward * (U_PROJ - 0.52)
    u_door = outward * (U_PROJ - 0.42)
    ua, ub = min(u_face_in, u_rec), max(u_face_in, u_rec)
    # Recessed dark oak-and-glass Collegiate Gothic main entry door + transom (airtight 4mm clear of cheeks!)
    trim.wall_v(u_door - 0.05, u_door + 0.05, -0.816, 0.816, Z_F1 + 0.01, Z_F1 + 2.52, "CQE_Door_Oak",
                openings=[(-0.46, 0.46, Z_F1 + 0.95, Z_F1 + 2.28)])
    glz.box(u_door - 0.006, u_door + 0.006, -0.454, 0.454, Z_F1 + 0.956, Z_F1 + 2.274, "CQE_Glass_Clear")
    trim.box(u_door - 0.04, u_door + 0.04, -0.02, 0.02, Z_F1 + 0.956, Z_F1 + 2.274, "CQE_Bronze_Trim")
    trim.box(u_door - 0.04, u_door + 0.04, -0.454, 0.454, Z_F1 + 1.58, Z_F1 + 1.62, "CQE_Bronze_Trim")
    # Brass push bar
    u_hdl = u_door + outward * 0.055
    trim.box(min(u_hdl, u_hdl + outward * 0.04), max(u_hdl, u_hdl + outward * 0.04), 0.24, 0.34, Z_F1 + 0.95, Z_F1 + 1.25, "CQE_Brass")
    # Recessed limestone portal cheek returns strictly inside opening (z=Z_F1+0.020..Z_F1+2.73, v=-1.35..+1.35, 0 SAT @ 5.2mm!)
    trim.box(ua, ub, -1.350, -0.82, Z_F1 + 0.020, Z_F1 + 2.73, "CQE_Limestone")
    trim.box(ua, ub, 0.82, 1.350, Z_F1 + 0.020, Z_F1 + 2.73, "CQE_Limestone")
    trim.box(ua, ub, -0.816, 0.816, Z_F1 + 2.524, Z_F1 + 2.73, "CQE_Limestone")
    # Tall stepped/quoined Indiana limestone central portal rising cleanly to 2F center sill (Z=5.05, 0 SAT!)
    fa, fb = (u_face + 0.008, u_face + 0.095) if outward > 0 else (u_face - 0.095, u_face - 0.008)
    # Flanking quoined limestone piers along doorway jambs (v in ±[1.36..1.72] alternating w/ quoin teeth!)
    for qi in range(7):
        qz0 = Z_F1 + 0.02 + qi * 0.34
        qz1 = qz0 + 0.332
        qw = 0.42 if qi % 2 == 0 else 0.28
        trim.box(fa, fb, -1.36 - qw, -1.36, qz0, qz1, "CQE_Limestone")
        trim.box(fa, fb, 1.36, 1.36 + qw, qz0, qz1, "CQE_Limestone")
    # Stepped carved limestone spandrel panel rising seamlessly from arch spring up to 2F center window sill (Z=5.05 m!)
    trim.box(fa, fb, -1.66, 1.66, Z_F1 + 2.404, Z_F1 + 2.94, "CQE_Limestone")
    trim.box(fa, fb, -1.48, 1.48, Z_F1 + 2.948, Z_F1 + 3.36, "CQE_Limestone")
    trim.box(fa, fb, -1.28, 1.28, Z_F1 + 3.368, 5.05, "CQE_Limestone")
    # Layered 3-tier concentric curved Tudor-arch hood/architrave molding curving gracefully over doorway (sv_east_mid_center_gable!)
    n_arch = 12
    for tier, (rad_v, rad_z, u_off, r_bar) in enumerate((
        (0.96, 0.32, 0.11, 0.042),
        (1.08, 0.38, 0.14, 0.046),
        (1.20, 0.44, 0.17, 0.052),
    )):
        u_ar = u_face + outward * u_off
        z_sp = Z_F1 + 2.38
        for ai in range(n_arch):
            t0 = math.pi * ai / n_arch
            t1 = math.pi * (ai + 1) / n_arch
            p0 = (u_ar, -rad_v * math.cos(t0), z_sp + rad_z * math.sin(t0))
            p1 = (u_ar, -rad_v * math.cos(t1), z_sp + rad_z * math.sin(t1))
            trim.strut(p0, p1, r_bar, "CQE_Limestone", segs=8)
    # Ornate open-cage hanging wrought-iron entrance lantern centered below 2F sill (V1!)
    add_open_cage_lantern(trim, u_face + outward * 0.30, 0.0, Z_F1 + 3.44, outward_u=outward)
    # Monumental 8-step Indiana limestone entrance staircase (toned-down limestone steps, crisp risers!) + wrought-iron handrails
    u_land_a = u_face + outward * 0.008
    u_land_b = u_face + outward * 1.15
    trim.box(min(u_land_a, u_land_b), max(u_land_a, u_land_b), -1.55, 1.55, 0.00, Z_F1 - 0.02, "CQE_Limestone_Step")
    for si in range(8):
        sa = u_face + outward * (1.158 + si * 0.30)
        sb = u_face + outward * (1.158 + (si + 1) * 0.30 - 0.008)
        sz = Z_F1 - 0.02 - (si + 1) * ((Z_F1 - 0.02) / 8.0)
        if sz > 0.02:
            trim.box(min(sa, sb), max(sa, sb), -1.55, 1.55, 0.00, sz, "CQE_Limestone_Step")
    # Flanking wrought-iron handrails & balusters down both sides of steps
    for sv_r in (-1.48, 1.48):
        p0 = (u_face + outward * 0.15, sv_r, Z_F1 + 0.90)
        p1 = (u_face + outward * 1.15, sv_r, Z_F1 + 0.90)
        p2 = (u_face + outward * 3.50, sv_r, 0.92)
        trim.strut(p0, p1, 0.022, "CQE_Wrought_Iron", segs=8)
        trim.strut(p1, p2, 0.022, "CQE_Wrought_Iron", segs=8)
        for bi in range(6):
            t = bi / 5.0
            bu = u_face + outward * (1.15 + 2.35 * t)
            bz0 = (Z_F1 - 0.02) * (1.0 - t)
            bz1 = Z_F1 + 0.90 - (Z_F1 - 0.02) * t
            trim.box(bu - 0.012, bu + 0.012, sv_r - 0.012, sv_r + 0.012, max(0.0, bz0), bz1, "CQE_Wrought_Iron")


def add_end_portal_u(ext, trim, glz, outward=1):
    """Carved Indiana limestone North/South Gable-End Entrance Portal w/ 8-step stepped stone cheek-wall stair (V4/V5!)."""
    v_face = outward * V_END
    v_door = outward * (V_END - 0.42)
    # Dark oak-and-glass entry door recessed inside carved limestone surround (airtight 4mm clear of cheeks!)
    trim.wall_u(-0.656, 0.656, v_door - 0.05, v_door + 0.05, Z_F1 + 0.01, Z_F1 + 2.40, "CQE_Door_Oak",
                openings=[(-0.36, 0.36, Z_F1 + 0.95, Z_F1 + 2.15)])
    glz.box(-0.354, 0.354, v_door - 0.006, v_door + 0.006, Z_F1 + 0.956, Z_F1 + 2.144, "CQE_Glass_Clear")
    # Recessed limestone portal cheeks strictly inside end-wall opening [-0.98..+0.98] (airtight, 0 SAT!)
    v_fi = outward * (V_END - 0.008)
    v_rc = outward * (V_END - 0.48)
    va_e, vb_e = min(v_fi, v_rc), max(v_fi, v_rc)
    trim.box(-0.974, -0.660, va_e, vb_e, Z_F1 + 0.020, Z_F1 + 2.492, "CQE_Limestone")
    trim.box(0.660, 0.974, va_e, vb_e, Z_F1 + 0.020, Z_F1 + 2.492, "CQE_Limestone")
    trim.box(-0.656, 0.656, va_e, vb_e, Z_F1 + 2.404, Z_F1 + 2.492, "CQE_Limestone")
    # Carved limestone surround frame proud of brick end wall + open-cage wrought-iron lantern
    fa, fb = (v_face + 0.008, v_face + 0.12) if outward > 0 else (v_face - 0.12, v_face - 0.008)
    trim.box(-1.12, -0.66, fa, fb, Z_F1 + 0.01, Z_F1 + 2.48, "CQE_Limestone")
    trim.box(0.66, 1.12, fa, fb, Z_F1 + 0.01, Z_F1 + 2.48, "CQE_Limestone")
    trim.box(-1.18, 1.18, fa, fb, Z_F1 + 2.488, Z_F1 + 2.94, "CQE_Limestone")
    add_open_cage_lantern(trim, 0.0, v_face + outward * 0.30, Z_F1 + 2.98, outward_v=outward)
    if outward > 0:
        # North Gable End (V4): Straight-on 8-step Indiana limestone staircase w/ stepped stone cheek parapets & piers
        la, lb = v_face + 0.008, v_face + 1.05
        trim.box(-1.45, 1.45, la, lb, 0.00, Z_F1 - 0.02, "CQE_Limestone_Step")
        for si in range(8):
            sa = v_face + (1.058 + si * 0.29)
            sb = v_face + (1.058 + (si + 1) * 0.29 - 0.008)
            sz = Z_F1 - 0.02 - (si + 1) * ((Z_F1 - 0.02) / 8.0)
            if sz > 0.02:
                trim.box(-1.45, 1.45, sa, sb, 0.00, sz, "CQE_Limestone_Step")
        for su in (-1, 1):
            cu0, cu1 = (1.458, 1.82) if su > 0 else (-1.82, -1.458)
            p_a, p_m, p_b, p_e = v_face + 0.008, v_face + 1.40, v_face + 3.25, v_face + 3.65
            trim.box(cu0, cu1, p_a, p_m, 0.00, Z_F1 + 0.92, "CQE_Limestone")
            trim.box(cu0, cu1, p_m + 0.008, p_b, 0.00, 1.42, "CQE_Limestone")
            trim.box(cu0 - 0.04, cu1 + 0.04, p_b + 0.008, p_e, 0.00, 1.18, "CQE_Limestone")
            ru = su * 1.38
            trim.strut((ru, v_face + 0.30, Z_F1 + 0.88), (ru, v_face + 3.40, 0.96), 0.022, "CQE_Wrought_Iron", segs=8)
    else:
        # South Gable End (sv_se_corner_oblique.jpg!): Solid South-facing Indiana limestone platform wall + East side-entry steps!
        # Main elevated landing platform [-1.55..+1.55] x [v_face-1.82..v_face-0.008]
        trim.box(-1.55, 1.55, v_face - 1.82, v_face - 0.008, 0.00, Z_F1 - 0.02, "CQE_Limestone_Step")
        # Solid monumental South-facing ashlar parapet wall w/ beveled coping cap & West return parapet (sv_se_corner_oblique!)
        trim.box(-1.88, 1.62, v_face - 2.18, v_face - 1.828, 0.00, Z_F1 + 0.96, "CQE_Limestone")
        trim.box(-1.94, 1.68, v_face - 2.24, v_face - 1.78, Z_F1 + 0.968, Z_F1 + 1.08, "CQE_Limestone")
        trim.box(-1.88, -1.558, v_face - 1.82, v_face - 0.008, 0.00, Z_F1 + 0.96, "CQE_Limestone")
        trim.box(-1.94, -1.52, v_face - 1.772, v_face - 0.008, Z_F1 + 0.968, Z_F1 + 1.08, "CQE_Limestone")
        # Carved East pier capping platform corner + 8 side-entry limestone steps ascending from East (+U -> West)!
        trim.box(1.56, 1.90, v_face - 2.256, v_face - 1.74, 0.00, Z_F1 + 1.16, "CQE_Limestone")
        for si in range(8):
            su0 = 1.568 + si * 0.29
            su1 = 1.568 + (si + 1) * 0.29 - 0.008
            sz = Z_F1 - 0.02 - (si + 1) * ((Z_F1 - 0.02) / 8.0)
            if sz > 0.02:
                trim.box(su0, su1, v_face - 1.72, v_face - 0.14, 0.00, sz, "CQE_Limestone_Step")
        # Stepped South cheek wall & end pier flanking East side-entry stair + black wrought-iron handrail
        trim.box(1.908, 3.62, v_face - 2.12, v_face - 1.76, 0.00, 1.38, "CQE_Limestone")
        trim.box(3.628, 3.98, v_face - 2.18, v_face - 1.72, 0.00, 1.15, "CQE_Limestone")
        trim.strut((1.45, v_face - 1.68, Z_F1 + 0.88), (3.85, v_face - 1.68, 0.92), 0.022, "CQE_Wrought_Iron", segs=8)
        trim.strut((1.45, v_face - 0.22, Z_F1 + 0.88), (3.85, v_face - 0.22, 0.92), 0.022, "CQE_Wrought_Iron", segs=8)


def build_exterior(col, root):
    ext = MeshBuilder("CQE_Exterior_Masonry")
    trim = MeshBuilder("CQE_Exterior_Trim_Stone")
    glz = MeshBuilder("CQE_Exterior_Glazing")
    roof = MeshBuilder("CQE_Exterior_Roof")

    # Floor window vertical spans (Basement, 1F, 2F, 3F)
    z_bsm_w = (0.24, 1.04)
    z_f1_w = (2.10, 3.84)
    z_f2_w = (5.20, 6.94)
    z_f3_w = (8.30, 10.04)

    # =========================================================================
    # 1. EAST & WEST LONG ELEVATIONS (100% Symmetric across v=0 & u=0, Exact FID 639!)
    # =========================================================================
    for outward in (1, -1):
        # Wall outer/inner coordinates for CORE bays (u=±U_CORE) and PROJECTING bays (u=±U_PROJ)
        u_co0, u_co1 = (U_CORE - WALL_T, U_CORE) if outward > 0 else (-U_CORE, -U_CORE + WALL_T)
        u_pr0, u_pr1 = (U_PROJ - WALL_T, U_PROJ) if outward > 0 else (-U_PROJ, -U_PROJ + WALL_T)
        u_cm = 0.5 * (u_co0 + u_co1)
        u_pm = 0.5 * (u_pr0 + u_pr1)
        # Cheek wall connecting U_CORE to U_PROJ (spans full core thickness for 100% airtightness; disjoint in V!)
        u_ck0, u_ck1 = (U_CORE - WALL_T, U_PROJ - WALL_T - 0.004) if outward > 0 else (-U_PROJ + WALL_T + 0.004, -U_CORE + WALL_T)
        # Water-table cap strip strictly proud of plinth
        wt_c0, wt_c1 = (U_CORE + 0.004, U_CORE + 0.065) if outward > 0 else (-U_CORE - 0.065, -U_CORE - 0.004)
        wt_p0, wt_p1 = (U_PROJ + 0.004, U_PROJ + 0.065) if outward > 0 else (-U_PROJ - 0.065, -U_PROJ - 0.004)

        # --- A. CENTRAL MAIN ENTRANCE CROSS-GABLE PAVILION (v in [-V_CENT, +V_CENT]) ---
        cent_bsm = [(-5.45, -4.05, *z_bsm_w), (4.05, 5.45, *z_bsm_w)]
        cent_ops = [
            (-1.36, 1.36, Z_F1, Z_F1 + 2.74),            # Central recessed Tudor portal opening!
            (-5.82, -3.68, *z_f1_w), (3.68, 5.82, *z_f1_w),
            (-5.82, -3.68, *z_f2_w), (-1.07, 1.07, *z_f2_w), (3.68, 5.82, *z_f2_w),
            (-5.82, -3.68, *z_f3_w), (-1.07, 1.07, *z_f3_w), (3.68, 5.82, *z_f3_w),
        ]
        ext.wall_v(u_pr0, u_pr1, -V_CENT, V_CENT, Z_BSM - 0.18, 1.34, "CQE_Limestone_Ashlar", openings=cent_bsm)
        trim.box(wt_p0, wt_p1, -V_CENT, -1.80, 1.344, 1.44, "CQE_Limestone")
        trim.box(wt_p0, wt_p1, 1.80, V_CENT, 1.344, 1.44, "CQE_Limestone")
        ext.wall_v(u_pr0, u_pr1, -V_CENT, V_CENT, 1.344, Z_EAVE, "CQE_Brick_Red", openings=cent_ops)
        # Side cheeks of central pavilion extending cleanly to Z_BSM-0.18 (airtight basement!) + corner quoins
        ext.box(u_ck0, u_ck1, -V_CENT, -V_CENT + WALL_T, Z_BSM - 0.18, 1.34, "CQE_Limestone_Ashlar")
        ext.box(u_ck0, u_ck1, -V_CENT, -V_CENT + WALL_T, 1.344, Z_EAVE, "CQE_Brick_Red")
        ext.box(u_ck0, u_ck1, V_CENT - WALL_T, V_CENT, Z_BSM - 0.18, 1.34, "CQE_Limestone_Ashlar")
        ext.box(u_ck0, u_ck1, V_CENT - WALL_T, V_CENT, 1.344, Z_EAVE, "CQE_Brick_Red")
        add_corner_quoins(trim, outward * U_PROJ, -V_CENT, 1.45, Z_EAVE - 0.05, outward, -1)
        add_corner_quoins(trim, outward * U_PROJ, V_CENT, 1.45, Z_EAVE - 0.05, outward, 1)
        # Basement windows + Coupled quoined 1F/2F/3F windows (interior_wrap=True!)
        for (wa, wb, za, zb) in cent_bsm:
            glz.window_v(u_pm, wa, wb, za, zb, cols=2, rows=1, outward=outward, interior_wrap=True, wrap_depth=0.268)
        for (wa, wb, za, zb) in cent_ops[1:]:
            glz.window_v(u_pm, wa, wb, za, zb, cols=2, rows=2, outward=outward,
                         quoined=True, coupled=True, interior_wrap=True, wrap_depth=0.268)
        # Carved Indiana Limestone Frieze ("FRANKLIN LEVERING CARY MEMORIAL HALL") between 2F & 3F on East (V1!)
        if outward > 0:
            trim.box(U_PROJ + 0.006, U_PROJ + 0.048, -V_CENT + 0.45, V_CENT - 0.45, 7.20, 7.82, "CQE_Limestone")
            trim.quad((U_PROJ + 0.056, -V_CENT + 0.48, 7.22), (U_PROJ + 0.056, V_CENT - 0.48, 7.22),
                      (U_PROJ + 0.056, V_CENT - 0.48, 7.80), (U_PROJ + 0.056, -V_CENT + 0.48, 7.80),
                      "CQE_Frieze_Mat", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
        else:
            trim.box(-U_PROJ - 0.048, -U_PROJ - 0.006, -V_CENT + 0.45, V_CENT - 0.45, 7.20, 7.82, "CQE_Limestone")
        # Central Tudor-arch entrance portal + 8-step stone stair + lantern
        add_tudor_portal_v(ext, trim, glz, outward=outward)
        # Steep central brick gable peak w/ triple arched-center limestone attic window!
        add_gable_wall_v(ext, trim, glz, u_pr0, u_pr1, -V_CENT, V_CENT, Z_EAVE, Z_RIDGE,
                         outward=outward, attic_win=(-1.38, 1.38, 11.65, 13.45, True))

        # --- B. MIRROR-SYMMETRIC NORTH (+1) AND SOUTH (-1) WINGS ---
        for sgn in (1, -1):
            def span_v(a, b):
                return (a, b) if sgn > 0 else (-b, -a)

            # 1. Inner Recessed 3-Window Bay (|v| in [V_CENT+0.004, V_MID0-0.004], u=±U_CORE)
            iv0, iv1 = span_v(V_CENT + 0.004, V_MID0 - 0.004)
            in_wins_c = [sgn * c for c in (8.52, 10.97, 13.42)]
            in_bsm = [(c - 0.52, c + 0.52, *z_bsm_w) for c in in_wins_c]
            in_ops = [(c - 0.56, c + 0.56, *zf) for c in in_wins_c for zf in (z_f1_w, z_f2_w, z_f3_w)]
            ext.wall_v(u_co0, u_co1, iv0, iv1, Z_BSM - 0.18, 1.34, "CQE_Limestone_Ashlar", openings=in_bsm)
            trim.box(wt_c0, wt_c1, iv0, iv1, 1.344, 1.44, "CQE_Limestone")
            ext.wall_v(u_co0, u_co1, iv0, iv1, 1.344, Z_EAVE, "CQE_Brick_Red", openings=in_ops)
            for (wa, wb, za, zb) in in_bsm:
                glz.window_v(u_cm, wa, wb, za, zb, cols=1, rows=1, outward=outward, interior_wrap=True)
            for (wa, wb, za, zb) in in_ops:
                glz.window_v(u_cm, wa, wb, za, zb, cols=1, rows=2, outward=outward, quoined=False, interior_wrap=True)

            # 2. Mid-Wing Projecting Coupled-Window Bay (|v| in [V_MID0, V_MID1], u=±U_PROJ)
            mv0, mv1 = span_v(V_MID0, V_MID1)
            mc = sgn * 0.5 * (V_MID0 + V_MID1)
            m_bsm = [(mc - 0.95, mc + 0.95, *z_bsm_w)]
            m_ops = [(mc - 1.07, mc + 1.07, *zf) for zf in (z_f1_w, z_f2_w, z_f3_w)]
            ext.wall_v(u_pr0, u_pr1, mv0, mv1, Z_BSM - 0.18, 1.34, "CQE_Limestone_Ashlar", openings=m_bsm)
            trim.box(wt_p0, wt_p1, mv0, mv1, 1.344, 1.44, "CQE_Limestone")
            ext.wall_v(u_pr0, u_pr1, mv0, mv1, 1.344, Z_EAVE, "CQE_Brick_Red", openings=m_ops)
            ext.box(u_ck0, u_ck1, mv0, mv0 + WALL_T, Z_BSM - 0.18, 1.34, "CQE_Limestone_Ashlar")
            ext.box(u_ck0, u_ck1, mv0, mv0 + WALL_T, 1.344, Z_EAVE, "CQE_Brick_Red")
            ext.box(u_ck0, u_ck1, mv1 - WALL_T, mv1, Z_BSM - 0.18, 1.34, "CQE_Limestone_Ashlar")
            ext.box(u_ck0, u_ck1, mv1 - WALL_T, mv1, 1.344, Z_EAVE, "CQE_Brick_Red")
            add_corner_quoins(trim, outward * U_PROJ, mv0, 1.45, Z_EAVE - 0.05, outward, -1)
            add_corner_quoins(trim, outward * U_PROJ, mv1, 1.45, Z_EAVE - 0.05, outward, 1)
            for (wa, wb, za, zb) in m_bsm:
                glz.window_v(u_pm, wa, wb, za, zb, cols=2, rows=1, outward=outward, interior_wrap=True)
            for (wa, wb, za, zb) in m_ops:
                glz.window_v(u_pm, wa, wb, za, zb, cols=2, rows=2, outward=outward, quoined=True, coupled=True, interior_wrap=True)

            # 3. Outer Recessed 3-Window Bay (|v| in [V_MID1+0.004, V_ENDG0-0.004], u=±U_CORE)
            ov0, ov1 = span_v(V_MID1 + 0.004, V_ENDG0 - 0.004)
            ou_wins_c = [sgn * c for c in (22.24, 24.69, 27.14)]
            ou_bsm = [(c - 0.52, c + 0.52, *z_bsm_w) for c in ou_wins_c]
            ou_ops = [(c - 0.56, c + 0.56, *zf) for c in ou_wins_c for zf in (z_f1_w, z_f2_w, z_f3_w)]
            ext.wall_v(u_co0, u_co1, ov0, ov1, Z_BSM - 0.18, 1.34, "CQE_Limestone_Ashlar", openings=ou_bsm)
            trim.box(wt_c0, wt_c1, ov0, ov1, 1.344, 1.44, "CQE_Limestone")
            ext.wall_v(u_co0, u_co1, ov0, ov1, 1.344, Z_EAVE, "CQE_Brick_Red", openings=ou_ops)
            for (wa, wb, za, zb) in ou_bsm:
                glz.window_v(u_cm, wa, wb, za, zb, cols=1, rows=1, outward=outward, interior_wrap=True)
            for (wa, wb, za, zb) in ou_ops:
                glz.window_v(u_cm, wa, wb, za, zb, cols=1, rows=2, outward=outward, quoined=False, interior_wrap=True)

            # 4. Projecting End Cross-Gable Pavilion (|v| in [V_ENDG0, V_ENDG1], u=±U_PROJ, 3 quoined windows + gable peak!)
            ev0, ev1 = span_v(V_ENDG0, V_ENDG1)
            eg_c = sgn * 0.5 * (V_ENDG0 + V_ENDG1)
            eg_wins_c = [sgn * c for c in (30.25, 32.92, 35.59)]
            eg_bsm = [(c - 0.52, c + 0.52, *z_bsm_w) for c in eg_wins_c]
            eg_ops = [(c - 0.58, c + 0.58, *zf) for c in eg_wins_c for zf in (z_f1_w, z_f2_w, z_f3_w)]
            ext.wall_v(u_pr0, u_pr1, ev0, ev1, Z_BSM - 0.18, 1.34, "CQE_Limestone_Ashlar", openings=eg_bsm)
            trim.box(wt_p0, wt_p1, ev0, ev1, 1.344, 1.44, "CQE_Limestone")
            ext.wall_v(u_pr0, u_pr1, ev0, ev1, 1.344, Z_EAVE, "CQE_Brick_Red", openings=eg_ops)
            ext.box(u_ck0, u_ck1, ev0, ev0 + WALL_T, Z_BSM - 0.18, 1.34, "CQE_Limestone_Ashlar")
            ext.box(u_ck0, u_ck1, ev0, ev0 + WALL_T, 1.344, Z_EAVE, "CQE_Brick_Red")
            ext.box(u_ck0, u_ck1, ev1 - WALL_T, ev1, Z_BSM - 0.18, 1.34, "CQE_Limestone_Ashlar")
            ext.box(u_ck0, u_ck1, ev1 - WALL_T, ev1, 1.344, Z_EAVE, "CQE_Brick_Red")
            add_corner_quoins(trim, outward * U_PROJ, ev0, 1.45, Z_EAVE - 0.05, outward, -1)
            add_corner_quoins(trim, outward * U_PROJ, ev1, 1.45, Z_EAVE - 0.05, outward, 1)
            for (wa, wb, za, zb) in eg_bsm:
                glz.window_v(u_pm, wa, wb, za, zb, cols=1, rows=1, outward=outward, interior_wrap=True)
            for (wa, wb, za, zb) in eg_ops:
                glz.window_v(u_pm, wa, wb, za, zb, cols=1, rows=2, outward=outward, quoined=True, interior_wrap=True)
            add_gable_wall_v(ext, trim, glz, u_pr0, u_pr1, ev0, ev1, Z_EAVE, Z_END_RIDGE,
                             outward=outward, attic_win=(eg_c - 0.36, eg_c + 0.36, 11.65, 13.05, False))

            # 5. End Recessed Corner Bay (|v| in [V_ENDG1+0.004, V_END-WALL_T-0.004], u=±U_CORE, 1 plain window!)
            cv0, cv1 = span_v(V_ENDG1 + 0.004, V_END - WALL_T - 0.004)
            cc = sgn * 39.05
            c_bsm = [(cc - 0.50, cc + 0.50, *z_bsm_w)]
            c_ops = [(cc - 0.56, cc + 0.56, *zf) for zf in (z_f1_w, z_f2_w, z_f3_w)]
            ext.wall_v(u_co0, u_co1, cv0, cv1, Z_BSM - 0.18, 1.34, "CQE_Limestone_Ashlar", openings=c_bsm)
            trim.box(wt_c0, wt_c1, cv0, cv1, 1.344, 1.44, "CQE_Limestone")
            ext.wall_v(u_co0, u_co1, cv0, cv1, 1.344, Z_EAVE, "CQE_Brick_Red", openings=c_ops)
            for (wa, wb, za, zb) in c_bsm:
                glz.window_v(u_cm, wa, wb, za, zb, cols=1, rows=1, outward=outward, interior_wrap=True)
            for (wa, wb, za, zb) in c_ops:
                glz.window_v(u_cm, wa, wb, za, zb, cols=1, rows=2, outward=outward, quoined=False, interior_wrap=True)

            # 3 Compact Hipped Slate Roof Dormers per half-wing (12 total across East+West, exact match to A1/V2!)
            for dc in (10.97, 17.83, 24.69):
                add_hip_dormer_v(ext, trim, glz, roof, sgn * dc, outward=outward)

    # =========================================================================
    # 2. NORTH & SOUTH GABLE END ELEVATIONS (v = ±V_END, exact match to V4 & V5!)
    # =========================================================================
    for outward in (1, -1):
        v0, v1 = (V_END - WALL_T, V_END) if outward > 0 else (-V_END, -V_END + WALL_T)
        vm = 0.5 * (v0 + v1)
        wt0, wt1 = (V_END + 0.004, V_END + 0.065) if outward > 0 else (-V_END - 0.065, -V_END - 0.004)
        end_bsm = [(-4.80, -3.70, *z_bsm_w), (3.70, 4.80, *z_bsm_w)]
        end_ops = [
            (-0.98, 0.98, Z_F1, Z_F1 + 2.50),            # Central North/South limestone entry portal!
            (-4.84, -3.66, *z_f1_w), (3.66, 4.84, *z_f1_w),
            (-4.84, -3.66, *z_f2_w), (-1.07, 1.07, *z_f2_w), (3.66, 4.84, *z_f2_w),
            (-4.84, -3.66, *z_f3_w), (-1.07, 1.07, *z_f3_w), (3.66, 4.84, *z_f3_w),
        ]
        ext.wall_u(-U_CORE, U_CORE, v0, v1, Z_BSM - 0.18, 1.34, "CQE_Limestone_Ashlar", openings=end_bsm)
        trim.box(-U_CORE, -1.84, wt0, wt1, 1.344, 1.44, "CQE_Limestone")
        trim.box(1.84, U_CORE, wt0, wt1, 1.344, 1.44, "CQE_Limestone")
        ext.wall_u(-U_CORE, U_CORE, v0, v1, 1.344, Z_EAVE, "CQE_Brick_Red", openings=end_ops)
        add_corner_quoins(trim, -U_CORE, outward * V_END, 1.45, Z_EAVE - 0.05, -1, outward)
        add_corner_quoins(trim, U_CORE, outward * V_END, 1.45, Z_EAVE - 0.05, 1, outward)
        for (wa, wb, za, zb) in end_bsm:
            glz.window_u(wa, wb, vm, za, zb, cols=1, rows=1, outward=outward, interior_wrap=True)
        for (wa, wb, za, zb) in end_ops[1:]:
            is_c = (wb - wa) > 1.8
            glz.window_u(wa, wb, vm, za, zb, cols=2 if is_c else 1, rows=2,
                         outward=outward, quoined=True, coupled=is_c, interior_wrap=True)
        add_end_portal_u(ext, trim, glz, outward=outward)
        add_gable_wall_u(ext, trim, glz, -U_CORE, U_CORE, v0, v1, Z_EAVE, Z_RIDGE,
                         outward=outward, attic_win=(-0.56, 0.56, 11.65, 13.05))

    # =========================================================================
    # 3. WATERTIGHT INTERSECTING SLATE ROOF + 3 FULL CROSS-GABLES + 4 CHIMNEYS + 2 WELLS
    #    ZERO coplanar overlaps & ZERO interpenetrating triangles!
    # =========================================================================
    ov = 0.28
    slope = (Z_RIDGE - Z_EAVE) / U_CORE
    z_ov = Z_EAVE - slope * ov
    u_eave = U_CORE + ov
    v_end_ov = V_END + 0.16
    # Ridge intersection u-coord for End Cross-Gables (Z_END_RIDGE = 14.55)
    u_eg_val = U_CORE * (Z_RIDGE - Z_END_RIDGE) / (Z_RIDGE - Z_EAVE)
    u_proj_ov = U_PROJ + 0.18
    # Mid-wing projecting bay eave skirt overhang (z_ov slightly lower over projecting bay!)
    z_ov_proj = Z_EAVE - slope * (U_PROJ + 0.24 - U_CORE)

    for outward in (1, -1):
        # Helper to emit outward-facing quad (and downward-facing soffit 0.08 m lower for roof thickness!)
        def r_quad(p0, p1, p2, p3):
            if outward > 0:
                roof.quad(p0, p1, p2, p3, "CQE_Roof_Slate")
                roof.quad((p3[0], p3[1], p3[2] - 0.09), (p2[0], p2[1], p2[2] - 0.09),
                          (p1[0], p1[1], p1[2] - 0.09), (p0[0], p0[1], p0[2] - 0.09), "CQE_Bronze_Trim")
            else:
                roof.quad(p3, p2, p1, p0, "CQE_Roof_Slate")
                roof.quad((p0[0], p0[1], p0[2] - 0.09), (p1[0], p1[1], p1[2] - 0.09),
                          (p2[0], p2[1], p2[2] - 0.09), (p3[0], p3[1], p3[2] - 0.09), "CQE_Bronze_Trim")

        def r_tri(p0, p1, p2):
            if outward > 0:
                roof.tri(p0, p1, p2, "CQE_Roof_Slate")
                roof.tri((p2[0], p2[1], p2[2] - 0.09), (p1[0], p1[1], p1[2] - 0.09),
                         (p0[0], p0[1], p0[2] - 0.09), "CQE_Bronze_Trim")
            else:
                roof.tri(p2, p1, p0, "CQE_Roof_Slate")
                roof.tri((p0[0], p0[1], p0[2] - 0.09), (p1[0], p1[1], p1[2] - 0.09),
                         (p2[0], p2[1], p2[2] - 0.09), "CQE_Bronze_Trim")

        ue = outward * u_eave
        uv_eg = outward * u_eg_val
        up = outward * u_proj_ov

        # A. Central Cross-Gable Roof Slopes (meeting exact diagonal valleys from (ue, ±(V_CENT+ov), z_ov) to (0, 0, Z_RIDGE)!)
        vc_ov = V_CENT + ov
        # North & South slopes of Central Cross-Gable
        if outward > 0:
            roof.quad((up, 0.0, Z_RIDGE), (0.0, 0.0, Z_RIDGE), (ue, vc_ov, z_ov), (up, vc_ov, z_ov), "CQE_Roof_Slate")
            roof.quad((up, -vc_ov, z_ov), (ue, -vc_ov, z_ov), (0.0, 0.0, Z_RIDGE), (up, 0.0, Z_RIDGE), "CQE_Roof_Slate")
        else:
            roof.quad((up, vc_ov, z_ov), (ue, vc_ov, z_ov), (0.0, 0.0, Z_RIDGE), (up, 0.0, Z_RIDGE), "CQE_Roof_Slate")
            roof.quad((up, 0.0, Z_RIDGE), (0.0, 0.0, Z_RIDGE), (ue, -vc_ov, z_ov), (up, -vc_ov, z_ov), "CQE_Roof_Slate")

        # B. Mirror-Symmetric North (+1) & South (-1) Main Slopes + End Cross-Gables (100% watertight!)
        for sgn in (1, -1):
            eg_v0 = sgn * (V_ENDG0 - ov)
            eg_v1 = sgn * (V_ENDG1 + ov)
            eg_vc = sgn * 0.5 * (V_ENDG0 + V_ENDG1)
            ve_c = sgn * vc_ov
            ve_e = sgn * v_end_ov
            # Order points along +v so outward normals are always consistent
            def q_sgn(a0, a1, a2, a3):
                if sgn > 0:
                    r_quad(a0, a1, a2, a3)
                else:
                    r_quad(a1, a0, a3, a2)

            # 1. Main roof between Center valley (0,0,Z_RIDGE)-(ue,ve_c,z_ov) and End-Gable inner valley (uv_eg,eg_vc,Z_END_RIDGE)-(ue,eg_v0,z_ov)
            # Split cleanly at u=uv_eg (Z_END_RIDGE) into upper band [0..uv_eg] and lower band [uv_eg..ue]
            v_mid_val = sgn * vc_ov * (u_eg_val / u_eave)
            q_sgn((0.0, 0.0, Z_RIDGE), (0.0, eg_vc, Z_RIDGE), (uv_eg, eg_vc, Z_END_RIDGE), (uv_eg, v_mid_val, Z_END_RIDGE))
            q_sgn((uv_eg, v_mid_val, Z_END_RIDGE), (uv_eg, eg_vc, Z_END_RIDGE), (ue, eg_v0, z_ov), (ue, ve_c, z_ov))
            # 2. Main roof upper & outer end beyond End-Gable (eg_vc .. ve_e)
            q_sgn((0.0, eg_vc, Z_RIDGE), (0.0, ve_e, Z_RIDGE), (uv_eg, ve_e, Z_END_RIDGE), (uv_eg, eg_vc, Z_END_RIDGE))
            q_sgn((uv_eg, eg_vc, Z_END_RIDGE), (uv_eg, ve_e, Z_END_RIDGE), (ue, ve_e, z_ov), (ue, eg_v1, z_ov))
            # 3. End Cross-Gable Roof Slopes (from front verge u=up inward to the exact valleys!)
            # Inner slope (toward center) & Outer slope (toward building end)
            if (outward > 0) == (sgn > 0):
                roof.quad((up, eg_v0, z_ov), (ue, eg_v0, z_ov), (uv_eg, eg_vc, Z_END_RIDGE), (up, eg_vc, Z_END_RIDGE), "CQE_Roof_Slate")
                roof.quad((up, eg_vc, Z_END_RIDGE), (uv_eg, eg_vc, Z_END_RIDGE), (ue, eg_v1, z_ov), (up, eg_v1, z_ov), "CQE_Roof_Slate")
            else:
                roof.quad((up, eg_vc, Z_END_RIDGE), (uv_eg, eg_vc, Z_END_RIDGE), (ue, eg_v0, z_ov), (up, eg_v0, z_ov), "CQE_Roof_Slate")
                roof.quad((up, eg_v1, z_ov), (ue, eg_v1, z_ov), (uv_eg, eg_vc, Z_END_RIDGE), (up, eg_vc, Z_END_RIDGE), "CQE_Roof_Slate")
            # 4. Crisp projecting eave hood capping the Mid-Wing Projecting Bay (|v| in [V_MID0, V_MID1])
            mv0, mv1 = (V_MID0 - 0.14, V_MID1 + 0.14) if sgn > 0 else (-V_MID1 - 0.14, -V_MID0 + 0.14)
            u_m_out = outward * (U_PROJ + 0.22)
            r_quad((ue, mv0, z_ov + 0.01), (ue, mv1, z_ov + 0.01), (u_m_out, mv1, z_ov_proj), (u_m_out, mv0, z_ov_proj))

        # Continuous dark-bronze eave gutters & downspouts along building flanks
        g0, g1 = (U_CORE + ov + 0.004, U_CORE + ov + 0.09) if outward > 0 else (-U_CORE - ov - 0.09, -U_CORE - ov - 0.004)
        for sgn in (1, -1):
            for ga, gb in ((V_CENT + ov + 0.02, V_ENDG0 - ov - 0.02), (V_ENDG1 + ov + 0.02, V_END)):
                va, vb = (ga, gb) if sgn > 0 else (-gb, -ga)
                roof.box(g0, g1, va, vb, z_ov - 0.12, z_ov + 0.02, "CQE_Bronze_Trim")
            for dv_ds in (V_CENT + 0.12, V_ENDG0 - 0.12, V_ENDG1 + 0.12):
                u_ds = outward * (U_CORE + 0.06)
                trim.box(u_ds - 0.038, u_ds + 0.038, sgn * dv_ds - 0.038, sgn * dv_ds + 0.038, 0.05, Z_EAVE - 0.15, "CQE_Bronze_Trim")

    # Main ridge cap & cross-gable ridge caps
    roof.box(-0.07, 0.07, -v_end_ov, v_end_ov, Z_RIDGE + 0.004, Z_RIDGE + 0.09, "CQE_Bronze_Trim")
    roof.box(-u_proj_ov, u_proj_ov, -0.06, 0.06, Z_RIDGE + 0.094, Z_RIDGE + 0.16, "CQE_Bronze_Trim")
    for sgn in (1, -1):
        eg_vc = sgn * 0.5 * (V_ENDG0 + V_ENDG1)
        roof.box(u_eg_val, u_proj_ov, eg_vc - 0.06, eg_vc + 0.06, Z_END_RIDGE + 0.004, Z_END_RIDGE + 0.08, "CQE_Bronze_Trim")
        roof.box(-u_proj_ov, -u_eg_val, eg_vc - 0.06, eg_vc + 0.06, Z_END_RIDGE + 0.004, Z_END_RIDGE + 0.08, "CQE_Bronze_Trim")

    # ALL 4 TALL TRIPLE-POT CHIMNEYS (exact match to A1, V1, V4, V5!)
    add_triple_pot_chimney(ext, trim, -V_END + 0.35, is_end=True)
    add_triple_pot_chimney(ext, trim, -8.55, is_end=False)
    add_triple_pot_chimney(ext, trim, 8.55, is_end=False)
    add_triple_pot_chimney(ext, trim, V_END - 0.35, is_end=True)

    # 2 Recessed Dark Mechanical Wells on WEST Roof Slope (visible directly in A1 & A2, tucked cleanly into roof!)
    for mv_w, has_fans in ((25.80, True), (-25.80, False)):
        roof.box(-3.65, -0.75, mv_w - 2.30, mv_w + 2.30, 12.60, 13.42, "CQE_Roof_Membrane")
        roof.box(-3.72, -0.68, mv_w - 2.36, mv_w - 2.26, 13.424, 13.56, "CQE_Bronze_Trim")
        roof.box(-3.72, -0.68, mv_w + 2.26, mv_w + 2.36, 13.424, 13.56, "CQE_Bronze_Trim")
        roof.box(-3.72, -3.62, mv_w - 2.256, mv_w + 2.256, 13.424, 13.56, "CQE_Bronze_Trim")
        if has_fans:
            for fv in (mv_w - 0.85, mv_w + 0.85):
                roof.cylinder(-2.15, fv, 13.424, 14.02, 0.42, "CQE_HVAC_Metal", segs=14)
                roof.frustum(-2.15, fv, 14.024, 14.24, 0.56, 0.14, "CQE_HVAC_Metal", segs=14)

    for mb in (ext, trim, glz, roof):
        mb.build_object(col, root)


# ---------------------------------------------------------------------------
# Sculpted Multi-Part Furniture, Staircase & Architectural Fixture Helpers
# ---------------------------------------------------------------------------
def add_wood_chair(mb, uc, vc, z, yaw_deg=0.0, wood_mat="CQE_Oak_Dark", cushion_mat="CQE_Fabric_Burgundy"):
    for su in (-1, 1):
        mb.strut((*_loc_uv(uc, vc, su * 0.20, 0.19, yaw_deg), z + 0.004),
                 (*_loc_uv(uc, vc, su * 0.17, 0.17, yaw_deg), z + 0.44), 0.016, wood_mat, segs=8)
        mb.strut((*_loc_uv(uc, vc, su * 0.20, -0.22, yaw_deg), z + 0.004),
                 (*_loc_uv(uc, vc, su * 0.17, -0.17, yaw_deg), z + 0.44), 0.016, wood_mat, segs=8)
        mb.strut((*_loc_uv(uc, vc, su * 0.17, -0.17, yaw_deg), z + 0.44),
                 (*_loc_uv(uc, vc, su * 0.16, -0.24, yaw_deg), z + 0.88), 0.014, wood_mat, segs=8)
    mb.rot_box(uc, vc, -0.20, 0.20, -0.18, 0.18, z + 0.42, z + 0.455, yaw_deg, wood_mat)
    mb.rot_box(uc, vc, -0.205, 0.205, -0.185, 0.195, z + 0.458, z + 0.502, yaw_deg, cushion_mat, taper_u=0.012)
    mb.rot_box(uc, vc, -0.16, 0.16, -0.21, -0.175, z + 0.56, z + 0.84, yaw_deg, cushion_mat, tilt_dv=-0.06)
    mb.rot_box(uc, vc, -0.18, 0.18, -0.26, -0.225, z + 0.845, z + 0.885, yaw_deg, wood_mat)


def add_swivel_chair(mb, uc, vc, z, yaw_deg=0.0, seat_mat="CQE_Fabric_Charcoal"):
    """Contoured ergonomic 5-star task swivel chair w/ curved 3-tier lumbar backrest & waterfall seat."""
    for i in range(5):
        ang = math.radians(yaw_deg + i * 72.0)
        eu, ev = uc + 0.26 * math.cos(ang), vc + 0.26 * math.sin(ang)
        mb.strut((uc, vc, z + 0.09), (eu, ev, z + 0.052), 0.012, "CQE_Chrome", segs=6)
        mb.cylinder(eu, ev, z + 0.004, z + 0.048, 0.022, "CQE_Black_Metal", segs=8)
    mb.cylinder(uc, vc, z + 0.075, z + 0.43, 0.024, "CQE_Black_Metal", segs=10)
    # Waterfall contoured cushioned seat
    mb.rot_box(uc, vc, -0.22, 0.22, -0.20, 0.16, z + 0.44, z + 0.502, yaw_deg, seat_mat, taper_u=0.016)
    p_f0 = (*_loc_uv(uc, vc, -0.20, 0.165, yaw_deg), z + 0.470)
    p_f1 = (*_loc_uv(uc, vc, 0.20, 0.165, yaw_deg), z + 0.470)
    mb.strut(p_f0, p_f1, 0.032, seat_mat, segs=10)
    # Curved lumbar spine bar
    mb.strut((*_loc_uv(uc, vc, 0.0, -0.14, yaw_deg), z + 0.43),
             (*_loc_uv(uc, vc, 0.0, -0.22, yaw_deg), z + 0.56), 0.015, "CQE_Black_Metal", segs=8)
    mb.strut((*_loc_uv(uc, vc, 0.0, -0.22, yaw_deg), z + 0.56),
             (*_loc_uv(uc, vc, 0.0, -0.255, yaw_deg), z + 0.78), 0.014, "CQE_Black_Metal", segs=8)
    # Contoured 3-segment curved lumbar backrest + side wrap bolsters (zero boxy slab!)
    mb.rot_box(uc, vc, -0.19, 0.19, -0.232, -0.196, z + 0.54, z + 0.67, yaw_deg, seat_mat, tilt_dv=-0.02, taper_u=0.012)
    mb.rot_box(uc, vc, -0.205, 0.205, -0.254, -0.218, z + 0.672, z + 0.81, yaw_deg, seat_mat, tilt_dv=-0.025, taper_u=0.012)
    mb.rot_box(uc, vc, -0.185, 0.185, -0.276, -0.242, z + 0.812, z + 0.93, yaw_deg, seat_mat, tilt_dv=-0.015, taper_u=0.022)
    for ws in (-1, 1):
        w0 = (*_loc_uv(uc, vc, ws * 0.195, -0.205, yaw_deg), z + 0.58)
        w1 = (*_loc_uv(uc, vc, ws * 0.185, -0.245, yaw_deg), z + 0.90)
        mb.strut(w0, w1, 0.022, seat_mat, segs=8)
    for side in (-1, 1):
        a0 = (*_loc_uv(uc, vc, side * 0.23, -0.02, yaw_deg), z + 0.46)
        a1 = (*_loc_uv(uc, vc, side * 0.245, -0.02, yaw_deg), z + 0.65)
        mb.strut(a0, a1, 0.012, "CQE_Black_Metal", segs=6)
        mb.rot_box(uc, vc, side * 0.23 - 0.022, side * 0.23 + 0.022, -0.13, 0.13, z + 0.655, z + 0.682, yaw_deg, "CQE_Black_Metal")


def add_sofa(mb, uc, vc, z, length=2.15, yaw_deg=0.0, mat="CQE_Leather_Cognac"):
    hl = length * 0.5
    for su in (-hl + 0.12, hl - 0.12):
        for sv in (-0.34, 0.34):
            pu, pv = _loc_uv(uc, vc, su, sv, yaw_deg)
            mb.frustum(pu, pv, z + 0.004, z + 0.11, 0.022, 0.036, "CQE_Oak_Dark", segs=8)
    mb.rot_box(uc, vc, -hl, hl, -0.42, 0.42, z + 0.114, z + 0.26, yaw_deg, mat)
    n_c = 3 if length > 1.7 else 2
    inner = length - 0.34
    cw = inner / n_c
    for ci in range(n_c):
        cu0 = -inner * 0.5 + ci * cw + 0.012
        cu1 = cu0 + cw - 0.024
        mb.rot_box(uc, vc, cu0, cu1, -0.20, 0.40, z + 0.266, z + 0.43, yaw_deg, mat, taper_u=0.012)
        mb.rot_box(uc, vc, cu0 + 0.01, cu1 - 0.01, -0.38, -0.215, z + 0.272, z + 0.78, yaw_deg, mat, tilt_dv=-0.08, taper_u=0.015)
    for side in (-1, 1):
        ac_u = side * (hl - 0.095)
        mb.rot_box(uc, vc, ac_u - 0.078, ac_u + 0.078, -0.39, 0.38, z + 0.268, z + 0.58, yaw_deg, mat)
        p0 = (*_loc_uv(uc, vc, ac_u, -0.408, yaw_deg), z + 0.60)
        p1 = (*_loc_uv(uc, vc, ac_u, 0.408, yaw_deg), z + 0.60)
        mb.strut(p0, p1, 0.096, mat, segs=12)
    pb0 = (*_loc_uv(uc, vc, -inner * 0.48, -0.33, yaw_deg), z + 0.77)
    pb1 = (*_loc_uv(uc, vc, inner * 0.48, -0.33, yaw_deg), z + 0.77)
    mb.strut(pb0, pb1, 0.070, mat, segs=10)


def add_pillow(mb, uc, vc, z_base, yaw_deg=0.0, w=0.58, d=0.34):
    """Plump rounded pillow cushion w/ soft curved edges (zero stiff wedge block!)."""
    # Smooth twin overlapping ellipsoids forming a soft plump pillow
    p0 = _loc_uv(uc, vc, -w * 0.16, 0.0, yaw_deg)
    p1 = _loc_uv(uc, vc, w * 0.16, 0.0, yaw_deg)
    mb.sphere(p0[0], p0[1], z_base + 0.068, d * 0.56, "CQE_Fabric_Cream", segs=16, rings=10, rz_scale=0.38)
    mb.sphere(p1[0], p1[1], z_base + 0.068, d * 0.56, "CQE_Fabric_Cream", segs=16, rings=10, rz_scale=0.38)
    mb.sphere(uc, vc, z_base + 0.072, d * 0.58, "CQE_Fabric_Cream", segs=16, rings=10, rz_scale=0.40)


def add_bed(mb, uc, vc, z, yaw_deg=0.0, blanket_mat="CQE_Fabric_Navy"):
    """Twin dorm oak bed w/ soft draped overhanging comforter, folded sheet cuff & plump rounded pillow!"""
    mb.rot_box(uc, vc, -0.96, 0.96, -0.48, 0.48, z + 0.28, z + 0.36, yaw_deg, "CQE_Oak_Honey")
    for su in (-0.92, 0.92):
        for sv in (-0.44, 0.44):
            mb.rot_box(uc, vc, su - 0.032, su + 0.032, sv - 0.032, sv + 0.032, z + 0.006, z + 0.278, yaw_deg, "CQE_Oak_Honey")
    mb.rot_box(uc, vc, -0.97, -0.91, -0.49, 0.49, z + 0.364, z + 1.04, yaw_deg, "CQE_Oak_Honey")
    mb.rot_box(uc, vc, -0.90, 0.92, -0.45, 0.45, z + 0.364, z + 0.555, yaw_deg, "CQE_Porcelain")
    # Folded crisp cream top-sheet cuff across upper bed (strictly disjoint from comforter & mattress!)
    mb.rot_box(uc, vc, -0.48, -0.32, -0.46, 0.46, z + 0.562, z + 0.604, yaw_deg, "CQE_Fabric_Cream", taper_u=0.015)
    # Soft draped comforter w/ rolled rounded top cuff, rounded foot fold & overhanging side skirts (0 SAT @ 5.2mm!)
    mb.rot_box(uc, vc, -0.28, 0.92, -0.465, 0.465, z + 0.562, z + 0.628, yaw_deg, blanket_mat, taper_u=0.025)
    # Rolled soft comforter folds along head edge, foot edge & both draped sides
    for ru in (-0.27, 0.91):
        q0 = (*_loc_uv(uc, vc, ru, -0.455, yaw_deg), z + 0.602)
        q1 = (*_loc_uv(uc, vc, ru, 0.455, yaw_deg), z + 0.602)
        mb.strut(q0, q1, 0.032, blanket_mat, segs=10)
    for sv in (-0.486, 0.486):
        mb.rot_box(uc, vc, -0.27, 0.91, sv - 0.014, sv + 0.014, z + 0.39, z + 0.595, yaw_deg, blanket_mat)
        s0 = (*_loc_uv(uc, vc, -0.26, sv, yaw_deg), z + 0.600)
        s1 = (*_loc_uv(uc, vc, 0.90, sv, yaw_deg), z + 0.600)
        mb.strut(s0, s1, 0.024, blanket_mat, segs=8)
    mb.rot_box(uc, vc, 0.934, 0.964, -0.47, 0.47, z + 0.39, z + 0.595, yaw_deg, blanket_mat)
    pu, pv = _loc_uv(uc, vc, -0.68, 0.0, yaw_deg)
    add_pillow(mb, pu, pv, z + 0.562, yaw_deg=yaw_deg + 90.0, w=0.58, d=0.34)


def add_potted_plant(mb, uc, vc, z, scale=1.0):
    r = 0.21 * scale; h = 0.42 * scale
    mb.frustum(uc, vc, z + 0.004, z + h, r * 0.74, r, "CQE_Porcelain", segs=16)
    mb.cylinder(uc, vc, z + h - 0.045, z + h - 0.014, r * 0.84, "CQE_Oak_Dark", segs=12)
    for du, dv, ht in ((0.0, 0.0, 1.22), (-0.11, 0.09, 1.10), (0.12, -0.08, 1.12), (-0.08, -0.11, 1.02), (0.10, 0.10, 1.04)):
        mb.strut((uc, vc, z + h), (uc + du * scale, vc + dv * scale, z + ht * scale), 0.012 * scale, "CQE_Oak_Dark", segs=6)
    for i, (du, dv, dz, lr) in enumerate((
        (0.00, 0.00, 1.24, 0.21), (-0.13, 0.10, 1.14, 0.16), (0.14, -0.09, 1.16, 0.16),
        (-0.10, -0.12, 1.06, 0.15), (0.11, 0.12, 1.08, 0.15), (0.02, -0.04, 1.38, 0.15),
    )):
        mb.sphere(uc + du * scale, vc + dv * scale, z + dz * scale, lr * scale,
                  "CQE_Plant_Leaf" if i % 2 == 0 else "CQE_Plant_Leaf_Dark", segs=12, rings=8, rz_scale=0.88)


def add_door_casing_v(mb, u0, u1, v0, v1, z0, z1, mat="CQE_Oak_Dark", t=0.055):
    mb.box(u0 - 0.024, u1 + 0.024, v0 + 0.004, v0 + t, z0, z1 - t - 0.004, mat)
    mb.box(u0 - 0.024, u1 + 0.024, v1 - t, v1 - 0.004, z0, z1 - t - 0.004, mat)
    mb.box(u0 - 0.024, u1 + 0.024, v0 + 0.004, v1 - 0.004, z1 - t, z1 - 0.004, mat)


def add_door_casing_u(mb, u0, u1, v0, v1, z0, z1, mat="CQE_Oak_Dark", t=0.055):
    mb.box(u0 + 0.004, u0 + t, v0 - 0.024, v1 + 0.024, z0, z1 - t - 0.004, mat)
    mb.box(u1 - t, u1 - 0.004, v0 - 0.024, v1 + 0.024, z0, z1 - t - 0.004, mat)
    mb.box(u0 + 0.004, u1 - 0.004, v0 - 0.024, v1 + 0.024, z1 - t, z1 - 0.004, mat)


def add_ceiling_drum(mb, uc, vc, z_ceil, r=0.22):
    mb.cylinder(uc, vc, z_ceil - 0.036, z_ceil - 0.006, r + 0.02, "CQE_Brass", segs=14)
    mb.cylinder(uc, vc, z_ceil - 0.112, z_ceil - 0.038, r, "CQE_Lamp_Glow", segs=14)


def add_ceiling_troffer(mb, uc, vc, z_ceil, su=0.58, sv=1.18):
    mb.box(uc - su * 0.5, uc + su * 0.5, vc - sv * 0.5, vc + sv * 0.5, z_ceil - 0.032, z_ceil - 0.006, "CQE_Stainless")
    mb.box(uc - su * 0.44, uc + su * 0.44, vc - sv * 0.46, vc + sv * 0.46, z_ceil - 0.038, z_ceil - 0.033, "CQE_Lamp_Glow")


def add_switchback_stair(mb, u_center, v_bot, v_land, z_bot, z_top, width=2.45):
    """Code-compliant switchback staircase w/ smooth sloped plaster soffits, dark nosings, sloped oak handrails & dense balusters!"""
    z_mid = 0.5 * (z_bot + z_top)
    n_st = 8
    hw = width * 0.5
    fw = hw - 0.08
    sgn = 1.0 if v_land > v_bot else -1.0
    run = abs(v_land - v_bot) - 1.15
    step_d = run / n_st
    v_run_end = v_bot + sgn * run

    # Flight 1 (right half u in [u_center+0.06, u_center+hw], rising from v_bot toward v_run_end)
    ua1, ub1 = u_center + 0.06, u_center + hw
    for i in range(n_st):
        zs = z_bot + (z_mid - z_bot) * (i + 1) / n_st
        va = v_bot + sgn * step_d * i
        vb = v_bot + sgn * step_d * (i + 1)
        v_lo, v_hi = min(va, vb), max(va, vb)
        mb.box(ua1, ub1, v_lo + 0.003, v_hi - 0.003, zs - 0.13, zs, "CQE_Concrete")
        mb.box(ua1 - 0.01, ub1 + 0.01, v_lo + 0.002, v_hi - 0.002, zs + 0.002, zs + 0.034, "CQE_Oak_Dark")
    # Smooth sloped plaster underside carriage soffit completely enclosing step bottoms (0 sawtooth!)
    mb.quad((ub1, v_bot, z_bot - 0.14), (ua1, v_bot, z_bot - 0.14),
            (ua1, v_run_end, z_mid - 0.22), (ub1, v_run_end, z_mid - 0.22), "CQE_Plaster_Cream")
    mb.quad((ua1, v_bot, z_bot - 0.14), (ub1, v_bot, z_bot - 0.14),
            (ub1, v_run_end, z_mid - 0.22), (ua1, v_run_end, z_mid - 0.22), "CQE_Plaster_Cream")
    mb.strut((ua1 - 0.02, v_bot, z_bot + 0.06), (ua1 - 0.02, v_run_end, z_mid + 0.06), 0.052, "CQE_Oak_Dark", segs=6)
    mb.strut((ub1 + 0.02, v_bot, z_bot + 0.06), (ub1 + 0.02, v_run_end, z_mid + 0.06), 0.052, "CQE_Oak_Dark", segs=6)

    # Mid-landing slab (v between v_run_end and v_land) anchored solidly on structural corner support columns (0 floating slab!)
    la, lb = min(v_run_end, v_land), max(v_run_end, v_land)
    mb.box(u_center - hw, u_center + hw, la, lb, z_mid - 0.22, z_mid, "CQE_Plaster_Cream")
    mb.box(u_center - hw + 0.01, u_center + hw - 0.01, la + 0.01, lb - 0.01, z_mid + 0.002, z_mid + 0.034, "CQE_Oak_Dark")
    # Structural floor-to-underside oak/plaster support columns under ALL outer corners of mid-landing (zero cantilever!)
    for col_u in (u_center - hw + 0.07, u_center + hw - 0.07):
        for col_v in (la + 0.07, lb - 0.07):
            mb.box(col_u - 0.065, col_u + 0.065, col_v - 0.065, col_v + 0.065, z_bot + 0.006, z_mid - 0.224, "CQE_Oak_Dark")
    # Mid-landing outer side guardrails terminated cleanly into solid oak corner newel posts (0 floating stub ends!)
    for side_u in (u_center - hw + 0.035, u_center + hw - 0.035):
        mb.box(side_u - 0.042, side_u + 0.042, la + 0.005, la + 0.088, z_mid + 0.038, z_mid + 1.05, "CQE_Oak_Dark")
        mb.box(side_u - 0.042, side_u + 0.042, lb - 0.088, lb - 0.005, z_mid + 0.038, z_mid + 1.05, "CQE_Oak_Dark")
        mb.box(side_u - 0.026, side_u + 0.026, la + 0.086, lb - 0.086, z_mid + 0.96, z_mid + 1.02, "CQE_Oak_Dark")
        for bi in range(1, 7):
            bv_m = la + 0.08 + (lb - la - 0.16) * bi / 7.0
            mb.box(side_u - 0.01, side_u + 0.01, bv_m - 0.01, bv_m + 0.01, z_mid + 0.038, z_mid + 0.956, "CQE_Wrought_Iron")

    # Flight 2 (left half u in [u_center-hw, u_center-0.06], rising back from v_run_end toward v_bot)
    ua2, ub2 = u_center - hw, u_center - 0.06
    for i in range(n_st):
        zs = z_mid + (z_top - z_mid) * (i + 1) / n_st
        va = v_run_end - sgn * step_d * i
        vb = v_run_end - sgn * step_d * (i + 1)
        v_lo, v_hi = min(va, vb), max(va, vb)
        mb.box(ua2, ub2, v_lo + 0.003, v_hi - 0.003, zs - 0.13, zs, "CQE_Concrete")
        mb.box(ua2 - 0.01, ub2 + 0.01, v_lo + 0.002, v_hi - 0.002, zs + 0.002, zs + 0.034, "CQE_Oak_Dark")
    mb.quad((ua2, v_run_end, z_mid - 0.22), (ub2, v_run_end, z_mid - 0.22),
            (ub2, v_bot, z_top - 0.22), (ua2, v_bot, z_top - 0.22), "CQE_Plaster_Cream")
    mb.quad((ub2, v_run_end, z_mid - 0.22), (ua2, v_run_end, z_mid - 0.22),
            (ua2, v_bot, z_top - 0.22), (ub2, v_bot, z_top - 0.22), "CQE_Plaster_Cream")
    mb.strut((ub2 + 0.02, v_run_end, z_mid + 0.06), (ub2 + 0.02, v_bot, z_top + 0.06), 0.052, "CQE_Oak_Dark", segs=6)
    mb.strut((ua2 - 0.02, v_run_end, z_mid + 0.06), (ua2 - 0.02, v_bot, z_top + 0.06), 0.052, "CQE_Oak_Dark", segs=6)

    # Continuous sloped oak handrails joined cleanly into corner newel posts on BOTH inner & outer stair edges!
    mb.strut((ua1 - 0.02, v_bot, z_bot + 0.98), (ua1 - 0.02, v_run_end, z_mid + 0.98), 0.026, "CQE_Oak_Dark", segs=8)
    mb.strut((ub2 + 0.02, v_run_end, z_mid + 0.98), (ub2 + 0.02, v_bot, z_top + 0.98), 0.026, "CQE_Oak_Dark", segs=8)
    # Outer sloped flight handrails joining mid-landing corner newels smoothly down/up along both flights!
    mb.strut((u_center + hw - 0.035, v_bot, z_bot + 0.98), (u_center + hw - 0.035, v_run_end, z_mid + 0.98), 0.026, "CQE_Oak_Dark", segs=8)
    mb.strut((u_center - hw + 0.035, v_run_end, z_mid + 0.98), (u_center - hw + 0.035, v_bot, z_top + 0.98), 0.026, "CQE_Oak_Dark", segs=8)
    # Bottom & mid-landing inner/outer newel posts (single centered inner newel at mid-landing, 0 duplicate stacking across flights!)
    mb.box(u_center - 0.045, u_center + 0.045, v_bot - 0.04, v_bot + 0.04, z_bot + 0.012, z_bot + 1.05, "CQE_Oak_Dark")
    mb.box(u_center + hw + 0.012, u_center + hw + 0.088, v_bot - 0.036, v_bot + 0.036, z_bot + 0.012, z_bot + 1.05, "CQE_Oak_Dark")
    mb.box(u_center - 0.045, u_center + 0.045, v_run_end - 0.04, v_run_end + 0.04, z_mid + 0.038, z_mid + 1.05, "CQE_Oak_Dark")
    for bi in range(1, 14):
        t = bi / 14.0
        bv1 = v_bot + sgn * run * t; bz1 = z_bot + (z_mid - z_bot) * t
        mb.box(ua1 - 0.03, ua1 - 0.01, bv1 - 0.01, bv1 + 0.01, bz1 + 0.06, bz1 + 0.96, "CQE_Wrought_Iron")
        mb.box(u_center + hw - 0.045, u_center + hw - 0.025, bv1 - 0.01, bv1 + 0.01, bz1 + 0.06, bz1 + 0.96, "CQE_Wrought_Iron")
        bv2 = v_run_end - sgn * run * t; bz2 = z_mid + (z_top - z_mid) * t
        mb.box(ub2 + 0.01, ub2 + 0.03, bv2 - 0.01, bv2 + 0.01, bz2 + 0.06, bz2 + 0.96, "CQE_Wrought_Iron")
        mb.box(u_center - hw + 0.025, u_center - hw + 0.045, bv2 - 0.01, bv2 + 0.01, bz2 + 0.06, bz2 + 0.96, "CQE_Wrought_Iron")


def add_double_suite(mb, side_sgn, v0, v1, z_fl, z_ceil, bmat="CQE_Fabric_Navy"):
    """Furnished Cary East Renovated Double Suite (2 beds w/ pillows, 2 desks w/ monitors/lamps/swivel chairs, 4-drawer dressers & wall art!)."""
    # side_sgn = +1 (East wing u in [+1.22, +5.90]) or -1 (West wing u in [-5.90, -1.22])
    ua, ub = (1.24, 5.88) if side_sgn > 0 else (-5.88, -1.24)
    um = 0.5 * (ua + ub)
    vm = 0.5 * (v0 + v1)
    # Physical brass ceiling drum + continuous dark-oak baseboards
    add_ceiling_drum(mb, um, vm, z_ceil, r=0.20)
    mb.box(ua + 0.02, ub - 0.02, v0 + 0.01, v0 + 0.038, z_fl + 0.004, z_fl + 0.12, "CQE_Oak_Dark")
    mb.box(ua + 0.02, ub - 0.02, v1 - 0.038, v1 - 0.01, z_fl + 0.004, z_fl + 0.12, "CQE_Oak_Dark")
    # Two oak beds placed cleanly toward corridor (leaving >0.40 m clear aisle between bed & desk swivel chair!)
    bed_u = ua + 1.88 if side_sgn > 0 else ub - 1.88
    add_bed(mb, bed_u, v0 + 0.72, z_fl, yaw_deg=0.0 if side_sgn > 0 else 180.0, blanket_mat=bmat)
    add_bed(mb, bed_u, v1 - 0.72, z_fl, yaw_deg=0.0 if side_sgn > 0 else 180.0, blanket_mat="CQE_Fabric_Burgundy" if bmat == "CQE_Fabric_Navy" else "CQE_Fabric_Navy")
    # Twin study desks near exterior window end + bezel monitors + keyboards + green brass desk lamps + 5-star swivel chairs
    du_desk = ub - 0.62 if side_sgn > 0 else ua + 0.62
    for dv_d, ch_dir in ((v0 + 0.68, 1.0), (v1 - 0.68, -1.0)):
        mb.box(du_desk - 0.34, du_desk + 0.34, dv_d - 0.56, dv_d + 0.56, z_fl + 0.72, z_fl + 0.765, "CQE_Oak_Honey")
        mb.box(du_desk - 0.32, du_desk + 0.32, dv_d - 0.54, dv_d - 0.24, z_fl + 0.006, z_fl + 0.718, "CQE_Oak_Honey")
        mb.box(du_desk - 0.32, du_desk + 0.32, dv_d + 0.24, dv_d + 0.54, z_fl + 0.006, z_fl + 0.718, "CQE_Oak_Honey")
        mb.box(du_desk - 0.04, du_desk + 0.04, dv_d - 0.24, dv_d + 0.24, z_fl + 0.80, z_fl + 1.15, "CQE_Black_Metal")
        mb.box(du_desk - 0.048, du_desk + 0.048, dv_d - 0.21, dv_d + 0.21, z_fl + 0.83, z_fl + 1.12, "CQE_Screen_Dark")
        mb.cylinder(du_desk, dv_d + ch_dir * 0.40, z_fl + 0.768, z_fl + 0.795, 0.055, "CQE_Brass", segs=8)
        mb.cylinder(du_desk, dv_d + ch_dir * 0.40, z_fl + 0.798, z_fl + 1.06, 0.010, "CQE_Brass", segs=6)
        mb.frustum(du_desk, dv_d + ch_dir * 0.40, z_fl + 1.04, z_fl + 1.16, 0.11, 0.05, "CQE_Book_Green", segs=10)
        mb.cylinder(du_desk, dv_d + ch_dir * 0.40, z_fl + 1.01, z_fl + 1.05, 0.04, "CQE_Lamp_Glow", segs=8)
        ch_u = du_desk - 0.56 if side_sgn > 0 else du_desk + 0.56
        add_swivel_chair(mb, ch_u, dv_d, z_fl, yaw_deg=-90.0 if side_sgn > 0 else 90.0, seat_mat="CQE_Fabric_Charcoal")
    # Articulated 3-drawer low walnut dresser neatly between twin desks under window sill (0.68 m < 0.72 m sill, 0 bed/door collision!)
    dr_u0, dr_u1 = (ub - 0.50, ub - 0.06) if side_sgn > 0 else (ua + 0.06, ua + 0.50)
    dr_v0, dr_v1 = vm - 0.48, vm + 0.48
    mb.box(dr_u0, dr_u1, dr_v0, dr_v1, z_fl + 0.006, z_fl + 0.68, "CQE_Oak_Dark")
    df_u0, df_u1 = (dr_u0 - 0.022, dr_u0 - 0.002) if side_sgn > 0 else (dr_u1 + 0.002, dr_u1 + 0.022)
    ph_u0, ph_u1 = (dr_u0 - 0.044, dr_u0 - 0.024) if side_sgn > 0 else (dr_u1 + 0.024, dr_u1 + 0.044)
    for dzi in range(3):
        dz0 = z_fl + 0.07 + dzi * 0.20
        mb.box(df_u0, df_u1, dr_v0 + 0.05, dr_v1 - 0.05, dz0, dz0 + 0.165, "CQE_Walnut")
        for pv_h in (dr_v0 + 0.28, dr_v1 - 0.28):
            mb.box(ph_u0, ph_u1, pv_h - 0.05, pv_h + 0.05, dz0 + 0.072, dz0 + 0.098, "CQE_Brass")
    # Framed Purdue campus painting mounted cleanly on solid divider wall above Bed 2 (0 doorway overlap!)
    pa_u0, pa_u1 = (ua + 1.50, ua + 2.40) if side_sgn > 0 else (ub - 2.40, ub - 1.50)
    mb.box(pa_u0, pa_u1, v1 - 0.046, v1 - 0.012, z_fl + 1.42, z_fl + 2.08, "CQE_Oak_Dark")
    mb.quad((pa_u0 + 0.05, v1 - 0.054, z_fl + 1.47), (pa_u1 - 0.05, v1 - 0.054, z_fl + 1.47),
            (pa_u1 - 0.05, v1 - 0.054, z_fl + 2.03), (pa_u0 + 0.05, v1 - 0.054, z_fl + 2.03),
            "CQE_Painting_Mat", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])


def add_suite_bathroom(mb, side_sgn, v0, v1, z_fl, z_ceil):
    """Renovated Cary East Semi-Private Tiled Suite Bathroom (horizontal subway tile, 2 recessed porcelain sinks, shaker vanity, mirror, toilet & glass shower!)."""
    ua, ub = (1.24, 5.88) if side_sgn > 0 else (-5.88, -1.24)
    um = 0.5 * (ua + ub); vm = 0.5 * (v0 + v1)
    # Ceramic tile floor + continuous flush horizontal running-bond glazed white subway tile (floor-to-ceiling inside shower, 0 floating plaque!)
    mb.box(ua + 0.01, ub - 0.01, v0 + 0.01, v1 - 0.01, z_fl + 0.004, z_fl + 0.022, "CQE_Tile_Bath")
    sw_u0, sw_u1 = (2.28, ub - 0.01) if side_sgn > 0 else (ua + 0.01, -2.28)
    shu0, shu1 = (3.30, 4.60) if side_sgn > 0 else (-4.60, -3.30)
    mb.box(sw_u0, sw_u1, v0 + 0.01, v0 + 0.036, z_fl + 0.026, z_fl + 1.32, "CQE_Tile_Subway")
    # North wall split cleanly into wainscot | flush floor-to-ceiling shower surround | wainscot (identical tile scale, 0 shadow seam!)
    mb.box(sw_u0, shu0 - 0.004, v1 - 0.036, v1 - 0.01, z_fl + 0.026, z_fl + 1.32, "CQE_Tile_Subway")
    mb.box(shu0, shu1, v1 - 0.036, v1 - 0.01, z_fl + 0.026, z_fl + 2.24, "CQE_Tile_Subway")
    mb.box(shu1 + 0.004, sw_u1, v1 - 0.036, v1 - 0.01, z_fl + 0.026, z_fl + 1.32, "CQE_Tile_Subway")
    add_ceiling_drum(mb, um, vm, z_ceil, r=0.20)
    # Double-basin Oak & Quartz Vanity strictly on 100% SOLID south wall [2.35..4.55] (completely clear of doorway [1.36..2.16]!)
    vu0, vu1 = (2.38, 4.58) if side_sgn > 0 else (-4.58, -2.38)
    mb.box(vu0 + 0.04, vu1 - 0.04, v0 + 0.04, v0 + 0.54, z_fl + 0.026, z_fl + 0.12, "CQE_Black_Metal")  # Toe-kick
    mb.box(vu0, vu1, v0 + 0.04, v0 + 0.62, z_fl + 0.124, z_fl + 0.716, "CQE_Oak_Dark")                   # Lower carcass strictly below basins!
    mb.box(vu0, vu1, v0 + 0.56, v0 + 0.62, z_fl + 0.718, z_fl + 0.796, "CQE_Oak_Dark")                   # Front apron
    mb.box(vu0, vu0 + 0.06, v0 + 0.04, v0 + 0.556, z_fl + 0.718, z_fl + 0.796, "CQE_Oak_Dark")
    mb.box(vu1 - 0.06, vu1, v0 + 0.04, v0 + 0.556, z_fl + 0.718, z_fl + 0.796, "CQE_Oak_Dark")
    # 4 Shaker walnut doors + chrome pulls
    dw = (vu1 - vu0 - 0.16) / 4.0
    for di in range(4):
        du0 = vu0 + 0.04 + di * (dw + 0.026)
        du1 = du0 + dw
        mb.box(du0, du1, v0 + 0.624, v0 + 0.646, z_fl + 0.16, z_fl + 0.75, "CQE_Walnut")
        pu_h = du1 - 0.05 if di % 2 == 0 else du0 + 0.05
        mb.box(pu_h - 0.012, pu_h + 0.012, v0 + 0.648, v0 + 0.672, z_fl + 0.52, z_fl + 0.66, "CQE_Chrome")
    # Punched white quartz countertop + 2 recessed pure-white porcelain sink basins + drains + chrome gooseneck faucets
    mb.box(vu0 - 0.02, vu1 + 0.02, v0 + 0.038, v0 + 0.16, z_fl + 0.80, z_fl + 0.88, "CQE_Quartz_White")
    mb.box(vu0 - 0.02, vu1 + 0.02, v0 + 0.56, v0 + 0.68, z_fl + 0.80, z_fl + 0.88, "CQE_Quartz_White")
    su_c = (vu0 + 0.58, vu1 - 0.58)
    spans = [vu0 - 0.02, su_c[0] - 0.24, su_c[0] + 0.24, su_c[1] - 0.24, su_c[1] + 0.24, vu1 + 0.02]
    for si in range(0, len(spans), 2):
        mb.box(spans[si], spans[si + 1], v0 + 0.164, v0 + 0.556, z_fl + 0.80, z_fl + 0.88, "CQE_Quartz_White")
    for sku in su_c:
        mb.box(sku - 0.236, sku + 0.236, v0 + 0.17, v0 + 0.55, z_fl + 0.72, z_fl + 0.75, "CQE_Porcelain")
        mb.box(sku - 0.236, sku - 0.196, v0 + 0.17, v0 + 0.55, z_fl + 0.754, z_fl + 0.885, "CQE_Porcelain")
        mb.box(sku + 0.196, sku + 0.236, v0 + 0.17, v0 + 0.55, z_fl + 0.754, z_fl + 0.885, "CQE_Porcelain")
        mb.box(sku - 0.192, sku + 0.192, v0 + 0.17, v0 + 0.21, z_fl + 0.754, z_fl + 0.885, "CQE_Porcelain")
        mb.box(sku - 0.192, sku + 0.192, v0 + 0.51, v0 + 0.55, z_fl + 0.754, z_fl + 0.885, "CQE_Porcelain")
        mb.cylinder(sku, v0 + 0.36, z_fl + 0.752, z_fl + 0.762, 0.034, "CQE_Black_Metal", segs=10)
        mb.cylinder(sku, v0 + 0.10, z_fl + 0.882, z_fl + 0.905, 0.030, "CQE_Chrome", segs=10)
        mb.strut((sku, v0 + 0.10, z_fl + 0.90), (sku, v0 + 0.14, z_fl + 1.06), 0.012, "CQE_Chrome", segs=8)
        mb.strut((sku, v0 + 0.14, z_fl + 1.06), (sku, v0 + 0.28, z_fl + 1.01), 0.011, "CQE_Chrome", segs=8)
        mb.cylinder(sku, v0 + 0.09, z_fl + 2.08, z_fl + 2.22, 0.050, "CQE_Lamp_Glow", segs=10)
    # Oak-framed full-width mirror strictly on solid wall v0
    mb.box(vu0 + 0.02, vu1 - 0.02, v0 + 0.038, v0 + 0.066, z_fl + 1.02, z_fl + 2.02, "CQE_Oak_Dark")
    mb.box(vu0 + 0.08, vu1 - 0.08, v0 + 0.068, v0 + 0.088, z_fl + 1.08, z_fl + 1.96, "CQE_Mirror")
    # Porcelain toilet + walk-in glass shower cleanly clear of BOTH doorway [1.36..2.16] AND exterior window wall!
    tu = 2.72 if side_sgn > 0 else -2.72
    mb.box(tu - 0.21, tu + 0.21, v1 - 0.24, v1 - 0.05, z_fl + 0.40, z_fl + 0.82, "CQE_Porcelain")
    mb.cylinder(tu, v1 - 0.44, z_fl + 0.026, z_fl + 0.40, 0.19, "CQE_Porcelain", segs=12)
    mb.cylinder(tu, v1 - 0.44, z_fl + 0.404, z_fl + 0.43, 0.205, "CQE_Quartz_White", segs=12)
    # Crystal-clear chrome-framed walk-in glass shower cleanly clear of exterior window!
    mb.box(shu0, shu1, v1 - 1.10, v1 - 0.04, z_fl + 0.026, z_fl + 0.10, "CQE_Quartz_White")
    mb.cylinder(0.5 * (shu0 + shu1), v1 - 0.56, z_fl + 0.102, z_fl + 0.11, 0.045, "CQE_Chrome", segs=10)
    mb.box(shu0 + 0.022, shu1 - 0.022, v1 - 1.105, v1 - 1.085, z_fl + 0.104, z_fl + 2.10, "CQE_Glass_Shower")
    mb.box(shu0, shu1, v1 - 1.12, v1 - 1.07, z_fl + 2.104, z_fl + 2.15, "CQE_Chrome")
    mb.box(shu0 - 0.02, shu0 + 0.02, v1 - 1.12, v1 - 1.07, z_fl + 0.104, z_fl + 2.10, "CQE_Chrome")
    mb.box(shu1 - 0.02, shu1 + 0.02, v1 - 1.12, v1 - 1.07, z_fl + 0.104, z_fl + 2.10, "CQE_Chrome")
    mb.strut((0.5 * (shu0 + shu1), v1 - 0.042, z_fl + 2.02), (0.5 * (shu0 + shu1), v1 - 0.28, z_fl + 1.94), 0.014, "CQE_Chrome", segs=8)
    mb.frustum(0.5 * (shu0 + shu1), v1 - 0.30, z_fl + 1.88, z_fl + 1.94, 0.06, 0.02, "CQE_Chrome", segs=10)
    mb.cylinder(0.5 * (shu0 + shu1), v1 - 0.068, z_fl + 1.18, z_fl + 1.24, 0.055, "CQE_Chrome", segs=10)


# ---------------------------------------------------------------------------
# 4-Level Walkable Interior (Basement Rec/Lounge + F1 Commons/Suites + F2/F3 Suites + Attic)
# ---------------------------------------------------------------------------
def build_interior(col, root):
    st = MeshBuilder("CQE_Interior_Structure")
    bsm = MeshBuilder("CQE_Interior_Basement")
    f1 = MeshBuilder("CQE_Interior_F1_Commons")
    f2 = MeshBuilder("CQE_Interior_F2_Suites")
    f3 = MeshBuilder("CQE_Interior_F3_Suites")

    # =========================================================================
    # 1. STRUCTURAL SLABS, CEILINGS & FINISHED PERIMETER PLASTER LININGS (0 raw brick!)
    # =========================================================================
    # Basement slab extending airtight into ALL 10 projecting-bay alcoves (ZERO perimeter blue-sky floor slits!)
    st.box(-U_CORE + 0.36, U_CORE - 0.36, -V_END + 0.36, V_END - 0.36, Z_BSM - 0.18, Z_BSM, "CQE_Concrete")
    for sgn_u in (1, -1):
        ua_b, ub_b = (U_CORE - 0.356, U_PROJ - WALL_T + 0.06) if sgn_u > 0 else (-U_PROJ + WALL_T - 0.06, -U_CORE + 0.356)
        for va_b, vb_b, b_fmat in (
            (-V_ENDG1 + 0.38, -V_ENDG0 - 0.38, "CQE_Tile_Bath"),
            (-V_MID1 + 0.38, -V_MID0 - 0.38, "CQE_Tile_Bath"),
            (-V_CENT + 0.38, V_CENT - 0.38, "CQE_Carpet_Lounge"),
            (V_MID0 + 0.38, V_MID1 - 0.38, "CQE_Oak_Floor"),
            (V_ENDG0 + 0.38, V_ENDG1 - 0.38, "CQE_Oak_Floor"),
        ):
            st.box(ua_b, ub_b, va_b, vb_b, Z_BSM - 0.18, Z_BSM, "CQE_Concrete")
            bsm.box(ua_b, ub_b, va_b + 0.02, vb_b - 0.02, Z_BSM + 0.004, Z_BSM + 0.018, b_fmat)
    # Basement floor finishes: Lounge carpet + terrazzo gallery + game oak + laundry tile (extending cleanly into plaster walls!)
    bsm.box(-5.96, 5.96, -12.0, 12.0, Z_BSM + 0.004, Z_BSM + 0.016, "CQE_Carpet_Lounge")
    bsm.box(-5.96, -3.20, -12.0, 12.0, Z_BSM + 0.018, Z_BSM + 0.026, "CQE_Terrazzo_Foyer")
    bsm.box(-5.96, 5.96, 12.02, 40.58, Z_BSM + 0.004, Z_BSM + 0.018, "CQE_Oak_Floor")
    bsm.box(-5.96, 5.96, -40.58, -12.02, Z_BSM + 0.004, Z_BSM + 0.018, "CQE_Tile_Bath")

    # Helper for structural floor/ceiling slabs cleanly split around the 3 stairwells!
    # End Stairwells cleanly tucked in EAST bay [u in +1.25..+3.65] -> 100% unobstructed full-height central entry vestibules [-1.5..+1.24]!
    def add_level_slab(z_ceil_below, z_fl_above, ceil_mat, floor_mat_wing, floor_mat_cent):
        for u0, u1, v0, v1, fm in [
            (-5.96, 5.96, -37.28, -7.14, floor_mat_wing),
            (-5.96, 5.96, -7.13, 3.84, floor_mat_cent),
            (-5.96, 2.04, 3.85, 7.13, floor_mat_cent),
            (4.96, 5.96, 3.85, 7.13, floor_mat_cent),
            (-5.96, 5.96, 7.14, 37.28, floor_mat_wing),
            # Unobstructed North & South End Vestibules (u in [-5.96..+1.24]) + East flanking slab (u in [+3.66..+5.96])!
            (-5.96, 1.24, 37.30, 40.53, floor_mat_cent if abs(z_fl_above - Z_F1) < 0.2 else floor_mat_wing),
            (3.66, 5.96, 37.30, 40.53, floor_mat_wing),
            (-5.96, 1.24, -40.53, -37.30, floor_mat_cent if abs(z_fl_above - Z_F1) < 0.2 else floor_mat_wing),
            (3.66, 5.96, -40.53, -37.30, floor_mat_wing),
        ]:
            st.box(u0, u1, v0, v1, z_ceil_below, z_ceil_below + 0.05, ceil_mat)
            st.box(u0, u1, v0, v1, z_ceil_below + 0.054, z_fl_above - 0.054, "CQE_Concrete")
            st.box(u0, u1, v0, v1, z_fl_above - 0.05, z_fl_above, fm)
        # Floor extensions into the 5 projecting East & West bay alcoves (skip open East Central Stairwell [3.84..6.75]!)
        for sgn_u in (1, -1):
            ua, ub = (5.97, U_PROJ - WALL_T - 0.01) if sgn_u > 0 else (-U_PROJ + WALL_T + 0.01, -5.97)
            bay_vs = ((-V_ENDG1 + 0.39, -V_ENDG0 - 0.39), (-V_MID1 + 0.39, -V_MID0 - 0.39),
                      (-V_CENT + 0.39, 3.84 if sgn_u > 0 else V_CENT - 0.39),
                      (V_MID0 + 0.39, V_MID1 - 0.39), (V_ENDG0 + 0.39, V_ENDG1 - 0.39))
            for va, vb in bay_vs:
                st.box(ua, ub, va, vb, z_ceil_below, z_ceil_below + 0.05, ceil_mat)
                st.box(ua, ub, va, vb, z_fl_above - 0.05, z_fl_above, floor_mat_cent if abs(va) < 8 else floor_mat_wing)

    add_level_slab(Z_BSM_CEIL, Z_F1, "CQE_Ceiling_ACT", "CQE_Carpet_Suite", "CQE_Oak_Floor")
    add_level_slab(Z_F1_CEIL, Z_F2, "CQE_Ceiling_Plaster", "CQE_Carpet_Suite", "CQE_Carpet_Hall")
    add_level_slab(Z_F2_CEIL, Z_F3, "CQE_Ceiling_Plaster", "CQE_Carpet_Suite", "CQE_Carpet_Hall")
    # F3 Ceiling / Attic Floor slab (solid across entire core!)
    st.box(-5.96, 5.96, -40.58, 40.58, Z_F3_CEIL, Z_F3_CEIL + 0.05, "CQE_Ceiling_Plaster")
    st.box(-5.96, 5.96, -40.58, 40.58, Z_F3_CEIL + 0.054, Z_EAVE, "CQE_Oak_Floor")
    # Terrazzo runner in F1 North & South central entry vestibules (100% unobstructed from entry door to corridor, clear of guardrail!)
    f1.box(-1.55, 1.18, 37.38, 40.50, Z_F1 + 0.004, Z_F1 + 0.016, "CQE_Terrazzo_Foyer")
    f1.box(-1.55, 1.18, -40.50, -37.38, Z_F1 + 0.004, Z_F1 + 0.016, "CQE_Terrazzo_Foyer")

    # Finished Interior Perimeter Plaster Linings strictly inset inside EVERY brick wall (punched at every window!)
    z_bsm_w = (0.24, 1.04)
    z_f1_w = (2.10, 3.84)
    z_f2_w = (5.20, 6.94)
    z_f3_w = (8.30, 10.04)
    level_bands = [
        (Z_BSM + 0.012, Z_BSM_CEIL - 0.008, z_bsm_w, "CQE_Plaster_Cream"),
        (Z_F1 + 0.012, Z_F1_CEIL - 0.008, z_f1_w, "CQE_Plaster_Cream"),
        (Z_F2 + 0.012, Z_F2_CEIL - 0.008, z_f2_w, "CQE_Plaster_White"),
        (Z_F3 + 0.012, Z_F3_CEIL - 0.008, z_f3_w, "CQE_Plaster_White"),
    ]
    for outward in (1, -1):
        u_lc0, u_lc1 = (U_CORE - WALL_T - 0.075, U_CORE - WALL_T - 0.006) if outward > 0 else (-U_CORE + WALL_T + 0.006, -U_CORE + WALL_T + 0.075)
        u_lp0, u_lp1 = (U_PROJ - WALL_T - 0.075, U_PROJ - WALL_T - 0.006) if outward > 0 else (-U_PROJ + WALL_T + 0.006, -U_PROJ + WALL_T + 0.075)
        for z0_l, z1_l, zw, pmat in level_bands:
            is_f1 = (z0_l > 1.0 and z0_l < 2.0)
            is_bsm = (z0_l < 0.0)
            # Central pavilion lining
            c_ops = [(-5.45, -4.05, *zw), (4.05, 5.45, *zw)] if is_bsm else (
                [(-1.36, 1.36, Z_F1, Z_F1 + 2.74), (-5.82, -3.68, *zw), (3.68, 5.82, *zw)] if is_f1 else
                [(-5.82, -3.68, *zw), (-1.07, 1.07, *zw), (3.68, 5.82, *zw)]
            )
            st.wall_v(u_lp0, u_lp1, -V_CENT + 0.434, V_CENT - 0.434, z0_l, z1_l, pmat, openings=c_ops)
            for sgn in (1, -1):
                def sv(a, b): return (a, b) if sgn > 0 else (-b, -a)
                # Inner 3-window recessed bay (spans full cheek wall thickness to seal 100% of projecting-bay corners!)
                va, vb = sv(V_CENT - WALL_T + 0.004, V_MID0 + WALL_T - 0.004)
                w_in = [(sgn * c - (0.52 if is_bsm else 0.56), sgn * c + (0.52 if is_bsm else 0.56), *zw) for c in (8.52, 10.97, 13.42)]
                st.wall_v(u_lc0, u_lc1, va, vb, z0_l, z1_l, pmat, openings=w_in)
                # Mid-wing projecting bay
                va, vb = sv(V_MID0 + 0.434, V_MID1 - 0.434)
                mc = sgn * 0.5 * (V_MID0 + V_MID1)
                w_m = [(mc - (0.95 if is_bsm else 1.07), mc + (0.95 if is_bsm else 1.07), *zw)]
                st.wall_v(u_lp0, u_lp1, va, vb, z0_l, z1_l, pmat, openings=w_m)
                # Outer 3-window recessed bay (spans full cheek wall thickness!)
                va, vb = sv(V_MID1 - WALL_T + 0.004, V_ENDG0 + WALL_T - 0.004)
                w_ou = [(sgn * c - (0.52 if is_bsm else 0.56), sgn * c + (0.52 if is_bsm else 0.56), *zw) for c in (22.24, 24.69, 27.14)]
                st.wall_v(u_lc0, u_lc1, va, vb, z0_l, z1_l, pmat, openings=w_ou)
                # End projecting cross-gable bay
                va, vb = sv(V_ENDG0 + 0.434, V_ENDG1 - 0.434)
                w_eg = [(sgn * c - (0.52 if is_bsm else 0.58), sgn * c + (0.52 if is_bsm else 0.58), *zw) for c in (30.25, 32.92, 35.59)]
                st.wall_v(u_lp0, u_lp1, va, vb, z0_l, z1_l, pmat, openings=w_eg)
                # End recessed corner bay (spans full cheek wall thickness!)
                va, vb = sv(V_ENDG1 - WALL_T + 0.004, V_END - WALL_T - 0.08)
                cc = sgn * 39.05
                w_c = [(cc - (0.50 if is_bsm else 0.56), cc + (0.50 if is_bsm else 0.56), *zw)]
                st.wall_v(u_lc0, u_lc1, va, vb, z0_l, z1_l, pmat, openings=w_c)
                # Full-depth interior plaster cheek return panels sealing ALL 10 projecting-bay corners airtight (0 raw brick/stone!)
                uc_a, uc_b = (U_CORE - WALL_T - 0.075, U_PROJ - WALL_T - 0.014) if outward > 0 else (-U_PROJ + WALL_T + 0.014, -U_CORE + WALL_T + 0.075)
                for v_ck, ck_in in ((V_CENT - WALL_T, -1), (V_MID0 + WALL_T, 1), (V_MID1 - WALL_T, -1),
                                    (V_ENDG0 + WALL_T, 1), (V_ENDG1 - WALL_T, -1)):
                    v_pos = sgn * v_ck
                    v_sh = sgn * ck_in
                    va_k, vb_k = (v_pos + 0.004, v_pos + 0.070) if v_sh > 0 else (v_pos - 0.070, v_pos - 0.004)
                    st.box(uc_a, uc_b, va_k, vb_k, z0_l, z1_l, pmat)
    # North & South gable end interior plaster linings + continuous slab-band shaft strips (ZERO raw red brick in stairwells!)
    for outward in (1, -1):
        v_l0, v_l1 = (V_END - WALL_T - 0.075, V_END - WALL_T - 0.006) if outward > 0 else (-V_END + WALL_T + 0.006, -V_END + WALL_T + 0.075)
        for z0_l, z1_l, zw, pmat in level_bands:
            is_f1 = (z0_l > 1.0 and z0_l < 2.0)
            is_bsm = (z0_l < 0.0)
            e_ops = [(-4.80, -3.70, *zw), (3.70, 4.80, *zw)] if is_bsm else (
                [(-0.98, 0.98, Z_F1, Z_F1 + 2.50), (-4.84, -3.66, *zw), (3.66, 4.84, *zw)] if is_f1 else
                [(-4.84, -3.66, *zw), (-1.07, 1.07, *zw), (3.66, 4.84, *zw)]
            )
            st.wall_u(-5.93, 5.93, v_l0, v_l1, z0_l, z1_l, pmat, openings=e_ops)
        # Seal inter-floor slab-thickness gaps (Z_BSM_CEIL..Z_F1, Z_F1_CEIL..Z_F2, Z_F2_CEIL..Z_F3) across end stairwell shafts!
        for zb_a, zb_b, pmat_b in ((Z_BSM_CEIL - 0.004, Z_F1 + 0.008, "CQE_Plaster_Cream"),
                                   (Z_F1_CEIL - 0.004, Z_F2 + 0.008, "CQE_Plaster_White"),
                                   (Z_F2_CEIL - 0.004, Z_F3 + 0.008, "CQE_Plaster_White")):
            st.box(-5.93, 5.93, v_l0, v_l1, zb_a, zb_b, pmat_b)
    # Seal inter-floor slab-thickness bands along East Central Stairwell exterior wall (v in [3.86..6.70]) too!
    u_lp0_e, u_lp1_e = U_PROJ - WALL_T - 0.075, U_PROJ - WALL_T - 0.006
    for zb_a, zb_b, pmat_b in ((Z_BSM_CEIL - 0.004, Z_F1 + 0.008, "CQE_Plaster_Cream"),
                               (Z_F1_CEIL - 0.004, Z_F2 + 0.008, "CQE_Plaster_White"),
                               (Z_F2_CEIL - 0.004, Z_F3 + 0.008, "CQE_Plaster_White")):
        st.box(u_lp0_e, u_lp1_e, 3.86, V_CENT - 0.436, zb_a, zb_b, pmat_b)

    # =========================================================================
    # 2. BASEMENT / GARDEN LEVEL (Z_BSM=-1.65: Renovated Cary TV Lounge + Game Room + Laundry)
    # =========================================================================
    # Partition separating TV Lounge [-12..+12], Game Room [+12..+37], Laundry [-37..-12]
    st.wall_u(-5.92, 5.92, 11.92, 12.08, Z_BSM + 0.02, Z_BSM_CEIL - 0.01, "CQE_Plaster_Cream",
              openings=[(-1.40, 1.40, Z_BSM + 0.02, Z_BSM + 2.35)])
    st.wall_u(-5.92, 5.92, -12.08, -11.92, Z_BSM + 0.02, Z_BSM_CEIL - 0.01, "CQE_Plaster_Cream",
              openings=[(-1.40, 1.40, Z_BSM + 0.02, Z_BSM + 2.35)])
    add_door_casing_u(bsm, -1.40, 1.40, 11.92, 12.08, Z_BSM + 0.02, Z_BSM + 2.35, "CQE_Oak_Dark")
    add_door_casing_u(bsm, -1.40, 1.40, -12.08, -11.92, Z_BSM + 0.02, Z_BSM + 2.35, "CQE_Oak_Dark")
    # Cary Renovated TV & Student Lounge (inspired directly by pbuildings:2685!)
    for col_v in (-5.20, 0.0, 5.20):
        bsm.cylinder(-3.15, col_v, Z_BSM + 0.028, Z_BSM_CEIL - 0.008, 0.34, "CQE_Plaster_Cream", segs=36)
        bsm.cylinder(-3.15, col_v, Z_BSM + 0.028, Z_BSM + 0.14, 0.355, "CQE_Oak_Dark", segs=36)
    # Plush 2-part L-sectional in warm tan fabric facing 75" wall TV + walnut coffee table (0 SAT overlaps!)
    add_sofa(bsm, 1.35, 0.0, Z_BSM + 0.02, length=2.80, yaw_deg=-90.0, mat="CQE_Fabric_Tan")
    add_sofa(bsm, 2.85, -2.05, Z_BSM + 0.02, length=2.20, yaw_deg=0.0, mat="CQE_Fabric_Tan")
    bsm.box(2.55, 3.65, -0.75, 0.75, Z_BSM + 0.42, Z_BSM + 0.47, "CQE_Walnut")
    for lu in (2.68, 3.52):
        for lv in (-0.64, 0.64):
            bsm.cylinder(lu, lv, Z_BSM + 0.02, Z_BSM + 0.418, 0.024, "CQE_Walnut", segs=8)
    bsm.box(5.78, 5.88, -1.35, 1.35, Z_BSM + 1.05, Z_BSM + 2.25, "CQE_Black_Metal")
    bsm.box(5.74, 5.776, -1.28, 1.28, Z_BSM + 1.12, Z_BSM + 2.18, "CQE_Screen_Dark")
    # Basement dark-oak perimeter baseboards in Lounge & Game Room
    bsm.box(5.90, 5.936, -11.90, -7.15, Z_BSM + 0.02, Z_BSM + 0.14, "CQE_Oak_Dark")
    bsm.box(5.90, 5.936, 7.15, 11.90, Z_BSM + 0.02, Z_BSM + 0.14, "CQE_Oak_Dark")
    bsm.box(6.32, 6.352, -6.68, 6.68, Z_BSM + 0.02, Z_BSM + 0.14, "CQE_Oak_Dark")
    bsm.box(5.90, 5.932, 12.10, 14.78, Z_BSM + 0.02, Z_BSM + 0.14, "CQE_Oak_Dark")
    bsm.box(6.32, 6.352, 15.28, 20.38, Z_BSM + 0.02, Z_BSM + 0.14, "CQE_Oak_Dark")
    bsm.box(5.90, 5.932, 20.88, 28.50, Z_BSM + 0.02, Z_BSM + 0.14, "CQE_Oak_Dark")
    # 4 Smooth Round Honey-Oak Cafe Study Tables w/ Sculpted Burgundy Chairs (pbuildings:2685!)
    for tu, tv in ((1.60, -6.50), (1.60, 6.50), (-1.20, -7.20), (-1.20, 7.20)):
        bsm.cylinder(tu, tv, Z_BSM + 0.72, Z_BSM + 0.765, 0.62, "CQE_Oak_Honey", segs=28)
        bsm.cylinder(tu, tv, Z_BSM + 0.02, Z_BSM + 0.718, 0.055, "CQE_Black_Metal", segs=12)
        bsm.cylinder(tu, tv, Z_BSM + 0.02, Z_BSM + 0.045, 0.32, "CQE_Black_Metal", segs=16)
        for ci in range(4):
            a_deg = ci * 90.0 + 45.0
            cu, cv = _loc_uv(tu, tv, 0.0, -0.84, a_deg)
            add_wood_chair(bsm, cu, cv, Z_BSM + 0.018, yaw_deg=a_deg, wood_mat="CQE_Black_Metal", cushion_mat="CQE_Fabric_Burgundy")
    # Stocked Illuminated Snack & Beverage Vending Machines along West wall (CQE_Vending_Mat, ZERO blown-out white block!)
    for vv in (-2.60, -1.35):
        bsm.box(-5.82, -5.02, vv - 0.50, vv + 0.50, Z_BSM + 0.028, Z_BSM + 1.94, "CQE_Black_Metal")
        bsm.quad((-5.012, vv - 0.45, Z_BSM + 0.12), (-5.012, vv + 0.45, Z_BSM + 0.12),
                 (-5.012, vv + 0.45, Z_BSM + 1.88), (-5.012, vv - 0.45, Z_BSM + 1.88),
                 "CQE_Vending_Mat", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for lv in (-8.0, -4.0, 0.0, 4.0, 8.0):
        add_ceiling_drum(bsm, 1.40, lv, Z_BSM_CEIL, r=0.24)
        add_ceiling_drum(bsm, -4.40, lv, Z_BSM_CEIL, r=0.22)
    # Basement North Game & Recreation Hall (v=+12..+37: Pool Table, Ping-Pong, Foosball, Air Hockey, Pub Tables & Lounge!)
    bsm.box(-0.65, 0.65, 16.5, 19.0, Z_BSM + 0.70, Z_BSM + 0.82, "CQE_Oak_Dark")
    bsm.box(-0.52, 0.52, 16.62, 18.88, Z_BSM + 0.824, Z_BSM + 0.848, "CQE_Felt_Pool")
    bsm.box(-0.65, -0.524, 16.62, 18.88, Z_BSM + 0.824, Z_BSM + 0.895, "CQE_Oak_Dark")
    bsm.box(0.524, 0.65, 16.62, 18.88, Z_BSM + 0.824, Z_BSM + 0.895, "CQE_Oak_Dark")
    bsm.box(-0.65, 0.65, 16.50, 16.616, Z_BSM + 0.824, Z_BSM + 0.895, "CQE_Oak_Dark")
    bsm.box(-0.65, 0.65, 18.884, 19.00, Z_BSM + 0.824, Z_BSM + 0.895, "CQE_Oak_Dark")
    # 6 dark recessed corner & side drop pockets + full regulation 15-ball racked triangle + cue ball
    for pu_pk in (-0.495, 0.495):
        for pv_pk in (16.645, 17.75, 18.855):
            bsm.cylinder(pu_pk, pv_pk, Z_BSM + 0.850, Z_BSM + 0.858, 0.044, "CQE_Black_Metal", segs=12)
    for row in range(5):
        for cb in range(row + 1):
            bsm.sphere((cb - row * 0.5) * 0.060, 18.08 + row * 0.056, Z_BSM + 0.876, 0.028,
                       ("CQE_Book_Gold", "CQE_Book_Red", "CQE_Fabric_Navy", "CQE_Black_Metal", "CQE_Book_Green")[(row + cb) % 5], segs=12, rings=8)
    bsm.sphere(0.0, 17.15, Z_BSM + 0.876, 0.028, "CQE_Porcelain", segs=12, rings=8)
    # Walnut wall cue rack + 4 wooden pool cues mounted cleanly on 100% SOLID South partition wall (v=12.12, ZERO window overlap!)
    bsm.box(2.20, 3.20, 12.09, 12.16, Z_BSM + 1.55, Z_BSM + 1.63, "CQE_Oak_Dark")
    bsm.box(2.20, 3.20, 12.09, 12.16, Z_BSM + 0.42, Z_BSM + 0.50, "CQE_Oak_Dark")
    for qu in (2.36, 2.58, 2.80, 3.02):
        bsm.cylinder(qu, 12.13, Z_BSM + 0.46, Z_BSM + 1.92, 0.011, "CQE_Oak_Honey", segs=8)
    for lu in (-0.48, 0.48):
        for lv in (16.72, 18.78):
            bsm.cylinder(lu, lv, Z_BSM + 0.02, Z_BSM + 0.698, 0.052, "CQE_Oak_Dark", segs=10)
    bsm.box(-0.05, 0.05, 17.0, 18.5, Z_BSM + 2.25, Z_BSM + 2.31, "CQE_Brass")
    for rv_r in (17.25, 18.25):
        bsm.cylinder(0.0, rv_r, Z_BSM + 2.314, Z_BSM_CEIL - 0.036, 0.014, "CQE_Brass", segs=8)
        bsm.cylinder(0.0, rv_r, Z_BSM_CEIL - 0.034, Z_BSM_CEIL - 0.006, 0.072, "CQE_Brass", segs=10)
    for pv_s in (17.20, 17.75, 18.30):
        bsm.frustum(0.0, pv_s, Z_BSM + 2.04, Z_BSM + 2.25, 0.16, 0.055, "CQE_Book_Green", segs=14)
        bsm.cylinder(0.0, pv_s, Z_BSM + 2.01, Z_BSM + 2.05, 0.055, "CQE_Lamp_Glow", segs=10)
    # Ping-pong table w/ grounded 4-leg steel frame + cognac lounge sofa
    bsm.box(-0.75, 0.75, 22.8, 25.4, Z_BSM + 0.74, Z_BSM + 0.78, "CQE_PingPong_Blue")
    bsm.box(-0.78, 0.78, 24.08, 24.12, Z_BSM + 0.784, Z_BSM + 0.94, "CQE_Porcelain")
    for lu_p in (-0.60, 0.60):
        for lv_p in (23.08, 25.12):
            bsm.cylinder(lu_p, lv_p, Z_BSM + 0.02, Z_BSM + 0.738, 0.024, "CQE_Black_Metal", segs=8)
    bsm.box(-0.62, 0.62, 23.06, 23.10, Z_BSM + 0.24, Z_BSM + 0.28, "CQE_Black_Metal")
    bsm.box(-0.62, 0.62, 25.10, 25.14, Z_BSM + 0.24, Z_BSM + 0.28, "CQE_Black_Metal")
    add_sofa(bsm, -3.40, 17.8, Z_BSM + 0.02, length=2.20, yaw_deg=-90.0, mat="CQE_Leather_Cognac")
    # Far-North Game Hall furnishings (v=28..36: Foosball Table + Air-Hockey Table + Spectator Pub Tables + Lounge!)
    # 1. Tournament Foosball Table at (-2.2, 29.8)
    bsm.box(-2.62, -1.78, 29.05, 30.55, Z_BSM + 0.72, Z_BSM + 0.88, "CQE_Oak_Dark")
    bsm.box(-2.54, -1.86, 29.13, 30.47, Z_BSM + 0.884, Z_BSM + 0.896, "CQE_Felt_Pool")
    for fu in (-2.54, -1.86):
        for fv in (29.15, 30.45):
            bsm.box(fu - 0.04, fu + 0.04, fv - 0.04, fv + 0.04, Z_BSM + 0.02, Z_BSM + 0.718, "CQE_Black_Metal")
    for rv_f in (29.32, 29.55, 29.80, 30.05, 30.28):
        bsm.strut((-2.88, rv_f, Z_BSM + 0.84), (-1.52, rv_f, Z_BSM + 0.84), 0.011, "CQE_Chrome", segs=8)
    # 2. Air-Hockey Table at (+2.2, 29.8)
    bsm.box(1.55, 2.85, 28.80, 30.80, Z_BSM + 0.74, Z_BSM + 0.84, "CQE_Black_Metal")
    bsm.box(1.63, 2.77, 28.88, 30.72, Z_BSM + 0.844, Z_BSM + 0.858, "CQE_Porcelain")
    bsm.box(1.63, 2.77, 29.78, 29.82, Z_BSM + 0.862, Z_BSM + 0.866, "CQE_Book_Red")
    for au in (1.72, 2.68):
        for av in (29.02, 30.58):
            bsm.box(au - 0.05, au + 0.05, av - 0.05, av + 0.05, Z_BSM + 0.02, Z_BSM + 0.738, "CQE_Black_Metal")
    # 3. North Spectator Seating & Round Cafe Tables (v=34.0) + Full Ceiling Troffer Grid across Game Hall!
    for tu_g in (-2.60, 2.60):
        bsm.cylinder(tu_g, 34.0, Z_BSM + 0.72, Z_BSM + 0.765, 0.58, "CQE_Oak_Honey", segs=24)
        bsm.cylinder(tu_g, 34.0, Z_BSM + 0.02, Z_BSM + 0.718, 0.05, "CQE_Black_Metal", segs=12)
        bsm.cylinder(tu_g, 34.0, Z_BSM + 0.02, Z_BSM + 0.045, 0.30, "CQE_Black_Metal", segs=16)
        for ci in range(4):
            a_deg = ci * 90.0 + 45.0
            cu, cv = _loc_uv(tu_g, 34.0, 0.0, -0.82, a_deg)
            add_wood_chair(bsm, cu, cv, Z_BSM + 0.018, yaw_deg=a_deg, wood_mat="CQE_Black_Metal", cushion_mat="CQE_Fabric_Burgundy")
    add_sofa(bsm, -3.55, 25.2, Z_BSM + 0.02, length=2.20, yaw_deg=-90.0, mat="CQE_Fabric_Tan")
    for tv_g in (14.5, 21.0, 24.5, 29.8, 34.5):
        add_ceiling_troffer(bsm, -2.4, tv_g, Z_BSM_CEIL)
        add_ceiling_troffer(bsm, 2.4, tv_g, Z_BSM_CEIL)

    # South Basement Commercial Student Laundry Suite (-24.5..-12.0) & Group Study/Bike Annex (-37.2..-24.5)!
    st.wall_u(-5.92, 5.92, -24.58, -24.42, Z_BSM + 0.02, Z_BSM_CEIL - 0.01, "CQE_Plaster_Cream",
              openings=[(-1.20, 1.20, Z_BSM + 0.02, Z_BSM + 2.35)])
    add_door_casing_u(bsm, -1.20, 1.20, -24.58, -24.42, Z_BSM + 0.02, Z_BSM + 2.35, "CQE_Oak_Dark")
    # 8 Detailed Commercial Front-Loading Washers along East Wall (-13.6..-22.0) + Control Panels & Glass Drums
    for wi, lv_w in enumerate((-13.8, -14.95, -16.1, -17.25, -18.4, -19.55, -20.7, -21.85)):
        bsm.box(4.88, 5.82, lv_w - 0.44, lv_w + 0.44, Z_BSM + 0.02, Z_BSM + 1.06, "CQE_Porcelain")
        bsm.box(4.84, 5.80, lv_w - 0.44, lv_w + 0.44, Z_BSM + 1.064, Z_BSM + 1.22, "CQE_Stainless")
        bsm.box(4.82, 4.84, lv_w - 0.34, lv_w + 0.34, Z_BSM + 1.09, Z_BSM + 1.19, "CQE_Black_Metal")
        bsm.strut((4.876, lv_w, Z_BSM + 0.56), (4.82, lv_w, Z_BSM + 0.56), 0.26, "CQE_Chrome", segs=16)
        bsm.strut((4.818, lv_w, Z_BSM + 0.56), (4.80, lv_w, Z_BSM + 0.56), 0.19, "CQE_Screen_Dark", segs=16)
    # 8 Stacked Commercial Dryers along West Wall (-13.8..-21.85)
    for lv_d in (-13.8, -14.95, -16.1, -17.25, -18.4, -19.55, -20.7, -21.85):
        bsm.box(-5.82, -4.88, lv_d - 0.44, lv_d + 0.44, Z_BSM + 0.02, Z_BSM + 1.98, "CQE_Porcelain")
        bsm.box(-4.88, -4.84, lv_d - 0.42, lv_d + 0.42, Z_BSM + 0.94, Z_BSM + 1.08, "CQE_Stainless")
        for zd in (0.50, 1.50):
            bsm.strut((-4.876, lv_d, Z_BSM + zd), (-4.82, lv_d, Z_BSM + zd), 0.26, "CQE_Chrome", segs=16)
            bsm.strut((-4.818, lv_d, Z_BSM + zd), (-4.80, lv_d, Z_BSM + zd), 0.19, "CQE_Screen_Dark", segs=16)
    # 2 Central Butcher-Block Oak Laundry Folding Tables w/ Folded Laundry Stacks & 2 Rolling Chrome Laundry Carts!
    for fv_t in (-15.8, -19.8):
        bsm.box(-0.75, 0.75, fv_t - 1.15, fv_t + 1.15, Z_BSM + 0.84, Z_BSM + 0.90, "CQE_Oak_Honey")
        bsm.box(-0.68, 0.68, fv_t - 1.05, fv_t + 1.05, Z_BSM + 0.22, Z_BSM + 0.26, "CQE_Stainless")
        for fu in (-0.64, 0.64):
            for fv in (fv_t - 1.02, fv_t + 1.02):
                bsm.cylinder(fu, fv, Z_BSM + 0.02, Z_BSM + 0.838, 0.026, "CQE_Stainless", segs=10)
        # Folded linen stacks on folding tables
        bsm.box(-0.42, 0.05, fv_t - 0.55, fv_t - 0.12, Z_BSM + 0.904, Z_BSM + 1.02, "CQE_Fabric_Navy")
        bsm.box(0.14, 0.52, fv_t + 0.15, fv_t + 0.58, Z_BSM + 0.904, Z_BSM + 1.00, "CQE_Fabric_Cream")
    # Rolling Chrome Laundry Carts + Waiting Bench
    for cu_l, cv_l in ((2.55, -15.2), (-2.55, -18.8)):
        bsm.box(cu_l - 0.36, cu_l + 0.36, cv_l - 0.52, cv_l + 0.52, Z_BSM + 0.22, Z_BSM + 0.72, "CQE_Stainless")
        bsm.box(cu_l - 0.32, cu_l + 0.32, cv_l - 0.48, cv_l + 0.48, Z_BSM + 0.26, Z_BSM + 0.76, "CQE_Fabric_Cream")
        for wu in (cu_l - 0.30, cu_l + 0.30):
            for wv in (cv_l - 0.44, cv_l + 0.44):
                bsm.cylinder(wu, wv, Z_BSM + 0.02, Z_BSM + 0.218, 0.045, "CQE_Black_Metal", segs=10)
    bsm.box(-3.10, -1.70, -13.20, -12.60, Z_BSM + 0.44, Z_BSM + 0.50, "CQE_Oak_Honey")
    for bu_b in (-2.95, -1.85):
        bsm.box(bu_b - 0.04, bu_b + 0.04, -13.15, -12.65, Z_BSM + 0.02, Z_BSM + 0.438, "CQE_Black_Metal")
    # Full Ceiling Troffer Lighting Grid across Laundry Room (-14..-22.5)
    for tv_l in (-14.2, -17.8, -21.6):
        add_ceiling_troffer(bsm, -2.5, tv_l, Z_BSM_CEIL)
        add_ceiling_troffer(bsm, 2.5, tv_l, Z_BSM_CEIL)
    # South Basement Group Study & Bike Annex (-37.0..-24.6): 3 Study Tables + Chairs + Bike Racks + Ceiling Troffers!
    for sv_a in (-27.8, -31.8):
        bsm.box(-2.40, 2.40, sv_a - 0.62, sv_a + 0.62, Z_BSM + 0.72, Z_BSM + 0.77, "CQE_Walnut")
        for lu_a in (-2.15, 2.15):
            for lv_a in (sv_a - 0.48, sv_a + 0.48):
                bsm.cylinder(lu_a, lv_a, Z_BSM + 0.02, Z_BSM + 0.718, 0.030, "CQE_Black_Metal", segs=8)
        for su_a in (-1.40, 0.0, 1.40):
            add_wood_chair(bsm, su_a, sv_a - 0.88, Z_BSM + 0.02, yaw_deg=0.0, wood_mat="CQE_Black_Metal", cushion_mat="CQE_Fabric_Burgundy")
            add_wood_chair(bsm, su_a, sv_a + 0.88, Z_BSM + 0.02, yaw_deg=180.0, wood_mat="CQE_Black_Metal", cushion_mat="CQE_Fabric_Burgundy")
    for tv_a in (-27.8, -32.8):
        add_ceiling_troffer(bsm, -2.4, tv_a, Z_BSM_CEIL)
        add_ceiling_troffer(bsm, 2.4, tv_a, Z_BSM_CEIL)

    # =========================================================================
    # 3. FLOOR 1 CENTRAL GRAND ENTRY VESTIBULE & HERITAGE COMMONS LOUNGE (Z_F1=1.38)
    # =========================================================================
    # Checkered Terrazzo Entry Gallery running straight East-West between both Tudor Portals!
    f1.box(-6.34, 6.34, -1.65, 1.65, Z_F1 + 0.004, Z_F1 + 0.016, "CQE_Terrazzo_Foyer")
    # Partition walls separating Central Commons [-7.14..+7.14] from North & South residential corridors
    st.wall_u(-5.92, 5.92, -7.18, -7.02, Z_F1 + 0.012, Z_F1_CEIL - 0.01, "CQE_Plaster_Cream",
              openings=[(-1.10, 1.10, Z_F1 + 0.012, Z_F1 + 2.50)])
    st.wall_u(-5.92, 5.92, 7.02, 7.18, Z_F1 + 0.012, Z_F1_CEIL - 0.01, "CQE_Plaster_Cream",
              openings=[(-1.10, 1.10, Z_F1 + 0.012, Z_F1 + 2.50)])
    add_door_casing_u(f1, -1.10, 1.10, -7.18, -7.02, Z_F1 + 0.012, Z_F1 + 2.50, "CQE_Oak_Dark", t=0.07)
    add_door_casing_u(f1, -1.10, 1.10, 7.02, 7.18, Z_F1 + 0.012, Z_F1 + 2.50, "CQE_Oak_Dark", t=0.07)
    # Framed Wall-to-Wall Coffered Dark-Oak Ceiling Grid in F1 Heritage Commons (split cleanly around fireplace!)
    f1.box(-5.90, -4.61, -7.01, -6.81, Z_F1_CEIL - 0.22, Z_F1_CEIL - 0.016, "CQE_Oak_Dark")
    f1.box(-2.29, 5.90, -7.01, -6.81, Z_F1_CEIL - 0.22, Z_F1_CEIL - 0.016, "CQE_Oak_Dark")
    f1.box(-5.90, 5.90, 6.81, 7.01, Z_F1_CEIL - 0.22, Z_F1_CEIL - 0.016, "CQE_Oak_Dark")
    f1.box(-5.90, -5.70, -6.806, 6.806, Z_F1_CEIL - 0.216, Z_F1_CEIL - 0.020, "CQE_Oak_Dark")
    f1.box(5.70, 5.90, -6.806, 6.806, Z_F1_CEIL - 0.216, Z_F1_CEIL - 0.020, "CQE_Oak_Dark")
    for bv in (-3.60, -1.55, 1.55, 3.60):
        f1.box(-5.696, 5.696, bv - 0.10, bv + 0.10, Z_F1_CEIL - 0.204, Z_F1_CEIL - 0.032, "CQE_Oak_Dark")
    for bu in (-2.10, 2.10):
        f1.box(bu - 0.10, bu + 0.10, -6.806, 3.49, Z_F1_CEIL - 0.216, Z_F1_CEIL - 0.020, "CQE_Oak_Dark")
    # Twin 8-arm Brass Chandeliers in Heritage Commons
    for cv_ch in (-4.40, 0.0):
        f1.cylinder(0.0, cv_ch, Z_F1_CEIL - 0.85, Z_F1_CEIL - 0.01, 0.018, "CQE_Brass", segs=8)
        for ci in range(8):
            ang = 2.0 * math.pi * ci / 8.0
            lx, ly = 0.56 * math.cos(ang), cv_ch + 0.56 * math.sin(ang)
            f1.strut((0.0, cv_ch, Z_F1_CEIL - 0.85), (lx, ly, Z_F1_CEIL - 0.82), 0.011, "CQE_Brass", segs=6)
            f1.cylinder(lx, ly, Z_F1_CEIL - 0.81, Z_F1_CEIL - 0.64, 0.044, "CQE_Lamp_Glow", segs=8)
    # Carved Indiana Limestone Commons Fireplace on South-West wall (u in [-4.7, -2.3], v=-7.00..-6.25)
    f1.box(-4.60, -2.30, -7.01, -6.28, Z_F1 + 0.006, Z_F1_CEIL - 0.012, "CQE_Limestone")
    f1.box(-4.80, -2.10, -6.27, -5.85, Z_F1 + 0.004, Z_F1 + 0.08, "CQE_Limestone")
    f1.box(-4.72, -2.18, -6.98, -6.12, Z_F1 + 1.46, Z_F1 + 1.60, "CQE_Oak_Dark")
    f1.box(-4.02, -2.88, -6.276, -6.18, Z_F1 + 0.086, Z_F1 + 1.12, "CQE_Black_Metal")
    f1.box(-3.80, -3.10, -6.176, -6.10, Z_F1 + 0.12, Z_F1 + 0.42, "CQE_Fire_Glow")
    for lu_f in (-3.65, -3.45, -3.25):
        f1.strut((lu_f - 0.12, -6.08, Z_F1 + 0.16), (lu_f + 0.12, -6.14, Z_F1 + 0.24), 0.040, "CQE_Oak_Dark", segs=8)
    # Framed Purdue Heritage Campus Painting above Fireplace Mantel
    f1.box(-4.22, -2.68, -6.276, -6.21, Z_F1 + 1.84, Z_F1 + 2.74, "CQE_Oak_Dark")
    f1.quad((-4.16, -6.204, Z_F1 + 1.90), (-2.74, -6.204, Z_F1 + 1.90),
            (-2.74, -6.204, Z_F1 + 2.68), (-4.16, -6.204, Z_F1 + 2.68),
            "CQE_Painting_Mat", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # Brass-Framed "CARY QUADRANGLE EAST - EST. 1928" Heritage Directory Plaque on solid North Commons wall (left-to-right UV!)
    f1.box(-4.10, -2.30, 6.95, 7.01, Z_F1 + 1.38, Z_F1 + 2.24, "CQE_Brass")
    f1.quad((-2.34, 6.942, Z_F1 + 1.42), (-4.06, 6.942, Z_F1 + 1.42),
            (-4.06, 6.942, Z_F1 + 2.20), (-2.34, 6.942, Z_F1 + 2.20),
            "CQE_Plaque_Mat", uvs=[(1, 0), (0, 0), (0, 1), (1, 1)])
    # Bordered Collegiate Heritage Rug + Rolled-Arm Chesterfield Leather Sofas + Walnut Coffee Table + Botanical Ficus Plants
    f1.box(-5.10, 4.90, -5.60, -2.10, Z_F1 + 0.004, Z_F1 + 0.012, "CQE_Fabric_Burgundy")
    f1.quad((-5.10, -5.60, Z_F1 + 0.020), (4.90, -5.60, Z_F1 + 0.020),
            (4.90, -2.10, Z_F1 + 0.020), (-5.10, -2.10, Z_F1 + 0.020),
            "CQE_Rug_Mat", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    add_sofa(f1, -3.45, -3.20, Z_F1 + 0.022, length=2.25, yaw_deg=180.0, mat="CQE_Leather_Cognac")
    add_sofa(f1, 2.80, -4.60, Z_F1 + 0.022, length=2.25, yaw_deg=0.0, mat="CQE_Leather_Cognac")
    add_sofa(f1, 2.80, -2.60, Z_F1 + 0.022, length=2.25, yaw_deg=180.0, mat="CQE_Fabric_Burgundy")
    # Walnut Commons Coffee Table + Books
    f1.box(2.05, 3.55, -3.95, -3.25, Z_F1 + 0.42, Z_F1 + 0.47, "CQE_Walnut")
    for lu in (2.18, 3.42):
        for lv in (-3.84, -3.36):
            f1.cylinder(lu, lv, Z_F1 + 0.018, Z_F1 + 0.418, 0.024, "CQE_Walnut", segs=8)
    f1.box(2.55, 2.95, -3.72, -3.48, Z_F1 + 0.474, Z_F1 + 0.52, "CQE_Book_Gold")
    add_potted_plant(f1, -5.45, -6.20, Z_F1, scale=1.05)
    add_potted_plant(f1, 5.45, -6.20, Z_F1, scale=1.05)
    add_potted_plant(f1, -5.45, 6.20, Z_F1, scale=1.05)
    # Continuous dark-oak baseboards in F1 Commons (split cleanly around SW limestone fireplace!)
    f1.box(-5.90, -4.62, -7.016, -6.98, Z_F1 + 0.004, Z_F1 + 0.14, "CQE_Oak_Dark")
    f1.box(-2.28, -1.12, -7.016, -6.98, Z_F1 + 0.004, Z_F1 + 0.14, "CQE_Oak_Dark")
    f1.box(1.12, 5.90, -7.016, -6.98, Z_F1 + 0.004, Z_F1 + 0.14, "CQE_Oak_Dark")
    f1.box(-5.90, -1.12, 6.98, 7.016, Z_F1 + 0.004, Z_F1 + 0.14, "CQE_Oak_Dark")
    f1.box(1.12, 5.90, 6.98, 7.016, Z_F1 + 0.004, Z_F1 + 0.14, "CQE_Oak_Dark")

    # =========================================================================
    # 4. ALL 3 FULL-HEIGHT CODE-COMPLIANT SWITCHBACK STAIRWELLS (Bsm -> F1 -> F2 -> F3)
    # =========================================================================
    for z_b, z_t in ((Z_BSM, Z_F1), (Z_F1, Z_F2), (Z_F2, Z_F3)):
        # Central Main Switchback Staircase (u_center=3.50, v=3.95..7.00)
        add_switchback_stair(f1, 3.50, 3.95, 6.95, z_b, z_t, width=2.50)
        # North & South Gable-End Switchback Stairwells neatly in EAST pier bay (u_center=+2.45, u in [1.35..3.55] -> 100% clear of entry doors & gable windows!)
        add_switchback_stair(f1, 2.45, 37.42, 40.42, z_b, z_t, width=2.20)
        add_switchback_stair(f1, 2.45, -37.42, -40.42, z_b, z_t, width=2.20)
    # Code-compliant 3-sided Oak & Wrought-Iron Balcony Guardrails around Central & End Stairwells on F1, F2 & F3!
    for z_fl_g, mb_g in ((Z_F1, f1), (Z_F2, f2), (Z_F3, f3)):
        # Central stairwell: West edge (u=2.04, v=3.85..7.00) + East edge (u=4.96) + South return (v=3.85, u=2.04..3.48)
        mb_g.box(2.01, 2.08, 3.84, 7.00, z_fl_g + 0.98, z_fl_g + 1.04, "CQE_Oak_Dark")
        mb_g.box(2.02, 2.07, 3.86, 6.98, z_fl_g + 0.006, z_fl_g + 0.055, "CQE_Oak_Dark")
        mb_g.box(2.00, 2.09, 3.83, 3.92, z_fl_g + 0.058, z_fl_g + 0.976, "CQE_Oak_Dark")
        for bi in range(1, 22):
            bv = 3.94 + bi * 0.14
            mb_g.box(2.035, 2.055, bv - 0.01, bv + 0.01, z_fl_g + 0.058, z_fl_g + 0.976, "CQE_Wrought_Iron")
        mb_g.box(4.92, 4.99, 3.84, 7.00, z_fl_g + 0.98, z_fl_g + 1.04, "CQE_Oak_Dark")
        mb_g.box(4.93, 4.98, 3.86, 6.98, z_fl_g + 0.006, z_fl_g + 0.055, "CQE_Oak_Dark")
        for bi in range(1, 22):
            bv = 3.94 + bi * 0.14
            mb_g.box(4.945, 4.965, bv - 0.01, bv + 0.01, z_fl_g + 0.058, z_fl_g + 0.976, "CQE_Wrought_Iron")
        # South return rail along v=3.85 guarding Flight 2 side (u=2.08..3.48, leaving Flight 1 u=3.56..4.92 open!)
        mb_g.box(2.09, 3.48, 3.82, 3.89, z_fl_g + 0.98, z_fl_g + 1.04, "CQE_Oak_Dark")
        mb_g.box(2.09, 3.46, 3.83, 3.88, z_fl_g + 0.006, z_fl_g + 0.055, "CQE_Oak_Dark")
        for bi in range(1, 10):
            bu = 2.12 + bi * 0.135
            mb_g.box(bu - 0.01, bu + 0.01, 3.845, 3.865, z_fl_g + 0.058, z_fl_g + 0.976, "CQE_Wrought_Iron")
        # North & South end stairwell side guardrails (u=1.24 & u=3.66, |v|=37.46..40.48) enclosing East stair opening cleanly!
        for sgn_e in (1, -1):
            va_g, vb_g = (37.48, 40.48) if sgn_e > 0 else (-40.48, -37.48)
            for gu_e in (1.24, 3.66):
                mb_g.box(gu_e - 0.04, gu_e + 0.04, va_g, va_g + 0.08, z_fl_g + 0.012, z_fl_g + 1.05, "CQE_Oak_Dark")
                mb_g.box(gu_e - 0.04, gu_e + 0.04, vb_g - 0.08, vb_g, z_fl_g + 0.012, z_fl_g + 1.05, "CQE_Oak_Dark")
                mb_g.box(gu_e - 0.03, gu_e + 0.03, va_g + 0.084, vb_g - 0.084, z_fl_g + 0.98, z_fl_g + 1.04, "CQE_Oak_Dark")
                mb_g.box(gu_e - 0.025, gu_e + 0.025, va_g + 0.084, vb_g - 0.084, z_fl_g + 0.012, z_fl_g + 0.055, "CQE_Oak_Dark")
                for bi in range(1, 20):
                    bv_e = va_g + 0.08 + (vb_g - va_g - 0.16) * bi / 20.0
                    mb_g.box(gu_e - 0.01, gu_e + 0.01, bv_e - 0.01, bv_e + 0.01, z_fl_g + 0.058, z_fl_g + 0.976, "CQE_Wrought_Iron")

    # =========================================================================
    # 5. FLOORS 1, 2 & 3 — DOUBLE-LOADED RESIDENTIAL WINGS, SUITES, SEMI-PRIVATE BATHS & CENTRAL STUDY LOUNGES!
    # =========================================================================
    # Suite & Semi-Private Bath cadence per half-wing (|v| from 7.14 to 37.31 = 30.17 m!):
    #   [7.14..12.14] Double Suite A (5.0 m)
    #   [12.14..15.14] Connecting Semi-Private Tiled Suite Bathroom (3.0 m)
    #   [15.14..20.54] Double Suite B (5.4 m, w/ coupled bay window!)
    #   [20.54..25.54] Double Suite C (5.0 m)
    #   [25.54..28.54] Connecting Semi-Private Tiled Suite Bathroom (3.0 m)
    #   [28.54..33.14] Double Suite D (4.6 m, projecting gable bay!)
    #   [33.14..37.28] Double Suite E (4.14 m, projecting gable bay!)
    bay_plan = [
        (7.20, 12.06, "suite"),
        (12.22, 15.06, "bath"),
        (15.22, 20.46, "suite"),
        (20.62, 25.46, "suite"),
        (25.62, 28.46, "bath"),
        (28.62, 33.06, "suite"),
        (33.22, 37.22, "suite"),
    ]
    div_vs = (12.14, 15.14, 20.54, 25.54, 28.54, 33.14)

    for fl_idx, (z_fl, z_cl, mb_fl) in enumerate(((Z_F1, Z_F1_CEIL, f1), (Z_F2, Z_F2_CEIL, f2), (Z_F3, Z_F3_CEIL, f3))):
        # Corridor carpet runner & central corridor walls (u = ±1.15)
        mb_fl.box(-1.08, 1.08, -37.26, -7.19, z_fl + 0.004, z_fl + 0.014, "CQE_Carpet_Hall")
        mb_fl.box(-1.08, 1.08, 7.19, 37.26, z_fl + 0.004, z_fl + 0.014, "CQE_Carpet_Hall")
        # End stairwell fire separation walls w/ cased corridor doors (|v| = 37.28)
        for sgn in (1, -1):
            va_s, vb_s = (37.22, 37.36) if sgn > 0 else (-37.36, -37.22)
            st.wall_u(-5.92, 5.92, va_s, vb_s, z_fl + 0.012, z_cl - 0.01, "CQE_Plaster_White",
                      openings=[(-0.95, 0.95, z_fl + 0.012, z_fl + 2.30)])
            add_door_casing_u(mb_fl, -0.95, 0.95, va_s, vb_s, z_fl + 0.012, z_fl + 2.30, "CQE_Oak_Dark")
            # Corridor lighting drums every 5.0 m
            for lv_c in (9.6, 14.6, 19.6, 24.6, 29.6, 34.6):
                add_ceiling_drum(mb_fl, 0.0, sgn * lv_c, z_cl, r=0.20)
            # Corridor longitudinal walls at u = -1.22..-1.08 and u = +1.08..+1.22 w/ suite doorways
            corr_ops = []
            for ba, bb, kind in bay_plan:
                if kind == "suite":
                    dm = sgn * 0.5 * (ba + bb)
                    corr_ops.append((dm - 0.46, dm + 0.46, z_fl + 0.012, z_fl + 2.22))
            va_w, vb_w = (7.18, 37.22) if sgn > 0 else (-37.22, -7.18)
            for side_sgn, cu0, cu1 in ((1, 1.08, 1.22), (-1, -1.22, -1.08)):
                st.wall_v(cu0, cu1, va_w, vb_w, z_fl + 0.012, z_cl - 0.01, "CQE_Plaster_White", openings=corr_ops)
                for (da, db, dz0, dz1) in corr_ops:
                    add_door_casing_v(mb_fl, cu0, cu1, da, db, dz0, dz1, "CQE_Oak_Dark", t=0.05)
                    # Closed dark-oak suite door leaf w/ brushed brass lever & room number plaque!
                    du_lf = cu0 + 0.05 if side_sgn > 0 else cu1 - 0.09
                    mb_fl.box(du_lf, du_lf + 0.04, da + 0.055, db - 0.055, dz0 + 0.006, dz1 - 0.056, "CQE_Oak_Dark")
                    lv_u0, lv_u1 = (du_lf - 0.036, du_lf - 0.002) if side_sgn > 0 else (du_lf + 0.042, du_lf + 0.076)
                    mb_fl.box(lv_u0, lv_u1, da + 0.12, da + 0.24, z_fl + 0.98, z_fl + 1.02, "CQE_Brass")
                    pl_u0, pl_u1 = (cu0 - 0.012, cu0 - 0.002) if side_sgn > 0 else (cu1 + 0.002, cu1 + 0.012)
                    mb_fl.box(pl_u0, pl_u1, db + 0.08, db + 0.22, z_fl + 1.50, z_fl + 1.62, "CQE_Brass")
                # Continuous dark-oak corridor baseboards between suite doorways!
                bb_u0, bb_u1 = (cu0 - 0.024, cu0 - 0.002) if side_sgn > 0 else (cu1 + 0.002, cu1 + 0.024)
                mb_fl.wall_v(bb_u0, bb_u1, va_w, vb_w, z_fl + 0.016, z_fl + 0.13, "CQE_Oak_Dark",
                             openings=[(da - 0.01, db + 0.01, z_fl, z_fl + 0.20) for (da, db, _, _) in corr_ops])
                # Transverse divider walls between suites & semi-private bathrooms (connecting doorway strictly at [1.36..2.16]!)
                ua_d, ub_d = (1.23, 5.92) if side_sgn > 0 else (-5.92, -1.23)
                for dv_t in div_vs:
                    va_d, vb_d = (sgn * dv_t - 0.07, sgn * dv_t + 0.07)
                    has_bath_door = dv_t in (12.14, 15.14, 25.54, 28.54)
                    b_op = [(1.36, 2.16, z_fl + 0.012, z_fl + 2.18)] if (has_bath_door and side_sgn > 0) else (
                           [(-2.16, -1.36, z_fl + 0.012, z_fl + 2.18)] if has_bath_door else None)
                    st.wall_u(ua_d, ub_d, va_d, vb_d, z_fl + 0.012, z_cl - 0.01, "CQE_Plaster_White", openings=b_op)
                    if b_op:
                        add_door_casing_u(mb_fl, b_op[0][0], b_op[0][1], va_d, vb_d, z_fl + 0.012, z_fl + 2.18, "CQE_Oak_Dark", t=0.05)
                # Populate every Double Suite & Semi-Private Bathroom!
                for idx_r, (ba, bb, kind) in enumerate(bay_plan):
                    r0, r1 = (ba, bb) if sgn > 0 else (-bb, -ba)
                    if kind == "suite":
                        bm = "CQE_Fabric_Navy" if (idx_r + fl_idx) % 2 == 0 else "CQE_Fabric_Burgundy"
                        add_double_suite(mb_fl, side_sgn, r0, r1, z_fl, z_cl, bmat=bm)
                    else:
                        add_suite_bathroom(mb_fl, side_sgn, r0, r1, z_fl, z_cl)

        # Floors 2 & 3 Central Collegiate Study Lounges (v in [-7.14, +7.14], daylighted by 6 coupled windows!)
        if fl_idx >= 1:
            st.wall_u(-5.92, 5.92, -7.18, -7.02, z_fl + 0.012, z_cl - 0.01, "CQE_Plaster_White",
                      openings=[(-1.10, 1.10, z_fl + 0.012, z_fl + 2.40)])
            st.wall_u(-5.92, 5.92, 7.02, 7.18, z_fl + 0.012, z_cl - 0.01, "CQE_Plaster_White",
                      openings=[(-1.10, 1.10, z_fl + 0.012, z_fl + 2.40)])
            add_door_casing_u(mb_fl, -1.10, 1.10, -7.18, -7.02, z_fl + 0.012, z_fl + 2.40, "CQE_Oak_Dark")
            add_door_casing_u(mb_fl, -1.10, 1.10, 7.02, 7.18, z_fl + 0.012, z_fl + 2.40, "CQE_Oak_Dark")
            # Bordered rug + two long walnut collaborative study tables + ergonomic swivel chairs + green banker's lamps
            mb_fl.box(-4.60, 4.60, -5.80, 2.20, z_fl + 0.004, z_fl + 0.012, "CQE_Fabric_Burgundy")
            mb_fl.quad((-4.60, -5.80, z_fl + 0.020), (4.60, -5.80, z_fl + 0.020),
                       (4.60, 2.20, z_fl + 0.020), (-4.60, 2.20, z_fl + 0.020),
                       "CQE_Rug_Mat", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
            for tv_t in (-3.60, -0.40):
                mb_fl.box(-2.40, 2.40, tv_t - 0.62, tv_t + 0.62, z_fl + 0.72, z_fl + 0.77, "CQE_Walnut")
                for lu in (-2.15, 2.15):
                    for lv in (tv_t - 0.48, tv_t + 0.48):
                        mb_fl.cylinder(lu, lv, z_fl + 0.018, z_fl + 0.718, 0.032, "CQE_Black_Metal", segs=8)
                for su_c in (-1.50, 0.0, 1.50):
                    add_swivel_chair(mb_fl, su_c, tv_t - 0.92, z_fl + 0.018, yaw_deg=0.0, seat_mat="CQE_Fabric_Charcoal")
                    add_swivel_chair(mb_fl, su_c, tv_t + 0.92, z_fl + 0.018, yaw_deg=180.0, seat_mat="CQE_Fabric_Charcoal")
                for bu_l in (-1.20, 1.20):
                    mb_fl.cylinder(bu_l, tv_t, z_fl + 0.774, z_fl + 0.80, 0.06, "CQE_Brass", segs=8)
                    mb_fl.cylinder(bu_l, tv_t, z_fl + 0.804, z_fl + 1.08, 0.011, "CQE_Brass", segs=6)
                    mb_fl.box(bu_l - 0.13, bu_l + 0.13, tv_t - 0.07, tv_t + 0.07, z_fl + 1.07, z_fl + 1.15, "CQE_Book_Green")
            # Built-in stocked dark-oak bookcases along south solid wall (u=-5.6..-1.5) + oak-framed whiteboard (u=1.5..5.4)
            for bi_k, (bu0, bu1) in enumerate(((-5.40, -3.55), (-3.45, -1.60))):
                mb_fl.box(bu0, bu1, -7.00, -6.62, z_fl + 0.01, z_fl + 0.12, "CQE_Oak_Dark")
                mb_fl.box(bu0, bu1, -7.00, -6.62, z_fl + 2.28, z_fl + 2.38, "CQE_Oak_Dark")
                mb_fl.box(bu0, bu0 + 0.05, -7.00, -6.62, z_fl + 0.124, z_fl + 2.276, "CQE_Oak_Dark")
                mb_fl.box(bu1 - 0.05, bu1, -7.00, -6.62, z_fl + 0.124, z_fl + 2.276, "CQE_Oak_Dark")
                mb_fl.box(bu0 + 0.054, bu1 - 0.054, -7.00, -6.96, z_fl + 0.124, z_fl + 2.276, "CQE_Oak_Dark")
                bmats = ("CQE_Book_Red", "CQE_Book_Gold", "CQE_Fabric_Navy", "CQE_Book_Green", "CQE_Walnut")
                for sh in range(5):
                    sz = z_fl + 0.14 + sh * 0.42
                    mb_fl.box(bu0 + 0.054, bu1 - 0.054, -6.956, -6.64, sz, sz + 0.032, "CQE_Oak_Dark")
                    bx = bu0 + 0.08
                    ki = 0
                    while bx < bu1 - 0.14:
                        if (sh * 7 + ki + bi_k * 3) % 6 == 0:
                            bx += 0.14
                        bw = 0.042 + ((sh + ki) % 3) * 0.018
                        bh = 0.22 + ((sh * 3 + ki) % 4) * 0.035
                        if bx + bw < bu1 - 0.08:
                            mb_fl.box(bx, bx + bw, -6.92, -6.68, sz + 0.036, sz + 0.036 + bh, bmats[(sh + ki + bi_k) % 5])
                        bx += bw + 0.008
                        ki += 1
            mb_fl.box(1.65, 5.25, -7.00, -6.95, z_fl + 1.05, z_fl + 2.15, "CQE_Oak_Dark")
            mb_fl.box(1.73, 5.17, -6.948, -6.92, z_fl + 1.12, z_fl + 2.08, "CQE_Whiteboard")
            add_sofa(mb_fl, -3.40, 4.40, z_fl + 0.006, length=2.15, yaw_deg=180.0, mat="CQE_Leather_Cognac")
            add_potted_plant(mb_fl, -5.35, 5.90, z_fl, scale=0.95)
            for lu_d in (-2.60, 2.60):
                for lv_d in (-4.0, 0.0):
                    add_ceiling_drum(mb_fl, lu_d, lv_d, z_cl, r=0.22)

    for mb in (st, bsm, f1, f2, f3):
        mb.build_object(col, root)


# ---------------------------------------------------------------------------
# 100% Native Invisible Cycles Interior Lighting (visible_camera/glossy/transmission = False!)
# ---------------------------------------------------------------------------
def add_area_light(col, root, name, u, v, z, energy, size_u, size_v, color=(1.0, 0.93, 0.80)):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.shape = "RECTANGLE"
    ld.size = size_u
    ld.size_y = size_v
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.location = uvz(u, v, z)
    lo.rotation_euler = (0.0, 0.0, THETA)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    col.objects.link(lo)
    lo.parent = root
    return lo


def build_native_lights(col, root):
    # Basement Rec Lounge, Full North Game Hall, Full South Commercial Laundry & Study/Bike Annex!
    for i, lv in enumerate((-7.5, -2.5, 2.5, 7.5)):
        add_area_light(col, root, f"CQE_L_BsmLounge_{i}", 0.5, lv, Z_BSM_CEIL - 0.14, 155.0, 2.2, 2.2)
    for i, lv in enumerate((15.0, 19.5, 24.5, 29.8, 34.8)):
        add_area_light(col, root, f"CQE_L_BsmGame_{i}", 0.0, lv, Z_BSM_CEIL - 0.14, 185.0, 2.8, 3.0)
    for i, lv in enumerate((-14.5, -18.2, -21.8)):
        add_area_light(col, root, f"CQE_L_BsmLaundry_{i}", 0.0, lv, Z_BSM_CEIL - 0.14, 210.0, 3.0, 2.8, (1.0, 0.96, 0.90))
    for i, lv in enumerate((-27.8, -32.8)):
        add_area_light(col, root, f"CQE_L_BsmStudyAnnex_{i}", 0.0, lv, Z_BSM_CEIL - 0.14, 185.0, 2.8, 2.8)
    add_area_light(col, root, "CQE_L_BsmStair_N", 1.5, 38.8, Z_BSM_CEIL - 0.14, 130.0, 2.0, 1.8)
    add_area_light(col, root, "CQE_L_BsmStair_S", 1.5, -38.8, Z_BSM_CEIL - 0.14, 130.0, 2.0, 1.8)

    # Floor 1 Heritage Commons (strictly below coffered beams Z_F1_CEIL - 0.30!)
    add_area_light(col, root, "CQE_L_F1Commons_S", 0.0, -4.4, Z_F1_CEIL - 0.32, 220.0, 3.2, 2.4)
    add_area_light(col, root, "CQE_L_F1Commons_C", 0.0, 0.0, Z_F1_CEIL - 0.32, 220.0, 3.2, 2.2)
    add_area_light(col, root, "CQE_L_F1Commons_N", -2.2, 4.4, Z_F1_CEIL - 0.32, 160.0, 2.4, 2.0)

    # Floors 2 & 3 Central Study Lounges
    for tag, zc in (("F2", Z_F2_CEIL), ("F3", Z_F3_CEIL)):
        add_area_light(col, root, f"CQE_L_{tag}Lounge_S", 0.0, -3.6, zc - 0.14, 210.0, 3.4, 2.4)
        add_area_light(col, root, f"CQE_L_{tag}Lounge_N", -1.4, 1.4, zc - 0.14, 200.0, 3.0, 2.4)

    # Residential Corridors, Representative Double Suites, Semi-Private Baths & Stairwells across F1, F2, F3
    for tag, zc in (("F1", Z_F1_CEIL), ("F2", Z_F2_CEIL), ("F3", Z_F3_CEIL)):
        for sgn, sn in ((1, "N"), (-1, "S")):
            for idx_c, cv in enumerate((11.5, 21.5, 31.5)):
                add_area_light(col, root, f"CQE_L_{tag}Corr_{sn}{idx_c}", 0.0, sgn * cv, zc - 0.14, 95.0, 1.2, 4.2)
            # Key East & West suites + semi-private bathrooms cleanly illuminated
            for su, side_n in ((3.55, "E"), (-3.55, "W")):
                add_area_light(col, root, f"CQE_L_{tag}Suite_{sn}{side_n}1", su, sgn * 9.6, zc - 0.14, 130.0, 2.0, 2.4)
                add_area_light(col, root, f"CQE_L_{tag}Bath_{sn}{side_n}1", su, sgn * 13.6, zc - 0.14, 115.0, 1.8, 1.8, (1.0, 0.96, 0.90))
                add_area_light(col, root, f"CQE_L_{tag}Suite_{sn}{side_n}2", su, sgn * 17.8, zc - 0.14, 130.0, 2.0, 2.4)
                add_area_light(col, root, f"CQE_L_{tag}Suite_{sn}{side_n}3", su, sgn * 31.0, zc - 0.14, 130.0, 2.0, 2.4)
        # Stairwell shaft illumination (Center + North + South!)
        add_area_light(col, root, f"CQE_L_{tag}Stair_C", 3.50, 5.45, zc - 0.14, 115.0, 1.6, 1.8)
        add_area_light(col, root, f"CQE_L_{tag}Stair_N", 0.0, 38.6, zc - 0.14, 125.0, 1.8, 1.8)
        add_area_light(col, root, f"CQE_L_{tag}Stair_S", 0.0, -38.6, zc - 0.14, 125.0, 1.8, 1.8)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.name = SCENE_NAME
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"

    col = bpy.data.collections.new(COL_NAME)
    sc.collection.children.link(col)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 2.0
    col.objects.link(root)

    init_materials()
    build_exterior(col, root)
    build_interior(col, root)
    build_native_lights(col, root)

    bpy.context.view_layer.update()
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)

    xs, ys, zs = [], [], []
    verts = faces = 0
    meshes = [o for o in col.objects if o.type == "MESH"]
    lights = [o for o in col.objects if o.type == "LIGHT"]
    for o in meshes:
        verts += len(o.data.vertices)
        faces += len(o.data.polygons)
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
    import json
    print("CQE_SECOND_PASS_BUILT=" + json.dumps({
        "asset_path": f"modular/buildings/{ASSET_ID}.blend",
        "scene": SCENE_NAME,
        "collection": COL_NAME,
        "root": ROOT_NAME,
        "object_count": len(col.objects),
        "mesh_objects": len(meshes),
        "light_objects": len(lights),
        "total_verts": verts,
        "total_faces": faces,
        "bounds_world_m": [[round(min(xs), 4), round(max(xs), 4)],
                           [round(min(ys), 4), round(max(ys), 4)],
                           [round(min(zs), 4), round(max(zs), 4)]],
    }))


if __name__ == "__main__":
    main()
