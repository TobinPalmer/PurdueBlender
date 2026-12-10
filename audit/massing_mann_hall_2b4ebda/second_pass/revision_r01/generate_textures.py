#!/usr/bin/env python3
"""Generate 8 high-resolution 2x-supersampled antialiased RGBA textures for R156 Mann Hall (MANN)."""
from __future__ import annotations

import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path("/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_mann_hall_2b4ebda/second_pass/revision_r01/textures")
OUT_DIR.mkdir(parents=True, exist_ok=True)

FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"
FONT_SERIF = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
FONT_SANS = "/System/Library/Fonts/Supplemental/Arial.ttf"


def _font(path: str, size: int) -> ImageFont.FreeTypeFont:
    for p in (path, FONT_BOLD, FONT_SANS):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def draw_centered(dr: ImageDraw.ImageDraw, cx: float, cy: float, text: str, font, fill,
                  stroke_width: int = 0, stroke_fill=None):
    bb = dr.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    dr.text((cx - tw * 0.5 - bb[0], cy - th * 0.5 - bb[1]), text, font=font, fill=fill,
            stroke_width=stroke_width, stroke_fill=stroke_fill)


def save_aa(im: Image.Image, name: str, size: tuple[int, int]):
    out = im.resize(size, Image.Resampling.LANCZOS)
    p = OUT_DIR / name
    out.save(p, "PNG")
    print(f"SAVED {name} {size}")


def make_f2_geo_carpet():
    """P07: Signature Brenner Design geometric tan / warm-brown / dusty-blue interlocking carpet tile (seamless, zero scanlines!)."""
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (210, 186, 156, 255))
    dr = ImageDraw.Draw(im, "RGBA")
    rng = random.Random(15601)
    # Interlocking warm cocoa-brown architectural rectangular blocks matching P07
    brown_rects = [
        (0, 40, 340, 260), (260, 180, 560, 420), (500, 20, 860, 220), (780, 160, 1024, 460),
        (0, 340, 220, 620), (140, 520, 480, 760), (420, 400, 720, 660), (660, 540, 960, 820),
        (40, 780, 380, 1000), (320, 720, 620, 960), (580, 820, 920, 1024), (860, 700, 1024, 920),
    ]
    for x0, y0, x1, y1 in brown_rects:
        c = rng.choice([(148, 118, 94, 255), (160, 128, 102, 255), (138, 108, 86, 255)])
        dr.rectangle([x0, y0, x1, y1], fill=c)
    tan_bars = [
        (180, 100, 460, 180), (620, 110, 920, 185), (90, 430, 360, 515),
        (520, 460, 820, 545), (220, 690, 520, 770), (700, 760, 980, 845),
        (110, 880, 390, 955),
    ]
    for x0, y0, x1, y1 in tan_bars:
        dr.rectangle([x0, y0, x1, y1], fill=(218, 194, 164, 255))
    # Subtle soft dusty-slate-blue organic highlights inside brown blocks (blended gently via RGBA!)
    for _ in range(70):
        cx = rng.randint(40, W - 40)
        cy = rng.randint(40, H - 40)
        rx = rng.randint(18, 44)
        ry = rng.randint(12, 26)
        dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(118, 146, 160, 95))
    save_aa(im, "MANN_F2_Geo_Carpet.png", (512, 512))


def make_f1_blue_carpet():
    """P08: Speckled slate-blue / warm-grey commercial carpet tile (seamless!)."""
    W, H = 1024, 1024
    im = Image.new("RGBA", (W, H), (112, 128, 138, 255))
    dr = ImageDraw.Draw(im, "RGBA")
    rng = random.Random(15602)
    for _ in range(900):
        x = rng.randint(0, W - 40)
        y = rng.randint(0, H - 40)
        w = rng.randint(12, 56)
        h = rng.randint(12, 56)
        col = rng.choice([
            (92, 112, 126, 95), (128, 140, 148, 90),
            (146, 142, 130, 75), (82, 104, 118, 85),
        ])
        dr.rectangle([x, y, x + w, y + h], fill=col)
    for p in (0, 512):
        dr.line([(p, 0), (p, H)], fill=(76, 88, 96, 65), width=3)
        dr.line([(0, p), (W, p)], fill=(76, 88, 96, 65), width=3)
    save_aa(im, "MANN_F1_Blue_Carpet.png", (512, 512))


def make_lobby_plaque():
    """Brushed bronze & dark slate Mann Hall Discovery Park dedication plaque (H1)."""
    W, H = 2048, 1024
    im = Image.new("RGBA", (W, H), (34, 38, 42, 255))
    dr = ImageDraw.Draw(im)
    gold = (206, 184, 136, 255)
    cream = (242, 238, 226, 255)
    dr.rectangle([36, 36, W - 36, H - 36], outline=gold, width=14)
    dr.rectangle([62, 62, W - 62, H - 62], outline=(120, 108, 82, 255), width=4)
    draw_centered(dr, W * 0.5, 190, "PURDUE UNIVERSITY  •  DISCOVERY PARK", _font(FONT_BOLD, 62), gold)
    dr.line([(260, 265), (W - 260, 265)], fill=gold, width=6)
    draw_centered(dr, W * 0.5, 420, "GERALD D. AND EDNA E. MANN HALL", _font(FONT_SERIF, 86), cream)
    draw_centered(dr, W * 0.5, 575, "PURDUE APPLIED RESEARCH INSTITUTE (PARI)", _font(FONT_BOLD, 54), gold)
    draw_centered(dr, W * 0.5, 695, "INTERDISCIPLINARY RESEARCH IN HEALTHCARE, SYSTEMS & HYPERSONICS", _font(FONT_SANS, 40), (205, 210, 214, 255))
    dr.line([(480, 785), (W - 480, 785)], fill=(120, 108, 82, 255), width=4)
    draw_centered(dr, W * 0.5, 865, "DEDICATED MAY 15, 2007  •  DESIGNED BY BRENNER DESIGN INC.", _font(FONT_SERIF, 42), gold)
    save_aa(im, "MANN_Lobby_Plaque.png", (1024, 512))


def make_pari_screen():
    """Widescreen PARI / Discovery Park conference & research briefing display."""
    W, H = 2048, 1152
    im = Image.new("RGBA", (W, H), (16, 24, 34, 255))
    dr = ImageDraw.Draw(im)
    gold = (206, 184, 136, 255)
    cyan = (64, 198, 224, 255)
    dr.rectangle([0, 0, W, 165], fill=(22, 30, 40, 255))
    dr.rectangle([0, 165, W, 177], fill=gold)
    draw_centered(dr, W * 0.5, 82, "PURDUE APPLIED RESEARCH INSTITUTE  •  MANN HALL", _font(FONT_BOLD, 56), gold)
    # Left panel: Hypersonic / Systems CFD flow chart
    dr.rectangle([80, 235, 1160, 1055], fill=(22, 34, 48, 255), outline=(60, 88, 112, 255), width=4)
    draw_centered(dr, 620, 295, "MACH 6.2 AEROTHERMAL & SYSTEMS TELEMETRY", _font(FONT_BOLD, 38), cyan)
    for gy in range(360, 990, 90):
        dr.line([(130, gy), (1110, gy)], fill=(40, 58, 76, 255), width=2)
    pts1 = [(140, 880), (280, 780), (420, 650), (580, 520), (740, 480), (900, 420), (1080, 395)]
    pts2 = [(140, 920), (280, 860), (420, 790), (580, 740), (740, 660), (900, 610), (1080, 565)]
    dr.line(pts1, fill=cyan, width=10)
    dr.line(pts2, fill=(238, 152, 54, 255), width=10)
    # Right panel: Building program metrics
    dr.rectangle([1220, 235, 1968, 1055], fill=(22, 34, 48, 255), outline=(60, 88, 112, 255), width=4)
    draw_centered(dr, 1594, 295, "ACTIVE RESEARCH CENTERS", _font(FONT_BOLD, 38), gold)
    cards = [
        ("MANN 153", "DCTC Systems Lab", (64, 198, 224, 255)),
        ("MANN 154", "Applied Hypersonics", (238, 152, 54, 255)),
        ("MANN 166", "Peraton Labs", (84, 204, 142, 255)),
        ("MANN 225", "PARI Admin & GDI", gold),
    ]
    for i, (rm, nm, col) in enumerate(cards):
        y0 = 360 + i * 165
        dr.rectangle([1265, y0, 1923, y0 + 135], fill=(30, 44, 62, 255), outline=col, width=4)
        dr.text((1300, y0 + 22), rm, font=_font(FONT_BOLD, 38), fill=col)
        dr.text((1300, y0 + 74), nm, font=_font(FONT_SANS, 34), fill=(232, 236, 240, 255))
    save_aa(im, "MANN_PARI_Screen.png", (1024, 576))


def make_telemetry_screen():
    """Dual-pane CAD / simulation workstation monitor texture."""
    W, H = 1024, 576
    im = Image.new("RGBA", (W, H), (18, 22, 30, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 62], fill=(28, 36, 48, 255))
    dr.text((28, 14), "PARI WORKSTATION  |  CFD & SENSOR ANALYTICS", font=_font(FONT_BOLD, 28), fill=(206, 184, 136, 255))
    dr.rectangle([28, 86, 560, 544], fill=(14, 26, 36, 255), outline=(64, 180, 210, 255), width=3)
    for k in range(8):
        r = 30 + k * 24
        dr.ellipse([294 - r, 315 - r * 0.65, 294 + r, 315 + r * 0.65], outline=(48 + k * 20, 140 + k * 12, 220 - k * 14, 255), width=4)
    dr.rectangle([588, 86, 996, 544], fill=(24, 30, 40, 255), outline=(90, 102, 118, 255), width=3)
    for i in range(6):
        by = 130 + i * 64
        bw = 140 + (i * 47) % 210
        col = (64, 198, 224, 255) if i % 2 == 0 else (232, 162, 66, 255)
        dr.rectangle([620, by, 620 + bw, by + 34], fill=col)
    save_aa(im, "MANN_Telemetry_Screen.png", (512, 288))


def make_whiteboard():
    """Clean research glass whiteboard with block diagram & equations."""
    W, H = 1600, 800
    im = Image.new("RGBA", (W, H), (242, 246, 248, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([16, 16, W - 16, H - 16], outline=(170, 182, 190, 255), width=8)
    dr.text((70, 54), "MANN HALL — SYSTEMS ARCHITECTURE & THERMAL MODEL", font=_font(FONT_BOLD, 44), fill=(32, 54, 78, 255))
    dr.line([(70, 118), (1180, 118)], fill=(48, 128, 178, 255), width=5)
    boxes = [(110, 200, 420, 350, "SENSOR ARRAY"), (580, 200, 920, 350, "FUSION ENGINE"), (1080, 200, 1460, 350, "CONTROL LOOP")]
    for x0, y0, x1, y1, lbl in boxes:
        dr.rectangle([x0, y0, x1, y1], fill=(228, 238, 246, 255), outline=(36, 92, 144, 255), width=6)
        draw_centered(dr, 0.5 * (x0 + x1), 0.5 * (y0 + y1), lbl, _font(FONT_BOLD, 34), (24, 46, 72, 255))
    dr.line([(420, 275), (580, 275)], fill=(186, 62, 48, 255), width=8)
    dr.line([(920, 275), (1080, 275)], fill=(186, 62, 48, 255), width=8)
    dr.text((110, 445), "dT/dt = alpha * grad^2(T) + Q_dot / (rho * c_p)", font=_font(FONT_SERIF, 42), fill=(36, 48, 60, 255))
    dr.text((110, 540), "Re = (rho * v * L) / mu  |  M_inf = 6.2  |  T_0 = 1850 K", font=_font(FONT_SANS, 38), fill=(52, 98, 74, 255))
    dr.text((110, 640), "Next Review: PARI / DCTC Joint Briefing — Room 160 (Rotunda)", font=_font(FONT_BOLD, 36), fill=(168, 72, 42, 255))
    save_aa(im, "MANN_Whiteboard.png", (800, 400))


def make_exit_sign():
    W, H = 512, 256
    im = Image.new("RGBA", (W, H), (22, 24, 28, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle([16, 16, W - 16, H - 16], fill=(208, 28, 24, 255), outline=(230, 232, 236, 255), width=10)
    draw_centered(dr, W * 0.5, H * 0.5, "EXIT", _font(FONT_IMPACT, 148), (255, 255, 255, 255))
    save_aa(im, "MANN_Exit_Sign.png", (256, 128))


def make_elev_directory():
    """Brushed aluminum & charcoal Mann Hall elevator lobby directory plaque."""
    W, H = 1024, 1536
    im = Image.new("RGBA", (W, H), (36, 42, 48, 255))
    dr = ImageDraw.Draw(im)
    gold = (206, 184, 136, 255)
    silver = (212, 218, 222, 255)
    dr.rectangle([28, 28, W - 28, H - 28], outline=silver, width=12)
    dr.rectangle([28, 28, W - 28, 260], fill=(24, 28, 34, 255))
    draw_centered(dr, W * 0.5, 112, "MANN HALL", _font(FONT_BOLD, 88), gold)
    draw_centered(dr, W * 0.5, 200, "BUILDING DIRECTORY", _font(FONT_BOLD, 44), silver)
    rows = [
        ("FLOOR 2", "PARI ADMIN & RESEARCH", True),
        ("225 / 225H", "PARI Admin, Security & GDI", False),
        ("266", "Discovery Research Suites", False),
        ("BRIDGE", "Rotunda Mezzanine Lounge", False),
        ("FLOOR 1", "ROTUNDA & LAB WINGS", True),
        ("120", "Building Services", False),
        ("153", "DCTC Systems Lab", False),
        ("154", "Applied Hypersonics", False),
        ("160", "Rotunda Conference Room", False),
        ("166", "Peraton Labs", False),
    ]
    y = 320
    for left, right, is_hdr in rows:
        if is_hdr:
            dr.rectangle([60, y, W - 60, y + 72], fill=(56, 78, 92, 255))
            dr.text((88, y + 14), f"{left}  —  {right}", font=_font(FONT_BOLD, 38), fill=gold)
            y += 96
        else:
            dr.text((88, y + 4), left, font=_font(FONT_BOLD, 38), fill=gold)
            dr.text((350, y + 4), right, font=_font(FONT_SANS, 36), fill=(238, 240, 242, 255))
            dr.line([(72, y + 62), (W - 72, y + 62)], fill=(70, 78, 86, 255), width=2)
            y += 84
    save_aa(im, "MANN_Elev_Directory.png", (512, 768))


if __name__ == "__main__":
    make_f2_geo_carpet()
    make_f1_blue_carpet()
    make_lobby_plaque()
    make_pari_screen()
    make_telemetry_screen()
    make_whiteboard()
    make_exit_sign()
    make_elev_directory()
    print(f"DONE: generated 8 textures in {OUT_DIR}")
