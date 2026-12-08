#!/usr/bin/env python3
"""
Purdue University Street Furniture & Infrastructure Kit Builder (Wave 0: lib_props)
Generates: modular/site/libraries/campus_props_library.blend
Audit out: audit/site/lib_props/

Self-contained Blender 5.3 script:
- Builds 23 architecturally faithful, local-origin (Z=0 ground contact) Purdue props
- Each prop lives in its own Asset Browser-marked collection with instance_offset=(0,0,0)
- All signage/map/wayfinding graphics are procedurally rasterized in NumPy and packed into the .blend
- Face counts cleanly engineered within ~400-4,000 faces per prop for campus-wide collection instancing
"""

import json
import math
import os
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parents[3]
OUT_BLEND = ROOT / "modular" / "site" / "libraries" / "campus_props_library.blend"
AUDIT_DIR = ROOT / "audit" / "site" / "lib_props"

# =============================================================================
# 1. SELF-CONTAINED ANTI-ALIASED SDF VECTOR FONT & GRAPHIC TEXTURE GENERATOR
# =============================================================================

# Clean geometric Highway-Gothic / Helvetica stroke definitions in [0, 1] x [0, 1]
# Coordinates: x left->right (0..1), y bottom->top (0..1)
GLYPH_STROKES = {
    "A": [((0.05, 0.0), (0.50, 1.0)), ((0.95, 0.0), (0.50, 1.0)), ((0.22, 0.36), (0.78, 0.36))],
    "B": [((0.12, 0.0), (0.12, 1.0)), ((0.12, 1.0), (0.68, 1.0)), ((0.68, 1.0), (0.86, 0.85)),
          ((0.86, 0.85), (0.86, 0.64)), ((0.86, 0.64), (0.68, 0.52)), ((0.12, 0.52), (0.72, 0.52)),
          ((0.72, 0.52), (0.90, 0.38)), ((0.90, 0.38), (0.90, 0.14)), ((0.90, 0.14), (0.72, 0.0)),
          ((0.72, 0.0), (0.12, 0.0))],
    "C": [((0.88, 0.82), (0.68, 1.0)), ((0.68, 1.0), (0.34, 1.0)), ((0.34, 1.0), (0.12, 0.80)),
          ((0.12, 0.80), (0.12, 0.20)), ((0.12, 0.20), (0.34, 0.0)), ((0.34, 0.0), (0.68, 0.0)),
          ((0.68, 0.0), (0.88, 0.18))],
    "D": [((0.12, 0.0), (0.12, 1.0)), ((0.12, 1.0), (0.62, 1.0)), ((0.62, 1.0), (0.88, 0.78)),
          ((0.88, 0.78), (0.88, 0.22)), ((0.88, 0.22), (0.62, 0.0)), ((0.62, 0.0), (0.12, 0.0))],
    "E": [((0.14, 0.0), (0.14, 1.0)), ((0.14, 1.0), (0.88, 1.0)), ((0.14, 0.52), (0.74, 0.52)),
          ((0.14, 0.0), (0.88, 0.0))],
    "F": [((0.14, 0.0), (0.14, 1.0)), ((0.14, 1.0), (0.88, 1.0)), ((0.14, 0.52), (0.74, 0.52))],
    "G": [((0.88, 0.82), (0.68, 1.0)), ((0.68, 1.0), (0.34, 1.0)), ((0.34, 1.0), (0.12, 0.80)),
          ((0.12, 0.80), (0.12, 0.20)), ((0.12, 0.20), (0.34, 0.0)), ((0.34, 0.0), (0.72, 0.0)),
          ((0.72, 0.0), (0.88, 0.18)), ((0.88, 0.18), (0.88, 0.46)), ((0.88, 0.46), (0.52, 0.46))],
    "H": [((0.14, 0.0), (0.14, 1.0)), ((0.86, 0.0), (0.86, 1.0)), ((0.14, 0.52), (0.86, 0.52))],
    "I": [((0.50, 0.0), (0.50, 1.0)), ((0.24, 1.0), (0.76, 1.0)), ((0.24, 0.0), (0.76, 0.0))],
    "J": [((0.80, 1.0), (0.80, 0.22)), ((0.80, 0.22), (0.60, 0.0)), ((0.60, 0.0), (0.30, 0.0)),
          ((0.30, 0.0), (0.14, 0.18))],
    "K": [((0.14, 0.0), (0.14, 1.0)), ((0.86, 1.0), (0.16, 0.46)), ((0.36, 0.60), (0.88, 0.0))],
    "L": [((0.16, 1.0), (0.16, 0.0)), ((0.16, 0.0), (0.88, 0.0))],
    "M": [((0.08, 0.0), (0.08, 1.0)), ((0.08, 1.0), (0.50, 0.34)), ((0.50, 0.34), (0.92, 1.0)),
          ((0.92, 1.0), (0.92, 0.0))],
    "N": [((0.14, 0.0), (0.14, 1.0)), ((0.14, 1.0), (0.86, 0.0)), ((0.86, 0.0), (0.86, 1.0))],
    "O": [((0.34, 1.0), (0.66, 1.0)), ((0.66, 1.0), (0.88, 0.80)), ((0.88, 0.80), (0.88, 0.20)),
          ((0.88, 0.20), (0.66, 0.0)), ((0.66, 0.0), (0.34, 0.0)), ((0.34, 0.0), (0.12, 0.20)),
          ((0.12, 0.20), (0.12, 0.80)), ((0.12, 0.80), (0.34, 1.0))],
    "P": [((0.14, 0.0), (0.14, 1.0)), ((0.14, 1.0), (0.68, 1.0)), ((0.68, 1.0), (0.88, 0.84)),
          ((0.88, 0.84), (0.88, 0.62)), ((0.88, 0.62), (0.68, 0.48)), ((0.68, 0.48), (0.14, 0.48))],
    "Q": [((0.34, 1.0), (0.66, 1.0)), ((0.66, 1.0), (0.88, 0.80)), ((0.88, 0.80), (0.88, 0.20)),
          ((0.88, 0.20), (0.66, 0.0)), ((0.66, 0.0), (0.34, 0.0)), ((0.34, 0.0), (0.12, 0.20)),
          ((0.12, 0.20), (0.12, 0.80)), ((0.12, 0.80), (0.34, 1.0)), ((0.58, 0.24), (0.94, -0.05))],
    "R": [((0.14, 0.0), (0.14, 1.0)), ((0.14, 1.0), (0.68, 1.0)), ((0.68, 1.0), (0.88, 0.84)),
          ((0.88, 0.84), (0.88, 0.62)), ((0.88, 0.62), (0.68, 0.48)), ((0.68, 0.48), (0.14, 0.48)),
          ((0.54, 0.48), (0.88, 0.0))],
    "S": [((0.86, 0.84), (0.68, 1.0)), ((0.68, 1.0), (0.30, 1.0)), ((0.30, 1.0), (0.14, 0.84)),
          ((0.14, 0.84), (0.14, 0.64)), ((0.14, 0.64), (0.30, 0.54)), ((0.30, 0.54), (0.70, 0.46)),
          ((0.70, 0.46), (0.88, 0.34)), ((0.88, 0.34), (0.88, 0.16)), ((0.88, 0.16), (0.68, 0.0)),
          ((0.68, 0.0), (0.30, 0.0)), ((0.30, 0.0), (0.12, 0.16))],
    "T": [((0.08, 1.0), (0.92, 1.0)), ((0.50, 1.0), (0.50, 0.0))],
    "U": [((0.14, 1.0), (0.14, 0.22)), ((0.14, 0.22), (0.34, 0.0)), ((0.34, 0.0), (0.66, 0.0)),
          ((0.66, 0.0), (0.86, 0.22)), ((0.86, 0.22), (0.86, 1.0))],
    "V": [((0.10, 1.0), (0.50, 0.0)), ((0.50, 0.0), (0.90, 1.0))],
    "W": [((0.06, 1.0), (0.26, 0.0)), ((0.26, 0.0), (0.50, 0.64)), ((0.50, 0.64), (0.74, 0.0)),
          ((0.74, 0.0), (0.94, 1.0))],
    "X": [((0.12, 1.0), (0.88, 0.0)), ((0.88, 1.0), (0.12, 0.0))],
    "Y": [((0.10, 1.0), (0.50, 0.50)), ((0.90, 1.0), (0.50, 0.50)), ((0.50, 0.50), (0.50, 0.0))],
    "Z": [((0.12, 1.0), (0.88, 1.0)), ((0.88, 1.0), (0.12, 0.0)), ((0.12, 0.0), (0.88, 0.0))],
    "0": [((0.34, 1.0), (0.66, 1.0)), ((0.66, 1.0), (0.86, 0.78)), ((0.86, 0.78), (0.86, 0.22)),
          ((0.86, 0.22), (0.66, 0.0)), ((0.66, 0.0), (0.34, 0.0)), ((0.34, 0.0), (0.14, 0.22)),
          ((0.14, 0.22), (0.14, 0.78)), ((0.14, 0.78), (0.34, 1.0))],
    "1": [((0.30, 0.80), (0.54, 1.0)), ((0.54, 1.0), (0.54, 0.0)), ((0.26, 0.0), (0.80, 0.0))],
    "2": [((0.16, 0.82), (0.34, 1.0)), ((0.34, 1.0), (0.70, 1.0)), ((0.70, 1.0), (0.86, 0.82)),
          ((0.86, 0.82), (0.86, 0.62)), ((0.86, 0.62), (0.14, 0.0)), ((0.14, 0.0), (0.88, 0.0))],
    "3": [((0.16, 0.86), (0.34, 1.0)), ((0.34, 1.0), (0.70, 1.0)), ((0.70, 1.0), (0.86, 0.82)),
          ((0.86, 0.82), (0.86, 0.62)), ((0.86, 0.62), (0.66, 0.52)), ((0.44, 0.52), (0.66, 0.52)),
          ((0.66, 0.52), (0.88, 0.36)), ((0.88, 0.36), (0.88, 0.16)), ((0.88, 0.16), (0.68, 0.0)),
          ((0.68, 0.0), (0.30, 0.0)), ((0.30, 0.0), (0.14, 0.14))],
    "4": [((0.70, 0.0), (0.70, 1.0)), ((0.70, 1.0), (0.12, 0.32)), ((0.12, 0.32), (0.90, 0.32))],
    "5": [((0.84, 1.0), (0.18, 1.0)), ((0.18, 1.0), (0.16, 0.56)), ((0.16, 0.56), (0.68, 0.56)),
          ((0.68, 0.56), (0.86, 0.40)), ((0.86, 0.40), (0.86, 0.16)), ((0.86, 0.16), (0.66, 0.0)),
          ((0.66, 0.0), (0.30, 0.0)), ((0.30, 0.0), (0.14, 0.14))],
    "6": [((0.82, 0.88), (0.64, 1.0)), ((0.64, 1.0), (0.34, 1.0)), ((0.34, 1.0), (0.14, 0.78)),
          ((0.14, 0.78), (0.14, 0.18)), ((0.14, 0.18), (0.34, 0.0)), ((0.34, 0.0), (0.68, 0.0)),
          ((0.68, 0.0), (0.86, 0.18)), ((0.86, 0.18), (0.86, 0.42)), ((0.86, 0.42), (0.68, 0.56)),
          ((0.68, 0.56), (0.32, 0.56)), ((0.32, 0.56), (0.14, 0.42))],
    "7": [((0.14, 1.0), (0.88, 1.0)), ((0.88, 1.0), (0.38, 0.0))],
    "8": [((0.32, 1.0), (0.68, 1.0)), ((0.68, 1.0), (0.84, 0.84)), ((0.84, 0.84), (0.84, 0.64)),
          ((0.84, 0.64), (0.68, 0.52)), ((0.68, 0.52), (0.32, 0.52)), ((0.32, 0.52), (0.16, 0.64)),
          ((0.16, 0.64), (0.16, 0.84)), ((0.16, 0.84), (0.32, 1.0)), ((0.32, 0.52), (0.14, 0.36)),
          ((0.14, 0.36), (0.14, 0.16)), ((0.14, 0.16), (0.32, 0.0)), ((0.32, 0.0), (0.68, 0.0)),
          ((0.68, 0.0), (0.86, 0.16)), ((0.86, 0.16), (0.86, 0.36)), ((0.86, 0.36), (0.68, 0.52))],
    "9": [((0.86, 0.66), (0.68, 0.50)), ((0.68, 0.50), (0.32, 0.50)), ((0.32, 0.50), (0.14, 0.66)),
          ((0.14, 0.66), (0.14, 0.84)), ((0.14, 0.84), (0.32, 1.0)), ((0.32, 1.0), (0.68, 1.0)),
          ((0.68, 1.0), (0.86, 0.84)), ((0.86, 0.84), (0.86, 0.22)), ((0.86, 0.22), (0.64, 0.0)),
          ((0.64, 0.0), (0.26, 0.0))],
    "-": [((0.20, 0.50), (0.80, 0.50))],
    "/": [((0.20, 0.0), (0.80, 1.0))],
    ".": [((0.48, 0.04), (0.52, 0.04))],
    "&": [((0.84, 0.0), (0.20, 0.68)), ((0.20, 0.68), (0.20, 0.88)), ((0.20, 0.88), (0.42, 1.0)),
          ((0.42, 1.0), (0.64, 0.86)), ((0.64, 0.86), (0.14, 0.34)), ((0.14, 0.34), (0.14, 0.14)),
          ((0.14, 0.14), (0.38, 0.0)), ((0.38, 0.0), (0.86, 0.44))],
    " ": [],
}


class Canvas:
    """Fast anti-aliased RGBA NumPy drawing canvas (bottom-left origin matching Blender UVs)."""

    def __init__(self, w: int, h: int, bg=(0.0, 0.0, 0.0, 1.0)):
        self.w = w
        self.h = h
        self.buf = np.zeros((h, w, 4), dtype=np.float32)
        self.buf[:, :] = bg

    def _blend_mask(self, x0, y0, x1, y1, mask, color):
        c = np.array(color, dtype=np.float32)
        a = np.clip(mask, 0.0, 1.0) * c[3]
        sub = self.buf[y0:y1, x0:x1]
        sub[:, :, :3] = sub[:, :, :3] * (1.0 - a[..., None]) + c[:3] * a[..., None]
        sub[:, :, 3] = np.clip(sub[:, :, 3] + a * (1.0 - sub[:, :, 3]), 0.0, 1.0)

    def rect(self, x0, y0, x1, y1, color, radius=0.0):
        """Draw filled (optionally rounded) rect in normalized [0..1] coords."""
        px0, py0 = x0 * self.w, y0 * self.h
        px1, py1 = x1 * self.w, y1 * self.h
        r = radius * min(self.w, self.h)
        ix0 = max(0, int(math.floor(px0)) - 2)
        iy0 = max(0, int(math.floor(py0)) - 2)
        ix1 = min(self.w, int(math.ceil(px1)) + 2)
        iy1 = min(self.h, int(math.ceil(py1)) + 2)
        if ix1 <= ix0 or iy1 <= iy0:
            return
        xs = np.arange(ix0, ix1, dtype=np.float32) + 0.5
        ys = np.arange(iy0, iy1, dtype=np.float32) + 0.5
        xx, yy = np.meshgrid(xs, ys)
        cx, cy = 0.5 * (px0 + px1), 0.5 * (py0 + py1)
        hx, hy = max(0.5 * (px1 - px0) - r, 0.0), max(0.5 * (py1 - py0) - r, 0.0)
        dx = np.abs(xx - cx) - hx
        dy = np.abs(yy - cy) - hy
        dist = np.hypot(np.maximum(dx, 0.0), np.maximum(dy, 0.0)) + np.minimum(np.maximum(dx, dy), 0.0) - r
        mask = np.clip(0.5 - dist, 0.0, 1.0)
        self._blend_mask(ix0, iy0, ix1, iy1, mask, color)

    def rect_border(self, x0, y0, x1, y1, thickness, color, radius=0.0):
        px0, py0 = x0 * self.w, y0 * self.h
        px1, py1 = x1 * self.w, y1 * self.h
        t = thickness * min(self.w, self.h)
        r = radius * min(self.w, self.h)
        ix0 = max(0, int(math.floor(px0 - t)) - 2)
        iy0 = max(0, int(math.floor(py0 - t)) - 2)
        ix1 = min(self.w, int(math.ceil(px1 + t)) + 2)
        iy1 = min(self.h, int(math.ceil(py1 + t)) + 2)
        if ix1 <= ix0 or iy1 <= iy0:
            return
        xs = np.arange(ix0, ix1, dtype=np.float32) + 0.5
        ys = np.arange(iy0, iy1, dtype=np.float32) + 0.5
        xx, yy = np.meshgrid(xs, ys)
        cx, cy = 0.5 * (px0 + px1), 0.5 * (py0 + py1)
        hx, hy = max(0.5 * (px1 - px0) - r, 0.0), max(0.5 * (py1 - py0) - r, 0.0)
        dx = np.abs(xx - cx) - hx
        dy = np.abs(yy - cy) - hy
        dist = np.hypot(np.maximum(dx, 0.0), np.maximum(dy, 0.0)) + np.minimum(np.maximum(dx, dy), 0.0) - r
        ring = np.abs(dist) - 0.5 * t
        mask = np.clip(0.5 - ring, 0.0, 1.0)
        self._blend_mask(ix0, iy0, ix1, iy1, mask, color)

    def circle(self, cx, cy, rad, color):
        px, py = cx * self.w, cy * self.h
        pr = rad * min(self.w, self.h)
        ix0 = max(0, int(math.floor(px - pr)) - 2)
        iy0 = max(0, int(math.floor(py - pr)) - 2)
        ix1 = min(self.w, int(math.ceil(px + pr)) + 2)
        iy1 = min(self.h, int(math.ceil(py + pr)) + 2)
        if ix1 <= ix0 or iy1 <= iy0:
            return
        xs = np.arange(ix0, ix1, dtype=np.float32) + 0.5
        ys = np.arange(iy0, iy1, dtype=np.float32) + 0.5
        xx, yy = np.meshgrid(xs, ys)
        dist = np.hypot(xx - px, yy - py) - pr
        mask = np.clip(0.5 - dist, 0.0, 1.0)
        self._blend_mask(ix0, iy0, ix1, iy1, mask, color)

    def segment(self, p0, p1, width, color):
        """Draw anti-aliased capsule segment in normalized [0..1] coords."""
        ax, ay = p0[0] * self.w, p0[1] * self.h
        bx, by = p1[0] * self.w, p1[1] * self.h
        hw = 0.5 * width * min(self.w, self.h)
        ix0 = max(0, int(math.floor(min(ax, bx) - hw)) - 2)
        iy0 = max(0, int(math.floor(min(ay, by) - hw)) - 2)
        ix1 = min(self.w, int(math.ceil(max(ax, bx) + hw)) + 2)
        iy1 = min(self.h, int(math.ceil(max(ay, by) + hw)) + 2)
        if ix1 <= ix0 or iy1 <= iy0:
            return
        xs = np.arange(ix0, ix1, dtype=np.float32) + 0.5
        ys = np.arange(iy0, iy1, dtype=np.float32) + 0.5
        xx, yy = np.meshgrid(xs, ys)
        vx, vy = bx - ax, by - ay
        denom = vx * vx + vy * vy
        if denom < 1e-6:
            dist = np.hypot(xx - ax, yy - ay) - hw
        else:
            t = np.clip(((xx - ax) * vx + (yy - ay) * vy) / denom, 0.0, 1.0)
            dist = np.hypot(xx - (ax + t * vx), yy - (ay + t * vy)) - hw
        mask = np.clip(0.5 - dist, 0.0, 1.0)
        self._blend_mask(ix0, iy0, ix1, iy1, mask, color)

    def text(self, text_str, cx, cy, char_h, color, stroke_ratio=0.16, spacing=0.28,
             aspect=0.62, align="center", max_width=0.88):
        """Render clean uppercase stroke text centered/left-aligned with automatic width fit."""
        s = text_str.upper()
        if not s:
            return
        cw = char_h * aspect * (self.h / self.w)
        step = cw * (1.0 + spacing)
        total_w = len(s) * step - cw * spacing
        if max_width is not None and total_w > max_width:
            scale = max_width / total_w
            cw *= scale
            step *= scale
            total_w = max_width
            char_h = char_h * max(0.70, scale)
        if align == "center":
            x_start = cx - 0.5 * total_w
        elif align == "right":
            x_start = cx - total_w
        else:
            x_start = cx
        y0 = cy - 0.5 * char_h
        sw = char_h * stroke_ratio * (self.h / min(self.w, self.h))
        for idx, ch in enumerate(s):
            strokes = GLYPH_STROKES.get(ch, [])
            ox = x_start + idx * step
            for (u0, v0), (u1, v1) in strokes:
                self.segment((ox + u0 * cw, y0 + v0 * char_h),
                             (ox + u1 * cw, y0 + v1 * char_h), sw, color)

    def vertical_text(self, text_str, cx, cy_top, cy_bot, color, stroke_ratio=0.18, aspect=0.72):
        """Render vertical stacked letters from top to bottom (for Blue Light EMERGENCY tower)."""
        s = text_str.upper()
        n = len(s)
        if n == 0:
            return
        span = cy_top - cy_bot
        step = span / n
        ch_h = step * 0.74
        for i, ch in enumerate(s):
            yc = cy_top - (i + 0.5) * step
            self.text(ch, cx, yc, ch_h, color, stroke_ratio=stroke_ratio, aspect=aspect, align="center")

    def to_packed_image(self, name: str):
        img = bpy.data.images.new(name, width=self.w, height=self.h, alpha=True, float_buffer=False)
        img.colorspace_settings.name = "sRGB"
        flat = np.clip(self.buf, 0.0, 1.0).ravel()
        img.pixels.foreach_set(flat)
        img.pack()
        return img


def build_all_packed_textures():
    """Generate and pack crisp Purdue-authentic signage & map graphics."""
    tex = {}

    # 1. STOP Sign (MUTCD R1-1 octagon face mapped to 0..1 square)
    c = Canvas(512, 512, bg=(0.66, 0.04, 0.045, 1.0))
    # Subtle octagonal white border inset
    pts = []
    for i in range(8):
        ang = math.radians(22.5 + i * 45.0)
        pts.append((0.5 + 0.455 * math.cos(ang), 0.5 + 0.455 * math.sin(ang)))
    for i in range(8):
        c.segment(pts[i], pts[(i + 1) % 8], 0.028, (0.95, 0.95, 0.94, 1.0))
    c.text("STOP", 0.5, 0.5, 0.30, (0.96, 0.96, 0.95, 1.0), stroke_ratio=0.20, spacing=0.22, aspect=0.62)
    tex["STOP"] = c.to_packed_image("Tex_Sign_STOP")

    # 2. ALL WAY Plaque
    c = Canvas(512, 192, bg=(0.66, 0.04, 0.045, 1.0))
    c.rect_border(0.035, 0.08, 0.965, 0.92, 0.035, (0.95, 0.95, 0.94, 1.0), radius=0.05)
    c.text("ALL WAY", 0.5, 0.5, 0.50, (0.96, 0.96, 0.95, 1.0), stroke_ratio=0.18, spacing=0.22, aspect=0.60)
    tex["ALL_WAY"] = c.to_packed_image("Tex_Sign_ALLWAY")

    # 3. Street-name blades (West Lafayette MUTCD Green + crisp white border)
    for key, label in [
        ("BLADE_MITCH", "MITCH DANIELS BLVD"),
        ("BLADE_UNIV", "UNIVERSITY ST"),
        ("BLADE_THIRD", "THIRD ST"),
    ]:
        c = Canvas(1024, 256, bg=(0.015, 0.28, 0.13, 1.0))
        c.rect_border(0.015, 0.07, 0.985, 0.93, 0.030, (0.94, 0.95, 0.94, 1.0), radius=0.06)
        ch = 0.44 if len(label) <= 14 else 0.38
        c.text(label, 0.5, 0.5, ch, (0.96, 0.97, 0.96, 1.0), stroke_ratio=0.17, spacing=0.22, aspect=0.58)
        tex[key] = c.to_packed_image(f"Tex_Sign_{key}")

    # 4. RRFB Pedestrian Crossing Diamond (W11-2 Fluorescent Yellow-Green)
    c = Canvas(512, 512, bg=(0.74, 0.88, 0.04, 1.0))
    bk = (0.04, 0.04, 0.04, 1.0)
    # Inset black MUTCD diamond border aligned with the diamond polygon corners
    d_border = [(0.50, 0.055), (0.945, 0.50), (0.50, 0.945), (0.055, 0.50)]
    for i in range(4):
        c.segment(d_border[i], d_border[(i + 1) % 4], 0.024, bk)
    c.circle(0.51, 0.71, 0.054, bk)  # Head
    c.segment((0.50, 0.63), (0.47, 0.44), 0.066, bk)  # Torso
    c.segment((0.49, 0.58), (0.38, 0.48), 0.038, bk)  # Back arm
    c.segment((0.50, 0.58), (0.62, 0.50), 0.038, bk)  # Front arm
    c.segment((0.47, 0.44), (0.37, 0.26), 0.044, bk)  # Back leg
    c.segment((0.47, 0.44), (0.58, 0.35), 0.044, bk)  # Front thigh
    c.segment((0.58, 0.35), (0.61, 0.24), 0.042, bk)  # Front shin
    # Crosswalk dashes under feet
    c.segment((0.32, 0.21), (0.68, 0.21), 0.018, bk)
    c.segment((0.38, 0.16), (0.62, 0.16), 0.018, bk)
    tex["CROSSWALK"] = c.to_packed_image("Tex_Sign_Crosswalk_W11_2")

    # 5. Diagonal Down Arrow Plaque (W16-7P)
    c = Canvas(512, 256, bg=(0.74, 0.88, 0.04, 1.0))
    c.rect_border(0.03, 0.06, 0.97, 0.94, 0.038, (0.04, 0.04, 0.04, 1.0), radius=0.05)
    c.segment((0.28, 0.72), (0.70, 0.30), 0.11, bk)
    c.segment((0.72, 0.28), (0.50, 0.28), 0.09, bk)
    c.segment((0.72, 0.28), (0.72, 0.52), 0.09, bk)
    tex["ARROW_PLAQUE"] = c.to_packed_image("Tex_Sign_Arrow_W16_7P")

    # 6. Pedestrian Signal Countdown Display
    c = Canvas(256, 256, bg=(0.025, 0.025, 0.028, 1.0))
    # Left: glowing orange/red raised hand; Right: crisp countdown "12"
    hand = (0.98, 0.24, 0.05, 1.0)
    c.rect(0.14, 0.22, 0.38, 0.56, hand, radius=0.05)
    for fx in (0.16, 0.23, 0.30, 0.37):
        c.segment((fx, 0.54), (fx, 0.78), 0.045, hand)
    c.segment((0.12, 0.38), (0.08, 0.54), 0.045, hand)
    c.text("12", 0.73, 0.50, 0.44, hand, stroke_ratio=0.18, spacing=0.20, aspect=0.58)
    tex["PED_SIGNAL"] = c.to_packed_image("Tex_PedSignal_Display")

    # 7. Blue Light Emergency Column Faceplate ("EMERGENCY" vertical on Purdue black)
    c = Canvas(256, 1024, bg=(0.035, 0.038, 0.042, 1.0))
    # Subtle Purdue gold side pinstripes
    gold = (0.81, 0.72, 0.56, 1.0)
    c.rect(0.04, 0.02, 0.075, 0.98, gold)
    c.rect(0.925, 0.02, 0.96, 0.98, gold)
    c.vertical_text("EMERGENCY", 0.50, 0.94, 0.14, (0.96, 0.96, 0.97, 1.0), stroke_ratio=0.20, aspect=0.80)
    c.text("911", 0.50, 0.075, 0.065, gold, stroke_ratio=0.20, spacing=0.20, aspect=0.65)
    tex["BLUELIGHT_COL"] = c.to_packed_image("Tex_BlueLight_EmergencyColumn")

    # 8. Trash & Recycling Station Plaques
    # Landfill / Trash
    c = Canvas(512, 256, bg=(0.04, 0.042, 0.046, 1.0))
    c.rect(0.0, 0.0, 1.0, 0.12, gold)
    c.rect(0.0, 0.88, 1.0, 1.0, gold)
    c.text("LANDFILL", 0.60, 0.62, 0.25, (0.95, 0.95, 0.95, 1.0), stroke_ratio=0.17, spacing=0.20, aspect=0.58)
    c.text("TRASH ONLY", 0.60, 0.32, 0.16, gold, stroke_ratio=0.16, spacing=0.20, aspect=0.58)
    # Simple waste-bin pictogram on left
    c.rect(0.11, 0.24, 0.23, 0.62, (0.92, 0.92, 0.92, 1.0), radius=0.02)
    c.rect(0.09, 0.65, 0.25, 0.72, (0.92, 0.92, 0.92, 1.0), radius=0.01)
    c.circle(0.17, 0.78, 0.04, gold)
    tex["PLAQUE_TRASH"] = c.to_packed_image("Tex_Plaque_Trash")

    # Recycling
    c = Canvas(512, 256, bg=(0.04, 0.22, 0.52, 1.0))
    c.rect(0.0, 0.0, 1.0, 0.12, gold)
    c.rect(0.0, 0.88, 1.0, 1.0, gold)
    c.text("RECYCLE", 0.61, 0.62, 0.26, (0.97, 0.98, 0.99, 1.0), stroke_ratio=0.17, spacing=0.20, aspect=0.58)
    c.text("MIXED STREAM", 0.61, 0.32, 0.15, (0.85, 0.93, 1.0, 1.0), stroke_ratio=0.16, spacing=0.20, aspect=0.55)
    # 3-arrow triangle recycling icon on left
    wht = (0.96, 0.97, 0.98, 1.0)
    c.segment((0.17, 0.74), (0.09, 0.34), 0.036, wht)
    c.segment((0.09, 0.34), (0.25, 0.34), 0.036, wht)
    c.segment((0.25, 0.34), (0.17, 0.74), 0.036, wht)
    tex["PLAQUE_RECYCLE"] = c.to_packed_image("Tex_Plaque_Recycle")

    # 9. Purdue Wayfinding Monolith — Campus Map & Directory Panel
    c = Canvas(768, 1280, bg=(0.06, 0.062, 0.068, 1.0))
    # Header bar
    c.rect(0.0, 0.86, 1.0, 1.0, (0.03, 0.03, 0.035, 1.0))
    c.rect(0.04, 0.855, 0.96, 0.868, gold)
    c.text("PURDUE UNIVERSITY", 0.50, 0.945, 0.044, gold, stroke_ratio=0.17, spacing=0.20, aspect=0.56)
    c.text("WEST LAFAYETTE CAMPUS MAP", 0.50, 0.892, 0.026, (0.94, 0.94, 0.94, 1.0), stroke_ratio=0.16, spacing=0.22, aspect=0.58)

    # Map viewport background (warm parchment-cream architectural map)
    c.rect(0.05, 0.31, 0.95, 0.83, (0.90, 0.88, 0.83, 1.0), radius=0.015)
    # Green campus quads / malls
    lawn = (0.64, 0.76, 0.54, 1.0)
    c.rect(0.42, 0.56, 0.58, 0.79, lawn)  # Engineering Mall
    c.rect(0.38, 0.37, 0.62, 0.49, lawn)  # Memorial Mall
    c.rect(0.10, 0.56, 0.34, 0.75, lawn)  # North quads
    # Campus roads (dark charcoal lines)
    rd = (0.36, 0.37, 0.39, 1.0)
    c.segment((0.06, 0.38), (0.94, 0.38), 0.018, rd)  # Mitch Daniels Blvd
    c.segment((0.06, 0.52), (0.94, 0.52), 0.014, (0.76, 0.65, 0.42, 1.0))  # Third St Promenade (gold)
    c.segment((0.06, 0.79), (0.94, 0.79), 0.018, rd)  # Stadium Ave
    c.segment((0.36, 0.36), (0.36, 0.82), 0.014, rd)  # University St
    c.segment((0.68, 0.36), (0.68, 0.82), 0.016, rd)  # Grant / Northwestern
    # Iconic campus building footprints (Purdue brick / bronze tone)
    bldg = (0.58, 0.32, 0.24, 1.0)
    bldg2 = (0.48, 0.42, 0.36, 1.0)
    for bx0, by0, bx1, by1, col in [
        (0.51, 0.50, 0.62, 0.56, bldg),   # WALC
        (0.44, 0.51, 0.48, 0.54, gold),   # Bell Tower
        (0.60, 0.39, 0.72, 0.46, bldg),   # PMU
        (0.49, 0.40, 0.58, 0.46, bldg2),  # Stewart
        (0.39, 0.62, 0.45, 0.72, bldg2),  # Hovde
        (0.58, 0.63, 0.66, 0.73, bldg),   # MSEE
        (0.20, 0.56, 0.32, 0.63, bldg2),  # Lawson
        (0.20, 0.42, 0.33, 0.49, bldg2),  # Beering
        (0.73, 0.64, 0.86, 0.76, bldg),   # Mackey / Athletic
        (0.10, 0.39, 0.18, 0.49, bldg2),  # Honors
    ]:
        c.rect(bx0, by0, bx1, by1, col, radius=0.005)
    # "YOU ARE HERE" red/gold target marker at Centennial Mall / WALC
    c.circle(0.50, 0.53, 0.032, (0.85, 0.10, 0.10, 1.0))
    c.circle(0.50, 0.53, 0.014, (0.98, 0.96, 0.90, 1.0))
    c.text("YOU ARE HERE", 0.50, 0.335, 0.022, (0.12, 0.12, 0.12, 1.0), stroke_ratio=0.17, spacing=0.20, aspect=0.60)

    # Bottom directory block
    c.rect(0.05, 0.04, 0.95, 0.28, (0.09, 0.095, 0.105, 1.0), radius=0.012)
    c.rect(0.05, 0.265, 0.95, 0.278, gold)
    c.text("CAMPUS DIRECTORY", 0.50, 0.242, 0.024, gold, stroke_ratio=0.17, spacing=0.20, aspect=0.58)
    entries = [
        ("WALC / BELL TOWER", "1 MIN"),
        ("ENGINEERING MALL", "2 MIN"),
        ("PURDUE MEMORIAL UNION", "3 MIN"),
        ("THIRD ST PROMENADE", "2 MIN"),
        ("MACKEY ARENA / CO-REC", "8 MIN"),
    ]
    for i, (dest, tstr) in enumerate(entries):
        yy = 0.200 - i * 0.035
        c.text(dest, 0.09, yy, 0.020, (0.93, 0.93, 0.92, 1.0), stroke_ratio=0.16, spacing=0.18, aspect=0.56, align="left")
        c.text(tstr, 0.91, yy, 0.020, gold, stroke_ratio=0.16, spacing=0.18, aspect=0.56, align="right")
    tex["WAYFINDING_MAP"] = c.to_packed_image("Tex_Purdue_Wayfinding_Map")

    # 10. CityBus Shelter Route Map Poster + Header Fascia
    c = Canvas(768, 1024, bg=(0.95, 0.96, 0.97, 1.0))
    # Deep transit blue header
    c.rect(0.0, 0.85, 1.0, 1.0, (0.03, 0.16, 0.38, 1.0))
    c.rect(0.0, 0.835, 1.0, 0.852, gold)
    c.text("CITYBUS", 0.50, 0.945, 0.058, (0.98, 0.98, 0.99, 1.0), stroke_ratio=0.19, spacing=0.22, aspect=0.62)
    c.text("PURDUE CAMPUS LOOPS", 0.50, 0.880, 0.028, gold, stroke_ratio=0.17, spacing=0.20, aspect=0.58)
    # Stylized transit route schematic
    c.rect(0.06, 0.26, 0.94, 0.80, (0.90, 0.92, 0.94, 1.0), radius=0.015)
    # Silver Loop, Gold Loop, Black Loop, 4B routes
    r_blue = (0.05, 0.32, 0.72, 1.0)
    r_gold = (0.76, 0.58, 0.10, 1.0)
    r_blk = (0.12, 0.12, 0.14, 1.0)
    r_red = (0.76, 0.14, 0.16, 1.0)
    # Loop rectangles & connectors
    for (p0, p1, col) in [
        ((0.18, 0.36), (0.82, 0.36), r_gold), ((0.82, 0.36), (0.82, 0.68), r_gold),
        ((0.82, 0.68), (0.18, 0.68), r_gold), ((0.18, 0.68), (0.18, 0.36), r_gold),
        ((0.28, 0.42), (0.74, 0.42), r_blk),  ((0.74, 0.42), (0.74, 0.74), r_blk),
        ((0.74, 0.74), (0.28, 0.74), r_blk),  ((0.28, 0.74), (0.28, 0.42), r_blk),
        ((0.12, 0.52), (0.88, 0.52), r_blue), ((0.50, 0.30), (0.50, 0.76), r_red),
    ]:
        c.segment(p0, p1, 0.018, col)
    for sx, sy in [(0.18, 0.52), (0.50, 0.52), (0.74, 0.52), (0.50, 0.36), (0.50, 0.68), (0.28, 0.68), (0.74, 0.68)]:
        c.circle(sx, sy, 0.020, (0.98, 0.98, 0.98, 1.0))
        c.circle(sx, sy, 0.011, (0.08, 0.12, 0.20, 1.0))
    # Route legend at bottom
    routes = [
        (r_gold, "13 SILVER LOOP", "EVERY 10 MIN"),
        (r_blk,  "15 TOWER ACRES", "EVERY 15 MIN"),
        (r_blue, "4B PURDUE WEST", "EVERY 15 MIN"),
        (r_red,  "23 CONNECTOR",   "EVERY 20 MIN"),
    ]
    for i, (rcol, rname, rfreq) in enumerate(routes):
        yy = 0.215 - i * 0.048
        c.rect(0.08, yy - 0.014, 0.15, yy + 0.014, rcol, radius=0.005)
        c.text(rname, 0.18, yy, 0.026, (0.08, 0.10, 0.14, 1.0), stroke_ratio=0.17, spacing=0.18, aspect=0.56, align="left")
        c.text(rfreq, 0.92, yy, 0.022, (0.25, 0.28, 0.34, 1.0), stroke_ratio=0.16, spacing=0.18, aspect=0.56, align="right")
    tex["CITYBUS_MAP"] = c.to_packed_image("Tex_CityBus_RouteMap")

    # CityBus Header Fascia Blade
    c = Canvas(1024, 192, bg=(0.03, 0.16, 0.38, 1.0))
    c.rect(0.0, 0.0, 1.0, 0.14, gold)
    c.text("CITYBUS  -  PURDUE CAMPUS TRANSIT", 0.50, 0.56, 0.42, (0.97, 0.98, 0.99, 1.0), stroke_ratio=0.17, spacing=0.22, aspect=0.58)
    tex["CITYBUS_HEADER"] = c.to_packed_image("Tex_CityBus_Header")

    return tex


# =============================================================================
# 2. CALIBRATED PBR MATERIALS SUITE (BLENDER 5.3 NATIVE)
# =============================================================================

def _make_mat(name: str):
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name=name)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (500, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (180, 0)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _add_noise_pbr(nt, bsdf, base_col_a, base_col_b, metallic, rough_min, rough_max,
                   noise_scale=28.0, detail=6.0, bump_strength=0.08, bump_dist=0.004,
                   coat=0.0, coat_rough=0.25, coord="Object"):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-750, 0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.location = (-500, 120)
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = detail
    noise.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs[coord], noise.inputs["Vector"])

    ramp_c = nt.nodes.new("ShaderNodeValToRGB")
    ramp_c.location = (-220, 220)
    ramp_c.color_ramp.elements[0].position = 0.28
    ramp_c.color_ramp.elements[0].color = (*base_col_a, 1.0)
    ramp_c.color_ramp.elements[1].position = 0.72
    ramp_c.color_ramp.elements[1].color = (*base_col_b, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp_c.inputs["Fac"])
    nt.links.new(ramp_c.outputs["Color"], bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.location = (-220, -20)
    mr.inputs["From Min"].default_value = 0.25
    mr.inputs["From Max"].default_value = 0.75
    mr.inputs["To Min"].default_value = rough_min
    mr.inputs["To Max"].default_value = rough_max
    nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs and coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough

    if bump_strength > 0.0:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.location = (-40, -220)
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = bump_dist
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def _make_image_mat(name: str, img, rough=0.38, metallic=0.05, coat=0.15,
                    emit_strength=0.0, bump_strength=0.02):
    m = _make_mat(name)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex_node = nt.nodes.new("ShaderNodeTexImage")
    tex_node.location = (-260, 120)
    tex_node.image = img
    tex_node.extension = "EXTEND"
    nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    if "Coat Weight" in bsdf.inputs and coat > 0.0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.18
    if emit_strength > 0.0:
        nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    if bump_strength > 0.0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        tc.location = (-520, -180)
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.location = (-300, -180)
        ns.inputs["Scale"].default_value = 90.0
        ns.inputs["Detail"].default_value = 4.0
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.location = (-60, -180)
        bp.inputs["Strength"].default_value = bump_strength
        bp.inputs["Distance"].default_value = 0.002
        nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def build_all_materials(textures: dict):
    mats = {}

    # 1. Historic Purdue Cast Iron Black (matte-satin textured iron)
    m = _make_mat("Mat_Purdue_CastIron_Black")
    _add_noise_pbr(m.node_tree, m.node_tree.nodes["Principled BSDF"],
                   (0.022, 0.024, 0.026), (0.048, 0.050, 0.054),
                   metallic=0.78, rough_min=0.38, rough_max=0.54,
                   noise_scale=55.0, detail=8.0, bump_strength=0.14, bump_dist=0.003)
    mats["CAST_IRON_BLACK"] = m

    # 2. Powder-Coated Satin Black Steel (benches, racks, frames, bollards)
    m = _make_mat("Mat_Purdue_Steel_Black")
    _add_noise_pbr(m.node_tree, m.node_tree.nodes["Principled BSDF"],
                   (0.028, 0.030, 0.034), (0.052, 0.055, 0.060),
                   metallic=0.65, rough_min=0.32, rough_max=0.46,
                   noise_scale=42.0, detail=6.0, bump_strength=0.05, bump_dist=0.002,
                   coat=0.18, coat_rough=0.28)
    mats["STEEL_BLACK"] = m

    # 3. Architectural Dark Bronze (wayfinding monolith, CityBus frame, LED poles)
    m = _make_mat("Mat_Purdue_DarkBronze")
    _add_noise_pbr(m.node_tree, m.node_tree.nodes["Principled BSDF"],
                   (0.055, 0.046, 0.038), (0.088, 0.074, 0.060),
                   metallic=0.80, rough_min=0.32, rough_max=0.45,
                   noise_scale=35.0, detail=6.0, bump_strength=0.05, bump_dist=0.002)
    mats["DARK_BRONZE"] = m

    # 4. Purdue Old Gold Anodized Metal (#CFB991 metallic trim, reflective bands)
    m = _make_mat("Mat_Purdue_OldGold_Metal")
    _add_noise_pbr(m.node_tree, m.node_tree.nodes["Principled BSDF"],
                   (0.62, 0.50, 0.28), (0.76, 0.63, 0.39),
                   metallic=0.88, rough_min=0.24, rough_max=0.36,
                   noise_scale=40.0, detail=5.0, bump_strength=0.04, bump_dist=0.001)
    mats["PURDUE_GOLD"] = m

    # 5. Brushed Stainless Steel / Aluminum (call panels, bolts, trim, hydrant bonnet)
    m = _make_mat("Mat_Stainless_Brushed")
    _add_noise_pbr(m.node_tree, m.node_tree.nodes["Principled BSDF"],
                   (0.56, 0.58, 0.60), (0.70, 0.72, 0.74),
                   metallic=0.92, rough_min=0.24, rough_max=0.38,
                   noise_scale=75.0, detail=6.0, bump_strength=0.05, bump_dist=0.001)
    mats["STAINLESS"] = m

    # 6. Galvanized Steel (signposts, back of signs, brackets)
    m = _make_mat("Mat_Galvanized_Steel")
    _add_noise_pbr(m.node_tree, m.node_tree.nodes["Principled BSDF"],
                   (0.42, 0.44, 0.46), (0.58, 0.60, 0.62),
                   metallic=0.86, rough_min=0.34, rough_max=0.52,
                   noise_scale=32.0, detail=7.0, bump_strength=0.08, bump_dist=0.002)
    mats["GALVANIZED"] = m

    # 7. Dressed Indiana Bedford Limestone (seatwall coping, benches, monolith base)
    m = _make_mat("Mat_Indiana_Limestone_Dressed")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-820, 0)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.location = (-640, 0)
    mp.inputs["Scale"].default_value = (1.8, 1.8, 4.5)  # sedimentary horizontal bedding
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.location = (-440, 120)
    ns.inputs["Scale"].default_value = 6.5
    ns.inputs["Detail"].default_value = 9.0
    ns.inputs["Roughness"].default_value = 0.68
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    rc.location = (-180, 200)
    rc.color_ramp.elements[0].position = 0.25
    rc.color_ramp.elements[0].color = (0.52, 0.47, 0.39, 1.0)
    rc.color_ramp.elements[1].position = 0.78
    rc.color_ramp.elements[1].color = (0.71, 0.66, 0.56, 1.0)
    nt.links.new(ns.outputs["Fac"], rc.inputs["Fac"])
    nt.links.new(rc.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.78
    bp = nt.nodes.new("ShaderNodeBump")
    bp.location = (-40, -180)
    bp.inputs["Strength"].default_value = 0.16
    bp.inputs["Distance"].default_value = 0.006
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    mats["LIMESTONE"] = m

    # 8. Purdue Red Brick Masonry (seatwall base, Flemish-bond tone)
    m = _make_mat("Mat_Purdue_Brick_Seatwall")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-900, 0)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.location = (-700, 0)
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    # Combine X+Y horizontally so brick runs cleanly on all 4 vertical faces
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    sep.location = (-540, 80)
    nt.links.new(mp.outputs["Vector"], sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    add_xy.location = (-380, 140)
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    comb.location = (-240, 100)
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])

    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.location = (-80, 140)
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 4.6
    brk.inputs["Mortar Size"].default_value = 0.025
    brk.inputs["Mortar Smooth"].default_value = 0.15
    brk.inputs["Bias"].default_value = -0.15
    brk.inputs["Brick Width"].default_value = 0.95
    brk.inputs["Row Height"].default_value = 0.30
    brk.inputs["Color1"].default_value = (0.28, 0.085, 0.055, 1.0)
    brk.inputs["Color2"].default_value = (0.17, 0.055, 0.038, 1.0)
    brk.inputs["Mortar"].default_value = (0.48, 0.45, 0.40, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.84
    bp = nt.nodes.new("ShaderNodeBump")
    bp.location = (60, -140)
    bp.inputs["Strength"].default_value = 0.28
    bp.inputs["Distance"].default_value = 0.008
    nt.links.new(brk.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    mats["BRICK"] = m

    # 9. Speckled Gray Architectural Granite (granite bollard)
    m = _make_mat("Mat_Granite_Gray")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-760, 0)
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.location = (-500, 160)
    vor.inputs["Scale"].default_value = 85.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.location = (-500, -60)
    ns.inputs["Scale"].default_value = 28.0
    ns.inputs["Detail"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    mixf = nt.nodes.new("ShaderNodeMix")
    mixf.data_type = "FLOAT"
    mixf.location = (-280, 120)
    mixf.inputs["Factor"].default_value = 0.55
    nt.links.new(vor.outputs["Distance"], mixf.inputs["A"])
    nt.links.new(ns.outputs["Fac"], mixf.inputs["B"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    rc.location = (-100, 160)
    rc.color_ramp.elements[0].position = 0.20
    rc.color_ramp.elements[0].color = (0.24, 0.25, 0.26, 1.0)
    rc.color_ramp.elements[1].position = 0.78
    rc.color_ramp.elements[1].color = (0.56, 0.56, 0.55, 1.0)
    nt.links.new(mixf.outputs["Result"], rc.inputs["Fac"])
    nt.links.new(rc.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.62
    bp = nt.nodes.new("ShaderNodeBump")
    bp.location = (20, -160)
    bp.inputs["Strength"].default_value = 0.14
    bp.inputs["Distance"].default_value = 0.004
    nt.links.new(mixf.outputs["Result"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    mats["GRANITE"] = m

    # 10. Weathered Teak / Ipe Hardwood (WALC/Loeb plaza bench)
    m = _make_mat("Mat_Teak_Hardwood")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-820, 0)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.location = (-640, 0)
    mp.inputs["Scale"].default_value = (1.6, 14.0, 14.0)  # grain along X length
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.location = (-440, 120)
    ns.inputs["Scale"].default_value = 9.0
    ns.inputs["Detail"].default_value = 10.0
    ns.inputs["Distortion"].default_value = 1.6
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    rc = nt.nodes.new("ShaderNodeValToRGB")
    rc.location = (-180, 180)
    rc.color_ramp.elements[0].position = 0.25
    rc.color_ramp.elements[0].color = (0.20, 0.11, 0.05, 1.0)
    rc.color_ramp.elements[1].position = 0.78
    rc.color_ramp.elements[1].color = (0.42, 0.24, 0.11, 1.0)
    nt.links.new(ns.outputs["Fac"], rc.inputs["Fac"])
    nt.links.new(rc.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.56
    bp = nt.nodes.new("ShaderNodeBump")
    bp.location = (-20, -160)
    bp.inputs["Strength"].default_value = 0.12
    bp.inputs["Distance"].default_value = 0.003
    nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    mats["TEAK"] = m

    # 11. Prismatic Acorn Glass (refractive clear-frosted glass)
    m = _make_mat("Mat_Prismatic_Acorn_Glass")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.96, 0.95, 0.90, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.18
    bsdf.inputs["IOR"].default_value = 1.50
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.88
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.55
        bsdf.inputs["Coat Roughness"].default_value = 0.06
    # Subtle prismatic ribbing bump
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-600, -180)
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.location = (-360, -180)
    wv.wave_type = "BANDS"
    wv.bands_direction = "X"
    wv.inputs["Scale"].default_value = 28.0
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.location = (-100, -180)
    bp.inputs["Strength"].default_value = 0.12
    bp.inputs["Distance"].default_value = 0.003
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    mats["ACORN_GLASS"] = m

    # 12. Tempered Safety Glass (CityBus shelter glazing)
    m = _make_mat("Mat_Tempered_Safety_Glass")
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.82, 0.91, 0.90, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.05
    bsdf.inputs["IOR"].default_value = 1.52
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.86
    if "Thin Wall" in bsdf.inputs:
        bsdf.inputs["Thin Wall"].default_value = True
    bsdf.inputs["Alpha"].default_value = 0.42
    mats["SAFETY_GLASS"] = m

    # 13. Tinted Polycarbonate Roof Canopy (CityBus roof)
    m = _make_mat("Mat_Canopy_Polycarb")
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.28, 0.34, 0.38, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.16
    bsdf.inputs["IOR"].default_value = 1.56
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.55
    bsdf.inputs["Alpha"].default_value = 0.72
    mats["CANOPY_POLYCARB"] = m

    # 14. Emitters (Warm 3000K Acorn/Bollard, Neutral 4000K LED Street, Cobalt Blue Beacon, Signal Lenses)
    def make_emit(name, base, emit, strength, rough=0.18, trans=0.0):
        mt = _make_mat(name)
        b = mt.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*base, 1.0)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Emission Color"].default_value = (*emit, 1.0)
        b.inputs["Emission Strength"].default_value = strength
        if trans > 0.0 and "Transmission Weight" in b.inputs:
            b.inputs["Transmission Weight"].default_value = trans
        return mt

    mats["EMIT_WARM"] = make_emit("Mat_Warm_LED_Emitter", (1.0, 0.86, 0.62), (1.0, 0.78, 0.46), 7.5)
    mats["EMIT_NEUTRAL"] = make_emit("Mat_Neutral_LED_Emitter", (0.95, 0.97, 1.0), (0.92, 0.96, 1.0), 6.0)
    mats["EMIT_BLUE"] = make_emit("Mat_BlueLight_Emitter", (0.08, 0.45, 1.0), (0.06, 0.42, 1.0), 12.0)
    mats["BLUE_DOME_GLASS"] = make_emit("Mat_BlueLight_Beacon_Glass", (0.05, 0.32, 0.92), (0.04, 0.30, 0.95), 2.2, rough=0.14, trans=0.65)
    mats["SIG_RED_DIM"] = make_emit("Mat_Signal_Lens_Red", (0.32, 0.03, 0.02), (0.85, 0.06, 0.03), 0.35, rough=0.14)
    mats["SIG_AMBER_DIM"] = make_emit("Mat_Signal_Lens_Amber", (0.36, 0.22, 0.02), (0.95, 0.56, 0.04), 0.35, rough=0.14)
    mats["SIG_GREEN_ON"] = make_emit("Mat_Signal_Lens_Green", (0.05, 0.48, 0.20), (0.08, 0.95, 0.38), 6.5, rough=0.12)
    mats["RRFB_AMBER_ON"] = make_emit("Mat_RRFB_Amber_Beacon", (0.96, 0.62, 0.04), (1.0, 0.66, 0.05), 8.5, rough=0.12)

    # 15. West Lafayette Safety Yellow Fire Hydrant Paint + Traffic Signal Yellow Border
    m = _make_mat("Mat_Hydrant_SafetyYellow")
    _add_noise_pbr(m.node_tree, m.node_tree.nodes["Principled BSDF"],
                   (0.76, 0.56, 0.02), (0.86, 0.66, 0.04),
                   metallic=0.10, rough_min=0.28, rough_max=0.42,
                   noise_scale=38.0, detail=6.0, bump_strength=0.07, bump_dist=0.002,
                   coat=0.35, coat_rough=0.20)
    mats["HYDRANT_YELLOW"] = m

    m = _make_mat("Mat_Safety_Yellow_Reflective")
    _add_noise_pbr(m.node_tree, m.node_tree.nodes["Principled BSDF"],
                   (0.84, 0.66, 0.03), (0.92, 0.74, 0.05),
                   metallic=0.05, rough_min=0.25, rough_max=0.35,
                   noise_scale=60.0, detail=4.0, bump_strength=0.02, bump_dist=0.001)
    mats["YELLOW_REFLECT"] = m

    # 16. Recycling Accent Blue Powder-Coat
    m = _make_mat("Mat_Recycle_Blue_Metal")
    _add_noise_pbr(m.node_tree, m.node_tree.nodes["Principled BSDF"],
                   (0.035, 0.18, 0.44), (0.055, 0.24, 0.54),
                   metallic=0.45, rough_min=0.32, rough_max=0.44,
                   noise_scale=40.0, detail=5.0, bump_strength=0.04, bump_dist=0.001,
                   coat=0.20, coat_rough=0.22)
    mats["RECYCLE_BLUE"] = m

    # 17. Emergency Red Button
    m = _make_mat("Mat_Emergency_Red")
    _add_noise_pbr(m.node_tree, m.node_tree.nodes["Principled BSDF"],
                   (0.68, 0.035, 0.035), (0.78, 0.05, 0.045),
                   metallic=0.10, rough_min=0.24, rough_max=0.34,
                   noise_scale=45.0, detail=4.0, bump_strength=0.02, bump_dist=0.001,
                   coat=0.35, coat_rough=0.15)
    mats["EMERGENCY_RED"] = m

    # 18. Weathered Cast-Iron Storm Grate + Dark Catch Basin Pit
    m = _make_mat("Mat_CastIron_Weathered_Grate")
    _add_noise_pbr(m.node_tree, m.node_tree.nodes["Principled BSDF"],
                   (0.075, 0.058, 0.048), (0.16, 0.125, 0.105),
                   metallic=0.72, rough_min=0.58, rough_max=0.80,
                   noise_scale=26.0, detail=9.0, bump_strength=0.22, bump_dist=0.005)
    mats["WEATH_IRON"] = m

    m = _make_mat("Mat_CatchBasin_DarkPit")
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.015, 0.016, 0.018, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.95
    mats["DARK_PIT"] = m

    # 19. Solar PV Cell Panel (RRFB crosswalk beacon)
    m = _make_mat("Mat_Solar_PV_Panel")
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tc.location = (-720, 0)
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.location = (-360, 120)
    brk.offset = 0.0
    brk.inputs["Scale"].default_value = 14.0
    brk.inputs["Mortar Size"].default_value = 0.04
    brk.inputs["Brick Width"].default_value = 0.5
    brk.inputs["Row Height"].default_value = 0.5
    brk.inputs["Color1"].default_value = (0.025, 0.055, 0.14, 1.0)
    brk.inputs["Color2"].default_value = (0.035, 0.070, 0.18, 1.0)
    brk.inputs["Mortar"].default_value = (0.62, 0.66, 0.72, 1.0)
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.35
    bsdf.inputs["Roughness"].default_value = 0.14
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.75
        bsdf.inputs["Coat Roughness"].default_value = 0.06
    mats["SOLAR_PV"] = m

    # 20. Concrete Footing / Curb Throat
    m = _make_mat("Mat_Curb_Concrete")
    _add_noise_pbr(m.node_tree, m.node_tree.nodes["Principled BSDF"],
                   (0.42, 0.41, 0.39), (0.56, 0.55, 0.52),
                   metallic=0.0, rough_min=0.78, rough_max=0.92,
                   noise_scale=18.0, detail=8.0, bump_strength=0.18, bump_dist=0.005)
    mats["CONCRETE"] = m

    # 21. Graphic Sign & Map Materials (all backed by packed images)
    mats["SIGN_STOP"] = _make_image_mat("Mat_Sign_STOP", textures["STOP"], rough=0.30, coat=0.25)
    mats["SIGN_ALLWAY"] = _make_image_mat("Mat_Sign_ALLWAY", textures["ALL_WAY"], rough=0.30, coat=0.25)
    mats["SIGN_BLADE_MITCH"] = _make_image_mat("Mat_Sign_Blade_MitchDaniels", textures["BLADE_MITCH"], rough=0.32, coat=0.20)
    mats["SIGN_BLADE_UNIV"] = _make_image_mat("Mat_Sign_Blade_University", textures["BLADE_UNIV"], rough=0.32, coat=0.20)
    mats["SIGN_BLADE_THIRD"] = _make_image_mat("Mat_Sign_Blade_ThirdSt", textures["BLADE_THIRD"], rough=0.32, coat=0.20)
    mats["SIGN_CROSSWALK"] = _make_image_mat("Mat_Sign_Crosswalk_W11_2", textures["CROSSWALK"], rough=0.28, coat=0.25)
    mats["SIGN_ARROW"] = _make_image_mat("Mat_Sign_Arrow_W16_7P", textures["ARROW_PLAQUE"], rough=0.28, coat=0.25)
    mats["SIGN_PED"] = _make_image_mat("Mat_PedSignal_Display", textures["PED_SIGNAL"], rough=0.22, emit_strength=2.8, bump_strength=0.0)
    mats["SIGN_BLUELIGHT"] = _make_image_mat("Mat_BlueLight_EmergencyColumn", textures["BLUELIGHT_COL"], rough=0.34, coat=0.15)
    mats["SIGN_TRASH"] = _make_image_mat("Mat_Plaque_Trash", textures["PLAQUE_TRASH"], rough=0.32, coat=0.15)
    mats["SIGN_RECYCLE"] = _make_image_mat("Mat_Plaque_Recycle", textures["PLAQUE_RECYCLE"], rough=0.32, coat=0.15)
    mats["SIGN_WAYFINDING"] = _make_image_mat("Mat_Purdue_Wayfinding_Map", textures["WAYFINDING_MAP"], rough=0.18, coat=0.45, emit_strength=0.35, bump_strength=0.0)
    mats["SIGN_CITYBUS_MAP"] = _make_image_mat("Mat_CityBus_RouteMap", textures["CITYBUS_MAP"], rough=0.18, coat=0.40, emit_strength=0.30, bump_strength=0.0)
    mats["SIGN_CITYBUS_HDR"] = _make_image_mat("Mat_CityBus_Header", textures["CITYBUS_HEADER"], rough=0.28, coat=0.20)

    return mats


# =============================================================================
# 3. CLEAN BMESH GEOMETRY PRIMITIVES & PROP BUILDER HELPER
# =============================================================================

class PropBuilder:
    """Accumulates clean multi-material BMesh geometry for a single prop."""

    def __init__(self, prop_name: str, mats: dict):
        self.prop_name = prop_name
        self.mats = mats
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self._mat_order = []
        self._mat_idx = {}

    def mat_id(self, key: str) -> int:
        if key not in self._mat_idx:
            self._mat_idx[key] = len(self._mat_order)
            self._mat_order.append(self.mats[key])
        return self._mat_idx[key]

    def _assign_faces(self, faces, mat_key: str, smooth: bool = False):
        mid = self.mat_id(mat_key)
        for f in faces:
            f.material_index = mid
            f.smooth = smooth
            # Default box/planar UV fallback for procedural/tile textures
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for loop in f.loops:
                co = loop.vert.co
                if az >= ax and az >= ay:
                    loop[self.uv_layer].uv = (co.x, co.y)
                elif ax >= ay:
                    loop[self.uv_layer].uv = (co.y, co.z)
                else:
                    loop[self.uv_layer].uv = (co.x, co.z)

    def add_box(self, center, size, mat_key, rot_euler=(0.0, 0.0, 0.0), bevel=0.0, bevel_segs=1, smooth=False):
        sx, sy, sz = size
        prev_faces = set(self.bm.faces)
        mat = Matrix.Translation(Vector(center)) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((sx, sy, sz, 1.0))
        res = bmesh.ops.create_cube(self.bm, size=1.0, matrix=mat)
        vset = set(res["verts"])
        new_faces = [f for f in self.bm.faces if f not in prev_faces]
        if bevel > 0.0:
            edges = list({e for f in new_faces for e in f.edges})
            bmesh.ops.bevel(self.bm, geom=edges, offset=bevel, segments=bevel_segs,
                            affect="EDGES", clamp_overlap=True, profile=0.5)
            new_faces = [f for f in self.bm.faces if f not in prev_faces]
        self._assign_faces(new_faces, mat_key, smooth=smooth)
        return new_faces

    def add_cylinder(self, base_pos, radius_bot, radius_top, height, mat_key,
                     segs=16, rot_euler=(0.0, 0.0, 0.0), smooth=True, cap_ends=True):
        c_pos = Vector(base_pos) + Euler(rot_euler, "XYZ").to_matrix() @ Vector((0, 0, height * 0.5))
        mat = Matrix.Translation(c_pos) @ Euler(rot_euler, "XYZ").to_matrix().to_4x4()
        res = bmesh.ops.create_cone(self.bm, cap_ends=cap_ends, cap_tris=False, segments=segs,
                                    radius1=radius_bot, radius2=radius_top, depth=height, matrix=mat)
        vset = set(res["verts"])
        faces = [f for f in self.bm.faces if all(v in vset for v in f.verts)]
        # Keep end caps flat while side faces respect smooth
        mid = self.mat_id(mat_key)
        up_axis = (Euler(rot_euler, "XYZ").to_matrix() @ Vector((0, 0, 1))).normalized()
        for f in faces:
            f.material_index = mid
            is_cap = abs(f.normal.dot(up_axis)) > 0.92
            f.smooth = (False if is_cap else smooth)
            for loop in f.loops:
                co = loop.vert.co
                loop[self.uv_layer].uv = (co.x + co.y, co.z)
        return faces

    def add_lathe(self, profile_rz, mat_key, segs=16, center=(0.0, 0.0, 0.0),
                  flutes=0, flute_amp=0.0, smooth=True, cap_bot=True, cap_top=True, phase=0.0):
        """Lathe a list of (radius, z) rings around local Z axis. Optional vertical fluting."""
        cx, cy, cz = center
        rings = []
        n_segs = segs
        for r, z in profile_rz:
            ring = []
            for i in range(n_segs):
                ang = phase + (2.0 * math.pi * i) / n_segs
                rr = r
                if flutes > 0 and flute_amp != 0.0 and r > 1e-4:
                    rr = max(0.002, r + flute_amp * math.cos(flutes * ang))
                v = self.bm.verts.new((cx + rr * math.cos(ang), cy + rr * math.sin(ang), cz + z))
                ring.append(v)
            rings.append(ring)

        created_faces = []
        for k in range(len(rings) - 1):
            r0, r1 = rings[k], rings[k + 1]
            # Check if sharp step (same z or very sharp transition)
            z0 = profile_rz[k][1]
            z1 = profile_rz[k + 1][1]
            is_horiz = abs(z1 - z0) < 1e-4
            for i in range(n_segs):
                j = (i + 1) % n_segs
                try:
                    f = self.bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
                    f.smooth = (False if is_horiz else smooth)
                    created_faces.append(f)
                except ValueError:
                    pass

        if cap_bot and profile_rz[0][0] > 1e-4:
            try:
                fb = self.bm.faces.new(list(reversed(rings[0])))
                fb.smooth = False
                created_faces.append(fb)
            except ValueError:
                pass
        if cap_top and profile_rz[-1][0] > 1e-4:
            try:
                ft = self.bm.faces.new(rings[-1])
                ft.smooth = False
                created_faces.append(ft)
            except ValueError:
                pass

        mid = self.mat_id(mat_key)
        for f in created_faces:
            f.material_index = mid
            for loop in f.loops:
                co = loop.vert.co
                loop[self.uv_layer].uv = (math.atan2(co.y - cy, co.x - cx) / (2.0 * math.pi) + 0.5, co.z)
        return created_faces

    def add_sweep_tube(self, points, radius, mat_key, segs=10, smooth=True, cap_ends=True, radii=None):
        """Sweep a circular cross-section cleanly along a 3D polyline using parallel transport."""
        pts = [Vector(p) for p in points]
        if len(pts) < 2:
            return []
        # Compute tangents and parallel-transport frames
        tangents = []
        for i in range(len(pts)):
            if i == 0:
                t = (pts[1] - pts[0]).normalized()
            elif i == len(pts) - 1:
                t = (pts[-1] - pts[-2]).normalized()
            else:
                t1 = (pts[i] - pts[i - 1]).normalized()
                t2 = (pts[i + 1] - pts[i]).normalized()
                t = (t1 + t2)
                t = t.normalized() if t.length > 1e-5 else t2
            tangents.append(t)

        # Initial normal
        t0 = tangents[0]
        ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
        n_vec = (ref - t0 * ref.dot(t0)).normalized()
        rings = []
        for i, (p, t) in enumerate(zip(pts, tangents)):
            if i > 0:
                prev_t = tangents[i - 1]
                axis = prev_t.cross(t)
                if axis.length > 1e-5:
                    ang = prev_t.angle(t)
                    n_vec = (Matrix.Rotation(ang, 3, axis.normalized()) @ n_vec).normalized()
                # Re-orthogonalize
                n_vec = (n_vec - t * n_vec.dot(t)).normalized()
            b_vec = t.cross(n_vec).normalized()
            rad = radii[i] if radii is not None else radius
            ring = []
            for s in range(segs):
                a = 2.0 * math.pi * s / segs
                offset = (n_vec * math.cos(a) + b_vec * math.sin(a)) * rad
                ring.append(self.bm.verts.new(p + offset))
            rings.append(ring)

        created = []
        for k in range(len(rings) - 1):
            r0, r1 = rings[k], rings[k + 1]
            for s in range(segs):
                sn = (s + 1) % segs
                try:
                    f = self.bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
                    f.smooth = smooth
                    created.append(f)
                except ValueError:
                    pass
        if cap_ends:
            try:
                fb = self.bm.faces.new(list(reversed(rings[0])))
                fb.smooth = False
                created.append(fb)
            except ValueError:
                pass
            try:
                ft = self.bm.faces.new(rings[-1])
                ft.smooth = False
                created.append(ft)
            except ValueError:
                pass

        mid = self.mat_id(mat_key)
        for f in created:
            f.material_index = mid
            for loop in f.loops:
                co = loop.vert.co
                loop[self.uv_layer].uv = (co.x + co.y, co.z)
        return created

    def add_sweep_rect(self, points, width, thickness, mat_key, up_hint=(0, 0, 1), smooth=False, cap_ends=True):
        """Sweep a rectangular bar/slat cross-section cleanly along a 3D polyline."""
        pts = [Vector(p) for p in points]
        if len(pts) < 2:
            return []
        up_h = Vector(up_hint).normalized()
        rings = []
        hw, ht = width * 0.5, thickness * 0.5
        for i, p in enumerate(pts):
            if i == 0:
                t = (pts[1] - pts[0]).normalized()
            elif i == len(pts) - 1:
                t = (pts[-1] - pts[-2]).normalized()
            else:
                t = ((pts[i] - pts[i - 1]).normalized() + (pts[i + 1] - pts[i]).normalized())
                t = t.normalized() if t.length > 1e-5 else Vector((0, 1, 0))
            side = t.cross(up_h)
            if side.length < 1e-4:
                side = t.cross(Vector((1, 0, 0)))
            side.normalize()
            up = side.cross(t).normalized()
            corners = [
                p - side * hw - up * ht,
                p + side * hw - up * ht,
                p + side * hw + up * ht,
                p - side * hw + up * ht,
            ]
            rings.append([self.bm.verts.new(c) for c in corners])
        created = []
        for k in range(len(rings) - 1):
            r0, r1 = rings[k], rings[k + 1]
            for s in range(4):
                sn = (s + 1) % 4
                try:
                    f = self.bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
                    f.smooth = smooth
                    created.append(f)
                except ValueError:
                    pass
        if cap_ends:
            for ring, rev in ((rings[0], True), (rings[-1], False)):
                try:
                    f = self.bm.faces.new(list(reversed(ring)) if rev else ring)
                    f.smooth = False
                    created.append(f)
                except ValueError:
                    pass
        self._assign_faces(created, mat_key, smooth=smooth)
        return created

    def add_uv_quad(self, center, width, height, normal_dir, up_dir, mat_key):
        """Create a single exact [0..1] UV quad facing normal_dir with right-hand horizontal U."""
        n = Vector(normal_dir).normalized()
        u_up = Vector(up_dir).normalized()
        # Viewer looking against n sees right = up x n? Let's verify:
        # If normal = (0, -1, 0) (facing -Y viewer), up = (0, 0, 1):
        # Viewer stands at -Y looking toward +Y, so viewer's RIGHT is +X = (0,0,1) x (0,-1,0) = (+1, 0, 0)!
        right = u_up.cross(n).normalized()
        u_up = n.cross(right).normalized()
        c = Vector(center)
        hw, hh = width * 0.5, height * 0.5
        v0 = self.bm.verts.new(c - right * hw - u_up * hh)
        v1 = self.bm.verts.new(c + right * hw - u_up * hh)
        v2 = self.bm.verts.new(c + right * hw + u_up * hh)
        v3 = self.bm.verts.new(c - right * hw + u_up * hh)
        f = self.bm.faces.new((v0, v1, v2, v3))
        f.material_index = self.mat_id(mat_key)
        f.smooth = False
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv_layer].uv = uv
        return f

    def add_uv_octagon_sign(self, center, diameter, thickness, front_mat_key, back_mat_key, normal_dir=(0, -1, 0)):
        """Build a crisp 3D octagonal STOP sign with upright [0..1] front UVs."""
        n = Vector(normal_dir).normalized()
        up = Vector((0, 0, 1))
        right = up.cross(n).normalized()
        c = Vector(center)
        r = diameter * 0.5 / math.cos(math.pi / 8.0)  # flat-to-flat = diameter
        front_verts, back_verts = [], []
        for i in range(8):
            ang = math.radians(22.5 + i * 45.0)
            lx = r * math.cos(ang)
            ly = r * math.sin(ang)
            p_f = c + right * lx + up * ly + n * (thickness * 0.5)
            p_b = c + right * lx + up * ly - n * (thickness * 0.5)
            front_verts.append(self.bm.verts.new(p_f))
            back_verts.append(self.bm.verts.new(p_b))
        ff = self.bm.faces.new(front_verts)
        ff.material_index = self.mat_id(front_mat_key)
        ff.smooth = False
        for loop in ff.loops:
            rel = loop.vert.co - c
            u = 0.5 + rel.dot(right) / (2.0 * r)
            v = 0.5 + rel.dot(up) / (2.0 * r)
            loop[self.uv_layer].uv = (u, v)
        fb = self.bm.faces.new(list(reversed(back_verts)))
        fb.material_index = self.mat_id(back_mat_key)
        fb.smooth = False
        side_faces = []
        for i in range(8):
            j = (i + 1) % 8
            sf = self.bm.faces.new((back_verts[i], back_verts[j], front_verts[j], front_verts[i]))
            sf.material_index = self.mat_id(back_mat_key)
            sf.smooth = False
            side_faces.append(sf)
        return [ff, fb] + side_faces

    def add_hex_bolt(self, pos, radius=0.014, height=0.014, mat_key="STAINLESS"):
        return self.add_cylinder(pos, radius, radius, height, mat_key, segs=6, smooth=False)

    def finalize(self, parent_collection, description: str, tags: list):
        """Convert BMesh into a clean Asset Browser collection at exact Z=0 origin."""
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        # Snap exact minimum Z to 0.000000 m so zero prop floats or sinks
        if self.bm.verts:
            min_z = min(v.co.z for v in self.bm.verts)
            if abs(min_z) > 1e-6:
                for v in self.bm.verts:
                    v.co.z -= min_z

        mesh = bpy.data.meshes.new(f"Mesh_{self.prop_name}")
        self.bm.to_mesh(mesh)
        self.bm.free()

        for m in self._mat_order:
            mesh.materials.append(m)

        # Compute final bounds & face count
        verts_co = [v.co for v in mesh.vertices]
        min_v = Vector((min(v.x for v in verts_co), min(v.y for v in verts_co), min(v.z for v in verts_co)))
        max_v = Vector((max(v.x for v in verts_co), max(v.y for v in verts_co), max(v.z for v in verts_co)))
        dims = max_v - min_v
        face_count = len(mesh.polygons)

        col = bpy.data.collections.new(self.prop_name)
        col.instance_offset = (0.0, 0.0, 0.0)
        parent_collection.children.link(col)

        obj = bpy.data.objects.new(f"Obj_{self.prop_name}", mesh)
        obj.location = (0.0, 0.0, 0.0)
        col.objects.link(obj)

        # Mark collection as Blender Asset Browser asset
        col.asset_mark()
        col.asset_data.description = description
        col.asset_data.author = "Purdue Campus Map Swarm (lib_props)"
        for tg in tags:
            col.asset_data.tags.new(tg)

        return {
            "collection": col,
            "object": obj,
            "name": self.prop_name,
            "faces": face_count,
            "verts": len(mesh.vertices),
            "materials": [m.name for m in self._mat_order],
            "min_xyz": [round(min_v.x, 4), round(min_v.y, 4), round(min_v.z, 4)],
            "max_xyz": [round(max_v.x, 4), round(max_v.y, 4), round(max_v.z, 4)],
            "dims_m": [round(dims.x, 3), round(dims.y, 3), round(dims.z, 3)],
        }


# =============================================================================
# 4. GROUP 1 (LIGHTING) & GROUP 2 (SEATING & EDGE) + BLUE LIGHT BUILDERS
# =============================================================================

def _add_acorn_luminaire_head(pb: PropBuilder, base_xyz, scale=1.0):
    """Add ornate fitter capital, 4 scroll ribs, prismatic acorn globe, warm LED core, reflector & finial."""
    bx, by, bz = base_xyz
    s = scale
    # 1. Stepped fitter capital
    fitter_prof = [
        (0.052 * s, 0.000 * s),
        (0.072 * s, 0.025 * s),
        (0.062 * s, 0.055 * s),
        (0.088 * s, 0.105 * s),
        (0.118 * s, 0.160 * s),
        (0.128 * s, 0.185 * s),
        (0.112 * s, 0.210 * s),
    ]
    pb.add_lathe(fitter_prof, "CAST_IRON_BLACK", segs=16, center=(bx, by, bz), smooth=True)

    # 4 decorative cast-iron volute brackets cradling the fitter
    for k in range(4):
        ang = k * (math.pi * 0.5)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [
            (bx + ca * 0.058 * s, by + sa * 0.058 * s, bz + 0.020 * s),
            (bx + ca * 0.098 * s, by + sa * 0.098 * s, bz + 0.075 * s),
            (bx + ca * 0.132 * s, by + sa * 0.132 * s, bz + 0.135 * s),
            (bx + ca * 0.118 * s, by + sa * 0.118 * s, bz + 0.185 * s),
        ]
        pb.add_sweep_tube(pts, 0.011 * s, "CAST_IRON_BLACK", segs=6, smooth=True)

    # 2. Prismatic glass acorn globe (Holophane historic profile)
    globe_prof = [
        (0.105 * s, 0.205 * s),
        (0.145 * s, 0.245 * s),
        (0.185 * s, 0.315 * s),
        (0.206 * s, 0.405 * s),
        (0.202 * s, 0.495 * s),
        (0.175 * s, 0.575 * s),
        (0.125 * s, 0.635 * s),
        (0.078 * s, 0.668 * s),
    ]
    pb.add_lathe(globe_prof, "ACORN_GLASS", segs=20, center=(bx, by, bz), smooth=True, cap_bot=False, cap_top=False)

    # 3. Internal warm 3000K LED emitter column + dark-sky downward reflector cone
    pb.add_cylinder((bx, by, bz + 0.29 * s), 0.042 * s, 0.048 * s, 0.19 * s, "EMIT_WARM", segs=12, smooth=True)
    pb.add_lathe([
        (0.140 * s, 0.560 * s),
        (0.085 * s, 0.610 * s),
        (0.020 * s, 0.635 * s),
    ], "STAINLESS", segs=14, center=(bx, by, bz), smooth=True, cap_bot=False)

    # 4. Cast-iron stepped dome crown & pointed finial spire
    cap_prof = [
        (0.118 * s, 0.648 * s),
        (0.128 * s, 0.662 * s),
        (0.095 * s, 0.692 * s),
        (0.052 * s, 0.715 * s),
        (0.026 * s, 0.735 * s),
        (0.034 * s, 0.758 * s),
        (0.018 * s, 0.790 * s),
        (0.003 * s, 0.855 * s),
    ]
    pb.add_lathe(cap_prof, "CAST_IRON_BLACK", segs=14, center=(bx, by, bz), smooth=True, cap_top=False)


def _add_purdue_acorn_base_and_shaft(pb: PropBuilder, shaft_top_z=3.20):
    """Historic Purdue stepped octagonal pedestal base + 12-flute tapered cast-iron shaft."""
    # Octagonal stepped pedestal (Z = 0.00 to 0.90 m)
    ped_prof = [
        (0.205, 0.000),
        (0.205, 0.055),
        (0.180, 0.085),
        (0.172, 0.125),
        (0.150, 0.160),
        (0.132, 0.560),
        (0.148, 0.595),
        (0.122, 0.640),
        (0.096, 0.750),
        (0.106, 0.790),
        (0.084, 0.840),
        (0.072, 0.900),
    ]
    pb.add_lathe(ped_prof, "CAST_IRON_BLACK", segs=8, smooth=False, phase=math.pi / 8.0)

    # 4 base anchor bolts on plinth flange
    for k in range(4):
        ang = math.radians(45.0 + k * 90.0)
        pb.add_hex_bolt((0.182 * math.cos(ang), 0.182 * math.sin(ang), 0.055),
                        radius=0.014, height=0.016, mat_key="CAST_IRON_BLACK")

    # Recessed handhole access door on pedestal face
    pb.add_box((0.0, -0.142, 0.36), (0.095, 0.014, 0.18), "CAST_IRON_BLACK", bevel=0.004)
    pb.add_hex_bolt((0.0, -0.150, 0.42), radius=0.008, height=0.008, mat_key="STAINLESS")

    # 12-flute tapered cast-iron column shaft (Z = 0.90 to shaft_top_z)
    shaft_prof = [
        (0.070, 0.900),
        (0.066, 1.450),
        (0.060, 2.050),
        (0.054, 2.650),
        (0.050, shaft_top_z),
    ]
    pb.add_lathe(shaft_prof, "CAST_IRON_BLACK", segs=24, flutes=12, flute_amp=0.0045, smooth=True, cap_bot=False, cap_top=False)

    # Decorative mid-shaft astragal ring collars + Purdue banner mounting stubs
    for rz, rr in [(1.12, 0.078), (2.55, 0.066), (shaft_top_z - 0.06, 0.066)]:
        pb.add_lathe([
            (rr - 0.012, rz - 0.025),
            (rr, rz - 0.010),
            (rr, rz + 0.010),
            (rr - 0.012, rz + 0.025),
        ], "CAST_IRON_BLACK", segs=16, smooth=True, cap_bot=False, cap_top=False)

    # Classic Purdue twin banner-arm rod brackets at Z=2.55 and Z=1.78
    for bz in (1.80, 2.55):
        pb.add_cylinder((-0.34, 0.0, bz), 0.010, 0.010, 0.68, "CAST_IRON_BLACK",
                        segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), smooth=True)
        for sx in (-0.34, 0.34):
            pb.add_cylinder((sx, 0.0, bz - 0.018), 0.016, 0.016, 0.036, "PURDUE_GOLD", segs=8, smooth=True)


def build_lamp_purdue_acorn_single(parent, mats):
    pb = PropBuilder("Prop_Lamp_PurdueAcorn_Single", mats)
    _add_purdue_acorn_base_and_shaft(pb, shaft_top_z=3.20)
    _add_acorn_luminaire_head(pb, (0.0, 0.0, 3.20), scale=1.0)
    return pb.finalize(parent,
                       "Historic Purdue black fluted cast-iron acorn lamppost (~4.05 m), warm LED core.",
                       ["Purdue", "Lighting", "Lamppost", "Acorn"])


def build_lamp_purdue_acorn_double(parent, mats):
    pb = PropBuilder("Prop_Lamp_PurdueAcorn_Double", mats)
    _add_purdue_acorn_base_and_shaft(pb, shaft_top_z=3.18)

    # Central ornamental finial crown between twin arms
    crown_prof = [
        (0.068, 3.18),
        (0.082, 3.24),
        (0.062, 3.34),
        (0.072, 3.40),
        (0.044, 3.52),
        (0.022, 3.64),
        (0.004, 3.80),
    ]
    pb.add_lathe(crown_prof, "CAST_IRON_BLACK", segs=12, smooth=True, cap_top=False)

    # Twin gracefully swept S-scroll promenade arms along +/-X
    for side in (-1.0, 1.0):
        arm_pts = [
            (side * 0.055, 0.0, 3.16),
            (side * 0.16, 0.0, 3.10),
            (side * 0.30, 0.0, 3.14),
            (side * 0.44, 0.0, 3.26),
            (side * 0.54, 0.0, 3.38),
            (side * 0.56, 0.0, 3.44),
        ]
        pb.add_sweep_tube(arm_pts, 0.024, "CAST_IRON_BLACK", segs=10, smooth=True)
        # Decorative under-scroll brace
        brace_pts = [
            (side * 0.058, 0.0, 2.86),
            (side * 0.18, 0.0, 2.94),
            (side * 0.30, 0.0, 3.04),
            (side * 0.38, 0.0, 3.19),
        ]
        pb.add_sweep_tube(brace_pts, 0.013, "CAST_IRON_BLACK", segs=8, smooth=True)
        _add_acorn_luminaire_head(pb, (side * 0.56, 0.0, 3.42), scale=0.94)

    return pb.finalize(parent,
                       "Twin-arm historic Purdue promenade acorn lamppost (~4.22 m tall, 1.5 m span).",
                       ["Purdue", "Lighting", "Lamppost", "Acorn", "Double"])


def _add_street_led_luminaire(pb: PropBuilder, tip_xyz, side=1.0):
    """Sleek modern West Lafayette / Mitch Daniels Blvd architectural LED shoebox luminaire."""
    tx, ty, tz = tip_xyz
    # Tenon slip-fitter collar
    pb.add_cylinder((tx - side * 0.08, ty, tz), 0.036, 0.036, 0.16, "DARK_BRONZE",
                    segs=10, rot_euler=(0.0, side * math.pi * 0.5, 0.0), smooth=True)
    # Main aerodynamic die-cast housing
    hx = tx + side * 0.30
    pb.add_box((hx, ty, tz + 0.015), (0.64, 0.29, 0.072), "DARK_BRONZE", bevel=0.014, bevel_segs=1)
    # Cooling fins along top of housing
    for k in range(-3, 4):
        pb.add_box((hx + side * 0.02, ty + k * 0.034, tz + 0.056), (0.48, 0.008, 0.016), "DARK_BRONZE")
    # Twist-lock photocell dome sensor on rear top
    pb.add_cylinder((tx + side * 0.10, ty, tz + 0.050), 0.030, 0.026, 0.052, "STEEL_BLACK", segs=10, smooth=True)
    # Recessed LED optical lens bank underneath
    pb.add_box((hx + side * 0.04, ty, tz - 0.022), (0.46, 0.21, 0.010), "EMIT_NEUTRAL")


def _add_street_led_pole(pb: PropBuilder):
    """9.0 m modern West Lafayette / Mitch Daniels Blvd dark architectural arterial light pole."""
    # Square heavy base plate + 4 anchor bolts
    pb.add_box((0.0, 0.0, 0.014), (0.36, 0.36, 0.028), "DARK_BRONZE", bevel=0.004)
    for sx in (-0.135, 0.135):
        for sy in (-0.135, 0.135):
            pb.add_hex_bolt((sx, sy, 0.028), radius=0.018, height=0.022, mat_key="GALVANIZED")
    # Cast clamshell transformer base shroud (Z = 0.028 to 0.36 m)
    pb.add_lathe([
        (0.180, 0.028),
        (0.168, 0.180),
        (0.140, 0.310),
        (0.114, 0.360),
    ], "DARK_BRONZE", segs=12, smooth=False)
    # Tapered 9.0 m pole shaft (20-seg smooth cylinder + decorative base/mid collars)
    pb.add_cylinder((0.0, 0.0, 0.35), 0.110, 0.060, 8.65, "DARK_BRONZE", segs=20, smooth=True)
    # Decorative cast base neck collar & mid-pole Purdue banner clamp brackets at Z = 4.2 m
    pb.add_lathe([(0.122, 0.355), (0.126, 0.375), (0.114, 0.395)], "DARK_BRONZE", segs=20, smooth=True)
    for bz in (3.85, 4.75):
        pb.add_cylinder((0.0, 0.0, bz - 0.02), 0.098, 0.098, 0.045, "DARK_BRONZE", segs=16, smooth=True)
        pb.add_cylinder((-0.38, 0.0, bz), 0.011, 0.011, 0.76, "DARK_BRONZE",
                        segs=8, rot_euler=(0.0, math.pi * 0.5, 0.0), smooth=True)
        for sx in (-0.38, 0.38):
            pb.add_cylinder((sx, 0.0, bz - 0.016), 0.015, 0.015, 0.032, "PURDUE_GOLD", segs=8, smooth=True)
    # Inspection handhole plate near base
    pb.add_box((0.0, -0.108, 0.68), (0.085, 0.012, 0.16), "DARK_BRONZE", bevel=0.003)
    pb.add_hex_bolt((0.0, -0.114, 0.74), radius=0.007, height=0.008, mat_key="STAINLESS")
    # Top decorative weather cap at Z = 9.00 m
    pb.add_lathe([
        (0.068, 8.98),
        (0.072, 9.02),
        (0.045, 9.06),
        (0.005, 9.09),
    ], "DARK_BRONZE", segs=18, smooth=True, cap_top=False)


def build_lamp_street_led_single(parent, mats):
    pb = PropBuilder("Prop_Lamp_StreetLED_Single", mats)
    _add_street_led_pole(pb)
    # Mounting clamp collar at Z = 8.45 m
    pb.add_cylinder((0.0, 0.0, 8.36), 0.076, 0.076, 0.20, "DARK_BRONZE", segs=14, smooth=True)
    # Upswept 2.2 m mast arm along +X
    arm_pts = [
        (0.06, 0.0, 8.46),
        (0.45, 0.0, 8.62),
        (0.95, 0.0, 8.78),
        (1.50, 0.0, 8.88),
        (2.05, 0.0, 8.91),
        (2.22, 0.0, 8.91),
    ]
    radii = [0.044, 0.040, 0.036, 0.032, 0.029, 0.028]
    pb.add_sweep_tube(arm_pts, 0.035, "DARK_BRONZE", segs=12, smooth=True, radii=radii)
    _add_street_led_luminaire(pb, (2.22, 0.0, 8.91), side=1.0)
    return pb.finalize(parent,
                       "Modern 9 m West Lafayette / Mitch Daniels Blvd single-arm LED street pole.",
                       ["Purdue", "Lighting", "StreetLight", "LED"])


def build_lamp_street_led_double(parent, mats):
    pb = PropBuilder("Prop_Lamp_StreetLED_Double", mats)
    _add_street_led_pole(pb)
    pb.add_cylinder((0.0, 0.0, 8.36), 0.078, 0.078, 0.22, "DARK_BRONZE", segs=14, smooth=True)
    for side in (-1.0, 1.0):
        arm_pts = [
            (side * 0.06, 0.0, 8.46),
            (side * 0.45, 0.0, 8.62),
            (side * 0.95, 0.0, 8.78),
            (side * 1.50, 0.0, 8.88),
            (side * 2.05, 0.0, 8.91),
            (side * 2.22, 0.0, 8.91),
        ]
        radii = [0.044, 0.040, 0.036, 0.032, 0.029, 0.028]
        pb.add_sweep_tube(arm_pts, 0.035, "DARK_BRONZE", segs=12, smooth=True, radii=radii)
        _add_street_led_luminaire(pb, (side * 2.22, 0.0, 8.91), side=side)
    return pb.finalize(parent,
                       "Modern 9 m West Lafayette / Mitch Daniels Blvd twin-arm median LED street pole.",
                       ["Purdue", "Lighting", "StreetLight", "LED", "Double"])


def build_lamp_pedestrian_bollard(parent, mats):
    pb = PropBuilder("Prop_Lamp_Pedestrian_Bollard", mats)
    # Recessed base anchor ring & lower column body (Z = 0.00 to 0.77 m)
    body_prof = [
        (0.095, 0.000),
        (0.095, 0.025),
        (0.084, 0.035),
        (0.084, 0.755),
        (0.089, 0.765),
        (0.089, 0.785),
        (0.076, 0.785),
    ]
    pb.add_lathe(body_prof, "DARK_BRONZE", segs=20, smooth=True)

    # Clear protective polycarbonate optical sleeve
    pb.add_cylinder((0.0, 0.0, 0.780), 0.075, 0.075, 0.155, "ACORN_GLASS", segs=20, smooth=True, cap_ends=False)

    # Internal down-firing warm LED emitter core + glare-control louver stack
    pb.add_cylinder((0.0, 0.0, 0.895), 0.046, 0.038, 0.032, "EMIT_WARM", segs=14, smooth=True)
    # Parabolic stainless reflector cone at bottom of optical head
    pb.add_lathe([
        (0.068, 0.788),
        (0.042, 0.822),
        (0.015, 0.858),
    ], "STAINLESS", segs=16, smooth=True, cap_bot=False)
    # 3 concentric architectural louver rings
    for lz in (0.818, 0.855, 0.892):
        pb.add_lathe([
            (0.074, lz),
            (0.066, lz + 0.006),
            (0.066, lz + 0.010),
            (0.074, lz + 0.004),
        ], "DARK_BRONZE", segs=18, smooth=True, cap_bot=False, cap_top=False)

    # 4 vertical cast structural head ribs
    for k in range(4):
        ang = k * math.pi * 0.5 + math.pi * 0.25
        pb.add_box((0.081 * math.cos(ang), 0.081 * math.sin(ang), 0.858),
                   (0.016, 0.014, 0.165), "DARK_BRONZE", rot_euler=(0.0, 0.0, ang))

    # Chamfered flat-dome weatherproof cap (Z = 0.935 to 1.000 m)
    cap_prof = [
        (0.089, 0.935),
        (0.089, 0.962),
        (0.080, 0.985),
        (0.055, 0.996),
        (0.004, 1.000),
    ]
    pb.add_lathe(cap_prof, "DARK_BRONZE", segs=20, smooth=True, cap_top=False)
    return pb.finalize(parent,
                       "1.0 m modern illuminated Purdue architectural pedestrian path bollard.",
                       ["Purdue", "Lighting", "Bollard"])


# =============================================================================
# GROUP 2: SEATING & EDGE ARCHITECTURE
# =============================================================================

def build_bench_purdue_steelslat(parent, mats):
    pb = PropBuilder("Prop_Bench_Purdue_SteelSlat", mats)
    L = 1.83
    # Ergonomic S-curve seat & back cross-section points (Y = depth, Z = height)
    # Front sits toward -Y, backrest rises at +Y
    seat_curve = [
        (-0.26, 0.415),  # rolled front bullnose
        (-0.22, 0.445),
        (-0.14, 0.448),
        (-0.04, 0.436),
        (0.06,  0.428),
        (0.15,  0.436),  # seat pocket
        (0.21,  0.495),  # lower lumbar curve
        (0.245, 0.595),
        (0.275, 0.705),
        (0.300, 0.815),  # top backrest
    ]

    # 3 heavy sculpted cast-steel legs/frames at X = -0.82, 0.0, +0.82
    for fx in (-0.82, 0.0, 0.82):
        # Continuous seat/back cradle rib
        rib_pts = [(fx, y, z - 0.018) for (y, z) in seat_curve]
        pb.add_sweep_rect(rib_pts, 0.032, 0.022, "STEEL_BLACK", up_hint=(1, 0, 0))
        # Front leg curving smoothly down to ground pad at Z=0
        fleg = [
            (fx, -0.20, 0.42),
            (fx, -0.21, 0.28),
            (fx, -0.24, 0.12),
            (fx, -0.26, 0.015),
        ]
        pb.add_sweep_rect(fleg, 0.034, 0.038, "STEEL_BLACK", up_hint=(1, 0, 0))
        # Rear leg curving down from lumbar joint to rear ground pad
        rleg = [
            (fx, 0.18, 0.44),
            (fx, 0.21, 0.28),
            (fx, 0.24, 0.12),
            (fx, 0.26, 0.015),
        ]
        pb.add_sweep_rect(rleg, 0.034, 0.038, "STEEL_BLACK", up_hint=(1, 0, 0))
        # Horizontal lower leg stretcher bar
        pb.add_box((fx, 0.0, 0.20), (0.026, 0.44, 0.028), "STEEL_BLACK")
        # Surface-mount anchor foot plates + bolts
        for py in (-0.26, 0.26):
            pb.add_box((fx, py, 0.007), (0.085, 0.085, 0.014), "STEEL_BLACK")
            pb.add_hex_bolt((fx, py, 0.014), radius=0.010, height=0.010, mat_key="STAINLESS")

    # 2 sculpted curved loop armrests on left & right ends (+ sleek center armrest/divider)
    for ax in (-0.86, 0.0, 0.86):
        arm_pts = [
            (ax, -0.22, 0.445),
            (ax, -0.23, 0.560),
            (ax, -0.18, 0.625),
            (ax, -0.02, 0.635),
            (ax,  0.14, 0.630),
            (ax,  0.24, 0.610),
        ]
        pb.add_sweep_rect(arm_pts, 0.030, 0.018, "STEEL_BLACK", up_hint=(1, 0, 0))

    # 13 horizontal curved steel slats spanning full 1.83 m length
    slat_specs = [
        # (y, z, tilt_rx_deg, width_m)
        (-0.255, 0.422, 52.0, 0.038),
        (-0.215, 0.448, 12.0, 0.040),
        (-0.148, 0.450, -4.0, 0.042),
        (-0.078, 0.443, -8.0, 0.042),
        (-0.008, 0.435, -6.0, 0.042),
        ( 0.062, 0.432,  2.0, 0.042),
        ( 0.132, 0.438, 16.0, 0.040),
        # Backrest slats
        ( 0.212, 0.505, 72.0, 0.042),
        ( 0.236, 0.572, 74.0, 0.042),
        ( 0.256, 0.638, 75.0, 0.042),
        ( 0.275, 0.704, 76.0, 0.042),
        ( 0.292, 0.770, 77.0, 0.042),
        ( 0.306, 0.830, 82.0, 0.036),  # top rolled rail
    ]
    for sy, sz, deg, sw in slat_specs:
        pb.add_box((0.0, sy, sz), (L, sw, 0.012), "STEEL_BLACK",
                   rot_euler=(math.radians(deg), 0.0, 0.0), bevel=0.002)

    # Under-seat structural longitudinal tie tube
    pb.add_cylinder((-0.82, 0.0, 0.36), 0.016, 0.016, 1.64, "STEEL_BLACK",
                    segs=10, rot_euler=(0.0, math.pi * 0.5, 0.0), smooth=True)

    return pb.finalize(parent,
                       "Classic 1.83 m Purdue curved black steel-slat campus bench with armrests.",
                       ["Purdue", "Seating", "Bench", "Steel"])


def build_bench_purdue_teak_limestone(parent, mats):
    pb = PropBuilder("Prop_Bench_Purdue_TeakLimestone", mats)
    L = 2.10
    # Twin dressed Indiana Bedford Limestone plinth blocks (Z = 0.00 to 0.375 m)
    for lx in (-0.72, 0.72):
        # Shadow-gap base plinth shoe
        pb.add_box((lx, 0.0, 0.012), (0.20, 0.48, 0.024), "DARK_BRONZE")
        # Solid chamfered Bedford limestone support block
        pb.add_box((lx, 0.0, 0.198), (0.24, 0.52, 0.352), "LIMESTONE", bevel=0.012, bevel_segs=1)
        # Knife-plate dark steel mounting saddle bar
        pb.add_box((lx, 0.0, 0.388), (0.14, 0.50, 0.028), "STEEL_BLACK", bevel=0.003)

    # Twin longitudinal under-deck steel stringer rails
    for ry in (-0.18, 0.18):
        pb.add_box((0.0, ry, 0.390), (1.96, 0.036, 0.026), "STEEL_BLACK")

    # 7 beveled Ipe / Teak hardwood deck slats (Z = 0.405 to 0.455 m)
    n_slats = 7
    slat_w = 0.064
    gap = 0.012
    total_d = n_slats * slat_w + (n_slats - 1) * gap
    y0 = -0.5 * total_d + 0.5 * slat_w
    for i in range(n_slats):
        sy = y0 + i * (slat_w + gap)
        pb.add_box((0.0, sy, 0.430), (L, slat_w, 0.048), "TEAK", bevel=0.004, bevel_segs=1)

    # Brushed stainless architectural end-cap trim bars & through-rod heads
    for sx in (-L * 0.5 - 0.006, L * 0.5 + 0.006):
        pb.add_box((sx, 0.0, 0.430), (0.012, total_d + 0.008, 0.042), "STAINLESS", bevel=0.002)

    # 2 sleek cantilevered dark-steel armrest / skate-deterrent loops (WALC / Loeb Plaza signature)
    for ax in (-0.42, 0.42):
        arm_pts = [
            (ax, -0.25, 0.455),
            (ax, -0.25, 0.575),
            (ax, -0.18, 0.610),
            (ax,  0.18, 0.610),
            (ax,  0.25, 0.575),
            (ax,  0.25, 0.455),
        ]
        pb.add_sweep_rect(arm_pts, 0.026, 0.014, "STEEL_BLACK", up_hint=(1, 0, 0))

    return pb.finalize(parent,
                       "2.10 m modern WALC/Loeb plaza bench: Indiana limestone plinths + teak hardwood slats.",
                       ["Purdue", "Seating", "Bench", "Teak", "Limestone"])


def build_seatwall_limestone_2m(parent, mats):
    pb = PropBuilder("Prop_Seatwall_Limestone_2m", mats)
    # Exact Section 1.1 & brief specs: 2.00 m long, 0.51 m tall, 0.48 m chamfered Bedford limestone cap
    # 1. Stepped Bedford limestone water-table plinth base (Z = 0.00 to 0.064 m)
    pb.add_box((0.0, 0.0, 0.032), (2.00, 0.440, 0.064), "LIMESTONE", bevel=0.006, bevel_segs=2)
    # 2. Courser brick masonry wall (Z = 0.064 to 0.398 m) with recessed top shadow reveal & 3 vertical bay reveals
    pb.add_box((0.0, 0.0, 0.231), (2.00, 0.418, 0.334), "BRICK", bevel=0.003)
    pb.add_box((0.0, 0.0, 0.404), (2.00, 0.396, 0.022), "CONCRETE")  # recessed shadow drip reveal under cap
    # Subtle brick soldier-course pilasters at module ends
    for px in (-0.985, 0.985):
        pb.add_box((px, 0.0, 0.231), (0.030, 0.424, 0.330), "BRICK")

    # 3. 3 dressed Bedford limestone coping slabs across 2.00 m with crisp 6 mm expansion joints & 2-seg chamfers
    n_slabs = 3
    joint = 0.006
    slab_len = (2.00 - n_slabs * joint) / n_slabs
    for i in range(n_slabs):
        cx = -1.00 + (i + 0.5) * (2.00 / n_slabs)
        # Main chamfered coping stone (Z = 0.415 to 0.510 m)
        pb.add_box((cx, 0.0, 0.4625), (slab_len, 0.480, 0.095), "LIMESTONE", bevel=0.014, bevel_segs=2)
        # Mortar joint fill strip recessed slightly
        pb.add_box((cx + slab_len * 0.5 + joint * 0.5, 0.0, 0.460), (joint + 0.002, 0.464, 0.086), "CONCRETE")

    # Subtle architectural dark-bronze skateboard deterrent clips + pins at the two inner joints
    for jx in (-0.333, 0.333):
        for jy in (-0.236, 0.236):
            pb.add_box((jx, jy, 0.502), (0.026, 0.030, 0.022), "DARK_BRONZE", bevel=0.004, bevel_segs=2)

    return pb.finalize(parent,
                       "2.0 m modular Purdue seatwall: 0.51 m tall, 0.48 m chamfered Bedford limestone cap over brick.",
                       ["Purdue", "Seatwall", "Limestone", "Masonry"])


def build_seatwall_limestone_corner(parent, mats):
    pb = PropBuilder("Prop_Seatwall_Limestone_Corner", mats)
    # 90-degree L-corner module matching Prop_Seatwall_Limestone_2m exact cross-section (0.51 m tall, 0.48 m cap)
    # Water-table footing base (L-shape via 2 cleanly abutted beveled blocks)
    pb.add_box((0.39, 0.0, 0.032), (1.22, 0.440, 0.064), "LIMESTONE", bevel=0.006, bevel_segs=2)
    pb.add_box((0.0, 0.608, 0.032), (0.440, 0.785, 0.064), "LIMESTONE", bevel=0.006, bevel_segs=2)
    # Brick masonry body (Z = 0.064 to 0.398 m) + recessed shadow reveal under coping
    pb.add_box((0.395, 0.0, 0.231), (1.21, 0.418, 0.334), "BRICK", bevel=0.003)
    pb.add_box((0.0, 0.605, 0.231), (0.418, 0.790, 0.334), "BRICK", bevel=0.003)
    pb.add_box((0.395, 0.0, 0.404), (1.20, 0.396, 0.022), "CONCRETE")
    pb.add_box((0.0, 0.605, 0.404), (0.396, 0.780, 0.022), "CONCRETE")

    # Limestone coping stones (Z = 0.415 to 0.510 m, width 0.480 m) with crisp 2-seg chamfers
    pb.add_box((0.0, 0.0, 0.4625), (0.480, 0.480, 0.095), "LIMESTONE", bevel=0.014, bevel_segs=2)
    pb.add_box((0.623, 0.0, 0.4625), (0.754, 0.480, 0.095), "LIMESTONE", bevel=0.014, bevel_segs=2)
    pb.add_box((0.0, 0.623, 0.4625), (0.480, 0.754, 0.095), "LIMESTONE", bevel=0.014, bevel_segs=2)
    # Recessed mortar joint fills
    pb.add_box((0.243, 0.0, 0.460), (0.008, 0.464, 0.086), "CONCRETE")
    pb.add_box((0.0, 0.243, 0.460), (0.464, 0.008, 0.086), "CONCRETE")
    # Bronze deterrent clips at the corner joints
    for cx, cy in [(0.243, -0.236), (0.243, 0.236), (-0.236, 0.243), (0.236, 0.243)]:
        pb.add_box((cx, cy, 0.502), (0.026, 0.026, 0.022), "DARK_BRONZE", bevel=0.004, bevel_segs=2)

    return pb.finalize(parent,
                       "90-degree corner Purdue seatwall matching 0.51 m tall, 0.48 m Bedford limestone coping.",
                       ["Purdue", "Seatwall", "Limestone", "Corner"])


def build_bollard_granite(parent, mats):
    pb = PropBuilder("Prop_Bollard_Granite", mats)
    # 0.90 m tall architectural gray granite plaza bollard with recessed reveal rings & domed crown
    prof = [
        (0.146, 0.000),
        (0.146, 0.032),
        (0.138, 0.042),
        (0.144, 0.052),
        (0.135, 0.700),
        (0.126, 0.712),  # reveal groove 1
        (0.126, 0.728),
        (0.135, 0.740),
        (0.134, 0.770),
        (0.125, 0.782),  # reveal groove 2
        (0.125, 0.798),
        (0.133, 0.810),
        (0.132, 0.842),
        (0.118, 0.868),
        (0.085, 0.888),
        (0.042, 0.898),
        (0.004, 0.900),
    ]
    pb.add_lathe(prof, "GRANITE", segs=32, smooth=True, cap_top=False)
    return pb.finalize(parent,
                       "0.90 m dressed gray granite Purdue plaza security bollard with reveal grooves.",
                       ["Purdue", "Bollard", "Granite"])


def build_bollard_blacksteel(parent, mats):
    pb = PropBuilder("Prop_Bollard_BlackSteel", mats)
    # Bolted circular base plate + 4 hex anchor bolts
    pb.add_cylinder((0.0, 0.0, 0.000), 0.128, 0.124, 0.018, "STEEL_BLACK", segs=20, smooth=True)
    for k in range(4):
        ang = k * math.pi * 0.5 + math.pi * 0.25
        pb.add_hex_bolt((0.102 * math.cos(ang), 0.102 * math.sin(ang), 0.018),
                        radius=0.012, height=0.014, mat_key="STAINLESS")
    # Heavy Schedule-80 satin black steel pipe column
    body_prof = [
        (0.084, 0.018),
        (0.084, 0.680),
        (0.081, 0.685),
        (0.081, 0.745),  # band 1 recess
        (0.084, 0.750),
        (0.084, 0.785),
        (0.081, 0.790),
        (0.081, 0.845),  # band 2 recess
        (0.086, 0.852),
        (0.088, 0.868),
        (0.082, 0.882),
        (0.062, 0.902),
        (0.032, 0.916),
        (0.004, 0.920),
    ]
    pb.add_lathe(body_prof, "STEEL_BLACK", segs=24, smooth=True, cap_top=False)
    # Twin recessed Purdue Old Gold high-visibility safety bands
    for bz0, bz1 in [(0.690, 0.740), (0.795, 0.840)]:
        pb.add_cylinder((0.0, 0.0, bz0), 0.0835, 0.0835, bz1 - bz0, "PURDUE_GOLD", segs=24, smooth=True, cap_ends=False)
    return pb.finalize(parent,
                       "0.92 m Purdue satin black steel security bollard with gold reflective bands.",
                       ["Purdue", "Bollard", "Steel"])


# =============================================================================
# GROUP 3: CAMPUS AMENITIES & TRANSIT (START: BLUE LIGHT)
# =============================================================================

def build_bluelight_emergency_phone(parent, mats):
    pb = PropBuilder("Prop_BlueLight_EmergencyPhone", mats)
    # 1. Stepped base flange + 4 anchor bolt covers (Z = 0.00 to 0.11 m)
    pb.add_box((0.0, 0.0, 0.025), (0.36, 0.32, 0.050), "CONCRETE", bevel=0.006)
    pb.add_box((0.0, 0.0, 0.075), (0.32, 0.28, 0.050), "STEEL_BLACK", bevel=0.006)
    for sx in (-0.135, 0.135):
        for sy in (-0.115, 0.115):
            pb.add_hex_bolt((sx, sy, 0.100), radius=0.012, height=0.014, mat_key="STAINLESS")

    # 2. Main Purdue Architectural Black rounded-corner steel tower column (Z = 0.10 to 2.52 m)
    pb.add_box((0.0, 0.0, 1.31), (0.27, 0.23, 2.42), "STEEL_BLACK", bevel=0.028, bevel_segs=2)

    # 3. High-contrast vertical "EMERGENCY / 911" panels on Front (upper), Left, Right & Back
    # Front upper graphic above call panel (Z = 1.60 to 2.28 m) and side full-height graphics (Z = 0.55 to 2.38 m)
    pb.add_uv_quad((0.0, -0.1165, 1.94), 0.17, 0.66, (0, -1, 0), (0, 0, 1), "SIGN_BLUELIGHT")
    pb.add_uv_quad((0.0,  0.1165, 1.48), 0.20, 1.72, (0,  1, 0), (0, 0, 1), "SIGN_BLUELIGHT")
    pb.add_uv_quad((-0.1365, 0.0, 1.48), 0.17, 1.72, (-1, 0, 0), (0, 0, 1), "SIGN_BLUELIGHT")
    pb.add_uv_quad(( 0.1365, 0.0, 1.48), 0.17, 1.72, ( 1, 0, 0), (0, 0, 1), "SIGN_BLUELIGHT")

    # 4. Recessed ADA Stainless Call Panel (front face, Z = 1.02 to 1.50 m)
    pb.add_box((0.0, -0.114, 1.26), (0.21, 0.018, 0.46), "DARK_BRONZE", bevel=0.004)
    pb.add_box((0.0, -0.121, 1.26), (0.185, 0.010, 0.42), "STAINLESS", bevel=0.002)
    # Perforated speaker grille horizontal louver slots (upper half of call panel)
    for k in range(5):
        pb.add_box((0.0, -0.127, 1.36 + k * 0.018), (0.12, 0.006, 0.008), "STEEL_BLACK")
    # Prominent red tactile "PUSH FOR HELP" emergency call button + metallic guard bezel
    pb.add_cylinder((0.0, -0.125, 1.20), 0.036, 0.036, 0.014, "STEEL_BLACK",
                    segs=16, rot_euler=(math.pi * 0.5, 0.0, 0.0), smooth=True)
    pb.add_cylinder((0.0, -0.132, 1.20), 0.028, 0.026, 0.016, "EMERGENCY_RED",
                    segs=16, rot_euler=(math.pi * 0.5, 0.0, 0.0), smooth=True)
    # Auxiliary keypad / braille instruction plate below button
    pb.add_box((0.0, -0.127, 1.10), (0.11, 0.008, 0.065), "STEEL_BLACK", bevel=0.002)
    for gx in (-0.03, 0.0, 0.03):
        for gz in (1.085, 1.115):
            pb.add_box((gx, -0.132, gz), (0.016, 0.006, 0.014), "STAINLESS")

    # 5. Area Downlight Hood illuminating call panel (Z = 2.34 to 2.46 m)
    pb.add_box((0.0, -0.145, 2.41), (0.20, 0.075, 0.070), "STEEL_BLACK", bevel=0.005)
    pb.add_box((0.0, -0.145, 2.373), (0.15, 0.045, 0.008), "EMIT_NEUTRAL")

    # 6. Signature Stepped Collar + Glowing Cobalt-Blue Polycarbonate Beacon Dome (Z = 2.52 to 2.86 m)
    collar_prof = [
        (0.118, 2.520),
        (0.118, 2.555),
        (0.105, 2.570),
        (0.098, 2.595),
    ]
    pb.add_lathe(collar_prof, "STEEL_BLACK", segs=20, smooth=True)
    # Internal intense cobalt-blue LED beacon emitter core
    pb.add_cylinder((0.0, 0.0, 2.610), 0.048, 0.045, 0.145, "EMIT_BLUE", segs=14, smooth=True)
    # Outer refractive blue polycarbonate dome
    dome_prof = [
        (0.094, 2.595),
        (0.094, 2.745),
        (0.088, 2.785),
        (0.072, 2.820),
        (0.044, 2.848),
        (0.005, 2.860),
    ]
    pb.add_lathe(dome_prof, "BLUE_DOME_GLASS", segs=20, smooth=True, cap_bot=False, cap_top=False)

    return pb.finalize(parent,
                       "2.86 m signature Purdue Blue-Light Emergency Phone tower with cobalt beacon dome & ADA panel.",
                       ["Purdue", "Safety", "BlueLight", "Emergency"])


def build_trash_recycling_station(parent, mats):
    pb = PropBuilder("Prop_TrashRecycling_Station", mats)
    # Shared heavy steel skid base frame with 4 leveling feet at Z = 0.00 m
    for fx in (-0.56, -0.10, 0.10, 0.56):
        for fy in (-0.23, 0.23):
            pb.add_cylinder((fx, fy, 0.000), 0.024, 0.024, 0.018, "STEEL_BLACK", segs=8, smooth=False)
    pb.add_box((0.0, 0.0, 0.036), (1.24, 0.52, 0.036), "STEEL_BLACK", bevel=0.004)

    # Build two paired Purdue bins: Left (-0.32) = LANDFILL/TRASH, Right (+0.32) = RECYCLING
    specs = [
        (-0.32, "STEEL_BLACK", "SIGN_TRASH", False),
        ( 0.32, "RECYCLE_BLUE", "SIGN_RECYCLE", True),
    ]
    for bx, hood_mat, plaque_mat, is_recycle in specs:
        # Inner dark waste liner cylinder
        pb.add_cylinder((bx, 0.0, 0.054), 0.215, 0.215, 0.72, "DARK_PIT", segs=16, smooth=True)
        # Bottom & top heavy structural steel hoops
        for hz in (0.075, 0.42, 0.765):
            pb.add_cylinder((bx, 0.0, hz), 0.245, 0.245, 0.032, "STEEL_BLACK", segs=18, smooth=True)
        # 16 vertical architectural flat-steel slats around barrel perimeter
        for k in range(16):
            ang = 2.0 * math.pi * k / 16.0
            sx = bx + 0.238 * math.cos(ang)
            sy = 0.238 * math.sin(ang)
            pb.add_box((sx, sy, 0.43), (0.012, 0.044, 0.71), "STEEL_BLACK", rot_euler=(0.0, 0.0, ang))
        # Subtle Purdue Gold accent collar ring right under the rain hood
        pb.add_cylinder((bx, 0.0, 0.796), 0.250, 0.250, 0.022, "PURDUE_GOLD", segs=18, smooth=True)
        # Rain-bonnet dome hood (Z = 0.818 to 1.055 m) with recessed front/back throw opening
        pb.add_lathe([
            (0.256, 0.818),
            (0.256, 0.845),
            (0.244, 0.860),
            (0.244, 0.990),
            (0.220, 1.032),
            (0.145, 1.052),
            (0.010, 1.058),
        ], hood_mat, segs=18, center=(bx, 0.0, 0.0), smooth=True, cap_top=False)
        # Recessed throw-chute dark opening faceplate (front & back)
        for sy_dir in (-1.0, 1.0):
            pb.add_box((bx, sy_dir * 0.238, 0.920), (0.24, 0.032, 0.11), "DARK_PIT", bevel=0.004)
            if is_recycle:
                # Restrictor plate with circular bottle slot + flat paper slot on recycling chute
                pb.add_box((bx, sy_dir * 0.248, 0.920), (0.22, 0.012, 0.095), "RECYCLE_BLUE")
                pb.add_cylinder((bx - 0.055, sy_dir * 0.252, 0.920), 0.032, 0.032, 0.014, "DARK_PIT",
                                segs=12, rot_euler=(math.pi * 0.5, 0.0, 0.0), smooth=True)
                pb.add_box((bx + 0.045, sy_dir * 0.252, 0.920), (0.095, 0.014, 0.020), "DARK_PIT")
            # Crisp graphic header plaque mounted below hood on front & back
            pb.add_box((bx, sy_dir * 0.250, 0.725), (0.27, 0.014, 0.135), "STEEL_BLACK", bevel=0.002)
            pb.add_uv_quad((bx, sy_dir * 0.2585, 0.725), 0.255, 0.122, (0.0, sy_dir, 0.0), (0, 0, 1), plaque_mat)

    return pb.finalize(parent,
                       "Paired Purdue black steel-slat Landfill + Recycling dual-stream campus station.",
                       ["Purdue", "Amenity", "Trash", "Recycling"])


def build_bikerack_ushape(parent, mats):
    pb = PropBuilder("Prop_BikeRack_UShape", mats)
    # Two heavy rectangular surface-mount steel anchor flange plates (Z = 0.00 to 0.012 m)
    half_w = 0.35
    for sx in (-half_w, half_w):
        pb.add_box((sx, 0.0, 0.006), (0.14, 0.14, 0.012), "STEEL_BLACK", bevel=0.002)
        for bx in (-0.045, 0.045):
            for by in (-0.045, 0.045):
                pb.add_hex_bolt((sx + bx, by, 0.012), radius=0.009, height=0.010, mat_key="STAINLESS")
        # Welded base gusset collar around tube foot
        pb.add_cylinder((sx, 0.0, 0.012), 0.038, 0.030, 0.024, "STEEL_BLACK", segs=14, smooth=True)

    # Smooth continuous bent inverted-U tubular hoop (Schedule-40 2" pipe, r=0.027 m)
    pts = [(-half_w, 0.0, 0.012), (-half_w, 0.0, 0.62)]
    # Top semicircular/flattened arch (radius 0.20 m corners + flat crown at Z=0.84)
    n_arc = 14
    for i in range(n_arc + 1):
        ang = math.pi - (math.pi * i) / n_arc
        px = -half_w + 0.18 * (1.0 + math.cos(ang)) if i <= n_arc // 2 else half_w - 0.18 * (1.0 - math.cos(ang))
        # Clean circular top arch of radius half_w centered at Z = 0.84 - half_w = 0.49?
        # Standard campus staple rack has tighter 0.18 m corner radii + flat top at Z=0.84:
        pass
    # Build crisp flat-top rounded-corner staple path
    r_bend = 0.16
    z_top = 0.84
    pts = [(-half_w, 0.0, 0.012), (-half_w, 0.0, z_top - r_bend)]
    for i in range(1, 7):
        ang = math.pi - (math.pi * 0.5) * (i / 6.0)
        pts.append((-(half_w - r_bend) + r_bend * math.cos(ang), 0.0, (z_top - r_bend) + r_bend * math.sin(ang)))
    for i in range(0, 7):
        ang = math.pi * 0.5 - (math.pi * 0.5) * (i / 6.0)
        pts.append(((half_w - r_bend) + r_bend * math.cos(ang), 0.0, (z_top - r_bend) + r_bend * math.sin(ang)))
    pts.append((half_w, 0.0, 0.012))
    pb.add_sweep_tube(pts, 0.027, "STEEL_BLACK", segs=14, smooth=True)

    # Mid-height horizontal crossbar (prevents lock-slip) + central security badge plate
    pb.add_cylinder((-half_w, 0.0, 0.54), 0.018, 0.018, 2.0 * half_w, "STEEL_BLACK",
                    segs=12, rot_euler=(0.0, math.pi * 0.5, 0.0), smooth=True)
    pb.add_box((0.0, 0.0, 0.54), (0.14, 0.012, 0.055), "PURDUE_GOLD", bevel=0.002)

    return pb.finalize(parent,
                       "Heavy-duty Purdue inverted-U campus staple bike rack (0.76 m wide x 0.84 m tall).",
                       ["Purdue", "BikeRack", "Mobility"])


def build_bikerack_wave5(parent, mats):
    pb = PropBuilder("Prop_BikeRack_Wave5", mats)
    # 5-arch continuous serpentine wave bike rack (1.85 m long x 0.54 m deep x 0.86 m tall)
    # Twin wide heavy base runner channels at X = -0.88 and +0.88, plus longitudinal tie rails
    for ry in (-0.24, 0.24):
        pb.add_box((0.0, ry, 0.008), (1.86, 0.055, 0.016), "STEEL_BLACK", bevel=0.002)
    for sx in (-0.86, 0.0, 0.86):
        pb.add_box((sx, 0.0, 0.008), (0.065, 0.54, 0.016), "STEEL_BLACK", bevel=0.002)
        for by in (-0.23, 0.23):
            pb.add_hex_bolt((sx, by, 0.016), radius=0.009, height=0.010, mat_key="STAINLESS")

    # Continuous 5-crest sinusoidal wave pipe along X from -0.84 to +0.84 (Z oscillating 0.04..0.85 m)
    n_pts = 72
    pts = []
    # Start & end welded neatly to base runner at Z = 0.016
    for i in range(n_pts + 1):
        t = i / n_pts  # 0..1 -> 5 full crests (9 half-waves? Wait: 5 crests = cos or sin^(...):
        # 5 crests: at t = 0.06, 0.28, 0.50, 0.72, 0.94 -> 4.5 periods from trough to trough = 5 arches!
        # Using phase from -pi/2 to 9*pi - pi/2 -> sin starts at -1 (bottom), hits +1 five times (5 crests!), ends at -1 (bottom)!
        ang = -0.5 * math.pi + t * (10.0 * math.pi)
        px = -0.84 + 1.68 * t
        s_val = 0.5 * (1.0 + math.sin(ang))  # 0 at troughs, 1 at 5 crests
        # Slightly broaden crests/troughs like real bent steel wave racks
        pz = 0.032 + 0.818 * (s_val ** 0.88)
        pts.append((px, 0.0, pz))

    pb.add_sweep_tube(pts, 0.024, "STEEL_BLACK", segs=12, smooth=True)

    # Welded foot collar pads at the 6 ground-contact troughs
    for k in range(6):
        tx = -0.84 + k * (1.68 / 5.0)
        pb.add_box((tx, 0.0, 0.018), (0.075, 0.14, 0.014), "STEEL_BLACK", bevel=0.002)

    return pb.finalize(parent,
                       "1.86 m 5-loop continuous wave steel bike rack on bolted base rails.",
                       ["Purdue", "BikeRack", "Wave", "Mobility"])


def build_citybus_shelter(parent, mats):
    pb = PropBuilder("Prop_CityBus_Shelter", mats)
    # West Lafayette / Purdue CityBus Glass & Dark-Metal Transit Shelter
    # Footprint: 3.70 m wide (X: -1.85..+1.85), 1.75 m deep (Y: -0.875..+0.875), Open front facing -Y
    W = 3.66
    D = 1.68
    H = 2.36

    # 1. Structural columns (4 rear + 2 front side-panel posts) with bolted steel base plates at Z=0
    col_positions = [
        (-W * 0.5,  D * 0.5),
        (-W * 0.17, D * 0.5),
        ( W * 0.17, D * 0.5),
        ( W * 0.5,  D * 0.5),
        (-W * 0.5, -D * 0.42),
        ( W * 0.5, -D * 0.42),
    ]
    for cx, cy in col_positions:
        pb.add_box((cx, cy, 0.009), (0.18, 0.18, 0.018), "DARK_BRONZE", bevel=0.003)
        for bx in (-0.062, 0.062):
            for by in (-0.062, 0.062):
                pb.add_hex_bolt((cx + bx, cy + by, 0.018), radius=0.009, height=0.010, mat_key="STAINLESS")
        pb.add_box((cx, cy, H * 0.5 + 0.01), (0.092, 0.092, H), "DARK_BRONZE", bevel=0.006)

    # Horizontal lower kick-rails (Z = 0.14 m, leaving sweeping clearance!) & upper transom beams (Z = 2.24 m)
    for hz in (0.15, 2.24):
        pb.add_box((0.0, D * 0.5, hz), (W, 0.062, 0.065), "DARK_BRONZE", bevel=0.004)
        pb.add_box((-W * 0.5, 0.04, hz), (0.062, D * 0.92, 0.065), "DARK_BRONZE", bevel=0.004)
        pb.add_box(( W * 0.5, 0.04, hz), (0.062, D * 0.92, 0.065), "DARK_BRONZE", bevel=0.004)
    # Front top header lintel beam spanning full shelter width
    pb.add_box((0.0, -D * 0.42, 2.28), (W + 0.10, 0.085, 0.10), "DARK_BRONZE", bevel=0.005)

    # 2. Tempered Safety Glass Glazing (3 back bays + 1 left wind-screen bay) + stainless glass clamps
    back_bays = [(-1.22, 1.14), (0.0, 1.16), (1.22, 1.14)]
    for bx, bw in back_bays:
        pb.add_box((bx, D * 0.5, 1.195), (bw, 0.014, 1.98), "SAFETY_GLASS")
        # Mid-height frosted safety decal band (subtle thin stainless/gold architectural stripe)
        pb.add_box((bx, D * 0.5 - 0.009, 1.08), (bw - 0.02, 0.004, 0.045), "PURDUE_GOLD")
        for cz in (0.38, 2.02):
            for sx in (-bw * 0.48, bw * 0.48):
                pb.add_box((bx + sx, D * 0.5, cz), (0.045, 0.032, 0.042), "STAINLESS", bevel=0.003)

    # Left side wind-screen glass panel
    pb.add_box((-W * 0.5, 0.04, 1.195), (0.014, D * 0.84, 1.98), "SAFETY_GLASS")
    pb.add_box((-W * 0.5 + 0.009, 0.04, 1.08), (0.004, D * 0.82, 0.045), "PURDUE_GOLD")

    # 3. Right Side Wall: Double-Sided Illuminated CityBus Route Map Lightbox Cabinet
    pb.add_box((W * 0.5, 0.04, 1.20), (0.14, 1.24, 1.84), "DARK_BRONZE", bevel=0.010)
    # Outer & inner CityBus Route Map backlit display faces
    pb.add_uv_quad((W * 0.5 + 0.072, 0.04, 1.20), 1.08, 1.62, ( 1, 0, 0), (0, 0, 1), "SIGN_CITYBUS_MAP")
    pb.add_uv_quad((W * 0.5 - 0.072, 0.04, 1.20), 1.08, 1.62, (-1, 0, 0), (0, 0, 1), "SIGN_CITYBUS_MAP")

    # 4. Cantilevered Barrel-Vaulted Architectural Roof Canopy (Z = 2.34 to 2.60 m)
    roof_w = W + 0.34
    roof_d = D + 0.42
    # Perimeter cantilevered dark-metal fascia gutter frame
    pb.add_box((0.0, -roof_d * 0.5 + 0.04, 2.38), (roof_w, 0.08, 0.12), "DARK_BRONZE", bevel=0.005)
    pb.add_box((0.0,  roof_d * 0.5 - 0.04, 2.38), (roof_w, 0.08, 0.12), "DARK_BRONZE", bevel=0.005)
    pb.add_box((-roof_w * 0.5 + 0.04, 0.0, 2.38), (0.08, roof_d, 0.12), "DARK_BRONZE", bevel=0.005)
    pb.add_box(( roof_w * 0.5 - 0.04, 0.0, 2.38), (0.08, roof_d, 0.12), "DARK_BRONZE", bevel=0.005)

    # 5 arched roof rafters + segmented translucent polycarbonate barrel-vault skylight
    n_seg = 6
    y_vals = [-roof_d * 0.48 + (roof_d * 0.96) * (i / n_seg) for i in range(n_seg + 1)]
    z_vals = [2.42 + 0.18 * math.sin(math.pi * i / n_seg) for i in range(n_seg + 1)]
    for rx in (-W * 0.5, -W * 0.17, W * 0.17, W * 0.5):
        rpts = [(rx, y_vals[i], z_vals[i]) for i in range(n_seg + 1)]
        pb.add_sweep_rect(rpts, 0.055, 0.045, "DARK_BRONZE", up_hint=(1, 0, 0))
    for i in range(n_seg):
        ym = 0.5 * (y_vals[i] + y_vals[i + 1])
        zm = 0.5 * (z_vals[i] + z_vals[i + 1]) + 0.018
        dy = y_vals[i + 1] - y_vals[i]
        dz = z_vals[i + 1] - z_vals[i]
        seg_len = math.hypot(dy, dz)
        ang = math.atan2(dz, dy)
        pb.add_box((0.0, ym, zm), (roof_w - 0.14, seg_len + 0.005, 0.016), "CANOPY_POLYCARB",
                   rot_euler=(ang, 0.0, 0.0))

    # Recessed LED soffit linear downlight strip under roof center
    pb.add_box((0.0, 0.04, 2.52), (2.40, 0.09, 0.032), "DARK_BRONZE")
    pb.add_box((0.0, 0.04, 2.502), (2.30, 0.06, 0.008), "EMIT_WARM")

    # Crisp CityBus Transit Header Blade along front roof fascia
    pb.add_uv_quad((0.0, -roof_d * 0.5 - 0.002, 2.385), 2.20, 0.11, (0, -1, 0), (0, 0, 1), "SIGN_CITYBUS_HDR")

    # 5. Interior Mounted Slatted Dark-Steel Transit Bench (along back wall, Z = 0.00 to 0.48 m)
    bench_x = -0.32
    bench_y = D * 0.5 - 0.34
    for lx in (bench_x - 0.80, bench_x, bench_x + 0.80):
        pb.add_box((lx, bench_y, 0.008), (0.09, 0.38, 0.016), "STEEL_BLACK")
        pb.add_box((lx, bench_y, 0.22), (0.045, 0.055, 0.42), "STEEL_BLACK")
        pb.add_box((lx, bench_y, 0.425), (0.045, 0.44, 0.028), "STEEL_BLACK")
    for k in range(5):
        sy = bench_y - 0.18 + k * 0.090
        pb.add_box((bench_x, sy, 0.452), (1.88, 0.068, 0.020), "STEEL_BLACK", bevel=0.003)
    # Divider armrests on transit bench
    for ax in (bench_x - 0.88, bench_x, bench_x + 0.88):
        pb.add_sweep_rect([
            (ax, bench_y - 0.18, 0.46),
            (ax, bench_y - 0.18, 0.58),
            (ax, bench_y + 0.18, 0.58),
            (ax, bench_y + 0.18, 0.46),
        ], 0.024, 0.016, "STEEL_BLACK", up_hint=(1, 0, 0))

    return pb.finalize(parent,
                       "3.7 m West Lafayette CityBus glass & dark-metal shelter with canopy, bench & route map.",
                       ["Purdue", "Transit", "CityBus", "Shelter"])


def build_wayfinding_monolith(parent, mats):
    pb = PropBuilder("Prop_Wayfinding_Monolith", mats)
    # Signature Purdue Corbin-Design campus map & wayfinding monolith (2.48 m tall x 0.92 m wide)
    # 1. Indiana Bedford Limestone Plinth Base (Z = 0.00 to 0.36 m) with crisp 2-seg chamfers
    pb.add_box((0.0, 0.0, 0.020), (0.98, 0.34, 0.040), "LIMESTONE", bevel=0.006, bevel_segs=2)
    pb.add_box((0.0, 0.0, 0.195), (0.94, 0.30, 0.315), "LIMESTONE", bevel=0.012, bevel_segs=2)
    # Dark shadow-reveal collar between limestone plinth and bronze kiosk cabinet
    pb.add_box((0.0, 0.0, 0.368), (0.84, 0.22, 0.032), "STEEL_BLACK", bevel=0.003)

    # 2. Dark-Bronze / Purdue Black Architectural Monolith Body (Z = 0.384 to 2.38 m)
    pb.add_box((0.0, 0.0, 1.382), (0.86, 0.21, 1.996), "DARK_BRONZE", bevel=0.010, bevel_segs=2)

    # 3. Brushed Purdue Old Gold vertical side accent channels & top reveal band
    for sx in (-0.436, 0.436):
        pb.add_box((sx, 0.0, 1.382), (0.028, 0.148, 1.96), "PURDUE_GOLD", bevel=0.004, bevel_segs=2)
        for rz in (0.65, 1.38, 2.10):
            pb.add_box((sx, 0.0, rz), (0.034, 0.160, 0.014), "DARK_BRONZE")
    pb.add_box((0.0, 0.0, 2.365), (0.91, 0.25, 0.036), "PURDUE_GOLD", bevel=0.005, bevel_segs=2)

    # 4. Bold Architectural Overhanging Crown Cap (Z = 2.38 to 2.48 m) + soffit downlight strip
    pb.add_box((0.0, 0.0, 2.418), (0.98, 0.32, 0.068), "DARK_BRONZE", bevel=0.009, bevel_segs=2)
    pb.add_box((0.0, 0.0, 2.464), (0.90, 0.25, 0.028), "DARK_BRONZE", bevel=0.007, bevel_segs=2)

    # 5. Double-Sided Recessed Illuminated Purdue Campus Map & Directory Display (Z = 0.78 to 2.26 m)
    for sy_dir in (-1.0, 1.0):
        # Gold perimeter bezel frame around map vitrine
        pb.add_box((0.0, sy_dir * 0.106, 1.52), (0.76, 0.016, 1.44), "PURDUE_GOLD", bevel=0.004, bevel_segs=2)
        pb.add_box((0.0, sy_dir * 0.111, 1.52), (0.73, 0.010, 1.41), "STEEL_BLACK")
        # High-resolution packed Purdue Campus Map + Directory face
        pb.add_uv_quad((0.0, sy_dir * 0.1175, 1.52), 0.71, 1.38, (0.0, sy_dir, 0.0), (0, 0, 1), "SIGN_WAYFINDING")
        # Recessed under-crown warm LED map-wash bar
        pb.add_box((0.0, sy_dir * 0.135, 2.380), (0.64, 0.020, 0.008), "EMIT_WARM")
        # Lower decorative architectural reveal grooves on kick panel (Z = 0.45 to 0.72 m)
        for rz in (0.50, 0.60, 0.70):
            pb.add_box((0.0, sy_dir * 0.107, rz), (0.74, 0.008, 0.010), "PURDUE_GOLD")

    return pb.finalize(parent,
                       "2.48 m Purdue dark-bronze, Old Gold & Bedford limestone campus map wayfinding monolith.",
                       ["Purdue", "Wayfinding", "Signage", "Map"])


# =============================================================================
# GROUP 4: ROADWAY & UTILITY INFRASTRUCTURE
# =============================================================================

def _add_traffic_signal_head(pb: PropBuilder, center_xyz, normal_dir=(0, -1, 0), scale=1.0):
    """Add 3-aspect vertical MUTCD traffic signal head with yellow-bordered backplate, tunnel visors & lenses."""
    cx, cy, cz = center_xyz
    n = Vector(normal_dir).normalized()
    up = Vector((0, 0, 1))
    right = up.cross(n).normalized()
    rot_z = math.atan2(n.y, n.x) + math.pi * 0.5  # maps local -Y to normal_dir
    s = scale

    # Outer reflective yellow-bordered MUTCD backplate (0.50 m x 1.24 m)
    cvec = Vector((cx, cy, cz))
    pb.add_box(cvec - n * (0.05 * s), (0.52 * s, 0.016 * s, 1.26 * s),
               "YELLOW_REFLECT", rot_euler=(0.0, 0.0, rot_z))
    pb.add_box(cvec - n * (0.044 * s), (0.46 * s, 0.018 * s, 1.20 * s),
               "STEEL_BLACK", rot_euler=(0.0, 0.0, rot_z))
    # Main 3-section signal housing body
    pb.add_box(cvec + n * (0.06 * s), (0.34 * s, 0.22 * s, 1.04 * s),
               "STEEL_BLACK", rot_euler=(0.0, 0.0, rot_z), bevel=0.012 * s)

    # 3 optical lenses (Red top, Amber middle, Green bottom) + deep cylindrical tunnel visors
    lens_specs = [(0.32 * s, "SIG_RED_DIM"), (0.0, "SIG_AMBER_DIM"), (-0.32 * s, "SIG_GREEN_ON")]
    for dz, mat_k in lens_specs:
        l_pos = Vector((cx, cy, cz + dz)) + n * (0.165 * s)
        # Optical lens disc
        # Align cylinder Z axis with normal n
        rot_l = Euler((math.pi * 0.5, 0.0, rot_z), "XYZ")
        pb.add_cylinder(l_pos, 0.115 * s, 0.110 * s, 0.022 * s, mat_k,
                        segs=14, rot_euler=(rot_l.x, rot_l.y, rot_l.z), smooth=True)
        # Deep tunnel visor hood (top half-arch cylinder shell approximated cleanly as offset angled tube)
        v_base = l_pos + n * (0.010 * s) + Vector((0, 0, 0.015 * s))
        pb.add_cylinder(v_base, 0.132 * s, 0.125 * s, 0.20 * s, "STEEL_BLACK",
                        segs=12, rot_euler=(rot_l.x, rot_l.y, rot_l.z), smooth=True, cap_ends=False)


def build_traffic_signal_mast_arm(parent, mats):
    pb = PropBuilder("Prop_TrafficSignal_MastArm", mats)
    # Cantilevered arterial traffic signal pole (6.80 m tall, 7.60 m mast arm along +X)
    # 1. Heavy octagonal/square anchor base plate + 8 anchor bolts
    pb.add_box((0.0, 0.0, 0.020), (0.52, 0.52, 0.040), "STEEL_BLACK", bevel=0.006)
    for k in range(8):
        ang = k * (math.pi * 0.25) + math.pi * 0.125
        pb.add_hex_bolt((0.22 * math.cos(ang), 0.22 * math.sin(ang), 0.040),
                        radius=0.020, height=0.026, mat_key="GALVANIZED")
    # Tapered vertical mast pole (Z = 0.04 to 6.80 m)
    pb.add_cylinder((0.0, 0.0, 0.04), 0.165, 0.098, 6.76, "STEEL_BLACK", segs=16, smooth=True)
    # Base handhole plate & top weather cap
    pb.add_box((0.0, -0.162, 0.52), (0.12, 0.016, 0.20), "STEEL_BLACK", bevel=0.004)
    pb.add_lathe([(0.108, 6.78), (0.108, 6.83), (0.06, 6.87), (0.005, 6.89)],
                 "STEEL_BLACK", segs=14, smooth=True, cap_top=False)

    # 2. Bolted Mast-Arm Flange Collar + 7.60 m Tapered Cantilevered Mast Arm at Z = 5.65 m
    pb.add_cylinder((0.0, 0.0, 5.42), 0.135, 0.135, 0.46, "STEEL_BLACK", segs=14, smooth=True)
    pb.add_box((0.14, 0.0, 5.65), (0.06, 0.30, 0.34), "STEEL_BLACK", bevel=0.005)
    for bz in (5.52, 5.78):
        for by in (-0.11, 0.11):
            pb.add_hex_bolt((0.17, by, bz), radius=0.015, height=0.020, mat_key="GALVANIZED")

    arm_pts = [
        (0.16, 0.0, 5.65),
        (1.60, 0.0, 5.78),
        (3.40, 0.0, 5.88),
        (5.40, 0.0, 5.95),
        (7.55, 0.0, 5.99),
    ]
    arm_radii = [0.112, 0.098, 0.082, 0.068, 0.054]
    pb.add_sweep_tube(arm_pts, 0.08, "STEEL_BLACK", segs=14, smooth=True, radii=arm_radii)

    # 3. Two Overhead 3-Aspect Signal Heads mounted on mast arm (X = 3.60 m & X = 6.30 m)
    for hx, hz in [(3.65, 5.38), (6.35, 5.48)]:
        # Mounting clamp + astro-bracket arm
        pb.add_cylinder((hx, 0.0, hz + 0.50), 0.095, 0.095, 0.16, "STEEL_BLACK",
                        segs=12, rot_euler=(0.0, math.pi * 0.5, 0.0), smooth=True)
        pb.add_box((hx, -0.06, hz + 0.34), (0.06, 0.14, 0.34), "STEEL_BLACK")
        _add_traffic_signal_head(pb, (hx, -0.14, hz), normal_dir=(0, -1, 0), scale=1.0)

    # 4. Pole-Mounted Side 3-Aspect Near-Side Signal Head (Z = 3.75 m)
    pb.add_box((0.20, 0.0, 3.75), (0.28, 0.07, 0.07), "STEEL_BLACK")
    _add_traffic_signal_head(pb, (0.36, -0.06, 3.75), normal_dir=(0, -1, 0), scale=0.88)

    # 5. West Lafayette Green Street-Name Blade on Mast Arm ("MITCH DANIELS BLVD", X = 1.80 m)
    pb.add_box((1.78, -0.11, 5.80), (1.72, 0.036, 0.42), "GALVANIZED", bevel=0.004)
    pb.add_uv_quad((1.78, -0.130, 5.80), 1.68, 0.39, (0, -1, 0), (0, 0, 1), "SIGN_BLADE_MITCH")
    pb.add_uv_quad((1.78, -0.090, 5.80), 1.68, 0.39, (0,  1, 0), (0, 0, 1), "SIGN_BLADE_MITCH")

    # 6. Pedestrian Countdown Signal Box (Z = 2.65 m) + Yellow ADA Pushbutton (Z = 1.12 m)
    pb.add_box((-0.26, -0.04, 2.65), (0.28, 0.06, 0.06), "STEEL_BLACK")
    pb.add_box((-0.36, -0.04, 2.65), (0.44, 0.24, 0.42), "STEEL_BLACK", bevel=0.010)
    # Visor rim around pedestrian signal display
    pb.add_box((-0.36, -0.19, 2.83), (0.42, 0.14, 0.022), "STEEL_BLACK")
    pb.add_uv_quad((-0.36, -0.162, 2.65), 0.38, 0.36, (0, -1, 0), (0, 0, 1), "SIGN_PED")

    # ADA Ped Pushbutton housing on lower pole
    pb.add_box((0.0, -0.185, 1.12), (0.12, 0.065, 0.22), "YELLOW_REFLECT", bevel=0.006)
    pb.add_cylinder((0.0, -0.220, 1.08), 0.026, 0.024, 0.018, "STAINLESS",
                    segs=12, rot_euler=(math.pi * 0.5, 0.0, 0.0), smooth=True)

    return pb.finalize(parent,
                       "West Lafayette cantilevered arterial traffic signal mast arm with 3-aspect heads, blade & ped signal.",
                       ["Purdue", "Roadway", "TrafficSignal", "Infrastructure"])


def build_pedestrian_crossing_beacon(parent, mats):
    pb = PropBuilder("Prop_Pedestrian_CrossingBeacon", mats)
    # Modern West Lafayette RRFB Crosswalk Sign Post (3.45 m tall)
    # 1. Bolted steel breakaway base flange + square post (Z = 0.00 to 3.10 m)
    pb.add_box((0.0, 0.0, 0.009), (0.22, 0.22, 0.018), "STEEL_BLACK", bevel=0.003)
    for bx in (-0.08, 0.08):
        for by in (-0.08, 0.08):
            pb.add_hex_bolt((bx, by, 0.018), radius=0.010, height=0.012, mat_key="GALVANIZED")
    pb.add_box((0.0, 0.0, 0.10), (0.086, 0.086, 0.18), "STEEL_BLACK", bevel=0.004)
    pb.add_box((0.0, 0.0, 1.56), (0.064, 0.064, 3.10), "STEEL_BLACK", bevel=0.003)

    # 2. Fluorescent Yellow-Green W11-2 Diamond Pedestrian Crossing Sign (0.76 m square rotated 45 deg at Z=2.50)
    # Build backing aluminum diamond + upright-UV front face!
    pb.add_box((0.0, -0.042, 2.52), (0.72, 0.008, 0.72), "GALVANIZED",
               rot_euler=(0.0, math.radians(45.0), 0.0))
    # Front diamond graphic (rotated 45 deg in world, using diamond polygon with upright UVs so pedestrian stands upright!)
    half_diag = 0.72 * 0.5 * math.sqrt(2.0)
    cz = 2.52
    y_f = -0.0475
    d_pts = [(0.0, y_f, cz - half_diag), (half_diag, y_f, cz), (0.0, y_f, cz + half_diag), (-half_diag, y_f, cz)]
    d_verts = [pb.bm.verts.new(p) for p in d_pts]
    f_d = pb.bm.faces.new(d_verts)
    f_d.material_index = pb.mat_id("SIGN_CROSSWALK")
    f_d.smooth = False
    # Map diamond corners cleanly to square texture corners rotated 45 deg -> actually our W11-2 texture has upright pedestrian + square border!
    # Wait: if texture has a square border along edges 0..1, mapping diamond corners to (0,0),(1,0),(1,1),(0,1) rotates the pedestrian 45 deg!
    # Instead, let's check: map diamond corners to (0.5,0),(1,0.5),(0.5,1),(0,0.5) so pedestrian is upright, OR let's draw the border on the diamond?
    # Better: map UV using (0.5 + x/(2*half_diag), 0.5 + (z-cz)/(2*half_diag))? No, then square border gets clipped at corners!
    # BEST: Add a sleek black border frame around the 4 diamond edges in 3D/uv OR map the square border directly:
    # Let's map upright (0.5 + x/(2*half_diag), 0.5 + (z-cz)/(2*half_diag)) AND add a crisp black diamond outer rim frame!
    for loop in f_d.loops:
        co = loop.vert.co
        u = 0.5 + co.x / (2.0 * half_diag)
        v = 0.5 + (co.z - cz) / (2.0 * half_diag)
        loop[pb.uv_layer].uv = (u, v)
    # Crisp thin black perimeter trim frame around the diamond edges
    for i in range(4):
        p0 = Vector(d_pts[i])
        p1 = Vector(d_pts[(i + 1) % 4])
        pb.add_sweep_rect([p0 + Vector((0, -0.002, 0)), p1 + Vector((0, -0.002, 0))],
                          0.018, 0.008, "STEEL_BLACK", up_hint=(0, -1, 0))

    # 3. Twin RRFB Amber Flashing LED Light Bar (Z = 1.94 m) + upper protective weather hood
    pb.add_box((0.0, -0.055, 1.94), (0.62, 0.075, 0.115), "STEEL_BLACK", bevel=0.007, bevel_segs=2)
    pb.add_box((0.0, -0.088, 1.998), (0.60, 0.052, 0.012), "STEEL_BLACK", bevel=0.002)  # visor brow
    for lx in (-0.19, 0.19):
        pb.add_box((lx, -0.094, 1.94), (0.18, 0.014, 0.072), "RRFB_AMBER_ON", bevel=0.003)
    # Side confirmation LEDs + rear mounting clamp collars
    for sx in (-0.312, 0.312):
        pb.add_box((sx, -0.055, 1.94), (0.010, 0.036, 0.055), "RRFB_AMBER_ON")
    for cz in (1.66, 2.25, 2.75):
        pb.add_box((0.0, 0.0, cz), (0.082, 0.082, 0.036), "GALVANIZED", bevel=0.003)
        pb.add_hex_bolt((0.0, 0.044, cz), radius=0.008, height=0.010, mat_key="STAINLESS")

    # 4. Downward Arrow Plaque W16-7P (Z = 1.66 m)
    pb.add_box((0.0, -0.042, 1.66), (0.58, 0.008, 0.28), "GALVANIZED", bevel=0.002)
    pb.add_uv_quad((0.0, -0.0475, 1.66), 0.57, 0.27, (0, -1, 0), (0, 0, 1), "SIGN_ARROW")

    # 5. Yellow ADA Pushbutton Assembly (Z = 1.12 m)
    pb.add_box((0.0, -0.068, 1.12), (0.13, 0.072, 0.24), "YELLOW_REFLECT", bevel=0.007, bevel_segs=2)
    pb.add_cylinder((0.0, -0.106, 1.07), 0.026, 0.024, 0.018, "STAINLESS",
                    segs=16, rot_euler=(math.pi * 0.5, 0.0, 0.0), smooth=True)

    # 6. Top Tilted Monocrystalline Solar PV Panel & Battery Controller Box (Z = 3.05 to 3.45 m)
    pb.add_box((0.0, 0.07, 3.00), (0.20, 0.14, 0.22), "STEEL_BLACK", bevel=0.008, bevel_segs=2)  # battery cabinet
    tilt = math.radians(-35.0)
    pb.add_box((0.0, 0.0, 3.26), (0.48, 0.36, 0.032), "STAINLESS", rot_euler=(tilt, 0.0, 0.0), bevel=0.005, bevel_segs=2)
    # Angled solar panel support struts
    for sx in (-0.14, 0.14):
        pb.add_sweep_tube([(sx, 0.02, 3.05), (sx, 0.08, 3.24)], 0.010, "GALVANIZED", segs=8, smooth=True)
    # Solar PV top face with clean UV
    n_sol = (Euler((tilt, 0.0, 0.0), "XYZ").to_matrix() @ Vector((0, 0, 1))).normalized()
    u_sol = (Euler((tilt, 0.0, 0.0), "XYZ").to_matrix() @ Vector((0, 1, 0))).normalized()
    pb.add_uv_quad(Vector((0.0, 0.0, 3.26)) + n_sol * 0.018, 0.44, 0.32, n_sol, u_sol, "SOLAR_PV")

    return pb.finalize(parent,
                       "3.45 m West Lafayette RRFB pedestrian crossing beacon with solar panel, LED bar & W11-2 sign.",
                       ["Purdue", "Roadway", "Crosswalk", "RRFB"])


def build_stopsign_post(parent, mats):
    pb = PropBuilder("Prop_StopSign_Post", mats)
    # MUTCD R1-1 30-inch (0.76 m) Octagonal STOP Sign + "ALL WAY" plaque on galvanized breakaway post
    # Breakaway ground base flange + 4 anchor bolts + stub sleeve (Z = 0.00 to 0.16 m)
    pb.add_box((0.0, 0.0, 0.008), (0.18, 0.18, 0.016), "GALVANIZED", bevel=0.003, bevel_segs=2)
    for bx in (-0.064, 0.064):
        for by in (-0.064, 0.064):
            pb.add_hex_bolt((bx, by, 0.016), radius=0.009, height=0.011, mat_key="STAINLESS")
    pb.add_box((0.0, 0.0, 0.085), (0.072, 0.072, 0.15), "GALVANIZED", bevel=0.004, bevel_segs=2)
    for bz in (0.055, 0.125):
        pb.add_cylinder((-0.046, 0.0, bz), 0.008, 0.008, 0.092, "STAINLESS",
                        segs=6, rot_euler=(0.0, math.pi * 0.5, 0.0), smooth=False)
    # Main galvanized square post (Z = 0.016 to 2.90 m) + top weather cap
    pb.add_box((0.0, 0.0, 1.46), (0.054, 0.054, 2.88), "GALVANIZED", bevel=0.004, bevel_segs=2)
    pb.add_box((0.0, 0.0, 2.905), (0.060, 0.060, 0.016), "STEEL_BLACK", bevel=0.003)
    # Clamping brackets, rear stiffening channel bars & hex mounting bolts
    for bz in (2.30, 2.74, 2.02):
        pb.add_box((0.0, -0.024, bz), (0.084, 0.024, 0.040), "STAINLESS", bevel=0.003)
        pb.add_hex_bolt((0.0, 0.032, bz), radius=0.008, height=0.010, mat_key="STAINLESS")
    pb.add_box((0.0, -0.032, 2.52), (0.44, 0.012, 0.032), "GALVANIZED", bevel=0.002)  # rear Z-bar stiffener

    # 0.76 m Octagonal STOP Sign centered at Z = 2.52 m + subtle extruded aluminum edge lip
    pb.add_uv_octagon_sign((0.0, -0.042, 2.52), 0.76, 0.009, "SIGN_STOP", "GALVANIZED", normal_dir=(0, -1, 0))
    # Twin stainless carriage bolt heads + washers on sign face
    for bz in (2.30, 2.74):
        pb.add_cylinder((0.0, -0.047, bz), 0.010, 0.010, 0.008, "STAINLESS",
                        segs=10, rot_euler=(math.pi * 0.5, 0.0, 0.0), smooth=True)

    # Auxiliary "ALL WAY" R1-3P plaque at Z = 2.02 m (0.46 m x 0.16 m)
    pb.add_box((0.0, -0.040, 2.02), (0.46, 0.009, 0.16), "GALVANIZED", bevel=0.002, bevel_segs=2)
    pb.add_uv_quad((0.0, -0.0460, 2.02), 0.455, 0.155, (0, -1, 0), (0, 0, 1), "SIGN_ALLWAY")

    return pb.finalize(parent,
                       "2.95 m MUTCD 30-inch octagonal STOP sign with ALL WAY plaque on breakaway steel post.",
                       ["Purdue", "Roadway", "Sign", "StopSign"])


def build_streetsign_post(parent, mats):
    pb = PropBuilder("Prop_StreetSign_Post", mats)
    # West Lafayette architectural fluted black street-name sign post (3.23 m tall + green blades)
    # Decorative cast stepped octagonal base plinth + 4 anchor bolts (Z = 0.00 to 0.24 m)
    base_prof = [
        (0.112, 0.000),
        (0.112, 0.030),
        (0.092, 0.046),
        (0.076, 0.155),
        (0.056, 0.215),
        (0.038, 0.240),
    ]
    pb.add_lathe(base_prof, "STEEL_BLACK", segs=16, smooth=True)
    for k in range(4):
        ang = k * math.pi * 0.5 + math.pi * 0.25
        pb.add_hex_bolt((0.094 * math.cos(ang), 0.094 * math.sin(ang), 0.030),
                        radius=0.010, height=0.012, mat_key="STAINLESS")
    # 12-flute decorative black aluminum pole shaft terminating cleanly at blade saddle (Z = 0.23 to 2.62 m)
    pb.add_lathe([(0.036, 0.23), (0.035, 1.45), (0.033, 2.62)],
                 "STEEL_BLACK", segs=24, flutes=12, flute_amp=0.0025, smooth=True, cap_bot=False, cap_top=True)
    # Cast saddle collar supporting Lower Blade (along X): "UNIVERSITY ST" at Z = 2.75 m (zero pole occlusion!)
    pb.add_cylinder((0.0, 0.0, 2.57), 0.046, 0.046, 0.070, "STEEL_BLACK", segs=14, smooth=True)
    pb.add_box((0.0, 0.0, 2.75), (0.94, 0.026, 0.22), "GALVANIZED", bevel=0.003, bevel_segs=2)
    for ez in (2.64, 2.86):
        pb.add_box((0.0, 0.0, ez), (0.945, 0.034, 0.016), "STEEL_BLACK")
    pb.add_uv_quad((0.0, -0.0145, 2.75), 0.92, 0.198, (0, -1, 0), (0, 0, 1), "SIGN_BLADE_UNIV")
    pb.add_uv_quad((0.0,  0.0145, 2.75), 0.92, 0.198, (0,  1, 0), (0, 0, 1), "SIGN_BLADE_UNIV")

    # Cross-clamp bracket spacer between lower and upper blades (Z = 2.86 to 2.91 m)
    pb.add_cylinder((0.0, 0.0, 2.86), 0.038, 0.038, 0.055, "STEEL_BLACK", segs=14, smooth=True)

    # Upper Blade (along Y, 90 deg perpendicular): "THIRD ST" at Z = 3.02 m (double-sided, clear lettering)
    pb.add_box((0.0, 0.0, 3.02), (0.026, 0.86, 0.22), "GALVANIZED", bevel=0.003, bevel_segs=2)
    for ez in (2.91, 3.13):
        pb.add_box((0.0, 0.0, ez), (0.034, 0.865, 0.016), "STEEL_BLACK")
    pb.add_uv_quad((-0.0145, 0.0, 3.02), 0.84, 0.198, (-1, 0, 0), (0, 0, 1), "SIGN_BLADE_THIRD")
    pb.add_uv_quad(( 0.0145, 0.0, 3.02), 0.84, 0.198, ( 1, 0, 0), (0, 0, 1), "SIGN_BLADE_THIRD")

    # Cast acorn/ball finial cap crowning top of upper blade (Z = 3.13 to 3.28 m)
    pb.add_lathe([
        (0.036, 3.13),
        (0.044, 3.15),
        (0.034, 3.178),
        (0.046, 3.210),
        (0.038, 3.242),
        (0.018, 3.266),
        (0.003, 3.280),
    ], "STEEL_BLACK", segs=16, smooth=True, cap_top=False)

    return pb.finalize(parent,
                       "3.24 m West Lafayette fluted black street-name sign post (UNIVERSITY ST / THIRD ST).",
                       ["Purdue", "Roadway", "Sign", "StreetSign"])


def build_stormgrate_curb(parent, mats):
    pb = PropBuilder("Prop_StormGrate_Curb", mats)
    # West Lafayette cast-iron curb-inlet catch basin & bicycle-safe slotted grate
    # Strict Z-stack alignment: Z = 0.000 m gutter bottom, +0.150 m 6-inch curb top (+hood to 0.178 m)
    # 1. Dark catch-basin recessed bottom pan at Z = 0.000..0.006 m (exact min_z = 0.000!)
    pb.add_box((0.0, -0.09, 0.003), (0.94, 0.50, 0.006), "DARK_PIT")

    # 2. Heavy Cast-Iron Gutter Frame (X: -0.50..+0.50, Y: -0.36..+0.18, Z: 0.000..0.028 m)
    pb.add_box((0.0, -0.33, 0.014), (1.00, 0.06, 0.028), "WEATH_IRON", bevel=0.005, bevel_segs=2)
    pb.add_box((0.0,  0.15, 0.014), (1.00, 0.06, 0.028), "WEATH_IRON", bevel=0.005, bevel_segs=2)
    pb.add_box((-0.47, -0.09, 0.014), (0.06, 0.54, 0.028), "WEATH_IRON", bevel=0.005, bevel_segs=2)
    pb.add_box(( 0.47, -0.09, 0.014), (0.06, 0.54, 0.028), "WEATH_IRON", bevel=0.005, bevel_segs=2)

    # 3. Real 3D Bicycle-Safe Beveled Cast-Iron Vane Grate Bars (11 bars + 2 transverse stiffeners)
    for i in range(11):
        gx = -0.40 + i * 0.080
        pb.add_box((gx, -0.09, 0.017), (0.024, 0.43, 0.020), "WEATH_IRON",
                   rot_euler=(0.0, math.radians(14.0), 0.0), bevel=0.002)
    for ty in (-0.22, 0.04):
        pb.add_box((0.0, ty, 0.015), (0.88, 0.026, 0.018), "WEATH_IRON", bevel=0.002)

    # 4. Concrete Curb Back & Side Cheek Walls framing the 6-inch Curb Intake Throat (Y = +0.18..+0.36)
    pb.add_box((0.0,  0.32, 0.075), (1.00, 0.08, 0.150), "CONCRETE", bevel=0.005)
    pb.add_box((-0.43, 0.25, 0.075), (0.14, 0.16, 0.150), "CONCRETE", bevel=0.005)
    pb.add_box(( 0.43, 0.25, 0.075), (0.14, 0.16, 0.150), "CONCRETE", bevel=0.005)
    pb.add_box((0.0, 0.26, 0.075), (0.72, 0.04, 0.135), "DARK_PIT")

    # 5. Heavy Cast-Iron Curb Hood Plate (flush at 6-inch curb height Z = 0.150..0.178 m) + bolts & medallion
    pb.add_box((0.0, 0.26, 0.164), (1.02, 0.22, 0.028), "WEATH_IRON", bevel=0.007, bevel_segs=2)
    pb.add_box((0.0, 0.26, 0.179), (0.64, 0.14, 0.008), "WEATH_IRON", bevel=0.002)
    pb.add_cylinder((0.0, 0.26, 0.180), 0.052, 0.052, 0.006, "DARK_BRONZE", segs=18, smooth=True)
    for bx in (-0.42, 0.42):
        pb.add_hex_bolt((bx, 0.26, 0.178), radius=0.011, height=0.010, mat_key="WEATH_IRON")
    pb.add_box((0.0, 0.19, 0.085), (0.026, 0.026, 0.135), "WEATH_IRON", bevel=0.003)

    return pb.finalize(parent,
                       "1.0 m West Lafayette cast-iron curb-inlet storm grate & 6-inch curb hood (flush Z=0 gutter).",
                       ["Purdue", "Roadway", "Utility", "StormGrate"])


def build_fire_hydrant_wl(parent, mats):
    pb = PropBuilder("Prop_FireHydrant_WL", mats)
    # West Lafayette Safety Yellow Mueller Super Centurion Fire Hydrant (~0.86 m tall)
    # 1. Ground Mounting Flange (Z = 0.000 to 0.036 m) + 8 hex anchor bolts
    pb.add_cylinder((0.0, 0.0, 0.000), 0.160, 0.156, 0.034, "HYDRANT_YELLOW", segs=18, smooth=True)
    for k in range(8):
        ang = k * (math.pi * 0.25)
        pb.add_hex_bolt((0.134 * math.cos(ang), 0.134 * math.sin(ang), 0.034),
                        radius=0.011, height=0.013, mat_key="STAINLESS")

    # 2. Lower Standpipe Barrel, Breakaway Traffic Flange & Upper Nozzle Body (Z = 0.034 to 0.680 m)
    barrel_prof = [
        (0.112, 0.034),
        (0.105, 0.155),
        (0.134, 0.165),  # breakaway traffic flange
        (0.134, 0.200),
        (0.106, 0.212),
        (0.104, 0.310),
        (0.118, 0.345),  # nozzle section shoulder
        (0.118, 0.615),
        (0.104, 0.640),
        (0.136, 0.652),  # bonnet flange
        (0.136, 0.685),
    ]
    pb.add_lathe(barrel_prof, "HYDRANT_YELLOW", segs=20, smooth=True)
    # 8 bolts on breakaway flange + 8 bolts on bonnet flange
    for fz in (0.200, 0.685):
        for k in range(8):
            ang = k * (math.pi * 0.25) + math.pi * 0.125
            pb.add_hex_bolt((0.120 * math.cos(ang), 0.120 * math.sin(ang), fz),
                            radius=0.009, height=0.011, mat_key="STAINLESS")

    # 3. Large Front 4.5-inch Steamer Pumper Nozzle (facing -Y at Z = 0.48 m)
    pb.add_cylinder((0.0, -0.09, 0.48), 0.072, 0.068, 0.105, "HYDRANT_YELLOW",
                    segs=16, rot_euler=(math.pi * 0.5, 0.0, 0.0), smooth=True)
    # Steamer threaded cap + pentagon lug nut
    pb.add_cylinder((0.0, -0.185, 0.48), 0.078, 0.074, 0.036, "STAINLESS",
                    segs=16, rot_euler=(math.pi * 0.5, 0.0, 0.0), smooth=True)
    pb.add_cylinder((0.0, -0.215, 0.48), 0.028, 0.026, 0.028, "PURDUE_GOLD",
                    segs=5, rot_euler=(math.pi * 0.5, 0.0, 0.0), smooth=False)

    # 4. Twin Side 2.5-inch Hose Nozzles (facing -X and +X at Z = 0.50 m)
    for side in (-1.0, 1.0):
        pb.add_cylinder((side * 0.09, 0.0, 0.50), 0.050, 0.048, 0.095, "HYDRANT_YELLOW",
                        segs=14, rot_euler=(0.0, side * math.pi * 0.5, 0.0), smooth=True)
        pb.add_cylinder((side * 0.175, 0.0, 0.50), 0.056, 0.052, 0.032, "STAINLESS",
                        segs=14, rot_euler=(0.0, side * math.pi * 0.5, 0.0), smooth=True)
        pb.add_cylinder((side * 0.200, 0.0, 0.50), 0.022, 0.020, 0.024, "PURDUE_GOLD",
                        segs=5, rot_euler=(0.0, side * math.pi * 0.5, 0.0), smooth=False)
        # Hanging smooth catenary steel cap retention chain loop
        ch_pts = [
            (side * 0.188, 0.00, 0.452),
            (side * 0.184, -0.018, 0.405),
            (side * 0.172, -0.032, 0.365),
            (side * 0.152, -0.040, 0.348),
            (side * 0.132, -0.038, 0.362),
            (side * 0.118, -0.028, 0.398),
            (side * 0.112, -0.016, 0.435),
        ]
        pb.add_sweep_tube(ch_pts, 0.0052, "GALVANIZED", segs=6, smooth=True)

    # Front steamer retention chain (smooth catenary drape)
    pb.add_sweep_tube([
        (0.032, -0.192, 0.415),
        (0.048, -0.180, 0.368),
        (0.068, -0.158, 0.336),
        (0.088, -0.130, 0.328),
        (0.100, -0.104, 0.348),
        (0.104, -0.084, 0.388),
        (0.102, -0.072, 0.428),
    ], 0.0055, "GALVANIZED", segs=6, smooth=True)

    # 5. Ribbed Brushed-Silver Domed Bonnet (Z = 0.685 to 0.815 m) + Brass Pentagon Operating Nut
    bonnet_prof = [
        (0.118, 0.685),
        (0.112, 0.720),
        (0.096, 0.758),
        (0.068, 0.790),
        (0.040, 0.808),
        (0.032, 0.818),
    ]
    pb.add_lathe(bonnet_prof, "STAINLESS", segs=20, flutes=8, flute_amp=0.004, smooth=True)
    # Weather shield collar & bronze pentagon operating nut (Z = 0.818 to 0.868 m)
    pb.add_cylinder((0.0, 0.0, 0.816), 0.038, 0.032, 0.014, "STEEL_BLACK", segs=12, smooth=True)
    pb.add_cylinder((0.0, 0.0, 0.828), 0.025, 0.023, 0.042, "PURDUE_GOLD", segs=5, smooth=False)

    return pb.finalize(parent,
                       "0.87 m West Lafayette Safety Yellow municipal fire hydrant with silver bonnet, nozzles & chains.",
                       ["Purdue", "Utility", "FireHydrant", "WestLafayette"])


# =============================================================================
# 5. LIBRARY ASSEMBLY, SHOWCASE GRID & STUDIO AUDIT RENDERING
# =============================================================================

PROP_BUILDERS = [
    # Group 1: Lighting
    ("Lighting", build_lamp_purdue_acorn_single),
    ("Lighting", build_lamp_purdue_acorn_double),
    ("Lighting", build_lamp_street_led_single),
    ("Lighting", build_lamp_street_led_double),
    ("Lighting", build_lamp_pedestrian_bollard),
    # Group 2: Seating & Edge Architecture
    ("Seating_Edge", build_bench_purdue_steelslat),
    ("Seating_Edge", build_bench_purdue_teak_limestone),
    ("Seating_Edge", build_seatwall_limestone_2m),
    ("Seating_Edge", build_seatwall_limestone_corner),
    ("Seating_Edge", build_bollard_granite),
    ("Seating_Edge", build_bollard_blacksteel),
    # Group 3: Campus Amenities & Transit
    ("Amenities_Transit", build_bluelight_emergency_phone),
    ("Amenities_Transit", build_trash_recycling_station),
    ("Amenities_Transit", build_bikerack_ushape),
    ("Amenities_Transit", build_bikerack_wave5),
    ("Amenities_Transit", build_citybus_shelter),
    ("Amenities_Transit", build_wayfinding_monolith),
    # Group 4: Roadway & Utility Infrastructure
    ("Roadway_Utility", build_traffic_signal_mast_arm),
    ("Roadway_Utility", build_pedestrian_crossing_beacon),
    ("Roadway_Utility", build_stopsign_post),
    ("Roadway_Utility", build_streetsign_post),
    ("Roadway_Utility", build_stormgrate_curb),
    ("Roadway_Utility", build_fire_hydrant_wl),
]


def _setup_cycles_gpu(scene, samples=64, res_x=1920, res_y=1080):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6

    prefs = bpy.context.preferences.addons["cycles"].preferences
    gpu_ok = False
    for dt in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = dt
            prefs.get_devices()
            found = False
            for d in prefs.devices:
                if d.type == dt:
                    d.use = True
                    found = True
                else:
                    d.use = False
            if found:
                scene.cycles.device = "GPU"
                gpu_ok = True
                break
        except Exception:
            pass
    if not gpu_ok:
        scene.cycles.device = "CPU"

    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0


def _create_studio_environment(scene, studio_col):
    """Build clean neutral warm-gray architectural studio floor & 3-point lighting."""
    # World soft sky dome
    world = bpy.data.worlds.new("Purdue_Props_Studio_World")
    scene.world = world
    if world.node_tree is None:
        world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.34, 0.37, 0.42, 1.0)
    bg.inputs["Strength"].default_value = 0.65
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Matte light concrete studio floor at Z = 0.000 m (strictly below 0 by 0.0005 to avoid Z-fighting)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=60.0)
    for v in bm.verts:
        v.co.z = -0.0005
    mesh = bpy.data.meshes.new("Studio_Floor_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    mat = _make_mat("Mat_Studio_Concrete_Floor")
    _add_noise_pbr(mat.node_tree, mat.node_tree.nodes["Principled BSDF"],
                   (0.46, 0.45, 0.43), (0.54, 0.53, 0.51),
                   metallic=0.0, rough_min=0.78, rough_max=0.88,
                   noise_scale=6.0, detail=6.0, bump_strength=0.04, bump_dist=0.003)
    mesh.materials.append(mat)
    floor_obj = bpy.data.objects.new("Studio_Floor", mesh)
    studio_col.objects.link(floor_obj)

    # Warm sunlight key + cool sky fill + crisp architectural rim
    def add_sun(name, rot_deg, energy, color, angle_deg=1.5):
        ld = bpy.data.lights.new(name, type="SUN")
        ld.energy = energy
        ld.color = color
        ld.angle = math.radians(angle_deg)
        lo = bpy.data.objects.new(name, ld)
        lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        studio_col.objects.link(lo)
        return lo

    add_sun("Studio_Key_Sun", (50.0, 0.0, -34.0), 3.6, (1.0, 0.96, 0.90), angle_deg=1.8)
    add_sun("Studio_Fill_Sun", (62.0, 0.0, 128.0), 1.1, (0.78, 0.87, 1.0), angle_deg=12.0)
    add_sun("Studio_Rim_Sun", (38.0, 0.0, 175.0), 0.9, (1.0, 0.94, 0.86), angle_deg=6.0)


def _place_instance(col, inst_name, target_parent, loc=(0, 0, 0), rot_z_deg=0.0):
    emp = bpy.data.objects.new(inst_name, None)
    emp.instance_type = "COLLECTION"
    emp.instance_collection = col
    emp.empty_display_type = "PLAIN_AXES"
    emp.empty_display_size = 0.25
    emp.location = loc
    emp.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    target_parent.objects.link(emp)
    return emp


def _point_camera(cam_obj, loc, target, lens=50.0):
    cam_obj.location = Vector(loc)
    direction = Vector(target) - Vector(loc)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 500.0


def build_library():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    textures = build_all_packed_textures()
    mats = build_all_materials(textures)

    # Parent container for the 23 local-origin Asset Browser source collections
    sources_col = bpy.data.collections.new("Props_Asset_Sources")
    scene.collection.children.link(sources_col)

    records = []
    col_by_name = {}
    for group_name, builder_fn in PROP_BUILDERS:
        info = builder_fn(sources_col, mats)
        info["group"] = group_name
        records.append(info)
        col_by_name[info["name"]] = info["collection"]

    # Exclude Props_Asset_Sources in the default showcase ViewLayer so opening the .blend shows
    # the neat studio showcase grid of live collection instances (does NOT affect library linking!).
    for lc in bpy.context.view_layer.layer_collection.children:
        if lc.collection == sources_col:
            lc.exclude = True

    # Build clean Showcase Grid using live Collection Instances of all 23 props
    showcase_col = bpy.data.collections.new("Assets_Showcase_Grid")
    scene.collection.children.link(showcase_col)
    studio_col = bpy.data.collections.new("Showcase_Studio")
    scene.collection.children.link(studio_col)
    _create_studio_environment(scene, studio_col)

    # 4 organized showcase rows (Y = +6, +1.5, -3.5, -9.5)
    grid_layout = [
        # Row 1 (Y = +6.0): Lighting (5 props)
        ("Prop_Lamp_PurdueAcorn_Single",  (-7.5,  6.0, 0.0), 0.0),
        ("Prop_Lamp_PurdueAcorn_Double",  (-4.2,  6.0, 0.0), 0.0),
        ("Prop_Lamp_Pedestrian_Bollard",  (-1.4,  6.0, 0.0), 0.0),
        ("Prop_Lamp_StreetLED_Single",    ( 1.2,  6.0, 0.0), 0.0),
        ("Prop_Lamp_StreetLED_Double",    ( 7.2,  6.0, 0.0), 0.0),
        # Row 2 (Y = +0.5): Seating & Edge Architecture (6 props)
        ("Prop_Bench_Purdue_SteelSlat",     (-6.6,  0.5, 0.0), 0.0),
        ("Prop_Bench_Purdue_TeakLimestone", (-3.6,  0.5, 0.0), 0.0),
        ("Prop_Seatwall_Limestone_2m",      (-0.5,  0.5, 0.0), 0.0),
        ("Prop_Seatwall_Limestone_Corner",  ( 2.2,  0.5, 0.0), 0.0),
        ("Prop_Bollard_Granite",            ( 4.6,  0.5, 0.0), 0.0),
        ("Prop_Bollard_BlackSteel",         ( 6.0,  0.5, 0.0), 0.0),
        # Row 3 (Y = -4.5): Campus Amenities & Transit (6 props)
        ("Prop_BlueLight_EmergencyPhone", (-7.0, -4.5, 0.0), 0.0),
        ("Prop_TrashRecycling_Station",   (-4.8, -4.5, 0.0), 0.0),
        ("Prop_BikeRack_UShape",          (-2.8, -4.5, 0.0), 0.0),
        ("Prop_BikeRack_Wave5",           (-0.6, -4.5, 0.0), 0.0),
        ("Prop_Wayfinding_Monolith",      ( 2.0, -4.5, 0.0), 0.0),
        ("Prop_CityBus_Shelter",          ( 5.6, -4.5, 0.0), 0.0),
        # Row 4 (Y = -10.5): Roadway & Utility Infrastructure (6 props)
        ("Prop_FireHydrant_WL",              (-7.2, -10.5, 0.0), 0.0),
        ("Prop_StormGrate_Curb",             (-5.2, -10.5, 0.0), 0.0),
        ("Prop_StopSign_Post",               (-3.0, -10.5, 0.0), 0.0),
        ("Prop_StreetSign_Post",             (-1.2, -10.5, 0.0), 0.0),
        ("Prop_Pedestrian_CrossingBeacon",   ( 0.8, -10.5, 0.0), 0.0),
        ("Prop_TrafficSignal_MastArm",       ( 3.2, -10.5, 0.0), 0.0),
    ]
    for pname, loc, rz in grid_layout:
        _place_instance(col_by_name[pname], f"Showcase_{pname}", showcase_col, loc=loc, rot_z_deg=rz)

    # Default showcase camera
    cam_data = bpy.data.cameras.new("Showcase_Camera")
    cam_obj = bpy.data.objects.new("Showcase_Camera", cam_data)
    studio_col.objects.link(cam_obj)
    scene.camera = cam_obj
    _point_camera(cam_obj, (-13.5, -24.5, 11.5), (0.8, -2.5, 2.2), lens=36.0)

    # Pack all images & verify zero external missing files
    bpy.ops.file.pack_all()

    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)

    # Save manifest JSON for QA & reviewer verification
    manifest = {
        "blend_path": str(OUT_BLEND.relative_to(ROOT)).replace("\\", "/"),
        "blender_version": bpy.app.version_string,
        "prop_count": len(records),
        "packed_images": [img.name for img in bpy.data.images if img.packed_file is not None],
        "unpacked_images": [img.name for img in bpy.data.images if img.packed_file is None and img.source == "FILE"],
        "props": [
            {
                "name": r["name"],
                "group": r["group"],
                "faces": r["faces"],
                "verts": r["verts"],
                "min_xyz": r["min_xyz"],
                "max_xyz": r["max_xyz"],
                "dims_m": r["dims_m"],
                "materials": r["materials"],
                "asset_marked": r["collection"].asset_data is not None,
                "instance_offset": [round(c, 4) for c in r["collection"].instance_offset],
            }
            for r in records
        ],
    }
    (AUDIT_DIR / "props_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    print("\n=== PURDUE CAMPUS PROPS LIBRARY BUILD SUMMARY ===")
    print(f"Saved: {OUT_BLEND} | Props: {len(records)} | Packed images: {len(manifest['packed_images'])}")
    print(f"{'Prop Collection':<36} {'Group':<18} {'Faces':>6} {'MinZ':>7} {'Dims (W x D x H m)':>22}")
    print("-" * 96)
    for p in manifest["props"]:
        d = p["dims_m"]
        flag = ""
        if p["faces"] < 400 or p["faces"] > 4000:
            flag = " [BUDGET!]"
        if abs(p["min_xyz"][2]) > 0.001:
            flag += " [MINZ!]"
        print(f"{p['name']:<36} {p['group']:<18} {p['faces']:>6} {p['min_xyz'][2]:>7.4f} {d[0]:>5.2f} x {d[1]:>5.2f} x {d[2]:>5.2f}{flag}")


def render_studio_audit():
    """Reopen the EXACT saved campus_props_library.blend and render studio catalog sheets + close-ups."""
    bpy.ops.wm.open_mainfile(filepath=str(OUT_BLEND))
    scene = bpy.context.scene
    _setup_cycles_gpu(scene, samples=64, res_x=1920, res_y=1080)

    # Create a dedicated temporary render-staging collection (never saved back into .blend!)
    stage_col = bpy.data.collections.new("_Render_Stage")
    scene.collection.children.link(stage_col)

    # Hide default showcase grid during isolated group studio lineups
    showcase_col = bpy.data.collections.get("Assets_Showcase_Grid")
    cam_obj = scene.camera

    def clear_stage():
        for o in list(stage_col.objects):
            bpy.data.objects.remove(o, do_unlink=True)

    def render_shot(filename, cam_loc, cam_target, lens=50.0, res=(1920, 1080), samples=64):
        scene.render.resolution_x, scene.render.resolution_y = res
        scene.cycles.samples = samples
        _point_camera(cam_obj, cam_loc, cam_target, lens=lens)
        out_path = AUDIT_DIR / filename
        scene.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True)
        print(f"Rendered: {out_path}")

    # 1. Full 23-prop Showcase Overview (directly using Assets_Showcase_Grid!)
    render_shot("overview_full_kit_23.png",
                cam_loc=(-13.5, -28.0, 12.2),
                cam_target=(0.6, -2.8, 2.0),
                lens=32.0, res=(2048, 1152), samples=64)

    # Hide showcase grid for isolated crisp studio catalog sheets
    if showcase_col:
        for lc in bpy.context.view_layer.layer_collection.children:
            if lc.collection == showcase_col:
                lc.exclude = True

    def place(name, loc, rot_z=0.0):
        col = bpy.data.collections[name]
        return _place_instance(col, f"Stage_{name}", stage_col, loc=loc, rot_z_deg=rot_z)

    # 2. Catalog 01: Lighting (5 props - generous spacing between LED luminaires & full 9.1 m height)
    clear_stage()
    place("Prop_Lamp_Pedestrian_Bollard", (-5.4, 0.0, 0.0), 18.0)
    place("Prop_Lamp_PurdueAcorn_Single", (-3.5, 0.0, 0.0), 15.0)
    place("Prop_Lamp_PurdueAcorn_Double", (-1.1, 0.0, 0.0), 12.0)
    place("Prop_Lamp_StreetLED_Single",   ( 1.6, 0.0, 0.0), 0.0)
    place("Prop_Lamp_StreetLED_Double",   ( 8.2, 0.0, 0.0), 0.0)
    render_shot("catalog_01_lighting.png",
                cam_loc=(2.2, -24.5, 4.9),
                cam_target=(2.2, 0.0, 4.55),
                lens=34.0, samples=64)

    # 3. Catalog 02: Seating & Edge Architecture (all 6 props cleanly framed + seamless Seatwall tiling)
    clear_stage()
    place("Prop_Bench_Purdue_SteelSlat",     (-4.2, 0.0, 0.0), 14.0)
    place("Prop_Bench_Purdue_TeakLimestone", (-1.4, 0.0, 0.0), 10.0)
    place("Prop_Seatwall_Limestone_2m",      ( 1.4, 0.2, 0.0), 0.0)
    place("Prop_Seatwall_Limestone_Corner",  ( 2.64, 0.2, 0.0), 0.0)  # tiled seamlessly against 2m straight!
    place("Prop_Bollard_Granite",            ( 4.35, -0.2, 0.0), 0.0)
    place("Prop_Bollard_BlackSteel",         ( 5.05, -0.2, 0.0), 0.0)
    render_shot("catalog_02_seating_edge.png",
                cam_loc=(0.45, -12.6, 2.75),
                cam_target=(0.45, 0.2, 0.45),
                lens=38.0, samples=64)

    # 4. Catalog 03: Campus Amenities & Transit (all 6 props cleanly framed)
    clear_stage()
    place("Prop_BlueLight_EmergencyPhone", (-5.5, 0.0, 0.0), 16.0)
    place("Prop_TrashRecycling_Station",   (-3.6, 0.0, 0.0), 10.0)
    place("Prop_BikeRack_UShape",          (-2.0, -0.3, 0.0), 22.0)
    place("Prop_BikeRack_Wave5",           (-0.2, -0.2, 0.0), 10.0)
    place("Prop_Wayfinding_Monolith",      ( 1.9, 0.0, 0.0), -12.0)
    place("Prop_CityBus_Shelter",          ( 4.9, 0.2, 0.0), -14.0)
    render_shot("catalog_03_amenities_transit.png",
                cam_loc=(0.25, -16.8, 2.75),
                cam_target=(0.25, 0.0, 1.35),
                lens=35.0, samples=64)

    # 5. Catalog 04: Roadway & Utility Infrastructure (all 6 props cleanly framed)
    clear_stage()
    place("Prop_FireHydrant_WL",            (-5.0, -0.6, 0.0), 22.0)
    place("Prop_StormGrate_Curb",           (-3.7, -0.5, 0.0), 16.0)
    place("Prop_StopSign_Post",             (-2.2, -0.2, 0.0), 12.0)
    place("Prop_StreetSign_Post",           (-0.7, -0.2, 0.0), 24.0)
    place("Prop_Pedestrian_CrossingBeacon", ( 0.9, -0.2, 0.0), 8.0)
    place("Prop_TrafficSignal_MastArm",     ( 2.6,  0.4, 0.0), 0.0)
    render_shot("catalog_04_roadway_utility.png",
                cam_loc=(2.3, -18.8, 3.6),
                cam_target=(2.3, 0.0, 3.15),
                lens=34.0, samples=64)

    # 6. Hero Close-up 01: Purdue Signature Campus Furniture (Acorn Lamp, Bollard, BlueLight, Wayfinding, Benches)
    clear_stage()
    place("Prop_Lamp_PurdueAcorn_Single",    (-2.15,  0.4, 0.0), 18.0)
    place("Prop_Lamp_Pedestrian_Bollard",    (-1.35, -0.5, 0.0), 15.0)
    place("Prop_BlueLight_EmergencyPhone",   (-0.45,  0.2, 0.0), 14.0)
    place("Prop_Wayfinding_Monolith",        ( 0.80,  0.2, 0.0), -10.0)
    place("Prop_Bench_Purdue_SteelSlat",     ( 2.45,  0.3, 0.0), -18.0)
    place("Prop_Bench_Purdue_TeakLimestone", (-0.65, -1.45, 0.0), 6.0)
    render_shot("closeup_01_hero_campus_furniture.png",
                cam_loc=(0.25, -9.2, 2.05),
                cam_target=(0.20, 0.0, 1.65),
                lens=36.0, samples=72)

    # 7. Hero Close-up 02: Transit, Amenities, Signage & Utilities (CityBus Shelter + Route Map, Trash/Recycle, Signs, Hydrant, Grate)
    clear_stage()
    place("Prop_FireHydrant_WL",            (-2.65, -1.1, 0.0), 25.0)
    place("Prop_StormGrate_Curb",           (-1.60, -1.2, 0.0), 14.0)
    place("Prop_TrashRecycling_Station",    (-2.35,  0.2, 0.0), 16.0)
    place("Prop_StopSign_Post",             (-1.05,  0.3, 0.0), 10.0)
    place("Prop_Pedestrian_CrossingBeacon", ( 0.05,  0.3, 0.0), 8.0)
    place("Prop_CityBus_Shelter",           ( 2.85,  0.5, 0.0), -34.0)
    render_shot("closeup_02_transit_roadway_utility.png",
                cam_loc=(0.55, -9.6, 1.95),
                cam_target=(0.55, 0.2, 1.32),
                lens=38.0, samples=72)

    # 8. Macro Close-up 03: Fire Hydrant, Seatwall Limestone+Brick, Storm Grate & Bollards Craftsmanship
    clear_stage()
    place("Prop_Seatwall_Limestone_2m",     ( 0.10, 0.35, 0.0), 0.0)
    place("Prop_FireHydrant_WL",            (-0.80, -0.45, 0.0), 24.0)
    place("Prop_StormGrate_Curb",           ( 0.28, -0.55, 0.0), 10.0)
    place("Prop_Bollard_BlackSteel",        ( 1.22, -0.30, 0.0), 0.0)
    place("Prop_Bollard_Granite",           ( 1.66, -0.30, 0.0), 0.0)
    render_shot("closeup_03_materials_craftsmanship.png",
                cam_loc=(0.38, -4.65, 1.22),
                cam_target=(0.38, 0.0, 0.48),
                lens=46.0, samples=72)


if __name__ == "__main__":
    argv = sys.argv
    extra = argv[argv.index("--") + 1:] if "--" in argv else []
    build_library()
    if "--render-audit" in extra:
        render_studio_audit()
