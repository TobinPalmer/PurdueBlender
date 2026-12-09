"""Generate 6 crisp anti-aliased RGBA textures for Rank 123: Wiley Hall (WILY).

Run: python3 audit/wiley_hall/second_pass/generate_wiley_textures.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = "audit/wiley_hall/second_pass/textures"
os.makedirs(OUT_DIR, exist_ok=True)


def get_font(size, bold=True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def get_sans(size, bold=True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def make_welcome_transom():
    """Official Purdue Housing SE/SW Entrance Transom Glass Graphic: WELCOME TO WILEY HALL + Excalibur Shield."""
    w, h = 1400, 600
    img = Image.new("RGBA", (w, h), (18, 22, 24, 235))
    dr = ImageDraw.Draw(img)
    # Subtle glass border + warm Purdue Gold framing rules
    dr.rectangle([18, 18, w - 18, h - 18], outline=(207, 185, 145, 255), width=6)
    dr.rectangle([32, 32, w - 32, h - 32], outline=(207, 185, 145, 160), width=2)
    # Golden Excalibur Crest Shield on left
    sx, sy = 250, 300
    shield = [(sx - 95, sy - 120), (sx + 95, sy - 120), (sx + 95, sy + 15), (sx, sy + 130), (sx - 95, sy + 15)]
    dr.polygon(shield, fill=(204, 168, 72, 255), outline=(255, 242, 200, 255))
    inner = [(sx - 76, sy - 102), (sx + 76, sy - 102), (sx + 76, sy + 8), (sx, sy + 105), (sx - 76, sy + 8)]
    dr.polygon(inner, fill=(28, 30, 34, 255), outline=(228, 198, 118, 255))
    # Stylized Excalibur sword silhouette inside shield
    dr.rectangle([sx - 8, sy - 76, sx + 8, sy + 68], fill=(235, 206, 128, 255))
    dr.rectangle([sx - 38, sy - 42, sx + 38, sy - 28], fill=(235, 206, 128, 255))
    dr.ellipse([sx - 14, sy - 88, sx + 14, sy - 64], fill=(235, 206, 128, 255))
    # Crisp gold & white typography on right
    f_sub = get_sans(52, bold=True)
    f_main = get_font(108, bold=True)
    f_bot = get_sans(44, bold=False)
    dr.text((430, 120), "WELCOME TO", fill=(224, 198, 134, 255), font=f_sub)
    dr.text((425, 195), "WILEY HALL", fill=(250, 246, 236, 255), font=f_main)
    dr.line([(430, 340), (1260, 340)], fill=(207, 185, 145, 255), width=4)
    dr.text((430, 370), "HOME OF EXCALIBUR CLUB  •  EST. 1958", fill=(215, 190, 132, 255), font=f_bot)
    img.save(os.path.join(OUT_DIR, "wiley_welcome_transom.png"))


def make_lobby_sign():
    """Mid-Century Brushed Brass on Warm Walnut Lobby Wall Sign."""
    w, h = 1600, 480
    img = Image.new("RGBA", (w, h), (58, 36, 22, 255))
    dr = ImageDraw.Draw(img)
    # Subtle horizontal wood grain streaks
    for y in range(0, h, 8):
        col = (64, 40, 25, 255) if (y // 8) % 2 == 0 else (52, 32, 19, 255)
        dr.line([(0, y), (w, y)], fill=col, width=4)
    dr.rectangle([24, 24, w - 24, h - 24], outline=(216, 184, 108, 255), width=8)
    dr.rectangle([40, 40, w - 40, h - 40], outline=(182, 148, 82, 255), width=2)
    f1 = get_font(86, bold=True)
    f2 = get_sans(36, bold=True)
    t1 = "HARVEY W. WILEY HALL"
    b1 = dr.textbbox((0, 0), t1, font=f1)
    dr.text(((w - (b1[2] - b1[0])) // 2, 118), t1, fill=(238, 212, 142, 255), font=f1)
    t2 = "PURDUE UNIVERSITY RESIDENCES  •  DEDICATED 1958"
    b2 = dr.textbbox((0, 0), t2, font=f2)
    dr.text(((w - (b2[2] - b2[0])) // 2, 295), t2, fill=(214, 194, 148, 255), font=f2)
    img.save(os.path.join(OUT_DIR, "wiley_lobby_sign.png"))


def make_directory():
    """Framed Dark-Charcoal & Purdue Gold Building Directory."""
    w, h = 1024, 1280
    img = Image.new("RGBA", (w, h), (26, 28, 32, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([28, 28, w - 28, h - 28], outline=(207, 185, 145, 255), width=6)
    dr.rectangle([48, 48, w - 48, 210], fill=(38, 40, 46, 255))
    f_hdr = get_font(66, bold=True)
    f_sub = get_sans(32, bold=True)
    f_sec = get_sans(38, bold=True)
    f_row = get_sans(30, bold=False)
    dr.text((135, 76), "WILEY HALL", fill=(235, 210, 144, 255), font=f_hdr)
    dr.text((140, 156), "500 N. MARTIN JISCHKE DR.", fill=(208, 204, 194, 255), font=f_sub)
    sections = [
        ("LOWER LEVEL (GROUND)", [
            "Pot N' Derby Recreation Lounge .... Center",
            "Central Laundry Room .............. North",
            "Billiards & Ping-Pong Hall ........ South",
            "West & East Ground Rooms ....... G01 - G48",
        ]),
        ("FIRST FLOOR (MAIN)", [
            "Main Reception & Mailroom ......... Center",
            "Grand South Commons Lounge ........ South",
            "Academic Success & Study Center ... West",
            "Community Kitchenette & Print ..... East",
            "NW Tarkington Link Pavilion ....... NW",
        ]),
        ("SECOND & THIRD FLOORS", [
            "West Residential Wing ......... 201W - 348W",
            "East Residential Wing ......... 201E - 348E",
            "Community Bath & Study Alcoves .... Wings",
        ]),
    ]
    y = 260
    for title, rows in sections:
        dr.text((76, y), title, fill=(224, 192, 114, 255), font=f_sec)
        dr.line([(76, y + 48), (w - 76, y + 48)], fill=(180, 156, 98, 200), width=3)
        y += 66
        for r in rows:
            dr.text((92, y), r, fill=(236, 234, 228, 255), font=f_row)
            y += 48
        y += 36
    img.save(os.path.join(OUT_DIR, "wiley_directory.png"))


def make_pot_n_derby_sign():
    """Iconic Basement Pot N' Derby Lounge Vintage Collegiate Wall Sign."""
    w, h = 1600, 520
    img = Image.new("RGBA", (w, h), (34, 52, 42, 255))
    dr = ImageDraw.Draw(img)
    dr.rectangle([20, 20, w - 20, h - 20], outline=(228, 190, 96, 255), width=10)
    dr.rectangle([42, 42, w - 42, h - 42], outline=(218, 98, 72, 255), width=5)
    f_big = get_font(94, bold=True)
    f_sub = get_sans(36, bold=True)
    t1 = "POT N' DERBY LOUNGE"
    b1 = dr.textbbox((0, 0), t1, font=f_big)
    dr.text(((w - (b1[2] - b1[0])) // 2, 130), t1, fill=(248, 238, 212, 255), font=f_big)
    t2 = "WILEY HALL RECREATION & EXCALIBUR CLUB  •  EST. 1958"
    b2 = dr.textbbox((0, 0), t2, font=f_sub)
    dr.text(((w - (b2[2] - b2[0])) // 2, 315), t2, fill=(234, 196, 108, 255), font=f_sub)
    img.save(os.path.join(OUT_DIR, "wiley_pot_n_derby_sign.png"))


def make_purdue_art():
    """Mid-Century Framed Architectural Poster of Purdue Bell Tower & Brick Campus."""
    w, h = 1200, 800
    img = Image.new("RGBA", (w, h), (236, 228, 212, 255))
    dr = ImageDraw.Draw(img)
    # Mat border
    dr.rectangle([50, 50, w - 50, h - 50], fill=(184, 212, 228, 255), outline=(88, 72, 54, 255), width=4)
    # Warm sunset sky gradient bands
    for i, col in enumerate([(154, 192, 218), (186, 210, 222), (228, 216, 194), (238, 196, 152)]):
        dr.rectangle([54, 54 + i * 110, w - 54, 54 + (i + 1) * 110], fill=col + (255,))
    # Campus lawn & brick walkways
    dr.rectangle([54, 494, w - 54, h - 54], fill=(92, 128, 76, 255))
    dr.polygon([(540, 494), (660, 494), (820, h - 54), (380, h - 54)], fill=(198, 188, 170, 255))
    # Stylized Purdue Bell Tower center
    dr.rectangle([545, 190, 655, 515], fill=(142, 62, 46, 255))
    dr.rectangle([535, 175, 665, 200], fill=(224, 214, 192, 255))
    dr.rectangle([558, 110, 642, 175], fill=(172, 74, 52, 255))
    dr.polygon([(550, 110), (650, 110), (600, 68)], fill=(54, 62, 66, 255))
    dr.ellipse([574, 232, 626, 284], fill=(244, 240, 228, 255), outline=(44, 42, 40, 255), width=4)
    dr.line([(600, 258), (600, 240)], fill=(32, 32, 32, 255), width=4)
    dr.line([(600, 258), (615, 258)], fill=(32, 32, 32, 255), width=4)
    # Flanking autumn campus trees
    for tx, ty, tr, tc in [(260, 430, 85, (186, 108, 42)), (390, 455, 68, (148, 118, 44)),
                           (830, 440, 82, (176, 94, 42)), (950, 455, 70, (108, 134, 62))]:
        dr.rectangle([tx - 10, ty + 30, tx + 10, 520], fill=(74, 52, 38, 255))
        dr.ellipse([tx - tr, ty - tr, tx + tr, ty + tr], fill=tc + (255,))
    f_cap = get_font(34, bold=True)
    dr.text((345, h - 46), "PURDUE UNIVERSITY  •  WEST LAFAYETTE", fill=(58, 46, 36, 255), font=f_cap)
    img.save(os.path.join(OUT_DIR, "wiley_purdue_art.png"))


def make_bulletin_board():
    """Vibrant Purdue Residence Life & Excalibur Club Cork Bulletin Board."""
    w, h = 1200, 800
    img = Image.new("RGBA", (w, h), (168, 128, 84, 255))
    dr = ImageDraw.Draw(img)
    # Subtle cork texture grid
    for y in range(0, h, 16):
        for x in range(0, w, 16):
            if ((x + y) // 16) % 3 == 0:
                dr.rectangle([x, y, x + 6, y + 6], fill=(154, 114, 72, 255))
    # Header banner
    dr.rectangle([45, 36, w - 45, 136], fill=(30, 32, 36, 255), outline=(218, 188, 112, 255), width=4)
    dr.text((155, 58), "WILEY HALL & EXCALIBUR CLUB NEWS", fill=(238, 210, 132, 255), font=get_sans(44, bold=True))
    # 6 pinned flyers
    flyers = [
        (65, 175, 375, 455, (246, 242, 228), (196, 78, 56), "POT N' DERBY", "POOL TOURNAMENT\nFRI 7:00 PM\nLOWER LOUNGE"),
        (430, 175, 765, 455, (238, 244, 248), (38, 86, 128), "ACADEMIC CENTER", "MATH & ENGR\nSTUDY TABLES\nMON-THU 6-9 PM"),
        (815, 175, 1135, 455, (248, 244, 220), (186, 144, 42), "BOILER UP!", "WILEY DINING\nLATE NIGHT\nCOOKIES 9 PM"),
        (65, 495, 395, 755, (242, 248, 240), (46, 118, 72), "FLOOR MEETINGS", "WEST & EAST\nWINGS 8:00 PM\nMAIN LOUNGE"),
        (445, 495, 785, 755, (248, 240, 236), (156, 54, 52), "INTRAMURALS", "FLAG FOOTBALL\n& VOLLEYBALL\nSIGN-UP AT DESK"),
        (830, 495, 1135, 755, (244, 244, 246), (52, 56, 68), "HALL COUNCIL", "EXCALIBUR CLUB\nWEEKLY MEETING\nTUESDAYS 7 PM"),
    ]
    f_ft = get_sans(25, bold=True)
    f_fb = get_sans(23, bold=False)
    for x0, y0, x1, y1, bg, bar, title, body in flyers:
        dr.rectangle([x0 + 6, y0 + 6, x1 + 6, y1 + 6], fill=(92, 68, 44, 160))
        dr.rectangle([x0, y0, x1, y1], fill=bg + (255,), outline=(80, 74, 68, 255), width=2)
        dr.rectangle([x0, y0, x1, y0 + 58], fill=bar + (255,))
        dr.text((x0 + 18, y0 + 12), title, fill=(252, 250, 246, 255), font=f_ft)
        dr.multiline_text((x0 + 20, y0 + 78), body, fill=(38, 40, 44, 255), font=f_fb, spacing=12)
        dr.ellipse([(x0 + x1) // 2 - 10, y0 - 8, (x0 + x1) // 2 + 10, y0 + 12], fill=(215, 52, 42, 255))
    img.save(os.path.join(OUT_DIR, "wiley_bulletin_board.png"))


if __name__ == "__main__":
    make_welcome_transom()
    make_lobby_sign()
    make_directory()
    make_pot_n_derby_sign()
    make_purdue_art()
    make_bulletin_board()
    print("[WILY] Generated 6 crisp packed RGBA textures in", OUT_DIR)
