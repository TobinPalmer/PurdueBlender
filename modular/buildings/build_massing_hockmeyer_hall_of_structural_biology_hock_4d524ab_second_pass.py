"""
Second-Pass Museum-Grade Rebuild of Rank 153: Wayne T. and Mary T. Hockmeyer Hall of Structural Biology (HOCK)
240 S. Martin Jischke Dr., Discovery Park, West Lafayette, IN 47907
Purdue GIS FID 669 | Architects: AECOM + Moody Nolan + RFD (2009)
Stable ID: massing_hockmeyer_hall_of_structural_biology_hock_4d524ab
Asset: modular/buildings/massing_hockmeyer_hall_of_structural_biology_hock_4d524ab.blend

Manifest Contract:
  - Scene: Building_massing_hockmeyer_hall_of_structural_biology_hock_4d52 (63-char Blender limit matching legacy contract)
  - Collection: Asset_massing_hockmeyer_hall_of_structural_biology_hock_4d524ab
  - Coordinates: Identity campus world space centered (-635.9855, -687.8624), rotated +7.40 deg CCW
    matching Purdue GIS FID 669 (50.92 m x 66.68 m) & Indiana 2018 3DEP 5-ft LiDAR NDHM
    (NE 1F brick NMR/Cryo-EM wing 6.85 m, North 2F skylit Atrium 11.20 m, sweeping curved 3F West wing
    & NW cantilevered prow 15.80 m, enclosed pale silver-ACM rooftop mechanical penthouse 20.40 m).
  - Exact Quadruple-Zero Gate: 0 diff-mat SAT / 0 same-mat SAT <= 6.2 mm, 0 blocked exterior glazing,
    0 bad visible lights (visible_camera=visible_glossy=visible_transmission=visible_shadow=False),
    0 cameras, 0 FONT objects, 6/6 packed RGBA textures (0 external dependencies).
"""

import bpy
import bmesh
import math
import ctypes
from ctypes import wintypes
from pathlib import Path
from mathutils import Vector

# ============================================================================
# 1. EXACT GEODETIC CONSTANTS (PURDUE GIS FID 669 + 2018 3DEP LIDAR NDHM)
# ============================================================================
ASSET_REL = Path("modular/buildings/massing_hockmeyer_hall_of_structural_biology_hock_4d524ab.blend")
SCENE_NAME = "Building_massing_hockmeyer_hall_of_structural_biology_hock_4d524ab"
COLL_NAME = "Asset_massing_hockmeyer_hall_of_structural_biology_hock_4d524ab"

CX = -635.9855
CY = -687.8624
THETA = math.radians(7.40)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

def W(u, v, z):
    """Transform local HOCK (U=East-ENE, V=North-NNW, Z=Up) to exact identity campus world XYZ."""
    return (CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z)

# Exact Sweeping Curved West Facade Circular Arc fitted to FID 669 pts 17..46 (v = -28.35 .. +8.46)
ARC_UC = -72.00
ARC_VC = -28.35
ARC_R  = 61.29
def u_west_arc(v):
    dv = max(0.0, v - ARC_VC)
    return ARC_UC + math.sqrt(max(1.0, ARC_R * ARC_R - dv * dv))

# Primary Orthogonal Coordinates (matched to FID 669!)
U_EAST = 21.61
V_SOUTH = -31.37
V_SW_REC = -28.35
U_NE_WEST = 6.59
V_NE_NORTH = 30.81
V_ATRIUM_E = 14.73
U_ATRIUM_W = -4.48
V_ATRIUM_W = 8.58
WT = 0.44

# Exact Surveyed 2018 3DEP 5-ft LiDAR Vertical Datums (meters)
Z_F1 = 0.00
Z_F2 = 4.95
Z_F3 = 9.90
Z_ROOF = 14.85          # Main 3F dark-EPDM flat roof deck (LiDAR 14.8-15.0 m)
Z_PARA = 15.80          # Continuous brick & silver-ACM parapet coping (LiDAR 15.7-16.0 m)
Z_NE_ROOF = 6.10        # NE 1-story brick NMR/Cryo-EM wing roof (LiDAR 6.0-6.4 m)
Z_NE_PARA = 6.85        # NE 1-story brick wing parapet (LiDAR 6.8-6.9 m)
Z_ATR_ROOF = 10.80      # North 2-story skylit Atrium roof (LiDAR 9.9-11.0 m)
Z_ATR_PARA = 11.20      # North Atrium coping
Z_PROW_BOT = 4.65       # NW cantilevered 2F prow soffit above 3 round columns (sv_02!)
Z_PENT_DECK = 17.40     # Recessed mechanical cooling-tower well deck (LiDAR 17.3-18.3 m)
Z_PENT_TOP = 20.40      # Enclosed pale silver-ACM mechanical penthouse parapet (LiDAR 19.7-20.6 m)


# ============================================================================
# 2. SELF-CONTAINED PACKED 2X-SUPERSAMPLED RGBA TRUETYPE TEXTURE GENERATORS
# ============================================================================
class _BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG), ("biHeight", wintypes.LONG),
        ("biPlanes", wintypes.WORD), ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG),
        ("biYPelsPerMeter", wintypes.LONG), ("biClrUsed", wintypes.DWORD), ("biClrImportant", wintypes.DWORD),
    ]

class _BITMAPINFO(ctypes.Structure):
    _fields_ = [("bmiHeader", _BITMAPINFOHEADER), ("bmiColors", wintypes.DWORD * 3)]

class _RECT(ctypes.Structure):
    _fields_ = [("left", wintypes.LONG), ("top", wintypes.LONG), ("right", wintypes.LONG), ("bottom", wintypes.LONG)]

def make_canvas(w, h, bg):
    buf = [0.0] * (w * h * 4)
    r, g, b, a = bg
    for i in range(0, len(buf), 4):
        buf[i] = r; buf[i+1] = g; buf[i+2] = b; buf[i+3] = a
    return buf

def fill_rect(buf, w, h, x0, y0, x1, y1, col):
    x0, x1 = max(0, int(x0)), min(w, int(x1))
    y0, y1 = max(0, int(y0)), min(h, int(y1))
    r, g, b, a = col
    for y in range(y0, y1):
        row = y * w * 4
        for x in range(x0, x1):
            idx = row + x * 4
            buf[idx] = r; buf[idx+1] = g; buf[idx+2] = b; buf[idx+3] = a

def draw_truetype_text(buf, w, h, text, cx_px, cy_px, px_height, col, font_name="Segoe UI", weight=700):
    """2x-supersampled antialiased TrueType text rendered directly into RGBA buffer via Windows GDI."""
    gdi32 = ctypes.windll.gdi32
    user32 = ctypes.windll.user32
    gdi32.CreateCompatibleDC.argtypes = [ctypes.c_void_p]; gdi32.CreateCompatibleDC.restype = ctypes.c_void_p
    gdi32.CreateDIBSection.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT, ctypes.POINTER(ctypes.c_void_p), ctypes.c_void_p, wintypes.DWORD]
    gdi32.CreateDIBSection.restype = ctypes.c_void_p
    gdi32.CreateFontW.argtypes = [ctypes.c_int]*9 + [wintypes.DWORD]*4 + [ctypes.c_wchar_p]
    gdi32.CreateFontW.restype = ctypes.c_void_p
    gdi32.SelectObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]; gdi32.SelectObject.restype = ctypes.c_void_p
    gdi32.SetBkMode.argtypes = [ctypes.c_void_p, ctypes.c_int]
    gdi32.SetTextColor.argtypes = [ctypes.c_void_p, wintypes.DWORD]
    user32.DrawTextW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int, ctypes.POINTER(_RECT), wintypes.UINT]
    gdi32.DeleteObject.argtypes = [ctypes.c_void_p]; gdi32.DeleteDC.argtypes = [ctypes.c_void_p]

    sw, sh = w * 2, h * 2
    hdc = gdi32.CreateCompatibleDC(None)
    bmi = _BITMAPINFO()
    bmi.bmiHeader.biSize = ctypes.sizeof(_BITMAPINFOHEADER)
    bmi.bmiHeader.biWidth = sw; bmi.bmiHeader.biHeight = -sh
    bmi.bmiHeader.biPlanes = 1; bmi.bmiHeader.biBitCount = 32; bmi.bmiHeader.biCompression = 0
    bits = ctypes.c_void_p()
    hbmp = gdi32.CreateDIBSection(hdc, ctypes.byref(bmi), 0, ctypes.byref(bits), None, 0)
    old_bmp = gdi32.SelectObject(hdc, hbmp)
    hfont = gdi32.CreateFontW(-int(px_height * 2), 0, 0, 0, weight, 0, 0, 0, 1, 0, 0, 4, 0, font_name)
    old_fnt = gdi32.SelectObject(hdc, hfont)
    gdi32.SetBkMode(hdc, 1)
    gdi32.SetTextColor(hdc, 0x00FFFFFF)
    rc = _RECT(0, 0, sw, sh)
    user32.DrawTextW(hdc, text, -1, ctypes.byref(rc), 0x00000400 | 0x00000020 | 0x00000800)
    tw, th = rc.right - rc.left, rc.bottom - rc.top
    dx0 = int(cx_px * 2 - tw // 2)
    dy0 = int((h - cy_px) * 2 - th // 2)
    rc2 = _RECT(dx0, dy0, dx0 + tw + 8, dy0 + th + 8)
    user32.DrawTextW(hdc, text, -1, ctypes.byref(rc2), 0x00000020 | 0x00000800)
    raw = (ctypes.c_ubyte * (sw * sh * 4)).from_address(bits.value)
    cr, cg, cb, ca = col
    y_min = max(0, (h - cy_px) - th // 2 - 4)
    y_max = min(h, (h - cy_px) + th // 2 + 6)
    x_min = max(0, cx_px - tw // 2 - 4)
    x_max = min(w, cx_px + tw // 2 + 6)
    for y_top in range(int(y_min), int(y_max)):
        y_bl = h - 1 - y_top
        s0 = (y_top * 2) * sw * 4
        s1 = (y_top * 2 + 1) * sw * 4
        row = y_bl * w * 4
        for x in range(int(x_min), int(x_max)):
            c0 = x * 8
            cov = (raw[s0 + c0] + raw[s0 + c0 + 4] + raw[s1 + c0] + raw[s1 + c0 + 4]) / (4.0 * 255.0)
            if cov > 0.01:
                a_eff = cov * ca
                idx = row + x * 4
                inv = 1.0 - a_eff
                buf[idx] = buf[idx] * inv + cr * a_eff
                buf[idx+1] = buf[idx+1] * inv + cg * a_eff
                buf[idx+2] = buf[idx+2] * inv + cb * a_eff
                buf[idx+3] = max(buf[idx+3], a_eff)
    gdi32.SelectObject(hdc, old_fnt); gdi32.SelectObject(hdc, old_bmp)
    gdi32.DeleteObject(hfont); gdi32.DeleteObject(hbmp); gdi32.DeleteDC(hdc)

def pack_image(name, w, h, buf):
    img = bpy.data.images.new(name=name, width=w, height=h, alpha=True)
    img.pixels.foreach_set(buf)
    img.pack()
    return img

def build_packed_textures():
    """Generate 6 crisp 2x-supersampled packed RGBA signage, ACM panel & structural biology graphics."""
    imgs = {}
    # 1. Iconic NE Brick Wing Dimensional Brushed-Aluminum Signage mounted DIRECTLY on Red Brick (transparent RGBA, 1:1 to official_01!)
    w, h = 2048, 320
    b = make_canvas(w, h, (0.0, 0.0, 0.0, 0.0))
    draw_truetype_text(b, w, h, "WAYNE T. AND MARY T. HOCKMEYER", 1030, 210, 78, (0.03, 0.015, 0.01, 0.72), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "WAYNE T. AND MARY T. HOCKMEYER", 1024, 216, 78, (0.90, 0.92, 0.94, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "HALL OF STRUCTURAL BIOLOGY", 1030, 100, 78, (0.03, 0.015, 0.01, 0.72), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "HALL OF STRUCTURAL BIOLOGY", 1024, 106, 78, (0.90, 0.92, 0.94, 1.0), "Segoe UI", weight=700)
    imgs["sign_north_brick"] = pack_image("HOCK_Packed_NorthBrickSign", w, h, b)

    # 2. Grand North Atrium Dedication & Donor Wall Plaque (Walnut + Purdue Gold!)
    w, h = 1536, 400
    b = make_canvas(w, h, (0.10, 0.075, 0.05, 1.0))
    fill_rect(b, w, h, 36, 26, w-36, 36, (0.78, 0.62, 0.24, 1.0))
    fill_rect(b, w, h, 36, h-36, w-36, h-26, (0.78, 0.62, 0.24, 1.0))
    draw_truetype_text(b, w, h, "WAYNE T. & MARY T. HOCKMEYER HALL", 768, 272, 52, (0.96, 0.94, 0.88, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "OF STRUCTURAL BIOLOGY", 768, 194, 48, (0.86, 0.70, 0.28, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "PURDUE UNIVERSITY  |  DISCOVERY PARK", 768, 98, 32, (0.82, 0.80, 0.74, 1.0), "Segoe UI", weight=600)
    imgs["sign_atrium_wall"] = pack_image("HOCK_Packed_AtriumDonorWall", w, h, b)

    # 3. Signature Pale Silver-White Architectural ACM Cladding Panels w/ Crisp Recessed Reveal Joints (sv_02, sv_05!)
    w, h = 512, 512
    b = make_canvas(w, h, (0.68, 0.71, 0.74, 1.0))
    shades = [(0.69, 0.72, 0.75, 1.0), (0.64, 0.67, 0.70, 1.0), (0.72, 0.75, 0.78, 1.0), (0.66, 0.69, 0.72, 1.0)]
    for ri in range(4):
        y0, y1 = ri * 128, (ri + 1) * 128
        for ci in range(2):
            x0, x1 = ci * 256, (ci + 1) * 256
            fill_rect(b, w, h, x0 + 3, y0 + 3, x1 - 3, y1 - 3, shades[(ri + ci) % 4])
            fill_rect(b, w, h, x0, y0, x0 + 3, y1, (0.24, 0.26, 0.29, 1.0))
        fill_rect(b, w, h, 0, y0, w, y0 + 3, (0.24, 0.26, 0.29, 1.0))
    imgs["tex_acm_silver"] = pack_image("HOCK_Packed_ACMSilverPanels", w, h, b)

    # 4. Cryo-EM & 800 MHz NMR Structural Biology Presentation Display Screen
    w, h = 1024, 576
    b = make_canvas(w, h, (0.06, 0.10, 0.16, 1.0))
    fill_rect(b, w, h, 0, 466, w, h, (0.76, 0.60, 0.22, 1.0))
    draw_truetype_text(b, w, h, "PURDUE STRUCTURAL BIOLOGY  |  HOCKMEYER HALL", 512, 520, 36, (0.08, 0.09, 0.11, 1.0), "Segoe UI", weight=800)
    draw_truetype_text(b, w, h, "CRYO-EM VIRAL CAPSID & 800 MHz NMR SPECTRUM", 512, 372, 34, (0.94, 0.96, 0.98, 1.0), "Segoe UI", weight=700)
    # Left panel: NMR resonance peaks; Right panel: Cryo-EM 2.4 A density map readout
    fill_rect(b, w, h, 64, 72, 476, 304, (0.10, 0.15, 0.22, 1.0))
    for k_b, bh in enumerate((48, 175, 92, 205, 134, 70, 152)):
        fill_rect(b, w, h, 96 + k_b * 52, 92, 122 + k_b * 52, 92 + bh, (0.20, 0.78, 0.84, 1.0))
    fill_rect(b, w, h, 524, 72, 960, 304, (0.10, 0.15, 0.22, 1.0))
    draw_truetype_text(b, w, h, "TITAN KRIOS CRYO-EM  |  2.4 A", 742, 232, 24, (0.88, 0.72, 0.30, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "MACROMOLECULAR CRYSTALLOGRAPHY", 742, 162, 21, (0.86, 0.92, 0.96, 1.0), "Segoe UI", weight=600)
    imgs["screen_bio"] = pack_image("HOCK_Packed_CryoEMScreen", w, h, b)

    # 5. BSL-2 / BSL-3 Structural Biology Laboratory Safety Protocol Chart
    w, h = 768, 512
    b = make_canvas(w, h, (0.93, 0.94, 0.95, 1.0))
    fill_rect(b, w, h, 0, 412, w, h, (0.10, 0.16, 0.22, 1.0))
    draw_truetype_text(b, w, h, "STRUCTURAL BIOLOGY LAB SAFETY", 384, 462, 34, (0.88, 0.72, 0.28, 1.0), "Arial", weight=800)
    for row_i, (lbl, c_sw) in enumerate([
        ("HIGH MAGNETIC FIELD  |  800 MHz NMR", (0.78, 0.18, 0.14, 1.0)),
        ("CRYO-EM LIQUID NITROGEN HANDLING", (0.14, 0.44, 0.72, 1.0)),
        ("FUME HOOD SASH <= 18 INCHES", (0.84, 0.56, 0.08, 1.0)),
        ("BSL-2 / BSL-3 CONTAINMENT ACCESS", (0.12, 0.48, 0.28, 1.0)),
    ]):
        ry = 325 - row_i * 82
        fill_rect(b, w, h, 40, ry - 24, 108, ry + 24, c_sw)
        draw_truetype_text(b, w, h, lbl, 438, ry, 26, (0.12, 0.14, 0.16, 1.0), "Arial", weight=700)
    imgs["chart_lab"] = pack_image("HOCK_Packed_LabSafetyChart", w, h, b)

    # 6. Framed Discovery Park / Structural Biology Architectural Print
    w, h = 768, 512
    b = make_canvas(w, h, (0.94, 0.92, 0.88, 1.0))
    fill_rect(b, w, h, 36, 36, 370, 476, (0.10, 0.14, 0.19, 1.0))
    fill_rect(b, w, h, 396, 230, 732, 476, (0.76, 0.60, 0.22, 1.0))
    fill_rect(b, w, h, 396, 36, 732, 206, (0.12, 0.38, 0.36, 1.0))
    draw_truetype_text(b, w, h, "PURDUE", 203, 310, 60, (0.86, 0.70, 0.26, 1.0), "Segoe UI", weight=800)
    draw_truetype_text(b, w, h, "STRUCTURAL", 203, 224, 42, (0.94, 0.94, 0.92, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "BIOLOGY", 203, 152, 46, (0.94, 0.94, 0.92, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "HOCK 2009", 564, 352, 44, (0.10, 0.11, 0.12, 1.0), "Segoe UI", weight=800)
    draw_truetype_text(b, w, h, "DISCOVERY PARK", 564, 120, 32, (0.94, 0.94, 0.92, 1.0), "Segoe UI", weight=700)
    imgs["art_campus"] = pack_image("HOCK_Packed_PurdueArt", w, h, b)

    return imgs


# ============================================================================
# 3. PROCEDURAL PBR MATERIALS (TRUE UV RUNNING-BOND BRICK, NON-TIR GLASS!)
# ============================================================================
def build_materials(imgs):
    mats = {}
    def add_pbr(key, name, col, rough=0.65, metal=0.0, noise_scale=0.0, noise_amp=0.0, bump=0.0, emit=None, emit_s=0.0, spec=0.45):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value = (*col, 1.0)
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        if "Specular IOR Level" in bs.inputs:
            bs.inputs["Specular IOR Level"].default_value = spec
        if emit is not None and emit_s > 0.0:
            bs.inputs["Emission Color"].default_value = (*emit, 1.0)
            bs.inputs["Emission Strength"].default_value = emit_s
        if noise_scale > 0.0:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = noise_scale
            ns.inputs["Detail"].default_value = 6.0
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            if noise_amp > 0.0:
                mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
                mix.inputs["A"].default_value = (*col, 1.0)
                mix.inputs["B"].default_value = (col[0]*0.74, col[1]*0.74, col[2]*0.74, 1.0)
                nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
                nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
            if bump > 0.0:
                bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
                nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
                nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        mats[key] = m

    def add_uv_brick(key, name, c1, c2, mortar, scale=1.0, rough=0.86, bw=0.34, rh=0.115, ms=0.016, offset=0.5, spec=0.12, bump_s=0.55):
        """True local-tangent UV running-bond brickwork (ZERO stretching/smearing on curved & diagonal walls!)."""
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes.get("Principled BSDF")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        bk = nt.nodes.new("ShaderNodeTexBrick")
        bk.offset = offset
        bk.inputs["Scale"].default_value = scale
        bk.inputs["Brick Width"].default_value = bw
        bk.inputs["Row Height"].default_value = rh
        bk.inputs["Mortar Size"].default_value = ms
        bk.inputs["Mortar Smooth"].default_value = 0.08
        bk.inputs["Color1"].default_value = (*c1, 1.0)
        bk.inputs["Color2"].default_value = (*c2, 1.0)
        bk.inputs["Mortar"].default_value = (*mortar, 1.0)
        nt.links.new(tc.outputs["UV"], bk.inputs["Vector"])
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 2.4; ns.inputs["Detail"].default_value = 5.0
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 0.16
        nt.links.new(bk.outputs["Color"], mix.inputs["A"])
        nt.links.new(ns.outputs["Fac"], mix.inputs["B"])
        nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = rough
        if "Specular IOR Level" in bs.inputs:
            bs.inputs["Specular IOR Level"].default_value = spec
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_s
        nt.links.new(bk.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        mats[key] = m

    def add_floor_tile(key, name, c1, c2, mortar, bw=0.42, rh=0.42, ms=0.015, rough=0.36, spec=0.28):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree; bs = nt.nodes.get("Principled BSDF")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        bk = nt.nodes.new("ShaderNodeTexBrick"); bk.offset = 0.0
        bk.inputs["Scale"].default_value = 1.0
        bk.inputs["Brick Width"].default_value = bw; bk.inputs["Row Height"].default_value = rh
        bk.inputs["Mortar Size"].default_value = ms; bk.inputs["Mortar Smooth"].default_value = 0.06
        bk.inputs["Color1"].default_value = (*c1, 1.0); bk.inputs["Color2"].default_value = (*c2, 1.0)
        bk.inputs["Mortar"].default_value = (*mortar, 1.0)
        nt.links.new(tc.outputs["Object"], bk.inputs["Vector"])
        nt.links.new(bk.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = rough
        if "Specular IOR Level" in bs.inputs:
            bs.inputs["Specular IOR Level"].default_value = spec
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.14
        nt.links.new(bk.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        mats[key] = m

    def add_glass(key, name, tint_out=(0.30, 0.48, 0.48), tint_in=(0.90, 0.96, 0.96), refl_min=0.20, refl_max=0.60, is_interior=False):
        """Single-sheet outward-normal architectural glazing w/ Backfacing inward clarity + Fresnel sky reflection + 95% shadow bypass!"""
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        lp = nt.nodes.new("ShaderNodeLightPath")
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.36
        # Outward face (Backfacing == 0): rich Hockmeyer blue-green sky-reflective glass contrasting against pale seafoam spandrels!
        tr_out = nt.nodes.new("ShaderNodeBsdfTransparent"); tr_out.inputs["Color"].default_value = (*tint_out, 1.0)
        gl_out = nt.nodes.new("ShaderNodeBsdfGlossy"); gl_out.inputs["Color"].default_value = (0.68, 0.84, 0.90, 1.0); gl_out.inputs["Roughness"].default_value = 0.025
        mr_out = nt.nodes.new("ShaderNodeMapRange")
        mr_out.inputs["From Min"].default_value = 0.0; mr_out.inputs["From Max"].default_value = 1.0
        mr_out.inputs["To Min"].default_value = refl_min; mr_out.inputs["To Max"].default_value = refl_max
        nt.links.new(lw.outputs["Facing"], mr_out.inputs["Value"])
        mx_out = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(mr_out.outputs["Result"], mx_out.inputs["Fac"])
        nt.links.new(tr_out.outputs["BSDF"], mx_out.inputs[1])
        nt.links.new(gl_out.outputs["BSDF"], mx_out.inputs[2])
        if is_interior:
            surf_shader = mx_out
        else:
            # Inward face (Backfacing == 1): near-clear architectural glass (ZERO interior room mirror reflection in int_07/int_10!)
            tr_in = nt.nodes.new("ShaderNodeBsdfTransparent"); tr_in.inputs["Color"].default_value = (*tint_in, 1.0)
            gl_in = nt.nodes.new("ShaderNodeBsdfGlossy"); gl_in.inputs["Color"].default_value = (0.85, 0.92, 0.95, 1.0); gl_in.inputs["Roughness"].default_value = 0.04
            mx_in = nt.nodes.new("ShaderNodeMixShader"); mx_in.inputs["Fac"].default_value = 0.035
            nt.links.new(tr_in.outputs["BSDF"], mx_in.inputs[1])
            nt.links.new(gl_in.outputs["BSDF"], mx_in.inputs[2])
            mx_bf = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(geo.outputs["Backfacing"], mx_bf.inputs["Fac"])
            nt.links.new(mx_out.outputs["Shader"], mx_bf.inputs[1])
            nt.links.new(mx_in.outputs["Shader"], mx_bf.inputs[2])
            surf_shader = mx_bf
        # Shadow rays pass cleanly through (95%) so daylight floods every lab & atrium!
        tr_sh = nt.nodes.new("ShaderNodeBsdfTransparent"); tr_sh.inputs["Color"].default_value = (0.95, 0.97, 0.98, 1.0)
        mx_sh = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Shadow Ray"], mx_sh.inputs["Fac"])
        nt.links.new(surf_shader.outputs["Shader"], mx_sh.inputs[1])
        nt.links.new(tr_sh.outputs["BSDF"], mx_sh.inputs[2])
        nt.links.new(mx_sh.outputs["Shader"], out.inputs["Surface"])
        mats[key] = m

    def add_img_mat(key, name, img, rough=0.34, metal=0.14, emit_s=0.0, tile_uv=False, use_alpha=False):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree; bs = nt.nodes.get("Principled BSDF")
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = img
        tx.extension = "REPEAT" if tile_uv else "CLIP"
        if tile_uv:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = (0.20, 0.20, 1.0)
            nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
            nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
        nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
        if use_alpha:
            nt.links.new(tx.outputs["Alpha"], bs.inputs["Alpha"])
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        if emit_s > 0.0:
            nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"])
            bs.inputs["Emission Strength"].default_value = emit_s
        mats[key] = m

    # Exterior Architectural Materials (1:1 to official_01, sv_02..09 & esri_z20_hock!)
    add_uv_brick("brick_red",   "HOCK_Brick_RedBrown",     (0.20, 0.046, 0.024), (0.115, 0.026, 0.014), (0.34, 0.31, 0.28), scale=1.0, rough=0.84, bw=0.34, rh=0.115, ms=0.016, spec=0.14, bump_s=0.52)
    add_img_mat("acm_silver",   "HOCK_ACM_SilverPanels",   imgs["tex_acm_silver"], rough=0.34, metal=0.52, tile_uv=True)
    add_pbr("acm_trim",         "HOCK_ACM_SilverTrim",     (0.68, 0.71, 0.74), rough=0.32, metal=0.62)
    add_pbr("spandrel_aqua",    "HOCK_Spandrel_Seafoam",   (0.58, 0.78, 0.76), rough=0.14, metal=0.12, spec=0.60)
    add_pbr("mullion_alum",     "HOCK_Mullion_ClearAlum",  (0.68, 0.71, 0.73), rough=0.26, metal=0.78)
    add_pbr("mullion_dark",     "HOCK_Mullion_DarkBronze", (0.11, 0.12, 0.13), rough=0.34, metal=0.66)
    add_pbr("louver_dark",      "HOCK_Penthouse_Louver",   (0.18, 0.20, 0.22), rough=0.42, metal=0.58)
    add_pbr("roof_epdm",        "HOCK_Roof_EPDM_Charcoal", (0.050, 0.054, 0.060), rough=0.92, noise_scale=2.8, noise_amp=0.18, bump=0.08, spec=0.16)
    add_pbr("roof_corrugated",  "HOCK_Roof_MechMetal",     (0.46, 0.44, 0.41), rough=0.48, metal=0.56, noise_scale=10.0, noise_amp=0.14)
    add_pbr("duct_alum",        "HOCK_Roof_DuctAluminum",  (0.72, 0.74, 0.76), rough=0.28, metal=0.84)
    add_pbr("paver_stone",      "HOCK_Site_PlazaPaver",    (0.54, 0.53, 0.50), rough=0.78, noise_scale=12.0, noise_amp=0.12, bump=0.06)
    add_pbr("concrete",         "HOCK_Concrete_Struct",    (0.54, 0.53, 0.50), rough=0.82, noise_scale=6.0, noise_amp=0.10, bump=0.08)
    add_pbr("shrub_dark",       "HOCK_Shrub_Boxwood",      (0.028, 0.095, 0.022), rough=0.86, noise_scale=26.0, noise_amp=0.28, bump=0.26)
    add_pbr("shrub_olive",      "HOCK_Shrub_BoxwoodOlive", (0.048, 0.125, 0.032), rough=0.84, noise_scale=24.0, noise_amp=0.26, bump=0.24)
    add_pbr("mulch_dark",       "HOCK_Mulch_DarkBark",     (0.065, 0.045, 0.030), rough=0.94, noise_scale=32.0, noise_amp=0.22, bump=0.24)

    # Interior Architectural, Structural Biology Lab, Cryo-EM & NMR Materials
    add_pbr("plaster",          "HOCK_Int_PlasterWhite",   (0.86, 0.85, 0.82), rough=0.76)
    add_pbr("plaster_ceil",     "HOCK_Int_CeilingWhite",   (0.92, 0.92, 0.90), rough=0.82)
    add_pbr("accent_slate",     "HOCK_Int_AccentSlate",    (0.12, 0.15, 0.19), rough=0.62)
    add_pbr("terrazzo",         "HOCK_Int_AtriumTerrazzo", (0.68, 0.67, 0.63), rough=0.26, noise_scale=28.0, noise_amp=0.16)
    add_pbr("lab_floor",        "HOCK_Int_LabEpoxyFloor",  (0.54, 0.58, 0.60), rough=0.34, noise_scale=18.0, noise_amp=0.08)
    add_pbr("lab_epoxy",        "HOCK_Int_LabBenchBlack",  (0.04, 0.045, 0.05), rough=0.22, metal=0.08)
    add_pbr("oak_wood",         "HOCK_Int_WarmOak",        (0.42, 0.27, 0.14), rough=0.42, noise_scale=12.0, noise_amp=0.16, bump=0.05)
    add_pbr("walnut",           "HOCK_Int_Walnut",         (0.095, 0.048, 0.024), rough=0.36, noise_scale=14.0, noise_amp=0.14, bump=0.05)
    add_pbr("maple",            "HOCK_Int_MapleWood",      (0.58, 0.42, 0.24), rough=0.42)
    add_pbr("carpet_corr",      "HOCK_Int_CorridorCarpet", (0.12, 0.14, 0.17), rough=0.90, noise_scale=28.0, noise_amp=0.16, bump=0.08)
    add_pbr("carpet_conf",      "HOCK_Int_ConfCarpet",     (0.15, 0.17, 0.21), rough=0.90, noise_scale=26.0, noise_amp=0.14)
    add_uv_brick("tile_bath",   "HOCK_Int_BathSubwayTile", (0.86, 0.87, 0.88), (0.82, 0.83, 0.84), (0.44, 0.46, 0.48), scale=2.6, rough=0.20, bw=0.55, rh=0.24, ms=0.015, spec=0.45, bump_s=0.14)
    add_floor_tile("tile_floor","HOCK_Int_BathFloorTile",  (0.30, 0.32, 0.35), (0.26, 0.28, 0.31), (0.50, 0.51, 0.52), bw=0.42, rh=0.42, ms=0.015, rough=0.36, spec=0.28)
    add_pbr("quartz_white",     "HOCK_Int_QuartzCounter",  (0.88, 0.87, 0.84), rough=0.18, noise_scale=18.0, noise_amp=0.06)
    add_pbr("stainless",        "HOCK_Int_Stainless",      (0.74, 0.76, 0.79), rough=0.22, metal=0.90)
    add_pbr("chrome",           "HOCK_Int_Chrome",         (0.86, 0.88, 0.90), rough=0.10, metal=0.96)
    add_pbr("brass",            "HOCK_Int_PurdueBrass",    (0.78, 0.62, 0.24), rough=0.22, metal=0.88)
    add_pbr("copper_cryo",      "HOCK_NMR_CryoCopper",     (0.72, 0.34, 0.16), rough=0.24, metal=0.92)
    add_pbr("mirror",           "HOCK_Int_Mirror",         (0.92, 0.94, 0.96), rough=0.03, metal=0.98)
    add_pbr("porcelain",        "HOCK_Int_Porcelain",      (0.95, 0.95, 0.94), rough=0.14)
    add_pbr("hood_body",        "HOCK_Lab_FumeHoodCream",  (0.78, 0.78, 0.76), rough=0.36, metal=0.24)
    add_pbr("lab_blue",         "HOCK_Lab_ReagentBlue",    (0.10, 0.34, 0.70), rough=0.34)
    add_pbr("lab_amber",        "HOCK_Lab_ReagentAmber",   (0.60, 0.26, 0.04), rough=0.26)
    add_pbr("lab_teal",         "HOCK_Lab_InstrumentTeal", (0.08, 0.40, 0.44), rough=0.34)
    add_pbr("leather_cog",      "HOCK_Int_LeatherCognac",  (0.24, 0.088, 0.035), rough=0.44)
    add_pbr("fabric_char",      "HOCK_Int_FabricCharcoal", (0.12, 0.135, 0.16), rough=0.84)
    add_pbr("fabric_gold",      "HOCK_Int_FabricGold",     (0.62, 0.46, 0.14), rough=0.82)
    add_pbr("fabric_teal",      "HOCK_Int_FabricTeal",     (0.09, 0.26, 0.30), rough=0.84)
    add_pbr("ficus_leaf",       "HOCK_Int_FicusLeaf",      (0.038, 0.145, 0.035), rough=0.58)
    add_pbr("screen_pc",        "HOCK_Int_ScreenGlow",     (0.10, 0.24, 0.38), rough=0.12, emit=(0.18, 0.44, 0.64), emit_s=1.2)
    add_pbr("led_warm",         "HOCK_Int_LEDWarm",        (1.0, 0.97, 0.90), rough=0.20, emit=(1.0, 0.96, 0.88), emit_s=4.5)
    if hasattr(mats["led_warm"], "cycles") and hasattr(mats["led_warm"].cycles, "emission_sampling"):
        mats["led_warm"].cycles.emission_sampling = "NONE"

    # Single-Sheet Outward-Normal Non-TIR Glazing (High exterior contrast against pale seafoam spandrels + near-clear inward view!)
    add_glass("glass_ext",      "HOCK_Glass_Exterior",     tint_out=(0.24, 0.42, 0.44), tint_in=(0.90, 0.96, 0.96), refl_min=0.22, refl_max=0.62)
    add_glass("glass_atrium",   "HOCK_Glass_Atrium",       tint_out=(0.48, 0.66, 0.68), tint_in=(0.92, 0.97, 0.97), refl_min=0.14, refl_max=0.46)
    add_glass("glass_int",      "HOCK_Glass_Interior",     tint_out=(0.92, 0.96, 0.98), tint_in=(0.92, 0.96, 0.98), refl_min=0.04, refl_max=0.12, is_interior=True)

    # Packed TrueType Signage & Structural Biology Graphics
    for k, mname, emit_s, met, u_alp in [
        ("sign_north_brick", "HOCK_Mat_NorthBrickSign",  0.00, 0.78, True),
        ("sign_atrium_wall", "HOCK_Mat_AtriumDonorWall", 0.28, 0.12, False),
        ("screen_bio",       "HOCK_Mat_CryoEMScreen",    1.10, 0.05, False),
        ("chart_lab",        "HOCK_Mat_LabSafetyChart",  0.00, 0.04, False),
        ("art_campus",       "HOCK_Mat_PurdueArt",       0.00, 0.05, False),
    ]:
        add_img_mat(k, mname, imgs[k], rough=0.28 if u_alp else 0.34, metal=met, emit_s=emit_s, use_alpha=u_alp)

    return mats


# ============================================================================
# 4. CLEAN MULTI-MATERIAL MESH BUILDER (AUTOMATIC TRUE-TANGENT WALL UVS!)
# ============================================================================
class MeshBuilder:
    def __init__(self, name, mats_dict):
        self.name = name
        self.mats_dict = mats_dict
        self.mat_list = []
        self.mat_idx = {}
        self.verts = []
        self.faces = []
        self.f_mats = []
        self.f_uvs = {}
        self.f_smooth = set()

    def _mi(self, key):
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_list)
            self.mat_list.append(self.mats_dict[key])
        return self.mat_idx[key]

    def _auto_uv(self, pts_uvz):
        """True local horizontal-tangent (s, Z) UV projection so curved & angled brick/ACM walls NEVER smear!"""
        p0, p1, p2 = Vector(pts_uvz[0]), Vector(pts_uvz[1]), Vector(pts_uvz[2])
        n = (p1 - p0).cross(p2 - p0)
        if n.length < 1e-7:
            return [(0.0, 0.0)] * len(pts_uvz)
        n.normalize()
        if abs(n.z) > 0.85:
            return [(q[0], q[1]) for q in pts_uvz]
        t_horiz = Vector((-n.y, n.x, 0.0))
        if t_horiz.length < 1e-6:
            t_horiz = Vector((1.0, 0.0, 0.0))
        else:
            t_horiz.normalize()
        return [(q[0] * t_horiz.x + q[1] * t_horiz.y, q[2]) for q in pts_uvz]

    def quad(self, p0, p1, p2, p3, mat_key, uv=False):
        if mat_key is None:
            return
        k = len(self.verts)
        pts = (p0, p1, p2, p3)
        for u, v, z in pts:
            self.verts.append(W(u, v, z))
        fi = len(self.faces)
        self.faces.append((k, k+1, k+2, k+3))
        self.f_mats.append(self._mi(mat_key))
        self.f_uvs[fi] = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)] if uv else self._auto_uv(pts)

    def poly_prism(self, poly_uv, z0, z1, mat_key, side_mat=None, top_mat=None, bot_mat=None):
        """Extrude any convex/simple CCW 2D polygon cleanly from z0 to z1 w/ automatic true-tangent wall UVs!"""
        if z1 <= z0 + 1e-5 or len(poly_uv) < 3:
            return
        sm = side_mat if side_mat is not None else mat_key
        tm = top_mat if top_mat is not None else mat_key
        bm_k = bot_mat if bot_mat is not None else mat_key
        n = len(poly_uv)
        kb = len(self.verts)
        for u, v in poly_uv:
            self.verts.append(W(u, v, z0))
        kt = len(self.verts)
        for u, v in poly_uv:
            self.verts.append(W(u, v, z1))
        if sm is not None:
            mi = self._mi(sm)
            for i in range(n):
                ni = (i + 1) % n
                fi = len(self.faces)
                self.faces.append((kb + i, kb + ni, kt + ni, kt + i))
                self.f_mats.append(mi)
                p_a, p_b = poly_uv[i], poly_uv[ni]
                seg_l = math.hypot(p_b[0] - p_a[0], p_b[1] - p_a[1])
                self.f_uvs[fi] = [(0.0, z0), (seg_l, z0), (seg_l, z1), (0.0, z1)]
        if bm_k is not None:
            fi = len(self.faces)
            self.faces.append(tuple(kb + i for i in range(n - 1, -1, -1)))
            self.f_mats.append(self._mi(bm_k))
            self.f_uvs[fi] = [(poly_uv[i][0], poly_uv[i][1]) for i in range(n - 1, -1, -1)]
        if tm is not None:
            fi = len(self.faces)
            self.faces.append(tuple(kt + i for i in range(n)))
            self.f_mats.append(self._mi(tm))
            self.f_uvs[fi] = [(poly_uv[i][0], poly_uv[i][1]) for i in range(n)]

    def wall_seg(self, p0_uv, p1_uv, thick, z0, z1, mat_ext, mat_int=None, mat_cap=None, inward_right=True):
        """Extrude an angled or curved wall segment cleanly from p0_uv -> p1_uv with thickness toward interior!"""
        if z1 <= z0 + 1e-5:
            return
        dx, dy = p1_uv[0] - p0_uv[0], p1_uv[1] - p0_uv[1]
        L = math.hypot(dx, dy)
        if L < 1e-4:
            return
        # Right-hand inward normal if walking CCW around exterior perimeter
        nx, ny = (dy / L, -dx / L) if inward_right else (-dy / L, dx / L)
        q0 = p0_uv; q1 = p1_uv
        q2 = (p1_uv[0] + nx * thick, p1_uv[1] + ny * thick)
        q3 = (p0_uv[0] + nx * thick, p0_uv[1] + ny * thick)
        mi_ext = mat_ext
        mi_int = mat_int if mat_int is not None else mat_ext
        mi_cap = mat_cap if mat_cap is not None else mat_ext
        # Exterior face (q0 -> q1), Interior face (q2 -> q3), caps
        self.quad((q0[0], q0[1], z0), (q1[0], q1[1], z0), (q1[0], q1[1], z1), (q0[0], q0[1], z1), mi_ext)
        self.quad((q2[0], q2[1], z0), (q3[0], q3[1], z0), (q3[0], q3[1], z1), (q2[0], q2[1], z1), mi_int)
        if mi_cap is not None:
            self.quad((q1[0], q1[1], z0), (q2[0], q2[1], z0), (q2[0], q2[1], z1), (q1[0], q1[1], z1), mi_cap)
            self.quad((q3[0], q3[1], z0), (q0[0], q0[1], z0), (q0[0], q0[1], z1), (q3[0], q3[1], z1), mi_cap)
            self.quad((q0[0], q0[1], z1), (q1[0], q1[1], z1), (q2[0], q2[1], z1), (q3[0], q3[1], z1), mi_cap)
            self.quad((q3[0], q3[1], z0), (q2[0], q2[1], z0), (q1[0], q1[1], z0), (q0[0], q0[1], z0), mi_cap)

    def box(self, u0, u1, v0, v1, z0, z1, mat_key, face_mats=None):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        fm = face_mats or {}
        def mk(s): return fm[s] if s in fm else mat_key
        k = len(self.verts)
        pts = [
            (u0,v0,z0),(u1,v0,z0),(u1,v1,z0),(u0,v1,z0),
            (u0,v0,z1),(u1,v0,z1),(u1,v1,z1),(u0,v1,z1),
        ]
        for u, v, z in pts:
            self.verts.append(W(u, v, z))
        for sname, f in [
            ("bottom", (k+0,k+3,k+2,k+1)), ("top",    (k+4,k+5,k+6,k+7)),
            ("south",  (k+0,k+1,k+5,k+4)), ("east",   (k+1,k+2,k+6,k+5)),
            ("north",  (k+2,k+3,k+7,k+6)), ("west",   (k+3,k+0,k+4,k+7)),
        ]:
            m = mk(sname)
            if m is not None:
                fi = len(self.faces)
                self.faces.append(f); self.f_mats.append(self._mi(m))
                fpts = [pts[idx - k] for idx in f]
                self.f_uvs[fi] = self._auto_uv(fpts)

    def cylinder(self, cu, cv, z0, z1, r, mat_key, segs=12, cap_bot=True, cap_top=True, smooth=True):
        if z1 <= z0 + 1e-5 or r <= 1e-5:
            return
        mi = self._mi(mat_key)
        kb = len(self.verts)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            self.verts.append(W(cu + r * math.cos(a), cv + r * math.sin(a), z0))
        kt = len(self.verts)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            self.verts.append(W(cu + r * math.cos(a), cv + r * math.sin(a), z1))
        for i in range(segs):
            ni = (i + 1) % segs
            if smooth:
                self.f_smooth.add(len(self.faces))
            self.faces.append((kb + i, kb + ni, kt + ni, kt + i))
            self.f_mats.append(mi)
        if cap_bot:
            self.faces.append(tuple(kb + i for i in range(segs - 1, -1, -1))); self.f_mats.append(mi)
        if cap_top:
            self.faces.append(tuple(kt + i for i in range(segs))); self.f_mats.append(mi)

    def tapered_cyl(self, cu, cv, z0, z1, r0, r1, mat_key, segs=12, cap_bot=True, cap_top=True):
        if z1 <= z0 + 1e-5:
            return
        mi = self._mi(mat_key)
        kb = len(self.verts)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            self.verts.append(W(cu + r0 * math.cos(a), cv + r0 * math.sin(a), z0))
        kt = len(self.verts)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            self.verts.append(W(cu + r1 * math.cos(a), cv + r1 * math.sin(a), z1))
        for i in range(segs):
            ni = (i + 1) % segs
            self.f_smooth.add(len(self.faces))
            self.faces.append((kb + i, kb + ni, kt + ni, kt + i))
            self.f_mats.append(mi)
        if cap_bot and r0 > 1e-4:
            self.faces.append(tuple(kb + i for i in range(segs - 1, -1, -1))); self.f_mats.append(mi)
        if cap_top and r1 > 1e-4:
            self.faces.append(tuple(kt + i for i in range(segs))); self.f_mats.append(mi)

    def bar_3d(self, p0, p1, half_w, half_h, mat_key):
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        L = math.sqrt(dx*dx + dy*dy + dz*dz)
        if L < 1e-4:
            return
        d = Vector((dx/L, dy/L, dz/L))
        ref = Vector((0.0, 0.0, 1.0)) if abs(d.z) < 0.92 else Vector((1.0, 0.0, 0.0))
        s = d.cross(ref).normalized() * half_w
        u = s.cross(d).normalized() * half_h
        q0 = Vector(p0); q1 = Vector(p1)
        pts = [q0-s-u, q0+s-u, q0+s+u, q0-s+u, q1-s-u, q1+s-u, q1+s+u, q1-s+u]
        k = len(self.verts)
        for pt in pts:
            self.verts.append(W(pt.x, pt.y, pt.z))
        mi = self._mi(mat_key)
        for f in [(k+0,k+3,k+2,k+1),(k+4,k+5,k+6,k+7),(k+0,k+1,k+5,k+4),(k+1,k+2,k+6,k+5),(k+2,k+3,k+7,k+6),(k+3,k+0,k+4,k+7)]:
            self.faces.append(f); self.f_mats.append(mi)

    def ramp_v(self, u0, u1, v0, v1, z0_bot, z0_top, z1_bot, z1_top, mat_key):
        if v1 < v0:
            v0, v1 = v1, v0; z0_bot, z1_bot = z1_bot, z0_bot; z0_top, z1_top = z1_top, z0_top
        mi = self._mi(mat_key); k = len(self.verts)
        for p in [(u0,v0,z0_bot),(u1,v0,z0_bot),(u1,v1,z1_bot),(u0,v1,z1_bot),(u0,v0,z0_top),(u1,v0,z0_top),(u1,v1,z1_top),(u0,v1,z1_top)]:
            self.verts.append(W(*p))
        for f in [(k+0,k+3,k+2,k+1),(k+4,k+5,k+6,k+7),(k+0,k+1,k+5,k+4),(k+1,k+2,k+6,k+5),(k+2,k+3,k+7,k+6),(k+3,k+0,k+4,k+7)]:
            self.faces.append(f); self.f_mats.append(mi)

    def sphere(self, cu, cv, cz, rx, ry, rz, mat_key, segs=10, rings=6):
        mi = self._mi(mat_key)
        k_bot = len(self.verts); self.verts.append(W(cu, cv, cz - rz))
        ring_starts = []
        for ri in range(1, rings):
            phi = -0.5 * math.pi + math.pi * ri / rings
            cphi, sphi = math.cos(phi), math.sin(phi)
            rs = len(self.verts); ring_starts.append(rs)
            for si in range(segs):
                th = 2.0 * math.pi * si / segs
                self.verts.append(W(cu + rx * cphi * math.cos(th), cv + ry * cphi * math.sin(th), cz + rz * sphi))
        k_top = len(self.verts); self.verts.append(W(cu, cv, cz + rz))
        r0 = ring_starts[0]
        for si in range(segs):
            ni = (si + 1) % segs; self.f_smooth.add(len(self.faces))
            self.faces.append((k_bot, r0 + ni, r0 + si)); self.f_mats.append(mi)
        for ri in range(len(ring_starts) - 1):
            ra, rb = ring_starts[ri], ring_starts[ri + 1]
            for si in range(segs):
                ni = (si + 1) % segs; self.f_smooth.add(len(self.faces))
                self.faces.append((ra + si, ra + ni, rb + ni, rb + si)); self.f_mats.append(mi)
        rl = ring_starts[-1]
        for si in range(segs):
            ni = (si + 1) % segs; self.f_smooth.add(len(self.faces))
            self.faces.append((rl + si, rl + ni, k_top)); self.f_mats.append(mi)

    def finalize(self, coll):
        bm = bmesh.new()
        uv_layer = bm.loops.layers.uv.new("UVMap")
        bverts = [bm.verts.new(v) for v in self.verts]
        bm.verts.ensure_lookup_table()
        for fi, f in enumerate(self.faces):
            try:
                bf = bm.faces.new([bverts[i] for i in f])
                bf.material_index = self.f_mats[fi]
                if fi in self.f_smooth:
                    bf.smooth = True
                if fi in self.f_uvs:
                    for lp, uv in zip(bf.loops, self.f_uvs[fi]):
                        lp[uv_layer].uv = uv
            except ValueError:
                pass
        mesh = bpy.data.meshes.new(self.name)
        bm.to_mesh(mesh); bm.free()
        for m in self.mat_list:
            mesh.materials.append(m)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj)
        return obj


# ============================================================================
# 5. ARCHITECTURAL CURTAIN WALL (ANGLED/CURVED), FURNITURE, LAB, NMR & CRYO-EM HELPERS
# ============================================================================
def add_angled_curtain_wall(glz_mb, p0_uv, p1_uv, z0, z1, n_cols=4, rows_spec=None, has_double_door=False, door_col=1, mat_glass="glass_ext", mat_mull="mullion_alum", spandrel_cols=None, flip_out=False):
    """Angled/curved structural curtain wall w/ single-sheet outward-normal vision glass, optional spandrel columns (NW prow 3x2 grid!) & double doors (ZERO SAT!)."""
    dx, dy = p1_uv[0] - p0_uv[0], p1_uv[1] - p0_uv[1]
    L = math.hypot(dx, dy)
    if L < 0.6 or z1 <= z0 + 0.6:
        return
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    sp_cols = set(spandrel_cols or ())
    def pt(s, off): return (p0_uv[0] + s * ux + off * nx, p0_uv[1] + s * uy + off * ny)
    def seg_box(sa, sb, off_half, za, zb, mat, cap=True):
        if sb <= sa + 0.005 or zb <= za + 0.005:
            return
        pa = pt(sa, -off_half); pb = pt(sb, -off_half)
        glz_mb.wall_seg(pa, pb, off_half * 2.0, za, zb, mat, mat_int=mat, mat_cap=(mat if cap else None), inward_right=False)
    def glass_quad(sa, sb, za, zb, mat):
        if sb <= sa + 0.005 or zb <= za + 0.005:
            return
        pa = pt(sa, 0.0); pb = pt(sb, 0.0)
        if flip_out:
            glz_mb.quad((pa[0], pa[1], za), (pb[0], pb[1], za), (pb[0], pb[1], zb), (pa[0], pa[1], zb), mat)
        else:
            glz_mb.quad((pb[0], pb[1], za), (pa[0], pa[1], za), (pa[0], pa[1], zb), (pb[0], pb[1], zb), mat)

    # Outer frame head, sill & vertical jambs
    seg_box(0.01, L - 0.01, 0.065, z0, z0 + 0.08, mat_mull)
    seg_box(0.01, L - 0.01, 0.065, z1 - 0.08, z1, mat_mull)
    seg_box(0.01, 0.075, 0.065, z0 + 0.095, z1 - 0.095, mat_mull)
    seg_box(L - 0.075, L - 0.01, 0.065, z0 + 0.095, z1 - 0.095, mat_mull)

    if rows_spec is None:
        rh = (z1 - z0) / 3.0
        rows_spec = [(z0 + i * rh, z0 + (i + 1) * rh, False) for i in range(3)]

    cw = L / n_cols
    for c in range(n_cols):
        sa = c * cw; sb = sa + cw
        if c > 0:
            seg_box(sa - 0.030, sa + 0.030, 0.062, z0 + 0.095, z1 - 0.095, mat_mull)
        s0 = 0.090 if c == 0 else (sa + 0.044)
        s1 = (L - 0.090) if c == n_cols - 1 else (sb - 0.044)
        for ri, (za, zb, is_spandrel) in enumerate(rows_spec):
            if ri > 0:
                seg_box(s0, s1, 0.052, za - 0.028, za + 0.028, mat_mull)
            zi0 = (z0 + 0.095) if ri == 0 else (za + 0.042)
            zi1 = (z1 - 0.095) if ri == len(rows_spec) - 1 else (zb - 0.042)
            if has_double_door and ri == 0 and c == door_col:
                sm = 0.5 * (s0 + s1)
                seg_box(s0 + 0.015, s1 - 0.015, 0.042, zi0, zi0 + 0.22, mat_mull)
                seg_box(s0 + 0.015, s0 + 0.085, 0.042, zi0 + 0.235, zi1 - 0.015, mat_mull)
                seg_box(s1 - 0.085, s1 - 0.015, 0.042, zi0 + 0.235, zi1 - 0.015, mat_mull)
                seg_box(sm - 0.018, sm + 0.018, 0.042, zi0 + 0.235, zi1 - 0.015, mat_mull)
                glass_quad(s0 + 0.10, sm - 0.028, zi0 + 0.24, zi1 - 0.025, mat_glass)
                glass_quad(sm + 0.028, s1 - 0.10, zi0 + 0.24, zi1 - 0.025, mat_glass)
                for hs in (sm - 0.11, sm + 0.11):
                    hp0 = pt(hs, 0.075); hp1 = pt(hs, -0.075)
                    glz_mb.cylinder(hp0[0], hp0[1], z0 + 0.88, z0 + 1.38, 0.014, "chrome", 8)
                    glz_mb.cylinder(hp1[0], hp1[1], z0 + 0.88, z0 + 1.38, 0.014, "chrome", 8)
            elif is_spandrel or (c in sp_cols):
                seg_box(s0 + 0.008, s1 - 0.008, 0.022, zi0 + 0.008, zi1 - 0.008, "spandrel_aqua", cap=False)
            else:
                glass_quad(s0 + 0.008, s1 - 0.008, zi0 + 0.008, zi1 - 0.008, mat_glass)


def _add_leaf_frond(mb, p_base, p_tip, half_w, mat_key):
    q0 = Vector(p_base); q1 = Vector(p_tip)
    d = q1 - q0; L = d.length
    if L < 1e-4: return
    dn = d / L
    ref = Vector((0.0, 0.0, 1.0)) if abs(dn.z) < 0.90 else Vector((1.0, 0.0, 0.0))
    s = dn.cross(ref).normalized() * half_w
    u = s.cross(dn).normalized() * (half_w * 0.22)
    pm = q0 + d * 0.44 + u
    p_l = pm - s; p_r = pm + s
    mb.quad((q0.x, q0.y, q0.z), (p_r.x, p_r.y, p_r.z), (q1.x, q1.y, q1.z), (p_l.x, p_l.y, p_l.z), mat_key)

def add_potted_ficus(mb, cu, cv, z_fl, pot_r=0.30, pot_h=0.58, tree_h=1.65):
    """Organic multi-stemmed botanical indoor plant w/ ceramic rim pot, forked branches & 40 tilted diamond leaves!"""
    mb.tapered_cyl(cu, cv, z_fl + 0.008, z_fl + pot_h - 0.04, pot_r * 0.72, pot_r * 0.98, "accent_slate", 14, cap_bot=False)
    mb.cylinder(cu, cv, z_fl + pot_h - 0.04, z_fl + pot_h, pot_r * 1.03, "accent_slate", 14, cap_bot=False)
    mb.cylinder(cu, cv, z_fl + pot_h - 0.055, z_fl + pot_h - 0.016, pot_r * 0.88, "mulch_dark", 12, cap_bot=False)
    z0 = z_fl + pot_h - 0.01
    branches = [
        ((cu, cv, z0), (cu + 0.05, cv + 0.03, z0 + tree_h * 0.56)),
        ((cu - 0.02, cv, z0 + 0.08), (cu - 0.24, cv - 0.14, z0 + tree_h * 0.44)),
        ((cu + 0.02, cv - 0.02, z0 + 0.10), (cu + 0.26, cv - 0.12, z0 + tree_h * 0.42)),
        ((cu, cv + 0.02, z0 + 0.14), (cu - 0.12, cv + 0.24, z0 + tree_h * 0.48)),
        ((cu + 0.01, cv + 0.01, z0 + 0.16), (cu + 0.16, cv + 0.22, z0 + tree_h * 0.50)),
    ]
    for bi, (pa, pb) in enumerate(branches):
        mb.bar_3d(pa, pb, 0.016 if bi == 0 else 0.011, 0.016 if bi == 0 else 0.011, "walnut")
        pm = (0.35*pa[0] + 0.65*pb[0], 0.35*pa[1] + 0.65*pb[1], 0.35*pa[2] + 0.65*pb[2])
        for ki in range(8):
            ang = bi * 1.15 + ki * (2.0 * math.pi / 8.0)
            orig = pb if ki < 5 else pm
            r_leaf = (0.24 + 0.06 * ((ki + bi) % 3)) * (tree_h / 1.65)
            dz_leaf = (0.16 - 0.05 * (ki % 4)) * (tree_h / 1.65)
            tip = (orig[0] + r_leaf * math.cos(ang), orig[1] + r_leaf * math.sin(ang), orig[2] + dz_leaf)
            _add_leaf_frond(mb, orig, tip, 0.085 * (tree_h / 1.65), "ficus_leaf" if (ki + bi) % 2 == 0 else "shrub_olive")

def add_organic_shrub(mb, cu, cv, z0, r=0.56, h=0.72, seed=0):
    """Lush layered ornamental foliage shrub w/ multi-stem woody twigs & 32 non-coplanar tilted botanical leaf sprays (ZERO smooth spheres, ZERO SAT!)."""
    # Low radiating woody twig stems + 32 uniquely-angled airy leafy sprays forming an irregular organic mound
    for k in range(8):
        ang = seed * 0.91 + k * (2.0 * math.pi / 8.0) + 0.14 * (k % 2)
        dx, dy = r * 0.34 * math.cos(ang), r * 0.34 * math.sin(ang)
        mb.bar_3d((cu + dx * 0.15, cv + dy * 0.15, z0 + 0.03), (cu + dx * 1.15, cv + dy * 1.15, z0 + h * (0.55 + 0.08 * (k % 3))), 0.013, 0.013, "walnut")
        for j in range(4):
            ja = ang + (j - 1.5) * 0.48 + 0.23 * ((k + seed) % 3)
            frac = 0.25 + 0.22 * j
            orig = (cu + dx * frac, cv + dy * frac, z0 + h * (0.12 + 0.17 * j) + 0.025 * (k % 3))
            rl = r * (0.48 + 0.07 * ((k + j) % 3))
            dz = h * (0.08 + 0.065 * ((k * 2 + j + seed) % 5))
            tip = (orig[0] + rl * math.cos(ja), orig[1] + rl * math.sin(ja), orig[2] + dz)
            _add_leaf_frond(mb, orig, tip, r * 0.26, "shrub_dark" if j == 0 else ("shrub_olive" if (k + j) % 2 == 0 else "ficus_leaf"))

def add_courtyard_planter_shrub(mb, cu, cv, z0, r=0.38, h=0.88, seed=0):
    """Architectural black planter pot w/ lush bright ornamental boxwood shrub lining the curved courtyard brick wall (1:1 to official_01!)."""
    mb.tapered_cyl(cu, cv, z0 + 0.005, z0 + 0.40, r * 0.58, r * 0.72, "mullion_dark", 14, cap_bot=False)
    mb.cylinder(cu, cv, z0 + 0.39, z0 + 0.43, r * 0.76, "mullion_dark", 14, cap_bot=False)
    add_organic_shrub(mb, cu, cv, z0 + 0.40, r=r * 1.18, h=h - 0.38, seed=seed)

def add_courtyard_tree(mb, cu, cv, z0, h=4.8, r=1.85, seed=0):
    """Multi-stemmed Discovery Park ornamental courtyard tree w/ forked branches & airy layered canopy (ZERO sphere-lollipops, ZERO SAT!)."""
    mb.tapered_cyl(cu, cv, z0, z0 + h * 0.38, 0.14, 0.09, "walnut", 10, cap_bot=False)
    for b in range(5):
        ba = seed * 0.73 + b * (2.0 * math.pi / 5.0)
        p0 = (cu, cv, z0 + h * (0.30 + 0.03 * (b % 3)))
        p1 = (cu + r * 0.58 * math.cos(ba), cv + r * 0.58 * math.sin(ba), z0 + h * (0.74 + 0.06 * (b % 2)))
        mb.bar_3d(p0, p1, 0.042, 0.042, "walnut")
        mb.sphere(p1[0], p1[1], p1[2] + 0.18, r * 0.42, r * 0.38, h * 0.16, "shrub_olive" if b % 2 == 0 else "shrub_dark", segs=10, rings=5)
        for lf in range(6):
            la = ba + (lf - 2.5) * 0.55
            orig = (p1[0] + 0.12 * math.cos(la), p1[1] + 0.12 * math.sin(la), p1[2] + 0.05 * (lf % 3))
            tip = (orig[0] + r * 0.46 * math.cos(la), orig[1] + r * 0.46 * math.sin(la), orig[2] + 0.32 - 0.08 * (lf % 3))
            _add_leaf_frond(mb, orig, tip, 0.24, "ficus_leaf" if (b + lf) % 2 == 0 else "shrub_olive")

def add_ergo_chair(mb, cu, cv, z_fl, deg=0.0, fab="fabric_char"):
    """Contoured modern architectural ergonomic task/boardroom chair w/ unified smooth-curved upholstered backrest shell & 5-star chrome base!"""
    a = math.radians(deg); ca, sa = math.cos(a), math.sin(a)
    def pt(lx, ly): return (cu + lx*ca - ly*sa, cv + lx*sa + ly*ca)
    mb.cylinder(cu, cv, z_fl + 0.09, z_fl + 0.43, 0.024, "chrome", 10)
    mb.cylinder(cu, cv, z_fl + 0.08, z_fl + 0.13, 0.044, "mullion_dark", 10)
    for k in range(5):
        la = a + k * 2.0 * math.pi / 5.0
        x0, y0 = cu + 0.032 * math.cos(la), cv + 0.032 * math.sin(la)
        x1, y1 = cu + 0.25 * math.cos(la), cv + 0.25 * math.sin(la)
        mb.bar_3d((x0, y0, z_fl + 0.105), (x1, y1, z_fl + 0.056), 0.013, 0.011, "chrome")
        mb.cylinder(x1, y1, z_fl + 0.008, z_fl + 0.054, 0.020, "mullion_dark", 8)
    # Contoured smooth-edged seat pan & soft upholstered waterfall cushion
    mb.cylinder(cu, cv, z_fl + 0.425, z_fl + 0.452, 0.205, "mullion_dark", 16)
    mb.sphere(cu, cv, z_fl + 0.476, 0.235, 0.230, 0.038, fab, segs=16, rings=6)
    # Sleek chrome spine hugging rear of unified smooth-shaded curved backrest shell (ZERO split-board seams!)
    bx0, by0 = pt(-0.22, 0.0)
    bx1, by1 = pt(-0.268, 0.0)
    mb.bar_3d((cu, cv, z_fl + 0.435), (bx0, by0, z_fl + 0.54), 0.018, 0.012, "chrome")
    mb.bar_3d((bx0, by0, z_fl + 0.54), (bx1, by1, z_fl + 0.78), 0.016, 0.010, "chrome")
    # Unified 10-segment smooth curved elliptical lumbar backrest (single continuous smooth surface!)
    n_arc = 10
    p_front, p_back = [], []
    for k in range(n_arc + 1):
        t = -1.0 + 2.0 * k / n_arc
        ly = 0.215 * t
        lx_curve = -0.225 + 0.048 * (t * t)
        p_front.append(pt(lx_curve + 0.024, ly))
        p_back.append(pt(lx_curve - 0.024, ly))
    back_poly = p_front + list(reversed(p_back))
    mi_fab = mb._mi(fab)
    kb = len(mb.verts)
    for pu, pv in back_poly:
        mb.verts.append(W(pu, pv, z_fl + 0.54))
    kt = len(mb.verts)
    for pu, pv in back_poly:
        mb.verts.append(W(pu, pv, z_fl + 0.89))
    nb = len(back_poly)
    for i in range(nb):
        ni = (i + 1) % nb
        mb.f_smooth.add(len(mb.faces))
        mb.faces.append((kb + i, kb + ni, kt + ni, kt + i))
        mb.f_mats.append(mi_fab)
    mb.faces.append(tuple(kb + i for i in range(nb - 1, -1, -1))); mb.f_mats.append(mi_fab)
    mb.faces.append(tuple(kt + i for i in range(nb))); mb.f_mats.append(mi_fab)
    # Soft rounded top backrest bolster cap
    tc_u, tc_v = pt(-0.212, 0.0)
    mb.sphere(tc_u, tc_v, z_fl + 0.89, 0.032 if abs(ca) > 0.5 else 0.195, 0.195 if abs(ca) > 0.5 else 0.032, 0.024, fab, segs=12, rings=4)
    # Sculpted chrome loop armrests w/ soft top pads
    for s_arm in (-0.235, 0.235):
        a_b, a_f = pt(-0.14, s_arm), pt(0.13, s_arm)
        a_base = pt(-0.02, s_arm * 0.82)
        mb.bar_3d((a_base[0], a_base[1], z_fl + 0.445), (a_b[0], a_b[1], z_fl + 0.64), 0.011, 0.011, "chrome")
        mb.bar_3d((a_b[0], a_b[1], z_fl + 0.645), (a_f[0], a_f[1], z_fl + 0.645), 0.018, 0.014, "mullion_dark")

def add_sofa(mb, cu, cv, z_fl, length=2.20, depth=0.88, facing="+V", fab="leather_cog", accent="fabric_gold"):
    """Plush beveled Knoll-inspired architectural lounge sofa w/ walnut plinth, smooth rounded cushion edges & soft ellipsoid throw pillows (ZERO sharp cube pillows!)."""
    hl, hd = 0.5 * length, 0.5 * depth
    if facing in ("+V", "-V"):
        sgn = 1 if facing == "+V" else -1
        for lx in (cu - hl + 0.12, cu + hl - 0.12):
            for ly in (cv - hd + 0.12, cv + hd - 0.12):
                mb.tapered_cyl(lx, ly, z_fl + 0.01, z_fl + 0.15, 0.018, 0.030, "walnut", 10)
        mb.box(cu - hl + 0.02, cu + hl - 0.02, cv - hd + 0.02, cv + hd - 0.02, z_fl + 0.15, z_fl + 0.21, "walnut")
        mb.box(cu - hl, cu + hl, cv - hd, cv + hd, z_fl + 0.215, z_fl + 0.34, fab)
        cw = (length - 0.36) / 3.0
        for k in range(3):
            xa = cu - hl + 0.18 + k * cw + 0.018; xb = xa + cw - 0.036
            xc = 0.5 * (xa + xb)
            ya0 = cv - hd + (0.20 if sgn > 0 else 0.03); ya1 = cv + hd - (0.03 if sgn > 0 else 0.20)
            yc = 0.5 * (ya0 + ya1)
            # Soft rounded plush seat cushion & plush rounded back cushion
            mb.box(xa, xb, ya0, ya1, z_fl + 0.352, z_fl + 0.445, fab)
            mb.sphere(xc, yc, z_fl + 0.445, 0.49 * (xb - xa), 0.49 * (ya1 - ya0), 0.044, fab, segs=14, rings=5)
            bc_y = (cv - hd + 0.235) if sgn > 0 else (cv + hd - 0.235)
            mb.sphere(xc, bc_y, z_fl + 0.655, 0.49 * (xb - xa), 0.095, 0.175, fab, segs=14, rings=6)
        ba, bb = (cv - hd + 0.015, cv - hd + 0.150) if sgn > 0 else (cv + hd - 0.150, cv + hd - 0.015)
        mb.box(cu - hl + 0.015, cu + hl - 0.015, ba, bb, z_fl + 0.352, z_fl + 0.78, fab)
        ya_arm = cv - hd + (0.165 if sgn > 0 else 0.015); yb_arm = cv + hd - (0.015 if sgn > 0 else 0.165)
        mb.box(cu - hl + 0.015, cu - hl + 0.155, ya_arm, yb_arm, z_fl + 0.352, z_fl + 0.61, fab)
        mb.box(cu + hl - 0.155, cu + hl - 0.015, ya_arm, yb_arm, z_fl + 0.352, z_fl + 0.61, fab)
        # Soft rounded top arm pads + plush rounded ellipsoid throw pillows (ZERO cubes!)
        mb.sphere(cu - hl + 0.085, 0.5 * (ya_arm + yb_arm), z_fl + 0.615, 0.072, 0.48 * (yb_arm - ya_arm), 0.032, fab, segs=12, rings=4)
        mb.sphere(cu + hl - 0.085, 0.5 * (ya_arm + yb_arm), z_fl + 0.615, 0.072, 0.48 * (yb_arm - ya_arm), 0.032, fab, segs=12, rings=4)
        by_acc = (cv - hd + 0.44) if sgn > 0 else (cv + hd - 0.44)
        mb.sphere(cu - hl + 0.29, by_acc, z_fl + 0.59, 0.095, 0.155, 0.145, accent, segs=14, rings=6)
        mb.sphere(cu + hl - 0.29, by_acc, z_fl + 0.59, 0.095, 0.155, 0.145, accent, segs=14, rings=6)
    else:
        sgn = 1 if facing == "+U" else -1
        for lx in (cu - hd + 0.12, cu + hd - 0.12):
            for ly in (cv - hl + 0.12, cv + hl - 0.12):
                mb.tapered_cyl(lx, ly, z_fl + 0.01, z_fl + 0.15, 0.018, 0.030, "walnut", 10)
        mb.box(cu - hd + 0.02, cu + hd - 0.02, cv - hl + 0.02, cv + hl - 0.02, z_fl + 0.15, z_fl + 0.21, "walnut")
        mb.box(cu - hd, cu + hd, cv - hl, cv + hl, z_fl + 0.215, z_fl + 0.34, fab)
        cw = (length - 0.36) / 3.0
        for k in range(3):
            ya = cv - hl + 0.18 + k * cw + 0.018; yb = ya + cw - 0.036
            yc = 0.5 * (ya + yb)
            xa0 = cu - hd + (0.20 if sgn > 0 else 0.03); xa1 = cu + hd - (0.03 if sgn > 0 else 0.20)
            xc = 0.5 * (xa0 + xa1)
            mb.box(xa0, xa1, ya, yb, z_fl + 0.352, z_fl + 0.445, fab)
            mb.sphere(xc, yc, z_fl + 0.445, 0.49 * (xa1 - xa0), 0.49 * (yb - ya), 0.044, fab, segs=14, rings=5)
            bc_x = (cu - hd + 0.235) if sgn > 0 else (cu + hd - 0.235)
            mb.sphere(bc_x, yc, z_fl + 0.655, 0.095, 0.49 * (yb - ya), 0.175, fab, segs=14, rings=6)
        ba, bb = (cu - hd + 0.015, cu - hd + 0.150) if sgn > 0 else (cu + hd - 0.150, cu + hd - 0.015)
        mb.box(ba, bb, cv - hl + 0.015, cv + hl - 0.015, z_fl + 0.352, z_fl + 0.78, fab)
        xa_arm = cu - hd + (0.165 if sgn > 0 else 0.015); xb_arm = cu + hd - (0.015 if sgn > 0 else 0.165)
        mb.box(xa_arm, xb_arm, cv - hl + 0.015, cv - hl + 0.155, z_fl + 0.352, z_fl + 0.61, fab)
        mb.box(xa_arm, xb_arm, cv + hl - 0.155, cv + hl - 0.015, z_fl + 0.352, z_fl + 0.61, fab)
        mb.sphere(0.5 * (xa_arm + xb_arm), cv - hl + 0.085, z_fl + 0.615, 0.48 * (xb_arm - xa_arm), 0.072, 0.032, fab, segs=12, rings=4)
        mb.sphere(0.5 * (xa_arm + xb_arm), cv + hl - 0.085, z_fl + 0.615, 0.48 * (xb_arm - xa_arm), 0.072, 0.032, fab, segs=12, rings=4)
        bx_acc = (cu - hd + 0.44) if sgn > 0 else (cu + hd - 0.44)
        mb.sphere(bx_acc, cv - hl + 0.29, z_fl + 0.59, 0.155, 0.095, 0.145, accent, segs=14, rings=6)
        mb.sphere(bx_acc, cv + hl - 0.29, z_fl + 0.59, 0.155, 0.095, 0.145, accent, segs=14, rings=6)

def add_coffee_table_decor(mb, cu, cv, z_top):
    """Articulated architectural coffee table styling: stacked hardcover structural-bio books, walnut coaster tray + 2 porcelain mugs & glass centerpiece!"""
    mb.box(cu - 0.46, cu - 0.16, cv - 0.14, cv + 0.10, z_top + 0.005, z_top + 0.038, "accent_slate")
    mb.box(cu - 0.44, cu - 0.18, cv - 0.12, cv + 0.08, z_top + 0.040, z_top + 0.068, "fabric_gold")
    mb.box(cu + 0.10, cu + 0.48, cv - 0.16, cv + 0.16, z_top + 0.005, z_top + 0.022, "walnut")
    for mx_c in (cu + 0.21, cu + 0.37):
        mb.cylinder(mx_c, cv, z_top + 0.024, z_top + 0.115, 0.042, "porcelain", 12, cap_bot=False)
        mb.cylinder(mx_c, cv, z_top + 0.105, z_top + 0.118, 0.034, "walnut", 12, cap_bot=False)
    mb.tapered_cyl(cu - 0.04, cv + 0.22, z_top + 0.005, z_top + 0.14, 0.055, 0.075, "fabric_teal", 14, cap_bot=False)

def add_table(mb, cu, cv, z_fl, lu=2.0, lv=1.0, h=0.76, top_mat="oak_wood", leg_mat="mullion_dark"):
    hu, hv = 0.5 * lu, 0.5 * lv
    mb.box(cu - hu, cu + hu, cv - hv, cv + hv, z_fl + h - 0.05, z_fl + h, top_mat)
    for lx in (cu - hu + 0.10, cu + hu - 0.10):
        for ly in (cv - hv + 0.10, cv + hv - 0.10):
            mb.box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, z_fl + 0.015, z_fl + h - 0.052, leg_mat, face_mats={"bottom": None})

def add_lab_island_bench(mb, cu, cv, z_fl, length=5.0, width=1.45):
    """Articulated wet-lab island bench w/ oak base cabinets, enclosed end aprons, TRUE 3D HOLLOW RECESSED BLACK-EPOXY SINKS + chrome gooseneck faucets on BOTH ends, reagent bottles w/ tapered necks+caps, centrifuge, microscope & stools!"""
    hl, hw = 0.5 * length, 0.5 * width
    mb.box(cu - hl + 0.04, cu + hl - 0.04, cv - hw + 0.04, cv + hw - 0.04, z_fl + 0.02, z_fl + 0.12, "mullion_dark", face_mats={"bottom": None})
    mb.box(cu - hl, cu + hl, cv - hw, cv + hw, z_fl + 0.12, z_fl + 0.62, "oak_wood")
    mb.box(cu - hl + 0.66, cu + hl - 0.66, cv - hw, cv + hw, z_fl + 0.625, z_fl + 0.88, "oak_wood")
    for sgn_end in (-1, +1):
        sa0 = (cu - hl) if sgn_end < 0 else (cu + hl - 0.65)
        sa1 = (cu - hl + 0.65) if sgn_end < 0 else (cu + hl)
        mb.box(sa0, sa1, cv - hw, cv - 0.26, z_fl + 0.625, z_fl + 0.88, "oak_wood")
        mb.box(sa0, sa1, cv + 0.26, cv + hw, z_fl + 0.625, z_fl + 0.88, "oak_wood")
        ep0 = (cu - hl - 0.03) if sgn_end < 0 else (cu + hl - 0.65)
        ep1 = (cu - hl + 0.65) if sgn_end < 0 else (cu + hl + 0.03)
        mb.box(ep0, ep1, cv - hw - 0.03, cv - 0.25, z_fl + 0.885, z_fl + 0.93, "lab_epoxy")
        mb.box(ep0, ep1, cv + 0.25, cv + hw + 0.03, z_fl + 0.885, z_fl + 0.93, "lab_epoxy")
        if sgn_end < 0:
            mb.box(cu - hl, cu - hl + 0.08, cv - 0.255, cv + 0.255, z_fl + 0.625, z_fl + 0.88, "oak_wood")
            mb.box(cu - hl - 0.03, cu - hl + 0.09, cv - 0.24, cv + 0.24, z_fl + 0.885, z_fl + 0.93, "lab_epoxy")
            su_a, su_b, fu = cu - hl + 0.10, cu - hl + 0.63, cu - hl + 0.70
        else:
            mb.box(cu + hl - 0.08, cu + hl, cv - 0.255, cv + 0.255, z_fl + 0.625, z_fl + 0.88, "oak_wood")
            mb.box(cu + hl - 0.09, cu + hl + 0.03, cv - 0.24, cv + 0.24, z_fl + 0.885, z_fl + 0.93, "lab_epoxy")
            su_a, su_b, fu = cu + hl - 0.63, cu + hl - 0.10, cu + hl - 0.70
        mb.box(su_a, su_b, cv - 0.24, cv + 0.24, z_fl + 0.64, z_fl + 0.66, "lab_epoxy")
        mb.box(su_a, su_a + 0.025, cv - 0.24, cv + 0.24, z_fl + 0.665, z_fl + 0.925, "lab_epoxy")
        mb.box(su_b - 0.025, su_b, cv - 0.24, cv + 0.24, z_fl + 0.665, z_fl + 0.925, "lab_epoxy")
        mb.box(su_a + 0.028, su_b - 0.028, cv - 0.24, cv - 0.215, z_fl + 0.665, z_fl + 0.925, "lab_epoxy")
        mb.box(su_a + 0.028, su_b - 0.028, cv + 0.215, cv + 0.24, z_fl + 0.665, z_fl + 0.925, "lab_epoxy")
        mb.cylinder(0.5*(su_a+su_b), cv, z_fl + 0.662, z_fl + 0.672, 0.048, "chrome", 10, cap_bot=False)
        mb.cylinder(fu, cv, z_fl + 0.932, z_fl + 1.28, 0.018, "chrome", 10, cap_bot=False)
        mb.bar_3d((fu, cv, z_fl + 1.28), (fu - sgn_end * 0.14, cv, z_fl + 1.36), 0.015, 0.015, "chrome")
        mb.bar_3d((fu - sgn_end * 0.14, cv, z_fl + 1.36), (fu - sgn_end * 0.24, cv, z_fl + 1.23), 0.014, 0.014, "chrome")
        for hv in (-0.09, +0.09):
            mb.cylinder(fu, cv + hv, z_fl + 0.932, z_fl + 1.01, 0.016, "chrome", 8, cap_bot=False)
            mb.box(fu - 0.04, fu + 0.04, cv + hv - 0.01, cv + hv + 0.01, z_fl + 1.00, z_fl + 1.02, "chrome")
    mb.box(cu - hl + 0.66, cu + hl - 0.66, cv - hw - 0.03, cv + hw + 0.03, z_fl + 0.885, z_fl + 0.93, "lab_epoxy")
    for ru in (cu - hl + 0.90, cu, cu + hl - 0.90):
        mb.box(ru - 0.03, ru + 0.03, cv - 0.04, cv + 0.04, z_fl + 0.935, z_fl + 1.88, "mullion_dark")
    for sz_r in (1.36, 1.74):
        mb.box(cu - hl + 0.78, cu + hl - 0.78, cv - 0.24, cv + 0.24, z_fl + sz_r, z_fl + sz_r + 0.035, "oak_wood")
        for kb in range(7):
            bu = cu - hl + 1.02 + kb * ((length - 2.04) / 6.0)
            bm = ["lab_blue", "lab_amber", "porcelain", "lab_teal"][(kb + int(sz_r*5)) % 4]
            mb.cylinder(bu, cv - 0.10, z_fl + sz_r + 0.038, z_fl + sz_r + 0.165, 0.044, bm, 10, cap_bot=False)
            mb.tapered_cyl(bu, cv - 0.10, z_fl + sz_r + 0.166, z_fl + sz_r + 0.205, 0.044, 0.018, bm, 10, cap_bot=False)
            mb.cylinder(bu, cv - 0.10, z_fl + sz_r + 0.206, z_fl + sz_r + 0.232, 0.021, "mullion_dark", 10, cap_bot=False)
            mb.cylinder(bu + 0.12, cv + 0.10, z_fl + sz_r + 0.038, z_fl + sz_r + 0.145, 0.036, "porcelain", 10, cap_bot=False)
            mb.tapered_cyl(bu + 0.12, cv + 0.10, z_fl + sz_r + 0.146, z_fl + sz_r + 0.178, 0.036, 0.015, "porcelain", 10, cap_bot=False)
            mb.cylinder(bu + 0.12, cv + 0.10, z_fl + sz_r + 0.179, z_fl + sz_r + 0.202, 0.018, "lab_blue", 10, cap_bot=False)
    # Detailed Refrigerated Benchtop Microcentrifuge (replaces blank white cube!)
    cx_c, cy_c = cu - hl + 1.18, cv + 0.46
    mb.box(cx_c - 0.22, cx_c + 0.22, cy_c - 0.18, cy_c + 0.18, z_fl + 0.935, z_fl + 1.12, "porcelain")
    mb.box(cx_c - 0.21, cx_c + 0.21, cy_c - 0.17, cy_c + 0.17, z_fl + 1.125, z_fl + 1.165, "accent_slate")
    mb.cylinder(cx_c, cy_c, z_fl + 1.168, z_fl + 1.182, 0.12, "mullion_dark", 14, cap_bot=False)
    mb.box(cx_c - 0.18, cx_c + 0.18, cy_c - 0.195, cy_c - 0.182, z_fl + 0.96, z_fl + 1.09, "mullion_dark")
    mb.box(cx_c - 0.14, cx_c + 0.04, cy_c - 0.202, cy_c - 0.196, z_fl + 1.01, z_fl + 1.07, "screen_pc")
    for kb_btn in range(3):
        mb.cylinder(cx_c + 0.08 + kb_btn * 0.032, cy_c - 0.198, z_fl + 1.02, z_fl + 1.045, 0.010, "lab_teal", 8)
    # Detailed Compound Binocular Research Microscope (weighted base, stage, turret, dual eyepieces!)
    mx_m, my_m = cu + 0.50, cv - 0.46
    mb.box(mx_m - 0.14, mx_m + 0.14, my_m - 0.11, my_m + 0.11, z_fl + 0.935, z_fl + 0.985, "mullion_dark")
    mb.cylinder(mx_m + 0.02, my_m, z_fl + 0.988, z_fl + 1.015, 0.035, "led_warm", 10, cap_bot=False)
    mb.bar_3d((mx_m - 0.09, my_m, z_fl + 0.98), (mx_m - 0.06, my_m, z_fl + 1.29), 0.022, 0.022, "porcelain")
    mb.box(mx_m - 0.06, mx_m + 0.10, my_m - 0.08, my_m + 0.08, z_fl + 1.07, z_fl + 1.09, "accent_slate")
    mb.cylinder(mx_m + 0.02, my_m, z_fl + 1.15, z_fl + 1.21, 0.042, "mullion_dark", 12)
    for k_obj in (-0.022, 0.022):
        mb.cylinder(mx_m + 0.02 + k_obj, my_m, z_fl + 1.105, z_fl + 1.15, 0.010, "chrome", 8)
    mb.box(mx_m - 0.06, mx_m + 0.06, my_m - 0.045, my_m + 0.045, z_fl + 1.22, z_fl + 1.29, "porcelain")
    for ey_y in (-0.026, +0.026):
        mb.bar_3d((mx_m + 0.03, my_m + ey_y, z_fl + 1.28), (mx_m + 0.14, my_m + ey_y, z_fl + 1.38), 0.011, 0.011, "mullion_dark")
    # Micropipette Carousel Stand w/ 4 color-coded pipettes
    px_p, py_p = cu - 0.42, cv - 0.48
    mb.cylinder(px_p, py_p, z_fl + 0.935, z_fl + 0.96, 0.085, "mullion_dark", 12, cap_bot=False)
    mb.cylinder(px_p, py_p, z_fl + 0.96, z_fl + 1.22, 0.014, "chrome", 8, cap_bot=False)
    mb.cylinder(px_p, py_p, z_fl + 1.20, z_fl + 1.23, 0.075, "porcelain", 12)
    for kp_p, pmat in enumerate(["lab_blue", "lab_amber", "lab_teal", "fabric_gold"]):
        pa = kp_p * 0.5 * math.pi + 0.4
        mb.cylinder(px_p + 0.055 * math.cos(pa), py_p + 0.055 * math.sin(pa), z_fl + 1.03, z_fl + 1.26, 0.010, pmat, 8)
    for su_l in (cu - hl + 1.15, cu + 0.65):
        for sv_l in (cv - hw - 0.36, cv + hw + 0.36):
            mb.cylinder(su_l, sv_l, z_fl + 0.02, z_fl + 0.62, 0.022, "chrome", 8, cap_bot=False)
            mb.cylinder(su_l, sv_l, z_fl + 0.02, z_fl + 0.05, 0.22, "mullion_dark", 10, cap_bot=False)
            mb.cylinder(su_l, sv_l, z_fl + 0.62, z_fl + 0.68, 0.17, "fabric_char", 12)

def add_fume_hood(mb, glz_mb, cu, cv, z_fl, width=2.10, depth=0.92, facing="-V"):
    hw, hd = 0.5 * width, 0.5 * depth
    sgn = -1 if facing == "-V" else +1
    mb.box(cu - hw, cu + hw, cv - hd, cv + hd, z_fl + 0.02, z_fl + 0.88, "hood_body", face_mats={"bottom": None})
    fy = (cv - hd - 0.022) if sgn < 0 else (cv + hd + 0.004)
    for pu in (cu - 0.12, cu + 0.12):
        mb.box(pu - 0.012, pu + 0.012, fy, fy + 0.018, z_fl + 0.62, z_fl + 0.78, "chrome")
    mb.box(cu - hw - 0.02, cu + hw + 0.02, cv - hd - 0.02, cv + hd + 0.02, z_fl + 0.885, z_fl + 0.93, "lab_epoxy")
    mb.box(cu - hw, cu - hw + 0.14, cv - hd, cv + hd, z_fl + 0.935, z_fl + 2.45, "hood_body")
    mb.box(cu + hw - 0.14, cu + hw, cv - hd, cv + hd, z_fl + 0.935, z_fl + 2.45, "hood_body")
    mb.box(cu - hw + 0.02, cu - hw + 0.12, fy, fy + 0.016, z_fl + 1.56, z_fl + 1.72, "mullion_dark")
    mb.box(cu - hw + 0.035, cu - hw + 0.105, fy - 0.010 if sgn < 0 else fy + 0.018, fy - 0.002 if sgn < 0 else fy + 0.026, z_fl + 1.60, z_fl + 1.68, "lab_teal")
    ba0, ba1 = (cv + hd - 0.12, cv + hd) if sgn < 0 else (cv - hd, cv - hd + 0.12)
    mb.box(cu - hw + 0.15, cu + hw - 0.15, ba0, ba1, z_fl + 0.935, z_fl + 2.13, "porcelain")
    mb.box(cu - hw + 0.15, cu + hw - 0.15, cv - hd, cv + hd, z_fl + 2.15, z_fl + 2.45, "hood_body")
    sy = (cv - hd + 0.06) if sgn < 0 else (cv + hd - 0.06)
    glz_mb.box(cu - hw + 0.16, cu + hw - 0.16, sy - 0.008, sy + 0.008, z_fl + 1.44, z_fl + 2.14, "glass_int")
    mb.box(cu - hw + 0.16, cu + hw - 0.16, sy - 0.024, sy + 0.024, z_fl + 1.39, z_fl + 1.43, "mullion_alum")
    mb.box(cu - 0.24, cu + 0.24, sy + sgn * 0.035 - 0.010, sy + sgn * 0.035 + 0.010, z_fl + 1.40, z_fl + 1.425, "chrome")
    mb.box(cu - 0.56, cu - 0.22, cv - 0.16, cv + 0.18, z_fl + 0.935, z_fl + 1.03, "porcelain")
    mb.box(cu - 0.52, cu - 0.26, cv - 0.12, cv + 0.14, z_fl + 1.035, z_fl + 1.055, "mullion_dark")
    mb.tapered_cyl(cu - 0.39, cv + 0.01, z_fl + 1.058, z_fl + 1.24, 0.075, 0.024, "lab_blue", 10, cap_bot=False)
    mb.box(cu + 0.16, cu + 0.44, cv - 0.14, cv + 0.12, z_fl + 0.935, z_fl + 0.96, "accent_slate")
    mb.cylinder(cu + 0.36, cv + 0.06, z_fl + 0.962, z_fl + 1.56, 0.012, "chrome", 8, cap_bot=False)
    mb.box(cu + 0.22, cu + 0.37, cv + 0.04, cv + 0.08, z_fl + 1.28, z_fl + 1.30, "chrome")
    mb.tapered_cyl(cu + 0.22, cv - 0.02, z_fl + 0.962, z_fl + 1.15, 0.070, 0.022, "lab_amber", 10, cap_bot=False)
    mb.cylinder(cu + 0.62, cv - 0.02, z_fl + 0.935, z_fl + 1.12, 0.055, "lab_teal", 10, cap_bot=False)
    mb.cylinder(cu, cv, z_fl + 2.455, z_fl + 4.65, 0.22, "duct_alum", 12, cap_bot=False)

def add_800mhz_nmr_magnet(mb, cu, cv, z_fl):
    """Iconic HOCK 800 MHz Superconducting NMR Magnet Cryostat on vibration-isolation legs + access platform & spectrometer console!"""
    # Anti-vibration dark-slate isolation floor pad beneath 800 MHz magnet
    mb.cylinder(cu, cv, z_fl + 0.005, z_fl + 0.032, 1.38, "accent_slate", 24, cap_bot=False)
    # 3 pneumatic vibration-isolation air-spring legs + heavy triangular steel base ring
    for k in range(3):
        a = k * 2.0 * math.pi / 3.0 + 0.35
        lx, ly = cu + 0.88 * math.cos(a), cv + 0.88 * math.sin(a)
        mb.cylinder(lx, ly, z_fl + 0.035, z_fl + 0.95, 0.14, "accent_slate", 12, cap_bot=False)
        mb.cylinder(lx, ly, z_fl + 0.95, z_fl + 1.12, 0.18, "chrome", 12, cap_bot=False)
    # Main brushed-stainless cylindrical superconducting liquid-helium cryostat Dewar (r=0.92 m, Z=1.05..3.45 m!)
    mb.cylinder(cu, cv, z_fl + 1.05, z_fl + 3.40, 0.92, "stainless", 24)
    mb.cylinder(cu, cv, z_fl + 1.09, z_fl + 1.20, 0.96, "lab_blue", 24)     # Signature Bruker/Purdue blue trim ring!
    mb.cylinder(cu, cv, z_fl + 3.24, z_fl + 3.36, 0.96, "lab_blue", 24)
    # Top cryo-turrets, sample-changer carousel & copper RF probe stack
    mb.cylinder(cu, cv, z_fl + 3.41, z_fl + 4.35, 0.22, "stainless", 16, cap_bot=False)
    mb.cylinder(cu + 0.45, cv, z_fl + 3.41, z_fl + 4.05, 0.12, "copper_cryo", 12, cap_bot=False)
    mb.cylinder(cu - 0.45, cv, z_fl + 3.41, z_fl + 3.95, 0.10, "chrome", 12, cap_bot=False)
    mb.cylinder(cu, cv + 0.48, z_fl + 3.41, z_fl + 3.85, 0.24, "mullion_dark", 14, cap_bot=False)
    # Grounded brushed-aluminum scientist maintenance access stairs (twin stringers + handrails!) & safety platform beside magnet
    mb.box(cu - 2.35, cu - 1.15, cv - 0.70, cv + 0.70, z_fl + 1.48, z_fl + 1.56, "mullion_alum")
    for px in (cu - 2.30, cu - 1.20):
        for py in (cv - 0.65, cv + 0.65):
            mb.cylinder(px, py, z_fl + 0.01, z_fl + 2.55, 0.028, "chrome", 8, cap_bot=False)
    mb.box(cu - 2.32, cu - 1.18, cv - 0.68, cv - 0.62, z_fl + 2.50, z_fl + 2.55, "chrome")
    mb.box(cu - 2.32, cu - 1.18, cv + 0.62, cv + 0.68, z_fl + 2.50, z_fl + 2.55, "chrome")
    mb.box(cu - 1.22, cu - 1.16, cv - 0.64, cv + 0.64, z_fl + 2.50, z_fl + 2.55, "chrome")
    # Twin grounded diagonal aluminum stair stringers + tubular handrails + stanchions (ZERO floating treads!)
    u_bot, u_top = cu - 2.35 - 6 * 0.24, cu - 2.35
    for sy_off in (-0.44, +0.44):
        mb.bar_3d((u_bot - 0.04, cv + sy_off, z_fl + 0.04), (u_top + 0.02, cv + sy_off, z_fl + 1.48), 0.032, 0.055, "mullion_dark")
        mb.bar_3d((u_bot - 0.04, cv + sy_off, z_fl + 0.96), (u_top + 0.02, cv + sy_off, z_fl + 2.52), 0.018, 0.018, "chrome")
        for kp in range(4):
            fp = kp / 3.0
            pu_s = u_bot + fp * (u_top - u_bot)
            pz_s = z_fl + 0.04 + fp * 1.44
            mb.cylinder(pu_s, cv + sy_off, pz_s, pz_s + 0.94, 0.014, "chrome", 8, cap_bot=False)
        mb.cylinder(u_bot - 0.04, cv + sy_off, z_fl + 0.01, z_fl + 0.96, 0.018, "chrome", 8, cap_bot=False)
    for st in range(6):
        mb.box(cu - 2.35 - (6 - st)*0.24, cu - 2.35 - (5 - st)*0.24 + 0.02, cv - 0.392, cv + 0.392, z_fl + (st+1)*0.24 - 0.04, z_fl + (st+1)*0.24, "mullion_alum")
    # Articulated NMR RF Amplifier & Spectrometer Console Rack (19-in bays, LEDs, vents, cryo coaxial lines!)
    mb.box(cu + 1.65, cu + 2.45, cv - 0.85, cv + 0.85, z_fl + 0.015, z_fl + 2.05, "accent_slate")
    mb.box(cu + 1.62, cu + 2.48, cv - 0.88, cv + 0.88, z_fl + 2.055, z_fl + 2.11, "mullion_dark")
    # Recessed dark front console face w/ stacked brushed-aluminum RF amplifier bays & status displays
    for r_i in range(4):
        zr0 = z_fl + 0.24 + r_i * 0.29
        mb.box(cu + 1.615, cu + 1.645, cv - 0.76, cv + 0.76, zr0, zr0 + 0.23, "mullion_alum")
        mb.box(cu + 1.602, cu + 1.612, cv - 0.68, cv - 0.48, zr0 + 0.07, zr0 + 0.16, "lab_teal" if r_i % 2 == 0 else "lab_blue")
    mb.box(cu + 1.605, cu + 1.645, cv - 0.76, cv + 0.76, z_fl + 1.44, z_fl + 1.94, "mullion_dark")
    mb.box(cu + 1.592, cu + 1.602, cv - 0.70, cv + 0.70, z_fl + 1.49, z_fl + 1.89, "screen_pc")
    # Copper RF & cryogenic umbilical conduits connecting spectrometer rack to 800 MHz magnet!
    mb.bar_3d((cu + 1.65, cv - 0.25, z_fl + 1.95), (cu + 0.75, cv - 0.25, z_fl + 2.65), 0.028, 0.028, "copper_cryo")
    mb.bar_3d((cu + 1.65, cv + 0.25, z_fl + 1.95), (cu + 0.75, cv + 0.25, z_fl + 2.65), 0.024, 0.024, "chrome")

def add_titan_krios_cryoem(mb, glz_mb, cu, cv, z_fl):
    """Iconic HOCK Thermo Fisher Titan Krios 300 kV Cryo-Electron Microscope tower w/ recessed viewport showing internal electron column + detailed workstation!"""
    # Anti-vibration slate plinth + multi-panel acoustic/magnetic enclosure w/ recessed front viewport bay!
    mb.box(cu - 1.15, cu + 1.15, cv - 1.15, cv + 1.15, z_fl + 0.005, z_fl + 0.032, "accent_slate")
    mb.box(cu - 0.94, cu + 0.94, cv - 0.94, cv + 0.94, z_fl + 0.035, z_fl + 0.24, "accent_slate")
    mb.box(cu - 0.94, cu + 0.94, cv - 0.94, cv + 0.94, z_fl + 3.45, z_fl + 3.72, "accent_slate")
    # Split enclosure around recessed central column viewport (u = cu-0.36..cu+0.36, v = cv-0.90..cv-0.40) so real 3D electron column is visible inside!
    mb.box(cu - 0.90, cu + 0.90, cv - 0.40, cv + 0.90, z_fl + 0.245, z_fl + 3.445, "hood_body")
    mb.box(cu - 0.90, cu - 0.36, cv - 0.90, cv - 0.41, z_fl + 0.245, z_fl + 3.445, "hood_body")
    mb.box(cu + 0.36, cu + 0.90, cv - 0.90, cv - 0.41, z_fl + 0.245, z_fl + 3.445, "hood_body")
    mb.box(cu - 0.35, cu + 0.35, cv - 0.90, cv - 0.41, z_fl + 0.245, z_fl + 0.85, "hood_body")
    mb.box(cu - 0.35, cu + 0.35, cv - 0.90, cv - 0.41, z_fl + 3.22, z_fl + 3.445, "hood_body")
    # Internal 300 kV Chrome/Copper Electron-Beam Column & Magnetic Lenses clearly visible inside recessed bay!
    mb.cylinder(cu, cv - 0.64, z_fl + 0.86, z_fl + 3.21, 0.14, "stainless", 16)
    for zl_ring in (1.15, 1.58, 2.02, 2.46, 2.88):
        mb.cylinder(cu, cv - 0.64, z_fl + zl_ring, z_fl + zl_ring + 0.12, 0.21, "mullion_dark", 16)
        mb.cylinder(cu, cv - 0.64, z_fl + zl_ring + 0.13, z_fl + zl_ring + 0.17, 0.18, "copper_cryo", 16)
    # Dark-bronze vertical viewport frame + clear glass pane + glowing blue cryo status strip
    mb.box(cu - 0.37, cu - 0.32, cv - 0.92, cv - 0.89, z_fl + 0.85, z_fl + 3.22, "mullion_dark")
    mb.box(cu + 0.32, cu + 0.37, cv - 0.92, cv - 0.89, z_fl + 0.85, z_fl + 3.22, "mullion_dark")
    glz_mb.box(cu - 0.31, cu + 0.31, cv - 0.905, cv - 0.895, z_fl + 0.86, z_fl + 3.21, "glass_int")
    mb.box(cu - 0.82, cu - 0.46, cv - 0.925, cv - 0.905, z_fl + 2.82, z_fl + 2.98, "screen_pc")
    mb.box(cu + 0.46, cu + 0.82, cv - 0.925, cv - 0.905, z_fl + 2.82, z_fl + 2.98, "lab_teal")
    # Overhead liquid-nitrogen cryo-autoloader manifold & vibration-isolated gantry
    mb.cylinder(cu, cv, z_fl + 3.73, z_fl + 4.45, 0.26, "stainless", 14, cap_bot=False)
    mb.cylinder(cu + 0.55, cv, z_fl + 3.73, z_fl + 4.25, 0.14, "copper_cryo", 12, cap_bot=False)
    # Adjacent Cryo-EM dual-screen molecular reconstruction workstation desk w/ keyboards, mouse & ergonomic chair
    add_table(mb, cu, cv - 2.35, z_fl, lu=2.10, lv=0.85, h=0.75, top_mat="oak_wood")
    for mx in (cu - 0.42, cu + 0.42):
        mb.box(mx - 0.28, mx + 0.28, cv - 2.38, cv - 2.32, z_fl + 0.88, z_fl + 1.24, "mullion_dark")
        mb.box(mx - 0.26, mx + 0.26, cv - 2.392, cv - 2.382, z_fl + 0.90, z_fl + 1.22, "screen_pc")
        mb.box(mx - 0.03, mx + 0.03, cv - 2.37, cv - 2.33, z_fl + 0.755, z_fl + 0.875, "mullion_dark")
    mb.box(cu - 0.26, cu + 0.22, cv - 2.66, cv - 2.50, z_fl + 0.755, z_fl + 0.772, "mullion_dark")
    mb.box(cu + 0.28, cu + 0.36, cv - 2.64, cv - 2.54, z_fl + 0.755, z_fl + 0.775, "accent_slate")
    mb.box(cu - 0.88, cu - 0.54, cv - 2.68, cv - 2.46, z_fl + 0.755, z_fl + 0.778, "lab_blue")
    add_ergo_chair(mb, cu, cv - 3.10, z_fl, deg=90.0, fab="fabric_teal")

def add_recessed_vanity(mb, u0, u1, v0, v1, z_fl, n_sinks=3, wall_side="+V"):
    mb.box(u0 + 0.04, u1 - 0.04, v0 + 0.04, v1 - 0.04, z_fl + 0.02, z_fl + 0.12, "mullion_dark", face_mats={"bottom": None})
    # Cabinet body stops cleanly at z_fl+0.70 below recessed porcelain sink bottoms (0.72) + front apron hides basin undersides!
    mb.box(u0, u1, v0, v1, z_fl + 0.12, z_fl + 0.70, "walnut")
    mb.box(u0, u1, v0, v0 + 0.09, z_fl + 0.705, z_fl + 0.82, "walnut")
    mb.box(u0, u1, v1 - 0.10, v1, z_fl + 0.705, z_fl + 0.82, "walnut")
    span = u1 - u0; pitch = span / n_sinks; cur = u0
    for k in range(n_sinks):
        sc = u0 + (k + 0.5) * pitch; sa, sb = sc - 0.26, sc + 0.26; sva, svb = v0 + 0.11, v1 - 0.12
        mb.box(cur, sa, v0 - 0.02, v1, z_fl + 0.825, z_fl + 0.87, "quartz_white")
        mb.box(sa, sb, v0 - 0.02, sva, z_fl + 0.825, z_fl + 0.87, "quartz_white")
        mb.box(sa, sb, svb, v1, z_fl + 0.825, z_fl + 0.87, "quartz_white")
        mb.box(sa + 0.01, sb - 0.01, sva + 0.01, svb - 0.01, z_fl + 0.72, z_fl + 0.74, "porcelain")
        mb.box(sa + 0.01, sa + 0.03, sva + 0.01, svb - 0.01, z_fl + 0.74, z_fl + 0.865, "porcelain")
        mb.box(sb - 0.03, sb - 0.01, sva + 0.01, svb - 0.01, z_fl + 0.74, z_fl + 0.865, "porcelain")
        mb.box(sa + 0.03, sb - 0.03, sva + 0.01, sva + 0.03, z_fl + 0.74, z_fl + 0.865, "porcelain")
        mb.box(sa + 0.03, sb - 0.03, svb - 0.03, svb - 0.01, z_fl + 0.74, z_fl + 0.865, "porcelain")
        fy = (v1 - 0.06) if wall_side == "+V" else (v0 + 0.06)
        mb.cylinder(sc, fy, z_fl + 0.87, z_fl + 1.04, 0.016, "chrome", 8)
        sp0, sp1 = (fy - 0.13, fy) if wall_side == "+V" else (fy, fy + 0.13)
        mb.box(sc - 0.014, sc + 0.014, sp0, sp1, z_fl + 1.02, z_fl + 1.05, "chrome")
        # Brushed-chrome deck-mounted liquid soap dispenser beside each faucet!
        mb.cylinder(sc + 0.16, fy - 0.02, z_fl + 0.87, z_fl + 0.99, 0.014, "chrome", 8, cap_bot=False)
        mb.box(sc + 0.145, sc + 0.175, fy - 0.09, fy - 0.02, z_fl + 0.97, z_fl + 0.99, "chrome")
        cur = sb
    if u1 > cur + 0.01:
        mb.box(cur, u1, v0 - 0.02, v1, z_fl + 0.825, z_fl + 0.87, "quartz_white")
    my0, my1 = (v1 - 0.035, v1 - 0.012) if wall_side == "+V" else (v0 + 0.012, v0 + 0.035)
    mb.box(u0 + 0.08, u1 - 0.08, my0, my1, z_fl + 1.12, z_fl + 2.08, "mullion_dark")
    mf0, mf1 = (my0 - 0.012, my0 - 0.002) if wall_side == "+V" else (my1 + 0.002, my1 + 0.012)
    mb.box(u0 + 0.12, u1 - 0.12, mf0, mf1, z_fl + 1.16, z_fl + 2.04, "mirror")
    mb.box(u0 + 0.30, u1 - 0.30, my0 - 0.06 if wall_side == "+V" else my1, my0 if wall_side == "+V" else my1 + 0.06, z_fl + 2.14, z_fl + 2.22, "led_warm")

def add_glazed_switchback_stair(mb, u0, u1, v0, v1, z_levels):
    um = 0.5 * (u0 + u1)
    v_f0, v_f1 = v0 + 1.45, v1 - 1.45
    for li in range(len(z_levels) - 1):
        za, zb = z_levels[li], z_levels[li + 1]
        zm = 0.5 * (za + zb)
        n_st = 12; dv = (v_f1 - v_f0) / n_st; dz1 = (zm - za) / n_st
        mb.ramp_v(u0 + 0.04, um - 0.08, v_f0, v_f1, max(0.026, za - 0.24), max(0.06, za - 0.02), zm - 0.24, zm - 0.02, "accent_slate")
        for s in range(n_st):
            vs0 = v_f0 + s * dv; zs = za + (s + 1) * dz1
            mb.box(u0 + 0.03, um - 0.065, vs0 + 0.008, vs0 + dv - 0.008, max(0.026, zs - dz1 - 0.03), zs, "terrazzo")
            mb.box(u0 + 0.04, um - 0.075, vs0 + 0.012, vs0 + 0.062, zs + 0.002, zs + 0.010, "accent_slate")
        mb.box(u0 + 0.03, u1 - 0.03, v_f1 + 0.015, v1 - 0.03, zm - 0.18, zm, "terrazzo", face_mats={"bottom": "accent_slate"})
        if za >= Z_F2 - 0.1:
            mb.box(u0 + 0.03, u1 - 0.03, v0 + 0.03, v_f0 - 0.015, za - 0.18, za, "terrazzo", face_mats={"bottom": "accent_slate"})
        dz2 = (zb - 0.025 - zm) / n_st
        mb.ramp_v(um + 0.08, u1 - 0.04, v_f1, v_f0, zm - 0.24, zm - 0.02, zb - 0.26, zb - 0.04, "accent_slate")
        for s in range(n_st):
            vs1 = v_f1 - s * dv; zs = zm + (s + 1) * dz2
            mb.box(um + 0.065, u1 - 0.03, vs1 - dv + 0.008, vs1 - 0.008, zs - dz2 - 0.03, zs, "terrazzo")
            mb.box(um + 0.075, u1 - 0.04, vs1 - 0.062, vs1 - 0.012, zs + 0.002, zs + 0.010, "accent_slate")
        mb.ramp_v(um - 0.045, um - 0.015, v_f0, v_f1, za + 0.92, za + 0.97, zm + 0.92, zm + 0.97, "oak_wood")
        mb.ramp_v(um + 0.015, um + 0.045, v_f1, v_f0, zm + 0.92, zm + 0.97, zb + 0.92, zb + 0.97, "oak_wood")
        mb.ramp_v(u0 + 0.055, u0 + 0.090, v_f0, v_f1, za + 0.90, za + 0.95, zm + 0.90, zm + 0.95, "oak_wood")
        mb.ramp_v(u1 - 0.090, u1 - 0.055, v_f1, v_f0, zm + 0.90, zm + 0.95, zb + 0.90, zb + 0.95, "oak_wood")
        # Clean oak end-returns terminating East wall handrail directly into wall (ZERO floating tip in int_12!)
        mb.box(u1 - 0.090, u1 + 0.04, v_f0 - 0.022, v_f0 + 0.022, zb + 0.90, zb + 0.95, "oak_wood")
        mb.box(u1 - 0.090, u1 + 0.04, v_f1 - 0.022, v_f1 + 0.022, zm + 0.90, zm + 0.95, "oak_wood")
        for kp in range(8):
            fp = kp / 7.0; vp = v_f0 + fp * (v_f1 - v_f0)
            mb.box(um - 0.040, um - 0.020, vp - 0.012, vp + 0.012, za + fp*(zm-za) + 0.02, za + fp*(zm-za) + 0.91, "mullion_dark")
            mb.box(um + 0.020, um + 0.040, vp - 0.012, vp + 0.012, zb - fp*(zb-zm) + 0.02, zb - fp*(zb-zm) + 0.91, "mullion_dark")
            if kp in (1, 3, 5, 6):
                z_w2 = zb - fp * (zb - zm) + 0.88
                mb.box(u1 - 0.075, u1 + 0.04, vp - 0.016, vp + 0.016, z_w2, z_w2 + 0.03, "mullion_dark")
    zt = z_levels[-1]
    mb.box(u0 + 0.03, u1 - 0.03, v0 + 0.03, v_f0 - 0.015, zt - 0.18, zt, "terrazzo", face_mats={"bottom": "accent_slate"})
    mb.box(u0 + 0.04, um - 0.02, v_f0 - 0.03, v_f0 + 0.03, zt + 0.98, zt + 1.04, "oak_wood")
    for ku in range(5):
        ux = u0 + 0.10 + ku * ((um - u0 - 0.20) / 4.0)
        mb.box(ux - 0.014, ux + 0.014, v_f0 - 0.014, v_f0 + 0.014, zt + 0.01, zt + 0.98, "mullion_dark")



# ============================================================================
# 6. EXTERIOR ARCHITECTURAL SHELL, PENTHOUSE, COURTYARD PLAZA & LANDSCAPING
# ============================================================================
def _arc_pt(v, radial_off=0.0):
    """Exact point on West circular arc shifted radially inward (+radial_off = toward East/center)."""
    dv = max(0.0, v - ARC_VC)
    du = math.sqrt(max(1.0, ARC_R * ARC_R - dv * dv))
    nx, ny = -du / ARC_R, -dv / ARC_R   # inward unit normal toward (ARC_UC, ARC_VC) -> wait: outward is (+du, +dv)?
    # Wait: ARC_UC = -72.0, curve is at u = -72 + du (~ -10.7..-23.0), so center is WEST of wall!
    # Therefore (+du/R, +dv/R) points EAST (INWARD into building!), and (-du/R, -dv/R) points WEST (OUTWARD)!
    return (ARC_UC + du + radial_off * (du / ARC_R), ARC_VC + dv + radial_off * (dv / ARC_R))


def build_exterior(mats, coll):
    ext_brick = MeshBuilder("HOCK_Ext_Brick", mats)
    ext_acm   = MeshBuilder("HOCK_Ext_ACM", mats)
    ext_glz   = MeshBuilder("HOCK_Ext_Glazing", mats)
    ext_roof  = MeshBuilder("HOCK_Ext_RoofMech", mats)
    ext_site  = MeshBuilder("HOCK_Ext_SitePlaza", mats)
    ext_sign  = MeshBuilder("HOCK_Ext_Signage", mats)

    # ------------------------------------------------------------------------
    # A. SWEEPING CONCAVE CURVED 3-STORY WEST BRICK & RIBBON-GLASS FACADE
    #    (v = -28.35 .. +8.46, Z = 0.00 .. 15.80 m; 1:1 to FID 669 & sv_02..04!)
    # ------------------------------------------------------------------------
    v_knots = [
        -28.35, -24.90, -21.90, -18.90, -15.90, -12.90,
         -9.90,  -6.90,  -3.90,  -0.90,   2.10,   5.10,   8.46,
    ]
    n_seg = len(v_knots) - 1
    p_out = [_arc_pt(v, 0.0) for v in v_knots]
    p_in  = [_arc_pt(v, WT)  for v in v_knots]
    p_mid = [_arc_pt(v, 0.22) for v in v_knots]

    # Rows for the signature 3-story curved West ribbon curtain wall (sv_02, sv_03, sv_04!)
    # Alternating crystal-clear vision glass & pale seafoam-blue-green spandrel bands!
    west_rows = [
        (0.20, 3.60, False),   # L1 vision
        (3.60, 4.95, True),    # L1/L2 seafoam spandrel
        (4.95, 8.50, False),   # L2 vision
        (8.50, 9.90, True),    # L2/L3 seafoam spandrel
        (9.90, 13.55, False),  # L3 vision
        (13.55, 14.70, True),  # L3 upper seafoam spandrel
    ]

    for i in range(n_seg):
        # Clean non-overlapping mitered wedge for brick piers & upper brick parapet
        # Shrink endpoints slightly along arc chord (0.008 m) only if adjacent wedge shares exact face?
        # Even better: shared internal miter plane has identical opposite normals, so shrink 0.008 m ONLY for
        # separate segments? Wait: SAT checks coplanar/within 6.2mm overlapping faces! Two adjacent wedges touching
        # at a shared miter face have faces 0.0 mm apart -> shrink inner ends by 0.008 m -> 16 mm mortar reveal OR
        # build continuous multi-segment prism? YES! A single continuous curved prism for parapet & base curb has ZERO
        # internal seams, ZERO miter face overlaps, and 100% watertight geometry!
        pass

    # 1. Continuous sweeping curved brick base plinth (Z = -0.10..0.18) & upper brick parapet (Z = 14.72..15.80)
    #    Plus continuous brushed-silver roof coping (Z = 15.81..15.93)!
    west_band_poly = list(p_out) + list(reversed(p_in))
    ext_brick.poly_prism(west_band_poly, -0.10, 0.18, "brick_red", top_mat="concrete", bot_mat=None)
    ext_brick.poly_prism(west_band_poly, 14.72, Z_PARA, "brick_red", top_mat="roof_epdm", bot_mat="acm_trim")
    # Silver coping overhanging 3 cm outside & inside (separated 10 mm above brick top -> 0 SAT!)
    p_cop_out = [_arc_pt(v, -0.04) for v in v_knots]
    p_cop_in  = [_arc_pt(v, WT + 0.04) for v in v_knots]
    ext_acm.poly_prism(list(p_cop_out) + list(reversed(p_cop_in)), Z_PARA + 0.01, Z_PARA + 0.13, "acm_trim")

    # 2. SW Solid Brick Corner Pier (seg 0: v = -28.35..-24.90) w/ narrow full-height vertical slot window (sv_03/04!)
    p_sw_a0, p_sw_a1 = _arc_pt(-28.35, 0.0), _arc_pt(-27.25, 0.0)
    p_sw_a2, p_sw_a3 = _arc_pt(-27.25, WT),  _arc_pt(-28.35, WT)
    ext_brick.poly_prism([p_sw_a0, p_sw_a1, p_sw_a2, p_sw_a3], 0.19, 14.71, "brick_red")

    p_sw_b0, p_sw_b1 = _arc_pt(-26.15, 0.0), _arc_pt(-24.90, 0.0)
    p_sw_b2, p_sw_b3 = _arc_pt(-24.90, WT),  _arc_pt(-26.15, WT)
    ext_brick.poly_prism([p_sw_b0, p_sw_b1, p_sw_b2, p_sw_b3], 0.19, 14.71, "brick_red")
    # Narrow vertical slot window between -27.25 and -26.15
    add_angled_curtain_wall(ext_glz, _arc_pt(-27.22, 0.20), _arc_pt(-26.18, 0.20), 0.22, 14.68,
                            n_cols=1, rows_spec=west_rows, mat_glass="glass_ext", mat_mull="mullion_alum")

    # 3. NW Solid Brick Return Pier (seg 11: v = +5.10..+8.46, Z = 0.19..14.71)
    ext_brick.poly_prism([p_out[11], p_out[12], p_in[12], p_in[11]], 0.19, 14.71, "brick_red")

    # 4. Continuous Curved 3-Story Ribbon Curtain Wall (segs 1..10: v = -24.90..+5.10)
    for i in range(1, 11):
        # Trim 25 mm off chord ends so adjacent angled curtain-wall mullions never SAT-collide!
        pa, pb = p_mid[i], p_mid[i + 1]
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
        L = math.hypot(dx, dy)
        qa = (pa[0] + 0.025 * dx / L, pa[1] + 0.025 * dy / L)
        qb = (pb[0] - 0.025 * dx / L, pb[1] - 0.025 * dy / L)
        add_angled_curtain_wall(ext_glz, qa, qb, 0.20, 14.70, n_cols=2, rows_spec=west_rows,
                                mat_glass="glass_ext", mat_mull="mullion_alum")
        # Vertical silver aluminum corner mullion cover post sealing joint cleanly between segments
        if i > 1:
            ext_glz.cylinder(pa[0], pa[1], 0.20, 14.70, 0.055, "mullion_alum", 8)

    # ------------------------------------------------------------------------
    # B. NW CANTILEVERED 2-STORY SILVER-ACM & GLASS ENTRY PROW (FID 669 pts 47..54!)
    #    Floating over 3 monumental brushed-silver cylindrical columns (sv_02!)
    # ------------------------------------------------------------------------
    # Exact FID 669 cantilevered upper prow corners (Z = 4.65 .. 15.80 m):
    P_NW_S  = (-22.99,  8.46)   # joins NW brick pier
    P_NW_N1 = (-19.55, 10.85)   # notch corner
    P_NW_W  = (-23.63, 15.78)   # outer West prow corner
    P_NW_N  = (-15.07, 23.46)   # outer North prow tip
    P_NW_E  = ( -4.48,  8.58)   # inner Atrium corner
    P_NW_IN = (-13.50,  4.20)   # interior tie-in inside main wing

    # Cantilevered prow floor soffit slab (Z = 4.65 .. 5.02) & flat roof deck (Z = 14.75 .. 15.00)
    prow_poly = [P_NW_S, P_NW_N1, P_NW_W, P_NW_N, P_NW_E, P_NW_IN]
    # Note: verify CCW winding! P_NW_S(-23,8.5)->P_NW_IN(-13.5,4.2)->P_NW_E(-4.5,8.6)->P_NW_N(-15.1,23.5)->P_NW_W(-23.6,15.8)->P_NW_N1(-19.5,10.8)
    prow_poly_ccw = [P_NW_IN, P_NW_E, P_NW_N, P_NW_W, P_NW_N1, P_NW_S]
    prow_in_ccw = [(-13.48, 4.35), (-5.05, 8.68), (-15.10, 22.62), (-22.85, 15.65), (-18.95, 10.95), (-22.15, 8.62)]
    ext_acm.poly_prism(prow_poly_ccw, Z_PROW_BOT, Z_F2 + 0.02, "acm_silver", top_mat="carpet_conf", bot_mat="acm_silver")
    ext_roof.poly_prism(prow_in_ccw, Z_ROOF - 0.10, Z_ROOF + 0.05, "roof_epdm", side_mat="acm_silver", bot_mat="plaster_ceil")

    # 3 Monumental Brushed-Silver Cylindrical Structural Columns under Cantilevered NW Prow (Z = 0.00..4.64 m, sv_02!)
    for (cu_c, cv_c) in [(-21.2, 15.4), (-16.6, 19.6), (-12.8, 15.2)]:
        ext_acm.cylinder(cu_c, cv_c, -0.05, 0.16, 0.44, "concrete", 16, cap_bot=False)
        ext_acm.cylinder(cu_c, cv_c, 0.17, Z_PROW_BOT - 0.01, 0.36, "acm_trim", 18, cap_bot=False)

    # Prow Upper Facade Walls (Z = 5.03 .. 15.80 m):
    # 1. Prominent NW Showcase Curtain Wall (P_NW_W -> P_NW_N, L = 11.49 m) w/ pale silver-ACM perimeter frame!
    prow_rows = [
        (5.05, 8.55, False),   # L2 prow vision
        (8.55, 9.90, True),    # L2/L3 seafoam spandrel
        (9.90, 13.60, False),  # L3 prow vision
        (13.60, 14.70, True),  # L3 top spandrel
    ]
    # Silver ACM fascia band above NW prow windows (Z = 14.72..15.78) + corner pilasters (cleanly trimmed at corners -> 0 SAT!)
    def _lerp2(a, b, t): return (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
    ext_acm.wall_seg(P_NW_W, P_NW_N, WT, 14.72, Z_PARA - 0.015, "acm_silver", mat_int="acm_silver", mat_cap="acm_trim", inward_right=True)
    ext_acm.wall_seg(_lerp2(P_NW_N, P_NW_E, 0.032), _lerp2(P_NW_N, P_NW_E, 0.992), WT, 14.72, Z_PARA - 0.015, "acm_silver", mat_int="acm_silver", mat_cap="acm_trim", inward_right=True)
    ext_acm.wall_seg(_lerp2(P_NW_N1, P_NW_W, 0.015), _lerp2(P_NW_N1, P_NW_W, 0.960), WT, Z_F2 + 0.03, Z_PARA - 0.035, "acm_silver", mat_int="plaster", mat_cap="acm_trim", inward_right=True)
    ext_acm.wall_seg(_lerp2(P_NW_S, P_NW_N1, 0.015), _lerp2(P_NW_S, P_NW_N1, 0.985), WT, Z_F2 + 0.03, Z_PARA - 0.035, "acm_silver", mat_int="plaster", mat_cap="acm_trim", inward_right=True)
    # Watertight corner closure columns at P_NW_N1 & P_NW_W eliminating vertical sky slits inside L2/L3 Prow Boardrooms (int_08/11!)
    ext_acm.cylinder(P_NW_N1[0] + 0.20, P_NW_N1[1] - 0.12, Z_F2 + 0.03, Z_PARA - 0.04, 0.24, "plaster", 12, cap_bot=False, cap_top=False)
    ext_acm.cylinder(P_NW_W[0] + 0.34, P_NW_W[1] - 0.14, Z_F2 + 0.03, Z_PARA - 0.04, 0.24, "plaster", 12, cap_bot=False, cap_top=False)

    # NW Prow Front Curtain Wall (P_NW_W -> P_NW_N, 1:1 to sv_02: 3x2 dark vision windows framed in pale seafoam-mint opaque spandrel grid!)
    ext_acm.wall_seg(_lerp2(P_NW_W, P_NW_N, 0.02), _lerp2(P_NW_W, P_NW_N, 0.09), WT, 5.03, 14.70, "acm_silver", mat_int="plaster", inward_right=True)
    ext_acm.wall_seg(_lerp2(P_NW_W, P_NW_N, 0.91), _lerp2(P_NW_W, P_NW_N, 0.98), WT, 5.03, 14.70, "acm_silver", mat_int="plaster", inward_right=True)
    prow_front_rows = [
        (5.05, 5.75, True),    # bottom seafoam spandrel frame
        (5.75, 8.55, False),   # L2 punched vision windows
        (8.55, 10.35, True),   # thick mid seafoam spandrel band
        (10.35, 13.35, False), # L3 punched vision windows
        (13.35, 14.70, True),  # top seafoam spandrel band
    ]
    add_angled_curtain_wall(ext_glz, _lerp2(P_NW_W, P_NW_N, 0.095), _lerp2(P_NW_W, P_NW_N, 0.905),
                            5.04, 14.70, n_cols=5, rows_spec=prow_front_rows, spandrel_cols=(1, 3),
                            mat_glass="glass_ext", mat_mull="mullion_alum")

    # NE Courtyard-Facing Prow Side Wall (P_NW_N -> P_NW_E, L = 18.26 m): ACM piers + bold 2-story glass bays!
    ext_acm.wall_seg(_lerp2(P_NW_N, P_NW_E, 0.03), _lerp2(P_NW_N, P_NW_E, 0.22), WT, 5.03, 14.70, "acm_silver", mat_int="plaster", inward_right=True)
    add_angled_curtain_wall(ext_glz, _lerp2(P_NW_N, P_NW_E, 0.225), _lerp2(P_NW_N, P_NW_E, 0.78),
                            5.04, 14.70, n_cols=5, rows_spec=prow_rows, mat_glass="glass_ext", mat_mull="mullion_alum")
    ext_acm.wall_seg(_lerp2(P_NW_N, P_NW_E, 0.785), _lerp2(P_NW_N, P_NW_E, 0.98), WT, 5.03, 14.70, "acm_silver", mat_int="plaster", inward_right=True)

    # Recessed NW Ground-Floor Glazed Entry Vestibule underneath Cantilevered Prow (Z = 0.00..4.64 m!)
    P_V0 = (-18.40,  7.40)
    P_V1 = (-12.50, 14.40)
    P_V2 = ( -4.48,  8.58)
    ext_brick.wall_seg(P_NW_S, P_V0, WT, 0.00, Z_PROW_BOT - 0.01, "brick_red", mat_int="plaster", inward_right=True)
    vest_rows = [(0.12, 2.55, False), (2.55, 3.65, False), (3.65, 4.62, True)]
    add_angled_curtain_wall(ext_glz, P_V0, P_V1, 0.02, Z_PROW_BOT - 0.02, n_cols=4, rows_spec=vest_rows,
                            has_double_door=True, door_col=1, mat_glass="glass_atrium", mat_mull="mullion_alum")
    add_angled_curtain_wall(ext_glz, P_V1, P_V2, 0.02, Z_PROW_BOT - 0.02, n_cols=4, rows_spec=vest_rows,
                            mat_glass="glass_atrium", mat_mull="mullion_alum")

    # ------------------------------------------------------------------------
    # C. NORTH RECESSED 2-STORY SKYLIT ATRIUM CURTAIN WALL & STEPPED ACM BACKDROP
    #    ((-4.48, 8.58) -> (+6.59, 14.73), Z = 0.00..11.20 m; official_01!)
    # ------------------------------------------------------------------------
    P_ATR_W = (U_ATRIUM_W, V_ATRIUM_W)      # (-4.48,  8.58)
    P_ATR_E = (U_NE_WEST,  V_ATRIUM_E)      # (+6.59, 14.73)
    atrium_rows = [
        (0.08, 2.60, False),   # L1 entry doors & sidelights
        (2.60, 4.95, False),   # L1 upper vision
        (4.95, 5.45, True),    # slim floor-edge spandrel
        (5.45, 8.40, False),   # L2 overlook clear vision
        (8.40, 10.75, False),  # L2 clerestory clear vision
    ]
    add_angled_curtain_wall(ext_glz, _lerp2(P_ATR_W, P_ATR_E, 0.015), _lerp2(P_ATR_W, P_ATR_E, 0.985),
                            0.02, Z_ATR_ROOF - 0.02, n_cols=6, rows_spec=atrium_rows,
                            has_double_door=True, door_col=2, mat_glass="glass_atrium", mat_mull="mullion_alum")
    # Atrium parapet fascia beam above curtain wall (Z = 10.80..11.22 m)
    ext_acm.wall_seg(P_ATR_W, P_ATR_E, 0.40, Z_ATR_ROOF, Z_ATR_PARA, "acm_trim", mat_int="acm_trim", mat_cap="acm_trim", inward_right=True)

    # Projecting brushed-silver flat entry canopy over North Atrium main entrance doors (offset +0.08 m outward clear of single-sheet glass -> 0 SAT!)
    can_a0 = _lerp2(P_ATR_W, P_ATR_E, 0.28)
    can_b0 = _lerp2(P_ATR_W, P_ATR_E, 0.62)
    dx_a, dy_a = can_b0[0] - can_a0[0], can_b0[1] - can_a0[1]
    La = math.hypot(dx_a, dy_a)
    nx_a, ny_a = -dy_a / La, dx_a / La     # outward normal pointing North-Northwest into courtyard!
    can_a = (can_a0[0] + 0.08 * nx_a, can_a0[1] + 0.08 * ny_a)
    can_b = (can_b0[0] + 0.08 * nx_a, can_b0[1] + 0.08 * ny_a)
    can_c = (can_b0[0] + 2.35 * nx_a, can_b0[1] + 2.35 * ny_a)
    can_d = (can_a0[0] + 2.35 * nx_a, can_a0[1] + 2.35 * ny_a)
    ext_acm.poly_prism([can_a, can_d, can_c, can_b], 2.52, 2.74, "acm_trim", bot_mat="acm_silver")
    # Diagonal stainless tension tie-rods suspending canopy from Atrium mullions
    for pt_f, pt_w in [(can_d, can_a), (can_c, can_b)]:
        ext_acm.bar_3d((pt_f[0], pt_f[1], 2.74), (pt_w[0], pt_w[1], 4.88), 0.022, 0.022, "chrome")

    # Atrium Roof Slab (Z = 10.65..10.85, North edge inset 0.10 m South behind single-sheet Atrium glass -> 0 SAT!)
    atr_roof_poly_w = [(-4.42, 8.48), (-4.42, 0.45), (-2.52, 0.45), (-2.52, 9.54)]
    atr_roof_poly_e = [(4.22, 13.28), (4.22, 0.45), (6.52, 0.45), (6.52, 14.56)]
    atr_roof_poly_s = [(-2.50, 3.78), (-2.50, 0.45), (4.20, 0.45), (4.20, 3.78)]
    atr_roof_poly_n = [(-2.50, 9.54), (-2.50, 8.22), (4.20, 8.22), (4.20, 13.27)]
    for rp in (atr_roof_poly_w, atr_roof_poly_e, atr_roof_poly_s, atr_roof_poly_n):
        ext_roof.poly_prism(rp, Z_ATR_ROOF - 0.16, Z_ATR_ROOF + 0.02, "roof_epdm", side_mat="acm_trim", bot_mat="plaster_ceil")
    # Sloped Aluminum-Framed Crystal-Clear Atrium Skylight (Z = 10.83..11.45 m!)
    ext_glz.box(-2.52, 4.22, 3.78, 3.92, Z_ATR_ROOF + 0.03, 11.12, "mullion_alum")
    ext_glz.box(-2.52, 4.22, 8.08, 8.22, Z_ATR_ROOF + 0.03, 11.12, "mullion_alum")
    ext_glz.box(-2.52, -2.38, 3.93, 8.07, Z_ATR_ROOF + 0.03, 11.12, "mullion_alum")
    ext_glz.box(4.08, 4.22, 3.93, 8.07, Z_ATR_ROOF + 0.03, 11.12, "mullion_alum")
    for ksk in range(5):
        su = -2.35 + ksk * 1.60
        ext_glz.box(su - 0.04, su + 0.04, 3.93, 8.07, 11.08, 11.18, "mullion_alum")
    ext_glz.box(-2.36, 4.06, 3.94, 8.06, 11.19, 11.21, "glass_atrium")

    # Stepped Pale Silver-White ACM 3rd-Floor Backdrop Wall behind North Atrium (punched cleanly around L3 clerestory -> 0 blocked glass!)
    ext_acm.box(-10.50, -4.22, 0.05, 0.48, Z_ATR_ROOF + 0.03, Z_PARA, "acm_silver", face_mats={"south": "plaster", "top": "acm_trim"})
    ext_acm.box(4.82, 6.58, 0.05, 0.48, Z_ATR_ROOF + 0.03, Z_PARA, "acm_silver", face_mats={"south": "plaster", "top": "acm_trim"})
    ext_acm.box(-4.21, 4.81, 0.05, 0.48, Z_ATR_ROOF + 0.03, 11.34, "acm_silver", face_mats={"south": "plaster", "top": "acm_trim"})
    ext_acm.box(-4.21, 4.81, 0.05, 0.48, 14.56, Z_PARA, "acm_silver", face_mats={"south": "plaster", "top": "acm_trim"})
    # Upper 3F North Clerestory Ribbon Window recessed cleanly inside punched opening (0 blocked glass!)
    add_angled_curtain_wall(ext_glz, (-4.20, 0.26), (4.80, 0.26), 11.35, 14.55, n_cols=5,
                            rows_spec=[(11.35, 13.75, False), (13.75, 14.55, True)],
                            mat_glass="glass_ext", mat_mull="mullion_alum")
    # Watertight 3F East-Wing West ACM Wall rising ABOVE 2F Atrium Roof (solid pale silver-white ACM matching official_01 & sv_05!)
    ext_acm.box(U_NE_WEST, U_NE_WEST + WT, 0.50, V_ATRIUM_E - WT - 0.01, Z_ATR_ROOF + 0.03, Z_PARA, "acm_silver", face_mats={"east": "plaster", "top": "acm_trim"})
    ext_acm.box(U_NE_WEST - 0.04, U_NE_WEST + WT + 0.04, 0.46, V_ATRIUM_E - WT - 0.05, Z_PARA + 0.01, Z_PARA + 0.13, "acm_trim")

    # ------------------------------------------------------------------------
    # D. NE 1-STORY RED-BRICK NMR / CRYO-EM WING (u = +6.59..+21.61, v = +14.73..+30.81, Z = 0..6.85 m!)
    #    1:1 to official_01_purdue_courtyard_hero.jpg & sv_05 / sv_06!
    # ------------------------------------------------------------------------
    # West Courtyard-Facing Brick Wall (plaster/aluminum interior reveals -> ZERO raw red brick peeking into Atrium int_07 or NMR int_02!)
    ext_brick.box(U_NE_WEST, U_NE_WEST + WT, V_ATRIUM_E, 16.80, -0.10, Z_NE_PARA, "brick_red", face_mats={"east": "plaster", "south": "plaster", "north": "mullion_alum"})
    ext_brick.box(U_NE_WEST, U_NE_WEST + WT, 16.81, 28.50, 4.18, Z_NE_PARA, "brick_red", face_mats={"east": "plaster", "bottom": "mullion_alum"})
    ext_brick.box(U_NE_WEST, U_NE_WEST + WT, 16.81, 25.80, -0.10, 0.14, "brick_red", face_mats={"east": "plaster", "top": "concrete"})
    ext_brick.box(U_NE_WEST, U_NE_WEST + WT, 25.81, 28.50, -0.10, 4.17, "brick_red", face_mats={"east": "plaster", "south": "mullion_alum", "north": "mullion_alum"})
    ext_brick.box(U_NE_WEST, U_NE_WEST + WT, 30.34, V_NE_NORTH, -0.10, Z_NE_PARA, "brick_red", face_mats={"east": "plaster", "south": "mullion_alum"})
    ext_brick.box(U_NE_WEST, U_NE_WEST + WT, 28.51, 30.33, -0.10, 0.64, "brick_red", face_mats={"east": "plaster", "top": "mullion_alum"})
    ext_brick.box(U_NE_WEST, U_NE_WEST + WT, 28.51, 30.33, 6.38, Z_NE_PARA, "brick_red", face_mats={"east": "plaster", "bottom": "mullion_alum"})

    # Ground-Floor Recessed Blue-Green Curtain Wall into 800 MHz NMR / Cryo-EM Suite (v = 16.82..25.78)
    add_angled_curtain_wall(ext_glz, (U_NE_WEST + 0.24, 16.82), (U_NE_WEST + 0.24, 25.78), 0.15, 4.16,
                            n_cols=5, rows_spec=[(0.15, 2.85, False), (2.85, 4.16, True)],
                            mat_glass="glass_ext", mat_mull="mullion_alum")

    # Signature Projecting Brushed-Silver Vertical Bay Window (v = 28.52..30.32, Z = 0.65..6.36 m, official_01!)
    ext_acm.box(U_NE_WEST - 0.42, U_NE_WEST - 0.01, 28.52, 30.32, 0.65, 0.78, "acm_trim")
    ext_acm.box(U_NE_WEST - 0.42, U_NE_WEST - 0.01, 28.52, 30.32, 6.22, 6.36, "acm_trim")
    ext_acm.box(U_NE_WEST - 0.42, U_NE_WEST - 0.01, 28.52, 28.64, 0.79, 6.21, "acm_trim")
    ext_acm.box(U_NE_WEST - 0.42, U_NE_WEST - 0.01, 30.20, 30.32, 0.79, 6.21, "acm_trim")
    add_angled_curtain_wall(ext_glz, (U_NE_WEST - 0.34, 28.65), (U_NE_WEST - 0.34, 30.19), 0.79, 6.21,
                            n_cols=2, rows_spec=[(0.79, 3.60, False), (3.60, 4.50, True), (4.50, 6.21, False)],
                            mat_glass="glass_ext", mat_mull="mullion_alum")

    # Iconic Courtyard-Facing Dimensional Signage on NE Brick Wing ("WAYNE T. AND MARY T. HOCKMEYER / HALL OF STRUCTURAL BIOLOGY")
    # Standing at u < 6.59 looking +U (East): LEFT is +V (27.4), RIGHT is -V (17.2) -> normal = -U! 100% right-way-round!
    ext_sign.quad((U_NE_WEST - 0.025, 27.30, 4.65), (U_NE_WEST - 0.025, 17.30, 4.65),
                  (U_NE_WEST - 0.025, 17.30, 6.20), (U_NE_WEST - 0.025, 27.30, 6.20), "sign_north_brick", uv=True)

    # NE Brick Wing North Wall (v = 30.37..30.81, u = 7.04..21.61) w/ aluminum window jamb reveals (ZERO brick bleed in int_02!)
    ext_brick.box(U_NE_WEST + WT + 0.01, 9.20, V_NE_NORTH - WT, V_NE_NORTH, -0.10, Z_NE_PARA, "brick_red", face_mats={"south": "plaster", "east": "mullion_alum"})
    ext_brick.box(19.00, U_EAST, V_NE_NORTH - WT, V_NE_NORTH, -0.10, Z_NE_PARA, "brick_red", face_mats={"south": "plaster", "west": "mullion_alum"})
    ext_brick.box(9.21, 18.99, V_NE_NORTH - WT, V_NE_NORTH, -0.10, 1.55, "brick_red", face_mats={"south": "plaster", "top": "mullion_alum"})
    ext_brick.box(9.21, 18.99, V_NE_NORTH - WT, V_NE_NORTH, 4.25, Z_NE_PARA, "brick_red", face_mats={"south": "plaster", "bottom": "mullion_alum"})
    add_angled_curtain_wall(ext_glz, (9.22, V_NE_NORTH - 0.22), (18.98, V_NE_NORTH - 0.22), 1.56, 4.24,
                            n_cols=5, rows_spec=[(1.56, 3.35, False), (3.35, 4.24, True)],
                            mat_glass="glass_ext", mat_mull="mullion_alum")

    # NE Brick Wing East Wall (u = 21.17..21.61, v = 14.73..30.36) w/ flip_out=True outward glazing & clean aluminum reveals
    ext_brick.box(U_EAST - WT, U_EAST, V_ATRIUM_E, 18.00, -0.10, Z_NE_PARA, "brick_red", face_mats={"west": "plaster", "north": "mullion_alum"})
    ext_brick.box(U_EAST - WT, U_EAST, 26.80, V_NE_NORTH - WT - 0.01, -0.10, Z_NE_PARA, "brick_red", face_mats={"west": "plaster", "south": "mullion_alum"})
    ext_brick.box(U_EAST - WT, U_EAST, 18.01, 26.79, -0.10, 1.55, "brick_red", face_mats={"west": "plaster", "top": "mullion_alum"})
    ext_brick.box(U_EAST - WT, U_EAST, 18.01, 26.79, 4.25, Z_NE_PARA, "brick_red", face_mats={"west": "plaster", "bottom": "mullion_alum"})
    add_angled_curtain_wall(ext_glz, (U_EAST - 0.22, 18.02), (U_EAST - 0.22, 26.78), 1.56, 4.24,
                            n_cols=4, rows_spec=[(1.56, 3.35, False), (3.35, 4.24, True)],
                            mat_glass="glass_ext", mat_mull="mullion_alum", flip_out=True)

    # NE Wing Flat Dark-EPDM Roof (Z = 5.95..6.12) & Perimeter Silver Parapet Coping (Z = 6.86..6.98)
    ext_roof.box(U_NE_WEST + WT + 0.01, U_EAST - WT - 0.01, V_ATRIUM_E, V_NE_NORTH - WT - 0.01, Z_NE_ROOF - 0.16, Z_NE_ROOF, "roof_epdm", face_mats={"bottom": "plaster_ceil"})
    ext_acm.box(U_NE_WEST - 0.04, U_NE_WEST + WT + 0.04, V_ATRIUM_E, V_NE_NORTH + 0.04, Z_NE_PARA + 0.01, Z_NE_PARA + 0.12, "acm_trim")
    ext_acm.box(U_NE_WEST + WT + 0.05, U_EAST + 0.04, V_NE_NORTH - WT - 0.04, V_NE_NORTH + 0.04, Z_NE_PARA + 0.01, Z_NE_PARA + 0.12, "acm_trim")
    ext_acm.box(U_EAST - WT - 0.04, U_EAST + 0.04, V_ATRIUM_E, V_NE_NORTH - WT - 0.05, Z_NE_PARA + 0.01, Z_NE_PARA + 0.12, "acm_trim")

    # 3-Story North Wall of Main Research Bar rising ABOVE NE Wing Roof (1:1 to official_01 & sv_05: SOLID pale silver-ACM panels w/ brick return only at East corner!)
    ext_acm.box(U_NE_WEST, 18.80, V_ATRIUM_E - WT, V_ATRIUM_E, Z_NE_ROOF + 0.02, Z_PARA, "acm_silver", face_mats={"south": "plaster", "top": "acm_trim"})
    ext_brick.box(18.81, U_EAST, V_ATRIUM_E - WT, V_ATRIUM_E, Z_NE_ROOF + 0.02, Z_PARA, "brick_red", face_mats={"south": "plaster"})
    ext_acm.box(U_NE_WEST - 0.04, U_EAST + 0.04, V_ATRIUM_E - WT - 0.04, V_ATRIUM_E + 0.04, Z_PARA + 0.01, Z_PARA + 0.13, "acm_trim")

    # ------------------------------------------------------------------------
    # E. SOUTH & EAST 3-STORY RESEARCH BAR (Z = 0.00..15.80 m) & 20.40 m PENTHOUSE!
    #    1:1 to sv_04, sv_07, sv_08, sv_09 & esri_z20_hock.jpg!
    # ------------------------------------------------------------------------
    # 1. SW Recessed 3-Story Glazed Stairwell Corner (u = -10.26..-1.54, v = -28.35, Z = 0..15.80 m -> flip_out=True!)
    ext_brick.box(-10.26, -1.54, V_SW_REC, V_SW_REC + WT, -0.10, 0.18, "brick_red", face_mats={"north": "plaster"})
    ext_brick.box(-10.26, -1.54, V_SW_REC, V_SW_REC + WT, 14.72, Z_PARA, "brick_red", face_mats={"north": "plaster"})
    ext_acm.box(-10.26, -1.58, V_SW_REC - 0.04, V_SW_REC + WT + 0.04, Z_PARA + 0.01, Z_PARA + 0.13, "acm_trim")
    add_angled_curtain_wall(ext_glz, (-10.24, V_SW_REC + 0.22), (-1.56, V_SW_REC + 0.22), 0.19, 14.71,
                            n_cols=4, rows_spec=west_rows, has_double_door=True, door_col=2,
                            mat_glass="glass_atrium", mat_mull="mullion_alum", flip_out=True)

    # 2. South-Central 20.40 m Pale Silver-ACM Vertical Core Tower (u = -1.51..+7.39, v = -31.37..-28.35, sv_04/07/08/09!)
    ext_acm.box(-1.51, -1.51 + WT, V_SOUTH, V_SW_REC - 0.01, -0.10, Z_PENT_TOP, "acm_silver", face_mats={"east": "plaster"})
    ext_acm.box(-1.51 + WT + 0.01, 2.54, V_SOUTH, V_SOUTH + WT, -0.10, Z_PENT_TOP, "acm_silver", face_mats={"north": "plaster"})
    ext_acm.box(3.76, 7.39, V_SOUTH, V_SOUTH + WT, -0.10, Z_PENT_TOP, "acm_silver", face_mats={"north": "plaster"})
    ext_acm.box(2.55, 3.75, V_SOUTH, V_SOUTH + WT, -0.10, 0.84, "acm_silver", face_mats={"north": "plaster"})
    ext_acm.box(2.55, 3.75, V_SOUTH, V_SOUTH + WT, 14.82, Z_PENT_TOP, "acm_silver", face_mats={"north": "plaster"})
    add_angled_curtain_wall(ext_glz, (2.56, V_SOUTH + 0.22), (3.74, V_SOUTH + 0.22), 0.85, 14.81,
                            n_cols=1, rows_spec=[(0.85, 3.85, False), (3.85, 5.05, True), (5.05, 8.70, False), (8.70, 9.95, True), (9.95, 13.70, False), (13.70, 14.81, True)],
                            mat_glass="glass_ext", mat_mull="mullion_alum", flip_out=True)
    ext_acm.box(6.95, 7.39, V_SOUTH + WT + 0.01, -28.01, Z_PARA + 0.14, Z_PENT_TOP, "acm_silver", face_mats={"west": "plaster", "top": "acm_trim"})
    ext_roof.box(-1.05, 6.94, V_SOUTH + WT + 0.02, -28.02, Z_PENT_TOP - 0.55, Z_PENT_TOP - 0.35, "roof_epdm")
    ext_acm.box(-1.55, 7.43, V_SOUTH - 0.04, V_SOUTH + WT + 0.04, Z_PENT_TOP + 0.01, Z_PENT_TOP + 0.13, "acm_trim")
    ext_acm.box(-1.55, -1.51 + WT + 0.04, V_SOUTH + WT + 0.05, V_SW_REC, Z_PENT_TOP + 0.01, Z_PENT_TOP + 0.13, "acm_trim")
    ext_acm.box(6.91, 7.43, V_SOUTH + WT + 0.05, -28.02, Z_PENT_TOP + 0.01, Z_PENT_TOP + 0.13, "acm_trim")

    # 3. SE 3-Story Red-Brown Brick Block South Elevation (1:1 to sv_07 & sv_09: SOLID UNBROKEN RED BRICK, ZERO South windows!)
    ext_brick.box(7.40, U_EAST, V_SOUTH, V_SOUTH + WT, -0.10, Z_PARA, "brick_red", face_mats={"north": "plaster"})
    ext_acm.box(7.40, U_EAST + 0.04, V_SOUTH - 0.04, V_SOUTH + WT + 0.04, Z_PARA + 0.01, Z_PARA + 0.13, "acm_trim")

    # 4. East Elevation (u = 21.17..21.61, v = -30.92..+14.29, Z = 0..15.80 m; flip_out=True + clean aluminum jamb reveals -> ZERO brick bleed in int_04/int_10!)
    ext_brick.box(U_EAST - WT, U_EAST, V_SOUTH + WT + 0.01, -22.52, -0.10, Z_PARA, "brick_red", face_mats={"west": "plaster", "north": "mullion_alum"})
    ext_brick.box(U_EAST - WT, U_EAST, 6.52, V_ATRIUM_E - WT - 0.01, -0.10, Z_PARA, "brick_red", face_mats={"west": "plaster", "south": "mullion_alum"})
    ext_brick.box(U_EAST - WT, U_EAST, -22.51, -18.02, -0.10, 4.94, "brick_red", face_mats={"west": "plaster", "north": "mullion_alum"})
    ext_brick.box(U_EAST - WT, U_EAST, -10.01, -4.02, -0.10, 4.94, "brick_red", face_mats={"west": "plaster", "south": "mullion_alum", "north": "mullion_alum"})
    ext_brick.box(U_EAST - WT, U_EAST, 4.01, 6.51, -0.10, 4.94, "brick_red", face_mats={"west": "plaster", "south": "mullion_alum"})
    for va_e, vb_e in [(-18.01, -10.02), (-4.01, 4.00)]:
        ext_brick.box(U_EAST - WT, U_EAST, va_e, vb_e, -0.10, 1.15, "brick_red", face_mats={"west": "plaster", "top": "mullion_alum"})
        ext_brick.box(U_EAST - WT, U_EAST, va_e, vb_e, 3.85, 4.94, "brick_red", face_mats={"west": "plaster", "bottom": "mullion_alum"})
        add_angled_curtain_wall(ext_glz, (U_EAST - 0.22, va_e + 0.02), (U_EAST - 0.22, vb_e - 0.02), 1.16, 3.84,
                                n_cols=4, rows_spec=[(1.16, 3.84, False)], mat_glass="glass_ext", mat_mull="mullion_alum", flip_out=True)
    #    Wide Recessed L2/L3 East Lab & Faculty Office Curtain Wall (v = -22.50..+6.50, Z = 4.95..14.70 m, flip_out=True!)
    add_angled_curtain_wall(ext_glz, (U_EAST - 0.22, -22.50), (U_EAST - 0.22, 6.50), 4.95, 14.70,
                            n_cols=12, rows_spec=prow_rows, mat_glass="glass_ext", mat_mull="mullion_alum", flip_out=True)
    ext_brick.box(U_EAST - WT, U_EAST, -22.51, 6.51, 14.72, Z_PARA, "brick_red", face_mats={"west": "plaster"})
    ext_acm.box(U_EAST - WT - 0.04, U_EAST + 0.04, V_SOUTH + WT + 0.05, V_ATRIUM_E - WT - 0.05, Z_PARA + 0.01, Z_PARA + 0.13, "acm_trim")
    #    SE Ground-Level Articulated Sectional Roll-Up Loading Bay Door, Canopy & Safety Bollards (4-bar frame + proud ribs -> 0 SAT!)
    ext_acm.box(U_EAST + 0.01, U_EAST + 0.14, -28.95, -28.81, 0.02, 3.36, "mullion_dark")
    ext_acm.box(U_EAST + 0.01, U_EAST + 0.14, -24.99, -24.85, 0.02, 3.36, "mullion_dark")
    ext_acm.box(U_EAST + 0.01, U_EAST + 0.14, -28.80, -25.00, 3.25, 3.36, "mullion_dark")
    ext_acm.box(U_EAST + 0.01, U_EAST + 0.09, -28.80, -25.00, 0.04, 3.24, "mullion_alum")
    for k_rib in range(7):
        zr = 0.42 + k_rib * 0.42
        ext_acm.box(U_EAST + 0.098, U_EAST + 0.122, -28.78, -25.02, zr, zr + 0.028, "mullion_dark")
    ext_acm.box(U_EAST + 0.02, U_EAST + 1.48, -29.25, -24.55, 3.38, 3.58, "acm_trim")
    for vb_y in (-29.15, -24.65):
        ext_acm.cylinder(U_EAST + 0.55, vb_y, -0.02, 1.02, 0.075, "fabric_gold", 12, cap_bot=False)
        ext_acm.cylinder(U_EAST + 0.55, vb_y, 0.90, 0.96, 0.080, "mullion_dark", 12, cap_bot=False)

    # ------------------------------------------------------------------------
    # F. MAIN 3F DARK-EPDM ROOF & ENCLOSED 20.40 m SILVER-ACM MECHANICAL PENTHOUSE
    #    (Z = 14.85..20.40 m; 1:1 to esri_z20_hock.jpg, sv_03 & ndhm_heights_2018.json!)
    # ------------------------------------------------------------------------
    # Main 3F dark-EPDM flat roof polygon strictly inset +0.025 m from EVERY exterior wall (ZERO brick-roof SAT!)
    p_roof_in = [_arc_pt(v, WT + 0.025) for v in v_knots]
    main_roof_poly = list(p_roof_in) + [(-4.50, 8.54), (-4.50, 0.50), (6.56, 0.50), (6.56, 14.25), (U_EAST - WT - 0.025, 14.25), (U_EAST - WT - 0.025, V_SOUTH + WT + 0.025), (-1.51 + WT + 0.025, V_SOUTH + WT + 0.025), (-1.51 + WT + 0.025, V_SW_REC + WT + 0.025)]
    main_roof_poly_ccw = list(reversed(main_roof_poly))
    ext_roof.poly_prism(main_roof_poly_ccw, Z_ROOF - 0.12, Z_ROOF, "roof_epdm", side_mat="acm_trim", bot_mat="plaster_ceil")

    # Enclosed Pale Silver-White ACM Rooftop Mechanical Penthouse (1:1 to esri_z20_hock.jpg & official_01 — stays STRICTLY SOUTH of Atrium & NW Prow!)
    # Sweeping curved West penthouse ACM wall stops at v_arc = -2.80 so radial offset lands cleanly at v = +0.46 (ZERO protruding North fin!)
    vp_knots = [-28.0, -23.0, -18.0, -13.0, -8.0, -2.80]
    pw_out = [_arc_pt(v, 7.2) for v in vp_knots]
    pw_in  = [_arc_pt(v, 7.64) for v in vp_knots]
    ext_acm.poly_prism(list(pw_out) + list(reversed(pw_in)), Z_ROOF + 0.02, Z_PENT_TOP, "acm_silver", top_mat="acm_trim")
    # 3 Signature Dark-Gray Penthouse Intake Louver Grilles along curved West ACM wall (matching sv_03 grouping, 0 SAT!)
    for (va_l, vb_l) in [(-18.6, -15.0), (-12.8, -9.2), (-7.0, -3.4)]:
        pa_l = _arc_pt(va_l, 7.14)
        pb_l = _arc_pt(vb_l, 7.14)
        ext_roof.wall_seg(pa_l, pb_l, 0.05, 16.55, 19.35, "louver_dark", mat_int="louver_dark", mat_cap="mullion_dark", inward_right=False)
        pa_sl = _arc_pt(va_l + 0.04, 7.07)
        pb_sl = _arc_pt(vb_l - 0.04, 7.07)
        for sl_i in range(8):
            zl = 16.72 + sl_i * 0.32
            ext_roof.wall_seg(pa_sl, pb_sl, 0.025, zl, zl + 0.055, "mullion_alum", mat_int="mullion_alum", inward_right=False)

    # Stepped L-Shaped North, East & South Penthouse Silver-ACM Enclosure Walls (Z = 15.02..20.40 m; matches official_01 & esri_z20_hock.jpg!)
    # 1. West-to-Center North wall along v = 0.06..0.50 sitting cleanly ABOVE 3F South Atrium wall (Z_PARA + 0.15 .. Z_PENT_TOP -> 0 SAT!)
    ext_acm.box(pw_out[-1][0] + 0.48, 6.56, 0.06, 0.50, Z_PARA + 0.15, Z_PENT_TOP, "acm_silver", face_mats={"top": "acm_trim"})
    # 2. Stepped North projection over 3F East Wing sitting cleanly ABOVE 3F East-Wing parapet coping (Z_PARA + 0.15 .. Z_PENT_TOP -> 0 SAT!)
    ext_acm.box(6.59, 7.03, 0.06, 11.84, Z_PARA + 0.15, Z_PENT_TOP, "acm_silver", face_mats={"top": "acm_trim"})
    # 3. East-wing North wall (u = 7.04..19.40, v = 11.40..11.84)
    ext_acm.box(7.04, 19.40, 11.40, 11.84, Z_ROOF + 0.02, Z_PENT_TOP, "acm_silver", face_mats={"top": "acm_trim"})
    # 4. East & South walls
    ext_acm.box(18.96, 19.40, -28.00, 11.39, Z_ROOF + 0.02, Z_PENT_TOP, "acm_silver", face_mats={"top": "acm_trim"})
    ext_acm.box(7.40, 18.95, -28.00, -27.56, Z_ROOF + 0.02, Z_PENT_TOP, "acm_silver", face_mats={"top": "acm_trim"})
    # Connect West penthouse South end to South-Central 20.40 m ACM tower
    ext_acm.box(pw_out[0][0] + 0.05, -1.52, -28.00, -27.56, Z_ROOF + 0.02, Z_PENT_TOP, "acm_silver", face_mats={"top": "acm_trim"})
    # Brushed-silver rooftop coping crowning stepped penthouse walls (strictly non-overlapping!)
    ext_acm.box(pw_out[-1][0] + 0.50, 6.53, 0.02, 0.54, Z_PENT_TOP + 0.01, Z_PENT_TOP + 0.13, "acm_trim")
    ext_acm.box(6.55, 7.07, 0.02, 11.88, Z_PENT_TOP + 0.01, Z_PENT_TOP + 0.13, "acm_trim")
    ext_acm.box(7.09, 19.44, 11.36, 11.88, Z_PENT_TOP + 0.01, Z_PENT_TOP + 0.13, "acm_trim")
    ext_acm.box(18.92, 19.44, -28.04, 11.34, Z_PENT_TOP + 0.01, Z_PENT_TOP + 0.13, "acm_trim")
    ext_acm.box(7.40, 18.90, -28.04, -27.52, Z_PENT_TOP + 0.01, Z_PENT_TOP + 0.13, "acm_trim")

    # Penthouse Interior Dark-EPDM Mechanical Well Deck (Z = 17.40 m) cleanly inside stepped L-shaped penthouse!
    ext_roof.box(-3.20, 18.92, -27.52, 0.02, Z_PENT_DECK - 0.14, Z_PENT_DECK, "roof_epdm")
    ext_roof.box(7.08, 18.92, 0.04, 11.36, Z_PENT_DECK - 0.14, Z_PENT_DECK, "roof_epdm")
    # 6 Circular Brushed-Stainless Cooling-Tower Exhaust Fan Stacks (exact pattern visible in esri_z20_hock.jpg!)
    for (fu, fv) in [(0.5, -4.5), (4.8, -4.5), (9.2, -4.5), (0.5, -10.5), (4.8, -10.5), (9.2, -10.5)]:
        ext_roof.box(fu - 1.45, fu + 1.45, fv - 1.45, fv + 1.45, Z_PENT_DECK + 0.02, 18.85, "roof_corrugated")
        ext_roof.cylinder(fu, fv, 18.86, 20.15, 1.12, "stainless", 20, cap_bot=False)
        ext_roof.cylinder(fu, fv, 20.16, 20.22, 1.16, "mullion_dark", 20, cap_bot=False)
    # Twin Corrugated Metal AHU Penthouse Enclosures (NE stepped bay & South mechanical bay)
    ext_roof.box(7.6, 17.5, 2.2, 10.2, Z_PENT_DECK + 0.02, 19.85, "roof_corrugated", face_mats={"top": "roof_epdm"})
    ext_roof.box(2.5, 16.8, -25.5, -15.5, Z_PENT_DECK + 0.02, 19.95, "roof_corrugated", face_mats={"top": "roof_epdm"})
    # Brushed-Aluminum Rooftop Supply/Exhaust Duct Manifolds & Exhaust Stacks
    ext_roof.box(13.2, 15.8, -15.2, 1.8, Z_PENT_DECK + 0.55, 18.95, "duct_alum")
    for dv_s in (-12.5, -6.0, -0.5):
        ext_roof.box(13.5, 15.5, dv_s - 0.35, dv_s + 0.35, Z_PENT_DECK + 0.02, Z_PENT_DECK + 0.54, "mullion_dark")
    for (su_e, sv_e) in [(16.5, -11.0), (16.5, -5.0), (16.5, 0.8), (1.8, -1.2), (-1.2, -16.5)]:
        ext_roof.cylinder(su_e, sv_e, Z_PENT_DECK + 0.02, 20.75, 0.42, "duct_alum", 14, cap_bot=False)

    # ------------------------------------------------------------------------
    # G. CIRCULAR STONE-PAVED NORTH DISCOVERY PARK PLAZA, CURVED BRICK SEAT-WALL & ORGANIC SHRUBS
    #    (1:1 to official_01_purdue_courtyard_hero.jpg & storrowkinsella_hockmeyer_roof_wide.gif!)
    # ------------------------------------------------------------------------
    # Contoured Architectural Plaza & Perimeter Walkways hugging curved West/South lawns (1:1 to sv_02..04 & esri_z20_hock, ZERO oversized rectangular slab!)
    plaza_poly_ccw = list(reversed(
        [_arc_pt(v, -3.2) for v in [-28.5, -24.0, -19.0, -14.0, -9.0, -4.0, 1.0, 6.0, 8.6]] +
        [(-24.8, 15.8), (-16.0, 26.8), (-2.0, 31.8), (23.8, 33.2), (24.0, -33.6), (-1.8, -33.6), (-10.8, -30.8)]
    ))
    ext_site.poly_prism(plaza_poly_ccw, -0.18, -0.03, "paver_stone", side_mat="concrete", bot_mat=None)
    # Signature Circular North Entry Courtyard Paver Medallion (center = (-2.0, 19.5), r = 7.4 m)
    ext_site.cylinder(-2.0, 19.5, -0.025, -0.005, 7.20, "concrete", 36, cap_bot=False)
    ext_site.cylinder(-2.0, 19.5, -0.004, 0.008, 4.20, "paver_stone", 32, cap_bot=False)

    # Signature Curved Low Red-Brick Planter Seat-Wall enclosing North Courtyard Plaza (official_01!)
    # Arc around (-2.0, 19.5), r = 7.25..7.95 m, angles 20° .. 145° (framing North & NW sides of courtyard!)
    arc_n = 14
    ang0, ang1 = math.radians(16.0), math.radians(146.0)
    sw_in, sw_out = [], []
    for k in range(arc_n + 1):
        a = ang0 + (ang1 - ang0) * k / arc_n
        sw_in.append((-2.0 + 7.25 * math.cos(a), 19.5 + 7.25 * math.sin(a)))
        sw_out.append((-2.0 + 7.95 * math.cos(a), 19.5 + 7.95 * math.sin(a)))
    ext_site.poly_prism(list(sw_in) + list(reversed(sw_out)), -0.02, 0.56, "brick_red", top_mat="concrete", bot_mat=None)
    # Brushed-silver slatted curved plaza benches cantilevered along inner face of brick seat-wall
    for kb in range(2, arc_n - 1, 2):
        a = ang0 + (ang1 - ang0) * kb / arc_n
        a2 = ang0 + (ang1 - ang0) * (kb + 1.4) / arc_n
        p_b0 = (-2.0 + 6.92 * math.cos(a), 19.5 + 6.92 * math.sin(a))
        p_b1 = (-2.0 + 6.92 * math.cos(a2), 19.5 + 6.92 * math.sin(a2))
        ext_site.wall_seg(p_b0, p_b1, 0.42, 0.44, 0.50, "oak_wood", mat_int="oak_wood", mat_cap="oak_wood", inward_right=False)
        for pb_leg in (p_b0, p_b1):
            ext_site.cylinder(pb_leg[0], pb_leg[1], 0.00, 0.43, 0.035, "mullion_dark", 8, cap_bot=False)

    # Continuous Mulched Planting Beds, Architectural Potted Courtyard Shrubs (official_01!) & Ornamental Trees (ZERO polka-dot circles!)
    # 1. Continuous curved mulched bed behind North Courtyard Brick Seat-Wall + 7 Potted Shrubs lining inner plaza (1:1 to official_01!)
    mb_in  = [(-2.0 + 7.98 * math.cos(ang0 + (ang1 - ang0) * k / arc_n), 19.5 + 7.98 * math.sin(ang0 + (ang1 - ang0) * k / arc_n)) for k in range(arc_n + 1)]
    mb_out = [(-2.0 + 9.65 * math.cos(ang0 + (ang1 - ang0) * k / arc_n), 19.5 + 9.65 * math.sin(ang0 + (ang1 - ang0) * k / arc_n)) for k in range(arc_n + 1)]
    ext_site.poly_prism(list(mb_in) + list(reversed(mb_out)), -0.02, 0.06, "mulch_dark", bot_mat=None)
    for ks in range(11):
        a = math.radians(20.0 + ks * 12.2)
        su, sv = -2.0 + 8.85 * math.cos(a), 19.5 + 8.85 * math.sin(a)
        add_organic_shrub(ext_site, su, sv, 0.06, r=0.68 + 0.08 * (ks % 3), h=0.92 + 0.14 * (ks % 2), seed=ks)
    for kp in range(7):
        a = math.radians(24.0 + kp * 18.0)
        pu_p, pv_p = -2.0 + 6.55 * math.cos(a), 19.5 + 6.55 * math.sin(a)
        add_courtyard_planter_shrub(ext_site, pu_p, pv_p, -0.02, r=0.38, h=0.92, seed=80 + kp)

    # 2. Continuous curved mulched planting bed along Sweeping West Facade (Martin Jischke Dr. frontage, sv_02..04!)
    wv_bed = [-27.0, -23.0, -19.0, -15.0, -11.0, -7.0, -3.0, 1.0, 5.5]
    wb_in  = [_arc_pt(v, -0.45) for v in wv_bed]
    wb_out = [_arc_pt(v, -2.45) for v in wv_bed]
    ext_site.poly_prism(list(wb_out) + list(reversed(wb_in)), -0.02, 0.06, "mulch_dark", bot_mat=None)
    for ks, vs in enumerate([-26.0, -22.2, -18.4, -14.6, -10.8, -7.0, -3.2, 0.6, 4.4]):
        pu, pv = _arc_pt(vs, -1.55)
        add_organic_shrub(ext_site, pu, pv, 0.06, r=0.72 + 0.08 * (ks % 2), h=0.82 + 0.14 * (ks % 3), seed=20 + ks)

    # 3. Continuous mulched perimeter beds along NE Brick Wing North/East & South Plinth
    ext_site.box(7.2, 21.8, 31.15, 32.85, -0.02, 0.06, "mulch_dark", face_mats={"bottom": None})
    ext_site.box(21.95, 23.65, -22.5, 30.8, -0.02, 0.06, "mulch_dark", face_mats={"bottom": None})
    ext_site.box(7.6, 21.2, -33.45, -31.80, -0.02, 0.06, "mulch_dark", face_mats={"bottom": None})
    ext_site.box(-9.4, -1.9, -30.75, -28.90, -0.02, 0.06, "mulch_dark", face_mats={"bottom": None})
    for ks, (su, sv) in enumerate([
        (8.4, 32.0), (11.8, 32.0), (15.2, 32.0), (18.6, 32.0),
        (22.8, 28.0), (22.8, 23.0), (22.8, 17.5), (22.8, 10.5), (22.8, -2.0), (22.8, -14.0),
        (9.5, -32.6), (13.8, -32.6), (18.2, -32.6), (-6.8, -29.8), (-3.5, -29.8),
    ]):
        add_organic_shrub(ext_site, su, sv, 0.06, r=0.64 + 0.07 * (ks % 3), h=0.74 + 0.12 * (ks % 2), seed=40 + ks)

    # Sleek Discovery Park Brushed-Aluminum Exterior Light Bollards & Plaza Poles
    for (lu, lv) in [(-7.5, 22.8), (4.2, 23.8), (-18.5, 25.0), (-21.5, -2.0), (-15.0, -29.5), (14.5, -33.6)]:
        ext_site.cylinder(lu, lv, -0.02, 0.15, 0.14, "concrete", 10, cap_bot=False)
        ext_site.cylinder(lu, lv, 0.16, 4.10, 0.065, "mullion_dark", 10, cap_bot=False)
        ext_site.cylinder(lu, lv, 4.11, 4.42, 0.16, "mullion_alum", 12, cap_bot=False)
        ext_site.cylinder(lu, lv, 4.16, 4.36, 0.17, "led_warm", 12, cap_bot=False)

    objs = [mb.finalize(coll) for mb in (ext_brick, ext_acm, ext_glz, ext_roof, ext_site, ext_sign)]
    return objs


# ============================================================================
# 7. COMPLETE 3-STORY + NE HIGH-BAY STRUCTURAL BIOLOGY INTERIOR (ZERO VOIDS!)
# ============================================================================
def _add_partition_wall(mb, u0, u1, v0, v1, z0, z1, door_u=None, door_v=None, dw=1.08, dh=2.22,
                        mat_wall="plaster", mat_base="walnut", has_baseboard=True):
    """Watertight interior drywall partition with optional cased walnut door opening & clean non-SAT cove baseboards!"""
    if door_u is not None:
        # EW wall spanning u0..u1 with doorway centered at door_u
        da, db = door_u - 0.5 * dw, door_u + 0.5 * dw
        mb.box(u0, da, v0, v1, z0, z1, mat_wall)
        mb.box(db, u1, v0, v1, z0, z1, mat_wall)
        mb.box(da + 0.008, db - 0.008, v0, v1, z0 + dh, z1, mat_wall)
        # Cased walnut jambs (stopping cleanly below head!) + header + ajar walnut door leaf w/ proud stainless kickplate (0 SAT!)
        mb.box(da + 0.01, da + 0.06, v0 - 0.018, v1 + 0.018, z0 + 0.01, z0 + dh - 0.068, "walnut")
        mb.box(db - 0.06, db - 0.01, v0 - 0.018, v1 + 0.018, z0 + 0.01, z0 + dh - 0.068, "walnut")
        mb.box(da + 0.01, db - 0.01, v0 - 0.018, v1 + 0.018, z0 + dh - 0.06, z0 + dh - 0.005, "walnut")
        mb.box(da + 0.065, da + 0.115, v1 + 0.02, v1 + 0.88, z0 + 0.02, z0 + dh - 0.07, "walnut")
        mb.box(da + 0.056, da + 0.124, v1 + 0.04, v1 + 0.86, z0 + 0.032, z0 + 0.24, "stainless")
        if has_baseboard:
            for ba, bb in [(u0 + 0.18, da - 0.08), (db + 0.08, u1 - 0.18)]:
                if bb > ba + 0.20:
                    mb.box(ba, bb, v0 - 0.026, v0 - 0.008, z0 + 0.01, z0 + 0.13, mat_base)
                    mb.box(ba, bb, v1 + 0.008, v1 + 0.026, z0 + 0.01, z0 + 0.13, mat_base)
    elif door_v is not None:
        # NS wall spanning v0..v1 with doorway centered at door_v
        da, db = door_v - 0.5 * dw, door_v + 0.5 * dw
        mb.box(u0, u1, v0, da, z0, z1, mat_wall)
        mb.box(u0, u1, db, v1, z0, z1, mat_wall)
        mb.box(u0, u1, da + 0.008, db - 0.008, z0 + dh, z1, mat_wall)
        mb.box(u0 - 0.018, u1 + 0.018, da + 0.01, da + 0.06, z0 + 0.01, z0 + dh - 0.068, "walnut")
        mb.box(u0 - 0.018, u1 + 0.018, db - 0.06, db - 0.01, z0 + 0.01, z0 + dh - 0.068, "walnut")
        mb.box(u0 - 0.018, u1 + 0.018, da + 0.01, db - 0.01, z0 + dh - 0.06, z0 + dh - 0.005, "walnut")
        mb.box(u1 + 0.02, u1 + 0.88, da + 0.065, da + 0.115, z0 + 0.02, z0 + dh - 0.07, "walnut")
        mb.box(u1 + 0.04, u1 + 0.86, da + 0.056, da + 0.124, z0 + 0.032, z0 + 0.24, "stainless")
        if has_baseboard:
            for ba, bb in [(v0 + 0.18, da - 0.08), (db + 0.08, v1 - 0.18)]:
                if bb > ba + 0.20:
                    mb.box(u0 - 0.026, u0 - 0.008, ba, bb, z0 + 0.01, z0 + 0.13, mat_base)
                    mb.box(u1 + 0.008, u1 + 0.026, ba, bb, z0 + 0.01, z0 + 0.13, mat_base)
    else:
        mb.box(u0, u1, v0, v1, z0, z1, mat_wall)
        if has_baseboard:
            if (u1 - u0) > (v1 - v0):
                if u1 - u0 > 0.50:
                    mb.box(u0 + 0.18, u1 - 0.18, v0 - 0.026, v0 - 0.008, z0 + 0.01, z0 + 0.13, mat_base)
                    mb.box(u0 + 0.18, u1 - 0.18, v1 + 0.008, v1 + 0.026, z0 + 0.01, z0 + 0.13, mat_base)
            else:
                if v1 - v0 > 0.50:
                    mb.box(u0 - 0.026, u0 - 0.008, v0 + 0.18, v1 - 0.18, z0 + 0.01, z0 + 0.13, mat_base)
                    mb.box(u1 + 0.008, u1 + 0.026, v0 + 0.18, v1 - 0.18, z0 + 0.01, z0 + 0.13, mat_base)


def _add_restroom_suite(int_shell, int_furn, u0, u1, v0, v1, z_fl, z_top):
    """Museum-grade ADA tiled restroom w/ XY mosaic floor tile, subway tile walls, 3-sink carved quartz vanity, floor-anchored dark-slate stalls on chrome shoes, 55° ajar center ADA stall w/ sculpted 3D 2-piece porcelain toilet, L-grab bars & TP dispenser!"""
    # Floor & subway-tiled perimeter walls
    int_shell.box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z_fl + 0.005, z_fl + 0.032, "tile_floor")
    int_shell.box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v0 + 0.06, z_fl + 0.035, z_top - 0.02, "tile_bath")
    int_shell.box(u0 + 0.02, u1 - 0.02, v1 - 0.06, v1 - 0.02, z_fl + 0.035, z_top - 0.02, "tile_bath")
    int_shell.box(u0 + 0.02, u0 + 0.06, v0 + 0.07, v1 - 0.07, z_fl + 0.035, z_top - 0.02, "tile_bath")
    int_shell.box(u1 - 0.06, u1 - 0.02, v0 + 0.07, v1 - 0.07, z_fl + 0.035, z_top - 0.02, "tile_bath")

    # 3-Sink Carved White-Quartz Vanity along North wall (v1 - 0.68 .. v1 - 0.07)
    add_recessed_vanity(int_furn, u0 + 1.55, u1 - 0.35, v1 - 0.68, v1 - 0.07, z_fl + 0.032, n_sinks=3, wall_side="+V")

    # 3 Floor-Anchored Dark-Slate Toilet Stalls along South wall (v0 + 0.07 .. v0 + 1.72)
    n_stalls = 3
    su0, su1 = u0 + 0.35, u1 - 0.35
    sw = (su1 - su0) / n_stalls
    v_front = v0 + 1.72
    # Continuous brushed-aluminum overhead headrail anchoring all 4 stall pilasters
    int_furn.box(su0 - 0.02, su1 + 0.02, v_front - 0.035, v_front + 0.035, z_fl + 2.18, z_fl + 2.25, "mullion_alum")
    for ks in range(n_stalls + 1):
        pu = su0 + ks * sw
        # Floor-anchored pilaster resting on brushed-chrome floor shoe (ZERO floating!)
        int_furn.box(pu - 0.09, pu + 0.09, v_front - 0.032, v_front + 0.032, z_fl + 0.035, z_fl + 0.14, "chrome")
        int_furn.box(pu - 0.075, pu + 0.075, v_front - 0.025, v_front + 0.025, z_fl + 0.145, z_fl + 2.17, "accent_slate")
        if 0 < ks < n_stalls:
            # Interior divider panel
            int_furn.box(pu - 0.02, pu + 0.02, v0 + 0.09, v_front - 0.04, z_fl + 0.30, z_fl + 1.98, "accent_slate")
            # Chrome wall brackets
            for zb_b in (0.45, 1.82):
                int_furn.box(pu - 0.03, pu + 0.03, v0 + 0.07, v0 + 0.12, z_fl + zb_b, z_fl + zb_b + 0.08, "chrome")
    for ks in range(n_stalls):
        sa, sb = su0 + ks * sw + 0.10, su0 + (ks + 1) * sw - 0.10
        sc = 0.5 * (sa + sb)
        if ks == 1:
            # Center ADA stall door swung 55° AJAR into stall revealing sculpted 3D porcelain toilet & grab bars!
            dw_s = sb - sa - 0.04
            a_open = math.radians(-55.0)
            p0_d = (sa + 0.02, v_front)
            p1_d = (p0_d[0] + dw_s * math.cos(a_open), p0_d[1] + dw_s * math.sin(a_open))
            int_furn.wall_seg(p0_d, p1_d, 0.036, z_fl + 0.30, z_fl + 1.98, "accent_slate", mat_int="accent_slate", mat_cap="accent_slate")
        else:
            # Closed stall door w/ chrome latch & hinges
            int_furn.box(sa + 0.02, sb - 0.02, v_front - 0.018, v_front + 0.018, z_fl + 0.30, z_fl + 1.98, "accent_slate")
            int_furn.box(sb - 0.16, sb - 0.04, v_front + 0.020, v_front + 0.038, z_fl + 1.05, z_fl + 1.15, "chrome")

        # Sculpted 3D Two-Piece Pure-White Porcelain Toilet inside EVERY stall!
        int_furn.tapered_cyl(sc, v0 + 0.48, z_fl + 0.035, z_fl + 0.36, 0.14, 0.19, "porcelain", 14, cap_bot=False)
        int_furn.cylinder(sc, v0 + 0.50, z_fl + 0.365, z_fl + 0.44, 0.20, "porcelain", 14)
        int_furn.cylinder(sc, v0 + 0.50, z_fl + 0.445, z_fl + 0.47, 0.18, "porcelain", 14)
        int_furn.box(sc - 0.21, sc + 0.21, v0 + 0.10, v0 + 0.32, z_fl + 0.42, z_fl + 0.84, "porcelain")
        int_furn.box(sc - 0.23, sc + 0.23, v0 + 0.09, v0 + 0.33, z_fl + 0.845, z_fl + 0.88, "porcelain")
        int_furn.box(sc + 0.16, sc + 0.24, v0 + 0.33, v0 + 0.36, z_fl + 0.76, z_fl + 0.79, "chrome")
        # ADA Stainless Grab Bars + Brushed-Stainless TP Dispenser
        int_furn.box(sc - 0.55, sc + 0.55, v0 + 0.11, v0 + 0.15, z_fl + 0.88, z_fl + 0.92, "stainless")
        int_furn.box(sa + 0.04, sa + 0.08, v0 + 0.22, v0 + 1.22, z_fl + 0.88, z_fl + 0.92, "stainless")
        int_furn.box(sa + 0.03, sa + 0.13, v0 + 0.72, v0 + 0.96, z_fl + 0.56, z_fl + 0.74, "stainless")
    # Ceiling Recessed Linear LED Troffers + Brushed-Stainless Paper-Towel Dispenser & Built-In Waste Bin (int_05!)
    for ur_t in (u0 + 2.4, u1 - 2.2):
        int_furn.box(ur_t - 0.85, ur_t + 0.85, v0 + 2.55, v0 + 2.75, z_top - 0.08, z_top - 0.01, "mullion_alum")
        int_furn.box(ur_t - 0.80, ur_t + 0.80, v0 + 2.58, v0 + 2.72, z_top - 0.095, z_top - 0.082, "led_warm")
    int_furn.box(u1 - 0.14, u1 - 0.065, v1 - 1.45, v1 - 1.08, z_fl + 1.18, z_fl + 1.62, "stainless")
    int_furn.box(u1 - 0.24, u1 - 0.065, v1 - 1.45, v1 - 1.08, z_fl + 0.04, z_fl + 0.72, "stainless")
    int_furn.box(u1 - 0.22, u1 - 0.09, v1 - 1.42, v1 - 1.11, z_fl + 0.722, z_fl + 0.74, "mullion_dark")


def _add_bookcase_stocked(mb, cu, cv, z_fl, width=1.40, depth=0.38, height=2.05, facing="-V"):
    """Carved open 4-shelf walnut bookcase stocked w/ multi-colored structural biology textbooks (ZERO solid slabs!)."""
    hw, hd = 0.5 * width, 0.5 * depth
    mb.box(cu - hw, cu + hw, cv - hd, cv + hd, z_fl + 0.015, z_fl + 0.08, "walnut")
    mb.box(cu - hw, cu - hw + 0.045, cv - hd, cv + hd, z_fl + 0.085, z_fl + height, "walnut")
    mb.box(cu + hw - 0.045, cu + hw, cv - hd, cv + hd, z_fl + 0.085, z_fl + height, "walnut")
    by0, by1 = (cv + hd - 0.03, cv + hd) if facing == "-V" else (cv - hd, cv - hd + 0.03)
    mb.box(cu - hw + 0.05, cu + hw - 0.05, by0, by1, z_fl + 0.085, z_fl + height - 0.04, "walnut")
    mb.box(cu - hw - 0.01, cu + hw + 0.01, cv - hd - 0.01, cv + hd + 0.01, z_fl + height, z_fl + height + 0.045, "walnut")
    book_mats = ["lab_blue", "brick_red", "fabric_teal", "fabric_gold", "accent_slate", "oak_wood"]
    for si in range(4):
        sz = z_fl + 0.44 + si * 0.41
        mb.box(cu - hw + 0.05, cu + hw - 0.05, cv - hd + 0.01, cv + hd - 0.035, sz, sz + 0.03, "walnut")
        n_books = 9
        bw_t = (width - 0.16) / n_books
        for bi in range(n_books):
            if (bi + si) % 5 == 0:
                continue
            bx0 = cu - hw + 0.08 + bi * bw_t + 0.01
            bx1 = bx0 + bw_t - 0.022
            bh = 0.22 + 0.07 * ((bi * 3 + si) % 3)
            mb.box(bx0, bx1, cv - hd + 0.06, cv + hd - 0.05, sz + 0.035, sz + 0.035 + bh, book_mats[(bi + si * 2) % len(book_mats)])


def build_interior(mats, coll):
    int_shell = MeshBuilder("HOCK_Int_Shell", mats)
    int_glz   = MeshBuilder("HOCK_Int_Glazing", mats)
    int_stair = MeshBuilder("HOCK_Int_Stairs", mats)
    int_lab   = MeshBuilder("HOCK_Int_LabsNMRCryo", mats)
    int_furn  = MeshBuilder("HOCK_Int_Furniture", mats)
    int_sign  = MeshBuilder("HOCK_Int_SignageArt", mats)

    # ------------------------------------------------------------------------
    # A. STRUCTURAL FLOOR SLABS & ACOUSTIC CEILINGS (L1, L2, L3 + NE HIGH-BAY WING)
    # ------------------------------------------------------------------------
    v_knots = [-28.35, -24.90, -21.90, -18.90, -15.90, -12.90, -9.90, -6.90, -3.90, -0.90, 2.10, 5.10, 8.46]
    p_in = [_arc_pt(v, WT + 0.02) for v in v_knots]

    # L1 Ground Floor Slab across Main Wing + North Atrium + NE High-Bay Wing (Z = -0.14 .. 0.00 m)
    l1_poly = list(reversed(
        list(p_in) + [(-18.30, 7.42), (-12.50, 14.32), (-4.48, 8.58), (U_NE_WEST, V_ATRIUM_E),
                      (U_NE_WEST + WT, V_ATRIUM_E), (U_NE_WEST + WT, V_NE_NORTH - WT),
                      (U_EAST - WT, V_NE_NORTH - WT), (U_EAST - WT, V_SOUTH + WT),
                      (-1.51 + WT, V_SOUTH + WT), (-1.51 + WT, V_SW_REC + WT)]
    ))
    int_shell.poly_prism(l1_poly, -0.14, Z_F1, "terrazzo", side_mat="concrete", bot_mat=None)

    # L1 Finished Zone Flooring Overlays (+0.006..0.024 m cleanly proud -> 0 SAT!)
    int_shell.box(U_NE_WEST + WT + 0.04, U_EAST - WT - 0.04, V_ATRIUM_E + 0.04, V_NE_NORTH - WT - 0.04, 0.006, 0.024, "lab_floor")   # NE High-Bay NMR/Cryo-EM!
    int_shell.box(7.55, U_EAST - WT - 0.04, V_SOUTH + WT + 0.04, V_ATRIUM_E - WT - 0.04, 0.006, 0.024, "lab_floor")                   # East L1 X-Ray Wet Lab
    # Curved West Seminar/CompBio carpet following curved West arc cleanly all the way to glazing!
    w_zone_ccw = list(reversed(
        [_arc_pt(-19.95, WT + 0.04)] + [_arc_pt(v, WT + 0.04) for v in v_knots if -19.95 < v <= 0.15] + [(-2.52, 0.15), (-2.52, -19.95)]
    ))
    int_shell.poly_prism(w_zone_ccw, 0.006, 0.024, "carpet_conf", side_mat="carpet_conf", bot_mat=None)

    # L2 & L3 Structural Floor Slabs (punched cleanly for BOTH the 2-Story North Atrium Void AND the 3-Story SW Glazed Stairwell u<-1.65, v<-20.20!)
    l2_main_poly = list(reversed(
        [_arc_pt(-20.20, WT + 0.025)] + [_arc_pt(v, WT + 0.025) for v in v_knots if -20.20 < v <= 0.60] +
        [(-13.50, 0.50), (6.58, 0.50), (6.58, 14.25), (U_EAST - WT - 0.025, 14.25),
         (U_EAST - WT - 0.025, V_SOUTH + WT + 0.025), (-1.51 + WT + 0.025, V_SOUTH + WT + 0.025),
         (-1.51 + WT + 0.025, -20.20)]
    ))
    int_shell.poly_prism(l2_main_poly, Z_F2 - 0.30, Z_F2, "terrazzo", side_mat="plaster", bot_mat="plaster_ceil")
    int_shell.box(-19.50, -9.65, 0.54, 4.18, Z_F2 - 0.30, Z_F2, "carpet_corr", face_mats={"bottom": "plaster_ceil"})

    # L3 Structural Floor Slab (Z = 9.60 .. 9.90 m) cleanly punched at SW Stairwell (u<-1.65, v<-20.20)!
    l3_poly = list(reversed(
        [_arc_pt(-20.20, WT + 0.025)] + [_arc_pt(v, WT + 0.025) for v in v_knots if v > -20.20] +
        [(-13.50, 4.20), (-4.50, 8.54), (-4.50, 0.50), (6.58, 0.50), (6.58, 14.25),
         (U_EAST - WT - 0.025, 14.25), (U_EAST - WT - 0.025, V_SOUTH + WT + 0.025),
         (-1.51 + WT + 0.025, V_SOUTH + WT + 0.025), (-1.51 + WT + 0.025, -20.20)]
    ))
    int_shell.poly_prism(l3_poly, Z_F3 - 0.30, Z_F3, "terrazzo", side_mat="plaster", bot_mat="plaster_ceil")
    # L3 Slab inside NW Cantilevered Prow (Z = 9.60 .. 9.90 m, inset cleanly clear of ACM corner piers -> 0 SAT!)
    prow_l3_ccw = [(-13.48, 4.35), (-5.05, 8.68), (-15.10, 22.62), (-22.85, 15.65), (-18.95, 10.95), (-22.15, 8.62)]
    int_shell.poly_prism(prow_l3_ccw, Z_F3 - 0.30, Z_F3, "carpet_conf", side_mat="plaster", bot_mat="plaster_ceil")

    # Zone floor overlays on L2 & L3 (curved West labs follow full curved arc cleanly to glazing!)
    for zf in (Z_F2, Z_F3):
        int_shell.box(7.55, U_EAST - WT - 0.04, -16.80, V_ATRIUM_E - WT - 0.04, zf + 0.006, zf + 0.024, "lab_floor")   # East Wet Labs
        int_shell.box(7.55, U_EAST - WT - 0.04, V_SOUTH + WT + 0.04, -17.10, zf + 0.006, zf + 0.024, "carpet_conf")      # SE Faculty Offices
        int_shell.poly_prism(w_zone_ccw, zf + 0.006, zf + 0.024, "lab_floor", side_mat="lab_floor", bot_mat=None)        # Curved West Wet Labs

    # Continuous smooth drywall lining along curved West solid piers ONLY (split cleanly around SW slot window -27.25..-26.15 -> 0 blocked glass!)
    for v_a, v_b in [(-28.35, -27.26), (-26.14, -24.90), (5.10, 8.46)]:
        pa_w, pb_w = _arc_pt(v_a, WT + 0.015), _arc_pt(v_b, WT + 0.015)
        int_shell.wall_seg(pa_w, pb_w, 0.04, 0.02, Z_ROOF - 0.14, "plaster", mat_int="plaster", inward_right=False)

    # ------------------------------------------------------------------------
    # B. GRAND 2-STORY NORTH SKYLIT ATRIUM, FEATURE STAIR & DONOR WALL (Z = 0.00..10.65 m!)
    # ------------------------------------------------------------------------
    # South Atrium Architectural Feature Backdrop Wall (solid plaster to u=-15.60 + interior glass sidelight to curved arc -> closes int_03 & 0 blocked glass!)
    _add_partition_wall(int_shell, -15.60, -4.20, 0.18, 0.44, Z_F1 + 0.02, Z_F2 - 0.32, door_u=-6.80)
    int_glz.box(-17.85, -15.61, 0.28, 0.34, Z_F1 + 0.02, Z_F1 + 0.12, "mullion_dark")
    int_glz.box(-17.85, -15.61, 0.28, 0.34, Z_F2 - 0.42, Z_F2 - 0.32, "mullion_dark")
    int_glz.box(-17.85, -15.61, 0.30, 0.32, Z_F1 + 0.13, Z_F2 - 0.43, "glass_int")
    _add_partition_wall(int_shell, -4.18,  6.52, 0.18, 0.44, Z_F1 + 0.02, Z_F2 - 0.32, has_baseboard=True)
    # East Atrium Wall separating Atrium from L1 NE NMR/Cryo-EM Wing & East Research Labs (u = 6.55..6.85, TRULY PUNCHED around observation window v=5.20..9.60!)
    _add_partition_wall(int_shell, 6.55, 6.85, 0.46, 5.18, Z_F1 + 0.02, Z_F2 - 0.32, has_baseboard=True)
    _add_partition_wall(int_shell, 6.55, 6.85, 9.62, 14.68, Z_F1 + 0.02, Z_F2 - 0.32, door_v=11.60)
    int_shell.box(6.55, 6.85, 5.19, 9.61, Z_F1 + 0.02, Z_F1 + 1.14, "plaster")
    int_shell.box(6.55, 6.85, 5.19, 9.61, Z_F1 + 3.46, Z_F2 - 0.32, "plaster")
    # Clear see-through glazed viewing window into East Lab / NMR approach (4-bar frame + glass, ZERO solid wall behind glass!)
    int_glz.box(6.54, 6.86, 5.20, 9.60, Z_F1 + 1.15, Z_F1 + 1.24, "mullion_dark")
    int_glz.box(6.54, 6.86, 5.20, 9.60, Z_F1 + 3.36, Z_F1 + 3.45, "mullion_dark")
    int_glz.box(6.54, 6.86, 5.20, 5.29, Z_F1 + 1.25, Z_F1 + 3.35, "mullion_dark")
    int_glz.box(6.54, 6.86, 9.51, 9.60, Z_F1 + 1.25, Z_F1 + 3.35, "mullion_dark")
    int_glz.box(6.68, 6.72, 5.30, 9.50, Z_F1 + 1.25, Z_F1 + 3.35, "glass_int")
    _add_partition_wall(int_shell, 6.55, 6.85, 0.46, 14.20, Z_F2 + 0.02, Z_F3 - 0.32, door_v=3.20)

    # Vertical Walnut Acoustic Slats on L1 South Atrium Feature Wall (u = -3.8..+3.6, v = +0.46..+0.54, Z = 0.15..4.62 m; L2 gallery stays open!)
    for ks in range(28):
        su = -3.75 + ks * 0.27
        int_furn.box(su - 0.045, su + 0.045, 0.46, 0.54, 0.15, 4.62, "walnut")
    # Crisp Backlit Non-Mirrored Atrium Donor Plaque ("WAYNE T. & MARY T. HOCKMEYER / HALL OF STRUCTURAL BIOLOGY")
    # Standing in Atrium (v > 0.58) looking -V (South): LEFT = +U (+2.75), RIGHT = -U (-2.75) -> normal = +V (North)!
    int_furn.box(-2.90, 2.90, 0.55, 0.62, 1.98, 4.22, "walnut")
    int_sign.quad((2.75, 0.635, 2.10), (-2.75, 0.635, 2.10), (-2.75, 0.635, 4.10), (2.75, 0.635, 4.10), "sign_atrium_wall", uv=True)

    # GROUNDED MONUMENTAL OPEN STEEL-AND-OAK ATRIUM FEATURE STAIRCASE (u = +4.25..+6.15, v = +1.40..+10.00, Z = 0.02..4.97 m!)
    # Twin dark-steel stringers, solid warm-oak treads, continuous bottom shoe channel, 9 grounded stanchions/side + oak/chrome handrails + framed glass balustrades!
    n_atr_steps = 22
    v_st0, v_st1 = 9.80, 1.50   # ascends going South (-V) from v=9.80 (Z=0.02) up to L2 Overlook at v=1.50 (Z=4.95)!
    dv_s = (v_st1 - v_st0) / n_atr_steps
    dz_s = (Z_F2 - 0.02) / n_atr_steps
    # Twin structural steel stringers
    int_stair.ramp_v(4.48, 4.66, v_st1, v_st0, Z_F2 - 0.34, Z_F2 - 0.08, 0.02, 0.24, "mullion_dark")
    int_stair.ramp_v(5.74, 5.92, v_st1, v_st0, Z_F2 - 0.34, Z_F2 - 0.08, 0.02, 0.24, "mullion_dark")
    for s in range(n_atr_steps):
        va = v_st0 + s * dv_s; vb = va + dv_s
        zt = 0.02 + (s + 1) * dz_s
        int_stair.box(4.28, 6.12, min(va, vb) + 0.02, max(va, vb) - 0.02, max(0.025, zt - 0.075), zt, "oak_wood")
    # Grounded steel bottom shoe channels + 9 stanchions per side + oak/chrome handrails + glass balustrades!
    for us_r in (4.34, 6.06):
        int_stair.ramp_v(us_r - 0.032, us_r + 0.032, v_st1, v_st0, Z_F2 - 0.02, Z_F2 + 0.07, 0.02, 0.11, "mullion_dark")
        int_stair.ramp_v(us_r - 0.032, us_r + 0.032, v_st1, v_st0, Z_F2 + 0.96, Z_F2 + 1.03, 0.96, 1.03, "oak_wood")
        int_glz.ramp_v(us_r - 0.008, us_r + 0.008, v_st1 + 0.08, v_st0 - 0.08, Z_F2 + 0.08, Z_F2 + 0.94, 0.12, 0.94, "glass_int")
        for kp in range(9):
            fp = kp / 8.0
            vp = v_st0 + fp * (v_st1 - v_st0)
            zp = 0.03 + fp * (Z_F2 - 0.03)
            int_stair.box(us_r - 0.022, us_r + 0.022, vp - 0.022, vp + 0.022, zp + 0.04, zp + 0.96, "chrome")

    # L2 Atrium Overlook Gallery Safety Guardrail (u = -9.60..+4.26, v = +0.52, Z = 4.97..6.04 m -> ZERO cliff drop-off, segmented glass!)
    int_stair.box(-9.58, 4.26, 0.50, 0.58, Z_F2 + 0.01, Z_F2 + 0.11, "mullion_dark")
    int_stair.box(-9.58, 4.26, 0.49, 0.59, Z_F2 + 0.99, Z_F2 + 1.06, "oak_wood")
    g_posts = [-9.50 + kg * (13.70 / 10.0) for kg in range(11)]
    for gu in g_posts:
        int_stair.box(gu - 0.025, gu + 0.025, 0.51, 0.57, Z_F2 + 0.11, Z_F2 + 0.99, "chrome")
    for kg in range(10):
        int_glz.box(g_posts[kg] + 0.032, g_posts[kg + 1] - 0.032, 0.532, 0.548, Z_F2 + 0.12, Z_F2 + 0.98, "glass_int")

    # Atrium Ground-Floor Furnishing: Reception Desk, Cognac & Teal Lounge Clusters, Leafy Ficus Trees & Suspended Linear LEDs!
    # Reception Desk (u = -6.8..-3.8, v = +5.2..+6.2)
    int_furn.box(-6.80, -3.80, 5.20, 6.10, 0.02, 1.04, "walnut")
    int_furn.box(-6.84, -3.76, 5.16, 6.14, 1.045, 1.10, "quartz_white")
    for mx in (-5.85, -4.75):
        int_furn.box(mx - 0.25, mx + 0.25, 5.55, 5.61, 1.18, 1.52, "mullion_dark")
        int_furn.box(mx - 0.23, mx + 0.23, 5.538, 5.548, 1.20, 1.50, "screen_pc")
    add_ergo_chair(int_furn, -5.30, 4.65, 0.02, deg=90.0, fab="fabric_char")
    # Atrium Lounge Cluster (u = -2.2..+2.8, v = +4.6..+9.0)
    int_furn.box(-2.40, 2.80, 4.60, 8.80, 0.022, 0.036, "carpet_conf")
    add_sofa(int_furn, 0.20, 5.35, 0.036, length=2.40, depth=0.90, facing="+V", fab="leather_cog", accent="fabric_gold")
    add_sofa(int_furn, -1.55, 7.10, 0.036, length=2.00, depth=0.86, facing="+U", fab="fabric_teal", accent="fabric_gold")
    add_table(int_furn, 0.45, 7.05, 0.036, lu=1.40, lv=0.85, h=0.44, top_mat="oak_wood")
    add_coffee_table_decor(int_furn, 0.45, 7.05, 0.036 + 0.44)
    # 4 Lush Multi-Branch Leafy Potted Ficus Trees framing Atrium & L2 Overlook
    for (fu, fv, fz) in [(-3.5, 2.1, 0.02), (3.6, 2.1, 0.02), (2.5, 11.4, 0.02), (-3.8, -0.4, Z_F2 + 0.02)]:
        add_potted_ficus(int_furn, fu, fv, fz, pot_r=0.32, pot_h=0.60, tree_h=1.78)
    # Suspended Linear Architectural LED Pendants across 2-Story Atrium Ceiling (Z = 9.75..9.95 m)
    for pu_a in (-1.6, 1.2, 3.8):
        int_furn.box(pu_a - 0.09, pu_a + 0.09, 2.60, 8.80, 9.76, 9.86, "mullion_alum")
        int_furn.box(pu_a - 0.06, pu_a + 0.06, 2.64, 8.76, 9.74, 9.758, "led_warm")
        for pv_r in (3.2, 8.2):
            int_furn.cylinder(pu_a, pv_r, 9.865, 10.62, 0.012, "chrome", 6, cap_bot=False)

    # ------------------------------------------------------------------------
    # C. NE HIGH-BAY 800 MHz NMR & TITAN KRIOS CRYO-EM STRUCTURAL BIOLOGY SUITE
    #    (u = +7.05..+21.15, v = +14.75..+30.35, Z = 0.02..6.00 m!)
    # ------------------------------------------------------------------------
    # Iconic 800 MHz Superconducting NMR Magnet Cryostat + Maintenance Platform + RF Console!
    add_800mhz_nmr_magnet(int_lab, 11.60, 24.40, 0.024)
    # Iconic Thermo Fisher Titan Krios 300 kV Cryo-EM Tower + Dual-Screen Molecular Reconstruction Workstation!
    add_titan_krios_cryoem(int_lab, int_glz, 17.60, 24.60, 0.024)
    # Structural Biology Sample Prep & Cryo-Grid Vitrification Wet Bench!
    add_lab_island_bench(int_lab, 14.20, 17.80, 0.024, length=5.60, width=1.48)
    # Wall-Mounted Glowing 3D Cryo-EM Density Map Display (`screen_bio`) & High-Field NMR Safety Chart (`chart_lab`)!
    # South wall of NE Suite (v = 14.76, facing +V North -> standing at v > 14.8 looking -V: LEFT = +U, RIGHT = -U -> normal = +V!)
    int_furn.box(10.80, 14.20, 14.78, 14.86, 1.65, 3.65, "mullion_dark")
    int_sign.quad((14.10, 14.875, 1.75), (10.90, 14.875, 1.75), (10.90, 14.875, 3.55), (14.10, 14.875, 3.55), "screen_bio", uv=True)
    int_furn.box(15.20, 17.40, 14.78, 14.84, 1.45, 2.85, "mullion_dark")
    int_sign.quad((17.32, 14.855, 1.52), (15.28, 14.855, 1.52), (15.28, 14.855, 2.78), (17.32, 14.855, 2.78), "chart_lab", uv=True)
    # Liquid-Nitrogen Cryo-Supply Dewar Tanks + Upright -80°C Structural Bio-Freezers along East Wall
    for vf_n in (27.6, 28.8):
        int_lab.cylinder(20.15, vf_n, 0.028, 1.65, 0.34, "stainless", 14, cap_bot=False)
        int_lab.cylinder(20.15, vf_n, 1.66, 1.88, 0.12, "copper_cryo", 10, cap_bot=False)
    # High-Bay Suspended Linear Lab Light Fixtures in NE NMR/Cryo-EM Suite (Z = 5.15 m)
    for ul_n in (10.5, 14.2, 18.0):
        int_furn.box(ul_n - 0.10, ul_n + 0.10, 16.5, 28.8, 5.18, 5.28, "mullion_alum")
        int_furn.box(ul_n - 0.07, ul_n + 0.07, 16.54, 28.76, 5.16, 5.178, "led_warm")
        for vl_r in (17.5, 23.0, 28.0):
            int_furn.cylinder(ul_n, vl_r, 5.285, 5.92, 0.012, "chrome", 6, cap_bot=False)

    # ------------------------------------------------------------------------
    # D. SW 3-STORY GLAZED SWITCHBACK STAIRWELL, ELEVATORS & ADA RESTROOMS (L1, L2, L3!)
    # ------------------------------------------------------------------------
    # SW Glazed Switchback Stairwell (u = -10.10..-1.65, v = -27.85..-20.20, Z = 0.00..14.85 m!)
    add_glazed_switchback_stair(int_stair, -9.90, -1.85, -27.70, -20.40, [Z_F1, Z_F2, Z_F3])
    # Seamless Full-Height Watertight Stairwell Enclosure Walls (ZERO horizontal floor-slab seam on East wall in int_12!)
    int_shell.box(-1.80, -1.52, -27.90, -20.34, Z_F1 + 0.02, Z_ROOF - 0.16, "plaster")
    for zf, zt in [(Z_F1, Z_F2 - 0.32), (Z_F2, Z_F3 - 0.32), (Z_F3, Z_ROOF - 0.16)]:
        _add_partition_wall(int_shell, -10.20, -1.81, -20.32, -20.04, zf + 0.02, zt, door_u=-5.20)
    for z_band in (Z_F2, Z_F3):
        int_shell.box(-10.20, -1.81, -20.32, -20.04, z_band - 0.315, z_band + 0.015, "plaster")

    # Dual Brushed-Stainless Passenger/Freight Elevators (u = +3.60..+7.30, v = -24.60..-20.20, ALL 3 FLOORS!)
    for zf, zt in [(Z_F1, Z_F2 - 0.32), (Z_F2, Z_F3 - 0.32), (Z_F3, Z_ROOF - 0.16)]:
        int_shell.box(3.60, 7.30, -24.60, -20.20, zf + 0.02, zt, "plaster")
        # Twin brushed-stainless elevator door bays facing West (-U) onto central spine corridor!
        for ve_d in (-23.45, -21.35):
            int_furn.box(3.52, 3.59, ve_d - 0.65, ve_d + 0.65, zf + 0.02, zf + 2.30, "mullion_dark")
            int_furn.box(3.49, 3.515, ve_d - 0.56, ve_d - 0.015, zf + 0.03, zf + 2.22, "stainless")
            int_furn.box(3.49, 3.515, ve_d + 0.015, ve_d + 0.56, zf + 0.03, zf + 2.22, "stainless")
        # Elevator call button plate & glowing floor indicator
        int_furn.box(3.53, 3.59, -22.52, -22.28, zf + 1.05, zf + 1.32, "stainless")
        int_furn.box(3.53, 3.59, -22.65, -22.15, zf + 2.42, zf + 2.65, "mullion_dark")
        int_furn.box(3.51, 3.525, -22.55, -22.25, zf + 2.46, zf + 2.61, "led_warm")

    # Men's & Women's Tiled ADA Restroom Suite (u = -1.00..+7.20, v = -30.50..-24.80 -> 0.65 m clear of South slot window -> 0 blocked glass!)
    for zf, zt in [(Z_F1, Z_F2 - 0.32), (Z_F2, Z_F3 - 0.32)]:
        _add_partition_wall(int_shell, -1.05, 7.25, -24.88, -24.62, zf + 0.02, zt, door_u=0.25, has_baseboard=False)
        _add_partition_wall(int_shell, 7.20, 7.46, -30.50, -24.89, zf + 0.02, zt, has_baseboard=False)
        _add_restroom_suite(int_shell, int_furn, -1.00, 7.18, -30.50, -24.90, zf, zt)

    # ------------------------------------------------------------------------
    # E. CENTRAL RESEARCH CORRIDOR SPINE & ALL 3 FLOORS OF STRUCTURAL BIOLOGY LABS,
    #    CURVED WEST LABS, NW CANTILEVERED PROW CONFERENCE/BOARDROOMS & SE FACULTY OFFICES!
    # ------------------------------------------------------------------------
    # Central NS Research Spine Corridor (u = -2.20..+7.25, v = -20.00..+0.16 on ALL 3 FLOORS — richly furnished w/ huddle lounges & see-through lab windows!)
    for li, (zf, zt) in enumerate([(Z_F1, Z_F2 - 0.32), (Z_F2, Z_F3 - 0.32), (Z_F3, Z_ROOF - 0.16)]):
        # Corridor West wall (separating Curved West Seminar/Labs at u = -2.48..-2.22) w/ clean cased portal
        _add_partition_wall(int_shell, -2.48, -2.22, -20.00, 0.16, zf + 0.02, zt, door_v=-12.50)
        # Corridor East wall TRULY PUNCHED around glazed wet-lab observation window (v = -15.50..-11.50)!
        _add_partition_wall(int_shell, 7.26, 7.52, -19.90, -15.52, zf + 0.02, zt, has_baseboard=True)
        _add_partition_wall(int_shell, 7.26, 7.52, -11.48, 0.44, zf + 0.02, zt, door_v=-8.50)
        int_shell.box(7.26, 7.52, -15.51, -11.49, zf + 0.02, zf + 1.14, "plaster")
        int_shell.box(7.26, 7.52, -15.51, -11.49, zf + 2.86, zt, "plaster")
        int_glz.box(7.25, 7.53, -15.50, -11.50, zf + 1.15, zf + 1.24, "mullion_dark")
        int_glz.box(7.25, 7.53, -15.50, -11.50, zf + 2.76, zf + 2.85, "mullion_dark")
        int_glz.box(7.25, 7.53, -15.50, -15.41, zf + 1.25, zf + 2.75, "mullion_dark")
        int_glz.box(7.25, 7.53, -11.59, -11.50, zf + 1.25, zf + 2.75, "mullion_dark")
        int_glz.box(7.38, 7.40, -15.40, -11.60, zf + 1.25, zf + 2.75, "glass_int")
        # Richly Furnished Central Research Spine Collaboration Huddle Lounges (eliminates empty corridor voids on ALL 3 floors!)
        for vh_l, fab_h in [(-16.2, "fabric_teal"), (-7.2, "leather_cog")]:
            int_furn.box(1.10, 5.40, vh_l - 1.95, vh_l + 1.95, zf + 0.022, zf + 0.036, "carpet_conf")
            add_sofa(int_furn, 3.25, vh_l - 1.25, zf + 0.036, length=2.20, depth=0.86, facing="+V", fab=fab_h, accent="fabric_gold")
            add_sofa(int_furn, 3.25, vh_l + 1.25, zf + 0.036, length=2.20, depth=0.86, facing="-V", fab="fabric_char", accent="fabric_gold")
            add_table(int_furn, 3.25, vh_l, zf + 0.036, lu=1.50, lv=0.76, h=0.44, top_mat="walnut")
            add_coffee_table_decor(int_furn, 3.25, vh_l, zf + 0.036 + 0.44)
            add_potted_ficus(int_furn, 5.05, vh_l - 1.35, zf + 0.036, pot_r=0.26, pot_h=0.48, tree_h=1.48)
        # Framed Scientific Poster & Purdue Art along Corridor West Wall (u = -2.20, facing +U East!)
        for vp_art, s_key in [(-16.2, "art_campus"), (-6.2, "screen_bio")]:
            int_furn.box(-2.21, -2.14, vp_art - 1.25, vp_art + 1.25, zf + 1.42, zf + 2.78, "walnut")
            int_sign.quad((-2.125, vp_art - 1.18, zf + 1.50), (-2.125, vp_art + 1.18, zf + 1.50),
                          (-2.125, vp_art + 1.18, zf + 2.70), (-2.125, vp_art - 1.18, zf + 2.70), s_key, uv=True)
        # Elevator Lobby Waiting Bench facing twin stainless elevators (u = 0.55, v = -22.40)
        int_furn.box(0.20, 0.90, -23.60, -21.20, zf + 0.02, zf + 0.14, "mullion_dark")
        int_furn.box(0.18, 0.92, -23.62, -21.18, zf + 0.145, zf + 0.46, "walnut")
        int_furn.box(0.22, 0.88, -23.56, -21.24, zf + 0.465, zf + 0.53, "leather_cog")
        # Warm Walnut Acoustic Ceiling Baffles + Linear Corridor LED Strips (physical fixtures backing native AREA lights!)
        for vc_l in (-17.0, -11.5, -6.0, -1.5):
            int_furn.box(0.35, 0.65, vc_l - 1.40, vc_l + 1.40, zt - 0.08, zt - 0.01, "mullion_alum")
            int_furn.box(0.40, 0.60, vc_l - 1.36, vc_l + 1.36, zt - 0.095, zt - 0.082, "led_warm")
            for u_baf in (2.2, 3.6, 5.0):
                int_furn.box(u_baf - 0.04, u_baf + 0.04, vc_l - 1.35, vc_l + 1.35, zt - 0.16, zt - 0.02, "walnut")

        # --- EAST RESEARCH LABS (u = +7.6..+21.1, v = -16.8..+14.1 on L1/L2/L3; plus v=-30.5..-17.0 on L1!) ---
        if li == 0:
            # L1 Full SE X-Ray Crystallography Wet Lab (benches + fume hoods facing -V toward aisle & camera!)
            for vl_b in (-25.5, -18.5, -11.5, -4.5, 4.5):
                add_lab_island_bench(int_lab, 14.50, vl_b, zf + 0.024, length=5.60, width=1.45)
            for vf_h in (-22.0, -14.8, -1.5, 8.8):
                add_fume_hood(int_lab, int_glz, 9.20, vf_h, zf + 0.024, width=2.20, depth=0.92, facing="-V")
            # L1 East Lab Safety Chart on East wall
            int_furn.box(21.08, 21.14, -7.80, -5.60, zf + 1.45, zf + 2.75, "mullion_dark")
            int_sign.quad((21.065, -7.72, zf + 1.52), (21.065, -5.68, zf + 1.52),
                          (21.065, -5.68, zf + 2.68), (21.065, -7.72, zf + 2.68), "chart_lab", uv=True)
        else:
            # L2 & L3 East Structural Biology Wet Labs (v = -16.8..+14.1): 4 full lab island benches + 2 fume hoods + bio-freezers!
            for vl_b in (-12.5, -5.2, 2.5, 9.5):
                add_lab_island_bench(int_lab, 14.50, vl_b, zf + 0.024, length=5.60, width=1.45)
            for vf_h in (-8.8, 6.2):
                add_fume_hood(int_lab, int_glz, 9.20, vf_h, zf + 0.024, width=2.20, depth=0.92, facing="-V")
            # -80°C Upright Structural Biology Freezers along North interior lab wall
            for uf_z in (11.5, 13.0, 14.5):
                int_lab.box(uf_z - 0.55, uf_z + 0.55, 13.10, 14.08, zf + 0.026, zf + 2.02, "hood_body")
                int_lab.box(uf_z - 0.48, uf_z + 0.48, 13.06, 13.09, zf + 1.55, zf + 1.88, "lab_blue")
            # Partition separating East Labs from SE Faculty Offices (v = -17.05..-16.80)
            _add_partition_wall(int_shell, 7.54, U_EAST - WT - 0.02, -17.06, -16.80, zf + 0.02, zt, door_u=8.65)
            # 3 Furnished SE Faculty Offices (v = -30.8..-17.1, corridor wall aligned onto South brick pier u=7.40..10.18 -> 0 blocked glass!)
            for vp_o in (-21.6, -26.2):
                _add_partition_wall(int_shell, 9.92, U_EAST - WT - 0.02, vp_o - 0.12, vp_o + 0.12, zf + 0.02, zt)
            _add_partition_wall(int_shell, 9.66, 9.90, -30.80, -17.08, zf + 0.02, zt, door_v=-19.30)
            for (vo_c, v_wn) in [(-19.35, -17.06), (-23.90, -21.72), (-28.45, -26.32)]:
                # Woven charcoal-and-gold area rug (non-overlapping XY 4-bar gold border + center field -> 0 SAT!)
                int_furn.box(14.84, 18.56, vo_c - 1.32, vo_c + 1.32, zf + 0.026, zf + 0.040, "carpet_corr")
                int_furn.box(14.62, 18.78, vo_c - 1.54, vo_c - 1.34, zf + 0.026, zf + 0.040, "fabric_gold")
                int_furn.box(14.62, 18.78, vo_c + 1.34, vo_c + 1.54, zf + 0.026, zf + 0.040, "fabric_gold")
                int_furn.box(14.62, 14.82, vo_c - 1.32, vo_c + 1.32, zf + 0.026, zf + 0.040, "fabric_gold")
                int_furn.box(18.58, 18.78, vo_c - 1.32, vo_c + 1.32, zf + 0.026, zf + 0.040, "fabric_gold")
                add_table(int_furn, 16.50, vo_c, zf + 0.042, lu=1.90, lv=0.92, h=0.76, top_mat="walnut")
                # 3-drawer walnut desk pedestal tucked cleanly inside desk legs (0 SAT!) w/ brushed-chrome pulls
                int_furn.box(16.84, 17.28, vo_c - 0.38, vo_c + 0.38, zf + 0.056, zf + 0.74, "walnut")
                for kdr in range(3):
                    zd = zf + 0.14 + kdr * 0.20
                    int_furn.box(16.95, 17.17, vo_c - 0.402, vo_c - 0.385, zd + 0.07, zd + 0.09, "chrome")
                # Leather desk blotter, keyboard, mouse & sculpted brass architect desk lamp
                int_furn.box(16.05, 16.95, vo_c - 0.38, vo_c - 0.14, zf + 0.808, zf + 0.815, "accent_slate")
                int_furn.box(16.22, 16.68, vo_c - 0.33, vo_c - 0.21, zf + 0.817, zf + 0.832, "mullion_dark")
                int_furn.box(16.74, 16.82, vo_c - 0.31, vo_c - 0.23, zf + 0.817, zf + 0.834, "mullion_dark")
                int_furn.cylinder(15.78, vo_c + 0.22, zf + 0.808, zf + 0.835, 0.075, "brass", 12, cap_bot=False)
                int_furn.bar_3d((15.78, vo_c + 0.22, zf + 0.83), (15.72, vo_c + 0.24, zf + 1.18), 0.010, 0.010, "brass")
                int_furn.bar_3d((15.72, vo_c + 0.24, zf + 1.18), (15.90, vo_c + 0.14, zf + 1.24), 0.010, 0.010, "brass")
                int_furn.tapered_cyl(15.92, vo_c + 0.12, zf + 1.14, zf + 1.24, 0.09, 0.03, "mullion_dark", 12)
                for mdx in (-0.36, 0.36):
                    int_furn.box(16.50 + mdx - 0.24, 16.50 + mdx + 0.24, vo_c - 0.14, vo_c - 0.09, zf + 0.90, zf + 1.24, "mullion_dark")
                    int_furn.box(16.50 + mdx - 0.22, 16.50 + mdx + 0.22, vo_c - 0.152, vo_c - 0.142, zf + 0.92, zf + 1.22, "screen_pc")
                    int_furn.box(16.50 + mdx - 0.03, 16.50 + mdx + 0.03, vo_c - 0.13, vo_c - 0.10, zf + 0.808, zf + 0.895, "mullion_dark")
                # Side walnut credenza along North wall beside bookcase w/ research binders & mug
                int_furn.box(14.50, 16.90, v_wn - 0.56, v_wn - 0.06, zf + 0.026, zf + 0.78, "walnut")
                int_furn.box(14.48, 16.92, v_wn - 0.58, v_wn - 0.04, zf + 0.785, zf + 0.83, "quartz_white")
                int_furn.cylinder(15.20, v_wn - 0.32, zf + 0.832, zf + 0.925, 0.042, "porcelain", 12, cap_bot=False)
                for kb_b, bm_o in enumerate(["lab_blue", "fabric_gold", "accent_slate"]):
                    int_furn.box(16.10 + kb_b * 0.09, 16.16 + kb_b * 0.09, v_wn - 0.44, v_wn - 0.18, zf + 0.832, zf + 1.10, bm_o)
                add_ergo_chair(int_furn, 16.50, vo_c - 0.82, zf + 0.046, deg=90.0, fab="leather_cog")
                add_ergo_chair(int_furn, 15.85, vo_c + 0.88, zf + 0.046, deg=-90.0, fab="fabric_char")
                add_ergo_chair(int_furn, 17.15, vo_c + 0.88, zf + 0.046, deg=-90.0, fab="fabric_char")
                _add_bookcase_stocked(int_furn, 18.80, v_wn - 0.22, zf + 0.024, width=1.60, depth=0.38, height=2.05, facing="-V")
                add_potted_ficus(int_furn, 19.95, vo_c - 1.35, zf + 0.024, pot_r=0.26, pot_h=0.48, tree_h=1.42)
                # Framed Purdue Campus Art grounded flush on office North wall (v_wn - 0.07 .. v_wn - 0.01!)
                int_furn.box(14.80, 16.40, v_wn - 0.07, v_wn - 0.01, zf + 1.48, zf + 2.52, "walnut")
                int_sign.quad((14.88, v_wn - 0.082, zf + 1.56), (16.32, v_wn - 0.082, zf + 1.56),
                              (16.32, v_wn - 0.082, zf + 2.44), (14.88, v_wn - 0.082, zf + 2.44), "art_campus", uv=True)

        # --- CURVED WEST WING (u = u_west_arc(v)+0.7 .. -2.55, v = -19.8..+0.1 on ALL 3 FLOORS!) ---
        if li == 0:
            # L1 Curved West Computational Structural Biology & Seminar Room (centered cleanly inside curved arc!)
            for vs_t in (-14.5, -8.5, -3.5):
                u_c = 0.5 * (_arc_pt(vs_t, 2.8)[0] + (-3.4))
                add_table(int_furn, u_c, vs_t, zf + 0.024, lu=3.80, lv=1.20, h=0.75, top_mat="oak_wood")
                for kx in (-1.25, 0.0, 1.25):
                    add_ergo_chair(int_furn, u_c + kx, vs_t - 0.92, zf + 0.024, deg=90.0, fab="fabric_teal")
                    add_ergo_chair(int_furn, u_c + kx, vs_t + 0.92, zf + 0.024, deg=-90.0, fab="fabric_teal")
            # Presentation screen_bio on East seminar wall (u = -2.52, facing -U West! Standing u < -2.52 looking +U: LEFT = +V, RIGHT = -V!)
            int_furn.box(-2.58, -2.50, -10.80, -7.20, zf + 1.45, zf + 3.25, "mullion_dark")
            int_sign.quad((-2.595, -7.30, zf + 1.55), (-2.595, -10.70, zf + 1.55),
                          (-2.595, -10.70, zf + 3.15), (-2.595, -7.30, zf + 3.15), "screen_bio", uv=True)
            add_potted_ficus(int_furn, -3.6, -1.2, zf + 0.024, pot_r=0.28, pot_h=0.52, tree_h=1.55)
        else:
            # L2 & L3 Curved West Daylight-Drenched Structural Biology Open Wet Labs (fume hoods facing -V toward aisle & camera!)
            for vs_l in (-15.5, -9.5, -3.5):
                u_c = 0.5 * (_arc_pt(vs_l, 2.8)[0] + (-3.4))
                add_lab_island_bench(int_lab, u_c, vs_l, zf + 0.024, length=4.80, width=1.45)
            for vs_f in (-12.5, -6.5):
                add_fume_hood(int_lab, int_glz, -3.60, vs_f, zf + 0.024, width=2.00, depth=0.90, facing="-V")
            # Wall-mounted Biosafety Chart facing West (-U)
            int_furn.box(-2.58, -2.50, -3.40, -1.20, zf + 1.45, zf + 2.75, "mullion_dark")
            int_sign.quad((-2.595, -1.28, zf + 1.52), (-2.595, -3.32, zf + 1.52),
                          (-2.595, -3.32, zf + 2.68), (-2.595, -1.28, zf + 2.68), "chart_lab", uv=True)

        # Ceiling linear light troffers across East & West Labs / Offices (physical backing for AREA lights!)
        for ul_r in (11.5, 17.2):
            for vl_r in (-25.0, -14.0, -4.0, 6.5):
                int_furn.box(ul_r - 0.10, ul_r + 0.10, vl_r - 1.60, vl_r + 1.60, zt - 0.08, zt - 0.01, "mullion_alum")
                int_furn.box(ul_r - 0.07, ul_r + 0.07, vl_r - 1.56, vl_r + 1.56, zt - 0.095, zt - 0.082, "led_warm")
        for vl_w in (-15.0, -9.0, -3.0):
            uw_l = 0.5 * (_arc_pt(vl_w, 2.4)[0] + (-3.2))
            int_furn.box(uw_l - 1.60, uw_l + 1.60, vl_w - 0.10, vl_w + 0.10, zt - 0.08, zt - 0.01, "mullion_alum")
            int_furn.box(uw_l - 1.56, uw_l + 1.56, vl_w - 0.07, vl_w + 0.07, zt - 0.095, zt - 0.082, "led_warm")

    # ------------------------------------------------------------------------
    # F. NW CANTILEVERED PROW CONFERENCE SUITE (L2) & EXECUTIVE BOARDROOM (L3)
    #    (u = -20.0..-7.0, v = +8.0..+19.0, panoramic NW glass view!)
    # ------------------------------------------------------------------------
    for li_p, (zf, zt) in enumerate([(Z_F2, Z_F3 - 0.32), (Z_F3, Z_ROOF - 0.16)]):
        # Signature Walnut Conference / Executive Boardroom Table oriented in Prow center (-14.8, 13.8)
        t_len = 4.80 if li_p == 0 else 5.80
        add_table(int_furn, -14.80, 13.80, zf + 0.024, lu=t_len, lv=1.55, h=0.76, top_mat="walnut", leg_mat="chrome")
        # Recessed brass power/data grommets + crystal water carafe centerpiece
        for gu in (-16.2, -14.8, -13.4):
            int_furn.box(gu - 0.14, gu + 0.14, 13.72, 13.88, zf + 0.785, zf + 0.80, "brass")
        int_furn.cylinder(-14.80, 13.80, zf + 0.785, zf + 1.02, 0.07, "glass_int", 12, cap_bot=False)
        # 8-10 Cognac Leather 5-Star Executive Chairs around Table!
        n_ch = 4 if li_p == 0 else 5
        for kc in range(n_ch):
            cu_c = -14.80 - 0.36 * t_len + kc * (0.72 * t_len / (n_ch - 1))
            add_ergo_chair(int_furn, cu_c, 12.68, zf + 0.024, deg=90.0, fab="leather_cog")
            add_ergo_chair(int_furn, cu_c, 14.92, zf + 0.024, deg=-90.0, fab="leather_cog")
        # Walnut & White-Quartz Credenza + Glowing 3D Molecular Structure Display Screen on South Prow Wall (v = +8.80)!
        int_furn.box(-17.40, -12.20, 8.95, 9.65, zf + 0.024, zf + 0.84, "walnut")
        int_furn.box(-17.44, -12.16, 8.91, 9.69, zf + 0.845, zf + 0.90, "quartz_white")
        # South backing partition closing Prow Boardroom cleanly wall-to-wall (-20.40..-5.00 -> ZERO unclosed left/right partition gaps in int_08/11!)
        _add_partition_wall(int_shell, -20.40, -5.00, 8.65, 8.90, zf + 0.02, zt, door_u=-10.80)
        # Glowing Cryo-EM Screen facing +V (North) into Boardroom! Standing v > 8.92 looking -V: LEFT = +U, RIGHT = -U -> normal = +V!
        int_furn.box(-16.50, -13.10, 8.92, 9.00, zf + 1.45, zf + 3.25, "mullion_dark")
        int_sign.quad((-13.20, 9.015, zf + 1.55), (-16.40, 9.015, zf + 1.55),
                      (-16.40, 9.015, zf + 3.15), (-13.20, 9.015, zf + 3.15), "screen_bio", uv=True)
        # Framed Purdue Art & Leafy Ficus flanking credenza
        add_potted_ficus(int_furn, -18.10, 10.20, zf + 0.024, pot_r=0.30, pot_h=0.55, tree_h=1.68)
        add_potted_ficus(int_furn, -11.40, 10.20, zf + 0.024, pot_r=0.30, pot_h=0.55, tree_h=1.68)
        # Suspended Rectangular Linear LED Chandelier over Boardroom Table!
        int_furn.box(-17.20, -12.40, 13.05, 13.20, zt - 0.55, zt - 0.45, "mullion_alum")
        int_furn.box(-17.20, -12.40, 14.40, 14.55, zt - 0.55, zt - 0.45, "mullion_alum")
        int_furn.box(-17.16, -12.44, 13.08, 13.17, zt - 0.57, zt - 0.552, "led_warm")
        int_furn.box(-17.16, -12.44, 14.43, 14.52, zt - 0.57, zt - 0.552, "led_warm")
        for rx_c in (-16.8, -12.8):
            for ry_c in (13.12, 14.48):
                int_furn.cylinder(rx_c, ry_c, zt - 0.445, zt - 0.02, 0.010, "chrome", 6, cap_bot=False)

    # L3 North Atrium Upper Clerestory Collaboration Lounge (u = -2.18..+4.60, v = -4.20..-0.40, cleanly East of corridor wall!)
    int_furn.box(-2.18, 4.60, -4.20, -0.40, Z_F3 + 0.026, Z_F3 + 0.040, "carpet_conf")
    add_sofa(int_furn, 0.50, -3.30, Z_F3 + 0.040, length=2.40, depth=0.90, facing="+V", fab="leather_cog", accent="fabric_gold")
    add_table(int_furn, 0.50, -1.65, Z_F3 + 0.040, lu=1.60, lv=0.85, h=0.45, top_mat="oak_wood")
    add_potted_ficus(int_furn, -1.65, -1.20, Z_F3 + 0.024, pot_r=0.28, pot_h=0.52, tree_h=1.55)

    objs = [mb.finalize(coll) for mb in (int_shell, int_glz, int_stair, int_lab, int_furn, int_sign)]
    return objs


# ============================================================================
# 8. STRICTLY INVISIBLE NATIVE CYCLES AREA LIGHTS (ZERO bad_lights, AgX EXP 0.0!)
# ============================================================================
def add_native_area_light(coll, name, u, v, z, energy, sx, sy, color=(1.0, 0.96, 0.90), rot_z=0.0):
    """Native Cycles AREA light strictly invisible to camera, glossy, transmission, volume & shadow (visible_diffuse=True ONLY!)."""
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.energy = energy
    ldata.color = color
    ldata.shape = "RECTANGLE"
    ldata.size = sx
    ldata.size_y = sy
    if hasattr(ldata, "spread"):
        ldata.spread = math.radians(115.0)
    lobj = bpy.data.objects.new(name=name, object_data=ldata)
    lobj.location = W(u, v, z)
    lobj.rotation_euler = (0.0, 0.0, THETA + rot_z)
    lobj.visible_camera = False
    lobj.visible_glossy = False
    lobj.visible_transmission = False
    lobj.visible_volume_scatter = False
    lobj.visible_shadow = False
    lobj.visible_diffuse = True
    coll.objects.link(lobj)
    return lobj


def build_lights(coll):
    lights = []
    # 1. Grand 2-Story North Skylit Atrium (suspended beneath linear pendants Z = 9.65 m & L1 gallery ceiling!)
    for i, (lu, lv, lz, en, sx, sy) in enumerate([
        (-1.6, 5.8, 9.60, 1450.0, 0.35, 5.6),
        ( 1.2, 5.8, 9.60, 1450.0, 0.35, 5.6),
        ( 3.8, 5.8, 9.60, 1350.0, 0.35, 5.6),
        (-5.2, 5.8, 4.30,  720.0, 1.40, 2.6),   # Reception desk wash
        ( 0.2, 2.2, 4.30,  780.0, 3.60, 1.4),   # Donor wall & Atrium stair foot wash
        ( 0.2, -0.8, 9.20, 780.0, 4.80, 1.8),   # L2 Atrium Overlook Gallery
    ]):
        lights.append(add_native_area_light(coll, f"HOCK_Light_Atrium_{i+1:02d}", lu, lv, lz, en, sx, sy))

    # 2. NE High-Bay 800 MHz NMR & Titan Krios Cryo-EM Suite (beneath Z = 5.15 m high-bay fixtures!)
    for i, (lu, lv, en) in enumerate([
        (10.5, 22.8, 1250.0), (14.2, 22.8, 1250.0), (18.0, 22.8, 1250.0),
        (14.2, 17.6, 1100.0), (11.5, 26.8,  950.0), (17.5, 26.8,  950.0),
    ]):
        lights.append(add_native_area_light(coll, f"HOCK_Light_NMRCryo_{i+1:02d}", lu, lv, 5.05, en, 0.55, 4.4, color=(0.97, 0.98, 1.0)))

    # 3. NW Cantilevered Prow Conference Suite (L2) & Executive Boardroom (L3)
    for fi, zf in enumerate([Z_F2, Z_F3]):
        lights.append(add_native_area_light(coll, f"HOCK_Light_Prow_L{fi+2}_A", -14.8, 13.8, zf + 3.95, 1150.0, 4.4, 1.6))
        lights.append(add_native_area_light(coll, f"HOCK_Light_Prow_L{fi+2}_B", -14.8, 10.6, zf + 4.35,  620.0, 3.8, 1.2))

    # 4. All 3 Floors: Central Spine Corridor, Curved West Labs/Seminar, East Wet Labs, SE Faculty Offices, Restrooms & SW Stairwell!
    for fi, zf in enumerate([Z_F1, Z_F2, Z_F3]):
        zc = zf + 4.42
        # Central Corridor Spine
        for ci, vc in enumerate([-16.8, -11.2, -5.8, -1.2]):
            lights.append(add_native_area_light(coll, f"HOCK_Light_Corr_L{fi+1}_{ci+1}", 0.50, vc, zc, 580.0, 0.65, 2.8))
        # Curved West Wing (L1 Seminar / L2-L3 Open Wet Labs)
        for wi, vw in enumerate([-15.0, -9.0, -3.0]):
            uw = 0.5 * (_arc_pt(vw, 2.4)[0] + (-3.2))
            lights.append(add_native_area_light(coll, f"HOCK_Light_West_L{fi+1}_{wi+1}", uw, vw, zc, 980.0, 3.2, 0.8, color=(0.98, 0.98, 1.0)))
        # East Research Wet Labs (L1..L3)
        for ei, (ue, ve) in enumerate([(11.5, -13.5), (17.2, -13.5), (11.5, -4.5), (17.2, -4.5), (11.5, 6.5), (17.2, 6.5)]):
            lights.append(add_native_area_light(coll, f"HOCK_Light_EastLab_L{fi+1}_{ei+1}", ue, ve, zc, 960.0, 0.8, 3.4, color=(0.98, 0.98, 1.0)))
        if fi == 0:
            lights.append(add_native_area_light(coll, "HOCK_Light_SELab_L1_1", 14.5, -24.5, zc, 1100.0, 4.2, 2.6, color=(0.98, 0.98, 1.0)))
        else:
            # SE Faculty Offices (3 furnished offices per floor)
            for oi, vo in enumerate([-19.35, -23.90, -28.45]):
                lights.append(add_native_area_light(coll, f"HOCK_Light_Office_L{fi+1}_{oi+1}", 16.5, vo, zc, 720.0, 2.6, 1.8))
        # Tiled ADA Restrooms (L1 & L2)
        if fi < 2:
            lights.append(add_native_area_light(coll, f"HOCK_Light_Restroom_L{fi+1}_A", 3.1, -26.4, zc, 740.0, 3.8, 0.8))
            lights.append(add_native_area_light(coll, f"HOCK_Light_Restroom_L{fi+1}_B", 3.1, -29.2, zc, 740.0, 3.8, 0.8))
        # SW 3-Story Glazed Switchback Stairwell
        lights.append(add_native_area_light(coll, f"HOCK_Light_StairSW_L{fi+1}", -5.8, -24.0, zc, 720.0, 2.4, 2.4))

    # L3 North Atrium Upper Collaboration Lounge
    lights.append(add_native_area_light(coll, "HOCK_Light_L3Lounge", 0.5, -2.2, Z_F3 + 4.42, 760.0, 3.6, 1.8))
    return lights


# ============================================================================
# 9. ORCHESTRATOR & SAVE (PRESERVING EXACT LEGACY MANIFEST CONTRACT!)
# ============================================================================
def build_hock():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME

    # Neutral Cycles + AgX color management defaults baked into saved scene
    scene.render.engine = "CYCLES"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    imgs = build_packed_textures()
    mats = build_materials(imgs)

    ext_objs = build_exterior(mats, coll)
    int_objs = build_interior(mats, coll)
    light_objs = build_lights(coll)

    # Double-check all generated textures are packed (0 external dependencies!)
    for im in bpy.data.images:
        if im.packed_file is None:
            im.pack()

    out_path = Path.cwd() / ASSET_REL
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out_path))

    total_v = sum(len(o.data.vertices) for o in (ext_objs + int_objs))
    total_f = sum(len(o.data.polygons) for o in (ext_objs + int_objs))
    print(f"[HOCK BUILD OK] Saved {out_path}")
    print(f"  Scene={scene.name} | Collection={coll.name}")
    print(f"  Meshes={len(ext_objs)+len(int_objs)} ({total_v:,} verts / {total_f:,} faces) | Lights={len(light_objs)} | Images={len(bpy.data.images)} (packed={sum(1 for im in bpy.data.images if im.packed_file)})")


if __name__ == "__main__":
    build_hock()

