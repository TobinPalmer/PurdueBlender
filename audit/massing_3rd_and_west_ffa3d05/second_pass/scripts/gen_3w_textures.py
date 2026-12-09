#!/usr/bin/env python3
"""Generate 14 crisp 2x-supersampled TrueType RGBA textures for 3rd & West (R201)."""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

TEX_DIR = Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap/audit/massing_3rd_and_west_ffa3d05/second_pass/textures")
TEX_DIR.mkdir(parents=True, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

GOLD = (232, 184, 42, 255)
GOLD_DEEP = (206, 152, 24, 255)
CHARCOAL = (36, 38, 42, 255)
WHITE = (248, 248, 246, 255)
CREAM = (244, 239, 228, 255)


def fnt(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def save_2x(img: Image.Image, name: str):
    w, h = img.size
    out = img.resize((w // 2, h // 2), Image.Resampling.LANCZOS)
    p = TEX_DIR / name
    out.save(p, "PNG")
    print(f"  TEX {name}: {out.size}")


def draw_3w_logo_on(dr: ImageDraw.ImageDraw, x0, y0, scale=1.0, dark_3=False):
    """Draw the signature architectural '3rd & West' emblem matching dpd_drone_02_0038.jpg."""
    s = scale
    # Stylized geometric yellow block '3' on left
    bx0, by0 = x0, y0
    bw, bh = int(210 * s), int(250 * s)
    # Outer yellow rectangle block w/ cutout notch forming bold '3'
    dr.rectangle((bx0, by0, bx0 + bw, by0 + bh), fill=GOLD)
    cut_col = CHARCOAL if dark_3 else (64, 48, 44, 255)
    # Left cutouts forming stylized '3' silhouette
    dr.rectangle((bx0 + int(34 * s), by0 + int(36 * s), bx0 + int(152 * s), by0 + int(104 * s)), fill=cut_col)
    dr.rectangle((bx0 + int(34 * s), by0 + int(146 * s), bx0 + int(152 * s), by0 + int(214 * s)), fill=cut_col)
    dr.rectangle((bx0, by0 + int(68 * s), bx0 + int(105 * s), by0 + int(104 * s)), fill=cut_col)
    dr.rectangle((bx0, by0 + int(146 * s), bx0 + int(105 * s), by0 + int(182 * s)), fill=cut_col)
    # Inner white '3' highlight contour
    dr.text((bx0 + int(18 * s), by0 - int(18 * s)), "3", font=fnt(FONT_BOLD, int(235 * s)), fill=GOLD)
    # 'rd &' top right, 'West' bottom right
    dr.text((bx0 + int(224 * s), by0 + int(10 * s)), "rd", font=fnt(FONT_BOLD, int(118 * s)), fill=WHITE)
    dr.text((bx0 + int(368 * s), by0 + int(24 * s)), "&", font=fnt(FONT_BOLD, int(102 * s)), fill=GOLD)
    dr.text((bx0 + int(222 * s), by0 + int(130 * s)), "West", font=fnt(FONT_BOLD, int(124 * s)), fill=WHITE)


def gen_ext_logo():
    # Transparent-alpha exterior logo mounted directly on V3 Norman brick!
    im = Image.new("RGBA", (1280, 640), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    # Draw crisp opaque stylized '3' (gold block with transparent cutouts)
    bx0, by0 = 120, 120
    # Top bar, middle bar, bottom bar, right spine of stylized architectural '3'
    dr.rectangle((bx0, by0, bx0 + 300, by0 + 70), fill=GOLD)
    dr.rectangle((bx0 + 85, by0 + 165, bx0 + 300, by0 + 235), fill=GOLD)
    dr.rectangle((bx0, by0 + 330, bx0 + 300, by0 + 400), fill=GOLD)
    dr.rectangle((bx0 + 215, by0, bx0 + 300, by0 + 400), fill=GOLD)
    # Subtle gold framing bracket on left of '3'
    dr.rectangle((bx0, by0, bx0 + 48, by0 + 400), fill=GOLD)
    dr.ellipse((bx0 + 125, by0 + 150, bx0 + 225, by0 + 250), fill=(0, 0, 0, 0))
    dr.rectangle((bx0 + 48, by0 + 70, bx0 + 215, by0 + 165), fill=(0, 0, 0, 0))
    dr.rectangle((bx0 + 48, by0 + 235, bx0 + 215, by0 + 330), fill=(0, 0, 0, 0))
    # Crisp white 'rd', gold '&', crisp white 'West'
    dr.text((bx0 + 324, by0 + 8), "rd", font=fnt(FONT_BOLD, 195), fill=WHITE)
    dr.text((bx0 + 570, by0 + 30), "&", font=fnt(FONT_BOLD, 168), fill=GOLD)
    dr.text((bx0 + 320, by0 + 206), "West", font=fnt(FONT_BOLD, 205), fill=WHITE)
    save_2x(im, "tex_3w_ext_logo.png")


def gen_entry_1401():
    im = Image.new("RGBA", (512, 192), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    f = fnt(FONT_BOLD, 118)
    bb = dr.textbbox((0, 0), "1401", font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    dr.text(((512 - tw) // 2, (192 - th) // 2 - 12), "1401", font=f, fill=WHITE)
    save_2x(im, "tex_3w_entry_1401.png")


def gen_lobby_logo():
    im = Image.new("RGBA", (1024, 512), CHARCOAL)
    dr = ImageDraw.Draw(im)
    draw_3w_logo_on(dr, 180, 128, scale=1.05, dark_3=True)
    save_2x(im, "tex_3w_lobby_logo.png")


def gen_locomotive_mosaic():
    """Signature Boilermaker Special hex-tile floor mosaic matching dpd_int_lobby1.jpg."""
    W, H = 1280, 960
    im = Image.new("RGBA", (W, H), (54, 57, 62, 255))
    dr = ImageDraw.Draw(im)
    # Outer gold pinstripe + checkered B&W tile border + inner gold pinstripe
    b_out = 18
    dr.rectangle((0, 0, W - 1, H - 1), outline=GOLD_DEEP, width=16)
    sq = 26
    for x in range(b_out, W - b_out, sq):
        for r in range(3):
            for y in (b_out + r * sq, H - b_out - (r + 1) * sq):
                col = WHITE if ((x // sq) + r) % 2 == 0 else CHARCOAL
                dr.rectangle((x, y, min(x + sq, W - b_out), y + sq), fill=col, outline=(120, 122, 126, 255))
    for y in range(b_out + 3 * sq, H - b_out - 3 * sq, sq):
        for c in range(3):
            for x in (b_out + c * sq, W - b_out - (c + 1) * sq):
                col = WHITE if ((y // sq) + c) % 2 == 0 else CHARCOAL
                dr.rectangle((x, y, x + sq, min(y + sq, H - b_out - 3 * sq)), fill=col, outline=(120, 122, 126, 255))
    in_pad = b_out + 3 * sq + 8
    dr.rectangle((in_pad, in_pad, W - in_pad, H - in_pad), fill=(52, 55, 60, 255), outline=GOLD_DEEP, width=12)
    # Subtle micro hex-tile grid inside dark field
    for y in range(in_pad + 16, H - in_pad - 16, 18):
        dr.line((in_pad + 14, y, W - in_pad - 14, y), fill=(62, 65, 70, 255), width=1)
    for x in range(in_pad + 16, W - in_pad - 16, 18):
        dr.line((x, in_pad + 14, x, H - in_pad - 14), fill=(62, 65, 70, 255), width=1)
    # Crisp white Boilermaker Special front-view steam locomotive emblem centered!
    cx, cy = W // 2, H // 2 - 10
    # Smokestack
    dr.polygon([(cx - 46, cy - 240), (cx + 46, cy - 240), (cx + 30, cy - 140), (cx - 30, cy - 140)], fill=WHITE)
    dr.rectangle((cx - 58, cy - 258, cx + 58, cy - 232), fill=WHITE)
    # Boiler front circle + inner ring + headlight
    dr.ellipse((cx - 145, cy - 145, cx + 145, cy + 145), fill=WHITE)
    dr.ellipse((cx - 115, cy - 115, cx + 115, cy + 115), fill=(52, 55, 60, 255))
    dr.ellipse((cx - 88, cy - 88, cx + 88, cy + 88), fill=WHITE)
    dr.ellipse((cx - 46, cy - 46, cx + 46, cy + 46), fill=(52, 55, 60, 255))
    dr.ellipse((cx - 24, cy - 24, cx + 24, cy + 24), fill=WHITE)
    # Side wheels / bumper beam
    dr.rectangle((cx - 190, cy + 112, cx + 190, cy + 148), fill=WHITE)
    dr.rectangle((cx - 175, cy + 50, cx - 142, cy + 115), fill=WHITE)
    dr.rectangle((cx + 142, cy + 50, cx + 175, cy + 115), fill=WHITE)
    # Iconic slatted cowcatcher trapezoid
    dr.polygon([(cx - 165, cy + 158), (cx + 165, cy + 158), (cx + 225, cy + 275), (cx - 225, cy + 275)], fill=WHITE)
    for k in range(-3, 4):
        tx = cx + k * 42
        bx = cx + k * 58
        dr.line((tx, cy + 166, bx, cy + 266), fill=(52, 55, 60, 255), width=12)
    save_2x(im, "tex_3w_locomotive_mosaic.png")


def gen_bookshelf_mural():
    """Bold hand-drawn B&W graphic bookshelf mural matching dpd_int_meeting.jpg."""
    W, H = 1280, 768
    im = Image.new("RGBA", (W, H), (242, 240, 235, 255))
    dr = ImageDraw.Draw(im)
    ink = (26, 26, 28, 255)
    rows = 6
    rh = H // rows
    for r in range(rows):
        y_bot = (r + 1) * rh - 10
        dr.rectangle((0, y_bot, W, y_bot + 10), fill=ink)
        x = 18
        idx = r * 17
        while x < W - 36:
            idx += 1
            pat = idx % 5
            if pat in (0, 1, 2):
                # Row of vertical books
                for b in range(4 + (idx % 3)):
                    bw = 14 + ((idx + b) % 3) * 5
                    bh = int(rh * (0.58 + 0.08 * ((idx + b) % 4)))
                    if x + bw > W - 16:
                        break
                    dr.rectangle((x, y_bot - bh, x + bw, y_bot - 4), fill=ink)
                    x += bw + 7
            elif pat == 3:
                # Horizontal stack of 3–4 books
                sw = 78
                if x + sw < W - 16:
                    for s in range(4):
                        sy = y_bot - 8 - s * 20
                        dr.rectangle((x + (s % 2) * 4, sy - 13, x + sw - (s % 2) * 6, sy), fill=ink)
                    x += sw + 18
                else:
                    break
            else:
                # Decorative globe / vase / trophy silhouette
                if x + 64 < W - 16:
                    dr.ellipse((x + 8, y_bot - 86, x + 56, y_bot - 38), outline=ink, width=7)
                    dr.line((x + 32, y_bot - 38, x + 32, y_bot - 12), fill=ink, width=7)
                    dr.rectangle((x + 14, y_bot - 14, x + 50, y_bot - 4), fill=ink)
                    x += 76
                else:
                    break
    save_2x(im, "tex_3w_bookshelf_mural.png")


def gen_mailboxes_gold():
    """Vibrant Purdue-gold numbered resident mailbox array matching dpd_int_mail.jpg."""
    W, H = 1024, 512
    im = Image.new("RGBA", (W, H), (222, 168, 18, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((12, 12, W - 12, H - 12), outline=(146, 108, 12, 255), width=8)
    cols, rows = 8, 5
    cw, rh = (W - 48) // cols, (H - 48) // rows
    f = fnt(FONT_BOLD, 24)
    num = 301
    for c in range(cols):
        for r in range(rows):
            x0 = 24 + c * cw + 4
            y0 = 24 + r * rh + 4
            x1 = x0 + cw - 8
            y1 = y0 + rh - 8
            dr.rectangle((x0, y0, x1, y1), fill=(236, 182, 24, 255), outline=(156, 114, 14, 255), width=3)
            dr.text((x0 + 12, y0 + 10), str(num), font=f, fill=(138, 96, 10, 255))
            # Key cylinder & mail slot
            dr.ellipse((x0 + 14, y1 - 26, x0 + 30, y1 - 10), fill=(195, 198, 204, 255), outline=(92, 94, 98, 255), width=2)
            if r == 2 and c in (2, 5):
                dr.rectangle((x0 + 14, y0 + 38, x1 - 14, y0 + 50), fill=(52, 46, 36, 255))
            num += 1
    save_2x(im, "tex_3w_mailboxes_gold.png")


def gen_parcel_lockers():
    W, H = 1024, 512
    im = Image.new("RGBA", (W, H), (30, 32, 36, 255))
    dr = ImageDraw.Draw(im)
    cols, rows = 6, 4
    cw, rh = (W - 48) // cols, (H - 48) // rows
    f = fnt(FONT_BOLD, 24)
    n = 101
    for c in range(cols):
        for r in range(rows):
            x0, y0 = 24 + c * cw + 5, 24 + r * rh + 5
            x1, y1 = x0 + cw - 10, y0 + rh - 10
            dr.rectangle((x0, y0, x1, y1), fill=(40, 42, 46, 255), outline=(18, 19, 22, 255), width=4)
            lbl = f"{n}P" if r == rows - 1 else str(n)
            dr.text((x0 + 14, y0 + 12), lbl, font=f, fill=(215, 212, 200, 255))
            dr.ellipse((x0 + 16, y1 - 28, x0 + 32, y1 - 12), fill=(180, 182, 186, 255))
            n += 1
    save_2x(im, "tex_3w_parcel_lockers.png")


def gen_directory():
    W, H = 640, 860
    im = Image.new("RGBA", (W, H), CHARCOAL)
    dr = ImageDraw.Draw(im)
    dr.rectangle((22, 22, W - 22, H - 22), outline=GOLD, width=6)
    dr.rectangle((36, 36, W - 36, 175), fill=(26, 28, 32, 255))
    dr.text((66, 56), "3rd & WEST", font=fnt(FONT_BOLD, 60), fill=GOLD)
    dr.text((68, 128), "1401 3RD STREET • PURDUE UNIVERSITY", font=fnt(FONT_REG, 22), fill=WHITE)
    items = [
        ("FLOOR 1 — AMENITY HUB", True),
        ("Main Lobby & Leasing Office", False),
        ("Social Commons & Arched Study Booths", False),
        ("Glass Conference & Private Study Suites", False),
        ("Purdue-Gold Mailroom & Parcel Lockers", False),
        ("24/7 Fitness Center & Yoga Studio", False),
        ("Indoor & Outdoor Community Kitchens", False),
        ("North Plaza & South Hammock Courtyard", False),
        ("FLOORS 2 – 5 — RESIDENCES", True),
        ("Apartments 201–598 (Studio / 1–4 BR)", False),
        ("NE Corner 5-Story Glass Study Lounges", False),
    ]
    y = 205
    for txt, hdr in items:
        if hdr:
            y += 14
            dr.text((54, y), txt, font=fnt(FONT_BOLD, 28), fill=GOLD)
            dr.line((54, y + 36, W - 54, y + 36), fill=(92, 95, 102, 255), width=2)
            y += 48
        else:
            dr.text((64, y), "•  " + txt, font=fnt(FONT_REG, 24), fill=WHITE)
            y += 42
    save_2x(im, "tex_3w_directory.png")


def gen_gallery_prints():
    # 1. Vintage Purdue 'BASKET BALL' print matching dpd_int_study.jpg
    im = Image.new("RGBA", (640, 800), (242, 238, 226, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((24, 24, 616, 776), outline=(28, 28, 30, 255), width=14)
    dr.rectangle((66, 66, 574, 640), outline=(38, 38, 42, 255), width=6)
    dr.arc((110, 90, 530, 420), 180, 360, fill=(38, 38, 42, 255), width=8)
    dr.rectangle((220, 185, 420, 315), outline=(38, 38, 42, 255), width=8)
    dr.ellipse((245, 340, 395, 490), fill=(42, 42, 46, 255), outline=GOLD, width=6)
    dr.line((245, 415, 395, 415), fill=CREAM, width=5)
    dr.line((320, 340, 320, 490), fill=CREAM, width=5)
    f = fnt(FONT_SERIF, 54)
    bb = dr.textbbox((0, 0), "BASKET BALL", font=f)
    dr.text(((640 - (bb[2] - bb[0])) // 2, 668), "BASKET BALL", font=f, fill=(32, 32, 36, 255))
    save_2x(im, "tex_3w_gallery_bball.png")

    # 2. Purdue Discovery Park District modern campus heritage print
    im2 = Image.new("RGBA", (800, 600), (240, 235, 224, 255))
    dr2 = ImageDraw.Draw(im2)
    dr2.rectangle((22, 22, 778, 578), outline=CHARCOAL, width=12)
    dr2.rectangle((56, 56, 744, 410), fill=(42, 46, 52, 255))
    # Minimalist gold Bell Tower & archway graphic
    dr2.rectangle((365, 110, 435, 385), fill=GOLD)
    dr2.polygon([(352, 110), (448, 110), (400, 74)], fill=GOLD)
    for k in range(3):
        dr2.rectangle((382, 145 + k * 58, 418, 180 + k * 58), fill=(42, 46, 52, 255))
    dr2.rectangle((140, 290, 315, 385), fill=(158, 102, 78, 255))
    dr2.rectangle((485, 270, 660, 385), fill=(212, 206, 196, 255))
    f2 = fnt(FONT_BOLD, 42)
    bb2 = dr2.textbbox((0, 0), "PURDUE • DISCOVERY PARK", font=f2)
    dr2.text(((800 - (bb2[2] - bb2[0])) // 2, 444), "PURDUE • DISCOVERY PARK", font=f2, fill=CHARCOAL)
    f3 = fnt(FONT_REG, 26)
    bb3 = dr2.textbbox((0, 0), "WEST LAFAYETTE, INDIANA • EST. 1869", font=f3)
    dr2.text(((800 - (bb3[2] - bb3[0])) // 2, 504), "WEST LAFAYETTE, INDIANA • EST. 1869", font=f3, fill=(102, 98, 90, 255))
    save_2x(im2, "tex_3w_gallery_campus.png")


def gen_fitness_and_screens():
    # Fitness mural
    W, H = 1280, 512
    im = Image.new("RGBA", (W, H), (32, 35, 40, 255))
    dr = ImageDraw.Draw(im)
    dr.rectangle((22, 22, W - 22, H - 22), outline=GOLD, width=8)
    dr.polygon([(40, 40), (170, 40), (110, H - 40), (40, H - 40)], fill=GOLD)
    dr.polygon([(W - 110, 40), (W - 40, 40), (W - 40, H - 40), (W - 170, H - 40)], fill=GOLD)
    f1 = fnt(FONT_BOLD, 88)
    t1 = "3RD & WEST FITNESS"
    bb = dr.textbbox((0, 0), t1, font=f1)
    dr.text(((W - (bb[2] - bb[0])) // 2, 132), t1, font=f1, fill=WHITE)
    f2 = fnt(FONT_BOLD, 42)
    t2 = "24/7 STRENGTH • CARDIO • YOGA STUDIO"
    bb2 = dr.textbbox((0, 0), t2, font=f2)
    dr.text(((W - (bb2[2] - bb2[0])) // 2, 266), t2, font=f2, fill=GOLD)
    save_2x(im, "tex_3w_fitness_wall.png")

    # TV screen
    im2 = Image.new("RGBA", (1024, 576), (24, 28, 34, 255))
    dr2 = ImageDraw.Draw(im2)
    dr2.rectangle((0, 0, 1024, 96), fill=(18, 20, 24, 255))
    dr2.text((48, 24), "PURDUE BOILERMAKERS  |  3RD & WEST HUB", font=fnt(FONT_BOLD, 34), fill=GOLD)
    dr2.rectangle((48, 128, 620, 520), fill=(46, 52, 62, 255), outline=GOLD, width=4)
    dr2.text((84, 170), "MACKEY ARENA", font=fnt(FONT_BOLD, 54), fill=WHITE)
    dr2.text((84, 245), "PURDUE  84  —  69  GUEST", font=fnt(FONT_BOLD, 40), fill=GOLD)
    dr2.text((84, 330), "2ND HALF  •  02:41 REMAINING", font=fnt(FONT_REG, 30), fill=CREAM)
    dr2.rectangle((654, 128, 976, 520), fill=(36, 40, 48, 255), outline=(92, 96, 106, 255), width=3)
    dr2.text((684, 160), "COMMUNITY EVENTS", font=fnt(FONT_BOLD, 28), fill=GOLD)
    for i, ev in enumerate(["7:00 PM Courtyard", "   Grill & Hammocks", "8:30 PM Study Jam", "   Floor 5 Lounge", "Sat 10 AM Market", "   3rd & McCormick"]):
        dr2.text((684, 218 + i * 44), ev, font=fnt(FONT_REG, 24), fill=WHITE)
    save_2x(im2, "tex_3w_tv_screen.png")

    # PC monitor screen
    im3 = Image.new("RGBA", (800, 480), (244, 246, 249, 255))
    dr3 = ImageDraw.Draw(im3)
    dr3.rectangle((0, 0, 800, 74), fill=CHARCOAL)
    dr3.text((28, 20), "3rd & West Resident Portal — Purdue Housing", font=fnt(FONT_BOLD, 28), fill=GOLD)
    for k, (x0, y0, col, lbl) in enumerate([
        (36, 108, (232, 184, 42, 255), "LEASING & UNITS"),
        (416, 108, (64, 118, 168, 255), "STUDY ROOM BOOKING"),
        (36, 286, (72, 142, 108, 255), "PARCEL PICKUP"),
        (416, 286, (168, 96, 72, 255), "MAINTENANCE"),
    ]):
        dr3.rectangle((x0, y0, x0 + 348, y0 + 154), fill=(255, 255, 255, 255), outline=(205, 210, 218, 255), width=3)
        dr3.rectangle((x0, y0, x0 + 348, y0 + 44), fill=col)
        dr3.text((x0 + 16, y0 + 10), lbl, font=fnt(FONT_BOLD, 22), fill=WHITE)
    save_2x(im3, "tex_3w_pc_screen.png")

    # EXIT sign
    im4 = Image.new("RGBA", (512, 256), (26, 28, 30, 255))
    dr4 = ImageDraw.Draw(im4)
    dr4.rectangle((18, 18, 494, 238), fill=(18, 138, 66, 255), outline=(228, 232, 236, 255), width=10)
    f4 = fnt(FONT_BOLD, 132)
    bb4 = dr4.textbbox((0, 0), "EXIT", font=f4)
    dr4.text(((512 - (bb4[2] - bb4[0])) // 2, (256 - (bb4[3] - bb4[1])) // 2 - 14), "EXIT", font=f4, fill=WHITE)
    save_2x(im4, "tex_3w_exit_sign.png")


def main():
    gen_ext_logo()
    gen_entry_1401()
    gen_lobby_logo()
    gen_locomotive_mosaic()
    gen_bookshelf_mural()
    gen_mailboxes_gold()
    gen_parcel_lockers()
    gen_directory()
    gen_gallery_prints()
    gen_fitness_and_screens()


if __name__ == "__main__":
    main()
