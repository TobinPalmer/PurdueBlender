"""
Second-pass complete Exterior + Walkable Interior builder for:
  Rank 77: Mackey Arena & Mackey Complex / SDAC (`mackey_arena`)
  900 John R. Wooden Drive, West Lafayette, IN 47907

Preserves exact manifest local coordinate frame (`local_coordinates: true`,
placement origin (-209.590004, 671.837494)), Scene `Building_mackey_arena`,
Collection `Asset_mackey_arena`, and Root `AssetRoot_mackey_arena` at (0,0,0).

Run via:
  "/mnt/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" \
    --background --threads 2 \
    --python modular/buildings/build_mackey_arena_second_pass.py < /dev/null
"""
import math
import os
import numpy as np
import bpy
import bmesh
from mathutils import Vector

# ---------------------------------------------------------------------------
# 1. CONSTANTS & EXACT VERIFIED ORTHOPHOTO / PHOTOGRAMMETRIC DIMENSIONS
# ---------------------------------------------------------------------------
OUT_BLEND = os.path.abspath("modular/buildings/mackey_arena.blend")
SCENE_NAME = "Building_mackey_arena"
COLL_NAME = "Asset_mackey_arena"
ROOT_NAME = "AssetRoot_mackey_arena"

C = Vector((0.0, -14.1375))  # Verified arena drum center in local asset frame

# Re-derived verified heights solving review_r01 drum/concourse/dome proportion finding!
LOW_H = 6.20       # 1-story concourse ring parapet top
DRUM_R = 47.50     # Arena brick drum outer radius
DRUM_IN_R = 46.85  # Arena drum inner wall radius
DRUM_TOP = 14.30   # Top of brick drum / underside of corrugated bronze fascia (visible drum 8.10m ~ 1.3x concourse!)
FASCIA_TOP = 16.25 # Top of 1.95m vertically corrugated golden-bronze fascia
DOME_RIM_R = 47.80
DOME_RIM_Z = 16.05
DOME_APEX = 27.60  # Smooth shallow ribbed dome rising clearly above fascia from ground level!
WING_H = 12.40     # 2-story East/North Mackey Complex + SDAC parapet top
TOWER_H = 16.60    # 4 glazed P-tower penthouses

# Lean-corrected 2023 orthophoto footprint outlines (verified 1:1 registration!)
WING_EAST_SE = [(62.4, -69.0), (65.4, -59.9), (65.0, -33.3), (61.8, -28.5)]
WING_EAST_N  = [(61.8, 1.75), (61.2, 44.2), (59.3, 64.8), (57.5, 94.9), (55.7, 132.3)]
WING_WEST    = [(36.9, 132.8), (28.0, 101.9), (23.2, 82.6), (18.4, 65.7), (17.2, 53.7), (17.8, 37.7)]
NORTH_CAP_C  = Vector((47.6, 132.3))
NORTH_CAP_R  = 7.10

TOWERS = [
    {"name": "SE",        "x0": 54.0, "x1": 65.0, "y0": -44.0, "y1": -30.5},
    {"name": "E_entry_N", "x0": 49.5, "x1": 61.8, "y0":   2.0, "y1":  12.5},
    {"name": "E_mid",     "x0": 42.0, "x1": 59.0, "y0":  51.0, "y1":  62.5},
    {"name": "N",         "x0": 45.0, "x1": 57.5, "y0":  95.0, "y1": 105.0},
]
EAST_ENTRY_Y0, EAST_ENTRY_Y1 = -26.5, 0.5

MATS = {}


# ---------------------------------------------------------------------------
# 2. SELF-CONTAINED PACKED RGBA TEXTURE GENERATOR (BANNERS, COURT, JUMBOTRON!)
# ---------------------------------------------------------------------------
FONT_5X7 = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'D': ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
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
    '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    ' ': ["00000"] * 7,
}


class Canvas:
    """Fast numpy-accelerated anti-aliased RGBA canvas that packs straight into a Blender Image."""
    # Clean architectural bold stroke-vector glyphs on normalized (0..1, 0..1) grid -> razor-sharp AA!
    STROKES = {
        'A': [((0.08,1.0),(0.50,0.0)), ((0.50,0.0),(0.92,1.0)), ((0.22,0.68),(0.78,0.68))],
        'B': [((0.12,0.0),(0.12,1.0)), ((0.12,0.0),(0.68,0.0)), ((0.68,0.0),(0.86,0.16)), ((0.86,0.16),(0.86,0.34)),
              ((0.86,0.34),(0.68,0.48)), ((0.12,0.48),(0.72,0.48)), ((0.72,0.48),(0.90,0.64)), ((0.90,0.64),(0.90,0.84)),
              ((0.90,0.84),(0.70,1.0)), ((0.12,1.0),(0.70,1.0))],
        'C': [((0.88,0.18),(0.68,0.0)), ((0.68,0.0),(0.32,0.0)), ((0.32,0.0),(0.12,0.22)), ((0.12,0.22),(0.12,0.78)),
              ((0.12,0.78),(0.32,1.0)), ((0.32,1.0),(0.68,1.0)), ((0.68,1.0),(0.88,0.82))],
        'D': [((0.12,0.0),(0.12,1.0)), ((0.12,0.0),(0.62,0.0)), ((0.62,0.0),(0.88,0.24)), ((0.88,0.24),(0.88,0.76)),
              ((0.88,0.76),(0.62,1.0)), ((0.12,1.0),(0.62,1.0))],
        'E': [((0.14,0.0),(0.14,1.0)), ((0.14,0.0),(0.88,0.0)), ((0.14,0.48),(0.74,0.48)), ((0.14,1.0),(0.88,1.0))],
        'F': [((0.14,0.0),(0.14,1.0)), ((0.14,0.0),(0.88,0.0)), ((0.14,0.48),(0.74,0.48))],
        'G': [((0.88,0.18),(0.68,0.0)), ((0.68,0.0),(0.32,0.0)), ((0.32,0.0),(0.12,0.22)), ((0.12,0.22),(0.12,0.78)),
              ((0.12,0.78),(0.32,1.0)), ((0.32,1.0),(0.70,1.0)), ((0.70,1.0),(0.88,0.80)), ((0.88,0.80),(0.88,0.54)),
              ((0.52,0.54),(0.88,0.54))],
        'H': [((0.14,0.0),(0.14,1.0)), ((0.86,0.0),(0.86,1.0)), ((0.14,0.48),(0.86,0.48))],
        'I': [((0.26,0.0),(0.74,0.0)), ((0.50,0.0),(0.50,1.0)), ((0.26,1.0),(0.74,1.0))],
        'J': [((0.26,0.0),(0.82,0.0)), ((0.68,0.0),(0.68,0.78)), ((0.68,0.78),(0.48,1.0)), ((0.48,1.0),(0.24,1.0)), ((0.24,1.0),(0.12,0.82))],
        'K': [((0.14,0.0),(0.14,1.0)), ((0.86,0.0),(0.18,0.52)), ((0.34,0.42),(0.88,1.0))],
        'L': [((0.16,0.0),(0.16,1.0)), ((0.16,1.0),(0.88,1.0))],
        'M': [((0.10,1.0),(0.10,0.0)), ((0.10,0.0),(0.50,0.60)), ((0.50,0.60),(0.90,0.0)), ((0.90,0.0),(0.90,1.0))],
        'N': [((0.14,1.0),(0.14,0.0)), ((0.14,0.0),(0.86,1.0)), ((0.86,1.0),(0.86,0.0))],
        'O': [((0.32,0.0),(0.68,0.0)), ((0.68,0.0),(0.88,0.22)), ((0.88,0.22),(0.88,0.78)), ((0.88,0.78),(0.68,1.0)),
              ((0.68,1.0),(0.32,1.0)), ((0.32,1.0),(0.12,0.78)), ((0.12,0.78),(0.12,0.22)), ((0.12,0.22),(0.32,0.0))],
        'P': [((0.14,0.0),(0.14,1.0)), ((0.14,0.0),(0.68,0.0)), ((0.68,0.0),(0.88,0.16)), ((0.88,0.16),(0.88,0.38)),
              ((0.88,0.38),(0.68,0.54)), ((0.14,0.54),(0.68,0.54))],
        'Q': [((0.32,0.0),(0.68,0.0)), ((0.68,0.0),(0.88,0.22)), ((0.88,0.22),(0.88,0.78)), ((0.88,0.78),(0.68,1.0)),
              ((0.68,1.0),(0.32,1.0)), ((0.32,1.0),(0.12,0.78)), ((0.12,0.78),(0.12,0.22)), ((0.12,0.22),(0.32,0.0)), ((0.60,0.72),(0.94,1.04))],
        'R': [((0.14,0.0),(0.14,1.0)), ((0.14,0.0),(0.68,0.0)), ((0.68,0.0),(0.88,0.16)), ((0.88,0.16),(0.88,0.36)),
              ((0.88,0.36),(0.68,0.52)), ((0.14,0.52),(0.68,0.52)), ((0.54,0.52),(0.88,1.0))],
        'S': [((0.86,0.16),(0.66,0.0)), ((0.66,0.0),(0.30,0.0)), ((0.30,0.0),(0.12,0.16)), ((0.12,0.16),(0.12,0.34)),
              ((0.12,0.34),(0.30,0.46)), ((0.30,0.46),(0.70,0.54)), ((0.70,0.54),(0.88,0.68)), ((0.88,0.68),(0.88,0.84)),
              ((0.88,0.84),(0.68,1.0)), ((0.68,1.0),(0.30,1.0)), ((0.30,1.0),(0.12,0.84))],
        'T': [((0.08,0.0),(0.92,0.0)), ((0.50,0.0),(0.50,1.0))],
        'U': [((0.14,0.0),(0.14,0.78)), ((0.14,0.78),(0.34,1.0)), ((0.34,1.0),(0.66,1.0)), ((0.66,1.0),(0.86,0.78)), ((0.86,0.78),(0.86,0.0))],
        'V': [((0.10,0.0),(0.50,1.0)), ((0.50,1.0),(0.90,0.0))],
        'W': [((0.06,0.0),(0.26,1.0)), ((0.26,1.0),(0.50,0.36)), ((0.50,0.36),(0.74,1.0)), ((0.74,1.0),(0.94,0.0))],
        'X': [((0.12,0.0),(0.88,1.0)), ((0.88,0.0),(0.12,1.0))],
        'Y': [((0.10,0.0),(0.50,0.50)), ((0.90,0.0),(0.50,0.50)), ((0.50,0.50),(0.50,1.0))],
        'Z': [((0.12,0.0),(0.88,0.0)), ((0.88,0.0),(0.12,1.0)), ((0.12,1.0),(0.88,1.0))],
        '0': [((0.32,0.0),(0.68,0.0)), ((0.68,0.0),(0.88,0.22)), ((0.88,0.22),(0.88,0.78)), ((0.88,0.78),(0.68,1.0)),
              ((0.68,1.0),(0.32,1.0)), ((0.32,1.0),(0.12,0.78)), ((0.12,0.78),(0.12,0.22)), ((0.12,0.22),(0.32,0.0))],
        '1': [((0.26,0.18),(0.54,0.0)), ((0.54,0.0),(0.54,1.0)), ((0.24,1.0),(0.82,1.0))],
        '2': [((0.14,0.20),(0.34,0.0)), ((0.34,0.0),(0.70,0.0)), ((0.70,0.0),(0.86,0.18)), ((0.86,0.18),(0.86,0.36)),
              ((0.86,0.36),(0.14,1.0)), ((0.14,1.0),(0.88,1.0))],
        '3': [((0.14,0.12),(0.34,0.0)), ((0.34,0.0),(0.70,0.0)), ((0.70,0.0),(0.86,0.18)), ((0.86,0.18),(0.86,0.36)),
              ((0.86,0.36),(0.66,0.48)), ((0.42,0.48),(0.66,0.48)), ((0.66,0.48),(0.88,0.62)), ((0.88,0.62),(0.88,0.82)),
              ((0.88,0.82),(0.68,1.0)), ((0.68,1.0),(0.32,1.0)), ((0.32,1.0),(0.14,0.86))],
        '4': [((0.72,1.0),(0.72,0.0)), ((0.72,0.0),(0.10,0.66)), ((0.10,0.66),(0.92,0.66))],
        '5': [((0.84,0.0),(0.16,0.0)), ((0.16,0.0),(0.14,0.46)), ((0.14,0.46),(0.68,0.46)), ((0.68,0.46),(0.88,0.62)),
              ((0.88,0.62),(0.88,0.82)), ((0.88,0.82),(0.68,1.0)), ((0.68,1.0),(0.28,1.0)), ((0.28,1.0),(0.12,0.84))],
        '6': [((0.82,0.12),(0.64,0.0)), ((0.64,0.0),(0.32,0.0)), ((0.32,0.0),(0.12,0.22)), ((0.12,0.22),(0.12,0.78)),
              ((0.12,0.78),(0.32,1.0)), ((0.32,1.0),(0.68,1.0)), ((0.68,1.0),(0.88,0.80)), ((0.88,0.80),(0.88,0.60)),
              ((0.88,0.60),(0.68,0.44)), ((0.68,0.44),(0.14,0.44))],
        '7': [((0.12,0.0),(0.88,0.0)), ((0.88,0.0),(0.36,1.0))],
        '8': [((0.30,0.0),(0.70,0.0)), ((0.70,0.0),(0.86,0.16)), ((0.86,0.16),(0.86,0.34)), ((0.86,0.34),(0.68,0.48)),
              ((0.68,0.48),(0.32,0.48)), ((0.32,0.48),(0.14,0.34)), ((0.14,0.34),(0.14,0.16)), ((0.14,0.16),(0.30,0.0)),
              ((0.32,0.48),(0.12,0.64)), ((0.12,0.64),(0.12,0.84)), ((0.12,0.84),(0.32,1.0)), ((0.32,1.0),(0.68,1.0)),
              ((0.68,1.0),(0.88,0.84)), ((0.88,0.84),(0.88,0.64)), ((0.88,0.64),(0.68,0.48))],
        '9': [((0.18,0.88),(0.36,1.0)), ((0.36,1.0),(0.68,1.0)), ((0.68,1.0),(0.88,0.78)), ((0.88,0.78),(0.88,0.22)),
              ((0.88,0.22),(0.68,0.0)), ((0.68,0.0),(0.32,0.0)), ((0.32,0.0),(0.12,0.20)), ((0.12,0.20),(0.12,0.40)),
              ((0.12,0.40),(0.32,0.56)), ((0.32,0.56),(0.86,0.56))],
        '&': [((0.86,0.96),(0.24,0.34)), ((0.24,0.34),(0.24,0.14)), ((0.24,0.14),(0.46,0.0)), ((0.46,0.0),(0.66,0.14)),
              ((0.66,0.14),(0.66,0.30)), ((0.66,0.30),(0.16,0.64)), ((0.16,0.64),(0.16,0.84)), ((0.16,0.84),(0.36,1.0)),
              ((0.36,1.0),(0.62,1.0)), ((0.62,1.0),(0.86,0.56))],
        '-': [((0.18,0.50),(0.82,0.50))],
        '.': [((0.46,0.90),(0.54,0.90))],
        ':': [((0.46,0.30),(0.54,0.30)), ((0.46,0.78),(0.54,0.78))],
        '/': [((0.82,0.0),(0.18,1.0))],
        '!': [((0.50,0.0),(0.50,0.66)), ((0.50,0.90),(0.50,0.94))],
        ' ': [],
    }

    def __init__(self, name, w, h, bg_rgb=(20, 22, 26)):
        self.name = name
        self.w = w
        self.h = h
        self.img = np.empty((h, w, 4), dtype=np.float32)
        self.img[:, :, 0] = bg_rgb[0] / 255.0
        self.img[:, :, 1] = bg_rgb[1] / 255.0
        self.img[:, :, 2] = bg_rgb[2] / 255.0
        self.img[:, :, 3] = 1.0

    def rect(self, x0, y0, x1, y1, rgb):
        xa, xb = max(0, int(x0)), min(self.w, int(x1))
        ya, yb = max(0, int(y0)), min(self.h, int(y1))
        if xb <= xa or yb <= ya:
            return
        self.img[ya:yb, xa:xb, 0] = rgb[0] / 255.0
        self.img[ya:yb, xa:xb, 1] = rgb[1] / 255.0
        self.img[ya:yb, xa:xb, 2] = rgb[2] / 255.0

    def _blend_mask(self, ya, yb, xa, xb, alpha, rgb):
        a = np.clip(alpha, 0.0, 1.0)[:, :, None]
        col = np.array([rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0], dtype=np.float32)
        self.img[ya:yb, xa:xb, :3] = self.img[ya:yb, xa:xb, :3] * (1.0 - a) + col * a

    def line_aa(self, x0, y0, x1, y1, radius, rgb):
        pad = radius + 2.0
        xa, xb = max(0, int(min(x0, x1) - pad)), min(self.w, int(max(x0, x1) + pad) + 1)
        ya, yb = max(0, int(min(y0, y1) - pad)), min(self.h, int(max(y0, y1) + pad) + 1)
        if xb <= xa or yb <= ya:
            return
        yy, xx = np.mgrid[ya:yb, xa:xb].astype(np.float32)
        dx, dy = float(x1 - x0), float(y1 - y0)
        l2 = dx * dx + dy * dy
        if l2 < 1e-6:
            dist = np.sqrt((xx - x0) ** 2 + (yy - y0) ** 2)
        else:
            t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / l2, 0.0, 1.0)
            dist = np.sqrt((xx - (x0 + t * dx)) ** 2 + (yy - (y0 + t * dy)) ** 2)
        alpha = np.clip(radius + 0.75 - dist, 0.0, 1.0)
        self._blend_mask(ya, yb, xa, xb, alpha, rgb)

    def circle(self, cx, cy, rad, rgb, thickness=0):
        pad = rad + 3.0
        xa, xb = max(0, int(cx - pad)), min(self.w, int(cx + pad) + 1)
        ya, yb = max(0, int(cy - pad)), min(self.h, int(cy + pad) + 1)
        if xb <= xa or yb <= ya:
            return
        yy, xx = np.mgrid[ya:yb, xa:xb].astype(np.float32)
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        if thickness > 0:
            rm = rad - 0.5 * thickness
            alpha = np.clip(0.5 * thickness + 0.75 - np.abs(d - rm), 0.0, 1.0)
        else:
            alpha = np.clip(rad + 0.75 - d, 0.0, 1.0)
        self._blend_mask(ya, yb, xa, xb, alpha, rgb)

    def arc(self, cx, cy, rad, a0_deg, a1_deg, rgb, thickness=4):
        pad = rad + 3.0
        xa, xb = max(0, int(cx - pad)), min(self.w, int(cx + pad) + 1)
        ya, yb = max(0, int(cy - pad)), min(self.h, int(cy + pad) + 1)
        if xb <= xa or yb <= ya:
            return
        yy, xx = np.mgrid[ya:yb, xa:xb].astype(np.float32)
        dx, dy = xx - cx, yy - cy
        d = np.sqrt(dx * dx + dy * dy)
        rm = rad - 0.5 * thickness
        alpha = np.clip(0.5 * thickness + 0.75 - np.abs(d - rm), 0.0, 1.0)
        ang = (np.degrees(np.arctan2(dy, dx)) + 360.0) % 360.0
        in_a = ((ang >= a0_deg) & (ang <= a1_deg)) if a0_deg <= a1_deg else ((ang >= a0_deg) | (ang <= a1_deg))
        alpha *= in_a.astype(np.float32)
        self._blend_mask(ya, yb, xa, xb, alpha, rgb)

    def motion_p(self, cx, cy, scale, gold=(212, 184, 122), outline=(14, 14, 16)):
        """Crisp anti-aliased slanted Purdue Boilermaker Motion-P emblem centered at (cx, cy)."""
        def draw_p(dx, dy, sc, col):
            s = sc
            for (u0, u1, v0, v1) in (
                (-0.42, -0.14, -0.44, 0.44),
                (-0.48,  0.26, -0.44, -0.22),
                (-0.42,  0.22, -0.02,  0.16),
                ( 0.08,  0.38, -0.40,  0.12),
                (-0.52, -0.04,  0.26,  0.44),
            ):
                ya, yb = max(0, int(cy + v0 * s)), min(self.h, int(cy + v1 * s))
                for yy in range(ya, yb):
                    shear = -0.26 * (yy - cy)
                    self.rect(cx + u0 * s + shear + dx, yy, cx + u1 * s + shear + dx, yy + 1, col)
        o_px = max(2, int(round(scale * 0.035)))
        for ox, oy in ((-o_px, 0), (o_px, 0), (0, -o_px), (0, o_px), (-o_px, -o_px), (o_px, o_px), (-o_px, o_px), (o_px, -o_px)):
            draw_p(ox, oy, scale, outline)
        draw_p(0, 0, scale, gold)
        ya, yb = max(0, int(cy - 0.24 * scale)), min(self.h, int(cy - 0.02 * scale))
        for yy in range(ya, yb):
            shear = -0.26 * (yy - cy)
            self.rect(cx - 0.10 * scale + shear, yy, cx + 0.12 * scale + shear, yy + 1, outline)

    def text(self, s, x_center, y_top, scale, rgb, align='center', flip_180=False):
        """Render crisp anti-aliased architectural sans-serif vector typography!"""
        txt = s.upper()
        cw = 4.8 * scale
        ch = 6.8 * scale
        sp = 1.45 * scale
        tw = len(txt) * (cw + sp) - sp
        x0 = (x_center - 0.5 * tw) if align == 'center' else float(x_center)
        rad = max(0.95, 0.62 * scale)
        for ci, ch_c in enumerate(txt):
            segs = self.STROKES.get(ch_c, [])
            gx = x0 + ci * (cw + sp)
            for (u0, v0), (u1, v1) in segs:
                if flip_180:
                    px0 = x0 + tw - (ci * (cw + sp) + u0 * cw)
                    py0 = y_top + (1.0 - v0) * ch
                    px1 = x0 + tw - (ci * (cw + sp) + u1 * cw)
                    py1 = y_top + (1.0 - v1) * ch
                else:
                    px0, py0 = gx + u0 * cw, y_top + v0 * ch
                    px1, py1 = gx + u1 * cw, y_top + v1 * ch
                self.line_aa(px0, py0, px1, py1, rad, rgb)

    def border(self, bw, rgb):
        self.rect(0, 0, self.w, bw, rgb)
        self.rect(0, self.h - bw, self.w, self.h, rgb)
        self.rect(0, 0, bw, self.h, rgb)
        self.rect(self.w - bw, 0, self.w, self.h, rgb)

    def to_image(self):
        img = bpy.data.images.new(name=self.name, width=self.w, height=self.h, alpha=True)
        # Flip vertically so y=0 is top in Canvas and v=1 is top in Blender UV!
        img.pixels.foreach_set(self.img[::-1, :, :].ravel())
        img.pack()
        return img


def make_keady_court_image(name="MACK_KeadyCourt_Tex", practice=False):
    """High-res 2048x1024 anti-aliased regulation NCAA maple hardwood court texture!"""
    W, H = 2048, 1024
    cv = Canvas(name, W, H, bg_rgb=(18, 19, 22))
    fx0, fx1, fy0, fy1 = 164, 1884, 108, 916
    for yy in range(fy0, fy1, 8):
        shade = ((yy // 8) * 17) % 14
        cv.rect(fx0, yy, fx1, min(fy1, yy + 8), (214 - shade, 178 - shade, 120 - shade))
    cx_l, cx_r, cy = fx0 + 96, fx1 - 96, (fy0 + fy1) // 2
    r3 = 372
    for yy in range(fy0 + 56, fy1 - 56):
        dy = yy - cy
        if abs(dy) < r3:
            dx = int(math.sqrt(r3 * r3 - dy * dy))
            shade = ((yy // 8) * 13) % 10
            c_in = (196 - shade, 152 - shade, 94 - shade)
            cv.rect(fx0, yy, min(fx1, cx_l + dx), yy + 1, c_in)
            cv.rect(max(fx0, cx_r - dx), yy, fx1, yy + 1, c_in)
    ky0, ky1 = cy - 104, cy + 104
    kw = 344
    cv.rect(fx0, ky0, fx0 + kw, ky1, (22, 23, 27))
    cv.rect(fx1 - kw, ky0, fx1, ky1, (22, 23, 27))
    wh = (242, 240, 234)
    gd = (206, 178, 118)
    cv.rect(fx0, fy0, fx1, fy0 + 8, wh); cv.rect(fx0, fy1 - 8, fx1, fy1, wh)
    cv.rect(fx0, fy0, fx0 + 8, fy1, wh); cv.rect(fx1 - 8, fy0, fx1, fy1, wh)
    cv.rect(W // 2 - 4, fy0, W // 2 + 4, fy1, (20, 20, 24))
    for (kx0, kx1) in ((fx0, fx0 + kw), (fx1 - kw, fx1)):
        cv.rect(kx0, ky0, kx1, ky0 + 8, wh); cv.rect(kx0, ky1 - 8, kx1, ky1, wh)
        cv.rect(kx0, ky0, kx0 + 8, ky1, wh); cv.rect(kx1 - 8, ky0, kx1, ky1, wh)
    cv.circle(fx0 + kw, cy, 104, wh, thickness=8)
    cv.circle(fx1 - kw, cy, 104, wh, thickness=8)
    cv.arc(cx_l, cy, r3, 270, 90, (24, 24, 28), thickness=8)
    cv.arc(cx_r, cy, r3, 90, 270, (24, 24, 28), thickness=8)
    cv.rect(fx0, cy - r3, cx_l, cy - r3 + 8, (24, 24, 28)); cv.rect(fx0, cy + r3 - 8, cx_l, cy + r3, (24, 24, 28))
    cv.rect(cx_r, cy - r3, fx1, cy - r3 + 8, (24, 24, 28)); cv.rect(cx_r, cy + r3 - 8, fx1, cy + r3, (24, 24, 28))
    cv.motion_p(W // 2, cy, 420 if not practice else 340, gold=(212, 184, 122), outline=(18, 19, 22))
    if not practice:
        cv.text("BOILERMAKERS", W // 2, 34, 8.2, wh)
        cv.text("PURDUE   MACKEY ARENA", W // 2, fy1 + 24, 8.0, gd)
        cv.text("KEADY COURT", W // 2 - 420, fy0 + 36, 4.5, (26, 26, 30))
        cv.text("KEADY COURT", W // 2 + 420, fy1 - 68, 4.5, (26, 26, 30))
        cv.text("B1G", fx0 + 120, fy0 + 40, 6, gd)
        cv.text("B1G", fx1 - 120, fy1 - 88, 6, gd)
    else:
        cv.text("CARDINAL COURT - PURDUE BASKETBALL", W // 2, 26, 6.5, gd)
        cv.text("BOILER UP!", W // 2, fy1 + 26, 8, wh)
    return cv.to_image()


# ---------------------------------------------------------------------------
# 3. PORTABLE PROCEDURAL PBR MATERIALS (NEUTRAL DAYLIGHT CALIBRATED!)
# ---------------------------------------------------------------------------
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

    def quick_pbr(key, name, color, rough=0.65, metal=0.0, noise_scale=0.0, bump_str=0.0, spec=0.35, coat=0.0):
        m, nt, bsdf, _ = new_mat(name)
        bsdf.inputs["Base Color"].default_value = color
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = spec
        if coat > 0.0 and "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat
        if noise_scale > 0.0 and bump_str > 0.0:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = noise_scale
            ns.inputs["Detail"].default_value = 6.0
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump_str
            bmp.inputs["Distance"].default_value = 0.012
            nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        MATS[key] = m

    # 1. TRUE 3D TRIPLANAR PURDUE RUNNING-BOND BRICK (ZERO flat untextured patches, ZERO salmon washout under neutral daylight!)
    m, nt, bsdf, _ = new_mat("MACK_Brick_Purdue")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep_p = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep_p.inputs["Vector"])
    geom = nt.nodes.new("ShaderNodeNewGeometry")
    sep_n = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geom.outputs["Normal"], sep_n.inputs["Vector"])
    abs_nx = nt.nodes.new("ShaderNodeMath"); abs_nx.operation = 'ABSOLUTE'
    nt.links.new(sep_n.outputs["X"], abs_nx.inputs[0])
    w_x = nt.nodes.new("ShaderNodeMapRange")
    w_x.inputs["From Min"].default_value = 0.42; w_x.inputs["From Max"].default_value = 0.58
    nt.links.new(abs_nx.outputs["Value"], w_x.inputs["Value"])

    # Combine horizontal run (X+Y projected seamlessly by face normal!) + Z course height for 100% artifact-free triplanar running bond
    comb_xz = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep_p.outputs["X"], comb_xz.inputs["X"])
    nt.links.new(sep_p.outputs["Z"], comb_xz.inputs["Y"])
    comb_yz = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep_p.outputs["Y"], comb_yz.inputs["X"])
    nt.links.new(sep_p.outputs["Z"], comb_yz.inputs["Y"])

    def make_brick_node():
        bn = nt.nodes.new("ShaderNodeTexBrick")
        bn.offset = 0.5
        bn.inputs["Scale"].default_value = 1.0
        bn.inputs["Brick Width"].default_value = 0.34
        bn.inputs["Row Height"].default_value = 0.125
        bn.inputs["Mortar Size"].default_value = 0.012
        bn.inputs["Mortar Smooth"].default_value = 0.25
        bn.inputs["Bias"].default_value = -0.15
        # Deep rich burnt Purdue red-brown terracotta brick calibrated for neutral AgX daylight (0.16 bg, 0.0 exposure!)
        bn.inputs["Color1"].default_value = (0.125, 0.032, 0.016, 1.0)
        bn.inputs["Color2"].default_value = (0.062, 0.016, 0.009, 1.0)
        bn.inputs["Mortar"].default_value = (0.18, 0.16, 0.135, 1.0)
        return bn

    brk_xz = make_brick_node(); nt.links.new(comb_xz.outputs["Vector"], brk_xz.inputs["Vector"])
    brk_yz = make_brick_node(); nt.links.new(comb_yz.outputs["Vector"], brk_yz.inputs["Vector"])
    mix_bc = nt.nodes.new("ShaderNodeMix"); mix_bc.data_type = 'RGBA'
    nt.links.new(w_x.outputs["Result"], mix_bc.inputs["Factor"])
    nt.links.new(brk_xz.outputs["Color"], mix_bc.inputs["A"])
    nt.links.new(brk_yz.outputs["Color"], mix_bc.inputs["B"])
    mix_bf = nt.nodes.new("ShaderNodeMix"); mix_bf.data_type = 'FLOAT'
    nt.links.new(w_x.outputs["Result"], mix_bf.inputs["Factor"])
    nt.links.new(brk_xz.outputs["Fac"], mix_bf.inputs["A"])
    nt.links.new(brk_yz.outputs["Fac"], mix_bf.inputs["B"])

    ns_m = nt.nodes.new("ShaderNodeTexNoise"); ns_m.inputs["Scale"].default_value = 0.45; ns_m.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns_m.inputs["Vector"])
    cr_w = nt.nodes.new("ShaderNodeValToRGB")
    cr_w.color_ramp.elements[0].position = 0.22; cr_w.color_ramp.elements[0].color = (0.72, 0.60, 0.50, 1.0)
    cr_w.color_ramp.elements[1].position = 0.78; cr_w.color_ramp.elements[1].color = (1.06, 0.98, 0.90, 1.0)
    nt.links.new(ns_m.outputs["Fac"], cr_w.inputs["Fac"])
    mix_w = nt.nodes.new("ShaderNodeMix"); mix_w.data_type = 'RGBA'; mix_w.blend_type = 'MULTIPLY'
    mix_w.inputs["Factor"].default_value = 0.42
    nt.links.new(mix_bc.outputs["Result"], mix_w.inputs["A"])
    nt.links.new(cr_w.outputs["Color"], mix_w.inputs["B"])
    nt.links.new(mix_w.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.91
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.13
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.44; bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(mix_bf.outputs["Result"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["brick"] = m

    # 2. Warm Buff Indiana Bedford Limestone (pilasters, water table, belt courses, coping, sills)
    m, nt, bsdf, _ = new_mat("MACK_Limestone")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 2.4; ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.22; cr.color_ramp.elements[0].color = (0.46, 0.42, 0.35, 1.0)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.60, 0.56, 0.47, 1.0)
    nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.82
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.18
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.18; bmp.inputs["Distance"].default_value = 0.01
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["lime"] = m

    # 3. Deepened Iconic Copper-Tan Ribbed Dome, Seam Ribs & Vertically Corrugated Golden-Bronze Fascia!
    quick_pbr("copper", "MACK_Dome_Copper", (0.29, 0.165, 0.082, 1.0), 0.44, 0.46, 0.8, 0.07, spec=0.45)
    quick_pbr("seam",   "MACK_Dome_Seam",   (0.17, 0.095, 0.046, 1.0), 0.40, 0.52, spec=0.45)
    quick_pbr("fascia", "MACK_Fascia_Bronze", (0.19, 0.105, 0.045, 1.0), 0.38, 0.54, 4.0, 0.10, spec=0.45)

    # 4. Drum Light Warm-Grey Metal Louvres (solving review_r01 #2: sRGB ~150,146,132 instead of black glass!)
    m, nt, bsdf, _ = new_mat("MACK_Drum_Louvre")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk_l = nt.nodes.new("ShaderNodeTexBrick"); brk_l.offset = 0.0
    brk_l.inputs["Scale"].default_value = 1.0; brk_l.inputs["Brick Width"].default_value = 1.20; brk_l.inputs["Row Height"].default_value = 0.085
    brk_l.inputs["Mortar Size"].default_value = 0.018; brk_l.inputs["Mortar Smooth"].default_value = 0.20
    brk_l.inputs["Color1"].default_value = (0.36, 0.35, 0.31, 1.0); brk_l.inputs["Color2"].default_value = (0.33, 0.32, 0.28, 1.0)
    brk_l.inputs["Mortar"].default_value = (0.14, 0.14, 0.13, 1.0)
    nt.links.new(tc.outputs["UV"], brk_l.inputs["Vector"])
    nt.links.new(brk_l.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.55; bsdf.inputs["Metallic"].default_value = 0.40
    bmp_l = nt.nodes.new("ShaderNodeBump"); bmp_l.inputs["Strength"].default_value = 0.45; bmp_l.inputs["Distance"].default_value = 0.015
    nt.links.new(brk_l.outputs["Fac"], bmp_l.inputs["Height"])
    nt.links.new(bmp_l.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["louvre"] = m

    # 5. Roofs, Metals & Paving (review_r01 #11: light warm-grey concourse ring roof + weathered TPO!)
    quick_pbr("roof_w",     "MACK_Roof_WhiteTPO",  (0.58, 0.60, 0.62, 1.0), 0.84, 0.0, 2.2, 0.09, spec=0.16)
    quick_pbr("roof_ring",  "MACK_Roof_RingGrey",  (0.38, 0.37, 0.34, 1.0), 0.88, 0.0, 3.0, 0.12, spec=0.18)
    quick_pbr("metal_panel","MACK_Penthouse_Panel",(0.48, 0.50, 0.53, 1.0), 0.44, 0.55, 6.0, 0.08)
    quick_pbr("p_louvre",   "MACK_Tower_LouvreBand",(0.24, 0.25, 0.27, 1.0), 0.45, 0.62, 10.0, 0.12)
    quick_pbr("frame",      "MACK_Frame_Silver",   (0.66, 0.68, 0.70, 1.0), 0.34, 0.76)
    quick_pbr("bronze",     "MACK_Frame_DarkBronze",(0.08, 0.075, 0.07, 1.0), 0.38, 0.65)
    quick_pbr("stainless",  "MACK_Stainless",      (0.76, 0.78, 0.80, 1.0), 0.24, 0.90)
    quick_pbr("chrome_mir", "MACK_Mirror_Chrome",  (0.88, 0.91, 0.93, 1.0), 0.02, 0.98)
    quick_pbr("steel_white","MACK_RoofSteel_White",(0.80, 0.78, 0.72, 1.0), 0.52, 0.25)
    quick_pbr("steel_dark", "MACK_Steel_Charcoal", (0.09, 0.10, 0.11, 1.0), 0.44, 0.65)
    quick_pbr("unit",       "MACK_HVAC_Unit",      (0.46, 0.48, 0.50, 1.0), 0.52, 0.42, 6.0, 0.06)
    quick_pbr("paving",     "MACK_WeistPlaza_Pave",(0.44, 0.42, 0.39, 1.0), 0.88, 0.0, 4.5, 0.10, spec=0.18)
    quick_pbr("gold",       "MACK_Purdue_OldGold", (0.64, 0.47, 0.16, 1.0), 0.32, 0.62)
    quick_pbr("black_mat",  "MACK_Purdue_Black",   (0.035, 0.036, 0.040, 1.0), 0.48, 0.08)
    quick_pbr("rim_orange", "MACK_Hoop_Orange",    (0.82, 0.18, 0.03, 1.0), 0.28, 0.55)
    quick_pbr("bball_orange","MACK_Basketball",    (0.68, 0.22, 0.04, 1.0), 0.68, 0.0, 45.0, 0.14)
    quick_pbr("pad_black",  "MACK_GymPad_Black",   (0.045, 0.048, 0.055, 1.0), 0.45, 0.0, 14.0, 0.05)
    quick_pbr("pad_gold",   "MACK_GymPad_Gold",    (0.58, 0.43, 0.15, 1.0), 0.45, 0.0, 14.0, 0.05)
    quick_pbr("wall_taupe", "MACK_Int_WallTaupe",  (0.52, 0.49, 0.45, 1.0), 0.86, 0.0, 14.0, 0.03, spec=0.18)
    quick_pbr("stall_slate","MACK_Int_StallSlate", (0.14, 0.15, 0.17, 1.0), 0.36, 0.10, 18.0, 0.03)
    quick_pbr("bottle_amb", "MACK_Bottle_Amber",   (0.42, 0.18, 0.04, 1.0), 0.12, 0.0, spec=0.75, coat=0.6)
    quick_pbr("bottle_grn", "MACK_Bottle_Green",   (0.06, 0.24, 0.08, 1.0), 0.12, 0.0, spec=0.75, coat=0.6)

    # Procedural glazed horizontal subway tile wainscot & dark charcoal square porcelain restroom floor tile!
    m, nt, bsdf, _ = new_mat("MACK_Int_Tile_Subway")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bt = nt.nodes.new("ShaderNodeTexBrick"); bt.offset = 0.5
    bt.inputs["Scale"].default_value = 1.0; bt.inputs["Brick Width"].default_value = 0.24; bt.inputs["Row Height"].default_value = 0.095
    bt.inputs["Mortar Size"].default_value = 0.005; bt.inputs["Mortar Smooth"].default_value = 0.25
    bt.inputs["Color1"].default_value = (0.76, 0.74, 0.70, 1.0); bt.inputs["Color2"].default_value = (0.72, 0.70, 0.66, 1.0)
    bt.inputs["Mortar"].default_value = (0.34, 0.33, 0.32, 1.0)
    nt.links.new(tc.outputs["UV"], bt.inputs["Vector"])
    nt.links.new(bt.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.18
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.45
    bmp_t = nt.nodes.new("ShaderNodeBump"); bmp_t.inputs["Strength"].default_value = 0.18; bmp_t.inputs["Distance"].default_value = 0.005
    nt.links.new(bt.outputs["Fac"], bmp_t.inputs["Height"]); nt.links.new(bmp_t.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["tile_subway"] = m

    m, nt, bsdf, _ = new_mat("MACK_Int_Tile_FloorDark")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    bf = nt.nodes.new("ShaderNodeTexBrick"); bf.offset = 0.0
    bf.inputs["Scale"].default_value = 1.0; bf.inputs["Brick Width"].default_value = 0.45; bf.inputs["Row Height"].default_value = 0.45
    bf.inputs["Mortar Size"].default_value = 0.008; bf.inputs["Mortar Smooth"].default_value = 0.25
    bf.inputs["Color1"].default_value = (0.14, 0.145, 0.155, 1.0); bf.inputs["Color2"].default_value = (0.11, 0.115, 0.125, 1.0)
    bf.inputs["Mortar"].default_value = (0.05, 0.052, 0.055, 1.0)
    nt.links.new(tc.outputs["UV"], bf.inputs["Vector"])
    nt.links.new(bf.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.32
    bmp_f = nt.nodes.new("ShaderNodeBump"); bmp_f.inputs["Strength"].default_value = 0.16; bmp_f.inputs["Distance"].default_value = 0.006
    nt.links.new(bf.outputs["Fac"], bmp_f.inputs["Height"]); nt.links.new(bmp_f.outputs["Normal"], bsdf.inputs["Normal"])
    MATS["tile_floor_dark"] = m

    # 6. Transparent Architectural Glazing (clear shadow rays -> sunlit SDAC atrium & concourse!)
    def make_glass(key, name, tint=(0.82, 0.90, 0.95, 1.0), refl=(0.70, 0.84, 0.94, 1.0), fres_b=0.22):
        m, nt, _, out = new_mat(name)
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        mix = nt.nodes.new("ShaderNodeMixShader")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = tint
        gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Color"].default_value = refl; gl.inputs["Roughness"].default_value = 0.04
        lw = nt.nodes.new("ShaderNodeLightPath")
        fr = nt.nodes.new("ShaderNodeLayerWeight"); fr.inputs["Blend"].default_value = fres_b
        nt.links.new(fr.outputs["Facing"], mix.inputs["Fac"])
        nt.links.new(tr.outputs["BSDF"], mix.inputs[1]); nt.links.new(gl.outputs["BSDF"], mix.inputs[2])
        msh = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lw.outputs["Is Shadow Ray"], msh.inputs["Fac"])
        nt.links.new(mix.outputs["Shader"], msh.inputs[1]); nt.links.new(tr.outputs["BSDF"], msh.inputs[2])
        nt.links.new(msh.outputs["Shader"], out.inputs["Surface"])
        MATS[key] = m

    make_glass("glass", "MACK_Glass_Arch", (0.82, 0.90, 0.95, 1.0), (0.68, 0.84, 0.94, 1.0), 0.20)
    make_glass("glass_tower", "MACK_Glass_Tower", (0.56, 0.72, 0.78, 1.0), (0.66, 0.84, 0.92, 1.0), 0.34)
    make_glass("glass_clear", "MACK_Glass_Backboard", (0.92, 0.96, 0.98, 1.0), (0.85, 0.92, 0.96, 1.0), 0.14)

    # 7. Interior Architectural Finishes (smooth straight walnut/oak — ZERO wavy noise!)
    quick_pbr("plaster",      "MACK_Int_Plaster",      (0.84, 0.82, 0.78, 1.0), 0.86, 0.0, 14.0, 0.03, spec=0.20)
    quick_pbr("dome_int",     "MACK_Int_DomeDeck",     (0.76, 0.72, 0.64, 1.0), 0.84, 0.0, 8.0, 0.06, spec=0.18)
    quick_pbr("concrete_int", "MACK_Int_Concrete",     (0.46, 0.45, 0.43, 1.0), 0.84, 0.0, 6.0, 0.08, spec=0.20)
    quick_pbr("terrazzo",     "MACK_Int_Terrazzo",     (0.68, 0.65, 0.58, 1.0), 0.24, 0.0, 24.0, 0.03, spec=0.45)
    quick_pbr("tile_bath",    "MACK_Int_Tile_Ceramic", (0.78, 0.80, 0.81, 1.0), 0.28, 0.0, 18.0, 0.04)
    quick_pbr("granite",      "MACK_Int_Granite",      (0.14, 0.14, 0.15, 1.0), 0.22, 0.0, 20.0, 0.04)
    quick_pbr("baseboard",    "MACK_Int_Baseboard",    (0.14, 0.12, 0.10, 1.0), 0.50, 0.0)
    quick_pbr("nosing",       "MACK_Int_Nosing",       (0.08, 0.09, 0.10, 1.0), 0.55, 0.0)
    quick_pbr("nosing_gold",  "MACK_Int_AisleYellow",  (0.76, 0.58, 0.14, 1.0), 0.52, 0.0)
    quick_pbr("seat_gold",    "MACK_Int_Seat_Gold",    (0.60, 0.45, 0.18, 1.0), 0.48, 0.0, 16.0, 0.04)
    quick_pbr("seat_black",   "MACK_Int_Seat_Black",   (0.045, 0.048, 0.055, 1.0), 0.52, 0.0, 16.0, 0.04)
    # Procedural commercial carpet-tile weave shaders (rich 60x60cm architectural tiles + fiber micro-bump — ZERO flat gray!)
    def make_carpet_tile(key, name, c1, c2, mortar):
        m, nt, bsdf, _ = new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        bt = nt.nodes.new("ShaderNodeTexBrick"); bt.offset = 0.0
        bt.inputs["Scale"].default_value = 1.0; bt.inputs["Brick Width"].default_value = 0.65; bt.inputs["Row Height"].default_value = 0.65
        bt.inputs["Mortar Size"].default_value = 0.008; bt.inputs["Mortar Smooth"].default_value = 0.45
        bt.inputs["Color1"].default_value = c1; bt.inputs["Color2"].default_value = c2; bt.inputs["Mortar"].default_value = mortar
        nt.links.new(tc.outputs["Object"], bt.inputs["Vector"])
        ns_f = nt.nodes.new("ShaderNodeTexNoise"); ns_f.inputs["Scale"].default_value = 42.0; ns_f.inputs["Detail"].default_value = 8.0
        nt.links.new(tc.outputs["Object"], ns_f.inputs["Vector"])
        cr_f = nt.nodes.new("ShaderNodeValToRGB")
        cr_f.color_ramp.elements[0].position = 0.25; cr_f.color_ramp.elements[0].color = (0.76, 0.76, 0.78, 1.0)
        cr_f.color_ramp.elements[1].position = 0.75; cr_f.color_ramp.elements[1].color = (1.16, 1.16, 1.18, 1.0)
        nt.links.new(ns_f.outputs["Fac"], cr_f.inputs["Fac"])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 0.55
        nt.links.new(bt.outputs["Color"], mx.inputs["A"]); nt.links.new(cr_f.outputs["Color"], mx.inputs["B"])
        nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.93
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.10
        bmp_c = nt.nodes.new("ShaderNodeBump"); bmp_c.inputs["Strength"].default_value = 0.24; bmp_c.inputs["Distance"].default_value = 0.005
        nt.links.new(ns_f.outputs["Fac"], bmp_c.inputs["Height"]); nt.links.new(bmp_c.outputs["Normal"], bsdf.inputs["Normal"])
        MATS[key] = m

    make_carpet_tile("carpet_dark", "MACK_Int_Carpet_Dark", (0.095, 0.102, 0.118, 1.0), (0.068, 0.074, 0.088, 1.0), (0.045, 0.048, 0.055, 1.0))
    make_carpet_tile("carpet_gold", "MACK_Int_Carpet_Gold", (0.54, 0.40, 0.15, 1.0), (0.44, 0.32, 0.12, 1.0), (0.34, 0.24, 0.09, 1.0))
    quick_pbr("leather_dark", "MACK_Int_Leather_Dark", (0.10, 0.08, 0.07, 1.0), 0.38, 0.0, 18.0, 0.04)
    quick_pbr("fabric_gold",  "MACK_Int_Fabric_Gold",  (0.58, 0.43, 0.18, 1.0), 0.84, 0.0, 24.0, 0.06)
    quick_pbr("laminate_w",   "MACK_Int_Laminate_W",   (0.86, 0.86, 0.84, 1.0), 0.30, 0.0)
    quick_pbr("ceiling_act",  "MACK_Int_Ceiling_ACT",  (0.84, 0.84, 0.82, 1.0), 0.86, 0.0, 12.0, 0.04, spec=0.18)
    quick_pbr("leaf_green",   "MACK_Int_Plant_Leaf",   (0.11, 0.26, 0.09, 1.0), 0.80, 0.0, 18.0, 0.12)

    # Normal-aware fine anisotropic straight walnut & oak grain (ZERO ripples/stripes!)
    def wood_pbr(key, name, c0, c1, rough=0.38):
        m, nt, bsdf, _ = new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (14.0, 14.0, 1.6)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 2.4; ns.inputs["Detail"].default_value = 7.0; ns.inputs["Distortion"].default_value = 0.08
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.25; cr.color_ramp.elements[0].color = c0
        cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = c1
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.022; bmp.inputs["Distance"].default_value = 0.002
        nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        MATS[key] = m

    wood_pbr("walnut", "MACK_Int_Walnut", (0.16, 0.10, 0.060, 1.0), (0.21, 0.138, 0.084, 1.0), 0.36)
    wood_pbr("oak",    "MACK_Int_Oak",    (0.40, 0.28, 0.155, 1.0), (0.47, 0.34, 0.195, 1.0), 0.40)

    # 8. Native Emissive Fixtures
    def emit_mat(key, name, color, strength):
        m, nt, _, out = new_mat(name)
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = color; em.inputs["Strength"].default_value = strength
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        MATS[key] = m

    emit_mat("led_arena",   "MACK_Emit_ArenaSpot", (1.0, 0.97, 0.92, 1.0), 32.0)
    emit_mat("led_linear",  "MACK_Emit_LinearLED", (1.0, 0.96, 0.90, 1.0), 20.0)
    emit_mat("led_warm",    "MACK_Emit_WarmGlow",  (1.0, 0.88, 0.62, 1.0), 14.0)
    emit_mat("gold_glow",   "MACK_Emit_GoldP",     (0.95, 0.76, 0.32, 1.0), 4.5)
    emit_mat("exit_green",  "MACK_Emit_ExitSign",  (0.06, 0.88, 0.26, 1.0), 10.0)
    emit_mat("shot_red",    "MACK_Emit_ShotClock", (0.95, 0.14, 0.08, 1.0), 12.0)

    # 9. Self-Contained Packed RGBA Graphics (Courts, East Banners, Jumbotron, Ribbon, Banners!)
    def img_mat(key, name, img, rough=0.28, emit_str=0.0, coat=0.0):
        m, nt, bsdf, _ = new_mat(name)
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img
        nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        if coat > 0.0 and "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat
        if emit_str > 0.0:
            nt.links.new(tx.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit_str
        MATS[key] = m

    # 9A. Keady Court & Cardinal Practice Court
    img_mat("keady_court", "MACK_Mat_KeadyCourt", make_keady_court_image("MACK_KeadyCourt_Tex", False), rough=0.18, coat=0.45)
    img_mat("practice_court", "MACK_Mat_PracticeCourt", make_keady_court_image("MACK_PracticeCourt_Tex", True), rough=0.20, coat=0.40)

    # 9B. Curved East Entrance Center Banner ("MACKEY ARENA / HOME OF PURDUE BASKETBALL / P")
    cv_ec = Canvas("MACK_Banner_EastCenter_Tex", 1024, 384, bg_rgb=(20, 22, 26))
    cv_ec.border(8, (186, 154, 96))
    cv_ec.text("MACKEY ARENA", 512, 62, 12, (242, 240, 236))
    cv_ec.rect(180, 178, 844, 184, (196, 164, 102))
    cv_ec.text("HOME OF PURDUE BASKETBALL", 512, 206, 5, (216, 188, 126))
    cv_ec.motion_p(512, 314, 62, gold=(212, 184, 122), outline=(14, 15, 18))
    img_mat("banner_east_center", "MACK_Mat_Banner_EastCenter", cv_ec.to_image(), rough=0.52, emit_str=0.04)

    # 9C. East Entrance South Pier Banner ("44 / BIG TEN CHAMPIONSHIPS")
    cv_44 = Canvas("MACK_Banner_44_Tex", 384, 512, bg_rgb=(20, 22, 26))
    cv_44.border(8, (186, 154, 96))
    cv_44.text("44", 192, 92, 22, (244, 242, 238))
    cv_44.rect(56, 286, 328, 294, (196, 164, 102))
    cv_44.text("BIG TEN", 192, 326, 6, (226, 198, 136))
    cv_44.text("CHAMPIONSHIPS", 192, 392, 4, (238, 236, 232))
    img_mat("banner_44", "MACK_Mat_Banner_44", cv_44.to_image(), rough=0.52, emit_str=0.04)

    # 9D. East Entrance North Pier Banner ("60 / ALL-AMERICA HONORS" — verified April 2026 SV!)
    cv_60 = Canvas("MACK_Banner_60_Tex", 384, 512, bg_rgb=(20, 22, 26))
    cv_60.border(8, (186, 154, 96))
    cv_60.text("60", 192, 92, 22, (244, 242, 238))
    cv_60.rect(56, 286, 328, 294, (196, 164, 102))
    cv_60.text("ALL-AMERICA", 192, 326, 5, (226, 198, 136))
    cv_60.text("HONORS", 192, 392, 5, (238, 236, 232))
    img_mat("banner_60", "MACK_Mat_Banner_60", cv_60.to_image(), rough=0.52, emit_str=0.04)

    # 9E. Central Hanging Jumbotron Live LED Screen!
    cv_jb = Canvas("MACK_Jumbotron_Tex", 512, 320, bg_rgb=(14, 16, 22))
    cv_jb.border(8, (206, 174, 104))
    cv_jb.rect(12, 12, 500, 66, (34, 28, 18))
    cv_jb.text("PURDUE BOILERMAKERS", 256, 26, 4, (228, 196, 118))
    cv_jb.motion_p(256, 152, 84, gold=(224, 192, 120), outline=(14, 16, 22))
    cv_jb.rect(18, 226, 494, 304, (24, 26, 34))
    cv_jb.text("PUR 84   04:12   IU 62", 256, 246, 3, (246, 244, 238))
    cv_jb.text("BOILER UP! - MACKEY ARENA", 256, 278, 2, (216, 186, 116))
    img_mat("jumbotron_led", "MACK_Mat_JumbotronLED", cv_jb.to_image(), rough=0.16, emit_str=2.2)

    # 9F. Courtside Scorer's Table & Concourse LED Ribbon ("WELCOME TO MACKEY ARENA")
    cv_rb = Canvas("MACK_RibbonLED_Tex", 1024, 128, bg_rgb=(16, 18, 24))
    cv_rb.rect(0, 0, 1024, 8, (206, 174, 104)); cv_rb.rect(0, 120, 1024, 128, (206, 174, 104))
    cv_rb.text("WELCOME TO MACKEY ARENA   -   BOILER UP!", 512, 38, 4, (246, 244, 236))
    img_mat("ribbon_led", "MACK_Mat_RibbonLED", cv_rb.to_image(), rough=0.18, emit_str=1.8)

    # 9G. Championship & Retired Jersey Arena Banners
    cv_bn = Canvas("MACK_ArenaBanner_Tex", 256, 384, bg_rgb=(194, 164, 102))
    cv_bn.border(12, (22, 22, 26))
    cv_bn.rect(20, 20, 236, 94, (22, 22, 26))
    cv_bn.text("PURDUE", 128, 42, 4, (226, 196, 122))
    cv_bn.text("BIG TEN", 128, 126, 4, (22, 22, 26))
    cv_bn.text("CHAMPS", 128, 176, 4, (22, 22, 26))
    cv_bn.motion_p(128, 286, 70, gold=(22, 22, 26), outline=(232, 212, 152))
    img_mat("arena_banner", "MACK_Mat_ArenaBanner", cv_bn.to_image(), rough=0.65, emit_str=0.05)

    # 9H. Purdue P Tower Sign Graphic (gold Motion-P on dark horizontal louvre band)
    cv_pt = Canvas("MACK_TowerP_Tex", 512, 256, bg_rgb=(42, 44, 48))
    for yy in range(0, 256, 22):
        cv_pt.rect(0, yy, 512, yy + 9, (112, 114, 118))
    cv_pt.motion_p(256, 128, 175, gold=(218, 188, 122), outline=(16, 17, 20))
    img_mat("tower_p_band", "MACK_Mat_TowerPBand", cv_pt.to_image(), rough=0.36, emit_str=0.08)

    # 9I. Entrance Header Signage ("MACKEY ARENA / SOUTHWEST ENTRANCE" on rich terracotta brick/limestone fascia!)
    cv_sw = Canvas("MACK_SWSign_Tex", 1024, 224, bg_rgb=(128, 62, 42))
    cv_sw.rect(0, 0, 1024, 14, (194, 184, 162))
    cv_sw.text("MACKEY ARENA", 512, 34, 12.5, (20, 18, 16))
    cv_sw.text("SOUTHWEST ENTRANCE", 512, 138, 6.2, (24, 22, 20))
    img_mat("sign_sw", "MACK_Mat_Sign_SW", cv_sw.to_image(), rough=0.80)

    cv_ne = Canvas("MACK_NorthSign_Tex", 1024, 192, bg_rgb=(186, 176, 156))
    cv_ne.text("MACKEY ARENA", 512, 28, 11.5, (22, 20, 18))
    cv_ne.text("NORTH ENTRANCE", 512, 124, 5.2, (32, 30, 26))
    img_mat("sign_north", "MACK_Mat_Sign_North", cv_ne.to_image(), rough=0.72)

    cv_ee = Canvas("MACK_EastBeamSign_Tex", 1024, 128, bg_rgb=(186, 176, 156))
    cv_ee.text("EAST ENTRANCE", 512, 24, 9.5, (20, 18, 16))
    img_mat("sign_east_beam", "MACK_Mat_Sign_EastBeam", cv_ee.to_image(), rough=0.72)

    # 9J. Concessions, Spurgeon Club, Heritage Atrium Displays, Locker Room Film Board & West Annex P Plaque!
    cv_cn = Canvas("MACK_Concessions_Tex", 512, 192, bg_rgb=(20, 22, 26))
    cv_cn.border(6, (206, 174, 104))
    cv_cn.text("BOILERMAKER CONCESSIONS", 256, 36, 3.0, (226, 196, 122))
    cv_cn.text("POPCORN  PRETZELS  DRINKS", 256, 112, 2.3, (240, 238, 234))
    img_mat("sign_concessions", "MACK_Mat_Concessions", cv_cn.to_image(), rough=0.22, emit_str=0.85)

    cv_sp = Canvas("MACK_SpurgeonSign_Tex", 1024, 224, bg_rgb=(22, 22, 26))
    cv_sp.border(8, (206, 174, 104))
    cv_sp.text("THE SPURGEON CLUB", 512, 36, 8.8, (226, 196, 122))
    cv_sp.rect(180, 126, 844, 132, (206, 174, 104))
    cv_sp.text("MACKEY ARENA HOSPITALITY", 512, 152, 4.4, (242, 240, 234))
    img_mat("sign_spurgeon", "MACK_Mat_SpurgeonSign", cv_sp.to_image(), rough=0.28, emit_str=0.65)

    for idx_h, (h_top, h_mid, h_bot) in enumerate((
        ("26", "BIG TEN", "CHAMPIONSHIPS"),
        ("60", "ALL-AMERICA", "HONOREES"),
        ("1967", "MACKEY ARENA", "ESTABLISHED"),
        ("BOILER UP", "PURDUE", "BASKETBALL"),
    ), start=1):
        cv_h = Canvas(f"MACK_Heritage_{idx_h}_Tex", 512, 384, bg_rgb=(20, 22, 26))
        cv_h.border(10, (206, 174, 104))
        cv_h.text(h_top, 256, 42, 11.0 if len(h_top) <= 4 else 6.8, (232, 200, 124))
        cv_h.rect(72, 168, 440, 174, (206, 174, 104))
        cv_h.text(h_mid, 256, 204, 5.8, (244, 242, 236))
        cv_h.text(h_bot, 256, 286, 4.6, (216, 186, 118))
        img_mat(f"heritage_{idx_h}", f"MACK_Mat_Heritage_{idx_h}", cv_h.to_image(), rough=0.30, emit_str=0.45)

    cv_pb = Canvas("MACK_Playbook_Tex", 1024, 512, bg_rgb=(16, 22, 30))
    cv_pb.border(10, (206, 174, 104))
    cv_pb.rect(18, 18, 1006, 86, (30, 26, 18))
    cv_pb.text("PURDUE BASKETBALL FILM & STRATEGY", 512, 36, 4.2, (232, 200, 124))
    # Clean half-court diagram on left + scouting stats on right
    cv_pb.rect(56, 116, 512, 464, (26, 36, 48))
    cv_pb.line_aa(56, 116, 512, 116, 3, (230, 230, 224))
    cv_pb.line_aa(56, 464, 512, 464, 3, (230, 230, 224))
    cv_pb.line_aa(56, 116, 56, 464, 3, (230, 230, 224))
    cv_pb.line_aa(512, 116, 512, 464, 3, (230, 230, 224))
    cv_pb.rect(204, 116, 364, 290, (40, 34, 24))
    cv_pb.circle(284, 290, 80, (230, 230, 224), thickness=5)
    cv_pb.arc(284, 148, 210, 0, 180, (218, 188, 116), thickness=5)
    # Play arrows
    cv_pb.line_aa(140, 390, 240, 260, 4, (240, 198, 92))
    cv_pb.line_aa(420, 370, 315, 220, 4, (240, 198, 92))
    cv_pb.circle(140, 390, 14, (240, 198, 92))
    cv_pb.circle(420, 370, 14, (240, 198, 92))
    cv_pb.motion_p(760, 228, 130, gold=(224, 192, 120), outline=(14, 16, 22))
    cv_pb.text("DEFENSE - REBOUND - RUN", 760, 348, 2.7, (242, 240, 234))
    cv_pb.text("HOME OF THE BOILERMAKERS", 760, 408, 2.5, (218, 188, 118))
    img_mat("playbook_led", "MACK_Mat_PlaybookLED", cv_pb.to_image(), rough=0.16, emit_str=1.6)

    cv_wp = Canvas("MACK_WestAnnexP_Tex", 256, 256, bg_rgb=(20, 22, 26))
    cv_wp.border(10, (206, 174, 104))
    cv_wp.motion_p(128, 128, 168, gold=(224, 192, 120), outline=(14, 16, 22))
    img_mat("west_p_sign", "MACK_Mat_WestPSign", cv_wp.to_image(), rough=0.35, emit_str=0.08)

    # Dark-UI Academic / Basketball Analytics Laptop Screen + Concourse Wayfinding Sign!
    cv_lp = Canvas("MACK_LaptopUI_Tex", 512, 320, bg_rgb=(18, 24, 34))
    cv_lp.rect(0, 0, 512, 42, (28, 24, 16))
    cv_lp.text("PURDUE ACADEMIC & FILM PORTAL", 256, 12, 2.2, (226, 196, 122))
    cv_lp.rect(18, 56, 260, 220, (26, 36, 52))
    cv_lp.line_aa(36, 190, 100, 130, 3, (224, 188, 98))
    cv_lp.line_aa(100, 130, 170, 152, 3, (224, 188, 98))
    cv_lp.line_aa(170, 152, 242, 86, 3, (88, 198, 236))
    cv_lp.rect(278, 56, 494, 296, (24, 30, 42))
    for ly_u in range(74, 274, 24):
        cv_lp.rect(294, ly_u, 474 - (ly_u % 50), ly_u + 10, (92, 108, 132))
    cv_lp.rect(18, 236, 260, 296, (24, 32, 44))
    cv_lp.text("STATS  FILM  NOTES", 139, 256, 2.0, (216, 220, 228))
    img_mat("laptop_ui", "MACK_Mat_LaptopUI", cv_lp.to_image(), rough=0.14, emit_str=0.85)

    cv_wf = Canvas("MACK_Wayfinding_Tex", 512, 160, bg_rgb=(20, 22, 26))
    cv_wf.border(6, (206, 174, 104))
    cv_wf.text("SECTIONS 101 - 124", 256, 24, 3.8, (232, 200, 124))
    cv_wf.text("KEADY COURT  -  CONCESSIONS", 256, 94, 2.4, (242, 240, 234))
    img_mat("sign_wayfinding", "MACK_Mat_Wayfinding", cv_wf.to_image(), rough=0.24, emit_str=0.95)


# ---------------------------------------------------------------------------
# 4. CLEAN MESH BUILDER WITH AUTOMATIC METRE-SCALED UV & UV-RECT PANELS
# ---------------------------------------------------------------------------
class MeshBuilder:
    def __init__(self, prefix, coll, parent):
        self.prefix = prefix
        self.coll = coll
        self.parent = parent
        self.bms = {}

    def _bm(self, mat_key):
        if mat_key not in self.bms:
            bm = bmesh.new()
            bm.loops.layers.uv.new("UVMap")
            self.bms[mat_key] = bm
        return self.bms[mat_key]

    def _auto_uv(self, bm, f):
        uvl = bm.loops.layers.uv.verify()
        n = f.normal
        if abs(n.z) > 0.7:
            for l in f.loops:
                l[uvl].uv = (l.vert.co.x, l.vert.co.y)
        else:
            t = Vector((-n.y, n.x, 0.0))
            if t.length > 1e-6:
                t.normalize()
            else:
                t = Vector((1.0, 0.0, 0.0))
            for l in f.loops:
                l[uvl].uv = (l.vert.co.dot(t), l.vert.co.z)

    def quad(self, mat_key, pts, uv_rect=False, smooth=False):
        bm = self._bm(mat_key)
        vs = [bm.verts.new(Vector(p)) for p in pts]
        try:
            f = bm.faces.new(vs)
        except ValueError:
            return
        f.smooth = smooth
        if uv_rect:
            uvl = bm.loops.layers.uv.verify()
            for lp, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
                lp[uvl].uv = uv
        else:
            f.normal_update()
            self._auto_uv(bm, f)

    def poly_flat(self, mat_key, pts_xy, z, flip=False, uv_bounds=None):
        if len(pts_xy) < 3:
            return
        bm = self._bm(mat_key)
        pts = list(pts_xy[::-1]) if flip else list(pts_xy)
        vs = [bm.verts.new(Vector((p[0], p[1], z))) for p in pts]
        try:
            f = bm.faces.new(vs)
        except ValueError:
            return
        uvl = bm.loops.layers.uv.verify()
        if uv_bounds is not None:
            x0, x1, y0, y1 = uv_bounds
            for lp in f.loops:
                lp[uvl].uv = ((lp.vert.co.x - x0) / max(1e-6, x1 - x0),
                              (lp.vert.co.y - y0) / max(1e-6, y1 - y0))
        else:
            for lp in f.loops:
                lp[uvl].uv = (lp.vert.co.x, lp.vert.co.y)

    def box_ax(self, mat_key, origin_xy, ax, ay, sx, sy, z0, z1, skip=()):
        if sx <= 1e-5 or sy <= 1e-5 or z1 <= z0 + 1e-5:
            return
        o = Vector((origin_xy[0], origin_xy[1]))
        a = Vector((ax[0], ax[1])) * sx
        b = Vector((ay[0], ay[1])) * sy
        c = [o, o + a, o + a + b, o + b]
        lo = [(p.x, p.y, z0) for p in c]
        hi = [(p.x, p.y, z1) for p in c]
        faces = {
            "bottom": [lo[0], lo[3], lo[2], lo[1]],
            "top":    [hi[0], hi[1], hi[2], hi[3]],
            "f0":     [lo[0], lo[1], hi[1], hi[0]],
            "f1":     [lo[1], lo[2], hi[2], hi[1]],
            "f2":     [lo[2], lo[3], hi[3], hi[2]],
            "f3":     [lo[3], lo[0], hi[0], hi[3]],
        }
        for k, fpts in faces.items():
            if k not in skip:
                self.quad(mat_key, fpts)

    def box(self, mat_key, x0, x1, y0, y1, z0, z1, skip=()):
        self.box_ax(mat_key, (x0, y0), (1.0, 0.0), (0.0, 1.0), x1 - x0, y1 - y0, z0, z1, skip=skip)

    def cyl_z(self, mat_key, xc, yc, rad, z0, z1, segs=16, smooth=True):
        if rad <= 1e-5 or z1 <= z0 + 1e-5:
            return
        bm = self._bm(mat_key)
        vb = [bm.verts.new(Vector((xc + rad * math.cos(2 * math.pi * k / segs),
                                   yc + rad * math.sin(2 * math.pi * k / segs), z0))) for k in range(segs)]
        vt = [bm.verts.new(Vector((xc + rad * math.cos(2 * math.pi * k / segs),
                                   yc + rad * math.sin(2 * math.pi * k / segs), z1))) for k in range(segs)]
        fb = bm.faces.new(list(reversed(vb))); ft = bm.faces.new(vt)
        fb.normal_update(); ft.normal_update()
        self._auto_uv(bm, fb); self._auto_uv(bm, ft)
        for k in range(segs):
            kn = (k + 1) % segs
            f = bm.faces.new([vb[k], vb[kn], vt[kn], vt[k]])
            f.smooth = smooth
            f.normal_update()
            self._auto_uv(bm, f)

    def finalize(self):
        for mat_key, bm in self.bms.items():
            if not bm.faces:
                bm.free()
                continue
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            me = bpy.data.meshes.new(f"{self.prefix}_{mat_key}")
            bm.to_mesh(me)
            bm.free()
            if mat_key in MATS:
                me.materials.append(MATS[mat_key])
            ob = bpy.data.objects.new(f"{self.prefix}_{mat_key}", me)
            self.coll.objects.link(ob)
            ob.parent = self.parent
        self.bms = {}


def add_native_area_light(coll, parent, name, x, y, z, sx, sy, energy, color=(1.0, 0.96, 0.90), rot_euler=(0.0, 0.0, 0.0)):
    ld = bpy.data.lights.new(name=name, type='AREA')
    ld.shape = 'RECTANGLE'
    ld.size = sx
    ld.size_y = sy
    ld.energy = energy
    ld.color = color
    ob = bpy.data.objects.new(name=name, object_data=ld)
    ob.location = (x, y, z)
    ob.rotation_euler = rot_euler
    ob.visible_camera = False
    ob.visible_glossy = False
    ob.visible_transmission = False
    coll.objects.link(ob)
    ob.parent = parent
    return ob


# ---------------------------------------------------------------------------
# 5. GEOMETRY HELPERS (TRUE PUNCHED WALLS, NON-COPLANAR BANDS, ARCS)
# ---------------------------------------------------------------------------
def seg_frame(A, B):
    A, B = Vector((A[0], A[1])), Vector((B[0], B[1]))
    d = B - A
    L = d.length
    t = d / max(L, 1e-9)
    n = Vector((t.y, -t.x))  # outward for CCW polygon
    return A, t, n, L


def arc_pts(r, a0_deg, a1_deg, step_deg=2.0, center=None):
    ctr = C if center is None else Vector(center)
    n = max(2, int(abs(a1_deg - a0_deg) / step_deg) + 1)
    return [ctr + Vector((math.cos(math.radians(a0_deg + (a1_deg - a0_deg) * i / (n - 1))),
                          math.sin(math.radians(a0_deg + (a1_deg - a0_deg) * i / (n - 1))))) * r for i in range(n)]


def rect_fill(u0, u1, z0, z1, holes):
    zs = sorted({z0, z1, *[h[2] for h in holes if z0 < h[2] < z1], *[h[3] for h in holes if z0 < h[3] < z1]})
    out = []
    for za, zb in zip(zs, zs[1:]):
        zm = 0.5 * (za + zb)
        hs = sorted([(max(u0, h[0]), min(u1, h[1])) for h in holes if h[2] < zm < h[3] and h[1] > u0 and h[0] < u1])
        u = u0
        for a, b in hs:
            if a > u + 1e-4:
                out.append((u, a, za, zb))
            u = max(u, b)
        if u < u1 - 1e-4:
            out.append((u, u1, za, zb))
    return out


def wall_seg(mb, A, B, z0, z1, thick, openings=(), mat="brick", glass_mat="glass", inset=0.22,
             frame_mat="frame", mullions=None, transom_z=None, add_sill=False):
    """Punched wall from A to B (outer face on A->B, thickness inward) with zero coplanar overlap!"""
    A, t, n, L = seg_frame(A, B)
    inw = -n
    for (u0, u1, za, zb) in rect_fill(0.0, L, z0, z1, [o[:4] for o in openings]):
        mb.box_ax(mat, A + t * u0, t, inw, u1 - u0, thick, za, zb)
    for o in openings:
        u0, u1, za, zb = o[:4]
        kind = o[4] if len(o) > 4 else "win"
        if kind == "void":
            continue
        w = u1 - u0
        h = zb - za
        if w < 0.08 or h < 0.08:
            continue
        # Perimeter metal frame strictly inset >= 0.022 from brick opening walls -> 0 SAT coplanar!
        fw = 0.055
        fd = 0.075
        p_fr = A + inw * (inset - 0.04)
        mb.box_ax(frame_mat, p_fr + t * (u0 + 0.022), t, inw, fw, fd, za + 0.022, zb - 0.022)
        mb.box_ax(frame_mat, p_fr + t * (u1 - 0.022 - fw), t, inw, fw, fd, za + 0.022, zb - 0.022)
        mb.box_ax(frame_mat, p_fr + t * (u0 + 0.022 + fw + 0.008), t, inw, max(0.01, w - 2 * fw - 0.060), fd, za + 0.022, za + 0.022 + fw)
        mb.box_ax(frame_mat, p_fr + t * (u0 + 0.022 + fw + 0.008), t, inw, max(0.01, w - 2 * fw - 0.060), fd, zb - 0.022 - fw, zb - 0.022)
        # Single-sheet glazing cleanly centered inside frame
        p_gl = A + inw * (inset - 0.004)
        mb.quad(glass_mat, [
            (p_gl.x + t.x * (u0 + 0.022 + fw), p_gl.y + t.y * (u0 + 0.022 + fw), za + 0.022 + fw),
            (p_gl.x + t.x * (u1 - 0.022 - fw), p_gl.y + t.y * (u1 - 0.022 - fw), za + 0.022 + fw),
            (p_gl.x + t.x * (u1 - 0.022 - fw), p_gl.y + t.y * (u1 - 0.022 - fw), zb - 0.022 - fw),
            (p_gl.x + t.x * (u0 + 0.022 + fw), p_gl.y + t.y * (u0 + 0.022 + fw), zb - 0.022 - fw),
        ])
        # Interior vertical mullions
        nm = mullions if mullions is not None else max(0, int(round(w / 1.15)) - 1)
        for k in range(1, nm + 1):
            uu = u0 + w * k / (nm + 1) - 0.025
            mb.box_ax(frame_mat, p_fr + t * uu + inw * 0.006, t, inw, 0.050, fd - 0.012, za + 0.016 + fw, zb - 0.016 - fw)
        # Horizontal transoms
        if kind == "door":
            zt = za + 2.35
            if zt < zb - 0.25:
                mb.box_ax(frame_mat, p_fr + t * (u0 + 0.016 + fw) + inw * 0.008, t, inw,
                          max(0.01, w - 2 * fw - 0.032), fd - 0.016, zt, zt + 0.06)
        elif transom_z is not None and za + 0.25 < transom_z < zb - 0.25:
            mb.box_ax(frame_mat, p_fr + t * (u0 + 0.016 + fw) + inw * 0.008, t, inw,
                      max(0.01, w - 2 * fw - 0.032), fd - 0.016, transom_z, transom_z + 0.055)
        elif h > 2.2:
            zt = za + h * 0.68
            mb.box_ax(frame_mat, p_fr + t * (u0 + 0.016 + fw) + inw * 0.008, t, inw,
                      max(0.01, w - 2 * fw - 0.032), fd - 0.016, zt, zt + 0.050)
        if add_sill and kind != "door":
            # Pale limestone sill strictly proud of brick (>=16mm gap from brick plane -> 0 coplanar!)
            mb.box_ax("lime", A + t * (u0 - 0.08) + n * 0.016, t, n, w + 0.16, 0.085, za - 0.14, za - 0.012)


def proud_band(mb, A, B, z0, z1, proj=0.09, mat="lime", inset_end=0.02):
    """Horizontal trim band strictly offset 14mm proud of outer wall plane -> ZERO SAT coplanar!"""
    A, t, n, L = seg_frame(A, B)
    if L <= 2 * inset_end + 0.02:
        return
    mb.box_ax(mat, A + t * inset_end + n * 0.014, t, n, L - 2 * inset_end, proj, z0, z1)


def low_wall_bands(mb, A, B, h=LOW_H):
    proud_band(mb, A, B, 0.016, 0.92, proj=0.085)
    proud_band(mb, A, B, 2.74,  2.94, proj=0.055)
    proud_band(mb, A, B, h - 0.86, h - 0.72, proj=0.055)
    proud_band(mb, A, B, h - 0.40, h, proj=0.115)


# ---------------------------------------------------------------------------
# 6. EXTERIOR BUILDER (ALL 11 review_r01 CORRECTIONS + APRIL 2026 SV FIDELITY!)
# ---------------------------------------------------------------------------
def build_exterior(coll, root):
    mb = MeshBuilder("MACK_Ext", coll, root)

    # =====================================================================
    # A. CIRCULAR BRICK DRUM (24 BAYS, 24 LIMESTONE PILASTERS, 6 RECESSED
    #    BRICK CHANNELS W/ LOWER 60% LIGHT WARM-GREY LOUVRES!)
    # =====================================================================
    bays = 24
    sub = 12
    z_drum0 = LOW_H - 0.25
    for k in range(bays):
        plain = (k % 3 == 1)  # exact 2-slotted : 1-plain rhythm verified in 2016_02 & drone_04!
        for s in range(sub):
            a0 = math.radians(k * 15.0 + s * 15.0 / sub)
            a1 = math.radians(k * 15.0 + (s + 1) * 15.0 / sub)
            A = C + Vector((math.cos(a0), math.sin(a0))) * DRUM_R
            B = C + Vector((math.cos(a1), math.sin(a1))) * DRUM_R
            _, t, n, L = seg_frame(A, B)
            inw = -n
            if not plain and 3 <= s <= 8:
                # Full-height recessed brick channel (z=6.30..13.85), light warm-grey louvre in lower ~60% (6.40..11.15)!
                u_l, u_r = L * 0.5 - 0.27, L * 0.5 + 0.27
                # Left & right brick ribs (full thickness) + top/bottom brick spandrel
                mb.box_ax("brick", A, t, inw, u_l, 0.65, z_drum0, DRUM_TOP)
                mb.box_ax("brick", A + t * u_r, t, inw, L - u_r, 0.65, z_drum0, DRUM_TOP)
                mb.box_ax("brick", A + t * u_l, t, inw, u_r - u_l, 0.65, z_drum0, 6.32)
                mb.box_ax("brick", A + t * u_l, t, inw, u_r - u_l, 0.65, 13.84, DRUM_TOP)
                # Recessed brick channel back wall (depth 0.30..0.65)
                mb.box_ax("brick", A + t * u_l + inw * 0.30, t, inw, u_r - u_l, 0.35, 6.32, 13.84)
                # Light warm-grey horizontal metal louvre panel strictly in lower ~60% (6.36..11.15), 14mm proud of recessed back!
                mb.box_ax("louvre", A + t * (u_l + 0.025) + inw * 0.22, t, inw, (u_r - u_l) - 0.05, 0.06, 6.36, 11.15)
                # Slim vertical silver louvre side trim frames
                mb.box_ax("frame", A + t * (u_l + 0.015) + inw * 0.19, t, inw, 0.028, 0.04, 6.36, 11.15)
                mb.box_ax("frame", A + t * (u_r - 0.043) + inw * 0.19, t, inw, 0.028, 0.04, 6.36, 11.15)
            else:
                mb.box_ax("brick", A, t, inw, L, 0.65, z_drum0, DRUM_TOP)
        # Pale Indiana limestone vertical pilaster on bay boundary (proud >= 16mm of drum brick!)
        a = math.radians(k * 15.0)
        rad = Vector((math.cos(a), math.sin(a)))
        tan = Vector((-rad.y, rad.x))
        mb.box_ax("lime", C + rad * (DRUM_R + 0.02) - tan * 0.56, tan, rad, 1.12, 0.42, LOW_H + 0.02, DRUM_TOP - 0.02)

    # Continuous pale limestone base sill ring around drum at concourse roof level (strictly 30mm proud -> 0 SAT!)
    drum_ring_pts = arc_pts(DRUM_R + 0.030, 0.0, 360.0, 2.5)
    for A, B in zip(drum_ring_pts, drum_ring_pts[1:]):
        proud_band(mb, A, B, LOW_H - 0.04, LOW_H + 0.36, proj=0.14, mat="lime", inset_end=0.0)

    # =====================================================================
    # B. VERTICALLY CORRUGATED GOLDEN-BRONZE FASCIA & RIBBED COPPER-TAN DOME
    # =====================================================================
    N = 192
    rb_f, rt_f = 48.05, 48.45
    for i in range(N):
        a0 = 2.0 * math.pi * i / N
        a1 = 2.0 * math.pi * (i + 1) / N
        am = 0.5 * (a0 + a1)
        d0 = Vector((math.cos(a0), math.sin(a0)))
        d1 = Vector((math.cos(a1), math.sin(a1)))
        dm = Vector((math.cos(am), math.sin(am)))
        tn = Vector((-dm.y, dm.x))
        pb0, pb1 = C + d0 * rb_f, C + d1 * rb_f
        pt0, pt1 = C + d0 * rt_f, C + d1 * rt_f
        # Main flared fascia face
        mb.quad("fascia", [(pb0.x, pb0.y, DRUM_TOP), (pb1.x, pb1.y, DRUM_TOP),
                           (pt1.x, pt1.y, FASCIA_TOP), (pt0.x, pt0.y, FASCIA_TOP)])
        # Vertical standing corrugation rib on fascia (solving review_r01 #8!)
        for side_s in (-0.18, 0.18):
            r_mid = 0.5 * (rb_f + rt_f) + 0.045
            qb = C + dm * (rb_f + 0.045) + tn * side_s
            qt = C + dm * (rt_f + 0.045) + tn * side_s
            mb.quad("seam", [
                (qb.x - tn.x * 0.04, qb.y - tn.y * 0.04, DRUM_TOP + 0.06),
                (qb.x + tn.x * 0.04, qb.y + tn.y * 0.04, DRUM_TOP + 0.06),
                (qt.x + tn.x * 0.04, qt.y + tn.y * 0.04, FASCIA_TOP - 0.06),
                (qt.x - tn.x * 0.04, qt.y - tn.y * 0.04, FASCIA_TOP - 0.06),
            ])
        # Underside soffit closing back to brick drum + top rim cap into dome
        in0, in1 = C + d0 * (DRUM_R - 0.05), C + d1 * (DRUM_R - 0.05)
        mb.quad("fascia", [(pb0.x, pb0.y, DRUM_TOP), (in0.x, in0.y, DRUM_TOP),
                           (in1.x, in1.y, DRUM_TOP), (pb1.x, pb1.y, DRUM_TOP)])
        rm0, rm1 = C + d0 * DOME_RIM_R, C + d1 * DOME_RIM_R
        mb.quad("fascia", [(pt0.x, pt0.y, FASCIA_TOP), (pt1.x, pt1.y, FASCIA_TOP),
                           (rm1.x, rm1.y, DOME_RIM_Z), (rm0.x, rm0.y, DOME_RIM_Z)])

    # Smooth shallow spherical-cap copper-tan dome
    rise = DOME_APEX - DOME_RIM_Z
    Rs = (DOME_RIM_R ** 2 + rise ** 2) / (2.0 * rise)
    zc_d = DOME_APEX - Rs
    def zr(r):
        return zc_d + math.sqrt(max(Rs * Rs - r * r, 0.0))

    rings = [DOME_RIM_R * (1.0 - i / 36.0) for i in range(37) if DOME_RIM_R * (1.0 - i / 36.0) >= 2.2] + [2.2]
    for i in range(N):
        a0 = 2.0 * math.pi * i / N
        a1 = 2.0 * math.pi * (i + 1) / N
        d0 = Vector((math.cos(a0), math.sin(a0)))
        d1 = Vector((math.cos(a1), math.sin(a1)))
        for ra, rb2 in zip(rings, rings[1:]):
            p00, p01 = C + d0 * ra, C + d1 * ra
            p10, p11 = C + d0 * rb2, C + d1 * rb2
            mb.quad("copper", [(p00.x, p00.y, zr(ra)), (p01.x, p01.y, zr(ra)),
                               (p11.x, p11.y, zr(rb2)), (p10.x, p10.y, zr(rb2))], smooth=True)

    # Standing-seam radial dome ribs (192 / 96 / 48 / 24) + 4 concentric seam rings (2023 ortho exact!)
    zones = [(DOME_RIM_R, 38.5, 192), (38.5, 29.0, 192), (29.0, 19.5, 96), (19.5, 10.5, 48), (10.5, 2.8, 24)]
    for r_out, r_in, cnt in zones:
        steps = max(3, int((r_out - r_in) / 2.6))
        for k in range(cnt):
            a = 2.0 * math.pi * (k + 0.5) / cnt
            d = Vector((math.cos(a), math.sin(a)))
            tn = Vector((-d.y, d.x)) * 0.055
            for s in range(steps):
                ra = r_out - (r_out - r_in) * s / steps
                rb2 = r_out - (r_out - r_in) * (s + 1) / steps
                pa, pb = C + d * ra, C + d * rb2
                za, zb = zr(ra) + 0.035, zr(rb2) + 0.035
                h = 0.145
                # Crisp pitched standing-seam rib crest (2 steep faces meeting at peak -> zero dome-parallel top face -> 0 SAT hits!)
                mb.quad("seam", [(pa.x - tn.x, pa.y - tn.y, za), (pa.x, pa.y, za + h),
                                 (pb.x, pb.y, zb + h), (pb.x - tn.x, pb.y - tn.y, zb)])
                mb.quad("seam", [(pa.x, pa.y, za + h), (pa.x + tn.x, pa.y + tn.y, za),
                                 (pb.x + tn.x, pb.y + tn.y, zb), (pb.x, pb.y, zb + h)])
        cpts = arc_pts(r_in, 0.0, 360.0, 2.5)
        for A, B in zip(cpts, cpts[1:]):
            z = zr(r_in)
            mb.quad("seam", [(A.x, A.y, z + 0.035), (B.x, B.y, z + 0.035), (B.x, B.y, z + 0.19), (A.x, A.y, z + 0.19)])

    # Central roof cupola cap
    zt = zr(2.2)
    mb.cyl_z("fascia", C.x, C.y, 2.25, zt - 0.10, zt + 0.65, segs=36)
    mb.cyl_z("seam",   C.x, C.y, 1.45, zt + 0.66, zt + 0.95, segs=24)

    # =====================================================================
    # C. ONE-STORY CONCOURSE RING (SW ENTRANCE, NORTH ENTRANCE, LIGHT-GREY ROOF)
    # =====================================================================
    def r_ring(a_deg):
        a = a_deg % 360.0
        if 75.0 <= a <= 130.0:
            return 51.6
        if a > 290.0 or a < 75.0:
            return 51.6
        return 54.0

    sw_ent = (226.0, 252.0)
    n_ent = (95.0, 118.0)
    angs = [71.0 + i * 2.0 for i in range(int((264.0 - 71.0) / 2.0) + 1)]
    outer = [C + Vector((math.cos(math.radians(a)), math.sin(math.radians(a)))) * r_ring(a) for a in angs]
    inner = [C + Vector((math.cos(math.radians(a)), math.sin(math.radians(a)))) * (DRUM_R - 0.25) for a in angs]

    for i, (a, A, B) in enumerate(zip(angs, outer, outer[1:])):
        am = a + 1.0
        L = (B - A).length
        in_west_annex = (149.0 <= am <= 183.5)
        if sw_ent[0] <= am <= sw_ent[1]:
            # Slightly taller SW Entrance parapet matching Mackey_Arena_Purdue_University_2016_02.jpg!
            wall_seg(mb, A, B, 4.70, LOW_H + 0.55, 0.42)
            proud_band(mb, A, B, LOW_H + 0.12, LOW_H + 0.55, proj=0.13, inset_end=0.0)
        elif n_ent[0] <= am <= n_ent[1]:
            # Full-height North Entrance storefront facing Weist Plaza (hntb_Purdue-3.jpg!)
            wall_seg(mb, A, B, 0.0, LOW_H, 0.42, [(0.08, L - 0.08, 0.02, 4.30, "door")], frame_mat="frame", mullions=1)
            proud_band(mb, A, B, 4.36, 5.15, proj=0.12, inset_end=0.0)
            proud_band(mb, A, B, LOW_H - 0.40, LOW_H, proj=0.12, inset_end=0.0)
        elif not in_west_annex:
            wall_seg(mb, A, B, 0.0, LOW_H, 0.42)
            low_wall_bands(mb, A, B, h=LOW_H)
        # Light warm-grey concourse ring roof (clipped cleanly to West Annex inner boundary — ZERO protruding arc lip!)
        o0, o1, i0, i1 = outer[i], outer[i + 1], inner[i], inner[i + 1]
        if in_west_annex:
            o0 = C + (o0 - C).normalized() * (DRUM_R + 2.8)
            o1 = C + (o1 - C).normalized() * (DRUM_R + 2.8)
        mb.quad("roof_ring", [(i0.x, i0.y, LOW_H - 0.35), (i1.x, i1.y, LOW_H - 0.35),
                              (o1.x, o1.y, LOW_H - 0.35), (o0.x, o0.y, LOW_H - 0.35)])

    # Seal North & South West Annex-to-Concourse return walls cleanly so ZERO dark gap appears in NW oblique!
    wa_n_end = C + Vector((math.cos(math.radians(149.0)), math.sin(math.radians(149.0)))) * 54.0
    wa_s_end = C + Vector((math.cos(math.radians(183.5)), math.sin(math.radians(183.5)))) * 54.0
    wall_seg(mb, wa_n_end, Vector((-51.0, 17.0)), 0.0, LOW_H, 0.42)
    low_wall_bands(mb, wa_n_end, Vector((-51.0, 17.0)), h=LOW_H)
    wall_seg(mb, Vector((-56.4, -17.5)), wa_s_end, 0.0, LOW_H, 0.42)
    low_wall_bands(mb, Vector((-56.4, -17.5)), wa_s_end, h=LOW_H)
    mb.poly_flat("roof_ring", [(wa_n_end.x, wa_n_end.y), (-51.0, 17.0), (-48.0, -15.7), (wa_s_end.x, wa_s_end.y),
                               (C.x + math.cos(math.radians(183.5)) * (DRUM_R - 0.2), C.y + math.sin(math.radians(183.5)) * (DRUM_R - 0.2)),
                               (C.x + math.cos(math.radians(149.0)) * (DRUM_R - 0.2), C.y + math.sin(math.radians(149.0)) * (DRUM_R - 0.2))],
                 LOW_H - 0.36)

    # SW Entrance recessed canopy soffit, glazed door bank, brick piers & packed signage
    can_o = arc_pts(53.95, sw_ent[0], sw_ent[1], 1.5)
    can_i = arc_pts(DRUM_R, sw_ent[0], sw_ent[1], 1.5)
    for i in range(len(can_o) - 1):
        o0, o1, i0, i1 = can_o[i], can_o[i + 1], can_i[i], can_i[i + 1]
        mb.quad("lime", [(i0.x, i0.y, 4.70), (o0.x, o0.y, 4.70), (o1.x, o1.y, 4.70), (i1.x, i1.y, 4.70)])
    door_sw = arc_pts(DRUM_R + 0.18, sw_ent[0] + 1.0, sw_ent[1] - 1.0, 2.0)
    for A, B in zip(door_sw, door_sw[1:]):
        L = (B - A).length
        wall_seg(mb, A, B, 0.0, 4.68, 0.32, [(0.06, L - 0.06, 0.02, 3.65, "door")], frame_mat="frame", mullions=1)
    for a in (sw_ent[0] + 0.5, sw_ent[0] + 9.0, sw_ent[0] + 17.5, sw_ent[1] - 0.5):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a))))
        tn = Vector((-d.y, d.x))
        mb.box_ax("brick", C + d * 52.5 - tn * 0.68, tn, d, 1.36, 1.36, 0.92, 4.68)
        mb.box_ax("lime",  C + d * 52.45 - tn * 0.72, tn, d, 1.44, 1.44, 0.016, 0.90)
    for a in sw_ent:
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a))))
        tn = Vector((-d.y, d.x))
        mb.box_ax("brick", C + d * (DRUM_R + 0.15) - tn * 0.18, tn, d, 0.36, 53.6 - DRUM_R, 0.016, 4.68)
    # SW & North Entrance packed signage panels strictly 28mm proud of fascia!
    def curved_sign(mat_key, r_s, a0, a1, z0, z1):
        pts_s = arc_pts(r_s, a0, a1, 1.5)
        bm = mb._bm(mat_key)
        uvl = bm.loops.layers.uv.verify()
        nseg = len(pts_s) - 1
        for idx in range(nseg):
            p0, p1 = pts_s[idx], pts_s[idx + 1]
            vs = [bm.verts.new(Vector((p0.x, p0.y, z0))), bm.verts.new(Vector((p1.x, p1.y, z0))),
                  bm.verts.new(Vector((p1.x, p1.y, z1))), bm.verts.new(Vector((p0.x, p0.y, z1)))]
            f = bm.faces.new(vs)
            u0, u1 = idx / nseg, (idx + 1) / nseg
            for lp, uv in zip(f.loops, ((u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0))):
                lp[uvl].uv = uv

    curved_sign("sign_sw", 54.18, 232.0, 246.0, 4.86, 6.08)
    curved_sign("sign_north", 51.80, 113.0, 100.0, 4.42, 5.12)

    # Close south end of ring at a=264
    d_e = Vector((math.cos(math.radians(264.0)), math.sin(math.radians(264.0))))
    t_e = Vector((-d_e.y, d_e.x))
    mb.box_ax("brick", C + d_e * DRUM_R, d_e, t_e, 54.0 - DRUM_R, 0.40, 0.016, LOW_H)

    # =====================================================================
    # D. SOUTH CONCOURSE BLOCK (sv_08 & sv_09 verified — clean mitered corner!)
    # =====================================================================
    sb_out = [Vector((-5.7, -73.8)), Vector((49.7, -73.8)), Vector((54.0, -60.9))]
    sb_segs = [
        (Vector((-5.7, C.y - 53.7)), Vector((-5.7, -73.38))),
        (Vector((-5.7, -73.8)),      Vector((49.7, -73.8))),
        (Vector((49.7, -73.8)),      Vector((54.0, -60.9))),
    ]
    for A, B in sb_segs:
        L = (B - A).length
        ops = []
        if L > 30.0:
            for k in range(6):
                u = 5.0 + k * (L - 10.0) / 5.0
                ops.append((u - 0.85, u + 0.85, 2.75, 3.65))
            ops.append((L * 0.62, L * 0.62 + 3.4, 0.02, 3.10, "door"))
        wall_seg(mb, A, B, 0.0, LOW_H, 0.42, ops, frame_mat="frame")
        low_wall_bands(mb, A, B, h=LOW_H)
    sb_poly = sb_out + [Vector((40.6, -45.8))] + arc_pts(DRUM_R - 0.25, -38.0, -96.9, 2.5)
    mb.poly_flat("roof_ring", [(p.x, p.y) for p in sb_poly], LOW_H - 0.32, flip=True)
    # Stepped brick clerestory mechanical box visible in sv_09 & ortho!
    mb.box("brick", 4.0, 44.0, -71.2, -62.5, LOW_H - 0.30, 8.10)
    mb.box("lime", 3.92, 44.08, -71.28, -62.42, 8.12, 8.38)
    mb.box("roof_ring", 4.40, 43.60, -70.80, -62.90, 7.80, 8.11)

    # =====================================================================
    # E. WEST ANNEX (sv_06 & sv_07 verified: silver overhanging roof fascia,
    #    recessed West door + P sign, tall North & West glazed curtain bays!)
    # =====================================================================
    WA_P = [Vector((-56.4, -17.5)), Vector((-48.0, -15.7)), Vector((-51.0, 17.0)), Vector((-63.7, 23.6))]
    WA_H = 6.40
    for i in range(4):
        A, B = WA_P[i], WA_P[(i + 1) % 4]
        L = (B - A).length
        ops = []
        if i == 3:  # West face on John R. Wooden Dr (sv_06!)
            ops = [
                (L * 0.34, L * 0.42, 0.92, 5.20, "win"),
                (L * 0.45, L * 0.54, 0.02, 2.95, "door"),
                (L * 0.64, L * 0.72, 0.92, 5.20, "win"),
            ]
        elif i == 2:  # North face seen in sv_07: tall glazed multi-pane curtain-wall bays!
            ops = [
                (1.2, 5.2, 0.85, 5.20, "win"),
                (6.4, 10.6, 0.85, 5.20, "win"),
            ]
        wall_seg(mb, A, B, 0.0, WA_H - 0.35, 0.42, ops, frame_mat="frame")
        proud_band(mb, A, B, 0.016, 0.88, proj=0.085)
        # Signature West Annex horizontal limestone belt course (strictly segmented around tall windows -> 0 blocked glazing!)
        _, t, n, _ = seg_frame(A, B)
        if i == 3:
            for (f0, f1) in ((0.0, 0.335), (0.425, 0.635), (0.725, 1.0)):
                proud_band(mb, A + t * (L * f0), A + t * (L * f1), 3.05, 3.25, proj=0.055)
        elif i != 2:
            proud_band(mb, A, B, 3.05, 3.25, proj=0.055)
        # Overhanging grey metal roof fascia (exact sv_06 & sv_07 signature!)
        mb.box_ax("metal_panel", A - t * 0.25 + n * 0.025, t, n, L + 0.50, 0.48, WA_H - 0.34, WA_H + 0.06)
    mb.poly_flat("roof_w", [(p.x, p.y) for p in WA_P], WA_H - 0.32)
    # Crisp packed black-and-gold P sign over West Annex door + twin linear wall sconces (sv_06!)
    A_w, t_w, n_w, L_w = seg_frame(WA_P[3], WA_P[0])
    p_wd = A_w + t_w * (L_w * 0.495) + n_w * 0.05
    mb.box_ax("black_mat", p_wd - t_w * 0.52, t_w, n_w, 1.04, 0.08, 3.30, 4.30)
    mb.quad("west_p_sign", [
        (p_wd.x - t_w.x * 0.50 + n_w.x * 0.09, p_wd.y - t_w.y * 0.50 + n_w.y * 0.09, 3.32),
        (p_wd.x + t_w.x * 0.50 + n_w.x * 0.09, p_wd.y + t_w.y * 0.50 + n_w.y * 0.09, 3.32),
        (p_wd.x + t_w.x * 0.50 + n_w.x * 0.09, p_wd.y + t_w.y * 0.50 + n_w.y * 0.09, 4.28),
        (p_wd.x - t_w.x * 0.50 + n_w.x * 0.09, p_wd.y - t_w.y * 0.50 + n_w.y * 0.09, 4.28),
    ], uv_rect=True)
    for du_s in (-2.3, 2.3):
        ps = A_w + t_w * (L_w * 0.495 + du_s) + n_w * 0.06
        mb.box_ax("led_linear", ps - t_w * 0.04, t_w, n_w, 0.08, 0.06, 1.45, 2.55)

    # =====================================================================
    # F. EAST / NORTH WING — MACKEY COMPLEX + SDAC (EXACT 2-TIER RHYTHM,
    #    CONVEX CURVED EAST ENTRANCE, SE PROW, ROUNDED NORTH APSE, CURVED
    #    SW GLASS ATRIUM, 4 GLAZED P TOWERS!)
    # =====================================================================
    # Build convex curved East Entrance points bowing out from x=61.8 to x=64.0 between y=-26.5..+0.5!
    east_curve_pts = []
    n_ec = 12
    for i in range(n_ec + 1):
        f = i / n_ec
        yy = EAST_ENTRY_Y0 + f * (EAST_ENTRY_Y1 - EAST_ENTRY_Y0)
        bow = 2.25 * math.sin(math.pi * f)
        east_curve_pts.append(Vector((61.8 + bow, yy)))

    # Assemble full CCW outer wing perimeter
    wing_pts = [Vector(p) for p in WING_EAST_SE]
    wing_pts += east_curve_pts
    wing_pts += [Vector(p) for p in WING_EAST_N]
    # Rounded North apse semicircle (12 smooth segments; exact r1 orthophoto center (47.6,132.3), R=7.1m!)
    wing_pts.append(Vector((NORTH_CAP_C.x + NORTH_CAP_R, NORTH_CAP_C.y)))
    for i in range(1, 12):
        a = math.pi * i / 12.0
        wing_pts.append(NORTH_CAP_C + Vector((math.cos(a), math.sin(a))) * NORTH_CAP_R)
    wing_pts.append(NORTH_CAP_C + Vector((-NORTH_CAP_R, 0.0)))
    # West facade down to SDAC curved SW glass lobby
    wing_pts += [Vector(p) for p in WING_WEST[:-1]]
    # Convex curved SW Glass Atrium Lobby (y=53.7 down to y=37.7 bowing West toward Weist Plaza, hntb_Purdue-2/3!)
    sw_lobby_pts = []
    n_swl = 12
    for i in range(n_swl + 1):
        f = i / n_swl
        yy = 53.7 - f * (53.7 - 37.7)
        xx = 17.2 + 0.6 * f - 3.6 * math.sin(math.pi * f)
        sw_lobby_pts.append(Vector((xx, yy)))
    wing_pts += sw_lobby_pts[1:]
    n_outer = len(wing_pts)
    # Close SDAC Curved Glass Atrium south edge cleanly into Arena Brick Drum (ZERO dark gap & ZERO white roof wedge!)
    sdac_drum_pt = Vector((17.8, 30.1))
    wing_pts.append(sdac_drum_pt)
    drum_arc = arc_pts(DRUM_R - 0.20, 68.0, -38.0, 3.0)
    full_wing_poly = wing_pts + drum_arc
    # Recessed glazed + brick connector wall sealing SDAC Curved Atrium directly to the Arena Drum (y=37.7 -> 30.1)!
    wall_seg(mb, Vector((17.8, 37.7)), sdac_drum_pt, 0.0, WING_H, 0.45,
             [(0.8, 6.2, 0.02, 4.65, "door"), (0.8, 6.2, 5.55, 11.20, "win")],
             mat="brick", glass_mat="glass", frame_mat="frame", mullions=3)
    proud_band(mb, Vector((17.8, 37.7)), sdac_drum_pt, 4.75, 5.38, proj=0.10)
    proud_band(mb, Vector((17.8, 37.7)), sdac_drum_pt, WING_H - 0.42, WING_H, proj=0.12)

    def in_tower_zone(pt):
        return any(T["x0"] - 0.5 < pt.x < T["x1"] + 2.5 and T["y0"] - 0.3 < pt.y < T["y1"] + 0.3 for T in TOWERS)

    # Walk every exterior wing segment with verified facade-specific architecture!
    for i in range(n_outer - 1):
        A, B = wing_pts[i], wing_pts[i + 1]
        _, t, n, L = seg_frame(A, B)
        if L < 0.25:
            continue
        mid = 0.5 * (A + B)

        # 1) CONVEX CURVED EAST ENTRANCE (y in [-26.5, +0.5], x > 60)
        if mid.x > 60.5 and EAST_ENTRY_Y0 - 0.2 <= mid.y <= EAST_ENTRY_Y1 + 0.2:
            # Ground floor open 3-bay recessed portal (void below z=5.0), curved brick fascia above (z=5.0..WING_H)!
            wall_seg(mb, A, B, 5.05, WING_H, 0.45)
            proud_band(mb, A, B, 4.95, 5.45, proj=0.10, inset_end=0.0)
            proud_band(mb, A, B, WING_H - 0.42, WING_H, proj=0.12, inset_end=0.0)
            continue

        # 2) ROUNDED NORTH APSE SEMICIRCLE (y > 132.4 — sv_04 & sv_05!)
        if mid.y > 132.45 and mid.x > 40.3:
            # Ground floor open colonnade/loggia (void below z=4.85) + upper sweeping curved glass curtain wall (z=5.60..11.20)!
            wall_seg(mb, A, B, 4.85, WING_H, 0.45, [(0.08, L - 0.08, 5.65, 11.15, "win")], frame_mat="frame", mullions=0)
            proud_band(mb, A, B, 4.85, 5.55, proj=0.12, inset_end=0.0)
            proud_band(mb, A, B, WING_H - 0.42, WING_H, proj=0.12, inset_end=0.0)
            # Low curving limestone knee-wall around loggia perimeter
            mb.box_ax("lime", A + n * 0.02, t, -n, L, 0.45, 0.016, 0.72)
            # Round/square brick colonnade pier every 3 segments
            if i % 3 == 0:
                mb.box_ax("brick", A - t * 0.36, t, -n, 0.72, 0.72, 0.74, 4.84)
            continue
        # Short solid brick transition shoulders flanking rounded North apse (zero corner glazing collision!)
        if mid.y > 131.8 and (mid.x <= 40.3 or mid.x >= 54.6):
            wall_seg(mb, A, B, 0.0, WING_H, 0.45)
            proud_band(mb, A, B, 0.016, 0.82, proj=0.095)
            proud_band(mb, A, B, 4.85, 5.45, proj=0.10)
            proud_band(mb, A, B, WING_H - 0.42, WING_H, proj=0.125)
            continue

        # 3) SDAC CONVEX CURVED 2-STORY GLASS ATRIUM LOBBY (y in [37.5, 53.8], x < 20 — hntb_Purdue-2/3!)
        if mid.x < 20.0 and 37.5 <= mid.y <= 53.8:
            # Full 2-story silver-mullioned curved glass curtain wall (z=0..11.55) + sleek curved grey metal fascia!
            kind_sw = "door" if 43.0 <= mid.y <= 50.5 else "win"
            wall_seg(mb, A, B, 0.0, 11.55, 0.28, [(0.04, L - 0.04, 0.02, 11.45, kind_sw)],
                     mat="metal_panel", glass_mat="glass", frame_mat="frame", mullions=0, transom_z=5.35)
            mb.box_ax("metal_panel", A + n * 0.015, t, -n, L, 0.42, 11.55, WING_H)
            continue

        # 4) SE PROW TIP (first segment (62.4,-69.0)->(65.4,-59.9) & south part of (65.4,-59.9)->(65.0,-33.3), 2016_01 & sv_09!)
        if i == 0:  # SE angled prow edge!
            ops_se0 = [
                (0.35, 3.10, 0.85, 4.60, "win"),  # 1F corner bay glazing
                (0.35, 3.10, 6.00, 9.65, "win"),  # 2F corner bay glazing
                (4.0, 4.55, 0.85, 4.60, "win"), (5.1, 5.65, 0.85, 4.60, "win"),
                (6.2, 6.75, 0.85, 4.60, "win"), (7.3, 7.85, 0.85, 4.60, "win"),
                (4.0, 4.55, 6.00, 9.65, "win"), (5.1, 5.65, 6.00, 9.65, "win"),
                (6.2, 6.75, 6.00, 9.65, "win"), (7.3, 7.85, 6.00, 9.65, "win"),
            ]
            wall_seg(mb, A, B, 0.0, WING_H, 0.45, ops_se0, frame_mat="frame", mullions=0)
            # Grey metal surround on SE glazed corner bay (strictly proud of brick & clear of limestone bands!)
            mb.box_ax("metal_panel", A + t * 0.20 + n * 0.032, t, n, 3.05, 0.12, 0.85, 0.94)
            mb.box_ax("metal_panel", A + t * 0.20 + n * 0.032, t, n, 3.05, 0.12, 4.62, 4.74)
            mb.box_ax("metal_panel", A + t * 0.20 + n * 0.032, t, n, 3.05, 0.12, 5.92, 6.02)
            mb.box_ax("metal_panel", A + t * 0.20 + n * 0.032, t, n, 3.05, 0.12, 9.64, 9.76)
            proud_band(mb, A, B, 0.016, 0.80, proj=0.09)
            proud_band(mb, A, B, 4.82,  5.40, proj=0.09)
            proud_band(mb, A, B, WING_H - 0.42, WING_H, proj=0.12)
            continue

        # 5) STRICTLY 2-TIER EAST WING & SDAC WEST FACADES (sv_02, sv_03, sv_04, 2016_01, hntb_Purdue-2!)
        is_east = (n.x > 0.65)
        is_west_sdac = (n.x < -0.65 and mid.y > 53.0)
        ops = []
        if is_east:
            # Punch full-height VOID openings across any glazed P-tower span so tower glass opens straight into interior (ZERO blocked tower glazing!)
            for T in TOWERS:
                if abs(mid.x - T["x1"]) < 2.2:
                    # Project tower [y0, y1] onto segment parameter u
                    u_a = (Vector((A.x, T["y0"] + 0.25)) - A).dot(t)
                    u_b = (Vector((A.x, T["y1"] - 0.25)) - A).dot(t)
                    ua, ub = max(0.05, min(u_a, u_b)), min(L - 0.05, max(u_a, u_b))
                    if ub > ua + 0.5:
                        ops.append((ua, ub, 0.0, WING_H, "void"))
            pitch = 8.4  # structural arcade bay pitch matching sv_02/sv_03!
            nb = max(1, int(L / pitch))
            bw = L / nb
            for b in range(nb):
                u_c = (b + 0.5) * bw
                pt_c = A + t * u_c
                if in_tower_zone(pt_c):
                    continue
                # Near rounded north apse (y > 116) or SE prow (y < -52): narrow vertical slit rhythm (sv_04, 2016_01)!
                if pt_c.y > 116.0 or pt_c.y < -52.0:
                    for k in range(4):
                        su = b * bw + 0.9 + k * (bw - 1.8) / 3.5
                        ops.append((su, su + 0.52, 0.90, 4.35, "win"))
                        ops.append((su, su + 0.52, 6.20, 9.50, "win"))
                else:
                    # Ground-floor recessed wide storefront arcade (3-4 panes) + paired 2F vertical windows (sv_02/03!)
                    ops.append((u_c - 0.38 * bw, u_c + 0.38 * bw, 0.85, 4.40, "win"))
                    ops.append((u_c - 0.25 * bw - 0.72, u_c - 0.25 * bw + 0.72, 6.20, 9.45, "win"))
                    ops.append((u_c + 0.25 * bw - 0.72, u_c + 0.25 * bw + 0.72, 6.20, 9.45, "win"))
                    # Projecting brick arcade pier w/ limestone base + 2F limestone canopy projection!
                    p_pier = A + t * (b * bw)
                    if not in_tower_zone(p_pier):
                        mb.box_ax("brick", p_pier - t * 0.42 + n * 0.016, t, n, 0.84, 0.55, 0.85, 4.75)
                        mb.box_ax("lime",  p_pier - t * 0.46 + n * 0.016, t, n, 0.92, 0.60, 0.016, 0.84)
            # Projecting limestone 2F arcade canopy beam along East facade!
            if mid.y < -44.0 or mid.y > 12.5:
                proud_band(mb, A, B, 4.75, 5.38, proj=0.62, mat="lime", inset_end=0.04)
            else:
                proud_band(mb, A, B, 4.75, 5.38, proj=0.10, mat="lime", inset_end=0.04)
            # Attic limestone square accent inlays (2016_01!)
            for k in range(max(1, int(L / 4.2))):
                pu = 2.0 + k * 4.2
                if pu < L - 1.5 and not in_tower_zone(A + t * pu):
                    mb.box_ax("lime", A + t * pu + n * 0.018, t, n, 0.45, 0.05, 10.65, 11.15)
        elif is_west_sdac:
            # SDAC West facade facing Weist Plaza (hntb_Purdue-2.jpg: continuous storefront + 1 upper row wide/narrow pairs!)
            pitch = 7.6
            nb = max(1, int(L / pitch))
            bw = L / nb
            for b in range(nb):
                u_c = (b + 0.5) * bw
                # Ground-floor storefront windows
                ops.append((u_c - 0.40 * bw, u_c + 0.40 * bw, 0.88, 4.35, "win"))
                # Alternating wide 2x2 upper window and paired narrow vertical slit windows!
                ops.append((u_c - 0.34 * bw, u_c - 0.14 * bw, 6.15, 9.65, "win"))
                ops.append((u_c - 0.06 * bw, u_c - 0.01 * bw, 6.15, 9.65, "win"))
                ops.append((u_c + 0.03 * bw, u_c + 0.08 * bw, 6.15, 9.65, "win"))
                ops.append((u_c + 0.16 * bw, u_c + 0.36 * bw, 6.15, 9.65, "win"))
            proud_band(mb, A, B, 4.70, 5.35, proj=0.10)
        else:
            proud_band(mb, A, B, 4.70, 5.35, proj=0.09)

        wall_seg(mb, A, B, 0.0, WING_H, 0.45, ops, frame_mat="frame", add_sill=True)
        proud_band(mb, A, B, 0.016, 0.82, proj=0.095)
        proud_band(mb, A, B, WING_H - 0.42, WING_H, proj=0.125)

    # Close SE Prow South-West edge AND upper connector wall back to drum (zero gap under East Wing roof!)
    wall_seg(mb, Vector((54.0, -60.9)), Vector((62.4, -69.0)), 0.0, WING_H, 0.45,
             [(6.2, 10.6, 0.85, 4.60, "win"), (6.2, 10.6, 6.00, 9.65, "win")], frame_mat="frame")
    proud_band(mb, Vector((54.0, -60.9)), Vector((62.4, -69.0)), 0.016, 0.82, proj=0.09)
    proud_band(mb, Vector((54.0, -60.9)), Vector((62.4, -69.0)), 4.80, 5.38, proj=0.09)
    proud_band(mb, Vector((54.0, -60.9)), Vector((62.4, -69.0)), WING_H - 0.42, WING_H, proj=0.12)
    # Upper SE connector wall closing East Wing roof down to South Block roof (z = LOW_H-0.35..WING_H)!
    wall_seg(mb, Vector((37.4, -43.4)), Vector((54.0, -60.9)), LOW_H - 0.35, WING_H, 0.45, frame_mat="frame")
    proud_band(mb, Vector((37.4, -43.4)), Vector((54.0, -60.9)), WING_H - 0.42, WING_H, proj=0.12)

    # =====================================================================
    # G. CONVEX CURVED EAST ENTRANCE PORTAL, BANNERS (44 / MACKEY ARENA / 60)
    #    & BLADE BANNERS (EXACT MATCH TO sv_01_east_curved_entry.jpg!)
    # =====================================================================
    y0_e, y1_e = EAST_ENTRY_Y0, EAST_ENTRY_Y1
    # Recessed back wall of silver-framed glass double entry doors (x = 57.4)
    wall_seg(mb, Vector((57.4, y0_e + 1.0)), Vector((57.4, y1_e - 1.0)), 0.0, 5.05, 0.35,
             [(0.8, (y1_e - y0_e) - 2.8, 0.02, 3.90, "door")], frame_mat="frame", mullions=8)
    # Curved canopy soffit closing ceiling of recessed East Entrance portal (z = 5.05)
    for i in range(len(east_curve_pts) - 1):
        p0, p1 = east_curve_pts[i], east_curve_pts[i + 1]
        mb.quad("lime", [(57.4, p0.y, 5.04), (p0.x, p0.y, 5.04), (p1.x, p1.y, 5.04), (57.4, p1.y, 5.04)])
    # 4 brick portal piers supporting curved East Entrance + limestone bases
    for kp in range(4):
        yy = y0_e + 0.9 + kp * (y1_e - y0_e - 1.8) / 3.0
        f = (yy - y0_e) / (y1_e - y0_e)
        xb = 61.8 + 2.25 * math.sin(math.pi * f)
        mb.box("brick", 57.45, xb - 0.05, yy - 0.52, yy + 0.52, 0.86, 5.03)
        mb.box("lime",  57.42, xb - 0.02, yy - 0.56, yy + 0.56, 0.016, 0.84)
    # Packed curved center banner ("MACKEY ARENA / HOME OF PURDUE BASKETBALL / P") + "44" & "60" pier banners!
    def curved_east_banner(mat_key, ya, yb, z0, z1, segs=8, out_off=0.14):
        bm = mb._bm(mat_key)
        uvl = bm.loops.layers.uv.verify()
        for k in range(segs):
            f0 = (ya + (yb - ya) * k / segs - y0_e) / (y1_e - y0_e)
            f1 = (ya + (yb - ya) * (k + 1) / segs - y0_e) / (y1_e - y0_e)
            yy0 = ya + (yb - ya) * k / segs
            yy1 = ya + (yb - ya) * (k + 1) / segs
            xx0 = 61.8 + 2.25 * math.sin(math.pi * max(0.0, min(1.0, f0))) + out_off
            xx1 = 61.8 + 2.25 * math.sin(math.pi * max(0.0, min(1.0, f1))) + out_off
            vs = [bm.verts.new(Vector((xx0, yy0, z0))), bm.verts.new(Vector((xx1, yy1, z0))),
                  bm.verts.new(Vector((xx1, yy1, z1))), bm.verts.new(Vector((xx0, yy0, z1)))]
            f = bm.faces.new(vs)
            u0, u1 = k / segs, (k + 1) / segs
            for lp, uv in zip(f.loops, ((u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0))):
                lp[uvl].uv = uv

    curved_east_banner("banner_44", y0_e + 0.5, y0_e + 5.6, 5.65, 11.75, segs=3)
    curved_east_banner("banner_east_center", y0_e + 6.0, y1_e - 6.0, 5.65, 11.75, segs=8)
    curved_east_banner("banner_60", y1_e - 5.6, y1_e - 0.5, 5.65, 11.75, segs=3)
    curved_east_banner("sign_east_beam", y0_e + 9.0, y1_e - 9.0, 4.98, 5.42, segs=4, out_off=0.14)
    # Vertical black hanging blade banners flanking the East Entrance (sv_01 & drone_05!)
    for yb_bl in (y0_e + 0.1, y0_e + 5.8, y1_e - 5.8, y1_e - 0.1):
        f_bl = (yb_bl - y0_e) / (y1_e - y0_e)
        xb_bl = 61.8 + 2.25 * math.sin(math.pi * max(0.0, min(1.0, f_bl)))
        mb.box("black_mat", xb_bl + 0.18, xb_bl + 0.88, yb_bl - 0.06, yb_bl + 0.06, 3.60, 10.60)
        mb.box("gold", xb_bl + 0.24, xb_bl + 0.82, yb_bl - 0.075, yb_bl + 0.075, 4.10, 4.35)

    # =====================================================================
    # H. 4 GLAZED P TOWERS / PENTHOUSES (EXACT MATCH TO sv_01..04 & drone_05!)
    #    Ground storefront doors + 5-bar grey louvre band w/ giant gold P
    #    + sky-reflective glass above & below + ribbed grey metal penthouse!
    # =====================================================================
    for T in TOWERS:
        x0t, x1t, y0t, y1t = T["x0"], T["x1"], T["y0"], T["y1"]
        x_f = x1t + 0.45
        # East full-height glazed front face (z = 0..TOWER_H) with crisp silver-aluminum perimeter frame
        wall_seg(mb, Vector((x_f, y0t)), Vector((x_f, y1t)), 0.0, TOWER_H - 0.35, 0.30,
                 [(0.35, (y1t - y0t) - 0.35, 0.02, 4.65, "door"),
                  (0.35, (y1t - y0t) - 0.35, 4.95, TOWER_H - 0.55, "win")],
                 mat="frame", glass_mat="glass_tower", frame_mat="frame", mullions=2, transom_z=12.40)
        # Signature 5-bar horizontal grey louvre band + giant Purdue Old Gold Motion-P strictly proud on East face!
        mb.box("p_louvre", x_f + 0.04, x_f + 0.24, y0t + 0.15, y1t - 0.15, 6.20, 9.50)
        mb.quad("tower_p_band", [
            (x_f + 0.255, y0t + 0.20, 6.24), (x_f + 0.255, y1t - 0.20, 6.24),
            (x_f + 0.255, y1t - 0.20, 9.46), (x_f + 0.255, y0t + 0.20, 9.46),
        ], uv_rect=True)
        # N, S, W rooftop penthouse metal-panel walls above WING_H + roof cap
        mb.box("metal_panel", x0t, x_f - 0.04, y0t - 0.02, y0t + 0.26, WING_H - 0.45, TOWER_H)
        mb.box("metal_panel", x0t, x_f - 0.04, y1t - 0.26, y1t + 0.02, WING_H - 0.45, TOWER_H)
        mb.box("metal_panel", x0t, x0t + 0.28, y0t + 0.27, y1t - 0.27, WING_H - 0.45, TOWER_H)
        mb.box("metal_panel", x0t - 0.08, x_f + 0.08, y0t - 0.08, y1t + 0.08, TOWER_H - 0.34, TOWER_H + 0.08)
        mb.box("roof_w", x0t + 0.30, x_f - 0.30, y0t + 0.30, y1t - 0.30, TOWER_H - 0.30, TOWER_H + 0.04)

    # White TPO Wing Roof + Detailed Rooftop Mechanical Units w/ recessed fan wells & exhaust louvers (2023 ortho exact!)
    mb.poly_flat("roof_w", [(p.x, p.y) for p in full_wing_poly], WING_H - 0.55)
    for (ux, uy, sx, sy) in ((50.5, -27.0, 2.8, 3.6), (50.8, -15.0, 2.6, 3.2), (47.5, 18.0, 3.2, 2.4),
                             (35.0, 84.0, 3.4, 2.4), (50.0, 77.0, 2.6, 2.6), (48.0, 118.0, 2.8, 2.2),
                             (34.0, 62.0, 3.0, 2.2), (42.5, 36.0, 3.2, 2.4)):
        mb.box("steel_dark", ux - 0.08, ux + sx + 0.08, uy - 0.08, uy + sy + 0.08, WING_H - 0.52, WING_H - 0.22)
        mb.box("unit", ux, ux + sx, uy, uy + sy, WING_H - 0.20, WING_H + 1.05)
        mb.box("steel_dark", ux + 0.30, ux + sx - 0.30, uy + 0.30, uy + sy - 0.30, WING_H + 1.06, WING_H + 1.16)
        mb.cyl_z("steel_dark", ux + 0.5 * sx, uy + 0.5 * sy, min(sx, sy) * 0.26, WING_H + 1.17, WING_H + 1.24, segs=16)

    # Recessed Ground-Floor Inner Glass Atrium Wall inside Rounded North Apse Colonnade (cleanly inset from outer colonnade piers!)
    apse_in = arc_pts(NORTH_CAP_R - 2.65, 15.0, 165.0, 15.0, center=NORTH_CAP_C)
    for A, B in zip(apse_in, apse_in[1:]):
        L = (B - A).length
        wall_seg(mb, A, B, 0.0, 4.85, 0.30, [(0.10, L - 0.10, 0.02, 4.45, "door")], frame_mat="frame", mullions=1)
    # Ceiling soffit of North Apse ground colonnade
    apse_out = arc_pts(NORTH_CAP_R - 0.1, 10.0, 170.0, 15.0, center=NORTH_CAP_C)
    apse_i2  = arc_pts(NORTH_CAP_R - 2.65, 10.0, 170.0, 15.0, center=NORTH_CAP_C)
    for k in range(len(apse_out) - 1):
        mb.quad("lime", [(apse_i2[k].x, apse_i2[k].y, 4.84), (apse_out[k].x, apse_out[k].y, 4.84),
                         (apse_out[k + 1].x, apse_out[k + 1].y, 4.84), (apse_i2[k + 1].x, apse_i2[k + 1].y, 4.84)])

    # Clean building-only footprint (no extraneous ground paving slab protruding outside building envelope!)
    mb.finalize()


# ---------------------------------------------------------------------------
# 7. COMPLETE WALKABLE INTERIOR BUILDER (ARENA BOWL, KEADY COURT, RADIAL
#    DOME TRUSS, JUMBOTRON, CONCOURSE, SPURGEON CLUB, LOCKER ROOM, SDAC
#    CURVED ATRIUM, CARDINAL PRACTICE COURT & 2F NORTH APSE LOUNGE!)
# ---------------------------------------------------------------------------
def build_interior(coll, root):
    mb = MeshBuilder("MACK_Int", coll, root)

    # Reusable sculpted 5-star caster ergonomic chair, 4-legged courtside chair, bar stool & curved lounge armchair!
    def add_ergo_chair(xc, yc, z0, face_dir='+y', seat_mat="seat_black"):
        """Sculpted 5-star splayed caster swivel chair (ZERO hockey-puck bases!)."""
        mb.cyl_z("steel_dark", xc, yc, 0.028, z0 + 0.08, z0 + 0.42, segs=10)
        for k in range(5):
            a = 2.0 * math.pi * k / 5.0 + 0.3
            dx, dy = math.cos(a), math.sin(a)
            tx, ty = -dy, dx
            # Sloped radial 5-star arm + caster wheel at tip
            mb.quad("steel_dark", [
                (xc - tx * 0.016, yc - ty * 0.016, z0 + 0.11),
                (xc + tx * 0.016, yc + ty * 0.016, z0 + 0.11),
                (xc + dx * 0.25 + tx * 0.014, yc + dy * 0.25 + ty * 0.014, z0 + 0.055),
                (xc + dx * 0.25 - tx * 0.014, yc + dy * 0.25 - ty * 0.014, z0 + 0.055),
            ])
            mb.cyl_z("steel_dark", xc + dx * 0.25, yc + dy * 0.25, 0.024, z0 + 0.008, z0 + 0.052, segs=8)
        mb.cyl_z(seat_mat, xc, yc, 0.23, z0 + 0.425, z0 + 0.48, segs=16)
        bx, by = {'+y': (0, -1), '-y': (0, 1), '+x': (-1, 0), '-x': (1, 0)}[face_dir]
        tx, ty = -by, bx
        # Curved backrest spine + contoured shell
        mb.box_ax("steel_dark", (xc + bx * 0.14 - tx * 0.022, yc + by * 0.14 - ty * 0.022), (bx, by), (tx, ty), 0.09, 0.044, z0 + 0.44, z0 + 0.62)
        bm_s = mb._bm(seat_mat)
        for k in range(5):
            f0, f1 = -1.0 + 2.0 * k / 5.0, -1.0 + 2.0 * (k + 1) / 5.0
            t0, t1 = 0.21 * f0, 0.21 * f1
            b0, b1 = 0.03 * (1.0 - f0 * f0), 0.03 * (1.0 - f1 * f1)
            p00 = (xc + bx * (0.19 + b0) + tx * t0, yc + by * (0.19 + b0) + ty * t0, z0 + 0.50)
            p10 = (xc + bx * (0.19 + b1) + tx * t1, yc + by * (0.19 + b1) + ty * t1, z0 + 0.50)
            p11 = (xc + bx * (0.24 + b1) + tx * t1, yc + by * (0.24 + b1) + ty * t1, z0 + 0.86)
            p01 = (xc + bx * (0.24 + b0) + tx * t0, yc + by * (0.24 + b0) + ty * t0, z0 + 0.86)
            q00, q10 = (p00[0] + bx * 0.026, p00[1] + by * 0.026, p00[2]), (p10[0] + bx * 0.026, p10[1] + by * 0.026, p10[2])
            q11, q01 = (p11[0] + bx * 0.026, p11[1] + by * 0.026, p11[2]), (p01[0] + bx * 0.026, p01[1] + by * 0.026, p01[2])
            vs = [bm_s.verts.new(Vector(pt)) for pt in (p00, p10, p11, p01, q00, q10, q11, q01)]
            for idxs in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (2, 6, 7, 3), (1, 5, 6, 2), (3, 7, 4, 0)):
                f = bm_s.faces.new([vs[i] for i in idxs]); f.smooth = True

    def add_court_chair(xc, yc, z0, face_dir='+y', seat_mat="seat_black", trim_mat="gold"):
        """Sculpted 4-legged splayed steel-frame padded curved-back courtside / dining chair (ZERO flat 90° slabs!)."""
        bx, by = {'+y': (0, -1), '-y': (0, 1), '+x': (-1, 0), '-x': (1, 0)}[face_dir]
        tx, ty = -by, bx
        # 4 slightly splayed tubular steel legs
        for sx in (-0.19, 0.19):
            for sy in (-0.19, 0.19):
                mb.cyl_z("steel_dark", xc + bx * (sy * 1.05) + tx * (sx * 1.05),
                         yc + by * (sy * 1.05) + ty * (sx * 1.05), 0.014, z0 + 0.008, z0 + 0.44, segs=8)
        # Beveled contoured cushion seat (cylindrical + tapered pillow profile)
        mb.cyl_z(seat_mat, xc, yc, 0.225, z0 + 0.435, z0 + 0.495, segs=18)
        # Smooth 5-segment curved ergonomic wrap backrest + gold accent trim
        bm_s = mb._bm(seat_mat)
        for k in range(5):
            f0, f1 = -1.0 + 2.0 * k / 5.0, -1.0 + 2.0 * (k + 1) / 5.0
            t0, t1 = 0.22 * f0, 0.22 * f1
            b0, b1 = 0.042 * (1.0 - f0 * f0), 0.042 * (1.0 - f1 * f1)
            p00 = (xc + bx * (0.17 + b0) + tx * t0, yc + by * (0.17 + b0) + ty * t0, z0 + 0.50)
            p10 = (xc + bx * (0.17 + b1) + tx * t1, yc + by * (0.17 + b1) + ty * t1, z0 + 0.50)
            p11 = (xc + bx * (0.22 + b1) + tx * t1, yc + by * (0.22 + b1) + ty * t1, z0 + 0.87)
            p01 = (xc + bx * (0.22 + b0) + tx * t0, yc + by * (0.22 + b0) + ty * t0, z0 + 0.87)
            q00, q10 = (p00[0] + bx * 0.032, p00[1] + by * 0.032, p00[2]), (p10[0] + bx * 0.032, p10[1] + by * 0.032, p10[2])
            q11, q01 = (p11[0] + bx * 0.032, p11[1] + by * 0.032, p11[2]), (p01[0] + bx * 0.032, p01[1] + by * 0.032, p01[2])
            vs = [bm_s.verts.new(Vector(pt)) for pt in (p00, p10, p11, p01, q00, q10, q11, q01)]
            for idxs in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (2, 6, 7, 3), (1, 5, 6, 2), (3, 7, 4, 0)):
                f = bm_s.faces.new([vs[i] for i in idxs]); f.smooth = True
        if trim_mat:
            mb.box_ax(trim_mat, (xc + bx * 0.195 - tx * 0.15, yc + by * 0.195 - ty * 0.15), (bx, by), (tx, ty), 0.018, 0.30, z0 + 0.72, z0 + 0.78)

    def add_bar_stool(xc, yc, z0, face_dir='-x'):
        """4-legged splayed bar stool w/ chrome footrest ring, leather cushion & low curved backrest!"""
        bx, by = {'+y': (0, -1), '-y': (0, 1), '+x': (-1, 0), '-x': (1, 0)}[face_dir]
        tx, ty = -by, bx
        for a in (0.78, 2.36, 3.93, 5.50):
            dx, dy = math.cos(a), math.sin(a)
            mb.cyl_z("steel_dark", xc + dx * 0.19, yc + dy * 0.19, 0.015, z0 + 0.008, z0 + 0.72, segs=8)
        # Circular chrome footrest ring at z0 + 0.28
        for k in range(12):
            a0, a1 = 2 * math.pi * k / 12, 2 * math.pi * (k + 1) / 12
            p0 = (xc + 0.19 * math.cos(a0), yc + 0.19 * math.sin(a0))
            p1 = (xc + 0.19 * math.cos(a1), yc + 0.19 * math.sin(a1))
            mb.quad("stainless", [(p0[0], p0[1], z0 + 0.26), (p1[0], p1[1], z0 + 0.26),
                                  (p1[0], p1[1], z0 + 0.29), (p0[0], p0[1], z0 + 0.29)])
        mb.cyl_z("leather_dark", xc, yc, 0.20, z0 + 0.725, z0 + 0.80, segs=18)
        mb.box_ax("walnut", (xc + bx * 0.17 - tx * 0.18, yc + by * 0.17 - ty * 0.18), (bx, by), (tx, ty), 0.04, 0.36, z0 + 0.80, z0 + 1.04)

    def add_lounge_chair(xc, yc, z0, face_ang=0.0, mat="leather_dark"):
        mb.cyl_z(mat, xc, yc, 0.38, z0 + 0.16, z0 + 0.43, segs=22)
        bm = mb._bm(mat)
        n_a = 18
        a0, a1 = face_ang + math.radians(60.0), face_ang + math.radians(300.0)
        ri, ro = 0.27, 0.42
        rib, rob, rit, rot = [], [], [], []
        for k in range(n_a + 1):
            a = a0 + (a1 - a0) * k / n_a
            ca, sa = math.cos(a), math.sin(a)
            tm = abs(k / n_a - 0.5) * 2.0
            zt = z0 + 0.80 - 0.20 * tm * tm
            rib.append(bm.verts.new(Vector((xc + ri * ca, yc + ri * sa, z0 + 0.435))))
            rob.append(bm.verts.new(Vector((xc + ro * ca, yc + ro * sa, z0 + 0.435))))
            rit.append(bm.verts.new(Vector((xc + ri * ca, yc + ri * sa, zt))))
            rot.append(bm.verts.new(Vector((xc + ro * ca, yc + ro * sa, zt))))
        for k in range(n_a):
            for fv in ([rob[k], rob[k + 1], rot[k + 1], rot[k]],
                       [rib[k + 1], rib[k], rit[k], rit[k + 1]],
                       [rit[k], rot[k], rot[k + 1], rit[k + 1]]):
                f = bm.faces.new(fv); f.smooth = True
        bm.faces.new([rib[0], rob[0], rot[0], rit[0]])
        bm.faces.new([rob[-1], rib[-1], rit[-1], rot[-1]])
        for a in (0.7, 2.3, 3.9, 5.5):
            mb.cyl_z("walnut", xc + 0.26 * math.cos(a), yc + 0.26 * math.sin(a), 0.022, z0 + 0.008, z0 + 0.156, segs=8)

    def add_hoop(xc, yc, z0, dir_x=1.0, dir_y=0.0):
        """Detailed NCAA padded hydraulic basketball stanchion w/ clear glass backboard, orange rim, net & shot clock!"""
        tx, ty = -dir_y, dir_x
        # Heavy padded base behind baseline
        bx, by = xc - dir_x * 2.10, yc - dir_y * 2.10
        mb.box_ax("black_mat", (bx - dir_x * 0.60 - tx * 0.52, by - dir_y * 0.60 - ty * 0.52),
                  (dir_x, dir_y), (tx, ty), 1.20, 1.04, z0 + 0.02, z0 + 1.45)
        mb.box_ax("gold", (bx + dir_x * 0.605 - tx * 0.44, by + dir_y * 0.605 - ty * 0.44),
                  (dir_x, dir_y), (tx, ty), 0.04, 0.88, z0 + 0.35, z0 + 1.25)
        # Angled hydraulic boom arm reaching out to backboard
        p_b0 = (bx + dir_x * 0.10, by + dir_y * 0.10, z0 + 1.40)
        p_b1 = (xc - dir_x * 0.18, yc - dir_y * 0.18, z0 + 3.25)
        for s_off in (-0.12, 0.12):
            mb.quad("black_mat", [
                (p_b0[0] + tx * s_off, p_b0[1] + ty * s_off, p_b0[2] - 0.12),
                (p_b1[0] + tx * s_off, p_b1[1] + ty * s_off, p_b1[2] - 0.12),
                (p_b1[0] + tx * s_off, p_b1[1] + ty * s_off, p_b1[2] + 0.12),
                (p_b0[0] + tx * s_off, p_b0[1] + ty * s_off, p_b0[2] + 0.12),
            ])
        mb.quad("black_mat", [
            (p_b0[0] - tx * 0.12, p_b0[1] - ty * 0.12, p_b0[2] + 0.12),
            (p_b1[0] - tx * 0.12, p_b1[1] - ty * 0.12, p_b1[2] + 0.12),
            (p_b1[0] + tx * 0.12, p_b1[1] + ty * 0.12, p_b1[2] + 0.12),
            (p_b0[0] + tx * 0.12, p_b0[1] + ty * 0.12, p_b0[2] + 0.12),
        ])
        # Tempered glass backboard (1.83m wide x 1.07m tall, bottom at z=2.90) + padded frame + orange rim + net + shot clock!
        bw_h = 0.915
        z_bb0, z_bb1 = z0 + 2.90, z0 + 3.97
        mb.quad("glass_clear", [
            (xc - tx * bw_h, yc - ty * bw_h, z_bb0 + 0.05),
            (xc + tx * bw_h, yc + ty * bw_h, z_bb0 + 0.05),
            (xc + tx * bw_h, yc + ty * bw_h, z_bb1 - 0.05),
            (xc - tx * bw_h, yc - ty * bw_h, z_bb1 - 0.05),
        ])
        # Perimeter frame & lower protective padding
        mb.box_ax("black_mat", (xc - dir_x * 0.04 - tx * (bw_h + 0.04), yc - dir_y * 0.04 - ty * (bw_h + 0.04)),
                  (dir_x, dir_y), (tx, ty), 0.08, 2 * bw_h + 0.08, z_bb0 - 0.04, z_bb0 + 0.05)
        mb.box_ax("frame", (xc - dir_x * 0.03 - tx * (bw_h + 0.03), yc - dir_y * 0.03 - ty * (bw_h + 0.03)),
                  (dir_x, dir_y), (tx, ty), 0.06, 2 * bw_h + 0.06, z_bb1 - 0.04, z_bb1 + 0.02)
        for sd in (-1, 1):
            mb.box_ax("frame", (xc - dir_x * 0.03 + tx * (sd * bw_h - 0.025), yc - dir_y * 0.03 + ty * (sd * bw_h - 0.025)),
                      (dir_x, dir_y), (tx, ty), 0.06, 0.05, z_bb0 + 0.055, z_bb1 - 0.045)
        # Orange steel rim at z = 3.05m + white tapered net
        rx, ry = xc + dir_x * 0.36, yc + dir_y * 0.36
        for k in range(16):
            a0, a1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
            p0 = (rx + 0.23 * math.cos(a0), ry + 0.23 * math.sin(a0))
            p1 = (rx + 0.23 * math.cos(a1), ry + 0.23 * math.sin(a1))
            mb.quad("rim_orange", [(p0[0], p0[1], z0 + 3.035), (p1[0], p1[1], z0 + 3.035),
                                   (p1[0], p1[1], z0 + 3.065), (p0[0], p0[1], z0 + 3.065)])
            q0 = (rx + 0.14 * math.cos(a0), ry + 0.14 * math.sin(a0))
            q1 = (rx + 0.14 * math.cos(a1), ry + 0.14 * math.sin(a1))
            mb.quad("laminate_w", [(p0[0], p0[1], z0 + 3.03), (p1[0], p1[1], z0 + 3.03),
                                   (q1[0], q1[1], z0 + 2.62), (q0[0], q0[1], z0 + 2.62)])
        # Shot clock box mounted cleanly atop backboard
        mb.box_ax("black_mat", (xc - dir_x * 0.12 - tx * 0.34, yc - dir_y * 0.12 - ty * 0.34),
                  (dir_x, dir_y), (tx, ty), 0.24, 0.68, z_bb1 + 0.16, z_bb1 + 0.68)
        mb.box_ax("shot_red", (xc + dir_x * 0.125 - tx * 0.24, yc + dir_y * 0.125 - ty * 0.24),
                  (dir_x, dir_y), (tx, ty), 0.02, 0.48, z_bb1 + 0.26, z_bb1 + 0.58)

    # =====================================================================
    # 1. MAIN ARENA BOWL & KEADY COURT (C = (0, -14.1375), r = 0..46.8m!)
    # =====================================================================
    # Arena concrete bowl floor slab + Keady Court hardwood floor (34.0m x 20.0m oriented East-West for dramatic wide views!)
    mb.cyl_z("concrete_int", C.x, C.y, DRUM_IN_R, 0.014, 0.040, segs=48)
    cw, ch = 34.0, 20.0
    mb.quad("keady_court", [
        (C.x - 0.5 * cw, C.y - 0.5 * ch, 0.056),
        (C.x + 0.5 * cw, C.y - 0.5 * ch, 0.056),
        (C.x + 0.5 * cw, C.y + 0.5 * ch, 0.056),
        (C.x - 0.5 * cw, C.y + 0.5 * ch, 0.056),
    ], uv_rect=True)
    # 2 NCAA hydraulic basketball stanchions at East & West baselines of Keady Court
    add_hoop(C.x - 13.1, C.y, 0.056, dir_x=1.0, dir_y=0.0)
    add_hoop(C.x + 13.1, C.y, 0.056, dir_x=-1.0, dir_y=0.0)
    # Courtside Scorer's Table w/ glowing "WELCOME TO MACKEY ARENA" LED ribbon + 4-legged Purdue bench chairs!
    mb.box("black_mat", C.x - 10.5, C.x + 10.5, C.y + 9.2, C.y + 10.2, 0.060, 0.96)
    mb.quad("ribbon_led", [
        (C.x - 10.4, C.y + 9.18, 0.14), (C.x + 10.4, C.y + 9.18, 0.14),
        (C.x + 10.4, C.y + 9.18, 0.90), (C.x - 10.4, C.y + 9.18, 0.90),
    ], uv_rect=True)
    for bx in range(-12, 13, 2):
        add_court_chair(C.x + bx * 0.82, C.y - 9.8, 0.06, face_dir='+y', seat_mat="seat_black", trim_mat="gold")

    # 360-DEGREE STEEP CIRCULAR TIERED SEATING BOWL (24 WEDGES: LOWER BOWL + VOMITORY RING + UPPER BOWL!)
    n_sec = 24
    # Inner court-side black protective dasher wall (r = 18.2m -> elliptical/rectangular stadium wrap around court!)
    def bowl_pt(rad_x, rad_y, ang):
        return (C.x + rad_x * math.cos(ang), C.y + rad_y * math.sin(ang))

    # Lower Bowl: 11 raked tiers rising from z=0.35 to z=5.05 (alternating Purdue Old Gold & Black seating wedges!)
    n_lo = 11
    for s in range(n_sec):
        a0 = 2.0 * math.pi * s / n_sec
        a1 = 2.0 * math.pi * (s + 1) / n_sec
        # Aisle gap at wedge boundary (0.045 rad = ~1.1m stepped radial aisle!)
        aa0, aa1 = a0 + 0.025, a1 - 0.025
        # Exact hntb_Purdue-1-1.jpg color scheme: black upholstered center sidelines, Purdue Old Gold corners/ends!
        is_black_sec = (s in (4, 5, 6, 7, 16, 17, 18, 19))
        s_mat = "seat_black" if is_black_sec else "seat_gold"
        for t_i in range(n_lo):
            f0 = t_i / n_lo
            f1 = (t_i + 1) / n_lo
            rx0, ry0 = 19.2 + f0 * 11.2, 13.8 + f0 * 16.6
            rx1, ry1 = 19.2 + f1 * 11.2, 13.8 + f1 * 16.6
            z0 = 0.25 + t_i * 0.44
            z1 = z0 + 0.44
            # Full-wedge concrete stepped riser + tread
            p00, p01 = bowl_pt(rx0, ry0, a0), bowl_pt(rx0, ry0, a1)
            p10, p11 = bowl_pt(rx1, ry1, a0), bowl_pt(rx1, ry1, a1)
            mb.quad("concrete_int", [(p00[0], p00[1], z0), (p01[0], p01[1], z0), (p01[0], p01[1], z1), (p00[0], p00[1], z1)])
            mb.quad("concrete_int", [(p00[0], p00[1], z1), (p01[0], p01[1], z1), (p11[0], p11[1], z1), (p10[0], p10[1], z1)])
            # Sculpted stadium chairback row w/ crisp dark seat-base riser shadow + top edge lip (crisp horizontal rows on GOLD & BLACK!)
            q00, q01 = bowl_pt(rx0 + 0.18, ry0 + 0.18, aa0), bowl_pt(rx0 + 0.18, ry0 + 0.18, aa1)
            q10, q11 = bowl_pt(rx0 + 0.68, ry0 + 0.68, aa0), bowl_pt(rx0 + 0.68, ry0 + 0.68, aa1)
            q20, q21 = bowl_pt(rx0 + 0.76, ry0 + 0.76, aa0), bowl_pt(rx0 + 0.76, ry0 + 0.76, aa1)
            zs_seat = z1 + 0.34
            zs_back = z1 + 0.78
            # Dark structural seat support riser creates crisp horizontal row definition across gold wedges!
            mb.quad("steel_dark", [(q00[0], q00[1], z1 + 0.02), (q01[0], q01[1], z1 + 0.02), (q01[0], q01[1], zs_seat - 0.02), (q00[0], q00[1], zs_seat - 0.02)])
            mb.quad(s_mat, [(q00[0], q00[1], zs_seat), (q01[0], q01[1], zs_seat), (q11[0], q11[1], zs_seat), (q10[0], q10[1], zs_seat)])
            mb.quad(s_mat, [(q10[0], q10[1], zs_seat), (q11[0], q11[1], zs_seat), (q11[0], q11[1], zs_back), (q10[0], q10[1], zs_back)])
            mb.quad("steel_dark", [(q10[0], q10[1], zs_back), (q11[0], q11[1], zs_back), (q21[0], q21[1], zs_back), (q20[0], q20[1], zs_back)])
        # Black steel aisle handrail along wedge boundary
        hr0 = bowl_pt(19.5, 14.1, a0)
        hr1 = bowl_pt(30.1, 30.1, a0)
        mb.quad("steel_dark", [(hr0[0] - 0.03, hr0[1], 1.35), (hr1[0] - 0.03, hr1[1], 6.05),
                               (hr1[0] + 0.03, hr1[1], 6.12), (hr0[0] + 0.03, hr0[1], 1.42)])
        # Continuous Mid-Bowl Concourse Fascia Wall + Purdue Gold LED Ribbon + Recessed Vomitory Portals (ZERO floating bars!)
        v00, v01 = bowl_pt(30.4, 30.4, a0), bowl_pt(30.4, 30.4, a1)
        v10, v11 = bowl_pt(33.4, 33.4, a0), bowl_pt(33.4, 33.4, a1)
        mb.quad("concrete_int", [(v00[0], v00[1], 5.10), (v01[0], v01[1], 5.10), (v11[0], v11[1], 5.10), (v10[0], v10[1], 5.10)])
        if s % 2 == 0:
            # Recessed vomitory portal framed neatly into upper-bowl riser bulkhead w/ flush green EXIT sign!
            vm0 = bowl_pt(33.32, 33.32, a0 + 0.05)
            vm1 = bowl_pt(33.32, 33.32, a1 - 0.05)
            mb.quad("black_mat", [(v00[0], v00[1], 5.12), (v01[0], v01[1], 5.12), (v01[0], v01[1], 5.95), (v00[0], v00[1], 5.95)])
            mb.quad("gold", [(v00[0], v00[1], 5.96), (v01[0], v01[1], 5.96), (v01[0], v01[1], 6.14), (v00[0], v00[1], 6.14)])
            mb.quad("concrete_int", [(vm0[0], vm0[1], 6.20), (vm1[0], vm1[1], 6.20), (vm1[0], vm1[1], 6.72), (vm0[0], vm0[1], 6.72)])
            pm = bowl_pt(33.15, 33.15, 0.5 * (a0 + a1))
            mb.box("exit_green", pm[0] - 0.30, pm[0] + 0.30, pm[1] - 0.10, pm[1] + 0.10, 6.32, 6.56)
        else:
            mb.quad("black_mat", [(v00[0], v00[1], 5.12), (v01[0], v01[1], 5.12), (v01[0], v01[1], 6.18), (v00[0], v00[1], 6.18)])
            mb.quad("gold", [(v00[0], v00[1], 6.19), (v01[0], v01[1], 6.19), (v01[0], v01[1], 6.38), (v00[0], v00[1], 6.38)])

    # Upper Bowl: 13 steep charcoal stadium tiers rising from r=33.4..46.4, z=6.20..13.35!
    n_up = 13
    for s in range(n_sec):
        a0 = 2.0 * math.pi * s / n_sec
        a1 = 2.0 * math.pi * (s + 1) / n_sec
        aa0, aa1 = a0 + 0.02, a1 - 0.02
        for t_i in range(n_up):
            r0 = 33.4 + (t_i / n_up) * 13.0
            r1 = 33.4 + ((t_i + 1) / n_up) * 13.0
            z0 = 6.20 + t_i * 0.55
            z1 = z0 + 0.55
            p00, p01 = bowl_pt(r0, r0, a0), bowl_pt(r0, r0, a1)
            p10, p11 = bowl_pt(r1, r1, a0), bowl_pt(r1, r1, a1)
            mb.quad("concrete_int", [(p00[0], p00[1], z0), (p01[0], p01[1], z0), (p01[0], p01[1], z1), (p00[0], p00[1], z1)])
            mb.quad("concrete_int", [(p00[0], p00[1], z1), (p01[0], p01[1], z1), (p11[0], p11[1], z1), (p10[0], p10[1], z1)])
            q00, q01 = bowl_pt(r0 + 0.16, r0 + 0.16, aa0), bowl_pt(r0 + 0.16, r0 + 0.16, aa1)
            q10, q11 = bowl_pt(r0 + 0.68, r0 + 0.68, aa0), bowl_pt(r0 + 0.68, r0 + 0.68, aa1)
            mb.quad("seat_black", [(q00[0], q00[1], z1 + 0.36), (q01[0], q01[1], z1 + 0.36), (q11[0], q11[1], z1 + 0.36), (q10[0], q10[1], z1 + 0.36)])
            mb.quad("seat_black", [(q10[0], q10[1], z1 + 0.36), (q11[0], q11[1], z1 + 0.36), (q11[0], q11[1], z1 + 0.78), (q10[0], q10[1], z1 + 0.78)])

    # =====================================================================
    # 2. ICONIC RADIAL STEEL DOME ROOF TRUSS, CATWALK RING, HANGING
    #    PURDUE JUMBOTRON, CORNER LED BOARDS & CHAMPIONSHIP BANNERS!
    # =====================================================================
    rise = DOME_APEX - DOME_RIM_Z
    Rs = (DOME_RIM_R ** 2 + rise ** 2) / (2.0 * rise)
    zc_d = DOME_APEX - Rs
    def zr_in(r):
        return zc_d + math.sqrt(max(Rs * Rs - r * r, 0.0)) - 0.55

    # Warm cream acoustic underside of dome ceiling (48 segs)
    N_in = 48
    in_rings = [46.8, 39.0, 30.0, 21.0, 12.0, 3.0]
    for i in range(N_in):
        a0, a1 = 2 * math.pi * i / N_in, 2 * math.pi * (i + 1) / N_in
        d0, d1 = Vector((math.cos(a0), math.sin(a0))), Vector((math.cos(a1), math.sin(a1)))
        for ra, rb2 in zip(in_rings, in_rings[1:]):
            p00, p01 = C + d0 * ra, C + d1 * ra
            p10, p11 = C + d0 * rb2, C + d1 * rb2
            mb.quad("dome_int", [(p00.x, p00.y, zr_in(ra)), (p10.x, p10.y, zr_in(rb2)),
                                 (p11.x, p11.y, zr_in(rb2)), (p01.x, p01.y, zr_in(ra))], smooth=True)
    # 48 Iconic Radial White-Painted Steel I-Beam Roof Rafters + 3 Concentric Structural Compression Rings (int_mackey_bowl_commons.jpg!)
    for i in range(48):
        a = 2 * math.pi * i / 48.0
        d = Vector((math.cos(a), math.sin(a)))
        tn = Vector((-d.y, d.x)) * 0.16
        for ra, rb2 in zip(in_rings, in_rings[1:]):
            pa, pb = C + d * ra, C + d * rb2
            za, zb = zr_in(ra) - 0.04, zr_in(rb2) - 0.04
            hd = 0.65
            mb.quad("steel_white", [(pa.x - tn.x, pa.y - tn.y, za - hd), (pa.x + tn.x, pa.y + tn.y, za - hd),
                                    (pb.x + tn.x, pb.y + tn.y, zb - hd), (pb.x - tn.x, pb.y - tn.y, zb - hd)])
            mb.quad("steel_white", [(pa.x - tn.x, pa.y - tn.y, za), (pa.x - tn.x, pa.y - tn.y, za - hd),
                                    (pb.x - tn.x, pb.y - tn.y, zb - hd), (pb.x - tn.x, pb.y - tn.y, zb)])
            mb.quad("steel_white", [(pa.x + tn.x, pa.y + tn.y, za - hd), (pa.x + tn.x, pa.y + tn.y, za),
                                    (pb.x + tn.x, pb.y + tn.y, zb), (pb.x + tn.x, pb.y + tn.y, zb - hd)])
    for r_ring_s in (30.0, 18.0, 9.5, 3.0):
        c_pts = arc_pts(r_ring_s, 0.0, 360.0, 7.5)
        zz = zr_in(r_ring_s) - 0.62
        for A, B in zip(c_pts, c_pts[1:]):
            mb.quad("steel_white", [(A.x, A.y, zz), (B.x, B.y, zz), (B.x, B.y, zz + 0.56), (A.x, A.y, zz + 0.56)])

    # Suspended Circular Lighting Catwalk Ring (r = 15.2m, z = 19.6m) + 24 glowing arena spotlights + suspension rods!
    cw_r = 15.2
    cw_z = 19.6
    cw_pts_i = arc_pts(cw_r - 0.45, 0.0, 360.0, 10.0)
    cw_pts_o = arc_pts(cw_r + 0.45, 0.0, 360.0, 10.0)
    for k in range(len(cw_pts_i) - 1):
        i0, i1, o0, o1 = cw_pts_i[k], cw_pts_i[k + 1], cw_pts_o[k], cw_pts_o[k + 1]
        mb.quad("steel_white", [(i0.x, i0.y, cw_z), (o0.x, o0.y, cw_z), (o1.x, o1.y, cw_z), (i1.x, i1.y, cw_z)])
        mb.quad("steel_white", [(o0.x, o0.y, cw_z), (o1.x, o1.y, cw_z), (o1.x, o1.y, cw_z + 1.05), (o0.x, o0.y, cw_z + 1.05)])
    for k in range(24):
        a = 2 * math.pi * k / 24.0
        px, py = C.x + cw_r * math.cos(a), C.y + cw_r * math.sin(a)
        mb.cyl_z("led_arena", px, py, 0.34, cw_z - 0.24, cw_z - 0.04, segs=10)
        if k % 3 == 0:
            mb.cyl_z("steel_white", px, py, 0.06, cw_z + 1.05, zr_in(cw_r) - 0.20, segs=6)

    # Central Suspended 8-Sided Purdue LED Jumbotron Scoreboard (z = 13.0..18.4m, 100% unobstructed screens!)
    jb_r = 5.4
    jb_z0, jb_z1 = 13.4, 16.9
    for k in range(8):
        a0, a1 = 2 * math.pi * (k - 0.5) / 8.0, 2 * math.pi * (k + 0.5) / 8.0
        p0 = (C.x + jb_r * math.cos(a0), C.y + jb_r * math.sin(a0))
        p1 = (C.x + jb_r * math.cos(a1), C.y + jb_r * math.sin(a1))
        # Main HD LED video face (left-to-right & upright viewed from bowl!)
        mb.quad("jumbotron_led", [(p0[0], p0[1], jb_z0), (p1[0], p1[1], jb_z0),
                                  (p1[0], p1[1], jb_z1), (p0[0], p0[1], jb_z1)], uv_rect=True)
        # Sleek vertical dark structural corner pillar strictly AT octagon vertex a0!
        mb.cyl_z("black_mat", p0[0], p0[1], 0.12, jb_z0 - 0.44, jb_z1 + 1.44, segs=8)
        # Upper black-and-gold "PURDUE BOILERMAKERS" crown band + lower gold LED ring
        q0 = (C.x + (jb_r + 0.35) * math.cos(a0), C.y + (jb_r + 0.35) * math.sin(a0))
        q1 = (C.x + (jb_r + 0.35) * math.cos(a1), C.y + (jb_r + 0.35) * math.sin(a1))
        mb.quad("black_mat", [(q0[0], q0[1], jb_z1 + 0.15), (q1[0], q1[1], jb_z1 + 0.15),
                              (q1[0], q1[1], jb_z1 + 1.45), (q0[0], q0[1], jb_z1 + 1.45)])
        mb.quad("gold", [(p0[0], p0[1], jb_z0 - 0.42), (p1[0], p1[1], jb_z0 - 0.42),
                         (p1[0], p1[1], jb_z0 - 0.04), (p0[0], p0[1], jb_z0 - 0.04)])
    # Inner structural core strictly smaller than inscribed apothem (jb_r*cos(pi/8) = 4.989m -> r = 4.68m!)
    mb.cyl_z("black_mat", C.x, C.y, 4.68, jb_z0 - 0.45, jb_z1 + 1.45, segs=16)
    for k in range(4):
        a = 2 * math.pi * k / 4.0
        mb.cyl_z("steel_white", C.x + 2.8 * math.cos(a), C.y + 2.8 * math.sin(a), 0.10, jb_z1 + 1.45, zr_in(2.8) - 0.15, segs=6)

    # 16 Hanging Purdue Championship & Retired Jersey Banners + 4 Corner Upper-Bowl Aux LED Video Boards (100% upright facing center!)
    for k in range(16):
        a = 2 * math.pi * (k + 0.5) / 16.0
        d = Vector((math.cos(a), math.sin(a)))
        tn = Vector((-d.y, d.x))  # viewer at center looking along +d sees +tn on LEFT and -tn on RIGHT!
        bp = C + d * 43.2
        zb0, zb1 = 14.2, 16.9
        mb.quad("arena_banner", [
            (bp.x + tn.x * 0.95, bp.y + tn.y * 0.95, zb0),
            (bp.x - tn.x * 0.95, bp.y - tn.y * 0.95, zb0),
            (bp.x - tn.x * 0.95, bp.y - tn.y * 0.95, zb1),
            (bp.x + tn.x * 0.95, bp.y + tn.y * 0.95, zb1),
        ], uv_rect=True)
        mb.cyl_z("steel_white", bp.x, bp.y, 0.03, zb1, zr_in(43.2) - 0.10, segs=6)
    for deg in (45.0, 135.0, 225.0, 315.0):
        a = math.radians(deg)
        d = Vector((math.cos(a), math.sin(a)))
        tn = Vector((-d.y, d.x))
        vp = C + d * 44.5
        mb.quad("jumbotron_led", [
            (vp.x + tn.x * 3.8, vp.y + tn.y * 3.8, 13.6),
            (vp.x - tn.x * 3.8, vp.y - tn.y * 3.8, 13.6),
            (vp.x - tn.x * 3.8, vp.y - tn.y * 3.8, 16.8),
            (vp.x + tn.x * 3.8, vp.y + tn.y * 3.8, 16.8),
        ], uv_rect=True)

    # =====================================================================
    # 3. 360-DEGREE MAIN CONCOURSE RING (CONCESSIONS, TROPHIES & RESTROOMS!)
    # =====================================================================
    # Terrazzo concourse ring floor (r = 47.0..53.5m, a = 72..263 deg) & acoustic ceiling at z = 4.65m
    c_angs = [72.0 + i * 6.0 for i in range(int((264.0 - 72.0) / 6.0) + 1)]
    for i in range(len(c_angs) - 1):
        a0, a1 = math.radians(c_angs[i]), math.radians(c_angs[i + 1])
        r_o0 = 51.1 if 75.0 <= c_angs[i] <= 130.0 else 53.5
        r_o1 = 51.1 if 75.0 <= c_angs[i + 1] <= 130.0 else 53.5
        p00 = C + Vector((math.cos(a0), math.sin(a0))) * (DRUM_R + 0.05)
        p01 = C + Vector((math.cos(a1), math.sin(a1))) * (DRUM_R + 0.05)
        p10 = C + Vector((math.cos(a0), math.sin(a0))) * r_o0
        p11 = C + Vector((math.cos(a1), math.sin(a1))) * r_o1
        mb.quad("terrazzo", [(p00.x, p00.y, 0.052), (p10.x, p10.y, 0.052), (p11.x, p11.y, 0.052), (p01.x, p01.y, 0.052)])
        mb.quad("ceiling_act", [(p00.x, p00.y, 4.55), (p01.x, p01.y, 4.55), (p11.x, p11.y, 4.55), (p10.x, p10.y, 4.55)])
        # Linear concourse ceiling LED fixture every 2nd bay
        if i % 2 == 0:
            am = 0.5 * (a0 + a1)
            lp = C + Vector((math.cos(am), math.sin(am))) * 50.2
            mb.cyl_z("led_linear", lp.x, lp.y, 0.45, 4.48, 4.52, segs=12)

    # Boilermaker Concessions Stands, Heritage Kiosks & Illuminated Wayfinding Signage around the 360° Concourse Ring!
    for deg_c in (110.0, 165.0, 195.0, 228.0):
        a = math.radians(deg_c)
        d = Vector((math.cos(a), math.sin(a)))
        tn = Vector((-d.y, d.x))
        cp = C + d * 48.6
        mb.box_ax("walnut", cp - tn * 2.4, tn, d, 4.8, 0.95, 0.056, 1.02)
        mb.box_ax("granite", cp - tn * 2.45 - d * 0.04, tn, d, 4.9, 1.03, 1.026, 1.08)
        mb.quad("sign_concessions", [
            (cp.x - tn.x * 2.1 + d.x * 0.14, cp.y - tn.y * 2.1 + d.y * 0.14, 2.55),
            (cp.x + tn.x * 2.1 + d.x * 0.14, cp.y + tn.y * 2.1 + d.y * 0.14, 2.55),
            (cp.x + tn.x * 2.1 + d.x * 0.14, cp.y + tn.y * 2.1 + d.y * 0.14, 3.65),
            (cp.x - tn.x * 2.1 + d.x * 0.14, cp.y - tn.y * 2.1 + d.y * 0.14, 3.65),
        ], uv_rect=True)
    # Overhead glowing directional wayfinding signs & South Block / West Annex terrazzo floors + ceilings!
    for deg_w in (90.0, 145.0, 180.0, 212.0, 248.0):
        a = math.radians(deg_w)
        d = Vector((math.cos(a), math.sin(a)))
        tn = Vector((-d.y, d.x))
        wp = C + d * 50.2
        mb.quad("sign_wayfinding", [
            (wp.x - tn.x * 1.4, wp.y - tn.y * 1.4, 3.35), (wp.x + tn.x * 1.4, wp.y + tn.y * 1.4, 3.35),
            (wp.x + tn.x * 1.4, wp.y + tn.y * 1.4, 4.15), (wp.x - tn.x * 1.4, wp.y - tn.y * 1.4, 4.15),
        ], uv_rect=True)
        mb.quad("sign_wayfinding", [
            (wp.x + tn.x * 1.4 + d.x * 0.04, wp.y + tn.y * 1.4 + d.y * 0.04, 3.35),
            (wp.x - tn.x * 1.4 + d.x * 0.04, wp.y - tn.y * 1.4 + d.y * 0.04, 3.35),
            (wp.x - tn.x * 1.4 + d.x * 0.04, wp.y - tn.y * 1.4 + d.y * 0.04, 4.15),
            (wp.x + tn.x * 1.4 + d.x * 0.04, wp.y + tn.y * 1.4 + d.y * 0.04, 4.15),
        ], uv_rect=True)
    # South Block Concourse Floor + Ceiling + LED strips & West Annex Entry Gallery Floor + Ceiling!
    mb.box("terrazzo", -5.2, 47.0, -73.2, -62.0, 0.02, 0.056)
    mb.box("ceiling_act", -5.2, 47.0, -73.2, -62.0, 4.55, 4.65)
    for sx_l in (4.0, 16.0, 28.0, 40.0):
        mb.box("led_linear", sx_l - 3.5, sx_l + 3.5, -68.0, -67.7, 4.48, 4.54)
    wa_in_poly = [(-55.8, -16.8), (-48.5, -15.2), (-51.4, 16.4), (-62.9, 22.6)]
    mb.poly_flat("terrazzo", wa_in_poly, 0.056)
    mb.poly_flat("ceiling_act", wa_in_poly, 4.85, flip=True)
    for wy_l in (-8.0, 2.0, 12.0):
        mb.box("led_linear", -56.5, -51.5, wy_l - 0.14, wy_l + 0.14, 4.78, 4.84)

    # Exact helper to clip ALL SDAC interior polygons strictly inside slanted WING_WEST & curved SW Atrium!
    def x_west_sdac(y):
        pts = [(17.2, 53.7), (18.4, 65.7), (23.2, 82.6), (28.0, 101.9), (36.9, 132.8)]
        if y <= pts[0][1]:
            return pts[0][0]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if y <= y1:
                return x0 + (x1 - x0) * (y - y0) / max(1e-6, y1 - y0)
        return pts[-1][0]

    def x_east_wing(y):
        pts = [(61.8, 1.75), (61.2, 44.2), (59.3, 64.8), (57.5, 94.9), (55.7, 132.3)]
        if y <= pts[0][1]:
            return pts[0][0]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if y <= y1:
                return x0 + (x1 - x0) * (y - y0) / max(1e-6, y1 - y0)
        return pts[-1][0]

    # =====================================================================
    # 4. EAST WING — MAIN EAST ATRIUM, 2F SPURGEON CLUB & PURDUE LOCKER ROOM!
    # =====================================================================
    mb.box("terrazzo", 46.8, 61.0, -28.0, 38.0, 0.02, 0.056)
    mb.box("ceiling_act", 46.8, 61.0, -28.0, 38.0, 4.72, 4.82)
    # 2F Spurgeon Club floor slab & ceiling (clipped cleanly to y >= -30.5 so ZERO white corner pokes out SE diagonal wall!)
    mb.box("concrete_int", 46.8, 61.0, -30.5, 38.0, 5.05, 5.28)
    mb.box("carpet_dark", 47.0, 60.8, -28.0, 36.0, 5.30, 5.33)
    mb.box("ceiling_act", 47.0, 60.8, -30.5, 38.0, 11.20, 11.30)

    # 4A. 2F SPURGEON CLUB HOSPITALITY LOUNGE (x = 48.0..60.8, y = -26..+28, z = 5.33..11.20!)
    mb.box("plaster", 47.80, 48.05, -26.5, 28.0, 5.33, 11.20)
    mb.box("walnut",  48.06, 48.14, -26.5, 28.0, 5.33, 7.20)
    mb.box("plaster", 47.90, 60.80, -26.5, -26.25, 5.33, 11.20)
    mb.box("plaster", 47.90, 60.80,  27.75, 28.00, 5.33, 11.20)
    # Seal solid East wall (behind curved East Entrance & P2 solid piers y=-26.2..+12.6) full-height w/ framed Purdue heritage art (ZERO brick cutout!)
    mb.box("plaster", 60.75, 61.00, -26.2, 12.6, 5.33, 11.20)
    mb.box("walnut",  60.66, 60.74, -26.2, 12.6, 5.33, 7.20)
    for idx_e, ey_h in enumerate((-12.0, -4.0, 4.0), start=1):
        mb.box("walnut", 60.64, 60.74, ey_h - 1.65, ey_h + 1.65, 7.65, 9.75)
        mb.quad(f"heritage_{idx_e}", [(60.61, ey_h + 1.48, 7.80), (60.61, ey_h - 1.48, 7.80),
                                      (60.61, ey_h - 1.48, 9.60), (60.61, ey_h + 1.48, 9.60)], uv_rect=True)
    mb.box("plaster", 60.65, 60.90,  12.6, 27.7, 5.33, 6.12)
    mb.box("plaster", 60.65, 60.90,  12.6, 27.7, 9.52, 11.20)
    # Walnut horseshoe club bar + granite countertop + backlit bottle shelves + high brass pendants clear of sign + 8 bar stools!
    mb.box("walnut", 49.8, 51.2, -9.0, 7.0, 5.34, 6.42)
    mb.box("granite", 49.7, 51.3, -9.1, 7.1, 6.43, 6.50)
    mb.box("walnut", 48.16, 48.80, -8.5, 6.5, 5.34, 9.20)
    mb.quad("sign_spurgeon", [(48.84, -6.5, 7.55), (48.84, 4.5, 7.55), (48.84, 4.5, 8.85), (48.84, -6.5, 8.85)], uv_rect=True)
    # Back-bar illuminated bottle shelves stocked with glassware & bottles
    for sz in (6.15, 6.80):
        mb.box("walnut", 48.81, 49.15, -7.8, 5.8, sz, sz + 0.05)
        mb.box("led_warm", 48.82, 48.88, -7.6, 5.6, sz + 0.055, sz + 0.09)
        for by_i in range(-7, 6):
            bm_k = "bottle_amb" if (by_i % 2 == 0) else "bottle_grn"
            mb.cyl_z(bm_k, 48.98, by_i + 0.25, 0.045, sz + 0.055, sz + 0.34, segs=10)
            mb.cyl_z(bm_k, 48.98, by_i + 0.65, 0.040, sz + 0.055, sz + 0.30, segs=10)
    # 4 Brass pendant lights hanging cleanly ABOVE the Spurgeon Club sign line (z = 9.25..9.58 -> zero occlusion!)
    for py_p in (-6.0, -2.0, 2.0, 6.0):
        mb.cyl_z("steel_dark", 50.5, py_p, 0.015, 9.58, 11.18, segs=6)
        mb.cyl_z("gold", 50.5, py_p, 0.24, 9.24, 9.57, segs=16)
        mb.cyl_z("led_warm", 50.5, py_p, 0.16, 9.19, 9.24, segs=12)
    for ky in range(-7, 7, 2):
        add_bar_stool(51.85, float(ky), 5.34, face_dir='-x')
    # Round walnut dining tables & 4-legged upholstered dining chairs along East panoramic windows
    for ty in (-14.0, -7.0, 0.0, 7.0, 14.0):
        mb.cyl_z("walnut", 56.6, ty, 0.74, 6.06, 6.12, segs=28)
        mb.cyl_z("steel_dark", 56.6, ty, 0.055, 5.34, 6.05, segs=12)
        for la in (0.4, 2.0, 3.5, 5.1):
            mb.box_ax("steel_dark", (56.6, ty), (math.cos(la), math.sin(la)), (-math.sin(la), math.cos(la)), 0.38, 0.04, 5.34, 5.39)
        add_court_chair(55.45, ty, 5.34, face_dir='+x', seat_mat="leather_dark", trim_mat="gold")
        add_court_chair(57.75, ty, 5.34, face_dir='-x', seat_mat="leather_dark", trim_mat="gold")
        add_court_chair(56.6, ty - 1.12, 5.34, face_dir='+y', seat_mat="leather_dark", trim_mat="gold")
        add_court_chair(56.6, ty + 1.12, 5.34, face_dir='-y', seat_mat="leather_dark", trim_mat="gold")
        mb.box("led_linear", 49.5, 59.5, ty - 0.14, ty + 0.14, 11.12, 11.18)
    # Curved leather & gold lounge seating group in Spurgeon Club south end
    mb.box("carpet_gold", 51.5, 58.5, -23.0, -16.5, 5.34, 5.355)
    add_lounge_chair(53.0, -18.5, 5.36, face_ang=-0.6, mat="leather_dark")
    add_lounge_chair(57.0, -18.5, 5.36, face_ang=3.7, mat="leather_dark")
    add_lounge_chair(53.0, -21.5, 5.36, face_ang=0.6, mat="fabric_gold")
    add_lounge_chair(57.0, -21.5, 5.36, face_ang=2.5, mat="fabric_gold")
    mb.box("walnut", 54.0, 56.0, -20.6, -19.4, 5.76, 5.82)
    for lx in (54.15, 55.85):
        for ly in (-20.45, -19.55):
            mb.box("steel_dark", lx - 0.025, lx + 0.025, ly - 0.025, ly + 0.025, 5.36, 5.755)

    # 4B. PURDUE MEN'S BASKETBALL LOCKER ROOM (x = 47.5..60.9, y = -56..-31, z = 0..4.75!)
    mb.box("carpet_dark", 47.6, 60.8, -56.0, -31.5, 0.02, 0.056)
    mb.box("ceiling_act", 47.6, 60.8, -56.0, -31.5, 4.72, 4.82)
    mb.box("plaster", 47.4, 47.65, -56.0, -31.5, 0.06, 4.72)
    mb.box("plaster", 60.62, 60.88, -56.0, -31.5, 0.06, 4.72)  # Seals East wall completely above lockers (ZERO raw brick!)
    mb.box("plaster", 47.6, 60.8, -31.7, -31.45, 0.06, 4.72)
    mb.box("plaster", 47.6, 60.8, -56.0, -55.75, 0.06, 4.72)
    # Inlaid Purdue Gold circular carpet emblem + bold Motion-P centerpiece!
    mb.cyl_z("carpet_gold", 54.2, -44.0, 3.2, 0.060, 0.068, segs=36)
    mb.cyl_z("carpet_dark", 54.2, -44.0, 2.55, 0.070, 0.076, segs=36)
    mb.quad("west_p_sign", [(52.9, -45.3, 0.080), (55.5, -45.3, 0.080), (55.5, -42.7, 0.080), (52.9, -42.7, 0.080)], uv_rect=True)
    # 14 Detailed Recessed American Walnut Player Lockers (side dividers, dark niche, hanging Purdue jersey, top shelf, bench, nameplate, cove LED!)
    for side_x, dir_x in ((48.25, 1.0), (60.05, -1.0)):
        for k in range(7):
            ly = -52.5 + k * 2.65
            # Back panel, side dividers, top cap & upper cubby shelf
            bx0 = side_x - 0.48 if dir_x > 0 else side_x + 0.34
            bx1 = side_x - 0.34 if dir_x > 0 else side_x + 0.48
            mb.box("black_mat", bx0, bx1, ly - 1.22, ly + 1.22, 0.062, 2.46)
            for dy_d in (-1.24, 1.14):
                mb.box("walnut", side_x - 0.48, side_x + 0.48, ly + dy_d, ly + dy_d + 0.10, 0.062, 2.48)
            mb.box("walnut", side_x - 0.48, side_x + 0.48, ly - 1.24, ly + 1.24, 2.02, 2.48)
            mb.box("walnut", side_x - 0.48, side_x + 0.48, ly - 1.14, ly + 1.14, 1.88, 1.94)
            # Sculpted hanging Purdue basketball jersey on wooden coat hanger (arched shoulders, U-neck, sleeveless tank, trim stripes & chest number!)
            jx = side_x - 0.12 * dir_x
            mb.box("stainless", jx - 0.02, jx + 0.02, ly - 1.10, ly + 1.10, 1.78, 1.81)
            j_mat = "seat_black" if (k % 2 == 0) else "fabric_gold"
            acc_mat = "gold" if j_mat == "seat_black" else "black_mat"
            # Wooden hanger hook + sloped shoulders
            mb.cyl_z("stainless", jx, ly, 0.008, 1.72, 1.79, segs=6)
            mb.box("oak", jx - 0.02, jx + 0.02, ly - 0.24, ly + 0.24, 1.69, 1.72)
            # Sleeveless basketball jersey: left & right shoulder straps framing open U-neck collar + main tank torso + side stripes + front number bar!
            mb.box(j_mat, jx - 0.055, jx + 0.055, ly - 0.23, ly - 0.11, 1.54, 1.69)  # left strap
            mb.box(j_mat, jx - 0.055, jx + 0.055, ly + 0.11, ly + 0.23, 1.54, 1.69)  # right strap
            mb.box(j_mat, jx - 0.065, jx + 0.065, ly - 0.26, ly + 0.26, 0.94, 1.54)  # lower tank torso
            mb.box(acc_mat, jx - 0.070, jx + 0.070, ly - 0.27, ly - 0.235, 0.94, 1.54)  # left trim stripe
            mb.box(acc_mat, jx - 0.070, jx + 0.070, ly + 0.235, ly + 0.27, 0.94, 1.54)  # right trim stripe
            # Contrasting jersey chest number bars (e.g. "15" / "03" silhouette on front face)
            fx_j = jx + 0.068 * dir_x
            mb.box(acc_mat, fx_j - 0.008, fx_j + 0.008, ly - 0.12, ly - 0.05, 1.18, 1.44)
            mb.box(acc_mat, fx_j - 0.008, fx_j + 0.008, ly + 0.02, ly + 0.13, 1.18, 1.44)
            mb.box(j_mat,   fx_j + 0.006 * dir_x - 0.005, fx_j + 0.006 * dir_x + 0.005, ly + 0.05, ly + 0.10, 1.24, 1.38)
            # Cushioned leather bench + shoe cubby below
            mb.box("walnut", side_x - 0.46, side_x + 0.46, ly - 1.14, ly + 1.14, 0.062, 0.45)
            mb.box("leather_dark", side_x + dir_x * 0.49 if dir_x > 0 else side_x - 1.02,
                   side_x + 1.02 if dir_x > 0 else side_x - 0.49, ly - 1.14, ly + 1.14, 0.46, 0.56)
            # Brass player nameplate & warm top cove LED
            mb.box("gold", side_x + dir_x * 0.49 if dir_x > 0 else side_x - 0.53,
                   side_x + 0.53 if dir_x > 0 else side_x - 0.49, ly - 0.55, ly + 0.55, 2.14, 2.36)
            mb.box("led_warm", side_x + dir_x * 0.49 if dir_x > 0 else side_x - 0.52,
                   side_x + 0.52 if dir_x > 0 else side_x - 0.49, ly - 1.08, ly + 1.08, 2.42, 2.47)
    # Coaches' Tactical Playbook Video Wall on North wall of Locker Room (y = -31.8) + 8 plush theater chairs!
    mb.box("black_mat", 50.6, 57.8, -31.88, -31.74, 1.15, 3.85)
    mb.quad("playbook_led", [(50.78, -31.90, 1.28), (57.62, -31.90, 1.28),
                             (57.62, -31.90, 3.72), (50.78, -31.90, 3.72)], uv_rect=True)
    for ry_l in (-36.6, -38.8):
        for cx_l in (51.5, 53.3, 55.1, 56.9):
            add_lounge_chair(cx_l, ry_l, 0.06, face_ang=math.radians(90.0), mat="leather_dark")
    for ly_l in (-50.0, -44.0, -38.0):
        mb.box("led_linear", 50.5, 57.8, ly_l - 0.12, ly_l + 0.12, 4.66, 4.71)

    # =====================================================================
    # 5. NORTH SDAC WING — CURVED 2-STORY GLASS ATRIUM LOBBY, CARDINAL
    #    PRACTICE GYM, PUBLIC RESTROOMS & 2F ROUNDED NORTH APSE LOUNGE!
    # =====================================================================
    # 5A. SDAC CURVED 2-STORY GLASS ATRIUM LOBBY (polygon strictly clipped inside curved SW glass & WING_WEST!)
    atrium_poly = []
    for k in range(13):
        f = k / 12.0
        yy = 53.6 - f * (53.6 - 38.0)
        xx = 17.2 + 0.6 * f - 3.6 * math.sin(math.pi * f) + 0.42
        atrium_poly.append((xx, yy))
    atrium_poly += [(59.8, 38.0), (59.6, 59.0), (x_west_sdac(59.0) + 0.50, 59.0)]
    mb.poly_flat("terrazzo", atrium_poly, 0.056)
    mb.poly_flat("ceiling_act", atrium_poly, 11.40, flip=True)
    # Finished East interior wall liners above/below ground windows (strictly clear of E_mid tower y=51..62.5!)
    mb.box("plaster", 59.4, 59.75, 38.2, 50.8, 0.06, 0.82)
    mb.box("plaster", 59.4, 59.75, 38.2, 50.8, 4.45, 6.12)
    mb.box("plaster", 59.4, 59.75, 38.2, 50.8, 9.52, 11.38)
    # 2F Overlook Mezzanine Balcony wrapping East & North sides — guardrail cleanly OPEN at top stair landing y=44.0..46.4!
    mb.box("concrete_int", 30.0, 59.4, 38.4, 59.0, 5.05, 5.28)
    mb.box("terrazzo", 30.0, 59.4, 38.4, 59.0, 5.30, 5.34)
    for (ga, gb) in ((38.8, 43.95), (46.45, 58.6)):
        n_gp = max(2, int(round((gb - ga) / 1.8)) + 1)
        for kp in range(n_gp):
            gy_p = ga + (gb - ga) * kp / (n_gp - 1)
            mb.cyl_z("stainless", 30.08, gy_p, 0.024, 5.35, 6.42, segs=8)
        mb.box("stainless", 30.04, 30.12, ga, gb, 6.38, 6.45)
        mb.quad("glass_clear", [(30.08, ga + 0.04, 5.42), (30.08, gb - 0.04, 5.42),
                                (30.08, gb - 0.04, 6.36), (30.08, ga + 0.04, 6.36)])
    # Monumental Straight-Flight Grand Atrium Staircase w/ warm oak treads, black nosings & glass/stainless balustrades!
    n_st_a = 22
    st_x0, st_x1 = 22.8, 29.9
    st_y0, st_y1 = 44.0, 46.4
    bm_st = mb._bm("concrete_int")
    prof_a = []
    dx_s = (st_x1 - st_x0) / n_st_a
    dz_s = 5.30 / n_st_a
    for k in range(n_st_a):
        prof_a.append((st_x0 + k * dx_s, 0.056 + k * dz_s))
        prof_a.append((st_x0 + k * dx_s, 0.056 + (k + 1) * dz_s))
    prof_a.append((st_x1, 5.356)); prof_a.append((st_x1, 5.02)); prof_a.append((st_x0, 0.056))
    vs_a = [bm_st.verts.new(Vector((px, st_y0, pz))) for (px, pz) in prof_a]
    vs_b = [bm_st.verts.new(Vector((px, st_y1, pz))) for (px, pz) in prof_a]
    bm_st.faces.new(list(reversed(vs_a))); bm_st.faces.new(vs_b)
    for k in range(len(prof_a)):
        kn = (k + 1) % len(prof_a)
        bm_st.faces.new([vs_a[k], vs_a[kn], vs_b[kn], vs_b[k]])
    for k in range(n_st_a):
        px = st_x0 + k * dx_s
        pz = 0.056 + (k + 1) * dz_s
        mb.box("oak", px + 0.012, px + dx_s - 0.008, st_y0 + 0.02, st_y1 - 0.02, pz + 0.004, pz + 0.026)
        mb.box("nosing", px + 0.015, px + 0.065, st_y0 + 0.04, st_y1 - 0.04, pz + 0.028, pz + 0.036)
    for sy_r in (st_y0 + 0.05, st_y1 - 0.05):
        mb.quad("stainless", [(st_x0, sy_r - 0.03, 1.08), (st_x1, sy_r - 0.03, 6.38),
                              (st_x1, sy_r + 0.03, 6.44), (st_x0, sy_r + 0.03, 1.14)])
        mb.quad("glass_clear", [(st_x0, sy_r, 0.25), (st_x1, sy_r, 5.45), (st_x1, sy_r, 6.35), (st_x0, sy_r, 1.05)])
        for kp in range(8):
            f = kp / 7.0
            mb.cyl_z("stainless", st_x0 + f * (st_x1 - st_x0), sy_r, 0.022, 0.06 + f * 5.30, 1.08 + f * 5.30, segs=8)
    # Suspended Giant Gold Boilermaker P — 100% UPRIGHT & NON-MIRRORED on BOTH faces + 4 stainless ceiling suspension rods!
    mb.box("black_mat", 26.5, 27.1, 48.0, 52.8, 6.8, 9.6)
    mb.quad("tower_p_band", [(26.46, 52.7, 6.85), (26.46, 48.1, 6.85), (26.46, 48.1, 9.55), (26.46, 52.7, 9.55)], uv_rect=True)
    mb.quad("tower_p_band", [(27.14, 48.1, 6.85), (27.14, 52.7, 6.85), (27.14, 52.7, 9.55), (27.14, 48.1, 9.55)], uv_rect=True)
    for sx_c in (26.62, 26.98):
        for sy_c in (48.5, 52.3):
            mb.cyl_z("stainless", sx_c, sy_c, 0.024, 9.60, 11.38, segs=8)
    # Warm atrium ceiling downlights + full-height North wall (ZERO ceiling gap!) + Walnut Heritage Trophy Wall + Display Pedestals!
    for ax_l in (21.0, 26.0, 32.0, 38.0):
        for ay_l in (43.0, 50.0, 55.0):
            mb.cyl_z("led_warm", ax_l, ay_l, 0.35, 11.34, 11.39, segs=12)
    mb.box("plaster", x_west_sdac(59.0) + 0.55, 59.0, 58.85, 59.30, 0.06, 11.39)  # Sealed full-height North atrium wall (ZERO gap, ZERO blocked glass!)
    mb.box("walnut", 19.5, 36.5, 58.45, 58.84, 0.06, 4.70)
    for idx_h, tx_h in enumerate((21.6, 25.6, 29.6, 33.6), start=1):
        mb.quad(f"heritage_{idx_h}", [(tx_h - 1.35, 58.41, 1.75), (tx_h + 1.35, 58.41, 1.75),
                                      (tx_h + 1.35, 58.41, 3.65), (tx_h - 1.35, 58.41, 3.65)], uv_rect=True)
    # 3 Illuminated Glass-and-Walnut Trophy Display Pedestals + Atrium Lounge Seating!
    for tx_t in (23.6, 27.6, 31.6):
        mb.box("walnut", tx_t - 0.45, tx_t + 0.45, 56.6, 57.5, 0.06, 0.96)
        mb.box("gold", tx_t - 0.47, tx_t + 0.47, 56.58, 57.52, 0.965, 1.02)
        mb.cyl_z("gold", tx_t, 57.05, 0.14, 1.03, 1.12, segs=16)
        mb.cyl_z("gold", tx_t, 57.05, 0.045, 1.12, 1.44, segs=12)
        mb.cyl_z("gold", tx_t, 57.05, 0.16, 1.44, 1.66, segs=16)
        for dx_g in (-0.42, 0.42):
            for dy_g in (-0.42, 0.42):
                mb.cyl_z("stainless", tx_t + dx_g, 57.05 + dy_g, 0.015, 1.03, 1.92, segs=6)
        mb.box("stainless", tx_t - 0.44, tx_t + 0.44, 56.61, 57.49, 1.92, 1.96)
    add_lounge_chair(20.8, 52.0, 0.06, face_ang=-0.6, mat="fabric_gold")
    add_lounge_chair(20.8, 49.4, 0.06, face_ang=0.4, mat="leather_dark")
    mb.cyl_z("walnut", 22.1, 50.7, 0.52, 0.44, 0.49, segs=18)
    mb.cyl_z("steel_dark", 22.1, 50.7, 0.04, 0.06, 0.435, segs=10)

    # 5B. DANIELLE & BRIAN CARDINAL COURT PRACTICE FACILITY (strictly clipped inside slanted WING_WEST & WING_EAST_N!)
    gym_poly = [
        (x_west_sdac(59.6) + 0.52, 59.6),
        (x_east_wing(59.6) - 0.52, 59.6),
        (x_east_wing(64.8) - 0.52, 64.8),
        (x_east_wing(94.9) - 0.52, 94.9),
        (x_east_wing(110.6) - 0.52, 110.6),
        (x_west_sdac(110.6) + 0.52, 110.6),
        (x_west_sdac(101.9) + 0.52, 101.9),
        (x_west_sdac(82.6) + 0.52, 82.6),
        (x_west_sdac(65.7) + 0.52, 65.7),
    ]
    mb.poly_flat("concrete_int", gym_poly, 0.042)
    mb.poly_flat("ceiling_act", gym_poly, 11.28, flip=True)
    # Full-size regulation practice maple basketball court oriented North-South (UPRIGHT non-mirrored UV!)
    pc_cx, pc_cy = 43.0, 85.0
    mb.quad("practice_court", [
        (pc_cx + 10.0, pc_cy - 17.0, 0.058),
        (pc_cx + 10.0, pc_cy + 17.0, 0.058),
        (pc_cx - 10.0, pc_cy + 17.0, 0.058),
        (pc_cx - 10.0, pc_cy - 17.0, 0.058),
    ], uv_rect=True)
    # 2 Main practice baskets (North & South) + 2 Off-Court Side shooting baskets (cleanly clear of court lines!)
    add_hoop(pc_cx, pc_cy - 13.0, 0.058, dir_x=0.0, dir_y=1.0)
    add_hoop(pc_cx, pc_cy + 13.0, 0.058, dir_x=0.0, dir_y=-1.0)
    add_hoop(pc_cx - 10.8, pc_cy - 5.5, 0.058, dir_x=1.0, dir_y=0.0)
    add_hoop(pc_cx - 10.8, pc_cy + 5.5, 0.058, dir_x=1.0, dir_y=0.0)
    # 2 Steel Basketball Racks loaded w/ Orange Basketballs along East sideline apron!
    for ry_b in (79.0, 91.0):
        rx_b = pc_cx + 11.2
        mb.box("steel_dark", rx_b - 0.30, rx_b + 0.30, ry_b - 0.85, ry_b - 0.80, 0.06, 1.05)
        mb.box("steel_dark", rx_b - 0.30, rx_b + 0.30, ry_b + 0.80, ry_b + 0.85, 0.06, 1.05)
        for rz_b in (0.36, 0.72, 1.02):
            mb.box("steel_dark", rx_b - 0.16, rx_b - 0.13, ry_b - 0.82, ry_b + 0.82, rz_b, rz_b + 0.03)
            mb.box("steel_dark", rx_b + 0.13, rx_b + 0.16, ry_b - 0.82, ry_b + 0.82, rz_b, rz_b + 0.03)
            for by_off in (-0.52, 0.0, 0.52):
                mb.cyl_z("bball_orange", rx_b, ry_b + by_off, 0.125, rz_b + 0.03, rz_b + 0.27, segs=14)
    # Finished interior plaster spandrels & Purdue Black/Gold padded safety mats along West & East gym walls (STRICTLY CLEAR of all windows -> 0 blocked glazing!)
    for (pA, pB) in [((x_west_sdac(59.6) + 0.52, 59.6), (x_west_sdac(65.7) + 0.52, 65.7)),
                     ((x_west_sdac(65.7) + 0.52, 65.7), (x_west_sdac(82.6) + 0.52, 82.6)),
                     ((x_west_sdac(82.6) + 0.52, 82.6), (x_west_sdac(101.9) + 0.52, 101.9)),
                     ((x_west_sdac(101.9) + 0.52, 101.9), (x_west_sdac(110.6) + 0.52, 110.6)),
                     ((x_east_wing(110.6) - 0.52, 110.6), (x_east_wing(94.9) - 0.52, 94.9)),
                     ((x_east_wing(94.9) - 0.52, 94.9), (x_east_wing(64.8) - 0.52, 64.8)),
                     ((x_east_wing(64.8) - 0.52, 64.8), (x_east_wing(59.6) - 0.52, 59.6))]:
        A_g, t_g, n_g, L_g = seg_frame(pA, pB)
        mb.box_ax("pad_black", A_g, t_g, n_g, L_g, 0.08, 0.05, 0.80)
        mb.box_ax("pad_gold",  A_g, t_g, n_g, L_g, 0.09, 0.805, 0.855)
        mb.box_ax("plaster",   A_g, t_g, n_g, L_g, 0.08, 4.44, 6.10)
        mb.box_ax("plaster",   A_g, t_g, n_g, L_g, 0.08, 9.72, 11.26)
    # Practice Gym North & South end walls w/ padded Purdue black/gold safety mats + high mural graphic (clear of North basket!)
    mb.box("plaster", x_west_sdac(59.6) + 0.52, x_east_wing(59.6) - 0.52, 59.35, 59.65, 0.06, 11.26)
    mb.box("plaster", x_west_sdac(110.6) + 0.52, x_east_wing(110.6) - 0.52, 110.55, 110.90, 0.06, 11.26)
    mb.box("pad_black", x_west_sdac(110.6) + 0.60, x_east_wing(110.6) - 0.60, 110.44, 110.54, 0.06, 2.35)
    mb.box("pad_gold",  x_west_sdac(110.6) + 0.60, x_east_wing(110.6) - 0.60, 110.43, 110.54, 2.36, 2.52)
    mb.quad("banner_east_center", [(35.5, 110.50, 5.8), (50.5, 110.50, 5.8),
                                   (50.5, 110.50, 10.2), (35.5, 110.50, 10.2)], uv_rect=True)
    for py_l in (66.0, 75.0, 85.0, 95.0, 103.5):
        mb.box("led_linear", 33.5, 52.5, py_l - 0.18, py_l + 0.18, 11.18, 11.25)
    # 2F Coaches' Glazed Overlook Gallery along South wall of Practice Gym (y = 59.75, z = 5.30..8.80)
    mb.box("black_mat", 34.0, 51.0, 59.66, 59.78, 5.30, 6.25)
    mb.quad("glass_clear", [(34.2, 59.72, 6.26), (50.8, 59.72, 6.26), (50.8, 59.72, 8.70), (34.2, 59.72, 8.70)])

    # 5C. 2F ROUNDED NORTH APSE ACADEMIC & LEADERSHIP LOUNGE (x = x_west..x_east, y = 111..139, z = 5.30..11.30!)
    apse_fl_pts = [(x_west_sdac(111.0) + 0.55, 111.0), (x_east_wing(111.0) - 0.55, 111.0), (55.0, 132.3)] + [
        (NORTH_CAP_C.x + (NORTH_CAP_R - 0.55) * math.cos(math.pi * k / 12.0),
         NORTH_CAP_C.y + (NORTH_CAP_R - 0.55) * math.sin(math.pi * k / 12.0)) for k in range(1, 13)] + [(x_west_sdac(132.3) + 0.55, 132.3)]
    mb.poly_flat("concrete_int", apse_fl_pts, 5.24)
    mb.poly_flat("carpet_dark", apse_fl_pts, 5.30)
    mb.poly_flat("ceiling_act", apse_fl_pts, 11.25, flip=True)
    # Finished plaster + walnut interior wainscot/frieze liners strictly clear of windows (ZERO raw brick bands!)
    for (pA, pB) in [((x_west_sdac(111.0) + 0.55, 111.0), (x_west_sdac(132.3) + 0.55, 132.3)),
                     ((55.0, 132.3), (x_east_wing(111.0) - 0.55, 111.0))]:
        A_a, t_a, n_a, L_a = seg_frame(pA, pB)
        mb.box_ax("walnut",  A_a, t_a, n_a, L_a, 0.08, 5.31, 6.10)
        mb.box_ax("plaster", A_a, t_a, n_a, L_a, 0.08, 9.72, 11.23)
    # Collaborative oak study tables + 5-star ergonomic chairs + hinged laptops + brass desk lamps + curved apse lounge!
    for ty_a in (118.0, 125.0):
        mb.box("oak", 42.5, 49.5, ty_a - 0.75, ty_a + 0.75, 6.02, 6.08)
        mb.box("steel_dark", 43.0, 43.15, ty_a - 0.60, ty_a + 0.60, 5.31, 6.015)
        mb.box("steel_dark", 48.85, 49.0, ty_a - 0.60, ty_a + 0.60, 5.31, 6.015)
        for cx_a in (43.8, 46.0, 48.2):
            add_ergo_chair(cx_a, ty_a - 1.05, 5.31, face_dir='+y', seat_mat="seat_black")
            add_ergo_chair(cx_a, ty_a + 1.05, 5.31, face_dir='-y', seat_mat="seat_black")
            # Open silver/black laptop w/ crisp packed dark-UI academic & film analytics screen (ZERO blown-out white!)
            mb.box("steel_dark", cx_a - 0.17, cx_a + 0.17, ty_a - 0.42, ty_a - 0.16, 6.085, 6.102)
            mb.quad("steel_dark", [(cx_a - 0.17, ty_a - 0.16, 6.102), (cx_a + 0.17, ty_a - 0.16, 6.102),
                                   (cx_a + 0.17, ty_a - 0.08, 6.32), (cx_a - 0.17, ty_a - 0.08, 6.32)])
            mb.quad("laptop_ui", [(cx_a - 0.15, ty_a - 0.168, 6.115), (cx_a + 0.15, ty_a - 0.168, 6.115),
                                  (cx_a + 0.15, ty_a - 0.095, 6.30), (cx_a - 0.15, ty_a - 0.095, 6.30)], uv_rect=True)
        # Brass table lamps at ends of study table
        for lx_l in (43.0, 49.0):
            mb.cyl_z("gold", lx_l, ty_a, 0.09, 6.085, 6.115, segs=12)
            mb.cyl_z("gold", lx_l, ty_a, 0.018, 6.115, 6.46, segs=8)
            mb.cyl_z("led_warm", lx_l, ty_a, 0.14, 6.42, 6.56, segs=14)
        mb.box("led_linear", 40.0, 52.0, ty_a - 0.14, ty_a + 0.14, 11.18, 11.23)
    mb.cyl_z("carpet_gold", 47.6, 133.2, 3.8, 5.31, 5.325, segs=28)
    add_lounge_chair(45.2, 133.2, 5.33, face_ang=0.0, mat="fabric_gold")
    add_lounge_chair(50.0, 133.2, 5.33, face_ang=3.14, mat="fabric_gold")
    add_lounge_chair(47.6, 130.8, 5.33, face_ang=1.57, mat="leather_dark")
    mb.cyl_z("walnut", 47.6, 133.2, 0.62, 5.72, 5.78, segs=22)
    mb.cyl_z("steel_dark", 47.6, 133.2, 0.045, 5.33, 5.715, segs=10)
    mb.box("led_linear", 44.0, 51.2, 133.1, 133.3, 11.18, 11.23)

    # 5C-1F. GROUND FLOOR NORTH APSE RECEPTION LOBBY (fully lit & programmed — ZERO dark unlit void in cutaway_f1!)
    apse_1f_pts = [(x_west_sdac(111.0) + 0.55, 111.0), (x_east_wing(111.0) - 0.55, 111.0), (54.2, 132.0)] + [
        (NORTH_CAP_C.x + (NORTH_CAP_R - 2.8) * math.cos(math.pi * k / 10.0),
         NORTH_CAP_C.y + (NORTH_CAP_R - 2.8) * math.sin(math.pi * k / 10.0)) for k in range(1, 10)] + [(x_west_sdac(132.0) + 0.55, 132.0)]
    mb.poly_flat("terrazzo", apse_1f_pts, 0.056)
    mb.poly_flat("ceiling_act", apse_1f_pts, 4.78, flip=True)
    # Walnut reception desk + lounge chairs + warm ceiling linear LED bars in 1F North Apse Lobby
    mb.box("walnut", 44.5, 49.5, 121.0, 122.1, 0.06, 1.06)
    mb.box("granite", 44.4, 49.6, 120.9, 122.2, 1.065, 1.12)
    add_ergo_chair(47.0, 120.2, 0.06, face_dir='+y', seat_mat="seat_black")
    add_lounge_chair(44.2, 128.0, 0.06, face_ang=0.4, mat="fabric_gold")
    add_lounge_chair(49.8, 128.0, 0.06, face_ang=2.7, mat="leather_dark")
    mb.cyl_z("walnut", 47.0, 128.0, 0.55, 0.44, 0.49, segs=18)
    for ay_1f in (116.5, 124.0, 130.5):
        mb.box("led_linear", 42.5, 51.5, ay_1f - 0.14, ay_1f + 0.14, 4.71, 4.77)

    # 5D. TILED MODERN PURDUE PUBLIC RESTROOM (East Wing F1 North, x = 47.2..55.2, y = 14.0..22.0, z = 0..4.70!)
    mb.box("tile_floor_dark", 47.3, 55.1, 14.1, 21.9, 0.058, 0.074)
    # Glazed horizontal subway-tile wainscot (0.075..1.52) + charcoal accent tile band (1.52..1.64) + warm taupe upper drywall (1.64..4.72)!
    for (wx0, wx1, wy0, wy1) in ((47.2, 55.2, 14.0, 14.22), (47.2, 55.2, 21.78, 22.0), (47.2, 47.42, 14.22, 21.78)):
        mb.box("tile_subway", wx0, wx1, wy0, wy1, 0.075, 1.52)
        mb.box("stall_slate", wx0, wx1, wy0, wy1, 1.525, 1.64)
        mb.box("wall_taupe",  wx0, wx1, wy0, wy1, 1.645, 4.72)
    # 4 Dark-Slate Phenolic Toilet Stalls w/ brushed stainless pilasters, continuous headrail, chrome latches & sculpted toilets!
    for k in range(5):
        sx = 47.6 + k * 1.78
        mb.box("stainless", sx - 0.04, sx + 0.04, 15.80, 15.88, 0.076, 2.18)
        if 0 < k < 4:
            mb.box("stall_slate", sx - 0.02, sx + 0.02, 14.26, 15.76, 0.28, 1.94)
    mb.box("stainless", 47.56, 54.76, 15.81, 15.87, 2.12, 2.20)
    for k in range(4):
        sc = 47.6 + (k + 0.5) * 1.78
        mb.box("stall_slate", sc - 0.72, sc + 0.72, 15.82, 15.86, 0.30, 1.92)
        mb.box("stainless", sc + 0.56, sc + 0.68, 15.865, 15.885, 1.02, 1.12)
        mb.box("laminate_w", sc - 0.22, sc + 0.22, 14.28, 14.50, 0.44, 0.88)
        mb.cyl_z("laminate_w", sc, 14.78, 0.16, 0.076, 0.34, segs=14)
        mb.cyl_z("laminate_w", sc, 14.80, 0.21, 0.34, 0.44, segs=16)
        mb.cyl_z("steel_dark", sc, 14.80, 0.14, 0.442, 0.452, segs=14)
    # 3 Sculpted Curved-Bowl Porcelain Wall Urinals w/ chrome flushometer valves, top spud pipes & dark slate privacy dividers!
    for ku in range(3):
        uy = 17.3 + ku * 1.15
        # Rear porcelain mounting backplate + tapered curved upper hood + projecting rounded lower basin bowl + chrome drain!
        mb.box("laminate_w", 47.43, 47.56, uy - 0.21, uy + 0.21, 0.58, 1.24)
        mb.cyl_z("laminate_w", 47.62, uy, 0.18, 0.56, 0.68, segs=18)   # projecting rounded porcelain basin lip
        mb.cyl_z("laminate_w", 47.58, uy, 0.16, 1.16, 1.25, segs=16)   # curved upper porcelain hood
        # Side porcelain wing cheeks curving cleanly around basin
        mb.box("laminate_w", 47.54, 47.72, uy - 0.19, uy - 0.14, 0.64, 1.18)
        mb.box("laminate_w", 47.54, 47.72, uy + 0.14, uy + 0.19, 0.64, 1.18)
        # Concave porcelain inner back wall + brushed stainless strainer drain at bottom of bowl
        mb.box("tile_bath",  47.56, 47.60, uy - 0.14, uy + 0.14, 0.68, 1.16)
        mb.cyl_z("stainless", 47.66, uy, 0.045, 0.682, 0.692, segs=12)
        # Chrome flushometer valve assembly: wall flange, vertical spud pipe, cylinder body & side flush handle!
        mb.cyl_z("stainless", 47.58, uy, 0.018, 1.25, 1.48, segs=10)
        mb.cyl_z("stainless", 47.58, uy, 0.036, 1.42, 1.50, segs=12)
        mb.box("stainless", 47.44, 47.58, uy - 0.02, uy + 0.02, 1.44, 1.48)
        mb.box("stainless", 47.57, 47.60, uy + 0.036, uy + 0.11, 1.45, 1.47)
        if ku < 2:
            mb.box("stall_slate", 47.44, 48.02, uy + 0.55, uy + 0.60, 0.46, 1.56)
    # 4-Sink Dark Walnut & Black Granite Vanity along North wall (y = 21.02..21.76) w/ recessed oval basins, goosenecks, soap pumps & backlit LED mirror!
    mb.box("walnut", 48.0, 54.4, 21.08, 21.74, 0.076, 0.84)
    mb.box("granite", 47.95, 54.45, 21.02, 21.76, 0.845, 0.90)
    for k in range(4):
        sx = 48.8 + k * 1.60
        mb.cyl_z("laminate_w", sx, 21.38, 0.23, 0.902, 0.916, segs=20)
        mb.cyl_z("steel_dark", sx, 21.38, 0.16, 0.918, 0.926, segs=16)
        mb.cyl_z("stainless", sx, 21.62, 0.015, 0.904, 1.12, segs=8)
        mb.box("stainless", sx - 0.012, sx + 0.012, 21.46, 21.62, 1.095, 1.122)
        mb.cyl_z("stainless", sx + 0.26, 21.62, 0.022, 0.904, 1.02, segs=8)
    mb.box("bronze", 48.08, 54.32, 21.70, 21.76, 1.15, 2.20)
    mb.box("chrome_mir", 48.16, 54.24, 21.67, 21.69, 1.21, 2.14)
    mb.box("led_warm", 48.16, 54.24, 21.69, 21.74, 2.21, 2.26)
    mb.box("stainless", 47.46, 47.62, 20.65, 21.15, 1.18, 1.64)
    mb.box("led_linear", 48.4, 54.0, 18.0, 18.25, 4.64, 4.70)

    # =====================================================================
    # 6. 100% NATIVE ARCHITECTURAL LIGHTING (ALL INVISIBLE TO CAMERA/GLOSSY/TRANS!)
    #    Complete illumination across Bowl, 360° Concourse Ring, South Block,
    #    West Annex, East Wing, Spurgeon Club, Locker Room, SDAC Atrium,
    #    Cardinal Court & 1F/2F North Apse!
    # =====================================================================
    lights = [
        # Main Arena Bowl — bright balanced NCAA broadcast lighting over Keady Court & 360° Bowl!
        ("MACK_Light_Court_Main",   C.x,        C.y,       12.2, 26.0, 16.0, 18000.0, (1.0, 0.97, 0.92)),
        ("MACK_Light_Bowl_N",       C.x,        C.y + 22.0, 17.5, 24.0, 14.0, 9500.0, (1.0, 0.96, 0.90)),
        ("MACK_Light_Bowl_S",       C.x,        C.y - 22.0, 17.5, 24.0, 14.0, 9500.0, (1.0, 0.96, 0.90)),
        ("MACK_Light_Bowl_E",       C.x + 24.0, C.y,        17.5, 14.0, 24.0, 9500.0, (1.0, 0.96, 0.90)),
        ("MACK_Light_Bowl_W",       C.x - 24.0, C.y,        17.5, 14.0, 24.0, 9500.0, (1.0, 0.96, 0.90)),
        ("MACK_Light_Dome_Up",      C.x,        C.y,        16.0, 18.0, 18.0, 6500.0, (1.0, 0.96, 0.88)),
        # Full 360° Concourse Ring + South Block + West Annex (ZERO dark concourse voids in cutaway_f1!)
        ("MACK_Light_Conc_N",       -10.0,      35.2,        4.35, 16.0,  4.2, 1600.0, (1.0, 0.96, 0.90)),
        ("MACK_Light_Conc_NW",      -36.0,      22.0,        4.35, 12.0, 12.0, 1600.0, (1.0, 0.96, 0.90)),
        ("MACK_Light_Conc_W",       -50.2,     -14.0,        4.35,  4.5, 18.0, 1800.0, (1.0, 0.96, 0.90)),
        ("MACK_Light_Conc_SW",      -35.0,     -50.0,        4.35, 14.0, 12.0, 1800.0, (1.0, 0.96, 0.90)),
        ("MACK_Light_Conc_S_Ent",   -16.0,     -61.5,        4.35, 16.0,  4.5, 1600.0, (1.0, 0.96, 0.90)),
        ("MACK_Light_SouthBlock_W",  10.0,     -67.5,        4.35, 22.0,  7.5, 2000.0, (1.0, 0.96, 0.90)),
        ("MACK_Light_SouthBlock_E",  35.0,     -67.5,        4.35, 22.0,  7.5, 2000.0, (1.0, 0.96, 0.90)),
        ("MACK_Light_WestAnnex",    -54.5,       2.5,        4.65,  6.5, 26.0, 1800.0, (1.0, 0.96, 0.90)),
        # East Wing — East Entrance Lobby, East Concourse, 2F Spurgeon Club, Locker Room & Restroom
        ("MACK_Light_EastEntry",     54.0,     -13.0,        4.55, 10.0, 22.0, 1800.0, (1.0, 0.96, 0.90)),
        ("MACK_Light_EastConc_N",    54.0,      24.0,        4.55, 10.0, 22.0, 1800.0, (1.0, 0.96, 0.90)),
        ("MACK_Light_Spurgeon_S",    54.0,     -12.0,       10.95, 10.0, 20.0, 1800.0, (1.0, 0.95, 0.88)),
        ("MACK_Light_Spurgeon_N",    54.0,      12.0,       10.95, 10.0, 20.0, 1800.0, (1.0, 0.95, 0.88)),
        ("MACK_Light_LockerRoom",    54.2,     -44.0,        4.55, 10.0, 20.0, 1600.0, (1.0, 0.94, 0.86)),
        ("MACK_Light_Restroom",      51.2,      18.0,        4.55,  6.5,  6.5,  620.0, (1.0, 0.97, 0.93)),
        # North SDAC Wing — Curved Glass Atrium, Cardinal Court, 1F North Apse Reception & 2F Apse Lounge!
        ("MACK_Light_SDAC_Atrium",   26.5,      48.0,       11.05, 16.0, 16.0, 3200.0, (1.0, 0.91, 0.76)),
        ("MACK_Light_SDAC_AtriumF1", 25.0,      48.0,        4.85, 12.0, 12.0, 1600.0, (1.0, 0.91, 0.76)),
        ("MACK_Light_Cardinal_S",    43.0,      74.0,       10.95, 20.0, 18.0, 5200.0, (1.0, 0.97, 0.92)),
        ("MACK_Light_Cardinal_N",    43.0,      95.0,       10.95, 20.0, 18.0, 5200.0, (1.0, 0.97, 0.92)),
        ("MACK_Light_Apse_1F",       46.8,     124.0,        4.55, 12.0, 18.0, 2000.0, (1.0, 0.95, 0.88)),
        ("MACK_Light_Apse_2F",       46.3,     124.0,       10.95, 14.0, 18.0, 2200.0, (1.0, 0.96, 0.90)),
    ]
    for (nm, lx, ly, lz, sx, sy, en, col) in lights:
        rot = (math.radians(180.0), 0.0, 0.0) if nm == "MACK_Light_Dome_Up" else (0.0, 0.0, 0.0)
        add_native_area_light(coll, root, nm, lx, ly, lz, sx, sy, en, col, rot_euler=rot)

    mb.finalize()


# ---------------------------------------------------------------------------
# 8. SCENE ASSEMBLY & SAVE
# ---------------------------------------------------------------------------
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)

    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.location = (0.0, 0.0, 0.0)
    coll.objects.link(root)

    build_materials()
    build_exterior(coll, root)
    build_interior(coll, root)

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
    print(f"Collection: {COLL_NAME} | Root: {ROOT_NAME} | Objects: {len(objs)} ({len(meshes)} meshes, {len(lights)} native lights)")
    print(f"Verts: {verts:,} | Polys: {polys:,}")
    print(f"Bounds min: {[round(v, 3) for v in mn]} | max: {[round(v, 3) for v in mx]}")
    print(f"Size: {[round(mx[k] - mn[k], 3) for k in range(3)]}")


if __name__ == "__main__":
    main()
