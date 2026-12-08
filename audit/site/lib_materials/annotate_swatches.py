#!/usr/bin/env python3
"""Overlay crisp readable labels and studio headers onto raw swatch board renders."""

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

AUDIT_DIR = Path(__file__).resolve().parent
FONTS_DIR = Path("/mnt/c/Windows/Fonts")


def annotate(raw_path: Path, coords_path: Path, out_path: Path, title: str, subtitle: str, font_size: int = 21):
    img = Image.open(raw_path).convert("RGBA")
    W, H = img.size
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    f_title = ImageFont.truetype(str(FONTS_DIR / "seguibl.ttf"), 34)
    f_sub = ImageFont.truetype(str(FONTS_DIR / "arial.ttf"), 20)
    f_lbl = ImageFont.truetype(str(FONTS_DIR / "arialbd.ttf"), font_size)

    # Top studio header bar
    d.rectangle([0, 0, W, 74], fill=(14, 15, 18, 220))
    d.rectangle([0, 74, W, 78], fill=(207, 185, 145, 255))  # Purdue Boilermaker Gold rule
    d.text((28, 12), title, fill=(242, 240, 234, 255), font=f_title)
    d.text((28, 50), subtitle, fill=(207, 185, 145, 255), font=f_sub)

    coords = json.loads(coords_path.read_text(encoding="utf-8"))
    for item in coords:
        px = int(item["u"] * W)
        py = int(item["v"] * H)
        label = item["name"].replace("Mat_", "")
        bbox = d.textbbox((0, 0), label, font=f_lbl)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        pad_x, pad_y = 8, 4
        x0 = max(4, min(W - tw - 2 * pad_x - 4, px - tw // 2 - pad_x))
        y0 = max(82, min(H - th - 2 * pad_y - 4, py - th // 2 - pad_y))
        d.rounded_rectangle([x0, y0, x0 + tw + 2 * pad_x, y0 + th + 2 * pad_y], radius=6, fill=(14, 16, 20, 215), outline=(207, 185, 145, 185), width=1)
        d.text((x0 + pad_x, y0 + pad_y - 1), label, fill=(244, 242, 236, 255), font=f_lbl)

    comp = Image.alpha_composite(img, overlay).convert("RGB")
    comp.save(out_path, optimize=True)
    print(f"ANNOTATED: {out_path} ({out_path.stat().st_size // 1024} KB)")


def main():
    annotate(
        AUDIT_DIR / "_raw_swatch_board_daylight.png",
        AUDIT_DIR / "_swatch_label_coords.json",
        AUDIT_DIR / "swatch_board_daylight.png",
        "PURDUE CAMPUS PBR MATERIALS LIBRARY — NEUTRAL DAYLIGHT (37 ASSETS)",
        "2.1 m × 2.1 m Object-Space Metric Tiles + 0.58 m Spheres  •  AgX Medium High Contrast  •  100% Packed Textures  •  Blender 5.3 Asset Browser",
        font_size=19,
    )
    annotate(
        AUDIT_DIR / "_raw_swatch_board_golden_hour.png",
        AUDIT_DIR / "_swatch_label_coords.json",
        AUDIT_DIR / "swatch_board_golden_hour.png",
        "PURDUE CAMPUS PBR MATERIALS LIBRARY — GOLDEN HOUR RAKING SUN (16° ELEV)",
        "2.1 m × 2.1 m Object-Space Metric Tiles + 0.58 m Spheres  •  Grazing Relief, Brick Bevels, 5ft Sawcut Joints & Metallic Calibration",
        font_size=19,
    )
    annotate(
        AUDIT_DIR / "_raw_swatch_closeup_hardscape_turf.png",
        AUDIT_DIR / "_closeup_label_coords.json",
        AUDIT_DIR / "swatch_closeup_hardscape_turf.png",
        "HARDSCAPE, MASONRY, TURF & WABASH WATER — CLOSE-UP INSPECTION (2.35 m TILES)",
        "Verifying 1.524 m (5×5 ft) Sawcut Concrete, Herringbone/Flemish/Soldier Purdue Brick, Bedford Limestone, Lush & 5-Yd Striped Turf, Wabash River",
        font_size=21,
    )


if __name__ == "__main__":
    main()
