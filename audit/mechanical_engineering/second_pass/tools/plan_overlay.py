"""Overlay the r03 interior plan geometry (BAR u/v frame) on the 2025 Purdue evacuation-route plans
(audit/complete_me/me_safety2025_page_1N.png) for registration checks.

    python plan_overlay.py <out_dir> [page ...]

Per-page affine (x = x0 - s*u, y = yc - s*(v - 19.55)) was fitted by eye to the bar's SW/NE ends and court face;
accuracy about +-0.7 m. Output: plan_overlay_p<N>.jpg (2x, plan area only) with a 5 m u/v grid.
"""
import json
import math
import os
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
WC = HERE.parents[3]
SRC = WC / "audit" / "complete_me"
CAL = {12: (610, 6.81, 500), 13: (615, 7.03, 492), 14: (620, 7.17, 492), 15: (618, 7.14, 492)}
R2 = math.sqrt(2)


def gf(a, b):
    return (-17.36 + (a - b) / R2, 13.47 + (a + b) / R2)


def rect(a0, b0, a1, b1):
    return [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]


SHAPES = {  # name: (colour, polygon in uv, closed)
    "bar": ((0, 90, 255), rect(0, 0, 69.73, 19.55)),
    "corr": ((0, 160, 255), rect(0, 8.975, 69.73, 11.325)),
    "1929": ((0, 90, 255), rect(26.8, 19.55, 48.1, 67.38)),
    "1942": ((0, 90, 255), rect(54.2, 19.55, 69.42, 67.33)),
    "ST1": ((255, 0, 200), rect(12.3, 11.55, 15.55, 19.1)),
    "ST2": ((255, 0, 200), rect(43.7, 11.55, 47.0, 19.1)),
    "HALL": ((255, 0, 200), rect(52.2, 0.35, 55.9, 8.52)),
    "LOW": ((0, 170, 0), [(0, 5.5), (-3.76, 5.5), (-3.76, 14.30), (-16.53, 14.30), (6.825, 37.655), (5.03, 39.45),
                          (26.8, 39.45), (26.8, 19.55), (0, 19.55)]),
    "VOID_A": ((255, 120, 0), [(-11.7, 18.6), (-1.2, 18.6), (-1.2, 23.4), (-6.9, 23.4)]),
    "VOID_B": ((255, 120, 0), [(-3.4, 27.43), (3.9, 27.43), (3.9, 34.73)]),
    "1130": ((200, 0, 0), rect(10.6, 19.55, 26.8, 39.45)),
    "kitchen": ((200, 0, 0), rect(7.0, 22.0, 10.6, 32.0)),
    "EAST": ((0, 170, 0), [(26.8, 39.8), (26.8, 53.99), (9.365, 53.99), (6.04, 50.665), (2.86, 53.845),
                           (-0.32, 50.665), (-3.5, 53.845), (-6.4325, 50.9125), (4.68, 39.8)]),
    "G3": ((0, 170, 0), [gf(0, 0.68), gf(0.68, 0), gf(33.85, 0), gf(33.85, 18.75), gf(0, 18.75)]),
    "W_F1": ((0, 170, 0), [(-28.44, 2.85), (-4.11, 2.85), (-4.11, 13.95), (-18.335, 13.95), (-30.87, 26.485),
                           (-40.18, 17.175)]),
}
POINTS = {"clock": ((255, 0, 0), (-6.45, 18.35))}
COLS = [(-11.2, 18.95), (-1.55, 18.95), (-1.55, 23.05), (-2.7, 27.75), (3.55, 27.75), (3.55, 34.0)]


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    pages = [int(p) for p in sys.argv[2:]] or [12, 13, 14, 15]
    meta = {}
    for pg in pages:
        x0, s, yc = CAL[pg]
        im = Image.open(SRC / f"me_safety2025_page_{pg}.png").convert("RGB")
        box = (100, 125, 915, 650)
        K = 2
        im = im.crop(box).resize(((box[2] - box[0]) * K, (box[3] - box[1]) * K), Image.LANCZOS)
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        def P(u, v):
            return ((x0 - s * u - box[0]) * K, (yc - s * (v - 19.55) - box[1]) * K)

        for u in range(-45, 75, 5):
            d.line([P(u, -5), P(u, 70)], fill=(120, 120, 120, 90), width=1)
            d.text(P(u, -3.5), str(u), fill=(80, 80, 80, 255))
        for v in range(-5, 75, 5):
            d.line([P(-45, v), P(72, v)], fill=(120, 120, 120, 90), width=1)
            d.text(P(71, v), str(v), fill=(80, 80, 80, 255))
        for name, (col, poly) in SHAPES.items():
            pts = [P(*q) for q in poly]
            d.line(pts + [pts[0]], fill=col + (230,), width=3 if name.startswith("VOID") else 2)
        for name, (col, q) in POINTS.items():
            x, y = P(*q)
            d.ellipse([x - 7, y - 7, x + 7, y + 7], outline=col + (255,), width=3)
            d.text((x + 9, y - 6), name, fill=col + (255,))
        for q in COLS:
            x, y = P(*q)
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(120, 60, 0, 255))
        im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
        p = out / f"plan_overlay_p{pg}.jpg"
        im.save(p, quality=86)
        meta[pg] = {"x0": x0, "scale_px_per_m": s, "y_court": yc, "crop": box, "upscale": K, "file": p.name}
    (out / "plan_overlay_meta.json").write_text(json.dumps(meta, indent=1))
    print("OVERLAY", [str(out / m["file"]) for m in meta.values()])


if __name__ == "__main__":
    main()
