"""
Second-pass 10/10 architectural builder for:
  Rank 129: Frances M. Shealy Residence Hall (SHLY, Windsor Halls Unit B, 1937)
  207 N. Russell St., West Lafayette, IN 47906
  Asset ID: massing_shealy_frances_m_residence_hall_a210e50

Architecture & exact sources verified in research/second_pass/buildings/massing_shealy_frances_m_residence_hall_a210e50/README.md:
- Official 56-vertex Purdue GIS FID 277 chevron/boomerang footprint (1,815.01 m^2)
- Official GIS floor elevations: B=-2.41m (-7.9ft), F01=1.22m (+4.0ft), F02=4.85m (+15.9ft),
  F03=7.92m (+26.0ft), F04=11.00m (+36.1ft), verified against 2018 Indiana QL2 3DEP LiDAR NDHM
  (main continuous slate ridge 17.00m, central North crow-stepped gable apex 18.37m, South courtyard
  gable 16.30m, chimneys 17.40-17.94m).
- Direct Street View (sv_01..sv_04), 16K Scholer mirror-twin close-ups (sv_05..sv_09),
  Esri z20 leaf-off aerial (esri_z20_shealy_aerial.jpg), and A2SO4 historic renovation dossier.
"""

import math
import os
import sys
import struct
import zlib
import bpy
import bmesh
from mathutils import Vector, Matrix

ASSET_ID = "massing_shealy_frances_m_residence_hall_a210e50"
SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")

# Exact Symmetry Frame anchored to GIS FID 277 North Entrance Wall (v09-v10)
OX = -595.416
OY = -134.392
THETA = 0.0050904  # +0.2917 deg CCW from +X
CT = math.cos(THETA)
ST = math.sin(THETA)
S2 = math.sqrt(2.0)
IS2 = 1.0 / S2

# Floor & Roof Elevations (meters, campus world Z; grade = 0.00)
Z_B_FL = -2.41
Z_B_CEIL = 0.96
Z_GRADE = 0.00
Z_WT = 1.18        # Indiana limestone water-table top
Z_F1 = 1.22        # 1st Floor (Grand Tudor Public Floor)
Z_F1_CEIL = 4.58
Z_F2 = 4.85        # 2nd Floor Residential
Z_F2_CEIL = 7.68
Z_F3 = 7.92        # 3rd Floor Wall-Gable Residential
Z_F3_CEIL = 10.56  # Inset strictly inside 46.2-deg sloped slate roof (>=30cm clearance!)
Z_F4 = 11.00       # 4th Floor Dormer Attic
Z_EAVE = 10.22     # Main wing slate roof eave at t = +/-6.51 m
Z_RIDGE = 17.00    # Continuous chevron slate ridge (LiDAR verified)
Z_N_PEAK = 18.37   # Central North crow-stepped gable apex (LiDAR verified)
Z_S_PEAK = 16.30   # Central South courtyard gable apex (LiDAR verified)

# Exact Wing Centerlines
U_C = 5.4025
V_RIDGE = -6.661
WALL_T = 0.42
HALF_W_MAIN = 6.51
HALF_W_END = 5.64
SLOPE_MAIN = (Z_RIDGE - Z_EAVE) / HALF_W_MAIN  # ~1.0415 (~46.2 deg steep Tudor slate)


# =============================================================================
# COORDINATE TRANSFORMS
# =============================================================================
def uv_to_world(u, v, z):
    return Vector((OX + u * CT - v * ST, OY + u * ST + v * CT, z))


def wing_to_uv(side, s, t):
    """side=+1 East Wing (SE), side=-1 West Wing (SW).
    s runs outward along wing from (side*U_C, V_RIDGE);
    t runs outward toward outer NE/NW face (+t) and courtyard (-t)."""
    u = side * (U_C + (s + t) * IS2)
    v = V_RIDGE + (-s + t) * IS2
    return (u, v)


def wing_to_world(side, s, t, z):
    u, v = wing_to_uv(side, s, t)
    return uv_to_world(u, v, z)


def roof_z_at_t(t_abs):
    return Z_RIDGE - t_abs * SLOPE_MAIN


# =============================================================================
# PACKED RGBA PNG TEXTURE SYNTHESIS (ZERO EXTERNAL IMAGE DEPENDENCIES)
# =============================================================================
def _write_png_bytes(w, h, rgba_bytes):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    raw = bytearray()
    stride = w * 4
    for y in range(h):
        raw.append(0)
        raw.extend(rgba_bytes[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b""))


def pack_rgba_image(name, w, h, buf):
    import tempfile
    png_data = _write_png_bytes(w, h, buf)
    tmp = os.path.join(tempfile.gettempdir(), f"{name}.png")
    with open(tmp, "wb") as f:
        f.write(png_data)
    img = bpy.data.images.load(tmp, check_existing=False)
    img.name = name
    img.pack()
    try:
        os.remove(tmp)
    except OSError:
        pass
    return img


def _make_canvas(w, h, r, g, b, a=255):
    return bytearray([r, g, b, a] * (w * h))


def _set_px(buf, w, h, x, y, r, g, b, a=255):
    if 0 <= x < w and 0 <= y < h:
        idx = (y * w + x) * 4
        buf[idx] = r; buf[idx + 1] = g; buf[idx + 2] = b; buf[idx + 3] = a


def _fill_rect(buf, w, h, x0, y0, x1, y1, r, g, b, a=255):
    for y in range(max(0, int(y0)), min(h, int(y1))):
        for x in range(max(0, int(x0)), min(w, int(x1))):
            _set_px(buf, w, h, x, y, r, g, b, a)


def _fill_ellipse(buf, w, h, cx, cy, rx, ry, r, g, b, a=255):
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            if ((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2 <= 1.0:
                _set_px(buf, w, h, x, y, r, g, b, a)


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
    '9': ["01110","10001","10001","01111","00001","00001","01110"],
    '-': ["00000","00000","00000","11111","00000","00000","00000"],
    '>': ["10000","01000","00100","00010","00100","01000","10000"],
    '<': ["00001","00010","00100","01000","00100","00010","00001"],
    ' ': ["00000","00000","00000","00000","00000","00000","00000"],
    '.': ["00000","00000","00000","00000","00000","01100","01100"],
}


def _draw_text(buf, w, h, text, cx, cy, scale, r, g, b):
    text = text.upper()
    tw = len(text) * 6 * scale - scale
    x0 = int(cx - tw / 2)
    y0 = int(cy - 3.5 * scale)
    for ci, ch in enumerate(text):
        glyph = FONT_5X7.get(ch, FONT_5X7[' '])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == '1':
                    _fill_rect(buf, w, h,
                               x0 + (ci * 6 + gx) * scale, y0 + gy * scale,
                               x0 + (ci * 6 + gx + 1) * scale, y0 + (gy + 1) * scale,
                               r, g, b)


def build_packed_textures():
    imgs = {}

    # 1. Bronze Building Name Plaque ("SHEALY HALL / 1937")
    w, h = 512, 256
    buf = _make_canvas(w, h, 72, 50, 32)
    _fill_rect(buf, w, h, 14, 14, w - 14, h - 14, 178, 138, 72)
    _fill_rect(buf, w, h, 24, 24, w - 24, h - 24, 58, 39, 25)
    _draw_text(buf, w, h, "FRANCES M.", w // 2, 74, 5, 224, 186, 108)
    _draw_text(buf, w, h, "SHEALY HALL", w // 2, 138, 7, 236, 198, 120)
    _draw_text(buf, w, h, "WINDSOR  1937", w // 2, 200, 4, 205, 168, 96)
    imgs["SHLY_Plaque_Tex"] = pack_rgba_image("SHLY_Plaque_Tex", w, h, buf)

    # 2. Carved Indiana Limestone Heraldic Lion-and-Shield Overdoor Relief (sculpted Gothic architectural relief!)
    w, h = 512, 384
    buf = _make_canvas(w, h, 188, 178, 156)
    # Recessed stepped Gothic stone frame & inner chamfer shadow
    _fill_rect(buf, w, h, 8, 8, w - 8, h - 8, 122, 111, 93)
    _fill_rect(buf, w, h, 18, 18, w - 18, h - 18, 202, 192, 170)
    _fill_rect(buf, w, h, 30, 30, w - 30, h - 30, 132, 121, 102)
    _fill_rect(buf, w, h, 38, 38, w - 38, h - 38, 166, 155, 134)
    # Subtle stone grain & carved Gothic recessed arch field
    for y in range(44, h - 44):
        for x in range(44, w - 44):
            dx = (x - 256) / 185.0
            dy = (y - 196) / 140.0
            if dx * dx + dy * dy < 1.0:
                sh = int(8 * math.sin(x * 0.08) * math.cos(y * 0.08))
                _set_px(buf, w, h, x, y, 152 + sh, 141 + sh, 121 + sh)
    # Corner carved Gothic foliate Tudor roses
    for cx, cy in [(72, 72), (w - 72, 72), (72, h - 72), (w - 72, h - 72)]:
        _fill_ellipse(buf, w, h, cx + 4, cy + 4, 24, 24, 102, 91, 74)
        _fill_ellipse(buf, w, h, cx, cy, 22, 22, 208, 198, 175)
        for ang in range(0, 360, 72):
            rx = cx + int(11 * math.cos(math.radians(ang)))
            ry = cy + int(11 * math.sin(math.radians(ang)))
            _fill_ellipse(buf, w, h, rx, ry, 8, 8, 182, 171, 148)
            _fill_ellipse(buf, w, h, rx, ry, 5, 5, 220, 210, 188)
        _fill_ellipse(buf, w, h, cx, cy, 6, 6, 122, 110, 92)
    # Sculpted heraldic Gothic shield (center-right) with bevel border, vertical pale & triple chevrons
    for y in range(86, 308):
        t = (y - 86) / 222.0
        half = 74 if t < 0.48 else int(74 * max(0.0, 1.0 - ((t - 0.48) / 0.52) ** 1.45))
        _fill_rect(buf, w, h, 310 - half - 5, y + 6, 310 + half + 9, y + 7, 90, 79, 63)
        _fill_rect(buf, w, h, 304 - half, y, 304 + half, y + 1, 218, 208, 186)
        if half > 14 and 100 < y < 292:
            _fill_rect(buf, w, h, 304 - half + 11, y, 304 + half - 11, y + 1, 178, 167, 145)
        if half > 22 and 108 < y < 282:
            _fill_rect(buf, w, h, 304 - half + 16, y, 304 + half - 16, y + 1, 196, 185, 163)
    # Carved heraldic cross & fleur-de-lis relief inside shield
    _fill_rect(buf, w, h, 297, 108, 311, 276, 124, 112, 94)
    _fill_rect(buf, w, h, 248, 164, 360, 178, 124, 112, 94)
    _fill_rect(buf, w, h, 300, 112, 308, 272, 222, 212, 190)
    _fill_rect(buf, w, h, 252, 167, 356, 175, 222, 212, 190)
    for qx, qy in [(274, 138), (334, 138), (274, 212), (334, 212)]:
        _fill_ellipse(buf, w, h, qx + 2, qy + 2, 10, 10, 108, 96, 78)
        _fill_ellipse(buf, w, h, qx, qy, 9, 9, 216, 206, 184)
    # Sculpted heraldic lion rampant (smooth layered stone relief holding left edge of shield)
    for dx, dy, c in [(6, 6, (92, 81, 65)), (0, 0, (216, 206, 184))]:
        # Flowing heraldic S-curve tail & tuft
        for ti in range(18):
            tf = ti / 17.0
            tx = int(124 - 24 * math.sin(tf * math.pi * 1.35) + 18 * tf)
            ty = int(265 - 125 * tf)
            _fill_ellipse(buf, w, h, tx + dx, ty + dy, 9, 9, *c)
        _fill_ellipse(buf, w, h, 116 + dx, 136 + dy, 14, 12, *c)
        # Haunches, tapered waist, muscular chest & mane
        _fill_ellipse(buf, w, h, 160 + dx, 256 + dy, 30, 38, *c)
        _fill_ellipse(buf, w, h, 172 + dx, 210 + dy, 24, 34, *c)
        _fill_ellipse(buf, w, h, 180 + dx, 166 + dy, 34, 36, *c)
        # Crowned lion head & sculpted mane tufts
        _fill_ellipse(buf, w, h, 186 + dx, 116 + dy, 28, 26, *c)
        _fill_ellipse(buf, w, h, 208 + dx, 118 + dy, 16, 12, *c)
        for ma in range(120, 260, 28):
            mx = 178 + int(28 * math.cos(math.radians(ma)))
            my = 122 + int(28 * math.sin(math.radians(ma)))
            _fill_ellipse(buf, w, h, mx + dx, my + dy, 11, 11, *c)
        # Forelimbs reaching onto shield + hind legs grounded
        for lx0, ly0, lx1, ly1, rad in [
            (196, 152, 242, 136, 10), (194, 188, 244, 198, 10),
            (164, 276, 146, 304, 10), (180, 266, 218, 296, 10),
        ]:
            for step in range(9):
                sf = step / 8.0
                _fill_ellipse(buf, w, h, int(lx0 + (lx1 - lx0) * sf) + dx, int(ly0 + (ly1 - ly0) * sf) + dy, rad, rad, *c)
    # Highlight modeling on lion face, mane & chest
    _fill_ellipse(buf, w, h, 188, 112, 16, 14, 228, 218, 196)
    _fill_ellipse(buf, w, h, 182, 162, 18, 18, 224, 214, 192)
    imgs["SHLY_LionShield_Tex"] = pack_rgba_image("SHLY_LionShield_Tex", w, h, buf)

    # 2b. Carved Indiana Limestone Gothic Quatrefoil & Shield Oriel Spandrel Medallion (sv_05!)
    w, h = 256, 256
    buf = _make_canvas(w, h, 184, 173, 150)
    _fill_rect(buf, w, h, 10, 10, w - 10, h - 10, 116, 104, 86)
    _fill_rect(buf, w, h, 22, 22, w - 22, h - 22, 202, 191, 168)
    _fill_rect(buf, w, h, 34, 34, w - 34, h - 34, 146, 134, 114)
    # Recessed carved Gothic quatrefoil lobes
    for cx, cy in [(128, 76), (128, 180), (76, 128), (180, 128)]:
        _fill_ellipse(buf, w, h, cx + 3, cy + 3, 40, 40, 96, 84, 68)
        _fill_ellipse(buf, w, h, cx, cy, 36, 36, 172, 160, 138)
    _fill_ellipse(buf, w, h, 128, 128, 52, 52, 168, 156, 134)
    # Raised central heraldic shield inside quatrefoil
    for y in range(74, 188):
        t = (y - 74) / 114.0
        half = 38 if t < 0.52 else int(38 * max(0.0, 1.0 - ((t - 0.52) / 0.48) ** 1.35))
        _fill_rect(buf, w, h, 132 - half - 4, y + 4, 132 + half + 5, y + 5, 86, 74, 58)
        _fill_rect(buf, w, h, 128 - half, y, 128 + half, y + 1, 218, 208, 184)
    _fill_rect(buf, w, h, 123, 86, 133, 170, 118, 106, 88)
    _fill_rect(buf, w, h, 98, 118, 158, 128, 118, 106, 88)
    imgs["SHLY_OrielShield_Tex"] = pack_rgba_image("SHLY_OrielShield_Tex", w, h, buf)

    # 3. Lobby Geometric Mosaic Tile Texture (cream, warm buff, charcoal border)
    w, h = 512, 512
    buf = _make_canvas(w, h, 214, 204, 184)
    tile = 32
    for gy in range(0, h, tile):
        for gx in range(0, w, tile):
            is_dark = ((gx // tile + gy // tile) % 4 == 0)
            is_mid = ((gx // tile + gy // tile) % 2 == 1)
            c = (74, 72, 68) if is_dark else ((188, 176, 154) if is_mid else (222, 213, 194))
            _fill_rect(buf, w, h, gx + 2, gy + 2, gx + tile - 2, gy + tile - 2, *c)
    imgs["SHLY_Mosaic_Tex"] = pack_rgba_image("SHLY_Mosaic_Tex", w, h, buf)

    # 4a. Refined Victorian Persian Oriental Rug (F1 Lobby — muted deep burgundy, antique gold & navy diamond trellis, NO bullseye!)
    w, h = 512, 384
    buf = _make_canvas(w, h, 78, 24, 26)
    _fill_rect(buf, w, h, 10, 10, w - 10, h - 10, 148, 122, 74)
    _fill_rect(buf, w, h, 18, 18, w - 18, h - 18, 28, 36, 52)
    _fill_rect(buf, w, h, 42, 42, w - 42, h - 42, 148, 122, 74)
    _fill_rect(buf, w, h, 50, 50, w - 50, h - 50, 88, 28, 28)
    _fill_rect(buf, w, h, 60, 60, w - 60, h - 60, 134, 110, 68)
    _fill_rect(buf, w, h, 66, 66, w - 66, h - 66, 82, 26, 26)
    for x in range(24, w - 24, 18):
        _fill_rect(buf, w, h, x, 24, x + 8, 36, 152, 126, 76)
        _fill_rect(buf, w, h, x, h - 36, x + 8, h - 24, 152, 126, 76)
    for y in range(24, h - 24, 18):
        _fill_rect(buf, w, h, 24, y, 36, y + 8, 152, 126, 76)
        _fill_rect(buf, w, h, w - 36, y, w - 24, y + 8, 152, 126, 76)
    # Subtle woven floral lattice across field (no target bullseye!)
    for gy in range(86, h - 86, 36):
        for gx in range(86, w - 86, 42):
            _fill_ellipse(buf, w, h, gx, gy, 10, 8, 128, 102, 62)
            _fill_ellipse(buf, w, h, gx, gy, 5, 4, 34, 42, 58)
    # Subtle diamond center cartouche
    for dy in range(-48, 49):
        hw_d = int((48 - abs(dy)) * 1.45)
        _fill_rect(buf, w, h, w // 2 - hw_d, h // 2 + dy, w // 2 + hw_d, h // 2 + dy + 1, 34, 42, 58)
        if hw_d > 14:
            _fill_rect(buf, w, h, w // 2 - hw_d + 10, h // 2 + dy, w // 2 + hw_d - 10, h // 2 + dy + 1, 146, 120, 72)
        if hw_d > 26:
            _fill_rect(buf, w, h, w // 2 - hw_d + 20, h // 2 + dy, w // 2 + hw_d - 20, h // 2 + dy + 1, 86, 28, 28)
    imgs["SHLY_Rug_Tex"] = pack_rgba_image("SHLY_Rug_Tex", w, h, buf)

    # 4b. Refined Sage-Forest & Antique-Gold Tudor Aubusson Parlor Rug (F1 East Parlor & 2F/3F Oriel Lounges!)
    w, h = 512, 384
    buf = _make_canvas(w, h, 44, 62, 50)
    _fill_rect(buf, w, h, 14, 14, w - 14, h - 14, 178, 158, 114)
    _fill_rect(buf, w, h, 24, 24, w - 24, h - 24, 52, 74, 58)
    _fill_rect(buf, w, h, 48, 48, w - 48, h - 48, 188, 170, 128)
    _fill_rect(buf, w, h, 56, 56, w - 56, h - 56, 198, 186, 156)
    _fill_rect(buf, w, h, 68, 68, w - 68, h - 68, 54, 76, 60)
    _fill_rect(buf, w, h, 74, 74, w - 74, h - 74, 192, 180, 150)
    for x in range(30, w - 30, 22):
        _fill_rect(buf, w, h, x, 30, x + 10, 42, 178, 158, 114)
        _fill_rect(buf, w, h, x, h - 42, x + 10, h - 30, 178, 158, 114)
    for gy in range(96, h - 96, 40):
        for gx in range(96, w - 96, 48):
            _fill_ellipse(buf, w, h, gx, gy, 12, 9, 168, 154, 122)
            _fill_ellipse(buf, w, h, gx, gy, 6, 5, 62, 82, 66)
    imgs["SHLY_Rug_Parlor_Tex"] = pack_rgba_image("SHLY_Rug_Parlor_Tex", w, h, buf)

    # 4c. Soft Oatmeal-Taupe & Navy Collegiate Woven Flatweave Dorm Rug (F2/F3 Bedrooms & F4 Attic Suites!)
    w, h = 512, 384
    buf = _make_canvas(w, h, 168, 156, 138)
    for y in range(0, h, 6):
        sh = 8 if (y // 6) % 2 == 0 else -6
        _fill_rect(buf, w, h, 0, y, w, y + 6, 168 + sh, 156 + sh, 138 + sh)
    # Crisp woven navy & slate end bands (modern collegiate flatweave)
    for bx0, bx1, col in [(22, 42, (36, 48, 72)), (48, 56, (132, 114, 84)), (62, 74, (36, 48, 72))]:
        _fill_rect(buf, w, h, bx0, 14, bx1, h - 14, *col)
        _fill_rect(buf, w, h, w - bx1, 14, w - bx0, h - 14, *col)
    _fill_rect(buf, w, h, 14, 14, w - 14, 24, 52, 62, 82)
    _fill_rect(buf, w, h, 14, h - 24, w - 14, h - 14, 52, 62, 82)
    imgs["SHLY_Rug_Dorm_Tex"] = pack_rgba_image("SHLY_Rug_Dorm_Tex", w, h, buf)

    # 4d. Engraved Brushed-Brass Corridor Room Number Plaques (201, 202, 204, 206, 301, 302)
    for rnum in ["201", "202", "204", "206", "301", "302"]:
        pw, ph = 192, 96
        pbuf = _make_canvas(pw, ph, 54, 42, 26)
        _fill_rect(pbuf, pw, ph, 6, 6, pw - 6, ph - 6, 196, 158, 78)
        _fill_rect(pbuf, pw, ph, 12, 12, pw - 12, ph - 12, 212, 174, 92)
        _draw_text(pbuf, pw, ph, rnum, pw // 2, 48, 6, 38, 28, 18)
        imgs[f"SHLY_Rm_{rnum}"] = pack_rgba_image(f"SHLY_Rm_{rnum}", pw, ph, pbuf)

    # 5a. Lobby Overmantel Painting: "Purdue Bell Tower in Autumn" (rich painterly composition)
    w, h = 384, 512
    buf = _make_canvas(w, h, 232, 225, 210)
    _fill_rect(buf, w, h, 22, 22, w - 22, h - 22, 186, 174, 150)
    _fill_rect(buf, w, h, 34, 34, w - 34, h - 86, 118, 150, 188)
    # Warm golden autumn sunset sky gradient
    for y in range(34, 320):
        t = (y - 34) / 286.0
        r = int(96 + 132 * t)
        g = int(132 + 78 * t)
        b = int(182 - 38 * t)
        _fill_rect(buf, w, h, 34, y, w - 34, y + 1, r, g, b)
    # Soft clouds
    for cx, cy, rx, ry in [(105, 110, 46, 16), (285, 135, 54, 18), (150, 158, 36, 12)]:
        _fill_ellipse(buf, w, h, cx, cy, rx, ry, 238, 224, 198)
    # Distant campus treeline & autumn lawn
    _fill_rect(buf, w, h, 34, 318, w - 34, h - 86, 74, 96, 54)
    for tx, ty, tr, col in [(76, 318, 44, (148, 72, 28)), (128, 324, 38, (186, 118, 34)),
                            (260, 322, 42, (168, 86, 26)), (312, 316, 46, (124, 62, 24)),
                            (96, 336, 30, (92, 108, 44)), (290, 334, 34, (194, 138, 42))]:
        _fill_ellipse(buf, w, h, tx, ty, tr, int(tr * 0.85), *col)
    # Iconic Purdue Bell Tower brick spire + arched belfry + clock faces + stone bands
    _fill_rect(buf, w, h, 166, 136, 218, 368, 136, 54, 36)
    _fill_rect(buf, w, h, 160, 336, 224, 376, 146, 62, 40)
    _fill_rect(buf, w, h, 162, 130, 222, 144, 212, 200, 174)  # Belfry cornice
    _fill_rect(buf, w, h, 162, 214, 222, 224, 212, 200, 174)
    _fill_rect(buf, w, h, 176, 148, 208, 210, 42, 32, 26)     # Dark belfry arch
    _fill_ellipse(buf, w, h, 192, 256, 14, 14, 236, 228, 208)  # Clock face
    _fill_rect(buf, w, h, 191, 246, 194, 258, 42, 36, 32)
    _fill_rect(buf, w, h, 192, 255, 201, 258, 42, 36, 32)
    # Steep carillon spire & finial
    for y in range(62, 132):
        sp = int((y - 62) * 0.42)
        _fill_rect(buf, w, h, 192 - sp, y, 192 + sp, y + 1, 68, 72, 76)
    _fill_rect(buf, w, h, 190, 46, 194, 66, 204, 172, 86)
    # Stone walkway & gilded museum caption plate
    for y in range(374, h - 86):
        pw = int(14 + (y - 374) * 0.45)
        _fill_rect(buf, w, h, 192 - pw, y, 192 + pw, y + 1, 198, 190, 172)
    _fill_rect(buf, w, h, 86, 444, w - 86, 480, 178, 144, 72)
    _draw_text(buf, w, h, "PURDUE  1937", w // 2, 462, 3, 46, 32, 18)
    imgs["SHLY_Art_Lobby"] = pack_rgba_image("SHLY_Art_Lobby", w, h, buf)

    # 5b. Study Hall Architectural Ink Elevation Drawing ("WINDSOR HALLS - W. SCHOLER 1937")
    w, h = 512, 384
    buf = _make_canvas(w, h, 234, 224, 198)
    _fill_rect(buf, w, h, 16, 16, w - 16, h - 16, 62, 48, 36)
    _fill_rect(buf, w, h, 22, 22, w - 22, h - 22, 236, 226, 202)
    _fill_rect(buf, w, h, 30, 30, w - 30, h - 30, 118, 98, 76)
    _fill_rect(buf, w, h, 33, 33, w - 33, h - 33, 238, 228, 204)
    # Fine sepia elevation drawing of Shealy Hall chevron roof, gables, chimneys & oriel
    ink = (56, 44, 34)
    wash = (176, 142, 116)
    slate = (118, 122, 128)
    _fill_rect(buf, w, h, 64, 172, 448, 276, *wash)
    _fill_rect(buf, w, h, 64, 112, 448, 172, *slate)
    # Central triangular gable & 4 wing gables
    for gx, gw, gh in [(256, 56, 98), (112, 34, 52), (176, 42, 64), (336, 42, 64), (400, 34, 52)]:
        for dy in range(gh):
            sp = int(gw * dy / max(gh, 1))
            _fill_rect(buf, w, h, gx - sp, 172 - gh + dy, gx + sp, 173 - gh + dy, *wash)
            _fill_rect(buf, w, h, gx - sp - 2, 172 - gh + dy, gx - sp + 2, 173 - gh + dy, *ink)
            _fill_rect(buf, w, h, gx + sp - 2, 172 - gh + dy, gx + sp + 2, 173 - gh + dy, *ink)
    # Central limestone oriel & rhythmic elevation windows
    _fill_rect(buf, w, h, 238, 148, 274, 242, 224, 214, 192)
    _fill_rect(buf, w, h, 246, 242, 266, 276, *ink)
    for wx in range(84, 434, 28):
        if abs(wx - 256) < 24:
            continue
        for wy in (188, 216, 244):
            _fill_rect(buf, w, h, wx, wy, wx + 14, wy + 18, *ink)
            _fill_rect(buf, w, h, wx + 2, wy + 2, wx + 12, wy + 16, 210, 206, 196)
    _fill_rect(buf, w, h, 50, 276, 462, 280, *ink)  # Ground line
    _draw_text(buf, w, h, "FRANCES M. SHEALY HALL", w // 2, 314, 3, *ink)
    _draw_text(buf, w, h, "WALTER SCHOLER ARCHITECT  1937", w // 2, 344, 2, 96, 78, 60)
    imgs["SHLY_Art_Study"] = pack_rgba_image("SHLY_Art_Study", w, h, buf)

    # 5c. Parlor Overmantel Painting: "Wabash Valley Golden Autumn Landscape"
    w, h = 512, 384
    buf = _make_canvas(w, h, 224, 214, 192)
    _fill_rect(buf, w, h, 20, 20, w - 20, h - 20, 176, 148, 86)
    _fill_rect(buf, w, h, 28, 28, w - 28, h - 28, 142, 172, 204)
    # Layered sky glow
    for y in range(28, 210):
        t = (y - 28) / 182.0
        _fill_rect(buf, w, h, 28, y, w - 28, y + 1,
                   int(108 + 124 * t), int(146 + 76 * t), int(196 - 42 * t))
    # Distant rolling Indiana hills
    for x in range(28, w - 28):
        hy = int(202 - 22 * math.sin(x * 0.014) - 10 * math.cos(x * 0.031))
        _fill_rect(buf, w, h, x, hy, x + 1, 244, 92, 108, 82)
        hy2 = int(226 - 14 * math.cos(x * 0.018 + 1.2))
        _fill_rect(buf, w, h, x, hy2, x + 1, 268, 72, 92, 52)
    # Winding Wabash river + reflections
    for y in range(256, h - 28):
        t = (y - 256) / 100.0
        _fill_rect(buf, w, h, 28, y, w - 28, y + 1,
                   int(66 + 44 * (1 - t)), int(96 + 32 * (1 - t)), int(74 + 14 * (1 - t)))
        rc = int(256 + 42 * math.sin(t * 2.6))
        rw = int(34 + 68 * t)
        _fill_rect(buf, w, h, rc - rw, y, rc + rw, y + 1,
                   int(102 + 56 * (1 - t)), int(134 + 34 * (1 - t)), int(158 + 18 * (1 - t)))
    # Rich autumn maple & oak canopy clusters in foreground
    for cx, cy, rx, ry, col in [
        (82, 232, 54, 46, (154, 62, 24)), (134, 248, 42, 36, (198, 128, 32)),
        (418, 224, 58, 52, (132, 54, 22)), (368, 244, 44, 38, (186, 104, 28)),
        (68, 272, 36, 30, (86, 98, 42)), (438, 268, 40, 34, (112, 82, 32))
    ]:
        _fill_ellipse(buf, w, h, cx, cy, rx, ry, *col)
    imgs["SHLY_Art_Parlor"] = pack_rgba_image("SHLY_Art_Parlor", w, h, buf)

    # 5d. Dorm Room Collegiate Framed Print: "Purdue Heritage Crest"
    w, h = 384, 512
    buf = _make_canvas(w, h, 232, 226, 212)
    _fill_rect(buf, w, h, 24, 24, w - 24, h - 24, 28, 26, 24)
    _fill_rect(buf, w, h, 36, 36, w - 36, h - 36, 188, 152, 74)
    _fill_rect(buf, w, h, 44, 44, w - 44, h - 44, 32, 28, 24)
    # Old-gold heraldic shield in center
    for y in range(130, 320):
        t = (y - 130) / 190.0
        half = 86 if t < 0.55 else int(86 * max(0.0, 1.0 - ((t - 0.55) / 0.45) ** 1.35))
        _fill_rect(buf, w, h, 192 - half, y, 192 + half, y + 1, 206, 168, 82)
        if half > 14 and 144 < y < 300:
            _fill_rect(buf, w, h, 192 - half + 12, y, 192 + half - 12, y + 1, 34, 30, 26)
    _draw_text(buf, w, h, "P", w // 2, 215, 13, 218, 180, 92)
    _draw_text(buf, w, h, "PURDUE", w // 2, 86, 6, 228, 194, 108)
    _draw_text(buf, w, h, "WINDSOR  HALLS", w // 2, 376, 3, 226, 218, 198)
    _draw_text(buf, w, h, "EST.  1869", w // 2, 424, 4, 204, 168, 86)
    imgs["SHLY_Art_Dorm"] = pack_rgba_image("SHLY_Art_Dorm", w, h, buf)

    # 6. Windsor Underground Tunnel Directional Sign
    w, h = 512, 256
    buf = _make_canvas(w, h, 38, 34, 30)
    _fill_rect(buf, w, h, 12, 12, w - 12, h - 12, 196, 164, 92)
    _fill_rect(buf, w, h, 20, 20, w - 20, h - 20, 32, 28, 26)
    _draw_text(buf, w, h, "WINDSOR TUNNELS", w // 2, 58, 4, 224, 188, 102)
    _draw_text(buf, w, h, "< WOOD   WARREN >", w // 2, 126, 4, 240, 236, 224)
    _draw_text(buf, w, h, "DINING COURT  DUHME", w // 2, 194, 3, 216, 210, 196)
    imgs["SHLY_TunnelSign_Tex"] = pack_rgba_image("SHLY_TunnelSign_Tex", w, h, buf)

    return imgs


# =============================================================================
# PROCEDURAL PBR MATERIALS (CYCLES, NON-TIR THIN-SHEET GLAZING)
# =============================================================================
def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def _add_noise_var(nt, bsdf, c1, c2, scale=12.0, rough=0.75, bump_str=0.12, bump_scale=24.0):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[0].color = (*c1, 1.0)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (*c2, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough

    if bump_str > 0.0:
        n2 = nt.nodes.new("ShaderNodeTexNoise")
        n2.inputs["Scale"].default_value = bump_scale
        n2.inputs["Detail"].default_value = 8.0
        nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        bump.inputs["Distance"].default_value = 0.015
        nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def build_materials(imgs):
    mats = {}

    # 1. Variegated Purdue Tudor Russet-Brown Brick (UV-mapped horizontal courses, rich Purdue albedo!)
    m, nt, bsdf, _ = _new_mat("SHLY_Brick")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Scale"].default_value = 3.8
    brick.inputs["Mortar Size"].default_value = 0.018
    brick.inputs["Mortar Smooth"].default_value = 0.12
    brick.inputs["Brick Width"].default_value = 0.52
    brick.inputs["Row Height"].default_value = 0.19
    brick.inputs["Color1"].default_value = (0.145, 0.036, 0.020, 1.0)
    brick.inputs["Color2"].default_value = (0.072, 0.018, 0.011, 1.0)
    brick.inputs["Mortar"].default_value = (0.28, 0.25, 0.21, 1.0)
    nt.links.new(tc.outputs["UV"], brick.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.6
    noise.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 0.30
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.72, 0.68, 0.64, 1.0)
    ramp.color_ramp.elements[1].color = (1.12, 1.06, 0.98, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.16
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.30
    bump.inputs["Distance"].default_value = 0.015
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["brick"] = m

    # 2. Indiana Limestone (warm buff-cream, calibrated for sunlit Cycles AgX)
    m, nt, bsdf, _ = _new_mat("SHLY_Limestone")
    _add_noise_var(nt, bsdf, (0.42, 0.37, 0.29), (0.55, 0.49, 0.39), scale=2.2, rough=0.82, bump_str=0.14, bump_scale=18.0)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.20
    mats["limestone"] = m

    # 3. Variegated Charcoal Tudor Slate Roof Shingles (UV-mapped horizontal shingle courses!)
    m, nt, bsdf, _ = _new_mat("SHLY_Slate_Roof")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.5
    brick.inputs["Scale"].default_value = 3.2
    brick.inputs["Mortar Size"].default_value = 0.016
    brick.inputs["Brick Width"].default_value = 0.38
    brick.inputs["Row Height"].default_value = 0.26
    brick.inputs["Color1"].default_value = (0.068, 0.070, 0.074, 1.0)
    brick.inputs["Color2"].default_value = (0.125, 0.120, 0.112, 1.0)
    brick.inputs["Mortar"].default_value = (0.024, 0.025, 0.026, 1.0)
    nt.links.new(tc.outputs["UV"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.76
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.26
    bump.inputs["Distance"].default_value = 0.018
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["slate_roof"] = m

    # 4. Weathered Dark Bronze-Brown Copper (bay roofs, gutters, downspouts, flashing)
    m, nt, bsdf, _ = _new_mat("SHLY_Copper_Dark")
    _add_noise_var(nt, bsdf, (0.10, 0.075, 0.058), (0.17, 0.125, 0.095), scale=3.5, rough=0.42, bump_str=0.06)
    bsdf.inputs["Metallic"].default_value = 0.78
    mats["copper_dark"] = m

    # 5. Oxidized Verdigris Green Copper (SW wing roof cupola & gothic entry wall lantern)
    m, nt, bsdf, _ = _new_mat("SHLY_Copper_Verdigris")
    _add_noise_var(nt, bsdf, (0.14, 0.34, 0.29), (0.24, 0.46, 0.39), scale=6.0, rough=0.52, bump_str=0.08)
    bsdf.inputs["Metallic"].default_value = 0.55
    mats["verdigris"] = m

    # 6. Dark Bronze Casement Window Frame & Wrought Iron Handrails
    m, nt, bsdf, _ = _new_mat("SHLY_Bronze_Frame")
    bsdf.inputs["Base Color"].default_value = (0.045, 0.038, 0.034, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.72
    bsdf.inputs["Roughness"].default_value = 0.38
    mats["bronze"] = m

    # 7. Thin-Sheet Non-TIR Architectural Window Glass with Cycles Backfacing/Fresnel Exterior Sky Reflectance + Shadow Bypass!
    m, nt, bsdf, out = _new_mat("SHLY_Glass")
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    lp = nt.nodes.new("ShaderNodeLightPath")
    # Exterior glass branch: dark cool-tinted architectural glass w/ crisp sky Fresnel reflection
    transp_ext = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp_ext.inputs["Color"].default_value = (0.38, 0.45, 0.52, 1.0)
    gloss_ext = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss_ext.inputs["Color"].default_value = (0.76, 0.86, 0.96, 1.0)
    gloss_ext.inputs["Roughness"].default_value = 0.025
    lw_ext = nt.nodes.new("ShaderNodeLayerWeight")
    lw_ext.inputs["Blend"].default_value = 0.36
    m_ext = nt.nodes.new("ShaderNodeMath")
    m_ext.operation = 'MAXIMUM'
    m_ext.inputs[1].default_value = 0.26
    nt.links.new(lw_ext.outputs["Fresnel"], m_ext.inputs[0])
    mix_ext = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(m_ext.outputs["Value"], mix_ext.inputs["Fac"])
    nt.links.new(transp_ext.outputs["BSDF"], mix_ext.inputs[1])
    nt.links.new(gloss_ext.outputs["BSDF"], mix_ext.inputs[2])
    # Interior glass branch: crisp bright outward view from rooms
    transp_int = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp_int.inputs["Color"].default_value = (0.90, 0.94, 0.97, 1.0)
    gloss_int = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss_int.inputs["Color"].default_value = (0.92, 0.95, 0.98, 1.0)
    gloss_int.inputs["Roughness"].default_value = 0.04
    mix_int = nt.nodes.new("ShaderNodeMixShader")
    mix_int.inputs["Fac"].default_value = 0.07
    nt.links.new(transp_int.outputs["BSDF"], mix_int.inputs[1])
    nt.links.new(gloss_int.outputs["BSDF"], mix_int.inputs[2])
    # Backfacing switch: front face (exterior) -> reflective architectural glazing; back face (interior) -> clear
    mix_bf = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geom.outputs["Backfacing"], mix_bf.inputs["Fac"])
    nt.links.new(mix_ext.outputs["Shader"], mix_bf.inputs[1])
    nt.links.new(mix_int.outputs["Shader"], mix_bf.inputs[2])
    # Shadow ray bypass: allow clean sunlight into interiors without tint attenuation
    transp_sh = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp_sh.inputs["Color"].default_value = (0.96, 0.97, 0.98, 1.0)
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_sh.inputs["Fac"])
    nt.links.new(mix_bf.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(transp_sh.outputs["BSDF"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    mats["glass"] = m

    # 8. Quarter-Sawn Tudor Dark Oak (rich deep walnut-oak wainscot, colonnade, beams)
    m, nt, bsdf, _ = _new_mat("SHLY_QuarterSawn_Oak")
    _add_noise_var(nt, bsdf, (0.068, 0.032, 0.015), (0.135, 0.068, 0.032), scale=7.0, rough=0.46, bump_str=0.07)
    mats["oak_dark"] = m

    # 8b. Deep Espresso Tudor Entry Door Oak (matches sv_01 & sv_05 dark arched entry doors!)
    m, nt, bsdf, _ = _new_mat("SHLY_Entry_Door_Oak")
    _add_noise_var(nt, bsdf, (0.022, 0.010, 0.005), (0.048, 0.022, 0.011), scale=8.0, rough=0.52, bump_str=0.08)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.22
    mats["door_oak"] = m

    # 9. Warm Honey Oak (dorm desks, beds, chairs, dressers, parlor floor)
    m, nt, bsdf, _ = _new_mat("SHLY_Oak_Warm")
    _add_noise_var(nt, bsdf, (0.34, 0.19, 0.085), (0.48, 0.29, 0.14), scale=8.0, rough=0.42, bump_str=0.05)
    mats["oak_warm"] = m

    # 10. Interior Warm Cream Plaster (low-glare matte)
    m, nt, bsdf, _ = _new_mat("SHLY_Plaster")
    _add_noise_var(nt, bsdf, (0.74, 0.69, 0.60), (0.82, 0.78, 0.69), scale=4.0, rough=0.88, bump_str=0.03)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.14
    mats["plaster"] = m

    # 11. Interior Cleft Slate Floor Tile (A2SO4 colonnaded study hall)
    m, nt, bsdf, _ = _new_mat("SHLY_Slate_Floor")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 2.2
    brick.inputs["Mortar Size"].default_value = 0.014
    brick.inputs["Brick Width"].default_value = 0.50
    brick.inputs["Row Height"].default_value = 0.50
    brick.inputs["Color1"].default_value = (0.095, 0.105, 0.115, 1.0)
    brick.inputs["Color2"].default_value = (0.145, 0.150, 0.155, 1.0)
    brick.inputs["Mortar"].default_value = (0.22, 0.22, 0.22, 1.0)
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.48
    mats["slate_floor"] = m

    # 12. Residential Corridor & Dorm Carpet (warm taupe-oatmeal)
    m, nt, bsdf, _ = _new_mat("SHLY_Carpet")
    _add_noise_var(nt, bsdf, (0.28, 0.24, 0.20), (0.36, 0.31, 0.26), scale=28.0, rough=0.95, bump_str=0.10, bump_scale=60.0)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.06
    mats["carpet"] = m

    # 13. Rich Oxblood Leather / Velvet Upholstery (matte calibrated for AgX)
    m, nt, bsdf, _ = _new_mat("SHLY_Leather_Oxblood")
    _add_noise_var(nt, bsdf, (0.065, 0.010, 0.010), (0.11, 0.018, 0.016), scale=12.0, rough=0.68, bump_str=0.05)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.12
    mats["oxblood"] = m

    # 14. Deep Forest Green Velvet / Study Chairs & Banker Shades
    m, nt, bsdf, _ = _new_mat("SHLY_Fabric_Green")
    _add_noise_var(nt, bsdf, (0.012, 0.058, 0.028), (0.022, 0.088, 0.042), scale=16.0, rough=0.92, bump_str=0.06)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.06
    mats["green_fabric"] = m

    # 15. Purdue Old Gold & Navy Bed Linens / Bedding
    m, nt, bsdf, _ = _new_mat("SHLY_Linen_Cream")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.83, 0.77, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.90
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.05
    mats["linen"] = m

    m, nt, bsdf, _ = _new_mat("SHLY_Duvet_Navy")
    _add_noise_var(nt, bsdf, (0.025, 0.042, 0.095), (0.042, 0.065, 0.135), scale=16.0, rough=0.93, bump_str=0.05)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.06
    mats["duvet_navy"] = m

    m, nt, bsdf, _ = _new_mat("SHLY_Duvet_Burgundy")
    _add_noise_var(nt, bsdf, (0.12, 0.018, 0.026), (0.18, 0.032, 0.042), scale=16.0, rough=0.93, bump_str=0.05)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.06
    mats["duvet_burgundy"] = m

    # 16. Brushed Brass (chandeliers, sconces, banker lamps, hardware)
    m, nt, bsdf, _ = _new_mat("SHLY_Brass")
    bsdf.inputs["Base Color"].default_value = (0.76, 0.56, 0.22, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.92
    bsdf.inputs["Roughness"].default_value = 0.26
    mats["brass"] = m

    # 17. Brushed Stainless Steel & Chrome (washers, bathroom fixtures)
    m, nt, bsdf, _ = _new_mat("SHLY_Chrome")
    bsdf.inputs["Base Color"].default_value = (0.78, 0.80, 0.82, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.92
    bsdf.inputs["Roughness"].default_value = 0.22
    mats["chrome"] = m

    # 18. Bathroom Ceramic Tile & Porcelain & Mirror
    m, nt, bsdf, _ = _new_mat("SHLY_Bath_Tile")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 4.5
    brick.inputs["Mortar Size"].default_value = 0.015
    brick.inputs["Brick Width"].default_value = 0.45
    brick.inputs["Row Height"].default_value = 0.25
    brick.inputs["Color1"].default_value = (0.82, 0.80, 0.75, 1.0)
    brick.inputs["Color2"].default_value = (0.78, 0.76, 0.71, 1.0)
    brick.inputs["Mortar"].default_value = (0.55, 0.54, 0.50, 1.0)
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.25
    mats["bath_tile"] = m

    m, nt, bsdf, _ = _new_mat("SHLY_Porcelain")
    bsdf.inputs["Base Color"].default_value = (0.90, 0.89, 0.87, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.14
    mats["porcelain"] = m

    m, nt, bsdf, _ = _new_mat("SHLY_Mirror")
    bsdf.inputs["Base Color"].default_value = (0.94, 0.95, 0.96, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.02
    mats["mirror"] = m

    m, nt, bsdf, _ = _new_mat("SHLY_Washer_Porthole")
    bsdf.inputs["Base Color"].default_value = (0.04, 0.05, 0.06, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.35
    bsdf.inputs["Roughness"].default_value = 0.08
    mats["washer_porthole"] = m

    # 19. Warm Lamp Shade / Hearth Ember Glow (accent only; room lighting is native AREA lights)
    m, nt, bsdf, _ = _new_mat("SHLY_Lamp_Shade")
    bsdf.inputs["Base Color"].default_value = (0.94, 0.86, 0.68, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.60
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.82, 0.52, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 1.6
    mats["lamp_shade"] = m

    m, nt, bsdf, _ = _new_mat("SHLY_Hearth_Glow")
    bsdf.inputs["Base Color"].default_value = (0.95, 0.36, 0.06, 1.0)
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.42, 0.08, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 6.5
    mats["hearth_glow"] = m

    # 20. Site Concrete Walkways, Mulch & Boxwood Shrubs
    m, nt, bsdf, _ = _new_mat("SHLY_Concrete")
    _add_noise_var(nt, bsdf, (0.50, 0.48, 0.44), (0.62, 0.60, 0.55), scale=3.0, rough=0.88, bump_str=0.08)
    mats["concrete"] = m

    m, nt, bsdf, _ = _new_mat("SHLY_Mulch")
    _add_noise_var(nt, bsdf, (0.055, 0.036, 0.022), (0.095, 0.062, 0.038), scale=18.0, rough=0.95, bump_str=0.22)
    mats["mulch"] = m

    m, nt, bsdf, _ = _new_mat("SHLY_Foliage")
    _add_noise_var(nt, bsdf, (0.012, 0.038, 0.009), (0.032, 0.080, 0.020), scale=18.0, rough=0.90, bump_str=0.42, bump_scale=48.0)
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.06
    mats["foliage"] = m

    # 20b. Additional Interior Accent Materials (Gym Rubber, Mechanical Boiler Steel, Pool Baize, Dark Screen)
    m, nt, bsdf, _ = _new_mat("SHLY_Rubber_Gym")
    _add_noise_var(nt, bsdf, (0.04, 0.042, 0.046), (0.08, 0.084, 0.090), scale=45.0, rough=0.84, bump_str=0.08)
    mats["rubber_gym"] = m

    m, nt, bsdf, _ = _new_mat("SHLY_Boiler_Steel")
    _add_noise_var(nt, bsdf, (0.09, 0.14, 0.17), (0.14, 0.20, 0.24), scale=6.0, rough=0.45, bump_str=0.05)
    bsdf.inputs["Metallic"].default_value = 0.65
    mats["boiler_steel"] = m

    m, nt, bsdf, _ = _new_mat("SHLY_Screen_Dark")
    bsdf.inputs["Base Color"].default_value = (0.02, 0.025, 0.032, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.12
    mats["screen_dark"] = m

    # 21. Image-Mapped Materials (Packed RGBA)
    def _img_mat(mname, img_key, rough=0.55, metal=0.0):
        m, nt, bsdf, _ = _new_mat(mname)
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = imgs[img_key]
        tex.extension = 'CLIP' if "Mosaic" not in img_key else 'REPEAT'
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if "Specular IOR Level" in bsdf.inputs and rough > 0.7:
            bsdf.inputs["Specular IOR Level"].default_value = 0.08
        return m

    mats["plaque_tex"] = _img_mat("SHLY_Plaque_Mat", "SHLY_Plaque_Tex", rough=0.32, metal=0.65)
    mats["lion_tex"] = _img_mat("SHLY_LionShield_Mat", "SHLY_LionShield_Tex", rough=0.78, metal=0.0)
    mats["oriel_shield_tex"] = _img_mat("SHLY_OrielShield_Mat", "SHLY_OrielShield_Tex", rough=0.78, metal=0.0)
    mats["mosaic_tex"] = _img_mat("SHLY_Mosaic_Mat", "SHLY_Mosaic_Tex", rough=0.38, metal=0.0)
    mats["rug_tex"] = _img_mat("SHLY_Rug_Mat", "SHLY_Rug_Tex", rough=0.94, metal=0.0)
    mats["rug_parlor"] = _img_mat("SHLY_Rug_Parlor_Mat", "SHLY_Rug_Parlor_Tex", rough=0.94, metal=0.0)
    mats["rug_dorm"] = _img_mat("SHLY_Rug_Dorm_Mat", "SHLY_Rug_Dorm_Tex", rough=0.95, metal=0.0)
    for rnum in ["201", "202", "204", "206", "301", "302"]:
        mats[f"rm_{rnum}"] = _img_mat(f"SHLY_Rm_{rnum}_Mat", f"SHLY_Rm_{rnum}", rough=0.32, metal=0.78)
    mats["art_lobby"] = _img_mat("SHLY_Art_Lobby_Mat", "SHLY_Art_Lobby", rough=0.45, metal=0.0)
    mats["art_study"] = _img_mat("SHLY_Art_Study_Mat", "SHLY_Art_Study", rough=0.52, metal=0.0)
    mats["art_parlor"] = _img_mat("SHLY_Art_Parlor_Mat", "SHLY_Art_Parlor", rough=0.45, metal=0.0)
    mats["art_dorm"] = _img_mat("SHLY_Art_Dorm_Mat", "SHLY_Art_Dorm", rough=0.48, metal=0.0)
    mats["art_tex"] = mats["art_lobby"]
    mats["tunnel_sign_tex"] = _img_mat("SHLY_TunnelSign_Mat", "SHLY_TunnelSign_Tex", rough=0.42, metal=0.1)

    return mats


# =============================================================================
# CLEAN BMESH BUILDER BUCKET (ZERO-SAT COPLANAR-SAFE PRIMITIVES)
# =============================================================================
class MeshBucket:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list = []
        self.mat_index = {}

    def mat_idx(self, mat):
        if mat.name not in self.mat_index:
            self.mat_index[mat.name] = len(self.mat_list)
            self.mat_list.append(mat)
        return self.mat_index[mat.name]

    def add_face(self, pts, mat, uvs=None):
        verts = [self.bm.verts.new(p) for p in pts]
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = self.mat_idx(mat)
        f.normal_update()
        if uvs is not None:
            for loop, uv in zip(f.loops, uvs):
                loop[self.uv_layer].uv = uv
        else:
            # True world-scale horizontal/vertical (or roof-slope) UV projection so TexBrick & Slate ALWAYS run horizontally!
            n = f.normal
            az = abs(n.z)
            if az > 0.92:
                for loop in f.loops:
                    co = loop.vert.co
                    loop[self.uv_layer].uv = (co.x * 0.5, co.y * 0.5)
            else:
                horiz = Vector((-n.y, n.x, 0.0))
                if horiz.length > 1e-5:
                    horiz.normalize()
                else:
                    horiz = Vector((1.0, 0.0, 0.0))
                # Up-slope tangent (works seamlessly for BOTH vertical walls AND 46-deg slate roof slopes!)
                up_tan = horiz.cross(n).normalized()
                if up_tan.z < 0:
                    up_tan = -up_tan
                for loop in f.loops:
                    co = loop.vert.co
                    loop[self.uv_layer].uv = (co.dot(horiz) * 0.5, co.dot(up_tan) * 0.5)
        return f

    def add_quad(self, p0, p1, p2, p3, mat, uvs=None):
        return self.add_face([p0, p1, p2, p3], mat, uvs)

    def add_box_frame(self, to_w, x0, x1, y0, y1, z0, z1, mat, skip_faces=()):
        """Axis-aligned box in any frame transformed by `to_w(x, y, z)`."""
        if x1 <= x0 + 1e-4 or y1 <= y0 + 1e-4 or z1 <= z0 + 1e-4:
            return
        p000 = to_w(x0, y0, z0); p100 = to_w(x1, y0, z0)
        p110 = to_w(x1, y1, z0); p010 = to_w(x0, y1, z0)
        p001 = to_w(x0, y0, z1); p101 = to_w(x1, y0, z1)
        p111 = to_w(x1, y1, z1); p011 = to_w(x0, y1, z1)
        faces = {
            '-z': [p000, p010, p110, p100],
            '+z': [p001, p101, p111, p011],
            '-y': [p000, p100, p101, p001],
            '+y': [p110, p010, p011, p111],
            '-x': [p010, p000, p001, p011],
            '+x': [p100, p110, p111, p101],
        }
        # Ensure outward winding even if to_w is mirrored (e.g. West wing side=-1!)
        vx = (p100 - p000)
        vy = (p010 - p000)
        vz = (p001 - p000)
        flip = vx.cross(vy).dot(vz) < 0
        for key, pts in faces.items():
            if key in skip_faces:
                continue
            self.add_face(list(reversed(pts)) if flip else pts, mat)

    def add_prism(self, poly_xy_to_w, z0, z1, mat, cap_bot=True, cap_top=True):
        """Extrude 2D polygon [(x,y), ...] from z0 to z1 using `poly_xy_to_w(x, y, z)`."""
        n = len(poly_xy_to_w[0])
        pts2 = poly_xy_to_w[0]
        fn = poly_xy_to_w[1]
        # Compute signed area in world XY to guarantee outward winding
        w2 = [fn(x, y, z0) for x, y in pts2]
        area2 = sum((w2[i].x * w2[(i + 1) % n].y - w2[(i + 1) % n].x * w2[i].y) for i in range(n))
        if area2 < 0:
            pts2 = list(reversed(pts2))
        bot = [fn(x, y, z0) for x, y in pts2]
        top = [fn(x, y, z1) for x, y in pts2]
        if cap_bot:
            self.add_face(list(reversed(bot)), mat)
        if cap_top:
            self.add_face(top, mat)
        for i in range(n):
            j = (i + 1) % n
            self.add_face([bot[i], bot[j], top[j], top[i]], mat)

    def add_cylinder(self, center, radius, z0, z1, segs, mat):
        bot, top = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            dx, dy = radius * math.cos(a), radius * math.sin(a)
            bot.append(Vector((center.x + dx, center.y + dy, z0)))
            top.append(Vector((center.x + dx, center.y + dy, z1)))
        self.add_face(list(reversed(bot)), mat)
        self.add_face(top, mat)
        for i in range(segs):
            j = (i + 1) % segs
            self.add_face([bot[i], bot[j], top[j], top[i]], mat)

    def add_dome(self, center, rx, ry, z0, rz, segs, rings, mat):
        # Hemisphere / cupola dome
        ring_pts = []
        for r in range(rings):
            phi = 0.5 * math.pi * r / rings
            cr, sr = math.cos(phi), math.sin(phi)
            pts = []
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                pts.append(Vector((center.x + rx * cr * math.cos(a),
                                   center.y + ry * cr * math.sin(a),
                                   z0 + rz * sr)))
            ring_pts.append(pts)
        apex = Vector((center.x, center.y, z0 + rz))
        self.add_face(list(reversed(ring_pts[0])), mat)
        for r in range(rings - 1):
            for i in range(segs):
                j = (i + 1) % segs
                self.add_face([ring_pts[r][i], ring_pts[r][j],
                               ring_pts[r + 1][j], ring_pts[r + 1][i]], mat)
        for i in range(segs):
            j = (i + 1) % segs
            self.add_face([ring_pts[-1][i], ring_pts[-1][j], apex], mat)

    def add_cyl_axis(self, p0, p1, radius, segs, mat, cap0=True, cap1=True):
        """Cylinder oriented along any 3D axis p0 -> p1 (washers, boilers, pipes, arched ribs)."""
        d = p1 - p0
        L = d.length
        if L < 1e-4 or radius < 1e-4:
            return
        w = d / L
        ref = Vector((0, 0, 1)) if abs(w.z) < 0.9 else Vector((1, 0, 0))
        u = w.cross(ref).normalized()
        v = w.cross(u).normalized()
        r0, r1 = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            off = u * (radius * math.cos(a)) + v * (radius * math.sin(a))
            r0.append(p0 + off)
            r1.append(p1 + off)
        if cap0:
            self.add_face(list(reversed(r0)), mat)
        if cap1:
            self.add_face(r1, mat)
        for i in range(segs):
            j = (i + 1) % segs
            self.add_face([r0[i], r0[j], r1[j], r1[i]], mat)

    def add_beveled_box(self, to_w, x0, x1, y0, y1, z0, z1, bevel, mat):
        """Softly chamfered box (plump cushions, pillows, rounded arms, appliances — 100% SAT-clean!)."""
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        b = min(bevel, dx * 0.28, dy * 0.28, dz * 0.28)
        if b < 0.008:
            self.add_box_frame(to_w, x0, x1, y0, y1, z0, z1, mat)
            return
        # Octagonal beveled profile in (x, y) extruded cleanly with chamfered top & bottom caps
        xa, xb, xc, xd = x0, x0 + b, x1 - b, x1
        ya, yb, yc, yd = y0, y0 + b, y1 - b, y1
        ring_mid = [(xb, ya), (xc, ya), (xd, yb), (xd, yc), (xc, yd), (xb, yd), (xa, yc), (xa, yb)]
        ring_in  = [(xb + b * 0.35, ya + b * 0.35), (xc - b * 0.35, ya + b * 0.35),
                    (xd - b * 0.35, yb + b * 0.35), (xd - b * 0.35, yc - b * 0.35),
                    (xc - b * 0.35, yd - b * 0.35), (xb + b * 0.35, yd - b * 0.35),
                    (xa + b * 0.35, yc - b * 0.35), (xa + b * 0.35, yb + b * 0.35)]
        # Verify outward CCW winding in world XY
        wtest = [to_w(px, py, z0) for px, py in ring_mid]
        area2 = sum(wtest[i].x * wtest[(i + 1) % 8].y - wtest[(i + 1) % 8].x * wtest[i].y for i in range(8))
        if area2 < 0:
            ring_mid = list(reversed(ring_mid))
            ring_in = list(reversed(ring_in))
        r_bot = [to_w(px, py, z0) for px, py in ring_in]
        r_lo  = [to_w(px, py, z0 + b) for px, py in ring_mid]
        r_hi  = [to_w(px, py, z1 - b) for px, py in ring_mid]
        r_top = [to_w(px, py, z1) for px, py in ring_in]
        self.add_face(list(reversed(r_bot)), mat)
        self.add_face(r_top, mat)
        for i in range(8):
            j = (i + 1) % 8
            self.add_face([r_bot[i], r_bot[j], r_lo[j], r_lo[i]], mat)
            self.add_face([r_lo[i], r_lo[j], r_hi[j], r_hi[i]], mat)
            self.add_face([r_hi[i], r_hi[j], r_top[j], r_top[i]], mat)

    def _add_shared_mesh(self, verts_co, faces_idx, mat, smooth=True):
        """Emit a closed shared-vertex sub-mesh so Blender smooth shading interpolates vertex normals cleanly!"""
        mi = self.mat_idx(mat)
        bvs = [self.bm.verts.new(v) for v in verts_co]
        for fidx in faces_idx:
            try:
                f = self.bm.faces.new([bvs[i] for i in fidx])
            except ValueError:
                continue
            f.material_index = mi
            f.smooth = smooth
            n = f.normal
            if n.length > 1e-6:
                if abs(n.z) > 0.7:
                    for loop in f.loops:
                        co = loop.vert.co
                        loop[self.uv_layer].uv = (co.x * 0.5, co.y * 0.5)
                else:
                    horiz = Vector((-n.y, n.x, 0.0)).normalized()
                    up_tan = n.cross(horiz).normalized()
                    if up_tan.z < 0:
                        up_tan = -up_tan
                    for loop in f.loops:
                        co = loop.vert.co
                        loop[self.uv_layer].uv = (co.dot(horiz) * 0.5, co.dot(up_tan) * 0.5)

    def add_smooth_dome(self, center, rx, ry, z0, rz, segs, rings, mat):
        """Shared-vertex smooth-shaded dome (cupola, lampshades, rounded botanicals)."""
        verts = []
        for r in range(rings):
            phi = 0.5 * math.pi * r / rings
            cr, sr = math.cos(phi), math.sin(phi)
            for i in range(segs):
                a = 2.0 * math.pi * i / segs
                verts.append(Vector((center.x + rx * cr * math.cos(a),
                                     center.y + ry * cr * math.sin(a),
                                     z0 + rz * sr)))
        apex_i = len(verts)
        verts.append(Vector((center.x, center.y, z0 + rz)))
        faces = [list(reversed(range(segs)))]
        for r in range(rings - 1):
            for i in range(segs):
                j = (i + 1) % segs
                faces.append([r * segs + i, r * segs + j, (r + 1) * segs + j, (r + 1) * segs + i])
        for i in range(segs):
            j = (i + 1) % segs
            faces.append([(rings - 1) * segs + i, (rings - 1) * segs + j, apex_i])
        self._add_shared_mesh(verts, faces, mat, smooth=True)

    def add_smooth_cyl_axis(self, p0, p1, radius, segs, mat, cap0=True, cap1=True, half_arc=False):
        """Shared-vertex smooth-shaded cylinder along p0 -> p1 (banker shades, bolsters, brass rings)."""
        d = p1 - p0
        L = d.length
        if L < 1e-4 or radius < 1e-4:
            return
        w = d / L
        ref = Vector((0, 0, 1)) if abs(w.z) < 0.9 else Vector((1, 0, 0))
        u = w.cross(ref).normalized()
        v = w.cross(u).normalized()
        if v.z < 0:
            v = -v
            u = -u
        verts = []
        if half_arc:
            # Upper curved semicircular hood (e.g. emerald banker lamp shade!)
            for end_p in (p0, p1):
                for i in range(segs + 1):
                    a = math.pi * i / segs
                    off = u * (radius * math.cos(a)) + v * (radius * math.sin(a))
                    verts.append(end_p + off)
            stride = segs + 1
            faces = []
            for i in range(segs):
                faces.append([i, i + 1, stride + i + 1, stride + i])
            faces.append([stride - 1, 0, stride, 2 * stride - 1])
            if cap0:
                faces.append(list(reversed(range(stride))))
            if cap1:
                faces.append(list(range(stride, 2 * stride)))
            self._add_shared_mesh(verts, faces, mat, smooth=True)
        else:
            for end_p in (p0, p1):
                for i in range(segs):
                    a = 2.0 * math.pi * i / segs
                    off = u * (radius * math.cos(a)) + v * (radius * math.sin(a))
                    verts.append(end_p + off)
            faces = []
            for i in range(segs):
                j = (i + 1) % segs
                faces.append([i, j, segs + j, segs + i])
            if cap0:
                faces.append(list(reversed(range(segs))))
            if cap1:
                faces.append(list(range(segs, 2 * segs)))
            self._add_shared_mesh(verts, faces, mat, smooth=True)

    def add_smooth_ring(self, center, r_major, r_minor, segs_maj, segs_min, mat):
        """Smooth open torus ring (grand Tudor brass ring chandeliers!)."""
        verts = []
        for i in range(segs_maj):
            th = 2.0 * math.pi * i / segs_maj
            ct, st = math.cos(th), math.sin(th)
            for j in range(segs_min):
                ph = 2.0 * math.pi * j / segs_min
                cp, sp = math.cos(ph), math.sin(ph)
                rr = r_major + r_minor * cp
                verts.append(Vector((center.x + rr * ct, center.y + rr * st, center.z + r_minor * sp)))
        faces = []
        for i in range(segs_maj):
            inext = (i + 1) % segs_maj
            for j in range(segs_min):
                jnext = (j + 1) % segs_min
                faces.append([i * segs_min + j, inext * segs_min + j,
                              inext * segs_min + jnext, i * segs_min + jnext])
        self._add_shared_mesh(verts, faces, mat, smooth=True)

    def add_smooth_ellipsoid(self, to_w, ac, nc, zc, ra, rn, rz, mat, segs=16, rings=10):
        """Shared-vertex smooth ellipsoid (plump throw pillows, organic boxwood clumps)."""
        verts = []
        for ir in range(1, rings):
            phi = -0.5 * math.pi + math.pi * ir / rings
            cp, sp = math.cos(phi), math.sin(phi)
            for isg in range(segs):
                th = 2.0 * math.pi * isg / segs
                verts.append(to_w(ac + ra * cp * math.cos(th), nc + rn * cp * math.sin(th), zc + rz * sp))
        bot_i = len(verts); verts.append(to_w(ac, nc, zc - rz))
        top_i = len(verts); verts.append(to_w(ac, nc, zc + rz))
        faces = []
        for isg in range(segs):
            jn = (isg + 1) % segs
            faces.append([bot_i, jn, isg])
        for ir in range(rings - 2):
            for isg in range(segs):
                jn = (isg + 1) % segs
                faces.append([ir * segs + isg, ir * segs + jn, (ir + 1) * segs + jn, (ir + 1) * segs + isg])
        last_r = (rings - 2) * segs
        for isg in range(segs):
            jn = (isg + 1) % segs
            faces.append([last_r + isg, last_r + jn, top_i])
        self._add_shared_mesh(verts, faces, mat, smooth=True)

    def add_hedge_row(self, to_w, a0, a1, n_c, z0, half_n, h, mat, seed=0):
        """Truly smooth-shaded shared-vertex organic multi-clump evergreen hedge row (ZERO voxel steps, ZERO SAT!)."""
        n_len = max(36, int((a1 - a0) / 0.16))
        n_ring = 20
        verts = []
        for ix in range(n_len + 1):
            u = ix / n_len
            a = a0 + (a1 - a0) * u
            end_t = min(1.0, min(u, 1.0 - u) * 5.5)
            end_s = 0.25 + 0.75 * math.sin(end_t * 0.5 * math.pi)
            # Smooth botanical multi-shrub clustering along the bed
            clump = 0.88 + 0.14 * math.sin(a * 1.9 + seed * 0.7) + 0.08 * math.cos(a * 3.1 - seed * 1.3)
            for ir in range(n_ring):
                ang = math.pi * ir / (n_ring - 1)  # 0 .. pi
                cn = math.cos(ang)
                sn = math.sin(ang)
                # Gentle botanical leaf-mass undulation (smooth, never jagged!)
                ruffle = (1.0 + 0.055 * math.sin(a * 3.2 + seed + ir * 0.55)
                          + 0.035 * math.cos(a * 5.1 - ir * 0.85 + seed * 1.4))
                nn = n_c + cn * half_n * end_s * clump * ruffle
                zz = z0 + (sn ** 0.75) * h * end_s * clump * ruffle
                verts.append(to_w(a, nn, zz))
        faces = []
        for ix in range(n_len):
            for ir in range(n_ring - 1):
                i00 = ix * n_ring + ir
                i10 = (ix + 1) * n_ring + ir
                faces.append([i00, i10, i10 + 1, i00 + 1])
            # Bottom closure
            faces.append([ix * n_ring + (n_ring - 1), (ix + 1) * n_ring + (n_ring - 1),
                          (ix + 1) * n_ring, ix * n_ring])
        faces.append(list(range(n_ring)))
        faces.append(list(reversed(range(n_len * n_ring, (n_len + 1) * n_ring))))
        self._add_shared_mesh(verts, faces, mat, smooth=True)

    def add_shrub_cluster(self, center, rx, ry, z0, rz, mat, seed=0):
        """Smooth organic ruffled evergreen boxwood shrub (non-collapsed bottom hemisphere -> ZERO SAT!)."""
        sub_bm = bmesh.new()
        bmesh.ops.create_icosphere(sub_bm, subdivisions=3, radius=1.0)
        for v in sub_bm.verts:
            x, y, z = v.co.x, v.co.y, v.co.z
            ang = math.atan2(y, x)
            ruffle = (1.0 + 0.14 * math.sin(ang * 6.0 + seed * 1.7 + z * 5.0)
                      + 0.09 * math.cos(ang * 4.0 - z * 7.0 + seed)
                      + 0.05 * math.sin(ang * 9.0 + z * 8.0))
            # Compress lower hemisphere gently (never clamp flat -> zero self-coplanar triangles!)
            z_shaped = z * 0.35 if z < 0 else z
            v.co = Vector((
                center.x + x * rx * ruffle,
                center.y + y * ry * ruffle,
                z0 + (z_shaped + 0.35) * (rz / 1.35) * (0.94 + 0.07 * math.sin(ang * 5.0 + seed))
            ))
        mat_i = self.mat_idx(mat)
        for f in sub_bm.faces:
            pts = [v.co.copy() for v in f.verts]
            nf = self.add_face(pts, mat)
            if nf is not None:
                nf.material_index = mat_i
                nf.smooth = True
        sub_bm.free()

    def add_uv_panel(self, p0, p1, p2, p3, mat):
        self.add_face([p0, p1, p2, p3], mat, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])

    def to_object(self, coll, root):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for mat in self.mat_list:
            mesh.materials.append(mat)
        obj = bpy.data.objects.new(self.name, mesh)
        coll.objects.link(obj)
        obj.parent = root
        return obj


# =============================================================================
# ARCHITECTURAL WINDOW & WALL BAND ENGINE (ZERO-SAT, ZERO-BLOCKED GLAZING!)
# =============================================================================
def add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, to_w,
                     a0, a1, n_out, n_in, z0, z1, openings, mats,
                     wall_mat_key="brick", int_mat_key="plaster",
                     emit_interior=True, quoins=True, is_transom_bar=False):
    """
    Build a punched masonry wall in local frame `to_w(a, n, z)` where:
      - `a` runs along wall length `[a0, a1]`
      - `n` is outward normal direction: exterior face at `n_out`, interior face at `n_in`
        (handles both `n_out > n_in` and `n_out < n_in`!)
      - `openings`: list of dicts `{a0, a1, z0, z1, cols, transom_z, kind}`
        where `kind` in ('casement', 'transom', 'ribbon4', 'basement', 'narrow', 'door_arch', 'door_rect')
    Guarantees:
      - Exact non-overlapping exterior brick bands around every opening
      - Clean masonry reveals (`n_in .. n_out`) with zero coplanar overlap
      - Seamless edge-to-edge interior plaster bands (if emit_interior=True)
      - Recessed thin-sheet non-TIR glazing centered inside wall reveal (0% blocked!)
      - Crisp quoined Indiana limestone surrounds offset cleanly OUTSIDE `n_out` by >= 0.012m!
    """
    sgn = 1.0 if n_out > n_in else -1.0
    n_lo, n_hi = (n_in, n_out) if sgn > 0 else (n_out, n_in)
    n_mid = 0.5 * (n_out + n_in)
    wall_mat = mats[wall_mat_key]
    int_mat = mats[int_mat_key]

    # Collect sorted unique vertical Z breaks and horizontal A breaks
    ops = [op for op in openings if op["a1"] > a0 + 0.02 and op["a0"] < a1 - 0.02 and op["z1"] > z0 + 0.02 and op["z0"] < z1 - 0.02]
    z_cuts = sorted(set([z0, z1] + [max(z0, min(z1, op["z0"])) for op in ops] + [max(z0, min(z1, op["z1"])) for op in ops]))

    # Emit non-overlapping exterior brick & interior plaster strips row by row
    for zi in range(len(z_cuts) - 1):
        za, zb = z_cuts[zi], z_cuts[zi + 1]
        if zb - za < 1e-3:
            continue
        row_ops = sorted([op for op in ops if op["z0"] <= za + 1e-4 and op["z1"] >= zb - 1e-4], key=lambda o: o["a0"])
        cursor = a0
        for op in row_ops:
            oa0 = max(a0, op["a0"])
            oa1 = min(a1, op["a1"])
            if oa0 > cursor + 1e-3:
                _emit_wall_quad(bm_ext, to_w, cursor, oa0, n_out, za, zb, sgn, wall_mat)
                if emit_interior:
                    _emit_wall_quad(bm_int, to_w, cursor, oa0, n_in, za, zb, -sgn, int_mat)
            cursor = max(cursor, oa1)
        if a1 > cursor + 1e-3:
            _emit_wall_quad(bm_ext, to_w, cursor, a1, n_out, za, zb, sgn, wall_mat)
            if emit_interior:
                _emit_wall_quad(bm_int, to_w, cursor, a1, n_in, za, zb, -sgn, int_mat)

    # Emit clean opening reveals, limestone surrounds, bronze casement frames, mullions, and non-TIR glass
    for op in ops:
        oa0, oa1 = max(a0, op["a0"]), min(a1, op["a1"])
        oz0, oz1 = max(z0, op["z0"]), min(z1, op["z1"])
        if oa1 - oa0 < 0.10 or oz1 - oz0 < 0.10:
            continue
        kind = op.get("kind", "casement")
        # 4 masonry reveal faces (jambs, sill, head) inset cleanly between n_lo and n_hi (ALWAYS limestone/plaster -> ZERO raw brick indoors!)
        _emit_reveal_quads(bm_ext, to_w, oa0, oa1, n_lo, n_hi, oz0, oz1, mats["limestone"])
        # Interior quarter-sawn oak / cream window sill & apron trim on all non-door windows
        if emit_interior and kind not in ("door_arch", "door_rect", "open_arch"):
            in_a = n_in - sgn * 0.055
            in_b = n_in - sgn * 0.008
            ia, ib = (in_a, in_b) if in_a < in_b else (in_b, in_a)
            bm_int.add_box_frame(to_w, oa0 - 0.04, oa1 + 0.04, ia, ib, oz0 - 0.045, oz0 - 0.008, mats["oak_dark"])

        # Exterior Indiana Limestone Surround (offset outward from n_out + 0.014m -> ZERO SAT!)
        if quoins and kind not in ("door_arch",):
            _add_limestone_window_surround(bm_trim, to_w, oa0, oa1, n_out, sgn, oz0, oz1, mats["limestone"], kind)

        # Window frame + mullions + thin-sheet non-TIR glass (strictly inside reveal, offset 14mm from reveals)
        if kind not in ("door_arch", "door_rect", "open_arch"):
            cols = op.get("cols", 2)
            tz = op.get("transom_z", None)
            _add_casement_unit(bm_win, bm_trim, to_w, oa0, oa1, n_mid, sgn, oz0, oz1, cols, tz, mats, kind)


def _emit_wall_quad(bm, to_w, a0, a1, n_pos, z0, z1, normal_sgn, mat):
    p0 = to_w(a0, n_pos, z0)
    p1 = to_w(a1, n_pos, z0)
    p2 = to_w(a1, n_pos, z1)
    p3 = to_w(a0, n_pos, z1)
    # Check outward normal against to_w(a0, n_pos + normal_sgn, z0) - p0
    want = to_w(a0, n_pos + normal_sgn * 0.1, z0) - p0
    actual = (p1 - p0).cross(p3 - p0)
    if actual.dot(want) < 0:
        bm.add_face([p1, p0, p3, p2], mat)
    else:
        bm.add_face([p0, p1, p2, p3], mat)


def _emit_reveal_quads(bm, to_w, a0, a1, n_lo, n_hi, z0, z1, mat):
    # Inset reveal quads by 0.008m inside wall depth so never coplanar with ext/int skins
    nl, nh = n_lo + 0.006, n_hi - 0.006
    if nh <= nl + 0.01:
        nl, nh = n_lo, n_hi
    # Bottom sill reveal (+Z), Top head reveal (-Z), Left jamb (+a), Right jamb (-a)
    # Left jamb at a0, normal toward +a
    p0, p1, p2, p3 = to_w(a0, nl, z0), to_w(a0, nh, z0), to_w(a0, nh, z1), to_w(a0, nl, z1)
    want = to_w(a0 + 0.1, nl, z0) - p0
    bm.add_face([p0, p1, p2, p3] if (p1 - p0).cross(p3 - p0).dot(want) >= 0 else [p1, p0, p3, p2], mat)
    # Right jamb at a1, normal toward -a
    p0, p1, p2, p3 = to_w(a1, nl, z0), to_w(a1, nh, z0), to_w(a1, nh, z1), to_w(a1, nl, z1)
    want = to_w(a1 - 0.1, nl, z0) - p0
    bm.add_face([p0, p1, p2, p3] if (p1 - p0).cross(p3 - p0).dot(want) >= 0 else [p1, p0, p3, p2], mat)
    # Bottom sill at z0, normal +Z
    p0, p1, p2, p3 = to_w(a0, nl, z0), to_w(a1, nl, z0), to_w(a1, nh, z0), to_w(a0, nh, z0)
    bm.add_face([p0, p1, p2, p3] if (p1 - p0).cross(p3 - p0).z >= 0 else [p1, p0, p3, p2], mat)
    # Top head at z1, normal -Z
    p0, p1, p2, p3 = to_w(a0, nl, z1), to_w(a1, nl, z1), to_w(a1, nh, z1), to_w(a0, nh, z1)
    bm.add_face([p0, p1, p2, p3] if (p1 - p0).cross(p3 - p0).z <= 0 else [p1, p0, p3, p2], mat)


def _add_limestone_window_surround(bm_trim, to_w, a0, a1, n_out, sgn, z0, z1, mat, kind):
    """Crisp Indiana limestone sill, lintel, and alternating quoined jamb blocks (offset >=12mm outside n_out)."""
    n0 = n_out + sgn * 0.012
    n_sill = n_out + sgn * 0.095
    n_trim = n_out + sgn * 0.055
    na, nb = (n0, n_sill) if sgn > 0 else (n_sill, n0)
    ta, tb = (n0, n_trim) if sgn > 0 else (n_trim, n0)

    # Projecting stone sill below opening (clear of jambs by 0.012m vertically)
    sill_h = 0.11 if kind != "basement" else 0.08
    bm_trim.add_box_frame(to_w, a0 - 0.14, a1 + 0.14, na, nb, z0 - sill_h, z0 - 0.010, mat)

    # Flat stone lintel above opening (clear of jambs by 0.012m)
    lint_h = 0.15 if kind != "basement" else 0.10
    bm_trim.add_box_frame(to_w, a0 - 0.15, a1 + 0.15, ta, tb, z1 + 0.010, z1 + lint_h, mat)

    if kind == "basement":
        # Simple narrow stone jambs
        bm_trim.add_box_frame(to_w, a0 - 0.10, a0 - 0.010, ta, tb, z0 + 0.006, z1 - 0.006, mat)
        bm_trim.add_box_frame(to_w, a1 + 0.010, a1 + 0.10, ta, tb, z0 + 0.006, z1 - 0.006, mat)
        return

    # Alternating Tudor limestone quoins up left & right jambs (strictly non-touching vertical courses!)
    n_courses = max(3, int(round((z1 - z0) / 0.34)))
    dz = (z1 - z0 - 0.020) / n_courses
    for i in range(n_courses):
        cza = z0 + 0.010 + i * dz + 0.008
        czb = z0 + 0.010 + (i + 1) * dz - 0.008
        qw = 0.21 if (i % 2 == 0) else 0.12
        bm_trim.add_box_frame(to_w, a0 - qw, a0 - 0.010, ta, tb, cza, czb, mat)
        bm_trim.add_box_frame(to_w, a1 + 0.010, a1 + qw, ta, tb, cza, czb, mat)


def _add_casement_unit(bm_win, bm_trim, to_w, a0, a1, n_mid, sgn, z0, z1, cols, transom_z, mats, kind):
    """Dark bronze Tudor casement perimeter frame, stone mullions, muntins, and thin-sheet non-TIR glass."""
    fr = 0.048
    gap = 0.012
    # Frame sits inside opening inset by gap from reveals
    fa0, fa1 = a0 + gap, a1 - gap
    fz0, fz1 = z0 + gap, z1 - gap
    fn0, fn1 = n_mid - 0.032, n_mid + 0.032
    bronze = mats["bronze"]
    stone = mats["limestone"]
    glass = mats["glass"]

    # Outer bronze rails (top & bottom strictly between left & right stiles -> ZERO SAT!)
    bm_win.add_box_frame(to_w, fa0, fa0 + fr, fn0, fn1, fz0, fz1, bronze)
    bm_win.add_box_frame(to_w, fa1 - fr, fa1, fn0, fn1, fz0, fz1, bronze)
    bm_win.add_box_frame(to_w, fa0 + fr + 0.008, fa1 - fr - 0.008, fn0, fn1, fz0, fz0 + fr, bronze)
    bm_win.add_box_frame(to_w, fa0 + fr + 0.008, fa1 - fr - 0.008, fn0, fn1, fz1 - fr, fz1, bronze)

    ia0, ia1 = fa0 + fr + 0.008, fa1 - fr - 0.008
    iz0, iz1 = fz0 + fr + 0.008, fz1 - fr - 0.008
    if ia1 <= ia0 + 0.08 or iz1 <= iz0 + 0.08:
        return

    # Vertical stone/bronze mullions dividing into `cols` lights
    mw = 0.095 if (cols >= 2 and kind in ("transom", "ribbon4", "casement")) else 0.042
    mull_mat = stone if (cols >= 2 and kind in ("transom", "ribbon4", "casement")) else bronze
    mull_n0, mull_n1 = (n_mid - 0.055, n_mid + 0.055) if mull_mat == stone else (fn0 + 0.006, fn1 - 0.006)
    cell_w = (ia1 - ia0 - (cols - 1) * mw) / cols
    a_ranges = []
    for c in range(cols):
        ca0 = ia0 + c * (cell_w + mw)
        ca1 = ca0 + cell_w
        a_ranges.append((ca0 + 0.008, ca1 - 0.008))
        if c < cols - 1:
            bm_trim.add_box_frame(to_w, ca1, ca1 + mw, mull_n0, mull_n1, iz0, iz1, mull_mat)

    # Horizontal transom bar (for tall F01 study/dining windows!)
    z_ranges = []
    if transom_z is not None and iz0 + 0.25 < transom_z < iz1 - 0.20:
        th = 0.085
        # Split horizontal transom strictly between vertical mullions -> ZERO SAT!
        for ca0, ca1 in a_ranges:
            bm_trim.add_box_frame(to_w, ca0, ca1, mull_n0, mull_n1, transom_z - th * 0.5, transom_z + th * 0.5, stone)
        z_ranges.append((iz0 + 0.008, transom_z - th * 0.5 - 0.008))
        z_ranges.append((transom_z + th * 0.5 + 0.008, iz1 - 0.008))
    else:
        z_ranges.append((iz0 + 0.008, iz1 - 0.008))

    # Single thin-sheet non-TIR glass quad per pane (centered at n_mid, facing outward)
    for ca0, ca1 in a_ranges:
        for cz0, cz1 in z_ranges:
            if ca1 > ca0 + 0.04 and cz1 > cz0 + 0.04:
                _emit_wall_quad(bm_win, to_w, ca0, ca1, n_mid, cz0, cz1, sgn, glass)
                # Twin leaded Tudor muntin bars at 34% & 66% height (keeps pane center 100% open & unobstructed!)
                if cz1 - cz0 > 0.85:
                    for frac in (0.34, 0.66):
                        zm = cz0 + frac * (cz1 - cz0)
                        bm_win.add_box_frame(to_w, ca0 + 0.008, ca1 - 0.008,
                                             n_mid + sgn * 0.012, n_mid + sgn * 0.024,
                                             zm - 0.011, zm + 0.011, bronze)


# =============================================================================
# EXTERIOR ARCHITECTURAL SPECIALTIES (GABLES, ORIELS, BAYS, CHIMNEYS, ROOF)
# =============================================================================
def add_gable_wall(bm_ext, bm_trim, bm_roof, bm_win, bm_int, to_w,
                   a0, a1, n_out, n_in, z_base, z_peak, mats,
                   coping=True, finial=True, crow_stepped=False,
                   two_step_kneelers=False, square_vent=False,
                   gable_windows=(), roof_back_n=None, valley_clip=None):
    """Build a crisp brick gable triangle (optionally punched with F03/F04 windows),
    Indiana limestone parapet coping (+ 2-step corner kneelers or crow-steps & stone finial),
    optional square stone gable vent, and valley-clipped pitched slate cross-gable roof
    guaranteed NEVER to penetrate inside the main roof / 4F attic interior!"""
    sgn = 1.0 if n_out > n_in else -1.0
    n_lo, n_hi = (n_in, n_out) if sgn > 0 else (n_out, n_in)
    ac = 0.5 * (a0 + a1)
    half_w = 0.5 * (a1 - a0)
    h = z_peak - z_base
    if half_w < 0.2 or h < 0.2:
        return

    if gable_windows:
        z_cur = z_base
        win_sorted = sorted(gable_windows, key=lambda o: o["z0"])
        for op in win_sorted:
            if op["z0"] > z_cur + 0.02:
                _emit_gable_trapezoid(bm_ext, bm_int, to_w, a0, a1, n_out, n_in, z_base, z_peak, z_cur, op["z0"], mats)
            f0 = (op["z0"] - z_base) / h
            f1 = (op["z1"] - z_base) / h
            la0 = a0 + half_w * f0; la1 = a0 + half_w * f1
            ra0 = a1 - half_w * f0; ra1 = a1 - half_w * f1
            oa0, oa1 = max(la1 + 0.08, op["a0"]), min(ra1 - 0.08, op["a1"])
            _emit_quad_pts(bm_ext, to_w, [(la0, n_out, op["z0"]), (oa0, n_out, op["z0"]), (oa0, n_out, op["z1"]), (la1, n_out, op["z1"])], sgn, mats["brick"])
            _emit_quad_pts(bm_int, to_w, [(la0, n_in, op["z0"]), (oa0, n_in, op["z0"]), (oa0, n_in, op["z1"]), (la1, n_in, op["z1"])], -sgn, mats["plaster"])
            _emit_quad_pts(bm_ext, to_w, [(oa1, n_out, op["z0"]), (ra0, n_out, op["z0"]), (ra1, n_out, op["z1"]), (oa1, n_out, op["z1"])], sgn, mats["brick"])
            _emit_quad_pts(bm_int, to_w, [(oa1, n_in, op["z0"]), (ra0, n_in, op["z0"]), (ra1, n_in, op["z1"]), (oa1, n_in, op["z1"])], -sgn, mats["plaster"])
            _emit_reveal_quads(bm_ext, to_w, oa0, oa1, n_lo, n_hi, op["z0"], op["z1"], mats["limestone"])
            _add_limestone_window_surround(bm_trim, to_w, oa0, oa1, n_out, sgn, op["z0"], op["z1"], mats["limestone"], op.get("kind", "casement"))
            _add_casement_unit(bm_win, bm_trim, to_w, oa0, oa1, 0.5 * (n_out + n_in), sgn, op["z0"], op["z1"], op.get("cols", 2), None, mats, op.get("kind", "casement"))
            z_cur = op["z1"]
        f_top = (z_cur - z_base) / h
        ta0 = a0 + half_w * f_top
        ta1 = a1 - half_w * f_top
        _emit_tri(bm_ext, to_w, (ta0, n_out, z_cur), (ta1, n_out, z_cur), (ac, n_out, z_peak), sgn, mats["brick"])
        _emit_tri(bm_int, to_w, (ta0, n_in, z_cur), (ta1, n_in, z_cur), (ac, n_in, z_peak), -sgn, mats["plaster"])
    else:
        _emit_tri(bm_ext, to_w, (a0, n_out, z_base), (a1, n_out, z_base), (ac, n_out, z_peak), sgn, mats["brick"])
        _emit_tri(bm_int, to_w, (a0, n_in, z_base), (a1, n_in, z_base), (ac, n_in, z_peak), -sgn, mats["plaster"])

    # Optional small square Indiana limestone gable peak vent (sv_02, sv_04, sv_05 broad central wall-gable!)
    if square_vent:
        vz0 = z_base + h * 0.42
        vz1 = vz0 + 0.62
        vn0 = n_out + sgn * 0.014
        vn1 = n_out + sgn * 0.075
        va, vb = (vn0, vn1) if sgn > 0 else (vn1, vn0)
        bm_trim.add_box_frame(to_w, ac - 0.36, ac + 0.36, va, vb, vz0, vz0 + 0.09, mats["limestone"])
        bm_trim.add_box_frame(to_w, ac - 0.36, ac + 0.36, va, vb, vz1 - 0.09, vz1, mats["limestone"])
        bm_trim.add_box_frame(to_w, ac - 0.36, ac - 0.25, va, vb, vz0 + 0.10, vz1 - 0.10, mats["limestone"])
        bm_trim.add_box_frame(to_w, ac + 0.25, ac + 0.36, va, vb, vz0 + 0.10, vz1 - 0.10, mats["limestone"])
        # Dark bronze recessed louver backing
        lv0, lv1 = (n_out + sgn * 0.016, n_out + sgn * 0.042) if sgn > 0 else (n_out + sgn * 0.042, n_out + sgn * 0.016)
        bm_win.add_box_frame(to_w, ac - 0.24, ac + 0.24, lv0, lv1, vz0 + 0.10, vz1 - 0.10, mats["bronze"])

    # Indiana limestone parapet coping (2-step corner kneelers + straight coping, crow-steps, or standard coping)
    if two_step_kneelers:
        # Authentic Shealy / Duhme Central North Gable (sv_01, sv_02, sv_05):
        # 2 stepped corner shoulder kneelers rising into straight sloped limestone coping to the apex finial!
        cn0, cn1 = n_lo - 0.05, n_hi + 0.07
        for side_s in (-1, 1):
            # Step 1 & Step 2 corner shoulder blocks
            for st_i, (f_a, f_b, z_extra) in enumerate([(0.0, 0.12, 0.22), (0.12, 0.23, 0.24)]):
                sa = ac + side_s * half_w * (1.0 - f_b)
                sb = ac + side_s * half_w * (1.0 - f_a)
                if sa > sb:
                    sa, sb = sb, sa
                sz0 = z_base + h * f_a
                sz1 = z_base + h * f_b + z_extra
                bm_ext.add_box_frame(to_w, sa + 0.02, sb - 0.02, n_lo + 0.02, n_hi - 0.02, sz0 + 0.02, sz1 - 0.14, mats["brick"])
                bm_trim.add_box_frame(to_w, sa + 0.012, sb - 0.012, cn0, cn1, sz1 - 0.12, sz1 + 0.04, mats["limestone"])
            # Clean straight raked limestone coping from cleanly above 2nd kneeler (f=0.255) to apex -> ZERO SAT!
            ax_start = ac + side_s * half_w * 0.745
            z_start = z_base + h * 0.255
            _add_raked_coping(bm_trim, to_w, ax_start, z_start, ac, z_peak, cn0, cn1, 0.24, mats["limestone"])
    elif crow_stepped:
        steps = 5
        for side_s in (-1, 1):
            for st_i in range(steps):
                t0 = st_i / steps
                t1 = (st_i + 1) / steps
                sa = ac + side_s * half_w * (1.0 - t1)
                sb = ac + side_s * half_w * (1.0 - t0)
                if sa > sb:
                    sa, sb = sb, sa
                if st_i == steps - 1:
                    if side_s < 0:
                        sb = min(sb, ac - 0.20)
                    else:
                        sa = max(sa, ac + 0.20)
                sz0 = z_base + h * t0
                sz1 = z_base + h * t1 + 0.16
                if sb > sa + 0.06:
                    bm_ext.add_box_frame(to_w, sa + 0.02, sb - 0.02, n_lo + 0.02, n_hi - 0.02, sz0 + 0.02, sz1 - 0.15, mats["brick"])
                    bm_trim.add_box_frame(to_w, sa + 0.015, sb - 0.015, n_lo - 0.04, n_hi + 0.06, sz1 - 0.13, sz1 + 0.03, mats["limestone"])
    elif coping:
        cn0, cn1 = n_lo - 0.05, n_hi + 0.065
        for side_s in (-1, 1):
            ax = a0 if side_s < 0 else a1
            _add_raked_coping(bm_trim, to_w, ax, z_base, ac, z_peak, cn0, cn1, 0.22, mats["limestone"])
        bm_trim.add_box_frame(to_w, a0 - 0.16, a0 + 0.18, cn0 - 0.01, cn1 + 0.01, z_base - 0.08, z_base + 0.10, mats["limestone"])
        bm_trim.add_box_frame(to_w, a1 - 0.18, a1 + 0.16, cn0 - 0.01, cn1 + 0.01, z_base - 0.08, z_base + 0.10, mats["limestone"])

    if finial:
        c_top = to_w(ac, 0.5 * (n_lo + n_hi), z_peak + 0.05)
        bm_trim.add_box_frame(to_w, ac - 0.16, ac + 0.16, n_lo - 0.03, n_hi + 0.04, z_peak + 0.05, z_peak + 0.28, mats["limestone"])
        bm_trim.add_cylinder(c_top, 0.11, z_peak + 0.292, z_peak + 0.44, 10, mats["limestone"])
        bm_trim.add_dome(c_top, 0.14, 0.14, z_peak + 0.452, 0.22, 10, 5, mats["limestone"])

    # Intersecting pitched slate cross-gable roof behind the parapet gable — VALLEY-CLIPPED strictly OUTSIDE main roof!
    if roof_back_n is not None or valley_clip is not None:
        nb_start = n_in - sgn * 0.032
        z_r_peak = z_peak - 0.24
        z_r_eave = z_base - 0.04
        if valley_clip is not None:
            # valley_clip = (n_ridge_ref, z_ridge_ref, slope_main, sgn_out):
            # Main roof plane is: z_main(n) = z_ridge_ref - abs(n - n_ridge_ref) * slope_main
            # Exact valley intersection at z: n_hit(z) = n_ridge_ref + sgn_out * max(0.05, (z_ridge_ref - z) / slope_main)
            n_r_ref, z_r_ref, sl_m, sgn_m = valley_clip
            nb_eave = n_r_ref + sgn_m * max(0.08, (z_r_ref - z_r_eave) / sl_m)
            nb_peak = n_r_ref + sgn_m * max(0.08, (z_r_ref - z_r_peak) / sl_m)
            # Keep valley line cleanly on the exterior side of nb_start (never inverted!)
            if sgn > 0:
                nb_eave = min(nb_start - 0.05, nb_eave)
                nb_peak = min(nb_start - 0.05, nb_peak)
            else:
                nb_eave = max(nb_start + 0.05, nb_eave)
                nb_peak = max(nb_start + 0.05, nb_peak)
        else:
            nb_eave = roof_back_n
            nb_peak = roof_back_n
        for side_s in (-1, 1):
            ae = a0 + 0.016 if side_s < 0 else a1 - 0.016
            ac_s = ac - 0.014 if side_s < 0 else ac + 0.014
            p0 = to_w(ae, nb_start, z_r_eave)
            p1 = to_w(ae, nb_eave, z_r_eave)
            p2 = to_w(ac_s, nb_peak, z_r_peak)
            p3 = to_w(ac_s, nb_start, z_r_peak)
            _emit_thick_roof_slab(bm_roof, p0, p1, p2, p3, 0.14, mats["slate_roof"], mats["plaster"], skip_rim=True)
        r0 = to_w(ac, nb_start - sgn * 0.02, z_r_peak + 0.028)
        r1 = to_w(ac, nb_peak + sgn * 0.02, z_r_peak + 0.028)
        _add_ridge_cap(bm_roof, r0, r1, 0.10, 0.08, mats["copper_dark"])


def _emit_gable_trapezoid(bm_ext, bm_int, to_w, a0, a1, n_out, n_in, z_base, z_peak, za, zb, mats):
    sgn = 1.0 if n_out > n_in else -1.0
    hw = 0.5 * (a1 - a0)
    h = z_peak - z_base
    f0, f1 = (za - z_base) / h, (zb - z_base) / h
    la0, ra0 = a0 + hw * f0, a1 - hw * f0
    la1, ra1 = a0 + hw * f1, a1 - hw * f1
    _emit_quad_pts(bm_ext, to_w, [(la0, n_out, za), (ra0, n_out, za), (ra1, n_out, zb), (la1, n_out, zb)], sgn, mats["brick"])
    _emit_quad_pts(bm_int, to_w, [(la0, n_in, za), (ra0, n_in, za), (ra1, n_in, zb), (la1, n_in, zb)], -sgn, mats["plaster"])


def _emit_quad_pts(bm, to_w, lpts, normal_sgn, mat):
    wpts = [to_w(*p) for p in lpts]
    want = to_w(lpts[0][0], lpts[0][1] + normal_sgn * 0.1, lpts[0][2]) - wpts[0]
    if (wpts[1] - wpts[0]).cross(wpts[3] - wpts[0]).dot(want) < 0:
        wpts = list(reversed(wpts))
    bm.add_face(wpts, mat)


def _emit_tri(bm, to_w, lp0, lp1, lp2, normal_sgn, mat):
    w0, w1, w2 = to_w(*lp0), to_w(*lp1), to_w(*lp2)
    want = to_w(lp0[0], lp0[1] + normal_sgn * 0.1, lp0[2]) - w0
    if (w1 - w0).cross(w2 - w0).dot(want) < 0:
        bm.add_face([w0, w2, w1], mat)
    else:
        bm.add_face([w0, w1, w2], mat)


def _add_raked_coping(bm_trim, to_w, a_eave, z_eave, a_apex, z_apex, n0, n1, thick, mat):
    # Offset slab strictly along rake from eave+0.02 to apex-0.02
    da = a_apex - a_eave
    dz = z_apex - z_eave
    L = math.hypot(da, dz)
    if L < 0.05:
        return
    # Outward-up perpendicular in (a, z)
    na = -dz / L
    nz = da / L
    if nz < 0:
        na, nz = -na, -nz
    # Trim slightly at ends so left/right coping meet cleanly below finial without overlap
    e0 = 0.04 / L
    e1 = 1.0 - 0.14 / L
    aa, za = a_eave + da * e0, z_eave + dz * e0
    ab, zb = a_eave + da * e1, z_eave + dz * e1
    q0 = (aa, za); q1 = (ab, zb)
    q2 = (ab + na * thick, zb + nz * thick); q3 = (aa + na * thick, za + nz * thick)
    pts_a = [to_w(q[0], n0, q[1]) for q in (q0, q1, q2, q3)]
    pts_b = [to_w(q[0], n1, q[1]) for q in (q0, q1, q2, q3)]
    bm_trim.add_face(pts_a, mat)
    bm_trim.add_face(list(reversed(pts_b)), mat)
    for i in range(4):
        j = (i + 1) % 4
        bm_trim.add_face([pts_a[i], pts_a[j], pts_b[j], pts_b[i]], mat)


def _emit_thick_roof_slab(bm_roof, p0, p1, p2, p3, thick, top_mat, bot_mat, skip_rim=False):
    n = (p1 - p0).cross(p3 - p0)
    if n.length < 1e-6:
        return
    n.normalize()
    if n.z < 0:
        p0, p1, p2, p3 = p3, p2, p1, p0
        n = -n
    off = -n * thick
    b0, b1, b2, b3 = p0 + off, p1 + off, p2 + off, p3 + off
    bm_roof.add_face([p0, p1, p2, p3], top_mat)
    bm_roof.add_face([b3, b2, b1, b0], bot_mat)
    if not skip_rim:
        for a, b, c, d in [(p0, p1, b1, b0), (p2, p3, b3, b2)]:
            bm_roof.add_face([a, b, c, d], top_mat)


def _add_ridge_cap(bm, p0, p1, half_w, height, mat):
    d = p1 - p0
    L = d.length
    if L < 0.05:
        return
    u = d / L
    side = Vector((-u.y, u.x, 0.0))
    if side.length < 1e-5:
        return
    side.normalize()
    up = Vector((0, 0, 1))
    # Triangular tent cap
    a0, a1 = p0 - side * half_w, p0 + side * half_w
    a2 = p0 + up * height
    b0, b1 = p1 - side * half_w, p1 + side * half_w
    b2 = p1 + up * height
    bm.add_face([a0, b0, b2, a2], mat)
    bm.add_face([a1, a2, b2, b1], mat)
    bm.add_face([a0, a2, a1], mat)
    bm.add_face([b0, b1, b2], mat)


def add_polygonal_1f_bay(bm_ext, bm_trim, bm_win, bm_roof, bm_int, to_w,
                         s_center, t_wall, s_front_half, s_total_half, t_proj,
                         z_base, z_top, mats):
    """Build a 1-story 3-sided Indiana limestone polygonal bay window with quoined plinth,
    3 tall transomed dark-bronze windows, molded limestone cornice, and faceted weathered
    standing-seam copper hipped cap roof (matching sv_02, sv_05, sv_09)."""
    # 4 vertices of the projecting bay outer skin in (s, t)
    p0 = (s_center - s_total_half, t_wall)
    p1 = (s_center - s_front_half, t_wall + t_proj)
    p2 = (s_center + s_front_half, t_wall + t_proj)
    p3 = (s_center + s_total_half, t_wall)
    thick = 0.28

    # Inner polygon points (inset cleanly inside bay walls, zero overlap with main slab!)
    ip0 = (s_center - s_total_half + thick + 0.03, t_wall + 0.03)
    ip1 = (s_center - s_front_half + thick * 0.45 + 0.02, t_wall + t_proj - thick - 0.02)
    ip2 = (s_center + s_front_half - thick * 0.45 - 0.02, t_wall + t_proj - thick - 0.02)
    ip3 = (s_center + s_total_half - thick - 0.03, t_wall + 0.03)

    # Bay floor slab (interior oak/slate at Z_F1) & ceiling soffit at z_top - 0.14
    bm_int.add_prism(([ip0, ip1, ip2, ip3], to_w), Z_F1 - 0.12, Z_F1, mats["slate_floor"])
    bm_int.add_prism(([ip0, ip1, ip2, ip3], to_w), z_top - 0.14, z_top - 0.02, mats["plaster"])

    # Build each of the 3 outer bay facets with plinth + tall transomed window + limestone corner quoins
    facets = [(p0, p1, ip0, ip1, 1), (p1, p2, ip1, ip2, 2), (p2, p3, ip2, ip3, 1)]
    for (fa, fb, ia, ib, cols) in facets:
        ds, dt = fb[0] - fa[0], fb[1] - fa[1]
        L = math.hypot(ds, dt)
        ux, uy = ds / L, dt / L
        # Outward normal (+t side)
        nx, ny = -uy, ux
        if ny < 0 and abs(nx) < 0.99:
            nx, ny = -nx, -ny
        if (fa == p0 and nx > 0) or (fa == p2 and nx < 0):
            nx, ny = -nx, -ny

        def _ftw(a, n, z, _fa=fa, _ux=ux, _uy=uy, _nx=nx, _ny=ny):
            return to_w(_fa[0] + a * _ux + n * _nx, _fa[1] + a * _uy + n * _ny, z)

        margin = 0.22 if cols == 2 else 0.24
        ops = [{
            "a0": margin, "a1": L - margin,
            "z0": Z_WT + 0.16, "z1": z_top - 0.34,
            "cols": cols, "transom_z": z_top - 1.02, "kind": "transom"
        }]
        # Lower bay plinth below water-table: authentic running-bond RED BRICK w/ staggered Indiana limestone corner quoins (sv_02, sv_05!)
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _ftw,
                         0.0, L, 0.0, -thick, z_base, Z_WT - 0.125, [], mats,
                         wall_mat_key="brick", int_mat_key="plaster",
                         emit_interior=False, quoins=False)
        for qi, (qz0, qz1, qw) in enumerate([(0.02, 0.48, 0.28), (0.52, 0.98, 0.18)]):
            bm_trim.add_box_frame(_ftw, 0.02, 0.02 + qw, 0.012, 0.055, qz0, qz1, mats["limestone"])
            bm_trim.add_box_frame(_ftw, L - 0.02 - qw, L - 0.02, 0.012, 0.055, qz0, qz1, mats["limestone"])
        # Upper bay story above water-table: carved Indiana limestone framing the tall transomed windows
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _ftw,
                         0.0, L, 0.0, -thick, Z_WT - 0.125, z_top, ops, mats,
                         wall_mat_key="limestone", int_mat_key="plaster",
                         emit_interior=True, quoins=False)
        # Limestone water-table belt course on bay face (trimmed inside corners -> ZERO SAT!)
        bm_trim.add_box_frame(_ftw, 0.06, L - 0.06, 0.012, 0.105, Z_WT - 0.115, Z_WT + 0.02, mats["limestone"])
        # Molded limestone cornice crowning bay
        bm_trim.add_box_frame(_ftw, 0.06, L - 0.06, 0.012, 0.16, z_top - 0.20, z_top, mats["limestone"])

    # Faceted weathered standing-seam copper hipped roof above limestone cornice
    apex = to_w(s_center, t_wall - 0.05, z_top + 0.92)
    eave_pts = [
        to_w(p0[0] - 0.10, p0[1], z_top + 0.015),
        to_w(p1[0] - 0.08, p1[1] + 0.12, z_top + 0.015),
        to_w(p2[0] + 0.08, p2[1] + 0.12, z_top + 0.015),
        to_w(p3[0] + 0.10, p3[1], z_top + 0.015),
    ]
    for i in range(3):
        bm_roof.add_face([eave_pts[i], eave_pts[i + 1], apex], mats["copper_dark"])
    # Standing-seam copper ribs along hips
    for ep in eave_pts[1:3]:
        _add_ridge_cap(bm_roof, ep, apex, 0.03, 0.035, mats["copper_dark"])


def add_north_oriel_and_portal(bm_ext, bm_trim, bm_win, bm_door, bm_int, mats):
    """Shealy Hall's signature North 3rd St. Plaza centerpiece (sv_01, sv_05):
    - Tudor-arched Indiana limestone portal with carved Lion-and-Shield overdoor relief
    - Deep arched dark oak entry door + limestone steps + black wrought-iron handrails
    - Hanging verdigris-copper Gothic wall lantern + bronze 'FRANCES M. SHEALY HALL 1937' plaque
    - Cantilevered 2-story 3-sided Indiana limestone oriel bay (F02 + F03) on stepped corbels
      with carved Gothic spandrel shield panels & crenellated stone parapet."""
    stone = mats["limestone"]
    bronze = mats["bronze"]
    oak = mats["door_oak"]

    # 1. Limestone steps & landing leading up from 3rd St Plaza (Z=0.00 -> Z_F1=1.22)
    # 7 crisp limestone risers from V=0.02 out to V=2.65
    n_steps = 6
    step_d = 0.34
    step_h = (Z_F1 - 0.02) / n_steps
    # Top landing at door threshold
    bm_trim.add_box_frame(uv_to_world, -1.75, 1.75, 0.02, 1.05, 0.0, Z_F1 - 0.02, stone)
    for i in range(n_steps):
        vy0 = 1.06 + i * step_d
        vy1 = vy0 + step_d - 0.008
        sz1 = (n_steps - 1 - i) * step_h + step_h * 0.85
        if sz1 > 0.04:
            bm_trim.add_box_frame(uv_to_world, -1.68, 1.68, vy0, vy1, 0.0, sz1, stone)
    # Stone cheek walls flanking steps
    for sx in (-1, 1):
        bm_trim.add_box_frame(uv_to_world, sx * 1.78 if sx > 0 else -2.08, sx * 2.08 if sx > 0 else -1.78,
                              0.02, 3.12, 0.0, 0.72, stone)
        # Black wrought-iron handrails (vertical balusters cleanly inset from stone cheek walls & landing!)
        rx = sx * 1.54
        for pi, py in enumerate([0.36, 0.98, 1.74, 2.46, 3.04]):
            pz0 = Z_F1 + 0.008 if py <= 1.05 else max(0.02, Z_F1 - 0.02 - ((py - 1.05) / (n_steps * step_d)) * Z_F1)
            bm_door.add_box_frame(uv_to_world, rx - 0.022, rx + 0.022, py - 0.022, py + 0.022, pz0, pz0 + 0.90, bronze)
        # Sloped handrail segment
        p_top = uv_to_world(rx, 0.34, Z_F1 + 0.92)
        p_mid = uv_to_world(rx, 0.98, Z_F1 + 0.92)
        p_bot = uv_to_world(rx, 3.06, 0.94)
        _add_ridge_cap(bm_door, p_top, p_mid, 0.028, 0.032, bronze)
        _add_ridge_cap(bm_door, p_mid, p_bot, 0.028, 0.032, bronze)

    # 2. True Four-Centered Tudor Pointed-Arch Indiana Limestone Portal Surround (sv_01, sv_05!)
    # Moulded stone jambs + full-height stepped inner splay sealing 100% of wall opening (ZERO brick/daylight slits!)
    bm_trim.add_box_frame(uv_to_world, -1.62, -1.04, 0.014, 0.28, Z_F1, 3.66, stone)
    bm_trim.add_box_frame(uv_to_world, 1.04, 1.62, 0.014, 0.28, Z_F1, 3.66, stone)
    bm_trim.add_box_frame(uv_to_world, -1.01, -0.775, -0.405, 0.22, Z_F1 + 0.014, 3.65, stone)
    bm_trim.add_box_frame(uv_to_world, 0.775, 1.01, -0.405, 0.22, Z_F1 + 0.014, 3.65, stone)
    # Watertight upper door-reveal stone lintel infill inside wall thickness (-0.405..-0.145) above door frame
    bm_trim.add_box_frame(uv_to_world, -0.76, 0.76, -0.405, -0.145, 3.575, 3.648, stone)
    # Interior Tudor dark-oak cased portal surround inside Lobby (V=-0.49..-0.434 -> ZERO daylight slits in int_03!)
    bm_door.add_box_frame(uv_to_world, -1.16, -0.72, -0.49, -0.434, Z_F1 + 0.012, 3.54, oak)
    bm_door.add_box_frame(uv_to_world, 0.72, 1.16, -0.49, -0.434, Z_F1 + 0.012, 3.54, oak)
    bm_door.add_box_frame(uv_to_world, -1.20, 1.20, -0.505, -0.434, 3.555, 3.78, oak)
    # Sculpted four-centered Tudor pointed arch spandrel infill & recessed stone archivolts (Z = 2.95 .. 3.65!)
    # Helper curve for four-centered Tudor pointed arch spanning U = -0.78 .. +0.78, spring Z=2.95 -> apex Z=3.54
    def _tudor_arch_z(u_abs):
        f = min(1.0, u_abs / 0.78)
        # Smooth flattened Tudor pointed arch curve
        return 2.95 + 0.59 * (1.0 - f ** 1.65) ** 0.78

    n_arch = 12
    for ai in range(n_arch):
        u0 = -0.765 + 1.53 * (ai / n_arch)
        u1 = -0.765 + 1.53 * ((ai + 1) / n_arch)
        za0 = _tudor_arch_z(abs(u0))
        za1 = _tudor_arch_z(abs(u1))
        # Carved Gothic limestone spandrel block above arch curve up to Z=3.65 (flush with inner splays, ZERO gaps!)
        for v_lo, v_hi in [(-0.135, 0.24)]:
            fpts = [uv_to_world(u0, v_hi, za0), uv_to_world(u1, v_hi, za1),
                    uv_to_world(u1, v_hi, 3.65), uv_to_world(u0, v_hi, 3.65)]
            bpts = [uv_to_world(u0, v_lo, za0), uv_to_world(u1, v_lo, za1),
                    uv_to_world(u1, v_lo, 3.65), uv_to_world(u0, v_lo, 3.65)]
            bm_trim.add_face(fpts, stone)
            bm_trim.add_face(list(reversed(bpts)), stone)
            bm_trim.add_face([bpts[0], bpts[1], fpts[1], fpts[0]], stone)  # Arch soffit
            bm_trim.add_face([bpts[3], fpts[3], fpts[2], bpts[2]], stone)  # Top
        # Projecting molded stone hood/archivolt rib along arch intrados
        bm_trim.add_cyl_axis(uv_to_world(u0, 0.26, za0 + 0.03), uv_to_world(u1, 0.26, za1 + 0.03), 0.055, 8, stone)
    # Recessed gothic trefoil medallion dots in left & right arch spandrels
    for sx in (-1, 1):
        bm_trim.add_cyl_axis(uv_to_world(sx * 0.62, 0.25, 3.46), uv_to_world(sx * 0.62, 0.285, 3.46), 0.085, 10, stone)
    # Carved limestone overdoor entablature housing the iconic Lion-and-Shield relief!
    bm_trim.add_box_frame(uv_to_world, -1.68, 1.68, 0.014, 0.32, 3.68, 4.56, stone)
    bm_trim.add_box_frame(uv_to_world, -1.80, 1.80, 0.014, 0.38, 4.58, 4.74, stone)  # Cornice shelf
    p0 = uv_to_world(-0.74, 0.334, 3.74)
    p1 = uv_to_world(0.74, 0.334, 3.74)
    p2 = uv_to_world(0.74, 0.334, 4.52)
    p3 = uv_to_world(-0.74, 0.334, 4.52)
    bm_trim.add_uv_panel(p1, p0, p3, p2, mats["lion_tex"])

    # Continuous Beveled Stile-and-Rail Tudor Dark-Oak Entry Door (ZERO horizontal seam below glass, ZERO daylight slit, ZERO SAT!)
    bm_door.add_box_frame(uv_to_world, -0.76, -0.68, -0.29, -0.15, Z_F1 + 0.01, 3.55, oak)
    bm_door.add_box_frame(uv_to_world, 0.68, 0.76, -0.29, -0.15, Z_F1 + 0.01, 3.55, oak)
    # Full-height continuous left & right stiles (Z_F1+0.02..3.56) framing recessed center rails & sealed vision lite (>=10mm clear!)
    bm_door.add_box_frame(uv_to_world, -0.665, -0.225, -0.26, -0.175, Z_F1 + 0.02, 3.56, oak)
    bm_door.add_box_frame(uv_to_world, 0.225, 0.665, -0.26, -0.175, Z_F1 + 0.02, 3.56, oak)
    bm_door.add_box_frame(uv_to_world, -0.215, 0.215, -0.255, -0.180, Z_F1 + 0.02, 2.33, oak)
    bm_door.add_box_frame(uv_to_world, -0.215, 0.215, -0.255, -0.180, 3.13, 3.56, oak)
    # Recessed decorative lower vertical Tudor plank molding inset cleanly between stiles (>=12mm clear of rails & stiles!)
    bm_door.add_box_frame(uv_to_world, -0.19, 0.19, -0.168, -0.152, Z_F1 + 0.14, 2.22, oak)
    # Glazed vision lite cleanly recessed inside solid oak stiles & rails (ZERO slit around glass!)
    _emit_wall_quad(bm_win, uv_to_world, -0.22, 0.22, -0.218, 2.32, 3.14, 1.0, mats["glass"])
    # Gothic wrought-iron decorative diamond grille over vision pane (kept off pane center -> 0% blocked, >=15mm clear!)
    for gx in (-0.11, 0.11):
        bm_door.add_box_frame(uv_to_world, gx - 0.008, gx + 0.008, -0.165, -0.152, 2.33, 3.13, bronze)
    for gz in (2.52, 2.94):
        bm_door.add_box_frame(uv_to_world, -0.20, 0.20, -0.148, -0.136, gz - 0.008, gz + 0.008, bronze)
    # Sculpted dark-bronze Tudor vertical pull handle & escutcheon plate (>=13mm clear of stile face -0.175!)
    bm_door.add_box_frame(uv_to_world, 0.45, 0.52, -0.162, -0.145, 1.98, 2.32, bronze)
    bm_door.add_cyl_axis(uv_to_world(0.485, -0.138, 2.04), uv_to_world(0.485, -0.092, 2.04), 0.012, 8, bronze)
    bm_door.add_cyl_axis(uv_to_world(0.485, -0.138, 2.26), uv_to_world(0.485, -0.092, 2.26), 0.012, 8, bronze)
    bm_door.add_cyl_axis(uv_to_world(0.485, -0.092, 2.03), uv_to_world(0.485, -0.092, 2.27), 0.014, 10, bronze)

    # Hanging Verdigris-Copper Gothic Wall Lantern (east/left of North doorway per sv_01!)
    bm_door.add_box_frame(uv_to_world, 1.88, 2.02, 0.016, 0.42, 3.39, 3.47, bronze)
    c_lan = uv_to_world(1.95, 0.34, 2.86)
    bm_door.add_cylinder(c_lan, 0.13, 2.86, 3.23, 6, mats["lamp_shade"])
    bm_door.add_dome(c_lan, 0.16, 0.16, 3.245, 0.14, 6, 3, mats["verdigris"])
    bm_door.add_cylinder(c_lan, 0.04, 2.74, 2.845, 6, mats["verdigris"])

    # Bronze Building Plaque "FRANCES M. SHEALY HALL / WINDSOR 1937" (west of doorway, offset 14mm)
    bm_trim.add_box_frame(uv_to_world, -2.54, -1.78, 0.014, 0.048, 2.66, 3.12, bronze)
    q0 = uv_to_world(-2.50, 0.062, 2.70)
    q1 = uv_to_world(-1.82, 0.062, 2.70)
    q2 = uv_to_world(-1.82, 0.062, 3.08)
    q3 = uv_to_world(-2.50, 0.062, 3.08)
    bm_trim.add_uv_panel(q1, q0, q3, q2, mats["plaque_tex"])

    # 3. Cantilevered 2-Story 3-Sided Indiana Limestone Oriel Bay (F02 & F03: Z = 4.78 .. 11.42)
    # Stepped corbelled limestone base (starts cleanly at V=0.028 -> ZERO SAT with wall/oriel!)
    corbel_tiers = [
        (4.78, 4.98, 1.62, 1.05, 0.45),
        (5.00, 5.22, 1.84, 1.18, 0.72),
        (5.24, 5.44, 2.08, 1.32, 0.98),
    ]
    for z0, z1, hw_base, hw_front, proj in corbel_tiers:
        poly = [(-hw_base, 0.028), (-hw_front, proj), (hw_front, proj), (hw_base, 0.028)]
        bm_trim.add_prism((poly, uv_to_world), z0, z1, stone)

    # 3-sided oriel masonry walls across F02 (5.48..7.62), carved spandrel (7.64..8.46), F03 (8.48..10.75)
    o_p0, o_p1, o_p2, o_p3 = (-2.12, 0.014), (-1.34, 1.04), (1.34, 1.04), (2.12, 0.014)
    o_ip0, o_ip1, o_ip2, o_ip3 = (-1.80, 0.045), (-1.15, 0.74), (1.15, 0.74), (1.80, 0.045)
    # Oriel interior floor slabs (F02 & F03) & ceiling (cleanly inset from stone facade!)
    bm_int.add_prism(([o_ip0, o_ip1, o_ip2, o_ip3], uv_to_world), Z_F2 + 0.65, Z_F2 + 0.71, mats["oak_warm"])
    bm_int.add_prism(([o_ip0, o_ip1, o_ip2, o_ip3], uv_to_world), Z_F3 - 0.10, Z_F3 + 0.02, mats["oak_warm"])
    bm_int.add_prism(([o_ip0, o_ip1, o_ip2, o_ip3], uv_to_world), 10.78, 10.90, mats["plaster"])

    for (fa, fb, cols) in [(o_p0, o_p1, 1), (o_p1, o_p2, 2), (o_p2, o_p3, 1)]:
        du, dv = fb[0] - fa[0], fb[1] - fa[1]
        L = math.hypot(du, dv)
        ux, uy = du / L, dv / L
        nx, ny = -uy, ux
        if ny < 0:
            nx, ny = -nx, -ny

        def _otw(a, n, z, _fa=fa, _ux=ux, _uy=uy, _nx=nx, _ny=ny):
            return uv_to_world(_fa[0] + a * _ux + n * _nx, _fa[1] + a * _uy + n * _ny, z)

        m_side = 0.24 if cols == 2 else 0.18
        ops = [
            {"a0": m_side, "a1": L - m_side, "z0": 5.56, "z1": 7.34, "cols": cols, "kind": "casement"},
            {"a0": m_side, "a1": L - m_side, "z0": 8.60, "z1": 10.38, "cols": cols, "kind": "casement"},
        ]
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _otw,
                         0.0, L, 0.0, -0.26, 5.48, 10.90, ops, mats,
                         wall_mat_key="limestone", int_mat_key="plaster",
                         emit_interior=True, quoins=False)
        # Carved Tudor Gothic Quatrefoil & Shield Spandrel Medallions between F02 and F03 (sv_01 & sv_05!)
        bm_trim.add_box_frame(_otw, 0.02, L - 0.02, 0.012, 0.085, 7.52, 7.64, stone)
        bm_trim.add_box_frame(_otw, 0.02, L - 0.02, 0.012, 0.085, 8.38, 8.50, stone)
        n_shields = 3 if cols == 2 else 1
        sw = (L - 0.36) / n_shields
        for si in range(n_shields):
            sa = 0.18 + si * sw + 0.06
            sb = 0.18 + (si + 1) * sw - 0.06
            bm_trim.add_box_frame(_otw, sa, sb, 0.012, 0.060, 7.70, 8.32, stone)
            # Carved Gothic quatrefoil & shield medallion relief offset 14mm proud of stone frame -> ZERO SAT!
            mp0, mp1 = _otw(sa + 0.03, 0.074, 7.73), _otw(sb - 0.03, 0.074, 7.73)
            mp2, mp3 = _otw(sb - 0.03, 0.074, 8.29), _otw(sa + 0.03, 0.074, 8.29)
            bm_trim.add_uv_panel(mp1, mp0, mp3, mp2, mats["oriel_shield_tex"])
        # Crenellated limestone battlement parapet at top of oriel (Z = 10.92 .. 11.46)
        bm_trim.add_box_frame(_otw, 0.06, L - 0.06, 0.012, 0.13, 10.92, 11.12, stone)
        n_merl = 3 if cols == 2 else 2
        mw = L / n_merl
        for mi in range(n_merl):
            ma = mi * mw + 0.08
            mb = (mi + 1) * mw - 0.08
            bm_trim.add_box_frame(_otw, ma, mb, -0.18, 0.10, 11.14, 11.46, stone)
    # Flat lead/copper cap inside crenellated oriel top (inset from outer parapet!)
    bm_trim.add_prism(([o_ip0, o_ip1, o_ip2, o_ip3], uv_to_world), 10.94, 11.06, mats["copper_dark"])


def add_crenellated_2story_wing_bay(bm_ext, bm_trim, bm_win, bm_int, side, s0, s1, t_wall, mats):
    """Iconic 2-story projecting crenellated brick-and-limestone rectangular bay on NW & NE wings
    (clearly visible in sv_02, sv_04, sv_09 right below the tall brick chimneys!)."""
    stone = mats["limestone"]
    t_proj = t_wall + 0.62

    def _btw(a, n, z):
        return wing_to_world(side, a, n, z)

    # Corbelled Indiana limestone ledge base at F02 sill (Z = 4.46 .. 4.92)
    bm_trim.add_box_frame(_btw, s0 - 0.08, s1 + 0.08, t_wall + 0.014, t_proj - 0.18, 4.46, 4.66, stone)
    bm_trim.add_box_frame(_btw, s0 - 0.14, s1 + 0.14, t_wall + 0.014, t_proj + 0.06, 4.68, 4.90, stone)

    # Front punched brick face across F02 & F03 (Z = 4.92 .. 10.80)
    ops = [
        {"a0": s0 + 0.44, "a1": s1 - 0.44, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"},
        {"a0": s0 + 0.44, "a1": s1 - 0.44, "z0": 8.48, "z1": 10.22, "cols": 2, "kind": "casement"},
    ]
    add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _btw,
                     s0, s1, t_proj, t_proj - 0.32, 4.92, 10.80, ops, mats,
                     wall_mat_key="brick", int_mat_key="plaster", emit_interior=True, quoins=False)

    # Left & right return cheeks connecting back to t_wall (cleanly inset from front & wall faces!)
    bm_ext.add_box_frame(_btw, s0 + 0.015, s0 + 0.26, t_wall + 0.028, t_proj - 0.020, 4.92, 10.80, mats["brick"])
    bm_ext.add_box_frame(_btw, s1 - 0.26, s1 - 0.015, t_wall + 0.028, t_proj - 0.020, 4.92, 10.80, mats["brick"])

    # Carved double-shield limestone spandrel between F02 & F03 (strictly between corner quoins -> ZERO SAT!)
    bm_trim.add_box_frame(_btw, s0 + 0.32, s1 - 0.32, t_proj + 0.012, t_proj + 0.085, 7.46, 7.58, stone)
    bm_trim.add_box_frame(_btw, s0 + 0.32, s1 - 0.32, t_proj + 0.012, t_proj + 0.085, 8.24, 8.36, stone)
    sm = 0.5 * (s0 + s1)
    for sa_s, sb_s in [(sm - 0.56, sm - 0.08), (sm + 0.08, sm + 0.56)]:
        bm_trim.add_box_frame(_btw, sa_s, sb_s, t_proj + 0.012, t_proj + 0.068, 7.64, 8.18, stone)
        # Carved Gothic quatrefoil & shield medallion relief matching sv_06 (offset 14mm proud -> ZERO SAT!)
        mp0, mp1 = _btw(sa_s + 0.025, t_proj + 0.082, 7.665), _btw(sb_s - 0.025, t_proj + 0.082, 7.665)
        mp2, mp3 = _btw(sb_s - 0.025, t_proj + 0.082, 8.155), _btw(sa_s + 0.025, t_proj + 0.082, 8.155)
        if side < 0:
            bm_trim.add_uv_panel(mp1, mp0, mp3, mp2, mats["oriel_shield_tex"])
        else:
            bm_trim.add_uv_panel(mp0, mp1, mp2, mp3, mats["oriel_shield_tex"])

    # Limestone corner quoins up both corners of bay (strictly outside [s0+0.32, s1-0.32])
    for qi in range(12):
        qz0 = 4.96 + qi * 0.48
        qz1 = qz0 + 0.42
        qw = 0.28 if qi % 2 == 0 else 0.18
        bm_trim.add_box_frame(_btw, s0 - 0.04, s0 + qw, t_proj + 0.012, t_proj + 0.065, qz0, qz1, stone)
        bm_trim.add_box_frame(_btw, s1 - qw, s1 + 0.04, t_proj + 0.012, t_proj + 0.065, qz0, qz1, stone)

    # Battlemented / crenellated limestone parapet at top (Z = 10.82 .. 11.42)
    bm_trim.add_box_frame(_btw, s0 - 0.06, s1 + 0.06, t_wall + 0.02, t_proj + 0.09, 10.82, 11.00, stone)
    for mi in range(3):
        ma = s0 + mi * ((s1 - s0) / 3.0) + 0.08
        mb = s0 + (mi + 1) * ((s1 - s0) / 3.0) - 0.08
        bm_trim.add_box_frame(_btw, ma, mb, t_proj - 0.24, t_proj + 0.06, 11.02, 11.40, stone)
    # Flat copper cap inside battlements
    bm_trim.add_box_frame(_btw, s0 + 0.04, s1 - 0.04, t_wall + 0.02, t_proj - 0.26, 11.02, 11.12, mats["copper_dark"])


def add_roof_dormer(bm_ext, bm_trim, bm_win, bm_roof, bm_int, side, s_center, t_front, z_floor, mats):
    """Pitched charcoal-slate F04 courtyard roof dormer — VALLEY-CLIPPED strictly OUTSIDE main roof slope so ZERO slate enters 4F attic!"""
    half_w = 1.05
    z_eave_d = z_floor + 2.05
    z_peak_d = z_floor + 3.05
    # Exact courtyard (-t) main roof slope intersection at z: t_hit(z) = -(Z_RIDGE - z) / SLOPE_MAIN
    t_hit_eave = -(Z_RIDGE - z_eave_d) / SLOPE_MAIN  # ~ -3.79m (cleanly outside 4F room interior!)
    t_hit_peak = -(Z_RIDGE - z_peak_d) / SLOPE_MAIN  # ~ -2.83m (cleanly at main roof plane!)

    def _dtw(a, n, z):
        return wing_to_world(side, a, n, z)

    # Front dormer wall with paired casement window (pushed proudly in front of roof slope -> 0% blocked!)
    ops = [{"a0": s_center - 0.72, "a1": s_center + 0.72, "z0": z_floor + 0.42, "z1": z_eave_d - 0.16, "cols": 2, "kind": "casement"}]
    add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _dtw,
                     s_center - half_w, s_center + half_w, t_front, t_front + 0.24, z_floor + 0.12, z_eave_d,
                     ops, mats, wall_mat_key="limestone", int_mat_key="plaster", emit_interior=True, quoins=False)
    # Front gable triangle
    _emit_tri(bm_ext, _dtw, (s_center - half_w, t_front, z_eave_d), (s_center + half_w, t_front, z_eave_d),
              (s_center, t_front, z_peak_d), -1.0, mats["limestone"])
    # Triangular/trapezoidal slate-clad dormer cheeks clipped strictly OUTSIDE main roof slope!
    t_hit_bot = -(Z_RIDGE - (z_floor + 0.12)) / SLOPE_MAIN  # ~ -5.65m
    for ds in (-1, 1):
        ca = s_center + ds * half_w
        cb = ca - ds * 0.16
        c0, c1 = (ca, cb) if ca < cb else (cb, ca)
        # Emit clean sloped triangle cheek strictly outside main roof (z_bot..z_eave_d, t_front+0.26..t_hit(z))
        p_fb = _dtw(ca, t_front + 0.26, z_floor + 0.12)
        p_ft = _dtw(ca, t_front + 0.26, z_eave_d - 0.02)
        p_bt = _dtw(ca, t_hit_eave - 0.04, z_eave_d - 0.02)
        p_bb = _dtw(ca, max(t_front + 0.30, t_hit_bot - 0.04), z_floor + 0.12)
        bm_roof.add_face([p_fb, p_bb, p_bt, p_ft] if ds > 0 else [p_ft, p_bt, p_bb, p_fb], mats["slate_roof"])
        # Inner cream-plaster dormer cheek lining so interior sees smooth plaster!
        pi_fb = _dtw(cb, t_front + 0.26, z_floor + 0.12)
        pi_ft = _dtw(cb, t_front + 0.26, z_eave_d - 0.02)
        pi_bt = _dtw(cb, t_hit_eave - 0.04, z_eave_d - 0.02)
        pi_bb = _dtw(cb, max(t_front + 0.30, t_hit_bot - 0.04), z_floor + 0.12)
        bm_int.add_face([pi_ft, pi_bt, pi_bb, pi_fb] if ds > 0 else [pi_fb, pi_bb, pi_bt, pi_ft], mats["plaster"])
    # Pitched slate dormer roof slopes clipped strictly at main roof valley!
    for ds in (-1, 1):
        ae = s_center + ds * (half_w + 0.16)
        ac_s = s_center + ds * 0.014
        p0 = _dtw(ae, t_front - 0.16, z_eave_d - 0.08)
        p1 = _dtw(ae, t_hit_eave - 0.02, z_eave_d - 0.08)
        p2 = _dtw(ac_s, t_hit_peak - 0.02, z_peak_d + 0.06)
        p3 = _dtw(ac_s, t_front - 0.16, z_peak_d + 0.06)
        _emit_thick_roof_slab(bm_roof, p0, p1, p2, p3, 0.10, mats["slate_roof"], mats["plaster"], skip_rim=True)
    _add_ridge_cap(bm_roof, _dtw(s_center, t_front - 0.16, z_peak_d + 0.085), _dtw(s_center, t_hit_peak - 0.02, z_peak_d + 0.085), 0.07, 0.06, mats["copper_dark"])


def add_brick_chimney(bm_ext, bm_trim, to_w, a0, a1, n0, n1, z0, z_top, mats):
    """Tall English Tudor rectangular red-brick chimney stack with stepped Indiana limestone cap."""
    bm_ext.add_box_frame(to_w, a0, a1, n0, n1, z0, z_top - 0.36, mats["brick"])
    bm_trim.add_box_frame(to_w, a0 - 0.10, a1 + 0.10, n0 - 0.10, n1 + 0.10, z_top - 0.34, z_top - 0.16, mats["limestone"])
    bm_trim.add_box_frame(to_w, a0 - 0.04, a1 + 0.04, n0 - 0.04, n1 + 0.04, z_top - 0.14, z_top, mats["limestone"])
    # Twin dark terra-cotta / bronze flue pots
    am = 0.5 * (a0 + a1)
    nm = 0.5 * (n0 + n1)
    for da in (-0.34, 0.34):
        c = to_w(am + da, nm, z_top)
        bm_trim.add_cylinder(c, 0.14, z_top + 0.01, z_top + 0.34, 10, mats["brick"])


def add_verdigris_cupola(bm_roof, bm_trim, mats):
    """Iconic oxidized verdigris-green copper roof cupola/ventilator on SW wing ridge
    (24-seg smooth dome w/ 8 raised standing-seam ribs, molded copper cornice & louvered lantern — ext_14!)."""
    c = wing_to_world(-1, 27.2, 0.0, Z_RIDGE - 0.30)
    # Octagonal limestone base plinth + molded cap
    bm_trim.add_cylinder(c, 0.72, Z_RIDGE - 0.30, Z_RIDGE + 0.40, 8, mats["limestone"])
    bm_trim.add_cylinder(c, 0.77, Z_RIDGE + 0.415, Z_RIDGE + 0.48, 8, mats["limestone"])
    # Louvered dark-bronze lantern core + 8 slender limestone corner pilasters + horizontal louver slats
    bm_roof.add_cylinder(c, 0.58, Z_RIDGE + 0.495, Z_RIDGE + 1.15, 8, mats["bronze"])
    for li in range(8):
        ang = 2.0 * math.pi * li / 8.0 + math.pi / 8.0
        pc = Vector((c.x + 0.62 * math.cos(ang), c.y + 0.62 * math.sin(ang), Z_RIDGE + 0.495))
        bm_trim.add_cylinder(pc, 0.048, Z_RIDGE + 0.495, Z_RIDGE + 1.15, 8, mats["limestone"])
    for lz in [0.60, 0.74, 0.88, 1.02]:
        bm_roof.add_cylinder(c, 0.615, Z_RIDGE + lz, Z_RIDGE + lz + 0.032, 8, mats["copper_dark"])
    # Molded octagonal verdigris cornice + 24-segment smooth-shaded copper cupola dome + 8 standing-seam ribs + finial!
    bm_roof.add_cylinder(c, 0.78, Z_RIDGE + 1.165, Z_RIDGE + 1.28, 24, mats["verdigris"])
    bm_roof.add_smooth_dome(c, 0.72, 0.72, Z_RIDGE + 1.295, 0.80, 24, 10, mats["verdigris"])
    for ri in range(8):
        ang = 2.0 * math.pi * ri / 8.0
        for rs in range(5):
            phi0 = 0.5 * math.pi * rs / 5.0
            phi1 = 0.5 * math.pi * (rs + 1) / 5.0
            p0 = Vector((c.x + 0.735 * math.cos(phi0) * math.cos(ang),
                         c.y + 0.735 * math.cos(phi0) * math.sin(ang),
                         Z_RIDGE + 1.295 + 0.815 * math.sin(phi0)))
            p1 = Vector((c.x + 0.735 * math.cos(phi1) * math.cos(ang),
                         c.y + 0.735 * math.cos(phi1) * math.sin(ang),
                         Z_RIDGE + 1.295 + 0.815 * math.sin(phi1)))
            bm_roof.add_cyl_axis(p0, p1, 0.018, 6, mats["copper_dark"], cap0=False, cap1=False)
    bm_roof.add_smooth_dome(c, 0.11, 0.11, Z_RIDGE + 2.09, 0.11, 16, 6, mats["verdigris"])
    bm_roof.add_cylinder(c, 0.032, Z_RIDGE + 2.21, Z_RIDGE + 2.66, 12, mats["verdigris"])


# =============================================================================
# FULL EXTERIOR SHELL (56-VERTEX CHEVRON + CONTINUOUS SLATE ROOF + ALL GABLES)
# =============================================================================
def build_exterior_shell(buckets, mats):
    bm_ext = buckets["ext"]
    bm_trim = buckets["trim"]
    bm_roof = buckets["roof"]
    bm_win = buckets["win"]
    bm_door = buckets["door"]
    bm_int = buckets["int"]

    stone = mats["limestone"]
    copper = mats["copper_dark"]

    # -------------------------------------------------------------------------
    # A. CENTRAL NORTH FRONT BLOCK (U = -6.50 .. +6.50, V = 0.00) + CHAMFERS
    # -------------------------------------------------------------------------
    # North central wall (crow-stepped gable rises from Z=11.00 to Z_N_PEAK=18.37!)
    n_ops = [
        # Basement windows below water table
        {"a0": -5.65, "a1": -4.05, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"},
        {"a0": 4.05,  "a1": 5.65,  "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"},
        # 1F Central entrance doorway (opening behind Tudor portal)
        {"a0": -1.02, "a1": 1.02,  "z0": Z_F1, "z1": 3.66, "cols": 2, "kind": "door_arch"},
        # 1F flanking windows (sv_01: left/east paired casement, right/west tall transomed window!)
        {"a0": -5.35, "a1": -3.55, "z0": 1.48, "z1": 4.08, "cols": 2, "transom_z": 3.22, "kind": "transom"},
        {"a0": 3.55,  "a1": 5.25,  "z0": 1.85, "z1": 3.55, "cols": 2, "kind": "casement"},
        # 2F central oriel opening (open into cantilevered oriel!) + flanking paired casements
        {"a0": -1.65, "a1": 1.65,  "z0": 5.52, "z1": 7.36, "cols": 2, "kind": "open_arch"},
        {"a0": -5.25, "a1": -3.55, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"},
        {"a0": 3.55,  "a1": 5.25,  "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"},
        # 3F central oriel opening + flanking paired casements
        {"a0": -1.65, "a1": 1.65,  "z0": 8.58, "z1": 10.42, "cols": 2, "kind": "open_arch"},
        {"a0": -5.25, "a1": -3.55, "z0": 8.56, "z1": 10.30, "cols": 2, "kind": "casement"},
        {"a0": 3.55,  "a1": 5.25,  "z0": 8.56, "z1": 10.30, "cols": 2, "kind": "casement"},
    ]
    add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, uv_to_world,
                     -6.50, 6.50, 0.0, -WALL_T, -0.10, 11.40, n_ops, mats)
    # North wall limestone water-table belt course (trimmed clear of portal & corner quoins!)
    bm_trim.add_box_frame(uv_to_world, -6.48, -1.80, 0.012, 0.11, Z_WT - 0.12, Z_WT + 0.02, stone)
    bm_trim.add_box_frame(uv_to_world, 1.80, 6.48, 0.012, 0.11, Z_WT - 0.12, Z_WT + 0.02, stone)
    # Corner limestone quoins at U = +/-6.50 (start cleanly above water table!)
    for sx in (-1, 1):
        for qi in range(18):
            qz0 = 1.24 + qi * 0.56
            qz1 = qz0 + 0.48
            qw = 0.30 if qi % 2 == 0 else 0.18
            ua, ub = (-6.50, -6.50 + qw) if sx < 0 else (6.50 - qw, 6.50)
            bm_trim.add_box_frame(uv_to_world, ua, ub, 0.014, 0.06, qz0, qz1, stone)

    # Central North Crow-Stepped Gable (Z = 11.40 -> Z_N_PEAK = 18.37, returning back to V = -6.661!)
    n_gable_wins = [
        {"a0": -4.65, "a1": -3.65, "z0": 11.95, "z1": 12.82, "cols": 1, "kind": "casement"},
        {"a0": 3.65,  "a1": 4.65,  "z0": 11.95, "z1": 12.82, "cols": 1, "kind": "casement"},
        {"a0": -0.95, "a1": 0.95,  "z0": 13.45, "z1": 14.95, "cols": 2, "kind": "casement"},
    ]
    # Central North Gable (Z = 11.40 -> Z_N_PEAK = 18.37): straight-sloped limestone coping rising from 2 stepped corner kneelers (sv_01, sv_02, sv_05!)
    add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, uv_to_world,
                     -6.50, 6.50, 0.0, -WALL_T, 11.40, 13.10, n_gable_wins[:2], mats)
    add_gable_wall(bm_ext, bm_trim, bm_roof, bm_win, bm_int, uv_to_world,
                   -6.50, 6.50, 0.0, -WALL_T, 13.10, Z_N_PEAK, mats,
                   coping=False, finial=True, crow_stepped=False, two_step_kneelers=True,
                   gable_windows=[n_gable_wins[2]], roof_back_n=V_RIDGE)
    # Seal triangular rear slate hip closure behind Central North Gable peak above South ridge (Z=16.96..18.13 -> ZERO dark hole in probe_ext_01!)
    f_ng = (16.96 - 13.06) / (Z_N_PEAK - 0.24 - 13.06)
    hw_ng = 6.50 * (1.0 - f_ng)
    _emit_tri(bm_roof, uv_to_world, (-hw_ng, V_RIDGE - 0.015, 16.96), (hw_ng, V_RIDGE - 0.015, 16.96),
              (0.0, V_RIDGE - 0.015, Z_N_PEAK - 0.24), -1.0, mats["slate_roof"])

    # Add signature North Portal + Lion-and-Shield Relief + 2-Story Cantilevered Limestone Oriel!
    add_north_oriel_and_portal(bm_ext, bm_trim, bm_win, bm_door, bm_int, mats)

    # Flanking North Transition Cheeks (U = -8.27..-6.50 and +6.50..+8.27 at V = -0.32, per GIS v07-v08 & v11-v12)
    for sx in (-1, 1):
        ua, ub = (-8.27, -6.50) if sx < 0 else (6.50, 8.27)
        um = 0.5 * (ua + ub)
        c_ops = [
            {"a0": um - 0.45, "a1": um + 0.45, "z0": 1.48, "z1": 4.02, "cols": 1, "transom_z": 3.22, "kind": "transom"},
            {"a0": um - 0.45, "a1": um + 0.45, "z0": 5.52, "z1": 7.22, "cols": 1, "kind": "narrow"},
            {"a0": um - 0.42, "a1": um + 0.42, "z0": 8.65, "z1": 9.48, "cols": 1, "kind": "narrow"},
        ]
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, uv_to_world,
                         ua, ub, -0.32, -0.32 - WALL_T, -0.10, Z_EAVE + 0.25, c_ops, mats)
        bm_trim.add_box_frame(uv_to_world, ua + 0.04, ub - 0.04, -0.306, -0.21, Z_WT - 0.12, Z_WT + 0.02, stone)
        # Short return step V = -0.32 .. 0.00 at U = +/-6.50 (kept strictly outside interior plaster at V=-0.42!)
        bm_ext.add_box_frame(uv_to_world, sx * 6.50 - 0.16 if sx > 0 else -6.50,
                             sx * 6.50 if sx > 0 else -6.50 + 0.16,
                             -0.305, -0.015, -0.10, Z_EAVE + 0.25, mats["brick"])
        # Interior plaster corner casing sealing the North U=+/-6.50 miter across F01, F02 & F03 (zero raw brick indoors!)
        for zf_p, zc_p in [(Z_F1, Z_F1_CEIL), (Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)]:
            bm_int.add_box_frame(uv_to_world, sx * 6.32 - 0.22, sx * 6.32 + 0.22,
                                 -0.78, -0.34, zf_p + 0.012, zc_p - 0.055, mats["plaster"])
        # Triangular brick gable cheek filler sealing the small North crow-step roof transition (cleanly clear of F03 plaster!)
        bm_ext.add_box_frame(uv_to_world, sx * 6.58 if sx > 0 else -6.92,
                             sx * 6.92 if sx > 0 else -6.58,
                             -3.60, -0.34, Z_EAVE + 0.02, 13.40, mats["brick"])
        # Vertical weathered copper downspout in cheek corner (sv_01 & sv_05!)
        dc = uv_to_world(sx * 6.66, -0.20, 0.0)
        bm_roof.add_cylinder(dc, 0.055, 0.0, Z_EAVE + 0.15, 8, copper)

    # -------------------------------------------------------------------------
    # B. CENTRAL SOUTH COURTYARD ENTRANCE FACADE (U = -2.883 .. +2.883, V = -13.322)
    # -------------------------------------------------------------------------
    s_ops = [
        {"a0": -1.02, "a1": 1.02, "z0": Z_F1, "z1": 3.66, "cols": 2, "kind": "door_arch"},
        {"a0": -1.45, "a1": 1.45, "z0": 5.52, "z1": 7.32, "cols": 3, "kind": "casement"},
        {"a0": -1.45, "a1": 1.45, "z0": 8.54, "z1": 10.30, "cols": 3, "kind": "casement"},
    ]
    add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, uv_to_world,
                     -2.883, 2.883, -13.322, -13.322 + WALL_T, -0.10, 10.85, s_ops, mats)
    # South courtyard Tudor limestone portal (molded cornice entablature + interior oak casing!) + aligned open-lite double oak doors
    bm_trim.add_box_frame(uv_to_world, -1.52, -1.04, -13.60, -13.336, Z_F1, 3.66, stone)
    bm_trim.add_box_frame(uv_to_world, 1.04, 1.52, -13.60, -13.336, Z_F1, 3.66, stone)
    bm_trim.add_box_frame(uv_to_world, -1.62, 1.62, -13.64, -13.336, 3.68, 4.38, stone)
    bm_trim.add_box_frame(uv_to_world, -1.72, 1.72, -13.70, -13.336, 4.395, 4.52, stone)
    bm_trim.add_box_frame(uv_to_world, -2.84, -1.56, -13.43, -13.336, Z_WT - 0.12, Z_WT + 0.02, stone)
    bm_trim.add_box_frame(uv_to_world, 1.56, 2.84, -13.43, -13.336, Z_WT - 0.12, Z_WT + 0.02, stone)
    # Interior dark-oak doorway casing on South Lobby entry (cleanly proud of plaster at V=-12.902)
    bm_door.add_box_frame(uv_to_world, -1.14, -1.03, -12.888, -12.842, Z_F1 + 0.012, 3.66, mats["door_oak"])
    bm_door.add_box_frame(uv_to_world, 1.03, 1.14, -12.888, -12.842, Z_F1 + 0.012, 3.66, mats["door_oak"])
    bm_door.add_box_frame(uv_to_world, -1.16, 1.16, -12.888, -12.832, 3.672, 3.79, mats["door_oak"])
    # South double doors with sealed perimeter oak jambs & OPEN vision-lite cutouts (0% blocked glass!)
    bm_door.add_box_frame(uv_to_world, -1.01, -0.95, -13.19, -13.05, Z_F1 + 0.01, 3.65, mats["door_oak"])
    bm_door.add_box_frame(uv_to_world, 0.95, 1.01, -13.19, -13.05, Z_F1 + 0.01, 3.65, mats["door_oak"])
    bm_door.add_box_frame(uv_to_world, -0.94, 0.94, -13.19, -13.05, 3.61, 3.65, mats["door_oak"])
    for sx in (-1, 1):
        d0, d1 = (-0.94, -0.015) if sx < 0 else (0.015, 0.94)
        cx = 0.5 * (d0 + d1)
        bm_door.add_box_frame(uv_to_world, d0, d1, -13.16, -13.08, Z_F1 + 0.02, 2.34, mats["door_oak"])
        bm_door.add_box_frame(uv_to_world, d0, d1, -13.16, -13.08, 3.22, 3.60, mats["door_oak"])
        bm_door.add_box_frame(uv_to_world, d0, cx - 0.17, -13.16, -13.08, 2.35, 3.21, mats["door_oak"])
        bm_door.add_box_frame(uv_to_world, cx + 0.17, d1, -13.16, -13.08, 2.35, 3.21, mats["door_oak"])
        _emit_wall_quad(bm_win, uv_to_world, cx - 0.16, cx + 0.16, -13.12, 2.36, 3.20, -1.0, mats["glass"])
    # South courtyard limestone entry steps + matching black wrought-iron handrails (EXT-3!)
    bm_trim.add_box_frame(uv_to_world, -1.52, 1.52, -14.35, -13.45, 0.0, Z_F1 - 0.03, stone)
    for i in range(6):
        vy1 = -14.36 - i * 0.34
        vy0 = vy1 - 0.332
        sz1 = (5 - i) * (Z_F1 / 6.0) + 0.16
        bm_trim.add_box_frame(uv_to_world, -1.62, 1.62, vy0, vy1, 0.0, sz1, stone)
    for sx in (-1, 1):
        rx = sx * 1.40
        for py, pz0 in [(-13.65, Z_F1 + 0.012), (-14.22, Z_F1 + 0.012), (-15.05, 0.88), (-15.75, 0.50), (-16.32, 0.14)]:
            bm_door.add_box_frame(uv_to_world, rx - 0.022, rx + 0.022, py - 0.022, py + 0.022, pz0, pz0 + 0.90, mats["bronze"])
        _add_ridge_cap(bm_door, uv_to_world(rx, -13.63, Z_F1 + 0.93), uv_to_world(rx, -14.22, Z_F1 + 0.93), 0.026, 0.030, mats["bronze"])
        _add_ridge_cap(bm_door, uv_to_world(rx, -14.22, Z_F1 + 0.93), uv_to_world(rx, -16.34, 1.04), 0.026, 0.030, mats["bronze"])
    # South Courtyard Central Parapet Gable (Z = 10.85 -> Z_S_PEAK = 16.30, valley-clipped strictly OUTSIDE central South roof!)
    s_slope_c = (Z_RIDGE - (Z_EAVE + 0.02)) / (13.30 + V_RIDGE)
    add_gable_wall(bm_ext, bm_trim, bm_roof, bm_win, bm_int, uv_to_world,
                   -3.05, 3.05, -13.322, -13.322 + WALL_T, 10.85, Z_S_PEAK, mats,
                   coping=True, finial=True, crow_stepped=False,
                   gable_windows=[{"a0": -0.78, "a1": 0.78, "z0": 11.75, "z1": 13.35, "cols": 2, "kind": "casement"}],
                   valley_clip=(V_RIDGE, Z_RIDGE, s_slope_c, -1.0))

    # -------------------------------------------------------------------------
    # C. SYMMETRIC EAST (+1) & WEST (-1) WINGS — EXACT 56-VERTEX CHEVRON WALLS
    # -------------------------------------------------------------------------
    for side in (-1, 1):
        def _wtw(a, n, z, _s=side):
            return wing_to_world(_s, a, n, z)

        # --- C1. OUTER WING FACE (+t): s = -2.46 .. 12.77 at t = +6.51 ---
        # West wing (-1) has 1F polygonal bay at s = -1.83..+1.87 (open behind bay on F01!)
        # followed by 4 tall transomed dining/study windows!
        # East wing (+1) has 5 tall transomed parlor windows along s = -1.6..12.2!
        outer_main_ops = []
        # Basement windows
        for sc in [3.2, 6.0, 8.8, 11.4]:
            outer_main_ops.append({"a0": sc - 0.72, "a1": sc + 0.72, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"})
        if side == -1:
            # Open archway into 1F NW polygonal bay (s = -1.45 .. +1.45)
            outer_main_ops.append({"a0": -1.45, "a1": 1.45, "z0": Z_F1, "z1": 4.25, "cols": 2, "kind": "open_arch"})
            f1_centers = [3.3, 5.8, 8.3, 10.8]
        else:
            f1_centers = [0.4, 3.3, 5.8, 8.3, 10.8]
        for sc in f1_centers:
            outer_main_ops.append({"a0": sc - 0.82, "a1": sc + 0.82, "z0": 1.48, "z1": 4.08, "cols": 2, "transom_z": 3.22, "kind": "transom"})
        # F02 paired casements along entire outer main wing
        for sc in [0.1, 3.3, 5.8, 8.3, 10.8]:
            outer_main_ops.append({"a0": sc - 0.78, "a1": sc + 0.78, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"})
        # F03 wall-gable openings breaking through eave (sv_02, sv_04, sv_09!):
        #  - Bay 1 (over s=0.1): paired casement in wall-gable
        #  - Bay 2 (over s=5.8): WIDE 4-LIGHT MULLIONED RIBBON WINDOW in broad cross-gable!
        #  - Bay 3 (over s=10.8): paired casement in wall-gable
        outer_main_ops.append({"a0": -0.70, "a1": 0.90, "z0": 8.48, "z1": 10.12, "cols": 2, "kind": "casement"})
        outer_main_ops.append({"a0": 3.95,  "a1": 7.65, "z0": 8.48, "z1": 10.12, "cols": 4, "kind": "ribbon4"})
        outer_main_ops.append({"a0": 10.00, "a1": 11.60, "z0": 8.48, "z1": 10.12, "cols": 2, "kind": "casement"})

        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _wtw,
                         -2.46, 12.77, HALF_W_MAIN, HALF_W_MAIN - WALL_T, -0.10, Z_EAVE, outer_main_ops, mats)
        # Water table belt course (trimmed strictly inside wall corners -> ZERO SAT!)
        if side == -1:
            bm_trim.add_box_frame(_wtw, 1.94, 12.74, HALF_W_MAIN + 0.012, HALF_W_MAIN + 0.11, Z_WT - 0.12, Z_WT + 0.02, stone)
            add_polygonal_1f_bay(bm_ext, bm_trim, bm_win, bm_roof, bm_int, _wtw,
                                 0.02, HALF_W_MAIN, 0.98, 1.85, 1.02, -0.10, 4.52, mats)
        else:
            bm_trim.add_box_frame(_wtw, -2.42, 12.74, HALF_W_MAIN + 0.012, HALF_W_MAIN + 0.11, Z_WT - 0.12, Z_WT + 0.02, stone)

        # 3 Iconic F03 Wall-Gables rising FLUSH in continuous brickwork above F03 windows (valley-clipped strictly OUTSIDE 4F!)
        # Central broad wall-gable includes square Indiana limestone gable peak vent (sv_02, sv_04, sv_05!)
        add_gable_wall(bm_ext, bm_trim, bm_roof, bm_win, bm_int, _wtw,
                       -1.55, 1.75, HALF_W_MAIN, HALF_W_MAIN - WALL_T, Z_EAVE, 13.85, mats,
                       coping=True, finial=False, valley_clip=(0.0, Z_RIDGE, SLOPE_MAIN, 1.0))
        add_gable_wall(bm_ext, bm_trim, bm_roof, bm_win, bm_int, _wtw,
                       3.35, 8.25, HALF_W_MAIN, HALF_W_MAIN - WALL_T, Z_EAVE, 14.95, mats,
                       coping=True, finial=True, square_vent=True, valley_clip=(0.0, Z_RIDGE, SLOPE_MAIN, 1.0))
        add_gable_wall(bm_ext, bm_trim, bm_roof, bm_win, bm_int, _wtw,
                       9.45, 12.15, HALF_W_MAIN, HALF_W_MAIN - WALL_T, Z_EAVE, 13.45, mats,
                       coping=True, finial=False, valley_clip=(0.0, Z_RIDGE, SLOPE_MAIN, 1.0))

        # Vertical copper downspouts along outer main face (sv_09!)
        for ds in [2.15, 8.95]:
            dc = wing_to_world(side, ds, HALF_W_MAIN + 0.09, 0.0)
            bm_roof.add_cylinder(dc, 0.055, 0.0, Z_EAVE, 8, copper)

        # --- C2. MID-OUTER CRENELLATED BAY ZONE: s = 12.77 .. 18.86 ---
        t_mid = 6.82 if side == -1 else 7.05
        # Return step from HALF_W_MAIN to t_mid at s=12.77 (cleanly outside inner plaster face!)
        bm_ext.add_box_frame(_wtw, 12.78, 13.05, HALF_W_MAIN + 0.015, t_mid - 0.015, -0.10, Z_EAVE + 0.30, mats["brick"])
        mid_ops = [
            {"a0": 13.35, "a1": 14.75, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"},
            {"a0": 15.80, "a1": 17.60, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"},
            # F01 windows (on East wing +1, s=14.4..17.7 opens into the NE 1F polygonal bay!)
            {"a0": 13.30, "a1": 14.80, "z0": 1.48, "z1": 4.08, "cols": 2, "transom_z": 3.22, "kind": "transom"},
            {"a0": 15.65, "a1": 17.85, "z0": 1.48, "z1": 4.08, "cols": 2, "transom_z": 3.22,
             "kind": "open_arch" if side == 1 else "transom"},
            # F02 & F03 windows (left of crenellated bay + open behind crenellated bay)
            {"a0": 13.35, "a1": 14.75, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"},
            {"a0": 15.70, "a1": 17.90, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "open_arch"},
            {"a0": 13.35, "a1": 14.75, "z0": 8.48, "z1": 10.18, "cols": 2, "kind": "casement"},
            {"a0": 15.70, "a1": 17.90, "z0": 8.48, "z1": 10.18, "cols": 2, "kind": "open_arch"},
        ]
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _wtw,
                         12.77, 18.86, t_mid, t_mid - WALL_T, -0.10, Z_EAVE + 0.50, mid_ops, mats)
        if side == 1:
            # East Wing NE 1F Polygonal Bay Window (GIS v16-v20: s=13.86..18.29, t=8.06!)
            add_polygonal_1f_bay(bm_ext, bm_trim, bm_win, bm_roof, bm_int, _wtw,
                                 16.07, t_mid, 1.35, 2.21, 1.02, -0.10, 4.52, mats)
        else:
            bm_trim.add_box_frame(_wtw, 12.80, 18.82, t_mid + 0.012, t_mid + 0.11, Z_WT - 0.12, Z_WT + 0.02, stone)

        # Small crenellated dormer cap above s=12.95..15.10 (sv_04, sv_09!)
        bm_trim.add_box_frame(_wtw, 12.90, 15.12, t_mid - 0.28, t_mid + 0.08, Z_EAVE + 0.52, Z_EAVE + 0.86, stone)
        # Signature 2-Story Crenellated Oriel Bay at s = 15.35 .. 18.35!
        add_crenellated_2story_wing_bay(bm_ext, bm_trim, bm_win, bm_int, side, 15.35, 18.35, t_mid, mats)
        # Tall Wing Outer Brick Chimney rising directly behind the crenellated bay (LiDAR: 17.42m W / 17.94m E!)
        z_chim = 17.42 if side == -1 else 17.94
        add_brick_chimney(bm_ext, bm_trim, _wtw, 15.95, 17.75, 4.65, 5.95, 10.60, z_chim, mats)

        # --- C3. PROJECTING 8.08m OUTER CROSS-GABLE: s = 18.86 .. 26.94 at t = +7.37 ---
        t_xg = 7.37
        bm_ext.add_box_frame(_wtw, 18.88, 19.16, t_mid + 0.015, t_xg - 0.015, -0.10, Z_EAVE + 0.35, mats["brick"])
        bm_ext.add_box_frame(_wtw, 26.64, 26.92, HALF_W_MAIN + 0.015, t_xg - 0.015, -0.10, Z_EAVE + 0.35, mats["brick"])
        # Interior plaster casing hiding the outer cross-gable brick step inside 2F/3F Community Bath (flush to alcove ceiling -> ZERO brick, ZERO SAT!)
        for zf_p, zc_p in [(Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)]:
            bm_int.add_box_frame(_wtw, 18.92, 19.22, 5.88, 6.91, zf_p + 0.012, zc_p - 0.055, mats["plaster"])
        xg_ops = []
        for sc in [20.9, 24.9]:
            xg_ops.append({"a0": sc - 0.72, "a1": sc + 0.72, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"})
            xg_ops.append({"a0": sc - 0.80, "a1": sc + 0.80, "z0": 1.65, "z1": 3.55, "cols": 2, "kind": "casement"})
            xg_ops.append({"a0": sc - 0.80, "a1": sc + 0.80, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"})
            xg_ops.append({"a0": sc - 0.80, "a1": sc + 0.80, "z0": 8.48, "z1": 10.22, "cols": 2, "kind": "casement"})
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _wtw,
                         18.86, 26.94, t_xg, t_xg - WALL_T, -0.10, 10.75, xg_ops, mats)
        bm_trim.add_box_frame(_wtw, 18.90, 26.90, t_xg + 0.012, t_xg + 0.11, Z_WT - 0.12, Z_WT + 0.02, stone)
        # Grand full-height cross-gable rising from 10.75 to 16.25 — VALLEY-CLIPPED strictly OUTSIDE 4F attic interior!
        add_gable_wall(bm_ext, bm_trim, bm_roof, bm_win, bm_int, _wtw,
                       18.86, 26.94, t_xg, t_xg - WALL_T, 10.75, 16.25, mats,
                       coping=True, finial=True,
                       gable_windows=[{"a0": 22.45, "a1": 23.35, "z0": 11.75, "z1": 13.45, "cols": 1, "kind": "narrow"}],
                       valley_clip=(0.0, Z_RIDGE, SLOPE_MAIN, 1.0))

        # --- C4. OUTER RECESSED LINK (s=26.94..29.98, t=6.50) & END BAY (s=29.98..34.25, t=5.64) ---
        link_ops = [
            {"a0": 27.75, "a1": 29.15, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"},
            {"a0": 27.75, "a1": 29.15, "z0": 1.65, "z1": 3.55, "cols": 2, "kind": "casement"},
            {"a0": 27.75, "a1": 29.15, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"},
            {"a0": 27.75, "a1": 29.15, "z0": 8.48, "z1": 10.10, "cols": 2, "kind": "casement"},
        ]
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _wtw,
                         26.94, 29.98, 6.50, 6.50 - WALL_T, -0.10, Z_EAVE, link_ops, mats)
        bm_trim.add_box_frame(_wtw, 26.98, 29.94, 6.512, 6.61, Z_WT - 0.12, Z_WT + 0.02, stone)
        # Return step 6.50 -> 5.64 at s=29.98 (strictly outside inner wall face!)
        bm_ext.add_box_frame(_wtw, 29.70, 29.96, HALF_W_END + 0.015, 6.48, -0.10, Z_EAVE, mats["brick"])
        end_o_ops = [
            {"a0": 31.30, "a1": 32.85, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"},
            {"a0": 31.30, "a1": 32.85, "z0": 1.65, "z1": 3.55, "cols": 2, "kind": "casement"},
            {"a0": 31.30, "a1": 32.85, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"},
            {"a0": 31.30, "a1": 32.85, "z0": 8.48, "z1": 10.12, "cols": 2, "kind": "casement"},
        ]
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _wtw,
                         29.98, 34.25, HALF_W_END, HALF_W_END - WALL_T, -0.10, Z_EAVE + 0.85, end_o_ops, mats)
        bm_trim.add_box_frame(_wtw, 30.02, 34.22, HALF_W_END + 0.012, HALF_W_END + 0.11, Z_WT - 0.12, Z_WT + 0.02, stone)

        # --- C5. COURTYARD WING FACE (-t): s = 2.93 .. 34.25 (verified in esri_z20!) ---
        # Inner courtyard wall (s = 2.93 .. 18.86 at t = -6.50)
        ct_ops = []
        for sc in [5.4, 8.6, 11.8, 15.0, 17.5]:
            ct_ops.append({"a0": sc - 0.72, "a1": sc + 0.72, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"})
            ct_ops.append({"a0": sc - 0.78, "a1": sc + 0.78, "z0": 1.65, "z1": 3.65, "cols": 2, "kind": "casement"})
            ct_ops.append({"a0": sc - 0.78, "a1": sc + 0.78, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"})
            ct_ops.append({"a0": sc - 0.78, "a1": sc + 0.78, "z0": 8.44, "z1": 9.80, "cols": 2, "kind": "casement"})
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _wtw,
                         2.93, 18.86, -6.50, -6.50 + WALL_T, -0.10, Z_EAVE, ct_ops, mats)
        bm_trim.add_box_frame(_wtw, 2.98, 18.82, -6.61, -6.512, Z_WT - 0.12, Z_WT + 0.02, stone)

        # 2 Pitched Charcoal-Slate F04 Courtyard Roof Dormers per wing (pushed proud to t=-5.85 -> 0% blocked!)
        for sc_d in [7.8, 13.8]:
            add_roof_dormer(bm_ext, bm_trim, bm_win, bm_roof, bm_int, side, sc_d, -5.85, Z_F4, mats)

        # Projecting 8.08m Courtyard Cross-Gable (s = 18.86 .. 26.94 at t = -6.82)
        t_cxg = -6.82
        bm_ext.add_box_frame(_wtw, 18.88, 19.16, t_cxg + 0.015, -6.52, -0.10, Z_EAVE + 0.35, mats["brick"])
        # Interior plaster casing hiding courtyard cross-gable brick return inside BOTH West & East Stairwells (B..F03)!
        for zf_p, zc_p in [(Z_F1, Z_F1_CEIL), (Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)]:
            bm_int.add_box_frame(_wtw, 26.32, 26.60, -6.78, -5.95, zf_p + 0.012, zc_p - 0.012, mats["plaster"])
        bm_ext.add_box_frame(_wtw, 26.64, 26.92, t_cxg + 0.015, -6.52, -0.10, Z_EAVE + 0.35, mats["brick"])
        cxg_ops = []
        for sc in [20.9, 24.9]:
            cxg_ops.append({"a0": sc - 0.72, "a1": sc + 0.72, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"})
            cxg_ops.append({"a0": sc - 0.80, "a1": sc + 0.80, "z0": 1.65, "z1": 3.55, "cols": 2, "kind": "casement"})
            cxg_ops.append({"a0": sc - 0.80, "a1": sc + 0.80, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"})
            cxg_ops.append({"a0": sc - 0.80, "a1": sc + 0.80, "z0": 8.48, "z1": 10.22, "cols": 2, "kind": "casement"})
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _wtw,
                         18.86, 26.94, t_cxg, t_cxg + WALL_T, -0.10, 10.75, cxg_ops, mats)
        bm_trim.add_box_frame(_wtw, 18.90, 26.90, t_cxg - 0.11, t_cxg - 0.012, Z_WT - 0.12, Z_WT + 0.02, stone)
        add_gable_wall(bm_ext, bm_trim, bm_roof, bm_win, bm_int, _wtw,
                       18.86, 26.94, t_cxg, t_cxg + WALL_T, 10.75, 16.05, mats,
                       coping=True, finial=True,
                       gable_windows=[{"a0": 22.15, "a1": 23.65, "z0": 11.70, "z1": 13.30, "cols": 2, "kind": "casement"}],
                       valley_clip=(0.0, Z_RIDGE, SLOPE_MAIN, -1.0))

        # Courtyard Outer Recessed Link (s=26.94..29.98, t=-6.50) w/ Secondary Courtyard Entry Doorway!
        clink_ops = [
            {"a0": 27.85, "a1": 29.05, "z0": Z_F1, "z1": 3.45, "cols": 1, "kind": "door_rect"},
            {"a0": 27.75, "a1": 29.15, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"},
            {"a0": 27.75, "a1": 29.15, "z0": 8.48, "z1": 10.05, "cols": 2, "kind": "casement"},
        ]
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _wtw,
                         26.94, 29.98, -6.50, -6.50 + WALL_T, -0.10, Z_EAVE, clink_ops, mats)
        # Secondary oak courtyard exit door + limestone steps (starts at Z=0.00 above concrete walkway at -0.015!)
        bm_door.add_box_frame(_wtw, 27.90, 29.00, -6.28, -6.20, Z_F1 + 0.02, 3.40, mats["oak_dark"])
        bm_trim.add_box_frame(_wtw, 27.55, 29.35, -7.85, -6.52, 0.0, Z_F1 - 0.04, stone)
        # Courtyard End Bay (s=29.98..34.25, t=-5.64) — return step strictly outside inner plaster!
        bm_ext.add_box_frame(_wtw, 29.70, 29.96, -6.48, -HALF_W_END - 0.015, -0.10, Z_EAVE, mats["brick"])
        cend_ops = [
            {"a0": 31.30, "a1": 32.85, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"},
            {"a0": 31.30, "a1": 32.85, "z0": 1.65, "z1": 3.55, "cols": 2, "kind": "casement"},
            {"a0": 31.30, "a1": 32.85, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"},
            {"a0": 31.30, "a1": 32.85, "z0": 8.48, "z1": 10.12, "cols": 2, "kind": "casement"},
        ]
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _wtw,
                         29.98, 34.25, -HALF_W_END, -HALF_W_END + WALL_T, -0.10, Z_EAVE + 0.85, cend_ops, mats)
        bm_trim.add_box_frame(_wtw, 30.02, 34.22, -HALF_W_END - 0.11, -HALF_W_END - 0.012, Z_WT - 0.12, Z_WT + 0.02, stone)

        # --- C6. FULL-WIDTH WING END PARAPET GABLE WALL (s = 34.25, t = -5.64 .. +5.64) ---
        def _endtw(a, n, z, _s=side):
            return wing_to_world(_s, n, a, z)  # a = t (-5.64..+5.64), n = s (34.25 outward!)

        end_ops = []
        for tc in [-2.65, 2.65]:
            end_ops.append({"a0": tc - 0.72, "a1": tc + 0.72, "z0": 0.22, "z1": 0.88, "cols": 2, "kind": "basement"})
            end_ops.append({"a0": tc - 0.90, "a1": tc + 0.90, "z0": 1.65, "z1": 3.65, "cols": 2, "kind": "casement"})
            end_ops.append({"a0": tc - 0.90, "a1": tc + 0.90, "z0": 5.52, "z1": 7.28, "cols": 2, "kind": "casement"})
            end_ops.append({"a0": tc - 0.90, "a1": tc + 0.90, "z0": 8.48, "z1": 10.22, "cols": 2, "kind": "casement"})
        add_punched_wall(bm_ext, bm_trim, bm_win, bm_int, _endtw,
                         -HALF_W_END, HALF_W_END, 34.25, 34.25 - WALL_T, -0.10, Z_EAVE + 0.90, end_ops, mats)
        bm_trim.add_box_frame(_endtw, -HALF_W_END + 0.04, HALF_W_END - 0.04, 34.262, 34.36, Z_WT - 0.12, Z_WT + 0.02, stone)
        # Wing End Limestone-Coped Parapet Gable (Z = 11.12 -> Z_RIDGE + 0.30 = 17.30)
        add_gable_wall(bm_ext, bm_trim, bm_roof, bm_win, bm_int, _endtw,
                       -HALF_W_END, HALF_W_END, 34.25, 34.25 - WALL_T, Z_EAVE + 0.90, Z_RIDGE + 0.30, mats,
                       coping=True, finial=True,
                       gable_windows=[{"a0": -1.10, "a1": 1.10, "z0": 11.85, "z1": 13.55, "cols": 2, "kind": "casement"}],
                       roof_back_n=None)

    # -------------------------------------------------------------------------
    # D. CONTINUOUS STEEP VARIEGATED CHARCOAL SLATE CHEVRON ROOF (46.2 deg!)
    # -------------------------------------------------------------------------
    eave_oh = 0.32
    z_eave_tip = Z_EAVE - eave_oh * SLOPE_MAIN
    # Central North flanking roof cheeks ONLY outside the crow-stepped central gable (U=-8.24..-6.52 and +6.52..+8.24!)
    for sx in (-1, 1):
        ua, ub = (-8.24, -6.54) if sx < 0 else (6.54, 8.24)
        ru_a, ru_b = (-U_C + 0.015, -2.50) if sx < 0 else (2.50, U_C - 0.015)
        _emit_thick_roof_slab(bm_roof,
                              uv_to_world(ua, -0.32 + eave_oh, z_eave_tip),
                              uv_to_world(ub, -0.32 + eave_oh, z_eave_tip),
                              uv_to_world(ru_b, V_RIDGE + 0.018, Z_RIDGE),
                              uv_to_world(ru_a, V_RIDGE + 0.018, Z_RIDGE),
                              0.16, mats["slate_roof"], mats["plaster"], skip_rim=True)
    # Central South continuous slate roof slope sealing the entire South chevron valley behind South gable (wider miter tuck -> ZERO V-slit!)
    _emit_thick_roof_slab(bm_roof,
                          uv_to_world(3.75, -13.30, Z_EAVE + 0.02),
                          uv_to_world(-3.75, -13.30, Z_EAVE + 0.02),
                          uv_to_world(-U_C - 0.25, V_RIDGE - 0.018, Z_RIDGE),
                          uv_to_world(U_C + 0.25, V_RIDGE - 0.018, Z_RIDGE),
                          0.16, mats["slate_roof"], mats["plaster"], skip_rim=True)
    # Central E-W copper ridge cap (offset cleanly above ridge!)
    _add_ridge_cap(bm_roof, uv_to_world(-U_C + 0.04, V_RIDGE, Z_RIDGE + 0.035),
                   uv_to_world(U_C - 0.04, V_RIDGE, Z_RIDGE + 0.035), 0.12, 0.09, copper)

    # 2. East (+1) & West (-1) Wing Continuous Slate Roof Slopes — SEGMENTED cleanly around 3F wall-gables, crenellated bays & cross-gables!
    # Upper slope runs uninterrupted above Z=11.58 (t=0.018..5.20 -> NEVER cuts across ANY 3F window!)
    # Lower eave aprons & copper gutters appear ONLY in true eave bays BETWEEN wall-gables/bays (EXT-1 & EXT-2!)
    t_split = 5.20
    z_split = roof_z_at_t(t_split)  # 11.584m (cleanly above all 3F windows & crenellated bays!)
    for side in (-1, 1):
        # Upper continuous outer slope (t = 0.018 .. 5.20, s = -2.44 .. 29.96)
        _emit_thick_roof_slab(bm_roof,
                              wing_to_world(side, -2.44, t_split, z_split),
                              wing_to_world(side, 29.96, t_split, z_split),
                              wing_to_world(side, 29.96, 0.018, Z_RIDGE),
                              wing_to_world(side, 0.02, 0.018, Z_RIDGE),
                              0.16, mats["slate_roof"], mats["plaster"], skip_rim=True)
        # Lower outer eave apron strips & copper gutters ONLY between wall-gables & crenellated bay/cross-gable!
        outer_eave_spans = [(-2.44, -1.56), (1.76, 3.34), (8.26, 9.44), (12.16, 12.76), (26.95, 29.96)]
        for sa, sb in outer_eave_spans:
            p_e0 = wing_to_world(side, sa, HALF_W_MAIN + eave_oh, z_eave_tip)
            p_e1 = wing_to_world(side, sb, HALF_W_MAIN + eave_oh, z_eave_tip)
            _emit_thick_roof_slab(bm_roof,
                                  p_e0, p_e1,
                                  wing_to_world(side, sb, t_split + 0.015, roof_z_at_t(t_split + 0.015)),
                                  wing_to_world(side, sa, t_split + 0.015, roof_z_at_t(t_split + 0.015)),
                                  0.16, mats["slate_roof"], mats["plaster"], skip_rim=True)
            _add_ridge_cap(bm_roof, p_e0 + Vector((0, 0, -0.06)), p_e1 + Vector((0, 0, -0.06)), 0.09, 0.10, copper)
        # Watertight upper slate valley backing behind the 3 F03 wall-gables (stops at Z=10.56, 44cm ABOVE all 3F windows -> ZERO dark valley slits!)
        for sa_wg, sb_wg in [(-1.54, 1.74), (3.36, 8.24), (9.46, 12.14)]:
            _emit_thick_roof_slab(bm_roof,
                                  wing_to_world(side, sa_wg, 6.16, 10.56),
                                  wing_to_world(side, sb_wg, 6.16, 10.56),
                                  wing_to_world(side, sb_wg, t_split + 0.015, roof_z_at_t(t_split + 0.015)),
                                  wing_to_world(side, sa_wg, t_split + 0.015, roof_z_at_t(t_split + 0.015)),
                                  0.14, mats["slate_roof"], mats["plaster"], skip_rim=True)
        # Watertight upper slate roof apron behind crenellated bay & outer 8.08m cross-gable (stops at Z=10.76 ABOVE all 3F windows!)
        t_mid_r = 6.82 if side == -1 else 7.05
        _emit_thick_roof_slab(bm_roof,
                              wing_to_world(side, 12.78, t_mid_r - 0.05, 10.76),
                              wing_to_world(side, 18.84, t_mid_r - 0.05, 10.76),
                              wing_to_world(side, 18.84, t_split + 0.015, roof_z_at_t(t_split + 0.015)),
                              wing_to_world(side, 12.78, t_split + 0.015, roof_z_at_t(t_split + 0.015)),
                              0.14, mats["slate_roof"], mats["plaster"], skip_rim=True)
        _emit_thick_roof_slab(bm_roof,
                              wing_to_world(side, 18.88, 7.30, 10.76),
                              wing_to_world(side, 26.92, 7.30, 10.76),
                              wing_to_world(side, 26.92, t_split + 0.015, roof_z_at_t(t_split + 0.015)),
                              wing_to_world(side, 18.88, t_split + 0.015, roof_z_at_t(t_split + 0.015)),
                              0.14, mats["slate_roof"], mats["plaster"], skip_rim=True)
        # End-bay outer slope (s = 30.00 .. 33.80, stopping cleanly behind end parapet brick wall!)
        z_end_tip = roof_z_at_t(HALF_W_END + eave_oh)
        _emit_thick_roof_slab(bm_roof,
                              wing_to_world(side, 30.00, HALF_W_END + eave_oh, z_end_tip),
                              wing_to_world(side, 33.80, HALF_W_END + eave_oh, z_end_tip),
                              wing_to_world(side, 33.80, 0.018, Z_RIDGE),
                              wing_to_world(side, 30.00, 0.018, Z_RIDGE),
                              0.16, mats["slate_roof"], mats["plaster"], skip_rim=True)

        # Upper continuous courtyard (-t) slope (t = -5.20 .. -0.018, s = 0.02 .. 29.96)
        _emit_thick_roof_slab(bm_roof,
                              wing_to_world(side, 29.96, -t_split, z_split),
                              wing_to_world(side, 2.95, -t_split, z_split),
                              wing_to_world(side, 0.02, -0.018, Z_RIDGE),
                              wing_to_world(side, 29.96, -0.018, Z_RIDGE),
                              0.16, mats["slate_roof"], mats["plaster"], skip_rim=True)
        # Lower courtyard eave aprons & gutters ONLY outside the projecting courtyard cross-gable (18.86..26.94)!
        for sa, sb in [(2.95, 18.85), (26.95, 29.96)]:
            p_c0 = wing_to_world(side, sa, -HALF_W_MAIN - eave_oh, z_eave_tip)
            p_c1 = wing_to_world(side, sb, -HALF_W_MAIN - eave_oh, z_eave_tip)
            _emit_thick_roof_slab(bm_roof,
                                  p_c1, p_c0,
                                  wing_to_world(side, sa, -t_split - 0.015, roof_z_at_t(t_split + 0.015)),
                                  wing_to_world(side, sb, -t_split - 0.015, roof_z_at_t(t_split + 0.015)),
                                  0.16, mats["slate_roof"], mats["plaster"], skip_rim=True)
            _add_ridge_cap(bm_roof, p_c0 + Vector((0, 0, -0.06)), p_c1 + Vector((0, 0, -0.06)), 0.09, 0.10, copper)
        # Watertight upper slate roof apron behind courtyard 8.08m cross-gable (stops at Z=10.76 ABOVE all 3F windows!)
        _emit_thick_roof_slab(bm_roof,
                              wing_to_world(side, 26.92, -6.78, 10.76),
                              wing_to_world(side, 18.88, -6.78, 10.76),
                              wing_to_world(side, 18.88, -t_split - 0.015, roof_z_at_t(t_split + 0.015)),
                              wing_to_world(side, 26.92, -t_split - 0.015, roof_z_at_t(t_split + 0.015)),
                              0.14, mats["slate_roof"], mats["plaster"], skip_rim=True)
        # Courtyard end-bay slope (s = 30.00 .. 33.80)
        _emit_thick_roof_slab(bm_roof,
                              wing_to_world(side, 33.80, -HALF_W_END - eave_oh, z_end_tip),
                              wing_to_world(side, 30.00, -HALF_W_END - eave_oh, z_end_tip),
                              wing_to_world(side, 30.00, -0.018, Z_RIDGE),
                              wing_to_world(side, 33.80, -0.018, Z_RIDGE),
                              0.16, mats["slate_roof"], mats["plaster"], skip_rim=True)

        # Continuous copper wing ridge cap (stops cleanly behind end gable wall at s=33.80!)
        _add_ridge_cap(bm_roof, wing_to_world(side, 0.04, 0.0, Z_RIDGE + 0.035),
                       wing_to_world(side, 33.80, 0.0, Z_RIDGE + 0.035), 0.12, 0.09, copper)

    # 3. Third Chimney (North-East of Central Gable at U=+4.65..6.25, V=-3.55..-2.25, LiDAR: 17.40m!)
    # Brick stack starts strictly ABOVE 4F roof slope (14.40m) so ZERO raw brick ever appears in 4F Attic!
    add_brick_chimney(bm_ext, bm_trim, uv_to_world, 4.65, 6.25, -3.55, -2.25, 14.40, 17.40, mats)

    # 4. Iconic Oxidized Verdigris-Green Copper Roof Cupola on SW Wing Ridge (esri_z20!)
    add_verdigris_cupola(bm_roof, bm_trim, mats)


# =============================================================================
# FURNITURE & INTERIOR ARCHITECTURE HELPERS (ZERO-SAT SEPARATED GEOMETRY)
# =============================================================================
def add_bookcase(bm, to_w, a0, a1, n0, n1, z0, z1, mats):
    """Quarter-sawn oak built-in Tudor bookcase with recessed shelves & colorful book rows."""
    oak = mats["oak_dark"]
    d = n1 - n0
    sgn = 1.0 if d > 0 else -1.0
    na, nb = (n0, n1) if sgn > 0 else (n1, n0)
    # Back panel & side uprights
    bm.add_box_frame(to_w, a0, a0 + 0.06, na, nb, z0, z1, oak)
    bm.add_box_frame(to_w, a1 - 0.06, a1, na, nb, z0, z1, oak)
    bm.add_box_frame(to_w, a0 + 0.07, a1 - 0.07, na if sgn > 0 else nb - 0.04, na + 0.04 if sgn > 0 else nb, z0, z1, oak)
    # Shelves strictly between uprights (ZERO SAT!)
    n_sh = 5
    for si in range(n_sh + 1):
        sz = z0 + si * ((z1 - z0 - 0.05) / n_sh)
        bm.add_box_frame(to_w, a0 + 0.07, a1 - 0.07, na + 0.05 if sgn > 0 else na, nb if sgn > 0 else nb - 0.05, sz, sz + 0.04, oak)
        if si < n_sh:
            # Varied-width realistic hardcover book spines resting cleanly 8mm above shelf
            book_mats = [mats["oxblood"], mats["duvet_navy"], mats["green_fabric"], mats["oak_warm"], mats["duvet_burgundy"]]
            n_bk = max(6, int((a1 - a0) / 0.15))
            bw = (a1 - a0 - 0.20) / n_bk
            for bi in range(n_bk):
                ba0 = a0 + 0.10 + bi * bw + 0.010
                ba1 = ba0 + bw - 0.022
                bh = 0.20 + 0.045 * ((bi * 3 + si * 2) % 4)
                bm.add_box_frame(to_w, ba0, ba1, na + 0.08 if sgn > 0 else na + 0.04, nb - 0.04 if sgn > 0 else nb - 0.08,
                                 sz + 0.048, min(sz + 0.048 + bh, sz + ((z1 - z0 - 0.05) / n_sh) - 0.02),
                                 book_mats[(bi + si * 2) % len(book_mats)])


def add_framed_art(bm, to_w, ac, n_wall, sgn, z0, z1, half_w, art_mat, mats):
    """Framed wall painting/print guaranteed left-to-right when viewed from +sgn normal (ZERO SAT!)."""
    f0, f1 = (n_wall + sgn * 0.015, n_wall + sgn * 0.068) if sgn > 0 else (n_wall + sgn * 0.068, n_wall + sgn * 0.015)
    bm.add_box_frame(to_w, ac - half_w - 0.06, ac + half_w + 0.06, f0, f1, z0 - 0.06, z1 + 0.06, mats["oak_dark"])
    fn = n_wall + sgn * 0.082
    p0, p1 = to_w(ac - half_w, fn, z0), to_w(ac + half_w, fn, z0)
    p2, p3 = to_w(ac + half_w, fn, z1), to_w(ac - half_w, fn, z1)
    view_dir = to_w(ac, fn + sgn * 0.2, 0.5 * (z0 + z1)) - to_w(ac, fn, 0.5 * (z0 + z1))
    right_vec = Vector((0, 0, 1)).cross(view_dir)
    if (p1 - p0).dot(right_vec) >= 0:
        bm.add_uv_panel(p0, p1, p2, p3, art_mat)
    else:
        bm.add_uv_panel(p1, p0, p3, p2, art_mat)


def add_fireplace(bm_trim, bm_furn, to_w, ac, n_wall, sgn, z_fl, mats, with_art=True, art_key="art_lobby"):
    """Carved Indiana limestone Tudor fireplace mantel with dark firebox, iron grate, charred logs, glowing embers & distinct artwork."""
    stone = mats["limestone"]
    bronze = mats["bronze"]
    na = n_wall + sgn * 0.014
    nb = n_wall + sgn * 0.56
    n0, n1 = (na, nb) if sgn > 0 else (nb, na)

    h0, h1 = (na, n_wall + sgn * 0.96) if sgn > 0 else (n_wall + sgn * 0.96, na)
    bm_trim.add_box_frame(to_w, ac - 1.38, ac + 1.38, h0, h1, z_fl + 0.010, z_fl + 0.09, stone)
    bm_trim.add_box_frame(to_w, ac - 1.24, ac - 0.62, n0, n1, z_fl + 0.098, z_fl + 1.34, stone)
    bm_trim.add_box_frame(to_w, ac + 0.62, ac + 1.24, n0, n1, z_fl + 0.098, z_fl + 1.34, stone)
    bm_trim.add_box_frame(to_w, ac - 1.24, ac + 1.24, n0, n1, z_fl + 1.35, z_fl + 1.72, stone)
    s0, s1 = (na, n_wall + sgn * 0.68) if sgn > 0 else (n_wall + sgn * 0.68, na)
    bm_trim.add_box_frame(to_w, ac - 1.38, ac + 1.38, s0, s1, z_fl + 1.73, z_fl + 1.88, stone)
    fb0, fb1 = (na, n_wall + sgn * 0.14) if sgn > 0 else (n_wall + sgn * 0.14, na)
    bm_furn.add_box_frame(to_w, ac - 0.60, ac + 0.60, fb0, fb1, z_fl + 0.10, z_fl + 1.32, bronze)
    g0, g1 = (n_wall + sgn * 0.18, n_wall + sgn * 0.44) if sgn > 0 else (n_wall + sgn * 0.44, n_wall + sgn * 0.18)
    bm_furn.add_box_frame(to_w, ac - 0.44, ac + 0.44, g0, g1, z_fl + 0.16, z_fl + 0.22, bronze)
    gn = n_wall + sgn * 0.30
    for ei, da in enumerate([-0.24, -0.08, 0.08, 0.24]):
        bm_furn.add_dome(to_w(ac + da, gn, z_fl + 0.23), 0.09, 0.08, z_fl + 0.23, 0.07 + 0.02 * (ei % 2), 8, 4, mats["hearth_glow"])
    # Cylindrical charred firewood logs resting on wrought-iron grate
    bm_furn.add_cyl_axis(to_w(ac - 0.36, g0 + 0.06, z_fl + 0.295), to_w(ac + 0.36, g0 + 0.06, z_fl + 0.295), 0.052, 8, mats["door_oak"])
    bm_furn.add_cyl_axis(to_w(ac - 0.32, g1 - 0.06, z_fl + 0.295), to_w(ac + 0.32, g1 - 0.06, z_fl + 0.295), 0.048, 8, mats["door_oak"])
    bm_furn.add_cyl_axis(to_w(ac - 0.28, gn, z_fl + 0.405), to_w(ac + 0.28, gn, z_fl + 0.405), 0.046, 8, mats["door_oak"])
    if with_art:
        add_framed_art(bm_furn, to_w, ac, n_wall, sgn, z_fl + 2.08, z_fl + 3.00, 0.58, mats[art_key], mats)


def add_banker_lamp(bm, to_w, lx, nc, z_top, mats):
    """Articulated brass & 24-segment smooth-shaded curved emerald-glass Tudor banker lamp (ZERO SAT!)."""
    p = to_w(lx, nc, z_top + 0.010)
    bm.add_cylinder(p, 0.095, z_top + 0.010, z_top + 0.036, 20, mats["brass"])
    bm.add_cylinder(p, 0.055, z_top + 0.046, z_top + 0.072, 16, mats["brass"])
    bm.add_cylinder(p, 0.016, z_top + 0.082, z_top + 0.35, 12, mats["brass"])
    # Smooth 24-segment semicircular curved emerald-glass shade + frosted bulb diffuser!
    bm.add_smooth_cyl_axis(to_w(lx - 0.145, nc, z_top + 0.365), to_w(lx + 0.145, nc, z_top + 0.365),
                           0.074, 24, mats["green_fabric"], half_arc=True)
    bm.add_smooth_cyl_axis(to_w(lx - 0.105, nc, z_top + 0.335), to_w(lx + 0.105, nc, z_top + 0.335),
                           0.024, 14, mats["lamp_shade"])


def add_sofa(bm, to_w, ac, nc, w, d, facing_sgn, z_fl, mat_fab, mats):
    """Softened Tudor club sofa/armchair with smooth rolled cylindrical arms, rounded cushions & plump oval pillows."""
    oak = mats["oak_dark"]
    hw, hd = 0.5 * w, 0.5 * d
    for sx in (-1, 1):
        for sy in (-1, 1):
            fx = ac + sx * (hw - 0.09)
            fy = nc + sy * (hd - 0.09)
            bm.add_cylinder(to_w(fx, fy, z_fl + 0.022), 0.042, z_fl + 0.022, z_fl + 0.14, 12, oak)
    bm.add_beveled_box(to_w, ac - hw + 0.02, ac + hw - 0.02, nc - hd + 0.02, nc + hd - 0.02, z_fl + 0.148, z_fl + 0.27, 0.022, oak)
    # Softened arm bases crowned with smooth 18-seg rolled cylindrical bolsters!
    for sx in (-1, 1):
        ax0 = (ac - hw + 0.01) if sx < 0 else (ac + hw - 0.20)
        ax1 = (ac - hw + 0.20) if sx < 0 else (ac + hw - 0.01)
        axc = 0.5 * (ax0 + ax1)
        bm.add_beveled_box(to_w, ax0, ax1, nc - hd + 0.01, nc + hd - 0.01, z_fl + 0.285, z_fl + 0.54, 0.032, mat_fab)
        bm.add_smooth_cyl_axis(to_w(axc, nc - hd + 0.02, z_fl + 0.60), to_w(axc, nc + hd - 0.02, z_fl + 0.60), 0.105, 18, mat_fab)
    if facing_sgn > 0:
        b0, b1 = nc - hd, nc - hd + 0.22
        s0, s1 = nc - hd + 0.24, nc + hd
    else:
        b0, b1 = nc + hd - 0.22, nc + hd
        s0, s1 = nc - hd, nc + hd - 0.24
    bm.add_beveled_box(to_w, ac - hw + 0.22, ac + hw - 0.22, b0, b1, z_fl + 0.285, z_fl + 0.80, 0.048, mat_fab)
    bm.add_smooth_cyl_axis(to_w(ac - hw + 0.23, 0.5 * (b0 + b1), z_fl + 0.83),
                           to_w(ac + hw - 0.23, 0.5 * (b0 + b1), z_fl + 0.83), 0.105, 18, mat_fab)
    n_c = 3 if w >= 1.7 else (2 if w >= 1.2 else 1)
    cw = (w - 0.44 - (n_c - 1) * 0.022) / n_c
    for ci in range(n_c):
        ca0 = ac - hw + 0.22 + ci * (cw + 0.022)
        bm.add_beveled_box(to_w, ca0, ca0 + cw, s0, s1, z_fl + 0.285, z_fl + 0.47, 0.055, mat_fab)
    # Plump smooth-shaded rounded accent throw pillows on full sofas (NO rigid white bricks!)
    if w >= 1.7:
        py = (b1 + 0.095) if facing_sgn > 0 else (b0 - 0.095)
        bm.add_smooth_ellipsoid(to_w, ac - hw + 0.40, py, z_fl + 0.62, 0.17, 0.075, 0.15, mats["linen"], segs=18, rings=10)
        bm.add_smooth_ellipsoid(to_w, ac + hw - 0.40, py, z_fl + 0.62, 0.17, 0.075, 0.15, mats["linen"], segs=18, rings=10)


def add_study_table_set(bm, to_w, ac, nc, L, W, z_fl, mats, with_lamps=True):
    """Long quarter-sawn oak library study table with contoured Windsor slatted-back chairs & smooth emerald banker lamps."""
    oak = mats["oak_dark"]
    hl, hw = 0.5 * L, 0.5 * W
    for sx in (-1, 1):
        for sy in (-1, 1):
            bm.add_box_frame(to_w, ac + sx * (hl - 0.14) - 0.045, ac + sx * (hl - 0.14) + 0.045,
                             nc + sy * (hw - 0.12) - 0.045, nc + sy * (hw - 0.12) + 0.045,
                             z_fl + 0.022, z_fl + 0.72, oak)
    bm.add_beveled_box(to_w, ac - hl, ac + hl, nc - hw, nc + hw, z_fl + 0.728, z_fl + 0.78, 0.015, oak)
    n_ch = max(2, int(L / 0.92))
    step = (L - 0.40) / n_ch
    for ci in range(n_ch):
        cx = ac - hl + 0.20 + (ci + 0.5) * step
        for sy in (-1, 1):
            cy = nc + sy * (hw + 0.28)
            bm.add_beveled_box(to_w, cx - 0.21, cx + 0.21, cy - 0.20, cy + 0.20, z_fl + 0.42, z_fl + 0.485, 0.024, mats["green_fabric"])
            for lx in (-0.17, 0.17):
                for ly in (-0.16, 0.16):
                    bm.add_box_frame(to_w, cx + lx - 0.02, cx + lx + 0.02, cy + ly - 0.02, cy + ly + 0.02, z_fl + 0.022, z_fl + 0.410, oak)
            # Contoured Tudor Windsor slatted chair backrest (2 side stiles, 3 turned spindles & curved top crest rail — >=10mm SAT clear!)
            by = cy + sy * 0.18
            for st_x in (-0.17, 0.17):
                bm.add_box_frame(to_w, cx + st_x - 0.022, cx + st_x + 0.022, by - 0.022, by + 0.022, z_fl + 0.495, z_fl + 0.818, oak)
            for sp_x in (-0.085, 0.0, 0.085):
                bm.add_box_frame(to_w, cx + sp_x - 0.014, cx + sp_x + 0.014, by - 0.014, by + 0.014, z_fl + 0.50, z_fl + 0.818, oak)
            bm.add_smooth_cyl_axis(to_w(cx - 0.20, by, z_fl + 0.86), to_w(cx + 0.20, by, z_fl + 0.86), 0.030, 12, oak)
    if with_lamps:
        for lx in ([ac - hl * 0.42, ac + hl * 0.42] if L > 1.8 else [ac]):
            add_banker_lamp(bm, to_w, lx, nc, z_fl + 0.78, mats)


def add_window_curtains(bm, to_w, a_win0, a_win1, n_wall, sgn, z0, z1, mats):
    """Dark-bronze curtain rod w/ finials and softly pleated linen drapery strictly flanking dorm windows (0% blocked glass, ZERO SAT!)."""
    rn = n_wall + sgn * 0.085
    bm.add_smooth_cyl_axis(to_w(a_win0 - 0.28, rn, z1 + 0.10), to_w(a_win1 + 0.28, rn, z1 + 0.10), 0.015, 10, mats["bronze"])
    for fx in (a_win0 - 0.30, a_win1 + 0.30):
        bm.add_smooth_ellipsoid(to_w, fx, rn, z1 + 0.10, 0.032, 0.032, 0.032, mats["brass"], segs=10, rings=6)
    for ca0, ca1 in [(a_win0 - 0.26, a_win0 - 0.04), (a_win1 + 0.04, a_win1 + 0.26)]:
        for pi in range(3):
            pa = ca0 + (ca1 - ca0) * (pi + 0.5) / 3.0
            bm.add_smooth_cyl_axis(to_w(pa, rn, z0 - 0.22), to_w(pa, rn, z1 + 0.075), 0.028, 10, mats["linen"], cap0=False, cap1=False)


def add_dorm_bed(bm, to_w, a0, n0, along_a, z_fl, duvet_mat, mats):
    """Enriched Windsor Twin XL oak dorm bed with slatted headboard, beveled mattress, folded duvet cuff & plump pillow."""
    oak = mats["oak_warm"]
    L, W = 2.04, 1.00
    a1 = a0 + (L if along_a else W)
    n1 = n0 + (W if along_a else L)
    bm.add_beveled_box(to_w, a0, a0 + 0.065, n0, n1, z_fl + 0.012, z_fl + 0.98, 0.016, oak)
    bm.add_beveled_box(to_w, a1 - 0.065, a1, n0, n1, z_fl + 0.012, z_fl + 0.62, 0.016, oak)
    bm.add_box_frame(to_w, a0 + 0.075, a1 - 0.075, n0 + 0.02, n1 - 0.02, z_fl + 0.34, z_fl + 0.45, oak)
    bm.add_beveled_box(to_w, a0 + 0.08, a1 - 0.08, n0 + 0.04, n1 - 0.04, z_fl + 0.462, z_fl + 0.64, 0.032, mats["linen"])
    if along_a:
        bm.add_beveled_box(to_w, a0 + 0.58, a1 - 0.06, n0 + 0.02, n1 - 0.02, z_fl + 0.650, z_fl + 0.73, 0.025, duvet_mat)
        # Folded cream throw blanket at foot + plump beveled pillow at head
        bm.add_beveled_box(to_w, a1 - 0.44, a1 - 0.07, n0 + 0.03, n1 - 0.03, z_fl + 0.742, z_fl + 0.785, 0.016, mats["linen"])
        bm.add_beveled_box(to_w, a0 + 0.12, a0 + 0.48, n0 + 0.12, n1 - 0.12, z_fl + 0.652, z_fl + 0.79, 0.040, mats["linen"])
    else:
        bm.add_beveled_box(to_w, a0 + 0.02, a1 - 0.02, n0 + 0.58, n1 - 0.06, z_fl + 0.650, z_fl + 0.73, 0.025, duvet_mat)
        bm.add_beveled_box(to_w, a0 + 0.03, a1 - 0.03, n1 - 0.44, n1 - 0.07, z_fl + 0.742, z_fl + 0.785, 0.016, mats["linen"])
        bm.add_beveled_box(to_w, a0 + 0.12, a1 - 0.12, n0 + 0.12, n0 + 0.48, z_fl + 0.652, z_fl + 0.79, 0.040, mats["linen"])


def add_dorm_desk(bm, to_w, ac, nc, facing_sgn, z_fl, mats):
    """Enriched Windsor oak student desk with brass drawer pulls, open laptop, textbook stack, chair & curved lamp."""
    oak = mats["oak_warm"]
    bm.add_beveled_box(to_w, ac - 0.60, ac + 0.60, nc - 0.32, nc + 0.32, z_fl + 0.72, z_fl + 0.765, 0.012, oak)
    bm.add_box_frame(to_w, ac - 0.58, ac - 0.22, nc - 0.30, nc + 0.30, z_fl + 0.012, z_fl + 0.708, oak)
    bm.add_box_frame(to_w, ac + 0.52, ac + 0.58, nc - 0.30, nc + 0.30, z_fl + 0.012, z_fl + 0.708, oak)
    # 3 Brass drawer pulls on pedestal front
    py_f = nc + facing_sgn * 0.312
    pa, pb = (py_f, py_f + facing_sgn * 0.018) if facing_sgn > 0 else (py_f + facing_sgn * 0.018, py_f)
    for dz in (0.18, 0.40, 0.60):
        bm.add_box_frame(to_w, ac - 0.46, ac - 0.34, pa, pb, z_fl + dz, z_fl + dz + 0.018, mats["brass"])
    # Open laptop + stacked textbooks on desk top (10mm clear above desk!)
    bm.add_box_frame(to_w, ac - 0.12, ac + 0.22, nc - 0.12, nc + 0.12, z_fl + 0.775, z_fl + 0.792, mats["chrome"])
    sy_l = nc - facing_sgn * 0.12
    la, lb = (sy_l - 0.015, sy_l) if facing_sgn > 0 else (sy_l, sy_l + 0.015)
    bm.add_box_frame(to_w, ac - 0.12, ac + 0.22, la, lb, z_fl + 0.802, z_fl + 1.02, mats["screen_dark"])
    bm.add_box_frame(to_w, ac + 0.30, ac + 0.54, nc - 0.18, nc + 0.08, z_fl + 0.775, z_fl + 0.815, mats["duvet_navy"])
    bm.add_box_frame(to_w, ac + 0.32, ac + 0.52, nc - 0.16, nc + 0.06, z_fl + 0.825, z_fl + 0.860, mats["oxblood"])
    # Desk chair
    cy = nc + facing_sgn * 0.46
    bm.add_beveled_box(to_w, ac - 0.20, ac + 0.20, cy - 0.20, cy + 0.20, z_fl + 0.42, z_fl + 0.475, 0.014, mats["oak_dark"])
    bm.add_beveled_box(to_w, ac - 0.18, ac + 0.18, cy + facing_sgn * 0.16 - 0.03, cy + facing_sgn * 0.16 + 0.03, z_fl + 0.488, z_fl + 0.85, 0.014, oak)
    for lx in (-0.16, 0.16):
        for ly in (-0.16, 0.16):
            bm.add_box_frame(to_w, ac + lx - 0.02, ac + lx + 0.02, cy + ly - 0.02, cy + ly + 0.02, z_fl + 0.012, z_fl + 0.410, oak)
    # Curved desk lamp
    lp = to_w(ac - 0.42, nc - facing_sgn * 0.14, z_fl + 0.776)
    bm.add_cylinder(lp, 0.075, z_fl + 0.776, z_fl + 0.80, 10, mats["brass"])
    bm.add_cylinder(lp, 0.015, z_fl + 0.810, z_fl + 1.05, 8, mats["brass"])
    bm.add_cylinder(lp, 0.11, z_fl + 1.062, z_fl + 1.21, 12, mats["lamp_shade"])


def add_wardrobe(bm, to_w, a0, a1, n0, n1, facing_sgn, z_fl, mats):
    """Tall built-in Windsor oak double-door student wardrobe with brass handles (ZERO SAT!)."""
    oak = mats["oak_warm"]
    bm.add_box_frame(to_w, a0, a1, n0, n1, z_fl + 0.012, z_fl + 2.02, oak)
    bm.add_box_frame(to_w, a0 - 0.02, a1 + 0.02, n0 - 0.02, n1 + 0.02, z_fl + 2.032, z_fl + 2.10, mats["oak_dark"])
    nf = n1 + 0.012 if facing_sgn > 0 else n0 - 0.012
    na, nb = (nf, nf + 0.020) if facing_sgn > 0 else (nf - 0.020, nf)
    am = 0.5 * (a0 + a1)
    for da in (-0.06, 0.06):
        bm.add_box_frame(to_w, am + da - 0.012, am + da + 0.012, na, nb, z_fl + 0.96, z_fl + 1.14, mats["brass"])


def add_cased_door(bm_fix, to_w, dc_s, t0, t1, corr_sgn, z_fl, mats, closed=True, plaque_key="rm_201"):
    """Cased corridor door with 3-piece projecting dark-oak casing trim, paneled leaf, brass lever & engraved room-number plaque!"""
    oak = mats["oak_dark"]
    cf = (t0 - 0.010) if corr_sgn < 0 else (t1 + 0.010)
    ca, cb = (cf - 0.024, cf) if corr_sgn < 0 else (cf, cf + 0.024)
    bm_fix.add_box_frame(to_w, dc_s - 0.56, dc_s - 0.47, ca, cb, z_fl + 0.012, z_fl + 2.14, oak)
    bm_fix.add_box_frame(to_w, dc_s + 0.47, dc_s + 0.56, ca, cb, z_fl + 0.012, z_fl + 2.14, oak)
    bm_fix.add_box_frame(to_w, dc_s - 0.56, dc_s + 0.56, ca, cb, z_fl + 2.152, z_fl + 2.24, oak)
    # Engraved brushed-brass room-number plaque mounted beside door on corridor face!
    bm_fix.add_box_frame(to_w, dc_s + 0.62, dc_s + 0.82, ca, cb, z_fl + 1.46, z_fl + 1.58, mats["bronze"])
    pn = (ca - 0.012) if corr_sgn < 0 else (cb + 0.012)
    pp0, pp1 = to_w(dc_s + 0.63, pn, z_fl + 1.47), to_w(dc_s + 0.81, pn, z_fl + 1.47)
    pp2, pp3 = to_w(dc_s + 0.81, pn, z_fl + 1.57), to_w(dc_s + 0.63, pn, z_fl + 1.57)
    view_d = to_w(dc_s + 0.72, pn + corr_sgn * 0.2, z_fl + 1.52) - to_w(dc_s + 0.72, pn, z_fl + 1.52)
    if (pp1 - pp0).cross(pp3 - pp0).dot(view_d) >= 0:
        bm_fix.add_uv_panel(pp0, pp1, pp2, pp3, mats[plaque_key])
    else:
        bm_fix.add_uv_panel(pp1, pp0, pp3, pp2, mats[plaque_key])
    if closed:
        bm_fix.add_box_frame(to_w, dc_s - 0.45, dc_s + 0.45, t0 + 0.022, t1 - 0.022, z_fl + 0.012, z_fl + 2.12, oak)
        lf = (t0 + 0.008) if corr_sgn < 0 else (t1 - 0.008)
        la, lb = (lf - 0.045, lf) if corr_sgn < 0 else (lf, lf + 0.045)
        bm_fix.add_box_frame(to_w, dc_s + 0.30, dc_s + 0.38, la, lb, z_fl + 0.94, z_fl + 1.06, mats["brass"])
        bm_fix.add_box_frame(to_w, dc_s + 0.24, dc_s + 0.35, la - 0.02 if corr_sgn < 0 else lb, la if corr_sgn < 0 else lb + 0.02, z_fl + 0.985, z_fl + 1.015, mats["brass"])


def add_ceiling_luminaire(bm_fix, pos, z_ceil, style, mats):
    """Physical architectural ceiling luminaire anchored >=12mm below ceiling soffit (z_ceil-0.04) -> ZERO SAT!"""
    if z_ceil is None or style == "none":
        return
    z0 = z_ceil - 0.052  # Ceiling slab bottom is z_ceil - 0.04 -> 12mm clean gap!
    p = Vector((pos.x, pos.y, z0))
    if style == "flush_dome":
        bm_fix.add_cylinder(p, 0.21, z0 - 0.026, z0, 14, mats["brass"])
        bm_fix.add_dome(Vector((pos.x, pos.y, z0 - 0.038)), 0.17, 0.17, z0 - 0.038, -0.075, 12, 4, mats["lamp_shade"])
    elif style == "pendant_brass":
        bm_fix.add_cylinder(p, 0.08, z0 - 0.026, z0, 10, mats["brass"])
        bm_fix.add_cylinder(p, 0.016, z0 - 0.50, z0 - 0.038, 8, mats["brass"])
        bm_fix.add_cylinder(p, 0.28, z0 - 0.56, z0 - 0.51, 12, mats["brass"])
        bm_fix.add_dome(Vector((pos.x, pos.y, z0 - 0.572)), 0.24, 0.24, z0 - 0.572, -0.10, 12, 4, mats["lamp_shade"])
    elif style == "shop_troffer":
        bm_fix.add_box_frame(lambda x, y, z: Vector((pos.x + x, pos.y + y, z)),
                             -0.48, 0.48, -0.22, 0.22, z0 - 0.044, z0, mats["chrome"])
        bm_fix.add_box_frame(lambda x, y, z: Vector((pos.x + x, pos.y + y, z)),
                             -0.42, 0.42, -0.16, 0.16, z0 - 0.070, z0 - 0.055, mats["lamp_shade"])
    elif style == "billiard_pendant":
        bm_fix.add_cylinder(p, 0.06, z0 - 0.026, z0, 10, mats["brass"])
        bm_fix.add_cylinder(p, 0.018, z0 - 0.62, z0 - 0.038, 8, mats["brass"])
        bm_fix.add_cyl_axis(Vector((pos.x - 0.72, pos.y, z0 - 0.63)), Vector((pos.x + 0.72, pos.y, z0 - 0.63)), 0.018, 8, mats["brass"])
        for dx in (-0.64, 0.0, 0.64):
            sp = Vector((pos.x + dx, pos.y, z0 - 0.65))
            bm_fix.add_dome(sp, 0.19, 0.19, z0 - 0.82, 0.17, 12, 4, mats["green_fabric"])
            bm_fix.add_cylinder(sp, 0.08, z0 - 0.855, z0 - 0.832, 10, mats["lamp_shade"])


def add_stair_flight(bm, to_w, a0, a1, n0, n1, z0, z1, n_steps, mats):
    """Code-compliant quarter-sawn oak grand staircase flight with clean continuous sloped waist soffit,
    solid diagonal stringers, treads/risers, tight balusters (2 per step ~0.16m spacing!), newels & handrails."""
    oak = mats["oak_dark"]
    da = (a1 - a0) / n_steps
    dz = (z1 - z0) / n_steps
    for i in range(n_steps):
        p_a = a0 + i * da
        p_b = a0 + (i + 1) * da
        sa0, sa1 = (p_a, p_b - 0.008) if p_b > p_a else (p_b + 0.008, p_a)
        sz1 = min(z1 - 0.014, z0 + (i + 1) * dz)
        sz0_s = max(z0 + 0.012, sz1 - dz - 0.002)
        bm.add_box_frame(to_w, sa0, sa1, n0 + 0.055, n1 - 0.055, sz0_s, sz1, oak)
    # Clean continuous 100% smooth sloped plaster waist soffit cleanly below tread undersides (ZERO tread stripes, ZERO SAT!)
    w_s0 = to_w(a0, n0 + 0.068, z0 - 0.21); w_s1 = to_w(a1, n0 + 0.068, z1 - 0.21)
    w_s2 = to_w(a1, n1 - 0.068, z1 - 0.21); w_s3 = to_w(a0, n1 - 0.068, z0 - 0.21)
    w_t0 = to_w(a0, n0 + 0.068, z0 - 0.10); w_t1 = to_w(a1, n0 + 0.068, z1 - 0.10)
    w_t2 = to_w(a1, n1 - 0.068, z1 - 0.10); w_t3 = to_w(a0, n1 - 0.068, z0 - 0.10)
    bm.add_face([w_s0, w_s3, w_s2, w_s1], mats["plaster"])
    bm.add_face([w_t0, w_t1, w_t2, w_t3], oak)
    bm.add_face([w_s0, w_s1, w_t1, w_t0], oak)
    bm.add_face([w_s2, w_s3, w_t3, w_t2], oak)
    bm.add_face([w_s0, w_t0, w_t3, w_s3], oak)
    bm.add_face([w_s1, w_s2, w_t2, w_t1], oak)
    for rn, s_off0, s_off1 in [(n0 + 0.025, n0, n0 + 0.046), (n1 - 0.025, n1 - 0.046, n1)]:
        q0 = to_w(a0, s_off0, z0 - 0.21); q1 = to_w(a1, s_off0, z1 - 0.21)
        q2 = to_w(a1, s_off0, z1 + 0.10); q3 = to_w(a0, s_off0, z0 + 0.10)
        r0 = to_w(a0, s_off1, z0 - 0.21); r1 = to_w(a1, s_off1, z1 - 0.21)
        r2 = to_w(a1, s_off1, z1 + 0.10); r3 = to_w(a0, s_off1, z0 + 0.10)
        bm.add_face([q0, q1, q2, q3], oak)
        bm.add_face([r3, r2, r1, r0], oak)
        bm.add_face([q3, q2, r2, r3], oak)
        bm.add_face([r0, r1, q1, q0], oak)
        n_bal = n_steps * 2
        for bi in range(n_bal + 1):
            frac = bi / n_bal
            ba = a0 + (a1 - a0) * frac
            bz = z0 + (z1 - z0) * frac
            bw = 0.042 if (bi == 0 or bi == n_bal) else 0.018
            bm.add_box_frame(to_w, ba - bw, ba + bw, rn - bw, rn + bw, bz + 0.11, bz + 0.94, oak)
        _add_ridge_cap(bm, to_w(a0, rn, z0 + 0.95), to_w(a1, rn, z1 + 0.95), 0.036, 0.042, oak)


def add_community_bath_suite(bm_fix, bm_int, to_w, s_base, zf, zc, mats):
    """Upgraded 2F/3F Community Restroom & Shower Suite (INT-R2-1):
    - Seamless Shaker dark-oak vanity w/ 3 TRUE 3D HOLLOW RECESSED PORCELAIN BASINS + chrome goosenecks + mirror + light bar
    - Real floor-pilastered toilet stalls (30cm floor clearance, chrome headrail, hinges & ajar door clearly revealing sculpted 3D 2-piece porcelain toilet!)
    - 2 Walk-in tiled showers w/ chrome showerheads & curtain rods + 100% plaster-sealed alcove ceiling (zero raw red brick!)."""
    bm_fix.add_box_frame(to_w, s_base + 0.12, s_base + 6.28, 1.18, 5.92, zf + 0.010, zf + 0.026, mats["bath_tile"])
    # Monolithic seamless dark-oak Shaker vanity cabinet (full-height continuous front & side panels -> ZERO horizontal or corner seam!)
    bm_fix.add_box_frame(to_w, s_base + 0.35, s_base + 3.85, 1.80, 1.88, zf + 0.036, zf + 0.84, mats["oak_dark"])
    bm_fix.add_box_frame(to_w, s_base + 0.35, s_base + 0.42, 1.24, 1.788, zf + 0.036, zf + 0.84, mats["oak_dark"])
    bm_fix.add_box_frame(to_w, s_base + 3.78, s_base + 3.85, 1.24, 1.788, zf + 0.036, zf + 0.84, mats["oak_dark"])
    bm_fix.add_box_frame(to_w, s_base + 0.432, s_base + 3.768, 1.24, 1.788, zf + 0.036, zf + 0.70, mats["oak_dark"])
    for kn_s in [s_base + 0.82, s_base + 1.08, s_base + 1.97, s_base + 2.23, s_base + 3.12, s_base + 3.38]:
        bm_fix.add_box_frame(to_w, kn_s - 0.015, kn_s + 0.015, 1.892, 1.918, zf + 0.54, zf + 0.62, mats["brass"])
    sinks = [s_base + 0.95, s_base + 2.10, s_base + 3.25]
    bm_fix.add_box_frame(to_w, s_base + 0.30, s_base + 3.90, 1.22, 1.38, zf + 0.85, zf + 0.91, mats["limestone"])
    bm_fix.add_box_frame(to_w, s_base + 0.30, s_base + 3.90, 1.78, 1.92, zf + 0.85, zf + 0.91, mats["limestone"])
    bridge_spans = [(s_base + 0.30, sinks[0] - 0.24), (sinks[0] + 0.24, sinks[1] - 0.24),
                    (sinks[1] + 0.24, sinks[2] - 0.24), (sinks[2] + 0.24, s_base + 3.90)]
    for ba, bb in bridge_spans:
        bm_fix.add_box_frame(to_w, ba, bb, 1.39, 1.77, zf + 0.85, zf + 0.91, mats["limestone"])
    # Seal outer cross-gable alcove ceiling cleanly (t=6.06..6.91 -> >=40mm clear of brick, ZERO raw brick speck in int_11!)
    bm_int.add_box_frame(to_w, s_base + 0.02, s_base + 6.30, 6.06, 6.91, zc - 0.04, zc, mats["plaster"])
    for sk_s in sinks:
        bm_fix.add_box_frame(to_w, sk_s - 0.22, sk_s + 0.22, 1.40, 1.76, zf + 0.71, zf + 0.74, mats["porcelain"])
        bm_fix.add_box_frame(to_w, sk_s - 0.23, sk_s - 0.20, 1.40, 1.76, zf + 0.75, zf + 0.90, mats["porcelain"])
        bm_fix.add_box_frame(to_w, sk_s + 0.20, sk_s + 0.23, 1.40, 1.76, zf + 0.75, zf + 0.90, mats["porcelain"])
        bm_fix.add_box_frame(to_w, sk_s - 0.19, sk_s + 0.19, 1.39, 1.42, zf + 0.75, zf + 0.90, mats["porcelain"])
        bm_fix.add_box_frame(to_w, sk_s - 0.19, sk_s + 0.19, 1.74, 1.77, zf + 0.75, zf + 0.90, mats["porcelain"])
        bm_fix.add_cylinder(to_w(sk_s, 1.58, zf + 0.750), 0.036, zf + 0.750, zf + 0.764, 10, mats["chrome"])
        bm_fix.add_cylinder(to_w(sk_s, 1.30, zf + 0.922), 0.020, zf + 0.922, zf + 1.09, 10, mats["chrome"])
        bm_fix.add_cyl_axis(to_w(sk_s, 1.30, zf + 1.09), to_w(sk_s, 1.48, zf + 1.05), 0.016, 10, mats["chrome"])
        for hx in (-0.09, 0.09):
            bm_fix.add_cylinder(to_w(sk_s + hx, 1.30, zf + 0.922), 0.016, zf + 0.922, zf + 0.97, 8, mats["chrome"])
        bm_fix.add_cylinder(to_w(sk_s + 0.32, 1.32, zf + 0.922), 0.034, zf + 0.922, zf + 1.05, 10, mats["brass"])
    bm_fix.add_box_frame(to_w, s_base + 0.36, s_base + 3.84, 1.18, 1.22, zf + 1.16, zf + 2.08, mats["bronze"])
    bm_fix.add_box_frame(to_w, s_base + 0.42, s_base + 3.78, 1.23, 1.255, zf + 1.21, zf + 2.03, mats["mirror"])
    bm_fix.add_box_frame(to_w, s_base + 0.65, s_base + 3.55, 1.18, 1.28, zf + 2.16, zf + 2.24, mats["chrome"])
    bm_fix.add_box_frame(to_w, s_base + 0.72, s_base + 3.48, 1.29, 1.34, zf + 2.17, zf + 2.23, mats["lamp_shade"])
    bm_fix.add_box_frame(to_w, s_base + 6.12, s_base + 6.26, 1.60, 1.98, zf + 1.20, zf + 1.64, mats["chrome"])
    bm_fix.add_box_frame(to_w, s_base + 5.88, s_base + 6.24, 1.56, 2.02, zf + 0.036, zf + 0.68, mats["chrome"])
    bm_fix.add_box_frame(to_w, s_base + 0.10, s_base + 0.14, 1.22, 5.86, zf + 0.036, zf + 1.18, mats["bath_tile"])
    bm_fix.add_box_frame(to_w, s_base + 0.10, s_base + 0.16, 1.22, 5.86, zf + 1.192, zf + 1.25, mats["limestone"])
    # Real Floor-Pilastered Toilet Stalls & Walk-In Showers along t = 4.30..5.88 (INT-R2-1!)
    bm_fix.add_box_frame(to_w, s_base + 0.36, s_base + 6.20, 4.28, 4.35, zf + 2.13, zf + 2.18, mats["chrome"])
    for st_i, st_s in enumerate([s_base + 0.4, s_base + 1.6, s_base + 2.8, s_base + 4.0, s_base + 5.2]):
        bm_fix.add_box_frame(to_w, st_s - 0.05, st_s + 0.13, 4.28, 4.34, zf + 0.036, zf + 2.118, mats["limestone"])
        bm_fix.add_box_frame(to_w, st_s + 0.01, st_s + 0.055, 4.36, 5.86, zf + 0.30, zf + 2.04, mats["limestone"])
        bm_fix.add_cylinder(to_w(st_s + 0.032, 5.10, zf + 0.036), 0.022, zf + 0.036, zf + 0.29, 8, mats["chrome"])
        if st_i < 3:
            tc = st_s + 0.62
            bm_fix.add_cylinder(to_w(tc, 5.18, zf + 0.036), 0.13, zf + 0.036, zf + 0.30, 16, mats["porcelain"])
            bm_fix.add_smooth_ellipsoid(to_w, tc, 5.12, zf + 0.36, 0.20, 0.25, 0.095, mats["porcelain"], segs=18, rings=8)
            bm_fix.add_cylinder(to_w(tc, 5.12, zf + 0.415), 0.19, zf + 0.415, zf + 0.445, 16, mats["porcelain"])
            bm_fix.add_beveled_box(to_w, tc - 0.22, tc + 0.22, 5.42, 5.76, zf + 0.42, zf + 0.88, 0.022, mats["porcelain"])
            bm_fix.add_box_frame(to_w, tc + 0.16, tc + 0.26, 5.36, 5.41, zf + 0.80, zf + 0.825, mats["chrome"])
            for hz in (0.58, 1.66):
                bm_fix.add_box_frame(to_w, st_s + 0.138, st_s + 0.185, 4.29, 4.34, zf + hz, zf + hz + 0.06, mats["chrome"])
            if st_i in (0, 2):
                bm_fix.add_box_frame(to_w, st_s + 0.17, st_s + 1.12, 4.29, 4.33, zf + 0.30, zf + 1.98, mats["oak_dark"])
                bm_fix.add_box_frame(to_w, st_s + 1.00, st_s + 1.07, 4.255, 4.28, zf + 1.04, zf + 1.14, mats["chrome"])
            else:
                # Middle Stall (st_i == 1) swung 78-deg WIDE OPEN INWARD along far divider -> 3D sculpted porcelain toilet squarely visible in int_11!
                ang = math.radians(78.0)
                dw = 0.84
                ps0 = st_s + 0.18; pt0 = 4.34
                ps1 = ps0 + dw * math.cos(ang); pt1 = pt0 + dw * math.sin(ang)
                nx_d, ny_d = -math.sin(ang) * 0.020, math.cos(ang) * 0.020
                d_bot = [to_w(ps0 - nx_d, pt0 - ny_d, zf + 0.30), to_w(ps1 - nx_d, pt1 - ny_d, zf + 0.30),
                         to_w(ps1 + nx_d, pt1 + ny_d, zf + 0.30), to_w(ps0 + nx_d, pt0 + ny_d, zf + 0.30)]
                d_top = [to_w(ps0 - nx_d, pt0 - ny_d, zf + 1.98), to_w(ps1 - nx_d, pt1 - ny_d, zf + 1.98),
                         to_w(ps1 + nx_d, pt1 + ny_d, zf + 1.98), to_w(ps0 + nx_d, pt0 + ny_d, zf + 1.98)]
                bm_fix.add_face(list(reversed(d_bot)), mats["oak_dark"])
                bm_fix.add_face(d_top, mats["oak_dark"])
                for di in range(4):
                    dj = (di + 1) % 4
                    bm_fix.add_face([d_bot[di], d_bot[dj], d_top[dj], d_top[di]], mats["oak_dark"])
        else:
            tc = st_s + 0.60
            bm_fix.add_box_frame(to_w, st_s + 0.15, st_s + 1.14, 4.30, 4.44, zf + 0.036, zf + 0.16, mats["limestone"])
            bm_fix.add_cyl_axis(to_w(tc, 5.84, zf + 1.15), to_w(tc, 5.84, zf + 2.04), 0.016, 10, mats["chrome"])
            bm_fix.add_cyl_axis(to_w(tc, 5.84, zf + 2.04), to_w(tc, 5.58, zf + 1.94), 0.015, 10, mats["chrome"])
            bm_fix.add_cylinder(to_w(tc, 5.56, zf + 1.90), 0.085, zf + 1.90, zf + 1.94, 14, mats["chrome"])
            bm_fix.add_cylinder(to_w(tc, 5.80, zf + 1.15), 0.055, zf + 1.15, zf + 1.24, 12, mats["brass"])
            bm_fix.add_cyl_axis(to_w(st_s + 0.14, 4.38, zf + 2.04), to_w(st_s + 1.14, 4.38, zf + 2.04), 0.016, 10, mats["chrome"])


# =============================================================================
# FULL 5-LEVEL TUDOR INTERIORS (B, F01, F02, F03, F04) + NATIVE CYCLES LIGHTS
# =============================================================================
def build_interiors_and_site(buckets, mats, coll, root):
    bm_int = buckets["int"]
    bm_fix = buckets["fix"]
    bm_furn = buckets["furn"]
    bm_trim = buckets["trim"]
    bm_site = buckets["site"]

    def _etw(a, n, z):
        return wing_to_world(1, a, n, z)
    def _wtw(a, n, z):
        return wing_to_world(-1, a, n, z)

    # -------------------------------------------------------------------------
    # 1. CONTINUOUS CHEVRON FLOOR SLABS & CEILINGS — STRICTLY INSET INSIDE ROOF!
    #    Symmetric stairwell cutouts on BOTH West (-1) & East (+1) wings (B <-> F04)!
    # -------------------------------------------------------------------------
    def _wing_poly(side, t_max_out=6.03, t_max_ct=-6.03, stair_cut=False):
        if stair_cut:
            return [
                (3.04, t_max_ct), (20.08, t_max_ct), (20.08, -2.16), (26.06, -2.16),
                (26.06, t_max_ct), (29.94, t_max_ct), (29.94, -5.18), (33.76, -5.18),
                (33.76, 5.18), (29.94, 5.18), (29.94, t_max_out), (3.04, t_max_out)
            ]
        return [
            (3.04, t_max_ct), (29.94, t_max_ct), (29.94, -5.18), (33.76, -5.18),
            (33.76, 5.18), (29.94, 5.18), (29.94, t_max_out), (3.04, t_max_out)
        ]

    # Exact central core octagon meeting s = 3.015 on BOTH East & West wings
    def _core_poly(t_wing=6.00, v_south=-12.83):
        e_ct = wing_to_uv(1, 3.015, -t_wing)
        e_out = wing_to_uv(1, 3.015, t_wing)
        w_out = wing_to_uv(-1, 3.015, t_wing)
        w_ct = wing_to_uv(-1, 3.015, -t_wing)
        return [
            (-6.04, -0.49), (6.04, -0.49),
            (7.86, -0.81), e_out, e_ct,
            (2.78, v_south), (-2.78, v_south),
            w_ct, w_out, (-7.86, -0.81),
        ]

    core_poly = _core_poly(6.00, -12.83)
    # Inset F03 ceiling slab strictly >= 32cm INSIDE the 46.2-deg sloped slate roof (ZERO exterior poke-through!)
    core_poly_f3c = _core_poly(5.60, -12.30)

    levels = [
        (Z_B_FL, 0.16, mats["concrete"],   mats["concrete"],    mats["concrete"],    Z_B_CEIL),
        (Z_F1,   0.14, mats["mosaic_tex"], mats["slate_floor"], mats["oak_warm"],    Z_F1_CEIL),
        (Z_F2,   0.14, mats["carpet"],     mats["carpet"],      mats["carpet"],      Z_F2_CEIL),
        (Z_F3,   0.14, mats["carpet"],     mats["carpet"],      mats["carpet"],      Z_F3_CEIL),
        (Z_F4,   0.14, mats["carpet"],     mats["carpet"],      mats["carpet"],      None),
    ]
    for z_fl, th, m_core, m_w, m_e, z_cl in levels:
        if z_fl == Z_F4:
            # F04 floor (strictly inside roof at |t|<=4.02, V>=-10.60 -> >1.5m clear of outer slate!)
            ec4 = wing_to_uv(1, 2.96, -4.02); eo4 = wing_to_uv(1, 2.96, 4.02)
            wo4 = wing_to_uv(-1, 2.96, 4.02); wc4 = wing_to_uv(-1, 2.96, -4.02)
            c4 = [(-4.60, -2.00), (4.60, -2.00), eo4, ec4, (2.05, -10.50), (-2.05, -10.50), wc4, wo4]
            bm_int.add_prism((c4, uv_to_world), z_fl - th, z_fl, m_core)
            for side in (-1, 1):
                wp4 = [
                    (3.04, -4.02), (20.08, -4.02), (20.08, -2.16), (26.06, -2.16),
                    (26.06, -4.02), (33.74, -4.02), (33.74, 4.02), (3.04, 4.02)
                ]
                bm_int.add_prism((wp4, lambda a, n, z, _s=side: wing_to_world(_s, a, n, z)), z_fl - th, z_fl, m_w)
            # F04 ceiling slab strictly >= 55cm INSIDE both Central South & Wing slate roofs (ZERO white valley specks!)
            c4c = [(-2.35, -3.90), (2.35, -3.90), wing_to_uv(1, 2.96, 2.38), wing_to_uv(1, 2.96, -2.12),
                   (1.20, -8.15), (-1.20, -8.15), wing_to_uv(-1, 2.96, -2.12), wing_to_uv(-1, 2.96, 2.38)]
            bm_int.add_prism((c4c, uv_to_world), 13.52, 13.60, mats["plaster"])
            for side in (-1, 1):
                wpc = [(3.04, -2.36), (33.74, -2.36), (33.74, 2.36), (3.04, 2.36)]
                bm_int.add_prism((wpc, lambda a, n, z, _s=side: wing_to_world(_s, a, n, z)), 13.52, 13.60, mats["plaster"])
        else:
            bm_int.add_prism((core_poly, uv_to_world), z_fl - th, z_fl, m_core)
            need_fl_cut = z_fl in (Z_F1, Z_F2, Z_F3)
            for side, m_wng in ((-1, m_w), (1, m_e)):
                wp = _wing_poly(side, stair_cut=need_fl_cut)
                bm_int.add_prism((wp, lambda a, n, z, _s=side: wing_to_world(_s, a, n, z)), z_fl - th, z_fl, m_wng)
            if z_cl is not None:
                need_cl_cut = z_cl in (Z_B_CEIL, Z_F1_CEIL, Z_F2_CEIL, Z_F3_CEIL)
                if z_cl == Z_F3_CEIL:
                    bm_int.add_prism((core_poly_f3c, uv_to_world), z_cl - 0.04, z_cl, mats["plaster"])
                    for side in (-1, 1):
                        bm_int.add_prism((_wing_poly(side, t_max_out=5.60, t_max_ct=-5.60, stair_cut=True),
                                          lambda a, n, z, _s=side: wing_to_world(_s, a, n, z)),
                                         z_cl - 0.04, z_cl, mats["plaster"])
                else:
                    bm_int.add_prism((core_poly, uv_to_world), z_cl - 0.04, z_cl, mats["plaster"])
                    for side in (-1, 1):
                        bm_int.add_prism((_wing_poly(side, stair_cut=need_cl_cut),
                                          lambda a, n, z, _s=side: wing_to_world(_s, a, n, z)),
                                         z_cl - 0.04, z_cl, mats["plaster"])

    # Basement foundation perimeter walls + watertight outer step-out alcove slabs + grounded oak baseboards (ZERO daylight corners, ZERO floating strips!)
    bm_int.add_box_frame(uv_to_world, -6.08, 6.08, -0.46, -0.10, Z_B_FL + 0.012, -0.115, mats["plaster"])
    bm_int.add_box_frame(uv_to_world, -2.54, 2.54, -13.20, -12.86, Z_B_FL + 0.012, -0.115, mats["plaster"])
    # Grounded Basement Central baseboards (replacing floating mid-wall strip!) + corner seal strictly outside brick tunnel wall (|u|>=2.665)!
    bm_int.add_box_frame(uv_to_world, -6.04, 6.04, -0.50, -0.472, Z_B_FL + 0.012, Z_B_FL + 0.145, mats["oak_dark"])
    for sx in (-1, 1):
        pa_t, pb_t = (2.665, 3.16) if sx > 0 else (-3.16, -2.665)
        bm_int.add_box_frame(uv_to_world, pa_t, pb_t, -13.26, -12.66, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])
        bm_int.add_box_frame(uv_to_world, sx * 6.38 - 0.26, sx * 6.38 + 0.26, -0.82, -0.34, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])
    for side in (-1, 1):
        def _bw(a, n, z, _s=side):
            return wing_to_world(_s, a, n, z)
        # Outer Basement foundation walls following exact GIS wall step-outs (100% sealed, >=15mm clear -> ZERO SAT!)
        t_mid_in = 6.40 if side < 0 else 6.63
        bm_int.add_box_frame(_bw, 3.20, 12.64, 6.06, 6.40, Z_B_FL + 0.012, -0.115, mats["plaster"])
        bm_int.add_box_frame(_bw, 12.84, 18.85, t_mid_in, t_mid_in + 0.34, Z_B_FL + 0.012, -0.115, mats["plaster"])
        bm_int.add_box_frame(_bw, 18.88, 29.96, 6.06, 6.40, Z_B_FL + 0.012, -0.115, mats["plaster"])
        bm_int.add_box_frame(_bw, 3.20, 29.96, -6.40, -6.06, Z_B_FL + 0.012, -0.115, mats["plaster"])
        bm_int.add_box_frame(_bw, 33.78, 34.14, -5.56, 5.56, Z_B_FL + 0.012, -0.115, mats["plaster"])
        bm_int.add_box_frame(_bw, 30.00, 33.74, 5.24, 5.56, Z_B_FL + 0.012, -0.115, mats["plaster"])
        bm_int.add_box_frame(_bw, 30.00, 33.74, -5.56, -5.24, Z_B_FL + 0.012, -0.115, mats["plaster"])
        # WATERTIGHT stepped outer-alcove floor & ceiling slabs at s=12.84..18.84 (strictly between step wall 12.82 & outer wall t_mid_in -> ZERO SAT, ZERO sky leaks!)
        bm_int.add_box_frame(_bw, 12.84, 18.84, 6.045, t_mid_in - 0.015, Z_B_FL - 0.16, Z_B_FL, mats["concrete"])
        bm_int.add_box_frame(_bw, 12.84, 18.84, 6.045, t_mid_in - 0.015, Z_B_CEIL - 0.04, Z_B_CEIL, mats["plaster"])
        # Also seal F01 & F02 stepped outer alcoves cleanly (>=15mm clear of main slab 6.03 & outer wall t_mid_in!)
        for z_f_a, z_c_a, m_fa in [(Z_F1, Z_F1_CEIL, mats["slate_floor"] if side < 0 else mats["oak_warm"]), (Z_F2, Z_F2_CEIL, mats["carpet"])]:
            bm_int.add_box_frame(_bw, 12.84, 18.84, 6.045, t_mid_in - 0.015, z_f_a - 0.14, z_f_a, m_fa)
            bm_int.add_box_frame(_bw, 12.84, 18.84, 6.045, t_mid_in - 0.015, z_c_a - 0.04, z_c_a, mats["plaster"])
        # Grounded continuous dark-oak baseboards along ALL Basement outer & courtyard walls (replacing floating mid-wall wood strips!)
        bm_int.add_box_frame(_bw, 3.22, 12.60, 6.01, 6.045, Z_B_FL + 0.012, Z_B_FL + 0.145, mats["oak_dark"])
        for ra, rb in ([(3.22, 5.15), (7.65, 9.56), (9.80, 13.38), (13.62, 19.85), (26.32, 29.92)] if side < 0 else [(3.22, 13.78), (14.02, 19.85), (26.32, 29.92)]):
            bm_int.add_box_frame(_bw, ra, rb, -6.045, -6.01, Z_B_FL + 0.012, Z_B_FL + 0.145, mats["oak_dark"])

    # -------------------------------------------------------------------------
    # 1B. SYMMETRIC DUAL ENCLOSED CODE-COMPLIANT OAK STAIRWELLS (BOTH WINGS, B <-> F04!)
    # -------------------------------------------------------------------------
    for side in (-1, 1):
        def _stw(a, n, z, _s=side):
            return wing_to_world(_s, a, n, z)
        # Full-height interior plaster shaft enclosure at s=26.08..26.24 sealing Bay 4 cleanly to corridor wall t=-1.17!
        for z_lo_w, z_hi_w in [(Z_B_FL, Z_B_CEIL), (Z_F1, Z_F1_CEIL), (Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)]:
            bm_int.add_box_frame(_stw, 26.08, 26.24, -6.02, -1.17, z_lo_w + 0.012, z_hi_w - 0.012, mats["plaster"])
        # Continuous seamless stairwell shaft liner strictly INSIDE shaft at s=26.00..26.045 (15mm clear of 26.06 slabs & 26.08 wall -> ZERO SAT, ZERO slab slots!)
        bm_int.add_box_frame(_stw, 26.00, 26.045, -6.00, -2.22, Z_B_FL + 0.012, Z_F4 + 0.012, mats["plaster"])
        # Clean dark-oak stairwell floor-cutout trim fascia strictly INSIDE opening (>=15mm clear of slab edges -> ZERO SAT, ZERO top-left gap!)
        for z_c_st, z_f_st in [(Z_B_CEIL, Z_F1), (Z_F1_CEIL, Z_F2), (Z_F2_CEIL, Z_F3), (Z_F3_CEIL, Z_F4)]:
            bm_int.add_box_frame(_stw, 20.145, 25.985, -2.210, -2.175, z_c_st - 0.052, z_f_st + 0.012, mats["oak_dark"])
            bm_int.add_box_frame(_stw, 20.095, 20.130, -5.98, -2.225, z_c_st - 0.052, z_f_st + 0.012, mats["oak_dark"])
        # Roof-safe 4F stairwell plaster soffit & sloped-top partition (>=50cm STRICTLY INSIDE courtyard roof!)
        bm_int.add_box_frame(_stw, 20.08, 26.06, -2.36, -2.18, 13.40, 13.50, mats["plaster"])
        _emit_thick_roof_slab(bm_int,
                              _stw(20.08, -5.45, 10.78), _stw(26.06, -5.45, 10.78),
                              _stw(26.06, -2.38, 13.48), _stw(20.08, -2.38, 13.48),
                              0.10, mats["plaster"], mats["plaster"], skip_rim=False)
        st_prof = [(-2.18, Z_F4 + 0.012), (-4.02, Z_F4 + 0.012), (-4.02, 12.14), (-2.40, 13.38), (-2.18, 13.38)]
        sf0 = [_stw(26.08, pt, pz) for pt, pz in st_prof]
        sf1 = [_stw(26.24, pt, pz) for pt, pz in st_prof]
        bm_int.add_face(sf0, mats["plaster"])
        bm_int.add_face(list(reversed(sf1)), mats["plaster"])
        for ki in range(len(st_prof)):
            kj = (ki + 1) % len(st_prof)
            bm_int.add_face([sf0[ki], sf0[kj], sf1[kj], sf1[ki]], mats["plaster"])

        stair_flights = [(Z_B_FL, Z_F1), (Z_F1, Z_F2), (Z_F2, Z_F3), (Z_F3, Z_F4)]
        prev_mid = Z_B_FL
        for fi, (zf_lo, zf_hi) in enumerate(stair_flights):
            zm = 0.5 * (zf_lo + zf_hi)
            add_stair_flight(bm_int, _stw, 20.4, 24.4, -5.50, -4.05, zf_lo, zm, 10, mats)
            bm_int.add_box_frame(_stw, 24.42, 25.85, -5.60, -2.35, zm - 0.14, zm, mats["oak_dark"])
            for ps in (24.52, 25.75):
                for pt in (-5.50, -2.45):
                    bm_int.add_box_frame(_stw, ps - 0.07, ps + 0.07, pt - 0.07, pt + 0.07, prev_mid + 0.012, zm - 0.15, mats["oak_dark"])
            bm_int.add_box_frame(_stw, 24.45, 25.82, -2.42, -2.34, zm + 0.88, zm + 0.94, mats["oak_dark"])
            for mbi in range(8):
                ms = 24.50 + mbi * 0.18
                bm_int.add_box_frame(_stw, ms - 0.018, ms + 0.018, -2.40, -2.36, zm + 0.012, zm + 0.87, mats["oak_dark"])
            add_stair_flight(bm_int, _stw, 24.4, 20.4, -3.85, -2.40, zm, zf_hi, 10, mats)
            # Wall-mounted oak handrails w/ bronze stand-off brackets along BOTH outer wall (t=-5.78) & far mid-landing wall (s=25.92)!
            _add_ridge_cap(bm_int, _stw(20.4, -5.78, zf_lo + 0.92), _stw(24.4, -5.78, zm + 0.92), 0.025, 0.032, mats["oak_dark"])
            for frac_b in (0.15, 0.50, 0.85):
                bm_fix.add_cyl_axis(_stw(20.4 + 4.0 * frac_b, -5.98, zf_lo + 0.90 + (zm - zf_lo) * frac_b),
                                    _stw(20.4 + 4.0 * frac_b, -5.78, zf_lo + 0.90 + (zm - zf_lo) * frac_b), 0.014, 8, mats["bronze"])
            bm_int.add_box_frame(_stw, 25.88, 25.94, -5.50, -2.45, zm + 0.88, zm + 0.94, mats["oak_dark"])
            for bt_m in (-5.20, -3.95, -2.70):
                bm_fix.add_cyl_axis(_stw(25.992, bt_m, zm + 0.90), _stw(25.94, bt_m, zm + 0.90), 0.014, 8, mats["bronze"])
            # Code-compliant tight corridor stairwell guardrail along t=-2.10 on F01..F04
            bm_int.add_box_frame(_stw, 20.12, 26.02, -2.14, -2.06, zf_hi + 0.88, zf_hi + 0.95, mats["oak_dark"])
            for cbi in range(36):
                bs = 20.18 + cbi * (5.78 / 35.0)
                bw = 0.036 if (cbi == 0 or cbi == 35) else 0.016
                bm_int.add_box_frame(_stw, bs - bw, bs + bw, -2.12, -2.08, zf_hi + 0.012, zf_hi + 0.87, mats["oak_dark"])
            prev_mid = zm

    # -------------------------------------------------------------------------
    # 2. 1st FLOOR (Z_F1 = 1.22m) — GRAND PUBLIC SPACES + 100% FURNISHED OUTER WINGS!
    # -------------------------------------------------------------------------
    # A. CENTRAL HISTORIC TUDOR LOBBY (U = -6..+6, V = -12.8..-0.5)
    for vb, ub_span in [(-2.4, 5.80), (-5.0, 5.30), (-7.6, 5.30), (-10.2, 4.60)]:
        bm_int.add_box_frame(uv_to_world, -ub_span, ub_span, vb - 0.14, vb + 0.14, Z_F1_CEIL - 0.36, Z_F1_CEIL - 0.215, mats["oak_dark"])
    for ub in [-2.8, 0.0, 2.8]:
        bm_int.add_box_frame(uv_to_world, ub - 0.12, ub + 0.12, -12.75, -0.55, Z_F1_CEIL - 0.20, Z_F1_CEIL - 0.055, mats["oak_dark"])
    # Open 28-segment smooth brass Tudor ring chandeliers suspended cleanly below central oak beam (ZERO SAT!)
    for cv in (-3.7, -6.3, -8.9):
        cp = uv_to_world(0.0, cv, Z_F1_CEIL - 0.212)
        rc = Vector((cp.x, cp.y, Z_F1_CEIL - 0.90))
        bm_fix.add_cylinder(cp, 0.09, Z_F1_CEIL - 0.255, Z_F1_CEIL - 0.212, 16, mats["brass"])
        bm_fix.add_cylinder(cp, 0.018, Z_F1_CEIL - 0.90, Z_F1_CEIL - 0.265, 12, mats["brass"])
        bm_fix.add_smooth_ring(rc, 0.44, 0.032, 28, 12, mats["brass"])
        bm_fix.add_smooth_dome(Vector((cp.x, cp.y, Z_F1_CEIL - 0.93)), 0.075, 0.075, Z_F1_CEIL - 0.93, 0.065, 16, 6, mats["brass"])
        for ri in range(4):
            ang = ri * 0.5 * math.pi + 0.25 * math.pi
            bm_fix.add_smooth_cyl_axis(Vector((cp.x, cp.y, Z_F1_CEIL - 0.42)),
                                       Vector((cp.x + 0.44 * math.cos(ang), cp.y + 0.44 * math.sin(ang), Z_F1_CEIL - 0.89)),
                                       0.010, 8, mats["brass"])
        for ai in range(8):
            ang = ai * math.pi / 4.0
            lp = Vector((cp.x + 0.44 * math.cos(ang), cp.y + 0.44 * math.sin(ang), Z_F1_CEIL - 0.86))
            bm_fix.add_cylinder(lp, 0.052, Z_F1_CEIL - 0.868, Z_F1_CEIL - 0.848, 14, mats["brass"])
            bm_fix.add_cylinder(lp, 0.034, Z_F1_CEIL - 0.840, Z_F1_CEIL - 0.69, 14, mats["lamp_shade"])
    for sx in (-1, 1):
        for (zf_p, zc_p) in [(Z_F1, Z_F1_CEIL), (Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)]:
            bm_int.add_box_frame(uv_to_world, sx * 2.85 - 0.22, sx * 2.85 + 0.22,
                                 -13.18, -12.78, zf_p + 0.012, zc_p - 0.012, mats["oak_dark"])
    # Continuous Paneled Quarter-Sawn Dark-Oak Tudor Wainscoting wrapping the F1 North Lobby wall (>=10mm clear -> ZERO SAT!)
    for sx in (-1, 1):
        wa, wb = (1.22, 6.02) if sx > 0 else (-6.02, -1.22)
        w_low_top = Z_F1 + 0.56 if sx > 0 else Z_F1 + 0.18
        bm_int.add_box_frame(uv_to_world, wa, wb, -0.468, -0.436, Z_F1 + 0.012, w_low_top, mats["oak_dark"])
        for pa, pb in ([(1.22, 3.48), (5.38, 6.02)] if sx > 0 else [(-3.48, -1.22), (-6.02, -5.42)]):
            bm_int.add_box_frame(uv_to_world, pa, pb, -0.468, -0.436, w_low_top + 0.012, Z_F1 + 1.12, mats["oak_dark"])
            bm_int.add_box_frame(uv_to_world, pa - 0.01, pb + 0.01, -0.515, -0.436, Z_F1 + 1.132, Z_F1 + 1.20, mats["oak_dark"])
            n_pan = max(1, int((pb - pa) / 0.65))
            for pi in range(n_pan + 1):
                px = pa + (pb - pa) * pi / n_pan
                bm_int.add_box_frame(uv_to_world, max(pa, px - 0.035), min(pb, px + 0.035), -0.498, -0.478, Z_F1 + 0.160, Z_F1 + 1.11, mats["oak_dark"])
        bm_int.add_box_frame(uv_to_world, wa, wb, -0.508, -0.478, Z_F1 + 0.012, Z_F1 + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(uv_to_world, -6.20, -5.35, -8.40, -4.60, Z_F1 + 0.01, Z_F1_CEIL - 0.055, mats["plaster"])
    bm_int.add_box_frame(uv_to_world, -5.335, -5.305, -8.38, -7.86, Z_F1 + 0.012, Z_F1 + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(uv_to_world, -5.335, -5.305, -5.14, -4.62, Z_F1 + 0.012, Z_F1 + 0.145, mats["oak_dark"])
    # Continuous Lobby baseboard along angled flanking transition walls & Study Hall/Parlor outer walls (following exact step-out!)
    bm_int.add_box_frame(_wtw, 3.08, 12.68, 6.01, 6.045, Z_F1 + 0.012, Z_F1 + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(_wtw, 12.88, 18.50, 6.34, 6.375, Z_F1 + 0.012, Z_F1 + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(_wtw, 18.50, 18.535, -2.14, 6.00, Z_F1 + 0.012, Z_F1 + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(_wtw, 3.10, 3.55, -2.168, -2.14, Z_F1 + 0.012, Z_F1 + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(_wtw, 7.85, 8.18, -2.168, -2.14, Z_F1 + 0.012, Z_F1 + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(_wtw, 10.12, 10.55, -2.168, -2.14, Z_F1 + 0.012, Z_F1 + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(_etw, 3.08, 12.68, 6.01, 6.045, Z_F1 + 0.012, Z_F1 + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(_etw, 12.88, 13.80, 6.57, 6.605, Z_F1 + 0.012, Z_F1 + 0.145, mats["oak_dark"])
    add_fireplace(bm_trim, bm_furn, lambda a, n, z: uv_to_world(n, a, z),
                  -6.50, -5.35, +1.0, Z_F1, mats, with_art=True, art_key="art_lobby")

    rp0, rp1, rp2, rp3 = (uv_to_world(-2.4, -9.2, Z_F1 + 0.010), uv_to_world(2.4, -9.2, Z_F1 + 0.010),
                          uv_to_world(2.4, -4.0, Z_F1 + 0.010), uv_to_world(-2.4, -4.0, Z_F1 + 0.010))
    bm_furn.add_uv_panel(rp0, rp1, rp2, rp3, mats["rug_tex"])
    add_sofa(bm_furn, uv_to_world, 0.0, -4.55, 2.25, 0.92, -1.0, Z_F1, mats["oxblood"], mats)
    add_sofa(bm_furn, uv_to_world, 0.0, -8.65, 2.25, 0.92, +1.0, Z_F1, mats["oxblood"], mats)
    bm_furn.add_beveled_box(uv_to_world, -0.82, 0.82, -7.05, -6.15, Z_F1 + 0.42, Z_F1 + 0.48, 0.012, mats["oak_dark"])
    for lx in (-0.70, 0.70):
        for ly in (-6.95, -6.25):
            bm_furn.add_box_frame(uv_to_world, lx - 0.04, lx + 0.04, ly - 0.04, ly + 0.04, Z_F1 + 0.022, Z_F1 + 0.410, mats["oak_dark"])
    bm_furn.add_box_frame(uv_to_world, 3.85, 4.95, -5.85, -3.65, Z_F1 + 0.012, Z_F1 + 1.06, mats["oak_dark"])
    bm_furn.add_box_frame(uv_to_world, 3.78, 5.02, -5.92, -3.58, Z_F1 + 1.072, Z_F1 + 1.13, mats["limestone"])
    add_banker_lamp(bm_furn, uv_to_world, 4.35, -4.15, Z_F1 + 1.13, mats)
    bm_furn.add_box_frame(uv_to_world, 4.18, 4.56, -5.25, -4.80, Z_F1 + 1.142, Z_F1 + 1.18, mats["oxblood"])
    add_bookcase(bm_furn, uv_to_world, -2.56, -1.16, -12.82, -12.42, Z_F1 + 0.01, Z_F1 + 2.35, mats)
    add_bookcase(bm_furn, uv_to_world, 1.16, 2.56, -12.82, -12.42, Z_F1 + 0.01, Z_F1 + 2.35, mats)

    # B. 1F WEST WING — COLONNADED STUDY HALL (s=3..18.5) + COURTYARD HALL OFFICE & MAILROOM + OUTER SUITES (s=18.6..33.6)
    bm_int.add_box_frame(_wtw, 3.05, 8.20, -2.42, -2.18, Z_F1 + 0.012, Z_F1_CEIL - 0.055, mats["plaster"])
    bm_int.add_box_frame(_wtw, 10.10, 18.50, -2.42, -2.18, Z_F1 + 0.012, Z_F1_CEIL - 0.055, mats["plaster"])
    bm_int.add_box_frame(_wtw, 18.55, 18.78, -2.17, 6.02, Z_F1 + 0.012, Z_F1_CEIL - 0.055, mats["plaster"])
    # Distinct Walter Scholer 1937 Architectural Ink Elevation Drawing on Study Hall far wall!
    add_framed_art(bm_furn, lambda a, n, z: _wtw(n, a, z), 2.30, 18.54, -1.0, Z_F1 + 1.54, Z_F1 + 2.62, 0.72, mats["art_study"], mats)
    for sc in [4.2, 7.6, 11.0, 14.4, 17.4]:
        bm_int.add_box_frame(_wtw, sc - 0.24, sc + 0.24, 0.30, 0.78, Z_F1 + 0.012, Z_F1 + 0.42, mats["limestone"])
        bm_int.add_box_frame(_wtw, sc - 0.19, sc + 0.19, 0.35, 0.73, Z_F1 + 0.432, Z_F1_CEIL - 0.54, mats["oak_dark"])
        bm_int.add_box_frame(_wtw, sc - 0.26, sc + 0.26, 0.28, 0.80, Z_F1_CEIL - 0.528, Z_F1_CEIL - 0.425, mats["oak_dark"])
        bm_int.add_box_frame(_wtw, sc - 0.14, sc + 0.14, -2.14, 6.00, Z_F1_CEIL - 0.215, Z_F1_CEIL - 0.055, mats["oak_dark"])
    bm_int.add_box_frame(_wtw, 3.10, 18.50, 0.38, 0.70, Z_F1_CEIL - 0.412, Z_F1_CEIL - 0.23, mats["oak_dark"])
    add_bookcase(bm_furn, _wtw, 3.60, 7.80, -2.16, -1.72, Z_F1 + 0.01, Z_F1 + 2.45, mats)
    add_bookcase(bm_furn, _wtw, 10.60, 14.80, -2.16, -1.72, Z_F1 + 0.01, Z_F1 + 2.45, mats)
    add_bookcase(bm_furn, _wtw, 15.10, 18.20, -2.16, -1.72, Z_F1 + 0.01, Z_F1 + 2.45, mats)
    for sc in [5.4, 9.2, 13.0, 16.4]:
        add_study_table_set(bm_furn, _wtw, sc, 3.35, 2.50, 1.15, Z_F1, mats, with_lamps=True)
    add_sofa(bm_furn, _wtw, -0.75, 5.75, 0.92, 0.86, -1.0, Z_F1, mats["oxblood"], mats)
    add_sofa(bm_furn, _wtw, 0.85, 5.75, 0.92, 0.86, -1.0, Z_F1, mats["oxblood"], mats)
    # 1F West Courtyard Side (s=3.4..18.5, t=-6.0..-2.45): Hall Director Office + Brass Mailroom + Study Alcove!
    bm_int.add_box_frame(_wtw, 10.2, 10.38, -5.96, -2.44, Z_F1 + 0.012, Z_F1_CEIL - 0.055, mats["plaster"])
    bm_int.add_box_frame(_wtw, 15.2, 15.38, -5.96, -2.44, Z_F1 + 0.012, Z_F1_CEIL - 0.055, mats["plaster"])
    add_dorm_desk(bm_furn, _wtw, 6.2, -4.4, +1.0, Z_F1, mats)
    add_bookcase(bm_furn, _wtw, 4.2, 8.4, -5.92, -5.50, Z_F1 + 0.012, Z_F1 + 2.25, mats)
    # Brass resident mailbox bank + mail sorting counter (s=10.6..15.0)
    bm_fix.add_box_frame(_wtw, 11.2, 14.6, -2.78, -2.46, Z_F1 + 0.80, Z_F1 + 2.15, mats["brass"])
    bm_furn.add_box_frame(_wtw, 11.2, 14.6, -5.10, -4.35, Z_F1 + 0.012, Z_F1 + 0.88, mats["oak_warm"])
    add_study_table_set(bm_furn, _wtw, 17.0, -4.2, 1.80, 0.95, Z_F1, mats, with_lamps=True)

    # C. 1F EAST WING — HISTORIC TUDOR PARLOR (s=3..18.5) + COURTYARD RA OFFICE/STUDY + OUTER SUITES (s=18.6..33.6)
    bm_int.add_box_frame(_etw, 3.08, 8.20, -2.42, -2.18, Z_F1 + 0.012, Z_F1_CEIL - 0.055, mats["plaster"])
    bm_int.add_box_frame(_etw, 10.10, 18.52, -2.42, -2.18, Z_F1 + 0.012, Z_F1_CEIL - 0.055, mats["plaster"])
    bm_int.add_box_frame(_etw, 18.54, 18.78, -2.42, 6.02, Z_F1 + 0.012, Z_F1_CEIL - 0.055, mats["plaster"])
    # Structural dark-oak archway lintel beam spanning cleanly between the two East Parlor walls (ZERO floating beam in int_07, ZERO SAT!)
    bm_int.add_box_frame(_etw, 8.215, 10.085, -2.44, -2.16, Z_F1_CEIL - 0.42, Z_F1_CEIL - 0.232, mats["oak_dark"])
    # Continuous dark-oak baseboards along East Parlor walls (trimmed cleanly around piano & bookcase!)
    bm_int.add_box_frame(_etw, 3.10, 4.60, -2.168, -2.14, Z_F1 + 0.012, Z_F1 + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(_etw, 6.30, 8.18, -2.168, -2.14, Z_F1 + 0.012, Z_F1 + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(_etw, 10.12, 10.55, -2.168, -2.14, Z_F1 + 0.012, Z_F1 + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(_etw, 14.45, 18.48, -2.168, -2.14, Z_F1 + 0.012, Z_F1 + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(_etw, 18.50, 18.528, -2.14, 0.65, Z_F1 + 0.012, Z_F1 + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(_etw, 18.50, 18.528, 3.55, 6.00, Z_F1 + 0.012, Z_F1 + 0.145, mats["oak_dark"])
    for sc in [5.0, 9.0, 13.0, 17.0]:
        bm_int.add_box_frame(_etw, sc - 0.13, sc + 0.13, -2.14, 6.00, Z_F1_CEIL - 0.22, Z_F1_CEIL - 0.055, mats["oak_dark"])
    # Distinct Wabash Valley Autumn Landscape over East Parlor Fireplace!
    add_fireplace(bm_trim, bm_furn, lambda a, n, z: _etw(n, a, z), 2.10, 18.53, -1.0, Z_F1, mats, with_art=True, art_key="art_parlor")
    for sc in [7.2, 13.8]:
        q0, q1, q2, q3 = (_etw(sc - 2.3, -0.3, Z_F1 + 0.010), _etw(sc + 2.3, -0.3, Z_F1 + 0.010),
                          _etw(sc + 2.3, 4.3, Z_F1 + 0.010), _etw(sc - 2.3, 4.3, Z_F1 + 0.010))
        bm_furn.add_uv_panel(q0, q1, q2, q3, mats["rug_parlor"])
    add_sofa(bm_furn, _etw, 13.8, 0.35, 2.25, 0.92, +1.0, Z_F1, mats["oxblood"], mats)
    add_sofa(bm_furn, _etw, 13.8, 3.85, 2.25, 0.92, -1.0, Z_F1, mats["green_fabric"], mats)
    bm_furn.add_beveled_box(_etw, 13.0, 14.6, 1.65, 2.55, Z_F1 + 0.42, Z_F1 + 0.48, 0.012, mats["oak_dark"])
    for lx in (13.12, 14.48):
        for ly in (1.76, 2.44):
            bm_furn.add_box_frame(_etw, lx - 0.04, lx + 0.04, ly - 0.04, ly + 0.04, Z_F1 + 0.022, Z_F1 + 0.410, mats["oak_dark"])
    # Upright Tudor Dark-Oak Piano (white & black sharp keys, 3 brass pedals, music rack & 4-legged bench)
    bm_furn.add_box_frame(_etw, 4.65, 6.25, -2.12, -1.64, Z_F1 + 0.012, Z_F1 + 1.32, mats["oak_dark"])
    bm_furn.add_box_frame(_etw, 4.72, 6.18, -1.63, -1.32, Z_F1 + 0.68, Z_F1 + 0.78, mats["oak_dark"])
    bm_furn.add_box_frame(_etw, 4.80, 6.10, -1.62, -1.36, Z_F1 + 0.79, Z_F1 + 0.825, mats["linen"])
    for ki in range(14):
        if ki % 7 in (2, 6):
            continue
        kx = 4.86 + ki * 0.084
        bm_furn.add_box_frame(_etw, kx, kx + 0.036, -1.60, -1.46, Z_F1 + 0.835, Z_F1 + 0.858, mats["bronze"])
    for px in (5.34, 5.45, 5.56):
        bm_furn.add_box_frame(_etw, px - 0.018, px + 0.018, -1.62, -1.52, Z_F1 + 0.06, Z_F1 + 0.10, mats["brass"])
    bm_furn.add_box_frame(_etw, 5.05, 5.85, -1.12, -0.76, Z_F1 + 0.44, Z_F1 + 0.50, mats["oak_dark"])
    for lx in (5.12, 5.78):
        for ly in (-1.06, -0.82):
            bm_furn.add_box_frame(_etw, lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, Z_F1 + 0.012, Z_F1 + 0.430, mats["oak_dark"])
    add_bookcase(bm_furn, _etw, 10.60, 14.40, -2.16, -1.72, Z_F1 + 0.012, Z_F1 + 2.40, mats)
    # 1F East Courtyard Side (s=3.4..18.5, t=-6.0..-2.45): RA Duty Office + Quiet Study Lounge!
    bm_int.add_box_frame(_etw, 10.2, 10.38, -5.96, -2.44, Z_F1 + 0.012, Z_F1_CEIL - 0.055, mats["plaster"])
    add_dorm_desk(bm_furn, _etw, 6.2, -4.4, +1.0, Z_F1, mats)
    add_sofa(bm_furn, _etw, 14.0, -4.8, 2.0, 0.88, +1.0, Z_F1, mats["green_fabric"], mats)
    add_study_table_set(bm_furn, _etw, 14.0, -3.2, 2.0, 0.95, Z_F1, mats, with_lamps=True)

    # D. 1F OUTER WING TIPS ON BOTH WINGS (s = 18.8 .. 33.6 -> ZERO empty F01 shells in plan_01!)
    for side in (-1, 1):
        def _f1tw(a, n, z, _s=side):
            return wing_to_world(_s, a, n, z)
        # Double-loaded corridor walls & oak baseboards from s=18.8 to s=33.6
        bm_int.add_box_frame(_f1tw, 18.85, 33.65, 1.02, 1.15, Z_F1 + 0.012, Z_F1_CEIL - 0.055, mats["plaster"])
        bm_int.add_box_frame(_f1tw, 26.26, 33.65, -1.15, -1.02, Z_F1 + 0.012, Z_F1_CEIL - 0.055, mats["plaster"])
        bm_int.add_box_frame(_f1tw, 18.85, 33.65, 0.985, 1.01, Z_F1 + 0.012, Z_F1 + 0.14, mats["oak_dark"])
        bm_int.add_box_frame(_f1tw, 26.26, 33.65, -1.01, -0.985, Z_F1 + 0.012, Z_F1 + 0.14, mats["oak_dark"])
        # Transverse room dividing walls at s=25.4 & s=29.8
        for s_div in (25.4, 29.8):
            bm_int.add_box_frame(_f1tw, s_div - 0.09, s_div + 0.09, 1.18, 5.96 if s_div < 29.0 else 5.12, Z_F1 + 0.012, Z_F1_CEIL - 0.055, mats["plaster"])
            if s_div > 26.0:
                bm_int.add_box_frame(_f1tw, s_div - 0.09, s_div + 0.09, -5.12, -1.18, Z_F1 + 0.012, Z_F1_CEIL - 0.055, mats["plaster"])
        # Furnish 1F Outer Wing Rooms (s=18.8..25.4 +t: West 1F Bath / East 1F Guest Lounge; s=25.4..33.6: 4 Furnished 1F Resident Suites!)
        if side == -1:
            add_community_bath_suite(bm_fix, bm_int, _f1tw, 19.0, Z_F1, Z_F1_CEIL, mats)
        else:
            # 1F SE Guest Parlor & Kitchenette Lounge (cleanly separated from bookcase -> ZERO SAT!)
            add_sofa(bm_furn, _f1tw, 22.0, 2.30, 2.2, 0.90, +1.0, Z_F1, mats["oxblood"], mats)
            add_study_table_set(bm_furn, _f1tw, 22.0, 4.4, 2.2, 1.05, Z_F1, mats, with_lamps=True)
            add_bookcase(bm_furn, _f1tw, 19.2, 21.8, 1.18, 1.56, Z_F1 + 0.012, Z_F1 + 2.25, mats)
        for sa, sb in [(26.28, 29.75), (29.92, 33.6)]:
            add_dorm_bed(bm_furn, _f1tw, sa + 0.35, 3.60, True, Z_F1, mats["duvet_navy"], mats)
            add_dorm_desk(bm_furn, _f1tw, sb - 1.25, 1.65, +1.0, Z_F1, mats)
            add_wardrobe(bm_furn, _f1tw, sa + 0.30, sa + 1.25, 1.24, 1.80, +1.0, Z_F1, mats)
            add_dorm_bed(bm_furn, _f1tw, sa + 0.35, -4.60, True, Z_F1, mats["duvet_burgundy"], mats)
            add_dorm_desk(bm_furn, _f1tw, sb - 1.25, -1.65, -1.0, Z_F1, mats)
            add_wardrobe(bm_furn, _f1tw, sa + 0.30, sa + 1.25, -1.80, -1.24, -1.0, Z_F1, mats)

    # -------------------------------------------------------------------------
    # 3. 2nd & 3rd FLOORS (Z_F2=4.85m, Z_F3=7.92m) — 100% FURNISHED & LIT END-TO-END!
    # -------------------------------------------------------------------------
    for fl_idx, (zf, zc) in enumerate([(Z_F2, Z_F2_CEIL), (Z_F3, Z_F3_CEIL)]):
        # A. Central Oriel Study Lounge (U = -6..+6, V = -8.2..-0.5) + continuous oak baseboards!
        bm_int.add_box_frame(uv_to_world, -5.80, -1.35, -8.35, -8.15, zf + 0.012, zc - 0.055, mats["plaster"])
        bm_int.add_box_frame(uv_to_world, 1.35, 5.80, -8.35, -8.15, zf + 0.012, zc - 0.055, mats["plaster"])
        bm_int.add_box_frame(uv_to_world, -6.02, 6.02, -0.465, -0.435, zf + 0.012, zf + 0.145, mats["oak_dark"])
        o0, o1, o2, o3 = (uv_to_world(-2.8, -6.8, zf + 0.010), uv_to_world(2.8, -6.8, zf + 0.010),
                          uv_to_world(2.8, -2.2, zf + 0.010), uv_to_world(-2.8, -2.2, zf + 0.010))
        bm_furn.add_uv_panel(o0, o1, o2, o3, mats["rug_parlor"])
        add_study_table_set(bm_furn, uv_to_world, 0.0, -4.50, 2.60, 1.15, zf, mats, with_lamps=True)
        add_sofa(bm_furn, uv_to_world, -4.25, -4.50, 1.05, 0.90, +1.0, zf, mats["oxblood"], mats)
        add_sofa(bm_furn, uv_to_world, 4.25, -4.50, 1.05, 0.90, -1.0, zf, mats["green_fabric"], mats)
        # Oriel window cushion bench STRICTLY inside bay (V=-0.34..0.36, resting on oriel floor -> ZERO exterior poke-through!)
        z_bench = (Z_F2 + 0.72) if fl_idx == 0 else (Z_F3 + 0.03)
        bm_furn.add_box_frame(uv_to_world, -1.10, 1.10, -0.34, 0.36, z_bench, z_bench + 0.34, mats["oak_dark"])
        bm_furn.add_beveled_box(uv_to_world, -1.05, 1.05, -0.30, 0.32, z_bench + 0.352, z_bench + 0.44, 0.025, mats["oxblood"])
        add_bookcase(bm_furn, uv_to_world, -5.40, -1.80, -8.13, -7.75, zf + 0.012, zf + 2.20, mats)
        add_bookcase(bm_furn, uv_to_world, 1.80, 5.40, -8.13, -7.75, zf + 0.012, zf + 2.20, mats)

        # B. Double-Loaded Chevron Residential Corridors & 100% Furnished Student Rooms (ALL 6 pier-aligned bays s=4.35..33.6!)
        for side in (-1, 1):
            def _ftw(a, n, z, _s=side):
                return wing_to_world(_s, a, n, z)
            bm_int.add_box_frame(_ftw, 4.26, 4.44, 1.18, 5.90, zf + 0.012, zc - 0.055, mats["plaster"])
            bm_int.add_box_frame(_ftw, 4.26, 4.44, -5.90, -1.18, zf + 0.012, zc - 0.055, mats["plaster"])
            # Every transverse divider lands strictly on a solid exterior brick pier (ZERO partitions bisecting any window!)
            room_bays = [(4.35, 9.65), (9.65, 13.05), (13.05, 19.00), (19.00, 26.26), (26.26, 29.90), (29.90, 33.6)]
            for r_i, (sa, sb) in enumerate(room_bays):
                t_edge = 5.90 if sb <= 29.8 else 5.12
                if r_i < len(room_bays) - 1:
                    bm_int.add_box_frame(_ftw, sb - 0.09, sb + 0.09, 1.18, t_edge, zf + 0.012, zc - 0.055, mats["plaster"])
                    if r_i != 3:  # Stairwell wall at s=26.08..26.24 already encloses Bay 4 from t=-6.02 to t=-1.17!
                        bm_int.add_box_frame(_ftw, sb - 0.09, sb + 0.09, -t_edge, -1.18, zf + 0.012, zc - 0.055, mats["plaster"])
                for ct_s in (-1, 1):
                    if ct_s == -1 and r_i == 3:
                        continue  # Symmetric West & East Stairwell opening
                    # Move West Community Bath entry door cleanly to s=24.2 (strictly clear of vanity at s=19.3..22.9!)
                    dc_s = (sa + 5.20) if (side == -1 and ct_s == 1 and r_i == 3) else (sa + 1.25)
                    t0, t1 = (1.02, 1.15) if ct_s > 0 else (-1.15, -1.02)
                    bm_int.add_box_frame(_ftw, sa + 0.04, dc_s - 0.49, t0, t1, zf + 0.012, zc - 0.055, mats["plaster"])
                    bm_int.add_box_frame(_ftw, dc_s + 0.49, sb - 0.11, t0, t1, zf + 0.012, zc - 0.055, mats["plaster"])
                    bm_int.add_box_frame(_ftw, dc_s - 0.475, dc_s + 0.475, t0, t1, zf + 2.14, zc - 0.055, mats["plaster"])
                    # Continuous corridor dark-oak baseboards flanking every doorway!
                    bb0, bb1 = (0.985, 1.01) if ct_s > 0 else (-1.01, -0.985)
                    bm_int.add_box_frame(_ftw, sa + 0.05, dc_s - 0.57, bb0, bb1, zf + 0.012, zf + 0.14, mats["oak_dark"])
                    bm_int.add_box_frame(_ftw, dc_s + 0.57, sb - 0.12, bb0, bb1, zf + 0.012, zf + 0.14, mats["oak_dark"])
                    # Continuous interior bedroom oak baseboards along room-side partition wall!
                    rbb0, rbb1 = (1.16, 1.185) if ct_s > 0 else (-1.185, -1.16)
                    if not (side == -1 and ct_s == 1 and r_i == 3):
                        bm_int.add_box_frame(_ftw, sa + 0.11, dc_s - 0.52, rbb0, rbb1, zf + 0.012, zf + 0.135, mats["oak_dark"])
                        bm_int.add_box_frame(_ftw, dc_s + 0.52, sb - 0.12, rbb0, rbb1, zf + 0.012, zf + 0.135, mats["oak_dark"])
                    # Cased door trim, brass lever & engraved numbered brass room plaque!
                    rm_pool = ["rm_201", "rm_202", "rm_204", "rm_206"] if fl_idx == 0 else ["rm_301", "rm_302", "rm_204", "rm_206"]
                    add_cased_door(bm_fix, _ftw, dc_s, t0, t1, -ct_s, zf, mats, closed=(r_i > 0),
                                   plaque_key=rm_pool[(r_i * 2 + (0 if ct_s > 0 else 1)) % len(rm_pool)])

                # Furnish 100% of ALL outer rooms (+t, except West r_i==3 Community Bath)
                if not (side == -1 and r_i == 3):
                    span = sb - sa
                    # Interior oak baseboards along transverse room dividing walls AND exterior wall (+t)!
                    bm_int.add_box_frame(_ftw, sa + 0.10, sa + 0.125, 1.20, t_edge - 0.06, zf + 0.012, zf + 0.135, mats["oak_dark"])
                    bm_int.add_box_frame(_ftw, sb - 0.125, sb - 0.10, 1.20, t_edge - 0.06, zf + 0.012, zf + 0.135, mats["oak_dark"])
                    bm_int.add_box_frame(_ftw, sa + 0.13, sb - 0.13, 5.995 if sb <= 29.8 else 5.16, 6.025 if sb <= 29.8 else 5.19, zf + 0.012, zf + 0.135, mats["oak_dark"])
                    if span >= 4.8:
                        add_dorm_bed(bm_furn, _ftw, sa + 0.35, 3.85, True, zf, mats["duvet_navy"], mats)
                        add_dorm_bed(bm_furn, _ftw, sb - 2.38, 3.85, True, zf, mats["duvet_burgundy"], mats)
                        add_dorm_desk(bm_furn, _ftw, sa + 1.35, 1.65, +1.0, zf, mats)
                        add_dorm_desk(bm_furn, _ftw, sb - 1.35, 1.65, +1.0, zf, mats)
                        dm = 0.5 * (sa + sb)
                        bm_furn.add_box_frame(_ftw, dm - 0.42, dm + 0.42, 5.15, 5.68, zf + 0.012, zf + 0.90, mats["oak_warm"])
                        bm_furn.add_beveled_box(_ftw, dm - 0.45, dm + 0.45, 5.12, 5.71, zf + 0.912, zf + 0.955, 0.012, mats["oak_dark"])
                        for dr_z in (0.18, 0.40, 0.62, 0.80):
                            bm_furn.add_box_frame(_ftw, dm - 0.16, dm + 0.16, 5.118, 5.138, zf + dr_z, zf + dr_z + 0.022, mats["brass"])
                        add_wardrobe(bm_furn, _ftw, dm - 0.45, dm + 0.45, 1.22, 1.78, +1.0, zf, mats)
                        # Soft oatmeal-navy woven dorm area rug (distinct from Lobby/Parlor!)
                        r0, r1 = _ftw(sa + 1.0, 2.35, zf + 0.010), _ftw(sb - 1.0, 2.35, zf + 0.010)
                        r2, r3 = _ftw(sb - 1.0, 3.65, zf + 0.010), _ftw(sa + 1.0, 3.65, zf + 0.010)
                        bm_furn.add_uv_panel(r0, r1, r2, r3, mats["rug_dorm"])
                        add_framed_art(bm_furn, lambda a, n, z, _f=_ftw: _f(n, a, z), 3.20, sa + 0.10, +1.0, zf + 1.32, zf + 2.02, 0.28, mats["art_dorm"], mats)
                        add_framed_art(bm_furn, lambda a, n, z, _f=_ftw: _f(n, a, z), 3.10, sb - 0.10, -1.0, zf + 1.36, zf + 2.04, 0.34, mats["art_study"], mats)
                        if r_i == 0:
                            add_window_curtains(bm_furn, _ftw, 5.02, 6.58, 6.06, -1.0, zf + 0.68, zf + 2.42, mats)
                            add_window_curtains(bm_furn, _ftw, 7.52, 9.08, 6.06, -1.0, zf + 0.68, zf + 2.42, mats)
                    else:
                        add_dorm_bed(bm_furn, _ftw, sa + 0.35, 3.45, True, zf, mats["duvet_navy"], mats)
                        add_dorm_desk(bm_furn, _ftw, sb - 1.15, 1.65, +1.0, zf, mats)
                        add_wardrobe(bm_furn, _ftw, sa + 0.30, sa + 1.18, 1.22, 1.78, +1.0, zf, mats)
                        add_framed_art(bm_furn, lambda a, n, z, _f=_ftw: _f(n, a, z), 3.00, sa + 0.10, +1.0, zf + 1.32, zf + 2.02, 0.28, mats["art_dorm"], mats)

                # Furnish 100% of ALL courtyard rooms (-t, except r_i==3 Stairwells!) — enriched layout visible in int_10!
                if r_i != 3:
                    bm_int.add_box_frame(_ftw, sa + 0.10, sa + 0.125, -t_edge + 0.06, -1.20, zf + 0.012, zf + 0.135, mats["oak_dark"])
                    bm_int.add_box_frame(_ftw, sb - 0.125, sb - 0.10, -t_edge + 0.06, -1.20, zf + 0.012, zf + 0.135, mats["oak_dark"])
                    bm_int.add_box_frame(_ftw, sa + 0.13, sb - 0.13, -6.025 if sb <= 29.8 else -5.19, -5.995 if sb <= 29.8 else -5.16, zf + 0.012, zf + 0.135, mats["oak_dark"])
                    t_bed = -5.40 if sb <= 29.8 else -4.65
                    add_dorm_bed(bm_furn, _ftw, sa + 0.40, t_bed, True, zf,
                                 mats["duvet_burgundy"] if (r_i + fl_idx) % 2 == 0 else mats["duvet_navy"], mats)
                    # Put student desk + laptop + lamp + chair along far wall (clearly visible in int_10!) + bedside nightstand & wardrobe!
                    if span >= 4.8 and r_i == 0:
                        add_dorm_desk(bm_furn, _ftw, sb - 1.55, -5.50, +1.0, zf, mats)
                        add_wardrobe(bm_furn, _ftw, sa + 0.20, sa + 1.08, -3.95, -3.35, +1.0, zf, mats)
                        bm_furn.add_box_frame(_ftw, sa + 2.58, sa + 3.08, -5.85, -5.38, zf + 0.012, zf + 0.56, mats["oak_warm"])
                        add_banker_lamp(bm_furn, _ftw, sa + 2.83, -5.62, zf + 0.56, mats)
                        add_window_curtains(bm_furn, _ftw, 4.62, 6.18, -6.06, +1.0, zf + 0.68, zf + 2.42, mats)
                        add_window_curtains(bm_furn, _ftw, 7.82, 9.38, -6.06, +1.0, zf + 0.68, zf + 2.42, mats)
                    else:
                        add_dorm_desk(bm_furn, _ftw, sb - 1.25, -1.65, -1.0, zf, mats)
                        add_wardrobe(bm_furn, _ftw, sa + 0.35, sa + 1.22, -1.78, -1.22, -1.0, zf, mats)
                    r_sa = (sa + 1.18) if (span >= 4.8 and r_i == 0) else (sa + 0.85)
                    r0, r1 = _ftw(r_sa, -3.55, zf + 0.010), _ftw(sb - 0.85, -3.55, zf + 0.010)
                    r2, r3 = _ftw(sb - 0.85, -2.35, zf + 0.010), _ftw(r_sa, -2.35, zf + 0.010)
                    bm_furn.add_uv_panel(r0, r1, r2, r3, mats["rug_dorm"])
                    add_framed_art(bm_furn, lambda a, n, z, _f=_ftw: _f(n, a, z), -2.55, sa + 0.10, +1.0, zf + 1.32, zf + 2.02, 0.28, mats["art_dorm"], mats)

            # C. Upgraded 2F/3F Community Bath Suite (West Wing, s = 19.0 .. 25.4, t = 1.18 .. 5.92!)
            if side == -1:
                add_community_bath_suite(bm_fix, bm_int, _ftw, 19.0, zf, zc, mats)

    # -------------------------------------------------------------------------
    # 4. 4th FLOOR (Z_F4 = 11.00m) — WATERTIGHT ATTIC DORMER QUIET LOUNGE & SUITES
    #    (ZERO slate roof tents or brick intrusions inside 4F!)
    # -------------------------------------------------------------------------
    # Smooth cream-plaster chimney breast chase inside 4F NE corner (replacing exposed raw brick!)
    bm_int.add_box_frame(uv_to_world, 4.45, 6.10, -3.55, -2.15, Z_F4 + 0.012, 13.50, mats["plaster"])
    add_study_table_set(bm_furn, uv_to_world, 0.0, -5.80, 2.40, 1.10, Z_F4, mats, with_lamps=True)
    add_bookcase(bm_furn, uv_to_world, -3.80, -1.20, -1.85, -2.20, Z_F4 + 0.012, Z_F4 + 2.15, mats)
    add_bookcase(bm_furn, uv_to_world, 1.20, 3.80, -1.85, -2.20, Z_F4 + 0.012, Z_F4 + 2.15, mats)
    for side in (-1, 1):
        def _f4tw(a, n, z, _s=side):
            return wing_to_world(_s, a, n, z)
        # Clean full-length plaster knee walls strictly inside sloped roof + continuous oak baseboards!
        bm_int.add_box_frame(_f4tw, 3.08, 33.68, 3.84, 3.98, Z_F4 + 0.012, 12.40, mats["plaster"])
        bm_int.add_box_frame(_f4tw, 3.08, 20.04, -3.98, -3.84, Z_F4 + 0.012, 12.40, mats["plaster"])
        bm_int.add_box_frame(_f4tw, 26.28, 33.68, -3.98, -3.84, Z_F4 + 0.012, 12.40, mats["plaster"])
        bm_int.add_box_frame(_f4tw, 3.10, 33.66, 3.805, 3.828, Z_F4 + 0.012, Z_F4 + 0.14, mats["oak_dark"])
        bm_int.add_box_frame(_f4tw, 3.10, 20.02, -3.828, -3.805, Z_F4 + 0.012, Z_F4 + 0.14, mats["oak_dark"])
        bm_int.add_box_frame(_f4tw, 26.30, 33.66, -3.828, -3.805, Z_F4 + 0.012, Z_F4 + 0.14, mats["oak_dark"])
        # Partitioned 4F Attic Wing Study Suites — SLOPED-TOP TRAPEZOIDS strictly INSIDE 46.2-deg slate roof + cased oak archway trim!
        for s_div in (11.2, 19.6, 26.3):
            # Dark-oak cased passage trim framing the central 4F corridor archway (cleanly separated posts & header -> ZERO SAT!)
            bm_fix.add_box_frame(_f4tw, s_div - 0.095, s_div + 0.095, -1.085, -1.01, Z_F4 + 0.012, 13.368, mats["oak_dark"])
            bm_fix.add_box_frame(_f4tw, s_div - 0.095, s_div + 0.095, 1.01, 1.085, Z_F4 + 0.012, 13.368, mats["oak_dark"])
            bm_fix.add_box_frame(_f4tw, s_div - 0.095, s_div + 0.095, -1.085, 1.085, 13.382, 13.48, mats["oak_dark"])
            for sgn_t in (-1, 1):
                if s_div == 26.3 and sgn_t == -1:
                    continue
                # Trapezoid profile in (t, z): inner edge t=1.10 (z=11.012..13.48), roof break t=2.34 (z=13.48), knee edge t=3.78 (25mm clear of baseboard!)
                t_a, t_b, t_c = sgn_t * 1.10, sgn_t * 2.34, sgn_t * 3.78
                prof = [(t_a, Z_F4 + 0.012), (t_c, Z_F4 + 0.012), (t_c, 12.36), (t_b, 13.48), (t_a, 13.48)]
                s0_p, s1_p = s_div - 0.075, s_div + 0.075
                f0 = [_f4tw(s0_p, pt, pz) for pt, pz in prof]
                f1 = [_f4tw(s1_p, pt, pz) for pt, pz in prof]
                bm_int.add_face(f0, mats["plaster"])
                bm_int.add_face(list(reversed(f1)), mats["plaster"])
                for ki in range(len(prof)):
                    kj = (ki + 1) % len(prof)
                    bm_int.add_face([f0[ki], f0[kj], f1[kj], f1[ki]], mats["plaster"])
            # Grounded baseboards along 4F transverse partitions + woven flatweave dorm rug in each 4F attic suite!
            for sgn_bb in (-1, 1):
                if s_div == 26.3 and sgn_bb == -1:
                    continue
                ta_bb, tb_bb = (1.12, 3.76) if sgn_bb > 0 else (-3.76, -1.12)
                bm_int.add_box_frame(_f4tw, s_div - 0.112, s_div - 0.088, ta_bb, tb_bb, Z_F4 + 0.012, Z_F4 + 0.14, mats["oak_dark"])
                bm_int.add_box_frame(_f4tw, s_div + 0.088, s_div + 0.112, ta_bb, tb_bb, Z_F4 + 0.012, Z_F4 + 0.14, mats["oak_dark"])
        for sc in [7.4, 15.2, 29.8]:
            add_dorm_desk(bm_furn, _f4tw, sc, -2.95, +1.0, Z_F4, mats)
            add_dorm_bed(bm_furn, _f4tw, sc - 1.0, 2.30, True, Z_F4, mats["duvet_navy"], mats)
            add_bookcase(bm_furn, _f4tw, sc - 1.1, sc + 1.1, 3.42, 3.78, Z_F4 + 0.012, Z_F4 + 1.32, mats)
            ar0, ar1 = _f4tw(sc - 1.6, -1.5, Z_F4 + 0.010), _f4tw(sc + 1.6, -1.5, Z_F4 + 0.010)
            ar2, ar3 = _f4tw(sc + 1.6, 1.5, Z_F4 + 0.010), _f4tw(sc - 1.6, 1.5, Z_F4 + 0.010)
            bm_furn.add_uv_panel(ar0, ar1, ar2, ar3, mats["rug_dorm"])
        # Outer cross-gable attic lounge opposite stairwell (s=21.2..24.8, +t)
        add_sofa(bm_furn, _f4tw, 22.8, 2.6, 1.9, 0.86, -1.0, Z_F4, mats["oxblood"], mats)
        add_study_table_set(bm_furn, _f4tw, 22.8, 0.2, 2.0, 0.95, Z_F4, mats, with_lamps=True)

    # -------------------------------------------------------------------------
    # 5. BASEMENT (Z_B_FL = -2.41m) — 100% PARTITIONED, FURNISHED & LIT!
    #    Central Windsor Tunnel Hub + Billiards Rec Lounge | West Laundry, TV Lounge,
    #    Music/Study Rooms & Trunk Storage | East Fitness Gym, Kitchenette Commons,
    #    Computer Lab & Boiler/Mechanical Room!
    # -------------------------------------------------------------------------
    # A. Central Brick-Trimmed Underground Windsor Tunnel Hub + Readable Sign + Oak Double Doors
    bm_int.add_box_frame(uv_to_world, -2.65, -1.35, -12.78, -12.10, Z_B_FL + 0.012, Z_B_FL + 2.43, mats["brick"])
    bm_int.add_box_frame(uv_to_world, 1.35, 2.65, -12.78, -12.10, Z_B_FL + 0.012, Z_B_FL + 2.43, mats["brick"])
    bm_int.add_box_frame(uv_to_world, -2.65, 2.65, -12.78, -12.10, Z_B_FL + 2.45, Z_B_CEIL - 0.055, mats["brick"])
    bm_fix.add_box_frame(uv_to_world, -1.32, 1.32, -12.08, -12.02, Z_B_FL + 2.52, Z_B_FL + 3.16, mats["bronze"])
    ts0, ts1 = uv_to_world(1.26, -12.005, Z_B_FL + 2.56), uv_to_world(-1.26, -12.005, Z_B_FL + 2.56)
    ts2, ts3 = uv_to_world(-1.26, -12.005, Z_B_FL + 3.12), uv_to_world(1.26, -12.005, Z_B_FL + 3.12)
    bm_fix.add_uv_panel(ts0, ts1, ts2, ts3, mats["tunnel_sign_tex"])
    bm_fix.add_box_frame(uv_to_world, -1.30, -0.02, -12.76, -12.66, Z_B_FL + 0.012, Z_B_FL + 2.40, mats["door_oak"])
    bm_fix.add_box_frame(uv_to_world, 0.02, 1.30, -12.76, -12.66, Z_B_FL + 0.012, Z_B_FL + 2.40, mats["door_oak"])
    for sx in (-1, 1):
        bm_fix.add_box_frame(uv_to_world, sx * 0.10 - 0.018, sx * 0.10 + 0.018, -12.64, -12.58, Z_B_FL + 0.95, Z_B_FL + 1.22, mats["brass"])

    # B. Upgraded Basement Billiards Table (raised oak bumper rails, 6 recessed dark pockets, racked 10-ball triangle + cue ball + cue stick!)
    bm_furn.add_box_frame(uv_to_world, -1.36, 1.36, -7.26, -5.74, Z_B_FL + 0.72, Z_B_FL + 0.84, mats["oak_dark"])
    bm_furn.add_box_frame(uv_to_world, -1.20, 1.20, -7.10, -5.90, Z_B_FL + 0.852, Z_B_FL + 0.878, mats["green_fabric"])
    # Raised oak bumper rails broken cleanly at the 6 dark recessed pockets!
    for py in (-7.24, -5.84):
        bm_furn.add_box_frame(uv_to_world, -1.16, -0.10, py, py + 0.10, Z_B_FL + 0.852, Z_B_FL + 0.925, mats["oak_dark"])
        bm_furn.add_box_frame(uv_to_world, 0.10, 1.16, py, py + 0.10, Z_B_FL + 0.852, Z_B_FL + 0.925, mats["oak_dark"])
    for px in (-1.34, 1.24):
        bm_furn.add_box_frame(uv_to_world, px, px + 0.10, -7.06, -5.94, Z_B_FL + 0.852, Z_B_FL + 0.925, mats["oak_dark"])
    # Recessed flush pockets strictly below rail height (NO raised protruding pegs!) + flush brass corner castings!
    for pkx, pky in [(-1.26, -7.16), (0.0, -7.19), (1.26, -7.16), (-1.26, -5.84), (0.0, -5.81), (1.26, -5.84)]:
        bm_furn.add_cylinder(uv_to_world(pkx, pky, Z_B_FL + 0.852), 0.062, Z_B_FL + 0.852, Z_B_FL + 0.876, 14, mats["screen_dark"])
        bm_furn.add_smooth_ring(uv_to_world(pkx, pky, Z_B_FL + 0.892), 0.064, 0.012, 16, 8, mats["brass"])
    # White cue ball + racked triangle of 10 colored billiard balls + oak cue stick resting on rail!
    bm_furn.add_dome(uv_to_world(-0.62, -6.50, Z_B_FL + 0.888), 0.030, 0.030, Z_B_FL + 0.888, 0.030, 8, 4, mats["linen"])
    ball_cols = [mats["brass"], mats["oxblood"], mats["duvet_navy"], mats["bronze"], mats["duvet_burgundy"],
                 mats["oak_warm"], mats["duvet_navy"], mats["oxblood"], mats["brass"], mats["duvet_burgundy"]]
    b_idx = 0
    for row in range(4):
        for col in range(row + 1):
            bu = 0.28 + row * 0.062
            bv = -6.50 + (col - 0.5 * row) * 0.068
            bm_furn.add_dome(uv_to_world(bu, bv, Z_B_FL + 0.888), 0.030, 0.030, Z_B_FL + 0.888, 0.030, 8, 4, ball_cols[b_idx % len(ball_cols)])
            b_idx += 1
    bm_furn.add_cyl_axis(uv_to_world(-1.10, -5.78, Z_B_FL + 0.945), uv_to_world(0.20, -5.78, Z_B_FL + 0.945), 0.012, 8, mats["oak_warm"])
    for lx in (-1.15, 1.15):
        for ly in (-7.05, -5.95):
            bm_furn.add_box_frame(uv_to_world, lx - 0.07, lx + 0.07, ly - 0.07, ly + 0.07, Z_B_FL + 0.012, Z_B_FL + 0.710, mats["oak_dark"])
    add_sofa(bm_furn, uv_to_world, -3.80, -3.20, 2.20, 0.90, -1.0, Z_B_FL, mats["oxblood"], mats)
    add_sofa(bm_furn, uv_to_world, 3.80, -3.20, 2.20, 0.90, -1.0, Z_B_FL, mats["duvet_navy"], mats)
    # Central snack bar counter + fridge
    bm_fix.add_box_frame(uv_to_world, -1.60, 1.60, -1.22, -0.52, Z_B_FL + 0.012, Z_B_FL + 0.90, mats["oak_warm"])
    bm_fix.add_box_frame(uv_to_world, -1.64, 1.64, -1.26, -0.50, Z_B_FL + 0.912, Z_B_FL + 0.96, mats["limestone"])
    bm_fix.add_box_frame(uv_to_world, 1.75, 2.65, -1.32, -0.54, Z_B_FL + 0.012, Z_B_FL + 1.95, mats["chrome"])

    # C. BASEMENT WEST WING (s = 3.6 .. 33.6): Corridor + Upgraded Laundry + TV Lounge + Music/Study Rooms + Trunk Storage!
    # Seal outer wall step at s=12.77 (t_mid=6.82) strictly between foundation wall segments -> ZERO SAT, ZERO corner slit!
    bm_int.add_box_frame(_wtw, 12.66, 12.82, 6.06, 6.42, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])
    # Contiguous double-loaded West basement corridor walls (t = +/-1.08) + sealed transverse room partitions (ZERO corner slits!)
    for sa_c, sb_c in [(3.6, 13.5), (13.5, 19.8), (19.8, 26.2), (26.2, 33.5)]:
        if sa_c != 3.6:
            t_outer_b = 6.38 if sa_c == 13.5 else (6.04 if sa_c < 29.0 else 5.20)
            bm_int.add_box_frame(_wtw, sa_c - 0.09, sa_c + 0.09, 1.16, t_outer_b, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])
            if sa_c not in (19.8, 26.2):
                bm_int.add_box_frame(_wtw, sa_c - 0.09, sa_c + 0.09, -6.04 if sa_c < 29.0 else -5.20, -1.16, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])
        for ct_s in (-1, 1):
            if ct_s == -1 and sa_c == 19.8:
                continue  # West basement stairwell entry
            t0, t1 = (1.02, 1.15) if ct_s > 0 else (-1.15, -1.02)
            dc_s = sa_c + 1.60
            bm_int.add_box_frame(_wtw, sa_c + 0.096, dc_s - 0.52, t0, t1, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])
            bm_int.add_box_frame(_wtw, dc_s + 0.52, sb_c - 0.096, t0, t1, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])
            bm_int.add_box_frame(_wtw, dc_s - 0.50, dc_s + 0.50, t0, t1, Z_B_FL + 2.16, Z_B_CEIL - 0.055, mats["plaster"])
            add_cased_door(bm_fix, _wtw, dc_s, t0, t1, -ct_s, Z_B_FL, mats, closed=(sa_c > 10.0))

    # C1. Upgraded Basement Resident Laundry Room (s=3.8..13.4, +t): 6 CIRCULAR-PORTHOLE WASHERS + Dials + Hampers + 3D Sink!
    for wi in range(6):
        ws = 4.9 + wi * 1.18
        bm_fix.add_beveled_box(_wtw, ws, ws + 0.78, 5.10, 5.88, Z_B_FL + 0.012, Z_B_FL + 1.06, 0.025, mats["chrome"])
        # Brushed console strip + rotary chrome cycle dial + detergent drawer handle (>=12mm clear -> ZERO SAT!)
        bm_fix.add_box_frame(_wtw, ws + 0.04, ws + 0.74, 5.055, 5.088, Z_B_FL + 0.88, Z_B_FL + 1.02, mats["bronze"])
        bm_fix.add_cyl_axis(_wtw(ws + 0.39, 5.042, Z_B_FL + 0.95), _wtw(ws + 0.39, 5.010, Z_B_FL + 0.95), 0.034, 10, mats["chrome"])
        bm_fix.add_box_frame(_wtw, ws + 0.08, ws + 0.24, 5.022, 5.042, Z_B_FL + 0.92, Z_B_FL + 0.98, mats["chrome"])
        # TRUE CIRCULAR stainless porthole drum bezel + dark recessed glass porthole!
        bm_fix.add_cyl_axis(_wtw(ws + 0.39, 5.086, Z_B_FL + 0.52), _wtw(ws + 0.39, 5.032, Z_B_FL + 0.52), 0.26, 18, mats["bronze"])
        bm_fix.add_cyl_axis(_wtw(ws + 0.39, 5.020, Z_B_FL + 0.52), _wtw(ws + 0.39, 5.002, Z_B_FL + 0.52), 0.20, 16, mats["washer_porthole"])
    # 3D Recessed Stainless Utility Sink + Gooseneck Faucet + Beveled Detergent Bottles on Oak Shelf!
    bm_fix.add_box_frame(_wtw, 12.66, 13.36, 2.20, 2.34, Z_B_FL + 0.78, Z_B_FL + 0.92, mats["chrome"])
    bm_fix.add_box_frame(_wtw, 12.66, 13.36, 3.46, 3.60, Z_B_FL + 0.78, Z_B_FL + 0.92, mats["chrome"])
    bm_fix.add_box_frame(_wtw, 12.66, 12.80, 2.35, 3.45, Z_B_FL + 0.78, Z_B_FL + 0.92, mats["chrome"])
    bm_fix.add_box_frame(_wtw, 13.22, 13.36, 2.35, 3.45, Z_B_FL + 0.78, Z_B_FL + 0.92, mats["chrome"])
    bm_fix.add_box_frame(_wtw, 12.81, 13.21, 2.35, 3.45, Z_B_FL + 0.68, Z_B_FL + 0.72, mats["chrome"])
    bm_fix.add_cylinder(_wtw(13.28, 2.90, Z_B_FL + 0.93), 0.02, Z_B_FL + 0.93, Z_B_FL + 1.12, 8, mats["chrome"])
    for lx in (12.74, 13.30):
        for ly in (2.28, 3.52):
            bm_fix.add_box_frame(_wtw, lx - 0.03, lx + 0.03, ly - 0.03, ly + 0.03, Z_B_FL + 0.012, Z_B_FL + 0.768, mats["chrome"])
    bm_furn.add_box_frame(_wtw, 13.06, 13.38, 1.90, 4.10, Z_B_FL + 1.56, Z_B_FL + 1.62, mats["oak_warm"])
    for di, (dy, dm) in enumerate([(2.2, mats["duvet_navy"]), (2.7, mats["oxblood"]), (3.2, mats["green_fabric"]), (3.7, mats["linen"])]):
        bm_furn.add_beveled_box(_wtw, 13.13, 13.29, dy - 0.08, dy + 0.08, Z_B_FL + 1.632, Z_B_FL + 1.90, 0.024, dm)
        bm_furn.add_cylinder(_wtw(13.21, dy, Z_B_FL + 1.912), 0.032, Z_B_FL + 1.912, Z_B_FL + 1.96, 8, mats["linen"])
    # Folding table + stacked folded towels + rolling canvas laundry hamper!
    bm_furn.add_beveled_box(_wtw, 6.20, 9.60, 2.55, 3.45, Z_B_FL + 0.82, Z_B_FL + 0.88, 0.014, mats["oak_warm"])
    for lx in (6.35, 9.45):
        for ly in (2.65, 3.35):
            bm_furn.add_box_frame(_wtw, lx - 0.04, lx + 0.04, ly - 0.04, ly + 0.04, Z_B_FL + 0.012, Z_B_FL + 0.808, mats["oak_dark"])
    for ti, (tx, tm) in enumerate([(6.8, mats["linen"]), (7.6, mats["duvet_navy"]), (8.4, mats["duvet_burgundy"])]):
        for lay in range(3):
            bm_furn.add_beveled_box(_wtw, tx - 0.24, tx + 0.24, 2.75, 3.22,
                                    Z_B_FL + 0.892 + lay * 0.072, Z_B_FL + 0.952 + lay * 0.072, 0.012, tm)
    # Rolling canvas laundry hamper near table
    bm_furn.add_box_frame(_wtw, 10.4, 11.2, 2.65, 3.35, Z_B_FL + 0.12, Z_B_FL + 0.72, mats["linen"])
    bm_fix.add_box_frame(_wtw, 10.38, 11.22, 2.63, 3.37, Z_B_FL + 0.73, Z_B_FL + 0.78, mats["chrome"])

    # C2. Basement West TV/Movie Lounge (s=13.8..19.6, +t), Music/Study Rooms (s=3.8..19.6, -t) & Trunk Storage (s=20..33.4)
    add_sofa(bm_furn, _wtw, 16.8, 3.2, 2.3, 0.92, +1.0, Z_B_FL, mats["oxblood"], mats)
    bm_furn.add_box_frame(_wtw, 15.6, 18.0, 5.20, 5.80, Z_B_FL + 0.012, Z_B_FL + 0.62, mats["oak_dark"])
    bm_fix.add_box_frame(_wtw, 15.9, 17.7, 5.45, 5.56, Z_B_FL + 0.68, Z_B_FL + 1.66, mats["screen_dark"])
    # West Courtyard Music Practice & Game/Study Rooms (s=4..19.6, -t) — detailed stocked oak bookcase facing Billiards Rec!
    bm_int.add_box_frame(_wtw, 9.6, 9.76, -5.98, -1.16, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])
    add_bookcase(bm_furn, _wtw, 5.2, 7.6, -5.98, -5.52, Z_B_FL + 0.012, Z_B_FL + 2.10, mats)
    add_study_table_set(bm_furn, _wtw, 12.2, -3.5, 2.2, 1.0, Z_B_FL, mats, with_lamps=True)
    add_study_table_set(bm_furn, _wtw, 16.8, -3.5, 2.2, 1.0, Z_B_FL, mats, with_lamps=True)
    # West Trunk/Luggage Storage Racks (s=20.4..33.0)
    for rs in [21.5, 24.0, 27.6, 30.8]:
        for rt in ([3.6] if rs < 26.2 else [-3.4, 3.4]):
            bm_fix.add_box_frame(_wtw, rs - 0.85, rs + 0.85, rt - 0.35, rt + 0.35, Z_B_FL + 0.012, Z_B_FL + 1.92, mats["chrome"])
            bm_furn.add_box_frame(_wtw, rs - 0.70, rs - 0.05, rt - 0.28, rt + 0.28, Z_B_FL + 0.45, Z_B_FL + 0.90, mats["oak_warm"])
            bm_furn.add_box_frame(_wtw, rs + 0.08, rs + 0.72, rt - 0.28, rt + 0.28, Z_B_FL + 1.15, Z_B_FL + 1.60, mats["duvet_navy"])

    # D. BASEMENT EAST WING (s = 3.6 .. 33.6): Corridor + Fitness Gym + Kitchenette Commons + Computer Lab + Boiler Room!
    # Seal outer wall step at s=12.77 (t_mid=7.05) strictly between foundation wall segments -> ZERO SAT, ZERO corner slit!
    bm_int.add_box_frame(_etw, 12.66, 12.82, 6.06, 6.64, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])
    for sa_c, sb_c in [(3.6, 13.9), (13.9, 23.8), (23.8, 33.5)]:
        if sa_c != 3.6:
            t_outer_e = 6.61 if sa_c == 13.9 else (6.04 if sa_c < 29.0 else 5.22)
            bm_int.add_box_frame(_etw, sa_c - 0.09, sa_c + 0.09, 1.16, t_outer_e, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])
        for ct_s in (-1, 1):
            if ct_s == -1 and sa_c == 13.9:
                # Partition study lab (13.9..19.9) cleanly before East stairwell (20..26)
                bm_int.add_box_frame(_etw, 13.996, 19.90, -1.15, -1.02, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])
                continue
            if ct_s == -1 and sa_c == 23.8:
                bm_int.add_box_frame(_etw, 26.26, 33.40, -1.15, -1.02, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])
                continue
            t0, t1 = (1.02, 1.15) if ct_s > 0 else (-1.15, -1.02)
            dc_s = sa_c + 1.80
            bm_int.add_box_frame(_etw, sa_c + 0.096, dc_s - 0.52, t0, t1, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])
            bm_int.add_box_frame(_etw, dc_s + 0.52, sb_c - 0.096, t0, t1, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])
            bm_int.add_box_frame(_etw, dc_s - 0.50, dc_s + 0.50, t0, t1, Z_B_FL + 2.16, Z_B_CEIL - 0.055, mats["plaster"])
            add_cased_door(bm_fix, _etw, dc_s, t0, t1, -ct_s, Z_B_FL, mats, closed=True)
    bm_int.add_box_frame(_etw, 13.81, 13.99, -5.98, -1.16, Z_B_FL + 0.012, Z_B_CEIL - 0.055, mats["plaster"])

    # D1. East Basement Fitness & Wellness Room (s=3.8..13.7, +t): Rubber mat + Wall Mirror + Purdue Banner + 3 Treadmills + Weight Bench & Barbell + Dumbbells!
    bm_fix.add_box_frame(_etw, 3.85, 13.70, 1.25, 5.88, Z_B_FL + 0.010, Z_B_FL + 0.028, mats["rubber_gym"])
    # Wide bronze-framed fitness wall mirror on corridor wall + framed Purdue Heritage print on back wall
    bm_fix.add_box_frame(_etw, 6.20, 10.20, 1.175, 1.215, Z_B_FL + 0.85, Z_B_FL + 2.12, mats["bronze"])
    bm_fix.add_box_frame(_etw, 6.26, 10.14, 1.225, 1.245, Z_B_FL + 0.90, Z_B_FL + 2.07, mats["mirror"])
    add_framed_art(bm_furn, lambda a, n, z: _etw(n, a, z), 3.60, 13.80, -1.0, Z_B_FL + 1.22, Z_B_FL + 2.18, 0.36, mats["art_dorm"], mats)
    # Commercial sloped-console treadmills w/ motor hood, continuous curved handrails & angled touchscreen + open 2-tier steel A-frame hex-dumbbell rack!
    for ti, ts in enumerate([5.2, 7.2, 9.2]):
        bm_furn.add_box_frame(_etw, ts - 0.42, ts + 0.42, 3.60, 5.42, Z_B_FL + 0.04, Z_B_FL + 0.16, mats["bronze"])
        bm_furn.add_box_frame(_etw, ts - 0.34, ts + 0.34, 3.66, 5.06, Z_B_FL + 0.168, Z_B_FL + 0.184, mats["screen_dark"])
        bm_furn.add_beveled_box(_etw, ts - 0.40, ts + 0.40, 5.08, 5.44, Z_B_FL + 0.168, Z_B_FL + 0.32, 0.03, mats["bronze"])
        for dx in (-0.35, 0.35):
            # Continuous sloped steel frame rising from front deck to console + smoothly connected side handrail loop!
            bm_furn.add_smooth_cyl_axis(_etw(ts + dx, 5.30, Z_B_FL + 0.32), _etw(ts + dx, 5.08, Z_B_FL + 1.24), 0.026, 12, mats["chrome"])
            bm_furn.add_smooth_cyl_axis(_etw(ts + dx, 5.10, Z_B_FL + 1.18), _etw(ts + dx, 4.42, Z_B_FL + 0.98), 0.022, 12, mats["bronze"])
            bm_furn.add_smooth_cyl_axis(_etw(ts + dx, 4.42, Z_B_FL + 0.98), _etw(ts + dx, 4.55, Z_B_FL + 0.18), 0.020, 10, mats["chrome"])
        # Angled commercial touchscreen console bridge
        bm_furn.add_smooth_cyl_axis(_etw(ts - 0.36, 5.08, Z_B_FL + 1.22), _etw(ts + 0.36, 5.08, Z_B_FL + 1.22), 0.024, 12, mats["bronze"])
        c_pts_b = [_etw(ts - 0.32, 4.94, Z_B_FL + 1.18), _etw(ts + 0.32, 4.94, Z_B_FL + 1.18),
                   _etw(ts + 0.32, 5.18, Z_B_FL + 1.38), _etw(ts - 0.32, 5.18, Z_B_FL + 1.38)]
        c_pts_t = [p + Vector((0, 0, 0.036)) for p in c_pts_b]
        bm_furn.add_face(c_pts_t, mats["screen_dark"])
        bm_furn.add_face(list(reversed(c_pts_b)), mats["bronze"])
        for ci in range(4):
            cj = (ci + 1) % 4
            bm_furn.add_face([c_pts_b[ci], c_pts_b[cj], c_pts_t[cj], c_pts_t[ci]], mats["bronze"])
    # Weight bench on steel legs + chrome barbell rack + OPEN 2-TIER STEEL A-FRAME HEX-DUMBBELL RACK!
    bm_furn.add_beveled_box(_etw, 11.1, 12.5, 2.95, 3.38, Z_B_FL + 0.42, Z_B_FL + 0.50, 0.02, mats["oxblood"])
    for lx in (11.25, 12.35):
        bm_furn.add_box_frame(_etw, lx - 0.04, lx + 0.04, 3.00, 3.33, Z_B_FL + 0.04, Z_B_FL + 0.408, mats["bronze"])
    for r_y in (2.82, 3.50):
        bm_fix.add_cyl_axis(_etw(10.8, r_y, Z_B_FL + 0.04), _etw(10.8, r_y, Z_B_FL + 1.02), 0.025, 10, mats["bronze"])
    bm_fix.add_cyl_axis(_etw(10.8, 2.50, Z_B_FL + 1.04), _etw(10.8, 3.82, Z_B_FL + 1.04), 0.018, 12, mats["chrome"])
    for p_y0, p_y1 in [(2.54, 2.61), (2.63, 2.69), (3.63, 3.69), (3.71, 3.78)]:
        bm_fix.add_cyl_axis(_etw(10.8, p_y0, Z_B_FL + 1.04), _etw(10.8, p_y1, Z_B_FL + 1.04), 0.16, 18, mats["bronze"])
    # Open 2-tier A-frame steel dumbbell rack (angled tubular legs, 2 open trays & 10 sculpted chrome-handle hex dumbbells!)
    for fx in (10.72, 13.12):
        bm_fix.add_box_frame(_etw, fx - 0.03, fx + 0.03, 1.24, 1.78, Z_B_FL + 0.04, Z_B_FL + 0.09, mats["bronze"])
        bm_fix.add_smooth_cyl_axis(_etw(fx, 1.28, Z_B_FL + 0.09), _etw(fx, 1.46, Z_B_FL + 0.84), 0.024, 10, mats["bronze"])
        bm_fix.add_smooth_cyl_axis(_etw(fx, 1.74, Z_B_FL + 0.09), _etw(fx, 1.54, Z_B_FL + 0.84), 0.024, 10, mats["bronze"])
    for tz, ty_f, ty_b, rad_w in [(0.42, 1.66, 1.38, 0.068), (0.78, 1.58, 1.40, 0.056)]:
        bm_fix.add_box_frame(_etw, 10.68, 13.16, ty_b, ty_f, Z_B_FL + tz - 0.025, Z_B_FL + tz, mats["bronze"])
        for dbi in range(5):
            ds_b = 10.95 + dbi * 0.48
            ym = 0.5 * (ty_f + ty_b)
            bm_fix.add_cyl_axis(_etw(ds_b, ym - 0.13, Z_B_FL + tz + rad_w + 0.01), _etw(ds_b, ym + 0.13, Z_B_FL + tz + rad_w + 0.01), 0.016, 10, mats["chrome"])
            for hy0, hy1 in [(ym - 0.16, ym - 0.09), (ym + 0.09, ym + 0.16)]:
                bm_fix.add_cyl_axis(_etw(ds_b, hy0, Z_B_FL + tz + rad_w + 0.01), _etw(ds_b, hy1, Z_B_FL + tz + rad_w + 0.01), rad_w, 6, mats["screen_dark"])
    # Grounded dark-oak baseboards inside East Gym & Laundry broken cleanly around doorways (>=12mm clear of partitions -> ZERO SAT!)
    bm_int.add_box_frame(_etw, 3.85, 4.80, 1.16, 1.185, Z_B_FL + 0.032, Z_B_FL + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(_etw, 6.00, 13.76, 1.16, 1.185, Z_B_FL + 0.032, Z_B_FL + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(_etw, 13.77, 13.798, 1.20, 6.56, Z_B_FL + 0.032, Z_B_FL + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(_wtw, 3.85, 4.60, 1.16, 1.185, Z_B_FL + 0.012, Z_B_FL + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(_wtw, 5.80, 13.36, 1.16, 1.185, Z_B_FL + 0.012, Z_B_FL + 0.145, mats["oak_dark"])
    bm_int.add_box_frame(_wtw, 13.37, 13.398, 1.20, 6.34, Z_B_FL + 0.012, Z_B_FL + 0.145, mats["oak_dark"])
    # D2. East Basement Student Kitchenette & Dining Commons (s=14.1..23.7, +t)
    bm_fix.add_box_frame(_etw, 14.4, 21.8, 5.18, 5.90, Z_B_FL + 0.012, Z_B_FL + 0.88, mats["oak_warm"])
    bm_fix.add_box_frame(_etw, 14.38, 21.82, 5.15, 5.92, Z_B_FL + 0.892, Z_B_FL + 0.94, mats["limestone"])
    bm_fix.add_box_frame(_etw, 22.0, 23.1, 5.08, 5.88, Z_B_FL + 0.012, Z_B_FL + 1.98, mats["chrome"])  # Fridge
    for ds in [16.2, 19.6, 22.2]:
        add_study_table_set(bm_furn, _etw, ds, 2.9, 1.9, 0.95, Z_B_FL, mats, with_lamps=False)
    # D3. East Courtyard Group Study & Computer Lab (s=3.8..19.8, -t)
    for ds in [6.8, 11.4, 16.8]:
        add_study_table_set(bm_furn, _etw, ds, -3.5, 2.4, 1.05, Z_B_FL, mats, with_lamps=True)
    # D4. East Basement Mechanical & Boiler Room (s=24.2..33.4, +t & s=26.4..33.4, -t): Twin Steam Boilers + Hot-Water Tank + Pipes!
    for by in (2.5, 4.4):
        bm_fix.add_cyl_axis(_etw(26.2, by, Z_B_FL + 0.95), _etw(30.4, by, Z_B_FL + 0.95), 0.72, 16, mats["boiler_steel"])
        bm_fix.add_box_frame(_etw, 26.6, 30.0, by - 0.55, by + 0.55, Z_B_FL + 0.012, Z_B_FL + 0.28, mats["concrete"])
    bm_fix.add_cylinder(_etw(32.0, 3.4, Z_B_FL + 0.012), 0.58, Z_B_FL + 0.012, Z_B_FL + 2.35, 14, mats["chrome"])
    bm_fix.add_cyl_axis(_etw(25.2, 3.4, Z_B_FL + 2.45), _etw(32.6, 3.4, Z_B_FL + 2.45), 0.09, 10, mats["copper_dark"])
    bm_fix.add_box_frame(_etw, 27.2, 32.2, -5.05, -4.35, Z_B_FL + 0.012, Z_B_FL + 2.10, mats["boiler_steel"])  # Switchgear

    # -------------------------------------------------------------------------
    # 6. SITE CONTEXT — CONTINUOUS MULCHED FOUNDATION HEDGES & WALKWAYS (EXT-3, ZERO SAT!)
    # -------------------------------------------------------------------------
    bm_site.add_box_frame(uv_to_world, -3.20, 3.20, 0.05, 6.20, -0.09, -0.015, mats["concrete"])
    bm_site.add_box_frame(uv_to_world, -2.10, 2.10, -28.0, -13.35, -0.09, -0.015, mats["concrete"])
    for side in (-1, 1):
        bm_site.add_box_frame(lambda a, n, z, _s=side: wing_to_world(_s, a, n, z),
                              25.5, 31.0, -11.5, -6.54, -0.09, -0.015, mats["concrete"])
    # Low stone-curbed dark-bark mulch beds + smooth organic evergreen hedges along North 3rd St. front (EXT-R2-2, ZERO SAT!)
    for sx in (-1, 1):
        ua, ub = (-6.42, -2.18) if sx < 0 else (2.18, 6.42)
        bm_site.add_box_frame(uv_to_world, ua, ub, 0.08, 2.26, -0.06, 0.035, mats["mulch"])
        bm_trim.add_box_frame(uv_to_world, ua - 0.06, ub + 0.06, 2.275, 2.38, -0.06, 0.095, mats["limestone"])
        bm_trim.add_box_frame(uv_to_world, ua - 0.08, ua - 0.012, 0.08, 2.26, -0.06, 0.095, mats["limestone"])
        bm_trim.add_box_frame(uv_to_world, ub + 0.012, ub + 0.08, 0.08, 2.26, -0.06, 0.095, mats["limestone"])
        bm_site.add_hedge_row(uv_to_world, ua + 0.25, ub - 0.25, 1.12, 0.048, 0.72, 0.78, mats["foliage"], seed=(3 if sx < 0 else 11))
    # Low stone-curbed dark-bark mulch beds + smooth organic courtyard hedges along BOTH inner courtyard wings (EXT-R2-2!)
    for side in (-1, 1):
        def _stw_site(a, n, z, _s=side):
            return wing_to_world(_s, a, n, z)
        bm_site.add_box_frame(_stw_site, 3.60, 18.40, -8.52, -6.58, -0.06, 0.035, mats["mulch"])
        bm_trim.add_box_frame(_stw_site, 3.54, 18.46, -8.64, -8.535, -0.06, 0.095, mats["limestone"])
        bm_trim.add_box_frame(_stw_site, 3.52, 3.588, -8.52, -6.58, -0.06, 0.095, mats["limestone"])
        bm_trim.add_box_frame(_stw_site, 18.412, 18.48, -8.52, -6.58, -0.06, 0.095, mats["limestone"])
        bm_site.add_hedge_row(_stw_site, 3.90, 18.10, -7.52, 0.048, 0.68, 0.72, mats["foliage"], seed=(21 if side < 0 else 37))

    # -------------------------------------------------------------------------
    # 7. 100% NATIVE INVISIBLE CYCLES AREA LIGHTS BACKED BY PHYSICAL CEILING LUMINAIRES!
    # -------------------------------------------------------------------------
    def add_area_light(name, pos, energy, sx, sy, color=(1.0, 0.90, 0.74), rot_z=0.0, z_ceil=None, fixture="flush_dome"):
        if z_ceil is not None and fixture != "none":
            add_ceiling_luminaire(bm_fix, pos, z_ceil, fixture, mats)
        ldata = bpy.data.lights.new(name, type='AREA')
        ldata.energy = energy
        ldata.color = color
        ldata.shape = 'RECTANGLE'
        ldata.size = sx
        ldata.size_y = sy
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = pos
        lobj.rotation_euler = (0.0, 0.0, rot_z)
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False
        lobj.visible_volume_scatter = False
        lobj.visible_diffuse = True
        coll.objects.link(lobj)
        lobj.parent = root
        return lobj

    # 1F Central Lobby (already has 3 grand brass chandeliers!), Study Hall, Parlor, Courtyard Offices & Outer Suites
    for i, (u, v) in enumerate([(0.0, -3.7), (0.0, -6.3), (0.0, -8.9), (-3.8, -5.5), (3.8, -5.5)]):
        add_area_light(f"L_F1_Lobby_{i}", uv_to_world(u, v, Z_F1_CEIL - 0.14), 480.0, 2.2, 2.2,
                       z_ceil=Z_F1_CEIL, fixture="none" if i < 3 else "flush_dome")
    for side, tag in ((-1, "StudyHall"), (1, "Parlor")):
        for i, sc in enumerate([5.2, 9.6, 14.0, 17.2]):
            # Place AREA lights cleanly BELOW oak ceiling beams (Z_F1_CEIL - 0.50) & beneath brass pendant globes -> ZERO beam light-bar artifact!
            add_area_light(f"L_F1_{tag}_{i}", wing_to_world(side, sc, 2.2, Z_F1_CEIL - 0.50), 520.0, 2.0, 1.8,
                           rot_z=THETA + (-0.7854 if side > 0 else 0.7854), z_ceil=Z_F1_CEIL, fixture="pendant_brass")
        for sc in [7.2, 13.6]:
            add_area_light(f"L_F1_{tag}_Off_{int(sc)}", wing_to_world(side, sc, -4.2, Z_F1_CEIL - 0.14), 280.0, 1.8, 1.4,
                           z_ceil=Z_F1_CEIL, fixture="flush_dome")
        # 1F Outer Wing Corridor, Stairwell, Bath/Lounge & Suites (s=19..33)
        for sc in [22.0, 28.0, 31.8]:
            add_area_light(f"L_F1_{tag}_OutCorr_{int(sc)}", wing_to_world(side, sc, 0.0, Z_F1_CEIL - 0.14), 220.0, 1.2, 2.0,
                           z_ceil=Z_F1_CEIL, fixture="flush_dome")
            add_area_light(f"L_F1_{tag}_OutRmP_{int(sc)}", wing_to_world(side, sc, 3.4, Z_F1_CEIL - 0.14), 280.0, 1.6, 1.6,
                           z_ceil=Z_F1_CEIL, fixture="flush_dome")
            if sc > 25.0:
                add_area_light(f"L_F1_{tag}_OutRmN_{int(sc)}", wing_to_world(side, sc, -3.4, Z_F1_CEIL - 0.14), 240.0, 1.6, 1.6,
                               z_ceil=Z_F1_CEIL, fixture="flush_dome")

    # 2F & 3F Central Oriel Lounges, END-TO-END Corridors, ALL 6 Room Bays, Community Baths & BOTH Stairwells!
    for fl_tag, zc in [("F2", Z_F2_CEIL), ("F3", Z_F3_CEIL)]:
        add_area_light(f"L_{fl_tag}_OrielLounge_C", uv_to_world(0.0, -4.5, zc - 0.14), 420.0, 2.4, 2.0, z_ceil=zc, fixture="pendant_brass")
        add_area_light(f"L_{fl_tag}_OrielLounge_N", uv_to_world(0.0, -1.2, zc - 0.14), 260.0, 1.6, 1.2, z_ceil=zc, fixture="flush_dome")
        for side, stag in ((-1, "W"), (1, "E")):
            # End-to-end bright corridor lights (5 luminaires per wing -> ZERO dark corridor ends!)
            for sc in [6.0, 12.2, 18.4, 24.6, 31.2]:
                add_area_light(f"L_{fl_tag}_{stag}_Corr_{int(sc)}", wing_to_world(side, sc, 0.0, zc - 0.14), 240.0, 1.1, 2.2,
                               z_ceil=zc, fixture="flush_dome")
            # ALL 6 outer & courtyard rooms illuminated cleanly at exact pier-aligned room centers!
            for i, sc in enumerate([7.0, 11.35, 16.0, 22.6, 28.1, 31.75]):
                if not (side == -1 and i == 3):
                    add_area_light(f"L_{fl_tag}_{stag}_Out_{i}", wing_to_world(side, sc, 3.4, zc - 0.14), 250.0, 1.5, 1.5,
                                   z_ceil=zc, fixture="flush_dome")
                if i != 3:
                    add_area_light(f"L_{fl_tag}_{stag}_Ct_{i}", wing_to_world(side, sc, -3.4, zc - 0.14), 230.0, 1.4, 1.4,
                                   z_ceil=zc, fixture="flush_dome")
            # Symmetric Stairwell landing lights (both West & East!)
            add_area_light(f"L_{fl_tag}_{stag}_Stair", wing_to_world(side, 22.8, -4.0, zc - 0.16), 340.0, 1.8, 1.8,
                           z_ceil=None, fixture="none")
        # Community Bath cool-warm ceiling light + physical flush domes over vanity & stalls
        add_area_light(f"L_{fl_tag}_Bath_1", wing_to_world(-1, 21.0, 3.2, zc - 0.14), 320.0, 2.0, 1.6,
                       color=(1.0, 0.96, 0.90), z_ceil=zc, fixture="flush_dome")
        add_area_light(f"L_{fl_tag}_Bath_2", wing_to_world(-1, 23.6, 3.2, zc - 0.14), 260.0, 1.8, 1.6,
                       color=(1.0, 0.96, 0.90), z_ceil=zc, fixture="flush_dome")

    # 4F Dormer Attic Lounge & Partitioned Wing Suites (physical flush-dome fixtures on 13.52m ceiling!)
    add_area_light("L_F4_Center", uv_to_world(0.0, -5.8, 13.34), 360.0, 2.2, 1.8, z_ceil=13.52, fixture="pendant_brass")
    for side, stag in ((-1, "W"), (1, "E")):
        for sc in [7.4, 15.2, 22.8, 29.8]:
            add_area_light(f"L_F4_{stag}_{int(sc)}", wing_to_world(side, sc, 0.0, 13.34), 280.0, 1.6, 1.6,
                           z_ceil=13.52, fixture="flush_dome")

    # Basement — 100% Illuminated (Tunnel Hub, Billiards w/ 3-shade emerald pendant, Laundry, TV, Music, Fitness, Kitchenette, Boiler!)
    add_area_light("L_B_TunnelHub", uv_to_world(0.0, -10.2, Z_B_CEIL - 0.14), 360.0, 2.0, 2.0, z_ceil=Z_B_CEIL, fixture="flush_dome")
    add_area_light("L_B_Billiards", uv_to_world(0.0, -6.50, Z_B_CEIL - 0.96), 440.0, 2.4, 1.8, z_ceil=Z_B_CEIL, fixture="billiard_pendant")
    add_area_light("L_B_RecNorth", uv_to_world(0.0, -2.80, Z_B_CEIL - 0.14), 320.0, 2.2, 1.8, z_ceil=Z_B_CEIL, fixture="flush_dome")
    for side, stag in ((-1, "W"), (1, "E")):
        for sc in [7.5, 15.5, 23.0, 30.0]:
            add_area_light(f"L_B_{stag}_Corr_{int(sc)}", wing_to_world(side, sc, 0.0, Z_B_CEIL - 0.14), 240.0, 1.2, 2.2,
                           z_ceil=Z_B_CEIL, fixture="shop_troffer")
            add_area_light(f"L_B_{stag}_Out_{int(sc)}", wing_to_world(side, sc, 3.6, Z_B_CEIL - 0.14), 340.0, 2.0, 1.8,
                           color=(1.0, 0.96, 0.92), z_ceil=Z_B_CEIL, fixture="shop_troffer")
            if sc != 23.0:
                add_area_light(f"L_B_{stag}_Ct_{int(sc)}", wing_to_world(side, sc, -3.6, Z_B_CEIL - 0.14), 280.0, 1.8, 1.6,
                               z_ceil=Z_B_CEIL, fixture="shop_troffer")


# =============================================================================
# MAIN ENTRYPOINT — CLEAN SCENE, BUILD, SAVE PORTABLE BLEND
# =============================================================================
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for s in list(bpy.data.scenes):
        if s != scene:
            bpy.data.scenes.remove(s)

    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.use_denoising = True
    scene.view_settings.view_transform = 'AgX'

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    print("[r03] Building packed textures...", flush=True)
    imgs = build_packed_textures()
    print(f"[r03] Built {len(imgs)} textures; building materials...", flush=True)
    mats = build_materials(imgs)

    buckets = {
        "ext":  MeshBucket("Shealy_Exterior_Masonry"),
        "trim": MeshBucket("Shealy_Limestone_Trim"),
        "roof": MeshBucket("Shealy_Roof_Slate_Copper"),
        "win":  MeshBucket("Shealy_Windows_Glazing"),
        "door": MeshBucket("Shealy_Doors_Hardware"),
        "int":  MeshBucket("Shealy_Interior_Structure"),
        "fix":  MeshBucket("Shealy_Interior_Fixtures"),
        "furn": MeshBucket("Shealy_Interior_Furniture"),
        "site": MeshBucket("Shealy_Site_Landscape"),
    }

    print("[r03] Building exterior shell...", flush=True)
    build_exterior_shell(buckets, mats)
    print("[r03] Building interiors & site...", flush=True)
    build_interiors_and_site(buckets, mats, coll, root)
    print("[r03] Converting buckets to objects...", flush=True)

    total_polys = 0
    for key, b in buckets.items():
        obj = b.to_object(coll, root)
        total_polys += len(obj.data.polygons)
        print(f"  Mesh {obj.name:28s}: {len(obj.data.vertices):6d} verts, {len(obj.data.polygons):6d} polys", flush=True)

    # Pack all images & save clean portable blend (zero cameras/stray objects, no .blend1 backup!)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    print(f"SAVED {OUT_BLEND}: {len(coll.objects)} objects, {total_polys} total polygons, {len(bpy.data.images)} packed images.", flush=True)


if __name__ == "__main__":
    main()
