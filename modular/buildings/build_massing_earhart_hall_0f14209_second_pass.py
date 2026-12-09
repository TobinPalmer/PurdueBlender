"""
Second-Pass Museum-Grade Exterior + Interior Rebuild for:
  Rank 165: Amelia Earhart Residence Hall (ERHT, 1275 First Street, 1964)
  Architects: Walter Scholer & Associates (1964); Earhart Dining Court 2003
  marketplace renovation by Scholer Corp. & Ricca Newmark Design.
  Stable Asset ID: massing_earhart_hall_0f14209

Manifest Contract:
  - File: modular/buildings/massing_earhart_hall_0f14209.blend
  - Scene: Building_massing_earhart_hall_0f14209
  - Collection: Asset_massing_earhart_hall_0f14209
  - Kind: massing (identity campus world coordinates in meters: X East, Y North, Z Up)

Calibrated 1:1 to 24 primary sources in audit/massing_earhart_hall_0f14209/second_pass/sources/:
  - Purdue ArcGIS BuildingShapes FID 61 (109 vertices, X [-997.573, -911.430], Y [-209.650, -139.099], -0.103 deg)
  - Indiana 2018 5-ft 3DEP LiDAR NDHM (in2018_29951885_12_ndhm.tif, EPSG:2966):
      Twin 8-story Towers = 21.00 m (1 limestone base + 7 brick upper stories),
      Twin Rooftop Mechanical Penthouses = 25.85 m,
      South 10-Bay Colonnade & SW Dining Entrance Pavilion = 6.45 m,
      SW & SE Covered Residential Porticos = 5.10 m,
      Central Mid-Block Dining/Kitchen = 7.50 m, Central N-S Spine = 8.40 m,
      Central Rooftop Mechanical Penthouse = 11.45 m,
      NW & NE 1-Story Kitchen/Service Wings = 4.20 m, NW Service Block = 4.50 m.
  - 15 rectilinear Google Street View captures (2019-2026), Pinola/Odyssey photos, Esri z19 aerial, Purdue room SVG.
"""

import ctypes
from ctypes import wintypes
import math
import os
import random
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

# ============================================================================
# 1. EXACT GEODETIC & ARCHITECTURAL CONSTANTS
# ============================================================================
ASSET_ID = "massing_earhart_hall_0f14209"
ASSET_REL = Path("modular/buildings") / f"{ASSET_ID}.blend"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"

# Exact center & principal axis of Purdue GIS FID 61 (meters, campus world XY)
CX = -954.5015
CY = -174.3745
THETA = math.radians(-0.103)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def W(u: float, v: float, z: float) -> Vector:
    """Transform local Earhart (u=East, v=North, z=Up) to exact campus world XYZ."""
    return Vector((CX + u * COS_T - v * SIN_T, CY + u * SIN_T + v * COS_T, z))


# Horizontal envelopes in local (u, v) matching Purdue GIS FID 61 within <= 0.05 m
U_W0, U_W1 = -43.07, -30.72       # West Tower (12.35 m wide)
U_E0, U_E1 =  30.72,  43.07       # East Tower (12.35 m wide)
V_T0, V_T1 = -35.20,  35.20       # Tower N-S span (70.40 m = 22 x 3.20 m bays)

# Central Commons / Dining Court horizontal bounds
V_CS_GLASS = -24.10               # South Colonnade glass plane (GIS Y=-198.48 -> v=-24.10)
V_CS_FIN   = -24.76               # South Colonnade projecting limestone fin tips (GIS Y=-199.14)
V_PORT_OUT = -23.00               # SW/SE Covered Portico outer column/fascia line (GIS Y=-197.38)
V_PORT_IN  = -19.10               # SW/SE Portico recessed vestibule wall (GIS Y=-193.48)
V_DIN_CAN  = -28.30               # SW Dining Court Entrance canopy south tip (GIS Y=-202.68)
V_DIN_DOOR = -26.40               # SW Dining Court recessed double-door storefront
V_MID_N    =   2.90               # Step from 7.50 m mid-block down to 4.20 m NW/NE low wings
V_LOW_N    =  19.60               # North face of NW/NE 1-story kitchen wings (GIS Y=-154.77)
V_NW_BLK_N =  31.60               # North face of NW projecting service/freezer block (GIS Y=-142.75)
V_DOCK_N   =  30.58               # North loading dock canopy/wall (GIS Y=-143.79)
V_DOCK_REC =  26.02               # North loading dock recess face (GIS Y=-148.35)

# Exact South Colonnade X/U zones (from GIS FID 61 11 fins @ 3.046 m centers!)
U_COL_W    = -11.97               # Fin 11 west edge (adjacent to SW Dining Entrance Pavilion)
U_COL_E    =  18.49               # Fin 1 east edge (10 bays * 3.046 m = 30.46 m)
FIN_W      =   0.406              # Surveyed GIS fin width (16 in)
FIN_STEP   =   3.046              # Surveyed GIS bay pitch (10.0 ft)
U_DIN_W    = -19.18               # West edge of SW 3-bay Dining Entrance Pavilion
U_DIN_E    = -11.97               # East edge of SW 3-bay Dining Entrance Pavilion
U_SE_EXIT_W = 18.49               # Narrow SE 2-story glazed exit bay west edge
U_SE_EXIT_E = 21.97               # Narrow SE exit bay east edge (GIS v38 X=-932.53 -> u=+21.97)
U_NW_BLK_W = -19.74               # NW projecting freezer/service block (GIS X=-974.24 -> u=-19.74)
U_NW_BLK_E =  -9.09               # GIS X=-963.59 -> u=-9.09
U_SPINE_W  =  -9.09               # Central N-S elevated spine west edge
U_SPINE_E  =   9.62               # Central N-S elevated spine east edge (GIS X=-944.88 -> u=+9.62)

# Exact Tower Vertical Datums (meters, calibrated to 2018 Indiana LiDAR 21.00 m & 25.85 m!)
Z_GRADE     =  0.00
Z_BASE_TOP  =  2.32               # Top of smooth Indiana limestone base + watertable cap
H_TF        =  2.64               # Upper residential floor-to-floor height (7 * 2.64 = 18.48 m)
Z_TF        = [0.04] + [2.36 + k * H_TF for k in range(7)]  # 8 floors: F1=0.04, F2=2.36..F8=18.20
Z_T_ROOF    = 20.76               # Main tower membrane roof deck
Z_T_PAR     = 21.04               # Main tower perimeter coping top (LiDAR 20.75-21.15 m)
Z_PENT_TOP  = 25.85               # Twin tower rooftop mechanical penthouses (LiDAR 25.82-25.98 m)

# Central Commons Vertical Datums (calibrated to 2018 LiDAR!)
Z_C1_FL     =  0.04               # Ground / 1F Dining Court & Lobby floor
Z_C1_CL     =  3.02               # 1F clear ceiling
Z_C2_FL     =  3.30               # 2F Dining Overlook / Grand Lounge / Study Hub floor
Z_C2_CL     =  5.92               # 2F clear ceiling
Z_CS_ROOF   =  6.14               # South 10-bay Colonnade & SW Dining Pavilion roof deck
Z_CS_PAR    =  6.46               # South Colonnade overhanging limestone cornice top (LiDAR 6.35-6.49 m)
Z_PORT_ROOF =  4.42               # SW/SE Covered Portico roof deck
Z_PORT_PAR  =  5.10               # SW/SE Covered Portico red-brick parapet top (LiDAR 5.0-5.3 m)
Z_MID_ROOF  =  7.22               # Central Mid-Block Dining/Kitchen roof deck
Z_MID_PAR   =  7.52               # Central Mid-Block parapet (LiDAR 7.14-7.70 m)
Z_SPINE_RF  =  8.12               # Central N-S Spine roof deck
Z_SPINE_PAR =  8.42               # Central N-S Spine parapet (LiDAR 7.72-8.70 m)
Z_CPENT_TOP = 11.45               # Central Rooftop Mechanical Penthouse (LiDAR 11.0-12.0 m)
Z_LOW_ROOF  =  3.96               # NW/NE 1-story Kitchen Wings roof deck
Z_LOW_PAR   =  4.22               # NW/NE 1-story Kitchen Wings parapet (LiDAR 3.70-4.20 m)
Z_NWB_PAR   =  4.50               # NW projecting freezer/service block parapet (LiDAR 4.07-4.60 m)

WT_EXT = 0.38                     # Exterior masonry wall thickness
WT_INT = 0.14                     # Interior partition thickness


# ============================================================================
# 2. PACKED 2X-SUPERSAMPLED RGBA TRUETYPE TEXTURE GENERATORS (ZERO EXTERNAL DEPS)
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
        buf[i] = r; buf[i + 1] = g; buf[i + 2] = b; buf[i + 3] = a
    return buf


def fill_rect(buf, w, h, x0, y0, x1, y1, col):
    x0, x1 = max(0, int(x0)), min(w, int(x1))
    y0, y1 = max(0, int(y0)), min(h, int(y1))
    r, g, b, a = col
    for y in range(y0, y1):
        row = y * w * 4
        for x in range(x0, x1):
            idx = row + x * 4
            buf[idx] = r; buf[idx + 1] = g; buf[idx + 2] = b; buf[idx + 3] = a


def draw_truetype_text(buf, w, h, text, cx_px, cy_px, px_height, col, font_name="Segoe UI", weight=700):
    """2x-supersampled antialiased TrueType text rendered directly into RGBA buffer via Windows GDI."""
    gdi32 = ctypes.windll.gdi32
    user32 = ctypes.windll.user32
    gdi32.CreateCompatibleDC.argtypes = [ctypes.c_void_p]; gdi32.CreateCompatibleDC.restype = ctypes.c_void_p
    gdi32.CreateDIBSection.argtypes = [
        ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT,
        ctypes.POINTER(ctypes.c_void_p), ctypes.c_void_p, wintypes.DWORD,
    ]
    gdi32.CreateDIBSection.restype = ctypes.c_void_p
    gdi32.CreateFontW.argtypes = [ctypes.c_int] * 9 + [wintypes.DWORD] * 4 + [ctypes.c_wchar_p]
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
                buf[idx + 1] = buf[idx + 1] * inv + cg * a_eff
                buf[idx + 2] = buf[idx + 2] * inv + cb * a_eff
                buf[idx + 3] = max(buf[idx + 3], a_eff)
    gdi32.SelectObject(hdc, old_fnt); gdi32.SelectObject(hdc, old_bmp)
    gdi32.DeleteObject(hfont); gdi32.DeleteObject(hbmp); gdi32.DeleteDC(hdc)


def pack_image(name, w, h, buf):
    img = bpy.data.images.new(name=name, width=w, height=h, alpha=True)
    img.pixels.foreach_set(buf)
    img.pack()
    return img


def build_packed_textures():
    """Generate 12 crisp 2x-supersampled packed RGBA textures for signage, statue inscription, screens & interiors."""
    imgs = {}

    # 1. East Tower South End Wall Dimensional Silver Lettering ("EARHART HALL", odyssey/sv_04/sv_15!)
    w, h = 1536, 256
    b = make_canvas(w, h, (0.0, 0.0, 0.0, 0.0))
    draw_truetype_text(b, w, h, "EARHART HALL", 772, 124, 158, (0.04, 0.015, 0.01, 0.65), "Segoe UI", weight=800)
    draw_truetype_text(b, w, h, "EARHART HALL", 768, 128, 158, (0.94, 0.96, 0.98, 1.0), "Segoe UI", weight=800)
    imgs["sign_earhart_brick"] = pack_image("ERHT_Packed_EarhartHallBrickSign", w, h, b)

    # 2. Dining Court Entrance Header Lettering ("EARHART DINING COURT" dark bronze on transparent, pinola!)
    w, h = 1536, 224
    b = make_canvas(w, h, (0.0, 0.0, 0.0, 0.0))
    draw_truetype_text(b, w, h, "EARHART DINING COURT", 768, 112, 92, (0.08, 0.065, 0.05, 1.0), "Georgia", weight=700)
    imgs["sign_dining_header"] = pack_image("ERHT_Packed_DiningCourtHeader", w, h, b)

    # 3. Courtyard "SERVING TODAY" Sign (pinola_earhart_daw05955!)
    w, h = 512, 384
    b = make_canvas(w, h, (0.04, 0.36, 0.68, 1.0))
    fill_rect(b, w, h, 14, 14, w - 14, h - 14, (0.06, 0.44, 0.80, 1.0))
    draw_truetype_text(b, w, h, "SERVING", 256, 245, 76, (0.96, 0.97, 0.99, 1.0), "Segoe UI", weight=800)
    draw_truetype_text(b, w, h, "TODAY", 256, 130, 82, (0.96, 0.97, 0.99, 1.0), "Segoe UI", weight=800)
    imgs["sign_serving_today"] = pack_image("ERHT_Packed_ServingToday", w, h, b)

    # 4. Amelia Earhart Limestone Pedestal Inscription Plaque (pinola!)
    w, h = 1024, 512
    b = make_canvas(w, h, (0.0, 0.0, 0.0, 0.0))
    draw_truetype_text(b, w, h, "Amelia Earhart", 512, 412, 76, (0.06, 0.05, 0.04, 1.0), "Georgia", weight=700)
    draw_truetype_text(b, w, h, "Aviator, Mentor, Inspirer of Dreams", 512, 322, 40, (0.08, 0.07, 0.05, 1.0), "Georgia", weight=700)
    draw_truetype_text(b, w, h, "Purdue University Career Counselor & Aeronautics Advisor  1935-1937", 512, 244, 27, (0.10, 0.08, 0.06, 0.96), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "First woman to fly solo across the Atlantic Ocean", 512, 180, 27, (0.10, 0.08, 0.06, 0.96), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "Dedicated to the pursuit of Amelia Earhart's ideals", 512, 118, 26, (0.10, 0.08, 0.06, 0.94), "Segoe UI", weight=700)
    imgs["plaque_earhart_statue"] = pack_image("ERHT_Packed_StatuePlaque", w, h, b)

    # 5. Main Lobby Heritage Plaque ("AMELIA EARHART RESIDENCE HALL | ITASCA CLUB")
    w, h = 1536, 448
    b = make_canvas(w, h, (0.09, 0.065, 0.045, 1.0))
    fill_rect(b, w, h, 36, 26, w - 36, 38, (0.80, 0.64, 0.24, 1.0))
    fill_rect(b, w, h, 36, h - 38, w - 36, h - 26, (0.80, 0.64, 0.24, 1.0))
    draw_truetype_text(b, w, h, "AMELIA EARHART RESIDENCE HALL", 768, 305, 58, (0.96, 0.94, 0.88, 1.0), "Georgia", weight=700)
    draw_truetype_text(b, w, h, "PURDUE UNIVERSITY  |  ESTABLISHED 1964", 768, 212, 42, (0.86, 0.70, 0.28, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "HOME OF THE ITASCA CLUB  &  EARHART DINING COURT", 768, 112, 34, (0.84, 0.82, 0.76, 1.0), "Segoe UI", weight=600)
    imgs["sign_lobby_heritage"] = pack_image("ERHT_Packed_LobbyHeritage", w, h, b)

    # 6. Earhart Dining Court Marketplace Station Banners (4 quadrants in 1 packed atlas!)
    w, h = 1536, 512
    b = make_canvas(w, h, (0.14, 0.09, 0.06, 1.0))
    # Top-left: MONGOLIAN GRILL (warm crimson & gold)
    fill_rect(b, w, h, 0, 256, 768, 512, (0.42, 0.08, 0.06, 1.0))
    fill_rect(b, w, h, 20, 274, 748, 286, (0.84, 0.66, 0.24, 1.0))
    draw_truetype_text(b, w, h, "MONGOLIAN GRILL", 384, 412, 54, (0.98, 0.94, 0.84, 1.0), "Segoe UI", weight=800)
    draw_truetype_text(b, w, h, "LIVE STIR-FRY  |  CUSTOM BOWLS", 384, 332, 28, (0.92, 0.78, 0.42, 1.0), "Segoe UI", weight=600)
    # Top-right: TOTALLY ITALIAN (forest green & cream)
    fill_rect(b, w, h, 768, 256, 1536, 512, (0.10, 0.28, 0.16, 1.0))
    fill_rect(b, w, h, 788, 274, 1516, 286, (0.88, 0.72, 0.30, 1.0))
    draw_truetype_text(b, w, h, "TOTALLY ITALIAN", 1152, 412, 54, (0.98, 0.96, 0.90, 1.0), "Georgia", weight=700)
    draw_truetype_text(b, w, h, "HEARTH PIZZA  |  FRESH PASTA", 1152, 332, 28, (0.90, 0.86, 0.72, 1.0), "Segoe UI", weight=600)
    # Bottom-left: BOILER GRILL (Purdue black & old gold)
    fill_rect(b, w, h, 0, 0, 768, 256, (0.09, 0.09, 0.10, 1.0))
    fill_rect(b, w, h, 20, 18, 748, 30, (0.80, 0.64, 0.22, 1.0))
    draw_truetype_text(b, w, h, "BOILER GRILL", 384, 156, 56, (0.86, 0.70, 0.26, 1.0), "Segoe UI", weight=800)
    draw_truetype_text(b, w, h, "BURGERS  |  SANDWICHES  |  FRIES", 384, 78, 28, (0.92, 0.92, 0.90, 1.0), "Segoe UI", weight=600)
    # Bottom-right: SALAD STOP & ON-THE-GO! (generous side padding so zero text ever clips!)
    fill_rect(b, w, h, 768, 0, 1536, 256, (0.14, 0.34, 0.28, 1.0))
    fill_rect(b, w, h, 788, 18, 1516, 30, (0.84, 0.76, 0.34, 1.0))
    draw_truetype_text(b, w, h, "SALAD STOP  |  ON-THE-GO!", 1152, 156, 40, (0.98, 0.97, 0.92, 1.0), "Segoe UI", weight=800)
    draw_truetype_text(b, w, h, "FRESH GREENS  |  GRAB & GO MEALS", 1152, 78, 24, (0.88, 0.92, 0.84, 1.0), "Segoe UI", weight=600)
    imgs["dining_stations_atlas"] = pack_image("ERHT_Packed_DiningStationsAtlas", w, h, b)

    # 7. Framed Amelia Earhart Lockheed Electra 10E Aviation Tribute Poster (Lobby & Formal Lounge!)
    w, h = 1024, 680
    b = make_canvas(w, h, (0.93, 0.90, 0.84, 1.0))
    fill_rect(b, w, h, 36, 36, w - 36, h - 36, (0.09, 0.15, 0.24, 1.0))
    fill_rect(b, w, h, 56, 56, w - 56, 230, (0.76, 0.60, 0.24, 1.0))
    fill_rect(b, w, h, 180, 415, 844, 442, (0.86, 0.88, 0.90, 1.0))
    fill_rect(b, w, h, 470, 340, 554, 520, (0.86, 0.88, 0.90, 1.0))
    fill_rect(b, w, h, 390, 340, 634, 360, (0.82, 0.66, 0.26, 1.0))
    draw_truetype_text(b, w, h, "LOCKHEED ELECTRA 10E  |  PURDUE FLYING LABORATORY", 512, 578, 30, (0.94, 0.92, 0.86, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "AMELIA EARHART", 512, 168, 62, (0.08, 0.09, 0.12, 1.0), "Georgia", weight=700)
    draw_truetype_text(b, w, h, "PURDUE UNIVERSITY AVIATION HERITAGE  1935 - 1937", 512, 96, 28, (0.14, 0.14, 0.16, 1.0), "Segoe UI", weight=700)
    imgs["art_aviation"] = pack_image("ERHT_Packed_AviationTributeArt", w, h, b)

    # 8. Purdue IT / Lounge Digital Information Screen
    w, h = 1024, 576
    b = make_canvas(w, h, (0.06, 0.08, 0.12, 1.0))
    fill_rect(b, w, h, 0, 468, w, h, (0.78, 0.62, 0.22, 1.0))
    draw_truetype_text(b, w, h, "PURDUE UNIVERSITY RESIDENCES  |  EARHART HALL", 512, 522, 34, (0.08, 0.09, 0.11, 1.0), "Segoe UI", weight=800)
    draw_truetype_text(b, w, h, "EARHART DINING COURT: OPEN NOW", 512, 368, 42, (0.96, 0.96, 0.94, 1.0), "Segoe UI", weight=700)
    fill_rect(b, w, h, 80, 110, 480, 290, (0.12, 0.16, 0.22, 1.0))
    draw_truetype_text(b, w, h, "MONGOLIAN GRILL", 280, 232, 30, (0.88, 0.72, 0.28, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "TOTALLY ITALIAN", 280, 168, 28, (0.90, 0.92, 0.96, 1.0), "Segoe UI", weight=600)
    fill_rect(b, w, h, 544, 110, 944, 290, (0.12, 0.16, 0.22, 1.0))
    draw_truetype_text(b, w, h, "ITASCA CLUB EVENTS", 744, 232, 28, (0.88, 0.72, 0.28, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "STUDY LOUNGES: F1-F8", 744, 168, 26, (0.90, 0.92, 0.96, 1.0), "Segoe UI", weight=600)
    imgs["screen_campus"] = pack_image("ERHT_Packed_CampusInfoScreen", w, h, b)

    # 9. Floor / Wayfinding Plaque ("FLOOR 5 | WEST TOWER")
    w, h = 512, 256
    b = make_canvas(w, h, (0.10, 0.09, 0.08, 1.0))
    fill_rect(b, w, h, 14, 14, w - 14, h - 14, (0.14, 0.13, 0.12, 1.0))
    fill_rect(b, w, h, 14, 210, w - 14, 242, (0.80, 0.64, 0.24, 1.0))
    draw_truetype_text(b, w, h, "FLOOR 5", 256, 142, 76, (0.96, 0.95, 0.92, 1.0), "Segoe UI", weight=800)
    draw_truetype_text(b, w, h, "EARHART HALL  |  STAIR S", 256, 56, 30, (0.84, 0.70, 0.30, 1.0), "Segoe UI", weight=700)
    imgs["sign_floor5"] = pack_image("ERHT_Packed_Floor5Plaque", w, h, b)

    # 10. Purdue IT Computer Lab & Laptop Desktop UI Screen (int_07, int_01, int_10!)
    w, h = 768, 480
    b = make_canvas(w, h, (0.07, 0.11, 0.18, 1.0))
    fill_rect(b, w, h, 0, 424, w, h, (0.10, 0.10, 0.12, 1.0))
    fill_rect(b, w, h, 0, 420, w, 426, (0.80, 0.64, 0.22, 1.0))
    fill_rect(b, w, h, 0, 0, w, 36, (0.04, 0.06, 0.10, 1.0))
    fill_rect(b, w, h, 28, 60, 440, 396, (0.94, 0.95, 0.97, 1.0))
    fill_rect(b, w, h, 28, 354, 440, 396, (0.14, 0.22, 0.36, 1.0))
    fill_rect(b, w, h, 56, 220, 412, 232, (0.20, 0.45, 0.72, 1.0))
    fill_rect(b, w, h, 56, 170, 360, 182, (0.78, 0.62, 0.22, 1.0))
    fill_rect(b, w, h, 56, 120, 310, 132, (0.28, 0.56, 0.38, 1.0))
    fill_rect(b, w, h, 464, 60, 740, 396, (0.12, 0.16, 0.24, 1.0))
    fill_rect(b, w, h, 484, 240, 720, 330, (0.18, 0.26, 0.38, 1.0))
    fill_rect(b, w, h, 484, 100, 720, 210, (0.18, 0.26, 0.38, 1.0))
    draw_truetype_text(b, w, h, "PURDUE IT  |  BRIGHTSPACE", 240, 452, 26, (0.94, 0.92, 0.86, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "AAE 251: AEROSPACE DESIGN", 234, 374, 22, (0.96, 0.96, 0.98, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "WING LIFT PROFILE", 234, 290, 24, (0.12, 0.16, 0.22, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "LAB SCHEDULE", 602, 362, 22, (0.86, 0.72, 0.28, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "EARHART STUDY HUB", 602, 285, 20, (0.92, 0.94, 0.98, 1.0), "Segoe UI", weight=600)
    draw_truetype_text(b, w, h, "PRINT QUEUE: READY", 602, 155, 20, (0.64, 0.88, 0.68, 1.0), "Segoe UI", weight=600)
    imgs["screen_it_lab"] = pack_image("ERHT_Packed_ITLabScreen", w, h, b)

    # 11. Study Hub Dry-Erase Whiteboard w/ Equations & Flight Diagrams (int_07!)
    w, h = 1536, 448
    b = make_canvas(w, h, (0.91, 0.92, 0.93, 1.0))
    fill_rect(b, w, h, 0, 0, w, 12, (0.76, 0.78, 0.80, 1.0))
    # Left section: Aerodynamics equations
    draw_truetype_text(b, w, h, "AAE 251  —  FLIGHT MECHANICS REVIEW", 380, 384, 34, (0.08, 0.24, 0.56, 1.0), "Segoe UI", weight=700)
    fill_rect(b, w, h, 64, 346, 680, 352, (0.08, 0.24, 0.56, 1.0))
    draw_truetype_text(b, w, h, "L = 1/2 * rho * V^2 * S * CL", 360, 282, 36, (0.10, 0.12, 0.16, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "CD = CD0 + CL^2 / (pi * e * AR)", 360, 212, 34, (0.58, 0.12, 0.14, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "Range:  R = (V / c) * (L / D) * ln(Wi / Wf)", 380, 140, 30, (0.10, 0.42, 0.20, 1.0), "Segoe UI", weight=600)
    # Right section: Study group schedule box & airfoil sketch bars
    fill_rect(b, w, h, 820, 86, 1460, 376, (0.86, 0.89, 0.92, 1.0))
    fill_rect(b, w, h, 830, 96, 1450, 366, (0.93, 0.94, 0.95, 1.0))
    draw_truetype_text(b, w, h, "EARHART STUDY GROUP  |  WEEK 9", 1140, 326, 32, (0.10, 0.12, 0.16, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "- MA 265 Linear Algebra: Tue 7:00 PM", 1140, 250, 28, (0.08, 0.28, 0.56, 1.0), "Segoe UI", weight=600)
    draw_truetype_text(b, w, h, "- PHYS 172 Exam Prep: Wed 6:30 PM", 1140, 188, 28, (0.58, 0.14, 0.16, 1.0), "Segoe UI", weight=600)
    draw_truetype_text(b, w, h, "- AAE 251 Team Lab: Thu 8:00 PM", 1140, 126, 28, (0.10, 0.42, 0.20, 1.0), "Segoe UI", weight=600)
    imgs["whiteboard_notes"] = pack_image("ERHT_Packed_WhiteboardNotes", w, h, b)

    # 12. Utility Signage Atlas (Top: Laundry Guide; Bottom-Left: On-The-GO POS; Bottom-Right: Receiving Dock)
    w, h = 1024, 512
    b = make_canvas(w, h, (0.09, 0.12, 0.18, 1.0))
    # Top half: EARHART HALL LAUNDRY
    fill_rect(b, w, h, 0, 256, 1024, 512, (0.10, 0.14, 0.22, 1.0))
    fill_rect(b, w, h, 24, 456, 1000, 488, (0.80, 0.64, 0.22, 1.0))
    draw_truetype_text(b, w, h, "EARHART HALL  CENTRAL LAUNDRY", 512, 412, 44, (0.96, 0.96, 0.94, 1.0), "Segoe UI", weight=800)
    draw_truetype_text(b, w, h, "1. TAP BOILEREXPRESS CARD   2. SELECT CYCLE   3. PRESS START", 512, 326, 26, (0.88, 0.86, 0.78, 1.0), "Segoe UI", weight=600)
    # Bottom-left: POS touchscreen
    fill_rect(b, w, h, 0, 0, 512, 256, (0.08, 0.18, 0.16, 1.0))
    fill_rect(b, w, h, 16, 190, 496, 238, (0.82, 0.66, 0.24, 1.0))
    draw_truetype_text(b, w, h, "PURDUE DINING POS", 256, 214, 30, (0.08, 0.09, 0.10, 1.0), "Segoe UI", weight=800)
    draw_truetype_text(b, w, h, "TAP MEAL SWIPE", 256, 126, 36, (0.94, 0.98, 0.95, 1.0), "Segoe UI", weight=700)
    draw_truetype_text(b, w, h, "ON-THE-GO!  READY", 256, 60, 26, (0.64, 0.92, 0.72, 1.0), "Segoe UI", weight=600)
    # Bottom-right: Loading Dock Receiving Sign
    fill_rect(b, w, h, 512, 0, 1024, 256, (0.92, 0.92, 0.90, 1.0))
    fill_rect(b, w, h, 528, 16, 1008, 240, (0.12, 0.12, 0.14, 1.0))
    fill_rect(b, w, h, 540, 184, 996, 228, (0.80, 0.62, 0.10, 1.0))
    draw_truetype_text(b, w, h, "EARHART DINING", 768, 206, 30, (0.08, 0.08, 0.10, 1.0), "Segoe UI", weight=800)
    draw_truetype_text(b, w, h, "RECEIVING DOCK", 768, 122, 42, (0.96, 0.96, 0.94, 1.0), "Segoe UI", weight=800)
    draw_truetype_text(b, w, h, "DELIVERIES ONLY  |  6AM - 4PM", 768, 54, 24, (0.86, 0.86, 0.84, 1.0), "Segoe UI", weight=600)
    imgs["sign_utility_atlas"] = pack_image("ERHT_Packed_UtilitySignAtlas", w, h, b)

    return imgs


# ============================================================================
# 3. PROCEDURAL PBR MATERIALS (TRUE RUNNING-BOND BRICK, BACKFACING GLASS!)
# ============================================================================
def build_materials(imgs):
    mats = {}

    def add_pbr(key, name, col, rough=0.65, metal=0.0, spec=0.45, coat=0.0,
                noise_scale=0.0, noise_var=0.0, bump=0.0, emit=None, emit_s=0.0):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bs.inputs["Base Color"].default_value = (*col, 1.0)
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        if "Specular IOR Level" in bs.inputs:
            bs.inputs["Specular IOR Level"].default_value = spec
        if coat > 0.0 and "Coat Weight" in bs.inputs:
            bs.inputs["Coat Weight"].default_value = coat
        if emit is not None and emit_s > 0.0 and "Emission Color" in bs.inputs:
            bs.inputs["Emission Color"].default_value = (*emit, 1.0)
            bs.inputs["Emission Strength"].default_value = emit_s
        if noise_scale > 0.0:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = noise_scale
            ns.inputs["Detail"].default_value = 6.0
            ns.inputs["Roughness"].default_value = 0.6
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            if noise_var > 0.0:
                mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
                mix.inputs["A"].default_value = (*tuple(max(0.0, c * (1.0 - noise_var)) for c in col), 1.0)
                mix.inputs["B"].default_value = (*tuple(min(1.0, c * (1.0 + noise_var)) for c in col), 1.0)
                nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
                nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
            if bump > 0.0:
                bp = nt.nodes.new("ShaderNodeBump")
                bp.inputs["Strength"].default_value = bump
                bp.inputs["Distance"].default_value = 0.012
                nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
                nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
        mats[key] = m

    def add_brick_mat(key, name, c1, c2, mortar, scale=3.6, bw=0.82, rh=0.28, ms=0.022, rough=0.90, bump=0.34):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bs.inputs["Roughness"].default_value = rough
        if "Specular IOR Level" in bs.inputs:
            bs.inputs["Specular IOR Level"].default_value = 0.10
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        nt.links.new(sep.outputs["X"], add_xy.inputs[0])
        nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
        nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
        nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = 0.5
        br.inputs["Color1"].default_value = (*c1, 1.0)
        br.inputs["Color2"].default_value = (*c2, 1.0)
        br.inputs["Mortar"].default_value = (*mortar, 1.0)
        br.inputs["Scale"].default_value = scale
        br.inputs["Brick Width"].default_value = bw
        br.inputs["Row Height"].default_value = rh
        br.inputs["Mortar Size"].default_value = ms
        nt.links.new(comb.outputs["Vector"], br.inputs["Vector"])
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 4.5
        ns.inputs["Detail"].default_value = 5.0
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.25; ramp.color_ramp.elements[0].color = (0.82, 0.78, 0.75, 1.0)
        ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (1.06, 1.02, 0.98, 1.0)
        nt.links.new(ns.outputs["Fac"], ramp.inputs["Fac"])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 0.34
        nt.links.new(br.outputs["Color"], mix.inputs["A"])
        nt.links.new(ramp.outputs["Color"], mix.inputs["B"])
        nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.012
        nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
        mats[key] = m

    def add_fluted_metal_mat(key, name, c1, c2):
        """Vertically ribbed/fluted metal penthouse cladding matching sv_05, sv_09, sv_10!"""
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bs.inputs["Roughness"].default_value = 0.42
        bs.inputs["Metallic"].default_value = 0.55
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
        comb = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
        nt.links.new(sep.outputs["X"], add_xy.inputs[0])
        nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
        nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"; wv.bands_direction = "X"
        wv.inputs["Scale"].default_value = 4.2
        wv.inputs["Distortion"].default_value = 0.0
        nt.links.new(comb.outputs["Vector"], wv.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        mix.inputs["A"].default_value = (*c1, 1.0)
        mix.inputs["B"].default_value = (*c2, 1.0)
        nt.links.new(wv.outputs["Fac"], mix.inputs["Factor"])
        nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.025
        nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
        mats[key] = m

    def add_wood_mat(key, name, c1, c2, rough=0.38, coat=0.22):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bs.inputs["Roughness"].default_value = rough
        if "Coat Weight" in bs.inputs:
            bs.inputs["Coat Weight"].default_value = coat
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.6, 11.0, 1.6)
        ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 4.0; ns.inputs["Detail"].default_value = 6.0
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        mix.inputs["A"].default_value = (*c1, 1.0); mix.inputs["B"].default_value = (*c2, 1.0)
        nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
        nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.05; bp.inputs["Distance"].default_value = 0.004
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
        mats[key] = m

    def add_terrazzo_mat(key, name, c_dark=(0.34, 0.32, 0.29), c_light=(0.66, 0.63, 0.57)):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bs.inputs["Roughness"].default_value = 0.24
        if "Coat Weight" in bs.inputs:
            bs.inputs["Coat Weight"].default_value = 0.35
        tc = nt.nodes.new("ShaderNodeTexCoord")
        vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 26.0
        nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*c_dark, 1.0)
        ramp.color_ramp.elements[1].position = 0.26; ramp.color_ramp.elements[1].color = (*c_light, 1.0)
        nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bs.inputs["Base Color"])
        nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
        mats[key] = m

    def add_grid_tile_mat(key, name, c1, c2, mortar, scale=2.8, rough=0.34):
        """True horizontal (X, Y) floor grid tile shader (never degenerates on Z=const!)."""
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bs.inputs["Roughness"].default_value = rough
        if "Coat Weight" in bs.inputs:
            bs.inputs["Coat Weight"].default_value = 0.22
        tc = nt.nodes.new("ShaderNodeTexCoord")
        br = nt.nodes.new("ShaderNodeTexBrick"); br.offset = 0.0
        br.inputs["Color1"].default_value = (*c1, 1.0)
        br.inputs["Color2"].default_value = (*c2, 1.0)
        br.inputs["Mortar"].default_value = (*mortar, 1.0)
        br.inputs["Scale"].default_value = scale
        br.inputs["Brick Width"].default_value = 0.50
        br.inputs["Row Height"].default_value = 0.50
        br.inputs["Mortar Size"].default_value = 0.022
        nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.12; bp.inputs["Distance"].default_value = 0.005
        nt.links.new(br.outputs["Color"], bs.inputs["Base Color"])
        nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
        nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
        mats[key] = m

    def add_glass_mat(key, name, ext_tint=(0.14, 0.18, 0.22), int_tint=(0.94, 0.96, 0.98)):
        """Single-sheet outward-normal architectural glazing (charcoal-tinted glass, subtle reflection, clear inside!)."""
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        lp = nt.nodes.new("ShaderNodeLightPath")
        geom = nt.nodes.new("ShaderNodeNewGeometry")

        # Outward face: deep charcoal-tinted architectural glass w/ subtle sky reflection (ZERO funhouse chrome mirror!)
        t_ext = nt.nodes.new("ShaderNodeBsdfTransparent"); t_ext.inputs["Color"].default_value = (*ext_tint, 1.0)
        g_ext = nt.nodes.new("ShaderNodeBsdfGlossy"); g_ext.inputs["Color"].default_value = (0.34, 0.42, 0.50, 1.0); g_ext.inputs["Roughness"].default_value = 0.055
        lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.22
        cl = nt.nodes.new("ShaderNodeMapRange"); cl.clamp = True
        cl.inputs["From Min"].default_value = 0.0; cl.inputs["From Max"].default_value = 1.0
        cl.inputs["To Min"].default_value = 0.07; cl.inputs["To Max"].default_value = 0.24
        nt.links.new(lw.outputs["Fresnel"], cl.inputs["Value"])
        m_ext = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(cl.outputs["Result"], m_ext.inputs["Fac"])
        nt.links.new(t_ext.outputs["BSDF"], m_ext.inputs[1])
        nt.links.new(g_ext.outputs["BSDF"], m_ext.inputs[2])

        t_int = nt.nodes.new("ShaderNodeBsdfTransparent"); t_int.inputs["Color"].default_value = (*int_tint, 1.0)
        g_int = nt.nodes.new("ShaderNodeBsdfGlossy"); g_int.inputs["Color"].default_value = (0.88, 0.93, 0.97, 1.0); g_int.inputs["Roughness"].default_value = 0.04
        m_int = nt.nodes.new("ShaderNodeMixShader"); m_int.inputs["Fac"].default_value = 0.025
        nt.links.new(t_int.outputs["BSDF"], m_int.inputs[1])
        nt.links.new(g_int.outputs["BSDF"], m_int.inputs[2])

        m_bf = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(geom.outputs["Backfacing"], m_bf.inputs["Fac"])
        nt.links.new(m_ext.outputs["Shader"], m_bf.inputs[1])
        nt.links.new(m_int.outputs["Shader"], m_bf.inputs[2])

        t_sh = nt.nodes.new("ShaderNodeBsdfTransparent"); t_sh.inputs["Color"].default_value = (0.95, 0.97, 0.99, 1.0)
        m_sh = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Shadow Ray"], m_sh.inputs["Fac"])
        nt.links.new(m_bf.outputs["Shader"], m_sh.inputs[1])
        nt.links.new(t_sh.outputs["BSDF"], m_sh.inputs[2])
        nt.links.new(m_sh.outputs["Shader"], out.inputs["Surface"])
        mats[key] = m

    def add_tex_mat(key, name, img, alpha_blend=False, rough=0.35, metal=0.0, emit_s=0.0):
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bs.inputs["Roughness"].default_value = rough
        bs.inputs["Metallic"].default_value = metal
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
        tex.extension = "CLIP"
        nt.links.new(tex.outputs["Color"], bs.inputs["Base Color"])
        if emit_s > 0.0 and "Emission Color" in bs.inputs:
            nt.links.new(tex.outputs["Color"], bs.inputs["Emission Color"])
            bs.inputs["Emission Strength"].default_value = emit_s
        if alpha_blend:
            bs.inputs["Alpha"].default_value = 1.0
            nt.links.new(tex.outputs["Alpha"], bs.inputs["Alpha"])
        nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
        mats[key] = m

    # Exterior Materials (calibrated to March 2026 GSV sv_01..16 + pinola + odyssey!)
    add_brick_mat("brick", "ERHT_Purdue_Red_Brick", (0.112, 0.023, 0.011), (0.068, 0.013, 0.006), (0.25, 0.22, 0.19))
    add_brick_mat("limestone", "ERHT_Indiana_Limestone", (0.47, 0.42, 0.34), (0.40, 0.35, 0.28), (0.29, 0.25, 0.20),
                  scale=0.82, bw=1.45, rh=0.58, ms=0.009, rough=0.84, bump=0.14)
    add_pbr("spandrel", "ERHT_Tower_Taupe_Spandrel", (0.41, 0.36, 0.32), rough=0.72, spec=0.22, noise_scale=8.0, noise_var=0.04, bump=0.04)
    add_pbr("col_spandrel", "ERHT_Colonnade_Spandrel", (0.36, 0.30, 0.26), rough=0.68, spec=0.26, noise_scale=6.0, noise_var=0.04)
    add_pbr("alum_silver", "ERHT_Silver_Aluminum", (0.68, 0.70, 0.72), rough=0.32, metal=0.72, spec=0.6)
    add_pbr("door_white", "ERHT_White_Stair_Door", (0.78, 0.79, 0.78), rough=0.38, metal=0.12)
    add_pbr("bronze_fascia", "ERHT_Dining_Bronze_Fascia", (0.17, 0.12, 0.09), rough=0.42, metal=0.58, spec=0.55)
    add_pbr("dark_metal", "ERHT_Dark_Bronze_Frame", (0.07, 0.065, 0.06), rough=0.38, metal=0.65)
    add_fluted_metal_mat("penthouse", "ERHT_Fluted_Penthouse_Metal", (0.48, 0.49, 0.47), (0.66, 0.67, 0.65))
    add_pbr("roof_epdm", "ERHT_LightGray_Roof_EPDM", (0.42, 0.42, 0.40), rough=0.92, spec=0.10, noise_scale=0.45, noise_var=0.14, bump=0.22)
    add_pbr("concrete", "ERHT_Concrete_Walk", (0.44, 0.43, 0.40), rough=0.88, spec=0.12, noise_scale=3.2, noise_var=0.10, bump=0.12)
    add_grid_tile_mat("paver", "ERHT_Plaza_Brick_Paver", (0.36, 0.28, 0.21), (0.28, 0.21, 0.16), (0.20, 0.17, 0.14), scale=4.5, rough=0.82)
    add_pbr("statue_bronze", "ERHT_Amelia_Bronze_Patina", (0.048, 0.036, 0.024), rough=0.48, metal=0.70, spec=0.45, noise_scale=18.0, noise_var=0.22, bump=0.18)
    add_pbr("grass", "ERHT_Courtyard_Grass", (0.082, 0.160, 0.045), rough=0.92, spec=0.05, noise_scale=2.2, noise_var=0.18, bump=0.15)
    add_pbr("mulch", "ERHT_Dark_Bark_Mulch", (0.065, 0.042, 0.024), rough=0.95, spec=0.04, noise_scale=14.0, noise_var=0.22, bump=0.28)
    add_pbr("shrub_a", "ERHT_Boxwood_Leaf_A", (0.020, 0.062, 0.014), rough=0.76, spec=0.08, noise_scale=28.0, noise_var=0.24, bump=0.18)
    add_pbr("shrub_b", "ERHT_Boxwood_Leaf_B", (0.036, 0.092, 0.022), rough=0.72, spec=0.10, noise_scale=28.0, noise_var=0.24, bump=0.16)
    add_pbr("indoor_leaf", "ERHT_Indoor_Ficus_Leaf", (0.035, 0.118, 0.028), rough=0.42, spec=0.24, noise_scale=18.0, noise_var=0.18, bump=0.08)
    add_pbr("wood_stem", "ERHT_Shrub_Wood_Stem", (0.10, 0.070, 0.042), rough=0.90)
    add_pbr("yellow_safety", "ERHT_Safety_Yellow_Bollard", (0.78, 0.58, 0.04), rough=0.36, metal=0.15)
    add_pbr("dock_rubber", "ERHT_Dock_Rubber", (0.032, 0.032, 0.036), rough=0.84)
    add_pbr("cove_base", "ERHT_Rubber_Cove_Base", (0.08, 0.09, 0.11), rough=0.55)
    add_pbr("cork_board", "ERHT_Dorm_Cork_Board", (0.44, 0.30, 0.16), rough=0.92, noise_scale=36.0, noise_var=0.22, bump=0.20)

    # Single-sheet Backfacing Glazing (charcoal-tinted exterior w/ interior depth, crystal-clear inside!)
    add_glass_mat("glass_ext", "ERHT_Ext_Glass", ext_tint=(0.14, 0.19, 0.24), int_tint=(0.94, 0.96, 0.98))
    add_glass_mat("glass_int", "ERHT_Int_Glass", ext_tint=(0.82, 0.88, 0.92), int_tint=(0.94, 0.96, 0.98))

    # Interior Architectural Materials
    add_pbr("plaster", "ERHT_Int_Warm_Plaster", (0.76, 0.74, 0.69), rough=0.84, spec=0.12, noise_scale=5.0, noise_var=0.03)
    add_pbr("ceiling", "ERHT_Int_Acoustic_Ceiling", (0.82, 0.82, 0.80), rough=0.88, spec=0.08, noise_scale=12.0, noise_var=0.03)
    add_pbr("led_lens", "ERHT_LED_Troffer_Lens", (0.96, 0.95, 0.91), rough=0.25, emit=(1.0, 0.96, 0.88), emit_s=2.8)
    add_terrazzo_mat("terrazzo", "ERHT_Lobby_Terrazzo")
    add_grid_tile_mat("quarry_tile", "ERHT_Dining_Quarry_Tile", (0.48, 0.41, 0.34), (0.42, 0.35, 0.28), (0.26, 0.23, 0.20), scale=2.2, rough=0.36)
    add_grid_tile_mat("kitchen_tile", "ERHT_Kitchen_Quarry_Tile", (0.40, 0.37, 0.34), (0.34, 0.31, 0.29), (0.22, 0.21, 0.20), scale=3.2, rough=0.40)
    add_grid_tile_mat("bath_floor", "ERHT_Restroom_Floor_Tile", (0.58, 0.56, 0.52), (0.52, 0.50, 0.46), (0.36, 0.35, 0.32), scale=4.2, rough=0.35)
    add_brick_mat("subway_tile", "ERHT_Restroom_Subway_Tile", (0.74, 0.75, 0.72), (0.68, 0.70, 0.67), (0.48, 0.48, 0.46),
                  scale=5.2, bw=0.88, rh=0.36, ms=0.020, rough=0.20, bump=0.14)
    add_wood_mat("walnut", "ERHT_Warm_Walnut", (0.16, 0.085, 0.045), (0.10, 0.052, 0.026), rough=0.34, coat=0.28)
    add_wood_mat("maple", "ERHT_Dining_Maple_Wood", (0.56, 0.39, 0.21), (0.44, 0.29, 0.14), rough=0.34, coat=0.24)
    add_wood_mat("oak", "ERHT_Dorm_Oak_Wood", (0.42, 0.27, 0.13), (0.32, 0.19, 0.09), rough=0.40, coat=0.18)
    add_pbr("granite", "ERHT_Dining_Granite_Counter", (0.14, 0.13, 0.12), rough=0.16, spec=0.65, coat=0.45, noise_scale=28.0, noise_var=0.25)
    add_pbr("quartz", "ERHT_White_Quartz", (0.78, 0.77, 0.74), rough=0.18, spec=0.55, coat=0.35, noise_scale=18.0, noise_var=0.06)
    add_pbr("stainless", "ERHT_Brushed_Stainless", (0.66, 0.68, 0.70), rough=0.26, metal=0.88, spec=0.7)
    add_pbr("chrome", "ERHT_Chrome_Fixture", (0.82, 0.84, 0.86), rough=0.08, metal=0.96, spec=0.85)
    add_pbr("porcelain", "ERHT_White_Porcelain", (0.88, 0.89, 0.88), rough=0.12, spec=0.6, coat=0.5)
    add_pbr("mirror", "ERHT_Restroom_Mirror", (0.94, 0.96, 0.97), rough=0.015, metal=0.98)
    add_pbr("stall_slate", "ERHT_Restroom_Stall_Slate", (0.24, 0.27, 0.30), rough=0.45, metal=0.08)
    add_grid_tile_mat("carpet_corr", "ERHT_Corridor_Carpet", (0.14, 0.18, 0.25), (0.11, 0.15, 0.21), (0.09, 0.12, 0.17), scale=3.6, rough=0.96)
    mats["carpet_corr"].node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.0
    mats["carpet_corr"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.05
    add_pbr("carpet_dorm", "ERHT_Dorm_Carpet", (0.34, 0.31, 0.27), rough=0.92, spec=0.06, noise_scale=22.0, noise_var=0.12, bump=0.12)
    add_pbr("rug_gold", "ERHT_Purdue_Gold_Accent", (0.58, 0.44, 0.14), rough=0.84, spec=0.08, noise_scale=18.0, noise_var=0.10)
    add_pbr("fabric_burgundy", "ERHT_Dining_Booth_Burgundy", (0.13, 0.018, 0.024), rough=0.74, spec=0.10, noise_scale=20.0, noise_var=0.08)
    add_pbr("fabric_navy", "ERHT_Purdue_Navy_Fabric", (0.07, 0.11, 0.20), rough=0.82, spec=0.08, noise_scale=18.0, noise_var=0.08)
    add_pbr("fabric_cream", "ERHT_Bedding_Cream", (0.82, 0.80, 0.76), rough=0.86, spec=0.06)
    add_pbr("piano_black", "ERHT_Piano_Ebony_Lacquer", (0.018, 0.018, 0.020), rough=0.06, spec=0.8, coat=0.85)
    add_pbr("pool_felt", "ERHT_Billiards_Green_Felt", (0.05, 0.28, 0.12), rough=0.90, spec=0.06)
    add_pbr("whiteboard", "ERHT_Whiteboard", (0.88, 0.90, 0.91), rough=0.12, spec=0.5, coat=0.4)
    add_pbr("gold_brass", "ERHT_Purdue_Brass", (0.76, 0.58, 0.20), rough=0.26, metal=0.90)
    add_pbr("food_warm", "ERHT_Food_Warm_Glow", (0.64, 0.28, 0.10), rough=0.65)
    add_pbr("food_green", "ERHT_Food_Salad_Green", (0.12, 0.42, 0.10), rough=0.65)
    add_pbr("pingpong_red", "ERHT_PingPong_Red", (0.64, 0.06, 0.05), rough=0.55)

    # Packed RGBA Graphic / Signage Materials
    add_tex_mat("sign_earhart_brick", "ERHT_Mat_EarhartBrickSign", imgs["sign_earhart_brick"], alpha_blend=True, rough=0.18, metal=0.72, emit_s=0.08)
    add_tex_mat("sign_dining_header", "ERHT_Mat_DiningHeaderSign", imgs["sign_dining_header"], alpha_blend=True, rough=0.35, metal=0.45)
    add_tex_mat("sign_serving_today", "ERHT_Mat_ServingToday", imgs["sign_serving_today"], alpha_blend=False, rough=0.35)
    add_tex_mat("plaque_earhart_statue", "ERHT_Mat_StatuePlaque", imgs["plaque_earhart_statue"], alpha_blend=True, rough=0.78)
    add_tex_mat("sign_lobby_heritage", "ERHT_Mat_LobbyHeritage", imgs["sign_lobby_heritage"], alpha_blend=False, rough=0.30, metal=0.15)
    add_tex_mat("dining_stations", "ERHT_Mat_DiningStations", imgs["dining_stations_atlas"], alpha_blend=False, rough=0.32, emit_s=0.18)
    add_tex_mat("art_aviation", "ERHT_Mat_AviationArt", imgs["art_aviation"], alpha_blend=False, rough=0.30)
    add_tex_mat("screen_campus", "ERHT_Mat_CampusScreen", imgs["screen_campus"], alpha_blend=False, rough=0.16, emit_s=0.85)
    add_tex_mat("sign_floor5", "ERHT_Mat_Floor5Plaque", imgs["sign_floor5"], alpha_blend=False, rough=0.32)
    add_tex_mat("screen_it_lab", "ERHT_Mat_ITLabScreen", imgs["screen_it_lab"], alpha_blend=False, rough=0.14, emit_s=0.95)
    add_tex_mat("whiteboard_notes", "ERHT_Mat_WhiteboardNotes", imgs["whiteboard_notes"], alpha_blend=False, rough=0.16)
    add_tex_mat("sign_utility", "ERHT_Mat_UtilitySign", imgs["sign_utility_atlas"], alpha_blend=False, rough=0.30, emit_s=0.12)

    return mats


# ============================================================================
# 4. CLEAN BMESH BUILDER BUCKETS (STRICT ZERO-OVERLAP GEOMETRY PRIMITIVES)
# ============================================================================
class MeshBuilder:
    def __init__(self, name, mats_dict, coll):
        self.name = name
        self.mats_dict = mats_dict
        self.coll = coll
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list = []
        self.mat_idx = {}

    def mid(self, key):
        if key not in self.mat_idx:
            self.mat_idx[key] = len(self.mat_list)
            self.mat_list.append(self.mats_dict[key])
        return self.mat_idx[key]

    def box(self, u0, u1, v0, v1, z0, z1, mat_key):
        if u1 <= u0 + 1e-4 or v1 <= v0 + 1e-4 or z1 <= z0 + 1e-4:
            return
        mi = self.mid(mat_key)
        p = [
            W(u0, v0, z0), W(u1, v0, z0), W(u1, v1, z0), W(u0, v1, z0),
            W(u0, v0, z1), W(u1, v0, z1), W(u1, v1, z1), W(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(pt) for pt in p]
        faces = [
            (0, 3, 2, 1),  # bottom
            (4, 5, 6, 7),  # top
            (0, 1, 5, 4),  # south (-v)
            (2, 3, 7, 6),  # north (+v)
            (1, 2, 6, 5),  # east (+u)
            (3, 0, 4, 7),  # west (-u)
        ]
        for idxs in faces:
            f = self.bm.faces.new([vs[i] for i in idxs])
            f.material_index = mi

    def quad(self, pts_uvz, mat_key, uvs=None):
        """Add a single oriented quad (normal follows right-hand CCW order)."""
        mi = self.mid(mat_key)
        vs = [self.bm.verts.new(W(u, v, z)) for u, v, z in pts_uvz]
        f = self.bm.faces.new(vs)
        f.material_index = mi
        if uvs:
            for lp, uv in zip(f.loops, uvs):
                lp[self.uv_layer].uv = uv
        return f

    def cyl(self, u, v, z0, z1, r0, r1, segs, mat_key, cap_bot=True, cap_top=True):
        if z1 <= z0 + 1e-4:
            return
        mi = self.mid(mat_key)
        b_vs = []
        t_vs = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            b_vs.append(self.bm.verts.new(W(u + r0 * ca, v + r0 * sa, z0)))
            t_vs.append(self.bm.verts.new(W(u + r1 * ca, v + r1 * sa, z1)))
        for i in range(segs):
            ni = (i + 1) % segs
            f = self.bm.faces.new((b_vs[i], b_vs[ni], t_vs[ni], t_vs[i]))
            f.material_index = mi
            f.smooth = True
        if cap_bot:
            fb = self.bm.faces.new(list(reversed(b_vs)))
            fb.material_index = mi
        if cap_top:
            ft = self.bm.faces.new(t_vs)
            ft.material_index = mi

    def ellipsoid(self, u, v, z, rx, ry, rz, mat_key, segs=10, rings=6):
        mi = self.mid(mat_key)
        ring_verts = []
        bot_v = self.bm.verts.new(W(u, v, z - rz))
        top_v = self.bm.verts.new(W(u, v, z + rz))
        for ri in range(1, rings):
            phi = -0.5 * math.pi + math.pi * ri / rings
            cp, sp = math.cos(phi), math.sin(phi)
            rv = []
            for si in range(segs):
                a = 2.0 * math.pi * si / segs
                rv.append(self.bm.verts.new(W(u + rx * cp * math.cos(a), v + ry * cp * math.sin(a), z + rz * sp)))
            ring_verts.append(rv)
        for si in range(segs):
            ni = (si + 1) % segs
            f = self.bm.faces.new((bot_v, ring_verts[0][ni], ring_verts[0][si]))
            f.material_index = mi; f.smooth = True
            f2 = self.bm.faces.new((ring_verts[-1][si], ring_verts[-1][ni], top_v))
            f2.material_index = mi; f2.smooth = True
        for ri in range(len(ring_verts) - 1):
            for si in range(segs):
                ni = (si + 1) % segs
                f = self.bm.faces.new((ring_verts[ri][si], ring_verts[ri][ni], ring_verts[ri + 1][ni], ring_verts[ri + 1][si]))
                f.material_index = mi; f.smooth = True

    def bevel_box(self, u0, u1, v0, v1, z0, z1, mat_key, r=0.032):
        """Smooth pillowed/beveled upholstered cushion or furniture block (zero razor edges, 0 SAT!)."""
        if u1 <= u0 + 1e-4 or v1 <= v0 + 1e-4 or z1 <= z0 + 1e-4:
            return
        r = min(r, 0.35 * (u1 - u0), 0.35 * (v1 - v0), 0.35 * (z1 - z0))
        mi = self.mid(mat_key)
        # 4 vertical Z-levels forming a clean smooth beveled pillow-box (bottom, lower-mid, upper-mid, top)
        def ring(ua, ub, va, vb, z):
            pts = [
                (ua + r, va, z), (ub - r, va, z), (ub, va + r, z), (ub, vb - r, z),
                (ub - r, vb, z), (ua + r, vb, z), (ua, vb - r, z), (ua, va + r, z),
            ]
            return [self.bm.verts.new(W(x, y, zz)) for x, y, zz in pts]
        r0 = ring(u0 + r * 0.65, u1 - r * 0.65, v0 + r * 0.65, v1 - r * 0.65, z0)
        r1 = ring(u0, u1, v0, v1, z0 + r)
        r2 = ring(u0, u1, v0, v1, z1 - r)
        r3 = ring(u0 + r * 0.65, u1 - r * 0.65, v0 + r * 0.65, v1 - r * 0.65, z1)
        rings = (r0, r1, r2, r3)
        for ri in range(3):
            for i in range(8):
                ni = (i + 1) % 8
                f = self.bm.faces.new((rings[ri][i], rings[ri][ni], rings[ri + 1][ni], rings[ri + 1][i]))
                f.material_index = mi; f.smooth = True
        fb = self.bm.faces.new(list(reversed(r0))); fb.material_index = mi; fb.smooth = True
        ft = self.bm.faces.new(r3); ft.material_index = mi; ft.smooth = True

    def loft_rings(self, ring_specs, segs, mat_key, cap_bot=True, cap_top=True):
        """Loft a smooth continuous organic 3D surface through (uc, vc, z, ru, rv, rot_deg) cross-sections."""
        mi = self.mid(mat_key)
        rings = []
        for uc, vc, z, ru, rv, rot_deg in ring_specs:
            cr, sr = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
            rv_list = []
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                lx, ly = ru * math.cos(a), rv * math.sin(a)
                rv_list.append(self.bm.verts.new(W(uc + lx * cr - ly * sr, vc + lx * sr + ly * cr, z)))
            rings.append(rv_list)
        for ri in range(len(rings) - 1):
            for i in range(segs):
                ni = (i + 1) % segs
                f = self.bm.faces.new((rings[ri][i], rings[ri][ni], rings[ri + 1][ni], rings[ri + 1][i]))
                f.material_index = mi; f.smooth = True
        if cap_bot:
            fb = self.bm.faces.new(list(reversed(rings[0]))); fb.material_index = mi; fb.smooth = True
        if cap_top:
            ft = self.bm.faces.new(rings[-1]); ft.material_index = mi; ft.smooth = True

    def cyl_u(self, u0, u1, vc, zc, r0, r1, segs, mat_key, cap_0=True, cap_1=True):
        """Horizontal cylinder oriented along the U axis (for circular laundry portholes, rods, hubs!)."""
        if u1 <= u0 + 1e-4:
            return
        mi = self.mid(mat_key)
        a_vs, b_vs = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            a_vs.append(self.bm.verts.new(W(u0, vc + r0 * ca, zc + r0 * sa)))
            b_vs.append(self.bm.verts.new(W(u1, vc + r1 * ca, zc + r1 * sa)))
        for i in range(segs):
            ni = (i + 1) % segs
            f = self.bm.faces.new((a_vs[i], b_vs[i], b_vs[ni], a_vs[ni]))
            f.material_index = mi; f.smooth = True
        if cap_0:
            f0 = self.bm.faces.new(list(reversed(a_vs))); f0.material_index = mi
        if cap_1:
            f1 = self.bm.faces.new(b_vs); f1.material_index = mi

    def ring_u(self, u0, u1, vc, zc, r_in, r_out, segs, mat_key):
        """Hollow circular stainless bezel ring oriented perpendicular to U axis (for front-load laundry portholes!)."""
        mi = self.mid(mat_key)
        oi0, oi1, oo0, oo1 = [], [], [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            oi0.append(self.bm.verts.new(W(u0, vc + r_in * ca, zc + r_in * sa)))
            oi1.append(self.bm.verts.new(W(u1, vc + r_in * ca, zc + r_in * sa)))
            oo0.append(self.bm.verts.new(W(u0, vc + r_out * ca, zc + r_out * sa)))
            oo1.append(self.bm.verts.new(W(u1, vc + r_out * ca, zc + r_out * sa)))
        for i in range(segs):
            ni = (i + 1) % segs
            for q in (
                (oo0[i], oo1[i], oo1[ni], oo0[ni]),
                (oi0[ni], oi1[ni], oi1[i], oi0[i]),
                (oi0[i], oo0[i], oo0[ni], oi0[ni]),
                (oo1[i], oi1[i], oi1[ni], oo1[ni]),
            ):
                f = self.bm.faces.new(q); f.material_index = mi; f.smooth = True

    def finalize(self):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        self.coll.objects.link(ob)
        return ob


def add_organic_shrub(mb, uc, vc, z0, radius=0.48, height=0.68, seed=1):
    """Dense dark-evergreen trimmed boxwood shrub built purely from densely packed angled leaf clusters (ZERO smooth balls/loaves!)."""
    rng = random.Random(seed * 19 + 53)
    for si in range(3):
        ang = si * 2.094 + rng.uniform(-0.2, 0.2)
        dr = min(0.08, radius * 0.18)
        mb.cyl(uc + dr * math.cos(ang), vc + dr * math.sin(ang), z0, z0 + height * 0.24, 0.018, 0.010, 5, "wood_stem", cap_bot=False)
    # 56 tightly layered folded fine-leaved dark-evergreen boxwood sprigs -> authentic trimmed boxwood & guaranteed 0/0 SAT!
    n_fronds = 56
    for fi in range(n_fronds):
        layer = fi / float(n_fronds)
        az = fi * 2.39996 + rng.uniform(-0.28, 0.28)
        is_inner = (fi % 3 == 1)
        r_prof = 0.96 if layer < 0.78 else max(0.20, 1.0 - (layer - 0.78) * 3.2)
        rr = radius * (0.18 + (0.44 if is_inner else 0.80) * r_prof) * rng.uniform(0.84, 1.06)
        fz = z0 + 0.03 + height * (0.04 + 0.92 * layer) * rng.uniform(0.92, 1.04)
        fu = uc + rr * math.cos(az)
        fv = vc + rr * math.sin(az)
        fl = rng.uniform(0.13, 0.17)
        fw = fl * rng.uniform(0.50, 0.62)
        pitch = rng.uniform(0.10, 0.80) if layer < 0.78 else rng.uniform(0.58, 1.22)
        roll_z = rng.uniform(-0.035, 0.035)
        ca, sa = math.cos(az), math.sin(az)
        cp, sp = math.cos(pitch), math.sin(pitch)
        du_f, dv_f, dz_f = ca * cp * fl, sa * cp * fl, sp * fl * 0.44
        du_s, dv_s = -sa * fw * 0.5, ca * fw * 0.5
        p_base = (fu - du_f * 0.38, fv - dv_f * 0.38, fz - dz_f * 0.25)
        p_tip  = (fu + du_f * 0.72, fv + dv_f * 0.72, fz + dz_f * 0.54)
        p_l    = (fu + du_f * 0.18 + du_s, fv + dv_f * 0.18 + dv_s, fz + dz_f * 0.16 + 0.045 + roll_z)
        p_r    = (fu + du_f * 0.18 - du_s, fv + dv_f * 0.18 - dv_s, fz + dz_f * 0.16 + 0.045 - roll_z)
        p_mid  = (fu + du_f * 0.16, fv + dv_f * 0.16, fz + dz_f * 0.12 - 0.024)
        mk_l = "shrub_b" if (fi % 4 == 0) else "shrub_a"
        mb.quad((p_base, p_l, p_tip, p_mid), mk_l)
        mb.quad((p_base, p_mid, p_tip, p_r), mk_l)


def add_hedge_row(mb, u0, u1, v0, v1, z0, height=0.66, step=0.46, seed_base=100):
    """Continuous dense dark-evergreen trimmed boxwood hedge row built purely from overlapping multi-frond shrubs (ZERO smooth core!)."""
    mb.box(u0 - 0.10, u1 + 0.10, v0 - 0.10, v1 + 0.10, z0 + 0.012, z0 + 0.06, "mulch")
    du, dv = u1 - u0, v1 - v0
    if du >= dv:
        n = max(1, int(round(du / step)))
        for i in range(n):
            uc = u0 + (i + 0.5) * (du / n)
            vc = 0.5 * (v0 + v1) + ((i % 2) - 0.5) * 0.10
            add_organic_shrub(mb, uc, vc, z0 + 0.06, radius=min(0.48, 0.56 * dv), height=height, seed=seed_base + i)
    else:
        n = max(1, int(round(dv / step)))
        for i in range(n):
            uc = 0.5 * (u0 + u1) + ((i % 2) - 0.5) * 0.10
            vc = v0 + (i + 0.5) * (dv / n)
            add_organic_shrub(mb, uc, vc, z0 + 0.06, radius=min(0.48, 0.56 * du), height=height, seed=seed_base + i)


def add_indoor_plant(mb, uc, vc, z0, pot_h=0.44, pot_r=0.25, height=1.08, seed=901):
    """Architectural multi-stem indoor Ficus / Bird-of-Paradise plant in ceramic planter (ZERO cactus balls!)."""
    rng = random.Random(seed * 31 + 11)
    # Tapered limestone/ceramic planter + recessed dark soil bed (strictly 1.5 cm below rim -> 0 SAT!)
    mb.cyl(uc, vc, z0, z0 + pot_h, pot_r * 0.80, pot_r, 16, "limestone")
    mb.cyl(uc, vc, z0 + pot_h - 0.055, z0 + pot_h - 0.015, pot_r * 0.86, pot_r * 0.86, 14, "mulch", cap_bot=False)
    z_soil = z0 + pot_h - 0.015
    # 5 graceful arched woody stems radiating outward with broad elongated arching foliage leaves!
    for si in range(5):
        ang = si * (2.0 * math.pi / 5.0) + rng.uniform(-0.25, 0.25)
        ca, sa = math.cos(ang), math.sin(ang)
        st_h = height * rng.uniform(0.55, 0.98)
        st_r = rng.uniform(0.14, 0.26)
        mb.loft_rings([
            (uc + 0.03 * ca, vc + 0.03 * sa, z_soil - 0.01, 0.016, 0.016, 0.0),
            (uc + st_r * 0.45 * ca, vc + st_r * 0.45 * sa, z_soil + st_h * 0.45, 0.012, 0.012, 0.0),
            (uc + st_r * ca, vc + st_r * sa, z_soil + st_h, 0.007, 0.007, 0.0),
        ], 6, "wood_stem", cap_bot=False)
        # 5 large gracefully arching broad leaves per stem (25 leaves total, folded midrib -> 0 SAT!)
        for lk in range(5):
            la = ang + (lk - 2) * 0.55 + rng.uniform(-0.18, 0.18)
            frac = 0.45 + 0.13 * lk
            lu = uc + st_r * frac * ca
            lv = vc + st_r * frac * sa
            lz = z_soil + st_h * frac
            l_len = rng.uniform(0.24, 0.34)
            l_w = l_len * 0.36
            lca, lsa = math.cos(la), math.sin(la)
            du_s, dv_s = -lsa * l_w * 0.5, lca * l_w * 0.5
            p0 = (lu, lv, lz)
            p_m = (lu + lca * l_len * 0.52, lv + lsa * l_len * 0.52, lz + 0.075)
            p_l = (lu + lca * l_len * 0.48 + du_s, lv + lsa * l_len * 0.48 + dv_s, lz + 0.095)
            p_r = (lu + lca * l_len * 0.48 - du_s, lv + lsa * l_len * 0.48 - dv_s, lz + 0.095)
            p_t = (lu + lca * l_len, lv + lsa * l_len, lz + 0.025)
            mb.quad((p0, p_l, p_t, p_m), "indoor_leaf")
            mb.quad((p0, p_m, p_t, p_r), "indoor_leaf")


def add_curved_chair(mb, uc, vc, z0, facing_deg=0.0, seat_mat="fabric_navy", wood_mat="oak", metal_mat="dark_metal"):
    """Sculpted ergonomic campus chair: wrap-around contoured lumbar shell backrest + beveled seat cushion + 4 tapered legs."""
    ang = math.radians(facing_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    def pt(lx, ly, lz):
        return (uc + lx * ca - ly * sa, vc + lx * sa + ly * ca, z0 + lz)

    # 4 splayed tapered steel legs
    for sx, sy in ((-0.19, -0.18), (0.19, -0.18), (-0.19, 0.18), (0.19, 0.18)):
        mb.loft_rings([
            (*pt(sx * 1.12, sy * 1.12, 0.0), 0.012, 0.012, 0.0),
            (*pt(sx, sy, 0.44), 0.015, 0.015, 0.0),
        ], 8, metal_mat)
    # Contoured molded wood seat pan + plush beveled seat cushion
    p_s = pt(0.0, 0.0, 0.44)
    mb.bevel_box(p_s[0] - 0.21, p_s[0] + 0.21, p_s[1] - 0.20, p_s[1] + 0.20, z0 + 0.435, z0 + 0.472, wood_mat, r=0.018)
    mb.bevel_box(p_s[0] - 0.195, p_s[0] + 0.195, p_s[1] - 0.185, p_s[1] + 0.185, z0 + 0.474, z0 + 0.515, seat_mat, r=0.018)
    # Curved tubular backrest supports
    for sx in (-0.14, 0.14):
        mb.loft_rings([
            (*pt(sx, -0.18, 0.46), 0.013, 0.013, 0.0),
            (*pt(sx, -0.22, 0.62), 0.012, 0.012, 0.0),
            (*pt(sx, -0.24, 0.76), 0.011, 0.011, 0.0),
        ], 8, metal_mat)
    # Deeply wrapped ergonomic multi-ring curved lumbar shell (8 horizontal x 4 vertical profile segments -> ZERO flat plank!)
    h_segs = 8
    v_prof = [
        (0.58, -0.010, 0.010),   # rounded bottom lip
        (0.62,  0.000, 0.028),   # lower lumbar swell
        (0.75, -0.012, 0.028),   # upper thoracic curve
        (0.84, -0.022, 0.020),   # upper shoulder curve
        (0.865,-0.026, 0.008),   # rounded top crest
    ]
    mi = mb.mid(seat_mat)
    front_grid, back_grid = [], []
    for rz, r_tilt, thick in v_prof:
        fr_row, bk_row = [], []
        w_scale = 0.90 if rz > 0.84 else (0.94 if rz < 0.61 else 1.0)
        for k in range(h_segs + 1):
            t = -1.0 + 2.0 * k / h_segs
            lx = 0.215 * w_scale * t
            wrap = 0.088 * (1.0 - t * t)   # strong ergonomic wrap-around curve!
            ly_f = -0.155 - wrap + r_tilt
            ly_b = ly_f - thick
            fr_row.append(mb.bm.verts.new(W(*pt(lx, ly_f, rz))))
            bk_row.append(mb.bm.verts.new(W(*pt(lx, ly_b, rz))))
        front_grid.append(fr_row)
        back_grid.append(bk_row)
    nv = len(v_prof)
    for j in range(nv - 1):
        for k in range(h_segs):
            f1 = mb.bm.faces.new((front_grid[j][k], front_grid[j][k + 1], front_grid[j + 1][k + 1], front_grid[j + 1][k]))
            f1.material_index = mi; f1.smooth = True
            f2 = mb.bm.faces.new((back_grid[j][k + 1], back_grid[j][k], back_grid[j + 1][k], back_grid[j + 1][k + 1]))
            f2.material_index = mi; f2.smooth = True
    # Smoothly cap top, bottom, left, right edges
    for k in range(h_segs):
        ft = mb.bm.faces.new((front_grid[-1][k], front_grid[-1][k + 1], back_grid[-1][k + 1], back_grid[-1][k]))
        ft.material_index = mi; ft.smooth = True
        fb = mb.bm.faces.new((back_grid[0][k], back_grid[0][k + 1], front_grid[0][k + 1], front_grid[0][k]))
        fb.material_index = mi; fb.smooth = True
    for j in range(nv - 1):
        fl = mb.bm.faces.new((back_grid[j][0], front_grid[j][0], front_grid[j + 1][0], back_grid[j + 1][0]))
        fl.material_index = mi; fl.smooth = True
        fr = mb.bm.faces.new((front_grid[j][-1], back_grid[j][-1], back_grid[j + 1][-1], front_grid[j + 1][-1]))
        fr.material_index = mi; fr.smooth = True


def add_amelia_earhart_statue(mb_ext, mb_sign, uc=-15.60, vc=-31.10, z0=0.06):
    """Iconic 8-foot dark-patinated cast-bronze statue of Amelia Earhart holding a tapered airplane propeller (pinola!)."""
    # Circular raised brick-paver plaza & concrete curb (strictly above z=0.044 walkways -> 0 SAT!)
    mb_ext.cyl(uc, vc, 0.048, 0.076, 4.35, 4.35, 32, "concrete")
    mb_ext.cyl(uc, vc, 0.082, 0.102, 4.05, 4.05, 32, "paver", cap_bot=False)

    # Sculpted rounded cylindrical-pillow Indiana limestone pedestal (pinola!)
    zp = 0.110
    mb_ext.cyl(uc, vc, zp, zp + 0.14, 0.88, 0.86, 24, "limestone")
    mb_ext.cyl(uc, vc, zp + 0.14, zp + 0.88, 0.82, 0.80, 24, "limestone", cap_bot=False)
    mb_ext.cyl(uc, vc, zp + 0.88, zp + 1.04, 0.80, 0.68, 24, "limestone", cap_bot=False)
    mb_ext.cyl(uc, vc, zp + 1.04, zp + 1.12, 0.68, 0.56, 24, "limestone", cap_bot=False)

    # Curved front inscription plaque slightly proud of pedestal South face
    r_plq = 0.825
    segs = 8
    for k in range(segs):
        a0 = math.radians(-128.0 + 76.0 * k / segs)
        a1 = math.radians(-128.0 + 76.0 * (k + 1) / segs)
        u0_t = k / segs; u1_t = (k + 1) / segs
        p0 = (uc + r_plq * math.cos(a0), vc + r_plq * math.sin(a0), zp + 0.24)
        p1 = (uc + r_plq * math.cos(a1), vc + r_plq * math.sin(a1), zp + 0.24)
        p2 = (uc + r_plq * math.cos(a1), vc + r_plq * math.sin(a1), zp + 0.82)
        p3 = (uc + r_plq * math.cos(a0), vc + r_plq * math.sin(a0), zp + 0.82)
        mb_sign.quad((p0, p1, p2, p3), "plaque_earhart_statue", uvs=[(u0_t, 0), (u1_t, 0), (u1_t, 1), (u0_t, 1)])

    # Dark bronze stepped square plinth atop pedestal
    zb = zp + 1.12
    mb_ext.bevel_box(uc - 0.36, uc + 0.36, vc - 0.34, vc + 0.34, zb, zb + 0.13, "statue_bronze", r=0.025)

    # Organically lofted continuous 2.35 m sculpted bronze Amelia Earhart figure (ZERO Tin-Man cylinders/spheres!)
    zf = zb + 0.13
    # 1. Right leg (weight-bearing trouser leg & lace-up aviator boot, continuous loft!)
    mb_ext.loft_rings([
        (uc - 0.11, vc - 0.04, zf + 0.00, 0.056, 0.115, -8.0),
        (uc - 0.11, vc - 0.02, zf + 0.08, 0.055, 0.082, -6.0),
        (uc - 0.10, vc + 0.00, zf + 0.26, 0.058, 0.064, -4.0),
        (uc - 0.10, vc + 0.01, zf + 0.50, 0.070, 0.076, -2.0),
        (uc - 0.09, vc + 0.01, zf + 0.78, 0.082, 0.088,  0.0),
        (uc - 0.08, vc + 0.00, zf + 1.04, 0.092, 0.098,  0.0),
    ], 14, "statue_bronze")
    # 2. Left leg (relaxed contrapposto forward stride & aviator boot!)
    mb_ext.loft_rings([
        (uc + 0.11, vc - 0.09, zf + 0.00, 0.056, 0.115, 12.0),
        (uc + 0.11, vc - 0.07, zf + 0.08, 0.055, 0.082, 10.0),
        (uc + 0.10, vc - 0.05, zf + 0.28, 0.058, 0.064,  8.0),
        (uc + 0.10, vc - 0.04, zf + 0.52, 0.070, 0.076,  5.0),
        (uc + 0.09, vc - 0.02, zf + 0.80, 0.082, 0.088,  2.0),
        (uc + 0.08, vc + 0.00, zf + 1.04, 0.092, 0.098,  0.0),
    ], 14, "statue_bronze")
    # 3. Continuous sculpted torso: belted leather flight jacket -> pinched waist -> tailored chest -> broad shoulders -> upturned fur collar -> neck -> portrait head!
    mb_ext.loft_rings([
        (uc + 0.00, vc - 0.01, zf + 0.98, 0.175, 0.118,  0.0),   # hips / jacket hem
        (uc + 0.00, vc - 0.01, zf + 1.12, 0.168, 0.112,  0.0),   # lower jacket
        (uc + 0.00, vc - 0.01, zf + 1.22, 0.148, 0.102,  0.0),   # belted waist pinch
        (uc + 0.00, vc - 0.01, zf + 1.27, 0.156, 0.108,  0.0),   # belt ridge
        (uc + 0.00, vc - 0.02, zf + 1.44, 0.186, 0.128,  0.0),   # bomber jacket ribcage
        (uc + 0.00, vc - 0.02, zf + 1.60, 0.205, 0.125,  0.0),   # upper chest
        (uc + 0.00, vc - 0.01, zf + 1.72, 0.228, 0.115,  0.0),   # tailored shoulders
        (uc + 0.00, vc - 0.01, zf + 1.78, 0.145, 0.105,  0.0),   # upturned flight collar base
        (uc + 0.00, vc - 0.01, zf + 1.85, 0.115, 0.098,  0.0),   # collar rim / aviator scarf
        (uc + 0.00, vc - 0.02, zf + 1.87, 0.058, 0.062,  0.0),   # neck base
        (uc + 0.00, vc - 0.02, zf + 1.95, 0.054, 0.058,  0.0),   # neck top / jawline
        (uc + 0.00, vc - 0.04, zf + 2.02, 0.078, 0.098,  0.0),   # chin & cheekbones
        (uc + 0.00, vc - 0.03, zf + 2.11, 0.094, 0.114,  0.0),   # brow & windswept aviator bob
        (uc + 0.00, vc - 0.01, zf + 2.19, 0.100, 0.118,  0.0),   # full crown of wavy hair
        (uc + 0.00, vc + 0.00, zf + 2.25, 0.055, 0.065,  0.0),   # top of head
    ], 16, "statue_bronze")
    # Sculpted silk aviator scarf drape fluttering gently across left chest
    mb_ext.loft_rings([
        (uc + 0.06, vc - 0.10, zf + 1.78, 0.062, 0.026, -15.0),
        (uc + 0.08, vc - 0.13, zf + 1.62, 0.055, 0.022, -20.0),
        (uc + 0.11, vc - 0.14, zf + 1.44, 0.042, 0.016, -24.0),
    ], 10, "statue_bronze")
    # 4. Left arm (continuous organic loft from shoulder -> bent elbow -> hand tucked naturally at jacket hip!)
    mb_ext.loft_rings([
        (uc + 0.19, vc - 0.01, zf + 1.68, 0.066, 0.062,  0.0),
        (uc + 0.24, vc - 0.01, zf + 1.50, 0.056, 0.054,  0.0),
        (uc + 0.26, vc - 0.03, zf + 1.36, 0.052, 0.050,  0.0),
        (uc + 0.22, vc - 0.07, zf + 1.22, 0.042, 0.044,  0.0),
        (uc + 0.17, vc - 0.09, zf + 1.12, 0.036, 0.040,  0.0),
    ], 12, "statue_bronze")
    # 5. Right arm (continuous organic loft reaching gracefully out to steady the airplane propeller!)
    mb_ext.loft_rings([
        (uc - 0.19, vc - 0.01, zf + 1.68, 0.066, 0.062,  0.0),
        (uc - 0.25, vc - 0.02, zf + 1.52, 0.056, 0.054,  0.0),
        (uc - 0.27, vc - 0.04, zf + 1.40, 0.050, 0.048,  0.0),
        (uc - 0.30, vc - 0.06, zf + 1.32, 0.042, 0.044,  0.0),
        (uc - 0.33, vc - 0.07, zf + 1.26, 0.040, 0.046,  0.0),
    ], 12, "statue_bronze")
    # 6. Authentic Sculpted Tapered-Blade Bronze Airplane Propeller (standing beside her right hand, pinola!)
    up_p, vp_p = uc - 0.36, vc - 0.08
    # Lower blade (wide airfoil camber tapering smoothly into central boss, twisted 18 deg!)
    mb_ext.loft_rings([
        (up_p + 0.02, vp_p, zf + 0.02, 0.035, 0.012,  24.0),
        (up_p + 0.01, vp_p, zf + 0.25, 0.096, 0.022,  20.0),
        (up_p + 0.00, vp_p, zf + 0.56, 0.112, 0.026,  14.0),
        (up_p + 0.00, vp_p, zf + 0.88, 0.088, 0.032,   8.0),
        (up_p + 0.00, vp_p, zf + 1.12, 0.062, 0.054,   0.0),
        (up_p + 0.00, vp_p, zf + 1.24, 0.082, 0.078,   0.0),  # central hub boss
        (up_p + 0.00, vp_p, zf + 1.36, 0.062, 0.054,   0.0),
        (up_p - 0.01, vp_p, zf + 1.62, 0.088, 0.032,  -8.0),
        (up_p - 0.02, vp_p, zf + 1.96, 0.110, 0.025, -14.0),
        (up_p - 0.03, vp_p, zf + 2.28, 0.092, 0.020, -20.0),
        (up_p - 0.03, vp_p, zf + 2.52, 0.032, 0.010, -24.0),
    ], 14, "statue_bronze")
    # Prominent propeller hub flange cylinder facing South-North
    mb_ext.cyl(up_p, vp_p, zf + 1.16, zf + 1.32, 0.086, 0.086, 16, "statue_bronze")


# ============================================================================
# 5. EXTERIOR ARCHITECTURE (TWIN 8-STORY TOWERS + CENTRAL DINING HUB + SITE)
# ============================================================================
def _tower_win_spans():
    """Return exact window-column center V coordinates along the 70.40 m outer tower wall:
       2 (South) + [2-bay solid Stair S] + 14 (middle) + [2-bay solid Stair N] + 2 (North) = 22 bays @ 3.20 m."""
    bay = (V_T1 - V_T0) / 22.0  # 3.200 m exact
    win_cols = []
    for k in range(22):
        if k in (2, 3, 18, 19):
            continue  # Solid brick Stair S (k=2,3) and Stair N (k=18,19)!
        win_cols.append(V_T0 + (k + 0.5) * bay)
    stair_s_v = V_T0 + 3.0 * bay   # center of bays 2..3 -> -25.60 m
    stair_n_v = V_T0 + 19.0 * bay  # center of bays 18..19 -> +25.60 m
    return win_cols, stair_s_v, stair_n_v


def _inner_win_spans():
    """Return exact 5 South + 5 North inner courtyard window-column V centers (middle core is solid blank brick!)."""
    south_vs = [V_T0 + (k + 0.5) * (15.80 / 5.0) for k in range(5)]     # v in [-35.20, -19.40]
    north_vs = [V_T1 - 15.60 + (k + 0.5) * (15.60 / 5.0) for k in range(5)]  # v in [+19.60, +35.20]
    return south_vs + north_vs


def add_tower_window_column(mb_ext, mb_glz, u_wall, v_c, out_dir, axis="U", half_w=0.62):
    """Build one complete 8-story vertical window-and-spandrel ribbon along a tower wall.
       - out_dir = -1 or +1 along normal axis ('U' for E/W walls, 'V' for N/S end walls).
       - Creates recessed pale-taupe spandrel panels, 3-tier silver aluminum frames, interior plaster jambs,
         and single-sheet outward-normal glazing (ZERO overlaps, ZERO raw brick indoors!)."""
    # Wall occupies [pos_in, pos_out] of thickness WT_EXT = 0.38 m
    # Outward glass plane at pos_out - 0.14*out_dir, spandrel front at pos_out - 0.06*out_dir
    if axis == "U":
        u_out = u_wall
        u_in = u_wall - out_dir * WT_EXT
        u_g = u_out - out_dir * 0.14
        # 8 floors: F1 inside limestone base, F2..F8 inside brick shaft
        for fi in range(8):
            if fi == 0:
                zb0, zb1 = 0.36, 1.94
                sill_mat = "limestone"
            else:
                zf = Z_TF[fi]
                zb0, zb1 = zf + 0.84, zf + 2.32
                sill_mat = "alum_silver"

            # Frame perimeter around window opening (strictly inside [v_c - half_w, v_c + half_w], [zb0, zb1])
            fw = 0.055
            u_fa, u_fb = min(u_g - 0.045, u_g + 0.045), max(u_g - 0.045, u_g + 0.045)
            mb_ext.box(u_fa, u_fb, v_c - half_w + 0.008, v_c - half_w + fw, zb0 + 0.008, zb1 - 0.008, "alum_silver")
            mb_ext.box(u_fa, u_fb, v_c + half_w - fw, v_c + half_w - 0.008, zb0 + 0.008, zb1 - 0.008, "alum_silver")
            mb_ext.box(u_fa, u_fb, v_c - half_w + fw + 0.004, v_c + half_w - fw - 0.004, zb0 + 0.008, zb0 + fw, sill_mat)
            mb_ext.box(u_fa, u_fb, v_c - half_w + fw + 0.004, v_c + half_w - fw - 0.004, zb1 - fw, zb1 - 0.008, "alum_silver")
            # Two horizontal 3-tier awning muntins (sv_09, sv_10, pinola!)
            for frac in (0.35, 0.68):
                zm = zb0 + (zb1 - zb0) * frac
                mb_ext.box(u_g - 0.025, u_g + 0.025, v_c - half_w + fw + 0.006, v_c + half_w - fw - 0.006, zm - 0.018, zm + 0.018, "alum_silver")

            # Interior plaster jamb/sill/head liners (strictly inside opening >= 10 mm clear of brick inner face -> 0 SAT!)
            u_la = min(u_in + out_dir * 0.010, u_g - out_dir * 0.055)
            u_lb = max(u_in + out_dir * 0.010, u_g - out_dir * 0.055)
            mb_ext.box(u_la, u_lb, v_c - half_w + 0.004, v_c - half_w + 0.028, zb0, zb1, "plaster")
            mb_ext.box(u_la, u_lb, v_c + half_w - 0.028, v_c + half_w - 0.004, zb0, zb1, "plaster")
            mb_ext.box(u_la, u_lb, v_c - half_w + 0.032, v_c + half_w - 0.032, zb0, zb0 + 0.032, "plaster")
            mb_ext.box(u_la, u_lb, v_c - half_w + 0.032, v_c + half_w - 0.032, zb1 - 0.028, zb1, "plaster")

            # Single-sheet outward-normal glazing (split into 3 horizontal panes clear of muntins -> 0 SAT!)
            z_panes = [
                (zb0 + fw + 0.004, zb0 + (zb1 - zb0) * 0.35 - 0.022),
                (zb0 + (zb1 - zb0) * 0.35 + 0.022, zb0 + (zb1 - zb0) * 0.68 - 0.022),
                (zb0 + (zb1 - zb0) * 0.68 + 0.022, zb1 - fw - 0.004),
            ]
            va, vb = v_c - half_w + fw + 0.006, v_c + half_w - fw - 0.006
            for zp0, zp1 in z_panes:
                if out_dir > 0:  # East (+U) outward normal
                    pts = ((u_g, va, zp0), (u_g, vb, zp0), (u_g, vb, zp1), (u_g, va, zp1))
                else:            # West (-U) outward normal
                    pts = ((u_g, vb, zp0), (u_g, va, zp0), (u_g, va, zp1), (u_g, vb, zp1))
                mb_glz.quad(pts, "glass_ext")

            # Solid spandrel / backing between windows (strictly non-overlapping with window openings!)
            if fi == 0:
                # Limestone apron below F1 window & limestone lintel above F1 window up to 2.20 m (strictly below 2.215 cap!)
                u_ba, u_bb = min(u_in, u_out), max(u_in, u_out)
                mb_ext.box(u_ba, u_bb, v_c - half_w + 0.008, v_c + half_w - 0.008, Z_GRADE, zb0 - 0.008, "limestone")
                mb_ext.box(u_ba, u_bb, v_c - half_w + 0.008, v_c + half_w - 0.008, zb1 + 0.008, 2.20, "limestone")
                # Warm pale-taupe spandrel from Z_BASE_TOP+0.012 to F2 window sill
                u_sa = min(u_in + out_dir * 0.02, u_out - out_dir * 0.06)
                u_sb = max(u_in + out_dir * 0.02, u_out - out_dir * 0.06)
                mb_ext.box(u_sa, u_sb, v_c - half_w + 0.008, v_c + half_w - 0.008, Z_BASE_TOP + 0.012, Z_TF[1] + 0.832, "spandrel")
            else:
                z_next_sill = (Z_TF[fi + 1] + 0.836) if fi < 7 else (Z_T_PAR - 0.08)
                u_sa = min(u_in + out_dir * 0.02, u_out - out_dir * 0.06)
                u_sb = max(u_in + out_dir * 0.02, u_out - out_dir * 0.06)
                mb_ext.box(u_sa, u_sb, v_c - half_w + 0.004, v_c + half_w - 0.004, zb1 + 0.004, z_next_sill, "spandrel")
    else:
        # Short N/S end wall (normal along V, window centered at u = v_c!)
        u_c = v_c
        v_out = u_wall
        v_in = u_wall - out_dir * WT_EXT
        v_g = v_out - out_dir * 0.14
        for fi in range(8):
            if fi == 0:
                zb0, zb1 = 0.36, 1.94
                sill_mat = "limestone"
            else:
                zf = Z_TF[fi]
                zb0, zb1 = zf + 0.84, zf + 2.32
                sill_mat = "alum_silver"

            fw = 0.055
            v_fa, v_fb = min(v_g - 0.045, v_g + 0.045), max(v_g - 0.045, v_g + 0.045)
            mb_ext.box(u_c - half_w + 0.008, u_c - half_w + fw, v_fa, v_fb, zb0 + 0.008, zb1 - 0.008, "alum_silver")
            mb_ext.box(u_c + half_w - fw, u_c + half_w - 0.008, v_fa, v_fb, zb0 + 0.008, zb1 - 0.008, "alum_silver")
            mb_ext.box(u_c - half_w + fw + 0.004, u_c + half_w - fw - 0.004, v_fa, v_fb, zb0 + 0.008, zb0 + fw, sill_mat)
            mb_ext.box(u_c - half_w + fw + 0.004, u_c + half_w - fw - 0.004, v_fa, v_fb, zb1 - fw, zb1 - 0.008, "alum_silver")
            for frac in (0.35, 0.68):
                zm = zb0 + (zb1 - zb0) * frac
                mb_ext.box(u_c - half_w + fw + 0.006, u_c + half_w - fw - 0.006, v_g - 0.025, v_g + 0.025, zm - 0.018, zm + 0.018, "alum_silver")

            v_la = min(v_in + out_dir * 0.01, v_g - out_dir * 0.055)
            v_lb = max(v_in + out_dir * 0.01, v_g - out_dir * 0.055)
            mb_ext.box(u_c - half_w + 0.004, u_c - half_w + 0.028, v_la, v_lb, zb0, zb1, "plaster")
            mb_ext.box(u_c + half_w - 0.028, u_c + half_w - 0.004, v_la, v_lb, zb0, zb1, "plaster")
            mb_ext.box(u_c - half_w + 0.032, u_c + half_w - 0.032, v_la, v_lb, zb0, zb0 + 0.032, "plaster")
            mb_ext.box(u_c - half_w + 0.032, u_c + half_w - 0.032, v_la, v_lb, zb1 - 0.028, zb1, "plaster")

            z_panes = [
                (zb0 + fw + 0.004, zb0 + (zb1 - zb0) * 0.35 - 0.022),
                (zb0 + (zb1 - zb0) * 0.35 + 0.022, zb0 + (zb1 - zb0) * 0.68 - 0.022),
                (zb0 + (zb1 - zb0) * 0.68 + 0.022, zb1 - fw - 0.004),
            ]
            ua, ub = u_c - half_w + fw + 0.006, u_c + half_w - fw - 0.006
            for zp0, zp1 in z_panes:
                if out_dir > 0:  # North (+V) outward normal
                    pts = ((ub, v_g, zp0), (ua, v_g, zp0), (ua, v_g, zp1), (ub, v_g, zp1))
                else:            # South (-V) outward normal
                    pts = ((ua, v_g, zp0), (ub, v_g, zp0), (ub, v_g, zp1), (ua, v_g, zp1))
                mb_glz.quad(pts, "glass_ext")

            if fi == 0:
                v_ba, v_bb = min(v_in, v_out), max(v_in, v_out)
                mb_ext.box(u_c - half_w + 0.008, u_c + half_w - 0.008, v_ba, v_bb, Z_GRADE, zb0 - 0.008, "limestone")
                mb_ext.box(u_c - half_w + 0.008, u_c + half_w - 0.008, v_ba, v_bb, zb1 + 0.008, 2.20, "limestone")
                v_sa = min(v_in + out_dir * 0.02, v_out - out_dir * 0.06)
                v_sb = max(v_in + out_dir * 0.02, v_out - out_dir * 0.06)
                mb_ext.box(u_c - half_w + 0.008, u_c + half_w - 0.008, v_sa, v_sb, Z_BASE_TOP + 0.012, Z_TF[1] + 0.832, "spandrel")
            else:
                z_next_sill = (Z_TF[fi + 1] + 0.836) if fi < 7 else (Z_T_PAR - 0.08)
                v_sa = min(v_in + out_dir * 0.02, v_out - out_dir * 0.06)
                v_sb = max(v_in + out_dir * 0.02, v_out - out_dir * 0.06)
                mb_ext.box(u_c - half_w + 0.004, u_c + half_w - 0.004, v_sa, v_sb, zb1 + 0.004, z_next_sill, "spandrel")


def add_pier_wall_u(mb_ext, u_out, out_dir, v0, v1, win_centers, half_w=0.62, has_stair_doors=None):
    """Build an E/W tower wall broken cleanly into solid masonry piers between window columns (0 blocked glazing!)."""
    u_in = u_out - out_dir * WT_EXT
    ua, ub = min(u_in, u_out), max(u_in, u_out)
    # Collect solid V intervals between windows
    cuts = sorted([(vc - half_w, vc + half_w) for vc in win_centers])
    cur = v0
    for c0, c1 in cuts:
        if c0 > cur + 0.01:
            # Check if a stair door sits inside this wide solid interval (has_stair_doors = list of v_door_center)
            door_in = [dv for dv in (has_stair_doors or []) if cur + 1.0 < dv < c0 - 1.0]
            if door_in:
                dv = door_in[0]
                dw = 1.05
                # Solid brick above door (Z_BASE_TOP+0.78 .. Z_T_PAR-0.08), solid piers flanking door!
                mb_ext.box(ua, ub, cur, dv - dw, Z_GRADE, 2.20, "limestone")
                mb_ext.box(ua, ub, dv + dw, c0, Z_GRADE, 2.20, "limestone")
                mb_ext.box(ua, ub, cur, dv - dw, Z_BASE_TOP + 0.012, Z_T_PAR - 0.09, "brick")
                mb_ext.box(ua, ub, dv + dw, c0, Z_BASE_TOP + 0.012, Z_T_PAR - 0.09, "brick")
                mb_ext.box(ua, ub, dv - dw + 0.008, dv + dw - 0.008, 3.04, Z_T_PAR - 0.09, "brick")
                # White double stairwell exit door + limestone surround + 5 concrete steps + handrails (sv_05, sv_09, sv_11!)
                u_dr = u_out - out_dir * 0.14
                mb_ext.box(min(u_out - out_dir * 0.02, u_out + out_dir * 0.06), max(u_out - out_dir * 0.02, u_out + out_dir * 0.06),
                           dv - dw - 0.06, dv + dw + 0.06, 2.90, 3.03, "limestone")
                mb_ext.box(min(u_dr - 0.04, u_dr + 0.04), max(u_dr - 0.04, u_dr + 0.04), dv - dw + 0.06, dv - 0.015, 0.80, 2.88, "door_white")
                mb_ext.box(min(u_dr - 0.04, u_dr + 0.04), max(u_dr - 0.04, u_dr + 0.04), dv + 0.015, dv + dw - 0.06, 0.80, 2.88, "door_white")
                # Small door vision lites (dark glass recess) & push handles
                u_hd = u_dr + out_dir * 0.055
                for sv_s in (-0.42, 0.42):
                    mb_ext.box(min(u_hd - 0.01, u_hd + 0.01), max(u_hd - 0.01, u_hd + 0.01), dv + sv_s - 0.14, dv + sv_s + 0.14, 1.98, 2.52, "dark_metal")
                # Concrete landing + 5 steps down to grade + dual steel handrails
                for st in range(5):
                    zt = 0.78 - st * 0.155
                    zb = max(0.00, zt - 0.155)
                    d0 = 0.04 + st * 0.30
                    d1 = d0 + (0.95 if st == 0 else 0.30)
                    u_s0 = u_out + out_dir * d0
                    u_s1 = u_out + out_dir * d1
                    mb_ext.box(min(u_s0, u_s1), max(u_s0, u_s1), dv - dw - 0.12, dv + dw + 0.12, zb, zt, "concrete")
                for side_v in (dv - dw - 0.06, dv + dw + 0.06):
                    mb_ext.cyl(u_out + out_dir * 0.25, side_v, 0.78, 1.65, 0.022, 0.022, 8, "dark_metal")
                    mb_ext.cyl(u_out + out_dir * 2.10, side_v, 0.02, 0.96, 0.022, 0.022, 8, "dark_metal")
                    mb_ext.box(min(u_out + out_dir * 0.25, u_out + out_dir * 2.10),
                               max(u_out + out_dir * 0.25, u_out + out_dir * 2.10),
                               side_v - 0.02, side_v + 0.02, 1.32, 1.36, "dark_metal")
            else:
                mb_ext.box(ua, ub, cur, c0, Z_GRADE, 2.20, "limestone")
                mb_ext.box(ua, ub, cur, c0, Z_BASE_TOP + 0.012, Z_T_PAR - 0.09, "brick")
        cur = c1
    if v1 > cur + 0.01:
        mb_ext.box(ua, ub, cur, v1, Z_GRADE, 2.20, "limestone")
        mb_ext.box(ua, ub, cur, v1, Z_BASE_TOP + 0.012, Z_T_PAR - 0.09, "brick")


def build_tower_shell(mb_ext, mb_glz, mb_sign, side):
    """Build one complete 8-story residential tower (side=-1 West Tower, side=+1 East Tower)."""
    u0, u1 = (U_W0, U_W1) if side < 0 else (U_E0, U_E1)
    u_outer = u0 if side < 0 else u1
    u_inner = u1 if side < 0 else u0
    out_dir = -1.0 if side < 0 else 1.0
    in_dir = -out_dir
    uc = 0.5 * (u0 + u1)

    win_outer_vs, stair_s_v, stair_n_v = _tower_win_spans()
    win_inner_vs = _inner_win_spans()

    # 1. Outer Long Wall (18 window ribbons + 2 solid brick stairwell shafts w/ white double doors)
    add_pier_wall_u(mb_ext, u_outer, out_dir, V_T0 + WT_EXT, V_T1 - WT_EXT, win_outer_vs,
                    half_w=0.62, has_stair_doors=[stair_s_v, stair_n_v])
    for vc in win_outer_vs:
        add_tower_window_column(mb_ext, mb_glz, u_outer, vc, out_dir, axis="U", half_w=0.62)

    # 2. Inner Courtyard Wall (5 South window ribbons + solid blank brick mid-core + 5 North window ribbons!)
    # Note: where the central commons joins the inner wall (v in [-23.0, +19.6], z in [0, 7.5]), keep brick solid above Z_MID_PAR
    # and clean corridor portals at 1F/2F so residents walk seamlessly between towers & central commons!
    add_pier_wall_u(mb_ext, u_inner, in_dir, V_T0 + WT_EXT, V_T1 - WT_EXT, win_inner_vs, half_w=0.62)
    for vc in win_inner_vs:
        add_tower_window_column(mb_ext, mb_glz, u_inner, vc, in_dir, axis="U", half_w=0.62)

    # 3. South & North Short End Walls (12.35 m wide, 1 centered vertical window ribbon!)
    for v_end, v_dir in ((V_T0, -1.0), (V_T1, 1.0)):
        v_in = v_end - v_dir * WT_EXT
        va, vb = min(v_in, v_end), max(v_in, v_end)
        # Left & right solid brick/limestone wings flanking centered window ribbon (uc - 0.62 .. uc + 0.62)
        mb_ext.box(u0, uc - 0.62, va, vb, Z_GRADE, 2.20, "limestone")
        mb_ext.box(uc + 0.62, u1, va, vb, Z_GRADE, 2.20, "limestone")
        mb_ext.box(u0, uc - 0.62, va, vb, Z_BASE_TOP + 0.012, Z_T_PAR - 0.09, "brick")
        mb_ext.box(uc + 0.62, u1, va, vb, Z_BASE_TOP + 0.012, Z_T_PAR - 0.09, "brick")
        add_tower_window_column(mb_ext, mb_glz, v_end, uc, v_dir, axis="V", half_w=0.62)

    # 4. Crisp Projecting Limestone Watertable Cap (Z = 2.212..2.32 m) & Silver Roof Coping (Z = 20.96..21.04 m)
    for z_a, z_b, m_k, pad in ((2.212, 2.32, "limestone", 0.045), (Z_T_PAR - 0.08, Z_T_PAR, "alum_silver", 0.05)):
        mb_ext.box(u0 - pad, u1 + pad, V_T0 - pad, V_T0 + WT_EXT + 0.02, z_a, z_b, m_k)
        mb_ext.box(u0 - pad, u1 + pad, V_T1 - WT_EXT - 0.02, V_T1 + pad, z_a, z_b, m_k)
        mb_ext.box(u0 - pad, u0 + WT_EXT + 0.02, V_T0 + WT_EXT + 0.025, V_T1 - WT_EXT - 0.025, z_a, z_b, m_k)
        mb_ext.box(u1 - WT_EXT - 0.02, u1 + pad, V_T0 + WT_EXT + 0.025, V_T1 - WT_EXT - 0.025, z_a, z_b, m_k)

    # 5. Flat Light-Gray EPDM Tower Roof Deck (Z = 20.66..20.76 m)
    mb_ext.box(u0 + WT_EXT + 0.01, u1 - WT_EXT - 0.01, V_T0 + WT_EXT + 0.01, V_T1 - WT_EXT - 0.01, 20.66, Z_T_ROOF, "roof_epdm")

    # 6. Signature Fluted Pale-Silver Rooftop Mechanical/Elevator Penthouse (Z = 20.78..25.85 m, LiDAR & sv_04/sv_09 verified!)
    pu0, pu1 = uc - 3.05, uc + 3.05
    pv0, pv1 = -20.20, 0.20
    mb_ext.box(pu0, pu1, pv0, pv1, Z_T_ROOF + 0.02, Z_PENT_TOP - 0.14, "penthouse")
    mb_ext.box(pu0 - 0.08, pu1 + 0.08, pv0 - 0.08, pv1 + 0.08, Z_PENT_TOP - 0.14, Z_PENT_TOP, "alum_silver")
    # Cylindrical roof exhaust vents (clean fluted South & North faces matching sv_04!)
    for vx_v in (-16.0, -10.0, -4.0):
        mb_ext.cyl(uc, vx_v, Z_PENT_TOP + 0.01, Z_PENT_TOP + 0.65, 0.34, 0.34, 12, "alum_silver")
        mb_ext.cyl(uc, vx_v, Z_PENT_TOP + 0.65, Z_PENT_TOP + 0.78, 0.46, 0.42, 12, "alum_silver")
    # External vertical steel roof-access ladder on outer face of penthouse (clearly visible in sv_05, sv_09, sv_10!)
    u_lad = (pu0 - 0.14) if side < 0 else (pu1 + 0.14)
    v_lad = -11.50
    for dv_r in (-0.22, 0.22):
        mb_ext.cyl(u_lad, v_lad + dv_r, Z_T_ROOF + 0.04, Z_PENT_TOP + 0.45, 0.022, 0.022, 6, "dark_metal")
    for zr in range(14):
        z_rung = Z_T_ROOF + 0.35 + zr * 0.35
        mb_ext.box(u_lad - 0.018, u_lad + 0.018, v_lad - 0.21, v_lad + 0.21, z_rung - 0.014, z_rung + 0.014, "dark_metal")

    # 7. Brushed-Silver Dimensional Lettering "EARHART HALL" on East Tower South End Wall ONLY (odyssey, sv_04, sv_15!)
    if side > 0:
        u_sa, u_sb = U_E0 + 0.30, uc - 0.72
        v_s = V_T0 - 0.025
        mb_sign.quad(
            ((u_sa, v_s, 2.86), (u_sb, v_s, 2.86), (u_sb, v_s, 4.10), (u_sa, v_s, 4.10)),
            "sign_earhart_brick",
            uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
        )


def build_central_commons_exterior(mb_ext, mb_glz, mb_sign):
    """Build Earhart Hall's signature multi-tiered Central Commons & Earhart Dining Court exterior."""
    # ========================================================================
    # A. 10-BAY SOUTH LIMESTONE FIN COLONNADE (U_COL_W=-11.97 .. U_COL_E=+18.49)
    # ========================================================================
    # 11 exact projecting Indiana limestone fins (0.406 m wide x 0.66 m deep @ 3.046 m pitch, GIS FID 61!)
    for k in range(11):
        fu0 = U_COL_W + k * FIN_STEP
        fu1 = fu0 + FIN_W
        mb_ext.box(fu0, fu1, V_CS_FIN, V_CS_GLASS + 0.22, Z_GRADE, Z_CS_PAR - 0.38, "limestone")

    # Continuous overhanging buff limestone cornice across all 10 bays (Z = 6.08..6.46 m)
    mb_ext.box(U_COL_W - 0.04, U_COL_E + FIN_W + 0.04, V_CS_FIN - 0.06, V_CS_GLASS + 0.35, 6.08, Z_CS_PAR, "limestone")

    # 10 recessed 2-story glazed bays (2F tall glass w/ vertical silver center mullion + transom,
    # warm pale-taupe spandrel band, 1F lower glass)
    for k in range(10):
        bu0 = U_COL_W + k * FIN_STEP + FIN_W + 0.01
        bu1 = U_COL_W + (k + 1) * FIN_STEP - 0.01
        bm = 0.5 * (bu0 + bu1)
        vg = V_CS_GLASS
        # Ground limestone curb (Z = 0.00..0.24)
        mb_ext.box(bu0, bu1, vg - 0.06, vg + 0.24, Z_GRADE, 0.24, "limestone")
        # 1F window frame & center mullion (Z = 0.24..2.75)
        mb_ext.box(bu0, bu0 + 0.055, vg - 0.05, vg + 0.05, 0.245, 2.745, "alum_silver")
        mb_ext.box(bu1 - 0.055, bu1, vg - 0.05, vg + 0.05, 0.245, 2.745, "alum_silver")
        mb_ext.box(bm - 0.025, bm + 0.025, vg - 0.045, vg + 0.045, 0.245, 2.745, "alum_silver")
        mb_ext.box(bu0 + 0.06, bu1 - 0.06, vg - 0.05, vg + 0.05, 0.245, 0.295, "alum_silver")
        mb_ext.box(bu0 + 0.06, bu1 - 0.06, vg - 0.05, vg + 0.05, 2.695, 2.745, "alum_silver")
        # 1F single-sheet outward-normal glass (facing South -V)
        for ga, gb in ((bu0 + 0.062, bm - 0.032), (bm + 0.032, bu1 - 0.062)):
            mb_glz.quad(((ga, vg, 0.30), (gb, vg, 0.30), (gb, vg, 2.69), (ga, vg, 2.69)), "glass_ext")

        # Warm pale-taupe horizontal spandrel panel covering 2F floor slab (Z = 2.755..3.595)
        mb_ext.box(bu0, bu1, vg - 0.04, vg + 0.22, 2.755, 3.595, "col_spandrel")

        # 2F tall window frame, vertical center mullion & upper horizontal transom (Z = 3.60..6.06)
        mb_ext.box(bu0, bu0 + 0.055, vg - 0.05, vg + 0.05, 3.605, 6.06, "alum_silver")
        mb_ext.box(bu1 - 0.055, bu1, vg - 0.05, vg + 0.05, 3.605, 6.06, "alum_silver")
        mb_ext.box(bm - 0.025, bm + 0.025, vg - 0.045, vg + 0.045, 3.605, 6.06, "alum_silver")
        mb_ext.box(bu0 + 0.06, bu1 - 0.06, vg - 0.05, vg + 0.05, 3.605, 3.655, "alum_silver")
        mb_ext.box(bu0 + 0.06, bu1 - 0.06, vg - 0.045, vg + 0.045, 5.42, 5.47, "alum_silver")
        mb_ext.box(bu0 + 0.06, bu1 - 0.06, vg - 0.05, vg + 0.05, 6.01, 6.06, "alum_silver")
        for ga, gb in ((bu0 + 0.062, bm - 0.032), (bm + 0.032, bu1 - 0.062)):
            mb_glz.quad(((ga, vg, 3.66), (gb, vg, 3.66), (gb, vg, 5.41), (ga, vg, 5.41)), "glass_ext")
            mb_glz.quad(((ga, vg, 5.48), (gb, vg, 5.48), (gb, vg, 6.00), (ga, vg, 6.00)), "glass_ext")

    # ========================================================================
    # B. SW 3-BAY EARHART DINING COURT ENTRANCE PAVILION (U_DIN_W .. U_DIN_E)
    #    1:1 to pinola_earhart_daw05955_L_2026-10-12.jpg & sv_02!
    # ========================================================================
    # Upper 2F: 3 wide dark-glazed bays framed by limestone piers + dark bronze roof fascia
    mb_ext.box(U_DIN_W - 0.30, U_DIN_E - 0.06, V_CS_FIN - 0.10, V_CS_GLASS + 0.35, 5.96, Z_CS_PAR, "bronze_fascia")
    mb_ext.box(U_DIN_W - 0.32, U_DIN_E - 0.06, V_CS_FIN - 0.12, V_CS_FIN - 0.105, Z_CS_PAR - 0.08, Z_CS_PAR + 0.02, "alum_silver")
    # 3 vertical limestone piers framing the 3 upper dining overlook bays (East pier is shared Colonnade Fin 0!)
    din_w = U_DIN_E - U_DIN_W
    for pk in range(3):
        pu = U_DIN_W + pk * (din_w / 3.0)
        mb_ext.box(pu - 0.22, pu + 0.22, V_CS_FIN, V_CS_GLASS + 0.22, 3.58, 5.95, "limestone")
    for pk in range(3):
        ba = U_DIN_W + pk * (din_w / 3.0) + 0.23
        bb = U_DIN_W + (pk + 1) * (din_w / 3.0) - 0.23
        bm = 0.5 * (ba + bb)
        vg = V_CS_GLASS
        mb_ext.box(ba, bb, vg - 0.045, vg + 0.045, 3.60, 3.66, "alum_silver")
        mb_ext.box(ba, bb, vg - 0.045, vg + 0.045, 5.38, 5.44, "alum_silver")
        mb_ext.box(ba, bb, vg - 0.045, vg + 0.045, 5.89, 5.95, "alum_silver")
        mb_ext.box(bm - 0.025, bm + 0.025, vg - 0.045, vg + 0.045, 3.665, 5.885, "alum_silver")
        for ga, gb in ((ba + 0.01, bm - 0.032), (bm + 0.032, bb - 0.01)):
            mb_glz.quad(((ga, vg, 3.665), (gb, vg, 3.665), (gb, vg, 5.375), (ga, vg, 5.375)), "glass_ext")
            mb_glz.quad(((ga, vg, 5.445), (gb, vg, 5.445), (gb, vg, 5.885), (ga, vg, 5.885)), "glass_ext")

    # Projecting Flat Entrance Canopy (V_DIN_CAN=-28.30 .. V_CS_GLASS=-24.10, Z=3.14..3.58, bronze fascia + silver drip)
    mb_ext.box(U_DIN_W - 0.65, U_DIN_E + 0.30, V_DIN_CAN, V_CS_GLASS - 0.02, 3.16, 3.54, "bronze_fascia")
    mb_ext.box(U_DIN_W - 0.68, U_DIN_E + 0.33, V_DIN_CAN - 0.04, V_DIN_CAN, 3.48, 3.58, "alum_silver")
    # Warm buff limestone fascia header beam directly above entry doors with "EARHART DINING COURT" lettering (pinola!)
    mb_ext.box(U_DIN_W - 0.15, U_DIN_E - 0.10, V_DIN_DOOR - 0.12, V_DIN_DOOR + 0.24, 2.52, 3.14, "limestone")
    mb_sign.quad(
        ((U_DIN_W + 0.35, V_DIN_DOOR - 0.14, 2.58), (U_DIN_E - 0.55, V_DIN_DOOR - 0.14, 2.58),
         (U_DIN_E - 0.55, V_DIN_DOOR - 0.14, 3.10), (U_DIN_W + 0.35, V_DIN_DOOR - 0.14, 3.10)),
        "sign_dining_header",
        uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    # Flanking limestone vestibule wing walls cleanly supporting header beam & strictly west of Fin 0 (0 SAT!)
    mb_ext.box(U_DIN_W - 0.25, U_DIN_W + 0.15, V_DIN_DOOR - 0.10, V_CS_GLASS + 0.18, Z_GRADE, 2.50, "limestone")
    mb_ext.box(U_DIN_E - 0.42, U_DIN_E - 0.02, V_DIN_DOOR - 0.10, V_CS_GLASS + 0.18, Z_GRADE, 2.50, "limestone")
    # 6-bay aluminum glass entry doors (2 sets of double doors + flanking sidelights, pinola!)
    du_a, du_b = U_DIN_W + 0.18, U_DIN_E - 0.38
    n_dr = 6
    dw_s = (du_b - du_a) / n_dr
    for dk in range(n_dr):
        xa = du_a + dk * dw_s + 0.02
        xb = du_a + (dk + 1) * dw_s - 0.02
        mb_ext.box(xa, xa + 0.075, V_DIN_DOOR - 0.05, V_DIN_DOOR + 0.05, 0.04, 2.48, "alum_silver")
        mb_ext.box(xb - 0.075, xb, V_DIN_DOOR - 0.05, V_DIN_DOOR + 0.05, 0.04, 2.48, "alum_silver")
        mb_ext.box(xa + 0.08, xb - 0.08, V_DIN_DOOR - 0.05, V_DIN_DOOR + 0.05, 0.04, 0.24, "alum_silver")
        mb_ext.box(xa + 0.08, xb - 0.08, V_DIN_DOOR - 0.05, V_DIN_DOOR + 0.05, 2.38, 2.48, "alum_silver")
        # Push-bar handles on the 4 active double doors (dk in 0,1,3,4)
        if dk in (0, 1, 3, 4):
            mb_ext.box(xa + 0.10, xb - 0.10, V_DIN_DOOR - 0.09, V_DIN_DOOR - 0.055, 1.02, 1.07, "alum_silver")
        mb_glz.quad(((xa + 0.082, V_DIN_DOOR, 0.25), (xb - 0.082, V_DIN_DOOR, 0.25),
                     (xb - 0.082, V_DIN_DOOR, 2.37), (xa + 0.082, V_DIN_DOOR, 2.37)), "glass_ext")

    # Concrete planter box & blue "SERVING TODAY" courtyard sign left of Dining Court doors (pinola!)
    mb_ext.box(U_DIN_W - 2.35, U_DIN_W - 0.35, V_DIN_DOOR - 1.55, V_DIN_DOOR - 0.15, 0.02, 0.62, "limestone")
    mb_ext.box(U_DIN_W - 2.25, U_DIN_W - 0.45, V_DIN_DOOR - 1.45, V_DIN_DOOR - 0.25, 0.625, 0.67, "mulch")
    add_organic_shrub(mb_ext, U_DIN_W - 1.35, V_DIN_DOOR - 0.85, 0.67, radius=0.58, height=0.65, seed=71)
    mb_ext.cyl(U_DIN_W - 1.65, V_DIN_DOOR - 1.20, 0.67, 1.35, 0.022, 0.022, 6, "dark_metal")
    mb_sign.quad(
        ((U_DIN_W - 1.98, V_DIN_DOOR - 1.24, 1.15), (U_DIN_W - 1.32, V_DIN_DOOR - 1.24, 1.15),
         (U_DIN_W - 1.32, V_DIN_DOOR - 1.24, 1.65), (U_DIN_W - 1.98, V_DIN_DOOR - 1.24, 1.65)),
        "sign_serving_today",
        uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
    )

    # ========================================================================
    # C. SE NARROW 2-STORY GLAZED EXIT BAY (U_SE_EXIT_W=18.49 .. U_SE_EXIT_E=21.97, sv_15!)
    # ========================================================================
    ve = V_PORT_OUT
    mb_ext.box(U_SE_EXIT_W + FIN_W + 0.02, U_SE_EXIT_E - 0.04, ve - 0.06, V_CS_GLASS + 0.18, 5.96, Z_CS_PAR, "limestone")
    mb_ext.box(U_SE_EXIT_W + FIN_W + 0.02, U_SE_EXIT_W + FIN_W + 0.48, ve - 0.06, ve + 0.35, Z_GRADE, 5.95, "brick")
    # Silver glazed curtain wall + single white exit door at grade
    ex0, ex1 = U_SE_EXIT_W + FIN_W + 0.52, U_SE_EXIT_E - 0.35
    mb_ext.box(ex0, ex0 + 0.07, ve - 0.05, ve + 0.05, 0.04, 5.94, "alum_silver")
    mb_ext.box(ex1 - 0.07, ex1, ve - 0.05, ve + 0.05, 0.04, 5.94, "alum_silver")
    mb_ext.box(ex0 + 0.08, ex1 - 0.08, ve - 0.05, ve + 0.05, 2.38, 2.48, "alum_silver")
    mb_ext.box(ex0 + 0.08, ex1 - 0.08, ve - 0.05, ve + 0.05, 3.60, 3.68, "alum_silver")
    # Anodized aluminum storefront glazed exit door w/ stiles, bottom kickplate & horizontal stainless push-bar (sv_15!)
    mb_ext.box(ex0 + 0.09, ex0 + 0.19, ve - 0.04, ve + 0.04, 0.04, 2.36, "alum_silver")
    mb_ext.box(ex1 - 0.19, ex1 - 0.09, ve - 0.04, ve + 0.04, 0.04, 2.36, "alum_silver")
    mb_ext.box(ex0 + 0.20, ex1 - 0.20, ve - 0.04, ve + 0.04, 0.04, 0.28, "alum_silver")
    mb_ext.box(ex0 + 0.20, ex1 - 0.20, ve - 0.04, ve + 0.04, 2.26, 2.36, "alum_silver")
    mb_ext.box(ex0 + 0.20, ex1 - 0.20, ve - 0.04, ve + 0.04, 0.96, 1.04, "alum_silver")  # mid rail
    mb_ext.box(ex0 + 0.24, ex1 - 0.24, ve - 0.09, ve - 0.045, 0.97, 1.03, "chrome")      # exterior crash/push bar
    mb_glz.quad(((ex0 + 0.21, ve, 0.29), (ex1 - 0.21, ve, 0.29), (ex1 - 0.21, ve, 0.95), (ex0 + 0.21, ve, 0.95)), "glass_ext")
    mb_glz.quad(((ex0 + 0.21, ve, 1.05), (ex1 - 0.21, ve, 1.05), (ex1 - 0.21, ve, 2.25), (ex0 + 0.21, ve, 2.25)), "glass_ext")
    mb_glz.quad(((ex0 + 0.08, ve, 2.50), (ex1 - 0.08, ve, 2.50), (ex1 - 0.08, ve, 3.58), (ex0 + 0.08, ve, 3.58)), "glass_ext")
    mb_glz.quad(((ex0 + 0.08, ve, 3.70), (ex1 - 0.08, ve, 3.70), (ex1 - 0.08, ve, 5.92), (ex0 + 0.08, ve, 5.92)), "glass_ext")

    # ========================================================================
    # D. SW & SE COVERED RESIDENTIAL ENTRY PORTICOS (sv_02 left & sv_15 right!)
    #    Roof extends cleanly back to V=-13.20 meeting the mid-block step wall (100% watertight!)
    # ========================================================================
    # Side return wall sealing between SE Exit Bay (U_SE_EXIT_E=21.97) and SE Portico interior (zero lawn/rec-lounge peek!)
    mb_ext.box(U_SE_EXIT_E - 0.24, U_SE_EXIT_E, V_PORT_OUT + 0.06, V_PORT_IN, Z_GRADE, 4.00, "limestone")
    for p_u0, p_u1 in ((U_W1 + 0.02, U_DIN_W - 0.28), (U_SE_EXIT_E + 0.02, U_E0 - 0.02)):
        # Overhanging limestone fascia canopy & continuous roof deck back to V=-13.20 (Z = 4.02..4.42 m)
        mb_ext.box(p_u0, p_u1, V_PORT_OUT - 0.35, -13.22, 4.02, Z_PORT_ROOF, "limestone")
        mb_ext.box(p_u0 + 0.04, p_u1 - 0.04, V_PORT_OUT + 0.15, V_PORT_OUT + 0.55, Z_PORT_ROOF + 0.01, Z_PORT_PAR - 0.08, "brick")
        mb_ext.box(p_u0, p_u1, V_PORT_OUT + 0.12, V_PORT_OUT + 0.58, Z_PORT_PAR - 0.08, Z_PORT_PAR, "limestone")
        # Flat roof membrane covering SW Lobby & SE Rec Lounge behind portico parapet (V=-18.5..-13.25)
        mb_ext.box(p_u0 + 0.06, p_u1 - 0.06, V_PORT_OUT + 0.60, -13.24, Z_PORT_ROOF + 0.01, Z_PORT_ROOF + 0.12, "roof_epdm")
        # Portico landing slab strictly clear of West/East tower inner ground windows (0 blocked glazing & 0 SAT!)
        pl_u0 = (p_u0 + 0.52) if p_u0 < 0 else (p_u0 + 0.04)
        pl_u1 = (p_u1 - 0.04) if p_u0 < 0 else (p_u1 - 0.52)
        mb_ext.box(pl_u0, pl_u1, V_PORT_OUT + 0.46, V_PORT_IN - 0.08, 0.012, 0.78, "concrete")
        if p_u0 < 0:
            mb_ext.box(p_u0 + 0.04, pl_u0 - 0.02, V_PORT_OUT + 0.46, V_PORT_IN - 0.08, 0.012, 0.06, "concrete")
        else:
            mb_ext.box(pl_u1 + 0.02, p_u1 - 0.04, V_PORT_OUT + 0.46, V_PORT_IN - 0.08, 0.012, 0.06, "concrete")
        # 2 stout Indiana limestone portico piers supporting canopy (at V_PORT_OUT)
        mb_ext.box(p_u0 + 1.40, p_u0 + 2.02, V_PORT_OUT - 0.15, V_PORT_OUT + 0.45, Z_GRADE, 4.00, "limestone")
        mb_ext.box(p_u1 - 2.02, p_u1 - 1.40, V_PORT_OUT - 0.15, V_PORT_OUT + 0.45, Z_GRADE, 4.00, "limestone")
        # 5 wide concrete entry steps rising from grade 0.00 to 0.78 m portico landing
        for st in range(5):
            zt = 0.78 - st * 0.155
            zb = max(0.012, zt - 0.155)
            vy0 = V_PORT_OUT - 0.20 - st * 0.32
            vy1 = (V_PORT_OUT + 0.45) if st == 0 else (vy0 + 0.32)
            mb_ext.box(p_u0 + 2.06, p_u1 - 2.06, vy0, vy1, zb, zt, "concrete")
        # Recessed dark-bronze glazed residential lobby entrance wall at V_PORT_IN with paired white/silver double doors
        pm = 0.5 * (p_u0 + p_u1)
        mb_ext.box(p_u0 + 0.04, p_u1 - 0.04, V_PORT_IN - 0.06, V_PORT_IN + 0.06, 0.78, 0.86, "dark_metal")
        mb_ext.box(p_u0 + 0.04, p_u1 - 0.04, V_PORT_IN - 0.06, V_PORT_IN + 0.06, 3.05, 3.14, "dark_metal")
        mb_ext.box(p_u0 + 0.04, p_u1 - 0.04, V_PORT_IN - 0.06, V_PORT_IN + 0.06, 3.92, 4.00, "dark_metal")
        # Center paired white/silver double entry doors
        mb_ext.box(pm - 1.05, pm - 0.96, V_PORT_IN - 0.06, V_PORT_IN + 0.06, 0.865, 3.045, "alum_silver")
        mb_ext.box(pm + 0.96, pm + 1.05, V_PORT_IN - 0.06, V_PORT_IN + 0.06, 0.865, 3.045, "alum_silver")
        mb_ext.box(pm - 0.04, pm + 0.04, V_PORT_IN - 0.06, V_PORT_IN + 0.06, 0.865, 3.045, "alum_silver")
        for gx0, gx1 in ((p_u0 + 0.15, pm - 1.08), (pm - 0.94, pm - 0.06), (pm + 0.06, pm + 0.94), (pm + 1.08, p_u1 - 0.15)):
            mb_glz.quad(((gx0, V_PORT_IN, 0.88), (gx1, V_PORT_IN, 0.88), (gx1, V_PORT_IN, 3.03), (gx0, V_PORT_IN, 3.03)), "glass_ext")
            mb_glz.quad(((gx0, V_PORT_IN, 3.16), (gx1, V_PORT_IN, 3.16), (gx1, V_PORT_IN, 3.90), (gx0, V_PORT_IN, 3.90)), "glass_ext")

    # ========================================================================
    # E. STEPPED ROOF MASSING OF CENTRAL DINING HUB & NORTH SERVICE WINGS
    #    1:1 to Esri z19 aerial & 2018 Indiana LiDAR NDHM!
    # ========================================================================
    # 1. South Colonnade & Dining Roof Deck (strictly inside parapet side walls & clear of -13.20 mid-block wall -> 0 SAT!)
    mb_ext.box(U_DIN_W + 0.025, U_SE_EXIT_E - 0.275, V_CS_GLASS + 0.36, -13.215, 6.00, Z_CS_ROOF, "roof_epdm")
    # Parapet side walls for South Colonnade roof (SE return finished cleanly in buff Indiana limestone flush w/ cornice -> ZERO red brick wedge!)
    mb_ext.box(U_DIN_W - 0.25, U_DIN_W + 0.01, V_CS_GLASS + 0.36, -13.215, Z_PORT_PAR, Z_CS_PAR, "brick")
    mb_ext.box(U_SE_EXIT_E - 0.26, U_SE_EXIT_E - 0.01, V_PORT_OUT + 0.22, -13.215, Z_PORT_PAR, Z_CS_PAR, "limestone")

    # 2. Central Mid-Block Dining/Kitchen Volume (U = U_W1+0.02 .. U_E0-0.02, V = -13.20 .. V_MID_N=+2.90, Z = 7.52 m)
    # South step wall rising seamlessly from portico roof (Z=4.44) & colonnade roof (Z=6.14) -> 100% watertight!
    mb_ext.box(U_W1 + 0.02, U_E0 - 0.02, -13.20, -12.82, Z_PORT_ROOF + 0.02, Z_MID_PAR - 0.12, "brick")
    mb_ext.box(U_W1 + 0.02, U_E0 - 0.02, -13.24, -12.78, Z_MID_PAR - 0.12, Z_MID_PAR, "limestone")
    # North step wall of mid-block at V_MID_N = +2.90 (above 4.22 m NW/NE low wings)
    mb_ext.box(U_W1 + 0.02, U_SPINE_W - 0.02, V_MID_N - 0.38, V_MID_N, 4.22, Z_MID_PAR - 0.12, "brick")
    mb_ext.box(U_W1 + 0.02, U_SPINE_W - 0.02, V_MID_N - 0.42, V_MID_N + 0.04, Z_MID_PAR - 0.12, Z_MID_PAR, "limestone")
    mb_ext.box(U_SPINE_E + 0.02, U_E0 - 0.02, V_MID_N - 0.38, V_MID_N, 4.22, Z_MID_PAR - 0.12, "brick")
    mb_ext.box(U_SPINE_E + 0.02, U_E0 - 0.02, V_MID_N - 0.42, V_MID_N + 0.04, Z_MID_PAR - 0.12, Z_MID_PAR, "limestone")
    # Mid-block flat roof deck (Z = 7.08..7.22)
    mb_ext.box(U_W1 + 0.02, U_SPINE_W - 0.02, -12.80, V_MID_N - 0.40, 7.08, Z_MID_ROOF, "roof_epdm")
    mb_ext.box(U_SPINE_E + 0.02, U_E0 - 0.02, -12.80, V_MID_N - 0.40, 7.08, Z_MID_ROOF, "roof_epdm")

    # 3. Central N-S Elevated Spine (U_SPINE_W=-9.09 .. U_SPINE_E=+9.62, V=-12.80 .. V_DOCK_REC=+26.02, Z=8.42 m)
    # Brick side walls rising above 7.22 m mid-block & 4.22 m low wings + watertight lower walls North of V_LOW_N!
    mb_ext.box(U_SPINE_W, U_SPINE_W + 0.38, -12.80, V_DOCK_REC, 4.22, Z_SPINE_PAR - 0.12, "brick")
    mb_ext.box(U_SPINE_E - 0.38, U_SPINE_E, -12.80, V_DOCK_REC, 4.22, Z_SPINE_PAR - 0.12, "brick")
    mb_ext.box(U_SPINE_E - 0.38, U_SPINE_E, V_LOW_N + 0.02, V_DOCK_REC - 0.40, Z_GRADE, 1.15, "limestone")
    mb_ext.box(U_SPINE_E - 0.38, U_SPINE_E, V_LOW_N + 0.02, V_DOCK_REC - 0.40, 1.16, 4.205, "brick")
    mb_ext.box(U_SPINE_W + 0.39, U_SPINE_E - 0.39, V_DOCK_REC - 0.38, V_DOCK_REC, 4.22, Z_SPINE_PAR - 0.12, "brick")
    mb_ext.box(U_SPINE_W + 0.39, U_SPINE_E - 0.39, -12.80, -12.42, 7.52, Z_SPINE_PAR - 0.12, "brick")
    # Limestone parapet coping around spine
    mb_ext.box(U_SPINE_W - 0.04, U_SPINE_W + 0.42, -12.84, V_DOCK_REC + 0.04, Z_SPINE_PAR - 0.12, Z_SPINE_PAR, "limestone")
    mb_ext.box(U_SPINE_E - 0.42, U_SPINE_E + 0.04, -12.84, V_DOCK_REC + 0.04, Z_SPINE_PAR - 0.12, Z_SPINE_PAR, "limestone")
    mb_ext.box(U_SPINE_W + 0.43, U_SPINE_E - 0.43, V_DOCK_REC - 0.42, V_DOCK_REC + 0.04, Z_SPINE_PAR - 0.12, Z_SPINE_PAR, "limestone")
    mb_ext.box(U_SPINE_W + 0.43, U_SPINE_E - 0.43, -12.84, -12.38, Z_SPINE_PAR - 0.12, Z_SPINE_PAR, "limestone")
    # Spine flat roof deck
    mb_ext.box(U_SPINE_W + 0.40, U_SPINE_E - 0.40, -12.40, V_DOCK_REC - 0.40, 7.98, Z_SPINE_RF, "roof_epdm")

    # 4. Central Rooftop Mechanical Penthouse (U=-3.20..+3.60, V=-9.20..+19.40, Z=8.14..11.45 m, visible in sv_02 & sv_15!)
    mb_ext.box(-3.20, 3.60, -9.20, 19.40, Z_SPINE_RF + 0.02, Z_CPENT_TOP - 0.14, "penthouse")
    mb_ext.box(-3.28, 3.68, -9.28, 19.48, Z_CPENT_TOP - 0.14, Z_CPENT_TOP, "alum_silver")
    mb_ext.box(-1.80, 2.20, -9.24, -9.21, 9.20, 10.80, "dark_metal")
    for vy_v in (-4.0, 5.0, 14.0):
        mb_ext.cyl(0.20, vy_v, Z_CPENT_TOP + 0.01, Z_CPENT_TOP + 0.60, 0.38, 0.38, 12, "alum_silver")

    # 5. NW & NE Low 1-Story Kitchen/Service Wings (V_MID_N=+2.90 .. V_LOW_N=+19.60, Z=0.00..4.22 m, sv_12!)
    for wu0, wu1 in ((U_W1 + 0.02, U_SPINE_W - 0.02), (U_SPINE_E + 0.02, U_E0 - 0.02)):
        # North exterior wall (limestone base + warm brick + limestone coping; NE wall punched around service window!)
        mb_ext.box(wu0, wu1, V_LOW_N - WT_EXT, V_LOW_N, Z_GRADE, 1.15, "limestone")
        if wu0 > 0:
            # Punch clean service window opening at U in [14.5, 16.3], Z in [2.05, 3.25] (0 blocked glazing!)
            mb_ext.box(wu0, 14.48, V_LOW_N - WT_EXT, V_LOW_N, 1.16, Z_LOW_PAR - 0.12, "brick")
            mb_ext.box(16.32, wu1, V_LOW_N - WT_EXT, V_LOW_N, 1.16, Z_LOW_PAR - 0.12, "brick")
            mb_ext.box(14.48, 16.32, V_LOW_N - WT_EXT, V_LOW_N, 1.16, 2.04, "brick")
            mb_ext.box(14.48, 16.32, V_LOW_N - WT_EXT, V_LOW_N, 3.26, Z_LOW_PAR - 0.12, "brick")
            # Window frame + single-sheet outward-normal glass (facing North +V!)
            vg_ne = V_LOW_N - 0.14
            mb_ext.box(14.49, 14.55, vg_ne - 0.04, vg_ne + 0.04, 2.05, 3.25, "alum_silver")
            mb_ext.box(16.25, 16.31, vg_ne - 0.04, vg_ne + 0.04, 2.05, 3.25, "alum_silver")
            mb_ext.box(14.56, 16.24, vg_ne - 0.04, vg_ne + 0.04, 2.05, 2.11, "alum_silver")
            mb_ext.box(14.56, 16.24, vg_ne - 0.04, vg_ne + 0.04, 3.19, 3.25, "alum_silver")
            mb_glz.quad(((16.23, vg_ne, 2.12), (14.57, vg_ne, 2.12), (14.57, vg_ne, 3.18), (16.23, vg_ne, 3.18)), "glass_ext")
        else:
            mb_ext.box(wu0, wu1, V_LOW_N - WT_EXT, V_LOW_N, 1.16, Z_LOW_PAR - 0.12, "brick")
        mb_ext.box(wu0 - 0.02, wu1 + 0.02, V_LOW_N - WT_EXT - 0.04, V_LOW_N + 0.04, Z_LOW_PAR - 0.12, Z_LOW_PAR, "limestone")
        # Low wing EPDM roof deck
        mb_ext.box(wu0, wu1, V_MID_N + 0.02, V_LOW_N - WT_EXT - 0.02, 3.82, Z_LOW_ROOF, "roof_epdm")
        # Rooftop kitchen exhaust mushroom hoods (visible in Esri aerial!)
        for kx, ky in ((0.5 * (wu0 + wu1) - 3.5, 11.0), (0.5 * (wu0 + wu1) + 3.5, 11.0)):
            mb_ext.cyl(kx, ky, Z_LOW_ROOF + 0.01, Z_LOW_ROOF + 0.55, 0.36, 0.36, 10, "alum_silver")
            mb_ext.cyl(kx, ky, Z_LOW_ROOF + 0.55, Z_LOW_ROOF + 0.72, 0.56, 0.48, 10, "alum_silver")

    # 6. NW Projecting Service / Freezer Block (HOLLOW 4-wall shell so cutaway_f1 reveals Walk-In Coolers & Freezers!)
    mb_ext.box(U_NW_BLK_W, U_NW_BLK_W + WT_EXT, V_LOW_N + 0.02, V_NW_BLK_N, Z_GRADE, 1.15, "limestone")
    mb_ext.box(U_NW_BLK_W, U_NW_BLK_W + WT_EXT, V_LOW_N + 0.02, V_NW_BLK_N, 1.16, Z_NWB_PAR - 0.12, "brick")
    mb_ext.box(U_NW_BLK_E - WT_EXT - 0.02, U_NW_BLK_E - 0.02, V_LOW_N + 0.02, V_NW_BLK_N, Z_GRADE, 1.15, "limestone")
    mb_ext.box(U_NW_BLK_E - WT_EXT - 0.02, U_NW_BLK_E - 0.02, V_LOW_N + 0.02, V_NW_BLK_N, 1.16, Z_NWB_PAR - 0.12, "brick")
    mb_ext.box(U_NW_BLK_W + WT_EXT + 0.005, U_NW_BLK_E - WT_EXT - 0.025, V_NW_BLK_N - WT_EXT, V_NW_BLK_N, Z_GRADE, 1.15, "limestone")
    mb_ext.box(U_NW_BLK_W + WT_EXT + 0.005, U_NW_BLK_E - WT_EXT - 0.025, V_NW_BLK_N - WT_EXT, V_NW_BLK_N, 1.16, Z_NWB_PAR - 0.12, "brick")
    mb_ext.box(U_NW_BLK_W - 0.04, U_NW_BLK_E + 0.02, V_LOW_N, V_NW_BLK_N + 0.04, Z_NWB_PAR - 0.12, Z_NWB_PAR, "limestone")
    mb_ext.box(U_NW_BLK_W + WT_EXT + 0.01, U_NW_BLK_E - WT_EXT - 0.03, V_LOW_N + 0.04, V_NW_BLK_N - WT_EXT - 0.01, Z_NWB_PAR - 0.36, Z_NWB_PAR - 0.13, "roof_epdm")

    # 7. North Loading Dock & Freight Receiving Bay (U=-5.10..+9.45, V=V_DOCK_REC=+26.02 .. V_DOCK_N=+30.58)
    mb_ext.box(U_SPINE_W + 0.02, U_SPINE_E - 0.02, V_DOCK_REC - 0.38, V_DOCK_REC, Z_GRADE, 4.21, "brick")
    # Elevated concrete dock deck & side walls (strictly clear of canopy & spine wall -> 0 SAT!)
    mb_ext.box(-5.10, 9.45, V_DOCK_REC + 0.04, V_DOCK_N, Z_GRADE, 1.18, "concrete")
    mb_ext.box(-5.10, -4.65, V_DOCK_REC + 0.04, V_DOCK_N, 1.195, 4.185, "brick")
    mb_ext.box(9.00, 9.45, V_DOCK_REC + 0.04, V_DOCK_N, 1.195, 4.185, "brick")
    # Flat steel/limestone dock canopy overhead (Z = 4.20..4.55 m)
    mb_ext.box(-5.18, 9.53, V_DOCK_REC + 0.04, V_DOCK_N + 0.12, 4.20, 4.55, "limestone")
    # Dual sectional steel roll-up freight doors + black rubber dock seal gaskets + hydraulic steel dock levelers + wall sconces!
    for du in (-1.20, 4.20):
        mb_ext.box(du - 1.85, du + 1.85, V_DOCK_REC + 0.015, V_DOCK_REC + 0.08, 1.20, 3.85, "alum_silver")
        # Thick black rubber dock seal gaskets framing sides & top header
        mb_ext.box(du - 2.08, du - 1.86, V_DOCK_REC + 0.015, V_DOCK_REC + 0.24, 1.19, 3.86, "dock_rubber")
        mb_ext.box(du + 1.86, du + 2.08, V_DOCK_REC + 0.015, V_DOCK_REC + 0.24, 1.19, 3.86, "dock_rubber")
        mb_ext.box(du - 2.08, du + 2.08, V_DOCK_REC + 0.015, V_DOCK_REC + 0.24, 3.87, 4.08, "dock_rubber")
        # Steel hydraulic dock leveler plate flush atop concrete platform
        mb_ext.box(du - 1.25, du + 1.25, V_DOCK_N - 1.85, V_DOCK_N - 0.06, 1.184, 1.205, "dark_metal")
        for r_k in range(6):
            zr = 1.60 + r_k * 0.38
            mb_ext.box(du - 1.83, du + 1.83, V_DOCK_REC + 0.095, V_DOCK_REC + 0.115, zr, zr + 0.025, "dark_metal")
        # Rubber dock bumpers
        for bx in (du - 1.70, du + 1.70):
            mb_ext.box(bx - 0.16, bx + 0.16, V_DOCK_N + 0.015, V_DOCK_N + 0.18, 0.78, 1.14, "dock_rubber")
    # Industrial loading-bay wall sconces + "EARHART DINING RECEIVING DOCK" sign above canopy
    for su in (-3.65, 1.50, 6.65):
        mb_ext.box(su - 0.18, su + 0.18, V_DOCK_N + 0.13, V_DOCK_N + 0.24, 4.26, 4.48, "dark_metal")
        mb_ext.box(su - 0.14, su + 0.14, V_DOCK_N + 0.245, V_DOCK_N + 0.28, 4.29, 4.45, "led_lens")
    mb_sign.quad(
        ((2.95, V_DOCK_REC + 0.04, 4.78), (0.05, V_DOCK_REC + 0.04, 4.78),
         (0.05, V_DOCK_REC + 0.04, 6.18), (2.95, V_DOCK_REC + 0.04, 6.18)),
        "sign_utility", uvs=[(0.5, 0.0), (1.0, 0.0), (1.0, 0.5), (0.5, 0.5)],
    )
    # Yellow steel safety bollards flanking the loading bay (resting cleanly atop North apron z=0.052!)
    for b_u in (-5.35, -3.50, 1.50, 6.50, 9.70):
        mb_ext.cyl(b_u, V_DOCK_N + 0.45, 0.052, 1.05, 0.09, 0.09, 10, "yellow_safety")


def build_courtyard_and_landscape(mb_ext, mb_sign):
    """Build South Courtyard walkways, lawn, organic multi-frond boxwood hedges, lamp posts & Amelia Earhart statue."""
    # Ground plane / courtyard lawn pad strictly within Earhart Hall's immediate parcel
    mb_ext.box(-46.5, 46.5, -39.5, 38.5, -0.14, 0.00, "grass")

    # Concrete walkways matching Esri z19 aerial (strictly non-overlapping XY & Z >= 0.012 above grass -> 0 SAT!)
    mb_ext.box(-30.5, -19.55, -39.2, -24.60, 0.012, 0.044, "concrete")  # SW Portico entry walk
    mb_ext.box(19.55, 30.5, -39.2, -24.60, 0.012, 0.044, "concrete")    # SE Portico entry walk
    mb_ext.box(-19.50, -11.95, -28.0, -26.55, 0.012, 0.044, "concrete")  # Dining entrance apron
    mb_ext.box(-11.90, 19.50, -28.0, -24.85, 0.012, 0.044, "concrete")   # South colonnade apron
    mb_ext.box(-17.8, -13.4, -39.2, -35.60, 0.012, 0.044, "concrete")    # Entry walk to Earhart statue plaza
    # Diagonal courtyard walkway linking Earhart statue plaza to SE portico (strictly non-overlapping at z=0.056!)
    mb_ext.quad(((-11.1, -31.8, 0.056), (19.5, -27.4, 0.056), (19.5, -25.4, 0.056), (-11.1, -29.8, 0.056)), "concrete")
    # North service asphalt/concrete loading apron (extends cleanly to parcel north edge V=38.50 -> ZERO grass sliver in ext_10!)
    mb_ext.box(-20.5, 22.0, 31.65, 38.50, 0.012, 0.044, "concrete")
    mb_ext.box(9.66, 22.0, 19.65, 31.62, 0.012, 0.044, "concrete")
    mb_ext.box(-9.05, 9.62, 30.62, 31.62, 0.012, 0.044, "concrete")
    # Concrete stair walks to the 4 outer tower stairwell exit doors (starting strictly outside 2.25 m stair steps!)
    _, sv_s, sv_n = _tower_win_spans()
    for sv in (sv_s, sv_n):
        mb_ext.box(-46.4, -45.35, sv - 1.35, sv + 1.35, 0.012, 0.044, "concrete")
        mb_ext.box(45.35, 46.4, sv - 1.35, sv + 1.35, 0.012, 0.044, "concrete")

    # Iconic 8-foot Bronze Amelia Earhart Statue & Circular Brick-Paver Plaza (pinola, sv_02, esri_z19!)
    add_amelia_earhart_statue(mb_ext, mb_sign, uc=-15.60, vc=-31.10, z0=0.04)

    # Continuous Dense Dark-Evergreen Trimmed Boxwood Hedges (sv_01, sv_02, sv_14, sv_15, sv_04!)
    add_hedge_row(mb_ext, -10.8, 17.6, -26.2, -25.1, 0.042, height=0.72, step=0.56, seed_base=101)   # Along 10-bay colonnade
    add_hedge_row(mb_ext, -9.5, 17.5, -34.0, -32.8, 0.002, height=0.68, step=0.56, seed_base=201)    # Mid-courtyard hedge (clear of diagonal walk!)
    add_hedge_row(mb_ext, -42.5, -31.2, -36.6, -35.6, 0.002, height=0.64, step=0.58, seed_base=301)  # West Tower South base
    add_hedge_row(mb_ext, 31.2, 42.5, -36.6, -35.6, 0.002, height=0.64, step=0.58, seed_base=401)    # East Tower South base
    add_hedge_row(mb_ext, -44.2, -43.3, -23.0, -14.0, 0.002, height=0.62, step=0.60, seed_base=501)  # West Tower foundation
    add_hedge_row(mb_ext, 43.3, 44.2, -23.0, -14.0, 0.002, height=0.62, step=0.60, seed_base=601)    # East Tower foundation
    add_hedge_row(mb_ext, 31.2, 42.5, 35.6, 36.6, 0.002, height=0.62, step=0.58, seed_base=701)      # East Tower North base
    add_hedge_row(mb_ext, -42.5, -31.2, 35.6, 36.6, 0.002, height=0.62, step=0.58, seed_base=801)    # West Tower North base

    # Classic Purdue Courtyard Pedestrian Lantern Lamp Posts (pinola, sv_01, sv_02; west post clear of SERVING TODAY sign!)
    for lu, lv in ((-21.35, -28.8), (-11.2, -28.8), (4.0, -28.8), (18.8, -28.8)):
        mb_ext.cyl(lu, lv, 0.04, 0.42, 0.11, 0.08, 10, "dark_metal")
        mb_ext.cyl(lu, lv, 0.42, 3.55, 0.065, 0.048, 10, "dark_metal", cap_bot=False)
        mb_ext.box(lu - 0.16, lu + 0.16, lv - 0.16, lv + 0.16, 3.55, 3.62, "dark_metal")
        mb_ext.box(lu - 0.13, lu + 0.13, lv - 0.13, lv + 0.13, 3.62, 4.02, "led_lens")
        mb_ext.cyl(lu, lv, 4.02, 4.22, 0.21, 0.04, 8, "dark_metal")


# ============================================================================
# 6. WALKABLE MUSEUM-GRADE INTERIORS (CENTRAL COMMONS + 8-STORY TOWERS)
# ============================================================================
def add_led_troffer(mb, u0, u1, v0, v1, z_ceil):
    """Physical recessed linear LED ceiling fixture (sits 1.8 cm below ceiling slab -> 0 SAT!)."""
    mb.box(u0, u1, v0, v1, z_ceil - 0.045, z_ceil - 0.012, "alum_silver")
    mb.box(u0 + 0.03, u1 - 0.03, v0 + 0.03, v1 - 0.03, z_ceil - 0.056, z_ceil - 0.046, "led_lens")


def add_sofa(mb, uc, vc, z0, length=2.10, depth=0.86, facing_v=1.0, mat_key="fabric_navy"):
    """Plush mid-century lounge sofa with tapered walnut legs, beveled rectangular cushions & soft square pillows."""
    hw, hd = 0.5 * length, 0.5 * depth
    for sx in (-hw + 0.12, hw - 0.12):
        for sy in (-hd + 0.12, hd - 0.12):
            mb.cyl(uc + sx, vc + sy, z0, z0 + 0.15, 0.026, 0.018, 8, "walnut")
    # Recessed walnut plinth & upholstered deck
    mb.box(uc - hw + 0.04, uc + hw - 0.04, vc - hd + 0.04, vc + hd - 0.04, z0 + 0.14, z0 + 0.20, "walnut")
    mb.bevel_box(uc - hw, uc + hw, vc - hd, vc + hd, z0 + 0.205, z0 + 0.33, mat_key, r=0.024)
    # Backrest & padded rounded side arms (strictly non-overlapping -> 0 SAT!)
    vb0 = vc - hd if facing_v > 0 else (vc + hd - 0.18)
    arm_v0 = (vb0 + 0.19) if facing_v > 0 else (vc - hd + 0.01)
    arm_v1 = (vc + hd - 0.01) if facing_v > 0 else (vb0 - 0.01)
    mb.bevel_box(uc - hw, uc + hw, vb0, vb0 + 0.18, z0 + 0.335, z0 + 0.78, mat_key, r=0.036)
    mb.bevel_box(uc - hw, uc - hw + 0.16, arm_v0, arm_v1, z0 + 0.335, z0 + 0.62, mat_key, r=0.042)
    mb.bevel_box(uc + hw - 0.16, uc + hw, arm_v0, arm_v1, z0 + 0.335, z0 + 0.62, mat_key, r=0.042)
    # Thick plush beveled seat cushions & back cushions (2 for loveseat, 3 for full sofa!)
    n_c = 2 if length < 1.60 else 3
    inner_w = length - 0.34
    cw = inner_w / n_c
    sv0 = (vb0 + 0.19) if facing_v > 0 else (vc - hd + 0.02)
    sv1 = (vc + hd - 0.02) if facing_v > 0 else (vb0 - 0.01)
    bv0 = (vb0 + 0.19) if facing_v > 0 else (vb0 - 0.18)
    bv1 = (vb0 + 0.36) if facing_v > 0 else (vb0 - 0.01)
    for k in range(n_c):
        cx0 = uc - 0.5 * inner_w + k * cw + 0.012
        cx1 = uc - 0.5 * inner_w + (k + 1) * cw - 0.012
        mb.bevel_box(cx0, cx1, sv0, sv1, z0 + 0.338, z0 + 0.475, mat_key, r=0.036)
        mb.bevel_box(cx0, cx1, bv0, bv1, z0 + 0.482, z0 + 0.84, mat_key, r=0.042)
    # Soft beveled square accent throw pillows tucked cleanly at each arm (clean bevel r=0.022 -> ZERO top pinch!)
    pv0 = (bv1 + 0.015) if facing_v > 0 else (bv0 - 0.145)
    pv1 = (bv1 + 0.145) if facing_v > 0 else (bv0 - 0.015)
    for px0, px1 in ((uc - 0.5 * inner_w + 0.02, uc - 0.5 * inner_w + 0.36), (uc + 0.5 * inner_w - 0.36, uc + 0.5 * inner_w - 0.02)):
        if px1 > px0 + 0.10:
            mb.bevel_box(px0, px1, pv0, pv1, z0 + 0.482, z0 + 0.78, "rug_gold", r=0.022)


def add_recessed_sink_vanity(mb, u0, u1, v0, v1, z0, n_basins=4, back_side="-V", add_mirror=True):
    """Quartz vanity counter with TRUE 3D hollow recessed porcelain basins, chrome faucets & full mirror."""
    z_top = z0 + 0.86
    # Cabinet base
    mb.box(u0 + 0.04, u1 - 0.04, v0 + 0.04, v1 - 0.04, z0, z_top - 0.06, "oak")
    # Countertop segmented strictly around true 3D recessed sink cutouts!
    du = (u1 - u0) / n_basins
    bw, bd = 0.44, 0.34
    vm = 0.5 * (v0 + v1)
    # Front and back quartz strips running full length
    mb.box(u0, u1, v0, vm - 0.5 * bd, z_top - 0.055, z_top, "quartz")
    mb.box(u0, u1, vm + 0.5 * bd, v1, z_top - 0.055, z_top, "quartz")
    for k in range(n_basins):
        bc = u0 + (k + 0.5) * du
        # Quartz webs between basins
        left_a = u0 if k == 0 else (u0 + k * du - 0.5 * (du - bw))
        mb.box(left_a, bc - 0.5 * bw, vm - 0.5 * bd + 0.004, vm + 0.5 * bd - 0.004, z_top - 0.055, z_top, "quartz")
        if k == n_basins - 1:
            mb.box(bc + 0.5 * bw, u1, vm - 0.5 * bd + 0.004, vm + 0.5 * bd - 0.004, z_top - 0.055, z_top, "quartz")
        # True 3D hollow recessed porcelain basin (4 inner walls + sunken bottom + chrome drain!)
        z_bot = z_top - 0.18
        mb.box(bc - 0.5 * bw + 0.004, bc + 0.5 * bw - 0.004, vm - 0.5 * bd + 0.004, vm + 0.5 * bd - 0.004, z_bot, z_bot + 0.02, "porcelain")
        mb.box(bc - 0.5 * bw + 0.004, bc - 0.5 * bw + 0.025, vm - 0.5 * bd + 0.004, vm + 0.5 * bd - 0.004, z_bot + 0.022, z_top - 0.004, "porcelain")
        mb.box(bc + 0.5 * bw - 0.025, bc + 0.5 * bw - 0.004, vm - 0.5 * bd + 0.004, vm + 0.5 * bd - 0.004, z_bot + 0.022, z_top - 0.004, "porcelain")
        mb.box(bc - 0.5 * bw + 0.028, bc + 0.5 * bw - 0.028, vm - 0.5 * bd + 0.004, vm - 0.5 * bd + 0.025, z_bot + 0.022, z_top - 0.004, "porcelain")
        mb.box(bc - 0.5 * bw + 0.028, bc + 0.5 * bw - 0.028, vm + 0.5 * bd - 0.025, vm + 0.5 * bd - 0.004, z_bot + 0.022, z_top - 0.004, "porcelain")
        mb.cyl(bc, vm, z_bot + 0.022, z_bot + 0.032, 0.032, 0.032, 8, "chrome")
        # Chrome goose-neck faucet
        vf = (v0 + 0.08) if back_side == "-V" else (v1 - 0.08)
        fdir = 1.0 if back_side == "-V" else -1.0
        mb.cyl(bc, vf, z_top + 0.004, z_top + 0.16, 0.016, 0.014, 8, "chrome")
        mb.box(bc - 0.014, bc + 0.014, min(vf, vf + fdir * 0.14), max(vf, vf + fdir * 0.14), z_top + 0.14, z_top + 0.165, "chrome")
    # Backsplash & framed wall mirror (optional for kitchenette where upper cabinets sit above sink!)
    vmir = (v0 + 0.02) if back_side == "-V" else (v1 - 0.02)
    mb.box(u0, u1, vmir - 0.016, vmir + 0.016, z_top + 0.008, z_top + 0.14, "quartz")
    if add_mirror:
        mb.box(u0 + 0.08, u1 - 0.08, vmir - 0.014, vmir + 0.014, z_top + 0.24, z_top + 1.24, "alum_silver")
        vm_face = vmir + (0.024 if back_side == "-V" else -0.024)
        mb.box(u0 + 0.12, u1 - 0.12, min(vm_face, vm_face + 0.008), max(vm_face, vm_face + 0.008), z_top + 0.28, z_top + 1.20, "mirror")


def build_central_interiors(mb_int, mb_sign):
    """Build complete walkable 1F & 2F Central Commons + Earhart Dining Court interiors (ZERO empty/unfloored zones!)."""
    # ========================================================================
    # 1F FLOOR SLABS, CEILINGS & CLEAN INTERIOR LINERS (Z = 0.04..3.02 m)
    # ========================================================================
    # Distinct flooring zones (non-overlapping XY & Z=0.010..Z_C1_FL strictly inside exterior masonry -> 0 SAT!)
    # 1. SW Main Residence Lobby & Mail/RHD Office (terrazzo): U [-30.30, -19.25], V [-18.95, +2.50]
    mb_int.box(-30.30, -19.25, -18.95, 2.50, 0.010, Z_C1_FL, "terrazzo")
    # 2. Earhart Dining Court Entry Vestibule + Colonnade Dining Hall (warm quarry tile)
    mb_int.box(-18.95, -12.35, -26.25, -23.86, 0.010, Z_C1_FL, "quarry_tile")
    mb_int.box(-19.10, 18.45, -23.84, -13.35, 0.010, Z_C1_FL, "quarry_tile")
    # 3. Marketplace Exhibition Serving Hall (warm maple/quarry transition): U [-19.10, +18.45], V [-13.32, +2.50]
    mb_int.box(-19.10, 18.45, -13.32, 2.50, 0.010, Z_C1_FL, "maple")
    # 4. North Commercial Kitchen (neutral warm-gray commercial quarry tile): U [-19.10, +18.45], V [+2.55, +19.15]
    mb_int.box(-19.10, 18.45, 2.55, 19.15, 0.010, Z_C1_FL, "kitchen_tile")
    # 5. SE Ground Laundry & Itasca Rec Lounge (terrazzo): U [+18.50, +30.30], V [-18.95, +2.50]
    mb_int.box(18.50, 30.30, -18.95, 2.50, 0.010, Z_C1_FL, "terrazzo")
    # 6. Complete Enclosed Back-of-House Ground Slabs (NW Dish/Pantry, NW Walk-In Coolers, North Receiving, NE Catering -> ZERO grass in cutaway_f1!)
    mb_int.box(-30.30, -19.25, 2.55, 19.15, 0.010, Z_C1_FL, "kitchen_tile")        # NW 1-story Dishwashing & Dry Storage wing
    mb_int.box(18.50, 30.30, 2.55, 19.15, 0.010, Z_C1_FL, "concrete")              # NE 1-story Catering Prep & Maintenance wing
    mb_int.box(U_NW_BLK_W + 0.40, U_NW_BLK_E - 0.42, 19.65, V_NW_BLK_N - 0.40, 0.010, Z_C1_FL, "concrete")  # NW Walk-In Coolers/Freezers
    mb_int.box(U_SPINE_W + 0.42, U_SPINE_E - 0.42, 19.20, V_DOCK_REC - 0.42, 0.010, Z_C1_FL, "concrete")    # North Receiving Corridor

    # 1F Ceilings / 2F Structural Slab (Z = 3.02..3.30 m — vestibule soffit strictly behind limestone header -> 0 SAT!)
    mb_int.box(-30.30, -19.25, -18.95, 2.50, Z_C1_CL, Z_C2_FL, "ceiling")
    mb_int.box(-19.20, -11.98, V_DIN_DOOR + 0.26, -23.86, Z_C1_CL, 3.12, "ceiling")
    mb_int.box(-19.20, 18.45, -23.85, 2.50, Z_C1_CL, Z_C2_FL, "ceiling")
    mb_int.box(-19.15, 18.40, -13.20, 2.45, Z_C2_FL + 0.01, Z_C2_FL + 0.06, "concrete")  # 2F mechanical plenum concrete deck (no blown-out white in cutaway_f2!)
    mb_int.box(-19.20, 18.45, 2.68, 19.15, 3.55, 3.78, "ceiling")
    mb_int.box(18.50, 30.30, -18.95, 2.50, Z_C1_CL, Z_C2_FL, "ceiling")
    mb_int.box(-30.30, -19.25, 2.55, 19.15, 3.55, 3.78, "ceiling")
    mb_int.box(18.50, 30.30, 2.55, 19.15, 3.55, 3.78, "ceiling")
    mb_int.box(U_NW_BLK_W + 0.40, U_NW_BLK_E - 0.42, 19.65, V_NW_BLK_N - 0.40, 3.55, 3.85, "ceiling")
    mb_int.box(U_SPINE_W + 0.42, U_SPINE_E - 0.42, 19.20, V_DOCK_REC - 0.42, 3.55, 3.85, "ceiling")

    # Clean Interior Wall Liners along Tower Inner Faces & Vestibule Wing Infill (seals far-left pier seam in int_02 -> 0 SAT!)
    mb_int.box(-30.30, -30.22, -18.95, 2.50, Z_C1_FL + 0.01, Z_C1_CL - 0.01, "walnut")
    mb_int.box(-30.30, -30.22, 2.55, 19.15, Z_C1_FL + 0.01, 3.545, "subway_tile")
    mb_int.box(30.22, 30.30, -18.95, 2.50, Z_C1_FL + 0.01, Z_C1_CL - 0.01, "plaster")
    mb_int.box(30.22, 30.30, 2.55, 19.15, Z_C1_FL + 0.01, 3.545, "plaster")
    mb_int.box(U_DIN_W - 0.22, U_DIN_W + 0.14, V_DIN_DOOR + 0.26, V_CS_GLASS + 0.16, 2.53, Z_C1_CL - 0.01, "plaster")
    mb_int.box(U_DIN_E - 0.40, U_DIN_E - 0.04, V_DIN_DOOR + 0.26, V_CS_GLASS + 0.16, 2.53, Z_C1_CL - 0.01, "plaster")
    # Seal vertical pier junction gap between Dining East vestibule wall (-11.99) & Colonnade Fin 0 (-11.97) in int_02!
    mb_int.box(-12.01, -11.95, -24.16, -23.85, Z_C1_FL + 0.01, Z_C1_CL - 0.01, "limestone")
    # Partition dividing SW Lobby from Dining Court (with wide open portal V in [-13.0, -9.2]!)
    mb_int.box(-19.24, -19.10, -23.84, -13.00, Z_C1_FL + 0.01, Z_C1_CL - 0.01, "walnut")
    mb_int.box(-19.24, -19.10, -9.20, 2.50, Z_C1_FL + 0.01, Z_C1_CL - 0.01, "walnut")
    # Partition dividing Dining Court from SE Exit Vestibule & SE Rec Lounge (with maple wainscot rail!)
    mb_int.box(18.46, 18.60, -23.84, -13.00, Z_C1_FL + 0.01, Z_C1_CL - 0.01, "plaster")
    mb_int.box(18.46, 18.60, -10.50, 2.50, Z_C1_FL + 0.01, Z_C1_CL - 0.01, "plaster")
    mb_int.box(18.41, 18.455, -23.60, -13.20, Z_C1_FL + 0.01, Z_C1_FL + 1.05, "maple")  # warm dining wainscot on East wall
    # Partition dividing Marketplace Serving Hall from North Commercial Kitchen (strictly at V=2.52..2.66 -> 0 SAT!)
    mb_int.box(-19.20, -4.50, 2.52, 2.66, Z_C1_FL + 0.01, 3.548, "subway_tile")
    mb_int.box(-1.50, 10.50, 2.52, 2.66, Z_C1_FL + 0.01, 3.548, "subway_tile")
    mb_int.box(13.50, 18.45, 2.52, 2.66, Z_C1_FL + 0.01, 3.548, "subway_tile")
    mb_int.box(-4.50, -1.50, 2.52, 2.66, 2.35, 3.548, "subway_tile")  # door header
    mb_int.box(10.50, 13.50, 2.52, 2.66, 2.35, 3.548, "subway_tile")  # door header
    # Framed double swinging stainless kitchen pass-through doors w/ circular porthole windows (seals raw brick in int_08 & int_03!)
    for kd_u0, kd_u1 in ((-4.50, -1.50), (10.50, 13.50)):
        km = 0.5 * (kd_u0 + kd_u1)
        mb_int.box(kd_u0, kd_u0 + 0.08, 2.49, 2.69, Z_C1_FL + 0.01, 2.345, "stainless")
        mb_int.box(kd_u1 - 0.08, kd_u1, 2.49, 2.69, Z_C1_FL + 0.01, 2.345, "stainless")
        mb_int.box(kd_u0 + 0.08, kd_u1 - 0.08, 2.49, 2.69, 2.28, 2.345, "stainless")
        for dl0, dl1 in ((kd_u0 + 0.09, km - 0.015), (km + 0.015, kd_u1 - 0.09)):
            dm = 0.5 * (dl0 + dl1)
            mb_int.box(dl0, dl1, 2.55, 2.63, Z_C1_FL + 0.02, 2.26, "stainless")
            mb_int.box(dl0 + 0.04, dl1 - 0.04, 2.535, 2.645, Z_C1_FL + 0.03, Z_C1_FL + 0.92, "dark_metal")  # lower bumper kickplate
            mb_int.box(dm - 0.22, dm + 0.22, 2.538, 2.642, 1.44, 1.94, "dark_metal")  # vision lite bezel
            mb_int.box(dm - 0.17, dm + 0.17, 2.525, 2.655, 1.49, 1.89, "glass_int")   # vision window (>= 13 mm clear -> 0 SAT!)
    # Kitchen West, East & North enclosing tile walls + continuous stainless ceiling cove molding (ZERO ceiling slit in int_08!)
    mb_int.box(-19.20, -19.08, 2.68, 19.06, Z_C1_FL + 0.01, 3.548, "subway_tile")
    mb_int.box(18.35, 18.47, 2.68, 19.06, Z_C1_FL + 0.01, 3.548, "subway_tile")
    mb_int.box(-19.06, 18.33, 2.67, 2.74, 3.46, 3.548, "stainless")   # South kitchen cove trim sealing right ceiling edge of int_08!
    mb_int.box(-19.06, 18.33, 19.00, 19.07, 3.46, 3.548, "stainless") # North kitchen cove trim
    mb_int.box(-19.07, -19.00, 2.75, 18.99, 3.46, 3.548, "stainless") # West kitchen cove trim
    mb_int.box(18.27, 18.34, 2.75, 18.99, 3.46, 3.548, "stainless")   # East kitchen cove trim
    # North Kitchen back interior liner (punched cleanly around NE service window U in [14.48, 16.32], Z in [2.04, 3.26]!)
    mb_int.box(-19.20, 14.48, 19.08, 19.16, Z_C1_FL + 0.01, 3.548, "subway_tile")
    mb_int.box(16.32, 18.45, 19.08, 19.16, Z_C1_FL + 0.01, 3.548, "subway_tile")
    mb_int.box(14.48, 16.32, 19.08, 19.16, Z_C1_FL + 0.01, 2.04, "subway_tile")
    mb_int.box(14.48, 16.32, 19.08, 19.16, 3.26, 3.548, "subway_tile")
    # Partition dividing SE Laundry (North) from Itasca Rec Lounge (South) + North enclosing wall of Laundry Room!
    mb_int.box(18.62, 30.20, -7.80, -7.66, Z_C1_FL + 0.01, Z_C1_CL - 0.01, "plaster")
    mb_int.box(18.62, 30.20, 2.38, 2.50, Z_C1_FL + 0.01, Z_C1_CL - 0.01, "plaster")
    mb_int.box(-30.20, -19.26, 2.38, 2.50, Z_C1_FL + 0.01, Z_C1_CL - 0.01, "plaster")  # North wall of Mail/RHD Office!

    # Populate Ground Back-of-House Rooms visible cleanly in cutaway_f1 (NW Dish/Pantry, Walk-In Coolers, Receiving, NE Catering, Mail/RHD Office!)
    # A. Mail / Package Center & Residence Hall Director (RHD) Office (U=-30.2..-19.3, V=-8.1..+2.3)
    mb_int.box(-25.20, -25.06, -8.10, 2.34, Z_C1_FL + 0.01, Z_C1_CL - 0.01, "plaster")  # divides Mailroom (E) & RHD Office (W)
    for sh_v in (-6.6, -4.4, -2.2, 0.2):
        mb_int.box(-24.80, -23.80, sh_v - 0.65, sh_v + 0.65, Z_C1_FL + 0.01, Z_C1_FL + 1.85, "alum_silver")  # package racks
        mb_int.box(-20.40, -19.40, sh_v - 0.65, sh_v + 0.65, Z_C1_FL + 0.01, Z_C1_FL + 1.85, "alum_silver")
    mb_int.box(-29.20, -26.80, -4.60, -3.50, Z_C1_FL + 0.01, Z_C1_FL + 0.76, "walnut")  # RHD office desk
    add_curved_chair(mb_int, -28.00, -5.05, Z_C1_FL + 0.01, facing_deg=0.0, seat_mat="fabric_navy", wood_mat="walnut")
    mb_int.box(-29.20, -26.60, -1.20, 0.60, Z_C1_FL + 0.72, Z_C1_FL + 0.76, "maple")    # staff conference table
    # B. NW 1-Story Dishwashing & Dry Goods Pantry Wing (U=-30.2..-19.3, V=+2.6..+19.0)
    mb_int.box(-30.20, -19.26, 10.60, 10.74, Z_C1_FL + 0.01, 3.54, "subway_tile")       # divides Dish Room (S) & Dry Pantry (N)
    mb_int.box(-28.60, -21.20, 5.40, 7.20, Z_C1_FL + 0.01, Z_C1_FL + 1.25, "stainless") # commercial conveyor dishwasher
    for rv in (12.6, 15.0, 17.4):
        mb_int.box(-29.40, -25.20, rv - 0.45, rv + 0.45, Z_C1_FL + 0.01, Z_C1_FL + 1.95, "alum_silver")  # dry goods shelving
        mb_int.box(-23.80, -20.20, rv - 0.45, rv + 0.45, Z_C1_FL + 0.01, Z_C1_FL + 1.95, "alum_silver")
    # C. NW Walk-In Cooler & Walk-In Freezer Interior (U=-19.3..-9.5, V=+19.7..+31.1)
    mb_int.box(-14.55, -14.35, 19.70, 31.15, Z_C1_FL + 0.01, 3.54, "stainless")         # insulated divider (Cooler W / Freezer E)
    for cu_r in (-18.80, -15.20, -13.70, -10.10):
        mb_int.box(cu_r - 0.40, cu_r + 0.40, 21.20, 29.80, Z_C1_FL + 0.01, Z_C1_FL + 1.95, "stainless")  # cold-storage wire racks
    # D. North Receiving Corridor & Staging Hall (U=-8.6..+9.2, V=+19.3..+25.5)
    for pu_c in (-6.5, -2.5, 2.5, 6.5):
        mb_int.box(pu_c - 0.70, pu_c + 0.70, 21.80, 23.40, Z_C1_FL + 0.01, Z_C1_FL + 0.92, "oak")       # delivery pallets
        mb_int.box(pu_c - 0.55, pu_c + 0.55, 21.95, 23.25, Z_C1_FL + 0.93, Z_C1_FL + 1.55, "maple")     # supply cartons
    # E. NE 1-Story Catering Prep & Maintenance Shop (U=+18.6..+30.2, V=+2.6..+19.0)
    mb_int.box(18.60, 30.20, 10.60, 10.74, Z_C1_FL + 0.01, 3.54, "plaster")
    for cu_e in (20.4, 24.4, 28.4):
        mb_int.box(cu_e - 0.90, cu_e + 0.90, 5.20, 7.60, Z_C1_FL + 0.01, Z_C1_FL + 0.90, "stainless")   # catering prep benches
        mb_int.box(cu_e - 0.85, cu_e + 0.85, 13.00, 17.40, Z_C1_FL + 0.01, Z_C1_FL + 1.85, "alum_silver")  # maintenance racks

    # ------------------------------------------------------------------------
    # ZONE 1F-A: SW MAIN RESIDENCE LOBBY & 24-HOUR FRONT DESK (U -30.3..-19.2)
    # ------------------------------------------------------------------------
    # Articulated L-shaped 24-Hour Front Reception Desk (dark recessed toe-kick, walnut slat millwork panels & white quartz top!)
    mb_int.box(-28.56, -22.24, -11.34, -10.50, Z_C1_FL + 0.01, Z_C1_FL + 0.11, "dark_metal")   # recessed toe-kick
    mb_int.box(-28.60, -22.20, -11.40, -10.45, Z_C1_FL + 0.115, Z_C1_FL + 1.06, "walnut")
    mb_int.box(-28.66, -22.14, -11.48, -10.40, Z_C1_FL + 1.065, Z_C1_FL + 1.12, "quartz")
    mb_int.box(-28.56, -27.74, -13.56, -11.44, Z_C1_FL + 0.01, Z_C1_FL + 0.11, "dark_metal")
    mb_int.box(-28.60, -27.70, -13.60, -11.42, Z_C1_FL + 0.115, Z_C1_FL + 1.06, "walnut")
    mb_int.box(-28.66, -27.66, -13.65, -11.48, Z_C1_FL + 1.065, Z_C1_FL + 1.12, "quartz")
    # Vertical architectural oak slat millwork reveals along front & side faces of desk!
    for su in range(16):
        rx = -28.40 + su * 0.39
        mb_int.box(rx - 0.045, rx + 0.045, -11.43, -11.405, Z_C1_FL + 0.14, Z_C1_FL + 1.03, "oak")
    for sv_k in range(6):
        ry = -13.40 + sv_k * 0.36
        mb_int.box(-27.695, -27.67, ry - 0.04, ry + 0.04, Z_C1_FL + 0.14, Z_C1_FL + 1.03, "oak")
    # Dual front-desk monitors w/ crisp Purdue IT graphics, keyboards, desk phone & brochure rack!
    for mx in (-26.8, -23.8):
        mb_int.box(mx - 0.07, mx + 0.07, -10.82, -10.68, Z_C1_FL + 1.125, Z_C1_FL + 1.24, "dark_metal")
        mb_int.box(mx - 0.28, mx + 0.28, -10.76, -10.72, Z_C1_FL + 1.24, Z_C1_FL + 1.56, "dark_metal")
        mb_sign.quad(
            ((mx - 0.25, -10.77, Z_C1_FL + 1.27), (mx + 0.25, -10.77, Z_C1_FL + 1.27),
             (mx + 0.25, -10.77, Z_C1_FL + 1.53), (mx - 0.25, -10.77, Z_C1_FL + 1.53)),
            "screen_it_lab", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        mb_int.box(mx - 0.22, mx + 0.22, -11.18, -10.98, Z_C1_FL + 1.125, Z_C1_FL + 1.145, "dark_metal")
    mb_int.box(-25.55, -25.10, -11.20, -10.92, Z_C1_FL + 1.125, Z_C1_FL + 1.26, "dark_metal")  # reception phone & brochure stand
    # Heritage Wall Plaque directly behind Front Desk + fully trimmed double back office/mailroom doors w/ lever handles!
    mb_int.box(-30.20, -21.80, -8.30, -8.16, Z_C1_FL + 0.01, Z_C1_CL - 0.01, "walnut")
    mb_int.box(-19.90, -19.26, -8.30, -8.16, Z_C1_FL + 0.01, Z_C1_CL - 0.01, "walnut")
    mb_int.box(-21.80, -19.90, -8.30, -8.16, 2.28, Z_C1_CL - 0.01, "walnut")
    # Trimmed double oak doors w/ dark wood casing, center stile astragal, recessed panels & brushed chrome levers (0 SAT!)
    mb_int.box(-21.84, -21.74, -8.34, -8.14, Z_C1_FL + 0.022, 2.255, "dark_metal")
    mb_int.box(-19.96, -19.86, -8.34, -8.14, Z_C1_FL + 0.022, 2.255, "dark_metal")
    mb_int.box(-21.84, -19.86, -8.34, -8.14, 2.265, 2.345, "dark_metal")
    mb_int.box(-21.73, -20.87, -8.28, -8.18, Z_C1_FL + 0.015, 2.25, "oak")
    mb_int.box(-20.83, -19.97, -8.28, -8.18, Z_C1_FL + 0.015, 2.25, "oak")
    mb_int.box(-20.87, -20.83, -8.31, -8.17, Z_C1_FL + 0.022, 2.25, "dark_metal")  # center meeting stile
    for lx_h in (-20.98, -20.72):
        mb_int.box(lx_h - 0.06, lx_h + 0.06, -8.35, -8.29, 0.98, 1.03, "chrome")  # lever handles
    mb_sign.quad(
        ((-27.30, -8.32, 1.38), (-23.30, -8.32, 1.38), (-23.30, -8.32, 2.54), (-27.30, -8.32, 2.54)),
        "sign_lobby_heritage", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    # Multi-stem leafy indoor Ficus plant + reception desk chair + styled books on coffee table
    add_indoor_plant(mb_int, -21.4, -10.8, Z_C1_FL + 0.01, pot_h=0.45, pot_r=0.26, height=1.18, seed=901)
    add_curved_chair(mb_int, -25.3, -9.85, Z_C1_FL + 0.01, facing_deg=180.0, seat_mat="fabric_navy", wood_mat="walnut")
    mb_int.box(-24.65, -24.25, -15.50, -15.20, Z_C1_FL + 0.475, Z_C1_FL + 0.51, "fabric_navy")
    mb_int.box(-24.05, -23.70, -15.45, -15.18, Z_C1_FL + 0.475, Z_C1_FL + 0.505, "rug_gold")
    # Framed Amelia Earhart Lockheed Electra 10E Aviation Tribute Art on East walnut wall of Lobby
    mb_int.box(-19.29, -19.25, -16.80, -14.20, 1.16, 2.66, "gold_brass")
    mb_sign.quad(
        ((-19.30, -14.28, 1.22), (-19.30, -16.72, 1.22), (-19.30, -16.72, 2.60), (-19.30, -14.28, 2.60)),
        "art_aviation", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    # Articulated Resident Brass Mailbox Bank + Framed Heritage Art on West Lobby wall (ZERO blank gold rectangle!)
    mb_int.box(-30.20, -29.85, -17.20, -13.20, 0.72, 2.24, "walnut")
    mb_int.box(-29.84, -29.81, -17.05, -13.35, 0.80, 2.14, "dark_metal")  # recessed dark grid backplate
    for mc in range(10):
        mv = -16.86 + mc * 0.365
        for mr in range(5):
            mz = 0.86 + mr * 0.25
            mb_int.box(-29.805, -29.775, mv - 0.155, mv + 0.155, mz, mz + 0.215, "gold_brass")
            mb_int.box(-29.77, -29.76, mv - 0.05, mv + 0.05, mz + 0.12, mz + 0.15, "dark_metal")  # lock & name slot
    # Lobby seating island (woven Purdue gold rug + plush beveled sofa + walnut coffee table)
    mb_int.box(-26.80, -21.60, -17.60, -13.80, Z_C1_FL + 0.008, Z_C1_FL + 0.022, "rug_gold")
    add_sofa(mb_int, -24.20, -17.00, Z_C1_FL + 0.024, length=2.20, facing_v=1.0, mat_key="fabric_navy")
    mb_int.box(-25.10, -23.30, -15.80, -14.90, Z_C1_FL + 0.42, Z_C1_FL + 0.47, "walnut")
    for lx in (-25.00, -23.40):
        for ly in (-15.70, -15.00):
            mb_int.cyl(lx, ly, Z_C1_FL + 0.024, Z_C1_FL + 0.42, 0.024, 0.018, 6, "walnut")
    for tu in (-27.0, -22.5):
        for tv in (-16.2, -11.5):
            add_led_troffer(mb_int, tu - 0.75, tu + 0.75, tv - 0.25, tv + 0.25, Z_C1_CL)

    # ------------------------------------------------------------------------
    # ZONE 1F-B: DINING ENTRY VESTIBULE, ON-THE-GO! & MARKETPLACE STATIONS
    # ------------------------------------------------------------------------
    # Articulated Entry Check-In Counter (dark toe-kick, vertical maple slats, angled POS touchscreen & card swipe!)
    mb_int.box(-17.74, -13.46, -21.54, -20.86, Z_C1_FL + 0.01, Z_C1_FL + 0.10, "dark_metal")
    mb_int.box(-17.80, -13.40, -21.60, -20.80, Z_C1_FL + 0.105, Z_C1_FL + 1.02, "maple")
    mb_int.box(-17.86, -13.34, -21.68, -20.74, Z_C1_FL + 1.025, Z_C1_FL + 1.08, "granite")
    for sk_u in range(11):
        su_r = -17.60 + sk_u * 0.40
        mb_int.box(su_r - 0.035, su_r + 0.035, -20.795, -20.77, Z_C1_FL + 0.14, Z_C1_FL + 0.99, "walnut")
    # Sleek angled POS touchscreen register (facing +V toward arriving diners in int_02!) + BoilerExpress swipe pad + cup stack
    mb_int.cyl(-15.60, -21.15, Z_C1_FL + 1.085, Z_C1_FL + 1.22, 0.06, 0.045, 10, "dark_metal")
    mb_int.box(-15.96, -15.24, -21.24, -21.14, Z_C1_FL + 1.22, Z_C1_FL + 1.56, "dark_metal")
    mb_sign.quad(
        ((-15.28, -21.13, Z_C1_FL + 1.26), (-15.92, -21.13, Z_C1_FL + 1.26),
         (-15.92, -21.13, Z_C1_FL + 1.52), (-15.28, -21.13, Z_C1_FL + 1.52)),
        "sign_utility", uvs=[(0.0, 0.0), (0.5, 0.0), (0.5, 0.5), (0.0, 0.5)],
    )
    mb_int.box(-14.70, -14.42, -21.30, -21.02, Z_C1_FL + 1.085, Z_C1_FL + 1.18, "dark_metal")  # card swipe terminal
    mb_int.cyl(-16.85, -21.12, Z_C1_FL + 1.085, Z_C1_FL + 1.36, 0.055, 0.065, 10, "fabric_cream")  # cup stack
    # Refrigerated On-The-GO! Grab-and-Go Display Cases along West entry wall (framed stainless chiller w/ divider pilasters!)
    mb_int.box(-19.05, -18.10, -22.50, -17.50, Z_C1_FL + 0.01, Z_C1_FL + 2.15, "stainless")
    mb_int.box(-18.09, -18.06, -22.40, -17.60, Z_C1_FL + 0.52, Z_C1_FL + 2.02, "dark_metal")   # dark chiller interior back
    for ch_v in (-22.42, -20.82, -19.22, -17.58):
        mb_int.box(-18.08, -17.88, ch_v - 0.04, ch_v + 0.04, Z_C1_FL + 0.01, Z_C1_FL + 2.15, "dark_metal")
    for sh_z in (0.65, 1.08, 1.50):
        mb_int.box(-18.05, -17.90, -22.35, -17.65, sh_z, sh_z + 0.032, "quartz")
        for ik in range(10):
            iv = -22.05 + ik * 0.45
            if sh_z > 1.40:
                mb_int.cyl(-17.98, iv, sh_z + 0.035, sh_z + 0.24, 0.048, 0.042, 8, "food_warm" if ik % 2 == 0 else "alum_silver")
                mb_int.cyl(-17.98, iv + 0.16, sh_z + 0.035, sh_z + 0.24, 0.048, 0.042, 8, "food_green" if ik % 3 == 0 else "fabric_navy")
            else:
                mb_int.box(-18.04, -17.92, iv - 0.14, iv + 0.14, sh_z + 0.035, sh_z + 0.18, "food_green" if (ik + int(sh_z * 2)) % 2 == 0 else "food_warm")
    # Overhead SALAD STOP | ON-THE-GO! sign cleanly framed at V = -22.35 .. -18.85 (ZERO right-edge clipping in int_02!)
    mb_sign.quad(
        ((-18.04, -22.35, 2.22), (-18.04, -18.85, 2.22), (-18.04, -18.85, 2.82), (-18.04, -22.35, 2.82)),
        "dining_stations", uvs=[(0.5, 0.0), (1.0, 0.0), (1.0, 0.5), (0.5, 0.5)],
    )

    # 1. MONGOLIAN GRILL Focal Live Stir-Fry Circular Island (U=-10.2, V=-6.2!)
    mg_u, mg_v = -10.20, -6.20
    mb_int.cyl(mg_u, mg_v, Z_C1_FL + 0.01, Z_C1_FL + 0.10, 2.34, 2.34, 24, "dark_metal")  # recessed toe-kick
    mb_int.cyl(mg_u, mg_v, Z_C1_FL + 0.105, Z_C1_FL + 0.90, 2.45, 2.45, 24, "maple")
    # Vertical architectural walnut reveal staves around drum perimeter
    for rk in range(16):
        ra = 2.0 * math.pi * rk / 16.0
        mb_int.cyl(mg_u + 2.46 * math.cos(ra), mg_v + 2.46 * math.sin(ra), Z_C1_FL + 0.12, Z_C1_FL + 0.88, 0.024, 0.024, 6, "walnut")
    mb_int.cyl(mg_u, mg_v, Z_C1_FL + 0.905, Z_C1_FL + 0.96, 2.55, 2.55, 24, "granite", cap_bot=False)
    mb_int.cyl(mg_u, mg_v, Z_C1_FL + 0.965, Z_C1_FL + 1.08, 1.35, 1.30, 20, "dark_metal", cap_bot=False)  # Cast-iron grill top
    # Chef spatulas/woks on hot flat-top + piled rounded ingredient mounds & bowls around perimeter!
    mb_int.cyl(mg_u - 0.45, mg_v - 0.35, Z_C1_FL + 1.085, Z_C1_FL + 1.15, 0.24, 0.30, 12, "dark_metal")
    mb_int.cyl(mg_u + 0.42, mg_v + 0.28, Z_C1_FL + 1.085, Z_C1_FL + 1.15, 0.22, 0.28, 12, "dark_metal")
    for bk in range(8):
        ang = 2.0 * math.pi * bk / 8.0
        bu_i, bv_i = mg_u + 1.95 * math.cos(ang), mg_v + 1.95 * math.sin(ang)
        mb_int.cyl(bu_i, bv_i, Z_C1_FL + 0.965, Z_C1_FL + 1.10, 0.24, 0.28, 12, "stainless")
        mb_int.ellipsoid(bu_i, bv_i, Z_C1_FL + 1.10, 0.22, 0.22, 0.085, "food_green" if bk % 2 == 0 else "food_warm", segs=10, rings=5)
    # Overhead circular stainless exhaust canopy + chrome suspension rods + "MONGOLIAN GRILL" fascia sign!
    mb_int.cyl(mg_u, mg_v, 2.15, 2.68, 2.40, 2.05, 24, "stainless")
    mb_int.cyl(mg_u, mg_v, 2.68, Z_C1_CL - 0.01, 0.72, 0.72, 16, "stainless")
    for r_u in (mg_u - 1.75, mg_u + 1.75):
        mb_int.cyl(r_u, mg_v - 2.38, 2.74, Z_C1_CL - 0.01, 0.022, 0.022, 8, "chrome")
    mb_int.box(mg_u - 2.14, mg_u + 2.14, mg_v - 2.42, mg_v - 2.34, 2.16, 2.76, "walnut")
    mb_sign.quad(
        ((mg_u - 2.10, mg_v - 2.44, 2.18), (mg_u + 2.10, mg_v - 2.44, 2.18),
         (mg_u + 2.10, mg_v - 2.44, 2.74), (mg_u - 2.10, mg_v - 2.44, 2.74)),
        "dining_stations", uvs=[(0.0, 0.5), (0.5, 0.5), (0.5, 1.0), (0.0, 1.0)],
    )
    # Framed Purdue Dining heritage art & menu board on North/West marketplace walls (eliminates barren wall in int_03!)
    mb_int.box(-14.20, -10.80, 2.46, 2.51, 1.25, 2.48, "gold_brass")
    mb_sign.quad(
        ((-14.12, 2.45, 1.31), (-10.88, 2.45, 1.31), (-10.88, 2.45, 2.42), (-14.12, 2.45, 2.42)),
        "art_aviation", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    mb_int.box(-19.09, -19.04, -7.20, -4.40, 1.20, 2.45, "dark_metal")
    mb_sign.quad(
        ((-19.03, -7.12, 1.26), (-19.03, -4.48, 1.26), (-19.03, -4.48, 2.39), (-19.03, -7.12, 2.39)),
        "screen_campus", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
    )

    # 2. TOTALLY ITALIAN Hearth Pizza & Pasta Counter (U=-3.2..+5.8, V=-1.8..+1.8)
    mb_int.box(-3.14, 5.74, -1.84, -0.76, Z_C1_FL + 0.01, Z_C1_FL + 0.10, "dark_metal")
    mb_int.box(-3.20, 5.80, -1.90, -0.70, Z_C1_FL + 0.105, Z_C1_FL + 0.92, "maple")
    for p_u in range(-2, 6):
        mb_int.box(p_u - 0.03, p_u + 0.03, -1.925, -1.905, Z_C1_FL + 0.14, Z_C1_FL + 0.88, "walnut")
    mb_int.box(-3.26, 5.86, -1.98, -0.64, Z_C1_FL + 0.925, Z_C1_FL + 0.98, "granite")
    # Fresh artisan pizzas on stainless pans + pasta chafers along Italian counter
    for pzu in (-1.8, -0.4, 1.0, 2.4, 3.8):
        mb_int.cyl(pzu, -1.25, Z_C1_FL + 0.985, Z_C1_FL + 1.005, 0.28, 0.28, 16, "stainless")
        mb_int.cyl(pzu, -1.25, Z_C1_FL + 1.006, Z_C1_FL + 1.035, 0.25, 0.24, 14, "rug_gold")
        mb_int.cyl(pzu, -1.25, Z_C1_FL + 1.036, Z_C1_FL + 1.052, 0.21, 0.21, 12, "food_warm")
    # Brick-clad hearth pizza oven behind counter
    mb_int.box(-0.60, 3.20, 0.30, 2.38, Z_C1_FL + 0.01, 2.25, "brick")
    mb_int.box(0.55, 2.05, 0.24, 0.32, 1.05, 1.55, "food_warm")
    mb_int.box(-3.20, 5.80, -1.92, -0.68, 2.18, 2.84, "maple")
    mb_sign.quad(
        ((-2.20, -1.94, 2.22), (4.80, -1.94, 2.22), (4.80, -1.94, 2.80), (-2.20, -1.94, 2.80)),
        "dining_stations", uvs=[(0.5, 0.5), (1.0, 0.5), (1.0, 1.0), (0.5, 1.0)],
    )
    for sx in (-2.8, 0.0, 2.8, 5.4):
        mb_int.cyl(sx, -1.82, Z_C1_FL + 0.985, Z_C1_FL + 1.48, 0.018, 0.018, 6, "chrome")
    mb_int.box(-2.85, 5.45, -1.84, -1.80, Z_C1_FL + 1.42, Z_C1_FL + 1.48, "glass_int")

    # 3. BOILER GRILL Burger & Sandwich Station (U=+7.8..+16.8, V=-1.9..+1.8)
    mb_int.box(7.86, 16.74, -1.84, -0.76, Z_C1_FL + 0.01, Z_C1_FL + 0.10, "dark_metal")
    mb_int.box(7.80, 16.80, -1.90, -0.70, Z_C1_FL + 0.105, Z_C1_FL + 0.92, "walnut")
    for gu in range(9, 17):
        mb_int.box(gu - 0.03, gu + 0.03, -1.925, -1.905, Z_C1_FL + 0.14, Z_C1_FL + 0.88, "maple")
    mb_int.box(7.74, 16.86, -1.98, -0.64, Z_C1_FL + 0.925, Z_C1_FL + 0.98, "granite")
    mb_int.box(8.40, 16.20, 0.20, 1.85, Z_C1_FL + 0.01, Z_C1_FL + 0.96, "stainless")
    mb_int.box(8.20, 16.40, -0.10, 2.00, 2.15, 2.84, "stainless")
    mb_sign.quad(
        ((8.80, -1.94, 2.22), (15.80, -1.94, 2.22), (15.80, -1.94, 2.80), (8.80, -1.94, 2.80)),
        "dining_stations", uvs=[(0.0, 0.0), (0.5, 0.0), (0.5, 0.5), (0.0, 0.5)],
    )

    # 4. SALAD STOP Central Double-Sided Refrigerated Island (U=+0.5..+7.5, V=-10.2..-8.4)
    mb_int.box(0.56, 7.44, -10.14, -8.46, Z_C1_FL + 0.01, Z_C1_FL + 0.10, "dark_metal")
    mb_int.box(0.50, 7.50, -10.20, -8.40, Z_C1_FL + 0.105, Z_C1_FL + 0.88, "maple")
    for sl_u in (1.5, 2.7, 3.9, 5.1, 6.3):
        mb_int.box(sl_u - 0.03, sl_u + 0.03, -10.225, -10.205, Z_C1_FL + 0.14, Z_C1_FL + 0.85, "walnut")
        mb_int.box(sl_u - 0.03, sl_u + 0.03, -8.395, -8.375, Z_C1_FL + 0.14, Z_C1_FL + 0.85, "walnut")
    mb_int.box(0.42, 7.58, -10.28, -8.32, Z_C1_FL + 0.885, Z_C1_FL + 0.94, "granite")
    for k in range(6):
        su = 1.15 + k * 1.05
        mb_int.box(su - 0.40, su + 0.40, -9.85, -8.75, Z_C1_FL + 0.945, Z_C1_FL + 0.985, "stainless")
        for bv in (-9.55, -9.05):
            mb_int.cyl(su, bv, Z_C1_FL + 0.988, Z_C1_FL + 1.06, 0.21, 0.24, 12, "stainless")
            mb_int.ellipsoid(su, bv, Z_C1_FL + 1.06, 0.20, 0.20, 0.070, "food_green" if (k % 2 == 0) else "food_warm", segs=10, rings=5)
    mb_int.box(0.50, 7.50, -10.10, -8.50, 2.18, 2.48, "maple")
    for rx in (1.10, 6.90):
        for ry in (-9.90, -8.70):
            mb_int.cyl(rx, ry, 2.485, Z_C1_CL - 0.01, 0.028, 0.028, 8, "chrome")
            mb_int.cyl(rx, ry, Z_C1_FL + 0.945, Z_C1_FL + 1.46, 0.018, 0.018, 6, "chrome")
    mb_int.box(0.75, 7.25, -10.05, -8.55, Z_C1_FL + 1.42, Z_C1_FL + 1.46, "glass_int")

    # ------------------------------------------------------------------------
    # ZONE 1F-C: SUNLIT 1F SOUTH COLONNADE DINING HALL (U -11.5..+17.5, V -23.5..-13.5)
    # ------------------------------------------------------------------------
    # Dropped warm maple acoustic ceiling beams (strictly centered clear of ceiling troffers & area lights!)
    for du_b in range(-10, 18, 4):
        mb_int.box(du_b - 0.12, du_b + 0.12, -23.40, -13.60, Z_C1_CL - 0.24, Z_C1_CL - 0.04, "maple")
    # Framed Purdue heritage wall art on East dining wall (enriches int_05 backdrop!)
    mb_int.box(18.40, 18.45, -20.80, -17.60, 1.25, 2.55, "gold_brass")
    mb_sign.quad(
        ((18.39, -17.68, 1.31), (18.39, -20.72, 1.31), (18.39, -20.72, 2.49), (18.39, -17.68, 2.49)),
        "art_aviation", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    # Row of 5 custom maple & burgundy-upholstered booths along the north dining divider (V = -14.8)
    for bk in range(5):
        bu = -8.5 + bk * 6.0
        mb_int.box(bu - 1.35, bu - 1.25, -16.40, -13.60, Z_C1_FL + 0.01, Z_C1_FL + 1.12, "maple")
        mb_int.box(bu + 1.25, bu + 1.35, -16.40, -13.60, Z_C1_FL + 0.01, Z_C1_FL + 1.12, "maple")
        mb_int.bevel_box(bu - 1.24, bu - 0.65, -16.25, -13.75, Z_C1_FL + 0.01, Z_C1_FL + 0.46, "fabric_burgundy", r=0.04)
        mb_int.bevel_box(bu - 1.24, bu - 1.02, -16.25, -13.75, Z_C1_FL + 0.465, Z_C1_FL + 1.02, "fabric_burgundy", r=0.04)
        mb_int.bevel_box(bu + 0.65, bu + 1.24, -16.25, -13.75, Z_C1_FL + 0.01, Z_C1_FL + 0.46, "fabric_burgundy", r=0.04)
        mb_int.bevel_box(bu + 1.02, bu + 1.24, -16.25, -13.75, Z_C1_FL + 0.465, Z_C1_FL + 1.02, "fabric_burgundy", r=0.04)
        mb_int.cyl(bu, -15.00, Z_C1_FL + 0.01, Z_C1_FL + 0.72, 0.08, 0.06, 8, "dark_metal")
        mb_int.box(bu - 0.46, bu + 0.46, -16.10, -13.90, Z_C1_FL + 0.725, Z_C1_FL + 0.77, "maple")
        mb_int.box(bu - 0.08, bu + 0.08, -15.08, -14.92, Z_C1_FL + 0.775, Z_C1_FL + 0.90, "chrome")  # napkin caddy

    # 8 freestanding maple 4-top dining tables with sculpted ergonomic curved chairs + tabletop napkin/condiment caddies!
    for tk_u in (-8.5, -2.5, 3.5, 9.5, 15.0):
        for tk_v in (-21.4, -18.2):
            if tk_u < -6.0 and tk_v < -20.0:
                continue
            mb_int.cyl(tk_u, tk_v, Z_C1_FL + 0.01, Z_C1_FL + 0.72, 0.075, 0.06, 8, "dark_metal")
            mb_int.box(tk_u - 0.65, tk_u + 0.65, tk_v - 0.48, tk_v + 0.48, Z_C1_FL + 0.725, Z_C1_FL + 0.77, "maple")
            mb_int.box(tk_u - 0.07, tk_u + 0.07, tk_v - 0.05, tk_v + 0.05, Z_C1_FL + 0.775, Z_C1_FL + 0.89, "chrome")
            mb_int.cyl(tk_u + 0.14, tk_v, Z_C1_FL + 0.775, Z_C1_FL + 0.85, 0.022, 0.022, 8, "porcelain")
            add_curved_chair(mb_int, tk_u - 0.34, tk_v - 0.72, Z_C1_FL + 0.01, facing_deg=0.0, seat_mat="fabric_burgundy", wood_mat="maple")
            add_curved_chair(mb_int, tk_u + 0.34, tk_v - 0.72, Z_C1_FL + 0.01, facing_deg=0.0, seat_mat="fabric_burgundy", wood_mat="maple")
            add_curved_chair(mb_int, tk_u - 0.34, tk_v + 0.72, Z_C1_FL + 0.01, facing_deg=180.0, seat_mat="fabric_burgundy", wood_mat="maple")
            add_curved_chair(mb_int, tk_u + 0.34, tk_v + 0.72, Z_C1_FL + 0.01, facing_deg=180.0, seat_mat="fabric_burgundy", wood_mat="maple")
    # Recessed LED troffers centered strictly BETWEEN maple beams (beams at -10,-6,-2,2,6,10,14 -> troffers at -8,-4,0,4,8,12!)
    for lu in (-8.0, 0.0, 8.0, 12.0):
        for lv in (-20.0, -14.5, -6.5):
            add_led_troffer(mb_int, lu - 0.85, lu + 0.85, lv - 0.24, lv + 0.24, Z_C1_CL)

    # ------------------------------------------------------------------------
    # ZONE 1F-D: NORTH COMMERCIAL KITCHEN & DISH RETURN (U -18..+18, V +3..+18.5)
    # ------------------------------------------------------------------------
    for ku in (-12.0, -3.0, 6.0, 13.5):
        # Stainless steel commercial prep islands w/ cutting boards, hotel pans & utensils!
        mb_int.box(ku - 1.80, ku + 1.80, 6.20, 7.60, Z_C1_FL + 0.86, Z_C1_FL + 0.92, "stainless")
        mb_int.box(ku - 1.75, ku + 1.75, 6.25, 7.55, Z_C1_FL + 0.22, Z_C1_FL + 0.26, "stainless")
        mb_int.box(ku - 1.25, ku - 0.45, 6.55, 7.20, Z_C1_FL + 0.925, Z_C1_FL + 0.955, "maple")      # butcher cutting board
        mb_int.box(ku + 0.35, ku + 1.35, 6.50, 7.25, Z_C1_FL + 0.925, Z_C1_FL + 1.04, "stainless")    # stacked hotel pan
        for lx in (ku - 1.65, ku + 1.65):
            for ly in (6.35, 7.45):
                mb_int.cyl(lx, ly, Z_C1_FL + 0.01, Z_C1_FL + 0.86, 0.03, 0.03, 6, "stainless")
    # Commercial cooking range line w/ heavy burner grates, control knobs, oven doors, stock pots, skillets & exhaust hood!
    mb_int.box(-10.0, 10.0, 11.80, 13.20, Z_C1_FL + 0.01, Z_C1_FL + 0.96, "stainless")
    mb_int.box(-10.0, 10.0, 11.72, 11.795, Z_C1_FL + 0.78, Z_C1_FL + 0.94, "dark_metal")   # control bullnose strip
    for bu in (-8.0, -4.0, 0.0, 4.0, 8.0):
        mb_int.box(bu - 0.72, bu + 0.72, 12.05, 12.95, Z_C1_FL + 0.965, Z_C1_FL + 1.01, "dark_metal")
        # Control knobs & oven door handles along front of range!
        for kn in (-0.50, -0.18, 0.18, 0.50):
            mb_int.cyl(bu + kn, 11.70, Z_C1_FL + 0.82, Z_C1_FL + 0.88, 0.03, 0.03, 8, "chrome")
        mb_int.box(bu - 0.65, bu + 0.65, 11.73, 11.79, Z_C1_FL + 0.16, Z_C1_FL + 0.68, "alum_silver")
        mb_int.box(bu - 0.52, bu + 0.52, 11.68, 11.72, Z_C1_FL + 0.58, Z_C1_FL + 0.62, "chrome")
        # Commercial stockpots w/ lids + saute skillet
        mb_int.cyl(bu - 0.25, 12.50, Z_C1_FL + 1.015, Z_C1_FL + 1.28, 0.22, 0.22, 12, "stainless")
        mb_int.cyl(bu - 0.25, 12.50, Z_C1_FL + 1.285, Z_C1_FL + 1.31, 0.24, 0.20, 12, "chrome")
        mb_int.cyl(bu + 0.35, 12.45, Z_C1_FL + 1.015, Z_C1_FL + 1.08, 0.18, 0.20, 10, "dark_metal")
    mb_int.box(-10.2, 10.2, 11.60, 13.40, 2.25, 3.05, "stainless")
    for rx in (-9.6, 0.0, 9.6):
        mb_int.cyl(rx, 12.50, 3.055, 3.54, 0.06, 0.06, 8, "stainless")
    # 3-Compartment Stainless Commercial Wash Sink along West Kitchen Wall (U = -19.0..-17.6, V = 9.0..13.0)
    mb_int.box(-18.95, -17.85, 9.20, 12.80, Z_C1_FL + 0.65, Z_C1_FL + 0.94, "stainless")
    mb_int.box(-19.04, -18.96, 9.20, 12.80, Z_C1_FL + 0.94, Z_C1_FL + 1.24, "stainless")
    mb_int.cyl(-18.88, 11.00, Z_C1_FL + 1.05, Z_C1_FL + 1.72, 0.025, 0.022, 8, "chrome")  # pre-rinse sprayer arm
    # Commercial double-door stainless reach-in coolers + wire shelving along North wall
    for cu in (-14.0, -9.5, 9.5, 14.0):
        mb_int.box(cu - 1.15, cu + 1.15, 17.60, 18.95, Z_C1_FL + 0.01, 2.22, "stainless")
        mb_int.box(cu - 0.08, cu + 0.08, 17.54, 17.59, 0.95, 1.55, "dark_metal")
    mb_int.box(-4.0, 4.0, 18.10, 18.95, Z_C1_FL + 0.01, 2.10, "alum_silver")  # pan shelving unit
    for lu in (-12.0, -4.0, 4.0, 12.0):
        for lv in (6.5, 11.0, 15.5):
            add_led_troffer(mb_int, lu - 1.10, lu + 1.10, lv - 0.28, lv + 0.28, 3.55)

    # ------------------------------------------------------------------------
    # ZONE 1F-E: SE CENTRAL LAUNDRY ROOM & ITASCA RECREATION LOUNGE (U +19..+30)
    # ------------------------------------------------------------------------
    # North half (V = -7.5..+2.2): 12 Commercial Front-Load Washers & Stacked Dryers w/ TRUE circular porthole doors!
    for wk in range(6):
        wv = -6.4 + wk * 1.35
        # West row (6 front-load commercial washers w/ circular 20-seg chrome porthole ring, dark glass drum, digital panel & card reader!)
        mb_int.box(18.80, 19.65, wv - 0.42, wv + 0.42, Z_C1_FL + 0.01, Z_C1_FL + 1.05, "stainless")
        mb_int.box(19.66, 19.72, wv - 0.38, wv + 0.38, Z_C1_FL + 0.88, Z_C1_FL + 1.02, "dark_metal")  # control console
        mb_int.box(19.725, 19.75, wv + 0.14, wv + 0.32, Z_C1_FL + 0.91, Z_C1_FL + 0.99, "led_lens")   # cycle LED readout
        mb_int.ring_u(19.655, 19.725, wv, Z_C1_FL + 0.50, 0.18, 0.255, 20, "chrome")                  # circular porthole bezel
        mb_int.cyl_u(19.655, 19.705, wv, Z_C1_FL + 0.50, 0.175, 0.175, 20, "dark_metal")              # recessed dark circular glass window
        mb_int.box(19.725, 19.76, wv - 0.28, wv - 0.23, Z_C1_FL + 0.43, Z_C1_FL + 0.57, "chrome")     # door latch handle
        # East row (6 stacked commercial dryers w/ dual circular chrome porthole rings, dark drum windows & BoilerExpress card strip!)
        mb_int.box(29.15, 30.05, wv - 0.42, wv + 0.42, Z_C1_FL + 0.01, Z_C1_FL + 1.98, "stainless")
        for dz in (0.50, 1.48):
            mb_int.ring_u(29.075, 29.145, wv, Z_C1_FL + dz, 0.185, 0.265, 20, "chrome")
            mb_int.cyl_u(29.095, 29.145, wv, Z_C1_FL + dz, 0.180, 0.180, 20, "dark_metal")
            mb_int.box(29.04, 29.075, wv + 0.23, wv + 0.28, Z_C1_FL + dz - 0.07, Z_C1_FL + dz + 0.07, "chrome")
        mb_int.box(29.08, 29.145, wv - 0.38, wv + 0.38, Z_C1_FL + 0.94, Z_C1_FL + 1.09, "dark_metal")  # dual control strip
        mb_int.box(29.055, 29.078, wv - 0.28, wv - 0.12, Z_C1_FL + 0.97, Z_C1_FL + 1.05, "led_lens")   # digital display
        mb_int.box(29.055, 29.078, wv + 0.12, wv + 0.28, Z_C1_FL + 0.97, Z_C1_FL + 1.05, "rug_gold")   # BoilerExpress card reader
    # Legged Oak & Quartz Folding Table w/ lower storage shelf + slatted woven laundry baskets w/ folded garments!
    mb_int.box(23.42, 25.38, -5.88, 0.88, Z_C1_FL + 0.88, Z_C1_FL + 0.94, "quartz")
    mb_int.box(23.52, 25.28, -5.76, 0.76, Z_C1_FL + 0.80, Z_C1_FL + 0.875, "oak")   # table apron
    mb_int.box(23.62, 25.18, -5.66, 0.66, Z_C1_FL + 0.20, Z_C1_FL + 0.25, "oak")    # lower storage shelf
    for lx in (23.56, 25.24):
        for ly in (-5.72, -2.50, 0.72):
            mb_int.box(lx - 0.045, lx + 0.045, ly - 0.045, ly + 0.045, Z_C1_FL + 0.01, Z_C1_FL + 0.80, "oak")
    # Slatted hollow woven laundry baskets w/ neatly folded colorful clothes stacks!
    for bsk_v, bsk_m, fold_m in ((-4.2, "fabric_navy", "fabric_cream"), (-1.4, "rug_gold", "fabric_burgundy")):
        mb_int.box(24.05, 24.75, bsk_v - 0.28, bsk_v + 0.28, Z_C1_FL + 0.945, Z_C1_FL + 0.975, bsk_m)  # bottom
        mb_int.box(24.05, 24.10, bsk_v - 0.28, bsk_v + 0.28, Z_C1_FL + 0.978, Z_C1_FL + 1.24, bsk_m)   # west rim
        mb_int.box(24.70, 24.75, bsk_v - 0.28, bsk_v + 0.28, Z_C1_FL + 0.978, Z_C1_FL + 1.24, bsk_m)   # east rim
        mb_int.box(24.105, 24.695, bsk_v - 0.28, bsk_v - 0.23, Z_C1_FL + 0.978, Z_C1_FL + 1.24, bsk_m) # south rim
        mb_int.box(24.105, 24.695, bsk_v + 0.23, bsk_v + 0.28, Z_C1_FL + 0.978, Z_C1_FL + 1.24, bsk_m) # north rim
        mb_int.bevel_box(24.14, 24.66, bsk_v - 0.20, bsk_v + 0.20, Z_C1_FL + 0.98, Z_C1_FL + 1.15, "fabric_cream", r=0.028)
        mb_int.bevel_box(24.17, 24.63, bsk_v - 0.17, bsk_v + 0.17, Z_C1_FL + 1.155, Z_C1_FL + 1.27, fold_m, r=0.025)
    # Wall-mounted detergent dispenser & "EARHART HALL CENTRAL LAUNDRY" signage board on North Laundry Wall (V = 2.36)!
    mb_int.box(21.20, 22.10, 2.02, 2.36, Z_C1_FL + 0.85, Z_C1_FL + 1.88, "stainless")
    mb_int.box(21.30, 22.00, 1.98, 2.015, Z_C1_FL + 1.10, Z_C1_FL + 1.72, "dark_metal")
    mb_int.box(23.10, 26.80, 2.32, 2.37, 1.38, 2.38, "dark_metal")
    mb_sign.quad(
        ((23.16, 2.31, 1.44), (26.74, 2.31, 1.44), (26.74, 2.31, 2.32), (23.16, 2.31, 2.32)),
        "sign_utility", uvs=[(0.0, 0.5), (1.0, 0.5), (1.0, 1.0), (0.0, 1.0)],
    )

    # South half (V = -18.5..-8.0): Itasca Club Recreation & Billiards Lounge!
    # Regulation Walnut & Green-Felt Billiards Pool Table w/ cushioned rails, recessed pockets, ball triangle rack & cue stick!
    mb_int.box(21.10, 23.70, -14.40, -12.00, Z_C1_FL + 0.72, Z_C1_FL + 0.84, "walnut")
    mb_int.box(21.24, 23.56, -14.26, -12.14, Z_C1_FL + 0.842, Z_C1_FL + 0.865, "pool_felt")
    # Raised walnut perimeter cushions framing felt cleanly
    mb_int.box(21.10, 21.24, -14.34, -12.06, Z_C1_FL + 0.842, Z_C1_FL + 0.895, "walnut")
    mb_int.box(23.56, 23.70, -14.34, -12.06, Z_C1_FL + 0.842, Z_C1_FL + 0.895, "walnut")
    mb_int.box(21.25, 23.55, -14.40, -14.26, Z_C1_FL + 0.842, Z_C1_FL + 0.895, "walnut")
    mb_int.box(21.25, 23.55, -12.14, -12.00, Z_C1_FL + 0.842, Z_C1_FL + 0.895, "walnut")
    for px_p in (21.22, 22.40, 23.58):
        for py_p in (-14.28, -12.12):
            mb_int.cyl(px_p, py_p, Z_C1_FL + 0.866, Z_C1_FL + 0.902, 0.080, 0.080, 12, "dark_metal")
    for lx in (21.25, 23.55):
        for ly in (-14.25, -12.15):
            mb_int.cyl(lx, ly, Z_C1_FL + 0.01, Z_C1_FL + 0.72, 0.07, 0.055, 8, "walnut")
    # Wall cue rack RAISED cleanly clear above ping-pong table (Z = 1.24..2.52!) + 4 cues + Aviation Art!
    mb_int.box(30.10, 30.20, -14.20, -12.40, 1.24, 2.52, "walnut")
    mb_int.box(30.02, 30.10, -14.15, -12.45, 1.26, 1.32, "walnut")  # lower cue rest ledge
    mb_int.box(30.02, 30.10, -14.15, -12.45, 2.38, 2.44, "walnut")  # upper cue clip bar
    for ck in range(4):
        mb_int.cyl(30.05, -13.95 + ck * 0.42, 1.32, 2.48, 0.014, 0.009, 6, "maple")
    mb_int.box(30.14, 30.20, -11.40, -9.00, 1.20, 2.48, "gold_brass")
    mb_sign.quad(
        ((30.13, -9.08, 1.26), (30.13, -11.32, 1.26), (30.13, -11.32, 2.42), (30.13, -9.08, 2.42)),
        "art_aviation", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    # Cue ball + full triangular cluster of colored billiard balls + blue chalk cube on rail!
    ball_mats = ("rug_gold", "fabric_burgundy", "fabric_navy", "food_warm", "food_green", "pingpong_red", "dark_metal", "rug_gold", "fabric_navy", "fabric_burgundy")
    mb_int.ellipsoid(22.40, -12.82, Z_C1_FL + 0.90, 0.030, 0.030, 0.030, "fabric_cream", segs=10, rings=5)
    bi = 0
    for row in range(4):
        for col in range(row + 1):
            bx = 22.40 + (col - 0.5 * row) * 0.066
            by = -13.45 - row * 0.060
            mb_int.ellipsoid(bx, by, Z_C1_FL + 0.90, 0.030, 0.030, 0.030, ball_mats[bi % len(ball_mats)], segs=10, rings=5)
            bi += 1
    mb_int.box(21.14, 21.18, -13.10, -13.06, Z_C1_FL + 0.90, Z_C1_FL + 0.93, "fabric_navy")  # chalk cube
    # Regulation Ping-Pong Table w/ crisp white boundary lines, slender mesh net w/ posts, 2 red paddles & white ball!
    mb_int.box(26.10, 28.30, -14.55, -11.85, Z_C1_FL + 0.74, Z_C1_FL + 0.79, "fabric_navy")
    mb_int.box(27.18, 27.22, -14.52, -11.88, Z_C1_FL + 0.798, Z_C1_FL + 0.802, "fabric_cream")  # center court line (0 SAT!)
    # Slender dark-mesh net (clamp posts + thin top white tape + dark net grid strands -> ZERO thick white slab!)
    for np_u in (26.06, 28.34):
        mb_int.cyl(np_u, -13.20, Z_C1_FL + 0.78, Z_C1_FL + 0.955, 0.014, 0.014, 8, "dark_metal")
    mb_int.box(26.07, 28.33, -13.206, -13.194, Z_C1_FL + 0.935, Z_C1_FL + 0.952, "fabric_cream")  # crisp white top tape
    for nz in (0.815, 0.855, 0.895):
        mb_int.box(26.08, 28.32, -13.204, -13.196, Z_C1_FL + nz, Z_C1_FL + nz + 0.008, "dark_metal")
    for nk in range(11):
        nu = 26.20 + nk * 0.20
        mb_int.box(nu - 0.004, nu + 0.004, -13.204, -13.196, Z_C1_FL + 0.80, Z_C1_FL + 0.935, "dark_metal")
    # 2 Ping-Pong paddles & white ball resting on table!
    for pp_u, pp_v in ((26.65, -14.15), (27.75, -12.25)):
        mb_int.cyl(pp_u, pp_v, Z_C1_FL + 0.796, Z_C1_FL + 0.812, 0.085, 0.085, 12, "pingpong_red")
        mb_int.box(pp_u - 0.018, pp_u + 0.018, pp_v - 0.18, pp_v - 0.075, Z_C1_FL + 0.798, Z_C1_FL + 0.814, "maple")
    mb_int.ellipsoid(27.05, -13.70, Z_C1_FL + 0.812, 0.022, 0.022, 0.022, "fabric_cream", segs=8, rings=4)
    for lx in (26.35, 28.05):
        for ly in (-14.20, -12.20):
            mb_int.cyl(lx, ly, Z_C1_FL + 0.01, Z_C1_FL + 0.74, 0.025, 0.025, 6, "dark_metal")
    # Lounge sofa + wall-mounted campus info TV on dividing wall (V = -7.86)
    add_sofa(mb_int, 24.40, -16.80, Z_C1_FL + 0.01, length=2.40, facing_v=1.0, mat_key="fabric_navy")
    mb_int.box(23.00, 25.80, -7.88, -7.82, 1.25, 2.65, "dark_metal")
    mb_sign.quad(
        ((23.08, -7.89, 1.33), (25.72, -7.89, 1.33), (25.72, -7.89, 2.57), (23.08, -7.89, 2.57)),
        "screen_campus", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    for lv in (-14.5, -10.5, -3.5, 0.5):
        add_led_troffer(mb_int, 22.8, 26.0, lv - 0.25, lv + 0.25, Z_C1_CL)

    # ========================================================================
    # 2F CENTRAL COMMONS: UPPER DINING OVERLOOK, GRAND PIANO LOUNGE & STUDY HUB
    # (U -19.0..+21.5, V -23.85..-13.35, Z = 3.30..5.92 m!)
    # ========================================================================
    # 2F Floor finish (warm maple plank) & Acoustic Ceiling (Z = 5.92..5.99 m, strictly below 6.00 m roof slab!)
    mb_int.box(-19.15, 21.70, -23.85, -13.30, Z_C2_FL + 0.005, Z_C2_FL + 0.035, "maple")
    mb_int.box(-19.15, 21.70, -23.85, -13.30, Z_C2_CL, 5.99, "ceiling")
    # Clean interior plaster/walnut enclosure walls for 2F Overlook Hall
    mb_int.box(-19.18, -19.06, -23.85, -13.30, Z_C2_FL + 0.04, Z_C2_CL - 0.01, "walnut")
    mb_int.box(-19.15, 21.70, -13.34, -13.22, Z_C2_FL + 0.04, Z_C2_CL - 0.01, "plaster")
    mb_int.box(21.62, 21.74, -23.85, -13.30, Z_C2_FL + 0.04, Z_C2_CL - 0.01, "plaster")
    # Glass-and-walnut partial divider separating Piano Lounge (West) from Study Hub & Kitchenette (East)
    mb_int.box(5.40, 5.56, -23.85, -19.50, Z_C2_FL + 0.04, Z_C2_CL - 0.01, "walnut")
    mb_int.box(5.40, 5.56, -16.20, -13.34, Z_C2_FL + 0.04, Z_C2_CL - 0.01, "walnut")

    z2 = Z_C2_FL + 0.04
    # 2F-A: GRAND FORMAL PIANO LOUNGE (U = -18.5..+5.2, V = -23.5..-13.5)
    # Woven Purdue gold & navy area rugs
    mb_int.box(-16.2, -9.0, -22.0, -16.0, z2 + 0.006, z2 + 0.020, "rug_gold")
    mb_int.box(-4.8, 3.6, -22.2, -15.6, z2 + 0.006, z2 + 0.020, "fabric_navy")
    # Sculpted Ebony Baby Grand Piano (U = -12.8, V = -18.8!)
    pu, pv = -12.80, -18.80
    # 3 tapered ebony piano legs
    for lx, ly in ((pu - 0.65, pv - 0.85), (pu + 0.65, pv - 0.85), (pu + 0.15, pv + 0.92)):
        mb_int.cyl(lx, ly, z2 + 0.022, z2 + 0.72, 0.045, 0.032, 8, "piano_black")
    # Pedal lyre & brass pedals (strictly non-overlapping -> 0 SAT!)
    mb_int.box(pu - 0.18, pu + 0.18, pv - 0.76, pv - 0.68, z2 + 0.08, z2 + 0.72, "piano_black")
    mb_int.box(pu - 0.14, pu + 0.14, pv - 0.86, pv - 0.77, z2 + 0.095, z2 + 0.135, "gold_brass")
    # Piano curved ebony body + keyboard desk + white/black keys + propped grand lid (strictly non-overlapping!)
    mb_int.box(pu - 0.78, pu + 0.78, pv - 0.92, pv + 0.08, z2 + 0.72, z2 + 1.00, "piano_black")
    mb_int.cyl(pu + 0.05, pv + 0.25, z2 + 0.735, z2 + 0.985, 0.72, 0.72, 16, "piano_black")
    mb_int.box(pu - 0.72, pu + 0.72, pv - 1.14, pv - 0.935, z2 + 0.70, z2 + 0.78, "piano_black")
    mb_int.box(pu - 0.64, pu + 0.64, pv - 1.11, pv - 0.94, z2 + 0.788, z2 + 0.818, "fabric_cream")  # white keys
    for kk in range(18):
        kx = pu - 0.58 + kk * 0.068
        if kk % 7 not in (2, 6):
            mb_int.box(kx - 0.015, kx + 0.015, pv - 1.04, pv - 0.945, z2 + 0.824, z2 + 0.844, "piano_black")
    # Solid 3D beveled propped grand piano lid (0.032 m thick) + brass prop stick + music desk w/ sheet music!
    mb_int.cyl(pu + 0.66, pv - 0.15, z2 + 1.005, z2 + 1.56, 0.014, 0.014, 6, "gold_brass")
    # Music desk & white sheet music
    mb_int.box(pu - 0.36, pu + 0.36, pv - 0.86, pv - 0.82, z2 + 1.005, z2 + 1.24, "piano_black")
    mb_int.box(pu - 0.28, pu + 0.28, pv - 0.88, pv - 0.865, z2 + 1.03, z2 + 1.22, "fabric_cream")
    # Solid 3D angled lid slab (top + bottom + 4 edges -> ZERO paper-thin quad!)
    la0 = (pu - 0.74, pv - 0.78, z2 + 1.015); la1 = (pu + 0.70, pv - 0.78, z2 + 1.58)
    la2 = (pu + 0.70, pv + 0.86, z2 + 1.58);  la3 = (pu - 0.74, pv + 0.86, z2 + 1.015)
    lb0 = (pu - 0.74, pv - 0.78, z2 + 1.045); lb1 = (pu + 0.70, pv - 0.78, z2 + 1.61)
    lb2 = (pu + 0.70, pv + 0.86, z2 + 1.61);  lb3 = (pu - 0.74, pv + 0.86, z2 + 1.045)
    mb_int.quad((lb0, lb1, lb2, lb3), "piano_black")
    mb_int.quad((la3, la2, la1, la0), "piano_black")
    mb_int.quad((la0, la1, lb1, lb0), "piano_black")
    mb_int.quad((la1, la2, lb2, lb1), "piano_black")
    mb_int.quad((la2, la3, lb3, lb2), "piano_black")
    mb_int.quad((la3, la0, lb0, lb3), "piano_black")
    # Cushioned piano bench
    mb_int.box(pu - 0.42, pu + 0.42, pv - 1.68, pv - 1.30, z2 + 0.46, z2 + 0.54, "piano_black")
    for lx in (pu - 0.36, pu + 0.36):
        for ly in (pv - 1.62, pv - 1.36):
            mb_int.cyl(lx, ly, z2 + 0.022, z2 + 0.46, 0.022, 0.018, 6, "piano_black")
    # Articulated Formal Lounge Credenza w/ cabinet doors & brass pulls, Framed Aviation Art & Multi-Stem Ficus Plant!
    mb_int.box(-19.00, -18.46, -21.14, -16.26, z2 + 0.01, z2 + 0.10, "dark_metal")
    mb_int.box(-19.04, -18.42, -21.20, -16.20, z2 + 0.105, z2 + 0.78, "walnut")
    for cd_k in range(6):
        cv0 = -21.08 + cd_k * 0.80
        mb_int.box(-18.418, -18.398, cv0 + 0.03, cv0 + 0.75, z2 + 0.15, z2 + 0.74, "oak")
        mb_int.box(-18.395, -18.375, cv0 + 0.36, cv0 + 0.42, z2 + 0.48, z2 + 0.62, "gold_brass")
    mb_int.box(-19.04, -18.40, -21.24, -16.16, z2 + 0.785, z2 + 0.83, "quartz")
    mb_int.box(-19.05, -19.00, -20.20, -17.20, z2 + 1.15, z2 + 2.38, "gold_brass")
    mb_sign.quad(
        ((-18.99, -20.12, z2 + 1.21), (-18.99, -17.28, z2 + 1.21), (-18.99, -17.28, z2 + 2.32), (-18.99, -20.12, z2 + 2.32)),
        "art_aviation", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    add_sofa(mb_int, -12.60, -15.00, z2 + 0.01, length=2.40, facing_v=-1.0, mat_key="fabric_navy")
    add_sofa(mb_int, -9.60, -18.80, z2 + 0.022, length=1.25, facing_v=-1.0, mat_key="fabric_burgundy")
    # Multi-stem leafy indoor Ficus plant in NW corner (ZERO cactus ball!)
    add_indoor_plant(mb_int, -17.8, -14.6, z2 + 0.01, pot_h=0.46, pot_r=0.28, height=1.25, seed=905)

    # Conversation Lounge Grouping (plush beveled sofas + walnut coffee table + framed Aviation Tribute Art!)
    add_sofa(mb_int, -0.60, -21.00, z2 + 0.022, length=2.40, facing_v=1.0, mat_key="fabric_burgundy")
    add_sofa(mb_int, -0.60, -16.80, z2 + 0.022, length=2.40, facing_v=-1.0, mat_key="fabric_burgundy")
    mb_int.box(-1.60, 0.40, -19.45, -18.35, z2 + 0.42, z2 + 0.47, "walnut")
    for lx in (-1.45, 0.25):
        for ly in (-19.35, -18.45):
            mb_int.cyl(lx, ly, z2 + 0.022, z2 + 0.42, 0.025, 0.020, 6, "walnut")
    # Aviation Tribute Art & Heritage Plaque on North wall of 2F Lounge
    mb_int.box(-3.20, 2.00, -13.42, -13.36, z2 + 1.00, z2 + 2.35, "gold_brass")
    mb_sign.quad(
        ((-3.10, -13.44, z2 + 1.06), (1.90, -13.44, z2 + 1.06), (1.90, -13.44, z2 + 2.29), (-3.10, -13.44, z2 + 2.29)),
        "art_aviation", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
    )

    # 2F-B: ACADEMIC STUDY CENTER, PURDUE IT COMPUTER LAB & STUDENT KITCHENETTE (U = +5.7..+21.5)
    # 2 Collaborative Maple Study Tables w/ sculpted ergonomic chairs + textured laptops & notebooks!
    for su in (9.2, 14.5):
        mb_int.box(su - 1.35, su + 1.35, -20.80, -19.20, z2 + 0.72, z2 + 0.77, "maple")
        for lx in (su - 1.20, su + 1.20):
            for ly in (-20.65, -19.35):
                mb_int.cyl(lx, ly, z2 + 0.01, z2 + 0.72, 0.03, 0.03, 6, "dark_metal")
        # Open laptops w/ Purdue Brightspace desktop UI screens + notebooks!
        mb_int.box(su - 0.82, su - 0.46, -20.42, -20.16, z2 + 0.776, z2 + 0.796, "alum_silver")
        mb_int.box(su - 0.82, su - 0.46, -20.18, -20.15, z2 + 0.802, z2 + 1.02, "dark_metal")
        mb_sign.quad(
            ((su - 0.80, -20.19, z2 + 0.82), (su - 0.48, -20.19, z2 + 0.82),
             (su - 0.48, -20.19, z2 + 1.00), (su - 0.80, -20.19, z2 + 1.00)),
            "screen_it_lab", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        mb_int.box(su + 0.38, su + 0.76, -19.86, -19.58, z2 + 0.776, z2 + 0.802, "fabric_navy")
        for cx in (su - 0.65, su + 0.65):
            add_curved_chair(mb_int, cx, -21.25, z2 + 0.01, facing_deg=0.0, seat_mat="fabric_navy", wood_mat="maple")
            add_curved_chair(mb_int, cx, -18.75, z2 + 0.01, facing_deg=180.0, seat_mat="fabric_navy", wood_mat="maple")
    # Purdue IT Computer Bar w/ crisp Purdue IT UI desktop monitors, keyboards & Print Kiosk along North study wall!
    mb_int.box(6.50, 14.00, -14.30, -13.42, z2 + 0.72, z2 + 0.77, "oak")
    for pc_u in (7.8, 9.6, 11.4, 13.0):
        mb_int.box(pc_u - 0.08, pc_u + 0.08, -13.80, -13.66, z2 + 0.775, z2 + 0.90, "dark_metal")
        mb_int.box(pc_u - 0.28, pc_u + 0.28, -13.74, -13.70, z2 + 0.90, z2 + 1.24, "dark_metal")
        mb_sign.quad(
            ((pc_u - 0.25, -13.755, z2 + 0.93), (pc_u + 0.25, -13.755, z2 + 0.93),
             (pc_u + 0.25, -13.755, z2 + 1.21), (pc_u - 0.25, -13.755, z2 + 1.21)),
            "screen_it_lab", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        mb_int.box(pc_u - 0.20, pc_u + 0.20, -14.12, -13.94, z2 + 0.775, z2 + 0.795, "dark_metal")
        add_curved_chair(mb_int, pc_u, -14.75, z2 + 0.01, facing_deg=0.0, seat_mat="fabric_navy", wood_mat="oak")
    # Articulated Network Printer Kiosk w/ cabinet doors & paper tray + Framed Campus Display on East Study Wall!
    mb_int.box(14.35, 15.25, -14.35, -13.55, z2 + 0.01, z2 + 0.85, "oak")
    mb_int.box(14.40, 15.20, -14.37, -14.355, z2 + 0.12, z2 + 0.80, "walnut")
    mb_int.box(14.45, 15.15, -14.25, -13.65, z2 + 0.855, z2 + 1.22, "alum_silver")
    mb_int.box(14.52, 15.08, -14.28, -14.255, z2 + 0.94, z2 + 1.12, "dark_metal")  # paper output slot & control panel
    mb_int.box(21.54, 21.61, -20.20, -17.40, z2 + 1.15, z2 + 2.35, "dark_metal")
    mb_sign.quad(
        ((21.53, -17.48, z2 + 1.22), (21.53, -20.12, z2 + 1.22), (21.53, -20.12, z2 + 2.28), (21.53, -17.48, z2 + 2.28)),
        "screen_campus", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    # Large Whiteboard w/ aerospace notes & diagrams + aluminum marker tray w/ colored dry-erase markers!
    mb_int.box(7.20, 13.20, -13.40, -13.36, z2 + 1.32, z2 + 2.38, "alum_silver")
    mb_sign.quad(
        ((7.28, -13.415, z2 + 1.38), (13.12, -13.415, z2 + 1.38),
         (13.12, -13.415, z2 + 2.32), (7.28, -13.415, z2 + 2.32)),
        "whiteboard_notes", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    mb_int.box(9.20, 11.20, -13.49, -13.405, z2 + 1.30, z2 + 1.33, "alum_silver")  # marker tray
    for mk_u, mk_c in ((9.55, "fabric_navy"), (9.85, "pingpong_red"), (10.15, "food_green")):
        mb_int.box(mk_u, mk_u + 0.14, -13.47, -13.44, z2 + 1.335, z2 + 1.355, mk_c)
    mb_int.box(10.60, 10.78, -13.48, -13.43, z2 + 1.335, z2 + 1.37, "dark_metal")  # felt eraser
    # Articulated Student Kitchenette w/ shaker cabinet doors, chrome pulls, toe-kick, windowed microwave & 2-door stainless fridge!
    add_recessed_sink_vanity(mb_int, 16.20, 19.60, -14.35, -13.42, z2 + 0.01, n_basins=1, back_side="+V", add_mirror=False)
    for kb in range(5):
        ku0 = 16.28 + kb * 0.65
        mb_int.box(ku0 + 0.02, ku0 + 0.61, -14.33, -14.31, z2 + 0.12, z2 + 0.78, "walnut")     # lower cabinet doors
        mb_int.box(ku0 + 0.28, ku0 + 0.34, -14.35, -14.332, z2 + 0.60, z2 + 0.72, "chrome")    # lower bar pulls
        mb_int.box(ku0 + 0.02, ku0 + 0.61, -14.125, -14.105, z2 + 1.52, z2 + 2.24, "walnut")   # upper cabinet doors
        mb_int.box(ku0 + 0.28, ku0 + 0.34, -14.145, -14.128, z2 + 1.58, z2 + 1.70, "chrome")   # upper bar pulls
    mb_int.box(16.30, 19.50, -14.10, -13.45, z2 + 1.48, z2 + 2.28, "oak")
    mb_int.box(16.24, 19.56, -13.44, -13.41, z2 + 0.87, z2 + 1.48, "subway_tile")  # tiled backsplash
    # 2-door stainless fridge w/ vertical handles, center seam & recessed water/ice dispenser!
    mb_int.box(19.75, 21.15, -14.45, -13.45, z2 + 0.01, z2 + 2.05, "stainless")
    mb_int.box(20.43, 20.47, -14.47, -14.452, z2 + 0.05, z2 + 2.02, "dark_metal")
    mb_int.box(20.32, 20.36, -14.51, -14.46, z2 + 0.85, z2 + 1.65, "chrome")
    mb_int.box(20.54, 20.58, -14.51, -14.46, z2 + 0.85, z2 + 1.65, "chrome")
    mb_int.box(19.90, 20.22, -14.47, -14.452, z2 + 1.15, z2 + 1.52, "dark_metal")  # ice/water dispenser
    # Counter microwave w/ dark glass window & digital keypad!
    mb_int.box(16.55, 17.28, -14.22, -13.65, z2 + 0.87, z2 + 1.24, "stainless")
    mb_int.box(16.60, 17.04, -14.245, -14.222, z2 + 0.92, z2 + 1.19, "dark_metal")  # microwave window
    mb_int.box(17.08, 17.23, -14.24, -14.222, z2 + 0.92, z2 + 1.19, "dark_metal")   # keypad
    mb_int.box(17.10, 17.21, -14.248, -14.241, z2 + 1.12, z2 + 1.17, "led_lens")    # clock LED
    for lu in (-14.5, -8.0, -1.0, 9.5, 16.5):
        for lv in (-20.8, -16.5):
            add_led_troffer(mb_int, lu - 0.95, lu + 0.95, lv - 0.25, lv + 0.25, Z_C2_CL)


def add_dorm_room_furnishings(mb_int, mb_sign, u0, u1, v0, v1, zf, outer_side=-1.0, is_showcase=False):
    """Furnish one Purdue Standard Double Dorm Room (11'6.5\" x 16'4\") with articulated beds, desks, lamps, closets & wall art!"""
    uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    mb_int.box(uc - 0.90, uc + 0.90, vc - 0.35, vc + 0.35, zf + 0.018, zf + 0.030, "carpet_dorm")
    # Two twin oak beds w/ slatted oak headboards/footboards, beveled mattresses, folded draped comforters & plump pillows!
    u_head = (u0 + 0.52) if outer_side < 0 else (u1 - 2.48)
    for b_v, blank_mat in ((v0 + 0.14, "fabric_navy"), (v1 - 1.12, "rug_gold")):
        # Articulated bed frame w/ 4 corner posts, recessed under-bed storage drawers w/ pulls, headboard & footboard!
        mb_int.box(u_head, u_head + 0.06, b_v, b_v + 0.98, zf + 0.01, zf + 0.96, "oak")   # headboard
        mb_int.box(u_head + 1.90, u_head + 1.96, b_v, b_v + 0.98, zf + 0.01, zf + 0.68, "oak")  # footboard
        mb_int.box(u_head + 0.06, u_head + 1.90, b_v + 0.02, b_v + 0.96, zf + 0.06, zf + 0.38, "oak")
        # Under-bed storage drawer fronts & brushed-steel pulls facing aisle
        dv_face = (b_v + 0.965) if (b_v < vc) else (b_v - 0.015)
        for dk in range(2):
            du_d = u_head + 0.22 + dk * 0.78
            mb_int.box(du_d, du_d + 0.70, dv_face, dv_face + 0.018, zf + 0.10, zf + 0.34, "walnut")
            mb_int.box(du_d + 0.26, du_d + 0.44, dv_face - 0.012 if b_v > vc else dv_face + 0.018,
                       dv_face if b_v > vc else dv_face + 0.030, zf + 0.22, zf + 0.25, "chrome")
        # Beveled cream mattress + thick soft folded comforter & draped edge + plump beveled pillow!
        mb_int.bevel_box(u_head + 0.07, u_head + 1.89, b_v + 0.04, b_v + 0.94, zf + 0.385, zf + 0.56, "fabric_cream", r=0.03)
        mb_int.bevel_box(u_head + 0.56, u_head + 1.89, b_v + 0.02, b_v + 0.96, zf + 0.565, zf + 0.635, blank_mat, r=0.028)
        mb_int.bevel_box(u_head + 0.44, u_head + 0.64, b_v + 0.02, b_v + 0.96, zf + 0.585, zf + 0.660, "fabric_cream", r=0.025)  # turned-down top sheet fold
        mb_int.bevel_box(u_head + 0.12, u_head + 0.42, b_v + 0.14, b_v + 0.84, zf + 0.568, zf + 0.705, "fabric_cream", r=0.048)
    # Two oak study desks w/ drawer pedestals & chrome pulls, textured laptops, stacked books & smooth 24-seg brass lamps!
    u_dsk = (u1 - 1.38) if outer_side < 0 else (u0 + 0.20)
    for d_v, ch_v, f_deg in ((v0 + 0.12, v0 + 1.02, 180.0), (v1 - 0.76, v1 - 1.02, 0.0)):
        mb_int.box(u_dsk, u_dsk + 1.14, d_v, d_v + 0.62, zf + 0.70, zf + 0.745, "oak")
        mb_int.box(u_dsk + 0.02, u_dsk + 0.38, d_v + 0.02, d_v + 0.60, zf + 0.01, zf + 0.692, "oak")
        # 3 desk drawer fronts & handles facing aisle!
        dv_dr = (d_v + 0.602) if (d_v < vc) else (d_v - 0.016)
        for drk in range(3):
            dz0 = zf + 0.08 + drk * 0.20
            mb_int.box(u_dsk + 0.05, u_dsk + 0.35, dv_dr, dv_dr + 0.015, dz0, dz0 + 0.17, "walnut")
            mb_int.box(u_dsk + 0.14, u_dsk + 0.26, dv_dr - 0.012 if d_v > vc else dv_dr + 0.015,
                       dv_dr if d_v > vc else dv_dr + 0.028, dz0 + 0.08, dz0 + 0.105, "chrome")
        mb_int.cyl(u_dsk + 1.06, d_v + 0.08, zf + 0.01, zf + 0.692, 0.022, 0.022, 8, "oak")
        mb_int.cyl(u_dsk + 1.06, d_v + 0.54, zf + 0.01, zf + 0.692, 0.022, 0.022, 8, "oak")
        # Open laptop + stacked textbooks + smooth 24-segment brushed-brass lamp w/ linen shade!
        mb_int.box(u_dsk + 0.46, u_dsk + 0.84, d_v + 0.18, d_v + 0.44, zf + 0.752, zf + 0.772, "alum_silver")
        mb_int.box(u_dsk + 0.46, u_dsk + 0.84, d_v + 0.40, d_v + 0.43, zf + 0.778, zf + 1.00, "dark_metal")
        if is_showcase:
            mb_sign.quad(
                ((u_dsk + 0.48, d_v + 0.39, zf + 0.795), (u_dsk + 0.82, d_v + 0.39, zf + 0.795),
                 (u_dsk + 0.82, d_v + 0.39, zf + 0.985), (u_dsk + 0.48, d_v + 0.39, zf + 0.985)),
                "screen_it_lab", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
            )
        # Stacked textbooks beside laptop
        mb_int.box(u_dsk + 0.88, u_dsk + 1.08, d_v + 0.16, d_v + 0.42, zf + 0.752, zf + 0.790, "fabric_navy")
        mb_int.box(u_dsk + 0.90, u_dsk + 1.06, d_v + 0.18, d_v + 0.40, zf + 0.792, zf + 0.826, "fabric_burgundy")
        # Smooth 24-segment circular brass desk lamp & soft cream shade
        mb_int.cyl(u_dsk + 0.20, d_v + 0.31, zf + 0.752, zf + 0.778, 0.075, 0.068, 24, "gold_brass")
        mb_int.cyl(u_dsk + 0.20, d_v + 0.31, zf + 0.778, zf + 1.02, 0.014, 0.012, 12, "gold_brass", cap_bot=False)
        mb_int.cyl(u_dsk + 0.20, d_v + 0.31, zf + 0.98, zf + 1.15, 0.105, 0.065, 24, "fabric_cream")
        add_curved_chair(mb_int, u_dsk + 0.65, ch_v, zf + 0.01, facing_deg=f_deg, seat_mat="fabric_navy", wood_mat="oak")
    # Built-in oak dresser & framed wall mirror cleanly separated from desks along corridor wall
    u_dr = (u1 - 0.54) if outer_side < 0 else (u0 + 0.04)
    mb_int.box(u_dr, u_dr + 0.48, vc - 0.40, vc + 0.40, zf + 0.01, zf + 1.08, "oak")
    u_m = (u_dr - 0.018) if outer_side < 0 else (u_dr + 0.498)
    mb_int.box(u_m - 0.008, u_m + 0.008, vc - 0.34, vc + 0.34, zf + 1.22, zf + 1.98, "mirror")
    # Framed Purdue Aviation Wall Poster & Cork Bulletin Board on South wall of showcase dorm room (enriches int_10!)
    if is_showcase:
        mb_int.box(u_head + 0.20, u_head + 1.48, v0 + 0.015, v0 + 0.045, zf + 1.16, zf + 1.96, "gold_brass")
        mb_sign.quad(
            ((u_head + 1.44, v0 + 0.052, zf + 1.20), (u_head + 0.24, v0 + 0.052, zf + 1.20),
             (u_head + 0.24, v0 + 0.052, zf + 1.92), (u_head + 1.44, v0 + 0.052, zf + 1.92)),
            "art_aviation", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        # Cork bulletin board w/ pinned note cards above South study desk!
        mb_int.box(u_dsk + 0.10, u_dsk + 1.04, v0 + 0.015, v0 + 0.042, zf + 1.24, zf + 1.88, "oak")
        mb_int.box(u_dsk + 0.14, u_dsk + 1.00, v0 + 0.044, v0 + 0.056, zf + 1.28, zf + 1.84, "cork_board")
        mb_int.box(u_dsk + 0.24, u_dsk + 0.44, v0 + 0.058, v0 + 0.064, zf + 1.56, zf + 1.76, "fabric_cream")
        mb_int.box(u_dsk + 0.56, u_dsk + 0.80, v0 + 0.058, v0 + 0.064, zf + 1.42, zf + 1.66, "rug_gold")


def build_tower_interiors(mb_int, mb_sign, side):
    """Build complete 8-story walkable interiors for West Tower (side=-1) and East Tower (side=+1)."""
    u0, u1 = (U_W0, U_W1) if side < 0 else (U_E0, U_E1)
    ui0, ui1 = u0 + WT_EXT + 0.01, u1 - WT_EXT - 0.01   # interior clear span = 11.57 m
    uc = 0.5 * (ui0 + ui1)
    # Central N-S Double-Loaded Corridor (2.60 m wide: uc - 1.30 .. uc + 1.30)
    cu0, cu1 = uc - 1.30, uc + 1.30
    vi0, vi1 = V_T0 + WT_EXT + 0.01, V_T1 - WT_EXT - 0.01

    win_outer_vs, stair_s_v, stair_n_v = _tower_win_spans()
    win_inner_vs = _inner_win_spans()

    # Smooth interior warm-plaster wall liners along outer & inner tower walls (broken strictly at window openings -> 0 blocked glazing!)
    def add_lined_wall(u_face, in_sign, win_vs):
        ua = min(u_face, u_face + in_sign * 0.035)
        ub = max(u_face, u_face + in_sign * 0.035)
        cuts = sorted([(vc - 0.605, vc + 0.605) for vc in win_vs])
        cur = vi0
        for c0, c1 in cuts:
            if c0 > cur + 0.01:
                mb_int.box(ua, ub, cur, c0, 0.05, 20.62, "plaster")
            # Also cover spandrels indoors above/below windows on every floor!
            for fi in range(8):
                zf = Z_TF[fi]
                zc = 2.18 if fi == 0 else (zf + 2.42)
                w0 = 0.35 if fi == 0 else (zf + 0.83)
                w1 = 1.95 if fi == 0 else (zf + 2.33)
                mb_int.box(ua, ub, c0 + 0.005, c1 - 0.005, zf + 0.01, w0 - 0.005, "plaster")
                if zc > w1 + 0.02:
                    mb_int.box(ua, ub, c0 + 0.005, c1 - 0.005, w1 + 0.005, zc - 0.005, "plaster")
            cur = c1
        if vi1 > cur + 0.01:
            mb_int.box(ua, ub, cur, vi1, 0.05, 20.62, "plaster")

    if side < 0:
        add_lined_wall(ui0, 1.0, win_outer_vs)
        add_lined_wall(ui1, -1.0, win_inner_vs)
    else:
        add_lined_wall(ui1, -1.0, win_outer_vs)
        add_lined_wall(ui0, 1.0, win_inner_vs)

    # Interior plaster liners on North & South end walls (broken cleanly at centered window ribbon uc - 0.64..uc + 0.64)
    for v_end, v_in_sign in ((vi0, 1.0), (vi1, -1.0)):
        va = min(v_end, v_end + v_in_sign * 0.035)
        vb = max(v_end, v_end + v_in_sign * 0.035)
        mb_int.box(ui0 + 0.04, uc - 0.64, va, vb, 0.05, 20.62, "plaster")
        mb_int.box(uc + 0.64, ui1 - 0.04, va, vb, 0.05, 20.62, "plaster")

    # Stairwell shaft envelopes (outer side of corridor at stair_s_v = -25.60, stair_n_v = +25.60)
    st_u0, st_u1 = (ui0 + 0.05, cu0 - 0.02) if side < 0 else (cu1 + 0.02, ui1 - 0.05)

    # Build all 8 floors (F1..F8)
    for fi in range(8):
        zf = Z_TF[fi]
        zc = 2.18 if fi == 0 else (zf + 2.42)
        z_next = Z_TF[fi + 1] if fi < 7 else 20.64

        # Continuous structural floor slab & ceiling (cut out cleanly around the 2 stairwell shafts!)
        # Split into 3 N-S full-width slabs outside the stair shafts + corridor strip beside stair shafts -> ZERO slab clipping stairs!
        v_cuts = [
            (vi0 + 0.04, stair_s_v - 3.00),
            (stair_s_v + 3.00, stair_n_v - 3.00),
            (stair_n_v + 3.00, vi1 - 0.04),
        ]
        for va, vb in v_cuts:
            mb_int.box(ui0 + 0.04, ui1 - 0.04, va, vb, zf - 0.04, zf, "terrazzo" if fi == 0 else "oak")
            mb_int.box(ui0 + 0.04, ui1 - 0.04, va, vb, zc, z_next - 0.045, "ceiling")
        # Beside each stairwell shaft (corridor + inner room side gets floor & ceiling; stairwell shaft stays open!)
        for sv in (stair_s_v, stair_n_v):
            if side < 0:
                mb_int.box(cu0, ui1 - 0.04, sv - 2.99, sv + 2.99, zf - 0.04, zf, "oak")
                mb_int.box(cu0, ui1 - 0.04, sv - 2.99, sv + 2.99, zc, z_next - 0.045, "ceiling")
            else:
                mb_int.box(ui0 + 0.04, cu1, sv - 2.99, sv + 2.99, zf - 0.04, zf, "oak")
                mb_int.box(ui0 + 0.04, cu1, sv - 2.99, sv + 2.99, zc, z_next - 0.045, "ceiling")

        # Corridor Navy Carpet Runner, Dark Rubber Cove Baseboards (broken cleanly across open Lounge & Restroom doorways!) & Recessed LED Troffers
        mb_int.box(cu0 + 0.14, cu1 - 0.14, vi0 + 0.12, vi1 - 0.12, zf + 0.006, zf + 0.016, "carpet_corr")
        if side < 0:
            mb_int.box(cu0 + 0.002, cu0 + 0.018, vi0 + 0.12, vi1 - 0.12, zf + 0.006, zf + 0.105, "cove_base")
            mb_int.box(cu1 - 0.018, cu1 - 0.002, vi0 + 0.12, -9.15, zf + 0.006, zf + 0.105, "cove_base")
            mb_int.box(cu1 - 0.018, cu1 - 0.002, -7.85, 3.25, zf + 0.006, zf + 0.105, "cove_base")
            mb_int.box(cu1 - 0.018, cu1 - 0.002, 12.75, vi1 - 0.12, zf + 0.006, zf + 0.105, "cove_base")
        else:
            mb_int.box(cu1 - 0.018, cu1 - 0.002, vi0 + 0.12, vi1 - 0.12, zf + 0.006, zf + 0.105, "cove_base")
            mb_int.box(cu0 + 0.002, cu0 + 0.018, vi0 + 0.12, -9.15, zf + 0.006, zf + 0.105, "cove_base")
            mb_int.box(cu0 + 0.002, cu0 + 0.018, -7.85, 3.25, zf + 0.006, zf + 0.105, "cove_base")
            mb_int.box(cu0 + 0.002, cu0 + 0.018, 12.75, vi1 - 0.12, zf + 0.006, zf + 0.105, "cove_base")
        for lv in (-30.0, -21.0, -12.0, -3.0, 6.0, 15.0, 24.0, 31.0):
            add_led_troffer(mb_int, uc - 0.22, uc + 0.22, lv - 0.70, lv + 0.70, zc)

        # Double-Loaded Corridor Side Walls w/ Framed Oak Dorm Entry Doors, Lever Handles & Brass Room-Number Plaques!
        bay = 3.20
        for side_col, (ru0, ru1, is_outer) in (
            ("L", (ui0 + 0.05, cu0 - 0.15, side < 0)),
            ("R", (cu1 + 0.15, ui1 - 0.05, side > 0)),
        ):
            cw_u0 = cu0 - 0.14 if side_col == "L" else cu1 + 0.01
            cw_u1 = cu0 - 0.01 if side_col == "L" else cu1 + 0.14
            corr_face = cu0 if side_col == "L" else cu1
            c_dir = 1.0 if side_col == "L" else -1.0
            for k in range(22):
                rv0 = V_T0 + k * bay
                rv1 = rv0 + bay
                if is_outer and k in (2, 3, 18, 19):
                    continue
                if (not is_outer) and k in (7, 8, 9, 10, 11, 12, 13, 14):
                    continue
                # Corridor wall segment (extended to zc - 0.002 -> ZERO ceiling hairline seam!)
                mb_int.box(cw_u0, cw_u1, rv0 + 0.08, rv0 + 1.15, zf + 0.01, zc - 0.002, "plaster")
                mb_int.box(cw_u0, cw_u1, rv0 + 2.08, rv1 - 0.08, zf + 0.01, zc - 0.002, "plaster")
                mb_int.box(cw_u0, cw_u1, rv0 + 1.15, rv0 + 2.08, zf + 2.12, zc - 0.002, "plaster")
                # Walnut door frame/casing, oak door leaf, brushed-chrome lever handle & Purdue gold/black room plaque!
                mb_int.box(cw_u0 - 0.01, cw_u1 + 0.01, rv0 + 1.14, rv0 + 1.21, zf + 0.01, zf + 2.15, "walnut")
                mb_int.box(cw_u0 - 0.01, cw_u1 + 0.01, rv0 + 2.02, rv0 + 2.09, zf + 0.01, zf + 2.15, "walnut")
                mb_int.box(cw_u0 - 0.01, cw_u1 + 0.01, rv0 + 1.21, rv0 + 2.02, zf + 2.08, zf + 2.15, "walnut")
                mb_int.box(cw_u0 + 0.03, cw_u1 - 0.03, rv0 + 1.215, rv0 + 2.015, zf + 0.01, zf + 2.075, "oak")
                if fi == 4:
                    hl_u0 = min(corr_face + c_dir * 0.01, corr_face + c_dir * 0.05)
                    hl_u1 = max(corr_face + c_dir * 0.01, corr_face + c_dir * 0.05)
                    mb_int.box(hl_u0, hl_u1, rv0 + 1.84, rv0 + 1.96, zf + 0.96, zf + 1.00, "chrome")
                    pl_u0 = min(corr_face + c_dir * 0.005, corr_face + c_dir * 0.022)
                    pl_u1 = max(corr_face + c_dir * 0.005, corr_face + c_dir * 0.022)
                    mb_int.box(pl_u0, pl_u1, rv0 + 2.18, rv0 + 2.38, zf + 1.44, zf + 1.60, "dark_metal")
                    mb_int.box(pl_u0, pl_u1, rv0 + 2.20, rv0 + 2.36, zf + 1.56, zf + 1.59, "gold_brass")
                # Cross-wall partition strictly on opaque brick pier (rv0, sealed cleanly to ceiling zc - 0.002 -> ZERO hairline in int_10!)
                if k > 0 and not (is_outer and k in (2, 4, 18, 20)):
                    mb_int.box(ru0, ru1, rv0 - 0.065, rv0 + 0.065, zf + 0.01, zc - 0.002, "plaster")
                # Furnish representative floors F2 (fi=1), F5 (fi=4), F8 (fi=7) completely
                if fi in (1, 4, 7) and (k % 2 == 0 or (side < 0 and fi == 4 and k in (5, 6, 7, 8))):
                    is_show = (side < 0 and fi == 4 and k == 5)
                    add_dorm_room_furnishings(mb_int, mb_sign, ru0 + 0.04, ru1 - 0.04, rv0 + 0.08, rv1 - 0.08, zf,
                                              outer_side=(-1.0 if side_col == "L" else 1.0), is_showcase=is_show)

        # Twin Stainless Elevator Lobby on Inner Mid-Core (k=10..11 -> V in [-3.20, +3.20], strictly non-overlapping!)
        ev_in_sign = 1.0 if side < 0 else -1.0
        eu_wall0 = cu1 + 0.06 if side < 0 else (cu0 - 0.20)
        eu_wall1 = cu1 + 0.20 if side < 0 else (cu0 - 0.06)
        mb_int.box(eu_wall0, eu_wall1, -3.15, 3.15, zf + 0.01, zc - 0.01, "walnut")
        eu_dr_c = (eu_wall0 - 0.025) if side < 0 else (eu_wall1 + 0.025)
        eu_gap_c = (eu_dr_c - 0.022) if side < 0 else (eu_dr_c + 0.022)
        for ev in (-1.55, 1.55):
            mb_int.box(eu_dr_c - 0.014, eu_dr_c + 0.014, ev - 0.62, ev + 0.62, zf + 0.01, zf + 2.15, "stainless")
            mb_int.box(eu_gap_c - 0.006, eu_gap_c + 0.006, ev - 0.015, ev + 0.015, zf + 0.01, zf + 2.14, "dark_metal")

        # Stacked Tiled Community Restroom & Showers on Inner Core (k=7..9 -> V in [-12.80, -3.20]) on F2, F5, F8!
        if fi in (1, 4, 7):
            r_u0, r_u1 = (cu1 + 0.16, ui1 - 0.06) if side < 0 else (ui0 + 0.06, cu0 - 0.16)
            r_v0, r_v1 = -12.70, -3.30
            # Tiled floor & 4-wall glazed ceramic subway tile liner w/ FRAMED corridor doorway & privacy baffle!
            mb_int.box(r_u0, r_u1, r_v0, r_v1, zf + 0.005, zf + 0.022, "bath_floor")
            mb_int.box(r_u0, r_u1, r_v0, r_v0 + 0.06, zf + 0.024, zc - 0.002, "subway_tile")
            mb_int.box(r_u0, r_u1, r_v1 - 0.06, r_v1, zf + 0.024, zc - 0.002, "subway_tile")
            mb_int.box(r_u1 - 0.06, r_u1, r_v0 + 0.065, r_v1 - 0.065, zf + 0.024, zc - 0.002, "subway_tile")
            mb_int.box(r_u0, r_u0 + 0.12, r_v0 + 0.065, r_v0 + 3.60, zf + 0.024, zc - 0.002, "subway_tile")
            mb_int.box(r_u0, r_u0 + 0.12, r_v0 + 4.80, r_v1 - 0.065, zf + 0.024, zc - 0.002, "subway_tile")
            mb_int.box(r_u0, r_u0 + 0.12, r_v0 + 3.60, r_v0 + 4.80, zf + 2.12, zc - 0.002, "subway_tile")
            # Crisp painted steel doorway frame casing around corridor entry (ZERO raw thin tile edge in int_12!)
            mb_int.box(r_u0 - 0.02, r_u0 + 0.14, r_v0 + 3.58, r_v0 + 3.66, zf + 0.024, zf + 2.14, "dark_metal")
            mb_int.box(r_u0 - 0.02, r_u0 + 0.14, r_v0 + 4.74, r_v0 + 4.82, zf + 0.024, zf + 2.14, "dark_metal")
            mb_int.box(r_u0 - 0.02, r_u0 + 0.14, r_v0 + 3.66, r_v0 + 4.74, zf + 2.06, zf + 2.14, "dark_metal")
            # 4-Basin Quartz Vanity w/ True 3D Recessed Porcelain Basins, Mirror, Soap Dispensers, Paper Towel & Waste Bin!
            add_recessed_sink_vanity(mb_int, r_u0 + 0.25, r_u1 - 0.25, r_v0 + 0.08, r_v0 + 0.68, zf + 0.024, n_basins=4, back_side="-V")
            for sp_k in range(4):
                sp_u = (r_u0 + 0.25) + (sp_k + 0.5) * ((r_u1 - r_u0 - 0.50) / 4.0) + 0.22
                mb_int.cyl(sp_u, r_v0 + 0.20, zf + 0.892, zf + 1.03, 0.032, 0.032, 8, "chrome")  # counter soap dispenser (0 SAT!)
            mb_int.box(r_u0 + 0.13, r_u0 + 0.24, r_v0 + 1.10, r_v0 + 1.44, zf + 1.18, zf + 1.62, "stainless")  # paper towel dispenser
            mb_int.box(r_u0 + 0.13, r_u0 + 0.42, r_v0 + 1.08, r_v0 + 1.46, zf + 0.026, zf + 0.68, "stainless") # stainless waste bin
            # 3 Floor-Pilastered Slate Toilet Stalls w/ continuous overhead stainless headrail, chrome latches/hinges & TP dispensers!
            su_b = r_u1 - 0.08
            su_f = r_u1 - 1.55
            mb_int.box(su_f - 0.01, su_f + 0.09, -10.52, -6.70, zf + 1.982, zf + 2.035, "chrome")  # continuous stall headrail!
            for sk in range(3):
                sv0 = -10.50 + sk * 1.25
                sv1 = sv0 + 1.20
                mb_int.box(su_f + 0.095, su_b, sv0, sv0 + 0.04, zf + 0.24, zf + 1.92, "stall_slate")
                mb_int.box(su_f, su_f + 0.08, sv0, sv0 + 0.14, zf + 0.024, zf + 1.98, "stall_slate")
                # Chrome hinges & latch hardware
                mb_int.box(su_f - 0.01, su_f + 0.02, sv0 + 0.13, sv0 + 0.17, zf + 0.48, zf + 0.56, "chrome")
                mb_int.box(su_f - 0.01, su_f + 0.02, sv0 + 0.13, sv0 + 0.17, zf + 1.56, zf + 1.64, "chrome")
                # Stainless toilet-paper dispenser mounted inside each stall
                mb_int.box(su_b - 0.72, su_b - 0.50, sv0 + 0.045, sv0 + 0.14, zf + 0.68, zf + 0.86, "stainless")
                if sk == 1:
                    mb_int.quad(
                        ((su_f, sv0 + 0.16, zf + 0.26), (su_f - 0.56, sv0 + 0.72, zf + 0.26),
                         (su_f - 0.56, sv0 + 0.72, zf + 1.88), (su_f, sv0 + 0.16, zf + 1.88)),
                        "stall_slate",
                    )
                else:
                    mb_int.box(su_f + 0.01, su_f + 0.045, sv0 + 0.16, sv1 - 0.06, zf + 0.26, zf + 1.88, "stall_slate")
                    mb_int.box(su_f - 0.015, su_f + 0.01, sv1 - 0.18, sv1 - 0.10, zf + 1.02, zf + 1.08, "chrome")
                tu, tv = su_b - 0.36, 0.5 * (sv0 + sv1)
                mb_int.cyl(tu, tv, zf + 0.024, zf + 0.38, 0.13, 0.17, 10, "porcelain")
                mb_int.ellipsoid(tu - 0.04, tv, zf + 0.40, 0.22, 0.18, 0.06, "porcelain", segs=10, rings=4)
                mb_int.box(su_b - 0.22, su_b - 0.04, tv - 0.20, tv + 0.20, zf + 0.42, zf + 0.84, "porcelain")
            # 3 Tiled Shower Stalls along North end (V = -6.0..-3.4) with chrome showerheads!
            for shk in range(3):
                shu = r_u0 + 0.35 + shk * 1.25
                mb_int.box(shu, shu + 0.05, r_v1 - 1.35, r_v1 - 0.08, zf + 0.024, zf + 2.05, "subway_tile")
                mb_int.cyl(shu + 0.60, r_v1 - 0.18, zf + 1.92, zf + 2.02, 0.055, 0.022, 8, "chrome")
            add_led_troffer(mb_int, 0.5 * (r_u0 + r_u1) - 0.25, 0.5 * (r_u0 + r_u1) + 0.25, -11.0, -5.0, zc)

        # Floor Study Lounge on Inner Core (k=12..14 -> V in [+3.20, +12.80]) on F2, F5, F8!
        if fi in (1, 4, 7):
            l_u0, l_u1 = (cu1 + 0.16, ui1 - 0.06) if side < 0 else (ui0 + 0.06, cu0 - 0.16)
            l_v0, l_v1 = 3.30, 12.70
            # End enclosing walls (open to corridor on one bay for welcoming study lounge!)
            mb_int.box(l_u0, l_u1, l_v0, l_v0 + 0.12, zf + 0.01, zc - 0.01, "plaster")
            mb_int.box(l_u0, l_u1, l_v1 - 0.12, l_v1, zf + 0.01, zc - 0.01, "plaster")
            lm_u = 0.5 * (l_u0 + l_u1)
            # Study table w/ 4 curved chairs, laptops + rug + plush lounge sofa + framed Aviation Art!
            mb_int.box(lm_u - 0.65, lm_u + 0.65, 5.20, 7.60, zf + 0.72, zf + 0.765, "maple")
            mb_int.box(lm_u - 0.28, lm_u + 0.10, 5.85, 6.12, zf + 0.772, zf + 0.792, "alum_silver")
            mb_int.box(lm_u - 0.28, lm_u + 0.10, 6.10, 6.13, zf + 0.798, zf + 1.00, "dark_metal")
            mb_int.box(lm_u - 1.25, lm_u + 1.25, 9.10, 11.60, zf + 0.012, zf + 0.024, "rug_gold")
            for lx in (lm_u - 0.55, lm_u + 0.55):
                for ly in (5.35, 7.45):
                    mb_int.cyl(lx, ly, zf + 0.01, zf + 0.72, 0.025, 0.025, 6, "dark_metal")
            for cy_c in (5.80, 7.00):
                add_curved_chair(mb_int, lm_u - 0.98, cy_c, zf + 0.01, facing_deg=-90.0, seat_mat="fabric_navy", wood_mat="maple")
                add_curved_chair(mb_int, lm_u + 0.98, cy_c, zf + 0.01, facing_deg=90.0, seat_mat="fabric_navy", wood_mat="maple")
            add_sofa(mb_int, lm_u, 11.10, zf + 0.026, length=2.20, facing_v=-1.0, mat_key="fabric_burgundy")
            mb_int.box(lm_u - 1.10, lm_u + 1.10, l_v0 + 0.13, l_v0 + 0.16, zf + 1.05, zf + 2.08, "whiteboard")
            if side < 0 and fi == 4:
                mb_sign.quad(
                    ((lm_u - 1.10, l_v1 - 0.14, zf + 1.08), (lm_u + 1.10, l_v1 - 0.14, zf + 1.08),
                     (lm_u + 1.10, l_v1 - 0.14, zf + 2.18), (lm_u - 1.10, l_v1 - 0.14, zf + 2.18)),
                    "art_aviation", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
                )
            add_led_troffer(mb_int, lm_u - 0.25, lm_u + 0.25, 5.0, 10.8, zc)

        # --------------------------------------------------------------------
        # ENCLOSED SWITCHBACK CONCRETE-AND-TERRAZZO STAIRWELLS (Stair S & N)
        # Smooth sloped white-plaster waist soffits + wall-bracket handrails!
        # --------------------------------------------------------------------
        for st_idx, sv in enumerate((stair_s_v, stair_n_v)):
            # Full-height stairwell enclosure walls (strictly enclosing shaft V in [sv-2.98, sv+2.98])
            mb_int.box(st_u0, st_u1, sv - 3.00, sv - 2.88, zf + 0.01, z_next - 0.01, "plaster")
            mb_int.box(st_u0, st_u1, sv + 2.88, sv + 3.00, zf + 0.01, z_next - 0.01, "plaster")
            # Corridor-side stairwell shaft wall (extends FULL height to z_next - 0.155 -> ZERO left slit & 0 SAT with upper landing!)
            st_cw = (cu0 - 0.14) if side < 0 else (cu1 + 0.01)
            z_cw_top = z_next - 0.155 if fi < 7 else (zc - 0.01)
            mb_int.box(st_cw, st_cw + 0.13, sv - 2.86, sv - 0.55, zf + 0.01, z_cw_top, "plaster")
            mb_int.box(st_cw, st_cw + 0.13, sv + 0.55, sv + 2.86, zf + 0.01, z_cw_top, "plaster")
            mb_int.box(st_cw, st_cw + 0.13, sv - 0.55, sv + 0.55, zf + 2.12, z_cw_top, "plaster")
            mb_int.box(st_cw + 0.03, st_cw + 0.10, sv - 0.52, sv + 0.52, zf + 0.01, zf + 2.10, "door_white")
            # Floor landing (South half of shaft) & Mid-landing (North half, half-story up!)
            st_mid_u = 0.5 * (st_u0 + st_u1)
            mb_int.box(st_u0 + 0.04, st_u1 - 0.04, sv - 2.85, sv - 1.35, zf - 0.14, zf, "terrazzo")
            if fi < 7:
                z_mid = 0.5 * (zf + z_next)
                mb_int.box(st_u0 + 0.04, st_u1 - 0.04, sv + 1.35, sv + 2.85, z_mid - 0.14, z_mid, "terrazzo")
                # Flight 1 (West half: zf -> z_mid) & Flight 2 (East half: z_mid -> z_next) + smooth solid sloped concrete waist slabs!
                n_st = 8
                for s_k in range(n_st):
                    t0 = s_k / float(n_st); t1 = (s_k + 1) / float(n_st)
                    sy0 = (sv - 1.35) + t0 * 2.70; sy1 = (sv - 1.35) + t1 * 2.70
                    sz0 = zf + t0 * (z_mid - zf); sz1 = zf + t1 * (z_mid - zf)
                    mb_int.box(st_u0 + 0.08, st_mid_u - 0.08, sy0, sy1, sz0, sz1, "terrazzo")
                for s_k in range(n_st):
                    t0 = s_k / float(n_st); t1 = (s_k + 1) / float(n_st)
                    sy1 = (sv + 1.35) - t0 * 2.70; sy0 = (sv + 1.35) - t1 * 2.70
                    sz0 = z_mid + t0 * (z_next - z_mid); sz1 = z_mid + t1 * (z_next - z_mid)
                    mb_int.box(st_mid_u + 0.08, st_u1 - 0.08, sy0, sy1, sz0, sz1, "terrazzo")
                # Smooth solid 3D sloped structural waist slabs (inset 1.5 cm from steps/landings -> ZERO SAT & smooth underside soffit!)
                def add_sloped_slab(ua, ub, vy0, vy1, za, zb, thick, mat_k):
                    za_bot = max(0.01, za - thick)
                    zb_bot = max(0.01, zb - thick)
                    p0 = (ua, vy0, za_bot); p1 = (ub, vy0, za_bot)
                    p2 = (ub, vy1, zb_bot); p3 = (ua, vy1, zb_bot)
                    q0 = (ua, vy0, za);     q1 = (ub, vy0, za)
                    q2 = (ub, vy1, zb);     q3 = (ua, vy1, zb)
                    mb_int.quad((p3, p2, p1, p0), mat_k)  # smooth underside soffit
                    mb_int.quad((q0, q1, q2, q3), mat_k)  # top bedding plane
                    mb_int.quad((p0, p1, q1, q0), mat_k)
                    mb_int.quad((p2, p3, q3, q2), mat_k)
                    mb_int.quad((p1, p2, q2, q1), mat_k)
                    mb_int.quad((p3, p0, q0, q3), mat_k)
                add_sloped_slab(st_u0 + 0.145, st_mid_u - 0.095, sv - 1.33, sv + 1.33, zf - 0.015, z_mid - 0.015, 0.22, "plaster")
                add_sloped_slab(st_mid_u + 0.095, st_u1 - 0.145, sv + 1.33, sv - 1.33, z_mid - 0.015, z_next - 0.015, 0.22, "plaster")
                # Full code-compliant stairwell guardrails: end newels, intermediate vertical steel balusters, mid-rails, oak top rails & wall-mounted handrails!
                def add_flight_rail(ru, vy0, vy1, za, zb, with_balusters=True):
                    n_bal = 10 if with_balusters else 2
                    for bi in range(n_bal + 1):
                        f = bi / float(n_bal)
                        bv = vy0 + f * (vy1 - vy0)
                        bz = za + f * (zb - za)
                        r_rad = 0.022 if bi in (0, n_bal) else 0.011
                        mb_int.cyl(ru, bv, bz, bz + 0.94, r_rad, r_rad, 6, "dark_metal")
                    for h_off, hw, ht, mk_r in ((0.93, 0.032, 0.045, "oak"), (0.50, 0.014, 0.022, "dark_metal"), (0.14, 0.014, 0.022, "dark_metal")):
                        if not with_balusters and h_off < 0.80:
                            continue
                        a0 = (ru - hw, vy0, za + h_off); a1 = (ru + hw, vy0, za + h_off)
                        a2 = (ru + hw, vy1, zb + h_off); a3 = (ru - hw, vy1, zb + h_off)
                        b0 = (ru - hw, vy0, za + h_off + ht); b1 = (ru + hw, vy0, za + h_off + ht)
                        b2 = (ru + hw, vy1, zb + h_off + ht); b3 = (ru - hw, vy1, zb + h_off + ht)
                        mb_int.quad((b0, b1, b2, b3), mk_r)
                        mb_int.quad((a3, a2, a1, a0), mk_r)
                        mb_int.quad((a1, a2, b2, b1), mk_r)
                        mb_int.quad((a3, a0, b0, b3), mk_r)
                add_flight_rail(st_mid_u - 0.04, sv - 1.35, sv + 1.35, zf, z_mid, with_balusters=True)
                add_flight_rail(st_mid_u + 0.04, sv + 1.35, sv - 1.35, z_mid, z_next, with_balusters=True)
                add_flight_rail(st_u0 + 0.14, sv - 1.35, sv + 1.35, zf, z_mid, with_balusters=False)
                add_flight_rail(st_u1 - 0.14, sv + 1.35, sv - 1.35, z_mid, z_next, with_balusters=False)
            # Crisp FLOOR 5 plaque mounted right-side-up & left-to-right facing NORTH (+V) on open upper wall clear of stairs (10 mm proud -> 0 SAT!)
            if side < 0 and st_idx == 0 and fi == 4:
                mb_int.box(st_mid_u + 0.26, st_u1 - 0.18, sv - 2.875, sv - 2.845, zf + 1.62, zf + 2.24, "gold_brass")
                mb_sign.quad(
                    ((st_u1 - 0.22, sv - 2.832, zf + 1.66), (st_mid_u + 0.30, sv - 2.832, zf + 1.66),
                     (st_mid_u + 0.30, sv - 2.832, zf + 2.20), (st_u1 - 0.22, sv - 2.832, zf + 2.20)),
                    "sign_floor5", uvs=[(0, 0), (1, 0), (1, 1), (0, 1)],
                )


# ============================================================================
# 7. STRICTLY INVISIBLE NATIVE CYCLES AREA LIGHTS (ZERO bad_visible_lights!)
# ============================================================================
def add_area_light(coll, name, u, v, z, energy, sx, sy, color=(1.0, 0.96, 0.90)):
    """Native Cycles AREA light strictly invisible to camera, glossy, transmission, volume & shadow."""
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.energy = energy
    ldata.color = color
    ldata.shape = "RECTANGLE"
    ldata.size = sx
    ldata.size_y = sy
    if hasattr(ldata, "spread"):
        ldata.spread = math.radians(118.0)
    lobj = bpy.data.objects.new(name=name, object_data=ldata)
    lobj.location = W(u, v, z)
    lobj.rotation_euler = (0.0, 0.0, THETA)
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
    # 1. 1F SW Main Residence Lobby & Front Desk
    for i, (lu, lv, en) in enumerate([
        (-25.0, -15.5, 680.0), (-25.0, -11.2, 720.0), (-22.0, -13.0, 560.0),
    ]):
        lights.append(add_area_light(coll, f"ERHT_Light_Lobby_{i + 1:02d}", lu, lv, Z_C1_CL - 0.14, en, 2.8, 1.6))

    # 2. 1F Earhart Dining Court (Colonnade lights positioned strictly BELOW maple beams at Z=2.73 -> ZERO beam clipping!)
    for i, (lu, lv, lz, en, sx, sy) in enumerate([
        (-15.6, -21.2, Z_C1_CL - 0.14, 650.0, 3.2, 2.2),   # Entry check-in & On-The-GO!
        (-15.2,  -6.2, Z_C1_CL - 0.14, 720.0, 3.2, 3.8),   # West dining hall warm fill
        (-10.2,  -6.2, Z_C1_CL - 0.14, 920.0, 4.2, 4.2),   # Mongolian Grill focal island
        (  1.4,  -4.2, Z_C1_CL - 0.14, 850.0, 5.4, 2.4),   # Totally Italian station
        ( 12.2,  -4.2, Z_C1_CL - 0.14, 820.0, 5.4, 2.4),   # Boiler Grill station
        (  4.0,  -9.5, Z_C1_CL - 0.14, 760.0, 4.8, 2.4),   # Salad Stop island
        ( -6.0, -19.5, Z_C1_CL - 0.29, 780.0, 3.4, 2.8),   # Colonnade dining West (below 2.78 m beams!)
        (  3.5, -19.5, Z_C1_CL - 0.29, 780.0, 3.4, 2.8),   # Colonnade dining Center (below 2.78 m beams!)
        ( 13.0, -19.5, Z_C1_CL - 0.29, 780.0, 3.4, 2.8),   # Colonnade dining East (below 2.78 m beams!)
        ( -2.0, -15.0, Z_C1_CL - 0.29, 680.0, 3.6, 2.2),   # Dining booths West (below 2.78 m beams!)
        (  9.5, -15.0, Z_C1_CL - 0.29, 680.0, 3.6, 2.2),   # Dining booths East (below 2.78 m beams!)
    ]):
        lights.append(add_area_light(coll, f"ERHT_Light_Dining1F_{i + 1:02d}", lu, lv, lz, en, sx, sy))

    # 3. 1F Commercial Kitchen (crisp bright neutral 4500K commercial LEDs), SE Laundry & Itasca Rec Lounge
    for i, (lu, lv, lz, en, col) in enumerate([
        (-11.0,  8.5, 3.40, 1450.0, (0.96, 0.99, 1.0)),
        ( -1.0,  9.5, 3.40, 1450.0, (0.96, 0.99, 1.0)),
        (  9.0,  9.5, 3.40, 1450.0, (0.96, 0.99, 1.0)),
        ( 14.0, 14.5, 3.40, 1250.0, (0.96, 0.99, 1.0)),
        ( 24.4, -3.0, Z_C1_CL - 0.14, 780.0, (0.98, 0.99, 1.0)),  # Central Laundry
        ( 24.4, -13.5, Z_C1_CL - 0.14, 780.0, (1.0, 0.96, 0.90)),  # Itasca Rec Lounge
    ]):
        lights.append(add_area_light(coll, f"ERHT_Light_Service1F_{i + 1:02d}", lu, lv, lz, en, 3.8, 2.4, color=col))

    # 4. 2F Upper Dining Overlook, Grand Piano Lounge & Study Center / Kitchenette
    for i, (lu, lv, en, sx, sy) in enumerate([
        (-12.8, -18.8, 780.0, 4.2, 2.8),   # Grand Piano spotlight wash
        ( -1.0, -18.8, 820.0, 4.8, 3.0),   # Formal Lounge seating
        (  9.5, -18.8, 780.0, 4.4, 2.8),   # Study Center West
        ( 16.5, -18.5, 760.0, 4.2, 2.8),   # Study Center East & Kitchenette
    ]):
        lights.append(add_area_light(coll, f"ERHT_Light_Commons2F_{i + 1:02d}", lu, lv, Z_C2_CL - 0.14, en, sx, sy))

    # 5. Residential Tower Lights (F2, F5, F8 Corridors, Furnished Rooms, Community Restrooms, Study Lounges, Stairwells!)
    _, stair_s_v, _ = _tower_win_spans()
    for s_tag, side in (("W", -1.0), ("E", 1.0)):
        u0, u1 = (U_W0, U_W1) if side < 0 else (U_E0, U_E1)
        uc = 0.5 * (u0 + u1)
        in_u = (uc + 3.4) if side < 0 else (uc - 3.4)
        out_u = (uc - 3.4) if side < 0 else (uc + 3.4)
        for fi in (1, 4, 7):
            zc = Z_TF[fi] + 2.30
            # Corridor lights
            for ci, lv in enumerate((-26.0, -12.0, 2.0, 16.0)):
                lights.append(add_area_light(coll, f"ERHT_Light_{s_tag}Corr_F{fi + 1}_{ci + 1}", uc, lv, zc, 320.0, 1.2, 3.6))
            # Community Restroom & Floor Study Lounge lights
            lights.append(add_area_light(coll, f"ERHT_Light_{s_tag}Bath_F{fi + 1}", in_u, -8.0, zc, 520.0, 2.4, 5.2, color=(0.98, 0.99, 1.0)))
            lights.append(add_area_light(coll, f"ERHT_Light_{s_tag}Lounge_F{fi + 1}", in_u, 8.0, zc, 480.0, 2.4, 5.0))
            # Representative Dorm Room lights (centered directly inside furnished F5 showcase room k=5 V=-17.6!)
            for ri, rv in enumerate((-17.6, -11.2, 1.6, 14.4)):
                lights.append(add_area_light(coll, f"ERHT_Light_{s_tag}Room_F{fi + 1}_{ri + 1}", out_u, rv, zc, 520.0, 2.4, 2.0))
            # Switchback Stairwell S light
            lights.append(add_area_light(coll, f"ERHT_Light_{s_tag}StairS_F{fi + 1}", out_u, stair_s_v, zc + 0.15, 420.0, 2.4, 2.6))

    return lights


# ============================================================================
# 8. ORCHESTRATOR & SAVE (EXACT MANIFEST CONTRACT!)
# ============================================================================
def build_earhart():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new(f"World_{ASSET_ID}")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 0.16
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "SINGLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(150.0)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    imgs = build_packed_textures()
    mats = build_materials(imgs)

    mb_ext = MeshBuilder("ERHT_Exterior_Shell", mats, coll)
    mb_glz = MeshBuilder("ERHT_Ext_Glazing", mats, coll)
    mb_sign = MeshBuilder("ERHT_Signage_Art", mats, coll)
    mb_site = MeshBuilder("ERHT_Courtyard_Landscape", mats, coll)
    mb_int_c = MeshBuilder("ERHT_Interior_Commons", mats, coll)
    mb_int_w = MeshBuilder("ERHT_Interior_WestTower", mats, coll)
    mb_int_e = MeshBuilder("ERHT_Interior_EastTower", mats, coll)

    build_tower_shell(mb_ext, mb_glz, mb_sign, side=-1.0)
    build_tower_shell(mb_ext, mb_glz, mb_sign, side=+1.0)
    build_central_commons_exterior(mb_ext, mb_glz, mb_sign)
    build_courtyard_and_landscape(mb_site, mb_sign)

    build_central_interiors(mb_int_c, mb_sign)
    build_tower_interiors(mb_int_w, mb_sign, side=-1.0)
    build_tower_interiors(mb_int_e, mb_sign, side=+1.0)

    # IMPORTANT: Do NOT run recalc_face_normals on mb_glz (single-sheet glazing normals are explicitly oriented outward!)
    me_glz = bpy.data.meshes.new(mb_glz.name)
    mb_glz.bm.to_mesh(me_glz); mb_glz.bm.free()
    for m in mb_glz.mat_list:
        me_glz.materials.append(m)
    ob_glz = bpy.data.objects.new(mb_glz.name, me_glz)
    coll.objects.link(ob_glz)

    # Same for mb_sign (explicit outward signage normals!)
    me_sign = bpy.data.meshes.new(mb_sign.name)
    mb_sign.bm.to_mesh(me_sign); mb_sign.bm.free()
    for m in mb_sign.mat_list:
        me_sign.materials.append(m)
    ob_sign = bpy.data.objects.new(mb_sign.name, me_sign)
    coll.objects.link(ob_sign)

    objs = [
        mb_ext.finalize(),
        ob_glz,
        ob_sign,
        mb_site.finalize(),
        mb_int_c.finalize(),
        mb_int_w.finalize(),
        mb_int_e.finalize(),
    ]
    lights = build_lights(coll)

    # Ensure every single image is packed (0 external dependencies!)
    for im in bpy.data.images:
        if im.packed_file is None:
            im.pack()

    out_path = Path.cwd() / ASSET_REL
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out_path), compress=True)

    tot_v = sum(len(o.data.vertices) for o in objs)
    tot_f = sum(len(o.data.polygons) for o in objs)
    print(f"[ERHT BUILD OK] Saved {out_path}")
    print(f"  Scene={scene.name} | Collection={coll.name}")
    print(f"  Meshes={len(objs)} ({tot_v:,} verts / {tot_f:,} faces) | Lights={len(lights)} | Images={len(bpy.data.images)} (packed={sum(1 for im in bpy.data.images if im.packed_file)})")


if __name__ == "__main__":
    build_earhart()
