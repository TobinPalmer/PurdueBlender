"""Generate & upgrade crisp custom RGBA textures for R139 Stewart Cooperative House."""
import os
import math
import random
from PIL import Image, ImageDraw, ImageFont

TEX_DIR = os.path.join("audit", "massing_house_1089875810_8c9b95d", "second_pass", "textures")
os.makedirs(TEX_DIR, exist_ok=True)


def load_font(size: int, serif: bool = False, bold: bool = False):
    candidates = []
    if serif and bold:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
        ]
    elif serif:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
        ]
    elif bold:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
    else:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def gen_rug_blue():
    """Richer vintage slate-blue & cream medallion woven rug (inspired by tour_03 & tour_09)."""
    W, H = 1024, 1024
    img = Image.new("RGBA", (W, H), (222, 217, 208, 255))
    d = ImageDraw.Draw(img)
    navy = (64, 86, 112, 255)
    slate = (118, 140, 162, 255)
    pale = (176, 190, 202, 255)
    cream = (228, 224, 215, 255)

    # Outer double border + decorative Greek/diamond trim
    d.rectangle([18, 18, W - 18, H - 18], outline=navy, width=22)
    d.rectangle([50, 50, W - 50, H - 50], outline=slate, width=8)
    d.rectangle([68, 68, W - 68, H - 68], outline=navy, width=4)
    # Small diamond motifs along border band
    for pos in range(96, W - 95, 48):
        for (cx, cy) in [(pos, 38), (pos, H - 38), (38, pos), (W - 38, pos)]:
            d.polygon([(cx, cy - 7), (cx + 7, cy), (cx, cy + 7), (cx - 7, cy)], fill=cream)

    # Subtle lattice background in field
    for x in range(88, W - 80, 64):
        d.line([(x, 84), (x, H - 84)], fill=(208, 204, 196, 255), width=2)
    for y in range(88, H - 80, 64):
        d.line([(84, y), (W - 84, y)], fill=(208, 204, 196, 255), width=2)

    # 3x3 interlocking botanical medallion pattern (matching tour_03 foyer rug!)
    centers = [232, 512, 792]
    for cx in centers:
        for cy in centers:
            # Scalloped outer petals
            for k in range(12):
                ang = k * math.pi / 6.0
                px = cx + int(98 * math.cos(ang))
                py = cy + int(98 * math.sin(ang))
                d.ellipse([px - 22, py - 22, px + 22, py + 22], fill=pale, outline=navy, width=3)
            d.ellipse([cx - 94, cy - 94, cx + 94, cy + 94], fill=cream, outline=navy, width=6)
            d.ellipse([cx - 72, cy - 72, cx + 72, cy + 72], fill=pale, outline=slate, width=4)
            d.ellipse([cx - 46, cy - 46, cx + 46, cy + 46], fill=cream, outline=navy, width=4)
            # 8-point rosette star inside
            for k in range(8):
                ang = k * math.pi / 4.0
                x1, y1 = cx + int(34 * math.cos(ang)), cy + int(34 * math.sin(ang))
                d.line([(cx, cy), (x1, y1)], fill=navy, width=5)
            d.polygon([(cx, cy - 22), (cx + 22, cy), (cx, cy + 22), (cx - 22, cy)], fill=navy)
            d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=cream)

    # Subtle corner diamonds between medallions
    for cx in [372, 652]:
        for cy in [372, 652]:
            d.polygon([(cx, cy - 36), (cx + 36, cy), (cx, cy + 36), (cx - 36, cy)], fill=pale, outline=navy, width=4)
            d.polygon([(cx, cy - 16), (cx + 16, cy), (cx, cy + 16), (cx - 16, cy)], fill=slate)

    # Woven fiber grain overlay for photorealism
    rng = random.Random(1986)
    px = img.load()
    for y in range(0, H, 2):
        for x in range(0, W, 2):
            r, g, b, a = px[x, y]
            delta = rng.randint(-10, 10) + (4 if (x + y) % 4 == 0 else -3)
            nr, ng, nb = max(0, min(255, r + delta)), max(0, min(255, g + delta)), max(0, min(255, b + delta))
            px[x, y] = (nr, ng, nb, 255)
            if x + 1 < W:
                px[x + 1, y] = (nr, ng, nb, 255)

    img.save(os.path.join(TEX_DIR, "STW_RugBlue_Tex.png"))


def gen_laundry_wall():
    """Seamless robin's-egg blue textured wall w/ hand-painted teal bubbles (tour_04!)."""
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (178, 206, 216, 255))
    d = ImageDraw.Draw(img)
    rng = random.Random(42)
    palette = [
        (82, 148, 156, 255),
        (114, 174, 186, 255),
        (68, 134, 144, 255),
        (140, 190, 202, 255),
    ]
    # Scattered organic soap-bubble clusters across upper 80% of wall (wrapping horizontally!)
    bubbles = [
        (78, 92, 28, 0), (118, 142, 42, 1), (168, 108, 18, 2), (205, 290, 26, 1),
        (292, 178, 46, 3), (344, 128, 22, 0), (430, 96, 34, 0), (412, 262, 32, 2),
        (518, 206, 28, 2), (590, 138, 44, 3), (658, 98, 20, 0), (684, 274, 29, 1),
        (762, 188, 42, 2), (824, 118, 26, 1), (912, 168, 40, 0), (968, 108, 22, 2),
        (860, 282, 24, 0), (142, 340, 20, 3), (540, 330, 18, 1), (975, 256, 20, 3),
    ]
    for (bx, by, br, ci) in bubbles:
        col = palette[ci]
        for ox in (0, -W, W):
            d.ellipse([bx + ox - br, by - br, bx + ox + br, by + br], fill=col)

    # Subtle painted plaster texture
    px = img.load()
    for y in range(0, H, 2):
        for x in range(0, W, 2):
            r, g, b, a = px[x, y]
            delta = rng.randint(-6, 6)
            c = (max(0, min(255, r + delta)), max(0, min(255, g + delta)), max(0, min(255, b + delta)), 255)
            px[x, y] = c
    img.save(os.path.join(TEX_DIR, "STW_LaundryWall_Tex.png"))


def gen_memories_art():
    """Framed sign above foyer console: 'The best thing about memories is making them.' (tour_08!)."""
    W, H = 1024, 640
    img = Image.new("RGBA", (W, H), (242, 239, 233, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([20, 20, W - 20, H - 20], outline=(82, 62, 46, 255), width=18)
    d.rectangle([46, 46, W - 46, H - 46], outline=(168, 158, 146, 255), width=3)
    f_sm = load_font(56, serif=True)
    f_big = load_font(104, serif=True, bold=True)
    f_sub = load_font(62, serif=True)
    ink = (56, 54, 52, 255)
    d.text((W // 2, 165), "The best thing about", fill=(104, 98, 92, 255), font=f_sm, anchor="mm")
    d.text((W // 2, 315), "memories", fill=(54, 74, 92, 255), font=f_big, anchor="mm")
    d.text((W // 2, 465), "is making them.", fill=ink, font=f_sub, anchor="mm")
    img.save(os.path.join(TEX_DIR, "STW_MemoriesArt_Tex.png"))


def gen_calendar_board():
    """Kitchen monthly house calendar whiteboard (tour_11!)."""
    W, H = 800, 700
    img = Image.new("RGBA", (W, H), (244, 242, 238, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([16, 16, W - 16, H - 16], outline=(48, 50, 52, 255), width=16)
    f_hdr = load_font(42, serif=True, bold=True)
    f_day = load_font(20, bold=True)
    f_num = load_font(18, bold=True)
    f_ev = load_font(14)
    d.rectangle([32, 32, W - 32, 108], fill=(56, 76, 94, 255))
    d.text((W // 2, 70), "STEWART HOUSE CALENDAR", fill=(246, 244, 240, 255), font=f_hdr, anchor="mm")

    days = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
    x0, y0, x1, y1 = 44, 124, W - 44, H - 40
    cw = (x1 - x0) / 7.0
    ch = (y1 - y0 - 36) / 5.0
    for i, dn in enumerate(days):
        cx = int(x0 + (i + 0.5) * cw)
        d.text((cx, y0 + 18), dn, fill=(52, 62, 72, 255), font=f_day, anchor="mm")
    gy0 = y0 + 36
    for i in range(8):
        x = int(x0 + i * cw)
        d.line([(x, gy0), (x, y1)], fill=(150, 155, 160, 255), width=2)
    for j in range(6):
        y = int(gy0 + j * ch)
        d.line([(x0, y), (x1, y)], fill=(150, 155, 160, 255), width=2)

    events = {
        2: ("House Mtg", (170, 55, 55, 255)),
        5: ("Bible Study", (46, 96, 136, 255)),
        9: ("Work Day", (48, 124, 72, 255)),
        12: ("Bible Study", (46, 96, 136, 255)),
        16: ("House Mtg", (170, 55, 55, 255)),
        19: ("Pizza Night", (184, 104, 34, 255)),
        23: ("Sisterhood", (120, 62, 136, 255)),
        26: ("Bible Study", (46, 96, 136, 255)),
        30: ("House Mtg", (170, 55, 55, 255)),
    }
    for n in range(1, 32):
        idx = n + 1
        r, c = idx // 7, idx % 7
        if r >= 5:
            continue
        bx = int(x0 + c * cw)
        by = int(gy0 + r * ch)
        d.text((bx + 8, by + 6), str(n), fill=(68, 72, 76, 255), font=f_num)
        if n in events:
            txt, col = events[n]
            d.text((bx + 8, by + 34), txt, fill=col, font=f_ev)
    img.save(os.path.join(TEX_DIR, "STW_Calendar_Tex.png"))


def gen_scripture_art():
    """Distinct second framed scripture plaque for Chapter Room & Dining Hall."""
    W, H = 1024, 768
    img = Image.new("RGBA", (W, H), (242, 238, 230, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([28, 28, W - 28, H - 28], outline=(84, 64, 46, 255), width=16)
    d.rectangle([56, 56, W - 56, H - 56], outline=(168, 156, 140, 255), width=3)
    # Minimal cyan-slate ichthys emblem matching Stewart Cooperative sign!
    cx, cy = W // 2, 175
    pts_top = [(cx - 72 + i * 12, cy - int(28 * math.sin(i * math.pi / 9.5))) for i in range(13)]
    pts_bot = [(cx - 72 + i * 12, cy + int(28 * math.sin(i * math.pi / 9.5))) for i in range(13)]
    d.line(pts_top, fill=(78, 142, 158, 255), width=9, joint="curve")
    d.line(pts_bot, fill=(78, 142, 158, 255), width=9, joint="curve")

    f_quote = load_font(62, serif=True)
    f_ref = load_font(36, bold=True)
    f_sub = load_font(28)
    d.text((W // 2, 330), "God is our refuge", fill=(48, 52, 56, 255), font=f_quote, anchor="mm")
    d.text((W // 2, 415), "and strength.", fill=(48, 52, 56, 255), font=f_quote, anchor="mm")
    d.line([(W // 2 - 140, 490), (W // 2 + 140, 490)], fill=(122, 146, 134, 255), width=4)
    d.text((W // 2, 550), "PSALM 46:1  •  FELLOWSHIP & SERVICE", fill=(72, 102, 118, 255), font=f_ref, anchor="mm")
    d.text((W // 2, 620), "Stewart Cooperative House  •  800 Northwestern Ave.", fill=(112, 106, 98, 255), font=f_sub, anchor="mm")
    img.save(os.path.join(TEX_DIR, "STW_ScriptureArt_Tex.png"))


if __name__ == "__main__":
    gen_rug_blue()
    gen_laundry_wall()
    gen_memories_art()
    gen_calendar_board()
    gen_scripture_art()
    print("[OK] Generated 5 crisp RGBA textures in", TEX_DIR)
