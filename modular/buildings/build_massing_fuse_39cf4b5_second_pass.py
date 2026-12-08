"""
Second-Pass Museum-Grade Rebuild of Rank 121: FUSE (720 Northwestern Ave, West Lafayette, IN 47906)
Stable ID: massing_fuse_39cf4b5
Asset: modular/buildings/massing_fuse_39cf4b5.blend
Manifest Contract:
  - Scene: Building_massing_fuse_39cf4b5
  - Collection: Asset_massing_fuse_39cf4b5
  - Coordinates: Campus world space (identity transform), centered (-65.8130, 602.6474),
    rotated +0.6145 deg CCW matching exact 58-vertex OSM Way 256639574 + Indiana 2018 3DEP LiDAR.
  - 7 total levels: B2 (-6.30 m), B1 (-3.15 m), L1 (0.00..5.75 m retail/leasing/fitness podium),
    L2 (5.75 m + East Amenity Courtyard + West Mech Court), L3 (9.05 m), L4 (12.35 m),
    L5 (15.65..19.20 m silver-panel attic), SW FUSE corner tower (21.10 m), SE penthouse (24.65 m).
  - Zero FONT objects, zero cameras, zero external files/images, 0 bad visible lights,
    triple-zero geometry gate (0 diff-mat SAT / 0 same-mat SAT <= 6.0 mm, 0 blocked exterior glazing).
"""

import bpy
import bmesh
import math
import json
from pathlib import Path
from mathutils import Vector

# ============================================================================
# 1. EXACT GEODETIC CONSTANTS (OSM Way 256639574 + 2018 3DEP LiDAR NDHM)
# ============================================================================
ASSET_REL = Path("modular/buildings/massing_fuse_39cf4b5.blend")
SCENE_NAME = "Building_massing_fuse_39cf4b5"
COLL_NAME = "Asset_massing_fuse_39cf4b5"

CX = -65.8130
CY = 602.6474
THETA = math.radians(0.6145)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

def W(u, v, z):
    """Transform local FUSE (U=East, V=North, Z=Up) to exact campus world XYZ."""
    return (CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z)

# Exact outer perimeter envelope (U in [-40.80, +40.90], V in [-40.85, +40.95])
U0, U1 = -40.75, 40.88
V0, V1 = -40.82, 40.88
WT = 0.44  # Exterior structural wall thickness

# Exact vertical datum levels (matching 2018 3DEP LiDAR NDHM!)
Z_B2 = -6.30
Z_B1 = -3.15
Z_F1 = 0.00
Z_F2 = 5.75   # Courtyard podium deck (LiDAR 5.74-5.80 m!)
Z_F3 = 9.05
Z_F4 = 12.35
Z_F5 = 15.65
Z_ROOF = 19.20    # Flat TPO roof membrane (LiDAR 19.15-19.25 m!)
Z_PARA = 20.05    # Perimeter parapet coping (LiDAR 20.0-20.1 m!)
Z_TOWER = 21.10   # Iconic SW Silver FUSE Corner Tower crown (LiDAR 20.6-21.1 m!)
Z_PENT = 24.65    # SE Rooftop Mechanical / Elevator Penthouse (LiDAR 24.65-24.74 m!)

# Exact Dual Parallel N-S Interior Courtyards (verified from Esri z20 & 2018 3DEP LiDAR!)
# West Mechanical Courtyard: U in [-20.0, -7.6], V in [-20.4, +24.4]
WC_U0, WC_U1, WC_V0, WC_V1 = -20.00, -7.60, -20.40, 24.40
# East Landscaped Resident Amenity Courtyard: U in [+8.4, +21.4], V in [-20.4, +24.4]
EC_U0, EC_U1, EC_V0, EC_V1 = 8.40, 21.40, -20.40, 24.40

# Iconic SW Silver FUSE Corner Tower bounds (cleanly clear of South slot S4=-34.10 & gives spacious unobstructed SW corner suite!)
TW_U0, TW_U1 = -40.45, -34.18
TW_V0, TW_V1 = -40.60, -32.85

# Exact perimeter recessed dark-brown slots (matching OSM Way 256639574!)
NORTH_SLOTS = [(-26.86, -24.26, 39.15), (-2.74, -0.54, 38.75), (17.50, 20.46, 38.95)]
EAST_SLOTS  = [(11.36, 14.62, 39.26), (-23.75, -20.21, 39.15)]
SOUTH_SLOTS = [(24.70, 28.10, -39.03), (-3.45, -0.64, -39.45), (-19.27, -16.94, -39.50), (-34.10, -32.89, -38.35)]
WEST_SLOTS  = [(-32.70, -31.24, -38.45), (-18.09, -15.04, -39.00), (-5.45, -2.37, -38.98), (17.17, 19.83, -39.05)]


# ============================================================================
# 2. SELF-CONTAINED PACKED RGBA TRUETYPE TEXTURE GENERATORS (0 EXTERNAL IMAGES!)
# ============================================================================
import ctypes
from ctypes import wintypes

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

def _srgb_to_lin(c):
    return ((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92

def _lin_to_srgb255(c):
    c = max(0.0, min(1.0, c))
    s = 1.055 * (c ** (1.0 / 2.4)) - 0.055 if c > 0.0031308 else 12.92 * c
    return int(round(s * 255.0))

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

def fill_heart(buf, w, h, cx_px, cy_px, size, col):
    """Crisp antialiased vector CVS heart mark."""
    r, g, b, _ = col
    rad = int(size * 1.35)
    for py in range(max(0, cy_px - rad), min(h, cy_px + rad)):
        ny = (py - cy_px) / float(size)
        for px in range(max(0, cx_px - rad), min(w, cx_px + rad)):
            nx = (px - cx_px) / float(size)
            # Classic smooth algebraic heart curve (x^2 + y^2 - 1)^3 - x^2*y^3 <= 0
            u = nx * 1.15
            v = ny * 1.15 + 0.12
            val = (u*u + v*v - 1.0)**3 - (u*u) * (v**3)
            if val <= 0.0:
                idx = (py * w + px) * 4
                buf[idx] = r; buf[idx+1] = g; buf[idx+2] = b; buf[idx+3] = 1.0

def draw_aa_line(buf, w, h, p0, p1, thick, col):
    """Smooth antialiased capsule line segment for crisp logos & isometric cube."""
    x0, y0 = float(p0[0]), float(p0[1])
    x1, y1 = float(p1[0]), float(p1[1])
    dx, dy = x1 - x0, y1 - y0
    l2 = dx * dx + dy * dy
    if l2 < 1e-6:
        return
    r, g, b, _ = col
    pad = int(thick + 2)
    xa, xb = max(0, int(min(x0, x1)) - pad), min(w, int(max(x0, x1)) + pad + 1)
    ya, yb = max(0, int(min(y0, y1)) - pad), min(h, int(max(y0, y1)) + pad + 1)
    for py in range(ya, yb):
        for px in range(xa, xb):
            t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / l2))
            qx, qy = x0 + t * dx, y0 + t * dy
            dist = math.hypot(px - qx, py - qy)
            if dist <= thick + 1.0:
                alpha = max(0.0, min(1.0, thick + 0.6 - dist))
                idx = (py * w + px) * 4
                buf[idx]   = buf[idx]   * (1.0 - alpha) + r * alpha
                buf[idx+1] = buf[idx+1] * (1.0 - alpha) + g * alpha
                buf[idx+2] = buf[idx+2] * (1.0 - alpha) + b * alpha

def draw_fuse_cube(buf, w, h, cx_px, cy_px, rad, col):
    """Crisp antialiased FUSE isometric wireframe orange cube emblem."""
    pts = [
        (cx_px, cy_px + rad),
        (cx_px + rad * 0.866, cy_px + rad * 0.5),
        (cx_px + rad * 0.866, cy_px - rad * 0.5),
        (cx_px, cy_px - rad),
        (cx_px - rad * 0.866, cy_px - rad * 0.5),
        (cx_px - rad * 0.866, cy_px + rad * 0.5),
    ]
    c_pt = (cx_px, cy_px)
    edges = [(0,1),(1,2),(2,3),(3,4),(4,5),(5,0),(0,c_pt),(2,c_pt),(4,c_pt)]
    thick = max(4.5, rad * 0.11)
    for a, b in edges:
        pa = pts[a] if isinstance(a, int) else a
        pb = pts[b] if isinstance(b, int) else b
        draw_aa_line(buf, w, h, pa, pb, thick, col)

def draw_truetype_text(buf, w, h, text, cx_px, cy_px, px_height, col, font_name="Arial", weight=700):
    """Render razor-sharp 2x-supersampled antialiased TrueType text via Windows GDI directly into RGBA buffer!"""
    gdi32 = ctypes.windll.gdi32
    user32 = ctypes.windll.user32
    gdi32.CreateCompatibleDC.argtypes = [ctypes.c_void_p]
    gdi32.CreateCompatibleDC.restype = ctypes.c_void_p
    gdi32.CreateDIBSection.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT, ctypes.POINTER(ctypes.c_void_p), ctypes.c_void_p, wintypes.DWORD]
    gdi32.CreateDIBSection.restype = ctypes.c_void_p
    gdi32.SelectObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    gdi32.SelectObject.restype = ctypes.c_void_p
    gdi32.DeleteObject.argtypes = [ctypes.c_void_p]
    gdi32.DeleteDC.argtypes = [ctypes.c_void_p]
    gdi32.SetBkMode.argtypes = [ctypes.c_void_p, ctypes.c_int]
    gdi32.SetTextColor.argtypes = [ctypes.c_void_p, wintypes.DWORD]
    gdi32.CreateFontW.argtypes = [ctypes.c_int]*9 + [wintypes.DWORD]*4 + [wintypes.LPCWSTR]
    gdi32.CreateFontW.restype = ctypes.c_void_p
    user32.DrawTextW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR, ctypes.c_int, ctypes.POINTER(_RECT), wintypes.UINT]
    user32.DrawTextW.restype = ctypes.c_int

    ss = 2
    sw, sh = w * ss, h * ss
    hdc = gdi32.CreateCompatibleDC(None)
    bmi = _BITMAPINFO()
    bmi.bmiHeader.biSize = ctypes.sizeof(_BITMAPINFOHEADER)
    bmi.bmiHeader.biWidth = sw
    bmi.bmiHeader.biHeight = -sh  # top-down DIB
    bmi.bmiHeader.biPlanes = 1
    bmi.bmiHeader.biBitCount = 32
    bmi.bmiHeader.biCompression = 0
    bits = ctypes.c_void_p()
    hbmp = gdi32.CreateDIBSection(hdc, ctypes.byref(bmi), 0, ctypes.byref(bits), None, 0)
    old_bmp = gdi32.SelectObject(hdc, hbmp)
    ctypes.memset(bits, 0, sw * sh * 4)

    # Quality=4 (ANTIALIASED_QUALITY) for crisp grayscale mask on black canvas
    hfont = gdi32.CreateFontW(-int(px_height * ss), 0, 0, 0, weight, 0, 0, 0, 1, 0, 0, 4, 0, font_name)
    old_font = gdi32.SelectObject(hdc, hfont)
    gdi32.SetBkMode(hdc, 1)  # TRANSPARENT
    gdi32.SetTextColor(hdc, 0x00FFFFFF)

    # Measure text bounding box first so centering is exact
    rc = _RECT(0, 0, sw, sh)
    user32.DrawTextW(hdc, text, -1, ctypes.byref(rc), 0x00000400 | 0x00000020)  # DT_CALCRECT | DT_SINGLELINE
    tw_s = rc.right - rc.left
    th_s = rc.bottom - rc.top
    # Convert Blender bottom-up cy_px -> top-down GDI Y
    gdi_cy = (h - cy_px) * ss
    gdi_cx = cx_px * ss
    rc_draw = _RECT(int(gdi_cx - tw_s * 0.5), int(gdi_cy - th_s * 0.5),
                    int(gdi_cx + tw_s * 0.5) + 4, int(gdi_cy + th_s * 0.5) + 4)
    user32.DrawTextW(hdc, text, -1, ctypes.byref(rc_draw), 0x00000020 | 0x00000100)  # DT_SINGLELINE | DT_NOCLIP

    raw = (ctypes.c_ubyte * (sw * sh * 4)).from_address(bits.value)
    r, g, b, _ = col
    px0 = max(0, rc_draw.left // ss - 2)
    px1 = min(w, rc_draw.right // ss + 2)
    py_top = max(0, rc_draw.top // ss - 2)
    py_bot = min(h, rc_draw.bottom // ss + 2)
    for ty in range(py_top, py_bot):
        by = h - 1 - ty  # flip back to Blender bottom-up Y!
        r0 = (ty * 2) * sw * 4
        r1 = (ty * 2 + 1) * sw * 4
        brow = by * w * 4
        for tx in range(px0, px1):
            c0 = tx * 8
            # 2x2 box downsample average from green channel (identical to R,B since white on black)
            cov = (raw[r0 + c0 + 1] + raw[r0 + c0 + 5] + raw[r1 + c0 + 1] + raw[r1 + c0 + 5]) / 1020.0
            if cov > 0.004:
                idx = brow + tx * 4
                buf[idx]   = buf[idx]   * (1.0 - cov) + r * cov
                buf[idx+1] = buf[idx+1] * (1.0 - cov) + g * cov
                buf[idx+2] = buf[idx+2] * (1.0 - cov) + b * cov

    gdi32.SelectObject(hdc, old_font)
    gdi32.SelectObject(hdc, old_bmp)
    gdi32.DeleteObject(hfont)
    gdi32.DeleteObject(hbmp)
    gdi32.DeleteDC(hdc)

def pack_image(name, w, h, buf):
    img = bpy.data.images.new(name=name, width=w, height=h, alpha=True)
    img.pixels.foreach_set(buf)
    img.pack()
    return img

def build_packed_textures():
    """Generate 13 crisp TrueType self-contained packed RGBA signage, branding & interior graphics."""
    imgs = {}
    # 1. Iconic SW Tower Crown Sign: Bold burnt-orange wireframe cube + crisp charcoal TrueType FUSE on seamless silver panel!
    w, h = 1024, 320
    b = make_canvas(w, h, (0.64, 0.68, 0.72, 1.0))  # Matches SW Alucobond silver tower seamlessly (zero dark sticker border!)
    draw_fuse_cube(b, w, h, 215, 162, 96, (0.90, 0.22, 0.01, 1.0))
    draw_truetype_text(b, w, h, "FUSE", 635, 160, 182, (0.04, 0.05, 0.06, 1.0), "Segoe UI", weight=800)
    imgs["sign_fuse_tower"] = pack_image("FUSE_Packed_TowerSign", w, h, b)

    # 2. CVS pharmacy fascia sign (red heart + crisp bold TrueType on seamless charcoal zinc!)
    w, h = 1024, 220
    b = make_canvas(w, h, (0.11, 0.125, 0.14, 1.0))
    fill_heart(b, w, h, 118, 112, 46, (0.86, 0.06, 0.08, 1.0))
    draw_truetype_text(b, w, h, "CVS pharmacy", 575, 110, 106, (0.88, 0.07, 0.09, 1.0), "Arial", weight=800)
    imgs["sign_cvs"] = pack_image("FUSE_Packed_Sign_CVS", w, h, b)

    # 3. University Book Store (warm Purdue gold TrueType on seamless charcoal zinc!)
    w, h = 1024, 220
    b = make_canvas(w, h, (0.11, 0.125, 0.14, 1.0))
    draw_truetype_text(b, w, h, "university book store", 512, 110, 78, (0.86, 0.70, 0.26, 1.0), "Segoe UI", weight=700)
    imgs["sign_ubs"] = pack_image("FUSE_Packed_Sign_UBS", w, h, b)

    # 4. SUBWAY fascia sign (crisp green lozenge + bold yellow/white TrueType on charcoal zinc!)
    w, h = 768, 220
    b = make_canvas(w, h, (0.11, 0.125, 0.14, 1.0))
    fill_rect(b, w, h, 96, 44, 672, 176, (0.03, 0.36, 0.14, 1.0))
    draw_truetype_text(b, w, h, "SUB", 252, 110, 108, (0.98, 0.84, 0.08, 1.0), "Arial", weight=900)
    draw_truetype_text(b, w, h, "WAY", 502, 110, 108, (0.97, 0.98, 0.97, 1.0), "Arial", weight=900)
    imgs["sign_subway"] = pack_image("FUSE_Packed_Sign_Subway", w, h, b)

    # 5. JIMMY JOHN'S fascia sign (crisp bold white TrueType on charcoal zinc!)
    w, h = 768, 220
    b = make_canvas(w, h, (0.11, 0.125, 0.14, 1.0))
    draw_truetype_text(b, w, h, "JIMMY JOHN'S", 384, 110, 88, (0.96, 0.96, 0.95, 1.0), "Arial", weight=800)
    imgs["sign_jj"] = pack_image("FUSE_Packed_Sign_JimmyJohns", w, h, b)

    # 6. RESIDENTIAL PARKING fascia sign (crisp dark charcoal TrueType on brushed silver!)
    w, h = 1024, 220
    b = make_canvas(w, h, (0.48, 0.50, 0.53, 1.0))
    draw_truetype_text(b, w, h, "RESIDENTIAL PARKING", 512, 110, 74, (0.07, 0.08, 0.09, 1.0), "Arial", weight=800)
    imgs["sign_res_park"] = pack_image("FUSE_Packed_Sign_ResPark", w, h, b)

    # 7. RETAIL PARKING fascia sign
    w, h = 1024, 220
    b = make_canvas(w, h, (0.48, 0.50, 0.53, 1.0))
    draw_truetype_text(b, w, h, "RETAIL PARKING", 512, 110, 86, (0.07, 0.08, 0.09, 1.0), "Arial", weight=800)
    imgs["sign_ret_park"] = pack_image("FUSE_Packed_Sign_RetPark", w, h, b)

    # 8. EXIT ONLY / DO NOT ENTER portal fascia sign
    w, h = 768, 220
    b = make_canvas(w, h, (0.22, 0.24, 0.26, 1.0))
    draw_truetype_text(b, w, h, "EXIT ONLY", 384, 150, 76, (0.96, 0.96, 0.96, 1.0), "Arial", weight=800)
    draw_truetype_text(b, w, h, "DO NOT ENTER", 384, 68, 60, (0.95, 0.22, 0.18, 1.0), "Arial", weight=800)
    imgs["sign_exit_only"] = pack_image("FUSE_Packed_Sign_ExitOnly", w, h, b)

    # 9. Lobby Interior FUSE Feature Wall Brand Plaque (dark walnut + orange cube + warm gold TrueType)
    w, h = 1024, 420
    b = make_canvas(w, h, (0.12, 0.09, 0.07, 1.0))
    fill_rect(b, w, h, 28, 24, w-28, 34, (0.86, 0.34, 0.08, 1.0))
    fill_rect(b, w, h, 28, h-34, w-28, h-24, (0.86, 0.34, 0.08, 1.0))
    draw_fuse_cube(b, w, h, 225, 248, 86, (0.90, 0.36, 0.08, 1.0))
    draw_truetype_text(b, w, h, "FUSE", 610, 250, 174, (0.96, 0.95, 0.92, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "720 NORTHWESTERN AVE  |  WEST LAFAYETTE", 512, 86, 36, (0.86, 0.72, 0.34, 1.0), "Segoe UI", weight=700)
    imgs["sign_lobby"] = pack_image("FUSE_Packed_LobbyPlaque", w, h, b)

    # 10. Modern Geometric Campus & Athletic Wall Art (Purdue Gold, Slate & Burnt Orange)
    w, h = 768, 512
    b = make_canvas(w, h, (0.92, 0.90, 0.86, 1.0))
    fill_rect(b, w, h, 36, 36, 360, 476, (0.12, 0.15, 0.19, 1.0))
    fill_rect(b, w, h, 390, 220, 732, 476, (0.82, 0.32, 0.08, 1.0))
    fill_rect(b, w, h, 390, 36, 732, 195, (0.78, 0.64, 0.24, 1.0))
    fill_rect(b, w, h, 96, 140, 290, 360, (0.92, 0.90, 0.86, 1.0))
    draw_fuse_cube(b, w, h, 193, 250, 62, (0.84, 0.32, 0.08, 1.0))
    draw_truetype_text(b, w, h, "BOILER UP", 561, 115, 54, (0.10, 0.11, 0.12, 1.0), "Arial", weight=800)
    draw_truetype_text(b, w, h, "PURDUE", 561, 348, 58, (0.96, 0.95, 0.92, 1.0), "Segoe UI", weight=700)
    imgs["art_modern"] = pack_image("FUSE_Packed_ModernArt", w, h, b)

    # 11. CVS Interior Pharmacy Header Sign
    w, h = 768, 180
    b = make_canvas(w, h, (0.82, 0.06, 0.08, 1.0))
    draw_truetype_text(b, w, h, "PHARMACY   |   PICK-UP & DROP-OFF", 384, 90, 42, (0.98, 0.98, 0.98, 1.0), "Arial", weight=800)
    imgs["sign_pharmacy_int"] = pack_image("FUSE_Packed_CVSPharmacyInt", w, h, b)

    # 12. Subway Interior Backlit Menu Board
    w, h = 768, 256
    b = make_canvas(w, h, (0.04, 0.26, 0.11, 1.0))
    fill_rect(b, w, h, 20, 190, 748, 240, (0.96, 0.82, 0.08, 1.0))
    draw_truetype_text(b, w, h, "SUBWAY  FRESH  MENU", 384, 215, 36, (0.04, 0.22, 0.09, 1.0), "Arial", weight=800)
    draw_truetype_text(b, w, h, "FOOTLONGS   6-INCH   WRAPS   SALADS", 384, 132, 32, (0.96, 0.97, 0.95, 1.0), "Arial", weight=700)
    draw_truetype_text(b, w, h, "ITALIAN BMT  |  TURKEY  |  TERIYAKI  |  VEGGIE", 384, 62, 26, (0.86, 0.92, 0.84, 1.0), "Arial", weight=600)
    imgs["sign_menu_subway"] = pack_image("FUSE_Packed_MenuSubway", w, h, b)

    # 13. Jimmy John's Interior Backlit Menu Board
    w, h = 768, 256
    b = make_canvas(w, h, (0.10, 0.10, 0.11, 1.0))
    fill_rect(b, w, h, 20, 190, 748, 240, (0.82, 0.08, 0.10, 1.0))
    draw_truetype_text(b, w, h, "JIMMY JOHN'S  GOURMET  SANDWICHES", 384, 215, 32, (0.98, 0.98, 0.98, 1.0), "Arial", weight=800)
    draw_truetype_text(b, w, h, "ORIGINALS   FAVORITES   PLAIN SLIMS   UNWICH", 384, 132, 28, (0.96, 0.95, 0.92, 1.0), "Arial", weight=700)
    draw_truetype_text(b, w, h, "PEPE  |  BIG JOHN  |  VITO  |  GARGANUAN  |  CHIPS", 384, 62, 25, (0.88, 0.84, 0.78, 1.0), "Arial", weight=600)
    imgs["sign_menu_jj"] = pack_image("FUSE_Packed_MenuJJ", w, h, b)

    return imgs


# ============================================================================
# 3. PROCEDURAL PBR MATERIALS LIBRARY (NON-TIR THIN-SHEET GLAZING!)
# ============================================================================
def build_materials(imgs):
    mats = {}
    def add_pbr(key, name, col, rough=0.65, metal=0.0, noise_scale=0.0, noise_amp=0.0, bump=0.0, emit=None, emit_s=0.0, spec=0.5):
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
                mix = nt.nodes.new("ShaderNodeMix")
                mix.data_type = "RGBA"
                mix.inputs["Factor"].default_value = noise_amp
                mix.inputs["A"].default_value = (*col, 1.0)
                mix.inputs["B"].default_value = (col[0]*0.72, col[1]*0.72, col[2]*0.72, 1.0)
                nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
                nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
            if bump > 0.0:
                bp = nt.nodes.new("ShaderNodeBump")
                bp.inputs["Strength"].default_value = bump
                nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
                nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        mats[key] = m

    def add_brick(key, name, c1, c2, mortar, scale=4.2, rough=0.86, bw=0.45, rh=0.14, ms=0.015, offset=0.5, metal=0.0, spec=0.14, bump_s=0.30):
        """True horizontal-coursed 3D brick / CMU / composite-panel shader (maps X+Y -> U and Z -> V)."""
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes.get("Principled BSDF")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        add_xy = nt.nodes.new("ShaderNodeMath")
        add_xy.operation = "ADD"
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        nt.links.new(sep.outputs["X"], add_xy.inputs[0])
        nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
        nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
        nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
        bk = nt.nodes.new("ShaderNodeTexBrick")
        bk.offset = offset
        bk.inputs["Scale"].default_value = scale
        bk.inputs["Brick Width"].default_value = bw
        bk.inputs["Row Height"].default_value = rh
        bk.inputs["Mortar Size"].default_value = ms
        bk.inputs["Mortar Smooth"].default_value = 0.05
        bk.inputs["Color1"].default_value = (*c1, 1.0)
        bk.inputs["Color2"].default_value = (*c2, 1.0)
        bk.inputs["Mortar"].default_value = (*mortar, 1.0)
        nt.links.new(comb.outputs["Vector"], bk.inputs["Vector"])
        nt.links.new(bk.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        if "Specular IOR Level" in bs.inputs:
            bs.inputs["Specular IOR Level"].default_value = spec
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump_s
        nt.links.new(bk.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        mats[key] = m

    def add_glass(key, name, tint=(0.76, 0.86, 0.92), refl=0.14):
        """Thin-sheet architectural glazing (Transparent + Glossy Fresnel, ZERO TIR!)."""
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        tr.inputs["Color"].default_value = (*tint, 1.0)
        gl = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Color"].default_value = (0.94, 0.97, 1.0, 1.0)
        gl.inputs["Roughness"].default_value = 0.04
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = refl
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lw.outputs["Fresnel"], mx.inputs["Fac"])
        nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
        nt.links.new(gl.outputs["BSDF"], mx.inputs[2])
        nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
        mats[key] = m

    def add_img_mat(key, name, img, rough=0.36, metal=0.14, emit_s=0.0):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes.get("Principled BSDF")
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = img
        tx.extension = "CLIP"
        nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        if emit_s > 0.0:
            nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"])
            bs.inputs["Emission Strength"].default_value = emit_s
        mats[key] = m

    # Exterior Architectural Materials (EXT-2: deep Purdue dark-terracotta brick, warm tan split-face CMU, Alucobond panel reveal grid & standing-seam zinc!)
    add_brick("brick_red",   "FUSE_Brick_RedBrown",     (0.095, 0.018, 0.009), (0.052, 0.010, 0.005), (0.15, 0.135, 0.12), scale=3.6, rough=0.88, spec=0.14, bump_s=0.34)
    add_brick("cmu_tan",     "FUSE_CMU_TanBase",        (0.35, 0.28, 0.19),    (0.26, 0.20, 0.13),    (0.18, 0.15, 0.11),  scale=2.2, rough=0.88, bw=0.52, rh=0.22, ms=0.016, spec=0.16, bump_s=0.38)
    add_brick("panel_silver","FUSE_Metal_Silver5F",     (0.64, 0.68, 0.72),    (0.60, 0.64, 0.68),    (0.12, 0.13, 0.14),  scale=1.0, rough=0.32, bw=1.55, rh=1.10, ms=0.022, offset=0.0, metal=0.56, spec=0.50, bump_s=0.22)
    add_brick("zinc_fascia", "FUSE_Zinc_CharcoalFascia",(0.11, 0.125, 0.14),   (0.085, 0.098, 0.112), (0.04, 0.045, 0.05), scale=1.0, rough=0.38, bw=0.85, rh=2.40, ms=0.018, offset=0.0, metal=0.52, spec=0.50, bump_s=0.20)
    add_pbr("panel_white",   "FUSE_Metal_WhiteRibbon",  (0.78, 0.81, 0.84), rough=0.32, metal=0.25, noise_scale=10.0, noise_amp=0.04)
    add_pbr("panel_slot",    "FUSE_FiberCement_Slot",   (0.095, 0.072, 0.060), rough=0.74, metal=0.05, noise_scale=14.0, noise_amp=0.08)
    add_pbr("panel_tan5f",   "FUSE_Metal_TanSlot5F",    (0.46, 0.41, 0.34), rough=0.46, metal=0.20)
    add_pbr("mullion_dark",  "FUSE_Mullion_DarkBronze", (0.10, 0.105, 0.11), rough=0.36, metal=0.65)
    add_pbr("mullion_alum",  "FUSE_Mullion_ClearAlum",  (0.68, 0.70, 0.72), rough=0.28, metal=0.75)
    add_pbr("coping_light",  "FUSE_Parapet_LightCoping",(0.76, 0.78, 0.80), rough=0.30, metal=0.62)
    add_pbr("spandrel_lt",   "FUSE_Spandrel_LightGray", (0.76, 0.79, 0.81), rough=0.26, metal=0.18)
    add_pbr("roof_tpo",      "FUSE_Roof_MembraneTPO",   (0.48, 0.49, 0.48), rough=0.86, noise_scale=3.0, noise_amp=0.14, bump=0.06)
    add_pbr("concrete",      "FUSE_Concrete_Struct",    (0.50, 0.49, 0.47), rough=0.82, noise_scale=6.0, noise_amp=0.12, bump=0.08)
    add_pbr("concrete_dk",   "FUSE_Concrete_Garage",    (0.36, 0.37, 0.38), rough=0.82, noise_scale=5.0, noise_amp=0.12, bump=0.08)
    add_pbr("rollup_gray",   "FUSE_Door_RollupGray",    (0.46, 0.48, 0.50), rough=0.44, metal=0.48)
    add_pbr("bollard_yel",   "FUSE_Safety_Yellow",      (0.86, 0.66, 0.06), rough=0.36, metal=0.15)
    add_pbr("util_green",    "FUSE_Utility_Green",      (0.14, 0.24, 0.15), rough=0.48, metal=0.30)
    add_pbr("orange_accent", "FUSE_Brand_Orange",       (0.86, 0.34, 0.08), rough=0.32, metal=0.15)
    add_pbr("turf_green",    "FUSE_Courtyard_Turf",     (0.14, 0.36, 0.11), rough=0.92, noise_scale=28.0, noise_amp=0.22, bump=0.18)
    add_pbr("shrub_dark",    "FUSE_Shrub_Boxwood",      (0.08, 0.22, 0.07), rough=0.86, noise_scale=24.0, noise_amp=0.26, bump=0.24)
    add_pbr("mulch_dark",    "FUSE_Mulch_DarkBark",     (0.11, 0.08, 0.06), rough=0.94, noise_scale=32.0, noise_amp=0.24, bump=0.25)
    add_pbr("paver_stone",   "FUSE_Courtyard_Paver",    (0.62, 0.59, 0.54), rough=0.76, noise_scale=10.0, noise_amp=0.12, bump=0.08)
    add_pbr("cedar_wood",    "FUSE_Cedar_Pergola",      (0.42, 0.22, 0.11), rough=0.62, noise_scale=16.0, noise_amp=0.16, bump=0.10)
    add_pbr("cabana_roof",   "FUSE_Cabana_StandingSeam",(0.18, 0.20, 0.22), rough=0.38, metal=0.58)

    # Interior Architectural & Furnishing Materials
    add_pbr("plaster",       "FUSE_Int_PlasterWhite",   (0.88, 0.87, 0.84), rough=0.76)
    add_pbr("plaster_ceil",  "FUSE_Int_CeilingWhite",   (0.92, 0.92, 0.90), rough=0.82)
    add_pbr("accent_slate",  "FUSE_Int_AccentSlate",    (0.18, 0.21, 0.25), rough=0.66)
    add_pbr("oak_floor",     "FUSE_Int_OakLVP",         (0.48, 0.34, 0.21), rough=0.44, noise_scale=12.0, noise_amp=0.18, bump=0.06)
    add_pbr("walnut",        "FUSE_Int_Walnut",         (0.24, 0.14, 0.08), rough=0.42, noise_scale=14.0, noise_amp=0.14, bump=0.05)
    add_pbr("maple",         "FUSE_Int_MapleWood",      (0.64, 0.48, 0.30), rough=0.44)
    add_pbr("carpet_corr",   "FUSE_Int_CorridorCarpet", (0.20, 0.22, 0.26), rough=0.90, noise_scale=28.0, noise_amp=0.16, bump=0.08)
    add_pbr("carpet_rug",    "FUSE_Int_LoungeRug",      (0.68, 0.64, 0.58), rough=0.92, noise_scale=24.0, noise_amp=0.12)
    add_pbr("gym_rubber",    "FUSE_Int_GymRubber",      (0.10, 0.11, 0.12), rough=0.78, noise_scale=40.0, noise_amp=0.14)
    add_pbr("tile_floor",    "FUSE_Int_RetailTile",     (0.76, 0.75, 0.72), rough=0.38)
    add_pbr("tile_bath",     "FUSE_Int_BathSubwayTile", (0.90, 0.91, 0.92), rough=0.22)
    add_pbr("quartz_white",  "FUSE_Int_QuartzCounter",  (0.90, 0.89, 0.86), rough=0.18, noise_scale=18.0, noise_amp=0.06)
    add_pbr("stainless",     "FUSE_Int_Stainless",      (0.74, 0.76, 0.78), rough=0.24, metal=0.88)
    add_pbr("chrome",        "FUSE_Int_Chrome",         (0.86, 0.88, 0.90), rough=0.10, metal=0.96)
    add_pbr("brass_plaque",  "FUSE_Int_BrassPlaque",    (0.78, 0.62, 0.24), rough=0.22, metal=0.88)
    add_pbr("mirror",        "FUSE_Int_Mirror",         (0.92, 0.94, 0.96), rough=0.03, metal=0.98)
    add_pbr("porcelain",     "FUSE_Int_Porcelain",      (0.95, 0.95, 0.94), rough=0.14)
    add_pbr("leather_cog",   "FUSE_Int_LeatherCognac",  (0.42, 0.20, 0.10), rough=0.46)
    add_pbr("fabric_char",   "FUSE_Int_FabricCharcoal", (0.19, 0.21, 0.24), rough=0.84)
    add_pbr("fabric_gold",   "FUSE_Int_FabricGold",     (0.72, 0.56, 0.22), rough=0.82)
    add_pbr("fabric_teal",   "FUSE_Int_FabricTeal",     (0.14, 0.34, 0.38), rough=0.84)
    add_pbr("billiard_felt", "FUSE_Int_BilliardFelt",   (0.08, 0.34, 0.18), rough=0.88)
    add_pbr("screen_tv",     "FUSE_Int_ScreenGlow",     (0.12, 0.22, 0.34), rough=0.12, emit=(0.24, 0.42, 0.64), emit_s=1.4)
    add_pbr("led_warm",      "FUSE_Int_LEDWarm",        (1.0, 0.96, 0.88),  rough=0.20, emit=(1.0, 0.94, 0.82), emit_s=4.5)
    if hasattr(mats["led_warm"], "cycles") and hasattr(mats["led_warm"].cycles, "emission_sampling"):
        mats["led_warm"].cycles.emission_sampling = "NONE"
    add_pbr("fire_glow",     "FUSE_Courtyard_FireGlow", (0.98, 0.48, 0.08), rough=0.30, emit=(1.0, 0.44, 0.06), emit_s=5.5)
    add_pbr("line_white",    "FUSE_Garage_PaintWhite",  (0.90, 0.90, 0.88), rough=0.72)
    add_pbr("cvs_red",       "FUSE_Retail_CVSRed",      (0.74, 0.08, 0.10), rough=0.42)
    add_pbr("sub_green",     "FUSE_Retail_SubwayGreen", (0.06, 0.38, 0.16), rough=0.46)
    add_pbr("prod_blue",     "FUSE_Retail_ProdBlue",    (0.12, 0.32, 0.68), rough=0.42)
    add_pbr("prod_yellow",   "FUSE_Retail_ProdYellow",  (0.88, 0.72, 0.12), rough=0.44)
    add_pbr("prod_coral",    "FUSE_Retail_ProdCoral",   (0.84, 0.30, 0.24), rough=0.44)
    add_pbr("glass_cooktop", "FUSE_Int_CooktopBlack",   (0.03, 0.03, 0.035),rough=0.12, metal=0.15)
    add_pbr("ficus_leaf",    "FUSE_Int_FicusLeaf",      (0.10, 0.30, 0.10), rough=0.58)

    # Clear Non-TIR Glazing
    add_glass("glass_ext",   "FUSE_Glass_Exterior",     (0.78, 0.87, 0.92), refl=0.14)
    add_glass("glass_store", "FUSE_Glass_Storefront",   (0.84, 0.91, 0.94), refl=0.10)
    add_glass("glass_int",   "FUSE_Glass_Interior",     (0.86, 0.92, 0.95), refl=0.08)

    # Packed Signage & Art Materials
    for k, mname, emit_s, met in [
        ("sign_fuse_tower",   "FUSE_Mat_TowerSign",      0.04, 0.42),
        ("sign_cvs",          "FUSE_Mat_SignCVS",        0.48, 0.35),
        ("sign_ubs",          "FUSE_Mat_SignUBS",        0.38, 0.35),
        ("sign_subway",       "FUSE_Mat_SignSubway",     0.46, 0.35),
        ("sign_jj",           "FUSE_Mat_SignJJ",         0.38, 0.35),
        ("sign_res_park",     "FUSE_Mat_SignResPark",    0.00, 0.45),
        ("sign_ret_park",     "FUSE_Mat_SignRetPark",    0.00, 0.45),
        ("sign_exit_only",    "FUSE_Mat_SignExitOnly",   0.00, 0.35),
        ("sign_lobby",        "FUSE_Mat_LobbyPlaque",    0.32, 0.12),
        ("art_modern",        "FUSE_Mat_ModernArt",      0.00, 0.05),
        ("sign_pharmacy_int", "FUSE_Mat_CVSPharmacyInt", 0.60, 0.08),
        ("sign_menu_subway",  "FUSE_Mat_MenuSubway",     0.85, 0.05),
        ("sign_menu_jj",      "FUSE_Mat_MenuJJ",         0.85, 0.05),
    ]:
        add_img_mat(k, mname, imgs[k], rough=0.34, metal=met, emit_s=emit_s)

    return mats


# ============================================================================
# 4. CLEAN MULTI-MATERIAL MESH BUILDER (OUTWARD NORMALS, ZERO COPLANAR SAT)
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

    def quad(self, p0, p1, p2, p3, mat_key, uv=False):
        if mat_key is None:
            return
        k = len(self.verts)
        for u, v, z in (p0, p1, p2, p3):
            self.verts.append(W(u, v, z))
        fi = len(self.faces)
        self.faces.append((k, k+1, k+2, k+3))
        self.f_mats.append(self._mi(mat_key))
        if uv:
            self.f_uvs[fi] = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]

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
        # Outward CCW winding
        specs = [
            ("bottom", (k+0,k+3,k+2,k+1)),
            ("top",    (k+4,k+5,k+6,k+7)),
            ("south",  (k+0,k+1,k+5,k+4)),
            ("east",   (k+1,k+2,k+6,k+5)),
            ("north",  (k+2,k+3,k+7,k+6)),
            ("west",   (k+3,k+0,k+4,k+7)),
        ]
        for sname, f in specs:
            m = mk(sname)
            if m is not None:
                self.faces.append(f)
                self.f_mats.append(self._mi(m))

    def cylinder(self, cu, cv, z0, z1, r, mat_key, segs=12, cap_bot=True, cap_top=True):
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
            self.f_smooth.add(len(self.faces))
            self.faces.append((kb + i, kb + ni, kt + ni, kt + i))
            self.f_mats.append(mi)
        if cap_bot:
            self.faces.append(tuple(kb + i for i in range(segs - 1, -1, -1)))
            self.f_mats.append(mi)
        if cap_top:
            self.faces.append(tuple(kt + i for i in range(segs)))
            self.f_mats.append(mi)

    def ramp_v(self, u0, u1, v0, v1, z0_bot, z0_top, z1_bot, z1_top, mat_key):
        """Sloped box along V (v0 -> v1), handles both increasing and decreasing V cleanly."""
        if v1 < v0:
            v0, v1 = v1, v0
            z0_bot, z1_bot = z1_bot, z0_bot
            z0_top, z1_top = z1_top, z0_top
        mi = self._mi(mat_key)
        k = len(self.verts)
        for p in [
            (u0,v0,z0_bot),(u1,v0,z0_bot),(u1,v1,z1_bot),(u0,v1,z1_bot),
            (u0,v0,z0_top),(u1,v0,z0_top),(u1,v1,z1_top),(u0,v1,z1_top),
        ]:
            self.verts.append(W(*p))
        for f in [
            (k+0,k+3,k+2,k+1),(k+4,k+5,k+6,k+7),
            (k+0,k+1,k+5,k+4),(k+1,k+2,k+6,k+5),
            (k+2,k+3,k+7,k+6),(k+3,k+0,k+4,k+7),
        ]:
            self.faces.append(f)
            self.f_mats.append(mi)

    def ramp_u(self, u0, u1, v0, v1, z0_bot, z0_top, z1_bot, z1_top, mat_key):
        """Sloped box along U (u0 -> u1)."""
        if u1 < u0:
            u0, u1 = u1, u0
            z0_bot, z1_bot = z1_bot, z0_bot
            z0_top, z1_top = z1_top, z0_top
        mi = self._mi(mat_key)
        k = len(self.verts)
        for p in [
            (u0,v0,z0_bot),(u1,v0,z1_bot),(u1,v1,z1_bot),(u0,v1,z0_bot),
            (u0,v0,z0_top),(u1,v0,z1_top),(u1,v1,z1_top),(u0,v1,z0_top),
        ]:
            self.verts.append(W(*p))
        for f in [
            (k+0,k+3,k+2,k+1),(k+4,k+5,k+6,k+7),
            (k+0,k+1,k+5,k+4),(k+1,k+2,k+6,k+5),
            (k+2,k+3,k+7,k+6),(k+3,k+0,k+4,k+7),
        ]:
            self.faces.append(f)
            self.f_mats.append(mi)

    def tapered_cyl(self, cu, cv, z0, z1, r0, r1, mat_key, segs=12, cap_bot=True, cap_top=True):
        """Frustum / tapered cylinder for sleek ceramic planters, lamp shades & columns."""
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
            self.faces.append(tuple(kb + i for i in range(segs - 1, -1, -1)))
            self.f_mats.append(mi)
        if cap_top and r1 > 1e-4:
            self.faces.append(tuple(kt + i for i in range(segs)))
            self.f_mats.append(mi)

    def bar_3d(self, p0, p1, half_w, half_h, mat_key):
        """3D oriented rectangular strut/spoke connecting local (u,v,z) points p0 -> p1."""
        dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        L = math.sqrt(dx*dx + dy*dy + dz*dz)
        if L < 1e-4:
            return
        # Build orthonormal frame (d, side, up)
        d = Vector((dx/L, dy/L, dz/L))
        ref = Vector((0.0, 0.0, 1.0)) if abs(d.z) < 0.92 else Vector((1.0, 0.0, 0.0))
        s = d.cross(ref).normalized() * half_w
        u = s.cross(d).normalized() * half_h
        q0 = Vector(p0); q1 = Vector(p1)
        pts = [
            q0 - s - u, q0 + s - u, q0 + s + u, q0 - s + u,
            q1 - s - u, q1 + s - u, q1 + s + u, q1 - s + u,
        ]
        k = len(self.verts)
        for pt in pts:
            self.verts.append(W(pt.x, pt.y, pt.z))
        mi = self._mi(mat_key)
        for f in [
            (k+0,k+3,k+2,k+1),(k+4,k+5,k+6,k+7),
            (k+0,k+1,k+5,k+4),(k+1,k+2,k+6,k+5),
            (k+2,k+3,k+7,k+6),(k+3,k+0,k+4,k+7),
        ]:
            self.faces.append(f)
            self.f_mats.append(mi)

    def sphere(self, cu, cv, cz, rx, ry, rz, mat_key, segs=10, rings=6):
        """Smooth organic ellipsoid/sphere (zero voxel cubes for foliage, billiard balls & globes!)."""
        mi = self._mi(mat_key)
        k_bot = len(self.verts)
        self.verts.append(W(cu, cv, cz - rz))
        ring_starts = []
        for ri in range(1, rings):
            phi = -0.5 * math.pi + math.pi * ri / rings
            cphi, sphi = math.cos(phi), math.sin(phi)
            rs = len(self.verts)
            ring_starts.append(rs)
            for si in range(segs):
                th = 2.0 * math.pi * si / segs
                self.verts.append(W(cu + rx * cphi * math.cos(th), cv + ry * cphi * math.sin(th), cz + rz * sphi))
        k_top = len(self.verts)
        self.verts.append(W(cu, cv, cz + rz))
        r0 = ring_starts[0]
        for si in range(segs):
            ni = (si + 1) % segs
            self.f_smooth.add(len(self.faces))
            self.faces.append((k_bot, r0 + ni, r0 + si))
            self.f_mats.append(mi)
        for ri in range(len(ring_starts) - 1):
            ra, rb = ring_starts[ri], ring_starts[ri + 1]
            for si in range(segs):
                ni = (si + 1) % segs
                self.f_smooth.add(len(self.faces))
                self.faces.append((ra + si, ra + ni, rb + ni, rb + si))
                self.f_mats.append(mi)
        rl = ring_starts[-1]
        for si in range(segs):
            ni = (si + 1) % segs
            self.f_smooth.add(len(self.faces))
            self.faces.append((rl + si, rl + ni, k_top))
            self.f_mats.append(mi)

    def hipped_roof(self, u0, u1, v0, v1, z_eave, z_peak, mat_top, mat_soffit="cedar_wood"):
        """4-slope hipped/pyramidal pavilion roof with clean ridge and cedar soffit (EXT-3!)."""
        cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        du, dv = u1 - u0, v1 - v0
        mi_t = self._mi(mat_top)
        mi_b = self._mi(mat_soffit)
        k = len(self.verts)
        for p in [(u0, v0, z_eave), (u1, v0, z_eave), (u1, v1, z_eave), (u0, v1, z_eave)]:
            self.verts.append(W(*p))
        if dv > du * 1.15:
            # N-S ridge hipped roof
            r_half = 0.5 * (dv - du)
            self.verts.append(W(cu, cv - r_half, z_peak))  # k+4 south ridge
            self.verts.append(W(cu, cv + r_half, z_peak))  # k+5 north ridge
            for f in [(k+0,k+1,k+4), (k+1,k+2,k+5,k+4), (k+2,k+3,k+5), (k+3,k+0,k+4,k+5)]:
                self.faces.append(f); self.f_mats.append(mi_t)
        elif du > dv * 1.15:
            r_half = 0.5 * (du - dv)
            self.verts.append(W(cu - r_half, cv, z_peak))  # k+4 west ridge
            self.verts.append(W(cu + r_half, cv, z_peak))  # k+5 east ridge
            for f in [(k+0,k+1,k+5,k+4), (k+1,k+2,k+5), (k+2,k+3,k+4,k+5), (k+3,k+0,k+4)]:
                self.faces.append(f); self.f_mats.append(mi_t)
        else:
            self.verts.append(W(cu, cv, z_peak))  # k+4 pyramid apex
            for f in [(k+0,k+1,k+4), (k+1,k+2,k+4), (k+2,k+3,k+4), (k+3,k+0,k+4)]:
                self.faces.append(f); self.f_mats.append(mi_t)
        self.faces.append((k+0, k+3, k+2, k+1))
        self.f_mats.append(mi_b)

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
        bm.to_mesh(mesh)
        bm.free()
        for m in self.mat_list:
            mesh.materials.append(m)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj)
        return obj


# ============================================================================
# 5. ARCHITECTURAL FACADE & FENESTRATION HELPERS (1:1 TO SV_01..SV_14!)
# ============================================================================
def add_punched_window(glz_mb, int_mb, axis, p_ext, p_in, a0, a1, z0, z1, is_wide=False, is_ribbon=False):
    """Recessed modern dark-bronze window w/ crisp mullion division, clear glass (ZERO SAT!), & interior oak sill/casing."""
    sgn = 1 if p_ext > p_in else -1
    pm = p_in + sgn * 0.24
    # Outer dark-bronze frame (disjoint jambs/head/sill -> ZERO SAT!)
    if axis == "NS":
        glz_mb.box(a0 + 0.008, a1 - 0.008, pm - 0.055, pm + 0.055, z0 + 0.004, z0 + 0.055, "mullion_dark")
        glz_mb.box(a0 + 0.008, a1 - 0.008, pm - 0.055, pm + 0.055, z1 - 0.055, z1 - 0.004, "mullion_dark")
        glz_mb.box(a0 + 0.008, a0 + 0.060, pm - 0.055, pm + 0.055, z0 + 0.058, z1 - 0.058, "mullion_dark")
        glz_mb.box(a1 - 0.060, a1 - 0.008, pm - 0.055, pm + 0.055, z0 + 0.058, z1 - 0.058, "mullion_dark")
        if is_wide and (a1 - a0) > 2.2:
            # Signature FUSE 3-part modern window (outer casements + wide center pane w/ bright mullion accent!)
            m1 = a0 + 0.26 * (a1 - a0)
            m2 = a1 - 0.26 * (a1 - a0)
            glz_mb.box(m1 - 0.028, m1 + 0.028, pm - 0.045, pm + 0.045, z0 + 0.058, z1 - 0.058, "mullion_dark")
            glz_mb.box(m2 - 0.028, m2 + 0.028, pm - 0.045, pm + 0.045, z0 + 0.058, z1 - 0.058, "mullion_dark")
            # Clear non-TIR glass panes strictly >=14 mm clear of mullions (ZERO SAT!)
            for gx0, gx1 in [(a0 + 0.075, m1 - 0.044), (m1 + 0.044, m2 - 0.044), (m2 + 0.044, a1 - 0.075)]:
                glz_mb.box(gx0, gx1, pm - 0.008, pm + 0.008, z0 + 0.072, z1 - 0.072, "glass_ext",
                           face_mats={"top": None, "bottom": None, "east": None, "west": None})
        elif is_ribbon and (a1 - a0) > 1.4:
            mc = 0.5 * (a0 + a1)
            glz_mb.box(mc - 0.025, mc + 0.025, pm - 0.045, pm + 0.045, z0 + 0.058, z1 - 0.058, "mullion_dark")
            for gx0, gx1 in [(a0 + 0.075, mc - 0.042), (mc + 0.042, a1 - 0.075)]:
                glz_mb.box(gx0, gx1, pm - 0.008, pm + 0.008, z0 + 0.072, z1 - 0.072, "glass_ext",
                           face_mats={"top": None, "bottom": None, "east": None, "west": None})
        else:
            glz_mb.box(a0 + 0.075, a1 - 0.075, pm - 0.008, pm + 0.008, z0 + 0.072, z1 - 0.072, "glass_ext",
                       face_mats={"top": None, "bottom": None, "east": None, "west": None})
        # Interior warm oak sill + 3-sided drywall window-reveal return liners (ZERO raw brick indoors, >=12 mm clear -> ZERO SAT!)
        ia, ib = (p_in - 0.060, pm - 0.072) if sgn > 0 else (pm + 0.072, p_in + 0.060)
        int_mb.box(a0 + 0.015, a1 - 0.015, ia, ib, z0 + 0.016, z0 + 0.048, "oak_floor")
        # Top drywall return liner + left/right drywall return jamb liners inside exterior wall depth
        ra, rb = (p_in - 0.012, pm - 0.072) if sgn > 0 else (pm + 0.072, p_in + 0.012)
        if rb > ra + 0.02:
            int_mb.box(a0 + 0.014, a1 - 0.014, ra, rb, z1 - 0.044, z1 - 0.014, "plaster")
            int_mb.box(a0 + 0.014, a0 + 0.044, ra, rb, z0 + 0.056, z1 - 0.052, "plaster")
            int_mb.box(a1 - 0.044, a1 - 0.014, ra, rb, z0 + 0.056, z1 - 0.052, "plaster")
    else:
        glz_mb.box(pm - 0.055, pm + 0.055, a0 + 0.008, a1 - 0.008, z0 + 0.004, z0 + 0.055, "mullion_dark")
        glz_mb.box(pm - 0.055, pm + 0.055, a0 + 0.008, a1 - 0.008, z1 - 0.055, z1 - 0.004, "mullion_dark")
        glz_mb.box(pm - 0.055, pm + 0.055, a0 + 0.008, a0 + 0.060, z0 + 0.058, z1 - 0.058, "mullion_dark")
        glz_mb.box(pm - 0.055, pm + 0.055, a1 - 0.060, a1 - 0.008, z0 + 0.058, z1 - 0.058, "mullion_dark")
        if is_wide and (a1 - a0) > 2.2:
            m1 = a0 + 0.26 * (a1 - a0)
            m2 = a1 - 0.26 * (a1 - a0)
            glz_mb.box(pm - 0.045, pm + 0.045, m1 - 0.028, m1 + 0.028, z0 + 0.058, z1 - 0.058, "mullion_dark")
            glz_mb.box(pm - 0.045, pm + 0.045, m2 - 0.028, m2 + 0.028, z0 + 0.058, z1 - 0.058, "mullion_dark")
            for gy0, gy1 in [(a0 + 0.075, m1 - 0.044), (m1 + 0.044, m2 - 0.044), (m2 + 0.044, a1 - 0.075)]:
                glz_mb.box(pm - 0.008, pm + 0.008, gy0, gy1, z0 + 0.072, z1 - 0.072, "glass_ext",
                           face_mats={"top": None, "bottom": None, "north": None, "south": None})
        elif is_ribbon and (a1 - a0) > 1.4:
            mc = 0.5 * (a0 + a1)
            glz_mb.box(pm - 0.045, pm + 0.045, mc - 0.025, mc + 0.025, z0 + 0.058, z1 - 0.058, "mullion_dark")
            for gy0, gy1 in [(a0 + 0.075, mc - 0.042), (mc + 0.042, a1 - 0.075)]:
                glz_mb.box(pm - 0.008, pm + 0.008, gy0, gy1, z0 + 0.072, z1 - 0.072, "glass_ext",
                           face_mats={"top": None, "bottom": None, "north": None, "south": None})
        else:
            glz_mb.box(pm - 0.008, pm + 0.008, a0 + 0.075, a1 - 0.075, z0 + 0.072, z1 - 0.072, "glass_ext",
                       face_mats={"top": None, "bottom": None, "north": None, "south": None})
        ia, ib = (p_in - 0.060, pm - 0.072) if sgn > 0 else (pm + 0.072, p_in + 0.060)
        int_mb.box(ia, ib, a0 + 0.015, a1 - 0.015, z0 + 0.016, z0 + 0.048, "oak_floor")
        ra, rb = (p_in - 0.012, pm - 0.072) if sgn > 0 else (pm + 0.072, p_in + 0.012)
        if rb > ra + 0.02:
            int_mb.box(ra, rb, a0 + 0.014, a1 - 0.014, z1 - 0.044, z1 - 0.014, "plaster")
            int_mb.box(ra, rb, a0 + 0.014, a0 + 0.044, z0 + 0.056, z1 - 0.052, "plaster")
            int_mb.box(ra, rb, a1 - 0.044, a1 - 0.014, z0 + 0.056, z1 - 0.052, "plaster")


def add_sectional_rollup_door(ext_mb, axis, p_wall_ext, a0, a1, z0, z1, sgn_ext, n_slats=7):
    """Recessed framed horizontal-ribbed sectional commercial overhead garage door (EXT-2, ZERO SAT!)."""
    # Deep steel surround jambs & header cleanly proud of CMU wall face (p_wall_ext)
    if axis == "NS":
        pa, pb = (p_wall_ext + 0.012, p_wall_ext + 0.075) if sgn_ext > 0 else (p_wall_ext - 0.075, p_wall_ext - 0.012)
        da, db = (p_wall_ext + 0.012, p_wall_ext + 0.045) if sgn_ext > 0 else (p_wall_ext - 0.045, p_wall_ext - 0.012)
        ra, rb = (p_wall_ext + 0.048, p_wall_ext + 0.065) if sgn_ext > 0 else (p_wall_ext - 0.065, p_wall_ext - 0.048)
        ext_mb.box(a0, a0 + 0.14, pa, pb, z0, z1, "mullion_dark")
        ext_mb.box(a1 - 0.14, a1, pa, pb, z0, z1, "mullion_dark")
        ext_mb.box(a0 + 0.15, a1 - 0.15, pa, pb, z1 - 0.14, z1, "mullion_dark")
        # Backing recessed steel door panel
        ext_mb.box(a0 + 0.155, a1 - 0.155, da, db, z0 + 0.02, z1 - 0.155, "mullion_dark")
        # Articulated horizontal ribbed sectional door panels with crisp shadow reveal grooves!
        sh = (z1 - 0.18 - z0 - 0.04) / n_slats
        for ks in range(n_slats):
            sz0 = z0 + 0.04 + ks * sh + 0.014
            sz1 = z0 + 0.04 + (ks + 1) * sh - 0.014
            ext_mb.box(a0 + 0.165, a1 - 0.165, ra, rb, sz0, sz1, "rollup_gray")
    else:
        pa, pb = (p_wall_ext + 0.012, p_wall_ext + 0.075) if sgn_ext > 0 else (p_wall_ext - 0.075, p_wall_ext - 0.012)
        da, db = (p_wall_ext + 0.012, p_wall_ext + 0.045) if sgn_ext > 0 else (p_wall_ext - 0.045, p_wall_ext - 0.012)
        ra, rb = (p_wall_ext + 0.048, p_wall_ext + 0.065) if sgn_ext > 0 else (p_wall_ext - 0.065, p_wall_ext - 0.048)
        ext_mb.box(pa, pb, a0, a0 + 0.14, z0, z1, "mullion_dark")
        ext_mb.box(pa, pb, a1 - 0.14, a1, z0, z1, "mullion_dark")
        ext_mb.box(pa, pb, a0 + 0.15, a1 - 0.15, z1 - 0.14, z1, "mullion_dark")
        ext_mb.box(da, db, a0 + 0.155, a1 - 0.155, z0 + 0.02, z1 - 0.155, "mullion_dark")
        sh = (z1 - 0.18 - z0 - 0.04) / n_slats
        for ks in range(n_slats):
            sz0 = z0 + 0.04 + ks * sh + 0.014
            sz1 = z0 + 0.04 + (ks + 1) * sh - 0.014
            ext_mb.box(ra, rb, a0 + 0.165, a1 - 0.165, sz0, sz1, "rollup_gray")


def add_storefront_bay(glz_mb, axis, p_ctr, a0, a1, z0, z1, sgn_ext, has_door=False, door_frac=0.5):
    """Commercial clear-anodized aluminum glazed storefront w/ optional articulated double/single retail door!"""
    span = a1 - a0
    if span < 0.8:
        return
    n_bays = max(2, int(round(span / 1.55)))
    pitch = span / n_bays
    # Outer aluminum frame
    if axis == "NS":
        glz_mb.box(a0 + 0.01, a1 - 0.01, p_ctr - 0.075, p_ctr + 0.075, z0, z0 + 0.12, "mullion_alum")
        glz_mb.box(a0 + 0.01, a1 - 0.01, p_ctr - 0.075, p_ctr + 0.075, z1 - 0.08, z1, "mullion_alum")
        glz_mb.box(a0 + 0.01, a0 + 0.08, p_ctr - 0.075, p_ctr + 0.075, z0 + 0.135, z1 - 0.095, "mullion_alum")
        glz_mb.box(a1 - 0.08, a1 - 0.01, p_ctr - 0.075, p_ctr + 0.075, z0 + 0.135, z1 - 0.095, "mullion_alum")
        zt = z0 + 2.68
        door_k = int(door_frac * n_bays) if has_door else -1
        for k in range(n_bays):
            xa = a0 + k * pitch
            xb = xa + pitch
            if k > 0:
                glz_mb.box(xa - 0.032, xa + 0.032, p_ctr - 0.068, p_ctr + 0.068, z0 + 0.135, z1 - 0.095, "mullion_alum")
            x_in0 = (a0 + 0.095) if k == 0 else (xa + 0.048)
            x_in1 = (a1 - 0.095) if k == n_bays - 1 else (xb - 0.048)
            glz_mb.box(x_in0, x_in1, p_ctr - 0.055, p_ctr + 0.055, zt - 0.035, zt + 0.035, "mullion_alum")
            glz_mb.box(x_in0 + 0.012, x_in1 - 0.012, p_ctr - 0.008, p_ctr + 0.008, zt + 0.050, z1 - 0.098, "glass_store",
                       face_mats={"top": None, "bottom": None, "east": None, "west": None})
            if k == door_k:
                glz_mb.box(x_in0 + 0.025, x_in1 - 0.025, p_ctr - 0.044, p_ctr + 0.044, z0 + 0.140, z0 + 0.36, "mullion_alum")
                glz_mb.box(x_in0 + 0.025, x_in0 + 0.105, p_ctr - 0.044, p_ctr + 0.044, z0 + 0.376, zt - 0.052, "mullion_alum")
                glz_mb.box(x_in1 - 0.105, x_in1 - 0.025, p_ctr - 0.044, p_ctr + 0.044, z0 + 0.376, zt - 0.052, "mullion_alum")
                glz_mb.box(x_in0 + 0.120, x_in1 - 0.120, p_ctr - 0.008, p_ctr + 0.008, z0 + 0.376, zt - 0.052, "glass_store",
                           face_mats={"top": None, "bottom": None, "east": None, "west": None})
                hx = 0.5 * (x_in0 + x_in1) + 0.16
                glz_mb.box(hx - 0.014, hx + 0.014, p_ctr + sgn_ext * 0.068, p_ctr + sgn_ext * 0.102, z0 + 0.92, z0 + 1.38, "chrome")
                glz_mb.box(x_in0 + 0.14, x_in1 - 0.14, p_ctr - sgn_ext * 0.085, p_ctr - sgn_ext * 0.055, z0 + 0.98, z0 + 1.04, "chrome")
            else:
                glz_mb.box(x_in0 + 0.012, x_in1 - 0.012, p_ctr - 0.008, p_ctr + 0.008, z0 + 0.140, zt - 0.052, "glass_store",
                           face_mats={"top": None, "bottom": None, "east": None, "west": None})
    else:
        glz_mb.box(p_ctr - 0.075, p_ctr + 0.075, a0 + 0.01, a1 - 0.01, z0, z0 + 0.12, "mullion_alum")
        glz_mb.box(p_ctr - 0.075, p_ctr + 0.075, a0 + 0.01, a1 - 0.01, z1 - 0.08, z1, "mullion_alum")
        glz_mb.box(p_ctr - 0.075, p_ctr + 0.075, a0 + 0.01, a0 + 0.08, z0 + 0.135, z1 - 0.095, "mullion_alum")
        glz_mb.box(p_ctr - 0.075, p_ctr + 0.075, a1 - 0.08, a1 - 0.01, z0 + 0.135, z1 - 0.095, "mullion_alum")
        zt = z0 + 2.68
        door_k = int(door_frac * n_bays) if has_door else -1
        for k in range(n_bays):
            ya = a0 + k * pitch
            yb = ya + pitch
            if k > 0:
                glz_mb.box(p_ctr - 0.068, p_ctr + 0.068, ya - 0.032, ya + 0.032, z0 + 0.135, z1 - 0.095, "mullion_alum")
            y_in0 = (a0 + 0.095) if k == 0 else (ya + 0.048)
            y_in1 = (a1 - 0.095) if k == n_bays - 1 else (yb - 0.048)
            glz_mb.box(p_ctr - 0.055, p_ctr + 0.055, y_in0, y_in1, zt - 0.035, zt + 0.035, "mullion_alum")
            glz_mb.box(p_ctr - 0.008, p_ctr + 0.008, y_in0 + 0.012, y_in1 - 0.012, zt + 0.050, z1 - 0.098, "glass_store",
                       face_mats={"top": None, "bottom": None, "north": None, "south": None})
            if k == door_k:
                glz_mb.box(p_ctr - 0.044, p_ctr + 0.044, y_in0 + 0.025, y_in1 - 0.025, z0 + 0.140, z0 + 0.36, "mullion_alum")
                glz_mb.box(p_ctr - 0.044, p_ctr + 0.044, y_in0 + 0.025, y_in0 + 0.105, z0 + 0.376, zt - 0.052, "mullion_alum")
                glz_mb.box(p_ctr - 0.044, p_ctr + 0.044, y_in1 - 0.105, y_in1 - 0.025, z0 + 0.376, zt - 0.052, "mullion_alum")
                glz_mb.box(p_ctr - 0.008, p_ctr + 0.008, y_in0 + 0.120, y_in1 - 0.120, z0 + 0.376, zt - 0.052, "glass_store",
                           face_mats={"top": None, "bottom": None, "north": None, "south": None})
                hy = 0.5 * (y_in0 + y_in1) + 0.16
                glz_mb.box(p_ctr + sgn_ext * 0.068, p_ctr + sgn_ext * 0.102, hy - 0.014, hy + 0.014, z0 + 0.92, z0 + 1.38, "chrome")
                glz_mb.box(p_ctr - sgn_ext * 0.085, p_ctr - sgn_ext * 0.055, y_in0 + 0.14, y_in1 - 0.14, z0 + 0.98, z0 + 1.04, "chrome")
            else:
                glz_mb.box(p_ctr - 0.008, p_ctr + 0.008, y_in0 + 0.012, y_in1 - 0.012, z0 + 0.140, zt - 0.052, "glass_store",
                           face_mats={"top": None, "bottom": None, "north": None, "south": None})


def add_residential_facade_bay(ext_mb, glz_mb, int_mb, axis, p_ext, p_in, a0, a1, ribbon_frac=0.36, seed=0):
    """
    Signature Shepley Bulfinch FUSE residential elevation bay (L2..L5, Z=5.75..20.05 m):
    - L2, L3, L4: Rich dark red-brown brick w/ full-height vertical WHITE/SILVER metal window ribbon
      + staggered wide 3-part modern windows & narrow vertical slit windows (1:1 to sv_01..sv_14!)
    - L5: Full light silver-gray metal panel attic story w/ crisp dark horizontal/vertical seam lines
      + dark bronze coping parapet!
    - Watertight warm-white interior drywall plaster lining (ZERO raw brick visible inside!).
    """
    sgn = 1 if p_ext > p_in else -1
    pa, pb = min(p_ext, p_in), max(p_ext, p_in)
    # Interior drywall plane strictly 16 mm inside p_in (ZERO SAT!)
    ia, ib = (p_in - 0.055, p_in - 0.016) if sgn > 0 else (p_in + 0.016, p_in + 0.055)
    # Trim interior plaster strictly clear of perpendicular corner walls (WT + 0.14 = 0.58 m) -> ZERO corner SAT!
    ai0, ai1 = a0 + WT + 0.14, a1 - WT - 0.14
    span = a1 - a0

    def wbox(mb, sa, sb, za, zb, mat, fm=None):
        if sb <= sa + 0.01 or zb <= za + 0.01:
            return
        if axis == "NS":
            mb.box(sa, sb, pa, pb, za, zb, mat, face_mats=fm)
        else:
            mb.box(pa, pb, sa, sb, za, zb, mat, face_mats=fm)

    def ibox(sa, sb, za, zb, mat="plaster"):
        sa, sb = max(sa, ai0), min(sb, ai1)
        if sb <= sa + 0.01 or zb <= za + 0.01:
            return
        if axis == "NS":
            int_mb.box(sa, sb, ia, ib, za, zb, mat)
        else:
            int_mb.box(ia, ib, sa, sb, za, zb, mat)

    # Full-height vertical white/silver ribbon band bounds (only if bay >= 10 m)
    has_ribbon = span >= 10.5
    rb_w = 2.45
    rb_c = a0 + ribbon_frac * span
    rb0 = max(a0 + 1.4, min(a1 - 1.4 - rb_w, rb_c - 0.5 * rb_w))
    rb1 = rb0 + rb_w

    # Process each residential floor: L2 (5.75..9.05), L3 (9.05..12.35), L4 (12.35..15.65), L5 (15.65..19.20)
    floors = [
        (0, Z_F2, Z_F3, "brick_red", 0.92, 2.52),
        (1, Z_F3, Z_F4, "brick_red", 0.92, 2.52),
        (2, Z_F4, Z_F5, "brick_red", 0.92, 2.52),
        (3, Z_F5, Z_ROOF, "panel_silver", 0.95, 2.58),
    ]
    for fi, zf0, zf1, wall_mat, sill_rel, head_rel in floors:
        zw0 = zf0 + sill_rel
        zw1 = zf0 + head_rel
        # Horizontal spandrel below window sill & above window head (split around vertical white ribbon on L2-L4!)
        for za_sp, zb_sp in [(zf0, zw0), (zw1, zf1)]:
            if has_ribbon and fi < 3:
                wbox(ext_mb, a0, rb0 - 0.018, za_sp, zb_sp, wall_mat)
                wbox(ext_mb, rb0 + 0.018, rb1 - 0.018, za_sp, zb_sp, "panel_white")
                wbox(ext_mb, rb1 + 0.018, a1, za_sp, zb_sp, wall_mat)
            else:
                wbox(ext_mb, a0, a1, za_sp, zb_sp, wall_mat)
            iz0 = max(za_sp + (0.008 if za_sp == zw1 else 0.0), zf0 + 0.03)
            iz1 = min(zb_sp - (0.008 if zb_sp == zw0 else 0.0), zf1 - 0.268)
            if iz1 > iz0 + 0.02:
                ibox(ai0, ai1, iz0, iz1, "plaster")

        # Continuous oak/walnut baseboard at floor line inside residential rooms
        if axis == "NS":
            ba, bb = (ia - 0.022, ia - 0.002) if sgn > 0 else (ib + 0.002, ib + 0.022)
            int_mb.box(ai0 + 0.02, ai1 - 0.02, ba, bb, zf0 + 0.026, zf0 + 0.14, "walnut", face_mats={"bottom": None})
        else:
            ba, bb = (ia - 0.022, ia - 0.002) if sgn > 0 else (ib + 0.002, ib + 0.022)
            int_mb.box(ba, bb, ai0 + 0.02, ai1 - 0.02, zf0 + 0.026, zf0 + 0.14, "walnut", face_mats={"bottom": None})

        # Compose authentic staggered FUSE window list (wide 3-part windows, narrow slit windows, + stacked ribbon window!)
        wins = []  # (wa, wb, is_wide, is_ribbon)
        if has_ribbon and fi < 3:
            wins.append((rb0 + 0.14, rb1 - 0.14, False, True))
        # Generate staggered bays left & right of ribbon (or across full bay on L5 / narrow bays)
        zones = [(a0 + 0.85, rb0 - 0.65), (rb1 + 0.65, a1 - 0.85)] if (has_ribbon and fi < 3) else [(a0 + 0.85, a1 - 0.85)]
        for zi, (za, zb) in enumerate(zones):
            zspan = zb - za
            if zspan < 1.2:
                continue
            if fi == 3:
                # L5 Silver attic: crisp modern paired & single dark-framed punched windows
                n_w = max(1, int(zspan / 3.4))
                st = zspan / n_w
                for k in range(n_w):
                    wc = za + (k + 0.5) * st
                    hw = 1.10 if ((k + seed) % 3 == 0 and st > 3.0) else 0.48
                    wins.append((max(za, wc - hw), min(zb, wc + hw), False, hw > 0.8))
            else:
                # L2-L4 Brick bays: alternating staggered wide 3-part picture window (~3.2m) + narrow slit (~0.78m)!
                cur = za + (0.45 if ((fi + seed + zi) % 2 == 1 and zspan > 5.0) else 0.0)
                toggle = (fi + seed + zi) % 2
                while cur + 0.85 <= zb:
                    if toggle % 2 == 0 and cur + 3.15 <= zb:
                        wins.append((cur, cur + 3.05, True, False))
                        cur += 4.35
                    else:
                        wins.append((cur, cur + 0.82, False, False))
                        cur += 2.35
                    toggle += 1
        wins.sort(key=lambda t: t[0])
        # Build brick/panel piers strictly between windows + punch real transparent glazing!
        cur = a0
        for wa, wb, is_w, is_r in wins:
            if wa <= cur + 0.08:
                continue
            # Fill solid exterior pier (keeping 18 mm gap at white ribbon seam -> ZERO SAT!)
            if has_ribbon and fi < 3 and cur < rb0 and wa > rb0:
                wbox(ext_mb, cur, rb0 - 0.018, zw0, zw1, wall_mat)
                wbox(ext_mb, rb0 + 0.018, wa, zw0, zw1, "panel_white")
            elif has_ribbon and fi < 3 and cur < rb1 and wa > rb1:
                wbox(ext_mb, cur, rb1 - 0.018, zw0, zw1, "panel_white")
                wbox(ext_mb, rb1 + 0.018, wa, zw0, zw1, wall_mat)
            elif has_ribbon and fi < 3 and cur >= rb0 - 0.018 and wa <= rb1 + 0.018:
                wbox(ext_mb, cur, wa, zw0, zw1, "panel_white")
            else:
                wbox(ext_mb, cur, wa, zw0, zw1, wall_mat)
            ibox(cur + (0.008 if cur > a0 else 0.0), wa - 0.008, zw0 + 0.008, zw1 - 0.008, "plaster")
            add_punched_window(glz_mb, int_mb, axis, p_ext, p_in, wa, wb, zw0, zw1, is_wide=is_w, is_ribbon=is_r)
            cur = wb
        if a1 > cur + 0.02:
            if has_ribbon and fi < 3 and cur < rb1 and a1 > rb1:
                wbox(ext_mb, cur, rb1 - 0.018, zw0, zw1, "panel_white")
                wbox(ext_mb, rb1 + 0.018, a1, zw0, zw1, wall_mat)
            else:
                wbox(ext_mb, cur, a1, zw0, zw1, wall_mat)
            ibox(cur + 0.008, a1, zw0 + 0.008, zw1 - 0.008, "plaster")

    # Crisp light-silver perimeter parapet coping (matching Esri z20 bright white/silver roof rim!) + dark L5 reveal drip trim
    wbox(ext_mb, a0, a1, Z_ROOF, Z_PARA - 0.10, "panel_silver")
    if axis == "NS":
        ext_mb.box(a0 + 0.012, a1 - 0.012, pa - 0.04, pb + 0.04, Z_PARA - 0.10, Z_PARA, "coping_light")
        ext_mb.box(a0 + 0.012, a1 - 0.012, p_ext + (0.010 if sgn > 0 else -0.045), p_ext + (0.045 if sgn > 0 else -0.010), Z_F5 - 0.04, Z_F5 + 0.04, "mullion_dark")
    else:
        ext_mb.box(pa - 0.04, pb + 0.04, a0 + 0.012, a1 - 0.012, Z_PARA - 0.10, Z_PARA, "coping_light")
        ext_mb.box(p_ext + (0.010 if sgn > 0 else -0.045), p_ext + (0.045 if sgn > 0 else -0.010), a0 + 0.012, a1 - 0.012, Z_F5 - 0.04, Z_F5 + 0.04, "mullion_dark")


def add_recessed_slot_bay(ext_mb, glz_mb, int_mb, axis, p_outer, p_slot, a0, a1, sgn_ext, p_slab_in=None):
    """
    Signature FUSE recessed vertical dark-brown fiber-cement architectural slot (sv_02, sv_03, sv_06, sv_07, sv_11, sv_13!):
    - Deep dark-brown side return cheeks bridging p_outer -> p_slot on L2..L5
    - L1 WATERTIGHT white metal fascia header + ceiling soffit & side cheek seals extending back to p_slab_in (EXT-1: ZERO sky gaps!)
    - L2..L4 dark-brown fiber-cement back wall w/ signature narrow horizontal ribbon corridor windows
    - L5 tan/beige metal inset band w/ horizontal transom window + light coping!
    """
    p_in = p_slot - sgn_ext * WT
    pa, pb = min(p_slot, p_in), max(p_slot, p_in)
    # Side cheeks strictly INSIDE slot bounds (a0..a0+0.30 & a1-0.30..a1) so adjacent bay walls & copings NEVER SAT!
    ca, cb = (p_slot + 0.02, p_outer - WT - 0.02) if sgn_ext > 0 else (p_outer + WT + 0.02, p_slot - 0.02)
    ch_w = min(0.28, 0.22 * (a1 - a0))
    if cb > ca + 0.04:
        for side_a0, side_a1 in [(a0 + 0.015, a0 + ch_w), (a1 - ch_w, a1 - 0.015)]:
            if axis == "NS":
                ext_mb.box(side_a0, side_a1, ca, cb, Z_F2, Z_F5, "brick_red")
                ext_mb.box(side_a0, side_a1, ca, cb, Z_F5, Z_PARA - 0.12, "panel_silver")
                ext_mb.box(side_a0, side_a1, ca + 0.02, cb - 0.02, Z_PARA - 0.12, Z_PARA - 0.02, "coping_light")
            else:
                ext_mb.box(ca, cb, side_a0, side_a1, Z_F2, Z_F5, "brick_red")
                ext_mb.box(ca, cb, side_a0, side_a1, Z_F5, Z_PARA - 0.12, "panel_silver")
                ext_mb.box(ca + 0.02, cb - 0.02, side_a0, side_a1, Z_PARA - 0.12, Z_PARA - 0.02, "coping_light")
    # L1 White/Silver fascia header accent directly inside each vertical slot + WATERTIGHT L1 ceiling soffit cap & side cheeks!
    if p_slab_in is not None:
        sf0 = min(p_slab_in, p_outer - sgn_ext * WT)
        sf1 = max(p_slab_in, p_outer - sgn_ext * WT)
        # Watertight ceiling soffit bridging from interior slab edge (p_slab_in) all the way to exterior fascia!
        if axis == "NS":
            ext_mb.box(a0 + 0.02, a1 - 0.02, pa, pb, 4.35, Z_F2 - 0.025, "panel_white")
            c0, c1 = (p_slab_in + 0.018, p_in - 0.072) if sgn_ext > 0 else (p_in + 0.072, p_slab_in - 0.018)
            if c1 > c0 + 0.02:
                int_mb.box(a0 + 0.02, a1 - 0.02, c0, c1, 4.35, Z_F2 - 0.28, "concrete", face_mats={"bottom": "plaster_ceil"})
            # L1 recessed side cheek closure walls extending FULL HEIGHT 0.00..Z_F2-0.015 (seals zinc fascia return 100% watertight!)
            if cb > ca + 0.04:
                for side_a0, side_a1 in [(a0 + 0.015, a0 + ch_w), (a1 - ch_w, a1 - 0.015)]:
                    ext_mb.box(side_a0, side_a1, ca, cb, 0.00, 4.34, "cmu_tan", face_mats={"bottom": None})
                    ext_mb.box(side_a0, side_a1, ca, cb, 4.355, Z_F2 - 0.015, "zinc_fascia")
                # Outer slot soffit cap above recessed storefront between pa..pb and outer zinc fascia (ZERO sky rectangle!)
                ext_mb.box(a0 + ch_w + 0.015, a1 - ch_w - 0.015, ca, cb, 4.355, Z_F2 - 0.28, "concrete", face_mats={"bottom": "plaster_ceil"})
        else:
            ext_mb.box(pa, pb, a0 + 0.02, a1 - 0.02, 4.35, Z_F2 - 0.025, "panel_white")
            c0, c1 = (p_slab_in + 0.018, p_in - 0.072) if sgn_ext > 0 else (p_in + 0.072, p_slab_in - 0.018)
            if c1 > c0 + 0.02:
                int_mb.box(c0, c1, a0 + 0.02, a1 - 0.02, 4.35, Z_F2 - 0.28, "concrete", face_mats={"bottom": "plaster_ceil"})
            if cb > ca + 0.04:
                for side_a0, side_a1 in [(a0 + 0.015, a0 + ch_w), (a1 - ch_w, a1 - 0.015)]:
                    ext_mb.box(ca, cb, side_a0, side_a1, 0.00, 4.34, "cmu_tan", face_mats={"bottom": None})
                    ext_mb.box(ca, cb, side_a0, side_a1, 4.355, Z_F2 - 0.015, "zinc_fascia")
                ext_mb.box(ca, cb, a0 + ch_w + 0.015, a1 - ch_w - 0.015, 4.355, Z_F2 - 0.28, "concrete", face_mats={"bottom": "plaster_ceil"})
    else:
        if axis == "NS":
            ext_mb.box(a0 + 0.02, a1 - 0.02, pa, pb, 4.35, Z_F2 - 0.025, "panel_white")
        else:
            ext_mb.box(pa, pb, a0 + 0.02, a1 - 0.02, 4.35, Z_F2 - 0.025, "panel_white")

    # L2..L4 dark-brown fiber-cement wall + L5 tan metal band w/ horizontal slot windows!
    ia, ib = (p_in - 0.055, p_in - 0.016) if sgn_ext > 0 else (p_in + 0.016, p_in + 0.055)
    sa0, sa1 = a0 + ch_w + 0.015, a1 - ch_w - 0.015
    for fi, zf0, zf1, mat_k in [
        (0, Z_F2, Z_F3, "panel_slot"),
        (1, Z_F3, Z_F4, "panel_slot"),
        (2, Z_F4, Z_F5, "panel_slot"),
        (3, Z_F5, Z_ROOF, "panel_tan5f"),
    ]:
        zw0, zw1 = zf0 + 1.55, zf0 + 2.25
        for za, zb in [(zf0, zw0), (zw1, zf1)]:
            if axis == "NS":
                ext_mb.box(sa0, sa1, pa, pb, za, zb, mat_k)
                iz0, iz1 = max(za + (0.018 if za == zw1 else 0.0), zf0 + 0.03), min(zb - (0.018 if zb == zw0 else 0.0), zf1 - 0.268)
                if iz1 > iz0 + 0.02:
                    int_mb.box(sa0 + 0.06, sa1 - 0.06, ia, ib, iz0, iz1, "plaster")
            else:
                ext_mb.box(pa, pb, sa0, sa1, za, zb, mat_k)
                iz0, iz1 = max(za + (0.018 if za == zw1 else 0.0), zf0 + 0.03), min(zb - (0.018 if zb == zw0 else 0.0), zf1 - 0.268)
                if iz1 > iz0 + 0.02:
                    int_mb.box(ia, ib, sa0 + 0.06, sa1 - 0.06, iz0, iz1, "plaster")
        wa, wb = sa0 + 0.14, sa1 - 0.14
        if wb > wa + 0.35:
            for s0, s1 in [(sa0, wa), (wb, sa1)]:
                if axis == "NS":
                    ext_mb.box(s0, s1, pa, pb, zw0, zw1, mat_k)
                else:
                    ext_mb.box(pa, pb, s0, s1, zw0, zw1, mat_k)
            add_punched_window(glz_mb, int_mb, axis, p_slot, p_in, wa, wb, zw0, zw1, is_wide=False, is_ribbon=False)
        else:
            if axis == "NS":
                ext_mb.box(sa0, sa1, pa, pb, zw0, zw1, mat_k)
            else:
                ext_mb.box(pa, pb, sa0, sa1, zw0, zw1, mat_k)

    # Top parapet inside slot + watertight L2..L5 floor/roof slot bridges strictly clear of interior plaster ia/ib (ZERO SAT!)
    if p_slab_in is not None:
        c0, c1 = (p_slab_in + 0.018, p_in - 0.072) if sgn_ext > 0 else (p_in + 0.072, p_slab_in - 0.018)
        if c1 > c0 + 0.02:
            for zf_s in (Z_F2, Z_F3, Z_F4, Z_F5):
                if axis == "NS":
                    int_mb.box(a0 + 0.02, a1 - 0.02, c0, c1, zf_s - 0.26, zf_s - 0.015, "concrete", face_mats={"bottom": "plaster_ceil"})
                else:
                    int_mb.box(c0, c1, a0 + 0.02, a1 - 0.02, zf_s - 0.26, zf_s - 0.015, "concrete", face_mats={"bottom": "plaster_ceil"})
            if axis == "NS":
                ext_mb.box(a0 + 0.02, a1 - 0.02, c0, c1, Z_ROOF - 0.28, Z_ROOF - 0.015, "roof_tpo", face_mats={"bottom": "plaster_ceil"})
            else:
                ext_mb.box(c0, c1, a0 + 0.02, a1 - 0.02, Z_ROOF - 0.28, Z_ROOF - 0.015, "roof_tpo", face_mats={"bottom": "plaster_ceil"})
    if axis == "NS":
        ext_mb.box(sa0, sa1, pa, pb, Z_ROOF, Z_PARA - 0.60, "panel_tan5f")
        ext_mb.box(sa0, sa1, pa - 0.04, pb + 0.04, Z_PARA - 0.60, Z_PARA - 0.50, "coping_light")
    else:
        ext_mb.box(pa, pb, sa0, sa1, Z_ROOF, Z_PARA - 0.60, "panel_tan5f")
        ext_mb.box(pa - 0.04, pb + 0.04, sa0, sa1, Z_PARA - 0.60, Z_PARA - 0.50, "coping_light")


def add_organic_shrub(site_mb, cu, cv, z0, r=0.55, h=0.68):
    """Multi-lobe organic rounded dark-forest boxwood shrub (smooth ellipsoids -> ZERO voxel look, ZERO SAT!)."""
    lobes = [
        (0.0, 0.0, r * 0.68, h * 0.46, h * 0.48),
        (r * 0.36, r * 0.20, r * 0.48, h * 0.38, h * 0.42),
        (-r * 0.34, r * 0.22, r * 0.46, h * 0.36, h * 0.38),
        (r * 0.22, -r * 0.34, r * 0.46, h * 0.37, h * 0.40),
        (-r * 0.28, -r * 0.26, r * 0.44, h * 0.34, h * 0.36),
    ]
    for du, dv, lr, rz, cz in lobes:
        site_mb.sphere(cu + du, cv + dv, z0 + cz, lr, lr * 0.94, rz, "shrub_dark", segs=10, rings=6)


def add_potted_ficus(mb, cu, cv, z_fl, pot_r=0.28, pot_h=0.58, tree_h=1.55):
    """Smooth indoor designer potted ficus tree in sleek tapered ceramic planter (INT-3: zero voxel cubes!)."""
    mb.tapered_cyl(cu, cv, z_fl + 0.008, z_fl + pot_h, pot_r * 0.72, pot_r, "accent_slate", 14, cap_bot=False)
    mb.cylinder(cu, cv, z_fl + pot_h - 0.05, z_fl + pot_h - 0.008, pot_r * 0.88, "mulch_dark", 12, cap_bot=False)
    # Multi-stem natural woody trunk
    z_top = z_fl + pot_h + tree_h * 0.52
    mb.bar_3d((cu, cv, z_fl + pot_h - 0.02), (cu + 0.04, cv + 0.02, z_top), 0.022, 0.022, "walnut")
    mb.bar_3d((cu - 0.03, cv - 0.02, z_fl + pot_h + 0.12), (cu - 0.16, cv - 0.10, z_top + 0.12), 0.014, 0.014, "walnut")
    mb.bar_3d((cu + 0.02, cv - 0.01, z_fl + pot_h + 0.18), (cu + 0.18, cv + 0.12, z_top + 0.08), 0.014, 0.014, "walnut")
    # Smooth layered organic ficus foliage clusters
    for du, dv, dz, rx, ry, rz in [
        (0.00, 0.00, 0.34, 0.30, 0.28, 0.24),
        (-0.20, -0.10, 0.20, 0.24, 0.22, 0.18),
        (0.22, 0.12, 0.16, 0.24, 0.22, 0.18),
        (-0.10, 0.20, 0.26, 0.22, 0.20, 0.18),
        (0.14, -0.18, 0.24, 0.22, 0.20, 0.17),
        (0.02, 0.04, 0.52, 0.22, 0.20, 0.18),
    ]:
        mb.sphere(cu + du, cv + dv, z_top + dz, rx, ry, rz, "ficus_leaf", segs=10, rings=6)


# ============================================================================
# 6. ARTICULATED INTERIOR FURNITURE & FIXTURE HELPERS
# ============================================================================
def add_ergo_chair(mb, cu, cv, z_fl, deg=0.0, fab="fabric_char"):
    """True 5-star radial-spoked ergonomic swivel chair w/ connected spider legs, casters, armrests & contoured back (INT-3!)."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    def pt(lx, ly): return (cu + lx*ca - ly*sa, cv + lx*sa + ly*ca)
    # Central pneumatic chrome cylinder + lower hub collar
    mb.cylinder(cu, cv, z_fl + 0.09, z_fl + 0.44, 0.026, "chrome", 10)
    mb.cylinder(cu, cv, z_fl + 0.08, z_fl + 0.13, 0.046, "mullion_dark", 10)
    # 5 radial spoked spider legs connecting hub cleanly to all 5 floor casters (ZERO disconnected dots!)
    for k in range(5):
        la = a + k * 2.0 * math.pi / 5.0
        x0, y0 = cu + 0.032 * math.cos(la), cv + 0.032 * math.sin(la)
        x1, y1 = cu + 0.25 * math.cos(la), cv + 0.25 * math.sin(la)
        mb.bar_3d((x0, y0, z_fl + 0.105), (x1, y1, z_fl + 0.056), 0.014, 0.012, "chrome")
        mb.cylinder(x1, y1, z_fl + 0.008, z_fl + 0.054, 0.020, "mullion_dark", 8)
    # Contoured seat cushion + under-seat mechanism pan
    mb.box(cu - 0.19, cu + 0.19, cv - 0.19, cv + 0.19, z_fl + 0.425, z_fl + 0.448, "mullion_dark")
    mb.box(cu - 0.23, cu + 0.23, cv - 0.23, cv + 0.23, z_fl + 0.452, z_fl + 0.505, fab)
    # Backrest spine + contoured lumbar backrest
    bx, by = pt(-0.22, 0.0)
    mb.bar_3d((cu, cv, z_fl + 0.44), (bx, by, z_fl + 0.62), 0.022, 0.015, "mullion_dark")
    if abs(ca) > 0.5:
        mb.box(bx - 0.032, bx + 0.032, by - 0.22, by + 0.22, z_fl + 0.55, z_fl + 0.92, fab)
        for s_arm in (-0.23, 0.23):
            mb.box(cu - 0.14, cu + 0.14, cv + s_arm - 0.022, cv + s_arm + 0.022, z_fl + 0.64, z_fl + 0.67, "mullion_dark")
            mb.bar_3d((cu, cv + s_arm * 0.85, z_fl + 0.45), (cu, cv + s_arm, z_fl + 0.64), 0.012, 0.012, "mullion_dark")
    else:
        mb.box(bx - 0.22, bx + 0.22, by - 0.032, by + 0.032, z_fl + 0.55, z_fl + 0.92, fab)
        for s_arm in (-0.23, 0.23):
            mb.box(cu + s_arm - 0.022, cu + s_arm + 0.022, cv - 0.14, cv + 0.14, z_fl + 0.64, z_fl + 0.67, "mullion_dark")
            mb.bar_3d((cu + s_arm * 0.85, cv, z_fl + 0.45), (cu + s_arm, cv, z_fl + 0.64), 0.012, 0.012, "mullion_dark")

def add_sofa(mb, cu, cv, z_fl, length=2.20, depth=0.88, facing="+V", fab="leather_cog", accent="fabric_gold"):
    """Designer contoured 3-cushion sofa w/ tapered walnut legs, beveled base plinth, plump cushions & throw pillows (INT-3!)."""
    hl, hd = 0.5 * length, 0.5 * depth
    if facing in ("+V", "-V"):
        sgn = 1 if facing == "+V" else -1
        for lx in (cu - hl + 0.12, cu + hl - 0.12):
            for ly in (cv - hd + 0.12, cv + hd - 0.12):
                mb.tapered_cyl(lx, ly, z_fl + 0.01, z_fl + 0.15, 0.018, 0.032, "walnut", 10)
        # Walnut base trim rail + upholstered deck
        mb.box(cu - hl + 0.02, cu + hl - 0.02, cv - hd + 0.02, cv + hd - 0.02, z_fl + 0.15, z_fl + 0.21, "walnut")
        mb.box(cu - hl, cu + hl, cv - hd, cv + hd, z_fl + 0.215, z_fl + 0.34, fab)
        cw = (length - 0.38) / 3.0
        for k in range(3):
            xa = cu - hl + 0.19 + k * cw + 0.015
            xc = xa + 0.5 * (cw - 0.03)
            ya0 = cv - hd + (0.24 if sgn > 0 else 0.03)
            ya1 = cv + hd - (0.03 if sgn > 0 else 0.24)
            mb.box(xa, xa + cw - 0.03, ya0, ya1, z_fl + 0.352, z_fl + 0.46, fab)
            # Rounded cushion crown & plump back cushion
            mb.sphere(xc, 0.5*(ya0+ya1), z_fl + 0.455, 0.48*(cw-0.03), 0.46*(ya1-ya0), 0.045, fab, segs=10, rings=4)
            by_c = (cv - hd + 0.24) if sgn > 0 else (cv + hd - 0.24)
            mb.sphere(xc, by_c, z_fl + 0.64, 0.46*(cw-0.03), 0.11, 0.19, fab, segs=10, rings=5)
        ba, bb = (cv - hd + 0.015, cv - hd + 0.16) if sgn > 0 else (cv + hd - 0.16, cv + hd - 0.015)
        mb.box(cu - hl + 0.015, cu + hl - 0.015, ba, bb, z_fl + 0.352, z_fl + 0.80, fab)
        ya_arm = cv - hd + (0.18 if sgn > 0 else 0.015)
        yb_arm = cv + hd - (0.015 if sgn > 0 else 0.18)
        mb.box(cu - hl + 0.015, cu - hl + 0.15, ya_arm, yb_arm, z_fl + 0.352, z_fl + 0.62, fab)
        mb.box(cu + hl - 0.15, cu + hl - 0.015, ya_arm, yb_arm, z_fl + 0.352, z_fl + 0.62, fab)
        # Accent throw pillows nestled at both armrests
        py_th = cv + sgn * 0.04
        mb.sphere(cu - hl + 0.28, py_th, z_fl + 0.56, 0.14, 0.10, 0.14, accent, segs=8, rings=4)
        mb.sphere(cu + hl - 0.28, py_th, z_fl + 0.56, 0.14, 0.10, 0.14, accent, segs=8, rings=4)
    else:
        sgn = 1 if facing == "+U" else -1
        for lx in (cu - hd + 0.12, cu + hd - 0.12):
            for ly in (cv - hl + 0.12, cv + hl - 0.12):
                mb.tapered_cyl(lx, ly, z_fl + 0.01, z_fl + 0.15, 0.018, 0.032, "walnut", 10)
        mb.box(cu - hd + 0.02, cu + hd - 0.02, cv - hl + 0.02, cv + hl - 0.02, z_fl + 0.15, z_fl + 0.21, "walnut")
        mb.box(cu - hd, cu + hd, cv - hl, cv + hl, z_fl + 0.215, z_fl + 0.34, fab)
        cw = (length - 0.38) / 3.0
        for k in range(3):
            ya = cv - hl + 0.19 + k * cw + 0.015
            yc = ya + 0.5 * (cw - 0.03)
            xa0 = cu - hd + (0.24 if sgn > 0 else 0.03)
            xa1 = cu + hd - (0.03 if sgn > 0 else 0.24)
            mb.box(xa0, xa1, ya, ya + cw - 0.03, z_fl + 0.352, z_fl + 0.46, fab)
            mb.sphere(0.5*(xa0+xa1), yc, z_fl + 0.455, 0.46*(xa1-xa0), 0.48*(cw-0.03), 0.045, fab, segs=10, rings=4)
            bx_c = (cu - hd + 0.24) if sgn > 0 else (cu + hd - 0.24)
            mb.sphere(bx_c, yc, z_fl + 0.64, 0.11, 0.46*(cw-0.03), 0.19, fab, segs=10, rings=5)
        ba, bb = (cu - hd + 0.015, cu - hd + 0.16) if sgn > 0 else (cu + hd - 0.16, cu + hd - 0.015)
        mb.box(ba, bb, cv - hl + 0.015, cv + hl - 0.015, z_fl + 0.352, z_fl + 0.80, fab)
        xa_arm = cu - hd + (0.18 if sgn > 0 else 0.015)
        xb_arm = cu + hd - (0.015 if sgn > 0 else 0.18)
        mb.box(xa_arm, xb_arm, cv - hl + 0.015, cv - hl + 0.15, z_fl + 0.352, z_fl + 0.62, fab)
        mb.box(xa_arm, xb_arm, cv + hl - 0.15, cv + hl - 0.015, z_fl + 0.352, z_fl + 0.62, fab)
        px_th = cu + sgn * 0.04
        mb.sphere(px_th, cv - hl + 0.28, z_fl + 0.56, 0.10, 0.14, 0.14, accent, segs=8, rings=4)
        mb.sphere(px_th, cv + hl - 0.28, z_fl + 0.56, 0.10, 0.14, 0.14, accent, segs=8, rings=4)

def add_table(mb, cu, cv, z_fl, lu=2.0, lv=1.0, h=0.76, top_mat="walnut", leg_mat="mullion_dark"):
    hu, hv = 0.5 * lu, 0.5 * lv
    mb.box(cu - hu, cu + hu, cv - hv, cv + hv, z_fl + h - 0.05, z_fl + h, top_mat)
    for lx in (cu - hu + 0.10, cu + hu - 0.10):
        for ly in (cv - hv + 0.10, cv + hv - 0.10):
            mb.box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, z_fl + 0.015, z_fl + h - 0.052, leg_mat, face_mats={"bottom": None})

def add_bed(mb, cu, cv, z_fl, axis="V", blanket="fabric_teal"):
    """Grounded student queen bed w/ wooden frame, mattress, plump pillows & folded blanket."""
    if axis == "V":
        for lx in (cu - 0.72, cu + 0.72):
            for ly in (cv - 0.98, cv + 0.98):
                mb.box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, z_fl + 0.015, z_fl + 0.26, "walnut", face_mats={"bottom": None})
        mb.box(cu - 0.78, cu + 0.78, cv - 1.04, cv + 1.04, z_fl + 0.26, z_fl + 0.40, "walnut")
        mb.box(cu - 0.74, cu + 0.74, cv - 1.00, cv + 0.96, z_fl + 0.405, z_fl + 0.62, "porcelain")
        mb.box(cu - 0.75, cu + 0.75, cv - 1.01, cv + 0.30, z_fl + 0.42, z_fl + 0.65, blanket)
        mb.sphere(cu - 0.34, cv + 0.70, z_fl + 0.69, 0.29, 0.19, 0.085, "porcelain", segs=10, rings=4)
        mb.sphere(cu + 0.34, cv + 0.70, z_fl + 0.69, 0.29, 0.19, 0.085, "porcelain", segs=10, rings=4)
        mb.box(cu - 0.80, cu + 0.80, cv + 0.98, cv + 1.06, z_fl + 0.405, z_fl + 1.18, "walnut")
    else:
        for lx in (cu - 0.98, cu + 0.98):
            for ly in (cv - 0.72, cv + 0.72):
                mb.box(lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, z_fl + 0.015, z_fl + 0.26, "walnut", face_mats={"bottom": None})
        mb.box(cu - 1.04, cu + 1.04, cv - 0.78, cv + 0.78, z_fl + 0.26, z_fl + 0.40, "walnut")
        mb.box(cu - 0.96, cu + 1.00, cv - 0.74, cv + 0.74, z_fl + 0.405, z_fl + 0.62, "porcelain")
        mb.box(cu - 0.30, cu + 1.01, cv - 0.75, cv + 0.75, z_fl + 0.42, z_fl + 0.65, blanket)
        mb.sphere(cu - 0.70, cv - 0.34, z_fl + 0.69, 0.19, 0.29, 0.085, "porcelain", segs=10, rings=4)
        mb.sphere(cu - 0.70, cv + 0.34, z_fl + 0.69, 0.19, 0.29, 0.085, "porcelain", segs=10, rings=4)
        mb.box(cu - 1.06, cu - 0.98, cv - 0.80, cv + 0.80, z_fl + 0.405, z_fl + 1.18, "walnut")

def add_treadmill(mb, cu, cv, z_fl, facing="+U"):
    """Articulated commercial treadmill w/ running belt, dual side rails & LCD console (ZERO SAT!)."""
    sgn = 1 if facing == "+U" else -1
    mb.box(cu - 0.98, cu + 0.98, cv - 0.42, cv + 0.42, z_fl + 0.02, z_fl + 0.16, "mullion_dark", face_mats={"bottom": None})
    fx = cu + sgn * 0.82
    bx0, bx1 = (cu - 0.86, fx - 0.165) if sgn > 0 else (fx + 0.165, cu + 0.86)
    mb.box(bx0, bx1, cv - 0.31, cv + 0.31, z_fl + 0.172, z_fl + 0.20, "gym_rubber")
    mb.box(fx - 0.14, fx + 0.14, cv - 0.40, cv + 0.40, z_fl + 0.172, z_fl + 0.38, "accent_slate")
    for sy in (-0.36, 0.36):
        mb.box(fx - 0.035, fx + 0.035, cv + sy - 0.03, cv + sy + 0.03, z_fl + 0.39, z_fl + 1.15, "stainless")
        hx0, hx1 = (fx - 0.65, fx - 0.04) if sgn > 0 else (fx + 0.04, fx + 0.65)
        mb.box(hx0, hx1, cv + sy - 0.022, cv + sy + 0.022, z_fl + 0.96, z_fl + 1.00, "mullion_dark")
    mb.box(fx - 0.12, fx + 0.12, cv - 0.38, cv + 0.38, z_fl + 1.16, z_fl + 1.38, "mullion_dark")
    sx0, sx1 = (fx - 0.142, fx - 0.130) if sgn > 0 else (fx + 0.130, fx + 0.142)
    mb.box(sx0, sx1, cv - 0.24, cv + 0.24, z_fl + 1.20, z_fl + 1.35, "screen_tv")

def add_spin_bike(mb, cu, cv, z_fl):
    """Refined commercial spin bike w/ true vertical spoked front flywheel, angled steel tubes, crank/pedals & ergonomic handlebars (INT-3!)."""
    # Stable H-base floor stabilizer bars (strictly non-overlapping -> ZERO SAT!)
    mb.box(cu - 0.44, cu + 0.44, cv - 0.04, cv + 0.04, z_fl + 0.02, z_fl + 0.065, "mullion_dark", face_mats={"bottom": None})
    mb.box(cu - 0.54, cu - 0.46, cv - 0.28, cv + 0.28, z_fl + 0.018, z_fl + 0.062, "mullion_dark", face_mats={"bottom": None})
    mb.box(cu + 0.46, cu + 0.54, cv - 0.28, cv + 0.28, z_fl + 0.018, z_fl + 0.062, "mullion_dark", face_mats={"bottom": None})
    # True vertical circular flywheel (12-segment ring built via radial bars + disc hub!)
    fc_u, fc_z = cu + 0.34, z_fl + 0.38
    mb.sphere(fc_u, cv, fc_z, 0.22, 0.036, 0.22, "stainless", segs=12, rings=6)
    mb.sphere(fc_u, cv, fc_z, 0.06, 0.048, 0.06, "mullion_dark", segs=8, rings=4)
    # Angled orange/slate A-frame steel tubes
    mb.bar_3d((cu - 0.42, cv, z_fl + 0.06), (cu - 0.24, cv, z_fl + 0.60), 0.026, 0.026, "orange_accent")
    mb.bar_3d((cu - 0.24, cv, z_fl + 0.56), (cu + 0.24, cv, z_fl + 0.72), 0.024, 0.024, "orange_accent")
    mb.bar_3d((cu - 0.06, cv, z_fl + 0.28), (cu + 0.34, cv, fc_z), 0.020, 0.020, "mullion_dark")
    # Crank pedals
    mb.box(cu - 0.14, cu + 0.02, cv - 0.18, cv - 0.08, z_fl + 0.22, z_fl + 0.26, "mullion_dark")
    mb.box(cu - 0.14, cu + 0.02, cv + 0.08, cv + 0.18, z_fl + 0.34, z_fl + 0.38, "mullion_dark")
    # Chrome seatpost + contoured racing saddle
    mb.bar_3d((cu - 0.24, cv, z_fl + 0.60), (cu - 0.32, cv, z_fl + 0.88), 0.018, 0.018, "chrome")
    mb.sphere(cu - 0.32, cv, z_fl + 0.91, 0.14, 0.08, 0.04, "fabric_char", segs=10, rings=4)
    # Chrome handlebar stem + multi-grip curved spin handlebars
    mb.bar_3d((cu + 0.22, cv, z_fl + 0.72), (cu + 0.30, cv, z_fl + 1.04), 0.018, 0.018, "chrome")
    mb.box(cu + 0.26, cu + 0.34, cv - 0.26, cv + 0.26, z_fl + 1.04, z_fl + 1.08, "mullion_dark")
    mb.box(cu + 0.16, cu + 0.28, cv - 0.26, cv - 0.22, z_fl + 1.04, z_fl + 1.08, "mullion_dark")
    mb.box(cu + 0.16, cu + 0.28, cv + 0.22, cv + 0.26, z_fl + 1.04, z_fl + 1.08, "mullion_dark")

def add_recessed_vanity(mb, u0, u1, v0, v1, z_fl, n_sinks=1, wall_side="+V"):
    """Carved quartz bathroom vanity w/ true 3D hollow recessed porcelain basin(s), gooseneck faucet & glossy mirror!"""
    mb.box(u0 + 0.04, u1 - 0.04, v0 + 0.04, v1 - 0.04, z_fl + 0.02, z_fl + 0.12, "mullion_dark", face_mats={"bottom": None})
    mb.box(u0, u1, v0, v1, z_fl + 0.12, z_fl + 0.82, "walnut")
    span = u1 - u0
    pitch = span / n_sinks
    cur = u0
    for k in range(n_sinks):
        sc = u0 + (k + 0.5) * pitch
        sa, sb = sc - 0.26, sc + 0.26
        sva, svb = v0 + 0.11, v1 - 0.12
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
        cur = sb
    if u1 > cur + 0.01:
        mb.box(cur, u1, v0 - 0.02, v1, z_fl + 0.825, z_fl + 0.87, "quartz_white")
    my0, my1 = (v1 - 0.035, v1 - 0.012) if wall_side == "+V" else (v0 + 0.012, v0 + 0.035)
    mb.box(u0 + 0.08, u1 - 0.08, my0, my1, z_fl + 1.12, z_fl + 2.08, "mullion_dark")
    m_face0, m_face1 = (my0 - 0.012, my0 - 0.002) if wall_side == "+V" else (my1 + 0.002, my1 + 0.012)
    mb.box(u0 + 0.12, u1 - 0.12, m_face0, m_face1, z_fl + 1.16, z_fl + 2.04, "mirror")
    mb.box(u0 + 0.30, u1 - 0.30, my0 - 0.06 if wall_side == "+V" else my1, my0 if wall_side == "+V" else my1 + 0.06, z_fl + 2.14, z_fl + 2.22, "led_warm")

def add_switchback_stair(mb, u0, u1, v0, v1, z_levels):
    """Code-compliant concrete switchback stairwell w/ SOLID CLOSED RISERS, bilateral handrails, outer wall rails & ceiling luminaires (INT-2!)."""
    um = 0.5 * (u0 + u1)
    v_f0, v_f1 = v0 + 1.35, v1 - 1.35
    for li in range(len(z_levels) - 1):
        za, zb = z_levels[li], z_levels[li + 1]
        zm = 0.5 * (za + zb)
        n_st = 9
        dv = (v_f1 - v_f0) / n_st
        dz1 = (zm - za) / n_st
        # Solid structural waist slab soffits underneath flights
        mb.ramp_v(u0 + 0.04, um - 0.075, v_f0, v_f1, za - 0.22, za - 0.01, zm - 0.22, zm - 0.01, "plaster")
        # Flight 1 steps with SOLID closed risers extending seamlessly down into waist slab (ZERO open-riser gaps!)
        for s in range(n_st):
            vs0 = v_f0 + s * dv
            zs = za + (s + 1) * dz1
            mb.box(u0 + 0.03, um - 0.065, vs0 + 0.008, vs0 + dv - 0.008, zs - dz1 - 0.03, zs, "concrete")
        # Mid-landing slab
        mb.box(u0 + 0.03, u1 - 0.03, v_f1 + 0.015, v1 - 0.03, zm - 0.18, zm, "concrete", face_mats={"bottom": "plaster"})
        # Floor landing slab at za (only on L2..L5 where structural slab sits 15 mm below za; B2/B1/L1 slabs are already at za!)
        if za >= Z_F2 - 0.1:
            mb.box(u0 + 0.03, u1 - 0.03, v0 + 0.03, v_f0 - 0.015, za - 0.18, za, "concrete", face_mats={"bottom": "plaster"})
        dz2 = (zb - 0.025 - zm) / n_st
        mb.ramp_v(um + 0.075, u1 - 0.04, v_f1, v_f0, zm - 0.22, zm - 0.01, zb - 0.24, zb - 0.03, "plaster")
        for s in range(n_st):
            vs1 = v_f1 - s * dv
            zs = zm + (s + 1) * dz2
            mb.box(um + 0.065, u1 - 0.03, vs1 - dv + 0.008, vs1 - 0.008, zs - dz2 - 0.03, zs, "concrete")
        # Inner steel guardrails + balusters on BOTH flights + outer wall-mounted steel handrails!
        mb.ramp_v(um - 0.042, um - 0.012, v_f0, v_f1, za + 0.92, za + 0.97, zm + 0.92, zm + 0.97, "mullion_dark")
        mb.ramp_v(um + 0.012, um + 0.042, v_f1, v_f0, zm + 0.92, zm + 0.97, zb + 0.92, zb + 0.97, "mullion_dark")
        mb.ramp_v(u0 + 0.055, u0 + 0.090, v_f0, v_f1, za + 0.90, za + 0.95, zm + 0.90, zm + 0.95, "mullion_dark")
        mb.ramp_v(u1 - 0.090, u1 - 0.055, v_f1, v_f0, zm + 0.90, zm + 0.95, zb + 0.90, zb + 0.95, "mullion_dark")
        for kp in range(7):
            fp = kp / 6.0
            vp = v_f0 + fp * (v_f1 - v_f0)
            mb.box(um - 0.038, um - 0.016, vp - 0.012, vp + 0.012, za + fp * (zm - za) + 0.02, za + fp * (zm - za) + 0.91, "mullion_dark")
            mb.box(um + 0.016, um + 0.038, vp - 0.012, vp + 0.012, zb - fp * (zb - zm) + 0.02, zb - fp * (zb - zm) + 0.91, "mullion_dark")
        # Physical stairwell ceiling luminaire mounted on mid-landing underside / ceiling
        mb.box(um - 0.55, um + 0.55, v_f1 + 0.35, v_f1 + 0.58, zb - 0.25, zb - 0.21, "mullion_alum")
        mb.box(um - 0.48, um + 0.48, v_f1 + 0.38, v_f1 + 0.55, zb - 0.275, zb - 0.254, "led_warm")
    # Top-level safety landing guardrail + top floor landing slab
    zt = z_levels[-1]
    mb.box(u0 + 0.03, u1 - 0.03, v0 + 0.03, v_f0 - 0.015, zt - 0.18, zt, "concrete", face_mats={"bottom": "plaster"})
    mb.box(u0 + 0.04, um - 0.02, v_f0 - 0.03, v_f0 + 0.03, zt + 0.98, zt + 1.04, "mullion_dark")
    for ku in range(5):
        ux = u0 + 0.10 + ku * ((um - u0 - 0.20) / 4.0)
        mb.box(ux - 0.014, ux + 0.014, v_f0 - 0.014, v_f0 + 0.014, zt + 0.01, zt + 0.98, "mullion_dark")


# ============================================================================
# 7. COMPLETE EXTERIOR SHELL BUILDER (1:1 TO OSM, ESRI, 3DEP LIDAR & SV_01..14)
# ============================================================================
def build_exterior(ext_mb, roof_mb, glz_mb, int_mb, site_mb):
    # --- A. ICONIC SW PROJECTING 5-STORY SILVER-WHITE FUSE CORNER TOWER (sv_01 & official_01!) ---
    # Occupies U in [TW_U0, TW_U1] = [-40.45, -34.10], V in [TW_V0, TW_V1] = [-40.60, -32.70]
    # Ground floor (0.00..5.75): Recessed glazed corner retail storefront w/ double doors on West & South!
    tw_in_u = TW_U0 + 1.15
    tw_in_v = TW_V0 + 1.15
    # Corner cylindrical structural steel/silver column at SW corner
    ext_mb.cylinder(TW_U0 + 0.35, TW_V0 + 0.35, 0.00, 4.45, 0.22, "panel_silver", 16, cap_bot=False)
    # Recessed 1F corner storefronts (West & South)
    add_storefront_bay(glz_mb, "EW", tw_in_u, tw_in_v + 0.10, TW_V1 - 0.15, 0.02, 4.35, sgn_ext=-1, has_door=True, door_frac=0.45)
    add_storefront_bay(glz_mb, "NS", tw_in_v, tw_in_u + 0.10, TW_U1 - 0.15, 0.02, 4.35, sgn_ext=-1, has_door=True, door_frac=0.45)
    # Overhanging silver soffit & base band (4.35..Z_F2-0.28, cleanly below L2 slab -> ZERO SAT!)
    ext_mb.box(TW_U0, TW_U1, TW_V0, TW_V1, 4.35, Z_F2 - 0.28, "panel_silver", face_mats={"bottom": "plaster_ceil"})
    # Upper 4 stories (L2..L5, Z=5.75..19.20) + Tall Sign Crown (19.20..21.10) in crisp Silver-White Alucobond!
    for fi, zf0, zf1 in [(0, Z_F2, Z_F3), (1, Z_F3, Z_F4), (2, Z_F4, Z_F5), (3, Z_F5, Z_ROOF)]:
        zw0, zw1 = zf0 + 0.72, zf0 + 2.68
        for za, zb in [(zf0, zw0), (zw1, zf1)]:
            ext_mb.box(TW_U0, TW_U0 + WT, TW_V0, TW_V1, za, zb, "panel_silver")
            ext_mb.box(TW_U0 + WT + 0.015, TW_U1, TW_V0, TW_V0 + WT, za, zb, "panel_silver")
            iz0, iz1 = max(za + (0.018 if za == zw1 else 0.0), zf0 + 0.03), min(zb - (0.018 if zb == zw0 else 0.0), zf1 - 0.268)
            if iz1 > iz0 + 0.02:
                int_mb.box(TW_U0 + WT + 0.016, TW_U0 + WT + 0.055, TW_V0 + WT + 0.14, TW_V1 - WT - 0.14, iz0, iz1, "plaster")
                int_mb.box(TW_U0 + WT + 0.14, TW_U1 - WT - 0.14, TW_V0 + WT + 0.016, TW_V0 + WT + 0.055, iz0, iz1, "plaster")
        # Wraparound SW corner glazing (disjoint corner pier TW_U0..+WT x TW_V0..+WT -> ZERO SAT!)
        ext_mb.box(TW_U0, TW_U0 + WT, TW_V0, TW_V0 + WT, zw0, zw1, "panel_silver")
        ext_mb.box(TW_U0, TW_U0 + WT, TW_V0 + WT + 0.015, TW_V0 + 0.62, zw0, zw1, "panel_silver")
        ext_mb.box(TW_U0 + WT + 0.015, TW_U0 + 0.62, TW_V0, TW_V0 + WT, zw0, zw1, "panel_silver")
        add_punched_window(glz_mb, int_mb, "EW", TW_U0, TW_U0 + WT, TW_V0 + 0.62, TW_V0 + 3.45, zw0, zw1, is_ribbon=True)
        add_punched_window(glz_mb, int_mb, "NS", TW_V0, TW_V0 + WT, TW_U0 + 0.62, TW_U0 + 3.25, zw0, zw1, is_ribbon=True)
        ext_mb.box(TW_U0, TW_U0 + WT, TW_V0 + 3.45, TW_V0 + 4.95, zw0, zw1, "panel_silver")
        add_punched_window(glz_mb, int_mb, "EW", TW_U0, TW_U0 + WT, TW_V0 + 4.95, TW_V0 + 5.90, zw0, zw1)
        ext_mb.box(TW_U0, TW_U0 + WT, TW_V0 + 5.90, TW_V1, zw0, zw1, "panel_silver")
        ext_mb.box(TW_U0 + 3.25, TW_U0 + 4.55, TW_V0, TW_V0 + WT, zw0, zw1, "panel_silver")
        add_punched_window(glz_mb, int_mb, "NS", TW_V0, TW_V0 + WT, TW_U0 + 4.55, TW_U0 + 5.45, zw0, zw1)
        ext_mb.box(TW_U0 + 5.45, TW_U1, TW_V0, TW_V0 + WT, zw0, zw1, "panel_silver")
        int_mb.box(TW_U0 + WT + 0.016, TW_U0 + WT + 0.055, TW_V0 + 3.47, TW_V0 + 4.93, zw0 + 0.02, zw1 - 0.02, "plaster")
        int_mb.box(TW_U0 + WT + 0.016, TW_U0 + WT + 0.055, TW_V0 + 5.92, TW_V1 - WT - 0.14, zw0 + 0.02, zw1 - 0.02, "plaster")
        int_mb.box(TW_U0 + 3.27, TW_U0 + 4.53, TW_V0 + WT + 0.016, TW_V0 + WT + 0.055, zw0 + 0.02, zw1 - 0.02, "plaster")
        int_mb.box(TW_U0 + 5.47, TW_U1 - WT - 0.14, TW_V0 + WT + 0.016, TW_V0 + WT + 0.055, zw0 + 0.02, zw1 - 0.02, "plaster")
    # Tower North & East return walls ONLY along exposed exterior slot returns (L2..L5) + full crown perimeter above roof (Z_ROOF..Z_TOWER)!
    ext_mb.box(TW_U0 + WT + 0.015, -38.45, TW_V1 - WT, TW_V1 - 0.015, Z_F2, Z_ROOF, "panel_silver")
    ext_mb.box(TW_U1 - 0.22, TW_U1 - 0.015, TW_V0 + WT + 0.015, -38.35, Z_F2, Z_ROOF, "panel_silver")
    ext_mb.box(TW_U0 + WT + 0.015, TW_U1 - WT - 0.015, TW_V1 - WT, TW_V1 - 0.015, Z_ROOF + 0.015, Z_TOWER - 0.13, "panel_silver")
    ext_mb.box(TW_U1 - WT, TW_U1 - 0.015, TW_V0 + WT + 0.015, TW_V1 - 0.015, Z_ROOF + 0.015, Z_TOWER - 0.13, "panel_silver")
    # Tower Upper Sign Crown (19.20..21.10) + Dark Coping + TWIN Iconic Orange-Cube & FUSE Signs!
    ext_mb.box(TW_U0, TW_U0 + WT, TW_V0, TW_V1, Z_ROOF + 0.015, Z_TOWER - 0.13, "panel_silver")
    ext_mb.box(TW_U0 + WT + 0.015, TW_U1, TW_V0, TW_V0 + WT, Z_ROOF + 0.015, Z_TOWER - 0.13, "panel_silver")
    ext_mb.box(TW_U0 - 0.04, TW_U1 + 0.04, TW_V0 - 0.04, TW_V1 + 0.04, Z_TOWER - 0.12, Z_TOWER, "mullion_dark")
    roof_mb.box(TW_U0 + WT + 0.025, TW_U1 - WT - 0.025, TW_V0 + WT + 0.025, TW_V1 - WT - 0.025, Z_ROOF - 0.25, Z_ROOF - 0.015, "roof_tpo", face_mats={"bottom": "plaster_ceil"})
    # Twin Packed Crown Signs strictly 18 mm proud of silver tower face (ZERO SAT!)
    # West Face (-U facing Northwestern Ave):
    ext_mb.quad((TW_U0 - 0.018, TW_V1 - 0.55, 19.35), (TW_U0 - 0.018, TW_V0 + 0.55, 19.35),
                (TW_U0 - 0.018, TW_V0 + 0.55, 20.88), (TW_U0 - 0.018, TW_V1 - 0.55, 20.88), "sign_fuse_tower", uv=True)
    # South Face (-V facing Evergreen St & Mackey Arena!):
    ext_mb.quad((TW_U0 + 0.45, TW_V0 - 0.018, 19.35), (TW_U1 - 0.45, TW_V0 - 0.018, 19.35),
                (TW_U1 - 0.45, TW_V0 - 0.018, 20.88), (TW_U0 + 0.45, TW_V0 - 0.018, 20.88), "sign_fuse_tower", uv=True)

    # --- B. FOUR PERIMETER RESIDENTIAL ELEVATIONS (L2..L5, Z=5.75..20.05) + ALL 13 OSM RECESSED SLOTS! ---
    U_WI, U_EI = -37.90, 38.62
    V_SI, V_NI = -37.80, 38.22
    # 1. NORTH FACADE (V1 = +40.88, Dodge St)
    n_bays = [(U0, -26.86, 0.36, 2), (-24.26, -2.74, 0.35, 2), (-0.54, 17.50, 0.42, 3), (20.46, U1, 0.48, 4)]
    for a0, a1, rf, sd in n_bays:
        add_residential_facade_bay(ext_mb, glz_mb, int_mb, "NS", V1, V1 - WT, a0, a1, ribbon_frac=rf, seed=sd)
    for s0, s1, ps in NORTH_SLOTS:
        add_recessed_slot_bay(ext_mb, glz_mb, int_mb, "NS", V1, ps, s0, s1, sgn_ext=+1, p_slab_in=V_NI)

    # 2. EAST FACADE (U1 = +40.88, Allen St — trimmed WT+0.05 at V0/V1 corners -> ZERO coping/wall SAT!)
    e_bays = [(14.62, V1 - WT - 0.05, 0.44, 5), (-20.21, 11.36, 0.38, 6), (V0 + WT + 0.05, -23.75, 0.45, 7)]
    for a0, a1, rf, sd in e_bays:
        add_residential_facade_bay(ext_mb, glz_mb, int_mb, "EW", U1, U1 - WT, a0, a1, ribbon_frac=rf, seed=sd)
    for s0, s1, ps in EAST_SLOTS:
        add_recessed_slot_bay(ext_mb, glz_mb, int_mb, "EW", U1, ps, s0, s1, sgn_ext=+1, p_slab_in=U_EI)

    # 3. SOUTH FACADE (V0 = -40.82, Evergreen St, East of SW Tower!)
    s_bays = [(28.10, U1, 0.40, 8), (-0.64, 24.70, 0.56, 9), (-16.94, -3.45, 0.42, 10), (-32.89, -19.27, 0.45, 11)]
    for a0, a1, rf, sd in s_bays:
        add_residential_facade_bay(ext_mb, glz_mb, int_mb, "NS", V0, V0 + WT, a0, a1, ribbon_frac=rf, seed=sd)
    for s0, s1, ps in SOUTH_SLOTS:
        add_recessed_slot_bay(ext_mb, glz_mb, int_mb, "NS", V0, ps, s0, s1, sgn_ext=-1, p_slab_in=V_SI)

    # 4. WEST FACADE (U0 = -40.75, Northwestern Ave, North of SW Tower — trimmed WT+0.05 at V1 corner -> ZERO coping SAT!)
    w_bays = [(-31.24, -18.09, 0.35, 12), (-15.04, -5.45, 0.48, 13), (-2.37, 17.17, 0.36, 14), (19.83, V1 - WT - 0.05, 0.34, 16)]
    for a0, a1, rf, sd in w_bays:
        add_residential_facade_bay(ext_mb, glz_mb, int_mb, "EW", U0, U0 + WT, a0, a1, ribbon_frac=rf, seed=sd)
    for s0, s1, ps in WEST_SLOTS:
        add_recessed_slot_bay(ext_mb, glz_mb, int_mb, "EW", U0, ps, s0, s1, sgn_ext=-1, p_slab_in=U_WI)

    # --- C. GROUND-FLOOR COMMERCIAL RETAIL, LEASING & GARAGE PODIUM (Z=0.00..5.75, 1:1 TO SV_01..SV_14!) ---
    # 1. WEST PODIUM (Northwestern Ave): NW CVS Pharmacy Recessed Corner Colonnade + University Book Store + Retail!
    for ya, yb in [(-31.24, -18.09), (-15.04, -5.45), (-2.37, 17.17), (19.83, V1 - WT - 0.02)]:
        ext_mb.box(U0 - 0.02, U0 + WT, ya, yb, 4.35, Z_F2 - 0.015, "zinc_fascia")
    # NW Corner Recessed CVS Colonnade (U0+WT+0.02..U0+3.60, V=35.40..V1-WT-0.02) strictly clear of outer fascia & L2 slab!
    ext_mb.cylinder(U0 + 0.65, V1 - 0.65, 0.00, 4.33, 0.32, "cmu_tan", 16, cap_bot=False)
    ext_mb.box(U0 + WT + 0.02, U0 + 3.60, 35.40, V1 - WT - 0.02, 4.37, Z_F2 - 0.28, "concrete", face_mats={"bottom": "plaster_ceil"})
    add_storefront_bay(glz_mb, "EW", U0 + 3.45, 35.45, V1 - 3.45, 0.02, 4.34, sgn_ext=-1, has_door=True, door_frac=0.5)
    add_storefront_bay(glz_mb, "NS", V1 - 3.45, U0 + 3.55, -31.50, 0.02, 4.34, sgn_ext=+1, has_door=True, door_frac=0.5)
    # West Retail Storefronts & Warm Tan Split-Face CMU Piers (South -> North along Northwestern Ave)
    w_piers = [-31.24, -18.09, -15.04, -5.45, -2.37, 17.17, 19.83, 35.40]
    for yp in w_piers:
        ext_mb.box(U0, U0 + WT, yp - 0.42, yp + 0.42, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    # Seal West-slot recessed storefront positions cleanly aligned with p_slot (ZERO ceiling/cheek gaps!)
    for ya, yb, p_st, hd, df in [
        (-30.80, -18.52, U0 + 0.22, False, 0.5),
        (-17.65, -15.48, -39.00 + 0.22, False, 0.5),
        (-14.60,  -5.88, U0 + 0.22, True,  0.5),
        ( -5.00,  -2.80, -38.98 + 0.22, False, 0.5),
        ( -1.92,  16.72, U0 + 0.22, True,  0.55),
        ( 17.60,  19.40, -39.05 + 0.22, False, 0.5),
        ( 20.26,  34.95, U0 + 0.22, True,  0.65),
    ]:
        add_storefront_bay(glz_mb, "EW", p_st, ya, yb, 0.02, 4.34, sgn_ext=-1, has_door=hd, door_frac=df)
    # Also seal SW West slot (-32.70..-31.24) & South slot (-34.10..-32.89) adjacent to SW Tower at L1!
    add_storefront_bay(glz_mb, "EW", -38.45 + 0.22, -32.68, -31.68, 0.02, 4.34, sgn_ext=-1, has_door=False)
    add_storefront_bay(glz_mb, "NS", -38.35 + 0.22, -34.08, -33.32, 0.02, 4.34, sgn_ext=-1, has_door=False)
    # Packed West Fascia Signs (CVS pharmacy at NW + University Book Store mid-West, strictly 18 mm proud!)
    ext_mb.quad((U0 - 0.038, 37.8, 4.55), (U0 - 0.038, 28.2, 4.55), (U0 - 0.038, 28.2, 5.58), (U0 - 0.038, 37.8, 5.58), "sign_cvs", uv=True)
    ext_mb.quad((U0 - 0.038, 12.2, 4.55), (U0 - 0.038, 1.8, 4.55),  (U0 - 0.038, 1.8, 5.58),  (U0 - 0.038, 12.2, 5.58), "sign_ubs", uv=True)

    # 2. NORTH PODIUM (Dodge St): CVS Corner + Glazed FUSE Leasing Lobby/Lounge + RESIDENTIAL PARKING Ramp + Ribbed Roll-Up Doors!
    for xa, xb in [(U0, -26.86), (-24.26, -2.74), (-0.54, 17.50), (20.46, U1)]:
        ext_mb.box(xa, xb, V1 - WT, V1 + 0.02, 4.35, Z_F2 - 0.015, "zinc_fascia")
    # North CVS Sign (East -> West = left -> right when viewing North facade!)
    ext_mb.quad((-30.4, V1 + 0.038, 4.55), (-39.2, V1 + 0.038, 4.55), (-39.2, V1 + 0.038, 5.58), (-30.4, V1 + 0.038, 5.58), "sign_cvs", uv=True)
    for xp in (-31.50, -26.86, -24.26, -13.50, -2.74, -0.54):
        ext_mb.box(xp - 0.42, xp + 0.42, V1 - WT, V1, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    add_storefront_bay(glz_mb, "NS", V1 - 0.22, -31.05, -27.30, 0.02, 4.34, sgn_ext=+1, has_door=False)
    add_storefront_bay(glz_mb, "NS", 39.15 - 0.22, -26.42, -24.70, 0.02, 4.34, sgn_ext=+1, has_door=True, door_frac=0.5)
    add_storefront_bay(glz_mb, "NS", V1 - 0.22, -23.82, -13.94, 0.02, 4.34, sgn_ext=+1, has_door=True, door_frac=0.25)
    add_storefront_bay(glz_mb, "NS", V1 - 0.22, -13.06, -3.18, 0.02, 4.34, sgn_ext=+1, has_door=False)
    # EXT-1 CRITICAL FIX: Seal North N2 slot gap between Leasing Lobby (-3.18) and Parking CMU (-0.10) 100% WATERTIGHT!
    add_storefront_bay(glz_mb, "NS", 38.75 - 0.22, -2.30, -0.98, 0.02, 4.34, sgn_ext=+1, has_door=True, door_frac=0.5)
    # East Half of North Facade (sv_07, sv_08): Split-face tan CMU + Articulated Ribbed Roll-up Doors + RESIDENTIAL PARKING ramp portal!
    ext_mb.box(-0.10, 5.60, V1 - WT, V1, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    add_sectional_rollup_door(ext_mb, "NS", V1, 0.55, 4.25, 0.02, 3.68, sgn_ext=+1, n_slats=7)
    # Open RESIDENTIAL PARKING Portal (U = 5.60..13.20) w/ concrete tunnel walls, ramp down to B1 & yellow bollards!
    ext_mb.box(13.20, 14.20, V1 - WT, V1, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    ext_mb.box(5.60, 13.20, V1 - 0.35, V1, 3.35, 4.35, "mullion_dark")
    ext_mb.quad((13.4, V1 + 0.038, 4.55), (5.0, V1 + 0.038, 4.55), (5.0, V1 + 0.038, 5.58), (13.4, V1 + 0.038, 5.58), "sign_res_park", uv=True)
    for bu in (0.35, 4.45, 9.20, 9.60, 13.50, 21.20):
        site_mb.cylinder(bu, V1 + 0.45, 0.00, 1.05, 0.08, "bollard_yel", 10, cap_bot=False)
    # East ribbed roll-up door + Covered NE Corner Loading Bay (U=28.0..36.0) + Seal N3 slot (17.50..20.46)
    ext_mb.box(14.20, 27.60, V1 - WT, V1, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    add_sectional_rollup_door(ext_mb, "NS", V1, 15.00, 20.60, 0.02, 3.82, sgn_ext=+1, n_slats=7)
    ext_mb.box(22.20, 26.20, V1 - 0.14, V1 + 0.03, 2.25, 3.65, "mullion_alum")
    ext_mb.box(36.20, U1, V1 - WT, V1, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    ext_mb.box(27.60, 36.20, V1 - 4.80, V1 - 4.36, 0.00, 4.35, "concrete_dk", face_mats={"bottom": None})
    ext_mb.box(27.60, 27.95, V1 - 4.35, V1 - WT - 0.02, 0.00, 4.35, "concrete_dk", face_mats={"bottom": None})
    ext_mb.box(35.85, 36.20, V1 - 4.35, V1 - WT - 0.02, 0.00, 4.35, "concrete_dk", face_mats={"bottom": None})

    # 3. EAST PODIUM (Allen St, sv_08..sv_12): Split-face tan CMU + WATERTIGHT Exit Only Tunnel + Ribbed RETAIL PARKING Door + Cable Trellises + SE Fitness!
    for ya, yb in [(14.62, V1 - WT - 0.02), (-20.21, 11.36), (V0 + WT + 0.02, -23.75)]:
        ext_mb.box(U1 - WT, U1 + 0.02, ya, yb, 4.35, Z_F2 - 0.015, "zinc_fascia")
    ext_mb.box(U1 - WT, U1, 25.50, V1 - WT - 0.01, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    ext_mb.box(U1 - WT, U1, 14.62, 18.00, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    ext_mb.quad((U1 + 0.038, 17.8, 4.55), (U1 + 0.038, 25.6, 4.55), (U1 + 0.038, 25.6, 5.58), (U1 + 0.038, 17.8, 5.58), "sign_exit_only", uv=True)
    # EXT-1 CRITICAL FIX: Enclose East EXIT ONLY portal (V=18.0..25.5) with solid concrete tunnel walls, ceiling & back ramp enclosure (ZERO sunlight bleed!)
    int_mb.box(32.50, U1 - WT - 0.02, 17.65, 17.98, 0.00, 4.35, "concrete_dk", face_mats={"bottom": None})
    int_mb.box(32.50, U1 - WT - 0.02, 25.52, 25.85, 0.00, 4.35, "concrete_dk", face_mats={"bottom": None})
    int_mb.box(32.50, 32.88, 18.00, 25.50, 0.00, 4.35, "concrete_dk", face_mats={"bottom": None})
    int_mb.box(32.88, U1 - WT - 0.02, 18.00, 25.50, 4.35, Z_F2 - 0.28, "concrete_dk", face_mats={"bottom": "concrete_dk"})
    int_mb.box(33.20, U1 - 0.50, 21.65, 21.85, 0.008, 0.022, "bollard_yel", face_mats={"bottom": None})
    # Mid-East: RETAIL PARKING ribbed sectional overhead door (V = 1.5..8.5, sv_10!) + CMU + Stainless Cable Trellises!
    ext_mb.box(U1 - WT, U1, -23.75, 14.62, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    add_sectional_rollup_door(ext_mb, "EW", U1, 1.50, 8.50, 0.02, 3.85, sgn_ext=+1, n_slats=7)
    ext_mb.quad((U1 + 0.038, 0.8, 4.55), (U1 + 0.038, 9.2, 4.55), (U1 + 0.038, 9.2, 5.58), (U1 + 0.038, 0.8, 5.58), "sign_ret_park", uv=True)
    # Recessed dark steel service door + louver at South-Mid East (sv_11!)
    add_sectional_rollup_door(ext_mb, "EW", U1, -19.20, -17.20, 0.02, 2.38, sgn_ext=+1, n_slats=4)
    ext_mb.box(U1 - 0.14, U1 + 0.03, -16.80, -14.20, 2.35, 3.75, "mullion_alum")
    # Stainless steel architectural cable trellis frames mounted proud on East CMU wall (sv_09, sv_11!)
    for tv0, tv1 in [(-12.5, -2.5), (10.0, 14.0), (26.5, 34.5)]:
        ext_mb.box(U1 + 0.03, U1 + 0.07, tv0, tv1, 0.35, 0.40, "stainless")
        ext_mb.box(U1 + 0.03, U1 + 0.07, tv0, tv1, 3.90, 3.95, "stainless")
        n_c = max(4, int((tv1 - tv0) / 0.85))
        for kc in range(n_c + 1):
            yc = tv0 + kc * ((tv1 - tv0) / n_c)
            ext_mb.box(U1 + 0.04, U1 + 0.06, yc - 0.012, yc + 0.012, 0.40, 3.90, "stainless")
    # Green pad-mounted utility transformers & yellow bollards along East Allen St (sv_10!)
    for uy in (-6.8, -3.6, -0.6):
        site_mb.box(U1 + 0.85, U1 + 2.35, uy - 0.95, uy + 0.95, 0.00, 1.48, "util_green", face_mats={"bottom": None})
        site_mb.cylinder(U1 + 2.65, uy, 0.00, 1.02, 0.075, "bollard_yel", 8, cap_bot=False)
    # SE Corner Glazed 24-Hour Fitness Center Storefronts (East V=-40.2..-24.2, South U=28.5..40.2, sv_12!)
    ext_mb.box(U1 - WT, U1, -24.20, -23.75, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    ext_mb.box(U1 - 0.90, U1, V0, V0 + 0.90, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    add_storefront_bay(glz_mb, "EW", U1 - 0.22, -39.90, -24.25, 0.02, 4.34, sgn_ext=+1, has_door=False)

    # 4. SOUTH PODIUM (Evergreen St, sv_12, sv_13, sv_14, sv_01): SE Fitness + Recessed Resident Entry + JIMMY JOHN'S + SUBWAY + Retail!
    for xa, xb in [(28.10, U1), (-0.64, 24.70), (-16.94, -3.45), (-32.89, -19.27)]:
        ext_mb.box(xa, xb, V0 - 0.02, V0 + WT, 4.35, Z_F2 - 0.015, "zinc_fascia")
    for xp in (28.10, 24.70, 11.80, -0.64, -3.45, -16.94, -19.27, -32.89):
        ext_mb.box(xp - 0.42, xp + 0.42, V0, V0 + WT, 0.00, 4.35, "cmu_tan", face_mats={"bottom": None})
    add_storefront_bay(glz_mb, "NS", V0 + 0.22, 28.54, U1 - 0.92, 0.02, 4.34, sgn_ext=-1, has_door=False)       # SE Fitness
    add_storefront_bay(glz_mb, "NS", -39.03 + 0.22, 25.14, 27.66, 0.02, 4.34, sgn_ext=-1, has_door=True, door_frac=0.5)  # SE Resident Entry!
    add_storefront_bay(glz_mb, "NS", V0 + 0.22, 12.24, 24.26, 0.02, 4.34, sgn_ext=-1, has_door=True, door_frac=0.72)     # Jimmy John's!
    add_storefront_bay(glz_mb, "NS", V0 + 0.22, -0.20, 11.36, 0.02, 4.34, sgn_ext=-1, has_door=True, door_frac=0.35)     # Subway!
    add_storefront_bay(glz_mb, "NS", -39.45 + 0.22, -3.00, -1.08, 0.02, 4.34, sgn_ext=-1, has_door=False)
    add_storefront_bay(glz_mb, "NS", V0 + 0.22, -16.50, -3.89, 0.02, 4.34, sgn_ext=-1, has_door=True, door_frac=0.5)
    add_storefront_bay(glz_mb, "NS", -39.50 + 0.22, -18.82, -17.38, 0.02, 4.34, sgn_ext=-1, has_door=False)
    add_storefront_bay(glz_mb, "NS", V0 + 0.22, -32.45, -19.71, 0.02, 4.34, sgn_ext=-1, has_door=False)
    # Packed South Fascia Signs (SUBWAY & JIMMY JOHN'S strictly 18 mm proud!)
    ext_mb.quad((1.8, V0 - 0.038, 4.55), (10.2, V0 - 0.038, 4.55), (10.2, V0 - 0.038, 5.58), (1.8, V0 - 0.038, 5.58), "sign_subway", uv=True)
    ext_mb.quad((15.2, V0 - 0.038, 4.55), (23.6, V0 - 0.038, 4.55), (23.6, V0 - 0.038, 5.58), (15.2, V0 - 0.038, 5.58), "sign_jj", uv=True)

    # --- D. DUAL PARALLEL N-S INTERIOR COURTYARDS (L2..L5 WALLS + PODIUM AMENITIES, 1:1 TO ESRI Z20 & LIDAR!) ---
    for c_name, cu0, cu1, cv0, cv1 in [("WEST_MECH", WC_U0, WC_U1, WC_V0, WC_V1), ("EAST_AMEN", EC_U0, EC_U1, EC_V0, EC_V1)]:
        add_residential_facade_bay(ext_mb, glz_mb, int_mb, "EW", cu0, cu0 - WT, cv0 + WT, cv1 - WT, ribbon_frac=0.5, seed=21)
        add_residential_facade_bay(ext_mb, glz_mb, int_mb, "EW", cu1, cu1 + WT, cv0 + WT, cv1 - WT, ribbon_frac=0.5, seed=22)
        add_residential_facade_bay(ext_mb, glz_mb, int_mb, "NS", cv0, cv0 - WT, cu0, cu1, ribbon_frac=0.5, seed=23)
        add_residential_facade_bay(ext_mb, glz_mb, int_mb, "NS", cv1, cv1 + WT, cu0, cu1, ribbon_frac=0.5, seed=24)

    # 1. West Courtyard Podium Deck (Z=5.75) + Seamless L1 soffit closure under courtyard walls
    roof_mb.box(WC_U0 + 0.04, WC_U1 - 0.04, WC_V0 + 0.04, WC_V1 - 0.04, Z_F2 - 0.25, Z_F2, "roof_tpo", face_mats={"bottom": "plaster_ceil"})
    roof_mb.box(WC_U0 - WT - 0.02, WC_U1 + WT + 0.02, WC_V0 - WT - 0.02, WC_V1 + WT + 0.02, Z_F2 - 0.30, Z_F2 - 0.27, "plaster_ceil")
    for mv0, mv1 in [(-6.50, 4.80), (8.20, 18.60)]:
        roof_mb.box(-16.80, -10.40, mv0, mv1, Z_F2 + 0.02, 8.88, "panel_silver", face_mats={"top": "roof_tpo", "bottom": None})
        roof_mb.box(-16.92, -10.28, mv0 - 0.10, mv1 + 0.10, 8.88, 9.02, "mullion_dark")
        for zl in (6.45, 7.25, 8.05):
            roof_mb.box(-16.85, -16.805, mv0 + 0.8, mv1 - 0.8, zl, zl + 0.42, "mullion_dark")
            roof_mb.box(-10.395, -10.35, mv0 + 0.8, mv1 - 0.8, zl, zl + 0.42, "mullion_dark")

    # 2. East Landscaped Resident Amenity Courtyard Terrace (Z=5.75 m, EXT-3: Hipped/Pyramidal Cabana Pavilion + Paved Walkways + Loungers!)
    roof_mb.box(EC_U0 + 0.04, EC_U1 - 0.04, EC_V0 + 0.04, EC_V1 - 0.04, Z_F2 - 0.25, Z_F2, "paver_stone", face_mats={"bottom": "plaster_ceil"})
    roof_mb.box(EC_U0 - WT - 0.02, EC_U1 + WT + 0.02, EC_V0 - WT - 0.02, EC_V1 + WT + 0.02, Z_F2 - 0.30, Z_F2 - 0.27, "plaster_ceil")
    # Manicured artificial turf lawn panels split cleanly around central stone walkway (Esri z20!)
    site_mb.box(EC_U0 + 1.2, EC_U0 + 5.6, -15.0, -6.8, Z_F2 + 0.008, Z_F2 + 0.036, "turf_green", face_mats={"bottom": None})
    site_mb.box(EC_U1 - 5.6, EC_U1 - 1.2, -15.0, -6.8, Z_F2 + 0.008, Z_F2 + 0.036, "turf_green", face_mats={"bottom": None})
    site_mb.box(EC_U0 + 1.2, EC_U0 + 5.6,  2.8, 10.6, Z_F2 + 0.008, Z_F2 + 0.036, "turf_green", face_mats={"bottom": None})
    site_mb.box(EC_U1 - 5.6, EC_U1 - 1.2,  2.8, 10.6, Z_F2 + 0.008, Z_F2 + 0.036, "turf_green", face_mats={"bottom": None})
    # Authentic 4-Slope Hipped/Pyramidal Cabana Pavilion (EXT-3, V = -5.4..+1.6, matched to Esri z20!)
    pg_u0, pg_u1, pg_v0, pg_v1 = EC_U0 + 2.4, EC_U1 - 2.4, -5.4, 1.6
    for px in (pg_u0 + 0.24, pg_u1 - 0.24):
        for py in (pg_v0 + 0.24, 0.5*(pg_v0+pg_v1), pg_v1 - 0.24):
            site_mb.box(px - 0.11, px + 0.11, py - 0.11, py + 0.11, Z_F2 + 0.01, Z_F2 + 2.75, "mullion_dark", face_mats={"bottom": None})
    # Perimeter eave fascia beam + 4-slope standing-seam hipped/pyramidal pavilion roof w/ warm cedar underside!
    site_mb.box(pg_u0 - 0.18, pg_u1 + 0.18, pg_v0 - 0.18, pg_v1 + 0.18, Z_F2 + 2.75, Z_F2 + 2.94, "mullion_dark")
    site_mb.hipped_roof(pg_u0 - 0.28, pg_u1 + 0.28, pg_v0 - 0.28, pg_v1 + 0.28, Z_F2 + 2.945, Z_F2 + 4.35, "cabana_roof", mat_soffit="cedar_wood")
    # Slatted cedar shade beams & designer outdoor sectional + dining table under pavilion!
    for kr in range(7):
        ry = pg_v0 + 0.5 + kr * ((pg_v1 - pg_v0 - 1.0) / 6.0)
        site_mb.box(pg_u0 + 0.25, pg_u1 - 0.25, ry - 0.045, ry + 0.045, Z_F2 + 2.66, Z_F2 + 2.74, "cedar_wood")
    add_sofa(site_mb, 0.5*(pg_u0+pg_u1), pg_v0 + 1.2, Z_F2, length=3.2, depth=0.90, facing="+V", fab="fabric_char")
    add_sofa(site_mb, 0.5*(pg_u0+pg_u1), pg_v1 - 1.2, Z_F2, length=3.2, depth=0.90, facing="-V", fab="fabric_teal")
    add_table(site_mb, 0.5*(pg_u0+pg_u1), 0.5*(pg_v0+pg_v1), Z_F2, lu=2.2, lv=0.95, h=0.46, top_mat="cedar_wood")
    # Outdoor dining café tables on South courtyard plaza
    for tu_c in (12.0, 17.8):
        add_table(site_mb, tu_c, -17.5, Z_F2, lu=1.15, lv=1.15, h=0.75, top_mat="cedar_wood")
        add_ergo_chair(site_mb, tu_c - 0.82, -17.5, Z_F2, deg=0, fab="fabric_gold")
        add_ergo_chair(site_mb, tu_c + 0.82, -17.5, Z_F2, deg=180, fab="fabric_gold")
    # Circular Stone Fire Pit Plaza w/ glowing ember bed & 4 lounge chairs (V = 12.0..17.5!)
    site_mb.cylinder(14.9, 14.5, Z_F2 + 0.01, Z_F2 + 0.48, 0.95, "cmu_tan", 16, cap_bot=False)
    site_mb.cylinder(14.9, 14.5, Z_F2 + 0.46, Z_F2 + 0.54, 0.62, "fire_glow", 14, cap_bot=False)
    for fx, fy, deg in [(12.8, 14.5, 0), (17.0, 14.5, 180), (14.9, 12.4, 90), (14.9, 16.6, -90)]:
        add_ergo_chair(site_mb, fx, fy, Z_F2, deg=deg, fab="fabric_gold")
    # Curved North Banquette Lounge & Planter Boxes w/ smooth organic boxwoods (V = 18.5..22.8, Esri z20!)
    site_mb.box(EC_U0 + 2.2, EC_U1 - 2.2, 20.4, 21.8, Z_F2 + 0.01, Z_F2 + 0.48, "paver_stone", face_mats={"bottom": None})
    site_mb.box(EC_U0 + 2.4, EC_U1 - 2.4, 20.5, 21.4, Z_F2 + 0.485, Z_F2 + 0.62, "fabric_teal")
    for bu, bv in [(EC_U0 + 1.0, -16.5), (EC_U1 - 1.0, -16.5), (EC_U0 + 1.0, -1.8), (EC_U1 - 1.0, -1.8),
                   (EC_U0 + 1.0, 5.5), (EC_U1 - 1.0, 5.5), (EC_U0 + 1.0, 19.5), (EC_U1 - 1.0, 19.5)]:
        site_mb.box(bu - 0.65, bu + 0.65, bv - 0.65, bv + 0.65, Z_F2 + 0.01, Z_F2 + 0.52, "cmu_tan", face_mats={"bottom": None})
        add_organic_shrub(site_mb, bu, bv, Z_F2 + 0.52, r=0.48, h=0.62)

    # --- E. FLAT TPO ROOF DECK (Z=19.20 m) AROUND DUAL COURTYARDS + SE PENTHOUSE (24.65 m) + GROUPED ROOFTOP HVAC CLUSTERS! ---
    roof_zones = [
        (U_WI, U_EI, EC_V1 + WT + 0.04, V_NI),
        (TW_U1 + 0.04, U_EI, V_SI, EC_V0 - WT - 0.04),
        (U_WI, TW_U1 + 0.02, TW_V1 + 0.04, EC_V0 - WT - 0.04),
        (U_WI, WC_U0 - WT - 0.04, WC_V0 - WT - 0.02, WC_V1 + WT + 0.02),
        (WC_U1 + WT + 0.04, EC_U0 - WT - 0.04, WC_V0 - WT - 0.02, WC_V1 + WT + 0.02),
        (EC_U1 + WT + 0.04, U_EI, EC_V0 - WT - 0.02, EC_V1 + WT + 0.02),
        (U0 + WT + 0.04, -26.86 - WT - 0.04, V_NI + 0.02, V1 - WT - 0.04),
        (-24.26 + WT + 0.04, -2.74 - WT - 0.04, V_NI + 0.02, V1 - WT - 0.04),
        (-0.54 + WT + 0.04, 17.50 - WT - 0.04, V_NI + 0.02, V1 - WT - 0.04),
        (20.46 + WT + 0.04, U1 - WT - 0.04, V_NI + 0.02, V1 - WT - 0.04),
        (28.10 + WT + 0.04, U1 - WT - 0.04, V0 + WT + 0.04, V_SI - 0.02),
        (-0.64 + WT + 0.04, 24.70 - WT - 0.04, V0 + WT + 0.04, V_SI - 0.02),
        (-16.94 + WT + 0.04, -3.45 - WT - 0.04, V0 + WT + 0.04, V_SI - 0.02),
        (-32.89 + WT + 0.04, -19.27 - WT - 0.04, V0 + WT + 0.04, V_SI - 0.02),
        (U0 + WT + 0.04, U_WI - 0.02, -31.24 + WT + 0.04, -18.09 - WT - 0.04),
        (U0 + WT + 0.04, U_WI - 0.02, -15.04 + WT + 0.04, -5.45 - WT - 0.04),
        (U0 + WT + 0.04, U_WI - 0.02, -2.37 + WT + 0.04, 17.17 - WT - 0.04),
        (U0 + WT + 0.04, U_WI - 0.02, 19.83 + WT + 0.04, V_NI),
        (U_EI + 0.02, U1 - WT - 0.04, 14.62 + WT + 0.04, V_NI),
        (U_EI + 0.02, U1 - WT - 0.04, -20.21 + WT + 0.04, 11.36 - WT - 0.04),
        (U_EI + 0.02, U1 - WT - 0.04, V_SI, -23.75 - WT - 0.04),
    ]
    for ru0, ru1, rv0, rv1 in roof_zones:
        roof_mb.box(ru0, ru1, rv0, rv1, Z_ROOF - 0.28, Z_ROOF - 0.015, "roof_tpo", face_mats={"bottom": "plaster_ceil"})

    # SE Rooftop Mechanical / Elevator Overrun Penthouse (Z=19.20..24.65 m, 1:1 to Esri z20 & LiDAR!)
    pu0, pu1, pv0, pv1 = 23.60, 31.80, -32.20, -19.20
    roof_mb.box(pu0, pu1, pv0, pv1, Z_ROOF + 0.01, Z_PENT - 0.16, "panel_silver", face_mats={"top": "roof_tpo", "bottom": None})
    roof_mb.box(pu0 - 0.06, pu1 + 0.06, pv0 - 0.06, pv1 + 0.06, Z_PENT - 0.16, Z_PENT, "coping_light")
    # EXT-3: Grouped multi-unit rooftop HVAC condenser/exhaust clusters + maintenance walkways matching Esri z20!
    for cu_r, cv_r, orient in [
        (-28.0, 31.5, "EW"), (-10.0, 31.5, "EW"), (11.0, 31.5, "EW"), (29.0, 31.5, "EW"),
        (-30.5, 11.0, "NS"), (-30.5, -9.0, "NS"), ( 0.4, 11.5, "NS"), ( 0.4, -8.5, "NS"),
        ( 30.5, 12.0, "NS"), ( 30.5, -5.0, "NS"), (-21.0, -30.5, "EW"), (5.0, -30.5, "EW"),
    ]:
        # Roof equipment dunnage curb + 3 clustered condenser units w/ dark fan grilles
        if orient == "EW":
            roof_mb.box(cu_r - 2.6, cu_r + 2.6, cv_r - 1.0, cv_r + 1.0, Z_ROOF + 0.01, Z_ROOF + 0.22, "mullion_dark", face_mats={"bottom": None})
            for k_u in (-1.65, 0.0, 1.65):
                roof_mb.box(cu_r + k_u - 0.68, cu_r + k_u + 0.68, cv_r - 0.72, cv_r + 0.72, Z_ROOF + 0.225, Z_ROOF + 1.08, "stainless")
                roof_mb.cylinder(cu_r + k_u, cv_r, Z_ROOF + 1.085, Z_ROOF + 1.15, 0.44, "mullion_dark", 12, cap_bot=False)
        else:
            roof_mb.box(cu_r - 1.0, cu_r + 1.0, cv_r - 2.6, cv_r + 2.6, Z_ROOF + 0.01, Z_ROOF + 0.22, "mullion_dark", face_mats={"bottom": None})
            for k_v in (-1.65, 0.0, 1.65):
                roof_mb.box(cu_r - 0.72, cu_r + 0.72, cv_r + k_v - 0.68, cv_r + k_v + 0.68, Z_ROOF + 0.225, Z_ROOF + 1.08, "stainless")
                roof_mb.cylinder(cu_r, cv_r + k_v, Z_ROOF + 1.085, Z_ROOF + 1.15, 0.44, "mullion_dark", 12, cap_bot=False)

    # --- F. STREET-LEVEL SITE DETAILS: ORGANIC BOXWOOD PLANTING BEDS & BIKE RACKS (sv_01, sv_05, sv_12, sv_14!) ---
    # SE corner & South Evergreen St low boxwood shrub beds + bike racks
    for bu0, bu1, bv0, bv1 in [
        (29.0, 39.2, V0 - 1.95, V0 - 0.45),
        (-14.5, -5.5, V0 - 1.95, V0 - 0.45),
        (-39.5, -34.5, V0 - 1.95, V0 - 0.45),
        (U0 - 1.95, U0 - 0.45, 22.0, 34.0),
    ]:
        site_mb.box(bu0, bu1, bv0, bv1, 0.00, 0.10, "mulch_dark", face_mats={"bottom": None})
        if (bu1 - bu0) > (bv1 - bv0):
            ns = max(3, int((bu1 - bu0) / 1.45))
            for ks in range(ns):
                su = bu0 + (ks + 0.5) * ((bu1 - bu0) / ns)
                add_organic_shrub(site_mb, su, 0.5 * (bv0 + bv1), 0.10, r=0.52, h=0.64)
        else:
            ns = max(3, int((bv1 - bv0) / 1.45))
            for ks in range(ns):
                sv = bv0 + (ks + 0.5) * ((bv1 - bv0) / ns)
                add_organic_shrub(site_mb, 0.5 * (bu0 + bu1), sv, 0.10, r=0.52, h=0.64)
    # Inverted-U black steel bike racks along Northwestern Ave & Evergreen St (sv_01, sv_12, sv_14!)
    for rk_u, rk_v, along in [(-30.0, V0 - 2.3, "U"), (18.0, V0 - 2.3, "U"), (U0 - 2.3, -24.0, "V"), (U0 - 2.3, 12.0, "V")]:
        for kb in range(5):
            if along == "U":
                xu = rk_u + kb * 0.72
                site_mb.cylinder(xu, rk_v - 0.25, 0.00, 0.80, 0.025, "mullion_dark", 8, cap_bot=False)
                site_mb.cylinder(xu, rk_v + 0.25, 0.00, 0.80, 0.025, "mullion_dark", 8, cap_bot=False)
                site_mb.box(xu - 0.025, xu + 0.025, rk_v - 0.27, rk_v + 0.27, 0.78, 0.83, "mullion_dark")
            else:
                yv = rk_v + kb * 0.72
                site_mb.cylinder(rk_u - 0.25, yv, 0.00, 0.80, 0.025, "mullion_dark", 8, cap_bot=False)
                site_mb.cylinder(rk_u + 0.25, yv, 0.00, 0.80, 0.025, "mullion_dark", 8, cap_bot=False)
                site_mb.box(rk_u - 0.27, rk_u + 0.27, yv - 0.025, yv + 0.025, 0.78, 0.83, "mullion_dark")


# ============================================================================
# 8. COMPLETE 7-LEVEL WALKABLE FURNISHED INTERIOR (B2, B1, L1, L2..L5)
# ============================================================================
def add_detailed_kitchen(furn_mb, u0, u1, kv, z_fl, face_dir="-V"):
    """Articulated modern apartment kitchen: walnut cabinets w/ chrome pulls, carved quartz sink + faucet, glass-top range, microwave & double-door fridge!"""
    sgn = -1 if face_dir == "-V" else +1
    span = u1 - u0
    if span < 2.8:
        return
    # Base walnut cabinet body + individual framed door panels & brushed chrome pulls (skipping range zone -> ZERO SAT!)
    cab_u1 = u1 - 0.96
    rg_c = u0 + 0.72 * (cab_u1 - u0)
    furn_mb.box(u0 + 0.04, cab_u1, kv - 0.30, kv + 0.30, z_fl + 0.024, z_fl + 0.88, "walnut")
    n_dr = max(3, int((cab_u1 - u0) / 0.62))
    dw = (cab_u1 - u0 - 0.08) / n_dr
    fy_d = kv + sgn * 0.308
    fy_p = kv + sgn * 0.326
    for kd in range(n_dr):
        da = u0 + 0.06 + kd * dw
        db = da + dw - 0.03
        if db > rg_c - 0.38 and da < rg_c + 0.38:
            continue  # Strictly clear of stainless oven front -> ZERO SAT!
        furn_mb.box(da, db, min(fy_d, fy_d + sgn*0.012), max(fy_d, fy_d + sgn*0.012), z_fl + 0.14, z_fl + 0.84, "walnut")
        furn_mb.box(db - 0.08, db - 0.055, min(fy_p, fy_p + sgn*0.014), max(fy_p, fy_p + sgn*0.014), z_fl + 0.62, z_fl + 0.78, "chrome")
    # Carved quartz countertop around recessed stainless steel kitchen sink!
    sk_c = u0 + 0.32 * (cab_u1 - u0)
    sa, sb = sk_c - 0.30, sk_c + 0.30
    furn_mb.box(u0, sa, kv - 0.33, kv + 0.33, z_fl + 0.885, z_fl + 0.93, "quartz_white")
    furn_mb.box(sb, cab_u1 + 0.02, kv - 0.33, kv + 0.33, z_fl + 0.885, z_fl + 0.93, "quartz_white")
    furn_mb.box(sa, sb, kv - 0.33, kv - 0.18, z_fl + 0.885, z_fl + 0.93, "quartz_white")
    furn_mb.box(sa, sb, kv + 0.18, kv + 0.33, z_fl + 0.885, z_fl + 0.93, "quartz_white")
    # Recessed hollow stainless sink basin + chrome gooseneck faucet
    furn_mb.box(sa + 0.01, sb - 0.01, kv - 0.17, kv + 0.17, z_fl + 0.78, z_fl + 0.80, "stainless")
    furn_mb.box(sa + 0.01, sa + 0.03, kv - 0.17, kv + 0.17, z_fl + 0.80, z_fl + 0.925, "stainless")
    furn_mb.box(sb - 0.03, sb - 0.01, kv - 0.17, kv + 0.17, z_fl + 0.80, z_fl + 0.925, "stainless")
    f_v = kv - sgn * 0.24
    furn_mb.cylinder(sk_c, f_v, z_fl + 0.93, z_fl + 1.20, 0.015, "chrome", 8)
    furn_mb.box(sk_c - 0.014, sk_c + 0.014, min(f_v, f_v + sgn*0.16), max(f_v, f_v + sgn*0.16), z_fl + 1.18, z_fl + 1.21, "chrome")
    # 4-burner black glass-top electric range + stainless oven door + over-range microwave!
    furn_mb.box(rg_c - 0.36, rg_c + 0.36, kv - 0.26, kv + 0.26, z_fl + 0.932, z_fl + 0.946, "glass_cooktop")
    for bu_r in (-0.16, 0.16):
        for bv_r in (-0.11, 0.11):
            furn_mb.cylinder(rg_c + bu_r, kv + bv_r, z_fl + 0.947, z_fl + 0.953, 0.075, "mullion_dark", 10, cap_bot=False)
    # Stainless oven front strictly proud of cabinet face (kv + sgn*0.308..0.330 -> ZERO SAT!)
    furn_mb.box(rg_c - 0.34, rg_c + 0.34, min(fy_d, fy_d + sgn*0.022), max(fy_d, fy_d + sgn*0.022), z_fl + 0.18, z_fl + 0.82, "stainless")
    furn_mb.box(rg_c - 0.24, rg_c + 0.24, min(fy_p + sgn*0.008, fy_p + sgn*0.028), max(fy_p + sgn*0.008, fy_p + sgn*0.028), z_fl + 0.74, z_fl + 0.78, "chrome")
    # Upper walnut wall cabinets + over-range stainless microwave
    furn_mb.box(u0 + 0.04, rg_c - 0.40, kv - 0.12 if sgn < 0 else kv - 0.30, kv + 0.30 if sgn < 0 else kv + 0.12, z_fl + 1.50, z_fl + 2.26, "walnut")
    furn_mb.box(rg_c - 0.38, rg_c + 0.38, kv - 0.14 if sgn < 0 else kv - 0.30, kv + 0.30 if sgn < 0 else kv + 0.14, z_fl + 1.50, z_fl + 1.94, "stainless")
    furn_mb.box(rg_c - 0.30, rg_c + 0.18, kv - 0.155 if sgn < 0 else kv + 0.142, kv - 0.142 if sgn < 0 else kv + 0.155, z_fl + 1.56, z_fl + 1.88, "glass_cooktop")
    # Double-door stainless refrigerator w/ vertical chrome handles & recessed water/ice dispenser!
    rf0, rf1 = cab_u1 + 0.08, u1 - 0.04
    rf_m = 0.5 * (rf0 + rf1)
    furn_mb.box(rf0, rf1, kv - 0.34, kv + 0.34, z_fl + 0.024, z_fl + 1.98, "stainless")
    rf_f = kv + sgn * 0.352
    furn_mb.box(rf_m - 0.055, rf_m - 0.032, min(rf_f, rf_f + sgn*0.024), max(rf_f, rf_f + sgn*0.024), z_fl + 1.05, z_fl + 1.62, "chrome")
    furn_mb.box(rf_m + 0.032, rf_m + 0.055, min(rf_f, rf_f + sgn*0.024), max(rf_f, rf_f + sgn*0.024), z_fl + 1.05, z_fl + 1.62, "chrome")
    furn_mb.box(rf0 + 0.10, rf_m - 0.10, min(rf_f - sgn*0.008, rf_f + sgn*0.006), max(rf_f - sgn*0.008, rf_f + sgn*0.006), z_fl + 1.18, z_fl + 1.48, "mullion_dark")


def add_sw_tower_penthouse_suite(int_mb, furn_mb, glz_mb, z_fl, z_cl):
    """
    Iconic SW Silver-Tower Corner Penthouse Suite (INT-1 & INT-3):
    - Panoramic OPEN-CONCEPT wraparound-glass corner living lounge right inside SW tower (U=-39.9..-34.8, V=-40.0..-33.2)
      with ZERO blocking walls or cabinets across the corner glazing!
    - Modern quartz island & detailed stainless kitchen cleanly along North wall (V=-33.5)
    - Private Master Bedroom + Tiled En-Suite Bathroom tucked neatly East of U=-34.1!
    """
    # Continuous warm oak LVP floor across tower living + bedroom
    int_mb.box(-39.92, -34.44, -40.08, -33.32, z_fl + 0.008, z_fl + 0.022, "oak_floor", face_mats={"bottom": None})
    int_mb.box(-34.40, -31.02, -37.75, -31.90, z_fl + 0.008, z_fl + 0.022, "oak_floor", face_mats={"bottom": None})
    # Clean interior North partition closing kitchen back wall (V=-33.08) + plaster lining over exposed TW_V1 (-39.92..-38.34) + East suite demising wall (U=-31.05)!
    int_mb.box(-39.92, -38.34, -33.36, -33.32, z_fl + 0.024, z_cl - 0.008, "plaster")
    int_mb.box(-38.30, -34.72, -33.25, -33.08, z_fl + 0.024, z_cl - 0.008, "plaster")
    int_mb.box(-34.10, -31.14, -35.05, -34.89, z_fl + 0.024, z_cl - 0.008, "plaster")
    int_mb.box(-31.12, -30.96, -37.75, -31.85, z_fl + 0.024, z_cl - 0.008, "plaster")
    # 1. Panoramic SW Corner Living Lounge (100% unobstructed wraparound views West & South!)
    furn_mb.box(-39.10, -35.50, -39.10, -35.80, z_fl + 0.024, z_fl + 0.036, "carpet_rug", face_mats={"bottom": None})
    add_sofa(furn_mb, -36.25, -37.40, z_fl + 0.036, length=2.40, depth=0.88, facing="-U", fab="fabric_char", accent="fabric_gold")
    add_sofa(furn_mb, -37.65, -35.75, z_fl + 0.036, length=1.95, depth=0.86, facing="-V", fab="leather_cog", accent="fabric_teal")
    add_table(furn_mb, -37.60, -37.40, z_fl + 0.036, lu=1.15, lv=1.05, h=0.44, top_mat="walnut")
    add_potted_ficus(furn_mb, -39.35, -39.35, z_fl + 0.024, pot_r=0.24, pot_h=0.46, tree_h=1.25)
    # 2. Modern Kitchen & Quartz Island tucked along North wall (V=-33.65, facing South into living room)
    add_detailed_kitchen(furn_mb, -38.15, -34.85, -33.62, z_fl, face_dir="-V")
    # Quartz kitchen island & barstools
    furn_mb.box(-37.65, -35.55, -35.02, -34.48, z_fl + 0.024, z_fl + 0.88, "walnut")
    furn_mb.box(-37.72, -35.48, -35.08, -34.42, z_fl + 0.885, z_fl + 0.93, "quartz_white")
    for sx_b in (-37.15, -36.05):
        furn_mb.cylinder(sx_b, -35.28, z_fl + 0.024, z_fl + 0.66, 0.024, "mullion_dark", 8, cap_bot=False)
        furn_mb.cylinder(sx_b, -35.28, z_fl + 0.66, z_fl + 0.72, 0.18, "leather_cog", 12)
    # 3. Master Bedroom (U=-34.1..-31.1, V=-37.6..-35.1) + En-Suite Tiled Bathroom (V=-34.8..-32.0)
    add_bed(furn_mb, -32.60, -36.35, z_fl + 0.022, axis="U", blanket="fabric_teal")
    int_mb.box(-34.05, -31.10, -34.85, -31.95, z_fl + 0.024, z_fl + 0.036, "tile_bath", face_mats={"bottom": None})
    add_recessed_vanity(furn_mb, -33.90, -32.55, -32.65, -32.02, z_fl + 0.036, n_sinks=1, wall_side="+V")
    furn_mb.box(-31.85, -31.42, -32.35, -32.10, z_fl + 0.42, z_fl + 0.84, "porcelain")
    furn_mb.cylinder(-31.64, -32.48, z_fl + 0.036, z_fl + 0.42, 0.19, "porcelain", 12, cap_bot=False)
    int_mb.box(-32.20, -31.15, -34.80, -33.75, z_fl + 0.038, z_fl + 0.12, "porcelain")
    glz_mb.box(-32.22, -32.20, -34.78, -33.78, z_fl + 0.12, z_fl + 2.15, "glass_int")


def add_furnished_apartment_suite(int_mb, furn_mb, glz_mb, u0, u1, v0, v1, z_fl, z_cl, flip_u=False, flip_v=False, blanket="fabric_teal"):
    """
    Furnished modern student apartment suite w/ articulated kitchen, plush living room, private bedroom & tiled en-suite bath!
    Strictly contained inside [u0..u1] x [v0..v1] with ZERO window blocking & flush ceilings!
    """
    cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    int_mb.box(u0 + 0.06, u1 - 0.06, v0 + 0.06, v1 - 0.06, z_fl + 0.008, z_fl + 0.022, "oak_floor", face_mats={"bottom": None})
    pu = cu + (-1.2 if flip_u else 1.2)
    int_mb.box(pu - 0.08, pu + 0.08, v0 + 0.35, v1 - 1.45, z_fl + 0.024, z_cl - 0.008, "plaster")
    bv = cv + (0.6 if flip_v else -0.6)
    bu0, bu1 = (u0 + 0.35, pu - 0.10) if flip_u else (pu + 0.10, u1 - 0.35)
    int_mb.box(bu0, bu1, bv - 0.08, bv + 0.08, z_fl + 0.024, z_cl - 0.008, "plaster")

    # 1. Living Room & Detailed Modern Kitchen (larger half)
    lu0, lu1 = (pu + 0.14, u1 - 0.30) if flip_u else (u0 + 0.30, pu - 0.14)
    lcu = 0.5 * (lu0 + lu1)
    # Area rug + sectional sofa + coffee table placed strictly opposite kitchen/island side (ZERO overlap when flip_v=True!)
    if not flip_v:
        furn_mb.box(lcu - 1.55, lcu + 1.55, cv - 1.85, cv + 0.55, z_fl + 0.024, z_fl + 0.036, "carpet_rug", face_mats={"bottom": None})
        add_sofa(furn_mb, lcu, cv - 1.25, z_fl + 0.036, length=2.35, depth=0.88, facing="+V", fab="fabric_char")
        add_table(furn_mb, lcu, cv - 0.10, z_fl + 0.036, lu=1.20, lv=0.65, h=0.44, top_mat="walnut")
    else:
        furn_mb.box(lcu - 1.55, lcu + 1.55, cv - 0.45, cv + 1.95, z_fl + 0.024, z_fl + 0.036, "carpet_rug", face_mats={"bottom": None})
        add_sofa(furn_mb, lcu, cv + 1.35, z_fl + 0.036, length=2.35, depth=0.88, facing="-V", fab="fabric_char")
        add_table(furn_mb, lcu, cv + 0.20, z_fl + 0.036, lu=1.20, lv=0.65, h=0.44, top_mat="walnut")
    tv_u = (pu + 0.38) if flip_u else (pu - 0.38)
    furn_mb.box(tv_u - 0.22, tv_u + 0.22, cv - 1.20, cv + 0.40, z_fl + 0.024, z_fl + 0.56, "walnut")
    furn_mb.box(tv_u - 0.04, tv_u + 0.04, cv - 0.98, cv + 0.18, z_fl + 0.96, z_fl + 1.72, "mullion_dark")
    tx_s = (tv_u + 0.046) if flip_u else (tv_u - 0.056)
    furn_mb.box(tx_s, tx_s + 0.010, cv - 0.92, cv + 0.12, z_fl + 1.01, z_fl + 1.67, "screen_tv")
    # Articulated modern kitchen counter, appliances + quartz island!
    kv = (v1 - 0.72) if not flip_v else (v0 + 0.72)
    add_detailed_kitchen(furn_mb, lu0 + 0.22, lu1 - 0.20, kv, z_fl, face_dir=("-V" if not flip_v else "+V"))
    isl_v = (kv - 1.45) if not flip_v else (kv + 1.45)
    furn_mb.box(lcu - 1.15, lcu + 1.15, isl_v - 0.30, isl_v + 0.30, z_fl + 0.024, z_fl + 0.88, "walnut")
    furn_mb.box(lcu - 1.22, lcu + 1.22, isl_v - 0.36, isl_v + 0.36, z_fl + 0.885, z_fl + 0.93, "quartz_white")
    st_v = (isl_v - 0.58) if not flip_v else (isl_v + 0.58)
    for sx_b in (lcu - 0.55, lcu + 0.55):
        furn_mb.cylinder(sx_b, st_v, z_fl + 0.024, z_fl + 0.66, 0.024, "mullion_dark", 8, cap_bot=False)
        furn_mb.cylinder(sx_b, st_v, z_fl + 0.66, z_fl + 0.72, 0.18, "leather_cog", 12)

    # 2. Private Bedroom w/ bed, nightstand, study desk & 5-star chair
    bed_v = (v0 + 0.5*(bv - v0)) if not flip_v else (bv + 0.5*(v1 - bv))
    v_span_b = (bv - v0) if not flip_v else (v1 - bv)
    if v_span_b >= 2.65:
        bed_u = min(bu0 + 1.05, 0.5 * (bu0 + bu1))
        add_bed(furn_mb, bed_u, bed_v, z_fl + 0.022, axis="V", blanket=blanket)
        if (bu1 - (bed_u + 0.85)) >= 0.65:
            add_table(furn_mb, bu1 - 0.38, bed_v, z_fl + 0.022, lu=0.52, lv=1.15, h=0.75, top_mat="maple")
            add_ergo_chair(furn_mb, bu1 - 0.92, bed_v, z_fl + 0.022, deg=0, fab="fabric_char")
    else:
        add_bed(furn_mb, 0.5 * (bu0 + bu1), bed_v, z_fl + 0.022, axis="U", blanket=blanket)

    # 3. En-Suite Tiled Bathroom (subway tile floor/walls, 3D recessed quartz vanity, toilet & glass walk-in shower!)
    bath_v0, bath_v1 = (bv + 0.12, v1 - 0.20) if not flip_v else (v0 + 0.20, bv - 0.12)
    if bath_v1 - bath_v0 >= 2.10 and bu1 - bu0 >= 2.20:
        int_mb.box(bu0 + 0.04, bu1 - 0.04, bath_v0 + 0.04, bath_v1 - 0.04, z_fl + 0.024, z_fl + 0.036, "tile_bath", face_mats={"bottom": None})
        add_recessed_vanity(furn_mb, bu0 + 0.18, bu0 + 1.48, bath_v1 - 0.64, bath_v1 - 0.08, z_fl + 0.036, n_sinks=1, wall_side="+V")
        tc_u = bu0 + 1.95
        furn_mb.box(tc_u - 0.22, tc_u + 0.22, bath_v1 - 0.34, bath_v1 - 0.10, z_fl + 0.42, z_fl + 0.84, "porcelain")
        furn_mb.cylinder(tc_u, bath_v1 - 0.48, z_fl + 0.036, z_fl + 0.42, 0.19, "porcelain", 12, cap_bot=False)
        sh_u0, sh_u1 = bu1 - 1.15, bu1 - 0.10
        int_mb.box(sh_u0, sh_u1, bath_v0 + 0.08, bath_v0 + 1.10, z_fl + 0.038, z_fl + 0.12, "porcelain")
        glz_mb.box(sh_u0 - 0.01, sh_u0 + 0.01, bath_v0 + 0.10, bath_v0 + 1.08, z_fl + 0.12, z_fl + 2.15, "glass_int")
        furn_mb.cylinder(sh_u1 - 0.10, bath_v0 + 0.60, z_fl + 1.75, z_fl + 2.02, 0.016, "chrome", 8)


def add_standard_apartment_unit(int_mb, furn_mb, u0, u1, v0, v1, z_fl, z_cl, blanket="fabric_teal"):
    """Cleanly enclosed, oak-floored, furnished residential apartment unit eliminating ALL unpartitioned L2-L5 floor voids (INT-1!)."""
    du, dv = u1 - u0, v1 - v0
    if du < 3.2 or dv < 3.2:
        return
    cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    # Continuous oak LVP floor strictly inside unit walls (ZERO SAT w/ slabs or corridors!)
    int_mb.box(u0 + 0.08, u1 - 0.08, v0 + 0.08, v1 - 0.08, z_fl + 0.008, z_fl + 0.022, "oak_floor", face_mats={"bottom": None})
    # Internal bedroom divider wall (keeps >= 0.45 m clearance from perimeter glass -> ZERO blocked glass!)
    if du >= dv and du >= 6.8:
        int_mb.box(cu - 0.07, cu + 0.07, v0 + 0.45, v1 - 1.35, z_fl + 0.024, z_cl - 0.008, "plaster")
        add_bed(furn_mb, 0.5*(u0 + cu), cv, z_fl + 0.024, axis=("V" if dv >= 4.2 else "U"), blanket=blanket)
        add_sofa(furn_mb, 0.5*(cu + u1), cv - 0.55, z_fl + 0.024, length=min(2.0, du*0.32), depth=0.82, facing="+V", fab="fabric_char")
        add_table(furn_mb, 0.5*(cu + u1), cv + 0.65, z_fl + 0.024, lu=1.15, lv=0.65, h=0.75, top_mat="maple")
    elif dv > du and dv >= 6.8:
        int_mb.box(u0 + 0.45, u1 - 1.35, cv - 0.07, cv + 0.07, z_fl + 0.024, z_cl - 0.008, "plaster")
        add_bed(furn_mb, cu, 0.5*(v0 + cv), z_fl + 0.024, axis=("U" if du >= 4.2 else "V"), blanket=blanket)
        add_sofa(furn_mb, cu, 0.5*(cv + v1) + 0.45, z_fl + 0.024, length=min(2.0, du*0.55), depth=0.82, facing="-V", fab="leather_cog")
        add_table(furn_mb, cu, 0.5*(cv + v1) - 0.65, z_fl + 0.024, lu=1.15, lv=0.65, h=0.75, top_mat="maple")
    else:
        add_bed(furn_mb, cu, cv, z_fl + 0.024, axis=("V" if dv >= du else "U"), blanket=blanket)
    # Recessed ceiling LED fixture in every unit
    int_mb.box(cu - 0.45, cu + 0.45, cv - 0.14, cv + 0.14, z_cl - 0.036, z_cl - 0.006, "mullion_alum", face_mats={"top": None})
    int_mb.box(cu - 0.38, cu + 0.38, cv - 0.09, cv + 0.09, z_cl - 0.052, z_cl - 0.038, "led_warm", face_mats={"top": None})


def build_interior(int_mb, furn_mb, glz_mb):
    # --- A. BELOW-GRADE HEATED PARKING GARAGE (B2 = -6.30 m, B1 = -3.15 m — BRIGHT, FULLY STRIPED DOUBLE-LOADED GARAGE, INT-2!) ---
    int_mb.box(U0 + 0.10, U1 - 0.10, V0 + 0.10, V0 + 0.55, Z_B2 - 0.12, 0.00, "concrete_dk")
    int_mb.box(U0 + 0.10, U1 - 0.10, V1 - 0.55, V1 - 0.10, Z_B2 - 0.12, 0.00, "concrete_dk")
    int_mb.box(U0 + 0.10, U0 + 0.55, V0 + 0.56, V1 - 0.56, Z_B2 - 0.12, 0.00, "concrete_dk")
    int_mb.box(U1 - 0.55, U1 - 0.10, V0 + 0.56, V1 - 0.56, Z_B2 - 0.12, 0.00, "concrete_dk")
    int_mb.box(U0 + 0.56, U1 - 0.56, V0 + 0.56, V1 - 0.56, Z_B2 - 0.12, Z_B2, "concrete_dk")
    int_mb.box(U0 + 0.56, 5.40, V0 + 0.56, V1 - 0.56, Z_B1 - 0.22, Z_B1, "concrete_dk")
    int_mb.box(13.40, U1 - 0.56, V0 + 0.56, V1 - 0.56, Z_B1 - 0.22, Z_B1, "concrete_dk")
    int_mb.box(5.42, 13.38, V0 + 0.56, 21.80, Z_B1 - 0.22, Z_B1, "concrete_dk")
    # Sloped concrete parking ramps: L1 North Portal -> B1 & B1 -> B2!
    int_mb.ramp_v(5.60, 13.20, 22.00, V1 - 0.60, Z_B1, Z_B1 + 0.20, Z_F1 - 0.20, Z_F1, "concrete")
    int_mb.ramp_v(5.60, 13.20, 4.00, 21.60, Z_B2, Z_B2 + 0.20, Z_B1 - 0.20, Z_B1, "concrete")
    # Full Double-Loaded Parking Stalls, Concrete Wheel Stops, Drive-Aisle Arrows, Yellow Bollards & Linear LED Garage Fixtures across B1 & B2!
    for zb in (Z_B2, Z_B1):
        zc_g = zb + 2.91
        # Structural concrete columns w/ yellow safety bumper paint band
        for cu_g in (-30.0, -18.0, -6.0, 16.0, 28.0):
            for cv_g in (-28.0, -14.0, 0.0, 14.0, 28.0):
                int_mb.box(cu_g - 0.30, cu_g + 0.30, cv_g - 0.30, cv_g + 0.30, zb + 0.01, zb + 2.90, "concrete")
                int_mb.box(cu_g - 0.312, cu_g + 0.312, cv_g - 0.312, cv_g + 0.312, zb + 0.85, zb + 1.15, "bollard_yel")
        # South perimeter stalls (-39..-33.5), North perimeter stalls (+33.5..+39) & Central double-loaded bays (-11..-5.5 & +5.5..+11)!
        for su_g in range(-36, 37, 3):
            if 4 <= su_g <= 14:
                continue
            for sv0, sv1, wv in [(-39.6, -34.0, -38.8), (34.0, 39.6, 38.8)]:
                int_mb.box(su_g - 0.055, su_g + 0.055, sv0, sv1, zb + 0.008, zb + 0.018, "line_white", face_mats={"bottom": None})
                if su_g < 35 and not (3 <= su_g + 1.5 <= 14):
                    int_mb.box(su_g + 0.45, su_g + 2.55, wv - 0.08, wv + 0.08, zb + 0.012, zb + 0.14, "concrete", face_mats={"bottom": None})
        # Central double-loaded stalls along West (-28..-10) and East (+18..+35) aisles
        for su_g in list(range(-34, -10, 3)) + list(range(18, 36, 3)):
            for sv0, sv1, wv in [(-10.5, -5.0, -5.6), (5.0, 10.5, 5.6)]:
                if (-28.5 <= su_g <= -23.0 and 5.0 <= sv0 <= 13.0) or (23.5 <= su_g <= 29.0 and -20.5 <= sv0 <= -12.5):
                    continue
                int_mb.box(su_g - 0.055, su_g + 0.055, sv0, sv1, zb + 0.008, zb + 0.018, "line_white", face_mats={"bottom": None})
                int_mb.box(su_g + 0.45, su_g + 2.55, wv - 0.08, wv + 0.08, zb + 0.012, zb + 0.14, "concrete", face_mats={"bottom": None})
        # White painted drive-aisle directional lane stripes & arrows
        for av_g in (-22.0, 22.0):
            for au_g in (-28.0, -14.0, 0.0, 20.0, 30.0):
                int_mb.box(au_g - 1.4, au_g + 1.4, av_g - 0.09, av_g + 0.09, zb + 0.008, zb + 0.018, "line_white", face_mats={"bottom": None})
        # Yellow protective bollards flanking ramp base
        for bu_r in (5.2, 13.6):
            int_mb.cylinder(bu_r, 21.2, zb + 0.01, zb + 1.05, 0.08, "bollard_yel", 10, cap_bot=False)
        # Complete 4x4 grid of physical overhead linear LED strip luminaires across entire garage deck!
        for gu in (-28.0, -10.0, 10.0, 28.0):
            for gv in (-28.0, -10.0, 10.0, 28.0):
                if 4.5 <= gu <= 14.0 and gv > 18.0 and zb == Z_B1:
                    continue
                int_mb.box(gu - 1.25, gu + 1.25, gv - 0.14, gv + 0.14, zc_g - 0.05, zc_g - 0.01, "mullion_alum", face_mats={"top": None})
                int_mb.box(gu - 1.18, gu + 1.18, gv - 0.09, gv + 0.09, zc_g - 0.075, zc_g - 0.052, "led_warm", face_mats={"top": None})

    # --- B. LEVEL 1: 100% PARTITIONED COMMERCIAL RETAIL, LEASING LOBBY, FITNESS, YOGA, MAILROOM & BOH CORE (Z=0.00..5.75) ---
    int_mb.box(U0 + 0.56, 5.40, V0 + 0.56, V1 - 0.56, -0.22, Z_F1, "concrete")
    int_mb.box(13.40, U1 - 0.56, V0 + 0.56, V1 - 0.56, -0.22, Z_F1, "concrete")
    int_mb.box(5.42, 13.38, V0 + 0.56, 21.80, -0.22, Z_F1, "concrete")
    int_mb.box(5.20, 5.55, 21.80, V1 - 0.50, Z_F1 + 0.02, Z_F2 - 0.32, "concrete_dk")
    int_mb.box(13.25, 13.60, 21.80, V1 - 0.50, Z_F1 + 0.02, Z_F2 - 0.32, "concrete_dk")

    # 1. North FUSE Main Leasing Lobby, Resident Clubhouse, Media Lounge & Billiards Room (U=-23.6..4.9, V=14.1..40.2)
    int_mb.box(-23.60, 4.90, 14.10, V1 - 0.65, Z_F1 + 0.008, Z_F1 + 0.024, "oak_floor", face_mats={"bottom": None})
    int_mb.box(-24.10, -23.86, 14.10, V1 - 0.60, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")
    # South Lobby Wall split cleanly around wide portal into Central Elevator Lobby (U=-1.0..+2.8)
    int_mb.box(-23.82, -1.00, 13.80, 14.04, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")
    int_mb.box(2.80, 5.15, 13.80, 14.04, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")
    int_mb.box(-23.85, -23.83, 14.15, V1 - 0.70, Z_F1 + 0.026, Z_F1 + 0.16, "walnut", face_mats={"bottom": None})
    int_mb.box(-23.80, -1.05, 14.045, 14.065, Z_F1 + 0.026, Z_F1 + 0.16, "walnut", face_mats={"bottom": None})
    # Sculpted Walnut & Quartz Leasing Reception Desk
    furn_mb.box(-15.8, -10.2, 30.0, 31.1, Z_F1 + 0.025, Z_F1 + 1.04, "walnut")
    furn_mb.box(-15.9, -10.1, 29.9, 31.25, Z_F1 + 1.045, Z_F1 + 1.12, "quartz_white")
    furn_mb.box(-15.6, -10.4, 31.11, 31.16, Z_F1 + 0.25, Z_F1 + 0.90, "orange_accent")
    for mu in (-14.2, -11.8):
        furn_mb.cylinder(mu, 30.55, Z_F1 + 1.12, Z_F1 + 1.24, 0.02, "chrome", 8)
        furn_mb.box(mu - 0.30, mu + 0.30, 30.50, 30.58, Z_F1 + 1.24, Z_F1 + 1.60, "mullion_dark")
        furn_mb.box(mu - 0.27, mu + 0.27, 30.488, 30.498, Z_F1 + 1.27, Z_F1 + 1.57, "screen_tv")
    # Hanging Linear Pendant over Reception Desk + Smooth Potted Ficus Trees (INT-3: zero voxel cubes!)
    furn_mb.box(-15.5, -10.5, 30.40, 30.72, Z_F2 - 1.25, Z_F2 - 1.15, "mullion_dark")
    furn_mb.box(-15.3, -10.7, 30.45, 30.67, Z_F2 - 1.27, Z_F2 - 1.252, "led_warm")
    for pu_p in (-14.8, -11.2):
        furn_mb.cylinder(pu_p, 30.56, Z_F2 - 1.15, Z_F2 - 0.32, 0.014, "chrome", 8)
    for plu in (-17.4, -8.6):
        add_potted_ficus(furn_mb, plu, 30.6, Z_F1 + 0.025, pot_r=0.34, pot_h=0.66, tree_h=1.65)
    # Framed Campus Art on Lobby West Wall (-23.84, facing +U -> left-to-right from South to North) + Lounge Seating
    furn_mb.box(-23.85, -23.76, 28.5, 31.8, Z_F1 + 1.45, Z_F1 + 3.05, "walnut")
    furn_mb.quad((-23.745, 31.70, Z_F1 + 1.52), (-23.745, 28.60, Z_F1 + 1.52),
                 (-23.745, 28.60, Z_F1 + 2.98), (-23.745, 31.70, Z_F1 + 2.98), "art_modern", uv=True)
    add_sofa(furn_mb, -21.2, 31.0, Z_F1 + 0.025, length=2.40, depth=0.88, facing="+U", fab="leather_cog")
    add_table(furn_mb, -19.8, 31.0, Z_F1 + 0.025, lu=0.72, lv=1.20, h=0.44, top_mat="walnut")
    # Feature Dark-Walnut Slatted Backdrop Wall + Backlit TrueType "FUSE / 720 NORTHWESTERN AVE" Brand Plaque!
    int_mb.box(-17.0, -9.0, 26.80, 27.15, Z_F1 + 0.025, Z_F2 - 0.30, "accent_slate")
    for ks in range(15):
        su = -16.6 + ks * 0.51
        furn_mb.box(su - 0.04, su + 0.04, 27.16, 27.24, Z_F1 + 0.16, Z_F2 - 0.45, "walnut")
    furn_mb.box(-15.3, -10.7, 27.25, 27.33, Z_F1 + 1.85, Z_F1 + 3.45, "mullion_dark")
    furn_mb.quad((-10.78, 27.345, Z_F1 + 1.92), (-15.22, 27.345, Z_F1 + 1.92),
                 (-15.22, 27.345, Z_F1 + 3.38), (-10.78, 27.345, Z_F1 + 3.38), "sign_lobby", uv=True)
    # Resident Clubhouse Sofa Lounge & Giant Media Screen
    furn_mb.box(-7.5, -1.5, 31.0, 36.8, Z_F1 + 0.025, Z_F1 + 0.036, "carpet_rug", face_mats={"bottom": None})
    add_sofa(furn_mb, -4.5, 32.0, Z_F1 + 0.036, length=2.80, depth=0.92, facing="+V", fab="leather_cog")
    add_sofa(furn_mb, -4.5, 35.8, Z_F1 + 0.036, length=2.80, depth=0.92, facing="-V", fab="fabric_teal")
    add_table(furn_mb, -4.5, 33.9, Z_F1 + 0.036, lu=1.60, lv=0.80, h=0.45, top_mat="walnut")
    # Articulated Clubhouse Billiards / Pool Table w/ Cushioned Rails, 6 Pockets, Racked Billiard Balls, Cue Rack & 3-Shade Hanging Pendant (INT-3!)
    furn_mb.box(-20.4, -17.6, 19.6, 21.2, Z_F1 + 0.72, Z_F1 + 0.84, "walnut")
    furn_mb.box(-20.22, -17.78, 19.78, 21.02, Z_F1 + 0.845, Z_F1 + 0.87, "billiard_felt")
    # Raised walnut rail cushions around slate bed
    furn_mb.box(-20.42, -17.58, 19.58, 19.76, Z_F1 + 0.845, Z_F1 + 0.90, "walnut")
    furn_mb.box(-20.42, -17.58, 21.04, 21.22, Z_F1 + 0.845, Z_F1 + 0.90, "walnut")
    furn_mb.box(-20.42, -20.24, 19.77, 21.03, Z_F1 + 0.845, Z_F1 + 0.90, "walnut")
    furn_mb.box(-17.76, -17.58, 19.77, 21.03, Z_F1 + 0.845, Z_F1 + 0.90, "walnut")
    for px_b in (-20.24, -19.00, -17.76):
        for py_b in (19.76, 21.04):
            furn_mb.cylinder(px_b, py_b, Z_F1 + 0.865, Z_F1 + 0.914, 0.055, "mullion_dark", 10, cap_bot=False)
    for lx in (-20.2, -17.8):
        for ly in (19.8, 21.0):
            furn_mb.tapered_cyl(lx, ly, Z_F1 + 0.025, Z_F1 + 0.72, 0.06, 0.09, "walnut", 10, cap_bot=False)
    # Racked triangle of 10 colorful smooth billiard balls + cue ball
    ball_mats = ["prod_yellow", "prod_blue", "cvs_red", "orange_accent", "mullion_dark", "sub_green", "prod_coral", "fabric_gold", "prod_blue", "cvs_red"]
    bi = 0
    for row_b in range(4):
        for col_b in range(row_b + 1):
            bu_b = -18.55 - row_b * 0.068
            bv_b = 20.40 + (col_b - 0.5 * row_b) * 0.072
            furn_mb.sphere(bu_b, bv_b, Z_F1 + 0.902, 0.032, 0.032, 0.032, ball_mats[bi % len(ball_mats)], segs=8, rings=4)
            bi += 1
    furn_mb.sphere(-19.75, 20.40, Z_F1 + 0.902, 0.032, 0.032, 0.032, "porcelain", segs=8, rings=4)
    # 3-Shade Hanging Billiard Pendant Fixture directly overhead!
    furn_mb.box(-20.1, -17.9, 20.36, 20.44, Z_F1 + 2.48, Z_F1 + 2.54, "mullion_dark")
    for su_l in (-19.75, -18.25):
        furn_mb.cylinder(su_l, 20.40, Z_F1 + 2.54, Z_F2 - 0.30, 0.012, "mullion_dark", 8)
    for sh_u in (-19.70, -19.00, -18.30):
        furn_mb.tapered_cyl(sh_u, 20.40, Z_F1 + 2.26, Z_F1 + 2.48, 0.22, 0.06, "sub_green", 12, cap_bot=False)
        furn_mb.sphere(sh_u, 20.40, Z_F1 + 2.30, 0.055, 0.055, 0.055, "led_warm", segs=8, rings=4)
    # Giant Clubhouse Projector Media Wall + NON-MIRRORED BOILER UP Art on South Lobby Wall (INT-3 UV fix!)
    furn_mb.box(-10.5, -5.5, 14.08, 14.18, Z_F1 + 1.35, Z_F1 + 3.45, "mullion_dark")
    furn_mb.box(-10.35, -5.65, 14.19, 14.21, Z_F1 + 1.48, Z_F1 + 3.32, "screen_tv")
    furn_mb.box(-22.2, -19.2, 14.08, 14.16, Z_F1 + 1.45, Z_F1 + 3.15, "walnut")
    # Viewed from North looking South (+V normal): left is +U (-19.30), right is -U (-22.10) -> BOILER UP reads 100% left-to-right!
    furn_mb.quad((-19.30, 14.175, Z_F1 + 1.52), (-22.10, 14.175, Z_F1 + 1.52),
                 (-22.10, 14.175, Z_F1 + 3.08), (-19.30, 14.175, Z_F1 + 3.08), "art_modern", uv=True)
    # Study Commons Tables & 5-Star Chairs in Clubhouse
    for st_u in (-13.0, -7.5, -2.0):
        add_table(furn_mb, st_u, 20.5, Z_F1 + 0.024, lu=2.80, lv=1.05, h=0.76, top_mat="maple")
        for cu_s in (st_u - 0.75, st_u + 0.75):
            add_ergo_chair(furn_mb, cu_s, 19.55, Z_F1 + 0.024, deg=90, fab="fabric_gold")
            add_ergo_chair(furn_mb, cu_s, 21.45, Z_F1 + 0.024, deg=-90, fab="fabric_char")

    # 2. SE Corner 24-Hour Fitness Center + Glass-Walled Yoga/Dance Studio (U=25.0..40.2, V=-40.2..-20.0)
    int_mb.box(25.2, U1 - 0.55, V0 + 0.55, -26.5, Z_F1 + 0.008, Z_F1 + 0.024, "gym_rubber", face_mats={"bottom": None})
    int_mb.box(25.2, U1 - 0.55, -26.48, -20.2, Z_F1 + 0.008, Z_F1 + 0.024, "oak_floor", face_mats={"bottom": None})
    int_mb.box(24.90, 25.14, V0 + 0.55, -20.0, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")
    int_mb.box(25.16, U1 - 0.55, -20.22, -20.00, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")
    # Glass-walled Yoga/Dance Studio partition at V = -26.50 (with open doorway at U = 26.5..28.5)
    glz_mb.box(28.60, U1 - 0.65, -26.54, -26.46, Z_F1 + 0.025, Z_F1 + 0.10, "mullion_dark")
    glz_mb.box(28.60, U1 - 0.65, -26.54, -26.46, Z_F1 + 2.85, Z_F1 + 2.93, "mullion_dark")
    glz_mb.box(28.65, U1 - 0.70, -26.51, -26.49, Z_F1 + 0.11, Z_F1 + 2.84, "glass_int")
    # Yoga mats inside Yoga Studio
    for yu in (28.5, 31.2, 33.9, 36.6):
        furn_mb.box(yu - 0.35, yu + 0.35, -24.2, -22.2, Z_F1 + 0.026, Z_F1 + 0.044, "fabric_teal", face_mats={"bottom": None})
    # Row of 5 commercial treadmills + 4 refined spoked spin bikes + barbell/dumbbell strength area!
    for kt in range(5):
        add_treadmill(furn_mb, 28.2 + kt * 2.35, -36.8, Z_F1 + 0.024, facing="+U")
    for kb in range(4):
        add_spin_bike(furn_mb, 37.5, -34.0 + kb * 1.95, Z_F1 + 0.024)
    furn_mb.box(25.16, 25.24, -34.0, -27.2, Z_F1 + 0.85, Z_F1 + 2.85, "mullion_dark")
    furn_mb.box(25.25, 25.27, -33.85, -27.35, Z_F1 + 0.92, Z_F1 + 2.78, "mirror")
    furn_mb.box(25.55, 26.25, -32.8, -28.0, Z_F1 + 0.024, Z_F1 + 0.82, "mullion_dark", face_mats={"bottom": None})
    for kd in range(8):
        dy = -32.4 + kd * 0.56
        furn_mb.cylinder(25.90, dy, Z_F1 + 0.84, Z_F1 + 0.98, 0.09, "stainless", 10)
    for by_w in (-31.6, -28.8):
        furn_mb.box(28.0, 29.3, by_w - 0.22, by_w + 0.22, Z_F1 + 0.44, Z_F1 + 0.52, "fabric_char")
        furn_mb.box(28.2, 28.32, by_w - 0.16, by_w + 0.16, Z_F1 + 0.024, Z_F1 + 0.44, "mullion_dark", face_mats={"bottom": None})
        furn_mb.box(29.0, 29.12, by_w - 0.16, by_w + 0.16, Z_F1 + 0.024, Z_F1 + 0.44, "mullion_dark", face_mats={"bottom": None})
        # Barbell rack uprights + chrome barbell w/ plates
        for sy_b in (-0.52, 0.52):
            furn_mb.box(29.32, 29.42, by_w + sy_b - 0.04, by_w + sy_b + 0.04, Z_F1 + 0.024, Z_F1 + 1.15, "mullion_dark", face_mats={"bottom": None})
        furn_mb.bar_3d((29.37, by_w - 0.85, Z_F1 + 1.05), (29.37, by_w + 0.85, Z_F1 + 1.05), 0.018, 0.018, "chrome")
        for sy_p in (-0.72, 0.72):
            furn_mb.sphere(29.37, by_w + sy_p, Z_F1 + 1.05, 0.18, 0.04, 0.18, "mullion_dark", segs=10, rings=4)

    # 3. 100% Partitioned Ground-Floor Commercial Retail Suites (CVS NW, University Book Store West, SW Cafe, SEPARATE Subway & Jimmy John's!)
    int_mb.box(U0 + 0.65, -24.15, V0 + 0.65, V1 - 0.65, Z_F1 + 0.008, Z_F1 + 0.024, "tile_floor", face_mats={"bottom": None})
    int_mb.box(-24.10, 24.85, V0 + 0.65, -24.00, Z_F1 + 0.008, Z_F1 + 0.024, "tile_floor", face_mats={"bottom": None})
    # Retail back dividing walls (split cleanly around West Stairwell V=6.0..12.2 -> ZERO SAT!) + suite demising walls
    int_mb.box(-24.10, -23.86, V0 + 0.65, 5.85, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")
    int_mb.box(-24.10, -23.86, 12.35, 13.80, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")
    int_mb.box(-23.84, 24.85, -24.10, -23.86, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")
    int_mb.box(U0 + 2.40, -24.14, 17.05, 17.28, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")   # CVS / University Book Store divider (clear of West slot glass!)
    int_mb.box(U0 + 2.40, -24.14, -15.05, -14.82, Z_F1 + 0.025, Z_F2 - 0.30, "plaster") # UBS / SW Fresh Market divider
    int_mb.box(-0.75, -0.52, V0 + 0.65, -24.14, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")   # West Retail / Subway divider
    int_mb.box(11.68, 11.92, V0 + 0.65, -24.14, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")   # Subway / Jimmy John's divider!

    # 3A. NW CVS Pharmacy: Open 4-Tier Stocked Merchandising Gondolas + Illuminated PHARMACY Counter + Front Checkout (INT-3!)
    prod_cols = ["cvs_red", "prod_blue", "prod_yellow", "prod_coral", "porcelain", "sub_green"]
    for gi, av in enumerate((21.2, 24.6, 28.0, 31.4)):
        # Slim steel spine + 4 open horizontal shelves + colorful stocked pharmacy merchandise boxes!
        furn_mb.box(-35.6, -27.8, av - 0.04, av + 0.04, Z_F1 + 0.025, Z_F1 + 1.66, "mullion_alum", face_mats={"bottom": None})
        furn_mb.box(-35.6, -27.8, av - 0.44, av + 0.44, Z_F1 + 1.66, Z_F1 + 1.72, "cvs_red")
        for s_lv, sz_g in enumerate((0.18, 0.62, 1.04, 1.40)):
            furn_mb.box(-35.6, -27.8, av - 0.40, av + 0.40, Z_F1 + sz_g, Z_F1 + sz_g + 0.035, "plaster")
            # Stocked colorful merchandise cartons on BOTH sides of gondola shelf
            for k_p in range(9):
                pu_p = -35.2 + k_p * 0.84
                pc1 = prod_cols[(gi + s_lv + k_p) % len(prod_cols)]
                pc2 = prod_cols[(gi + s_lv + k_p + 2) % len(prod_cols)]
                furn_mb.box(pu_p, pu_p + 0.62, av - 0.36, av - 0.08, Z_F1 + sz_g + 0.04, Z_F1 + sz_g + 0.28, pc1)
                furn_mb.box(pu_p + 0.06, pu_p + 0.66, av + 0.08, av + 0.36, Z_F1 + sz_g + 0.04, Z_F1 + sz_g + 0.26, pc2)
    # East CVS Pharmacy Counter + Backlit TrueType "PHARMACY | PICK-UP & DROP-OFF" Header (left=+V, right=-V facing -U -> reads left-to-right!)
    furn_mb.box(-26.2, -24.3, 20.5, 33.5, Z_F1 + 0.026, Z_F1 + 1.05, "cvs_red", face_mats={"bottom": None})
    furn_mb.box(-26.3, -24.2, 20.4, 33.6, Z_F1 + 1.055, Z_F1 + 1.12, "quartz_white")
    furn_mb.box(-24.25, -24.16, 22.0, 32.0, Z_F1 + 2.45, Z_F1 + 3.25, "cvs_red")
    furn_mb.quad((-24.265, 31.85, Z_F1 + 2.52), (-24.265, 22.15, Z_F1 + 2.52),
                 (-24.265, 22.15, Z_F1 + 3.18), (-24.265, 31.85, Z_F1 + 3.18), "sign_pharmacy_int", uv=True)
    # Front CVS Checkout Counter w/ POS monitors
    furn_mb.box(-35.5, -31.0, 34.4, 35.3, Z_F1 + 0.026, Z_F1 + 0.96, "accent_slate", face_mats={"bottom": None})
    furn_mb.box(-35.6, -30.9, 34.3, 35.4, Z_F1 + 0.965, Z_F1 + 1.02, "quartz_white")
    for p_u in (-34.4, -32.2):
        furn_mb.box(p_u - 0.22, p_u + 0.22, 34.78, 34.86, Z_F1 + 1.03, Z_F1 + 1.38, "mullion_dark")

    # 3B. West-Mid University Book Store (U=-39.5..-24.2, V=-14.8..17.8): Open 4-Tier Stocked Oak Bookshelves, Purdue Gold/Black Apparel Racks & Textbook Tables!
    for bi_s, bv_s in enumerate((-10.0, -4.0, 2.0, 8.0, 14.0)):
        # Slim walnut backboard + side uprights + 5 horizontal shelves + colorful exposed textbook rows!
        furn_mb.box(-24.28, -24.18, bv_s - 2.35, bv_s + 2.35, Z_F1 + 0.025, Z_F1 + 2.35, "walnut", face_mats={"bottom": None})
        for sy_u in (bv_s - 2.35, bv_s + 2.27):
            furn_mb.box(-24.76, -24.29, sy_u, sy_u + 0.08, Z_F1 + 0.025, Z_F1 + 2.35, "walnut", face_mats={"bottom": None})
        for si_z, sz_b in enumerate((0.14, 0.68, 1.22, 1.76, 2.30)):
            furn_mb.box(-24.76, -24.29, bv_s - 2.26, bv_s + 2.26, Z_F1 + sz_b, Z_F1 + sz_b + 0.04, "walnut")
            if si_z < 4:
                for kb_r in range(6):
                    by_b = bv_s - 2.15 + kb_r * 0.72
                    bm_b = ["fabric_gold", "prod_blue", "cvs_red", "accent_slate", "sub_green", "prod_coral"][(bi_s + si_z + kb_r) % 6]
                    furn_mb.box(-24.70, -24.32, by_b, by_b + 0.62, Z_F1 + sz_b + 0.045, Z_F1 + sz_b + 0.36, bm_b)
    # Textbook display tables w/ stacked Purdue books & gold/black apparel racks (visible cleanly in probe_int_01!)
    for ti, tv_u in enumerate((-10.5, -4.5, 1.5, 7.5, 13.5)):
        add_table(furn_mb, -33.6, tv_u, Z_F1 + 0.024, lu=2.60, lv=1.25, h=0.82, top_mat="maple")
        # Stacked merchandise books on display tables
        for bx_o, bm_k in [(-0.75, "fabric_gold"), (0.0, "accent_slate"), (0.75, "cvs_red")]:
            furn_mb.box(-33.6 + bx_o - 0.26, -33.6 + bx_o + 0.26, tv_u - 0.32, tv_u + 0.32, Z_F1 + 0.85, Z_F1 + 1.06, bm_k)
        # Purdue gold & black apparel racks on East side of aisle
        furn_mb.box(-28.8, -26.8, tv_u - 0.04, tv_u + 0.04, Z_F1 + 1.38, Z_F1 + 1.44, "chrome")
        for rx_a in (-28.7, -26.9):
            furn_mb.cylinder(rx_a, tv_u, Z_F1 + 0.024, Z_F1 + 1.42, 0.022, "chrome", 8, cap_bot=False)
        for ka in range(5):
            ax = -28.5 + ka * 0.34
            furn_mb.box(ax - 0.10, ax + 0.10, tv_u - 0.24, tv_u + 0.24, Z_F1 + 0.72, Z_F1 + 1.36, "fabric_gold" if (ka + ti) % 2 == 0 else "fabric_char")

    # 3C. South SUBWAY (U=-0.5..+11.6) & JIMMY JOHN'S (U=+11.9..+24.8): Glass Sneeze Guards, Backlit Menu Boards, POS & Dining Booths (INT-3!)
    # Subway Counter + Glass Sneeze Guard + Backlit Menu Board
    furn_mb.box(1.0, 10.4, -28.4, -27.2, Z_F1 + 0.025, Z_F1 + 1.02, "sub_green")
    furn_mb.box(0.9, 10.5, -28.5, -27.1, Z_F1 + 1.025, Z_F1 + 1.08, "quartz_white")
    glz_mb.box(1.2, 8.6, -28.44, -28.40, Z_F1 + 1.085, Z_F1 + 1.56, "glass_int")
    glz_mb.box(1.2, 8.6, -28.44, -28.05, Z_F1 + 1.56, Z_F1 + 1.59, "glass_int")
    furn_mb.box(1.6, 8.2, -28.18, -27.45, Z_F1 + 1.085, Z_F1 + 1.16, "stainless")
    furn_mb.box(9.2, 9.8, -28.10, -27.60, Z_F1 + 1.085, Z_F1 + 1.48, "mullion_dark")  # POS register
    furn_mb.box(2.0, 9.4, -24.28, -24.16, Z_F1 + 2.10, Z_F1 + 3.45, "mullion_dark")
    furn_mb.quad((2.10, -24.295, Z_F1 + 2.18), (9.30, -24.295, Z_F1 + 2.18),
                 (9.30, -24.295, Z_F1 + 3.38), (2.10, -24.295, Z_F1 + 3.38), "sign_menu_subway", uv=True)
    # Jimmy John's Counter + Glass Sneeze Guard + Backlit Menu Board
    furn_mb.box(13.2, 23.2, -28.4, -27.2, Z_F1 + 0.025, Z_F1 + 1.02, "cvs_red")
    furn_mb.box(13.1, 23.3, -28.5, -27.1, Z_F1 + 1.025, Z_F1 + 1.08, "quartz_white")
    glz_mb.box(13.4, 21.0, -28.44, -28.40, Z_F1 + 1.085, Z_F1 + 1.56, "glass_int")
    glz_mb.box(13.4, 21.0, -28.44, -28.05, Z_F1 + 1.56, Z_F1 + 1.59, "glass_int")
    furn_mb.box(21.6, 22.2, -28.10, -27.60, Z_F1 + 1.085, Z_F1 + 1.48, "mullion_dark")
    furn_mb.box(14.5, 22.0, -24.28, -24.16, Z_F1 + 2.10, Z_F1 + 3.45, "mullion_dark")
    furn_mb.quad((14.60, -24.295, Z_F1 + 2.18), (21.90, -24.295, Z_F1 + 2.18),
                 (21.90, -24.295, Z_F1 + 3.38), (14.60, -24.295, Z_F1 + 3.38), "sign_menu_jj", uv=True)
    for du in (2.5, 6.0, 9.5, 14.8, 18.4, 22.0):
        add_table(furn_mb, du, -35.0, Z_F1 + 0.024, lu=1.15, lv=1.15, h=0.76, top_mat="maple")
        add_ergo_chair(furn_mb, du - 0.85, -35.0, Z_F1 + 0.024, deg=0, fab="fabric_char")
        add_ergo_chair(furn_mb, du + 0.85, -35.0, Z_F1 + 0.024, deg=180, fab="fabric_char")
        # Warm pendant lamp over each eatery dining table!
        furn_mb.cylinder(du, -35.0, Z_F1 + 2.55, Z_F2 - 0.30, 0.012, "mullion_dark", 8)
        furn_mb.tapered_cyl(du, -35.0, Z_F1 + 2.30, Z_F1 + 2.55, 0.24, 0.06, "mullion_dark", 12, cap_bot=False)
        furn_mb.sphere(du, -35.0, Z_F1 + 2.34, 0.055, 0.055, 0.055, "led_warm", segs=8, rings=4)
    # South-West Retail / Study Cafe (U=-23.6..-0.8, V=-40.0..-24.1) + SW Corner Fresh Market (U=-39.5..-24.2, V=-40.0..-15.1)
    for du_sw in (-19.0, -13.0, -7.0):
        add_table(furn_mb, du_sw, -33.5, Z_F1 + 0.024, lu=1.80, lv=1.00, h=0.76, top_mat="walnut")
        add_ergo_chair(furn_mb, du_sw - 0.5, -34.5, Z_F1 + 0.024, deg=90, fab="leather_cog")
        add_ergo_chair(furn_mb, du_sw + 0.5, -32.5, Z_F1 + 0.024, deg=-90, fab="fabric_teal")
    furn_mb.box(-29.5, -25.0, -34.0, -25.0, Z_F1 + 0.025, Z_F1 + 1.04, "walnut")
    furn_mb.box(-29.6, -24.9, -34.1, -24.9, Z_F1 + 1.045, Z_F1 + 1.10, "quartz_white")
    for cv_sw in (-35.0, -30.5, -26.0, -21.0):
        add_table(furn_mb, -34.5, cv_sw, Z_F1 + 0.024, lu=1.20, lv=1.20, h=0.76, top_mat="oak_floor")
        add_ergo_chair(furn_mb, -33.5, cv_sw, Z_F1 + 0.024, deg=180, fab="leather_cog")

    # 4. CENTRAL L1 RESIDENT AMENITY CORE, ELEVATOR LOBBY, MAIL/PACKAGE ROOM, BIKE STORAGE & BOH ROOMS (INT-1: ZERO EMPTY CONCRETE VOID!)
    # Central L1 Resident Corridor (strictly disjoint floor strips -> ZERO SAT!)
    int_mb.box(-23.80, -1.25, -11.50, -8.50, Z_F1 + 0.008, Z_F1 + 0.024, "carpet_corr", face_mats={"bottom": None})
    int_mb.box( 9.25, 29.00, -11.50, -8.50, Z_F1 + 0.008, Z_F1 + 0.024, "carpet_corr", face_mats={"bottom": None})
    int_mb.box(-1.20,  9.20, -23.80, 13.78, Z_F1 + 0.008, Z_F1 + 0.024, "tile_floor", face_mats={"bottom": None})
    int_mb.box(23.50, 24.85, -23.80, -11.55, Z_F1 + 0.008, Z_F1 + 0.024, "tile_floor", face_mats={"bottom": None})
    int_mb.box(24.90, 29.00, -19.95, -11.55, Z_F1 + 0.008, Z_F1 + 0.024, "tile_floor", face_mats={"bottom": None})
    # Drywall partitions enclosing Mail/Amazon Package Room, Central BOH Mechanical, Indoor Bike Storage & East Service Core!
    int_mb.box(-23.80, -1.25, -11.75, -11.52, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")
    int_mb.box(-23.80, -1.25, -8.48, -8.25, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")
    int_mb.box(9.25, 29.00, -11.75, -11.52, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")
    int_mb.box(9.25, 39.80, -8.48, -8.25, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")
    int_mb.box(-1.45, -1.22, -8.25, 13.78, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")
    int_mb.box(9.22, 9.45, -8.25, 13.78, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")
    int_mb.box(9.45, 39.80, 13.55, 13.78, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")
    int_mb.box(23.25, 23.48, -23.80, -11.78, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")
    int_mb.box(29.02, 29.25, -19.95, -11.78, Z_F1 + 0.025, Z_F2 - 0.30, "plaster")
    # Dual Brushed-Stainless Elevators on L1 Central Elevator Lobby (U=3.8 & 6.2, V=13.55)
    for el_u in (3.8, 6.2):
        int_mb.box(el_u - 0.72, el_u + 0.72, 13.45, 13.52, Z_F1 + 0.025, Z_F1 + 2.30, "accent_slate")
        int_mb.box(el_u - 0.62, el_u - 0.025, 13.38, 13.43, Z_F1 + 0.025, Z_F1 + 2.20, "stainless")
        int_mb.box(el_u + 0.025, el_u + 0.62, 13.38, 13.43, Z_F1 + 0.025, Z_F1 + 2.20, "stainless")
    # Resident Mail & Amazon Parcel Locker Room (U=-23.5..-1.5, V=-23.6..-11.8)
    int_mb.box(-23.50, -1.50, -23.60, -11.80, Z_F1 + 0.008, Z_F1 + 0.024, "oak_floor", face_mats={"bottom": None})
    furn_mb.box(-22.5, -10.5, -23.4, -22.6, Z_F1 + 0.025, Z_F1 + 2.15, "stainless")     # Bank of stainless mailboxes
    furn_mb.box(-9.5, -2.5, -23.4, -22.6, Z_F1 + 0.025, Z_F1 + 2.15, "orange_accent")    # Amazon Hub parcel lockers
    add_table(furn_mb, -12.5, -17.5, Z_F1 + 0.025, lu=3.6, lv=1.2, h=0.88, top_mat="maple")
    # Indoor Bike Storage Room (U=10.0..38.0, V=-8.0..13.0) w/ steel bike racks & maintenance bench
    for bu_k in (14.0, 20.0, 26.0, 32.0):
        furn_mb.box(bu_k - 0.04, bu_k + 0.04, -5.0, 9.0, Z_F1 + 0.025, Z_F1 + 0.85, "mullion_dark", face_mats={"bottom": None})
        for bv_k in range(-4, 9, 2):
            furn_mb.box(bu_k - 0.45, bu_k + 0.45, bv_k - 0.03, bv_k + 0.03, Z_F1 + 0.78, Z_F1 + 0.84, "chrome")
    # West Core Resident Package/Study Room (U=-23.5..-1.8, V=-8.0..13.5) w/ quiet study pods & storage shelving
    int_mb.box(-23.50, -1.80, -8.00, 13.50, Z_F1 + 0.008, Z_F1 + 0.024, "tile_floor", face_mats={"bottom": None})
    for sv_c in (-4.0, 2.0, 8.0):
        add_table(furn_mb, -13.0, sv_c, Z_F1 + 0.025, lu=3.4, lv=1.1, h=0.76, top_mat="walnut")
        for cu_c in (-14.0, -12.0):
            add_ergo_chair(furn_mb, cu_c, sv_c - 0.9, Z_F1 + 0.025, deg=90, fab="fabric_char")
            add_ergo_chair(furn_mb, cu_c, sv_c + 0.9, Z_F1 + 0.025, deg=-90, fab="fabric_teal")

    # --- C. UPPER RESIDENTIAL FLOORS (L2..L5 — 100% FULL-FLOOR PARTITIONING, CASED CORRIDOR DOORS & FURNISHED SUITES!) ---
    floor_specs = [(2, Z_F2, Z_F3), (3, Z_F3, Z_F4), (4, Z_F4, Z_F5), (5, Z_F5, Z_ROOF)]
    U_WI, U_EI = -37.90, 38.62
    V_SI, V_NI = -37.80, 38.22
    slab_zones = [
        (U_WI, U_EI, EC_V1 + WT + 0.04, V_NI),
        (TW_U1 + 0.04, U_EI, V_SI, EC_V0 - WT - 0.04),
        (U_WI, TW_U1 + 0.02, TW_V1 + 0.04, EC_V0 - WT - 0.04),
        (U_WI, WC_U0 - WT - 0.04, WC_V0 - WT - 0.02, WC_V1 + WT + 0.02),
        (WC_U1 + WT + 0.04, EC_U0 - WT - 0.04, WC_V0 - WT - 0.02, WC_V1 + WT + 0.02),
        (EC_U1 + WT + 0.04, U_EI, EC_V0 - WT - 0.02, EC_V1 + WT + 0.02),
        (U0 + WT + 0.04, -26.86 - WT - 0.04, V_NI + 0.02, V1 - WT - 0.04),
        (-24.26 + WT + 0.04, -2.74 - WT - 0.04, V_NI + 0.02, V1 - WT - 0.04),
        (-0.54 + WT + 0.04, 17.50 - WT - 0.04, V_NI + 0.02, V1 - WT - 0.04),
        (20.46 + WT + 0.04, U1 - WT - 0.04, V_NI + 0.02, V1 - WT - 0.04),
        (28.10 + WT + 0.04, U1 - WT - 0.04, V0 + WT + 0.04, V_SI - 0.02),
        (-0.64 + WT + 0.04, 24.70 - WT - 0.04, V0 + WT + 0.04, V_SI - 0.02),
        (-16.94 + WT + 0.04, -3.45 - WT - 0.04, V0 + WT + 0.04, V_SI - 0.02),
        (-32.89 + WT + 0.04, -19.27 - WT - 0.04, V0 + WT + 0.04, V_SI - 0.02),
        (U0 + WT + 0.04, U_WI - 0.02, -31.24 + WT + 0.04, -18.09 - WT - 0.04),
        (U0 + WT + 0.04, U_WI - 0.02, -15.04 + WT + 0.04, -5.45 - WT - 0.04),
        (U0 + WT + 0.04, U_WI - 0.02, -2.37 + WT + 0.04, 17.17 - WT - 0.04),
        (U0 + WT + 0.04, U_WI - 0.02, 19.83 + WT + 0.04, V_NI),
        (U_EI + 0.02, U1 - WT - 0.04, 14.62 + WT + 0.04, V_NI),
        (U_EI + 0.02, U1 - WT - 0.04, -20.21 + WT + 0.04, 11.36 - WT - 0.04),
        (U_EI + 0.02, U1 - WT - 0.04, V_SI, -23.75 - WT - 0.04),
    ]
    for fl_n, z_fl, z_nx in floor_specs:
        z_cl = z_nx - 0.26  # Exact slab underside -> flush walls, ZERO ceiling slits!
        for su0, su1, sv0, sv1 in slab_zones:
            int_mb.box(su0, su1, sv0, sv1, z_fl - 0.26, z_fl - 0.015, "concrete", face_mats={"bottom": "plaster_ceil"})
        # SW Silver Tower interior slab extension cleanly contained inside tower walls
        int_mb.box(TW_U0 + WT + 0.04, TW_U1 - WT - 0.04, TW_V0 + WT + 0.04, TW_V1 - WT - 0.04, z_fl - 0.26, z_fl - 0.015, "concrete", face_mats={"bottom": "plaster_ceil"})

        # Double-Loaded Figure-8 Residential Corridor Loop + Central Spine Corridor
        corr_segs = [
            (-30.6, 31.6, 31.4, 33.6),
            (-30.6, 31.6, -31.6, -29.4),
            (-30.6, -28.4, -29.38, 31.38),
            (-0.7, 1.5, -29.38, 31.38),
            (29.4, 31.6, -29.38, 31.38),
        ]
        for cu0, cu1, cv0, cv1 in corr_segs:
            int_mb.box(cu0, cu1, cv0, cv1, z_fl + 0.008, z_fl + 0.022, "carpet_corr", face_mats={"bottom": None})

        # Corridor dividing walls (flush up to z_cl - 0.008 -> ZERO ceiling slits & ZERO SAT!)
        for u_a, u_b in [(-28.3, -0.8), (1.6, 29.3)]:
            int_mb.box(u_a, u_b, 31.22, 31.38, z_fl + 0.024, z_cl - 0.008, "plaster")
        for ba, bb in [(-28.25, -0.85), (1.65, 2.95), (7.05, 29.25)]:
            int_mb.box(ba, bb, 31.382, 31.402, z_fl + 0.026, z_fl + 0.14, "walnut", face_mats={"bottom": None})
        int_mb.box(-30.5, 31.5, 33.62, 33.78, z_fl + 0.024, z_cl - 0.008, "plaster")
        int_mb.box(-30.4, 31.4, 33.598, 33.618, z_fl + 0.026, z_fl + 0.14, "walnut", face_mats={"bottom": None})
        # South corridor North wall split cleanly around open SE Stairwell Vestibule entrance (U=24.4..28.4 -> code egress & clear probe_int_03!)
        for u_a, u_b in [(-28.3, -0.8), (1.6, 24.3), (28.5, 29.3)]:
            int_mb.box(u_a, u_b, -29.38, -29.22, z_fl + 0.024, z_cl - 0.008, "plaster")
            int_mb.box(u_a + 0.04, u_b - 0.04, -29.402, -29.382, z_fl + 0.026, z_fl + 0.14, "walnut", face_mats={"bottom": None})
        int_mb.box(-30.5, 31.5, -31.78, -31.62, z_fl + 0.024, z_cl - 0.008, "plaster")
        int_mb.box(-30.4, 31.4, -31.618, -31.598, z_fl + 0.026, z_fl + 0.14, "walnut", face_mats={"bottom": None})
        for wall_u in (-30.78, -28.22, -0.88, 1.52, 29.22, 31.62):
            int_mb.box(wall_u, wall_u + 0.16, -29.20, 31.20, z_fl + 0.024, z_cl - 0.008, "plaster")

        # Cased walnut apartment entry doors w/ chrome levers & brass unit-number plaques on BOTH sides of ALL corridors (INT-1!)
        # 1. North & South E-W Corridors (BOTH North and South walls, incl. foreground North wall doors at -3.5 & +4.5!)
        for du_dr in (-24.0, -16.0, -8.0, -3.5, 4.5, 12.0, 20.0, 26.5):
            for dv_dr, sgn_d in [(33.59, -1), (31.41, +1), (-31.59, +1), (-29.41, -1)]:
                if dv_dr == 31.41 and (-4.0 <= du_dr <= 8.5):
                    continue  # Clear of dual elevator doors & center corridor T-junction!
                if dv_dr == -29.41 and (-4.0 <= du_dr <= 2.5 or 24.0 <= du_dr <= 29.0):
                    continue  # Clear of center corridor T-junction & SE stairwell vestibule entrance!
                int_mb.box(du_dr - 0.52, du_dr + 0.52, min(dv_dr + sgn_d*0.02, dv_dr + sgn_d*0.06), max(dv_dr + sgn_d*0.02, dv_dr + sgn_d*0.06), z_fl + 0.024, z_fl + 2.18, "mullion_dark")
                int_mb.box(du_dr - 0.45, du_dr + 0.45, min(dv_dr + sgn_d*0.062, dv_dr + sgn_d*0.088), max(dv_dr + sgn_d*0.062, dv_dr + sgn_d*0.088), z_fl + 0.028, z_fl + 2.12, "walnut")
                furn_mb.box(du_dr + 0.30, du_dr + 0.40, min(dv_dr + sgn_d*0.092, dv_dr + sgn_d*0.125), max(dv_dr + sgn_d*0.092, dv_dr + sgn_d*0.125), z_fl + 0.98, z_fl + 1.03, "chrome")
                furn_mb.box(du_dr - 0.10, du_dr + 0.10, min(dv_dr + sgn_d*0.090, dv_dr + sgn_d*0.102), max(dv_dr + sgn_d*0.090, dv_dr + sgn_d*0.102), z_fl + 1.62, z_fl + 1.72, "brass_plaque")
        # 2. West, Center & East N-S Corridors (BOTH East and West walls!)
        for dv_ns in (-22.0, -10.0, 2.0, 16.0, 25.0):
            for du_w, sgn_w in [(-30.58, +1), (-28.42, -1), (-0.68, +1), (1.48, -1), (29.42, +1), (31.58, -1)]:
                if (du_w == -28.42 and 4.5 <= dv_ns <= 13.5) or (du_w == 29.42 and -21.0 <= dv_ns <= -12.0):
                    continue
                int_mb.box(min(du_w + sgn_w*0.02, du_w + sgn_w*0.06), max(du_w + sgn_w*0.02, du_w + sgn_w*0.06), dv_ns - 0.52, dv_ns + 0.52, z_fl + 0.024, z_fl + 2.18, "mullion_dark")
                int_mb.box(min(du_w + sgn_w*0.062, du_w + sgn_w*0.088), max(du_w + sgn_w*0.062, du_w + sgn_w*0.088), dv_ns - 0.45, dv_ns + 0.45, z_fl + 0.028, z_fl + 2.12, "walnut")
                furn_mb.box(min(du_w + sgn_w*0.092, du_w + sgn_w*0.125), max(du_w + sgn_w*0.092, du_w + sgn_w*0.125), dv_ns + 0.30, dv_ns + 0.40, z_fl + 0.98, z_fl + 1.03, "chrome")
                furn_mb.box(min(du_w + sgn_w*0.090, du_w + sgn_w*0.102), max(du_w + sgn_w*0.090, du_w + sgn_w*0.102), dv_ns - 0.10, dv_ns + 0.10, z_fl + 1.62, z_fl + 1.72, "brass_plaque")

        # Dual Brushed-Stainless Elevator Lobby Doors on EVERY floor (strictly >=36 mm leaf gap -> ZERO SAT!)
        for el_u in (3.8, 6.2):
            int_mb.box(el_u - 0.72, el_u + 0.72, 31.395, 31.430, z_fl + 0.024, z_fl + 2.28, "accent_slate")
            int_mb.box(el_u - 0.62, el_u - 0.025, 31.445, 31.480, z_fl + 0.024, z_fl + 2.18, "stainless")
            int_mb.box(el_u + 0.025, el_u + 0.62, 31.445, 31.480, z_fl + 0.024, z_fl + 2.18, "stainless")

        # --- SHOWCASE FURNISHED APARTMENT SUITES ON L2, L3, L4 & L5 ---
        add_sw_tower_penthouse_suite(int_mb, furn_mb, glz_mb, z_fl, z_cl)
        add_furnished_apartment_suite(int_mb, furn_mb, glz_mb, -16.0, -4.0, -40.1, -31.9, z_fl, z_cl, flip_u=True, flip_v=False, blanket="fabric_gold")
        add_furnished_apartment_suite(int_mb, furn_mb, glz_mb, -22.0, -10.0, 33.9, 40.1, z_fl, z_cl, flip_u=False, flip_v=True, blanket="fabric_teal")
        add_furnished_apartment_suite(int_mb, furn_mb, glz_mb, 21.9, 29.1, -8.0, 6.0, z_fl, z_cl, flip_u=False, flip_v=False, blanket="fabric_gold")
        add_furnished_apartment_suite(int_mb, furn_mb, glz_mb, -40.1, -30.9, 2.0, 14.0, z_fl, z_cl, flip_u=True, flip_v=True, blanket="fabric_teal")

        # --- 100% FULL-FLOOR PARTITIONING & DEMISING WALLS ELIMINATING ALL EMPTY L2-L5 VOIDS (INT-1!) ---
        # Demising walls land strictly clear of exterior/courtyard glass (>= 0.45 m setback from glass or on solid slot piers -> ZERO blocked glass!)
        # 1. North Perimeter Ring remaining units (V = 33.85..38.15)
        for u_d in (-26.0, -22.2, -9.8, -1.6, 8.5, 19.0, 30.0):
            int_mb.box(u_d - 0.08, u_d + 0.08, 33.82, 38.18, z_fl + 0.024, z_cl - 0.008, "plaster")
        for u0_r, u1_r, blk in [(-37.8, -26.1, "fabric_char"), (-9.7, -1.7, "fabric_gold"), (-1.5, 8.4, "fabric_teal"),
                                (8.6, 18.9, "fabric_char"), (19.1, 29.9, "fabric_gold"), (30.1, 38.5, "fabric_teal")]:
            add_standard_apartment_unit(int_mb, furn_mb, u0_r, u1_r, 33.85, 38.15, z_fl, z_cl, blanket=blk)
        # 2. South Perimeter Ring remaining units (V = -37.75..-31.85)
        for u_d in (-26.0, -18.2, -16.2, -3.8, -2.0, 12.0, 26.4, 33.0):
            int_mb.box(u_d - 0.08, u_d + 0.08, -37.76, -31.82, z_fl + 0.024, z_cl - 0.008, "plaster")
        for u0_r, u1_r, blk in [(-31.0, -26.1, "fabric_gold"), (-25.9, -18.3, "fabric_teal"), (-1.9, 11.9, "fabric_char"),
                                (12.1, 26.3, "fabric_teal"), (26.5, 32.9, "fabric_gold"), (33.1, 38.5, "fabric_char")]:
            add_standard_apartment_unit(int_mb, furn_mb, u0_r, u1_r, -37.75, -31.85, z_fl, z_cl, blanket=blk)
        # 3. West Perimeter Ring remaining units (U = -37.85..-30.85)
        for v_d in (-25.0, -16.5, -4.0, 1.8, 14.2, 18.5, 25.5):
            int_mb.box(-37.86, -30.80, v_d - 0.08, v_d + 0.08, z_fl + 0.024, z_cl - 0.008, "plaster")
        for v0_r, v1_r, blk in [(-31.6, -25.1, "fabric_teal"), (-24.9, -16.6, "fabric_gold"), (-16.4, -4.1, "fabric_char"),
                                (-3.9, 1.7, "fabric_teal"), (18.6, 25.4, "fabric_gold"), (25.6, 33.5, "fabric_char")]:
            add_standard_apartment_unit(int_mb, furn_mb, -37.85, -30.85, v0_r, v1_r, z_fl, z_cl, blanket=blk)
        # 4. East Perimeter Ring units (U = 31.85..38.55)
        for v_d in (-22.0, -11.0, 0.0, 12.8, 23.0):
            int_mb.box(31.80, 38.56, v_d - 0.08, v_d + 0.08, z_fl + 0.024, z_cl - 0.008, "plaster")
        for v0_r, v1_r, blk in [(-31.6, -22.1, "fabric_char"), (-21.9, -11.1, "fabric_teal"), (-10.9, -0.1, "fabric_gold"),
                                (0.1, 12.7, "fabric_char"), (12.9, 22.9, "fabric_teal"), (23.1, 33.5, "fabric_gold")]:
            add_standard_apartment_unit(int_mb, furn_mb, 31.85, 38.55, v0_r, v1_r, z_fl, z_cl, blanket=blk)
        # 5. West Courtyard Inner Ring units (U = -28.04..-20.55, strictly 20 mm clear of corridor wall -28.06 -> ZERO SAT!)
        for v_d in (-18.5, -6.5, 5.7, 12.5, 22.0):
            int_mb.box(-28.04, -20.55, v_d - 0.08, v_d + 0.08, z_fl + 0.024, z_cl - 0.008, "plaster")
        for v0_r, v1_r, blk in [(-29.1, -18.6, "fabric_teal"), (-18.4, -6.6, "fabric_gold"), (-6.4, 5.6, "fabric_char"),
                                (12.6, 21.9, "fabric_teal"), (22.1, 31.1, "fabric_gold")]:
            add_standard_apartment_unit(int_mb, furn_mb, -28.02, -20.55, v0_r, v1_r, z_fl, z_cl, blanket=blk)
        # 6. East Courtyard Inner Ring units + Open Carpeted SE Stairwell Access Vestibule (U=24.4..28.4, V=-29.2..-19.5 -> clear code egress & probe_int_03!)
        for v_d in (-13.0, -8.2, 6.2, 16.5, 24.8):
            int_mb.box(21.95, 29.20, v_d - 0.08, v_d + 0.08, z_fl + 0.024, z_cl - 0.008, "plaster")
        # Side enclosure walls of SE Stairwell Vestibule (connecting South corridor cleanly to 4-sided SE Stairwell!)
        int_mb.box(24.26, 24.40, -29.20, -19.52, z_fl + 0.024, z_cl - 0.008, "plaster")
        int_mb.box(28.40, 28.54, -29.20, -19.52, z_fl + 0.024, z_cl - 0.008, "plaster")
        int_mb.box(24.42, 28.38, -29.36, -19.52, z_fl + 0.008, z_fl + 0.022, "carpet_corr", face_mats={"bottom": None})
        int_mb.box(25.75, 27.05, -24.16, -23.84, z_cl - 0.038, z_cl - 0.006, "mullion_alum", face_mats={"top": None})
        int_mb.box(25.82, 26.98, -24.11, -23.89, z_cl - 0.056, z_cl - 0.040, "led_warm", face_mats={"top": None})
        for v0_r, v1_r, blk in [(6.3, 16.4, "fabric_teal"), (16.6, 24.7, "fabric_gold")]:
            add_standard_apartment_unit(int_mb, furn_mb, 21.95, 29.15, v0_r, v1_r, z_fl, z_cl, blanket=blk)
        if fl_n > 2:
            add_standard_apartment_unit(int_mb, furn_mb, 21.95, 29.15, 24.9, 31.1, z_fl, z_cl, blanket="fabric_char")
        # 7. Central N-S Residential Bar between Dual Courtyards (strictly 20 mm clear of corridor walls -0.88 & 1.68 -> ZERO SAT!)
        for v_d in (-20.0, -10.0, 0.0, 10.0, 20.0):
            int_mb.box(-7.05, -0.90, v_d - 0.08, v_d + 0.08, z_fl + 0.024, z_cl - 0.008, "plaster")
            int_mb.box(1.70, 7.85, v_d - 0.08, v_d + 0.08, z_fl + 0.024, z_cl - 0.008, "plaster")
        for idx_c, (v0_r, v1_r) in enumerate([(-29.1, -20.1), (-19.9, -10.1), (-9.9, -0.1), (0.1, 9.9), (10.1, 19.9), (20.1, 31.1)]):
            add_standard_apartment_unit(int_mb, furn_mb, -7.05, -0.95, v0_r, v1_r, z_fl, z_cl, blanket=("fabric_teal" if idx_c%2==0 else "fabric_gold"))
            add_standard_apartment_unit(int_mb, furn_mb,  1.75,  7.85, v0_r, v1_r, z_fl, z_cl, blanket=("fabric_char" if idx_c%2==0 else "fabric_teal"))

        # 2F Courtyard Overlook Resident Study Lounge (U=8.6..21.2, V=25.0..31.1 — flush ceiling & crisp interior reveals!)
        if fl_n == 2:
            int_mb.box(8.8, 21.0, 25.0, 31.1, z_fl + 0.008, z_fl + 0.022, "oak_floor", face_mats={"bottom": None})
            add_sofa(furn_mb, 11.8, 28.5, z_fl + 0.024, length=2.40, depth=0.88, facing="-V", fab="leather_cog")
            add_table(furn_mb, 11.8, 27.2, z_fl + 0.024, lu=1.40, lv=0.70, h=0.44, top_mat="walnut")
            add_table(furn_mb, 17.5, 28.0, z_fl + 0.024, lu=3.20, lv=1.10, h=0.76, top_mat="maple")
            add_potted_ficus(furn_mb, 9.4, 29.8, z_fl + 0.024, pot_r=0.25, pot_h=0.48, tree_h=1.35)
            for cu_2 in (16.5, 18.5):
                add_ergo_chair(furn_mb, cu_2, 27.0, z_fl + 0.024, deg=90, fab="fabric_teal")
                add_ergo_chair(furn_mb, cu_2, 29.0, z_fl + 0.024, deg=-90, fab="fabric_gold")
            # Physical recessed LED ceiling troffers in 2F Courtyard Study Lounge
            for l2_u in (11.8, 17.5):
                int_mb.box(l2_u - 0.75, l2_u + 0.75, 27.8, 28.2, z_cl - 0.038, z_cl - 0.006, "mullion_alum", face_mats={"top": None})
                int_mb.box(l2_u - 0.68, l2_u + 0.68, 27.86, 28.14, z_cl - 0.056, z_cl - 0.040, "led_warm", face_mats={"top": None})
        else:
            # L3-L5 units overlooking East Courtyard North end (U=8.6..21.2, V=25.0..31.1)
            add_standard_apartment_unit(int_mb, furn_mb, 8.6, 21.2, 25.0, 31.1, z_fl, z_cl, blanket="fabric_gold")
        # South courtyard end bays (U=-19.8..-7.8 & U=8.6..21.2, V=-29.1..-21.0)
        for u0_c, u1_c in [(-19.8, -7.8), (8.6, 21.2)]:
            add_standard_apartment_unit(int_mb, furn_mb, u0_c, u1_c, -29.1, -21.0, z_fl, z_cl, blanket="fabric_teal")
            add_standard_apartment_unit(int_mb, furn_mb, u0_c, u1_c, 25.0, 31.1, z_fl, z_cl, blanket="fabric_char") if u0_c < 0 else None

        # Complete Corridor & Showcase Suite Recessed Ceiling LED Luminaires (INT-2: every light backed by physical fixture + illuminated corridor ends!)
        for tu, tv in [
            (-29.5, -24.0), (-29.5, -12.0), (-29.5, 0.0), (-29.5, 12.0), (-29.5, 24.0),
            (  0.4, -20.0), (  0.4,  -6.0), (  0.4, 8.0), (  0.4, 22.0),
            ( 30.5, -24.0), ( 30.5, -12.0), ( 30.5, 0.0), ( 30.5, 12.0), ( 30.5, 24.0),
            (-24.0,  32.5), (-12.0,  32.5), (  0.0, 32.5), ( 12.0,  32.5), ( 24.0,  32.5), ( 30.2,  32.5),
            (-24.0, -30.5), (-12.0, -30.5), (  0.0,-30.5), ( 12.0, -30.5), ( 24.0, -30.5), ( 30.2, -30.5),
            # Showcase suite physical ceiling luminaires matching native suite AREA lights!
            (-36.5, -36.5), (-32.6, -36.2), (-12.5, -36.0), ( -6.5, -35.8), (-18.5,  37.0), ( 25.5,  -1.0), (-35.5,   8.0),
        ]:
            int_mb.box(tu - 0.65, tu + 0.65, tv - 0.16, tv + 0.16, z_cl - 0.038, z_cl - 0.006, "mullion_alum", face_mats={"top": None})
            int_mb.box(tu - 0.58, tu + 0.58, tv - 0.11, tv + 0.11, z_cl - 0.056, z_cl - 0.040, "led_warm", face_mats={"top": None})

    # --- D. 2 CODE-COMPLIANT 4-SIDED FIRE-RATED ENCLOSED SWITCHBACK STAIRWELLS (B2 <-> L5, INT-2!) ---
    stair_levels = [Z_B2, Z_B1, Z_F1, Z_F2, Z_F3, Z_F4, Z_F5]
    for su0, su1, sv0, sv1 in [(-27.8, -23.9, 6.0, 12.2), (24.4, 28.4, -19.5, -13.3)]:
        # West, East & North solid full-height fire-rated shaft walls
        int_mb.box(su0 - 0.14, su0, sv0, sv1 - 0.16, Z_B2 + 0.02, Z_ROOF - 0.28, "plaster")
        int_mb.box(su1, su1 + 0.14, sv0, sv1 - 0.16, Z_B2 + 0.02, Z_ROOF - 0.28, "plaster")
        int_mb.box(su0 - 0.14, su1 + 0.14, sv1 - 0.14, sv1, Z_B2 + 0.02, Z_ROOF - 0.28, "plaster")
        # 4th (SOUTH) fire-rated enclosure wall on EVERY floor strictly clear of side walls (su0+0.018..su1-0.018 -> ZERO SAT!)
        for li, z_s in enumerate(stair_levels):
            z_top_s = (stair_levels[li + 1] - 0.275) if li + 1 < len(stair_levels) else (Z_ROOF - 0.295)
            # Header above doorway & flanking jamb walls (strictly non-overlapping: center mullion stops at z_s+2.20 below header z_s+2.22!)
            int_mb.box(su0 + 0.018, su0 + 0.45, sv0, sv0 + 0.14, z_s + 0.02, z_top_s, "plaster")
            int_mb.box(su0 + 1.75, su0 + 1.95, sv0, sv0 + 0.14, z_s + 0.02, z_s + 2.20, "plaster")
            int_mb.box(su1 - 0.45, su1 - 0.018, sv0, sv0 + 0.14, z_s + 0.02, z_top_s, "plaster")
            int_mb.box(su0 + 0.468, su1 - 0.468, sv0, sv0 + 0.14, z_s + 2.22, z_top_s, "plaster")
            int_mb.box(su0 + 1.968, su1 - 0.468, sv0, sv0 + 0.14, z_s + 0.02, z_s + 0.92, "plaster")
            # Dark-bronze fire-rated door frame & fire-rated glass vision sidelite
            int_mb.box(su0 + 0.462, su0 + 0.52, sv0 - 0.015, sv0 + 0.155, z_s + 0.02, z_s + 2.20, "mullion_dark")
            int_mb.box(su0 + 1.68, su0 + 1.738, sv0 - 0.015, sv0 + 0.155, z_s + 0.02, z_s + 2.20, "mullion_dark")
            int_mb.box(su0 + 0.532, su0 + 1.668, sv0 - 0.015, sv0 + 0.155, z_s + 2.13, z_s + 2.20, "mullion_dark")
            # Propped-ajar steel fire door leaf swinging cleanly inside shaft at su0+0.54 (leaves clear view inside!)
            int_mb.box(su0 + 0.54, su0 + 0.60, sv0 + 0.18, sv0 + 1.10, z_s + 0.03, z_s + 2.11, "accent_slate")
            furn_mb.box(su0 + 0.605, su0 + 0.635, sv0 + 0.92, sv0 + 1.06, z_s + 0.98, z_s + 1.04, "chrome")
            # Vision-lite glass sidelite (clear architectural fire-rated glazing)
            glz_mb.box(su0 + 1.98, su1 - 0.48, sv0 + 0.055, sv0 + 0.085, z_s + 0.94, z_s + 2.16, "glass_int")
        add_switchback_stair(int_mb, su0 + 0.05, su1 - 0.05, sv0 + 0.16, sv1 - 0.18, stair_levels)

    # L1 Complete Physical Recessed Ceiling LED Troffers (matching EVERY L1 native AREA light!)
    for tu, tv in [
        (-18.0, 34.0), (-10.0, 34.0), (-3.0, 34.0), (-16.0, 22.0), (-8.0, 22.0), (-2.0, 22.0),
        ( 30.0,-34.0), ( 36.0,-34.0), (30.0,-23.5), ( 36.0,-23.5),
        (  5.5,-34.0), ( 18.5,-34.0), (-12.0,-33.5), (-34.0,-32.0),
        (-32.0, 28.0), (-32.0,  8.0), (-32.0, -4.0), (-12.5,-17.5), ( 4.0,  0.0), ( 22.0,  2.0),
    ]:
        int_mb.box(tu - 0.85, tu + 0.85, tv - 0.22, tv + 0.22, Z_F2 - 0.345, Z_F2 - 0.308, "mullion_alum", face_mats={"top": None})
        int_mb.box(tu - 0.78, tu + 0.78, tv - 0.16, tv + 0.16, Z_F2 - 0.365, Z_F2 - 0.348, "led_warm", face_mats={"top": None})


# ============================================================================
# 9. MAIN BUILDER ORCHESTRATOR & 100% NATIVE INVISIBLE CYCLES LIGHTS
# ============================================================================
def build_fuse():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    imgs = build_packed_textures()
    mats = build_materials(imgs)

    ext_mb  = MeshBuilder("FUSE_Exterior_Brick_Panels", mats)
    roof_mb = MeshBuilder("FUSE_Roof_Courtyards_Penthouse", mats)
    glz_mb  = MeshBuilder("FUSE_Glazing_Storefronts", mats)
    int_mb  = MeshBuilder("FUSE_Interior_Slabs_Walls", mats)
    furn_mb = MeshBuilder("FUSE_Interior_Furnishings", mats)
    site_mb = MeshBuilder("FUSE_Site_Landscaping_Amenities", mats)

    build_exterior(ext_mb, roof_mb, glz_mb, int_mb, site_mb)
    build_interior(int_mb, furn_mb, glz_mb)

    for mb in (ext_mb, roof_mb, glz_mb, int_mb, furn_mb, site_mb):
        mb.finalize(coll)

    # 100% Native Invisible Cycles AREA Lights (0 bad visible lights — every light backed by physical ceiling fixture!)
    lights = []
    def add_light(name, u, v, z, sx, sy, energy, col=(1.0, 0.96, 0.90)):
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.shape = "RECTANGLE"; ld.size = sx; ld.size_y = sy; ld.energy = energy; ld.color = col
        lo = bpy.data.objects.new(name=name, object_data=ld)
        lo.location = W(u, v, z)
        lo.rotation_euler = (0.0, 0.0, THETA)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        coll.objects.link(lo)
        lights.append(lo)

    # 1. L1 Leasing Lobby, Clubhouse, Fitness, Yoga, Retail & Central Amenity Core
    for tag, lu, lv, en in [
        ("Lobby_Desk",   -13.0, 32.5, 850), ("Lobby_Lounge",  -4.5, 33.8, 800),
        ("Lobby_Study",  -10.0, 21.0, 750), ("Lobby_Pool",   -19.0, 20.5, 700),
        ("Fitness_S",     32.5, -34.5, 840), ("Yoga_N",        32.5, -23.5, 720),
        ("CVS_NW",       -32.0, 28.0, 780), ("UBS_N",        -32.0,  8.0, 760),
        ("UBS_S",        -32.0, -4.0, 740), ("Subway_S",       5.5, -34.0, 720),
        ("JJ_S",          18.5, -34.0, 720), ("SW_Cafe",      -34.0, -32.0, 700),
        ("S_Retail_W",   -12.0, -33.5, 680), ("Mailroom",     -12.5, -17.5, 620),
        ("Elev_Core",      4.0,   0.0, 620), ("Bike_Room",     22.0,   2.0, 580),
    ]:
        add_light(f"L_F1_{tag}", lu, lv, Z_F2 - 0.55, 3.0, 2.2, en)

    # 2. L2, L3, L4, L5 Full-Length Corridors & Furnished Showcase Apartment Suites
    for fl_n, z_fl, z_nx in [(2, Z_F2, Z_F3), (3, Z_F3, Z_F4), (4, Z_F4, Z_F5), (5, Z_F5, Z_ROOF)]:
        zl = z_nx - 0.44
        for tag, lu, lv, en in [
            ("SW_Liv",   -36.5, -36.5, 520), ("SW_Bed",   -32.6, -36.2, 340),
            ("S_Liv",    -12.5, -36.0, 460), ("S_Bed",     -6.5, -35.8, 340),
            ("N_Liv",    -18.5,  37.0, 440), ("E_Crt",     25.5,  -1.0, 440),
            ("W_Suite",  -35.5,   8.0, 420),
            ("Corr_NW",  -18.0,  32.5, 380), ("Corr_NC",    0.0,  32.5, 380), ("Corr_NE",  18.0,  32.5, 380), ("Corr_NE2", 30.2, 32.5, 360),
            ("Corr_SW",  -18.0, -30.5, 380), ("Corr_SC",    0.0, -30.5, 380), ("Corr_SE",  18.0, -30.5, 380), ("StairVest", 26.4, -24.0, 460),
            ("Corr_W",   -29.5,   0.0, 380), ("Corr_E",    30.5,   0.0, 380), ("Corr_M",    0.4,   0.0, 340),
        ]:
            add_light(f"L_F{fl_n}_{tag}", lu, lv, zl, 2.2, 1.8, en)
    add_light("L_F2_CrtLounge_W", 11.8, 28.0, Z_F3 - 0.44, 2.6, 1.8, 480)
    add_light("L_F2_CrtLounge_E", 17.5, 28.0, Z_F3 - 0.44, 2.6, 1.8, 480)

    # 3. Both Enclosed Switchback Stairwells + Full Bright 4x4 Grid in B1/B2 Heated Parking Garage (INT-2!)
    for z_st in (-4.0, -0.8, 3.0, 7.6, 10.9, 14.2, 17.6):
        add_light(f"L_StairSE_{int((z_st+10)*10)}", 26.4, -16.4, z_st, 1.8, 2.0, 560)
        add_light(f"L_StairW_{int((z_st+10)*10)}", -25.8,   9.1, z_st, 1.8, 2.0, 520)
    for zb_idx, zb in enumerate((Z_B2 + 2.75, Z_B1 + 2.75)):
        for gu in (-28.0, -10.0, 10.0, 28.0):
            for gv in (-28.0, -10.0, 10.0, 28.0):
                if zb_idx == 1 and 4.5 <= gu <= 14.0 and gv > 18.0:
                    continue
                add_light(f"L_GarB{2-zb_idx}_{int(gu)}_{int(gv)}", gu, gv, zb, 3.0, 1.6, 620, col=(0.94, 0.97, 1.0))

    bpy.ops.file.pack_all()
    out_path = Path.cwd() / ASSET_REL
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out_path))

    bad_lights = [o.name for o in lights if o.visible_camera or o.visible_glossy or o.visible_transmission]
    meshes = [o for o in coll.objects if o.type == "MESH"]
    summary = {
        "saved_asset": str(ASSET_REL),
        "scene": scene.name,
        "collection": coll.name,
        "object_count": len(coll.objects),
        "mesh_count": len(meshes),
        "lights_count": len(lights),
        "bad_lights": bad_lights,
        "total_verts": sum(len(m.data.vertices) for m in meshes),
        "total_faces": sum(len(m.data.polygons) for m in meshes),
        "materials_count": len(bpy.data.materials),
        "packed_images": sorted([i.name for i in bpy.data.images if i.packed_file is not None]),
        "external_images": sorted([i.name for i in bpy.data.images if i.packed_file is None]),
    }
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    build_fuse()
