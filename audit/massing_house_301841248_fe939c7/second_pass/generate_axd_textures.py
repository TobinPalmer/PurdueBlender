#!/usr/bin/env python3
"""Generate crisp RGBA textures for Alpha Xi Delta (packed into the .blend during build)."""
import math
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path("audit/massing_house_301841248_fe939c7/second_pass/textures")
OUT.mkdir(parents=True, exist_ok=True)


def load_font(sz, bold=False):
    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        ]
    )
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def main():
    # (1) Carved Indiana Limestone Monument Sign ('Alpha Xi Delta / Alpha Eta Chapter / EST. 1921')
    w, h = 1024, 576
    im = Image.new("RGBA", (w, h), (156, 146, 130, 255))
    dr = ImageDraw.Draw(im)
    for y in range(0, h, 3):
        dv = int(5 * math.sin(y * 0.09) + 3 * math.cos(y * 0.23))
        dr.line([(0, y), (w, y)], fill=(154 + dv, 144 + dv, 128 + dv, 255), width=2)
    dr.rectangle((22, 22, w - 22, h - 22), outline=(92, 84, 72, 255), width=6)
    # Top carved curved Quill crest emblem
    pts_q = [(426 + (k / 24.0) * 172, 100 - 30 * math.sin((k / 24.0) * math.pi)) for k in range(25)]
    dr.line(pts_q, fill=(32, 28, 24, 255), width=13)
    dr.ellipse((488, 48, 536, 94), outline=(36, 32, 27, 255), width=6)
    f1 = load_font(106, bold=True)
    f2 = load_font(58, bold=True)
    f3 = load_font(46, bold=True)
    for txt, fnt, cy in [
        ("Alpha Xi Delta", f1, 182),
        ("Alpha Eta Chapter", f2, 324),
        ("EST. 1921", f3, 434),
    ]:
        bb = dr.textbbox((0, 0), txt, font=fnt)
        tw = bb[2] - bb[0]
        dr.text(((w - tw) // 2 + 2, cy + 2), txt, font=fnt, fill=(192, 182, 166, 255))
        dr.text(((w - tw) // 2, cy), txt, font=fnt, fill=(22, 19, 16, 255))
    im.save(OUT / "AXD_MonumentSign_Tex.png")

    # (2) Alpha Xi Delta Double-Blue, Gold & Pink Rose Coat-of-Arms Crest Banner
    w2, h2 = 768, 960
    im2 = Image.new("RGBA", (w2, h2), (18, 42, 86, 255))
    dr2 = ImageDraw.Draw(im2)
    dr2.rectangle((26, 26, w2 - 26, h2 - 26), outline=(214, 174, 62, 255), width=16)
    dr2.rectangle((56, 56, w2 - 56, h2 - 56), outline=(120, 176, 224, 255), width=6)
    cx, cy = w2 // 2, 415
    sw, sh = 240, 275
    shield = [
        (cx - sw, cy - sh), (cx + sw, cy - sh),
        (cx + sw, cy + 20), (cx + 160, cy + 165),
        (cx, cy + sh), (cx - 160, cy + 165), (cx - sw, cy + 20),
    ]
    dr2.polygon(shield, fill=(214, 174, 62, 255), outline=(245, 226, 152, 255))
    inner_s = [
        (cx - sw + 22, cy - sh + 22), (cx + sw - 22, cy - sh + 22),
        (cx + sw - 22, cy + 14), (cx + 142, cy + 145),
        (cx, cy + sh - 24), (cx - 142, cy + 145), (cx - sw + 22, cy + 14),
    ]
    dr2.polygon(inner_s, fill=(108, 168, 220, 255))
    dr2.polygon([(cx - sw + 22, cy - sh + 22), (cx - 70, cy - sh + 22),
                 (cx + 135, cy + 145), (cx + 5, cy + sh - 26),
                 (cx - 85, cy + 180), (cx - sw + 22, cy - 80)], fill=(18, 42, 86, 255))
    dr2.line([(cx - 165, cy - 175), (cx + 145, cy + 145)], fill=(238, 198, 72, 255), width=26)
    dr2.ellipse((cx - 185, cy - 195, cx - 125, cy - 135), fill=(238, 198, 72, 255))
    for rx, ry in ((cx + 115, cy - 125), (cx - 115, cy + 65)):
        dr2.ellipse((rx - 44, ry - 44, rx + 44, ry + 44), fill=(218, 118, 146, 255), outline=(168, 72, 98, 255), width=4)
        dr2.ellipse((rx - 22, ry - 22, rx + 22, ry + 22), fill=(242, 164, 184, 255))
    fb = load_font(86, bold=True)
    fs = load_font(36, bold=False)
    for txt, fnt, y0, col in [
        ("A  \u039e  \u0394", fb, 715, (238, 198, 72, 255)),
        ("ALPHA ETA  \u2022  PURDUE  \u2022  1921", fs, 840, (226, 232, 240, 255)),
    ]:
        bb = dr2.textbbox((0, 0), txt, font=fnt)
        dr2.text(((w2 - (bb[2] - bb[0])) // 2, y0), txt, font=fnt, fill=col)
    im2.save(OUT / "AXD_Crest_Tex.png")

    # (3) Framed Alpha Eta Sisterhood Composite Portrait Board
    w3, h3 = 1024, 680
    im3 = Image.new("RGBA", (w3, h3), (242, 238, 228, 255))
    dr3 = ImageDraw.Draw(im3)
    dr3.rectangle((18, 18, w3 - 18, h3 - 18), outline=(20, 44, 88, 255), width=14)
    dr3.rectangle((38, 38, w3 - 38, h3 - 38), outline=(206, 168, 60, 255), width=5)
    f_hdr = load_font(33, bold=True)
    f_sub = load_font(23, bold=False)
    hdr_t = "ALPHA XI DELTA  \u2022  ALPHA ETA CHAPTER"
    bb = dr3.textbbox((0, 0), hdr_t, font=f_hdr)
    dr3.text(((w3 - (bb[2] - bb[0])) // 2, 56), hdr_t, font=f_hdr, fill=(20, 44, 88, 255))
    sub_t = "PURDUE UNIVERSITY  \u2022  WEST LAFAYETTE, INDIANA"
    bb2 = dr3.textbbox((0, 0), sub_t, font=f_sub)
    dr3.text(((w3 - (bb2[2] - bb2[0])) // 2, 110), sub_t, font=f_sub, fill=(140, 108, 36, 255))
    pal = [(42, 74, 126), (72, 116, 168), (56, 86, 134), (88, 124, 162)]
    for row in range(3):
        for col in range(8):
            px0 = 88 + col * 110
            py0 = 170 + row * 152
            dr3.rectangle((px0, py0, px0 + 82, py0 + 108), fill=pal[(row + col) % 4], outline=(196, 162, 68, 255), width=3)
            dr3.ellipse((px0 + 25, py0 + 18, px0 + 57, py0 + 52), fill=(224, 194, 170, 255))
            dr3.chord((px0 + 12, py0 + 56, px0 + 70, py0 + 114), 180, 360, fill=(28, 42, 72, 255))
            dr3.rectangle((px0 + 6, py0 + 114, px0 + 76, py0 + 122), fill=(110, 106, 98, 255))
    im3.save(OUT / "AXD_Composite_Tex.png")
    print("Generated all 3 AXD textures in", OUT)


if __name__ == "__main__":
    main()
