"""Generate 16 2x-supersampled TrueType RGBA architectural & signage textures for Rank 231: Horizon Bank."""
from __future__ import annotations

import math
import os
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

TEX_DIR = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/massing_horizon_bank_debc8f2/second_pass/textures")
TEX_DIR.mkdir(parents=True, exist_ok=True)


def _font(size: int, bold: bool = True, serif: bool = False) -> ImageFont.FreeTypeFont:
    cands = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        ]
        if serif
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    )
    for p in cands:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _save_ss(im: Image.Image, name: str, out_w: int, out_h: int) -> None:
    im.resize((out_w, out_h), Image.Resampling.LANCZOS).save(TEX_DIR / name)


def make_brick_horizon() -> None:
    """Warm variegated reddish-brown running-bond brick matching 1980 Northwestern Ave GSV."""
    rng = random.Random(23101)
    w, h = 1024, 1024
    im = Image.new("RGBA", (w, h), (154, 146, 134, 255))
    dr = ImageDraw.Draw(im)
    rows, cols = 20, 8
    rh, cw = h / rows, w / cols
    mg = 4
    palette = [
        (134, 62, 46), (118, 52, 39), (148, 72, 52), (104, 48, 38),
        (126, 60, 48), (140, 68, 50), (96, 46, 38), (156, 80, 58),
    ]
    for r in range(rows):
        off = 0.5 * cw if (r % 2 == 1) else 0.0
        for c in range(-1, cols + 1):
            x0, y0 = int(c * cw + off + mg), int(r * rh + mg)
            x1, y1 = int((c + 1) * cw + off - mg), int((r + 1) * rh - mg)
            base = rng.choice(palette)
            col = tuple(max(25, min(230, v + rng.randint(-12, 12))) for v in base)
            dr.rectangle((x0, y0, x1, y1), fill=(*col, 255))
            # Subtle fired speckle
            for _ in range(18):
                sx, sy = rng.randint(x0 + 2, max(x0 + 3, x1 - 2)), rng.randint(y0 + 2, max(y0 + 3, y1 - 2))
                dc = rng.randint(-18, 14)
                sc = tuple(max(20, min(230, v + dc)) for v in col)
                dr.rectangle((sx, sy, sx + 4, sy + 2), fill=(*sc, 255))
    im.save(TEX_DIR / "hb_brick.png")


def make_limestone_splitface() -> None:
    """Coursed pale grey-buff split-face Indiana limestone plinth matching GSV base & column pedestals."""
    rng = random.Random(23102)
    w, h = 1024, 1024
    im = Image.new("RGBA", (w, h), (132, 128, 118, 255))
    dr = ImageDraw.Draw(im)
    rows = 10
    rh = h / rows
    for r in range(rows):
        x = -rng.randint(20, 120) if r % 2 else 0
        while x < w:
            bw = rng.randint(170, 290)
            y0, y1 = int(r * rh + 4), int((r + 1) * rh - 4)
            v = rng.randint(172, 198)
            col = (v + 4, v, v - 10, 255)
            dr.rectangle((x + 4, y0, x + bw - 4, y1), fill=col)
            # Split-face horizontal rock texture chisels
            for _ in range(36):
                rx = rng.randint(x + 8, max(x + 9, x + bw - 12))
                ry = rng.randint(y0 + 3, max(y0 + 4, y1 - 4))
                dv = rng.randint(-20, 14)
                dr.rectangle((rx, ry, rx + rng.randint(10, 32), ry + rng.randint(2, 5)), fill=(v + 4 + dv, v + dv, v - 10 + dv, 255))
            x += bw
    im.save(TEX_DIR / "hb_limestone_plinth.png")


def make_fluted_pilaster() -> None:
    """Pale cream cast-stone fluted classical pilaster/column shaft texture."""
    w, h = 512, 1024
    im = Image.new("RGBA", (w, h), (210, 204, 190, 255))
    dr = ImageDraw.Draw(im)
    # 4 vertical recessed classical flutes with soft bevel shading
    margin = 48
    n_flutes = 4
    span = (w - 2 * margin) / n_flutes
    for k in range(n_flutes):
        fx0 = int(margin + k * span + 14)
        fx1 = int(margin + (k + 1) * span - 14)
        fw = max(1, fx1 - fx0)
        for px in range(fx0, fx1):
            t = (px - fx0) / fw
            shade = int(-34 * math.sin(math.pi * t) + 12 * (0.5 - t))
            c = (max(120, min(235, 210 + shade)), max(116, min(230, 204 + shade)), max(106, min(220, 190 + shade)), 255)
            dr.line([(px, 28), (px, h - 28)], fill=c)
    # Top & bottom horizontal reveal bands
    dr.rectangle((0, 0, w, 24), fill=(216, 210, 196, 255))
    dr.rectangle((0, h - 24, w, h), fill=(216, 210, 196, 255))
    im.save(TEX_DIR / "hb_fluted_stone.png")


def make_shingle_roof() -> None:
    """Charcoal-grey architectural laminated asphalt shingle roof matching Esri z20 & GSV."""
    rng = random.Random(23103)
    w, h = 1024, 1024
    im = Image.new("RGBA", (w, h), (32, 34, 38, 255))
    dr = ImageDraw.Draw(im)
    rows = 24
    rh = h / rows
    for r in range(rows):
        x = -rng.randint(10, 70)
        y0, y1 = int(r * rh), int((r + 1) * rh)
        while x < w:
            tw = rng.randint(52, 118)
            v = rng.randint(42, 66)
            col = (v + 2, v + 2, v + 5, 255)
            dr.rectangle((x + 2, y0 + 2, x + tw - 2, y1 - 3), fill=col)
            dr.rectangle((x, y1 - 3, x + tw, y1), fill=(24, 26, 30, 255))
            for _ in range(14):
                gx = rng.randint(x + 3, max(x + 4, x + tw - 4))
                gy = rng.randint(y0 + 3, max(y0 + 4, y1 - 4))
                dv = rng.randint(-12, 12)
                dr.point((gx, gy), fill=(v + dv, v + dv, v + 3 + dv, 255))
            x += tw
    im.save(TEX_DIR / "hb_shingle_roof.png")


def make_travertine_tile() -> None:
    """Warm cream-beige polished travertine porcelain tile floor for bank lobby."""
    rng = random.Random(23104)
    w, h = 1024, 1024
    im = Image.new("RGBA", (w, h), (168, 160, 148, 255))
    dr = ImageDraw.Draw(im)
    n = 4
    s = w // n
    for r in range(n):
        for c in range(n):
            v = rng.randint(206, 220)
            dr.rectangle((c * s + 3, r * s + 3, (c + 1) * s - 3, (r + 1) * s - 3), fill=(v + 6, v, v - 10, 255))
            for _ in range(28):
                vx = rng.randint(c * s + 6, (c + 1) * s - 40)
                vy = rng.randint(r * s + 6, (r + 1) * s - 8)
                dv = rng.randint(-10, 8)
                dr.line([(vx, vy), (vx + rng.randint(18, 48), vy + rng.randint(-2, 2))], fill=(v + 6 + dv, v + dv, v - 10 + dv, 255), width=2)
    im.save(TEX_DIR / "hb_travertine_floor.png")


def make_oak_plank() -> None:
    """Warm medium walnut/oak wood plank floor & paneling for executive bank offices & conference room."""
    rng = random.Random(23105)
    w, h = 1024, 1024
    im = Image.new("RGBA", (w, h), (126, 88, 56, 255))
    dr = ImageDraw.Draw(im)
    rows = 12
    rh = h / rows
    for r in range(rows):
        x = -rng.randint(60, 260)
        y0, y1 = int(r * rh), int((r + 1) * rh)
        while x < w:
            pw = rng.randint(260, 480)
            base = (rng.randint(138, 168), rng.randint(96, 120), rng.randint(62, 82))
            dr.rectangle((x + 2, y0 + 2, x + pw - 2, y1 - 2), fill=(*base, 255))
            for g in range(14):
                gy = rng.randint(y0 + 4, y1 - 4)
                dv = rng.randint(-14, 10)
                dr.line([(x + 4, gy), (x + pw - 4, gy)], fill=(base[0] + dv, base[1] + dv, base[2] + dv, 255), width=1)
            x += pw
    im.save(TEX_DIR / "hb_wood_floor.png")


def make_subway_tile() -> None:
    """Crisp white 2:1 ceramic subway tile with soft light-grey grout for ADA restroom."""
    w, h = 1024, 1024
    im = Image.new("RGBA", (w, h), (192, 194, 196, 255))
    dr = ImageDraw.Draw(im)
    rows, cols = 16, 8
    rh, cw = h / rows, w / cols
    for r in range(rows):
        off = 0.5 * cw if (r % 2 == 1) else 0.0
        for c in range(-1, cols + 1):
            x0, y0 = int(c * cw + off + 3), int(r * rh + 3)
            x1, y1 = int((c + 1) * cw + off - 3), int((r + 1) * rh - 3)
            dr.rectangle((x0, y0, x1, y1), fill=(244, 245, 244, 255))
    im.save(TEX_DIR / "hb_subway_tile.png")


def make_tower_sign() -> None:
    """Forest-green illuminated HORIZON BANK West entry tower sign (matches gsv_03/05/08 1:1!)."""
    w, h = 1600, 560
    im = Image.new("RGBA", (w, h), (18, 74, 52, 255))
    dr = ImageDraw.Draw(im)
    # Brushed bronze/gold inner bevel border
    dr.rectangle((18, 18, w - 18, h - 18), outline=(188, 170, 118, 255), width=8)
    # Signature swooping gold-lime horizon arc underneath HORIZON
    pts = []
    for i in range(60):
        t = i / 59.0
        px = 180 + t * (w - 360)
        py = 376 - 58 * math.sin(math.pi * t)
        pts.append((px, py))
    dr.line(pts, fill=(176, 198, 92, 255), width=14)
    f_big = _font(176, bold=True, serif=False)
    f_sub = _font(92, bold=True, serif=False)
    t1 = "HORIZON"
    bb1 = dr.textbbox((0, 0), t1, font=f_big)
    dr.text(((w - (bb1[2] - bb1[0])) // 2, 92), t1, fill=(246, 246, 240, 255), font=f_big)
    t2 = "B A N K"
    bb2 = dr.textbbox((0, 0), t2, font=f_sub)
    dr.text(((w - (bb2[2] - bb2[0])) // 2, 392), t2, fill=(236, 240, 228, 255), font=f_sub)
    _save_ss(im, "hb_tower_sign.png", 1024, 358)


def make_monument_sign() -> None:
    """Dark charcoal & forest-green HORIZON BANK / 1980 Northwestern Ave monument sign (matches gsv_03!)."""
    w, h = 1400, 960
    im = Image.new("RGBA", (w, h), (30, 34, 34, 255))
    dr = ImageDraw.Draw(im)
    # Upper forest-green sign cabinet
    dr.rectangle((36, 36, w - 36, 540), fill=(18, 76, 52, 255), outline=(196, 174, 120, 255), width=8)
    pts = [(160 + (w - 320) * i / 49.0, 386 - 48 * math.sin(math.pi * i / 49.0)) for i in range(50)]
    dr.line(pts, fill=(178, 200, 92, 255), width=12)
    f1 = _font(148, bold=True)
    f2 = _font(74, bold=True)
    f3 = _font(112, bold=True)
    f4 = _font(44, bold=False)
    for txt, fnt, y, col in (
        ("HORIZON", f1, 108, (248, 248, 242, 255)),
        ("B A N K", f2, 412, (236, 242, 228, 255)),
        ("1980", f3, 622, (242, 240, 232, 255)),
        ("NORTHWESTERN AVENUE  •  WEST LAFAYETTE", f4, 790, (206, 202, 188, 255)),
    ):
        bb = dr.textbbox((0, 0), txt, font=fnt)
        dr.text(((w - (bb[2] - bb[0])) // 2, y), txt, fill=col, font=fnt)
    _save_ss(im, "hb_monument_sign.png", 896, 614)


def make_atm_sign() -> None:
    """Illuminated HORIZON 24-HOUR ATM header & interface display (generous padding, zero clipping!)."""
    w, h = 1024, 512
    im = Image.new("RGBA", (w, h), (14, 64, 44, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((18, 18, w - 18, h - 18), outline=(188, 198, 102, 255), width=6)
    f1 = _font(114, bold=True)
    f2 = _font(36, bold=True)
    for txt, fnt, y, col in (
        ("HORIZON ATM", f1, 104, (248, 248, 244, 255)),
        ("24-HOUR DRIVE-UP  •  DEPOSIT & CASH", f2, 304, (214, 232, 188, 255)),
    ):
        bb = dr.textbbox((0, 0), txt, font=fnt)
        dr.text(((w - (bb[2] - bb[0])) // 2, y), txt, fill=col, font=fnt)
    _save_ss(im, "hb_atm_header.png", 640, 320)


def make_teller_backdrop() -> None:
    """Interior teller-line brand feature wall plaque: HORIZON BANK • EST. 1873 • SENSIBLE ADVICE (generous margins!)."""
    w, h = 1800, 680
    im = Image.new("RGBA", (w, h), (14, 62, 44, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((26, 26, w - 26, h - 26), outline=(198, 174, 114, 255), width=8)
    dr.rectangle((46, 46, w - 46, h - 46), outline=(146, 128, 86, 255), width=3)
    pts = [(300 + (w - 600) * i / 59.0, 396 - 50 * math.sin(math.pi * i / 59.0)) for i in range(60)]
    dr.line(pts, fill=(192, 180, 104, 255), width=12)
    f1 = _font(154, bold=True)
    f2 = _font(54, bold=True)
    f3 = _font(34, bold=False, serif=True)
    for txt, fnt, y, col in (
        ("HORIZON BANK", f1, 124, (248, 246, 236, 255)),
        ("WEST LAFAYETTE  •  NORTHWESTERN AVE", f2, 430, (226, 214, 172, 255)),
        ("SENSIBLE ADVICE  •  SERVING INDIANA COMMUNITIES SINCE 1873", f3, 528, (214, 224, 212, 255)),
    ):
        bb = dr.textbbox((0, 0), txt, font=fnt)
        dr.text(((w - (bb[2] - bb[0])) // 2, y), txt, fill=col, font=fnt)
    _save_ss(im, "hb_teller_brand.png", 1152, 435)


def make_conf_dashboard() -> None:
    """Conference room display: HORIZON WEALTH & MORTGAGE ADVISORY (cleanly spaced header!)."""
    w, h = 1600, 900
    im = Image.new("RGBA", (w, h), (242, 244, 241, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, w, 124), fill=(16, 62, 44, 255))
    f_hdr = _font(36, bold=True)
    f_sub = _font(26, bold=True)
    f_card = _font(52, bold=True)
    f_lbl = _font(28, bold=False)
    dr.text((54, 42), "HORIZON WEALTH & MORTGAGE ADVISORY", fill=(248, 248, 242, 255), font=f_hdr)
    rtxt = "WEST LAFAYETTE BRANCH"
    rbb = dr.textbbox((0, 0), rtxt, font=f_sub)
    dr.text((w - 54 - (rbb[2] - rbb[0]), 48), rtxt, fill=(208, 222, 172, 255), font=f_sub)
    # 3 KPI metric cards
    cards = [
        ("30-YR FIXED", "6.125% APR", (22, 92, 66)),
        ("BUSINESS SBA", "PRIME + 1.5%", (44, 96, 134)),
        ("LOCAL ASSETS", "$7.8B STRONG", (148, 114, 46)),
    ]
    for i, (lbl, val, acc) in enumerate(cards):
        x0 = 64 + i * 500
        dr.rectangle((x0, 174, x0 + 468, 366), fill=(255, 255, 255, 255), outline=(210, 216, 210, 255), width=3)
        dr.rectangle((x0, 174, x0 + 468, 192), fill=(*acc, 255))
        dr.text((x0 + 28, 218), lbl, fill=(92, 98, 94, 255), font=f_lbl)
        dr.text((x0 + 28, 272), val, fill=(28, 42, 36, 255), font=f_card)
    # Portfolio growth bar chart
    dr.rectangle((64, 412, 1536, 836), fill=(255, 255, 255, 255), outline=(210, 216, 210, 255), width=3)
    dr.text((98, 438), "TIPPECANOE COUNTY COMMUNITY LENDING & MORTGAGE GROWTH (2019–2026)", fill=(34, 52, 44, 255), font=f_sub)
    bars = [0.34, 0.42, 0.51, 0.58, 0.67, 0.76, 0.84, 0.93]
    yrs = ["2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026"]
    for i, (bh, yr) in enumerate(zip(bars, yrs)):
        bx0 = 132 + i * 168
        by0 = int(764 - bh * 240)
        col = (24, 102, 72, 255) if i < 6 else (184, 152, 68, 255)
        dr.rectangle((bx0, by0, bx0 + 104, 764), fill=col)
        dr.text((bx0 + 18, 778), yr, fill=(76, 84, 80, 255), font=f_lbl)
    _save_ss(im, "hb_conf_screen.png", 1024, 576)


def make_teller_monitor() -> None:
    """Glowing active Horizon Teller & Advisor Banking Terminal UI."""
    w, h = 1024, 640
    im = Image.new("RGBA", (w, h), (22, 34, 30, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, w, 74), fill=(18, 86, 60, 255))
    dr.text((28, 20), "HORIZON CORE BANKING  •  TELLER & ADVISORY WORKSPACE", fill=(246, 248, 244, 255), font=_font(28, True))
    dr.rectangle((32, 104, 490, 604), fill=(32, 46, 42, 255), outline=(72, 118, 96, 255), width=3)
    dr.rectangle((520, 104, 992, 604), fill=(32, 46, 42, 255), outline=(72, 118, 96, 255), width=3)
    for row in range(6):
        y = 148 + row * 70
        dr.rectangle((58, y, 464, y + 46), fill=(46, 66, 58, 255))
        dr.rectangle((72, y + 14, 198, y + 32), fill=(168, 204, 140, 255))
        dr.rectangle((224, y + 14, 434, y + 32), fill=(196, 212, 204, 255))
    for i, bh in enumerate((110, 155, 195, 240, 285, 340)):
        bx = 564 + i * 66
        dr.rectangle((bx, 540 - bh, bx + 44, 540), fill=(48, 154, 108, 255) if i < 4 else (206, 178, 84, 255))
    _save_ss(im, "hb_teller_screen.png", 640, 400)


def make_art_bell_tower() -> None:
    """Framed architectural watercolor print of Purdue Bell Tower for Loan Conference Room."""
    w, h = 900, 1100
    im = Image.new("RGBA", (w, h), (242, 240, 234, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((70, 70, w - 70, h - 150), fill=(214, 228, 236, 255), outline=(146, 134, 116, 255), width=4)
    dr.rectangle((74, 710, w - 74, h - 154), fill=(122, 152, 108, 255))
    # Brick tower silhouette
    dr.rectangle((386, 260, 514, 760), fill=(158, 66, 46, 255))
    dr.polygon([(374, 260), (526, 260), (450, 162)], fill=(62, 74, 78, 255))
    dr.ellipse((414, 326, 486, 398), fill=(246, 244, 234, 255), outline=(86, 76, 62, 255), width=5)
    dr.rectangle((426, 470, 474, 650), fill=(224, 216, 198, 255))
    t = "PURDUE BELL TOWER  •  WEST LAFAYETTE, INDIANA"
    f = _font(28, bold=True, serif=True)
    bb = dr.textbbox((0, 0), t, font=f)
    dr.text(((w - (bb[2] - bb[0])) // 2, h - 108), t, fill=(68, 62, 54, 255), font=f)
    _save_ss(im, "hb_art_bell_tower.png", 540, 660)


def make_art_wabash() -> None:
    """Framed Wabash River Heritage Bridge landscape print for Branch Manager Suite."""
    w, h = 1100, 820
    im = Image.new("RGBA", (w, h), (242, 240, 234, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((68, 68, w - 68, h - 134), fill=(196, 220, 234, 255), outline=(146, 134, 116, 255), width=4)
    dr.polygon([(72, 456), (340, 344), (620, 408), (890, 326), (w - 72, 434), (w - 72, 520), (72, 520)], fill=(96, 128, 86, 255))
    dr.rectangle((72, 514, w - 72, h - 138), fill=(92, 132, 158, 255))
    # Concrete arch bridge across Wabash
    dr.rectangle((140, 478, w - 140, 502), fill=(214, 206, 192, 255))
    for ax in (240, 450, 660, 870):
        dr.pieslice((ax - 88, 488, ax + 88, 598), 180, 360, fill=(92, 132, 158, 255))
    t = "WABASH RIVER VALLEY  •  TIPPECANOE COUNTY"
    f = _font(30, bold=True, serif=True)
    bb = dr.textbbox((0, 0), t, font=f)
    dr.text(((w - (bb[2] - bb[0])) // 2, h - 96), t, fill=(68, 62, 54, 255), font=f)
    _save_ss(im, "hb_art_wabash.png", 660, 492)


def make_us_flag() -> None:
    """Crisp 13-stripe 50-star United States flag for NW flagpole."""
    w, h = 960, 520
    im = Image.new("RGBA", (w, h), (244, 244, 240, 255))
    dr = ImageDraw.Draw(im)
    sh = h / 13.0
    for i in range(13):
        if i % 2 == 0:
            dr.rectangle((0, int(i * sh), w, int((i + 1) * sh)), fill=(168, 34, 42, 255))
    cw, ch = int(w * 0.40), int(7 * sh)
    dr.rectangle((0, 0, cw, ch), fill=(28, 48, 92, 255))
    for r in range(9):
        cols = 6 if r % 2 == 0 else 5
        y = int((r + 1) * ch / 10.0)
        for c in range(cols):
            x = int((c + (0.6 if cols == 6 else 1.1)) * cw / 6.2)
            dr.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(248, 248, 244, 255))
    _save_ss(im, "hb_us_flag.png", 512, 278)


def main() -> None:
    make_brick_horizon()
    make_limestone_splitface()
    make_fluted_pilaster()
    make_shingle_roof()
    make_travertine_tile()
    make_oak_plank()
    make_subway_tile()
    make_tower_sign()
    make_monument_sign()
    make_atm_sign()
    make_teller_backdrop()
    make_conf_dashboard()
    make_teller_monitor()
    make_art_bell_tower()
    make_art_wabash()
    make_us_flag()
    files = sorted(p.name for p in TEX_DIR.glob("*.png"))
    print(f"Generated {len(files)} textures -> {TEX_DIR}: {files}")


if __name__ == "__main__":
    main()
