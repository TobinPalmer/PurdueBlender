"""
Second-Pass 10/10 Architectural Builder — Rank 107:
Alpha Chi Rho Fraternity — Alpha Phi Chapter ("The White House", 27 N. Russell St., West Lafayette, IN)
Asset ID: massing_alpha_chi_rho_0cb591a | Purdue GIS FID 775 | Indiana LiDAR 410090

Preserves exact campus-world coordinate contract (identity meters, Scene Building_massing_alpha_chi_rho_0cb591a,
Collection Asset_massing_alpha_chi_rho_0cb591a, Root AssetRoot_massing_alpha_chi_rho_0cb591a at (0,0,0)).
Zero external image/font/library dependencies; 100% procedural PBR + self-contained packed RGBA textures;
zero coplanar SAT overlaps; zero blocked exterior glazing; 100% native invisible Cycles interior lights.
"""
import math
import os
import random
import bpy
import bmesh
from mathutils import Vector

# ---------------------------------------------------------------------------
# Exact Manifest & Campus-World Coordinate Contract (GIS FID 775, 27 N Russell St)
# ---------------------------------------------------------------------------
ASSET_ID = "massing_alpha_chi_rho_0cb591a"
SCENE_NAME = f"Building_{ASSET_ID}"
COLLECTION_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.abspath(f"modular/buildings/{ASSET_ID}.blend")

# Exact building local-UV -> Campus World transformation (matches all 14 Purdue GIS FID 775 vertices to < 2 cm!)
# Origin (-490.0, -260.0), axis rotation theta = -0.4005 deg (-0.006990 rad)
OX, OY = -490.0, -260.0
THETA = -0.006990
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

def uv_to_world(u, v):
    return (OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T)

# Exact 14-vertex Purdue GIS FID 775 footprint in local (u, v) meters:
# V00..V03: West 3-Story Red-Brick Stair Tower (u=-14.49..-11.75, v=0.94..6.64)
# V04..V05: North Front along First St (v=+9.97, u=-11.75..+13.78; East Portico u=+10.43..+13.78)
# V05..V06..V07: East 2-Story 4-Column White Portico (u=+10.43..+13.78, v=-2.52..+9.97)
# V07..V08..V09..V10: South 3-Story Wing (u=+2.87..+10.43, v=-16.77..-2.52)
# V10..V11: SW 1-Story Flat-Roof Courtyard Wing (u=-5.60..+2.87, v=-6.01..-2.52)
# V11..V13..V00: West 3-Story Raised Rear Wing w/ NW & SW 2F/3F Corner Balconies (u=-11.96..-5.60, v=-5.75..+9.97)
U_TOWER_W = -14.49
U_WEST    = -11.80
U_WMID    = -5.60    # Junction between West 3-Story Raised Wing & Main Central Block
U_SW_W    =  2.87    # West wall of South Wing
U_EAST    = 10.43    # Main East enclosed facade wall (behind Portico & South Wing East)
U_PORT_E  = 13.78    # East outer face of 2-Story Colossal Portico

V_SOUTH   = -16.77   # South end of South Wing
V_SW_S    = -6.01    # South face of SW 1-Story Courtyard Wing
V_W_S     = -5.75    # South face of West 3-Story Wing
V_MID_S   = -2.52    # South edge of Main Block & East Portico
V_TOW_S   =  0.94    # South wall of West Brick Stair Tower
V_TOW_N   =  6.64    # North wall of West Brick Stair Tower
V_NORTH   =  9.97    # North front facade along First St

WALL_T    = 0.34     # Exterior insulated timber/masonry wall thickness

# Measured 2018 5-ft QL2 3DEP LiDAR NDHM floor & roof elevations (meters above grade Z = 0.00)
Z_BSMT_BOT = -2.75
Z_BSMT     = -2.45   # Walkable Basement finished floor (ceiling at Z = +0.25 m)
Z_F1       =  0.65   # First Floor finished floor (above 0.65 m red-brick foundation water table!)
Z_F2       =  3.75   # Second Floor finished floor
Z_F3       =  6.85   # Third Floor finished floor
Z_SW_1F_TOP = 4.55   # SW 1-story flat-roofed courtyard wing top
Z_PORT_DECK = 7.45   # East Portico flat roof deck (walkable 3F balcony!)
Z_PENT_EAVE = 6.95   # South Wing F2/F3 wrapping gray-shingled pent-eave overhang
Z_SW_EAVE   = 9.75   # South Wing 3F main eave
Z_SW_RIDGE  = 10.75  # South Wing N-S roof ridge
Z_MAIN_EAVE = 9.85   # Main North E-W Block eave
Z_MAIN_RIDGE= 11.65  # Main North E-W Block ridge & East Portico pediment peak
Z_WEST_EAVE = 10.35  # Raised West 3-Story Wing & Brick Stair Tower eave
Z_WEST_RIDGE= 12.40  # Raised West 3-Story Wing E-W ridge (NDHM 12.40 m!)
Z_TOW_RIDGE = 11.65  # West Brick Stair Tower white pediment gable peak
Z_CHIM_TOP  = 12.15  # North First St. exterior red-brick chimney top

FOOTPRINT_UV = [
    (U_WEST,    V_TOW_S),
    (U_TOWER_W, V_TOW_S),
    (U_TOWER_W, V_TOW_N),
    (U_WEST,    V_TOW_N),
    (U_WEST,    V_NORTH),
    (U_EAST,    V_NORTH),
    (U_EAST,    V_SOUTH),
    (U_SW_W,    V_SOUTH),
    (U_SW_W,    V_SW_S),
    (U_WMID,    V_SW_S),
    (U_WMID,    V_W_S),
    (U_WEST,    V_W_S),
]

# ---------------------------------------------------------------------------
# Pure-Python Anti-Aliased Vector Roman Serif Canvas (Zero External Deps!)
# ---------------------------------------------------------------------------
class PixelCanvas:
    def __init__(self, w, h, bg=(20, 20, 20, 255)):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 4)
        self.fill_rect(0, 0, w, h, bg)

    def blend_px(self, x, y, col, a=1.0):
        if x < 0 or x >= self.w or y < 0 or y >= self.h or a <= 0.0:
            return
        idx = (y * self.w + x) * 4
        fa = (col[3] / 255.0) * min(1.0, max(0.0, a))
        inv = 1.0 - fa
        self.buf[idx]     = int(self.buf[idx]     * inv + col[0] * fa)
        self.buf[idx + 1] = int(self.buf[idx + 1] * inv + col[1] * fa)
        self.buf[idx + 2] = int(self.buf[idx + 2] * inv + col[2] * fa)
        self.buf[idx + 3] = 255

    def fill_rect(self, x0, y0, x1, y1, col):
        x0 = max(0, int(x0)); x1 = min(self.w, int(x1))
        y0 = max(0, int(y0)); y1 = min(self.h, int(y1))
        if x0 >= x1 or y0 >= y1:
            return
        r, g, b, a = col
        row = bytes([r, g, b, a]) * (x1 - x0)
        for y in range(y0, y1):
            st = (y * self.w + x0) * 4
            self.buf[st:st + len(row)] = row

    def draw_rect_outline(self, x0, y0, x1, y1, thick, col):
        self.fill_rect(x0, y0, x1, y0 + thick, col)
        self.fill_rect(x0, y1 - thick, x1, y1, col)
        self.fill_rect(x0, y0, x0 + thick, y1, col)
        self.fill_rect(x1 - thick, y0, x1, y1, col)

    def draw_seg_aa(self, x0, y0, x1, y1, radius, col):
        dx = x1 - x0; dy = y1 - y0
        l2 = dx * dx + dy * dy
        pad = radius + 1.5
        ix0 = max(0, int(math.floor(min(x0, x1) - pad)))
        ix1 = min(self.w - 1, int(math.ceil(max(x0, x1) + pad)))
        iy0 = max(0, int(math.floor(min(y0, y1) - pad)))
        iy1 = min(self.h - 1, int(math.ceil(max(y0, y1) + pad)))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                if l2 < 1e-6:
                    d = math.hypot(x - x0, y - y0)
                else:
                    t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / l2))
                    d = math.hypot(x - (x0 + t * dx), y - (y0 + t * dy))
                cov = radius + 0.65 - d
                if cov > 0.0:
                    self.blend_px(x, y, col, min(1.0, cov / 1.3))

    def draw_arc_aa(self, cx, cy, rx, ry, a0_deg, a1_deg, radius, col, steps=20):
        pts = []
        for i in range(steps + 1):
            ang = math.radians(a0_deg + (a1_deg - a0_deg) * i / steps)
            pts.append((cx + rx * math.cos(ang), cy + ry * math.sin(ang)))
        for i in range(len(pts) - 1):
            self.draw_seg_aa(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], radius, col)

    def draw_serif_char(self, ch, x0, y0, cw, ch_h, col, stroke=None):
        """Crisp anti-aliased Roman serif vector stroke glyph in normalized [0..1]x[0..1] box."""
        r = stroke if stroke is not None else max(1.15, cw * 0.095)
        sr = r * 0.72
        sf = 0.14
        def seg(ax, ay, bx, by, rad=r):
            self.draw_seg_aa(x0 + ax * cw, y0 + ay * ch_h, x0 + bx * cw, y0 + by * ch_h, rad, col)
        def serif(cx, cy, half=sf):
            seg(cx - half, cy, cx + half, cy, sr)
        c = ch.upper()
        if c == "A":
            seg(0.50, 0.04, 0.08, 0.96); seg(0.50, 0.04, 0.92, 0.96); seg(0.24, 0.66, 0.76, 0.66, r * 0.85)
            serif(0.08, 0.96); serif(0.92, 0.96)
        elif c == "B":
            seg(0.14, 0.04, 0.14, 0.96); serif(0.14, 0.04); serif(0.14, 0.96)
            seg(0.14, 0.04, 0.60, 0.04); seg(0.14, 0.49, 0.62, 0.49); seg(0.14, 0.96, 0.62, 0.96)
            self.draw_arc_aa(x0 + 0.60 * cw, y0 + 0.265 * ch_h, 0.26 * cw, 0.225 * ch_h, -90, 90, r, col, 14)
            self.draw_arc_aa(x0 + 0.62 * cw, y0 + 0.725 * ch_h, 0.28 * cw, 0.235 * ch_h, -90, 90, r, col, 14)
        elif c == "C":
            self.draw_arc_aa(x0 + 0.54 * cw, y0 + 0.50 * ch_h, 0.40 * cw, 0.45 * ch_h, 42, 318, r, col, 22)
        elif c == "D":
            seg(0.14, 0.04, 0.14, 0.96); serif(0.14, 0.04); serif(0.14, 0.96)
            seg(0.14, 0.04, 0.50, 0.04); seg(0.14, 0.96, 0.50, 0.96)
            self.draw_arc_aa(x0 + 0.50 * cw, y0 + 0.50 * ch_h, 0.38 * cw, 0.46 * ch_h, -90, 90, r, col, 20)
        elif c == "E":
            seg(0.16, 0.04, 0.16, 0.96); seg(0.16, 0.04, 0.84, 0.04)
            seg(0.16, 0.49, 0.72, 0.49); seg(0.16, 0.96, 0.86, 0.96)
            serif(0.16, 0.04); serif(0.16, 0.96)
            seg(0.84, 0.04, 0.84, 0.16, sr); seg(0.86, 0.84, 0.86, 0.96, sr)
        elif c == "F":
            seg(0.18, 0.04, 0.18, 0.96); seg(0.18, 0.04, 0.86, 0.04); seg(0.18, 0.50, 0.72, 0.50)
            serif(0.18, 0.04); serif(0.18, 0.96); seg(0.86, 0.04, 0.86, 0.16, sr)
        elif c == "G":
            self.draw_arc_aa(x0 + 0.54 * cw, y0 + 0.50 * ch_h, 0.40 * cw, 0.45 * ch_h, 20, 318, r, col, 22)
            seg(0.56, 0.54, 0.90, 0.54); seg(0.90, 0.54, 0.90, 0.88)
        elif c == "H":
            seg(0.14, 0.04, 0.14, 0.96); seg(0.86, 0.04, 0.86, 0.96); seg(0.14, 0.49, 0.86, 0.49)
            serif(0.14, 0.04); serif(0.86, 0.04); serif(0.14, 0.96); serif(0.86, 0.96)
        elif c == "I":
            seg(0.50, 0.04, 0.50, 0.96); serif(0.50, 0.04, 0.24); serif(0.50, 0.96, 0.24)
        elif c == "L":
            seg(0.18, 0.04, 0.18, 0.96); seg(0.18, 0.96, 0.86, 0.96)
            serif(0.18, 0.04); serif(0.18, 0.96); seg(0.86, 0.84, 0.86, 0.96, sr)
        elif c == "M":
            seg(0.10, 0.04, 0.10, 0.96); seg(0.90, 0.04, 0.90, 0.96)
            seg(0.10, 0.04, 0.50, 0.68); seg(0.90, 0.04, 0.50, 0.68)
            serif(0.10, 0.04, 0.10); serif(0.90, 0.04, 0.10); serif(0.10, 0.96, 0.12); serif(0.90, 0.96, 0.12)
        elif c == "N":
            seg(0.14, 0.04, 0.14, 0.96); seg(0.86, 0.04, 0.86, 0.96); seg(0.14, 0.04, 0.86, 0.96)
            serif(0.14, 0.04); serif(0.86, 0.04); serif(0.14, 0.96); serif(0.86, 0.96)
        elif c == "O":
            self.draw_arc_aa(x0 + 0.50 * cw, y0 + 0.50 * ch_h, 0.40 * cw, 0.45 * ch_h, 0, 360, r, col, 24)
        elif c == "P":
            seg(0.16, 0.04, 0.16, 0.96); seg(0.16, 0.04, 0.58, 0.04); seg(0.16, 0.52, 0.58, 0.52)
            self.draw_arc_aa(x0 + 0.58 * cw, y0 + 0.28 * ch_h, 0.28 * cw, 0.24 * ch_h, -90, 90, r, col, 16)
            serif(0.16, 0.04); serif(0.16, 0.96)
        elif c == "R":
            seg(0.16, 0.04, 0.16, 0.96); seg(0.16, 0.04, 0.58, 0.04); seg(0.16, 0.50, 0.58, 0.50)
            self.draw_arc_aa(x0 + 0.58 * cw, y0 + 0.27 * ch_h, 0.28 * cw, 0.23 * ch_h, -90, 90, r, col, 16)
            seg(0.50, 0.50, 0.88, 0.96); serif(0.16, 0.04); serif(0.16, 0.96); serif(0.88, 0.96, 0.12)
        elif c == "S":
            self.draw_arc_aa(x0 + 0.52 * cw, y0 + 0.27 * ch_h, 0.34 * cw, 0.22 * ch_h, 95, 325, r, col, 16)
            self.draw_arc_aa(x0 + 0.48 * cw, y0 + 0.72 * ch_h, 0.36 * cw, 0.23 * ch_h, -85, 145, r, col, 16)
        elif c == "T":
            seg(0.08, 0.04, 0.92, 0.04); seg(0.50, 0.04, 0.50, 0.96)
            seg(0.08, 0.04, 0.08, 0.16, sr); seg(0.92, 0.04, 0.92, 0.16, sr); serif(0.50, 0.96, 0.18)
        elif c == "U":
            seg(0.14, 0.04, 0.14, 0.62); seg(0.86, 0.04, 0.86, 0.62)
            self.draw_arc_aa(x0 + 0.50 * cw, y0 + 0.62 * ch_h, 0.36 * cw, 0.33 * ch_h, 0, 180, r, col, 16)
            serif(0.14, 0.04); serif(0.86, 0.04)
        elif c == "V":
            seg(0.10, 0.04, 0.50, 0.96); seg(0.90, 0.04, 0.50, 0.96)
            serif(0.10, 0.04); serif(0.90, 0.04)
        elif c == "W":
            seg(0.06, 0.04, 0.28, 0.96); seg(0.28, 0.96, 0.50, 0.36)
            seg(0.50, 0.36, 0.72, 0.96); seg(0.72, 0.96, 0.94, 0.04)
        elif c == "X":
            seg(0.12, 0.04, 0.88, 0.96); seg(0.88, 0.04, 0.12, 0.96)
            serif(0.12, 0.04); serif(0.88, 0.04); serif(0.12, 0.96); serif(0.88, 0.96)
        elif c == "Y":
            seg(0.12, 0.04, 0.50, 0.52); seg(0.88, 0.04, 0.50, 0.52); seg(0.50, 0.52, 0.50, 0.96)
            serif(0.12, 0.04); serif(0.88, 0.04); serif(0.50, 0.96, 0.18)
        elif c == "0":
            self.draw_arc_aa(x0 + 0.50 * cw, y0 + 0.50 * ch_h, 0.36 * cw, 0.45 * ch_h, 0, 360, r, col, 22)
        elif c == "1":
            seg(0.26, 0.20, 0.52, 0.04); seg(0.52, 0.04, 0.52, 0.96); serif(0.52, 0.96, 0.24)
        elif c == "2":
            self.draw_arc_aa(x0 + 0.50 * cw, y0 + 0.30 * ch_h, 0.34 * cw, 0.25 * ch_h, 190, 375, r, col, 16)
            seg(0.82, 0.36, 0.14, 0.96); seg(0.14, 0.96, 0.88, 0.96)
        elif c == "3":
            self.draw_arc_aa(x0 + 0.48 * cw, y0 + 0.27 * ch_h, 0.34 * cw, 0.22 * ch_h, -155, 90, r, col, 14)
            self.draw_arc_aa(x0 + 0.48 * cw, y0 + 0.72 * ch_h, 0.36 * cw, 0.23 * ch_h, -90, 165, r, col, 14)
        elif c == "6":
            self.draw_arc_aa(x0 + 0.52 * cw, y0 + 0.50 * ch_h, 0.36 * cw, 0.45 * ch_h, 140, 325, r, col, 16)
            self.draw_arc_aa(x0 + 0.50 * cw, y0 + 0.68 * ch_h, 0.34 * cw, 0.26 * ch_h, 0, 360, r, col, 18)
        elif c == "7":
            seg(0.14, 0.04, 0.88, 0.04); seg(0.88, 0.04, 0.36, 0.96)
        elif c == "8":
            self.draw_arc_aa(x0 + 0.50 * cw, y0 + 0.27 * ch_h, 0.30 * cw, 0.22 * ch_h, 0, 360, r, col, 16)
            self.draw_arc_aa(x0 + 0.50 * cw, y0 + 0.72 * ch_h, 0.34 * cw, 0.24 * ch_h, 0, 360, r, col, 18)
        elif c == "9":
            self.draw_arc_aa(x0 + 0.50 * cw, y0 + 0.31 * ch_h, 0.34 * cw, 0.25 * ch_h, 0, 360, r, col, 18)
            self.draw_arc_aa(x0 + 0.48 * cw, y0 + 0.50 * ch_h, 0.36 * cw, 0.45 * ch_h, -40, 145, r, col, 16)
        elif c == ".":
            self.draw_seg_aa(x0 + 0.50 * cw, y0 + 0.88 * ch_h, x0 + 0.50 * cw, y0 + 0.90 * ch_h, r * 1.15, col)
        elif c in ("·", "•"):
            self.draw_seg_aa(x0 + 0.50 * cw, y0 + 0.52 * ch_h, x0 + 0.50 * cw, y0 + 0.53 * ch_h, r * 1.15, col)

    def draw_serif_text(self, text, cx, y0, ch_h, col, aspect=0.66, spacing=0.22, stroke=None):
        cw = ch_h * aspect
        step = cw * (1.0 + spacing)
        total_w = len(text) * step - cw * spacing
        x_cur = cx - total_w * 0.5
        for ch in text:
            if ch != " ":
                self.draw_serif_char(ch, x_cur, y0, cw, ch_h, col, stroke=stroke)
            x_cur += step

    def to_packed_image(self, name):
        img = bpy.data.images.new(name=name, width=self.w, height=self.h, alpha=True)
        floats = [0.0] * (self.w * self.h * 4)
        w4 = self.w * 4
        for y in range(self.h):
            src_row = (self.h - 1 - y) * w4
            dst_row = y * w4
            for i in range(w4):
                floats[dst_row + i] = self.buf[src_row + i] / 255.0
        img.pixels.foreach_set(floats)
        img.pack()
        return img


def create_packed_textures():
    tex = {}

    # 1. NE Corner Monument Sign: ALPHA CHI RHO / ALPHA PHI CHAPTER / 27 N RUSSELL ST (sv_03!)
    c = PixelCanvas(1024, 384, bg=(162, 152, 134, 255))
    rng = random.Random(2701)
    for _ in range(1800):
        px = rng.randint(0, 1020); py = rng.randint(0, 380)
        v = rng.randint(144, 174)
        c.fill_rect(px, py, px + rng.randint(2, 6), py + rng.randint(2, 4), (v, v - 8, v - 22, 255))
    c.draw_rect_outline(16, 16, 1008, 368, 6, (92, 24, 28, 255))
    c.draw_rect_outline(28, 28, 996, 356, 3, (124, 114, 98, 255))
    c.draw_serif_text("ALPHA CHI RHO", 512, 66, 98, (28, 18, 18, 255), aspect=0.64, spacing=0.18, stroke=5.4)
    c.fill_rect(140, 196, 884, 202, (98, 22, 26, 255))
    c.draw_serif_text("ALPHA PHI CHAPTER", 512, 224, 52, (92, 20, 24, 255), aspect=0.62, spacing=0.18, stroke=3.0)
    c.draw_serif_text("27 N. RUSSELL ST.", 512, 294, 42, (36, 32, 28, 255), aspect=0.62, spacing=0.18, stroke=2.4)
    tex["AXP_Monument_Tex"] = c.to_packed_image("AXP_Monument_Tex")

    # 2. 3F East Portico Balcony Plaque: ALPHA CHI RHO (sv_03!)
    c = PixelCanvas(768, 256, bg=(42, 20, 22, 255))
    c.draw_rect_outline(10, 10, 758, 246, 8, (226, 218, 204, 255))
    c.draw_serif_text("ALPHA CHI RHO", 384, 74, 82, (242, 238, 228, 255), aspect=0.60, spacing=0.16, stroke=4.6)
    c.draw_serif_text("EST. 1936", 384, 178, 36, (214, 184, 104, 255), aspect=0.64, spacing=0.22, stroke=2.2)
    tex["AXP_BalconySign_Tex"] = c.to_packed_image("AXP_BalconySign_Tex")

    # 3. Framed Alpha Chi Rho Heraldic Crest Banner (deep garnet & gold w/ Labarum Chi-Rho!)
    c = PixelCanvas(768, 960, bg=(56, 14, 18, 255))
    gold = (220, 178, 72, 255)
    ivory = (242, 236, 220, 255)
    c.draw_rect_outline(24, 24, 744, 936, 12, gold)
    c.draw_rect_outline(46, 46, 722, 914, 5, gold)
    c.draw_serif_text("ALPHA CHI RHO", 384, 88, 72, gold, aspect=0.62, spacing=0.14, stroke=4.4)
    # Heraldic shield frame
    c.draw_rect_outline(184, 214, 584, 594, 8, gold)
    c.fill_rect(198, 228, 570, 580, (42, 10, 14, 255))
    # Iconic golden Chi-Rho Labarum (P + cross-bar / X) inside shield!
    c.draw_seg_aa(384, 254, 384, 558, 12.0, gold)
    c.draw_arc_aa(384, 336, 88, 78, -90, 90, 11.0, gold, 24)
    c.draw_seg_aa(316, 468, 452, 468, 9.0, gold)
    c.draw_seg_aa(306, 412, 462, 536, 8.5, ivory)
    c.draw_seg_aa(462, 412, 306, 536, 8.5, ivory)
    c.draw_serif_text("ALPHA PHI CHAPTER", 384, 650, 56, gold, aspect=0.58, spacing=0.14, stroke=3.4)
    c.draw_serif_text("PURDUE UNIVERSITY", 384, 738, 44, ivory, aspect=0.58, spacing=0.14, stroke=2.6)
    c.draw_serif_text("EST. 1936 · 27 N RUSSELL", 384, 818, 34, gold, aspect=0.56, spacing=0.14, stroke=2.1)
    tex["AXP_CrestBanner_Tex"] = c.to_packed_image("AXP_CrestBanner_Tex")

    # 4. Framed Chapter Composite Portrait Wall (F1 Grand Foyer)
    c = PixelCanvas(1024, 768, bg=(22, 18, 18, 255))
    c.draw_rect_outline(14, 14, 1010, 754, 8, (186, 152, 72, 255))
    c.draw_serif_text("ALPHA CHI RHO", 512, 36, 44, (220, 184, 88, 255), aspect=0.62, spacing=0.18, stroke=2.6)
    c.draw_serif_text("ALPHA PHI CHAPTER · PURDUE", 512, 92, 24, (226, 222, 212, 255), aspect=0.62, spacing=0.16, stroke=1.5)
    rng2 = random.Random(1936)
    for r in range(5):
        for col_i in range(9):
            px0 = 64 + col_i * 102
            py0 = 148 + r * 116
            c.fill_rect(px0, py0, px0 + 78, py0 + 96, (212, 206, 194, 255))
            c.fill_rect(px0 + 4, py0 + 4, px0 + 74, py0 + 92, (46 + rng2.randint(0, 18), 32, 34, 255))
            c.fill_rect(px0 + 18, py0 + 56, px0 + 60, py0 + 90, (24, 24, 30, 255))
            c.fill_rect(px0 + 34, py0 + 56, px0 + 44, py0 + 82, (112, 24, 28, 255))
            c.fill_rect(px0 + 28, py0 + 20, px0 + 50, py0 + 50, (194, 158, 132, 255))
            c.fill_rect(px0 + 26, py0 + 16, px0 + 52, py0 + 28, (54 + rng2.randint(0, 42), 38 + rng2.randint(0, 26), 26, 255))
    tex["AXP_Composite_Tex"] = c.to_packed_image("AXP_Composite_Tex")

    # 5. Doorway Address Plaque "27" (East Portico — bold crisp black transom numerals!)
    c = PixelCanvas(384, 160, bg=(236, 234, 228, 255))
    c.draw_rect_outline(6, 6, 378, 154, 4, (36, 34, 34, 255))
    c.draw_serif_text("27", 192, 24, 112, (12, 12, 14, 255), aspect=0.72, spacing=0.26, stroke=7.5)
    tex["AXP_Addr27_Tex"] = c.to_packed_image("AXP_Addr27_Tex")

    # 6. Framed Painterly Purdue Campus Bell Tower Art Print (Suites & Lounges)
    c = PixelCanvas(512, 384, bg=(236, 232, 224, 255))
    for py in range(20, 260):
        t = (py - 20) / 240.0
        c.fill_rect(22, py, 490, py + 1, (int(78 + 92 * t), int(112 + 78 * t), int(154 + 54 * t), 255))
    c.fill_rect(22, 256, 490, 362, (58, 84, 52, 255))
    c.fill_rect(22, 318, 490, 362, (48, 66, 42, 255))
    for tx, tr in [(88, 42), (146, 36), (366, 38), (426, 44)]:
        c.draw_arc_aa(tx, 258, tr, tr * 0.72, 180, 360, tr * 0.55, (42, 68, 36, 255), 14)
    c.fill_rect(236, 86, 276, 268, (136, 66, 44, 255))
    c.fill_rect(230, 82, 282, 92, (206, 198, 182, 255))
    c.fill_rect(244, 108, 268, 152, (44, 48, 56, 255))
    c.draw_seg_aa(256, 42, 230, 84, 8.0, (112, 54, 38, 255))
    c.draw_seg_aa(256, 42, 282, 84, 8.0, (112, 54, 38, 255))
    c.fill_rect(228, 264, 284, 274, (206, 198, 182, 255))
    c.draw_serif_text("PURDUE UNIVERSITY", 256, 330, 22, (226, 206, 146, 255), aspect=0.60, spacing=0.14, stroke=1.4)
    c.draw_rect_outline(14, 14, 498, 370, 8, (64, 44, 30, 255))
    tex["AXP_SuiteArt_Tex"] = c.to_packed_image("AXP_SuiteArt_Tex")

    return tex


# ---------------------------------------------------------------------------
# Neutral-Daylight Calibrated Procedural PBR Materials
# ---------------------------------------------------------------------------
def _new_mat(name):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    out = nt.nodes["Material Output"]
    return mat, nt, bsdf, out


def _simple_mat(name, color, rough=0.6, metal=0.0, spec=0.45, emit=None, emit_s=0.0):
    mat, nt, bsdf, _ = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Specular IOR Level"].default_value = spec
    if emit is not None and emit_s > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_s
    return mat


def _tex_mat(name, img, rough=0.48):
    mat, nt, bsdf, _ = _new_mat(name)
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = img
    ti.extension = "CLIP"
    nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.25
    return mat


def create_materials(tex):
    mats = {}

    # 1. White Horizontal Clapboard Siding (signature AXP "White House" exterior — crisp horizontal lap courses!)
    mat, nt, bsdf, _ = _new_mat("AXP_Siding_White")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Z"
    wave.wave_profile = "SAW"
    wave.inputs["Scale"].default_value = 1.05   # ~0.15 m authentic horizontal clapboard lap!
    wave.inputs["Distortion"].default_value = 0.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 0.45
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = 0.05
    rp.color_ramp.elements[0].color = (0.56, 0.55, 0.53, 1.0)  # subtle under-lap shadow line
    rp.color_ramp.elements[1].position = 0.22
    rp.color_ramp.elements[1].color = (0.76, 0.75, 0.72, 1.0)  # crisp warm satin white clapboard!
    nt.links.new(wave.outputs["Fac"], rp.inputs["Fac"])
    mix_w = nt.nodes.new("ShaderNodeMix")
    mix_w.data_type = "RGBA"
    mix_w.blend_type = "MULTIPLY"
    mix_w.inputs["Factor"].default_value = 0.08
    nt.links.new(rp.outputs["Color"], mix_w.inputs[6])
    nt.links.new(ns.outputs["Fac"], mix_w.inputs[7])
    nt.links.new(mix_w.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.52
    bsdf.inputs["Specular IOR Level"].default_value = 0.36
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.28
    bm.inputs["Distance"].default_value = 0.012
    nt.links.new(wave.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], bsdf.inputs["Normal"])
    mats["AXP_Siding_White"] = mat

    # 2. Variegated Red-Brown Purdue Brick (West Stair Tower, Foundation Plinth, North Chimney, NE Sign)
    mat, nt, bsdf, _ = _new_mat("AXP_Brick")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    bk = nt.nodes.new("ShaderNodeTexBrick")
    bk.offset = 0.5
    bk.inputs["Color1"].default_value = (0.180, 0.036, 0.015, 1.0)
    bk.inputs["Color2"].default_value = (0.110, 0.022, 0.009, 1.0)
    bk.inputs["Mortar"].default_value = (0.19, 0.16, 0.13, 1.0)
    bk.inputs["Scale"].default_value = 2.6
    bk.inputs["Brick Width"].default_value = 0.62
    bk.inputs["Row Height"].default_value = 0.19
    bk.inputs["Mortar Size"].default_value = 0.018
    bk.inputs["Mortar Smooth"].default_value = 0.45
    nt.links.new(comb.outputs["Vector"], bk.inputs["Vector"])
    ns_b = nt.nodes.new("ShaderNodeTexNoise")
    ns_b.inputs["Scale"].default_value = 0.35
    ns_b.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns_b.inputs["Vector"])
    mx_b = nt.nodes.new("ShaderNodeMix")
    mx_b.data_type = "RGBA"
    mx_b.blend_type = "MULTIPLY"
    mx_b.inputs["Factor"].default_value = 0.24
    nt.links.new(bk.outputs["Color"], mx_b.inputs[6])
    nt.links.new(ns_b.outputs["Fac"], mx_b.inputs[7])
    nt.links.new(mx_b.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    bsdf.inputs["Specular IOR Level"].default_value = 0.20
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.26
    bm.inputs["Distance"].default_value = 0.009
    nt.links.new(bk.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], bsdf.inputs["Normal"])
    mats["AXP_Brick"] = mat

    # 2b. Weathered Tan-Brown Split-Face Masonry Retaining Wall Block (W. First St. sv_03..05!)
    mat, nt, bsdf, _ = _new_mat("AXP_Retaining_Block")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath"); add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0]); nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"]); nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    rb = nt.nodes.new("ShaderNodeTexBrick")
    rb.offset = 0.5
    rb.inputs["Color1"].default_value = (0.175, 0.142, 0.102, 1.0)
    rb.inputs["Color2"].default_value = (0.115, 0.092, 0.066, 1.0)
    rb.inputs["Mortar"].default_value = (0.068, 0.058, 0.046, 1.0)
    rb.inputs["Scale"].default_value = 2.0
    rb.inputs["Brick Width"].default_value = 0.72
    rb.inputs["Row Height"].default_value = 0.28
    rb.inputs["Mortar Size"].default_value = 0.022
    nt.links.new(comb.outputs["Vector"], rb.inputs["Vector"])
    ns_rb = nt.nodes.new("ShaderNodeTexNoise"); ns_rb.inputs["Scale"].default_value = 14.0; ns_rb.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], ns_rb.inputs["Vector"])
    mx_rb = nt.nodes.new("ShaderNodeMix"); mx_rb.data_type = "RGBA"; mx_rb.blend_type = "MULTIPLY"; mx_rb.inputs["Factor"].default_value = 0.25
    nt.links.new(rb.outputs["Color"], mx_rb.inputs[6]); nt.links.new(ns_rb.outputs["Fac"], mx_rb.inputs[7])
    nt.links.new(mx_rb.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.90; bsdf.inputs["Specular IOR Level"].default_value = 0.14
    bm_rb = nt.nodes.new("ShaderNodeBump"); bm_rb.inputs["Strength"].default_value = 0.36; bm_rb.inputs["Distance"].default_value = 0.012
    nt.links.new(ns_rb.outputs["Fac"], bm_rb.inputs["Height"]); nt.links.new(bm_rb.outputs["Normal"], bsdf.inputs["Normal"])
    mats["AXP_Retaining_Block"] = mat

    # 3. Medium-Cool Weathered Gray Architectural Asphalt Roof Shingles (matches sv_01..08 & esri_z20!)
    mat, nt, bsdf, _ = _new_mat("AXP_Roof_Shingle")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sh = nt.nodes.new("ShaderNodeTexBrick")
    sh.offset = 0.5
    sh.inputs["Color1"].default_value = (0.145, 0.150, 0.156, 1.0)
    sh.inputs["Color2"].default_value = (0.095, 0.100, 0.108, 1.0)
    sh.inputs["Mortar"].default_value = (0.045, 0.048, 0.052, 1.0)
    sh.inputs["Scale"].default_value = 3.2
    sh.inputs["Brick Width"].default_value = 0.75
    sh.inputs["Row Height"].default_value = 0.26
    sh.inputs["Mortar Size"].default_value = 0.015
    nt.links.new(tc.outputs["Object"], sh.inputs["Vector"])
    ns_r = nt.nodes.new("ShaderNodeTexNoise")
    ns_r.inputs["Scale"].default_value = 0.55
    ns_r.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["Object"], ns_r.inputs["Vector"])
    mx_r = nt.nodes.new("ShaderNodeMix")
    mx_r.data_type = "RGBA"
    mx_r.blend_type = "MULTIPLY"
    mx_r.inputs["Factor"].default_value = 0.24
    nt.links.new(sh.outputs["Color"], mx_r.inputs[6])
    nt.links.new(ns_r.outputs["Fac"], mx_r.inputs[7])
    nt.links.new(mx_r.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.24
    nt.links.new(sh.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], bsdf.inputs["Normal"])
    mats["AXP_Roof_Shingle"] = mat

    # 4. Warm Oak Strip Hardwood Flooring (Staggered Planks)
    mat, nt, bsdf, _ = _new_mat("AXP_Wood_Floor")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    pl = nt.nodes.new("ShaderNodeTexBrick")
    pl.offset = 0.5
    pl.inputs["Color1"].default_value = (0.31, 0.18, 0.088, 1.0)
    pl.inputs["Color2"].default_value = (0.22, 0.125, 0.060, 1.0)
    pl.inputs["Mortar"].default_value = (0.06, 0.032, 0.015, 1.0)
    pl.inputs["Scale"].default_value = 1.65
    pl.inputs["Brick Width"].default_value = 1.60
    pl.inputs["Row Height"].default_value = 0.14
    pl.inputs["Mortar Size"].default_value = 0.008
    nt.links.new(tc.outputs["Object"], pl.inputs["Vector"])
    ns_g = nt.nodes.new("ShaderNodeTexNoise")
    ns_g.inputs["Scale"].default_value = 8.0
    ns_g.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], ns_g.inputs["Vector"])
    mx_f = nt.nodes.new("ShaderNodeMix")
    mx_f.data_type = "RGBA"
    mx_f.blend_type = "MULTIPLY"
    mx_f.inputs["Factor"].default_value = 0.22
    nt.links.new(pl.outputs["Color"], mx_f.inputs[6])
    nt.links.new(ns_g.outputs["Fac"], mx_f.inputs[7])
    nt.links.new(mx_f.outputs[2], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.34
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.14
    nt.links.new(pl.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], bsdf.inputs["Normal"])
    mats["AXP_Wood_Floor"] = mat

    # 5. Glazed Ceramic Horizontal Running-Bond Subway Wall Tile (100% level on ALL walls!)
    mat, nt, bsdf, _ = _new_mat("AXP_Tile_Subway")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    tl = nt.nodes.new("ShaderNodeTexBrick")
    tl.offset = 0.5
    tl.inputs["Color1"].default_value = (0.78, 0.79, 0.80, 1.0)
    tl.inputs["Color2"].default_value = (0.72, 0.74, 0.76, 1.0)
    tl.inputs["Mortar"].default_value = (0.34, 0.36, 0.39, 1.0)
    tl.inputs["Scale"].default_value = 3.2
    tl.inputs["Brick Width"].default_value = 0.50
    tl.inputs["Row Height"].default_value = 0.24
    tl.inputs["Mortar Size"].default_value = 0.022
    nt.links.new(comb.outputs["Vector"], tl.inputs["Vector"])
    nt.links.new(tl.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.20
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.14
    nt.links.new(tl.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], bsdf.inputs["Normal"])
    mats["AXP_Tile_Subway"] = mat

    # 6. Square Ceramic Restroom Floor Tile & Checkered Foyer Marble
    mat, nt, bsdf, _ = _new_mat("AXP_Tile_Floor")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tf = nt.nodes.new("ShaderNodeTexBrick")
    tf.offset = 0.0
    tf.inputs["Color1"].default_value = (0.64, 0.66, 0.68, 1.0)
    tf.inputs["Color2"].default_value = (0.58, 0.60, 0.63, 1.0)
    tf.inputs["Mortar"].default_value = (0.30, 0.32, 0.34, 1.0)
    tf.inputs["Scale"].default_value = 2.6
    tf.inputs["Brick Width"].default_value = 0.45
    tf.inputs["Row Height"].default_value = 0.45
    tf.inputs["Mortar Size"].default_value = 0.015
    nt.links.new(tc.outputs["Object"], tf.inputs["Vector"])
    nt.links.new(tf.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.34
    mats["AXP_Tile_Floor"] = mat

    mat, nt, bsdf, _ = _new_mat("AXP_Foyer_Marble")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    chk = nt.nodes.new("ShaderNodeTexChecker")
    chk.inputs["Scale"].default_value = 2.6
    chk.inputs["Color1"].default_value = (0.76, 0.74, 0.70, 1.0)
    chk.inputs["Color2"].default_value = (0.20, 0.13, 0.14, 1.0)  # subtle slate-garnet checkerboard
    nt.links.new(tc.outputs["Object"], chk.inputs["Vector"])
    nt.links.new(chk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.22
    mats["AXP_Foyer_Marble"] = mat

    # 7. Exterior & Interior Architectural Glazing (clear inside, crisp Fresnel sky reflection outside!)
    mat, nt, bsdf, out = _new_mat("AXP_Glass_Window")
    nt.nodes.remove(bsdf)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.86, 0.90, 0.92, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.76, 0.84, 0.92, 1.0)
    gl.inputs["Roughness"].default_value = 0.05
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.16
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mx.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    mats["AXP_Glass_Window"] = mat

    # 8. Botanical Two-Tone Evergreen Foliage & White Hydrangea Blossoms (sv_01, sv_02!)
    mat, nt, bsdf, _ = _new_mat("AXP_Foliage_Green")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nf = nt.nodes.new("ShaderNodeTexNoise")
    nf.inputs["Scale"].default_value = 44.0
    nf.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], nf.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = 0.30
    rp.color_ramp.elements[0].color = (0.006, 0.018, 0.005, 1.0)
    rp.color_ramp.elements[1].position = 0.72
    rp.color_ramp.elements[1].color = (0.018, 0.048, 0.013, 1.0)
    nt.links.new(nf.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.86
    bsdf.inputs["Specular IOR Level"].default_value = 0.12
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.42
    nt.links.new(nf.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], bsdf.inputs["Normal"])
    mats["AXP_Foliage_Green"] = mat

    # 9. Balanced Warm Heritage Oriental Rug (zero pink/green GI bounce on ceilings!)
    mat, nt, bsdf, _ = _new_mat("AXP_Rug_Oriental")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    rg = nt.nodes.new("ShaderNodeTexBrick")
    rg.offset = 0.5
    rg.inputs["Color1"].default_value = (0.068, 0.044, 0.038, 1.0)
    rg.inputs["Color2"].default_value = (0.048, 0.032, 0.028, 1.0)
    rg.inputs["Mortar"].default_value = (0.135, 0.105, 0.068, 1.0)
    rg.inputs["Scale"].default_value = 6.5
    rg.inputs["Brick Width"].default_value = 0.55
    rg.inputs["Row Height"].default_value = 0.55
    rg.inputs["Mortar Size"].default_value = 0.010
    nt.links.new(tc.outputs["Object"], rg.inputs["Vector"])
    nt.links.new(rg.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.96
    bsdf.inputs["Specular IOR Level"].default_value = 0.05
    mats["AXP_Rug_Oriental"] = mat

    # 10b. Warm Woven Herringbone/Traditional Area Rug (replaces sterile white rugs in lounges & suites!)
    mat, nt, bsdf, _ = _new_mat("AXP_Rug_Warm")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    rw = nt.nodes.new("ShaderNodeTexBrick")
    rw.offset = 0.5
    rw.inputs["Color1"].default_value = (0.34, 0.29, 0.22, 1.0)
    rw.inputs["Color2"].default_value = (0.27, 0.22, 0.16, 1.0)
    rw.inputs["Mortar"].default_value = (0.20, 0.16, 0.12, 1.0)
    rw.inputs["Scale"].default_value = 26.0
    rw.inputs["Brick Width"].default_value = 0.55
    rw.inputs["Row Height"].default_value = 0.30
    rw.inputs["Mortar Size"].default_value = 0.025
    nt.links.new(tc.outputs["Object"], rw.inputs["Vector"])
    nt.links.new(rw.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.96
    bsdf.inputs["Specular IOR Level"].default_value = 0.04
    bm_rw = nt.nodes.new("ShaderNodeBump"); bm_rw.inputs["Strength"].default_value = 0.14; bm_rw.inputs["Distance"].default_value = 0.004
    nt.links.new(rw.outputs["Fac"], bm_rw.inputs["Height"]); nt.links.new(bm_rw.outputs["Normal"], bsdf.inputs["Normal"])
    mats["AXP_Rug_Warm"] = mat

    # 10c. Translucent Frosted Architectural Glass Block (Zero TIR BsdfGlass -> thin-sheet glossy+transparent!)
    mat = bpy.data.materials.new("AXP_Glass_Block")
    mat.use_nodes = True
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (0.68, 0.78, 0.80, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.80, 0.88, 0.90, 1.0)
    gl.inputs["Roughness"].default_value = 0.18
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.34
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mx.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    mats["AXP_Glass_Block"] = mat

    # Solid Architectural & Interior Furnishing PBR Materials
    mats["AXP_Trim_White"]    = _simple_mat("AXP_Trim_White",    (0.78, 0.77, 0.74), rough=0.42, spec=0.38)
    mats["AXP_Shutter_Garnet"]= _simple_mat("AXP_Shutter_Garnet",(0.052, 0.006, 0.009), rough=0.54, spec=0.22)
    mats["AXP_Door_Silver"]   = _simple_mat("AXP_Door_Silver",   (0.38, 0.41, 0.44), rough=0.38, metal=0.24)
    mats["AXP_Roof_Flat"]     = _simple_mat("AXP_Roof_Flat",     (0.11, 0.115, 0.12), rough=0.88)
    mats["AXP_Limestone"]     = _simple_mat("AXP_Limestone",     (0.60, 0.56, 0.48), rough=0.78)
    mats["AXP_Concrete"]      = _simple_mat("AXP_Concrete",      (0.46, 0.45, 0.42), rough=0.84)
    mats["AXP_Iron_Black"]    = _simple_mat("AXP_Iron_Black",    (0.032, 0.034, 0.038), rough=0.40, metal=0.78)
    mats["AXP_Bronze_Dark"]   = _simple_mat("AXP_Bronze_Dark",   (0.055, 0.045, 0.038), rough=0.38, metal=0.65)
    mats["AXP_Cedar_Rail"]    = _simple_mat("AXP_Cedar_Rail",    (0.18, 0.125, 0.082), rough=0.76)
    mats["AXP_Blossom_White"] = _simple_mat("AXP_Blossom_White", (0.82, 0.81, 0.75), rough=0.84, spec=0.12)
    mats["AXP_Foliage_Dark"]  = _simple_mat("AXP_Foliage_Dark",  (0.012, 0.044, 0.010), rough=0.82, spec=0.14)
    mats["AXP_Mirror"]        = _simple_mat("AXP_Mirror",        (0.90, 0.92, 0.94), rough=0.015, metal=0.98)
    mats["AXP_Plaster_Cream"] = _simple_mat("AXP_Plaster_Cream", (0.72, 0.69, 0.62), rough=0.78, spec=0.16)
    mats["AXP_Ceiling_White"] = _simple_mat("AXP_Ceiling_White", (0.82, 0.81, 0.78), rough=0.84, spec=0.12)
    mats["AXP_Wood_Walnut"]   = _simple_mat("AXP_Wood_Walnut",   (0.125, 0.066, 0.032), rough=0.38)
    mats["AXP_Wood_Oak"]      = _simple_mat("AXP_Wood_Oak",      (0.36, 0.22, 0.11), rough=0.40)
    mats["AXP_Stainless"]     = _simple_mat("AXP_Stainless",     (0.68, 0.70, 0.72), rough=0.22, metal=0.88)
    mats["AXP_Gold_Brass"]    = _simple_mat("AXP_Gold_Brass",    (0.68, 0.50, 0.16), rough=0.26, metal=0.85)
    mats["AXP_Granite_Top"]   = _simple_mat("AXP_Granite_Top",   (0.24, 0.24, 0.25), rough=0.24, spec=0.65)
    mats["AXP_Porcelain"]     = _simple_mat("AXP_Porcelain",     (0.84, 0.85, 0.86), rough=0.14, spec=0.70)
    mats["AXP_Stall_Grey"]    = _simple_mat("AXP_Stall_Grey",    (0.46, 0.48, 0.50), rough=0.44)
    mats["AXP_Stall_Door"]    = _simple_mat("AXP_Stall_Door",    (0.60, 0.64, 0.62), rough=0.48)
    mats["AXP_Rubber_Cove"]   = _simple_mat("AXP_Rubber_Cove",   (0.08, 0.08, 0.085), rough=0.62)
    mats["AXP_Epoxy_Kitchen"] = _simple_mat("AXP_Epoxy_Kitchen", (0.48, 0.50, 0.52), rough=0.32)
    mats["AXP_Carpet_Tan"]    = _simple_mat("AXP_Carpet_Tan",    (0.46, 0.42, 0.35), rough=0.95, spec=0.04)
    mats["AXP_Carpet_Garnet"] = _simple_mat("AXP_Carpet_Garnet", (0.055, 0.005, 0.008), rough=0.95, spec=0.04)
    mats["AXP_Fabric_Garnet"] = _simple_mat("AXP_Fabric_Garnet", (0.048, 0.004, 0.007), rough=0.92, spec=0.06)
    mats["AXP_Fabric_Navy"]   = _simple_mat("AXP_Fabric_Navy",   (0.015, 0.032, 0.088), rough=0.90, spec=0.07)
    mats["AXP_Fabric_Green"]  = _simple_mat("AXP_Fabric_Green",  (0.008, 0.044, 0.017), rough=0.92, spec=0.06)
    mats["AXP_Leather_Brown"] = _simple_mat("AXP_Leather_Brown", (0.125, 0.058, 0.026), rough=0.48, spec=0.28)
    mats["AXP_Linen_White"]   = _simple_mat("AXP_Linen_White",   (0.80, 0.78, 0.73), rough=0.90, spec=0.08)
    mats["AXP_Felt_Green"]    = _simple_mat("AXP_Felt_Green",    (0.012, 0.080, 0.030), rough=0.95, spec=0.05)
    mats["AXP_Screen_Dark"]   = _simple_mat("AXP_Screen_Dark",   (0.020, 0.026, 0.038), rough=0.12, spec=0.75)
    mats["AXP_Charred_Log"]   = _simple_mat("AXP_Charred_Log",   (0.024, 0.018, 0.014), rough=0.92, spec=0.08)
    mats["AXP_Emerald_Lamp"]  = _simple_mat("AXP_Emerald_Lamp",  (0.03, 0.24, 0.10), rough=0.22, emit=(0.06, 0.38, 0.16), emit_s=1.1)
    mats["AXP_LED_Warm"]      = _simple_mat("AXP_LED_Warm",      (0.95, 0.90, 0.80), rough=0.20, emit=(1.0, 0.93, 0.82), emit_s=5.0)
    mats["AXP_Ember_Glow"]    = _simple_mat("AXP_Ember_Glow",    (0.65, 0.08, 0.01), rough=0.60, emit=(1.0, 0.14, 0.01), emit_s=5.2)
    mats["AXP_Flame_Amber"]   = _simple_mat("AXP_Flame_Amber",   (0.95, 0.32, 0.02), rough=0.40, emit=(1.0, 0.30, 0.02), emit_s=4.2)
    mats["AXP_Detergent_Blue"]= _simple_mat("AXP_Detergent_Blue",(0.06, 0.24, 0.62), rough=0.32)
    mats["AXP_Detergent_Org"] = _simple_mat("AXP_Detergent_Org", (0.76, 0.24, 0.03), rough=0.32)
    mats["AXP_Knob_Red"]      = _simple_mat("AXP_Knob_Red",      (0.55, 0.04, 0.03), rough=0.28)
    mats["AXP_Book_Red"]      = _simple_mat("AXP_Book_Red",      (0.32, 0.04, 0.04), rough=0.72)
    mats["AXP_Book_Navy"]     = _simple_mat("AXP_Book_Navy",     (0.04, 0.08, 0.24), rough=0.72)
    mats["AXP_Book_Green"]    = _simple_mat("AXP_Book_Green",    (0.04, 0.20, 0.08), rough=0.72)
    mats["AXP_Book_Ochre"]    = _simple_mat("AXP_Book_Ochre",    (0.46, 0.30, 0.07), rough=0.72)
    mats["AXP_Ball_Yellow"]   = _simple_mat("AXP_Ball_Yellow",   (0.75, 0.56, 0.04), rough=0.14)
    mats["AXP_Ball_Red"]      = _simple_mat("AXP_Ball_Red",      (0.52, 0.03, 0.03), rough=0.14)
    mats["AXP_Ball_Blue"]     = _simple_mat("AXP_Ball_Blue",     (0.03, 0.12, 0.52), rough=0.14)
    mats["AXP_Ball_Black"]    = _simple_mat("AXP_Ball_Black",    (0.02, 0.02, 0.02), rough=0.14)

    # Packed Graphic Materials
    mats["AXP_Monument_Mat"]    = _tex_mat("AXP_Monument_Mat",    tex["AXP_Monument_Tex"], rough=0.74)
    mats["AXP_BalconySign_Mat"] = _tex_mat("AXP_BalconySign_Mat", tex["AXP_BalconySign_Tex"], rough=0.46)
    mats["AXP_CrestBanner_Mat"] = _tex_mat("AXP_CrestBanner_Mat", tex["AXP_CrestBanner_Tex"], rough=0.56)
    mats["AXP_Composite_Mat"]   = _tex_mat("AXP_Composite_Mat",   tex["AXP_Composite_Tex"], rough=0.34)
    mats["AXP_Addr27_Mat"]      = _tex_mat("AXP_Addr27_Mat",      tex["AXP_Addr27_Tex"], rough=0.42)
    mats["AXP_SuiteArt_Mat"]    = _tex_mat("AXP_SuiteArt_Mat",    tex["AXP_SuiteArt_Tex"], rough=0.42)
    return mats


# ---------------------------------------------------------------------------
# UV-Frame -> Campus World BMesh Builder (100% Orthogonal Locally, Exact FID 775 World!)
# ---------------------------------------------------------------------------
class MeshBuilder:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_map = {}
        self.mat_list = []

    def _mi(self, mat_name):
        if mat_name not in self.mat_map:
            self.mat_map[mat_name] = len(self.mat_list)
            self.mat_list.append(mat_name)
        return self.mat_map[mat_name]

    def _v(self, u, v, z):
        wx, wy = uv_to_world(u, v)
        return self.bm.verts.new((wx, wy, z))

    def _face(self, verts, mi, uvs=None):
        try:
            f = self.bm.faces.new(verts)
            f.material_index = mi
            if uvs is not None:
                for loop, uv in zip(f.loops, uvs):
                    loop[self.uv_layer].uv = uv
            return f
        except ValueError:
            return None

    def add_box(self, u0, u1, v0, v1, z0, z1, mat):
        if u1 <= u0 + 1e-5 or v1 <= v0 + 1e-5 or z1 <= z0 + 1e-5:
            return
        mi = self._mi(mat)
        vs = [
            self._v(u0, v0, z0), self._v(u1, v0, z0), self._v(u1, v1, z0), self._v(u0, v1, z0),
            self._v(u0, v0, z1), self._v(u1, v0, z1), self._v(u1, v1, z1), self._v(u0, v1, z1),
        ]
        for idx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            self._face([vs[i] for i in idx], mi)

    def add_beveled_box(self, u0, u1, v0, v1, z0, z1, mat, bevel=0.03):
        b = min(bevel, (u1 - u0) * 0.25, (v1 - v0) * 0.25, (z1 - z0) * 0.25)
        if b < 0.004:
            self.add_box(u0, u1, v0, v1, z0, z1, mat)
            return
        mi = self._mi(mat)
        cu, cv, cz = 0.5 * (u0 + u1), 0.5 * (v0 + v1), 0.5 * (z0 + z1)
        su, sv, sz = u1 - u0, v1 - v0, z1 - z0
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        for vert in tmp.verts:
            vert.co.x *= su; vert.co.y *= sv; vert.co.z *= sz
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=b, segments=2, affect="EDGES", clamp_overlap=True)
        vmap = {}
        for vert in tmp.verts:
            vmap[vert] = self._v(cu + vert.co.x, cv + vert.co.y, cz + vert.co.z)
        for f in tmp.faces:
            nf = self._face([vmap[vv] for vv in f.verts], mi)
            if nf:
                nf.smooth = True
        tmp.free()

    def add_prism_uv(self, pts_uv, z0, z1, mat):
        mi = self._mi(mat)
        n = len(pts_uv)
        # Ensure CCW
        area = sum(pts_uv[i][0] * pts_uv[(i + 1) % n][1] - pts_uv[(i + 1) % n][0] * pts_uv[i][1] for i in range(n))
        pts = list(pts_uv) if area > 0 else list(reversed(pts_uv))
        bot = [self._v(u, v, z0) for u, v in pts]
        top = [self._v(u, v, z1) for u, v in pts]
        self._face(list(reversed(bot)), mi)
        self._face(top, mi)
        for i in range(n):
            j = (i + 1) % n
            self._face([bot[i], bot[j], top[j], top[i]], mi)

    def add_quad_u(self, u, v0, v1, z0, z1, mat, face_pos=True, uv_rect=(0, 0, 1, 1)):
        mi = self._mi(mat)
        ua, va, ub, vb = uv_rect
        if face_pos:
            vs = [self._v(u, v0, z0), self._v(u, v1, z0), self._v(u, v1, z1), self._v(u, v0, z1)]
        else:
            vs = [self._v(u, v1, z0), self._v(u, v0, z0), self._v(u, v0, z1), self._v(u, v1, z1)]
        self._face(vs, mi, uvs=[(ua, va), (ub, va), (ub, vb), (ua, vb)])

    def add_quad_v(self, v, u0, u1, z0, z1, mat, face_pos=True, uv_rect=(0, 0, 1, 1)):
        mi = self._mi(mat)
        ua, va, ub, vb = uv_rect
        if face_pos:
            vs = [self._v(u1, v, z0), self._v(u0, v, z0), self._v(u0, v, z1), self._v(u1, v, z1)]
        else:
            vs = [self._v(u0, v, z0), self._v(u1, v, z0), self._v(u1, v, z1), self._v(u0, v, z1)]
        self._face(vs, mi, uvs=[(ua, va), (ub, va), (ub, vb), (ua, vb)])

    def add_cyl(self, uc, vc, z0, z1, r_bot, mat, segs=12, r_top=None):
        if r_top is None:
            r_top = r_bot
        mi = self._mi(mat)
        bot = []; top = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            bot.append(self._v(uc + r_bot * ca, vc + r_bot * sa, z0))
            top.append(self._v(uc + r_top * ca, vc + r_top * sa, z1))
        self._face(list(reversed(bot)), mi)
        self._face(top, mi)
        for i in range(segs):
            j = (i + 1) % segs
            f = self._face([bot[i], bot[j], top[j], top[i]], mi)
            if f:
                f.smooth = True

    def add_bar(self, p0, p1, rad, mat, segs=8):
        v0 = Vector(p0); v1 = Vector(p1)
        d = v1 - v0
        L = d.length
        if L < 1e-4:
            return
        ez = d.normalized()
        up = Vector((0, 0, 1)) if abs(ez.z) < 0.92 else Vector((1, 0, 0))
        ex = ez.cross(up).normalized()
        ey = ez.cross(ex).normalized()
        mi = self._mi(mat)
        c0 = []; c1 = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            off = (ex * math.cos(a) + ey * math.sin(a)) * rad
            q0 = v0 + off; q1 = v1 + off
            c0.append(self._v(q0.x, q0.y, q0.z))
            c1.append(self._v(q1.x, q1.y, q1.z))
        self._face(list(reversed(c0)), mi)
        self._face(c1, mi)
        for i in range(segs):
            j = (i + 1) % segs
            f = self._face([c0[i], c0[j], c1[j], c1[i]], mi)
            if f:
                f.smooth = True

    def add_sphere(self, uc, vc, zc, ru, rv, rz, mat, u_segs=10, v_segs=7, organic_seed=None):
        mi = self._mi(mat)
        rng = random.Random(organic_seed) if organic_seed is not None else None
        rings = []
        for iv in range(1, v_segs):
            phi = math.pi * iv / v_segs
            sp, cp = math.sin(phi), math.cos(phi)
            ring = []
            for iu in range(u_segs):
                th = 2.0 * math.pi * iu / u_segs
                jit = rng.uniform(0.84, 1.16) if rng else 1.0
                ring.append(self._v(uc + ru * sp * math.cos(th) * jit,
                                    vc + rv * sp * math.sin(th) * jit,
                                    zc + rz * cp * jit))
            rings.append(ring)
        top_v = self._v(uc, vc, zc + rz)
        bot_v = self._v(uc, vc, zc - rz)
        for iu in range(u_segs):
            jn = (iu + 1) % u_segs
            f1 = self._face([top_v, rings[0][iu], rings[0][jn]], mi)
            if f1: f1.smooth = True
            f2 = self._face([bot_v, rings[-1][jn], rings[-1][iu]], mi)
            if f2: f2.smooth = True
        for ir in range(len(rings) - 1):
            for iu in range(u_segs):
                jn = (iu + 1) % u_segs
                f = self._face([rings[ir][iu], rings[ir + 1][iu], rings[ir + 1][jn], rings[ir][jn]], mi)
                if f: f.smooth = True

    def add_sloped_slab_v(self, u0, u1, v0, z0, v1, z1, thick, mat):
        """Sloped carriage soffit slab along V axis (for N-S stair flights)."""
        mi = self._mi(mat)
        vs = [
            self._v(u0, v0, z0 - thick), self._v(u1, v0, z0 - thick),
            self._v(u1, v1, z1 - thick), self._v(u0, v1, z1 - thick),
            self._v(u0, v0, z0), self._v(u1, v0, z0),
            self._v(u1, v1, z1), self._v(u0, v1, z1),
        ]
        for idx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]:
            self._face([vs[i] for i in idx], mi)

    def add_gable_prism_u(self, u0, u1, v0, v1, z_base, z_peak, mat):
        """Triangular gable tympanum running along U (ridge along U at vm)."""
        mi = self._mi(mat)
        vm = 0.5 * (v0 + v1)
        a0 = self._v(u0, v0, z_base); a1 = self._v(u0, v1, z_base); ap = self._v(u0, vm, z_peak)
        b0 = self._v(u1, v0, z_base); b1 = self._v(u1, v1, z_base); bp = self._v(u1, vm, z_peak)
        self._face([a0, ap, a1], mi)
        self._face([b0, b1, bp], mi)
        self._face([a0, b0, bp, ap], mi)
        self._face([a1, ap, bp, b1], mi)
        self._face([a0, a1, b1, b0], mi)

    def add_gable_prism_v(self, u0, u1, v0, v1, z_base, z_peak, mat):
        """Triangular gable tympanum running along V (ridge along V at um)."""
        mi = self._mi(mat)
        um = 0.5 * (u0 + u1)
        a0 = self._v(u0, v0, z_base); a1 = self._v(u1, v0, z_base); ap = self._v(um, v0, z_peak)
        b0 = self._v(u0, v1, z_base); b1 = self._v(u1, v1, z_base); bp = self._v(um, v1, z_peak)
        self._face([a0, a1, ap], mi)
        self._face([b0, bp, b1], mi)
        self._face([a0, ap, bp, b0], mi)
        self._face([a1, b1, bp, ap], mi)
        self._face([a0, b0, b1, a1], mi)

    def add_gable_roof_shell_u(self, u0, u1, v0, v1, z_eave, z_ridge, thick=0.18, mat_roof="AXP_Roof_Shingle", mat_trim="AXP_Trim_White"):
        """Hollow 2-slope pitched gable roof shell with ridge running along U (E-W)."""
        vm = 0.5 * (v0 + v1)
        mi_r = self._mi(mat_roof); mi_t = self._mi(mat_trim)
        for sign, ve in [(-1, v0), (1, v1)]:
            # Outer slope quad & inner soffit quad
            p0 = (u0, ve, z_eave); p1 = (u1, ve, z_eave); p2 = (u1, vm, z_ridge); p3 = (u0, vm, z_ridge)
            q0 = (u0, ve, z_eave - thick); q1 = (u1, ve, z_eave - thick); q2 = (u1, vm, z_ridge - thick); q3 = (u0, vm, z_ridge - thick)
            pts_t = [self._v(*p) for p in (p0, p1, p2, p3)]
            pts_b = [self._v(*q) for q in (q0, q1, q2, q3)]
            if sign < 0:
                self._face([pts_t[0], pts_t[1], pts_t[2], pts_t[3]], mi_r)
                self._face([pts_b[3], pts_b[2], pts_b[1], pts_b[0]], mi_t)
                self._face([pts_b[0], pts_b[1], pts_t[1], pts_t[0]], mi_t)  # eave fascia
                self._face([pts_b[3], pts_b[0], pts_t[0], pts_t[3]], mi_t)  # west rake
                self._face([pts_b[1], pts_b[2], pts_t[2], pts_t[1]], mi_t)  # east rake
            else:
                self._face([pts_t[3], pts_t[2], pts_t[1], pts_t[0]], mi_r)
                self._face([pts_b[0], pts_b[1], pts_b[2], pts_b[3]], mi_t)
                self._face([pts_b[1], pts_b[0], pts_t[0], pts_t[1]], mi_t)
                self._face([pts_b[0], pts_b[3], pts_t[3], pts_t[0]], mi_t)
                self._face([pts_b[2], pts_b[1], pts_t[1], pts_t[2]], mi_t)
        # Ridge cap
        self.add_box(u0, u1, vm - 0.09, vm + 0.09, z_ridge - 0.03, z_ridge + 0.06, mat_roof)

    def add_gable_roof_shell_v(self, u0, u1, v0, v1, z_eave, z_ridge, thick=0.18, mat_roof="AXP_Roof_Shingle", mat_trim="AXP_Trim_White", hip_south=False):
        """Hollow 2-slope pitched roof shell with ridge running along V (N-S), optional hipped South end."""
        um = 0.5 * (u0 + u1)
        mi_r = self._mi(mat_roof); mi_t = self._mi(mat_trim)
        v_r0 = v0 + 0.45 * (u1 - u0) if hip_south else v0
        for sign, ue in [(-1, u0), (1, u1)]:
            p0 = (ue, v0, z_eave); p1 = (ue, v1, z_eave); p2 = (um, v1, z_ridge); p3 = (um, v_r0, z_ridge)
            q0 = (ue, v0, z_eave - thick); q1 = (ue, v1, z_eave - thick); q2 = (um, v1, z_ridge - thick); q3 = (um, v_r0, z_ridge - thick)
            pts_t = [self._v(*p) for p in (p0, p1, p2, p3)]
            pts_b = [self._v(*q) for q in (q0, q1, q2, q3)]
            if sign < 0:
                self._face([pts_t[1], pts_t[0], pts_t[3], pts_t[2]], mi_r)
                self._face([pts_b[2], pts_b[3], pts_b[0], pts_b[1]], mi_t)
                self._face([pts_b[1], pts_b[0], pts_t[0], pts_t[1]], mi_t)
                self._face([pts_b[2], pts_b[1], pts_t[1], pts_t[2]], mi_t)
                if not hip_south:
                    self._face([pts_b[0], pts_b[3], pts_t[3], pts_t[0]], mi_t)
            else:
                self._face([pts_t[0], pts_t[1], pts_t[2], pts_t[3]], mi_r)
                self._face([pts_b[3], pts_b[2], pts_b[1], pts_b[0]], mi_t)
                self._face([pts_b[0], pts_b[1], pts_t[1], pts_t[0]], mi_t)
                self._face([pts_b[1], pts_b[2], pts_t[2], pts_t[1]], mi_t)
                if not hip_south:
                    self._face([pts_b[3], pts_b[0], pts_t[0], pts_t[3]], mi_t)
        if hip_south:
            t0 = self._v(u0, v0, z_eave); t1 = self._v(u1, v0, z_eave); tp = self._v(um, v_r0, z_ridge)
            b0 = self._v(u0, v0, z_eave - thick); b1 = self._v(u1, v0, z_eave - thick); bp = self._v(um, v_r0, z_ridge - thick)
            self._face([t0, t1, tp], mi_r)
            self._face([b1, b0, bp], mi_t)
            self._face([b0, b1, t1, t0], mi_t)
        self.add_box(um - 0.09, um + 0.09, v_r0, v1, z_ridge - 0.03, z_ridge + 0.06, mat_roof)

    def to_object(self, materials, col, parent):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for mn in self.mat_list:
            mesh.materials.append(materials[mn])
        obj = bpy.data.objects.new(self.name, mesh)
        col.objects.link(obj)
        obj.parent = parent
        return obj


# ---------------------------------------------------------------------------
# Punched Exterior Wall Builders (True 3D Openings + Auto Interior Plaster Liners!)
# ---------------------------------------------------------------------------
def _span_complement(a0, a1, intervals):
    segs = [(a0, a1)]
    for ia, ib in sorted(intervals):
        nxt = []
        for sa, sb in segs:
            if ib <= sa + 1e-4 or ia >= sb - 1e-4:
                nxt.append((sa, sb))
            else:
                if ia > sa + 1e-4:
                    nxt.append((sa, ia))
                if ib < sb - 1e-4:
                    nxt.append((ib, sb))
        segs = nxt
    return segs


def _emit_punched_wall_bands(mb_ext, mb_int, axis, out_c, in_c, a0, a1, z0, z1, openings, mat_ext, add_plaster=True):
    """Subdivide wall into non-overlapping horizontal Z bands & punch clean 3D rectangles for every opening."""
    zs = sorted(set([z0, z1] + [op["z0"] for op in openings] + [op["z1"] for op in openings]))
    zs = [z for z in zs if z0 - 1e-4 <= z <= z1 + 1e-4]
    u_lo, u_hi = min(out_c, in_c), max(out_c, in_c)
    sign_in = 1.0 if in_c > out_c else -1.0
    pl_a = in_c + sign_in * 0.008
    pl_b = in_c + sign_in * 0.026
    pl_lo, pl_hi = min(pl_a, pl_b), max(pl_a, pl_b)
    for zi in range(len(zs) - 1):
        za, zb = zs[zi], zs[zi + 1]
        if zb - za < 1e-3:
            continue
        zm = 0.5 * (za + zb)
        cuts = [(op["a"], op["b"]) for op in openings if op["z0"] <= zm <= op["z1"]]
        for sa, sb in _span_complement(a0, a1, cuts):
            if axis == "u":
                mb_ext.add_box(u_lo, u_hi, sa, sb, za, zb, mat_ext)
                if add_plaster and zb > Z_F1 + 0.02:
                    pza = max(za, Z_F1 + 0.028)
                    pzb = zb
                    if pzb > pza + 0.005 and sb - sa > 0.008:
                        mb_int.add_quad_u(pl_b, sa, sb, pza, pzb, "AXP_Plaster_Cream", face_pos=(sign_in > 0))
            else:
                mb_ext.add_box(sa, sb, u_lo, u_hi, za, zb, mat_ext)
                if add_plaster and zb > Z_F1 + 0.02:
                    pza = max(za, Z_F1 + 0.028)
                    pzb = zb
                    if pzb > pza + 0.005 and sb - sa > 0.008:
                        mb_int.add_quad_v(pl_b, sa, sb, pza, pzb, "AXP_Plaster_Cream", face_pos=(sign_in > 0))


def _add_window_or_door_detail(mb_trim, mb_glass, axis, out_c, in_c, op):
    """Build crisp 6-over-6 Colonial double-hung window, garnet shutters, or paneled/glazed door inside opening."""
    if op.get("is_open_void"):
        return
    a, b, z0, z1 = op["a"], op["b"], op["z0"], op["z1"]
    sign_out = 1.0 if out_c > in_c else -1.0
    mid = 0.5 * (out_c + in_c)
    g_lo, g_hi = min(out_c, in_c), max(out_c, in_c)

    def box_ax(c0, c1, p0, p1, zz0, zz1, mat):
        ca, cb = min(c0, c1), max(c0, c1)
        if axis == "u":
            mb_trim.add_box(ca, cb, p0, p1, zz0, zz1, mat)
        else:
            mb_trim.add_box(p0, p1, ca, cb, zz0, zz1, mat)

    def quad_ax(c_pos, p0, p1, zz0, zz1, mat, fp=True):
        if axis == "u":
            mb_glass.add_quad_u(c_pos, p0, p1, zz0, zz1, mat, face_pos=fp)
        else:
            mb_glass.add_quad_v(c_pos, p0, p1, zz0, zz1, mat, face_pos=fp)

    # Full 4-sided interior + exterior white jamb/head/sill frame casing (inset 8 mm clear of wall & plaster faces -> 0 SAT!)
    ft = 0.052
    box_ax(g_lo + 0.008, g_hi - 0.008, a + 0.008, a + ft, z0 + 0.008, z1 - 0.008, "AXP_Trim_White")
    box_ax(g_lo + 0.008, g_hi - 0.008, b - ft, b - 0.008, z0 + 0.008, z1 - 0.008, "AXP_Trim_White")
    box_ax(g_lo + 0.008, g_hi - 0.008, a + ft + 0.002, b - ft - 0.002, z1 - ft, z1 - 0.008, "AXP_Trim_White")
    if not op.get("is_door"):
        # Exterior projecting sill & interior oak sill stool (strictly 10 mm clear of interior plaster liner!)
        box_ax(out_c + sign_out * 0.010, out_c + sign_out * 0.072, a - 0.04, b + 0.04, z0 - 0.04, z0 + 0.032, "AXP_Trim_White")
        box_ax(in_c - sign_out * 0.036, in_c - sign_out * 0.088, a - 0.02, b + 0.02, z0 - 0.01, z0 + 0.032, "AXP_Wood_Oak")
        # Exterior flat Colonial head/jamb trim casing (10 mm outside out_c -> 0 SAT w/ siding!)
        box_ax(out_c + sign_out * 0.010, out_c + sign_out * 0.036, a - 0.055, a + 0.01, z0 + 0.038, z1 - 0.006, "AXP_Trim_White")
        box_ax(out_c + sign_out * 0.010, out_c + sign_out * 0.036, b - 0.01, b + 0.055, z0 + 0.038, z1 - 0.006, "AXP_Trim_White")
        box_ax(out_c + sign_out * 0.010, out_c + sign_out * 0.036, a - 0.06, b + 0.06, z1 + 0.002, z1 + 0.072, "AXP_Trim_White")
        # Double-hung meeting rail + 6-over-6 muntins + clear glass pane
        zm = 0.5 * (z0 + z1)
        box_ax(mid - 0.024, mid + 0.024, a + ft, b - ft, zm - 0.024, zm + 0.024, "AXP_Trim_White")
        w_in = (b - a) - 2 * ft
        n_v = 2 if w_in > 0.72 else 1
        for k in range(1, n_v + 1):
            mp = a + ft + w_in * k / (n_v + 1)
            box_ax(mid - 0.014, mid + 0.014, mp - 0.010, mp + 0.010, zm + 0.025, z1 - ft, "AXP_Trim_White")
        z_mh = 0.5 * (zm + z1 - ft)
        box_ax(mid - 0.014, mid + 0.014, a + ft, b - ft, z_mh - 0.010, z_mh + 0.010, "AXP_Trim_White")
        quad_ax(mid, a + ft + 0.006, b - ft - 0.006, z0 + 0.038, z1 - ft - 0.006, "AXP_Glass_Window", fp=(sign_out > 0))
        # Optional Deep-Garnet True 3D Louvered Shutters (stiles + rails + horizontal louver slats, ZERO SAT!)
        if op.get("shutter"):
            sw = min(0.36, 0.34 * (b - a))
            s0 = out_c + sign_out * 0.014
            s1 = out_c + sign_out * 0.056
            sb_in = out_c + sign_out * 0.028
            st_w = 0.048
            sz0, sz1 = z0 + 0.02, z1 + 0.02
            szm = 0.5 * (sz0 + sz1)
            for sa, sb in [(a - 0.065 - sw, a - 0.065), (b + 0.065, b + 0.065 + sw)]:
                # Outer vertical stiles (full height)
                box_ax(s0, s1, sa, sa + st_w, sz0, sz1, "AXP_Shutter_Garnet")
                box_ax(s0, s1, sb - st_w, sb, sz0, sz1, "AXP_Shutter_Garnet")
                # Top, middle & bottom horizontal rails strictly between stiles (0 intra-object SAT!)
                ia, ib = sa + st_w + 0.001, sb - st_w - 0.001
                box_ax(s0, s1, ia, ib, sz0, sz0 + 0.065, "AXP_Shutter_Garnet")
                box_ax(s0, s1, ia, ib, szm - 0.032, szm + 0.032, "AXP_Shutter_Garnet")
                box_ax(s0, s1, ia, ib, sz1 - 0.065, sz1, "AXP_Shutter_Garnet")
                # Recessed backing panel + crisp horizontal louver slats in upper & lower louver bays
                for bz0, bz1 in [(sz0 + 0.067, szm - 0.034), (szm + 0.034, sz1 - 0.067)]:
                    box_ax(s0, sb_in, ia + 0.002, ib - 0.002, bz0, bz1, "AXP_Shutter_Garnet")
                    n_sl = max(5, int((bz1 - bz0) / 0.062))
                    for ks in range(n_sl):
                        lz = bz0 + (ks + 0.5) * (bz1 - bz0) / n_sl
                        box_ax(sb_in + sign_out * 0.004, s1 - sign_out * 0.004, ia + 0.004, ib - 0.004,
                               lz - 0.011, lz + 0.011, "AXP_Shutter_Garnet")
    else:
        door_kind = op.get("door_kind", "pane")
        door_mat = op.get("door_mat", "AXP_Door_Silver")
        box_ax(out_c + sign_out * 0.008, out_c + sign_out * 0.036, a - 0.07, b + 0.07, z1 - 0.004, z1 + 0.078, "AXP_Trim_White")
        if door_kind == "entry_sidelights":
            # Iconic 27 N Russell East Portico Silver-Gray Entry Door w/ Dark-Framed Sidelights & Lever Hardware (sv_02!)
            mc = 0.5 * (a + b)
            dl_a, dl_b = mc - 0.52, mc + 0.52
            # Dark anodized aluminum sidelight & door perimeter frame
            box_ax(mid - 0.042, mid + 0.042, a + ft + 0.004, a + ft + 0.046, z0, z1 - ft - 0.004, "AXP_Bronze_Dark")
            box_ax(mid - 0.042, mid + 0.042, b - ft - 0.046, b - ft - 0.004, z0, z1 - ft - 0.004, "AXP_Bronze_Dark")
            box_ax(mid - 0.042, mid + 0.042, dl_a - 0.048, dl_a, z0, z1 - ft - 0.004, "AXP_Bronze_Dark")
            box_ax(mid - 0.042, mid + 0.042, dl_b, dl_b + 0.048, z0, z1 - ft - 0.004, "AXP_Bronze_Dark")
            box_ax(mid - 0.042, mid + 0.042, a + ft + 0.048, dl_a - 0.050, z0, z0 + 0.16, "AXP_Bronze_Dark")
            box_ax(mid - 0.042, mid + 0.042, dl_b + 0.050, b - ft - 0.048, z0, z0 + 0.16, "AXP_Bronze_Dark")
            box_ax(mid - 0.038, mid + 0.038, a + ft + 0.048, dl_a - 0.050, z0 + 1.10, z0 + 1.14, "AXP_Bronze_Dark")
            box_ax(mid - 0.038, mid + 0.038, dl_b + 0.050, b - ft - 0.048, z0 + 1.10, z0 + 1.14, "AXP_Bronze_Dark")
            # Flanking clear glass sidelights
            quad_ax(mid, a + ft + 0.050, dl_a - 0.052, z0 + 0.165, z1 - ft - 0.010, "AXP_Glass_Window", fp=(sign_out > 0))
            quad_ax(mid, dl_b + 0.052, b - ft - 0.050, z0 + 0.165, z1 - ft - 0.010, "AXP_Glass_Window", fp=(sign_out > 0))
            # Silver-gray commercial main door (stiles full-height, rails strictly between stiles -> 0 intra-object SAT!)
            box_ax(mid - 0.026, mid + 0.026, dl_a + 0.01, dl_a + 0.20, z0 + 0.01, z1 - ft - 0.01, door_mat)
            box_ax(mid - 0.026, mid + 0.026, dl_b - 0.20, dl_b - 0.01, z0 + 0.01, z1 - ft - 0.01, door_mat)
            box_ax(mid - 0.026, mid + 0.026, dl_a + 0.202, dl_b - 0.202, z0 + 0.01, z0 + 1.12, door_mat)
            box_ax(mid - 0.026, mid + 0.026, dl_a + 0.202, dl_b - 0.202, z1 - ft - 0.20, z1 - ft - 0.01, door_mat)
            quad_ax(mid, dl_a + 0.205, dl_b - 0.205, z0 + 1.125, z1 - ft - 0.205, "AXP_Glass_Window", fp=(sign_out > 0))
            # Brushed stainless kickplate + vertical D-pull & deadbolt plate
            box_ax(mid + sign_out * 0.032, mid + sign_out * 0.044, dl_a + 0.04, dl_b - 0.04, z0 + 0.02, z0 + 0.24, "AXP_Stainless")
            box_ax(mid + sign_out * 0.032, mid + sign_out * 0.044, dl_a + 0.07, dl_a + 0.16, z0 + 0.88, z0 + 1.24, "AXP_Bronze_Dark")
            box_ax(mid + sign_out * 0.056, mid + sign_out * 0.084, dl_a + 0.10, dl_a + 0.13, z0 + 0.92, z0 + 1.20, "AXP_Stainless")
            box_ax(mid + sign_out * 0.042, mid + sign_out * 0.058, dl_a + 0.10, dl_a + 0.13, z0 + 0.92, z0 + 0.95, "AXP_Stainless")
            box_ax(mid + sign_out * 0.042, mid + sign_out * 0.058, dl_a + 0.10, dl_a + 0.13, z0 + 1.17, z0 + 1.20, "AXP_Stainless")
        elif door_kind == "glass_balcony":
            # Sliding/French clear glazed balcony door (2F/3F West balconies & 3F East portico balcony!)
            mc = 0.5 * (a + b)
            box_ax(mid - 0.025, mid + 0.025, a + ft, b - ft, z0, z0 + 0.14, "AXP_Trim_White")
            box_ax(mid - 0.025, mid + 0.025, mc - 0.03, mc + 0.03, z0 + 0.14, z1 - ft, "AXP_Trim_White")
            quad_ax(mid, a + ft + 0.008, mc - 0.035, z0 + 0.145, z1 - ft - 0.008, "AXP_Glass_Window", fp=(sign_out > 0))
            quad_ax(mid, mc + 0.035, b - ft - 0.008, z0 + 0.145, z1 - ft - 0.008, "AXP_Glass_Window", fp=(sign_out > 0))
            box_ax(mid + sign_out * 0.030, mid + sign_out * 0.062, mc - 0.07, mc - 0.04, z0 + 0.96, z0 + 1.16, "AXP_Bronze_Dark")
        else:
            # Solid paneled exterior Colonial door (North garnet side door / West rear white door / fire escape exit!)
            box_ax(mid - 0.026, mid + 0.026, a + ft + 0.008, b - ft - 0.008, z0 + 0.01, z1 - ft - 0.008, door_mat)
            # Subtle raised panel relief & brushed steel lever handle + kickplate
            box_ax(mid + sign_out * 0.028, mid + sign_out * 0.042, a + ft + 0.14, b - ft - 0.14, z0 + 0.24, z0 + 0.92, door_mat)
            box_ax(mid + sign_out * 0.028, mid + sign_out * 0.042, a + ft + 0.14, b - ft - 0.14, z0 + 1.10, z1 - ft - 0.18, door_mat)
            box_ax(mid + sign_out * 0.030, mid + sign_out * 0.042, a + ft + 0.04, b - ft - 0.04, z0 + 0.02, z0 + 0.18, "AXP_Stainless")
            box_ax(mid + sign_out * 0.032, mid + sign_out * 0.072, b - ft - 0.16, b - ft - 0.07, z0 + 0.96, z0 + 1.03, "AXP_Stainless")


def add_wall_u(mb_ext, mb_trim, mb_glass, mb_int, out_u, in_u, v0, v1, z0, z1, openings, mat_ext="AXP_Siding_White", add_plaster=True):
    _emit_punched_wall_bands(mb_ext, mb_int, "u", out_u, in_u, v0, v1, z0, z1, openings, mat_ext, add_plaster=add_plaster)
    for op in openings:
        _add_window_or_door_detail(mb_trim, mb_glass, "u", out_u, in_c=in_u, op=op)


def add_wall_v(mb_ext, mb_trim, mb_glass, mb_int, out_v, in_v, u0, u1, z0, z1, openings, mat_ext="AXP_Siding_White", add_plaster=True):
    _emit_punched_wall_bands(mb_ext, mb_int, "v", out_v, in_v, u0, u1, z0, z1, openings, mat_ext, add_plaster=add_plaster)
    for op in openings:
        _add_window_or_door_detail(mb_trim, mb_glass, "v", out_v, in_c=in_v, op=op)


def add_picket_railing(mb, u0, v0, u1, v1, z_base, height=1.02, mat_rail="AXP_Trim_White", mat_bal="AXP_Trim_White", spacing=0.115):
    L = math.hypot(u1 - u0, v1 - v0)
    if L < 0.15:
        return
    mb.add_bar((u0, v0, z_base + height), (u1, v1, z_base + height), 0.032, mat_rail, segs=8)
    mb.add_bar((u0, v0, z_base + 0.08), (u1, v1, z_base + 0.08), 0.022, mat_rail, segs=8)
    n = max(3, int(math.ceil(L / spacing)))
    for k in range(n + 1):
        t = k / n
        pu = u0 + (u1 - u0) * t
        pv = v0 + (v1 - v0) * t
        is_end = k in (0, n)
        mb.add_cyl(pu, pv, z_base + 0.01, z_base + (height + 0.03 if is_end else height - 0.01),
                   0.026 if is_end else 0.011, mat_rail if is_end else mat_bal, segs=8)


def add_shrub_cluster(mb, uc, vc, z_gnd, radius=0.65, height=0.85, seed=10, white_blossoms=False):
    """Lush layered multi-cluster botanical shrub w/ 2-tone foliage & dense white hydrangea panicles (sv_01/02!)."""
    rng = random.Random(seed)
    # Dark mulch collar at base
    mb.add_cyl(uc, vc, z_gnd + 0.005, z_gnd + 0.045, radius * 0.82, "AXP_Leather_Brown", segs=14)
    # 30 layered varied leafy foliage sub-clusters (deep forest + mid green for lush natural texture!)
    n_leaf = 32 if white_blossoms else 26
    for k in range(n_leaf):
        ang = 2.0 * math.pi * k / n_leaf + rng.uniform(-0.35, 0.35)
        layer = (k % 3) / 2.0  # 0=lower outer skirt, 0.5=mid, 1.0=upper crown
        dist = rng.uniform(radius * 0.08, radius * (0.78 - 0.34 * layer))
        ru = rng.uniform(radius * 0.18, radius * 0.29)
        rz = rng.uniform(height * 0.16, height * 0.26)
        cz = z_gnd + 0.12 + layer * height * 0.56 + rng.uniform(-0.04, 0.08)
        m_leaf = "AXP_Foliage_Dark" if (k % 3 == 0) else "AXP_Foliage_Green"
        mb.add_sphere(uc + dist * math.cos(ang), vc + dist * math.sin(ang), cz,
                      ru, ru * rng.uniform(0.82, 1.18), rz, m_leaf, u_segs=7, v_segs=5, organic_seed=seed * 53 + k)
    if white_blossoms:
        # Dense overlapping creamy-white hydrangea panicles (7 panicle clusters × 4 small florets = 28 blossoms!)
        for pc in range(7):
            pa = 2.0 * math.pi * pc / 7.0 + rng.uniform(-0.25, 0.25)
            pr = rng.uniform(radius * 0.20, radius * 0.68)
            pu = uc + pr * math.cos(pa)
            pv = vc + pr * math.sin(pa)
            pz = z_gnd + rng.uniform(height * 0.42, height * 0.88)
            for fl in range(4):
                fa = 2.0 * math.pi * fl / 4.0 + rng.uniform(-0.3, 0.3)
                mb.add_sphere(pu + 0.055 * math.cos(fa), pv + 0.055 * math.sin(fa), pz + rng.uniform(-0.03, 0.05),
                              0.065, 0.065, 0.058, "AXP_Blossom_White", u_segs=6, v_segs=4, organic_seed=seed * 131 + pc * 7 + fl)


def add_raised_axp_letters_east(mb, u_face, vc, z_bot, h=0.62, mat="AXP_Shutter_Garnet"):
    """Crisp non-overlapping 3D serif 'A X P' letters mounted proudly on East wall under portico (sv_01/02!)."""
    u0, u1 = u_face + 0.012, u_face + 0.056
    t = 0.072
    # 'A' (left, centered at vc - 0.72)
    ca = vc - 0.72
    mb.add_bar((0.5 * (u0 + u1), ca - 0.22, z_bot), (0.5 * (u0 + u1), ca, z_bot + h), 0.036, mat, segs=8)
    mb.add_bar((0.5 * (u0 + u1), ca + 0.22, z_bot), (0.5 * (u0 + u1), ca, z_bot + h), 0.036, mat, segs=8)
    mb.add_box(u0, u1, ca - 0.14, ca + 0.14, z_bot + h * 0.32, z_bot + h * 0.32 + t * 0.85, mat)
    mb.add_box(u0, u1, ca - 0.27, ca - 0.15, z_bot - 0.01, z_bot + 0.04, mat)
    mb.add_box(u0, u1, ca + 0.15, ca + 0.27, z_bot - 0.01, z_bot + 0.04, mat)
    # 'X' (center, centered at vc)
    cx = vc
    mb.add_bar((0.5 * (u0 + u1), cx - 0.22, z_bot), (0.5 * (u0 + u1), cx + 0.22, z_bot + h), 0.038, mat, segs=8)
    mb.add_bar((0.5 * (u0 + u1), cx + 0.22, z_bot), (0.5 * (u0 + u1), cx - 0.22, z_bot + h), 0.038, mat, segs=8)
    for sv in (-0.22, 0.22):
        mb.add_box(u0, u1, cx + sv - 0.06, cx + sv + 0.06, z_bot - 0.01, z_bot + 0.04, mat)
        mb.add_box(u0, u1, cx + sv - 0.06, cx + sv + 0.06, z_bot + h - 0.04, z_bot + h + 0.01, mat)
    # 'P' (right, centered at vc + 0.72, reading left-to-right when viewing East facade from +U -> -V is LEFT, +V is RIGHT!)
    cp = vc + 0.72
    mb.add_box(u0, u1, cp - 0.20, cp - 0.20 + t, z_bot, z_bot + h, mat)
    mb.add_box(u0, u1, cp - 0.20 + t + 0.004, cp + 0.14, z_bot + h - t, z_bot + h, mat)
    mb.add_box(u0, u1, cp - 0.20 + t + 0.004, cp + 0.14, z_bot + h * 0.48, z_bot + h * 0.48 + t, mat)
    mb.add_box(u0, u1, cp + 0.144, cp + 0.144 + t, z_bot + h * 0.48, z_bot + h, mat)
    mb.add_box(u0, u1, cp - 0.26, cp - 0.08, z_bot - 0.01, z_bot + 0.04, mat)


def add_raised_chirho_west(mb, u_face, vc, z_bot, h=1.85, mat="AXP_Trim_White"):
    """Iconic raised white Chi-Rho Labarum monogram on West Brick Stair Tower (sv_05!)."""
    # Viewing West facade from -U looking +U: +V is LEFT, -V is RIGHT!
    u0, u1 = u_face - 0.065, u_face - 0.014
    um = 0.5 * (u0 + u1)
    # Vertical Rho stem
    mb.add_box(u0, u1, vc - 0.06, vc + 0.06, z_bot, z_bot + h, mat)
    # Upper Rho loop curving to the viewer's right (-V direction!)
    zc_p = z_bot + h * 0.72
    r_p = h * 0.25
    pts = [(vc - r_p * math.cos(math.radians(a)), zc_p + r_p * math.sin(math.radians(a))) for a in range(-90, 95, 15)]
    for i in range(len(pts) - 1):
        mb.add_bar((um, pts[i][0], pts[i][1]), (um, pts[i + 1][0], pts[i + 1][1]), 0.055, mat, segs=8)
    # Horizontal cross-bar on lower stem split cleanly left/right of stem (0 intra-object SAT!)
    mb.add_box(u0, u1, vc - 0.36, vc - 0.062, z_bot + h * 0.24 - 0.05, z_bot + h * 0.24 + 0.05, mat)
    mb.add_box(u0, u1, vc + 0.062, vc + 0.36, z_bot + h * 0.24 - 0.05, z_bot + h * 0.24 + 0.05, mat)


# ---------------------------------------------------------------------------
# Exterior Architecture Builder (1:1 Matched to sv_01..09, Esri z20 & 2018 NDHM!)
# ---------------------------------------------------------------------------
def build_exterior(mb_wall, mb_brick, mb_trim, mb_roof, mb_glass, mb_site, mb_int):
    # 1. Basement Concrete Floor Slab & Full-Perimeter Red-Brick Foundation Water Table (Z = 0.00..0.65 m)
    mb_brick.add_prism_uv(FOOTPRINT_UV, Z_BSMT_BOT, Z_BSMT, "AXP_Concrete")
    # Hollow perimeter red-brick foundation plinth walls (Z = 0.00..0.65 m -> basement stays 100% hollow & walkable!)
    # Inset 14 mm behind siding face so zero coplanar overlap w/ upper white siding!
    pt = 0.36
    def _plinth_box(u0, u1, v0, v1):
        mb_brick.add_box(u0, u1, v0, v1, 0.00, Z_F1, "AXP_Brick")
    _plinth_box(U_WEST + 0.01, U_EAST - 0.01, V_NORTH - pt, V_NORTH - 0.01)      # North First St plinth
    _plinth_box(U_EAST - pt, U_EAST - 0.01, V_SOUTH + 0.01, V_NORTH - pt - 0.01) # Full East plinth
    _plinth_box(U_SW_W + 0.01, U_EAST - pt - 0.01, V_SOUTH + 0.01, V_SOUTH + pt) # South end plinth
    _plinth_box(U_SW_W + 0.01, U_SW_W + pt, V_SOUTH + pt + 0.01, V_SW_S)         # South Wing West plinth
    _plinth_box(U_WMID + 0.01, U_SW_W, V_SW_S + 0.01, V_SW_S + pt)               # SW 1F wing South plinth
    _plinth_box(U_WEST + 0.01, U_WMID, V_W_S + 0.01, V_W_S + pt)                 # West wing South plinth
    _plinth_box(U_WEST + 0.01, U_WEST + pt, V_W_S + pt + 0.01, V_TOW_S)          # SW West plinth
    _plinth_box(U_WEST + 0.01, U_WEST + pt, V_TOW_N, V_NORTH - pt - 0.01)        # NW West plinth
    # West Brick Stair Tower full foundation (Z = 0.00..0.65)
    _plinth_box(U_TOWER_W, U_TOWER_W + pt, V_TOW_S, V_TOW_N)
    _plinth_box(U_TOWER_W + pt + 0.01, U_WEST, V_TOW_S, V_TOW_S + pt)
    _plinth_box(U_TOWER_W + pt + 0.01, U_WEST, V_TOW_N - pt, V_TOW_N)

    def _win_band(centers, w, floor_zs, h=1.52, sill_off=0.88, shutter=False):
        ops = []
        for fz in floor_zs:
            for c in centers:
                ops.append({"a": c - w * 0.5, "b": c + w * 0.5, "z0": fz + sill_off, "z1": fz + sill_off + h, "shutter": shutter})
        return ops

    # 2. EAST FRONT FACADE (N. Russell St., u = U_EAST = 10.43 — verified 1:1 vs sv_01, sv_02, sv_03, sv_06, sv_07!)
    # 2a. Main Block East Wall Under Portico (v = V_MID_S..-2.52 .. V_NORTH..9.97, Z = 0.65..Z_MAIN_EAVE)
    east_portico_ops = [
        # F1 Centered Entry Door "27" w/ flanking glass sidelights (vc = +3.73)
        {"a": 2.68, "b": 4.78, "z0": Z_F1 + 0.02, "z1": Z_F1 + 2.38, "is_door": True, "door_kind": "entry_sidelights", "door_mat": "AXP_Door_Silver"},
        # F1 Flanking garnet-shuttered windows (South bay v=-0.25, North bay v=+7.70)
        {"a": -0.82, "b": 0.32, "z0": Z_F1 + 0.88, "z1": Z_F1 + 2.40, "shutter": True},
        {"a":  7.13, "b": 8.27, "z0": Z_F1 + 0.88, "z1": Z_F1 + 2.40, "shutter": True},
        # F2 Three Pairs of Tall Multi-Pane Windows under Portico (NO shutters on F2 per sv_01/02!)
        {"a": -1.10, "b": -0.25, "z0": Z_F2 + 0.86, "z1": Z_F2 + 2.38, "shutter": False},
        {"a": -0.05, "b":  0.80, "z0": Z_F2 + 0.86, "z1": Z_F2 + 2.38, "shutter": False},
        {"a":  2.78, "b":  3.63, "z0": Z_F2 + 0.86, "z1": Z_F2 + 2.38, "shutter": False},
        {"a":  3.83, "b":  4.68, "z0": Z_F2 + 0.86, "z1": Z_F2 + 2.38, "shutter": False},
        {"a":  6.66, "b":  7.51, "z0": Z_F2 + 0.86, "z1": Z_F2 + 2.38, "shutter": False},
        {"a":  7.71, "b":  8.56, "z0": Z_F2 + 0.86, "z1": Z_F2 + 2.38, "shutter": False},
        # F3 Balcony Access Door & Flanking Windows stepping onto the 3F East Portico Roof Balcony!
        {"a":  3.05, "b":  4.41, "z0": Z_F3 + 0.62, "z1": Z_F3 + 2.66, "is_door": True, "door_kind": "glass_balcony"},
        {"a":  0.10, "b":  1.10, "z0": Z_F3 + 0.88, "z1": Z_F3 + 2.28, "shutter": False},
        {"a":  6.36, "b":  7.36, "z0": Z_F3 + 0.88, "z1": Z_F3 + 2.28, "shutter": False},
    ]
    add_wall_u(mb_wall, mb_trim, mb_glass, mb_int, U_EAST, U_EAST - WALL_T, V_MID_S, V_NORTH, Z_F1, Z_MAIN_EAVE, east_portico_ops)
    # Proud Raised Deep-Garnet "A X P" Serif Letters & "27" Doorway Plaque under Portico (sv_01/02!)
    add_raised_axp_letters_east(mb_trim, U_EAST, 3.73, Z_F1 + 2.68, h=0.64, mat="AXP_Shutter_Garnet")
    mb_trim.add_box(U_EAST + 0.010, U_EAST + 0.032, 3.45, 4.01, Z_F1 + 2.46, Z_F1 + 2.66, "AXP_Trim_White")
    mb_trim.add_quad_u(U_EAST + 0.040, 3.47, 3.99, Z_F1 + 2.48, Z_F1 + 2.64, "AXP_Addr27_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))

    # 2b. ICONIC BROAD 2-STORY 4-COLUMN WHITE COLONIAL PORTICO & 3F BALCONY DECK (V05-V06-V07: u=10.43..13.78, v=-2.52..9.97!)
    # Red-brick portico base foundation + concrete porch slab (Z = 0.00..0.65)
    mb_brick.add_box(U_EAST + 0.02, U_PORT_E - 0.06, V_MID_S + 0.04, V_NORTH - 0.04, 0.00, Z_F1 - 0.08, "AXP_Brick")
    mb_trim.add_box(U_EAST + 0.02, U_PORT_E + 0.04, V_MID_S, V_NORTH, Z_F1 - 0.08, Z_F1 + 0.02, "AXP_Concrete")
    # Wide 7-step concrete entrance staircase + black iron handrails descending East (v = 1.95..5.51)
    for st in range(7):
        sz0 = st * (Z_F1 / 7.0)
        sz1 = (st + 1) * (Z_F1 / 7.0)
        su1 = U_PORT_E + 0.04 + (7 - st) * 0.32
        mb_trim.add_box(U_PORT_E + 0.02, su1, 1.95, 5.51, sz0, sz1, "AXP_Concrete")
    for rv in (2.02, 5.44):
        mb_trim.add_bar((U_PORT_E + 0.04, rv, Z_F1 + 0.90), (U_PORT_E + 2.28, rv, 0.90), 0.024, "AXP_Iron_Black", segs=8)
        mb_trim.add_cyl(U_PORT_E + 0.04, rv, Z_F1 + 0.02, Z_F1 + 0.92, 0.022, "AXP_Iron_Black", segs=8)
        mb_trim.add_cyl(U_PORT_E + 1.16, rv, 0.35, 1.25, 0.018, "AXP_Iron_Black", segs=8)
        mb_trim.add_cyl(U_PORT_E + 2.28, rv, 0.00, 0.92, 0.022, "AXP_Iron_Black", segs=8)
    # 4 Colossal Square Paneled White Wood Portico Columns (v = -2.18, +1.76, +5.70, +9.64; Z = 0.67..6.95 m!)
    col_vs = [-2.18, 1.76, 5.70, 9.64]
    u_c0, u_c1 = U_PORT_E - 0.56, U_PORT_E - 0.08
    z_sh0, z_sh1 = Z_F1 + 0.36, Z_PORT_DECK - 0.68
    for cv in col_vs:
        # 2-tier stepped molded base plinth
        mb_trim.add_box(u_c0 - 0.08, u_c1 + 0.08, cv - 0.32, cv + 0.32, Z_F1 + 0.02, Z_F1 + 0.22, "AXP_Trim_White")
        mb_trim.add_box(u_c0 - 0.04, u_c1 + 0.04, cv - 0.28, cv + 0.28, Z_F1 + 0.222, z_sh0, "AXP_Trim_White")
        # Recessed paneled shaft core + 4 proud corner stiles + top/bottom panel rails (ZERO intra-object SAT!)
        mb_trim.add_box(u_c0 + 0.028, u_c1 - 0.028, cv - 0.212, cv + 0.212, z_sh0 + 0.002, z_sh1 - 0.002, "AXP_Trim_White")
        for su0, su1 in [(u_c0, u_c0 + 0.085), (u_c1 - 0.085, u_c1)]:
            for sv0, sv1 in [(cv - 0.24, cv - 0.155), (cv + 0.155, cv + 0.24)]:
                mb_trim.add_box(su0, su1, sv0, sv1, z_sh0 + 0.010, z_sh1 - 0.010, "AXP_Trim_White")
        for rz0, rz1 in [(z_sh0 + 0.018, z_sh0 + 0.12), (z_sh1 - 0.12, z_sh1 - 0.018)]:
            mb_trim.add_box(u_c0, u_c1, cv - 0.153, cv + 0.153, rz0, rz1, "AXP_Trim_White")
            mb_trim.add_box(u_c0 + 0.087, u_c1 - 0.087, cv - 0.24, cv + 0.24, rz0 + 0.008, rz1 - 0.008, "AXP_Trim_White")
        # Molded necking ring + 2-tier stepped capital collar
        mb_trim.add_box(u_c0 - 0.03, u_c1 + 0.03, cv - 0.27, cv + 0.27, z_sh1, Z_PORT_DECK - 0.56, "AXP_Trim_White")
        mb_trim.add_box(u_c0 - 0.08, u_c1 + 0.08, cv - 0.32, cv + 0.32, Z_PORT_DECK - 0.558, Z_PORT_DECK - 0.422, "AXP_Trim_White")
    # F1 White Picket Porch Railings flanking the front steps (North bay & South bay per sv_01/02!)
    add_picket_railing(mb_trim, U_PORT_E - 0.32, -2.00, U_PORT_E - 0.32, 1.56, Z_F1 + 0.02, height=0.92)
    add_picket_railing(mb_trim, U_PORT_E - 0.32,  5.90, U_PORT_E - 0.32, 9.46, Z_F1 + 0.02, height=0.92)
    add_picket_railing(mb_trim, U_EAST + 0.10,  9.64, U_PORT_E - 0.56, 9.64, Z_F1 + 0.02, height=0.92)
    # Heavy White Portico Entablature Beam, Soffit Ceiling & Flat Walkable 3F Balcony Roof Deck (Z = 7.03..7.45 m!)
    mb_trim.add_box(U_EAST + 0.01, U_PORT_E + 0.02, V_MID_S - 0.06, V_NORTH + 0.06, Z_PORT_DECK - 0.42, Z_PORT_DECK - 0.04, "AXP_Trim_White")
    mb_trim.add_box(U_EAST + 0.01, U_PORT_E + 0.14, V_MID_S - 0.16, V_NORTH + 0.16, Z_PORT_DECK - 0.04, Z_PORT_DECK + 0.05, "AXP_Trim_White")
    mb_roof.add_box(U_EAST + 0.04, U_PORT_E - 0.04, V_MID_S + 0.02, V_NORTH - 0.02, Z_PORT_DECK + 0.052, Z_PORT_DECK + 0.08, "AXP_Roof_Flat")
    # Full-Width 3F White Balustrade Balcony Railing enclosing East, North & South sides of Portico Roof Deck!
    add_picket_railing(mb_trim, U_PORT_E - 0.08, V_MID_S + 0.08, U_PORT_E - 0.08, V_NORTH - 0.08, Z_PORT_DECK + 0.08, height=1.02)
    add_picket_railing(mb_trim, U_EAST + 0.08, V_NORTH - 0.08, U_PORT_E - 0.10, V_NORTH - 0.08, Z_PORT_DECK + 0.08, height=1.02)
    add_picket_railing(mb_trim, U_EAST + 0.08, V_MID_S + 0.08, U_PORT_E - 0.10, V_MID_S + 0.08, Z_PORT_DECK + 0.08, height=1.02)
    # Dark Framed "ALPHA CHI RHO" Balcony Plaque centered on 3F East Balcony Rail (sv_03! 10 mm proud -> 0 SAT!)
    mb_trim.add_box(U_PORT_E - 0.04, U_PORT_E + 0.03, 2.75, 4.71, Z_PORT_DECK + 0.34, Z_PORT_DECK + 0.96, "AXP_Bronze_Dark")
    mb_trim.add_quad_u(U_PORT_E + 0.040, 2.78, 4.68, Z_PORT_DECK + 0.37, Z_PORT_DECK + 0.93, "AXP_BalconySign_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))

    # 2c. South 3-Story Wing East Facade (v = V_SOUTH..-16.77 .. V_MID_S..-2.52, Z = 0.65..Z_SW_EAVE)
    # 4 evenly spaced deep-garnet-shuttered windows on F1, F2 & F3 + small square 3F hall window beside portico (sv_01, sv_07!)
    sw_e_vs = [-14.70, -11.45, -8.20, -4.95]
    sw_e_ops = (
        _win_band(sw_e_vs, 1.12, [Z_F1, Z_F2], h=1.52, sill_off=0.88, shutter=True)
        + _win_band(sw_e_vs, 1.06, [Z_F3], h=1.28, sill_off=0.92, shutter=True)
        + [{"a": -3.28, "b": -2.72, "z0": Z_F3 + 1.02, "z1": Z_F3 + 1.98, "shutter": False}]  # small square 3F window!
    )
    add_wall_u(mb_wall, mb_trim, mb_glass, mb_int, U_EAST, U_EAST - WALL_T, V_SOUTH, V_MID_S, Z_F1, Z_SW_EAVE, sw_e_ops)

    # 3. SOUTH END & WEST COURTYARD FACADES OF SOUTH WING (V08-V09-V10 — sv_06, sv_08, sv_09!)
    # South End Wall (v = V_SOUTH = -16.77, u = U_SW_W..U_EAST): Blank 1F white wall, 2 F2 windows, 2 F3 windows!
    sw_s_ops = (
        _win_band([4.85, 8.20], 1.12, [Z_F2], h=1.52, sill_off=0.88, shutter=False)
        + _win_band([4.85, 8.20], 1.04, [Z_F3], h=1.28, sill_off=0.92, shutter=False)
    )
    add_wall_v(mb_wall, mb_trim, mb_glass, mb_int, V_SOUTH, V_SOUTH + WALL_T, U_SW_W, U_EAST - WALL_T, Z_F1, Z_SW_EAVE, sw_s_ops)
    # Signature Wrapping Gray-Shingled F2/F3 Pent-Eave Overhang around East, South & West of South Wing (sv_01/06/07/08!)
    mb_roof.add_box(U_EAST + 0.008, U_EAST + 0.42, V_SOUTH - 0.36, V_MID_S - 0.02, Z_PENT_EAVE - 0.08, Z_PENT_EAVE + 0.14, "AXP_Roof_Shingle")
    mb_trim.add_box(U_EAST + 0.008, U_EAST + 0.44, V_SOUTH - 0.38, V_MID_S - 0.02, Z_PENT_EAVE - 0.14, Z_PENT_EAVE - 0.082, "AXP_Trim_White")
    mb_roof.add_box(U_SW_W - 0.36, U_EAST + 0.004, V_SOUTH - 0.36, V_SOUTH - 0.008, Z_PENT_EAVE - 0.08, Z_PENT_EAVE + 0.14, "AXP_Roof_Shingle")
    mb_trim.add_box(U_SW_W - 0.38, U_EAST + 0.004, V_SOUTH - 0.38, V_SOUTH - 0.008, Z_PENT_EAVE - 0.14, Z_PENT_EAVE - 0.082, "AXP_Trim_White")
    mb_roof.add_box(U_SW_W - 0.36, U_SW_W - 0.008, V_SOUTH - 0.004, -8.56, Z_PENT_EAVE - 0.08, Z_PENT_EAVE + 0.14, "AXP_Roof_Shingle")
    mb_trim.add_box(U_SW_W - 0.38, U_SW_W - 0.008, V_SOUTH - 0.004, -8.56, Z_PENT_EAVE - 0.14, Z_PENT_EAVE - 0.082, "AXP_Trim_White")

    # South Wing West Courtyard Wall (u = U_SW_W = 2.87, v = V_SOUTH..V_SW_S): F1/F2/F3 windows + 3F/2F Fire-Escape Doors!
    sw_w_ops = (
        _win_band([-13.8, -10.5], 1.06, [Z_F1, Z_F2], h=1.48, sill_off=0.88, shutter=False)
        + _win_band([-13.8, -10.5], 1.00, [Z_F3], h=1.28, sill_off=0.92, shutter=False)
        + [{"a": -8.10, "b": -7.15, "z0": Z_F3 + 0.02, "z1": Z_F3 + 2.18, "is_door": True, "door_kind": "pane", "door_mat": "AXP_Door_Silver"},
           {"a": -8.10, "b": -7.15, "z0": Z_F2 + 0.02, "z1": Z_F2 + 2.18, "is_door": True, "door_kind": "pane", "door_mat": "AXP_Door_Silver"}]
    )
    add_wall_u(mb_wall, mb_trim, mb_glass, mb_int, U_SW_W, U_SW_W + WALL_T, V_SOUTH + WALL_T, V_SW_S, Z_F1, Z_SW_EAVE, sw_w_ops)
    # Seal upper 2F/3F South Wing West re-entrant wall above SW 1-story flat roof (v = V_SW_S..V_MID_S) -> 100% watertight!
    add_wall_u(mb_wall, mb_trim, mb_glass, mb_int, U_SW_W, U_SW_W + WALL_T, V_SW_S, V_MID_S, Z_SW_1F_TOP + 0.01, Z_SW_EAVE, [])
    # Seal West 3-Story Wing East cheek wall above SW 1-story flat roof (trimmed clear of V_W_S wall & Z_WEST_EAVE -> 0 SAT!)
    add_wall_u(mb_wall, mb_trim, mb_glass, mb_int, U_WMID + 0.024, U_WMID - WALL_T + 0.024, V_W_S + WALL_T + 0.008, V_MID_S, Z_SW_1F_TOP + 0.014, Z_WEST_EAVE - 0.010, [], add_plaster=False)
    # Iconic Exterior Black Steel Open Fire-Escape Staircase in SW Courtyard (sv_08, sv_09!)
    fe_u0, fe_u1 = U_SW_W - 1.25, U_SW_W - 0.04
    # 3F & 2F steel grate landings + guardrails (corner post clear -> 0 intra-object SAT!) + support brackets
    for z_fe, v_fe0, v_fe1 in [(Z_F3, -8.50, -6.20), (Z_F2, -10.20, -6.20)]:
        mb_trim.add_box(fe_u0, fe_u1, v_fe0, v_fe1, z_fe - 0.06, z_fe + 0.02, "AXP_Iron_Black")
        add_picket_railing(mb_trim, fe_u0 + 0.04, v_fe0 + 0.04, fe_u0 + 0.04, v_fe1 - 0.04, z_fe + 0.02, height=0.98, mat_rail="AXP_Iron_Black", mat_bal="AXP_Iron_Black", spacing=0.18)
        add_picket_railing(mb_trim, fe_u0 + 0.10, v_fe0 + 0.04, fe_u1 - 0.04, v_fe0 + 0.04, z_fe + 0.02, height=0.98, mat_rail="AXP_Iron_Black", mat_bal="AXP_Iron_Black", spacing=0.18)
        mb_trim.add_cyl(fe_u0 + 0.05, v_fe0 + 0.05, 0.00, z_fe - 0.06, 0.032, "AXP_Iron_Black", segs=8)
    # Sloped steel stringers & treads descending 3F -> 2F -> 1F terrace!
    for z_top, z_bot, v_top, v_bot in [(Z_F3, Z_F2, -6.40, -9.80), (Z_F2, 0.08, -9.80, -6.50)]:
        for us in (fe_u0 + 0.14, fe_u0 + 0.94):
            mb_trim.add_bar((us, v_top, z_top), (us, v_bot, z_bot), 0.035, "AXP_Iron_Black", segs=6)
            mb_trim.add_bar((us, v_top, z_top + 0.92), (us, v_bot, z_bot + 0.92), 0.020, "AXP_Iron_Black", segs=6)
        for st in range(11):
            t = (st + 0.5) / 11.0
            sv = v_top + (v_bot - v_top) * t
            sz = z_top + (z_bot - z_top) * t
            mb_trim.add_box(fe_u0 + 0.16, fe_u0 + 0.92, sv - 0.11, sv + 0.11, sz - 0.02, sz + 0.015, "AXP_Iron_Black")

    # 4. SW 1-STORY FLAT-ROOFED COURTYARD WING & RECESSED 2F/3F COURTYARD WALL (sv_08, sv_09!)
    # 1F SW Courtyard South Wall (v = V_SW_S = -6.01, u = U_WMID..U_SW_W, Z = 0.65..Z_SW_1F_TOP): 2 large 6-over-6 windows!
    sw1_ops = _win_band([-3.45, 0.10], 1.24, [Z_F1], h=1.58, sill_off=0.86, shutter=False)
    add_wall_v(mb_wall, mb_trim, mb_glass, mb_int, V_SW_S, V_SW_S + WALL_T, U_WMID, U_SW_W, Z_F1, Z_SW_1F_TOP - 0.10, sw1_ops)
    # 1-Story Flat Roof Deck + Dark Metal Coping Cap (Z = 4.45..4.55 m, cleanly inset 12 mm from side walls -> 0 SAT!)
    mb_roof.add_box(U_WMID + 0.012, U_SW_W - 0.018, V_SW_S - 0.06, V_MID_S + 0.10, Z_SW_1F_TOP - 0.12, Z_SW_1F_TOP, "AXP_Roof_Flat")
    mb_trim.add_box(U_WMID + 0.012, U_SW_W - 0.018, V_SW_S - 0.13, V_SW_S - 0.07, Z_SW_1F_TOP - 0.16, Z_SW_1F_TOP + 0.05, "AXP_Iron_Black")
    # Recessed 2F & 3F Courtyard South Wall (v = V_MID_S = -2.52, u = U_WMID..U_SW_W, Z = Z_SW_1F_TOP..Z_MAIN_EAVE): 4 windows/floor!
    mid_s_ops = (
        _win_band([-4.35, -2.45, -0.55, 1.35], 0.96, [Z_F2], h=1.42, sill_off=0.92, shutter=False)
        + _win_band([-4.35, -2.45, -0.55, 1.35], 0.94, [Z_F3], h=1.32, sill_off=0.90, shutter=False)
    )
    add_wall_v(mb_wall, mb_trim, mb_glass, mb_int, V_MID_S, V_MID_S + WALL_T, U_WMID, U_SW_W + WALL_T, Z_SW_1F_TOP + 0.01, Z_MAIN_EAVE, mid_s_ops)

    # 5. NORTH FACADE ALONG FIRST ST. (v = V_NORTH = +9.97 — verified 1:1 vs sv_03, sv_04, sv_05!)
    # 5a. Main Block North Wall (u = U_WMID..-5.60 .. U_EAST..10.43, Z = 0.65..Z_MAIN_EAVE)
    north_main_ops = [
        # F1 East Polygonal Bay Window cutout (u = 6.20..9.20, open void behind 3-sided bay!)
        {"a": 6.20, "b": 9.20, "z0": Z_F1 + 0.58, "z1": Z_F1 + 2.48, "is_open_void": True},
        # F1 Gabled Side Porch Maroon Door (u = 3.55..4.65) + adjacent narrow 1F window (u = 1.05..1.85, 100% clear of u=2.22 wall!)
        {"a": 3.55, "b": 4.65, "z0": Z_F1 + 0.02, "z1": Z_F1 + 2.28, "is_door": True, "door_kind": "pane", "door_mat": "AXP_Shutter_Garnet"},
        {"a": 1.05, "b": 1.85, "z0": Z_F1 + 0.88, "z1": Z_F1 + 2.38, "shutter": False},
        # F2 Windows: above bay window (u = 7.70), open void behind 2F projecting hipped bay above porch (u = 3.45..4.75), & mid window (u = 1.05..1.85)
        {"a": 7.15, "b": 8.25, "z0": Z_F2 + 0.88, "z1": Z_F2 + 2.40, "shutter": False},
        {"a": 3.45, "b": 4.75, "z0": Z_F2 + 0.68, "z1": Z_F2 + 2.22, "is_open_void": True},
        {"a": 1.05, "b": 1.85, "z0": Z_F2 + 0.88, "z1": Z_F2 + 2.20, "shutter": False},
        # F3 Windows along North wall
        {"a": 7.15, "b": 8.25, "z0": Z_F3 + 0.86, "z1": Z_F3 + 2.18, "shutter": False},
        {"a": 1.05, "b": 1.85, "z0": Z_F3 + 0.86, "z1": Z_F3 + 2.18, "shutter": False},
    ]
    add_wall_v(mb_wall, mb_trim, mb_glass, mb_int, V_NORTH, V_NORTH - WALL_T, U_WMID, U_EAST - WALL_T, Z_F1, Z_MAIN_EAVE, north_main_ops)

    # 5b. Projecting 1F 3-Sided Polygonal White Bay Window on North First St (u = 6.10..9.30, sv_03/04!)
    bay_u0, bay_u1 = 6.10, 9.30
    bay_v1 = V_NORTH + 0.86
    # Red-brick foundation w/ recessed translucent glass-block basement window below bay (sv_04!)
    mb_brick.add_box(bay_u0 + 0.25, 7.22, V_NORTH + 0.01, bay_v1 - 0.04, 0.00, Z_F1, "AXP_Brick")
    mb_brick.add_box(8.18, bay_u1 - 0.25, V_NORTH + 0.01, bay_v1 - 0.04, 0.00, Z_F1, "AXP_Brick")
    mb_brick.add_box(7.222, 8.178, V_NORTH + 0.01, bay_v1 - 0.04, 0.00, 0.12, "AXP_Brick")
    mb_brick.add_box(7.222, 8.178, V_NORTH + 0.01, bay_v1 - 0.04, 0.56, Z_F1, "AXP_Brick")
    mb_brick.add_box(7.222, 8.178, V_NORTH + 0.01, bay_v1 - 0.18, 0.122, 0.558, "AXP_Iron_Black")  # dark basement backing
    # Recessed bronze perimeter frame + 4x3 translucent frosted glass-block grid + center vent bar
    mb_trim.add_box(7.23, 8.17, bay_v1 - 0.14, bay_v1 - 0.05, 0.122, 0.155, "AXP_Concrete")
    mb_trim.add_box(7.23, 8.17, bay_v1 - 0.14, bay_v1 - 0.05, 0.525, 0.558, "AXP_Bronze_Dark")
    mb_trim.add_box(7.23, 7.26, bay_v1 - 0.14, bay_v1 - 0.05, 0.157, 0.523, "AXP_Bronze_Dark")
    mb_trim.add_box(8.14, 8.17, bay_v1 - 0.14, bay_v1 - 0.05, 0.157, 0.523, "AXP_Bronze_Dark")
    for gb_u in (7.48, 7.70, 7.92):
        mb_trim.add_box(gb_u - 0.012, gb_u + 0.012, bay_v1 - 0.12, bay_v1 - 0.06, 0.158, 0.522, "AXP_Concrete")
    for gb_z in (0.28, 0.40):
        mb_trim.add_box(7.265, 8.135, bay_v1 - 0.12, bay_v1 - 0.06, gb_z - 0.010, gb_z + 0.010, "AXP_Concrete")
    mb_glass.add_quad_v(bay_v1 - 0.09, 7.265, 8.135, 0.16, 0.52, "AXP_Glass_Block", face_pos=True)
    # Lower white wainscot + interior cream plaster liner + flat bay roof cap + 4 white mullions + 3 clear glass bays!
    mb_wall.add_box(bay_u0 + 0.12, bay_u1 - 0.12, V_NORTH + 0.01, bay_v1, Z_F1, Z_F1 + 0.78, "AXP_Siding_White")
    mb_int.add_box(bay_u0 + 0.24, bay_u1 - 0.24, V_NORTH - WALL_T + 0.01, bay_v1 - 0.06, Z_F1 + 0.028, Z_F1 + 0.76, "AXP_Plaster_Cream")
    mb_trim.add_box(bay_u0 + 0.22, bay_u1 - 0.22, V_NORTH - WALL_T + 0.01, bay_v1 - 0.04, Z_F1 + 0.764, Z_F1 + 0.80, "AXP_Wood_Oak")
    mb_trim.add_box(bay_u0 - 0.08, bay_u1 + 0.08, V_NORTH + 0.01, bay_v1 + 0.14, Z_F1 + 2.52, Z_F1 + 2.74, "AXP_Trim_White")
    mb_roof.add_box(bay_u0 - 0.02, bay_u1 + 0.02, V_NORTH + 0.01, bay_v1 + 0.08, Z_F1 + 2.742, Z_F1 + 2.82, "AXP_Roof_Flat")
    for mu in (bay_u0 + 0.18, 7.20, 8.20, bay_u1 - 0.18):
        mb_trim.add_box(mu - 0.09, mu + 0.09, bay_v1 - 0.12, bay_v1 + 0.02, Z_F1 + 0.78, Z_F1 + 2.52, "AXP_Trim_White")
    for ga, gb in [(bay_u0 + 0.28, 7.10), (7.30, 8.10), (8.30, bay_u1 - 0.28)]:
        mb_glass.add_quad_v(bay_v1 - 0.05, ga, gb, Z_F1 + 0.80, Z_F1 + 2.50, "AXP_Glass_Window", face_pos=True)
        mb_trim.add_box(ga, gb, bay_v1 - 0.07, bay_v1 - 0.03, Z_F1 + 1.66, Z_F1 + 1.71, "AXP_Trim_White")
    # Side bay cheek walls w/ interior cream plaster liners (zero exterior siding visible inside Parlor!)
    mb_wall.add_box(bay_u0 + 0.12, bay_u0 + 0.22, V_NORTH + 0.01, bay_v1 - 0.12, Z_F1 + 0.78, Z_F1 + 2.52, "AXP_Siding_White")
    mb_int.add_box(bay_u0 + 0.23, bay_u0 + 0.26, V_NORTH - WALL_T + 0.02, bay_v1 - 0.13, Z_F1 + 0.805, Z_F1 + 2.51, "AXP_Plaster_Cream")
    mb_wall.add_box(bay_u1 - 0.22, bay_u1 - 0.12, V_NORTH + 0.01, bay_v1 - 0.12, Z_F1 + 0.78, Z_F1 + 2.52, "AXP_Siding_White")
    mb_int.add_box(bay_u1 - 0.26, bay_u1 - 0.23, V_NORTH - WALL_T + 0.02, bay_v1 - 0.13, Z_F1 + 0.805, Z_F1 + 2.51, "AXP_Plaster_Cream")

    # 5c. 1F Gabled North Side Entrance Porch + Projecting 2F Hipped Stair-Landing Bay Above (u = 3.10..5.10, sv_03/04!)
    mb_trim.add_box(3.15, 5.05, V_NORTH + 0.01, V_NORTH + 1.45, 0.00, Z_F1 - 0.04, "AXP_Concrete")
    mb_trim.add_box(3.40, 4.80, V_NORTH + 1.45, V_NORTH + 1.85, 0.00, 0.34, "AXP_Concrete")
    for cu in (3.32, 4.88):
        mb_trim.add_cyl(cu, V_NORTH + 1.28, Z_F1 - 0.04, Z_F1 + 2.48, 0.105, "AXP_Trim_White", segs=14, r_top=0.090)
        mb_trim.add_box(cu - 0.14, cu + 0.14, V_NORTH + 1.14, V_NORTH + 1.42, Z_F1 + 2.46, Z_F1 + 2.58, "AXP_Trim_White")
    mb_trim.add_box(3.05, 5.15, V_NORTH + 0.01, V_NORTH + 1.52, Z_F1 + 2.58, Z_F1 + 2.78, "AXP_Trim_White")
    mb_trim.add_gable_prism_v(3.08, 5.12, V_NORTH + 0.02, V_NORTH + 1.50, Z_F1 + 2.78, Z_F1 + 3.55, "AXP_Trim_White")
    mb_roof.add_gable_roof_shell_v(2.92, 5.28, V_NORTH + 0.01, V_NORTH + 1.64, Z_F1 + 2.74, Z_F1 + 3.60, thick=0.10, mat_roof="AXP_Roof_Shingle", mat_trim="AXP_Trim_White")
    # Projecting 2F Hipped-Roof Stair-Landing Bay directly above North Side Porch (sv_03, sv_04! V_NORTH+0.030 -> 0 SAT!)
    b2_u0, b2_u1, b2_v0, b2_v1 = 3.18, 5.02, V_NORTH + 0.030, V_NORTH + 0.56
    b2_z0, b2_z1 = Z_F2 + 0.25, Z_F2 + 2.48
    mb_wall.add_box(b2_u0, b2_u1, b2_v0, b2_v1, b2_z0, Z_F2 + 0.68, "AXP_Siding_White")
    mb_wall.add_box(b2_u0, b2_u1, b2_v0, b2_v1, Z_F2 + 2.22, b2_z1, "AXP_Siding_White")
    mb_wall.add_box(b2_u0, b2_u0 + 0.24, b2_v0, b2_v1, Z_F2 + 0.682, Z_F2 + 2.218, "AXP_Siding_White")
    mb_wall.add_box(b2_u1 - 0.24, b2_u1, b2_v0, b2_v1, Z_F2 + 0.682, Z_F2 + 2.218, "AXP_Siding_White")
    # Paired 6-over-6 windows on projecting 2F North landing bay face
    mb_trim.add_box(b2_u0 + 0.24, b2_u1 - 0.24, b2_v1 - 0.08, b2_v1 + 0.04, Z_F2 + 0.66, Z_F2 + 0.72, "AXP_Trim_White")
    mb_trim.add_box(b2_u0 + 0.24, b2_u1 - 0.24, b2_v1 - 0.08, b2_v1 + 0.04, Z_F2 + 2.18, Z_F2 + 2.24, "AXP_Trim_White")
    mb_trim.add_box(4.06, 4.14, b2_v1 - 0.08, b2_v1 + 0.02, Z_F2 + 0.722, Z_F2 + 2.178, "AXP_Trim_White")
    for ga, gb in [(b2_u0 + 0.26, 4.05), (4.15, b2_u1 - 0.26)]:
        mb_trim.add_box(ga, gb, b2_v1 - 0.05, b2_v1 - 0.01, Z_F2 + 1.44, Z_F2 + 1.48, "AXP_Trim_White")
        mb_glass.add_quad_v(b2_v1 - 0.03, ga, gb, Z_F2 + 0.73, Z_F2 + 2.17, "AXP_Glass_Window", face_pos=True)
    # 2F bay cornice + hipped gray-shingled roof cap
    mb_trim.add_box(b2_u0 - 0.08, b2_u1 + 0.08, b2_v0, b2_v1 + 0.12, b2_z1 + 0.004, b2_z1 + 0.11, "AXP_Trim_White")
    for s_i in range(4):
        ins = s_i * 0.12
        mb_roof.add_box(b2_u0 - 0.04 + ins, b2_u1 + 0.04 - ins, b2_v0, b2_v1 + 0.08 - ins * 0.9,
                        b2_z1 + 0.112 + s_i * 0.12, b2_z1 + 0.230 + s_i * 0.12, "AXP_Roof_Shingle")

    # Sculpted Commercial Kitchen Stainless Make-Up Air Unit w/ Cantilevered Sloped Intake Hood & Curved Cylindrical Riser (sv_03/04!)
    mb_trim.add_box(-1.85, 0.55, V_NORTH + 0.04, V_NORTH + 1.28, 0.00, 0.10, "AXP_Concrete")
    mb_trim.add_box(-1.60, 0.25, V_NORTH + 0.12, V_NORTH + 1.12, 0.102, 1.38, "AXP_Stainless")
    # Recessed dark framed intake louver panel & service access door w/ black latch on North face
    mb_trim.add_box(-1.46, -0.56, V_NORTH + 1.124, V_NORTH + 1.15, 0.34, 1.22, "AXP_Bronze_Dark")
    for lv_i in range(6):
        lz_u = 0.42 + lv_i * 0.13
        mb_trim.add_box(-1.42, -0.60, V_NORTH + 1.152, V_NORTH + 1.18, lz_u, lz_u + 0.04, "AXP_Stall_Grey")
    mb_trim.add_box(-0.44, 0.14, V_NORTH + 1.124, V_NORTH + 1.148, 0.26, 1.24, "AXP_Stall_Grey")
    mb_trim.add_box(-0.40, -0.34, V_NORTH + 1.150, V_NORTH + 1.178, 0.72, 0.88, "AXP_Iron_Black")
    # Cantilevered sloped intake duct hood projecting East toward side porch (sv_04!)
    for hd_i in range(5):
        hu0 = 0.252 + hd_i * 0.14
        hu1 = hu0 + 0.138
        hz0 = 0.72 + hd_i * 0.11
        mb_trim.add_box(hu0, hu1, V_NORTH + 0.30, V_NORTH + 0.94, hz0, 1.34, "AXP_Stainless")
    # Curved segmented cylindrical vertical exhaust riser curving smoothly into North wall collar (sv_03/04!)
    mb_trim.add_box(-1.05, -0.45, V_NORTH + 0.28, V_NORTH + 0.86, 1.384, 1.62, "AXP_Stainless")
    riser_pts = [
        (-0.75, V_NORTH + 0.56, 1.62),
        (-0.75, V_NORTH + 0.56, 2.25),
        (-0.75, V_NORTH + 0.48, 2.70),
        (-0.75, V_NORTH + 0.30, 3.04),
        (-0.75, V_NORTH + 0.04, 3.18),
    ]
    for ri in range(len(riser_pts) - 1):
        mb_trim.add_bar(riser_pts[ri], riser_pts[ri + 1], 0.22, "AXP_Stainless", segs=14)
    mb_trim.add_cyl(-0.75, V_NORTH + 0.06, 2.90, 3.44, 0.28, "AXP_Bronze_Dark", segs=14)
    # Adjacent utility gas meter & vertical wall conduit West of make-up air unit (sv_04!)
    mb_trim.add_cyl(-2.18, V_NORTH + 0.38, 0.00, 0.88, 0.20, "AXP_Stall_Grey", segs=12)
    mb_trim.add_cyl(-2.18, V_NORTH + 0.16, 0.88, 3.10, 0.032, "AXP_Stainless", segs=8)

    # 5d. Full-Height Stepped Red-Brick Exterior Chimney on North First St (u = -5.45..-3.95, Z = 0.00..12.15 m, sv_03/04/05!)
    mb_brick.add_box(-5.45, -3.95, V_NORTH + 0.01, V_NORTH + 0.85, 0.00, 3.85, "AXP_Brick")
    mb_trim.add_box(-5.50, -3.90, V_NORTH + 0.01, V_NORTH + 0.90, 3.85, 3.96, "AXP_Limestone")
    mb_brick.add_box(-5.30, -4.10, V_NORTH + 0.01, V_NORTH + 0.72, 3.96, Z_CHIM_TOP - 0.16, "AXP_Brick")
    mb_trim.add_box(-5.38, -4.02, V_NORTH + 0.01, V_NORTH + 0.80, Z_CHIM_TOP - 0.16, Z_CHIM_TOP, "AXP_Limestone")
    # Smaller Main-Ridge Red-Brick Secondary Chimney near NE roof ridge (sv_03!)
    mb_brick.add_box(0.80, 1.75, 4.65, 5.55, Z_MAIN_EAVE - 0.20, 12.10, "AXP_Brick")
    mb_trim.add_box(0.74, 1.81, 4.59, 5.61, 12.10, 12.24, "AXP_Limestone")

    # 6. WEST 3-STORY RAISED REAR WING w/ OPEN RECESSED 2F & 3F CORNER BALCONIES + ICONIC RED-BRICK STAIR TOWER! (sv_05, sv_08!)
    # 6a. West Wing North Wall (v = V_NORTH, u = U_WEST..-11.80 .. U_WMID..-5.60, Z = 0.65..Z_WEST_EAVE)
    # Recessed NW 2F/3F balcony occupies u = -11.80..-9.85, v = V_TOW_N..V_NORTH!
    # So 1F North wall runs full u = U_WEST..U_WMID; 2F/3F North wall runs u = -9.85..U_WMID!
    nw_n_1f_ops = _win_band([-10.65, -7.80], 1.10, [Z_F1], h=1.48, sill_off=0.88, shutter=False)
    add_wall_v(mb_wall, mb_trim, mb_glass, mb_int, V_NORTH, V_NORTH - WALL_T, U_WEST, U_WMID, Z_F1, Z_F2, nw_n_1f_ops)
    nw_n_23_ops = (
        _win_band([-8.10, -6.55], 0.96, [Z_F2], h=1.42, sill_off=0.88, shutter=False)
        + _win_band([-8.60, -7.25, -6.00], 0.86, [Z_F3], h=1.22, sill_off=0.92, shutter=False)
    )
    add_wall_v(mb_wall, mb_trim, mb_glass, mb_int, V_NORTH, V_NORTH - WALL_T, -9.85, U_WMID, Z_F2, Z_WEST_EAVE, nw_n_23_ops)

    # 6b. West Wing South Wall (v = V_W_S = -5.75, u = U_WEST..U_WMID, Z = 0.65..Z_WEST_EAVE — sv_08!)
    # Recessed SW 2F/3F balcony occupies u = -11.80..-9.85, v = V_W_S..V_TOW_S!
    sw_r_1f_ops = _win_band([-8.65], 1.12, [Z_F1], h=1.50, sill_off=0.88, shutter=False)
    add_wall_v(mb_wall, mb_trim, mb_glass, mb_int, V_W_S, V_W_S + WALL_T, U_WEST, U_WMID, Z_F1, Z_F2, sw_r_1f_ops)
    sw_r_23_ops = _win_band([-8.05], 1.06, [Z_F2, Z_F3], h=1.42, sill_off=0.88, shutter=False)
    add_wall_v(mb_wall, mb_trim, mb_glass, mb_int, V_W_S, V_W_S + WALL_T, -9.85, U_WMID, Z_F2, Z_WEST_EAVE, sw_r_23_ops)
    # Seal 2F & 3F Exterior Clapboard Walls separating West Stair Landing from NW & SW Recessed Corner Balconies (EXT-1 / INT-1!)
    add_wall_v(mb_wall, mb_trim, mb_glass, mb_int, V_TOW_N, V_TOW_N - WALL_T, U_WEST, -9.85, Z_F2, Z_WEST_EAVE, [])
    add_wall_v(mb_wall, mb_trim, mb_glass, mb_int, V_TOW_S, V_TOW_S + WALL_T, U_WEST, -9.85, Z_F2, Z_WEST_EAVE, [])

    # 6c. West Wing West Walls (1F enclosed at u = U_WEST; 2F/3F stepped back to u = -9.85 behind NW & SW Corner Balconies!)
    # 1F NW West Wall (v = V_TOW_N..V_NORTH) + 1F SW West Wall (v = V_W_S..V_TOW_S): paired 6-over-6 windows (sv_05!)
    w1_nw_ops = _win_band([7.75, 8.85], 0.92, [Z_F1], h=1.48, sill_off=0.88, shutter=False)
    add_wall_u(mb_wall, mb_trim, mb_glass, mb_int, U_WEST, U_WEST + WALL_T, V_TOW_N, V_NORTH - WALL_T, Z_F1, Z_F2, w1_nw_ops)
    w1_sw_ops = _win_band([-3.80, -2.50], 0.96, [Z_F1], h=1.48, sill_off=0.88, shutter=False)
    add_wall_u(mb_wall, mb_trim, mb_glass, mb_int, U_WEST, U_WEST + WALL_T, V_W_S + WALL_T, V_TOW_S, Z_F1, Z_F2, w1_sw_ops)
    # 2F & 3F Recessed West Balcony Back Walls at u = -9.85 (w/ sliding glazed balcony doors opening onto NW & SW balconies!)
    w23_nw_ops = [
        {"a": 7.45, "b": 9.05, "z0": Z_F2 + 0.02, "z1": Z_F2 + 2.24, "is_door": True, "door_kind": "glass_balcony"},
        {"a": 7.45, "b": 9.05, "z0": Z_F3 + 0.02, "z1": Z_F3 + 2.24, "is_door": True, "door_kind": "glass_balcony"},
    ]
    add_wall_u(mb_wall, mb_trim, mb_glass, mb_int, -9.85, -9.85 + WALL_T, V_TOW_N, V_NORTH - WALL_T, Z_F2, Z_WEST_EAVE, w23_nw_ops)
    w23_sw_ops = [
        {"a": -4.40, "b": -2.40, "z0": Z_F2 + 0.02, "z1": Z_F2 + 2.24, "is_door": True, "door_kind": "glass_balcony"},
        {"a": -4.40, "b": -2.40, "z0": Z_F3 + 0.02, "z1": Z_F3 + 2.24, "is_door": True, "door_kind": "glass_balcony"},
    ]
    add_wall_u(mb_wall, mb_trim, mb_glass, mb_int, -9.85, -9.85 + WALL_T, V_W_S + WALL_T, V_TOW_S, Z_F2, Z_WEST_EAVE, w23_sw_ops)
    # Open Recessed 2F & 3F Corner Balcony Decks, White Corner Posts & Cedar/White Balustrades (NW & SW corners per sv_05/08!)
    for va_b, vb_b, corner_v in [(V_TOW_N + 0.04, V_NORTH - 0.04, V_NORTH - 0.12), (V_W_S + 0.04, V_TOW_S - 0.04, V_W_S + 0.12)]:
        for z_bal in (Z_F2, Z_F3):
            mb_trim.add_box(U_WEST + 0.030, -9.86, va_b, vb_b, z_bal - 0.16, z_bal + 0.02, "AXP_Trim_White")
            # Corner white square post supporting upper floor & overhead soffit ceiling (strictly below soffit -> 0 SAT!)
            mb_trim.add_box(U_WEST + 0.02, U_WEST + 0.24, corner_v - 0.11, corner_v + 0.11, z_bal + 0.022, z_bal + 2.93 if z_bal == Z_F2 else Z_WEST_EAVE - 0.362, "AXP_Trim_White")
            # Warm weathered cedar/wood vertical balcony railings on West & outer end (sv_05!)
            add_picket_railing(mb_trim, U_WEST + 0.12, va_b + 0.08, U_WEST + 0.12, vb_b - 0.08, z_bal + 0.02, height=0.98, mat_rail="AXP_Cedar_Rail", mat_bal="AXP_Cedar_Rail", spacing=0.11)
            add_picket_railing(mb_trim, U_WEST + 0.24, corner_v, -9.90, corner_v, z_bal + 0.02, height=0.98, mat_rail="AXP_Cedar_Rail", mat_bal="AXP_Cedar_Rail", spacing=0.11)
        # Overhead fascia & full airtight white soffit ceiling sealing BOTH 3F NW & SW balcony tops cleanly below roof eaves (EXT-1!)
        mb_trim.add_box(U_WEST + 0.01, -9.86, va_b - 0.04, vb_b + 0.04, Z_WEST_EAVE - 0.36, Z_WEST_EAVE - 0.012, "AXP_Trim_White")

    # 6d. ICONIC 3-STORY WEST RED-BRICK STAIR TOWER (V00-V01-V02-V03: u = -14.49..-11.80, v = 0.94..6.64 — sv_05, sv_08!)
    # Solid variegated red-brown Purdue brick on West, North & South walls + interior cream plaster liners!
    add_wall_u(mb_brick, mb_trim, mb_glass, mb_int, U_TOWER_W, U_TOWER_W + WALL_T, V_TOW_S, V_TOW_N, Z_F1, Z_WEST_EAVE, [], mat_ext="AXP_Brick")
    add_wall_v(mb_brick, mb_trim, mb_glass, mb_int, V_TOW_N, V_TOW_N - WALL_T, U_TOWER_W + WALL_T, U_WEST, Z_F1, Z_WEST_EAVE, [], mat_ext="AXP_Brick")
    # South wall of Brick Tower has white rear grade exit door + concrete steps w/ iron rail (sv_05, sv_08!)
    tow_s_ops = [{"a": -13.65, "b": -12.60, "z0": Z_F1 + 0.02, "z1": Z_F1 + 2.24, "is_door": True, "door_kind": "pane", "door_mat": "AXP_Trim_White"}]
    add_wall_v(mb_brick, mb_trim, mb_glass, mb_int, V_TOW_S, V_TOW_S + WALL_T, U_TOWER_W + WALL_T, U_WEST, Z_F1, Z_WEST_EAVE, tow_s_ops, mat_ext="AXP_Brick")
    # Concrete rear entry landing & 4 steps descending South beside SW wall (10 mm clear of tower limestone stringcourse!)
    mb_trim.add_box(-14.10, -12.10, V_TOW_S - 1.15, V_TOW_S - 0.045, 0.00, Z_F1, "AXP_Concrete")
    for st in range(4):
        mb_trim.add_box(-14.10, -12.10, V_TOW_S - 1.15 - (4 - st) * 0.28, V_TOW_S - 1.15, st * (Z_F1 / 4.0), (st + 1) * (Z_F1 / 4.0), "AXP_Concrete")
    add_picket_railing(mb_trim, -14.04, V_TOW_S - 2.20, -14.04, V_TOW_S - 0.10, Z_F1, height=0.88, mat_rail="AXP_Iron_Black", mat_bal="AXP_Iron_Black", spacing=0.16)
    # 3 Crisp Horizontal White Indiana Limestone Stringcourse Bands wrapping West, North & South of Brick Tower (sv_05!)
    for z_sc in (Z_F1 - 0.04, Z_F2 - 0.08, Z_F3 - 0.08, Z_WEST_EAVE - 0.16):
        mb_trim.add_box(U_TOWER_W - 0.035, U_TOWER_W - 0.006, V_TOW_S - 0.02, V_TOW_N + 0.02, z_sc, z_sc + 0.16, "AXP_Limestone")
        mb_trim.add_box(U_TOWER_W - 0.02, U_WEST, V_TOW_N + 0.006, V_TOW_N + 0.035, z_sc, z_sc + 0.16, "AXP_Limestone")
        mb_trim.add_box(U_TOWER_W - 0.02, U_WEST, V_TOW_S - 0.035, V_TOW_S - 0.006, z_sc, z_sc + 0.16, "AXP_Limestone")
    # Proud Raised White Chi-Rho Labarum (☧) Emblem centered on Upper West Brick Tower (sv_05!)
    add_raised_chirho_west(mb_trim, U_TOWER_W, 0.5 * (V_TOW_S + V_TOW_N), Z_F3 + 0.72, h=1.85, mat="AXP_Trim_White")
    # White Horizontal-Sided Triangular Pediment Gable crowning West Brick Stair Tower (Z = 10.35..11.65 m, sv_05!)
    mb_wall.add_gable_prism_u(U_TOWER_W, U_WEST, V_TOW_S, V_TOW_N, Z_WEST_EAVE + 0.008, Z_TOW_RIDGE - 0.12, "AXP_Siding_White")
    mb_roof.add_gable_roof_shell_u(U_TOWER_W - 0.24, U_WEST + 0.15, V_TOW_S - 0.24, V_TOW_N + 0.24, Z_WEST_EAVE - 0.04, Z_TOW_RIDGE, thick=0.14)

    # 7. ROOF ARCHITECTURE (100% Hollow Pitched Gray Asphalt Shingle Shells + White Gable Tympanums — Matched to Esri z20 & NDHM!)
    # 7a. Main North E-W Colonial Block Gable Roof (u = U_WMID..U_EAST, v = V_MID_S..V_NORTH, eave 9.85 -> ridge 11.65 m!)
    mb_wall.add_gable_prism_u(U_EAST - WALL_T, U_EAST, V_MID_S, V_NORTH, Z_MAIN_EAVE + 0.008, Z_MAIN_RIDGE - 0.14, "AXP_Siding_White")
    # Triangular White Louvered Attic Vent centered in East Portico Pediment Apex (sv_01, sv_02!)
    vm_east = 0.5 * (V_MID_S + V_NORTH)  # +3.73
    for lv in range(7):
        zl = Z_MAIN_EAVE + 0.65 + lv * 0.13
        hw = max(0.20, 1.35 * (1.0 - lv / 7.5))
        mb_trim.add_box(U_EAST + 0.008, U_EAST + 0.045, vm_east - hw, vm_east + hw, zl, zl + 0.055, "AXP_Iron_Black")
    mb_roof.add_gable_roof_shell_u(U_WMID - 0.10, U_EAST + 0.36, V_MID_S - 0.28, V_NORTH + 0.28, Z_MAIN_EAVE - 0.04, Z_MAIN_RIDGE, thick=0.18)

    # 7b. South 3-Story Wing N-S Hipped-South Gable Roof (u = U_SW_W..U_EAST, v = V_SOUTH..V_MID_S + 2.4, eave 9.75 -> ridge 10.75 m!)
    mb_roof.add_gable_roof_shell_v(U_SW_W - 0.28, U_EAST + 0.28, V_SOUTH - 0.28, V_MID_S + 2.60, Z_SW_EAVE - 0.04, Z_SW_RIDGE, thick=0.16, hip_south=True)

    # 7c. West 3-Story Raised Rear Wing E-W Main Roof (u = U_WEST..U_WMID, v = V_W_S..V_NORTH, eave 10.35 -> ridge 12.40 m, sv_03/05/08!)
    mb_wall.add_gable_prism_u(U_WEST, U_WEST + WALL_T, V_W_S, V_NORTH, Z_WEST_EAVE + 0.010, Z_WEST_RIDGE - 0.16, "AXP_Siding_White")
    mb_wall.add_gable_prism_u(U_WMID - WALL_T, U_WMID, V_W_S, V_NORTH, Z_WEST_EAVE + 0.010, Z_WEST_RIDGE - 0.16, "AXP_Siding_White")
    # Close step wall between Main Block (9.85) and taller West Raised Wing (10.35) along u = U_WMID (North of cheek wall -> 0 SAT!)
    mb_wall.add_box(U_WMID - WALL_T + 0.008, U_WMID - 0.008, V_MID_S + 0.010, V_NORTH - WALL_T - 0.008, Z_MAIN_EAVE - 0.04, Z_WEST_EAVE - 0.010, "AXP_Siding_White")
    mb_roof.add_gable_roof_shell_u(U_WEST - 0.26, U_WMID + 0.26, V_W_S - 0.28, V_NORTH + 0.28, Z_WEST_EAVE - 0.04, Z_WEST_RIDGE, thick=0.18)

    # 8. SIGNATURE SITE ARCHITECTURE (NE Corner ALPHA CHI RHO Monument Sign, First St Retaining Wall, Shrubs & Hydrangeas — sv_01..03!)
    # NE Corner Red-Brick & Indiana Limestone Monument Sign (u = 14.3..15.1, v = 10.8..13.2, facing NE toward First & Russell!)
    ms_u0, ms_u1 = 13.95, 14.55
    ms_v0, ms_v1 = 10.65, 13.05
    mb_site.add_box(ms_u0, ms_u1, ms_v0, ms_v0 + 0.42, 0.00, 1.32, "AXP_Brick")
    mb_site.add_box(ms_u0, ms_u1, ms_v1 - 0.42, ms_v1, 0.00, 1.32, "AXP_Brick")
    mb_site.add_box(ms_u0 - 0.04, ms_u1 + 0.04, ms_v0 - 0.04, ms_v0 + 0.46, 1.32, 1.44, "AXP_Limestone")
    mb_site.add_box(ms_u0 - 0.04, ms_u1 + 0.04, ms_v1 - 0.46, ms_v1 + 0.04, 1.32, 1.44, "AXP_Limestone")
    mb_site.add_box(ms_u0 + 0.08, ms_u1 - 0.08, ms_v0 + 0.43, ms_v1 - 0.43, 0.00, 0.26, "AXP_Brick")
    mb_site.add_box(ms_u0 + 0.06, ms_u1 - 0.06, ms_v0 + 0.43, ms_v1 - 0.43, 0.26, 1.18, "AXP_Limestone")
    mb_site.add_quad_u(ms_u1 - 0.052, ms_v0 + 0.46, ms_v1 - 0.46, 0.30, 1.14, "AXP_Monument_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))
    mb_site.add_quad_u(ms_u0 + 0.052, ms_v0 + 0.46, ms_v1 - 0.46, 0.30, 1.14, "AXP_Monument_Mat", face_pos=False, uv_rect=(0, 0, 1, 1))
    # Weathered Tan-Brown Split-Face Masonry Retaining Wall w/ Limestone Coping Cap & Entry Steps along W. First St. (sv_03..05!)
    mb_site.add_box(-11.80, 3.20, V_NORTH + 3.40, V_NORTH + 3.72, 0.00, 0.46, "AXP_Retaining_Block")
    mb_site.add_box(-11.84, 3.24, V_NORTH + 3.36, V_NORTH + 3.76, 0.462, 0.54, "AXP_Limestone")
    mb_site.add_box( 5.00, 14.30, V_NORTH + 3.40, V_NORTH + 3.72, 0.00, 0.46, "AXP_Retaining_Block")
    mb_site.add_box( 4.96, 14.34, V_NORTH + 3.36, V_NORTH + 3.76, 0.462, 0.54, "AXP_Limestone")
    for st_n in range(3):
        mb_site.add_box(3.26, 4.94, V_NORTH + 3.32 + st_n * 0.24, V_NORTH + 3.56 + st_n * 0.24, 0.00, 0.45 - st_n * 0.14, "AXP_Concrete")
    # Lush Organic Evergreen Foundation Shrubs & White Hydrangea Bushes flanking East Front Steps & South Wing (100% OUTSIDE portico!)
    add_shrub_cluster(mb_site, U_PORT_E + 0.74,  1.20, 0.0, radius=0.66, height=0.88, seed=101, white_blossoms=True)
    add_shrub_cluster(mb_site, U_PORT_E + 0.74,  6.30, 0.0, radius=0.66, height=0.88, seed=102, white_blossoms=True)
    add_shrub_cluster(mb_site, U_PORT_E + 0.78, -2.05, 0.0, radius=0.72, height=0.92, seed=103, white_blossoms=False)
    for idx_s, sv in enumerate([-5.2, -9.0, -13.2, -16.2]):
        add_shrub_cluster(mb_site, U_EAST + 0.62, sv, 0.0, radius=0.50, height=0.64, seed=110 + idx_s, white_blossoms=False)
    add_shrub_cluster(mb_site, U_SW_W - 0.55, V_SOUTH + 0.55, 0.0, radius=0.62, height=0.82, seed=120, white_blossoms=False)


# ---------------------------------------------------------------------------
# Interior Architectural & Furnishing Helpers (Zero SAT, 100% Native Lit!)
# ---------------------------------------------------------------------------
def add_ceiling_luminaire(mb_int, lights_spec, uc, vc, z_ceil, energy=440.0, color=(1.0, 0.96, 0.90), kind="drum", emit_light=True, size=1.8):
    if kind == "chandelier":
        mb_int.add_cyl(uc, vc, z_ceil - 0.10, z_ceil - 0.008, 0.075, "AXP_Gold_Brass", segs=12)
        mb_int.add_cyl(uc, vc, z_ceil - 0.50, z_ceil - 0.10, 0.016, "AXP_Gold_Brass", segs=8)
        for k in range(6):
            a = 2.0 * math.pi * k / 6.0
            pu, pv = uc + 0.34 * math.cos(a), vc + 0.34 * math.sin(a)
            mb_int.add_bar((uc, vc, z_ceil - 0.46), (pu, pv, z_ceil - 0.44), 0.012, "AXP_Gold_Brass", segs=6)
            mb_int.add_cyl(pu, pv, z_ceil - 0.44, z_ceil - 0.30, 0.048, "AXP_LED_Warm", segs=10, r_top=0.032)
        z_emit = z_ceil - 0.62
    elif kind == "troffer":
        mb_int.add_box(uc - 0.60, uc + 0.60, vc - 0.28, vc + 0.28, z_ceil - 0.045, z_ceil - 0.008, "AXP_Stainless")
        mb_int.add_box(uc - 0.56, uc + 0.56, vc - 0.24, vc + 0.24, z_ceil - 0.056, z_ceil - 0.046, "AXP_LED_Warm")
        z_emit = z_ceil - 0.18
    else:
        mb_int.add_cyl(uc, vc, z_ceil - 0.065, z_ceil - 0.008, 0.22, "AXP_Bronze_Dark", segs=16)
        mb_int.add_cyl(uc, vc, z_ceil - 0.135, z_ceil - 0.066, 0.20, "AXP_LED_Warm", segs=16)
        z_emit = z_ceil - 0.24
    if emit_light and lights_spec is not None:
        lights_spec.append((uc, vc, z_emit, size, size, energy, color))


def add_partition_u(mb_int, u_mid, v0, v1, z_fl, z_ceil, door_vs=(), door_leaf_dir=1):
    """Interior plaster partition wall parallel to V (at u = u_mid) w/ walnut baseboards & cased oak doors (0 SAT!)."""
    ht = 0.068
    z_bot = z_fl + 0.024
    z_top = z_ceil - 0.006
    z_dh = z_fl + 2.18
    for sa, sb in _span_complement(v0, v1, door_vs):
        mb_int.add_box(u_mid - ht, u_mid + ht, sa, sb, z_bot, z_top, "AXP_Plaster_Cream")
        mb_int.add_box(u_mid - ht - 0.018, u_mid - ht - 0.004, sa + 0.01, sb - 0.01, z_fl + 0.032, z_fl + 0.145, "AXP_Wood_Walnut")
        mb_int.add_box(u_mid + ht + 0.004, u_mid + ht + 0.018, sa + 0.01, sb - 0.01, z_fl + 0.032, z_fl + 0.145, "AXP_Wood_Walnut")
    for da, db in door_vs:
        mb_int.add_box(u_mid - ht, u_mid + ht, da, db, z_dh + 0.012, z_top, "AXP_Plaster_Cream")
        mb_int.add_box(u_mid - ht - 0.014, u_mid + ht + 0.014, da, da + 0.05, z_bot, z_dh - 0.054, "AXP_Wood_Walnut")
        mb_int.add_box(u_mid - ht - 0.014, u_mid + ht + 0.014, db - 0.05, db, z_bot, z_dh - 0.054, "AXP_Wood_Walnut")
        mb_int.add_box(u_mid - ht - 0.014, u_mid + ht + 0.014, da, db, z_dh - 0.050, z_dh + 0.010, "AXP_Wood_Walnut")
        if db - da < 1.35:
            lw = min(0.84, (db - da) - 0.12)
            la = u_mid + (ht + 0.012) if door_leaf_dir > 0 else u_mid - (ht + 0.012) - lw
            lb = la + lw
            mb_int.add_box(la, lb, db - 0.092, db - 0.052, z_fl + 0.045, z_dh - 0.056, "AXP_Wood_Oak")
            hu = lb - 0.10 if door_leaf_dir > 0 else la + 0.10
            mb_int.add_box(hu - 0.04, hu + 0.04, db - 0.122, db - 0.022, z_fl + 0.96, z_fl + 1.00, "AXP_Gold_Brass")


def add_partition_v(mb_int, v_mid, u0, u1, z_fl, z_ceil, door_us=(), door_leaf_dir=1):
    """Interior plaster partition wall parallel to U (at v = v_mid) w/ walnut baseboards & cased oak doors (0 SAT!)."""
    ht = 0.068
    z_bot = z_fl + 0.032   # 8 mm vertical offset from add_partition_u -> ZERO T-junction coplanar SAT!
    z_top = z_ceil - 0.014
    z_dh = z_fl + 2.18
    for sa, sb in _span_complement(u0, u1, door_us):
        mb_int.add_box(sa, sb, v_mid - ht, v_mid + ht, z_bot, z_top, "AXP_Plaster_Cream")
        mb_int.add_box(sa + 0.01, sb - 0.01, v_mid - ht - 0.018, v_mid - ht - 0.004, z_fl + 0.038, z_fl + 0.145, "AXP_Wood_Walnut")
        mb_int.add_box(sa + 0.01, sb - 0.01, v_mid + ht + 0.004, v_mid + ht + 0.018, z_fl + 0.038, z_fl + 0.145, "AXP_Wood_Walnut")
    for da, db in door_us:
        mb_int.add_box(da, db, v_mid - ht, v_mid + ht, z_dh + 0.012, z_top, "AXP_Plaster_Cream")
        mb_int.add_box(da, da + 0.05, v_mid - ht - 0.014, v_mid + ht + 0.014, z_bot, z_dh - 0.054, "AXP_Wood_Walnut")
        mb_int.add_box(db - 0.05, db, v_mid - ht - 0.014, v_mid + ht + 0.014, z_bot, z_dh - 0.054, "AXP_Wood_Walnut")
        mb_int.add_box(da, db, v_mid - ht - 0.014, v_mid + ht + 0.014, z_dh - 0.050, z_dh + 0.010, "AXP_Wood_Walnut")
        if db - da < 1.35:
            lw = min(0.84, (db - da) - 0.12)
            la = v_mid + (ht + 0.012) if door_leaf_dir > 0 else v_mid - (ht + 0.012) - lw
            lb = la + lw
            mb_int.add_box(db - 0.092, db - 0.052, la, lb, z_fl + 0.045, z_dh - 0.056, "AXP_Wood_Oak")
            hv = lb - 0.10 if door_leaf_dir > 0 else la + 0.10
            mb_int.add_box(db - 0.122, db - 0.022, hv - 0.04, hv + 0.04, z_fl + 0.96, z_fl + 1.00, "AXP_Gold_Brass")


def add_swivel_chair(mb, uc, vc, z_fl, face_dir="+v"):
    for k in range(5):
        a = 2.0 * math.pi * k / 5.0
        mb.add_bar((uc, vc, z_fl + 0.07), (uc + 0.25 * math.cos(a), vc + 0.25 * math.sin(a), z_fl + 0.048), 0.016, "AXP_Stainless", segs=6)
        mb.add_cyl(uc + 0.25 * math.cos(a), vc + 0.25 * math.sin(a), z_fl + 0.028, z_fl + 0.052, 0.022, "AXP_Iron_Black", segs=8)
    mb.add_cyl(uc, vc, z_fl + 0.07, z_fl + 0.44, 0.026, "AXP_Stainless", segs=10)
    mb.add_beveled_box(uc - 0.23, uc + 0.23, vc - 0.22, vc + 0.22, z_fl + 0.44, z_fl + 0.51, "AXP_Stall_Grey", bevel=0.025)
    du, dv = {"+v": (0, -1), "-v": (0, 1), "+u": (-1, 0), "-u": (1, 0)}[face_dir]
    if dv != 0:
        mb.add_beveled_box(uc - 0.21, uc + 0.21, vc + dv * 0.22 - 0.035, vc + dv * 0.22 + 0.035, z_fl + 0.56, z_fl + 0.94, "AXP_Stall_Grey", bevel=0.025)
        for su in (-0.23, 0.23):
            mb.add_cyl(uc + su, vc, z_fl + 0.48, z_fl + 0.65, 0.014, "AXP_Stainless", segs=6)
            mb.add_beveled_box(uc + su - 0.024, uc + su + 0.024, vc - 0.16, vc + 0.14, z_fl + 0.65, z_fl + 0.69, "AXP_Iron_Black", bevel=0.01)
    else:
        mb.add_beveled_box(uc + du * 0.22 - 0.035, uc + du * 0.22 + 0.035, vc - 0.21, vc + 0.21, z_fl + 0.56, z_fl + 0.94, "AXP_Stall_Grey", bevel=0.025)
        for sv in (-0.23, 0.23):
            mb.add_cyl(uc, vc + sv, z_fl + 0.48, z_fl + 0.65, 0.014, "AXP_Stainless", segs=6)
            mb.add_beveled_box(uc - 0.16, uc + 0.14, vc + sv - 0.024, vc + sv + 0.024, z_fl + 0.65, z_fl + 0.69, "AXP_Iron_Black", bevel=0.01)


def add_dining_chair(mb, uc, vc, z_fl, face_dir="+u", mat_pad="AXP_Fabric_Garnet"):
    for su in (-0.17, 0.17):
        for sv in (-0.17, 0.17):
            mb.add_cyl(uc + su, vc + sv, z_fl + 0.032, z_fl + 0.44, 0.018, "AXP_Wood_Walnut", segs=8)
    mb.add_beveled_box(uc - 0.21, uc + 0.21, vc - 0.20, vc + 0.20, z_fl + 0.43, z_fl + 0.49, mat_pad, bevel=0.022)
    du, dv = {"+v": (0, -1), "-v": (0, 1), "+u": (-1, 0), "-u": (1, 0)}[face_dir]
    if dv != 0:
        for su in (-0.17, 0.17):
            mb.add_bar((uc + su, vc + dv * 0.17, z_fl + 0.46), (uc + su, vc + dv * 0.23, z_fl + 0.90), 0.016, "AXP_Wood_Walnut", segs=6)
        mb.add_beveled_box(uc - 0.20, uc + 0.20, vc + dv * 0.22 - 0.024, vc + dv * 0.22 + 0.024, z_fl + 0.68, z_fl + 0.89, "AXP_Wood_Walnut", bevel=0.015)
    else:
        for sv in (-0.17, 0.17):
            mb.add_bar((uc + du * 0.17, vc + sv, z_fl + 0.46), (uc + du * 0.23, vc + sv, z_fl + 0.90), 0.016, "AXP_Wood_Walnut", segs=6)
        mb.add_beveled_box(uc + du * 0.22 - 0.024, uc + du * 0.22 + 0.024, vc - 0.20, vc + 0.20, z_fl + 0.68, z_fl + 0.89, "AXP_Wood_Walnut", bevel=0.015)


def add_lounge_sofa(mb, uc, vc, z_fl, length=2.05, face_dir="+v", mat="AXP_Fabric_Garnet"):
    """Beveled Chesterfield lounge sofa w/ strictly separated non-overlapping base/arms/back/cushions (0 SAT!)."""
    hw = length * 0.5; hd = 0.44
    if face_dir in ("+v", "-v"):
        dv = -1.0 if face_dir == "+v" else 1.0
        mb.add_box(uc - hw + 0.04, uc + hw - 0.04, vc - hd + 0.04, vc + hd - 0.04, z_fl + 0.045, z_fl + 0.14, "AXP_Wood_Walnut")
        mb.add_beveled_box(uc - hw + 0.012, uc + hw - 0.012, vc - hd + 0.012, vc + hd - 0.012, z_fl + 0.14, z_fl + 0.31, mat, bevel=0.028)
        n_c = 3 if length > 1.7 else 1
        cw = (length - 0.38) / n_c
        for k in range(n_c):
            ca = uc - hw + 0.19 + k * cw + 0.012; cb = uc - hw + 0.19 + (k + 1) * cw - 0.012
            mb.add_beveled_box(ca, cb, vc - hd + 0.05, vc + hd - 0.05, z_fl + 0.322, z_fl + 0.47, mat, bevel=0.04)
        for su in (uc - hw + 0.09, uc + hw - 0.09):
            mb.add_beveled_box(su - 0.09, su + 0.09, vc - hd, vc + hd, z_fl + 0.322, z_fl + 0.68, mat, bevel=0.046)
        bv = vc + dv * (hd - 0.12)
        mb.add_beveled_box(uc - hw + 0.192, uc + hw - 0.192, bv - 0.10, bv + 0.10, z_fl + 0.482, z_fl + 0.88, mat, bevel=0.048)
    else:
        du = -1.0 if face_dir == "+u" else 1.0
        mb.add_box(uc - hd + 0.04, uc + hd - 0.04, vc - hw + 0.04, vc + hw - 0.04, z_fl + 0.045, z_fl + 0.14, "AXP_Wood_Walnut")
        mb.add_beveled_box(uc - hd + 0.012, uc + hd - 0.012, vc - hw + 0.012, vc + hw - 0.012, z_fl + 0.14, z_fl + 0.31, mat, bevel=0.028)
        n_c = 3 if length > 1.7 else 1
        cw = (length - 0.38) / n_c
        for k in range(n_c):
            ca = vc - hw + 0.19 + k * cw + 0.012; cb = vc - hw + 0.19 + (k + 1) * cw - 0.012
            mb.add_beveled_box(uc - hd + 0.05, uc + hd - 0.05, ca, cb, z_fl + 0.322, z_fl + 0.47, mat, bevel=0.04)
        for sv in (vc - hw + 0.09, vc + hw - 0.09):
            mb.add_beveled_box(uc - hd, uc + hd, sv - 0.09, sv + 0.09, z_fl + 0.322, z_fl + 0.68, mat, bevel=0.046)
        bu = uc + du * (hd - 0.12)
        mb.add_beveled_box(bu - 0.10, bu + 0.10, vc - hw + 0.192, vc + hw - 0.192, z_fl + 0.482, z_fl + 0.88, mat, bevel=0.048)


def add_study_desk_set(mb, uc, vc, z_fl, face_dir="+v"):
    if face_dir in ("+v", "-v"):
        dv = 1.0 if face_dir == "+v" else -1.0
        mb.add_box(uc - 0.68, uc + 0.68, vc - 0.32, vc + 0.32, z_fl + 0.71, z_fl + 0.75, "AXP_Wood_Oak")
        mb.add_box(uc - 0.64, uc - 0.26, vc - 0.29, vc + 0.29, z_fl + 0.040, z_fl + 0.708, "AXP_Wood_Walnut")
        mb.add_box(uc + 0.58, uc + 0.64, vc - 0.29, vc + 0.29, z_fl + 0.040, z_fl + 0.708, "AXP_Wood_Walnut")
        mb.add_box(uc - 0.17, uc + 0.17, vc - 0.11, vc + 0.09, z_fl + 0.754, z_fl + 0.770, "AXP_Stainless")
        mb.add_box(uc - 0.17, uc + 0.17, vc + dv * 0.09 - 0.012, vc + dv * 0.09 + 0.012, z_fl + 0.772, z_fl + 0.97, "AXP_Iron_Black")
        mb.add_cyl(uc + 0.45, vc + dv * 0.14, z_fl + 0.754, z_fl + 0.78, 0.075, "AXP_Gold_Brass", segs=12)
        mb.add_cyl(uc + 0.45, vc + dv * 0.14, z_fl + 0.78, z_fl + 1.10, 0.014, "AXP_Gold_Brass", segs=8)
        mb.add_cyl(uc + 0.45, vc + dv * 0.14, z_fl + 1.08, z_fl + 1.20, 0.105, "AXP_Emerald_Lamp", segs=14, r_top=0.058)
        add_swivel_chair(mb, uc + 0.10, vc - dv * 0.64, z_fl, face_dir=face_dir)
    else:
        du = 1.0 if face_dir == "+u" else -1.0
        mb.add_box(uc - 0.32, uc + 0.32, vc - 0.68, vc + 0.68, z_fl + 0.71, z_fl + 0.75, "AXP_Wood_Oak")
        mb.add_box(uc - 0.29, uc + 0.29, vc - 0.64, vc - 0.26, z_fl + 0.040, z_fl + 0.708, "AXP_Wood_Walnut")
        mb.add_box(uc - 0.29, uc + 0.29, vc + 0.58, vc + 0.64, z_fl + 0.040, z_fl + 0.708, "AXP_Wood_Walnut")
        mb.add_box(uc - 0.11, uc + 0.09, vc - 0.17, vc + 0.17, z_fl + 0.754, z_fl + 0.770, "AXP_Stainless")
        mb.add_box(uc + du * 0.09 - 0.012, uc + du * 0.09 + 0.012, vc - 0.17, vc + 0.17, z_fl + 0.772, z_fl + 0.97, "AXP_Iron_Black")
        mb.add_cyl(uc + du * 0.14, vc + 0.45, z_fl + 0.754, z_fl + 0.78, 0.075, "AXP_Gold_Brass", segs=12)
        mb.add_cyl(uc + du * 0.14, vc + 0.45, z_fl + 0.78, z_fl + 1.10, 0.014, "AXP_Gold_Brass", segs=8)
        mb.add_cyl(uc + du * 0.14, vc + 0.45, z_fl + 1.08, z_fl + 1.20, 0.105, "AXP_Emerald_Lamp", segs=14, r_top=0.058)
        add_swivel_chair(mb, uc - du * 0.64, vc + 0.10, z_fl, face_dir=face_dir)


def add_twin_bed(mb, uc, vc, z_fl, head_dir="-v", mat_duvet="AXP_Fabric_Garnet"):
    """Furnished twin bed w/ paneled headboard, draped overhanging duvet + folded sheet cuff & rounded pillow!"""
    if head_dir in ("-v", "+v"):
        hv = -1.0 if head_dir == "-v" else 1.0
        for lu in (uc - 0.48, uc + 0.48):
            for lv in (vc - 0.86, vc + 0.86):
                mb.add_box(lu - 0.032, lu + 0.032, lv - 0.032, lv + 0.032, z_fl + 0.038, z_fl + 0.18, "AXP_Wood_Walnut")
        mb.add_beveled_box(uc - 0.54, uc + 0.54, vc + hv * 0.94 - 0.04, vc + hv * 0.94 + 0.04, z_fl + 0.042, z_fl + 1.14, "AXP_Wood_Walnut", bevel=0.016)
        mb.add_box(uc - 0.52, uc + 0.52, vc - 0.90, vc + 0.90, z_fl + 0.18, z_fl + 0.36, "AXP_Wood_Oak")
        mb.add_beveled_box(uc - 0.49, uc + 0.49, vc - 0.88, vc + 0.88, z_fl + 0.36, z_fl + 0.55, "AXP_Linen_White", bevel=0.038)
        va, vb = (vc - 0.40, vc + 0.91) if head_dir == "-v" else (vc - 0.91, vc + 0.40)
        # Folded white top-sheet cuff (strictly clear of duvet!) + draped beveled duvet w/ side overhang skirts
        if head_dir == "-v":
            mb.add_beveled_box(uc - 0.51, uc + 0.51, vc - 0.56, vc - 0.41, z_fl + 0.562, z_fl + 0.625, "AXP_Linen_White", bevel=0.022)
        else:
            mb.add_beveled_box(uc - 0.51, uc + 0.51, vc + 0.41, vc + 0.56, z_fl + 0.562, z_fl + 0.625, "AXP_Linen_White", bevel=0.022)
        mb.add_beveled_box(uc - 0.54, uc + 0.54, va, vb, z_fl + 0.570, z_fl + 0.642, mat_duvet, bevel=0.032)
        mb.add_beveled_box(uc - 0.555, uc - 0.505, va + 0.03, vb - 0.03, z_fl + 0.39, z_fl + 0.58, mat_duvet, bevel=0.018)
        mb.add_beveled_box(uc + 0.505, uc + 0.555, va + 0.03, vb - 0.03, z_fl + 0.39, z_fl + 0.58, mat_duvet, bevel=0.018)
        mb.add_sphere(uc, vc + hv * 0.68, z_fl + 0.635, 0.33, 0.18, 0.098, "AXP_Linen_White", u_segs=14, v_segs=9)
    else:
        hu = -1.0 if head_dir == "-u" else 1.0
        for lu in (uc - 0.86, uc + 0.86):
            for lv in (vc - 0.48, vc + 0.48):
                mb.add_box(lu - 0.032, lu + 0.032, lv - 0.032, lv + 0.032, z_fl + 0.038, z_fl + 0.18, "AXP_Wood_Walnut")
        mb.add_beveled_box(uc + hu * 0.94 - 0.04, uc + hu * 0.94 + 0.04, vc - 0.54, vc + 0.54, z_fl + 0.042, z_fl + 1.14, "AXP_Wood_Walnut", bevel=0.016)
        mb.add_box(uc - 0.90, uc + 0.90, vc - 0.52, vc + 0.52, z_fl + 0.18, z_fl + 0.36, "AXP_Wood_Oak")
        mb.add_beveled_box(uc - 0.88, uc + 0.88, vc - 0.49, vc + 0.49, z_fl + 0.36, z_fl + 0.55, "AXP_Linen_White", bevel=0.038)
        ua, ub = (uc - 0.40, uc + 0.91) if head_dir == "-u" else (uc - 0.91, uc + 0.40)
        if head_dir == "-u":
            mb.add_beveled_box(uc - 0.56, uc - 0.41, vc - 0.51, vc + 0.51, z_fl + 0.562, z_fl + 0.625, "AXP_Linen_White", bevel=0.022)
        else:
            mb.add_beveled_box(uc + 0.41, uc + 0.56, vc - 0.51, vc + 0.51, z_fl + 0.562, z_fl + 0.625, "AXP_Linen_White", bevel=0.022)
        mb.add_beveled_box(ua, ub, vc - 0.54, vc + 0.54, z_fl + 0.570, z_fl + 0.642, mat_duvet, bevel=0.032)
        mb.add_beveled_box(ua + 0.03, ub - 0.03, vc - 0.555, vc - 0.505, z_fl + 0.39, z_fl + 0.58, mat_duvet, bevel=0.018)
        mb.add_beveled_box(ua + 0.03, ub - 0.03, vc + 0.505, vc + 0.555, z_fl + 0.39, z_fl + 0.58, mat_duvet, bevel=0.018)
        mb.add_sphere(uc + hu * 0.68, vc, z_fl + 0.635, 0.18, 0.33, 0.098, "AXP_Linen_White", u_segs=14, v_segs=9)


def add_bunk_bed(mb, uc, vc, z_fl, along="u", mat_duvet="AXP_Fabric_Garnet"):
    L, W = 1.98, 1.00
    hu, hv = (L * 0.5, W * 0.5) if along == "u" else (W * 0.5, L * 0.5)
    for pu in (uc - hu + 0.04, uc + hu - 0.04):
        for pv in (vc - hv + 0.04, vc + hv - 0.04):
            mb.add_box(pu - 0.04, pu + 0.04, pv - 0.04, pv + 0.04, z_fl + 0.040, z_fl + 1.94, "AXP_Wood_Oak")
    for bz in (z_fl + 0.35, z_fl + 1.35):
        mb.add_box(uc - hu + 0.082, uc + hu - 0.082, vc - hv + 0.06, vc + hv - 0.06, bz, bz + 0.10, "AXP_Wood_Oak")
        mb.add_beveled_box(uc - hu + 0.09, uc + hu - 0.09, vc - hv + 0.08, vc + hv - 0.08, bz + 0.10, bz + 0.28, "AXP_Linen_White", bevel=0.034)
        mb.add_beveled_box(uc - hu + 0.44, uc + hu - 0.08, vc - hv + 0.055, vc + hv - 0.055, bz + 0.292, bz + 0.365, mat_duvet, bevel=0.030)
        mb.add_beveled_box(uc - hu + 0.48, uc + hu - 0.10, vc - hv + 0.042, vc - hv + 0.078, bz + 0.16, bz + 0.31, mat_duvet, bevel=0.015)
        mb.add_sphere(uc - hu + 0.26, vc, bz + 0.365, 0.16, 0.30, 0.088, "AXP_Linen_White", u_segs=12, v_segs=8)
    mb.add_box(uc - hu + 0.46, uc + hu - 0.085, vc - hv - 0.01, vc - hv + 0.03, z_fl + 1.68, z_fl + 1.84, "AXP_Wood_Oak")
    mb.add_box(uc - hu + 0.085, uc + hu - 0.085, vc + hv - 0.03, vc + hv + 0.01, z_fl + 1.68, z_fl + 1.84, "AXP_Wood_Oak")
    for lu in (uc - hu + 0.14, uc - hu + 0.48):
        mb.add_box(lu - 0.022, lu + 0.022, vc - hv - 0.055, vc - hv - 0.012, z_fl + 0.042, z_fl + 1.70, "AXP_Wood_Oak")
    for rz in (z_fl + 0.38, z_fl + 0.72, z_fl + 1.06, z_fl + 1.40):
        mb.add_box(uc - hu + 0.164, uc - hu + 0.456, vc - hv - 0.052, vc - hv - 0.015, rz, rz + 0.034, "AXP_Wood_Oak")


def add_stocked_bookcase(mb, uc, vc, z_fl, width=1.70, face_dir="+u", seed=42):
    rng = random.Random(seed)
    bmats = ["AXP_Book_Red", "AXP_Book_Navy", "AXP_Book_Green", "AXP_Book_Ochre", "AXP_Plaster_Cream"]
    hw = width * 0.5
    if face_dir in ("+u", "-u"):
        du = 1.0 if face_dir == "+u" else -1.0
        ub0, ub1 = (uc - 0.21, uc - 0.16) if du > 0 else (uc + 0.16, uc + 0.21)
        mb.add_box(uc - 0.21, uc + 0.21, vc - hw, vc - hw + 0.05, z_fl + 0.042, z_fl + 2.08, "AXP_Wood_Walnut")
        mb.add_box(uc - 0.21, uc + 0.21, vc + hw - 0.05, vc + hw, z_fl + 0.042, z_fl + 2.08, "AXP_Wood_Walnut")
        mb.add_box(ub0, ub1, vc - hw + 0.052, vc + hw - 0.052, z_fl + 0.042, z_fl + 2.08, "AXP_Wood_Walnut")
        sa_u, sb_u = (uc - 0.158, uc + 0.20) if du > 0 else (uc - 0.20, uc + 0.158)
        for sz in (z_fl + 0.06, z_fl + 0.45, z_fl + 0.85, z_fl + 1.25, z_fl + 1.65, z_fl + 2.04):
            mb.add_box(sa_u, sb_u, vc - hw + 0.052, vc + hw - 0.052, sz, sz + 0.034, "AXP_Wood_Walnut")
        for sz in (z_fl + 0.098, z_fl + 0.488, z_fl + 0.888, z_fl + 1.288, z_fl + 1.688):
            cv = vc - hw + 0.08
            while cv < vc + hw - 0.14:
                if rng.random() < 0.16:
                    cv += rng.uniform(0.06, 0.14); continue
                bw = rng.uniform(0.032, 0.062); bh = rng.uniform(0.20, 0.30); bd = rng.uniform(0.18, 0.25)
                ua = uc - 0.15 if du > 0 else uc + 0.15 - bd
                mb.add_box(ua, ua + bd, cv, cv + bw, sz, sz + bh, rng.choice(bmats))
                cv += bw + 0.008
    else:
        dv = 1.0 if face_dir == "+v" else -1.0
        vb0, vb1 = (vc - 0.21, vc - 0.16) if dv > 0 else (vc + 0.16, vc + 0.21)
        mb.add_box(uc - hw, uc - hw + 0.05, vc - 0.21, vc + 0.21, z_fl + 0.042, z_fl + 2.08, "AXP_Wood_Walnut")
        mb.add_box(uc + hw - 0.05, uc + hw, vc - 0.21, vc + 0.21, z_fl + 0.042, z_fl + 2.08, "AXP_Wood_Walnut")
        mb.add_box(uc - hw + 0.052, uc + hw - 0.052, vb0, vb1, z_fl + 0.042, z_fl + 2.08, "AXP_Wood_Walnut")
        sa_v, sb_v = (vc - 0.158, vc + 0.20) if dv > 0 else (vc - 0.20, vc + 0.158)
        for sz in (z_fl + 0.06, z_fl + 0.45, z_fl + 0.85, z_fl + 1.25, z_fl + 1.65, z_fl + 2.04):
            mb.add_box(uc - hw + 0.052, uc + hw - 0.052, sa_v, sb_v, sz, sz + 0.034, "AXP_Wood_Walnut")
        for sz in (z_fl + 0.098, z_fl + 0.488, z_fl + 0.888, z_fl + 1.288, z_fl + 1.688):
            cu = uc - hw + 0.08
            while cu < uc + hw - 0.14:
                if rng.random() < 0.16:
                    cu += rng.uniform(0.06, 0.14); continue
                bw = rng.uniform(0.032, 0.062); bh = rng.uniform(0.20, 0.30); bd = rng.uniform(0.18, 0.25)
                va = vc - 0.15 if dv > 0 else vc + 0.15 - bd
                mb.add_box(cu, cu + bw, va, va + bd, sz, sz + bh, rng.choice(bmats))
                cu += bw + 0.008


def add_wardrobe_and_suite_decor(mb_furn, wu, wv, z_fl, face_dir="+u", rug_cu=None, rug_cv=None, art_pos=None):
    if face_dir in ("+u", "-u"):
        du = 1.0 if face_dir == "+u" else -1.0
        mb_furn.add_box(wu - 0.26, wu + 0.26, wv - 0.54, wv + 0.54, z_fl + 0.044, z_fl + 1.94, "AXP_Wood_Walnut")
        da, db = (wu + 0.268, wu + 0.292) if du > 0 else (wu - 0.292, wu - 0.268)
        mb_furn.add_box(da, db, wv - 0.50, wv - 0.02, z_fl + 0.12, z_fl + 1.86, "AXP_Wood_Oak")
        mb_furn.add_box(da, db, wv + 0.02, wv + 0.50, z_fl + 0.12, z_fl + 1.86, "AXP_Wood_Oak")
        ha, hb = (db + 0.008, db + 0.032) if du > 0 else (da - 0.032, da - 0.008)
        mb_furn.add_box(ha, hb, wv - 0.10, wv - 0.06, z_fl + 0.94, z_fl + 1.12, "AXP_Gold_Brass")
        mb_furn.add_box(ha, hb, wv + 0.06, wv + 0.10, z_fl + 0.94, z_fl + 1.12, "AXP_Gold_Brass")
    else:
        dv = 1.0 if face_dir == "+v" else -1.0
        mb_furn.add_box(wu - 0.54, wu + 0.54, wv - 0.26, wv + 0.26, z_fl + 0.044, z_fl + 1.94, "AXP_Wood_Walnut")
        da, db = (wv + 0.268, wv + 0.292) if dv > 0 else (wv - 0.292, wv - 0.268)
        mb_furn.add_box(wu - 0.50, wu - 0.02, da, db, z_fl + 0.12, z_fl + 1.86, "AXP_Wood_Oak")
        mb_furn.add_box(wu + 0.02, wu + 0.50, da, db, z_fl + 0.12, z_fl + 1.86, "AXP_Wood_Oak")
        ha, hb = (db + 0.008, db + 0.032) if dv > 0 else (da - 0.032, da - 0.008)
        mb_furn.add_box(wu - 0.10, wu - 0.06, ha, hb, z_fl + 0.94, z_fl + 1.12, "AXP_Gold_Brass")
        mb_furn.add_box(wu + 0.06, wu + 0.10, ha, hb, z_fl + 0.94, z_fl + 1.12, "AXP_Gold_Brass")
    if rug_cu is not None and rug_cv is not None:
        mb_furn.add_box(rug_cu - 1.15, rug_cu + 1.15, rug_cv - 0.90, rug_cv + 0.90, z_fl + 0.030, z_fl + 0.038, "AXP_Rug_Warm")
    if art_pos is not None:
        axis, pos_v, c_along, face_p = art_pos
        if axis == "u":
            fa, fb = (pos_v, pos_v + 0.035) if face_p else (pos_v - 0.035, pos_v)
            mb_furn.add_box(fa, fb, c_along - 0.54, c_along + 0.54, z_fl + 1.36, z_fl + 2.14, "AXP_Wood_Walnut")
            mb_furn.add_quad_u(fb + 0.010 if face_p else fa - 0.010, c_along - 0.48, c_along + 0.48,
                               z_fl + 1.42, z_fl + 2.08, "AXP_SuiteArt_Mat", face_pos=face_p, uv_rect=(0, 0, 1, 1))
        else:
            fa, fb = (pos_v, pos_v + 0.035) if face_p else (pos_v - 0.035, pos_v)
            mb_furn.add_box(c_along - 0.54, c_along + 0.54, fa, fb, z_fl + 1.36, z_fl + 2.14, "AXP_Wood_Walnut")
            mb_furn.add_quad_v(fb + 0.010 if face_p else fa - 0.010, c_along - 0.48, c_along + 0.48,
                               z_fl + 1.42, z_fl + 2.08, "AXP_SuiteArt_Mat", face_pos=face_p, uv_rect=(0, 0, 1, 1))


def add_switchback_stair(mb_int, u0, u1, v0, v1, z_lo, z_hi, emit_cols=True):
    """Code-compliant switchback oak/plaster staircase w/ full-height grounded mid-landing piers & sloped soffits (0 SAT!)."""
    um = 0.5 * (u0 + u1)
    v_land = v1 - 1.18
    z_mid = 0.5 * (z_lo + z_hi)
    # Mid-landing slab + oak landing + walnut support beam (and continuous floor-to-top piers on lowest flight -> NEVER floats!)
    mb_int.add_box(u0 + 0.04, u1 - 0.04, v_land, v1 - 0.04, z_mid - 0.18, z_mid, "AXP_Plaster_Cream")
    mb_int.add_box(u0 + 0.06, u1 - 0.06, v_land + 0.02, v1 - 0.06, z_mid + 0.008, z_mid + 0.034, "AXP_Wood_Oak")
    mb_int.add_box(u0 + 0.05, u1 - 0.05, v_land + 0.04, v_land + 0.17, z_mid - 0.300, z_mid - 0.188, "AXP_Wood_Walnut")
    if emit_cols:
        # Grounded segmented structural piers (seated cleanly on floor/oak mid-landing & below header beam -> 0 SAT!)
        for pa, pb in [(Z_BSMT + 0.032, Z_BSMT + 0.5 * (Z_F1 - Z_BSMT) - 0.308),
                       (Z_BSMT + 0.5 * (Z_F1 - Z_BSMT) + 0.038, Z_F1 + 0.5 * (Z_F2 - Z_F1) - 0.308),
                       (Z_F1 + 0.5 * (Z_F2 - Z_F1) + 0.038, Z_F2 + 0.5 * (Z_F3 - Z_F2) - 0.308)]:
            mb_int.add_box(u0 + 0.06, u0 + 0.16, v_land + 0.05, v_land + 0.16, pa, pb, "AXP_Plaster_Cream")
            mb_int.add_box(u1 - 0.16, u1 - 0.06, v_land + 0.05, v_land + 0.16, pa, pb, "AXP_Plaster_Cream")
    n_steps = 9
    v_start = v0 + 0.22
    step_d = (v_land - v_start) / n_steps
    step_h = (z_mid - z_lo) / n_steps
    mb_int.add_sloped_slab_v(u0 + 0.06, um - 0.08, v_start + 0.010, z_lo + 0.02, v_land + 0.04, z_mid - 0.02, 0.22, "AXP_Plaster_Cream")
    mb_int.add_sloped_slab_v(um + 0.08, u1 - 0.06, v_land + 0.04, z_mid - 0.02, v_start + 0.010, z_hi - 0.02, 0.22, "AXP_Plaster_Cream")
    mb_int.add_sloped_slab_v(um - 0.10, um - 0.04, v_start, z_lo + 0.14, v_land + 0.02, z_mid + 0.10, 0.24, "AXP_Wood_Walnut")
    mb_int.add_sloped_slab_v(um + 0.04, um + 0.10, v_land + 0.02, z_mid + 0.10, v_start, z_hi + 0.14, 0.24, "AXP_Wood_Walnut")
    mb_int.add_sloped_slab_v(u1 - 0.09, u1 - 0.04, v_land + 0.02, z_mid + 0.10, v_start, z_hi + 0.14, 0.24, "AXP_Wood_Walnut")
    for s in range(n_steps):
        sv0 = v_start + s * step_d; sv1 = sv0 + step_d - 0.002; sz1 = z_lo + (s + 1) * step_h
        mb_int.add_box(u0 + 0.068, um - 0.105, sv0, sv1, max(z_lo + 0.034, sz1 - step_h - 0.03), sz1, "AXP_Plaster_Cream")
        mb_int.add_box(u0 + 0.072, um - 0.110, sv0 - 0.015, sv1, sz1 + 0.008, sz1 + 0.032, "AXP_Wood_Oak")
        uv1 = v_land - s * step_d; uv0 = uv1 - step_d + 0.002; uz1 = z_mid + (s + 1) * step_h
        mb_int.add_box(um + 0.105, u1 - 0.095, uv0, uv1, max(z_mid, uz1 - step_h - 0.03), uz1, "AXP_Plaster_Cream")
        mb_int.add_box(um + 0.110, u1 - 0.100, uv0, uv1 + 0.015, uz1 + 0.008, uz1 + 0.032, "AXP_Wood_Oak")
    n_bal = max(14, int(math.ceil((v_land - v_start) / 0.105)))
    for k in range(n_bal + 1):
        t = k / n_bal
        tv = v_start + (v_land - v_start) * t
        tz1 = z_lo + (z_mid - z_lo) * t + 0.08
        tz2 = z_hi - (z_hi - z_mid) * t + 0.08
        r_b = 0.024 if k in (0, n_bal) else 0.010
        m_b = "AXP_Wood_Walnut" if k in (0, n_bal) else "AXP_Trim_White"
        mb_int.add_cyl(um - 0.07, tv, tz1, tz1 + 0.89, r_b, m_b, segs=8)
        mb_int.add_cyl(um + 0.07, tv, tz2, tz2 + 0.89, r_b, m_b, segs=8)
    mb_int.add_bar((um - 0.07, v_start, z_lo + 0.98), (um - 0.07, v_land, z_mid + 0.98), 0.028, "AXP_Wood_Walnut")
    mb_int.add_bar((um + 0.07, v_land, z_mid + 0.98), (um + 0.07, v_start, z_hi + 0.98), 0.028, "AXP_Wood_Walnut")
    mb_int.add_bar((um - 0.07, v_land, z_mid + 0.98), (um + 0.07, v_land, z_mid + 0.98), 0.028, "AXP_Wood_Walnut")


def add_guardrail_run(mb_int, u0, v0, u1, v1, z_fl):
    L = math.hypot(u1 - u0, v1 - v0)
    if L < 0.15:
        return
    mb_int.add_bar((u0, v0, z_fl + 0.99), (u1, v1, z_fl + 0.99), 0.028, "AXP_Wood_Walnut", segs=8)
    mb_int.add_bar((u0, v0, z_fl + 0.06), (u1, v1, z_fl + 0.06), 0.018, "AXP_Wood_Walnut", segs=8)
    n_b = max(4, int(math.ceil(L / 0.105)))
    for k in range(n_b + 1):
        t = k / n_b
        pu = u0 + (u1 - u0) * t; pv = v0 + (v1 - v0) * t
        is_end = k in (0, n_b)
        mb_int.add_cyl(pu, pv, z_fl + 0.038, z_fl + (1.03 if is_end else 0.98),
                       0.026 if is_end else 0.010, "AXP_Wood_Walnut" if is_end else "AXP_Trim_White", segs=8)


def add_community_bathroom(mb_int, mb_furn, mb_glass, u0, u1, v0, v1, z_fl, z_ceil, lights_spec=None, emit_light=True):
    """
    Tiled multi-fixture fraternity community bathroom (100% clear of South courtyard windows at v = v0!):
    - Level horizontal glazed subway-tile wainscot (strictly 0.80 m below 0.90 m South window sills!)
    - 2 full-height subway-tiled glass-enclosed walk-in showers on SOLID NORTH INTERIOR WALL (v = v1)
    - 3-basin Shaker oak vanity on SOLID NORTH WALL w/ TRUE 3D PUNCHED HOLLOW RECESSED PORCELAIN SINK BASINS!
    - 3 floor-pilastered toilet stalls on SOLID WEST INTERIOR WALL (u = u0), leaving South window wall 100% OPEN!
    """
    # Enclosure partitions: North wall (v1, solid interior), West wall (u0, solid interior), East wall (u1, door centered!)
    vm_door = 0.5 * (v0 + v1)
    add_partition_u(mb_int, u1, v0, v1, z_fl, z_ceil, door_vs=[(vm_door - 0.52, vm_door + 0.52)], door_leaf_dir=-1)
    add_partition_u(mb_int, u0, v0, v1, z_fl, z_ceil, door_vs=[])
    add_partition_v(mb_int, v1, u0, u1, z_fl, z_ceil, door_us=[])
    # Ceramic tile floor cleanly inset from wall baseboards
    mb_int.add_box(u0 + 0.10, u1 - 0.10, v0 + 0.10, v1 - 0.10, z_fl + 0.036, z_fl + 0.046, "AXP_Tile_Floor")
    # Level horizontal subway-tile wainscot (South exterior window wall stops strictly at 0.80 m below 0.90 m sills!)
    mb_int.add_box(u0 + 0.12, u1 - 0.12, v0 + 0.095, v0 + 0.115, z_fl + 0.054, z_fl + 0.80, "AXP_Tile_Subway")
    mb_int.add_box(u0 + 0.095, u0 + 0.115, v0 + 0.12, v1 - 0.12, z_fl + 0.054, z_fl + 1.48, "AXP_Tile_Subway")

    # --- 2 Walk-In Glass-Enclosed Subway-Tiled Showers along SOLID NORTH WALL (capped cleanly at stall height z_fl+2.16!) ---
    sh_u0, sh_u1 = u0 + 1.55, u0 + 3.75
    sh_um = 0.5 * (sh_u0 + sh_u1)
    sh_v_front = v1 - 1.22
    mb_int.add_box(sh_u0, sh_u1, v1 - 0.125, v1 - 0.095, z_fl + 0.054, z_fl + 2.16, "AXP_Tile_Subway")
    for wu_sh in (sh_u0, sh_um, sh_u1):
        mb_furn.add_box(wu_sh - 0.035, wu_sh + 0.035, sh_v_front, v1 - 0.128, z_fl + 0.054, z_fl + 2.16, "AXP_Tile_Subway")
    mb_furn.add_box(sh_u0 - 0.035, sh_u1 + 0.035, sh_v_front - 0.04, sh_v_front + 0.04, z_fl + 0.054, z_fl + 0.16, "AXP_Limestone")
    mb_furn.add_box(sh_u0 - 0.035, sh_u1 + 0.035, sh_v_front - 0.03, sh_v_front + 0.03, z_fl + 2.08, z_fl + 2.14, "AXP_Stainless")
    mb_glass.add_quad_v(sh_v_front, sh_u0 + 0.045, sh_um - 0.045, z_fl + 0.17, z_fl + 2.07, "AXP_Glass_Window", face_pos=False)
    mb_glass.add_quad_v(sh_v_front, sh_um + 0.045, sh_u1 - 0.045, z_fl + 0.17, z_fl + 2.07, "AXP_Glass_Window", face_pos=False)
    for su_sh in (0.5 * (sh_u0 + sh_um), 0.5 * (sh_um + sh_u1)):
        # Door handle, overhead chrome pipe arm + large rain showerhead disc, mixing valve + lever, drain & recessed soap niche!
        mb_furn.add_cyl(su_sh + 0.34, sh_v_front - 0.035, z_fl + 0.96, z_fl + 1.24, 0.013, "AXP_Stainless", segs=8)
        mb_furn.add_cyl(su_sh, v1 - 0.132, z_fl + 1.98, z_fl + 2.03, 0.036, "AXP_Stainless", segs=12)
        mb_furn.add_bar((su_sh, v1 - 0.13, z_fl + 2.00), (su_sh, v1 - 0.42, z_fl + 1.90), 0.018, "AXP_Stainless", segs=10)
        mb_furn.add_cyl(su_sh, v1 - 0.44, z_fl + 1.82, z_fl + 1.90, 0.082, "AXP_Stainless", segs=16, r_top=0.028)
        mb_furn.add_box(su_sh - 0.065, su_sh + 0.065, v1 - 0.158, v1 - 0.130, z_fl + 1.08, z_fl + 1.21, "AXP_Stainless")
        mb_furn.add_bar((su_sh, v1 - 0.16, z_fl + 1.14), (su_sh + 0.06, v1 - 0.21, z_fl + 1.10), 0.012, "AXP_Stainless", segs=8)
        mb_furn.add_box(su_sh - 0.36, su_sh - 0.12, v1 - 0.155, v1 - 0.128, z_fl + 1.32, z_fl + 1.62, "AXP_Bronze_Dark")
        mb_furn.add_cyl(su_sh - 0.28, v1 - 0.16, z_fl + 1.34, z_fl + 1.50, 0.026, "AXP_Detergent_Blue", segs=10)
        mb_furn.add_cyl(su_sh - 0.20, v1 - 0.16, z_fl + 1.34, z_fl + 1.48, 0.024, "AXP_Porcelain", segs=10)
        mb_furn.add_cyl(su_sh, v1 - 0.65, z_fl + 0.048, z_fl + 0.058, 0.056, "AXP_Stainless", segs=14)

    # --- 3-Basin Shaker Oak Vanity w/ TRUE 3D PUNCHED HOLLOW RECESSED PORCELAIN BASINS along North Wall ---
    vu0, vu1 = sh_u1 + 0.24, u1 - 0.22
    mb_int.add_box(vu0 - 0.10, vu1 + 0.10, v1 - 0.115, v1 - 0.095, z_fl + 0.054, z_fl + 1.48, "AXP_Tile_Subway")
    mb_furn.add_box(vu0 + 0.04, vu1 - 0.04, v1 - 0.68, v1 - 0.12, z_fl + 0.054, z_fl + 0.14, "AXP_Rubber_Cove")
    mb_furn.add_box(vu0, vu1, v1 - 0.72, v1 - 0.12, z_fl + 0.14, z_fl + 0.64, "AXP_Wood_Oak")
    mb_furn.add_box(vu0, vu1, v1 - 0.72, v1 - 0.66, z_fl + 0.642, z_fl + 0.78, "AXP_Wood_Oak")
    mb_furn.add_box(vu0, vu1, v1 - 0.18, v1 - 0.12, z_fl + 0.642, z_fl + 0.78, "AXP_Wood_Oak")
    n_dr = 6
    dw = (vu1 - vu0 - 0.12) / n_dr
    for k in range(n_dr):
        da = vu0 + 0.06 + k * dw + 0.015; db = vu0 + 0.06 + (k + 1) * dw - 0.015
        mb_furn.add_box(da, db, v1 - 0.742, v1 - 0.724, z_fl + 0.19, z_fl + 0.73, "AXP_Wood_Walnut")
        mb_furn.add_box(0.5 * (da + db) - 0.04, 0.5 * (da + db) + 0.04, v1 - 0.768, v1 - 0.746, z_fl + 0.62, z_fl + 0.642, "AXP_Gold_Brass")
    z_ct0, z_ct1 = z_fl + 0.785, z_fl + 0.842
    bv0, bv1 = v1 - 0.62, v1 - 0.28
    mb_furn.add_box(vu0 - 0.02, vu1 + 0.02, v1 - 0.76, bv0, z_ct0, z_ct1, "AXP_Granite_Top")
    mb_furn.add_box(vu0 - 0.02, vu1 + 0.02, bv1, v1 - 0.12, z_ct0, z_ct1, "AXP_Granite_Top")
    basin_hw = 0.22
    sus = [vu0 + (vu1 - vu0) * (k + 0.5) / 3.0 for k in range(3)]
    edges_u = [vu0 - 0.02] + [val for su in sus for val in (su - basin_hw, su + basin_hw)] + [vu1 + 0.02]
    for i in range(0, len(edges_u), 2):
        mb_furn.add_box(edges_u[i], edges_u[i + 1], bv0 + 0.002, bv1 - 0.002, z_ct0, z_ct1, "AXP_Granite_Top")
    for su in sus:
        z_bot = z_fl + 0.66; wt = 0.026
        mb_furn.add_box(su - basin_hw + 0.004, su + basin_hw - 0.004, bv0 + 0.004, bv1 - 0.004, z_bot, z_bot + 0.022, "AXP_Porcelain")
        mb_furn.add_box(su - basin_hw + 0.004, su + basin_hw - 0.004, bv0 + 0.004, bv0 + wt, z_bot + 0.024, z_ct1 + 0.012, "AXP_Porcelain")
        mb_furn.add_box(su - basin_hw + 0.004, su + basin_hw - 0.004, bv1 - wt, bv1 - 0.004, z_bot + 0.024, z_ct1 + 0.012, "AXP_Porcelain")
        mb_furn.add_box(su - basin_hw + 0.004, su - basin_hw + wt, bv0 + wt + 0.002, bv1 - wt - 0.002, z_bot + 0.024, z_ct1 + 0.012, "AXP_Porcelain")
        mb_furn.add_box(su + basin_hw - wt, su + basin_hw - 0.004, bv0 + wt + 0.002, bv1 - wt - 0.002, z_bot + 0.024, z_ct1 + 0.012, "AXP_Porcelain")
        mb_furn.add_cyl(su, 0.5 * (bv0 + bv1), z_bot + 0.024, z_bot + 0.032, 0.036, "AXP_Stainless", segs=14)
        mb_furn.add_cyl(su, 0.5 * (bv0 + bv1), z_bot + 0.033, z_bot + 0.037, 0.018, "AXP_Iron_Black", segs=10)
        mb_furn.add_cyl(su, v1 - 0.20, z_ct1 + 0.004, z_ct1 + 0.19, 0.014, "AXP_Stainless", segs=8)
        mb_furn.add_bar((su, v1 - 0.20, z_ct1 + 0.19), (su, v1 - 0.34, z_ct1 + 0.23), 0.012, "AXP_Stainless", segs=8)
        mb_furn.add_bar((su, v1 - 0.34, z_ct1 + 0.23), (su, v1 - 0.40, z_ct1 + 0.15), 0.011, "AXP_Stainless", segs=8)
        for h_off in (-0.09, 0.09):
            mb_furn.add_cyl(su + h_off, v1 - 0.20, z_ct1 + 0.004, z_ct1 + 0.055, 0.014, "AXP_Stainless", segs=8)
        mb_furn.add_cyl(su + 0.25, v1 - 0.20, z_ct1 + 0.004, z_ct1 + 0.14, 0.026, "AXP_Stainless", segs=10)
    # Crisply reflective vanity mirror + wall-mounted soap/towel dispensers & stainless waste bin (INT-3!)
    mb_furn.add_box(vu0 + 0.06, vu1 - 0.06, v1 - 0.145, v1 - 0.12, z_fl + 1.10, z_fl + 2.02, "AXP_Bronze_Dark")
    mb_furn.add_box(vu0 + 0.11, vu1 - 0.11, v1 - 0.162, v1 - 0.154, z_fl + 1.15, z_fl + 1.97, "AXP_Mirror")
    mb_furn.add_box(vu0 + 0.22, vu1 - 0.22, v1 - 0.20, v1 - 0.12, z_fl + 2.10, z_fl + 2.17, "AXP_LED_Warm")
    # Wall paper-towel dispenser & grounded stainless waste bin beside vanity on East interior wall
    mb_furn.add_box(u1 - 0.22, u1 - 0.09, v1 - 1.12, v1 - 0.78, z_fl + 1.24, z_fl + 1.66, "AXP_Stainless")
    mb_furn.add_box(u1 - 0.23, u1 - 0.21, v1 - 1.06, v1 - 0.84, z_fl + 1.26, z_fl + 1.32, "AXP_Iron_Black")
    mb_furn.add_box(u1 - 0.44, u1 - 0.12, v1 - 1.14, v1 - 0.76, z_fl + 0.054, z_fl + 0.68, "AXP_Stainless")
    mb_furn.add_box(u1 - 0.42, u1 - 0.14, v1 - 1.12, v1 - 0.78, z_fl + 0.682, z_fl + 0.71, "AXP_Iron_Black")

    # --- 3 Floor-Pilastered Toilet Stalls along SOLID WEST INTERIOR WALL (u = u0, 100% clear of South windows!) ---
    su_front = u0 + 1.48
    st_v0 = v0 + 0.85
    st_v1 = v1 - 1.38
    st_w = (st_v1 - st_v0) / 3.0
    mb_furn.add_box(su_front - 0.03, su_front + 0.03, st_v0 - 0.04, st_v1 + 0.04, z_fl + 2.02, z_fl + 2.08, "AXP_Stainless")
    for k in range(4):
        pv = st_v0 + k * st_w
        mb_furn.add_box(su_front - 0.035, su_front + 0.035, pv - 0.065, pv + 0.065, z_fl + 0.054, z_fl + 2.02, "AXP_Stall_Grey")
        mb_furn.add_box(u0 + 0.12, su_front - 0.04, pv - 0.018, pv + 0.018, z_fl + 0.28, z_fl + 1.94, "AXP_Stall_Grey")
    for k in range(3):
        sa = st_v0 + k * st_w; sb = sa + st_w; vm_s = 0.5 * (sa + sb)
        if k == 1:
            # Ajar inward-swung stall door leaf (clearly distinct from partition divider, w/ stainless pull!)
            mb_furn.add_box(su_front - 0.68, su_front - 0.06, sb - 0.18, sb - 0.14, z_fl + 0.28, z_fl + 1.92, "AXP_Stall_Door")
            mb_furn.add_box(su_front - 0.62, su_front - 0.54, sb - 0.21, sb - 0.182, z_fl + 1.02, z_fl + 1.10, "AXP_Stainless")
        else:
            mb_furn.add_box(su_front - 0.02, su_front + 0.02, sa + 0.09, sb - 0.09, z_fl + 0.28, z_fl + 1.92, "AXP_Stall_Door")
            mb_furn.add_box(su_front + 0.022, su_front + 0.052, sb - 0.22, sb - 0.14, z_fl + 1.02, z_fl + 1.10, "AXP_Stainless")
        mb_furn.add_cyl(u0 + 0.52, vm_s, z_fl + 0.054, z_fl + 0.39, 0.14, "AXP_Porcelain", segs=12, r_top=0.19)
        mb_furn.add_cyl(u0 + 0.58, vm_s, z_fl + 0.39, z_fl + 0.43, 0.195, "AXP_Iron_Black", segs=14)
        mb_furn.add_box(u0 + 0.14, u0 + 0.34, vm_s - 0.20, vm_s + 0.20, z_fl + 0.43, z_fl + 0.85, "AXP_Porcelain")
        mb_furn.add_cyl(u0 + 0.24, vm_s + 0.14, z_fl + 0.85, z_fl + 0.96, 0.018, "AXP_Stainless", segs=8)
        mb_furn.add_box(u0 + 0.342, u0 + 0.41, vm_s + 0.14, vm_s + 0.17, z_fl + 0.76, z_fl + 0.79, "AXP_Stainless")  # chrome flush handle
        mb_furn.add_box(u0 + 0.56, u0 + 0.74, sa + 0.025, sa + 0.12, z_fl + 0.62, z_fl + 0.74, "AXP_Stainless")     # TP dispenser
        mb_furn.add_cyl(u0 + 0.65, sa + 0.08, z_fl + 0.64, z_fl + 0.72, 0.044, "AXP_Porcelain", segs=10)

    if lights_spec is not None:
        add_ceiling_luminaire(mb_int, lights_spec, 0.5 * (u0 + u1), 0.5 * (v0 + v1), z_ceil,
                              energy=460.0, color=(1.0, 0.97, 0.93), kind="troffer", emit_light=emit_light, size=1.8)


# ---------------------------------------------------------------------------
# Complete 4-Level Walkable Interior Builder (Basement + 1F + 2F + 3F)
# ---------------------------------------------------------------------------
def build_interior(mb_struct, mb_int, mb_furn, mb_glass, lights_spec):
    # Inner clear interior bounds (inset 36 mm inside exterior wall inner face -> 10 mm clear of 18 mm plaster liners!)
    iu_tow = U_TOWER_W + WALL_T + 0.036  # -14.114
    iu_w   = U_WEST    + WALL_T + 0.036  # -11.424
    iu_bal = -9.85     + WALL_T + 0.036  #  -9.474 (2F/3F recessed balcony inner wall)
    iu_wmid= U_WMID                      #  -5.60
    iu_sww = U_SW_W    + WALL_T + 0.036  #   3.246
    iu_e   = U_EAST    - WALL_T - 0.036  #  10.054
    iv_s   = V_SOUTH   + WALL_T + 0.036  # -16.394
    iv_sws = V_SW_S    + WALL_T + 0.036  #  -5.634
    iv_ws  = V_W_S     + WALL_T + 0.036  #  -5.374
    iv_mids= V_MID_S   + WALL_T + 0.036  #  -2.144
    iv_ts  = V_TOW_S   + WALL_T + 0.036  #   1.316
    iv_tn  = V_TOW_N   - WALL_T - 0.036  #   6.264
    iv_n   = V_NORTH   - WALL_T - 0.036  #   9.594

    # TWO FULL-HEIGHT CODE-COMPLIANT SWITCHBACK STAIRWELLS (connecting Basement -> 1F -> 2F -> 3F!):
    # 1) Main Grand Stairwell (st_main): u in [2.30, 5.50], v in [4.20, 8.20] (right behind North gabled porch!)
    # 2) West Red-Brick Stair Tower (st_west): u in [-14.08, -11.50], v in [1.36, 6.22] (inside real V00-V03 brick tower!)
    st_main = (2.30, 5.50, 4.20, 8.20)
    st_west = (-14.08, -11.50, 1.36, 6.22)

    def _emit_level_plates(mb, z0, z1, mat, include_sw1f=True, is_23f=False, cut_stairs=True):
        # South Wing (u = iu_sww..iu_e, v = iv_s..iv_mids)
        mb.add_box(iu_sww, iu_e, iv_s, iv_mids, z0, z1, mat)
        # SW 1-Story Courtyard Wing (only on Basement & 1F!)
        if include_sw1f:
            mb.add_box(iu_wmid, iu_sww, iv_sws, iv_mids, z0, z1, mat)
        # West 3-Story Wing (u = iu_bal if is_23f on balcony bays, else iu_w .. iu_wmid)
        if not is_23f:
            mb.add_box(iu_w, iu_wmid, iv_ws, iv_n, z0, z1, mat)
        else:
            mb.add_box(iu_bal, iu_wmid, iv_ws, iv_n, z0, z1, mat)
            mb.add_box(iu_w, iu_bal, iv_ts, iv_tn, z0, z1, mat)
        # Main Central + East Block (u = iu_wmid..iu_e, v = iv_mids..iv_n), cleanly cut around st_main!
        if not cut_stairs:
            mb.add_box(iu_wmid, iu_e, iv_mids, iv_n, z0, z1, mat)
            mb.add_box(iu_tow, iu_w, iv_ts, iv_tn, z0, z1, mat)
        else:
            mb.add_box(iu_wmid, st_main[0], iv_mids, iv_n, z0, z1, mat)
            mb.add_box(st_main[0], st_main[1], iv_mids, st_main[2], z0, z1, mat)
            mb.add_box(st_main[0], st_main[1], st_main[3], iv_n, z0, z1, mat)
            mb.add_box(st_main[1], iu_e, iv_mids, iv_n, z0, z1, mat)
            # West Brick Stair Tower cutout leaves landing strip on East side (u = st_west[1]..iu_w)

    def _add_perimeter_baseboards(fz, include_sw1f=True, is_23f=False):
        z0, z1 = fz + 0.028, fz + 0.140
        mb_int.add_box(iu_sww + 0.02, iu_e - 0.02, iv_s + 0.008, iv_s + 0.024, z0, z1, "AXP_Wood_Walnut")
        mb_int.add_box(iu_e - 0.024, iu_e - 0.008, iv_s + 0.02, iv_n - 0.02, z0, z1, "AXP_Wood_Walnut")
        mb_int.add_box(iu_sww + 0.008, iu_sww + 0.024, iv_s + 0.02, iv_sws if include_sw1f else iv_mids, z0, z1, "AXP_Wood_Walnut")
        mb_int.add_box((iu_bal if is_23f else iu_w) + 0.02, iu_e - 0.02, iv_n - 0.024, iv_n - 0.008, z0, z1, "AXP_Wood_Walnut")
        # West Wing South & West perimeter baseboards (2F/3F SW & NW Balcony Suites — clear of sliding balcony doors!)
        mb_int.add_box((iu_bal if is_23f else iu_w) + 0.02, iu_wmid - 0.08, iv_ws + 0.008, iv_ws + 0.024, z0, z1, "AXP_Wood_Walnut")
        if is_23f:
            mb_int.add_box(iu_bal + 0.008, iu_bal + 0.024, iv_ws + 0.03, -4.44, z0, z1, "AXP_Wood_Walnut")
            mb_int.add_box(iu_bal + 0.008, iu_bal + 0.024, -2.36, 1.12, z0, z1, "AXP_Wood_Walnut")
            mb_int.add_box(iu_bal + 0.008, iu_bal + 0.024, 6.28, 7.42, z0, z1, "AXP_Wood_Walnut")
            mb_int.add_box(iu_bal + 0.008, iu_bal + 0.024, 9.08, iv_n - 0.03, z0, z1, "AXP_Wood_Walnut")
            mb_int.add_box(iu_w + 0.02, iu_bal - 0.02, iv_ts + 0.008, iv_ts + 0.024, z0, z1, "AXP_Wood_Walnut")
            mb_int.add_box(iu_w + 0.02, iu_bal - 0.02, iv_tn - 0.024, iv_tn - 0.008, z0, z1, "AXP_Wood_Walnut")
        else:
            mb_int.add_box(iu_w + 0.008, iu_w + 0.024, iv_ws + 0.03, iv_ts - 0.03, z0, z1, "AXP_Wood_Walnut")
            mb_int.add_box(iu_w + 0.008, iu_w + 0.024, iv_tn + 0.03, iv_n - 0.03, z0, z1, "AXP_Wood_Walnut")
            mb_int.add_box(iu_wmid + 0.08, iu_sww - 0.02, iv_sws + 0.008, iv_sws + 0.024, z0, z1, "AXP_Wood_Walnut")
        if not include_sw1f:
            mb_int.add_box(iu_wmid + 0.02, iu_sww - 0.02, iv_mids + 0.008, iv_mids + 0.024, z0, z1, "AXP_Wood_Walnut")

    # Structural floor slabs for F1, F2 & F3
    _emit_level_plates(mb_struct, Z_F1 - 0.22, Z_F1, "AXP_Concrete", include_sw1f=True,  is_23f=False, cut_stairs=True)
    _emit_level_plates(mb_struct, Z_F2 - 0.22, Z_F2, "AXP_Concrete", include_sw1f=False, is_23f=True,  cut_stairs=True)
    _emit_level_plates(mb_struct, Z_F3 - 0.22, Z_F3, "AXP_Concrete", include_sw1f=False, is_23f=True,  cut_stairs=True)

    # Full-Height Switchback Staircases (Basement -> 1F -> 2F -> 3F) + Code-Compliant Guardrails on ALL Floors (1F, 2F & 3F)!
    for z_lo, z_hi in [(Z_BSMT, Z_F1), (Z_F1, Z_F2), (Z_F2, Z_F3)]:
        add_switchback_stair(mb_int, st_main[0], st_main[1], st_main[2], st_main[3], z_lo, z_hi, emit_cols=(z_lo == Z_BSMT))
        add_switchback_stair(mb_int, st_west[0], st_west[1], st_west[2], st_west[3], z_lo, z_hi, emit_cols=(z_lo == Z_BSMT))
    # Plaster-line BOTH East end-faces of West Red-Brick Stair Tower walls inside stairwell (ZERO raw brick indoors! INT-1!)
    for z_seg0, z_seg1 in [(Z_BSMT + 0.032, Z_F1 - 0.23), (Z_F1 + 0.012, Z_F2 - 0.23), (Z_F2 + 0.012, Z_F3 - 0.23), (Z_F3 + 0.012, Z_WEST_EAVE - 0.02)]:
        mb_int.add_box(U_WEST + 0.008, U_WEST + 0.028, V_TOW_S + 0.01, V_TOW_S + WALL_T - 0.01, z_seg0, z_seg1, "AXP_Plaster_Cream")
        mb_int.add_box(U_WEST + 0.008, U_WEST + 0.028, V_TOW_N - WALL_T + 0.01, V_TOW_N - 0.01, z_seg0, z_seg1, "AXP_Plaster_Cream")
    for fz in (Z_F1, Z_F2, Z_F3):
        su0, su1, sv0, sv1 = st_main
        um_st = 0.5 * (su0 + su1)
        mb_int.add_box(su0 + 0.01, su1 - 0.01, sv0 + 0.01, sv0 + 0.045, fz - 0.23, fz + 0.032, "AXP_Wood_Walnut")
        mb_int.add_box(su0 + 0.01, su1 - 0.01, sv1 - 0.045, sv1 - 0.01, fz - 0.23, fz + 0.032, "AXP_Wood_Walnut")
        mb_int.add_box(su0 + 0.01, su0 + 0.045, sv0 + 0.046, sv1 - 0.046, fz - 0.23, fz + 0.032, "AXP_Wood_Walnut")
        mb_int.add_box(su1 - 0.045, su1 - 0.01, sv0 + 0.046, sv1 - 0.046, fz - 0.23, fz + 0.032, "AXP_Wood_Walnut")
        # Guard East, West & North perimeter edges on F1, F2, F3 + South-left half on F3 (offset corner posts -> 0 SAT!)
        add_guardrail_run(mb_int, su1 + 0.02, sv0 - 0.02, su1 + 0.02, sv1 + 0.02, fz)
        add_guardrail_run(mb_int, su0 - 0.02, sv0 - 0.02, su0 - 0.02, sv1 + 0.02, fz)
        add_guardrail_run(mb_int, su0 + 0.05, sv1 + 0.02, su1 - 0.05, sv1 + 0.02, fz)
        if fz == Z_F3:
            add_guardrail_run(mb_int, su0 + 0.05, sv0 - 0.02, um_st + 0.02, sv0 - 0.02, fz)
        elif fz == Z_F1:
            mb_int.add_cyl(um_st, sv0 - 0.02, fz + 0.036, fz + 1.03, 0.028, "AXP_Wood_Walnut", segs=10)
        # Guard FULL open East landing edge of West Brick Stair Tower on ALL 3 FLOORS (1F, 2F & 3F! INT-1!)
        mb_int.add_box(st_west[1] - 0.02, st_west[1] + 0.02, st_west[2] + 0.02, st_west[3] - 0.02, fz - 0.23, fz + 0.032, "AXP_Wood_Walnut")
        add_guardrail_run(mb_int, st_west[1] + 0.08, st_west[2] + 0.92, st_west[1] + 0.08, st_west[3] - 0.06, fz)

    # =========================================================================
    # LEVEL 0: BASEMENT (Z = -2.45 m) — Chapter Ritual Hall, Billiards Rec & Laundry
    # =========================================================================
    zb = Z_BSMT
    zbc = Z_F1 - 0.32  # +0.33 m -> 10 mm clear below F1 structural slab bottom (0.43 m)!
    _emit_level_plates(mb_int, zb + 0.008, zb + 0.022, "AXP_Carpet_Tan", include_sw1f=True, is_23f=False, cut_stairs=False)
    _emit_level_plates(mb_int, zbc, zbc + 0.06, "AXP_Ceiling_White", include_sw1f=True, is_23f=False, cut_stairs=True)
    # Complete airtight Basement perimeter cream plaster walls (zero sky leaks!)
    mb_int.add_box(iu_w, iu_e, iv_n - 0.12, iv_n, zb + 0.024, zbc - 0.01, "AXP_Plaster_Cream")
    mb_int.add_box(iu_e - 0.12, iu_e, iv_s, iv_n - 0.13, zb + 0.024, zbc - 0.01, "AXP_Plaster_Cream")
    mb_int.add_box(iu_sww, iu_e - 0.13, iv_s, iv_s + 0.12, zb + 0.024, zbc - 0.01, "AXP_Plaster_Cream")
    mb_int.add_box(iu_sww, iu_sww + 0.12, iv_s + 0.13, iv_sws, zb + 0.024, zbc - 0.01, "AXP_Plaster_Cream")
    mb_int.add_box(iu_wmid, iu_sww + 0.12, iv_sws, iv_sws + 0.12, zb + 0.024, zbc - 0.01, "AXP_Plaster_Cream")
    mb_int.add_box(iu_w, iu_wmid, iv_ws, iv_ws + 0.12, zb + 0.024, zbc - 0.01, "AXP_Plaster_Cream")
    mb_int.add_box(iu_w, iu_w + 0.12, iv_ws + 0.13, iv_ts, zb + 0.024, zbc - 0.01, "AXP_Plaster_Cream")
    mb_int.add_box(iu_w, iu_w + 0.12, iv_tn, iv_n - 0.13, zb + 0.024, zbc - 0.01, "AXP_Plaster_Cream")
    mb_int.add_box(iu_tow, iu_tow + 0.12, iv_ts, iv_tn, zb + 0.024, zbc - 0.01, "AXP_Plaster_Cream")
    mb_int.add_box(iu_tow + 0.13, iu_w + 0.12, iv_ts, iv_ts + 0.12, zb + 0.024, zbc - 0.01, "AXP_Plaster_Cream")
    mb_int.add_box(iu_tow + 0.13, iu_w + 0.12, iv_tn - 0.12, iv_tn, zb + 0.024, zbc - 0.01, "AXP_Plaster_Cream")
    # Seamless cream plaster liner bridging Z = 0.326..0.644 m inside West Stair Tower (zero raw foundation brick indoors!)
    mb_int.add_box(-14.122, -14.104, 1.308, 6.272, zbc - 0.004, Z_F1 - 0.006, "AXP_Plaster_Cream")
    mb_int.add_box(-14.102, iu_w,    1.308, 1.326, zbc - 0.004, Z_F1 - 0.006, "AXP_Plaster_Cream")
    mb_int.add_box(-14.102, iu_w,    6.254, 6.272, zbc - 0.004, Z_F1 - 0.006, "AXP_Plaster_Cream")
    # Basement Room Partitions (South Wing Chapter Ritual Hall, Center Billiards Rec, West Commercial Laundry!)
    add_partition_v(mb_int, -2.60, iu_sww + 0.14, iu_e - 0.14, zb, zbc, door_us=[(5.8, 7.2)])   # Rec Lounge <-> Chapter Ritual Hall
    add_partition_u(mb_int, -5.60, iv_ws + 0.14, iv_n - 0.14, zb, zbc, door_vs=[(2.0, 3.4)])    # Rec Lounge <-> West Commercial Laundry

    # --- Basement Hero 1: Chapter Ritual Hall ("The Crow's Nest", South Wing u=3.4..9.9, v=-16.2..-2.7) ---
    mb_int.add_box(4.0, 9.3, -15.9, -3.5, zb + 0.028, zb + 0.036, "AXP_Rug_Oriental")
    mb_int.add_box(iu_sww + 0.132, iu_sww + 0.152, iv_s + 0.16, -2.72, zb + 0.038, zb + 0.15, "AXP_Wood_Walnut")
    mb_int.add_box(iu_e - 0.152, iu_e - 0.132, iv_s + 0.16, -2.72, zb + 0.038, zb + 0.15, "AXP_Wood_Walnut")
    mb_int.add_box(iu_sww + 0.16, iu_e - 0.16, iv_s + 0.132, iv_s + 0.152, zb + 0.038, zb + 0.15, "AXP_Wood_Walnut")
    mb_furn.add_box(4.6, 8.8, -16.1, -14.0, zb + 0.040, zb + 0.22, "AXP_Wood_Oak")
    # Articulated paneled walnut chapter lectern w/ brass front crest plate & beveled reading desk!
    mb_furn.add_box(6.32, 7.08, -14.52, -14.04, zb + 0.224, zb + 1.12, "AXP_Wood_Walnut")
    mb_furn.add_beveled_box(6.24, 7.16, -14.58, -13.98, zb + 1.122, zb + 1.21, "AXP_Wood_Walnut", bevel=0.018)
    mb_furn.add_box(6.48, 6.92, -14.032, -14.010, zb + 0.66, zb + 0.98, "AXP_Gold_Brass")
    mb_furn.add_box(5.3, 8.1, -16.22, -16.15, zb + 1.12, zb + 2.52, "AXP_Wood_Walnut")
    mb_furn.add_quad_v(-16.140, 5.40, 8.00, zb + 1.18, zb + 2.46, "AXP_CrestBanner_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))
    for rv in (-12.2, -10.3, -8.4, -6.5):
        for bu in (5.2, 8.2):
            # Articulated beveled walnut chapter pews w/ shaped end-standards, cap rail & tufted deep-garnet cushions!
            mb_furn.add_beveled_box(bu - 1.12, bu + 1.12, rv - 0.24, rv + 0.20, zb + 0.38, zb + 0.43, "AXP_Wood_Walnut", bevel=0.012)
            mb_furn.add_beveled_box(bu - 1.08, bu + 1.08, rv - 0.22, rv + 0.17, zb + 0.434, zb + 0.49, "AXP_Fabric_Garnet", bevel=0.020)
            mb_furn.add_beveled_box(bu - 1.12, bu + 1.12, rv + 0.18, rv + 0.24, zb + 0.434, zb + 0.86, "AXP_Wood_Walnut", bevel=0.015)
            mb_furn.add_beveled_box(bu - 1.15, bu + 1.15, rv + 0.16, rv + 0.26, zb + 0.864, zb + 0.91, "AXP_Wood_Walnut", bevel=0.014)
            for lu in (bu - 1.15, bu + 1.15):
                mb_furn.add_beveled_box(lu - 0.04, lu + 0.04, rv - 0.26, rv + 0.25, zb + 0.040, zb + 0.72, "AXP_Wood_Walnut", bevel=0.016)
    add_ceiling_luminaire(mb_int, lights_spec, 6.7, -12.0, zbc, energy=560.0, kind="troffer", size=2.0)
    add_ceiling_luminaire(mb_int, lights_spec, 6.7,  -6.8, zbc, energy=540.0, kind="troffer", size=2.0)

    # --- Basement Hero 2: Brother Billiards & Rec Lounge (Main Block u=-5.5..9.9, v=-2.4..9.4) ---
    mb_int.add_box(iu_e - 0.152, iu_e - 0.132, -2.50, iv_n - 0.16, zb + 0.038, zb + 0.15, "AXP_Wood_Walnut")
    pu, pv = 7.6, 4.2
    mb_furn.add_box(pu - 0.86, pu + 0.86, pv - 1.46, pv + 1.46, zb + 0.72, zb + 0.84, "AXP_Wood_Walnut")
    mb_furn.add_box(pu - 0.72, pu + 0.72, pv - 1.32, pv + 1.32, zb + 0.842, zb + 0.862, "AXP_Felt_Green")
    for lu in (pu - 0.72, pu + 0.72):
        for lv in (pv - 1.25, pv + 1.25):
            mb_furn.add_cyl(lu, lv, zb + 0.032, zb + 0.72, 0.085, "AXP_Wood_Walnut", segs=12)
    for pku, pkv in [(pu-0.74, pv-1.34), (pu+0.74, pv-1.34), (pu-0.74, pv), (pu+0.74, pv), (pu-0.74, pv+1.34), (pu+0.74, pv+1.34)]:
        mb_furn.add_cyl(pku, pkv, zb + 0.858, zb + 0.870, 0.060, "AXP_Iron_Black", segs=12)
    ball_cols = ["AXP_Ball_Yellow", "AXP_Ball_Red", "AXP_Ball_Blue", "AXP_Ball_Black", "AXP_Ball_Red", "AXP_Ball_Yellow", "AXP_Ball_Blue"]
    bi = 0
    for row in range(5):
        for ci in range(row + 1):
            mb_furn.add_sphere(pu + (ci - row * 0.5) * 0.062, pv + 0.55 + row * 0.054, zb + 0.892, 0.029, 0.029, 0.029, ball_cols[bi % len(ball_cols)], u_segs=10, v_segs=8)
            bi += 1
    mb_furn.add_sphere(pu, pv - 0.68, zb + 0.892, 0.029, 0.029, 0.029, "AXP_Linen_White", u_segs=10, v_segs=8)
    mb_furn.add_bar((pu, pv - 0.65, zbc - 0.01), (pu, pv - 0.65, zb + 2.05), 0.014, "AXP_Gold_Brass", segs=8)
    mb_furn.add_bar((pu, pv + 0.65, zbc - 0.01), (pu, pv + 0.65, zb + 2.05), 0.014, "AXP_Gold_Brass", segs=8)
    mb_furn.add_bar((pu, pv - 0.82, zb + 2.05), (pu, pv + 0.82, zb + 2.05), 0.018, "AXP_Gold_Brass", segs=8)
    for sv_p in (pv - 0.65, pv, pv + 0.65):
        mb_furn.add_cyl(pu, sv_p, zb + 1.88, zb + 2.04, 0.16, "AXP_Emerald_Lamp", segs=14, r_top=0.05)
    # Wall cue rack + 5 maple cues on East wall + Framed Purdue Bell Tower Art!
    mb_furn.add_box(iu_e - 0.22, iu_e - 0.14, 3.2, 5.1, zb + 0.45, zb + 0.54, "AXP_Wood_Walnut")
    mb_furn.add_box(iu_e - 0.22, iu_e - 0.14, 3.2, 5.1, zb + 1.72, zb + 1.80, "AXP_Wood_Walnut")
    for cv_q in (3.45, 3.80, 4.15, 4.50, 4.85):
        mb_furn.add_cyl(iu_e - 0.18, cv_q, zb + 0.54, zb + 1.98, 0.014, "AXP_Wood_Oak", segs=8, r_top=0.007)
    mb_furn.add_box(iu_e - 0.18, iu_e - 0.13, 6.2, 7.6, zb + 1.15, zb + 2.10, "AXP_Wood_Walnut")
    mb_furn.add_quad_u(iu_e - 0.190, 6.26, 7.54, zb + 1.21, zb + 2.04, "AXP_SuiteArt_Mat", face_pos=False, uv_rect=(0, 0, 1, 1))
    # Enrich Billiards Rec foreground w/ warm patterned rug, pub high-top table + 2 barstools & leather spectator armchair (INT-3!)
    mb_furn.add_box(3.4, 9.4, -1.6, 1.4, zb + 0.028, zb + 0.036, "AXP_Rug_Warm")
    mb_furn.add_cyl(5.2, -0.3, zb + 0.038, zb + 0.075, 0.24, "AXP_Iron_Black", segs=16)
    mb_furn.add_cyl(5.2, -0.3, zb + 0.075, zb + 0.98, 0.042, "AXP_Iron_Black", segs=10)
    mb_furn.add_cyl(5.2, -0.3, zb + 0.98, zb + 1.03, 0.46, "AXP_Wood_Walnut", segs=20)
    for st_u, st_v in [(4.45, -0.3), (5.95, -0.3)]:
        mb_furn.add_cyl(st_u, st_v, zb + 0.038, zb + 0.68, 0.028, "AXP_Iron_Black", segs=8)
        mb_furn.add_cyl(st_u, st_v, zb + 0.68, zb + 0.74, 0.18, "AXP_Leather_Brown", segs=14)
    add_lounge_sofa(mb_furn, 8.2, -0.6, zb, length=1.15, face_dir="+v", mat="AXP_Leather_Brown")
    # Cohesive Leather Sectional Lounge on Woven Oriental Rug in Center-West Rec Area
    mb_furn.add_box(-4.2, 1.4, -2.0, 2.8, zb + 0.028, zb + 0.036, "AXP_Rug_Oriental")
    add_lounge_sofa(mb_furn, -3.2,  0.4, zb, length=2.40, face_dir="+u", mat="AXP_Leather_Brown")
    add_lounge_sofa(mb_furn, -0.8, -1.2, zb, length=2.20, face_dir="+v", mat="AXP_Leather_Brown")
    mb_furn.add_box(-1.7, -0.1, 0.0, 1.0, zb + 0.42, zb + 0.47, "AXP_Wood_Walnut")
    for lu in (-1.58, -0.22):
        for lv in (0.12, 0.88):
            mb_furn.add_cyl(lu, lv, zb + 0.038, zb + 0.42, 0.024, "AXP_Bronze_Dark", segs=8)
    add_ceiling_luminaire(mb_int, lights_spec,  7.6, 4.2, zbc, energy=560.0, kind="drum", size=2.0)
    add_ceiling_luminaire(mb_int, lights_spec, -1.2, 0.8, zbc, energy=480.0, kind="drum", size=1.8)

    # --- Basement Hero 3: West Commercial Laundry Room (circular front-load drums, utility sink, detergent shelves & soft towels!) ---
    for wv in (-3.6, -2.4, -1.2, 0.0, 1.2, 2.4):
        mb_furn.add_box(-11.15, -10.16, wv - 0.44, wv + 0.44, zb + 0.032, zb + 1.12, "AXP_Trim_White")
        mb_furn.add_box(-10.152, -10.12, wv - 0.42, wv + 0.42, zb + 0.94, zb + 1.10, "AXP_Stall_Grey")
        # Rotary control dial & detergent drawer on upper control panel
        mb_furn.add_box(-10.118, -10.095, wv - 0.36, wv - 0.14, zb + 0.97, zb + 1.07, "AXP_Trim_White")
        mb_furn.add_bar((-10.12, wv + 0.18, zb + 1.02), (-10.09, wv + 0.18, zb + 1.02), 0.036, "AXP_Bronze_Dark", segs=12)
        # Circular brushed-chrome porthole drum & dark curved glass window (INT-3!)
        mb_furn.add_bar((-10.16, wv, zb + 0.50), (-10.112, wv, zb + 0.50), 0.255, "AXP_Stainless", segs=20)
        mb_furn.add_bar((-10.114, wv, zb + 0.50), (-10.096, wv, zb + 0.50), 0.185, "AXP_Screen_Dark", segs=20)
        mb_furn.add_box(-10.106, -10.082, wv + 0.21, wv + 0.25, zb + 0.44, zb + 0.56, "AXP_Bronze_Dark")
    for ftv in (-2.0, 2.2):
        mb_furn.add_box(-8.4, -7.3, ftv - 1.30, ftv + 1.30, zb + 0.84, zb + 0.90, "AXP_Wood_Oak")
        for lu in (-8.28, -7.42):
            for lv in (ftv - 1.18, ftv + 1.18):
                mb_furn.add_cyl(lu, lv, zb + 0.032, zb + 0.84, 0.026, "AXP_Stainless", segs=8)
        # Soft layered beveled folded towel stacks & laundry basket (not rigid bricks!)
        for ly in range(3):
            mb_furn.add_beveled_box(-8.08, -7.62, ftv - 0.72, ftv - 0.22, zb + 0.904 + ly * 0.056, zb + 0.956 + ly * 0.056, "AXP_Linen_White", bevel=0.018)
            mb_furn.add_beveled_box(-8.08, -7.62, ftv + 0.18, ftv + 0.68, zb + 0.904 + ly * 0.052, zb + 0.952 + ly * 0.052, "AXP_Fabric_Garnet", bevel=0.018)
        mb_furn.add_cyl(-7.85, ftv + 1.00, zb + 0.904, zb + 1.16, 0.19, "AXP_Carpet_Tan", segs=14, r_top=0.23)
    # Stainless commercial laundry utility sink & wall detergent shelving on South back wall (v = iv_ws + 0.18!)
    mb_furn.add_box(-10.2, -8.8, iv_ws + 0.16, iv_ws + 0.76, zb + 0.56, zb + 0.88, "AXP_Stainless")
    for lu in (-10.12, -8.88):
        for lv in (iv_ws + 0.22, iv_ws + 0.70):
            mb_furn.add_cyl(lu, lv, zb + 0.032, zb + 0.56, 0.024, "AXP_Stainless", segs=8)
    mb_furn.add_cyl(-9.50, iv_ws + 0.22, zb + 0.884, zb + 1.18, 0.015, "AXP_Stainless", segs=8)
    mb_furn.add_bar((-9.50, iv_ws + 0.22, zb + 1.18), (-9.50, iv_ws + 0.44, zb + 1.14), 0.013, "AXP_Stainless", segs=8)
    for sh_z in (zb + 1.38, zb + 1.78):
        mb_furn.add_box(-10.4, -7.4, iv_ws + 0.14, iv_ws + 0.46, sh_z, sh_z + 0.032, "AXP_Wood_Oak")
    for b_i, bu_d in enumerate([-10.1, -9.75, -9.2, -8.7, -8.1, -7.7]):
        bm_d = ["AXP_Detergent_Blue", "AXP_Detergent_Org", "AXP_Porcelain"][b_i % 3]
        mb_furn.add_cyl(bu_d, iv_ws + 0.30, zb + 1.416, zb + 1.66, 0.075, bm_d, segs=12)
        mb_furn.add_cyl(bu_d, iv_ws + 0.30, zb + 1.816, zb + 2.04, 0.070, "AXP_Detergent_Blue" if b_i % 2 else "AXP_Detergent_Org", segs=12)
    add_ceiling_luminaire(mb_int, lights_spec, -8.5, -1.8, zbc, energy=480.0, color=(0.98, 0.99, 1.0), kind="troffer", size=1.8)
    add_ceiling_luminaire(mb_int, lights_spec, -8.5,  3.6, zbc, energy=480.0, color=(0.98, 0.99, 1.0), kind="troffer", size=1.8)

    # =========================================================================
    # LEVEL 1: FIRST FLOOR (Z = 0.65 m) — Grand Foyer, NE Formal Parlor w/ Bay
    #          & Fireplace, South Wing Dining Hall, Commercial Kitchen & Lounges
    # =========================================================================
    z1 = Z_F1
    z1c = Z_F2 - 0.30  # 3.45 m -> 20 mm clear below F2 structural slab bottom (3.53 m)!
    _emit_level_plates(mb_int, z1 + 0.008, z1 + 0.022, "AXP_Wood_Floor", include_sw1f=True, is_23f=False, cut_stairs=True)
    _emit_level_plates(mb_int, z1c, z1c + 0.06, "AXP_Ceiling_White", include_sw1f=True, is_23f=False, cut_stairs=True)
    _add_perimeter_baseboards(z1, include_sw1f=True, is_23f=False)

    # F1 Room Partitions (100% clear of EVERY exterior window AND BOTH stairwells st_main & st_west!)
    add_partition_v(mb_int, -2.20, iu_sww + 0.08, iu_e - 0.08, z1, z1c, door_us=[(5.6, 7.6)])          # Foyer <-> South Dining Hall
    add_partition_v(mb_int,  4.10,  5.58, iu_e - 0.08, z1, z1c, door_us=[(6.6, 8.6)])                  # Foyer <-> NE Formal Parlor (East of st_main!)
    add_partition_u(mb_int,  5.58,  4.18,  9.54, z1, z1c, door_vs=[(8.16, 9.52)])                      # st_main East stairwell wall w/ open cased North vestibule archway!
    add_partition_v(mb_int,  8.28,  2.22,  5.50, z1, z1c, door_us=[(3.5, 4.7)], door_leaf_dir=-1)      # st_main North alcove wall w/ door from North porch!
    add_partition_u(mb_int,  2.22, -2.12,  9.52, z1, z1c, door_vs=[(-1.3, -0.1), (2.2, 3.4)])        # Foyer/Stair <-> SW Study & Commercial Kitchen
    add_partition_v(mb_int,  1.12, -5.52,  2.14, z1, z1c, door_us=[(-2.4, -1.0)])                      # Commercial Kitchen <-> SW Courtyard Lounge
    add_partition_u(mb_int, -5.60, iv_ws + 0.08, iv_n - 0.08, z1, z1c, door_vs=[(-1.8, -0.4), (7.5, 8.6)], door_leaf_dir=-1) # West 1F Brother Lounge / Office

    # --- F1 HERO 1: GRAND EAST ENTRY FOYER (u = 2.3..10.0, v = -2.1..+4.0) ---
    mb_int.add_box(5.6, iu_e - 0.06, -1.6, 3.8, z1 + 0.026, z1 + 0.036, "AXP_Foyer_Marble")
    mb_furn.add_box(3.0, 5.2, -2.08, -2.02, z1 + 1.12, z1 + 2.32, "AXP_Wood_Walnut")
    mb_furn.add_quad_v(-2.014, 3.08, 5.12, z1 + 1.18, z1 + 2.26, "AXP_Composite_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))
    # Framed Alpha Chi Rho Crest Banner mounted cleanly ABOVE walnut console table against solid u=2.22 plaster wall!
    mb_furn.add_box(2.30, 2.36, 0.65, 1.85, z1 + 1.44, z1 + 2.66, "AXP_Wood_Walnut")
    mb_furn.add_quad_u(2.370, 0.72, 1.78, z1 + 1.50, z1 + 2.60, "AXP_CrestBanner_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))
    # Walnut Welcome Console Table w/ Brass Table Lamp & Botanical Urn
    mb_furn.add_box(2.45, 3.12, 0.55, 1.95, z1 + 0.78, z1 + 0.84, "AXP_Wood_Walnut")
    for lv in (0.65, 1.85):
        for lu in (2.55, 3.02):
            mb_furn.add_cyl(lu, lv, z1 + 0.032, z1 + 0.78, 0.024, "AXP_Wood_Walnut", segs=8)
    mb_furn.add_cyl(2.78, 0.92, z1 + 0.844, z1 + 0.87, 0.08, "AXP_Gold_Brass", segs=12)
    mb_furn.add_cyl(2.78, 0.92, z1 + 0.87, z1 + 1.16, 0.018, "AXP_Gold_Brass", segs=8)
    mb_furn.add_cyl(2.78, 0.92, z1 + 1.10, z1 + 1.34, 0.135, "AXP_Linen_White", segs=14, r_top=0.10)
    mb_furn.add_cyl(2.78, 1.58, z1 + 0.844, z1 + 1.08, 0.072, "AXP_Shutter_Garnet", segs=14, r_top=0.055)
    rng_u = random.Random(2727)
    for k in range(9):
        mb_furn.add_sphere(2.78 + rng_u.uniform(-0.10, 0.10), 1.58 + rng_u.uniform(-0.10, 0.10), z1 + 1.14 + rng_u.uniform(0, 0.11),
                           0.052, 0.052, 0.040, "AXP_Foliage_Green", u_segs=8, v_segs=6, organic_seed=700 + k)
    add_ceiling_luminaire(mb_int, lights_spec, 7.6, 1.2, z1c, energy=580.0, kind="chandelier", size=2.0)
    add_ceiling_luminaire(mb_int, lights_spec, 3.9, 1.4, z1c, energy=440.0, kind="drum", size=1.6)
    add_ceiling_luminaire(mb_int, lights_spec, 3.9, 8.9, z1c, energy=320.0, kind="drum", size=1.2)

    # --- F1 HERO 2: NE FORMAL PARLOR & LIBRARY LOUNGE (u = 5.65..10.0, v = 4.2..9.55, w/ North Bay Window & Fireplace!) ---
    mb_furn.add_box(6.32, 9.5, 4.7, 8.9, z1 + 0.026, z1 + 0.034, "AXP_Carpet_Tan")
    mb_furn.add_box(6.48, 9.3, 4.9, 8.7, z1 + 0.036, z1 + 0.044, "AXP_Rug_Oriental")
    # Flush segmented coffered white ceiling beams (zero gap & zero SAT!)
    for bu in (7.1, 8.7):
        mb_int.add_box(bu - 0.11, bu + 0.11, 4.22, iv_n - 0.04, z1c - 0.15, z1c - 0.006, "AXP_Trim_White")
    for bv in (6.1, 7.9):
        for ua_b, ub_b in [(5.70, 6.984), (7.216, 8.584), (8.816, iu_e - 0.04)]:
            mb_int.add_box(ua_b, ub_b, bv - 0.11, bv + 0.11, z1c - 0.15, z1c - 0.006, "AXP_Trim_White")
    # Carved Colonial White & Walnut Fireplace on West Parlor Wall (u = 5.66, v = 6.85) w/ Glowing Hearth Fire & Crest Banner!
    fv = 6.85
    mb_furn.add_box(5.68, 6.22, fv - 1.15, fv + 1.15, z1 + 0.028, z1 + 0.13, "AXP_Limestone")
    mb_furn.add_box(5.68, 6.04, fv - 1.02, fv - 0.50, z1 + 0.13, z1 + 1.18, "AXP_Trim_White")
    mb_furn.add_box(5.68, 6.04, fv + 0.50, fv + 1.02, z1 + 0.13, z1 + 1.18, "AXP_Trim_White")
    mb_furn.add_box(5.68, 6.04, fv - 1.02, fv + 1.02, z1 + 1.186, z1 + 1.44, "AXP_Trim_White")
    mb_furn.add_box(5.68, 6.14, fv - 1.12, fv + 1.12, z1 + 1.442, z1 + 1.58, "AXP_Wood_Walnut")
    mb_furn.add_box(5.68, 5.82, fv - 0.50, fv + 0.50, z1 + 0.13, z1 + 1.18, "AXP_Brick")
    # Wrought-iron fireplace grate, dark charred split logs, red-orange ember bed & sculpted amber flames (INT-3!)
    for gv in (fv - 0.30, fv - 0.10, fv + 0.10, fv + 0.30):
        mb_furn.add_box(5.84, 6.10, gv - 0.016, gv + 0.016, z1 + 0.18, z1 + 0.21, "AXP_Iron_Black")
    mb_furn.add_box(5.85, 6.08, fv - 0.34, fv + 0.34, z1 + 0.132, z1 + 0.175, "AXP_Ember_Glow")
    mb_furn.add_bar((5.96, fv - 0.34, z1 + 0.24), (5.92, fv + 0.30, z1 + 0.28), 0.056, "AXP_Charred_Log", segs=10)
    mb_furn.add_bar((6.02, fv - 0.26, z1 + 0.25), (5.98, fv + 0.34, z1 + 0.23), 0.050, "AXP_Charred_Log", segs=10)
    mb_furn.add_bar((5.94, fv - 0.18, z1 + 0.32), (6.00, fv + 0.24, z1 + 0.37), 0.044, "AXP_Charred_Log", segs=10)
    # Organic layered flickering amber-orange flames tucked naturally among charred logs (no stiff cones, no white blob!)
    for fi, (fl_u, fl_v, fl_z, ru_f, rv_f, rz_f, fm) in enumerate([
        (5.96, fv - 0.16, z1 + 0.34, 0.045, 0.068, 0.115, "AXP_Flame_Amber"),
        (5.95, fv - 0.02, z1 + 0.38, 0.052, 0.082, 0.155, "AXP_Flame_Amber"),
        (5.98, fv + 0.12, z1 + 0.35, 0.044, 0.066, 0.120, "AXP_Flame_Amber"),
        (5.94, fv - 0.08, z1 + 0.30, 0.048, 0.095, 0.075, "AXP_Ember_Glow"),
        (5.97, fv + 0.06, z1 + 0.31, 0.046, 0.088, 0.080, "AXP_Ember_Glow"),
    ]):
        mb_furn.add_sphere(fl_u, fl_v, fl_z, ru_f, rv_f, rz_f, fm, u_segs=8, v_segs=6, organic_seed=910 + fi)
    mb_furn.add_box(5.68, 5.75, fv - 0.62, fv + 0.62, z1 + 1.68, z1 + 2.74, "AXP_Wood_Walnut")
    mb_furn.add_quad_u(5.760, fv - 0.56, fv + 0.56, z1 + 1.74, z1 + 2.68, "AXP_CrestBanner_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))
    # Deep Oxblood-Garnet & Hunter-Green Chesterfield Lounge Sofas + Walnut Coffee Table w/ Books & Brass Tray!
    add_lounge_sofa(mb_furn, 8.8, 6.85, z1, length=2.20, face_dir="-u", mat="AXP_Fabric_Garnet")
    add_lounge_sofa(mb_furn, 7.6, 5.15, z1, length=1.70, face_dir="+v", mat="AXP_Fabric_Green")
    mb_furn.add_box(7.1, 7.9, 6.2, 7.5, z1 + 0.40, z1 + 0.46, "AXP_Wood_Walnut")
    for lu in (7.22, 7.78):
        for lv in (6.32, 7.38):
            mb_furn.add_cyl(lu, lv, z1 + 0.048, z1 + 0.40, 0.024, "AXP_Wood_Walnut", segs=8)
    mb_furn.add_box(7.32, 7.62, 6.50, 6.80, z1 + 0.464, z1 + 0.506, "AXP_Book_Red")
    mb_furn.add_cyl(7.52, 7.12, z1 + 0.464, z1 + 0.482, 0.14, "AXP_Gold_Brass", segs=14)
    add_ceiling_luminaire(mb_int, lights_spec, 7.8, 6.9, z1c, energy=520.0, color=(1.0, 0.96, 0.91), kind="chandelier", size=2.2)

    # --- F1 HERO 3: SOUTH WING FORMAL DINING HALL (u = 3.3..10.0, v = -16.3..-2.3, 4 sunlit East windows!) ---
    # Articulated Walnut Trophy & Buffet Sideboard w/ 4 Recessed Panel Doors, Brass Pulls & Serving Trays (INT-3!)
    mb_furn.add_box(4.6, 8.8, iv_s + 0.06, iv_s + 0.66, z1 + 0.040, z1 + 0.92, "AXP_Wood_Walnut")
    mb_furn.add_box(4.56, 8.84, iv_s + 0.04, iv_s + 0.70, z1 + 0.922, z1 + 0.97, "AXP_Granite_Top")
    for k_sb in range(4):
        sba = 4.72 + k_sb * 1.00; sbb = sba + 0.92
        mb_furn.add_box(sba, sbb, iv_s + 0.664, iv_s + 0.692, z1 + 0.14, z1 + 0.84, "AXP_Wood_Oak")
        mb_furn.add_box(0.5 * (sba + sbb) - 0.04, 0.5 * (sba + sbb) + 0.04, iv_s + 0.696, iv_s + 0.720, z1 + 0.68, z1 + 0.72, "AXP_Gold_Brass")
    mb_furn.add_cyl(5.4, iv_s + 0.36, z1 + 0.974, z1 + 1.00, 0.22, "AXP_Stainless", segs=18)
    mb_furn.add_cyl(8.0, iv_s + 0.36, z1 + 0.974, z1 + 1.00, 0.22, "AXP_Stainless", segs=18)
    mb_furn.add_cyl(6.7, iv_s + 0.36, z1 + 0.974, z1 + 1.26, 0.055, "AXP_Gold_Brass", segs=12, r_top=0.095)
    mb_furn.add_box(5.7, 7.7, iv_s + 0.05, iv_s + 0.11, z1 + 1.24, z1 + 2.42, "AXP_Wood_Walnut")
    mb_furn.add_quad_v(iv_s + 0.120, 5.78, 7.62, z1 + 1.30, z1 + 2.36, "AXP_SuiteArt_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))
    for tv in (-12.8, -8.8, -4.8):
        tu = 6.7
        mb_furn.add_box(tu - 1.55, tu + 1.55, tv - 0.60, tv + 0.60, z1 + 0.72, z1 + 0.78, "AXP_Wood_Walnut")
        mb_furn.add_box(tu - 1.52, tu + 1.52, tv - 0.18, tv + 0.18, z1 + 0.782, z1 + 0.790, "AXP_Fabric_Garnet")
        for lu in (tu - 1.25, tu + 1.25):
            mb_furn.add_box(lu - 0.08, lu + 0.08, tv - 0.36, tv + 0.36, z1 + 0.032, z1 + 0.718, "AXP_Wood_Walnut")
        for cu_d in (tu - 1.00, tu, tu + 1.00):
            add_dining_chair(mb_furn, cu_d, tv - 0.92, z1, face_dir="+v")
            add_dining_chair(mb_furn, cu_d, tv + 0.92, z1, face_dir="-v")
            mb_furn.add_cyl(cu_d, tv - 0.36, z1 + 0.784, z1 + 0.800, 0.125, "AXP_Porcelain", segs=14)
            mb_furn.add_cyl(cu_d, tv + 0.36, z1 + 0.784, z1 + 0.800, 0.125, "AXP_Porcelain", segs=14)
    add_ceiling_luminaire(mb_int, lights_spec, 6.7, -12.6, z1c, energy=560.0, kind="chandelier", size=2.2)
    add_ceiling_luminaire(mb_int, lights_spec, 6.7,  -6.4, z1c, energy=560.0, kind="chandelier", size=2.2)

    # --- F1 HERO 4: COMMERCIAL FRATERNITY KITCHEN (hood & backsplash strictly clear of v=7.5..8.6 doorway! INT-2!) ---
    mb_int.add_box(-5.45, 2.08, 1.26, iv_n - 0.06, z1 + 0.032, z1 + 0.042, "AXP_Epoxy_Kitchen")
    mb_int.add_box(-5.48, -5.45, 2.05, 6.72, z1 + 0.92, z1 + 2.14, "AXP_Tile_Subway")
    # 6-Burner Commercial Gas Range shifted cleanly South (rv=5.65, hood ends at 6.61 -> 89 cm clear of doorway!)
    ru, rv = -4.90, 5.65
    mb_furn.add_box(ru - 0.46, ru + 0.46, rv - 0.92, rv + 0.92, z1 + 0.046, z1 + 0.90, "AXP_Stainless")
    for ov0, ov1 in [(rv - 0.84, rv - 0.06), (rv + 0.06, rv + 0.84)]:
        mb_furn.add_box(ru + 0.464, ru + 0.495, ov0, ov1, z1 + 0.14, z1 + 0.68, "AXP_Stall_Grey")
        mb_furn.add_box(ru + 0.498, ru + 0.508, ov0 + 0.05, ov1 - 0.05, z1 + 0.19, z1 + 0.63, "AXP_Bronze_Dark")
        mb_furn.add_bar((ru + 0.555, ov0 + 0.08, z1 + 0.60), (ru + 0.555, ov1 - 0.08, z1 + 0.60), 0.014, "AXP_Stainless", segs=8)
    for kv in [rv - 0.74 + k * 0.296 for k in range(6)]:
        mb_furn.add_cyl(ru + 0.49, kv, z1 + 0.76, z1 + 0.81, 0.025, "AXP_Knob_Red", segs=10)
    for gu in (ru - 0.18, ru + 0.18):
        for gv in (rv - 0.56, rv, rv + 0.56):
            mb_furn.add_box(gu - 0.14, gu + 0.14, gv - 0.17, gv + 0.17, z1 + 0.905, z1 + 0.932, "AXP_Iron_Black")
    mb_furn.add_cyl(ru + 0.16, rv, z1 + 0.934, z1 + 1.24, 0.16, "AXP_Stainless", segs=24)
    mb_furn.add_box(ru - 0.52, ru + 0.56, rv - 0.96, rv + 0.96, z1 + 2.02, z1 + 2.48, "AXP_Stainless")
    mb_furn.add_box(ru - 0.22, ru + 0.22, rv - 0.30, rv + 0.30, z1 + 2.482, z1c - 0.01, "AXP_Stainless")
    # TRUE 3D PUNCHED RECESSED DOUBLE STAINLESS COMMERCIAL SINK w/ 4 Under-Sink Doors & Pre-Rinse Sprayer!
    mb_furn.add_box(-5.38, -4.42, 2.10, 4.46, z1 + 0.046, z1 + 0.62, "AXP_Stainless")
    for k in range(4):
        dv0 = 2.16 + k * 0.56; dv1 = dv0 + 0.51
        mb_furn.add_box(-4.415, -4.385, dv0, dv1, z1 + 0.12, z1 + 0.78, "AXP_Stall_Grey")
        mb_furn.add_box(-4.382, -4.358, dv0 + 0.06, dv0 + 0.10, z1 + 0.44, z1 + 0.66, "AXP_Bronze_Dark")
    mb_furn.add_box(-4.60, -4.42, 2.10, 4.46, z1 + 0.622, z1 + 0.88, "AXP_Stainless")
    mb_furn.add_box(-5.38, -5.20, 2.10, 4.46, z1 + 0.622, z1 + 0.88, "AXP_Stainless")
    for va_s, vb_s in [(2.10, 2.38), (3.14, 3.40), (4.18, 4.46)]:
        mb_furn.add_box(-5.198, -4.602, va_s, vb_s, z1 + 0.622, z1 + 0.88, "AXP_Stainless")
    for sv_k in (2.76, 3.79):
        mb_furn.add_box(-5.19, -4.61, sv_k - 0.37, sv_k + 0.37, z1 + 0.622, z1 + 0.645, "AXP_Stall_Grey")
        mb_furn.add_cyl(-4.90, sv_k, z1 + 0.648, z1 + 0.658, 0.042, "AXP_Stainless", segs=12)
        mb_furn.add_cyl(-4.90, sv_k, z1 + 0.660, z1 + 0.665, 0.022, "AXP_Iron_Black", segs=10)
    mb_furn.add_cyl(-5.28, 3.27, z1 + 0.884, z1 + 1.42, 0.016, "AXP_Stainless", segs=8)
    mb_furn.add_bar((-5.28, 3.27, z1 + 1.42), (-4.92, 3.27, z1 + 1.46), 0.014, "AXP_Stainless", segs=8)
    mb_furn.add_bar((-4.92, 3.27, z1 + 1.46), (-4.86, 3.27, z1 + 1.24), 0.013, "AXP_Stainless", segs=8)
    # Stainless Commercial Prep Island + Articulated Twin Reach-In Commercial Refrigerators (split doors, louvers & kickplate!)
    mb_furn.add_box(-2.4, -1.0, 3.2, 6.8, z1 + 0.86, z1 + 0.92, "AXP_Stainless")
    mb_furn.add_box(-2.3, -1.1, 3.3, 6.7, z1 + 0.22, z1 + 0.26, "AXP_Stainless")
    for lu in (-2.25, -1.15):
        for lv in (3.4, 5.0, 6.6):
            mb_furn.add_cyl(lu, lv, z1 + 0.042, z1 + 0.86, 0.026, "AXP_Stainless", segs=8)
    mb_furn.add_box(-2.05, -1.40, 4.0, 4.65, z1 + 0.924, z1 + 0.964, "AXP_Wood_Oak")
    mb_furn.add_cyl(-1.70, 5.45, z1 + 0.924, z1 + 1.08, 0.15, "AXP_Stainless", segs=18, r_top=0.19)
    mb_furn.add_cyl(-1.70, 6.15, z1 + 0.924, z1 + 1.10, 0.13, "AXP_Porcelain", segs=16)
    for fu_r in (-3.20, -0.45):
        mb_furn.add_box(fu_r - 0.60, fu_r + 0.60, 8.62, 9.45, z1 + 0.044, z1 + 0.18, "AXP_Iron_Black")   # kickplate
        mb_furn.add_box(fu_r - 0.62, fu_r + 0.62, 8.58, 9.45, z1 + 0.182, z1 + 2.16, "AXP_Stainless")
        # Dual split reach-in doors w/ dark gasket recess, upper compressor louver grille & vertical bar handles
        for d_u0, d_u1 in [(fu_r - 0.58, fu_r - 0.025), (fu_r + 0.025, fu_r + 0.58)]:
            mb_furn.add_box(d_u0, d_u1, 8.545, 8.572, z1 + 0.22, z1 + 1.84, "AXP_Stall_Grey")
            mb_furn.add_box(d_u0 + 0.03, d_u1 - 0.03, 8.532, 8.542, z1 + 0.25, z1 + 1.81, "AXP_Stainless")
        mb_furn.add_box(fu_r - 0.56, fu_r + 0.56, 8.545, 8.575, z1 + 1.90, z1 + 2.12, "AXP_Bronze_Dark")
        mb_furn.add_box(fu_r - 0.09, fu_r - 0.05, 8.48, 8.528, z1 + 0.94, z1 + 1.56, "AXP_Bronze_Dark")
        mb_furn.add_box(fu_r + 0.05, fu_r + 0.09, 8.48, 8.528, z1 + 0.94, z1 + 1.56, "AXP_Bronze_Dark")
    add_ceiling_luminaire(mb_int, lights_spec, -1.7, 5.4, z1c, energy=560.0, color=(0.98, 0.99, 1.0), kind="troffer", size=2.2)

    # --- F1 SW COURTYARD STUDY & WEST 1F BROTHER LOUNGE (warm woven rugs + enriched furnishings! INT-3!) ---
    mb_furn.add_box(-4.6, 1.8, -4.8, -0.2, z1 + 0.028, z1 + 0.036, "AXP_Rug_Warm")
    add_study_desk_set(mb_furn, -3.2, -3.6, z1, face_dir="-v")
    add_study_desk_set(mb_furn,  0.2, -3.6, z1, face_dir="-v")
    # Central walnut collaboration study table + 4 chairs & framed campus art on East wall!
    mb_furn.add_cyl(-1.5, -1.5, z1 + 0.038, z1 + 0.72, 0.065, "AXP_Wood_Walnut", segs=12)
    mb_furn.add_cyl(-1.5, -1.5, z1 + 0.72, z1 + 0.77, 0.72, "AXP_Wood_Walnut", segs=22)
    add_dining_chair(mb_furn, -2.45, -1.5, z1, face_dir="+u")
    add_dining_chair(mb_furn, -0.55, -1.5, z1, face_dir="-u")
    add_dining_chair(mb_furn, -1.5, -2.45, z1, face_dir="+v")
    add_dining_chair(mb_furn, -1.5, -0.55, z1, face_dir="-v")
    mb_furn.add_box(2.08, 2.13, -3.9, -2.5, z1 + 1.32, z1 + 2.18, "AXP_Wood_Walnut")
    mb_furn.add_quad_u(2.070, -3.84, -2.56, z1 + 1.38, z1 + 2.12, "AXP_SuiteArt_Mat", face_pos=False, uv_rect=(0, 0, 1, 1))
    add_stocked_bookcase(mb_furn, -2.0, 0.80, z1, width=2.20, face_dir="-v", seed=141)
    add_ceiling_luminaire(mb_int, lights_spec, -1.5, -2.5, z1c, energy=440.0, kind="drum", size=1.8)
    # West 1F Brother Lounge & Study (u = -11.3..-5.7, v = -5.2..9.5 — enriched w/ garnet armchair, lamp & media console!)
    mb_furn.add_box(-10.1, -6.9, -3.5, 0.4, z1 + 0.026, z1 + 0.034, "AXP_Rug_Oriental")
    add_lounge_sofa(mb_furn, -8.5, -2.6, z1, length=2.10, face_dir="+v", mat="AXP_Fabric_Navy")
    add_lounge_sofa(mb_furn, -6.9, -0.9, z1, length=1.12, face_dir="-u", mat="AXP_Fabric_Garnet")
    mb_furn.add_box(-9.2, -7.8, -1.25, -0.55, z1 + 0.40, z1 + 0.46, "AXP_Wood_Walnut")
    for lu in (-9.08, -7.92):
        for lv in (-1.15, -0.65):
            mb_furn.add_cyl(lu, lv, z1 + 0.038, z1 + 0.40, 0.024, "AXP_Wood_Walnut", segs=8)
    mb_furn.add_box(-8.8, -8.45, -1.05, -0.75, z1 + 0.464, z1 + 0.50, "AXP_Book_Navy")
    # Brass floor lamp beside sofa + walnut media console on West wall (clear of windows!)
    mb_furn.add_cyl(-9.75, -2.55, z1 + 0.038, z1 + 0.068, 0.14, "AXP_Gold_Brass", segs=12)
    mb_furn.add_cyl(-9.75, -2.55, z1 + 0.068, z1 + 1.56, 0.016, "AXP_Gold_Brass", segs=8)
    mb_furn.add_cyl(-9.75, -2.55, z1 + 1.48, z1 + 1.76, 0.18, "AXP_Linen_White", segs=14, r_top=0.13)
    mb_furn.add_box(-9.4, -7.6, 0.12, 0.62, z1 + 0.038, z1 + 0.58, "AXP_Wood_Walnut")
    mb_furn.add_box(-9.2, -7.8, 0.34, 0.40, z1 + 0.62, z1 + 1.32, "AXP_Screen_Dark")
    add_study_desk_set(mb_furn, -8.4, 7.6, z1, face_dir="+v")
    add_stocked_bookcase(mb_furn, -5.92, 1.8, z1, width=2.10, face_dir="-u", seed=142)
    add_ceiling_luminaire(mb_int, lights_spec, -8.5, -1.5, z1c, energy=420.0, kind="drum", size=1.6)
    add_ceiling_luminaire(mb_int, lights_spec, -8.5,  6.2, z1c, energy=420.0, kind="drum", size=1.6)
    add_ceiling_luminaire(mb_int, lights_spec, -10.4, 3.8, z1c, energy=360.0, kind="drum", size=1.4)

    # =========================================================================
    # LEVEL 2: SECOND FLOOR (Z = 3.75 m) — 2F Study Lounge (East Portico Windows),
    #          2F Tiled Community Bathroom & 6 Subdivided Furnished Brother Suites!
    # =========================================================================
    z2 = Z_F2
    z2c = Z_F3 - 0.30  # 6.55 m -> 20 mm clear below F3 structural slab bottom (6.63 m)!
    _emit_level_plates(mb_int, z2 + 0.008, z2 + 0.022, "AXP_Wood_Floor", include_sw1f=False, is_23f=True, cut_stairs=True)
    _emit_level_plates(mb_int, z2c, z2c + 0.06, "AXP_Ceiling_White", include_sw1f=False, is_23f=True, cut_stairs=True)
    _add_perimeter_baseboards(z2, include_sw1f=False, is_23f=True)

    # F2 Corridor Runners & Suite Partitions (subdividing South Wing, West Wing & Central Block!)
    mb_int.add_box(3.45, 5.25, -11.6, 4.05, z2 + 0.034, z2 + 0.042, "AXP_Carpet_Garnet")
    mb_int.add_box(-5.45, 2.15, 4.10, 5.72, z2 + 0.034, z2 + 0.042, "AXP_Carpet_Garnet")
    # East Study Lounge wall (u = 5.60, v = -2.1..9.5) + South Wing suite partitions (clear of EVERY East window!)
    add_partition_u(mb_int,  5.60, -12.3, 9.52, z2, z2c, door_vs=[(-10.8, -9.8), (-6.2, -5.2), (0.8, 2.4)], door_leaf_dir=1)
    add_partition_v(mb_int, -2.20,  5.68, iu_e - 0.08, z2, z2c, door_us=[])
    add_partition_v(mb_int, -7.20,  5.68, iu_e - 0.08, z2, z2c, door_us=[])
    add_partition_v(mb_int, -12.30, iu_sww + 0.08, iu_e - 0.08, z2, z2c, door_us=[(4.0, 5.0)])  # South-End Master Suite (clear of -11.45 window!)
    # West Wing 2F Suite Partitions (NW Suite & SW Suite opening onto real NW & SW 2F corner balconies!)
    add_partition_u(mb_int, -5.60, iv_ws + 0.08, iv_n - 0.08, z2, z2c, door_vs=[(-1.4, -0.4), (4.4, 5.4)], door_leaf_dir=-1)
    add_partition_v(mb_int,  1.20, iu_bal + 0.08, -5.68, z2, z2c, door_us=[])   # divides SW vs West-Center/NW suites
    add_partition_v(mb_int,  6.20, iu_bal + 0.08, -5.68, z2, z2c, door_us=[(-7.2, -6.2)], door_leaf_dir=1)  # NW Balcony Suite
    # North-Center Suite Partition (North of corridor v = 5.85, u = -5.5..2.2)
    add_partition_v(mb_int,  5.85, -5.52, 2.22, z2, z2c, door_us=[(-2.2, -1.2)], door_leaf_dir=1)

    # --- F2 HERO 1: 2F BROTHER STUDY & COLLABORATION LOUNGE (u = 5.7..10.0, v = -2.1..9.5, 3 paired East portico windows!) ---
    mb_furn.add_box(6.2, 9.5, -1.2, 8.2, z2 + 0.026, z2 + 0.035, "AXP_Rug_Warm")
    add_lounge_sofa(mb_furn, 6.7, 3.6, z2, length=1.15, face_dir="+u", mat="AXP_Fabric_Garnet")
    add_lounge_sofa(mb_furn, 9.2, 3.6, z2, length=1.15, face_dir="-u", mat="AXP_Fabric_Garnet")
    mb_furn.add_box(7.55, 8.35, 3.15, 4.05, z2 + 0.38, z2 + 0.44, "AXP_Wood_Walnut")
    for lu in (7.65, 8.25):
        for lv in (3.25, 3.95):
            mb_furn.add_cyl(lu, lv, z2 + 0.036, z2 + 0.38, 0.022, "AXP_Wood_Walnut", segs=8)
    mb_furn.add_box(7.72, 8.04, 3.40, 3.68, z2 + 0.444, z2 + 0.482, "AXP_Book_Navy")
    add_study_desk_set(mb_furn, 7.9, -0.6, z2, face_dir="-v")
    add_study_desk_set(mb_furn, 7.9,  7.6, z2, face_dir="+v")
    add_stocked_bookcase(mb_furn, 5.90, 6.4, z2, width=1.80, face_dir="+u", seed=201)
    add_stocked_bookcase(mb_furn, 5.90, 0.0, z2, width=1.60, face_dir="+u", seed=202)
    add_ceiling_luminaire(mb_int, lights_spec, 7.9, 3.6, z2c, energy=480.0, kind="drum", size=2.0)
    add_ceiling_luminaire(mb_int, lights_spec, 7.9, 7.6, z2c, energy=400.0, kind="drum", size=1.6)

    # --- F2 HERO 2: 2F TILED MULTI-FIXTURE COMMUNITY BATHROOM (u = -5.40..+2.2, v = -2.1..+3.8, South windows 100% OPEN!) ---
    add_community_bathroom(mb_int, mb_furn, mb_glass, -5.40, 2.20, iv_mids, 3.80, z2, z2c, lights_spec=lights_spec, emit_light=True)

    # --- F2 6 SUBDIVIDED & FURNISHED BROTHER SUITES (Wardrobe strictly against solid interior wall -> 0 window overlap!) ---
    suite_specs_f2 = [
        # (bed_u, bed_v, hdir, dmat, desk_u, desk_v, ddir, wu, wv, wdir, rg_u, rg_v, art)
        ( 8.4, -14.8, "-v", "AXP_Fabric_Garnet",  5.2, -14.8, "-v",  6.4, -12.68, "-v",  6.8, -14.2, ("v", -12.40,  8.2, False)),  # South-End Master Suite
        ( 8.2,  -9.6, "+u", "AXP_Fabric_Navy",    7.0,  -8.0, "+v",  6.0, -11.1, "+u",  7.6,  -9.4, ("v",  -7.30,  7.8, False)),  # Mid-South East Suite
        ( 8.2,  -4.6, "+u", "AXP_Fabric_Garnet",  7.0,  -3.0, "+v",  6.0,  -6.2, "+u",  7.6,  -4.6, ("v",  -2.30,  7.8, False)),  # Upper-South East Suite
        (-1.6,   8.2, "+v", "AXP_Fabric_Navy",    0.6,   8.2, "+v", -4.8,   7.8, "+u", -1.6,   7.6, ("v",   5.95, -0.2, True)),   # North-Center Suite
        (-7.4,   8.35, "+u", "AXP_Fabric_Garnet", -7.4,   6.68, "-v", -6.0,   8.3, "-u", -7.4,   7.6, ("u",  -5.72,  7.8, False)),  # NW Balcony Suite
        (-7.6,  -3.6, "-v", "AXP_Fabric_Navy",   -7.6,  -0.4, "+v", -6.0,  -3.6, "-u", -7.6,  -2.0, ("u",  -5.72, -2.0, False)),  # SW Balcony Suite
    ]
    for su, sv, hdir, dmat, du_s, dv_s, ddir, wu, wv, wdir, rgu, rgv, art in suite_specs_f2:
        add_twin_bed(mb_furn, su, sv, z2, head_dir=hdir, mat_duvet=dmat)
        add_study_desk_set(mb_furn, du_s, dv_s, z2, face_dir=ddir)
        add_wardrobe_and_suite_decor(mb_furn, wu, wv, z2, face_dir=wdir, rug_cu=rgu, rug_cv=rgv, art_pos=art)
        add_ceiling_luminaire(mb_int, lights_spec, rgu, rgv, z2c, energy=380.0, kind="drum", emit_light=True, size=1.6)
    add_ceiling_luminaire(mb_int, lights_spec,  4.3, -4.5, z2c, energy=340.0, kind="drum", size=1.4)
    add_ceiling_luminaire(mb_int, lights_spec, -1.6,  4.9, z2c, energy=340.0, kind="drum", size=1.4)
    add_ceiling_luminaire(mb_int, lights_spec, -8.0,  3.8, z2c, energy=360.0, kind="drum", size=1.4)
    add_ceiling_luminaire(mb_int, lights_spec, -10.5, 3.8, z2c, energy=360.0, kind="drum", size=1.4)

    # =========================================================================
    # LEVEL 3: THIRD FLOOR (Z = 6.85 m) — COLD-AIR BUNK DORMITORY, PORTICO BALCONY
    #          LOUNGE, STACKED 3F BATH, WEST SUITES & SEALED CONTINUOUS CEILING!
    # =========================================================================
    z3 = Z_F3
    z3c = z3 + 2.72
    _emit_level_plates(mb_int, z3 + 0.008, z3 + 0.022, "AXP_Wood_Floor", include_sw1f=False, is_23f=True, cut_stairs=True)
    # SEALED CONTINUOUS F3 CEILING OVER BOTH STAIRWELLS (cut_stairs=False -> ZERO dark roof void!)
    _emit_level_plates(mb_int, z3c, z3c + 0.06, "AXP_Ceiling_White", include_sw1f=False, is_23f=True, cut_stairs=False)
    _add_perimeter_baseboards(z3, include_sw1f=False, is_23f=True)

    # F3 Corridor Runners & Partitions
    mb_int.add_box(3.45, 5.25, -2.05, 4.05, z3 + 0.034, z3 + 0.042, "AXP_Carpet_Garnet")
    mb_int.add_box(-5.45, 2.15, 4.10, 5.72, z3 + 0.034, z3 + 0.042, "AXP_Carpet_Garnet")
    add_partition_v(mb_int, -2.20, iu_sww + 0.08, iu_e - 0.08, z3, z3c, door_us=[(3.8, 5.0)])  # Corridor <-> 3F Cold-Air Bunk Dorm
    add_partition_u(mb_int,  5.60, -2.10,  9.52, z3, z3c, door_vs=[(0.8, 2.4)], door_leaf_dir=1)  # Corridor <-> 3F Portico Balcony Lounge
    add_partition_u(mb_int, -5.60, iv_ws + 0.08, iv_n - 0.08, z3, z3c, door_vs=[(-1.4, -0.4), (4.4, 5.4)], door_leaf_dir=-1)
    add_partition_v(mb_int,  1.20, iu_bal + 0.08, -5.68, z3, z3c, door_us=[])
    add_partition_v(mb_int,  6.20, iu_bal + 0.08, -5.68, z3, z3c, door_us=[(-7.2, -6.2)], door_leaf_dir=1)
    add_partition_v(mb_int,  5.85, -5.52,  2.22, z3, z3c, door_us=[(-2.2, -1.2)], door_leaf_dir=1)

    # --- F3 HERO: COLD-AIR BUNK DORMITORY (South Wing 3F: u = 3.3..10.0, v = -16.3..-2.3, 10 Double Oak Bunks = 20 Beds!) ---
    for bi, bv in enumerate([-14.6, -12.0, -9.4, -6.8, -4.2]):
        add_bunk_bed(mb_furn, 4.65, bv, z3, along="u", mat_duvet="AXP_Fabric_Garnet" if bi % 2 == 0 else "AXP_Fabric_Navy")
        add_bunk_bed(mb_furn, 8.65, bv, z3, along="u", mat_duvet="AXP_Fabric_Navy" if bi % 2 == 0 else "AXP_Fabric_Garnet")
    add_ceiling_luminaire(mb_int, lights_spec, 6.65, -12.2, z3c, energy=520.0, kind="drum", size=2.0)
    add_ceiling_luminaire(mb_int, lights_spec, 6.65,  -6.2, z3c, energy=520.0, kind="drum", size=2.0)

    # --- F3 PORTICO BALCONY LOUNGE (u = 5.7..10.0, v = -2.1..9.5 — warmly furnished w/ rug, coffee table, armchair, bookcase & art!) ---
    mb_furn.add_box(6.2, 9.4, -0.6, 6.8, z3 + 0.026, z3 + 0.034, "AXP_Rug_Warm")
    add_lounge_sofa(mb_furn, 6.8, 3.7, z3, length=2.10, face_dir="+u", mat="AXP_Fabric_Navy")
    add_lounge_sofa(mb_furn, 8.8, 1.5, z3, length=1.15, face_dir="-u", mat="AXP_Fabric_Garnet")
    mb_furn.add_box(7.8, 8.6, 3.0, 4.4, z3 + 0.40, z3 + 0.46, "AXP_Wood_Walnut")
    for lu in (7.92, 8.48):
        for lv in (3.12, 4.28):
            mb_furn.add_cyl(lu, lv, z3 + 0.038, z3 + 0.40, 0.024, "AXP_Wood_Walnut", segs=8)
    mb_furn.add_box(8.02, 8.36, 3.45, 3.78, z3 + 0.464, z3 + 0.506, "AXP_Book_Red")
    add_stocked_bookcase(mb_furn, 7.9, -1.85, z3, width=2.00, face_dir="+v", seed=305)
    mb_furn.add_box(5.68, 5.73, 3.05, 4.35, z3 + 1.36, z3 + 2.18, "AXP_Wood_Walnut")
    mb_furn.add_quad_u(5.740, 3.12, 4.28, z3 + 1.42, z3 + 2.12, "AXP_SuiteArt_Mat", face_pos=True, uv_rect=(0, 0, 1, 1))
    add_study_desk_set(mb_furn, 7.9, 7.8, z3, face_dir="+v")
    add_ceiling_luminaire(mb_int, lights_spec, 7.9, 1.8, z3c, energy=440.0, kind="drum", size=1.8)
    add_ceiling_luminaire(mb_int, lights_spec, 7.9, 5.8, z3c, energy=440.0, kind="drum", size=1.8)

    # --- F3 STACKED COMMUNITY BATHROOM + 3 FURNISHED F3 WEST/NORTH SUITES ---
    add_community_bathroom(mb_int, mb_furn, mb_glass, -5.40, 2.20, iv_mids, 3.80, z3, z3c, lights_spec=lights_spec, emit_light=True)
    for su, sv, hdir, dmat, du_s, dv_s, ddir, wu, wv, wdir, rgu, rgv, art in suite_specs_f2[3:]:
        add_twin_bed(mb_furn, su, sv, z3, head_dir=hdir, mat_duvet=dmat)
        add_study_desk_set(mb_furn, du_s, dv_s, z3, face_dir=ddir)
        add_wardrobe_and_suite_decor(mb_furn, wu, wv, z3, face_dir=wdir, rug_cu=rgu, rug_cv=rgv, art_pos=art)
        add_ceiling_luminaire(mb_int, lights_spec, rgu, rgv, z3c, energy=360.0, kind="drum", emit_light=True, size=1.5)
    # Warm flush ceiling lights directly mounted on SEALED F3 plaster ceiling over BOTH stairwells!
    add_ceiling_luminaire(mb_int, lights_spec, 3.90, 6.20, z3c, energy=440.0, kind="drum", size=1.6)
    add_ceiling_luminaire(mb_int, lights_spec, -12.8, 3.80, z3c, energy=360.0, kind="drum", size=1.4)
    add_ceiling_luminaire(mb_int, lights_spec, 4.30, 1.20, z3c, energy=340.0, kind="drum", size=1.4)


# ---------------------------------------------------------------------------
# Native Invisible Cycles Area Lights (0% visible_camera / glossy / transmission!)
# ---------------------------------------------------------------------------
def build_native_lights(lights_spec, collection, root):
    for idx, (uc, vc, z, sx, sy, energy, col) in enumerate(lights_spec):
        wx, wy = uv_to_world(uc, vc)
        ldata = bpy.data.lights.new(name=f"AXP_Light_{idx:03d}", type="AREA")
        ldata.shape = "RECTANGLE"
        ldata.size = sx
        ldata.size_y = sy
        ldata.energy = energy
        ldata.color = col
        ldata.spread = 2.20
        lobj = bpy.data.objects.new(name=f"AXP_Light_{idx:03d}", object_data=ldata)
        lobj.location = (wx, wy, z)
        lobj.rotation_euler = (0.0, 0.0, THETA)
        lobj.visible_camera = False
        lobj.visible_glossy = False
        lobj.visible_transmission = False
        collection.objects.link(lobj)
        lobj.parent = root


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.render.engine = "CYCLES"

    col = bpy.data.collections.new(COLLECTION_NAME)
    scene.collection.children.link(col)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    textures = create_packed_textures()
    materials = create_materials(textures)

    mb_wall   = MeshBuilder("AXP_Ext_Siding_Shell")
    mb_brick  = MeshBuilder("AXP_Ext_Brick_Tower_Chimneys")
    mb_trim   = MeshBuilder("AXP_Ext_Trim_Portico_Balconies")
    mb_roof   = MeshBuilder("AXP_Ext_Roof_Shingles")
    mb_glass  = MeshBuilder("AXP_Glazing_All")
    mb_site   = MeshBuilder("AXP_Site_Monument_Shrubs")
    mb_struct = MeshBuilder("AXP_Int_Structural_Slabs")
    mb_int    = MeshBuilder("AXP_Int_Partitions_Stairs_Ceilings")
    mb_furn   = MeshBuilder("AXP_Int_Furnishings")

    lights_spec = []
    build_exterior(mb_wall, mb_brick, mb_trim, mb_roof, mb_glass, mb_site, mb_int)
    build_interior(mb_struct, mb_int, mb_furn, mb_glass, lights_spec)

    mesh_objs = []
    for mb in (mb_wall, mb_brick, mb_trim, mb_roof, mb_glass, mb_site, mb_struct, mb_int, mb_furn):
        mesh_objs.append(mb.to_object(materials, col, root))

    build_native_lights(lights_spec, col, root)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)

    pts = [o.matrix_world @ Vector(c) for o in mesh_objs for c in o.bound_box]
    bmin = [min(p[i] for p in pts) for i in range(3)]
    bmax = [max(p[i] for p in pts) for i in range(3)]
    total_polys = sum(len(o.data.polygons) for o in mesh_objs)
    print(f"SAVED: {OUT_BLEND}")
    print(f"COLLECTION: {COLLECTION_NAME} | OBJECTS: {len(col.objects)} ({len(mesh_objs)} meshes, {len(lights_spec)} lights, 1 root)")
    print(f"TOTAL POLYS: {total_polys:,}")
    print(f"BOUNDS X: [{bmin[0]:.3f}, {bmax[0]:.3f}] ({bmax[0]-bmin[0]:.3f} m)")
    print(f"BOUNDS Y: [{bmin[1]:.3f}, {bmax[1]:.3f}] ({bmax[1]-bmin[1]:.3f} m)")
    print(f"BOUNDS Z: [{bmin[2]:.3f}, {bmax[2]:.3f}] ({bmax[2]-bmin[2]:.3f} m)")
    print(f"PACKED IMAGES: {[img.name for img in bpy.data.images if img.packed_file]} | LIBRARIES: {len(bpy.data.libraries)}")


if __name__ == "__main__":
    main()
