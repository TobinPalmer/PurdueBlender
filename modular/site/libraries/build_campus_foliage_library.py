"""Build the packed, multi-species, 3-tier LOD Purdue Campus Foliage Library.

Outputs:
  - modular/site/libraries/campus_foliage_library.blend
  - modular/site/libraries/blender_assets.cats.txt
  - audit/site/lib_foliage/library_manifest.json

Solves the 148,509-face bottleneck and single-species limitation of
engineering_foliage_library.blend with 59 Asset Browser collections:
  - 15 distinct Purdue tree species/variants x 3 strict LODs (45 collections):
      * LOD0 (25k-45k faces): Hero specimen trees for Tier 1 plazas
      * LOD1 (6k-15k faces): Default active campus core canopy
      * LOD2 (1k-3k faces): Perimeter streets, neighborhoods & Wabash woods
  - 6 shrubs & hedges (Boxwood hedge + 3 deciduous + 2 evergreen)
  - 6 rain-garden / bioswale plantings (3 ornamental grasses + 2 native perennials + Fern cluster)
  - 2 urban tree base details (1.8m hardwood mulch ring + 1.5m x 1.5m cast-iron plaza grate)

All CC0 Poly Haven textures and synthesized high-resolution botanical sprig maps
are packed directly inside campus_foliage_library.blend (zero external links).
"""

import json
import math
import random
import tempfile
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCES = ROOT / "modular" / "site" / "foliage_library" / "source"
OUT_BLEND = HERE / "campus_foliage_library.blend"
OUT_CATS = HERE / "blender_assets.cats.txt"
AUDIT_DIR = ROOT / "audit" / "site" / "lib_foliage"

# Deterministic Asset Browser catalog UUIDs
CATALOGS = {
    "Foliage/Trees/Broadleaf":    "6a4b1f20-8e31-4c9a-91d2-100000000001",
    "Foliage/Trees/Mall_Street":  "6a4b1f20-8e31-4c9a-91d2-100000000002",
    "Foliage/Trees/Ornamental":   "6a4b1f20-8e31-4c9a-91d2-100000000003",
    "Foliage/Trees/Conifer":      "6a4b1f20-8e31-4c9a-91d2-100000000004",
    "Foliage/Shrubs":             "6a4b1f20-8e31-4c9a-91d2-100000000005",
    "Foliage/Bioswale":           "6a4b1f20-8e31-4c9a-91d2-100000000006",
    "Foliage/Urban_Details":      "6a4b1f20-8e31-4c9a-91d2-100000000007",
}


# =============================================================================
# 1. HIGH-RESOLUTION BOTANICAL SPRIG TEXTURE SYNTHESIZER (VECTORIZED NUMPY)
# =============================================================================

def _dilate_rgb(rgb: np.ndarray, alpha: np.ndarray, iterations: int = 12) -> np.ndarray:
    """Bleed foreground RGB outward into alpha==0 pixels to prevent dark mipmap fringes."""
    out = rgb.copy()
    mask = alpha > 0.05
    if not np.any(mask):
        return out
    mean_col = out[mask].mean(axis=0)
    bg_fill = np.broadcast_to(mean_col, out.shape).copy()
    valid = mask.copy()
    for _ in range(iterations):
        acc = np.zeros_like(out)
        cnt = np.zeros(alpha.shape, dtype=np.float32)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            sv = np.roll(valid, shift=(dy, dx), axis=(0, 1))
            sc = np.roll(out, shift=(dy, dx), axis=(0, 1))
            acc += sc * sv[..., None]
            cnt += sv.astype(np.float32)
        newly = (~valid) & (cnt > 0)
        if not np.any(newly):
            break
        out[newly] = acc[newly] / cnt[newly, None]
        valid[newly] = True
    out[~valid] = bg_fill[~valid]
    return out


def _height_to_normal(height: np.ndarray, strength: float = 3.5) -> np.ndarray:
    """Convert scalar heightfield [0..1] to OpenGL tangent-space RGB normal map [0..1]."""
    gx = np.gradient(height, axis=1) * strength
    gy = -np.gradient(height, axis=0) * strength
    nx, ny, nz = -gx, -gy, np.ones_like(height)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-8
    out = np.stack([(nx / norm) * 0.5 + 0.5,
                    (ny / norm) * 0.5 + 0.5,
                    (nz / norm) * 0.5 + 0.5], axis=-1)
    return np.clip(out, 0.0, 1.0).astype(np.float32)


def _hash_noise(yy: np.ndarray, xx: np.ndarray, freq: float, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    g = max(4, int(freq))
    grid = rng.uniform(0.0, 1.0, (g + 2, g + 2)).astype(np.float32)
    u = np.clip(xx * g, 0, g - 1e-4)
    v = np.clip(yy * g, 0, g - 1e-4)
    iu, iv = u.astype(np.int32), v.astype(np.int32)
    fu, fv = u - iu, v - iv
    fu = fu * fu * (3.0 - 2.0 * fu)
    fv = fv * fv * (3.0 - 2.0 * fv)
    a = grid[iv, iu] * (1.0 - fu) + grid[iv, iu + 1] * fu
    b = grid[iv + 1, iu] * (1.0 - fu) + grid[iv + 1, iu + 1] * fu
    return a * (1.0 - fv) + b * fv


def _vary(col, rng, dv=0.10):
    s = 1.0 + rng.uniform(-dv, dv)
    sh = rng.uniform(-0.02, 0.02, 3)
    return tuple(float(np.clip(c * s + sh[i], 0.02, 0.98)) for i, c in enumerate(col))


class BotanicalCanvas:
    """Anti-aliased botanical sprite painter in [0..1]x[0..1] (y=0 twig base, y=1 tip)."""

    def __init__(self, size: int = 768, seed: int = 42):
        self.size = size
        self.rng = np.random.default_rng(seed)
        self.rgb = np.zeros((size, size, 3), dtype=np.float32)
        self.alpha = np.zeros((size, size), dtype=np.float32)
        self.height = np.zeros((size, size), dtype=np.float32)
        self.rough = np.full((size, size), 0.46, dtype=np.float32)
        lin = (np.arange(size, dtype=np.float32) + 0.5) / size
        # Bottom-to-top Y (matches Blender UV directly: row 0 -> V=0, row size-1 -> V=1!)
        self.X, self.Y = np.meshgrid(lin, lin)
        self.grain = (
            0.55 * _hash_noise(self.Y, self.X, 44, seed + 101)
            + 0.30 * _hash_noise(self.Y, self.X, 112, seed + 202)
            + 0.15 * _hash_noise(self.Y, self.X, 240, seed + 303)
        )

    def _bbox_slice(self, cx: float, cy: float, rx: float, ry: float):
        s = self.size
        x0 = max(0, int((cx - rx) * s) - 2)
        x1 = min(s, int((cx + rx) * s) + 3)
        y0 = max(0, int((cy - ry) * s) - 2)
        y1 = min(s, int((cy + ry) * s) + 3)
        if x1 <= x0 or y1 <= y0:
            return None
        return slice(y0, y1), slice(x0, x1)

    def _composite(self, sl, mask, col, h, rough_val):
        m = np.clip(mask, 0.0, 1.0).astype(np.float32)
        a_old = self.alpha[sl]
        a_new = m + a_old * (1.0 - m)
        safe = np.maximum(a_new, 1e-6)
        self.rgb[sl] = (col * m[..., None] + self.rgb[sl] * (a_old * (1.0 - m))[..., None]) / safe[..., None]
        self.height[sl] = h * m + self.height[sl] * (1.0 - m)
        self.rough[sl] = rough_val * m + self.rough[sl] * (1.0 - m)
        self.alpha[sl] = a_new

    def draw_twig(self, pts, r0=0.010, r1=0.003, color=(0.22, 0.16, 0.11), rough=0.82):
        pts = np.asarray(pts, dtype=np.float32)
        n_seg = len(pts) - 1
        for i in range(n_seg):
            p0, p1 = pts[i], pts[i + 1]
            t0, t1 = i / n_seg, (i + 1) / n_seg
            ra = r0 * (1 - t0) + r1 * t0
            rb = r0 * (1 - t1) + r1 * t1
            rmax = max(ra, rb) + 0.006
            minx, maxx = min(p0[0], p1[0]) - rmax, max(p0[0], p1[0]) + rmax
            miny, maxy = min(p0[1], p1[1]) - rmax, max(p0[1], p1[1]) + rmax
            sl = self._bbox_slice((minx + maxx) * 0.5, (miny + maxy) * 0.5,
                                  (maxx - minx) * 0.5, (maxy - miny) * 0.5)
            if sl is None:
                continue
            X, Y = self.X[sl], self.Y[sl]
            vx, vy = p1[0] - p0[0], p1[1] - p0[1]
            l2 = vx * vx + vy * vy + 1e-10
            t = np.clip(((X - p0[0]) * vx + (Y - p0[1]) * vy) / l2, 0.0, 1.0)
            dist = np.sqrt((X - (p0[0] + t * vx)) ** 2 + (Y - (p0[1] + t * vy)) ** 2)
            rad = ra * (1.0 - t) + rb * t
            aa = 1.6 / self.size
            mask = np.clip((rad - dist) / aa + 0.5, 0.0, 1.0)
            if not np.any(mask > 0.01):
                continue
            cyl = np.sqrt(np.clip(1.0 - (dist / np.maximum(rad, 1e-5)) ** 2, 0.0, 1.0))
            gr = self.grain[sl]
            c = np.array(color, dtype=np.float32)[None, None, :] * (
                0.72 + 0.35 * cyl[..., None] + 0.16 * (gr[..., None] - 0.5)
            )
            self._composite(sl, mask, np.clip(c, 0, 1), 0.35 + 0.45 * cyl, np.full_like(mask, rough))

    def draw_leaf(self, cx, cy, length, width, angle_rad, shape="ovate",
                  base_col=(0.16, 0.38, 0.10), tip_col=(0.28, 0.54, 0.15),
                  vein_col=(0.35, 0.58, 0.20), rough=0.44, z_bias=0.0):
        rad = max(length, width) * 1.25
        sl = self._bbox_slice(cx + math.cos(angle_rad) * length * 0.48,
                              cy + math.sin(angle_rad) * length * 0.48, rad, rad)
        if sl is None:
            return
        dx = self.X[sl] - cx
        dy = self.Y[sl] - cy
        ca, sa = math.cos(-angle_rad), math.sin(-angle_rad)
        u = (dx * ca - dy * sa) / max(length, 1e-5)
        v = (dx * sa + dy * ca) / max(width * 0.5, 1e-5)
        av = np.abs(v)
        pet_mask = ((u >= -0.14) & (u <= 0.05) & (av <= 0.075)).astype(np.float32)

        u_c = np.clip(u, 0.0, 1.0)
        sin_u = np.maximum(0.0, np.sin(u_c * math.pi))

        if shape == "oak_red":
            env = (sin_u ** 0.72) * (0.72 + 0.48 * np.maximum(0.0, np.sin(u_c * math.pi * 0.85)))
            lobe_phase = (u - 0.10) * 4.2 * math.pi
            lobe = 0.56 + 0.48 * (np.maximum(0.0, np.sin(lobe_phase)) ** 0.75)
            half_w = np.where((u > 0.0) & (u < 1.0), env * lobe * (1.0 + 0.14 * np.cos((u - 0.55) * 4.0)), -0.2)
            sdf = half_w - av
            vein_freq, vein_angle = 9.0, 0.55
        elif shape == "maple_sugar":
            px = (u - 0.30) * 1.15
            py = v * 0.62
            r = np.sqrt(px * px + py * py) + 1e-6
            th = np.arctan2(py, px)
            l0 = np.exp(-((th) / 0.32) ** 2) * 0.76
            l1 = np.exp(-((np.abs(th) - 0.92) / 0.30) ** 2) * 0.68
            l2 = np.exp(-((np.abs(th) - 1.85) / 0.28) ** 2) * 0.44
            teeth = 0.055 * np.sin(th * 19.0) * (np.abs(th) < 2.15)
            rmax = np.where(np.abs(th) > 2.45, 0.08, 0.24 + l0 + l1 + l2 + teeth)
            sdf = (rmax - r) * 1.4
            vein_freq, vein_angle = 7.0, 0.75
        elif shape == "sycamore":
            px = (u - 0.32) * 1.05
            py = v * 0.58
            r = np.sqrt(px * px + py * py) + 1e-6
            th = np.arctan2(py, px)
            l0 = np.exp(-((th) / 0.42) ** 2) * 0.68
            l1 = np.exp(-((np.abs(th) - 0.98) / 0.38) ** 2) * 0.64
            l2 = np.exp(-((np.abs(th) - 1.92) / 0.35) ** 2) * 0.38
            teeth = 0.05 * np.sin(th * 16.0) * (np.abs(th) < 2.25)
            rmax = np.where(np.abs(th) > 2.52, 0.12, 0.30 + l0 + l1 + l2 + teeth)
            sdf = (rmax - r) * 1.35
            vein_freq, vein_angle = 6.5, 0.80
        elif shape == "elm":
            asym = np.where(v >= 0, 1.04, 0.92)
            base_w = (sin_u ** 0.78) * (1.0 - 0.22 * u_c) * asym
            serr = 0.065 * np.sin(u_c * 34.0) * sin_u
            half_w = np.where((u > 0.0) & (u < 1.0), base_w + serr, -0.2)
            sdf = half_w - av
            vein_freq, vein_angle = 16.0, 0.52
        elif shape == "ginkgo":
            fan_w = np.where((u > 0.0) & (u < 1.02), (u_c ** 0.85) * 1.15, -0.2)
            notch = 0.18 * np.exp(-((v / 0.18) ** 2))
            wave = 0.03 * np.sin(v * 14.0)
            top_cap = (0.96 - 0.12 * (v * v) - notch + wave) - u
            sdf = np.where(u < 0.0, -0.2, np.minimum(fan_w - av, top_cap * 1.8))
            vein_freq, vein_angle = 0.0, 0.0
        elif shape == "redbud":
            uh = np.clip((u + 0.12) / 1.12, 0.0, 1.0)
            sin_h = np.maximum(0.0, np.sin(uh * math.pi))
            heart_w = np.where((u > -0.12) & (u < 1.0), 1.15 * (sin_h ** 0.72) * (1.12 - 0.35 * u_c), -0.2)
            basal_notch = u - (0.12 * np.exp(-((v / 0.38) ** 2)) - 0.10)
            sdf = np.minimum(heart_w - av, basal_notch * 2.5)
            vein_freq, vein_angle = 7.0, 0.70
        elif shape == "leaflet":
            half_w = np.where((u > 0.0) & (u < 1.0), sin_u ** 0.65, -0.2)
            sdf = half_w - av
            vein_freq, vein_angle = 5.0, 0.45
        else:
            base_w = (sin_u ** 0.75) * (1.08 - 0.28 * u_c)
            serr = 0.035 * np.sin(u_c * 28.0) * sin_u
            half_w = np.where((u > 0.0) & (u < 1.0), base_w + serr, -0.2)
            sdf = half_w - av
            vein_freq, vein_angle = 11.0, 0.55

        aa = 2.6 / max(width * self.size, 8.0)
        leaf_mask = np.clip(sdf / aa + 0.5, 0.0, 1.0)
        mask = np.maximum(leaf_mask, pet_mask)
        if not np.any(mask > 0.01):
            return

        midrib = np.exp(-((av / 0.048) ** 2)) * np.clip(1.0 - u * 0.75, 0.15, 1.0)
        if shape == "ginkgo":
            ang = np.arctan2(v * 0.55, np.maximum(u, 0.05))
            vein = np.clip(((0.5 + 0.5 * np.cos(ang * 42.0)) ** 6) * 0.45 + midrib * 0.25, 0.0, 1.0)
        else:
            lat_phase = (u - av * vein_angle) * vein_freq * math.pi
            lat_vein = np.exp(-((np.sin(lat_phase)) / 0.16) ** 2) * np.clip(1.0 - av * 0.6, 0.0, 1.0) * 0.42
            vein = np.clip(midrib + lat_vein, 0.0, 1.0)

        t_grad = np.clip(u * 0.85 + 0.15 * av, 0.0, 1.0)
        bc = np.array(base_col, dtype=np.float32)[None, None, :]
        tc = np.array(tip_col, dtype=np.float32)[None, None, :]
        vc = np.array(vein_col, dtype=np.float32)[None, None, :]
        col = bc * (1.0 - t_grad[..., None]) + tc * t_grad[..., None]
        fold_shade = np.where(v >= 0, 1.05, 0.93)
        gr = self.grain[sl]
        col = col * (fold_shade[..., None] + 0.15 * (gr[..., None] - 0.5))
        col = col * (1.0 - vein[..., None] * 0.42) + vc * (vein[..., None] * 0.42)
        col = np.where((pet_mask > leaf_mask)[..., None], vc * 0.65, col)

        h = 0.45 + 0.25 * (1.0 - np.clip(av, 0, 1) ** 1.3) + 0.14 * vein + z_bias * 0.15
        r_map = np.full_like(mask, rough) + 0.12 * vein
        self._composite(sl, mask, np.clip(col, 0, 1), h, r_map)

    def draw_needle(self, x0, y0, x1, y1, thickness=0.0045, col0=(0.14, 0.30, 0.18), col1=(0.24, 0.46, 0.27)):
        pad = thickness + 0.005
        minx, maxx = min(x0, x1) - pad, max(x0, x1) + pad
        miny, maxy = min(y0, y1) - pad, max(y0, y1) + pad
        sl = self._bbox_slice((minx + maxx) * 0.5, (miny + maxy) * 0.5,
                              (maxx - minx) * 0.5, (maxy - miny) * 0.5)
        if sl is None:
            return
        X, Y = self.X[sl], self.Y[sl]
        vx, vy = x1 - x0, y1 - y0
        l2 = vx * vx + vy * vy + 1e-10
        t = np.clip(((X - x0) * vx + (Y - y0) * vy) / l2, 0.0, 1.0)
        dist = np.sqrt((X - (x0 + t * vx)) ** 2 + (Y - (y0 + t * vy)) ** 2)
        rad = thickness * (1.0 - 0.65 * (t ** 1.5))
        aa = 1.6 / self.size
        mask = np.clip((rad - dist) / aa + 0.5, 0.0, 1.0)
        if not np.any(mask > 0.01):
            return
        c0 = np.array(col0, dtype=np.float32)[None, None, :]
        c1 = np.array(col1, dtype=np.float32)[None, None, :]
        col = c0 * (1.0 - t[..., None]) + c1 * t[..., None]
        cyl = np.sqrt(np.clip(1.0 - (dist / np.maximum(rad, 1e-5)) ** 2, 0.0, 1.0))
        col = col * (0.80 + 0.28 * cyl[..., None])
        self._composite(sl, mask, np.clip(col, 0, 1), 0.4 + 0.4 * cyl, np.full_like(mask, 0.45))

    def draw_flower(self, cx, cy, radius, n_petals=5, petal_col=(0.95, 0.80, 0.12),
                    center_col=(0.18, 0.10, 0.05), center_ratio=0.35, rot=0.0, squash_y=1.0):
        sl = self._bbox_slice(cx, cy, radius * 1.25, radius * 1.25)
        if sl is None:
            return
        dx = self.X[sl] - cx
        dy = (self.Y[sl] - cy) / max(squash_y, 0.35)
        r = np.sqrt(dx * dx + dy * dy) / max(radius, 1e-5)
        th = np.arctan2(dy, dx) + rot
        # Subtle organic petal length variation
        jitter = 1.0 + 0.08 * np.sin(th * 3.0 + rot)
        petal_env = (center_ratio + (1.0 - center_ratio) * (0.28 + 0.72 * (np.abs(np.cos(th * n_petals * 0.5)) ** 0.75))) * jitter
        aa = 2.0 / max(radius * self.size, 6.0)
        p_mask = np.clip((petal_env - r) / aa + 0.5, 0.0, 1.0)
        c_mask = np.clip((center_ratio - r) / aa + 0.5, 0.0, 1.0)
        if not np.any(p_mask > 0.01):
            return
        pc = np.array(petal_col, dtype=np.float32)[None, None, :]
        cc = np.array(center_col, dtype=np.float32)[None, None, :]
        gr = self.grain[sl][..., None]
        p_shade = pc * (0.82 + 0.28 * np.clip(r[..., None], 0, 1) + 0.14 * (gr - 0.5))
        c_shade = cc * (0.72 + 0.48 * (1.0 - np.clip(r[..., None] / max(center_ratio, 0.1), 0, 1)) + 0.22 * (gr - 0.5))
        col = p_shade * (1.0 - c_mask[..., None]) + c_shade * c_mask[..., None]
        h = 0.55 + 0.25 * (1.0 - np.clip(r, 0, 1)) + 0.20 * c_mask
        self._composite(sl, p_mask, np.clip(col, 0, 1), h, np.full_like(p_mask, 0.50))

    def finalize_float(self):
        """Return (rgba_f32 [H,W,4], normal_f32 [H,W,4], rough_f32 [H,W,4]) bottom-to-top for Blender."""
        rgb_dil = _dilate_rgb(self.rgb, self.alpha, iterations=12)
        rgba = np.concatenate([np.clip(rgb_dil, 0, 1), np.clip(self.alpha, 0, 1)[..., None]], axis=-1).astype(np.float32)
        norm_rgb = _height_to_normal(self.height, strength=3.8)
        norm_rgba = np.concatenate([norm_rgb, np.ones((self.size, self.size, 1), dtype=np.float32)], axis=-1)
        r_ch = np.clip(self.rough, 0.18, 0.95)
        rough_rgba = np.stack([r_ch, r_ch, r_ch, np.ones_like(r_ch)], axis=-1).astype(np.float32)
        return rgba, norm_rgba, rough_rgba


def synthesize_sprig_maps(kind: str, size: int = 768, seed: int = 100):
    """Synthesize safe-margin, dense, botanically authentic sprig textures (RGBA, Normal, Roughness)."""
    c = BotanicalCanvas(size=size, seed=seed)
    rng = c.rng

    if kind in ("oak_red", "maple_sugar", "sycamore", "elm", "crabapple", "redbud", "serviceberry",
                "shrub_decid", "shrub_flowering", "shrub_burgundy"):
        twig_col = (0.24, 0.18, 0.12)
        if kind == "sycamore":
            twig_col = (0.34, 0.30, 0.22)
        elif kind == "redbud":
            twig_col = (0.18, 0.14, 0.13)
        elif kind == "serviceberry":
            twig_col = (0.32, 0.30, 0.28)

        # Rich multi-forked fine twig network bearing 38-55 realistic-scale leaves (never oversized!)
        main_pts = [(0.50, 0.03), (0.49 + rng.uniform(-0.015, 0.015), 0.28),
                    (0.51 + rng.uniform(-0.015, 0.015), 0.56), (0.50, 0.80)]
        c.draw_twig(main_pts, r0=0.009, r1=0.0025, color=twig_col)
        shoots = [
            [(0.50, 0.16), (0.34, 0.28), (0.18, 0.39)],
            [(0.50, 0.20), (0.66, 0.32), (0.82, 0.43)],
            [(0.50, 0.36), (0.31, 0.50), (0.16, 0.62)],
            [(0.51, 0.40), (0.69, 0.54), (0.84, 0.65)],
            [(0.51, 0.56), (0.36, 0.70), (0.24, 0.80)],
            [(0.51, 0.59), (0.64, 0.72), (0.76, 0.81)],
        ]
        for sp in shoots:
            c.draw_twig(sp, r0=0.005, r1=0.0018, color=twig_col)

        # Realistic leaf proportions (smaller, crisp, numerous leaves per sprig -> zero giant chunky leaves!)
        specs = {
            "oak_red":         ("oak_red",     (0.11, 0.28, 0.06), (0.24, 0.46, 0.11), (0.32, 0.52, 0.15), 0.155, 0.110, 48, 0.40),
            "maple_sugar":     ("maple_sugar", (0.13, 0.34, 0.07), (0.31, 0.54, 0.13), (0.39, 0.60, 0.18), 0.150, 0.155, 44, 0.44),
            "sycamore":        ("sycamore",    (0.17, 0.37, 0.09), (0.35, 0.57, 0.15), (0.44, 0.64, 0.20), 0.165, 0.172, 38, 0.47),
            "elm":             ("elm",         (0.11, 0.30, 0.07), (0.23, 0.48, 0.12), (0.32, 0.54, 0.17), 0.135, 0.085, 56, 0.45),
            "crabapple":       ("ovate",       (0.12, 0.29, 0.08), (0.26, 0.42, 0.13), (0.34, 0.45, 0.16), 0.130, 0.082, 52, 0.42),
            "redbud":          ("redbud",      (0.13, 0.33, 0.15), (0.24, 0.48, 0.22), (0.35, 0.54, 0.26), 0.145, 0.138, 44, 0.46),
            "serviceberry":    ("ovate",       (0.15, 0.36, 0.10), (0.32, 0.55, 0.17), (0.40, 0.60, 0.22), 0.128, 0.082, 54, 0.45),
            "shrub_decid":     ("ovate",       (0.13, 0.35, 0.08), (0.29, 0.54, 0.13), (0.37, 0.59, 0.18), 0.132, 0.084, 54, 0.44),
            "shrub_flowering": ("ovate",       (0.12, 0.33, 0.09), (0.25, 0.49, 0.14), (0.33, 0.55, 0.18), 0.132, 0.086, 48, 0.45),
            "shrub_burgundy":  ("ovate",       (0.19, 0.07, 0.08), (0.34, 0.13, 0.12), (0.28, 0.17, 0.12), 0.130, 0.084, 54, 0.44),
        }
        shape, bcol, tcol, vcol, llen, lwid, n_leaves, rough = specs[kind]

        anchors = []
        # Along main stem
        for k in range(7):
            t = 0.14 + k * 0.11
            x = 0.50 + rng.uniform(-0.02, 0.02)
            for side in (-1, 1):
                ang = math.pi * 0.5 - side * rng.uniform(0.32, 1.12)
                anchors.append((x, t, ang, rng.uniform(0.84, 1.12)))
        # Along all 6 lateral shoots
        for sp in shoots:
            p0, p1, p2 = sp
            for t in (0.22, 0.48, 0.74, 0.96):
                if t < 0.5:
                    f = t * 2.0
                    x, y = p0[0] * (1 - f) + p1[0] * f, p0[1] * (1 - f) + p1[1] * f
                else:
                    f = (t - 0.5) * 2.0
                    x, y = p1[0] * (1 - f) + p2[0] * f, p1[1] * (1 - f) + p2[1] * f
                base_ang = math.atan2(p2[1] - p0[1], p2[0] - p0[0])
                for off in (-0.60, 0.60) if t < 0.92 else (-0.28, 0.28):
                    anchors.append((x, y, base_ang + off + rng.uniform(-0.20, 0.20), rng.uniform(0.80, 1.08)))
        # Terminal apex rosette
        anchors.extend([
            (0.50, 0.78, math.pi * 0.5 + rng.uniform(-0.15, 0.15), 1.00),
            (0.46, 0.74, math.pi * 0.5 + 0.55, 0.92),
            (0.54, 0.74, math.pi * 0.5 - 0.55, 0.92),
        ])
        rng.shuffle(anchors)
        for idx, (ax, ay, ang, sc) in enumerate(anchors[:n_leaves]):
            # Depth shading: earlier leaves slightly darker inner shade, later leaves sunlit!
            shade_f = 0.84 + 0.30 * (idx / max(n_leaves, 1))
            bc_i = tuple(min(0.95, v * shade_f) for v in _vary(bcol, rng, 0.14))
            tc_i = tuple(min(0.95, v * shade_f) for v in _vary(tcol, rng, 0.14))
            if kind == "crabapple" and idx % 4 == 0:
                tc_i = (0.30, 0.19, 0.12)
            c.draw_leaf(ax, ay, llen * sc, lwid * sc, ang, shape=shape,
                        base_col=bc_i, tip_col=tc_i, vein_col=vcol,
                        rough=rough, z_bias=idx / max(n_leaves, 1))

        if kind == "crabapple":
            for fx, fy in [(0.36, 0.44), (0.63, 0.50), (0.46, 0.67), (0.57, 0.34)]:
                c.draw_flower(fx, fy, 0.044, n_petals=5, petal_col=(0.95, 0.78, 0.84),
                              center_col=(0.82, 0.68, 0.24), center_ratio=0.25, rot=rng.uniform(0, 6.28))
        elif kind == "redbud":
            for fx, fy in [(0.48, 0.24), (0.52, 0.38), (0.39, 0.36), (0.61, 0.45), (0.50, 0.56)]:
                c.draw_flower(fx, fy, 0.034, n_petals=5, petal_col=(0.84, 0.28, 0.58),
                              center_col=(0.56, 0.14, 0.38), center_ratio=0.30, rot=rng.uniform(0, 6.28))
        elif kind == "serviceberry":
            for fx, fy in [(0.38, 0.56), (0.63, 0.58), (0.49, 0.72)]:
                c.draw_flower(fx, fy, 0.034, n_petals=5, petal_col=(0.96, 0.96, 0.92),
                              center_col=(0.78, 0.74, 0.44), center_ratio=0.22, rot=rng.uniform(0, 6.28))
        elif kind == "shrub_flowering":
            for cx_f, cy_f in [(0.35, 0.60), (0.64, 0.57), (0.50, 0.72)]:
                for _ in range(7):
                    c.draw_flower(cx_f + rng.uniform(-0.055, 0.055), cy_f + rng.uniform(-0.055, 0.055),
                                  0.030, n_petals=4, petal_col=(0.96, 0.95, 0.89),
                                  center_col=(0.76, 0.78, 0.52), center_ratio=0.20, rot=rng.uniform(0, 6.28))

    elif kind == "honeylocust":
        # Organic curved bipinnate compound bough with luminous feathery leaflets
        c.draw_twig([(0.50, 0.03), (0.48, 0.34), (0.51, 0.66), (0.50, 0.86)],
                    r0=0.008, r1=0.0025, color=(0.30, 0.36, 0.14))
        pinnae = [
            ((0.49, 0.16), (0.30, 0.28), (0.14, 0.34)),
            ((0.49, 0.20), (0.68, 0.32), (0.85, 0.38)),
            ((0.49, 0.34), (0.28, 0.48), (0.12, 0.54)),
            ((0.50, 0.38), (0.71, 0.52), (0.87, 0.57)),
            ((0.50, 0.52), (0.31, 0.66), (0.17, 0.73)),
            ((0.51, 0.56), (0.69, 0.69), (0.83, 0.75)),
            ((0.50, 0.68), (0.38, 0.80), (0.29, 0.87)),
            ((0.50, 0.69), (0.62, 0.81), (0.71, 0.87)),
            ((0.50, 0.72), (0.49, 0.82), (0.50, 0.91)),
        ]
        for p0, p1, p2 in pinnae:
            c.draw_twig([p0, p1, p2], r0=0.004, r1=0.0018, color=(0.36, 0.48, 0.15))
            n_pairs = 8
            for k in range(1, n_pairs + 1):
                t = k / (n_pairs + 0.5)
                # Quadratic Bezier point & tangent
                px = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
                py = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
                tx = 2 * (1 - t) * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
                ty = 2 * (1 - t) * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
                ang = math.atan2(ty, tx)
                l_sc = 1.0 - 0.32 * abs(t - 0.5)
                for side in (-1, 1):
                    c.draw_leaf(px, py, 0.068 * l_sc, 0.035 * l_sc, ang + side * 1.08 + rng.uniform(-0.1, 0.1),
                                shape="leaflet",
                                base_col=_vary((0.28, 0.49, 0.12), rng, 0.14),
                                tip_col=_vary((0.50, 0.70, 0.18), rng, 0.14),
                                vein_col=(0.56, 0.75, 0.24), rough=0.45, z_bias=t)

    elif kind == "ginkgo":
        c.draw_twig([(0.50, 0.03), (0.48, 0.38), (0.52, 0.78)], r0=0.010, r1=0.003, color=(0.30, 0.26, 0.20))
        c.draw_twig([(0.49, 0.24), (0.24, 0.45)], r0=0.006, r1=0.0025, color=(0.30, 0.26, 0.20))
        c.draw_twig([(0.50, 0.30), (0.76, 0.50)], r0=0.006, r1=0.0025, color=(0.30, 0.26, 0.20))
        c.draw_twig([(0.49, 0.48), (0.26, 0.68)], r0=0.005, r1=0.0022, color=(0.30, 0.26, 0.20))
        c.draw_twig([(0.51, 0.52), (0.74, 0.71)], r0=0.005, r1=0.0022, color=(0.30, 0.26, 0.20))
        spurs = [(0.49, 0.18), (0.34, 0.36), (0.22, 0.47), (0.65, 0.42), (0.77, 0.52),
                 (0.49, 0.42), (0.35, 0.60), (0.25, 0.70), (0.64, 0.62), (0.75, 0.72),
                 (0.51, 0.64), (0.52, 0.78)]
        for sx, sy in spurs:
            for k in range(3):
                ang = math.pi * 0.5 + (k - 1) * 0.68 + rng.uniform(-0.24, 0.24)
                sc = rng.uniform(0.78, 1.05)
                c.draw_leaf(sx, sy, 0.135 * sc, 0.150 * sc, ang, shape="ginkgo",
                            base_col=_vary((0.20, 0.44, 0.10), rng, 0.13),
                            tip_col=_vary((0.42, 0.66, 0.16), rng, 0.13),
                            vein_col=(0.50, 0.72, 0.20), rough=0.41, z_bias=rng.random())

    elif kind == "boxwood":
        # Tightly twig-anchored glossy oval boxwood leaves (zero detached floating leaves!)
        twigs = [
            [(0.50, 0.04), (0.49, 0.42), (0.51, 0.78)],
            [(0.50, 0.18), (0.34, 0.36), (0.20, 0.54)],
            [(0.50, 0.20), (0.66, 0.38), (0.80, 0.55)],
            [(0.49, 0.40), (0.32, 0.58), (0.22, 0.76)],
            [(0.50, 0.42), (0.68, 0.60), (0.78, 0.76)],
            [(0.50, 0.58), (0.38, 0.74), (0.32, 0.84)],
            [(0.50, 0.58), (0.62, 0.74), (0.68, 0.84)],
        ]
        for tw in twigs:
            c.draw_twig(tw, r0=0.008, r1=0.0025, color=(0.24, 0.19, 0.13))
            p0, p1, p2 = tw
            for t in np.linspace(0.12, 1.0, 8):
                px = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
                py = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
                tx = 2 * (1 - t) * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
                ty = 2 * (1 - t) * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
                ang = math.atan2(ty, tx)
                bright = 0.92 + 0.28 * py
                for side in (-1, 1):
                    sc = rng.uniform(0.85, 1.15)
                    c.draw_leaf(px, py, 0.10 * sc, 0.068 * sc, ang + side * rng.uniform(0.55, 1.05),
                                shape="leaflet",
                                base_col=_vary((0.12 * bright, 0.30 * bright, 0.09 * bright), rng, 0.10),
                                tip_col=_vary((0.23 * bright, 0.48 * bright, 0.13 * bright), rng, 0.10),
                                vein_col=(0.30, 0.54, 0.18), rough=0.33, z_bias=py)

    elif kind == "pine_white":
        c.draw_twig([(0.50, 0.04), (0.50, 0.52)], r0=0.013, r1=0.006, color=(0.25, 0.19, 0.14))
        branches = [((0.50, 0.24), (0.24, 0.45)), ((0.50, 0.27), (0.76, 0.47)),
                    ((0.50, 0.44), (0.30, 0.67)), ((0.50, 0.44), (0.70, 0.67)),
                    ((0.50, 0.49), (0.50, 0.72))]
        for p0, p1 in branches:
            c.draw_twig([p0, p1], r0=0.008, r1=0.004, color=(0.26, 0.20, 0.15))
            for t in np.linspace(0.28, 1.0, 8):
                fx = p0[0] + (p1[0] - p0[0]) * t
                fy = p0[1] + (p1[1] - p0[1]) * t
                b_ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
                for _ in range(12):
                    na = b_ang + rng.uniform(-1.35, 1.35)
                    nl = rng.uniform(0.12, 0.20)
                    c.draw_needle(fx, fy, fx + math.cos(na) * nl, fy + math.sin(na) * nl,
                                  thickness=0.0038,
                                  col0=_vary((0.11, 0.26, 0.17), rng, 0.12),
                                  col1=_vary((0.23, 0.45, 0.30), rng, 0.12))

    elif kind == "spruce_norway":
        # Organic curved asymmetric spruce bough with rich overlapping secondary branchlets
        shoots = [
            ((0.50, 0.04), (0.49, 0.44), (0.50, 0.85)),
            ((0.50, 0.18), (0.32, 0.34), (0.16, 0.46)),
            ((0.50, 0.21), (0.68, 0.36), (0.84, 0.48)),
            ((0.49, 0.38), (0.30, 0.54), (0.15, 0.67)),
            ((0.50, 0.41), (0.70, 0.56), (0.85, 0.68)),
            ((0.49, 0.58), (0.35, 0.72), (0.24, 0.82)),
            ((0.50, 0.60), (0.65, 0.73), (0.76, 0.82)),
            ((0.35, 0.34), (0.24, 0.46), (0.18, 0.55)),
            ((0.66, 0.36), (0.76, 0.48), (0.82, 0.57)),
        ]
        for p0, p1, p2 in shoots:
            c.draw_twig([p0, p1, p2], r0=0.0075, r1=0.003, color=(0.30, 0.18, 0.11))
            for t in np.linspace(0.08, 1.0, 24):
                px = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
                py = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
                tx = 2 * (1 - t) * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
                ty = 2 * (1 - t) * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
                ang = math.atan2(ty, tx)
                tip_boost = 1.28 if t > 0.82 else 1.0
                for side in (-1, 1):
                    for jit in (-0.20, 0.20):
                        na = ang + side * (0.66 + jit) + rng.uniform(-0.12, 0.12)
                        nl = rng.uniform(0.060, 0.088) * (1.0 - 0.30 * t)
                        c.draw_needle(px, py, px + math.cos(na) * nl, py + math.sin(na) * nl,
                                      thickness=0.0048,
                                      col0=_vary((0.08 * tip_boost, 0.22 * tip_boost, 0.10 * tip_boost), rng, 0.10),
                                      col1=_vary((0.17 * tip_boost, 0.40 * tip_boost, 0.18 * tip_boost), rng, 0.10))

    elif kind in ("arborvitae", "juniper"):
        c0, c1 = ((0.11, 0.30, 0.09), (0.25, 0.52, 0.15)) if kind == "arborvitae" else ((0.13, 0.29, 0.22), (0.27, 0.50, 0.37))
        c.draw_twig([(0.50, 0.04), (0.49, 0.44), (0.50, 0.80)], r0=0.009, r1=0.003, color=(0.25, 0.18, 0.12))
        fans = [
            ((0.50, 0.14), (0.20, 0.42)), ((0.50, 0.16), (0.80, 0.44)),
            ((0.49, 0.30), (0.15, 0.62)), ((0.50, 0.32), (0.85, 0.64)),
            ((0.49, 0.48), (0.22, 0.79)), ((0.50, 0.50), (0.78, 0.80)),
            ((0.50, 0.60), (0.35, 0.88)), ((0.50, 0.60), (0.65, 0.88)),
            ((0.50, 0.64), (0.50, 0.90)),
            ((0.32, 0.32), (0.24, 0.56)), ((0.68, 0.34), (0.76, 0.58)),
            ((0.30, 0.50), (0.26, 0.72)), ((0.70, 0.52), (0.74, 0.74)),
        ]
        for p0, p1 in fans:
            ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
            for t in np.linspace(0.05, 1.0, 15):
                px = p0[0] + (p1[0] - p0[0]) * t
                py = p0[1] + (p1[1] - p0[1]) * t
                for side in (-1, 0, 1):
                    na = ang + side * 0.48 + rng.uniform(-0.14, 0.14)
                    nl = rng.uniform(0.070, 0.115) * (1.0 - 0.25 * t)
                    c.draw_needle(px, py, px + math.cos(na) * nl, py + math.sin(na) * nl,
                                  thickness=0.010, col0=_vary(c0, rng, 0.10), col1=_vary(c1, rng, 0.10))

    elif kind in ("perennial_rudbeckia", "perennial_echinacea"):
        # Lush basal & mid-stem leaves
        for k in range(15):
            ang = math.pi * 0.5 + (k - 7) * 0.14 + rng.uniform(-0.08, 0.08)
            x0 = 0.50 + rng.uniform(-0.10, 0.10)
            y0 = 0.04 + rng.uniform(0.0, 0.08)
            l = rng.uniform(0.28, 0.48)
            c.draw_leaf(x0, y0, l, 0.10, ang, shape="ovate",
                        base_col=_vary((0.12, 0.31, 0.08), rng, 0.11),
                        tip_col=_vary((0.24, 0.48, 0.14), rng, 0.11),
                        vein_col=(0.30, 0.53, 0.18), rough=0.49, z_bias=0.1)
        blooms = [(0.24, 0.64, 0.72), (0.40, 0.78, 0.90), (0.56, 0.84, 0.82),
                  (0.74, 0.66, 0.70), (0.34, 0.53, 0.85), (0.64, 0.56, 0.78), (0.48, 0.68, 0.95)]
        for bx, by, sq in blooms:
            c.draw_twig([(0.50 + (bx - 0.5) * 0.25, 0.05), ((0.50 + bx) * 0.5, by * 0.55), (bx, by)],
                        r0=0.006, r1=0.0032, color=(0.18, 0.36, 0.11))
            if kind == "perennial_rudbeckia":
                c.draw_flower(bx, by, rng.uniform(0.078, 0.102), n_petals=13,
                              petal_col=_vary((0.96, 0.72, 0.04), rng, 0.07),
                              center_col=(0.15, 0.08, 0.04), center_ratio=0.34,
                              rot=rng.uniform(0, 6.28), squash_y=sq)
            else:
                c.draw_flower(bx, by, rng.uniform(0.080, 0.105), n_petals=12,
                              petal_col=_vary((0.76, 0.27, 0.62), rng, 0.08),
                              center_col=(0.64, 0.25, 0.07), center_ratio=0.36,
                              rot=rng.uniform(0, 6.28), squash_y=sq)

    elif kind == "grass_plume":
        for k in range(36):
            x0 = 0.50 + rng.uniform(-0.12, 0.12)
            lean = rng.uniform(-0.38, 0.38)
            h = rng.uniform(0.42, 0.76)
            pts = [(x0, 0.03), (x0 + lean * 0.45, h * 0.58), (x0 + lean, h)]
            col0 = _vary((0.14, 0.34, 0.09), rng, 0.12)
            col1 = _vary((0.32, 0.52, 0.15), rng, 0.12)
            c.draw_needle(pts[0][0], pts[0][1], pts[1][0], pts[1][1], thickness=0.007, col0=col0, col1=col1)
            c.draw_needle(pts[1][0], pts[1][1], pts[2][0], pts[2][1], thickness=0.0042, col0=col1,
                          col1=_vary((0.46, 0.58, 0.22), rng, 0.12))
        for px_top, py_top in [(0.34, 0.86), (0.48, 0.92), (0.62, 0.88), (0.74, 0.81)]:
            x0 = 0.50 + (px_top - 0.5) * 0.22
            c.draw_twig([(x0, 0.04), ((x0 + px_top) * 0.5, py_top * 0.52), (px_top, py_top)],
                        r0=0.004, r1=0.002, color=(0.48, 0.44, 0.24))
            for t in np.linspace(0.64, 1.0, 20):
                fx = x0 * (1 - t) + px_top * t
                fy = py_top * t
                for side in (-1, 1):
                    na = math.pi * 0.5 + side * rng.uniform(0.24, 0.65)
                    nl = rng.uniform(0.032, 0.070) * (1.2 - t * 0.55)
                    c.draw_needle(fx, fy, fx + math.cos(na) * nl, fy + math.sin(na) * nl,
                                  thickness=0.0032, col0=(0.68, 0.58, 0.35), col1=(0.86, 0.78, 0.56))

    return c.finalize_float()


# =============================================================================
# 2. BLENDER IMAGE & MATERIAL BUILDERS (PACKED CC0 + BOTANICAL PBR)
# =============================================================================

def _make_packed_image(name: str, arr_f32: np.ndarray, colorspace: str = "sRGB", alpha: bool = True):
    h, w, _ = arr_f32.shape
    img = bpy.data.images.new(name, width=w, height=h, alpha=alpha, float_buffer=False)
    img.pixels.foreach_set(arr_f32.ravel())
    img.file_format = "PNG"
    with tempfile.TemporaryDirectory() as td:
        tmp_path = Path(td) / name
        img.filepath_raw = str(tmp_path)
        img.save()
        bpy.data.images.remove(img)
        loaded = bpy.data.images.load(str(tmp_path), check_existing=False)
        loaded.name = name
        loaded.colorspace_settings.name = colorspace
        loaded.pack()
        # Clear machine-specific temp filepath after packing so zero external paths remain!
        loaded.filepath = f"//packed/{name}"
    return loaded


def _load_source_image(rel_path: str, colorspace: str = "sRGB"):
    p = SOURCES / rel_path
    if not p.exists():
        raise FileNotFoundError(f"Missing CC0 source texture: {p}")
    img = bpy.data.images.load(str(p), check_existing=True)
    img.colorspace_settings.name = colorspace
    img.pack()
    return img


def build_materials():
    """Create and pack all species-specific bark, translucent foliage, mulch, and iron materials."""
    mats = {}

    # Load & pack real CC0 Poly Haven source maps
    cc0_bark_a_diff = _load_source_image("fir_sapling/textures/fir_sapling_branches_diff_1k.png", "sRGB")
    cc0_bark_a_nor = _load_source_image("fir_sapling/textures/fir_sapling_branches_nor_gl_1k.png", "Non-Color")
    cc0_bark_a_rough = _load_source_image("fir_sapling/textures/fir_sapling_branches_rough_1k.png", "Non-Color")

    cc0_bark_b_diff = _load_source_image("tree_small_02/textures/tree_small_02_branch_diff_1k.png", "sRGB")
    cc0_bark_b_nor = _load_source_image("tree_small_02/textures/tree_small_02_branch_nor_gl_1k.png", "Non-Color")
    cc0_bark_b_rough = _load_source_image("tree_small_02/textures/tree_small_02_branch_rough_1k.png", "Non-Color")

    cc0_fern_diff = _load_source_image("fern_02/textures/fern_02_diff_1k.jpg", "sRGB")
    cc0_fern_alpha = _load_source_image("fern_02/textures/fern_02_alpha_1k.png", "Non-Color")
    cc0_fern_nor = _load_source_image("fern_02/textures/fern_02_nor_gl_1k.exr", "Non-Color")
    cc0_fern_rough = _load_source_image("fern_02/textures/fern_02_rough_1k.exr", "Non-Color")

    cc0_grass_diff = _load_source_image("grass_medium_01/textures/grass_medium_01_diff_1k.jpg", "sRGB")
    cc0_grass_alpha = _load_source_image("grass_medium_01/textures/grass_medium_01_alpha_1k.png", "Non-Color")
    cc0_grass_nor = _load_source_image("grass_medium_01/textures/grass_medium_01_nor_gl_1k.exr", "Non-Color")
    cc0_grass_rough = _load_source_image("grass_medium_01/textures/grass_medium_01_rough_1k.exr", "Non-Color")

    def make_bark_mat(name, tint_rgb, dark_rgb, use_b=False, rough_bias=0.0, bump_str=0.45,
                      uv_scale=(1.5, 1.0), sycamore_mottle=False, moss_base=True):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        mapping = nt.nodes.new("ShaderNodeMapping")
        mapping.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
        nt.links.new(tex_coord.outputs["UV"], mapping.inputs["Vector"])

        diff_img = cc0_bark_b_diff if use_b else cc0_bark_a_diff
        nor_img = cc0_bark_b_nor if use_b else cc0_bark_a_nor
        rough_img = cc0_bark_b_rough if use_b else cc0_bark_a_rough

        n_diff = nt.nodes.new("ShaderNodeTexImage"); n_diff.image = diff_img
        n_nor = nt.nodes.new("ShaderNodeTexImage"); n_nor.image = nor_img
        n_rough = nt.nodes.new("ShaderNodeTexImage"); n_rough.image = rough_img
        for n in (n_diff, n_nor, n_rough):
            nt.links.new(mapping.outputs["Vector"], n.inputs["Vector"])

        # Furrow / color tint modulation
        tint_mix = nt.nodes.new("ShaderNodeMix")
        tint_mix.data_type = "RGBA"
        tint_mix.blend_type = "MULTIPLY"
        tint_mix.inputs["Factor"].default_value = 0.85
        tint_mix.inputs["B"].default_value = (*tint_rgb, 1.0)
        nt.links.new(n_diff.outputs["Color"], tint_mix.inputs["A"])

        # Vertical furrow darkening noise in object space
        fur_map = nt.nodes.new("ShaderNodeMapping")
        fur_map.inputs["Scale"].default_value = (6.0, 6.0, 1.3)
        nt.links.new(tex_coord.outputs["Object"], fur_map.inputs["Vector"])
        fur_noise = nt.nodes.new("ShaderNodeTexNoise")
        fur_noise.inputs["Scale"].default_value = 3.2
        fur_noise.inputs["Detail"].default_value = 6.0
        fur_noise.inputs["Roughness"].default_value = 0.65
        nt.links.new(fur_map.outputs["Vector"], fur_noise.inputs["Vector"])

        col_mix = nt.nodes.new("ShaderNodeMix")
        col_mix.data_type = "RGBA"
        col_mix.inputs["A"].default_value = (*dark_rgb, 1.0)
        nt.links.new(fur_noise.outputs["Fac"], col_mix.inputs["Factor"])
        nt.links.new(tint_mix.outputs["Result"], col_mix.inputs["B"])

        color_out = col_mix.outputs["Result"]

        if sycamore_mottle:
            # Iconic Purdue American Sycamore exfoliating mottled pale cream/white/olive/tan bark!
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(tex_coord.outputs["Object"], sep.inputs["Vector"])
            # Transition smoothly from rough dark base bark (Z < 1.2m) to mottled pale upper bark (Z > 2.2m)
            z_ramp = nt.nodes.new("ShaderNodeMapRange")
            z_ramp.inputs["From Min"].default_value = 1.0
            z_ramp.inputs["From Max"].default_value = 2.6
            nt.links.new(sep.outputs["Z"], z_ramp.inputs["Value"])

            # Dramatic Sycamore exfoliating camouflage bark: high-contrast dark brown-olive plates peeling from pale cream-white!
            warp_noise = nt.nodes.new("ShaderNodeTexNoise")
            warp_noise.inputs["Scale"].default_value = 2.4
            warp_noise.inputs["Detail"].default_value = 5.0
            nt.links.new(tex_coord.outputs["Object"], warp_noise.inputs["Vector"])

            v_mix = nt.nodes.new("ShaderNodeMix")
            v_mix.data_type = "VECTOR"
            v_mix.inputs["Factor"].default_value = 0.24
            nt.links.new(tex_coord.outputs["Object"], v_mix.inputs["A"])
            nt.links.new(warp_noise.outputs["Color"], v_mix.inputs["B"])

            patch_noise = nt.nodes.new("ShaderNodeTexNoise")
            patch_noise.inputs["Scale"].default_value = 2.8
            patch_noise.inputs["Detail"].default_value = 3.5
            patch_noise.inputs["Roughness"].default_value = 0.42
            nt.links.new(v_mix.outputs["Result"], patch_noise.inputs["Vector"])

            # Sharp-edged botanical camouflage patches (linear RGB calibrated for physical sky!)
            ramp = nt.nodes.new("ShaderNodeValToRGB")
            elts = ramp.color_ramp.elements
            elts[0].position = 0.36; elts[0].color = (0.045, 0.036, 0.024, 1.0)  # dark peeling brown-gray plate
            elts[1].position = 0.62; elts[1].color = (0.48, 0.45, 0.37, 1.0)     # pale creamy bone-white inner bark
            e_mid = ramp.color_ramp.elements.new(0.46)
            e_mid.color = (0.11, 0.115, 0.075, 1.0)                              # muted olive-gray patch
            e_tan = ramp.color_ramp.elements.new(0.54)
            e_tan.color = (0.24, 0.20, 0.14, 1.0)                                # warm buff-tan patch
            e_hi = ramp.color_ramp.elements.new(0.74)
            e_hi.color = (0.62, 0.59, 0.52, 1.0)                                 # luminous chalky cream patch
            nt.links.new(patch_noise.outputs["Fac"], ramp.inputs["Fac"])

            # Mix mottled pale bark onto upper trunk & scaffold limbs (base Z < 1.0m stays dark furrowed!)
            syc_mix = nt.nodes.new("ShaderNodeMix")
            syc_mix.data_type = "RGBA"
            nt.links.new(z_ramp.outputs["Result"], syc_mix.inputs["Factor"])
            nt.links.new(color_out, syc_mix.inputs["A"])
            nt.links.new(ramp.outputs["Color"], syc_mix.inputs["B"])
            color_out = syc_mix.outputs["Result"]
        elif moss_base:
            # Subtle natural root-collar darkening / moss tint near ground Z < 0.85m
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(tex_coord.outputs["Object"], sep.inputs["Vector"])
            z_m = nt.nodes.new("ShaderNodeMapRange")
            z_m.inputs["From Min"].default_value = 0.0
            z_m.inputs["From Max"].default_value = 0.9
            z_m.inputs["To Min"].default_value = 0.30
            z_m.inputs["To Max"].default_value = 0.0
            nt.links.new(sep.outputs["Z"], z_m.inputs["Value"])
            moss_mix = nt.nodes.new("ShaderNodeMix")
            moss_mix.data_type = "RGBA"
            moss_mix.inputs["B"].default_value = (0.09, 0.11, 0.06, 1.0)
            nt.links.new(z_m.outputs["Result"], moss_mix.inputs["Factor"])
            nt.links.new(color_out, moss_mix.inputs["A"])
            color_out = moss_mix.outputs["Result"]

        nt.links.new(color_out, bsdf.inputs["Base Color"])

        # Roughness
        r_math = nt.nodes.new("ShaderNodeMath")
        r_math.operation = "ADD"
        r_math.use_clamp = True
        r_math.inputs[1].default_value = 0.12 + rough_bias
        nt.links.new(n_rough.outputs["Color"], r_math.inputs[0])
        nt.links.new(r_math.outputs["Value"], bsdf.inputs["Roughness"])
        bsdf.inputs["Specular IOR Level"].default_value = 0.25

        # Normal map + procedural bark furrow bump
        nor_map = nt.nodes.new("ShaderNodeNormalMap")
        nor_map.inputs["Strength"].default_value = 1.15
        nt.links.new(n_nor.outputs["Color"], nor_map.inputs["Color"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_str
        bump.inputs["Distance"].default_value = 0.025
        nt.links.new(fur_noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(nor_map.outputs["Normal"], bump.inputs["Normal"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

        mat["source"] = "CC0 1.0 Poly Haven bark maps + PurdueMap procedural species calibration"
        mat["license"] = "CC0 1.0 Universal"
        return mat

    # Species-calibrated bark materials (true linear PBR albedo so bark reads rich & earthy, never chalky!)
    mats["bark_oak_red"] = make_bark_mat("Bark_Oak_Red", (0.24, 0.19, 0.15), (0.042, 0.032, 0.024), use_b=False, bump_str=0.65)
    mats["bark_maple_sugar"] = make_bark_mat("Bark_Maple_Sugar", (0.34, 0.30, 0.25), (0.075, 0.066, 0.054), use_b=True, bump_str=0.52)
    mats["bark_sycamore"] = make_bark_mat("Bark_Sycamore", (0.30, 0.26, 0.20), (0.065, 0.055, 0.042), use_b=True, bump_str=0.40, sycamore_mottle=True)
    mats["bark_elm"] = make_bark_mat("Bark_Elm", (0.28, 0.25, 0.22), (0.055, 0.048, 0.042), use_b=False, bump_str=0.65)
    mats["bark_honeylocust"] = make_bark_mat("Bark_HoneyLocust", (0.22, 0.18, 0.15), (0.038, 0.030, 0.024), use_b=False, bump_str=0.58)
    mats["bark_ginkgo"] = make_bark_mat("Bark_Ginkgo", (0.42, 0.36, 0.29), (0.10, 0.085, 0.068), use_b=True, bump_str=0.52)
    mats["bark_crabapple"] = make_bark_mat("Bark_Crabapple", (0.28, 0.17, 0.13), (0.055, 0.032, 0.024), use_b=True, bump_str=0.46)
    mats["bark_redbud"] = make_bark_mat("Bark_Redbud", (0.20, 0.16, 0.15), (0.038, 0.030, 0.028), use_b=True, bump_str=0.38)
    mats["bark_serviceberry"] = make_bark_mat("Bark_Serviceberry", (0.56, 0.54, 0.52), (0.19, 0.18, 0.17), use_b=True, rough_bias=-0.05, bump_str=0.22)
    mats["bark_pine_white"] = make_bark_mat("Bark_Pine_White", (0.24, 0.19, 0.16), (0.045, 0.035, 0.030), use_b=False, bump_str=0.62)
    mats["bark_spruce_norway"] = make_bark_mat("Bark_Spruce_Norway", (0.34, 0.19, 0.13), (0.075, 0.040, 0.026), use_b=False, bump_str=0.55)
    mats["bark_arborvitae"] = make_bark_mat("Bark_Arborvitae", (0.38, 0.23, 0.15), (0.085, 0.048, 0.030), use_b=False, bump_str=0.45)
    mats["bark_shrub"] = make_bark_mat("Bark_Shrub_Woody", (0.30, 0.24, 0.18), (0.065, 0.050, 0.036), use_b=True, bump_str=0.32, moss_base=False)

    # Synthesize & pack species-specific translucent foliage materials
    sprig_defs = [
        ("oak_red",             "Foliage_Oak_Red",            0.24, 0.018, 768),
        ("maple_sugar",         "Foliage_Maple_Sugar",        0.26, 0.022, 768),
        ("sycamore",            "Foliage_Sycamore",           0.26, 0.020, 768),
        ("elm",                 "Foliage_Elm",                0.24, 0.018, 768),
        ("honeylocust",         "Foliage_HoneyLocust",        0.30, 0.020, 768),
        ("ginkgo",              "Foliage_Ginkgo",             0.30, 0.024, 768),
        ("crabapple",           "Foliage_Crabapple",          0.22, 0.015, 768),
        ("redbud",              "Foliage_Redbud",             0.26, 0.016, 768),
        ("serviceberry",        "Foliage_Serviceberry",       0.26, 0.018, 768),
        ("pine_white",          "Foliage_Pine_White",         0.16, 0.012, 768),
        ("spruce_norway",       "Foliage_Spruce_Norway",      0.14, 0.012, 768),
        ("arborvitae",          "Foliage_Arborvitae",         0.16, 0.014, 768),
        ("boxwood",             "Foliage_Boxwood",            0.18, 0.014, 768),
        ("shrub_decid",         "Foliage_Shrub_Deciduous",    0.24, 0.018, 768),
        ("shrub_flowering",     "Foliage_Shrub_Flowering",    0.24, 0.012, 768),
        ("shrub_burgundy",      "Foliage_Shrub_Burgundy",     0.20, 0.015, 768),
        ("juniper",             "Foliage_Juniper",            0.15, 0.012, 768),
        ("perennial_rudbeckia", "Foliage_Perennial_Rudbeckia", 0.24, 0.010, 768),
        ("perennial_echinacea", "Foliage_Perennial_Echinacea", 0.24, 0.010, 768),
        ("grass_plume",         "Foliage_Grass_Plume",        0.26, 0.016, 768),
    ]

    for idx, (kind, mat_name, translucency, hue_var, sz) in enumerate(sprig_defs):
        rgba, norm_rgba, rough_rgba = synthesize_sprig_maps(kind, size=sz, seed=200 + idx * 17)
        # Downsample normal & rough to 384x384 to keep packed .blend compact while keeping RGBA 768x768 razor crisp
        norm_ds = norm_rgba[::2, ::2, :].copy()
        rough_ds = rough_rgba[::2, ::2, :].copy()

        img_rgba = _make_packed_image(f"Sprig_{kind}_RGBA.png", rgba, "sRGB", alpha=True)
        img_nor = _make_packed_image(f"Sprig_{kind}_Normal.png", norm_ds, "Non-Color", alpha=False)
        img_rough = _make_packed_image(f"Sprig_{kind}_Rough.png", rough_ds, "Non-Color", alpha=False)

        mat = bpy.data.materials.new(mat_name)
        mat.use_nodes = True
        mat.surface_render_method = "DITHERED"
        nt = mat.node_tree
        nt.nodes.clear()

        out = nt.nodes.new("ShaderNodeOutputMaterial")
        tex_col = nt.nodes.new("ShaderNodeTexImage"); tex_col.image = img_rgba
        tex_nor = nt.nodes.new("ShaderNodeTexImage"); tex_nor.image = img_nor
        tex_rough = nt.nodes.new("ShaderNodeTexImage"); tex_rough.image = img_rough

        # Natural per-crown & per-instance color variation (Object Info Random + 3D Noise)
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        obj_info = nt.nodes.new("ShaderNodeObjectInfo")
        noise3d = nt.nodes.new("ShaderNodeTexNoise")
        noise3d.inputs["Scale"].default_value = 0.55
        noise3d.inputs["Detail"].default_value = 2.0
        nt.links.new(tex_coord.outputs["Object"], noise3d.inputs["Vector"])

        # Combine object random + 3D crown noise for lush vibrant Indiana summer foliage (never crushed dark!)
        val_map = nt.nodes.new("ShaderNodeMapRange")
        val_map.inputs["From Min"].default_value = 0.25
        val_map.inputs["From Max"].default_value = 0.78
        val_map.inputs["To Min"].default_value = 1.20
        val_map.inputs["To Max"].default_value = 1.68
        nt.links.new(noise3d.outputs["Fac"], val_map.inputs["Value"])

        hue_map = nt.nodes.new("ShaderNodeMapRange")
        hue_map.inputs["From Min"].default_value = 0.0
        hue_map.inputs["From Max"].default_value = 1.0
        hue_map.inputs["To Min"].default_value = 0.5 - hue_var
        hue_map.inputs["To Max"].default_value = 0.5 + hue_var
        nt.links.new(obj_info.outputs["Random"], hue_map.inputs["Value"])

        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 1.04
        nt.links.new(hue_map.outputs["Result"], hsv.inputs["Hue"])
        nt.links.new(val_map.outputs["Result"], hsv.inputs["Value"])
        nt.links.new(tex_col.outputs["Color"], hsv.inputs["Color"])

        nor_node = nt.nodes.new("ShaderNodeNormalMap")
        nor_node.inputs["Strength"].default_value = 0.85
        nt.links.new(tex_nor.outputs["Color"], nor_node.inputs["Color"])

        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Specular IOR Level"].default_value = 0.35
        nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(tex_rough.outputs["Color"], bsdf.inputs["Roughness"])
        nt.links.new(nor_node.outputs["Normal"], bsdf.inputs["Normal"])

        # Sunlit warm-green translucent backlight!
        trans_tint = nt.nodes.new("ShaderNodeMix")
        trans_tint.data_type = "RGBA"
        trans_tint.blend_type = "MULTIPLY"
        trans_tint.inputs["Factor"].default_value = 1.0
        trans_tint.inputs["B"].default_value = (1.28, 1.36, 0.88, 1.0)
        nt.links.new(hsv.outputs["Color"], trans_tint.inputs["A"])

        translucent = nt.nodes.new("ShaderNodeBsdfTranslucent")
        nt.links.new(trans_tint.outputs["Result"], translucent.inputs["Color"])
        nt.links.new(nor_node.outputs["Normal"], translucent.inputs["Normal"])

        mix_lit = nt.nodes.new("ShaderNodeMixShader")
        mix_lit.inputs["Fac"].default_value = min(0.36, translucency + 0.08)
        nt.links.new(bsdf.outputs["BSDF"], mix_lit.inputs[1])
        nt.links.new(translucent.outputs["BSDF"], mix_lit.inputs[2])

        # Crisp alpha cutout via Transparent BSDF
        transparent = nt.nodes.new("ShaderNodeBsdfTransparent")
        alpha_pow = nt.nodes.new("ShaderNodeMath")
        alpha_pow.operation = "POWER"
        alpha_pow.use_clamp = True
        alpha_pow.inputs[1].default_value = 0.72
        nt.links.new(tex_col.outputs["Alpha"], alpha_pow.inputs[0])

        mix_alpha = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(alpha_pow.outputs["Value"], mix_alpha.inputs["Fac"])
        nt.links.new(transparent.outputs["BSDF"], mix_alpha.inputs[1])
        nt.links.new(mix_lit.outputs["Shader"], mix_alpha.inputs[2])
        nt.links.new(mix_alpha.outputs["Shader"], out.inputs["Surface"])

        mat["source"] = f"PurdueMap botanical procedural sprig ({kind})"
        mat["license"] = "CC0 1.0 Universal"
        mats[f"foliage_{kind}"] = mat

    # CC0 Poly Haven Fern & Sedge Grass materials (with translucency + color richness)
    def make_cc0_card_mat(name, img_d, img_a, img_n, img_r, tint=(1.0, 1.05, 0.95), trans=0.25):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        mat.surface_render_method = "DITHERED"
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        td = nt.nodes.new("ShaderNodeTexImage"); td.image = img_d
        ta = nt.nodes.new("ShaderNodeTexImage"); ta.image = img_a
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = img_n
        tr = nt.nodes.new("ShaderNodeTexImage"); tr.image = img_r

        tint_n = nt.nodes.new("ShaderNodeMix")
        tint_n.data_type = "RGBA"; tint_n.blend_type = "MULTIPLY"
        tint_n.inputs["Factor"].default_value = 1.0
        tint_n.inputs["B"].default_value = (*tint, 1.0)
        nt.links.new(td.outputs["Color"], tint_n.inputs["A"])

        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.9
        nt.links.new(tn.outputs["Color"], nm.inputs["Color"])

        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Specular IOR Level"].default_value = 0.35
        nt.links.new(tint_n.outputs["Result"], bsdf.inputs["Base Color"])
        nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])

        transl = nt.nodes.new("ShaderNodeBsdfTranslucent")
        nt.links.new(tint_n.outputs["Result"], transl.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], transl.inputs["Normal"])

        ml = nt.nodes.new("ShaderNodeMixShader"); ml.inputs["Fac"].default_value = trans
        nt.links.new(bsdf.outputs["BSDF"], ml.inputs[1])
        nt.links.new(transl.outputs["BSDF"], ml.inputs[2])

        transp = nt.nodes.new("ShaderNodeBsdfTransparent")
        ma = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(ta.outputs["Color"], ma.inputs["Fac"])
        nt.links.new(transp.outputs["BSDF"], ma.inputs[1])
        nt.links.new(ml.outputs["Shader"], ma.inputs[2])
        nt.links.new(ma.outputs["Shader"], out.inputs["Surface"])

        mat["source"] = "CC0 1.0 Poly Haven scanned foliage texture"
        mat["license"] = "CC0 1.0 Universal"
        return mat

    mats["foliage_fern_cc0"] = make_cc0_card_mat(
        "Foliage_Fern_CC0", cc0_fern_diff, cc0_fern_alpha, cc0_fern_nor, cc0_fern_rough,
        tint=(0.98, 1.15, 0.88), trans=0.28
    )
    mats["foliage_sedge_cc0"] = make_cc0_card_mat(
        "Foliage_Bioswale_Sedge_CC0", cc0_grass_diff, cc0_grass_alpha, cc0_grass_nor, cc0_grass_rough,
        tint=(0.78, 1.05, 0.96), trans=0.22
    )

    # Dark Shredded Hardwood Mulch Material (CC0 bark + Voronoi chip relief)
    mat_mulch = bpy.data.materials.new("Mat_Mulch_Hardwood")
    mat_mulch.use_nodes = True
    nt = mat_mulch.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (4.5, 4.5, 4.5)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    td = nt.nodes.new("ShaderNodeTexImage"); td.image = cc0_bark_a_diff; td.projection = "BOX"; td.projection_blend = 0.2
    nt.links.new(mp.outputs["Vector"], td.inputs["Vector"])
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 38.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    mcol = nt.nodes.new("ShaderNodeMix"); mcol.data_type = "RGBA"; mcol.blend_type = "MULTIPLY"
    mcol.inputs["Factor"].default_value = 0.96; mcol.inputs["B"].default_value = (0.11, 0.062, 0.032, 1.0)
    nt.links.new(td.outputs["Color"], mcol.inputs["A"])
    chip_var = nt.nodes.new("ShaderNodeMix"); chip_var.data_type = "RGBA"
    chip_var.inputs["A"].default_value = (0.018, 0.010, 0.005, 1.0)
    nt.links.new(vor.outputs["Distance"], chip_var.inputs["Factor"])
    nt.links.new(mcol.outputs["Result"], chip_var.inputs["B"])
    nt.links.new(chip_var.outputs["Result"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    bsdf.inputs["Specular IOR Level"].default_value = 0.18
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.72; bmp.inputs["Distance"].default_value = 0.025
    nt.links.new(vor.outputs["Distance"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    mat_mulch["source"] = "CC0 1.0 Poly Haven bark + procedural shredded hardwood mulch"
    mat_mulch["license"] = "CC0 1.0 Universal"
    mats["mulch"] = mat_mulch

    # Purdue Architectural Cast-Iron Tree Grate Material
    mat_iron = bpy.data.materials.new("Mat_TreeGrate_CastIron")
    mat_iron.use_nodes = True
    nt = mat_iron.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n_grain = nt.nodes.new("ShaderNodeTexNoise")
    n_grain.inputs["Scale"].default_value = 95.0; n_grain.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], n_grain.inputs["Vector"])
    n_patina = nt.nodes.new("ShaderNodeTexNoise")
    n_patina.inputs["Scale"].default_value = 6.5; n_patina.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], n_patina.inputs["Vector"])
    col_ramp = nt.nodes.new("ShaderNodeValToRGB")
    col_ramp.color_ramp.elements[0].position = 0.35; col_ramp.color_ramp.elements[0].color = (0.032, 0.035, 0.038, 1.0)
    col_ramp.color_ramp.elements[1].position = 0.78; col_ramp.color_ramp.elements[1].color = (0.085, 0.072, 0.062, 1.0)
    nt.links.new(n_patina.outputs["Fac"], col_ramp.inputs["Fac"])
    nt.links.new(col_ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Metallic"].default_value = 0.86
    r_map = nt.nodes.new("ShaderNodeMapRange")
    r_map.inputs["From Min"].default_value = 0.25; r_map.inputs["From Max"].default_value = 0.78
    r_map.inputs["To Min"].default_value = 0.42; r_map.inputs["To Max"].default_value = 0.62
    nt.links.new(n_grain.outputs["Fac"], r_map.inputs["Value"])
    nt.links.new(r_map.outputs["Result"], bsdf.inputs["Roughness"])
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.16; bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(n_grain.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    mat_iron["source"] = "PurdueMap procedural cast-iron plaza grate"
    mat_iron["license"] = "CC0 1.0 Universal"
    mats["cast_iron"] = mat_iron

    # Subtle dark rubber/steel landscape edging for mulch ring
    mat_edge = bpy.data.materials.new("Mat_Mulch_Edging")
    mat_edge.use_nodes = True
    bsdf_e = mat_edge.node_tree.nodes["Principled BSDF"]
    bsdf_e.inputs["Base Color"].default_value = (0.055, 0.055, 0.058, 1.0)
    bsdf_e.inputs["Metallic"].default_value = 0.25
    bsdf_e.inputs["Roughness"].default_value = 0.68
    mats["mulch_edge"] = mat_edge

    return mats


# =============================================================================
# 3. BOTANICAL TREE SKELETON + VOLUMETRIC SUB-CROWN FOLIAGE ENGINE
# =============================================================================

def _ortho_frame(direction: Vector):
    d = direction.normalized()
    ref = Vector((1.0, 0.0, 0.0)) if abs(d.z) > 0.92 else Vector((0.0, 0.0, 1.0))
    u = d.cross(ref).normalized()
    v = d.cross(u).normalized()
    return u, v, d


def _add_branch_tube(bm: bmesh.types.BMesh, uv_layer, points, radii, sides: int,
                     root_flare: bool = False, cap_tip: bool = True):
    """Add a continuous tapered organic cylinder tube with cylindrical meter-scaled UVs."""
    rings = []
    arc_len = 0.0
    prev_u = None
    for idx, (pt, rad) in enumerate(zip(points, radii)):
        if idx > 0:
            arc_len += (pt - points[idx - 1]).length
        if idx == 0:
            tang = (points[1] - points[0]).normalized()
        elif idx == len(points) - 1:
            tang = (points[-1] - points[-2]).normalized()
        else:
            tang = (points[idx + 1] - points[idx - 1]).normalized()
        if tang.length < 1e-6:
            tang = Vector((0, 0, 1))

        if prev_u is None:
            u_vec, v_vec, _ = _ortho_frame(tang)
        else:
            # Parallel transport frame to prevent twisting artifacts
            u_vec = (prev_u - tang * prev_u.dot(tang))
            if u_vec.length < 1e-5:
                u_vec, v_vec, _ = _ortho_frame(tang)
            else:
                u_vec.normalize()
                v_vec = tang.cross(u_vec).normalized()
        prev_u = u_vec

        ring_verts = []
        for s in range(sides):
            ang = (2.0 * math.pi * s) / sides
            r_local = rad
            if root_flare and idx <= 2:
                # 5 subtle root buttress lobes near ground contact
                flare_w = max(0.0, 1.0 - idx * 0.45)
                r_local *= (1.0 + flare_w * 0.16 * math.cos(5.0 * ang + 0.4))
            offset = (u_vec * math.cos(ang) + v_vec * math.sin(ang)) * r_local
            vtx = bm.verts.new(pt + offset)
            ring_verts.append(vtx)
        rings.append((ring_verts, arc_len, rad))

    for i in range(len(rings) - 1):
        r0, v0, rad0 = rings[i]
        r1, v1, rad1 = rings[i + 1]
        circ = max(2.0 * math.pi * (rad0 + rad1) * 0.5, 0.15)
        u_repeat = max(1.0, round(circ / 0.45))
        for s in range(sides):
            sn = (s + 1) % sides
            try:
                face = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
                face.smooth = True
                u0 = (s / sides) * u_repeat
                u1 = ((s + 1) / sides) * u_repeat
                for loop, uv in zip(face.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
                    loop[uv_layer].uv = uv
            except ValueError:
                pass

    # Cap base cleanly at root collar and optional tip
    if len(rings) >= 2:
        try:
            f_base = bm.faces.new(list(reversed(rings[0][0])))
            f_base.smooth = False
        except ValueError:
            pass
        if cap_tip:
            try:
                f_tip = bm.faces.new(rings[-1][0])
                f_tip.smooth = True
            except ValueError:
                pass


def generate_tree_skeleton(spec: dict, seed: int):
    """Generate a deterministic multi-level botanical branch skeleton + sub-crown foliar lobe anchors.

    Returns:
      branches: list of dicts {level, points, radii, root_flare}
      lobes: list of dicts {center: Vector, rx, ry, rz, dir: Vector, weight}
    """
    rng = random.Random(seed)
    style = spec["style"]
    h = spec["height"]
    spread = spec["spread"]
    trunk_r = spec["trunk_r"]
    clear_h = spec["clear_h"]

    branches = []
    lobes = []

    def build_curved_seg(p0, direction, length, r0, r1, n_steps, upward=0.0, droop=0.0, wobble=0.14):
        pts = [p0.copy()]
        rads = [r0]
        cur = p0.copy()
        d = direction.normalized()
        step_len = length / n_steps
        for k in range(1, n_steps + 1):
            t = k / n_steps
            d = (d + Vector((rng.uniform(-wobble, wobble),
                             rng.uniform(-wobble, wobble),
                             upward * (1.0 - 0.3 * t) - droop * t))).normalized()
            cur = cur + d * step_len
            pts.append(cur.copy())
            rads.append(r0 * (1.0 - t) + r1 * t)
        return pts, rads, d

    if style == "multi_stem":
        # Serviceberry / clump-form ornamental: 4-5 graceful arching smooth trunks from Z=0!
        n_stems = 4
        for si in range(n_stems):
            az = (2.0 * math.pi * si / n_stems) + rng.uniform(-0.28, 0.28)
            lean = rng.uniform(0.24, 0.42)
            base_off = Vector((math.cos(az) * 0.08, math.sin(az) * 0.08, 0.0))
            stem_dir = Vector((math.cos(az) * lean, math.sin(az) * lean, 1.0)).normalized()
            stem_len = h * rng.uniform(0.76, 0.94)
            pts, rads, tip_d = build_curved_seg(base_off, stem_dir, stem_len,
                                                trunk_r * 0.62, trunk_r * 0.14, 7,
                                                upward=0.12, droop=0.18, wobble=0.12)
            # Root flare on base
            rads[0] *= 1.40
            rads[1] *= 1.12
            branches.append({"level": 0, "points": pts, "radii": rads, "root_flare": True})
            # Secondary twigs along upper 60% of each stem
            for bi in range(5):
                idx = rng.randint(3, len(pts) - 1)
                bp = pts[idx]
                b_az = az + rng.uniform(-1.35, 1.35)
                b_dir = Vector((math.cos(b_az) * 0.85, math.sin(b_az) * 0.85, rng.uniform(0.25, 0.72))).normalized()
                b_len = spread * rng.uniform(0.24, 0.42)
                b_pts, b_rads, _ = build_curved_seg(bp, b_dir, b_len, rads[idx] * 0.65, 0.012, 4,
                                                    upward=0.05, droop=0.14, wobble=0.15)
                branches.append({"level": 1, "points": b_pts, "radii": b_rads, "root_flare": False})
                lobes.append({
                    "center": b_pts[-1] * 0.75 + b_pts[1] * 0.25,
                    "rx": b_len * 0.85, "ry": b_len * 0.85, "rz": b_len * 0.58,
                    "dir": (b_pts[-1] - bp).normalized(), "weight": 1.0,
                })
                # Level 2 shoots
                for sub_i in range(2):
                    sp = b_pts[rng.randint(2, len(b_pts) - 1)]
                    s_az = b_az + rng.uniform(-0.9, 0.9)
                    s_dir = Vector((math.cos(s_az), math.sin(s_az), rng.uniform(0.05, 0.55))).normalized()
                    s_pts, s_rads, _ = build_curved_seg(sp, s_dir, b_len * 0.48, b_rads[-2], 0.008, 3,
                                                        droop=0.12, wobble=0.16)
                    branches.append({"level": 2, "points": s_pts, "radii": s_rads, "root_flare": False})
            # Crown top lobe for this stem
            lobes.append({
                "center": pts[-1] + Vector((0, 0, 0.15)),
                "rx": spread * 0.34, "ry": spread * 0.34, "rz": h * 0.22,
                "dir": Vector((0, 0, 1)), "weight": 1.2,
            })
        return branches, lobes

    if style in ("pine_white", "spruce_norway", "arborvitae"):
        # Conifer excurrent central leader + tiered whorls!
        leader_h = h * (0.94 if style == "arborvitae" else 0.96)
        n_steps = 12
        pts = []
        rads = []
        cx, cy = 0.0, 0.0
        for k in range(n_steps + 1):
            t = k / n_steps
            z = t * leader_h
            cx += rng.uniform(-0.04, 0.04) * (1.0 if style != "arborvitae" else 0.2)
            cy += rng.uniform(-0.04, 0.04) * (1.0 if style != "arborvitae" else 0.2)
            r = trunk_r * ((1.0 - t * 0.92) ** 0.88)
            if k == 0:
                r *= 1.50
            elif k == 1:
                r *= 1.15
            pts.append(Vector((cx, cy, z)))
            rads.append(max(r, 0.015))
        branches.append({"level": 0, "points": pts, "radii": rads, "root_flare": True})

        if style == "pine_white":
            # Distinct horizontal tiered whorls of sweeping branches (classic Eastern White Pine!)
            n_tiers = 8
            for ti in range(n_tiers):
                tf = ti / (n_tiers - 1)  # 0 at bottom tier, 1 near top
                z_tier = clear_h + tf * (h * 0.88 - clear_h)
                # Irregular organic pine profile (widest mid-lower, flat-topped irregular apex)
                tier_rad = (spread * 0.52) * (1.0 - 0.68 * (tf ** 1.35)) * rng.uniform(0.86, 1.16)
                n_boughs = 5 if tf < 0.7 else 4
                az_base = ti * 0.72 + rng.uniform(-0.2, 0.2)
                for bi in range(n_boughs):
                    az = az_base + (2.0 * math.pi * bi / n_boughs) + rng.uniform(-0.25, 0.25)
                    b_len = tier_rad * rng.uniform(0.82, 1.18)
                    # Sweeping gently outward, slight dip mid-branch then upturned plume tip!
                    b_dir = Vector((math.cos(az), math.sin(az), -0.08 + 0.30 * tf)).normalized()
                    bp = Vector((cx * tf, cy * tf, z_tier))
                    r_base = max(trunk_r * (1.0 - tf * 0.65) * 0.34, 0.025)
                    b_pts, b_rads, _ = build_curved_seg(bp, b_dir, b_len, r_base, 0.014, 5,
                                                        upward=0.14, droop=0.05, wobble=0.10)
                    branches.append({"level": 1, "points": b_pts, "radii": b_rads, "root_flare": False})
                    # Plume clusters along outer 65% of each horizontal bough
                    for pf in (0.55, 0.92):
                        p_idx = min(len(b_pts) - 1, max(1, int(pf * (len(b_pts) - 1))))
                        lobes.append({
                            "center": b_pts[p_idx] + Vector((0, 0, 0.18)),
                            "rx": b_len * 0.44, "ry": b_len * 0.44, "rz": b_len * 0.24,
                            "dir": Vector((math.cos(az), math.sin(az), 0.35)).normalized(),
                            "weight": 1.0 - 0.25 * tf,
                        })
                    # Secondary sub-boughs
                    for side in (-1, 1):
                        sp = b_pts[2]
                        s_az = az + side * rng.uniform(0.45, 0.72)
                        s_dir = Vector((math.cos(s_az), math.sin(s_az), 0.10)).normalized()
                        s_pts, s_rads, _ = build_curved_seg(sp, s_dir, b_len * 0.50, b_rads[2] * 0.7, 0.010, 3,
                                                            upward=0.12, wobble=0.10)
                        branches.append({"level": 2, "points": s_pts, "radii": s_rads, "root_flare": False})
            # Crown top plume
            lobes.append({"center": Vector((cx, cy, h * 0.94)),
                          "rx": spread * 0.24, "ry": spread * 0.24, "rz": h * 0.10,
                          "dir": Vector((0, 0, 1)), "weight": 0.9})

        elif style == "spruce_norway":
            # Dense sweeping pyramidal whorls down near ground with seamless conical spire apex!
            n_tiers = 15
            for ti in range(n_tiers):
                tf = ti / (n_tiers - 1)
                z_tier = clear_h + tf * (h * 0.94 - clear_h)
                tier_rad = (spread * 0.52) * ((1.0 - tf * 0.91) ** 0.96) * rng.uniform(0.92, 1.08)
                n_boughs = 6 if tf < 0.72 else 5
                az_base = ti * 0.58
                for bi in range(n_boughs):
                    az = az_base + (2.0 * math.pi * bi / n_boughs) + rng.uniform(-0.18, 0.18)
                    b_len = max(0.38, tier_rad * rng.uniform(0.88, 1.12))
                    z_slope = -0.34 * (1.0 - tf) + 0.45 * tf
                    b_dir = Vector((math.cos(az), math.sin(az), z_slope)).normalized()
                    bp = Vector((cx * tf, cy * tf, z_tier))
                    r_base = max(trunk_r * (1.0 - tf * 0.72) * 0.28, 0.016)
                    b_pts, b_rads, _ = build_curved_seg(bp, b_dir, b_len, r_base, 0.009, 4,
                                                        upward=0.16, droop=0.05, wobble=0.06)
                    branches.append({"level": 1, "points": b_pts, "radii": b_rads, "root_flare": False})
                    for pf in (0.45, 0.88):
                        p_idx = min(len(b_pts) - 1, max(1, int(pf * (len(b_pts) - 1))))
                        lobes.append({
                            "center": b_pts[p_idx] - Vector((0, 0, 0.14 * (1.0 - tf))),
                            "rx": max(0.42, b_len * 0.52), "ry": max(0.42, b_len * 0.52),
                            "rz": max(0.38, b_len * 0.36 + 0.18),
                            "dir": Vector((math.cos(az), math.sin(az), -0.20 + 0.65 * tf)).normalized(),
                            "weight": 1.1 - 0.30 * tf,
                        })
                    if tf < 0.80:
                        for side in (-1, 1):
                            sp = b_pts[2]
                            s_az = az + side * 0.58
                            s_dir = Vector((math.cos(s_az), math.sin(s_az), -0.35)).normalized()
                            s_pts, s_rads, _ = build_curved_seg(sp, s_dir, b_len * 0.40, b_rads[2] * 0.65, 0.008, 3,
                                                                droop=0.16, wobble=0.07)
                            for pt in s_pts:
                                if pt.z < clear_h * 0.80:
                                    pt.z = clear_h * 0.80
                            branches.append({"level": 2, "points": s_pts, "radii": s_rads, "root_flare": False})
            # Seamless conical spire tip
            lobes.append({"center": Vector((cx, cy, h * 0.94)),
                          "rx": spread * 0.11, "ry": spread * 0.11, "rz": h * 0.09,
                          "dir": Vector((0, 0, 1)), "weight": 0.85})

        else:  # arborvitae
            # Narrow dense lush columnar/pyramidal evergreen
            n_tiers = 11
            for ti in range(n_tiers):
                tf = ti / (n_tiers - 1)
                z_tier = clear_h + tf * (h * 0.92 - clear_h)
                # Tapered cigar / slender pyramid silhouette
                env = math.sin(max(0.08, tf) * math.pi * 0.86) ** 0.45 * (1.0 - 0.55 * (tf ** 1.6))
                tier_rad = max(0.28, (spread * 0.52) * env)
                n_boughs = 5 if tf < 0.8 else 3
                for bi in range(n_boughs):
                    az = ti * 0.8 + (2.0 * math.pi * bi / n_boughs) + rng.uniform(-0.2, 0.2)
                    b_dir = Vector((math.cos(az) * 0.75, math.sin(az) * 0.75, 0.66)).normalized()
                    bp = Vector((0, 0, z_tier))
                    b_pts, b_rads, _ = build_curved_seg(bp, b_dir, tier_rad * 0.85, trunk_r * 0.25, 0.009, 3,
                                                        upward=0.28, wobble=0.08)
                    branches.append({"level": 1, "points": b_pts, "radii": b_rads, "root_flare": False})
                    lobes.append({
                        "center": b_pts[-1] * 0.72 + bp * 0.28,
                        "rx": max(0.32, tier_rad * 0.68), "ry": max(0.32, tier_rad * 0.68),
                        "rz": h * 0.11,
                        "dir": Vector((math.cos(az) * 0.6, math.sin(az) * 0.6, 0.8)).normalized(),
                        "weight": 0.95 - 0.3 * tf,
                    })
            lobes.append({"center": Vector((0, 0, h * 0.95)),
                          "rx": spread * 0.18, "ry": spread * 0.18, "rz": h * 0.10,
                          "dir": Vector((0, 0, 1)), "weight": 0.6})
        return branches, lobes

    # --- DECIDUOUS BROADLEAF / MALL / ORNAMENTAL TREES ---
    # 1. Main Trunk from Z=0 to crown fork (with natural organic lean/curve and buttressed root flare)
    trunk_top_h = clear_h + (h - clear_h) * (0.28 if style in ("oak", "sycamore", "maple") else
                                             0.22 if style in ("elm", "honeylocust") else
                                             0.68 if style == "ginkgo" else 0.18)
    trunk_steps = 8
    t_pts = [Vector((0.0, 0.0, 0.0))]
    t_rads = [trunk_r * 1.38]
    cur = Vector((0.0, 0.0, 0.0))
    lean_ang = rng.uniform(0, 2.0 * math.pi)
    lean_mag = 0.035 if style != "redbud" else 0.14
    d_cur = Vector((math.cos(lean_ang) * lean_mag, math.sin(lean_ang) * lean_mag, 1.0)).normalized()
    for k in range(1, trunk_steps + 1):
        t = k / trunk_steps
        wob = 0.055 if style != "redbud" else 0.14
        d_cur = (d_cur + Vector((rng.uniform(-wob, wob), rng.uniform(-wob, wob), 0.18))).normalized()
        cur = cur + d_cur * (trunk_top_h / trunk_steps)
        # Smooth realistic root flare decay over lower 22% of trunk
        flare = 1.0 + 0.38 * math.exp(-t * 10.0)
        r = trunk_r * (1.0 - 0.38 * t) * flare
        t_pts.append(cur.copy())
        t_rads.append(max(r, trunk_r * 0.25))
    branches.append({"level": 0, "points": t_pts, "radii": t_rads, "root_flare": True})

    # 2. Primary Scaffold Boughs (species-distinct architectural geometry!)
    if style == "elm":
        # Classic American Elm: high-arching vase-shaped bifurcating limbs
        n_prim = 7
        pitch_range = (0.34, 0.56)  # steep upward rise!
        upward_f, droop_f = 0.06, 0.26
    elif style == "honeylocust":
        # Open spreading flat-topped/umbrella mall tree
        n_prim = 7
        pitch_range = (0.55, 0.92)
        upward_f, droop_f = 0.04, 0.14
    elif style == "ginkgo":
        # Tiered ascending branches along a strong central axis (golden-angle balanced silhouette!)
        n_prim = 12
        pitch_range = (0.48, 0.80)
        upward_f, droop_f = 0.20, 0.03
    elif style == "sycamore":
        # Massive bold irregular spreading scaffold limbs
        n_prim = 8
        pitch_range = (0.48, 0.96)
        upward_f, droop_f = 0.08, 0.10
    elif style in ("crabapple", "redbud"):
        # Low-branching spreading ornamental dome / umbrella
        n_prim = 6
        pitch_range = (0.62, 1.08)
        upward_f, droop_f = 0.05, 0.16
    elif style == "maple":
        # Symmetrical oval-domed dense crown
        n_prim = 8
        pitch_range = (0.42, 0.82)
        upward_f, droop_f = 0.14, 0.08
    else:  # oak
        # Stout wide-spreading stately scaffold limbs
        n_prim = 8
        pitch_range = (0.50, 0.95)
        upward_f, droop_f = 0.08, 0.12

    crown_h = h - clear_h
    crown_r = spread * 0.5

    for pi in range(n_prim):
        # Distribute primary boughs cleanly around azimuth (golden-angle for tiered Ginkgo!)
        if style == "ginkgo":
            az = pi * 2.39996 + rng.uniform(-0.18, 0.18)
        else:
            az = (2.0 * math.pi * pi / n_prim) + rng.uniform(-0.24, 0.24)
        attach_frac = rng.uniform(0.55, 0.98) if style != "ginkgo" else (0.30 + 0.68 * (pi / max(n_prim - 1, 1)))
        a_idx = min(len(t_pts) - 1, max(2, int(attach_frac * (len(t_pts) - 1))))
        p_base = t_pts[a_idx]
        r_base = t_rads[a_idx] * rng.uniform(0.52, 0.72)

        # Higher limbs angle steeper upward; lower limbs spread wider
        elev_t = (a_idx - 2) / max(len(t_pts) - 3, 1)
        polar = rng.uniform(*pitch_range) * (1.12 - 0.34 * elev_t)
        if style == "ginkgo":
            b_len = crown_r * (1.05 - 0.45 * elev_t) * rng.uniform(0.85, 1.15)
        else:
            b_len = max(crown_r, crown_h * 0.65) * rng.uniform(0.68, 0.98)

        b_dir = Vector((math.sin(polar) * math.cos(az),
                        math.sin(polar) * math.sin(az),
                        math.cos(polar))).normalized()
        wob = 0.18 if style in ("sycamore", "oak", "redbud") else 0.12
        b_pts, b_rads, _ = build_curved_seg(p_base, b_dir, b_len, r_base, r_base * 0.24, 6,
                                            upward=upward_f, droop=droop_f, wobble=wob)
        # Keep limbs comfortably within target height & clearance
        for pt in b_pts[1:]:
            if pt.z > h * 0.92:
                pt.z = h * 0.92 - rng.uniform(0.1, 0.5)
            if pt.z < clear_h * 0.85:
                pt.z = clear_h * 0.85
        branches.append({"level": 1, "points": b_pts, "radii": b_rads, "root_flare": False})

        # 3. Secondary Limbs (Level 2) + Tertiary Twigs (Level 3) + Bough-Anchored Foliar Lobes!
        n_sec = 3 if style not in ("crabapple", "redbud") else 3
        for si in range(n_sec):
            s_idx = min(len(b_pts) - 1, max(2, int((0.42 + 0.26 * si) * (len(b_pts) - 1))))
            sp = b_pts[s_idx]
            s_az = az + ((si - 1) * 0.65) + rng.uniform(-0.35, 0.35)
            s_z = rng.uniform(0.15, 0.72) if style != "elm" else rng.uniform(-0.08, 0.42)
            s_dir = Vector((math.cos(s_az), math.sin(s_az), s_z)).normalized()
            s_len = b_len * rng.uniform(0.38, 0.58)
            sr0 = max(b_rads[s_idx] * 0.68, 0.025)
            s_pts, s_rads, _ = build_curved_seg(sp, s_dir, s_len, sr0, max(sr0 * 0.25, 0.012), 4,
                                                upward=0.06, droop=0.14 if style == "elm" else 0.08, wobble=0.16)
            for pt in s_pts[1:]:
                pt.z = min(pt.z, h * 0.95)
                pt.z = max(pt.z, clear_h * 0.82)
            branches.append({"level": 2, "points": s_pts, "radii": s_rads, "root_flare": False})

            # Anchor an organic sub-crown foliar lobe at each secondary limb!
            lobe_c = s_pts[-1] * 0.70 + s_pts[1] * 0.30
            lobe_r = s_len * (0.86 if style != "honeylocust" else 0.94)
            lobe_rz = lobe_r * (0.56 if style in ("honeylocust", "redbud") else 0.76)
            lobes.append({
                "center": lobe_c,
                "rx": lobe_r, "ry": lobe_r, "rz": lobe_rz,
                "dir": (s_pts[-1] - sp).normalized(),
                "weight": 1.0,
            })

            # Tertiary twigs (rendered in LOD0 for macro branchlet realism!)
            for ti in range(2):
                tp = s_pts[rng.randint(2, len(s_pts) - 1)]
                t_az = s_az + (1 if ti == 0 else -1) * rng.uniform(0.4, 0.95)
                t_dir = Vector((math.cos(t_az), math.sin(t_az), rng.uniform(0.05, 0.65))).normalized()
                t_pts_l3, t_rads_l3, _ = build_curved_seg(tp, t_dir, s_len * 0.44, max(s_rads[-2], 0.015), 0.008, 3,
                                                          droop=0.10, wobble=0.18)
                branches.append({"level": 3, "points": t_pts_l3, "radii": t_rads_l3, "root_flare": False})

        # Primary bough terminal lobe
        lobes.append({
            "center": b_pts[-1],
            "rx": b_len * 0.48, "ry": b_len * 0.48,
            "rz": b_len * (0.32 if style in ("honeylocust", "redbud") else 0.44),
            "dir": (b_pts[-1] - p_base).normalized(),
            "weight": 1.15,
        })

    # Add upper-central crown dome leader & 2-3 high crown lobes so the top silhouette is full & organic (never hollow!)
    apex_base = t_pts[-1]
    for ai in range(3):
        a_az = (2.0 * math.pi * ai / 3.0) + rng.uniform(-0.4, 0.4)
        a_dir = Vector((math.cos(a_az) * 0.35, math.sin(a_az) * 0.35, 0.94)).normalized()
        a_len = max(1.2, (h * 0.88 - apex_base.z) * rng.uniform(0.80, 1.05))
        a_pts, a_rads, _ = build_curved_seg(apex_base, a_dir, a_len, t_rads[-1] * 0.62, 0.025, 5,
                                            upward=0.12, wobble=0.15)
        branches.append({"level": 1, "points": a_pts, "radii": a_rads, "root_flare": False})
        lobes.append({
            "center": a_pts[-1],
            "rx": crown_r * 0.56, "ry": crown_r * 0.56, "rz": crown_h * 0.28,
            "dir": Vector((0, 0, 1)),
            "weight": 1.35,
        })

    return branches, lobes


def _add_sprig_card(bm, uv_layer, custom_normals_list, center: Vector, direction: Vector,
                    width: float, length: float, roll: float, out_vec: Vector,
                    card_mode: str = "cupped4", bend: float = 0.22):
    """Add a curved 3D botanical sprig card (never a flat paper square!) and record outward-blended normals.

    card_mode:
      - 'cupped4': 2x2 arched & V-cupped 4-face botanical sprig (used for LOD0 and LOD1!)
      - 'folded2': 2-face V-folded sprig along central twig spine (used for LOD2 — readable from every angle!)
    """
    fwd = direction.normalized()
    u_ax, v_ax, _ = _ortho_frame(fwd)
    # Apply roll around growth axis
    cr, sr = math.cos(roll), math.sin(roll)
    right = u_ax * cr + v_ax * sr
    up = -u_ax * sr + v_ax * cr
    hw = width * 0.5

    # Local 3D coordinates -> world position
    def pt(s, t):
        # s in [-1..1] across width, t in [0..1] along twig length
        arch = -bend * length * (t * t)        # graceful natural droop along sprig
        cup = 0.14 * width * (abs(s) ** 1.4)   # gentle V-cupping across sprig width
        return center + right * (s * hw) + fwd * (t * length) + up * (arch + cup)

    # Blend 68% outward sub-crown shading normal + 32% natural card up-normal for soft volumetric sunlight wrap!
    blended_n = (out_vec.normalized() * 0.68 + up * 0.32 + Vector((0, 0, 0.22))).normalized()

    if card_mode == "cupped4":
        # 3x3 vertex grid -> 4 smooth curved quads
        grid = []
        uvs = []
        for j, t in enumerate((0.0, 0.50, 1.0)):
            row = []
            for i, s in enumerate((-1.0, 0.0, 1.0)):
                row.append(bm.verts.new(pt(s, t)))
            grid.append(row)
        uv_s = (0.0, 0.5, 1.0)
        uv_t = (0.0, 0.5, 1.0)
        for j in range(2):
            for i in range(2):
                v00, v10 = grid[j][i], grid[j][i + 1]
                v11, v01 = grid[j + 1][i + 1], grid[j + 1][i]
                f = bm.faces.new((v00, v10, v11, v01))
                f.smooth = True
                for loop, (ui, vi) in zip(f.loops, ((uv_s[i], uv_t[j]), (uv_s[i + 1], uv_t[j]),
                                                    (uv_s[i + 1], uv_t[j + 1]), (uv_s[i], uv_t[j + 1]))):
                    loop[uv_layer].uv = (ui, vi)
                    custom_normals_list.append(blended_n)
    else:
        # 2-face V-folded sprig (3 columns x 2 rows = 2 quads meeting along central twig)
        v00, v10, v20 = bm.verts.new(pt(-1.0, 0.0)), bm.verts.new(pt(0.0, 0.0)), bm.verts.new(pt(1.0, 0.0))
        v01, v11, v21 = bm.verts.new(pt(-1.0, 1.0)), bm.verts.new(pt(0.0, 1.0)), bm.verts.new(pt(1.0, 1.0))
        for verts, u_pair in (((v00, v10, v11, v01), (0.0, 0.5)), ((v10, v20, v21, v11), (0.5, 1.0))):
            f = bm.faces.new(verts)
            f.smooth = True
            for loop, uv in zip(f.loops, ((u_pair[0], 0.0), (u_pair[1], 0.0), (u_pair[1], 1.0), (u_pair[0], 1.0))):
                loop[uv_layer].uv = uv
                custom_normals_list.append(blended_n)


def build_tree_lod(name: str, spec: dict, branches: list, lobes: list,
                   lod: str, bark_mat, foliage_mat, seed: int):
    """Build one strict-budget LOD mesh pair (Bark + Foliage) for a tree species."""
    rng = random.Random(seed + (0 if lod == "LOD0" else 1000 if lod == "LOD1" else 2000))

    # 1. Build Bark Skeleton Mesh for this LOD
    bm_bark = bmesh.new()
    uv_b = bm_bark.loops.layers.uv.new("UVMap")
    if lod == "LOD0":
        max_lvl = 3
        side_map = {0: 14, 1: 9, 2: 6, 3: 5}
        target_total = spec.get("lod0_target", 33500)
        card_mode = "cupped4"
        faces_per_card = 4
        card_scale = spec["sprig_size"] * 0.92
    elif lod == "LOD1":
        max_lvl = 2
        side_map = {0: 10, 1: 7, 2: 5}
        target_total = spec.get("lod1_target", 10200)
        card_mode = "cupped4"
        faces_per_card = 4
        card_scale = spec["sprig_size"] * 1.42
    else:  # LOD2
        max_lvl = 1
        side_map = {0: 7, 1: 5}
        target_total = spec.get("lod2_target", 2050)
        card_mode = "folded2"
        faces_per_card = 2
        card_scale = spec["sprig_size"] * 1.92

    for br in branches:
        lvl = br["level"]
        if lvl > max_lvl:
            continue
        pts = br["points"]
        rads = br["radii"]
        # Simplify intermediate rings for LOD2 to keep bark lean
        if lod == "LOD2" and len(pts) > 4:
            pts = [pts[0], pts[len(pts) // 3], pts[(2 * len(pts)) // 3], pts[-1]]
            rads = [rads[0], rads[len(rads) // 3], rads[(2 * len(rads)) // 3], rads[-1]]
        _add_branch_tube(bm_bark, uv_b, pts, rads, side_map[lvl], root_flare=br["root_flare"])

    bark_faces = len(bm_bark.faces)
    me_bark = bpy.data.meshes.new(f"{name}_{lod}_BarkMesh")
    bm_bark.to_mesh(me_bark)
    bm_bark.free()
    me_bark.materials.append(bark_mat)
    obj_bark = bpy.data.objects.new(f"{name}_{lod}_Trunk", me_bark)

    # 2. Compute exact foliage sprig count to hit strict LOD budget sweet spot!
    foliage_face_budget = max(800, target_total - bark_faces)
    n_cards = max(200, foliage_face_budget // faces_per_card)

    bm_fol = bmesh.new()
    uv_f = bm_fol.loops.layers.uv.new("UVMap")
    loop_normals = []

    # Compute overall crown center for broad outward shading wrap
    crown_center = sum((l["center"] for l in lobes), Vector((0, 0, 0))) / max(len(lobes), 1)
    weights = [l["weight"] for l in lobes]
    tot_w = sum(weights)
    style = spec["style"]
    is_conifer = style in ("pine_white", "spruce_norway", "arborvitae")

    # Allocate cards proportionally across sub-crown foliar lobes
    cards_placed = 0
    for li, lobe in enumerate(lobes):
        if li == len(lobes) - 1:
            cnt = max(1, n_cards - cards_placed)
        else:
            cnt = max(1, int(round(n_cards * (lobe["weight"] / tot_w))))
        cards_placed += cnt

        lc = lobe["center"]
        rx, ry, rz = lobe["rx"], lobe["ry"], lobe["rz"]

        for ci in range(cnt):
            # 28% interior volumetric shadow-filler sprigs + 72% lush outer sunlit canopy shell!
            is_inner = (ci % 7 < 2)
            # Uniform direction on unit sphere
            u_rand = rng.uniform(-1.0, 1.0)
            theta = rng.uniform(0.0, 2.0 * math.pi)
            sin_t = math.sqrt(max(0.0, 1.0 - u_rand * u_rand))
            unit_dir = Vector((sin_t * math.cos(theta), sin_t * math.sin(theta), u_rand))

            if is_inner:
                r_frac = rng.uniform(0.10, 0.58)
            else:
                r_frac = rng.uniform(0.58, 1.02)

            pos = lc + Vector((unit_dir.x * rx * r_frac,
                               unit_dir.y * ry * r_frac,
                               unit_dir.z * rz * r_frac))
            # Prevent foliage cards from dipping below pedestrian clearance (except ground-sweeping conifers)
            min_fol_z = spec["clear_h"] * (0.68 if not is_conifer else 0.50)
            if pos.z < min_fol_z:
                pos.z = min_fol_z + rng.uniform(0.0, 0.35)

            # Outward vector combining local sub-crown lobe & overall crown dome
            out_local = (pos - lc)
            if out_local.length < 1e-4:
                out_local = unit_dir
            else:
                out_local.normalize()
            out_global = (pos - crown_center)
            out_global = out_global.normalized() if out_global.length > 1e-4 else Vector((0, 0, 1))
            out_vec = (out_local * 0.55 + out_global * 0.45).normalized()

            # Growth direction of the sprig card
            if style == "spruce_norway":
                # Sweeping outward & gracefully drooping downward!
                grow_d = (Vector((out_global.x, out_global.y, 0.0)).normalized() * 0.85
                          + Vector((0, 0, rng.uniform(-0.55, -0.05)))).normalized()
                roll = rng.uniform(-0.55, 0.55)
            elif style == "pine_white":
                # Horizontal plumed tiers fanning slightly upward
                grow_d = (Vector((out_local.x, out_local.y, 0.0)).normalized() * 0.85
                          + Vector((0, 0, rng.uniform(0.05, 0.45)))).normalized()
                roll = rng.uniform(-0.65, 0.65)
            elif style == "arborvitae":
                # Vertical upward-fanning flat cypress sprays!
                grow_d = (out_global * 0.42 + Vector((0, 0, 0.90))
                          + Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), 0.0))).normalized()
                roll = rng.uniform(-1.0, 1.0)
            elif style == "elm":
                # Slightly weeping outer tips
                grow_d = (out_vec + Vector((rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), rng.uniform(-0.30, 0.15)))).normalized()
                roll = rng.uniform(0, 2.0 * math.pi)
            else:
                # Natural radiating broadleaf twigs with organic tilt variation
                grow_d = (out_vec + Vector((rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45), rng.uniform(-0.15, 0.35)))).normalized()
                roll = rng.uniform(0, 2.0 * math.pi)

            sc = card_scale * rng.uniform(0.78, 1.24) * (1.15 if is_inner else 1.0)
            # Anchor sprig slightly back along growth direction so twig attaches visually inside lobe
            anchor = pos - grow_d * (sc * 0.35)
            _add_sprig_card(bm_fol, uv_f, loop_normals, anchor, grow_d,
                            width=sc * 0.95, length=sc * 1.08, roll=roll,
                            out_vec=out_vec, card_mode=card_mode,
                            bend=0.20 if not is_conifer else 0.16)

    me_fol = bpy.data.meshes.new(f"{name}_{lod}_FoliageMesh")
    bm_fol.to_mesh(me_fol)
    bm_fol.free()
    me_fol.materials.append(foliage_mat)
    # Apply smooth outward-blended botanical normals (eliminates flat-card faceting!)
    if len(loop_normals) == len(me_fol.loops):
        me_fol.normals_split_custom_set([tuple(n) for n in loop_normals])
    obj_fol = bpy.data.objects.new(f"{name}_{lod}_Canopy", me_fol)

    return [obj_bark, obj_fol]


# =============================================================================
# 4. SHRUBS, HEDGES, BIOSWALE PLANTINGS & URBAN TREE BASE DETAILS
# =============================================================================

def build_shrub(name: str, style: str, dims: tuple, bark_mat, foliage_mat, seed: int, n_cards: int = 480):
    """Build a dense, realistic woody-stemmed shrub or manicured Boxwood hedge."""
    rng = random.Random(seed)
    dx, dy, dz = dims
    bm_wood = bmesh.new()
    uv_w = bm_wood.loops.layers.uv.new("UVMap")

    # Internal woody multi-stem framework anchored at Z=0
    n_stems = 10 if style == "boxwood_hedge" else 8
    for i in range(n_stems):
        if style == "boxwood_hedge":
            bx = rng.uniform(-dx * 0.38, dx * 0.38)
            by = rng.uniform(-dy * 0.28, dy * 0.28)
            p0 = Vector((bx, by, 0.0))
            p1 = Vector((bx + rng.uniform(-0.10, 0.10), by + rng.uniform(-0.08, 0.08), dz * 0.45))
            p2 = Vector((bx + rng.uniform(-0.16, 0.16), by + rng.uniform(-0.12, 0.12), dz * 0.80))
        else:
            az = (2.0 * math.pi * i / n_stems) + rng.uniform(-0.3, 0.3)
            p0 = Vector((math.cos(az) * 0.06, math.sin(az) * 0.06, 0.0))
            p1 = Vector((math.cos(az) * dx * 0.22, math.sin(az) * dy * 0.22, dz * 0.42))
            p2 = Vector((math.cos(az) * dx * 0.38, math.sin(az) * dy * 0.38, dz * rng.uniform(0.68, 0.86)))
        _add_branch_tube(bm_wood, uv_w, [p0, p1, p2], [0.022, 0.015, 0.008], sides=5)

    me_wood = bpy.data.meshes.new(f"{name}_WoodMesh")
    bm_wood.to_mesh(me_wood); bm_wood.free()
    me_wood.materials.append(bark_mat)
    obj_wood = bpy.data.objects.new(f"{name}_Stems", me_wood)

    bm_fol = bmesh.new()
    uv_f = bm_fol.loops.layers.uv.new("UVMap")
    loop_normals = []
    center = Vector((0.0, 0.0, dz * 0.46))

    for ci in range(n_cards):
        is_inner = (ci % 5 == 0)
        if style == "boxwood_hedge":
            # Soft rounded-box manicured hedge profile (tiles seamlessly along X!)
            if is_inner:
                px = rng.uniform(-dx * 0.36, dx * 0.36)
                py = rng.uniform(-dy * 0.32, dy * 0.32)
                pz = rng.uniform(0.10, dz * 0.82)
                out_v = Vector((px * 0.5, py, pz - dz * 0.45))
            else:
                # Sample around the 5 exposed faces (top, +Y, -Y, +X, -X) with organic wobble
                face_pick = rng.random()
                if face_pick < 0.32:  # top
                    px = rng.uniform(-dx * 0.46, dx * 0.46)
                    py = rng.uniform(-dy * 0.44, dy * 0.44)
                    pz = dz * rng.uniform(0.82, 0.96)
                    out_v = Vector((0, 0, 1))
                elif face_pick < 0.78:  # front/back long sides
                    side = 1 if rng.random() < 0.5 else -1
                    px = rng.uniform(-dx * 0.46, dx * 0.46)
                    py = side * dy * rng.uniform(0.36, 0.47)
                    pz = rng.uniform(0.08, dz * 0.88)
                    out_v = Vector((0, side, 0.25))
                else:  # left/right ends
                    side = 1 if rng.random() < 0.5 else -1
                    px = side * dx * rng.uniform(0.38, 0.48)
                    py = rng.uniform(-dy * 0.42, dy * 0.42)
                    pz = rng.uniform(0.08, dz * 0.88)
                    out_v = Vector((side, 0, 0.25))
            pos = Vector((px, py, pz))
            out_v = out_v.normalized() if out_v.length > 1e-4 else Vector((0, 0, 1))
            sc = rng.uniform(0.24, 0.36)
            grow_d = (out_v + Vector((rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(0.0, 0.45)))).normalized()
        else:
            # Organic multi-mound shrub silhouette
            u_r = rng.uniform(-0.35, 1.0)
            th = rng.uniform(0.0, 2.0 * math.pi)
            st = math.sqrt(max(0.0, 1.0 - u_r * u_r))
            udir = Vector((st * math.cos(th), st * math.sin(th), u_r))
            # Subtle 3-lobe angular asymmetry so it's never a uniform sphere
            lobe_mod = 1.0 + 0.14 * math.sin(3.0 * th + seed) + 0.08 * math.cos(5.0 * th)
            rf = rng.uniform(0.18, 0.58) if is_inner else rng.uniform(0.58, 0.96)
            pos = Vector((
                udir.x * (dx * 0.46) * rf * lobe_mod,
                udir.y * (dy * 0.46) * rf * lobe_mod,
                max(0.08, dz * 0.42 + udir.z * (dz * 0.48) * rf),
            ))
            out_v = (pos - center).normalized() if (pos - center).length > 1e-4 else Vector((0, 0, 1))
            sc = rng.uniform(0.34, 0.54) * (dx / 1.4)
            grow_d = (out_v + Vector((rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45), rng.uniform(0.05, 0.40)))).normalized()

        _add_sprig_card(bm_fol, uv_f, loop_normals, pos - grow_d * (sc * 0.35), grow_d,
                        width=sc * 0.92, length=sc * 1.05, roll=rng.uniform(0, 6.28),
                        out_vec=out_v, card_mode="cupped4", bend=0.20)

    me_fol = bpy.data.meshes.new(f"{name}_FoliageMesh")
    bm_fol.to_mesh(me_fol); bm_fol.free()
    me_fol.materials.append(foliage_mat)
    if len(loop_normals) == len(me_fol.loops):
        me_fol.normals_split_custom_set([tuple(n) for n in loop_normals])
    obj_fol = bpy.data.objects.new(f"{name}_Canopy", me_fol)
    return [obj_wood, obj_fol]


def build_bioswale_clump(name: str, kind: str, foliage_mat, seed: int):
    """Build lush arching rain-garden ornamental grasses, native flowering perennials, or CC0 woodland ferns."""
    rng = random.Random(seed)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    loop_normals = []

    if kind == "fern_cc0":
        # 26 gracefully arching 3D curved fern fronds mapped cleanly to the 5 real CC0 scanned fern_02 fronds!
        # UV boxes for the 5 crisp fronds in fern_02_alpha_1k.png (verified via visual inspection):
        frond_uvs = [
            (0.07, 0.25, 0.04, 0.91),
            (0.28, 0.48, 0.23, 0.98),
            (0.49, 0.68, 0.50, 0.99),
            (0.49, 0.68, 0.02, 0.50),
            (0.70, 0.87, 0.09, 0.91),
        ]
        n_fronds = 26
        n_segs = 8
        for fi in range(n_fronds):
            ring_layer = 0 if fi < 8 else (1 if fi < 18 else 2)  # inner upright, mid arching, outer low spreading
            az = (2.0 * math.pi * fi / (8 if ring_layer == 0 else 10)) + rng.uniform(-0.22, 0.22)
            fl = rng.uniform(0.55, 0.72) * (0.85 if ring_layer == 0 else 1.05 if ring_layer == 1 else 1.15)
            fw = fl * rng.uniform(0.24, 0.32)
            pitch0 = rng.uniform(1.05, 1.30) if ring_layer == 0 else (rng.uniform(0.68, 0.95) if ring_layer == 1 else rng.uniform(0.42, 0.68))
            droop_amt = rng.uniform(0.55, 0.85) if ring_layer == 0 else rng.uniform(0.95, 1.35)
            u0, u1, v0, v1 = frond_uvs[fi % len(frond_uvs)]
            rad_dir = Vector((math.cos(az), math.sin(az), 0.0))
            side_dir = Vector((-math.sin(az), math.cos(az), 0.0))
            base = rad_dir * rng.uniform(0.01, 0.06)

            rows = []
            cur = base.copy()
            for si in range(n_segs + 1):
                t = si / n_segs
                ang = pitch0 - droop_amt * (t ** 1.45)
                if si > 0:
                    step = Vector((rad_dir.x * math.cos(ang), rad_dir.y * math.cos(ang), math.sin(ang))) * (fl / n_segs)
                    cur = cur + step
                if cur.z < 0.02 and si > 0:
                    cur.z = 0.02
                w_here = fw * 0.5
                v_l = bm.verts.new(cur - side_dir * w_here + Vector((0, 0, 0.012)))
                v_m = bm.verts.new(cur)
                v_r = bm.verts.new(cur + side_dir * w_here + Vector((0, 0, 0.012)))
                rows.append((v_l, v_m, v_r, t))

            for si in range(n_segs):
                a0, a1, a2, t0 = rows[si]
                b0, b1, b2, t1 = rows[si + 1]
                vt0 = v0 + (v1 - v0) * t0
                vt1 = v0 + (v1 - v0) * t1
                um = (u0 + u1) * 0.5
                up_n = Vector((rad_dir.x * 0.35, rad_dir.y * 0.35, 0.94)).normalized()
                for verts, (ua, ub) in (((a0, a1, b1, b0), (u0, um)), ((a1, a2, b2, b1), (um, u1))):
                    f = bm.faces.new(verts)
                    f.smooth = True
                    for loop, uvc in zip(f.loops, ((ua, vt0), (ub, vt0), (ub, vt1), (ua, vt1))):
                        loop[uv].uv = uvc
                        loop_normals.append(up_n)

    elif kind == "sedge_cc0":
        # Low dense blue-green sedge tuft mapped strictly to clean bottom grass tuft islands (zero stray edge blades!)
        tuft_uvs = [
            (0.20, 0.45, 0.145, 0.245),
            (0.59, 0.80, 0.145, 0.240),
            (0.25, 0.46, 0.012, 0.118),
            (0.58, 0.78, 0.012, 0.118),
        ]
        # 42 crossed/curved radial tuft fans + 3D arched individual sedge blades
        for ti in range(42):
            az = (2.0 * math.pi * ti / 14.0) + rng.uniform(-0.25, 0.25)
            ring = ti // 14
            r_off = rng.uniform(0.0, 0.14) if ring == 0 else rng.uniform(0.08, 0.22)
            base = Vector((math.cos(az) * r_off, math.sin(az) * r_off, 0.0))
            u0, u1, v0, v1 = tuft_uvs[ti % len(tuft_uvs)]
            w = rng.uniform(0.26, 0.38)
            h_t = rng.uniform(0.32, 0.48) * (1.0 if ring < 2 else 0.82)
            lean = rng.uniform(0.10, 0.26)
            tan_dir = Vector((-math.sin(az), math.cos(az), 0.0))
            out_dir = Vector((math.cos(az), math.sin(az), 0.0))
            # 3x3 curved tuft sheet
            grid = []
            for j, tv in enumerate((0.0, 0.5, 1.0)):
                row = []
                for i, sv in enumerate((-1.0, 0.0, 1.0)):
                    p = (base + tan_dir * (sv * w * 0.5)
                         + out_dir * (lean * (tv ** 1.5) + abs(sv) * 0.04)
                         + Vector((0, 0, h_t * tv)))
                    row.append(bm.verts.new(p))
                grid.append(row)
            n_out = (out_dir * 0.45 + Vector((0, 0, 0.90))).normalized()
            for j in range(2):
                for i in range(2):
                    f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
                    f.smooth = True
                    us = (u0 + (u1 - u0) * (i * 0.5), u0 + (u1 - u0) * ((i + 1) * 0.5))
                    vs = (v0 + (v1 - v0) * (j * 0.5), v0 + (v1 - v0) * ((j + 1) * 0.5))
                    for loop, uvc in zip(f.loops, ((us[0], vs[0]), (us[1], vs[0]), (us[1], vs[1]), (us[0], vs[1]))):
                        loop[uv].uv = uvc
                        loop_normals.append(n_out)

    else:
        # Ornamental grass (A: upright Karl Foerster; B: cascading Fountain Grass) or Native Flowering Perennial (Rudbeckia / Echinacea)
        if kind == "grass_upright":
            n_fans, h_range, w_range, lean_range = 34, (0.88, 1.18), (0.48, 0.68), (0.14, 0.34)
        elif kind == "grass_fountain":
            n_fans, h_range, w_range, lean_range = 38, (0.66, 0.90), (0.58, 0.80), (0.36, 0.62)
        else:  # perennial_rudbeckia / perennial_echinacea
            n_fans, h_range, w_range, lean_range = 32, (0.62, 0.86), (0.52, 0.72), (0.18, 0.38)

        for fi in range(n_fans):
            az = (2.0 * math.pi * fi / n_fans) + rng.uniform(-0.22, 0.22)
            r_off = rng.uniform(0.0, 0.16)
            base = Vector((math.cos(az) * r_off, math.sin(az) * r_off, 0.0))
            out_dir = Vector((math.cos(az), math.sin(az), 0.0))
            tan_dir = Vector((-math.sin(az), math.cos(az), 0.0))
            # Rotate some cards tangentially and some radially for rich 3D fullness from every angle!
            card_ang = az + (0.0 if fi % 2 == 0 else math.pi * 0.5) + rng.uniform(-0.35, 0.35)
            right = Vector((math.cos(card_ang), math.sin(card_ang), 0.0))
            fwd_lean = Vector((-math.sin(card_ang), math.cos(card_ang), 0.0))
            h_f = rng.uniform(*h_range)
            w_f = rng.uniform(*w_range)
            lean = rng.uniform(*lean_range)

            # 3x4 curved sheet (6 quads per tuft -> lush graceful arc!)
            grid = []
            t_steps = (0.0, 0.33, 0.67, 1.0)
            for tv in t_steps:
                row = []
                for sv in (-1.0, 0.0, 1.0):
                    droop_z = -0.18 * lean * (tv ** 2.4) if kind == "grass_fountain" else 0.0
                    p = (base
                         + right * (sv * w_f * 0.5)
                         + out_dir * (lean * (tv ** 1.6))
                         + fwd_lean * (0.06 * abs(sv) * tv)
                         + Vector((0, 0, max(0.0, h_f * tv + droop_z))))
                    row.append(bm.verts.new(p))
                grid.append(row)
            n_out = (out_dir * 0.38 + Vector((0, 0, 0.92))).normalized()
            for j in range(3):
                for i in range(2):
                    f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
                    f.smooth = True
                    us = (i * 0.5, (i + 1) * 0.5)
                    vs = (t_steps[j], t_steps[j + 1])
                    for loop, uvc in zip(f.loops, ((us[0], vs[0]), (us[1], vs[0]), (us[1], vs[1]), (us[0], vs[1]))):
                        loop[uv].uv = uvc
                        loop_normals.append(n_out)

    me = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(me); bm.free()
    me.materials.append(foliage_mat)
    if len(loop_normals) == len(me.loops):
        me.normals_split_custom_set([tuple(n) for n in loop_normals])
    return [bpy.data.objects.new(name, me)]


def build_mulch_ring(mulch_mat, edge_mat):
    """Build a 1.8m diameter realistic mounded dark hardwood mulch ring sitting flush at Z=0."""
    rng = random.Random(707)
    bm = bmesh.new()
    n_ang = 48
    # Radial profile: gentle recessed trunk well (r=0.18..0.34), mounded mulch bed (r=0.34..0.84), tapered outer edge (r=0.88)
    profile = [
        (0.18, 0.000),
        (0.26, 0.032),
        (0.42, 0.095),
        (0.60, 0.118),
        (0.76, 0.092),
        (0.85, 0.048),
        (0.885, 0.000),
    ]
    rings = []
    for ri, (rad, z_base) in enumerate(profile):
        ring = []
        for ai in range(n_ang):
            th = (2.0 * math.pi * ai) / n_ang
            # Organic subtle mound undulation on interior rings (keep base rings strictly at Z=0.0!)
            if 0 < ri < len(profile) - 1:
                dz = 0.016 * math.sin(5 * th + ri * 1.1) + 0.010 * math.cos(9 * th - ri) + rng.uniform(-0.008, 0.008)
                dr = 0.018 * math.sin(4 * th + ri)
            else:
                dz, dr = 0.0, 0.0
            v = bm.verts.new(Vector(((rad + dr) * math.cos(th), (rad + dr) * math.sin(th), max(0.0, z_base + dz))))
            ring.append(v)
        rings.append(ring)

    for ri in range(len(rings) - 1):
        for ai in range(n_ang):
            an = (ai + 1) % n_ang
            f = bm.faces.new((rings[ri][ai], rings[ri + 1][ai], rings[ri + 1][an], rings[ri][an]))
            f.smooth = True

    me_m = bpy.data.meshes.new("Tree_MulchRing_MulchMesh")
    bm.to_mesh(me_m); bm.free()
    me_m.materials.append(mulch_mat)
    obj_m = bpy.data.objects.new("Tree_MulchRing_Bed", me_m)

    # Clean low landscape edging collar at outer perimeter (r=0.88..0.90m, height 0.042m)
    bm_e = bmesh.new()
    e_prof = [(0.875, 0.000), (0.875, 0.042), (0.900, 0.042), (0.900, 0.000)]
    er = []
    for rad, z in e_prof:
        er.append([bm_e.verts.new(Vector((rad * math.cos(2 * math.pi * i / n_ang),
                                          rad * math.sin(2 * math.pi * i / n_ang), z)))
                   for i in range(n_ang)])
    for ri in range(len(er) - 1):
        for ai in range(n_ang):
            an = (ai + 1) % n_ang
            f = bm_e.faces.new((er[ri][ai], er[ri + 1][ai], er[ri + 1][an], er[ri][an]))
            f.smooth = (ri == 1)
    me_e = bpy.data.meshes.new("Tree_MulchRing_EdgingMesh")
    bm_e.to_mesh(me_e); bm_e.free()
    me_e.materials.append(edge_mat)
    obj_e = bpy.data.objects.new("Tree_MulchRing_Edging", me_e)

    return [obj_m, obj_e]


def build_cast_iron_tree_grate(iron_mat):
    """Build an authentic 1.5m x 1.5m Purdue architectural cast-iron plaza tree grate with real 3D slotted geometry!"""
    bm = bmesh.new()
    half = 0.75       # 1.50m x 1.50m exact Purdue plaza module
    frame_w = 0.055   # heavy beveled perimeter curb frame
    thk = 0.036       # 36mm heavy cast-iron grate thickness, flush Z=[0.000..0.036]
    inner_r = 0.28    # 0.56m center circular trunk opening

    def add_box(x0, x1, y0, y1, z0, z1):
        verts = [
            bm.verts.new((x0, y0, z0)), bm.verts.new((x1, y0, z0)),
            bm.verts.new((x1, y1, z0)), bm.verts.new((x0, y1, z0)),
            bm.verts.new((x0, y0, z1)), bm.verts.new((x1, y0, z1)),
            bm.verts.new((x1, y1, z1)), bm.verts.new((x0, y1, z1)),
        ]
        faces = [
            (0, 3, 2, 1), (4, 5, 6, 7),
            (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7),
        ]
        for idx_f in faces:
            bm.faces.new([verts[k] for k in idx_f])

    def add_ring(r_in, r_out, z0, z1, segs=40, a0=0.0, a1=2.0 * math.pi):
        closed = abs((a1 - a0) - 2.0 * math.pi) < 1e-4
        n_pts = segs if closed else segs + 1
        bot_in, bot_out, top_in, top_out = [], [], [], []
        for i in range(n_pts):
            ang = a0 + (a1 - a0) * (i / segs)
            ca, sa = math.cos(ang), math.sin(ang)
            bot_in.append(bm.verts.new((r_in * ca, r_in * sa, z0)))
            bot_out.append(bm.verts.new((r_out * ca, r_out * sa, z0)))
            top_in.append(bm.verts.new((r_in * ca, r_in * sa, z1)))
            top_out.append(bm.verts.new((r_out * ca, r_out * sa, z1)))
        for i in range(segs):
            in_n = (i + 1) % segs if closed else i + 1
            bm.faces.new((top_in[i], top_out[i], top_out[in_n], top_in[in_n]))
            bm.faces.new((bot_out[i], bot_in[i], bot_in[in_n], bot_out[in_n]))
            bm.faces.new((bot_out[i], bot_out[in_n], top_out[in_n], top_out[i]))
            bm.faces.new((bot_in[in_n], bot_in[i], top_in[i], top_in[in_n]))
        if not closed:
            bm.faces.new((bot_in[0], bot_out[0], top_out[0], top_in[0]))
            bm.faces.new((bot_out[-1], bot_in[-1], top_in[-1], top_out[-1]))

    def add_radial_bar(r0, r1, ang, width, z0, z1):
        ca, sa = math.cos(ang), math.sin(ang)
        ux, uy = -sa * width * 0.5, ca * width * 0.5
        p = [
            (r0 * ca - ux, r0 * sa - uy), (r1 * ca - ux, r1 * sa - uy),
            (r1 * ca + ux, r1 * sa + uy), (r0 * ca + ux, r0 * sa + uy),
        ]
        # Clip cleanly inside inner square perimeter!
        lim = half - frame_w * 0.5
        p = [(max(-lim, min(lim, x)), max(-lim, min(lim, y))) for x, y in p]
        vs = [bm.verts.new((x, y, z0)) for x, y in p] + [bm.verts.new((x, y, z1)) for x, y in p]
        for idx_f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            bm.faces.new([vs[k] for k in idx_f])

    # 1. Heavy 1.5m x 1.5m outer architectural border frame (4 perimeter rails)
    add_box(-half, half, half - frame_w, half, 0.0, thk)
    add_box(-half, half, -half, -half + frame_w, 0.0, thk)
    add_box(-half, -half + frame_w, -half + frame_w, half - frame_w, 0.0, thk)
    add_box(half - frame_w, half, -half + frame_w, half - frame_w, 0.0, thk)

    def add_bolt(bx, by, r=0.013, z0=thk, z1=thk + 0.0045, segs=10):
        bot, top = [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            x, y = bx + r * math.cos(ang), by + r * math.sin(ang)
            bot.append(bm.verts.new((x, y, z0)))
            top.append(bm.verts.new((x, y, z1)))
        for i in range(segs):
            in_n = (i + 1) % segs
            bm.faces.new((bot[i], bot[in_n], top[in_n], top[i]))
        bm.faces.new(top)

    # 2. 2-piece bolted split seam rail along X-axis (authentic two-half campus grate construction!)
    add_box(-half + frame_w, -inner_r, -0.024, 0.024, 0.002, thk)
    add_box(inner_r, half - frame_w, -0.024, 0.024, 0.002, thk)
    # Recessed bolt bosses along split seam & corners
    for bx, by in ((-0.54, 0.0), (0.54, 0.0), (-0.36, 0.0), (0.36, 0.0),
                   (-0.72, -0.72), (0.72, -0.72), (0.72, 0.72), (-0.72, 0.72)):
        add_bolt(bx, by)

    # 3. Center trunk collar ring (0.56m ID) + 6 concentric cast-iron slotted rings
    add_ring(inner_r, inner_r + 0.036, 0.002, thk, segs=44)
    # Concentric bars inside the square opening (radius 0.35m to 0.67m)
    for r_bar in (0.365, 0.435, 0.505, 0.575, 0.645):
        add_ring(r_bar - 0.011, r_bar + 0.011, 0.004, thk, segs=48)

    # 4. Corner fan arc ribs filling the 4 square corners outside r=0.68m
    for corner_ang in (math.pi * 0.25, math.pi * 0.75, math.pi * 1.25, math.pi * 1.75):
        for r_c, span in ((0.725, 0.46), (0.795, 0.34), (0.865, 0.22)):
            add_ring(r_c - 0.010, r_c + 0.010, 0.004, thk, segs=12,
                     a0=corner_ang - span, a1=corner_ang + span)

    # 5. 16 radial structural ribs radiating cleanly from trunk collar to outer frame
    for ri in range(16):
        ang = (2.0 * math.pi * ri) / 16.0
        if ri in (0, 8):
            continue  # already have split-seam rails
        ca, sa = abs(math.cos(ang)), abs(math.sin(ang))
        # Exact distance to square inner frame
        r_max = (half - frame_w * 0.5) / max(ca, sa, 1e-4)
        w_rib = 0.024 if ri % 2 == 0 else 0.015
        add_radial_bar(inner_r + 0.015, r_max, ang, w_rib, 0.003, thk)

    # Clean planar bevel highlight on top edges via smooth/flat normals
    for f in bm.faces:
        f.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    me = bpy.data.meshes.new("Tree_Grate_CastIron_Mesh")
    bm.to_mesh(me); bm.free()
    me.materials.append(iron_mat)
    return [bpy.data.objects.new("Tree_Grate_CastIron", me)]


# =============================================================================
# 5. COLLECTION NORMALIZATION, ASSET MARKING & VERIFICATION
# =============================================================================

def register_asset_collection(parent_col, name: str, objects: list, catalog: str,
                              species_family: str, botanical_name: str, variant: str,
                              lod: str, description: str, tags: list, source: str,
                              center_xy: bool = False):
    """Create Asset Browser collection, normalize Z=0 root base, record custom properties."""
    col = bpy.data.collections.new(name)
    parent_col.children.link(col)
    for obj in objects:
        col.objects.link(obj)

    bpy.context.view_layer.update()
    corners = []
    face_count = 0
    for obj in objects:
        if obj.type != "MESH":
            continue
        face_count += len(obj.data.polygons)
        corners.extend(obj.matrix_world @ Vector(c) for c in obj.bound_box)

    if corners:
        lo = [min(p[i] for p in corners) for i in range(3)]
        hi = [max(p[i] for p in corners) for i in range(3)]
        dims = [hi[i] - lo[i] for i in range(3)]
        # Keep tree trunk root bases at X=0, Y=0; strictly normalize min_z to 0.0000!
        shift_x = -(lo[0] + hi[0]) * 0.5 if center_xy else 0.0
        shift_y = -(lo[1] + hi[1]) * 0.5 if center_xy else 0.0
        shift = Vector((shift_x, shift_y, -lo[2]))
        if shift.length > 1e-6:
            for obj in objects:
                # Bake shift directly into mesh vertices so object transforms stay clean Identity (0,0,0)!
                if obj.type == "MESH":
                    obj.data.transform(Matrix.Translation(shift))
                else:
                    obj.location += shift
        col["asset_bounds_xyz_m"] = json.dumps([round(v, 4) for v in dims])
        col["asset_origin"] = "root_base_z0_xy_centered"
    else:
        dims = [0.0, 0.0, 0.0]

    col["species_family"] = species_family
    col["botanical_name"] = botanical_name
    col["variant"] = variant
    col["lod"] = lod
    col["face_count"] = int(face_count)
    col["source"] = source
    col["license"] = "CC0 1.0 Universal (Poly Haven CC0 textures + PurdueMap procedural botanical geometry)"

    col.asset_mark()
    col.asset_data.description = f"{description} [{lod}: {face_count:,} faces]"
    col.asset_data.catalog_id = CATALOGS[catalog]
    for tag in tags:
        col.asset_data.tags.new(tag)

    return col, face_count, dims


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    root_idx = bpy.data.collections.new("Campus_Foliage_Library")
    scene.collection.children.link(root_idx)
    root_idx["library_version"] = "2.0"
    root_idx["license"] = "CC0 1.0 Universal"
    root_idx["source"] = "Poly Haven CC0 1.0 source maps + PurdueMap multi-species 3-LOD botanical generator"

    # Build all packed materials once
    print("[lib_foliage] Synthesizing botanical sprig textures & building packed PBR materials...")
    mats = build_materials()

    # Master species specifications for all 15 Purdue tree variants (x 3 strict LODs = 45 tree collections!)
    tree_specs = [
        # 1. Mature Indiana Broadleaf Canopy (calibrated real-world Indiana DBH & root flare!)
        {
            "base": "Tree_Oak_Red_A", "family": "broadleaf_oak", "botanical": "Quercus rubra",
            "variant": "A", "catalog": "Foliage/Trees/Broadleaf", "style": "oak",
            "height": 14.8, "spread": 12.2, "trunk_r": 0.31, "clear_h": 2.9, "sprig_size": 1.18,
            "bark": "bark_oak_red", "foliage": "foliage_oak_red", "seed": 101,
            "lod0_target": 35000, "lod1_target": 10800, "lod2_target": 2150,
            "desc": "Mature Northern Red Oak (variant A) — broad stately Indiana broadleaf canopy.",
        },
        {
            "base": "Tree_Oak_Red_B", "family": "broadleaf_oak", "botanical": "Quercus rubra",
            "variant": "B", "catalog": "Foliage/Trees/Broadleaf", "style": "oak",
            "height": 13.6, "spread": 11.4, "trunk_r": 0.29, "clear_h": 2.7, "sprig_size": 1.15,
            "bark": "bark_oak_red", "foliage": "foliage_oak_red", "seed": 102,
            "lod0_target": 33000, "lod1_target": 10200, "lod2_target": 2050,
            "desc": "Mature Northern Red Oak (variant B) — asymmetric spreading heritage oak silhouette.",
        },
        {
            "base": "Tree_Maple_Sugar_A", "family": "broadleaf_maple", "botanical": "Acer saccharum",
            "variant": "A", "catalog": "Foliage/Trees/Broadleaf", "style": "maple",
            "height": 14.0, "spread": 10.2, "trunk_r": 0.28, "clear_h": 2.6, "sprig_size": 1.12,
            "bark": "bark_maple_sugar", "foliage": "foliage_maple_sugar", "seed": 201,
            "lod0_target": 34000, "lod1_target": 10500, "lod2_target": 2100,
            "desc": "Mature Sugar Maple (variant A) — dense symmetrical oval-domed Midwest summer crown.",
        },
        {
            "base": "Tree_Maple_Sugar_B", "family": "broadleaf_maple", "botanical": "Acer saccharum",
            "variant": "B", "catalog": "Foliage/Trees/Broadleaf", "style": "maple",
            "height": 12.8, "spread": 9.8, "trunk_r": 0.26, "clear_h": 2.5, "sprig_size": 1.10,
            "bark": "bark_maple_sugar", "foliage": "foliage_maple_sugar", "seed": 202,
            "lod0_target": 32000, "lod1_target": 9800, "lod2_target": 1980,
            "desc": "Mature Sugar Maple (variant B) — broad high-domed campus shade maple.",
        },
        {
            "base": "Tree_Sycamore", "family": "broadleaf_sycamore", "botanical": "Platanus occidentalis",
            "variant": "A", "catalog": "Foliage/Trees/Broadleaf", "style": "sycamore",
            "height": 16.5, "spread": 13.8, "trunk_r": 0.35, "clear_h": 3.4, "sprig_size": 1.24,
            "bark": "bark_sycamore", "foliage": "foliage_sycamore", "seed": 301,
            "lod0_target": 36500, "lod1_target": 11200, "lod2_target": 2250,
            "desc": "American Sycamore — iconic exfoliating mottled pale cream/olive/tan bark and massive spreading crown.",
        },
        {
            "base": "Tree_Elm", "family": "broadleaf_elm", "botanical": "Ulmus americana",
            "variant": "A", "catalog": "Foliage/Trees/Broadleaf", "style": "elm",
            "height": 15.6, "spread": 13.0, "trunk_r": 0.31, "clear_h": 3.6, "sprig_size": 1.14,
            "bark": "bark_elm", "foliage": "foliage_elm", "seed": 401,
            "lod0_target": 35000, "lod1_target": 10600, "lod2_target": 2150,
            "desc": "American Elm — classic high-arching vase-shaped bifurcating canopy.",
        },
        # 2. Feather-Canopy Mall / Street Trees (trunk flare fits cleanly inside 0.56m cast-iron plaza grate!)
        {
            "base": "Tree_HoneyLocust_A", "family": "mall_honeylocust", "botanical": "Gleditsia triacanthos",
            "variant": "A", "catalog": "Foliage/Trees/Mall_Street", "style": "honeylocust",
            "height": 11.2, "spread": 10.6, "trunk_r": 0.185, "clear_h": 2.7, "sprig_size": 1.05,
            "bark": "bark_honeylocust", "foliage": "foliage_honeylocust", "seed": 501,
            "lod0_target": 32500, "lod1_target": 10000, "lod2_target": 2000,
            "desc": "Thornless Honey Locust (variant A) — Purdue mall spreading canopy with dappled feathery bipinnate leaflets.",
        },
        {
            "base": "Tree_HoneyLocust_B", "family": "mall_honeylocust", "botanical": "Gleditsia triacanthos",
            "variant": "B", "catalog": "Foliage/Trees/Mall_Street", "style": "honeylocust",
            "height": 11.8, "spread": 8.8, "trunk_r": 0.175, "clear_h": 2.7, "sprig_size": 1.00,
            "bark": "bark_honeylocust", "foliage": "foliage_honeylocust", "seed": 502,
            "lod0_target": 31000, "lod1_target": 9600, "lod2_target": 1950,
            "desc": "Thornless Honey Locust (variant B) — upright Skyline street-tree silhouette.",
        },
        {
            "base": "Tree_Ginkgo", "family": "mall_ginkgo", "botanical": "Ginkgo biloba",
            "variant": "A", "catalog": "Foliage/Trees/Mall_Street", "style": "ginkgo",
            "height": 11.8, "spread": 7.6, "trunk_r": 0.185, "clear_h": 2.5, "sprig_size": 0.96,
            "bark": "bark_ginkgo", "foliage": "foliage_ginkgo", "seed": 601,
            "lod0_target": 31500, "lod1_target": 9800, "lod2_target": 1950,
            "desc": "Maidenhair Tree (Ginkgo) — upright tiered ascending branches with distinctive bright fan-shaped leaves.",
        },
        # 3. Ornamental / Understory Trees
        {
            "base": "Tree_Crabapple", "family": "ornamental_crabapple", "botanical": "Malus spp.",
            "variant": "A", "catalog": "Foliage/Trees/Ornamental", "style": "crabapple",
            "height": 5.8, "spread": 6.2, "trunk_r": 0.19, "clear_h": 1.35, "sprig_size": 0.78,
            "bark": "bark_crabapple", "foliage": "foliage_crabapple", "seed": 701,
            "lod0_target": 29500, "lod1_target": 8800, "lod2_target": 1800,
            "desc": "Flowering Crabapple — compact rounded courtyard ornamental with deep green/bronze foliage & blush blossoms.",
        },
        {
            "base": "Tree_Redbud", "family": "ornamental_redbud", "botanical": "Cercis canadensis",
            "variant": "A", "catalog": "Foliage/Trees/Ornamental", "style": "redbud",
            "height": 5.6, "spread": 6.5, "trunk_r": 0.18, "clear_h": 1.25, "sprig_size": 0.80,
            "bark": "bark_redbud", "foliage": "foliage_redbud", "seed": 702,
            "lod0_target": 29000, "lod1_target": 8600, "lod2_target": 1780,
            "desc": "Eastern Redbud — picturesque spreading understory tree with heart-shaped blue-green leaves & magenta accents.",
        },
        {
            "base": "Tree_Serviceberry", "family": "ornamental_serviceberry", "botanical": "Amelanchier spp.",
            "variant": "A", "catalog": "Foliage/Trees/Ornamental", "style": "multi_stem",
            "height": 5.4, "spread": 4.8, "trunk_r": 0.14, "clear_h": 1.15, "sprig_size": 0.72,
            "bark": "bark_serviceberry", "foliage": "foliage_serviceberry", "seed": 703,
            "lod0_target": 28500, "lod1_target": 8400, "lod2_target": 1750,
            "desc": "Multi-stemmed Serviceberry — graceful arching silvery-gray trunks for Purdue plazas and rain-garden edges.",
        },
        # 4. Evergreens / Conifers
        {
            "base": "Tree_Pine_White", "family": "conifer_pine", "botanical": "Pinus strobus",
            "variant": "A", "catalog": "Foliage/Trees/Conifer", "style": "pine_white",
            "height": 14.2, "spread": 7.8, "trunk_r": 0.34, "clear_h": 2.1, "sprig_size": 1.05,
            "bark": "bark_pine_white", "foliage": "foliage_pine_white", "seed": 801,
            "lod0_target": 33500, "lod1_target": 10200, "lod2_target": 2050,
            "desc": "Eastern White Pine — stately conifer with horizontal tiered whorls of feathery blue-green 5-needle plumes.",
        },
        {
            "base": "Tree_Spruce_Norway", "family": "conifer_spruce", "botanical": "Picea abies",
            "variant": "A", "catalog": "Foliage/Trees/Conifer", "style": "spruce_norway",
            "height": 14.5, "spread": 6.8, "trunk_r": 0.35, "clear_h": 0.55, "sprig_size": 0.96,
            "bark": "bark_spruce_norway", "foliage": "foliage_spruce_norway", "seed": 802,
            "lod0_target": 35500, "lod1_target": 10800, "lod2_target": 2150,
            "desc": "Norway Spruce — majestic dense pyramidal evergreen with sweeping boughs and drooping secondary branchlets.",
        },
        {
            "base": "Tree_Arborvitae", "family": "conifer_arborvitae", "botanical": "Thuja occidentalis",
            "variant": "A", "catalog": "Foliage/Trees/Conifer", "style": "arborvitae",
            "height": 6.0, "spread": 2.0, "trunk_r": 0.14, "clear_h": 0.18, "sprig_size": 0.58,
            "bark": "bark_arborvitae", "foliage": "foliage_arborvitae", "seed": 803,
            "lod0_target": 28000, "lod1_target": 8200, "lod2_target": 1700,
            "desc": "Eastern Arborvitae — dense columnar emerald screening evergreen.",
        },
    ]

    manifest = []

    # Build all 15 tree variants x 3 strict LODs (45 collections)
    for spec in tree_specs:
        print(f"[lib_foliage] Building {spec['base']} (LOD0 / LOD1 / LOD2)...")
        branches, lobes = generate_tree_skeleton(spec, spec["seed"])
        bark_mat = mats[spec["bark"]]
        fol_mat = mats[spec["foliage"]]
        for lod in ("LOD0", "LOD1", "LOD2"):
            col_name = f"{spec['base']}_{lod}"
            objs = build_tree_lod(spec["base"], spec, branches, lobes, lod, bark_mat, fol_mat, spec["seed"])
            col, fcnt, dims = register_asset_collection(
                root_idx, col_name, objs, spec["catalog"],
                species_family=spec["family"], botanical_name=spec["botanical"],
                variant=spec["variant"], lod=lod,
                description=spec["desc"],
                tags=["foliage", "tree", spec["family"], lod.lower(), "cc0"],
                source="Poly Haven CC0 bark maps + PurdueMap procedural botanical tree",
                center_xy=False,
            )
            # Enforce strict LOD face budgets!
            lo_b, hi_b = {"LOD0": (25000, 45000), "LOD1": (6000, 15000), "LOD2": (1000, 3000)}[lod]
            if not (lo_b <= fcnt <= hi_b):
                raise RuntimeError(f"LOD BUDGET VIOLATION on {col_name}: {fcnt} faces (expected {lo_b}..{hi_b})")
            manifest.append({
                "collection": col_name, "category": spec["catalog"],
                "species_family": spec["family"], "botanical_name": spec["botanical"],
                "variant": spec["variant"], "lod": lod, "face_count": fcnt,
                "bounds_xyz_m": [round(v, 3) for v in dims],
            })

    # 5. Shrubs & Hedges (6 collections)
    shrub_defs = [
        ("Shrub_Boxwood_Hedge", "boxwood_hedge", (1.25, 0.85, 0.90), "foliage_boxwood",
         "shrub_hedge", "Buxus sempervirens", "default", 720,
         "Modular 1.25m manicured-yet-organic Purdue boxwood hedge segment with internal twigs & dense glossy foliage."),
        ("Shrub_Deciduous_A", "mound", (1.60, 1.55, 1.30), "foliage_shrub_decid",
         "shrub_deciduous", "Viburnum / Spiraea spp.", "A", 480,
         "Compact mounding deciduous foundation shrub with fresh summer foliage."),
        ("Shrub_Deciduous_B", "mound", (2.05, 1.95, 1.65), "foliage_shrub_flowering",
         "shrub_deciduous", "Hydrangea / Cornus spp.", "B", 560,
         "Broad arching deciduous landscape shrub with creamy-white flower panicles."),
        ("Shrub_Deciduous_C", "mound", (1.50, 1.45, 1.05), "foliage_shrub_burgundy",
         "shrub_deciduous", "Physocarpus opulifolius", "C", 460,
         "Low spreading burgundy-bronze Ninebark accent shrub for campus bed contrast."),
        ("Shrub_Evergreen_A", "mound", (1.65, 1.60, 0.90), "foliage_juniper",
         "shrub_evergreen", "Juniperus chinensis", "A", 480,
         "Spreading blue-green evergreen juniper foundation shrub."),
        ("Shrub_Evergreen_B", "mound", (1.15, 1.15, 1.10), "foliage_arborvitae",
         "shrub_evergreen", "Thuja / Picea dwarf", "B", 460,
         "Compact rounded emerald dwarf evergreen globe shrub."),
    ]
    for idx, (sname, sstyle, sdims, fkey, fam, bot, var, ncards, desc) in enumerate(shrub_defs):
        print(f"[lib_foliage] Building {sname}...")
        objs = build_shrub(sname, sstyle, sdims, mats["bark_shrub"], mats[fkey], 900 + idx, n_cards=ncards)
        col, fcnt, dims = register_asset_collection(
            root_idx, sname, objs, "Foliage/Shrubs",
            species_family=fam, botanical_name=bot, variant=var, lod="LOD1",
            description=desc,
            tags=["foliage", "shrub", fam, "cc0"],
            source="Poly Haven CC0 bark maps + PurdueMap botanical shrub",
            center_xy=True,
        )
        manifest.append({
            "collection": sname, "category": "Foliage/Shrubs",
            "species_family": fam, "botanical_name": bot,
            "variant": var, "lod": "LOD1", "face_count": fcnt,
            "bounds_xyz_m": [round(v, 3) for v in dims],
        })

    # 6. Rain-Garden / Bioswale Plantings (6 collections)
    bioswale_defs = [
        ("Bioswale_OrnamentalGrass_A", "grass_upright", "foliage_grass_plume",
         "bioswale_grass", "Calamagrostis x acutiflora 'Karl Foerster'", "A",
         "Upright arching Feather Reed Grass bioswale clump with golden feathery seed plumes."),
        ("Bioswale_OrnamentalGrass_B", "grass_fountain", "foliage_grass_plume",
         "bioswale_grass", "Pennisetum / Sporobolus spp.", "B",
         "Graceful cascading Fountain Grass bioswale clump."),
        ("Bioswale_OrnamentalGrass_C", "sedge_cc0", "foliage_sedge_cc0",
         "bioswale_grass", "Carex / Festuca spp.", "C",
         "Low dense blue-green sedge bioswale border tuft (CC0 Poly Haven grass_medium_01 textures)."),
        ("Bioswale_Perennial_A", "perennial_rudbeckia", "foliage_perennial_rudbeckia",
         "bioswale_perennial", "Rudbeckia fulgida (Black-Eyed Susan)", "A",
         "Indiana native Black-Eyed Susan rain-garden flowering perennial clump."),
        ("Bioswale_Perennial_B", "perennial_echinacea", "foliage_perennial_echinacea",
         "bioswale_perennial", "Echinacea purpurea (Purple Coneflower)", "B",
         "Indiana native Purple Coneflower rain-garden flowering perennial clump."),
        ("Fern_Cluster", "fern_cc0", "foliage_fern_cc0",
         "bioswale_fern", "Matteuccia / Athyrium spp. (Woodland Fern)", "A",
         "Lush multi-frond shade-bed woodland fern rosette using CC0 Poly Haven fern_02 textures."),
    ]
    for idx, (bname, bkind, fkey, fam, bot, var, desc) in enumerate(bioswale_defs):
        print(f"[lib_foliage] Building {bname}...")
        objs = build_bioswale_clump(bname, bkind, mats[fkey], 1100 + idx)
        col, fcnt, dims = register_asset_collection(
            root_idx, bname, objs, "Foliage/Bioswale",
            species_family=fam, botanical_name=bot, variant=var, lod="LOD1",
            description=desc,
            tags=["foliage", "bioswale", "rain-garden", fam, "cc0"],
            source="Poly Haven CC0 textures + PurdueMap bioswale planting",
            center_xy=True,
        )
        manifest.append({
            "collection": bname, "category": "Foliage/Bioswale",
            "species_family": fam, "botanical_name": bot,
            "variant": var, "lod": "LOD1", "face_count": fcnt,
            "bounds_xyz_m": [round(v, 3) for v in dims],
        })

    # 7. Urban Tree Base Details (2 collections)
    print("[lib_foliage] Building Tree_MulchRing & Tree_Grate_CastIron...")
    mulch_objs = build_mulch_ring(mats["mulch"], mats["mulch_edge"])
    col_m, fc_m, d_m = register_asset_collection(
        root_idx, "Tree_MulchRing", mulch_objs, "Foliage/Urban_Details",
        species_family="urban_tree_base", botanical_name="Shredded Hardwood Mulch",
        variant="default", lod="LOD0",
        description="1.8m diameter mounded dark hardwood bark mulch ring with clean perimeter edger, flush Z=0.",
        tags=["foliage", "urban", "mulch", "tree-base", "cc0"],
        source="Poly Haven CC0 bark texture + PurdueMap procedural mulch ring",
        center_xy=True,
    )
    manifest.append({
        "collection": "Tree_MulchRing", "category": "Foliage/Urban_Details",
        "species_family": "urban_tree_base", "botanical_name": "Shredded Hardwood Mulch",
        "variant": "default", "lod": "LOD0", "face_count": fc_m,
        "bounds_xyz_m": [round(v, 3) for v in d_m],
    })

    grate_objs = build_cast_iron_tree_grate(mats["cast_iron"])
    col_g, fc_g, d_g = register_asset_collection(
        root_idx, "Tree_Grate_CastIron", grate_objs, "Foliage/Urban_Details",
        species_family="urban_tree_base", botanical_name="Purdue Cast-Iron Plaza Tree Grate",
        variant="default", lod="LOD0",
        description="1.5m x 1.5m Purdue plaza two-piece bolted cast-iron tree grate with 3D radial/concentric slots, flush Z=0.",
        tags=["foliage", "urban", "tree-grate", "cast-iron", "purdue"],
        source="PurdueMap architectural cast-iron tree grate",
        center_xy=True,
    )
    manifest.append({
        "collection": "Tree_Grate_CastIron", "category": "Foliage/Urban_Details",
        "species_family": "urban_tree_base", "botanical_name": "Purdue Cast-Iron Plaza Tree Grate",
        "variant": "default", "lod": "LOD0", "face_count": fc_g,
        "bounds_xyz_m": [round(v, 3) for v in d_g],
    })

    # Pack all textures & verify zero broken external links!
    bpy.ops.file.pack_all()
    unpacked = [img.name for img in bpy.data.images if img.source in ("FILE", "GENERATED") and not img.packed_file]
    if unpacked:
        raise RuntimeError(f"Unpacked images remain: {unpacked}")

    # Save compressed library blend
    OUT_BLEND.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), compress=True)

    # Write blender_assets.cats.txt
    cats_lines = ["VERSION 1\n"]
    for cat_path, uid in CATALOGS.items():
        simple = cat_path.split("/")[-1]
        cats_lines.append(f"{uid}:{cat_path}:{simple}\n")
    OUT_CATS.write_text("".join(cats_lines), encoding="utf-8")

    # Write manifest JSON for QA & downstream Wave 2/3 precinct builders
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    summary = {
        "library_path": "modular/site/libraries/campus_foliage_library.blend",
        "total_asset_collections": len(manifest),
        "packed_images": sum(bool(i.packed_file) for i in bpy.data.images),
        "total_images": len(bpy.data.images),
        "materials": len(bpy.data.materials),
        "assets": manifest,
    }
    (AUDIT_DIR / "library_manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("LIBRARY_BUILD_OK", OUT_BLEND)
    print(f"ASSETS={len(manifest)} PACKED_IMAGES={summary['packed_images']}/{summary['total_images']} MATERIALS={summary['materials']}")


if __name__ == "__main__":
    main()
