"""Generate crisp TrueType RGBA textures for Campus Edge on Pierce (134 Pierce St.)."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path("audit/massing_campus_edge_343e3d8/second_pass/textures")
OUT.mkdir(parents=True, exist_ok=True)


def get_font(size, bold=True):
    cands = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    )
    for p in cands:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def gen_fascia_sign():
    """Iconic 'CAMPUS EDGE ON PIERCE' sign w/ amber-gold square badge on dark architectural backing."""
    W, H = 1024, 256
    img = Image.new("RGBA", (W, H), (36, 38, 42, 255))
    d = ImageDraw.Draw(img)
    # Subtle dark border
    d.rectangle([6, 6, W - 7, H - 7], outline=(78, 82, 90, 255), width=4)
    # Iconic 4-quadrant gold/white graphic square on left
    sq = 152
    x0, y0 = 42, (H - sq) // 2
    half = sq // 2 - 4
    d.rectangle([x0, y0, x0 + half, y0 + half], fill=(228, 166, 36, 255))
    d.rectangle([x0 + half + 8, y0, x0 + sq, y0 + half], fill=(242, 242, 244, 255))
    d.rectangle([x0, y0 + half + 8, x0 + half, y0 + sq], fill=(242, 242, 244, 255))
    d.rectangle([x0 + half + 8, y0 + half + 8, x0 + sq, y0 + sq], fill=(108, 114, 124, 255))
    # Crisp white lettering (auto-fitted with generous right margin -> zero clipping!)
    f1 = get_font(82, bold=True)
    f2 = get_font(34, bold=True)
    title_txt = "CAMPUS EDGE"
    sub_txt = "ON PIERCE  •  134 PIERCE ST."
    d.text((230, 44), title_txt, fill=(248, 248, 250, 255), font=f1)
    d.text((234, 154), sub_txt, fill=(230, 174, 52, 255), font=f2)
    img.save(OUT / "tex_ce_sign_fascia.png")


def gen_se_badge():
    """Signature 4-square gold/white architectural badge at SE parapet & Wood St. podium."""
    S = 512
    img = Image.new("RGBA", (S, S), (58, 62, 68, 255))
    d = ImageDraw.Draw(img)
    pad, gap = 28, 18
    h = (S - 2 * pad - gap) // 2
    d.rectangle([pad, pad, pad + h, pad + h], fill=(228, 166, 36, 255))
    d.rectangle([pad + h + gap, pad, S - pad, pad + h], fill=(242, 242, 244, 255))
    d.rectangle([pad, pad + h + gap, pad + h, S - pad], fill=(242, 242, 244, 255))
    d.rectangle([pad + h + gap, pad + h + gap, S - pad, S - pad], fill=(182, 186, 192, 255))
    img.save(OUT / "tex_ce_badge_se.png")


def gen_lobby_brand():
    """Lobby reception feature wall branding plaque."""
    W, H = 1024, 384
    img = Image.new("RGBA", (W, H), (34, 42, 50, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([16, 16, W - 17, H - 17], outline=(218, 166, 54, 255), width=6)
    # 4-square mark centered top
    sq = 80
    cx = W // 2
    x0, y0 = cx - sq // 2, 42
    h = sq // 2 - 3
    d.rectangle([x0, y0, x0 + h, y0 + h], fill=(228, 166, 36, 255))
    d.rectangle([x0 + h + 6, y0, x0 + sq, y0 + h], fill=(245, 245, 245, 255))
    d.rectangle([x0, y0 + h + 6, x0 + h, y0 + sq], fill=(245, 245, 245, 255))
    d.rectangle([x0 + h + 6, y0 + h + 6, x0 + sq, y0 + sq], fill=(110, 120, 130, 255))
    f1 = get_font(84, bold=True)
    f2 = get_font(36, bold=False)
    for txt, fnt, yy, col in [
        ("CAMPUS EDGE", f1, 148, (248, 248, 250, 255)),
        ("ON PIERCE  •  WEST LAFAYETTE", f2, 268, (228, 174, 56, 255)),
    ]:
        bb = d.textbbox((0, 0), txt, font=fnt)
        d.text(((W - (bb[2] - bb[0])) // 2, yy), txt, fill=col, font=fnt)
    img.save(OUT / "tex_ce_lobby_brand.png")


def gen_pool_rules():
    """Black-and-white 'WARNING NO LIFEGUARD ON DUTY' pool deck rules board (official_gallery_08)."""
    W, H = 768, 512
    img = Image.new("RGBA", (W, H), (22, 24, 28, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([12, 12, W - 13, H - 13], outline=(232, 232, 232, 255), width=6)
    d.rectangle([28, 28, W - 29, 136], fill=(232, 232, 232, 255))
    f_hdr = get_font(54, bold=True)
    f_sub = get_font(34, bold=True)
    f_txt = get_font(26, bold=False)
    for txt, fnt, yy, col in [
        ("WARNING", f_hdr, 34, (22, 24, 28, 255)),
        ("NO LIFEGUARD ON DUTY", f_sub, 94, (22, 24, 28, 255)),
    ]:
        bb = d.textbbox((0, 0), txt, font=fnt)
        d.text(((W - (bb[2] - bb[0])) // 2, yy), txt, fill=col, font=fnt)
    lines = [
        "• SWIM AT YOUR OWN RISK — RESIDENTS & GUESTS ONLY",
        "• NO DIVING, RUNNING, OR GLASS CONTAINERS ON DECK",
        "• HOT TUB MAX TEMPERATURE 104°F — LIMIT 15 MINUTES",
        "• POOL HOURS: 8:00 AM – 10:00 PM DAILY",
        "• EMERGENCY DIAL 911 — CAMPUS EDGE MANAGEMENT",
    ]
    for i, ln in enumerate(lines):
        d.text((42, 172 + i * 58), ln, fill=(238, 238, 242, 255), font=f_txt)
    img.save(OUT / "tex_ce_pool_rules.png")


def gen_whiteboard():
    """Academic Success Center study-room whiteboard matching official_gallery_01."""
    W, H = 1024, 576
    img = Image.new("RGBA", (W, H), (246, 248, 250, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 74], fill=(32, 54, 68, 255))
    d.text((34, 18), "ACADEMIC SUCCESS CENTER  •  STUDY POD", fill=(246, 246, 248, 255), font=get_font(36, True))
    # Venn diagram inspired by official_gallery_01
    d.ellipse([110, 165, 390, 445], outline=(42, 48, 56, 255), width=5)
    d.ellipse([320, 165, 600, 445], outline=(38, 102, 128, 255), width=5)
    d.ellipse([530, 150, 860, 480], outline=(196, 134, 28, 255), width=5)
    ft = get_font(26, True)
    d.text((155, 280), "WHERE YOU\nCOME FROM", fill=(42, 48, 56, 255), font=ft)
    d.text((405, 280), "WHERE\nYOU ARE", fill=(38, 102, 128, 255), font=ft)
    d.text((625, 280), "WHERE YOU\nWANT TO BE", fill=(168, 110, 20, 255), font=ft)
    d.text((84, 505), "ME 200  •  CS 251  •  MA 265  •  BOILER UP!", fill=(82, 88, 96, 255), font=get_font(28, False))
    img.save(OUT / "tex_ce_whiteboard.png")


def gen_tv_sports():
    """Crisp Purdue Basketball / Big Ten broadcast screen."""
    W, H = 1024, 576
    img = Image.new("RGBA", (W, H), (24, 30, 42, 255))
    d = ImageDraw.Draw(img)
    # Basketball court perspective trapezoid
    d.polygon([(140, 500), (884, 500), (740, 210), (284, 210)], fill=(214, 174, 118, 255), outline=(28, 28, 28, 255))
    # Center Purdue gold circle
    d.ellipse([432, 295, 592, 395], fill=(206, 164, 72, 255), outline=(24, 24, 24, 255), width=6)
    d.text((488, 322), "P", fill=(20, 20, 20, 255), font=get_font(52, True))
    # Broadcast scorebug
    d.rectangle([120, 468, 904, 536], fill=(16, 18, 24, 245), outline=(206, 164, 72, 255), width=3)
    d.rectangle([136, 478, 420, 526], fill=(206, 164, 72, 255))
    d.text((152, 486), "PURDUE  78", fill=(18, 18, 18, 255), font=get_font(32, True))
    d.rectangle([438, 478, 700, 526], fill=(154, 32, 38, 255))
    d.text((456, 486), "IU      61", fill=(248, 248, 248, 255), font=get_font(32, True))
    d.text((734, 486), "2ND  02:14", fill=(242, 242, 245, 255), font=get_font(28, True))
    img.save(OUT / "tex_ce_tv_sports.png")


def gen_art_geo():
    """Modern geometric chevron art print matching official_gallery_14."""
    W, H = 512, 640
    img = Image.new("RGBA", (W, H), (242, 242, 240, 255))
    d = ImageDraw.Draw(img)
    cols = [(32, 34, 38, 255), (48, 86, 108, 255), (218, 162, 42, 255), (168, 62, 48, 255)]
    for row in range(14):
        y = 48 + row * 40
        col = cols[row % len(cols)]
        pts = []
        for k in range(11):
            x = 36 + k * 44
            yy = y + (12 if k % 2 == 0 else -12)
            pts.append((x, yy))
        d.line(pts, fill=col, width=7)
    img.save(OUT / "tex_ce_art_geo.png")


def gen_art_purdue():
    """Minimalist architectural Purdue Bell Tower framed print."""
    W, H = 640, 480
    img = Image.new("RGBA", (W, H), (222, 232, 240, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 320, W, H], fill=(118, 146, 98, 255))
    d.polygon([(260, 480), (380, 480), (338, 320), (302, 320)], fill=(214, 210, 202, 255))
    for cx, r in [(140, 52), (205, 44), (435, 46), (505, 56)]:
        d.ellipse([cx - r, 275 - r, cx + r, 275 + r], fill=(64, 102, 58, 255))
    d.rectangle([296, 105, 344, 325], fill=(158, 64, 48, 255))
    d.polygon([(292, 105), (348, 105), (320, 48)], fill=(48, 52, 58, 255))
    d.ellipse([308, 128, 332, 152], fill=(238, 214, 142, 255))
    img.save(OUT / "tex_ce_art_purdue.png")


def gen_rug_geo():
    """Modern woven oatmeal/charcoal geometric area rug matching official_gallery_13 & 14."""
    W, H = 512, 512
    img = Image.new("RGBA", (W, H), (194, 188, 178, 255))
    d = ImageDraw.Draw(img)
    for y in range(0, H, 8):
        tone = 186 if (y // 8) % 2 == 0 else 202
        d.line([(0, y), (W, y)], fill=(tone, tone - 4, tone - 10, 255), width=4)
    # Crisp subtle woven charcoal-taupe diamond trellis pattern w/ soft warm edge (no harsh black border line!)
    step = 64
    for x in range(-step, W + step, step):
        for y in range(-step, H + step, step):
            d.polygon([(x, y - 28), (x + 28, y), (x, y + 28), (x - 28, y)], outline=(112, 110, 106, 255), width=3)
    d.rectangle([4, 4, W - 5, H - 5], outline=(146, 140, 130, 255), width=6)
    img.save(OUT / "tex_ce_rug_geo.png")


def gen_exit_sign():
    """Crisp architectural illuminated green '< EXIT >' corridor ceiling sign."""
    W, H = 512, 192
    img = Image.new("RGBA", (W, H), (22, 26, 30, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, W - 11, H - 11], fill=(18, 22, 26, 255), outline=(168, 174, 182, 255), width=6)
    fnt = get_font(102, bold=True)
    txt = "EXIT"
    bb = d.textbbox((0, 0), txt, font=fnt)
    d.text(((W - (bb[2] - bb[0])) // 2, 34), txt, fill=(44, 232, 108, 255), font=fnt)
    # Crisp glowing left & right directional chevrons
    d.polygon([(36, 96), (76, 62), (76, 130)], fill=(44, 232, 108, 255))
    d.polygon([(W - 36, 96), (W - 76, 62), (W - 76, 130)], fill=(44, 232, 108, 255))
    img.save(OUT / "tex_ce_exit_sign.png")


if __name__ == "__main__":
    gen_fascia_sign()
    gen_se_badge()
    gen_lobby_brand()
    gen_pool_rules()
    gen_whiteboard()
    gen_tv_sports()
    gen_art_geo()
    gen_art_purdue()
    gen_rug_geo()
    gen_exit_sign()
    print("Generated 10 Campus Edge textures in", OUT)
